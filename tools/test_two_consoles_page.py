#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: the page with two consoles of one platform (4.0.3, CONTRACT 1.1-1.3, 1.6, 1.9, 1.10).

    python tools/test_two_consoles_page.py          the checks (about a minute and a half)
    python tools/test_two_consoles_page.py -v       ...and what each perturbation turned red
    python tools/test_two_consoles_page.py --audit  headless Chrome (about five minutes): Settings with three cards and the
                                                    Updates drawer's heading, in every language (--only settings|drawer,
                                                    --langs en,pl for a part)

THE DEFECT THIS EXISTS FOR (4.0.3): with a PS5 on 13.60 and a second PS5 on 14.42 both on, an update did not always go
to the console it was for, the page showed both consoles at one moment and only one at the next, and nothing said which
console a press was sent to. The page had eight separate notions of "the console", and nothing kept them together.

WHAT HOLDS NOW, each lifted out of web/index.html and RUN in node against a fake fleet (a house with two PS5s and a PS4:
"ps5" PS5 on 13.60, "ps5-1" PS5 2 on 14.42, "ps4" PS4, off), on the node harness of tools/test_phb_lanes.py:

    N1   curResolve's order: a choice made in this session -> the console that served the page (by console id, by its own
         address - the PS5 tile opens 127.0.0.1) -> the pick remembered on a PC's page -> the only one awake -> the first
    N2   curSet broadcasts: the header's picker, the Payloads panel's tab and its next load, the drives strip, the grid's
         installed titles, the remembered pick - and a Payloads tab click is the header's choice too
    N3   the panel opens on the header's console, and a load with no tab known asks for it on a PC's lane
    N4   the pill on PS5 2's own page names PS5 2 (10.0.0.102), not the first PS5
    N5   online:null is "checking" - no dot, no "offline" in the picker, the pill or the install picker; a null look after an
         answer keeps the answer, and the picker is not rebuilt
    N6   press bodies: an Update or a Get names the console and nothing else; "Also on" adds also:[id]; Update all says
         auto:1; the PC's targets are said by name (a 4.0.2 PC's ids and a 4.0.3 PC's {id,name,fw} alike)
    N7   the drawer's header and the facts line name "PS5 2 (14.42)", and each row offers "Also on <console>" the PC names
    N8   Settings: a card per console (three for this fleet); Find puts an address PS5 2 holds under PS5 2's card as
         "already set up", never into the PS5's box; an unheld PS5 is "Use for PS5" or "Add as another PS5"; a hand edit of
         PS5 2's box saves by its id; an address another card holds is refused by name
    N9   Stop all homebrew and the helpers' auto-start name the console (?console=) (4.0.4: the header's shortcut, which
         followed that console, is gone)
    N10  delete, clean reinstall, rest and second-copy questions and the install toast name the console (two of a kind)
    N11  a storage answer that did not come keeps the strip, and a late answer about the console just left is dropped
    N12  ONE CONSOLE OF EACH KIND READS AS 4.0.2: the pill, the tabs, the drawer's header, the facts line, the confirms, the
         install toast and the press bodies are 4.0.2's words exactly (the 4.0.2 outputs are written below, measured on
         master 2626416 with this same scenario); "All consoles" left the picker on purpose (CONTRACT 1.1: one console a page)
    N13  the Payloads panel turns to "the PC cannot reach this console" only after two misses at least ten seconds apart
  4.0.3 AS WELL (27 one-edit perturbations of the page, 25 of which N1-N13 did not notice):
    N14  Update all keeps the console it was pressed for - the header moved while its first row ran sent the second to the
         other PS5 - and a change of server ends its walk
    N15  the drawer's "Stop downloads" says what it stops, and asks once
    N16  the Power section's switch and wait name their PS5 on the wire and in their answers
    N17  an open game panel and an open Send follow the header unless a console was chosen in them; Send opens on it
    N18  Settings keeps each console's answer by its id; About and the section list name one of two PS5s by name
    N19  the PC's fleet stays in view, greyed, on a console's TV whose PC was lost; a late answer from a server left
         behind and another server's last word change nothing
    N20  Stop all homebrew on a console's own TV is that console's, whatever the page looks at; the Power section's two
         halves are one PS5, also with the PS4 picked on a PC (4.0.4: the header's shortcut, which stopped the PS4
         there - nothing of ours to stop - and let Settings say "All stopped" about the PS5, is gone)
    N21  an answer names the console the press was for - Run, the drawer's Restart, a check
    N22  Clear the duplicate names its console; a package's clean reinstall and delete name PS5 2; Settings' picker words
    N23  a console's own lane keeps its tab to itself; the first PS5 reads health's own keys; "Also on" only beside this
         page's own press; Find's chip of an address PS5 2 holds writes nothing
    N24  the console's own address is learned at boot and later (4.0.4: the lane's Stop-all shortcut is gone)
    N25  a move's progress is asked of the console it was sent to, and its words name it
    N26  "two misses in a row" start again at a tab and at an opening
    N27  the Queue's install rows name one of two PS5s by name and firmware
    N28  Settings' own Stop button is bound, and stops the PS5 the Power section is about
  4.0.4 (CONTRACT B2: what was broken in the two header buttons that went, where Settings keeps them):
    N29  Stop all homebrew: an answer that did not come is not a stop - on a console's own page it is one only when the
         shop is gone a moment later (it quits only once everything is stopped), never after a timeout; a PC's busy
         refusal names the install and the console in the reader's language
    N30  Settings' Rescan reloads the library once: the health poll does not take the rescan's own counter for one more
         change, also when its reply was asked before the rescan answered; a console's {} is no rescan
    --audit  headless Chrome, three cards (PS5, PS5 2, PS4) in Settings with what Find found, in every
         language: nothing scrolls, no button runs out of its card; and the Updates drawer's heading with two PS5s and
         with one: no button runs out of the drawer

Every check has a one-edit perturbation below (the suites' house rule): the page with that edit is run again, and the
check must go red. A perturbation whose text no longer matches the page fails this file.
"""
# PERTURBED: curResolve without the served step -> "N1: served by PS5 2 ..."
# PERTURBED: consoleForThisPage without the console-id match -> "N1: ...the tile's page (127.0.0.1) by its console id"
# PERTURBED: curResolve remembers the pick on a console's page too -> "N1: served by PS5 2 ..."
# PERTURBED: curResolve without the only-awake step -> "N1: ...one awake"
# PERTURBED: curChanged without loadStorage / loadInstalled / curPhb -> "N2: ..."
# PERTURBED: curSet does not remember the pick -> "N2: ...remembered"
# PERTURBED: the Payloads tab click without curSet -> "N2: a Payloads tab click ..."
# PERTURBED: openPHB without its switch to the header's console -> "N3: ..."
# PERTURBED: phbLoad without the PC-lane fallback -> "N3: ...a load with no tab known"
# PERTURBED: connPillFor reads the picked console only on a PC's page -> "N4"
# PERTURBED: loadConsoles without the carry-over / with the old dots; fillConsoleSel's old offline test; connPillFor without chk -> "N5"
# PERTURBED: phbUpOne without also / without auto; phbSayTargets always silent; phbGetOne without its targets -> "N6"
# PERTURBED: phbUpsPaint without the header's console / without the Also buttons; phbPaint's facts line -> "N7"
# PERTURBED: setSlots one card a platform; setFoundFor without the held branch; setCommitAddr always ps5_ip; no held refusal -> "N8"
# PERTURBED: stopAllHomebrew / refreshAutostart unnamed -> "N9"
# PERTURBED: deleteTitle / cleanReinstall / installItem / stopAllHomebrew with their 4.0.2 key always -> "N10"
# PERTURBED: loadStorage empties the strip on a failure / takes a late answer -> "N11"
# PERTURBED: conWords names firmware for one console; phbUpOne always sends auto -> "N12"
# PERTURBED: phbLoad switches at the first miss -> "N13"
# PERTURBED: phbUpOne without `at`; Update all without it, or without its end at a change of server -> "N14"
# PERTURBED: the Stop button as "Cancel", or without its question -> "N15"
# PERTURBED: the switch or the wait unnamed; conSaid saying nothing -> "N16"
# PERTURBED: curDrawer without _repick, or always; curChanged without curDrawer / curSend; fillConsoleSel keeping the old value;
#   sendOpen choosing once; curSend over a chip pressed -> "N17"
# PERTURBED: SET.eng by platform; the summaries and About by platform -> "N18"
# PERTURBED: companionLost without pcFleet; loadConsoles without `kept`, without its server guard, carrying across servers -> "N19"
# PERTURBED: restCon without the Power section's PS5; setPowerCon without the TV; stopAllHomebrew from curId -> "N20"
# PERTURBED: phbDo naming no console fixed at the press; phbConSaid silent; the Restart and the check's toasts unnamed -> "N21"
# PERTURBED: clearDuplicate unnamed; the package's clean reinstall, its delete, setConPick by platform -> "N22"
# PERTURBED: the tab of a console's own lane as a choice; the first PS5 from the fleet's row; "Also on" while at work
#   elsewhere; Find's chip over a held address -> "N23"
# PERTURBED: refreshHealth without the address; resolveApiFrom without the address -> "N24"
# PERTURBED: pollMove asking the panel's console; moveGame not keeping its console; the move's toast unnamed -> "N25"
# PERTURBED: phbTabTo / openPHB keeping the count -> "N26"; renderQueue by consoleName (4.0.4: qTaskDest, the middle column) -> "N27"; the Stop binding stopping
#   nothing -> "N28"
# PERTURBED: stopAllHomebrew's lost answer back to 4.0.3's "safe to rest"; without its timeout test; restQuitCheck always gone;
#   the busy refusal in the server's English -> "N29"
# PERTURBED: doRescan without its own counter; refreshHealth without the rescan's guard; doRescan taking {} for a rescan -> "N30"
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ.setdefault("PMS_TEST_MODE", "1")
import test_phb_lanes as L  # noqa: E402  (the node harness: Page, harness, run_js, ok, perturb)

ok = L.ok
PAGE = os.path.join(ROOT, "web", "index.html")

# What the page needs beyond the harness's own (the panel's functions and the CUR model): the fleet's loader, the drives
# strip, the installed titles, the game panel's picker, Settings' cards and Find, the confirms, the shortcut.
FNS = ["loadConsoles", "loadStorage", "loadInstalled", "conQS", "setSlots", "setConName", "setSlotOf", "setReadOnly",
       "herePlatform", "hereIsPs4", "setPaintFound", "setFoundLine", "setFoundFor", "setAddrBox", "setAddAsBtn",
       "setAddConsole", "setCommitAddr", "setNormIp", "stopAllHomebrew", "setPowerCon", "setConQS", "refreshAutostart",
       "deleteTitle", "cleanReinstall", "installItem", "fillConsoleSel", "eligibleConsoles", "panelConsole",
       "pickConsoleFor", "gamePlat", "installsAsBackup", "isBackupTitle", "_sameGame", "_panelShows", "backupDriveOf",
       "updOnly", "setConPick", "segSet", "swSet", "conEl",
       # (for N14-N28: Send's opening, the duplicate's clearing, the Power section's two settings, a move and its progress)
       "sendOpen", "sendConsoles", "clearDuplicate", "setAutoStartFlip", "setHelperDelayPick", "swOn", "moveGame", "pollMove",
       # (4.0.4: what Stop all homebrew asks after a lost answer on a console's own page)
       "restQuitCheck"]
VS = ["IPV4", "CM", "MOUNT_FMTS", "SET", "SEND", "_storSeq", "_insSeq", "_moveT", "_healthBusy", "_libGen", "_appsSig",
      "_libScan"]

PRE = r"""
/* ---- what stands in for the rest of the page ---- */
var location={hostname:"127.0.0.1",host:"127.0.0.1:8710"};
var CONFIRMS=[], CONFIRM=true;
function confirm(m){ CONFIRMS.push(String(m)); return CONFIRM; }
var window={confirm:confirm};
var CONN=[]; setConn=function(cls,text){ CONN.push([cls,String(text)]); };
var pmsLang="en";
function fillLibPath(){} function paintServices(){} function renderDrives(){ DRAWN++; } var DRAWN=0;
function renderGrid(){} function closeDrawer(){} function openDock(){} function syncDriveMarquee(){}
function targetDrive(){ return "ext1"; } function setSaveState(){} function setPaintRest(){} function setPaintSummaries(){}
function setProbeConsoles(){ return Promise.resolve(); } function paintSettingsFleet(){} function ico(n){ return ""; }
function openDrawer(){ OPENED++; } var OPENED=0;
var SAVES=[]; function setSave(p){ SAVES.push(JSON.parse(JSON.stringify(p))); return Promise.resolve(true); }
/* Settings' cards: one found-box and one address box per console id */
var CARDS={};
function card(cid,plat){ var c={found:new FakeEl("div","afound"),
  input:{value:"",attrs:{"data-plat":plat,"data-cid":cid},getAttribute:function(k){ return (k in this.attrs)?this.attrs[k]:null; },
         classList:{add:function(){},remove:function(){}},closest:function(){ return null; }}};
  CARDS[cid]=c; return c; }
var document={
  createTextNode:function(s){ return {nodeType:3,data:String(s)}; },
  querySelectorAll:function(s){ return s==="#conBlocks .afound"?Object.keys(CARDS).map(function(k){ return CARDS[k].found; }):[]; },
  querySelector:function(s){
    var m=/data-cid="([^"]*)"\] \[data-k="found"\]/.exec(s); if(m) return CARDS[m[1]]?CARDS[m[1]].found:null;
    m=/input\.addr\[data-cid="([^"]*)"\]/.exec(s); if(m) return CARDS[m[1]]?CARDS[m[1]].input:null;
    m=/input\.addr\[data-plat="([^"]*)"\]/.exec(s);
    if(m){ for(var k in CARDS) if(CARDS[k].input.attrs["data-plat"]===m[1]) return CARDS[k].input; }
    return null; }
};
function textOf(n){ if(!n) return ""; if(n.nodeType===3) return n.data; var s=n._text||"";
  for(var i=0;i<(n.children||[]).length;i++) s+=textOf(n.children[i]); return s; }
function buttonsOf(n){ var out=[]; (n.children||[]).forEach(function(c){ if(c.tagName==="BUTTON") out.push(c); else out=out.concat(buttonsOf(c)); }); return out; }
/* the fleet: two PS5s and a PS4 */
var FLEET=[{id:"ps5",platform:"ps5",name:"PS5",ip:"10.0.0.80",console_id:"25301f11020487ef",fw:"13.60",online:true},
           {id:"ps4",platform:"ps4",name:"PS4",ip:"10.0.0.91",console_id:"d125ea52a73e6877",fw:"",online:false},
           {id:"ps5-1",platform:"ps5",name:"PS5 2",ip:"10.0.0.102",console_id:"12d736d95e0a7c31",fw:"14.42",online:true}];
function fleet(list){ state.consoles=JSON.parse(JSON.stringify(list||FLEET)); state.consoleById={};
  state.consoles.forEach(function(c){ state.consoleById[c.id]=c; }); }
function reset(){ FETCHES=[]; TOASTS=[]; CONFIRMS=[]; SAVES=[]; CONN=[]; LS={}; CUR.pick=""; CUR.why=""; CUR.base=null; CUR.lbase=null;
  state.pcFleet=null; state.pcFleetShown=false; CONFIRM=true;
  PROFILE.onConsole=false; PROFILE.platform=""; PROFILE.consoleApi=""; PROFILE.servedIp=""; PHB.servedCid=""; PHB.console="";
  PHB.platform="PS5"; PHB.onConsole=false; PHB.pcCantReach=false; PHB.open=false; PHB.base=API; state.onConsole=false;
  state.health=null; location.hostname="127.0.0.1"; }
function asked(pre){ return FETCHES.filter(function(f){ return pathOf(f.url).indexOf(pre)===0; }).map(function(f){ return pathOf(f.url); }); }
function bodies(pre){ return FETCHES.filter(function(f){ return pathOf(f.url).indexOf(pre)===0 && f.body; })
  .map(function(f){ return JSON.parse(bodyText(f.body)); }); }
"""


def case(page, body, after=()):
    """`after`: functions of the page lifted AFTER the stand-ins above, so for this case they are the page's own, not a stub."""
    more = [page.var(v) for v in VS] + [page.fn(f) for f in FNS]
    aft = [page.fn(f) for f in after]
    missing = [n for n, s in zip(VS + FNS + list(after), more + aft) if not s]
    if missing:
        return {"__error": "the page has no %s" % ", ".join(missing)}
    js = (L.harness(page, extra_vars=["CUR"]) + "\n" + "\n".join(more) + "\n" + PRE + "\n" + "\n".join(aft) +
          "\n(async function(){\n" + body +
          "\n})().then(function(){ console.log(JSON.stringify(OUT)); },"
          "function(e){ console.log(JSON.stringify({__error:String(e&&e.stack||e)})); });\n")
    return L.run_js(js)


def check(name, page, html, body, judge, perturbations, after=()):
    out = case(page, body, after)
    if out.get("__error"):
        ok(False, "%s runs clean" % name, out["__error"])
        return out
    for good, what, why in judge(out):
        ok(good, "%s: %s" % (name, what), why)
    for fn, old, new in perturbations:
        bad = L.perturb(html, page, fn, old, new)
        if bad is None:
            continue
        o2 = case(bad, body, after)
        if o2.get("__error"):
            ok(True, "%s: the case notices %s being broken (it crashes)" % (name, fn))
            continue
        try:
            red = [w for g, w, _y in judge(o2) if not g]
        except (KeyError, TypeError, IndexError, AttributeError) as e:
            red = ["what it checks is gone: %r" % e]
        if "-v" in sys.argv:
            print("    PERTURBED %s: %s -> %s" % (fn, old[:60].replace("\n", " "), "; ".join(red)[:240] or "NOTHING"))
        ok(bool(red), "%s: the case notices when the fix in %s is taken out" % (name, fn),
           "it still passed with %r -> %r" % (old[:70], new[:70]))
    return out


