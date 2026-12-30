#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: one row per item in the install queue (4.0.4, CONTRACT Q1-Q3, the page's half) - run, and then looked at.

WHY. A homebrew that is a backup was two rows of the queue - its download (lane "fetch") and the copy that download handed
over (lane "mount"), which one of the download's steps names as its `child` - and a second press that joined the same copy
made three, each with a bar of its own and a line listing every step ever taken. The drawer grew twice as fast as the work
did, the pill counted "3 installing" for one homebrew, and the Mutant Hub's Transfers widget listed the same item twice.

WHAT THIS HOLDS, each part run on the real page (web/index.html) and then on copies with one edit, which must turn it red:

  1. THE RULES, IN NODE (test_phb_lanes' harness and fake DOM):
       the units     a copy a download's step names is one unit with every download that names it - two presses that joined
                     one copy, one download for two consoles - and a task nobody names is a unit of its own; the unit's row
                     is keyed by its oldest download, placed at its newest member, named after its newest download; another
                     PC's rows (Q4: "peer:<pc>:<id>", their children rewritten the same way) group the same way
       the drawer    one row per unit, newest first, no row for a child; the pill's count and label and qSummary count units
       the bar       one segment per step that takes time (the download, the unpacking, each copy and install), the instant
                     ones folded into the one before; done ones full, the one at work filling with its own figure (a copy's
                     own, the download's own), those to come empty; a download or unpacking that was not needed has none;
                     planned steps from fetch.then and an archive (the catalogue, or the file the PC is opening); the percent
                     the unit's whole progress (each segment an equal share, 99 at most while it works)
       the word      the step it is at, for every kind of step and every state - and how it ended: Done, Installed, Partly
                     done, Nothing changed, Failed: <why>, Canceled; the whole list of steps as its tip
       the fade      a new step's word fades the old one out and the new one in: the row, its label, its X and its bar's
                     segments are the same objects before and after, the old words stay until the fade turns, and two
                     changes in one fade end on the newest
       the middle    where it goes (a backup's console and drive; the consoles of a download for several), where it went,
                     a failure's own sentence wherever a row of it failed, "on <PC>" for another PC's row, and nothing beside
                     a waiting row's whole sentence; what is left to do - the waiting row's first
       X and Retry   the X stops every row of the unit still at work and then takes them all off the list (a unit that is
                     over: each off at once); Retry acts on the rows that take one, and only those
       the Hub       its Transfers widget draws the same units: one row per item, its name and figure the unit's
     ...AND THE CASES AROUND THE RULES (4.0.4):
       a later step  a copy is over once a later step of its console is written down (a restart, a pack's unpacking, which
                     the PC writes live): "Restarting it", never "Copying to the PS5" for the whole restart; a data pack's
                     unpacking is the console's, after its copy, planned from the start
       never back    a console's own archive download plans its unpacking from the first byte; a page with no catalogue
                     reads one for the queue (once; again a minute after a read that failed)
       no progress   a copy that was not made (its console off) is a grey segment and no share of the figure; a download
                     that failed stops where it stopped; a row that was stopped too, never at 100%
       extra files   an item's extras and a build for another firmware come down under "Getting the extra files"
       per console   the Hub of one console lists what is its own - the face and the figure among the unit's rows about it -
                     and its figure is the drawer's for every bar of several segments
       Start queue   counts every held row its press starts - this PC's and another PC's, which the PC hands Start to
                     (house_start) - and none that waits by itself
       Clear finished  a download cleared off the list beside the copy it handed over stays drawn with it (qKeep): the item
                     keeps its row, its X, its kind and its figure; nothing is asked of it; and pollQueue is wired to it
     ...AND THE WI-FI WORDS IN IT (4.0.4):
       a dropped link  a row whose link dropped and waits to pick it up again (`run_said`, while it is the row's message) says
                     "Reconnecting", runs no light over its segment, and has the PC's whole sentence - in the reader's
                     language - as its tip; a later word of the PC ends it
       lost touch    a pull that lost touch with its console ends "Failed: Lost touch", never "Stopped moving"
       a cancel      the console did not hear: its warning (the backup may still arrive) is the middle's
       another PC    a road-closed sentence of another PC's row names that PC, not "this PC" and "here"
       the house     an X, a Retry or a Start queue that another PC of the house did not answer is said in the reader's
                     words, by that PC's name (errText, the Start queue button)
  2. THE LOOK, MEASURED (headless Chrome or Edge; a copy of web/ in a temporary folder, the page with its network stubbed): the
     drawer with a queue of every kind of row, at a PC's 1366x768 and 1280x720, a phone's 390x844 and 375x812 (the phone
     shell), and a PS5's and a PS4's 1920x1080 and 1280x720, in every language the page has: nothing in the drawer scrolls
     sideways or stands outside it, every cell is inside its row, the columns stand side by side with room between them (the
     middle under the name on a phone), the middle column lines up from row to row (another PC's waiting row's too), no two
     cells of what a row is stand over each other, the bar is short (96-115 px on a PC), the percent is never cut, each row has
     its segments, and a new step whose word takes two lines keeps its row's height. Each perturbation runs only the scenes it
     is about. Nothing is written into the repository's web/, and every temporary folder is removed.

    python tools/test_queue_units.py              everything (the look is skipped, and says so, with no Chrome or Edge)
    python tools/test_queue_units.py --no-audit   part 1
    python tools/test_queue_units.py -v           each perturbation's red checks
    python tools/test_queue_units.py --shots DIR  a screenshot of every scene of the look, in English, into DIR
"""
# Run every time - each must turn its part red (and its anchor must still match, or the run fails):
# PERTURBED: qUnits without its union; its lead the oldest download; its key the newest member -> "units: ..."
# PERTURBED: qUnitView keeps a download that was not needed as a segment; qSegFrac ignores a copy's own figure; qUnitSteps plans
#   no unpacking, no copy, merges no presses -> "the bar: ..."
# PERTURBED: qDoingSaid always "Working"; qTaskDoing without its install word; qEndWord without Installed; qFailWhy without the
#   reason's words -> "the word: ..."
# PERTURBED: qLabelSet writes at once; its fade writes the first words, not the newest -> "the fade: ..."
# PERTURBED: qUnitDest without the one copy's drive; qUnitMid without a failure's sentence; qUnitPc never; qUnitNext without the
#   waiting row first; qUnitTip empty -> "the middle: ..."
# PERTURBED: renderQueue's X a task's own again; cancelUnit stops nothing; retryUnit retries every row -> "X and Retry: ..."
# PERTURBED: qSummary per task; renderQueue's count by the unit's lead -> "units: ..."; hubWork per task -> "the Hub: ..."
# PERTURBED: (look) the phone's middle beside the name again; a long name no longer cut with an ellipsis; a long bar; the RTL
#   margins; the X 6 px from the bar whenever Retry is hidden -> the scenes each is about
# (4.0.4, the cases around the rules)
# PERTURBED: qUnitSteps plans a copy that is over again (no `past`), plans no console unpacking for a pack, sorts a console's
#   unpacking before its copy; qArchive opens a pack on the PC -> "a later step: ..."
# PERTURBED: qUnitSteps plans no unpacking on a console's own download, or keeps it "doing" beside a later step; qItemOf without
#   the queue's catalogue; qCatWanted never, or every poll -> "never back: ..."
# PERTURBED: qUnitView counts a copy that was not made; qSegFrac fills no failed download, or a stopped row whole -> "what is no
#   progress: ..."; qUnitSteps without its extras step, or with no planned one -> "the extra files: ..."
# PERTURBED: hubWork told by the unit's face whatever console; hubUnitFace the face again; hubUnitPct the whole unit's; the
#   unit's figure only for a unit of several rows -> "the Hub, per console: ..."
# PERTURBED: renderQueue leaves another PC's held row out of Start queue -> "Start queue: ..."
# PERTURBED: qKeep keeps nothing, or a download still at work; cancelUnit asks a ghost; qWantsRetry offers one -> "Clear
#   finished: ..."; each line of pollQueue's wiring taken out -> "the wiring: ..."
# PERTURBED: (look) a waiting row's middle over both its lines; no third column kept for another PC's waiting row; the step's
#   word with no second line kept -> pc 1366x768 / pc 1280x720
# (4.0.4, the Wi-Fi words)
# PERTURBED: qTaskDoing without its Reconnecting; renderQueue's light over a segment whose link is down; its tip without the
#   PC's sentence; qRunSaid without its own-message rule; qUnitMid without a canceled row's warning; hubWhy without lost touch;
#   phbErrSaid without another PC's name -> "the Wi-Fi words: ..."
# PERTURBED: errText without the house's codes; the Start queue button with the PC's English -> "the house's words: ..."
import io
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ.setdefault("PMS_TEST_MODE", "1")
import test_phb_lanes as L  # noqa: E402  (the page as node runs it: Page, harness, run_js, perturb, check, ok)
import test_hub as H  # noqa: E402  (the headless browser: AUDIT_JS, Static, stage_web, chrome_path, free_port, rm_tree)

ok = L.ok
PAGE = os.path.join(ROOT, "web", "index.html")
VERBOSE = "-v" in sys.argv
SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else ""

# =================================================================================================
# 1. THE RULES, IN NODE
# =================================================================================================
PRE = r"""
state.consoles=[{id:"ps5",name:"PS5",platform:"ps5",fw:"13.60"},{id:"ps5-1",name:"PS5 2",platform:"ps5",fw:"14.42"},
                {id:"ps4",name:"PS4",platform:"ps4"}];
state.consoleById={}; state.consoles.forEach(function(c){ state.consoleById[c.id]=c; });
function dock(){ DOM["#dock"]=new FakeEl("div","dock open"); DOM["#dock"].parts.lbl=new FakeEl("span","lbl");
  DOM["#qring"]=new FakeEl("div","qring"); DOM["#qn"]=new FakeEl("span",""); DOM["#dockbody"]=new FakeEl("div","");
  DOM["#startQueue"]=new FakeEl("button",""); }
function row(id){ return DOM["#dockbody"].querySelector('[data-qid="'+id+'"]'); }
function part(id,sel){ var r=row(id); return r?r.querySelector(sel):null; }
function txt(id,sel){ var e=part(id,sel); return e?(e._html||e._text):null; }
function clone(x){ return JSON.parse(JSON.stringify(x)); }
function posts(){ return FETCHES.filter(function(f){ return f.method==="POST"; }).map(function(f){ return "POST "+pathOf(f.url); }); }
function live(w){ return '<span class="qlb">'+w+'</span><span class="qdots" aria-hidden="true"><i>.</i><i>.</i><i>.</i></span>'; }
/* AS CASITA'S QUEUE HAD THEM (2026-12-29): a download that handed its copy over, two presses that joined one copy, a payload,
   one download for two consoles, a download whose copy was cleared already, a game, and another PC's rows */
var T=[
 {id:"job-3",name:"PSFlyCast",kind:"fetch",lane:"fetch",console:"",state:"playable",pct:100,msg:"Downloaded and delivered.",
  fetch:{id:"PPSA99247",platform:"PS5",then:[{what:"deliver",body:{console:"ps5"}}],then_done:true,then_at:1},
  phb:{item:"PPSA99247",platform:"PS5",targets:["ps5"],outcome:"delivered",
       steps:[{k:"download",state:"done"},{k:"unpack",state:"done"},{k:"deliver",console:"ps5",state:"queued",child:"job-4"},
              {k:"note",console:"ps5",state:"todo"}]}},
 {id:"job-4",name:"PSFlyCast",kind:"backup",lane:"mount",console:"ps5",drive:"ext0",state:"queued",pct:0,msg:"Queued"},
 {id:"job-5",name:"PS5SX3",kind:"fetch",lane:"fetch",console:"",state:"playable",pct:100,
  fetch:{id:"ps5sx3",platform:"PS5",then:[{what:"deliver",body:{console:"ps5-1"}}],then_done:true},
  phb:{item:"ps5sx3",platform:"PS5",targets:["ps5-1"],outcome:"delivered",
       steps:[{k:"download",state:"done"},{k:"deliver",console:"ps5-1",state:"queued",child:"job-6"},{k:"note",console:"ps5-1",state:"todo"}]}},
 {id:"job-6",name:"PS5SX3",kind:"backup",lane:"mount",console:"ps5-1",drive:"ext1",state:"transferring",pct:40,msg:"Uploading 40%"},
 {id:"job-7",name:"PS5SX3",kind:"fetch",lane:"fetch",console:"",state:"playable",pct:100,
  fetch:{id:"ps5sx3",platform:"PS5",then:[{what:"deliver",body:{console:"ps5-1"}}],then_done:true},
  phb:{item:"ps5sx3",platform:"PS5",targets:["ps5-1"],outcome:"delivered",
       steps:[{k:"download",state:"skipped",msg:"Already on this PC"},{k:"deliver",console:"ps5-1",state:"queued",child:"job-6",why:"joined"},
              {k:"note",console:"ps5-1",state:"todo"}]}},
 {id:"job-8",name:"WebKit autoloader installer",kind:"fetch",lane:"fetch",console:"",state:"playable",pct:100,
  phb:{item:"webkit-autoloader-installer",platform:"PS5",targets:["ps5"],outcome:"delivered",
       steps:[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"done"},{k:"note",console:"ps5",state:"done"},
              {k:"run",console:"ps5",state:"done"}]}},
 {id:"job-9",name:"RetroArch",kind:"fetch",lane:"fetch",console:"",state:"promoting",pct:99,
  fetch:{id:"PPSA99169",platform:"PS5",then:[{what:"deliver",body:{console:"ps5"}},{what:"deliver",body:{console:"ps5-1"}}],then_at:2},
  phb:{item:"PPSA99169",platform:"PS5",targets:["ps5","ps5-1"],outcome:"",
       steps:[{k:"download",state:"done"},{k:"unpack",state:"done"},{k:"deliver",console:"ps5",state:"queued",child:"job-10"}]}},
 {id:"job-10",name:"RetroArch",kind:"backup",lane:"mount",console:"ps5",drive:"ext0",state:"transferring",pct:60},
 {id:"job-12",name:"Porpoise",kind:"fetch",lane:"fetch",console:"",state:"playable",pct:100,
  phb:{item:"PPSA99764",platform:"PS5",targets:["ps5"],outcome:"delivered",
       steps:[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"done",child:"job-99"}]}},
 {id:"job-13",name:"Astro Bot",kind:"base",lane:"install",console:"ps5",state:"transferring",pct:45},
 {id:"peer:casita:job-2",name:"PC5",kind:"fetch",lane:"fetch",console:"",state:"playable",pct:100,remote:true,
  pc:{id:"casita",name:"Casita"},
  phb:{item:"pc5",platform:"PS5",targets:["ps5"],outcome:"delivered",
       steps:[{k:"download",state:"skipped"},{k:"deliver",console:"ps5",state:"queued",child:"peer:casita:job-3"},
              {k:"note",console:"ps5",state:"todo"}]}},
 {id:"peer:casita:job-3",name:"PC5",kind:"backup",lane:"mount",console:"ps5",drive:"ext0",state:"transferring",pct:77,
  remote:true,pc:{id:"casita",name:"Casita"}}];
"""

UNITS = PRE + r"""
var U=qUnits(clone(T));
OUT.units=U.map(function(u){ return [u.id, u.members.map(function(m){ return m.id; }), u.lead.id, qUnitName(u), u.at]; });
dock(); state.serverTasks=clone(T); renderQueue();
OUT.rows=DOM["#dockbody"].children.map(function(r){ return r.getAttribute("data-qid"); });
OUT.kids=["job-4","job-6","job-7","job-10","peer:casita:job-3"].map(function(id){ return !!row(id); });
OUT.qn=String(DOM["#qn"]._text); OUT.sum=qSummary(state.serverTasks);
OUT.pill=DOM["#dock"].parts.lbl._text;
/* one item alone at work: the pill names it */
dock(); state.serverTasks=clone(T).slice(0,2); state.serverTasks[1].state="transferring"; state.serverTasks[1].pct=30; renderQueue();
OUT.one=[DOM["#dock"].parts.lbl._text, String(DOM["#qn"]._text)];
"""


def judge_units(o, en):
    u = o.get("units") or []
    want = [["job-3", ["job-3", "job-4"], "job-3", "PSFlyCast", 1],
            ["job-5", ["job-5", "job-6", "job-7"], "job-7", "PS5SX3", 4],
            ["job-8", ["job-8"], "job-8", "WebKit autoloader installer", 5],
            ["job-9", ["job-9", "job-10"], "job-9", "RetroArch", 7],
            ["job-12", ["job-12"], "job-12", "Porpoise", 8],
            ["job-13", ["job-13"], "job-13", "Astro Bot", 9],
            ["peer:casita:job-2", ["peer:casita:job-2", "peer:casita:job-3"], "peer:casita:job-2", "PC5", 11]]
    s = o.get("sum") or {}
    return [
        (u[:1] == want[:1], "a download and the copy it handed over are one unit, keyed by the download", u[:1]),
        (u[1:2] == want[1:2], "two presses that joined one copy are one unit - named after the newest download, placed at the newest",
         u[1:2]),
        (u[2:3] == want[2:3] and u[4:6] == want[4:6],
         "a payload, a download whose copy is gone from the list and a game are units of their own", (u[2:3], u[4:6])),
        (u[3:4] == want[3:4], "one download for two consoles folds its copies", u[3:4]),
        (u[6:] == want[6:], "another PC's rows group the same way (their ids and the child they name rewritten alike)", u[6:]),
        (o.get("rows") == ["peer:casita:job-2", "job-13", "job-12", "job-9", "job-8", "job-5", "job-3"],
         "the drawer draws one row per unit, newest first", o.get("rows")),
        (o.get("kids") == [False] * 5, "...and never a row for a child", o.get("kids")),
        (o.get("qn") == "5" and s.get("live") == 5 and o.get("pill") == "5 " + en["q_installing"],
         "the pill counts items - five at work, not the six rows at work", (o.get("qn"), s, o.get("pill"))),
        (o.get("one") == ["PSFlyCast", "1"], "...and one item at work is named, whatever rows it has", o.get("one")),
    ]


P_UNITS = [
    ("qUnits", "      if(a!==b){ if(a<b) up[b]=a; else up[a]=b; }\n", "      if(false){}\n"),
    ("qUnits", "if(qIsFetch(tk)){ u.fetches.push(tk); if(!named[i]) u.lead=tk; }",
     "if(qIsFetch(tk)){ u.fetches.push(tk); if(!named[i] && !u.lead) u.lead=tk; }"),
    ("qUnits", "    var r=x.root||{tk:x.members[0], i:x.at};\n", "    var r={tk:x.members[x.members.length-1], i:x.at};\n"),
    ("qSummary", "  var vs=qUnits(tasks).map(", "  var vs=(tasks||[]).map(function(x){ return {id:x.id,members:[x],at:0,lead:x,"
     "fetches:qIsFetch(x)?[x]:[],kids:[]}; }).map("),
    ("renderQueue", "    var x=v.face;\n", "    var x=v.lead;\n"),
]

BAR = PRE + r"""
dock(); state.serverTasks=clone(T); renderQueue();
function segs(id){ return part(id,".bar").children.map(function(s){ return [s.className,s.querySelector("i").style.width]; }); }
OUT.fly=[segs("job-3"),txt("job-3",".pctx")];
OUT.sx3=[segs("job-5"),txt("job-5",".pctx")];
OUT.retro=[segs("job-9"),txt("job-9",".pctx")];
OUT.pc5=[segs("peer:casita:job-2"),txt("peer:casita:job-2",".pctx")];
OUT.game=[segs("job-13"),txt("job-13",".pctx")];
OUT.done=[segs("job-8"),txt("job-8",".pctx")];
/* THE SAME ITEM OVER TIME, a homebrew that is a folder app: downloading, unpacking, copied - each step planned before it is
   written down (fetch.then, and the catalogue that says it is an archive) */
PHB.items=[{id:"PPSA99247",platform:"PS5",shape:"folder"},{id:"kstuff",platform:"PS5",shape:"elf"}];
function V(list){ state.serverTasks=clone(list); var u=qUnits(state.serverTasks)[0], v=qUnitView(u), l=qUnitLabel(v);
  return {segs:v.segs.map(function(s){ return [s.k,s.state,Math.round(s.f*100),!!s.indet]; }), pct:v.pct, unknown:v.unknown,
          label:l.text, live:l.live, mid:qUnitMid(u,v).text, face:v.face.id}; }
var F={id:"job-30",name:"PSFlyCast",kind:"fetch",lane:"fetch",console:"",state:"transferring",pct:30,msg:"Downloading 3 MB / 10 MB",
  fetch:{id:"PPSA99247",platform:"PS5",then:[{what:"deliver",body:{console:"ps5"}}]},
  phb:{item:"PPSA99247",platform:"PS5",targets:["ps5"],steps:[],outcome:""}};
OUT.t1=V([F]);
var F2=clone(F); F2.state="promoting"; F2.pct=99; F2.msg="Opening PSFlyCast.zip"; OUT.t2=V([F2]);
PHB.items=[]; OUT.t2msg=V([F2]); var F2b=clone(F2); F2b.msg="Downloading"; OUT.t2none=V([F2b]);
PHB.items=[{id:"PPSA99247",platform:"PS5",shape:"folder"},{id:"kstuff",platform:"PS5",shape:"elf"}];
var F3=clone(F2); F3.phb.steps=[{k:"download",state:"done"},{k:"unpack",state:"done"}]; F3.fetch.then_at=1; OUT.t3=V([F3]);
var F4=clone(F3); F4.state="playable"; F4.pct=100; F4.fetch.then_done=true; F4.phb.outcome="delivered";
F4.phb.steps.push({k:"deliver",console:"ps5",state:"queued",child:"job-31"}); F4.phb.steps.push({k:"note",console:"ps5",state:"todo"});
var K={id:"job-31",name:"PSFlyCast",kind:"backup",lane:"mount",console:"ps5",drive:"ext0",state:"transferring",pct:50};
OUT.t4=V([F4,K]);
var K2=clone(K); K2.state="promoting"; K2.pct=99; OUT.t5=V([F4,K2]);
var K3=clone(K); K3.state="playable"; K3.pct=100; OUT.t6=V([F4,K3]);
/* a payload: no archive, so no unpacking */
var P={id:"job-40",name:"Kstuff",kind:"fetch",lane:"fetch",console:"",state:"transferring",pct:50,
  fetch:{id:"kstuff",platform:"PS5",then:[{what:"deliver",body:{console:"ps5"}}]},phb:{item:"kstuff",platform:"PS5",targets:["ps5"],steps:[]}};
OUT.p1=V([P]);
/* two presses whose OLDER one skipped the download the newer one made: the step as far as either got */
var A={id:"job-50",name:"X",kind:"fetch",lane:"fetch",state:"playable",phb:{platform:"PS5",outcome:"delivered",targets:["ps5"],
  steps:[{k:"download",state:"skipped"},{k:"deliver",console:"ps5",state:"queued",child:"job-52"}]}};
var B={id:"job-51",name:"X",kind:"fetch",lane:"fetch",state:"playable",phb:{platform:"PS5",outcome:"delivered",targets:["ps5"],
  steps:[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"queued",child:"job-52"}]}};
var C={id:"job-52",name:"X",kind:"backup",lane:"mount",console:"ps5",state:"transferring",pct:20};
OUT.merge=V([A,B,C]);
"""


def judge_bar(o, en):
    def seg(cls, w):
        return [cls, w]
    t = dict((k, o.get(k) or {}) for k in ("t1", "t2", "t2msg", "t2none", "t3", "t4", "t5", "t6", "p1", "merge"))
    return [
        (o.get("fly") == [[seg("qsg", "100%"), seg("qsg", "100%"), seg("qsg", "0%")], "67%"],
         "a download that unpacked and handed its copy over: three segments, two full, the copy's empty while it waits - 67%",
         o.get("fly")),
        (o.get("sx3") == [[seg("qsg", "100%"), seg("qsg now", "40%")], "70%"],
         "two presses on one copy: their download and the copy filling with its own figure - 70%", o.get("sx3")),
        (o.get("retro") == [[seg("qsg", "100%"), seg("qsg", "100%"), seg("qsg now", "60%"), seg("qsg indet", "100%")], "65%"],
         "one download for two consoles: a segment per copy, the second handed over now (no figure yet) - 65%", o.get("retro")),
        (o.get("pc5") == [[seg("qsg now", "77%")], "77%"],
         "a download that was not needed is no segment: the copy is the whole bar (77%, as its own row said)", o.get("pc5")),
        (o.get("game") == [[seg("qsg now", "45%")], "45%"], "a game's row is one segment with its own figure", o.get("game")),
        (o.get("done") == [[seg("qsg", "100%"), seg("qsg", "100%")], "100%"],
         "a payload that is over: its download and its copy, the instant steps after them folded in - 100%", o.get("done")),
        (t["t1"].get("segs") == [["download", "doing", 30, False], ["unpack", "todo", 0, False], ["deliver", "todo", 0, False]]
         and t["t1"].get("pct") == 10 and t["t1"].get("label") == en["q_doing_download"],
         "downloading: the unpacking and the copy are planned from the start (an archive, and fetch.then) - 10%, Downloading",
         t["t1"]),
        (t["t2"].get("segs") == [["download", "done", 100, False], ["unpack", "doing", 0, True], ["deliver", "todo", 0, False]]
         and t["t2"].get("pct") == 33 and t["t2"].get("label") == en["q_doing_unpack"],
         "...unpacking: no figure of its own, so it moves - 33%, Unpacking", t["t2"]),
        (t["t2msg"].get("label") == en["q_doing_unpack"] and len(t["t2msg"].get("segs") or []) == 3
         and t["t2none"].get("label") != en["q_doing_unpack"] and len(t["t2none"].get("segs") or []) == 2,
         "...an archive the catalogue does not know of is told by the file the PC is opening - and nothing else is one",
         (t["t2msg"], t["t2none"])),
        (t["t3"].get("segs") == [["download", "done", 100, False], ["unpack", "done", 100, False], ["deliver", "doing", 0, True]]
         and t["t3"].get("label") == en["q_doing_deliver"].replace("{console}", "PS5 (13.60)"),
         "...handing it over: the copy is the step it is at", t["t3"]),
        (t["t4"].get("pct") == 83 and t["t4"].get("label") == en["q_doing_deliver"].replace("{console}", "PS5 (13.60)")
         and t["t4"].get("face") == "job-31" and t["t4"].get("segs")[-1] == ["deliver", "doing", 50, False],
         "...copying: the copy's own row speaks for the unit, its figure fills the last segment - 83%", t["t4"]),
        (t["t5"].get("label") == en["q_doing_install"] and t["t6"].get("pct") == 100 and t["t6"].get("label") == en["q_end_installed"]
         and t["t6"].get("live") is False,
         "...installing once the console has it all, and Installed at the end, at 100%", (t["t5"], t["t6"])),
        (t["p1"].get("segs") == [["download", "doing", 50, False], ["deliver", "todo", 0, False]] and t["p1"].get("pct") == 25,
         "a payload's file is no archive: a download and its copy, no unpacking", t["p1"]),
        (t["merge"].get("segs") == [["download", "done", 100, False], ["deliver", "doing", 20, False]]
         and t["merge"].get("pct") == 60,
         "two presses on one copy: each step as far as either got (the newer one's download, done)", t["merge"]),
    ]


P_BAR = [
    ("qUnitView", '  for(i=0;i<real.length;i++) if(!((real[i].k==="download"||real[i].k==="unpack") && real[i].state==="skipped")) segs.push(real[i]);',
     "  for(i=0;i<real.length;i++) segs.push(real[i]);"),
    ("qSegFrac", "  own=!!s.kid || !!s.whole ||", "  own=!!s.whole ||"),
    ("qUnitSteps", '      if(!seen.unpack && arch)\n        add({k:"unpack", console:"", child:"", kid:null, src:tk, plan:true, '
                   'state:(st==="promoting" && !more)',
     '      if(false)\n        add({k:"unpack", console:"", child:"", kid:null, src:tk, plan:true, state:(st==="promoting" && !more)'),
    ("qUnitSteps", "      if(got) return;\n", "      if(got || true) return;\n"),
    ("qUnitSteps", "    if(rank[o.state]>rank[x.state]){", "    if(false){"),
    ("qArchive", "  return /^Opening .+\\.(zip|7z|rar)\\b/i.test(String((tk&&tk.msg)||\"\"));", "  return false;"),
]

WORDS = PRE + r"""
function W(list){ state.serverTasks=clone(list); var u=qUnits(state.serverTasks), v=qUnitView(u[u.length-1]); return qUnitLabel(v).text; }
function F(st,steps,extra){ var f={id:"f1",name:"X",kind:"fetch",lane:"fetch",console:"",state:st,pct:st==="transferring"?20:99,
  fetch:{id:"x",platform:"PS5",then:[]},phb:{item:"x",platform:"PS5",targets:["ps5"],steps:steps||[],outcome:""}};
  for(var k in (extra||{})) f[k]=extra[k]; return f; }
var D=[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"done"}];
OUT.kinds={};
["note","restart","run","helpers","lines","data","extras","partners","install","stage","deliver"].forEach(function(k){
  OUT.kinds[k]=W([F("promoting",[{k:"download",state:"done"},{k:k,console:k==="extras"?"":"ps5",state:"doing"}])]); });
