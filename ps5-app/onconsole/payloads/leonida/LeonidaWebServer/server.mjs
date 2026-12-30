#!/usr/bin/env node
// webrender: the remote renderer for the phone's Chrome app (R43 track B4, research/v0.5/r43-browser/B4.md).
// A headless Chromium renders ONE page at the phone screen's size; changed 32 px tiles go to the PS5 loader helper as
// baseline JPEG rectangles over ONE authenticated TCP connection; the helper sends pointer / key / text / navigation
// back. No npm packages: Chromium is driven over --remote-debugging-pipe (no debugging port is opened), pixels are
// handled by codec.mjs. Protocol: README.md (the C side is loader/web_remote.h).
// Security: HMAC-SHA256 challenge on a shared token; one session at a time; rate / size limits; the browser's
// traffic goes through a local proxy (below) that refuses private / loopback / link-local addresses (no LAN or cloud
// metadata access from a page); only http(s) URLs can be typed. The client only ever gets pixels and page state.
import net from 'node:net';
import http from 'node:http';
import https from 'node:https';
import crypto from 'node:crypto';
import dns from 'node:dns/promises';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { decodePng, dirtyRects, encodeJpeg } from './codec.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url)), env = process.env; // fileURLToPath: Windows paths too
const opt = {
  port: +(env.WR_PORT || 9050), bind: env.WR_BIND || '0.0.0.0',
  fps: +(env.WR_FPS || 20), quality: +(env.WR_QUALITY || 75), sub: +(env.WR_SUB || 1),
  maxBps: +(env.WR_MAX_BPS || 4e6), // bytes / s to the client at most (frames wait, nothing is dropped)
  allowPrivate: env.WR_ALLOW_PRIVATE === '1', // tests only: let the browser reach LAN / loopback addresses
  home: env.WR_HOME || 'https://duckduckgo.com/', verbose: env.WR_VERBOSE === '1',
};
const log = (...a) => console.log(new Date().toISOString().slice(11, 23), ...a);

// ---- token: WR_TOKEN, else the file WR_TOKEN_FILE (default ./webrender.token), created once with a random value --------
function token() {
  if (env.WR_TOKEN) return env.WR_TOKEN;
  const f = env.WR_TOKEN_FILE || path.join(HERE, 'webrender.token');
  if (!fs.existsSync(f)) { fs.writeFileSync(f, crypto.randomBytes(18).toString('base64url') + '\n', { mode: 0o600 }); log('new token written to', f); }
  return fs.readFileSync(f, 'utf8').trim();
}
const TOKEN = token();
if (TOKEN.length < 16) { console.error('the token must be at least 16 characters'); process.exit(2); }

// ---- the wire protocol (README.md): [u32 type][u32 body length][body], little endian ------------------------------------
const P = {
  MAGIC: 0x3152574c, VER: 1, // "LWR1"
  S_HELLO: 1, S_READY: 2, S_FRAME: 3, S_STATE: 4, S_ERROR: 5, S_PONG: 6,
  C_AUTH: 0x81, C_ACK: 0x82, C_EVENT: 0x83, C_REFRESH: 0x87, C_PING: 0x88,
};
const E = { AUTH: 1, REPLACED: 2, URL: 3, RATE: 4, BROWSER: 5, PROTO: 6 };
const MAX_IN = 4096, MAX_W = 1280, MAX_H = 1600, AUTH_MS = 5000, MAX_INFLIGHT = 2, MAX_PENDING = 8;
const msg = (type, body = Buffer.alloc(0)) => { const h = Buffer.alloc(8); h.writeUInt32LE(type, 0); h.writeUInt32LE(body.length, 4); return Buffer.concat([h, body]); };
const errMsg = (code, text) => { const t = Buffer.from(text); const b = Buffer.alloc(4 + t.length); b.writeInt32LE(code, 0); t.copy(b, 4); return msg(P.S_ERROR, b); };

