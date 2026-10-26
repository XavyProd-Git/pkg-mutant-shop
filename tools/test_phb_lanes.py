#!/usr/bin/env python3
"""Payloads & Homebrews: which server and which console the panel is talking about - run, not read.

WHY. The owner's "different versions in each window" and "a couple of refreshes" were the panel's
own plumbing (contract 3.99.5, sections C5, D4 and E2): PHB.console written once and never cleared
when the page changed server, replies applied in whatever order they landed, a check asked for
while another ran thrown away, a chain that started on the console sending its later steps to the
PC the page had just adopted, and any update list with `items` taken as this console's.

Each case below lifts the page's real functions out of web/index.html, runs them in node against a
fake network and a fake clock, and checks what they DID - which server each request went to, what
was drawn, what was dropped. Then it breaks the fix it is about (one exact edit, which must match)
and checks that the same case now fails. A case that still passes with its fix taken out is
reported as a failure of this file.

Exit 0 when every case holds; 1 otherwise.
"""
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import check_web  # noqa: E402  (code_only and script_blocks: strings and comments blanked)

_fails = []
_n = [0]


def ok(cond, what, why=""):
    _n[0] += 1
    if not cond:
        _fails.append(what)
        line = "  FAIL: %s%s" % (what, (" - " + str(why)[:600]) if why else "")
        # A console that cannot print a mark (✕, ✓) still gets the line, with the mark replaced.
        enc = getattr(sys.stdout, "encoding", None) or "utf-8"
        print(line.encode(enc, "replace").decode(enc, "replace"))


# =================================================================================================
# THE PAGE, AS NODE CAN RUN IT
# =================================================================================================
class Page(object):
    """The page's main script, with its functions and top-level vars findable by name."""

    def __init__(self, html):
        self.html = html
        blocks = check_web.script_blocks(html)
        self.line, self.js = max(blocks, key=lambda b: len(b[1]))
        self.code, _t = check_web.code_only(self.js)
        # Every declaration found once, so lifting a hundred functions is a hundred lookups.
        self._fns = {}
        for m in re.finditer(r"(?:^|[^\w$.])function\s+([A-Za-z_$][\w$]*)\s*\(", self.code):
            if m.group(1) not in self._fns:
                self._fns[m.group(1)] = m
        self._harness = None

    def _span(self, start_brace):
        d = 0
        for j in range(start_brace, len(self.code)):
            c = self.code[j]
            if c == "{":
                d += 1
            elif c == "}":
                d -= 1
                if d == 0:
                    return j
        return -1

    def fn_span(self, name):
        m = self._fns.get(name)
        if not m:
            return None
        at = self.code.index("function", m.start())
        b = self.code.index("{", m.end())
        e = self._span(b)
        return (at, e + 1) if e > 0 else None

    def fn(self, name):
        s = self.fn_span(name)
        return self.js[s[0]:s[1]] if s else ""

    def fn_names(self, pattern):
        rx = re.compile(r"(?:%s)$" % pattern)
        return sorted(n for n in self._fns if rx.match(n))

    def var(self, name):
        m = re.search(r"(?m)^var\s+%s\s*=" % re.escape(name), self.code)
        if not m:
            return ""
        d = 0
        for j in range(m.end(), len(self.code)):
            c = self.code[j]
            if c in "{[(":
                d += 1
            elif c in "}])":
                d -= 1
            elif c == ";" and d == 0:
                return self.js[m.start():j + 1]
        return ""

    def en(self):
        """The English dictionary, key -> sentence."""
        at = self.code.index("var I18N={")
        en_at = self.code.index("en:{", at)
        e = self._span(self.code.index("{", en_at))
        block = self.js[en_at:e + 1]
        out = {}
        for m in re.finditer(r'(?<![\w$])([A-Za-z0-9_]+):"((?:[^"\\]|\\.)*)"', block):
            if m.group(1) not in out:
                out[m.group(1)] = json.loads('"' + m.group(2) + '"')
        return out


# Not lifted: they measure the header, and the panel's tests have no header.
SKIP = {"phbShiftFor", "phbAlign", "phbAlignSoon", "phbBindDrawer"}
EXTRA_FNS = ["apiAt", "api", "openPHB", "companionLost", "tryUpgrade", "resolveApi",
             "renderQueue", "qSummary", "qIdleLabel", "allTasks", "cancelTask", "retryTask",
             "queuedTaskFor", "consoleLabel", "consolePlat", "consoleName", "consoleIsPs4",
             "qConName", "qStepCons", "qRowConsole", "qChild", "qChildrenPlayable", "qOutcomeLabel",
             "qStepsLine", "qStepsTip", "qNextOf", "qNextLine"]
VARS = ["API_TIMEOUT", "PHB_HOLD_MS", "PHB", "PHB_NEVER_AUTO", "PHB_GAME_GUARD",
        "PHB_GOLDHEN_PORTS", "PHB_AUTO_MS", "PHB_ICO_GET", "PHB_ICO_AGAIN", "PHB_ICO_PAGE",
        "Q_OUT_KEY", "Q_STEP_KEY", "Q_NEXT_ORDER", "Q_NEXT_KEY"]

PRELUDE = r"""
var OUT={};
var NOW=1000000, _IMM=setImmediate;
Date.now=function(){ return NOW; };
var TIMERS=[], TID=0;
setTimeout=function(f,ms){ var id=++TID; TIMERS.push({id:id,f:f,at:NOW+(ms||0)}); return id; };
clearTimeout=function(id){ TIMERS=TIMERS.filter(function(x){ return x.id!==id; }); };
setInterval=function(){ return 0; };
clearInterval=function(){};
function micro(){ return new Promise(function(r){ _IMM(r); }); }
async function settle(n){ for(var i=0;i<(n||60);i++) await micro(); }
async function advance(ms){
  var end=NOW+ms;
  for(var guard=0;guard<200000;guard++){
    await settle(4);
    TIMERS.sort(function(a,b){ return (a.at-b.at)||(a.id-b.id); });
    var x=TIMERS[0];
    if(!x || x.at>end) break;
    TIMERS.shift(); if(x.at>NOW) NOW=x.at;
    try{ x.f(); }catch(e){ OUT.timerThrow=String(e&&e.stack||e); }
  }
  NOW=end; await settle();
}
/* ---- a DOM small enough to read ---- */
function FakeEl(tag,cls){
  this.tagName=String(tag||"div").toUpperCase(); this.className=cls||""; this.attrs={};
  this.children=[]; this.style={setProperty:function(k,v){ this[k]=String(v); }};
  this._html=""; this._text=""; this.parentNode=null;
  this.firstChild=null; this.parts={}; this.disabled=false; var self=this;
  this.classList={
    add:function(c){ if((" "+self.className+" ").indexOf(" "+c+" ")<0) self.className=(self.className+" "+c).replace(/^\s+/,""); },
    remove:function(c){ self.className=(" "+self.className+" ").split(" "+c+" ").join(" ").replace(/^\s+|\s+$/g,""); },
    contains:function(c){ return (" "+self.className+" ").indexOf(" "+c+" ")>=0; }
  };
}
Object.defineProperty(FakeEl.prototype,"innerHTML",{get:function(){ return this._html; },
  set:function(v){
    this._html=String(v); this.children=[]; this.firstChild=this._html?{}:null; this.parts={};
    var re=/class="([^"]+)"/g, m;
    while((m=re.exec(this._html))){ var cs=m[1].split(/\s+/);
      for(var i=0;i<cs.length;i++) if(!this.parts[cs[i]]) this.parts[cs[i]]=new FakeEl("div",m[1]); }
    var ri=/id="([^"]+)"/g;
    while((m=ri.exec(this._html))) if(!this.parts["#"+m[1]]) this.parts["#"+m[1]]=new FakeEl("button","");
    if(/<i><\/i>/.test(this._html)) this.parts["i"]=new FakeEl("i","");
  }});
Object.defineProperty(FakeEl.prototype,"textContent",{get:function(){ return this._text; },
  set:function(v){ this._text=String(v); }});
FakeEl.prototype.setAttribute=function(k,v){ this.attrs[k]=String(v); };
FakeEl.prototype.getAttribute=function(k){ return (k in this.attrs)?this.attrs[k]:null; };
FakeEl.prototype.removeAttribute=function(k){ delete this.attrs[k]; };
FakeEl.prototype.appendChild=function(c){ this.children.push(c); c.parentNode=this; this.firstChild=this.children[0]; return c; };
FakeEl.prototype.removeChild=function(c){ var i=this.children.indexOf(c); if(i>=0) this.children.splice(i,1); c.parentNode=null; this.firstChild=this.children[0]||null; return c; };
FakeEl.prototype.insertBefore=function(c,ref){ var i=this.children.indexOf(c); if(i>=0) this.children.splice(i,1);
  var j=ref?this.children.indexOf(ref):-1; if(j<0) this.children.push(c); else this.children.splice(j,0,c);
  c.parentNode=this; this.firstChild=this.children[0]; return c; };
FakeEl.prototype.querySelector=function(sel){
  sel=String(sel);
  var m=/\[data-(id|qid)="((?:[^"\\]|\\.)*)"\]/.exec(sel);
  if(m){ var key="data-"+m[1], val=m[2].replace(/\\"/g,'"');
    for(var i=0;i<this.children.length;i++) if(this.children[i].getAttribute(key)===val) return this.children[i];
    return null; }
  var last=sel.replace(/^\s+|\s+$/g,"").split(/[\s>]+/).pop();
  if(last==="i") return this.parts["i"]||null;
  if(last.charAt(0)==="#") return this.parts[last]||null;
  if(last.charAt(0)==="."){ var k=last.slice(1); if(this.parts[k]) return this.parts[k];
    for(var j=0;j<this.children.length;j++) if(this.children[j].classList.contains(k)) return this.children[j]; }
  return null;
};
FakeEl.prototype.querySelectorAll=function(){ return []; };
var DOM={};
function $(s){ return DOM[s]||null; }
function el(tag,cls){ return new FakeEl(tag,cls); }
function tile(){ var b=new FakeEl("button","row modtile phbtile tip");
  b.innerHTML='<span class="n"></span><span class="m"></span><span class="ch" style="display:none"></span>'; return b; }
/* ---- the page's world ---- */
var API="", API_ORIGIN="", API_PINNED=false, APP_VERSION="3.99.5";
var PROFILE={ps5:false,onConsole:false,consoleApi:"",platform:""};
var state={games:[],consoles:[],consoleById:{},queue:[],serverTasks:[],onConsole:false,health:null,console:""};
var _pcMiss=0, _pcLost=false;
var TOASTS=[], POLLQ=0, PAINTS=0, FETCHES=[];
function toast(m,k){ TOASTS.push([String(m),k||""]); }
function pollQueue(){ POLLQ++; }
function t(k){ return (k in EN)?EN[k]:k; }
function tsub(k,v){ var s=t(k),p; for(p in v){ if(!v.hasOwnProperty(p)) continue; s=s.split("{"+p+"}").join(String(v[p]==null?"":v[p])); } return s; }
function esc(s){ return String(s==null?"":s); }
function gb(n){ return String(n); }
function errText(r,f){ return (r&&(r.error||r.message))||f||"x"; }
function placeMenu(){} function phbAlignSoon(){} function mobSync(){}
function driveLabelOf(d){ return "drive "+d; }
function ghostShield(){} function pushPanel(){} function _showPHB(v){ if(!v) PHB.open=false; }
function paintPcOnly(){} function setConn(){} function loadLibrary(){} function loadDevices(){}
function loadStorage(){} function loadConsoles(){} function refreshHealth(){} function onConsoleBadge(){ state.onConsole=true; }
var LS={}; var localStorage={getItem:function(k){ return (k in LS)?LS[k]:null; },
  setItem:function(k,v){ LS[k]=String(v); }, removeItem:function(k){ delete LS[k]; }};
var FJT=function(){ return Promise.reject(new Error("no")); };
function fetchJSONTimeout(u,ms){ return FJT(u,ms); }
function resolveApiFrom(done){ done(); }
/* ---- the network: NET(url, opts) answers; every request is kept in FETCHES ---- */
var NET=function(){ return {ok:true}; };
function fetch(url,opts){
  url=String(url); FETCHES.push({url:url,method:(opts&&opts.method)||"GET",body:(opts&&opts.body)||null});
  var r; try{ r=NET(url,opts||{}); }catch(e){ return Promise.reject(e); }
  return Promise.resolve(r).then(function(o){
    if(o && o.__reject) throw new Error(o.__reject);
    var st=(o&&o.__status)||200;
    /* {__text:"..."} is a file's own bytes - what /api/fs/read sends - rather than JSON */
    /* {__bytes:"..."} is a file's bytes, one character per byte: text() decodes them as UTF-8, the
       way a browser does, and arrayBuffer() hands them over untouched */
    function raw(){ return (o&&typeof o.__bytes==="string")?Buffer.from(o.__bytes,"latin1")
                          :Buffer.from((o&&typeof o.__text==="string")?o.__text:JSON.stringify(o),"utf8"); }
    return {ok:st<400,status:st,json:function(){ return Promise.resolve(o); },
            text:function(){ return Promise.resolve((o&&typeof o.__bytes==="string")?raw().toString("utf8")
                                                    :(o&&typeof o.__text==="string")?o.__text:JSON.stringify(o)); },
            arrayBuffer:function(){ var b=raw(); return Promise.resolve(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)); }};
  });
}
/* what a request carried, as text: a body sent as bytes is read back one character per byte */
function bodyText(b){ return (b instanceof Uint8Array)?Buffer.from(b).toString("latin1"):String(b==null?"":b); }
var PC="http://pc:8710";
function baseOf(u){ return u.indexOf(PC)===0?"pc":(u.indexOf("https://")===0?"web":"console"); }
function pathOf(u){ return u.indexOf(PC)===0?u.slice(PC.length):u; }
function urls(pred){ return FETCHES.filter(function(f){ return !pred||pred(f); }).map(function(f){ return f.url; }); }
function deferred(){ var d={}; d.p=new Promise(function(res,rej){ d.res=res; d.rej=rej; }); return d; }
"""


def harness(page, extra_vars=None):
    if page._harness is not None and not extra_vars:
        return page._harness
    names = [n for n in page.fn_names(r"phb\w*") if n not in SKIP] + EXTRA_FNS
    parts = []
    for n in names:
        s = page.fn(n)
        if s:
            parts.append(s)
    vs = []
    for v in VARS + list(extra_vars or []):
        s = page.var(v)
        if s:
            vs.append(s)
    en = page.en()
    out = (PRELUDE + "var EN=" + json.dumps(en) + ";\n" + "\n".join(vs) + "\n" + "\n".join(parts) +
           "\n/* repaints are counted */\nvar _realPaint=phbPaint; phbPaint=function(){ PAINTS++; return _realPaint(); };\n")
    if not extra_vars:
        page._harness = out
    return out


def run_js(js):
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return {"__error": "it did not finish in two minutes"}
    finally:
        try:
            os.unlink(f.name)
        except OSError:
            pass
    lines = [l for l in (r.stdout or "").splitlines() if l.strip()]
    if r.returncode != 0 or not lines:
        return {"__error": ((r.stderr or "") + (r.stdout or ""))[-900:] or
                "it printed nothing - a promise it waited on never settled"}
    try:
        return json.loads(lines[-1])
    except ValueError:
        return {"__error": lines[-1][:400]}


def case(page, body):
    js = (harness(page) + "\n(async function(){\n" + body +
          "\n})().then(function(){ console.log(JSON.stringify(OUT)); },"
          "function(e){ console.log(JSON.stringify({__error:String(e&&e.stack||e)})); });\n")
    return run_js(js)


def perturb(html, page, fn_name, old, new, count=1):
    """The page with ONE edit inside one function. The edit must match, or there is nothing to test."""
    src = page.fn(fn_name)
    n = src.count(old)
    ok(n == count, "the perturbation for %s still matches its text" % fn_name,
       "%r found %d times, expected %d" % (old[:80], n, count))
    if n != count:
        return None
    return Page(html.replace(src, src.replace(old, new), 1))


def check(name, page, html, body, judge, perturbations):
    """Run `body`; `judge(out)` returns a list of (ok, what, why). Then each perturbation must make
    at least one of them fail."""
    out = case(page, body)
    if out.get("__error"):
        ok(False, "%s runs clean" % name, out["__error"])
        return out
    for good, what, why in judge(out):
        ok(good, "%s: %s" % (name, what), why)
    for fn_name, old, new in perturbations:
        bad = perturb(html, page, fn_name, old, new)
        if bad is None:
            continue
        o2 = case(bad, body)
        if o2.get("__error"):
            ok(True, "%s: the case notices %s being broken (it crashes)" % (name, fn_name))
            continue
        broken = [w for g, w, _y in judge(o2) if not g]
        ok(bool(broken), "%s: the case notices when the fix in %s is taken out" % (name, fn_name),
           "it still passed with %r -> %r" % (old[:70], new[:70]))
    return out


# =================================================================================================
# THE CASES
# =================================================================================================
LANE_RESET = r"""
PHB.console="25301f11020487ef"; PHB.cid="25301f11020487ef"; PHB.servedCid="25301f11020487ef";
PHB.ups=[{id:"x",platform:"PS5",newer:true}]; PHB.upsFor="25301f11020487ef"; PHB.sig="s1";
PHB.items=[{id:"a"}]; PHB.pcName="ASUS-LAP";
var g0=PHB.loadGen, c0=PHB.checkGen;
API=""; state.onConsole=true; PROFILE.onConsole=true; PROFILE.consoleApi="";
FJT=function(){ return Promise.resolve({ok:true,on_console:false}); };
await new Promise(function(res){ tryUpgrade([PC],0,res); });
OUT.up={api:API, base:PHB.base, console:PHB.console, ups:PHB.ups.length, upsFor:PHB.upsFor,
        served:PHB.servedCid, sig:PHB.sig, items:PHB.items.length, gen:PHB.loadGen>g0, cgen:PHB.checkGen>c0,
        name:PHB.pcName};
PHB.console="ps5"; PHB.ups=[{id:"y"}]; _pcMiss=2;
companionLost();
OUT.lost={api:API, base:PHB.base, console:PHB.console, ups:PHB.ups.length, served:PHB.servedCid};
API_PINNED=true; API="http://dead:8710"; PHB.base=API; PHB.console="ps4";
FJT=function(){ return Promise.reject(new Error("off")); };
await new Promise(function(res){ resolveApi(res); });
OUT.pin={api:API, base:PHB.base, console:PHB.console};
API=PC; PHB.base=PC; state.onConsole=false; PHB.console="keep";
FJT=function(){ return Promise.resolve({ok:true,on_console:false}); };
await new Promise(function(res){ tryUpgrade([PC],0,res); });
OUT.same={console:PHB.console};
"""


def judge_lane_reset(o):
    up, lost, pin = o.get("up", {}), o.get("lost", {}), o.get("pin", {})
    return [
        (up.get("api") == "http://pc:8710" and up.get("base") == "http://pc:8710",
         "adopting a PC moves the panel's server with the page", up),
        (up.get("console") == "" and up.get("ups") == 0 and up.get("upsFor") == ""
         and up.get("sig") == "" and up.get("items") == 0,
         "...and clears the console, the update rows and the tiles", up),
        (up.get("served") == "25301f11020487ef", "...and keeps the console that served the page", up),
        (up.get("name") == "", "...and forgets the last PC's name, which a 3.99.4 PC never replaces", up),
        (up.get("gen") and up.get("cgen"), "...and retires every load and check in flight", up),
        (lost.get("api") == "" and lost.get("base") == "" and lost.get("console") == ""
         and lost.get("ups") == 0 and lost.get("served") == "25301f11020487ef",
         "falling back to the console resets it the same way", lost),
        (pin.get("api") == "" and pin.get("base") == "" and pin.get("console") == "",
         "...and so does a pinned PC that does not answer", pin),
        (o.get("same", {}).get("console") == "keep",
         "adopting the PC the page is already on changes nothing", o.get("same")),
    ]


PINNED_CONSOLE_CHAIN = r"""
state.onConsole=true; PHB.onConsole=true; PHB.base=""; API=""; PHB.platform="PS4"; PHB.tls="ok";
PHB.hbDir="/data/pkg-mutant-shop/homebrews";
var IT={id:"DCST00001",kind:"homebrew",platform:"PS4",title_id:"DCST00001",repo:"x/reso",ext:".pkg",
        _k:"DCST00001|",data_files:{"list.json":{dest:"/data/reso/list.json",create:"[]"}}};
var FETCHD=null;
NET=function(u,o){
  if(baseOf(u)==="pc") return {ok:true,platform:"PS4",console:"ps4",items:[],sig:"pc"};
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v2",
     assets:[{name:"Resonance-v2.pkg",url:"http://gh/a",size:100,digest:"ab"}]};
  if(u.indexOf("/api/engine/fetch")===0){ FETCHD=deferred(); return FETCHD.p; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:5,state:"done",msg:"Downloaded"};
  if(u.indexOf("/api/install")===0) return {ok:true,message:"queued"};
  if(u.indexOf("/api/fs/stat")===0) return {ok:false};
  if(u.indexOf("/api/fs/write")===0) return {ok:true};
  return {ok:true};
};
var p=phbConsoleGet(IT,null,"",function(){},false);
await advance(3000);
OUT.asked=!!FETCHD;
/* the page adopts a PC while the console is still answering the fetch - so every step after it,
   the job watch first, starts after the switch */
API=PC; state.onConsole=false; phbLaneReset();
FETCHD.res({ok:true,job_id:5});
await advance(20000);
OUT.r=await p;
await advance(5000);
OUT.panelBase=PHB.base;
OUT.chain=urls(function(f){ return /\/api\/(payloads\/upstream|engine\/fetch|download\/status|install|fs\/)/.test(pathOf(f.url)); })
            .map(function(u){ return baseOf(u)+" "+pathOf(u).split("?")[0]; });
"""


def judge_pinned_console(o):
    chain = o.get("chain") or []
    kinds = set(c.split(" ", 1)[1] for c in chain)
    return [
        ((o.get("r") or {}).get("ok") is True, "the chain finishes", o.get("r")),
        (o.get("panelBase") == "http://pc:8710", "...while the panel itself moved to the PC",
         o.get("panelBase")),
        (bool(chain) and all(c.startswith("console ") for c in chain),
         "...and every step of the chain still went to the console it started on", chain),
        ({"/api/download/status", "/api/install", "/api/fs/write"} <= kinds,
         "...the job watch, the install and the data file among them", sorted(kinds)),
    ]