# =================================================================================================
# N1 - which console the page is about
# =================================================================================================
N1 = r"""
reset(); fleet();
OUT.pc_none=curResolve(state.consoles);                                        /* PC page, both PS5s awake: the first */
LS["pms.console"]="ps5-1"; OUT.pc_stored=curResolve(state.consoles);           /* ...the pick remembered on this device */
LS["pms.console"]="gone"; OUT.pc_unknown=curResolve(state.consoles);           /* ...a pick of no console of this fleet */
LS={}; fleet(); state.consoles[0].online=false; OUT.one_awake=curResolve(state.consoles);
/* PS5 2's own page (it served it) with the PC answering, and a pick of the other PS5 remembered from an earlier visit */
fleet(); PROFILE.onConsole=true; PHB.servedCid="12d736d95e0a7c31"; LS["pms.console"]="ps5"; location.hostname="10.0.0.102";
OUT.served=curResolve(state.consoles);
location.hostname="127.0.0.1"; OUT.tile=curResolve(state.consoles);            /* the home-screen tile opens 127.0.0.1 */
PHB.servedCid=""; PROFILE.servedIp="10.0.0.102"; OUT.tile_ip=curResolve(state.consoles);
PROFILE.servedIp=""; LS["pms.console"]="ps5-1"; OUT.tile_nothing=curResolve(state.consoles);   /* nothing names it: first, never the stored */
CUR.pick="ps5"; PHB.servedCid="12d736d95e0a7c31"; OUT.chosen=curResolve(state.consoles);   /* chosen in this session */
OUT.empty=curResolve([]);
/* loadConsoles on PS5 2's page that adopted the PC: the header goes to PS5 2, and every surface is told */
reset(); fleet([]); PROFILE.onConsole=true; PHB.servedCid="12d736d95e0a7c31"; state.console="ps5"; LS["pms.console"]="ps5";
DOM["#consoleSel"]=new FakeEl("select",""); NET=function(u){ return {consoles:FLEET}; };
loadConsoles(); await settle();
OUT.load={console:state.console, sel:DOM["#consoleSel"].value, opts:DOM["#consoleSel"].children.map(function(o){ return o.textContent; }),
          storage:asked("/api/storage"), installed:asked("/api/installed")};
/* the console that served the page told apart only later (its id learned after the first look): the header follows it */
reset(); fleet([]); PROFILE.onConsole=true; state.console=""; DOM["#consoleSel"]=new FakeEl("select","");
NET=function(u){ return {consoles:FLEET}; };
loadConsoles(); await settle(); var a1=state.console;
PHB.servedCid="12d736d95e0a7c31"; loadConsoles(); await settle(); OUT.later=[a1,state.console];
"""


def judge_n1(o):
    ld = o.get("load") or {}
    return [
        (o.get("pc_none") == "ps5", "N1: a PC's page, both PS5s awake and nothing chosen: the first console", o.get("pc_none")),
        (o.get("pc_stored") == "ps5-1", "N1: ...the pick remembered on this PC", o.get("pc_stored")),
        (o.get("pc_unknown") == "ps5", "N1: ...a remembered pick of no console of this fleet is resolved again", o.get("pc_unknown")),
        (o.get("one_awake") == "ps5-1", "N1: ...one awake, and it is the one", o.get("one_awake")),
        (o.get("served") == "ps5-1",
         "N1: served by PS5 2 with the other PS5 remembered from an earlier visit: PS5 2 (its own page starts on itself)",
         o.get("served")),
        (o.get("tile") == "ps5-1", "N1: ...the tile's page (127.0.0.1) by its console id", o.get("tile")),
        (o.get("tile_ip") == "ps5-1", "N1: ...and by its own address when the fleet does not know its id", o.get("tile_ip")),
        (o.get("tile_nothing") == "ps5", "N1: ...with nothing naming it, the first console - never the pick from before",
         o.get("tile_nothing")),
        (o.get("chosen") == "ps5", "N1: a choice made on this page in this session stands", o.get("chosen")),
        (o.get("empty") == "", "N1: no console at all: none", o.get("empty")),
        (ld.get("console") == "ps5-1" and ld.get("sel") == "ps5-1" and ld.get("opts") == ["PS5 ●", "PS4 ○", "PS5 2 ●"]
         and ld.get("storage") == ["/api/storage?console=ps5-1"] and ld.get("installed") == ["/api/installed?console=ps5-1"],
         "N1: loadConsoles on PS5 2's page: the header on PS5 2, no 'All consoles', and the drives and installed titles asked "
         "for PS5 2", ld),
        (o.get("later") == ["ps5", "ps5-1"],
         "N1: ...and when that console is told apart only after the first look, the header goes to it then", o.get("later")),
    ]


N1_PERT = [
    ("curResolve", "  if(PROFILE.onConsole){ var me=consoleForThisPage(list); if(me) return me; }\n", ""),
    ("consoleForThisPage", "  for(i=0;cid && i<list.length;i++)", "  for(i=0;false && i<list.length;i++)"),
    ("curResolve", "  if(!PROFILE.onConsole && st && st!==\"all\" && has(st)) return st;", "  if(st && st!==\"all\" && has(st)) return st;"),
    ("curResolve", "  if(on.length===1) return on[0].id;\n", ""),
    ("loadConsoles", "    if(need && state.console!==cur) curChanged(\"auto\");", ""),
    ("loadConsoles", "    if(!need && PROFILE.onConsole && !CUR.pick)", "    if(false)"),
]


# =================================================================================================
# N2 / N3 - every surface follows; the panel opens on it
# =================================================================================================
N2 = r"""
reset(); fleet(); state.console="ps5"; DOM["#consoleSel"]=new FakeEl("select",""); DOM["#consoleSel"].value="ps5";
PHB.open=true; PHB.console="ps5"; NET=function(u){ var p=pathOf(u);
  if(p.indexOf("/api/payloads?")===0) return {ok:true,api:2,platform:"PS5",console:"ps5-1",console_id:"12d736d95e0a7c31",items:[],sig:"s"};
  return {ok:true}; };
var r=curSet("ps5-1","picker"); await settle(); await advance(500);
OUT.set={r:r, console:state.console, sel:DOM["#consoleSel"].value, phb:PHB.console, ls:LS["pms.console"]||"",
         payloads:asked("/api/payloads?console=").slice(0,1), storage:asked("/api/storage"), installed:asked("/api/installed")};
OUT.again=curSet("ps5-1","picker"); OUT.bad=curSet("all","picker"); OUT.none=curSet("nope","picker");
/* a Payloads tab click is the header's choice too */
reset(); fleet(); state.console="ps5"; DOM["#consoleSel"]=new FakeEl("select",""); DOM["#consoleSel"].value="ps5";
PHB.console="ps5"; PHB.platform="PS5"; DOM["#phbTabs"]=new FakeEl("div",""); phbPaint();
var b2=null; DOM["#phbTabs"].children.forEach(function(b){ if(b.getAttribute("data-cid")==="ps5-1") b2=b; });
FETCHES=[]; if(b2) b2.onclick(); await settle(); await advance(500);
OUT.tab={console:state.console, sel:DOM["#consoleSel"].value, phb:PHB.console, why:CUR.why, payloads:asked("/api/payloads?console=").slice(0,1)};
"""


def judge_n2(o):
    s, t = o.get("set") or {}, o.get("tab") or {}
    return [
        (s.get("r") is True and s.get("console") == "ps5-1" and s.get("sel") == "ps5-1",
         "N2: curSet: the console this page is about, and the header's picker says it", s),
        (s.get("phb") == "ps5-1" and (s.get("payloads") or [""])[0].startswith("/api/payloads?console=ps5-1"),
         "N2: ...the Payloads panel goes to it, and its next load asks for it", s),
        (s.get("storage") == ["/api/storage?console=ps5-1"], "N2: ...the drives strip is asked for it", s.get("storage")),
        (s.get("installed") == ["/api/installed?console=ps5-1"], "N2: ...and the grid's installed titles", s.get("installed")),
        (s.get("ls") == "ps5-1", "N2: ...and the pick is remembered", s.get("ls")),
        (o.get("again") is False and o.get("bad") is False and o.get("none") is False,
         "N2: the same console again, 'all' and a console nobody knows change nothing", [o.get("again"), o.get("bad"), o.get("none")]),
        (t.get("console") == "ps5-1" and t.get("sel") == "ps5-1" and t.get("why") == "tab"
         and (t.get("payloads") or [""])[0].startswith("/api/payloads?console=ps5-1"),
         "N2: a Payloads tab click is the header's choice too, and the panel asks for that console", t),
    ]


N2_PERT = [
    ("curChanged", "  try{ loadStorage(); }catch(e){}\n", ""),
    ("curChanged", "  try{ loadInstalled(); }catch(e){}\n", ""),
    ("curChanged", "  try{ curPhb(id); }catch(e){}\n", ""),
    ("curChanged", "  try{ var sel=$(\"#consoleSel\"); if(sel && !state.pcFleetShown && sel.value!==id) sel.value=id; }catch(e){}\n", ""),
    ("curSet", "  if(why!==\"auto\" && why!==\"served\"){ CUR.pick=id; try{ localStorage.setItem(\"pms.console\",id); }catch(e){} }\n",
     "  if(why!==\"auto\" && why!==\"served\"){ CUR.pick=id; }\n"),
    ("phbPaint", "          if(c.id && !c.none && !_own && typeof curSet===\"function\") curSet(c.id,\"tab\");\n", ""),
]

N3 = r"""
reset(); fleet(); state.console="ps5-1"; PHB.console="ps5"; PHB.platform="PS5";
NET=function(u){ return {ok:true,api:2,platform:"PS5",console:"ps5-1",items:[],sig:"s"}; };
openPHB(); await settle(); await advance(500);
OUT.first=asked("/api/payloads").filter(function(u){ return u.indexOf("/api/payloads/")!==0; })[0]||"";
/* after a change of server cleared the tab: the next load asks for the console this page is about */
reset(); fleet(); state.console="ps5-1"; PHB.console=""; FETCHES=[]; phbLoad(); await settle();
OUT.bare=asked("/api/payloads").filter(function(u){ return u.indexOf("/api/payloads/")!==0; })[0]||"";
/* ...and on a console's own lane it is that console's business, as it always was */
reset(); fleet([{id:"ps5",platform:"ps5",name:"This PS5",online:true}]); state.console="ps5"; state.onConsole=true;
PHB.onConsole=true; PHB.servedCid="12d736d95e0a7c31"; PHB.console=""; PHB.cat={items:[]}; FETCHES=[]; phbLoad(); await settle();
OUT.lane=asked("/api/payloads").filter(function(u){ return u.indexOf("/api/payloads/")!==0; })[0]||"";
"""


def judge_n3(o):
    return [
        (o.get("first", "").startswith("/api/payloads?console=ps5-1"),
         "N3: the panel opens on the header's console (PS5 2), not the PC's first", o.get("first")),
        (o.get("bare", "").startswith("/api/payloads?console=ps5-1"),
         "N3: ...a load with no tab known asks for the console this page is about on a PC's lane", o.get("bare")),
        (o.get("lane", "").startswith("/api/payloads?console=12d736d95e0a7c31"),
         "N3: ...and a console's own lane asks about that console by its own id, as before", o.get("lane")),
    ]


N3_PERT = [
    ("openPHB", "     state.consoleById && state.consoleById[_cu] && String(PHB.console||\"\")!==_cu) phbTabTo(_cu,\"\",true);",
     "     state.consoleById && state.consoleById[_cu] && String(PHB.console||\"\")!==_cu) void 0;"),
    ("phbLoad", "  var asked=PHB.console||(PHB.servedCid?\"\":_pcCur)||PHB.servedCid||\"\";", "  var asked=PHB.console||PHB.servedCid||\"\";"),
]


# =================================================================================================
# N4 / N5 - the pill; three states of online
# =================================================================================================
N4 = r"""
/* PS5 2's own TV page, the PC adopted: the PC's health describes the first PS5 in its ps5_* keys */
reset(); fleet(); PROFILE.onConsole=true; PROFILE.platform="ps5"; PHB.servedCid="12d736d95e0a7c31"; state.console="ps5-1";
var H={ps5_ip:"10.0.0.80",connected:false,engine_ready:false,ps5_online:false,ps4_ip:"10.0.0.91",ps4_online:false,
       console_list:[{id:"ps5",online:false},{id:"ps5-1",online:true,engine_ready:true},{id:"ps4",online:false}]};
state.health=H; connPaint(H); OUT.pill=CONN.slice(-1)[0];
/* the first PS5 picked on a PC's page: health's own keys, as in 4.0.2 */
reset(); fleet(); state.console="ps5"; var H1={ps5_ip:"10.0.0.80",connected:true,engine_ready:true}; connPaint(H1); OUT.first=CONN.slice(-1)[0];
"""


def judge_n4(o):
    return [
        (o.get("pill") == ["online", "PS5 2 10.0.0.102 · ready to install"],
         "N4: the pill on PS5 2's own page names PS5 2 and its address, from health's entry for it", o.get("pill")),
        (o.get("first") == ["online", "PS5 10.0.0.80 · ready to install"], "N4: the first PS5 reads as in 4.0.2", o.get("first")),
    ]


N4_PERT = [
    ("connPillFor", "  if(id && id!==\"all\")\n", "  if(arguments[2] && id && id!==\"all\")\n"),
]

N5 = r"""
reset(); fleet(); state.console="ps5-1"; DOM["#consoleSel"]=new FakeEl("select","");
var F=JSON.parse(JSON.stringify(FLEET)); NET=function(){ return {consoles:F}; };
loadConsoles(); await settle(); var sig1=DOM["#consoleSel"]._pmsSig, n1=DOM["#consoleSel"].children;
F=JSON.parse(JSON.stringify(FLEET)); F[2].online=null;                 /* PS5 2's look did not finish */
loadConsoles(); await settle();
OUT.kept={online:state.consoleById["ps5-1"].online, same:DOM["#consoleSel"]._pmsSig===sig1, rebuilt:DOM["#consoleSel"].children!==n1};
/* a console never heard from either way: no dot, no "offline" */
reset(); var F2=JSON.parse(JSON.stringify(FLEET)); F2[2].online=null; fleet([]); DOM["#consoleSel"]=new FakeEl("select","");
NET=function(){ return {consoles:F2}; }; loadConsoles(); await settle();
OUT.opts=DOM["#consoleSel"].children.map(function(o){ return o.textContent; });
var H={ps5_ip:"10.0.0.80",connected:true,engine_ready:true}; state.console="ps5-1"; OUT.pill=connPillFor(H,"ps5");
/* the install picker of a PS4 game both PS5s and the PS4 could take */
DOM["#panelConsoleSel"]=new FakeEl("select",""); DOM["#panelConsoleWrap"]=new FakeEl("div",""); state.current=null;
fillConsoleSel({title_id:"CUSA00001",name:"G",platform:"PS4"},false);
OUT.inst=DOM["#panelConsoleSel"].children.map(function(o){ return o.textContent; });
"""


def judge_n5(o, en):
    off = en["gp_console_offline"]
    k = o.get("kept") or {}
    opts = o.get("opts") or []
    inst = o.get("inst") or []
    return [
        (k.get("online") is True and k.get("same") is True and k.get("rebuilt") is False,
         "N5: a look that did not finish keeps what the last one knew, and the picker is not rebuilt", k),
        (opts == ["PS5 ●", "PS4 ○", "PS5 2"], "N5: a console never heard from either way has no dot - neither on nor off", opts),
        ((o.get("pill") or {}).get("chk") is True and (o.get("pill") or {}).get("on") is False,
         "N5: ...the pill calls it checking, never offline", o.get("pill")),
        (inst == ["Install on PS5 (13.60)", "Install on PS4" + off, "Install on PS5 2 (14.42)"],
         "N5: ...and the install picker says offline only of the console that is, naming each of two PS5s", inst),
    ]


N5_PERT = [
    ("loadConsoles", "      if(p && (p.online===true || p.online===false)) c.online=p.online;\n", ""),
    ("loadConsoles", "        else o.textContent=c.name+(kept||w===\"on\"?\" ●\":w===\"off\"?\" ○\":\"\");",
     "        else o.textContent=c.name+(c.online?\" ●\":\" ○\");"),
    ("fillConsoleSel", "                  (c.online===false?t(\"gp_console_offline\"):\"\");", "                  (c.online?\"\":t(\"gp_console_offline\"));"),
    ("connPillFor", "  if(v!==true && v!==false) out.chk=true;", ""),
]


