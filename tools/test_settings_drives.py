#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: Settings > Your games shows ONE folder and every drive, and the game panel says what it
cannot install.

4.0.0 MERGED THE TWO FOLDERS AND READS EVERY DRIVE. C:\\Mutant Games and C:\\Mutant Payloads &
HomeBrews became one folder, <main drive>\\Mutant Shop (games in Games\\PS4 and Games\\PS5 inside it),
and every other fixed or removable drive that holds a Mutant Shop folder is read too. The PC says so
in GET /api/pc/storage; these checks RUN the page's real functions in node (lifted out of
web/index.html with everything they reach, the DOM and the network faked) over the shapes CONTRACT
C6 gives:

  C6   the Your folder row: the main folder, the move's one line for every `why` of the journal with
       its own sentence, Finish moving only while a move waits (and what it posts, and every answer
       read); the Drives row: one line ("C: main · D: 12 titles · E: not used"); the Choose drives
       overlay: letter, label, file system, room, kind, titles, a Use switch or Make a folder here,
       network and disc drives left out with one line; a console's 200 {} is "only the PC app";
       a PC before 4.0.0 (404) leaves today's view - 3.99.5's label and its sentence, which names
       no Games folder; the folder row's fallback is the server's own main_root, never a guessed
       C:\\Mutant Games; the source bar is the main folder and "and N more drives", and while the
       main move waits the old folder the games are read from; the eight rewritten sentences name
       Games\\PS4 and Games\\PS5; files left behind say why (a name clash, or a file that could
       not be moved); the 10 s Settings poll reads the storage again on Your games; the open
       overlay is redrawn only when a reply changed it and keeps the D-pad's place; the empty
       library's Open folder opens Games; every new control is .pconly (R13)
  R10  on a television no PC path: Your folder, the move line, the overlay's foot, the source bar
  A3.6 a game held twice (backup + base package) gets Install PKG beside Mount backup
  A3.7 a PS5 update with installable:false says lib_lih_not_installable on its button
  A3.8 a split PS5 set says lib_split_pkg
  A3.11 the misplaced-files line never puts a PC path on a television (R10)
  A9   a console's USB row with installable:false (a PS5 package on a PS4's stick) never offers
       Install - it says snd_err_ps5_on_ps4

    python tools/test_settings_drives.py [--page <index.html>]
    python tools/test_settings_drives.py --audit [--page <index.html>]   # the headless no-scroll audit