PINNED_PC_WATCH = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PROFILE.onConsole=true; PROFILE.consoleApi="";
var IT={id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv-ps5.elf",_k:"ftpsrv|f"};
PHB.items=[IT]; var B=tile(); var SENDD=null;
NET=function(u,o){
  if(baseOf(u)==="pc"){
    var p=pathOf(u);
    if(p.indexOf("/api/payloads/send")===0){ SENDD=deferred(); return SENDD.p; }
    if(p.indexOf("/api/download/status")===0) return {ok:true,job_id:"job-7",state:"done",msg:"Sent",result:{ok:true}};
    return {ok:true,platform:"PS5",console:"ps5",items:[],sig:"a"};
  }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:0,state:"idle"};
  return {ok:true,on_console:true,items:null,platform:"PS5",console:"25301f11020487ef",state:{}};
};
phbDo(IT,B,"send",false,0);
await advance(500);
/* the PC has not answered the press yet when the page falls back to the console */
API=""; state.onConsole=true; phbLaneReset();
SENDD.res({ok:true,job_id:"job-7",lane:"fetch"});
await advance(30000);
OUT.watch=urls(function(f){ return pathOf(f.url).indexOf("/api/download/status")===0; }).map(baseOf);
OUT.toasts=TOASTS.map(function(x){ return x[0]; });
OUT.dls=phbDlCount();
"""


def judge_pinned_pc(o):
    w = o.get("watch") or []
    return [
        (bool(w) and all(b == "pc" for b in w),
         "a PC's job is watched on the PC even after the page falls back to the console", w),
        ("Sent" in (o.get("toasts") or []), "...and its answer is the press's answer", o.get("toasts")),
        (o.get("dls") == 0, "...and it leaves no Cancel behind", o.get("dls")),
    ]


OVERRIDE = r"""
PROFILE.onConsole=true; PROFILE.consoleApi=""; API=PC; PHB.base=PC; state.onConsole=false;
PHB.servedCid="25301f11020487ef"; PHB.open=true;
state.games=[{title_id:"PPSA01",installed_version:"09.99"}];          /* the PC's library */
var CAT={items:[
  {id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv-ps5.elf",asset:"ftpsrv",repo:"x/ftp",port:2121},
  {id:"PPSA01",kind:"homebrew",platform:"PS5",title_id:"PPSA01",shape:"pkg",ext:".pkg",size:5,repo:"x/app",
   param_is_tag:true},
  /* stopped - the console asked about it and it is not running - so a Run of it is sent */
  {id:"nanodns",kind:"payload",platform:"PS5",file:"nanodns.elf",asset:"nanodns",repo:"x/dns"},
  /* never asked about: unknown, which is not "stopped" (A7.1) */
  {id:"hyperhen",kind:"payload",platform:"PS5",file:"hyperhen.elf",asset:"hyperhen",repo:"x/hh"}]};
var CAN=false;
NET=function(u,o){
  if(baseOf(u)==="pc"){
    var p=pathOf(u);
    if(p.indexOf("/api/payloads?")===0) return {ok:true,api:2,platform:"PS5",console:"ps5",
      console_id:"25301f11020487ef",console_answered:CAN,pc_name:"ASUS-LAP",sig:"p"+(CAN?1:0),items:[]};
    return {ok:true,items:[]};
  }
  if(u.indexOf("assets/payloads-catalog.json")===0) return CAT;
  if(u.indexOf("/api/library")===0) return {games:[{title_id:"PPSA01",installed_version:"01.02"}]};
  if(u.indexOf("/api/health")===0) return {ok:true,on_console:true,apps_sig:"A1"};
  if(u.indexOf("/api/payloads/updates")===0) return {};
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v9",assets:[{name:"ftpsrv-ps5.elf",size:5}]};
  if(u.indexOf("/api/payloads/load")===0) return {ok:true,ran:"ftpsrv.elf"};
  if(u.indexOf("/api/install")===0) return {ok:true};
  if(u.indexOf("/api/payloads")===0) return {ok:true,on_console:true,platform:"PS5",console:"25301f11020487ef",
      items:null,api:2,sig:"c1",usig:"u1",
      state:{have:[{n:"ftpsrv.elf",s:1},{n:"nanodns.elf",s:1},{n:"hyperhen.elf",s:1}],live:["ftpsrv.elf"],
             live_asked:["ftpsrv","nanodns"],apps:["PPSA01"],kept:[{n:"a.pkg",s:5,p:"/data/a.pkg"}]}};
  if(baseOf(u)==="web") return {__status:404};
  return {ok:true};
};
phbLoad().then(function(){ return phbCheck(false); });
await advance(30000);
var hb=null, pay=null, dns=null, hh=null;
PHB.items.forEach(function(i){ if(i.id==="PPSA01") hb=i; if(i.id==="ftpsrv") pay=i; if(i.id==="nanodns") dns=i;
  if(i.id==="hyperhen") hh=i; });
OUT.on={cant:PHB.pcCantReach, base:PHB.base, items:PHB.items.length,
        inst:hb&&hb.inst_version, live:pay&&pay.live, dnsLive:dns&&dns.live, hhLive:hh?hh.live:"none",
        library:urls(function(f){ return pathOf(f.url).indexOf("/api/library")===0; }).map(baseOf),
        check:urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).map(baseOf),
        upstream:urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/upstream")===0; }).map(baseOf)};
FETCHES=[];
phbDo(dns,tile(),"run",false,0); phbDo(hb,tile(),"install",false,0);
await advance(5000);
OUT.press=urls(function(f){ var p=pathOf(f.url); return p.indexOf("/api/payloads/load")===0||p.indexOf("/api/install")===0; }).map(baseOf);
/* A RUN OF SOMETHING THE CONSOLE SAYS RUNS SENDS NOTHING (A8): no second copy */
FETCHES=[]; TOASTS=[];
phbDo(pay,tile(),"run",false,0);
await advance(2000);
OUT.again=urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/load")===0; }).length;
OUT.againSaid=TOASTS.map(function(x){ return x[0]; });
CAN=true; NOW+=16000; phbCantReachTick(); await advance(2000);
OUT.back={cant:PHB.pcCantReach, base:PHB.base};
"""


def judge_override(o):
    on = o.get("on") or {}
    return [
        (on.get("cant") is True and on.get("base") == "",
         "a PC that cannot see the console that served the page hands the panel to that console", on),
        (on.get("library") and all(b == "console" for b in on["library"]),
         "...reads the console's own library", on.get("library")),
        (on.get("inst") == "01.02", "...and takes the installed numbers from it, not the PC's", on.get("inst")),
        (on.get("live") is True and on.get("dnsLive") is False and on.get("hhLive") is None
         and on.get("items") == 4,
         "...and draws the console's tiles, running, stopped and unknown as the console says", on),
        (on.get("check") and all(b == "console" for b in on["check"])
         and on.get("upstream") and all(b == "console" for b in on["upstream"]),
         "...and its update sweep asks the console", on),
        (o.get("press") and len(o["press"]) == 2 and all(b == "console" for b in o["press"]),
         "Run and Install reach the console in the override", o.get("press")),
        (o.get("again") == 0 and any("ftpsrv" in s or "FTP" in s or "already running" in s
                                     for s in (o.get("againSaid") or [])),
         "...and a Run of a payload the console says is running sends nothing, and says why", o),
        ((o.get("back") or {}).get("cant") is False and (o.get("back") or {}).get("base") == "http://pc:8710",
         "...and the panel goes back to the PC once it can see the console again", o.get("back")),
    ]


STALE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false;
var Q=[];
NET=function(u){ if(pathOf(u).indexOf("/api/payloads")===0){ var d=deferred(); Q.push(d); return d.p; } return {ok:true}; };
/* the first request is out before the second load starts (a load that is already superseded
   before it asks does not ask at all) */
var p1=phbLoad(true); await settle();
var p2=phbLoad(false); await settle();
Q[1].res({ok:true,platform:"PS5",console:"ps5",sig:"new",items:[{id:"B",kind:"payload",platform:"PS5"}]});
await settle();
Q[0].res({ok:true,platform:"PS5",console:"ps5",sig:"old",items:[{id:"A",kind:"payload",platform:"PS5"}]});
await settle();
OUT.items=PHB.items.map(function(i){ return i.id; }); OUT.sig=PHB.sig;
var p3=phbLoad(false); await settle();
API=""; state.onConsole=false; phbLaneReset(); await settle();
Q[2].res({ok:true,platform:"PS5",console:"ps5",sig:"lane",items:[{id:"C",kind:"payload",platform:"PS5"}]});
await settle();
OUT.afterLane=PHB.items.map(function(i){ return i.id; });
"""


def judge_stale(o):
    return [
        (o.get("items") == ["B"] and o.get("sig") == "new",
         "an older answer that lands last does not overwrite the newer one", o),
        ("C" not in (o.get("afterLane") or []), "...and an answer from the lane the page left is dropped",
         o.get("afterLane")),
    ]


COALESCE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=1; PHB.open=true;
var Q=[], MODE="defer";
function nUpd(){ return urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length; }
NET=function(u){
  if(pathOf(u).indexOf("/api/payloads/updates")===0){
    if(MODE==="defer"){ var d=deferred(); Q.push(d); return d.p; }
    return {ok:true,items:[]};
  }
  return {ok:true,platform:"PS5",console:"ps5",items:[],sig:"s"};
};
var c1=phbCheck(false), c2=phbCheck(false), c3=phbCheck(true);
await settle();
OUT.same=(c1===c2 && c2===c3); OUT.n1=nUpd();
Q[0].res({ok:true,items:[]}); await settle();
OUT.n2=nUpd(); OUT.forced=urls().slice(-1)[0].indexOf("force=1")>=0;
Q[1].res({ok:true,items:[]}); await settle();
OUT.n3=nUpd();
var fin=false; c1.then(function(){ fin=true; }); await settle(); OUT.fin=fin;
/* automatic checks: at most one in thirty seconds, explicit ones at once */
MODE="now"; PHB.lastAutoCheck=0; var b=nUpd();
phbAutoCheck(); await settle(); OUT.a1=nUpd()-b;
NOW+=5000; phbAutoCheck(); phbAutoCheck(); await settle(); OUT.a2=nUpd()-b; OUT.timer=!!PHB.autoT;
await advance(26000); OUT.a3=nUpd()-b;
NOW+=1000; phbCheck(false); await settle(); OUT.a4=nUpd()-b;
/* ...and when the PC's update signal moves: the poll asks at once; any other load asks for a check
   that a check chained after it takes the place of */
var answers=[];
for(var ci=1;ci<=6;ci++) answers.push({ok:true,api:2,platform:"PS5",console:"ps5",sig:"s"+ci,csig:"c"+ci,items:[]});
var ai=0;
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  if(p.indexOf("/api/payloads")===0) return answers[Math.min(ai++,answers.length-1)];
  return {ok:true}; };
NOW+=60000; PHB.csig=""; PHB.sigBase=false; b=nUpd();
await phbLoad(true,true); await advance(10); OUT.p1=nUpd()-b;                 /* c1: the first look */
await phbLoad(true,false); await advance(10); OUT.p2=nUpd()-b;                /* c2, a refused press's reload */
NOW+=40000;
await phbLoad(true,false).then(function(){ return phbCheck(false); }); await advance(10);
OUT.p3=nUpd()-b;                                                              /* c3, with a check chained */
NOW+=40000;
await phbLoad(true,true); await advance(10); OUT.p4=nUpd()-b;                 /* c4, the poll */
await phbLoad(true,true); await advance(10); OUT.p5=nUpd()-b;                 /* c5 at once: inside the window */
await advance(31000); OUT.p6=nUpd()-b;
"""


def judge_coalesce(o):
    return [
        (o.get("same") is True and o.get("n1") == 1,
         "a check asked for while one runs gets the running check's promise", o),
        (o.get("n2") == 2 and o.get("forced") is True,
         "...and the check runs once more when it ends, forced if any ask was", o),
        (o.get("n3") == 2 and o.get("fin") is True, "...once only, and the first caller's promise ends", o),
        (o.get("a1") == 1 and o.get("a2") == 1 and o.get("timer") is True,
         "an automatic check runs at once, and a second one inside thirty seconds waits", o),
        (o.get("a3") == 2, "...and runs once when the window ends", o),
        (o.get("a4") == 3, "an explicit check is never held back by that window", o),
        (o.get("p1") == 0, "the first look at the update signal checks nothing", o),
        (o.get("p2") == 1, "a load nobody checks after still gets its check when the signal moved", o),
        (o.get("p3") == 2, "...and a load with a check chained after it gets that one only", o),
        (o.get("p4") == 3 and o.get("p5") == 3 and o.get("p6") == 4,
         "the poll asks at once, and a move inside thirty seconds waits for the window", o),
    ]


SIG = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false;
var X={id:"X",kind:"payload",platform:"PS5"}; PHB.items=[X]; PHB.sig="abc";
NET=function(u){ return {ok:true,api:2,sig:"abc",csig:"c",unchanged:true}; };
var p0=PAINTS; await phbLoad(true,true);
OUT.pc={sent:urls().slice(-1)[0].indexOf("sig=abc")>=0, same:PHB.items[0]===X, paints:PAINTS-p0};
/* the console's lane, a console that understands */
FETCHES=[]; PHB.base=""; API=""; state.onConsole=true; PHB.onConsole=true; PHB.conApi=2;
PHB.cat={items:[]}; var Y={id:"Y",kind:"payload",platform:"PS5"}; PHB.items=[Y]; PHB.sig="cs1";
NET=function(u){ return {ok:true,api:2,sig:"cs1",usig:"u",unchanged:true}; };
p0=PAINTS; await phbLoad(true,true);
OUT.con={sent:urls().slice(-1)[0].indexOf("sig=cs1")>=0, same:PHB.items[0]===Y, paints:PAINTS-p0,
         catalogue:urls(function(f){ return f.url.indexOf("payloads-catalog")>=0; }).length};
/* ...and one that does not is not sent it */
FETCHES=[]; PHB.conApi=1;
NET=function(u){ return {ok:true,platform:"PS5",console:"c",items:null,state:{live:[],kept:[],apps:[]}}; };
await phbLoad(true,true);
OUT.old={sent:urls().slice(-1)[0].indexOf("sig=")>=0};
"""


def judge_sig(o):
    pc, con, old = o.get("pc") or {}, o.get("con") or {}, o.get("old") or {}
    return [
        (pc.get("sent") and pc.get("same") and pc.get("paints") == 0,
         "the poll says what it has, and an unchanged answer leaves the tiles as they are", pc),
        (con.get("sent") and con.get("same") and con.get("paints") == 0 and con.get("catalogue") == 0,
         "...on the console's lane too, without reading the catalogue again", con),
        (old.get("sent") is False, "...and an older console is never sent a signature", old),
    ]


ACCEPT = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; DOM["#phbUps"]=new FakeEl("div",""); PHB.platform="PS5";
var ROW={id:"ftpsrv",platform:"PS5",title:"FTP",newer:true,have:"1.0",tag:"v2"};
var R=[]; NET=function(u){ R.push(u); return R.length===1?RA:RB; };
async function go(){ R=[]; FETCHES=[]; PHB.ups=[]; PHB.upsFor=""; PHB.upsPcOnly=false; await phbCheck(false); await settle(); }
/* a) a console was asked for, and the PC answered about something else */
PHB.pcApi=2; PHB.console="ps5"; PHB.cid="25301f11020487ef"; PHB.servedCid="";
var RA={ok:true,per_console:false,console:"",items:[ROW]}, RB={ok:true,per_console:false,console:"",items:[ROW]};
await go();
OUT.a={asks:R.length, second:(R[1]||"").indexOf("console=25301f11020487ef")>=0, ups:PHB.ups.length,
       html:DOM["#phbUps"]._html};
/* b) the PC answered about that console */
RA={ok:true,per_console:true,console:"ps5",console_id:"25301f11020487ef",items:[ROW]};
await go();
OUT.b={asks:R.length, ups:PHB.ups.length, upsFor:PHB.upsFor};
/* c) a fresh PC: no console anywhere */
PHB.console=""; PHB.cid=""; PHB.servedCid="";
RA={ok:true,items:[ROW]};
await go();
OUT.c={ups:PHB.ups.length, upsFor:PHB.upsFor, pcOnly:PHB.upsPcOnly, html:DOM["#phbUps"]._html};
/* d) a 3.99.4 PC */
PHB.pcApi=1; PHB.console="ps5"; PHB.cid="";
RA={ok:true,per_console:false,console:"",items:[ROW]};
await go();
OUT.d={ups:PHB.ups.length, upsFor:PHB.upsFor};
"""


def judge_accept(o, en):
    a, b, c, d = (o.get(k) or {} for k in "abcd")
    return [
        (a.get("asks") == 2 and a.get("second") and a.get("ups") == 0,
         "a list that is not about the console asked for is not taken, after one re-ask by its id", a),
        (en["phb_not_checked"] in (a.get("html") or ""), "...and the drawer says it is not checked yet",
         (a.get("html") or "")[-300:]),
        (b.get("asks") == 1 and b.get("ups") == 1 and b.get("upsFor") == "ps5",
         "a list about that console is taken, and the bold tag is for it", b),
        (c.get("ups") == 1 and c.get("upsFor") == "" and c.get("pcOnly") is True
         and en["phb_ups_pc_only"] in (c.get("html") or ""),
         "a fresh PC with no console takes its folder's list, labelled as such", c),
        (d.get("ups") == 1 and d.get("upsFor") == "ps5",
         "a 3.99.4 PC is taken by the 3.99.4 rule, and the bold tag still shows", d),
    ]


SERVED = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console=""; PHB.servedCid="";
phbNoteServed({ok:true,on_console:true,console_id:"d125ea52a73e6877"});
phbNoteServed({ok:true,on_console:true,console_id:"somebody-else"});
phbNoteServed({ok:true,on_console:false,console_id:"pc"});
OUT.served=PHB.servedCid;
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  return {ok:true,platform:"PS4",console:"",items:[],sig:"z"}; };
await phbLoad(false); await phbCheck(false); await settle();
OUT.load=urls(function(f){ return pathOf(f.url).indexOf("/api/payloads?")===0; })[0]||"";
OUT.chk=urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; })[0]||"";
"""


def judge_served(o):
    return [
        (o.get("served") == "d125ea52a73e6877", "the console that served the page is noted once, from its own health", o),
        ("console=d125ea52a73e6877" in (o.get("load") or "") and "console=d125ea52a73e6877" in (o.get("chk") or ""),
         "after adoption the tiles and the check ask the PC about that console", o),
    ]


CAT_FIRST = r"""
state.onConsole=true; PHB.onConsole=false; PHB.base=""; API=""; PROFILE.platform="ps5";
NET=function(u){
  if(u.indexOf("assets/payloads-catalog.json")===0) return REALCAT;
  if(u.indexOf("/api/payloads")===0) return {ok:true,on_console:true,platform:"PS5",console:"25301f11020487ef",
      items:null,state:{live:[],kept:[],apps:[],have:[]}};
  return {ok:true};
};
await phbLoad(); await phbLoad(true); await phbLoad(true,true);
OUT.urls=urls(); OUT.want=phbLiveQuery(REALCAT.items,"PS5"); OUT.items=PHB.items.length;
"""


def judge_cat_first(o):
    u = o.get("urls") or []
    cats = [x for x in u if "payloads-catalog" in x]
    first = u[1] if len(u) > 1 else ""
    want = o.get("want") or ""
    sent = ""
    m = re.search(r"[?&]stems=([^&]*)", first)
    if m:
        sent = ",".join(urllib.parse.unquote(s) for s in m.group(1).split(","))
    return [
        (bool(u) and "payloads-catalog" in u[0] and "/api/payloads" in first,
         "the console's lane reads the catalogue before its first /api/payloads", u[:3]),
        (len(cats) == 1, "...and only once for the page's life", cats),
        (bool(want) and sent == want, "...so even the first question asks about every payload",
         "sent %r, want %r" % (sent, want)),
        ("ports=" not in first, "...and a PS5, which reads no ports, is sent none", first),
        (o.get("items", 0) > 0, "...and the tiles are built from it", o.get("items")),
    ]


CAT_FIRST_PS4 = r"""
state.onConsole=true; PHB.onConsole=false; PHB.base=""; API=""; PROFILE.platform="ps4";
PHB.platform="PS5";                      /* left over from a PC's PS5 tab: the console says what it is */
NET=function(u){
  if(u.indexOf("assets/payloads-catalog.json")===0) return REALCAT;
  if(u.indexOf("/api/payloads")===0) return {ok:true,on_console:true,platform:"PS4",console:"d125ea52a73e6877",
      items:null,state:{live:[],kept:[],apps:[],have:[]}};
  return {ok:true};
};
await phbLoad();
OUT.first=urls(function(f){ return f.url.indexOf("/api/payloads")===0; })[0]||"";
OUT.want=phbLivePortsQuery(REALCAT.items);
"""


def judge_cat_first_ps4(o):
    first, want = o.get("first") or "", o.get("want") or ""
    return [
        (bool(want) and ("ports=" + want) in first,
         "a PS4's first question carries its ports, whatever tab the panel last showed", first),
        ("stems=" not in first, "...and no stems, which a PS4 does not read", first),
    ]


TAB = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.cid="25301f11020487ef";
state.consoles=[{id:"ps5",platform:"PS5",name:"PS5"},{id:"ps4",platform:"PS4",name:"PS4"}];
state.consoleById={ps5:state.consoles[0],ps4:state.consoles[1]};
PHB.ups=[{id:"x",platform:"PS5",newer:true,tag:"v2"}]; PHB.upsFor="ps5";
DOM["#phbTabs"]=new FakeEl("div",""); DOM["#phbUps"]=new FakeEl("div","");
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,per_console:false,console:"",items:[{id:"q",platform:"PS4",newer:true,tag:"v1"}]};
  if(p.indexOf("/api/payloads?console=ps4")===0) return {ok:true,api:2,platform:"PS4",console:"ps4",console_id:"d125ea52a73e6877",items:[],sig:"t"};
  return {ok:true,api:2,platform:"PS5",console:"ps5",items:[],sig:"u"};
};
phbPaint();
var b4=null; DOM["#phbTabs"].children.forEach(function(b){ if(b.textContent==="PS4") b4=b; });
PHB.usig="u-of-the-other"; PHB.csig="c-of-the-other";
b4.onclick();
OUT.now={console:PHB.console, ups:PHB.ups.length, upsFor:PHB.upsFor, usig:PHB.usig, csig:PHB.csig};
await settle(); await advance(1000);
OUT.after={checks:urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length,
           html:DOM["#phbUps"]._html, ups:PHB.ups.length};
/* the console's sweep marks its rows as this console's */
FETCHES=[]; PHB.base=""; API=""; PHB.onConsole=true; PHB.platform="PS5"; PHB.console="25301f11020487ef"; PHB.upsFor="";
PHB.items=[{id:"ftpsrv",kind:"payload",platform:"PS5",repo:"x/ftp",file:"ftpsrv.elf",here:true,version:"1"}];
NET=function(u){ if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v2",assets:[{name:"ftpsrv-ps5.elf",size:5}]};
  return {}; };
var sw=phbConsoleSweep(false); await advance(5000); var rows=await sw;
OUT.sweep={upsFor:PHB.upsFor, rows:rows.length};
"""


def judge_tab(o, en):
    now, after, sweep = o.get("now") or {}, o.get("after") or {}, o.get("sweep") or {}
    return [
        (now.get("console") == "ps4" and now.get("ups") == 0 and now.get("upsFor") == "",
         "a tab press forgets the other console's update rows at once", now),
        (now.get("usig") == "" and now.get("csig") == "",
         "...and its update signals, so the new console's first answer is a baseline", now),
        (after.get("checks", 0) >= 1, "...and runs a check for the console it now shows", after),
        (after.get("ups") == 0 and en["phb_not_checked"] in (after.get("html") or ""),
         "...and until one about it is taken, the drawer says it is not checked yet", after),
        (sweep.get("upsFor") == "25301f11020487ef" and sweep.get("rows") == 1,
         "the console's own sweep marks its rows as that console's, so the bold tag shows", sweep),
    ]


UPONE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=1; PHB.platform="PS5"; PHB.console="ps5";
var DL=null;
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  if(p.indexOf("/api/payloads/update")===0) return {ok:true,message:"Updated"};
  if(p.indexOf("/api/payloads")===0){ if(!DL){ DL=deferred(); return DL.p; } return {ok:true,platform:"PS5",console:"ps5",items:[],sig:"z"}; }
  return {ok:true}; };
function nUpd(){ return urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length; }
var p=phbUpOne({id:"ftpsrv",platform:"PS5"},null);
await settle();
OUT.pq=POLLQ; OUT.before=nUpd();
DL.res({ok:true,platform:"PS5",console:"ps5",items:[],sig:"z"}); await settle();
OUT.after=nUpd(); OUT.res=await p;
/* Update all: each row reloads the tiles, one check at the end */
FETCHES=[]; DL={p:Promise.resolve(),res:function(){}};
PHB.ups=[{id:"a",platform:"PS5",newer:true,tag:"1"},{id:"b",platform:"PS5",newer:true,tag:"1"},{id:"c",platform:"PS5",newer:true,tag:"1"}];
PHB.upsFor="ps5"; DOM["#phbUps"]=new FakeEl("div","");
phbUpsPaint();
var all=DOM["#phbUps"].parts["#phbUpAll"];
all.onclick(); await advance(5000);
OUT.chain={posts:urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/update")===0 && pathOf(f.url).indexOf("updates")<0; }).length,
           checks:nUpd()};
"""


