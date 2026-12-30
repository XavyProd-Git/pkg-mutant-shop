// codec.mjs: what the renderer needs on pixels, with no npm packages: PNG -> RGBA (Chrome's screencast frames),
// changed tiles -> rectangles, rectangle -> baseline JPEG (the helper decodes it with tools/airplay_rx/jpeg.c, which
// takes baseline Huffman only). Written from the PNG spec (RFC 2083) and ITU T.81 (annex K tables).
import zlib from 'node:zlib';

// ---- PNG (8-bit RGB / RGBA, not interlaced: what Chrome writes) -> {w, h, px: RGBA Buffer} --------------------------
export function decodePng(buf) {
  if (buf.readUInt32BE(0) !== 0x89504e47) throw new Error('not a PNG');
  let w = 0, h = 0, ct = 0; const idat = [];
  for (let p = 8; p + 8 <= buf.length;) {
    const n = buf.readUInt32BE(p), t = buf.toString('latin1', p + 4, p + 8), d = buf.subarray(p + 8, p + 8 + n);
    if (t === 'IHDR') {
      w = d.readUInt32BE(0), h = d.readUInt32BE(4), ct = d[9];
      if (d[8] !== 8 || (ct !== 2 && ct !== 6) || d[12]) throw new Error('PNG type not supported');
    } else if (t === 'IDAT') idat.push(d);
    else if (t === 'IEND') break;
    p += 12 + n;
  }
  const bpp = ct === 6 ? 4 : 3, stride = w * bpp, raw = zlib.inflateSync(Buffer.concat(idat));
  if (raw.length < h * (stride + 1)) throw new Error('PNG data short');
  const px = Buffer.allocUnsafe(w * h * 4), cur = Buffer.alloc(stride), prev = Buffer.alloc(stride);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)], s = y * (stride + 1) + 1;
    for (let i = 0; i < stride; i++) {
      const x = raw[s + i], a = i >= bpp ? cur[i - bpp] : 0, b = prev[i], c = i >= bpp ? prev[i - bpp] : 0;
      let v;
      if (f === 0) v = x; else if (f === 1) v = x + a; else if (f === 2) v = x + b; else if (f === 3) v = x + ((a + b) >> 1);
      else { const pp = a + b - c, pa = Math.abs(pp - a), pb = Math.abs(pp - b), pc = Math.abs(pp - c);
        v = x + (pa <= pb && pa <= pc ? a : pb <= pc ? b : c); }
      cur[i] = v;
    }
    for (let x = 0, o = y * w * 4; x < w; x++, o += 4) {
      px[o] = cur[x * bpp], px[o + 1] = cur[x * bpp + 1], px[o + 2] = cur[x * bpp + 2], px[o + 3] = 255;
    }
    cur.copy(prev);
  }
  return { w, h, px };
}

// ---- changed tiles: the rectangles where cur differs from ref (both RGBA w x h). Greedy merge of dirty cells. -------
export function dirtyRects(cur, ref, w, h, tile = 32) {
  const tx = Math.ceil(w / tile), ty = Math.ceil(h / tile), dirty = new Uint8Array(tx * ty);
  for (let j = 0; j < ty; j++)
    for (let i = 0; i < tx; i++) {
      const x0 = i * tile * 4, x1 = Math.min(w, (i + 1) * tile) * 4;
      for (let y = j * tile, ye = Math.min(h, y + tile); y < ye; y++)
        if (cur.compare(ref, y * w * 4 + x0, y * w * 4 + x1, y * w * 4 + x0, y * w * 4 + x1)) { dirty[j * tx + i] = 1; break; }
    }
  const rects = [];
  for (let j = 0; j < ty; j++)
    for (let i = 0; i < tx; i++) {
      if (dirty[j * tx + i] !== 1) continue;
      let i2 = i; while (i2 + 1 < tx && dirty[j * tx + i2 + 1] === 1) i2++;
      let j2 = j; for (;;) { if (j2 + 1 >= ty) break; let all = 1; for (let k = i; k <= i2; k++) if (dirty[(j2 + 1) * tx + k] !== 1) { all = 0; break; } if (!all) break; j2++; }
      for (let jj = j; jj <= j2; jj++) for (let k = i; k <= i2; k++) dirty[jj * tx + k] = 2;
      const x = i * tile, y = j * tile;
      rects.push({ x, y, w: Math.min(w, (i2 + 1) * tile) - x, h: Math.min(h, (j2 + 1) * tile) - y });
    }
  return rects;
}

// ---- baseline JPEG encoder: 4:4:4 (sub 1, sharp text) or 4:2:0 (sub 2, smaller); one DC + one AC table (annex K.3
// luminance tables) for all three components, so the file carries 2 DHT and 2 DQT. ------------------------------------
const ZZ = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21,
  28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63];
const QL = [16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56, 14, 17, 22, 29, 51,
  87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92, 49, 64, 78, 87, 103, 121, 120, 101, 72, 92,
  95, 98, 112, 100, 103, 99];
