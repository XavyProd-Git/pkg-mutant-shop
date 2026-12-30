#!/usr/bin/env python3
"""Payloads & Homebrews rows in the install queue - what they say and what their buttons do.

WHY. A download that only reached the PC's folder ended on the word every game row ends on,
"Installed", with "Console decides the drive" under it; a console's own download row could offer a
Retry that the console refuses, and its X had to stop that download and nothing else (contract
3.99.5, sections D1-D4). The page's real functions are run in node, the queue is drawn into a small
fake DOM, and what each row says and posts is checked - then each fix is broken once to prove the
check notices.

Exit 0 when every case holds; 1 otherwise.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import test_phb_lanes as L  # noqa: E402  (the node harness and its fake DOM)


OUTCOMES = r"""
state.consoleById={ps5:{id:"ps5",name:"PS5",platform:"PS5"},ps4:{id:"ps4",name:"PS4",platform:"PS4"}};
state.serverTasks=[{id:"job-9",state:"playable",lane:"install"},{id:"job-10",state:"transferring",pct:42,lane:"install"}];
function Lb(tk){ return qOutcomeLabel(tk); }
OUT.fetchPlain=Lb({lane:"fetch",state:"playable",kind:"fetch"});
OUT.fetchDelivered=Lb({lane:"fetch",state:"playable",phb:{outcome:"delivered",targets:["ps5"],platform:"PS5",
  steps:[{k:"install",console:"ps5",state:"queued",child:"job-10"}]}});
OUT.fetchInstalled=Lb({lane:"fetch",state:"playable",phb:{outcome:"delivered",targets:["ps5"],platform:"PS5",
  steps:[{k:"install",console:"ps5",state:"queued",child:"job-9"}]}});
OUT.dictThen=Lb({lane:"fetch",state:"playable",fetch:{id:"x",platform:"PS4",then:{what:"install",body:{console:"ps4"}}},
  result:{ok:true,ids:["job-3"]}});
OUT.dictRan=Lb({lane:"fetch",state:"playable",fetch:{id:"x",platform:"PS5",then:{what:"run",body:{console:"ps5"}}},
  result:{ok:true,ran:"x.elf"}});
OUT.dictOnly=Lb({lane:"fetch",state:"playable",fetch:{id:"x",platform:"PS5",then:{what:"run",body:{}}},
  result:{ok:true}});
OUT.running=Lb({lane:"fetch",phb:{outcome:"running",targets:["ps5"]}});
OUT.current=Lb({lane:"fetch",phb:{outcome:"current",targets:["ps4"]}});
OUT.partial=Lb({lane:"fetch",phb:{outcome:"partial",targets:["ps5","ps4"]}});
OUT.failed=Lb({lane:"fetch",state:"error",phb:{outcome:"failed"}});
OUT.boot=Lb({lane:"fetch",phb:{outcome:"staged",staged_how:"boot",targets:["ps5"]}});
OUT.idle=Lb({lane:"fetch",phb:{outcome:"staged",staged_how:"idle",targets:["ps5"]}});
OUT.inst=Lb({lane:"fetch",phb:{outcome:"staged",staged_how:"installer",targets:["ps5"]}});
OUT.conOwn=Lb({lane:"console-fetch",id:"console-dl-7",platform:"PS4",phb:{item:"x",platform:"PS4",outcome:""}});
OUT.conStaged=Lb({lane:"console-fetch",id:"console-dl-7",platform:"PS4",phb:{platform:"PS4",outcome:"staged",staged_how:"idle"}});
OUT.conMirror=Lb({lane:"console-fetch",id:"ps5-dl-7",console:"ps5",phb:{platform:"PS5",outcome:"delivered"}});
/* a console's own download that staged nothing ends "downloaded" on both consoles: a package, a
   helper, a PS4 archive that held a package. It is on the console - never "to the PC" - in the
   console's own Queue and in a PC's mirror of it, and stays so while the install is only asked for */
