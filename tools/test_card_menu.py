#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: the library's quick menu decides exactly what the game panel decides, and aims at the
game it was opened on.

WHAT IT IS. Right-click a tile (press and hold on a phone, or the ... on the tile) and the panel's
footer is one press away: install, queue, console, drive, and the panel's own ... actions. It
decides nothing of its own - every choice is made by a function the panel uses too - and the
functions are LIFTED OUT OF web/index.html and RUN here in node:

  primaryItem     what Install installs, for the state on the chosen console
  queuedTaskFor   "already in the queue" - the companion does not merge two held jobs
  pickConsoleFor  the console a game defaults to (the panel's four steps, plus the menu's choice)
  panelConsole    the console an action names - and NOT the previous panel's choice

THE BUG IT CLOSED. panelConsole() read the panel's console picker whenever its wrapper was
visible, and the wrapper is never hidden when the panel closes - so with the panel shut it handed
back the PREVIOUS game's choice. Latent while every action came from an open panel; live the moment
a menu acts on a closed one: open a PS4 game, choose the PS4, close it, and a PS5 backup's Delete
would have named the PS4.

    python tools/test_card_menu.py
"""
import io
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
UI = os.path.join(ROOT, "web", "index.html")

_fails = []
_n = [0]


def ok(cond, what, why=""):
    _n[0] += 1
    if not cond:
        _fails.append(what)
        print("  FAIL: %s%s" % (what, (" - " + why) if why else ""))


def jsfn(src, name):
    at = src.find("function %s(" % name)
    if at < 0:
        return ""
    d, j = 0, src.index("{", at)
    for k in range(j, len(src)):
        if src[k] == "{":
            d += 1
        elif src[k] == "}":
            d -= 1
            if d == 0:
                return src[at:k + 1]
    return ""


def main():
    print("test_card_menu")
    ui = io.open(UI, encoding="utf-8").read()
    fns = ["gamePlat", "eligibleConsoles", "_sameGame", "_panelShows", "pickConsoleFor",
           "panelConsole", "primaryItem", "queuedTaskFor"]
    src = []
    for f in fns:
        s = jsfn(ui, f)
        ok(bool(s), "the page has %s()" % f)
        src.append(s)
    harness = r'''
var state={consoles:[{id:"ps5",platform:"ps5",online:true},{id:"ps4",platform:"ps4",online:true}],
           console:"ps5",current:null,serverTasks:[],queue:[]};
var CM={g:null,console:"",drive:"",forPanel:null};
var DOM={};
function $(s){ return DOM[s]||null; }
function onConsoleFor(g,cid){ return (g.on||[]).indexOf(cid)>=0; }
function installsAsBackup(g){ return !!g.backup; }
function isBackupTitle(g){ return !!g.backup; }
function allTasks(){ return state.serverTasks.concat(state.queue); }
''' + "\n".join(src) + r'''
var OUT={};
var base={file:"b.pkg"}, u1={version:"01.01"}, u2={version:"01.02"}, d1={name:"dlc"};
function P(g,st){ var p=primaryItem(g,st); return p?[p.kind,p.item===base?"base":p.item===u2?"u2":p.item===u1?"u1":p.item===d1?"d1":"?",p.force]:null; }
OUT.prim=[
  P({base:[base],updates:[u1,u2]},"none"),
  P({updates:[u1,u2]},"none"),
  P({dlc:[d1]},"none"),
  P({base:[base],updates:[u1,u2]},"upd"),
  P({base:[base]},"inst"),
  P({},"inst")
];
var A={name:"A",title_id:"CUSA00001"}, B={name:"B",title_id:"PPSA00002"}, C={name:"C",title_id:"CUSA00003"};
state.serverTasks=[
  {title_id:"CUSA00001",state:"held",console:"ps4"},
  {title_id:"CUSA00003",state:"playable",console:"ps5"},
  {title_id:"PPSA00002",state:"fetching",lane:"fetch",console:""},
  {title_id:"CUSA00009",state:"held"}
];
OUT.queued=[
  !!queuedTaskFor(A,"ps4"), !!queuedTaskFor(A,"ps5"), !!queuedTaskFor(C,"ps5"),
  !!queuedTaskFor(B,"ps5"), !!queuedTaskFor({title_id:"CUSA00009"},"ps5"), !!queuedTaskFor({},"ps5")
];
var L=state.consoles;
OUT.pick=[
  pickConsoleFor({on:["ps4"]},L,""),
  pickConsoleFor({on:["ps4","ps5"]},L,""),
  pickConsoleFor({on:[]},L,"ps4"),
  (function(){ state.console="all"; var r=pickConsoleFor({on:[]},[{id:"ps5",online:false},{id:"ps4",online:true}],""); state.console="ps5"; return r; })(),
  (function(){ var g={on:["ps5"]}; CM.forPanel=g; CM.console="ps4"; var r=pickConsoleFor(g,L,""); CM.forPanel=null; CM.console=""; return r; })()
];
/* the stale panel picker */
DOM["#panelConsoleSel"]={value:"ps4"}; DOM["#panelConsoleWrap"]={style:{display:""}};
state.current=A;
OUT.panel=[ panelConsole(A), panelConsole(B), panelConsole(C) ];
state.current=null;
OUT.closed=[ panelConsole(A) ];
CM.g=C; CM.console="ps4";
OUT.menu=[ panelConsole(C), panelConsole({name:"C",title_id:"CUSA00003"}), panelConsole(A) ];
CM.g=B; CM.console="ps4";
OUT.menuPs5Only=[ panelConsole(B) ];
console.log(JSON.stringify(OUT));
'''
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(harness)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the quick menu's decisions run clean", r.stderr[:500])
    if r.returncode != 0:
        print("test_card_menu: FAIL")
        return 1
    o = json.loads(r.stdout)
    want_prim = [["base", "base", False], ["update", "u2", False], ["dlc", "d1", False],
                 ["update", "u2", False], ["base", "base", True], None]
    labels = ["not installed: the base game", "no base: the NEWEST update",
              "no base, no update: the first add-on", "update available: the newest update",
              "installed: the base again, forced - 'put it back'", "installed, nothing here: nothing"]
    for lbl, g, w in zip(labels, o["prim"], want_prim):
        ok(g == w, "Install, " + lbl, "got %r" % (g,))
    for lbl, g, w in zip(["a held job on that console is 'in the queue'",
                          "...not on the other console",
                          "...and a finished one is not",
                          "...nor a download that has not become an install yet",
                          "...while a row with no console counts for every console",
                          "...and a game with no title id is never matched"],
                         o["queued"], [True, False, False, False, True, False]):
        ok(g is w, "queue: " + lbl, "got %r" % (g,))
    for lbl, g, w in zip(["the one console it lives on", "on both: the header's console",
                          "a choice already made", "nothing better: one that is awake",
                          "opened FROM the menu: the menu's console"],
                         o["pick"], ["ps4", "ps5", "ps4", "ps4", "ps4"]):
        ok(g == w, "default console: " + lbl, "got %r" % (g,))
    ok(o["panel"][0] == "ps4", "the open panel's picker names ITS game's console")
    ok(o["panel"][1] == "ps5", "...and never another game's - a PS5 title asked while A's panel is open",
       "got %r" % o["panel"][1])
    ok(o["panel"][2] == "ps5", "...nor a third game's", "got %r" % o["panel"][2])
    ok(o["closed"][0] == "ps5", "a CLOSED panel's picker is never read",
       "got %r - that is the previous game's choice" % o["closed"][0])
    ok(o["menu"][0] == "ps4" and o["menu"][1] == "ps4",
       "the quick menu's choice aims its game's actions (the same game rebuilt by a poll too)")
    ok(o["menu"][2] == "ps5", "...and only its game's")
    ok(o["menuPs5Only"][0] == "ps5", "...and never at a console that game cannot go on")

    # WHERE IT IS WIRED - the parts a node run cannot see.
    inst = jsfn(ui, "installItem")
    ok("targetDrive(game)" in inst and '$("#driveSel").value' not in inst,
       "an install names the drive for ITS game, not whatever the last panel held")
    ok("_panelShows(g)" in jsfn(ui, "targetDrive"), "...the panel's drive only while it shows that game")
    ok("pickConsoleFor(g,list,prev)" in jsfn(ui, "fillConsoleSel"),
       "the panel's console picker uses the same rule as the menu")
    ok("driveChoices(" in jsfn(ui, "fillDriveSel"), "...and its drive picker the same choices")
    ok("moreMenuItems(g,st,false)" in jsfn(ui, "wireMoreMenu"), "...and its ... menu the same actions")
    wire = jsfn(ui, "cmWire")
    ok('addEventListener("contextmenu"' in wire and '"touchstart"' in wire,
       "right-click and press-and-hold both open it, delegated on the grid")
    ok("cmWire()" in jsfn(ui, "boot"), "...wired at start-up")
    ok("card._g=g" in jsfn(ui, "buildCard") and 'class="cmbtn"' in jsfn(ui, "buildCard"),
       "every tile carries its game and the ... button")
    pop = ui.split('window.addEventListener("popstate",function(){', 1)[1][:600]
    ok("cmIsOpen()" in pop and "armRootHistory()" in pop,
       "Back closes the menu first, and re-arms the root so the next Back stays in the app")
    # 3.99.4: Settings saves each control by itself; this one is a switch that belongs to the
    # DEVICE, so it must never reach the PC's config.
    ok('id="swCardMenu"' in ui and 'role="switch"' in ui.split('id="swCardMenu"', 1)[0][-200:],
       "Settings can turn it off, with a real switch")
    wire = ui.split('var b=$("#swCardMenu"); if(!b) return;', 1)[1][:200] if 'var b=$("#swCardMenu"); if(!b) return;' in ui else ""
    ok("cmSetEnabled(" in wire and "setSave(" not in wire and "api(" not in wire
       and "localStorage" in jsfn(ui, "cmSetEnabled"),
       "...remembered on the device and applied at once, never sent to the PC")
    ok("cmClose(false)" in jsfn(ui, "setLang"), "a language change closes an open menu")
    print("test_card_menu: %s (%d checks)" % ("FAIL" if _fails else "OK", _n[0]))
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