# =================================================================================================
# N6 / N7 - the drawer's presses, header, rows and facts line
# =================================================================================================
N6 = r"""
reset(); fleet(); state.console="ps5-1"; PHB.console="ps5-1"; PHB.platform="PS5"; PHB.base=API;
var U={id:"leonidaloader",platform:"PS5",title:"Leonida Menu",have:"v0.6",tag:"v0.7.1",newer:true,asset:"a.elf"};
PHB.items=[{id:"leonidaloader",platform:"PS5",kind:"payload",title:"Leonida Menu",_k:"leonidaloader|"}];
var REPLY={ok:true}; NET=function(u,o){ var p=pathOf(u); if((p==="/api/payloads/update"||p==="/api/payloads/get") && o.method==="POST") return REPLY;
  return {ok:true,api:2,platform:"PS5",console:"ps5-1",items:[],sig:"s"}; };
await phbUpOne(U,null,false); OUT.plain=bodies("/api/payloads/update");
FETCHES=[]; await phbUpOne(U,null,false,["ps5"]); OUT.also=bodies("/api/payloads/update");
FETCHES=[]; await phbUpOne(U,null,true); OUT.chain=bodies("/api/payloads/update");
/* the PC's own word for where it goes: a 4.0.2 PC's ids, a 4.0.3 PC's {id, name, fw} */
TOASTS=[]; REPLY={ok:true,targets:["ps5-1","ps5"]}; await phbUpOne(U,null,false,["ps5"]); OUT.said402=TOASTS.map(function(x){ return x[0]; });
TOASTS=[]; REPLY={ok:true,targets:[{id:"ps5-1",name:"PS5 2",fw:"14.42"}]}; await phbUpOne(U,null,false); OUT.said403=TOASTS.map(function(x){ return x[0]; });
/* Get more */
PHB.items=[{id:"kraken-mount",platform:"PS5",kind:"payload",title:"Kraken Mount",_k:"kraken|",have:false}];
FETCHES=[]; TOASTS=[]; REPLY={ok:true,targets:[{id:"ps5-1",name:"PS5 2",fw:"14.42"}]};
await phbGetOne("kraken-mount|PS5",false,null); OUT.get=bodies("/api/payloads/get"); OUT.getSaid=TOASTS.map(function(x){ return x[0]; });
/* one console of a platform: nothing new is said */
fleet([FLEET[0],FLEET[1]]); state.console="ps5"; PHB.console="ps5"; TOASTS=[]; REPLY={ok:true,targets:["ps5"]};
PHB.items=[{id:"leonidaloader",platform:"PS5",kind:"payload",title:"Leonida Menu",_k:"leonidaloader|"}];
await phbUpOne(U,null,false); OUT.oneSaid=TOASTS.map(function(x){ return x[0]; });
"""


def judge_n6(o, en):
    p = (o.get("plain") or [{}])[0]
    a = (o.get("also") or [{}])[0]
    c = (o.get("chain") or [{}])[0]
    g = (o.get("get") or [{}])[0]
    going = en["cur_upd_going"].replace("{title}", "Leonida Menu")
    return [
        (p == {"id": "leonidaloader", "platform": "PS5", "async": 1, "deliver": 1, "console": "ps5-1", "confirm": 1,
               "from": "updates"},
         "N6: an Update names the console this panel is about, and nothing else (no 'alone', no 'also')", p),
        (a.get("also") == ["ps5"] and a.get("console") == "ps5-1" and "alone" not in a,
         "N6: ...'Also on' sends the same press with also:[that console]", a),
        (c.get("auto") == 1 and "also" not in c, "N6: ...Update all says it is nobody's press (auto:1)", c),
        (going.replace("{console}", "PS5 2 (14.42), PS5 (13.60)") in (o.get("said402") or []),
         "N6: the PC's targets (a 4.0.2 PC's ids) are said by name and firmware", o.get("said402")),
        (going.replace("{console}", "PS5 2 (14.42)") in (o.get("said403") or []),
         "N6: ...and a 4.0.3 PC's {id, name, fw} the same way", o.get("said403")),
        (g.get("console") == "ps5-1" and "also" not in g and "alone" not in g
         and en["cur_get_going"].replace("{title}", "Kraken Mount").replace("{console}", "PS5 2 (14.42)") in (o.get("getSaid") or []),
         "N6: Get more names its console and says where it goes", [g, o.get("getSaid")]),
        (not [x for x in (o.get("oneSaid") or []) if "Updating" in x],
         "N6: with one console of the platform nothing new is said", o.get("oneSaid")),
    ]


N6_PERT = [
    ("phbUpOne", "    if(also) body.also=also.slice();\n", ""),
    ("phbUpOne", "    if(inChain) body.auto=1;\n", ""),
    ("phbSayTargets", "  if(!many) return \"\";\n", "  return \"\";\n"),
    ("phbGetOne", "        try{ phbSayTargets((it&&(it.title||it.id))||parts[0],r,\"cur_get_going\"); }catch(e){}\n", ""),
    ("phbSayTargets", "    if(known && conMany(id)) many=true;\n", ""),
]

N7 = r"""
reset(); fleet(); state.console="ps5-1"; PHB.console="ps5-1"; PHB.platform="PS5"; PHB.upsFor="ps5-1"; PHB.pcName="ASUS";
PHB.items=[{id:"leonidaloader",platform:"PS5",kind:"payload",title:"Leonida Menu",_k:"leonidaloader|"}];
PHB.ups=[{id:"leonidaloader",platform:"PS5",title:"Leonida Menu",have:"v0.6",tag:"v0.7.1",newer:true,asset:"a.elf",
          also:[{id:"ps5",name:"PS5",fw:"13.60"}]}];
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
DOM["#phbNote"]=new FakeEl("div","");
phbUpsPaint(); OUT.html=DOM["#phbUps"].innerHTML; phbPaint(); OUT.note=DOM["#phbNote"].textContent;
OUT.q=[qConName("ps5-1","PS5"), qConName("ps5","PS5"), qConName("ps4","PS4")];     /* the Queue's rows */
"""


def judge_n7(o, en):
    h = o.get("html") or ""
    return [
        ('<div class="uh"><span>%s \u00b7 PS5 2 (14.42)</span>' % en["phb_updates"] in h,
         "N7: the drawer's header: Updates · PS5 2 (14.42)", h[:300]),
        ('data-also="ps5"' in h and en["cur_also_on"].replace("{console}", "PS5 (13.60)") in h,
         "N7: ...each row offers 'Also on PS5 (13.60)' for the console the PC names", h[:900]),
        (o.get("note") == en["phb_facts_via"].replace("{console}", "PS5 2 (14.42)").replace("{pc}", "ASUS"),
         "N7: the facts line names PS5 2 (14.42), not 'the PS5'", o.get("note")),
        (o.get("q") == ["PS5 2 (14.42)", "PS5 (13.60)", "PS4"],
         "N7: the Queue's rows name each of two PS5s by name and firmware, the PS4 as before", o.get("q")),
    ]


N7_PERT = [
    ("phbUpsPaint", "  var _upCw=(!PHB.onConsole", "  var _upCw=false&&(!PHB.onConsole"),
    ("phbUpsPaint", "         ((u.also instanceof Array && u.also.length", "         ((false && u.also instanceof Array && u.also.length"),
    ("phbPaint", " && conMany(PHB.console)) cn=conWords(PHB.console);", " && false) cn=conWords(PHB.console);"),
    ("qConName", "return (typeof conWords===\"function\")?conWords(id):consoleLabel(id);", "return consoleLabel(id);"),
]


# =================================================================================================
# N8 - Settings: a card per console, Find, a hand edit
# =================================================================================================
N8 = r"""
reset(); fleet(); state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"};
NET=function(u){ return pathOf(u).indexOf("/api/consoles")===0?{consoles:FLEET}:{ok:true}; };
OUT.slots=setSlots().map(function(s){ return [s.plat,s.id,s.ip,!!s.legacy,!!s.many,setConName(s)]; });
CARDS={}; card("ps5","ps5"); card("ps5-1","ps5"); card("ps4","ps4");
CARDS["ps5"].input.value="10.0.0.80"; CARDS["ps5-1"].input.value="10.0.0.102"; CARDS["ps4"].input.value="10.0.0.91";
DOM["#discoverResults"]=new FakeEl("div","");
/* Find: PS5 2 itself without our shop (held by ps5-1), and an unknown PS5 at .110 */
SET.found=[{ip:"10.0.0.102",ports:[8084,2121],confirmed:false,platform:"ps5",state:"pldmgr",pldmgr:"0.6.6",fw:"14.42",supported:true},
           {ip:"10.0.0.110",ports:[8084],confirmed:false,platform:"ps5",state:"pldmgr",pldmgr:"0.6.6",fw:"13.60",supported:true}];
setPaintFound();
function lineOf(f){ return f?{text:textOf(f), buttons:buttonsOf(f).map(function(b){ return [b.getAttribute("data-act"),b.textContent]; })}:null; }
function line(cid){ return lineOf(CARDS[cid].found.children[0]); }
/* a look that offers a choice: every find in the line over the cards (the whole width for three buttons) */
var DR=DOM["#discoverResults"].children.filter(function(c){ return c.className==="fline"; });
OUT.f2=lineOf(DR[0]); OUT.f1=lineOf(DR[1]); OUT.n1=DR.length;
OUT.under=CARDS["ps5"].found.children.length+CARDS["ps5-1"].found.children.length;
/* "Add as another PS5" on the unheld one */
var add=null; buttonsOf(DR[1]||{children:[]}).forEach(function(b){ if(b.getAttribute("data-act")==="add") add=b; });
SAVES=[]; if(add) add.onclick(); await settle(); OUT.addSave=SAVES.slice();
/* a look with no choice in it (only PS5 2's own address): it stands under PS5 2's card, as finds always did */
DOM["#discoverResults"]=new FakeEl("div",""); SET.found=[SET.found[0]]; setPaintFound(); OUT.alone=line("ps5-1");
OUT.aloneList=DOM["#discoverResults"].children.filter(function(c){ return c.className==="fline"; }).length;
/* a hand edit of PS5 2's box, and of an address another card holds */
SAVES=[]; CARDS["ps5-1"].input.value="10.0.0.120"; setCommitAddr(CARDS["ps5-1"].input); await settle(); OUT.edit=SAVES.slice();
SAVES=[]; CARDS["ps5-1"].input.value="10.0.0.80"; setCommitAddr(CARDS["ps5-1"].input); await settle(); OUT.held=SAVES.slice();
SAVES=[]; CARDS["ps5"].input.value="10.0.0.81"; setCommitAddr(CARDS["ps5"].input); await settle(); OUT.legacy=SAVES.slice();
"""


def judge_n8(o, en):
    f2, f1 = o.get("f2") or {}, o.get("f1") or {}
    return [
        (o.get("slots") == [["ps5", "ps5", "10.0.0.80", True, True, "PS5 (13.60)"],
                            ["ps5", "ps5-1", "10.0.0.102", False, True, "PS5 2 (14.42)"],
                            ["ps4", "ps4", "10.0.0.91", True, False, "PS4"]],
         "N8: three cards for this fleet - PS5, PS5 2 and the PS4", o.get("slots")),
        (en["cur_already"].replace("{console}", "PS5 2 (14.42)") in (f2.get("text") or "")
         and [b[0] for b in f2.get("buttons") or []] == ["start"],
         "N8: Find: PS5 2's own address is 'already set up as PS5 2 (14.42)', with nothing that would overwrite it", f2),
        ([b[1] for b in f1.get("buttons") or []] == [en["msg_discover_start"], en["cur_use_for"].replace("{console}", "PS5 (13.60)"),
                                                     en["cur_add_as"].replace("{platform}", "PS5")] and o.get("n1") == 2
         and o.get("under") == 0,
         "N8: ...an address no console holds: Use for PS5 (13.60) or Add as another PS5 - and a look with such a choice "
         "stands whole in the line over the cards", [f1, o.get("n1"), o.get("under")]),
        ((o.get("alone") or {}).get("buttons") == [["start", en["msg_discover_start"]]] and o.get("aloneList") == 0,
         "N8: ...a look with no choice in it stands under the card of the console that holds the address", o.get("alone")),
        (o.get("addSave") == [{"consoles_patch": [{"add": True, "platform": "ps5", "ip": "10.0.0.110"}]}],
         "N8: ...Add as another PS5 adds a console (consoles_patch add) and touches no address", o.get("addSave")),
        (o.get("edit") == [{"consoles_patch": [{"id": "ps5-1", "ip": "10.0.0.120"}]}],
         "N8: a hand edit of PS5 2's box saves PS5 2's address by its id, never ps5_ip", o.get("edit")),
        (o.get("held") == [], "N8: ...the address another card holds is refused, nothing saved", o.get("held")),
        (o.get("legacy") == [{"ps5_ip": "10.0.0.81"}], "N8: ...and the first PS5's box saves ps5_ip as it always did", o.get("legacy")),
    ]


N8_PERT = [
    ("setSlots", "    mine.forEach(function(f,i){", "    mine.slice(0,1).forEach(function(f,i){"),
    ("setFoundFor", "    if(ip && String(c.ip||\"\")===ip)\n", "    if(false)\n"),
    ("setCommitAddr", "  var sl=setSlotOf(cid), legacy=!sl||sl.legacy||cid===p;", "  var sl=setSlotOf(cid), legacy=true;"),
    ("setCommitAddr", "  if(held){ mark(\"bad\",tsub(\"cur_held\",{ip:v,console:setConName(held)})); return; }", ""),
    ("setFoundLine", "    if(fw4.addAs){ b=setAddAsBtn(x,\"ps5\"); if(b) bx.appendChild(b); }", ""),
    ("setPaintFound", "    f.some(function(x){ return setFoundFor(x,", "    false&&f.some(function(x){ return setFoundFor(x,"),
]


# =================================================================================================
# N9 / N10 / N11 - the console named on the wire and in the question; the drives strip
# =================================================================================================
N9 = r"""
reset(); fleet(); state.console="ps5-1"; state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"};
NET=function(u){ return {ok:true,stopped:[],failed:[],autostart:true,delay:5}; };
stopAllHomebrew(null); await settle(); OUT.rest=asked("/api/rest/prepare");
DOM["#powerBox"]=new FakeEl("div",""); DOM["#powerNone"]=new FakeEl("div",""); FETCHES=[];
await refreshAutostart(); OUT.auto=asked("/api/payloads/autostart");
state.console="ps4"; FETCHES=[]; await refreshAutostart(); OUT.auto4=asked("/api/payloads/autostart");
"""


def judge_n9(o):
    return [
        (o.get("rest") == ["/api/rest/prepare?console=ps5-1"], "N9: Stop all homebrew names PS5 2 on the wire", o.get("rest")),
        (o.get("auto") == ["/api/payloads/autostart?console=ps5-1"], "N9: ...and so does the helpers' auto-start", o.get("auto")),
        (o.get("auto4") == ["/api/payloads/autostart?console=ps5"],
         "N9: ...with a PS4 picked, auto-start (a PS5's) names the first PS5, never leaving the PC to pick", o.get("auto4")),
    ]


N9_PERT = [
    ("stopAllHomebrew", "  api(\"/api/rest/prepare\"+(known?(\"?console=\"+encodeURIComponent(cid)):\"\"),undefined,50000)",
     "  api(\"/api/rest/prepare\",undefined,50000)"),
    ("refreshAutostart", "  return api(\"/api/payloads/autostart\"+setConQS(setPowerCon()),{},8000)", "  return api(\"/api/payloads/autostart\",{},8000)"),
    ("setPowerCon", "  if(c && state.consoleById && state.consoleById[c] && !consoleIsPs4(c)) return c;", "  if(c) return c;"),
]

N10 = r"""
reset(); fleet(); state.console="ps5-1"; CONFIRM=false; state.current=null;
var BK={title_id:"PPSA01234",name:"Riptide",platform:"PS5",source:"backup",backup_path:"/mnt/usb0/homebrew/PPSA01234.ffpfsc",
        base:[{install_key:"k1",kind:"backup",file:"Riptide.ffpfsc",size:5}]};
deleteTitle(BK); cleanReinstall(BK); stopAllHomebrew(null); installItem(BK,BK.base[0],"base",null);
OUT.asks=CONFIRMS.slice();
/* the install toast names the console the PC says it went to */
CONFIRM=true; CONFIRMS=[]; TOASTS=[]; var PK={title_id:"CUSA01234",name:"Grounded",platform:"PS4",base:[{install_key:"k2",file:"g.pkg",size:5}]};
NET=function(u,o){ return {ok:true,consoles:["ps5-1"]}; }; installItem(PK,PK.base[0],"base",null); await settle();
OUT.sent=TOASTS.map(function(x){ return x[0]; });
TOASTS=[]; installItem(PK,PK.base[0],"base",null,"queued"); await settle(); OUT.queued=TOASTS.map(function(x){ return x[0]; });
"""


def judge_n10(o, en):
    asks = o.get("asks") or []
    nm = "PS5 2 (14.42)"
    want = [en["cur_delete_ask"].replace("{p1}", "Riptide").replace("{console}", nm),
            en["cur_clean_ask"].replace("{p1}", "Riptide").replace("{console}", nm),
            en["cur_rest_ask_ps5"].replace("{console}", nm),
            en["cur_second_copy_ask"].replace("{p1}", "Riptide").replace("{p2}", "drive usb0").replace("{p3}", "drive ext1")
            .replace("{p4}", "drive ext1").replace("{console}", nm)]
    return [
        (len(asks) == 4 and asks[0] == want[0], "N10: delete asks about PS5 2 (14.42) by name", asks[:1]),
        (len(asks) == 4 and asks[1] == want[1], "N10: clean reinstall the same", asks[1:2]),
        (len(asks) == 4 and asks[2] == want[2], "N10: Stop all homebrew the same", asks[2:3]),
        (len(asks) == 4 and asks[3] == want[3], "N10: the second-copy question the same", asks[3:4]),
        (en["cur_sent"].replace("{console}", nm).replace("{name}", "Grounded") in (o.get("sent") or []),
         "N10: the install toast names where the PC sent it, in the reader's language", o.get("sent")),
        (en["cur_queued_on"].replace("{console}", nm).replace("{name}", "Grounded") in (o.get("queued") or []),
         "N10: ...and which console's queue a queued one is in", o.get("queued")),
    ]