OUT.conDl=Lb({lane:"console-fetch",id:"console-dl-7",platform:"PS4",state:"playable",
  phb:{item:"x",platform:"PS4",outcome:"downloaded",steps:[{k:"download",state:"done"}]}});
OUT.conDlMirror=Lb({lane:"console-fetch",id:"ps5-dl-9",console:"ps5",state:"playable",
  phb:{platform:"PS5",outcome:"downloaded"}});
OUT.conDlDoing=Lb({lane:"console-fetch",id:"console-dl-7",platform:"PS4",state:"playable",
  phb:{platform:"PS4",outcome:"downloaded",steps:[{k:"download",state:"done"},{k:"install",state:"doing"}]}});
/* ...and once the page's proof watch has posted the install step done, it is installed (G4 T-B3) */
OUT.conInst=Lb({lane:"console-fetch",id:"console-dl-7",platform:"PS4",state:"playable",
  phb:{platform:"PS4",outcome:"downloaded",steps:[{k:"download",state:"done"},{k:"unpack",state:"done"},
  {k:"install",state:"done"},{k:"note",state:"done"}]}});
OUT.conInstMirror=Lb({lane:"console-fetch",id:"ps4-dl-3",console:"ps4",state:"playable",
  phb:{platform:"PS4",outcome:"downloaded",steps:[{k:"download",state:"done"},{k:"install",state:"done"}]}});
OUT.game=Lb({lane:"install",state:"playable"});
OUT.steps=qStepsLine({phb:{platform:"PS5",steps:[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"done"},
  {k:"note",state:"skipped"},{k:"install",console:"ps5",state:"queued",child:"job-10"},
  {k:"restart",state:"error",msg:"It did not come back"}]}});
OUT.next1=qNextLine({phb:{next:"",steps:[{k:"restart",next:"restart"},{k:"install",next:"send-again"}]}});
OUT.next2=qNextLine({console:"",phb:{platform:"PS5",targets:["ps5"],helper:"PS5SXHelper.elf",
  steps:[{k:"helpers",next:"start-helper"},{k:"deliver",console:"ps4",next:"console-off"}]}});
OUT.next3=qNextLine({phb:{next:"next-boot",steps:[{k:"restart",next:"after-game"}]}});
OUT.next4=qNextLine({phb:{next:"start-helper",helper:"PS5SXHelper.elf",steps:[]}});
OUT.none=qNextLine({phb:{next:"",steps:[]}});
/* a row for two consoles, one of which was not answering: each sentence names its own console */
var TWO={lane:"fetch",console:"",state:"playable",phb:{platform:"PS5",targets:["ps5","ps4"],outcome:"delivered",
  next:"console-off",steps:[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"done"},
  {k:"deliver",console:"ps4",state:"skipped",why:"console-not-answering"}]}};
OUT.offTwo=qNextLine(TWO); OUT.onTwo=Lb(TWO);
/* a step this page has no word for, and a row that names no console at all */
OUT.unk=qStepsLine({phb:{platform:"PS5",steps:[{k:"verify",state:"done"}]}});
/* the tip carries what each step said, but never a reason's code: a PS5 console's own job reports a
   restart it skipped as msg "game-running" */
OUT.tipCode=qStepsTip({phb:{steps:[{k:"download",state:"done",msg:"Downloaded"},
  {k:"restart",state:"skipped",msg:"game-running"},{k:"note",state:"done",msg:"not-installed"}]}});
OUT.tipSaid=qStepsTip({phb:{steps:[{k:"restart",state:"skipped",why:"game-running",msg:"A game is running"}]}});
/* CONTRACT 0.7: a partner left as it was because its front end was not installed reads "Installed
   with it -", with the PC's own sentence on the tip - never a code ... */
var PART={lane:"fetch",state:"playable",phb:{platform:"PS4",targets:["ps4"],outcome:"failed",
  steps:[{k:"install",console:"ps4",state:"error",why:"same-app-version",msg:"RArch is already installed"},
         {k:"partners",console:"ps4",state:"skipped",why:"not-installed",
          msg:"RArch cores was left as it is, because RArch was not installed."}]}};