def judge_upone(o):
    ch = o.get("chain") or {}
    return [
        (o.get("pq", 0) >= 1, "a taken update asks the queue at once", o),
        (o.get("before") == 0 and o.get("after") == 1,
         "...and checks only once the tiles have been reloaded", o),
        (o.get("res") is True, "...and still answers that it was taken", o.get("res")),
        (ch.get("posts") == 3 and ch.get("checks") == 1, "Update all runs one check, after the whole chain", ch),
    ]


BUSY = r"""
var OFFER={id:"hyperhen",platform:"PS5",kind:"payload",_k:"hyperhen|"};
var REAL={id:"hyperhen",platform:"PS5",kind:"payload",path:"Payloads/PS5/HyperHEN.elf",_k:"hyperhen|Payloads/PS5/HyperHEN.elf"};
PHB.items=[OFFER]; phbBusySet(OFFER,"Working 42%");
PHB.items=[REAL];
var T=tile(); phbPaintTile(T,REAL);
OUT.a={of:phbBusyOf(REAL), m:T.parts.m.innerHTML};
var A={id:"nanodns",platform:"PS5",kind:"payload",_k:"nanodns|a"}, B={id:"nanodns",platform:"PS5",kind:"payload",_k:"nanodns|b"};
PHB.items=[A,B]; phbBusySet(A,1);
OUT.b={a:phbBusyOf(A), b:phbBusyOf(B)};
phbBusySet(OFFER,0); PHB.items=[REAL];
OUT.c={of:phbBusyOf(REAL)};
/* the grid rebuilds while a press runs (another item arrived): progress lands in the NEW tile */
PHB.platform="PS5"; PHB.busy={}; PHB.busyAka={};
var G=new FakeEl("div",""); DOM["#phbPay"]=G;
var F1={id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",path:"Payloads/PS5/ftpsrv.elf"};
PHB.items=[F1]; phbFill(G,"payload");
var oldB=G._phbMap[F1._k];
var F2={id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",path:"Payloads/PS5/ftpsrv.elf"};
var N={id:"nanodns",kind:"payload",platform:"PS5",file:"nanodns.elf",path:"Payloads/PS5/nanodns.elf"};
PHB.items=[F2,N]; phbFill(G,"payload");
var newB=G._phbMap[F2._k];
phbBusySet(F1,"Working 7%"); phbRepaintBusy(F1,oldB);
OUT.d={rebuilt:oldB!==newB, newM:newB.parts.m.innerHTML};
"""


def judge_busy(o):
    a, b, c = o.get("a") or {}, o.get("b") or {}, o.get("c") or {}
    return [
        (a.get("of") == "Working 42%" and "Working 42%" in (a.get("m") or ""),
         "progress survives an offer turning into the real row", a),
        (b.get("a") == 1 and b.get("b") == 0, "two tiles sharing an id are not both marked busy", b),
        (c.get("of") == 0, "...and the press ending clears it under both names", c),
        ((o.get("d") or {}).get("rebuilt") is True and "Working 7%" in ((o.get("d") or {}).get("newM") or ""),
         "progress is painted into the tile the grid holds now, after a rebuild", o.get("d")),
    ]


TILES = r"""
PHB.platform="PS5"; PHB.onConsole=true;
PHB.items=[
  {id:"hyperhen",kind:"payload",platform:"PS5",offer:true,have:false,path:"",here:true,repo:"x/h"},
  {id:"linux",kind:"payload",platform:"PS5",offer:true,have:false,path:"",here:false,repo:"x/l"},
  {id:"held",kind:"payload",platform:"PS5",offer:true,have:false,path:"",con:{held:true}},
  {id:"cores",kind:"homebrew",platform:"PS5",offer:true,have:false,path:"",here:true},
  {id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",path:"Payloads/PS5/ftpsrv.elf"}];
var P=new FakeEl("div",""), H=new FakeEl("div","");
phbFill(P,"payload"); phbFill(H,"homebrew");
OUT.pay=P.children.map(function(b){ return b.getAttribute("data-id").split("|")[0]; });
OUT.hb=H.children.map(function(b){ return b.getAttribute("data-id").split("|")[0]; });
"""


def judge_tiles(o):
    pay = o.get("pay") or []
    return [
        ("hyperhen" in pay, "a payload the console fetched for itself gets its tile", pay),
        ("held" in pay, "...and so does one a 3.99.5 PC says the console holds", pay),
        ("linux" not in pay, "an offer nobody holds still has none", pay),
        ("ftpsrv" in pay and "cores" in (o.get("hb") or []), "...and nothing else changed", o),
    ]


QUERIES = r"""
OUT.ps5=phbLiveQuery(REALCAT.items,"PS5").split(",");
OUT.ps4ports=phbLivePortsQuery(REALCAT.items);
OUT.stems=["x-1.7beta7.elf","x_v0.6.1b.elf","OmniPad-PS5-1.0.4.elf","omnipad-ps5.elf","OmniPad-PS5.elf",
           "x-PS4-0.7.0.elf","ftpsrv-1.16-ng-stable.elf","webkit-autoloader-installer_v0.6.1.elf"].map(phbStem);
var names=[]; REALCAT.items.forEach(function(i){ if(i.file) names.push(i.file); if(i.asset) names.push(i.asset+".elf"); });
OUT.notFix=names.filter(function(n){ return phbStem(phbStem(n)+".elf")!==phbStem(n); });
var SYN=[
  {kind:"payload",platform:"PS5",file:"a.elf"},{kind:"payload",platform:"PS5",file:"b.elf",proc:"realb"},
  {kind:"payload",platform:"PS5",file:"ours.elf",ours:true},{kind:"payload",platform:"PS5",file:"y.zip",place:"/data/y.zip",shape:"file"},
  {kind:"payload",platform:"PS4",file:"c.elf"},{kind:"payload",platform:"PS5",file:"zhelp.elf",helper_for:"X"},
  {kind:"homebrew",platform:"PS5",extras:[{asset:"PS5SXHelper",ext:".elf"},{asset:"helper",ext:".elf",stem:"xpsemu-helper",proc:"helper"},{asset:"d",ext:".dat",place:"/x"}]},
  {kind:"payload",platform:"PS5",asset:"OmniPad-PS5"},{kind:"payload",platform:"PS5",file:"OmniPad-PS5-1.0.4.elf"}];
OUT.syn=phbLiveQuery(SYN,"PS5");
var MANY=[]; for(var i=0;i<20;i++) MANY.push({kind:"payload",platform:"PS5",file:"p"+i+"x.elf"});
OUT.cap=phbLiveQuery(MANY,"PS5").split(",").length;
OUT.ports=phbLivePortsQuery([{kind:"payload",platform:"PS4",port:9090},{kind:"payload",platform:"PS4",port:2121},
  {kind:"payload",platform:"PS4",port:1337},{kind:"payload",platform:"PS4",port:8770},{kind:"payload",platform:"PS4",port:8770},
  {kind:"payload",platform:"PS5",port:9020},{kind:"homebrew",platform:"PS4",port:80}]);
"""


def py_stem(name):
    """The contract's stem rule (E8), written out again here so the page is checked against it."""
    n = (name or "").lower()
    if n.endswith(".elf"):
        n = n[:-4]
    for _r in range(4):
        m = re.sub(r"[-_]v?\d+(\.\d+)*[a-z0-9]*$", "", re.sub(r"[-_](ps4|ps5)$", "", n))
        if m == n:
            break
        n = m
    return n


def judge_queries(o, cat):
    ps5 = o.get("ps5") or []
    want = []
    for i in cat.get("items") or []:
        if i.get("platform") == "PS5" and i.get("kind") == "payload" and not i.get("ours") \
                and not i.get("place") and i.get("shape") != "file" and not i.get("helper_for"):
            want.append(py_stem(i["proc"]) if i.get("proc")
                        else py_stem(i.get("file") or (str(i.get("asset") or "") + ".elf")))
    missing = [w for w in want if w not in ps5]
    return [
        (len(ps5) == len(set(ps5)) and len(ps5) <= 16, "the PS5 query is de-duplicated and at most sixteen", ps5),
        (bool(want) and not missing and "pkg-mutant-shop" not in ps5
         and not any(s.endswith(".zip") for s in ps5),
         "...holds every PS5 payload stem, and never ours or a placed file", (ps5, missing)),
        (o.get("ps4ports") and all(p not in (o.get("ps4ports") or "").split(",") for p in ("9090", "2121", "1337")),
         "the PS4 query never asks GoldHEN's ports or its loader", o.get("ps4ports")),
        (o.get("stems") == ["x", "x", "omnipad", "omnipad", "omnipad", "x", "ftpsrv-1.16-ng-stable",
                            "webkit-autoloader-installer"],
         "the stem rule is a fixpoint: OmniPad's three names are one", o.get("stems")),
        (o.get("notFix") == [], "...for every catalogue file and asset name", o.get("notFix")),
        (o.get("syn") == "a,realb,omnipad,helper,ps5sxhelper,zhelp",
         "run stems: proc first, ours and placed files out, helpers sorted after", o.get("syn")),
        (o.get("cap") == 16, "...and never more than sixteen", o.get("cap")),
        (o.get("ports") == "8770", "ports: 9090 and GoldHEN's own left out, de-duplicated", o.get("ports")),
    ]


RESTART = r"""
OUT.rows=RCASES.map(function(c){
  var u=phbRestartWanted(c["in"]), x=phbExplicitRestart(c["in"]);
  return {u:u, x:x, pw:phbPendingWhy(x,!!c.autoload)};
});
/* inputs as they may arrive, and a payload's second name (shared/pms_keep.h checks both) */
function A(r){ return r.action+"/"+r.why; }
OUT.extra={
  manual:A(phbExplicitRestart({stem:"x",plat:"PS5",running:true,on_update:" MANUAL "})),
  spaced:A(phbRestartWanted({stem:" FTPSRV ",plat:"PS5",running:true,on_update:"Restart",transfer_running:true})),
  count:A(phbRestartWanted({stem:"x",plat:"PS5",running:1,on_update:"restart"})),
  zero:A(phbRestartWanted({stem:"x",plat:"PS5",running:0,on_update:"restart"})),
  never:A(phbExplicitRestart({stem:"pldmgr-loader",proc:"pldmgr",plat:"PS5",running:true})),
  guard:A(phbRestartWanted({stem:"smp",proc:"shadowmountplus",plat:"PS5",running:true,on_update:"restart",game_running:true})),
  ftp:A(phbExplicitRestart({stem:"ftp",proc:"ftpsrv",plat:"PS5",running:true,transfer_running:true}))
};
"""

EXTRA_RESTART = {
    "manual": "refuse/manual", "spaced": "stage/transfer-running", "count": "restart/",
    "zero": "stage/not-running", "never": "refuse/never", "guard": "stage/game-running",
    "ftp": "refuse/transfer-running",
}

# The page's rule against companion/payloads.py's own, over every combination of these inputs -
# including the spellings a catalogue or a hand-written fixture may carry. The two must give the
# same answer to every one: restart_cases.json holds the C half to the same table.
RESTART_FUZZ = r"""
var ST=["shadowmountplus","ShadowMountPlus","ftpsrv"," FTPSRV","kstuff","x"], PL=["PS5","PS4","ps4"],
    RU=[true,false,null,1,0], ON=["","restart","stage","manual","bogus","MANUAL"," Restart "];
var out=[];
ST.forEach(function(st){ PL.forEach(function(pl){ RU.forEach(function(ru){ ON.forEach(function(on){
  for(var m=0;m<64;m++){
    var d={stem:st,plat:pl,running:ru,on_update:on,ours:!!(m&1),jailbreak:!!(m&2),helper:!!(m&4),
           game_guard:!!(m&8),game_running:!!(m&16),transfer_running:!!(m&32)};
    var u=phbRestartWanted(d), x=phbExplicitRestart(d);
    out.push([u.action,u.why,x.action,x.why,phbPendingWhy(x,true),phbPendingWhy(x,false)].join("/"));
  }
}); }); }); });
OUT.n=out.length; OUT.all=out.join("\n");
"""


def restart_vs_python(o):
    """Every fuzz row against payloads.restart_decision / explicit_restart_decision / pending_why."""
    import itertools
    try:
        os.environ.setdefault("PMS_CONFIG", os.path.join(tempfile.mkdtemp(prefix="pms-lanes-cfg-"),
                                                         "config.json"))
        # The companion beside this file, even when ROOT points a run at a copy of the page.
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "companion"))
        import payloads as PY  # noqa: E402
    except Exception as e:  # noqa: BLE001
        return [(False, "companion/payloads.py imports, so the two rules can be compared", e)]
    got = (o.get("all") or "").split("\n")
    st = ["shadowmountplus", "ShadowMountPlus", "ftpsrv", " FTPSRV", "kstuff", "x"]
    pl = ["PS5", "PS4", "ps4"]
    ru = [True, False, None, 1, 0]
    on = ["", "restart", "stage", "manual", "bogus", "MANUAL", " Restart "]
    i, bad = 0, []
    for s, p, r, u in itertools.product(st, pl, ru, on):
        for m in range(64):
            kw = dict(stem=s, plat=p, running=r, on_update=u, ours=bool(m & 1), jailbreak=bool(m & 2),
                      helper=bool(m & 4), game_guard=bool(m & 8), game_running=bool(m & 16),
                      transfer_running=bool(m & 32))
            a = PY.restart_decision(**kw)
            x = PY.explicit_restart_decision(**kw)
            want = "/".join([a["action"], a["why"], x["action"], x["why"],
                             PY.pending_why(x, True), PY.pending_why(x, False)])
            if i >= len(got) or got[i] != want:
                bad.append((kw, got[i] if i < len(got) else None, want))
            i += 1
    return [(i == len(got) and not bad,
             "the page and payloads.py give the same answer to all %d restart inputs" % i,
             "%d differ, first %r" % (len(bad), bad[:2]))]


def judge_restart(o, rc):
    rows = o.get("rows") or []
    out = [(len(rows) == len(rc) and len(rc) > 0, "every restart case was run", len(rows))]
    for c, g in zip(rc, rows):
        out.append((g.get("u") == c["update"], "an Update: %s" % c["name"], (g.get("u"), c["update"])))
        out.append((g.get("x") == c["explicit"], "the Restart press: %s" % c["name"],
                    (g.get("x"), c["explicit"])))
        out.append((g.get("pw") == c.get("pending_why", ""), "what it waits for: %s" % c["name"],
                    (g.get("pw"), c.get("pending_why"))))
    ex = o.get("extra") or {}
    for k, want in EXTRA_RESTART.items():
        out.append((ex.get(k) == want, "read as the other two read it: %s gives %s" % (k, want), ex.get(k)))
    return out


# ---- a console chain keeps what its console said, not only where it is (C5) ---------------------
PARTNERS_PIN = r"""
state.onConsole=true; PHB.onConsole=true; PHB.base=""; API=""; PHB.platform="PS4"; PHB.tls="ok"; PHB.open=true;
PHB.hbDir="/mnt/usb0/pms"; PHB.hbRoot="/mnt/ext1/homebrew";
var FRONT={id:"rarch",kind:"homebrew",platform:"PS4",title_id:"RARC00001",repo:"x/rarch",ext:".pkg",
           _k:"rarch|","with":["RARC00002"],title:"RArch"};
var CORES={id:"rarch-cores",kind:"homebrew",platform:"PS4",title_id:"RARC00002",repo:"x/cores",ext:".pkg",
           offer:true,installed:false,title:"Cores"};
PHB.items=[FRONT,CORES];
function nUpd(){ return urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length; }
var FETCHD=null, n=0, CUR=5;
NET=function(u,o){
  if(baseOf(u)==="pc"){ var p=pathOf(u);
    if(p.indexOf("/api/payloads/updates")===0) return {ok:true,per_console:true,console:"ps4",items:[]};
    return {ok:true,platform:"PS4",console:"ps4",items:[],sig:"pc"+NOW}; }
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v2",assets:[{name:"a.pkg",url:"http://gh/a",size:100,digest:"ab"}]};
  if(u.indexOf("/api/engine/fetch")===0){ n++; if(n===1){ FETCHD=deferred(); return FETCHD.p; } CUR=6+n; return {ok:true,job_id:CUR}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:CUR,state:"done",msg:"Downloaded"};
  if(u.indexOf("/api/install/status")===0) return {ok:true,active:false};
  if(u.indexOf("/api/install")===0) return {ok:true,message:"queued"};
  return {ok:true};
};
var p=phbConsoleGet(FRONT,null,"",function(){},false);
await advance(3000);
/* the page adopts a PC while the console is still downloading, and the PC's answer is drawn:
   no hb_dir, no hb_root, none of the console's rows */
API=PC; state.onConsole=false; phbLaneReset();
await advance(3000);
OUT.panel={hbDir:PHB.hbDir, items:PHB.items.length};
var u0=nUpd();
FETCHD.res({ok:true,job_id:5});
await advance(60000);
OUT.r=await p;
OUT.installs=FETCHES.filter(function(f){ return pathOf(f.url)==="/api/install"; })
  .map(function(f){ return baseOf(f.url)+" "+JSON.parse(f.body).install_key; });
OUT.fetches=urls(function(f){ return pathOf(f.url).indexOf("/api/engine/fetch")===0; })
  .map(function(u){ return baseOf(u)+" "+decodeURIComponent((u.split("dest=")[1]||"").split("&")[0]); });
OUT.after=nUpd()-u0;
/* a folder app: its root is read once the release is known, after the switch */
PHB.base=""; API=""; state.onConsole=true; PHB.onConsole=true; PHB.platform="PS5";
PHB.hbRoot="/mnt/ext1/homebrew"; PHB.hbDir="/data/x"; PHB.open=true;
var APP={id:"PPSA99300",kind:"homebrew",platform:"PS5",title_id:"PPSA99300",repo:"x/vita",ext:".zip",
         shape:"folder",_k:"PPSA99300|"};
var UPD=null;
NET=function(u){
  if(baseOf(u)==="pc") return {ok:true,platform:"PS5",console:"ps5",items:[],sig:"pc"+NOW};
  if(u.indexOf("/api/payloads/upstream")===0){ UPD=deferred(); return UPD.p; }
  if(u.indexOf("/api/engine/fetch")===0) return {ok:true,job_id:11};
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:11,state:"done",msg:"Placed"};
  return {ok:true}; };
FETCHES=[];
var p2=phbConsoleGet(APP,null,"",function(){},false);
await advance(500);
API=PC; state.onConsole=false; phbLaneReset(); await advance(3000);
UPD.res({ok:true,tag:"v1",assets:[{name:"PPSA99300.zip",url:"http://gh/z",size:9,digest:"cd"}]});
await advance(10000);
OUT.r2=await p2;
var fx=urls(function(f){ return pathOf(f.url).indexOf("/api/engine/fetch")===0; })[0]||"";
OUT.root=baseOf(fx)+" "+decodeURIComponent((fx.split("root=")[1]||"").split("&")[0]);
"""


def judge_partners_pin(o, en):
    ins = o.get("installs") or []
    fx = o.get("fetches") or []
    with_next = en["phb_with_next"].replace("{names}", "Cores")
    return [
        ((o.get("panel") or {}).get("items") == 0, "the panel itself moved to the PC's empty answer",
         o.get("panel")),
        ((o.get("r") or {}).get("ok") is True and with_next in ((o.get("r") or {}).get("message") or ""),
         "the front end's answer still says what is installed after it", o.get("r")),
        (ins == ["console local:/mnt/usb0/pms/a.pkg", "console local:/mnt/usb0/pms/a.pkg"],
         "...and the front end and its partner are both installed on the console the chain began on",
         ins),
        (len(fx) == 2 and all(f == "console /mnt/usb0/pms" for f in fx),
         "...each fetched into the folder that console named, not a default", fx),
        (o.get("after", 0) >= 1, "...and once the partners are done, everything looks again", o.get("after")),
        ((o.get("r2") or {}).get("ok") is True and o.get("root") == "console /mnt/ext1/homebrew",
         "a folder app is placed under the root its console named, read after the switch", o),
    ]


# ---- the console the override asks about, its tab, and a press made before it answers -------------
OVERRIDE_EDGES = r"""
PROFILE.onConsole=true; PROFILE.consoleApi=""; PROFILE.platform="ps5"; API=PC; PHB.base=PC; state.onConsole=false;
PHB.servedCid="cid5"; PHB.open=true; PHB.platform="PS4"; PHB.console="ps4"; PHB.onConsole=false;
state.consoles=[{id:"ps5",platform:"PS5",name:"PS5"},{id:"ps4",platform:"PS4",name:"PS4"}];
state.consoleById={ps5:state.consoles[0],ps4:state.consoles[1]};
DOM["#phbTabs"]=new FakeEl("div","");
PHB.cat={items:[{id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",repo:"x/ftp"},
                {id:"ps4mount-ps4",kind:"payload",platform:"PS4",file:"ps4mount-ps4.elf",port:8770}]};
var CD=null;
NET=function(u){
  if(baseOf(u)==="pc") return {ok:true,api:2,platform:"PS4",console:"ps4",console_id:"cid5",
                               console_answered:false,items:[],sig:"p"};
  if(u.indexOf("/api/payloads/load")===0) return {ok:true,ran:"ftpsrv.elf"};
  if(u.indexOf("/api/library")===0) return {games:[]};
  if(u.indexOf("/api/payloads")===0){ CD=CD||deferred(); return CD.p; }
  return {ok:true}; };
phbLoad(true,true); await settle();
OUT.cant=PHB.pcCantReach; OUT.onCon=PHB.onConsole;
OUT.first=urls(function(f){ return baseOf(f.url)==="console" && pathOf(f.url).indexOf("/api/payloads")===0; })[0]||"";
phbPaint();
OUT.tabs=DOM["#phbTabs"].children.map(function(b){ return b.textContent; });
FETCHES=[];
phbDo({id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",_k:"ftpsrv|"},tile(),"run",false,0);
await settle();
OUT.press=urls().map(function(u){ return baseOf(u)+" "+pathOf(u).split("?")[0]; });
"""


def judge_override_edges(o):
    first = o.get("first") or ""
    return [
        (o.get("cant") is True and o.get("onCon") is True,
         "the override is on the console's lane at once, before the console has answered", o),
        ("stems=ftpsrv" in first and "ports=" not in first,
         "...and its first question is the served console's own (a PS5's stems), not the PC tab's", first),
        (o.get("tabs") == ["PS5"], "...with one tab: the console that served the page", o.get("tabs")),
        ("console /api/payloads/load" in (o.get("press") or []),
         "...and a Run pressed before the console answers is the console's own verb", o.get("press")),
    ]


