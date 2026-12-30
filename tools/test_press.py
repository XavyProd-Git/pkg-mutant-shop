# -*- coding: utf-8 -*-
"""Run and Send again, on consoles that are made of files - offline.

    python tools/test_press.py
    python tools/test_press.py t_run_again          runs only the tests named

A tile has two verbs. RUN starts the newest copy the console can have now, also when the payload runs already. SEND AGAIN
puts the newest copy there is on the console and starts it. Neither ever puts an older copy over a newer one, and nothing
is asked about it: what cannot be done at once is done later by itself, and what cannot be done at all is one sentence.

The consoles here keep files, processes and nothing else. They answer by them, and what is sent to them changes
them - so a check reads what lies and runs on the console after a press, not what was called. The routes keep the
rules of ps5-app/onconsole/server.c as far as a press meets them (its own test is tools/test_pldmgr_c.py).
"""
# Each was perturbed once in companion/server.py or companion/payloads.py, the file run and the code put back:
# PERTURBED: newer_there finds nothing newer -> t_never_older "no door of this PC's puts an older payload, or an older shop, over a newer one", t_never_older_apps "Send again leaves the newer app as it is"
# PERTURBED: a delivery does not ask it; a download of our shop places it on every console -> t_never_older "no door of this PC's"
# PERTURBED: Send again sends whatever lies there; our own shop is sent whatever runs there -> t_never_older "no door of this PC's", t_newest_goes "Send again starts the console's newer one", t_our_shop "the newer one that lies there"
# PERTURBED: _pl_own_up puts nothing in place -> t_never_older "no door of this PC's" (the older of the console's own two copies was started)
# PERTURBED: an older page's `downgrade` not read -> t_never_older "an older page's `downgrade` is its user's yes"
# PERTURBED: a press on an app is not held back -> t_never_older_apps "Send again leaves the newer app as it is", "the copy kept on the console leaves the newer app as it is"
# PERTURBED: run_again says load for restart; is not asked at all -> t_run_again "ftp-runs, run", "nanodns-runs-game, run"
# PERTURBED: _pl_run_later writes nothing down -> t_waits_and_is_done "run of shadowmountplus under a game"
# PERTURBED: what the console keeps has no row in the Queue -> t_waits_and_is_done "run of nanodns under a game"
# PERTURBED: Cancel leaves the action waiting -> t_waits_and_is_done "its Cancel in the Queue ends it"
# PERTURBED: _pl_pending_again does not wait for the game -> t_waits_and_is_done "as long as the game runs"
# PERTURBED: what only GoldHEN's folder holds is left there -> t_newest_goes "Run on a PS4 starts what only GoldHEN's folder holds"
# PERTURBED: the load asked as a GET -> t_newest_goes "the console is asked for it by a marked POST"
# PERTURBED: that a newer one was kept is not said -> t_newest_goes "Send again starts the console's newer one"
# PERTURBED: the project's newest release not looked at -> t_behind "brings the project's newer release first"
# PERTURBED: the press that comes back from its download still `async` -> t_behind "goes on with this PC's copy when the project cannot be asked"
# PERTURBED: nothing is started first -> t_requires "run of OnionHEN starts Kstuff-NG first and says both"; not waited for -> "is not run when Kstuff-NG does not come up"
# PERTURBED: a second download of what did not come -> t_requires "a download that brought nothing is not asked for again"
# PERTURBED: _pl_is_up without loaded_once -> t_requires "any project's kstuff is one"
# PERTURBED: the answer of the press inside passed on as one value -> t_requires ends in an error
# PERTURBED: no conflict looked for -> t_conflict, each
# PERTURBED: a busy console's shop is ended -> t_our_shop "a busy PS5 is left at its work", "a busy PS4 ..."
# PERTURBED: another PC is sent this PC's name for the console -> t_other_pc "it is told which console by that console's own id"
# PERTURBED: a console id nobody here has is taken for any console -> t_other_pc "reaches none of its own"
# PERTURBED: another PC's older copy asked for; its "not my console" ends the press -> t_other_pc "its older copy is not asked for", "one that does not know the console ends no press here"
# PERTURBED: a console that does not answer is written to -> t_silent ends in an error
# PERTURBED: copies_there without Payload Manager's repository; repo_first finds none; its copy left to the console's own restart -> t_never_older "no door of this PC's", t_newest_goes "Payload Manager's own repository"
# PERTURBED: what is at work not asked by newer_there; outruns_copies says nothing -> t_never_older "no door of this PC's", t_newest_goes "starts nothing over the newer one at work"
# PERTURBED: ...nor that no copy lies there at all -> t_run_again "that runs a newer one it has no copy of leaves it running"
# PERTURBED: _pl_own_up stages the folder's only copy for no restart; reads no folder of an older console -> t_run_again "with a copy in this app's folder alone restarts it"
# PERTURBED: _pl_own_up done where nothing lies -> t_run_again "of what has no copy on the console is none", "stops nothing it has no copy of"; the console's no-slot a failure -> "a console that has no copy left to start says that it runs on"
# PERTURBED: _pl_run_puts says no; asked beside another project's copy -> t_run_again "puts this PC's newer copy there", "nothing while another project's copy runs under its name"
# PERTURBED: what works answered as a failed press -> t_run_again "ps4mount-runs-its-own-page, run"
# PERTURBED: the console's game-running is no refusal this PC knows; is not waited for -> t_game_in_between, both
# PERTURBED: Payload Manager's own not asked about before it is sent -> t_newest_goes "where 0.6.6 runs writes nothing"
# PERTURBED: a newer one that was started said as "nothing was sent" -> t_newest_goes "Send again starts the console's newer one", t_our_shop "send on the PS5 starts the newer one that lies there"; a loaded kstuff's refusal before it -> t_newest_goes "Send again of a loaded kstuff"
# PERTURBED: the record of a start taken for its coming up; no time given to it -> t_requires "waits until Kstuff-NG shows", "does not come up (it ends)"
# PERTURBED: what is needed not downloaded before the item; the press that comes back no longer this PC's own -> t_requires "with neither on this PC both are downloaded", "the press that came back first goes on after the other's download"
# PERTURBED: another PC's press downloads here; its "first-not-here" ends the press; `_again` sent on to it -> t_requires "another PC's press queues no download here", "the PC that asked goes on by itself"
# PERTURBED: a dry run goes on -> t_requires "a dry run starts neither"
# PERTURBED: conflict_running without loaded_once -> t_conflict "that was started a moment ago is there"; asked only with a file here -> "with no file here"; the mounters' sentence for two enablers -> "ends in one sentence"
# PERTURBED: no turn (_pl_turn's lock); none read again after waiting for it; one for each payload -> t_at_once "the two homebrew enablers"
# PERTURBED: a kstuff started by Payload Manager -> t_at_once "the console starts a kstuff this PC has put there"
# PERTURBED: what waits for our shop started from this PC whatever lies there -> t_our_shop "the newer one that was put there while it waited (PS4)"
# PERTURBED: the same press at the same moment is a second one -> t_at_once "the FTP server twice", "the FTP server, sent twice"
# PERTURBED: ...and one of hours ago is the same press -> t_at_once "run beside an Update of one that ran once", "send beside ..."
# PERTURBED: what was read before a start goes on being answered -> t_seen_at_once "the very next look after a Run"
# PERTURBED: a press that was made by hand leaves the one that waits; one that did not work out ends it -> t_waits_once "pressed again after the game", "one that was refused leaves the wait as it is"
# PERTURBED: the record of a start since then not read -> t_waits_once "one that was started by another PC is not started again"
# PERTURBED: a console that was switched off and on not seen; the copy that still waits there not asked about; a rest taken for a restart -> t_waits_once "it runs the newest copy since its start", "it started the older copy", "it was only in rest mode"
# PERTURBED: our shop started again whoever started it since; or the console -> t_our_shop "another PC started it", "the console was switched off and on"
# PERTURBED: when the shop was started read after the file was sent; its age read after the console's uptime -> t_our_shop "the file took twenty seconds"; "each answer took eight"
# PERTURBED: the Updates list's Restart of our shop not held back by what the console is at; the build that lies there not named -> t_our_shop "a Restart from the Updates list waits"
# PERTURBED: a Run of the build that runs taken for the update, or every Run for a mere restart -> t_our_shop "a mere restart when it brings no other build"
# PERTURBED: LPZ Framegen's new copy promised for its game's next start, by an Update; by a Run -> t_run_again "so does what an Update of LPZ Framegen leaves to do", "run of a running LPZ Framegen"
# PERTURBED: a Restart of a mod that cannot be stopped names a page of its own -> t_run_again "a Restart of it, which an older page still has"
# PERTURBED: a copy that lies there already worded by the restart rule -> t_run_again "a copy of PS Patch System that lies there already"
# PERTURBED: why what is needed was not started only in the whole sentence -> t_requires "is not run when"
import io
import json
import os
import re
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import test_pl_deliver as D  # noqa: E402  (its server, its fleet, no network)