const QC = [17, 18, 24, 47, 99, 99, 99, 99, 18, 21, 26, 66, 99, 99, 99, 99, 24, 26, 56, 99, 99, 99, 99, 99, 47, 66, 99, 99,
  99, 99, 99, 99, ...Array(32).fill(99)];
const DC_BITS = [0, 1, 5, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0], DC_VAL = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11];
const AC_BITS = [0, 2, 1, 3, 3, 2, 4, 3, 5, 5, 4, 4, 0, 0, 1, 0x7d];
const AC_VAL = [0x01, 0x02, 0x03, 0x00, 0x04, 0x11, 0x05, 0x12, 0x21, 0x31, 0x41, 0x06, 0x13, 0x51, 0x61, 0x07, 0x22, 0x71,
  0x14, 0x32, 0x81, 0x91, 0xa1, 0x08, 0x23, 0x42, 0xb1, 0xc1, 0x15, 0x52, 0xd1, 0xf0, 0x24, 0x33, 0x62, 0x72, 0x82, 0x09, 0x0a,
  0x16, 0x17, 0x18, 0x19, 0x1a, 0x25, 0x26, 0x27, 0x28, 0x29, 0x2a, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3a, 0x43, 0x44, 0x45,
  0x46, 0x47, 0x48, 0x49, 0x4a, 0x53, 0x54, 0x55, 0x56, 0x57, 0x58, 0x59, 0x5a, 0x63, 0x64, 0x65, 0x66, 0x67, 0x68, 0x69, 0x6a,
  0x73, 0x74, 0x75, 0x76, 0x77, 0x78, 0x79, 0x7a, 0x83, 0x84, 0x85, 0x86, 0x87, 0x88, 0x89, 0x8a, 0x92, 0x93, 0x94, 0x95, 0x96,
  0x97, 0x98, 0x99, 0x9a, 0xa2, 0xa3, 0xa4, 0xa5, 0xa6, 0xa7, 0xa8, 0xa9, 0xaa, 0xb2, 0xb3, 0xb4, 0xb5, 0xb6, 0xb7, 0xb8, 0xb9,
  0xba, 0xc2, 0xc3, 0xc4, 0xc5, 0xc6, 0xc7, 0xc8, 0xc9, 0xca, 0xd2, 0xd3, 0xd4, 0xd5, 0xd6, 0xd7, 0xd8, 0xd9, 0xda, 0xe1, 0xe2,
  0xe3, 0xe4, 0xe5, 0xe6, 0xe7, 0xe8, 0xe9, 0xea, 0xf1, 0xf2, 0xf3, 0xf4, 0xf5, 0xf6, 0xf7, 0xf8, 0xf9, 0xfa];
// every symbol the encoder emits (0x00 EOB, 0xF0 ZRL, run << 4 | size 1..10) is in the table exactly once
{ const s = new Set(AC_VAL); if (AC_VAL.length !== 162 || s.size !== 162 || !s.has(0) || !s.has(0xf0)) throw new Error('AC table');
  for (let r = 0; r < 16; r++) for (let z = 1; z <= 10; z++) if (!s.has(r << 4 | z)) throw new Error('AC table'); }

function huffCodes(bits, vals) { // symbol -> [code, length]
  const t = new Array(256); let code = 0, k = 0;
  for (let l = 1; l <= 16; l++) { for (let i = 0; i < bits[l - 1]; i++) t[vals[k++]] = [code++, l]; code <<= 1; }
  return t;
}
const DC_T = huffCodes(DC_BITS, DC_VAL), AC_T = huffCodes(AC_BITS, AC_VAL);
const COS = new Float64Array(64); // [u * 8 + x] = C(u) / 2 * cos((2x + 1) u pi / 16)
for (let u = 0; u < 8; u++) for (let x = 0; x < 8; x++) COS[u * 8 + x] = (u ? 0.5 : Math.SQRT1_2 / 2) * Math.cos((2 * x + 1) * u * Math.PI / 16);
const qCache = new Map();
function qTables(q) { // IJG quality scaling; returns [lum, chr] in natural order
  if (!qCache.has(q)) {
    const s = q < 50 ? 5000 / q : 200 - 2 * q, f = t => t.map(v => Math.min(255, Math.max(1, Math.floor((v * s + 50) / 100))));
    qCache.set(q, [f(QL), f(QC)]);
  }
  return qCache.get(q);
}

class Bits {
  constructor(n) { this.b = Buffer.allocUnsafe(n); this.n = 0; this.acc = 0; this.cnt = 0; }
  byte(v) { if (this.n >= this.b.length) { const nb = Buffer.allocUnsafe(this.b.length * 2); this.b.copy(nb); this.b = nb; } this.b[this.n++] = v; }
  put(code, len) {
    this.acc = (this.acc << len | code) >>> 0, this.cnt += len; // cnt stays < 8 + 16
    while (this.cnt >= 8) { const v = this.acc >>> (this.cnt - 8) & 255; this.byte(v); if (v === 255) this.byte(0); this.cnt -= 8; }
    this.acc &= (1 << this.cnt) - 1;
  }
  flush() { if (this.cnt) this.put((1 << (8 - this.cnt)) - 1, 8 - this.cnt); }
}

