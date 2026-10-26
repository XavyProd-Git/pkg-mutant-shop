#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: the phone shell and Send from this device.

THE OWNER'S WORDS: "it divides the topbar and the bottom part, is hard to navigate". Measured at
390x844 before 3.99.3: a 202px header and a 178px filter bar were pinned and only <main> scrolled,
so 45% of a phone was chrome. 3.99.3 gives a phone one sticky bar, a page that scrolls as one
document, and a tab bar - and lets the phone SEND files to a console, which is what "use the phone
as a storage source" means for a device whose files a page cannot read.

What this holds, and why each one:
  * the shell's gate is the SAME two arithmetic gates as the phone CSS - a device guess is how a
    phone on a console's own address once lost the whole phone layout;
  * the app bar rule is scoped to the PAGE'S header - the Settings and Payloads panels have headers
    of their own and an unscoped rule made them sticky, unwrapped app bars;
  * the app bar is not blurred - a backdrop-filter made it the containing block of the install
    queue's fixed sheet, which then opened above the top of the screen (measured, then fixed);
  * the decisions Send makes about a file - what it is, where a backup goes, which folder names are
    allowed, what a file name may contain - are RUN in node;
  * both consoles answer the browser's OPTIONS pre-check, without which a page served by another
    device cannot upload with a progress bar at all.

    python tools/test_phone_shell.py
"""
import io
import json
import re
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
    print("test_phone_shell")
    ui = io.open(UI, encoding="utf-8").read()

    # ---- THE GATE AND THE SHELL ---------------------------------------------------------------
    gate = '"(max-width:640px), (min-width:641px) and (max-width:960px) and (max-height:540px)"'
    ok(("var MOB_GATE=" + gate) in ui, "the shell is decided by the phone CSS's own two gates")
    ok("@media (max-width:640px){" in ui
       and "@media (min-width:641px) and (max-width:960px) and (max-height:540px){" in ui,
       "...and those are still the phone CSS's gates")
    ok("html.pmob body > header{position:sticky" in ui and "html.pmob header{" not in ui,
       "the app bar is the PAGE'S header, never a panel's own")
    bar = ui.split("html.pmob body > header{position:sticky", 1)[1].split("}", 1)[0]
    ok("backdrop-filter:" not in bar,
       "the app bar is not blurred - that made it the containing block of the queue's sheet")
    ok("html.pmob main{overflow:visible" in ui and "html.pmob,html.pmob body{height:auto" in ui,
       "the page scrolls as one document, so the browser's own bars fold away")
    apply_ = jsfn(ui, "mobApply")
    ok("VIRT.scroller=null" in apply_ and "virtTopForget()" in apply_ and "renderGrid(true)" in apply_,
       "...and the virtualized grid re-finds its scroller whenever the shell turns on or off")
    ok("sub.insertBefore(search,sub.firstChild)" in apply_
       and "header.insertBefore(search,brand.nextSibling)" in apply_,
       "search moves into the scrolling part on a phone and back into the header after it")
    nav = ui.split('<nav id="mobNav"', 1)[1].split("</nav>", 1)[0] if '<nav id="mobNav"' in ui else ""
    ok(all(('data-m="%s"' % k) in nav for k in ("lib", "queue", "phb", "send", "settings")),
       "the tab bar has its five places")
    for f in ("renderQueue", "pushPanel", "closeTopPanel", "dockShow", "openDock"):
        ok("mobSync()" in jsfn(ui, f), "%s keeps the tab bar true" % f)
    ok("qopen" in ui.split("function dockHide", 1)[1][:900] if "function dockHide" in ui else False,
       "...and closing the queue takes its sheet away")
    ok("cmClose(false)" in jsfn(ui, "setLang") and "html.pmob{overscroll-behavior-y:contain}" in ui,
       "no pull-to-refresh on a phone - it would stop every upload mid-way")
    ok('<link rel="manifest" href="assets/manifest.json">' in ui
       and 'name="apple-mobile-web-app-capable"' in ui,
       "add to home screen opens it as an app on both phones")
    man = json.load(io.open(os.path.join(ROOT, "web", "assets", "manifest.json"), encoding="utf-8"))
    ok(man.get("display") == "standalone" and man.get("start_url") == "../"
       and any(i.get("sizes") == "512x512" for i in man.get("icons") or []),
       "...with a manifest that starts at the app and carries a 512px icon")

    # ---- SEND FROM THIS DEVICE: its decisions, run ----------------------------------------------
    # 3.99.4: a file is classified by its NAME first (sendKind) and then by its own BYTES
    # (sendAnalyze), and sendPlan decides - per console - where it goes, or why it must not go at all.
    # Run here in node against the page's real functions and constants, with a fake console.
    fns = ["sendKind", "sendBackupDir", "sendFolderOk", "sendSafeName", "sendExt", "sendPlat",
           "sendConsoles", "sendCon", "sendNewer", "sendDefaultDrive", "sendFree", "sendPlan",
           "verNewer", "phbVerSame"]
    src = []
    for f in fns:
        fs = jsfn(ui, f)
        ok(bool(fs), "Send has %s()" % f)
        src.append(fs)
    consts = []
    for name in ("SEND_BACKUP", "SEND_CHEAT"):
        m = re.search(r"^var " + name + r"=[^\n]*;$", ui, re.M)
        ok(bool(m), "the page defines %s" % name)
        consts.append(m.group(0) if m else "")
    m = re.search(r"^var SEND_ROMS=\{.*?^\};$", ui, re.M | re.S)
    ok(bool(m), "the page lists where each emulator reads its games")
    consts.append(m.group(0) if m else "var SEND_ROMS={ps4:[],ps5:[]};")
    js = ("var state={consoles:[{id:'ps5',ip:'10.1.1.5',platform:'PS5'},{id:'ps4',ip:'10.1.1.4',platform:'PS4'}]};\n"
          "function t(k){return k;} function tsub(k,o){return k+(o?JSON.stringify(o):'');}\n"
          "var SEND={files:[],cid:'ps5',drive:'',folder:'/data/pkg-mutant-shop/uploads',info:{}};\n"
          + "\n".join(consts) + "\n" + "\n".join(src) + "\n" +
          r"""