// ---- Chromium over the debugging pipe ---------------------------------------------------------------------------------
// The browser, in this order: CHROME=..., the headless shell in ./browser (fetchShell below), a Playwright one, then a
// browser the PC has. The headless shell is the one that always renders: an installed Chrome on macOS gave no frame
// in 2 of 3 starts (r46 host test), so it is the last resort and says so.
const SHELL_DIR = path.join(HERE, 'browser');
const shellExe = process.platform === 'win32' ? 'chrome-headless-shell.exe' : 'chrome-headless-shell';
function findIn(dir, depth = 3) { // the shell's executable somewhere under dir
  if (!fs.existsSync(dir)) return null;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isFile() && (e.name === shellExe || e.name === 'headless_shell')) return p;
    if (e.isDirectory() && depth > 0) { const r = findIn(p, depth - 1); if (r) return r; }
  }
  return null;
}
let chromeNote = '';
function findChrome(shellOnly) {
  if (env.CHROME) return env.CHROME;
  const own = findIn(SHELL_DIR); if (own) return own;
  for (const r of [path.join(os.homedir(), 'Library/Caches/ms-playwright'), path.join(os.homedir(), '.cache/ms-playwright'),
    path.join(env.LOCALAPPDATA || os.homedir(), 'ms-playwright')]) {
    if (!fs.existsSync(r)) continue;
    for (const d of fs.readdirSync(r).filter(d => d.startsWith('chromium_headless_shell-')).sort().reverse()) { const p = findIn(path.join(r, d)); if (p) return p; }
  }
  if (shellOnly) return null;
  const E = k => env[k] || '', W = (...p) => p[0] ? path.win32.join(...p) : '';
  const sys = process.platform === 'win32' ? [
    W(E('PROGRAMFILES'), 'Google/Chrome/Application/chrome.exe'), W(E('PROGRAMFILES(X86)'), 'Google/Chrome/Application/chrome.exe'),
    W(E('LOCALAPPDATA'), 'Google/Chrome/Application/chrome.exe'), W(E('PROGRAMFILES(X86)'), 'Microsoft/Edge/Application/msedge.exe'),
    W(E('PROGRAMFILES'), 'Microsoft/Edge/Application/msedge.exe'), W(E('PROGRAMFILES'), 'BraveSoftware/Brave-Browser/Application/brave.exe'),
    W(E('LOCALAPPDATA'), 'Chromium/Application/chrome.exe')]
    : process.platform === 'darwin' ? ['Google Chrome', 'Microsoft Edge', 'Chromium', 'Brave Browser'].flatMap(n =>
      [`/Applications/${n}.app/Contents/MacOS/${n}`, path.join(os.homedir(), `Applications/${n}.app/Contents/MacOS/${n}`)])
    : ['google-chrome-stable', 'google-chrome', 'chromium', 'chromium-browser', 'microsoft-edge-stable', 'microsoft-edge', 'brave-browser']
      .flatMap(n => [`/usr/bin/${n}`, `/usr/local/bin/${n}`, `/snap/bin/${n}`, `/opt/google/chrome/${n}`]);
  for (const p of sys) if (p && fs.existsSync(p)) { chromeNote = ' (an installed browser: if the phone stays empty, delete nothing, just start again with internet so the headless shell can be fetched)'; return p; }
  throw new Error('no browser: the download of the headless shell failed and no Chrome, Edge, Chromium or Brave is installed (or set CHROME=/path)');
}
// First start: Google's "Chrome for Testing" headless shell (the official build Playwright / Puppeteer use), ~100 MB,
// into ./browser. Nothing else is downloaded, nothing is installed system-wide. WR_NO_DOWNLOAD=1 skips it.
async function fetchShell() {
  if (findChrome(true) || env.WR_NO_DOWNLOAD === '1') return;
  const plat = process.platform === 'win32' ? (process.arch === 'ia32' ? 'win32' : 'win64') : process.platform === 'darwin' ? (process.arch === 'arm64' ? 'mac-arm64' : 'mac-x64')
    : process.arch === 'arm64' ? 'linux-arm64' : 'linux64';
  try {
    const get = u => new Promise((ok, no) => https.get(u, r => r.statusCode === 200 ? ok(r) : no(new Error('HTTP ' + r.statusCode + ' ' + u))).on('error', no));
    const text = async r => { let t = ''; for await (const c of r) t += c; return t; };
    const j = JSON.parse(await text(await get('https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json')));
    const d = j.channels.Stable.downloads['chrome-headless-shell'].find(x => x.platform === plat);
    if (!d || !/^https:\/\/storage\.googleapis\.com\/chrome-for-testing-public\//.test(d.url)) throw new Error('no build for ' + plat);
    console.log(`First start: fetching the browser engine (Chrome for Testing headless shell ${j.channels.Stable.version}, ${plat}, about 100 MB)...`);
    fs.mkdirSync(SHELL_DIR, { recursive: true });
    const zip = path.join(SHELL_DIR, 'shell.zip'), r = await get(d.url), total = +r.headers['content-length'] || 0, out = fs.createWriteStream(zip);
    let got = 0, shown = -1;
    for await (const c of r) { got += c.length; if (!out.write(c)) await new Promise(k => out.once('drain', k));
      const pc = total ? Math.floor(got * 10 / total) : -1; if (pc !== shown) shown = pc, process.stdout.write(pc >= 0 ? ` ${pc * 10}%` : '.'); }
    await new Promise(k => out.end(k)); console.log(' done, unpacking');
    const tries = process.platform === 'win32' ? [['tar', ['-xf', zip, '-C', SHELL_DIR]], ['powershell', ['-NoProfile', '-Command', `Expand-Archive -Force -LiteralPath '${zip}' -DestinationPath '${SHELL_DIR}'`]]]
      : [['unzip', ['-q', '-o', zip, '-d', SHELL_DIR]], ['bsdtar', ['-xf', zip, '-C', SHELL_DIR]], ['python3', ['-m', 'zipfile', '-e', zip, SHELL_DIR]]];
    for (const [c, a] of tries) { if (spawnSync(c, a, { stdio: 'ignore' }).status === 0 && findIn(SHELL_DIR)) break; }
    fs.rmSync(zip, { force: true });
    const exe = findIn(SHELL_DIR); if (!exe) throw new Error('could not unpack (no unzip tool?)');
    if (process.platform !== 'win32') for (const f of fs.readdirSync(path.dirname(exe))) try { fs.chmodSync(path.join(path.dirname(exe), f), 0o755); } catch {} // python's zipfile drops the modes
  } catch (e) { console.log(`\nThe browser engine could not be fetched (${e.message}). Trying a browser installed on this PC instead.`); }
}
class Cdp {
  constructor(bin, args) {
    this.id = 0; this.wait = new Map(); this.on = new Map(); this.buf = '';
    this.p = spawn(bin, [...args, '--remote-debugging-pipe'], { stdio: ['ignore', 'ignore', opt.verbose ? 'inherit' : 'ignore', 'pipe', 'pipe'] });
    this.p.on('exit', c => { log('Chromium exited', c); process.exit(1); }); // run under a supervisor (README)
    this.p.stdio[4].on('data', d => {
      this.buf += d.toString(); let i;
      while ((i = this.buf.indexOf('\0')) >= 0) {
        const m = JSON.parse(this.buf.slice(0, i)); this.buf = this.buf.slice(i + 1);
        if (m.id !== undefined) { const w = this.wait.get(m.id); this.wait.delete(m.id); m.error ? w.no(new Error(m.error.message)) : w.ok(m.result); }
        else (this.on.get(m.method) || []).forEach(f => f(m.params, m.sessionId));
      }
    });
  }
  send(method, params = {}, sessionId) {
    const id = ++this.id; this.p.stdio[3].write(JSON.stringify({ id, method, params, sessionId }) + '\0');
    return new Promise((ok, no) => this.wait.set(id, { ok, no }));
  }
  listen(method, f) { (this.on.get(method) || this.on.set(method, []).get(method)).push(f); }
}

// ---- the browser's only way out: a loopback proxy that refuses non-public addresses (checked after DNS, connects to
// the checked address itself, so DNS rebinding cannot slip a private address in) --------------------------------------
const BLOCK = new net.BlockList();
for (const [a, n] of [['0.0.0.0', 8], ['10.0.0.0', 8], ['100.64.0.0', 10], ['127.0.0.0', 8], ['169.254.0.0', 16], ['172.16.0.0', 12],
  ['192.0.0.0', 24], ['192.168.0.0', 16], ['198.18.0.0', 15], ['224.0.0.0', 3]]) BLOCK.addSubnet(a, n, 'ipv4');
for (const [a, n] of [['::', 127], ['fc00::', 7], ['fe80::', 10], ['ff00::', 8]]) BLOCK.addSubnet(a, n, 'ipv6');
function blocked(ip) {
  const v4 = ip.match(/^::ffff:(\d+\.\d+\.\d+\.\d+)$/i); if (v4) ip = v4[1];
  return BLOCK.check(ip, net.isIPv6(ip) ? 'ipv6' : 'ipv4');
}
async function resolvePublic(host) { // -> {address, family}; throws when blocked / unknown
  host = host.replace(/^\[|\]$/g, '');
  const all = net.isIP(host) ? [{ address: host, family: net.isIP(host) }] : await dns.lookup(host, { all: true });
  if (!opt.allowPrivate && all.some(a => blocked(a.address))) throw new Error('blocked address');
  return all[0];
}
function startProxy() {
  const srv = http.createServer(async (req, res) => { // plain http: the request line holds the absolute URL
    try {
      const u = new URL(req.url); if (u.protocol !== 'http:') throw new Error('scheme');
      const a = await resolvePublic(u.hostname), h = { ...req.headers }; delete h['proxy-connection']; delete h['proxy-authorization'];
      const up = http.request({ host: a.address, family: a.family, port: u.port || 80, method: req.method, path: u.pathname + u.search, headers: h, setHost: false },
        r => { res.writeHead(r.statusCode, r.rawHeaders); r.pipe(res); });
      up.on('error', () => res.destroy()); req.pipe(up);
    } catch { res.writeHead(403, { 'content-type': 'text/html' }).end('<h1>Address not allowed</h1>'); }
  });
  srv.on('connect', async (req, sock, head) => { // https / wss
    sock.on('error', () => {});
    try {
      const i = req.url.lastIndexOf(':'), port = +req.url.slice(i + 1), a = await resolvePublic(req.url.slice(0, i));
      if (!(port > 0 && port < 65536)) throw new Error('port');
      const up = net.connect(port, a.address, () => { sock.write('HTTP/1.1 200 Connection Established\r\n\r\n'); up.write(head); up.pipe(sock); sock.pipe(up); });
      up.on('error', () => sock.destroy()); sock.on('close', () => up.destroy());
    } catch { sock.end('HTTP/1.1 403 Forbidden\r\n\r\n'); }
  });
  return new Promise(ok => srv.listen(0, '127.0.0.1', () => ok(srv.address().port)));
}

// ---- the page --------------------------------------------------------------------------------------------------------
const UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Mobile Safari/537.36';
const DEEP_ACTIVE = 'let e=document.activeElement;while(e&&e.shadowRoot&&e.shadowRoot.activeElement)e=e.shadowRoot.activeElement;';
const FOCUS_JS = `(()=>{${DEEP_ACTIVE}const ed=!!e&&(e.isContentEditable||e.tagName==='TEXTAREA'||(e.tagName==='INPUT'&&!/^(button|submit|reset|checkbox|radio|file|image|range|color|hidden)$/i.test(e.type)));
return ed?[1,e.type==='password'?1:0,String(e.isContentEditable?e.innerText:e.value||'').slice(0,512)]:[0,0,''];})()`;
const SELECT_JS = `(()=>{${DEEP_ACTIVE}if(e&&e.select)e.select();else if(e&&e.isContentEditable)document.execCommand('selectAll');})()`;
const KEYS = { 1: ['Enter', 13, '\r'], 2: ['Backspace', 8], 3: ['Tab', 9], 4: ['Escape', 27], 5: ['ArrowLeft', 37], 6: ['ArrowUp', 38], // abi/web_fb_box.h WFB_K_*
  7: ['ArrowRight', 39], 8: ['ArrowDown', 40], 9: ['PageUp', 33], 10: ['PageDown', 34], 11: ['Home', 36], 12: ['End', 35] };
function target(text) { // the address bar's text -> URL, or null (only http / https)
  text = text.trim(); if (!text || text.length > 2048) return null;
  if (/^[a-z][a-z0-9+.-]*:/i.test(text) && !/^[^\s/:]+\.[^\s/:]+:\d+/.test(text)) {
    try { const u = new URL(text); return u.protocol === 'http:' || u.protocol === 'https:' ? u.href : null; } catch { return null; }
  }
  if (/\s/.test(text) || !/^[^/]+\.[a-z0-9-]{2,}(:\d+)?(\/.*)?$/i.test(text)) return 'https://duckduckgo.com/?q=' + encodeURIComponent(text);
  try { return new URL('https://' + text).href; } catch { return null; }
}

const st = { w: 432, h: 600, zoom: 1, url: '', title: '', loading: 0, load: 0, back: 0, fwd: 0, ed: 0, pw: 0, val: '', cursor: 0, err: 0, down: 0 };
let cdp, sid, targetId, sess = null, latest = null, ref = null, forceFull = true, seq = 0, inflight = [], pumping = false, lastSend = 0;
let bucket = 0, bucketAt = Date.now(), stats = { frames: 0, bytes: 0, rects: 0, encMs: 0, rtt: 0, acks: 0 };
const page = (m, p) => cdp.send(m, p, sid);

async function openPage() {
  ({ targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' }));
  ({ sessionId: sid } = await cdp.send('Target.attachToTarget', { targetId, flatten: true }));
  await page('Page.enable');
  await page('Emulation.setUserAgentOverride', { userAgent: UA, platform: 'Linux armv8l' });
  await page('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 1 });
  await cdp.send('Browser.setDownloadBehavior', { behavior: 'deny' });
  // YouTube / Google cookie consent, answered "reject all" (SOCS=CAI): the profile is new on every server start, so the
  // dialog came up every time and the player did not start under it (owner 2026-12-04: "youtube video ... sie nie odpala")
  await cdp.send('Storage.setCookies', { cookies: ['.youtube.com', '.google.com'].map((domain) =>
    ({ name: 'SOCS', value: 'CAI', domain, path: '/', secure: true, sameSite: 'Lax' })) }); // browser-wide, no Network events
  await viewport();
  await page('Page.startScreencast', { format: 'png', everyNthFrame: 1, maxWidth: st.w, maxHeight: st.h });
  await page('Page.navigate', { url: opt.home });
  // the tab was made on about:blank: drop it from the history, else Back from the start page lands on a white page with
  // no way to tell (live 2026-12-04: "co się stało z web browser", the block held about:blank, flags FORWARD only)
  // The start page commits after a process swap (calls fail meanwhile): wait for it, then keep only that entry.
  for (let i = 0; i < 25; i++) {
    try { const h = await page('Page.getNavigationHistory');
      if (h.entries[h.currentIndex]?.url !== 'about:blank') { await page('Page.resetNavigationHistory'); break; } } catch {}
    await new Promise((r) => setTimeout(r, 200)); }
}
async function viewport() {
  await page('Emulation.setDeviceMetricsOverride', { width: Math.round(st.w / st.zoom), height: Math.round(st.h / st.zoom), deviceScaleFactor: st.zoom, mobile: true });
  ref = null; forceFull = true;
}
async function capture() { // a frame now (a new session / refresh on a page that is not changing)
  try { const r = await page('Page.captureScreenshot', { format: 'png' }); if (!latest) latest = Buffer.from(r.data, 'base64'); pump(); } catch {}
}

// ---- state (url / title / loading / history / focused field) -> S_STATE when it changed --------------------------------
let stateKey = '';
async function refreshState() {
  try {
    const h = await page('Page.getNavigationHistory'), cur = h.entries[h.currentIndex] || {};
    st.url = cur.url || ''; st.title = cur.title || st.title; st.back = h.currentIndex > 0 ? 1 : 0; st.fwd = h.currentIndex < h.entries.length - 1 ? 1 : 0;
  } catch {}
  sendState();
}
async function refreshFocus() {
  try { const r = await page('Runtime.evaluate', { expression: FOCUS_JS, returnByValue: true }); [st.ed, st.pw, st.val] = r.result.value; } catch {}
  sendState();
}
function sendState() { // body: u32 flags (abi/web_fb_box.h WFB_F_* + 0x100 password field), u16 load 0..1000, u16 cursor WFB_CUR_*,
  // i32 err WEB_E_*, u16 url / title / field lengths, u16 0, then the three UTF-8 strings
  const key = JSON.stringify([st.url, st.title, st.loading, st.load, st.back, st.fwd, st.ed, st.pw, st.val, st.cursor, st.err]);
  if (!sess || key === stateKey) return; stateKey = key;
  const u = Buffer.from(st.url.slice(0, 1000)), t = Buffer.from(st.title.slice(0, 250)), v = Buffer.from(st.pw ? '' : st.val.slice(0, 250));
  const b = Buffer.alloc(20 + u.length + t.length + v.length);
  b.writeUInt32LE(st.loading | st.back << 1 | st.fwd << 2 | st.ed << 3 | (st.url.startsWith('http:') ? 16 : 0) | st.pw << 8, 0);
  b.writeUInt16LE(st.loading ? st.load : 0, 4); b.writeUInt16LE(st.cursor, 6); b.writeInt32LE(st.err, 8);
  b.writeUInt16LE(u.length, 12); b.writeUInt16LE(t.length, 14); b.writeUInt16LE(v.length, 16);
  u.copy(b, 20); t.copy(b, 20 + u.length); v.copy(b, 20 + u.length + t.length);
  sess.sock.write(msg(P.S_STATE, b));
}
const CURSOR_JS = (x, y) => `(()=>{let e=document.elementFromPoint(${x},${y});if(!e)return 0;
if(e.closest('a[href],button,select,summary,label,[role=button],[role=link],[onclick]'))return 1;
const c=getComputedStyle(e).cursor;return c==='pointer'?1:c==='text'||e.isContentEditable||/^(INPUT|TEXTAREA)$/.test(e.tagName)?2:0;})()`;
let curTimer = null;
function cursorSoon(x, y) { // the cursor kind under the pointer, at most every 80 ms
  clearTimeout(curTimer);
  curTimer = setTimeout(async () => { try { const r = await page('Runtime.evaluate', { expression: CURSOR_JS(x, y), returnByValue: true }); st.cursor = r.result.value | 0; sendState(); } catch {} }, 80);
}
const NET_ERR = [[/NAME_NOT_RESOLVED|NAME_RESOLUTION/, -2], [/TIMED_OUT/, -4], [/CERT|SSL/, -5], [/TOO_MANY_REDIRECTS/, -6],
  [/TUNNEL_CONNECTION_FAILED|BLOCKED|INVALID_URL|UNKNOWN_URL_SCHEME/, -1]]; // the proxy's refusal = a tunnel failure

// ---- frames: the newest screencast picture vs what the client has (ref) -> changed rectangles as JPEG ------------------
async function pump() {
  if (pumping) return; pumping = true;
  try {
    while (sess && latest && inflight.length < MAX_INFLIGHT && sess.sock.writableLength < 1 << 21) {
      const gap = lastSend + 1000 / opt.fps - Date.now(); if (gap > 0) { await new Promise(r => setTimeout(r, gap)); continue; }
      const now = Date.now(); bucket = Math.min(opt.maxBps, bucket + (now - bucketAt) * opt.maxBps / 1000); bucketAt = now;
      if (bucket < 0) { await new Promise(r => setTimeout(r, -bucket * 1000 / opt.maxBps)); continue; }
      const png = latest; latest = null; const t0 = performance.now();
      const { w, h, px } = decodePng(png);
      if (w !== st.w || h !== st.h) { if (opt.verbose) log('frame', w, h, 'not the viewport yet'); continue; }
      let rects = forceFull || !ref ? [{ x: 0, y: 0, w, h }] : dirtyRects(px, ref, w, h);
      if (!rects.length) continue;
      if (rects.length > 16) { // many small ones: one bounding box costs fewer JPEG headers
        const x0 = Math.min(...rects.map(r => r.x)), y0 = Math.min(...rects.map(r => r.y));
        rects = [{ x: x0, y: y0, w: Math.max(...rects.map(r => r.x + r.w)) - x0, h: Math.max(...rects.map(r => r.y + r.h)) - y0 }];
      }
      const parts = [], head = Buffer.alloc(8); head.writeUInt32LE(++seq, 0); head.writeUInt16LE(rects.length, 4); head.writeUInt16LE(forceFull ? 1 : 0, 6);
      for (const r of rects) {
        const j = encodeJpeg(px, w, r.x, r.y, r.w, r.h, opt.quality, opt.sub), rh = Buffer.alloc(12);
        rh.writeUInt16LE(r.x, 0); rh.writeUInt16LE(r.y, 2); rh.writeUInt16LE(r.w, 4); rh.writeUInt16LE(r.h, 6); rh.writeUInt32LE(j.length, 8);
        parts.push(rh, j);
      }
      const m = msg(P.S_FRAME, Buffer.concat([head, ...parts])), enc = performance.now() - t0;
      sess.sock.write(m); ref = px; forceFull = false; lastSend = Date.now(); bucket -= m.length;
      inflight.push({ seq, at: performance.now() });
      Object.assign(stats, { frames: stats.frames + 1, bytes: stats.bytes + m.length, rects: stats.rects + rects.length, encMs: stats.encMs + enc });
      if (opt.verbose) log(`frame ${seq}: ${rects.length} rects, ${m.length} B, ${enc.toFixed(1)} ms`);
    }
  } catch (e) { log('frame error:', e.message); }
  pumping = false;
}

// ---- input from the client -------------------------------------------------------------------------------------------
async function onInput(type, b) {
  const css = v => v / st.zoom;
  if (type === P.C_ACK && b.length >= 4) {
    const s = b.readUInt32LE(0), i = inflight.findIndex(f => f.seq === s);
    if (i >= 0) { stats.rtt += performance.now() - inflight[i].at; stats.acks++; inflight.splice(0, i + 1); }
    return pump();
  }
  if (type === P.C_PING) return sess.sock.write(msg(P.S_PONG, b.subarray(0, 16)));
  if (type === P.C_REFRESH) { forceFull = true; return capture(); }
  if (type !== P.C_EVENT || b.length < 16) return;
  // abi/web_fb_box.h struct WfbEv: u8 type, u8 btn, u16 key, i16 x, y, dx, dy, u32 seq; then the text of TEXT / NAV_URL (UTF-8)
  const ev = b[0], key = b.readUInt16LE(2), x = css(b.readInt16LE(4)), y = css(b.readInt16LE(6)), text = b.subarray(16).toString('utf8');
  const button = ['left', 'middle', 'right'][b[1]] || 'left';
  if (ev === 1) { await page('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, ...(st.down ? { button: 'left', buttons: 1 } : {}) }); cursorSoon(x, y); }
  else if (ev === 2) { st.down = 1; await page('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button, buttons: 1, clickCount: 1 }); }
  else if (ev === 3) { st.down = 0; await page('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button, buttons: 0, clickCount: 1 }); setTimeout(refreshFocus, 150); }
  else if (ev === 4) await page('Input.dispatchMouseEvent', { type: 'mouseWheel', x, y, deltaX: css(b.readInt16LE(8)), deltaY: css(b.readInt16LE(10)) });
  else if (ev === 5 && KEYS[key]) {
    const [k, code, txt] = KEYS[key], base = { key: k, code: k, windowsVirtualKeyCode: code };
    await page('Input.dispatchKeyEvent', { type: txt ? 'keyDown' : 'rawKeyDown', ...base, ...(txt ? { text: txt } : {}) });
    await page('Input.dispatchKeyEvent', { type: 'keyUp', ...base });
    setTimeout(refreshFocus, 100);
  } else if (ev === 6) { // the field's new value (the PS5 keyboard's text): select what is there, type over it
    await page('Runtime.evaluate', { expression: SELECT_JS });
    if (text) await page('Input.insertText', { text }); else await onInput(P.C_EVENT, Buffer.from([5, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])); // empty: Backspace
    setTimeout(refreshFocus, 100);
  } else if (ev === 7) {
    if (key === 1 || key === 6) {
      const url = key === 6 ? opt.home : target(text);
      if (!url) { st.err = -1; return sendState(); }
      st.err = 0; const r = await page('Page.navigate', { url });
      if (r.errorText) { // headless Chromium shows a blank page for errors: our own, small one
        log('navigate', url, r.errorText); st.err = (NET_ERR.find(([re]) => re.test(r.errorText)) || [0, -3])[1]; sendState();
        const esc = t => t.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
        await page('Page.setDocumentContent', { frameId: targetId, html: `<meta name=viewport content="width=device-width"><body style="font:16px sans-serif;padding:24px;color:#333">
<h2>This page cannot be opened</h2><p style="word-break:break-all">${esc(url)}</p><p style="color:#888">${esc(r.errorText)}${st.err === -1 ? ' (private and local addresses are not allowed)' : ''}</p>` }).catch(() => {});
      }
    } else if (key === 2 || key === 3) {
      const h = await page('Page.getNavigationHistory'), e = h.entries[h.currentIndex + (key === 2 ? -1 : 1)];
      if (e) await page('Page.navigateToHistoryEntry', { entryId: e.id });
    } else if (key === 4) await page('Page.reload', { ignoreCache: false });
    else if (key === 5) await page('Page.stopLoading');
  }
}

// ---- sessions --------------------------------------------------------------------------------------------------------
const fails = new Map(); let pending = 0; // ip -> {n, until}
function serve(sock) {
  const ip = sock.remoteAddress || '?', f = fails.get(ip);
  if ((f && f.until > Date.now()) || pending >= MAX_PENDING) return sock.destroy();
  pending++; sock.setNoDelay(true); sock.on('error', () => {});
  const nonce = crypto.randomBytes(16), hello = Buffer.alloc(24); hello.writeUInt32LE(P.MAGIC, 0); hello.writeUInt32LE(P.VER, 4); nonce.copy(hello, 8);
  sock.write(msg(P.S_HELLO, hello));
  let me = null, buf = Buffer.alloc(0), win = Date.now(), count = 0;
  const timer = setTimeout(() => sock.destroy(), AUTH_MS);
  let dead = false; const fail = why => { dead = true; const g = fails.get(ip) || { n: 0, until: 0 }; g.n++; if (g.n >= 5) g.until = Date.now() + 60000, g.n = 0; fails.set(ip, g);
    log(`auth refused from ${ip}: ${why}`); sock.end(errMsg(E.AUTH, 'authentication failed')); };
  sock.on('close', () => { clearTimeout(timer); if (!me) pending--; if (me && sess === me) { sess = null; log('session closed', ip, statLine()); } });
  let chain = Promise.resolve(); // messages are handled one after another, in order
  const handle = async (type, b) => {
    if (dead) return;
    if (!me) { // AUTH: u32 ver, u16 w, u16 h, u16 zoom*100, u16 flags, mac[32] = HMAC-SHA256(token, "LWR1" + nonce)
      if (type !== P.C_AUTH || b.length !== 44) return fail('not an AUTH');
      const mac = crypto.createHmac('sha256', TOKEN).update(Buffer.concat([Buffer.from('LWR1'), nonce])).digest();
      if (!crypto.timingSafeEqual(mac, b.subarray(12, 44))) return fail('wrong token');
      const w = b.readUInt16LE(4), h = b.readUInt16LE(6), z = b.readUInt16LE(8) / 100;
      if (b.readUInt32LE(0) !== P.VER || w < 64 || h < 64 || w > MAX_W || h > MAX_H || !(z >= 1 && z <= 3)) return sock.end(errMsg(E.PROTO, 'bad viewport / version'));
      clearTimeout(timer); pending--; fails.delete(ip);
      if (sess) { sess.sock.end(errMsg(E.REPLACED, 'another client connected')); log('session replaced'); }
      me = sess = { sock, ip }; inflight = []; stateKey = ''; stats = { frames: 0, bytes: 0, rects: 0, encMs: 0, rtt: 0, acks: 0, t0: Date.now() };
      if (w !== st.w || h !== st.h || z !== st.zoom) { Object.assign(st, { w, h, zoom: z }); await viewport();
        await page('Page.stopScreencast'); await page('Page.startScreencast', { format: 'png', everyNthFrame: 1, maxWidth: w, maxHeight: h }); }
      forceFull = true; log(`session from ${ip}: ${w}x${h} zoom ${z}`);
      const r = Buffer.alloc(8); r.writeUInt16LE(w, 0); r.writeUInt16LE(h, 2); r.writeUInt32LE(opt.fps, 4); sock.write(msg(P.S_READY, r));
      refreshState(); refreshFocus(); return capture();
    }
    if (sess === me) try { await onInput(type, b); } catch (e) { if (opt.verbose) log('input error', e.message); }
  };
  sock.on('data', d => {
    buf = Buffer.concat([buf, d]);
    while (buf.length >= 8) {
      const type = buf.readUInt32LE(0), n = buf.readUInt32LE(4);
      if (n > MAX_IN) { sock.end(errMsg(E.PROTO, 'message too big')); return sock.destroy(); }
      if (buf.length < 8 + n) break;
      const b = buf.subarray(8, 8 + n); buf = buf.subarray(8 + n);
      if (Date.now() - win >= 1000) win = Date.now(), count = 0;
      if (++count > 400) { log('rate limit', ip); sock.end(errMsg(E.RATE, 'too many messages')); return sock.destroy(); }
      chain = chain.then(() => handle(type, b));
    }
  });
}
const statLine = () => { const s = (Date.now() - (stats.t0 || Date.now())) / 1000 || 1;
  return `${stats.frames} frames ${(stats.bytes / 1024).toFixed(0)} KB in ${s.toFixed(0)} s (${(stats.bytes / 1024 / s).toFixed(1)} KB/s), ` +
    `encode ${(stats.encMs / (stats.frames || 1)).toFixed(1)} ms/frame, ack rtt ${(stats.rtt / (stats.acks || 1)).toFixed(1)} ms`; };

if (env.WR_SELFTEST === '1') { // the URL rules and the address filter (security): node server.mjs with WR_SELFTEST=1
  const eq = (a, b) => { if (a !== b) { console.error('FAIL', a, '!=', b); process.exit(1); } };
  eq(target('example.com'), 'https://example.com/'); eq(target('http://a.b/x?y'), 'http://a.b/x?y'); eq(target('file:///etc/passwd'), null);
  eq(target('javascript:alert(1)'), null); eq(target('chrome://settings'), null); eq(target('gta 6 map'), 'https://duckduckgo.com/?q=gta%206%20map');
  eq(target('en.wikipedia.org/wiki/Miami'), 'https://en.wikipedia.org/wiki/Miami'); eq(target('localhost'), 'https://duckduckgo.com/?q=localhost');
  eq(target('example.com:8080/a'), 'https://example.com:8080/a'); eq(target(''), null);
  for (const ip of ['127.0.0.1', '10.1.2.3', '192.168.1.42', '169.254.169.254', '172.20.0.1', '::1', 'fe80::1', 'fd00::5', '::ffff:192.168.1.1', '0.0.0.0', '100.64.1.1'])
    eq(blocked(ip), true);
  for (const ip of ['8.8.8.8', '208.80.154.224', '2606:4700::1111', '172.32.0.1']) eq(blocked(ip), false);
  console.log('selftest ok'); process.exit(0);
}

// ---- start -----------------------------------------------------------------------------------------------------------
const proxyPort = await startProxy();
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'webrender-'));
process.on('exit', () => fs.rmSync(profile, { recursive: true, force: true }));
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => process.exit(0));
await fetchShell();
const CHROME_BIN = findChrome();
cdp = new Cdp(CHROME_BIN, [
  '--headless', '--disable-gpu', '--no-first-run', // --disable-gpu: an installed Chrome waits for the display's vsync without it (0 frames, r46)
  '--no-default-browser-check', `--user-data-dir=${profile}`, '--hide-scrollbars', '--mute-audio',
  `--proxy-server=http://127.0.0.1:${proxyPort}`, '--proxy-bypass-list=<-loopback>', '--disable-quic',
  '--force-webrtc-ip-handling-policy=disable_non_proxied_udp', '--disable-background-networking', '--disable-sync',
  ...(process.getuid && process.getuid() === 0 ? ['--no-sandbox'] : []), // root on a VPS: Chromium refuses its sandbox
  ...(env.WR_CHROME_ARGS ? env.WR_CHROME_ARGS.split(' ').filter(Boolean) : []), // extra browser flags (troubleshooting)
]);
cdp.listen('Page.screencastFrame', (p, s) => { if (s !== sid) return; cdp.send('Page.screencastFrameAck', { sessionId: p.sessionId }, sid); latest = Buffer.from(p.data, 'base64'); pump(); });
cdp.listen('Page.javascriptDialogOpening', (p, s) => s === sid && page('Page.handleJavaScriptDialog', { accept: true }).catch(() => {}));
cdp.listen('Page.frameStartedLoading', (p, s) => { if (s === sid && p.frameId === targetId) st.loading = 1, st.load = 100, sendState(); });
cdp.listen('Page.domContentEventFired', (p, s) => { if (s === sid) st.load = 700, sendState(); });
cdp.listen('Page.frameStoppedLoading', (p, s) => { if (s === sid && p.frameId === targetId) st.loading = 0, refreshState(); });
cdp.listen('Page.frameNavigated', (p, s) => { if (s === sid && !p.frame.parentId) st.title = '', st.ed = st.pw = 0, st.val = '', refreshState(); });
cdp.listen('Page.navigatedWithinDocument', (p, s) => s === sid && refreshState());
cdp.listen('Target.targetInfoChanged', p => { const t = p.targetInfo;
  if (t.targetId === targetId) { st.title = t.title; st.url = t.url; sendState(); }
  else if (t.type === 'page' && t.openerId === targetId && /^https?:/.test(t.url)) { // a popup / target=_blank: open it here instead
    cdp.send('Target.closeTarget', { targetId: t.targetId }).catch(() => {}); page('Page.navigate', { url: t.url }).catch(() => {}); } });
cdp.listen('Inspector.targetCrashed', (p, s) => { if (s === sid) { log('page crashed, reloading'); page('Page.reload').catch(() => {}); } });
await cdp.send('Target.setDiscoverTargets', { discover: true });
await openPage();
const srv = net.createServer(serve);
srv.on('error', e => { console.error(e.code === 'EADDRINUSE' ? `port ${opt.port} is in use: the server is already running, or set WR_PORT` : String(e)); process.exit(3); });
srv.listen(opt.port, opt.bind, () => {
  log(`webrender on ${opt.bind}:${opt.port} (Chromium ${CHROME_BIN}${chromeNote}, proxy 127.0.0.1:${proxyPort}${opt.allowPrivate ? ', PRIVATE ADDRESSES ALLOWED' : ''})`);
  // r46: the three lines the PS5 needs, as a file to copy (the PC's first LAN address; WR_HOST if that is the wrong one)
  const lan = Object.values(os.networkInterfaces()).flat().filter(a => a && a.family === 'IPv4' && !a.internal).map(a => a.address);
  const host = env.WR_HOST || lan.find(a => /^(192\.168|10|172\.(1[6-9]|2\d|3[01]))\./.test(a)) || lan[0] || '127.0.0.1';
  const cfg = path.join(HERE, 'webrender.cfg');
  try { fs.writeFileSync(cfg, `host=${host}\nport=${opt.port}\ntoken=${TOKEN}\n`); } catch (e) { log('could not write', cfg, String(e)); }
  console.log(`\nReady. Copy this file to the PS5 as /data/leonida/webrender.cfg (FTP), then restart the game and send the Leonida loader:\n  ${cfg}\n` +
    `This PC: ${host}${lan.length > 1 ? ' (other addresses: ' + lan.filter(a => a !== host).join(', ') + '; WR_HOST=... picks one)' : ''}. Keep this window open while you play.\n`);
});
setInterval(() => { if (sess && stats.frames) log('stats:', statLine()); }, 10000).unref();