OUT.kinds.other=W([F("promoting",D.concat([{k:"verify",console:"ps5",state:"doing"}]))]);
OUT.kinds.finish=W([F("promoting",D)]);
OUT.kinds.queued=W([F("queued",[])]);
OUT.kinds.download=W([F("transferring",[])]);
/* a copy that was handed over speaks for itself, in its lane's words, in every state */
function K(st,lane){ return {id:"k1",name:"X",kind:lane==="mount"?"backup":"base",lane:lane||"mount",console:"ps5-1",state:st,pct:30}; }
function H2(st,lane){ var f=F("playable",[{k:"download",state:"done"},{k:lane==="install"?"install":"deliver",console:"ps5-1",state:"queued",child:"k1"}]);
  f.phb.outcome="delivered"; f.phb.targets=["ps5-1"]; return W([f,K(st,lane)]); }
OUT.child={queued:H2("queued"),claimed:H2("claimed","install"),verifying:H2("verifying","install"),
           transferring:H2("transferring"),promoting:H2("promoting"),pkg:H2("transferring","install"),pkgIn:H2("promoting","install")};
OUT.pccopy=W([{id:"c1",name:"G",lane:"pc-copy",console:"",state:"transferring",pct:10}]);
OUT.conInst=W([{id:"console-dl-3",name:"G",lane:"console-fetch",console:"ps5",state:"promoting",pct:100,
  phb:{platform:"PS5",steps:[{k:"download",state:"done"},{k:"install",state:"doing"}]}}]);