OUT.partSteps=qStepsLine(PART); OUT.partTip=qStepsTip(PART);
/* ...and a delivery whose restart the console declined for a game or a transfer: what is left is to
   wait for it, said by the restart step's own next, ahead of a row's plain "restart" */
OUT.waitGame=qNextLine({phb:{platform:"PS5",next:"restart",steps:[{k:"deliver",console:"ps5",state:"done"},
  {k:"restart",console:"ps5",state:"skipped",why:"game-running",next:"after-game",msg:"A game is running"}]}});
OUT.waitXfer=qNextLine({phb:{platform:"PS5",next:"restart",steps:[
  {k:"restart",console:"ps5",state:"skipped",why:"transfer-running",next:"after-transfer",
   msg:"A transfer is running"}]}});
var _cb=state.consoleById; state.consoleById={};
OUT.noCon=Lb({lane:"fetch",phb:{outcome:"installed",steps:[]}});
state.consoleById=_cb;
"""


def judge_outcomes(o, en):
    def s(k, **v):
        x = en[k]
        for a, b in v.items():
            x = x.replace("{" + a + "}", b)
        return x
    want = {
        "fetchPlain": s("q_out_downloaded"),
        "fetchDelivered": s("q_out_delivered", console="PS5"),
        "fetchInstalled": s("q_out_installed", console="PS5"),
        "dictThen": s("q_out_delivered", console="PS4"),
        "dictRan": s("q_out_running", console="PS5"),
        "dictOnly": s("q_out_downloaded"),
        "running": s("q_out_running", console="PS5"),
        "current": s("q_out_current", console="PS4"),
        "partial": s("q_out_partial"),
        "failed": s("q_out_failed"),
        "boot": s("q_out_staged_boot", console="PS5"),
        "idle": s("q_out_staged_idle", console="PS5"),
        "inst": s("q_out_staged_installer", console="PS5"),
        "conOwn": s("q_out_console_dl"),
        "conStaged": s("q_out_staged_idle", console="PS4"),
        "conMirror": s("q_out_delivered", console="PS5"),
        "conDl": s("q_out_console_dl"),
        "conDlMirror": s("q_out_console_dl"),
        "conDlDoing": s("q_out_console_dl"),
        "conInst": s("q_out_installed", console="PS4"),
        "conInstMirror": s("q_out_installed", console="PS4"),
        "game": s("msg_q_state_installed"),
    }
    out = []
    for k, v in want.items():
        out.append((o.get(k) == v, "%s reads %r" % (k, v), o.get(k)))
    out.append((not any((o.get(k) or "") == en["q_out_downloaded"] for k in want if k.startswith("con")),
                "no console's download row says it was downloaded to the PC",
                dict((k, o.get(k)) for k in want if k.startswith("con"))))
    steps = "%s ✓ · %s ✓ · %s – · %s … 42%% · %s ✕" % (
        en["q_step_download"], s("q_step_deliver", console="PS5"), en["q_step_note"],
        s("q_step_install", console="PS5"), en["q_step_restart"])
    out += [
        (o.get("steps") == steps, "the steps are one line, with the install row's own progress", o.get("steps")),
        (o.get("next1") == en["q_next_send_again"], "send-again comes before restart", o.get("next1")),
        (o.get("next2") == s("q_next_console_off", console="PS4"),
         "a console that was off comes first, and is named", o.get("next2")),
        (o.get("next3") == en["q_next_after_game"], "after-game comes before next-boot", o.get("next3")),
        (o.get("next4") == s("q_next_start_helper", helper="PS5SXHelper.elf"), "the helper is named",
         o.get("next4")),
        (o.get("none") == "", "nothing left to do says nothing", o.get("none")),
        (o.get("offTwo") == s("q_next_console_off", console="PS4"),
         "a row for two consoles names the one that was not answering, not both", o.get("offTwo")),
        (o.get("onTwo") == s("q_out_delivered", console="PS5"),
         "...and its outcome names the console the work reached", o.get("onTwo")),
        (o.get("unk") == en["q_step_other"] + " ✓", "a step with no word of its own is never shown by its code",
         o.get("unk")),
        (o.get("tipCode") == "Downloaded", "...and a step's tip never shows a reason's code", o.get("tipCode")),
        (o.get("tipSaid") == "A game is running", "...while the sentence a step carries is shown",
         o.get("tipSaid")),
        (o.get("partSteps") == "%s ✕ · %s –" % (s("q_step_install", console="PS4"), en["q_step_partners"])
         and o.get("partTip") == ("RArch is already installed — RArch cores was left as it is, "
                                  "because RArch was not installed."),
         "a partner left as it was (not-installed) reads Installed with it -, its sentence on the tip",
         (o.get("partSteps"), o.get("partTip"))),
        (o.get("waitGame") == en["q_next_after_game"] and o.get("waitXfer") == en["q_next_after_transfer"],
         "a restart the console declined for a game or a transfer says to wait for it",
         (o.get("waitGame"), o.get("waitXfer"))),
        (o.get("noCon") == s("q_out_installed", console=en["q_console_noun"]),
         "...and a row that names no console says 'the console', in the sentence's own case", o.get("noCon")),
        (not any((o.get(k) or "") == en["msg_q_state_installed"] for k in want if k != "game"),
         "no download row says Installed unless its install did", o),
    ]
    return out


RENDER = r"""
DOM["#dock"]=new FakeEl("div","dock open"); DOM["#dock"].parts.lbl=new FakeEl("span","lbl");
DOM["#qring"]=new FakeEl("div","qring"); DOM["#qn"]=new FakeEl("span",""); DOM["#dockbody"]=new FakeEl("div","");
state.consoleById={ps5:{id:"ps5",name:"PS5",platform:"PS5"}};
state.serverTasks=[
 {id:"job-4",name:"XPSemu",kind:"fetch",lane:"fetch",console:"",title_id:"PPSA97358",state:"playable",pct:100,msg:"Downloaded"},
 {id:"job-6",name:"PS5SX2",kind:"fetch",lane:"fetch",console:"",state:"playable",pct:100,msg:"x",
  phb:{outcome:"partial",targets:["ps5"],platform:"PS5",next:"console-off",
       steps:[{k:"download",state:"done"},{k:"deliver",console:"ps5",state:"error"},
              {k:"deliver",console:"ps4",state:"skipped",why:"console-not-answering"}]}},
 {id:"console-dl-7",name:"PSBox",lane:"console-fetch",state:"error",pct:30,msg:"x",item:"psbox",platform:"PS5",
  phb:{item:"psbox",platform:"PS5",outcome:"failed",steps:[{k:"download",state:"error",msg:"It stopped"}]}},
 {id:"ps5-dl-8",name:"OmniPad",lane:"console-fetch",console:"ps5",state:"transferring",pct:40,msg:"Downloading",
  phb:{platform:"PS5",steps:[{k:"download",state:"doing"}],next:""}},
 {id:"ps5-dl-9",name:"Done one",lane:"console-fetch",console:"ps5",state:"playable",pct:100,msg:"ok",phb:{platform:"PS5",outcome:""}},
 {id:"console-dl-13",name:"DolphinPS4",lane:"console-fetch",state:"playable",pct:100,msg:"Downloaded",item:"dolphin",
  platform:"PS4",phb:{item:"dolphin",platform:"PS4",outcome:"downloaded",
  steps:[{k:"download",state:"done"},{k:"install",state:"done"}]}},
 {id:"console-dl-14",name:"FPKGi",lane:"console-fetch",state:"playable",pct:100,msg:"Downloaded",item:"fpkgi",
  platform:"PS4",phb:{item:"fpkgi",platform:"PS4",outcome:"downloaded",steps:[{k:"download",state:"done"}]}},
 {id:"ps4-dl-15",name:"RPCS3",lane:"console-fetch",console:"ps4",state:"error",pct:12,
  msg:"The console ran out of room for it",phb:{platform:"PS4",outcome:"",steps:[{k:"download",state:"error"}]}},
 {id:"job-5",name:"A game",kind:"base",lane:"install",console:"ps5",title_id:"CUSA00001",state:"error",pct:3,msg:"broke"},
 /* (4.0.4) the same rows at work: a game's package, a download to this PC alone, one that goes on to the PS5, and a backup
    that names no console */
 {id:"job-20",name:"B game",kind:"base",lane:"install",console:"ps5",title_id:"CUSA00002",state:"transferring",pct:40,msg:"x"},
 {id:"job-21",name:"Here only",kind:"fetch",lane:"fetch",console:"",state:"transferring",pct:30,msg:"x",
  fetch:{id:"here",platform:"PS5",then:[]}},
 {id:"job-22",name:"To the PS5",kind:"fetch",lane:"fetch",console:"",state:"transferring",pct:30,msg:"x",
  fetch:{id:"there",platform:"PS5",then:[{what:"deliver",body:{console:"ps5"}}]},
  phb:{platform:"PS5",targets:["ps5"],steps:[],outcome:""}},
 {id:"job-23",name:"A backup",kind:"backup",lane:"mount",console:"",drive:"ext0",state:"transferring",pct:30,msg:"x"}];