N10_PERT = [
    ("deleteTitle", "  var _dlC=panelConsole(g)||state.console||\"\", _dlN=conMany(_dlC);", "  var _dlC=panelConsole(g)||state.console||\"\", _dlN=false;"),
    ("cleanReinstall", "    if(!window.confirm(conMany(_crC)?", "    if(!window.confirm(false?"),
    ("stopAllHomebrew", "  var ask=(known && conMany(cid))?", "  var ask=false?"),
    ("installItem", "      var _scK=conMany(_inC)?", "      var _scK=false?"),
    ("installItem", "      var _whoId=(r.consoles&&r.consoles[0])||_inC, _many=conMany(_whoId);", "      var _whoId=(r.consoles&&r.consoles[0])||_inC, _many=false;"),
]

N11 = r"""
reset(); fleet(); state.console="ps5"; state.drives=[{kind:"console",label:"PS5 SSD",free:5}];
NET=function(u){ return {__reject:"no answer in time"}; }; loadStorage(); await settle();
OUT.kept=state.drives.map(function(d){ return d.label; });
/* an answer about the console just left, landing after the one about the console now picked */
var D1=deferred(), D2=deferred(), n=0; NET=function(u){ n++; return n===1?D1.p:D2.p; };
loadStorage(); state.console="ps5-1"; loadStorage();
D2.res({drives:[{label:"PS5 2 SSD"}]}); await settle(); D1.res({drives:[{label:"PS5 SSD (old)"}]}); await settle();
OUT.late=state.drives.map(function(d){ return d.label; });
"""


def judge_n11(o):
    return [
        (o.get("kept") == ["PS5 SSD"], "N11: a storage answer that did not come keeps the strip there", o.get("kept")),
        (o.get("late") == ["PS5 2 SSD"], "N11: ...and a late answer about the console just left is dropped", o.get("late")),
    ]


N11_PERT = [
    ("loadStorage", "  }).catch(function(){ if(seq===_storSeq) renderDrives(); });", "  }).catch(function(){ state.drives=[]; renderDrives(); });"),
    ("loadStorage", "    if(seq!==_storSeq) return;\n", ""),
]


# =================================================================================================
# N12 - one console of each kind reads as 4.0.2
# =================================================================================================
N12 = r"""
function scenario(list){
  var R={};
  reset(); fleet(list); state.console="ps5"; PHB.console="ps5"; PHB.platform="PS5"; PHB.upsFor="ps5"; PHB.pcName="ASUS";
  connPaint({ps5_ip:"10.0.0.80",connected:true,engine_ready:true,ps5_online:true,ps4_ip:"10.0.0.91",ps4_online:false});
  R.pill=CONN.slice(-1)[0];
  R.tabs=phbConsoles().map(phbTabWords);
  PHB.items=[{id:"leonidaloader",platform:"PS5",kind:"payload",title:"Leonida Menu",_k:"leonidaloader|"}];
  PHB.ups=[{id:"leonidaloader",platform:"PS5",title:"Leonida Menu",have:"v0.6",tag:"v0.7.1",newer:true,asset:"a.elf"}];
  DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
  DOM["#phbNote"]=new FakeEl("div",""); phbUpsPaint(); R.head=(/<div class="uh"><span>[^<]*<\/span>/.exec(DOM["#phbUps"].innerHTML)||[""])[0];
  R.also=DOM["#phbUps"].innerHTML.indexOf("data-also")>=0;
  phbPaint(); R.note=DOM["#phbNote"].textContent;
  return R;
}
OUT.one=scenario([FLEET[0]]);
OUT.two=scenario([FLEET[0],FLEET[1]]);
/* the confirms and the presses, PS5 + PS4 */
reset(); fleet([FLEET[0],FLEET[1]]); state.console="ps5"; CONFIRM=false; state.current=null;
var BK={title_id:"PPSA01234",name:"Riptide",platform:"PS5",source:"backup",backup_path:"/mnt/usb0/homebrew/PPSA01234.ffpfsc",
        base:[{install_key:"k1",kind:"backup",file:"Riptide.ffpfsc",size:5}]};
deleteTitle(BK); cleanReinstall(BK); stopAllHomebrew(null); installItem(BK,BK.base[0],"base",null);
OUT.asks=CONFIRMS.slice();
CONFIRM=true; TOASTS=[]; var PK={title_id:"CUSA01234",name:"Grounded",platform:"PS4",base:[{install_key:"k2",file:"g.pkg",size:5}]};
deleteTitle(PK); OUT.home=TOASTS.map(function(x){ return x[0]; }); TOASTS=[];    /* a package: how to delete it, naming the console */
NET=function(u,o){ var p=pathOf(u); if(p==="/api/install") return {ok:true,consoles:["ps5"]};
  if((p==="/api/payloads/update"||p==="/api/payloads/get") && o.method==="POST") return {ok:true,targets:["ps5"]};
  return {ok:true,api:2,platform:"PS5",console:"ps5",items:[],sig:"s"}; };
installItem(PK,PK.base[0],"base",null); await settle(); OUT.sent=TOASTS.map(function(x){ return x[0]; });
PHB.console="ps5"; PHB.base=API; PHB.items=[{id:"leonidaloader",platform:"PS5",kind:"payload",title:"Leonida Menu",_k:"leonidaloader|"},
  {id:"kraken-mount",platform:"PS5",kind:"payload",title:"Kraken Mount",_k:"kraken|",have:false}];
FETCHES=[]; TOASTS=[];
await phbUpOne({id:"leonidaloader",platform:"PS5",title:"Leonida Menu",have:"v0.6",tag:"v0.7.1",newer:true,asset:"a.elf"},null,false);
await phbGetOne("kraken-mount|PS5",false,null);
OUT.bodies=bodies("/api/payloads/update").concat(bodies("/api/payloads/get"));
OUT.going=TOASTS.map(function(x){ return x[0]; }).filter(function(x){ return /Updating|Downloading/.test(x); });
/* the PS4 picked: the Power section is the PS5's, both halves, as in 4.0.2 (the PC sent both there, unnamed) */
reset(); fleet([FLEET[0],FLEET[1]]); state.console="ps4"; state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"};
CONFIRM=true; CONFIRMS=[]; FETCHES=[]; NET=function(){ return {ok:true,stopped:[],failed:[],autostart:true,delay:5}; };
stopAllHomebrew(null,true); await settle();
DOM["#powerBox"]=new FakeEl("div",""); DOM["#powerNone"]=new FakeEl("div",""); await refreshAutostart();
OUT.p4power={ask:CONFIRMS.slice(), rest:asked("/api/rest/prepare"), auto:asked("/api/payloads/autostart")};
"""

# The same scenario run on master 2626416 (4.0.2), with the 4.0.2 pill computed by its refreshHealth's own lines - the words
# a page with one console of each kind showed then. Every value below was MEASURED there, not written from memory.
N12_402 = {
    "one": {"pill": ["online", "PS5 10.0.0.80 \u00b7 ready to install"], "tabs": ["PS5"],
            "head": "<div class=\"uh\"><span>Updates</span>", "also": False, "note": "Facts from the PS5 \u00b7 through ASUS"},
    "two": {"pill": ["online", "PS5 10.0.0.80 \u00b7 ready to install"], "tabs": ["PS5", "PS4"],
            "head": "<div class=\"uh\"><span>Updates</span>", "also": False, "note": "Facts from the PS5 \u00b7 through ASUS"},
    "bodies": [{"id": "leonidaloader", "platform": "PS5", "async": 1, "deliver": 1, "console": "ps5", "confirm": 1,
                "from": "updates"},
               {"id": "kraken-mount", "platform": "PS5", "force": False, "async": 1, "deliver": 1, "console": "ps5"}],
    "sent": "Sent to PS5 \u00b7 Grounded",
    "home": ["Delete \u201cGrounded\u201d from the PS5 home screen (Options \u2192 Delete). A package game removes itself "
             "completely that way \u2014 nothing is left behind."],
}


def judge_n12(o, en):
    asks = o.get("asks") or []
    want_asks = [en["tm_delete_from_the_ps5_this_removes_the"].replace("{p1}", "Riptide"),
                 en["tm_clean_reinstall_of_the_copy_on_the"].replace("{p1}", "Riptide"),
                 en["tm_stop_all_homebrew_before_rest_mode_this"],
                 en["tm_already_has_a_copy_on_this_ps5"].replace("{p1}", "Riptide").replace("{p2}", "drive usb0")
                 .replace("{p3}", "drive ext1").replace("{p4}", "drive ext1")]
    return [
        (o.get("one") == N12_402["one"], "N12: one PS5 - pill, tabs, the drawer's header and rows, the facts line: as 4.0.2",
         o.get("one")),
        (o.get("two") == N12_402["two"], "N12: a PS5 and a PS4 - the same, as 4.0.2", o.get("two")),
        (asks == want_asks, "N12: ...the delete, clean-reinstall, rest and second-copy questions are 4.0.2's words", asks),
        (N12_402["sent"] in (o.get("sent") or []), "N12: ...the install toast is 4.0.2's words", o.get("sent")),
        (o.get("home") == N12_402["home"], "N12: ...and how to delete a package names the console as 4.0.2 did", o.get("home")),
        (o.get("bodies") == N12_402["bodies"], "N12: ...the Update and Get bodies are 4.0.2's, field for field", o.get("bodies")),
        (o.get("going") == [], "N12: ...and no new toast says where a press goes", o.get("going")),
        ((o.get("p4power") or {}) == {"ask": [en["tm_stop_all_homebrew_before_rest_mode_this"]],
                                      "rest": ["/api/rest/prepare?console=ps5"], "auto": ["/api/payloads/autostart?console=ps5"]},
         "N12: the PS4 picked: the Power section's Stop and its switches are the PS5's, in 4.0.2's words (named now)",
         o.get("p4power")),
    ]


N12_PERT = [
    ("conWords", "  if(!conMany(id)) return consoleLabel(id);\n", ""),
    ("phbUpsPaint", " && conMany(PHB.console))?", " && true)?"),
    ("phbUpOne", "    if(inChain) body.auto=1;\n", "    body.auto=1;\n"),
    ("phbSayTargets", "  if(!many) return \"\";\n", ""),
    ("restCon", "  return (typeof setPowerCon===\"function\")?setPowerCon():curId();", "  return curId();"),
]


# =================================================================================================
# N13 - the cannot-reach panel waits for two misses
# =================================================================================================
N13 = r"""
reset(); fleet(); PROFILE.onConsole=true; PROFILE.platform="ps5"; PROFILE.consoleApi=""; PHB.servedCid="12d736d95e0a7c31";
API=PC; PHB.base=PC; state.onConsole=false; PHB.open=true; PHB.console="ps5-1"; PHB.cantMiss=0;
var ANS={ok:true,api:2,platform:"PS5",console:"ps5-1",console_id:"12d736d95e0a7c31",console_answered:false,items:[],sig:"s"};
NET=function(u){ if(baseOf(u)==="pc") return ANS; return {ok:true,on_console:true,items:null,api:2,state:{},sig:"c"}; };
await phbLoad(); OUT.first=PHB.pcCantReach;
await advance(5000); PHB.sig=""; await phbLoad(); OUT.early=PHB.pcCantReach;           /* 5 s later: still the PC's answer */
ANS.console_answered=true; PHB.sig=""; await phbLoad(); OUT.reset=PHB.cantMiss;        /* an answer in between starts again */
ANS.console_answered=false; PHB.sig=""; await phbLoad(); await advance(11000); PHB.sig=""; await phbLoad(); await settle();
OUT.second=PHB.pcCantReach;
API=""; PHB.base=""; PROFILE.onConsole=false;
"""


def judge_n13(o):
    return [
        (o.get("first") is False and o.get("early") is False,
         "N13: one 'cannot see it' - and a second five seconds later - leaves the PC's answer on screen", o),
        (o.get("reset") == 0, "N13: ...an answer that sees it in between starts the count again", o.get("reset")),
        (o.get("second") is True, "N13: ...two in a row at least ten seconds apart switch to the console itself", o.get("second")),
    ]


N13_PERT = [
    ("phbLoad", "      if(!PHB.cantMiss) PHB.cantMiss=Date.now()||1;\n      else if(Date.now()-PHB.cantMiss>=10000){",
     "      if(false) PHB.cantMiss=Date.now()||1;\n      else if(true){"),
    ("phbLoad", "    if(_cantMe && r.console_answered===true) PHB.cantMiss=0;\n", ""),
]


# =================================================================================================
# N14-N28 (4.0.3): each one a thing that was wired and that nothing ran, or a thing that was wired wrong - every check
# with its one-edit perturbation, as above.
# =================================================================================================
# N14 - Update all keeps the console it was pressed for: the header moved while its first row ran sent the second to the
# other PS5 (an update went to a console it was not pressed for); a change of server ends the walk
N14 = r"""
function upd(id){ return {id:id,platform:"PS5",title:id.toUpperCase(),have:"1",tag:"2",newer:true,asset:id+".elf"}; }
function setup(){
  reset(); fleet(); state.console="ps5-1"; PHB.console="ps5-1"; PHB.platform="PS5"; PHB.base=API; PHB.open=true;
  PHB.upsFor="ps5-1"; PHB.onConsole=false; PHB.pcApi=1; PHB.hold={}; PHB.dls={};
  PHB.items=[{id:"a",platform:"PS5",kind:"payload",title:"A",_k:"a|"},{id:"b",platform:"PS5",kind:"payload",title:"B",_k:"b|"}];
  PHB.ups=[upd("a"),upd("b")];
  DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
  DOM["#consoleSel"]=new FakeEl("select","");
}
setup();
var D=deferred(), n=0;
NET=function(u,o){ var p=pathOf(u); if(p==="/api/payloads/update" && o.method==="POST"){ n++; return n===1?D.p:{ok:true}; }
  return {ok:true,api:2,platform:"PS5",console:PHB.console,items:PHB.items,sig:"s"+n}; };
phbUpsPaint(); var all=DOM["#phbUps"].parts["#phbUpAll"];
OUT.drawn=!!(all && all.onclick);
if(all && all.onclick) all.onclick(); await settle();
curSet("ps5","picker"); await settle(); await advance(500);           /* the header moves to the other PS5 while row 1 runs */
OUT.moved=PHB.console;
D.res({ok:true}); await advance(3000);
OUT.bodies=bodies("/api/payloads/update").map(function(b){ return b.id+"->"+b.console; });
/* ...a change of server meanwhile ends the walk: its rows were the other server's */
setup(); n=0; var D2=deferred();
NET=function(u,o){ var p=pathOf(u); if(p.indexOf("/api/payloads/update")>=0 && o.method==="POST"){ n++; return n===1?D2.p:{ok:true}; }
  return {ok:true,api:2,platform:"PS5",console:PHB.console,items:PHB.items,sig:"t"+n}; };
phbUpsPaint(); all=DOM["#phbUps"].parts["#phbUpAll"]; FETCHES=[];
if(all && all.onclick) all.onclick(); await settle();
PHB.base="http://other:8710";
D2.res({ok:true}); await advance(3000);
OUT.served=FETCHES.filter(function(f){ return f.method==="POST" && f.url.indexOf("/api/payloads/update")>=0; }).map(function(f){ return f.url; });
PHB.base=API;
"""


def judge_n14(o):
    return [
        (o.get("drawn") is True and o.get("moved") == "ps5", "N14: Update all is drawn, and the header moved while it ran", o),
        (o.get("bodies") == ["a->ps5-1", "b->ps5-1"],
         "N14: Update all pressed for PS5 2 delivers every row to PS5 2, though the header moved to the other PS5 meanwhile",
         o.get("bodies")),
        (o.get("served") == ["/api/payloads/update"],
         "N14: ...and a change of server between two rows ends the walk - nothing is sent to the new server", o.get("served")),
    ]


N14_PERT = [
    ("phbUpOne", "  var pc0=(at && at.cid!=null)?String(at.cid):phbPressConsole(), moved=!!(at && pc0!==phbPressConsole());",
     "  var pc0=phbPressConsole(), moved=false;"),
    ("phbUpsPaint", "phbUpOne(list[k],null,true,null,{cid:_at0,it:_its[k]})", "phbUpOne(list[k],null,true,null,null)"),
    ("phbUpsPaint", "      if(k<list.length && PHB.base!==_base0) k=list.length;", "      if(false) k=list.length;"),
]

# N15 - the drawer's Stop button says what it stops, and asks once
N15 = r"""
reset(); fleet([FLEET[0],FLEET[1]]); state.console="ps5"; PHB.console="ps5"; PHB.platform="PS5"; PHB.upsFor="ps5"; PHB.hold={};
PHB.items=[{id:"leonidaloader",platform:"PS5",kind:"payload",title:"Leonida Menu",_k:"leonidaloader|"}];
PHB.ups=[{id:"leonidaloader",platform:"PS5",title:"Leonida Menu",have:"v0.6",tag:"v0.7.1",newer:true,asset:"a.elf"}];
PHB.dls={j1:"",j2:"http://ps5:8710"};
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
phbUpsPaint(); var h=DOM["#phbUps"].innerHTML, i=h.indexOf('id="phbUpStop"');
OUT.btn=i<0?"":h.slice(i, h.indexOf("</button>",i));
var stop=DOM["#phbUps"].parts["#phbUpStop"];
NET=function(){ return {ok:true}; };
CONFIRM=false; CONFIRMS=[]; FETCHES=[]; if(stop && stop.onclick) stop.onclick(); await settle();
OUT.no={asks:CONFIRMS.slice(), cancels:urls(function(f){ return f.url.indexOf("/api/download/cancel")>=0; })};
CONFIRM=true; CONFIRMS=[]; FETCHES=[]; if(stop && stop.onclick){ stop.disabled=false; stop.onclick(); } await settle();
OUT.yes={asks:CONFIRMS.length, cancels:urls(function(f){ return f.url.indexOf("/api/download/cancel")>=0; })};
PHB.dls={};
"""