S, P = D.S, D.P
ok, stub = D.ok, D.stub
CAT = json.load(io.open(os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8"))["items"]
PB, SLOTS, GH, REPO = P.CONSOLE_PAYLOAD_DIR, P.PLDMGR_LOCAL, P.GOLDHEN_PAYLOAD_DIR, P.PLDMGR_DIR + "/repo"
FILES, WRITES = {}, threading.Lock()                # bytes -> the file of this PC that holds them


def build(v, stem="x", plat="PS5"):
    """A build of something: an ELF whose version can be read off it - and, for our own shop, by the app as well."""
    if not v:
        return None
    ours = stem.startswith("pkg-mutant-shop")
    tail = ((b'var APP_VERSION="' + v.encode() + b'"') if ours else b"BUILD " + stem.encode() + b" " + v.encode()) + b"\0"
    return D.ELF_HEAD + b"\1" * 300 + plat.encode() + tail + b"\2" * 60


def ver(data):
    m = re.search(rb'(?:APP_VERSION="|BUILD [^ ]+ )([0-9.]+)"?\0', data or b"")
    return m.group(1).decode() if m else ""


def older(a, b):
    return bool(a and b) and P.version_cmp(a, b) == -1


class Console(D.FakeBridge):
    """`knows`: it names its copies by version ("sha": by their bytes alone); `api` 2: 3.99.5 and later, 1: older;
    `caps`: 4.0.0's."""

    def __init__(self, c, plat, knows=True, api=2, caps=True):
        D.FakeBridge.__init__(self, c, plat)
        self.knows, self.api = knows, api
        self.caps = dict(D.CAPS, load_slot=1) if caps and plat == "PS5" else None
        self.files, self.procs, self.ran, self.unnamed = {}, {}, {}, set()
        self.game, self.busy, self.answers, self.shop = "", 0, True, ""
        self.put, self.starts, self.beside, self.asked, self.items = [], [], [], [], []
        self.ends = set()                              # what ends by itself the moment it is started
        self.comes, self.coming = {}, {}               # stem -> how many looks its process takes to show
        self.refuses = {}                              # stem -> what its start is answered with
        self.vfile = {}                                # stem -> what a program that updates itself says it is
        self.pm_self = None                            # what Payload Manager says of itself
        self.game_comes = ""                           # a game that is started between the press's look and its start
        self.boot, self.up, self.at = 1792888611, 6000, {}           # (at: stem -> the boot mark and uptime of its last start)
        self.fw = None                                 # (4.0.3: the firmware it says, where a case says one; else api2_answer's)
        self.shop_at = 50                              # the uptime at which the shop that answers was started

    # ---- what it holds ----
    def item_of(self, stem):
        return next((i for i in self.items if P.item_stem(i) == stem or P.run_stem(i) == stem), {"platform": self._plat})

    def where(self, stem, kind):
        """The path of its copy there: "pb" this app's folder, "slot" Payload Manager's or GoldHEN's, "repo" the one Payload
        Manager installed from its own repository."""
        root = {"pb": PB, "slot": SLOTS + "/" + stem if self._plat == "PS5" else GH, "repo": REPO + "/" + stem + "@0a1b2c3d"}[kind]
        return next((p for p in sorted(self.files) if os.path.dirname(p) == root and P.proc_stem(os.path.basename(p)) == stem), "")

    def have(self, stem, pb=None, slot=None, runs=None, repo=None):
        if pb:
            self.files["%s/%s.elf" % (PB, stem)] = pb
        if slot:
            f = (self.item_of(stem).get("file_as") or self.item_of(stem).get("file") or stem + ".elf")
            self.files["%s/%s" % (SLOTS + "/" + stem if self._plat == "PS5" else GH, f)] = slot
        if repo:
            self.files["%s/%s@0a1b2c3d/%s_v%s.elf" % (REPO, stem, stem, ver(repo))] = repo
        if runs:
            self.go(stem, runs, "boot")
            self.starts.pop()

    def copies(self, stem, *more):
        return dict((k, ver(self.files.get(self.where(stem, k)))) for k in ("pb", "slot") + more)

    def running(self, stem):
        return ver(self.procs.get(P.run_stem(self.item_of(stem))))

    def go(self, stem, data, how):
        rs = P.run_stem(self.item_of(stem))
        self.starts.append((stem, ver(data), how))
        self.ran[rs] = data
        if how != "boot":                              # (what it was started by itself was there before anybody looked)
            self.at[rs] = (self.boot, self.up)
            self.shop_at = self.up if stem.startswith("pkg-mutant-shop") else self.shop_at
        if self.comes.get(stem):
            self.coming[rs] = [self.comes[stem], data]
        elif stem not in self.ends:
            self.procs[rs] = data
        if stem.startswith("pkg-mutant-shop"):
            self.shop = ver(data)

    # ---- what it says ----
    def row(self, path, stem, **more):
        data = self.files[path]
        v = ver(data) if self.knows is True else ""
        return dict({"n": stem, "f": os.path.basename(path), "s": len(data), "m": 1, "sha": P.hashlib.sha256(data).hexdigest(),
                     "rv": v, "vf": "journal" if v else "", "ns": P.hashlib.sha256(data).hexdigest(), "by": "pc"}, **more)

    def answer(self):
        if not self.answers:
            return None
        for rs in list(self.coming):
            self.coming[rs][0] -= 1
            if self.coming[rs][0] <= 0:
                self.procs[rs] = self.coming.pop(rs)[1]
        stems = sorted({P.item_stem(i) for i in self.items if i.get("kind") == "payload"})
        st = {"live": [], "live_x": [], "live_asked": sorted(set(stems) | {P.run_stem(i) for i in self.items}), "have": [], "ran": [],
              "pm": [], "gh": [], "pm_repo": [], "vfile": [{"n": n, "v": v} for n, v in self.vfile.items()]}
        for s in stems:
            p = self.where(s, "pb")
            if p:
                st["have"].append(dict(self.row(p, s), n=os.path.basename(p)))
            p = self.where(s, "slot")
            if p:
                st["pm" if self._plat == "PS5" else "gh"].append(self.row(p, s, slot=s, layout=2, primary=True))
            p = self.where(s, "repo")
            if p:                                          # (Payload Manager wrote down what it installed there)
                st["pm_repo"].append(self.row(p, s, slot="repo/%s@0a1b2c3d" % s, layout=2, primary=False, kind="repo",
                                              rv=ver(self.files[p]), **{"from": self.item_of(s).get("repo") or ""}))
        for rs, data in self.procs.items():
            st["live"].append(rs + ".elf")
            st["live_x"].append({"n": rs, "pid": 100})
        for rs, data in self.ran.items():
            st["ran"].append({"n": rs, "sha": P.hashlib.sha256(data).hexdigest(), "rv": ver(data) if self.knows is True else "",
                              "path": "/x", "at": 1, "boot": self.at.get(rs, (1792888611, 100))[0], "up": self.at.get(rs, (0, 100))[1],
                              "now": abs(self.boot - self.at.get(rs, (1792888611,))[0]) <= 120, "by": "run"})
        a = D.api2_answer(self._plat, self.c["console_id"], st, game=self.game, busy=self.busy, up=self.up, boot=self.boot,
                          **({"fw": self.fw} if self.fw is not None else {}))
        a["shop_version"] = self.shop or "4.0.0"
        if self.caps:
            a["caps"] = dict(self.caps)
        if self.pm_self:
            a["pm_self"] = dict(self.pm_self)
        if self.api < 2:
            a.pop("api")
            for k in ("pm", "gh", "ran", "live_x", "pm_repo", "vfile"):
                a["state"].pop(k)
            a["state"]["have"] = [{"n": r["n"], "s": r["s"]} for r in a["state"]["have"]]
        return a

    # ---- what reaches it ----
    def fs_write(self, path, data, timeout=0, size=None):
        data = data if isinstance(data, bytes) else data.read()
        if path.endswith(".json"):
            return True
        self.put.append((path, ver(data)))
        self.files[path] = data
        return True

    def fs_read(self, path, timeout=0, **k):
        return self.files.get(path)

    def fs_list(self, path, timeout=0):
        return [{"name": os.path.basename(p), "size": len(d)} for p, d in self.files.items() if os.path.dirname(p) == path]

    @property
    def pldmgr(self):
        return self if self._plat == "PS5" else None

    def layout(self):
        return 2

    def listing(self):
        return {"items": [{"path": p, "filename": os.path.basename(p)} for p in self.files if p.startswith(SLOTS + "/")]}

    def processes(self):
        return [{"name": n + ".elf", "pid": 100} for n in self.procs]

    def load(self, path):
        """Payload Manager: it starts what it is told, beside whatever runs."""
        data = self.files.get(path)
        stem = P.proc_stem(os.path.basename(path))
        rs = P.run_stem(self.item_of(stem))
        if data is None:
            return False
        if rs in self.procs and rs not in self.unnamed and stem not in P.SELF_REPLACING and not stem.startswith("pkg-mutant-shop"):
            self.beside.append(stem)
        self.go(stem, data, "manager")
        return True

    def restart_payload(self, rstem, path):
        if rstem not in self.procs or rstem in self.unnamed:
            return {"state": "failed", "why": "no-process", "msg": ""}
        self.procs.pop(rstem)                              # (it is stopped before anybody knows whether there is another to start)
        if path not in self.files:
            return {"state": "failed", "why": "load-refused", "msg": "It did not come back - start it from its tile"}
        self.go(P.proc_stem(os.path.basename(path)), self.files[path], "restart")
        return {"state": "done", "why": "", "msg": ""}

    def posted(self, data):
        """GoldHEN's loader: it runs the bytes it is handed."""
        stem = next((P.item_stem(i) for i in self.items if i.get("ours")), "x")
        self.go(stem if b"APP_VERSION" in data else "x", data, "posted")

    def route(self, path, post):
        u, _s, q = path.partition("?")
        q = dict((k, v[0]) for k, v in S.parse_qs(q).items())
        self.asked.append((u, q, post))
        if not self.answers:
            return 0, None
        if u == "/api/health":
            return 200, {"on_console": True, "version": self.shop or "4.0.0", "built": "b" + self.shop, "receiving": 0, "moving": False,
                         "uptime_s": self.up - self.shop_at}
        if u == "/api/payloads/deferred":
            return 200, {"ok": True, "rows": []}
        if u == "/api/payloads/restarted":
            return 200, {"ok": True, "id": 3, "state": "done", "why": "", "msg": ""}
        if u == "/api/payloads/load":
            return self.r_load(q, post)
        if u == "/api/payloads/apply" and self.api >= 2 and post:
            return self.r_apply(q)
        return (200, {"ok": True}) if u == "/api/payloads/record" else (404, None)

    def r_load(self, q, post):
        stem = P.proc_stem(q["name"])
        it = self.item_of(stem)
        rs, marked = P.run_stem(it), bool(post and self.caps)
        if stem in self.refuses:
            return 409, dict(self.refuses[stem])
        if stem in P.ONCE_PER_BOOT and rs in self.ran and (rs in self.procs or not it.get("proc")):
            return 409, {"ok": False, "error": "once-per-boot", "detail": "One is already loaded in this boot."}
        self.game = self.game_comes or self.game
        if rs in self.procs and self.api >= 2 and not (marked and q.get("again") == "1" and stem in P.SELF_REPLACING) \
                and not (self._plat == "PS4" and it.get("ours")):
            return 200, {"ok": True, "already_running": True, "ran": "", "message": "It is already running."}
        if rs in self.procs and self.game and stem in P.GAME_GUARD:
            return 409, {"ok": False, "error": "game-running", "detail": "A game is running - close it, then start it again."}
        pb, slot = self.where(stem, "pb"), self.where(stem, "slot")
        if not slot:
            src = pb
        elif not pb:
            src = slot if marked else ""               # (caps.load_slot; a PS4 starts nothing that its own folder lacks)
        else:                                          # its own folder's goes over the slot's when it is newer by name
            src = slot
            if self.knows is True and older(ver(self.files[slot]), ver(self.files[pb])):
                self.files[slot] = self.files[pb]
        if not src:
            return 404, {"ok": False, "error": "not-here"}
        self.go(stem, self.files[src], "load")
        return 200, {"ok": True, "ran": src}

    def r_apply(self, q):
        stem = P.proc_stem(q["name"])
        it, rs = self.item_of(stem), P.run_stem(self.item_of(stem))
        out = {"ok": True, "staged": "", "restart": "skipped", "rid": 0, "why": "", "running": rs in self.procs, "steps": []}
        if q.get("stage") != "0":
            src = "%s/%s" % (PB, q["name"])
            if src not in self.files:
                return 404, {"ok": False, "error": "no_such_file"}
            if q.get("sha") and P.hashlib.sha256(self.files[src]).hexdigest() != q["sha"]:
                return 409, {"ok": False, "error": "sha_mismatch"}
            dest = self.where(stem, "slot") or "%s/%s" % (SLOTS + "/" + stem if self._plat == "PS5" else GH, q.get("pm") or q["name"])
            self.put.append((dest, ver(self.files[src])))
            self.files[dest] = self.files[src]
            out.update(staged=dest, steps=[{"k": "note", "state": "done"}, {"k": "stage", "state": "done"}])
        if q.get("restart") == "1" and self._plat == "PS5":
            facts = dict(on_update=str(it.get("on_update") or ""), jailbreak=it.get("layer") == "jailbreak",
                         game_guard=bool(it.get("game_guard")), game_running=bool(self.game), transfer_running=bool(self.busy),
                         proc=rs if rs != stem else "")
            x = (P.explicit_restart_decision if q.get("explicit") == "1" else P.restart_decision)(stem, "PS5", rs in self.procs, **facts)
            why = x.get("why") or ""
            if x["action"] != "restart" and not (q.get("explicit") == "1" and stem in P.SELF_REPLACING and why != "game-running"):
                if q.get("defer") == "1" and why in ("game-running", "transfer-running"):
                    out.update(restart="deferred", deferred=True, why=why)
                else:
                    out.update(why=why)
            elif rs in self.unnamed or stem in P.SELF_REPLACING:
                out.update(restart="failed", why="no-process", message="It is not in Payload Manager's list, so it was not restarted")
            elif not self.where(stem, "slot"):
                out.update(restart="failed", why="no-slot", message="Payload Manager has no copy of it to start - send it again")
            else:
                self.go(stem, self.files[self.where(stem, "slot")], "restart")
                out.update(restart="started", rid=3)
        return 200, out


class House(object):
    """One PC, its folder and its catalogue, and the consoles of the fleet."""

    def __init__(self, items, here=None, names=None, **con):
        """`here`: {id: the bytes of this PC's copy}; `names`: what its release memory says, {id: tag}."""
        self.srv = D.make_server()
        self.items, self.here, self.names, self.downloads = [dict(i) for i in items], dict(here or {}), dict(names or {}), []
        self.known, self.peers, self.slept = {}, [], 0
        self.curated = {}                              # ({"payloads": ...}: what tells that two projects share a stem)
        self.con = {}
        for c in self.srv.fleet.consoles:
            b = Console(c, str(c["platform"]).upper(), **con)
            b.items = [i for i in self.items if i["platform"] == b._plat]
            if any(P.moved_refusal(i, {}, "") for i in b.items):
                b.shop = "4.0.1"                       # (4.0.1: what moved its file goes to such a shop alone - test_carried)
            self.con[c["id"]] = self.srv.fleet.bridges[c["id"]] = b
        self.srv.peers = type("Reg", (), {"known": lambda s: list(self.peers)})()
        self.fix()

    def fix(self):
        for i in self.items:
            data = self.here.get(i["id"])
            i.update(have=bool(data), version="", version_from="", sha256="")
            if data:
                i.update(version=ver(data), version_from="file" if i.get("ours") else "release", size=len(data),
                         sha256=P.hashlib.sha256(data).hexdigest())

    def path(self, data):
        with WRITES:                                       # (asked by presses that come together: never a name without its file)
            if data not in FILES:
                FILES[data] = os.path.join(D._TMP, "press-%d.elf" % len(FILES))
                with io.open(FILES[data], "wb") as f:
                    f.write(data)
            return FILES[data]

    def ip(self, ip):
        return next(b for b in self.con.values() if b.ip == ip)

    def run(self, fn):
        h = self

        def sleep(s):
            h.slept += 1
            h.clock += s

        h.clock = D.time.time()

        class Posted(object):
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return b""

        def post(req, timeout=0, **k):
            m = re.match(r"http://([0-9.]+):9090/\Z", getattr(req, "full_url", ""))
            if not m:
                raise OSError("no network")
            h.ip(m.group(1)).posted(req.data)
            return Posted()
        stub(P, "console_state", lambda ip, timeout=6.0, **k: (
            lambda a: P.parse_console_doc(json.loads(json.dumps(a))) if a else None)(h.ip(ip).answer()))
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: h.ip(ip).route(path, post))
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "note_taken_on_console", lambda *a, **k: True)
        stub(P, "known_versions", lambda root=None: dict(h.known))
        stub(P, "live_catalog", lambda cfg, web: ({"items": [dict(i) for i in h.items], "curated": h.curated}, "sig"))
        stub(P, "local_path", lambda cfg, it: h.path(h.here[it["id"]]) if h.here.get(it.get("id")) else None)
        stub(P, "bundled_ours", lambda it: None)
        stub(P, "release_known", lambda it: {"tag": h.names[it["id"]], "assets": []} if h.names.get((it or {}).get("id")) else None)
        stub(P.urllib.request, "urlopen", post)
        stub(P.time, "sleep", sleep)
        stub(P.time, "time", lambda: h.clock)
        stub(S, "console_probe", lambda ip, timeout=1.5: (
            {"on_console": True, "console_id": h.ip(ip).c["console_id"], "version": h.ip(ip).shop or "4.0.0"} if h.ip(ip).answers else None))
        try:
            return fn()
        finally:
            D.unstub()
            P.urllib.request.urlopen = D._no_network

    def press(self, what, ident, plat="PS5", **body):
        b = dict({"id": ident, "platform": plat, "console": plat.lower(), "confirm": 1, "async": 1, "from": "tile"}, **body)
        b = dict((k, v) for k, v in b.items() if v is not None)
        what = b.pop("_what", what)
        return self.run(lambda: D._doc(S._DetachedHandler(self.srv)._payloads_act(what, json.loads(json.dumps(b)))))

    def deliver(self, ident, plat="PS5", **body):
        b = dict({"id": ident, "platform": plat, "console": plat.lower(), "confirm": 1}, **body)
        return self.run(lambda: D._doc(S._DetachedHandler(self.srv)._payloads_deliver(b)))

    def later(self, gone=lambda: None):
        """This PC's own next looks, until nothing is left to do there."""
        gone()

        def look():
            for i in range(1, 4):
                S.pl_pending_tick(self.srv, now=self.clock + 400 * i, start=lambda fn: fn())
        stub(S.pcfolders, "test_mode", lambda: False)
        return self.run(look)


