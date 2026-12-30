#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: the Mutant Hub 2 (4.0.4, CONTRACT A1-A9) - our own Welcome-style screen in web/index.html - and its section in
Settings.

WHAT IT IS. The PS5's home screen gives a third-party tile its icon, its name and Start, and nothing else; the live cards
beside Sony's Welcome hub are Sony's own. So the shop has a hub of its own, opened when it is asked for: seven widgets about
the console the page is about - This console, Storage, Transfers & installs, Quick launch, Running now, PCs & consoles,
Games - each fact once, arranged per device (the gear's edit page, or Settings > Mutant Hub).

WHAT THIS HOLDS, each part run on the real page and then on copies with one edit, which must turn it red:

  1. THE RULES, RUN IN NODE. The Hub's functions are lifted out of web/index.html and run on top of the Payloads panel's own
     machinery (test_phb_lanes' harness - the real phbActs, phbLoad, phbCheck, the firmware rule):
       the open rule        #hub opens it anywhere; the start of the page only while Settings > Mutant Hub's switch is on
                            (true, not "1"); the PS5's tile at 127.0.0.1 never by itself; 4.0.3's pms.hub.auto is no switch
       the favourites store pms.fav.v1: lower case, once, at most eight, never an error, a toggle that copies
       the layout          pms.hub.layout.v1 read by hubLayoutParse: an unknown id dropped, one kept twice once, a missing one
                            added with its defaults, a field that is no boolean its default, all hidden is never kept, never an
                            error on anything, always a copy; earlier/later among what is shown (every row in Settings), the
                            last one shown never hidden, a drop before or after, kept and read back
       quick launch rows    every pinned key a tile, in order, at most eight - one that cannot start here says why ("fw",
                            "gone", "cant") instead of vanishing, "wait" while this console's payloads are not read; of
                            Kstuff-NG's two builds the one this firmware takes; the picker and its stale list
       running now          what runs on this console that is not pinned (name and version) - never ours, a helper,
                            another platform's or a stopped one
       transfers            this console's rows only; each lane's words from its state and figures, never tk.msg: a
                            package's transfer is 0-90 of its row and its bytes on that scale, 90-99 "Installing"; a backup
                            0-99; a download's own done/total; the console's own download; files received and a game moved;
                            waits, a row with no word since, a failure with a short reason; the PC's own first states (taken
                            up: Starting; read through: Checking integrity) and, with nothing counted yet, only its size; the
                            speed measured from what the page saw (two changes seen 2 s apart - its first reading is a
                            number, not a moment, also when the Hub opened part way through a package's step, and when it
                            was shut and opened again or its widget hidden and shown again: each reads it afresh - never a
                            stale one) and the time left from it, neither when not known; "+N more"
       the other facts      drives, the PC, this console's row in the PC's list, a console still being asked about (never
                            "offline"), another console's firmware as fresh or as kept ("was 13.60") and when it last
                            answered, the games as a press of the widget shows them in the library (its own rule, every
                            platform, no search - every console's where there are several)
       which console        the page's own on a PC's page; on a console's page the one that served it; a load still on its
                            way for another console retired; asked again once in 15 s about one that answers for another
       the updates count    through a PC, once, after its tiles, no toast, never on a console's own lane
       the feeds            no round while hidden (but the first), one round at a time, none once shut; this console's
                            payloads read while Running now is shown even with nothing pinned
       a pinned press       its tile's own press: busy is no press; one press runs what is not at work, for this console; what
                            is at work needs a second press, and the second half of a double press is none; a question is
                            asked first and the next press is its yes; a run that came back reads "Starting" - not "Not
                            running" - until the facts say it runs or 10 s pass, and not at all after a refusal, and while
                            it does a press is no press; a press before this console's payloads are read is kept and made
                            once, for this console, or said after 15 s - and kept through Customize opened meanwhile, made
                            back on the Hub, and dropped by a way out of it (a tab of the phone's bar here; the X in 3)
       the way back         Settings' picker goes on back to Settings, Close on the Hub's own on out of the Hub - but not once
                            a press took the Hub's place (mobGo), whose panel stays: each half on its own
       the D-pad            on the first pinned payload at once; on the same tile when the payloads go and come back
  2. THE WIRING, READ: no chip row, no footer, no "Open the shop", no auto-open switch, pms.hub.auto and hubTileHost gone; the
     title bar's logo is our own icon and its last three are Customize, Updates (right before the X) and the X; the console's
     address drawn once; each widget's header link; the registry and the cards and Settings' list name the same seven widgets;
     the panel stack (hub, hubpick, hubedit), the poll cleared on close, the boot's auto-open, a favourite's press through the
     tile's own press, renderQueue drawing the transfers, phbDo saying how a press ended, the PC's /api/consoles, the phone's
     ... menu, the PS4's no-animation rule, no backdrop-filter, Settings' tenth section (nav, page, SET_SECS) that never saves to
     the PC - read in the handlers its controls are given, not only in what they call - and is never .pcset.
  3. THE LAYOUT, MEASURED (headless Chrome or Edge; a copy of web/ in a temporary folder, the page with its network stubbed):
     at 1280x720, 1366x768 and 1920x1080 with a PS5's, a PS4's and a PC's user agent the Hub never scrolls, every widget is
     inside the sheet and the screen with no two overlapping, four columns in three full rows; each fact once (the address,
     the name, the firmware); the Updates button counts; on a PC's page with PS5 2 picked the Hub is about PS5 2; real
     progress of every lane, redrawn from the queue's own answers with no request of its own, speed and time left; the edit
     page (Customize): its history entry, every operation kept, the D-pad on what it pressed, a drop, Reset, Escape, no scroll;
     Settings > Mutant Hub: ten sections, its rows, a switch kept, the start switch, its picker over Settings and back - and
     from that picker, with no Updates in its title bar, a press of Updates (PC and PS5) or of the phone's Payloads, Send or
     Settings tab: what it opens stays; the edit page drawn in the order that was set (Storage wide, Games narrow: each Move
     earlier moves it on the screen); the Games widget's numbers are what its presses show, and its two labels in every
     language (a phone at 390 and 375 wide, a PC at 1366x768 and 1280x720, both consoles at 1280x720 and 1920x1080 - the
     default layout and Games narrow) never cut short, two lines at most inside their buttons, the Hub not scrolling and the
     default layout in its three rows; a press kept through Customize made by Done, back on the Hub, and dropped by the X
     or a tab of the phone's bar; the phone one column the width of the screen, with no Wide to press there, and its ...
     menu's Hub giving the focus back to the ...; the PS4 animates nothing; and served over http the Hub opens by itself only
     where the start switch is on, and #hub opens it - with the D-pad in it. Each perturbation runs only the scenes it is
     about. Nothing is written into the repository's web/, and every temporary folder (the copy and each browser profile)
     is removed.

    python tools/test_hub.py              everything (the audit is skipped, and says so, with no Chrome or Edge here)
    python tools/test_hub.py --no-audit   parts 1 and 2
    python tools/test_hub.py -v           each perturbation's red checks
    python tools/test_hub.py --shots DIR  also a screenshot of every scene of the audit, into DIR
"""
# Run every time - each must turn its part red (and its anchor must still match, or the run fails):
# PERTURBED: hubWanted opens for everything; for the switch alone; for #hub alone; for a switch that is "1" -> "the open rule: ..."
# PERTURBED: hubFavParse, the cap of eight; no lower case; no dedupe -> "the store: ..."
# PERTURBED: hubFavToggle, the full line taken out; works on what it was given -> "the store: ..."
# PERTURBED: hubLayoutParse keeps an unknown id; keeps a duplicate; adds no missing widget; takes a field that is no boolean;
#   keeps all hidden; hands back what it was given -> "layout: ..."
# PERTURBED: hubLayoutMove among every row on the Hub; hubLayoutSet hides the last one shown; hubLayoutPlace ignores `after`;
#   hubLayoutSave keeps no "v" -> "layout: ..."
# PERTURBED: hubFavRows leaves out what cannot start; never reads "fw"; draws facts before they are read; no cap -> "quick launch: ..."
# PERTURBED: hubRunnable, phbActs not asked; our own program allowed; hubTileRow, an older copy and a helper allowed;
#   hubPickStale, nothing stale -> "quick launch: ..."
# PERTURBED: hubItem, the runnable build not preferred; an offer before a real file; hubTileRow, the offer rule -> "two builds: ..."
# PERTURBED: hubRunningRows lists the pinned, our own program, a stopped one -> "running now: ..."
# PERTURBED: hubRowMine every row mine; targets not read; a fetch's console not read -> "transfers: ..."
# PERTURBED: hubRowFacts with a package's transfer on 0-100; a backup's on 0-90; promoting read as a transfer; a row's own
#   done not read -> "transfers: ..."
# PERTURBED: hubRowOf with tk.msg as its words; no indeterminate row; a submitted row as a bar; the speed of a row that is not
#   moving; a time left with no speed -> "transfers: ..."
# PERTURBED: hubRate keeps a stale reading; measures one reading; never starts again -> "transfers: the speed ..."
# PERTURBED: hubWork keeps finished rows -> "transfers: ..."
# PERTURBED: hubWhy without its stalled line -> "transfers: a failure says why"
# PERTURBED: hubConRow ignores fw_fresh; ignores seen_s; hubOnNow null read as offline -> "facts: ..."
# PERTURBED: hubGameCounts asks this console alone (stateOfOn), a number its press never shows (4.0.4 fix: the library's own
#   rule is the count now) -> "facts: ..."
# PERTURBED: hubDrives keeps an undetected drive; hubPcState every PC connected, lost not read, the announcing PC unnamed;
#   hubRowOfServed without console_id -> "facts: ..."
# PERTURBED: hubCid, hubPhbAligned (five ways) -> "which console: ..."
# PERTURBED: hubPhbAlign, a load in flight kept; the reset's console not set; asked again every round -> "a load in flight: ..."
# PERTURBED: hubFavPaint, another console's facts drawn; hubFavPress pressed on them; hubPendRun never pressed; the late press
#   never said -> "a load in flight: ..."
# PERTURBED: hubTick, no count asked for; hubPhbAlign, no check after the tiles; phbUpsTake, the Hub's check toasts;
#   hubUpsCount, another console's rows counted; hubUpsDue, a check due on the console's lane, asked every round;
#   hubUpsAsk, asked before the PC's own answer -> "updates: ..."
# PERTURBED: hubTick, a hidden page polled; two rounds at once; Running now read nothing with nothing pinned -> "feeds: ..."
# PERTURBED: hubFavPress, busy pressed; no second press asked; a double press taken; the question not answered;
#   hubStarted never set; hubStarting without its 10 s, after a refusal -> "press: ..."
# PERTURBED: hubPickPaint, the stale list not drawn; another console's answer listed -> "picker: ..."
# PERTURBED: hubFocusFirst not on the first tile; hubFavPaint not keeping the key the D-pad was on -> "D-pad: ..."
# PERTURBED: (wiring) each line of part 2 on its own
# PERTURBED: (audit) the wide span; four columns -> one; the phone's one column; the .ps4 no-animation rule; boot's
#   hubAutoMaybe(); the focusin guard's step back; hubCid ignoring the page's console; hubPhbAlign's reset not setting it;
#   renderQueue's draw of the transfers; the edit page's focus; the Hub's place over Settings; Settings' list not saved;
#   the read-only banner over Settings > Mutant Hub on a console's page; setShowSec not repainting the banner
# 4.0.4 (each watched red, on the check named):
# PERTURBED: hubRate, the first reading kept as a moment - never dropped; never marked -> "transfers: a package's bytes in steps
#   ...nothing from the first step", "transfers: the Hub opened part way through a step ... never 154 MB/s"; its 2 s rule out ->
#   "transfers: ...and two changes 1.2 s apart are no measure either"
# PERTURBED: hubRowFacts without "claimed", without "verifying" -> "transfers: the PC's own first states ..."; hubRowOf saying
#   "1 KB of" at 0 -> "transfers: ...and with nothing counted yet, only its size"
# PERTURBED: hubGameCounts, this console's own count again; every installed one an update -> "facts: games: what the library
#   calls installed ...", "facts: ...exactly what a press then shows"
# PERTURBED: hubFavPress, a press while it is Starting; hubFavTile, Starting offered as pressable -> "press: ...and while it reads
#   Starting a press is no press"
# PERTURBED: hubPendRun, the press taken under the edit page; kept and never extended -> "a press kept through Customize: ..."
# PERTURBED: closeTopPanel, the picker's step back without its guard -> "the picker's way back: ...but not once a press took the
#   Hub's place"; mobGo without its clear -> "a press in the Hub's place: ..." (each half alone; the audit takes both out)
# PERTURBED: (wiring) the start switch's and the widget list's handlers calling setSave, the picker's posting /api/config ->
#   "wiring: ...this device's own: never .pcset, never setSave"
# PERTURBED: (audit) mobGo's clear and the step's guard both out -> every "pick:" scene, the stack empty;
#   Updates shown on the picker -> "pick: Updates 1366x768: Settings' picker - with no Updates"; packed densely again -> "edit
#   order 1366x768" (Games drawn third, never moving); Wide on the phone -> "phone: ... no Wide"; the ... row with no opener ->
#   "phone: ... Escape gives the focus back to the ..."; this console's own count, the press keeping the PS4 tab and a search,
#   "Installed" for every console's -> "games press 1366x768"; the first reading kept as a moment -> "progress: ... no speed
#   before two changes are seen"; no focus put back after #hub -> "auto: #hub opens it ... the D-pad starts in it"
# PERTURBED: hubOpen keeping the readings from before it shut (no HUB.rate={}) -> "the speed after the Hub is shut and opened
#   again: shut, and opened again two minutes later ..." (4.62x - 231 MB/s - 2.4 s after it opened again); hubWorkPaint
#   keeping them while the widget is hidden -> "...and the widget hidden on the edit page and shown again ..." (4.62x too)
# PERTURBED: mobGo without its HUB.pend=null -> "a press in the Hub's place: ...nor is a press the Hub kept made as its edit page
#   closes on the way out"
# PERTURBED: (audit) the Games labels on one line with an ellipsis again -> "games labels: phone 390x844" and "games labels: pc
#   1366x768: no word ... is cut short" (cs de el ja nl pl pt ru sv uk vi on the phone); de, el and sv back to the words that
#   did not fit (a staged copy of their files) -> "games labels: pc 1366x768": German and Greek three lines, Swedish's one
#   word 95 px in 93; hubClose without its HUB.pend=null -> "pend: X on the edit page 1366x768" (a run and its toast as the
#   Hub went); mobGo without it -> "pend: phone's Payloads tab on the edit page 390x844" (the same)
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ.setdefault("PMS_TEST_MODE", "1")
import test_phb_lanes as L  # noqa: E402  (the page as node runs it: Page, harness, run_js, perturb, ok)

ok = L.ok
PAGE = os.path.join(ROOT, "web", "index.html")
VERBOSE = "-v" in sys.argv
SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else ""

HUB_FNS = ["hubWanted", "hubLoopback", "hubFavParse", "hubFavToggle", "hubWDef", "hubLayoutDefault", "hubLayoutParse",
           "hubLayoutOf", "hubLayoutOn", "hubLayoutMove", "hubLayoutSet", "hubLayoutPlace", "hubLayoutLoad", "hubLayoutGet",
           "hubLayoutSave", "hubStartPref", "hubStartSet", "hubRunnable", "hubTileRow", "hubItem", "hubFavRows",
           "hubPickList", "hubPickStale", "hubRunningRows", "hubRowMine", "hubRowFacts", "hubDur", "hubWhy", "hubRowOf",
           "hubRate", "hubWork", "hubUnitFace", "hubUnitPct", "hubDrives", "hubPcState", "hubRowOfServed", "hubOnNow",
           "hubConRow", "hubGameCounts",
           # the library's own answers, for the Games widget - and what the library then shows (visibleGames)
           "isOrphanAddon", "updOnly", "stateOf", "stateOfOn", "onConsoleFor", "hasPending", "installedVersionOn",
           "consoleStateOf", "flatFieldIsFor", "verGT", "sendSize", "gb", "hubRateTxt",
           "visibleGames", "gridStateOf", "gridConsole", "isOnPC", "isRemovable"]
HUB_VARS = ["HUB", "HUB_FAV_KEY", "HUB_W"]
# The console the Hub is about, what it asks and what a press does: run on the panel's real phbLoad and phbCheck.
TGT_FNS = HUB_FNS + ["hubCid", "hubFleet", "hubSelf", "hubIds", "hubFavLoad", "hubFavSave", "hubPhbAligned", "hubPhbAlign",
                     "hubUpsCount", "hubUpsKey", "hubUpsKnown", "hubUpsDue", "hubUpsAsk", "hubTick", "hubFavPaint",
                     "hubFavTile", "hubFavName", "hubStarting", "hubSet", "hubShow", "hubFavPress", "hubStarted",
                     "hubPendRun", "hubProxy", "hubBusySoon", "hubFavAnyBusy", "hubPickPaint", "hubPickToggle",
                     "hubFocusFirst", "hubSmall"]
TGT_PRE = r"""
var document={hidden:false, activeElement:null, body:null, createElement:function(t){ return new FakeEl(t); },
              querySelector:function(){ return null; }, querySelectorAll:function(){ return []; }};
var location={hostname:"127.0.0.1", hash:"", host:"127.0.0.1"};
FakeEl.prototype.focus=function(){ document.activeElement=this; };
FakeEl.prototype.getBoundingClientRect=function(){ return {left:0,top:0,right:10,bottom:10,width:10,height:10}; };
var MOB={on:false};
var HUBPAINTS=0; function hubPaint(){ HUBPAINTS++; if(typeof hubPendRun==="function") hubPendRun(); }
var A={id:"ps5",name:"PS5",platform:"ps5",console_id:"aaa",ip:"10.0.0.80",online:true,fw:"13.60"},
    B={id:"ps5-1",name:"PS5 2",platform:"ps5",console_id:"bbb",ip:"10.0.0.102",online:true,fw:"14.42"},
    F4={id:"ps4",name:"PS4",platform:"ps4",ip:"10.0.0.86",online:false,fw:"13.52"};
function fleet(l){ state.consoles=l; state.consoleById={}; l.forEach(function(c){ state.consoleById[c.id]=c; }); }
function P(id,more){ var it={id:id,curated_key:id,title:id.toUpperCase(),kind:"payload",platform:"PS5",shape:"elf",here:true,
  file:id+".elf",path:"Payloads/PS5/"+id+".elf",con:{answered:true,held:true,running:false,pb:null,pm:null,gh:null}};
  for(var k in (more||{})) it[k]=more[k]; return it; }
function PCLANE(){ API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.open=false; PHB.platform="PS5";
  state.onConsole=false; PROFILE.onConsole=false; PHB.servedCid=""; HUB.fleet=null; HUB.self=null; HUB.selfOk=false; }
function posts(){ return FETCHES.filter(function(f){ return f.method==="POST"; }).map(function(f){
  var b={}; try{ b=JSON.parse(bodyText(f.body)||"{}"); }catch(e){}
  return [f.url.replace(PC,""),b.id,b.console,b.force,b.confirm]; }); }
"""


# =================================================================================================
# 1. THE RULES, IN NODE
# =================================================================================================
def case(page, body, fns=None, pre=""):
    parts, missing = [], []
    for v in HUB_VARS:
        s = page.var(v)
        (parts if s else missing).append(s or v)
    for f in (fns or HUB_FNS):
        s = page.fn(f)
        (parts if s else missing).append(s or f)
    if missing:
        return {"__error": "the page has no %s" % ", ".join(missing)}
    js = (L.harness(page) + "\n" + pre + "\n" + "\n".join(parts) + "\n(async function(){\n" + body +
          "\n})().then(function(){ console.log(JSON.stringify(OUT)); },"
          "function(e){ console.log(JSON.stringify({__error:String(e&&e.stack||e)})); });\n")
    return L.run_js(js)


def check(name, page, html, body, judge, perturbations, fns=None, pre=""):
    out = case(page, body, fns, pre)
    if out.get("__error"):
        ok(False, "%s runs clean" % name, out["__error"])
        return out
    for good, what, why in judge(out):
        ok(good, "%s: %s" % (name, what), why)
    for fn, old, new in perturbations:
        bad = L.perturb(html, page, fn, old, new)
        if bad is None:
            continue
        o2 = case(bad, body, fns, pre)
        if o2.get("__error"):
            ok(True, "%s: the case notices %s being broken (it crashes)" % (name, fn))
            continue
        try:
            red = [w for g, w, _y in judge(o2) if not g]
        except (KeyError, TypeError, IndexError, AttributeError) as e:
            red = ["what it checks is gone: %r" % e]
        if VERBOSE:
            print("    PERTURBED %s: %s -> %s" % (fn, old[:60].replace("\n", " "), "; ".join(red)[:300] or "NOTHING"))
        ok(bool(red), "%s: the case notices when %s is broken" % (name, fn), "it still passed with %r -> %r" % (old[:70], new[:70]))
    return out


def tcheck(name, page, html, body, judge, perturbations):
    return check(name, page, html, body, judge, perturbations, TGT_FNS, TGT_PRE)


OPEN = r"""
var C=[
 [{hash:"#hub"},true],
 [{start:true},true],
 [{start:"1"},false],
 [{start:1},false],
 [{},false],
 [{ps5:true,served:true,host:"127.0.0.1"},false],
 [{ps5:true,served:true,host:"127.0.0.1",pref:"1"},false],
 [{hash:"#hubx",start:false},false],
 [{hash:"#hub",start:false},true],
 [null,false]];
OUT.open=C.map(function(c){ return hubWanted(c[0]); });
OUT.want=C.map(function(c){ return c[1]; });
"""


def judge_open(o):
    g, w = o["open"], o["want"]
    return [
        (g[0] is True and g[8] is True, "#hub opens it anywhere, whatever the switch says", g),
        (g[1] is True, "Settings > Mutant Hub's switch, on, opens it at the start", g),
        (g[2] is False and g[3] is False, "...only a switch that is on (true) - not a stored \"1\" read loosely", g),
        (not any(g[i] for i in (4, 5, 6, 7, 9)),
         "nothing else opens it by itself - not the PS5's tile at 127.0.0.1, not 4.0.3's pms.hub.auto, not another hash", g),
        (g == w, "every case as the contract says (A8)", [g, w]),
    ]


P_OPEN = [
    ("hubWanted", '  return String(o.hash||"")==="#hub" || o.start===true;', "  return true;"),
    ("hubWanted", '  return String(o.hash||"")==="#hub" || o.start===true;', "  return o.start===true;"),
    ("hubWanted", '  return String(o.hash||"")==="#hub" || o.start===true;', '  return String(o.hash||"")==="#hub";'),
    ("hubWanted", "o.start===true", "!!o.start"),
]

STORE = r"""
OUT.p1=hubFavParse('{"PS5":["A"," b ","a","",5,null,"c","d","e","f","g","h","i","j"],"PS4":"x","XB":["q"]}');
OUT.p2=hubFavParse("not json"); OUT.p3=hubFavParse("[1,2]"); OUT.p4=hubFavParse("");
var s0={PS5:["a"],PS4:[]};
var r1=hubFavToggle(s0,"ps5","B"), r2=hubFavToggle(r1.store,"PS5","a");
var full={PS5:["1","2","3","4","5","6","7","8"],PS4:[]};
var r3=hubFavToggle(full,"PS5","9"), r4=hubFavToggle(full,"PS5","3"), r5=hubFavToggle(s0,"XB","a"), r6=hubFavToggle(s0,"PS4","");
OUT.t=[r1.on,r1.store.PS5,r2.on,r2.store.PS5,r3.full,r3.store.PS5.length,r4.on,r4.store.PS5.length,r5.on,r5.full,r6.on];
OUT.mut=[s0.PS5.join(","),full.PS5.length];
"""


def judge_store(o):
    return [
        (o["p1"]["PS5"] == ["a", "b", "c", "d", "e", "f", "g", "h"], "keys in lower case, each once, trimmed - and at most eight a platform", o["p1"]),
        (o["p1"]["PS4"] == [] and "XB" not in o["p1"], "a platform that is not a list is empty, one nobody knows is dropped", o["p1"]),
        (o["p2"] == o["p3"] == o["p4"] == {"PS5": [], "PS4": []}, "anything that is not the store reads as an empty one, never an error", [o["p2"], o["p3"], o["p4"]]),
        (o["t"][0] is True and o["t"][1] == ["a", "b"], "a key is pinned at the end, in lower case, whatever case the platform is named in", o["t"]),
        (o["t"][2] is False and o["t"][3] == ["b"], "the same key again takes it out", o["t"]),
        (o["t"][4] is True and o["t"][5] == 8, "a ninth is refused as full", o["t"]),
        (o["t"][6] is False and o["t"][7] == 7, "...while one of the eight can always be taken out", o["t"]),
        (o["t"][8] is False and o["t"][9] is False and o["t"][10] is False, "an unknown platform or an empty key changes nothing", o["t"]),
        (o["mut"] == ["a", 8], "a toggle is a copy - what it was given is untouched", o["mut"]),
    ]


P_STORE = [
    ("hubFavParse", "out[p].length<HUB_FAV_MAX", "out[p].length<99"),
    ("hubFavParse", '.replace(/^\\s+|\\s+$/g,"").toLowerCase()', '.replace(/^\\s+|\\s+$/g,"")'),
    ("hubFavParse", "if(k && out[p].indexOf(k)<0) out[p].push(k);", "if(k) out[p].push(k);"),
    ("hubFavToggle", "  if(s[p].length>=HUB_FAV_MAX) return {store:s, on:false, full:true};\n", ""),
    ("hubFavToggle", "var s=hubFavParse(store)", 'var s=(store&&typeof store==="object")?store:hubFavParse(store)'),
]

# ---- the layout: the registry, the parser, every edit, what is kept ----
LAYOUT = r"""
function ids(l){ return l.map(function(x){ return x.id; }); }
function on(l){ return l.filter(function(x){ return x.on; }).map(function(x){ return x.id; }); }
function wide(l){ return l.filter(function(x){ return x.wide; }).map(function(x){ return x.id; }); }
var D=hubLayoutDefault();
OUT.reg=HUB_W.map(function(w){ return [w.id,w.t,w.d,w.wide,w.on]; });
OUT.def={ids:ids(D), on:on(D), wide:wide(D)};
/* anything at all: never an error, the default */
var junk=["", "{", "null", "5", "[]", "{}", '{"w":"x"}', '{"w":[null,5,"",{}]}', '[{"id":"__proto__"},{"id":"constructor"},{"id":"hasOwnProperty"}]',
          null, undefined, 7, [], {w:{}}, '{"v":1,"w":[{"id":{"x":1}}]}'];
OUT.junk=junk.map(function(j){ try{ var l=hubLayoutParse(j); return ids(l).join(",")+"|"+on(l).join(",")+"|"+wide(l).join(","); }catch(e){ return "THROWS "+e; } });
/* a kept layout, read: unknown dropped, a duplicate once, the missing added at the end with their defaults, a field that is
   no boolean its default, the order kept */
var K='{"v":1,"w":[{"id":"games","on":false,"wide":false},{"id":"zzz","on":true},{"id":"console","on":true,"wide":true},'+
      '{"id":"games","on":true},{"id":"storage","on":0,"wide":1},"launch"]}';
var p=hubLayoutParse(K);
OUT.kept={ids:ids(p), on:on(p), wide:wide(p)};
/* the list alone (an older shape) reads the same */
OUT.list=ids(hubLayoutParse([{id:"running"},{id:"console"}]));
/* nothing shown: every widget shown by default is shown again - an empty Hub is never kept */
OUT.none=on(hubLayoutParse({w:D.map(function(x){ return {id:x.id,on:false,wide:x.wide}; })}));
/* always a copy */
var src=[{id:"console",on:true,wide:false}], cp=hubLayoutParse(src); cp[0].on=false; cp[0].wide=true;
OUT.copy=[src[0].on,src[0].wide];
/* earlier / later: among what is shown on the Hub, among every row in Settings; nothing at the ends */
var L1=hubLayoutParse({w:[{id:"console"},{id:"storage",on:false},{id:"transfers"},{id:"launch"},{id:"running"},{id:"network"},{id:"games"}]});
OUT.mv={next:ids(hubLayoutMove(L1,"console",1,false)), prevFirst:ids(hubLayoutMove(L1,"console",-1,false)),
        nextAll:ids(hubLayoutMove(L1,"console",1,true)), lastNext:ids(hubLayoutMove(L1,"games",1,false)),
        unknown:ids(hubLayoutMove(L1,"nope",1,false)), src:ids(L1)};
/* shown and wide, set; the last one shown is never hidden */
var one=hubLayoutParse({w:D.map(function(x){ return {id:x.id,on:x.id==="launch",wide:x.wide}; })});
OUT.set={hideLast:on(hubLayoutSet(one,"launch","on",false)), show:on(hubLayoutSet(one,"games","on",true)),
         wideOn:wide(hubLayoutSet(D,"console","wide",true)), wideOff:wide(hubLayoutSet(D,"transfers","wide",false)),
         bad:on(hubLayoutSet(D,"console","colour",false)), hide:on(hubLayoutSet(D,"games","on",false))};
/* dropped on another: before it, or after it */
OUT.place={before:ids(hubLayoutPlace(D,"games","console",false)), after:ids(hubLayoutPlace(D,"console","storage",true)),
           self:ids(hubLayoutPlace(D,"games","games",false)), unknown:ids(hubLayoutPlace(D,"games","zzz",false))};
/* kept per device, and read back */
var saved=hubLayoutSave(hubLayoutMove(D,"games",-1,false));
OUT.saved={stored:JSON.parse(LS["pms.hub.layout.v1"]), back:ids(hubLayoutLoad()), same:ids(saved)};
LS["pms.hub.layout.v1"]="{broken"; OUT.broken=ids(hubLayoutLoad());
LS={}; OUT.startPref=[hubStartPref()]; hubStartSet(true); OUT.startPref.push(hubStartPref(),LS["pms.hub.start"]);
hubStartSet(false); OUT.startPref.push(hubStartPref());
"""


def judge_layout(o):
    d, k, mv, st, pl, sv = o["def"], o["kept"], o["mv"], o["set"], o["place"], o["saved"]
    seven = ["console", "storage", "transfers", "launch", "running", "network", "games"]
    defj = ",".join(seven) + "|" + ",".join(seven) + "|transfers,launch,running,network,games"
    return [
        ([r[0] for r in o["reg"]] == seven and all(r[1] and r[2] for r in o["reg"]),
         "the registry names the seven widgets, each with its title and its caption", o["reg"]),
        (d["ids"] == seven and d["on"] == seven and d["wide"] == ["transfers", "launch", "running", "network", "games"],
         "by default all seven are shown, the last five wide: three full rows of four columns", d),
        (all(j == defj for j in o["junk"]), "anything that is not a layout reads as the default - never an error", o["junk"]),
        ("zzz" not in k["ids"], "an id this build does not know is dropped", k),
        (k["ids"][:3] == ["games", "console", "storage"] and k["ids"].count("games") == 1, "one kept twice counts once, in its first place", k),
        (k["ids"] == ["games", "console", "storage", "launch", "transfers", "running", "network"],
         "one the store has not got is added at the end, in the registry's order", k),
        ("games" not in k["on"] and "console" in k["wide"] and "storage" in k["on"] and "storage" not in k["wide"],
         "a field that is no boolean takes the widget's default; one that is keeps it", k),
        (o["list"][:2] == ["running", "console"] and len(o["list"]) == 7, "the list alone (no {v,w}) is read too", o["list"]),
        (o["none"] == seven, "a layout that shows nothing is never kept: every widget shown by default is shown again", o["none"]),
        (o["copy"] == [True, False], "it is a copy - what it was given is untouched", o["copy"]),
        (mv["next"][:3] == ["transfers", "storage", "console"] and mv["src"][0] == "console",
         "later on the Hub's page swaps it with the next widget shown, never with a hidden one - and copies", mv),
        (mv["nextAll"][:2] == ["storage", "console"], "...in Settings with the next row, shown or not", mv),
        (mv["prevFirst"] == mv["src"] and mv["lastNext"] == mv["src"] and mv["unknown"] == mv["src"],
         "at either end, and for an unknown widget, nothing moves", mv),
        (st["hideLast"] == ["launch"], "the last widget shown is never hidden", st),
        (st["show"] == ["launch", "games"] and st["hide"] == seven[:-1], "a widget is shown and hidden", st),
        ("console" in st["wideOn"] and "transfers" not in st["wideOff"] and st["bad"] == seven, "wide is set either way; a field it does not know changes nothing", st),
        (pl["before"][:2] == ["games", "console"] and pl["after"][:2] == ["storage", "console"],
         "a widget dropped on another takes its place - before it, or after it when it came from before", pl),
        (pl["self"] == seven and pl["unknown"] == seven, "a drop on itself or on nothing moves nothing", pl),
        (sv["stored"].get("v") == 1 and [x["id"] for x in sv["stored"].get("w", [])] == sv["same"] and sv["back"] == sv["same"]
         and sv["same"][-2:] == ["games", "network"],
         "it is kept per device as {v:1,w:[...]} (pms.hub.layout.v1) and read back as it was kept", sv),
        (o["broken"] == seven, "a kept layout that cannot be read is the default", o["broken"]),
        (o["startPref"] == [False, True, "1", False], "Open the Hub when the app starts: off unless switched on, kept per device", o["startPref"]),
    ]


P_LAYOUT = [
    ("hubLayoutParse", "    if(!w || seen.hasOwnProperty(id)) continue;\n", "    if(seen.hasOwnProperty(id)) continue; if(!w) w={on:true,wide:false};\n"),
    ("hubLayoutParse", "    if(!w || seen.hasOwnProperty(id)) continue;\n", "    if(!w) continue;\n"),
    ("hubLayoutParse", "  for(i=0;i<HUB_W.length;i++) if(!seen.hasOwnProperty(HUB_W[i].id)) out.push(", "  for(i=0;i<0;i++) out.push("),
    ("hubLayoutParse", '(o && typeof o.on==="boolean")?o.on:w.on', "(o && o.on!=null)?!!o.on:w.on"),
    ("hubLayoutParse", "  if(!any) for(i=0;i<out.length;i++) out[i].on=!!hubWDef(out[i].id).on;\n", ""),
    ("hubLayoutParse", "  list=(d instanceof Array)?d:", '  if(d instanceof Array) return d;\n  list=(d instanceof Array)?d:'),
    ("hubLayoutMove", "if(all || a[i].on)", "if(true)"),
    ("hubLayoutSet", '  if(what==="on" && !v && x.on && n<=1) return a;\n', ""),
    ("hubLayoutPlace", "a.splice(after?at+1:at,0,x);", "a.splice(at,0,x);"),
    ("hubLayoutSave", "JSON.stringify({v:1,w:HUB.layout})", "JSON.stringify(HUB.layout)"),
    ("hubStartPref", '==="1"', '!=="0"'),
]

FAVS = r"""
PHB.onConsole=false; PHB.console="ps5-1"; PHB.platform="PS5"; PHB.fw="14.42"; PHB.cat=null; PHB.items=[];
function P(id,more){ var it={id:id,curated_key:id,title:id.toUpperCase(),kind:"payload",platform:"PS5",shape:"elf",here:true,
  file:id+".elf",path:"Payloads/PS5/"+id+".elf"}; for(var k in (more||{})) it[k]=more[k]; return it; }
var ITEMS=[P("a"),P("b",{fw_range:"-13.60"}),P("c",{ours:true}),
  {id:"d",curated_key:"d",title:"D",kind:"homebrew",platform:"PS5",shape:"pkg",here:true},
  P("e",{runnable:false}),P("f",{title:"F OLD",superseded:true,path:"Payloads/PS5/old/f.elf"}),P("f",{title:"F NEW"}),
  P("g",{helper_for:"a"}),P("h",{platform:"PS4"})];
function R(l){ return l.map(function(r){ return [r.k,r.it?r.it.title:null,r.why]; }); }
OUT.rows=R(hubFavRows(["a","b","c","d","e","zz-unknown","f","g","h","A"],"PS5",ITEMS,true));
OUT.wait=R(hubFavRows(["a","b"],"PS5",ITEMS,false));
PHB.fw="13.60"; OUT.fits=R(hubFavRows(["a","b","f"],"PS5",ITEMS,true)); PHB.fw="14.42";
var many=[], all=ITEMS.slice(); for(var i=0;i<12;i++){ all.push(P("m"+i)); many.push("m"+i); }
OUT.max=hubFavRows(many,"PS5",all,true).length;
function T(l){ return l.map(function(x){ return x.title; }); }
OUT.pick=T(hubPickList("PS5",ITEMS));
OUT.stale=hubPickStale(["a","b","zz"],hubPickList("PS5",ITEMS));
OUT.run=[hubRunnable(ITEMS[0]),hubRunnable(ITEMS[1]),hubRunnable(ITEMS[2]),hubRunnable(ITEMS[3]),hubRunnable(null)];
"""


def judge_favs(o):
    r = dict((x[0], x) for x in o["rows"])
    return [
        ([x[0] for x in o["rows"]] == ["a", "b", "c", "d", "e", "zz-unknown", "f", "g"],
         "every pinned key is a tile, in the order it was pinned, once each, at most eight", o["rows"]),
        (r["a"][2] == "" and r["f"][1] == "F NEW" and r["f"][2] == "", "what starts here is a tile that starts - the newest copy of it", o["rows"]),
        (r["b"][2] == "fw" and r["b"][1] == "B", "a build this console's firmware refuses stays, saying so - it does not vanish", o["rows"]),
        (r["zz-unknown"][2] == "gone" and r["g"][2] == "gone" and r["zz-unknown"][1] is None,
         "a key nothing holds here (or only a helper) is a tile that says it is not here", o["rows"]),
        (r["c"][2] == "cant" and r["d"][2] == "cant" and r["e"][2] == "cant",
         "our own program, a homebrew and a raw file are tiles with nothing to press", o["rows"]),
        (o["wait"] == [["a", None, "wait"], ["b", None, "wait"]],
         "while this console's payloads are not read, the tiles carry no facts at all - not another console's", o["wait"]),
        (dict((x[0], x[2]) for x in o["fits"]) == {"a": "", "b": "", "f": ""}, "...and one that fits the firmware starts by itself, in its place", o["fits"]),
        (o["max"] == 8, "at most eight", o["max"]),
        ("A" in o["pick"] and "F NEW" in o["pick"] and not set(o["pick"]) & {"B", "C", "D", "E", "F OLD", "G", "H"},
         "the picker offers what can be started here - never a helper, our program, a refused build or an older copy", o["pick"]),
        (o["stale"] == ["b", "zz"], "the picker still lists a pinned one that cannot start, so its place can be freed", o["stale"]),
        (o["run"] == [True, False, False, False, False], "a Run from phbActs is what makes one runnable", o["run"]),
    ]


P_FAVS = [
    ("hubFavRows", '    else out.push({k:k, it:it, why:phbFwNo(it)?"fw":"cant"});\n', ""),
    ("hubFavRows", 'why:phbFwNo(it)?"fw":"cant"', 'why:"cant"'),
    ("hubFavRows", '    if(!read){ out.push({k:k, it:null, why:"wait"}); continue; }\n', ""),
    ("hubFavRows", " && out.length<HUB_FAV_MAX", ""),
    ("hubRunnable", "a=phbActs(it)||[];", 'a=[{k:"run"}];'),
    ("hubRunnable", " || it.ours) return false;", ") return false;"),
    ("hubTileRow", "  if(!x || x.superseded || x.helper_for) return false;\n", "  if(!x || x.helper_for) return false;\n"),
    ("hubTileRow", "  if(!x || x.superseded || x.helper_for) return false;\n", "  if(!x || x.superseded) return false;\n"),
    ("hubPickStale", "return have.indexOf(k)<0;", "return false;"),
]

# KS / KCAT (the real catalogue's Kstuff-NG entry and its fw_known) are written in front of this by main().
KSTUFF = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; PHB.pcApi=2; PHB.platform="PS5"; PHB.console="ps5"; PHB.cat=KCAT;
var SHA13="6dc551d67cbdf35fcaa5bf7f6f23c69e41b0304ebad8f32c5c5a19f1563663e3", SHA14="4774ca67f714d2ea2e26b7cd24f59ea949ecf51ecd3545908e84b903046df002";
function K(file,sha,k){ var x=JSON.parse(JSON.stringify(KS)); x.here=true; x.have=true; x.file=file; x.sha256=sha; x._k=k; return x; }
var P13=K("kstuff.elf",SHA13,"kstuff-ng|a"), P14=K("kstuff-14xx.elf",SHA14,"kstuff-ng|b");
function F(l){ return l.map(function(r){ return r.it?r.it.file:r.why; }); }
function FI(l){ return l.map(function(x){ return x.file; }); }
var R={};
["14.42","13.60"].forEach(function(fw){
  PHB.fw=fw;
  R[fw]={rows13:F(hubFavRows(["kstuff-ng"],"PS5",[P13,P14],true)), rows14:F(hubFavRows(["kstuff-ng"],"PS5",[P14,P13],true)),
         pick13:FI(hubPickList("PS5",[P13,P14])), pick14:FI(hubPickList("PS5",[P14,P13]))};
});
/* ...and a firmware neither build is made for: the first of them, which says why not - a tile that says so */
PHB.fw="15.00"; var rn=hubFavRows(["kstuff-ng"],"PS5",[P13,P14],true)[0];
R.none={file:rn.it?rn.it.file:null, why:rn.why};
OUT.k=R; OUT.known=!!(KCAT.fw_known && KCAT.fw_known[SHA14] && KCAT.fw_known[SHA13]);
PHB.fw="13.60";
var O=K("kstuff.elf",SHA13,"kstuff-ng|o"); O.offer=true; O.here=false; O.have=false; O.con={held:false,answered:true,running:false,pb:null,pm:null,gh:null};
var OH=K("kstuff.elf",SHA13,"kstuff-ng|h"); OH.offer=true; OH.here=false; OH.have=false;
OH.con={held:true,answered:true,running:false,pb:{f:"kstuff.elf",sha:SHA13,v:"1.06"},pm:null,gh:null};
OUT.offer={rows:F(hubFavRows(["kstuff-ng"],"PS5",[O],true)), pick:FI(hubPickList("PS5",[O])),
           held:F(hubFavRows(["kstuff-ng"],"PS5",[OH],true)), heldPick:FI(hubPickList("PS5",[OH])),
           real:[(hubItem("kstuff-ng","PS5",[OH,P13])||{})._k, (hubItem("kstuff-ng","PS5",[P13,OH])||{})._k]};
"""


def judge_kstuff(o):
    k, of = o["k"], o["offer"]
    a, b = k["14.42"], k["13.60"]
    return [
        (o["known"] is True, "the catalogue still names both builds' bytes (fw_known)", o["known"]),
        (a["rows13"] == ["kstuff-14xx.elf"] and a["rows14"] == ["kstuff-14xx.elf"],
         "a pinned Kstuff-NG is the 14xx build on a 14.42 PS5, whichever comes first", a),
        (a["pick13"] == ["kstuff-14xx.elf"] and a["pick14"] == ["kstuff-14xx.elf"], "...and the picker offers that build", a),
        (b["rows13"] == ["kstuff.elf"] and b["rows14"] == ["kstuff.elf"] and b["pick13"] == ["kstuff.elf"] and b["pick14"] == ["kstuff.elf"],
         "...and kstuff.elf on a 13.60 PS5", b),
        (k["none"] == {"file": "kstuff.elf", "why": "fw"},
         "with no build for the firmware, the tile is the first build's, saying it is not for this firmware", k["none"]),
        (of["rows"] == ["gone"] and of["pick"] == [], "an offer nobody holds is Get more's: a pinned one says it is not here, the picker has none", of),
        (of["held"] == ["kstuff.elf"] and of["heldPick"] == ["kstuff.elf"], "...one the console holds is a tile", of),
        (of["real"] == ["kstuff-ng|a", "kstuff-ng|a"], "...and a real file comes before it, whichever is listed first", of["real"]),
    ]


P_KSTUFF = [
    ("hubItem", "    if((!run || (run.offer && !x.offer)) && hubRunnable(x)) run=x;\n", ""),
    ("hubItem", "    if((!run || (run.offer && !x.offer)) && hubRunnable(x)) run=x;\n", "    if(!run && hubRunnable(x)) run=x;\n"),
    ("hubTileRow", "  return !((x.offer===true", "  return true || !((x.offer===true"),
]

RUNNING = r"""
PHB.onConsole=false; PHB.console="ps5-1"; PHB.platform="PS5"; PHB.fw="14.42";
function RUN(id,more){ var x=P(id,more||{}); x.con={answered:true,held:true,running:true,version:(more&&more.v)||"",pb:null,pm:null,gh:null}; return x; }
var IT=[RUN("ftpsrv",{title:"ftpsrv",v:"1.16.2"}),RUN("kstuff",{title:"Kstuff-NG",v:"1.05"}),RUN("zeta",{title:"Zeta tool"}),
  RUN("ours",{title:"PKG MUTANT SHOP",ours:true,v:"4.0.4"}),RUN("helper",{helper_for:"x"}),RUN("ps4x",{platform:"PS4"}),
  P("stopped"),RUN("ftpsrv",{title:"ftpsrv copy",path:"Payloads/PS5/b/ftpsrv.elf"}),RUN("alpha",{title:"Alpha"})];
OUT.rows=hubRunningRows(IT,"PS5",["kstuff"]).map(function(r){ return [r.k,r.name,r.ver]; });
OUT.none=hubRunningRows(IT,"PS5",["ftpsrv","kstuff","zeta","alpha"]).length;
OUT.nopin=hubRunningRows(IT,"PS5",[]).map(function(r){ return r.k; });
"""


def judge_running(o):
    return [
        (o["rows"] == [["alpha", "Alpha", ""], ["ftpsrv", "ftpsrv", "1.16.2"], ["zeta", "Zeta tool", ""]],
         "what runs here and is not pinned, by name with its version, once a key, in the panel's order", o["rows"]),
        ("kstuff" not in [r[0] for r in o["rows"]], "a pinned one is Quick launch's to say", o["rows"]),
        (not set(r[0] for r in o["rows"]) & {"ours", "helper", "ps4x", "stopped"},
         "never our own program, a helper, another platform's payload or one that is not running", o["rows"]),
        (o["none"] == 0 and "kstuff" in o["nopin"], "...and with Quick launch hidden (nothing pinned to it) every one is listed", [o["none"], o["nopin"]]),
    ]


P_RUNNING = [
    ("hubRunningRows", " || ks.some(function(y){ return pin.hasOwnProperty(y); })", ""),
    ("hubRunningRows", " || x.ours ||", " ||"),
    ("hubRunningRows", " || !phbWorks(x)) return;", ") return;"),
]

QUEUE = r"""
var TS=[
 {id:"1",name:"Leonida",state:"transferring",pct:63,console:"ps5-1",msg:"MSG-ENGLISH"},
 {id:"2",name:"Other",state:"transferring",pct:20,console:"ps5",msg:"MSG-ENGLISH"},
 {id:"3",name:"Riptide",state:"promoting",pct:-1,console:"ps5-1",lane:"console-local",msg:"MSG-ENGLISH"},
 {id:"4",name:"Owed both",state:"transferring",pct:10,lane:"fetch",done:1e6,total:1e7,phb:{targets:["ps5","ps5-1"]},msg:"MSG-ENGLISH"},
 {id:"5",name:"Owed other",state:"transferring",pct:10,lane:"fetch",phb:{targets:["ps5"]}},
 {id:"6",name:"Then mine",state:"queued",fetch:{then:{body:{console:"ps5-1"}}},msg:"MSG-ENGLISH"},
 {id:"7",name:"Then other",state:"queued",fetch:{then:{body:{console:"ps5"}}}},
 {id:"8",name:"PC download",state:"transferring",pct:5,lane:"fetch",done:5e5,total:1e7},
 {id:"9",name:"Done",state:"playable",pct:100,console:"ps5-1"},
 {id:"10",name:"Gone",state:"canceled",console:"ps5-1"},
 {id:"11",name:"Failed",state:"error",console:"ps5-1",fail_reason:"transfer_stalled",msg:"MSG-ENGLISH"},
 {id:"12",name:"Held",state:"held",console:"ps5-1",msg:"MSG-ENGLISH"},
 {id:"13",name:"All",state:"transferring",pct:30,console:"all"}];
var ids=["ps5-1","12d736d95e0a7c31"];
var w=hubWork(TS,ids,false,[]);
OUT.names=w.map(function(r){ return r.name; });
OUT.own=hubWork(TS,[],true,[]).map(function(r){ return r.name; });
OUT.extra=hubWork([],ids,false,[{state:"transferring",pct:-1,extra:true,name:"Receiving 2 files"},
                                {state:"transferring",pct:-1,extra:true,name:"Moving a game to another drive"}])
            .map(function(r){ return [r.name,r.pct,r.val,r.line]; });
/* EVERY LANE, ITS WORDS - from its state and figures, never its msg */
function W(tk,rate){ var r=hubRowOf(tk,rate||0); return [r.pct,r.val,r.line,r.cls]; }
OUT.lanes={
  pkg:W({state:"transferring",pct:45,lane:"install",total:9e9,msg:"MSG-ENGLISH"}),
  pkg90:W({state:"transferring",pct:90,lane:"install",total:9e9}),
  install:W({state:"promoting",pct:93,lane:"install",total:9e9,msg:"MSG-ENGLISH"}),
  pkgNoSize:W({state:"transferring",pct:30,lane:"install",total:0}),
  mount:W({state:"transferring",pct:33,lane:"mount",kind:"backup",total:99e9,msg:"MSG-ENGLISH"}),
  mount99:W({state:"transferring",pct:99,lane:"mount",kind:"backup",total:10e9}),
  mounting:W({state:"promoting",pct:99,lane:"mount",kind:"backup",total:99e9}),
  fetch:W({state:"transferring",pct:42,lane:"fetch",done:2.1e6,total:5e6,msg:"MSG-ENGLISH"}),
  fetchNoSize:W({state:"transferring",pct:0,lane:"fetch",done:3e6,total:0}),
  sending:W({state:"promoting",pct:99,lane:"fetch",done:5e6,total:5e6,msg:"MSG-ENGLISH"}),
  condl:W({state:"transferring",pct:30,lane:"console-fetch",done:3e6,total:1e7,msg:"MSG-ENGLISH"}),
  conunpack:W({state:"promoting",pct:100,lane:"console-fetch",done:1e7,total:1e7}),
  conlocal:W({state:"promoting",pct:-1,lane:"console-local",msg:"MSG-ENGLISH"}),
  ps4local:W({state:"transferring",pct:50,lane:"console-local",done:1.5e9,total:4e9}),
  peer:W({state:"transferring",pct:25,lane:"peer-copy",total:8e9}),
  submitting:W({state:"submitting",pct:0,lane:"install"}),
  queued:W({state:"queued",pct:0,msg:"MSG-ENGLISH"}),
  later:W({state:"held",waits:"console-off",pct:0}),
  look:W({state:"submitted",pct:0,msg:"MSG-ENGLISH"}),
  stalled:W({state:"error",fail_reason:"transfer_stalled",msg:"MSG-ENGLISH"}),
  unreach:W({state:"error",fail_reason:"console_unreachable"}),
  refused:W({state:"error",fail_reason:"bgft_failed"}),
  unconfirmed:W({state:"error",fail_reason:"install_unconfirmed"}),
  other:W({state:"error",fail_reason:"something_new"}),
  rate:W({state:"transferring",pct:45,lane:"install",total:9e9},50e6),
  rateDone:W({state:"transferring",pct:42,lane:"fetch",done:5e6,total:5e6},1e6),
  rateInstall:W({state:"promoting",pct:93,lane:"install",total:9e9},50e6),
  rateNoTotal:W({state:"transferring",pct:0,lane:"fetch",done:3e6,total:0},1e6),
  rateSlow:W({state:"transferring",pct:1,lane:"install",total:9e12},1),
  /* (4.0.4 fix) THE PC'S OWN FIRST STATES, AND NOTHING COUNTED YET: taken up, read through, and at 0% */
  claimed:W({state:"claimed",pct:0,lane:"install",total:5.1e9,msg:"MSG-ENGLISH"}),
  verifying:W({state:"verifying",pct:0,lane:"install",total:5.1e9,msg:"MSG-ENGLISH"}),
  zero:W({state:"transferring",pct:0,lane:"install",total:5.1e9}),
  zeroBack:W({state:"transferring",pct:0,lane:"mount",kind:"backup",total:99e9}),
  zeroDl:W({state:"transferring",pct:0,lane:"console-fetch",done:0,total:10e6})};
OUT.clamp=[hubRowOf({state:"transferring",pct:250}).pct,hubRowOf({state:"transferring",pct:"x"}).pct];
OUT.dur=[hubDur(40),hubDur(240),hubDur(4320),hubDur(7199),hubDur(0.2)];
/* THE SPEED: from what this page saw - two readings 2 s apart, nothing stale, a smaller number starts again */
var s=[], r=[];
r.push(hubRate(s,1e9,0));                 /* one reading */
r.push(hubRate(s,1e9+1e8,1000));          /* 1 s apart: no measure yet */
r.push(hubRate(s,1e9+3e8,3000));          /* 3 s: 100 MB/s */
r.push(hubRate(s,1e9+3e8,10000));         /* nothing new, still fresh */
r.push(hubRate(s,1e9+3e8,30000));         /* nothing new for 27 s: stale */
r.push(hubRate(s,5e8,31000));             /* a smaller number: started again */
OUT.rate=r; OUT.rateLen=s.length;
var st=[], q=[];
for(var i=0;i<=5;i++) q.push(hubRate(st,i*1e8,i*8000));   /* a package's steps, every 8 s */
q.push(hubRate(st,5e8,40000+18000));                      /* 18 s after the last step: still fresh */
OUT.steps=q;
var old=[]; hubRate(old,0,0); hubRate(old,1e8,30000); hubRate(old,2e8,61000); hubRate(old,3e8,95000);
OUT.window=old.map(function(x){ return x[0]; });
/* (4.0.4 fix) THE HUB OPENED PART WAY THROUGH A STEP: a 50 GB package at 50 MB/s - a step of 1/90 every 11.1 s - its figure
   written by the PC every 0.5 s and read by the page every 1.2 s, the first look 2.4 s before a step. The first reading is
   a number, not the moment it changed: no speed until two changes are seen, and then the true one (it read 154 MB/s). */
function mid(rate,lead){
  var tot=50e9, step=tot/90/rate*1000, t0=Math.round(20*step-lead), s=[], out=[], now, w, pct, f;
  for(now=t0;now<=t0+90000;now+=1200){
    w=Math.floor(now/500)*500; pct=Math.min(90,Math.floor((rate*w/1000)*90/tot));
    f=hubRowFacts({state:"transferring",lane:"install",pct:pct,total:tot});
    out.push([Math.round(now-t0),hubRate(s,f.done,now)/rate]);
  }
  return out;
}
OUT.mid50=mid(50e6,2400); OUT.mid20=mid(20e6,2600);
/* ...and a download whose bytes move every poll: two changes 1.2 s apart are still no measure */
var fs=[], fr=[]; for(var j=0;j<=4;j++) fr.push(hubRate(fs,j*1e6,j*1200));
OUT.fast=fr;
OUT.msgSeen=JSON.stringify([OUT.lanes,w,OUT.extra]).indexOf("MSG-ENGLISH")>=0;
"""


def judge_queue(o, en):
    n, la = o["names"], o["lanes"]
    st = lambda k: en.get(k)  # noqa: E731

    def has(line, *parts):
        return all(p in line for p in parts)
    return [
        ("Other" not in n and "Owed other" not in n and "Then other" not in n, "another console's row is not this one's", n),
        ("Owed both" in n and "Then mine" in n, "a delivery's targets, and what a fetch hands on, decide it", n),
        ("PC download" in n and "All" in n, "a row that names no console - this PC's own download - is shown, and so is one for all", n),
        ("Done" not in n and "Gone" not in n, "finished and cancelled rows are the queue's", n),
        (n.index("Held") > n.index("Leonida") and n[-1] == "Failed", "what moves comes first, then what waits, then what failed", n),
        ("Other" in o["own"] and "Done" not in o["own"], "on the console's own queue every row is its own", o["own"]),
        (o["msgSeen"] is False, "no row says the PC's own English (tk.msg) - every word is a translated key", o["msgSeen"]),
        (la["pkg"][:2] == [45, "45%"] and has(la["pkg"][2], st("hub_st_transfer"), "4.5 GB", "9.0 GB"),
         "a package on its way: its figure, and its bytes on its lane's scale (45 of 90 is half of it)", la["pkg"]),
        (has(la["pkg90"][2], "9.0 GB of 9.0 GB"), "...90 is every byte in", la["pkg90"]),
        (la["install"][:2] == [93, "93%"] and la["install"][2] == st("hub_st_install"), "...90-99 reads Installing, with no bytes", la["install"]),
        (la["pkgNoSize"][2] == st("hub_st_transfer"), "...a package whose size cannot be measured says only that it moves", la["pkgNoSize"]),
        (has(la["mount"][2], st("hub_st_transfer"), "33 GB", "99 GB"), "a backup on its way: its bytes on its 0-99 scale", la["mount"]),
        (has(la["mount99"][2], "10 GB of 10 GB"), "...99 is every byte of it in", la["mount99"]),
        (la["mounting"][2] == st("hub_st_finish"), "...and Finishing while the console mounts it", la["mounting"]),
        (has(la["fetch"][2], st("hub_st_download"), "2.1 MB", "5.0 MB"), "a PC's download: its own done of its total", la["fetch"]),
        (has(la["fetchNoSize"][2], st("hub_st_download"), "3.0 MB") and " of " not in la["fetchNoSize"][2],
         "...one that has not said its size: what has come down", la["fetchNoSize"]),
        (la["sending"][2] == st("hub_st_finish"), "...and Finishing once it is down and goes on", la["sending"]),
        (has(la["condl"][2], st("hub_st_download"), "3.0 MB of 10.0 MB"), "the console's own download: its done of its total", la["condl"]),
        (la["conunpack"][2] == st("hub_st_finish"), "...and Finishing while it unpacks and places it", la["conunpack"]),
        (la["conlocal"][:2] == [-1, ""] and la["conlocal"][2] == st("hub_st_install"),
         "the PS5's own install slot reports no figure: an indeterminate bar, Installing", la["conlocal"]),
        (has(la["ps4local"][2], st("hub_st_transfer"), "1.5 GB of 4.0 GB"), "the PS4's own install row: its own bytes, not its figure's", la["ps4local"]),
        (has(la["peer"][2], st("hub_st_transfer"), "2.0 GB", "8.0 GB"), "a copy from another PC: its bytes on 0-100", la["peer"]),
        (la["submitting"][0] == -1 and la["submitting"][2] == st("hub_st_start"), "handed over and not moving yet: Starting, indeterminate", la["submitting"]),
        (la["queued"] == [None, "", st("hub_st_wait"), "wait"] and la["later"] == [None, "", st("hub_st_later"), "wait"]
         and la["look"] == [None, "", st("hub_st_look"), "wait"],
         "what waits has no bar: waiting to start, waiting for its console, no word from the console since it was sent", [la["queued"], la["later"], la["look"]]),
        (la["stalled"] == [None, "", st("hub_why_stalled"), "err"] and la["unreach"][2] == st("hub_why_unreach")
         and la["refused"][2] == st("hub_why_refused") and la["unconfirmed"][2] == st("hub_why_unconfirmed")
         and la["other"][2] == st("hub_why_failed"),
         "a failure says why, in a few words", [la[k] for k in ("stalled", "unreach", "refused", "unconfirmed", "other")]),
        (has(la["rate"][2], "50 MB/s", en["hub_eta"].replace("{t}", "2 min")),
         "with a speed measured: the speed, and the time left of what is left (4.5 GB at 50 MB/s, a minute and a half: 2 min)", la["rate"]),
        ("/s" not in la["install"][2] and "/s" not in la["rateInstall"][2], "...never while it installs", la["rateInstall"]),
        (has(la["rateDone"][2], "1.0 MB/s") and en["hub_eta"].replace("{t}", "") not in la["rateDone"][2],
         "...and no time left for what has all its bytes", la["rateDone"]),
        (has(la["rateNoTotal"][2], "1.0 MB/s") and "left" not in la["rateNoTotal"][2], "...nor for a size not known", la["rateNoTotal"]),
        ("left" not in la["rateSlow"][2], "...nor a time beyond reason", la["rateSlow"]),
        ("/s" not in la["pkg"][2] and "left" not in la["pkg"][2], "with no speed measured neither is said", la["pkg"]),
        (o["extra"] == [["Receiving 2 files", -1, "", ""], ["Moving a game to another drive", -1, "", ""]],
         "what the console receives and what it moves are rows of their own, indeterminate", o["extra"]),
        (o["clamp"] == [100, 0], "a figure past 100 or none at all is clamped", o["clamp"]),
        (o["dur"] == ["40 s", "4 min", en["hub_dur_hm"].replace("{h}", "1").replace("{m}", "12"),
                      en["hub_dur_hm"].replace("{h}", "2").replace("{m}", "0"), "1 s"], "a time in the reader's words", o["dur"]),
        (o["rate"][:3] == [0, 0, 1e8],
         "the speed needs two changes seen 2 s apart - the first reading is no moment (100 MB/s from the 200 MB between 1 s and 3 s)", o["rate"]),
        (o["rate"][3] == 1e8 and o["rate"][4] == 0, "...a reading 7 s old still counts, 27 s with nothing new does not", o["rate"]),
        (o["rate"][5] == 0 and o["rateLen"] == 1, "...a smaller number starts the readings again", [o["rate"], o["rateLen"]]),
        (o["steps"][:2] == [0, 0] and all(abs(x - 12500000.0) < 1 for x in o["steps"][2:]),
         "a package's bytes in steps every 8 s: nothing from the first step (the reading before it is a number, not a moment), "
         "then a steady speed, fresh between them", o["steps"]),
        (o["window"] == [61000, 95000], "the readings are a minute long, two at least", o["window"]),
        (_mid_ok(o["mid50"], 20000) and _mid_ok(o["mid20"], 40000),
         "the Hub opened part way through a step (50 GB at 50 and at 20 MB/s): no speed from fewer than two changes seen, then "
         "the true one within 15% - never 154 MB/s - and never gone again", [_shown(o["mid50"]), _shown(o["mid20"])]),
        (o["fast"][:3] == [0, 0, 0] and abs(o["fast"][3] - 1e6 / 1.2) < 1,
         "...and two changes 1.2 s apart are no measure either: 2 s at least", o["fast"]),
        (la["claimed"] == [-1, "", st("hub_st_start"), ""] and la["verifying"] == [-1, "", st("tm_checking_integrity"), ""],
         "the PC's own first states: taken up is Starting, read through is Checking integrity - indeterminate, never Transferring",
         [la["claimed"], la["verifying"]]),
        (la["zero"][2] == st("hub_st_transfer") + " \u00b7 5.1 GB" and la["zeroBack"][2] == st("hub_st_transfer") + " \u00b7 99 GB"
         and la["zeroDl"][2] == st("hub_st_download") + " \u00b7 10.0 MB",
         "...and with nothing counted yet, only its size - never \"1 KB of 5.1 GB\"", [la["zero"], la["zeroBack"], la["zeroDl"]]),
    ]


def _shown(rows):
    """(when, how far off) of the first speed said, and the worst after it."""
    s = [r for r in rows if r[1] > 0]
    return (s[0][0], round(min(r[1] for r in s), 2), round(max(r[1] for r in s), 2)) if s else None


def _mid_ok(rows, by):
    s = [r for r in rows if r[1] > 0]
    return (bool(s) and s[0][0] <= by and all(0.85 <= r[1] <= 1.15 for r in s)
            and all(r[1] > 0 for r in rows if r[0] >= s[0][0]))


P_QUEUE = [
    ("hubRowMine", "  return ids.indexOf(c)>=0;\n", "  return true;\n"),
    ("hubRowMine", "if(!c && (p.targets instanceof Array) && p.targets.length){", "if(false){"),
    ("hubRowMine", "  if(!c && th && typeof th===\"object\" && th.body && th.body.console) c=String(th.body.console);\n", ""),
    ("hubRowFacts", 'scale=back?99:(lane==="install")?90:100;', "scale=back?99:100;"),
    ("hubRowFacts", 'scale=back?99:(lane==="install")?90:100;', 'scale=(lane==="install")?90:100;'),
    ("hubRowFacts", '  if(st==="promoting") return {phase:(dl || back)?"finish":"install", done:0, total:0};\n', ""),
    ("hubRowFacts", '  if(done>0 && total>0) return {phase:dl?"download":"transfer", done:Math.min(done,total), total:total};\n', ""),
    ("hubRowOf", "  if(WORD[p]) w.push(t(WORD[p]));", "  if(WORD[p]) w.push(tk.msg||t(WORD[p]));"),
    ("hubRowOf", '(p==="start" || p==="check" || p==="busy" || (Number(tk.pct)||0)<0)?-1:', '(p==="start" || p==="check" || p==="busy")?-1:'),
    # (4.0.4 fix) the PC's own first states, and nothing counted yet
    ("hubRowFacts", ' || st==="claimed") return {phase:"start"', ') return {phase:"start"'),
    ("hubRowFacts", '  if(st==="verifying") return {phase:"check", done:0, total:0};\n', ""),
    ("hubRowOf", "(f.done>0)?tsub(", "(true)?tsub("),
    ("hubRowOf", '  if(p==="look" || p==="wait" || p==="later") return', '  if(p==="wait" || p==="later") return'),
    ("hubRowOf", "  rate=mov?(Number(rate)||0):0;", "  rate=Number(rate)||0;"),
    ("hubRowOf", "    if(eta>=1 && eta<360000) w.push(", "    if(eta>=0) w.push("),
    ("hubRate", "  if(now-b[0]>Math.max(20000,2*gap)) return 0;\n", ""),
    ("hubRate", "  if(b[0]-a[0]<2000 || b[1]<=a[1]) return 0;", "  if(b[1]<=a[1]) return 0;"),
    ("hubRate", "  if(s.length && done<s[s.length-1][1]) s.length=0;\n", ""),
    # (4.0.4 fix) the first reading kept as a moment: never dropped, or never marked
    ("hubRate", "  if(s[s.length-1][1]!==done){ if(s[0][2]) s.length=0; s.push([now,done]); }\n",
     "  if(s[s.length-1][1]!==done) s.push([now,done]);\n"),
    ("hubRate", "  if(!s.length){ s.push([now,done,1]); return 0; }\n", "  if(!s.length){ s.push([now,done]); return 0; }\n"),
    ("hubWork", 'return !!tk && tk.state!=="playable" && ', "return !!tk && "),
    ("hubWhy", '  if(/stalled/.test(r)) return t("hub_why_stalled");\n', ""),
]

# ---- (4.0.4) the Hub shut and opened again while a package moves: every opening reads the speed afresh ----
REOPEN_FNS = HUB_FNS + ["hubCid", "hubFleet", "hubSelf", "hubIds", "hubSmall", "hubOpen", "_showHub", "hubWorkPaint",
                        "hubWorkHtml", "hubMore", "hubHtml"]
REOPEN_PRE = r"""
var document={hidden:false, activeElement:null, body:null};
var location={hostname:"127.0.0.1", hash:"", host:"127.0.0.1"};
var MOB={on:false}, _openers={};
/* (what opening and shutting the Hub does besides - its poll, its D-pad, its pages - is not what this is about) */
function cmClose(){} function hubPaint(){} function hubFocusFirst(){} function hubTick(){} function hubPhbAlign(){}
function hubEditShow(){} function hubPickShow(){} function _focusBack(){}
"""
REOPEN = r"""
/* A 50 GB package at a steady 50 MB/s - a step of 1/90 every 11.1 s, its figure written by the PC every 0.5 s - the queue read
   every 1.2 s and drawn into the Hub while it is open (renderQueue's hubWorkPaint; shut, nothing is drawn). Open 2.4 s before
   a step for 30 s, shut for about two minutes, opened again 2.4 s before a step. */
var B={id:"ps5-1",name:"PS5 2",platform:"ps5",console_id:"bbb",ip:"10.0.0.102",online:true,fw:"14.42"};
state.consoles=[B]; state.consoleById={"ps5-1":B}; state.console="ps5-1"; API=PC; state.onConsole=false; PROFILE.onConsole=false;
DOM["#hub"]=new FakeEl("div","modal"); DOM["#hubW_transfersB"]=new FakeEl("div","");
var RATE=50e6, TOT=50e9, STEP=TOT/90/RATE*1000, T0=Math.round(20*STEP-2400), BASE=NOW, t, k, back;
/* one answer of the queue at `ms`: what the transfers widget then says - its speed as a share of the true one, 0 for none */
function look(ms){
  var w=Math.floor(ms/500)*500, pct=Math.min(90,Math.floor((RATE*w/1000)*90/TOT)), h, m;
  NOW=BASE+ms;
  state.serverTasks=[{id:"big",name:"Big Game",state:"transferring",lane:"install",console:"ps5-1",pct:pct,total:TOT}];
  if(HUB.open) hubWorkPaint();
  h=DOM["#hubW_transfersB"].innerHTML; m=/([0-9.]+) (MB|GB)\/s/.exec(h);
  return m?parseFloat(m[1])*((m[2]==="GB")?1e9:1e6)/RATE:0;
}
OUT.first=[]; OUT.again=[]; OUT.shown=[];
hubOpen(); for(t=T0;t<T0+30000;t+=1200) OUT.first.push([Math.round(t-T0),look(t)]);
_showHub(false); OUT.shut=HUB.open;
back=T0+Math.round(11*STEP);
for(;t<back;t+=1200) look(t);
hubOpen(); for(k=0;k<60;k++,t+=1200) OUT.again.push([Math.round(t-back),look(t)]);
/* ...and, the Hub open, the widget hidden on the edit page for about two minutes and shown again there, 2.4 s before a step */
hubLayoutSave(hubLayoutSet(hubLayoutGet(),"transfers","on",false));
back=T0+Math.round(31*STEP);
for(;t<back;t+=1200) look(t);
hubLayoutSave(hubLayoutSet(hubLayoutGet(),"transfers","on",true));
for(k=0;k<60;k++,t+=1200) OUT.shown.push([Math.round(t-back),look(t)]);
"""


def judge_reopen(o):
    s = [r for r in o["again"] if r[1] > 0]
    s2 = [r for r in o["shown"] if r[1] > 0]
    return [
        (_mid_ok(o["first"], 20000), "opened part way through a step: no speed before two changes are seen, then the true one "
         "within 15%", _shown(o["first"])),
        (o["shut"] is False and bool(s) and s[0][0] >= 12000 and _mid_ok(o["again"], 20000),
         "shut, and opened again two minutes later part way through a step: no speed before two changes are seen after it "
         "opened, then the true one within 15% - what it read before it shut is not the start (231 MB/s, then 77, 66, 62)",
         _shown(o["again"])),
        (bool(s2) and s2[0][0] >= 12000 and _mid_ok(o["shown"], 20000),
         "...and the widget hidden on the edit page and shown again two minutes later: the same - its readings start afresh",
         _shown(o["shown"])),
    ]


P_REOPEN = [
    ("hubOpen", "  HUB.rate={};\n", ""),
    ("hubWorkPaint", '"transfers")){ HUB.rate={}; return; }', '"transfers")) return;'),
]

MISC = r"""
OUT.drv=hubDrives([{id:"internal",label:"Internal SSD",free:30e9,total:100e9,detected:true},{id:"ext0",label:"Ext0",detected:false},
  {id:"ext1",label:"Ext1",free:5e9,total:50e9,detected:false},{id:"usb0",label:"USB0",free:null,total:9e9},
  {id:"usb1",label:"USB1",free:2e12,total:1e12}]);
OUT.pc=[
 hubPcState({api:null}),
 hubPcState({api:"",served:false,pc:{name:"DESK",version:"4.0.3",lan_ip:"10.0.0.76"}}),
 hubPcState({api:"http://pc",served:true,adopted:true,pc:{name:"DESK",version:"4.0.3",lan_ip:"10.0.0.76"}}),
 hubPcState({api:"",served:true,adopted:false,lost:true}),
 hubPcState({api:"",served:true,adopted:false,unreach:"http://10.0.0.76:8710",pcs:[{url:"http://10.0.0.76:8710",name:"DESK",ver:"4.0.3"}]}),
 hubPcState({api:"",served:true,adopted:false,unreach:"http://10.0.0.77:8710"}),
 hubPcState({api:"",served:true,adopted:false,pcs:[{url:"http://10.0.0.76:8710",name:"DESK"}]}),
 hubPcState({api:"",served:false,lost:true,pc:{name:"DESK"}})];
var F=[{id:"ps5",ip:"10.0.0.102",console_id:"25301f11020487ef",online:true},{id:"ps5-1",ip:"10.0.0.120",console_id:"12d736d95e0a7c31",online:true}];
OUT.served=[ (hubRowOfServed(F,"12d736d95e0a7c31","10.0.0.102")||{}).id, (hubRowOfServed(F,"","10.0.0.120")||{}).id,
             (hubRowOfServed(F,"ffff","10.0.0.9")||{}).id||null, (hubRowOfServed(F,"","")||{}).id||null ];
var seen={};
OUT.on=[hubOnNow({id:"x",online:null},seen),hubOnNow({id:"x",online:true},seen),hubOnNow({id:"x",online:null},seen),
        hubOnNow({id:"x",online:false},seen),hubOnNow({id:"x",online:null},seen),hubOnNow(null,seen)];
var s2={};
function C(r){ var c=hubConRow(r,s2); return [c.on,c.name,c.facts,c.state]; }
OUT.con=[C({id:"a",name:"PS5",ip:"10.0.0.80",fw:"13.60",fw_fresh:true,online:true,seen_s:2}),
         C({id:"b",name:"PS5 2",ip:"10.0.0.102",fw:"13.60",fw_fresh:false,online:false,seen_s:300}),
         C({id:"c",name:"PS4",ip:"10.0.0.86",fw:"",online:null}),
         C({id:"d",name:"",ip:"10.0.0.9",fw:"12.70",online:false})];
/* (4.0.4 fix) THE GAMES, AS A PRESS OF THE WIDGET SHOWS THEM: what the library calls installed and the game updates waiting -
   its own rule on every platform with no search (stateOf) - for two PS5s, where this console's own count was a number its
   press never showed; and a file waiting for its game is no game */
state.installed=new Set();
var G=[{name:"One",title_id:"PPSA1",on_console:true,installed_on:["ps5-1"],installed_version:"01.000",updates:[{version:"01.002"}]},
       {name:"Two",title_id:"PPSA2",on_console:true,installed_on:["ps5"],installed_version:"01.000",updates:[{version:"01.002"}]},
       {name:"Three",title_id:"PPSA3",on_console:true,installed_on:["ps5-1","ps5"],installed_version:"01.002",
        console_state:{"ps5-1":{version:"01.002"},"ps5":{version:"01.002"}},updates:[{version:"01.002"}]},
       {name:"Four",title_id:"PPSA4",on_console:false,installed_on:[],updates:[]},
       {name:"Five",title_id:"PPSA6",on_console:true,installed_on:["ps5"],installed_version:"01.000",updates:[]},
       {name:"Patch alone",title_id:"PPSA5",update_only:true,base:[],on_console:false,installed_on:["ps5-1"]}];
OUT.games=[hubGameCounts(G),hubGameCounts([G[0],G[3],G[5]]),hubGameCounts([G[5]]),hubGameCounts(null)];
/* ...exactly what the library then shows: its own visibleGames, with Installed and with Updates, on every platform and no search */
state.consoles=[{id:"ps5",platform:"ps5"},{id:"ps5-1",platform:"ps5"},{id:"ps4",platform:"ps4"}];
state.games=G; state.plat="all"; state.search=""; state.sort="name";
state.filter="installed"; var li=visibleGames().map(function(g){ return g.name; });
state.filter="updates"; var lu=visibleGames().map(function(g){ return g.name; });
OUT.lib={inst:li, upd:lu};
"""


def judge_misc(o):
    d, pc, c = o["drv"], o["pc"], o["con"]
    return [
        ([x["id"] for x in d] == ["internal", "usb1"], "drives: only what is plugged in and measured", d),
        (d[0]["pct"] == 70 and d[0]["used"] == 70e9 and d[1]["free"] == 1e12 and d[1]["pct"] == 0,
         "drives: the used share is worked out, and a free figure past the total is clamped", d),
        (pc[0]["k"] == "none", "the PC: no server at all is no PC", pc[0]),
        (pc[1] == {"k": "ok", "name": "DESK", "ver": "4.0.3", "ip": "10.0.0.76"}, "the PC: a PC's own page is connected, with its name, version and address", pc[1]),
        (pc[2]["k"] == "ok", "the PC: a console's page that adopted a PC is connected", pc[2]),
        (pc[3]["k"] == "lost", "the PC: one that stopped answering says so", pc[3]),
        (pc[4] == {"k": "unreach", "name": "DESK", "ver": "4.0.3", "ip": "10.0.0.76"}, "the PC: one that announces itself is named", pc[4]),
        (pc[5]["k"] == "unreach" and pc[5]["name"] == "10.0.0.77", "the PC: ...or, unnamed, by its address", pc[5]),
        (pc[6]["k"] == "none", "the PC: one the console has only heard of is never connected", pc[6]),
        (pc[7]["k"] == "lost" and pc[7]["name"] == "DESK", "the PC: a PC's page whose PC stopped answering says so", pc[7]),
        (o["served"][0] == "ps5-1", "this console: found by its console_id, before an address another row holds", o["served"]),
        (o["served"][1] == "ps5-1" and o["served"][2] is None and o["served"][3] is None, "...by its address when it names none, and by nothing else", o["served"]),
        (o["on"] == [None, True, True, False, False, None], "a console still being asked about is never offline - it keeps what it last said", o["on"]),
        (c[0] == [True, "PS5", "13.60 \u00b7 10.0.0.80", ""], "another console: its firmware as heard in this boot, its address, nothing more while it answers", c[0]),
        (c[1][2].startswith("was 13.60") and c[1][3] == "offline \u00b7 answered 5 min ago",
         "...a firmware it did not say in this boot is said as such, and an offline one says when it last answered", c[1]),
        (c[2] == [None, "PS4", "10.0.0.86", "Checking\u2026"], "...one still being asked about says so, never offline", c[2]),
        (c[3] == [False, "d", "12.70 \u00b7 10.0.0.9", "offline"], "...and one never heard from is offline with no time", c[3]),
        (o["games"][0] == {"inst": 4, "upd": 2},
         "games: what the library calls installed and the game updates waiting - by its own rule, with two PS5s every console's",
         o["games"]),
        (o["games"][0] == {"inst": len(o["lib"]["inst"]), "upd": len(o["lib"]["upd"])},
         "...exactly what a press then shows: the library's own Installed and Updates (visibleGames), every platform, no search",
         [o["games"][0], o["lib"]]),
        (o["games"][1] == {"inst": 1, "upd": 1} and o["games"][2] == {"inst": 0, "upd": 0}, "...a file waiting for its game is no game", o["games"]),
        (o["games"][3] == {"inst": 0, "upd": 0}, "...no library, nothing", o["games"]),
    ]


P_MISC = [
    ("hubDrives", "d.detected!==false && ", ""),
    ("hubPcState", "  if(!o.served || o.adopted) return", "  if(true) return"),
    ("hubPcState", '  if(o.lost) return {k:"lost", name:String(pc.name||""), ver:"", ip:""};\n', ""),
    ("hubPcState", '    for(i=0;i<(o.pcs||[]).length;i++) if(o.pcs[i] && String(o.pcs[i].url||"")===u) hit=o.pcs[i];\n', ""),
    ("hubRowOfServed", "  if(cid) for(", "  if(false) for("),
    ("hubOnNow", "return (seen && id && seen.hasOwnProperty(id))?seen[id]:null;", "return false;"),
    ("hubConRow", '(r.fw_fresh===false)?tsub("hub_fw_was",{fw:fw}):fw', "fw"),
    ("hubConRow", '((r && typeof r.seen_s==="number")?" \\u00b7 "+tsub("hub_seen",{t:hubDur(r.seen_s)}):"")', '""'),
    ("hubConRow", "  else if(on!==true) st=t(\"hub_checking\");\n", ""),
    # (4.0.4 fix) this console's own count again (a number its press never showed); every installed one an update
    ("hubGameCounts", "    st=stateOf(g);\n", '    st=stateOfOn(g,"ps5-1");\n'),
    ("hubGameCounts", '    if(st==="upd") o.upd++;\n', "    o.upd++;\n"),
]

# ---- which console: the page's own, or the one that served it ----
TARGET = r"""
fleet([A,B,F4]); PCLANE();
var cid=[];
state.console="ps5-1"; cid.push(hubCid());
state.console="all"; A.online=false; B.online=true; cid.push(hubCid());
B.online=null; cid.push(hubCid());
state.console="gone"; A.online=true; B.online=true; cid.push(hubCid());
OUT.cid=cid;
state.console="ps5-1";
var al=[];
PHB.console="ps5"; al.push(hubPhbAligned());
PHB.console="ps5-1"; al.push(hubPhbAligned());
PROFILE.onConsole=true; PROFILE.platform="ps5"; PHB.servedCid="bbb"; state.onConsole=true; PHB.console="bbb"; PHB.cid="bbb";
al.push(hubPhbAligned());
state.onConsole=false; HUB.self={ok:true,on_console:true,console_id:"bbb",lan_ip:"10.0.0.102",fw:"14.42"}; HUB.selfOk=true;
PHB.console=""; PHB.cid=""; al.push(hubPhbAligned());
PHB.console="ps5-1"; PHB.cid="bbb"; al.push(hubPhbAligned());
PHB.console="ps5"; PHB.cid="aaa"; al.push(hubPhbAligned());
PHB.console="ps5-1"; PHB.cid="aaa"; al.push(hubPhbAligned());
PHB.cid=""; PHB.console="ps5-1"; al.push(hubPhbAligned());
PHB.console="ps5"; al.push(hubPhbAligned());
fleet([A]); HUB.self={ok:true,on_console:true,console_id:"bbb",lan_ip:"10.0.0.150"}; PHB.console="ps5";
al.push(hubPhbAligned());
fleet([A,B,F4]); HUB.self={ok:true,on_console:true,console_id:"bbb",lan_ip:"10.0.0.102"};
PHB.pcCantReach=true; PHB.console="bbb"; PHB.cid="aaa"; al.push(hubPhbAligned());
OUT.al=al;
"""


def judge_target(o):
    c, a = o["cid"], o["al"]
    return [
        (c[0] == "ps5-1", "on a PC's page it is the console the page is about (the header's)", c),
        (c[1] == "ps5-1", "...none picked: the only console that answers, not the first", c),
        (c[2] == "ps5" and c[3] == "ps5", "...else the first", c),
        (a[0] is False and a[1] is True, "a PC's page: the panel's answer counts only when it is about that console", a),
        (a[2] is True, "the tile's page on the console's own lane: only that console to ask", a),
        (a[3] is True and a[4] is True, "through a PC: before an answer (asked by its id), and an answer naming its console_id", a),
        (a[5] is False and a[6] is False, "...an answer naming another console_id is another console's, whatever the PC's id", a),
        (a[7] is True and a[8] is False, "...an older PC names none: the PC's own id for this console decides", a),
        (a[9] is True, "...and with no row for this console, the answer to the ask by its id stands", a),
        (a[10] is True, "...and while the PC cannot reach it, the panel asks the console itself", a),
    ]


P_TARGET = [
    ("hubCid", '  if(c && c!=="all" && state.consoleById && state.consoleById[c]) return c;\n', ""),
    ("hubCid", '  if(on.length===1) return String(on[0].id||"");\n', ""),
    ("hubPhbAligned", '  return String(PHB.console||"")===hubCid();\n', "  return true;\n"),
    ("hubPhbAligned", "    if(PHB.servedCid && PHB.cid) return PHB.cid===PHB.servedCid;\n", ""),
    ("hubPhbAligned", "    return !me || String(PHB.console)===me;\n", "    return false;\n"),
    ("hubPhbAligned", "    if(!PHB.console) return true;", "    if(false) return true;"),
]

# ---- a load still on its way for another console, a PC that keeps answering about another one, and a press meanwhile ----
RACE = r"""
fleet([A,B]); PCLANE(); PHB.fw="14.42"; state.console="ps5-1";
var D=deferred(), WRONG=false;
NET=function(u){
  if(/\/api\/payloads\?console=ps5(&|$)/.test(u)) return D.p;
  if(/\/api\/payloads\?console=ps5-1(&|$)/.test(u))
    return WRONG?{ok:true,api:2,console:"ps5",console_id:"aaa",platform:"PS5",console_fw:"13.60",sig:"w"+FETCHES.length,
                  items:[P("on-a",{con:{answered:true,held:true,running:true,pb:null,pm:null,gh:null}})]}
                :{ok:true,api:2,console:"ps5-1",console_id:"bbb",platform:"PS5",console_fw:"14.42",sig:"s2",items:[P("on-b")]};
  if(u.indexOf("/api/payloads/run")>=0) return {ok:true,ran:"x.elf"};
  return {ok:true};
};
function asked(){ return urls(function(f){ return f.url.indexOf("/api/payloads?")>=0; }).map(function(u){ return u.replace(PC,""); }); }
function favs(){ return DOM["#hubFavs"].children.map(function(c){
  var m=c.querySelector(".m"), n=c.querySelector(".n");
  return [c.getAttribute("data-k")||c.id, c.className, m?m.textContent:"", n?n.textContent:""]; }); }
DOM["#hubFavs"]=new FakeEl("div",""); DOM["#hubFavNote"]=new FakeEl("div","");
localStorage.setItem("pms.fav.v1",JSON.stringify({PS5:["on-a","on-b"]}));
PHB.console="ps5"; phbLoad(); await settle();
HUB.open=true;
OUT.before=hubPhbAligned();
hubPhbAlign(true);
OUT.reset={console:PHB.console, items:PHB.items.length};
await settle(); OUT.reset.asked=asked();
D.res({ok:true,api:2,console:"ps5",console_id:"aaa",platform:"PS5",console_fw:"13.60",sig:"s1",items:[P("on-a")]});
await settle(); await advance(50);
hubFavPaint();
OUT.land={console:PHB.console, items:PHB.items.map(function(x){ return x.id; }), aligned:hubPhbAligned(), press:phbPressConsole(), favs:favs()};
/* A PC THAT ANSWERS ABOUT ANOTHER CONSOLE WHEN ASKED ABOUT THIS ONE: asked again once in 15 s; nothing of its answer is
   drawn or pressed as this console's - and a press meanwhile is kept, said on its tile, and said again when nothing came */
FETCHES=[]; WRONG=true; HUB.alignTo=null; PHB.console="ps5";
hubPhbAlign(false); await settle(); await advance(50);
var n1=asked().length;
await advance(3000); hubPhbAlign(false); await settle(); await advance(50);
var n2=asked().length;
hubFavPaint(); var f2=favs();
var fb=DOM["#hubFavs"].children[0];
TOASTS=[]; hubFavPress(fb); await settle(); await advance(200);
var pend=favs(), pp=posts().length, held=!!HUB.pend;
await advance(16000); hubPhbAlign(false); await settle(); await advance(600);
OUT.wrong={n1:n1, n2:n2, n3:asked().length, favs:f2, posts:pp, pend:pend, held:held, after:posts().length,
           toasts:TOASTS.map(function(x){ return x[0]; }), gone:!HUB.pend, note:DOM["#hubFavNote"].textContent};
/* ...and when this console's own answer comes in, the press waiting for it is made once - for this console */
WRONG=false; FETCHES=[]; TOASTS=[]; HUB.alignTo=null; PHB.console="ps5";
hubFavPress(DOM["#hubFavs"].children[1]); var p0=posts().length;
hubPhbAlign(false); await settle(); await advance(100);
hubPendRun(); await settle(); await advance(400);
OUT.made={before:p0, posts:posts(), pend:!!HUB.pend};
"""


def judge_race(o, en):
    r, la, w, m = o["reset"], o["land"], o["wrong"], o["made"]
    return [
        (o["before"] is False and r["console"] == "ps5-1" and r["items"] == 0 and "/api/payloads?console=ps5-1" in r["asked"],
         "the Hub points the panel at its console at once and asks for it - a load in flight for the other PS5 does not hold it", r),
        (la["console"] == "ps5-1" and la["items"] == ["on-b"] and la["aligned"] is True and la["press"] == "ps5-1",
         "...and that load, landing later, is retired: the tiles, the firmware and every press stay this console's", la),
        ([x[0] for x in la["favs"]] == ["on-a", "on-b", "hubFavAdd"] and la["favs"][0][1] == "hubfavb dim" and la["favs"][1][1] == "hubfavb",
         "...so Quick launch shows this console's facts: the payload it holds, and the one it does not as not here", la["favs"]),
        (w["n1"] == 1 and w["n2"] == 1 and w["n3"] == 2, "a PC that answers about another console is asked again once in 15 s, not every round", w),
        ([x[0] for x in w["favs"]] == ["on-a", "on-b", "hubFavAdd"] and all(x[1] == "hubfavb wait" and x[2] == en.get("hub_checking") for x in w["favs"][:2]),
         "...its answer is not drawn: the tiles stay, with no facts, checking", w["favs"]),
        (w["posts"] == 0 and w["held"] is True and w["pend"][0][1] == "hubfavb busy" and w["pend"][0][2] == en.get("hub_fav_wait"),
         "...a press on one sends nothing - it is kept, and its tile says it starts when this console answers", w),
        (w["after"] == 0 and w["gone"] is True and any(en.get("hub_fav_late").split(":")[1].strip()[:25] in x for x in w["toasts"]),
         "...and when no answer about this console came in 15 s it is let go, and said - never silently dropped", w),
        (m["before"] == 0 and m["pend"] is False and m["posts"] == [["/api/payloads/run", "on-b", "ps5-1", 0, 1]],
         "...and a press that waited is made once its console's answer is in - once, for this console", m),
    ]


P_RACE = [
    ("hubPhbAlign", "  if(PHB.loadP && !reset){", "  if(PHB.loadP){"),
    ("hubPhbAlign", "    PHB.console=me;\n", ""),
    ("hubPhbAlign", "    if(!first && HUB.alignTo===me && Date.now()-(HUB.alignAt||0)<15000) return;\n", ""),
    ("hubFavPaint", "  read=!!(plat && hubPhbAligned() && (PHB.items||[]).length);", "  read=!!(plat && (PHB.items||[]).length);"),
    ("hubFavPress", "  if(!hubPhbAligned() || !(PHB.items||[]).length){", "  if(!(PHB.items||[]).length){"),
    ("hubFavPress", "    HUB.pend={k:k, at:Date.now(), until:Date.now()+15000};\n", ""),
    ("hubPendRun", "  if(b) hubFavPress(b);", "  b=null;"),
    ("hubPendRun", '    toast(tsub("hub_fav_late",{name:nm}),"warn");', '    (function(){})(tsub("hub_fav_late",{name:nm}),"warn");'),
]

# ---- the updates count: once for this console, through a PC - the tile's page adopts its PC after the Hub opened ----
UPS_COMMON = r"""
fleet([A,B]);
PROFILE.onConsole=true; PROFILE.consoleApi=""; PROFILE.platform="ps5"; PHB.servedCid="bbb";
API=""; API_ORIGIN=""; state.onConsole=true; phbLaneReset();
var UPS={ok:true,per_console:true,console:"ps5-1",console_id:"bbb",
         items:[{id:"a",platform:"PS5",title:"A",have:"1",tag:"v2",newer:true},{id:"b",platform:"PS5",title:"B",have:"1",tag:"v2",newer:true}]};
var DROP=false, CON=null;
/* (Running now hidden and nothing pinned: only the count itself reads this console's payloads here) */
hubLayoutSave(hubLayoutSet(hubLayoutDefault(),"running","on",false));
NET=function(u){
  if(u.indexOf(PC)!==0){
    if(u.indexOf("payloads-catalog.json")>=0) return {items:[]};
    if(u.indexOf("/api/payloads/updates")>=0) return {};
    if(u.indexOf("/api/payloads")>=0) return CON?CON.p:{ok:false};
    if(u.indexOf("/api/health")>=0) return {ok:true,on_console:true,console_id:"bbb",lan_ip:"10.0.0.102",fw:"14.42",version:"4.0.3"};
    return {};
  }
  var p=u.slice(PC.length);
  if(p.indexOf("/api/payloads/updates")===0) return DROP?{ok:true,per_console:false,console:"ps5",items:[]}:UPS;
  if(p.indexOf("/api/payloads")===0) return {ok:true,api:2,console:"ps5-1",console_id:"bbb",platform:"PS5",console_fw:"14.42",sig:"s1",items:[P("a"),P("b")]};
  if(p.indexOf("/api/consoles")===0) return {consoles:[A,B]};
  if(p.indexOf("/api/network")===0) return {this_pc:{name:"DESK",lan_ip:"10.0.0.76",version:"4.0.3"}};
  return {};
};
function ups(){ return urls(function(f){ return f.url.indexOf("/api/payloads/updates")>=0; }).map(function(u){ return u.replace(PC,""); }); }
async function round(){ await advance(3000); hubTick(false); await settle(); await advance(200); }
var NEWS=tsub("phb_upd",{n:2});
function news(){ return TOASTS.filter(function(x){ return String(x[0]).indexOf(NEWS)>=0; }).length; }
"""

UPS_A = UPS_COMMON + r"""
HUB.open=true; HUB.upsKey="";
hubPhbAlign(true); hubTick(true); await settle(); await advance(200);
OUT.con={ups:ups(), due:hubUpsDue(), count:hubUpsCount()};
API=PC; state.onConsole=false; phbLaneReset();
await round();
OUT.adopted={ups:ups(), count:hubUpsCount(), news:news(), console:PHB.console, upsFor:PHB.upsFor};
FETCHES=[]; await round(); await round();
OUT.later={ups:ups().length, count:hubUpsCount()};
var keep=PHB.upsFor; PHB.upsFor="ps5"; OUT.other=hubUpsCount(); PHB.upsFor=keep;
FETCHES=[]; DROP=true; HUB.upsKey=""; phbUpsNotChecked();
for(var i=0;i<4;i++) await round();
var d1=ups().length;
await advance(31000); await round();
OUT.drop={d1:d1, d2:ups().length};
"""


def judge_ups_a(o):
    c, a, la, d = o["con"], o["adopted"], o["later"], o["drop"]
    return [
        (c["ups"] == [] and c["due"] is False and c["count"] == 0,
         "on the console's own lane the Hub starts no check (a sweep there is up to sixteen asks on its one request loop)", c),
        (a["count"] == 2 and a["ups"] == ["/api/payloads/updates?console=ps5-1"] and a["console"] == "ps5-1" and a["upsFor"] == "ps5-1",
         "once the page has adopted its PC, the Updates button counts this console's updates - checked once, after its tiles", a),
        (a["news"] == 0, "...and the Hub's own check is no toast over Quick launch: the button says it", a),
        (la["ups"] == 0 and la["count"] == 2, "...later rounds ask nothing more", la),
        (o["other"] == 0, "rows about another console count nothing", o["other"]),
        (d["d1"] == 2 and d["d2"] == 4, "an answer about no console is asked again once in PHB_AUTO_MS, not every round", d),
    ]


P_UPS_A = [
    ("hubTick", " ||\n     hubUpsDue())) hubPhbAlign(false);", ")) hubPhbAlign(false);"),
    ("hubPhbAlign", "hubPaint(); hubUpsAsk(); }", "hubPaint(); }"),
    ("phbUpsTake", "else if(news && PHB.quietGen!==PHB.checkGen) toast(", "else if(news) toast("),
    ("hubUpsCount", "  if(!!(PHB.console||PHB.servedCid) && !PHB.upsPcOnly && PHB.upsFor!==PHB.console) return 0;\n", ""),
    ("hubUpsDue", "state.onConsole===true || PHB.onConsole || ", ""),
    ("hubUpsDue", "  return !(HUB.upsKey===hubUpsKey() && Date.now()-(HUB.upsAt||0)<PHB_AUTO_MS);\n", "  return true;\n"),
]

UPS_B = UPS_COMMON + r"""
CON=deferred();
HUB.open=true; HUB.upsKey="";
hubPhbAlign(true); hubTick(true); await settle();
API=PC; state.onConsole=false; phbLaneReset();
CON.res({ok:false}); await settle(); await advance(200);
OUT.early={ups:ups(), count:hubUpsCount()};
await round();
OUT.after={ups:ups(), count:hubUpsCount(), console:PHB.console};
"""


def judge_ups_b(o):
    e, a = o["early"], o["after"]
    return [
        (e["ups"] == [] and e["count"] == 0, "a load the adoption of the PC overtook starts no check", e),
        (a["count"] == 2 and a["ups"] == ["/api/payloads/updates?console=ps5-1"] and a["console"] == "ps5-1",
         "...the next round reads the PC's tiles and counts this console's updates", a),
    ]


P_UPS_B = [
    ("hubUpsAsk", " || !PHB.fullAt) return;", ") return;"),
]

# ---- the feeds: no round while hidden, one round at a time, none once shut; Running now reads the payloads ----
TICK = r"""
fleet([A,B]); PCLANE(); state.console="ps5-1";
var D=deferred(), SLOW=false;
NET=function(u){
  if(u.indexOf("/api/consoles")>=0) return SLOW?D.p:{consoles:[A,B]};
  if(u.indexOf("/api/payloads/updates")>=0) return {ok:true,per_console:true,console:"ps5-1",console_id:"bbb",items:[]};
  if(u.indexOf("/api/payloads")>=0) return {ok:true,api:2,console:"ps5-1",console_id:"bbb",platform:"PS5",console_fw:"14.42",sig:"s",items:[P("a")]};
  return {ok:true};
};
function pl(){ return urls(function(f){ return f.url.indexOf("/api/payloads?")>=0; }).length; }
HUB.open=true; HUB.busy=false; HUB.tick=0;
document.hidden=true; FETCHES=[]; var q0=POLLQ; hubTick(false); await settle(); await advance(50);
OUT.hidden={asks:FETCHES.length, polls:POLLQ-q0, tick:HUB.tick};
FETCHES=[]; hubTick(true); await settle(); await advance(200);
OUT.first={asks:FETCHES.length};
document.hidden=false;
SLOW=true; HUB.tick=0; FETCHES=[]; q0=POLLQ;
hubTick(false); await settle(); var a1=FETCHES.length, p1=POLLQ-q0;
await advance(3000); hubTick(false); await settle(); var a2=FETCHES.length, p2=POLLQ-q0;
D.res({consoles:[A,B]}); await settle(); await advance(50);
await advance(3000); hubTick(false); await settle(); var p3=POLLQ-q0;
OUT.busy={a1:a1, a2:a2, polls:[p1,p2,p3], busyAfter:HUB.busy};
SLOW=false;
/* NOTHING PINNED: Running now still reads this console's payloads every round - and with it hidden, nothing does */
LS={}; HUB.layout=null; HUB.busy=false; HUB.upsKey="x"; HUB.upsAt=Date.now(); PHB.lastAutoCheck=Date.now(); PHB.upsFor="ps5-1";
FETCHES=[]; await advance(3000); hubTick(false); await settle(); await advance(200);
await advance(3000); hubTick(false); await settle(); await advance(200);
OUT.running=pl();
hubLayoutSave(hubLayoutSet(hubLayoutDefault(),"running","on",false));
FETCHES=[]; await advance(3000); hubTick(false); await settle(); await advance(200);
await advance(3000); hubTick(false); await settle(); await advance(200);
OUT.noRunning=pl();
HUB.open=false; FETCHES=[]; q0=POLLQ; hubTick(false); hubTick(true); await settle();
OUT.shut={asks:FETCHES.length, polls:POLLQ-q0};
"""


def judge_tick(o):
    h, b, s = o["hidden"], o["busy"], o["shut"]
    return [
        (h == {"asks": 0, "polls": 0, "tick": 0}, "no round while the page is hidden", h),
        (o["first"]["asks"] > 0, "...but the first round of an opening runs", o["first"]),
        (b["a1"] > 0 and b["a2"] == b["a1"] and b["polls"] == [1, 1, 2],
         "one round at a time: a round still waiting for an answer is not joined by another", b),
        (o["running"] >= 2, "with nothing pinned, Running now still reads this console's payloads every round", o["running"]),
        (o["noRunning"] == 0, "...and with it hidden and nothing pinned, nothing does", o["noRunning"]),
        (s == {"asks": 0, "polls": 0}, "none once it is shut", s),
    ]


P_TICK = [
    ("hubTick", "  if(!HUB.open || (document.hidden && !first)) return;\n", "  if(!HUB.open) return;\n"),
    ("hubTick", "  if(HUB.busy && !first) return;", "  if(false) return;"),
    ("hubTick", '(hubLayoutOn(lay,"running") || ', "(false || "),
]

# ---- a pinned payload's press: its tile's own, starting until it runs ----
PRESS = r"""
fleet([A,B]); PCLANE(); PHB.console="ps5-1"; PHB.fw="14.42"; state.console="ps5-1";
var RUN_N=0, REFUSE=false, RUNNING_AFTER=false;
function ROWS(){ return [P("a",{con:{answered:true,held:true,running:RUNNING_AFTER,pb:null,pm:null,gh:null}}),
                         P("r",{con:{answered:true,held:true,running:true,pb:null,pm:null,gh:null}}),P("w"),
                         P("n",{confirm_note:"It takes the console away for a minute."})]; }
PHB.items=ROWS(); PHB.items.forEach(function(x){ x._k=x.id+"|"+x.path; });
PHB.busy={}; PHB.busy["w|Payloads/PS5/w.elf"]="Working";
NET=function(u){
  if(u.indexOf("/api/payloads/run")>=0){ RUN_N++; return REFUSE?{ok:false,error:"conflict"}:{ok:true,ran:"x.elf"}; }
  if(u.indexOf("/api/payloads/updates")>=0) return {ok:true,per_console:true,console:"ps5-1",console_id:"bbb",items:[]};
  if(u.indexOf("/api/payloads?")>=0) return {ok:true,api:2,console:"ps5-1",console_id:"bbb",platform:"PS5",console_fw:"14.42",sig:"s"+FETCHES.length,items:ROWS()};
  return {ok:true};
};
DOM["#hubFavs"]=new FakeEl("div",""); DOM["#hubFavNote"]=new FakeEl("div","");
localStorage.setItem("pms.fav.v1",JSON.stringify({PS5:["a","r","w","n"]}));
function btn(k){ var b=new FakeEl("button","hubfavb"); b.setAttribute("data-k",k); return b; }
function word(k){ var bs=DOM["#hubFavs"].children, i; for(i=0;i<bs.length;i++) if(bs[i].getAttribute("data-k")===k)
  return [bs[i].className, bs[i].querySelector(".m").textContent]; return null; }
function off(k){ var bs=DOM["#hubFavs"].children, i; for(i=0;i<bs.length;i++) if(bs[i].getAttribute("data-k")===k)
  return bs[i].getAttribute("aria-disabled"); return null; }
HUB.open=true;
FETCHES=[]; hubFavPress(btn("w")); await settle(); await advance(100); OUT.busy=posts();
/* ONE PRESS RUNS IT - and it reads Starting, not Not running, until the console's facts say it runs */
FETCHES=[]; hubFavPress(btn("a")); await settle(); await advance(100); OUT.run=posts();
hubFavPaint(); OUT.w1=word("a");
await advance(3000); hubFavPaint(); OUT.w2=word("a");
/* (4.0.4 fix) ...and while it reads Starting a press is no press - one sent a second run at once - nor offered as one */
FETCHES=[]; hubFavPress(btn("a")); await settle(); await advance(100); hubFavPaint();
OUT.startPress={posts:posts(), off:off("a"), w:word("a")};
RUNNING_AFTER=true; PHB.sig=""; phbLoad(true); await settle(); await advance(50); hubFavPaint(); OUT.w3=word("a"); OUT.startGone=!HUB.start;
/* ...or for 10 s at most */
RUNNING_AFTER=false; PHB.sig=""; phbLoad(true); await settle(); await advance(50);
FETCHES=[]; hubFavPress(btn("a")); await settle(); await advance(100); hubFavPaint(); var t1=word("a");
await advance(10500); hubFavPaint(); OUT.cap=[t1,word("a")];
/* ...and not at all after a refusal: its toast says why, the tile says what is so */
REFUSE=true; FETCHES=[]; TOASTS=[]; hubFavPress(btn("a")); await settle(); await advance(100); hubFavPaint();
OUT.refused={w:word("a"), toasts:TOASTS.length, last:PHB.lastDo};
REFUSE=false;
FETCHES=[]; hubFavPress(btn("r")); await settle(); await advance(100); OUT.r1={posts:posts(), again:!!HUB.again};
FETCHES=[]; await advance(300); hubFavPress(btn("r")); await settle(); OUT.r2=posts();
FETCHES=[]; await advance(900); hubFavPress(btn("r")); await settle(); await advance(100); OUT.r3=posts();
FETCHES=[]; TOASTS=[]; hubFavPress(btn("n")); await settle(); await advance(100);
OUT.q1={posts:posts(), toasts:TOASTS.map(function(x){ return x[0]; }), asks:PHB.choice==="n|Payloads/PS5/n.elf"};
FETCHES=[]; await advance(900); hubFavPress(btn("n")); await settle(); await advance(100); OUT.q2=posts();
"""


def judge_press(o, en):
    run = "/api/payloads/run"
    start, stopped, running = en.get("hub_st_start"), en.get("phb_stopped"), en.get("phb_running")
    return [
        (o["busy"] == [], "a press of one at work on a press already is no press", o["busy"]),
        (o["run"] == [[run, "a", "ps5-1", 0, 1]], "one press runs a payload that is not at work - for this console", o["run"]),
        (o["w1"] == ["hubfavb busy", start] and o["w2"] == ["hubfavb busy", start],
         "...and it reads Starting - never Not running - while the console's facts do not say it runs yet", [o["w1"], o["w2"]]),
        (o["startPress"]["posts"] == [] and o["startPress"]["off"] == "true" and o["startPress"]["w"] == ["hubfavb busy", start],
         "...and while it reads Starting a press is no press - not a second run at once - and its tile says it cannot be pressed",
         o["startPress"]),
        (o["w3"] == ["hubfavb on", running] and o["startGone"] is True, "...until they do", o["w3"]),
        (o["cap"][0] == ["hubfavb busy", start] and o["cap"][1] == ["hubfavb", stopped], "...or for ten seconds at most", o["cap"]),
        (o["refused"]["w"] == ["hubfavb", stopped] and o["refused"]["toasts"] >= 1 and (o["refused"]["last"] or {}).get("ok") is False,
         "...and a refused press is not Starting at all: its toast says why (phbDo says how it ended)", o["refused"]),
        (o["r1"]["posts"] == [] and o["r1"]["again"] is True, "one at work is not started again by one press: it asks for a second", o["r1"]),
        (o["r2"] == [], "...the second half of a double press is no second press", o["r2"]),
        (o["r3"] == [[run, "r", "ps5-1", 1, 1]], "...a second press starts it again", o["r3"]),
        (o["q1"]["posts"] == [] and "It takes the console away for a minute." in o["q1"]["toasts"] and o["q1"]["asks"] is True,
         "an item with a warning of its own asks first, as its tile does", o["q1"]),
        (o["q2"] == [[run, "n", "ps5-1", 1, 1]], "...and the next press is its yes", o["q2"]),
    ]


P_PRESS = [
    ("hubFavPress", "  if(phbBusyOf(it)) return;", "  if(false) return;"),
    ("hubFavPress", "  if(phbWorks(it)){", "  if(false){"),
    ("hubFavPress", "    if(phbSoon(ag.at)) return;\n", ""),
    ("hubFavPress", "  if(q){ phbYes(it,px,q); hubStarted(k,it); hubBusySoon(); return; }\n", ""),
    ("hubStarted", "if(phbBusyOf(it)) HUB.start=", "if(false) HUB.start="),
    ("hubStarting", "  if(now-st.end>=10000){ HUB.start=null; return false; }\n", ""),
    ("hubStarting", "  if(it && ld && ld.k===it._k && ld.at>=st.at && ld.ok===false){ HUB.start=null; return false; }\n", ""),
    ("phbDo", "    PHB.lastDo={k:it._k, ok:okAns, at:Date.now()};\n", ""),
    # (4.0.4 fix) a press while it is Starting runs it again; its tile is offered as pressable
    ("hubFavPress", "  if(hubStarting({k:k, it:it})) return;\n", ""),
    ("hubFavTile", 'off=(busy||pend||starting)?"true":"false";', 'off=(busy||pend)?"true":"false";'),
]

# ---- (4.0.4 fix) a press kept while this console is read, and Customize opened meanwhile ----
PEND_EDIT = r"""
fleet([A,B]); PCLANE(); PHB.fw="14.42"; state.console="ps5-1";
var D=deferred(), D2=null;
NET=function(u){
  if(/\/api\/payloads\?console=ps5-1(&|$)/.test(u)) return D2?D2.p:D.p;
  if(u.indexOf("/api/payloads/run")>=0) return {ok:true,ran:"a.elf"};
  return {ok:true};
};
DOM["#hubFavs"]=new FakeEl("div",""); DOM["#hubFavNote"]=new FakeEl("div","");
localStorage.setItem("pms.fav.v1",JSON.stringify({PS5:["a"]}));
var LATE=t("hub_fav_late").split(":")[1].replace(/^\s+/,"").slice(0,25);
function late(){ return TOASTS.filter(function(x){ return String(x[0]).indexOf(LATE)>=0; }).length; }
HUB.open=true; PHB.console="ps5-1"; PHB.items=[];
hubFavPaint();
/* a press before this console's payloads are read: kept */
FETCHES=[]; TOASTS=[]; hubFavPress(DOM["#hubFavs"].children[0]); await settle(); await advance(50);
OUT.kept=!!HUB.pend;
/* ...Customize opened meanwhile, and the console's answer in while the edit page is up: nothing pressed under it */
HUB.edit=true;
D.res({ok:true,api:2,console:"ps5-1",console_id:"bbb",platform:"PS5",console_fw:"14.42",sig:"s1",items:[P("a")]});
await settle(); await advance(100); hubPendRun(); await settle();
OUT.during={pend:!!HUB.pend, posts:posts().length};
/* ...the page up for 20 s: the press is kept, never said late */
for(var i=0;i<40;i++){ await advance(500); hubPendRun(); }
OUT.long={pend:!!HUB.pend, posts:posts().length, late:late()};
/* ...Done: it is made, once, for this console */
HUB.edit=false; hubPendRun(); await settle(); await advance(200); hubPendRun(); await settle();
OUT.done={pend:!!HUB.pend, posts:posts(), late:late()};
/* AND WITH NO ANSWER AT ALL while the edit page is up: let go after 15 s, and said */
FETCHES=[]; TOASTS=[]; D2=deferred(); PHB.items=[]; PHB.sig=""; HUB.alignTo=null; HUB.start=null; PHB.loadP=null;
hubFavPaint(); hubFavPress(DOM["#hubFavs"].children[0]); await settle(); await advance(50);
HUB.edit=true; var kept2=!!HUB.pend;
for(var j=0;j<34;j++){ await advance(500); hubPendRun(); }
OUT.none={kept:kept2, pend:!!HUB.pend, posts:posts().length, late:late()};
"""


def judge_pend_edit(o):
    d = o["done"]
    return [
        (o["kept"] is True, "a press before this console's payloads are read is kept", o["kept"]),
        (o["during"] == {"pend": True, "posts": 0},
         "...an answer that comes in while the edit page is up keeps it - nothing can be pressed under that page", o["during"]),
        (o["long"] == {"pend": True, "posts": 0, "late": 0}, "...for as long as the page is up, and it is never said late", o["long"]),
        (d["pend"] is False and d["posts"] == [["/api/payloads/run", "a", "ps5-1", 0, 1]] and d["late"] == 0,
         "...and as the page closes it is made, once, for this console (it was taken and dropped: nothing ran, nothing said)", d),
        (o["none"] == {"kept": True, "pend": False, "posts": 0, "late": 1},
         "with no answer at all it is let go after 15 s and said - the edit page or not", o["none"]),
    ]


P_PEND_EDIT = [
    ("hubPendRun", "  if(ready && HUB.edit){ p.until=Math.max(p.until,Date.now()+15000); return; }\n", ""),
    ("hubPendRun", "  if(ready && HUB.edit){ p.until=Math.max(p.until,Date.now()+15000); return; }\n",
     "  if(ready && HUB.edit) return;\n"),
]

# ---- (4.0.4 fix) the picker Settings opened, and a press that takes the Hub's place (mobGo) - each half on its own ----
PICKBACK_PRE = r"""
var DISMISS=0; function dismissPanel(){ DISMISS++; }
function hubPickShow(){} function hubEditShow(){} function _showHub(){ HUB.open=false; }
"""
PICKBACK = r"""
/* Done or Back on the picker Settings opened: one step more, out of the Hub and back to Settings */
state.panelStack=["settings","hub","hubpick"]; HUB.pickBack=true; HUB.closeAll=false; DISMISS=0;
closeTopPanel(); await advance(10);
OUT.done={dismiss:DISMISS, pickBack:HUB.pickBack};
/* Close on a picker opened in the Hub: one step more, out of the Hub */
state.panelStack=["hub","hubpick"]; HUB.pickBack=false; HUB.closeAll=true; DISMISS=0;
closeTopPanel(); await advance(10);
OUT.close={dismiss:DISMISS, closeAll:HUB.closeAll};
/* a press that took the Hub's place before that step ran - the panel it opened on top, or Settings' list: no step, which
   closed that one */
state.panelStack=["settings","hub","hubpick"]; HUB.pickBack=true; DISMISS=0;
closeTopPanel(); state.panelStack=["phb"]; await advance(10);
OUT.taken={dismiss:DISMISS};
state.panelStack=["settings","setsec","hub","hubpick"]; HUB.pickBack=true; DISMISS=0;
closeTopPanel(); state.panelStack=["settings"]; await advance(10);
OUT.list={dismiss:DISMISS};
"""


def judge_pickback(o):
    return [
        (o["done"] == {"dismiss": 1, "pickBack": False}, "Done on the picker Settings opened goes on back to Settings", o["done"]),
        (o["close"] == {"dismiss": 1, "closeAll": False}, "Close on a picker opened in the Hub goes on out of the Hub", o["close"]),
        (o["taken"] == {"dismiss": 0} and o["list"] == {"dismiss": 0},
         "...but not once a press took the Hub's place: it closed what had just opened, or Settings itself", [o["taken"], o["list"]]),
    ]


P_PICKBACK = [
    ("closeTopPanel", 'setTimeout(function(){ if(state.panelStack[state.panelStack.length-1]==="hub") dismissPanel(); },0);',
     "setTimeout(dismissPanel,0);"),
]

MOBGO_PRE = r"""
var LOG=[], DOCK_PINNED=false, _panelSwap=false, _panelSkip=false;
var document={documentElement:{classList:{contains:function(){ return false; }}}};
var history={state:null, go:function(n){ LOG.push("go "+n); }, back:function(){}};
function dockHide(){} function dockShow(){} function sendOpen(){ state.panelStack.push("send"); }
/* what was set as each page of the Hub closed - and whether a press the Hub kept was still there to be made (hubPendRun) */
function closeTopPanel(){ var n=state.panelStack.pop(); if(n==="hubpick"||n==="hubedit") LOG.push(n+(HUB.pickBack?" back":"")+(HUB.closeAll?" all":"")+(HUB.pend?" pend":"")); return n; }
"""
MOBGO = r"""
DOM["#openPHB"]={click:function(){ state.panelStack.push("phb"); }};
DOM["#openSettings"]={click:function(){ state.panelStack.push("settings"); }};
function go(stack,where,back,all,pend){ LOG=[]; state.panelStack=stack.slice(); history.state={pms:stack[stack.length-1]};
  HUB.pickBack=back; HUB.closeAll=all; HUB.pend=pend?{k:"a", at:NOW, until:NOW+15000}:null; mobGo(where,null);
  return {log:LOG.filter(function(x){ return x.indexOf("hub")===0; }), stack:state.panelStack.slice()}; }
/* the Updates button (hubGo) and the phone's tabs, on the picker Settings opened; the tab bar on the edit page as Close went */
OUT.upd=go(["settings","hub","hubpick"],"phb",true,false);
OUT.set=go(["settings","setsec","hub","hubpick"],"settings",true,false);
OUT.send=go(["settings","setsec","hub","hubpick"],"send",true,false);
OUT.edit=go(["hub","hubedit"],"phb",false,true);
/* (4.0.4) the tab bar on the edit page with a press kept for this console's answer: the page, closing, made it on the way out */
OUT.pend=go(["hub","hubedit"],"phb",false,false,true);
"""


def judge_mobgo(o):
    return [
        (o["upd"] == {"log": ["hubpick"], "stack": ["phb"]} and o["send"] == {"log": ["hubpick"], "stack": ["send"]},
         "a press that takes the Hub's place closes its picker with no step of its own back to Settings: the panel it opens stays",
         [o["upd"], o["send"]]),
        (o["set"] == {"log": ["hubpick"], "stack": ["settings"]}, "...and the phone's Settings tab goes back to Settings' list", o["set"]),
        (o["edit"] == {"log": ["hubedit"], "stack": ["phb"]}, "...and the edit page's way out of the Hub is not taken either", o["edit"]),
        (o["pend"] == {"log": ["hubedit"], "stack": ["phb"]},
         "...nor is a press the Hub kept made as its edit page closes on the way out: it goes with the Hub", o["pend"]),
    ]


P_MOBGO = [
    ("mobGo", "  try{ HUB.pickBack=false; HUB.closeAll=false; }catch(x){}\n", ""),
    # (4.0.4) the press the Hub kept, not dropped as a tab takes its place
    ("mobGo", "  try{ HUB.pend=null; }catch(x){}\n", ""),
]

# ---- the picker: what can start here, then the pinned ones that cannot, drawn ----
PICK = r"""
fleet([A,B]); PCLANE(); PHB.console="ps5-1"; PHB.fw="14.42"; state.console="ps5-1";
PHB.items=[P("a"),P("b",{fw_range:"-13.60"}),P("c")];
localStorage.setItem("pms.fav.v1",JSON.stringify({PS5:["a","b","zz"]}));
DOM["#hubPicks"]=new FakeEl("div",""); DOM["#hubPickNote"]=new FakeEl("span","");
DOM["#hubFavs"]=new FakeEl("div",""); DOM["#hubFavNote"]=new FakeEl("div","");
var box=DOM["#hubPicks"];
function rows(){ return box.children.map(function(c){ var m=c.querySelector(".m");
  return [c.getAttribute("data-k"), c.className, c.getAttribute("aria-pressed"), m?m.textContent:""]; }); }
hubPickPaint(hubSelf());
OUT.pick=rows(); OUT.note=DOM["#hubPickNote"].textContent;
PHB.console="ps5"; hubPickPaint(hubSelf());
OUT.other=rows().map(function(r){ return r[0]; }); OUT.noteOther=DOM["#hubPickNote"].textContent;
PHB.console="ps5-1"; hubPickPaint(hubSelf());
hubPickToggle(box.children.filter(function(c){ return c.getAttribute("data-k")==="c"; })[0]);
OUT.after=JSON.parse(LS["pms.fav.v1"]);
"""


def judge_pick(o, en):
    st = en.get("hub_fav_stale")
    return [
        (o["pick"] == [["a", "hubpickb", "true", ""], ["c", "hubpickb", "false", ""],
                       ["b", "hubpickb stale", "true", st], ["zz", "hubpickb stale", "true", st]],
         "the picker draws what can start here, then each pinned one that cannot - with its word, so its place can be freed", o["pick"]),
        (o["note"] == en.get("hub_fav_pick"), "...under the picker's own sentence", o["note"]),
        (o["other"] == [] and o["noteOther"] == en.get("hub_fav_loading"),
         "on another console's answer it lists nothing and waits for this console's", [o["other"], o["noteOther"]]),
        (o["after"] == {"PS5": ["a", "b", "zz", "c"], "PS4": []}, "a press pins one at the end", o["after"]),
    ]


P_PICK = [
    ("hubPickPaint", "    stale.forEach(function(key){ add(key,true); });\n", ""),
    ("hubPickPaint", "  list=(s.plat && al)?", "  list=(s.plat)?"),
    ("hubPickPaint", "  stale=al?hubPickStale(keys,list):[];", "  stale=hubPickStale(keys,list);"),
]

# ---- the D-pad, as the pinned payloads come and go ----
FOCUS = r"""
fleet([A,B]); PCLANE(); PHB.console="ps5-1"; PHB.fw="14.42"; state.console="ps5-1";
DOM["#hubFavs"]=new FakeEl("div",""); DOM["#hubFavNote"]=new FakeEl("div","");
var GEAR=new FakeEl("button",""); GEAR.id="hubGear"; DOM["#hubGear"]=GEAR;
localStorage.setItem("pms.fav.v1",JSON.stringify({PS5:["a","b"]}));
function ITEMS(){ return [P("a"),P("b")]; }
function fk(){ var a=document.activeElement; return a?(a.getAttribute("data-k")||a.id||"?"):""; }
function key(k){ return DOM["#hubFavs"].children.filter(function(c){ return c.getAttribute("data-k")===k; })[0]; }
DOM["#hubFavs"].querySelector=function(sel){ var c=this.children.filter(function(x){ return !!x.getAttribute("data-k"); }); return c[0]||null; };
HUB.open=true;
/* THE OPEN: nothing of this console is read yet - the tiles are there already, and the D-pad on the first */
PHB.items=[]; hubFavPaint(); hubFocusFirst(); OUT.start=fk(); var el0=document.activeElement;
await advance(1000); PHB.items=ITEMS(); hubFavPaint(); OUT.open=[fk(), document.activeElement===el0];
/* THE PAGE ADOPTS ITS PC: its lane starts with none until the PC's first answer - the D-pad stays on the same tile */
key("b").focus(); var elb=document.activeElement; PHB.items=[]; hubFavPaint(); OUT.gone=[fk(), document.activeElement===elb];
await advance(2500); PHB.items=ITEMS(); hubFavPaint(); OUT.back=[fk(), document.activeElement===elb];
/* ...a pin taken out elsewhere rebuilds the row: the D-pad stays on its key */
key("b").focus(); localStorage.setItem("pms.fav.v1",JSON.stringify({PS5:["b"]})); hubFavPaint(); OUT.rebuilt=fk();
/* ...and the one it was on gone: on Add */
localStorage.setItem("pms.fav.v1",JSON.stringify({PS5:["a"]})); hubFavPaint(); OUT.goneKey=fk();
"""


def judge_focus(o):
    return [
        (o["start"] == "a" and o["open"] == ["a", True], "at the open the D-pad is on the first pinned payload at once, and stays on it as they are read", [o["start"], o["open"]]),
        (o["gone"] == ["b", True] and o["back"] == ["b", True],
         "when the page's adoption of its PC takes the facts away for a moment, the tile - and the D-pad on it - stays", [o["gone"], o["back"]]),
        (o["rebuilt"] == "b", "a row rebuilt keeps the D-pad on its key", o["rebuilt"]),
        (o["goneKey"] == "hubFavAdd", "...and when that key went, on Add", o["goneKey"]),
    ]


P_FOCUS = [
    ("hubFocusFirst", 'b=f.querySelector("button[data-k]")||$("#hubFavAdd");', 'b=$("#hubFavAdd");'),
    ("hubFavPaint", "    if(fk) phbFocusOn(to||b);\n", ""),
]


# =================================================================================================
# 2. THE WIRING
# =================================================================================================
def phone_block(src):
    out, at, key = [], 0, "@media (max-width:640px){"
    while True:
        i = src.find(key, at)
        if i < 0:
            break
        depth, j = 0, i + len(key) - 1
        while j < len(src):
            depth += {"{": 1, "}": -1}.get(src[j], 0)
            if depth == 0:
                break
            j += 1
        out.append(src[i:j + 1])
        at = j + 1
    return "\n".join(out)


def hub_css(src):
    a = src.find("/* ======================= MUTANT HUB (4.0.4")
    b = src.find("</style>", a)
    return src[a:b] if a >= 0 and b > a else ""


def hub_markup(src):
    m = re.search(r'\n<div class="modal" id="hub" .*?\n</div>\n', src, re.S)
    return m.group(0) if m else ""


def iife_with(page, needle):
    """The source of the (function(){ ... })() block that holds `needle` - Settings > Mutant Hub's controls are given their
    handlers in one, which no function name reaches - or "" when there is none."""
    i = page.js.find(needle)
    if i < 0:
        return ""
    a = page.js.rfind("(function(){", 0, i)
    if a < 0:
        return ""
    e = page._span(page.code.index("{", a))
    return page.js[a:e + 1] if e > i else ""


def wiring(html):
    """[(ok, what, why)] for the parts a node run cannot see."""
    page = L.Page(html)
    out = []
    mk = hub_markup(html)
    head = re.search(r'<div class="hubhead">(.*?)\n    </div>', mk, re.S)
    hh = head.group(1) if head else ""
    hdr = re.search(r"\n<header>(.*?)\n</header>", html, re.S)
    out.append((bool(hdr) and 'id="openHub"' in hdr.group(1) and 'data-i18n-aria="hub_title"' in hdr.group(1),
                "the header carries the Hub's button, named in every language", ""))
    out.append((re.search(r"#openHub\{order:\d+\}", phone_block(html)) is not None,
                "...placed by the phone layout (a header child with no order jumps to the front)", ""))
    # A1: our real logo, then the title; on the right Customize, Updates right before the X, the X
    ids = re.findall(r'<(?:button|img)[^>]*?\bid="([^"]+)"', hh)
    out.append((bool(re.search(r'<img class="hublogo" src="assets/favicon.png"', hh)) and "<svg" not in hh.split("<h2")[0],
                "the title bar's mark is our own icon (assets/favicon.png), not a glyph", hh[:200]))
    out.append((ids[-3:] == ["hubGear", "hubUpd", "closeHub"] and "hubEditDone" in ids,
                "...and its last three are Customize, the Updates button right before the X, and the X", ids))
    out.append(('id="hubUpdN"' in hh and 'data-i18n="phb_updates"' in hh, "...the Updates button says Updates, with its count", ""))
    # A2: no chip row, no footer, no Open the shop, no auto-open switch; the dead state is gone
    gone = [x for x in ('id="hubStat"', "hubchip", 'id="hubFoot"', 'id="hubShop"', "hub_open_shop", 'id="swHubAuto"',
                        "hubAutoRow", "pms.hub.auto", "hubTileHost", "HUB_AUTO_KEY", "hubAutoPref", "hubStatPaint")
            if x in html]
    out.append((not gone, "no chip row, no footer, no Open the shop, no auto-open switch - and pms.hub.auto, hubTileHost gone", gone))
    out.append(('id="hubQueue"' in mk and 'id="hubPhb"' in mk and mk.count('class="hlink"') == 2,
                "the Queue and All payloads are small links in the title rows of their own widgets", ""))
    # A3: one registry, the cards, Settings' list
    reg = re.findall(r'\{id:"([a-z]+)",t:"', page.var("HUB_W"))
    cards = re.findall(r'class="hubcard[^"]*" id="hubW_([a-z]+)" data-w="\1"', mk)
    out.append((reg == cards == ["console", "storage", "transfers", "launch", "running", "network", "games"],
                "the registry and the cards name the same seven widgets, in the same order", [reg, cards]))
    con = page.fn("hubConsoleHtml")
    out.append((con.count("s.ip") == 3 and "http://" not in con and "hubhint" not in html,
                "the console's address is drawn once - ip:port - never again as a hint", ""))
    ctp = page.fn("closeTopPanel")
    out.append(('name==="hub"' in ctp and "_showHub(false)" in ctp, "closeTopPanel closes the Hub - so Back, Circle and Escape do", ""))
    out.append(('name==="hubpick"' in ctp and "hubPickShow(false)" in ctp and "HUB.pickBack" in ctp, "...and its picker, back to Settings when Settings asked", ""))
    out.append(('name==="hubedit"' in ctp and "hubEditShow(false)" in ctp, "...and its edit page", ""))
    op = page.fn("hubOpen")
    out.append(('pushPanel("hub")' in op and "setInterval(" in op and ",3000)" in op, "it is a panel of the stack, and polls every 3 s while open", ""))
    out.append(('pushPanel("hubedit")' in page.fn("hubEditShow"), "the edit page is a history entry of its own", ""))
    sh = page.fn("_showHub")
    out.append(("clearInterval(HUB.timer)" in sh and "HUB.open=false" in sh and "hubEditShow(false,true)" in sh,
                "...and the poll stops when it shuts, the edit page with it", ""))
    out.append(("hubAutoMaybe()" in page.fn("boot") and "hubStartPref()" in page.fn("hubAutoMaybe"),
                "the boot asks whether it opens - by Settings' switch on this device", ""))
    fp = page.fn("hubFavPress")
    out.append(("phbVerb(it,px,\"run\",false)" in fp and "phbVerb(it,px,\"run\",true)" in fp and "phbYes(it,px,q)" in fp
                and "apiAt(" not in fp and "api(" not in fp.replace("phbVerb(", "").replace("phbYes(", ""),
                "a favourite's press is its tile's own press - every guard and question - and never a request of its own", ""))
    rq = page.fn("renderQueue")
    out.append(("try{ if(HUB.open) hubWorkPaint(); }catch(_h){}" in rq, "the queue's every answer draws the Hub's transfers (renderQueue)", ""))
    out.append(("PHB.lastDo={k:it._k, ok:okAns, at:Date.now()};" in page.fn("phbDo"), "phbDo says how a press ended (the Hub's Starting)", ""))
    tick = page.fn("hubTick")

    def nocom(x):
        return re.sub(r"/\*.*?\*/", "", x, flags=re.S)
    out.append(('"/api/consoles"' in tick and "console_list" not in nocom(tick) and "console_list" not in nocom(page.fn("hubSelf"))
                and "console_list" not in nocom(page.fn("hubFleet")),
                "the other consoles come from the PC's /api/consoles, never from health's console_list", ""))
    out.append(('row("hub",t("hub_title")' in page.fn("mobMoreOpen"), "the phone's ... menu opens it", ""))
    css = hub_css(html)
    out.append((re.search(r"\.ps4 #hub \.hubsheet,\.ps4 #hub \.hubcard\{animation:none\}", css) is not None,
                "on the PS4 nothing in it animates", ""))
    out.append((bool(css) and "backdrop-filter" not in css, "nothing in it is ever blurred", ""))
    out.append(("#hub .hubcard.w2{grid-column:span 2}" in css and "html.pmob #hub .hubcard.w2{grid-column:auto}" in css,
                "a wide widget takes two columns - and on a phone the one there is", ""))
    out.append((page.fn("pollQueue").count("return api(") == 1, "pollQueue hands back its request, so the Hub draws once the rows are in", ""))
    # A7: Settings' tenth section
    navs = re.findall(r'class="snav" data-sec="([a-z]+)"', html)
    secs = re.findall(r'<section class="setsec" id="sec-([a-z]+)" data-sec="\1"', html)
    js_secs = re.findall(r'"([a-z]+)"', (re.search(r"var SET_SECS=\[([^\]]*)\]", html) or re.search("()", "")).group(1))
    out.append((len(navs) == 10 and navs == secs == js_secs and "hub" in navs and 'id="sumHub"' in html,
                "Settings has ten sections - Mutant Hub among them, with its summary - in the list, the pages and SET_SECS", navs))
    sec = html[html.find('<section class="setsec" id="sec-hub"'):]
    sec = sec[:sec.find("</section>")]
    # (4.0.4 fix) what SAVES is the handlers each control is given - read them, not only the functions they call (the check
    # read setPaintHub, hubLayoutSave and hubStartSet alone, and both handlers made to call setSave left it green)
    hand = iife_with(page, 'sw=$("#swHubStart")')
    hubset = (page.fn("setPaintHub") + page.fn("hubLayoutSave") + page.fn("hubStartSet") + page.fn("hubLayoutReset")
              + page.fn("hubOpenPicker") + hand)
    out.append((all(x in hand for x in ("list.onclick=", "sw.onclick=", "rs.onclick=", "pk.onclick=")),
                "...the handlers of its list, its start switch, Reset and the picker are where this check reads them", hand[:120]))
    out.append((bool(sec) and "pcset" not in sec and "setSave(" not in hubset and "/api/config" not in hubset and 'id="swHubStart"' in sec
                and 'role="switch"' in sec and 'id="setHubList"' in sec and 'id="setHubPick"' in sec and 'id="setHubReset"' in sec,
                "...this device's own: never .pcset, never setSave - it works on a page a console serves", ""))
    out.append(('else if(sec==="hub") setPaintHub();' in page.fn("setLoadSec") and "setPaintHub();" in page.fn("setPaintAll")
                and '"#sumHub"' in page.fn("setPaintSummaries"), "...drawn when Settings opens or the section is shown, and summed up in the list", ""))
    return out


P_WIRING = [
    ("  #openHub{order:6}\n", ""),
    ('<img class="hublogo" src="assets/favicon.png"', '<img class="hublogo" src="assets/logo.png"'),
    ('<button class="iconbtn" id="closeHub" type="button"', '<button class="iconbtn" id="closeHubX" type="button"'),
    ('      <button type="button" class="hubgear" id="hubGear"', '      <span class="hubchip" id="hubStat"></span>\n      <button type="button" class="hubgear" id="hubGear"'),
    ('<button type="button" class="hlink" id="hubQueue" data-i18n="mob_queue">Queue</button>', ''),
    ('        <div class="hubcard w2" id="hubW_games" data-w="games">', '        <div class="hubcard w2" id="hubW_gamez" data-w="gamez">'),
    ("'<div class=\"hubip\" dir=\"ltr\">'+esc(s.ip?(s.ip+\":\"+String(s.port||8710)):\"\\u2014\")+'</div>'+",
     "'<div class=\"hubip\" dir=\"ltr\">'+esc(s.ip?(s.ip+\":\"+String(s.port||8710)):\"\\u2014\")+'</div>'+'<div>http://'+esc(s.ip)+'</div>'+"),
    ('  else if(name==="hub"){ try{ _showHub(false); }catch(e){} }\n', ""),
    ('  else if(name==="hubedit"){ try{ hubEditShow(false); }catch(e){} if(HUB.closeAll){ HUB.closeAll=false; setTimeout(dismissPanel,0); } }\n', ""),
    ("  if(HUB.timer){ try{ clearInterval(HUB.timer); }catch(e){} HUB.timer=0; }\n", ""),
    ("    try{ hubAutoMaybe(); }catch(e){}\n", ""),
    ('    phbVerb(it,px,"run",false);\n', '    apiAt(PHB.base,"/api/payloads/run",{method:"POST"});\n'),
    ("  try{ if(HUB.open) hubWorkPaint(); }catch(_h){}\n", ""),
    ('jobs.push(api("/api/consoles",{},8000)', 'jobs.push(api("/api/health",{},8000)'),
    ('  row("hub",t("hub_title"),function(){ hubOpen($("#mobMore")); });\n', ""),
    # (4.0.4 fix) Settings > Mutant Hub's own handlers saving to the PC: the start switch, a row of the widget list
    ("  if(sw) sw.onclick=function(){ hubStartSet(!hubStartPref()); swSet(sw,hubStartPref()); setPaintSummaries(); };",
     "  if(sw) sw.onclick=function(){ setSave({hub:{start:!hubStartPref()}}); swSet(sw,!swOn(sw)); setPaintSummaries(); };"),
    ("    hubLayoutSave(n);\n    setPaintHub(id,op);\n", "    setSave({hub:{layout:n}}); HUB.layout=n;\n    setPaintHub(id,op);\n"),
    ('  if(pk) pk.onclick=function(){ hubOpenPicker(); };', '  if(pk) pk.onclick=function(){ api("/api/config",{method:"POST"}); };'),
    (".ps4 #hub .hubsheet,.ps4 #hub .hubcard{animation:none}\n", ""),
    ("#hub .hubgrid{display:grid;", "#hub .hubgrid{-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px);display:grid;"),
    ("  return api(\"/api/queue\").then(function(r){", "  api(\"/api/queue\").then(function(r){"),
    ('var SET_SECS=["consoles","library","installing","power","cheats","network","language","hub","trouble","about"];',
     'var SET_SECS=["consoles","library","installing","power","cheats","network","language","trouble","about"];'),
    ('        <section class="setsec" id="sec-hub" data-sec="hub" data-hint="set_hub_desc">',
     '        <section class="setsec pcset" id="sec-hub" data-sec="hub" data-hint="set_hub_desc">'),
    ('  else if(sec==="hub") setPaintHub();\n', ""),
]


def run_wiring(html):
    for good, what, why in wiring(html):
        ok(good, "wiring: " + what, why)
    for old, new in P_WIRING:
        n = html.count(old)
        ok(n == 1, "the wiring perturbation still matches its text", "%r found %d times" % (old[:80], n))
        if n != 1:
            continue
        red = [w for g, w, _y in wiring(html.replace(old, new, 1)) if not g]
        if VERBOSE:
            print("    PERTURBED (wiring) %s -> %s" % (old.strip()[:60], "; ".join(red)[:200] or "NOTHING"))
        ok(bool(red), "wiring: noticed when %r is broken" % old.strip()[:60])


# =================================================================================================
# 3. THE LAYOUT, MEASURED
# =================================================================================================
def con(**kw):
    c = {"answered": True, "held": True, "running": False, "installed": None, "version": "", "version_from": "",
         "ran_boot": False, "game_now": "", "pending": None, "pm": None, "gh": None, "pb": None}
    c.update(kw)
    return c


def pay(i, title, **kw):
    it = {"id": i, "curated_key": i, "title": title, "kind": "payload", "platform": "PS5", "shape": "elf", "here": True,
          "file": i + ".elf", "path": "Payloads/PS5/" + i + ".elf", "con": con(), "section": "system"}
    it.update(kw)
    return it


GB = 1e9


def fixture(heavy, pins):
    items = [pay("kraken-mount", "Kraken Mount", con=con(running=True, version="0.6.3"), version="0.6.4"),
             pay("ps5debug-ng", "ps5debug-NG"),
             pay("leonida-menu", "Leonida Menu", fw_range="-13.60", path="Game Mods/PS5/GTA 6/LeonidaLoader_v0.7.1.elf"),
             pay("ftpsrv", "ftpsrv", con=con(running=True, version="1.16.2")),
             pay("kstuff", "Kstuff-NG", layer="jailbreak"),
             pay("nanodns", "nanodns", con=con(running=True, version="0.4a")),
             pay("shadowmountplus", "ShadowMountPlus", con=con(running=True, version="1.17beta13b")),
             pay("etastore", "Elf Launcher"), pay("vicetuner", "ViceTuner"), pay("ps5-fgng", "ps5-fgng"),
             pay("pldmgr", "Payload Manager", con=con(running=True, version="0.6.6")),
             pay("pkg-mutant-shop", "PKG MUTANT SHOP", ours=True, con=con(running=True)),
             {"id": "retroarch", "curated_key": "retroarch", "title": "RetroArch", "kind": "homebrew", "platform": "PS5",
              "shape": "folder", "con": con(installed=True)}]
    other = [pay("other-only", "Other Only"), pay("nanodns-13", "nanodns 13")]
    fleet = [{"id": "ps5", "name": "PS5", "platform": "ps5", "ip": "10.0.0.80", "online": True, "fw": "13.60", "fw_fresh": True,
              "console_id": "25301f11020487ef", "seen_s": 1, "shop_version": "4.0.3"},
             {"id": "ps5-1", "name": "PS5 2", "platform": "ps5", "ip": "10.0.0.102", "online": True, "fw": "14.42", "fw_fresh": True,
              "console_id": "12d736d95e0a7c31", "seen_s": 1, "shop_version": "4.0.3"},
             {"id": "ps4", "name": "PS4", "platform": "ps4", "ip": "10.0.0.91", "online": False, "fw": "13.52", "fw_fresh": False,
              "seen_s": 5400}]
    tasks = [{"id": "job-3", "name": "Leonida Menu", "state": "transferring", "pct": 63, "console": "ps5-1", "lane": "install",
              "total": 5.1 * GB, "msg": "Downloading 63%"},
             {"id": "job-4", "name": "Riptide GP2", "state": "promoting", "pct": 93, "console": "ps5-1", "lane": "install",
              "total": 2 * GB, "msg": "Installing 93%"},
             {"id": "job-5", "name": "A game for the other PS5", "state": "transferring", "pct": 20, "console": "ps5", "lane": "install",
              "total": 9 * GB}]
    drives = [{"id": "internal", "label": "Internal SSD", "free": 33.65e9, "total": 825e9, "detected": True},
              {"id": "ext0", "label": "Extended (ext0)", "detected": False},
              {"id": "ext1", "label": "Extended (ext1)", "free": 1.21e12, "total": 2e12, "detected": True},
              {"id": "usb0", "label": "USB0", "free": 0.4e12, "total": 0.5e12, "detected": True}]
    peers = [{"id": "casita", "name": "CASITA", "lan_ip": "10.0.0.77", "version": "4.0.2", "online": True}]
    games = [{"name": "One", "title_id": "PPSA00001", "platform": "PS5", "on_console": True, "installed_on": ["ps5-1"],
              "installed_version": "01.000", "updates": [{"version": "01.002"}]},
             {"name": "Two", "title_id": "PPSA00002", "platform": "PS5", "on_console": True, "installed_on": ["ps5-1", "ps5"],
              "installed_version": "01.000", "updates": []},
             {"name": "Three", "title_id": "PPSA00003", "platform": "PS5", "on_console": True, "installed_on": ["ps5"],
              "installed_version": "01.000", "updates": [{"version": "01.004"}]},
             {"name": "Four", "title_id": "CUSA00004", "platform": "PS4", "on_console": False, "installed_on": [], "updates": []}]
    if heavy:
        fleet.append({"id": "ps5-2", "name": "Living room PS5", "platform": "ps5", "ip": "10.0.0.131", "online": False,
                      "fw": "12.70", "fw_fresh": False, "seen_s": 86000})
        tasks += [{"id": "job-6", "name": "Marvel's Wolverine", "state": "transferring", "pct": 40, "console": "ps5-1", "lane": "mount",
                   "kind": "backup", "total": 112 * GB, "msg": "Downloading to the console 40% (45 GB)"},
                  {"id": "job-7", "name": "A held game", "state": "held", "pct": 0, "console": "ps5-1"},
                  {"id": "job-8", "name": "A failed game", "state": "error", "pct": 0, "console": "ps5-1", "fail_reason": "transfer_stalled"}]
        drives.append({"id": "usb1", "label": "USB1", "free": 0.05e12, "total": 1e12, "detected": True})
        peers.append({"id": "office", "name": "OFFICE-PC", "lan_ip": "10.0.0.78", "version": "4.0.2", "online": False})
    ups = {"ok": True, "per_console": True, "console": "ps5-1", "console_id": "12d736d95e0a7c31",
           "items": [{"id": "kraken-mount", "platform": "PS5", "title": "Kraken Mount", "have": "0.6.3", "tag": "v0.6.4", "newer": True},
                     {"id": "ftpsrv", "platform": "PS5", "title": "ftpsrv", "have": "1.1", "tag": "v1.2", "newer": True}]}
    return {"items": items, "other": other, "fleet": fleet, "tasks": tasks, "drives": drives, "ups": ups, "pins": pins,
            "peers": peers, "games": games}


# The PC's answers in every scene: about PS5 2 (ps5-1, console_id 12d7...) when it is asked for, else about the other PS5 -
# a Hub that asks for no console, or for the wrong one, draws the other PS5's answer and the checks see it.
PCR_JS = r"""
  function PCR(p){
    p=String(p); window.__req.push(p);
    var me=(p.indexOf("console=ps5-1")>=0 || p.indexOf("console=12d736d95e0a7c31")>=0);
    if(p.indexOf("/api/consoles")===0) return {consoles:clone(FX.fleet)};
    if(p.indexOf("/api/network")===0) return {this_pc:{name:"DESKTOP-LIVING",lan_ip:"10.0.0.76",version:"4.0.4"},peers:clone(FX.peers)};
    if(p.indexOf("/api/queue")===0) return {tasks:clone(window.__tasks||FX.tasks)};
    if(p.indexOf("/api/devices")===0) return {consoles:[{id:"ps5-1",devices:clone(FX.drives)},
      {id:"ps5",devices:[{id:"internal",label:"Internal SSD (PS5)",free:500e9,total:825e9,detected:true}]}]};
    if(p.indexOf("/api/payloads/updates")===0) return me?clone(FX.ups):{ok:true,per_console:true,console:"ps5",console_id:"25301f11020487ef",items:[]};
    if(p.indexOf("/api/payloads")===0) return me?
      {ok:true,items:clone(FX.items),platform:"PS5",console:"ps5-1",console_id:"12d736d95e0a7c31",console_answered:true,api:2,sig:"s1",
       csig:"c1",console_fw:"14.42",pc_name:"DESKTOP-LIVING"}:
      {ok:true,items:clone(FX.other),platform:"PS5",console:"ps5",console_id:"25301f11020487ef",console_answered:true,api:2,sig:"s0",
       csig:"c0",console_fw:"13.60",pc_name:"DESKTOP-LIVING"};
    return {};
  }
"""

SETUP_HEAD = r"""(async function(){
  window.__err=""; window.__req=[];
  window.addEventListener("error",function(e){ window.__err+=String(e.message||e)+" | "; });
  var FX=__FX__;
  function clone(x){ return JSON.parse(JSON.stringify(x)); }
""" + PCR_JS

SETUP = SETUP_HEAD + r"""
  function CON(p){
    p=String(p);
    if(p.indexOf("/api/health")===0) return {ok:true,on_console:true,version:"4.0.3",lan_ip:"10.0.0.102",console_id:"12d736d95e0a7c31",fw:"14.42",receiving:0,moving:false};
    if(p.indexOf("/api/devices")===0) return {ps5:clone(FX.drives)};
    return {};
  }
  window.api=function(p){ return Promise.resolve(PCR(p)); };
  window.apiAt=function(b,p){ return Promise.resolve(b===""?CON(p):PCR(p)); };
  API="http://pc:8710"; state.onConsole=false;
  PROFILE.onConsole=true; PROFILE.consoleApi=""; PROFILE.platform="ps5";
  PHB.servedCid="12d736d95e0a7c31"; PHB.base=API;
  state.consoles=clone(FX.fleet); state.consoleById={}; state.consoles.forEach(function(c){ state.consoleById[c.id]=c; });
  state.games=clone(FX.games);
  /* THE HEADER'S PICKER NAMES THE OTHER PS5 - the Hub is about the console that served the page, whatever it says */
  state.console="ps5";
  localStorage.setItem("pms.fav.v1",JSON.stringify({PS5:FX.pins}));
  localStorage.removeItem("pms.hub.layout.v1");
  hubOpen();
  window.__anim=getComputedStyle(document.querySelector("#hub .hubcard")).animationName;
  await new Promise(function(r){ setTimeout(r,1000); });
  return "ok";
})()"""

# A PC's page (no console served it) with PS5 2 picked in the header: the Hub is about PS5 2.
SETUP_PC = SETUP_HEAD + r"""
  window.api=function(p){ return Promise.resolve(PCR(p)); };
  window.apiAt=function(b,p){ return Promise.resolve(PCR(p)); };
  API="http://pc:8710"; state.onConsole=false; PROFILE.onConsole=false; PHB.servedCid=""; PHB.base=API; PHB.console="ps5";
  state.consoles=clone(FX.fleet); state.consoleById={}; state.consoles.forEach(function(c){ state.consoleById[c.id]=c; });
  state.games=clone(FX.games);
  state.console="ps5-1";
  localStorage.setItem("pms.fav.v1",JSON.stringify({PS5:FX.pins}));
  localStorage.removeItem("pms.hub.layout.v1");
  hubOpen();
  window.__anim=getComputedStyle(document.querySelector("#hub .hubcard")).animationName;
  await new Promise(function(r){ setTimeout(r,1000); });
  return "ok";
})()"""

MEASURE = r"""(function(){
  var b=document.getElementById("hubBody"), s=document.querySelector("#hub .hubsheet");
  function R(e){ var z=e.getBoundingClientRect(); return {l:z.left,t:z.top,r:z.right,b:z.bottom,w:z.width,h:z.height}; }
  function T(sel){ return [].map.call(document.querySelectorAll(sel),function(x){ return x.textContent; }); }
  function F(){ var a=document.activeElement; return (a && (a.getAttribute("data-k")||a.id))||""; }
  var blur=[].filter.call(document.querySelectorAll("#hub, #hub *"),function(e){ var c=getComputedStyle(e);
    return (c.backdropFilter && c.backdropFilter!=="none") || (c.webkitBackdropFilter && c.webkitBackdropFilter!=="none"); }).length;
  var cards=[].filter.call(document.querySelectorAll("#hub .hubcard"),function(c){ return !c.hidden && c.offsetParent!==null; })
    .map(function(c){ var o=R(c); o.id=c.getAttribute("data-w"); o.wide=c.classList.contains("w2"); return o; });
  var head=[].filter.call(document.querySelectorAll("#hub .hubhead > *"),function(e){ return e.offsetParent!==null; })
    .map(function(e){ return e.id||e.className; });
  var hb=document.querySelector("#hub .hubhead"), last=hb.lastElementChild, logo=document.querySelector("#hub .hublogo");
  var txt=document.getElementById("hub").innerText||"";
  function n(x){ return txt.split(x).length-1; }
  var o={vw:innerWidth,vh:innerHeight,open:HUB.open,sheet:R(s),over:b.scrollHeight-b.clientHeight,wide:b.scrollWidth-b.clientWidth,
    headOver:hb.scrollWidth-hb.clientWidth, x:R(last), cards:cards, head:head,
    logo:{src:logo.getAttribute("src"),w:R(logo).w,nat:logo.naturalWidth},
    fav:[].map.call(document.querySelectorAll("#hubFavs button[data-k]"),function(x){ return [x.getAttribute("data-k"),x.className,x.querySelector(".m").textContent]; }),
    work:T("#hubW_transfersB .hw"), workNames:T("#hubW_transfersB .hrow .nm"), more:T("#hubW_transfersB .hmore"),
    store:T("#hubW_storageB .hrow .nm"), net:T("#hubW_networkB .hnet"), netNames:T("#hubW_networkB .hrow .nm"),
    running:T("#hubW_runningB .hrow .nm"), runningTxt:(document.getElementById("hubW_runningB")||{}).textContent||"",
    ip:(document.querySelector("#hubW_consoleB .hubip")||{}).textContent||"",
    con:(document.querySelector("#hubW_consoleB .hubname")||{}).textContent||"",
    consoleTxt:(document.getElementById("hubW_consoleB")||{}).textContent||"",
    upd:{n:document.getElementById("hubUpdN").textContent, hot:document.getElementById("hubUpd").classList.contains("hot"),
         aria:document.getElementById("hubUpd").getAttribute("aria-label")},
    title:(function(){ var h=document.getElementById("hubTitle"), l=document.querySelector("#hubUpd .lbl");
      return {cut:h.scrollWidth>h.clientWidth+1, word:!!(l && l.offsetWidth>0), lang:pmsLang}; })(),
    games:[document.getElementById("hubGInstN").textContent, document.getElementById("hubGUpdN").textContent, document.getElementById("hubGUpd").disabled,
           document.getElementById("hubGInstL").textContent, document.querySelector("#hubGUpd span").textContent],
    count:{ip:n("10.0.0.102"), name:n("PS5 2"), fw:n("14.42"), ver:n("4.0.3"), updates:n("Updates")},
    chips:document.querySelectorAll("#hub .hubchip").length, foot:!!document.getElementById("hubFoot"),
    focus:F(), req:(window.__req||[]).slice(), stack:state.panelStack.slice(),
    anim:[getComputedStyle(s).animationName, window.__anim||""], blur:blur, err:window.__err||""};
  try{ var x=document.createElement("button"); x.id="behindHub"; x.textContent="behind"; document.body.appendChild(x);
       x.focus(); o.guard={before:o.focus, after:F()}; document.body.removeChild(x); }catch(e){ o.guard={err:String(e)}; }
  return JSON.stringify(o);
})()"""

# THE PROGRESS OF EVERY LANE, drawn again from the queue's own answers (renderQueue) - with no request of the Hub's own.
PROGRESS = r"""(async function(){
  var W=__WHICH__, ROWS=__ROWS__, out={}, n0;
  function sleep(ms){ return new Promise(function(r){ setTimeout(r,ms); }); }
  function rows(){ return [].map.call(document.querySelectorAll("#hubW_transfersB .hw"),function(x){ return x.textContent; }); }
  /* (the Hub's own poll is stopped: every draw from here on is the queue's) */
  clearInterval(HUB.timer); HUB.timer=0; HUB.self={ok:true,on_console:true,version:"4.0.3",lan_ip:"10.0.0.102",
    console_id:"12d736d95e0a7c31",fw:"14.42",receiving:W==="b"?3:0,moving:W==="b"}; HUB.selfOk=true;
  if(W==="b") state.onConsole=true;
  n0=window.__req.length;
  function hubAsks(){ return window.__req.slice(n0).filter(function(p){ return /^\/api\/(consoles|network|devices|payloads|companion)/.test(p); }).length; }
  window.__tasks=ROWS[0]; state.serverTasks=JSON.parse(JSON.stringify(ROWS[0])); renderQueue(); out.t0=rows();
  await sleep(2600);
  window.__tasks=ROWS[1]; state.serverTasks=JSON.parse(JSON.stringify(ROWS[1])); renderQueue(); out.t1=rows();
  /* (the first reading is a number, not a moment: a speed needs two changes seen - a third answer) */
  await sleep(2600);
  window.__tasks=ROWS[2]; state.serverTasks=JSON.parse(JSON.stringify(ROWS[2])); renderQueue(); out.t2=rows();
  out.more=[].map.call(document.querySelectorAll("#hubW_transfersB .hmore"),function(x){ return x.textContent; });
  out.req=hubAsks();
  var b=document.getElementById("hubBody"); out.over=b.scrollHeight-b.clientHeight;
  return JSON.stringify(out);
})()"""


def progress_rows(which):
    """Three answers of the queue, 2.6 s apart: every lane, with its bytes moving."""
    if which == "a":
        a = [{"id": "i1", "name": "Riptide GP2", "state": "promoting", "pct": 92, "lane": "install", "console": "ps5-1", "total": 2 * GB},
             {"id": "f1", "name": "ShadowMountPlus", "state": "transferring", "pct": 20, "lane": "fetch", "done": 1.0e6, "total": 5e6,
              "phb": {"targets": ["ps5-1"]}, "msg": "MSG-ENGLISH"},
             {"id": "p1", "name": "Astro Bot", "state": "transferring", "pct": 30, "lane": "install", "console": "ps5-1", "total": 30 * GB,
              "msg": "MSG-ENGLISH"},
             {"id": "m1", "name": "Marvel's Wolverine", "state": "transferring", "pct": 10, "lane": "mount", "kind": "backup",
              "console": "ps5-1", "total": 99 * GB, "msg": "MSG-ENGLISH"}]
        b = [dict(a[0], pct=95), dict(a[1], done=2.0e6, pct=40), dict(a[2], pct=33), dict(a[3], pct=12)]
        c = [dict(a[0], pct=97), dict(a[1], done=3.0e6, pct=60), dict(a[2], pct=36), dict(a[3], pct=14)]
        return [a, b, c]
    a = [{"id": "console-dl-3", "name": "Kraken Mount", "state": "transferring", "pct": 10, "lane": "console-fetch",
          "done": 1e6, "total": 10e6, "msg": "MSG-ENGLISH"},
         {"id": "console-local", "name": "Some Game", "state": "error", "pct": 0, "lane": "console-local",
          "fail_reason": "console_unreachable", "msg": "MSG-ENGLISH"}]
    b = [dict(a[0], done=2.5e6, pct=25), a[1]]
    c = [dict(a[0], done=4e6, pct=40), a[1]]
    return [a, b, c]


# THE EDIT PAGE (Customize): every operation, kept at once, the D-pad on what it pressed; a drop; Reset; Escape.
EDIT = r"""(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r,ms); }); }
  function ids(){ return [].filter.call(document.querySelectorAll("#hubGrid .hubcard"),function(c){ return !c.hidden; }).map(function(c){ return c.getAttribute("data-w"); }); }
  function kept(){ var k=JSON.parse(localStorage.getItem("pms.hub.layout.v1")||"null"); return k?k.w.filter(function(x){ return x.on; }).map(function(x){ return x.id; }):null; }
  function F(){ var a=document.activeElement; return a?[a.getAttribute("data-w"),a.getAttribute("data-op")||a.id]:null; }
  function ed(id,op){ return document.querySelector('#hubW_'+id+' .hedit [data-op="'+op+'"]'); }
  var o={}, b=document.getElementById("hubBody");
  document.getElementById("hubGear").click(); await sleep(150);
  o.enter={edit:HUB.edit, top:state.panelStack[state.panelStack.length-1], cls:document.getElementById("hub").className.indexOf("editing")>=0,
    done:document.getElementById("hubEditDone").offsetParent!==null, gear:document.getElementById("hubGear").offsetParent!==null,
    upd:document.getElementById("hubUpd").offsetParent!==null, tray:document.getElementById("hubTray").offsetParent!==null,
    focus:F(), ctl:document.querySelectorAll("#hubGrid .hedit button").length,
    favsLocked:[].every.call(document.querySelectorAll("#hubFavs button"),function(x){ return x.disabled; }),
    linksShown:[].filter.call(document.querySelectorAll("#hub .hlink"),function(x){ return x.offsetParent!==null; }).length,
    over:b.scrollHeight-b.clientHeight, firstPrev:ed("console","prev").disabled, lastNext:ed("games","next").disabled};
  ed("console","next").click(); await sleep(80);
  o.next={ids:ids(), kept:kept(), focus:F()};
  ed("games","hide").click(); await sleep(80);
  o.hide={ids:ids(), kept:kept(), focus:F(), chips:[].map.call(document.querySelectorAll("#hubChips .hchip"),function(x){ return x.textContent; })};
  document.activeElement.click(); await sleep(80);
  o.show={ids:ids(), focus:F(), chips:document.querySelectorAll("#hubChips .hchip").length};
  ed("storage","wide").click(); await sleep(80);
  o.wide={w2:document.getElementById("hubW_storage").classList.contains("w2"), pressed:ed("storage","wide").getAttribute("aria-pressed"), focus:F(),
          over:b.scrollHeight-b.clientHeight};
  /* a mouse drags Running now onto This console */
  var src=document.getElementById("hubW_running"), dst=document.getElementById("hubW_console");
  src.dispatchEvent(new DragEvent("dragstart",{bubbles:true})); dst.dispatchEvent(new DragEvent("dragover",{bubbles:true,cancelable:true}));
  dst.dispatchEvent(new DragEvent("drop",{bubbles:true,cancelable:true})); src.dispatchEvent(new DragEvent("dragend",{bubbles:true}));
  await sleep(80);
  o.drop={ids:ids(), draggable:src.getAttribute("draggable")};
  document.getElementById("hubReset").click(); await sleep(80);
  o.reset={ids:ids(), wide:[].filter.call(document.querySelectorAll("#hubGrid .hubcard.w2"),function(c){ return true; }).length};
  document.dispatchEvent(new KeyboardEvent("keydown",{key:"Escape",bubbles:true})); await sleep(250);
  o.out={edit:HUB.edit, open:HUB.open, stack:state.panelStack.slice(), focus:F(), ctl:document.querySelectorAll("#hubGrid .hedit").length,
    favsFree:[].every.call(document.querySelectorAll("#hubFavs button"),function(x){ return !x.disabled; }),
    gear:document.getElementById("hubGear").offsetParent!==null};
  return JSON.stringify(o);
})()"""

# SETTINGS > MUTANT HUB: its rows, a change kept, the start switch, its picker over Settings and back.
SETTINGS = r"""(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r,ms); }); }
  var o={};
  window.__err=window.__err||"";
  if(!window.__req){ window.__req=[]; window.api=function(){ return Promise.resolve({}); }; window.apiAt=function(){ return Promise.resolve({}); }; }
  localStorage.removeItem("pms.hub.layout.v1"); localStorage.removeItem("pms.hub.start"); HUB.layout=null;
  if(HUB.open){ dismissPanel(); await sleep(250); }
  if(PROFILE.onConsole) state.health={on_console:true,lan_ip:"10.0.0.102",console_id:"12d736d95e0a7c31"};
  o.ro=setReadOnly();
  openSettings(); setShowSec("hub",true); await sleep(200);
  var m=document.getElementById("setMain"), nav=document.getElementById("setNav"), list=document.getElementById("setHubList");
  function rows(){ return [].map.call(list.querySelectorAll(".hubwr"),function(r){ return r.getAttribute("data-w"); }); }
  function F(){ var a=document.activeElement; return a?[a.getAttribute("data-w"),a.getAttribute("data-op")||a.id]:null; }
  o.open={sec:SET.sec, shown:document.getElementById("sec-hub").offsetParent!==null, rows:rows(), navs:nav.querySelectorAll(".snav").length,
    over:m.scrollHeight-m.clientHeight, navOver:nav.scrollHeight-nav.clientHeight, sum:document.getElementById("sumHub").textContent,
    sw:document.getElementById("swHubStart").getAttribute("aria-checked")};
  /* the read-only banner a console's own page shows: never over this section (it works there), back on any other */
  function ban(){ return getComputedStyle(document.getElementById("consoleNote")).display!=="none"; }
  o.banner={hub:ban()}; setShowSec("installing",true); await sleep(80); o.banner.other=ban(); setShowSec("hub",true); await sleep(80);
  o.banner.back=ban();
  var dn=list.querySelector('[data-w="console"][data-op="down"]'); dn.focus(); dn.click(); await sleep(80);
  o.down={rows:rows(), kept:JSON.parse(localStorage.getItem("pms.hub.layout.v1")).w.map(function(x){ return x.id; }), focus:F()};
  list.querySelector('[data-w="games"][data-op="on"]').click(); await sleep(80);
  o.hide={sum:document.getElementById("sumHub").textContent, on:list.querySelector('[data-w="games"][data-op="on"]').getAttribute("aria-checked")};
  document.getElementById("swHubStart").click(); await sleep(80);
  o.start={ls:localStorage.getItem("pms.hub.start"), sum:document.getElementById("sumHub").textContent,
           sw:document.getElementById("swHubStart").getAttribute("aria-checked")};
  document.getElementById("setHubPick").click(); await sleep(300);
  var sh=document.querySelector("#hub .hubsheet").getBoundingClientRect();
  var at=document.elementFromPoint(sh.left+sh.width/2, sh.top+20);
  o.pick={stack:state.panelStack.slice(), pick:HUB.pick, onTop:!!(at && document.getElementById("hub").contains(at)),
          z:[getComputedStyle(document.getElementById("hub")).zIndex, getComputedStyle(document.getElementById("settings")).zIndex]};
  document.getElementById("hubPickDone").click(); await sleep(400);
  o.back={stack:state.panelStack.slice(), hub:HUB.open, settings:document.getElementById("settings").classList.contains("show")};
  o.err=window.__err||"";
  return JSON.stringify(o);
})()"""

# (4.0.4 fix) SETTINGS' PICKER, THEN A PRESS THAT TAKES THE HUB'S PLACE: Updates beside the X (its own click handler - the
# button is not shown on the picker any more, the way in that it was), or a tab of the phone's bar. The press's panel stays.
PICKGO = r"""(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r,ms); }); }
  var W=__WHERE__, o={};
  window.__err=window.__err||"";
  if(HUB.open){ dismissPanel(); await sleep(300); }
  openSettings(); setShowSec("hub",true); await sleep(250);
  document.getElementById("setHubPick").click(); await sleep(400);
  var u=document.getElementById("hubUpd");
  o.pick={stack:state.panelStack.slice(), pickBack:HUB.pickBack, upd:!!(u && u.offsetParent!==null)};
  document.getElementById(W).click();
  await sleep(1600);
  var st=document.getElementById("settings"), ups=document.getElementById("phbUps"), sp=document.getElementById("sendp");
  o.after={stack:state.panelStack.slice(), hub:HUB.open, phb:!!PHB.open, ups:!!(ups && ups.classList.contains("show")),
           settings:!!(st && st.classList.contains("show")), insec:!!(st && st.classList.contains("insec")),
           send:!!(sp && sp.classList.contains("show"))};
  o.err=window.__err||"";
  return JSON.stringify(o);
})()"""

# (4.0.4 fix) THE EDIT PAGE'S ORDER IS THE SCREEN'S: Storage wide and Games narrow - Games was drawn in row 1 by dense packing,
# its Move later was off and four presses of Move earlier changed nothing on the screen.
EDITORDER = r"""(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r,ms); }); }
  function cards(){ return [].filter.call(document.querySelectorAll("#hubGrid .hubcard"),function(c){ return !c.hidden && c.offsetParent!==null; })
    .map(function(c){ var r=c.getBoundingClientRect(); return {id:c.getAttribute("data-w"),t:r.top,l:r.left}; }); }
  function list(){ return hubLayoutGet().filter(function(x){ return x.on; }).map(function(x){ return x.id; }); }
  var o={steps:[]};
  if(HUB.open){ dismissPanel(); await sleep(300); }
  hubLayoutSave(hubLayoutSet(hubLayoutSet(hubLayoutDefault(),"storage","wide",true),"games","wide",false));
  hubOpen(); await sleep(700); document.getElementById("hubGear").click(); await sleep(200);
  o.lastNext=!!(document.querySelector('#hubW_games .hedit [data-op="next"]')||{}).disabled;
  o.steps.push({cards:cards(), list:list()});
  for(var i=0;i<4;i++){
    var p=document.querySelector('#hubW_games .hedit [data-op="prev"]');
    if(!p || p.disabled) break;
    p.click(); await sleep(150);
    o.steps.push({cards:cards(), list:list()});
  }
  document.dispatchEvent(new KeyboardEvent("keydown",{key:"Escape",bubbles:true})); await sleep(250);
  hubLayoutSave(hubLayoutDefault());
  return JSON.stringify(o);
})()"""

# (4.0.4 fix) THE PHONE: the ... menu's Mutant Hub gives the focus back to the ... (it left it on the page); and on its one
# column no Wide is offered - on the edit page or in Settings - where it would change nothing.
PHONEUI = r"""(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r,ms); }); }
  function F(){ var a=document.activeElement; return a?(a.id||a.getAttribute("data-k")||a.tagName):""; }
  function vis(sel){ return [].filter.call(document.querySelectorAll(sel),function(e){ return e.offsetParent!==null; }).length; }
  var o={};
  window.__err=window.__err||"";
  if(HUB.open){ dismissPanel(); await sleep(300); }
  var mm=document.getElementById("mobMore"); mm.focus(); mm.click(); await sleep(250);
  var row=null; [].forEach.call(document.querySelectorAll("#mobMenu button"),function(b){ if(b.textContent===t("hub_title")) row=b; });
  if(row){ row.focus(); row.click(); }
  await sleep(600);
  o.menu={row:!!row, open:HUB.open};
  document.dispatchEvent(new KeyboardEvent("keydown",{key:"Escape",bubbles:true})); await sleep(400);
  o.esc={open:HUB.open, focus:F()};
  hubOpen(); await sleep(600); document.getElementById("hubGear").click(); await sleep(250);
  o.edit={editing:HUB.edit, wide:vis("#hubGrid .hedit [data-op=wide]"), ops:vis("#hubGrid .hedit button")};
  dismissPanel(); await sleep(300); dismissPanel(); await sleep(400);
  openSettings(); setShowSec("hub",true); await sleep(300);
  o.set={wide:vis("#setHubList [data-op=wide]"), show:vis("#setHubList [data-op=on]"), heads:vis("#setHubList .hubwh span"),
         rows:vis("#setHubList .hubwr")};
  o.err=window.__err||"";
  return JSON.stringify(o);
})()"""

# (4.0.4 fix) THE GAMES WIDGET'S NUMBERS ARE WHAT ITS PRESSES SHOW - the library left on the PS4's tab with a search typed.
GAMESGO = r"""(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r,ms); }); }
  function lib(){ return {shown:visibleGames().length, cards:document.querySelectorAll("#grid .card").length, filter:state.filter,
                          plat:state.plat, search:state.search, q:document.getElementById("q").value, hub:HUB.open}; }
  var o={};
  window.__err=window.__err||"";
  if(HUB.open){ dismissPanel(); await sleep(300); }
  var p4=document.querySelector('#plat button[data-p="PS4"]'); if(p4) p4.click();
  document.getElementById("q").value="One"; state.search="One"; renderGrid();
  o.before=lib();
  hubOpen(); await sleep(800); hubPaint(); await sleep(150);
  o.hub={inst:document.getElementById("hubGInstN").textContent, upd:document.getElementById("hubGUpdN").textContent,
         instL:document.getElementById("hubGInstL").textContent, updL:document.querySelector("#hubGUpd span").textContent};
  document.getElementById("hubGUpd").click(); await sleep(700);
  o.upd=lib();
  hubOpen(); await sleep(700);
  document.getElementById("hubGInst").click(); await sleep(700);
  o.inst=lib();
  o.err=window.__err||"";
  return JSON.stringify(o);
})()"""

# (4.0.4) THE GAMES WIDGET'S TWO LABELS IN EVERY LANGUAGE: "Installed on your consoles" and "Game updates" were cut
# short with an ellipsis on a phone and with Games narrow - "Installed..." and "Updates...", beside the title bar's payload
# Updates. In each language, the default layout and (not on a phone, where Wide is not offered) Games narrow: each label's
# width and the room its button gives it (no word cut, none wider than the button), its lines (two at most) and whether it is
# inside its button and the button inside the widget - and whether the Hub scrolls, and the default layout's rows.
GLABELS = r"""(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r,ms); }); }
  var LANGS=__LANGS__, NARROW=__NARROW__, res=[], hub=document.getElementById("hub");
  window.__err=window.__err||"";
  function L(id){
    var b=document.getElementById(id), s=b.querySelector("span"), cs=getComputedStyle(s), bc=getComputedStyle(b), mc;
    var lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.3, br=b.getBoundingClientRect(), sr=s.getBoundingClientRect();
    var cr=document.getElementById("hubW_games").getBoundingClientRect(), w0=s.style.width, m0=s.style.maxWidth;
    var pl=parseFloat(bc.paddingLeft), pr=parseFloat(bc.paddingRight), pt=parseFloat(bc.paddingTop), pb=parseFloat(bc.paddingBottom);
    /* (its longest word: the narrowest it can be without one being cut or broken) */
    s.style.maxWidth="none"; s.style.width="min-content"; mc=s.getBoundingClientRect().width; s.style.width=w0; s.style.maxWidth=m0;
    return {t:s.textContent, sw:s.scrollWidth, cw:s.clientWidth, sh:s.scrollHeight, ch:s.clientHeight,
            room:Math.floor(b.clientWidth-pl-pr), word:Math.ceil(mc), lines:Math.round(sr.height/lh),
            inBox:(sr.left>=br.left+pl-1 && sr.right<=br.right-pr+1 && sr.top>=br.top+pt-1 && sr.bottom<=br.bottom-pb+1),
            inCard:(br.left>=cr.left-1 && br.right<=cr.right+1 && br.bottom<=cr.bottom+1)};
  }
  /* (the widgets by row, each row in reading order: right to left in a language written that way) */
  function rows(){
    var rtl=getComputedStyle(document.getElementById("hubGrid")).direction==="rtl";
    var cs=[].filter.call(document.querySelectorAll("#hub .hubcard"),function(c){ return !c.hidden && c.offsetParent!==null; })
      .map(function(c){ var r=c.getBoundingClientRect(); return {id:c.getAttribute("data-w"),t:r.top,l:rtl?-r.right:r.left}; }), by={};
    cs.forEach(function(c){ var k=Math.round(c.t/4); (by[k]=by[k]||[]).push(c); });
    return Object.keys(by).sort(function(a,b){ return a-b; }).map(function(k){
      return by[k].sort(function(a,b){ return a.l-b.l; }).map(function(c){ return c.id; }); });
  }
  function M(){ var bd=document.getElementById("hubBody");
    return {inst:L("hubGInst"), upd:L("hubGUpd"), over:bd.scrollHeight-bd.clientHeight, rows:rows()}; }
  /* (opened afresh: a Hub the start switch an earlier scene left on opened as the page loaded, before this scene's answers -
     its PCs & consoles were never read) */
  if(HUB.open){ dismissPanel(); await sleep(300); }
  hubOpen(); await sleep(800);
  for(var i=0;i<LANGS.length;i++){
    await new Promise(function(r){ setLang(LANGS[i]); var n=0;
      (function wait(){ if(pmsLang===LANGS[i]||n++>60) return r(); setTimeout(wait,100); })(); });
    hub.classList.remove("hubin");                     /* (no card on its way up as it opened: each where it stays) */
    hubLayoutSave(hubLayoutDefault()); hubPaint(); await sleep(60);
    var o={lang:pmsLang, def:M()};
    if(NARROW){ hubLayoutSave(hubLayoutSet(hubLayoutDefault(),"games","wide",false)); hubPaint(); await sleep(60); o.nar=M(); }
    res.push(o);
  }
  hubLayoutSave(hubLayoutDefault()); hubPaint();
  try{ localStorage.removeItem("pms_lang"); localStorage.removeItem("pms.hub.layout.v1"); }catch(e){}
  return JSON.stringify({open:HUB.open, res:res, err:window.__err||""});
})()"""

# (4.0.4) A PRESS KEPT THROUGH CUSTOMIZE, AND THE WAY OUT: a quick-launch press made before this console's payloads
# are read, the edit page opened meanwhile and the answer in under it - then the edit page left by Done (back on the Hub: the
# press is made there, once), by the X (out of the Hub) or by a tab of the phone's bar (a panel takes the Hub's place). Leaving
# the Hub drops it, as the Hub's own X does: the edit page, closing on the way out, made it and the payload went as the Hub did.
PENDCLOSE_SETUP = SETUP_HEAD + r"""
  window.__runs=[]; window.__held=[]; window.__hold=true;
  /* (this console's payloads are held back until the edit page is up; a run is counted, never sent) */
  function R(p){
    p=String(p);
    if(p.indexOf("/api/payloads/run")===0){ window.__runs.push(p); return Promise.resolve({ok:true,ran:"x.elf"}); }
    if(window.__hold && p.indexOf("/api/payloads?")===0 && p.indexOf("ps5-1")>=0)
      return new Promise(function(res){ window.__held.push(function(){ res(PCR(p)); }); });
    return Promise.resolve(PCR(p));
  }
  window.api=function(p){ return R(p); };
  window.apiAt=function(b,p){ return R(p); };
  API="http://pc:8710"; state.onConsole=false; PROFILE.onConsole=false; PHB.servedCid=""; PHB.base=API; PHB.console="ps5";
  state.consoles=clone(FX.fleet); state.consoleById={}; state.consoles.forEach(function(c){ state.consoleById[c.id]=c; });
  state.games=clone(FX.games);
  state.console="ps5-1";
  localStorage.setItem("pms.fav.v1",JSON.stringify({PS5:["ps5debug-ng"]}));
  localStorage.removeItem("pms.hub.layout.v1");
  return "ok";
})()"""
PENDCLOSE = r"""(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r,ms); }); }
  function sent(){ return [].map.call(document.querySelectorAll("#toasts .toast"),function(x){ return x.textContent; })
                     .filter(function(x){ return x.indexOf("x.elf")>=0; }); }
  var W=__WHERE__, o={}, b;
  window.__err=window.__err||"";
  /* (a Hub the start switch an earlier scene left on opened as the page loaded, with nothing of this scene's drawn: shut first) */
  if(HUB.open){ dismissPanel(); await sleep(300); }
  hubOpen(); await sleep(400);
  b=document.querySelector("#hubFavs button[data-k]");
  o.tile=b?b.getAttribute("data-k"):null;
  if(b) b.click();
  await sleep(200);
  o.kept=!!HUB.pend;
  document.getElementById("hubGear").click(); await sleep(300);
  o.editing=HUB.edit;
  window.__hold=false; window.__held.forEach(function(f){ f(); }); window.__held=[];
  await sleep(1500);
  o.during={pend:!!HUB.pend, runs:window.__runs.length, sent:sent().length};
  document.getElementById(W).click();
  await sleep(1500);
  o.after={runs:window.__runs.length, sent:sent().length, hub:HUB.open, stack:state.panelStack.slice()};
  o.err=window.__err||"";
  return JSON.stringify(o);
})()"""

AUDIT_JS = r"""
import { spawn } from "node:child_process";
import fs from "node:fs";
const [,, CFG] = process.argv;
const C = JSON.parse(fs.readFileSync(CFG, "utf8"));
const proc = spawn(C.chrome, ["--headless=new", "--remote-debugging-port=" + C.port, "--user-data-dir=" + C.prof,
  "--allow-file-access-from-files", "--no-first-run", "--disable-gpu", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function getWs() {
  for (let i = 0; i < 150; i++) {
    try { const j = await (await fetch("http://127.0.0.1:" + C.port + "/json/list")).json();
          const p = j.find((t) => t.type === "page"); if (p) return p.webSocketDebuggerUrl; } catch (e) {}
    await sleep(200);
  }
  throw new Error("no chrome");
}
const out = [];
try {
  const ws = new WebSocket(await getWs());
  await new Promise((r) => (ws.onopen = r));
  let id = 0; const pend = new Map();
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const run = async (expr) => { const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    const v = r.result && r.result.result && r.result.result.value;
    if (v === undefined && r.result && r.result.exceptionDetails) return { __throw: JSON.stringify(r.result.exceptionDetails).slice(0, 500) };
    try { return JSON.parse(v); } catch (e) { return v === undefined ? null : v; } };
  await send("Page.enable"); await send("Runtime.enable");
  await send("Emulation.setFocusEmulationEnabled", { enabled: true });
  for (const S of C.scenes) {
    let early = null;
    if (S.early) early = (await send("Page.addScriptToEvaluateOnNewDocument", { source: S.early })).result.identifier;
    await send("Emulation.setUserAgentOverride", { userAgent: S.ua });
    await send("Emulation.setDeviceMetricsOverride", { width: S.w, height: S.h, deviceScaleFactor: 1, mobile: !!S.mobile });
    await send("Page.navigate", { url: S.url });
    await sleep(S.wait || 1300);
    let setup = null;
    if (S.setup) setup = await run(S.setup);
    let act = null;
    if (S.act) act = await run(S.act);
    const m = await run(S.measure);
    if (C.shots) { const sh = await send("Page.captureScreenshot", { format: "png" });
      if (sh.result && sh.result.data) fs.writeFileSync(C.shots + "/" + S.name.replace(/[^A-Za-z0-9]+/g, "_") + ".png", Buffer.from(sh.result.data, "base64")); }
    out.push({ name: S.name, setup, act, m });
    if (early) await send("Page.removeScriptToEvaluateOnNewDocument", { identifier: early });
  }
  ws.close();
} catch (e) { out.push({ name: "__error", m: String(e && e.stack || e) }); }
const gone = new Promise((r) => { if (proc.exitCode !== null || proc.signalCode !== null) r(); else { proc.once("exit", r); setTimeout(r, 8000); } });
proc.kill();
await gone;
fs.writeFileSync(C.out, JSON.stringify(out));
"""

UA = {"ps5": "Mozilla/5.0 (PlayStation 5 14.42) AppleWebKit/605.1.15 (KHTML, like Gecko)",
      "ps4": "Mozilla/5.0 (PlayStation 4 13.52) AppleWebKit/605.1.15 (KHTML, like Gecko)",
      "pc": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36",
      "phone": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148"}

# The console's own answer to a page served at 127.0.0.1 - before any page script runs, so the boot reads it.
EARLY = r"""(function(){
  var HEALTH=__HEALTH__, START=__START__;
  try{ localStorage.clear(); if(START!==null) localStorage.setItem("pms.hub.start",START); }catch(e){}
  var real=window.fetch;
  window.fetch=function(u,o){
    u=String(u&&u.url||u);
    function J(x){ return Promise.resolve(new Response(JSON.stringify(x),{status:200,headers:{"Content-Type":"application/json"}})); }
    if(/\/api\/health/.test(u)) return J(HEALTH);
    if(/\/api\/companion/.test(u)) return J({urls:[],url:null,pcs:[]});
    if(/\/api\//.test(u)) return J({});
    return real.apply(this,arguments);
  };
})();"""

# (a language the page loads on demand, and the Hub drawn in it)
LANG_ACT = r"""(async function(){
  await new Promise(function(r){ setLang("__L__"); var n=0; (function w(){ if(pmsLang==="__L__" || n++>60) return r(); setTimeout(w,100); })(); });
  /* (this page keeps the language; the browser forgets it, so the next scene's page starts in English as every scene expects) */
  try{ localStorage.removeItem("pms_lang"); }catch(e){}
  await new Promise(function(r){ setTimeout(r,250); });
  hubPaint(); await new Promise(function(r){ setTimeout(r,250); });
  return JSON.stringify({lang:pmsLang});
})()"""

OPEN_STATE = r"""(function(){ var a=document.activeElement;
  return JSON.stringify({open:HUB.open, vw:innerWidth, stack:state.panelStack.slice(),
  shown:document.getElementById("hub").className.indexOf("show")>=0, err:window.__err||"",
  focus:a?(a.getAttribute("data-k")||a.id||a.tagName):"", inHub:!!(a && document.getElementById("hub").contains(a))}); })()"""

SIZES = ((1280, 720), (1366, 768), (1920, 1080))
LAYOUT_SCENES = tuple("%s %dx%d" % (u, w, h) for u in ("ps5", "ps4", "pc") for w, h in SIZES)
AUTO_SCENES = ("auto: the tile", "auto: start on", "auto: start off on a PC", "auto: #hub on a PC", "auto: #hub on the tile")
HASH_SCENES = ("auto: #hub on a PC", "auto: #hub on the tile")
PROGRESS_SCENES = ("progress: PC lanes", "progress: the console's own")
# (4.0.4 fix) Settings' picker, then a press that takes the Hub's place: name -> (user agent, width, height, the control pressed)
PICK_GO = (("pick: Updates 1366x768", "pc", 1366, 768, "hubUpd"),
           ("pick: Updates on the console 1280x720", "ps5", 1280, 720, "hubUpd"),
           ("pick: phone's Payloads tab 390x844", "phone", 390, 844, "mnPhb"),
           ("pick: phone's Send tab 390x844", "phone", 390, 844, "mnSend"),
           ("pick: phone's Settings tab 390x844", "phone", 390, 844, "mnSet"))
PICK_SCENES = tuple(x[0] for x in PICK_GO)
# (4.0.4) the Games labels in every language the page has (English and each web/lang file), on each screen: name ->
# (user agent, width, height); and a press kept through Customize, then the edit page left: name -> (..., the control pressed)
ALL_LANGS = ["en"] + sorted(f[:-3] for f in os.listdir(os.path.join(ROOT, "web", "lang")) if f.endswith(".js"))
GLABEL_GO = (("games labels: phone 390x844", "phone", 390, 844), ("games labels: phone 375x812", "phone", 375, 812),
             ("games labels: pc 1366x768", "pc", 1366, 768), ("games labels: pc 1280x720", "pc", 1280, 720),
             ("games labels: ps5 1280x720", "ps5", 1280, 720), ("games labels: ps5 1920x1080", "ps5", 1920, 1080),
             ("games labels: ps4 1280x720", "ps4", 1280, 720), ("games labels: ps4 1920x1080", "ps4", 1920, 1080))
GLABEL_SCENES = tuple(x[0] for x in GLABEL_GO)
PEND_GO = (("pend: Done on the edit page 1366x768", "pc", 1366, 768, "hubEditDone"),
           ("pend: X on the edit page 1366x768", "pc", 1366, 768, "closeHub"),
           ("pend: phone's Payloads tab on the edit page 390x844", "phone", 390, 844, "mnPhb"))
PEND_SCENES = tuple(x[0] for x in PEND_GO)
DEFAULT_ROWS = [["console", "storage", "transfers"], ["launch", "running"], ["network", "games"]]


def chrome_path():
    return next((c for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                             r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                             "/usr/bin/google-chrome", "/usr/bin/chromium") if os.path.isfile(c)), None)


def free_port():
    while True:
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        p = s.getsockname()[1]
        s.close()
        if p != 8710:
            return p


def rm_tree(path):
    """Remove a temporary folder - a browser's profile keeps its files open for a moment after the browser is told to end."""
    for _ in range(40):
        shutil.rmtree(path, ignore_errors=True)
        if not os.path.exists(path):
            return True
        time.sleep(0.25)
    return not os.path.exists(path)


class Static(object):
    """A folder over http at 127.0.0.1 on a free port (never 8710): the address the PS5's tile opens is 127.0.0.1."""

    def __init__(self, root):
        import http.server
        import functools

        class H(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass

        class S(http.server.ThreadingHTTPServer):
            daemon_threads = True

            def handle_error(self, request, client_address):
                pass                                    # (the browser drops its connections when it is closed)
        self.srv = S(("127.0.0.1", 0), functools.partial(H, directory=root))
        self.port = self.srv.server_address[1]
        assert self.port != 8710
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


PINS_HEAVY = ["kraken-mount", "ps5debug-ng", "ftpsrv", "kstuff", "nanodns", "shadowmountplus", "etastore", "vicetuner"]
PINS_REFUSED = ["kraken-mount", "ps5debug-ng", "leonida-menu", "ftpsrv", "kstuff", "nanodns", "shadowmountplus", "etastore"]
PINS_TYPICAL = ["kraken-mount", "ps5debug-ng", "leonida-menu", "ftpsrv", "kstuff"]


def scenes(web, page_name, http_port, only=None):
    url = "file:///" + os.path.join(web, page_name).replace("\\", "/").replace(" ", "%20")
    heavy = json.dumps(fixture(True, PINS_HEAVY))
    refused = json.dumps(fixture(True, PINS_REFUSED))
    typical = json.dumps(fixture(False, PINS_TYPICAL))
    out = []
    for u in ("ps5", "ps4", "pc"):
        for w, h in SIZES:
            fx = refused if (w, h) == (1920, 1080) else heavy
            setup = (SETUP_PC if u == "pc" else SETUP).replace("__FX__", fx)
            out.append({"name": "%s %dx%d" % (u, w, h), "ua": UA[u], "w": w, "h": h, "url": url, "setup": setup, "measure": MEASURE})
    out.append({"name": "phone 390x844", "ua": UA["phone"], "w": 390, "h": 844, "mobile": True, "url": url,
                "setup": SETUP.replace("__FX__", typical), "measure": MEASURE})
    out.append({"name": "phone in Spanish 390x844", "ua": UA["phone"], "w": 390, "h": 844, "mobile": True, "url": url,
                "setup": SETUP.replace("__FX__", typical), "act": LANG_ACT.replace("__L__", "es"), "measure": MEASURE})
    for i, nm in enumerate(PROGRESS_SCENES):
        which = "ab"[i]
        out.append({"name": nm, "ua": UA["ps5"], "w": 1280, "h": 720, "url": url, "setup": SETUP.replace("__FX__", typical),
                    "act": None, "measure": PROGRESS.replace("__WHICH__", json.dumps(which)).replace("__ROWS__", json.dumps(progress_rows(which)))})
    out.append({"name": "edit 1280x720", "ua": UA["ps5"], "w": 1280, "h": 720, "url": url, "setup": SETUP.replace("__FX__", heavy),
                "measure": EDIT})
    out.append({"name": "edit on a PC 1366x768", "ua": UA["pc"], "w": 1366, "h": 768, "url": url,
                "setup": SETUP_PC.replace("__FX__", typical), "measure": EDIT})
    out.append({"name": "settings 1280x720", "ua": UA["pc"], "w": 1280, "h": 720, "url": url,
                "setup": SETUP_PC.replace("__FX__", typical), "measure": SETTINGS})
    out.append({"name": "settings on the console 1280x720", "ua": UA["ps5"], "w": 1280, "h": 720, "url": url,
                "setup": SETUP.replace("__FX__", typical), "measure": SETTINGS})
    # (4.0.4 fix) Settings' picker and a press in the Hub's place; the edit page's order; the phone's menu and Wide; the Games
    for nm, u, w, h, where in PICK_GO:
        out.append({"name": nm, "ua": UA[u], "w": w, "h": h, "mobile": u == "phone", "url": url,
                    "setup": (SETUP_PC if u == "pc" else SETUP).replace("__FX__", typical),
                    "measure": PICKGO.replace("__WHERE__", json.dumps(where))})
    out.append({"name": "edit order 1366x768", "ua": UA["pc"], "w": 1366, "h": 768, "url": url,
                "setup": SETUP_PC.replace("__FX__", typical), "measure": EDITORDER})
    out.append({"name": "phone: menu - edit page - Settings 390x844", "ua": UA["phone"], "w": 390, "h": 844, "mobile": True, "url": url,
                "setup": SETUP.replace("__FX__", typical), "measure": PHONEUI})
    out.append({"name": "games press 1366x768", "ua": UA["pc"], "w": 1366, "h": 768, "url": url,
                "setup": SETUP_PC.replace("__FX__", typical), "measure": GAMESGO})
    # (4.0.4) the Games labels in every language; a press kept through Customize, and the way out of the edit page
    for nm, u, w, h in GLABEL_GO:
        out.append({"name": nm, "ua": UA[u], "w": w, "h": h, "mobile": u == "phone", "url": url,
                    "setup": (SETUP_PC if u == "pc" else SETUP).replace("__FX__", heavy),
                    "measure": GLABELS.replace("__LANGS__", json.dumps(ALL_LANGS)).replace("__NARROW__", "false" if u == "phone" else "true")})
    for nm, u, w, h, where in PEND_GO:
        out.append({"name": nm, "ua": UA[u], "w": w, "h": h, "mobile": u == "phone", "url": url,
                    "setup": PENDCLOSE_SETUP.replace("__FX__", typical), "measure": PENDCLOSE.replace("__WHERE__", json.dumps(where))})
    h_console = json.dumps({"ok": True, "on_console": True, "version": "4.0.3", "lan_ip": "10.0.0.102",
                            "console_id": "12d736d95e0a7c31", "fw": "14.42"})
    h_pc = json.dumps({"ok": True, "version": "4.0.3", "lan_ip": "10.0.0.76", "companion_port": 0})
    base = "http://127.0.0.1:%d/%s?s=" % (http_port, page_name)
    out += [{"name": "auto: the tile", "ua": UA["ps5"], "w": 1280, "h": 720, "url": base + "tile", "wait": 2600,
             "early": EARLY.replace("__HEALTH__", h_console).replace("__START__", "null"), "measure": OPEN_STATE},
            {"name": "auto: start on", "ua": UA["ps5"], "w": 1280, "h": 720, "url": base + "on", "wait": 2600,
             "early": EARLY.replace("__HEALTH__", h_console).replace("__START__", '"1"'), "measure": OPEN_STATE},
            {"name": "auto: start off on a PC", "ua": UA["pc"], "w": 1280, "h": 720, "url": base + "pc", "wait": 2600,
             "early": EARLY.replace("__HEALTH__", h_pc).replace("__START__", '"0"'), "measure": OPEN_STATE},
            {"name": "auto: #hub on a PC", "ua": UA["pc"], "w": 1280, "h": 720, "url": base + "hash#hub", "wait": 2600,
             "early": EARLY.replace("__HEALTH__", h_pc).replace("__START__", "null"), "measure": OPEN_STATE},
            {"name": "auto: #hub on the tile", "ua": UA["ps5"], "w": 1280, "h": 720, "url": base + "tilehash#hub", "wait": 2600,
             "early": EARLY.replace("__HEALTH__", h_console).replace("__START__", "null"), "measure": OPEN_STATE}]
    return [s for s in out if only is None or s["name"] in only]


def _rows_of(cards):
    """The cards by row (their tops), each row its ids left to right."""
    rows = {}
    for c in cards:
        rows.setdefault(round(c["t"] / 4.0), []).append(c)
    return [[c["id"] for c in sorted(r, key=lambda c: c["l"])] for _t, r in sorted(rows.items())]


def judge_audit(rows, only=None):
    """[(ok, what, why)] - about the scenes that were run (all of them, or `only`)."""
    by = dict((r["name"], r) for r in rows)
    res = []
    if "__error" in by:
        return [(False, "the audit runs", by["__error"]["m"])]

    def want(n):
        return only is None or n in only

    def M(n):
        r = by.get(n) or {}
        return r.get("m") if isinstance(r.get("m"), dict) else {}

    for n in LAYOUT_SCENES:
        if not want(n):
            continue
        m = M(n)
        if not m or not m.get("vw"):
            res.append((False, "%s: measured" % n, by.get(n)))
            continue
        pc = n.startswith("pc")
        res.append((not m["err"], "%s: no error on the page" % n, m["err"]))
        res.append((m["open"] is True, "%s: the Hub is open" % n, m.get("open")))
        res.append((m["over"] <= 1 and m["wide"] <= 1 and m["headOver"] <= 1, "%s: the Hub never scrolls" % n, (m["over"], m["wide"], m["headOver"])))
        sh = m["sheet"]
        res.append((sh["l"] >= -1 and sh["t"] >= -1 and sh["r"] <= m["vw"] + 1 and sh["b"] <= m["vh"] + 1, "%s: the sheet is inside the screen" % n, sh))
        cs = m["cards"]
        outside = [c["id"] for c in cs if c["l"] < sh["l"] - 1 or c["r"] > sh["r"] + 1 or c["t"] < sh["t"] - 1
                   or c["b"] > sh["b"] + 1 or c["w"] < 40]
        lap = [(a["id"], b["id"]) for i, a in enumerate(cs) for b in cs[i + 1:]
               if a["l"] < b["r"] - 1 and b["l"] < a["r"] - 1 and a["t"] < b["b"] - 1 and b["t"] < a["b"] - 1]
        res.append((len(cs) == 7 and not outside and not lap, "%s: seven widgets, each inside the sheet, none over another" % n, (outside, lap, len(cs))))
        rs = _rows_of(cs)
        res.append((rs == [["console", "storage", "transfers"], ["launch", "running"], ["network", "games"]],
                    "%s: four columns in three full rows - This console, Storage and Transfers; Quick launch and Running now; PCs & consoles and Games" % n, rs))
        c1 = dict((c["id"], c) for c in cs)
        if "console" in c1 and "transfers" in c1:
            res.append((abs(c1["transfers"]["w"] - (2 * c1["console"]["w"] + (c1["storage"]["l"] - c1["console"]["r"]))) <= 2,
                        "%s: a wide widget takes two columns" % n, (c1["console"]["w"], c1["transfers"]["w"])))
        res.append((m["head"][-3:] == ["hubGear", "hubUpd", "closeHub"] and m["head"][0] == "hublogo",
                    "%s: the title bar - our icon first; Customize, Updates, then the X last" % n, m["head"]))
        res.append((m["logo"]["src"] == "assets/favicon.png" and m["logo"]["nat"] == 128 and 26 <= m["logo"]["w"] <= 36,
                    "%s: our own icon, 128 px drawn at about 30" % n, m["logo"]))
        res.append((m["x"]["r"] <= sh["r"] + 1, "%s: the X is inside the sheet" % n, m["x"]))
        res.append((m["chips"] == 0 and m["foot"] is False, "%s: no chip row, no footer" % n, (m["chips"], m["foot"])))
        res.append((m["ip"] == "10.0.0.102:8710" and m["con"].endswith("PS5 2"),
                    "%s: this console is the one %s - its address once, as ip:port" % (n, "the page is about" if pc else "that served the page"), (m["ip"], m["con"])))
        cnt = m["count"]
        res.append((cnt["ip"] == 1 and cnt["name"] == 1 and cnt["fw"] == 1 and cnt["ver"] == 1 and cnt["updates"] <= 2,
                    "%s: each fact once - the address, the name, the firmware" % n, cnt))
        res.append(("A game for the other PS5" not in " ".join(m["workNames"]) and "Leonida Menu" in m["workNames"],
                    "%s: transfers are this console's" % n, m["workNames"]))
        res.append((any("Transferring" in w and "GB of" in w for w in m["work"]) and any("Installing" in w for w in m["work"]),
                    "%s: a package says it is on its way, with its bytes, and the next is installing" % n, m["work"]))
        res.append((m["upd"]["n"] == "2" and m["upd"]["hot"] is True and m["upd"]["aria"] == "2 updates",
                    "%s: the Updates button counts what the panel's badge counts" % n, m["upd"]))
        res.append((m["title"]["cut"] is False and m["title"]["word"] is True,
                    "%s: the title bar says MUTANT HUB in full, and Updates in words" % n, m["title"]))
        res.append((m["games"][:3] == ["3", "2", False] and m["games"][3] == "Installed on your consoles" and m["games"][4] == "Game updates",
                    "%s: the games as the library counts them - with several consoles every one's, said so - and the game updates waiting" % n,
                    m["games"]))
        res.append(("PS5 2" not in m["netNames"] and "PS5" in m["netNames"] and "DESKTOP-LIVING" in m["netNames"]
                    and "CASITA" in m["netNames"], "%s: PCs & consoles: the PC, the other PC and the other consoles - never this one" % n, m["netNames"]))
        res.append((any("was 13.52" in x and "offline" in x and "answered" in x for x in m["net"]),
                    "%s: ...one offline says its kept firmware as such and when it last answered" % n, m["net"]))
        res.append(("Payload Manager" in m["running"] and "Kraken Mount" not in m["running"] and "PKG MUTANT SHOP" not in m["running"],
                    "%s: Running now: what runs and is not pinned - never ours" % n, m["running"]))
        if n.endswith("1280x720") and not pc:
            res.append((len(m["fav"]) == 8 and m["focus"] == "kraken-mount", "%s: eight pinned payloads, and the D-pad on the first" % n, (m["fav"], m["focus"])))
            res.append(((m.get("guard") or {}).get("before") == "kraken-mount" and (m.get("guard") or {}).get("after") == "kraken-mount",
                        "%s: a D-pad step behind the sheet comes back to where it was" % n, m.get("guard")))
        if n.endswith("1920x1080"):
            lm = [f for f in m["fav"] if f[0] == "leonida-menu"]
            res.append((len(m["fav"]) == 8 and lm and "dim" in lm[0][1] and lm[0][2] == "Not for this firmware",
                        "%s: a pinned build this firmware refuses stays, dimmed, saying why" % n, m["fav"]))
        if n.startswith("ps4"):
            res.append((m["anim"] == ["none", "none"] and m["blur"] == 0, "%s: nothing animates, nothing is blurred" % n, (m["anim"], m["blur"])))
        if pc:
            res.append((any(r.startswith("/api/payloads?console=ps5-1") for r in m["req"]), "%s: its payloads are asked for by its id" % n,
                        [r for r in m["req"] if r.startswith("/api/payloads")]))
            res.append((m["store"][:3] == ["Internal SSD", "Extended (ext1)", "USB0"], "%s: ...its drives are PS5 2's" % n, m["store"]))
    if want("phone 390x844"):
        m = M("phone 390x844")
        if not m or not m.get("cards"):
            res.append((False, "phone 390x844: measured", by.get("phone 390x844")))
        else:
            lefts = set(round(c["l"]) for c in m["cards"])
            widths = set(round(c["w"]) for c in m["cards"])
            res.append((len(lefts) == 1 and len(widths) == 1, "phone 390x844: one column, every widget the same width", m["cards"]))
            res.append((abs(m["sheet"]["w"] - m["vw"]) <= 1 and m["wide"] <= 1 and m["headOver"] <= 1 and m["x"]["r"] <= m["vw"] + 1,
                        "phone 390x844: the sheet is the whole width, nothing sideways, the X on the screen", (m["sheet"], m["wide"], m["x"])))
            res.append((not m["err"], "phone 390x844: no error on the page", m["err"]))
            res.append((m["title"]["cut"] is False, "phone 390x844: MUTANT HUB in full in the title bar", m["title"]))
    if want("phone in Spanish 390x844"):
        n = "phone in Spanish 390x844"
        m = M(n)
        if not m or "title" not in m:
            res.append((False, "%s: measured" % n, by.get(n)))
        else:
            res.append((m["title"]["lang"] == "es" and m["title"]["cut"] is False and m["wide"] <= 1 and m["headOver"] <= 1 and not m["err"],
                        "%s: a long word for Updates (Actualizaciones) gives way - MUTANT HUB stays whole, nothing goes sideways" % n,
                        (m["title"], m["wide"], m["headOver"], m["err"])))
    for n in PROGRESS_SCENES:
        if not want(n):
            continue
        m = M(n)
        if not m or "t2" not in m:
            res.append((False, "%s: measured" % n, by.get(n)))
            continue
        t0, t1, t2 = " | ".join(m["t0"]), " | ".join(m["t1"]), " | ".join(m["t2"])
        res.append(("MSG-ENGLISH" not in t0 + t1 + t2, "%s: no row says the PC's own English" % n, t2))
        res.append((m["req"] == 0 and t0 != t1 and t1 != t2,
                    "%s: drawn again from the queue's own answers - no request of the Hub's own" % n, (m["req"], t0, t1, t2)))
        res.append((m["over"] <= 1, "%s: the Hub never scrolls" % n, m["over"]))
        res.append(("/s" not in t0 and "/s" not in t1,
                    "%s: no speed before two changes are seen - the first reading is a number, not a moment" % n, [t0, t1]))
        if n == PROGRESS_SCENES[0]:
            res.append(("Downloading" in t2 and "3.0 MB of 5.0 MB" in t2 and "/s" in t2 and "left" in t2,
                        "%s: a PC's download: its bytes, its speed and the time left" % n, t2))
            res.append(("Astro Bot" in t2 and "Transferring" in t2 and "GB of 30 GB" in t2, "%s: a package on its way: its bytes on its scale" % n, t2))
            res.append(("Wolverine" in t2 and "GB of 99 GB" in t2, "%s: a backup on its way: its bytes on 0-99" % n, t2))
            res.append((m["more"] == ["+1 more"], "%s: what does not fit is +N more" % n, m["more"]))
        else:
            res.append(("Kraken Mount" in t2 and "Downloading" in t2 and "4.0 MB of 10.0 MB" in t2 and "/s" in t2 and "left" in t2,
                        "%s: the console's own download: its bytes, its speed and the time left" % n, t2))
            res.append(("Receiving 3 files" in t2 and "Moving a game to another drive" in t2,
                        "%s: what it receives and what it moves are rows of their own" % n, t2))
            res.append(("Some Game" in t2 or m["more"] == ["+1 more"], "%s: ...and a failed row is there, or counted" % n, (t2, m["more"])))
    for n in ("edit 1280x720", "edit on a PC 1366x768"):
        if not want(n):
            continue
        m = M(n)
        if not m or "enter" not in m:
            res.append((False, "%s: measured" % n, by.get(n)))
            continue
        e = m["enter"]
        res.append((e["edit"] is True and e["top"] == "hubedit" and e["cls"] and e["done"] and not e["gear"] and not e["upd"] and e["tray"],
                    "%s: the gear opens the edit page - a history entry of its own, Done in the title bar, the tray under the widgets" % n, e))
        res.append((e["ctl"] == 28 and e["favsLocked"] and e["linksShown"] == 0 and e["focus"] == ["console", "next"]
                    and e["firstPrev"] is True and e["lastNext"] is True,
                    "%s: four buttons a widget, nothing of what they say can be pressed, the D-pad on the first one that can" % n, e))
        res.append((e["over"] <= 1, "%s: the edit page never scrolls" % n, e["over"]))
        x = m["next"]
        res.append((x["ids"][:2] == ["storage", "console"] and x["kept"][:2] == ["storage", "console"] and x["focus"] == ["console", "next"],
                    "%s: later moves it, keeps it at once, and the D-pad stays on what it pressed" % n, x))
        x = m["hide"]
        res.append(("games" not in x["ids"] and "games" not in x["kept"] and x["chips"] == ["Games"] and x["focus"] == ["games", "show"],
                    "%s: hide puts it in the tray, the D-pad on its button there" % n, x))
        x = m["show"]
        res.append(("games" in x["ids"] and x["chips"] == 0 and x["focus"][0] == "games", "%s: ...one press shows it again" % n, x))
        x = m["wide"]
        res.append((x["w2"] is True and x["pressed"] == "true" and x["focus"] == ["storage", "wide"],
                    "%s: wide makes it two columns" % n, x))
        x = m["drop"]
        res.append((x["ids"].index("running") < x["ids"].index("console"), "%s: a widget dropped on another takes its place" % n, x))
        x = m["reset"]
        res.append((x["ids"] == ["console", "storage", "transfers", "launch", "running", "network", "games"] and x["wide"] == 5,
                    "%s: Reset layout puts every widget back" % n, x))
        x = m["out"]
        res.append((x["edit"] is False and x["open"] is True and x["stack"] == ["hub"] and x["ctl"] == 0 and x["favsFree"] and x["gear"]
                    and x["focus"] == [None, "hubGear"],
                    "%s: Escape ends the edit page - back on the Hub, its buttons gone, what the widgets say pressable again, the D-pad on the gear" % n, x))
    for n in ("settings 1280x720", "settings on the console 1280x720"):
        if not want(n):
            continue
        m = M(n)
        if not m or "open" not in m:
            res.append((False, "%s: measured" % n, by.get(n)))
            continue
        x = m["open"]
        res.append((x["sec"] == "hub" and x["shown"] and x["rows"] == ["console", "storage", "transfers", "launch", "running", "network", "games"]
                    and x["navs"] == 10 and x["sw"] == "false",
                    "%s: Settings > Mutant Hub - the tenth section - lists the seven widgets in the Hub's order, the start switch off" % n, x))
        res.append((x["over"] <= 1 and x["navOver"] <= 1, "%s: neither the section nor the list of sections scrolls" % n, x))
        res.append((x["sum"] == "7 of 7 widgets", "%s: its summary in the list" % n, x["sum"]))
        x = m["banner"]
        res.append((x == {"hub": False, "other": m["ro"], "back": False} and m["ro"] is (n != "settings 1280x720"),
                    "%s: %s" % (n, "a console's own page: no read-only banner over this section - what it holds is kept here - and the banner on the others"
                                   if n != "settings 1280x720" else "a PC's page: no read-only banner at all"), (m["ro"], x)))
        x = m["down"]
        res.append((x["rows"][:2] == ["storage", "console"] and x["kept"][:2] == ["storage", "console"] and x["focus"] == ["console", "down"],
                    "%s: a row moved down is kept at once - the same layout the Hub's edit page writes - and the D-pad stays on it" % n, x))
        x = m["hide"]
        res.append((x["sum"] == "6 of 7 widgets" and x["on"] == "false", "%s: a widget's Show switch" % n, x))
        x = m["start"]
        res.append((x["ls"] == "1" and x["sw"] == "true" and x["sum"].endswith("opens at start"), "%s: Open the Hub when the app starts, kept on this device" % n, x))
        x = m["pick"]
        res.append((x["stack"] == ["settings", "hub", "hubpick"] and x["pick"] is True and x["onTop"] is True,
                    "%s: Choose quick-launch payloads opens the picker over Settings" % n, x))
        x = m["back"]
        res.append((x["stack"] == ["settings"] and x["hub"] is False and x["settings"] is True, "%s: ...and Done goes back to Settings" % n, x))
        res.append((not m.get("err"), "%s: no error on the page" % n, m.get("err")))
    # (4.0.4 fix) Settings' picker, then a press that takes the Hub's place: what it opens stays
    where = dict((x[0], x[4]) for x in PICK_GO)
    for n in PICK_SCENES:
        if not want(n):
            continue
        m = M(n)
        if not m or "after" not in m:
            res.append((False, "%s: measured" % n, by.get(n)))
            continue
        p, a, w = m["pick"], m["after"], where[n]
        res.append((p["pickBack"] is True and p["stack"][:1] == ["settings"] and p["stack"][-2:] == ["hub", "hubpick"] and p["upd"] is False,
                    "%s: Settings' picker - with no Updates in its title bar, as on the edit page" % n, p))
        if w == "hubUpd":
            good = a["stack"] == ["phb"] and a["phb"] and a["ups"] and not a["hub"]
            what = "...a press of Updates opens Payloads & Homebrews on its Updates drawer, and it stays - no empty screen"
        elif w == "mnPhb":
            good = a["stack"] == ["phb"] and a["phb"] and not a["hub"]
            what = "...the Payloads tab opens the panel, and it stays - not the library"
        elif w == "mnSend":
            good = a["stack"] == ["send"] and a["send"] and not a["hub"]
            what = "...the Send tab opens Send, and it stays - not the library"
        else:
            good = a["stack"] == ["settings"] and a["settings"] and not a["insec"] and not a["hub"]
            what = "...the Settings tab goes back to Settings' list - it does not close Settings"
        res.append((good, "%s: %s" % (n, what), a))
        res.append((not m.get("err"), "%s: no error on the page" % n, m.get("err")))
    n = "edit order 1366x768"
    if want(n):
        m = M(n)
        if not m or not m.get("steps"):
            res.append((False, "%s: measured" % n, by.get(n)))
        else:
            seen = [[i for r in _rows_of(s["cards"]) for i in r] for s in m["steps"]]
            lists = [s["list"] for s in m["steps"]]
            gi = [x.index("games") if "games" in x else -1 for x in seen]
            res.append((len(seen) == 5 and seen == lists,
                        "%s: what is drawn is the order that was set, left to right and down - with Storage wide and Games narrow" % n, (seen, lists)))
            res.append((m["lastNext"] is True and gi == [6, 5, 4, 3, 2],
                        "%s: ...so each Move earlier moves Games one place on the screen, and Move later is off where it is last there" % n,
                        (gi, m["lastNext"])))
    n = "phone: menu - edit page - Settings 390x844"
    if want(n):
        m = M(n)
        if not m or "set" not in m:
            res.append((False, "%s: measured" % n, by.get(n)))
        else:
            res.append((m["menu"]["row"] is True and m["menu"]["open"] is True and m["esc"] == {"open": False, "focus": "mobMore"},
                        "%s: the ... menu's Mutant Hub - Escape gives the focus back to the ..., not to the page" % n, (m["menu"], m["esc"])))
            res.append((m["edit"]["editing"] is True and m["edit"]["wide"] == 0 and m["edit"]["ops"] == 21,
                        "%s: on one column the edit page offers no Wide - it would change nothing - and each widget's other three" % n, m["edit"]))
            res.append((m["set"] == {"wide": 0, "show": 7, "heads": 1, "rows": 7},
                        "%s: ...nor Settings > Mutant Hub: seven rows with their Show, no Wide switch and no Wide heading" % n, m["set"]))
            res.append((not m.get("err"), "%s: no error on the page" % n, m.get("err")))
    n = "games press 1366x768"
    if want(n):
        m = M(n)
        if not m or "inst" not in m:
            res.append((False, "%s: measured" % n, by.get(n)))
        else:
            h, u, i = m["hub"], m["upd"], m["inst"]

            def num(x):
                return int(x) if str(x).isdigit() else -1
            res.append((h == {"inst": "3", "upd": "2", "instL": "Installed on your consoles", "updL": "Game updates"},
                        "%s: the Games widget about PS5 2 of three consoles: every console's games, as the library counts them, said so" % n, h))
            res.append((u["shown"] == num(h["upd"]) and i["shown"] == num(h["inst"]) and u["cards"] == u["shown"] and i["cards"] == i["shown"],
                        "%s: ...and each press shows that many in the library - the number on the widget is what its press shows" % n, (h, u, i)))
            res.append((u["filter"] == "updates" and i["filter"] == "installed" and u["plat"] == i["plat"] == "all"
                        and u["search"] == i["search"] == "" and u["q"] == i["q"] == "" and not u["hub"] and not i["hub"]
                        and m["before"]["plat"] == "PS4" and m["before"]["search"] == "One",
                        "%s: ...on every platform and with no search - a tab and a search left from before showed fewer" % n, (m["before"], u, i)))
            res.append((not m.get("err"), "%s: no error on the page" % n, m.get("err")))
    # (4.0.4) the Games labels in every language: never cut, two lines at most in their buttons, the Hub not scrolling
    for n in GLABEL_SCENES:
        if not want(n):
            continue
        m = M(n)
        if not m or not isinstance(m.get("res"), list):
            res.append((False, "%s: measured" % n, by.get(n)))
            continue
        phone = "phone" in n
        lays = ("def",) if phone else ("def", "nar")
        cut, tall, out, scroll, lay = [], [], [], [], []
        for x in m["res"]:
            for k in lays:
                g = x.get(k)
                if not isinstance(g, dict):
                    cut.append((x.get("lang"), k, "not measured"))
                    continue
                for f in ("inst", "upd"):
                    lb = g[f]
                    if lb["sw"] > lb["cw"] + 1 or lb["word"] > lb["room"] + 1:
                        cut.append((x["lang"], k, lb["t"], "%d/%d px, its longest word %d of %d" % (lb["sw"], lb["cw"], lb["word"], lb["room"])))
                    if lb["lines"] > 2 or lb["sh"] > lb["ch"] + 1:
                        tall.append((x["lang"], k, lb["t"], "%d lines" % lb["lines"]))
                    if not lb["inBox"] or not lb["inCard"]:
                        out.append((x["lang"], k, lb["t"], "in its button %s, the button in the widget %s" % (lb["inBox"], lb["inCard"])))
                if not phone and g["over"] > 1:
                    scroll.append((x["lang"], k, g["over"]))
                if not phone and k == "def" and g["rows"] != DEFAULT_ROWS:
                    lay.append((x["lang"], g["rows"]))
        langs = [x.get("lang") for x in m["res"]]
        res.append((langs == ALL_LANGS, "%s: the Games widget measured in every language (%d)" % (n, len(ALL_LANGS)), langs))
        res.append((not cut, "%s: no word of \"Installed on your consoles\" or \"Game updates\" is cut short or wider than its button, in "
                             "any language - %s" % (n, "on a phone's one column" if phone else "the default layout and Games narrow"), cut[:8]))
        res.append((not tall and not out, "%s: ...each on two lines at most, inside its button, the button inside the widget" % n,
                    (tall + out)[:8]))
        if not phone:
            res.append((not scroll and not lay, "%s: ...and the Hub never scrolls - the default layout in its three full rows - in "
                                                "any language" % n, (scroll + lay)[:8]))
        res.append((m.get("open") is True and not m.get("err"), "%s: no error on the page" % n, m.get("err")))
    # (4.0.4) a press kept through Customize: made back on the Hub, dropped by a way out of it
    where = dict((x[0], x[4]) for x in PEND_GO)
    for n in PEND_SCENES:
        if not want(n):
            continue
        m = M(n)
        if not m or "after" not in m:
            res.append((False, "%s: measured" % n, by.get(n)))
            continue
        a, w = m["after"], where[n]
        res.append((m["tile"] == "ps5debug-ng" and m["kept"] is True and m["editing"] is True
                    and m["during"] == {"pend": True, "runs": 0, "sent": 0},
                    "%s: a press before this console's payloads are read is kept through Customize - nothing sent under the edit page" % n,
                    m))
        if w == "hubEditDone":
            good = a == {"runs": 1, "sent": 1, "hub": True, "stack": ["hub"]}
            what = "...Done goes back on the Hub, and the press is made there, once"
        elif w == "closeHub":
            good = a == {"runs": 0, "sent": 0, "hub": False, "stack": []}
            what = "...the X leaves the Hub and the press goes with it - nothing sent, nothing said - as from the Hub's own page"
        else:
            good = a == {"runs": 0, "sent": 0, "hub": False, "stack": ["phb"]}
            what = "...a tab of the phone's bar takes the Hub's place and the press goes with it - nothing sent, nothing said"
        res.append((good, "%s: %s" % (n, what), a))
        res.append((not m.get("err"), "%s: no error on the page" % n, m.get("err")))
    for n, want_open, what in (("auto: the tile", False, "the PS5's tile does not open it by itself"),
                               ("auto: start on", True, "Settings' switch on: the start of the page opens it"),
                               ("auto: start off on a PC", False, "switched off, a PC's page does not open it"),
                               ("auto: #hub on a PC", True, "#hub opens it on a PC"),
                               ("auto: #hub on the tile", True, "#hub opens it on the console's own page")):
        if not want(n):
            continue
        m = M(n)
        res.append((bool(m) and m.get("vw", 0) > 0 and m.get("open") is want_open and m.get("shown") is want_open, "auto: " + what, m))
        if want_open:
            # (4.0.4 fix) the browser went to the <div> #hub names as the page loaded, and the focus fell to the page
            res.append((bool(m) and m.get("inHub") is True, "auto: %s - and the D-pad starts in it, not on the page behind" % what, m))
    return res


# (old, new, the scenes it is about)
P_AUDIT = [
    ("#hub .hubcard.w2{grid-column:span 2}\n", "", ("ps5 1280x720",)),
    ("#hub .hubgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));", "#hub .hubgrid{display:grid;grid-template-columns:minmax(0,1fr);", ("pc 1366x768",)),
    ("html.pmob #hub .hubcard.w2{grid-column:auto}\n", "", ("phone 390x844",)),
    (".ps4 #hub .hubsheet,.ps4 #hub .hubcard{animation:none}\n", "", ("ps4 1280x720",)),
    ("    try{ hubAutoMaybe(); }catch(e){}\n", "", AUTO_SCENES),
    ("  if(b) phbFocusOn(b); else hubFocusFirst();\n", "", ("ps5 1280x720",)),
    ('  if(c && c!=="all" && state.consoleById && state.consoleById[c]) return c;\n', "", ("pc 1280x720",)),
    ("    PHB.console=me;\n", "", ("pc 1280x720",)),
    ("  try{ if(HUB.open) hubWorkPaint(); }catch(_h){}\n", "", PROGRESS_SCENES),
    ("  phbFocusOn(f||$(\"#hubEditDone\"));\n}\nfunction hubEditFind(", "}\nfunction hubEditFind(", ("edit 1280x720",)),
    ("#hub.modal{z-index:62}\n", "", ("settings 1280x720",)),
    ("    hubLayoutSave(n);\n    setPaintHub(id,op);\n", "    setPaintHub(id,op);\n", ("settings 1280x720",)),
    ('cn.style.display=setReadOnly()&&API!==null&&SET.sec!=="hub"?"":"none";', 'cn.style.display=setReadOnly()&&API!==null?"":"none";',
     ("settings on the console 1280x720",)),
    ("  try{ setPaintBanner(); }catch(e){}\n", "", ("settings on the console 1280x720",)),
    ('    if(h2.scrollWidth>h2.clientWidth+1) up.classList.add("short");\n', "", ("phone in Spanish 390x844",)),
    ("#hub .hubupd.short .lbl{display:none}\n", "#hub .hubupd .lbl{display:none}\n", ("ps5 1280x720",)),
    # (4.0.4 fix) H1: both halves of Settings' picker's step back out at once (mobGo's and the step's own guard - each alone is
    # held by part 1); Updates shown on the picker again
    ([("  try{ HUB.pickBack=false; HUB.closeAll=false; }catch(x){}\n", ""),
      ('setTimeout(function(){ if(state.panelStack[state.panelStack.length-1]==="hub") dismissPanel(); },0);', "setTimeout(dismissPanel,0);")],
     None, PICK_SCENES),
    ("#hub.picking .hubgear,#hub.picking .hubupd{display:none}", "#hub.picking .hubgear{display:none}", ("pick: Updates 1366x768",)),
    # H6: packed densely again; Wide offered on the phone's one column
    ("#hub .hubgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;",
     "#hub .hubgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));grid-auto-flow:row dense;gap:12px;", ("edit order 1366x768",)),
    ("html.pmob #hub .hedit button[data-op=wide],html.pmob #sec-hub .hubwr [data-op=wide],html.pmob #sec-hub .hubwh span:first-child{display:none}\n",
     "", ("phone: menu - edit page - Settings 390x844",)),
    # I3: the ... menu's row hands no opener
    ('  row("hub",t("hub_title"),function(){ hubOpen($("#mobMore")); });\n', '  row("hub",t("hub_title"),function(){ hubOpen(); });\n',
     ("phone: menu - edit page - Settings 390x844",)),
    # H4: this console's own count again; the press keeps a tab and a search; "Installed" for every console's
    ("    st=stateOf(g);\n", "    st=stateOfOn(g,hubSelf().id);\n", ("games press 1366x768",)),
    ('    try{ if(q && q.value) q.value=""; state.search=""; }catch(e){}\n    try{ if(p && state.plat!=="all") p.click(); }catch(e){}\n', "",
     ("games press 1366x768",)),
    ('hubTxt("hubGInstL",t(many?"hub_g_inst_all":"installed"));', 'hubTxt("hubGInstL",t("installed"));', ("games press 1366x768",)),
    # H3: the first reading kept as a moment - a speed after one change
    ("  if(s[s.length-1][1]!==done){ if(s[0][2]) s.length=0; s.push([now,done]); }\n", "  if(s[s.length-1][1]!==done) s.push([now,done]);\n",
     PROGRESS_SCENES),
    # I2: no focus put back after #hub
    ('    try{ window.addEventListener("load",function(){ setTimeout(hubFocusBack,0); }); }catch(e){}\n    setTimeout(hubFocusBack,700);\n', "",
     HASH_SCENES),
    # (4.0.4) the Games labels on one line with an ellipsis again; the three languages whose words did not fit two lines of
    # a narrow widget's button back to them (German and Greek took three lines, Swedish's one word was wider than the button)
    ("#hub .hstat span{max-width:100%;font-size:11.5px;line-height:1.3;color:var(--muted);white-space:normal;overflow-wrap:break-word}",
     "#hub .hstat span{max-width:100%;font-size:11.5px;line-height:1.3;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}",
     ("games labels: phone 390x844", "games labels: pc 1366x768")),
    ([("lang/de.js", 'hub_g_inst_all:"Installiert auf deinen Konsolen"', 'hub_g_inst_all:"Auf deinen Konsolen installiert"'),
      ("lang/el.js", 'hub_g_inst_all:"\u0395\u03b3\u03ba\u03b1\u03c4\u03b5\u03c3\u03c4\u03b7\u03bc\u03ad\u03bd\u03b1 \u03c3\u03c4\u03b9\u03c2 '
                     '\u03ba\u03bf\u03bd\u03c3\u03cc\u03bb\u03b5\u03c2"',
       'hub_g_inst_all:"\u0395\u03b3\u03ba\u03b1\u03c4\u03b5\u03c3\u03c4\u03b7\u03bc\u03ad\u03bd\u03b1 \u03c3\u03c4\u03b9\u03c2 '
       '\u03ba\u03bf\u03bd\u03c3\u03cc\u03bb\u03b5\u03c2 \u03c3\u03b1\u03c2"'),
      ("lang/sv.js", 'hub_g_upd:"Uppdateringar f\u00f6r spel"', 'hub_g_upd:"Speluppdateringar"')],
     None, ("games labels: pc 1366x768",)),
    # (4.0.4) leaving the Hub from its edit page made the press it kept - by the X (hubClose), by a tab of the phone's bar
    ("  HUB.pend=null;\n  dismissPanel();\n}", "  dismissPanel();\n}", ("pend: X on the edit page 1366x768",)),
    ("  try{ HUB.pend=null; }catch(x){}\n", "", ("pend: phone's Payloads tab on the edit page 390x844",)),
]


def _edits(old, new):
    """A perturbation's edits: one (old, new), or a list of them made together. An edit of three - (a file of web/, old, new) -
    is made in that file of the staged copy (a language's words) and put back after."""
    return list(old) if isinstance(old, list) else [(old, new)]


def stage_web():
    """A copy of web/ in a temporary folder: the pages are served and opened from there, and a perturbed page is written
    there - never into the repository's own web/, where a run that is killed would leave it for a bundle to ship."""
    tmp = tempfile.mkdtemp(prefix="pms-hub-stage-")
    web = os.path.join(tmp, "web")
    shutil.copytree(os.path.join(ROOT, "web"), web)
    return tmp, web


def audit_run(web, page_name, chrome, only=None, shots=""):
    st = Static(web)
    tmp = tempfile.mkdtemp(prefix="pms-hub-audit-")
    try:
        cfg = {"chrome": chrome, "port": free_port(), "prof": os.path.join(tmp, "prof"), "out": os.path.join(tmp, "out.json"),
               "scenes": scenes(web, page_name, st.port, only), "shots": shots.replace("\\", "/") if shots else ""}
        cf, js = os.path.join(tmp, "cfg.json"), os.path.join(tmp, "audit.mjs")
        io.open(cf, "w", encoding="utf-8").write(json.dumps(cfg))
        io.open(js, "w", encoding="utf-8").write(AUDIT_JS)
        r = subprocess.run(["node", js, cf], capture_output=True, encoding="utf-8", errors="replace", timeout=900)
        if not os.path.isfile(cfg["out"]):
            return [{"name": "__error", "m": (r.stderr or r.stdout or "no output")[:800]}]
        return json.load(io.open(cfg["out"], encoding="utf-8"))
    finally:
        st.close()
        if not rm_tree(tmp):
            print("test_hub: could not remove %s" % tmp)


def run_audit(html):
    chrome = chrome_path()
    if not chrome:
        print("test_hub: no Chrome or Edge on this PC - the layout audit was not run")
        return
    t0 = time.time()
    stage, web = stage_web()
    try:
        if SHOTS:
            os.makedirs(SHOTS, exist_ok=True)
        rows = audit_run(web, "index.html", chrome, shots=SHOTS)
        for good, what, why in judge_audit(rows):
            ok(good, "audit: " + what, why)
        for i, (old, new, only) in enumerate(P_AUDIT):
            bad, matched, files = html, True, {}
            for ed in _edits(old, new):
                fn, o1, n1 = ed if len(ed) == 3 else (None, ed[0], ed[1])
                if fn and fn not in files:
                    files[fn] = [io.open(os.path.join(web, fn), encoding="utf-8", newline="").read()] * 2
                src = files[fn][1] if fn else bad
                n = src.count(o1)
                ok(n == 1, "the audit perturbation still matches its text", "%r found %d times" % (o1[:80], n))
                if n != 1:
                    matched = False
                    break
                if fn:
                    files[fn][1] = src.replace(o1, n1, 1)
                else:
                    bad = src.replace(o1, n1, 1)
            if not matched:
                continue
            what = " + ".join(ed[-2].strip()[:60] for ed in _edits(old, new))
            name = ".hub-audit-%d-%d.html" % (os.getpid(), i)
            io.open(os.path.join(web, name), "w", encoding="utf-8", newline="\n").write(bad)
            try:
                for fn, (_was, now) in files.items():
                    io.open(os.path.join(web, fn), "w", encoding="utf-8", newline="").write(now)
                rows2 = audit_run(web, name, chrome, only)
            finally:
                for fn, (was, _now) in files.items():
                    io.open(os.path.join(web, fn), "w", encoding="utf-8", newline="").write(was)
            red = [w for g, w, _y in judge_audit(rows2, only) if not g]
            if VERBOSE:
                print("    PERTURBED (audit) %s -> %s" % (what, "; ".join(red)[:300] or "NOTHING"))
            ok(bool(red), "audit: noticed when %r is broken" % what)
    finally:
        if not rm_tree(stage):
            print("test_hub: could not remove %s" % stage)
    print("test_hub: the layout audit took %.0f s" % (time.time() - t0))


def kstuff_prefix():
    cat = json.load(io.open(os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8"))
    ks = [x for x in cat.get("items") or [] if x.get("id") == "kstuff-ng" and x.get("platform") == "PS5"]
    if not ks:
        return None
    return "var KS=%s;\nvar KCAT={items:[KS],fw_known:%s};\n" % (json.dumps(ks[0]), json.dumps(cat.get("fw_known") or {}))


def main():
    print("test_hub")
    html = io.open(PAGE, encoding="utf-8").read()
    page = L.Page(html)
    en = page.en()
    check("the open rule", page, html, OPEN, judge_open, P_OPEN)
    check("the store", page, html, STORE, judge_store, P_STORE)
    check("layout", page, html, LAYOUT, judge_layout, P_LAYOUT)
    check("quick launch", page, html, FAVS, judge_favs, P_FAVS)
    kp = kstuff_prefix()
    ok(kp is not None, "the catalogue has the Kstuff-NG entry the two-builds case reads")
    if kp:
        check("two builds", page, html, kp + KSTUFF, judge_kstuff, P_KSTUFF)
    check("running now", page, html, RUNNING, judge_running, P_RUNNING, HUB_FNS, TGT_PRE)
    check("transfers", page, html, QUEUE, lambda o: judge_queue(o, en), P_QUEUE)
    check("the speed after the Hub is shut and opened again", page, html, REOPEN, judge_reopen, P_REOPEN, REOPEN_FNS, REOPEN_PRE)
    check("facts", page, html, MISC, judge_misc, P_MISC)
    tcheck("which console", page, html, TARGET, judge_target, P_TARGET)
    tcheck("a load in flight", page, html, RACE, lambda o: judge_race(o, en), P_RACE)
    tcheck("updates", page, html, UPS_A, judge_ups_a, P_UPS_A)
    tcheck("updates, adopted early", page, html, UPS_B, judge_ups_b, P_UPS_B)
    tcheck("feeds", page, html, TICK, judge_tick, P_TICK)
    tcheck("press", page, html, PRESS, lambda o: judge_press(o, en), P_PRESS)
    tcheck("a press kept through Customize", page, html, PEND_EDIT, judge_pend_edit, P_PEND_EDIT)
    check("the picker's way back", page, html, PICKBACK, judge_pickback, P_PICKBACK, ["closeTopPanel"], PICKBACK_PRE)
    check("a press in the Hub's place", page, html, MOBGO, judge_mobgo, P_MOBGO, ["mobGo"], MOBGO_PRE)
    tcheck("picker", page, html, PICK, lambda o: judge_pick(o, en), P_PICK)
    tcheck("D-pad", page, html, FOCUS, judge_focus, P_FOCUS)
    run_wiring(html)
    if "--no-audit" not in sys.argv:
        run_audit(html)
    print("test_hub: %s (%d checks)" % ("FAIL" if L._fails else "OK", L._n[0]))
    return 1 if L._fails else 0


if __name__ == "__main__":
    sys.exit(main())