var devs5=[{id:'internal',free:5e11},{id:'ext1',free:8e11}];
SEND.info.ps5={ok:true,ver:'3.99.4',hb:'/data/pkg-mutant-shop/homebrews',hbRoot:'/mnt/ext1/homebrew',devs:devs5,
  lib:{PPSA01111:{v:'01.000.000'}},drop:'/data/pkg-mutant-shop/cheats/incoming'};
SEND.info.ps4={ok:true,ver:'3.99.4',hb:'/data/pkg-mutant-shop/homebrews',hbRoot:'',devs:[{id:'internal',free:4e11}],
  lib:{CUSA00001:{v:'01.00'},MRCH00033:{v:'1.0'}},drop:'/data/pkg-mutant-shop/cheats/incoming'};
function plan(cid,it){ SEND.cid=cid; it.size=it.size||1000; sendPlan(it);
  return {err:it.err,note:it.note,dest:it.dest,go:it.go,skip:!!it.skip,where:it.where||''}; }
var o={
 kind:['Game.PKG','b.ffpfsc','c.exfat','d.elf','e.BIN','rom.iso','save.zip','noext','x.shn','y.MC4'].map(sendKind),
 dir:['ext1','usb3','USB0','internal','','ext9'].map(sendBackupDir),
 folder:['/data/x','data/x','/data/../etc','/mnt/usb0/roms','','/system/x','/user/download/a','/mnt/ext1/x'].map(sendFolderOk),
 name:['a/b.pkg','..hidden','  x.iso','ok name (1).pkg',''].map(sendSafeName),
 ps5pkgOnPs4:plan('ps4',{kind:'pkg',name:'g.pkg',meta:{plat:'ps5',tid:'PPSA02222',cat:'base'}}),
 updNoBase:plan('ps4',{kind:'pkg',name:'u.pkg',meta:{plat:'ps4',tid:'CUSA09999',cat:'update'}}),
 updWithBase:plan('ps4',{kind:'pkg',name:'u.pkg',meta:{plat:'ps4',tid:'CUSA00001',cat:'update'}}),
 sameBase:plan('ps5',{kind:'pkg',name:'b.pkg',meta:{plat:'ps5',tid:'PPSA01111',cat:'base',ver:'01.000.000'}}),
 cut:plan('ps5',{kind:'pkg',name:'c.pkg',meta:{plat:'ps5',tid:'PPSA03333',cat:'base',cut:true}}),
 backupPs4:plan('ps4',{kind:'backup',name:'g.ffpkg',meta:{}}),
 backupPs5:plan('ps5',{kind:'backup',name:'g.ffpkg',meta:{}}),
 elfPs4:plan('ps4',{kind:'payload',name:'tool.elf',meta:{}}),
 elfPs5:plan('ps5',{kind:'payload',name:'tool.elf',meta:{}}),
 otherBuild:plan('ps5',{kind:'payload',name:'tool-ps4.elf',meta:{}}),
 cheat:plan('ps5',{kind:'cheat',name:'CUSA1.shn',meta:{}}),
 zipPs5:plan('ps5',{kind:'archive',name:'app.zip',meta:{}}),
 zipPs4:plan('ps4',{kind:'archive',name:'app.zip',meta:{}}),
 romPs4:plan('ps4',{kind:'rom',name:'game.iso',meta:{}}),
 romNoEmu:plan('ps5',{kind:'rom',name:'game.iso',meta:{}})
};
console.log(JSON.stringify(o));
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "Send's decisions run clean", r.stderr[:300])
    if r.returncode == 0:
        o = json.loads(r.stdout)
        ok(o["kind"] == ["pkg", "backup", "backup", "payload", "file", "file", "file", "file", "cheat", "cheat"],
           "by name: a package, a backup, a payload, a cheat file; .bin/.iso/.zip wait for their bytes",
           repr(o["kind"]))
        ok(o["dir"] == ["/mnt/ext1/homebrew", "/mnt/usb3/homebrew", "/mnt/usb0/homebrew",
                        "/data/homebrew", "/data/homebrew", "/data/homebrew"],
           "a backup lands where that drive's backups mount (the PC mount lane's own table)",
           repr(o["dir"]))
        ok(o["folder"] == [True, False, False, True, False, False, True, True],
           "a folder must be absolute, inside the console's own roots, and may not climb out with ..",
           repr(o["folder"]))
        ok(o["name"] == ["a_b.pkg", "hidden", "x.iso", "ok name (1).pkg", "file"],
           "a file name stays a name - no folders, no leading dots, never empty", repr(o["name"]))
        ok(o["ps5pkgOnPs4"]["err"] == "snd_err_ps5_on_ps4", "a PS5 package is refused for a PS4 before it is sent",
           repr(o["ps5pkgOnPs4"]))
        ok(o["updNoBase"]["err"].startswith("snd_err_no_base"),
           "an update whose game is not on that console is refused before it is sent", repr(o["updNoBase"]))
        ok(not o["updWithBase"]["err"] and o["updWithBase"]["dest"] == "/data/pkg-mutant-shop/homebrews/u.pkg",
           "...and goes to the console's install folder when the game is there", repr(o["updWithBase"]))
        ok(o["sameBase"]["skip"] and o["sameBase"]["note"] == "snd_note_installed",
           "the same version already installed is not sent again", repr(o["sameBase"]))
        ok(o["cut"]["err"] == "snd_err_cut", "a cut-short package is refused", repr(o["cut"]))
        ok(o["backupPs4"]["err"] == "snd_err_backup_ps4", "a PS4 is never sent a backup to mount",
           repr(o["backupPs4"]))
        ok(o["backupPs5"]["dest"] == "/mnt/ext1/homebrew/g.ffpkg",
           "a PS5 backup goes to the drive its backup service watches", repr(o["backupPs5"]))
        ok(o["elfPs4"]["dest"] == "/data/payloads/tool.elf",
           "a PS4 payload goes to /data/payloads", repr(o["elfPs4"]))
        ok(o["elfPs5"]["dest"] == "/data/pkg-mutant-shop/uploads/.incoming/tool.elf"
           and o["elfPs5"]["where"] == "snd_where_pldmgr",
           "a PS5 payload is staged and then placed in Payload Manager by the console", repr(o["elfPs5"]))
        ok(o["otherBuild"]["note"].startswith("snd_note_other_build"),
           "a payload named for the other console is pointed out", repr(o["otherBuild"]))
        ok(o["cheat"]["dest"] == "/data/pkg-mutant-shop/cheats/incoming/CUSA1.shn",
           "a cheat file goes into that console's cheat inbox", repr(o["cheat"]))
        ok(o["zipPs5"]["dest"] == "/data/pkg-mutant-shop/uploads/.incoming/app.zip" and o["zipPs5"]["go"] == "archive",
           "an app archive is unpacked by a PS5 that can do it", repr(o["zipPs5"]))
        ok(o["zipPs4"]["go"] == "file" and o["zipPs4"]["dest"] == "/data/pkg-mutant-shop/uploads/app.zip",
           "...and is kept as a file on a PS4", repr(o["zipPs4"]))
        ok(o["romPs4"]["dest"] == "/data/March33/games/game.iso",
           "a game image goes to the folder of an emulator that is installed", repr(o["romPs4"]))
        ok(o["romNoEmu"]["dest"] == "/data/pkg-mutant-shop/uploads/game.iso",
           "...and to the chosen folder when none is", repr(o["romNoEmu"]))
    snd = jsfn(ui, "sendAll")
    ok('"/api/install"' in snd and 'install_key:"local:"+job.path' in snd,
       "a package is installed from where it landed")
    ok("console:c.id" in snd and "sendInstallConsole(" in snd,
       "...through the PC's queue when a PC answers, the console's own install when not")
    ok("/api/payloads/place?src=" in snd and "/api/engine/fetch?archive=1&local=" in snd,
       "the console places a payload and unpacks an archive from where it landed")
    one = jsfn(ui, "sendUploadOnce")
    ok("x.upload.onprogress" in one and "/api/fs/write" in one and "&resume=1" in one and "&offset=" in one,
       "every file streams through /api/fs/write with a progress bar, and resumes")
    up = jsfn(ui, "sendUpload")
    ok('path+".part"' in up and "SEND_RETRY[" in up,
       "...a broken transfer asks the console what it kept and sends only the rest")
    pp = jsfn(ui, "sendPayloadPathOld")
    ok("/data/pldmgr/payloads/local/" in pp and "meta.json" in pp and "phbStem(" in pp,
       "an older PS5 gets the payload in Payload Manager's own slot for it, or a new one with its meta.json")
    ok("tk.cancel" in jsfn(ui, "cancelTask"), "stopping its queue row stops the upload")

    # ---- THE CONSOLES ANSWER THE PRE-CHECK -----------------------------------------------------
    for name, rel in (("PS5", "ps5-app/onconsole/server.c"), ("PS4", "ps4-app/onconsole/server_ps4.c")):
        c = io.open(os.path.join(ROOT, rel), encoding="utf-8").read()
        # Found by the answer's own headline: 3.99.4 moved the PS5's into preflight_answer() behind the
        # one request gate, and the dispatch line now reads `is_options`.
        at = c.find("THE BROWSER'S PRE-CHECK, answered")
        blk = c[at:at + 2200] if at >= 0 else ""
        ok("204 No Content" in blk and "Access-Control-Allow-Methods" in blk
           and "Access-Control-Allow-Headers: Content-Type, X-PMS-Request" in blk,
           "the %s answers the browser's OPTIONS pre-check, and approves the upload's own header" % name)
        ok('"OPTIONS ", 8)' in c, "...for a request that is an OPTIONS")
    print("test_phone_shell: %s (%d checks)" % ("FAIL" if _fails else "OK", _n[0]))
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