/* HOW IT ENDED */
var DONE=F("playable",D); DONE.phb.outcome="delivered";
var INST=F("playable",[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"queued",child:"k9"}]); INST.phb.outcome="delivered";
var PART=F("playable",D.concat([{k:"deliver",console:"ps4",state:"skipped",why:"console-not-answering"}])); PART.phb.outcome="partial";
var SKIP=F("playable",[{k:"download",state:"done"},{k:"install",console:"ps5",state:"skipped",msg:"x"}]); SKIP.phb.outcome="skipped";
OUT.ends={done:W([DONE]), installed:W([INST,{id:"k9",name:"X",lane:"mount",kind:"backup",console:"ps5",state:"playable",pct:100}]),
  partial:W([PART]), kept:W([SKIP]),
  game:W([{id:"g1",name:"G",kind:"base",lane:"install",console:"ps5",state:"playable",pct:100}]),
  upload:W([{id:"send-1",name:"a.txt",kind:"upload",console:"ps5",state:"playable",pct:100,local:true}]),
  canceled:W([{id:"g2",name:"G",kind:"base",lane:"install",console:"ps5",state:"canceled",pct:3}]),
  stalled:W([{id:"g3",name:"G",kind:"base",lane:"install",console:"ps5",state:"error",pct:30,fail_reason:"transfer_stalled",msg:"x"}]),
  gameErr:W([{id:"g4",name:"G",kind:"base",lane:"install",console:"ps5",state:"error",pct:3,msg:"broke"}]),
  unknownWhy:W([{id:"g5",name:"G",kind:"backup",lane:"mount",console:"ps5",state:"error",pct:3,fail_reason:"something_new"}]),
  dlErr:W([F("error",[{k:"download",state:"error",msg:"GitHub did not answer"}])])};
/* the row of a game sent to the console, as it moves: its copy, then its install */
OUT.pkg=[W([{id:"g6",name:"G",kind:"base",lane:"install",console:"ps5",state:"transferring",pct:40}]),
         W([{id:"g6",name:"G",kind:"base",lane:"install",console:"ps5",state:"promoting",pct:93}])];
"""


def judge_words(o, en):
    k, c, e = o.get("kinds") or {}, o.get("child") or {}, o.get("ends") or {}

    def d(key, con=""):
        return en[key].replace("{console}", con)
    want_kinds = {"note": d("q_doing_note"), "restart": d("q_doing_restart"), "run": d("q_doing_run"),
                  "helpers": d("q_doing_helpers"), "lines": d("q_doing_lines"), "data": d("q_doing_data"),
                  "extras": d("q_doing_extras"), "partners": d("q_doing_partners"), "install": d("q_doing_install"),
                  "stage": d("q_doing_deliver", "PS5 (13.60)"), "deliver": d("q_doing_deliver", "PS5 (13.60)"),
                  "other": en["q_working"], "finish": d("q_doing_finish"), "queued": d("q_doing_wait"),
                  "download": d("q_doing_download")}
    want_child = {"queued": d("q_doing_wait"), "claimed": d("q_doing_start"), "verifying": d("q_doing_check"),
                  "transferring": d("q_doing_deliver", "PS5 2 (14.42)"), "promoting": d("q_doing_install"),
                  "pkg": d("q_doing_deliver", "PS5 2 (14.42)"), "pkgIn": d("q_doing_install")}
    fail = lambda why: en["q_end_failed"].replace("{why}", why)  # noqa: E731
    want_ends = {"done": en["q_end_done"], "installed": en["q_end_installed"], "partial": en["q_end_partial"],
                 "kept": en["q_end_kept"], "game": en["q_end_installed"], "upload": en["q_end_done"],
                 "canceled": en["msg_q_state_canceled"], "stalled": fail(en["hub_why_stalled"]),
                 "gameErr": fail(en["q_step_install"].replace("{console}", "PS5 (13.60)")),
                 "unknownWhy": fail(en["q_step_deliver"].replace("{console}", "PS5 (13.60)")),
                 "dlErr": fail(en["q_step_download"])}
    return [
        (k == want_kinds, "the word of every kind of step a download row takes, and of its queue states",
         dict((x, (k.get(x), want_kinds[x])) for x in want_kinds if k.get(x) != want_kinds[x])),
        (c == want_child, "a copy that was handed over says its own state in its lane's words, naming its console",
         dict((x, (c.get(x), want_child[x])) for x in want_child if c.get(x) != want_child[x])),
        (o.get("pccopy") == d("q_doing_to_pc") and o.get("conInst") == d("q_doing_install"),
         "a copy from another PC goes to this PC; a console that installs what it downloaded is installing",
         (o.get("pccopy"), o.get("conInst"))),
        (e == want_ends, "how it ended: Done, Installed, Partly done, Nothing changed, Canceled - and Failed: why, in the reason's "
         "own words or the step that did not work", dict((x, (e.get(x), want_ends[x])) for x in want_ends if e.get(x) != want_ends[x])),
        (o.get("pkg") == [d("q_doing_deliver", "PS5 (13.60)"), d("q_doing_install")],
         "a game's package: copied to its console, then installed - one bar, the word changing", o.get("pkg")),
    ]


P_WORDS = [
    ("qDoingSaid", "  key=Q_DOING_KEY[s.k];\n", "  key=\"q_working\";\n"),
    ("qTaskDoing", '  if(st==="promoting") return t(fetch?"q_doing_finish":"q_doing_install");\n', ""),
    ("qEndWord", '    if(o==="installed" || (o==="delivered" && qChildrenPlayable(lead))) return t("q_end_installed");\n', ""),
    ("qFailWhy", '  if(w && w!==t("hub_why_failed")) return w;\n', ""),
    ("qTaskDoing", '  if(st==="queued"||st==="held") return t("q_doing_wait");\n', ""),
]

FADE = PRE + r"""
dock(); PHB.items=[{id:"PPSA99247",platform:"PS5",shape:"folder"}];
var F={id:"job-30",name:"PSFlyCast",kind:"fetch",lane:"fetch",console:"",state:"transferring",pct:50,
  fetch:{id:"PPSA99247",platform:"PS5",then:[{what:"deliver",body:{console:"ps5"}}]},
  phb:{item:"PPSA99247",platform:"PS5",targets:["ps5"],steps:[],outcome:""}};
state.serverTasks=[F]; renderQueue();
var r0=row("job-30"), l0=r0.querySelector(".stx"), x0=r0.querySelector(".qcancel"), s0=r0.querySelector(".bar").children[0];
OUT.f0=[l0._html, l0.classList.contains("qswap")];
F=clone(F); F.state="promoting"; F.pct=99; state.serverTasks=[F]; renderQueue();
var r1=row("job-30"), l1=r1.querySelector(".stx");
OUT.f1={same:(r1===r0 && l1===l0 && r1.querySelector(".qcancel")===x0 && r1.querySelector(".bar").children[0]===s0
              && DOM["#dockbody"].children.length===1), html:l1._html, swap:l1.classList.contains("qswap")};
await advance(100);
OUT.f2=[l1._html, l1.classList.contains("qswap")];
await advance(200);
OUT.f3=[l1._html, l1.classList.contains("qswap")];
/* two changes inside one fade: the newest words are the ones written */
F=clone(F); F.phb.steps=[{k:"download",state:"done"},{k:"unpack",state:"done"}]; F.fetch.then_at=1; state.serverTasks=[F]; renderQueue();
F=clone(F); F.phb.steps.push({k:"deliver",console:"ps5",state:"done"}); F.phb.steps.push({k:"restart",console:"ps5",state:"doing"});
state.serverTasks=[F]; renderQueue();
await advance(400);
OUT.f4=[l1._html, l1.classList.contains("qswap"), row("job-30")===r0, r0.querySelector(".bar").children[0]===s0];
/* and how it ended, faded in as well */
F=clone(F); F.state="playable"; F.pct=100; F.phb.outcome="delivered"; F.phb.steps[3].state="done"; state.serverTasks=[F]; renderQueue();
OUT.f5=[l1._html]; await advance(400); OUT.f5.push(l1._html, r0.className);
"""


def judge_fade(o, en):
    dl, up = '<span class="qlb">%s</span>' % en["q_doing_download"], '<span class="qlb">%s</span>' % en["q_doing_unpack"]
    rs = '<span class="qlb">%s</span>' % en["q_doing_restart"]
    f0, f1, f2, f3, f4, f5 = (o.get(k) or [] for k in ("f0", "f1", "f2", "f3", "f4", "f5"))
    return [
        ((f0[:1] or [""])[0].startswith(dl) and 'class="qdots"' in (f0[:1] or [""])[0] and f0[1:] == [False],
         "a new row says its step at once - Downloading, and the dots after it", f0),
        (f1.get("same") is True if isinstance(f1, dict) else False,
         "a new step changes no node: the row, its word, its X and its bar's segments are the same objects", f1),
        (isinstance(f1, dict) and f1.get("html", "").startswith(dl) and f1.get("swap") is True and f2[:1] and f2[0].startswith(dl)
         and f2[1:] == [True],
         "...the old word fades out first, and stays until the fade turns", (f1, f2)),
        ((f3[:1] or [""])[0].startswith(up) and f3[1:] == [False], "...then the new one comes in: Unpacking", f3),
        ((f4[:1] or [""])[0].startswith(rs) and f4[1:] == [False, True, True],
         "two changes inside one fade end on the newest word, in the same row and segments", f4),
        ((f5[:1] or [""])[0].startswith(rs) and f5[1:2] == [en["q_end_done"]] and " done" in (f5[2:3] or [""])[0],
         "...and how it ended fades in the same way, and stays", f5),
    ]


P_FADE = [
    ("qLabelSet", "  if(first || qCalm()){\n", "  if(true){\n"),
    ("qLabelSet", "    if(e.innerHTML!==e._qw) e.innerHTML=e._qw;\n", "    e.innerHTML=h;\n"),
    ("qLabelSet", '  e.classList.add("qswap");\n', ""),
]

MIDDLE = PRE + r"""
dock(); state.serverTasks=clone(T); renderQueue();
function mid(id){ return [txt(id,".qmid .qo"), part(id,".qmid .qpc")._text, part(id,".qmid").className, part(id,".qmid").style.display]; }
OUT.fly=mid("job-3"); OUT.sx3=mid("job-5"); OUT.retro=mid("job-9"); OUT.webkit=mid("job-8"); OUT.game=mid("job-13");
OUT.pc5=mid("peer:casita:job-2");
OUT.tip=part("job-3",".st").getAttribute("data-tip"); OUT.tip5=part("job-5",".st").getAttribute("data-tip");
/* a row of the unit that failed while another works: its own sentence, in the error's colour */
var E=clone(T).slice(6,8); E[0].phb.steps.push({k:"deliver",console:"ps5-1",state:"error",msg:"x"});
var K2={id:"job-11",name:"RetroArch",kind:"backup",lane:"mount",console:"ps5-1",state:"error",pct:12,msg:"The PS5 2 ran out of room"};
E[0].phb.steps[3].child="job-11"; E.push(K2);
dock(); state.serverTasks=E; renderQueue(); OUT.err=mid("job-9"); OUT.errRow=row("job-9").className;
/* a copy that waits for its console: its whole sentence on the wide line, before what its download leaves to do; nothing
   beside it in the middle */