renderQueue();
function row(id){ return DOM["#dockbody"].querySelector('[data-qid="'+id+'"]'); }
function part(id,sel){ var r=row(id); return r?r.querySelector(sel):null; }
function txt(id,sel){ var e=part(id,sel); return e?(e._html||e._text):null; }
function shown(id,sel){ var e=part(id,sel); return e?e.style.display!=="none":null; }
/* (4.0.4, CONTRACT Q2) WHERE IT WENT IS THE MIDDLE COLUMN, how it ended the word under the bar */
OUT.fetchSt=txt("job-4",".qmid .qo"); OUT.fetchEnd=txt("job-4",".stx"); OUT.fetchK=txt("job-4",".qn .k");
OUT.partSt=txt("job-6",".qmid .qo"); OUT.partEnd=txt("job-6",".stx");
OUT.partNext=part("job-6",".qn .qnx")._text; OUT.partNextShown=part("job-6",".qn .qnx").style.display;
OUT.partRetry=part("job-6",".qretry").style.display; OUT.fetchRetry=part("job-4",".qretry").style.display;
OUT.conErrSt=txt("console-dl-7",".qmid .qo"); OUT.conErrEnd=txt("console-dl-7",".stx"); OUT.conRetry=part("console-dl-7",".qretry").style.display;
/* (the list of steps is the tip of the step's word: what each did, and what it said) */
OUT.conSteps=part("console-dl-7",".st").getAttribute("data-tip");
OUT.gameRetry=part("job-5",".qretry").style.display; OUT.gameK=txt("job-5",".qn .k"); OUT.gameSaid=txt("job-5",".qmid .qo");
OUT.gameLive=txt("job-20",".qmid .qo"); OUT.gameLiveK=txt("job-20",".qn .k");
OUT.conK=txt("ps5-dl-8",".qmid .qo"); OUT.conOwnK=txt("console-dl-7",".qn .k"); OUT.conOwnKShown=shown("console-dl-7",".qn .k");
OUT.gameSteps=[part("job-5",".st").getAttribute("data-tip"),txt("job-5",".stx")];
OUT.conInstSt=txt("console-dl-13",".qmid .qo"); OUT.conDlSt=txt("console-dl-14",".qmid .qo");
OUT.conOldSt=txt("ps5-dl-9",".qmid .qo");
OUT.conErrSaid=txt("ps4-dl-15",".qmid .qo");
OUT.here=[txt("job-21",".qmid .qo"),shown("job-21",".qmid")]; OUT.there=txt("job-22",".qmid .qo");
OUT.backup=[txt("job-23",".qmid .qo"),shown("job-23",".qmid")];
FETCHES=[];
part("ps5-dl-8",".qcancel").onclick();
await advance(2000);
OUT.cancel=FETCHES.map(function(f){ return f.method+" "+pathOf(f.url); });
FETCHES=[];
part("ps5-dl-9",".qcancel").onclick();
await advance(2000);
OUT.dismiss=FETCHES.map(function(f){ return f.method+" "+pathOf(f.url); });
OUT.qt1=queuedTaskFor({title_id:"PPSA97358"},"");
state.serverTasks.push({id:"console-dl-11",lane:"console-fetch",title_id:"PPSA00001",state:"transferring"});
state.serverTasks.push({id:"job-12",lane:"mount",title_id:"PPSA00002",console:"ps5",state:"transferring"});
OUT.qt2=queuedTaskFor({title_id:"PPSA00001"},"");
OUT.qt3=!!queuedTaskFor({title_id:"PPSA00002"},"ps5");
"""


def judge_render(o, en):
    return [
        (o.get("fetchSt") == en["q_out_downloaded"] and o.get("fetchEnd") == en["q_end_done"],
         "a finished download-only row says Downloaded to the PC - and Done under its bar, never Installed", o),
        ("decides" not in (o.get("fetchK") or "") and "drive" not in (o.get("fetchK") or ""),
         "...and says nothing about a drive", o.get("fetchK")),
        (o.get("here") == ["", False] and o.get("there") == "PS5",
         "a download at work names the console it goes to - and nothing, and no drive, when it only comes to this PC",
         (o.get("here"), o.get("there"))),
        (o.get("partSt") == en["q_out_partial"] and o.get("partEnd") == en["q_end_partial"], "a partial row is done, and says so",
         o),
        (o.get("partRetry") == "" and o.get("fetchRetry") == "none",
         "...and offers Retry, which sends it to the consoles it did not reach - a finished one does not",
         o),
        (o.get("partNext") == en["q_next_console_off"].replace("{console}", "PS4")
         and o.get("partNextShown") == "", "...with what is left to do on the next line", o),
        (o.get("conK") == "PS5" and o.get("conOwnK") == "" and o.get("conOwnKShown") is False,
         "a console's download row, which has no kind, names its console in the middle - and no kind line at all", o),
        (o.get("backup") == ["", False], "a backup that names no console says no stray separator where its console would be",
         o.get("backup")),
        (o.get("conErrSt") == en["q_out_failed"]
         and o.get("conErrEnd") == en["q_end_failed"].replace("{why}", en["q_step_download"]),
         "a failed console row says Not done - see the steps, and under its bar which step failed", o),
        (o.get("conRetry") == "none", "a console's download row has no Retry", o.get("conRetry")),
        (o.get("conErrSaid") == "The console ran out of room for it",
         "a mirrored console row that failed with no outcome says the console's own sentence (0.7.1 err)",
         o.get("conErrSaid")),
        (o.get("conDlSt") == en["q_out_console_dl"],
         "a console's finished download row says it is on the console, not on the PC", o.get("conDlSt")),
        (o.get("conInstSt") == en["q_out_installed"].replace("{console}", "PS4"),
         "...and Installed on the PS4 once the install step is done", o.get("conInstSt")),
        (o.get("conOldSt") == en["q_out_console_dl"],
         "...and a finished one that names no outcome says the same (D3)", o.get("conOldSt")),
        (o.get("conSteps") == en["q_step_download"] + " ✕ — It stopped",
         "...and its steps show what failed, with the console's words, on the tip of its word", o.get("conSteps")),
        (o.get("gameRetry") == "" and o.get("gameSaid") == "broke"
         and o.get("gameLive") == en["msg_q_console_decides_drive"].replace("{console}", "PS5")
         and o.get("gameK") == o.get("gameLiveK") == "base"
         and (o.get("gameSteps") or [None])[0] == (o.get("gameSteps") or [None, 1])[1],
         "a game's row is as it was: Retry when it failed, its own sentence then, 'PS5 decides the drive' while it goes there, "
         "and no list of steps", o),
        (o.get("cancel") == ["POST /api/queue/ps5-dl-8/cancel", "POST /api/queue/ps5-dl-8/dismiss"],
         "the X on a running console row posts cancel for that row, then dismiss", o.get("cancel")),
        (o.get("dismiss") == ["POST /api/queue/ps5-dl-9/dismiss"], "...and on a finished one, dismiss",
         o.get("dismiss")),
        (o.get("qt1") is None and o.get("qt2") is None and o.get("qt3") is True,
         "a download row is never taken for a game's own row", o),
    ]


DLS = r"""
DOM["#phbUps"]=new FakeEl("div","");
PHB.dls={}; PHB.dls["7"]=""; PHB.dls["job-3"]=PC;
PHB.platform="PS5"; PHB.ups=[]; PHB.upsFor=PHB.console;
phbUpsPaint();
var stop=DOM["#phbUps"].parts["#phbUpStop"];
OUT.drawn=!!stop;
FETCHES=[]; stop.onclick(); await settle();
OUT.cancels=urls().sort();
PHB.dls={};
NET=function(u){ if(u.indexOf("?job=job-1")>=0) return {ok:true,job_id:"job-1",state:"done",msg:"a"};
  return {ok:true,job_id:"job-2",state:"downloading",done:1,total:9,pct:5,msg:"x"+NOW}; };