# ---- the override's first check sweeps the console's list, once -----------------------------------
OVERRIDE_SWEEP = r"""
PROFILE.onConsole=true; PROFILE.consoleApi=""; PROFILE.platform="ps5"; API=PC; PHB.base=PC; state.onConsole=false;
PHB.servedCid="cid5"; PHB.open=true; PHB.platform="PS5";
var CAT={items:[{id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv-ps5.elf",asset:"ftpsrv",repo:"x/ftp"}]};
var PCITEMS=[];
for(var i=0;i<6;i++) PCITEMS.push({id:"pc"+i,kind:"payload",platform:"PS5",file:"pc"+i+".elf",repo:"x/pc"+i,
                                   here:true,path:"Payloads/PS5/pc"+i+".elf"});
PHB.items=PCITEMS.slice();                 /* the tiles an earlier open left */
var CONSOLE_UP=%(up)s;
NET=function(u,o){
  if(baseOf(u)==="pc"){
    var p=pathOf(u);
    if(p.indexOf("/api/payloads?")===0||p==="/api/payloads") return {ok:true,api:2,platform:"PS5",console:"ps5",
      console_id:"cid5",console_answered:false,pc_name:"ASUS-LAP",sig:"p",items:PCITEMS};
    return {ok:true,items:[]};
  }
  if(baseOf(u)==="web") return {__status:404};
  if(u.indexOf("assets/payloads-catalog.json")===0) return CAT;
  if(u.indexOf("/api/library")===0) return {games:[]};
  if(u.indexOf("/api/health")===0) return {ok:true,on_console:true,apps_sig:"A1"};
  if(u.indexOf("/api/payloads/updates")===0) return {};
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v9",assets:[{name:"ftpsrv-ps5.elf",size:5}]};
  if(u.indexOf("/api/payloads")===0){
    if(!CONSOLE_UP) return {__reject:"the console did not answer"};
    return {ok:true,on_console:true,platform:"PS5",console:"cid5",items:null,api:2,sig:"c1",usig:"u1",
            state:{have:[{n:"ftpsrv.elf",s:1}],live:[],apps:[],kept:[]}};
  }
  return {ok:true};
};
phbLoad().then(function(){ return phbCheck(false); });     /* exactly what openPHB does */
await advance(30000);
OUT.upstream=urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/upstream")===0; })
  .map(function(u){ return baseOf(u)+" "+decodeURIComponent((u.split("repo=")[1]||"").split("&")[0]); });
OUT.checks=urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).map(baseOf);
OUT.cant=PHB.pcCantReach;
"""


def judge_override_sweep(o):
    return [
        (o.get("cant") is True and o.get("upstream") == ["console x/ftp"],
         "the override's first check asks the console about the console's own list", o.get("upstream")),
        (o.get("checks") == ["console"], "...in one check, not one chained and one of its own", o.get("checks")),
    ]


def judge_override_sweep_down(o):
    return [
        (not any("x/pc" in u for u in (o.get("upstream") or [])),
         "a console that does not answer its list is never asked about the PC's tiles", o.get("upstream")),
    ]


# ---- a check answer that arrives after the panel moved on ------------------------------------------
TAB_MID_CHECK = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.cid="c5";
state.consoles=[{id:"ps5",platform:"PS5",name:"PS5"},{id:"ps4",platform:"PS4",name:"PS4"}];
state.consoleById={ps5:state.consoles[0],ps4:state.consoles[1]};
DOM["#phbTabs"]=new FakeEl("div",""); DOM["#phbUps"]=new FakeEl("div","");
var D=[];
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0){ var d=deferred(); D.push({u:p,d:d}); return d.p; }
  if(p.indexOf("/api/payloads?console=ps4")===0) return {ok:true,api:2,platform:"PS4",console:"ps4",console_id:"c4",items:[],sig:"t"};
  return {ok:true,api:2,platform:"PS5",console:"ps5",console_id:"c5",items:[],sig:"u"}; };
var c1=phbCheck(false); await settle();
phbPaint();
var b4=null; DOM["#phbTabs"].children.forEach(function(b){ if(b.textContent==="PS4") b4=b; });
b4.onclick(); await settle(); await advance(500);
D[0].d.res({ok:true,per_console:true,console:"ps5",console_id:"c5",items:[{id:"OLD5",platform:"PS5",newer:true,tag:"v"}]});
await settle();
OUT.afterOld={ups:PHB.ups.map(function(x){return x.id;}), n:D.length, checking:PHB.checking};
if(D[1]) D[1].d.res({ok:true,per_console:true,console:"ps4",console_id:"c4",items:[{id:"NEW4",platform:"PS4",newer:true,tag:"v"}]});
await settle(); await advance(500);
OUT.afterNew={ups:PHB.ups.map(function(x){return x.id;}), checking:PHB.checking, upsFor:PHB.upsFor};
/* a 3.99.4 PC, whose every list is taken: only the check's number can drop the old one */
PHB.pcApi=1; PHB.console="ps5"; PHB.ups=[]; D=[];
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0){ var d=deferred(); D.push({u:p,d:d}); return d.p; }
  return {ok:true,platform:"PS4",console:"ps4",items:[],sig:"z"}; };
phbCheck(false); await settle();
PHB.console="ps4"; phbCheckReset(); phbCheck(false); await settle();
D[0].d.res({ok:true,items:[{id:"OLD5",platform:"PS5",newer:true,tag:"v"}]}); await settle();
OUT.oldPc={ups:PHB.ups.map(function(x){return x.id;})};
D[1].d.res({ok:true,items:[{id:"NEW4",platform:"PS4",newer:true,tag:"v"}]}); await settle();
OUT.oldPc2={ups:PHB.ups.map(function(x){return x.id;})};
"""


def judge_tab_mid_check(o):
    old, new = o.get("afterOld") or {}, o.get("afterNew") or {}
    return [
        ("OLD5" not in (old.get("ups") or []) and old.get("n") == 2,
         "the answer to a check the tab left behind is dropped", old),
        (old.get("checking") is True,
         "...and it does not end the tab's own check, which is still running", old),
        (new.get("ups") == ["NEW4"] and new.get("checking") is False and new.get("upsFor") == "ps4",
         "...and the tab's own answer is drawn, and the drawer does not stay at Working", new),
        ((o.get("oldPc") or {}).get("ups") == [] and (o.get("oldPc2") or {}).get("ups") == ["NEW4"],
         "...on a 3.99.4 PC too, whose lists are all taken: the old check's number drops it",
         (o.get("oldPc"), o.get("oldPc2"))),
    ]


SWEEP_STALE = r"""
state.onConsole=true; PHB.onConsole=true; PHB.base=""; API=""; PHB.platform="PS5"; PHB.console="c5"; PHB.upsFor="";
PHB.items=[{id:"ftpsrv",kind:"payload",platform:"PS5",repo:"x/ftp",file:"ftpsrv.elf",here:true,version:"1"}];
DOM["#phbUps"]=new FakeEl("div","");
var D=null; NET=function(u){ if(u.indexOf("/api/payloads/upstream")===0){ D=deferred(); return D.p; } return {}; };
PHB.ups=[]; var sw=phbConsoleSweep(false); await advance(200);
phbCheckReset();                         /* a tab, or the lane, moved on */
D.res({ok:true,tag:"v2",assets:[{name:"ftpsrv-ps5.elf",size:5}]}); await advance(200);
OUT.ups=PHB.ups.length; OUT.upsFor=PHB.upsFor;
"""


def judge_sweep_stale(o):
    return [
        (o.get("ups") == 0, "a console sweep the panel left behind writes nothing into the drawer", o),
        (o.get("upsFor") == "", "...and does not mark the rows as this console's", o),
    ]


# ---- what the drawer says when the answer is not about this console, or is stale ------------------
DRAWER_WORDS = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; DOM["#phbUps"]=new FakeEl("div",""); PHB.platform="PS5";
PHB.pcApi=2; PHB.servedCid="";
var ROW={id:"a",platform:"PS5",title:"A",newer:true,have:"1",tag:"v2"};
var R; NET=function(){ return R; };
function draw(){ return DOM["#phbUps"]._html; }
/* the console asked for has an answer, and a re-ask by its id is about somebody else again */
PHB.console="ps5"; PHB.cid="c5";
PHB.ups=[{id:"ftpsrv",platform:"PS5",title:"OLDROW",newer:true,have:"1.0",tag:"v2"}]; PHB.upsFor="ps5";
R={ok:true,per_console:false,console:"",items:[{id:"q",platform:"PS5",title:"PCFOLDER",newer:true,tag:"v9"}]};
await phbCheck(false); await settle();
OUT.reask={html:draw(), ups:PHB.ups.length, mine:phbUpsMine()};
/* ...and an answer about another console outright */
PHB.ups=[{id:"ftpsrv",platform:"PS5",title:"OLDROW",newer:true,have:"1.0",tag:"v2"}]; PHB.upsFor="ps5";
R={ok:true,per_console:true,console:"ps4",console_id:"c4",items:[{id:"q",platform:"PS5",title:"PS4ROWS",newer:true,tag:"v9"}]};
await phbCheck(false); await settle();
OUT.other={html:draw(), ups:PHB.ups.length, mine:phbUpsMine()};
/* a console the PC could not reach: its last good answer, or none */
R={ok:true,per_console:true,console:"ps5",console_id:"c5",console_answered:false,console_age_s:300,items:[ROW]};
await phbCheck(false); await settle(); OUT.age=draw();
R={ok:true,per_console:true,console:"ps5",console_id:"c5",console_answered:false,items:[ROW]};
await phbCheck(false); await settle(); OUT.none=draw();
R={ok:true,per_console:true,console:"ps5",console_id:"c5",console_answered:true,items:[ROW]};
await phbCheck(false); await settle(); OUT.fine=draw();
"""


def judge_drawer_words(o, en):
    re_, ot = o.get("reask") or {}, o.get("other") or {}
    age = en["phb_as_of"].replace("{age}", en["phb_age_min"].replace("{n}", "5"))
    return [
        (re_.get("ups") == 0 and "OLDROW" not in (re_.get("html") or "") and "PCFOLDER" not in (re_.get("html") or "")
         and en["phb_not_checked"] in (re_.get("html") or "") and re_.get("mine") is False,
         "when even the re-ask is not about this console, the old rows go and the drawer says so", re_),
        (ot.get("ups") == 0 and "OLDROW" not in (ot.get("html") or "") and en["phb_not_checked"] in (ot.get("html") or "")
         and ot.get("mine") is False,
         "...and the same for an answer about another console outright", ot),
        (age in (o.get("age") or ""), "a console that stopped answering is shown as of its last answer",
         (o.get("age") or "")[-300:]),
        (en["phb_not_answering"] in (o.get("none") or ""), "...or as not answering, when there never was one",
         (o.get("none") or "")[-300:]),
        (age not in (o.get("fine") or "") and en["phb_not_answering"] not in (o.get("fine") or ""),
         "...and a console that answers says neither", (o.get("fine") or "")[-300:]),
    ]


# ---- after a press that worked, everything looks again (D4) ---------------------------------------
AFTER_PRESS = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.pcApi=1; PHB.platform="PS5";
PHB.console="ps5"; PHB.open=true;
var IT={id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv-ps5.elf",_k:"ftpsrv|f",have:true};
PHB.items=[IT];
var ANS={ok:true,message:"Started"};
NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  if(p.indexOf("/api/payloads/run")===0) return ANS;
  if(p.indexOf("/api/payloads/get")===0) return {ok:true,message:"Got it"};
  return {ok:true,platform:"PS5",console:"ps5",items:[IT],sig:"s"+NOW}; };
function nUpd(){ return urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length; }
function nLoad(){ return urls(function(f){ return /^\/api\/payloads(\?|$)/.test(pathOf(f.url)); }).length; }
var q0=POLLQ; phbDo(IT,tile(),"run",false,0); await advance(2000);
OUT.ok={pq:POLLQ-q0, checks:nUpd(), loads:nLoad()};
FETCHES=[]; ANS={ok:false,error:"no"}; q0=POLLQ;
phbDo(IT,tile(),"run",false,0); await advance(2000);
OUT.refused={pq:POLLQ-q0, checks:nUpd(), loads:nLoad()};
FETCHES=[]; q0=POLLQ;
var g=phbGetOne("ftpsrv|PS5", true, null); await advance(2000);
OUT.get={res:await g, pq:POLLQ-q0, checks:nUpd(), loads:nLoad()};
"""


def judge_after_press(o):
    k, r, g = o.get("ok") or {}, o.get("refused") or {}, o.get("get") or {}
    return [
        (k.get("pq", 0) >= 1 and k.get("loads", 0) >= 1 and k.get("checks") == 1,
         "a press that worked asks the queue, reloads the tiles and checks the updates", k),
        (r.get("checks") == 0 and r.get("loads", 0) >= 1,
         "...a refused one only reloads the tiles", r),
        (g.get("res") is True and g.get("pq", 0) >= 1 and g.get("checks") == 1,
         "...and a download from the Get drawer looks again the same way", g),
    ]


# ---- the panel's own three-second poll -------------------------------------------------------------
POLL = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.open=false; PHB.timer=0;
var IV=null; setInterval=function(f){ IV=f; return 7; };
var D=[]; NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/updates")===0) return {ok:true,items:[]};
  if(p.indexOf("/api/payloads")===0){ var d=deferred(); D.push(d); return d.p; }
  return {ok:true}; };
openPHB(); await settle();
var n0=D.length;
IV(); IV(); await settle();
OUT.inflight=D.length-n0;
D[0].res({ok:true,platform:"PS5",console:"ps5",items:[],sig:"a"}); await settle();
IV(); await settle(); OUT.next=D.length-n0;
PHB.busy={"x|y":"Working 3%"}; var q0=POLLQ; IV(); await settle(); OUT.pq=POLLQ-q0;
PHB.busy={}; PHB.hold={}; q0=POLLQ; IV(); await settle(); OUT.pq0=POLLQ-q0;
"""


def judge_poll(o):
    return [
        (o.get("inflight") == 0 and o.get("next") == 1,
         "the poll waits for a load in flight rather than retiring it, then asks again", o),
        (o.get("pq") == 1 and o.get("pq0") == 0, "...and asks the queue too while a press is at work", o),
    ]


# ---- the console's own update signal (usig) --------------------------------------------------------
USIG = r"""
state.onConsole=true; PHB.onConsole=true; PHB.base=""; API=""; PHB.conApi=2; PHB.open=true; PROFILE.platform="ps5";
PHB.cat={items:[{id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",repo:"x/ftp"}]};
var U=["u1","u2","","u3"], S=["c1","c2","c3","c4"], ai=0;
function nUpd(){ return urls(function(f){ return pathOf(f.url).indexOf("/api/payloads/updates")===0; }).length; }
NET=function(u){
  if(u.indexOf("/api/payloads/updates")===0) return {};
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v1",assets:[{name:"ftpsrv-ps5.elf",size:5}]};
  if(u.indexOf("/api/payloads")===0){ var i=Math.min(ai++,U.length-1);
    return {ok:true,on_console:true,platform:"PS5",console:"cid5",items:null,api:2,sig:S[i],usig:U[i],
            state:{have:[{n:"ftpsrv.elf",s:5}],live:[],apps:[],kept:[]}}; }
  return {ok:true}; };
NOW+=100000;
await phbLoad(true,true); await advance(3000); OUT.a=nUpd();
await phbLoad(true,true); await advance(3000); OUT.b=nUpd();
NOW+=40000;
await phbLoad(true,true); await advance(3000); OUT.c=nUpd();
NOW+=40000;
await phbLoad(true,true); await advance(3000); OUT.d=nUpd();
"""


def judge_usig(o):
    return [
        (o.get("a") == 0, "the console's first update signal is a baseline", o),
        (o.get("b") == 1, "...a move of it sets off a check on the console's lane", o),
        (o.get("c") == 1, "...an empty one (still naming its files after a boot) sets off nothing", o),
        (o.get("d") == 2, "...and the next real move does", o),
    ]


# ---- the bold tag and the version from the update rows, only for their own console ---------------
BOLD = r"""
PHB.platform="PS5"; PHB.console="ps5"; PHB.onConsole=false;
var IT={id:"ftpsrv",kind:"payload",platform:"PS5",file:"ftpsrv.elf",path:"Payloads/PS5/ftpsrv.elf",_k:"ftpsrv|P",live:false};
PHB.items=[IT];
PHB.ups=[{id:"ftpsrv",platform:"PS5",newer:true,tag:"v9",have:"v1.2"}];
PHB.upsFor="ps5"; var A=tile(); phbPaintTile(A,IT); OUT.mine=A.parts.m.innerHTML;
PHB.upsFor="ps4"; var B=tile(); phbPaintTile(B,IT); OUT.other=B.parts.m.innerHTML;
PHB.upsFor=null; var C=tile(); phbPaintTile(C,IT); OUT.none=C.parts.m.innerHTML;
"""


def judge_bold(o):
    return [
        ("<b>v9</b>" in (o.get("mine") or "") and "v1.2" in (o.get("mine") or ""),
         "the tile carries its update tag and version when the rows are about its console", o.get("mine")),
        ("<b>" not in (o.get("other") or "") and "v1.2" not in (o.get("other") or ""),
         "...and neither when they are about another console", o.get("other")),
        ("<b>" not in (o.get("none") or ""), "...or about none", o.get("none")),
    ]


# ---- a console's own page asks the PC for the whole answer now and then ---------------------------
SIG_FULL = r"""
PROFILE.onConsole=true; PROFILE.consoleApi=""; PROFILE.platform="ps5"; API=PC; PHB.base=PC;
state.onConsole=false; PHB.onConsole=false; PHB.servedCid="cid5"; PHB.open=true; PHB.pcApi=2;
PHB.items=[{id:"a",kind:"payload",platform:"PS5"}]; PHB.sig="S"; PHB.fullAt=NOW;
var ANS=true;
NET=function(u){ var p=pathOf(u);
  if(baseOf(u)!=="pc") return {ok:true,on_console:true,items:null,platform:"PS5",console:"cid5",state:{}};
  if(p.indexOf("sig=S")>=0) return {ok:true,api:2,sig:"S",csig:"c",unchanged:true};
  return {ok:true,api:2,platform:"PS5",console:"ps5",console_id:"cid5",console_answered:ANS,sig:"S",csig:"c",
          items:[{id:"a",kind:"payload",platform:"PS5"}]}; };
function pcAsk(){ return urls(function(f){ return baseOf(f.url)==="pc" && pathOf(f.url).indexOf("/api/payloads")===0; }).slice(-1)[0]||""; }
await phbLoad(true,true); await settle();
OUT.a={sent:pcAsk().indexOf("sig=S")>=0, cant:PHB.pcCantReach};
ANS=false; NOW+=16000; await phbLoad(true,true); await advance(100);
OUT.b={sent:pcAsk().indexOf("sig=")>=0, cant:PHB.pcCantReach};
"""


def judge_sig_full(o):
    a, b = o.get("a") or {}, o.get("b") or {}
    return [
        (a.get("sent") is True and a.get("cant") is False, "a console's own page asks 'still the same?' between", a),
        (b.get("sent") is False and b.get("cant") is True,
         "...and every fifteen seconds the whole answer, so a console that fell silent is noticed", b),
    ]


# ---- a toast only when it is news ------------------------------------------------------------------
TOASTS_CASE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.cid="c5"; PHB.upsSeen={};
var N=2;
function rows(n){ var a=[]; for(var i=0;i<n;i++) a.push({id:"r"+i,platform:"PS5",newer:true,tag:"v2",have:"v1"}); return a; }
NET=function(u){ return {ok:true,per_console:true,console:"ps5",console_id:"c5",items:rows(N)}; };
TOASTS=[];
await phbCheck(false); await settle(); OUT.first=TOASTS.length;
await phbCheck(false); await settle(); OUT.same=TOASTS.length;
N=3; await phbCheck(false); await settle(); OUT.up=TOASTS.length;
N=2; await phbCheck(false); await settle(); OUT.down=TOASTS.length;
await phbCheck(true); await settle(); OUT.forced=TOASTS.length;
"""


def judge_toasts(o):
    return [
        (o.get("first") == 1, "the first answer with updates in it says so", o),
        (o.get("same") == 1, "...the same answer again says nothing", o),
        (o.get("up") == 2 and o.get("down") == 2, "...a new one says so, one fewer does not", o),
        (o.get("forced") == 3, "...and a Check somebody pressed always answers", o),
    ]


def scan_wiring(page):
    """Calls that live in functions too tied to the document to run here: each must be where it is."""
    miss = []
    rh = page.fn("refreshHealth")
    if "phbNoteServed(h)" not in rh:
        miss.append("refreshHealth notes the console that served the page")
    ra = page.fn("resolveApiFrom")
    if "phbNoteServed(h)" not in ra:
        miss.append("resolveApiFrom notes the console that served the page")
    up = ra.split("var upgraded=function(){", 1)[1].split("};", 1)[0] if "var upgraded=function(){" in ra else ""
    if "pollQueue()" not in up:
        miss.append("upgraded() asks the queue after adopting a PC")
    rc = page.fn("retryCompanion")
    cb = rc.split("tryUpgrade(cands,0,function(){", 1)[1] if "tryUpgrade(cands,0,function(){" in rc else ""
    if "pollQueue()" not in cb:
        miss.append("retryCompanion asks the queue after adopting a PC")
    return miss


# =================================================================================================
# WAVE 3 (page-2): what a press sends, what it arms, and what the console's own lane does
# =================================================================================================
def _qs(url):
    """The query of one request URL as a dict (one value per key)."""
    return dict(urllib.parse.parse_qsl(url.split("?", 1)[1] if "?" in url else ""))


C1_BODIES = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2;
PHB.platform="PS5";
var IT={id:"PPSA99810",kind:"homebrew",platform:"PS5",title:"PSBox",have:true,path:"x",
        con:{api:2,answered:true,held:true}};
PHB.items=[IT];
var BODIES=[];
NET=function(u,o){
  var p=pathOf(u);
  if(p.indexOf("/api/payloads/update")===0||p.indexOf("/api/payloads/get")===0){
    BODIES.push({p:p.split("?")[0],b:JSON.parse(o.body)}); return {ok:true,job_id:"job-1",lane:"fetch"}; }
  if(p.indexOf("/api/download/status")===0) return {ok:true,job_id:"job-1",state:"done",msg:"ok"};
  if(p.indexOf("/api/queue")===0) return {ok:true,tasks:[]};
  return {ok:true,items:[IT],platform:"PS5",console:"ps5",sig:"s",api:2};
};
await phbUpOne({id:"PPSA99810",platform:"PS5",tag:"v1.5.4",newer:true});
await advance(10000);
/* Get more for a console that lacks it while this PC holds it: delivered at once, nothing forced */
IT.con={api:2,answered:true,held:false}; PHB.items=[IT];
phbGetOne("PPSA99810|PS5",false,null); await advance(10000);
/* ...and once the console holds it, "download again" is asked, and only that press forces */
IT.con={api:2,answered:true,held:true}; PHB.items=[IT];
phbGetOne("PPSA99810|PS5",false,null); await advance(100);
OUT.armed=!!(PHB.hold["g:PPSA99810|PS5"]&&PHB.hold["g:PPSA99810|PS5"].arm);
phbGetOne("PPSA99810|PS5",false,null); await advance(10000);
/* a console that is not answering - never answered, or last seen holding it: delivered from this
   PC's copy when it can be, never "download it again" */
IT.con={api:2,answered:false,held:null}; PHB.items=[IT];
phbGetOne("PPSA99810|PS5",false,null); await advance(100);
OUT.offArmed=!!(PHB.hold["g:PPSA99810|PS5"]&&PHB.hold["g:PPSA99810|PS5"].arm); await advance(10000);
IT.con={api:2,answered:false,held:true}; PHB.items=[IT];
phbGetOne("PPSA99810|PS5",false,null); await advance(10000);
OUT.bodies=BODIES;
"""


def judge_c1_bodies(o):
    b = o.get("bodies") or []
    up = b[0]["b"] if len(b) > 0 else {}
    g1 = b[1]["b"] if len(b) > 1 else {}
    g2 = b[2]["b"] if len(b) > 2 else {}
    g3 = b[3]["b"] if len(b) > 3 else {}
    g4 = b[4]["b"] if len(b) > 4 else {}
    return [
        (len(b) == 5, "five presses that each send, five requests", b),
        (o.get("offArmed") is False and g3.get("force") is False and g3.get("deliver") == 1
         and g4.get("force") is False,
         "a console that is not answering is never asked 'download again', and nothing is forced",
         (o.get("offArmed"), g3, g4)),
        (b and b[0]["p"] == "/api/payloads/update" and up.get("deliver") == 1
         and up.get("console") == "ps5" and not up.get("force"),
         "Update delivers to this tab's console, and forces nothing (C1)", up),
        (len(b) > 1 and b[1]["p"] == "/api/payloads/get" and g1.get("deliver") == 1
         and g1.get("console") == "ps5" and g1.get("force") is False,
         "Get more delivers too, at once when only this PC holds it", g1),
        (o.get("armed") is True, "...and asks before downloading again what the console has", o),
        (len(b) > 2 and g2.get("force") is True and g2.get("deliver") == 1,
         "...and only that second press forces a fresh download", g2),
    ]