var W1=clone(T).slice(0,2); W1[0].phb.next="restart"; W1[1].state="held"; W1[1].fail_reason="console_offline"; W1[1].msg="The PS5 is off";
dock(); state.serverTasks=W1; renderQueue();
OUT.wait=[row("job-3").className, part("job-3",".qn .qnx")._text, part("job-3",".qmid").style.display, part("job-3",".qn .k").style.display];
"""


def judge_middle(o, en):
    con = "PS5 (13.60)"
    return [
        (o.get("fly") == ["PS5 (13.60) · drive ext0", "", "qmid", ""],
         "where it goes: the copy's console and its drive (PS5 (13.60) · Extended storage)", o.get("fly")),
        (o.get("sx3") == ["PS5 2 (14.42) · drive ext1", "", "qmid", ""], "...on the other PS5, named by its name and firmware",
         o.get("sx3")),
        (o.get("retro") == ["PS5 (13.60), PS5 2 (14.42)", "", "qmid", ""], "...a download for two consoles names them both",
         o.get("retro")),
        (o.get("webkit") == [en["q_out_delivered"].replace("{console}", con), "", "qmid", ""], "where it went, once it is over",
         o.get("webkit")),
        (o.get("game") == [en["msg_q_console_decides_drive"].replace("{console}", con), "", "qmid", ""],
         "a game's package: its console decides the drive", o.get("game")),
        (o.get("pc5") == ["PS5 (13.60) · drive ext0", en["q_on_pc"].replace("{pc}", "Casita"), "qmid", ""],
         "another PC's row says the PC it runs on", o.get("pc5")),
        (o.get("err") == ["The PS5 2 ran out of room", "", "qmid bad", ""] and " error" not in (o.get("errRow") or ""),
         "a failure in any row of it is said on the unit's row, in its own words and colour - and the row still works",
         (o.get("err"), o.get("errRow"))),
        ((o.get("wait") or [""])[0] == "qrow held qwait qphb"
         and (o.get("wait") or ["", ""])[1] == "The PS5 is off \u00b7 " + en["q_next_restart"]
         and (o.get("wait") or [0, 0, ""])[2:] == ["none", "none"],
         "a copy that waits for its console: its whole sentence first on the wide line, nothing beside it", o.get("wait")),
        (o.get("tip") == "%s ✓ · %s ✓ · %s … · %s …" % (en["q_step_download"], en["q_step_unpack"],
                                                     en["q_step_deliver"].replace("{console}", con), en["q_step_note"]),
         "the whole list of steps is the tip of the step's word", o.get("tip")),
        (o.get("tip5") == "%s ✓ · %s … 40%% · %s …" % (en["q_step_download"], en["q_step_deliver"].replace("{console}", "PS5 2 (14.42)"),
                                                    en["q_step_note"]),
         "...of every download of the unit at once, each step as far as any got", o.get("tip5")),
    ]


P_MIDDLE = [
    ("qUnitDest", "  if(one && cons.length<=1) return qTaskDest(one);\n", ""),
    ("qUnitMid", "  if(b) return {text:", "  if(false) return {text:"),
    ("qUnitPc", "if(tk && tk.remote && tk.pc && tk.pc.name) return String(tk.pc.name);", "if(false) return \"\";"),
    ("qUnitNext", '  if(f.state==="held"){ x=a; a=b; b=x; }\n', ""),
    ("qUnitTip", "  line=qStepsLine(syn); said=qStepsTip(syn);", "  line=\"\"; said=\"\";"),
    ("qUnitMid", "  if(f.state===\"held\" && (f.waits || f.fail_reason)) return {text:\"\", bad:false};\n", ""),
]

BUTTONS = PRE + r"""
NET=function(){ return {ok:true}; };
var FL=clone(T).slice(0,2);
dock(); state.serverTasks=FL; renderQueue(); FETCHES=[];
part("job-3",".qcancel").onclick(); await advance(2500);
OUT.x1=posts();
var OVER=clone(FL); OVER[1].state="playable"; OVER[1].pct=100;
dock(); state.serverTasks=OVER; renderQueue(); FETCHES=[];
part("job-3",".qcancel").onclick(); await advance(500);
OUT.x2=posts();
var SX=clone(T).slice(2,5);
dock(); state.serverTasks=SX; renderQueue(); FETCHES=[];
part("job-5",".qcancel").onclick(); await advance(2500);
OUT.x3=posts();
/* RETRY: a copy that failed beside the download that handed it over - the copy is tried again, the download is not */
var RF=clone(FL); RF[1].state="error"; RF[1].pct=12; RF[1].msg="It stopped";
dock(); state.serverTasks=RF; renderQueue(); FETCHES=[]; TOASTS=[];
OUT.r1=[part("job-3",".qretry").style.display]; part("job-3",".qretry").onclick(); await advance(500);
OUT.r1.push(posts(), TOASTS.length);
/* ...two that take one (a download that reached one of its consoles, and a copy that failed): each, and one word for both */
var R2=clone(RF); R2[0].phb.outcome="partial";
dock(); state.serverTasks=R2; renderQueue(); FETCHES=[]; TOASTS=[];
part("job-3",".qretry").onclick(); await advance(500);
OUT.r2=[posts().sort(), TOASTS.map(function(x){ return x[1]; })];
/* ...and a unit with nothing to retry offers none */
dock(); state.serverTasks=clone(FL); renderQueue(); OUT.r3=part("job-3",".qretry").style.display;
/* a unit of one row: that row's own X, as ever */
dock(); state.serverTasks=[clone(T)[9]]; renderQueue(); FETCHES=[];
part("job-13",".qcancel").onclick(); await advance(2500); OUT.x4=posts();
"""


def judge_buttons(o):
    return [
        (o.get("x1") == ["POST /api/queue/job-4/cancel", "POST /api/queue/job-3/dismiss", "POST /api/queue/job-4/dismiss"],
         "the X stops the copy still at work, then takes the download and the copy off the list", o.get("x1")),
        (o.get("x2") == ["POST /api/queue/job-3/dismiss", "POST /api/queue/job-4/dismiss"],
         "...a unit that is over: each row off at once, nothing stopped", o.get("x2")),
        (o.get("x3") == ["POST /api/queue/job-6/cancel", "POST /api/queue/job-5/dismiss", "POST /api/queue/job-6/dismiss",
                         "POST /api/queue/job-7/dismiss"],
         "...two presses on one copy: the copy stopped, all three rows taken away", o.get("x3")),
        (o.get("r1") == ["", ["POST /api/queue/job-4/retry"], 1],
         "Retry acts on the row that takes one - the failed copy, never the download that handed it over", o.get("r1")),
        (o.get("r2") == [["POST /api/queue/job-3/retry", "POST /api/queue/job-4/retry"], ["ok"]],
         "...on each that takes one, said once for the row", o.get("r2")),
        (o.get("r3") == "none", "...and a unit with nothing to retry offers no Retry", o.get("r3")),
        (o.get("x4") == ["POST /api/queue/job-13/cancel", "POST /api/queue/job-13/dismiss"], "a row of its own keeps its own X",
         o.get("x4")),
    ]


P_BUTTONS = [
    ("renderQueue", "    _xb.onclick=function(){cancelUnit(u);};\n", "    _xb.onclick=function(){cancelTask(tk);};\n"),
    ("cancelUnit", "    if(!qTerminal(tk)) live.push(tk);\n", ""),
    ("retryUnit", "  var w=((u&&u.members)||[]).filter(qWantsRetry), n=w.length,", "  var w=((u&&u.members)||[]), n=w.length,"),
    ("renderQueue", "    var wantRetry=u.members.some(qWantsRetry);\n", "    var wantRetry=qWantsRetry(lead);\n"),
]

HUBW = PRE + r"""
var w=hubWork(clone(T),["ps5","ps5-1"],false,[]);
OUT.hub=w.map(function(r){ return [r.name,r.pct,r.line]; });
OUT.own=hubWork(clone(T),[],true,[]).map(function(r){ return r.name; });
/* what is installed with an item, by a row of its own named after itself: the item's one row, named after the item */
var PR=[{id:"job-60",name:"RetroArch",kind:"fetch",lane:"fetch",console:"",state:"playable",pct:100,
  phb:{platform:"PS4",targets:["ps4"],outcome:"delivered",steps:[{k:"download",state:"done"},{k:"install",console:"ps4",state:"done"},
       {k:"partners",console:"ps4",state:"queued",child:"job-61"}]}},
  {id:"job-61",name:"RetroArch cores",kind:"base",lane:"install",console:"ps4",state:"transferring",pct:30}];
OUT.partner=hubWork(PR,["ps4"],false,[]).map(function(r){ return [r.name,r.pct]; });
"""


def judge_hub(o, en):
    h = o.get("hub") or []
    return [
        ([x[0] for x in h] == ["PC5", "Astro Bot", "RetroArch", "PS5SX3", "PSFlyCast"],
         "the Hub's Transfers: one row per item, what moves first, newest first, then what waits", h),
        ([x[1] for x in h] == [77, 45, 65, 70, None],
         "...each with the unit's own figure, as the drawer and the ring show it (none for one that waits)", h),
        (h[:1] and h[0][2] == en["hub_st_transfer"] and len(h) > 4 and h[4][2] == en["hub_st_wait"],
         "...and the words of the row at work: the copy transferring, the copy waiting", h),
        (o.get("own") == ["PC5", "Astro Bot", "RetroArch", "PS5SX3", "PSFlyCast"], "...on a console's own queue as well",
         o.get("own")),
        (o.get("partner") == [["RetroArch", 77]],
         "...and what is installed with an item by a row of its own is that item's row, under the item's name", o.get("partner")),
    ]


P_HUB = [
    ("hubWork", "concat(qUnits(tasks||[]).reverse().map(function(u){",
     "concat(qUnits([]).concat((tasks||[]).slice().reverse().map(function(x){ return {id:x.id,members:[x],at:0,lead:x,"
     "fetches:[],kids:[]}; })).map(function(u){"),
    ("hubWork", "      r.name=qUnitName(x.u)||r.name;\n", ""),
]


# ---- THE CASES AROUND THE RULES (4.0.4): each a case of its own, each fix a perturbation that turns it red ----
RESTART = PRE + r"""
PHB.items=[{id:"ftpsrv",platform:"PS5",shape:"elf"},{id:"switchlauncher",platform:"PS5",shape:"zip",pack_dir:{ps5:"/data/sl/packs"}}];
function V(list){ state.serverTasks=clone(list); var u=qUnits(state.serverTasks)[0], v=qUnitView(u), l=qUnitLabel(v);
  return {segs:v.segs.map(function(s){ return [s.k,s.console||"",s.state,Math.round(s.f*100)]; }), pct:v.pct, label:l.text,
          now:v.now?v.now.k:null, tip:qUnitTip(u,v)}; }
/* AN UPDATE OF A PAYLOAD THAT RUNS, handed to its console - then restarted there: the PC writes the restart into the row (live)
   while it waits for it, before the copy's own step */
var F={id:"job-20",name:"ftpsrv",kind:"fetch",lane:"fetch",console:"",state:"promoting",pct:99,msg:"Downloaded - delivering it to PS5",
  fetch:{id:"ftpsrv",platform:"PS5",mode:"update",then:[{what:"deliver",body:{console:"ps5"}}],then_at:1,then_done:true},
  phb:{item:"ftpsrv",platform:"PS5",targets:["ps5"],outcome:"",steps:[{k:"download",state:"done"}]}};
OUT.handing=V([F]);
var F1=clone(F); F1.phb.steps.push({k:"restart",console:"ps5",state:"doing",_live:true}); OUT.restart=V([F1]);
/* ...the second console's restart, the first one's over */
var G=clone(F); G.fetch.then=[{what:"deliver",body:{console:"ps5"}},{what:"deliver",body:{console:"ps5-1"}}]; G.fetch.then_at=2;
G.phb.targets=["ps5","ps5-1"];
G.phb.steps=[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"done"},{k:"note",console:"ps5",state:"done"},
             {k:"restart",console:"ps5",state:"done"},{k:"restart",console:"ps5-1",state:"doing",_live:true}];
OUT.second=V([G]);
/* A DATA PACK (switchlauncher): the PC does not open it - the console does, after its copy (a live step too) */
function P(st,pct,steps,at){ return {id:"job-60",name:"Switch Launcher",kind:"fetch",lane:"fetch",console:"",state:st,pct:pct,msg:"x",
  fetch:{id:"switchlauncher",platform:"PS5",then:[{what:"deliver",body:{console:"ps5"}}],then_at:at||0},
  phb:{item:"switchlauncher",platform:"PS5",targets:["ps5"],steps:steps,outcome:st==="playable"?"delivered":""}}; }
OUT.pack=[V([P("transferring",90,[])]), V([P("promoting",99,[{k:"download",state:"done"}],1)]),
          V([P("promoting",99,[{k:"download",state:"done"},{k:"unpack",console:"ps5",state:"doing",_live:true}],1)]),
          V([P("playable",100,[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"done"},
                               {k:"unpack",console:"ps5",state:"done"}],1)])];
"""


def judge_restart(o, en):
    h, r, s, p = (o.get(k) or {} for k in ("handing", "restart", "second", "pack"))
    cp = en["q_doing_deliver"].replace("{console}", "PS5 (13.60)")
    p = p if isinstance(p, list) and len(p) == 4 else [{}] * 4
    return [
        (h.get("label") == cp and h.get("segs") == [["download", "", "done", 100], ["deliver", "ps5", "doing", 0]] and h.get("pct") == 50,
         "a payload handed to its console: Copying to the PS5, the copy the step at work", h),
        (r.get("label") == en["q_doing_restart"] and r.get("now") == "restart"
         and r.get("segs") == [["download", "", "done", 100], ["deliver", "ps5", "done", 100]] and r.get("pct") == 99,
         "...then restarted there: Restarting it - the copy is over once a later step of that console is written down", r),
        (s.get("label") == en["q_doing_restart"] and [x[2] for x in s.get("segs") or []] == ["done"] * 3 and s.get("pct") == 99,
         "...and the second console's restart reads Restarting it as well, never Copying to the PS5 2", s),
        ([len(x.get("segs") or []) for x in p] == [3, 3, 3, 3] and [x.get("pct") for x in p] == [30, 33, 67, 100],
         "a data pack: its copy and the console's own unpacking planned from the start - three segments throughout, 30% 33% 67% "
         "100%, never back", [(x.get("segs"), x.get("pct")) for x in p]),
        ([x.get("label") for x in p] == [en["q_doing_download"], cp, en["q_doing_unpack"], en["q_end_done"]],
         "...Downloading, Copying to the PS5, Unpacking, Done", [x.get("label") for x in p]),
        (p[3].get("tip") == "%s ✓ · %s ✓ · %s ✓" % (en["q_step_download"], en["q_step_deliver"].replace("{console}", "PS5 (13.60)"),
                                                  en["q_step_unpack"]),
         "...and its steps in the order they were taken: the console's unpacking after its copy", p[3].get("tip")),
    ]


P_RESTART = [
    ("qUnitSteps", 'state:past?"done":(st==="promoting"', 'state:false?"done":(st==="promoting"'),
    ("qUnitSteps", 'if(pack && !seen["unpack|"+c+"|"]) add(', "if(false) add("),
    ("qUnitSteps", '(s.k==="unpack" && !s.console)?1:', '(s.k==="unpack")?1:'),
    ("qArchive", "  if(it && (it.pack_dir || it.place)) return false;\n", ""),
]

BACK = PRE + r"""
PHB.items=[{id:"PPSA99247",platform:"PS5",shape:"folder"}];
function V(list){ state.serverTasks=clone(list); var u=qUnits(state.serverTasks)[0], v=qUnitView(u), l=qUnitLabel(v);
  return [v.segs.length, v.pct, l.text]; }
/* A CONSOLE'S OWN DOWNLOAD OF AN APP FOLDER: its download written down from the first byte, its unpacking once that begins */
function R(st,pct,steps){ return {id:"console-dl-7",lane:"console-fetch",name:"PSFlyCast",state:st,pct:pct,msg:"",item:"PPSA99247",
  platform:"PS5",phb:{item:"PPSA99247",platform:"PS5",steps:steps,outcome:""}}; }
var CON=[R("transferring",10,[{k:"download",state:"doing"}]), R("transferring",95,[{k:"download",state:"doing"}]),
         R("promoting",100,[{k:"download",state:"done"}]), R("promoting",30,[{k:"download",state:"done"},{k:"unpack",state:"doing"}]),
         R("promoting",100,[{k:"download",state:"done"},{k:"unpack",state:"done"}])];
OUT.con=CON.map(function(x){ return V([x]); });
/* ...and every PC's copy of that row */
OUT.mirror=CON.map(function(x){ var y=clone(x); y.id="ps5-dl-7"; y.console="ps5"; y.msg="Downloading on the console"; return V([y]); });
/* ...and one that writes a later step of its own (an install) without its unpacking: that is over, not the step at work */
var CI=R("promoting",100,[{k:"download",state:"done"},{k:"install",state:"doing"}]);
OUT.conInst=(function(){ state.serverTasks=[clone(CI)]; var v=qUnitView(qUnits(state.serverTasks)[0]);
  return [qUnitLabel(v).text, v.segs.map(function(s){ return s.k+":"+s.state; })]; })();
/* A PAGE THAT NEVER OPENED THE PAYLOADS PANEL - the laptop watching another PC's download: no list, no catalogue, until the
   queue reads it for itself */
PHB.items=[]; PHB.cat=null; Q_CAT=null; Q_CAT_AT=0; API="";
var F={id:"peer:casita:job-30",name:"PSFlyCast",kind:"fetch",lane:"fetch",console:"",state:"transferring",pct:60,
  msg:"Downloading 6 MB / 10 MB",remote:true,pc:{id:"casita",name:"Casita"},
  fetch:{id:"PPSA99247",platform:"PS5",then:[{what:"deliver",body:{console:"ps5"}}]},
  phb:{item:"PPSA99247",platform:"PS5",targets:["ps5"],steps:[],outcome:""}};