--audit is the Settings rule (no section scrolls on a PC or a console screen): headless Chrome opens
the page at 1280x720, 1366x768, 1440x900 and 1920x1080 with a PS5 and a PS4 user agent, in en de el
th ru hu uk ar ja, puts Your games in its worst state (a move that waits, with the longest why, six
drives, the caption band on the longest hint) and measures #setMain. In the same screens it measures
Settings > Mutant Hub (4.0.4, CONTRACT A7: its seven widget rows, the caption band on one of them, and
again as a console's own page draws it) and the list of the ten sections itself - with what real
summaries say (four consoles with long names, the helpers known, two other PCs, a connection check
that warned, the Hub opening at start), and then, the same way, in all 25 languages.
It needs Chrome, so it is not part of the default run.
"""
# PERTURBED (--audit, 4.0.4): the Mutant Hub list one widget a row and its rows taller -> "... Mutant Hub scrolls by ..."
# PERTURBED (--audit, 4.0.4): each entry of the list of sections taller -> "... the list of sections scrolls or is not ten ..."
# PERTURBED (--audit, 4.0.4 fix): a summary in the list wrapping again on a wide screen (the one-line rule out) -> "... the
#   list of sections scrolls ..." with real summaries (four long-named consoles, the helpers, two PCs, a check that warned) in
#   el, ro, ru, uk and pl at 1280x720 - and the same in "the list of sections scrolls with real summaries" of every language
# PERTURBED (--audit, 4.0.4 fix): the real summaries not put in (REAL a no-op) -> "... was not measured with its real summaries"
# PERTURBED: setStorageOf without the {} branch (a console's reply read as an older PC) -> C6: a 4.0.0 PC's storage is read, a console's {} is "only the PC app", an older PC or no answer leaves today's view; C6: a console's {} paints "Only the PC app can do this." and Choose drives cannot be pressed
# PERTURBED: setDrivesSum without its pc_only line -> C6: a console's {} paints "Only the PC app can do this." and Choose drives cannot be pressed
# PERTURBED: setDrivesOpen without its pc_only toast (silent) -> C6: a console's {} paints "Only the PC app can do this." and Choose drives cannot be pressed
# PERTURBED: setPaintStorage shows the Drives row with no storage -> C6: a PC before 4.0.0 keeps today's view
# PERTURBED: libPathText falls back to the old literal C:\Mutant Games -> C6: Your folder shows the main folder, and the server's own main_root when it has nothing else
# PERTURBED: libPathText ignores health's library_roots -> C6: Your folder shows the main folder, and the server's own main_root when it has nothing else
# PERTURBED: SET_MOVE_WHY without reparse -> C6: the move's line for every journal why, with its own sentence
# PERTURBED: setMoveOf reads every deferral as "files in use" (games_inside dropped) -> C6: the move's line for every journal why, with its own sentence
# PERTURBED: setMoveOf offers Finish moving for a skipped folder -> C6: Finish moving only while a move waits
# PERTURBED: setPaintStorage shows Finish moving whatever the line -> C6: Finish moving only while a move waits
# PERTURBED: setMoveLine prefers the lowest rank -> C6: the most pressing drive's line wins, the main drive first on a tie
# PERTURBED: setFinishMove takes a console's {} as done -> C6: Finish moving posts /api/pc/organize and reads every answer
# PERTURBED: setDrivesSum keeps the PC's order (main drive not first) -> C6: the Drives line
# PERTURBED: setDrivesSum counts a switched-off drive's titles -> C6: the Drives line
# PERTURBED: setDriveRows offers Use on a drive with no folder -> C6: the Choose drives overlay
# PERTURBED: setDrivesFoot counts a SUBST letter as left out -> C6: the Choose drives overlay's foot
# PERTURBED: setDrivesFoot ignores /api/devices -> C6: the Choose drives overlay's foot
# PERTURBED: setDrivesFoot says nothing of a folder the user added that a cloud service keeps -> C6: the Choose drives overlay's foot
# PERTURBED: setDriveAct sends the switch's old state -> C6: Use and Make a folder here post what they say and read every answer
# PERTURBED: setDriveAct leaves the switch on after a console's {} -> C6: Use and Make a folder here post what they say and read every answer
# PERTURBED: setDriveAct says Saved for saved:false -> C6: Use and Make a folder here post what they say and read every answer
# PERTURBED: setDriveAct says Created for a folder that was already there -> C6: Use and Make a folder here post what they say and read every answer
# PERTURBED: gp_lib_empty_any back to "the games folder" -> C6: the eight rewritten sentences are G3's English and name Games\PS4 / Games\PS5
# PERTURBED: srcPlace counts the main drive's other folders as more drives -> C6: the source bar is the main folder and "and N more drives"
# PERTURBED: srcPlace ignores library_roots (always the old list) -> C6: the source bar is the main folder and "and N more drives"
# PERTURBED: updateSrcBar does not ask srcPlace (the old join) -> C6: the source bar is the main folder and "and N more drives"
# PERTURBED: setLoadSec never asks /api/pc/storage for Your games -> C6: a 4.0.0 PC's storage is read, a console's {} is "only the PC app", an older PC or no answer leaves today's view
# PERTURBED: onTv always false -> A3.11/R10: the misplaced line never puts a PC path on a television; C6: the source bar is the main folder and "and N more drives"
# PERTURBED: the empty library's Open folder posts no folder -> C6: the empty library's Open folder opens Games, Settings' opens the main folder, only at the PC
# PERTURBED: demoOpenShow ignores PROFILE.ps5 -> C6: the empty library's Open folder opens Games, Settings' opens the main folder, only at the PC
# PERTURBED: pkgBaseOf keeps the backup as the copy's base -> A3.6: a game held twice gets Install PKG (its package) beside Mount backup
# PERTURBED: the base section of a game held twice says Backup again -> A3.6: a game held twice gets Install PKG (its package) beside Mount backup
# PERTURBED: installBlockKey ignores split_ps5 -> A3.7/A3.8/A9: what cannot be installed says why, on its button
# PERTURBED: installBlockKey ignores the row's own installable:false -> A3.7/A3.8/A9: what cannot be installed says why, on its button
# PERTURBED: openDrawer's update row without the block -> A3.7/A3.8/A9: the panel and the quick menu ask installBlockKey (call sites)
# PERTURBED: #finishMove without pconly -> R13: every new control is .pconly
# PERTURBED: the en dictionary loses set_why_in_use -> i18n: every key this work adds or rewrites is in English; C6: the move's line for every journal why, with its own sentence
# PERTURBED: a row per drive in the section -> Settings rule: the section has one Drives row; every drive is in the overlay, never a row of its own
# PERTURBED: setStorageOf renamed (gone from the page) -> the page's Settings, library and panel functions can be lifted
# PERTURBED: setDrivesSum throws -> the page's functions run in node
# PERTURBED: setMoveOf's skipped line with the raw path (no pcPlace) -> R10: on a television the move line and the overlay's foot name folders, never a PC path
# PERTURBED: setMoveOf's done line with the raw root (no pcPlace) -> R10: on a television the move line and the overlay's foot name folders, never a PC path
# PERTURBED: setLeftOf names the raw folder (no pcPlace) -> R10: on a television the move line and the overlay's foot name folders, never a PC path
# PERTURBED: setDrivesFoot's network line with the raw path (no pcPlace) -> R10: on a television the move line and the overlay's foot name folders, never a PC path
# PERTURBED: setDrivesSum without its not-ready branch -> C6: a drive that is not ready and a cloud drive are named so, in the line and on their cards, and offer nothing to press
# PERTURBED: setDrivesSum reads a cloud drive as titles (not "not used") -> C6: a drive that is not ready and a cloud drive are named so, in the line and on their cards, and offer nothing to press
# PERTURBED: setDriveRows without the not-ready note -> C6: a drive that is not ready and a cloud drive are named so, in the line and on their cards, and offer nothing to press
# PERTURBED: setDriveRows without the cloud note -> C6: a drive that is not ready and a cloud drive are named so, in the line and on their cards, and offer nothing to press
# PERTURBED: cmRender's Install PKG row turned off (if(pk) -> if(false)) -> A3.7/A3.8/A9: the panel and the quick menu ask installBlockKey (call sites)
# PERTURBED: cmRender's Install PKG row installs the game, not the package's copy -> A3.7/A3.8/A9: the panel and the quick menu ask installBlockKey (call sites)
# PERTURBED: setMoveLine gives files left behind the warn colour too (rank>=2) -> C6: the move's line for every journal why, with its own sentence
# PERTURBED: setMoveLine without the warn colour for files that could not be moved (rank>=4) -> C6: files left behind say why
# PERTURBED: setMoveOf ranks a skipped folder below files left behind (rank 1) -> C6: the most pressing drive's line wins
# PERTURBED: setMoveOf ranks files left behind below moved (rank 2 -> 0) -> C6: the most pressing drive's line wins
# PERTURBED: libMainRoot without its source!=="legacy" guard (an old folder listed first wins) -> C6: the library's place is a folder that is there
# PERTURBED: setLeftOf names each file's parent, not the step's old folder -> C6: the move's line for every journal why, with its own sentence; C6: files left behind say why
# PERTURBED: libPathText takes the joined library_paths before the main folder -> C6: Your folder shows the main folder, and the server's own main_root when it has nothing else
# PERTURBED: libPathText puts the main folder's whole path on a TV -> R10/C6: Your folder on a television is the folder's own name, never a PC path
# PERTURBED: libPathText puts an older PC's folders as whole paths on a TV -> R10/C6: Your folder on a television is the folder's own name, never a PC path; C6: a PC before 4.0.0 keeps today's view
# PERTURBED: libPathText puts the server's main_root whole on a TV -> R10/C6: Your folder on a television is the folder's own name, never a PC path
# PERTURBED: setPaintDrives redraws on every reply -> C6: the open overlay keeps the D-pad's place
# PERTURBED: setPaintDrives does not give the focus back after a redraw -> C6: the open overlay keeps the D-pad's place
# PERTURBED: setDrvFocusKey never finds the focused control -> C6: the open overlay keeps the D-pad's place
# PERTURBED: setDriveAct does not give the focus back after a press -> C6: the open overlay keeps the D-pad's place
# PERTURBED: setDriveAct leaves the overlay's markup marked unchanged (a hand-turned switch stays against the PC's reply) -> C6: the open overlay keeps the D-pad's place
# PERTURBED: setDrvRefocus takes the focus from wherever the person moved it -> C6: the open overlay keeps the D-pad's place
# PERTURBED: setDrvRefocus finds only the same control (a made folder's new Use switch left unfocused) -> C6: the open overlay keeps the D-pad's place
# PERTURBED: setPollTick without its Your games branch -> C6: the 10 s Settings poll reads the PC's storage again while Your games is on screen (and only then)
# PERTURBED: setPollTick reads the storage on Your consoles instead of probing them -> C6: the 10 s Settings poll reads the PC's storage again while Your games is on screen (and only then)
# PERTURBED: libMainRoot takes a main root that is not there (state not ok) -> C6: the library's place is a folder that is there
# PERTURBED: libMainRoot without the old folder to fall back to -> C6: the library's place is a folder that is there
# PERTURBED: srcPlace lists an older PC's folders as whole paths on a TV -> C6: the source bar is the main folder and "and N more drives"
# PERTURBED: setLeftOf ignores the why (a file that could not be moved read as a name clash) -> C6: files left behind say why
# PERTURBED: setMoveOf without the could-not-move sentence -> C6: files left behind say why
# PERTURBED: setLeftOf names only the first old folder -> C6: files left behind say why
# PERTURBED: setMoveOf ranks files that could not be moved below name clashes -> C6: the most pressing drive's line wins
# PERTURBED: the en dictionary loses set_moved_error -> i18n: every key this work adds or rewrites is in English; C6: files left behind say why
# PERTURBED: setPaintStorage never takes a PC for an older one -> C6: a PC before 4.0.0 keeps today's view
# PERTURBED: an older PC is any PC without storage (library_roots ignored) -> C6: a PC before 4.0.0 keeps today's view
# PERTURBED: a console's own page taken for an older PC -> C6: a PC before 4.0.0 keeps today's view
# PERTURBED: the Your folder label never switched -> C6: a PC before 4.0.0 keeps today's view
# PERTURBED: Open folder's hint never switched -> C6: a PC before 4.0.0 keeps today's view
# PERTURBED: the older PC's sentence names Games\PS4 again -> C6: a PC before 4.0.0 keeps today's view
# PERTURBED: --audit on a copy whose Drives row is 300px taller -> --audit: #setMain scrolls (54 of 108 screens, up to 78px); the unchanged copy: OK, the tightest 166px to spare (pc el 1280x720)
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE = os.path.join(ROOT, "web", "index.html")
sys.path.insert(0, HERE)
import i18n_report  # noqa: E402  (the dictionary reader the translation gate itself uses)

_fails = []
_n = [0]


def ok(cond, what, why=""):
    _n[0] += 1
    if not cond:
        _fails.append(what)
        print("  FAIL: %s%s" % (what, (" - " + str(why)[:1200]) if why else ""))
    return bool(cond)


# --------------------------------------------------------------------------------------------- #
# The page's definitions, lifted with everything they reach                                     #
# --------------------------------------------------------------------------------------------- #
def _match_close(src, j):
    d = 0
    for k in range(j, len(src)):
        ch = src[k]
        if ch in "{[":
            d += 1
        elif ch in "}]":
            d -= 1
            if d == 0:
                return k
    return -1


def page_defs(src):
    """{name: (position, text)} for every top-level `function name(` and `var name=` of the page."""
    defs = {}
    for m in re.finditer(r"(?m)^function\s+([A-Za-z_$][\w$]*)\s*\(", src):
        j = src.find("{", m.end())
        k = _match_close(src, j) if j >= 0 else -1
        if k > 0:
            defs.setdefault(m.group(1), (m.start(), src[m.start():k + 1]))
    for m in re.finditer(r"(?m)^var\s+([A-Za-z_$][\w$]*)\s*=\s*", src):
        j = m.end()
        if j < len(src) and src[j] in "{[":
            k = _match_close(src, j)
            if k > 0:
                end = src.find(";", k)
                text = src[m.start():(end + 1 if 0 <= end <= k + 2 else k + 1)]
                defs.setdefault(m.group(1), (m.start(), text if text.endswith(";") else text + ";"))
        else:
            end = src.find(";\n", j)
            if end > 0:
                defs.setdefault(m.group(1), (m.start(), src[m.start():end + 1]))
    return defs


def _code_only(text):
    """The definition without its comments and string contents - the names it really reaches."""
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"(?m)//[^\n]*$", " ", text)
    return re.sub(r'"(?:[^"\\\n]|\\.)*"', '""', text)


def closure(src, entries, stubs, cap=120):
    defs = page_defs(src)
    missing = [e for e in entries if e not in defs]
    if missing:
        return None, "the page has no %s" % ", ".join(missing)
    want, todo = set(entries), list(entries)
    while todo:
        name = todo.pop()
        for tok in set(re.findall(r"[A-Za-z_$][\w$]*", _code_only(defs[name][1]))):
            if tok in defs and tok not in want and tok not in stubs:
                want.add(tok)
                todo.append(tok)
        if len(want) > cap:
            return None, "these functions reach more than %d definitions" % cap
    return "\n".join(defs[n][1] for n in sorted(want, key=lambda n: defs[n][0])), ""


def jsfn(src, name):
    """One top-level function's text, comments kept (for the call-site pins)."""
    return page_defs(src).get(name, (0, ""))[1]


def english(src):
    block = i18n_report.dict_block(src)
    return i18n_report._values(block[block.find("en:{"):])


ENTRIES = ["setStorageOf", "setLoadStorage", "setMoveLine", "setDrivesSum", "setDriveRows",
           "setDrivesFoot", "setPaintStorage", "setPaintDrives", "setDriveAct", "setFinishMove",
           "libPathText", "fillLibPath", "srcPlace", "libNotesHtml", "installBlockKey", "pkgBaseOf",
           "blockedBtn", "openPcFolder", "demoOpenShow", "primaryItem", "installsAsBackup", "swOn",
           "swSet", "esc", "onTv", "pcPlace", "gb", "setDrivesOpen", "setPollTick"]
STUBS = {"t", "tsub", "$", "api", "apiAt", "toast", "state", "SET", "PROFILE", "API", "I18N",
         "setReadOnly", "setSaveState", "loadLibrary", "loadDevices", "setPathTxt", "ico",
         "errText", "el", "pmsLang", "renderGrid", "setHintFor", "paintPcOnly", "_focusInto", "pushPanel",
         "ghostShield", "_focusBack", "setShown", "setProbeConsoles", "setLoadNetwork", "document"}

HARNESS = r"""
var EN = __EN__;
var I18N = {en:EN};
function t(k){ return Object.prototype.hasOwnProperty.call(EN,k) ? EN[k] : k; }
function tsub(k,v){ var s=t(k),p; for(p in v){ if(v.hasOwnProperty(p)) s=s.split("{"+p+"}").join(String(v[p]==null?"":v[p])); } return s; }
function ico(n){ return "<i:"+n+">"; }
function errText(r,d){ return (r&&(r.message||r.error))||d; }
function el(){ return {}; }
/* A small DOM: every #id is one fake element. The overlay's controls are real enough for the focus:
   innerHTML makes new ones (querySelectorAll("[data-drv]") reads them out of the markup), and - as a
   browser does - a focused control that is removed or disabled leaves the focus on the page itself. */
var document={activeElement:null};
function FakeEl(id){ this.id=id; this.style={display:""}; this.textContent=""; this._html=""; this._kids=null;
  this.className=""; this._dis=false; this.attrs={}; }
Object.defineProperty(FakeEl.prototype,"innerHTML",{get:function(){ return this._html; },
  set:function(v){ var k=this._kids; this._html=String(v); this._kids=null;
    if(k&&k.indexOf(document.activeElement)>=0) document.activeElement=document.body; }});
Object.defineProperty(FakeEl.prototype,"disabled",{get:function(){ return this._dis; },
  set:function(v){ this._dis=!!v; if(this._dis&&document.activeElement===this) document.activeElement=document.body; }});
FakeEl.prototype.setAttribute=function(k,v){ this.attrs[k]=String(v); };
FakeEl.prototype.getAttribute=function(k){ return Object.prototype.hasOwnProperty.call(this.attrs,k)?this.attrs[k]:null; };
FakeEl.prototype.removeAttribute=function(k){ delete this.attrs[k]; };
FakeEl.prototype.querySelectorAll=function(sel){
  if(sel!=="[data-drv]") return [];
  if(!this._kids){
    var kids=[], re=/<button\b([^>]*)>/g, m;
    while((m=re.exec(this._html))){
      var e=new FakeEl(""), ra=/([\w-]+)(?:="([^"]*)")?/g, am;
      while((am=ra.exec(m[1]))){ if(am[1]==="disabled") e._dis=true; else if(am[2]!==undefined) e.attrs[am[1]]=am[2]; }
      if(e.attrs["data-drv"]) kids.push(e);
    }
    this._kids=kids;
  }
  return this._kids.slice();
};
FakeEl.prototype.contains=function(x){ return !!x&&(x===this||this.querySelectorAll("[data-drv]").indexOf(x)>=0); };
FakeEl.prototype.focus=function(){ if(!this._dis) document.activeElement=this; };
document.body=new FakeEl("body"); document.documentElement=new FakeEl("html"); document.activeElement=document.body;
var DOM={};
function $(s){ var id=String(s).replace(/^#/,""); if(!DOM[id]) DOM[id]=new FakeEl(id); return DOM[id]; }
function resetDom(){ DOM={}; document.activeElement=document.body;
  ["drivesRow","finishMove","demoOpen"].forEach(function(i){ $("#"+i).style.display="none"; }); }
/* The Settings poll's other sections, counted. */
var SHOWN=true, PROBES=0, NETLOADS=0;
function setShown(){ return SHOWN; }
function setProbeConsoles(){ PROBES++; return Promise.resolve(); }
function setLoadNetwork(){ NETLOADS++; }
function setPathTxt(id,v){ $("#"+id).textContent=(v===null||v===undefined||v==="")?"-":String(v); }
var TOASTS=[], SAVES=[], LIBLOADS=0, NET=[], REPLY={}, RO=false;
function toast(m,k){ TOASTS.push([String(m),k||""]); }
function setSaveState(k,txt){ SAVES.push([k,txt]); }
function loadLibrary(){ LIBLOADS++; }
function loadDevices(){ return Promise.resolve(state.devices); }
function setReadOnly(){ return !!RO; }
var PUSHED=[]; function pushPanel(n){ PUSHED.push(n); } function _focusInto(){} function _focusBack(){} function ghostShield(){}
function api(path,opts){
  NET.push({path:path,method:(opts&&opts.method)||"GET",body:(opts&&opts.body)||null});
  var r=REPLY[path]; if(typeof r==="function") r=r(opts);
  if(r==="reject") return Promise.reject(new Error("silent"));
  return Promise.resolve(r===undefined?{}:JSON.parse(JSON.stringify(r)));
}
function apiAt(b,p,o){ return api(p,o); }
var API="", pmsLang="en";
var PROFILE={ps5:false,onConsole:false,phone:false,platform:""};
var state={onConsole:false,health:{},devices:null,libArchives:[],libMisplaced:[],libMainRoot:"",consoles:[]};
var SET={storage:null,storSeq:0,drvOpen:false,drvBusy:{},hintKey:null};
__BODY__
var OUT={};
function view(id){ var e=$("#"+id); return {display:e.style.display,text:e.textContent,html:e.innerHTML,cls:e.className,
                                            disabled:!!e.disabled,hintx:e.getAttribute("data-hintx")}; }
function settle(){ return new Promise(function(r){ setTimeout(r,0); }); }
__SCRIPT__
"""


def run_node(body, en, script):
    js = HARNESS.replace("__EN__", json.dumps(en)).replace("__BODY__", body).replace("__SCRIPT__", script)
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    try:
        f.write(js)
        f.close()
        r = subprocess.run(["node", f.name], capture_output=True, encoding="utf-8", errors="replace",
                           timeout=120)
    finally:
        os.unlink(f.name)
    if r.returncode != 0:
        return None, "node failed: %s" % (r.stderr or "")[:1500]
    try:
        return json.loads(r.stdout), ""
    except ValueError:
        return None, "node printed no answer: %s" % (r.stdout or "")[:400]


def tsub(en, k, **v):
    s = en.get(k, k)
    for p, x in v.items():
        s = s.replace("{" + p + "}", str(x))
    return s


# --------------------------------------------------------------------------------------------- #
# Fixtures - the shapes CONTRACT C6 gives (pcfolders.drives_view, library_roots, the journal)     #
# --------------------------------------------------------------------------------------------- #
def drive(letter, serial, label, typ="fixed", fs="NTFS", main=False, folder=True, titles=0, use=True,
          state="ok", free=500e9, total=2000e9, legacy=False):
    shop = "%s:\\Mutant Shop" % letter
    return {"letter": letter + ":", "root": letter + ":\\", "serial": serial, "label": label, "fs": fs,
            "type": typ, "total": total, "free": free,
            "folder": (shop + "\\Games") if folder and not legacy else "",
            "legacy": legacy, "shop": shop if folder and not legacy else "",
            "payload_folder": "", "legacy_games": ("%s:\\Mutant Games" % letter) if legacy else "",
            "legacy_payloads": "", "state": state, "why": "", "titles": titles, "main": main, "use": use}


DRIVES = [drive("D", "1111AAAA", "Seagate", titles=12),
          drive("C", "0000C0DE", "Windows", main=True, titles=40),
          drive("E", "2222BBBB", "Old disk", titles=3, use=False),
          drive("F", "3333CCCC", "Stick", typ="removable", fs="exFAT", folder=False, titles=None),
          drive("G", "4444DDDD", "Slow", typ="removable", titles=1, state="not-answering"),
          drive("H", "5555EEEE", "Legacy", titles=2, legacy=True)]


def storage(**kw):
    st = {"main_root": "C:\\Mutant Shop", "games_root": "C:\\Mutant Shop\\Games",
          "payload_root": "C:\\Mutant Shop", "library_roots": [], "payload_roots": [],
          "drives": DRIVES, "migration": {"schema": 1, "app": "4.0.0", "at": "", "drives": {}},
          "skipped": [], "network": [],
          "left_out": [{"letter": "Z:", "why": "network"}, {"letter": "R:", "why": "disc"},
                       {"letter": "S:", "why": "subst"}]}
    st.update(kw)
    return st


def jdrive(letter, state, steps, main=True, left=None, why=""):
    return {"letter": letter + ":", "main": main, "state": state, "why": why, "steps": steps,
            "left_behind": left or [], "extras": []}


def step(sid, result, why="", letter="C"):
    if sid == "payloads":
        return {"id": "payloads", "from": "%s:\\Mutant Payloads & HomeBrews" % letter,
                "to": "%s:\\Mutant Shop" % letter, "result": result, "why": why}
    return {"id": "games", "from": "%s:\\Mutant Games" % letter, "to": "%s:\\Mutant Shop\\Games" % letter,
            "result": result, "why": why}


# The rewritten sentences, exactly as CONTRACT G3 gives them.
G3_REWRITTEN = {
    "set_lib_folder_desc": "Put PS4 games in Games\\PS4 and PS5 games in Games\\PS5 inside this folder. "
                           "The library lists them and installs from them.",
    "gp_lib_empty_any": "No games found yet. Copy your .pkg / .ffpfsc files into Games\\PS4 or Games\\PS5 "
                        "inside your folder (Settings > Your games shows where), then press Rescan there.",
    "gp_lib_empty_ps4": "No games found yet. Copy your .pkg files into Games\\PS4 inside your folder "
                        "(Settings > Your games shows where), then press Rescan there.",
    "ui_tip_rescan": "Re-read your games folders now. They are watched automatically, so this is only "
                     "needed if you have just copied files in.",
    "ui_tip_autoscan": "Notice new or removed files in your games folders by itself, without pressing Rescan.",
    "tm_could_not_read_the_games_folder_is": "Could not read a games folder - is its drive still connected?",
    "tm_there_is_no_games_folder_set_yet": "There is no games folder yet - open Settings > Your games",
    "set_library_desc": "Your games folders on this PC, and how the library behaves on this device.",
}
G3_NEW = {
    "set_your_folder": "Your folder",
    "set_your_folder_desc": "Games, payloads and homebrews live here. {d} is the main drive: new games, "
                            "downloads and copies from other PCs go here.",
    "set_drives": "Drives", "set_drives_desc": "Other drives that hold a Mutant Shop folder are read too.",
    "set_drives_choose": "Choose drives...", "set_drive_main": "{d} main", "set_drive_titles": "{d} {n} titles",
    "set_drive_off": "{d} not used", "set_drive_use": "Use", "set_drive_make": "Make a folder here",
    "set_drive_usb": "USB drive", "set_drive_disk": "This PC's disk", "set_drive_not_ready": "Not ready",
    "set_drive_cloud": "Cloud or linked folder - not used",
    "set_drives_left_out": "{n} network or disc drives are not listed.",
    "set_moved_done": "Your games and payloads were moved to {root}.",
    "set_moved_left": "{n} files are still in {old} because the new folder already has files with those names.",
    "set_moved_deferred": "Some files were in use, so the folders were not moved yet. Close anything using "
                          "them and press Finish moving.",
    "set_finish_moving": "Finish moving", "set_moved_skipped": "{old} was not moved: {why}",
    "set_why_exe_inside": "this app runs from inside it", "set_why_cloud": "it is a cloud or linked folder",
    "set_why_other_volume": "its new place would be on another drive",
    "set_why_reparse": "it is a link to another folder",
    "set_why_games_inside": "it already has a folder named Games or Game Mods - rename that folder, then "
                            "press Finish moving",
    "set_why_in_use": "files in it were in use - close what uses them, then press Finish moving",
    "set_drive_not_answering": "Not answering",
    "set_drive_network": "{path} is on a network drive - games there copy more slowly",
    "set_drives_skipped": "{n} linked folders were skipped (cloud or network)",
    "set_pc_only": "Only the PC app can do this.", "src_more_drives": "and {n} more drives",
    "lib_install_pkg": "Install PKG", "lib_lih_not_installable": "This PS5 update cannot be installed by the app yet",
    "lib_split_pkg": "Split package: merge the parts before installing",
}


# --------------------------------------------------------------------------------------------- #
# The node script - every scenario, one answer object                                           #
# --------------------------------------------------------------------------------------------- #
def script(fx):
    return "var FX=" + json.dumps(fx) + ";\n" + r"""
(async function(){
  /* ---- storage replies ---- */
  OUT.of={full:setStorageOf(FX.full)===null?"null":(setStorageOf(FX.full).main_root||"?"),
          empty:JSON.stringify(setStorageOf({})), old:JSON.stringify(setStorageOf({ok:false,error:"not found"})),
          none:JSON.stringify(setStorageOf(null)), odd:JSON.stringify(setStorageOf({error:"x"})),
          arr:JSON.stringify(setStorageOf([]))};
  /* setLoadStorage: a full answer, then a silence keeps it */
  resetDom(); state.health={library_paths:["C:\\Mutant Shop\\Games"]};
  REPLY["/api/pc/storage"]=FX.full; await setLoadStorage(); await settle();
  var a=SET.storage&&SET.storage.main_root;
  REPLY["/api/pc/storage"]="reject"; await setLoadStorage(); await settle();
  OUT.load={first:a||"", kept:(SET.storage&&SET.storage.main_root)||"", lib:view("setLib").text};

  /* ---- a console's {} ---- */
  resetDom(); SET.storage=setStorageOf({}); setPaintStorage();
  OUT.pconly={row:view("drivesRow"),sum:view("setDrivesSum").text,choose:view("chooseDrives").disabled,
              line:view("setMoveLine").text,finish:view("finishMove").display};
  TOASTS=[]; PUSHED=[]; setDrivesOpen(); OUT.pconly.open={toasts:TOASTS.slice(),pushed:PUSHED.slice(),drvOpen:SET.drvOpen};
  /* ---- an older PC (404) ---- */
  resetDom(); state.health={library_paths:["C:\\Mutant Games"]}; SET.storage=null; setPaintStorage();
  function label(){ return {key:$("#libFolderName").getAttribute("data-i18n"),text:view("libFolderName").text,
                            sd:view("sdLibFolder").text,hintx:view("libFolderRow").hintx,
                            open:$("#openFolder").getAttribute("data-hint")}; }
  OUT.old={row:view("drivesRow").display,lib:view("setLib").text,sd:view("sdLibFolder").text,
           hintx:view("libFolderRow").hintx,line:view("setMoveLine").text,label:label()};
  /* ...the same PC, updated while the page is open: 4.0.0's row again (health first, then storage) */
  state.health={library_paths:["C:\\Mutant Shop\\Games"],library_roots:[]}; setPaintStorage();
  OUT.old.then=label();
  SET.storage=FX.full; setPaintStorage(); OUT.old.full=label();
  /* a console's own page is never taken for an older PC */
  resetDom(); state.onConsole=true; state.health={library_paths:[]}; SET.storage=null; setPaintStorage();
  OUT.old.console=label(); state.onConsole=false;
  /* a television, an older PC: its folders by name */
  PROFILE.ps5=true; resetDom(); state.health={library_paths:["C:\\Mutant Games","D:\\PS4"]}; SET.storage=null;
  setPaintStorage(); OUT.old.tv=view("setLib").text; PROFILE.ps5=false;

  /* ---- Your folder ---- */
  OUT.path=[
    libPathText({library_paths:["C:\\Mutant Shop\\Games","D:\\Mutant Shop\\Games"]},FX.full,false),
    libPathText({library_paths:["C:\\Mutant Shop\\Games"],library_roots:FX.roots},null,false),
    libPathText({library_paths:["C:\\Mutant Games"]},null,false),
    libPathText({library_paths:[],main_root:"E:\\Mutant Shop"},null,false),
    libPathText({library_paths:[]},null,false),
    libPathText({library_paths:[]},FX.full,true),
    libPathText({},null,true)];
  resetDom(); state.health={}; SET.storage=FX.full; setPaintStorage();
  OUT.folder={lib:view("setLib").text, sd:view("sdLibFolder").text, hintx:view("libFolderRow").hintx};
  /* ...on a television: the folder's own name, never a PC path (R10) */
  PROFILE.ps5=true;
  OUT.pathTv=[
    libPathText({library_paths:["C:\\Mutant Shop\\Games"]},FX.full,false),
    libPathText({library_paths:["C:\\Mutant Games","D:\\PS4"]},null,false),
    libPathText({library_paths:[],main_root:"E:\\Mutant Shop"},null,false),
    libPathText({library_paths:[]},null,false),
    libPathText({},FX.full,true),
    libPathText({library_paths:["C:\\Mutant Shop\\Games"],library_roots:FX.roots},null,false)];
  resetDom(); state.health={}; SET.storage=FX.full; setPaintStorage(); OUT.folderTv=view("setLib").text;
  PROFILE.ps5=false;
  /* while the main move waits: the old folder the games are read from */
  OUT.pathWait=libPathText({library_paths:["C:\\Mutant Games"],library_roots:FX.rootsWait},null,false);

  /* ---- the move's line ---- */
  OUT.move={};
  Object.keys(FX.journals).forEach(function(k){
    var st=JSON.parse(JSON.stringify(FX.full)); st.migration=FX.journals[k];
    OUT.move[k]=setMoveLine(st);
    resetDom(); SET.storage=st; setPaintStorage();
    OUT.move[k].shown=view("finishMove").display; OUT.move[k].painted=view("setMoveLine").text;
    OUT.move[k].cls=view("setMoveLine").cls;
  });
  /* ...on a television: folder names, never a path (R10) */
  PROFILE.ps5=true; OUT.moveTv={};
  ["exe_inside","games_inside","left","done","left_error","left_two"].forEach(function(k){
    var st=JSON.parse(JSON.stringify(FX.full)); st.migration=FX.journals[k]; OUT.moveTv[k]=setMoveLine(st).text; });
  OUT.footTv=setDrivesFoot(FX.extra,null);
  PROFILE.ps5=false;
  RO=true; resetDom(); var stD=JSON.parse(JSON.stringify(FX.full)); stD.migration=FX.journals.in_use;
  SET.storage=stD; setPaintStorage(); OUT.roFinish=view("finishMove").display; OUT.roRow=view("drivesRow").display; RO=false;

  /* ---- Finish moving ---- */
  OUT.fin={};
  var fb=$("#finishMove");
  function stDeferred(){ var s=JSON.parse(JSON.stringify(FX.full)); s.migration=FX.journals.in_use; return s; }
  function stDone(){ var s=JSON.parse(JSON.stringify(FX.full)); s.migration=FX.journals.done; return s; }
  NET=[]; TOASTS=[]; LIBLOADS=0; SET.drvBusy={}; fb.disabled=false;
  REPLY["/api/pc/organize"]={ok:true}; REPLY["/api/pc/storage"]=stDone();
  var r1=await setFinishMove(fb);
  OUT.fin.done={ret:r1,net:NET.map(function(x){return x.method+" "+x.path;}),toasts:TOASTS,libs:LIBLOADS,
                body:(NET[0]||{}).body};
  NET=[]; TOASTS=[]; REPLY["/api/pc/organize"]={ok:false,error:"busy",message:"A transfer is running - try again when it ends."};
  REPLY["/api/pc/storage"]=stDeferred();
  OUT.fin.busy={ret:await setFinishMove(fb),toasts:TOASTS};
  NET=[]; TOASTS=[]; REPLY["/api/pc/organize"]={};
  OUT.fin.console={ret:await setFinishMove(fb),toasts:TOASTS};
  NET=[]; TOASTS=[]; REPLY["/api/pc/organize"]={ok:true}; REPLY["/api/pc/storage"]=stDeferred();
  OUT.fin.still={ret:await setFinishMove(fb),toasts:TOASTS};

  /* ---- the Drives line ---- */
  OUT.sum=setDrivesSum(FX.full);
  /* a drive that is not ready, and a cloud drive (a folder on each): neither is read */
  OUT.sum2=setDrivesSum(FX.more); OUT.rows2=setDriveRows(FX.more);
  /* ---- the overlay ---- */
  resetDom(); SET.storage=FX.full; state.devices=null; state.onConsole=false; setPaintDrives();
  OUT.overlay={body:view("drvBody").html, foot:view("drvFoot").html, rows:setDriveRows(FX.full)};
  OUT.foot={own:setDrivesFoot(FX.full,null), dev:setDrivesFoot(FX.noLeft,FX.devices),
            none:setDrivesFoot(FX.noLeft,null), extra:setDrivesFoot(FX.extra,null)};
  state.onConsole=true; resetDom(); setPaintDrives(); OUT.overlayOnConsole=view("drvBody").html; state.onConsole=false;

  /* ---- Use and Make a folder here ---- */
  function btn(act,serial,on,letter){ var b=new FakeEl("b"); b.setAttribute("data-drv",act); b.setAttribute("data-serial",serial);
    if(letter) b.setAttribute("data-letter",letter); if(on!=null) b.setAttribute("aria-checked",on?"true":"false"); return b; }
  OUT.act={};
  NET=[]; TOASTS=[]; SAVES=[]; SET.drvBusy={}; REPLY["/api/pc/drives"]={ok:true}; REPLY["/api/pc/storage"]=FX.full;
  var b1=btn("use","1111AAAA",true); var ra=await setDriveAct(b1);
  OUT.act.off={ret:ra,net:NET.slice(0,1),sw:b1.getAttribute("aria-checked"),saves:SAVES,disabled:b1.disabled};
  NET=[]; TOASTS=[]; REPLY["/api/pc/drives"]={};
  var b2=btn("use","2222BBBB",false); var rb=await setDriveAct(b2);
  OUT.act.console={ret:rb,net:NET.slice(0,1),sw:b2.getAttribute("aria-checked"),toasts:TOASTS};
  NET=[]; TOASTS=[]; REPLY["/api/pc/drives"]={ok:false,error:"bad_drive",message:"That drive is not one this PC lists."};
  var b3=btn("use","2222BBBB",false); await setDriveAct(b3);
  OUT.act.refused={sw:b3.getAttribute("aria-checked"),toasts:TOASTS};
  NET=[]; TOASTS=[]; REPLY["/api/pc/drives/folder"]={ok:true,root:"F:\\Mutant Shop\\Games"};
  var b4=btn("make","3333CCCC",null,"F:"); var rc=await setDriveAct(b4);
  OUT.act.make={ret:rc,net:NET.slice(0,1),toasts:TOASTS};
  NET=[]; TOASTS=[]; SAVES=[]; REPLY["/api/pc/drives"]={ok:true,serial:"2222BBBB",use:true,saved:false};
  var b6=btn("use","2222BBBB",false); await setDriveAct(b6);
  OUT.act.unsaved={sw:b6.getAttribute("aria-checked"),saves:SAVES.slice(),toasts:TOASTS.slice()};
  NET=[]; TOASTS=[]; REPLY["/api/pc/drives/folder"]={ok:true,created:[],root:"F:\Mutant Shop\Games"};
  await setDriveAct(btn("make","3333CCCC",null,"F:"));
  OUT.act.makeThere={toasts:TOASTS.slice()};
  NET=[]; TOASTS=[]; REPLY["/api/pc/drives/folder"]="reject";
  var b5=btn("make","3333CCCC",null,"F:"); await setDriveAct(b5);
  OUT.act.makeSilent={toasts:TOASTS};
  SET.drvBusy={"1111AAAA":1}; NET=[]; OUT.act.busy={ret:setDriveAct(btn("use","1111AAAA",true)),net:NET.length}; SET.drvBusy={};

  /* ---- the open overlay keeps the D-pad's place (every reply, the poll, a press) ---- */
  /* The overlay's control, or a stand-in outside it (so a page that lost it fails the check, not the run). */
  function has(act,serial){ var l=$("#drvBody").querySelectorAll("[data-drv]"), i;
    for(i=0;i<l.length;i++) if(l[i].getAttribute("data-drv")===act&&l[i].getAttribute("data-serial")===serial) return l[i];
    return null; }
  function ctl(act,serial){ return has(act,serial)||new FakeEl("missing "+act+" "+serial); }
  function fkey(){ var a=document.activeElement;
    return (a&&a!==document.body)?[a.getAttribute("data-drv"),a.getAttribute("data-serial"),$("#drvBody").contains(a)]:null; }
  function clone(x){ return JSON.parse(JSON.stringify(x)); }
  TOASTS=[]; SAVES=[];
  resetDom(); SET.storage=clone(FX.full); SET.drvOpen=true; SET.drvBusy={}; state.devices=null; state.onConsole=false;
  REPLY["/api/pc/storage"]=FX.full; setPaintDrives();
  OUT.focus={};
  var u=ctl("use","1111AAAA"); u.focus();
  await setLoadStorage(); await settle();
  OUT.focus.same={kept:document.activeElement===u, node:ctl("use","1111AAAA")===u};
  var st2=clone(FX.full); st2.drives[0].titles=13;
  REPLY["/api/pc/storage"]=st2; await setLoadStorage(); await settle();
  var u2=ctl("use","1111AAAA");
  OUT.focus.changed={redrawn:u2!==u, key:fkey(), on:!!u2&&document.activeElement===u2,
                     shows13:$("#drvBody").innerHTML.indexOf("13")>=0};
  SHOWN=true; SET.pollBusy=false; SET.sec="library"; NET=[]; PROBES=0; NETLOADS=0;
  await setPollTick(); await settle();
  OUT.focus.poll={net:NET.map(function(x){ return x.method+" "+x.path; }), on:document.activeElement===u2};
  SET.sec="consoles"; NET=[]; await setPollTick(); await settle();
  OUT.focus.pollOther={net:NET.length, probes:PROBES};
  SHOWN=false; SET.sec="library"; NET=[]; await setPollTick(); OUT.focus.pollHidden=NET.length; SHOWN=true;
  /* a press: the switch is disabled while the PC answers (the focus falls to the page) */
  var st3=clone(st2); st3.drives[0].use=false;
  REPLY["/api/pc/drives"]={ok:true,serial:"1111AAAA",use:false,saved:true}; REPLY["/api/pc/storage"]=st3;
  var pr=setDriveAct(u2); var mid=(document.activeElement===document.body); await pr; await settle();
  var u3=ctl("use","1111AAAA");
  OUT.focus.press={mid:mid, key:fkey(), on:!!u3&&document.activeElement===u3, sw:u3&&u3.getAttribute("aria-checked")};
  /* a press the PC refuses: the same rows come back - the switch is back, and focused */
  var e1=ctl("use","2222BBBB"); e1.focus(); REPLY["/api/pc/drives"]={ok:false,error:"bad",message:"No."};
  await setDriveAct(e1); await settle();
  OUT.focus.refused={key:fkey(), sw:(ctl("use","2222BBBB")||{getAttribute:function(){return "?";}}).getAttribute("aria-checked")};
  /* the PC's reply still says what it said before the press (a cache not yet refreshed): the
     overlay shows the reply, not the hand-turned switch */
  var d1=ctl("use","1111AAAA"); d1.focus();
  REPLY["/api/pc/drives"]={ok:true,serial:"1111AAAA",use:true,saved:true};
  await setDriveAct(d1); await settle();
  OUT.focus.stale={sw:ctl("use","1111AAAA").getAttribute("aria-checked"), key:fkey()};
  /* Make a folder here, made: that drive's card now has a Use switch - the focus goes to it */
  var mk=ctl("make","3333CCCC"); mk.focus();
  var stF=clone(st3); stF.drives[3].folder="F:\\Mutant Shop\\Games"; stF.drives[3].shop="F:\\Mutant Shop"; stF.drives[3].titles=0;
  REPLY["/api/pc/drives/folder"]={ok:true,created:["F:\\Mutant Shop\\Games\\PS4"],root:"F:\\Mutant Shop\\Games"};
  REPLY["/api/pc/storage"]=stF;
  await setDriveAct(mk); await settle();
  OUT.focus.made={key:fkey(), make:!!has("make","3333CCCC")};
  /* the person moved on (Back) while the PC answered: the focus stays where they put it */
  var back=$("#drvBack"); var d2=ctl("use","1111AAAA"); d2.focus();
  REPLY["/api/pc/drives"]={ok:true,serial:"1111AAAA",use:true,saved:true}; REPLY["/api/pc/storage"]=FX.full;
  var pr2=setDriveAct(d2); back.focus(); await pr2; await settle();
  OUT.focus.movedOn=(document.activeElement===back);
  SET.drvOpen=false; resetDom();

  /* ---- the source bar ---- */
  PROFILE.ps5=false;
  OUT.src={roots:srcPlace({local_paths:["C:\\Mutant Shop\\Games","C:\\Games","D:\\Mutant Shop\\Games"],library_roots:FX.roots}),
           old:srcPlace({local_paths:["C:\\Mutant Games","D:\\PS4"]}),
           only:srcPlace({local_paths:["C:\\Mutant Shop\\Games"],library_roots:[FX.roots[0]]})};
  PROFILE.ps5=true; OUT.src.tv=srcPlace({local_paths:[],library_roots:FX.roots});
  OUT.src.tvOld=srcPlace({local_paths:["C:\\Mutant Games","D:\\PS4"]}); PROFILE.ps5=false;
  /* the main move waits (nothing under the new name): the old folder the games are read from */
  OUT.src.wait=srcPlace({local_paths:["C:\\Mutant Games","D:\\Mutant Shop\\Games"],library_roots:FX.rootsWait});
  /* the old folder listed first, the new one there: the new one */
  OUT.src.legacyFirst=srcPlace({local_paths:[],library_roots:FX.rootsLegacyFirst});
  /* neither main folder is read: the folders, as listed */
  OUT.src.none=srcPlace({local_paths:["E:\\Games"],library_roots:FX.rootsNone});

  /* ---- the misplaced line ---- */
  state.libArchives=[]; state.libMisplaced=["Lost.pkg","Stray.ffpkg"]; state.libMainRoot="C:\\Mutant Shop";
  OUT.mis={pc:libNotesHtml(["C:\\Mutant Shop\\Games"])};
  PROFILE.ps5=true; OUT.mis.tv=libNotesHtml(["C:\\Mutant Shop\\Games"]); PROFILE.ps5=false;
  state.libMisplaced=[]; OUT.mis.none=libNotesHtml(["C:\\Mutant Shop\\Games"]);

  /* ---- Open folder ---- */
  NET=[]; TOASTS=[]; REPLY["/api/open-folder"]={ok:true,opened:["C:\\Mutant Shop\\Games"]};
  openPcFolder({folder:"games"}); await settle(); await settle();
  OUT.open={games:NET[0]||null, gToast:TOASTS.slice()};
  NET=[]; TOASTS=[]; openPcFolder(null); await settle(); await settle();
  OUT.open.main=NET[0]||null;
  NET=[]; TOASTS=[]; REPLY["/api/open-folder"]={}; openPcFolder(null); await settle(); await settle();
  OUT.open.console=TOASTS.slice();
  function shown(p){ resetDom(); PROFILE.ps5=!!p.ps5; PROFILE.phone=!!p.phone; PROFILE.onConsole=!!p.served;
    state.onConsole=!!p.onCon; demoOpenShow(p.on!==false); var d=view("demoOpen").display;
    PROFILE.ps5=false; PROFILE.phone=false; PROFILE.onConsole=false; state.onConsole=false; return d; }
  OUT.demo={pc:shown({}),off:shown({on:false}),tv:shown({ps5:true}),phone:shown({phone:true}),served:shown({served:true}),
            onCon:shown({onCon:true})};

  /* ---- the panel: what cannot be installed ---- */
  var lih={install_key:"u2",file:"Game-PPSA01234-update-v01.200.pkg",version:"01.200",wrapper:"lih",installable:false};
  var upd={install_key:"u1",file:"Game-PPSA01234-update-v01.100.pkg",version:"01.100",wrapper:"lih"};
  var split={install_key:"s0",file:"Big_0.pkg",split_ps5:true,installable:false,parts:[{part:0},{part:1},{part:2,sc:true}]};
  var base={install_key:"b1",file:"Game-PPSA01234.pkg",kind:"base"};
  var usb={title_id:"PPSA05555",name:"On a stick",platform:"PS5",installable:false,why:"snd_err_ps5_on_ps4",base:[],updates:[],dlc:[]};
  var odd={title_id:"PPSA0",name:"X",installable:false,why:"not_a_key_at_all",base:[]};
  OUT.blk={lih:installBlockKey(null,lih), split:installBlockKey(null,split), plain:installBlockKey(null,upd),
           base:installBlockKey(null,base), usb:installBlockKey(usb,null), usbItem:installBlockKey(usb,base),
           odd:installBlockKey(odd,null), oddItem:installBlockKey(null,{installable:false,why:"made_up"}),
           none:installBlockKey(null,null),
           upd:installBlockKey({base:[base],updates:[upd,lih]},(primaryItem({base:[base],updates:[upd,lih]},"upd")||{}).item),
           splitBase:installBlockKey({base:[split]},(primaryItem({base:[split]},"none")||{}).item),
           usbPrim:primaryItem(usb,"none"),
           btn:blockedBtn("lib_lih_not_installable")};
  /* ---- A3.6 ---- */
  var bk={install_key:"k0",file:"Game-PPSA01234.ffpfsc",kind:"backup"};
  var twice={title_id:"PPSA01234",name:"Game",lane:"mount",format:"ffpfsc",pkg_base:true,base:[bk,base],updates:[],dlc:[]};
  var pk=pkgBaseOf(twice);
  OUT.pkg={item:pk&&pk.item&&pk.item.install_key, base0:pk&&pk.game.base[0].install_key, n:pk&&pk.game.base.length,
           mountCopy:pk?installsAsBackup(pk.game):null, mountGame:installsAsBackup(twice),
           same:!!(pk&&pk.game.title_id===twice.title_id&&pk.game.name===twice.name), untouched:twice.base.length,
           flag:pk&&pk.game.pkg_base,
           none:pkgBaseOf({title_id:"PPSA1",name:"A",base:[bk,base]}),
           blocked:pkgBaseOf({title_id:"PPSA1",name:"A",pkg_base:true,base:[bk,split]}),
           noKey:pkgBaseOf({title_id:"PPSA1",name:"A",pkg_base:true,base:[bk,{file:"x.pkg"}]})};
  process.stdout.write(JSON.stringify(OUT));
})().catch(function(e){ process.stderr.write(String(e&&e.stack||e)); process.exit(3); });
"""


def fixtures():
    roots = [{"path": "C:\\Mutant Shop\\Games", "kind": "games", "main": True, "source": "main", "state": "ok",
              "drive_serial": "", "letter": "C:"},
             {"path": "C:\\Mutant Games", "kind": "games", "main": True, "source": "legacy", "state": "ok",
              "drive_serial": "", "letter": "C:"},
             {"path": "C:\\Games", "kind": "games", "main": False, "source": "custom", "state": "ok",
              "drive_serial": "", "letter": "C:"},
             {"path": "D:\\Mutant Shop\\Games", "kind": "games", "main": False, "source": "drive", "state": "ok",
              "drive_serial": "1111AAAA", "letter": "D:"},
             {"path": "D:\\PS4", "kind": "games", "main": False, "source": "custom", "state": "ok",
              "drive_serial": "1111AAAA", "letter": "D:"},
             {"path": "E:\\Mutant Shop\\Games", "kind": "games", "main": False, "source": "drive", "state": "off",
              "drive_serial": "2222BBBB", "letter": "E:"},
             {"path": "G:\\Mutant Shop\\Games", "kind": "games", "main": False, "source": "drive", "state": "ok",
              "drive_serial": "4444DDDD", "letter": "G:"}]
    J = {}
    for why in ("exe_inside", "cloud", "other_volume", "reparse"):
        J[why] = {"drives": {"0000C0DE": jdrive("C", "skipped", [step("payloads", "skipped", why),
                                                                  step("games", "skipped", why)], why=why)}}
    J["in_use"] = {"drives": {"0000C0DE": jdrive("C", "deferred", [step("payloads", "deferred", "in_use"),
                                                                    step("games", "deferred", "in_use")],
                                                 why="in_use")}}
    J["games_inside"] = {"drives": {"0000C0DE": jdrive("C", "deferred",
                                                       [step("payloads", "deferred", "games_inside"),
                                                        step("games", "deferred", "games_inside")],
                                                       why="games_inside")}}
    J["skipped_in_use"] = {"drives": {"0000C0DE": jdrive("C", "skipped", [step("games", "skipped", "in_use")])}}
    J["partial"] = {"drives": {"0000C0DE": jdrive("C", "partial", [step("payloads", "moved"),
                                                                    step("games", "deferred", "in_use")])}}
    J["done"] = {"drives": {"0000C0DE": jdrive("C", "done", [step("payloads", "moved"), step("games", "moved")])}}
    J["left"] = {"drives": {"0000C0DE": jdrive("C", "done", [step("payloads", "moved"), step("games", "moved")],
                                               left=[{"path": "C:\\Mutant Games\\PS4\\A\\a.pkg",
                                                      "why": "same_name_in_new_folder"},
                                                     {"path": "C:\\Mutant Games\\PS4\\B",
                                                      "why": "same_name_in_new_folder"}])}}
    J["fresh"] = {"drives": {"0000C0DE": jdrive("C", "fresh", [])}}
    J["off"] = {"drives": {"1111AAAA": jdrive("D", "skipped", [step("games", "skipped", "off", "D")], main=False)}}
    J["empty"] = {"drives": {}}
    # Two drives: a skipped main drive and a deferred D: - the one that waits wins, Finish offered.
    J["two"] = {"drives": {"0000C0DE": jdrive("C", "skipped", [step("payloads", "skipped", "cloud")]),
                           "1111AAAA": jdrive("D", "deferred", [step("games", "deferred", "in_use", "D")],
                                              main=False)}}
    # A tie (done on both): the main drive's line.
    J["tie"] = {"drives": {"1111AAAA": jdrive("D", "done", [step("games", "moved", "", "D")], main=False),
                           "0000C0DE": jdrive("C", "done", [step("games", "moved")])}}
    # Left behind for another reason than a name (pcfolders writes why "error": a folder it could not
    # read, a move it could not undo) - its own sentence, never "the new folder already has files with
    # those names".
    J["left_error"] = {"drives": {"0000C0DE": jdrive("C", "done", [step("payloads", "moved"), step("games", "moved")],
                                                     left=[{"path": "C:\\Mutant Games\\PS5\\Locked", "why": "error"}])}}
    # Name clashes in BOTH old folders: every one counted, both folders named.
    J["left_two"] = {"drives": {"0000C0DE": jdrive("C", "done", [step("payloads", "moved"), step("games", "moved")],
                                                   left=[{"path": "C:\\Mutant Games\\PS4\\A\\a.pkg",
                                                          "why": "same_name_in_new_folder"},
                                                         {"path": "C:\\Mutant Payloads & HomeBrews\\Payloads\\x.elf",
                                                          "why": "same_name_in_new_folder"},
                                                         {"path": "C:\\Mutant Games\\PS5\\B",
                                                          "why": "same_name_in_new_folder"}])}}
    # Both kinds on one drive: the file that could not be moved is the line (only it is counted).
    J["left_mixed"] = {"drives": {"0000C0DE": jdrive("C", "done", [step("payloads", "moved"), step("games", "moved")],
                                                     left=[{"path": "C:\\Mutant Games\\PS4\\A\\a.pkg",
                                                            "why": "same_name_in_new_folder"},
                                                           {"path": "C:\\Mutant Payloads & HomeBrews",
                                                            "why": "error"},
                                                           {"path": "C:\\Mutant Games\\PS5\\B",
                                                            "why": "same_name_in_new_folder"}])}}
    # Two drives, the rank skipped > could not move > left behind > moved, whichever drive is main:
    J["skip_left"] = {"drives": {"0000C0DE": jdrive("C", "done", [step("games", "moved")],
                                                    left=[{"path": "C:\\Mutant Games\\PS4\\a.pkg",
                                                           "why": "same_name_in_new_folder"}]),
                                 "1111AAAA": jdrive("D", "skipped", [step("games", "skipped", "exe_inside", "D")],
                                                    main=False)}}
    J["err_left"] = {"drives": {"0000C0DE": jdrive("C", "done", [step("games", "moved")],
                                                   left=[{"path": "C:\\Mutant Games\\PS4\\a.pkg",
                                                          "why": "same_name_in_new_folder"}]),
                                "1111AAAA": jdrive("D", "done", [step("games", "moved", "", "D")], main=False,
                                                   left=[{"path": "D:\\Mutant Games\\PS4", "why": "error"}])}}
    J["left_done"] = {"drives": {"0000C0DE": jdrive("C", "done", [step("games", "moved")]),
                                 "1111AAAA": jdrive("D", "done", [step("games", "moved", "", "D")], main=False,
                                                    left=[{"path": "D:\\Mutant Games\\PS5\\X\\x.pkg",
                                                           "why": "same_name_in_new_folder"}])}}
    full = storage()
    no_left = storage()
    del no_left["left_out"]
    extra = storage(skipped=[{"path": "C:\\Mutant Shop\\Games\\link", "why": "cloud"},
                             {"path": "C:\\Mutant Shop\\Games\\net", "why": "network"}],
                    network=["Z:\\PS4 games"],
                    library_roots=[{"path": "C:\\Mutant Shop\\Games", "source": "main", "state": "ok"},
                                   {"path": "D:\\Extra", "source": "custom", "state": "ok"},
                                   {"path": "C:\\Users\\x\\OneDrive\\PS5 games", "source": "custom", "state": "cloud"}])
    del extra["left_out"]
    devices = {"pc": [{"id": "C:"}, {"id": "D:"}, {"id": "E:"}, {"id": "Z:"}, {"id": "R:"}, {"id": "X:"}],
               "pc_drives": [{"letter": "C:"}, {"letter": "D:"}, {"letter": "E:"}, {"letter": "X:"}]}
    # A drive that is not ready and a cloud drive, each with a folder: neither is read.
    more = storage(drives=[drive("C", "0000C0DE", "Windows", main=True, titles=40),
                           drive("K", "8888AAAA", "Card reader", typ="removable", titles=4, state="not-ready"),
                           drive("L", "9999BBBB", "OneDrive", titles=5, state="cloud")])

    def r(path, main, source, state="ok", serial="", letter="C:"):
        return {"path": path, "kind": "games", "main": main, "source": source, "state": state,
                "drive_serial": serial, "letter": letter}
    # The main move waits: nothing under the new name yet (pcfolders.migrate), the games read from
    # the old folder (source legacy, main, ok).
    roots_wait = [r("C:\\Mutant Shop\\Games", True, "main", "missing"), r("C:\\Mutant Games", True, "legacy"),
                  r("D:\\Mutant Shop\\Games", False, "drive", serial="1111AAAA", letter="D:")]
    roots_legacy_first = [r("C:\\Mutant Games", True, "legacy"), r("C:\\Mutant Shop\\Games", True, "main"),
                          r("D:\\Mutant Shop\\Games", False, "drive", serial="1111AAAA", letter="D:")]
    roots_none = [r("C:\\Mutant Shop\\Games", True, "main", "missing"), r("C:\\Mutant Games", True, "legacy", "missing"),
                  r("E:\\Games", False, "custom", letter="E:")]
    return {"full": full, "noLeft": no_left, "extra": extra, "devices": devices, "roots": roots, "journals": J,
            "more": more, "rootsWait": roots_wait, "rootsLegacyFirst": roots_legacy_first, "rootsNone": roots_none}


# --------------------------------------------------------------------------------------------- #
# The checks                                                                                     #
# --------------------------------------------------------------------------------------------- #
def checks(src, en, o):
    of = o["of"]
    ok(of["full"] == "C:\\Mutant Shop" and of["empty"] == '{"pc_only":true}' and of["old"] == "null"
       and of["none"] == "null" and of["odd"] == "null" and of["arr"] == "null"
       and o["load"]["first"] == "C:\\Mutant Shop" and o["load"]["kept"] == "C:\\Mutant Shop"
       and o["load"]["lib"] == "C:\\Mutant Shop"
       and 'else if(sec==="library") setLoadStorage();' in jsfn(src, "setLoadSec")
       and "setPaintStorage();" in jsfn(src, "setPaintLibrary"),
       'C6: a 4.0.0 PC\'s storage is read, a console\'s {} is "only the PC app", an older PC or no answer '
       "leaves today's view", repr((of, o["load"])))

    pc = o["pconly"]
    ok(pc["row"]["display"] == "" and pc["sum"] == en.get("set_pc_only") and pc["choose"] is True
       and pc["line"] == "" and pc["finish"] == "none"
       and pc["open"] == {"toasts": [[en.get("set_pc_only"), "err"]], "pushed": [], "drvOpen": False},
       'C6: a console\'s {} paints "Only the PC app can do this." and Choose drives cannot be pressed', repr(pc))

    old = o["old"]
    lab = old["label"]
    olds = en.get("set_lib_folder_desc_older_pc", "")
    ok(old["row"] == "none" and old["lib"] == "C:\\Mutant Games" and old["sd"] == olds and olds
       and "Games\\" not in olds and old["hintx"] == olds and old["line"] == ""
       and lab["key"] == "ui_games_folder" and lab["text"] == en.get("ui_games_folder")
       and lab["open"] == "set_lib_folder_desc_older_pc"
       and old["then"]["key"] == "set_your_folder" and old["then"]["text"] == en.get("set_your_folder")
       and old["then"]["sd"] == en.get("set_lib_folder_desc") and old["then"]["open"] == "set_lib_folder_desc"
       and old["full"]["key"] == "set_your_folder" and old["full"]["sd"] == tsub(en, "set_your_folder_desc", d="C:")
       and old["console"]["key"] == "set_your_folder" and old["console"]["sd"] == en.get("set_lib_folder_desc")
       and old["tv"] == "Mutant Games  \u00b7  PS4",
       "C6: a PC before 4.0.0 keeps today's view (no Drives row, its folders listed, 3.99.5's label and its "
       "sentence without Games\\PS4 - back to 4.0.0's row the moment the PC is 4.0.0; a console page never)",
       repr(old))

    p = o["path"]
    ok(p == ["C:\\Mutant Shop", "C:\\Mutant Shop", "C:\\Mutant Games", "E:\\Mutant Shop", "-",
             "\u2014", "\u2014"]
       and "C:\\\\Mutant Games" not in jsfn(src, "libPathText") + jsfn(src, "fillLibPath")
       and o["folder"]["lib"] == "C:\\Mutant Shop"
       and o["folder"]["sd"] == tsub(en, "set_your_folder_desc", d="C:")
       and o["folder"]["hintx"] == o["folder"]["sd"],
       "C6: Your folder shows the main folder, and the server's own main_root when it has nothing else",
       repr((p, o["folder"])))

    ok(o["pathTv"] == ["Mutant Shop", "Mutant Games  ·  PS4", "Mutant Shop", "-", "—", "Mutant Shop"]
       and o["folderTv"] == "Mutant Shop",
       "R10/C6: Your folder on a television is the folder's own name, never a PC path",
       repr((o["pathTv"], o["folderTv"])))

    mv = o["move"]
    good = True
    bad = []
    for why in ("exe_inside", "cloud", "other_volume", "reparse"):
        want = tsub(en, "set_moved_skipped", old="C:\\Mutant Payloads & HomeBrews", why=en.get("set_why_" + why))
        if not (mv[why]["text"] == want and mv[why]["painted"] == want and not mv[why]["finish"]
                and "warn" in mv[why]["cls"]):
            good = False
            bad.append(why)
    want_gi = tsub(en, "set_moved_skipped", old="C:\\Mutant Payloads & HomeBrews",
                   why=en.get("set_why_games_inside"))
    if not (mv["games_inside"]["text"] == want_gi and mv["games_inside"]["finish"]):
        good = False
        bad.append("games_inside")
    want_iu = tsub(en, "set_moved_skipped", old="C:\\Mutant Games", why=en.get("set_why_in_use"))
    if not (mv["skipped_in_use"]["text"] == want_iu):
        good = False
        bad.append("skipped in_use")
    if not (mv["in_use"]["text"] == en.get("set_moved_deferred") and mv["in_use"]["finish"]):
        good = False
        bad.append("in_use")
    if not (mv["partial"]["text"] == en.get("set_moved_deferred") and mv["partial"]["finish"]):
        good = False
        bad.append("partial")
    if mv["done"]["text"] != tsub(en, "set_moved_done", root="C:\\Mutant Shop") or "warn" in mv["done"]["cls"]:
        good = False
        bad.append("done")
    if mv["left"]["text"] != tsub(en, "set_moved_left", n=2, old="C:\\Mutant Games") or "warn" in mv["left"]["cls"]:
        good = False
        bad.append("left")
    for k in ("fresh", "off", "empty"):
        if mv[k]["text"] != "" or mv[k]["finish"]:
            good = False
            bad.append(k)
    ok(good, "C6: the move's line for every journal why, with its own sentence", repr((bad, mv)))

    lb = {"left_error": (tsub(en, "set_moved_error", n=1, old="C:\\Mutant Games"), True),
          "left_two": (tsub(en, "set_moved_left", n=3, old="C:\\Mutant Games, C:\\Mutant Payloads & HomeBrews"), False),
          "left_mixed": (tsub(en, "set_moved_error", n=1, old="C:\\Mutant Payloads & HomeBrews"), True)}
    bad = [k for k, (want, warn) in lb.items()
           if mv[k]["text"] != want or mv[k]["painted"] != want or (("warn" in mv[k]["cls"]) != warn)
           or mv[k]["finish"]]
    ok(not bad and "{n}" in en.get("set_moved_error", "") and "{old}" in en.get("set_moved_error", "")
       and "names" not in en.get("set_moved_error", "names"),
       "C6: files left behind say why - a name the new folder already has, or a file that could not be moved "
       "(its own sentence, counted apart, a warning); every old folder they are in is named",
       repr((bad, dict((k, mv[k]) for k in lb))))

    mt, ftv = o["moveTv"], o["footTv"]
    want_tv = {"exe_inside": tsub(en, "set_moved_skipped", old="Mutant Payloads & HomeBrews",
                                  why=en.get("set_why_exe_inside")),
               "games_inside": tsub(en, "set_moved_skipped", old="Mutant Payloads & HomeBrews",
                                    why=en.get("set_why_games_inside")),
               "left": tsub(en, "set_moved_left", n=2, old="Mutant Games"),
               "done": tsub(en, "set_moved_done", root="Mutant Shop"),
               "left_error": tsub(en, "set_moved_error", n=1, old="Mutant Games"),
               "left_two": tsub(en, "set_moved_left", n=3, old="Mutant Games, Mutant Payloads & HomeBrews")}
    ok(mt == want_tv and not any(":\\" in v for v in mt.values())
       and ftv == [tsub(en, "set_drives_skipped", n=2), tsub(en, "set_drive_network", path="PS4 games"),
                   "PS5 games: " + en["set_drive_cloud"]]
       and not any(":\\" in v for v in ftv),
       "R10: on a television the move line and the overlay's foot name folders, never a PC path", repr((mt, ftv)))

    ok(all(mv[k]["shown"] == "" for k in ("in_use", "games_inside", "partial", "two"))
       and all(mv[k]["shown"] == "none" for k in ("exe_inside", "cloud", "other_volume", "reparse", "done",
                                                    "left", "fresh", "off", "empty", "skipped_in_use",
                                                    "left_error", "left_two", "left_mixed", "skip_left",
                                                    "err_left", "left_done"))
       and o["roFinish"] == "none" and o["roRow"] == "none",
       "C6: Finish moving only while a move waits (deferred or partial), never on a read-only page",
       repr(dict((k, v["shown"]) for k, v in mv.items())))

    ok(mv["two"]["text"] == en.get("set_moved_deferred") and mv["two"]["finish"]
       and mv["tie"]["text"] == tsub(en, "set_moved_done", root="C:\\Mutant Shop")
       and mv["skip_left"]["text"] == tsub(en, "set_moved_skipped", old="D:\\Mutant Games",
                                           why=en.get("set_why_exe_inside"))
       and mv["err_left"]["text"] == tsub(en, "set_moved_error", n=1, old="D:\\Mutant Games")
       and mv["left_done"]["text"] == tsub(en, "set_moved_left", n=1, old="D:\\Mutant Games"),
       "C6: the most pressing drive's line wins, the main drive first on a tie (a move that waits > a folder "
       "skipped > files that could not be moved > files left behind > moved, across drives)",
       repr(dict((k, mv[k]) for k in ("two", "tie", "skip_left", "err_left", "left_done"))))

    fin = o["fin"]
    ok(fin["done"]["ret"] is True and fin["done"]["net"][:2] == ["POST /api/pc/organize", "GET /api/pc/storage"]
       and [x[0] for x in fin["done"]["toasts"]] == [tsub(en, "set_moved_done", root="C:\\Mutant Shop")]
       and fin["done"]["libs"] == 1
       and fin["busy"]["ret"] is False
       and [x[0] for x in fin["busy"]["toasts"]] == ["A transfer is running - try again when it ends."]
       and fin["console"]["ret"] is False and [x[0] for x in fin["console"]["toasts"]] == [en.get("set_pc_only")]
       and fin["still"]["ret"] is True and fin["still"]["toasts"] == [[en.get("set_moved_deferred"), "err"]],
       "C6: Finish moving posts /api/pc/organize and reads every answer", repr(fin))

    want_sum = "  \u00b7  ".join([tsub(en, "set_drive_main", d="C:"), tsub(en, "set_drive_titles", d="D:", n=12),
                                   tsub(en, "set_drive_off", d="E:"),
                                   "G: " + en.get("set_drive_not_answering"),
                                   tsub(en, "set_drive_titles", d="H:", n=2)])
    ok(o["sum"] == want_sum, "C6: the Drives line", repr((o["sum"], want_sum)))

    r2 = dict((x["letter"], x) for x in o["rows2"])
    want_sum2 = "  ·  ".join([tsub(en, "set_drive_main", d="C:"), "K: " + en.get("set_drive_not_ready"),
                                    tsub(en, "set_drive_off", d="L:")])
    ok(o["sum2"] == want_sum2 and set(r2) == {"C:", "K:", "L:"}
       and r2["K:"]["note"] == en.get("set_drive_not_ready") and r2["K:"]["act"] == ""
       and r2["L:"]["note"] == en.get("set_drive_cloud") and r2["L:"]["act"] == ""
       and r2["K:"]["kind"] == en.get("set_drive_usb") and r2["L:"]["kind"] == en.get("set_drive_disk"),
       "C6: a drive that is not ready and a cloud drive are named so, in the line and on their cards, and "
       "offer nothing to press", repr((o["sum2"], want_sum2, o["rows2"])))

    ov = o["overlay"]
    body = ov["body"]
    rows = dict((r["letter"], r) for r in ov["rows"])
    order = [r["letter"] for r in ov["rows"]]
    ok(order[0] == "C:" and set(order) == {"C:", "D:", "E:", "F:", "G:", "H:"}
       and rows["C:"]["act"] == "main" and rows["D:"]["act"] == "use" and rows["D:"]["use"] is True
       and rows["E:"]["act"] == "use" and rows["E:"]["use"] is False and rows["F:"]["act"] == "make"
       and rows["G:"]["act"] == "" and rows["G:"]["note"] == en.get("set_drive_not_answering")
       and rows["H:"]["act"] == "use"
       and rows["F:"]["kind"] == en.get("set_drive_usb") and rows["D:"]["kind"] == en.get("set_drive_disk")
       and "EXFAT" in rows["F:"]["facts"] and "NTFS" in rows["D:"]["facts"]
       and tsub(en, "gp_drives_capacity", free="500 GB", total="2000 GB") in rows["D:"]["facts"]
       and tsub(en, "gp_drives_game_many", n=12) in rows["D:"]["facts"]
       and en.get("gp_drives_game_many", "?").split("{n}")[-1] not in rows["F:"]["facts"]
       and all(x in body for x in ("Seagate", "Old disk", "Stick", "Windows", en.get("set_drive_make"),
                                   'data-serial="1111AAAA"', 'role="switch"', 'aria-checked="false"'))
       and body.count('data-drv="use"') == 3 and body.count('data-drv="make"') == 1
       and tsub(en, "set_drive_main", d="C:") in body,
       "C6: the Choose drives overlay (letter, label, fs, room, kind, titles; Use where a folder is, Make a "
       "folder here where none is; the main drive's switch fixed on)", repr((order, ov["rows"])))

    ft = o["foot"]
    ok(ft["own"] == [tsub(en, "set_drives_left_out", n=2)] and ft["dev"] == [tsub(en, "set_drives_left_out", n=2)]
       and ft["none"] == []
       and ft["extra"] == [tsub(en, "set_drives_skipped", n=2), tsub(en, "set_drive_network", path="Z:\\PS4 games"),
                           "C:\\Users\\x\\OneDrive\\PS5 games: " + en["set_drive_cloud"]]
       and tsub(en, "set_drives_left_out", n=2) in ov["foot"],
       "C6: the Choose drives overlay's foot (network and disc drives left out, in one line)", repr(ft))

    a = o["act"]
    off_body = json.loads(a["off"]["net"][0]["body"]) if a["off"]["net"] else {}
    make_body = json.loads(a["make"]["net"][0]["body"]) if a["make"]["net"] else {}
    ok(a["off"]["ret"] is True and a["off"]["net"][0]["path"] == "/api/pc/drives"
       and a["off"]["net"][0]["method"] == "POST" and off_body == {"serial": "1111AAAA", "use": False}
       and a["off"]["sw"] == "false" and a["off"]["saves"] == [["ok", en.get("set_saved")]]
       and a["off"]["disabled"] is False
       and a["console"]["ret"] is False and a["console"]["sw"] == "false"
       and [x[0] for x in a["console"]["toasts"]] == [en.get("set_pc_only")]
       and a["refused"]["sw"] == "false"
       and [x[0] for x in a["refused"]["toasts"]] == ["That drive is not one this PC lists."]
       and a["make"]["ret"] is True and a["make"]["net"][0]["path"] == "/api/pc/drives/folder"
       and make_body == {"serial": "3333CCCC"}
       and [x[0] for x in a["make"]["toasts"]] == [tsub(en, "set_folders_created", n=1, root="F:\\Mutant Shop\\Games")]
       and [x[0] for x in a["makeSilent"]["toasts"]] == [en.get("tm_could_not_create_the_folders_the_pc")]
       and a["unsaved"]["sw"] == "true" and a["unsaved"]["saves"] == [["err", en.get("set_not_saved")]]
       and a["unsaved"]["toasts"] == []
       and [x[0] for x in a["makeThere"]["toasts"]] == [en.get("tm_games_ps4_ps5_folders_already_exist")]
       and a["busy"]["ret"] is None and a["busy"]["net"] == 0,
       "C6: Use and Make a folder here post what they say and read every answer", repr(a))

    fo = o["focus"]
    ok(fo["same"] == {"kept": True, "node": True}
       and fo["changed"]["redrawn"] and fo["changed"]["on"] and fo["changed"]["shows13"]
       and fo["changed"]["key"] == ["use", "1111AAAA", True]
       and fo["press"]["mid"] is True and fo["press"]["on"] and fo["press"]["key"] == ["use", "1111AAAA", True]
       and fo["press"]["sw"] == "false"
       and fo["refused"]["key"] == ["use", "2222BBBB", True] and fo["refused"]["sw"] == "false"
       and fo["stale"]["sw"] == "false" and fo["stale"]["key"] == ["use", "1111AAAA", True]
       and fo["made"] == {"key": ["use", "3333CCCC", True], "make": False}
       and fo["movedOn"] is True,
       "C6: the open overlay keeps the D-pad's place - redrawn only when a reply changed it, the same control "
       "focused again after a redraw and after a press, never taken from where the person moved; it shows the "
       "PC's reply, not a switch turned by hand", repr(fo))

    ok(fo["poll"]["net"] == ["GET /api/pc/storage"] and fo["poll"]["on"]
       and fo["pollOther"] == {"net": 0, "probes": 1} and fo["pollHidden"] == 0,
       "C6: the 10 s Settings poll reads the PC's storage again while Your games is on screen (and only then)",
       repr((fo["poll"], fo["pollOther"], fo["pollHidden"])))

    bad_rw = [k for k, v in G3_REWRITTEN.items() if en.get(k) != v]
    bad_new = [k for k, v in G3_NEW.items() if en.get(k) != v]
    games = [k for k in ("set_lib_folder_desc", "gp_lib_empty_any", "gp_lib_empty_ps4")
             if "Games\\PS4" not in en.get(k, "")]
    ok(not bad_rw and not bad_new and not games and "Games\\PS5" in en.get("gp_lib_empty_any", "")
       and "Games\\PS5" in en.get("set_lib_folder_desc", ""),
       "C6: the eight rewritten sentences are G3's English and name Games\\PS4 / Games\\PS5 (and the new keys "
       "are G3's)", repr((bad_rw, bad_new, games)))

    s = o["src"]
    ok(s["roots"]["text"] == "C:\\Mutant Shop " + tsub(en, "src_more_drives", n=2)
       and "D:\\PS4" in s["roots"]["tip"] and "E:\\" not in s["roots"]["tip"]
       and s["old"] == {"text": "C:\\Mutant Games, D:\\PS4", "tip": ""}
       and s["only"]["text"] == "C:\\Mutant Shop"
       and s["tv"]["text"] == "Mutant Shop " + tsub(en, "src_more_drives", n=2) and s["tv"]["tip"] == ""
       and s["tvOld"] == {"text": "Mutant Games, PS4", "tip": ""}
       and 'var place=srcPlace(s), paths=place.text||' in jsfn(src, "updateSrcBar")
       and "esc(place.tip)" in jsfn(src, "updateSrcBar"),
       'C6: the source bar is the main folder and "and N more drives" (a PC before 4.0.0: its folders; a '
       "television: no path)", repr(s))

    ok(s["wait"] == {"text": "C:\\Mutant Games " + tsub(en, "src_more_drives", n=1),
                     "tip": "C:\\Mutant Games, D:\\Mutant Shop\\Games"}
       and s["legacyFirst"] == {"text": "C:\\Mutant Shop " + tsub(en, "src_more_drives", n=1),
                                "tip": "C:\\Mutant Games, C:\\Mutant Shop\\Games, D:\\Mutant Shop\\Games"}
       and s["none"] == {"text": "E:\\Games", "tip": ""}
       and o["pathWait"] == "C:\\Mutant Games",
       "C6: the library's place is a folder that is there - while the main move waits, the old folder the games "
       "are read from (source bar and Your folder); the new folder wins over an old one listed first",
       repr((s["wait"], s["legacyFirst"], s["none"], o["pathWait"])))

    mi = o["mis"]
    ok(tsub(en, "lib_misplaced_note", n=2, root="C:\\Mutant Shop") in mi["pc"]
       and tsub(en, "lib_misplaced_note_tv", n=2) in mi["tv"] and ":\\" not in mi["tv"]
       and "Mutant Shop" not in mi["tv"] and "Lost.pkg, Stray.ffpkg" in mi["tv"] and mi["none"] == ""
       and "your games folder" in en.get("lib_misplaced_note_tv", ""),
       "A3.11/R10: the misplaced line never puts a PC path on a television", repr(mi))

    op = o["open"]
    ok(op["games"] and op["games"]["path"] == "/api/open-folder" and op["games"]["method"] == "POST"
       and json.loads(op["games"]["body"] or "{}") == {"folder": "games"}
       and [x[0] for x in op["gToast"]] == [tsub(en, "tm_opened", p1="C:\\Mutant Shop\\Games")]
       and op["main"] and op["main"]["method"] == "POST" and not op["main"]["body"]
       and [x[0] for x in op["console"]] == [en.get("set_pc_only")]
       and o["demo"] == {"pc": "", "off": "none", "tv": "none", "phone": "none", "served": "none", "onCon": "none"}
       and 'openPcFolder({folder:"games"})' in src and "demoOpenShow(true);" in jsfn(src, "loadLibrary")
       and "demoOpenShow(false);" in jsfn(src, "showEmpty")
       and '$("#openFolder").onclick=function(){ openPcFolder(null); };' in src,
       "C6: the empty library's Open folder opens Games, Settings' opens the main folder, only at the PC",
       repr((op, o["demo"])))

    pk = o["pkg"]
    od = jsfn(src, "openDrawer")
    cm = jsfn(src, "cmRender")
    ok(pk["item"] == "b1" and pk["base0"] == "b1" and pk["n"] == 1 and pk["mountCopy"] is False
       and pk["mountGame"] is True and pk["same"] and pk["untouched"] == 2 and pk["flag"] is False
       and pk["none"] is None and pk["blocked"] is None and pk["noKey"] is None
       and "_pk=pkgBaseOf(g)" in od and '_ipb.textContent=t("lib_install_pkg");' in od
       and '_ipb.style.display=_pk?"":"none";' in od and "installItem(_pk.game,_pk.item,\"base\",_ipb)" in od
       and "pk=pkgBaseOf(g)" in cm and 'id="installPkg"' in src
       and '(isMount&&!g.pkg_base)?t("gp_sec_backup_shadowmount"):t("gp_sec_base_game")' in od
       and en.get("gp_btn_mount_backup") == "Mount backup",
       "A3.6: a game held twice gets Install PKG (its package) beside Mount backup", repr(pk))

    b = o["blk"]
    ok(b["lih"] == "lib_lih_not_installable" and b["split"] == "lib_split_pkg" and b["plain"] == ""
       and b["base"] == "" and b["usb"] == "snd_err_ps5_on_ps4" and b["usbItem"] == "snd_err_ps5_on_ps4"
       and b["odd"] == "lib_not_installable" and b["oddItem"] == "lib_not_installable" and b["none"] == ""
       and b["upd"] == "lib_lih_not_installable" and b["splitBase"] == "lib_split_pkg" and b["usbPrim"] is None
       and "disabled" in b["btn"] and en.get("lib_lih_not_installable") in b["btn"]
       and "data-inst" not in b["btn"],
       "A3.7/A3.8/A9: what cannot be installed says why, on its button", repr(b))

    pins = [("openDrawer", "var _blk=installBlockKey(g,(primaryItem(g,st)||{}).item);"),
            ("openDrawer", "if(_blk) return;"),
            ("openDrawer", '_ia.className="btn primary tip"; _ia.disabled=true;'),
            ("openDrawer", "_ia.textContent=t(_blk);"),
            ("openDrawer", '&&!_blk?"":"none";'),
            ("cmRender", "var blk=installBlockKey(g,p&&p.item)"),
            ("cmRender", 'if(p&&st!=="inst"&&!blk){'),
            ("cmRender", 'if(blk&&st!=="inst") m.appendChild(el("div","cmnote warn",esc(t(blk))));'),
            # A3.6 in the quick menu: the Install PKG row, installing the copy whose base is the package.
            ("cmRender", 'if(pk) cmRow(m,"dl",t("lib_install_pkg"),function(){'),
            ("cmRender", 'installItem(pk.game,pk.item,"base",null,null,false);')]
    miss = [n for f, n in pins if n not in jsfn(src, f)]
    nrow = jsfn(src, "openDrawer").count("var _bk=installBlockKey(null,it); if(_bk) return blockedBtn(_bk);")
    ok(not miss and nrow == 2,
       "A3.7/A3.8/A9: the panel and the quick menu ask installBlockKey (call sites)", repr((miss, nrow)))

    def tag(i):
        m = re.search(r'<button[^>]*\bid="%s"[^>]*>' % i, src)
        return m.group(0) if m else ""
    new_ctl = ["finishMove", "chooseDrives", "demoOpen"]
    ok(all(" pconly" in tag(i) or '"pconly' in tag(i) for i in new_ctl)
       and o["overlayOnConsole"].count(" disabled") >= 4 and o["overlayOnConsole"].count("pconly") >= 4
       and body.count("pconly") == 4,
       "R13: every new control is .pconly (and disabled while no PC answers)",
       repr([tag(i) for i in new_ctl]))

    used = ["set_your_folder", "set_your_folder_desc", "set_drives", "set_drives_desc", "set_drives_choose",
            "set_drive_main", "set_drive_titles", "set_drive_off", "set_drive_use", "set_drive_make",
            "set_drive_usb", "set_drive_disk", "set_drive_not_ready", "set_drive_cloud", "set_drive_not_answering",
            "set_drives_left_out", "set_drive_network", "set_drives_skipped", "set_moved_done", "set_moved_left",
            "set_moved_deferred", "set_finish_moving", "set_moved_skipped", "set_why_exe_inside", "set_why_cloud",
            "set_why_other_volume", "set_why_reparse", "set_why_games_inside", "set_why_in_use", "set_pc_only",
            "src_more_drives", "lib_misplaced_note_tv", "lib_install_pkg", "lib_not_installable",
            "set_moved_error", "set_lib_folder_desc_older_pc"]
    ok(all(k in en for k in used + list(G3_REWRITTEN)),
       "i18n: every key this work adds or rewrites is in English",
       repr([k for k in used + list(G3_REWRITTEN) if k not in en]))

    sec = src[src.find('<section class="setsec" id="sec-library"'):]
    sec = sec[:sec.find("</section>")]
    ok(sec.count('class="srow') == 5 and 'id="drivesRow"' in sec and 'id="drvp"' not in sec
       and 'id="drvp"' in src and "drvrow" not in sec,
       "Settings rule: the section has one Drives row; every drive is in the overlay, never a row of its own",
       "%d rows" % sec.count('class="srow'))


# --------------------------------------------------------------------------------------------- #
# The headless no-scroll audit (--audit)                                                         #
# --------------------------------------------------------------------------------------------- #
AUDIT_JS = r"""
import { spawn } from "node:child_process";
const [,, PAGE, PROF, OUTF, PORT] = process.argv;
import fs from "node:fs";
const CHROME = __CHROME__;
const proc = spawn(CHROME, ["--headless=new", "--remote-debugging-port=" + PORT, "--user-data-dir=" + PROF,
  "--allow-file-access-from-files", "--no-first-run", "--disable-gpu", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function getWs() {
  for (let i = 0; i < 150; i++) {
    try { const j = await (await fetch("http://127.0.0.1:" + PORT + "/json/list")).json();
          const p = j.find((t) => t.type === "page"); if (p) return p.webSocketDebuggerUrl; } catch (e) {}
    await sleep(200);
  }
  throw new Error("no chrome");
}
const ws = new WebSocket(await getWs());
await new Promise((r) => (ws.onopen = r));
let id = 0; const pend = new Map();
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const UA = { pc: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36",
             ps5: "Mozilla/5.0 (PlayStation 5 13.60) AppleWebKit/605.1.15 (KHTML, like Gecko)",
             ps4: "Mozilla/5.0 (PlayStation 4 13.52) AppleWebKit/605.1.15 (KHTML, like Gecko)" };
const url = "file:///" + PAGE.replace(/\\/g, "/").replace(/ /g, "%20");
const SIZES = [[1280, 720], [1366, 768], [1440, 900], [1920, 1080]];
const LANGS = ["en", "de", "el", "th", "ru", "hu", "uk", "ar", "ja"];
/* (4.0.4 fix) every language, for the list of the ten sections alone (one page a screen, the language changed in it) */
const ALL_LANGS = ["en", "ar", "cs", "de", "el", "es", "fr", "hi", "hu", "id", "it", "ja", "ko", "nl", "pl", "pt", "ro", "ru", "sv",
                   "th", "tr", "uk", "vi", "zh", "zh-Hant"];
const STATE = __STATE__;
const FLEET = __FLEET__;
/* WHAT REAL SUMMARIES SAY (4.0.4 fix): four consoles with long names - two of each platform, so each is named in the list -
   the helpers known, two other PCs, a connection check that warned, the Hub opening at start; on a PC's page, where the
   consoles' line is the longest. With the summaries empty the list fitted, and with these it scrolled 4-18 px at 1280x720
   in Greek, Romanian, Russian, Ukrainian and Polish. */
const REAL = `function REAL(){
  state.health=state.health||{}; state.health.on_console=false; try{ setPaintBanner(); }catch(e){}
  state.consoles=JSON.parse(JSON.stringify(${JSON.stringify(FLEET)})); state.consoleById={};
  state.consoles.forEach(function(c){ state.consoleById[c.id]=c; });
  SET.autostart=true; SET.diag=1; SET.paths={drop_here:"x"};
  state.network={peers:[{name:"CASITA",lan_ip:"10.0.0.77"},{name:"OFFICE-PC",lan_ip:"10.0.0.78"}],this_pc:{name:"DESKTOP"}};
  try{ localStorage.setItem("pms.hub.start","1"); }catch(e){}
  setPaintSummaries();
}
function NAV(){
  var nv=document.getElementById("setNav"), lc=nv.lastElementChild;
  return {ch:nv.clientHeight, sh:nv.scrollHeight, n:nv.querySelectorAll(".snav").length,
          spare:lc?Math.floor(nv.getBoundingClientRect().bottom-parseFloat(getComputedStyle(nv).paddingBottom||"0")-lc.getBoundingClientRect().bottom):-1,
          cons:(document.getElementById("sumConsoles")||{}).textContent||""};
}`;
const out = [];
await send("Page.enable");
await send("Runtime.enable");
for (const ua of ["ps5", "ps4", "pc"]) {
  await send("Emulation.setUserAgentOverride", { userAgent: UA[ua] });
  for (const lang of LANGS) {
    for (const [w, h] of SIZES) {
      await send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: false });
      await send("Page.navigate", { url });
      await sleep(900);
      const expr = `(async function(){
        var ST=${JSON.stringify(STATE)};
        /* A PC answering: every request answered from the worst-case fixture, nothing on the network. */
        API=""; state.onConsole=false; PROFILE.onConsole=false;
        window.api=function(path){ return Promise.resolve(path.indexOf("/api/pc/storage")===0?JSON.parse(JSON.stringify(ST)):{}); };
        window.apiAt=function(b,path){ return window.api(path); };
        state.health={library_paths:["C:\\\\Mutant Shop\\\\Games","D:\\\\Mutant Shop\\\\Games"],version:APP_VERSION};
        state.config={library:{},maintenance:{auto_rescan:true}};
        /* ALWAYS SET: the choice is remembered (localStorage), so a page opened after a German run
           boots in German. */
        await new Promise(function(r){ setLang("${lang}"); var n=0;
          (function wait(){ if(pmsLang==="${lang}"||n++>60) return r(); setTimeout(wait,100); })(); });
        SET.storage=ST; openSettings(); setShowSec("library",true); SET.storage=ST; setPaintLibrary();
        var row=document.getElementById("libFolderRow"); row.focus(); setHintFor(row);
        await new Promise(function(r){ setTimeout(r,250); });
        var m=document.getElementById("setMain"), sec=document.getElementById("sec-library");
        var b=document.getElementById("setHint");
        /* Room left under the section inside the pane, after its own bottom padding. */
        var spare=Math.floor(m.getBoundingClientRect().bottom-parseFloat(getComputedStyle(m).paddingBottom||"0")
                             -sec.getBoundingClientRect().bottom);
        var out={vw:innerWidth,vh:innerHeight,narrow:document.getElementById("settings").classList.contains("narrow"),
          lang:pmsLang, ch:m.clientHeight, sh:m.scrollHeight, secH:sec.offsetHeight, band:b?b.offsetHeight:0, spare:spare,
          line:document.getElementById("setMoveLine").textContent.length,
          sum:document.getElementById("setDrivesSum").textContent.length,
          drives:getComputedStyle(document.getElementById("drivesRow")).display,
          finish:getComputedStyle(document.getElementById("finishMove")).display};
        /* SETTINGS > MUTANT HUB (4.0.4, CONTRACT A7) - the tenth section - in the same screen: its seven widget rows, the
           caption band on one of them; then as a console's own page draws it (read-only everywhere else, this section works
           there - tools/test_hub.py holds that its banner stays off it). And the list of the ten sections itself, which must
           not scroll either. */
        function hubFit(){
          var hs=document.getElementById("sec-hub");
          return {ch:m.clientHeight, sh:m.scrollHeight, rows:hs.querySelectorAll(".hubwr").length,
                  spare:Math.floor(m.getBoundingClientRect().bottom-parseFloat(getComputedStyle(m).paddingBottom||"0")-hs.getBoundingClientRect().bottom)};
        }
        setShowSec("hub",true); setPaintHub();
        /* the caption band on the section's longest hint in this language */
        var hb=null, hl=-1;
        [].forEach.call(document.querySelectorAll("#sec-hub [data-hint]"),function(e){
          var q=e.querySelector("button")||e, l=String(t(e.getAttribute("data-hint"))||"").length;
          if(l>hl){ hl=l; hb=q; }
        });
        if(hb){ hb.focus(); setHintFor(hb); }
        await new Promise(function(r){ setTimeout(r,150); });
        out.hub=hubFit();
        state.health.on_console=true; setPaintBanner();
        await new Promise(function(r){ setTimeout(r,100); });
        out.hubRo=hubFit();
        /* (room under its last entry - scrollHeight never reads less than the box, so it alone says nothing of how close) -
           with what real summaries say (REAL) */
        ${REAL}
        REAL(); await new Promise(function(r){ setTimeout(r,80); });
        out.nav=NAV();
        try{ localStorage.removeItem("pms.hub.start"); }catch(e){}
        return JSON.stringify(out);
      })()`;
      const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
      const v = r.result && r.result.result && r.result.result.value;
      let parsed = null;
      try { parsed = (typeof v === "string") ? JSON.parse(v) : null; } catch (e) { parsed = null; }
      out.push({ ua, lang, w, h, v: parsed, err: parsed ? "" : JSON.stringify(r.result || r).slice(0, 300) });
    }
  }
}
/* THE LIST OF TEN SECTIONS IN EVERY LANGUAGE (4.0.4 fix), with what real summaries say: one page a screen and user agent,
   the language changed in it - the nine above are the section audit's; the list scrolled first in Romanian and Polish. */
const navAll = [];
for (const ua of ["ps5", "ps4", "pc"]) {
  await send("Emulation.setUserAgentOverride", { userAgent: UA[ua] });
  for (const [w, h] of SIZES) {
    await send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: false });
    await send("Page.navigate", { url });
    await sleep(900);
    const expr = `(async function(){
      var LANGS=${JSON.stringify(ALL_LANGS)}, res=[];
      ${REAL}
      API=""; state.onConsole=false; PROFILE.onConsole=false;
      window.api=function(){ return Promise.resolve({}); }; window.apiAt=function(){ return Promise.resolve({}); };
      state.health={version:APP_VERSION}; state.config={library:{},maintenance:{auto_rescan:true}};
      openSettings(); await new Promise(function(r){ setTimeout(r,300); });
      for(var i=0;i<LANGS.length;i++){
        await new Promise(function(r){ setLang(LANGS[i]); var n=0;
          (function wait(){ if(pmsLang===LANGS[i]||n++>60) return r(); setTimeout(wait,100); })(); });
        REAL(); await new Promise(function(r){ setTimeout(r,60); });
        var o=NAV(); o.lang=pmsLang; o.narrow=document.getElementById("settings").classList.contains("narrow"); res.push(o);
      }
      try{ localStorage.removeItem("pms.hub.start"); localStorage.removeItem("pms_lang"); }catch(e){}
      return JSON.stringify(res);
    })()`;
    const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    const v = r.result && r.result.result && r.result.result.value;
    let parsed = null;
    try { parsed = (typeof v === "string") ? JSON.parse(v) : null; } catch (e) { parsed = null; }
    navAll.push({ ua, w, h, v: parsed, err: parsed ? "" : JSON.stringify(r.result || r).slice(0, 300) });
  }
}
fs.writeFileSync(OUTF, JSON.stringify({ rows: out, nav: navAll }));
ws.close();
/* Let Chrome go before the next run asks for a port of its own. */
const gone = new Promise((r) => proc.on("exit", r));
proc.kill();
await Promise.race([gone, sleep(5000)]);
process.exit(0);
"""


# (4.0.4 fix) Four consoles with long names, two of each platform - so the list's consoles line names every one of them.
REAL_FLEET = [{"id": "ps5", "name": "Living room PS5 Pro", "platform": "ps5", "ip": "10.0.0.80", "online": True},
              {"id": "ps5-1", "name": "Bedroom PS5 Slim Digital", "platform": "ps5", "ip": "10.0.0.102", "online": False},
              {"id": "ps4", "name": "Old PS4 Pro in the office", "platform": "ps4", "ip": "10.0.0.91", "online": True},
              {"id": "ps4-1", "name": "Kids' PS4 Slim upstairs", "platform": "ps4", "ip": "10.0.0.92", "online": False}]


def audit(page, dump=None):
    chrome = None
    for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if os.path.isfile(c):
            chrome = c
            break
    if not chrome:
        print("test_settings_drives --audit: no Chrome or Edge on this PC - nothing measured")
        return 2
    worst = storage(migration={"drives": {
        "0000C0DE": jdrive("C", "deferred", [step("payloads", "deferred", "games_inside"),
                                             step("games", "deferred", "games_inside")], why="games_inside")}},
        network=["Z:\\PS4 games"], skipped=[{"path": "x", "why": "cloud"}])
    worst["drives"] = DRIVES + [drive("I", "6666FFFF", "Archive", titles=118),
                                drive("J", "7777AAAA", "Backup disk", titles=7)]
    tmp = tempfile.mkdtemp(prefix="pms-audit-")
    js = os.path.join(tmp, "audit.mjs")
    outf = os.path.join(tmp, "out.json")
    io.open(js, "w", encoding="utf-8").write(
        AUDIT_JS.replace("__CHROME__", json.dumps(chrome)).replace("__STATE__", json.dumps(worst)).replace("__FLEET__", json.dumps(REAL_FLEET)))
    t0 = time.time()
    import socket
    s = socket.socket()
    s.bind(("127.0.0.1", 0))          # a free port of this run's own for Chrome's debugger
    port = s.getsockname()[1]
    s.close()
    r = subprocess.run(["node", js, page, os.path.join(tmp, "prof"), outf, str(port)],
                       capture_output=True, encoding="utf-8", errors="replace", timeout=1800)
    if r.returncode != 0 or not os.path.isfile(outf):
        print("test_settings_drives --audit: the audit did not run - %s" % (r.stderr or r.stdout)[:800])
        return 1
    got = json.load(io.open(outf, encoding="utf-8"))
    rows, navall = (got.get("rows") or [], got.get("nav") or []) if isinstance(got, dict) else (got, [])
    if dump:
        io.open(dump, "w", encoding="utf-8").write(json.dumps(got, indent=1))
    bad, n = [], 0
    for x in rows:
        v = x["v"]
        n += 1
        if not v:
            bad.append("%s %s %dx%d: no answer %s" % (x["ua"], x["lang"], x["w"], x["h"], x["err"]))
            continue
        if v["narrow"] or v["vw"] != x["w"] or v["lang"] != x["lang"] or v["drives"] == "none" or v["finish"] == "none":
            bad.append("%s %s %dx%d: not the state asked for %r" % (x["ua"], x["lang"], x["w"], x["h"], v))
            continue
        if v["sh"] > v["ch"] + 1 or v["spare"] < 0:
            bad.append("%s %s %dx%d: #setMain scrolls by %dpx" % (x["ua"], x["lang"], x["w"], x["h"],
                                                               max(v["sh"] - v["ch"], -v["spare"])))
        # (4.0.4, A7) the Mutant Hub section, on a PC and as a console's own page draws it, and the list of ten sections
        for k, what in (("hub", "Mutant Hub"), ("hubRo", "Mutant Hub on a console's own page")):
            hv = v.get(k) or {}
            if hv.get("rows") != 7:
                bad.append("%s %s %dx%d: %s is not drawn (%r)" % (x["ua"], x["lang"], x["w"], x["h"], what, hv))
            elif hv["sh"] > hv["ch"] + 1 or hv["spare"] < 0:
                bad.append("%s %s %dx%d: %s scrolls by %dpx" % (x["ua"], x["lang"], x["w"], x["h"], what,
                                                                max(hv["sh"] - hv["ch"], -hv["spare"])))
        nv = v.get("nav") or {}
        if nv.get("n") != 10 or nv["sh"] > nv["ch"] + 1 or nv["spare"] < 0:
            bad.append("%s %s %dx%d: the list of sections scrolls or is not ten (%r)" % (x["ua"], x["lang"], x["w"], x["h"], nv))
        elif nv.get("cons", "").count("Kids") != 1:
            bad.append("%s %s %dx%d: the list of sections was not measured with its real summaries (%r)" % (x["ua"], x["lang"], x["w"], x["h"], nv))
    # (4.0.4 fix) the list of ten sections in every language, with what real summaries say
    nall, navw = 0, []
    for x in navall:
        if not x.get("v"):
            bad.append("%s %dx%d: the list in every language - no answer %s" % (x["ua"], x["w"], x["h"], x.get("err")))
            continue
        langs = [y.get("lang") for y in x["v"]]
        if len(langs) != 25 or len(set(langs)) != 25:
            bad.append("%s %dx%d: the list was not measured in all 25 languages (%r)" % (x["ua"], x["w"], x["h"], langs))
        for y in x["v"]:
            nall += 1
            navw.append((y["spare"], x["ua"], y["lang"], x["w"], x["h"]))
            if y.get("narrow") or y.get("n") != 10 or y["sh"] > y["ch"] + 1 or y["spare"] < 0 or y.get("cons", "").count("Kids") != 1:
                bad.append("%s %s %dx%d: the list of sections scrolls with real summaries, or is not ten (%r)" % (x["ua"], y["lang"], x["w"], x["h"], y))
    tight = sorted((x["v"]["spare"], x["ua"], x["lang"], x["w"], x["h"]) for x in rows if x["v"])
    hubt = sorted((min(x["v"]["hub"]["spare"], x["v"]["hubRo"]["spare"]), x["ua"], x["lang"], x["w"], x["h"])
                  for x in rows if x["v"] and x["v"].get("hub") and x["v"].get("hubRo"))
    navt = sorted((x["v"]["nav"]["spare"], x["ua"], x["lang"], x["w"], x["h"])
                  for x in rows if x["v"] and x["v"].get("nav"))
    if hubt:
        print("test_settings_drives --audit: Mutant Hub - the tightest (%s %s %dx%d) has %dpx to spare" % (hubt[0][1:] + (hubt[0][0],)))
    if navt:
        print("test_settings_drives --audit: the list of ten sections - the tightest (%s %s %dx%d) has %dpx to spare" % (navt[0][1:] + (navt[0][0],)))
    if navw:
        navw.sort()
        print("test_settings_drives --audit: the list of ten sections in all 25 languages with real summaries (%d screens) - the "
              "tightest (%s %s %dx%d) has %dpx to spare" % ((nall,) + navw[0][1:] + (navw[0][0],)))
    t1 = tight[0] if tight else (0, "-", "-", 0, 0)
    print("test_settings_drives --audit: %d screens measured in %.0f s; the tightest (%s %s %dx%d) has %dpx "
          "to spare" % (n, time.time() - t0, t1[1], t1[2], t1[3], t1[4], t1[0]))
    for b in bad:
        print("  FAIL: " + b)
    try:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    except Exception:
        pass
    print("test_settings_drives --audit: %s" % ("FAIL" if bad else "OK - no screen scrolls"))
    return 1 if bad else 0


def main():
    args = sys.argv[1:]
    page = os.path.abspath(args[args.index("--page") + 1]) if "--page" in args else PAGE
    if "--audit" in args:
        return audit(page, os.path.abspath(args[args.index("--audit-dump") + 1]) if "--audit-dump" in args else None)
    print("test_settings_drives (%s)" % os.path.relpath(page, ROOT) if page.startswith(ROOT) else
          "test_settings_drives (%s)" % page)
    src = io.open(page, encoding="utf-8").read()
    en = english(src)
    body, why = closure(src, ENTRIES, STUBS)
    if not ok(body is not None, "the page's Settings, library and panel functions can be lifted", why):
        print("test_settings_drives: FAIL")
        return 1
    o, why = run_node(body, en, script(fixtures()))
    if not ok(o is not None, "the page's functions run in node", why):
        print("test_settings_drives: FAIL")
        return 1
    checks(src, en, o)
    if _fails:
        print("test_settings_drives: FAIL (%d of %d checks)" % (len(_fails), _n[0]))
        return 1
    print("test_settings_drives: OK (%d checks)" % _n[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