def judge_n15(o, en):
    b = o.get("btn") or ""
    no, yes = o.get("no") or {}, o.get("yes") or {}
    return [
        (b.endswith(">" + en["cur_stop_dl"]) and ('data-tip="%s"' % en["cur_stop_dl_tip"].replace("{n}", "2")) in b,
         "N15: the drawer's Stop button reads 'Stop downloads' and its tip says what it stops (two downloads)", b),
        (no.get("asks") == [en["cur_stop_dl_ask"].replace("{n}", "2")] and no.get("cancels") == [],
         "N15: ...it asks first, and a No stops nothing", no),
        (yes.get("asks") == 1 and yes.get("cancels") == ["/api/download/cancel?job=j1", "http://ps5:8710/api/download/cancel?job=j2"],
         "N15: ...a Yes stops each download on its own server, by its own id", yes),
    ]


N15_PERT = [
    ("phbUpsPaint", "esc(t(\"cur_stop_dl\"))+'</button>'", "esc(t(\"phb_cancel\"))+'</button>'"),
    ("phbUpsPaint", "    if(typeof confirm===\"function\" && !confirm(tsub(\"cur_stop_dl_ask\",{n:phbDlCount()}))) return;\n", ""),
]

# N16 - the Power section's two settings name the PS5 they change, on the wire and in their answer
N16 = r"""
function power(list,cur){
  reset(); fleet(list); state.console=cur; state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"};
  NET=function(u){ return {ok:true,autostart:true,delay:30}; };
  DOM["#powerBox"]=new FakeEl("div",""); DOM["#powerNone"]=new FakeEl("div","");
}
power(FLEET,"ps5-1");
var sw=new FakeEl("button","sw"); sw.setAttribute("aria-checked","true");
await setAutoStartFlip(sw); await settle();
OUT.flip=asked("/api/payloads/autostart?on="); OUT.flipSaid=TOASTS.map(function(x){ return x[0]; });
FETCHES=[]; TOASTS=[]; await setHelperDelayPick("30"); await settle();
OUT.delay=asked("/api/payloads/autostart?delay="); OUT.delaySaid=TOASTS.map(function(x){ return x[0]; });
/* one PS5: the words exactly as they were */
power([FLEET[0],FLEET[1]],"ps5"); sw=new FakeEl("button","sw"); sw.setAttribute("aria-checked","true");
await setAutoStartFlip(sw); await settle(); OUT.oneSaid=TOASTS.map(function(x){ return x[0]; });
"""


def judge_n16(o, en):
    nm = "PS5 2 (14.42): "
    return [
        (o.get("flip") == ["/api/payloads/autostart?on=0&console=ps5-1"],
         "N16: the helpers' switch names PS5 2 on the wire", o.get("flip")),
        (o.get("delay") == ["/api/payloads/autostart?delay=30&console=ps5-1"], "N16: ...and so does the wait", o.get("delay")),
        (o.get("flipSaid") == [nm + en["tm_helpers_will_not_auto_start_load_them"]]
         and o.get("delaySaid") == [nm + en["set_delay_toast"].replace("{n}", "30")],
         "N16: ...and their answers say which PS5 they changed", [o.get("flipSaid"), o.get("delaySaid")]),
        (o.get("oneSaid") == [en["tm_helpers_will_not_auto_start_load_them"]],
         "N16: one PS5: the answer is 4.0.2's words", o.get("oneSaid")),
    ]


N16_PERT = [
    ("setAutoStartFlip", "api(\"/api/payloads/autostart?on=\"+(on?\"1\":\"0\")+(pc?(\"&console=\"+encodeURIComponent(pc)):\"\"))",
     "api(\"/api/payloads/autostart?on=\"+(on?\"1\":\"0\"))"),
    ("setHelperDelayPick", "+(pc?(\"&console=\"+encodeURIComponent(pc)):\"\")).then(", ").then("),
    ("conSaid", "  return conWords(String(cid))+\": \"+s;\n", "  return s;\n"),
]

# N17 - an open game panel and an open Send follow the header, unless a console was chosen in them; Send opens on it
N17 = r"""
reset(); fleet(); state.console="ps5";
var G={title_id:"CUSA01234",name:"Grounded",platform:"PS4",base:[{install_key:"k",file:"g.pkg",size:5}]};
DOM["#drawer"]=new FakeEl("div","drawer show"); DOM["#panelConsoleSel"]=new FakeEl("select",""); DOM["#panelConsoleWrap"]=new FakeEl("div","");
openDrawer=function(g,rep){ OPENED++; fillConsoleSel(g,!!rep); };
state.current=G; openDrawer(G,false); OUT.first=DOM["#panelConsoleSel"].value;
curSet("ps5-1","picker"); await settle(); OUT.followed=DOM["#panelConsoleSel"].value;
DOM["#panelConsoleSel"].value="ps4"; DOM["#panelConsoleSel"]._chose=G; openDrawer(G,true);      /* chosen in the panel */
curSet("ps5","picker"); await settle(); OUT.chosen=DOM["#panelConsoleSel"].value;
state.current=null; DOM["#drawer"]=null;
/* Send */
reset(); fleet(); state.console="ps5"; SEND.cid=""; SEND.busy=false; SEND.cidChosen=false; SEND.files=[];
DOM["#sendp"]=new FakeEl("div","");
_showSend=function(v){ if(v) DOM["#sendp"].classList.add("show"); else DOM["#sendp"].classList.remove("show"); };
sendInfo=function(){}; sendPaint=function(){}; sendPlanAll=function(){};
sendOpen(); OUT.s0=SEND.cid;
curSet("ps5-1","picker"); await settle(); OUT.s1=SEND.cid;                                    /* open, nothing pressed: it follows */
SEND.cid="ps4"; SEND.cidChosen=true; curSet("ps5","picker"); await settle(); OUT.s2=SEND.cid;  /* a chip pressed: it stands */
DOM["#sendp"].classList.remove("show"); state.console="ps5-1"; sendOpen(); OUT.s3=SEND.cid;   /* the next opening: the header's */
SEND.busy=true; SEND.cid="ps4"; state.console="ps5"; sendOpen(); OUT.s4=SEND.cid;              /* ...never while it sends */
SEND.busy=false; DOM["#sendp"]=null;
"""


def judge_n17(o):
    return [
        (o.get("first") == "ps5" and o.get("followed") == "ps5-1",
         "N17: an open game panel follows the header to PS5 2", [o.get("first"), o.get("followed")]),
        (o.get("chosen") == "ps4", "N17: ...unless a console was chosen in it", o.get("chosen")),
        (o.get("s0") == "ps5" and o.get("s1") == "ps5-1", "N17: an open Send nobody pressed a console in follows the header",
         [o.get("s0"), o.get("s1")]),
        (o.get("s2") == "ps4", "N17: ...a chip pressed in it stands", o.get("s2")),
        (o.get("s3") == "ps5-1", "N17: ...every opening starts on the header's console", o.get("s3")),
        (o.get("s4") == "ps4", "N17: ...and a send under way keeps its console", o.get("s4")),
    ]


N17_PERT = [
    ("curDrawer", "  if(pcs && !(pcs._chose && _sameGame(pcs._chose,state.current))) pcs._repick=1;\n", ""),
    ("curChanged", "  try{ curDrawer(); }catch(e){}\n", ""),
    ("curChanged", "  try{ curSend(); }catch(e){}\n", ""),
    ("fillConsoleSel", "  var prev=(keep && !sel._repick)?sel.value:\"\";", "  var prev=keep?sel.value:\"\";"),
    ("sendOpen", "  if(SEND.cid===\"\" || !SEND.busy){", "  if(SEND.cid===\"\"){"),
    ("curSend", " || SEND.cidChosen", ""),
    ("curDrawer", "  if(pcs && !(pcs._chose && _sameGame(pcs._chose,state.current))) pcs._repick=1;",
     "  if(pcs) pcs._repick=1;"),
]

# N18 - Settings keeps each console's answer by its id, and names one of two by its name
N18 = r"""
reset(); fleet(); state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"}; state.console="ps5-1"; state.engine=null;
SET.eng={}; SET.engBusy={};
setLoadTile=function(){}; setLoadAgent=function(){}; setPaintConsoleLive=function(){}; setPaintAbout=function(){};
NET=function(u){ var m=/\/api\/engine\/state\?console=([^&]+)/.exec(pathOf(u));
  return m?{ok:true,state:"ready",ready:true,shop_ok:true,shop_version:"v-"+decodeURIComponent(m[1])}:{ok:true}; };
await setProbeConsoles(false);
OUT.eng={ps5:(SET.eng.ps5||{}).shop_version, ps51:(SET.eng["ps5-1"]||{}).shop_version, ps4:(SET.eng.ps4||{}).shop_version,
         cur:(state.engine||{}).shop_version};
SET.eng={};
"""
N18_AFTER = ["setProbeConsoles"]


def judge_n18(o):
    e = o.get("eng") or {}
    return [
        (e.get("ps5") == "v-ps5" and e.get("ps51") == "v-ps5-1" and e.get("ps4") == "v-ps4",
         "N18: Settings keeps each console's own answer by its id - the two PS5s are two answers", e),
        (e.get("cur") == "v-ps5-1", "N18: ...and the engine of the console this page is about is PS5 2's", e.get("cur")),
    ]


N18_PERT = [("setProbeConsoles", "      SET.eng[s.id]=e;\n", "      SET.eng[s.plat]=e;\n")]

N18B = r"""
reset(); fleet(); state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"}; state.health={version:APP_VERSION};
SET.eng={ps5:{shop_version:APP_VERSION,shop_ok:true}, "ps5-1":{shop_version:APP_VERSION,shop_ok:true}, ps4:{shop_version:APP_VERSION,shop_ok:false}};
DOM["#aboutTable"]=new FakeEl("div",""); SET.aboutHtml="";
["#sumConsoles","#sumLibrary","#sumInstalling","#sumPower","#sumCheats","#sumNetwork","#sumLanguage","#sumTrouble","#sumAbout"].forEach(function(k){ DOM[k]=new FakeEl("div",""); });
led=function(on){ return on?"[on]":"[off]"; }; setCfgGet=function(k,d){ return d; }; langInfo=function(){ return null; };
setPaintAbout();
OUT.about=DOM["#aboutTable"].innerHTML; OUT.sum=DOM["#sumConsoles"].innerHTML;
SET.eng={};
"""
N18B_AFTER = ["setPaintAbout", "setPaintSummaries"]


def judge_n18b(o, en):
    a = o.get("about") or ""
    on = en["cur_about_on"]
    return [
        (on.replace("{console}", "PS5 (13.60)") in a and on.replace("{console}", "PS5 2 (14.42)") in a and en["ui_about_on_ps4"] in a,
         "N18: About names each of two PS5s by name and firmware, the PS4 as before", a[:400]),
        (o.get("sum") == "[on]PS5&nbsp;&nbsp;[on]PS5 2&nbsp;&nbsp;[off]PS4",
         "N18: ...and the section list's line reads 'PS5  PS5 2  PS4'", o.get("sum")),
    ]


N18B_PERT = [
    ("setPaintSummaries", "esc(s.many?(String(s.name||\"\")||s.plat.toUpperCase()):s.plat.toUpperCase())", "esc(s.plat.toUpperCase())"),
    ("setPaintAbout", "l:s.many?tsub(\"cur_about_on\",{console:conWords(s.id)}):t(s.plat===\"ps4\"?\"ui_about_on_ps4\":\"ui_about_on_ps5\")",
     "l:t(s.plat===\"ps4\"?\"ui_about_on_ps4\":\"ui_about_on_ps5\")"),
]

# N19 - the PC's fleet stays in view when it is lost; an answer from a server left behind, and another server's last word
N19 = r"""
/* PS5 2's own TV, the PC adopted and then lost (three missed polls) */
reset(); fleet(); PROFILE.onConsole=true; PROFILE.platform="ps5"; PROFILE.consoleApi=""; PHB.servedCid="12d736d95e0a7c31";
API=PC; state.onConsole=false; state.console="ps5-1"; DOM["#consoleSel"]=new FakeEl("select",""); _pcMiss=0; _pcLost=false;
var SELF={id:"ps5",platform:"ps5",name:"PS5 2",ip:"10.0.0.102",console_id:"12d736d95e0a7c31",fw:"14.42",online:true,self:true};
NET=function(u){ var p=pathOf(u); if(p.indexOf("/api/consoles")===0) return {consoles:[SELF]};
  if(p.indexOf("/api/payloads")===0) return {ok:true,on_console:true,platform:"PS5",console:"12d736d95e0a7c31",items:null,api:2,sig:"c",state:{}};
  return {ok:true}; };
companionLost(); companionLost(); companionLost(); await settle(); await advance(100);
var sel=DOM["#consoleSel"];
OUT.lost={api:API, shown:!!state.pcFleetShown, value:sel.value,
          opts:sel.children.map(function(o){ return [o.value,o.textContent,!!o.disabled]; }), mine:state.consoles.map(function(c){ return c.id; })};
API=""; PROFILE.onConsole=false; state.onConsole=false; _pcLost=false;
/* an answer from a server the page has left is not this fleet */
reset(); fleet(); DOM["#consoleSel"]=new FakeEl("select",""); var D=deferred(); NET=function(){ return D.p; };
API=PC; loadConsoles(); API=""; D.res({consoles:[{id:"x",platform:"ps5",name:"X",ip:"10.0.0.9",online:true}]}); await settle();
OUT.left=state.consoles.map(function(c){ return c.id; });
/* a look that did not finish keeps the SAME server's last word only: the console's own "ps5" (itself) says nothing of the PC's
   "ps5", the other PS5 */
reset(); PROFILE.onConsole=true; PROFILE.consoleApi=""; DOM["#consoleSel"]=new FakeEl("select","");
fleet([{id:"ps5",platform:"ps5",name:"PS5 2",ip:"10.0.0.102",online:true,self:true}]); CUR.lbase="";
API=PC; var F=JSON.parse(JSON.stringify(FLEET)); F[0].online=null;
NET=function(u){ return pathOf(u).indexOf("/api/consoles")===0?{consoles:F}:{ok:true}; };
loadConsoles(); await settle();
OUT.carry={online:state.consoleById.ps5.online, opt:(DOM["#consoleSel"].children[0]||{}).textContent};
API=""; PROFILE.onConsole=false;
"""


def judge_n19(o, en):
    lo = o.get("lost") or {}
    q = " \u00b7 " + en["cur_pc_quiet"]
    c = o.get("carry") or {}
    return [
        (lo.get("api") == "" and lo.get("shown") is True and lo.get("value") == "ps5-1"
         and lo.get("opts") == [["ps5", "PS5" + q, True], ["ps4", "PS4" + q, True], ["ps5-1", "PS5 2 \u25cf", False]],
         "N19: PS5 2's TV whose PC stopped answering keeps the PC's three consoles in view - the others greyed, 'PC not "
         "answering', PS5 2 picked", lo),
        (lo.get("mine") == ["ps5"], "N19: ...while the fleet the page works with is the console's own", lo.get("mine")),
        (o.get("left") == ["ps5", "ps4", "ps5-1"], "N19: an answer from a server the page has left changes nothing",
         o.get("left")),
        (c.get("online") is None and c.get("opt") == "PS5",
         "N19: after a change of server another server's last word is not carried over: 'checking', no dot", c),
    ]


N19_PERT = [
    ("companionLost", "  if((state.consoles||[]).length>1) state.pcFleet=state.consoles.slice();\n", ""),
    ("loadConsoles", "    var kept=(onLane && state.pcFleet && state.pcFleet.length>list.length)?state.pcFleet:null;", "    var kept=null;"),
    ("loadConsoles", "    if(asked!==API) return;\n", ""),
    ("loadConsoles", "    var prev=(CUR.lbase===asked && state.consoleById)||{}, list=(r&&r.consoles)||[];",
     "    var prev=state.consoleById||{}, list=(r&&r.consoles)||[];"),
]