var FD=clone(F); FD.state="playable";
OUT.want=[qCatWanted([F]), qCatWanted([FD])];
OUT.before=V([F]);
Q_CAT=[{id:"PPSA99247",platform:"PS5",shape:"folder"}];
OUT.after=V([F]);
var F2=clone(F); F2.state="promoting"; F2.pct=99; F2.msg="Opening PSFlyCast.zip"; OUT.opening=V([F2]);
OUT.wantAfter=qCatWanted([F]);
Q_CAT=null; Q_CAT_AT=NOW; OUT.wantSoon=qCatWanted([F]);
NOW+=61000; OUT.wantLater=qCatWanted([F]);
API=null; OUT.wantNoApi=qCatWanted([F]); API="";
"""


def judge_back(o, en):
    con, mir = o.get("con") or [], o.get("mirror") or []

    def steady(rows):
        p = [x[1] for x in rows]
        return len(rows) == 5 and [x[0] for x in rows] == [2] * 5 and all(p[i] <= p[i + 1] for i in range(4))
    words = [en["q_doing_download"], en["q_doing_download"], en["q_doing_unpack"], en["q_doing_unpack"], en["q_doing_finish"]]
    b, a, op = o.get("before") or [0, 0], o.get("after") or [0, 0], o.get("opening") or [0, 0]
    return [
        (steady(con) and [x[2] for x in con] == words,
         "a console's own archive download: its unpacking planned from the first byte - two segments throughout, the figure "
         "never back (it went 95% to 50%)", con),
        (steady(mir), "...and on every PC's copy of that row", mir),
        (o.get("conInst") == [en["q_doing_install"], ["download:done", "unpack:done", "install:doing"]],
         "...and a later step it writes (an install) makes the planned unpacking done: Installing, never Unpacking",
         o.get("conInst")),
        (o.get("want") == [True, False],
         "a page that knows nothing of a download's item reads the catalogue for the queue - not for one that is over", o.get("want")),
        (b[0] == 2 and a[0] == 3 and op[0] == 3 and op[1] >= a[1],
         "...and plans its unpacking from it before the PC opens it, the figure going on from there", (b, a, op)),
        (o.get("wantAfter") is False and o.get("wantSoon") is False and o.get("wantLater") is True and o.get("wantNoApi") is False,
         "...once: again a minute after a read that failed, never without a server", o),
    ]


P_BACK = [
    ("qUnitSteps", '      if(!seen.unpack && arch)\n        add({k:"unpack", console:"", child:"", kid:null, src:tk, plan:true, state:later?',
     '      if(false)\n        add({k:"unpack", console:"", child:"", kid:null, src:tk, plan:true, state:later?'),
    ("qUnitSteps", 'state:later?"done":(st==="promoting")', 'state:false?"done":(st==="promoting")'),
    ("qItemOf", " Q_CAT||[]]", " []]"),
    ("qCatWanted", "if(qIsFetch(tk) && !qTerminal(tk)", "if(false && qIsFetch(tk) && !qTerminal(tk)"),
    ("qCatWanted", "Date.now()-Q_CAT_AT<60000 || ", ""),
]

SKIPS = PRE + r"""
PHB.items=[{id:"kstuff",platform:"PS5",shape:"elf"},{id:"PPSA99247",platform:"PS5",shape:"folder"}];
function V(list){ state.serverTasks=clone(list); var u=qUnits(state.serverTasks)[0], v=qUnitView(u);
  return [v.segs.map(function(s){ return [s.k,s.state,Math.round(s.f*100)]; }), v.pct, qSummary(state.serverTasks).pct]; }
/* AN UPDATE PRESSED WHILE PS5 2 IS OFF: its copy written down as skipped from the start */
var F={id:"job-21",name:"Kstuff",kind:"fetch",lane:"fetch",console:"",state:"transferring",pct:0,msg:"Looking up Kstuff",
  fetch:{id:"kstuff",platform:"PS5",mode:"update",then:[{what:"deliver",body:{console:"ps5"}}]},
  phb:{item:"kstuff",platform:"PS5",targets:["ps5"],outcome:"",
       steps:[{k:"deliver",console:"ps5-1",state:"skipped",why:"console-not-answering",next:"console-off"}]}};
OUT.off=V([F]);
var F2=clone(F); F2.phb.steps.push({k:"deliver",console:"ps4",state:"skipped",why:"not-held"}); OUT.off2=V([F2]);
var F3=clone(F); F3.pct=50; OUT.half=V([F3]);
/* A DOWNLOAD THAT FAILED, where it stopped - and a file that came down whole and was not the project's, at the PC's 100% */
var E={id:"job-40",name:"Kstuff",kind:"fetch",lane:"fetch",console:"",state:"error",pct:45,msg:"GitHub stopped answering",
  fetch:{id:"kstuff",platform:"PS5",then:[{what:"deliver",body:{console:"ps5"}}]},
  phb:{item:"kstuff",platform:"PS5",targets:["ps5"],outcome:"failed",steps:[{k:"download",state:"error",msg:"x"}]}};
OUT.err45=V([E]);
var E2=clone(E); E2.pct=100; E2.detail="not-the-project"; OUT.err100=V([E2]);
dock(); state.serverTasks=[clone(E)]; renderQueue();
OUT.errDom=[txt("job-40",".pctx"), part("job-40",".bar").children.map(function(s){ return [s.className, s.querySelector("i").style.width]; })];
/* a console's own unpacking that failed, at the share of the archive's files it had placed */
OUT.conErr=V([{id:"console-dl-9",lane:"console-fetch",name:"PSFlyCast",state:"error",pct:30,item:"PPSA99247",platform:"PS5",
  phb:{item:"PPSA99247",platform:"PS5",steps:[{k:"download",state:"done"},{k:"unpack",state:"error"}],outcome:"failed"}}]);
/* A ROW THAT WAS STOPPED: where it stopped, never 100% */
OUT.canceled=V([{id:"g2",name:"G",kind:"base",lane:"install",console:"ps5",state:"canceled",pct:40}]);
"""


def judge_skips(o):
    off, off2, half = o.get("off") or [[], -1, -1], o.get("off2") or [[], -1, -1], o.get("half") or [[], -1, -1]
    return [
        (off[1:] == [0, 0] and off[0][-1:] == [["deliver", "skipped", 100]],
         "a copy that was not made (its console off) is a grey segment and no progress: 0% before the first byte, also on the ring "
         "(it read 33%)", off),
        (off2[1:] == [0, 0] and half[1:] == [25, 25], "...two of them as well, and half the download is a quarter of the item",
         (off2, half)),
        ((o.get("err45") or [])[:2] == [[["download", "error", 45]], 45],
         "a download that failed stops where it stopped: 45%, in red (it read 0%)", o.get("err45")),
        ((o.get("err100") or [0, 0])[1] == 100, "...a file that came down whole and was not the project's: the PC's 100%",
         o.get("err100")),
        (o.get("errDom") == ["45%", [["qsg bad", "45%"]]], "...and the bar says so", o.get("errDom")),
        ((o.get("conErr") or [0, 0])[1] == 65, "a console's own unpacking that failed: at the share of the files it placed",
         o.get("conErr")),
        ((o.get("canceled") or [0, 0])[1] == 40, "a row that was stopped: where it stopped, never 100%", o.get("canceled")),
    ]


P_SKIPS = [
    ("qUnitView", '    if(!(segs[i].state==="skipped" && !segs[i].kid && !segs[i].whole)){ sum+=fr.f; cnt++; }',
     "    sum+=fr.f; cnt++;"),
    ("qSegFrac", '      (st==="error" && (s.k==="download" || s.k==="unpack") && !!tk && tk.state==="error");', "      false;"),
    ("qSegFrac", '    return ((s.kid || s.whole) && !!tk && tk.state==="canceled")?', "    return false?"),
]

EXTRAS = PRE + r"""
PHB.items=[{id:"PPSA99203",platform:"PS5",shape:"folder",extras:[{asset:"PS5SXHelper",ext:".elf"}]},
           {id:"XBOX00001",platform:"PS4",shape:"pkg",extras:[{asset:"onefamily"}]},{id:"kstuff",platform:"PS5",shape:"elf"}];
function W(id,plat,con,st,msg,pct){
  state.serverTasks=[{id:"job-50",name:id,kind:"fetch",lane:"fetch",console:"",state:st,pct:pct==null?45:pct,msg:msg,
    fetch:{id:id,platform:plat,then:[{what:"deliver",body:{console:con}}]},phb:{item:id,platform:plat,targets:[con],steps:[],outcome:""}}];
  var u=qUnits(state.serverTasks)[0], v=qUnitView(u); return [qUnitLabel(v).text, v.segs.length, v.pct, qUnitTip(u,v)]; }
/* AN APP FOLDER WITH A HELPER (PS5SX): its archive, then the helper ("Fetching", then its bytes), then the archive opened */
OUT.sx=[W("PPSA99203","PS5","ps5","transferring","Downloading 3 MB / 9 MB",30), W("PPSA99203","PS5","ps5","promoting","Fetching PS5SXHelper.elf"),
        W("PPSA99203","PS5","ps5","promoting","Downloading 1.0 MB / 2.3 MB"), W("PPSA99203","PS5","ps5","promoting","Opening PS5SX.zip"),
        W("PPSA99203","PS5","ps5","promoting","")];
/* a PS4 package with an extra file, and a build for another firmware (kstuff-14xx.elf), the same way */
OUT.xbox=W("XBOX00001","PS4","ps4","promoting","Downloading 1.0 MB / 2.3 MB");
OUT.variant=W("kstuff","PS5","ps5","promoting","Fetching kstuff-14xx.elf");
"""


def judge_extras(o, en):
    sx = o.get("sx") or []
    ex, up = en["q_doing_extras"], en["q_doing_unpack"]
    return [
        ([x[0] for x in sx] == [en["q_doing_download"], ex, ex, up, up],
         "an item's helper comes down under Getting the extra files - not Unpacking - then the archive is opened (and a PC that "
         "says nothing more of it is opening it)", [x[0] for x in sx]),
        ([x[1] for x in sx] == [3] * 5 and [x[2] for x in sx] == [10, 33, 33, 33, 33],
         "...on the same three segments, the figure never back", [(x[1], x[2]) for x in sx]),
        (len(sx) > 0 and en["q_step_extras"] in sx[0][3], "...and its steps' tip names the extra files from the start",
         sx[:1]),
        ((o.get("xbox") or [""])[0] == ex and (o.get("variant") or [""])[0] == ex,
         "a PS4 package's extra file, and a build for another firmware: Getting the extra files - never Copying to the PS4",
         (o.get("xbox"), o.get("variant"))),
    ]


P_EXTRAS = [
    ("qUnitSteps", '      more=(st==="promoting" && !/^Opening /.test(msg) && (/^(Fetching|Downloading) /.test(msg) || !arch));',
     "      more=false;"),
    ("qUnitSteps", '      if(more || (it && it.extras && it.extras.length))', "      if(more)"),
]

HUBFIX = PRE + r"""
PHB.items=[{id:"PPSA99247",platform:"PS5",shape:"folder"}];
function H(list,ids){ return hubWork(clone(list),ids,false,[]).map(function(r){ return [r.name,r.pct,r.line]; }); }
/* ONE DOWNLOAD FOR BOTH PS5s: the copy to the PS5 over, the one to PS5 2 at work - and the other way round */
var R=[
 {id:"job-9",name:"RetroArch",kind:"fetch",lane:"fetch",console:"",state:"playable",pct:100,
  fetch:{id:"PPSA99169",platform:"PS5",then:[{what:"deliver",body:{console:"ps5"}},{what:"deliver",body:{console:"ps5-1"}}],then_done:true,then_at:2},
  phb:{item:"PPSA99169",platform:"PS5",targets:["ps5","ps5-1"],outcome:"delivered",
       steps:[{k:"download",state:"done"},{k:"unpack",state:"done"},{k:"deliver",console:"ps5",state:"done",child:"job-10"},
              {k:"deliver",console:"ps5-1",state:"done",child:"job-11"}]}},
 {id:"job-10",name:"RetroArch",kind:"backup",lane:"mount",console:"ps5",drive:"ext0",state:"playable",pct:100},
 {id:"job-11",name:"RetroArch",kind:"backup",lane:"mount",console:"ps5-1",drive:"ext1",state:"transferring",pct:40,done:4e8,total:1e9}];
OUT.scope=[H(R,["ps5"]), H(R,["ps5-1"])];
var R2=clone(R); R2[1].state="transferring"; R2[1].pct=40; R2[1].done=4e8; R2[1].total=1e9; R2[2].state="playable"; R2[2].pct=100;
OUT.scope2=[H(R2,["ps5"]), H(R2,["ps5-1"])];
/* ...and while the download still hands itself over to PS5 2, the PS5's copy at work: PS5 2's Hub says the download's own row */
var R3=clone(R2).slice(0,2); R3[0].state="promoting"; R3[0].pct=99; R3[0].phb.outcome=""; R3[0].phb.steps.pop();
R3[0].phb.steps[2].state="queued";
OUT.scope3=[H(R3,["ps5"]), H(R3,["ps5-1"])];
/* ONE HOMEBREW PRESSED ON A PC, over its life: the Hub's figure is the drawer's and the ring's */
function F(st,pct,steps,msg,at){ return {id:"job-30",name:"PSFlyCast",kind:"fetch",lane:"fetch",console:"",state:st,pct:pct,msg:msg,
  fetch:{id:"PPSA99247",platform:"PS5",then:[{what:"deliver",body:{console:"ps5"}}],then_at:at||0},
  phb:{item:"PPSA99247",platform:"PS5",targets:["ps5"],steps:steps,outcome:st==="playable"?"delivered":""}}; }
var D2=[{k:"download",state:"done"},{k:"unpack",state:"done"}];
var LIFE=[[F("transferring",30,[],"Downloading 3 MB / 10 MB")],[F("promoting",99,[],"Opening PSFlyCast.zip")],
          [F("promoting",99,D2,"Downloaded - delivering it to PS5",1)],
          [F("playable",100,D2.concat([{k:"deliver",console:"ps5",state:"queued",child:"job-31"}]),"x",1),
           {id:"job-31",name:"PSFlyCast",kind:"backup",lane:"mount",console:"ps5",drive:"ext0",state:"transferring",pct:10}]];
OUT.life=LIFE.map(function(list){ var u=qUnits(clone(list)), v=qUnitView(u[u.length-1]), h=hubWork(clone(list),["ps5"],false,[]);
  return [v.pct, h[0]?h[0].pct:null]; });
"""


def judge_hubfix(o, en):
    sc, sc2, life = o.get("scope") or [[], []], o.get("scope2") or [[], []], o.get("life") or []
    sc3 = o.get("scope3") or [[], []]

    def one(rows):
        return (len(rows) == 1 and rows[0][:2] == ["RetroArch", 80] and en["hub_st_transfer"] in rows[0][2]
                and "400 MB" in rows[0][2])
    return [
        (sc[0] == [] and one(sc[1]),
         "one download for both PS5s: the PS5's Hub lists nothing once its copy is over; PS5 2's lists its own copy - its bytes, "
         "and the figure of what is its own (80%)", sc),
        (one(sc2[0]) and sc2[1] == [], "...and the other way round", sc2),
        (one(sc3[0]) and sc3[1] == [["RetroArch", 67, en["hub_st_finish"]]],
         "...and while the download still hands itself over to PS5 2: PS5 2's Hub says the download's own row (67% of what is "
         "its own), never the PS5's copy", sc3),
        (len(life) == 4 and all(x[0] == x[1] for x in life) and all(life[i][1] <= life[i + 1][1] for i in range(3)),
         "one homebrew over its life: the Hub's figure is the drawer's and the ring's at every moment - never back when the copy "
         "joins (it read 30%, 99%, 99%, 70%)", life),
    ]


P_HUBFIX = [
    ("hubWork", "tk:own?v.face:hubUnitFace(u,v,ids)", "tk:v.face"),
    ("hubUnitFace", "  if(c.indexOf(v.face)>=0) return v.face;\n", "  return v.face;\n"),
    ("hubUnitPct", "  if(!ids || v.done) return v.pct;\n", "  return v.pct;\n"),
    ("hubWork", "if(x.v.segs.length>1 && r.pct!==null", "if(x.u.members.length>1 && r.pct!==null"),
]

STARTQ = PRE + r"""
var T4=[{id:"job-1",name:"Astro Bot",kind:"base",lane:"install",console:"ps5",state:"transferring",pct:45},
        {id:"peer:casita:job-31",name:"Riptide GP2",kind:"base",lane:"install",console:"ps5",state:"held",pct:0,msg:"Held",
         remote:true,pc:{id:"casita",name:"Casita"}}];