ARM_ROW = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2;
PHB.platform="PS5"; PHB.items=[];
var BODIES=[], N=0;
NET=function(u,o){
  var p=pathOf(u);
  if(p.indexOf("/api/payloads/update")===0){
    var b=JSON.parse(o.body); BODIES.push(b); N++;
    if(!b.confirm) return {ok:false,needs_confirm:true,
      message:"OnionHEN changes the jailbreak layer. It is not started now. Press again to update it."};
    return {ok:true,job_id:"job-"+N,lane:"fetch"};
  }
  if(p.indexOf("/api/download/status")===0) return {ok:true,job_id:"job-"+N,state:"error",msg:"Not done"};
  if(p.indexOf("/api/queue")===0) return {ok:true,tasks:[{id:"job-"+N,lane:"fetch",phb:{steps:[
      {k:"download",state:"done"},
      {k:"deliver",console:"ps5",state:"error",why:BODIES[BODIES.length-1].downgrade?"":"downgrade",
       next:BODIES[BODIES.length-1].downgrade?"":"confirm",
       msg:"The PS5 has v0.9.1 and this PC has v0.9.0. Press again to put the older one on it."}]}}]};
  return {ok:true,items:[],platform:"PS5",console:"ps5",sig:"s",api:2};
};
var U={id:"onionhen",platform:"PS5",tag:"v0.9.0",newer:true};
var HK="u:onionhen|PS5";
await phbUpOne(U); await advance(500);
OUT.first={arm:!!(PHB.hold[HK]&&PHB.hold[HK].arm), txt:PHB.hold[HK]&&PHB.hold[HK].txt};
await phbUpOne(U); await advance(10000);
OUT.second={arm:!!(PHB.hold[HK]&&PHB.hold[HK].arm), txt:PHB.hold[HK]&&PHB.hold[HK].txt,
            extra:PHB.hold[HK]&&PHB.hold[HK].extra};
await phbUpOne(U); await advance(10000);
OUT.bodies=BODIES;
OUT.toasts=TOASTS.map(function(x){ return x[0]; });
"""


def judge_arm_row(o, en):
    b = o.get("bodies") or []
    f, s = o.get("first") or {}, o.get("second") or {}
    return [
        (f.get("arm") and f.get("txt") == en["phb_arm_update_jb"],
         "a jailbreak-layer Update arms its row: Press again to update it", f),
        (len(b) > 1 and b[1].get("confirm") == 1 and not b[1].get("downgrade"),
         "...and only the second press carries the yes (confirm)", b),
        (s.get("arm") and s.get("txt") == en["phb_arm_downgrade"]
         and (s.get("extra") or {}).get("downgrade") == 1 and (s.get("extra") or {}).get("confirm") == 1,
         "a delivery that stopped to ask about a downgrade arms the row again, keeping the first yes", s),
        (len(b) > 2 and b[2].get("confirm") == 1 and b[2].get("downgrade") == 1,
         "...and the third press carries both", b),
        (any("jailbreak layer" in x for x in o.get("toasts") or []),
         "...and the console's own sentence is what the owner reads", o.get("toasts")),
    ]


TILE_DOWN = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps4"; PHB.pcApi=2;
PHB.platform="PS4";
var IT={id:"DLPH00010",kind:"homebrew",platform:"PS4",title:"DolphinPS4",title_id:"DLPH00010",shape:"pkg",
        here:true,installed:true,_k:"DLPH00010|x",con:{api:2,answered:true,held:true,installed:true}};
PHB.items=[IT];
var BODIES=[];
NET=function(u,o){
  var p=pathOf(u);
  if(p.indexOf("/api/payloads/install")===0){
    var b=JSON.parse(o.body); BODIES.push(b);
    if(!b.downgrade) return {ok:false,needs_confirm:true,downgrade:true,
      message:"The PS4 has v04.17 and this PC has 04.16. Press again to put the older one on it."};
    return {ok:true,ids:["job-3"]};
  }
  return {ok:true,items:[IT],platform:"PS4",console:"ps4",sig:"s",api:2};
};
var B=tile();
phbDo(IT,B,"install",true,0); await advance(3000);
OUT.choice=PHB.choice; OUT.armDown=PHB.armDown;
phbPaintTile(B,IT);
OUT.btns=B.parts.ch.children.map(function(x){ return x.textContent+"|"+x.className; });
var x=B.parts.ch.children.filter(function(x){ return x.className==="b arm"; })[0];
if(x) x.onclick({preventDefault:function(){},stopPropagation:function(){}});
await advance(3000);
OUT.bodies=BODIES;
"""


def judge_tile_down(o, en):
    b = o.get("bodies") or []
    return [
        (o.get("choice") == "DLPH00010|x" and (o.get("armDown") or {}).get("act") == "install",
         "a Send again that would put an older copy on the console asks first (C1)", o),
        (any(x.startswith(en["phb_arm_downgrade"] + "|") for x in o.get("btns") or []),
         "...on the verb that asked: Press again to put the older one on it", o.get("btns")),
        (len(b) == 2 and not b[0].get("downgrade") and b[1].get("downgrade") == 1 and b[1].get("force") == 1,
         "...and only that armed press sends downgrade", b),
    ]


RESTART_CASE = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2;
PHB.platform="PS5"; PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false;
function con(x){ var c={api:2,answered:true,held:true,running:true,version:"1",version_from:"running"};
  for(var k in x) c[k]=x[k]; return c; }
var SMP={id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",title:"ShadowMountPlus",
         on_update:"restart",game_guard:true,live:true,here:true,_k:"smp|x",con:con({})};
var HEN={id:"onionhen",kind:"payload",platform:"PS5",file:"OnionHEN.elf",layer:"jailbreak",live:true,_k:"hen|x",con:con({})};
var P4={id:"ftpsrv-ps4",kind:"payload",platform:"PS4",file:"ftpsrv-ps4.elf",live:true,_k:"f4|x",con:con({})};
var OMNI={id:"omnipad-ps5",kind:"payload",platform:"PS5",file:"OmniPad-PS5.elf",on_update:"manual",live:true,_k:"om|x",con:con({})};
var OURS={id:"pkg-mutant-shop",kind:"payload",platform:"PS5",file:"PKG-MUTANT-SHOP.elf",ours:true,live:true,_k:"o|x",con:con({})};
OUT.offer={smp:phbRestartOffered(SMP), hen:phbRestartOffered(HEN), ps4:phbRestartOffered(P4),
           omni:phbRestartOffered(OMNI), ours:phbRestartOffered(OURS)};
OURS.con.pending={sha:"a",v:"3.99.6",why:"restart"}; OUT.oursWaiting=phbRestartOffered(OURS);
PHB.conGame="PPSA01234"; OUT.offerGame=phbRestartOffered(SMP); PHB.conGame="";
SMP.con.api=2; PHB.pcApi=1; OUT.oldPc=phbRestartOffered(SMP); PHB.pcApi=2;
var BODIES=[], HDRS=[], RS=0;
NET=function(u,o){
  var p=pathOf(u);
  if(p.indexOf("/api/payloads/restarted")===0){ RS++; return RS<2?{ok:true,state:"doing"}:{ok:true,state:"done"}; }
  if(p.indexOf("/api/payloads/restart")===0){ BODIES.push(JSON.parse(o.body));
    return {ok:true,message:"ShadowMountPlus was restarted.",outcome:"running"}; }
  if(p.indexOf("/api/payloads/apply")===0){ HDRS.push((o.headers||{})["X-PMS-Request"]||""); BODIES.push({apply:p});
    return {ok:true,restart:"started",rid:3,steps:[]}; }
  if(p.indexOf("/api/payloads/restarted")===0){ RS++; return RS<2?{ok:true,state:"doing"}:{ok:true,state:"done"}; }
  return {ok:true,items:[SMP],platform:"PS5",console:"ps5",sig:"s",api:2};
};
PHB.items=[SMP]; PHB.choice=SMP._k; var B=tile(); phbPaintTile(B,SMP);
var rb=B.parts.ch.children.filter(function(x){ return x.textContent===EN.phb_restart; })[0];
var EV={preventDefault:function(){},stopPropagation:function(){}};
OUT.has=!!rb;
if(rb){ rb.onclick(EV); OUT.armTxt=rb.textContent; OUT.sentAfterOne=BODIES.length; rb.onclick(EV); }
await advance(3000);
OUT.pc=BODIES.slice(); BODIES=[];
OUT.pcToast=TOASTS.map(function(x){ return x[0]; });
/* ...and on the console's own lane, the console's apply restarts it on a worker */
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; TOASTS=[];
phbRestartPress(SMP,null); await advance(20000);
OUT.con=BODIES.slice(); OUT.hdrs=HDRS; OUT.polled=RS;
OUT.conToast=TOASTS.map(function(x){ return x[0]; });
"""


def judge_restart_case(o, en):
    off = o.get("offer") or {}
    pc = o.get("pc") or []
    cn = o.get("con") or []
    q = _qs(cn[0]["apply"]) if cn and cn[0].get("apply") else {}
    return [
        (off.get("smp") is True and not off.get("hen") and not off.get("ps4") and not off.get("omni")
         and not off.get("ours") and o.get("oursWaiting") is True,
         "Restart is offered for an ordinary running payload, never for a HEN, a PS4 payload or "
         "OmniPad, and for ours only when a newer build of it waits (C3.2, A8)", o),
        (o.get("offerGame") is False and o.get("oldPc") is False,
         "...not while a game runs, and not through a PC that cannot restart anything", o),
        (o.get("has") and o.get("armTxt") == en["phb_arm_restart"] and o.get("sentAfterOne") == 0,
         "the first press only says what the second does", o),
        (len(pc) == 1 and pc[0].get("confirm") == 1 and pc[0].get("console") == "ps5"
         and pc[0].get("id") == "shadowmountplus",
         "...and the second asks the PC to restart it, confirmed (C5)", pc),
        (any("restarted" in x for x in o.get("pcToast") or []), "...and says what happened", o.get("pcToast")),
        (len(cn) == 1 and q.get("name") == "shadowmountplus" and q.get("stage") == "0"
         and q.get("restart") == "1" and q.get("explicit") == "1" and (o.get("hdrs") or [""])[0] == "1",
         "on the console's lane the console's apply is asked, marked as a press (C4)", (cn, o.get("hdrs"))),
        ((o.get("polled") or 0) >= 2 and any(en["phb_restarted"].split("{title}")[1].strip() in x
                                              for x in o.get("conToast") or []),
         "...and its worker is followed until the payload is back", o),
    ]


CON_FETCH = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok";
PHB.platform="PS5"; PHB.conGame=""; PHB.conBusy=0; PHB.cat={items:[]};
var D="b".repeat(64);
function smp(running){ return {id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",
  title:"ShadowMountPlus",repo:"x/smp",asset:"shadowmount",on_update:"restart",game_guard:true,_k:"smp|",
  con:{api:2,answered:true,held:true,running:running,version:"1.7beta6-fix2",version_from:running?"running":"payload-manager",
       pb:{sha:"a".repeat(64),v:"x"},pm:{sha:"a".repeat(64),v:"x"}}}; }
var Q=[], RS=0;
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"1.7beta7",
     assets:[{name:"shadowmountplus.elf",url:"http://gh/a",size:10,digest:D}]};
  if(u.indexOf("/api/engine/fetch")===0){ Q.push(u); return {ok:true,job_id:7}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:7,state:"done",msg:"Downloaded",
     restart:Q.length===1?"started":"",rid:4,outcome:"staged",staged_how:"idle",next:"",steps:[]};
  if(u.indexOf("/api/payloads/restarted")===0){ RS++; return {ok:true,state:"done"}; }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.r1=await phbConsoleGet(smp(true),null,"",null,false,"");
OUT.r2=await phbConsoleGet(smp(false),null,"",null,false,"");
OUT.q=Q; OUT.polled=RS;
"""


def judge_con_fetch(o, en):
    qs = [_qs(u) for u in (o.get("q") or [])]
    q1 = qs[0] if qs else {}
    q2 = qs[1] if len(qs) > 1 else {}
    return [
        (q1.get("item") == "shadowmountplus" and q1.get("platform") == "PS5"
         and q1.get("title") == "ShadowMountPlus",
         "the console lane's fetch names its item and title, so every window's Queue names the row (C4)", q1),
        (q1.get("apply") == "1" and q1.get("pm") == "shadowmountplus.elf",
         "...and the console records and stages the payload itself (apply)", q1),
        (q1.get("restart") == "1" and q2.get("restart") == "0",
         "...with a restart asked only when it was running (C3.1)", (q1.get("restart"), q2.get("restart"))),
        ((o.get("polled") or 0) >= 1 and (o.get("r1") or {}).get("message", "").startswith(
            en["q_out_running"].replace("{console}", "PS5")),
         "...and the restart the console started is followed to its end", o.get("r1")),
        ((o.get("r2") or {}).get("message", "").startswith(en["q_out_staged_idle"].replace("{console}", "PS5")),
         "a stopped one is on the console, to start from its tile", o.get("r2")),
    ]


CON_CURRENT = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok";
PHB.platform="PS5"; PHB.conGame=""; PHB.conBusy=0; PHB.cat={items:[]};
var D="d".repeat(64);
var IT={id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",title:"ShadowMountPlus",
        repo:"x/smp",asset:"shadowmount",on_update:"restart",game_guard:true,_k:"smp|",
        con:{api:2,answered:true,held:true,running:true,version:"1.7beta6-fix2",version_from:"running",
             pb:{sha:D,v:""},pm:{sha:D,v:""},pending:{sha:D,v:"",why:"restart"}}};
PHB.conRaw={state:{have:[{n:"shadowmountplus.elf",ns:""}]}};
var CALLS=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"1.7beta7",
     assets:[{name:"shadowmountplus.elf",url:"http://gh/a",size:10,digest:D}]};
  if(u.indexOf("/api/engine/fetch")===0||u.indexOf("/api/payloads/record")===0||u.indexOf("/api/payloads/apply")===0)
    CALLS.push(u);
  if(u.indexOf("/api/payloads/apply")===0) return {ok:true,restart:"started",rid:5};
  if(u.indexOf("/api/payloads/restarted")===0) return {ok:true,state:"done"};
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.r=await phbConsoleGet(IT,null,"",null,false,"");
await advance(5000);
OUT.calls=CALLS;
"""


def judge_con_current(o, en):
    calls = o.get("calls") or []
    rec = [_qs(c) for c in calls if c.startswith("/api/payloads/record")]
    app = [_qs(c) for c in calls if c.startswith("/api/payloads/apply")]
    return [
        (not any(c.startswith("/api/engine/fetch") for c in calls),
         "a payload whose copies already ARE the release is not downloaded again (C5)", calls),
        (rec and rec[0].get("tag") == "1.7beta7" and rec[0].get("by") == "console"
         and rec[0].get("name") == "shadowmountplus.elf",
         "...its bytes are recorded under the release when the console had no record of them", rec),
        (app and app[0].get("stage") == "0" and app[0].get("restart") == "1" and "explicit" not in app[0],
         "...and the restart is all that was left: asked of the console, which decides it (C3.1)", app),
        ((o.get("r") or {}).get("message") == en["q_out_running"].replace("{console}", "PS5"),
         "...and it says it runs the new copy now", o.get("r")),
    ]


CON_AROUND = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok";
PHB.platform="PS5"; PHB.hbRoot="/mnt/ext1/homebrew"; PHB.cat={items:[]};
PHB.conRaw={state:{pm:[{n:"ps5sxhelper",f:"PS5SXHelper-1.elf",primary:true,slot:"ps5sxhelper"}]}};
var XPS={id:"PPSA97358",kind:"homebrew",platform:"PS5",title:"XPSemu",title_id:"PPSA97358",shape:"folder",ext:".zip",
         repo:"x/xps",asset:"PPSA97358",extras:[{asset:"helper",ext:".elf",stem:"xpsemu-helper"}],_k:"x|"};
var SX2={id:"PPSA99203",kind:"homebrew",platform:"PS5",title:"PS5SX2",title_id:"PPSA99203",shape:"folder",ext:".zip",
         repo:"x/sx2",asset:"PPSA99203",extras:[{asset:"PS5SXHelper",ext:".elf"}],_k:"s|"};
var V3K={id:"vita3k",kind:"homebrew",platform:"PS5",title:"Vita3K",title_id:"PPSA99300",shape:"zip",ext:".zip",
         repo:"x/v3k",asset:"PPSA99300",console_lines:{"/data/whitelist.txt":["PPSA99300"]},_k:"v|"};
var Q=[], STEPS=[], WRITES=[], JOB=0, FILE=null;
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0){
    var r=decodeURIComponent((/repo=([^&]+)/.exec(u)||[])[1]||"");
    if(r==="x/xps") return {ok:true,tag:"Alpha-2.1",assets:[{name:"PPSA97358.zip",url:"http://gh/z",size:9,digest:""},
                                                         {name:"helper.elf",url:"http://gh/h",size:3,digest:""}]};
    if(r==="x/sx2") return {ok:true,tag:"vk-285-177",assets:[{name:"PPSA99203.zip",url:"http://gh/z2",size:9},
                                                          {name:"PS5SXHelper.elf",url:"http://gh/h2",size:3}]};
    return {ok:true,tag:"alpha",assets:[{name:"PPSA99300.zip",url:"http://gh/z3",size:9}]};
  }
  if(u.indexOf("/api/engine/fetch")===0){ Q.push(u); JOB++; return {ok:true,job_id:JOB}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:JOB,state:"done",msg:"Placed",restart:"",steps:[]};
  if(u.indexOf("/api/payloads/step")===0){ STEPS.push(u); return {ok:true}; }
  if(u.indexOf("/api/fs/stat")===0) return FILE===null?{ok:true,exists:false}:{ok:true,exists:true,size:FILE.length};
  if(u.indexOf("/api/fs/read")===0) return {__text:FILE||""};
  if(u.indexOf("/api/fs/write")===0){ var w=bodyText(o.body); WRITES.push(w); FILE=w; return {ok:true}; }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.xps=await phbConsoleGet(XPS,null,"",null,false,"");
OUT.sx2=await phbConsoleGet(SX2,null,"",null,false,"");
OUT.v1=await phbConsoleGet(V3K,null,"",null,false,"");
FILE="PPSA11111"; WRITES=[];
OUT.v2=await phbConsoleGet(V3K,null,"",null,false,""); OUT.w2=WRITES.slice();
WRITES=[];
OUT.v3=await phbConsoleGet(V3K,null,"",null,false,""); OUT.w3=WRITES.slice();
OUT.q=Q; OUT.steps=STEPS;
"""


def judge_con_around(o, en):
    qs = [_qs(u) for u in (o.get("q") or [])]
    helpers = [q for q in qs if q.get("dest") == "/data/pkg-mutant-shop/payloads"]
    hx = helpers[0] if helpers else {}
    hs = helpers[1] if len(helpers) > 1 else {}
    steps = [_qs(u) for u in (o.get("steps") or [])]
    return [
        (hx.get("name") == "xpsemu-helper.elf" and hx.get("pm") == "xpsemu-helper.elf"
         and hx.get("apply") == "1" and hx.get("restart") == "0" and "item" not in hx,
         "a folder app's helper is delivered under its own name, into its own slot, never started (C5, F2)", hx),
        (hx.get("title") == "XPSemu", "...its download named by the app it is for (0.6 item 2)", hx),
        (hs.get("name") == "ps5sxhelper.elf" and hs.get("pm") == "PS5SXHelper-1.elf",
         "...into the slot the console already has for it, when it has one (0.6.3)", hs),
        (any(s.get("k") == "helpers" and s.get("state") == "done" and s.get("job") == "1" for s in steps),
         "...reported as a step of the app's own row", steps),
        ("xpsemu-helper.elf" in ((o.get("xps") or {}).get("message") or ""),
         "...and the owner is told to start it before the app", o.get("xps")),
        (o.get("w2") == ["PPSA11111\nPPSA99300\n"],
         "a missing allowlist line is added after what is there, with LF endings (C5 console_lines)",
         o.get("w2")),
        (o.get("w3") == [], "...and a line already there is not written again", o.get("w3")),
        (any(s.get("k") == "lines" and s.get("state") == "done" for s in steps)
         and any(s.get("k") == "lines" and s.get("state") == "skipped" for s in steps),
         "...each reported as a step: done, or skipped when nothing was missing", steps),
    ]


PROOF = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.platform="PS5"; PHB.cat={items:[]};
var IT={id:"PPSA99810",kind:"homebrew",platform:"PS5",title:"PSBox",title_id:"PPSA99810",shape:"pkg",_k:"p|"};
var MODE="ok", CALLS=[], READS=0, HDR=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads?tids=")===0){
    READS++;
    var st={apps:[],apps_st:[]};
    if(MODE==="ok" && READS>1) st={apps:["PPSA99810"],apps_st:[{t:"PPSA99810",k:"pkg",s:9,m:9}]};
    if(MODE==="same") st={apps:["PPSA99810"],apps_st:[{t:"PPSA99810",k:"pkg",s:5,m:7}]};
    if(MODE==="ps4") st={apps:["PPSA99810"],apps_st:[],taken:READS>1?[{t:"PPSA99810",v:"v1.5.4"}]:[]};
    if(MODE==="ps4same") st={apps:["PPSA99810"],apps_st:[],taken:[{t:"ppsa99810",v:"v1.5.4",m:50}]};
    if(MODE==="ps4again") st={apps:["PPSA99810"],apps_st:[],taken:[{t:"ppsa99810",v:"v1.5.4",m:READS>1?90:50}]};
    return {ok:true,items:null,api:2,state:st};
  }
  if(u.indexOf("/api/install")===0){ CALLS.push("install@"+READS); return {ok:true}; }
  if(u.indexOf("/api/queue")===0) return {ok:true,tasks:[{id:"console-local",state:MODE==="err"?"error":"transferring",msg:"Refused"}]};
  if(u.indexOf("/api/payloads/taken")===0){ CALLS.push(u); HDR.push((o.headers||{})["X-PMS-Request"]||""); return {ok:true}; }
  if(u.indexOf("/api/payloads/step")===0){ CALLS.push(u); return {ok:true}; }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