def cat(ident, plat="PS5", **more):
    it = next(i for i in CAT if i["id"] == ident and i["platform"] == plat)
    return dict(it, **more)


OURS5, OURS4 = cat("pkg-mutant-shop"), cat("pkg-mutant-shop", "PS4")


# ==================================================================================================
def t_never_older():
    """NO PRESS PUTS AN OLDER COPY OVER A NEWER ONE, AND NONE STARTS ONE. Every payload class of either console and our own
    shop, with each of its copies older, newer or missing, running or not, named by the console or by this PC
    alone, with one that Payload Manager installed from its own repository, and with one at work that lies there no longer,
    against this PC's 2.0 - through every door there is: the tile's two presses, an older page's, another PC's
    press, the delivery an Update, a Get or a debt makes, and the copy a download of our shop leaves on every
    console. What lies at either place is never older than it was, and what runs is never older than the
    newest that was there."""
    doors = [("run", lambda h, i, p: h.press("run", i, p)), ("send", lambda h, i, p: h.press("send", i, p)),
             ("send of an older page", lambda h, i, p: h.press("send", i, p, **{"from": None, "async": None})),
             ("another PC's run", lambda h, i, p: h.press("run", i, p, via_peer=1, console="cid" + p[2:], console_id="cid" + p[2:])),
             ("another PC's send", lambda h, i, p: h.press("send", i, p, via_peer=1, console="cid" + p[2:], console_id="cid" + p[2:])),
             ("update", lambda h, i, p: h.deliver(i, p, mode="update", **{"from": "updates"})),
             ("get", lambda h, i, p: h.deliver(i, p, mode="get")),
             ("a debt", lambda h, i, p: h.deliver(i, p, mode="update", owed=1)),
             ("a download of our shop", lambda h, i, p: h.run(lambda: S._DetachedHandler(h.srv)._place_ours(
                 next(x for x in h.items if x["id"] == i and x["platform"] == p))))]
    kinds = [cat("ftpsrv"), cat("vi-patch"), cat("omnipad-ps5"), cat("hyperhen"), cat("ftpsrv", "PS4"), OURS5, OURS4,
             dict(cat("ftpsrv"), id="my-tool", file="my-tool.elf", title="My Tool", asset="", repo=None, curated=False, curated_key="",
                  on_update="", port=0)]
    n, bad, moved = 0, [], 0
    for it in kinds:
        stem, plat = P.item_stem(it), it["platform"]
        # (Payload Manager's repository has copies of what its project publishes, on a PS5 alone.)
        repos = ("", "1.0", "3.0") if it["id"] in ("ftpsrv", "hyperhen") and plat == "PS5" else ("",)
        for pb, slot, repo in ((p_, s_, r_) for p_ in ("", "1.0", "3.0") for s_ in ("", "1.0", "3.0") for r_ in repos):
            for runs in sorted({"", slot or pb or repo} | ({"3.0"} if it.get("repo") and not it.get("ours") else set())):
                for knows in (True, "sha"):
                    if it["id"] == "my-tool" and "3.0" in (pb, slot):
                        continue                        # (nothing publishes it: the file its user has just built goes)
                    if it.get("ours") and (knows == "sha" or (plat == "PS5" and pb)):
                        continue                        # (a console reads our own version out of the file itself, and a
                                                        #  PS5's shop removes its own build from the folder it never starts it from)
                    for label, door in doors:
                        if label.startswith("a download") and not it.get("ours"):
                            continue
                        h = House([it], {it["id"]: build("2.0", stem, plat)}, knows=knows)
                        b = h.con[plat.lower()]
                        b.have(stem, build(pb, stem, plat), build(slot, stem, plat), build(runs, stem, plat), build(repo, stem, plat))
                        if knows == "sha":              # the bytes are named by this PC's own table
                            h.known = dict((P.hashlib.sha256(build(v, stem, plat)).hexdigest(), {"version": v, "from": it.get("repo") or ""})
                                           for v in ("1.0", "3.0"))
                        was, ran = b.copies(stem, "repo"), b.running(stem)
                        if it.get("ours"):
                            b.shop = ran or "1.0"
                        top = max([v for v in list(was.values()) + [ran] if v] or [""])
                        d = door(h, it["id"], plat)
                        now = b.copies(stem, "repo")
                        n += 1
                        moved += bool(b.put or b.starts)
                        why = []
                        if any(older(now[k], was[k]) or (was[k] and not now[k]) for k in now):
                            why.append("a copy is older than it was")
                        if [v for _p, v in b.put if older(v, top)]:
                            why.append("an older one was sent")
                        if older(b.running(stem), ran) or [s for s in b.starts if older(s[1], top)]:
                            why.append("an older one was started")
                        if ran and not b.running(stem):
                            why.append("what ran was stopped")
                        if not ran and not b.starts and label in ("run", "send") and not why and d.get("ok") is not True:
                            why.append("it was not started")
                        if b.beside:
                            why.append("a second one was started beside it")
                        if why:
                            bad.append("%s of %s %s (pb %s, slot %s, repository %s, runs %s, named %s): %s - %r"
                                       % (label, plat, it["id"], pb, slot, repo, runs, knows, "; ".join(why), (d, was, now, b.put, b.starts)))
    ok(n > 3000 and moved > 1200 and not bad, "never older: no door of this PC's puts an older payload, or an older shop, over a newer one "
       "(%d cases)" % n, "%d of %d: %s" % (len(bad), n, " || ".join(bad[:3])))
    # ...EXCEPT AN OLDER PAGE'S SECOND PRESS, which has said so in words. Our own shop not even then.
    for it, want in ((cat("ftpsrv"), "2.0"), (cat("ftpsrv", "PS4"), "2.0"), (OURS5, "3.0"), (OURS4, "3.0")):
        stem, plat = P.item_stem(it), it["platform"]
        h = House([it], {it["id"]: build("2.0", stem, plat)})
        b = h.con[plat.lower()]
        b.have(stem, build("3.0", stem, plat), build("3.0", stem, plat))
        b.shop = "3.0"
        h.press("send", it["id"], plat, downgrade=1, **{"from": None, "async": None})
        ok(sorted(set(b.copies(stem).values())) == [want],
           "never older: an older page's `downgrade` is its user's yes - for a payload, never for our own shop (%s %s)" % (plat, it["id"]),
           repr((b.copies(stem), b.put)))


def t_never_older_apps():
    """...AND AN APP: a package and a folder app, by every door they have. And each of them does bring a newer one."""
    import test_owed as O
    for shape in ("folder", "pkg"):
        for label, door in (
                ("Send again", lambda w: w.act("install", force=1, confirm=1)),
                ("Send again of an older page", lambda w: w.act("install", force=1, confirm=1, **{"async": None})),
                ("another PC's press", lambda w: w.act("install", force=1, confirm=1, via_peer=1, **{"async": None})),
                ("the copy kept on the console", lambda w: w.act("seed", confirm=1)),
                ("an Update", lambda w: w.press("update")),
                ("a Get that delivers", lambda w: w.press("get")),
                ("a delivery by itself", lambda w: w.run(lambda: D._doc(S._DetachedHandler(w.srv)._payloads_deliver(
                    {"id": w.pid, "platform": w.plat, "console": w.con, "mode": "update", "confirm": 1})))),
                ("what a press owes it", lambda w: w.run(lambda: D._doc(S._DetachedHandler(w.srv)._payloads_deliver(
                    {"id": w.pid, "platform": w.plat, "console": w.con, "mode": "update", "owed": 1}))))):
            if shape == "folder" and "kept" in label:
                continue                                 # (only a package can be kept there)
            for tag, there in (("2.0", "3.0"), ("1.5", "3.0"), ("2.0", "1.0")):
                w = O.World(shape, tag=tag, here="2.0", there=there)
                stub(P, "release_known", lambda it, tag=tag: {"tag": tag, "assets": []})
                w.pkg_ver = "2.0"
                kept = []
                stub(P, "seed_homebrew", lambda *a, **k: kept.append(a) or (True, "kept"))
                d = door(w)
                w.work()
                if there == "1.0":
                    ok(w.there[w.con] == "2.0" or kept, "never older: ...and %s does bring the newer one (%s)"
                       % (label, "a package" if shape == "pkg" else "an app folder"), repr((d, w.there, w.sent, kept))[:500])
                    continue
                ok(w.there[w.con] == "3.0" and not [s for s in w.sent if str(s[1]).startswith("lane:")] and not kept,
                   "never older: %s leaves the newer app as it is (%s, the project is at %s)"
                   % (label, "a package" if shape == "pkg" else "an app folder", tag), repr((d, w.there, w.sent, kept))[:500])