var w1=phbJobWatch("job-1",null,"",null,PC), w2=phbJobWatch("job-2",null,"",null,PC);
await advance(3000);
OUT.left=Object.keys(PHB.dls); OUT.leftBase=PHB.dls["job-2"];
DOM["#phbUps"]=new FakeEl("div",""); PHB.dls={}; phbUpsPaint();
OUT.noneDrawn=!DOM["#phbUps"].parts["#phbUpStop"];
/* two presses joined into one job: two watches of one id, one Cancel until the last of them ends */
NET=function(u){ var j=decodeURIComponent((u.split("job=")[1]||"").split("&")[0]);
  return {ok:true,job_id:j,state:"downloading",done:NOW,total:99,pct:5,msg:"x"+NOW}; };
var w5=phbJobWatch("job-5",null,"",null,PC), w6=phbJobWatch("job-5",null,"",null,PC);
await advance(2000);
OUT.joined={n:PHB.dlsN["job-5"]};
phbDlDone("job-5"); OUT.joined.afterOne=PHB.dls.hasOwnProperty("job-5");
phbDlDone("job-5"); OUT.joined.afterTwo=PHB.dls.hasOwnProperty("job-5");
"""


def judge_dls(o):
    return [
        (o.get("drawn") is True, "the drawer draws a Cancel while a download is watched", o),
        (o.get("cancels") == ["/api/download/cancel?job=7", "http://pc:8710/api/download/cancel?job=job-3"],
         "...which cancels each download on its own server, by its own id", o.get("cancels")),
        (o.get("left") == ["job-2"] and o.get("leftBase") == "http://pc:8710",
         "a download that ends removes only its own entry", o),
        (o.get("noneDrawn") is True, "...and with nothing watched there is no Cancel", o),
        ((o.get("joined") or {}).get("n") == 2 and (o.get("joined") or {}).get("afterOne") is True
         and (o.get("joined") or {}).get("afterTwo") is False,
         "two watches of one joined download keep its Cancel until the second one ends", o.get("joined")),
    ]


def main():
    html = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    page = L.Page(html)
    en = page.en()
    L.check("queue outcomes", page, html, OUTCOMES, lambda o: judge_outcomes(o, en), [
        ("qOutcomeLabel", 'if(tk && tk.lane==="fetch"){', "if(false){"),
        ("qOutcomeLabel", 'how==="boot"?"q_out_staged_boot":', ""),
        ("qChildrenPlayable", 'if(!c || c.state!=="playable") return false;', "if(!c) return false;"),
        ("qNextOf", "if(i>=0 && (best<0 || i<best))", "if(i>=0 && (best<0 || i>best))"),
        ("qStepsLine", "if(ch) st=", "if(false) st="),
        ("qNextOf", "    if(off.length) hit.consoles=off;\n", ""),
        ("qRowConsole", "    var got=p.targets.filter(function(x){ return off.indexOf(String(x))<0; });",
         "    var got=p.targets;"),
        ("qStepsLine", '):t("q_step_other");', "):String(s.k);"),
        ("qStepsLine", '"\\u2715"', '"\\u00d7"'),
        ("qStepsTip", "!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(String(s.msg))", "true"),
        # a step's own next (a declined restart's after-game) read no more
        ("qNextOf", "  (p.steps||[]).forEach(function(s){ if(s) see(s.next,s.console); });\n", ""),
        ("qConName", 'return id?consoleLabel(id):t("q_console_noun");', 'return id?consoleLabel(id):t("gp_where_console");'),
        # a console's own "downloaded" read through Q_OUT_KEY again: "Downloaded to the PC"
        ("qOutcomeLabel", '    if(own && o==="downloaded") return onConsole();\n', ""),
        # the proof watch's install step no longer makes the row installed
        ("qOutcomeLabel", 'if(st[i] && st[i].k==="install" && st[i].state==="done")', "if(false)"),
        # an install that is only asked for read as done
        ("qOutcomeLabel", 'st[i].k==="install" && st[i].state==="done"', 'st[i].k==="install"'),
    ])
    L.check("queue rows", page, html, RENDER, lambda o: judge_render(o, en), [
        # (4.0.4: the row's rules live in the unit's helpers now - qWantsRetry, qUnitDest, qTaskDest, qUnitOutcome, qUnitMid -
        # and each of these is the same fix taken out as before)
        ("qWantsRetry", ' && tk.lane!=="console-fetch") ||', ") ||"),
        # a download row that reached only some of its consoles is retried (the PC sends it again to
        # the others, C2)
        ("qWantsRetry", '(tk.lane==="fetch" && !!(tk.phb && tk.phb.outcome==="partial"))', "false"),
        # a download said where a package goes: "the console decides the drive"
        ("qUnitDest", "  if(!qIsFetch(lead)) return qTaskDest(lead);\n", "  return qTaskDest(lead);\n"),
        ("qUnitOutcome", " lead.phb.outcome)) return qOutcomeLabel(lead)+tail;", ' lead.phb.outcome)) return t("msg_q_state_installed")+tail;'),
        ("qOutcomeLabel", "  if(own) return onConsole();\n", ""),
        ("queuedTaskFor", 'if(tk.lane==="fetch"||tk.lane==="console-fetch") continue;',
         'if(tk.lane==="fetch") continue;'),
        ("qTaskDest", '.filter(function(x){ return !!x; }).join(" \\u00b7 ");', '.join(" \\u00b7 ");'),
        # a failed row without an outcome no longer says the console's own sentence
        ("qUnitMid", 'String(b.msg||t("msg_q_state_error"))', 't("msg_q_state_error")'),
        # (4.0.4) the steps no longer on the tip of the step's word; the failed step not named under the bar
        ("renderQueue", 'var stu=qUnitTip(u,v), ', 'var stu="", '),
        ("qFailWhy", "    if(s.state===\"error\")\n", "    if(false)\n"),
    ])
    L.check("the drawer's Cancel", page, html, DLS, judge_dls, [
        ("phbUpsPaint", "apiAt(_d[_j],", "apiAt(PHB.base,"),
        ("phbDlDone", "delete PHB.dls[String(jobId)];", "PHB.dls={};"),
        ("phbDlDone", "  if(n>0){ PHB.dlsN[k]=n; return; }\n", ""),
    ])
    print("test_phb_queue: %s (%d checks)" % ("FAIL" if L._fails else "OK", L._n[0]))
    return 1 if L._fails else 0


if __name__ == "__main__":
    sys.exit(main())