# N20 - Stop all homebrew on a console's own TV is that console's; the Power section's halves are one PS5
N20 = r"""
function stopRec(){ NET=function(){ return {ok:true,stopped:[],failed:[],autostart:true,delay:5}; }; }
/* the PS5's own TV (PS5 + PS4, the PC adopted): a look at the PS4's tab moves the page - not what Stop all homebrew stops */
reset(); fleet([FLEET[0],FLEET[1]]); PROFILE.onConsole=true; PROFILE.platform="ps5"; PHB.servedCid="25301f11020487ef";
state.console="ps5"; state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"};
DOM["#consoleSel"]=new FakeEl("select","");
var H={ps5_ip:"10.0.0.80",connected:true,engine_ready:true,ps5_online:true,ps4_ip:"10.0.0.91",ps4_online:false,
       console_list:[{id:"ps5",online:true,engine_ready:true},{id:"ps4",online:false}]};
stopRec(); state.health=H; curSet("ps4","tab"); await settle(); connPaint(H);
OUT.tv1={pill:(CONN.slice(-1)[0]||[])[1]};
CONFIRMS=[]; FETCHES=[]; stopRec(); stopAllHomebrew(null); await settle();
OUT.tv1.rest=asked("/api/rest/prepare"); OUT.tv1.ask=CONFIRMS[0]||"";
/* PS5 2's own TV, both PS5s: the other PS5 looked at - Settings' Stop and the helpers stay on PS5 2 */
reset(); fleet(); PROFILE.onConsole=true; PROFILE.platform="ps5"; PHB.servedCid="12d736d95e0a7c31"; state.console="ps5-1";
state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"}; DOM["#consoleSel"]=new FakeEl("select","");
var H2={ps5_ip:"10.0.0.80",connected:false,engine_ready:false,ps5_online:false,ps4_ip:"10.0.0.91",ps4_online:false,
        console_list:[{id:"ps5",online:false},{id:"ps5-1",online:true,engine_ready:true},{id:"ps4",online:false}]};
stopRec(); state.health=H2; curSet("ps5","tab"); await settle(); connPaint(H2);
OUT.tv2={};
CONFIRMS=[]; FETCHES=[]; stopRec(); stopAllHomebrew(null); await settle();
DOM["#powerBox"]=new FakeEl("div",""); DOM["#powerNone"]=new FakeEl("div",""); await refreshAutostart();
OUT.tv2.rest=asked("/api/rest/prepare"); OUT.tv2.auto=asked("/api/payloads/autostart"); OUT.tv2.ask=CONFIRMS[0]||"";
PROFILE.onConsole=false;
/* a PC's page, the PS4 picked: Stop all homebrew is the Power section's, one PS5 - both halves. (Until 4.0.4 the header's
   shortcut stopped the PS4 here: nothing of ours to stop, said as a success, and "All stopped" about the PS5.) */
reset(); fleet([FLEET[0],FLEET[1]]); state.console="ps4"; state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"};
CONFIRMS=[]; FETCHES=[]; stopRec(); stopAllHomebrew(null); await settle();
DOM["#powerBox"]=new FakeEl("div",""); DOM["#powerNone"]=new FakeEl("div",""); await refreshAutostart();
OUT.pc={rest:asked("/api/rest/prepare"), auto:asked("/api/payloads/autostart"), asks:CONFIRMS.slice()};
"""


def judge_n20(o, en):
    t1, t2, pc = o.get("tv1") or {}, o.get("tv2") or {}, o.get("pc") or {}
    return [
        (t1.get("rest") == ["/api/rest/prepare?console=ps5"] and t1.get("ask") == en["tm_stop_all_homebrew_before_rest_mode_this"],
         "N20: on the PS5's own TV, the PS4's tab looked at, Stop all homebrew is still the PS5's - named, 4.0.2's words",
         t1),
        ((t1.get("pill") or "").startswith("PS4 10.0.0.91"), "N20: ...while the pill is about the PS4 the page moved to",
         t1.get("pill")),
        (t2.get("rest") == ["/api/rest/prepare?console=ps5-1"]
         and t2.get("ask") == en["cur_rest_ask_ps5"].replace("{console}", "PS5 2 (14.42)"),
         "N20: on PS5 2's own TV with the other PS5 looked at, Settings' Stop stops PS5 2, and says so", t2),
        (t2.get("auto") == ["/api/payloads/autostart?console=ps5-1"], "N20: ...and the helpers' settings there are PS5 2's",
         t2.get("auto")),
        (pc.get("rest") == ["/api/rest/prepare?console=ps5"]
         and pc.get("asks") == [en["tm_stop_all_homebrew_before_rest_mode_this"]],
         "N20: a PC's page with the PS4 picked: Stop all homebrew stops the PS5 the Power section is about - never the PS4", pc),
        (pc.get("auto") == ["/api/payloads/autostart?console=ps5"], "N20: ...whose switches are that PS5's too", pc.get("auto")),
    ]


N20_PERT = [
    # (4.0.4: restCon's own copy of the console-TV rule went with the header's shortcut; setPowerCon's, below, is the rule)
    ("restCon", "  return (typeof setPowerCon===\"function\")?setPowerCon():curId();", "  return curId();"),
    ("setPowerCon", "  if(PROFILE.onConsole){ var me=consoleForThisPage(); return (me && !consoleIsPs4(me))?me:\"\"; }\n", ""),
    ("stopAllHomebrew", "  var cid=restCon(), known=", "  var cid=curId(), known="),
]

# N21 - an answer names the console the press was for: phbDo, the drawer's Restart, a check's toast
N21 = r"""
reset(); fleet(); state.console="ps5-1"; PHB.console="ps5-1"; PHB.platform="PS5"; PHB.base=API; PHB.open=false; PHB.onConsole=false;
var IT={id:"ftpsrv",kind:"payload",platform:"PS5",title:"ftpsrv",file:"ftpsrv.elf",_k:"ftpsrv|"};
PHB.items=[IT]; PHB.hold={}; PHB.busy={};
var D=deferred(); NET=function(u,o){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/run")===0 || p.indexOf("/api/payloads/restart")===0) return D.p;
  return {ok:true,api:2,platform:"PS5",console:PHB.console,items:[IT],sig:"s"}; };
phbDo(IT,tile(),"run",false,0); await settle();
PHB.console="ps5";                                   /* a tab moved while it ran */
D.res({ok:true,message:"ftpsrv started"}); await advance(500);
OUT.run=TOASTS.map(function(x){ return x[0]; });
/* the drawer's Restart */
PHB.console="ps5-1"; TOASTS=[]; FETCHES=[]; D=deferred();
phbRestartPress(IT); await settle(); PHB.console="ps5";
D.res({ok:true,message:"ftpsrv restarted"}); await advance(500);
OUT.rst=TOASTS.map(function(x){ return x[0]; }); OUT.rstBody=(bodies("/api/payloads/restart")[0]||{}).console;
/* a check somebody asked for, about PS5 2 */
PHB.console="ps5-1"; PHB.pcApi=1; PHB.dropRows={}; PHB.upsSeen={}; TOASTS=[];
phbUpsTake({items:[{id:"ftpsrv",platform:"PS5",title:"ftpsrv",have:"1",tag:"2",newer:true}]},"ps5-1",true);
OUT.chk=TOASTS.map(function(x){ return x[0]; });
"""


def judge_n21(o, en):
    p = "PS5 2 (14.42): "
    run, rst, chk = o.get("run") or [], o.get("rst") or [], o.get("chk") or []
    return [
        (any(x.startswith(p) for x in run) and not any(x.startswith("PS5 (13.60)") for x in run),
         "N21: a Run's answer names PS5 2, the console it was pressed for - not the tab moved to meanwhile", run),
        (any(x.startswith(p) for x in rst) and o.get("rstBody") == "ps5-1",
         "N21: ...the drawer's Restart too, on the wire and in its answer", [rst, o.get("rstBody")]),
        (chk == [p + en["phb_upd"].replace("{n}", "1")], "N21: ...and a check's answer says which PS5 it is about", chk),
    ]


N21_PERT = [
    ("phbDo", "  var cid0=phbPressConsole();\n", "  var cid0=\"\";\n"),
    ("phbConSaid", "  return conWords(cid)+\": \"+s;\n", "  return s;\n"),
    ("phbRestartPress", "    if(r && r.ok) toast(phbConSaid(cid0,String(r.message||\"\")||tsub(\"phb_restarted\",{title:title})),\"ok\");",
     "    if(r && r.ok) toast(String(r.message||\"\")||tsub(\"phb_restarted\",{title:title}),\"ok\");"),
    ("phbUpsTake", "  else if(news && PHB.quietGen!==PHB.checkGen) toast(phbConSaid(asked,n?tsub(\"phb_upd\",{n:n}):t(\"phb_upd_none\")),\"ok\");",
     "  else if(news && PHB.quietGen!==PHB.checkGen) toast(n?tsub(\"phb_upd\",{n:n}):t(\"phb_upd_none\"),\"ok\");"),
]

# N22 - the duplicate is cleared on the console named; a package's clean reinstall and its delete name PS5 2; Settings'
# console picker names two PS5s as the rest of the page does
N22 = r"""
reset(); fleet(); state.console="ps5-1"; API=""; PHB.cat=null; PHB.catP=null;
appRootOf=function(){ return ""; };
var G={title_id:"PPSA01234",name:"Riptide",platform:"PS5",copies:2,other_path:"/mnt/ext1/homebrew/PPSA01234"};
CONFIRM=true; NET=function(u){ return pathOf(u).indexOf("/api/game/dedupe")===0?{ok:true,message:"Cleared"}:{items:[]}; };
clearDuplicate(G,"ps5-1"); await settle();
OUT.dedupe=asked("/api/game/dedupe");
CONFIRM=false; CONFIRMS=[]; state.current=null;
var PK={title_id:"CUSA01234",name:"Grounded",platform:"PS4",base:[{install_key:"k2",file:"g.pkg",size:5}]};
cleanReinstall(PK); OUT.cleanPkg=CONFIRMS.slice();
CONFIRM=true; TOASTS=[]; deleteTitle(PK); OUT.home=TOASTS.map(function(x){ return x[0]; });
DOM["#cheatCon"]=new FakeEl("div",""); setConPick("#cheatCon","ps5-1",function(){}); OUT.pick=DOM["#cheatCon"].innerHTML;
"""


def judge_n22(o, en):
    nm = "PS5 2 (14.42)"
    pk = o.get("pick") or ""
    return [
        (o.get("dedupe") == ["/api/game/dedupe?tid=PPSA01234&console=ps5-1"],
         "N22: Clear the duplicate names the console it clears it on", o.get("dedupe")),
        (o.get("cleanPkg") == [en["tm_clean_reinstall_of_1_on_your_console"].replace("{p1}", "Grounded").replace("{console}", nm)],
         "N22: a package's clean reinstall asks about PS5 2 (14.42) by name", o.get("cleanPkg")),
        (o.get("home") == [en["gp_delete_from_home"].replace("{name}", "Grounded").replace("{console}", nm)],
         "N22: ...and how to delete a package names it the same way", o.get("home")),
        ((">PS5 (13.60)</button>" in pk) and (">PS5 2 (14.42)</button>" in pk) and (">PS4</button>" in pk),
         "N22: Settings' console picker names the two PS5s by name and firmware, the PS4 as before", pk),
    ]


N22_PERT = [
    ("clearDuplicate", "+\n               (dc?(\"&console=\"+encodeURIComponent(dc)):\"\")", ""),
    ("cleanReinstall", "  if(window.confirm((consoleIsPs4(_crCon)||conMany(_crCon))", "  if(window.confirm((consoleIsPs4(_crCon))"),
    ("deleteTitle", "toast(tsub(\"gp_delete_from_home\",{name:g.name,console:conWords(panelConsole(g))}),\"ok\");",
     "toast(tsub(\"gp_delete_from_home\",{name:g.name,console:consoleLabel(panelConsole(g))}),\"ok\");"),
    ("setConPick", "esc(conMany(c.id)?conWords(c.id):String(c.platform||\"ps5\").toUpperCase())",
     "esc(String(c.platform||\"ps5\").toUpperCase())"),
]

# N23 - a console's own lane keeps its tab to itself; the first console of a kind reads health's own keys; "Also on" only
# beside this page's own press; a found chip of an address PS5 2 holds writes nothing
N23 = r"""
reset(); fleet([{id:"ps5",platform:"ps5",name:"PS5 2",ip:"10.0.0.102",online:true,self:true}]); state.console="ps5";
state.onConsole=true; PHB.onConsole=true; PHB.console="12d736d95e0a7c31"; PHB.platform="PS5"; PHB.cat={items:[]};
DOM["#phbTabs"]=new FakeEl("div","");
NET=function(u){ return {ok:true,on_console:true,platform:"PS5",console:"12d736d95e0a7c31",items:null,api:2,sig:"c",
                         state:{have:[],live:[],apps:[],kept:[]}}; };
phbPaint(); var tb=DOM["#phbTabs"].children[0]; if(tb) tb.onclick(); await settle();
OUT.own={tab:!!tb, pick:CUR.pick, ls:LS["pms.console"]||""};
state.onConsole=false; PHB.onConsole=false; PHB.cat=null;
reset(); fleet(); state.console="ps5"; connPaint({ps5_ip:"10.0.0.80",connected:true,engine_ready:false,ps5_online:false});
OUT.first=CONN.slice(-1)[0];
reset(); fleet(); state.console="ps5-1"; PHB.console="ps5-1"; PHB.platform="PS5"; PHB.upsFor="ps5-1"; PHB.hold={};
PHB.items=[{id:"leonidaloader",platform:"PS5",kind:"payload",title:"Leonida Menu",_k:"leonidaloader|"}];
PHB.ups=[{id:"leonidaloader",platform:"PS5",title:"Leonida Menu",have:"v0.6",tag:"v0.7.1",newer:true,asset:"a.elf",
          also:[{id:"ps5",name:"PS5",fw:"13.60"}]}];
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
PHB.workKey=";leonidaloader|PS5;"; phbUpsPaint(); OUT.busyElse=DOM["#phbUps"].innerHTML.indexOf("data-also")>=0;
PHB.hold["u:leonidaloader|PS5"]={txt:"Working",until:Date.now()+60000}; DOM["#phbUps"]=new FakeEl("div",""); phbUpsPaint();
OUT.busyMine=DOM["#phbUps"].innerHTML.indexOf("data-also")>=0; PHB.workKey=""; PHB.hold={};
reset(); fleet(); state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"};
CARDS={}; card("ps5","ps5"); card("ps5-1","ps5"); card("ps4","ps4");
CARDS["ps5"].input.value="10.0.0.80"; CARDS["ps5-1"].input.value="10.0.0.102"; CARDS["ps4"].input.value="10.0.0.91";
DOM["#discoverResults"]=new FakeEl("div","");
SET.found=[{ip:"10.0.0.102",ports:[8710,8084],confirmed:true,platform:"ps5",state:"shop",version:"4.0.3",fw:"14.42",supported:true}];
setPaintFound(); var chip=buttonsOf(CARDS["ps5-1"].found)[0]||null;
TOASTS=[]; SAVES=[]; if(chip) chip.onclick(); await settle();
OUT.chip={found:!!chip, said:TOASTS.map(function(x){ return x[0]; }), saves:SAVES.slice(), box:CARDS["ps5-1"].input.value};
SET.found=null;
"""


def judge_n23(o, en):
    own, ch = o.get("own") or {}, o.get("chip") or {}
    return [
        (own.get("tab") is True and own.get("pick") == "" and own.get("ls") == "",
         "N23: on a console's own lane its tab is the panel's own business - nothing is remembered as the page's choice", own),
        (o.get("first") == ["online", "PS5 10.0.0.80" + en["msg_conn_engine_not_ready"]],
         "N23: the first PS5 is read from health's own keys, as in 4.0.2 (answering, its engine not ready)", o.get("first")),
        (o.get("busyElse") is False and o.get("busyMine") is True,
         "N23: 'Also on' stands beside this page's own press only, never beside a row at work for another reason",
         [o.get("busyElse"), o.get("busyMine")]),
        (ch.get("found") is True and ch.get("said") == [en["cur_held"].replace("{ip}", "10.0.0.102").replace("{console}", "PS5 2 (14.42)")]
         and ch.get("saves") == [] and ch.get("box") == "10.0.0.102",
         "N23: Find's chip of an address PS5 2 holds says so and writes nothing", ch),
    ]


N23_PERT = [
    ("phbPaint", "          if(c.id && !c.none && !_own && typeof curSet===\"function\") curSet(c.id,\"tab\");",
     "          if(c.id && !c.none && typeof curSet===\"function\") curSet(c.id,\"tab\");"),
    ("connPillFor", "  if(!c || !c.ip || String(c.ip)===out.ip ||", "  if(!c || !c.ip ||"),
    ("phbUpsPaint", "(!say.working || phbHolding(\"u:\"+u.id+\"|\"+u.platform))", "true"),
    ("setPaintFound", "      if(w.held && !w.legacy){ toast(tsub(\"cur_held\",{ip:String(x.ip||\"\"),console:w.name}),\"ok\"); return; }\n", ""),
]

# N24 - the console's own address is learned, at boot and later (4.0.4: the lane's Stop-all shortcut is gone)
N24 = r"""
reset(); state.onConsole=true; PROFILE.onConsole=false; API="";
_healthBusy=false; paintConnRow=function(){}; artNudge=function(){}; onConsoleBadge=function(){ state.onConsole=true; };
NET=function(u){ return pathOf(u).indexOf("/api/health")===0?{ok:true,on_console:true,platform:"ps5",lan_ip:"10.0.0.102",
  console_id:"12d736d95e0a7c31",version:APP_VERSION}:{ok:true}; };
refreshHealth(); await settle();
OUT.lane={ip:PROFILE.servedIp};
reset(); state.onConsole=false; PROFILE.onConsole=false; API="";
FJT=function(u){ if(u.indexOf("/api/health")>=0) return Promise.resolve({ok:true,on_console:true,platform:"ps5",lan_ip:"10.0.0.102",
  console_id:"12d736d95e0a7c31"}); return Promise.reject(new Error("no")); };
var DONE=0; resolveApiFrom(function(){ DONE++; }); await settle(); await advance(100);
OUT.boot={done:DONE, ip:PROFILE.servedIp, on:PROFILE.onConsole};
PROFILE.onConsole=false; state.onConsole=false;
"""
N24_AFTER = ["refreshHealth", "resolveApiFrom"]