def t_run_again():
    """RUN IS RUN WHETHER OR NOT IT RUNS: every payload of the catalogue, off and at work, ends with one copy of it running
    again, or with one sentence that says why that is not now - and nothing is ever loaded beside itself, and nothing is
    sent for a Run when the console has the copy."""
    want = {"restart": [], "load": [], "wait": [], "no": []}
    for c in D.json.load(io.open(os.path.join(HERE, "fixtures", "run_again_cases.json"), encoding="utf-8"))["cases"]:
        if isinstance(c["item"], dict) or c["con"].get("ran_boot") or c["item"].endswith(("/pkg-mutant-shop", "/y2jb-autoloader")):
            continue
        plat, ident = c["item"].split("/")
        it = cat(ident, plat, requires=None)
        if it.get("game"):
            it["game"] = dict(it["game"], requires=None)
        stem = P.item_stem(it)
        new = build("1.0", stem, plat)
        for what in ("run", "send"):
            h = House([it], {ident: new})
            b = h.con[plat.lower()]
            b.fw = c.get("fw")                     # (4.0.3: a build made for newer firmware alone runs on a console of it)
            b.have(stem, new, new, new if c["con"].get("running") or c.get("loaded") else None)
            b.game, b.busy = "PPSA01234" if c.get("game") else "", 1 if c.get("transfer") else 0
            d = h.press(what, ident, plat)
            act, why = c["want"]["action"], c["want"]["why"]
            got = (bool(d.get("ok")), bool(b.starts), bool(b.beside))
            good = {"restart": got == (True, True, False) and d.get("outcome") == "running" and b.starts[0][2] == "restart",
                    "load": got == (True, True, False) and d.get("outcome") == "running" and b.starts[0][2] != "restart",
                    "wait": got == (True, False, False) and d.get("waits") == why,
                    # (what works is no failed press - the console's own start says the same of it; a second one of what is
                    #  loaded once in one boot, and Payload Manager asked to start itself, are refused there too)
                    "no": got == (why != "self-update" and stem not in P.ONCE_PER_BOOT, False, False)
                    and (d.get("already_running") is True and d.get("say") == d.get("why") if d.get("ok") else bool(d.get("error_code") or d.get("outcome") == "skipped"))}[act]
            sent = [p for p in b.put if p[0].startswith(PB)]
            ok(good and len(b.starts) < 2 and not sent and len(str(d.get("message") or "")) > 12 and (
                act == "no" or "already_running" not in d) and "ran" not in d, "run again: %s, %s" % (c["id"], what), repr((d, b.starts, b.put, b.beside))[:500])
            want[act].append(c["id"])
    ok(all(len(v) > 3 for v in want.values()), "run again: ...and each way it can end was met", repr(dict((k, len(v)) for k, v in want.items())))
    # A RUN OF WHAT CANNOT BE STARTED A SECOND TIME PUTS THIS PC'S NEWER COPY THERE, for the start that comes next - and says it.
    # (REWRITTEN 4.0.0: VI-Patch stood here for the mods that cannot be stopped. It has a process of its own name, vi-patch.elf,
    #  and is stopped and started: the table's vi-patch-runs.)
    for ident, plat, nxt in (("kstuff-ng", "PS5", ""), ("hyperhen", "PS5", ""), ("leonidaloader", "PS5", ""),
                             ("lpz-framegen", "PS5", "restart-console"), ("ftpsrv", "PS4", "restart-console")):
        it = cat(ident, plat, requires=None, conflicts=None)
        it["game"] = dict(it["game"], requires=None) if it.get("game") else None
        stem = P.item_stem(it)
        for here, put in (("2.0", True), ("1.0", False), ("0.9", False)):
            h = House([it], {ident: build(here, stem, plat)})
            b = h.con[plat.lower()]
            b.have(stem, build("1.0", stem, plat), build("1.0", stem, plat), build("1.0", stem, plat))
            d = h.press("run", ident, plat)
            ok(not b.starts and b.copies(stem) == dict.fromkeys(("pb", "slot"), "2.0" if put else "1.0") and (
                (d.get("ok"), d.get("outcome"), d.get("next")) == (True, "staged", nxt) and d["message"].startswith("Sent %s. " % it["title"])
                if put else not b.put and "outcome" not in d),
               "run again: Run of a running %s (%s) %s" % (it["title"], plat, "puts this PC's newer copy there" if put else
                                                           "sends nothing where this PC's is no newer one (%s)" % here), repr((d, b.put))[:400])
    # WHEN A NEW COPY STARTS OF A GAME ITEM THAT CANNOT BE STOPPED: one ends with its game, the other goes on until the console
    # starts again (the catalogue's game.resident) - and refuses the copy its game's next start would have brought.
    for ident, say, words in (("leonidaloader", "phb_run_game", "a new copy starts with the next start of its game."),
                              ("lpz-framegen", "phb_run_stays", "a new copy starts when the console restarts.")):
        it = cat(ident, conflicts=None)
        it["game"] = dict(it["game"], requires=None)
        stem, one = P.item_stem(it), build("1.0", P.item_stem(it))
        for what in ("run", "send"):
            h = House([it], {ident: one})
            h.con["ps5"].have(stem, one, one, one)
            d = h.press(what, ident)
            ok(d.get("ok") is True and d.get("say") == say and d["message"].endswith(words) and not h.con["ps5"].starts,
               "run again: %s of a running %s says when a new copy starts" % (what, it["title"]), repr(d)[:300])
        # ...and so says what is left to do once an Update has put one there - the second time it is asked for as well.
        h = House([it], {ident: build("2.0", stem)})
        h.con["ps5"].have(stem, one, one, one)
        got = [h.deliver(ident, mode="update", **{"from": "updates"}) for _ in (0, 1)]
        left = "restart-console" if say == "phb_run_stays" else ""
        ok([(g.get("outcome"), g.get("next"), (g.get("ready") or {}).get("say")) for g in got] == [
            ("staged", left, None if left else "phb_upd_ready_tile")] * 2 and (not left or all(
                "the new one starts after the console restarts" in g["message"] for g in got)),
           "run again: ...and so does what an Update of %s leaves to do" % it["title"], repr([(g.get("next"), g.get("ready"), g["message"]) for g in got]))
        d = h.run(lambda: D._doc(S._DetachedHandler(h.srv)._payloads_restart(
            {"id": ident, "platform": "PS5", "console": "ps5", "confirm": 1, "from": "tile"})))
        ok(d.get("ok") is False and d.get("say") == say and "panel" not in d["message"] and not h.con["ps5"].starts,
           "run again: ...and a Restart of it, which an older page still has", repr(d)[:300])
    # A COPY THAT WAS PUT THERE BEFORE IS WORDED AS ONE THAT WAS PUT THERE NOW, not as a restart would end: one Run takes PS Patch
    # System over, and its row said that the console has to be restarted.
    for ident, say, nxt in (("ps-patch-system", "phb_upd_game_before", ""), ("vi-patch", "phb_upd_game_before", ""),
                            ("ps5-mvfg", "phb_upd_game_before", ""), ("omnipad-ps5", "phb_upd_switch_next_start", "restart-console"),
                            ("kraken-mount", None, "restart")):
        it = cat(ident, conflicts=None)
        stem = P.item_stem(it)
        h = House([it], {ident: build("2.0", stem)})
        h.con["ps5"].have(stem, build("1.0", stem), build("1.0", stem), build("1.0", stem))
        got = [h.deliver(ident, mode="get") for _ in (0, 1)]
        ok([((g.get("ready") or {}).get("say"), g.get("next")) for g in got] == [(say, nxt)] * 2 and got[1]["message"] == got[0]["message"],
           "run again: a copy of %s that lies there already says the same as when it came" % it["title"],
           repr([(g.get("next"), g.get("ready"), g["message"]) for g in got]))
    # ...NEVER BESIDE ANOTHER PROJECT'S THAT RUNS UNDER ITS NAME.
    ng = cat("kstuff-ng")
    lite = dict(ng, id="kstuff-other", curated_key="", repo="somebody/kstuff", title="Another kstuff", asset="")
    h = House([ng, lite], {"kstuff-ng": build("2.0", "kstuff")})
    b = h.con["ps5"]
    b.have("kstuff", None, build("1.0", "kstuff"), build("1.11", "other"))
    h.known = {P.hashlib.sha256(build("1.0", "kstuff")).hexdigest(): {"version": "1.0", "from": ng["repo"]},
               P.hashlib.sha256(build("1.11", "other")).hexdigest(): {"version": "1.11", "from": lite["repo"]}}
    h.curated = {"payloads": dict((i["id"], {"asset": "kstuff", "platform": "PS5", "kind": "payload", "repo": i["repo"], "title": i["title"]})
                                  for i in (ng, lite))}
    d = h.press("run", "kstuff-ng")
    ok(d.get("ok") is False and d.get("error_code") == "other-running" and not b.put and not b.starts,
       "run again: ...and nothing while another project's copy runs under its name", repr((d, b.put))[:400])
    # ONE THAT TAKES ITS OWN COPY'S PLACE, held by this app's folder alone: started once, by a load that says so.
    kr = cat("kraken-mount", conflicts=None)
    h = House([kr])
    b = h.con["ps5"]
    b.have("kraken-mount", build("1.0", "kraken-mount"), None, build("1.0", "kraken-mount"))
    d = h.press("run", "kraken-mount")
    ok(d.get("ok") is True and b.starts == [("kraken-mount", "1.0", "load")] and [a[1].get("again") for a in b.asked if a[0].endswith("/load")] == ["1"],
       "run again: Kraken Mount with a copy in this app's folder alone takes its own place by one load, marked `again`", repr((d, b.starts, b.asked))[:500])
    # A RESTART NEEDS A COPY TO START: with this app's folder's alone it is put in place first, with none nothing is stopped.
    for label, api in (("a console of 3.99.5 and later", 2), ("an older one", 1)):
        for pb in ("1.0", ""):
            it = cat("ftpsrv")
            h = House([it], {} if pb else {"ftpsrv": build("1.0", "ftpsrv")}, api=api, caps=api == 2, knows=api == 2)
            b = h.con["ps5"]
            b.have("ftpsrv", build(pb, "ftpsrv"), None, build("1.0" if pb else "3.0", "ftpsrv"))
            # (an older one cannot say what runs, so this PC's goes)
            for what in ("run",) if pb else ("run", "send") if api == 2 else ():
                d = h.press(what, "ftpsrv")
                ok(b.running("ftpsrv") == ("1.0" if pb else "3.0") and d.get("ok") is True and
                   ([s[2] for s in b.starts] == ["restart"] and d.get("outcome") == "running" if pb else
                    not b.starts and not b.put and d.get("outcome") == "current" and d.get("say") == "phb_newer_there"),
                   "run again: %s of the FTP server on %s %s" % (what, label, "with a copy in this app's folder alone restarts it" if pb else
                                                                 "that runs a newer one it has no copy of leaves it running"),
                   repr((d, b.starts, b.put, b.copies("ftpsrv")))[:500])
            # ...and so does the restart of the Updates list, which brings nothing with it.
            h = House([it], api=api, caps=api == 2, knows=api == 2)
            b = h.con["ps5"]
            b.have("ftpsrv", build(pb, "ftpsrv"), None, build("1.0" if pb else "3.0", "ftpsrv"))
            d = h.run(lambda h=h: D._doc(S._DetachedHandler(h.srv)._payloads_restart({"id": "ftpsrv", "platform": "PS5", "console": "ps5", "confirm": 1})))
            ok(b.running("ftpsrv") == ("1.0" if pb else "3.0") and bool(d.get("ok")) == bool(pb) and [s[2] for s in b.starts] == ["restart"] * bool(pb)
               and len(d.get("message") or "") > 12, "run again: a restart from the Updates list on %s %s" % (
                   label, "with a copy in this app's folder alone restarts it" if pb else "stops nothing it has no copy of"), repr((d, b.starts))[:400])
    # ...ALSO OF A TOOL OF THE USER'S OWN, which is stopped and started from here on every console.
    own = dict(cat("ftpsrv"), id="my-tool", file="my-tool.elf", title="My Tool", asset="", repo=None, curated=False, curated_key="", on_update="", port=0)
    for pb in ("1.0", ""):
        h = House([own])
        b = h.con["ps5"]
        b.have("my-tool", build(pb, "my-tool"), None, build("1.0", "my-tool"))
        d = h.run(lambda h=h: D._doc(S._DetachedHandler(h.srv)._payloads_restart({"id": "my-tool", "platform": "PS5", "console": "ps5", "confirm": 1})))
        ok(b.running("my-tool") == "1.0" and bool(d.get("ok")) == bool(pb) and [s[2] for s in b.starts] == ["restart"] * bool(pb),
           "run again: a restart of one's own tool %s" % ("with a copy in this app's folder alone restarts it" if pb else "stops nothing it has no copy of"),
           repr((d, b.starts))[:400])
    h = House([own])
    got = h.run(lambda: [S._DetachedHandler(h.srv)._pl_own_up(h.con["ps5"], own, {"api": 2}, {}, None, restart=r) for r in (True, False)])
    ok(got == [(False, None), (True, None)], "run again: ...and a restart from here of what has no copy on the console is none", repr(got))
    # THE CONSOLE'S OWN COPY WENT BETWEEN THE LOOK AND THE START: it says that it has none, and what runs is left running.
    h = House([cat("ftpsrv")])
    b = h.con["ps5"]
    b.have("ftpsrv", None, build("1.0", "ftpsrv"), build("1.0", "ftpsrv"))
    was = b.answer()
    b.files.clear()
    b.answer = lambda: was
    d = h.press("run", "ftpsrv")
    ok(b.running("ftpsrv") == "1.0" and not b.starts and d.get("ok") is True and d.get("say") == "phb_run_now",
       "run again: a console that has no copy left to start says that it runs on", repr((d, b.starts))[:400])