var R={tag:"v1.5.4",sha:"e".repeat(64),job:9};
await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(20000);
OUT.ok=CALLS.slice(); OUT.hdr=HDR.slice(); CALLS=[]; READS=0;
MODE="same"; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(31*60*1000);
OUT.same=CALLS.slice(); OUT.sameSaid=TOASTS.map(function(x){ return x[0]; }); CALLS=[]; READS=0; TOASTS=[];
MODE="err"; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(31*60*1000);
OUT.err=CALLS.slice(); OUT.errSaid=TOASTS.map(function(x){ return x[0]; }); CALLS=[]; READS=0; TOASTS=[];
MODE="ok"; PHB.conApi=0; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(20000);
OUT.old=CALLS.slice(); OUT.oldReads=READS; CALLS=[]; READS=0; PHB.conApi=2;
MODE="ps4"; IT.platform="PS4"; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(20000);
OUT.ps4=CALLS.slice(); CALLS=[]; READS=0; TOASTS=[];
/* the same release sent again: its note was already there, so nothing is proven until it is written again */
MODE="ps4same"; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(60000);
OUT.ps4sameSoon=TOASTS.map(function(x){ return x[0]; }); await advance(31*60*1000);
OUT.ps4same=CALLS.slice(); CALLS=[]; READS=0; TOASTS=[];
MODE="ps4again"; await phbInstallLocal(IT,"/data/x.pkg",true,"",null,R); await advance(20000);
OUT.ps4again=CALLS.slice(); OUT.ps4againSaid=TOASTS.map(function(x){ return x[0]; });
"""


def judge_proof(o, en):
    ok_calls = o.get("ok") or []
    taken = [_qs(c) for c in ok_calls if c.startswith("/api/payloads/taken")]
    steps = [_qs(c) for c in ok_calls if c.startswith("/api/payloads/step")]
    unproven = en["q_out_unproven"].replace("{console}", "PS5")
    installed = en["q_out_installed"].replace("{console}", "PS4")
    return [
        (ok_calls and ok_calls[0] == "install@1",
         "the title's app.pkg is looked at BEFORE the install is asked for (C5)", ok_calls),
        (taken and taken[0].get("tid") == "PPSA99810" and taken[0].get("tag") == "v1.5.4"
         and taken[0].get("sha") == "e" * 64 and taken[0].get("by") == "console"
         and (o.get("hdr") or [""])[0] == "1",
         "...and the version is recorded once the console shows a NEW app.pkg installed", taken),
        (any(s.get("k") == "install" and s.get("state") == "done" and s.get("job") == "9" for s in steps)
         and any(s.get("k") == "note" and s.get("state") == "done" for s in steps),
         "...with the install and the record as steps of the row", steps),
        (not any(c.startswith("/api/payloads/taken") for c in o.get("same") or [])
         and unproven in (o.get("sameSaid") or []),
         "the same app.pkg as before proves nothing: half an hour later it says so and writes nothing",
         (o.get("same"), o.get("sameSaid"))),
        (not any(c.startswith("/api/payloads/taken") for c in o.get("err") or [])
         and unproven not in (o.get("errSaid") or []),
         "an install the console refused ends the watch at once, with nothing written", o.get("err")),
        (not any(c.startswith("/api/payloads/taken") for c in o.get("old") or []) and o.get("oldReads") == 0,
         "an older console is handed the install exactly as before - no watch, no record", o),
        (not any(c.startswith("/api/payloads/taken") for c in o.get("ps4") or [])
         and any("k=note" in c and "state=done" in c for c in o.get("ps4") or []),
         "a PS4 records its own install; the page only watches for it and reports the step", o.get("ps4")),
        (any("k=install" in c and "state=skipped" in c for c in o.get("same") or []),
         "...and the install step of one never seen installed ends, rather than reading '...' for ever",
         o.get("same")),
        (installed not in (o.get("ps4sameSoon") or [])
         and not any("k=note" in c and "state=done" in c for c in o.get("ps4same") or []),
         "the same release sent again to a PS4 is not 'installed' because its old note says that tag",
         (o.get("ps4sameSoon"), o.get("ps4same"))),
        (installed in (o.get("ps4againSaid") or [])
         and any("k=note" in c and "state=done" in c for c in o.get("ps4again") or []),
         "...it is once the PS4 writes the note again at its verdict", (o.get("ps4againSaid"), o.get("ps4again"))),
    ]


PS4_ARCHIVE = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS4";
PHB.hbDir="/data/pkg-mutant-shop/homebrews"; PHB.hbRoot=""; PHB.cat={items:[]};
var IT={id:"CUSA00001",kind:"homebrew",platform:"PS4",title:"Zipped",title_id:"CUSA00001",ext:".zip",
        repo:"x/z",asset:"Zipped",_k:"z|"};
var Q=[], INST=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v2",assets:[{name:"Zipped-v2.zip",url:"http://gh/z",size:9}]};
  if(u.indexOf("/api/engine/fetch")===0){ Q.push(u); return {ok:true,job_id:3}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:3,state:"done",
      path:"/data/pkg-mutant-shop/homebrews/IV0000-CUSA00001_00-ZIPPED0000000000.pkg",restart:"",steps:[]};
  if(u.indexOf("/api/install")===0){ INST.push(JSON.parse(o.body)); return {ok:true}; }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.acts=phbActs(IT).map(function(a){ return a.k; });
OUT.r=await phbConsoleGet(IT,null,"",null,false,"");
OUT.q=Q; OUT.inst=INST;
"""


def judge_ps4_archive(o):
    q = _qs((o.get("q") or [""])[0])
    inst = o.get("inst") or []
    return [
        (o.get("acts") == ["install"], "a PS4 archive that carries a package can be installed on the console", o),
        (q.get("archive") == "1" and q.get("root") == "/data/pkg-mutant-shop/homebrews",
         "...fetched as an archive, opened into the folder its packages live in", q),
        (inst and inst[0].get("install_key") ==
         "local:/data/pkg-mutant-shop/homebrews/IV0000-CUSA00001_00-ZIPPED0000000000.pkg",
         "...and the package that came out of it is installed like any other (C5)", inst),
    ]


PLACED = r"""
PHB.onConsole=true; PHB.platform="PS5"; DOM["#phbGets"]=new FakeEl("div","");
PHB.items=[{id:"y2jb",kind:"payload",platform:"PS5",place:"/data/y2jb_update.zip",shape:"file",repo:"x/y",title:"Y2JB"},
           {id:"hyperhen",kind:"payload",platform:"PS5",repo:"x/h",title:"HyperHEN"}];
phbGetsPaint(); OUT.con=DOM["#phbGets"].__html;
PHB.onConsole=false; DOM["#phbGets"]=new FakeEl("div",""); phbGetsPaint(); OUT.pc=DOM["#phbGets"].__html;
"""


def judge_placed(o):
    return [
        ("Y2JB" not in (o.get("con") or "") and "HyperHEN" in (o.get("con") or ""),
         "a file a PC places is not offered on the console's own lane (C5)", o.get("con")),
        ("Y2JB" in (o.get("pc") or ""), "...and still is on a PC's", o.get("pc")),
    ]


TILE_NOTE = r"""
DOM["#phbNote"]=new FakeEl("div","");
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcName="ASUS-LAP"; PHB.platform="PS5"; PHB.console="ps5";
var IT={id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",version:"9.9",
        title:"ShadowMountPlus",here:true,live:true,_k:"smp|x",
        con:{api:2,answered:true,held:true,running:true,version:"1.7beta6-fix2",version_from:"running",
             run_version:"1.7beta6-fix2",pending:{sha:"a",v:"1.7beta7",why:"restart"},pm:{v:"1.7beta7",sha:"a"}}};
PHB.items=[IT]; var B=tile(); phbPaintTile(B,IT);
var fx=B.children.filter(function(x){ return x.classList.contains("fx"); })[0];
OUT.m=B.parts.m.innerHTML; OUT.fx=fx?fx.textContent:null; OUT.fxShown=fx?fx.style.display:null;
OUT.tip=B.getAttribute("data-tip");
IT.con.pending=null; phbPaintTile(B,IT); OUT.fxGone=fx?fx.style.display:null;
phbPaint(); OUT.pcNote=DOM["#phbNote"].textContent;
PHB.onConsole=true; phbPaint(); OUT.conNote=DOM["#phbNote"].textContent;
PHB.pcCantReach=true; phbPaint(); OUT.cantNote=DOM["#phbNote"].textContent; PHB.pcCantReach=false;
"""


def judge_tile_note(o, en):
    return [
        ((o.get("m") or "").startswith(en["phb_running"] + " · 1.7beta6-fix2") and "9.9" not in (o.get("m") or ""),
         "the tile prints the version the console RUNS, never the catalogue's (A0.3, A8)", o.get("m")),
        (o.get("fx") == en["phb_pending_restart"] and o.get("fxShown") == "",
         "...and what is left to do on a second line of its own", o),
        (en["phb_pending_restart"] in (o.get("tip") or "") and "1.7beta7" in (o.get("tip") or ""),
         "...whole in the tooltip, with where each version came from", o.get("tip")),
        (o.get("fxGone") == "none", "...and the line goes when nothing is left to do", o.get("fxGone")),
        (o.get("pcNote") == en["phb_facts_via"].replace("{console}", "PS5").replace("{pc}", "ASUS-LAP"),
         "the footer says whose facts these are, and through which PC (A8)", o.get("pcNote")),
        (o.get("conNote") == en["phb_facts_alone"].replace("{console}", "PS5"),
         "...or that no PC is answering", o.get("conNote")),
        ((o.get("cantNote") or "").endswith(en["phb_pc_cannot_reach"].replace("{pc}", "ASUS-LAP")),
         "...or that the PC cannot reach this console", o.get("cantNote")),
    ]


# ---- pass 2: what the verifier found -------------------------------------------------------------
# THE FRONT END'S ROW, NOT ITS PARTNER'S: the chain's pin is shared, and a partner that needed a
# fetch of its own overwrote the job id the front end's "Installed with it" step was posted to.
PARTNERS_JOB = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=%(api)d; PHB.tls="ok"; PHB.platform="PS4";
PHB.hbDir="/data/pkg-mutant-shop/homebrews"; PHB.cat={items:[]};
var FRONT={id:"BGEN00070",kind:"homebrew",platform:"PS4",title:"RArch",title_id:"BGEN00070",shape:"pkg",ext:".pkg",
           repo:"x/ra",asset:"RArch","with":["BGEN00071"],_k:"ra|"};
var CORES={id:"BGEN00071",kind:"homebrew",platform:"PS4",title:"RArch cores",title_id:"BGEN00071",shape:"pkg",ext:".pkg",
           repo:"x/ra",asset:"cores",offer:true,_k:"rc|"};
PHB.items=[FRONT,CORES];
var JOB=0, STEPS=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"rarch-v1.22.2-15",
     assets:[{name:"RArch.pkg",url:"http://gh/a",size:9},{name:"cores.pkg",url:"http://gh/b",size:9}]};
  if(u.indexOf("/api/engine/fetch")===0){ JOB++; return {ok:true,job_id:JOB}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:JOB,state:"done",msg:"ok",restart:"",steps:[]};
  if(u.indexOf("/api/install/status")===0) return {ok:true,active:false};
  if(u.indexOf("/api/install")===0) return {ok:true};
  if(u.indexOf("/api/payloads/step")===0){ STEPS.push(u); return {ok:true}; }
  if(u.indexOf("/api/queue")===0) return {ok:true,tasks:[]};
  return {ok:true,items:null,api:2,sig:"x",state:{apps:[],apps_st:[]}};
};
OUT.r=await phbConsoleGet(FRONT,null,"",null,false,"");
await advance(60000);
OUT.steps=STEPS;
"""


def judge_partners_job(o):
    st = [_qs(u) for u in o.get("steps") or []]
    part = [s for s in st if s.get("k") == "partners"]
    return [
        (len(part) == 1 and part[0].get("job") == "1" and part[0].get("msg") == "RArch cores",
         "the partner's result is a step of the FRONT END's row, whatever job the partner started", st),
    ]


def judge_partners_job_old(o):
    return [(not (o.get("steps") or []), "a 3.99.4 console is sent no step reports at all (C5: api:2 only)",
             o.get("steps"))]


# THE JAILBREAK LAYER IS ASKED ON THE CONSOLE'S LANE TOO (C1), worded from con.autoload.
JB_CONSOLE = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS5";
PHB.cat={items:[]};
function hen(auto){ return {id:"onionhen",kind:"payload",platform:"PS5",title:"OnionHEN",file:"OnionHEN.elf",
  layer:"jailbreak",repo:"x/hen",asset:"OnionHEN",_k:"hen|",con:{api:2,answered:true,held:true,running:false,
  autoload:auto,pm:{sha:"a".repeat(64),v:"v0.0.12"},pb:{sha:"b".repeat(64),v:"v0.9.0"}}}; }
var Q=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v0.9.1",
     assets:[{name:"OnionHEN.elf",url:"http://gh/a",size:9,digest:"c".repeat(64)}]};
  if(u.indexOf("/api/engine/fetch")===0){ Q.push(u); return {ok:true,job_id:1}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:1,state:"done",msg:"ok",restart:"",outcome:"staged",steps:[]};
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
var U={id:"onionhen",platform:"PS5",tag:"v0.9.1",newer:true}, HK="u:onionhen|PS5", GK="g:onionhen|PS5";
PHB.items=[hen(false)];
await phbUpOne(U); await advance(500);
OUT.up1={fetches:Q.length, arm:!!(PHB.hold[HK]&&PHB.hold[HK].arm), extra:(PHB.hold[HK]||{}).extra||null};
OUT.say1=TOASTS.map(function(x){ return x[0]; }); TOASTS=[];
await phbUpOne(U); await advance(20000);
OUT.up2={fetches:Q.length, q:Q[0]||""};
Q=[]; PHB.hold={}; PHB.items=[hen(true)];
await phbGetOne("onionhen|PS5",false,null); await advance(500);
OUT.get1={fetches:Q.length, arm:!!(PHB.hold[GK]&&PHB.hold[GK].arm)};
OUT.say2=TOASTS.map(function(x){ return x[0]; });
await phbGetOne("onionhen|PS5",false,null); await advance(20000);
OUT.get2={fetches:Q.length};
"""


def judge_jb_console(o, en):
    u1, u2 = o.get("up1") or {}, o.get("up2") or {}
    g1, g2 = o.get("get1") or {}, o.get("get2") or {}
    now = en["phb_jb_update_now"].replace("{title}", "OnionHEN")
    boot = en["phb_jb_update_boot"].replace("{title}", "OnionHEN")
    return [
        (u1.get("fetches") == 0 and u1.get("arm") is True and (u1.get("extra") or {}).get("confirm") == 1,
         "a console-lane Update of the jailbreak layer downloads nothing on the first press, and arms its row", u1),
        (now in (o.get("say1") or []), "...saying what it changes, and that it is not started now", o.get("say1")),
        (u2.get("fetches") == 1 and _qs(u2.get("q") or "").get("apply") == "1",
         "...and only the second press fetches and stages it", u2),
        (g1.get("fetches") == 0 and g1.get("arm") is True and boot in (o.get("say2") or []),
         "Get more asks the same way, and says it starts at the next boot when Payload Manager autoloads it",
         (g1, o.get("say2"))),
        (g2.get("fetches") == 1, "...and fetches on the second press", g2),
    ]


# A PS5 PAYLOAD IN THIS APP'S FOLDER ONLY IS NOT CURRENT: Payload Manager starts another copy, or none.
PB_ONLY = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS5";
PHB.cat={items:[]};
var D="d".repeat(64);
var IT={id:"hyperhen",kind:"payload",platform:"PS5",file:"HyperHEN.elf",title:"HyperHEN",repo:"x/h",asset:"HyperHEN",
        _k:"h|",con:{api:2,answered:true,held:true,running:false,pb:{sha:D,v:""},pm:null}};
PHB.conRaw={state:{have:[{n:"hyperhen.elf",ns:D}]}};
var Q=[];
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v2",assets:[{name:"HyperHEN.elf",url:"http://gh/a",size:9,digest:D}]};
  if(u.indexOf("/api/engine/fetch")===0){ Q.push(u); return {ok:true,job_id:1}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:1,state:"done",msg:"ok",restart:"",steps:[]};
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.r=await phbConsoleGet(IT,null,"",null,false,"");
OUT.q=Q.slice(); Q=[];
IT.con.pm={sha:D,v:"",f:"HyperHEN.elf",primary:true};
OUT.r2=await phbConsoleGet(IT,null,"",null,false,"");
OUT.q2=Q.slice();
"""


def judge_pb_only(o, en):
    return [
        (len(o.get("q") or []) == 1 and _qs((o.get("q") or [""])[0]).get("pm") == "HyperHEN.elf",
         "a PS5 payload held in this app's folder only is fetched and staged into Payload Manager (C5)", o.get("q")),
        (not (o.get("q2") or []) and (o.get("r2") or {}).get("message") == en["q_out_current"].replace("{console}", "PS5"),
         "...and once Payload Manager's copy is the release too, nothing is downloaded", o),
    ]


# THE CHOICE ROW'S FIRST PRESS SURVIVES A REPAINT, and a row that closes forgets it.
TILE_ARM = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2;
PHB.platform="PS5"; PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false;
var SMP={id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",title:"ShadowMountPlus",
         on_update:"restart",game_guard:true,live:true,here:true,_k:"smp|x",
         con:{api:2,answered:true,held:true,running:true,version:"1",version_from:"running"}};
var HEN={id:"onionhen",kind:"payload",platform:"PS5",file:"OnionHEN.elf",title:"OnionHEN",layer:"jailbreak",
         live:false,here:true,_k:"hen|x",con:{api:2,answered:true,held:true,running:false,version:"v0.9.0",
         version_from:"payload-manager"}};
var SENT=0, DO=[];
NET=function(u,o){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/restart")===0){ SENT++; return {ok:true}; }
  if(p.indexOf("/api/payloads/")===0 && o && o.method==="POST"){ DO.push({p:p,b:JSON.parse(o.body||"{}")}); return {ok:true}; }
  return {ok:true,items:[SMP,HEN],platform:"PS5",console:"ps5",sig:"s",api:2}; };
var EV={preventDefault:function(){},stopPropagation:function(){}};
function btn(B,words){ return B.parts.ch.children.filter(function(x){ return words.indexOf(x.textContent)>=0; })[0]; }
PHB.items=[SMP,HEN]; PHB.choice=SMP._k; var B=tile(); phbPaintTile(B,SMP);
btn(B,[EN.phb_restart]).onclick(EV);
phbPaintTile(B,SMP);                     /* a poll repaints the tile between the two presses */
var rb=btn(B,[EN.phb_restart,EN.phb_arm_restart]);
OUT.afterRepaint=rb&&rb.textContent;
if(rb) rb.onclick(EV);
await advance(3000); OUT.sent=SENT;
PHB.choice=HEN._k; var H=tile(); phbPaintTile(H,HEN);
H.parts.ch.children[0].onclick(EV);
phbPaintTile(H,HEN);
OUT.henAfterRepaint=H.parts.ch.children[0].textContent;
H.parts.ch.children[0].onclick(EV); await advance(3000);
OUT.henSent=DO.map(function(x){ return x.p.split("?")[0]+"|"+(x.b.confirm||0); });
PHB.choice=SMP._k; var C=tile(); phbPaintTile(C,SMP);
btn(C,[EN.phb_restart]).onclick(EV);
PHB.choice=""; phbPaintTile(C,SMP); PHB.choice=SMP._k; phbPaintTile(C,SMP);
OUT.reopened=(btn(C,[EN.phb_restart,EN.phb_arm_restart])||{}).textContent||"";
"""


def judge_tile_arm(o, en):
    hs = o.get("henSent") or []
    return [
        (o.get("afterRepaint") == en["phb_arm_restart"], "an armed Restart still reads as armed after a repaint",
         o.get("afterRepaint")),
        (o.get("sent") == 1, "...and the second press restarts it (it used to arm it again)", o.get("sent")),
        (o.get("henAfterRepaint") == en["phb_arm_jb"] and len(hs) == 1 and hs[0].endswith("|1"),
         "the jailbreak layer's arm survives a repaint too, and its second press carries the yes",
         (o.get("henAfterRepaint"), hs)),
        (o.get("reopened") == en["phb_restart"], "a row closed and opened again asks from the start",
         o.get("reopened")),
    ]


# ANOTHER COPY: named where the page can name it, never "cannot name" where it cannot see the copy.
COPIES = r"""
var A="a".repeat(64), Bs="b".repeat(64);
var pc={api:2,answered:true,held:true,running:false,version:"0.6.0",version_from:"payload-manager",
  pm:{f:"pldmgr_v0.6.0.elf",sha:A,v:"0.6.0",primary:true},pb:{sha:A,v:"0.6.0"},copies_differ:true};
var it={id:"pldmgr",kind:"payload",platform:"PS5",file:"pldmgr.elf"};
var x=JSON.parse(JSON.stringify(it)); x.con=pc; OUT.pc=phbTileLine(x);
/* a PC that sends the block's `other` (payloads.console_facts): its window names the copy too */
var pc2=JSON.parse(JSON.stringify(pc)); pc2.other={v:"0.6.3",where:"pm"};
var x2=JSON.parse(JSON.stringify(it)); x2.con=pc2; OUT.pcNamed=phbTileLine(x2);
function raw(rv){ return {api:2,console:"c",shop_version:"3.99.5",boot:100,state:{
  have:[{n:"pldmgr.elf",s:1,sha:A,rv:"0.6.0",vf:"known"}],
  pm:[{n:"pldmgr",f:"pldmgr_v0.6.0.elf",slot:"pldmgr",layout:2,primary:true,s:1,m:1,sha:A,rv:"0.6.0",vf:"known"},
      {n:"pldmgr",f:"pldmgr_v0.6.3.elf",slot:"pldmgr",layout:1,primary:false,s:1,m:1,sha:Bs,rv:rv,vf:"known"}],
  live:[],live_asked:["pldmgr"],live_x:[]}}; }
var y=JSON.parse(JSON.stringify(it)); y.con=phbConsoleFacts(it,raw("0.6.3"),[],false); OUT.con=phbTileLine(y);
OUT.conOther=JSON.parse(JSON.stringify(y.con)).other;
var z=JSON.parse(JSON.stringify(it)); z.con=phbConsoleFacts(it,raw(""),[],false); OUT.unnamed=phbTileLine(z);
"""


def judge_copies(o, en):
    pc, con, un = o.get("pc") or {}, o.get("con") or {}, o.get("unnamed") or {}
    return [
        (pc.get("sub_v") == "@phb_other_build"
         and pc.get("sub") == en["phb_two_copies"].replace("{v}", en["phb_other_build"]),
         "on a PC's block, a differing copy the page cannot see is 'a different build', never 'cannot name'", pc),
        (con.get("sub_v") == "0.6.3", "...while the console's own window names it", con),
        (o.get("conOther") == {"v": "0.6.3", "where": "pm"},
         "...as a field of the block, so the PC's window can name it too", o.get("conOther")),
        ((o.get("pcNamed") or {}).get("sub_v") == "0.6.3"
         and (o.get("pcNamed") or {}).get("sub") == en["phb_two_copies"].replace("{v}", "0.6.3"),
         "...and a PC's block that carries it is printed by its name", o.get("pcNamed")),
        (un.get("sub_v") == "@phb_unnamed_build", "...and a copy the console itself cannot name says so", un),
    ]


# UPDATE ALL COUNTS WHAT IT WOULD TAKE, and says nothing false when every row asked or waits.
UPD_ALL = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2; PHB.platform="PS5";
PHB.upsFor="ps5"; PHB.checking=false; PHB.items=[];
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
function row(id,pend){ var r={id:id,platform:"PS5",title:id.toUpperCase(),have:"1",tag:"2",newer:true};
  if(pend){ r.pending_release=true; r.pending={why:"restart",v:"2"}; } return r; }
function drawn(){ return DOM["#phbUps"].__html.indexOf('id="phbUpAll"')>=0; }
PHB.ups=[row("a",1),row("b",1)]; phbUpsPaint(); OUT.pendOnly=drawn(); OUT.badge=DOM["#phbUpN"].textContent;
PHB.ups=[row("a",1),row("c",0)]; phbUpsPaint(); OUT.oneTake=drawn();
PHB.ups=[row("a",1),row("c",0),row("d",0)]; phbUpsPaint(); OUT.twoTake=drawn();
NET=function(u,o){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/update")===0) return {ok:false,needs_confirm:true,message:"asks"};
  return {ok:true,items:[],platform:"PS5",console:"ps5",sig:"s",api:2}; };