dock(); state.serverTasks=clone(T4); renderQueue();
OUT.remote=[DOM["#startQueue"].style.display, DOM["#startQueue"]._text];
var T5=clone(T4); T5.push({id:"job-2",name:"Riptide GP2",kind:"base",lane:"install",console:"ps5",state:"held",pct:0,msg:"Held"});
dock(); state.serverTasks=T5; renderQueue();
OUT.mine=[DOM["#startQueue"].style.display, DOM["#startQueue"]._text];
"""


def judge_startq(o, en):
    return [
        (o.get("remote") == ["", en["ui_start_queue"] + " (1)"],
         "another PC's held row counts in Start queue: the press is handed to that PC (/api/queue/start's house_start), "
         "so the number is what one press starts - with only another PC holding rows, the button is there",
         o.get("remote")),
        (o.get("mine") == ["", en["ui_start_queue"] + " (2)"], "...beside this PC's own held row", o.get("mine")),
    ]


P_STARTQ = [("renderQueue", "x.state===\"held\"&&!x.waits;", "x.state===\"held\"&&!x.waits&&!x.remote;")]

WIFI = PRE + r"""
function seg(id){ var b=part(id,".bar"); return b?b.children.map(function(c){ return c.className; }):null; }
function tip(id){ return part(id,".st").getAttribute("data-tip"); }
/* A ROW WHOSE LINK DROPPED, waiting to pick it up again - its sentence with its key (run_said); the key in a stand-in
   translation, so the reader's language shows */
EN.q_run_pull_again="[xx] {pct}% / {s} s";
var M="The connection dropped at 40% - picking it up again in 10 s\u2026";
var R={id:"g7",name:"G",kind:"backup",lane:"mount",console:"ps5",drive:"ext0",state:"transferring",pct:40,msg:M,
       run_said:{say:"q_run_pull_again",args:{pct:"40",s:"10"},msg:M}};
dock(); state.serverTasks=[clone(R)]; renderQueue();
OUT.recon=[txt("g7",".stx"), seg("g7"), tip("g7")];
/* ...a later word of the PC ends it: copying again, the light back */
var R2=clone(R); R2.msg="Picking up at 40%\u2026"; state.serverTasks=[R2]; renderQueue(); await advance(400);
OUT.on=[txt("g7",".stx"), seg("g7"), tip("g7")];
/* a homebrew backup (a download and the copy it handed over): the sentence first, then the steps */
var U=clone(T).slice(0,2); U[1].state="transferring"; U[1].pct=40; U[1].msg=M;
U[1].run_said={say:"q_run_pull_again",args:{pct:"40",s:"10"},msg:M};
dock(); state.serverTasks=U; renderQueue();
OUT.unit=[txt("job-3",".stx"), tip("job-3"), seg("job-3")];
/* a copy from another PC */
var CM="The connection to Casita dropped - picking it up again in 5 s\u2026";
dock(); state.serverTasks=[{id:"c2",name:"G",lane:"pc-copy",console:"",state:"transferring",pct:20,msg:CM,
                            run_said:{say:"q_run_copy_again",args:{pc:"Casita",s:"5"},msg:CM}}]; renderQueue();
OUT.copy=[txt("c2",".stx"), tip("c2")];
/* LOST TOUCH: its own few words */
dock(); state.serverTasks=[{id:"g9",name:"G",kind:"backup",lane:"mount",console:"ps5",drive:"ext0",state:"error",pct:62,
                            fail_reason:"transfer_lost",msg:"x"}]; renderQueue();
OUT.lost=txt("g9",".stx");
/* A CANCEL THE CONSOLE DID NOT HEAR: its warning in the middle (a stand-in translation again) - one it heard keeps where it went */
EN.q_cancel_not_heard="[xx] {console} may still finish it";
var XM="Canceled here - the PS5 did not answer, so it may still finish this download";
var X={id:"g8",name:"G",kind:"backup",lane:"mount",console:"ps5",drive:"ext0",state:"canceled",pct:30,msg:XM,
       err_said:{say:"q_cancel_not_heard",args:{console:"PS5"},msg:XM}};
dock(); state.serverTasks=[clone(X)]; renderQueue();
OUT.cx=[txt("g8",".qmid .qo"), part("g8",".qmid").className, txt("g8",".stx")];
var X2=clone(X); X2.msg="Canceled - the console was asked to stop the download"; delete X2.err_said;
dock(); state.serverTasks=[X2]; renderQueue();
OUT.cxHeard=txt("g8",".qmid .qo");
/* ANOTHER PC'S ROW whose console could not reach that PC: said with its name - this PC's own row as it is */
var RM="The PS5 could not reach this PC for the file. Settings \u203a Troubleshooting \u203a Check now shows why";
var RR={id:"peer:casita:job-40",name:"G",kind:"backup",lane:"mount",console:"ps5",state:"error",pct:0,fail_reason:"road_closed",
        msg:RM,err_said:{say:"q_err_fetch_road",args:{console:"PS5"},msg:RM},remote:true,pc:{id:"casita",name:"Casita"}};