def t_waits_and_is_done():
    """WHAT A GAME OR A TRANSFER HOLDS BACK IS DONE BY ITSELF - by the console where its own waiting row would do it, else by
    this PC - and stands in the Queue until then. The press says so once."""
    smp, kr, ub, dns = cat("shadowmountplus"), cat("kraken-mount", conflicts=None), cat("gtavi-unlockfps"), cat("nanodns")
    for it, caps, here in ((smp, False, True), (dns, True, False), (kr, True, True), (ub, True, True)):
        stem = P.item_stem(it)
        new = build("2.0", stem)
        for what in ("run", "send"):
            h = House([it], {it["id"]: new}, caps=caps)
            b = h.con["ps5"]
            b.have(stem, build("1.0", stem), build("1.0", stem), build("1.0", stem))
            b.game = "PPSA01234"
            d = h.press(what, it["id"])
            rows = [(r["state"], r["waits"], r["phb"]["item"], r["phb"]["targets"], r["phb"]["act"]) for r in S.pl_owed_rows(h.srv, [])]
            ok(d.get("ok") is True and d.get("waits") == "game-running" and not b.starts and b.copies(stem)["slot"] == "2.0"
               and rows == [("held", "game-running", it["id"], ["ps5"], "restart")]
               and bool([a for a in D.pend(h.srv) if a["kind"] == ("restart" if here else "watch")]),
               "waits: %s of %s under a game puts the newer copy there and waits %s" % (what, it["id"], "here" if here else "on the console"),
               repr((d, b.starts, b.copies(stem), D.pend(h.srv), rows))[:600])
            if here and what == "send":
                g = House([it], {it["id"]: new}, caps=caps)
                g.con["ps5"].have(stem, new, new, new)
                g.con["ps5"].game = "PPSA01234"
                g.press("run", it["id"])
                for r in S.pl_owed_rows(g.srv, []):
                    S.pl_owed_verb(g.srv, r["id"], "cancel")
                g.con["ps5"].game = ""
                g.later()
                ok(not g.con["ps5"].starts and not S.pl_owed_rows(g.srv, []), "waits: ...and its Cancel in the Queue ends it (%s)" % it["id"],
                   repr(g.con["ps5"].starts))
            if here:
                h.later()
                ok(not b.starts and D.pend(h.srv), "waits: ...as long as the game runs (%s, %s)" % (what, it["id"]), repr(b.starts))
                b.game = ""
                h.later()
                ok([s[1] for s in b.starts] == ["2.0"] and not b.beside and not D.pend(h.srv) and b.running(stem) == "2.0",
                   "waits: ...and is started once when it has closed (%s, %s)" % (what, it["id"]), repr((b.starts, b.beside, D.pend(h.srv)))[:400])


KR, KR_STEM = cat("kraken-mount", conflicts=None), "kraken-mount"


def held(runs="1.0", what="run", **more):
    """Kraken Mount at work under a game, and a press that this PC has left to wait."""
    h = House([KR], {"kraken-mount": build("2.0", KR_STEM)})
    b = h.con["ps5"]
    b.have(KR_STEM, *[build(runs, KR_STEM)] * 3)
    b.game = "PPSA01234"
    d = h.press(what, "kraken-mount", **more)
    ok(d.get("waits") == "game-running" and len(D.pend(h.srv)) == 1 and not b.starts, "waits: (control) %s is left to wait" % what, repr(d)[:300])
    return h, b


def t_waits_once():
    """WHAT WAITED AND WAS DONE BY SOMETHING ELSE IS OVER: it was done a second time, hours later, with nobody pressing."""
    for runs in ("1.0", "2.0"):
        for what in ("run", "send"):
            h, b = held(runs, what)
            b.game = ""
            b.up += 600
            d = h.press("run", "kraken-mount")
            rows = (D.pend(h.srv), S.pl_owed_rows(h.srv, []))
            b.up += 600
            b.game = "PPSA09999"                         # (another game, in which the old wait went on standing there)
            h.later()
            b.game = ""
            h.later()
            ok(d.get("outcome") == "running" and rows == ([], []) and [s[1] for s in b.starts] == ["2.0"],
               "once: pressed again after the game, nothing waits any more and nothing is started twice (%s, %s ran)" % (what, runs),
               repr((d, rows, b.starts))[:500])
    # ...ONE THAT THE CONSOLE KEEPS ITSELF is ended there by that start, and its row here goes with it.
    dns, one = cat("nanodns"), build("1.0", "nanodns")
    h = House([dns], {"nanodns": one})
    b = h.con["ps5"]
    b.have("nanodns", one, one, one)
    b.game = "PPSA01234"
    d = h.press("run", "nanodns")
    was, b.game = [r["waits"] for r in S.pl_owed_rows(h.srv, [])], ""
    h.press("run", "nanodns")
    ok(d.get("waits") == "game-running" and was == ["game-running"] and not S.pl_owed_rows(h.srv, []) and len(b.starts) == 1,
       "once: ...and the row of a wait that the console keeps goes with it", repr((d, was, S.pl_owed_rows(h.srv, []), b.starts))[:400])
    # THE LIST OF UPDATES' OWN RESTART counts as much.
    h, b = held()
    b.game = ""
    h.run(lambda: S._DetachedHandler(h.srv)._payloads_restart({"id": "kraken-mount", "platform": "PS5", "console": "ps5", "confirm": 1}))
    n = list(b.starts)
    h.later()
    ok(len(n) == 1 and b.starts == n and not D.pend(h.srv), "once: ...nor after the Updates list's restart of it", repr((n, b.starts)))
    # A PRESS THAT DID NOT WORK OUT ends nothing that waits.
    h, b = held()
    b.game = ""
    b.refuses[KR_STEM] = {"ok": False, "error": "busy", "detail": "No."}
    d = h.press("run", "kraken-mount")
    ok(d.get("ok") is False and len(D.pend(h.srv)) == 1, "once: ...one that was refused leaves the wait as it is", repr((d, D.pend(h.srv)))[:400])
    b.refuses.clear()
    h.later()
    ok([s[1] for s in b.starts] == ["2.0"], "once: ...and it is done in its time", repr(b.starts))
    # ANOTHER PC WAS FASTER, or the console itself: its own record says when it was started, also under the next game.
    h, b = held()
    b.up += 600
    b.go(KR_STEM, build("2.0", KR_STEM), "another PC")
    b.game = "PPSA09999"
    h.later()
    gone = not D.pend(h.srv)
    b.game = ""
    h.later()
    ok(gone and [s[2] for s in b.starts] == ["another PC"], "once: ...one that was started by another PC is not started again", repr((gone, b.starts)))
    # THE CONSOLE WAS SWITCHED OFF AND ON. (What Payload Manager's autoload starts is on no record.)
    for label, boot, up, runs, want in (
            ("it runs the newest copy since its start", 90000, 90, "2.0", []),
            ("it started the older copy, and the newer one still waits", 90000, 90, "1.0", ["2.0"]),
            ("it does not run", 90000, 90, "", []),
            ("it was only in rest mode", 30000, 6700, "2.0", ["2.0"]),
            ("it was only in rest mode, with the older copy at work", 30000, 6700, "1.0", ["2.0"])):
        h, b = held(runs or "2.0")
        b.game, b.boot, b.up = "", b.boot + boot, up
        b.procs.clear()
        if runs:
            b.procs[KR_STEM] = build(runs, KR_STEM)
        if want and boot > 50000:                        # (its own start is on its record: "boot")
            b.ran[KR_STEM], b.at[KR_STEM] = build(runs, KR_STEM), (b.boot, 60)
        h.later()
        ok([s[1] for s in b.starts] == want and not D.pend(h.srv), "once: after the console's %s: %s" % (
            "restart" if boot > 50000 else "rest", label), repr((b.starts, D.pend(h.srv)))[:400])
    # AN ACTION OF AN OLDER FILE has no such marks, and is done as it was.
    h, b = held("2.0")
    for a in S.pl_pending(h.srv).values():
        a.pop("boot"), a.pop("up")
    b.game, b.boot, b.up = "", b.boot + 90000, 90
    h.later()
    ok([s[1] for s in b.starts] == ["2.0"], "once: an action that was written down without the console's marks is done as before", repr(b.starts))


def t_seen_at_once():
    """AFTER A START EVERY WINDOW ASKS AGAIN: what was read before it was answered from for four more seconds, and a game's own
    panel, which reads once after a press, said "Not running" until it was opened anew."""
    for ident, here in (("ftpsrv", "2.0"), ("ftpsrv", ""), ("vi-patch", "2.0"), ("nanodns", "")):
        it = cat(ident)
        stem = P.item_stem(it)
        two = build("2.0", stem)
        h = House([it], {ident: two} if here else {})
        b = h.con["ps5"]
        b.have(stem, two, two)

        def rows():
            r = D._doc(S._DetachedHandler(h.srv)._payloads_list({"console": ["ps5"]}))
            return [bool((i.get("con") or {}).get("running")) for i in r["items"] if i["id"] == ident]

        def go():
            was, gen = rows(), int(getattr(h.srv, "pl_gen", 0) or 0)
            d = D._doc(S._DetachedHandler(h.srv)._payloads_act("run", {
                "id": ident, "platform": "PS5", "console": "ps5", "confirm": 1, "async": 1, "from": "tile"}))
            return was, d.get("outcome"), rows(), int(getattr(h.srv, "pl_gen", 0) or 0) > gen
        got = h.run(go)
        ok(got == ([False], "running", [True], True) and not b.put,
           "seen: the very next look after a Run says that %s runs (%s)" % (it["title"], "the same bytes here" if here else "no file here"), repr(got))


def t_game_in_between():
    """A GAME THAT IS STARTED BETWEEN THE LOOK AND THE START: the console says so, and the press waits for it as it does for one
    that ran already - it was "The console did not start it."."""
    kr = cat("kraken-mount", conflicts=None)
    h = House([kr], {"kraken-mount": build("1.0", "kraken-mount")})
    b = h.con["ps5"]
    b.have("kraken-mount", *[build("1.0", "kraken-mount")] * 3)
    b.game_comes = "PPSA01234"
    d = h.press("run", "kraken-mount")
    ok(d.get("ok") is True and d.get("waits") == "game-running" and not b.starts and len(D.pend(h.srv)) == 1,
       "waits: a game started between the look and the start is waited for", repr((d, b.starts, D.pend(h.srv)))[:500])
    b.game = b.game_comes = ""
    h.later()
    ok([s[1] for s in b.starts] == ["1.0"] and not D.pend(h.srv), "waits: ...and it is started once when that has closed", repr(b.starts))