const blk = new Float64Array(64), tmp = new Float64Array(64), out = new Int32Array(64);
function block(bw, plane, pw, bx, by, qt, prevDc) { // one 8x8 block of plane (pw wide) at (bx, by) -> bits; returns its DC
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) blk[y * 8 + x] = plane[(by + y) * pw + bx + x];
  for (let y = 0; y < 8; y++) for (let u = 0; u < 8; u++) { let s = 0; for (let x = 0; x < 8; x++) s += COS[u * 8 + x] * blk[y * 8 + x]; tmp[y * 8 + u] = s; }
  for (let u = 0; u < 8; u++) for (let v = 0; v < 8; v++) { let s = 0; for (let y = 0; y < 8; y++) s += COS[v * 8 + y] * tmp[y * 8 + u]; blk[v * 8 + u] = s; }
  for (let k = 0; k < 64; k++) out[k] = Math.round(blk[ZZ[k]] / qt[ZZ[k]]);
  const cat = v => { let a = v < 0 ? -v : v, n = 0; while (a) n++, a >>= 1; return n; };
  const val = (v, n) => (v < 0 ? v + (1 << n) - 1 : v);
  const d = out[0] - prevDc, dn = cat(d);
  bw.put(DC_T[dn][0], DC_T[dn][1]); if (dn) bw.put(val(d, dn), dn);
  let run = 0;
  for (let k = 1; k < 64; k++) {
    const v = out[k];
    if (!v) { run++; continue; }
    while (run > 15) bw.put(AC_T[0xf0][0], AC_T[0xf0][1]), run -= 16;
    const n = cat(v), s = run << 4 | n; bw.put(AC_T[s][0], AC_T[s][1]); bw.put(val(v, n), n); run = 0;
  }
  if (run) bw.put(AC_T[0][0], AC_T[0][1]);
  return out[0];
}

// RGBA src (sw wide) rectangle (x, y, w, h) -> JPEG Buffer
export function encodeJpeg(src, sw, x, y, w, h, quality = 75, sub = 1) {
  const m = 8 * sub, pw = Math.ceil(w / m) * m, ph = Math.ceil(h / m) * m, cw = pw / sub, ch = ph / sub;
  const Y = new Float64Array(pw * ph), Cb = new Float64Array(cw * ch), Cr = new Float64Array(cw * ch);
  const cb = sub > 1 ? new Float64Array(pw * ph) : Cb, cr = sub > 1 ? new Float64Array(pw * ph) : Cr;
  for (let j = 0; j < ph; j++) {
    const sy = y + Math.min(j, h - 1); // the padding repeats the last row / column
    for (let i = 0; i < pw; i++) {
      const o = (sy * sw + x + Math.min(i, w - 1)) * 4, r = src[o], g = src[o + 1], b = src[o + 2], k = j * pw + i;
      Y[k] = 0.299 * r + 0.587 * g + 0.114 * b - 128;
      cb[k] = -0.168736 * r - 0.331264 * g + 0.5 * b;
      cr[k] = 0.5 * r - 0.418688 * g - 0.081312 * b;
    }
  }
  if (sub > 1)
    for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) {
      const k = 2 * j * pw + 2 * i;
      Cb[j * cw + i] = (cb[k] + cb[k + 1] + cb[k + pw] + cb[k + pw + 1]) / 4;
      Cr[j * cw + i] = (cr[k] + cr[k + 1] + cr[k + pw] + cr[k + pw + 1]) / 4;
    }
  const [ql, qc] = qTables(Math.max(1, Math.min(100, quality | 0)));
  const bw = new Bits(4096 + w * h);
  const seg = (mk, body) => { bw.byte(0xff), bw.byte(mk), bw.byte((body.length + 2) >> 8), bw.byte((body.length + 2) & 255); for (const v of body) bw.byte(v); };
  bw.byte(0xff), bw.byte(0xd8);
  seg(0xdb, [0, ...ZZ.map(k => ql[k]), 1, ...ZZ.map(k => qc[k])]);
  seg(0xc0, [8, h >> 8, h & 255, w >> 8, w & 255, 3, 1, sub << 4 | sub, 0, 2, 0x11, 1, 3, 0x11, 1]);
  seg(0xc4, [0x00, ...DC_BITS, ...DC_VAL, 0x10, ...AC_BITS, ...AC_VAL]);
  seg(0xda, [3, 1, 0x00, 2, 0x00, 3, 0x00, 0, 63, 0]);
  let dy = 0, du = 0, dv = 0;
  for (let my = 0; my < ph; my += m)
    for (let mx = 0; mx < pw; mx += m) {
      for (let by = 0; by < sub; by++) for (let bx = 0; bx < sub; bx++) dy = block(bw, Y, pw, mx + bx * 8, my + by * 8, ql, dy);
      du = block(bw, Cb, cw, mx / sub, my / sub, qc, du);
      dv = block(bw, Cr, cw, mx / sub, my / sub, qc, dv);
    }
  bw.flush(); bw.byte(0xff), bw.byte(0xd9);
  return bw.b.subarray(0, bw.n);
}
