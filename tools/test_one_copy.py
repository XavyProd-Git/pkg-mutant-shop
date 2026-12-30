# -*- coding: utf-8 -*-
"""ONE COPY PER APP, ALSO WHEN IT HAS TO MOVE (the catalogue's app_root: MihawkOS, Playden).

An app that lives in one folder of the console is written there whatever folder its old copy is in, proven
there, and only then does the copy elsewhere go. What this file holds to it is the property that matters:
WHEREVER IT IS STOPPED, the console has one whole copy that it runs - or runs again after a restart.

  pc      the companion's real delivery, install branch, _install and mount lane, against a console made of a
          folder on this PC: its drives are real files, its file routes and its own-copy route follow the
          console's rules, and ShadowMountPlus is played by the rules of its source (a full scan every 15 s in its
          own folder order, a source left alone until it is 10 s old, the copy that is mounted kept while it
          is there, a link whose source went removed). Every write of the copy is made the last one, once.
  c       server.c's own title_keep_only, /api/game/dedupe and own-copy, archive_root_refusal and job_archive_step, with the
          real unpacker (shared/) on real archives, compiled with WSL's cc on a folder of this PC.
  page    web/index.html's duplicate question and its Send from this device, run by node.

    python tools/test_one_copy.py                everything (the c part says so and is left out without WSL)
    python tools/test_one_copy.py pc page        only the parts named

No console is contacted, and nothing outside temporary folders is written.
"""
# Each broken once in a copy of the tree - companion/server.py for the pc part, server.c for the c part, web/index.html for
# the page part - the edit asserted to match once, this file run there, and the check named watched going red:
# PERTURBED: the copy elsewhere is never cleared (_one_retire skipped) -> "pc: ...and it is there whole, the old copy is gone, and the mounter runs the new one"
# PERTURBED: the old copy cleared without proving the new one's sizes -> "pc: a new copy whose eboot.bin is not the size this PC wrote removes nothing"
# PERTURBED: the proof looks at eboot.bin alone -> "pc: a new copy whose sce_sys/param.json is not the size this PC wrote removes nothing"
# PERTURBED: _mount_confirm is content with the old link -> "pc: ...and it is there whole, the old copy is gone, and the mounter runs the new one"
# PERTURBED: "when it is closed" said of a row that nothing goes on with, or of none -> "pc: ...and a row that nothing goes on with promises nothing", "pc: opened during the copy"; of nobody's Install -> "pc: ...and so does an Install nobody will go on with"
# PERTURBED: the install branch does not ask whether the app runs -> "pc: the app itself runs at the press: nothing is sent and the row says so, why app-running"
# PERTURBED: the mount lane does not ask again at its turn -> "pc: opened while its row waited its turn: the row ends before anything is asked of the console"
# PERTURBED: _one_retire does not ask again before the removal -> "pc: opened during the copy: the new copy is there, the one that runs is not touched, the row says which is which"
# PERTURBED: an app opened while it was updated in its own folder waits for an old copy there is none of -> "pc: opened while it was updated in its own folder, with no copy elsewhere: there is nothing left to wait for"
# PERTURBED: the row says the old copy runs, whichever does -> "pc: opened during the copy: the new copy is there, the one that runs is not touched, the row says which is which"
# PERTURBED: a console that shows no folder is a copy that did not arrive whole (`or {}`) -> "pc: ...and one that goes quiet at the look at the new copy is not a copy that did not arrive whole"
# PERTURBED: a leftover elsewhere reads 'already the newest' -> "pc: current in its own folder with an older copy elsewhere is not 'already the newest': the leftover goes and nothing is copied"
# PERTURBED: clear_only believes the copy without comparing it -> "pc: ...a copy there that is a file short is written whole first"
# PERTURBED: _one_need compares names, not sizes -> "pc: ...a copy there that is one file of another build is written whole first"
# PERTURBED: clear_only is never set, so a stopped move copies everything again -> "pc: ...closed, the next delivery of the same release copies nothing again: it removes the old copy and ends done"
# PERTURBED: its own folder's bytes are only looked at when a copy lies elsewhere -> "pc: ...and so does the next Update: its own folder holds these very bytes"
# PERTURBED: the room is asked of the roomiest drive -> "pc: an Update with no room on the internal drive is refused before a byte is sent, and says which drive"
# PERTURBED: a drive with no room at all is not compared -> "pc: ...a full one as well (an Update)"
# PERTURBED: every folder app needs its whole size on the drive it is on -> "pc: an app with no folder of its own is copied over the one it has, and asks for no second one's room there"
# PERTURBED: what the folder holds already is charged again -> "pc: only the old copy is left to remove: no room is asked for, the new one has used it"
# PERTURBED: the last step of a move asks for room to work in -> "pc: only the old copy is left to remove: no room is asked for, the new one has used it"
# PERTURBED: a forced press skips the room check -> "pc: a forced send from its tile with no room on the internal drive is refused before a byte is sent, and says which drive"
# PERTURBED: the destination is this PC's drive map -> "pc: with this PC's setting sending the internal drive elsewhere it still goes to /data/homebrew"
# PERTURBED: every folder app is cleared elsewhere -> "pc: an app with no folder of its own is updated in /mnt/usb0/homebrew, where it is, though no drive of this PC's settings leads there"
# PERTURBED: /api/install passes a page's _root and _one on -> "pc: a page cannot name a folder, nor have a title's other copies removed, through /api/install"
# PERTURBED: a console that answers ok and leaves the copy is believed -> "pc: a console that says ok and leaves the old copy where it is is not believed"
# PERTURBED: no answer in time is a no -> "pc: the console did not answer in time but did it: read off its folders, and done"
# PERTURBED: a console that shows none of its folders has a read-only drive -> "pc: a console that is gone quiet while it removes the old copy: the row says that, not that a drive is read-only"
# PERTURBED: Cancel is not looked at while the removal is waited for -> "pc: a console that is gone quiet, and Cancel while it removes the old copy: the row says that, not that a drive is read-only"
# PERTURBED: only a copy with an eboot.bin is looked for -> "pc: an old copy that was half removed, its eboot.bin gone: Retry takes the rest"
# PERTURBED: a console that went off is waited for folder by folder -> "pc: ...a console that went off is not waited for folder by folder"
# PERTURBED: USB copies are not seen -> "pc: the other folders are the console's own list, USB drives included"
# PERTURBED: a folder the console removes from is not looked into -> "pc: ...the very folders server.c removes from (HOMEBREW_ROOTS)"
# PERTURBED: the PC clears by the wide route again -> "pc: ...and it is there whole, the old copy is gone, and the mounter runs the new one"
# PERTURBED: the copy in its own folder stays a title while it is written over -> "pc: stopped at any file of the copy (the old one: both)"
# PERTURBED: a shop without the route is sent the app all the same -> "pc: a copy elsewhere and a shop that cannot take it away: nothing is sent, and the row says what to update first"
# PERTURBED: a shop without the route is sent the app at the row's turn -> "pc: ...and one that appears elsewhere before its turn is said as well, and stays"
# PERTURBED: an old shop's row blames the drive -> "pc: ...and one that appears elsewhere during the copy is said as well, and stays"
# PERTURBED: only the copy in its own folder says which version the console has -> "pc: a newer copy in another folder (named by the journal): an Update keeps it, and says so"
# PERTURBED: the tile's press looks at the copy in its own folder alone -> "pc: a newer copy in another folder (named by the journal): an Update keeps it, and says so"
# PERTURBED: a newer copy is not looked for at the row's turn -> "pc: ...put there while the row waited its turn: nothing is copied and nothing goes"
# PERTURBED: a newer copy is not looked for before the removal -> "pc: ...put there during the copy: it is not removed, and it is the one that runs"
# PERTURBED: a press that is no Update's puts the older one there -> "pc: ...and so do a delivery that is no Update's and the tile's Send again"
# PERTURBED: an older page's second press not read -> t_pc_newer_elsewhere ends in an error: it queued nothing
# PERTURBED: a newer copy that only the note names is not seen [companion/payloads.py] -> "pc: a newer copy in another folder (named by the note): an Update keeps it, and says so"
# PERTURBED: a newer copy that only the journal names is not seen [companion/payloads.py] -> "pc: a newer copy in another folder (named by the journal): an Update keeps it, and says so"
# PERTURBED: any named copy is a newer one [companion/payloads.py] -> "pc: ...so the next Update has nothing to do"
# PERTURBED: the mounter is never started again -> "pc: a mounter that does not change over is started again, once, and then runs the new copy"
# PERTURBED: the mounter is started again only by the run that moved the app -> "pc: ...that game closed, Retry starts it again, and copies nothing"
# PERTURBED: the mounter is started again also while a game runs -> "pc: ...never while another game is on screen: then the row says what is there and when it changes"
# PERTURBED: the mounter is started again whatever mounter runs -> "pc: ...never while it is not ShadowMountPlus that runs: then the row says what is there and when it changes"
# PERTURBED: a copy of the user's own that is mounted instead is the app's old one -> "pc: ...a copy of the user's own, under a name of its own, that is mounted instead is named, and left"
# PERTURBED: the copy goes under the folder's name on this PC -> "pc: a folder called something else on this PC still lands under the title id the app looks for"
# PERTURBED: a row whose app runs reads 'did not get onto' -> "pc: ...and the download row that asked for it says that, never that it did not get there"
# PERTURBED: a row whose newer copy was kept reads 'did not get onto' -> "pc: ...and the download row says that it was kept"
# PERTURBED: eboot.bin and param.json copied in folder order -> "pc: ...its eboot.bin and param.json were written last, and the console was asked to take the copy elsewhere away once, after them"
# PERTURBED: title_keep_only: the running guard dropped -> "c: nothing goes while that title runs"
# PERTURBED: title_keep_only: what runs is asked before the copies are counted -> "c: ...with no copy elsewhere there is no old one to speak of"
# PERTURBED: title_runs asks running_game alone -> "c: Playden (FAKE77031) running is seen, asked of the system at that moment"
# PERTURBED: title_runs out of the three-second memory -> "c: Playden (FAKE77031) running is seen, asked of the system at that moment"
# PERTURBED: only CUSA and PPSA folders are copies -> "c: Playden (FAKE77031) running is seen, asked of the system at that moment"
# PERTURBED: a folder that begins with the id is a copy -> "c: ...and its other copies are found by the folder's name, a USB drive's too"
# PERTURBED: any word is a title id -> "c: a word that is no title id finds no folder"
# PERTURBED: keep= is not held to the scan -> "c: a keep= that is not a copy it found is refused, and nothing goes"
# PERTURBED: removal goes on when the kept copy is gone -> "c: the kept copy gone in the middle (its drive was pulled): nothing else is removed"
# PERTURBED: param.json does not go first -> "c: ...its param.json first of all: what is left when the console is switched off is no title"
# PERTURBED: remove_tree enters a mounted folder -> "c: a folder something else is mounted on is never entered: those are the user's files"
# PERTURBED: remove_tree stops at eight -> "c: an app thirteen folders deep goes whole (RetroArch's is eleven)"
# PERTURBED: what each app folder is is not looked at again -> "c: ...which build each app folder is, and what it weighs, is looked at again at once"
# PERTURBED: an update takes what a person's 'clear the duplicate' takes -> "c: ...what only carries the id in its name is whoever's made it: nobody was asked, so it stays"
# PERTURBED: a person's 'clear the duplicate' takes only the app's own folders -> "c: ...and goes when a person presses 'clear the duplicate', as ever"
# PERTURBED: only a folder with an eboot.bin is the app's -> "c: ...what a stopped removal left, its eboot.bin and param.json gone, is still found and goes"
# PERTURBED: the old copy goes for a new one that is not whole -> "c: ...never for a new copy that is not whole"
# PERTURBED: the old copy goes for a new one that is not there -> "c: ...nor for one that is not there at all"
# PERTURBED: the old copy goes for a new one that is not whole any more -> "c: ...and it ends when the new copy is not whole any more"
# PERTURBED: own-copy asks for no mark -> "c: own-copy with no mark of the shop's own page: refused, nothing goes"
# PERTURBED: own-copy is in no table of the routes that change something -> "c: own-copy is served by the POST handler alone, is in the table of the routes that change something, and the console says that it has it (caps.own_copy)"
# PERTURBED: the console does not say that it has own-copy -> "c: own-copy is served by the POST handler alone, is in the table of the routes that change something, and the console says that it has it (caps.own_copy)"
# PERTURBED: begin does not ask whether the app runs -> "c: ...its begin neither"
# PERTURBED: begin sets the only whole copy aside -> "c: ...and stays one when it is the only whole copy there is"
# PERTURBED: begin sets nothing aside -> "c: begin: with a whole copy elsewhere the one in /data/homebrew is no title before it is written over"
# PERTURBED: the job writes over a title -> "c: a copy in both folders, and the release stops half way: the mixture in /data/homebrew is no title, the whole copy elsewhere is"
# PERTURBED: the copy is set aside for an archive that is refused -> "c: ...an archive that is refused changes nothing in either"
# PERTURBED: a copy in the console's own root refuses the archive again -> "c: /data/homebrew takes an app whose old copy is in the console's own folder"
# PERTURBED: the archive is refused whatever runs -> "c: ...another one running is no reason"
# PERTURBED: the job unpacks under a running app -> "c: opened while the release was downloading: nothing is unpacked, and the job says why"
# PERTURBED: the job leaves the old copy -> "c: a release opened on the console: whole in /data/homebrew, and the old copy on the other drive is gone"
# PERTURBED: the job clears the old copy before it unpacks -> "c: ...the row says so and the release is recorded"
# PERTURBED: the job clears for every folder -> "c: an app opened into any other folder removes nothing"
# PERTURBED: the unpacker writes in the archive's order (shared/pms_install.h) -> "c: ...every other file first, then eboot.bin, then sce_sys/param.json, whatever the archive's order"
# PERTURBED: one folder under two names is two copies -> "c: one folder under two names is one copy: an update removes nothing of it"
# PERTURBED: a second name of the app's own folder is the one it is known by -> "c: one folder under two names is one copy: an update removes nothing of it"
# PERTURBED: the console's word that it is one folder is not heard -> "pc: ...one that says it is one folder under two names is"
# PERTURBED: clearDuplicate names no copy -> "page: 'clear the duplicate' of an app that has to be in /data/homebrew keeps the copy there, and asks that"
# PERTURBED: clearDuplicate names the copy though it is not there -> "page: ...and a copy that is not there is not named"
# PERTURBED: clearDuplicate asks without the catalogue -> "page: ...nothing is asked of the console when the catalogue cannot be read, or the person says no"
# PERTURBED: eboot.bin and param.json are written with a file missing -> "page: one file did not arrive: no eboot.bin, no param.json and nothing cleared, and their rows say what they wait for"
# PERTURBED: the phone's folder is judged by the rows that are left -> "page: ...one file of it alone, the rest taken out of the list, clears nothing"
# PERTURBED: what arrived counts for every console -> "page: an app folder from this device goes into its own folder: the console is told first, eboot.bin and then param.json go last, and then the copy elsewhere"
# PERTURBED: the clean-up walks every row there is -> "page: ...the next file, to another console, has nothing to do with that app"
# PERTURBED: a file put back into the list is a plain file -> "page: ...the folder picked again: that one file goes where the app is, and the rest after it"
# PERTURBED: the title id is looked for among the files just added -> "page: ...the folder picked again: that one file goes where the app is, and the rest after it"
# PERTURBED: another build's unsent files stay in the list -> "page: another build picked under the same name: the files of the one before that were not sent are not sent any more"
# PERTURBED: the console is not told before the first file -> "page: an app folder from this device goes into its own folder: the console is told first, eboot.bin and then param.json go last, and then the copy elsewhere"
# PERTURBED: the console's no to the first question is not heard -> "page: the app runs on the console: nothing is written, and each row says to close it"
# PERTURBED: the two questions carry no mark -> "page: an app folder from this device goes into its own folder: the console is told first, eboot.bin and then param.json go last, and then the copy elsewhere"
# PERTURBED: the phone's own files in any order -> "page: an app folder from this device goes into its own folder: the console is told first, eboot.bin and then param.json go last, and then the copy elsewhere"
# PERTURBED: a .zip is uploaded to a console that will refuse it -> "page: a console whose shop cannot take the copy elsewhere away: said before a byte is sent, for the folder and the .zip"
# PERTURBED: a folder is sent to a console that cannot take the copy elsewhere away -> "page: a console whose shop cannot take the copy elsewhere away: said before a byte is sent, for the folder and the .zip"
# PERTURBED: an old shop takes no app there at all -> "page: ...with no copy elsewhere it goes there, and nothing is asked that it does not know"
# PERTURBED: a .zip opens into the console's own folder -> "page: its .zip is opened into that folder by the console, which sees to the rest by itself"
# PERTURBED: an old copy that would not go is not said -> "page: ...an old copy that would not go is said"
import hashlib
import io
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
_CFG_DIR = tempfile.mkdtemp(prefix="pms-onecopy-cfg-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
os.environ["PMS_TEST_MODE"] = "1"
sys.path.insert(0, os.path.join(ROOT, "companion"))
sys.path.insert(0, HERE)
import server as S                                                  # noqa: E402
from ps4_sync_cheat_core import defn, region                        # noqa: E402
P = S.payload_engine

SERVER_C = os.environ.get("PMS_SERVER_C") or os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
SHARED = os.environ.get("PMS_SHARED_DIR") or os.path.join(ROOT, "shared")
PAGE = os.environ.get("PMS_PAGE") or os.path.join(ROOT, "web", "index.html")

fails, n = [], [0]


def ok(cond, what, why=""):
    n[0] += 1
    if not cond:
        fails.append(what)
        print("  FAIL: %s%s" % (what, (" - " + str(why)[:700]) if why else ""))
    return bool(cond)


def _no_network(url, *a, **k):
    raise OSError("test_one_copy: no network (%s)" % (getattr(url, "full_url", url),))


P.urllib.request.urlopen = _no_network
S.urllib.request.urlopen = _no_network

TMP = tempfile.mkdtemp(prefix="pms-onecopy-")
HB, EXT, USB = "/data/homebrew", "/mnt/ext1/homebrew", "/mnt/usb0/homebrew"


def sha(b):
    return hashlib.sha256(b).hexdigest()


# =================================================================================================================
# The console
# =================================================================================================================
CLOCK = [time.time()]
SEQ = itertools.count(1)


class Con(object):
    """A PS5's drives, its shop's file and own-copy routes, its /api/payloads answer - and ShadowMountPlus."""
    SCAN = (HB, EXT, USB)                     # ShadowMountPlus's own folder order
    LISTS = (EXT, HB, USB)                    # ...and the shop's (apps_fp)

    def __init__(self, label):
        self.dir = os.path.join(TMP, "con-%s-%d" % (label, next(SEQ)))
        os.makedirs(self.dir)
        self.game, self.live, self.apps, self.taken = "", {"shadowmountplus", "kstuff"}, set(), {}
        self.log, self.asked, self.toasts, self.restarts = [], [], 0, 0
        self.on_write = self.on_ask = None
        self.caps, self.rv = {"own_copy": 1}, {}         # rv: {eboot sha: the release the journal names it}
        self.relinks = True                   # False: the mounter sleeps until it is started again
        self.last_scan, self.born = 0.0, {}
        self.linked = False                   # True: /data/homebrew is a link to the M.2's folder
        self.free = {"internal": 72 << 30, "ext1": 800 << 30}
        self.dead = False

    def p(self, path):
        return os.path.join(self.dir, *path.strip("/").split("/"))

    # ---- what is on the drives
    def put(self, root, tid, files, old=True):
        for name, data in files.items():
            f = self.p("%s/%s/%s" % (root, tid, name))
            os.makedirs(os.path.dirname(f), exist_ok=True)
            with io.open(f, "wb") as h:
                h.write(data)
        self.born[(root, tid)] = 0.0 if old else CLOCK[0]
        self.apps.add(tid)

    def tree(self, root, tid):
        at, out = self.p("%s/%s" % (root, tid)), {}
        for dp, _dn, fns in os.walk(at):
            for fn in fns:
                with io.open(os.path.join(dp, fn), "rb") as h:
                    out[os.path.relpath(os.path.join(dp, fn), at).replace("\\", "/")] = h.read()
        return out

    def link(self, tid, to=None):
        f = self.p("/user/app/%s/mount.lnk" % tid)
        if to is not None:
            os.makedirs(os.path.dirname(f), exist_ok=True)
            if to:
                with io.open(f, "w", encoding="utf-8") as h:
                    h.write(to)
            elif os.path.exists(f):
                os.remove(f)
        return io.open(f, encoding="utf-8").read() if os.path.exists(f) else ""

    # ---- ShadowMountPlus, by its source: cleanup_mount_links, then the candidates in its folder order
    def _is(self, path, name):
        return os.path.isfile(self.p(path + "/" + name))

    def scan(self):
        self.last_scan = CLOCK[0]
        for tid in sorted(self.apps):
            at = self.link(tid)
            if at and not self._is(at, "eboot.bin"):
                self.link(tid, "")
                at = ""
            for root in self.SCAN:
                src = "%s/%s" % (root, tid)
                if not self._is(src, "sce_sys/param.json"):
                    continue
                if at == src:
                    break
                if at and self._is(at, "sce_sys/param.json"):
                    self.toasts += 1                          # "Duplicate ... ignored", the mounted one stays
                    continue
                if CLOCK[0] - self.born.get((root, tid), 0.0) < 10 or not self._is(src, "eboot.bin"):
                    continue
                self.link(tid, src)
                break

    def boot(self):
        """The console is restarted: the mounter begins with nothing mounted."""
        for tid in self.apps:
            self.link(tid, "")
        self.game = ""
        CLOCK[0] += 60
        self.scan()

    def tick(self, secs):
        end = CLOCK[0] + secs
        while CLOCK[0] < end:
            CLOCK[0] = min(end, CLOCK[0] + 1)
            if self.relinks and CLOCK[0] - self.last_scan >= 15:
                self.scan()

    # ---- the shop
    def doc(self):
        fps = []
        for root in self.LISTS:
            at = self.p(root)
            for tid in sorted(os.listdir(at)) if os.path.isdir(at) else []:
                e = self.p("%s/%s/eboot.bin" % (root, tid))
                if os.path.isfile(e):
                    b = io.open(e, "rb").read()
                    fps.append({"t": tid, "root": root, "s": len(b), "m": 5, "sha": sha(b), "rv": self.rv.get(sha(b), "")})
        return {"ok": True, "on_console": True, "platform": "PS5", "console": "cid5", "shop_version": "4.0.0", "api": 2,
                "sig": "s", "usig": "u", "boot": 1, "up": 600, "fp_pending": 0, "game": self.game, "busy": 0, "job": None,
                "restarts": [], "hb_root": EXT, "caps": dict(self.caps),
                "state": {"live": sorted(self.live), "live_asked": sorted(self.live), "have": [], "kept": [],
                          "taken": list(self.taken.values()), "apps": sorted(self.apps), "apps_fp": fps}}

    def folders(self, tid):
        """app_folders_for_tid: every homebrew folder's <TID>, whatever is in it."""
        return [r for r in (EXT, HB, USB) if os.path.isdir(self.p("%s/%s" % (r, tid)))]

    def whole(self, root, tid):
        return self._is("%s/%s" % (root, tid), "eboot.bin") and self._is("%s/%s" % (root, tid), "sce_sys/param.json")

    def own_copy(self, tid, begin):
        """POST /api/game/own-copy, by own_copy_begin and title_keep_only (the c part runs the real ones)."""
        if self.dead or "own_copy" not in self.caps:
            return None if self.dead else {"ok": False, "error": "not supported on console"}
        runs = {"ok": False, "why": "app-running", "error": "That app is running. Close it on the PS5 first."}
        others = [r for r in self.folders(tid) if r != HB]
        if begin:
            if self.game == tid:
                return runs
            aside = int(self.whole(HB, tid) and any(self.whole(r, tid) for r in others))
            if aside:
                os.remove(self.p("%s/%s/sce_sys/param.json" % (HB, tid)))
            return {"ok": True, "aside": aside}
        if not others or self.linked:
            return {"ok": True, "copies": 1, "removed": 0, "failed": 0, "freed": 0}
        if self.game == tid:
            return runs
        if not self.whole(HB, tid):
            return {"ok": False, "why": "not-whole", "error": "The new copy is not whole, so nothing was removed."}
        for r in others:
            shutil.rmtree(self.p("%s/%s" % (r, tid)))
        return {"ok": True, "copies": len(others) + 1, "removed": len(others), "failed": 0, "freed": 1}


class Bridge(S.Ps5Bridge):
    """The real bridge with the console's folder for a wire."""
    def __init__(self, con):
        S.Ps5Bridge.__init__(self, {"id": "ps5", "name": "PS5", "ip": "10.250.0.5", "platform": "ps5",
                                    "console_id": "cid5", "ftp_port": 2121}, CFG)
        self.con = con

    def up(self, *a, **k):
        return not self.con.dead

    def is_ps4(self):
        return False

    def kind_label(self):
        return "PS5"

    def ensure_register_path(self):
        self.con.log.append(("register",))
        return "already"

    def restart_shadowmount(self, wait=45):
        self.con.restarts += 1
        self.con.log.append(("restart",))
        self.con.relinks = True
        self.con.boot_smp = True
        self.con.scan()
        return "restarted"

    def console_apps(self, force=False):
        return None if self.con.dead else [{"title_id": t, "app_ver": "", "install_status": 0} for t in sorted(self.con.apps)]

    def invalidate_apps(self):
        pass

    def console_icon(self, tid, fresh=False):
        return True

    def already_installed(self, kind, tid, version="", content_id="", pkg_bytes=0):
        return "already mounted" if tid in self.con.apps else ""

    def fs_read(self, path, timeout=60):
        f = self.con.p(path)
        return io.open(f, "rb").read() if (os.path.isfile(f) and not self.con.dead) else None

    def fs_list(self, path, timeout=20):
        at = self.con.p(path)
        if self.con.dead or not os.path.isdir(at):
            return None
        return S._FsListing([{"name": x, "dir": os.path.isdir(os.path.join(at, x)),
                              "size": 0 if os.path.isdir(os.path.join(at, x)) else os.path.getsize(os.path.join(at, x))}
                             for x in sorted(os.listdir(at))])

    def fs_mkdir(self, path, timeout=15):
        if self.con.dead:
            return False
        os.makedirs(self.con.p(path), exist_ok=True)
        return True

    def fs_write(self, path, data, timeout=900, size=None):
        con = self.con
        n_ = sum(1 for x in con.log if x[0] == "write")
        what = con.on_write(n_, path) if con.on_write else None
        if what == "broken" or con.dead:
            raise IOError("the connection broke")
        if what == "full":
            return S.FsRefusal("no_space", "Not enough room on that drive.")
        body = b""
        while not isinstance(data, bytes):
            c = data.read(65536)
            if not c:
                break
            body += c
        f = con.p(path)
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with io.open(f, "wb") as h:
            h.write(body[:-1] if what == "cut" else body)
        m = re.match(r"^(.*/homebrew)/([A-Z]{4}\d{5})/sce_sys/", path)
        if m:
            con.born[(m.group(1), m.group(2))] = CLOCK[0]
        con.log.append(("write", path))
        con.tick(0.5)
        return True

    def _shop(self, path, timeout=30, data=None):
        con = self.con
        if con.dead:
            raise IOError("the console is not answering on the network")
        if path == "/api/devices":
            return {"ps5": [{"id": k, "label": {"internal": "Internal SSD", "ext1": "Extended Storage"}.get(k, k.upper()),
                             "detected": True, "free": v} for k, v in con.free.items()]}
        if path.startswith("/api/game/dedupe"):
            con.log.append(("dedupe", path))
            WIDE.append(path)                  # (the person's own "clear the duplicate": it takes what carries the id in its name)
        return {}


WIDE = []


class NoWorkQueue(S.Queue):
    def _grow_workers(self, n_):
        self._workers = n_


class Inline(object):
    """threading.Thread, run where it is started: the note a verdict writes is there when the lane returns."""
    def __init__(self, target=None, args=(), kwargs=None, daemon=None, name=None):
        self.run_ = lambda: target(*args, **(kwargs or {}))

    def start(self):
        self.run_()


CFG = {"queue": {"max_parallel": 1}, "companion": {"port": 8710}, "ftp": {"port": 2121},
       "consoles": [{"id": "ps5", "name": "PS5", "ip": "10.250.0.5", "platform": "ps5", "console_id": "cid5"}],
       "device": {"id": "test", "name": "TEST-PC"}}

with io.open(os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8") as _f:
    CAT = dict((i.get("title_id"), i) for i in json.load(_f)["items"] if i.get("app_root"))

V6 = {"eboot.bin": b"MIHAWK v6", "sce_sys/param.json": b'{"titleId":"PPSA99170","v":6}', "assets/a.pak": b"six" * 40,
      "old-only.txt": b"gone in v10"}
V10 = {"eboot.bin": b"MIHAWK v10 ebootbin", "sce_sys/param.json": b'{"titleId":"PPSA99170","contentVersion":"01.006.000"}',
       "sce_sys/icon0.png": b"PNG", "assets/a.pak": b"ten" * 50, "assets/deep/er/b.pak": b"B" * 33,
       "runtime-pieces/c.bin": b"C" * 70}
PLAYDEN = dict(V10, **{"sce_sys/param.json": b'{"titleId":"FAKE77031"}'})


class Rig(object):
    """One PC with one app folder and that console."""
    def __init__(self, label, tid="PPSA99170", files=V10, tag="v10.0.0-alpha-10", item=None, cfg=None, folder=None):
        self.con, self.tid, self.tag, self.files = Con(label), tid, tag, files
        cfg = dict(CFG, **(cfg or {}))
        self.local = os.path.join(TMP, "pc-%s-%d" % (label, next(SEQ)), folder or tid)
        for name, data in files.items():
            f = os.path.join(self.local, *name.split("/"))
            os.makedirs(os.path.dirname(f), exist_ok=True)
            with io.open(f, "wb") as h:
                h.write(data)
        self.it = dict(item or CAT[tid], id=tid, title_id=tid, shape="folder", kind="homebrew", platform="PS5", have=True,
                       file=tid, version=tag, version_from="release", app_version="01.00", superseded=False,
                       size=sum(len(x) for x in files.values()))
        self.it.pop("offer", None)
        self.b = Bridge(self.con)
        fleet = S.Fleet(cfg)
        fleet.bridges = {"ps5": self.b}
        self.q = NoWorkQueue(fleet, {}, cfg)
        srv = self.srv = type("Srv", (), {})()
        srv.cfg, srv.fleet, srv.queue, srv.pl_gen = cfg, fleet, self.q, 0
        srv.library = types.SimpleNamespace(file_registry={P.serve_key(self.it): self.local}, games=[], gen=0, scan=lambda: None,
                                            file_sizes={P.serve_key(self.it): self.it["size"]})
        srv._pl_child_facts = S.collections.OrderedDict()
        self.q.server = fleet.server = srv
        self.q.library = srv.library

    def __enter__(self):
        self.saved = []

        def put(obj, name, val):
            self.saved.append((obj, name, getattr(obj, name)))
            setattr(obj, name, val)

        def sleep(s):
            self.con.tick(s)
        put(time, "time", lambda: CLOCK[0])
        put(time, "sleep", sleep)
        fake = types.SimpleNamespace(**dict((k, getattr(threading, k)) for k in dir(threading)))
        fake.Thread = Inline
        put(S, "threading", fake)
        put(P, "console_state", lambda ip, timeout=6.0, **kw: None if self.con.dead else P.parse_console_doc(self.con.doc()))
        put(P, "console_record", lambda *a, **k: True)
        put(P, "live_catalog", lambda cfg, web: ({"items": [dict(self.it)]}, "sig"))
        put(P, "local_path", lambda cfg, it: self.local)
        put(P, "register_local", lambda reg, sizes, cfg, it: True)
        put(P, "known_versions", lambda root=None: {})
        put(P, "send_extras", lambda *a, **k: (True, "", 0))
        put(S, "remember_installed", lambda tid: None)

        def note(ip, path, post=False, timeout=8.0):
            if path.startswith("/api/payloads/taken?"):
                q = S.parse_qs(path.split("?", 1)[1])
                one = lambda k: (q.get(k) or [""])[0]                                     # noqa: E731
                self.con.taken[one("tid")] = {"t": one("tid").lower(), "v": one("tag"), "ns": one("sha"), "by": "pc",
                                              "eboot": one("eboot"), "m": 9}
                return 200, {"ok": True}
            m = re.match(r"^/api/game/own-copy\?tid=([A-Z]{4}\d{5})(&begin=1)?$", path)
            if m and post:
                tid, begin = m.group(1), bool(m.group(2))
                self.con.log.append(("begin" if begin else "clear", tid))
                if not begin:
                    self.con.asked.append(tid)
                try:
                    j = (self.con.on_ask(lambda: self.con.own_copy(tid, begin)) if self.con.on_ask and not begin
                         else self.con.own_copy(tid, begin))
                except IOError:
                    j = None
                return (200, j) if j is not None else (0, None)
            return 0, None
        put(P, "console_json", note)
        put(S, "ROOM_SPARE", 1 << 10)          # the little room to work in, beside files of a few bytes
        return self

    def __exit__(self, *a):
        for obj, name, val in reversed(self.saved):
            setattr(obj, name, val)

    def deliver(self, **kw):
        r = S._DetachedHandler(self.srv)._payloads_deliver(dict({"id": self.tid, "platform": "PS5", "console": "ps5",
                                                                 "tag": self.tag, "mode": "update"}, **kw))
        return r[0] if isinstance(r, tuple) else r

    def press(self, **kw):
        r = S._DetachedHandler(self.srv)._payloads_act("install", dict({"id": self.tid, "platform": "PS5",
                                                                        "console": "ps5"}, **kw))
        return r if isinstance(r, tuple) else (r, 200)

    def rows(self):
        return [t for t in self.q.tasks.values() if t.get("lane") == "mount"]

    def run(self, t=None):
        t = t or self.rows()[-1]
        if t["state"] not in ("queued",):
            self.q.retry(t["id"])
        t["state"] = "transferring"
        self.q._run_mount(t)
        return t

    def whole(self, root):
        have, want = self.con.tree(root, self.tid), self.files
        return all(have.get(k) == v for k, v in want.items())


def writes(con):
    return [x[1] for x in con.log if x[0] == "write"]


def runs_whole(con, tid, builds):
    """Is the copy the console runs one of `builds`, whole?"""
    at = con.link(tid)
    if not at:
        return False
    have = con.tree(*at.rsplit("/", 1))
    return any(all(have.get(k) == v for k, v in b.items()) for b in builds)


# =================================================================================================================
def t_pc_move():
    ok(sorted(CAT) == ["FAKE77031", "PPSA99170"] and all(i["app_root"] == HB for i in CAT.values()),
       "pc: the two apps the catalogue places are MihawkOS and Playden, both in /data/homebrew", sorted(CAT))
    for label, tid, files, old_root, name in (("mihawk", "PPSA99170", V10, EXT, "MihawkOS"),
                                              ("playden", "FAKE77031", PLAYDEN, USB, "Playden")):
        with Rig(label, tid, files) as r:
            con = r.con
            con.put(old_root, tid, dict(V6, **{"sce_sys/param.json": files["sce_sys/param.json"]}))
            con.put(EXT, "PPSA99810", {"eboot.bin": b"other", "sce_sys/param.json": b"{}"})
            con.put(HB, "PPSA99810", {"eboot.bin": b"other, again", "sce_sys/param.json": b"{}"})
            con.put("/data/ps5proton/prefixes", "mihawk", {"save.dat": b"the user's own"})
            con.scan()
            before = con.link(tid)
            d = r.deliver()
            st = [s for s in d.get("steps") or [] if s.get("k") == "deliver"]
            rows = r.rows()
            ok(before == "%s/%s" % (old_root, tid) and d.get("ok") and len(rows) == 1 and rows[0]["dest"] == HB
               and rows[0].get("one_copy") is True and st and st[0].get("state") == "queued"
               and "second copy" not in str(d.get("message")),
               "pc: %s in %s, an Update: one copy job, into /data/homebrew - no refusal and no question" % (name, old_root),
               (before, d, rows))
            t = r.run()
            w = writes(con)
            kinds = [x[0] for x in con.log]
            ok(t["state"] == "playable" and con.tree(HB, tid) == files and not os.path.exists(con.p("%s/%s" % (old_root, tid)))
               and con.link(tid) == "%s/%s" % (HB, tid),
               "pc: ...and it is there whole, the old copy is gone, and the mounter runs the new one",
               (t["state"], t.get("msg"), con.link(tid), sorted(con.tree(HB, tid))))
            ok(w[-2:] == ["%s/%s/eboot.bin" % (HB, tid), "%s/%s/sce_sys/param.json" % (HB, tid)]
               and con.asked == [tid] and kinds.index("clear") > max(
                   i for i, k in enumerate(kinds) if k == "write") and con.restarts == 0,
               "pc: ...its eboot.bin and param.json were written last, and the console was asked to take the copy elsewhere "
               "away once, after them", (w[-3:], con.asked, kinds))
            ok(con.tree("/data/ps5proton/prefixes", "mihawk") == {"save.dat": b"the user's own"}
               and con.tree(EXT, "PPSA99810") and con.tree(HB, "PPSA99810"),
               "pc: ...what it keeps outside its folder is untouched, and so is another title that lies in both folders")
            ok("The old copy on the other drive was removed" in t["msg"] and con.toasts == 0
               and (con.taken.get(tid) or {}).get("v") == r.tag
               and (con.taken.get(tid) or {}).get("eboot") == sha(files["eboot.bin"]),
               "pc: ...the row says the old copy went, no 'Duplicate' was shown, and the console records the release",
               (t["msg"], con.toasts, con.taken))
            con.log[:] = []
            d = r.deliver()
            ok(d.get("outcome") == "current" and len(r.rows()) == 1 and not con.log,
               "pc: ...so the next Update has nothing to do", d)


def t_pc_stopped_anywhere():
    """Every write of the copy is the last one, in each of three ways; then the console is restarted."""
    with Rig("count") as r:
        r.con.put(EXT, r.tid, V6)
        r.con.scan()
        r.deliver()
        r.run()
        total = len(writes(r.con))
    ok(total == len(V10), "pc: the copy writes every file of the release once", total)
    # WHERE THE OLD COPY IS: on the other drive alone; in both folders, the one elsewhere running (the second half of a
    # move was owed when the next release came); in both, its own running.
    for state0 in ("elsewhere", "both", "both, its own runs"):
        bad = []
        for how in ("broken", "full", "cancel"):
            for at in range(total):
                with Rig("stop-%s" % how) as r:
                    con = r.con
                    if state0 == "both, its own runs":
                        con.put(HB, r.tid, V6)
                        con.scan()
                        con.put(EXT, r.tid, V6)
                    else:
                        con.put(EXT, r.tid, V6)
                        con.scan()
                        if state0 == "both":
                            con.put(HB, r.tid, V6)
                    r.deliver()
                    t = r.rows()[0]

                    def stop(k, path, _how=how, _at=at, _t=t):
                        if k == _at:
                            if _how == "cancel":
                                _t["cancel"] = True
                                return None
                            return _how
                    con.on_write = stop
                    r.run()
                    old = con.tree(EXT, r.tid) == V6
                    now = runs_whole(con, r.tid, [V6]) or state0 == "both, its own runs"   # (until the mounter's next scan)
                    asked = list(con.asked)
                    con.tick(120)
                    later = runs_whole(con, r.tid, [V6, V10] if how == "cancel" and at == total - 1 else [V6])
                    con.boot()
                    # (cancelled while the last file went: all of it is there, and after a restart that copy runs)
                    boot = runs_whole(con, r.tid, [V6, V10])
                    state = t["state"]
                    con.on_write = None
                    t["cancel"] = False
                    r.run()
                    end = (t["state"], r.whole(HB), not os.path.exists(con.p("%s/%s" % (EXT, r.tid))),
                           con.link(r.tid) == HB + "/" + r.tid)
                    if not (old and now and later and boot and not asked and state in ("error", "canceled")
                            and end == ("playable", True, True, True)):
                        bad.append((how, at, old, now, later, boot, asked, state, end))
        ok(not bad, "pc: stopped at any file of the copy (the old one: %s) - the link breaks, the drive is full, Cancel - the old "
                    "copy is whole and runs, nothing was removed, a restarted console runs a whole copy, and Retry finishes the "
                    "move" % state0, bad[:3])
    for what in ("eboot.bin", "sce_sys/param.json"):
        with Rig("cut") as r:
            con = r.con
            con.put(EXT, r.tid, V6)
            con.scan()
            r.deliver()
            con.on_write = lambda k, path, _w=what: "cut" if path.endswith(r.tid + "/" + _w) else None
            t = r.run()
            ok(t["state"] == "error" and t.get("fail_reason") == "copy_not_whole" and not con.asked
               and con.tree(EXT, r.tid) == V6 and runs_whole(con, r.tid, [V6]),
               "pc: a new copy whose %s is not the size this PC wrote removes nothing" % what, (t["state"], t["msg"], con.asked))


def owes(r):
    """This copy is a press's: it is written down as owed, as every press of a person and every delivery is (tools/test_owed.py)."""
    S.pl_owed_press(r.srv, {"id": r.tid, "platform": "PS5", "title_id": r.tid, "title": "MihawkOS"}, "update", None, [{"fid": "ps5"}])


def t_pc_app_runs():
    said = "MihawkOS is running on the PS5. It is updated when it is closed."
    close = "MihawkOS is running on the PS5. Close it, then press again."
    with Rig("runs-press") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        con.game = r.tid
        d = r.deliver()
        st = [s for s in d.get("steps") or [] if s.get("k") == "deliver"]
        a, code = r.press(force=1)
        ok(d.get("outcome") == "skipped" and d.get("why") == "app-running" and d.get("message") == said and st
           and st[0].get("state") == "skipped" and st[0].get("why") == "app-running"
           and st[0].get("say") == "phb_upd_app_running" and st[0].get("args") == {"app": "MihawkOS", "console": "PS5"}
           and not r.rows() and not con.log,
           "pc: the app itself runs at the press: nothing is sent and the row says so, why app-running", d)
        # REWRITTEN 4.0.0: this press is nobody's here - a page that cannot follow a row, another PC's - so nothing is owed for it,
        # and "it is updated when it is closed" was never true of it. A tile's is owed (tools/test_owed.py, t_tile).
        ok(code == 409 and a.get("why") == "app-running" and a.get("message") == close and a.get("say") == "phb_close_first" and not r.rows(),
           "pc: ...and so does an Install nobody will go on with, which is told to close it and press again", (code, a))
        con.game = "PPSA00001"
        ok(r.deliver().get("outcome") == "delivered" and len(r.rows()) == 1,
           "pc: ...another game on screen holds nothing back")
    with Rig("runs-turn") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()
        owes(r)
        con.game = r.tid
        t = r.run()
        ok(t["state"] == "error" and t.get("why") == "app-running" and t.get("fail_reason") == "app_running"
           and t["msg"] == said and not con.log,
           "pc: opened while its row waited its turn: the row ends before anything is asked of the console - not even the "
           "mounter's setting", (t["state"], t["msg"], con.log))
    with Rig("runs-unowed") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()
        con.game = r.tid
        t = r.run()
        ok(t.get("why") == "app-running" and t["msg"] == close and not con.log,
           "pc: ...and a row that nothing goes on with promises nothing: close it, then press again", (t["state"], t["msg"], con.log))
    with Rig("runs-copy") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        d = r.deliver()
        owes(r)

        def opened(k, path):
            if k == 2:
                con.game = r.tid
        con.on_write = opened
        t = r.run()
        ok(t["state"] == "error" and t.get("why") == "app-running" and not con.asked and con.tree(EXT, r.tid) == V6
           and r.whole(HB) and con.link(r.tid) == EXT + "/" + r.tid
           and t["msg"] == "The new MihawkOS is on the PS5, but the app is running. Its old copy on the other drive goes when it "
                           "is closed.",
           "pc: opened during the copy: the new copy is there, the one that runs is not touched, the row says which is which",
           (t["state"], t["msg"], con.asked))
        fetch = {"id": "f", "lane": "fetch", "state": "playable", "msg": d["message"],
                 "phb": {"steps": json.loads(json.dumps(d["steps"])), "outcome": "delivered",
                         "per": {"ps5": {"outcome": "delivered", "message": d["message"]}}}}
        row = S._phb_settle_notes([fetch, dict(t)])[0]
        mine = [s for s in row["phb"]["steps"] if s.get("child")][0]
        ok(row["msg"] == t["msg"] and row["phb"]["per"]["ps5"]["message"] == t["msg"]
           and row["phb"]["per"]["ps5"]["outcome"] == "skipped" and mine.get("why") == "app-running"
           and mine.get("state") == "skipped" and "did not get onto" not in json.dumps(row),
           "pc: ...and the download row that asked for it says that, never that it did not get there", row)
        con.game, con.on_write = "", None
        con.log[:] = []
        d = r.deliver()
        rows = r.rows()
        t = r.run()
        ok(d.get("outcome") == "delivered" and len(rows) == 2 and rows[-1].get("clear_only") is True and not writes(con)
           and con.asked == [r.tid] and t["state"] == "playable" and r.whole(HB)
           and not os.path.exists(con.p(EXT + "/" + r.tid)) and con.link(r.tid) == HB + "/" + r.tid
           and (con.taken.get(r.tid) or {}).get("v") == r.tag,
           "pc: ...closed, the next delivery of the same release copies nothing again: it removes the old copy and ends done",
           (d, writes(con), t["state"], t["msg"]))
    with Rig("runs-ask") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()

        def late(go):
            con.game = r.tid                   # opened between this PC's last question and the console's own
            return go()
        con.on_ask = late
        t = r.run()
        ok(t["state"] == "error" and t.get("why") == "app-running" and con.tree(EXT, r.tid) == V6 and r.whole(HB),
           "pc: the console's own refusal - opened a moment before - reads the same", (t["state"], t["msg"]))


    with Rig("runs-own") as r:
        con = r.con
        con.put(HB, r.tid, V6)
        con.scan()
        r.deliver()
        con.on_write = lambda k, path: setattr(con, "game", r.tid) if k == 2 else None
        t = r.run()
        ok(t["state"] == "playable" and r.whole(HB) and "old copy" not in t["msg"] and not con.asked,
           "pc: opened while it was updated in its own folder, with no copy elsewhere: there is nothing left to wait for",
           (t["state"], t["msg"], con.asked))
    with Rig("runs-own-left") as r:
        con = r.con
        con.put(HB, r.tid, V6)
        con.scan()
        con.put(EXT, r.tid, dict((k, v) for k, v in V6.items() if k != "sce_sys/param.json"))       # what is left of a removal
        r.deliver()
        con.on_write = lambda k, path: setattr(con, "game", r.tid) if k == 2 else None
        t = r.run()
        ok(t["state"] == "error" and t.get("why") == "app-running" and con.link(r.tid) == HB + "/" + r.tid
           and "the app is running" in t["msg"] and "old copy is running" not in t["msg"],
           "pc: opened from its own folder while something is left elsewhere: the row does not say that the old one runs",
           (t["state"], t["msg"]))


def t_pc_both_folders():
    # THE RIGHT COPY IS THERE AND IS THE NEWEST; an older one lies elsewhere and is the one that runs.
    with Rig("left") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        con.put(HB, r.tid, V10)
        con.taken[r.tid] = {"t": r.tid.lower(), "v": r.tag, "ns": "", "by": "pc", "eboot": sha(V10["eboot.bin"]), "m": 9}
        d = r.deliver()
        t = r.run() if r.rows() else {}
        ok(d.get("outcome") == "delivered" and t.get("state") == "playable" and not writes(con)
           and con.asked == [r.tid] and con.tree(HB, r.tid) == V10
           and not os.path.exists(con.p(EXT + "/" + r.tid)) and con.link(r.tid) == HB + "/" + r.tid,
           "pc: current in its own folder with an older copy elsewhere is not 'already the newest': the leftover goes and "
           "nothing is copied", (d, t.get("state"), t.get("msg"), con.log))
    # ...BUT ONLY WHEN THE COPY THERE IS WHOLE: by this PC's folder, every file with its size.
    for what, files in (("a file short", dict((k, v) for k, v in V10.items() if k != "assets/deep/er/b.pak")),
                        ("one file of another build", dict(V10, **{"assets/a.pak": b"six" * 40})),
                        ("without its param.json", dict((k, v) for k, v in V10.items() if k != "sce_sys/param.json"))):
        with Rig("part") as r:
            con = r.con
            con.put(EXT, r.tid, V6)
            con.scan()
            con.put(HB, r.tid, files)
            con.taken[r.tid] = {"t": r.tid.lower(), "v": r.tag, "ns": "", "by": "pc", "eboot": sha(V10["eboot.bin"]), "m": 9}
            r.deliver()
            t = r.run()
            k = [x[0] for x in con.log]
            ok(t["state"] == "playable" and len(writes(con)) == len(V10) and k.index("clear") > max(
                i for i, x in enumerate(k) if x == "write") and con.tree(HB, r.tid) == V10
               and not os.path.exists(con.p(EXT + "/" + r.tid)),
               "pc: ...a copy there that is %s is written whole first" % what, (t["state"], t["msg"], k))
    with Rig("both-old") as r:
        con = r.con
        con.put(HB, r.tid, dict(V6, **{"mine.cfg": b"kept"}))
        con.put(EXT, r.tid, V6)
        con.scan()
        ok(con.link(r.tid) == HB + "/" + r.tid, "pc: (with nothing mounted yet the mounter takes /data/homebrew first)")
        r.deliver()
        t = r.run()
        ok(t["state"] == "playable" and r.whole(HB) and con.tree(HB, r.tid).get("mine.cfg") == b"kept"
           and not os.path.exists(con.p(EXT + "/" + r.tid)),
           "pc: an older copy in both folders: updated in its own, the other goes", (t["state"], t["msg"]))
    with Rig("wrong-place") as r:
        con = r.con
        con.put(EXT, r.tid, V10)
        con.scan()
        con.taken[r.tid] = {"t": r.tid.lower(), "v": r.tag, "ns": "", "by": "pc", "eboot": sha(V10["eboot.bin"]), "m": 9}
        d = r.deliver()
        t = r.run() if r.rows() else {}
        ok(t.get("state") == "playable" and con.tree(HB, r.tid) == V10 and not os.path.exists(con.p(EXT + "/" + r.tid)),
           "pc: the newest release in the wrong folder is moved as well", (d, t.get("msg")))
    with Rig("note") as r:
        con = r.con
        with io.open(os.path.join(r.local, P.RELEASE_NOTE), "w", encoding="utf-8") as h:
            h.write('{"tag":"v10.0.0-alpha-10"}')
        ok(con.put(HB, r.tid, V10) is None and r.q._one_need(r.b, HB, r.local, r.tid) == (True, 0),
           "pc: this PC's own note beside an unpacked release is no part of 'whole'")


def t_pc_old_stays():
    # THE CONSOLE CANNOT REMOVE IT (a read-only drive), or never says.
    with Rig("readonly") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()
        con.on_ask = lambda go: {"ok": False, "removed": 0, "failed": 1, "error": "The old copy could not be removed."}
        t = r.run()
        ok(t["state"] == "error" and t.get("fail_reason") == "old_copy_left" and t.get("why") == "old-copy-left" and r.whole(HB)
           and con.tree(EXT, r.tid) == V6 and "could not be removed" in t["msg"] and runs_whole(con, r.tid, [V6]),
           "pc: the old copy would not go: the row says so, the new copy stays and the old one runs", (t["state"], t["msg"]))
        con.on_ask = None
        con.log[:] = []
        t = r.run()
        ok(t["state"] == "playable" and not writes(con) and not os.path.exists(con.p(EXT + "/" + r.tid)),
           "pc: ...and its Retry begins there, not with the copy", (t["state"], t["msg"], con.log))
    with Rig("ok-but-there") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()
        con.on_ask = lambda go: {"ok": True, "removed": 0}
        t = r.run()
        ok(t["state"] == "error" and t.get("fail_reason") == "old_copy_left" and con.tree(EXT, r.tid) == V6,
           "pc: a console that says ok and leaves the old copy where it is is not believed", (t["state"], t["msg"]))
    with Rig("linked") as r:
        con = r.con
        con.put(EXT, r.tid, V10)
        con.put(HB, r.tid, V10)
        con.linked = True
        con.link(r.tid, HB + "/" + r.tid)
        r.deliver()
        t = r.run()
        ok(t["state"] == "playable" and r.whole(EXT) and "was removed" not in t["msg"],
           "pc: ...one that says it is one folder under two names is", (t["state"], t["msg"]))
    # HALF OF IT WENT - one file would not, or the console was switched off - and eboot.bin with it: no list names it now.
    for then in ("Retry", "the next Update"):
        with Rig("half") as r:
            con = r.con
            con.put(EXT, r.tid, V6)
            con.scan()
            r.deliver()

            def half(go):
                for x in ("sce_sys/param.json", "eboot.bin"):
                    os.remove(con.p("%s/%s/%s" % (EXT, r.tid, x)))
                os.rmdir(con.p("%s/%s/sce_sys" % (EXT, r.tid)))
                return {"ok": False, "removed": 0, "failed": 1, "error": "The old copy could not be removed."}
            con.on_ask = half
            t = r.run()
            one = (t["state"], t.get("why"), sorted(con.tree(EXT, r.tid)), [e["root"] for e in con.doc()["state"]["apps_fp"]])
            con.on_ask = None
            con.log[:] = []
            if then != "Retry":
                con.taken[r.tid] = {"t": r.tid.lower(), "v": r.tag, "ns": "", "by": "pc", "eboot": sha(V10["eboot.bin"]), "m": 9}
                r.deliver()
            t = r.run()
            ok(one == ("error", "old-copy-left", ["assets/a.pak", "old-only.txt"], [HB]) and t["state"] == "playable"
               and not os.path.exists(con.p(EXT + "/" + r.tid)) and not writes(con) and con.tree(HB, r.tid) == V10,
               "pc: an old copy that was half removed, its eboot.bin gone: %s takes the rest" % then,
               (one, t["state"], t["msg"], sorted(con.tree(EXT, r.tid))))
    with Rig("slow") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()

        def slow(go):
            go()
            raise IOError("timed out")
        con.on_ask = slow
        t = r.run()
        ok(t["state"] == "playable" and not os.path.exists(con.p(EXT + "/" + r.tid)) and con.link(r.tid) == HB + "/" + r.tid,
           "pc: the console did not answer in time but did it: read off its folders, and done", (t["state"], t["msg"]))
    with Rig("off") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()
        files = len(V10)

        def off(k, path):
            con.dead_next = k == files - 1
        con.on_write = off
        real = r.q._smp_cst

        def gone(bridge, force=False):
            if getattr(con, "dead_next", False):
                con.dead = True
            return real(bridge, force=force)
        r.q._smp_cst = gone
        t = r.run()
        ok(t["state"] == "error" and t.get("fail_reason") == "console_unreachable" and not con.asked
           and con.tree(EXT, r.tid) == V6, "pc: switched off before it could be asked: nothing was removed, and the row says so",
           (t["state"], t["msg"]))
    with Rig("off2") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()
        look = r.b.fs_list

        def dies(path, timeout=20):
            if path == HB + "/" + r.tid:
                con.dead = True
            return look(path, timeout=timeout)
        r.b.fs_list = dies
        t = r.run()
        ok(t["state"] == "error" and t.get("fail_reason") == "console_unreachable" and con.tree(EXT, r.tid) == V6,
           "pc: ...and one that goes quiet at the look at the new copy is not a copy that did not arrive whole", (t["state"], t["msg"]))


    for what, cancel in (("gone quiet", False), ("gone quiet, and Cancel", True)):
        with Rig("quiet") as r:
            con = r.con
            con.put(EXT, r.tid, V6)
            con.scan()
            r.deliver()
            t = r.rows()[0]

            def quiet(go):
                con.dead, t["cancel"] = True, cancel
                raise IOError("timed out")
            con.on_ask = quiet
            was = CLOCK[0]
            r.run(t)
            took = CLOCK[0] - was
            ok((t["state"] == "canceled" and took < 30) if cancel else (
                t["state"] == "error" and t.get("fail_reason") == "console_unreachable" and "read-only" not in t["msg"]),
               "pc: a console that is %s while it removes the old copy: the row says that, not that a drive is read-only" % what,
               (t["state"], t["msg"], took))


def t_pc_old_shop():
    """A console whose shop has no own-copy route: it is updated first, and half a move is never begun."""
    said = "Update PKG MUTANT SHOP on the PS5 first - the one there cannot do this."
    with Rig("old") as r:
        con = r.con
        con.caps = {}
        con.put(EXT, r.tid, V6)
        con.scan()
        d = r.deliver()
        st = [x for x in d.get("steps") or [] if x.get("k") == "deliver"]
        a, code = r.press(force=1)
        ok(d.get("outcome") == "skipped" and d.get("why") == "need-shop-update" and d.get("message") == said and st
           and st[0].get("state") == "skipped" and st[0].get("say") == "phb_upd_need_shop_update"
           and code == 409 and a.get("why") == "need-shop-update" and a.get("message") == said and not r.rows() and not con.log,
           "pc: a copy elsewhere and a shop that cannot take it away: nothing is sent, and the row says what to update first",
           (d, code, a))
    with Rig("old-first") as r:
        con = r.con
        con.caps = {}
        con.on_write = lambda k, path: con.apps.add(r.tid)
        r.deliver()
        t = r.run()
        ok(t["state"] == "playable" and r.whole(HB) and not con.asked, "pc: ...with no copy elsewhere it goes there as ever",
           (t["state"], t["msg"]))
    for when in (0, 2):
        with Rig("old-late") as r:
            con = r.con
            con.caps = {}
            r.deliver()
            con.on_write = lambda k, path: con.put(EXT, r.tid, V6) if k == when and not con.tree(EXT, r.tid) else None
            if not when:
                con.put(EXT, r.tid, V6)
                con.scan()
            t = r.run()
            ok(t["state"] == "error" and con.tree(EXT, r.tid) == V6 and "pdate PKG MUTANT SHOP on" in t["msg"]
               and t.get("why") == ("old-copy-left" if when else "need-shop-update") and bool(writes(con)) == bool(when),
               "pc: ...and one that appears elsewhere %s is said as well, and stays" % ("during the copy" if when else "before its turn"),
               (t["state"], t.get("why"), t["msg"], writes(con)))


V11 = dict(V10, **{"eboot.bin": b"MIHAWK v11 is a newer eboot", "assets/a.pak": b"elf" * 60})
TAG11 = "v11.0.0-alpha-1"


def t_pc_newer_elsewhere():
    """NOTHING GOES BACKWARDS: its own folder holds this PC's release, and a newer one lies elsewhere and runs - put there
    by a PC that does not know the app's folder, while the second half of a move was owed."""
    kept = "The PS5 has %s, newer than this release - it was kept." % TAG11
    stays = "The PS5 already has the newer %s, so nothing was sent." % TAG11

    def newer(con, tid, by):
        """...and what names it: the console's journal, or the note about its very bytes."""
        con.put(EXT, tid, V11)
        if by == "journal":
            con.rv = {sha(V11["eboot.bin"]): TAG11, sha(V10["eboot.bin"]): "v10.0.0-alpha-10"}
        else:
            con.taken[tid] = {"t": tid.lower(), "v": TAG11, "ns": "", "by": "pc", "eboot": sha(V11["eboot.bin"]), "m": 9}
    for by in ("journal", "note"):
        with Rig("newer-%s" % by) as r:
            con = r.con
            newer(con, r.tid, by)
            con.scan()
            con.put(HB, r.tid, V10)
            up, snd, (tile, code) = r.deliver(), r.deliver(mode="send"), r.press(force=1)
            ok(up.get("outcome") == "skipped" and up.get("why") == "console-newer" and up.get("message") == kept
               and not r.rows() and not con.log and con.tree(EXT, r.tid) == V11,
               "pc: a newer copy in another folder (named by the %s): an Update keeps it, and says so" % by, up)
            # REWRITTEN 4.0.0: both asked ("Press again to put the older one on it"). Nobody is asked: the newer one stays.
            ok(snd.get("why") == "console-newer" and snd.get("message") == kept and tile.get("ok") is True
               and tile.get("outcome") == "current" and tile.get("message") == stays and not r.rows() and con.tree(EXT, r.tid) == V11,
               "pc: ...and so do a delivery that is no Update's and the tile's Send again", (snd, code, tile))
            r.press(force=1, downgrade=1)
            t = r.run()
            ok(t["state"] == "playable" and con.tree(HB, r.tid) == V10 and not os.path.exists(con.p(EXT + "/" + r.tid)),
               "pc: ...but an older page's second press, which said yes to it, puts the older one there", (t["state"], t["msg"]))
    with Rig("newer-turn") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()
        newer(con, r.tid, "journal")
        t = r.run()
        ok(t["state"] == "error" and t.get("why") == "console-newer" and t["msg"] == kept and not con.log
           and runs_whole(con, r.tid, [V11]), "pc: ...put there while the row waited its turn: nothing is copied and nothing goes",
           (t["state"], t["msg"], con.log))
    with Rig("newer-copy") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        d = r.deliver()
        con.on_write = lambda k, path: newer(con, r.tid, "journal") if k == 2 else None
        t = r.run()
        row = S._phb_settle_notes([{"id": "f", "lane": "fetch", "state": "playable", "msg": d["message"], "phb": {
            "steps": json.loads(json.dumps(d["steps"])), "outcome": "delivered",
            "per": {"ps5": {"outcome": "delivered", "message": d["message"]}}}}, dict(t)])[0]
        ok(t["state"] == "error" and t.get("why") == "console-newer" and t["msg"] == kept and not con.asked
           and runs_whole(con, r.tid, [V11]) and con.link(r.tid) == EXT + "/" + r.tid,
           "pc: ...put there during the copy: it is not removed, and it is the one that runs", (t["state"], t["msg"], con.asked))
        ok(row["msg"] == kept and row["phb"]["per"]["ps5"]["outcome"] == "skipped" and "did not get onto" not in json.dumps(row),
           "pc: ...and the download row says that it was kept", row)
    with Rig("newer-own") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        con.rv = {sha(V6["eboot.bin"]): "v6.0.0-alpha-6"}
        r.deliver()
        t = r.run()
        ok(t["state"] == "playable" and not os.path.exists(con.p(EXT + "/" + r.tid)), "pc: ...an older one elsewhere goes, named or not",
           (t["state"], t["msg"]))


def t_pc_stopped_after():
    # THE CONSOLE IS SWITCHED OFF WHILE IT REMOVES THE OLD COPY: param.json went first (the c part), the rest half.
    with Rig("cut-removal") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()

        def cut(go):
            for x in ("sce_sys/param.json", "assets/a.pak"):
                os.remove(con.p("%s/%s/%s" % (EXT, r.tid, x)))
            con.dead = True
            raise IOError("the connection broke")
        con.on_ask = cut
        t = r.run()
        con.dead, con.on_ask = False, None
        con.boot()
        ok(t["state"] == "error" and con.link(r.tid) == HB + "/" + r.tid and runs_whole(con, r.tid, [V10]),
           "pc: the console switched off half way through removing the old copy: it starts with the new one, whole",
           (t["state"], t["msg"], con.link(r.tid)))
        t = r.run()
        ok(t["state"] == "playable" and not os.path.exists(con.p(EXT + "/" + r.tid)) and len(writes(con)) == len(V10),
           "pc: ...and Retry clears what is left of the old one, and copies nothing", (t["state"], t["msg"]))
    with Rig("cancel-last") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()
        t = r.rows()[0]

        def late(go):
            t["cancel"] = True
            return go()
        con.on_ask = late
        r.run(t)
        con.tick(60)
        ok(t["state"] == "canceled" and con.link(r.tid) == HB + "/" + r.tid and runs_whole(con, r.tid, [V10]),
           "pc: Cancel once the old copy has gone: the new one is whole, and the mounter runs it by itself", (t["state"], t["msg"]))


def t_pc_mounter():
    # THE OLD LINK IS NO VERDICT: registered and linked was true before a byte was sent.
    with Rig("asleep") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        con.relinks = False
        r.deliver()
        t = r.run()
        ok(t["state"] == "playable" and con.restarts == 1 and con.link(r.tid) == HB + "/" + r.tid,
           "pc: a mounter that does not change over is started again, once, and then runs the new copy",
           (t["state"], t["msg"], con.restarts, con.link(r.tid)))
    for what, change in (("another game is on screen", lambda c: setattr(c, "game", "PPSA00001")),
                         ("it is not ShadowMountPlus that runs", lambda c: c.live.discard("shadowmountplus"))):
        with Rig("asleep2") as r:
            con = r.con
            con.put(EXT, r.tid, V6)
            con.scan()
            con.relinks = False
            change(con)
            r.deliver()
            t = r.run()
            ok(t["state"] == "error" and con.restarts == 0 and t.get("fail_reason") == "mount_not_registered"
               and "has not switched to it yet" in t["msg"] and r.whole(HB),
               "pc: ...never while %s: then the row says what is there and when it changes" % what, (t["state"], t["msg"]))
    with Rig("asleep3") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        con.relinks, con.game = False, "PPSA00001"
        r.deliver()
        r.run()
        con.game = ""
        con.log[:] = []
        d = r.deliver()
        one = (d.get("outcome"), r.rows()[-1].get("clear_only"))
        t = r.run(r.rows()[0])
        ok(t["state"] == "playable" and con.restarts == 1 and con.link(r.tid) == HB + "/" + r.tid and not writes(con),
           "pc: ...that game closed, Retry starts it again, and copies nothing", (t["state"], t["msg"], con.restarts, con.log))
        ok(one == ("delivered", True), "pc: ...and so does the next Update: its own folder holds these very bytes", one)
    with Rig("named") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()
        keep = r.b.mount_source
        r.b.mount_source = lambda tid: HB + "/PPSA99170-mybackup"           # somebody's own copy, which the mounter found first
        t = r.run()
        r.b.mount_source = keep
        ok(t["state"] == "error" and "runs another copy of it, the folder PPSA99170-mybackup." in t["msg"] and "Clear the duplicate" in t["msg"],
           "pc: ...a copy of the user's own, under a name of its own, that is mounted instead is named, and left", (t["state"], t["msg"]))
    with Rig("first") as r:
        con = r.con

        def mounts(k, path):
            con.apps.add(r.tid)
        con.on_write = mounts
        r.deliver()
        t = r.run()
        ok(t["state"] == "playable" and con.link(r.tid) == HB + "/" + r.tid and con.restarts == 0
           and "was removed" not in t["msg"], "pc: a first copy is confirmed as ever, and says nothing about an old one",
           (t["state"], t["msg"]))
    with Rig("odd-link") as r:
        con = r.con
        con.put(HB, r.tid, V6)
        con.scan()
        keep = r.b.mount_source
        r.b.mount_source = lambda tid: "/mnt/shadowmnt/" + tid
        r.deliver()
        t = r.run()
        r.b.mount_source = keep
        ok(t["state"] == "playable" and r.whole(HB), "pc: with no other copy, a mounter that words its link its own way is "
                                                     "believed as it always was", (t["state"], t["msg"]))


def t_pc_places():
    # ROOM IS ASKED WHERE IT GOES: the whole new app on the internal drive, whatever the M.2 has.
    size = sum(len(x) for x in V10.values())
    for label, act in (("an Update", lambda r: r.deliver()), ("a forced send from its tile", lambda r: r.press(force=1)[0])):
        with Rig("room") as r:
            con = r.con
            con.put(EXT, r.tid, V6)
            con.scan()
            con.free = {"internal": size + S.ROOM_SPARE - 1, "ext1": 800 << 30}
            a = act(r)
            said = str(a.get("message"))
            ok(not r.rows() and said == "MihawkOS needs %s free on the PS5's Internal SSD, which has %s - free some space there."
               % (S.human_size(size + S.ROOM_SPARE), S.human_size(size + S.ROOM_SPARE - 1)) and not con.log,
               "pc: %s with no room on the internal drive is refused before a byte is sent, and says which drive" % label, a)
            con.free["internal"] = 0
            ok("which has 0" in str(act(r).get("message")) and not r.rows(), "pc: ...a full one as well (%s)" % label)
            con.free = {"internal": size + S.ROOM_SPARE, "ext1": 1}
            act(r)
            ok(len(r.rows()) == 1 and r.rows()[0]["dest"] == HB, "pc: ...and %s goes when it fits there, the M.2 being full" % label)
    # WHAT IS THERE ALREADY NEEDS NO ROOM A SECOND TIME.
    with Rig("room-owed") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        con.put(HB, r.tid, V10)
        con.taken[r.tid] = {"t": r.tid.lower(), "v": r.tag, "ns": "", "by": "pc", "eboot": sha(V10["eboot.bin"]), "m": 9}
        con.free = {"internal": 0, "ext1": 800 << 30}
        d = r.deliver()
        t = r.run() if r.rows() else {}
        ok(d.get("outcome") == "delivered" and t.get("state") == "playable" and not writes(con)
           and not os.path.exists(con.p(EXT + "/" + r.tid)),
           "pc: only the old copy is left to remove: no room is asked for, the new one has used it", (d, t.get("msg")))
    with Rig("room-part") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        con.put(HB, r.tid, dict((k, v) for k, v in V10.items() if k not in ("eboot.bin", "sce_sys/param.json", "runtime-pieces/c.bin")))
        left = sum(len(V10[k]) for k in ("eboot.bin", "sce_sys/param.json", "runtime-pieces/c.bin"))
        con.free = {"internal": left + S.ROOM_SPARE - 1, "ext1": 800 << 30}
        no = r.deliver()
        con.free["internal"] += 1
        yes = r.deliver()
        ok(no.get("why") == "no-room" and S.human_size(left + S.ROOM_SPARE) in no.get("message", "") and yes.get("outcome") == "delivered",
           "pc: ...and a copy that was stopped needs the room for the rest of it", (no, yes))
    with Rig("room-plain", "PPSA99169", V10, item={"title": "RetroArch", "repo": "x/y"}) as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        con.free = {"internal": 72 << 30, "ext1": size // 2}
        d = r.deliver()
        ok(d.get("outcome") == "delivered" and r.rows()[0]["dest"] == EXT,
           "pc: an app with no folder of its own is copied over the one it has, and asks for no second one's room there", d)
    # THIS PC'S DRIVE SETTINGS SAY NOTHING ABOUT AN APP'S OWN FOLDER.
    with Rig("mapped", cfg={"shadowmount": {"scan_path": EXT, "scan_paths_by_drive": {"internal": EXT}}}) as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()
        t = r.run()
        ok(t["state"] == "playable" and t["dest"] == HB and r.whole(HB) and not os.path.exists(con.p(EXT + "/" + r.tid)),
           "pc: with this PC's setting sending the internal drive elsewhere it still goes to /data/homebrew", (t["state"], t["msg"]))
    # ANY OTHER FOLDER APP IS UPDATED IN THE FOLDER IT IS IN - and nothing of it is ever removed.
    plain = {"title": "RetroArch", "repo": "x/y"}
    for root in (USB, HB, EXT):
        with Rig("plain", "PPSA99169", V10, item=plain, cfg={"shadowmount": {"scan_path": "/data/elsewhere", "scan_paths_by_drive": {
                "usb0": "/data/elsewhere2", "ext1": "/data/elsewhere3"}}}) as r:
            con = r.con
            con.put(root, r.tid, {"eboot.bin": b"old", "sce_sys/param.json": b"{}", "roms/game.iso": b"the user's own"})
            con.put("/data/homebrew2", r.tid, {"x": b"1"})
            con.scan()
            d = r.deliver()
            rows = r.rows()
            t = r.run() if rows else {}
            ok(len(rows) == 1 and rows[0]["dest"] == root and not rows[0].get("one_copy") and t["state"] == "playable"
               and r.whole(root) and con.tree(root, r.tid).get("roms/game.iso") == b"the user's own" and not con.asked,
               "pc: an app with no folder of its own is updated in %s, where it is, though no drive of this PC's settings leads "
               "there - and the console is never asked to remove anything" % root, (d, rows, con.asked))
    with Rig("plain2", "PPSA99169", V10, item=plain) as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.put(HB, r.tid, V6)
        con.scan()
        r.deliver()
        r.run()
        ok(con.tree(HB, r.tid) == V6 and r.whole(EXT) and not con.asked,
           "pc: ...also when it lies in two folders: the copy elsewhere may hold its user's files")
    # THE WORDS FOR THAT NEVER COME FROM OUTSIDE.
    with Rig("outside", "PPSA99169", V10, item=plain) as r:
        got = []
        h = S._DetachedHandler(r.srv)
        h._install = lambda b: got.append(dict(b)) or {"ok": True}
        h.path, h._origin_ok = "/api/install", (lambda: True)
        h._body = lambda: {"install_key": "k", "_root": HB, "_one": 1, "_clear": 1, "_older": 1, "drive": "ext1"}
        h._do_POST()
        ok(got == [{"install_key": "k", "drive": "ext1"}], "pc: a page cannot name a folder, nor have a title's other copies "
                                                           "removed, through /api/install", got)
        got[:] = []
        h._payloads_act = lambda what, b: got.append(dict(b)) or {"ok": True}
        h.path = "/api/payloads/install"
        h._body = lambda: {"id": "x", "_root": HB, "_one": 1, "_clear": 1, "_deliver": 1}
        h._do_POST()
        ok(got and not got[0].get("_deliver"), "pc: ...nor through the panel's own route, whose branch takes them only from a "
                                               "delivery", got)
        r.con.put(EXT, r.tid, V6)
        r.press(_root=HB, _one=1, _clear=1, reinstall=1)
        ok(len(r.rows()) == 1 and r.rows()[0]["dest"] == EXT and not r.rows()[0].get("one_copy"),
           "pc: ...(a press that carries them is an ordinary one)", r.rows())
    ok([S.app_root_drive(x) for x in (HB, EXT, USB, HB + "/", "/mnt/ext9/homebrew", "/data", "/data/homebrew/PPSA1", HB + "\n",
                                      "", None)] == ["internal", "ext1", "usb0", "internal", "", "", "", "", "", ""],
       "pc: only a console's own homebrew folders are such places")


def t_pc_names():
    with Rig("renamed", folder="MihawkOS v10") as r:
        con = r.con
        con.put(EXT, r.tid, V6)
        con.scan()
        r.deliver()
        t = r.run()
        ok(t["state"] == "playable" and con.tree(HB, r.tid) == V10 and os.listdir(con.p(HB)) == [r.tid],
           "pc: a folder called something else on this PC still lands under the title id the app looks for", os.listdir(con.p(HB)))
    b = Bridge(Con("links"))
    for raw, want in (("/mnt/ext1/homebrew/PPSA99170", "/mnt/ext1/homebrew/PPSA99170"), ("/data/homebrew/FAKE77031\n", "/data/homebrew/FAKE77031"),
                      ("/data/homebrew/FAKE77031/\r\nx", "/data/homebrew/FAKE77031"), ("\x00", ""), ("", "")):
        b.con.link("PPSA99170", raw or None)
        ok(b.mount_source("PPSA99170") == want, "pc: mount.lnk %r is read as the folder it names" % raw, b.mount_source("PPSA99170"))
    ok(b.mount_source("PPSA00009") == "" and b.mount_source("") == "", "pc: ...and a title with none names nothing")
    h = S._DetachedHandler(types.SimpleNamespace())
    one = {"title_id": "FAKE77031"}
    both = {"api": 2, "hb_root": EXT, "apps_fp_all": {"FAKE77031": [{"root": EXT}, {"root": HB}, {"root": USB}, {"root": USB}]}}
    none = {"api": 2, "hb_root": EXT, "apps_fp_all": {}}
    there = {"/mnt/usb3/homebrew/FAKE77031": [{"name": "a", "dir": True}], "/mnt/ext2/homebrew/FAKE77031": []}
    looked = []
    ls = types.SimpleNamespace(fs_list=lambda p_, timeout=0: (looked.append(p_), there.get(p_))[1], up=lambda: True)
    ok(h._pl_other_roots(ls, one, HB, both) == [EXT, USB, "/mnt/usb3/homebrew"]
       and h._pl_other_roots(ls, one, EXT, both) == [HB, USB, "/mnt/usb3/homebrew"]
       and h._pl_other_roots(ls, one, HB, none) == ["/mnt/usb3/homebrew"] and HB + "/FAKE77031" not in looked[-11:]
       and h._pl_other_roots(ls, {}, HB, both) == [] and h._pl_other_roots(None, one, HB, both) == []
       and h._pl_other_roots(ls, one, HB, {"answered": False}) == [],
       "pc: the other folders are the console's own list, USB drives included - and every homebrew folder's own one of that "
       "name that still has something in it")
    del looked[:]
    ls.up = lambda: False
    ok(h._pl_other_roots(ls, one, HB, none) == [] and len(looked) == 1, "pc: ...a console that went off is not waited for folder by folder",
       looked)
    ok(S.APP_ROOTS == tuple(sorted(S.APP_ROOTS, key=lambda x: (x != HB, "usb" in x, x))) and len(S.APP_ROOTS) == 12
       and sorted(S.APP_ROOTS) == sorted(re.findall(r'"(/[^"]+)"', region(
           io.open(SERVER_C, encoding="utf-8").read().split("\n"), "static const char *HOMEBREW_ROOTS[] = {", "};"))),
       "pc: ...the very folders server.c removes from (HOMEBREW_ROOTS)", S.APP_ROOTS)
    ok(not WIDE, "pc: in none of all this was the wide route asked (/api/game/dedupe): it takes whatever carries the id in its name", WIDE)


# =================================================================================================================
# The page
# =================================================================================================================
PAGE_JS = r"""
var DICT=__EN__, LOG=[], CONFIRM=true, ANS={}, CATJSON=__CAT__, API="";
function t(k){ return DICT.hasOwnProperty(k)?DICT[k]:k; }
function tsub(k,v){ var s=t(k),p; for(p in v) if(v.hasOwnProperty(p)) s=s.split("{"+p+"}").join(String(v[p])); return s; }
function toast(m,k){ LOG.push(["toast",m,k]); } function gb(n){ return String(n); } function loadLibrary(){ LOG.push(["library"]); }
function errText(r,d){ return (r&&(r.error||r.message))||d; }
var window={confirm:function(m){ LOG.push(["confirm",m]); return CONFIRM; }};
function api(u){ LOG.push(["api",u]); return Promise.resolve(ANS.dedupe||{ok:true}); }
function apiAt(b,u){ return CATJSON?Promise.resolve(CATJSON):Promise.reject(new Error("off")); }
var PHB={cat:null,catP:null};
__BODY__
var OUT={};
function run(g,cat){ LOG=[]; PHB.cat=null; PHB.catP=null; CATJSON=cat; clearDuplicate(g);
  return new Promise(function(ok){ setTimeout(function(){ ok(LOG.slice()); },5); }); }
var HB="/data/homebrew/PPSA99170", EX="/mnt/ext1/homebrew/PPSA99170", CATALOG=__CAT__;
function g(o){ var r={title_id:"PPSA99170",name:"MihawkOS",copies:2,backup_path:EX,other_path:HB},k; for(k in o) r[k]=o[k]; return r; }
run(g(),CATALOG).then(function(r){ OUT.mihawk=r;
  return run(g({backup_path:HB,other_path:EX}),CATALOG); }).then(function(r){ OUT.mihawk2=r;
  return run(g({other_path:"/mnt/usb0/homebrew/PPSA99170"}),CATALOG); }).then(function(r){ OUT.nowhere=r;
  return run(g({title_id:"PPSA99810",name:"PSBox",backup_path:"/mnt/ext1/homebrew/PPSA99810",other_path:"/data/homebrew/PPSA99810"}),CATALOG);
}).then(function(r){ OUT.other=r; return run(g(),null); }).then(function(r){ OUT.off=r;
  CONFIRM=false; return run(g(),CATALOG); }).then(function(r){ OUT.no=r; CONFIRM=true;
}).then(function(){ process.stdout.write(JSON.stringify(OUT)); });
"""

# SEND FROM THIS DEVICE, the page's own functions from the folder that is picked to the last request: what is stood in for
# is the browser (XMLHttpRequest, the bytes of a file) and the upload of one file.
SEND_JS = r"""
var DICT=__EN__, LOG=[], API=null, FAIL={}, CONS=__CONS__, CAT=__CAT__, ANS={};
var location={hostname:"10.250.0.2"}, window={}, document={querySelector:function(){ return null; }}, navigator={};
var state={onConsole:false,queue:[],games:[],console:"",consoles:CONS};
var PHB={cat:{items:CAT.items}}, FT={readCap:65536};
function t(k){ return DICT.hasOwnProperty(k)?DICT[k]:k; }
function tsub(k,v){ var s=t(k),p; for(p in v) if(v.hasOwnProperty(p)) s=s.split("{"+p+"}").join(String(v[p])); return s; }
function toast(m,k){ LOG.push("toast "+k+": "+m); } function errText(r,d){ return (r&&(r.error||r.message))||d; }
function sendPaint(){} function renderQueue(){} function pollQueue(){} function sendWake(){}
function sendSet(it,st,pct,msg){ it.st=st; if(msg!=null) it.msg=msg; }
function sendAnalyze(it){ it.read=true; if(/\.zip$/.test(it.name)){ it.kind="archive"; it.meta.tid=it.tid; } return Promise.resolve(); }
function sendPreCheck(){ return Promise.resolve(null); }
function sendWaitJob(){ return Promise.resolve({state:"done"}); }
function sendUpload(c,p,it){ var bad=FAIL[it.name]; LOG.push("write "+c.id+" "+p+(bad?" FAILED":"")); return Promise.resolve(bad?{ok:false,error:"the link broke"}:{ok:true}); }
function sendRead(f,a,n){ var b=[],i; for(i=a;i<Math.min(a+n,f.text.length);i++) b.push(f.text.charCodeAt(i)); return Promise.resolve(new Uint8Array(b)); }
function ftParamJson(b){ return JSON.parse(String.fromCharCode.apply(null,b)); } function ftSfo(){ return {}; }
/* the consoles: what they answer, and every request that is no look */
function XMLHttpRequest(){ this.h={}; }
XMLHttpRequest.prototype.open=function(m,u){ this.m=m; this.u=u; };
XMLHttpRequest.prototype.setRequestHeader=function(k,v){ this.h[k]=v; };
XMLHttpRequest.prototype.send=function(){
  var x=this, w=/^http:\/\/([^:]+):8710(.*)$/.exec(x.u), c=CONS.filter(function(k){ return k.ip===w[1]; })[0], r={ok:true};
  if(w[2]==="/api/payloads") r=c.doc;
  else if(w[2].indexOf("/api/devices")&&w[2].indexOf("/api/installed")&&w[2].indexOf("/api/cheat")){
    LOG.push(x.m.toLowerCase()+" "+c.id+" "+w[2]+(x.h["X-PMS-Request"]==="1"?" marked":""));
    if(/own-copy/.test(w[2])) r=(/begin=1/.test(w[2])?ANS.begin:ANS.clear)||{ok:true};
  }
  setTimeout(function(){ x.status=200; x.responseText=JSON.stringify(r); x.onload(); },0);
};
__BODY__
var HB="/data/homebrew/PPSA99170", OUT={}, SENDINFO=sendInfo;
function f(rel,text,at){ return {name:rel.split("/").pop(),size:text.length,lastModified:at||7,webkitRelativePath:rel,text:text}; }
function app(top,at,more){ return [f(top+"/sce_sys/param.json",'{"titleId":"PPSA99170"}',at),f(top+"/eboot.bin","new",at),f(top+"/assets/a.pak","aaaa",at),f(top+"/zz/c.bin","cc",at)].concat(more||[]); }
function loose(n){ return {name:n,size:3,lastModified:7,text:"xyz"}; }
function idle(){ return new Promise(function(ok){ (function p(n){ if(n>12) ok(); else setTimeout(function(){ p(SEND.busy?0:n+1); },1); })(0); }); }
function pick(list){ sendAddFiles(list); return idle(); }
function go(){ LOG=[]; sendAll(); return idle().then(function(){ return {log:LOG.slice(),rows:SEND.files.map(function(z){ return [z.name,z.st,z.msg||z.err||""]; })}; }); }
function drop(name){ SEND.files=SEND.files.filter(function(z){ return z.name!==name; }); }      /* the x of its row, word for word */
function fresh(cid){ SEND.files=[]; SEND.picks={}; SEND.info={}; SEND.cid=cid; SEND.busy=false; SEND.folder="/data/pkg-mutant-shop/uploads"; FAIL={}; ANS={}; return sendInfo(true).then(idle); }
var ch=fresh("A").then(function(){
  /* the folder as a release unpacks it, under a name of its own: the title id is read out of it */
  return pick(app("MihawkOS v10")); }).then(go).then(function(r){ OUT.whole=r;
  /* ...then one other file, to another console */
  SEND.cid="B"; return sendInfo(true); }).then(idle).then(function(){ return pick([loose("notes.txt")]); }).then(go).then(function(r){ OUT.toB=r;
  return fresh("A"); }).then(function(){ return pick(app("MihawkOS v10")); }).then(function(){ FAIL={"c.bin":1}; return go(); }).then(function(r){ OUT.hole=r;
  /* its row is taken out, something else is sent */
  drop("c.bin"); FAIL={}; return pick([loose("notes.txt")]); }).then(go).then(function(r){ OUT.dropped=r;
  return pick(app("MihawkOS v10")); }).then(go).then(function(r){ OUT.again=r;
  /* only one of its files is left in the list: it arrives, and that is not the app */
  return fresh("A"); }).then(function(){ return pick(app("PPSA99170")); }).then(function(){ drop("c.bin"); drop("eboot.bin"); drop("param.json"); return go(); }).then(function(r){ OUT.part=r;
  /* a build that was picked and not sent, and the next one under the same name */
  return fresh("A"); }).then(function(){ return pick(app("PPSA99170",1,[f("PPSA99170/old-only.txt","o",1)])); }).then(function(){ return pick(app("PPSA99170",2)); }).then(go).then(function(r){ OUT.newer=r;
  return fresh("A"); }).then(function(){ return pick(app("PPSA99170")); }).then(function(){ ANS.begin={ok:false,why:"app-running",error:"x"}; return go(); }).then(function(r){ OUT.runs=r;
  ANS={}; return go(); }).then(function(r){ OUT.closed=r;
  return fresh("A"); }).then(function(){ return pick(app("PPSA99170")); }).then(function(){ ANS.clear={ok:false,error:"The old copy could not be removed."}; return go(); }).then(function(r){ OUT.stays=r;
  /* a .zip, and an app with no folder of its own */
  return fresh("A"); }).then(function(){ var z=loose("m.zip"); return pick([z]).then(function(){ SEND.files[0].meta.tid="PPSA99170"; sendPlanAll(); }); }).then(go).then(function(r){ OUT.zip=r;
  return fresh("A"); }).then(function(){ return pick([f("RetroArch/sce_sys/param.json",'{"titleId":"PPSA99169"}'),f("RetroArch/eboot.bin","e"),f("RetroArch/b.bin","b")]); }).then(function(){ FAIL={"b.bin":1}; return go(); }).then(function(r){ OUT.plain=r;
  /* a console whose shop cannot take the copy elsewhere away */
  return fresh("OLD"); }).then(function(){ return pick(app("PPSA99170")); }).then(function(){ var z=loose("m.zip"); return pick([z]).then(function(){ SEND.files[4].meta.tid="PPSA99170"; sendPlanAll(); }); }).then(go).then(function(r){ OUT.old=r;
  CONS[2].doc.state.apps_fp=[]; return fresh("OLD"); }).then(function(){ return pick(app("PPSA99170")); }).then(go).then(function(r){ OUT.oldFirst=r; });
ch.then(function(){ process.stdout.write(JSON.stringify(OUT)); },function(e){ process.stderr.write(String(e&&e.stack||e)); process.exit(1); });
"""


def t_page_send():
    import test_send_analyze as A
    src = io.open(PAGE, encoding="utf-8").read()
    stubs = {"t", "tsub", "toast", "errText", "api", "apiAt", "PHB", "API", "state", "FT", "renderQueue", "pollQueue", "sendWake", "sendPaint",
             "sendSet", "sendAnalyze", "sendPreCheck", "sendWaitJob", "sendUpload", "sendRead", "ftParamJson", "ftSfo", "sendInstallConsole",
             "sendConfirmMount", "sendText", "sendPayloadPathOld", "sendWhy", "gb"}
    body, why = A.closure(src, ["sendAddFiles", "sendAll", "sendInfo", "SEND"], stubs)
    if not ok(body is not None, "page: the Send functions are in web/index.html", why):
        return
    body += "\nfunction sendWhy(r){ return r.error||'?'; } function sendText(){} function gb(n){ return String(n); }"
    doc = {"ok": True, "api": 2, "shop_version": "4.0.0", "platform": "PS5", "hb_root": EXT, "caps": {"own_copy": 1},
           "state": {"apps_fp": [{"t": "PPSA99170", "root": EXT}]}}
    cons = [{"id": "A", "ip": "10.250.0.5", "platform": "ps5", "doc": doc}, {"id": "B", "ip": "10.250.0.6", "platform": "ps5", "doc": doc},
            {"id": "OLD", "ip": "10.250.0.7", "platform": "ps5", "doc": dict(doc, shop_version="3.99.5", caps={},
                                                                            state={"apps_fp": [{"t": "PPSA99170", "root": EXT}]})}]
    en = A.english(src)
    js = (SEND_JS.replace("__EN__", json.dumps(en)).replace("__CONS__", json.dumps(cons)).replace("__CAT__", json.dumps({"items": [
        {"id": "PPSA99169", "title_id": "PPSA99169"}, {"id": "PPSA99170", "title": "MihawkOS", "title_id": "PPSA99170", "app_root": HB}]}))
        .replace("__BODY__", body))
    f = os.path.join(TMP, "send.js")
    with io.open(f, "w", encoding="utf-8") as h:
        h.write(js)
    r = subprocess.run(["node", f], capture_output=True, encoding="utf-8", errors="replace", timeout=120)
    try:
        o = json.loads(r.stdout)
    except ValueError:
        ok(False, "page: node ran the page's Send functions", (r.stderr or r.stdout)[-1200:])
        return
    home = HB + "/PPSA99170/"
    begin, clear = "post %s /api/game/own-copy?begin=1&tid=PPSA99170 marked", "post %s /api/game/own-copy?tid=PPSA99170 marked"
    wr = ["write A " + home + x for x in ("assets/a.pak", "zz/c.bin", "eboot.bin", "sce_sys/param.json")]
    done = "toast ok: " + en["snd_all_done"]
    ok(o["whole"]["log"] == [begin % "A"] + wr + [clear % "A", done],
       "page: an app folder from this device goes into its own folder: the console is told first, eboot.bin and then param.json go "
       "last, and then the copy elsewhere - both asked with the page's own mark", o["whole"])
    ok(o["toB"]["log"] == ["write B /data/pkg-mutant-shop/uploads/notes.txt", done],
       "page: ...the next file, to another console, has nothing to do with that app", o["toB"])
    held = [["param.json", "err", en["snd_app_waits"]], ["eboot.bin", "err", en["snd_app_waits"]]]
    ok(o["hole"]["log"][:3] == [begin % "A", wr[0], wr[1] + " FAILED"] and len(o["hole"]["log"]) == 4 and o["hole"]["rows"][:2] == held
       and "3 " in o["hole"]["log"][3], "page: one file did not arrive: no eboot.bin, no param.json and nothing cleared, and their rows "
                                        "say what they wait for", o["hole"])
    ok(not [x for x in o["dropped"]["log"] if home in x or "own-copy?tid" in x] and o["dropped"]["rows"][:2] == held
       and "write A /data/pkg-mutant-shop/uploads/notes.txt" in o["dropped"]["log"],
       "page: ...its row taken out of the list, it is still missing", o["dropped"])
    ok(o["again"]["log"] == [begin % "A"] + wr[1:] + [clear % "A", done],
       "page: ...the folder picked again: that one file goes where the app is, and the rest after it", o["again"])
    ok(o["part"]["log"] == [begin % "A", wr[0], done], "page: ...one file of it alone, the rest taken out of the list, clears nothing", o["part"])
    ok(o["newer"]["log"] == [begin % "A"] + wr + [clear % "A", done] and len(o["newer"]["rows"]) == 4,
       "page: another build picked under the same name: the files of the one before that were not sent are not sent any more", o["newer"])
    no = en["snd_failed"].replace("{why}", en["phb_close_first"].replace("{app}", "MihawkOS").replace("{console}", "PS5"))
    ok(o["runs"]["log"][0] == begin % "A" and not [x for x in o["runs"]["log"] if x.startswith("write")]
       and [x[1:] for x in o["runs"]["rows"]] == [["err", no]] * 4, "page: the app runs on the console: nothing is written, and each row says "
                                                                    "to close it", o["runs"])
    ok(o["closed"]["log"] == [begin % "A"] + wr + [clear % "A", done], "page: ...closed, the same press sends it", o["closed"])
    ok("toast err: The old copy could not be removed." in o["stays"]["log"], "page: ...an old copy that would not go is said", o["stays"])
    ok(o["zip"]["log"][1] == "get A /api/engine/fetch?archive=1&local=%2Fdata%2Fpkg-mutant-shop%2Fuploads%2F.incoming%2Fm.zip&root=%2Fdata%2Fhomebrew"
                             "&tid=PPSA99170" and len(o["zip"]["log"]) == 3,
       "page: its .zip is opened into that folder by the console, which sees to the rest by itself", o["zip"])
    ok([x.split(" ")[2] for x in o["plain"]["log"][:3]] == [EXT + "/RetroArch/" + x for x in ("sce_sys/param.json", "eboot.bin", "b.bin")]
       and not [x for x in o["plain"]["log"] if "own-copy" in x], "page: any other app folder is sent as ever", o["plain"])
    need = en["phb_upd_need_shop_update"].replace("{console}", "PS5")
    ok(o["old"]["log"] == [] and [x[2] for x in o["old"]["rows"]] == [need] * 5,
       "page: a console whose shop cannot take the copy elsewhere away: said before a byte is sent, for the folder and the .zip", o["old"])
    ok(o["oldFirst"]["log"] == [x.replace(" A ", " OLD ") for x in wr] + [done],
       "page: ...with no copy elsewhere it goes there, and nothing is asked that it does not know", o["oldFirst"])


def t_page():
    import test_send_analyze as A
    src = io.open(PAGE, encoding="utf-8").read()
    body, why = A.closure(src, ["clearDuplicate", "gameCatalogue", "appRootOf"],
                          {"t", "tsub", "toast", "gb", "loadLibrary", "errText", "api", "apiAt", "PHB", "API"})
    if not ok(body is not None, "page: the functions are in web/index.html", why):
        return
    en = A.english(src)
    js = (PAGE_JS.replace("__EN__", json.dumps(en)).replace("__CAT__", json.dumps({"items": [
        {"id": "PPSA99169", "title_id": "PPSA99169"}, {"id": "PPSA99170", "title_id": "PPSA99170", "app_root": HB},
        {"id": "FAKE77031", "title_id": "FAKE77031", "app_root": HB}]})).replace("__BODY__", body))
    f = os.path.join(TMP, "page.js")
    with io.open(f, "w", encoding="utf-8") as h:
        h.write(js)
    r = subprocess.run(["node", f], capture_output=True, encoding="utf-8", errors="replace", timeout=120)
    try:
        o = json.loads(r.stdout)
    except ValueError:
        ok(False, "page: node ran the page's functions", (r.stderr or r.stdout)[-900:])
        return

    def asked(k):
        return [x[1] for x in o[k] if x[0] == "api"]
    keep = "/api/game/dedupe?tid=PPSA99170&keep=%2Fdata%2Fhomebrew%2FPPSA99170"
    ok(asked("mihawk") == [keep] and asked("mihawk2") == [keep]
       and o["mihawk"][0] == ["confirm", en["gp_clear_dup_confirm_root"].replace("{name}", "MihawkOS")],
       "page: 'clear the duplicate' of an app that has to be in /data/homebrew keeps the copy there, and asks that", o["mihawk"])
    ok(asked("other") == ["/api/game/dedupe?tid=PPSA99810"]
       and o["other"][0] == ["confirm", en["gp_clear_dup_confirm"].replace("{name}", "PSBox")],
       "page: ...any other title leaves the choice to the console, as ever", o["other"])
    ok(asked("nowhere") == ["/api/game/dedupe?tid=PPSA99170"], "page: ...and a copy that is not there is not named", o["nowhere"])
    ok(asked("off") == [] and asked("no") == [] and o["off"][-1][2:] == ["err"],
       "page: ...nothing is asked of the console when the catalogue cannot be read, or the person says no", (o["off"], o["no"]))
    ok('r.why==="app-running"' in src and "/^([A-Z]{4}\\d{5})$/i.exec(app)" in src,
       "page: ...Playden's id is read off its folder in a .zip, and the console's own lane says why it refused")


# =================================================================================================================
# The console's own code
# =================================================================================================================
C_FUNCS_1 = ("path_ext_is", "find_tid", "looks_like_game_folder", "is_backup_ext")
C_FUNCS_2 = ("json_str_after_lim", "json_str_after", "bcopy_again", "backup_name_is", "find_backups_for_tid", "under_homebrew_root", "remove_tree",
             "app_folders_for_tid", "app_folder_whole", "app_folder_untitle", "tree_bytes")
C_FUNCS_3 = ("pl_tid_ok", "title_runs", "title_copies", "title_keep_only", "own_copy_begin", "own_copy_opening", "ar_progress",
             "job_archive_step", "archive_root_refusal", "own_copy_route")
C_HEAD = r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <errno.h>
#include <unistd.h>
#include <fcntl.h>
#include <dirent.h>
#include <pthread.h>
#include <time.h>
#include <sys/stat.h>
#include <sys/types.h>
#define HOMEBREW_DIR ROOTDIR "/mnt/ext1/homebrew"
#define OWN_APP_ROOT ROOTDIR "/data/homebrew"
#define TAKEN_DIR ROOTDIR "/taken"
#define SHOP_DATA_DIR ROOTDIR
#define PMS_NOTE_MAX 400
static const char *HOMEBREW_ROOTS[] = { ROOTDIR "/mnt/ext1/homebrew", ROOTDIR "/mnt/ext0/homebrew", ROOTDIR "/data/homebrew",
                                        ROOTDIR "/mnt/usb0/homebrew", NULL };
static const char *DRIVE_ROOTS[] = { ROOTDIR "/mnt/ext1", ROOTDIR "/mnt/usb0", NULL };
static char g_log[8192];
static void ilog(const char *f, ...) { va_list a; va_start(a, f); size_t l = strlen(g_log); vsnprintf(g_log + l, sizeof(g_log) - l, f, a); va_end(a); }
static int g_toasts;
static void notifyf(const char *f, ...) { (void)f; g_toasts++; }
/* the system's two answers: the game (CUSA and PPSA titles alone) and the big app */
static char g_run[24]; static int g_fresh, g_from;
static int running_game(char *t, size_t n, pid_t *p, intptr_t *b) {
    (void)p; (void)b;
    if (!g_run[0]) return -1;
    if (strncmp(g_run, "CUSA", 4) && strncmp(g_run, "PPSA", 4)) return -5;
    snprintf(t, n, "%s", g_run); return 0;
}
static int running_bigapp_get(char *o, size_t n, int fresh) { g_fresh = fresh; snprintf(o, n, "%s", g_run); return o[0] ? 0 : -1; }
static int g_tb_forgot, g_fp_dirty;
static void tree_bytes_forget(void) { g_tb_forgot++; }
static void pl_appsfp_dirty(void) { g_fp_dirty++; }
static void mkparents(const char *path) { char b[900]; snprintf(b, sizeof(b), "%s", path);
    for (char *c = b + 1; *c; c++) if (*c == '/') { *c = 0; mkdir(b, 0777); *c = '/'; } }
/* a folder of an app with something else mounted on it; a drive that will not give a file up; the app opened
   as its last file lands; a kept copy whose drive is pulled */
static int test_lstat(const char *p, struct stat *st) { int r = lstat(p, st); if (r == 0 && strstr(p, "/mounted")) st->st_dev++; return r; }
static char g_stuck[80]; static char g_open_at[80]; static char g_pull[300];
static char g_first[700];                        /* the first file that was asked to go */
static int test_unlink(const char *p) {
    if (!g_first[0]) snprintf(g_first, sizeof(g_first), "%s", p);
    if (g_stuck[0] && strstr(p, g_stuck)) { errno = EROFS; return -1; }
    if (g_pull[0] && strstr(p, "/mnt/ext1/")) { char c[400]; snprintf(c, sizeof(c), "rm -rf %s", g_pull); g_pull[0] = 0; if (system(c)) {} }
    return unlink(p);
}
'''
C_MID = r'''
#include "pms_inflate.h"
#include "pms_zip.h"
static int g_extracted; static char g_order[4096];
static int test_extract(int fd, const zip_ent_t *e, const char *dst) {
    g_extracted++; size_t l = strlen(g_order); snprintf(g_order + l, sizeof(g_order) - l, "%s\n", e->name);
    int rc = zip_extract_one(fd, e, dst);
    if (g_open_at[0] && strstr(e->name, g_open_at)) snprintf(g_run, sizeof(g_run), "PPSA99170");
    return rc;
}
#include "pms_zplan.h"
#define zip_extract_one test_extract
#include "pms_install.h"
#undef zip_extract_one
enum { JOB_IDLE, JOB_DOWNLOAD, JOB_INSTALL, JOB_DONE, JOB_ERROR };
static struct { int state, id, ar_keep, archive; long long done, total, ended; char final[640], path[640], name[200], msg[220], ar_root[400],
    ar_tid[32], ar_data[400], tag[120], digest[72], outcome[16], why[40]; } g_job;
static pthread_mutex_t g_job_mtx = PTHREAD_MUTEX_INITIALIZER;
static void job_set(int st, const char *m) { g_job.state = st; snprintf(g_job.msg, sizeof(g_job.msg), "%s", m); }
static char g_steps[2000];
static void pl_job_step(const char *k, const char *c, const char *s, const char *m) { (void)c; size_t l = strlen(g_steps);
    snprintf(g_steps + l, sizeof(g_steps) - l, "%s:%s:%s\n", k, s, m); }
static int sha256_file(const char *p, char *o, size_t n) { (void)p; snprintf(o, n, "%064d", 7); return 0; }
static void fp_put(const char *p, const char *s) { (void)p; (void)s; }
static void dl_note_text(char *o, size_t n, const char *t, const char *d, const char *z, const char *by, const char *e) { (void)d; (void)z; (void)by; (void)e; snprintf(o, n, "%s", t); }
static char g_note[64];
static void dl_take_note(const char *d, const char *nm, const char *t) { (void)d; snprintf(g_note, sizeof(g_note), "%s=%s", nm, t); }
static void pl_journal_add(const char *s, const char *t, const char *b, const char *v) { (void)s; (void)t; (void)b; (void)v; }
static char g_reply[2000];
static void send_json(int fd, const char *j) { (void)fd; snprintf(g_reply, sizeof(g_reply), "%s", j); }
static void send_status(int fd, const char *st, const char *ct, const char *j) { (void)fd; (void)ct; snprintf(g_reply, sizeof(g_reply), "%s %s", st, j); }
/* the POST that is served, and its mark (pms_request_marked itself is tools/test_route_marks_c.py's) */
static const char *g_post_req;
static int pms_request_marked(const char *r) { return strstr(r, "X-PMS-Request: 1") != NULL; }
static void json_escape(const char *in, char *out, size_t n) { snprintf(out, n, "%s", in); }
static int qparam(const char *raw, const char *k, char *o, size_t n) { char key[40]; snprintf(key, sizeof(key), "%s=", k);
    const char *p = strstr(raw, key); if (!p) return 0; p += strlen(key); size_t i = 0; while (*p && *p != '&' && i < n - 1) o[i++] = *p++; o[i] = 0; return 1; }
static int pl_tid_ok(const char *t);
'''
C_MAIN = r'''
static int checks, bad;
static void ok(int c, const char *what) { checks++; if (!c) { bad++; printf("  FAIL: %s\n     job %d '%s' why '%s' | reply %s | log %s | steps %s\n", what, g_job.state, g_job.msg, g_job.why, g_reply, g_log, g_steps); } }
static int there(const char *rel) { char p[700]; snprintf(p, sizeof(p), "%s%s", ROOTDIR, rel); struct stat st; return lstat(p, &st) == 0; }
static void sh(const char *f, ...) { char c[3000], a[2600]; va_list v; va_start(v, f); vsnprintf(a, sizeof(a), f, v); va_end(v);
    snprintf(c, sizeof(c), "cd '%s' && %s", ROOTDIR, a); if (system(c)) printf("  (sh failed: %s)\n", c); }
static void app(const char *at, const char *v) { sh("mkdir -p .%s/sce_sys .%s/deep/er && echo %s > .%s/eboot.bin && echo {} > .%s/sce_sys/param.json && echo x > .%s/deep/er/f", at, at, v, at, at, at); }
static void wipe(void) { sh("rm -rf data mnt taken && mkdir -p data/homebrew mnt/ext1/homebrew mnt/usb0/homebrew"); g_run[0] = g_stuck[0] = g_open_at[0] = g_pull[0] = 0;
    g_log[0] = g_steps[0] = g_reply[0] = g_note[0] = g_order[0] = g_first[0] = 0; g_tb_forgot = g_fp_dirty = g_toasts = g_extracted = 0; memset(&g_job, 0, sizeof(g_job)); }
#define D "/data/homebrew/"
#define E "/mnt/ext1/homebrew/"
#define U "/mnt/usb0/homebrew/"
static void ask(const char *tid, const char *keep) { char u[900]; snprintf(u, sizeof(u), "/api/game/dedupe?tid=%s%s%s%s", tid, keep ? "&keep=" : "", keep ? ROOTDIR : "", keep ? keep : ""); g_reply[0] = 0; dedupe_route(0, u); }
static int said(const char *s) { return strstr(g_reply, s) != NULL; }
static void own_(const char *tid, int begin) { char u[200]; snprintf(u, sizeof(u), "/api/game/own-copy?tid=%s%s", tid, begin ? "&begin=1" : ""); g_reply[0] = 0; own_copy_route(0, u); }
static void own(const char *tid, int begin) { g_post_req = "POST / HTTP/1.1\r\nX-PMS-Request: 1\r\n"; own_(tid, begin); g_post_req = NULL; }
static int gone(const char *rel) { return !there(rel); }
static void job(const char *zip, const char *tid, int keep) {
    memset(&g_job, 0, sizeof(g_job)); g_steps[0] = 0; g_order[0] = 0;
    snprintf(g_job.final, sizeof(g_job.final), "%s/zips/%s", ROOTDIR, zip); snprintf(g_job.ar_root, sizeof(g_job.ar_root), "%s", ROOTDIR "/data/homebrew");
    snprintf(g_job.ar_tid, sizeof(g_job.ar_tid), "%s", tid); snprintf(g_job.tag, sizeof(g_job.tag), "v10"); g_job.ar_keep = keep; g_job.state = JOB_DOWNLOAD;
    job_archive_step();
}
int main(void) {
    char buf[400];
    /* ---- the route and the one function ---- */
    wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "new"); app(E "PPSA11111", "a"); app(D "PPSA11111", "b");
    sh("cd mnt/ext1/homebrew/PPSA99170 && touch $(seq -f f%%g 300)");     /* (a folder is read in no order: one of 300 is not first by luck) */
    ask("PPSA99170", D "PPSA99170");
    ok(said("\"ok\":true") && said("\"removed\":1") && !there(E "PPSA99170") && there(D "PPSA99170/eboot.bin") && there(D "PPSA99170/deep/er/f"),
       "c: keep= names the copy in /data/homebrew: the one in the console's own folder goes, whole");
    ok(strstr(g_first, E "PPSA99170/sce_sys/param.json") != NULL, "c: ...its param.json first of all: what is left when the console is switched off is no title");
    ok(there(E "PPSA11111/eboot.bin") && there(D "PPSA11111/eboot.bin"), "c: ...and no other title is touched");
    ok(g_tb_forgot == 1 && g_fp_dirty == 1 && g_toasts == 1, "c: ...which build each app folder is, and what it weighs, is looked at again at once");
    ask("PPSA99170", D "PPSA99170");
    ok(said("\"ok\":true") && said("\"removed\":0") && there(D "PPSA99170/eboot.bin"), "c: ...with one copy left there is nothing to clear, never the last one");
    wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "new");
    ask("PPSA99170", NULL);
    ok(said("\"ok\":true") && there(E "PPSA99170/eboot.bin") && !there(D "PPSA99170"), "c: without keep= the console's own homebrew folder keeps its copy, as ever");
    wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "new");
    ask("PPSA99170", D "PPSA99171");
    ok(said("that is not one of the copies") && there(E "PPSA99170/eboot.bin") && there(D "PPSA99170/eboot.bin"), "c: a keep= that is not a copy it found is refused, and nothing goes");
    snprintf(g_run, sizeof(g_run), "PPSA99170"); ask("PPSA99170", D "PPSA99170");
    ok(said("\"ok\":false") && said("\"why\":\"app-running\"") && there(E "PPSA99170/eboot.bin"), "c: nothing goes while that title runs");
    snprintf(g_run, sizeof(g_run), "PPSA00001"); ask("PPSA99170", D "PPSA99170");
    ok(said("\"removed\":1") && !there(E "PPSA99170"), "c: ...another game on screen holds nothing back");
    /* an id that is neither CUSA nor PPSA */
    wipe(); app(E "FAKE77031", "old"); app(U "FAKE77031", "older"); app(D "FAKE77031", "new"); app(E "FAKE77031-mine", "another");
    snprintf(g_run, sizeof(g_run), "FAKE77031"); g_fresh = 0; ask("FAKE77031", D "FAKE77031");
    ok(said("\"why\":\"app-running\"") && there(E "FAKE77031/eboot.bin") && g_fresh == 1, "c: Playden (FAKE77031) running is seen, asked of the system at that moment");
    g_run[0] = 0; ask("FAKE77031", D "FAKE77031");
    ok(said("\"removed\":2") && !there(E "FAKE77031") && !there(U "FAKE77031") && there(D "FAKE77031/eboot.bin"), "c: ...and its other copies are found by the folder's name, a USB drive's too");
    ok(there(E "FAKE77031-mine/eboot.bin"), "c: ...by the whole name alone: a folder that only begins with it is not a copy");
    wipe(); app(E "my-saves", "x"); app(D "my-saves", "y"); ask("my-saves", D "my-saves");
    ok(said("\"removed\":0") && there(E "my-saves/eboot.bin") && there(D "my-saves/eboot.bin"), "c: a word that is no title id finds no folder");
    /* what cannot go, and what must not */
    wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "new"); snprintf(g_stuck, sizeof(g_stuck), "ext1/homebrew/PPSA99170/deep");
    ask("PPSA99170", D "PPSA99170");
    ok(said("\"ok\":false") && said("\"failed\":1") && there(D "PPSA99170/eboot.bin") && !there(E "PPSA99170/sce_sys/param.json") && g_fp_dirty == 1,
       "c: a copy that would not go whole is said, the kept one stays, and what is left of the other is no title any more");
    wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "new"); sh("mkdir -p ./mnt/ext1/homebrew/PPSA99170/mounted && echo own > ./mnt/ext1/homebrew/PPSA99170/mounted/save.dat");
    ask("PPSA99170", D "PPSA99170");
    ok(said("\"failed\":1") && there(E "PPSA99170/mounted/save.dat"), "c: a folder something else is mounted on is never entered: those are the user's files");
    wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "new"); sh("rm -rf outside && mkdir -p outside && echo mine > outside/f && ln -s $(pwd)/outside ./mnt/ext1/homebrew/PPSA99170/link && ln -s $(pwd)/outside ./mnt/usb0/homebrew/PPSA99170");
    ask("PPSA99170", D "PPSA99170");
    ok(said("\"removed\":1") && there("/outside/f") && !there(E "PPSA99170") && there(U "PPSA99170"), "c: a link inside a copy is removed and never followed; a link called like a copy is none");
    { char deep[400] = E "PPSA99170"; wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "new"); for (int i = 0; i < 12; i++) strcat(deep, "/d"); sh("mkdir -p .%s && echo x > .%s/f", deep, deep);
      ask("PPSA99170", D "PPSA99170"); ok(said("\"removed\":1") && !there(E "PPSA99170"), "c: an app thirteen folders deep goes whole (RetroArch's is eleven)"); }
    wipe(); app(E "PPSA99170", "old"); app("/mnt/ext0/homebrew/PPSA99170", "older"); app(U "PPSA99170", "x"); app(D "PPSA99170", "new");
    snprintf(g_pull, sizeof(g_pull), "%s", ROOTDIR D "PPSA99170"); ask("PPSA99170", D "PPSA99170");
    ok(said("\"ok\":false") && there("/mnt/ext0/homebrew/PPSA99170/eboot.bin") && there(U "PPSA99170/eboot.bin"),
       "c: the kept copy gone in the middle (its drive was pulled): nothing else is removed");
    /* ---- an app's own folder: POST /api/game/own-copy ---- */
    wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "new");
    own_("PPSA99170", 0); ok(said("403 Forbidden") && there(E "PPSA99170/eboot.bin"), "c: own-copy with no mark of the shop's own page: refused, nothing goes");
    g_post_req = "POST / HTTP/1.1\r\n"; own_("PPSA99170", 1); g_post_req = NULL;
    ok(said("403 Forbidden") && there(D "PPSA99170/sce_sys/param.json"), "c: ...and so is its begin");
    own("PPSA99170", 0);
    ok(said("\"ok\":true") && said("\"removed\":1") && gone(E "PPSA99170") && there(D "PPSA99170/deep/er/f"), "c: own-copy: the app's folder on the other drive goes, the one in /data/homebrew stays");
    own("PPSA99170", 0); ok(said("\"ok\":true") && said("\"removed\":0") && there(D "PPSA99170/eboot.bin"), "c: ...with none elsewhere there is nothing to do, never the last one");
    own("../PPSA1", 0); ok(said("no title id"), "c: ...and what is no title id never was");
    wipe(); app(D "PPSA99170", "now"); app(E "PPSA99170", "old"); app(D "PPSA99170-mybackup", "v6"); app(U "MihawkOS-v6-PPSA99170-keep", "v6"); sh("echo x > mnt/usb0/PPSA99170-mine.ffpkg && echo x > mnt/ext1/homebrew/PPSA99170.ffpfsc");
    own("PPSA99170", 0);
    ok(said("\"removed\":1") && gone(E "PPSA99170") && there(D "PPSA99170-mybackup/eboot.bin") && there(U "MihawkOS-v6-PPSA99170-keep/eboot.bin") && there("/mnt/usb0/PPSA99170-mine.ffpkg") && there(E "PPSA99170.ffpfsc"),
       "c: ...what only carries the id in its name is whoever's made it: nobody was asked, so it stays");
    ask("PPSA99170", D "PPSA99170");
    ok(gone(D "PPSA99170-mybackup") && gone(U "MihawkOS-v6-PPSA99170-keep") && there(D "PPSA99170/eboot.bin"), "c: ...and goes when a person presses 'clear the duplicate', as ever");
    wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "new"); sh("rm -rf mnt/ext1/homebrew/PPSA99170/sce_sys mnt/ext1/homebrew/PPSA99170/eboot.bin");
    own("PPSA99170", 0); ok(said("\"removed\":1") && gone(E "PPSA99170"), "c: ...what a stopped removal left, its eboot.bin and param.json gone, is still found and goes");
    wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "new"); sh("rm data/homebrew/PPSA99170/sce_sys/param.json");
    own("PPSA99170", 0); ok(said("\"why\":\"not-whole\"") && there(E "PPSA99170/sce_sys/param.json"), "c: ...never for a new copy that is not whole");
    wipe(); app(E "PPSA99170", "old"); own("PPSA99170", 0); ok(said("\"why\":\"not-whole\"") && there(E "PPSA99170/eboot.bin"), "c: ...nor for one that is not there at all");
    wipe(); app(E "PPSA99170", "old"); app("/mnt/ext0/homebrew/PPSA99170", "older"); app(U "PPSA99170", "x"); app(D "PPSA99170", "new"); snprintf(g_pull, sizeof(g_pull), "%s", ROOTDIR D "PPSA99170/sce_sys/param.json");
    own("PPSA99170", 0); ok(said("\"ok\":false") && there("/mnt/ext0/homebrew/PPSA99170/eboot.bin") && there(U "PPSA99170/eboot.bin"), "c: ...and it ends when the new copy is not whole any more");
    wipe(); app(E "FAKE77031", "old"); app(D "FAKE77031", "new"); snprintf(g_run, sizeof(g_run), "FAKE77031"); own("FAKE77031", 0);
    ok(said("\"why\":\"app-running\"") && there(E "FAKE77031/eboot.bin"), "c: ...nothing while that app runs");
    own("FAKE77031", 1); ok(said("\"why\":\"app-running\"") && there(D "FAKE77031/sce_sys/param.json"), "c: ...its begin neither");
    g_run[0] = 0; own("FAKE77031", 1);
    ok(said("\"aside\":1") && gone(D "FAKE77031/sce_sys/param.json") && there(D "FAKE77031/eboot.bin") && there(E "FAKE77031/sce_sys/param.json") && g_fp_dirty == 1,
       "c: begin: with a whole copy elsewhere the one in /data/homebrew is no title before it is written over");
    wipe(); app(D "FAKE77031", "new"); app(E "FAKE77031", "old"); sh("rm mnt/ext1/homebrew/FAKE77031/sce_sys/param.json"); own("FAKE77031", 1);
    ok(said("\"ok\":true") && said("\"aside\":0") && there(D "FAKE77031/sce_sys/param.json"), "c: ...and stays one when it is the only whole copy there is");
    /* /data/homebrew is a link to the M.2's folder: one copy under two names */
    wipe(); app(E "PPSA99170", "the only one"); sh("rmdir data/homebrew && ln -s ../mnt/ext1/homebrew data/homebrew");
    own("PPSA99170", 0); ok(said("\"ok\":true") && said("\"copies\":1") && there(E "PPSA99170/eboot.bin"), "c: one folder under two names is one copy: an update removes nothing of it");
    own("PPSA99170", 1); ok(said("\"aside\":0") && there(E "PPSA99170/sce_sys/param.json"), "c: ...nor does its begin set it aside");
    ask("PPSA99170", D "PPSA99170"); ok(said("only one copy") && there(E "PPSA99170/eboot.bin"), "c: ...nor does a person's 'clear the duplicate'");
    /* ---- where the archive may go ---- */
    wipe(); app(E "FAKE77031", "old");
    ok(archive_root_refusal("/data/homebrew", "FAKE77031", buf, sizeof(buf)) == NULL, "c: /data/homebrew takes an app whose old copy is in the console's own folder - it goes after");
    snprintf(g_run, sizeof(g_run), "FAKE77031");
    { const char *r = archive_root_refusal("/data/homebrew", "FAKE77031", buf, sizeof(buf)); ok(r && strstr(r, "\"why\":\"app-running\""), "c: ...and refuses only while that app runs"); }
    ok(archive_root_refusal("/data/homebrew", "FAKE77032", buf, sizeof(buf)) == NULL, "c: ...another one running is no reason");
    { const char *r = archive_root_refusal("/data/homebrew", "../PPSA1", buf, sizeof(buf)); ok(r && strstr(r, "needs its title id"), "c: ...and what is no title id never was"); }
    /* ---- the archive job ---- */
    wipe(); app(E "PPSA99170", "old"); job("v10.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_DONE && there(D "PPSA99170/eboot.bin") && there(D "PPSA99170/assets/a.pak") && !there(E "PPSA99170"),
       "c: a release opened on the console: whole in /data/homebrew, and the old copy on the other drive is gone");
    ok(strstr(g_job.msg, "Installed. The old copy on the other drive was removed.") && !strcmp(g_note, "PPSA99170=v10"), "c: ...the row says so and the release is recorded");
    { char *e = strstr(g_order, "PPSA99170/eboot.bin"), *p = strstr(g_order, "PPSA99170/sce_sys/param.json"), *a = strstr(g_order, "PPSA99170/zz/last.bin");
      ok(e && p && a && a < e && e < p && !p[strlen("PPSA99170/sce_sys/param.json") + 1], "c: ...every other file first, then eboot.bin, then sce_sys/param.json, whatever the archive's order"); }
    wipe(); app(E "PPSA99170", "old"); job("damaged.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_ERROR && there(E "PPSA99170/eboot.bin") && there(E "PPSA99170/sce_sys/param.json") && !there(D "PPSA99170/eboot.bin") && !there(D "PPSA99170/sce_sys/param.json"),
       "c: a release that does not unpack leaves the old copy whole, and what came of the new one is no app");
    wipe(); job("v10.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_DONE && !strcmp(g_job.msg, "Installed") && there(D "PPSA99170/eboot.bin"), "c: a first copy says nothing about an old one");
    wipe(); app(E "PPSA99170", "old"); snprintf(g_run, sizeof(g_run), "PPSA99170"); job("v10.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_ERROR && !strcmp(g_job.why, "app-running") && !g_extracted && !there(D "PPSA99170") && there(E "PPSA99170/eboot.bin"),
       "c: opened while the release was downloading: nothing is unpacked, and the job says why");
    wipe(); app(E "PPSA99170", "old"); snprintf(g_open_at, sizeof(g_open_at), "param.json"); job("v10.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_DONE && there(E "PPSA99170/eboot.bin") && there(D "PPSA99170/sce_sys/param.json") && strstr(g_job.msg, "its old copy on the other drive stays until it is closed"),
       "c: opened while it was unpacked: both are there, and the row says the old one stays until it is closed");
    for (int first = 0; first < 2; first++) {
        wipe(); if (!first) app(D "PPSA99170", "old"); snprintf(g_open_at, sizeof(g_open_at), "param.json"); job("v10.zip", "PPSA99170", 1);
        ok(g_job.state == JOB_DONE && !strcmp(g_job.msg, "Installed"), first ? "c: ...a first copy, opened the moment it was there: nothing about an old one" : "c: ...with no copy elsewhere there is no old one to speak of"); }
    /* both folders hold a copy: the second half of a move was owed when the next release came */
    wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "old"); job("damaged.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_ERROR && there(D "PPSA99170/assets/a.pak") && gone(D "PPSA99170/sce_sys/param.json") && there(E "PPSA99170/sce_sys/param.json") && there(E "PPSA99170/eboot.bin") && there(E "PPSA99170/deep/er/f"),
       "c: a copy in both folders, and the release stops half way: the mixture in /data/homebrew is no title, the whole copy elsewhere is");
    job("v10.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_DONE && there(D "PPSA99170/sce_sys/param.json") && gone(E "PPSA99170"), "c: ...got again, it is whole and the only one");
    wipe(); app(E "PPSA99170", "old"); app(D "PPSA99170", "old"); job("wrong.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_ERROR && there(D "PPSA99170/sce_sys/param.json") && there(E "PPSA99170/sce_sys/param.json"), "c: ...an archive that is refused changes nothing in either");
    wipe(); app(D "PPSA99170", "old"); job("damaged.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_ERROR && there(D "PPSA99170/sce_sys/param.json"), "c: ...and the only copy stays a title, as every folder app's does");
    /* what somebody named after the app, and what a removal left */
    wipe(); app(D "PPSA99170", "now"); app(D "PPSA99170-mybackup", "v6"); app(U "MihawkOS-v6-PPSA99170-keep", "v6"); sh("echo x > mnt/usb0/PPSA99170-mine.ffpkg"); job("v10.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_DONE && !strcmp(g_job.msg, "Installed") && there(D "PPSA99170-mybackup/eboot.bin") && there(U "MihawkOS-v6-PPSA99170-keep/eboot.bin") && there("/mnt/usb0/PPSA99170-mine.ffpkg"),
       "c: an ordinary update takes none of what somebody named after the app, and does not say it removed an old copy");
    wipe(); app(E "PPSA99170", "old"); snprintf(g_stuck, sizeof(g_stuck), "ext1/homebrew/PPSA99170/deep"); job("v10.zip", "PPSA99170", 1);
    ok(strstr(g_job.msg, "could not be removed") && there(E "PPSA99170/deep/er/f") && gone(E "PPSA99170/eboot.bin"), "c: (one file of the old copy would not go)");
    g_stuck[0] = 0; job("v10.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_DONE && gone(E "PPSA99170"), "c: ...the drive gives it up again: the next one takes what was left");
    wipe(); app(E "PPSA99170", "old"); snprintf(g_stuck, sizeof(g_stuck), "ext1/homebrew/PPSA99170/"); job("v10.zip", "PPSA99170", 1);
    ok(g_job.state == JOB_DONE && there(D "PPSA99170/eboot.bin") && strstr(g_job.msg, "could not be removed"), "c: an old copy that would not go is said, and the new one is there");
    wipe(); app(D "PPSA99170", "old"); app(E "PPSA11111", "a"); app(D "PPSA11111", "b");
    memset(&g_job, 0, sizeof(g_job)); snprintf(g_job.final, sizeof(g_job.final), "%s/zips/v10.zip", ROOTDIR); snprintf(g_job.ar_root, sizeof(g_job.ar_root), "%s", HOMEBREW_DIR);
    snprintf(g_job.ar_tid, sizeof(g_job.ar_tid), "PPSA99170"); g_job.ar_keep = 1; job_archive_step();
    ok(g_job.state == JOB_DONE && there(E "PPSA99170/assets/a.pak") && there(D "PPSA99170/eboot.bin"), "c: an app opened into any other folder removes nothing");
    printf("%d checks, %d bad\n", checks, bad);
    return bad ? 1 : 0;
}
'''


def wsl(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def t_c():
    try:
        r = subprocess.run(["wsl", "-e", "bash", "-lc", "cc --version"], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        r = None
    if r is None or r.returncode != 0:
        print("  SKIP (loud): no C compiler under WSL here - the console's half of this gate did not run")
        return
    text = io.open(SERVER_C, encoding="utf-8").read()
    lines = text.split("\n")
    parts = [C_HEAD]
    for a, b in (("static const char *BACKUP_EXTS[] = {", "static const char *BACKUP_EXTS[] = {"),
                 ("static const char *GAME_FOLDER_MARKERS[] = {", "};"), ("#define TREE_DEPTH_MAX", "#define TREE_DEPTH_MAX"),
                 ("typedef struct {\n", "")):
        if not b:
            continue
        x = region(lines, a, b)
        if not ok(x is not None, "c: %s is in server.c" % a):
            return
        parts.append(x)
    at = text.index("} bcopy_t;")
    parts.append(text[text.rindex("typedef struct {", 0, at):at + len("} bcopy_t;")])
    at = text.index("} keep_one_t;")
    keep = [text[text.rindex("typedef struct {", 0, at):at + len("} keep_one_t;")]]
    keep += re.findall(r"(?m)^#define KEEP_ONE_\w+ .*$", text)

    def take(names):
        out = []
        for fn in names:
            d = defn(lines, fn)
            if not ok(d is not None, "c: %s is in server.c" % fn):
                return None
            out.append(d.replace("unlink(", "test_unlink(").replace("lstat(", "test_lstat("))
        return out
    f1, f2, f3 = take(C_FUNCS_1), take(C_FUNCS_2), take(C_FUNCS_3)
    if not (f1 and f2 and f3):
        return
    parts += f1 + ["static int pl_tid_ok(const char *t);", "static long long tree_bytes(const char *path, int depth);"] + f2 + [C_MID] + keep + f3
    # (the app's own folder is this test's, by its one name; the refusal is asked with the console's name for it)
    ok('#define OWN_APP_ROOT "/data/homebrew"\n' in text and '"/data/homebrew"' not in "".join(f3).split(
        "static const char *archive_root_refusal(")[0], "c: an app's own folder is under /data/homebrew, and is named in one place")
    # ONLY A MARKED POST REACHES IT, and the table that holds a route to the browser's own word has it.
    tbl, hp, hg = (defn(lines, x) or "" for x in ("route_changes_state", "handle_post", "handle"))
    ok(tbl.count('"/api/game/own-copy"') == 1 and hp.count("own_copy_route(fd, rawpath);") == 1 and hg and "own-copy" not in hg
       and text.count("own_copy_route(") == 2 and '\\"own_copy\\":1' in text,
       "c: own-copy is served by the POST handler alone, is in the table of the routes that change something, and the console "
       "says that it has it (caps.own_copy)")
    a = text.index('    if (!strcmp(path, "/api/game/dedupe")) {')
    z = text.index('    if (!strcmp(path, "/api/game/delete-backup")) {', a)
    parts.append("static void dedupe_route(int fd, const char *rawpath) {\n    const char *path = \"/api/game/dedupe\";\n%s}\n" % text[a:z])
    parts.append(C_MAIN)
    root = os.path.join(TMP, "cons")
    os.makedirs(os.path.join(root, "zips"))
    rel = [("PPSA99170/sce_sys/param.json", b'{"titleId":"PPSA99170"}'), ("PPSA99170/eboot.bin", b"\x7fELF new"),
           ("PPSA99170/assets/a.pak", b"ten" * 50), ("PPSA99170/zz/last.bin", os.urandom(3000)), ("README.md", b"x")]
    for name in ("v10.zip", "damaged.zip"):
        with zipfile.ZipFile(os.path.join(root, "zips", name), "w", zipfile.ZIP_STORED) as zf:
            for k, v in rel:
                zf.writestr(k, v)
    with zipfile.ZipFile(os.path.join(root, "zips", "wrong.zip"), "w", zipfile.ZIP_STORED) as zf:
        for k, v in rel:
            zf.writestr(k.replace("PPSA99170", "PPSA00001"), v.replace(b"PPSA99170", b"PPSA00001"))
    p = os.path.join(root, "zips", "damaged.zip")
    b = bytearray(io.open(p, "rb").read())
    i = bytes(b).index(rel[3][1])
    b[i + 100] ^= 0xFF
    with io.open(p, "wb") as h:
        h.write(bytes(b))
    src = os.path.join(TMP, "one.c")
    with io.open(src, "w", encoding="utf-8", newline="\n") as h:
        h.write("\n\n".join(parts))
    # THE FILES LIE ON LINUX'S OWN DISK: links and a folder thirteen deep are its, not a Windows drive's.
    exe, box = "/tmp/pms-onecopy-%d" % os.getpid(), "/tmp/pms-onecopy-%d.d" % os.getpid()
    cmd = ('rm -rf %s && mkdir -p %s && cp -r "%s" %s/zips && cc -O1 -w -pthread -I "%s" -DROOTDIR=\'"%s"\' -o %s "%s" && %s; '
           'rc=$?; rm -rf %s %s; exit $rc'
           % (box, box, wsl(os.path.join(root, "zips")), box, wsl(SHARED), box, exe, wsl(src), exe, exe, box))
    r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, encoding="utf-8", errors="replace", timeout=600)
    out = (r.stdout or "") + (r.stderr or "")
    m = re.search(r"(\d+) checks, (\d+) bad", out)
    for ln in re.findall(r"(?m)^  FAIL: (.*(?:\n     .*)?)", out):
        ok(False, ln.split("\n")[0], ln)
    if m:
        n[0] += int(m.group(1)) - int(m.group(2))
    ok(bool(m) and r.returncode == (1 if int(m.group(2)) else 0), "c: the console's own functions ran to the end", out[-1500:])


GROUPS = (("pc", (t_pc_move, t_pc_stopped_anywhere, t_pc_app_runs, t_pc_both_folders, t_pc_old_stays, t_pc_old_shop,
                  t_pc_newer_elsewhere, t_pc_stopped_after, t_pc_mounter, t_pc_places, t_pc_names)), ("c", (t_c,)), ("page", (t_page, t_page_send)))


def main():
    want = [a for a in sys.argv[1:] if not a.startswith("-")]
    try:
        for name, fns in GROUPS:
            for fn in fns if (not want or name in want) else ():
                before = len(fails)
                try:
                    fn()
                except Exception as e:                                        # noqa: BLE001
                    import traceback
                    traceback.print_exc()
                    ok(False, "%s: %s ran to its end" % (name, fn.__name__), repr(e))
                if len(fails) > before:
                    print("  (%s)" % fn.__name__)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
        shutil.rmtree(_CFG_DIR, ignore_errors=True)
    print("test_one_copy: %s (%d checks)" % ("FAIL" if fails else "OK", n[0]))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