def t_newest_goes():
    """WHICH COPY STARTS. Run: the newest of what lies on the console and what this PC has. Send again: this PC's, and the
    console's own where that is the newer one - said so."""
    it = cat("ftpsrv")
    stem = "ftpsrv"
    b1, b2, b3 = (build(v, stem) for v in ("1.0", "2.0", "3.0"))
    for label, here, pb, slot, runs, what, starts, said in (
            ("this PC's newer one", b2, b1, b1, b1, "run", "2.0", ""),
            ("the console's own", b1, b2, b2, b2, "run", "2.0", ""),
            ("the newest that lies there", b2, b3, b1, b1, "run", "3.0", ""),
            ("the newest that lies there, at rest", b2, b3, b1, None, "run", "3.0", ""),
            ("this PC's again", b2, b2, b2, b2, "send", "2.0", ""),
            ("the console's newer one", b2, b3, b3, b3, "send", "3.0", "phb_newer_started"),
            ("the console's newer one, at rest", b2, None, b3, None, "send", "3.0", "phb_newer_started"),
            ("what only Payload Manager holds", None, None, b1, None, "run", "1.0", ""),
            ("what only Payload Manager holds, and runs", None, None, b1, b1, "run", "1.0", "")):
        h = House([it], {"ftpsrv": here} if here else {})
        b = h.con["ps5"]
        b.have(stem, pb, slot, runs)
        d = h.press(what, "ftpsrv")
        ok(d.get("ok") is True and d.get("outcome") == "running" and [s[1] for s in b.starts] == [starts] and not b.beside
           and b.running(stem) == starts and (d.get("say") or "") == said
           and (not said or d["message"] == "The PS5 already has the newer 3.0, so that one was started."),
           "which copy: %s starts %s" % ("Run" if what == "run" else "Send again", label), repr((d, b.starts, b.put, b.copies(stem)))[:500])
    # WHAT PAYLOAD MANAGER INSTALLED FROM ITS OWN REPOSITORY is a copy like the others, and starts from where it lies.
    for label, here, pb, slot, repo, runs, what, starts, how, said in (
            ("the only copy there", None, None, None, b1, None, "run", "1.0", "manager", ""),
            ("the only copy there, again", None, None, None, b1, b1, "run", "1.0", "restart", ""),
            ("the newest there", b2, b1, b1, b3, None, "run", "3.0", "manager", ""),
            ("the newest there", b2, b1, b1, b3, b1, "run", "3.0", "restart", ""),
            ("the newest there", b2, b1, b1, b3, b3, "send", "3.0", "restart", "phb_newer_started"),
            ("the newest there", b2, None, None, b3, None, "send", "3.0", "manager", "phb_newer_started"),
            ("a slot's newer one beside it", b1, b1, b3, b2, None, "run", "3.0", "load", ""),
            ("this PC's newer one beside it", b3, None, None, b2, None, "run", "3.0", "manager", "")):
        h = House([it], {"ftpsrv": here} if here else {})
        b = h.con["ps5"]
        b.have(stem, pb, slot, runs, repo)
        d = h.press(what, "ftpsrv")
        ok(d.get("ok") is True and d.get("outcome") == "running" and [(s[1], s[2]) for s in b.starts] == [(starts, how)] and not b.beside
           and (d.get("say") or "") == said and b.copies(stem, "repo")["repo"] == ver(repo) and bool(b.put) == (here == b3)
           and not [t_ for t_ in h.srv.queue.snapshot() if t_.get("lane") == "fetch"],
           "which copy: Payload Manager's own repository - %s of %s" % (what, label), repr((d, b.starts, b.put))[:500])
    # A NEWER ONE AT WORK THAT LIES THERE NO LONGER, OR A PROGRAM THAT HAS UPDATED ITSELF: no copy is started over it.
    for ident, runs, vf in (("ftpsrv", "3.0", ""), ("browserps5", None, "3.0")):
        i2 = cat(ident)
        s2 = P.item_stem(i2)
        for what in ("run", "send"):
            h = House([i2], {ident: build("2.0", s2)})
            b = h.con["ps5"]
            b.have(s2, build("2.0", s2), build("2.0", s2), build(runs, s2))
            if vf:
                b.vfile[s2] = vf
            d = h.press(what, ident)
            ok(d.get("ok") is True and d.get("outcome") == "current" and d.get("say") == "phb_newer_there" and not b.starts and not b.put
               and d["message"] == "The PS5 already has the newer 3.0, so nothing was sent.",
               "which copy: %s of %s starts nothing over the newer one at work" % (what, i2["title"]), repr((d, b.starts, b.put))[:500])
    # WHAT CANNOT BE STARTED AGAIN, AND A NEWER ONE THAT LIES THERE: nothing was started, so that is not said.
    ks = cat("kstuff-ng", requires=None)
    h = House([ks], {"kstuff-ng": build("2.0", "kstuff")})
    b = h.con["ps5"]
    b.have("kstuff", *[build("3.0", "kstuff")] * 3)
    d = h.press("send", "kstuff-ng")
    ok(d.get("ok") is True and d.get("outcome") == "current" and d.get("say") == "phb_newer_there" and not b.starts and not b.put,
       "which copy: Send again of a loaded kstuff that is the newer one says that, and starts nothing", repr((d, b.starts, b.put))[:400])
    # PAYLOAD MANAGER'S OWN: the copy that runs and the one that waits for its next start are asked about before a byte goes.
    pm = cat("pldmgr")
    for mine, runs, waits_, want in (("0.6.5", "0.6.6", "", "0.6.6"), ("0.6.5", "0.6.3", "0.6.6", "0.6.6"), ("0.6.7", "0.6.6", "", "")):
        h = House([pm], {"pldmgr": build(mine, "pldmgr")})
        b = h.con["ps5"]
        b.have("pldmgr", build("0.6.2", "pldmgr"), build("0.6.2", "pldmgr"))
        b.pm_self = {"running": runs, "pending": waits_}
        d = h.press("send", "pldmgr")
        ok((not b.put and d.get("ok") is True and d.get("outcome") == "current" and d.get("say") == "phb_newer_there" and want in d["message"])
           if want else b.put, "which copy: Send of Payload Manager %s where %s runs%s %s" % (
               mine, runs, " and %s waits" % waits_ if waits_ else "", "writes nothing" if want else "puts it there"), repr((d, b.put))[:400])
    # A PS4's shop starts from its own folder alone: what only GoldHEN's holds is put there too, those very bytes.
    it4 = cat("ftpsrv", "PS4")
    h = House([it4])
    b = h.con["ps4"]
    b.have(stem, None, build("1.0", stem, "PS4"))
    d = h.press("run", "ftpsrv", "PS4")
    ok(d.get("ok") is True and b.starts == [(stem, "1.0", "load")] and b.copies(stem) == {"pb": "1.0", "slot": "1.0"},
       "which copy: Run on a PS4 starts what only GoldHEN's folder holds, without a copy on this PC", repr((d, b.starts, b.put))[:400])
    # ONLY A MARKED POST starts what only Payload Manager holds.
    h = House([it])
    b = h.con["ps5"]
    b.have(stem, None, b1)
    h.press("run", "ftpsrv")
    ok([(a[1].get("again"), a[2]) for a in b.asked if a[0] == "/api/payloads/load"] == [(None, True)] and not b.put,
       "which copy: ...and the console is asked for it by a marked POST, with nothing sent", repr(b.asked)[:300])


def t_behind():
    """SEND AGAIN WHILE THIS PC IS BEHIND THE PROJECT: the release comes first, in the same press, once - and where it does not
    come, what is here goes."""
    import test_owed as O
    for net, want in ((True, "3.0"), (False, "2.0")):
        w = O.World("elf", tag="3.0", here="2.0", there="1.0")
        known = lambda it: {"tag": "3.0", "assets": [{"name": "x.elf"}]}                                       # noqa: E731
        stub(P, "release_known", known)
        w.net = net
        starts = []
        stub(S._DetachedHandler, "_pl_start_there", lambda self, b, it, *a, **k: starts.append(it.get("version")) or {
            "ok": True, "how": "started", "why": "", "message": "", "answer": None, "wait": ""})
        d = w.act("send", confirm=1)
        rows = [t for t in w.srv.queue.snapshot() if t.get("lane") == "fetch"]
        stub(P, "release_known", known)
        stub(S._DetachedHandler, "_pl_start_there", lambda self, b, it, *a, **k: starts.append(it.get("version")) or {
            "ok": True, "how": "started", "why": "", "message": "", "answer": None, "wait": ""})
        w.work()
        ok(d.get("ok") is True and len(rows) == 1 and w.there["ps5"] == want and len(starts) == 1
           and len(w.downloads) == (1 if net else 0),
           "behind: Send again %s" % ("brings the project's newer release first and goes on with it, once" if net else
                                      "goes on with this PC's copy when the project cannot be asked"),
           repr((d, rows, w.there, starts, w.downloads))[:600])
        stub(P, "release_known", known)
        w.here, w.there["ps5"], w.downloads[:] = "2.0", "1.0", []
        d = w.act("run", confirm=1)
        ok(not w.downloads and not [t for t in w.srv.queue.snapshot() if t.get("lane") == "fetch" and t.get("state") == "queued"],
           "behind: ...and a Run never downloads what the console has an older copy of", repr(d)[:300])


def t_requires():
    """WHAT AN ITEM NEEDS RUNNING IS STARTED FIRST, waited for, and both are said. When it does not come up the item is not
    run: an OnionHEN without a kstuff stops by itself."""
    oni, ks, leo, dbg = cat("onionhen"), cat("kstuff-ng"), cat("leonidaloader", conflicts=None), cat("ps5debug-ng")
    new = dict((i["id"], build("2.0", P.item_stem(i))) for i in (oni, ks, leo, dbg))
    for it, first in ((oni, ks), (leo, dbg)):
        s1, s2 = P.item_stem(first), P.item_stem(it)
        for what in ("run", "send"):
            h = House([it, first], new)
            b = h.con["ps5"]
            d = h.press(what, it["id"])
            ok(d.get("ok") is True and [s[0] for s in b.starts] == [s1, s2] and d.get("started_first") == [first["title"]]
               and d.get("say") == "phb_started_first" and d.get("args") == {"first": first["title"], "name": it["title"]}
               and d.get("message") == "Started %s, then %s." % (first["title"], it["title"]),
               "requires: %s of %s starts %s first and says both" % (what, it["title"], first["title"]), repr((d, b.starts))[:500])
        # it takes its time: the item is started when its process shows, not before
        h = House([it, first], new)
        b = h.con["ps5"]
        b.comes[s1] = 7
        seen = []
        b.go_was, b.go = b.go, lambda stem, data, how, b=b: (seen.append((stem, P.run_stem(first) in b.procs)), b.go_was(stem, data, how))[1]
        d = h.press("run", it["id"])
        ok(d.get("ok") is True and seen == [(s1, False), (s2, True)] and 4 < h.slept < 12,
           "requires: ...%s waits until %s shows" % (it["title"], first["title"]), repr((d, seen, h.slept))[:400])
        # it works already: nothing is started for it
        h = House([it, first], new)
        b = h.con["ps5"]
        b.have(s1, new[first["id"]], new[first["id"]], new[first["id"]])
        d = h.press("run", it["id"])
        ok(d.get("ok") is True and [s[0] for s in b.starts] == [s2] and "started_first" not in d,
           "requires: ...and nothing when it works already (%s)" % it["title"], repr((d, b.starts))[:400])
        # it ends by itself, or is refused: the item is not run, and that is said in one sentence
        for how in ("it ends", "the console refuses it"):
            h = House([it, first], new)
            b = h.con["ps5"]
            if how == "it ends":
                b.ends.add(s1)                           # (its start is on the console's record: that is no sign of it)
            else:
                b.have(s1, new[first["id"]], new[first["id"]])
                b.refuses[s1] = {"ok": False, "error": "conflict", "detail": "No."}
            d = h.press("run", it["id"])
            ok(d.get("ok") is False and d.get("error_code") == "first-not-up" and d.get("why") == "phb_first_not_up"
               and not [s for s in b.starts if s[0] == s2] and d.get("args") == {"first": first["title"], "name": it["title"]}
               and d["message"].startswith("%s did not come up, so %s was not started." % (first["title"], it["title"]))
               and d["message"].endswith(str(d.get("because"))) and bool(d["because"]) == (how != "it ends") and h.slept < 60, "requires: ...%s is not run when %s does not come up (%s)" % (it["title"], first["title"], how),
               repr((d, b.starts, h.slept))[:500])
    # ANY kstuff meets it: the one that runs, or was started in this boot, may be another project's.
    for shown in (True, False):
        h = House([oni, ks], {"onionhen": new["onionhen"]})
        b = h.con["ps5"]
        b.ran["kstuff"] = build("1.11", "other")
        if shown:
            b.procs["kstuff"] = b.ran["kstuff"]
        d = h.press("run", "onionhen")
        ok(d.get("ok") is True and [s[0] for s in b.starts] == ["onionhen"], "requires: any project's kstuff is one", repr((d, b.starts))[:400])
    # NOWHERE TO BE HAD BUT FROM ITS PROJECT: it is downloaded, and the press comes back with it.
    h = House([oni, ks], {"onionhen": new["onionhen"]})
    d = h.press("run", "onionhen")
    f = [t["fetch"] for t in h.srv.queue.snapshot() if t.get("lane") == "fetch"]
    then = ((f[0].get("then") or [{}])[0] if f else {})
    again = then.get("body") or {}
    ok(d.get("ok") is True and not h.con["ps5"].starts and [x.get("id") for x in f] == ["kstuff-ng"]
       and then.get("what") == "run" and again.get("id") == "onionhen" and again.get("_first") == 1 and again.get("console") == "ps5",
       "requires: one that is nowhere here is downloaded, and the press goes on with it", repr((d, f))[:600])
    h2 = House([oni, ks], {"onionhen": new["onionhen"]})
    d = h2.press("run", "onionhen", _first=1)
    ok(d.get("ok") is False and d.get("error_code") == "first-not-here" and d.get("why") == "phb_first_absent" and not h2.con["ps5"].starts
       and d["message"] == "Kstuff-NG could not be put on the PS5, so OnionHEN was not started."
       and not [t for t in h2.srv.queue.snapshot() if t.get("lane") == "fetch"],
       "requires: ...once: a download that brought nothing is not asked for again", repr(d)[:400])
    # NEITHER IS ANYWHERE: both are downloaded, what it needs before it, and the press that comes back starts both.
    for what in ("run", "send"):
        h = House([oni, ks])
        b = h.con["ps5"]
        d = h.press(what, "onionhen")
        f = [t["fetch"] for t in h.srv.queue.snapshot() if t.get("lane") == "fetch"]
        back = (f[-1].get("then") or [{}])[0] if f else {}
        ok(d.get("ok") is True and not b.starts and [x.get("id") for x in f] == ["kstuff-ng", "onionhen"] and back.get("what") == what,
           "requires: with neither on this PC both are downloaded, %s" % what, repr((d, f))[:600])
        # (it comes back as another PC's press does; with the first of them not here yet it waits for that download)
        h.here["onionhen"] = new["onionhen"]
        h.fix()
        d = h.press(None, "onionhen", **dict(back.get("body") or {}, _what=what, via_peer=1))
        f = [t["fetch"] for t in h.srv.queue.snapshot() if t.get("lane") == "fetch" and t["fetch"]["id"] == "kstuff-ng"]
        ok(d.get("ok") is True and not b.starts and len(f) == 1 and [(x.get("what"), x["body"].get("id"), x["body"].get("_first"))
                                                                     for x in f[0].get("then") or []] == [(what, "onionhen", 1)],
           "requires: ...and the press that came back first goes on after the other's download, %s" % what, repr((d, f))[:600])
        h.here["kstuff-ng"] = new["kstuff-ng"]
        h.fix()
        d = h.press(None, "onionhen", **dict(((f[0].get("then") or [{}])[0].get("body") if f else None) or {}, _what=what, via_peer=1))
        ok(d.get("ok") is True and [s[0] for s in b.starts] == ["kstuff", "onionhen"], "requires: ...and starts both, %s" % what,
           repr((d, b.starts))[:400])
    # ANOTHER PC'S PRESS IS ANSWERED, NOT QUEUED HERE: what it needs is nowhere here, and that PC goes on by itself.
    h = House([oni, ks], {"onionhen": new["onionhen"]})
    d = h.press("run", "onionhen", via_peer=1, console="cid5", console_id="cid5")
    ok(d.get("ok") is False and d.get("error_code") == "first-not-here" and not h.con["ps5"].starts and not h.srv.queue.snapshot(),
       "requires: another PC's press queues no download here", repr((d, h.srv.queue.snapshot()))[:400])
    h = House([oni, ks])
    h.peers = [{"url": "http://10.250.0.9:8710", "name": "OTHER-PC", "online": True, "payloads": [
        {"id": "onionhen", "platform": "PS5", "size": oni["size"], "sha256": "ab" * 32, "version": "2.0"}]}]
    sent = []
    stub(P, "ask_peer", lambda p, action, body, timeout=900, d=d: sent.append(dict(body)) or dict(d))
    d = h.press("run", "onionhen", _again=1)
    ok(d.get("ok") is True and len(sent) == 1 and "_again" not in sent[0]
       and [t["fetch"]["id"] for t in h.srv.queue.snapshot() if t.get("lane") == "fetch"] == ["kstuff-ng", "onionhen"],
       "requires: ...and the PC that asked goes on by itself", repr((d, sent))[:400])
    # A QUESTION ABOUT IT STARTS NOTHING.
    h = House([oni, ks], new)
    d = h.press("run", "onionhen", dry_run=1)
    ok(d.get("ok") is True and d.get("dry_run") is True and not h.con["ps5"].starts and not h.con["ps5"].put, "requires: a dry run starts neither", repr(d))