var all=DOM["#phbUps"].parts["#phbUpAll"];
OUT.hasBtn=!!(all&&all.onclick);
if(all&&all.onclick){ all.onclick(); await advance(5000); }
OUT.toasts=TOASTS.map(function(x){ return x[0]; });
"""


def judge_upd_all(o, en):
    return [
        (o.get("pendOnly") is False and o.get("badge") == "2",
         "rows that only wait for a restart draw no Update all (they still count as something to do)", o),
        (o.get("oneTake") is False and o.get("twoTake") is True and o.get("hasBtn") is True,
         "...it is drawn for two rows it would actually take", o),
        (en["phb_upd_none"] not in (o.get("toasts") or []) and (o.get("toasts") or []).count("asks") == 2,
         "Update all over rows that each asked for a second press says nothing false after them", o.get("toasts")),
    ]


# ANOTHER PROGRAM'S FILE GOES BACK BYTE FOR BYTE: a byte that is not UTF-8 is not replaced.
LINES_BYTES = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2;
var V3K={id:"vita3k",kind:"homebrew",platform:"PS5",title:"Vita3K",console_lines:{"/data/whitelist.txt":["PPSA99300"]}};
var BYTES="PPSA11111 # caf\u00e9 \u00ff\n", WR=[];
NET=function(u,o){
  if(u.indexOf("/api/fs/stat")===0) return {ok:true,exists:true,size:BYTES.length};
  if(u.indexOf("/api/fs/read")===0) return {__bytes:BYTES};
  if(u.indexOf("/api/fs/write")===0){ WR.push(o.body); return {ok:true}; }
  return {ok:true};
};
OUT.r=await phbConsoleLines(V3K,"");
OUT.w=WR.map(function(b){ return (b instanceof Uint8Array)?Array.prototype.slice.call(b):String(b); });
OUT.want=Array.prototype.slice.call(Buffer.from(BYTES+"PPSA99300\n","latin1"));
"""


def judge_lines_bytes(o):
    w = o.get("w") or []
    return [
        (len(w) == 1 and w[0] == o.get("want") and (o.get("r") or {}).get("added") == 1,
         "a line is added to another program's file and every byte that was there stays as it was", w),
    ]


# THE FILES A FOLDER APP READS BESIDE ITSELF ARE A STEP OF ITS ROW ON THE CONSOLE'S LANE (C5).
DATA_STEP = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok"; PHB.platform="PS5";
PHB.hbRoot="/mnt/ext1/homebrew"; PHB.cat={items:[]};
var APP={id:"PPSA99301",kind:"homebrew",platform:"PS5",title:"Lister",title_id:"PPSA99301",shape:"folder",ext:".zip",
         repo:"x/l",asset:"PPSA99301",data_files:{"list":{dest:"/data/lister/list.json",create:"[]"}},_k:"l|"};
var STEPS=[], WR=[], HAVE=false;
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v1",assets:[{name:"PPSA99301.zip",url:"http://gh/z",size:9}]};
  if(u.indexOf("/api/engine/fetch")===0) return {ok:true,job_id:4};
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:4,state:"done",msg:"Placed",restart:"",steps:[]};
  if(u.indexOf("/api/payloads/step")===0){ STEPS.push(u); return {ok:true}; }
  if(u.indexOf("/api/fs/stat")===0) return HAVE?{ok:true,exists:true,size:2}:{ok:true,exists:false};
  if(u.indexOf("/api/fs/write")===0){ WR.push(u); return {ok:true}; }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.r1=await phbConsoleGet(APP,null,"",null,false,""); OUT.s1=STEPS.slice(); OUT.w1=WR.slice(); STEPS=[]; WR=[]; HAVE=true;
OUT.r2=await phbConsoleGet(APP,null,"",null,false,""); OUT.s2=STEPS.slice(); OUT.w2=WR.slice();
"""


def judge_data_step(o):
    s1 = [_qs(u) for u in o.get("s1") or []]
    s2 = [_qs(u) for u in o.get("s2") or []]
    return [
        (len(o.get("w1") or []) == 1 and any(s.get("k") == "data" and s.get("state") == "done" and s.get("job") == "4"
                                            for s in s1),
         "a folder app's data file is written on the console's lane and reported as its row's data step", (o.get("w1"), s1)),
        (not (o.get("w2") or []) and any(s.get("k") == "data" and s.get("state") == "skipped" for s in s2),
         "...never over one that is there, and then the step reads skipped", (o.get("w2"), s2)),
    ]


# THE TILE'S WORD SAYS WHAT THE CONSOLE'S JOB IS DOING.
BUSY_WORD = r"""
var it={id:"psbox",kind:"homebrew",platform:"PS5",title_id:"PPSA99810",title:"PSBox",
        con:{api:2,answered:true,held:true,installed:true,job:{state:"downloading",pct:42}}};
OUT.dl=phbTileLine(it).word; it.con.job.state="installing"; OUT.inst=phbTileLine(it).word;
"""


def judge_busy_word(o, en):
    return [
        (o.get("dl") == en["phb_busy_on"].replace("{console}", "PS5").replace("{pct}", "42"),
         "a console's download reads as one", o.get("dl")),
        (o.get("inst") == en["phb_busy_install_on"].replace("{console}", "PS5").replace("{pct}", "42"),
         "...and the same job placing the file reads as installing, not as a download", o.get("inst")),
    ]


def pass2(page, html, en):
    check("a partner's step lands on the front end's row", page, html, PARTNERS_JOB % {"api": 2},
          judge_partners_job, [
        ("phbInstallLocal", "phbConsoleWith(mates,b,s,job);", "phbConsoleWith(mates,b,s);"),
        ("phbConsoleWith", 'if(mainJob) phbConsoleStep(b,mainJob,"partners",', 'if(mainJob) phbConsoleStep(b,mainJob+1,"partners",'),
    ])
    check("a 3.99.4 console gets no step reports", page, html, PARTNERS_JOB % {"api": 1},
          judge_partners_job_old, [
        ("phbConsoleWith", "var mainJob=(pin && Number(pin.api)>=2) ? (job||0) : 0;", "var mainJob=job||0;"),
    ])
    check("the jailbreak layer on the console's lane", page, html, JB_CONSOLE, lambda o: judge_jb_console(o, en), [
        ("phbUpOne", "      var ask=phbJbAsk(it,extra);\n      if(ask) return ask;\n", ""),
        ("phbGetOne", "      var ask=phbJbAsk(it,extra);\n      if(ask) return ask;\n", ""),
        ("phbJbAsk", 'con.autoload?"phb_jb_update_boot":"phb_jb_update_now"', '"phb_jb_update_now"'),
    ])
    check("a payload in this app's folder only", page, html, PB_ONLY, lambda o: judge_pb_only(o, en), [
        ("phbConsoleGet", '(plat!=="PS5" || (!!con.pm && con.pm.sha===dg))', '(plat!=="PS5" || !con.pm || con.pm.sha===dg)'),
    ])
    check("the choice row's first press", page, html, TILE_ARM, lambda o: judge_tile_arm(o, en), [
        ("phbPaintTile", '        else if((o.k==="restart" || jb) && armedNow()){ x.textContent=t(armWord); x.className="b arm"; }\n', ""),
        ("phbPaintTile", "          PHB.armTile={k:it._k, act:o.k, until:Date.now()+20000};", "          PHB.armTile=null;"),
        ("phbPaintTile", "      if(PHB.armTile && PHB.armTile.k===it._k) PHB.armTile=null;\n", ""),
    ])
    check("another copy on the console", page, html, COPIES, lambda o: judge_copies(o, en), [
        ("phbTileLine", "    if(ov===null){", "    if(false){"),
        ("phbTileLine", '    else if(con.other && typeof con.other==="object") ov=String(con.other.v||"");\n', ""),
        ("phbConsoleFacts", "      con.other=hit2?{v:hit2.v,where:hit2.where}:null;\n", ""),
    ])
    check("Update all", page, html, UPD_ALL, lambda o: judge_upd_all(o, en), [
        ("phbUpsPaint", "(nTake>1?'<button", "(rows.length>1?'<button"),
        ("phbUpsPaint", '        if(_took) toast(tsub("phb_upd_took",{n:_took}),"ok");\n'
                        '        else if(!list.length) toast(t(_left),"warn");',
         '        toast(_took?tsub("phb_upd_took",{n:_took}):t("phb_upd_none"), _took?"ok":"warn");'),
    ])
    check("another program's file, byte for byte", page, html, LINES_BYTES, judge_lines_bytes, [
        ("phbFsText", 'if(typeof r.arrayBuffer!=="function" || typeof Uint8Array==="undefined")', "if(true)"),
    ])
    check("a folder app's data files on the console's lane", page, html, DATA_STEP, judge_data_step, [
        ("phbConsoleAround", '      if(api2) phbConsoleStep(base,jobId,"data",n?"done":"skipped","");\n', ""),
        ("phbDataFiles", "      if(st && st.ok!==false && (st.size!=null || st.exists)) return 0;",
         "      if(false) return 0;"),
    ])
    check("the tile's word for a console's job", page, html, BUSY_WORD, lambda o: judge_busy_word(o, en), [
        ("phbTileLine", 'String(job.state||"")==="downloading"?"phb_busy_on":"phb_busy_install_on"', '"phb_busy_on"'),
    ])


# A CONSOLE'S CODE IS NEVER A TOAST (3.99.5 item 8): every console-lane sentence a restart worker, a
# restart step or an apply answer hands over goes through phbSaid, so "did-not-come-back" is never
# shown as words - the page's own sentence is - while a real sentence is kept as it came.
SAID = r"""
API=""; PHB.base=""; PHB.onConsole=true; state.onConsole=true; PHB.conApi=2; PHB.tls="ok";
PHB.platform="PS5"; PHB.conGame=""; PHB.conBusy=0; PHB.pcBusy=false; PHB.cat={items:[]};
var SENT="It is not in Payload Manager's list, so it was not restarted - start it from its tile";
function smp(){ return {id:"shadowmountplus",kind:"payload",platform:"PS5",file:"shadowmountplus.elf",
  title:"ShadowMountPlus",on_update:"restart",game_guard:true,live:true,here:true,_k:"smp|x",
  con:{api:2,answered:true,held:true,running:true,version:"1",version_from:"running",
       pending:{sha:"d".repeat(64),v:"",why:"restart"}}}; }
var MODE="";
NET=function(u,o){
  var p=pathOf(u);
  if(p.indexOf("/api/payloads/restarted")===0)
    return {ok:true,state:"failed",why:"did-not-come-back",msg:MODE==="said"?SENT:"did-not-come-back"};
  if(p.indexOf("/api/payloads/apply")===0){
    if(MODE==="applyfail") return {ok:true,restart:"failed",why:"did-not-come-back",message:"did-not-come-back",steps:[]};
    if(MODE==="applyerr") return {ok:false,error:"game-running"};
    return {ok:true,restart:"started",rid:3,steps:[]};
  }
  return {ok:true,items:null,api:2,sig:"x",state:{}};
};
OUT.direct=[phbSaid("did-not-come-back","F"),phbSaid("  It did not come back  ","F"),phbSaid("","F"),
            phbSaid(null),phbSaid("Game-running","F"),phbSaid("busy",""),phbSaid("\u00a0game-running\u00a0","F")];
async function press(mode){ MODE=mode; TOASTS=[]; await phbRestartPress(smp(),null); await advance(1000);
  return TOASTS.map(function(x){ return x[0]; }); }
OUT.pressCode=await press("code"); OUT.pressSaid=await press("said");
OUT.pressApply=await press("applyfail"); OUT.pressErr=await press("applyerr");
MODE="code";
OUT.endWatch=(await phbConsolePayloadEnd(smp(),{job:{restart:"started",rid:3,outcome:"staged",steps:[]}},"",true)).message;
OUT.endStep=(await phbConsolePayloadEnd(smp(),{job:{restart:"failed",outcome:"staged",
  steps:[{k:"restart",state:"error",msg:"did-not-come-back"}]}},"",true)).message;
OUT.endStepSaid=(await phbConsolePayloadEnd(smp(),{job:{restart:"failed",outcome:"staged",
  steps:[{k:"restart",state:"error",msg:SENT}]}},"",true)).message;
OUT.endMsg=(await phbConsolePayloadEnd(smp(),{job:{},message:"busy"},"",false)).message;
PHB.conRaw={state:{have:[{n:"shadowmountplus.elf",ns:"d".repeat(64)}]}};
var REL={tag:"1.7beta7"};
async function cur(mode){ MODE=mode; return (await phbConsoleCurrent(smp(),"",null,REL,"d".repeat(64),"shadowmountplus.elf")).message; }
OUT.curWatch=await cur("code"); OUT.curSaid=await cur("said"); OUT.curApply=await cur("applyfail");
OUT.say=tsub("q_out_current",{console:"PS5"}); OUT.nx=phbPendingNext("restart");
"""


def judge_said(o, en):
    code = "did-not-come-back"
    rf = en["phb_restart_failed"]
    d = o.get("direct") or []
    say = o.get("say") or ""

    def clean(xs):
        return all(code not in str(x) for x in xs)
    return [
        (d == ["F", "It did not come back", "F", "", "Game-running", "", "F"],
         "phbSaid keeps a sentence, trimmed, and gives the fallback for nothing or a reason's code", d),
        (rf in (o.get("pressCode") or []) and clean(o.get("pressCode") or []),
         "a Restart whose worker answered only a code says the page's sentence", o.get("pressCode")),
        (any(x.startswith("It is not in Payload Manager's list") for x in o.get("pressSaid") or []),
         "...and the console's own sentence when it sent one", o.get("pressSaid")),
        (rf in (o.get("pressApply") or []) and clean(o.get("pressApply") or []),
         "...an apply that failed with only a code says it too", o.get("pressApply")),
        (rf in (o.get("pressErr") or []) and all("game-running" not in x for x in o.get("pressErr") or []),
         "...and so does an apply refused with only a code", o.get("pressErr")),
        (str(o.get("endWatch") or "").endswith(" - " + rf) and clean([o.get("endWatch")]),
         "the console's own download: a restart worker's code is not said", o.get("endWatch")),
        (str(o.get("endStep") or "").endswith(" - " + rf) and clean([o.get("endStep")]),
         "...nor a restart step's code", o.get("endStep")),
        (str(o.get("endStepSaid") or "").endswith(" - It is not in Payload Manager's list, so it was not "
                                                  "restarted - start it from its tile"),
         "...while a restart step's sentence is", o.get("endStepSaid")),
        (o.get("endMsg") == en["phb_get_done"], "...and a download answer's code is not either", o.get("endMsg")),
        (o.get("curWatch") == say + " - " + rf, "a payload already current: a worker's code is not said",
         o.get("curWatch")),
        (str(o.get("curSaid") or "").startswith(say + " - It is not in Payload Manager's list"),
         "...its sentence is", o.get("curSaid")),
        (o.get("curApply") == say + ((" - " + o.get("nx")) if o.get("nx") else "") and clean([o.get("curApply")]),
         "...and an apply's code leaves what is left to do instead", o.get("curApply")),
    ]


def check_errtext(page, html):
    """errText, run: a refusal that carries a sentence is said by the sentence (the PS4's place
    refusal, `wrong_console`), and a file that is not the project is said by the item's name (F3)."""
    def run(pg):
        js = ("var EN=" + json.dumps(pg.en()) + ";\n"
              "function t(k){ return (k in EN)?EN[k]:k; }\n"
              "function tsub(k,v){ var s=t(k),p; for(p in v){ s=s.split('{'+p+'}').join(String(v[p])); } return s; }\n"
              + pg.var("ERR_KEY") + "\n" + pg.var("ERR_CODE_KEY") + "\n" + pg.fn("errText") + "\n"
              "console.log(JSON.stringify({wc:errText({ok:false,error:'wrong_console',detail:'That is the PS5 build.'},'f'),"
              "bn:errText({ok:false,error:'bad_name'},'f'),"
              "np:errText({error_code:'not-the-project',title:'PS5 Linux loader',message:'That download is not it.'},'f'),"
              "np0:errText({error_code:'not-the-project',message:'That download is not it.'},'f')}));\n")
        return run_js(js)
    o = run(page)
    en = page.en()
    good = [
        (o.get("wc") == "That is the PS5 build.", "a refusal's own sentence is said, not its code", o),
        (o.get("bn") == "Bad name", "...and a bare code still reads as words", o),
        (o.get("np") == en["msg_err_not_the_project"].replace("{title}", "PS5 Linux loader"),
         "a file that is not the project says which item (F3)", o),
        (o.get("np0") == "That download is not it.", "...and with no name, the server's own sentence", o),
    ]
    for g, w, y in good:
        ok(g, "errText: %s" % w, y)
    bad = perturb(html, page, "errText", "?r.detail:(r.error||r.detail))||null;", "?(r.error||r.detail):(r.error||r.detail))||null;")
    if bad is not None:
        o2 = run(bad)
        ok(o2.get("wc") != "That is the PS5 build.", "errText: the case notices the sentence being dropped", o2)


# THE CON BLOCK ON ITS EDGE CASES, against payloads.console_facts itself: a PS4 that reports one of
# GoldHEN's own ports answering (never proof of a payload of ours), a same_size project's package
# found only by its length (never this title's) and an ordinary one that is, a console's own
# download job shown for 15 minutes after it ends and then no more, a copy listed under a root with
# a trailing slash, and a second copy of a folder app whose bytes are the same (said, never
# "differing"). They are tools/fixtures/console_facts_cases.json's own rows, read here by id: this
# file used to build copies of them, and the same cases then ran twice. Each one's `expect` is what
# the page must give, and payloads.console_facts must give the page's whole block.
FACTS_EXTRA_IDS = ("ps4-ftpsrv-goldhen-port-answering", "xcloud4-same-size-not-kept-by-length",
                   "xcloud4-kept-by-length-not-same-size",
                   "ps5sx2-job-done-shown-two-roots-same-bytes", "ps5sx2-job-done-aged-out")
_NOW_RX = re.compile(r"^@now-(\d+)$")


def _resolve_now(o, now):
    """An "@now-<n>" in a table answer is this run's clock minus n seconds (the table's reading)."""
    if isinstance(o, dict):
        return dict((k, _resolve_now(v, now)) for k, v in o.items())
    if isinstance(o, list):
        return [_resolve_now(v, now) for v in o]
    m = _NOW_RX.match(o) if isinstance(o, str) else None
    return int(now) - int(m.group(1)) if m else o


def facts_extra_in():
    import time
    now = int(time.time())
    doc = json.load(io.open(os.path.join(HERE, "fixtures", "console_facts_cases.json"),
                            encoding="utf-8"))
    by = dict((c.get("id"), c) for c in doc.get("cases") or [])
    out = []
    for cid in FACTS_EXTRA_IDS:
        c = by.get(cid)
        ok(c is not None and c.get("answered", True) is not False and c.get("answer"),
           "the shared table still has %s, answered" % cid)
        if c is None or not c.get("answer"):
            continue
        out.append({"id": cid, "it": c["it"], "answer": _resolve_now(c["answer"], now),
                    "apps": c.get("apps") or [], "pc_busy": bool(c.get("pc_busy")),
                    "want": c.get("expect") or {}})
    return out, now


FACTS_EXTRA = r"""
NOW=%(now)d*1000;
var IN=%(cases)s;
OUT.cons=IN.map(function(c){ return phbConsoleFacts(c.it,c.answer,c.apps||[],!!c.pc_busy); });
"""


def judge_facts_extra(o, cases):
    try:
        os.environ.setdefault("PMS_CONFIG", os.path.join(tempfile.mkdtemp(prefix="pms-lanes-cfg-"),
                                                         "config.json"))
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "companion"))
        import payloads as PY  # noqa: E402
    except Exception as e:  # noqa: BLE001
        return [(False, "companion/payloads.py imports, so the two con blocks can be compared", e)]
    skip = ("pc_ahead", "pc_behind", "answered", "age_s", "console")
    out = [(len(cases) == len(FACTS_EXTRA_IDS), "every edge case of the shared table is run",
            [c["id"] for c in cases])]
    got = o.get("cons") or []
    for i, c in enumerate(cases):
        g = got[i] if i < len(got) else {}
        py = json.loads(json.dumps(PY.console_facts(c["it"], PY.parse_console_doc(c["answer"]),
                                                    c["apps"], pc_busy=c["pc_busy"])))
        a = dict((k, v) for k, v in py.items() if k not in skip)
        b = dict((k, v) for k, v in (g or {}).items() if k not in skip)
        out.append((a == b, "%s: the page and payloads.console_facts agree" % c["id"],
                    sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))))
        for k, v in c["want"].items():
            out.append(((g or {}).get(k) == v, "%s: %s is %r" % (c["id"], k, v), (g or {}).get(k)))
    return out


def narrow_css_faults(text):
    """What is wrong with the rules that keep a tile and a drawer row inside a phone's width."""
    faults = []
    m = re.search(r"@media \(max-width:620px\)\{\s*#phb \.phbgrid\{grid-template-columns:([^}]*)\}", text)
    col = m.group(1).strip() if m else ""
    # A bare 1fr is at least as wide as the widest unwrapped line in it: 738px in a 354px panel.
    if not col.startswith("minmax(0,"):
        faults.append("the phone's tile column is %r, not minmax(0,...)" % (col or "missing"))
    # The name on a line of its own, so the button sits in the same place on every row.
    if "html.pmob .phbups .ur:not(.one) .nm{flex:1 1 100%}" not in text:
        faults.append("a phone drawer row's name does not take a line of its own")
    return faults


def title_attr_count(text):
    """ready_check's guard, read the same way: the page carries no title=" at all, because the PS5's
    browser never shows a native tooltip (the hover tip is data-tip). A URL key written as
    "&title=" counts too - the guard cannot tell the two apart, and it turned ready_check red."""
    return text.count('title="')


def check_no_title_attr(html):
    ok(title_attr_count(html) == 0, "the page carries no title=\" (ready_check's tooltip guard)",
       title_attr_count(html))
    back = html.replace("'&title='+encodeURIComponent(", '"&title="+encodeURIComponent(', 1)
    ok(back != html and title_attr_count(back) > 0, "...and a console-lane fetch written with \"&title=\" is caught")


def check_narrow_css(html):
    f = narrow_css_faults(html)
    ok(not f, "a narrow panel's tiles and drawer rows stay inside its width", f)
    # The check can fail: the 3.99.4 column, and the row rule taken out.
    old = html.replace("#phb .phbgrid{grid-template-columns:minmax(0,1fr)}", "#phb .phbgrid{grid-template-columns:1fr}")
    ok(old != html and narrow_css_faults(old), "a bare 1fr phone column is caught")
    gone = html.replace("html.pmob .phbups .ur:not(.one) .nm{flex:1 1 100%}\n", "")
    ok(gone != html and narrow_css_faults(gone), "a phone drawer row without its own name line is caught")