dock(); state.serverTasks=[clone(RR)]; renderQueue();
OUT.road=[txt("peer:casita:job-40",".qmid .qo"), part("peer:casita:job-40",".qmid .qpc")._text];
var FM="The PS5 could not reach this PC for the file - Windows Firewall here blocks it on this Public network.";
var RF=clone(RR); RF.msg=FM; RF.err_said={say:"q_err_fetch_fw",args:{console:"PS5",profile:"Public",profile_key:"diag_net_public"},msg:FM};
dock(); state.serverTasks=[RF]; renderQueue();
OUT.fw=txt("peer:casita:job-40",".qmid .qo");
var RL=clone(RR); RL.id="job-41"; delete RL.remote; delete RL.pc;
dock(); state.serverTasks=[RL]; renderQueue();
OUT.mine=txt("job-41",".qmid .qo");
"""


def judge_wifi(o, en):
    def live(w):
        return '<span class="qlb">%s</span><span class="qdots" aria-hidden="true"><i>.</i><i>.</i><i>.</i></span>' % w
    rec, on, unit, cp = o.get("recon") or [], o.get("on") or [], o.get("unit") or [], o.get("copy") or []
    cx = o.get("cx") or []
    road = o.get("road") or []
    pcw = en["q_err_fetch_road_pc"].replace("{console}", "PS5").replace("{pc}", "Casita")
    fww = (en["q_err_fetch_fw_pc"].replace("{console}", "PS5").replace("{pc}", "Casita")
           .replace("{profile}", en["diag_net_public"]))
    mine = en["q_err_fetch_road"].replace("{console}", "PS5")
    copy_said = en["q_run_copy_again"].replace("{pc}", "Casita").replace("{s}", "5")
    return [
        (rec[:1] == [live(en["q_doing_reconnect"])],
         "a dropped link: the row says Reconnecting under the bar (it read \"Copying to the PS5\", the light running)", rec[:1]),
        (rec[1:2] == [["qsg"]], "...and no light runs over its segment while the link is down", rec[1:2]),
        (rec[2:3] == ["[xx] 40% / 10 s"], "...and its tip is the PC's whole sentence, in the reader's language (its key)",
         rec[2:3]),
        (on[:1] == [live(en["q_doing_deliver"].replace("{console}", "PS5 (13.60)"))] and on[1:2] == [["qsg now"]]
         and not (on[2:3] or [None])[0],
         "...a later word of the PC ends it: copying again, the light back, no sentence left behind", on),
        (unit[:1] == [live(en["q_doing_reconnect"])] and str((unit[1:2] or [""])[0] or "").startswith("[xx] 40% / 10 s \u2014 ")
         and len(str((unit[1:2] or [""])[0] or "")) > len("[xx] 40% / 10 s \u2014 ") and "qsg now" not in (unit[2:3] or [[]])[0],
         "...a homebrew backup's row too: Reconnecting, the sentence before its steps in the tip, no light", unit),
        (cp == [live(en["q_doing_reconnect"]), copy_said], "...and a copy from another PC (its sentence names that PC)", cp),
        (o.get("lost") == en["q_end_failed"].replace("{why}", en["hub_why_lost"]),
         "a pull that lost touch ends \"Failed: Lost touch\" - beside a sentence that says the console may still be at it, "
         "\"Stopped moving\" said the opposite", o.get("lost")),
        (cx[:3] == ["[xx] PS5 may still finish it", "qmid", en["msg_q_state_canceled"]],
         "a cancel the console did not hear: its warning is the middle's (the backup may still arrive) - in the reader's "
         "language, not in red, the label Canceled", cx),
        (o.get("cxHeard") == "PS5 (13.60) \u00b7 drive ext0", "...one it heard keeps where it was going", o.get("cxHeard")),
        (road == [pcw, en["q_on_pc"].replace("{pc}", "Casita")],
         "another PC's row whose console could not reach that PC names it - \"this PC\" and Check now were the reader's",
         road),
        (o.get("fw") == fww, "...the firewall's sentence too, its network's word from its key", o.get("fw")),
        (o.get("mine") == mine, "...and this PC's own row says \"this PC\", as it did", o.get("mine")),
    ]


P_WIFI = [
    ("qTaskDoing", '  if(qRunSaid(tk)) return t("q_doing_reconnect");\n', ""),
    ("renderQueue", " && !sg.indet && !qRunSaid(tk))?\" now\":\"\");", " && !sg.indet)?\" now\":\"\");"),
    ("renderQueue", "stp=stw?(stw+(stu?\" \\u2014 \"+stu:\"\")):", "stp=false?0:"),
    ("qRunSaid", "&&rs.msg&&rs.msg===tk.msg)", "&&rs.msg)"),
    ("qUnitMid", '  if(f.state==="canceled" && phbErrSaid(f)) return {text:phbErrSaid(f), bad:false};\n', ""),
    ("hubWhy", '  if(r==="transfer_lost") return t("hub_why_lost");\n', ""),
    ("phbErrSaid", "  if(pk){\n", "  if(false){\n"),
]


def house_words(pg):
    """errText and the Start queue button, run from the page: another PC of the house that did not answer (house_verb's
    codes, house_start's `missed`), in the reader's words - a stand-in translation of each key."""
    src = pg.html if hasattr(pg, "html") else ""
    i = src.find('$("#startQueue").onclick=function(e){')
    j = src.find("\n};\n", i) if i >= 0 else -1
    onclick = src[i:j + 3] if i >= 0 and j > i else ""
    body = (
        "var ERRF=(function(){\n" + pg.var("ERR_KEY") + "\n" + pg.var("ERR_CODE_KEY") + "\n" + pg.fn("errText") +
        "\nreturn errText; })();\n"
        "EN.q_err_pc_unreachable='[xx] {pc} unreachable'; EN.q_err_unknown_pc='[xx] unknown'; EN.q_err_bad_row='[xx] bad';\n"
        "EN.q_err_start_missed='[xx] {pc} not started';\n"
        "OUT.err=[ERRF({ok:false,error:'pc_unreachable',pc:{id:'casita',name:'Casita'},message:'Casita did not answer, so nothing was changed there.'},'f'),\n"
        "         ERRF({ok:false,error:'unknown_pc',pc:{id:'x'},message:'That row is from a PC this one does not know, so nothing was changed.'},'f'),\n"
        "         ERRF({ok:false,error:'bad_row',message:'That is not a row of the Queue, so nothing was changed.'},'f'),\n"
        "         ERRF({ok:false,error:'wrong_console',detail:'That is the PS5 build.'},'f')];\n"
        "DOM['#startQueue']=new FakeEl('button','');\n" + onclick + "\n"
        "NET=function(){ return {ok:true,started:1,missed:['Casita'],message:'Casita did not answer, so what is held there was not started.'}; };\n"
        "TOASTS=[]; DOM['#startQueue'].onclick({stopPropagation:function(){}}); await advance(50);\n"
        "OUT.start=TOASTS;\n")
    return L.case(pg, body)


def check_house_words(page, html):
    def judge(o):
        e, st = o.get("err") or [], o.get("start") or []
        return [
            (e[:3] == ["[xx] Casita unreachable", "[xx] unknown", "[xx] bad"],
             "another PC's X or Retry that PC did not answer (or a row nobody knows) is said in the reader's words, by "
             "that PC's name - the PC's own sentence was English", e[:3]),
            (e[3:4] == ["That is the PS5 build."], "...and every other refusal is said as before", e[3:4]),
            (["[xx] Casita not started", "err"] in st and any(x[1] == "ok" for x in st),
             "a Start queue that another PC did not answer names it in the reader's words, beside what was started", st),
        ]
    o = house_words(page)
    if o.get("__error"):
        ok(False, "the house's words: the case runs", o["__error"])
        return
    for g, w, y in judge(o):
        ok(g, "the house's words: " + w, y)
    edits = [("errText", "    if(hk && (hk!==\"q_err_pc_unreachable\" || (r.pc&&r.pc.name))) return", "    if(false) return"),
             (None, "toast((r.missed&&r.missed.length)?tsub(\"q_err_start_missed\",{pc:r.missed.join(\", \")}):String(r.message),\"err\");",
              "toast(String(r.message),\"err\");")]
    for fn, old, new in edits:
        if fn:
            bad = L.perturb(html, page, fn, old, new)
        else:
            ok(html.count(old) == 1, "the perturbation for the Start queue button still matches its text", html.count(old))
            bad = L.Page(html.replace(old, new, 1)) if html.count(old) == 1 else None
        if bad is None:
            continue
        o2 = house_words(bad)
        red = [w for g, w, _y in judge(o2) if not g] if not o2.get("__error") else ["it crashes"]
        if VERBOSE:
            print("    PERTURBED %s: %s -> %s" % (fn or "the Start queue button", old[:60], "; ".join(red)[:200] or "NOTHING"))
        ok(bool(red), "the house's words: the case notices when the fix in %s is taken out" % (fn or "the Start queue button"))


KEEP = PRE + r"""
NET=function(){ return {ok:true}; };
/* TWO PRESSES ON ONE COPY (PS5SX3), the copy at 40% - the older press reached only some of its consoles */
var SX=clone(T).slice(2,5); SX[2].phb.outcome="partial";
dock(); state.serverTasks=qKeep([],clone(SX)); renderQueue();
var r0=row("job-5"), x0=r0.querySelector(".qcancel");
function look(){ var b=part("job-5",".bar"), rb=part("job-5",".qretry");
  return [DOM["#dockbody"].children.map(function(r){ return r.getAttribute("data-qid"); }), txt("job-5",".pctx"), txt("job-5",".qn .k"),
          b?b.children.length:null, qSummary(state.serverTasks).pct, rb?rb.style.display:null]; }
OUT.before=look();
/* "Clear finished": the PC lists the copy alone */
state.serverTasks=qKeep(state.serverTasks,clone(SX).filter(function(x){ return x.id==="job-6"; })); renderQueue();
OUT.after=look().concat([row("job-5")===r0, part("job-5",".qcancel")===x0, DOM["#dockbody"].children.length]);
/* ...and it goes on in the same row */
var nx=clone(SX).filter(function(x){ return x.id==="job-6"; }); nx[0].pct=80;
state.serverTasks=qKeep(state.serverTasks,nx); renderQueue();
OUT.on=[DOM["#dockbody"].children.map(function(r){ return r.getAttribute("data-qid"); }), txt("job-5",".pctx")];
/* its X asks nothing of the downloads the PC no longer lists */
FETCHES=[]; var xb=part("job-5",".qcancel")||part("job-6",".qcancel"); if(xb) xb.onclick(); await advance(2500); OUT.x=posts();
/* once the copy is off the list too, nothing of it is kept */
OUT.gone=qKeep(state.serverTasks,[]).length;
/* nothing is kept for another PC's rows (pollQueue passes none when the PC changed), nor for a download that was not over */
OUT.other=qKeep([],[clone(SX)[1]]).length;
var Z=clone(SX).slice(0,2); Z[0].state="transferring";
OUT.live=qKeep(Z,[clone(SX)[1]]).map(function(x){ return x.id; });
"""


def judge_keep(o):
    b, a = o.get("before") or [], o.get("after") or []
    return [
        (b == [["job-5"], "70%", "Download", 2, 70, ""],
         "two presses on one copy: one row, 70%, two segments, a Retry - its kind line says Download, never the PC's lane "
         "word \"fetch\" (drawn as FETCH)", b),
        (a[:5] == b[:5] and a[6:9] == [True, True, 1],
         "\"Clear finished\" takes the finished downloads off the PC's list: the item keeps its row, its X, its key, its kind, its "
         "segments and its 70% (it was made again from the copy alone, at 40%)", a),
        (a[5:6] == ["none"], "...and offers no Retry of a download the PC no longer lists", a[5:6]),
        (o.get("on") == [["job-5"], "90%"], "...and goes on in that row as the copy moves", o.get("on")),
        (o.get("x") == ["POST /api/queue/job-6/cancel", "POST /api/queue/job-6/dismiss"],
         "...its X stops the copy and takes it off - nothing is asked of the downloads that are gone", o.get("x")),
        (o.get("gone") == 0 and o.get("other") == 1 and o.get("live") == ["job-6"],
         "nothing is kept once the copy is gone too, for another PC's rows, or for a download that was not over",
         [o.get("gone"), o.get("other"), o.get("live")]),
    ]


P_KEEP = [
    ("qKeep", "    out.splice(at,0,g);\n", ""),
    ("cancelUnit", "    if(tk.ghost) return;\n", ""),
    ("qWantsRetry", "  if(tk.ghost) return false;\n", ""),
    ("qKeep", " || !qIsFetch(p) || !qTerminal(p) ||", " || !qIsFetch(p) ||"),
]

# THE WIRING THAT NODE CANNOT RUN: pollQueue (the harness stubs it) hands every answer of the queue to qKeep - with the rows this
# page drew from last only when they came from the same PC - and asks for the catalogue where the queue's plan wants it.
WIRING = [
    ("qKeep((state.qBase===base)?state.serverTasks:[],r.tasks||[])", "pollQueue keeps a cleared download beside its copy (qKeep), "
     "and only beside rows of the same PC"),
    ("state.qBase=base;", "...and remembers which PC the rows came from"),
    ("if(qCatWanted(state.serverTasks)){", "...and reads the catalogue for the queue where its plan wants it (qCatWanted)"),
    ("sendCatalogue().then(function(items){ if(items && items.length){ Q_CAT=items; renderQueue(); } }",
     "...into the queue's own copy, and draws the queue again with it"),
]


def judge_wiring(page):
    src = page.fn("pollQueue") or ""
    return [(w in src, what, "pollQueue: %r not found" % w[:70]) for w, what in WIRING]


def check_wiring(page, html):
    for good, what, why in judge_wiring(page):
        ok(good, "the wiring: " + what, why)
    src = page.fn("pollQueue") or ""
    for w, _what in WIRING:
        if src.count(w) != 1:
            continue
        bad = L.Page(html.replace(src, src.replace(w, "0", 1), 1))
        red = [x for g, x, _y in judge_wiring(bad) if not g]
        if VERBOSE:
            print("    PERTURBED pollQueue: %s -> %s" % (w[:60], "; ".join(red)[:200] or "NOTHING"))
        ok(bool(red), "the wiring: noticed when %r is taken out of pollQueue" % w[:60])


def run_node(page, html, en):
    L.check("units", page, html, UNITS, lambda o: judge_units(o, en), P_UNITS)
    L.check("the bar", page, html, BAR, lambda o: judge_bar(o, en), P_BAR)
    L.check("the word", page, html, WORDS, lambda o: judge_words(o, en), P_WORDS)
    L.check("the fade", page, html, FADE, lambda o: judge_fade(o, en), P_FADE)
    L.check("the middle", page, html, MIDDLE, lambda o: judge_middle(o, en), P_MIDDLE)
    L.check("X and Retry", page, html, BUTTONS, judge_buttons, P_BUTTONS)
    # (the Hub's own functions as well: test_hub's case lifts them)
    H.check("the Hub", page, html, HUBW, lambda o: judge_hub(o, en), P_HUB)
    # the cases around the rules
    L.check("a later step", page, html, RESTART, lambda o: judge_restart(o, en), P_RESTART)
    L.check("never back", page, html, BACK, lambda o: judge_back(o, en), P_BACK)
    L.check("what is no progress", page, html, SKIPS, judge_skips, P_SKIPS)
    L.check("the extra files", page, html, EXTRAS, lambda o: judge_extras(o, en), P_EXTRAS)
    H.check("the Hub, per console", page, html, HUBFIX, lambda o: judge_hubfix(o, en), P_HUBFIX)
    L.check("Start queue", page, html, STARTQ, lambda o: judge_startq(o, en), P_STARTQ)
    L.check("Clear finished", page, html, KEEP, judge_keep, P_KEEP)
    check_wiring(page, html)
    # the Wi-Fi words
    L.check("the Wi-Fi words", page, html, WIFI, lambda o: judge_wifi(o, en), P_WIFI)
    check_house_words(page, html)


# =================================================================================================
# 2. THE LOOK, MEASURED
# =================================================================================================
def fixture():
    """A queue of every kind of row, as a house of two PS5s and a PS4 would have it."""
    fleet = [{"id": "ps5", "name": "PS5", "platform": "ps5", "ip": "10.0.0.80", "online": True, "fw": "13.60"},
             {"id": "ps5-1", "name": "PS5 2", "platform": "ps5", "ip": "10.0.0.102", "online": True, "fw": "14.42"},
             {"id": "ps4", "name": "PS4", "platform": "ps4", "ip": "10.0.0.91", "online": False, "fw": "13.52"}]

    def fetch(i, name, item, state, steps, outcome="", targets=("ps5",), then=None, **kw):
        t = {"id": i, "name": name, "kind": "fetch", "lane": "fetch", "console": "", "state": state,
             "pct": kw.pop("pct", 100 if state == "playable" else 40), "msg": kw.pop("msg", "x"),
             "fetch": {"id": item, "platform": "PS5", "then": then if then is not None else
                       [{"what": "deliver", "body": {"console": c}} for c in targets]},
             "phb": {"item": item, "platform": "PS5", "targets": list(targets), "outcome": outcome, "steps": steps}}
        t["phb"].update(kw.pop("phb", {}))
        t.update(kw)
        return t

    def copy(i, name, con, state, pct, drive="ext0", **kw):
        t = {"id": i, "name": name, "kind": "backup", "lane": "mount", "console": con, "drive": drive, "state": state,
             "pct": pct, "msg": "x"}
        t.update(kw)
        return t
    D, U = {"k": "download", "state": "done"}, {"k": "unpack", "state": "done"}
    tasks = [
        fetch("job-1", "WebKit autoloader installer", "webkit-autoloader-installer", "playable",
              [D, {"k": "deliver", "console": "ps5", "state": "done"}, {"k": "note", "console": "ps5", "state": "done"},
               {"k": "run", "console": "ps5", "state": "done"}], "delivered"),
        fetch("job-2", "PSFlyCast", "PPSA99247", "playable",
              [D, U, {"k": "deliver", "console": "ps5", "state": "queued", "child": "job-3"},
               {"k": "note", "console": "ps5", "state": "todo"}], "delivered"),
        copy("job-3", "PSFlyCast", "ps5", "queued", 0),
        fetch("job-4", "PSBox Cloud Gaming", "PPSA99300", "playable",
              [D, U, {"k": "deliver", "console": "ps5", "state": "queued", "child": "job-5"},
               {"k": "note", "console": "ps5", "state": "todo"}], "delivered"),
        copy("job-5", "PSBox Cloud Gaming", "ps5", "transferring", 35),
        fetch("job-6", "PS5 Linux loader", "ps5-linux-loader", "playable",
              [D, {"k": "deliver", "console": "ps5", "state": "done"}, {"k": "note", "console": "ps5", "state": "done"}],
              "delivered", phb={"next": "restart"}),
        fetch("job-7", "PC5", "pc5", "playable",
              [{"k": "download", "state": "skipped"}, {"k": "deliver", "console": "ps5-1", "state": "queued", "child": "job-8"},
               {"k": "note", "console": "ps5-1", "state": "todo"}], "delivered", targets=("ps5-1",)),
        copy("job-8", "PC5", "ps5-1", "transferring", 77, drive="usb0"),
        {"id": "job-9", "name": "Marvel's Spider-Man 2 Digital Deluxe Edition with a very long name indeed", "kind": "base",
         "lane": "install", "console": "ps5-1", "state": "promoting", "pct": 93, "msg": "x"},
        {"id": "job-10", "name": "Riptide GP2", "kind": "base", "lane": "install", "console": "ps5", "state": "error", "pct": 12,
         "fail_reason": "console_unreachable",
         "msg": "The console stopped answering while the package was on its way - wake it and press Retry to send it again"},
        fetch("job-11", "Mupen64Plus PS5", "mupen64plus-ps5", "promoting", [], msg="Opening Mupen64PlusPS5.zip", pct=99),
        fetch("job-12", "ShadowMountPlus", "shadowmountplus", "transferring", [], pct=42, targets=("ps5", "ps5-1")),
        {"id": "owed-1a2b", "name": "Kstuff-NG", "kind": "fetch", "lane": "fetch", "console": "", "state": "held", "pct": 0,
         "waits": "console-off", "msg": "It goes to the PS4 by itself when it is on", "say": "q_owed_off",
         "args": {"console": "PS4"}, "fetch": {"id": "kstuff", "platform": "PS4", "mode": "update"},
         "phb": {"item": "kstuff", "platform": "PS4", "targets": ["ps4"], "steps": [D], "outcome": ""}},
        fetch("job-13", "RetroArch", "PPSA99169", "playable",
              [D, U, {"k": "deliver", "console": "ps5", "state": "done"},
               {"k": "deliver", "console": "ps4", "state": "skipped", "why": "console-not-answering"}],
              "partial", targets=("ps5", "ps4"), phb={"next": "console-off"}),
        fetch("peer:casita:job-2", "PS5SX3", "ps5sx3", "playable",
              [D, {"k": "deliver", "console": "ps5", "state": "queued", "child": "peer:casita:job-3"},
               {"k": "note", "console": "ps5", "state": "todo"}], "delivered", remote=True, pc={"id": "casita", "name": "Casita"}),
        copy("peer:casita:job-3", "PS5SX3", "ps5", "transferring", 18, remote=True, pc={"id": "casita", "name": "Casita"}),
        # (another PC's game that waits for its console: the PC's name beside its name, its sentence on the wide line under it)
        {"id": "peer:casita:job-31", "name": "Riptide GP2", "kind": "base", "lane": "install", "console": "ps5", "state": "held",
         "pct": 0, "fail_reason": "console_offline", "remote": True, "pc": {"id": "casita", "name": "Casita"},
         "msg": "The PS5 was not answering - it starts by itself when the console is on again with PKG MUTANT SHOP loaded"}]
    return {"fleet": fleet, "tasks": tasks}


# the rows the drawer draws, newest first, and how many segments each bar has
WANT_ROWS = ["peer:casita:job-31", "peer:casita:job-2", "job-13", "owed-1a2b", "job-12", "job-11", "job-10", "job-9", "job-7",
             "job-6", "job-4", "job-2", "job-1"]
WANT_SEGS = {"job-1": 2, "job-2": 3, "job-4": 3, "job-6": 2, "job-7": 1, "job-9": 1, "job-10": 1, "job-11": 3, "job-12": 3,
             "job-13": 4, "peer:casita:job-2": 2}

SETUP = r"""(async function(){
  window.__err="";
  window.addEventListener("error",function(e){ window.__err+=String(e.message||e)+" | "; });
  var FX=__FX__;
  function clone(x){ return JSON.parse(JSON.stringify(x)); }
  window.api=function(p){ p=String(p); return Promise.resolve(p.indexOf("/api/queue")===0?{tasks:clone(FX.tasks)}:{}); };
  window.apiAt=function(b,p){ return window.api(p); };
  API="http://pc:8710"; state.onConsole=false;
  state.consoles=clone(FX.fleet); state.consoleById={}; state.consoles.forEach(function(c){ state.consoleById[c.id]=c; });
  PHB.items=[{id:"PPSA99247",platform:"PS5",shape:"folder"},{id:"PPSA99300",platform:"PS5",shape:"folder"},
             {id:"PPSA99169",platform:"PS5",shape:"folder"},{id:"mupen64plus-ps5",platform:"PS5",shape:"zip"},
             {id:"shadowmountplus",platform:"PS5",shape:"elf"}];
  state.serverTasks=clone(FX.tasks);
  DOCK_PINNED=true; dockShow(); renderQueue();
  await new Promise(function(r){ setTimeout(r,500); });
  return "ok";
})()"""

MEASURE = r"""(async function(){
  function sleep(ms){ return new Promise(function(r){ setTimeout(r,ms); }); }
  function R(e){ var z=e.getBoundingClientRect(); return {l:z.left,r:z.right,t:z.top,b:z.bottom,w:z.width,h:z.height}; }
  function vis(e){ return !!e && e.offsetParent!==null && getComputedStyle(e).display!=="none"; }
  function M(){
    var b=document.getElementById("dockbody"), cs=getComputedStyle(b), br=R(b), pl=parseFloat(cs.paddingLeft),
        pr=parseFloat(cs.paddingRight), rows=[].slice.call(b.querySelectorAll(".qrow")), bad=[], mids=[], bars=[], segs={};
    var rtl=getComputedStyle(b).direction==="rtl", narrow=false;
    if(br.l<-1 || br.r>innerWidth+1) bad.push(["drawer","outside the screen",br]);
    rows.forEach(function(row){
      var rr=R(row), id=row.getAttribute("data-qid"), cols=[];
      if(rr.l<br.l+pl-1.5 || rr.r>br.r-pr+1.5) bad.push([id,"the row stands outside the drawer",rr,br]);
      [".qn",".qn .t",".qmid",".qnx",".k",".qprog",".bar",".pctx",".st",".qretry",".qcancel"].forEach(function(sel){
        var e=row.querySelector(sel), r;
        if(!vis(e)) return;
        r=R(e);
        if(r.w===0 && r.h===0) return;
        if(r.l<rr.l-1 || r.r>rr.r+1) bad.push([id,sel+" stands outside its row",r,rr]);
      });
      [":scope > .qn",":scope > .qprog",":scope > .qretry",":scope > .qcancel"].forEach(function(sel){
        var e=row.querySelector(sel); if(vis(e)) cols.push([sel.replace(":scope > ",""),R(e)]); });
      cols.sort(function(a,c){ return a[1].l-c[1].l; });
      /* (12 px around the bar's column; the two buttons 6 px apart) */
      for(var i=1;i<cols.length;i++){
        var need=(cols[i][0]===".qprog"||cols[i-1][0]===".qprog"||cols[i][0]===".qn"||cols[i-1][0]===".qn")?10:4.5;
        if(cols[i][1].l-cols[i-1][1].r<need)
          bad.push([id,"no room between "+cols[i-1][0]+" and "+cols[i][0],cols[i-1][1].r,cols[i][1].l]);
      }
      var t=row.querySelector(".qn .t"), m=row.querySelector(".qmid");
      if(vis(t) && vis(m)){
        var tr=R(t), mr=R(m);
        if(mr.t>=tr.b-1) narrow=true;
        else if(rtl ? (tr.l-mr.r<6) : (mr.l-tr.r<6)) bad.push([id,"the middle stands over the name",tr,mr]);
        /* (another PC's row that waits, and has no bar, as well: its middle where every other row's stands) */
        if(mr.t<tr.b-1) mids.push([rtl?mr.r:mr.l, vis(row.querySelector(".qretry"))]);
      }
      /* NO TWO CELLS OF WHAT IT IS STAND OVER EACH OTHER - the name, the middle, what is left to do, the kind (another PC's name
         stood over a waiting row's whole sentence) */
      var cells=[".qn > .t",".qn > .qmid",".qn > .qnx",".qn > .k"].map(function(sel){
        var e=row.querySelector(sel); if(!vis(e)) return null; var r=R(e); return (r.w>0 && r.h>0)?[sel,r]:null; })
        .filter(function(x){ return !!x; });
      for(var ca=0;ca<cells.length;ca++) for(var cb=ca+1;cb<cells.length;cb++){
        var p=cells[ca][1], q=cells[cb][1];
        if(Math.min(p.r,q.r)-Math.max(p.l,q.l)>1 && Math.min(p.b,q.b)-Math.max(p.t,q.t)>1)
          bad.push([id,cells[ca][0]+" and "+cells[cb][0]+" stand over each other",p,q]);
      }
      var px=row.querySelector(".pctx");
      if(vis(px) && px.scrollWidth>px.clientWidth+1) bad.push([id,"its percent is cut",px.scrollWidth,px.clientWidth]);
      var bar=row.querySelector(".bar");
      if(vis(bar)){ bars.push(Math.round(R(bar).w)); segs[id]=bar.children.length; }
      [".qn .t",".qmid .qo",".st",".qnx"].forEach(function(sel){
        var e=row.querySelector(sel); if(vis(e) && e.scrollWidth>e.clientWidth+1 && getComputedStyle(e).overflow!=="hidden")
          bad.push([id,sel+" spills out of its box",e.scrollWidth,e.clientWidth]); });
    });
    return {lang:pmsLang, n:rows.length, ids:rows.map(function(r){ return r.getAttribute("data-qid"); }), segs:segs,
            over:b.scrollWidth-b.clientWidth, doc:document.documentElement.scrollWidth-innerWidth, bad:bad.slice(0,8),
            mids:mids, bars:bars, narrow:narrow, pmob:document.documentElement.classList.contains("pmob"), rtl:rtl,
            open:document.getElementById("dock").classList.contains("open"), vw:innerWidth};
  }
  var LANGS=__LANGS__, res=[];
  for(var i=0;i<LANGS.length;i++){
    await new Promise(function(r){ setLang(LANGS[i]); var n=0; (function w(){ if(pmsLang===LANGS[i]||n++>60) return r(); setTimeout(w,100); })(); });
    renderQueue(); await sleep(260);
    res.push(M());
  }
  /* (back to English for the screenshot, and the next scene starts in English as every scene expects) */
  await new Promise(function(r){ setLang("en"); setTimeout(r,300); });
  try{ localStorage.removeItem("pms_lang"); }catch(e){}
  /* A NEW STEP WHOSE WORD TAKES TWO LINES MOVES NOTHING: a download that becomes "Copying to the PS5 2 (14.42)" keeps its row's
     height (it grew by a line at the swap, and every row under it jumped) */
  var jump=null, api0=window.api;
  try{
    var T0=state.serverTasks, jr=document.querySelector('[data-qid="job-12"]');
    if(jr){
      var h0=R(jr).h, w0=jr.querySelector(".stx").textContent;
      state.serverTasks=T0.map(function(x){
        if(x.id!=="job-12") return x;
        var y=JSON.parse(JSON.stringify(x)); y.state="promoting"; y.pct=99; y.msg="x"; y.fetch.then_at=2;
        y.phb.steps=[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"done"}]; return y; });
      /* (the page's own polls meanwhile answer with these rows, not the fixture's) */
      window.api=function(p){ p=String(p); return Promise.resolve(p.indexOf("/api/queue")===0?{tasks:JSON.parse(JSON.stringify(state.serverTasks))}:{}); };
      renderQueue(); await sleep(500);
      var sx=jr.querySelector(".stx"), lh=parseFloat(getComputedStyle(jr.querySelector(".st")).lineHeight)||1;
      jump={h0:h0, h1:R(jr).h, w0:w0, w1:sx.textContent, lines:Math.round(R(sx).h/lh)};
      window.api=api0; state.serverTasks=T0; renderQueue(); await sleep(500);
    }
  }catch(e){ jump={err:String(e)}; window.api=api0; }
  return JSON.stringify({res:res, err:window.__err||"", jump:jump});
})()"""

SCENES = (("pc 1366x768", "pc", 1366, 768), ("pc 1280x720", "pc", 1280, 720),
          ("phone 390x844", "phone", 390, 844), ("phone 375x812", "phone", 375, 812),
          ("ps5 1920x1080", "ps5", 1920, 1080), ("ps5 1280x720", "ps5", 1280, 720),
          ("ps4 1920x1080", "ps4", 1920, 1080), ("ps4 1280x720", "ps4", 1280, 720))
PHONES = tuple(n for n, u, _w, _h in SCENES if u == "phone")


def scenes(web, page_name, only=None, langs=None):
    url = "file:///" + os.path.join(web, page_name).replace("\\", "/").replace(" ", "%20")
    fx = json.dumps(fixture())
    out = []
    for n, u, w, h in SCENES:
        if only is not None and n not in only:
            continue
        out.append({"name": n, "ua": H.UA[u], "w": w, "h": h, "mobile": u == "phone", "url": url,
                    "setup": SETUP.replace("__FX__", fx),
                    "measure": MEASURE.replace("__LANGS__", json.dumps(langs or H.ALL_LANGS))})
    return out


def judge_look(rows, only=None, langs=None):
    by = dict((r["name"], r) for r in rows)
    res = []
    if "__error" in by:
        return [(False, "the look runs", by["__error"]["m"])]
    want_langs = langs or H.ALL_LANGS
    for n, u, w, h in SCENES:
        if only is not None and n not in only:
            continue
        m = (by.get(n) or {}).get("m")
        if not isinstance(m, dict) or not isinstance(m.get("res"), list):
            res.append((False, "%s: measured" % n, by.get(n)))
            continue
        rs = m["res"]
        res.append(([x.get("lang") for x in rs] == want_langs, "%s: the drawer measured in every language (%d)" % (n, len(want_langs)),
                    [x.get("lang") for x in rs]))
        res.append((not m.get("err"), "%s: no error on the page" % n, m.get("err")))
        rows_ok = [x["lang"] for x in rs if x.get("ids") != WANT_ROWS or x.get("segs") != WANT_SEGS or not x.get("open")]
        res.append((not rows_ok, "%s: one row per item, newest first, each bar with a segment per step" % n,
                    [(x["lang"], x.get("ids"), x.get("segs")) for x in rs if x["lang"] in rows_ok][:2]))
        side = [(x["lang"], x["over"], x["doc"]) for x in rs if x.get("over", 9) > 1 or x.get("doc", 9) > 1]
        res.append((not side, "%s: nothing in the drawer, or the page, scrolls sideways - in any language" % n, side[:6]))
        bad = [(x["lang"], x["bad"]) for x in rs if x.get("bad")]
        res.append((not bad, "%s: every cell inside its row, the columns side by side with room between them, the percent never "
                             "cut - in any language" % n, bad[:3]))
        phone = u == "phone"
        if phone:
            res.append((all(x.get("pmob") and x.get("narrow") for x in rs),
                        "%s: the phone's shell, with the middle under the name" % n,
                        [(x["lang"], x.get("pmob"), x.get("narrow")) for x in rs if not (x.get("pmob") and x.get("narrow"))][:4]))
        else:
            def spread(x):
                # (rows that offer a Retry are one button narrower on the left: they line up among themselves)
                out = []
                for r in (False, True):
                    v = [m[0] for m in x.get("mids") or [] if m[1] is r]
                    out.append(max(v) - min(v) if v else 0)
                return max(out)
            lined = [(x["lang"], sorted(set(round(m[0]) for m in x.get("mids") or []))) for x in rs
                     if not x.get("mids") or spread(x) > 1.5 or x.get("narrow")]
            res.append((not lined, "%s: three columns - the middle beside the name, lined up from row to row" % n, lined[:4]))
        lo, hi = (90, 118) if (u == "pc" or (w, h) == (1280, 720)) else (90, 152)
        if phone:
            lo, hi = 50, 90
        barw = [(x["lang"], sorted(set(x.get("bars") or []))) for x in rs
                if not x.get("bars") or min(x["bars"]) < lo or max(x["bars"]) > hi]
        res.append((not barw, "%s: a short bar, %d-%d px" % (n, lo, hi), barw[:4]))
        j = m.get("jump") or {}
        res.append((str(j.get("w1") or "").startswith("Copying to the PS5 2") and j.get("h0") is not None
                    and abs(float(j.get("h1") or 0) - float(j.get("h0") or 0)) <= 0.5,
                    "%s: a new step whose word takes two lines keeps its row's height (nothing under it moves)" % n, j))
    return res


# (old, new, the scenes it is about) - each edit made in a staged copy of the page
P_LOOK = [
    # the phone's middle beside the name again (the shell's rule and the narrow window's)
    ([("html.pmob .qrow .qn{display:block}\n", ""), ("  .qrow .qn{display:block}\n", "")], None, PHONES),
    # a long name that is no longer cut with an ellipsis: it spills over the middle (and its column grows to it)
    (".qrow .qn .t{font-weight:700;font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}",
     ".qrow .qn .t{font-weight:700;font-size:12.5px;white-space:nowrap}", ("pc 1366x768",)),
    # a long bar again
    (".qprog{flex:0 0 138px;min-width:0}", ".qprog{flex:0 0 238px;min-width:0}", ("pc 1280x720",)),
    # the columns' margins on the wrong side in a language written right to left
    ('[dir="rtl"] .qrow > .qprog,[dir="rtl"] .qrow > .qx{margin-left:0;margin-right:12px}\n', "", ("ps5 1280x720",)),
    # the X 6 px from the bar whenever the Retry beside it is hidden (a sibling rule a hidden Retry still matches)
    (".qrow > .qretry{margin-right:-6px}\n", ".qrow > .qx + .qx{margin-left:6px}\n", ("pc 1280x720",)),
    # (4.0.4) a waiting row's middle over both lines again: another PC's name stands over its sentence
    (".qrow.qwait .qn > .qmid{grid-row:1}\n", "", ("pc 1366x768",)),
    # (4.0.4) ...and no third column kept for it: "on Casita" at the end of the line, out of the middle column's place
    (".qrow.qwait.qrem .qn{grid-template-columns:minmax(0,1fr) 156px 150px}\n", "", ("pc 1280x720",)),
    # (4.0.4) the step's word with no second line kept for it: the row grows at the swap
    ("line-height:1.3;min-height:2.6em;", "line-height:1.3;", ("pc 1366x768",)),
]


def _edits(old, new):
    return list(old) if isinstance(old, list) else [(old, new)]


def audit_run(web, page_name, chrome, only=None, shots="", langs=None):
    tmp = tempfile.mkdtemp(prefix="pms-queue-audit-")
    try:
        cfg = {"chrome": chrome, "port": H.free_port(), "prof": os.path.join(tmp, "prof"), "out": os.path.join(tmp, "out.json"),
               "scenes": scenes(web, page_name, only, langs), "shots": shots.replace("\\", "/") if shots else ""}
        cf, js = os.path.join(tmp, "cfg.json"), os.path.join(tmp, "audit.mjs")
        io.open(cf, "w", encoding="utf-8").write(json.dumps(cfg))
        io.open(js, "w", encoding="utf-8").write(H.AUDIT_JS)
        r = subprocess.run(["node", js, cf], capture_output=True, encoding="utf-8", errors="replace", timeout=900)
        if not os.path.isfile(cfg["out"]):
            return [{"name": "__error", "m": (r.stderr or r.stdout or "no output")[:800]}]
        return json.load(io.open(cfg["out"], encoding="utf-8"))
    finally:
        if not H.rm_tree(tmp):
            print("test_queue_units: could not remove %s" % tmp)


def run_audit(html):
    chrome = H.chrome_path()
    if not chrome:
        print("test_queue_units: no Chrome or Edge on this PC - the look was not measured")
        return
    t0 = time.time()
    stage, web = H.stage_web()
    try:
        if SHOTS:
            os.makedirs(SHOTS, exist_ok=True)
        rows = audit_run(web, "index.html", chrome, shots=SHOTS)
        for good, what, why in judge_look(rows):
            ok(good, "look: " + what, why)
        for i, (old, new, only) in enumerate(P_LOOK):
            bad = html
            matched = True
            for o1, n1 in _edits(old, new):
                n = bad.count(o1)
                ok(n == 1, "the look's perturbation still matches its text", "%r found %d times" % (o1[:80], n))
                if n != 1:
                    matched = False
                    break
                bad = bad.replace(o1, n1, 1)
            if not matched:
                continue
            name = ".queue-audit-%d-%d.html" % (os.getpid(), i)
            io.open(os.path.join(web, name), "w", encoding="utf-8", newline="\n").write(bad)
            rows2 = audit_run(web, name, chrome, only)
            red = [w for g, w, _y in judge_look(rows2, only) if not g]
            what = " + ".join(e[0].strip()[:60] for e in _edits(old, new))
            if VERBOSE:
                print("    PERTURBED (look) %s -> %s" % (what, "; ".join(red)[:300] or "NOTHING"))
            ok(bool(red), "look: noticed when %r is broken" % what)
    finally:
        if not H.rm_tree(stage):
            print("test_queue_units: could not remove %s" % stage)
    print("test_queue_units: the look took %.0f s" % (time.time() - t0))


def main():
    print("test_queue_units")
    html = io.open(PAGE, encoding="utf-8").read()
    page = L.Page(html)
    en = page.en()
    run_node(page, html, en)
    if "--no-audit" not in sys.argv:
        run_audit(html)
    print("test_queue_units: %s (%d checks)" % ("FAIL" if L._fails else "OK", L._n[0]))
    return 1 if L._fails else 0


if __name__ == "__main__":
    sys.exit(main())