def t_conflict():
    """TWO THAT MUST NEVER RUN TOGETHER: neither press starts one beside the other, whoever's press it is."""
    kr, smp = cat("kraken-mount"), cat("shadowmountplus")
    new = dict((i["id"], build("2.0", P.item_stem(i))) for i in (kr, smp))
    for it, other in ((kr, smp), (smp, kr)):
        for what, more in (("run", {}), ("send", {}), ("run", {"via_peer": 1, "console": "cid5"})):
            h = House([kr, smp], new)
            b = h.con["ps5"]
            b.have(P.item_stem(it), new[it["id"]], new[it["id"]])
            b.have(P.item_stem(other), new[other["id"]], new[other["id"]], new[other["id"]])
            d = h.press(what, it["id"], **more)
            ok(d.get("ok") is False and d.get("error_code") == "conflict" and not b.starts and not b.put and other["title"] in d["message"],
               "conflict: %s of %s beside %s writes and starts nothing" % (what, it["title"], other["title"]), repr((d, b.starts))[:400])
    # TWO HOMEBREW ENABLERS: the first has no page to stop it from, and one that shows no process is there all the same. Nothing
    # is downloaded or asked of another PC for a press that ends here.
    hh, oni = cat("hyperhen"), cat("onionhen", requires=None)
    new = dict((i["id"], build("2.0", P.item_stem(i))) for i in (hh, oni))
    for it, other in ((hh, oni), (oni, hh)):
        for what in ("run", "send"):
            for here in (new, {}):
                h = House([hh, oni], here)
                b = h.con["ps5"]
                if other is hh:
                    b.ends.add("hyperhen")                   # (its start is all there is of it)
                b.have(P.item_stem(other), new[other["id"]], new[other["id"]], new[other["id"]])
                h.peers = [{"url": "http://10.250.0.9:8710", "name": "OTHER-PC", "online": True, "payloads": [
                    {"id": it["id"], "platform": "PS5", "size": it["size"], "sha256": "ab" * 32, "version": "2.0"}]}]
                asked = []
                stub(P, "ask_peer", lambda *a, **k: asked.append(a) or {"ok": True})
                d = h.press(what, it["id"])
                ok(d.get("ok") is False and d.get("error_code") == "conflict" and d.get("why") == "phb_conflict_once" and not b.starts
                   and not b.put and not asked and not h.srv.queue.snapshot()
                   and d["message"] == "%s is already loaded - restart the console to load %s instead." % (other["title"], it["title"]),
                   "conflict: %s of %s beside %s ends in one sentence%s" % (what, it["title"], other["title"], "" if here else ", with no file here"),
                   repr((d, b.starts, asked, h.srv.queue.snapshot()))[:500])
    # ONE THAT WAS STARTED A MOMENT AGO shows no process yet. One that has had its time and shows none ended by itself.
    for up, held in ((102, True), (6000, False)):
        h = House([hh, oni], new)
        b = h.con["ps5"]
        b.have("onionhen", new["onionhen"], new["onionhen"])
        b.ran["onion_daemon"], b.up = new["onionhen"], up
        d = h.press("run", "hyperhen")
        ok((d.get("error_code") == "conflict") == held and [s[0] for s in b.starts] == ([] if held else ["hyperhen"]),
           "conflict: an OnionHEN that was started %s" % ("a moment ago is there" if held else "and ended by itself is in nobody's way"),
           repr((d, b.starts))[:400])


def t_at_once():
    """TWO PRESSES AT THE SAME MOMENT - a double click, a phone beside the PC's window - ARE TWO PRESSES ONE AFTER THE OTHER: the second
    reads what the first has made of the console, and nothing is started beside itself or beside what it must not meet."""
    ks, oni, hh, ftp = cat("kstuff-ng"), cat("onionhen"), cat("hyperhen"), cat("ftpsrv")
    new = dict((i["id"], build("2.0", P.item_stem(i))) for i in (ks, oni, hh, ftp))
    for label, items, presses, want in (
            ("the same kstuff twice", [ks], [("run", "kstuff-ng")] * 3, {("kstuff",)}),
            ("the same kstuff, run and sent", [ks], [("run", "kstuff-ng"), ("send", "kstuff-ng")], {("kstuff",)}),
            # (one that can be started again at any time is all the same started once: it was started, and then restarted)
            ("the FTP server twice", [ftp], [("run", "ftpsrv")] * 3, {("ftpsrv",)}),
            ("the FTP server, sent twice", [ftp], [("send", "ftpsrv")] * 2, {("ftpsrv",)}),
            ("the two homebrew enablers", [hh, oni, ks], [("run", "hyperhen"), ("run", "onionhen")], {("hyperhen",), ("kstuff", "onionhen")}),
            ("a kstuff and what needs one", [oni, ks], [("run", "kstuff-ng"), ("run", "onionhen")], {("kstuff", "onionhen")})):
        h = House(items, new)
        b = h.con["ps5"]
        gate, out = threading.Barrier(len(presses)), []
        real = b.answer

        def answer(real=real, gate=gate, met=set()):            # each reads the console before any of them has started a thing
            me = threading.get_ident()
            if me not in met:
                met.add(me)
                a = real()
                gate.wait(10)
                return a
            return real()
        b.answer = answer

        def one(what, ident):
            out.append(D._doc(S._DetachedHandler(h.srv)._payloads_act(what, {
                "id": ident, "platform": "PS5", "console": "ps5", "confirm": 1, "async": 1, "from": "tile"})))

        def both(presses=presses):
            ts = [threading.Thread(target=one, args=p, daemon=True) for p in presses]
            for x in ts:
                x.start()
            for x in ts:
                x.join(60)
        h.run(both)
        started = tuple(s[0] for s in b.starts)
        ok(len(out) == len(presses) and started in want and not b.beside and ("FTP" not in label or all(
            d.get("outcome") == "running" for d in out)), "at once: %s" % label, repr((b.starts, b.beside, out))[:700])
    # ...BUT NO ANSWER OF A PRESS THAT HAD ENDED BEFORE THIS ONE WAS MADE. It ran, has ended since, and what has the turn now is an
    # Update: the answer was that of hours ago, "Sent", and nothing was started.
    for what in ("run", "send"):
        h = House([ftp], {"ftpsrv": build("1.0", "ftpsrv")})
        b = h.con["ps5"]
        first = h.press(what, "ftpsrv")
        b.procs.clear()
        h.here["ftpsrv"] = new["ftpsrv"]
        h.fix()
        n, inside, read, out = len(b.starts), threading.Event(), threading.Event(), {}
        real, says = S.Handler._pl_deliver_payload, b.answer

        def slow(self, *a, real=real, inside=inside, read=read, **k):
            inside.set()
            read.wait(10)
            return real(self, *a, **k)

        def answer(says=says, read=read):
            a = says()
            if threading.current_thread().name == "tap":     # (it has read the facts, and waits for its turn)
                read.set()
            return a

        def both(what=what, h=h, b=b, out=out, inside=inside):
            stub(S.Handler, "_pl_deliver_payload", slow)
            b.answer = answer
            body = {"id": "ftpsrv", "platform": "PS5", "console": "ps5", "confirm": 1}
            up = threading.Thread(target=lambda: out.update(up=D._doc(S._DetachedHandler(h.srv)._payloads_deliver(dict(body)))), daemon=True)
            up.start()
            inside.wait(10)
            tap = threading.Thread(target=lambda: out.update(tap=D._doc(S._DetachedHandler(h.srv)._payloads_act(
                what, dict(body, **{"async": 1, "from": "tile"})))), daemon=True, name="tap")
            tap.start()
            up.join(60)
            tap.join(60)
        h.run(both)
        ok(first.get("outcome") == "running" and out["up"].get("ok") is True and out["tap"].get("outcome") == "running"
           and [s[:2] for s in b.starts[n:]] == [("ftpsrv", "2.0")] and b.running("ftpsrv") == "2.0",
           "at once: %s beside an Update of one that ran once starts it - it is not told what the press of then was told" % what,
           repr((first, out, b.starts))[:700])
    # OVER A CONNECTION it is the same press: one answer, one start.
    for what in ("run", "send"):
        h = House([ftp], new)
        got = h.run(lambda: D.over_http(h.srv, "/api/payloads/" + what, {"id": "ftpsrv", "platform": "PS5", "console": "ps5", "confirm": 1, "async": 1}))
        ok(got[:2] == (1, 200) and got[2].get("outcome") == "running" and len(h.con["ps5"].starts) == 1, "at once: %s over http is answered once, and starts it once" % what,
           repr((got, h.con["ps5"].starts))[:400])
    # ANOTHER PC HAS ITS OWN TURNS, so the console itself starts what is loaded once in one boot: it refuses a second one.
    h = House([ks], new)
    b = h.con["ps5"]
    h.press("run", "kstuff-ng")
    ok([s[2] for s in b.starts] == ["load"], "at once: the console starts a kstuff this PC has put there, not Payload Manager", repr(b.starts))
    # WHAT HAS NOTHING TO DO WITH IT DOES NOT WAIT.
    h = House([ks, oni, hh, ftp, cat("kraken-mount"), cat("shadowmountplus"), cat("leonidaloader"), cat("ps5debug-ng")], new)

    def turns():
        a = S._DetachedHandler(h.srv)
        return dict((i["id"], a._pl_turn(i, "ps5")) for i in h.items)
    g = h.run(turns)
    ok(len({id(g[i]) for i in ("kstuff-ng", "onionhen", "hyperhen", "kraken-mount", "shadowmountplus", "leonidaloader", "ps5debug-ng")}) == 1
       and g["ftpsrv"] is not g["onionhen"], "at once: what belongs together shares one turn, the rest have their own", repr(g)[:400])


