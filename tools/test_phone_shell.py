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
    fns = ["sendKind", "sendBackupDir", "sendFolderOk", "sendSafeName"]
    src = []
    for f in fns:
        s = jsfn(ui, f)
        ok(bool(s), "Send has %s()" % f)
        src.append(s)
    js = ("var SEND_BACKUP=/\\.(ffpfsc|ffpkg|exfat|ffpfs|img)$/i, SEND_PAYLOAD=/\\.(elf|bin)$/i;\n"
          + "\n".join(src) + "\n"
          "console.log(JSON.stringify({\n"
          " kind:['Game.PKG','b.ffpfsc','c.exfat','d.elf','e.BIN','rom.iso','save.zip','noext'].map(sendKind),\n"
          " dir:['ext1','usb3','USB0','internal','','ext9'].map(sendBackupDir),\n"
          " folder:['/data/x','data/x','/data/../etc','/mnt/usb0/roms',''].map(sendFolderOk),\n"
          " name:['a/b.pkg','..hidden','  x.iso','ok name (1).pkg',''].map(sendSafeName)\n"
          "}));\n")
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
        ok(o["kind"] == ["pkg", "backup", "backup", "payload", "payload", "file", "file", "file"],
           "a package, a backup, a payload and anything else are told apart by name", repr(o["kind"]))
        ok(o["dir"] == ["/mnt/ext1/homebrew", "/mnt/usb3/homebrew", "/mnt/usb0/homebrew",
                        "/data/homebrew", "/data/homebrew", "/data/homebrew"],
           "a backup lands where that drive's backups mount (the PC mount lane's own table)",
           repr(o["dir"]))
        ok(o["folder"] == [True, False, False, True, False],
           "a folder must be absolute and may not climb out with ..", repr(o["folder"]))
        ok(o["name"] == ["a_b.pkg", "hidden", "x.iso", "ok name (1).pkg", "file"],
           "a file name stays a name - no folders, no leading dots, never empty", repr(o["name"]))
    snd = jsfn(ui, "sendAll")
    ok('"/api/install"' in snd and '"local:"+w.path' in snd,
       "a package is installed from where it landed")
    ok("state.onConsole" in snd and "console:c.id" in snd,
       "...through the PC's queue when a PC answers, so it sits in the install queue")
    up = jsfn(ui, "sendUpload")
    ok("x.upload.onprogress" in up and "/api/fs/write?path=" in up,
       "every file streams through /api/fs/write with a progress bar")
    pp = jsfn(ui, "sendPayloadPath")
    ok("/data/pldmgr/payloads/local/" in pp and "meta.json" in pp and "phbStem(" in pp,
       "a PS5 payload lands in Payload Manager's own slot for it, or a new one with its meta.json")
    ok("tk.cancel" in jsfn(ui, "cancelTask"), "stopping its queue row stops the upload")

    # ---- THE CONSOLES ANSWER THE PRE-CHECK -----------------------------------------------------
    for name, rel in (("PS5", "ps5-app/onconsole/server.c"), ("PS4", "ps4-app/onconsole/server_ps4.c")):
        c = io.open(os.path.join(ROOT, rel), encoding="utf-8").read()
        blk = c.split('!strncmp(buf, "OPTIONS ", 8)', 1)[1][:1400] if 'strncmp(buf, "OPTIONS ", 8)' in c else ""
        ok("204 No Content" in blk and "Access-Control-Allow-Methods" in blk
           and "Access-Control-Allow-Headers: Content-Type" in blk,
           "the %s answers the browser's OPTIONS pre-check" % name)
    print("test_phone_shell: %s (%d checks)" % ("FAIL" if _fails else "OK", _n[0]))
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