def wave3(page, html, en):
    _fx, _now = facts_extra_in()
    check("the con block on the shared table's edge cases", page, html,
          FACTS_EXTRA % {"now": _now, "cases": json.dumps(_fx)}, lambda o: judge_facts_extra(o, _fx), [
        ("phbConsoleFacts", "pok=port>0 && port!==9090 && PHB_GOLDHEN_PORTS.indexOf(port)<0;", "pok=port>0;"),
        ("phbConsoleFacts", "if(!k && sz && !it.same_size) for(", "if(!k && sz) for("),
        ("phbConsoleFacts", 'root:S(e.root).replace(/\\/+$/,"")});', 'root:S(e.root)});'),
        ("phbConsoleFacts", "      if(!other && others.length) other=others[0];\n", ""),
        ("phbConsoleFacts", "Date.now()/1000-jb2.ended>=900", "Date.now()/1000-jb2.ended>=9e12"),
    ])
    check("Update and Get more deliver", page, html, C1_BODIES, judge_c1_bodies, [
        ("phbUpOne", "var body={id:u.id,platform:u.platform,async:1,deliver:1,console:phbPressConsole()};",
         "var body={id:u.id,platform:u.platform,async:1};"),
        ("phbGetOne", "var body={id:parts[0],platform:parts[1],force:!!force,async:1,deliver:1,console:phbPressConsole()};",
         "var body={id:parts[0],platform:parts[1],force:!!force,async:1};"),
        ("phbGetOne", "if(armed){ delete PHB.hold[hk]; if(!extra) force=true; }", "if(armed){ delete PHB.hold[hk]; }"),
        ("phbGetOne", "var conLacks=!!(it && it.con && (it.con.answered===false || it.con.held!==true));",
         "var conLacks=false;"),
        ("phbGetOne", "var conLacks=!!(it && it.con && (it.con.answered===false || it.con.held!==true));",
         "var conLacks=!!(it && it.con && it.con.answered!==false && it.con.held===false);"),
    ])
    check("a row asked for a second press", page, html, ARM_ROW, lambda o: judge_arm_row(o, en), [
        ("phbUpOne", "    if(r && r.needs_confirm){ phbArmRow(hk,r,extra); return false; }\n", ""),
        ("phbUpOne", ".then(function(res){ return phbAskAgain(base,r.job_id,res); });", ";"),
        ("phbArmRow", "  if(prev) for(k in prev) if(prev.hasOwnProperty(k)) x[k]=prev[k];\n", ""),
    ])
    check("a tile asked about a downgrade", page, html, TILE_DOWN, lambda o: judge_tile_down(o, en), [
        ("phbDo", "PHB.armDown=r.downgrade?{k:it._k,act:act,until:Date.now()+20000}:null;", "PHB.armDown=null;"),
        ("phbDo", "downgrade:(extra&&extra.downgrade)?1:0})},", "downgrade:0})},"),
    ])
    check("the Restart press", page, html, RESTART_CASE, lambda o: judge_restart_case(o, en), [
        ("phbRestartOffered", '  if(x.action==="restart") return true;\n', "  return true;\n"),
        ("phbPaintTile", '      if(phbRestartOffered(it)) opts=opts.concat(', '      if(false) opts=opts.concat('),
        ("phbRestartPress", '"&stage=0&restart=1&explicit=1"', '"&stage=0&restart=1"'),
        ("phbRestartWatch", '        if(st==="done"||st==="failed") return done(r);\n', ""),
    ])
    check("the console lane's fetch", page, html, CON_FETCH, lambda o: judge_con_fetch(o, en), [
        ("phbConsoleGet", "'&title='+encodeURIComponent(String(it.title||it.id||\"\"))+", ""),
        ("phbConsoleGet", '(isPayload?("&apply=1&restart="+(wantRestart?1:0)):"")+', '(isPayload?"&apply=1&restart=0":"")+'),
        ("phbConsolePayloadEnd", 'if(jj.restart==="started" && jj.rid){', "if(false){"),
    ])
    check("a console's code is never a toast", page, html, SAID, lambda o: judge_said(o, en), [
        ("phbSaid", "(!s || /^[a-z0-9]+(-[a-z0-9]+)*$/.test(s))", "(!s)"),
        ("phbRestartPress", 'message:phbSaid(w.msg,t("phb_restart_failed"))',
         'message:String(w.msg||"")||t("phb_restart_failed")'),
        ("phbRestartPress", 'message:phbSaid(r.message,t("phb_restart_failed"))',
         'message:String(r.message||"")||t("phb_restart_failed")'),
        ("phbRestartPress", 'message:phbSaid(errText(r,t("phb_restart_failed")),t("phb_restart_failed"))',
         'message:errText(r,t("phb_restart_failed"))'),
        ("phbConsolePayloadEnd", '" - "+phbSaid(w.msg,t("phb_restart_failed"))',
         '" - "+(String(w.msg||"")||t("phb_restart_failed"))'),
        ("phbConsolePayloadEnd", "rm=phbSaid(x.msg,rm);", "rm=String(x.msg||rm);"),
        ("phbConsolePayloadEnd", 'message:phbSaid(res.message,t("phb_get_done"))+',
         'message:(String(res.message||"")||t("phb_get_done"))+'),
        ("phbConsoleCurrent", '" - "+phbSaid(x.msg,t("phb_restart_failed"))',
         '" - "+(String(x.msg||"")||t("phb_restart_failed"))'),
        ("phbConsoleCurrent", 'phbSaid(r.message,""):""', 'String(r.message||""):""'),
    ])
    check("a payload already current on the console", page, html, CON_CURRENT,
          lambda o: judge_con_current(o, en), [
        ("phbConsoleGet", "      return phbConsoleCurrent(it,b,s,rel,dg,landas);\n", "      ;\n"),
        ("phbConsoleCurrent", "  var rec=(ns!==dg && rel.tag)", "  var rec=(false)"),
    ])
    check("what a folder app needs around it", page, html, CON_AROUND, lambda o: judge_con_around(o, en), [
        ("phbConsoleHelpers", 'if(!pmf) pmf=x.stem?(String(x.stem)+".elf"):String(a.name||"");',
         'if(!pmf) pmf=String(a.name||"");'),
        ("phbConsoleHelpers", "if(es===stem && e.primary===true && e.f) pmf=String(e.f);", ""),
        ("phbConsoleHelpers", "'&title='+encodeURIComponent(String(it.title||it.id||\"\"))+", ""),
        ("phbConsoleLines", '        var body=cur; if(body && body.charAt(body.length-1)!=="\\n") body+="\\n";\n',
         "        var body=cur;\n"),
        ("phbConsoleAround", '      if(api2) phbConsoleStep(base,jobId,"helpers",', '      if(false) phbConsoleStep(base,jobId,"helpers",'),
        # CONTRACT 0.7: the Vita3K and PS5SX2 catalogue notes say installing does these steps, so
        # phbConsoleAround stays - with its lines step, and called after a folder app's unpack
        ("phbConsoleAround", '      if(api2) phbConsoleStep(base,jobId,"lines",l.failed?"error":"done",l.said.join(" "));\n', ""),
        ("phbConsoleGet", "          return phbConsoleAround(it,rel,b,s,r.job_id).then(function(more){",
         '          return Promise.resolve("").then(function(more){'),
    ])
    check("an install recorded only on proof", page, html, PROOF, lambda o: judge_proof(o, en), [
        ("phbInstallLocal", "watch=Number(s.api)>=2 && !!tid;", "watch=!!tid;"),
        ("phbProofWatch", "(!pre || Number(pre.s)!==Number(e.s) || Number(pre.m)!==Number(e.m))", "true"),
        ("phbProofWatch", 'if(row && (row.state==="error" || row.state==="canceled")){', "if(false){"),
        ("phbProofWatch", 'if(plat==="PS4" || (!tag && !sha)){', "if(!tag && !sha){"),
        ("phbProofWatch", "if(fresh || !preT || !phbVerSame(preT.v,tag) || (Number(x.m)||0)!==preT.m) noted=true;",
         "noted=true;"),
        ("phbProofWatch", 'phbConsoleStep(base,jobId,"install","skipped",', 'phbConsoleStep(base,jobId,"install","queued",'),
        ("phbProofPre", "if(e && String(e.t||\"\").toUpperCase()===tid) tk={v:String(e.v||\"\"),m:Number(e.m)||0};", ""),
    ])
    check("a PS4 archive that carries a package", page, html, PS4_ARCHIVE, judge_ps4_archive, [
        ("phbConsoleGet", 'if(plat==="PS4" && /\\.pkg$/i.test(jp)){', "if(false){"),
        ("phbConsoleGet", '(plat==="PS4"?dest:"")', '""'),
    ])
    check("placed files on the console's lane", page, html, PLACED, judge_placed, [
        ("phbGetsPaint", '    if(PHB.onConsole && (i.place || String(i.shape||"")==="file")) return false;\n', ""),
    ])
    check("the tile line and the footer", page, html, TILE_NOTE, lambda o: judge_tile_note(o, en), [
        ("phbPaintTile", '  if(m) m.innerHTML=esc(L.word)+(L.ver?(" · "+esc(L.ver)):"")',
         '  if(m) m.innerHTML=esc(L.word)+(it.version?(" · "+esc(it.version)):"")'),
        ("phbPaintTile", "  if(L.sub) tip.unshift(L.sub);\n", ""),
        ("phbPaint", '    else if(PHB.onConsole) nt=tsub("phb_facts_alone",{console:cn});\n', '    else if(false) nt="";\n'),
    ])
    check_errtext(page, html)
    check_narrow_css(html)
    check_no_title_attr(html)
    pass2(page, html, en)


def scan_api(page):
    """No Payloads & Homebrews function calls api() directly (C5)."""
    bad = []
    for name in page.fn_names(r"(?:phb\w*|openPHB)"):
        s = page.fn_span(name)
        if not s:
            continue
        body = page.code[s[0]:s[1]]
        for m in re.finditer(r"(?<![\w.$])api\(", body):
            bad.append("%s:%d" % (name, page.line + page.code.count("\n", 0, s[0] + m.start())))
    return bad


def main():
    html = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    page = Page(html)
    en = page.en()
    for k in ("phb_not_checked", "phb_ups_pc_only", "q_out_downloaded"):
        ok(k in en, "the English dictionary has %s" % k)
    cat = json.load(io.open(os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8"))
    rcp = os.path.join(HERE, "fixtures", "restart_cases.json")
    rc = json.load(io.open(rcp, encoding="utf-8")).get("cases") or [] if os.path.exists(rcp) else []
    ok(bool(rc), "tools/fixtures/restart_cases.json has its cases")
    global PRELUDE
    PRELUDE = PRELUDE + "\nvar REALCAT=" + json.dumps(cat) + ";\nvar RCASES=" + json.dumps(rc) + ";\n"

    # ---- no PHB function calls api() directly, and the scan bites
    bad = scan_api(page)
    ok(not bad, "no Payloads & Homebrews function calls api() directly", bad)
    p2 = perturb(html, page, "phbUpstream", 'return apiAt(b,"/api/payloads/upstream?repo="',
                 'return api("/api/payloads/upstream?repo="')
    if p2:
        ok(bool(scan_api(p2)), "...and the scan finds one put back")

    check("lane reset", page, html, LANE_RESET, judge_lane_reset, [
        ("tryUpgrade", "if(API!==_wasApi||_wasOn!==false){ try{ phbLaneReset(); }catch(e){} }", ""),
        ("companionLost", "if(API!==_wasApi||_wasOn!==true){ try{ phbLaneReset(); }catch(e){} }", ""),
        ("phbLaneReset", 'PHB.console=""; PHB.cid="";', 'PHB.cid="";'),
        ("phbLaneReset", 'PHB.pcName=""; PHB.fullAt=0;', "PHB.fullAt=0;"),
    ])
    check("a console chain keeps what its console said", page, html, PARTNERS_PIN,
          lambda o: judge_partners_pin(o, en), [
        ("phbConsoleGet", 'return phbInstallLocal(it, dest+"/"+landas, nested, b, s, {tag:',
         'return phbInstallLocal(it, dest+"/"+landas, nested, b, undefined, {tag:'),
        ("phbConsoleGet", "var dest=phbConsoleDest(it,s);", "var dest=phbConsoleDest(it);"),
        ("phbConsoleGet", "phbConsoleRoot(it,s)", "phbConsoleRoot(it)"),
        ("phbConsoleWith", "  return chain.then(function(){ try{ phbAfter(); }catch(e){} });",
         "  return chain.then(function(){});"),
    ])
    check("pinned console chain", page, html, PINNED_CONSOLE_CHAIN, judge_pinned_console, [
        ("phbConsoleGet", "return phbJobWatch(r.job_id,btn,label,onPct,b).then(",
         "return phbJobWatch(r.job_id,btn,label,onPct).then("),
        ("phbInstallLocal", "Promise.resolve(phbDataFiles(it,b))", "Promise.resolve(phbDataFiles(it))"),
    ])
    check("pinned PC job watch", page, html, PINNED_PC_WATCH, judge_pinned_pc, [
        ("phbDo", "          },base).then(function(res){", "          }).then(function(res){"),
    ])
    check("the override", page, html, OVERRIDE, judge_override, [
        ("phbCantReach", "PHB.base=on?API_ORIGIN:API;", "PHB.base=API;"),
        ("phbFromConsole", "var _gs=(typeof PHB===\"object\"&&PHB&&PHB.pcCantReach&&PHB.conGames)||",
         "var _gs="),
        ("phbCantReachTick", "r.console_answered===true) phbCantReach(false);", "r.console_answered===true) {}"),
        ("phbDo", 'if(act==="run" && it.con && it.con.running===true){', "if(false){"),
        ("phbLoad", 'if(c){ if(it.kind==="payload") o.live=c.running;', 'if(false){ if(it.kind==="payload") o.live=c.running;'),
    ])
    check("the override's lane, tab and first question", page, html, OVERRIDE_EDGES, judge_override_edges, [
        ("phbCantReach", "  PHB.onConsole=on;\n", ""),
        ("phbConsoles", "  if(PHB.pcCantReach){", "  if(false){"),
        ("phbLoad", 'var plat=String((typeof PROFILE==="object"&&PROFILE&&PROFILE.platform)||PHB.platform||"").toUpperCase();',
         'var plat=String(PHB.platform||(typeof PROFILE==="object"&&PROFILE&&PROFILE.platform)||"").toUpperCase();'),
    ])
    check("the override's first check", page, html, OVERRIDE_SWEEP % {"up": "true"}, judge_override_sweep, [
        ("phbLoad", "      return phbCantReach(true);", "      phbCantReach(true); return;"),
        ("phbCheckSoon", "if(!PHB.open || !PHB.autoWant) return;", "if(!PHB.open) return;"),
    ])
    check("the override with a console that does not answer", page, html, OVERRIDE_SWEEP % {"up": "false"},
          judge_override_sweep_down, [
        ("phbCantReach", "  PHB.items=[];\n", ""),
    ])
    check("stale answers", page, html, STALE, judge_stale, [
        ("phbLoad", "function mine(){ return g===PHB.loadGen && base===PHB.base; }",
         "function mine(){ return true; }"),
    ])
    check("a check the panel left behind", page, html, TAB_MID_CHECK, judge_tab_mid_check, [
        ("phbCheck", "function live(){ return g===PHB.checkGen; }", "function live(){ return true; }"),
    ])
    check("a sweep the panel left behind", page, html, SWEEP_STALE, judge_sweep_stale, [
        ("phbConsoleSweep", "    if(g!==PHB.checkGen) return;\n    rows=phbRowsFor(mine,rels);",
         "    rows=phbRowsFor(mine,rels);"),
        ("phbConsoleSweep", "if(g===PHB.checkGen) PHB.upsFor=PHB.console;", "PHB.upsFor=PHB.console;"),
    ])
    check("check coalescing and the automatic limit", page, html, COALESCE, judge_coalesce, [
        ("phbCheck", "    PHB.checkAgain={force:!!((PHB.checkAgain&&PHB.checkAgain.force)||force)};\n", ""),
        ("phbAutoCheck", "var wait=(PHB.lastAutoCheck||0)+PHB_AUTO_MS-Date.now();", "var wait=0;"),
        ("phbLoad", "if(r.csig){ if(PHB.sigBase && String(r.csig)!==PHB.csig) autoPc=true;",
         "if(r.csig){ if(false) autoPc=true;"),
        ("phbLoad", "      if(autoPc) phbSigMoved(poll);", "      if(autoPc && poll) phbSigMoved(poll);"),
    ])
    check("the console's update signal", page, html, USIG, judge_usig, [
        ("phbLoad", "if(us && us!==PHB.usig){ if(PHB.sigBase) autoCon=true; PHB.usig=us; }",
         "if(us && us!==PHB.usig){ PHB.usig=us; }"),
        ("phbLoad", "if(us && us!==PHB.usig){", "if(us!==PHB.usig){"),
    ])
    check("?sig=", page, html, SIG, judge_sig, [
        ("phbLoad", '      add("sig="+encodeURIComponent(PHB.sig));', '      qs+="";'),
        ("phbLoad", '(!conLane || Number(PHB.conApi)>=2)', "true"),
    ])
    check("?sig= on a console's own page", page, html, SIG_FULL, judge_sig_full, [
        ("phbLoad", "var full=!conLane && !!PHB.servedCid && Date.now()-(PHB.fullAt||0)>=15000;", "var full=false;"),
    ])
    check("the accept rule", page, html, ACCEPT, lambda o: judge_accept(o, en), [
        ("phbUpsVerdict", 'if(!(Number(PHB.pcApi)>=2)) return "take";', 'return "take";'),
        ("phbUpsPaint", "  if(PHB.upsPcOnly)\n", "  if(false)\n"),
    ])
    check("what the drawer says about whose rows they are", page, html, DRAWER_WORDS,
          lambda o: judge_drawer_words(o, en), [
        ("phbCheck", "        else phbUpsNotChecked();\n", ""),
        ("phbCheck", "      phbUpsNotChecked();\n      return;", "      return;"),
        ("phbUpsPaint", "  if(PHB.upsAnswered===false && !notFor)\n", "  if(false)\n"),
    ])
    check("a toast only when it is news", page, html, TOASTS_CASE, judge_toasts, [
        ("phbUpsNews", "  return !!force || n>was;", "  return !!force || n>0;"),
    ])
    check("the bold tag is its own console's", page, html, BOLD, judge_bold, [
        # the tile's line is worded by phbTileLine now (CONTRACT A8), the bold tag with it
        ("phbTileLine", "  var up=phbUpsMine()?phbUpFor(it):null;", "  var up=phbUpFor(it);"),
        ("phbUpsMine", "return PHB.upsFor===PHB.console;", "return true;"),
    ])
    check("the served console", page, html, SERVED, judge_served, [
        ("phbLoad", 'var asked=PHB.console||PHB.servedCid||"";', 'var asked=PHB.console||"";'),
        ("phbNoteServed", "&& !PHB.servedCid)", ")"),
    ])
    check("the catalogue first", page, html, CAT_FIRST, judge_cat_first, [
        ("phbLoad", "if(PHB.cat) return Promise.resolve(PHB.cat);", ""),
        ("phbLoad", 'state.onConsole===true));', 'false));'),
        ("phbLoad", 'var pq=(plat==="PS5")?"":phbLivePortsQuery(cat.items);', "var pq=phbLivePortsQuery(cat.items);"),
    ])
    check("the catalogue first, on a PS4", page, html, CAT_FIRST_PS4, judge_cat_first_ps4, [
        ("phbLoad", 'var sq=(plat==="PS4")?"":phbLiveQuery(cat.items,"PS5");', 'var sq=phbLiveQuery(cat.items,"PS5");'),
        ("phbLoad", 'var plat=String((typeof PROFILE==="object"&&PROFILE&&PROFILE.platform)||PHB.platform||"").toUpperCase();',
         'var plat=String(PHB.platform||(typeof PROFILE==="object"&&PROFILE&&PROFILE.platform)||"").toUpperCase();'),
    ])
    check("the tab", page, html, TAB, lambda o: judge_tab(o, en), [
        ("phbPaint", "          phbLoad().then(function(){ return phbCheck(false); });\n", "          phbLoad();\n"),
        ("phbUpsPaint", 'notFor?t("phb_not_checked"):', ""),
        ("phbConsoleSweep", "if(g===PHB.checkGen) PHB.upsFor=PHB.console;", ""),
        ("phbPaint", 'PHB.csig=""; PHB.usig=""; PHB.sigBase=false;', 'PHB.sigBase=false;'),
    ])
    check("Update chains its check", page, html, UPONE, judge_upone, [
        ("phbAfter", "return phbLoad(true).then(function(){ return phbCheck(false); });",
         "phbLoad(true); return phbCheck(false);"),
        ("phbUpsPaint", "phbUpOne(list[k],null,true)", "phbUpOne(list[k],null)"),
    ])
    check("a press that worked looks again", page, html, AFTER_PRESS, judge_after_press, [
        ("phbDo", "    if(okAns) phbAfter();\n", "    if(false) phbAfter();\n"),
        ("phbGetOne", "      phbAfter();\n      return true;", "      return true;"),
    ])
    check("the panel's poll", page, html, POLL, judge_poll, [
        ("openPHB", "    if(!PHB.loadP) phbLoad(true,true);", "    phbLoad(true,true);"),
        ("openPHB", "    try{ if(phbAnyBusy()) pollQueue(); }catch(e){}", ""),
    ])

    # ---- calls in functions too tied to the document to run here: they must stay where they are
    miss = scan_wiring(page)
    ok(not miss, "the console that served the page, and the queue after an adoption, are wired in", miss)
    for fn_name, old, new in [
            ("refreshHealth", "      try{ phbNoteServed(h); }catch(e){}\n", ""),
            ("resolveApiFrom", "      try{ phbNoteServed(h); }catch(e){}", ""),
            ("resolveApiFrom", "refreshHealth();pollQueue(); }", "refreshHealth(); }"),
            ("retryCompanion", "        try{ pollQueue(); }catch(e){}\n", "")]:
        bad = perturb(html, page, fn_name, old, new)
        if bad is not None:
            ok(bool(scan_wiring(bad)), "...and the scan notices %s losing it" % fn_name)
    check("busy keys", page, html, BUSY, judge_busy, [
        ("phbBusyOf", "if(a && a.v && a.k!==it._k && !phbNow(a.k)) return a.v;", "if(a && a.v) return a.v;"),
        ("phbBusySet", "PHB.busyAka[a]={k:it._k,v:v}; return;", "return;"),
        ("phbRepaintBusy", "if(x && (k===it._k || (!cur && phbAka(x)===phbAka(it))))",
         "if(false)"),
    ])
    check("tile existence", page, html, TILES, judge_tiles, [
        ("phbFill", "i.here!==true && !(i.con && i.con.held===true)) return false;",
         '!(i.kind==="homebrew" && i.here===true)) return false;'),
    ])
    check("the live queries and the stem rule", page, html, QUERIES, lambda o: judge_queries(o, cat), [
        ("phbStem", "for(var i=0;i<4;i++){", "for(var i=0;i<1;i++){"),
        ("phbLivePortsQuery", "PHB_GOLDHEN_PORTS.indexOf(p)>=0", "false"),
        ("phbLiveQuery", 'if(it.kind!=="payload" || it.helper_for || it.ours ||', 'if(it.kind!=="payload" || it.helper_for ||'),
        ("phbLiveQuery", "  help.sort();\n", ""),
    ])

    # ---- the page's half of the restart decisions (CONTRACT C3, G2.3)
    check("the restart decisions", page, html, RESTART, lambda o: judge_restart(o, rc), [
        ("phbRestartRule", "if(String(d.plat||\"\").toUpperCase()===\"PS4\") return r(no,\"ps4-cannot-stop\");", ""),
        ("phbRestartRule", "(d.game_guard || inSet(PHB_GAME_GUARD))", "d.game_guard"),
        ("phbRestartRule", "if(!explicit && on!==\"\" && on!==\"restart\")", "if(on!==\"\" && on!==\"restart\")"),
        ("phbPendingWhy", "return autoload?\"next-boot\":\"restart-console\";", "return \"next-boot\";"),
        ("phbRestartRule", r'function nm(x){ return String(x==null?"":x).replace(/^\s+|\s+$/g,"").toLowerCase(); }',
         r'function nm(x){ return String(x==null?"":x); }'),
        ("phbRestartRule", "(!!proc && list.indexOf(proc)>=0)", "false"),
        ("phbRestartRule", '(typeof d.running==="number" && d.running>0)', "false"),
    ])
    check("the restart rule against payloads.py", page, html, RESTART_FUZZ, restart_vs_python, [
        ("phbRestartRule", r'function nm(x){ return String(x==null?"":x).replace(/^\s+|\s+$/g,"").toLowerCase(); }',
         r'function nm(x){ return String(x==null?"":x); }'),
        ("phbRestartRule", '(typeof d.running==="number" && d.running>0)', "false"),
    ])

    # ---- wave 3 (page-2): presses, arming, Restart and the console's own lane
    wave3(page, html, en)

    print("test_phb_lanes: %s (%d checks)" % ("FAIL" if _fails else "OK", _n[0]))
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