def t_our_shop():
    """RUN AND SEND AGAIN OF OUR OWN SHOP: the newest build there is takes over from the one that answers, and one that is
    busy gets it when it is idle. A copy that lies there newer than this PC's is the one that takes over."""
    for it in (OURS5, OURS4):
        stem, plat = P.item_stem(it), it["platform"]
        b1, b2, b3 = (build(v, stem, plat) for v in ("4.0.0", "4.0.1", "4.0.2"))
        for label, here, lies, runs, what, want in (
                ("this PC's newer build", b2, b1, b1, "run", "4.0.1"), ("this PC's newer build", b2, b1, b1, "send", "4.0.1"),
                ("the same build once more", b2, b2, b2, "run", "4.0.1"), ("the newer one that lies there", b2, b3, b1, "run", "4.0.2"),
                ("the newer one that lies there", b2, b3, b1, "send", "4.0.2")):
            h = House([it], {it["id"]: here})
            b = h.con[plat.lower()]
            b.have(stem, None, lies, runs)
            if plat == "PS4":
                b.have(stem, lies, None)
            d = h.press(what, it["id"], plat)
            ok(d.get("ok") is True and b.shop == want and [s[1] for s in b.starts] == [want]
               and (d.get("say") or "") == ("phb_newer_started" if what == "send" and want == "4.0.2" else ""),
               "our shop: %s on the %s starts %s" % (what, plat, label), repr((d, b.starts, b.put))[:500])
        h = House([it], {it["id"]: b2})
        b = h.con[plat.lower()]
        b.have(stem, b1 if plat == "PS4" else None, b1, b1)
        b.busy = 1
        d = h.press("run", it["id"], plat)
        ok(d.get("ok") is True and d.get("waits") == "busy" and not b.starts and b.copies(stem)["slot"] == "4.0.1"
           and [(a["kind"], a.get("again")) for a in D.pend(h.srv)] == [("handover", 1)],
           "our shop: a busy %s is left at its work, with the new build ready" % plat, repr((d, b.starts, b.put, D.pend(h.srv)))[:500])
        h.later()
        ok(not b.starts and D.pend(h.srv), "our shop: ...as long as it is busy (%s)" % plat, repr(b.starts))
        b.busy = 0
        h.later()
        ok([s[1] for s in b.starts] == ["4.0.1"] and b.shop == "4.0.1" and not D.pend(h.srv),
           "our shop: ...and the new build takes over when it is idle (%s)" % plat, repr((b.starts, D.pend(h.srv)))[:400])
        # ...ONCE: not a second time when it was pressed again meanwhile, when another PC started it, or when the console was
        # switched off and on. A rest is no start.
        for label, what, then, want in (
                ("it was pressed again when the console was idle", "send", lambda h, b: h.press("send", it["id"], plat), ["4.0.1"]),
                ("another PC started it", "run", lambda h, b: b.go(stem, b2, "another PC"), ["4.0.1"]),
                ("the console was switched off and on", "run", lambda h, b: (b.__dict__.update(boot=b.boot + 90000, up=90, shop_at=40)), []),
                ("it was only at rest", "run", lambda h, b: (b.__dict__.update(boot=b.boot + 30000, up=b.up + 700)), ["4.0.1"])):
            h = House([it], {it["id"]: b2})
            b = h.con[plat.lower()]
            b.have(stem, b2 if plat == "PS4" else None, b2, b2)
            b.busy = 1
            h.press(what, it["id"], plat)
            waits = len(D.pend(h.srv))
            b.busy = 0
            b.up += 60
            then(h, b)
            h.later()
            h.later()
            ok(waits == 1 and [s[1] for s in b.starts] == want and not D.pend(h.srv),
               "our shop: %s - %s (%s)" % (label, "started once" if want else "nothing is started", plat), repr((waits, b.starts, D.pend(h.srv)))[:400])
        # ...AND WHAT TAKES ITS TIME IS NO START: sending the file there, or the answers of a console that is at work. The wait was
        # taken for over, and the build that "takes over when the console is idle" never did.
        for label, what, name in (("the file took twenty seconds", "send", "fs_write"), ("each answer took eight", "run", "route")):
            h = House([it], {it["id"]: b2})
            b = h.con[plat.lower()]
            b.have(stem, b2 if plat == "PS4" else None, b2, b2)
            b.busy, real = 1, getattr(b, name)

            def late(path, *a, real=real, b=b, name=name, **k):
                if b.busy and (path.lower().endswith(".elf") if name == "fs_write" else path.startswith("/api/health")):
                    b.up += 20 if name == "fs_write" else 8
                return real(path, *a, **k)
            setattr(b, name, late)
            h.press(what, it["id"], plat)
            waits, gone, b.busy = len(D.pend(h.srv)), b.up, 0
            b.up += 300
            h.later()
            h.later()
            ok(waits == 1 and gone > 6007 and [s[1] for s in b.starts] == ["4.0.1"] and not D.pend(h.srv),
               "our shop: %s - it is started once when the console is idle (%s)" % (label, plat), repr((waits, gone, b.starts, D.pend(h.srv)))[:400])
        # ONE THAT ONLY STARTS THE BUILD THAT RUNS IS NOT THE UPDATE THAT IS OFFERED BESIDE IT; one that brings another build is.
        acts = []
        for what, lies in (("run", b2), ("send", b2), ("run", b1), ("send", b1)):
            h = House([it], {it["id"]: lies})
            b = h.con[plat.lower()]
            b.have(stem, b1 if plat == "PS4" else None, b1, b1)
            b.busy = 1
            h.press(what, it["id"], plat)
            acts += [r["phb"]["act"] for r in S.pl_owed_rows(h.srv, [])]
        ok(acts == ["", "", "restart", "restart"], "our shop: a Run that waits is a mere restart when it brings no other build (%s)" % plat, acts)
        # THE RESTART OF THE UPDATES LIST ENDS THE SHOP THERE AS WELL, and asks the same before: a window that does not know of the
        # wait has it still.
        for busy in (1, 0):
            h = House([it], {it["id"]: b2})
            b = h.con[plat.lower()]
            b.have(stem, b2 if plat == "PS4" else None, b2, b1)
            b.busy = busy
            d = h.run(lambda h=h: D._doc(S._DetachedHandler(h.srv)._payloads_restart(
                {"id": it["id"], "platform": plat, "console": plat.lower(), "confirm": 1})))
            at_once, waits, b.busy = [s[1] for s in b.starts], [(r["state"], r["say"]) for r in S.pl_owed_rows(h.srv, [])], 0
            h.later()
            h.later()
            ok(d.get("ok") is True and (at_once, waits, d.get("waits"), d.get("say")) == (
                ([], [("held", "phb_upd_ours_idle")], "busy", "phb_upd_ours_idle") if busy else (["4.0.1"], [], None, None))
               and [s[1] for s in b.starts] == ["4.0.1"] and b.shop == "4.0.1" and not D.pend(h.srv),
               "our shop: a Restart from the Updates list %s (%s)" % ("waits until the console is idle, and is done once" if busy else
                                                                      "of an idle console is done at once", plat), repr((d, at_once, waits, b.starts))[:500])
        # ...UNLESS A NEWER ONE WAS PUT THERE WHILE IT WAITED: that one does.
        h = House([it], {it["id"]: b2})
        b = h.con[plat.lower()]
        b.have(stem, b1 if plat == "PS4" else None, b1, b1)
        b.busy = 1
        h.press("run", it["id"], plat)
        b.have(stem, b3 if plat == "PS4" else None, b3)
        b.busy = 0
        h.later()
        ok([s[1] for s in b.starts] == ["4.0.2"] and b.shop == "4.0.2" and b.copies(stem)["slot"] == "4.0.2" and not D.pend(h.srv),
           "our shop: ...or the newer one that was put there while it waited (%s)" % plat, repr((b.starts, b.copies(stem)))[:400])


def t_other_pc():
    """A PRESS HANDED TO ANOTHER PC NAMES THE CONSOLE BY THAT CONSOLE'S OWN ID, a PC that has no such console says so, and what
    the other one holds is not asked for when the console has newer."""
    it = cat("ftpsrv")
    stem, mine = "ftpsrv", {"id": "ftpsrv", "platform": "PS5", "size": it["size"], "sha256": "ab" * 32}
    asked = []

    def peer(v, says):
        stub(P, "ask_peer", lambda p, action, body, timeout=900: asked.append((action, dict(body))) or says)
        return [{"url": "http://10.250.0.9:8710", "name": "OTHER-PC", "online": True, "payloads": [dict(mine, version=v)]}]
    h = House([it])
    h.peers = peer("2.0", {"ok": True, "message": "Sent."})
    d = h.press("send", "ftpsrv")
    ok(d.get("message") == "Sent." and [(a, b.get("console"), b.get("console_id")) for a, b in asked] == [("send", "cid5", "cid5")],
       "another PC: it is told which console by that console's own id", repr((d, asked))[:400])
    del asked[:]
    h = House([it])
    h.con["ps5"].have(stem, build("3.0", stem), build("3.0", stem))
    h.peers = peer("2.0", {"ok": True, "message": "Sent."})
    d = h.press("send", "ftpsrv")
    ok(not asked and h.con["ps5"].copies(stem)["slot"] == "3.0", "another PC: its older copy is not asked for", repr((d, asked))[:400])
    h = House([it], {"ftpsrv": build("2.0", stem)})
    d = h.press("send", "ftpsrv", via_peer=1, console="ps5", console_id="cid-of-another")
    ok(d.get("ok") is False and d.get("error_code") == "not-my-console" and not h.con["ps5"].put and not h.con["ps5"].starts,
       "another PC: a press for a console this PC does not have reaches none of its own", repr(d)[:300])
    # ...AND THIS PC GOES ON where the other one has no such console: the project is asked.
    h = House([it])
    h.peers = peer("2.0", {"ok": False, "error_code": "not-my-console", "message": "That console is not set up on this PC."})
    d = h.press("send", "ftpsrv")
    ok(d.get("ok") is True and [t["fetch"]["id"] for t in h.srv.queue.snapshot() if t.get("lane") == "fetch"] == ["ftpsrv"],
       "another PC: one that does not know the console ends no press here", repr(d)[:300])


def t_silent():
    """A CONSOLE THAT DOES NOT ANSWER cannot say what it has: no payload is written there, and the press says that."""
    it = cat("ftpsrv")
    for what, word in (("run", "started"), ("send", "sent")):
        h = House([it], {"ftpsrv": build("2.0", "ftpsrv")})
        h.con["ps5"].answers = False
        d = h.press(what, "ftpsrv")
        ok(d.get("ok") is False and d.get("error_code") == "console-not-answering" and not h.con["ps5"].put
           and d["message"].endswith("is not answering, so %s was not %s." % (it["title"], word)), "silent: %s writes nothing" % what, repr(d)[:300])


def main():
    tests = [t_never_older, t_never_older_apps, t_run_again, t_waits_and_is_done, t_waits_once, t_seen_at_once, t_game_in_between, t_newest_goes, t_behind,
             t_requires, t_conflict, t_at_once, t_our_shop, t_other_pc, t_silent]
    want = [a for a in sys.argv[1:] if a.startswith("t_")]
    for fn in tests:
        if want and fn.__name__ not in want:
            continue
        try:
            fn()
        except Exception as e:                                           # noqa: BLE001
            import traceback
            traceback.print_exc()
            ok(False, "%s ran" % fn.__name__, repr(e))
        finally:
            D.unstub()
    print("test_press: %s (%d checks)" % ("FAIL" if D.fails else "OK", D.n[0]))
    return 1 if D.fails else 0


if __name__ == "__main__":
    sys.exit(main())