def judge_n24(o):
    la, bo = o.get("lane") or {}, o.get("boot") or {}
    return [
        (la.get("ip") == "10.0.0.102", "N24: on a console's own lane its own address is learned from its health", la),
        (bo.get("done") == 1 and bo.get("on") is True and bo.get("ip") == "10.0.0.102",
         "N24: the page's first answer from a console gives its own address too, before any PC is adopted", bo),
    ]


N24_PERT = [
    ("refreshHealth", "      if(h.lan_ip && !PROFILE.servedIp) PROFILE.servedIp=String(h.lan_ip);\n", ""),
    ("resolveApiFrom", "      if(h.lan_ip) PROFILE.servedIp=String(h.lan_ip);\n", ""),
]

# N25 - a move's progress is asked of the console it was sent to, and what it says names that console
N25 = r"""
reset(); fleet(); state.console="ps5-1"; state.current=null; _moveCon=""; _moveT=null;
var G={title_id:"PPSA01234",name:"Riptide",platform:"PS5",source:"usb0",size:5,local_path:"/mnt/usb0/homebrew/PPSA01234.ffpfsc"};
prompt=function(){ return "1"; };
var MV=0;
NET=function(u,o){ var p=pathOf(u);
  if(p.indexOf("/api/devices")===0) return {consoles:[{id:"ps5-1",devices:[{id:"usb0",label:"USB",free:99,detected:true},
                                                                          {id:"ext1",label:"Ext",free:999,detected:true}]}]};
  if(p==="/api/move") return {ok:true};
  if(p.indexOf("/api/move/status")===0){ MV++; return MV===1?{active:true,name:"Riptide",percent:40}:{done:true,ok:true,name:"Riptide"}; }
  return {ok:true}; };
moveGame(G); await settle();
state.console="ps5";                                  /* the page moved to the other PS5 while it copies */
await advance(5000);
OUT.move={body:(bodies("/api/move")[0]||{}).console, status:asked("/api/move/status"), said:TOASTS.map(function(x){ return x[0]; })};
_moveCon="";
"""


def judge_n25(o, en):
    m = o.get("move") or {}
    p = "PS5 2 (14.42): "
    said = m.get("said") or []
    return [
        (m.get("body") == "ps5-1" and m.get("status") == ["/api/move/status?console=ps5-1"] * 2,
         "N25: a move's progress is asked of PS5 2, the console it was sent to, after the page moved to the other PS5", m),
        (p + en["tm_moving_to"].replace("{p1}", "Ext") in said and p + en["tm_moved_ok"].replace("{p1}", "Riptide") in said,
         "N25: ...and its words name that console", said),
    ]


N25_PERT = [
    ("pollMove", "  var _mc=_moveCon||(state.current&&panelConsole(state.current))||state.console||\"\";",
     "  var _mc=(state.current&&panelConsole(state.current))||state.console||\"\";"),
    ("moveGame", "      _moveCon=_mvC;\n", ""),
    ("moveGame", "toast(conSaid(_mvC,tsub(\"tm_moving_to\",{p1:dst.label})),\"ok\");", "toast(tsub(\"tm_moving_to\",{p1:dst.label}),\"ok\");"),
]

# N26 - "two misses in a row" are two of this tab's looks: a tab and an opening start the count again
N26 = r"""
reset(); fleet(); state.console="ps5"; PHB.open=true; PHB.console="ps5-1"; PHB.cantMiss=Date.now()-60000;
phbTabTo("ps5","",true); OUT.tab=PHB.cantMiss;
PHB.cantMiss=Date.now()-60000; PHB.open=false; NET=function(){ return {ok:true,api:2,platform:"PS5",console:"ps5",items:[],sig:"s"}; };
openPHB(); OUT.open=PHB.cantMiss; await settle();
PHB.open=false;
"""


def judge_n26(o):
    return [
        (o.get("tab") == 0, "N26: a tab forgets a 'cannot see it' counted on the console before", o.get("tab")),
        (o.get("open") == 0, "N26: ...and so does opening the panel", o.get("open")),
    ]


N26_PERT = [("phbTabTo", "  PHB.cantMiss=0;\n", ""), ("openPHB", "  PHB.cantMiss=0;\n", "")]

# N27 - the Queue's install rows name one of two PS5s by name and firmware; one console of a kind as before
N27 = r"""
reset(); fleet(); API=PC; PHB.base=PC;
function dock(){ DOM["#dock"]=new FakeEl("div","dock open"); DOM["#dock"].parts.lbl=new FakeEl("span","lbl"); DOM["#qring"]=new FakeEl("div","qring");
  DOM["#qn"]=new FakeEl("span",""); DOM["#dockbody"]=new FakeEl("div",""); DOM["#startQueue"]=new FakeEl("button",""); }
/* (4.0.4, CONTRACT Q2: where a row goes is its middle column - "PS5 2 (14.42) decides the drive") */
function sub(id){ var r=DOM["#dockbody"].querySelector('[data-qid="'+id+'"]'); var k=r&&r.querySelector(".qmid .qo"); return k?(k._html||k._text||""):null; }
dock(); state.serverTasks=[{id:"job-1",name:"Grounded",kind:"pkg",lane:"install",console:"ps5-1",state:"transferring",pct:40,msg:"x"},
                           {id:"job-2",name:"Riptide",kind:"pkg",lane:"install",console:"ps4",state:"transferring",pct:40,msg:"x"}];
renderQueue(); OUT.q2=[sub("job-1"),sub("job-2")];
fleet([FLEET[0],FLEET[1]]); dock();
state.serverTasks=[{id:"job-3",name:"Grounded",kind:"pkg",lane:"install",console:"ps5",state:"transferring",pct:40,msg:"x"}];
renderQueue(); OUT.q1=sub("job-3");
state.serverTasks=[]; API=""; PHB.base="";
"""


def judge_n27(o):
    q2 = o.get("q2") or [None, None]
    q1 = o.get("q1") or ""
    return [
        ("PS5 2 (14.42)" in (q2[0] or "") and "PS4" in (q2[1] or ""),
         "N27: the Queue's install rows name PS5 2 by name and firmware, the PS4 as before", q2),
        ("PS5" in q1 and "(13.60)" not in q1, "N27: ...and one PS5 is named as in 4.0.2", q1),
    ]


N27_PERT = [
    ("qTaskDest", "nm=c?conWords(c):\"\"", "nm=c?consoleName(c):\"\""),
]

# N29 - Stop all homebrew: an answer that did not come is not a stop (4.0.4, CONTRACT B2)
N29 = r"""
var RS=[]; setPaintRest=function(){ RS.push(state.restNote); };
function laneStop(rest,health){
  reset(); fleet([{id:"ps5",platform:"ps5",name:"PS5",online:true}]); state.onConsole=true; state.restNote=null; RS=[];
  NET=function(u){ var p=pathOf(u);
    if(p.indexOf("/api/rest/prepare")===0) return rest;
    if(p.indexOf("/api/health")===0) return health;
    return {ok:true}; };
}
function said(){ return {toasts:TOASTS.map(function(x){ return x[0]+"|"+x[1]; }), health:asked("/api/health").length, note:RS.slice()}; }
/* the console's own page: no answer in 50 s - the console was still at it */
laneStop(new Promise(function(){}), {ok:true,on_console:true}); stopAllHomebrew(null); await settle(); await advance(52000);
OUT.timeout=said();
/* the answer lost and the shop gone a moment later: it quit, which it does only once everything is stopped */
laneStop({__reject:"Failed to fetch"}, {__reject:"Failed to fetch"}); stopAllHomebrew(null); await settle(); await advance(6000);
OUT.gone=said();
/* the answer lost and the shop still answering: it did not quit, so it did not stop everything */
laneStop({__reject:"Failed to fetch"}, {ok:true,on_console:true}); stopAllHomebrew(null); await settle(); await advance(6000);
OUT.up=said();
/* a PC's page: the PC did not answer */
laneStop({__reject:"Failed to fetch"}, {ok:true}); state.onConsole=false; stopAllHomebrew(null); await settle(); await advance(6000);
OUT.pc=said();
/* a PC busy with PS5 2's install: its sentence, in the reader's language, naming the install and the console */
reset(); fleet(); state.console="ps5-1"; state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"};
NET=function(u){ return pathOf(u).indexOf("/api/rest/prepare")===0?{__status:409,ok:false,error:"busy",task:"Astro Bot",console:"ps5-1",
  console_name:"PS5 2 (14.42)",message:"Astro Bot is still being sent to PS5 2 (14.42) - let it finish before stopping the console's payloads."}:{ok:true}; };
stopAllHomebrew(null); await settle(); OUT.busy=TOASTS.map(function(x){ return x[0]; });
"""


def judge_n29(o, en):
    ok_ = en["tm_homebrew_stopped_safe_to_rest_the_console"] + "|ok"
    no = en["tm_the_console_did_not_confirm_that_anything"] + "|err"
    t, g, u, p = (o.get(k) or {} for k in ("timeout", "gone", "up", "pc"))
    return [
        (t.get("toasts") == [no] and t.get("health") == 0 and t.get("note") == [],
         "N29: on a console's own page, no answer in time is \"did not confirm\" - never \"safe to rest\" - and nothing is asked", t),
        (g.get("toasts") == [ok_] and g.get("health") == 1 and g.get("note") == ["ok"],
         "N29: ...an answer lost and the shop gone a moment later is the stop it made (it quits only then)", g),
        (u.get("toasts") == [no] and u.get("health") == 1 and u.get("note") == [],
         "N29: ...an answer lost and the shop still answering is \"did not confirm\"", u),
        (p.get("toasts") == [en["tm_the_pc_did_not_answer_so_nothing"] + "|err"] and p.get("health") == 0,
         "N29: on a PC's page, a PC that did not answer is said so, and nothing more is asked", p),
        (o.get("busy") == [en["set_rest_busy_task"].replace("{console}", "PS5 2 (14.42)").replace("{name}", "Astro Bot")],
         "N29: a PC busy with that console's install says so in the reader's language, naming the install and the console",
         o.get("busy")),
    ]


N29_PERT = [
    ("stopAllHomebrew", "    if(state.onConsole && !(e && String(e.message||e)===\"timeout\"))\n",
     "    if(state.onConsole){ toast(t(\"tm_homebrew_stopped_safe_to_rest_the_console\"),\"ok\"); return; }\n    if(false)\n"),
    ("stopAllHomebrew", "    if(state.onConsole && !(e && String(e.message||e)===\"timeout\"))\n", "    if(state.onConsole)\n"),
    ("restQuitCheck", "    return api(\"/api/health\",{},4000).then(function(h){ return !(h && (h.ok===true || h.on_console)); },",
     "    return api(\"/api/health\",{},4000).then(function(h){ return true; },"),
    ("stopAllHomebrew", "      toast((r.task&&_who)?tsub(\"set_rest_busy_task\",{console:_who,name:String(r.task)}):(r.message||t(\"set_rest_busy\")),\"err\");",
     "      toast(r.message||t(\"set_rest_busy\"),\"err\");"),
]

# N30 - Settings' Rescan reloads the library once, and a console's {} is no rescan (4.0.4, CONTRACT B2)
N30 = r"""
reset(); fleet(); API=""; state.onConsole=false; _healthBusy=false; paintConnRow=function(){}; artNudge=function(){};
onConsoleBadge=function(){ state.onConsole=true; };
var LOADS=0; loadLibrary=function(){ LOADS++; }; _libGen=3; _libScan={busy:false,done:0}; _appsSig=null;
function words(){ return TOASTS.map(function(x){ return x[0]; }); }
var RD=deferred(), HD=deferred();
NET=function(u){ var p=pathOf(u); if(p==="/api/rescan") return RD.p; if(p.indexOf("/api/health")===0) return HD.p; return {ok:true}; };
doRescan(null); await settle();                                   /* Settings' Rescan is pressed */
NOW+=50; refreshHealth(); await settle();                          /* the health poll goes out while the PC rescans */
NOW+=900; RD.res({ok:true,count:5,gen:4}); await settle();         /* the rescan answers: the counter is 4 */
NOW+=50; HD.res({ok:true,version:APP_VERSION,library_gen:3}); await settle();   /* ...and the poll's old 3 comes after it */
OUT.r1={loads:LOADS, gen:_libGen, said:words()};
TOASTS=[]; _healthBusy=false; NOW+=6000;
NET=function(u){ return pathOf(u).indexOf("/api/health")===0?{ok:true,version:APP_VERSION,library_gen:4}:{ok:true}; };
refreshHealth(); await settle(); OUT.r2={loads:LOADS, said:words()};               /* the next poll: nothing changed */
TOASTS=[]; _healthBusy=false; NOW+=6000;
NET=function(u){ return pathOf(u).indexOf("/api/health")===0?{ok:true,version:APP_VERSION,library_gen:5}:{ok:true}; };
refreshHealth(); await settle(); OUT.r3={loads:LOADS, said:words()};               /* a rescan the PC made by itself */
/* a console asked to rescan: the PS4 answers {} for a route it does not have, the PS5 refuses */
TOASTS=[]; LOADS=0; NET=function(u){ return pathOf(u)==="/api/rescan"?{}:{ok:true}; }; doRescan(null); await settle();
OUT.ps4={loads:LOADS, said:words(), gen:_libGen};
TOASTS=[]; NET=function(u){ return pathOf(u)==="/api/rescan"?{ok:false,error:"not supported on console"}:{ok:true}; };
doRescan(null); await settle(); OUT.ps5={loads:LOADS, said:words()};
"""
N30_AFTER = ["refreshHealth", "doRescan"]


def judge_n30(o, en):
    r1, r2, r3, p4, p5 = (o.get(k) or {} for k in ("r1", "r2", "r3", "ps4", "ps5"))
    done = en["set_rescanned_many"].replace("{n}", "5")
    upd = en["tm_library_updated"]
    pc_only = en["msg_pc_only_tip"]
    return [
        (r1.get("loads") == 1 and r1.get("gen") == 4 and done in (r1.get("said") or []) and upd not in (r1.get("said") or []),
         "N30: Settings' Rescan reloads the library once - a health reply asked before it answered is not one more change", r1),
        (r2.get("loads") == 1 and upd not in (r2.get("said") or []),
         "N30: ...nor is the next poll, which carries the rescan's own counter", r2),
        (r3.get("loads") == 2 and upd in (r3.get("said") or []), "N30: a rescan the PC made by itself still reloads it, and says so", r3),
        (p4.get("loads") == 0 and p4.get("said", [""])[-1:] == [pc_only] and en["tm_library_rescanned"] not in (p4.get("said") or []),
         "N30: a console's {} is no rescan - the reader is told it works on the PC's games folder", p4),
        (p5.get("loads") == 0 and p5.get("said", [""])[-1:] == [pc_only], "N30: ...and so is the PS5's refusal", p5),
    ]


N30_PERT = [
    ("doRescan", "    if(r.gen!=null) _libGen=r.gen;\n", ""),
    ("refreshHealth", "    if(h.library_gen!=null && !(_libScan.busy || _hAsk<_libScan.done)){", "    if(h.library_gen!=null){"),
    ("doRescan", "    if(!r||r.ok!==true){", "    if(!r||r.ok===false){"),
]

# N28 - Settings' own Stop button is the Power section's (stopAllHomebrew(_ro)): bound at the top of the page's script,
# outside any function, so the binding itself is run here, cut out of the page
RO_BIND = r'var _ro=$("#restOff");'


def n28_body(html):
    i = html.find(RO_BIND)
    j = html.find("\n", html.find("_ro.onclick", i)) if i >= 0 else -1
    if i < 0 or j < 0:
        return None
    lines = html[i:j]
    return r"""
reset(); fleet([FLEET[0],FLEET[1]]); state.console="ps4"; state.config={ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"};
DOM["#restOff"]=new FakeEl("button","");
NET=function(){ return {ok:true,stopped:[],failed:[]}; };
""" + lines + r"""
if(DOM["#restOff"].onclick) DOM["#restOff"].onclick(); await settle();
OUT.rest=asked("/api/rest/prepare");
"""


def check_n28(page, html):
    body = n28_body(html)
    ok(body is not None, "N28: the page still binds Settings' Stop button (var _ro=...)")
    if body is None:
        return
    o = case(page, body)
    ok(o.get("rest") == ["/api/rest/prepare?console=ps5"],
       "N28: Settings' Stop all homebrew, the PS4 picked, stops the PS5 its section is about", o)
    bad = html.replace("_ro.onclick=function(){ stopAllHomebrew(_ro); };", "_ro.onclick=function(){};", 1)
    ok(bad != html, "the perturbation for the Stop button's binding still matches its text")
    o2 = case(L.Page(bad), n28_body(bad))
    ok(o2.get("rest") != ["/api/rest/prepare?console=ps5"], "N28: the case notices when the binding stops nothing", o2)



# =================================================================================================
# --audit: headless Chrome (the page from disk, no network) - three cards in Settings, and the Updates drawer's
# heading. Not part of the checks above (it needs Chrome and takes some minutes); run it after a change to either.
# =================================================================================================
AUDIT_JS = r"""
import { spawn } from "node:child_process";
import fs from "node:fs";
const [,, PAGE, PROF, OUTF, PORT] = process.argv;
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
const JOBS = __JOBS__;
const out = [];
await send("Page.enable");
await send("Runtime.enable");
let lastUa = "";
for (const job of JOBS) {
  if (job.ua !== lastUa) { await send("Emulation.setUserAgentOverride", { userAgent: UA[job.ua] }); lastUa = job.ua; }
  await send("Emulation.setDeviceMetricsOverride", { width: job.w, height: job.h, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url });
  await sleep(900);
  const r = await send("Runtime.evaluate", { expression: job.expr, awaitPromise: true, returnByValue: true });
  const v = r.result && r.result.result && r.result.result.value;
  let parsed = null;
  try { parsed = (typeof v === "string") ? JSON.parse(v) : null; } catch (e) { parsed = null; }
  out.push({ kind: job.kind, ua: job.ua, lang: job.lang, w: job.w, h: job.h, v: parsed, err: parsed ? "" : JSON.stringify(r.result || r).slice(0, 300) });
}
fs.writeFileSync(OUTF, JSON.stringify(out));
ws.close();
const gone = new Promise((r) => proc.on("exit", r));
proc.kill();
await Promise.race([gone, sleep(5000)]);
process.exit(0);
"""

# Settings with two PS5s and a PS4, each set up and not answering (the tallest state), and what Find found drawn in
# turn: nothing; a PS5 no console holds beside PS5 2's own address and the PS4's chip; and two more.
SETTINGS_EXPR = r"""(async function(){
  API=""; state.onConsole=false; PROFILE.onConsole=false;
  window.api=function(path){ return Promise.resolve({}); }; window.apiAt=function(b,path){ return Promise.resolve({}); };
  state.health={version:APP_VERSION};
  state.config={ps5_ip:"192.168.100.180",ps4_ip:"192.168.100.191",library:{},maintenance:{auto_rescan:true}};
  state.consoles=[{id:"ps5",platform:"ps5",name:"PS5",ip:"192.168.100.180",fw:"13.60",online:false},
                  {id:"ps4",platform:"ps4",name:"PS4",ip:"192.168.100.191",online:false},
                  {id:"ps5-1",platform:"ps5",name:"PS5 2",ip:"192.168.100.102",fw:"14.42",online:false}];
  state.consoleById={}; state.consoles.forEach(function(c){ state.consoleById[c.id]=c; });
  await new Promise(function(r){ setLang("__LANG__"); var n=0; (function wait(){ if(pmsLang==="__LANG__"||n++>60) return r(); setTimeout(wait,100); })(); });
  openSettings(); setShowSec("consoles",true);
  SET.eng.ps5={state:"no-pldmgr",pldmgr_port:8084,ready:false,shop_ok:false};
  SET.eng["ps5-1"]={state:"shop-down",pldmgr_port:8084,ready:false,shop_ok:false};
  SET.eng.ps4={state:"shop-down",platform:"ps4",shop_ok:false};
  setPaintConsoles();
  await new Promise(function(r){ setTimeout(r,300); });
  var m=document.getElementById("setMain"), sec=document.getElementById("sec-consoles");
  function spareNow(){ return Math.floor(m.getBoundingClientRect().bottom-parseFloat(getComputedStyle(m).paddingBottom||"0")-sec.getBoundingClientRect().bottom); }
  var P5={ports:[8084,2121],confirmed:false,loader:false,platform:"ps5",shop:false,version:"",pldmgr:"0.6.6",fw:"14.42",fw_from:"sony",
          supported:true,name:"",host_id:"",state:"pldmgr",ftp:"",sony:true};
  function p5(ip,fw){ var x=JSON.parse(JSON.stringify(P5)); x.ip=ip; if(fw) x.fw=fw; return x; }
  var P4={ip:"192.168.100.191",ports:[2121],confirmed:false,loader:true,platform:"ps4",shop:false,version:"",pldmgr:"",fw:"",fw_from:"",
          supported:null,name:"",host_id:"",state:"ftp",ftp:"goldhen",sony:false};
  var SHOP={ip:"192.168.100.111",ports:[8710,8084],confirmed:true,loader:false,platform:"ps5",shop:true,version:"4.0.3",pldmgr:"0.6.6",
            fw:"13.60",fw_from:"shop",supported:true,name:"",host_id:"",state:"shop",ftp:"",sony:false};
  var res=[], FOUNDS=[null, [p5("192.168.100.110"), p5("192.168.100.102"), P4], [SHOP, p5("192.168.100.110","13.60")]], fi, j;
  for(fi=0;fi<FOUNDS.length;fi++){
    SET.found=FOUNDS[fi]?JSON.parse(JSON.stringify(FOUNDS[fi])):null; setPaintFound();
    if(!FOUNDS[fi]) document.getElementById("discoverResults").textContent="";
    await new Promise(function(r){ setTimeout(r,250); });
    var cut=0, btns=document.querySelectorAll("#sec-consoles button");
    for(j=0;j<btns.length;j++){
      var br=btns[j].getBoundingClientRect(); if(!br.width) continue;
      var box=(btns[j].closest(".conblock")||btns[j].closest(".setsec")).getBoundingClientRect();
      if(br.right>box.right+1||br.left<box.left-1||btns[j].scrollWidth>btns[j].clientWidth+1) cut++;
    }
    res.push({ch:m.clientHeight,sh:m.scrollHeight,spare:spareNow(),cards:document.querySelectorAll("#conBlocks .conblock").length,
              cut:cut,lines:document.querySelectorAll("#discoverResults .fline, #conBlocks .fline").length,
              names:Array.prototype.map.call(document.querySelectorAll("#conBlocks .cname"),function(e){ return e.textContent; }).join("|")});
  }
  return JSON.stringify({vw:innerWidth,narrow:document.getElementById("settings").classList.contains("narrow"),lang:pmsLang,res:res});
})()"""

# The Updates drawer with two rows (each offering "Also on" the other PS5), two downloads watched and a sweep running - its
# widest heading - for PS5 2 of two PS5s, and for the PS5 of a PS5 and a PS4.
DRAWER_EXPR = r"""(async function(){
  API=""; state.onConsole=false; PROFILE.onConsole=false;
  window.api=function(path){ return Promise.resolve({}); }; window.apiAt=function(b,path){ return Promise.resolve({}); };
  var TWO=__TWO__;
  state.consoles=TWO?[{id:"ps5",platform:"ps5",name:"PS5",ip:"10.0.0.80",fw:"13.60",online:true},
                      {id:"ps4",platform:"ps4",name:"PS4",ip:"10.0.0.91",online:false},
                      {id:"ps5-1",platform:"ps5",name:"PS5 2",ip:"10.0.0.102",fw:"14.42",online:true}]
                    :[{id:"ps5",platform:"ps5",name:"PS5",ip:"10.0.0.80",fw:"13.60",online:true},
                      {id:"ps4",platform:"ps4",name:"PS4",ip:"10.0.0.91",online:false}];
  state.consoleById={}; state.consoles.forEach(function(c){ state.consoleById[c.id]=c; }); state.console=TWO?"ps5-1":"ps5";
  await new Promise(function(r){ setLang("__LANG__"); var n=0; (function wait(){ if(pmsLang==="__LANG__"||n++>60) return r(); setTimeout(wait,100); })(); });
  PHB.console=state.console; PHB.platform="PS5"; PHB.upsFor=PHB.console; PHB.onConsole=false; PHB.pcCantReach=false; PHB.pcApi=2;
  PHB.items=[{id:"leonidaloader",platform:"PS5",kind:"payload",title:"Leonida Menu",_k:"leonidaloader|"},
             {id:"kraken-mount",platform:"PS5",kind:"payload",title:"Kraken Mount",_k:"kraken|"}];
  var also=TWO?[{id:"ps5",name:"PS5",fw:"13.60"}]:undefined;
  PHB.ups=[{id:"leonidaloader",platform:"PS5",title:"Leonida Menu",have:"v0.6",tag:"v0.7.1",newer:true,asset:"a.elf",also:also},
           {id:"kraken-mount",platform:"PS5",title:"Kraken Mount",have:"v0.6.3",tag:"v0.6.4",newer:true,asset:"k.elf",also:also}];
  PHB.dls={j1:"",j2:""}; PHB.checking=true;
  try{ _showPHB(true); }catch(e){}
  phbUpsPaint();
  var box=document.getElementById("phbUps"); box.classList.add("show"); box.style.visibility="visible"; box.style.opacity="1";
  box.style.left="20px"; box.style.top="60px";
  await new Promise(function(r){ setTimeout(r,200); });
  var uh=box.querySelector(".uh"), br=box.getBoundingClientRect(), worst=0, cut=0, i, j;
  var bs=uh?uh.querySelectorAll("button,span"):[];
  for(i=0;i<bs.length;i++){ var q=bs[i].getBoundingClientRect(); worst=Math.max(worst, Math.round(q.right-(br.right-1)), Math.round((br.left+1)-q.left)); }
  var urs=box.querySelectorAll(".ur");
  for(i=0;i<urs.length;i++){ var bb=urs[i].querySelectorAll("button"); for(j=0;j<bb.length;j++){ var r=bb[j].getBoundingClientRect();
    if(r.right>br.right+1||r.left<br.left-1||bb[j].scrollWidth>bb[j].clientWidth+1) cut++; } }
  return JSON.stringify({lang:pmsLang, over:worst, uhSW:uh?uh.scrollWidth:0, uhCW:uh?uh.clientWidth:0, cut:cut,
                         head:uh?uh.textContent.slice(0,160):"", rows:urs.length});
})()"""

AUDIT_LANGS = ["en", "de", "fr", "ru", "el", "pt", "hu", "uk", "vi", "it", "es", "nl", "pl", "ro", "cs", "sv", "tr", "id", "ar",
               "ja", "ko", "zh", "zh-Hant", "th", "hi"]


def audit():
    import shutil
    import socket
    import subprocess
    import tempfile
    import time
    chrome = None
    for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if os.path.isfile(c):
            chrome = c
            break
    if not chrome:
        print("test_two_consoles_page --audit: no Chrome or Edge on this PC - nothing measured")
        return 2
    jobs = []
    # (--only settings|drawer, --langs en,pl: a part of it - what a perturbation of the page is run against)
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    langs = sys.argv[sys.argv.index("--langs") + 1].split(",") if "--langs" in sys.argv else AUDIT_LANGS
    # Settings, three cards: every language at 1280x720 on a PS5's browser and a PC's, the four screen sizes in five of them
    for ua in (("ps5", "pc") if only in ("", "settings") else ()):
        for lang in langs:
            sizes = [(1280, 720), (1366, 768), (1440, 900), (1920, 1080)] if lang in ("en", "el", "de", "ru", "th") else [(1280, 720)]
            for w, h in sizes:
                jobs.append({"kind": "settings", "ua": ua, "lang": lang, "w": w, "h": h, "expr": SETTINGS_EXPR.replace("__LANG__", lang)})
    # the drawer's heading: every language, two PS5s and one, a PC's and a PS5's browser, at 1280x720
    for ua in (("pc", "ps5") if only in ("", "drawer") else ()):
        for two in ("true", "false"):
            for lang in langs:
                jobs.append({"kind": "drawer-" + ("two" if two == "true" else "one"), "ua": ua, "lang": lang, "w": 1280, "h": 720,
                             "expr": DRAWER_EXPR.replace("__LANG__", lang).replace("__TWO__", two)})
    tmp = tempfile.mkdtemp(prefix="pms-two-consoles-audit-")
    js = os.path.join(tmp, "audit.mjs")
    outf = os.path.join(tmp, "out.json")
    io.open(js, "w", encoding="utf-8").write(AUDIT_JS.replace("__CHROME__", json.dumps(chrome)).replace("__JOBS__", json.dumps(jobs)))
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    t0 = time.time()
    r = subprocess.run(["node", js, PAGE, os.path.join(tmp, "prof"), outf, str(port)], capture_output=True, encoding="utf-8",
                       errors="replace", timeout=3600)
    if r.returncode != 0 or not os.path.isfile(outf):
        print("test_two_consoles_page --audit: the audit did not run - %s" % (r.stderr or r.stdout)[:800])
        shutil.rmtree(tmp, ignore_errors=True)
        return 1
    rows = json.load(io.open(outf, encoding="utf-8"))
    shutil.rmtree(tmp, ignore_errors=True)
    bad, tight, worst = [], [], {}
    for x in rows:
        v, tag = x["v"], "%s %s %s %dx%d" % (x["kind"], x["ua"], x["lang"], x["w"], x["h"])
        if not v:
            bad.append("%s: no answer %s" % (tag, x["err"]))
            continue
        if x["kind"] == "settings":
            if v.get("narrow") or v.get("lang") != x["lang"] or len(v.get("res") or []) != 3:
                bad.append("%s: not the state asked for %r" % (tag, v))
                continue
            for i, f in enumerate(v["res"]):
                if f["cards"] != 3:
                    bad.append("%s find %d: %d cards, not three" % (tag, i, f["cards"]))
                tight.append((f["spare"], tag, i))
                if f["sh"] > f["ch"] + 1 or f["spare"] < 0:
                    bad.append("%s find %d: Settings scrolls by %dpx" % (tag, i, max(f["sh"] - f["ch"], -f["spare"])))
                if f["cut"]:
                    bad.append("%s find %d: %d buttons run out of their card" % (tag, i, f["cut"]))
        else:
            if v.get("lang") != x["lang"] or v.get("rows") != 2:
                bad.append("%s: not the state asked for %r" % (tag, v))
                continue
            worst[x["kind"]] = max(worst.get(x["kind"], -999), v["over"])
            if v["over"] > 0 or v["uhSW"] > v["uhCW"] + 1 or v["cut"]:
                bad.append("%s: the drawer's heading runs out of it by %dpx (%d buttons cut): %s" % (tag, v["over"], v["cut"], v["head"]))
    tight.sort()
    t1 = tight[0] if tight else (0, "-", 0)
    print("test_two_consoles_page --audit: %d screens in %.0f s; Settings' tightest (%s, find %d) has %dpx to spare; the drawer's "
          "heading at most %s px past its edge" % (len(rows), time.time() - t0, t1[1], t1[2], t1[0],
                                                     ", ".join("%s %d" % (k, worst[k]) for k in sorted(worst))))
    for b in bad[:40]:
        print("  FAIL: " + b)
    print("test_two_consoles_page --audit: %s" % ("FAIL" if bad else "OK - three cards never scroll, and the drawer's heading fits"))
    return 1 if bad else 0

def main():
    if "--audit" in sys.argv:
        return audit()
    html = io.open(PAGE, encoding="utf-8").read()
    page = L.Page(html)
    en = page.en()
    print("test_two_consoles_page")
    for k in ("cur_also_on", "cur_upd_going", "cur_get_going", "cur_stop_dl", "cur_already", "cur_held", "cur_use_for",
              "cur_add_as", "cur_delete_ask", "cur_clean_ask", "cur_rest_ask_ps5", "cur_second_copy_ask", "cur_sent",
              "cur_queued_on", "cur_conn_checking", "cur_pc_quiet"):
        ok(k in en, "the English dictionary has %s" % k)
    check("N1", page, html, N1, judge_n1, N1_PERT)
    check("N2", page, html, N2, judge_n2, N2_PERT)
    check("N3", page, html, N3, judge_n3, N3_PERT)
    check("N4", page, html, N4, judge_n4, N4_PERT)
    check("N5", page, html, N5, lambda o: judge_n5(o, en), N5_PERT)
    check("N6", page, html, N6, lambda o: judge_n6(o, en), N6_PERT)
    check("N7", page, html, N7, lambda o: judge_n7(o, en), N7_PERT)
    check("N8", page, html, N8, lambda o: judge_n8(o, en), N8_PERT)
    check("N9", page, html, N9, judge_n9, N9_PERT)
    check("N10", page, html, N10, lambda o: judge_n10(o, en), N10_PERT)
    check("N11", page, html, N11, judge_n11, N11_PERT)
    check("N12", page, html, N12, lambda o: judge_n12(o, en), N12_PERT)
    check("N13", page, html, N13, judge_n13, N13_PERT)
    check("N14", page, html, N14, judge_n14, N14_PERT)
    check("N15", page, html, N15, lambda o: judge_n15(o, en), N15_PERT)
    check("N16", page, html, N16, lambda o: judge_n16(o, en), N16_PERT)
    check("N17", page, html, N17, judge_n17, N17_PERT)
    check("N18", page, html, N18, judge_n18, N18_PERT, after=N18_AFTER)
    check("N18b", page, html, N18B, lambda o: judge_n18b(o, en), N18B_PERT, after=N18B_AFTER)
    check("N19", page, html, N19, lambda o: judge_n19(o, en), N19_PERT)
    check("N20", page, html, N20, lambda o: judge_n20(o, en), N20_PERT)
    check("N21", page, html, N21, lambda o: judge_n21(o, en), N21_PERT)
    check("N22", page, html, N22, lambda o: judge_n22(o, en), N22_PERT)
    check("N23", page, html, N23, lambda o: judge_n23(o, en), N23_PERT)
    check("N24", page, html, N24, judge_n24, N24_PERT, after=N24_AFTER)
    check("N25", page, html, N25, lambda o: judge_n25(o, en), N25_PERT)
    check("N26", page, html, N26, judge_n26, N26_PERT)
    check("N27", page, html, N27, judge_n27, N27_PERT)
    check_n28(page, html)
    check("N29", page, html, N29, lambda o: judge_n29(o, en), N29_PERT)
    check("N30", page, html, N30, lambda o: judge_n30(o, en), N30_PERT, after=N30_AFTER)
    print("test_two_consoles_page: %s (%d checks)" % ("FAIL" if L._fails else "OK", L._n[0]))
    return 1 if L._fails else 0


if __name__ == "__main__":
    sys.exit(main())
