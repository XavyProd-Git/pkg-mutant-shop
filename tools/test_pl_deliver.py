# -*- coding: utf-8 -*-
"""The update pipeline on the PC lane, driven offline with stand-in consoles (CONTRACT G2.8).

    python tools/test_pl_deliver.py

WHAT IT HOLDS:
  * E1/C1 - a delivery that names the PS4 by its console's own id reaches _install with the PS4's
    FLEET id, while the PS5 is the console that is awake (the fallback would have picked it);
  * C2 step 3 - two windows pressing Update together make ONE download row (Queue.add_or_join),
    and the second press for another console joins it; `then` None / a 3.99.4 dict / a join are
    normalised as C2 says, and a row that has started its last delivery takes no more;
  * a Cancel between two targets skips the rest, by name; a Retry replays only the consoles whose
    delivery did not finish;
  * C2 step 0 - with deliver:1 neither Get nor Update calls _place_ours or _pl_partner_fetches;
  * B2 - the facts recorded when an install is queued are what _finished_installing writes as the
    console's TAKEN note, even after this PC's copy changed;
  * CONTRACT 0.4 item 1 - a package delivery sends `reinstall` only when the console's copy is
    PROVEN another build at the same APP_VER (the update_rows_cases.json expect_deliver rows), and
    _install's reinstall skips the "already installed" refusal and nothing else;
  * and, from the second pass, one named check for each behaviour a perturbation could otherwise
    change unseen: the download row's own steps (unpack, extras with sizes), a restart left out
    and why, the record step at the install's verdict, the jailbreak and downgrade questions,
    Run of a running payload, Send with its record on every console, the Restart press, E3, A9,
    E6, ?sig=, a console that never answered, the Updates row's pending, a silent console's old
    keys, ours' staged_how, E1 on a press, a helper's own tag, partial rows' Retry;
  * and, from the third pass (CONTRACT 0.6, the G4 trace): the drawer's pending row on both legs,
    a failed restart's own sentence on all three paths, the download step's own sentence, a
    second press joining the install under way (never force), the real space check of a folder
    copy and the console's own root, one Data files step, a renamed offer's copy, partners judged
    against the release, the needs sentence in the row, the verdict's refresh and the taken
    route, two copies of one title, and the mirror's refresh, outcome, dismiss and stale ✕;
  * and, from that run's own check: the cores still judged when the front end is refused (or
    left, saying why, when it was not taken), a restart the console declined saying wait on the
    delivery path too, the pending row with no digest, a folder copy charged its whole size, the
    carried browser's delivering Get, an early verdict read by every row that joined it, a missed
    read that keeps the mirror row, and what is never joined (the other console, a row that puts
    nothing on the console, two deliveries at once);
  * and, from the integration review: C6 judges only our PS4 build, by its name (the PS5's build
    in GoldHEN's folder never stops this PC leaving its PS4 ELF there), GoldHEN's primary rule on
    the PC side is the PS4's own, and E7's answer carries each asset's api_url.

No console is contacted: every bridge is a stand-in, every console answer comes from this file,
console_record / the release lanes are replaced, and the queue has no workers.
"""
import hashlib
import io
import json
import os
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
_CFG_DIR = tempfile.mkdtemp(prefix="pms-deliver-cfg-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
sys.path.insert(0, os.path.join(ROOT, "companion"))
import server as S                                                  # noqa: E402
P = S.payload_engine

fails = []
n = [0]


# NOTHING IN THIS SUITE REACHES THE NETWORK. A request no stand-in caught fails at once, by name,
# instead of waiting on an address that belongs to nobody (a perturbed lane that reaches past its
# stand-ins must not go looking for a console). A test that wants a stand-in HTTP layer stubs this.
def _no_network(url, *a, **k):
    raise OSError("test_pl_deliver: no network (%s)" % (getattr(url, "full_url", url),))


P.urllib.request.urlopen = _no_network


def ok(cond, what, why=""):
    n[0] += 1
    if not cond:
        fails.append(what)
        print("  FAIL: %s%s" % (what, (" - " + str(why)[:500]) if why else ""))


# ---- stand-ins ---------------------------------------------------------------------------------
class FakeBridge(object):
    def __init__(self, c, plat, apps=None):
        self.c, self.ip, self.name, self._plat = c, c["ip"], c["name"], plat
        self._apps = apps or []
        self.writes = []
        self.loaded = []
        self.invalidated = 0

    def is_ps4(self):
        return self._plat == "PS4"

    def platform_id(self):
        return self._plat.lower()

    def console_apps(self, force=False):
        return list(self._apps)

    def invalidate_apps(self):
        self.invalidated += 1

    def fs_write(self, path, data, timeout=0, size=None):
        self.writes.append((path, data if isinstance(data, bytes) else b"<stream>"))
        return True

    def fs_list(self, path, timeout=0):
        return []

    def console_icon(self, tid, fresh=False):
        return False

    def already_installed(self, kind, tid, version="", content_id="", pkg_bytes=0):
        return getattr(self, "_already", "")

    @property
    def pldmgr(self):
        return None


class NoWorkQueue(S.Queue):
    """The real Queue - its lock, add, add_or_join, retry, cancel - with no worker threads."""
    def _grow_workers(self, n):
        self._workers = n


CFG = {"queue": {"max_parallel": 1}, "companion": {"port": 8710}, "ftp": {"port": 2121},
       "consoles": [{"id": "ps5", "name": "PS5", "ip": "10.250.0.5", "platform": "ps5",
                     "console_id": "cid5"},
                    {"id": "ps4", "name": "PS4", "ip": "10.250.0.4", "platform": "ps4",
                     "console_id": "cid4"}],
       "device": {"id": "test", "name": "TEST-PC"}}


def make_server(apps4=None, apps5=None):
    fleet = S.Fleet(CFG)
    fleet.bridges = {"ps5": FakeBridge(fleet.consoles[0], "PS5", apps5),
                     "ps4": FakeBridge(fleet.consoles[1], "PS4", apps4)}
    q = NoWorkQueue(fleet, {}, CFG)
    lib = S.__dict__.get("Library")
    srv = type("Srv", (), {})()
    srv.cfg, srv.fleet, srv.queue = CFG, fleet, q
    srv.library = type("Lib", (), {"file_registry": {}, "file_sizes": {}, "games": [], "gen": 0})()
    # The install lane's mirror lookup: this PC serves every homebrew itself (SERVE_PREFIX keys).
    srv.engine = type("Eng", (), {"sources": [], "resolve": lambda self, fn: (None, None, None)})()
    srv.pl_gen = 0
    srv._pl_child_facts = S.collections.OrderedDict()
    q.server = srv
    fleet.server = srv
    del lib
    return srv


def api2_answer(plat, cid, state, **top):
    doc = {"ok": True, "on_console": True, "platform": plat, "console": cid,
           "shop_version": "3.99.5", "api": 2, "sig": "s-%s" % cid, "usig": "u-%s" % cid,
           "boot": 1792888611, "up": 6000, "fp_pending": 0, "game": "", "busy": 0, "job": None,
           "restarts": [], "state": dict({"live": [], "live_asked": [], "have": [], "kept": [],
                                          "taken": [], "apps": []}, **state)}
    doc.update(top)
    return doc


ANSWERS = {}


def fake_console_state(ip, timeout=6.0, **kw):
    a = ANSWERS.get(ip)
    return P.parse_console_doc(json.loads(json.dumps(a))) if a else None


SAVED = {}


def stub(obj, name, value):
    SAVED.setdefault((obj, name), getattr(obj, name))
    setattr(obj, name, value)


def unstub():
    for (obj, name), v in SAVED.items():
        setattr(obj, name, v)
    SAVED.clear()


# ---- the catalogue rows the cases use -----------------------------------------------------------
_TMP = tempfile.mkdtemp(prefix="pms-deliver-")
_PKG = os.path.join(_TMP, "IV0000-BGEN00070_00-RARCH00000000000.pkg")
with io.open(_PKG, "wb") as f:
    f.write(b"\x7fCNT" + b"\x00" * 4092)
_PKG_SHA = P.sha256(_PKG)
RARCH = {"id": "BGEN00070", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00070",
         "file": os.path.basename(_PKG), "asset": "BGEN00070", "size": 4096,
         "version": "1.22.2", "version_from": "", "shape": "pkg", "ext": ".pkg", "port": 0,
         "app_version": "1.22.2", "have": True, "sha256": _PKG_SHA, "repo": "gen04177/rarch-ps4",
         "title": "RArch", "path": "Homebrews/PS4/RArch/" + os.path.basename(_PKG)}


def catalogue(items):
    return lambda cfg, web: ({"items": [dict(i) for i in items]}, "sig")


# =================================================================================================
def t_resolve_and_install_target():
    """E1/C1: the PS4 named by its console id reaches _install as "ps4" while the PS5 is awake."""
    srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.1", "install_status": 0}])
    ok(srv.fleet.resolve("cid4") == "ps4" and srv.fleet.resolve("ps5") == "ps5"
       and srv.fleet.resolve("nobody") is None and srv.fleet.resolve("all") is None,
       "Fleet.resolve maps a console id to its fleet id, and guesses nothing with two consoles")
    one = S.Fleet({"consoles": [CFG["consoles"][0]], "ftp": {"port": 2121}})
    ok(one.resolve("whatever") == "ps5", "...and keeps the single-console fallback")
    ok(all(c.get("console_id") for c in S.consoles_from_cfg(CFG)),
       "consoles_from_cfg carries console_id")
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"],
                                                        "live_asked": ["ftpsrv", "nanodns"]})
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {})
    seen = []
    h = S._DetachedHandler(srv)
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([RARCH]))
    stub(P, "local_path", lambda cfg, it: _PKG if it.get("id") == "BGEN00070" else None)
    stub(P, "known_versions", lambda root=None: {})
    try:
        h._install = lambda body: (seen.append(dict(body)) or
                                   {"ok": True, "ids": ["job-77"], "consoles": [body["console"]]})
        # THE PS5 IS THE AWAKE ONE: the old fallback (_console_for_request) would pick it.
        srv.fleet.status = lambda: [{"id": "ps5", "online": True}, {"id": "ps4", "online": False}]
        r = h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "cid4",
                                 "tag": "rarch-v1.22.2-15", "sha": _PKG_SHA})
        doc = r[0] if isinstance(r, tuple) else r
        ok(seen and seen[0].get("console") == "ps4",
           "a delivery naming the PS4 by its console id reaches _install with the PS4's fleet id",
           repr([s.get("console") for s in seen]))
        ok(doc.get("console") == "ps4" and doc.get("console_id") == "cid4",
           "...and the answer names the console both ways", repr(doc)[:300])
        steps = doc.get("steps") or []
        ok(any(s.get("k") == "install" and s.get("child") == "job-77" for s in steps),
           "...and its install step points at the install row it queued", repr(steps))
        f = srv._pl_child_facts.get("job-77") or {}
        ok(f.get("sha") == _PKG_SHA and f.get("tag") == "rarch-v1.22.2-15"
           and f.get("console") == "ps4",
           "B2: the facts of the handed-over bytes are recorded for that install", repr(f))
    finally:
        unstub()


def t_child_facts_written():
    """B2: _finished_installing writes the recorded facts, even after this PC's copy changed."""
    srv = make_server()
    q = srv.queue
    srv._pl_child_facts["job-5"] = {"tid": "BGEN00070", "plat": "PS4", "console": "ps4",
                                    "tag": "rarch-v1.22.2-15", "sha": "ab" * 32, "eboot": "",
                                    "by": "pc"}
    wrote = []
    stub(P, "note_taken_on_console", lambda b, it, tag, **kw: wrote.append((it, tag, kw)) or True)
    stub(P, "live_catalog", catalogue([RARCH]))
    try:
        q._finished_installing({"id": "job-5", "console": "ps4", "title_id": "BGEN00070",
                                "taken_tag": "something-else"})
        for _ in range(50):
            if wrote:
                break
            time.sleep(0.02)
        ok(wrote and wrote[0][1] == "rarch-v1.22.2-15" and wrote[0][2].get("sha") == "ab" * 32
           and wrote[0][2].get("by") == "pc" and wrote[0][2].get("host") == "TEST-PC",
           "the TAKEN note carries the recorded tag, sha, by=pc and this PC's name",
           repr(wrote))
        # A GAME (no catalogue row) WITH NO FACTS GETS NOTHING.
        del wrote[:]
        q._finished_installing({"id": "job-6", "console": "ps4", "title_id": "CUSA00001"})
        time.sleep(0.2)
        ok(not wrote, "...and a game installed from anywhere else gets no note", repr(wrote))
    finally:
        unstub()


def t_add_or_join():
    """C2 step 3: one row for two presses, the join, the normalisation, then_done."""
    srv = make_server()
    it = {"id": "smp", "platform": "PS5", "title": "SMP"}
    t1 = [{"what": "deliver", "body": {"console": "ps5"}}]
    t2 = [{"what": "deliver", "body": {"console": "ps4"}}]
    # TWO WINDOWS AT ONCE: the find-add-join must be one critical section.
    real_match = []
    out = []
    barrier = threading.Barrier(2)

    def press(thn):
        barrier.wait()
        out.append(S.queue_fetch(srv, it, "update", {"deliver": 1}, then=thn))
    ths = [threading.Thread(target=press, args=(x,)) for x in (t1, t2)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    rows = [r for r in srv.queue.snapshot() if r.get("lane") == "fetch"]
    ok(len(rows) == 1, "two presses together make ONE download row", len(rows))
    joined = [o for o in out if o.get("already_running")]
    ok(len(joined) == 1 and joined[0].get("joined") in (["ps4"], ["ps5"]),
       "...and the second press joins it with its own console", repr(out))
    thn = rows[0]["fetch"]["then"]
    ok(sorted((e["body"]["console"] for e in thn)) == ["ps4", "ps5"],
       "...so both consoles are delivered to", repr(thn))
    # A ROW THAT HAS STARTED ITS LAST DELIVERY TAKES NO MORE.
    srv.queue.tasks[rows[0]["id"]]["fetch"]["then_done"] = True
    r3 = S.queue_fetch(srv, it, "update", {"deliver": 1},
                       then=[{"what": "deliver", "body": {"console": "ps9"}}])
    ok(r3.get("already_running") and r3.get("joined") == [],
       "...and a row that has begun its last delivery joins nobody", repr(r3))
    # THE SHAPES (C2): None is [], the 3.99.4 dict is [that dict].
    ok(S._norm_then(None) == [] and S._norm_then({"what": "send", "body": {}}) ==
       [{"what": "send", "body": {}}] and S._norm_then([{"what": "deliver"}, {}, 3]) ==
       [{"what": "deliver"}], "then=None, a dict then and a list are normalised", "")
    srv2 = make_server()
    S.queue_fetch(srv2, it, "get", {}, then=None)
    S.queue_fetch(srv2, {"id": "x", "platform": "PS5"}, "get", {},
                  then={"what": "install", "body": {"id": "x"}})
    _rows = {r["fetch"]["id"]: r for r in srv2.queue.snapshot()}
    ok(_rows["smp"]["fetch"]["then"] == [] and _rows["x"]["fetch"]["then"] ==
       [{"what": "install", "body": {"id": "x"}}],
       "...as queue_fetch stores them", repr({k: v["fetch"]["then"] for k, v in _rows.items()}))
    ok("phb" not in _rows["smp"], "a plain download row is the 3.99.4 row until it ends")
    del real_match
    # PERTURBED: the two-step find-then-add that this replaced makes two rows under the same race.
    srv3 = make_server()
    real = srv3.queue.add_or_join

    def racy(match, task, join=None):
        for i in list(srv3.queue.order):
            t = srv3.queue.tasks[i]
            if t.get("state") not in S.Queue.TERMINAL and match(t):
                return i, (join(t) if join else []), True
        time.sleep(0.05)                                     # the window two presses fall into
        return srv3.queue.add(task), None, False
    srv3.queue.add_or_join = racy
    out3 = []
    b3 = threading.Barrier(2)

    def press3(thn):
        b3.wait()
        out3.append(S.queue_fetch(srv3, it, "update", {"deliver": 1}, then=thn))
    ths = [threading.Thread(target=press3, args=(x,)) for x in (t1, t2)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    srv3.queue.add_or_join = real
    ok(len([r for r in srv3.queue.snapshot() if r.get("lane") == "fetch"]) == 2,
       "(perturbed: without one critical section the same race makes two rows)")


def t_run_fetch_cancel_and_retry():
    """C2: the then-list walked by index; a Cancel between targets; a Retry of what failed."""
    srv = make_server()
    q = srv.queue
    it = {"id": "smp", "platform": "PS5", "title": "ShadowMountPlus"}
    S.queue_fetch(srv, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "smp", "console": "ps5"}},
                        {"what": "deliver", "body": {"id": "smp", "console": "ps4"}}],
                  targets=["ps5", "ps4"])
    t = q.tasks[q.order[-1]]
    asked = []

    def fake_update(self, body):
        return {"ok": True, "tag": "1.7beta7", "sha256": "cd" * 32, "message": "Updated.",
                "skipped": False, "proven": True}

    def fake_peer(peer, action, body, timeout=900):
        asked.append((action, body.get("console"), body.get("tag"), body.get("sha"),
                      body.get("_job")))
        t["cancel"] = True                                   # Cancel pressed during target 1
        return {"ok": True, "outcome": "staged", "staged_how": "idle", "next": "",
                "steps": [{"k": "deliver", "state": "done"}, {"k": "note", "state": "done"}]}
    stub(S._DetachedHandler, "_payloads_update", fake_update)
    stub(P, "ask_peer", fake_peer)
    try:
        q._run_fetch(t)
    finally:
        unstub()
    ok(len(asked) == 1 and asked[0][:4] == ("deliver", "ps5", "1.7beta7", "cd" * 32)
       and asked[0][4] == t["id"],
       "the first target is delivered with the release and the sha the download proved",
       repr(asked))
    st = t["phb"]["steps"]
    ok(any(s.get("k") == "deliver" and s.get("console") == "ps4" and s.get("state") == "skipped"
           and s.get("why") == "canceled" for s in st),
       "a Cancel between targets skips the rest, saying why", repr(st))
    ok(t["fetch"].get("then_done") is True, "...and the row takes no more joins", "")
    # B2: A DOWNLOAD THAT PROVED NOTHING (no checksum) DELIVERS NO TAG.
    srv_u = make_server()
    S.queue_fetch(srv_u, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "smp", "console": "ps5"}}])
    tu = srv_u.queue.tasks[srv_u.queue.order[-1]]
    asked_u = []
    stub(S._DetachedHandler, "_payloads_update",
         lambda self, body: {"ok": True, "tag": "1.7beta7", "sha256": "cd" * 32,
                             "message": "Updated.", "proven": False})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: (
        asked_u.append(body.get("tag")) or {"ok": True, "outcome": "staged", "steps": []}))
    try:
        srv_u.queue._run_fetch(tu)
    finally:
        unstub()
    ok(asked_u == [None], "B2: a download with no checksum to prove it delivers no tag", asked_u)
    # A CONSOLE THAT WENT QUIET BEFORE ITS TURN: skipped, "press Update again when it is on".
    srv_q = make_server()
    S.queue_fetch(srv_q, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "smp", "console": "ps5"}}])
    tq = srv_q.queue.tasks[srv_q.queue.order[-1]]
    stub(S._DetachedHandler, "_payloads_update", fake_update)
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: {
        "ok": False, "error_code": "console-not-answering", "message": "not answering"})
    try:
        srv_q.queue._run_fetch(tq)
    finally:
        unstub()
    ok(any(s.get("state") == "skipped" and s.get("why") == "console-not-answering"
           for s in tq["phb"]["steps"]) and tq["phb"]["next"] == "console-off"
       and tq["phb"]["outcome"] == "downloaded" and tq["state"] == "playable",
       "a console that stopped answering before its turn is skipped, never failed",
       repr(tq.get("phb"))[:300])
    # RETRY: only the console whose delivery did not finish is sent to again.
    t["state"] = "error"
    t["phb"]["steps"] = [{"k": "download", "state": "done"},
                         {"k": "deliver", "console": "ps5", "state": "done"},
                         {"k": "deliver", "console": "ps4", "state": "error"}]
    q.retry(t["id"])
    ok([e["body"]["console"] for e in t["fetch"]["then"]] == ["ps4"]
       and t["fetch"]["then_done"] is False and t["state"] == "queued",
       "a Retry replays only the targets whose delivery did not finish",
       repr(t["fetch"]["then"]))
    # OUTCOMES (D1).
    ok(S._phb_outcome({"per": {"ps5": {"outcome": "current"}, "ps4": {"outcome": "current"}},
                       "steps": []})[0] == "current"
       and S._phb_outcome({"per": {"a": {"outcome": "failed"}, "b": {"outcome": "staged"}},
                           "steps": []})[0] == "partial"
       and S._phb_outcome({"per": {"a": {"outcome": "failed"}}, "steps": []})[0] == "failed"
       and S._phb_outcome({"per": {}, "steps": [{"k": "deliver", "next": "console-off"}]}) ==
       ("downloaded", "console-off", "", "")
       and S._phb_outcome({"per": {"a": {"outcome": "staged", "next": "start-helper",
                                         "helper": "x.elf"},
                                   "b": {"outcome": "staged", "next": "after-game"}},
                           "steps": []})[1] == "after-game",
       "the row's outcome and the first `next` by D1's order")


def t_step0_no_place_no_partners():
    """C2 step 0: with deliver:1, Get and Update call neither _place_ours nor
    _pl_partner_fetches - at the press or in the job."""
    srv = make_server()
    ANSWERS.clear()
    calls = []
    ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True,
            "file": "PKG-MUTANT-SHOP.elf", "repo": "XavyProd-Git/pkg-mutant-shop",
            "title": "PKG MUTANT SHOP", "have": True, "version": "3.99.4", "shape": "elf",
            "path": "Payloads/PS5/x/PKG-MUTANT-SHOP.elf"}
    h = S._DetachedHandler(srv)
    stub(P, "live_catalog", catalogue([ours]))
    stub(P, "console_state", fake_console_state)
    stub(S._DetachedHandler, "_place_ours", lambda self, it, **kw: calls.append("place") or "")
    stub(S._DetachedHandler, "_pl_partner_fetches",
         lambda self, it, mode, body: calls.append("partners") or "")
    rel = {"tag": "v3.99.5", "assets": [{"name": "PKG-MUTANT-SHOP.elf", "size": 9,
                                         "digest": "sha256:" + "ee" * 32, "url": "u"}]}
    stub(P, "upstream_lanes", lambda it, **kw: (dict(rel), []))
    stub(P, "download_asset", lambda cfg, it, a, **kw: (True, "Updated.", "3.99.5"))
    stub(P, "running_exe", lambda: "")
    stub(P, "local_path", lambda cfg, it: None)
    try:
        for fn in (h._payloads_update, h._payloads_get):
            r = fn({"id": "pkg-mutant-shop", "platform": "PS5", "async": 1, "deliver": 1,
                    "console": "ps5", "force": 1})
            r = fn({"id": "pkg-mutant-shop", "platform": "PS5", "_job": 1, "deliver": 1,
                    "force": 1})
            doc = r[0] if isinstance(r, tuple) else r
            ok(doc.get("ok"), "%s with deliver:1 runs" % fn.__name__, repr(doc)[:300])
        ok(not calls, "with deliver:1, Get and Update call neither _place_ours nor "
                      "_pl_partner_fetches", repr(calls))
        r = h._payloads_update({"id": "pkg-mutant-shop", "platform": "PS5", "_job": 1})
        ok("place" in calls, "(...while an Update without deliver still places ours, as before)",
           repr(calls))
    finally:
        unstub()


def t_reinstall_rows():
    """CONTRACT 0.4 item 1 and the expect_deliver rows of update_rows_cases.json."""
    doc = json.load(io.open(os.path.join(HERE, "fixtures", "update_rows_cases.json"),
                            encoding="utf-8"))
    rows = [c for c in doc.get("cases_3995") or [] if c.get("expect_deliver")]
    ok(len(rows) >= 2, "update_rows_cases.json has its expect_deliver rows", len(rows))
    for c in rows:
        e = c["expect_deliver"]
        srv = make_server(apps4=c.get("apps") or [])
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = json.loads(json.dumps(c["answer"]))
        ANSWERS["10.250.0.4"]["console"] = "cid4"
        sent = []
        it = dict(c["item"], title=c["item"].get("title") or "RArch", path=RARCH["path"])
        h = S._DetachedHandler(srv)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([it]))
        stub(P, "local_path", lambda cfg, x: _PKG)
        stub(P, "known_versions", lambda root=None: {})
        dig = c["release"]["assets"][0]["digest"].split(":", 1)[1]
        answer = e.get("installer_answers")

        def fake_install(body, _a=answer):
            sent.append(dict(body))
            if _a == "already_installed" and not body.get("reinstall"):
                return {"ok": True, "skipped": True, "ids": [], "reason": "already_installed",
                        "message": "RArch is already installed on PS4"}
            return {"ok": True, "ids": ["job-31"], "consoles": [body.get("console")]}
        h._install = fake_install
        try:
            r = h._payloads_deliver({"id": it["id"], "platform": "PS4", "console": "ps4",
                                     "tag": c["release"]["tag"], "sha": dig})
        finally:
            unstub()
        d = r[0] if isinstance(r, tuple) else r
        got_re = int((sent[0] if sent else {}).get("reinstall") or 0)
        got_force = int(bool((sent[0] if sent else {}).get("force")))
        ok(got_re == int(e.get("install_reinstall") or 0),
           "%s: reinstall %s" % (c["id"], e.get("install_reinstall")), repr(sent))
        if "install_force" in e:
            ok(got_force == int(e["install_force"]), "%s: force %s" % (c["id"], e["install_force"]))
        if e.get("next"):
            ok(d.get("next") == e["next"], "%s: next %s" % (c["id"], e["next"]), repr(d)[:400])
        if e.get("next_is_not"):
            ok(d.get("next") != e["next_is_not"], "%s: next is not %s" % (c["id"],
                                                                         e["next_is_not"]))
        if e.get("outcome_is_not"):
            ok(d.get("outcome") != e["outcome_is_not"],
               "%s: outcome is not %s" % (c["id"], e["outcome_is_not"]), d.get("outcome"))
        if e.get("step"):
            st = [s for s in d.get("steps") or [] if s.get("k") == "install"]
            ok(st and st[-1].get("state") == e["step"] and (not e.get("why")
                                                             or st[-1].get("why") == e["why"]),
               "%s: the install step is %s (%s)" % (c["id"], e["step"], e.get("why")), repr(st))


def t_install_reinstall_is_narrow():
    """_install: reinstall skips the already-installed refusal and keeps the space check."""
    srv = make_server()
    key = "PMS-HOMEBREW/PS4-BGEN00070.pkg"
    srv.library.file_registry[key] = _PKG
    srv.library.file_sizes[key] = 4096
    b4 = srv.fleet.bridges["ps4"]
    b4._already = "RArch is already installed on PS4"
    h = S._DetachedHandler(srv)
    body = {"install_key": key, "name": "RArch", "title_id": "BGEN00070", "kind": "base",
            "version": "1.22.2", "size": 4096, "console": "ps4", "mode": "queued"}
    r = h._install(dict(body))
    d = r[0] if isinstance(r, tuple) else r
    ok(d.get("skipped") and d.get("reason") == "already_installed",
       "without reinstall, _install still refuses the same version", repr(d)[:200])
    space = []
    h._space_refusal = lambda body, targets: space.append(1) or "no room"
    r = h._install(dict(body, reinstall=1))
    d = r[0] if isinstance(r, tuple) else r
    ok(not d.get("skipped") and d.get("error") == "no_space" and space,
       "reinstall passes that refusal and nothing else: the space check still answers",
       repr(d)[:200])
    del space[:]
    h._space_refusal = lambda body, targets: None
    r = h._install(dict(body, reinstall=1))
    d = r[0] if isinstance(r, tuple) else r
    tasks = [t for t in srv.queue.snapshot() if t.get("lane") == "install"]
    ok(d.get("ok") and tasks and tasks[-1].get("force") is False,
       "...and the queued task carries no force, so the live-install guard stays on",
       repr(tasks[-1:]))


SMP = {"id": "shadowmountplus", "kind": "payload", "platform": "PS5", "file": "shadowmountplus.elf",
       "asset": "shadowmount", "size": 2517224, "version": "1.7beta6-fix2",
       "version_from": "release", "shape": "elf", "port": 10101, "on_update": "restart",
       "game_guard": True, "same_size": True, "have": True, "title": "ShadowMountPlus",
       "repo": "drakmor/ShadowMountPlus", "sha256": "ec" * 32}


def t_list_a6():
    """A6: the PC's /api/payloads carries pc and con per row, the doc keys, ?sig= and E4."""
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
        "live": ["shadowmountplus.elf"], "live_x": [{"n": "shadowmountplus", "pid": 104}],
        "live_asked": ["shadowmountplus"],
        "pm": [{"n": "shadowmountplus", "slot": "shadowmountplus", "f": "shadowmountplus.elf",
                "layout": 2, "primary": True, "s": 2517224, "m": 1792107604, "sha": "ec" * 32,
                "rv": "1.7beta6-fix2", "vf": "known"}]})
    h = S._DetachedHandler(srv)
    h.path = "/api/payloads?console=ps5"
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([SMP]))
    stub(P, "local_path", lambda cfg, it: None)
    stub(P, "live_ports", lambda ip, ports, timeout=0.9: (_ for _ in ()).throw(
        AssertionError("an api:2 console is not port-swept")))
    try:
        r = h._payloads_list({})
        d = r[0] if isinstance(r, tuple) else r
        row = (d.get("items") or [{}])[0]
        con = row.get("con") or {}
        ok(d.get("api") == 2 and d.get("console") == "ps5" and d.get("console_id") == "cid5"
           and d.get("console_api") == 2 and d.get("console_answered") is True
           and d.get("pc_name") == "TEST-PC" and d.get("fsig") and d.get("csig"),
           "A6: the doc says which console, what it answered and through which PC",
           repr({k: d.get(k) for k in ("api", "console", "console_id", "console_api",
                                       "console_answered", "pc_name")}))
        ok(con.get("running") is True and con.get("version") == "1.7beta6-fix2"
           and con.get("version_from") == "running" and con.get("console") == "ps5"
           and row.get("live") is True and row.get("pc") == {"held": False},
           "...each row carries the console's facts and this PC's copy; `live` is the console's",
           repr({k: con.get(k) for k in ("running", "version", "version_from", "console")}))
        r2 = h._payloads_list({"sig": [d.get("sig")]})
        d2 = r2[0] if isinstance(r2, tuple) else r2
        ok(d2.get("unchanged") is True and d2.get("api") == 2 and "items" not in d2,
           "?sig= with nothing moved answers unchanged and sends no document", repr(d2)[:200])
        # E4: THE CONSOLE GOES SILENT - its last good answer, labelled, and the signature moves.
        ANSWERS.clear()
        srv._pl_state_cache.clear()
        srv._pl_probe_cache.clear()
        r3 = h._payloads_list({"sig": [d.get("sig")]})
        d3 = r3[0] if isinstance(r3, tuple) else r3
        c3 = ((d3.get("items") or [{}])[0]).get("con") or {}
        ok(not d3.get("unchanged") and d3.get("console_answered") is False
           and c3.get("answered") is False and c3.get("version") == "1.7beta6-fix2"
           and isinstance(d3.get("console_age_s"), int),
           "E4: a silent console is its last good answer, marked so - and ?sig= notices",
           repr({k: d3.get(k) for k in ("unchanged", "console_answered", "console_age_s")}))
    finally:
        unstub()


def t_queue_mirror():
    """D1.1: a console's own download job is a read-only row here; its buttons reach the job."""
    srv = make_server()
    cst = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job={
        "id": 7, "state": "downloading", "item": "PPSA99810", "platform": "PS5", "pct": 42,
        "done": 10, "total": 20, "ended": 0, "steps": [{"k": "download", "state": "doing"}]}))
    cst["answered"] = True
    srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, cst)}
    h = S._DetachedHandler(srv)
    stub(P, "live_catalog", catalogue([{"id": "PPSA99810", "platform": "PS5",
                                        "title": "PSBox", "kind": "homebrew"}]))
    calls = []
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (calls.append((ip, path)) or
                                                                      (200, {"ok": True})))
    try:
        rows = h._pl_console_rows()
        ok(len(rows) == 1 and rows[0]["id"] == "ps5-dl-7" and rows[0]["lane"] == "console-fetch"
           and "title_id" not in rows[0] and rows[0]["state"] == "transferring"
           and rows[0]["name"] == "PSBox" and rows[0]["phb"]["steps"],
           "the console's job is mirrored as one row, with its steps and no title id",
           repr(rows)[:300])
        r = h._pl_console_row_verb("ps5", 7, "cancel")
        ok(calls == [("10.250.0.5", "/api/download/cancel?job=7")],
           "its cancel asks that console to cancel THAT job only", repr(calls))
        r = h._pl_console_row_verb("ps5", 7, "retry")
        d = r[0] if isinstance(r, tuple) else r
        ok(d.get("ok") is False and "tile" in str(d.get("error")), "...retry is refused", repr(d))
        h._pl_console_row_verb("ps5", 7, "dismiss")
        ok(not h._pl_console_rows(), "...dismiss hides it on this PC")
        cst["job"]["id"] = 8
        ok(len(h._pl_console_rows()) == 1, "...until the console's next job")
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 40, None, None, None, cst)}
        ok(not h._pl_console_rows(), "...and nothing older than 30 s is mirrored")
        # A JOB THAT NAMES NO ITEM IS THIS PC'S OWN MOUNT-LANE PULL, already its own row (D1.1).
        cst["job"] = {"id": 9, "state": "downloading", "item": "", "pct": 5, "done": 1,
                      "total": 2, "ended": 0, "steps": []}
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, cst)}
        ok(not h._pl_console_rows(), "...and a console job that names no item is never mirrored")
    finally:
        unstub()


def t_release_route():
    """E7: what this PC knows a project released, from its cache alone."""
    srv = make_server()
    h = S._DetachedHandler(srv)
    saved = dict(P._rel_cache)
    try:
        P._rel_cache["owner/proj"] = {"at": time.time() - 10, "tag": "v2", "lane": "api",
                                      "assets": [{"name": "a.elf", "size": 5,
                                                  "digest": "sha256:" + "ab" * 32, "url": "u"}],
                                      "older": [{"tag": "v1", "assets": []}]}
        P._rel_cache["owner/proj"]["assets"][0]["api_url"] = \
            "https://api.github.com/repos/owner/proj/releases/assets/7"
        P._rel_cache["owner/proj"]["older"][0]["assets"] = [
            {"name": "a.elf", "size": 4, "digest": "", "url": "u1",
             "api_url": "https://api.github.com/repos/owner/proj/releases/assets/6"}]
        d = h._pl_release_cached({"key": ["owner/proj"]})
        ok(d.get("ok") and d.get("tag") == "v2" and d.get("via") == "pc"
           and d.get("assets")[0]["digest"].endswith("ab" * 32) and d.get("older")[0]["tag"] == "v1",
           "E7: a cached release is answered from the cache, via the PC", repr(d)[:200])
        # A CONSOLE TAKES THE ANSWER ONLY WHEN IT CAN FETCH EVERY FILE IN IT: GitHub's
        # browser_download_url is on github.com, which neither console's TLS reaches, so each asset
        # carries its API link too - and the console reads the top-level assets before `older`.
        ok(d["assets"][0].get("api_url") == "https://api.github.com/repos/owner/proj/releases/assets/7"
           and d["older"][0]["assets"][0].get("api_url", "").endswith("/assets/6"),
           "E7: every asset carries its api_url, the link a console can fetch", repr(d)[:300])
        _txt = json.dumps(d)
        ok(list(d)[:3] == ["ok", "tag", "assets"] and _txt.find('"assets"') < _txt.find('"older"'),
           "...and the answer reads ok, tag, assets, before any older release", list(d))
        ok(h._pl_release_cached({"key": ["nobody/asked"]}) == {"ok": False, "cached": False},
           "...and one this PC never asked about says so")
    finally:
        P._rel_cache.clear()
        P._rel_cache.update(saved)


def t_walk_back_and_marker():
    """F3: the newest release with no file for an item walks back; a marker refusal names itself."""
    it = {"id": "XCLD00003", "asset": "-publico", "ext": ".pkg", "platform": "PS4",
          "kind": "homebrew", "repo": "asp11edgr/XCloud4"}
    rel = {"tag": "v1.2.0-lab", "lane": "api", "assets": [{"name": "XCloud4-v1.2.0-lab.pkg"}],
           "older": [{"tag": "v1.1.0-beta", "assets": [{"name": "XCloud4-v1.1.0-beta-publico.pkg",
                                                        "url": "u"}]}]}
    back = P.walk_back(rel, it)
    ok(back and back["tag"] == "v1.1.0-beta" and back["walked_from"] == "v1.2.0-lab",
       "the newest release that has the item's file is used, saying it walked back", repr(back))
    stub(P, "github_latest", lambda repo, **kw: dict(rel))
    try:
        got, tried = P.upstream_lanes(it)
        ok(got.get("tag") == "v1.1.0-beta" and P.pick_asset(got, it),
           "...through upstream_lanes, the lane every press uses", repr(got)[:200])
    finally:
        unstub()
    # THE MARKER REFUSAL: logged by name, the transfer counted whole, a fresh folder not left.
    wd = tempfile.mkdtemp(prefix="pms-marker-")
    cfg = {"payloads": {"source": wd}}
    item = {"id": "ps5-linux-loader", "title": "PS5 Linux loader", "kind": "payload",
            "platform": "PS5", "marker": "SCK>B1-patch_hv-done",
            "dest_dir": "Payloads/PS5/PS5 Linux loader"}
    said = []

    def fake_fetch(url, part, **kw):
        with io.open(part, "wb") as f:
            f.write(b"\x7fELF" + b"\x00" * 64 + b"Welcome to ps5-linux-loader")
        return True, 72, {"lane": "py"}
    stub(P, "fetch_file", fake_fetch)
    stub(P, "source_root", lambda cfg: wd)
    try:
        info = {}
        okd, msg, _v = P.download_asset(cfg, item, {"name": "ps5-linux-loader.elf", "url": "u"},
                                        log=said.append, info=info)
    finally:
        unstub()
    ok(not okd and info.get("code") == "not-the-project" and info.get("got_all") is True,
       "a download without the project's marker is refused, and reads as finished", repr(info))
    ok(any("does not carry the marker SCK>B1-patch_hv-done" in s and "catalogue entry needs "
           "updating" in s for s in said), "...the log names the asset and the marker", repr(said))
    ok(not os.path.isdir(os.path.join(wd, "Payloads", "PS5", "PS5 Linux loader")),
       "...and the folder it made for nothing is gone")


def t_ps4_own_copy_c6():
    """C6: after a power cycle the PC leaves its PS4 ELF in GoldHEN's folder only when the
    console's own copy is not newer - and leaves a copy it cannot name yet alone."""
    srv = make_server()
    b4 = srv.fleet.bridges["ps4"]
    wrote = []
    stub(P, "install_ours", lambda b, cfg, it, log=None, src=None: (wrote.append(it["file"])
                                                                    or (True, "/data/payloads/x")))
    stub(P, "ours_version", lambda path: "3.99.5")
    stub(S, "PS4_PAYLOAD_ELF", os.path.join(_TMP, "PKG-MUTANT-SHOP-PS4.elf"))

    def answer(rv, vf, pending=0):
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"gh": [{
            "n": "pkg-mutant-shop", "f": "PKG-MUTANT-SHOP-PS4.elf", "primary": True, "s": 1,
            "m": 1, "sha": "77" * 32, "rv": rv, "vf": vf}]}, fp_pending=pending)
    stub(P, "console_state", fake_console_state)
    try:
        said = []
        answer("3.99.6", "embedded")
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "newer-kept" and not wrote, "a newer copy of ours on the PS4 is left as it is",
           repr((r, wrote, said)))
        answer("3.99.4", "embedded")
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "written" and wrote == ["PKG-MUTANT-SHOP-PS4.elf"],
           "...an older one is replaced by this build", repr((r, wrote)))
        del wrote[:]
        answer("", "embedded")
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "written", "...a copy scanned with no version string counts as older", r)
        del wrote[:]
        answer("", "", pending=3)
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "unnamed-kept" and not wrote
           and any("not named yet - left as it is" in x for x in said),
           "...and one not named yet is waited for, then left, saying so", repr((r, said)))
        ANSWERS.clear()
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "written", "...while a console that reports nothing (older than 3.99.5) gets it, "
                           "as before", r)
        # THIS EXE'S OWN BUILD CANNOT BE READ: a copy the console names is not proven older.
        del wrote[:]
        stub(P, "ours_version", lambda path: "")
        answer("3.99.9", "embedded")
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "unknown-kept" and not wrote,
           "...and a named copy is left alone when this build's own version cannot be read",
           repr((r, wrote)))
    finally:
        unstub()


def t_ours_ps4_by_name():
    """C6 / A1.1: OUR COPY ON A PS4 IS OUR PS4 BUILD, BY ITS NAME. The PS5's build of the shop
    (PKG-MUTANT-SHOP.elf) shares our stem; taken for "the console's own copy", a newer PS5 build
    left GoldHEN's folder with no PS4 build at all for the next power cycle."""
    srv = make_server()
    b4 = srv.fleet.bridges["ps4"]
    wrote = []
    stub(P, "install_ours", lambda b, cfg, it, log=None, src=None: (wrote.append(it["file"])
                                                                    or (True, "/data/payloads/x")))
    stub(P, "ours_version", lambda path: "3.99.5")
    stub(S, "PS4_PAYLOAD_ELF", os.path.join(_TMP, "PKG-MUTANT-SHOP-PS4.elf"))
    ps5 = {"n": "pkg-mutant-shop", "f": "PKG-MUTANT-SHOP.elf", "primary": False, "s": 9, "m": 9,
           "sha": "a" * 64, "rv": "3.99.9", "vf": "embedded"}
    ps4 = {"n": "pkg-mutant-shop", "f": "PKG-MUTANT-SHOP-PS4.elf", "primary": True, "s": 1, "m": 1,
           "sha": "b" * 64, "rv": "3.99.4", "vf": "embedded"}

    def answer(rows):
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"gh": rows})
    stub(P, "console_state", fake_console_state)
    try:
        for label, rows, want in (
                ("only the PS5's build, newer, not primary", [ps5], "written"),
                # a console that marked it primary all the same (it is the only copy of the stem)
                ("only the PS5's build, newer, even marked primary", [dict(ps5, primary=True)],
                 "written"),
                ("the PS5's build newer, our PS4 build older", [ps5, ps4], "written"),
                ("our PS4 build newer, the PS5's older",
                 [dict(ps5, rv="3.99.1"), dict(ps4, rv="3.99.8")], "newer-kept"),
                ("another PS4-named build of ours, newer, the PS5's newer still",
                 [dict(ps5, rv="4.0.0"), dict(ps4, f="pkg-mutant-shop-ps4-3.99.7.elf",
                                              primary=False, rv="3.99.7")], "newer-kept")):
            del wrote[:]
            answer(rows)
            said = []
            r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
            ok(r == want and ((wrote == ["PKG-MUTANT-SHOP-PS4.elf"]) == (want == "written")),
               "C6, %s: %s" % (label, want), repr((r, wrote, said)))
    finally:
        unstub()
    # THE PC'S COPY OF GOLDHEN'S PRIMARY RULE IS THE PS4'S OWN (server_ps4.c gh_primary_name and
    # p4_ours_ps4_name, pinned by test_ps4_send_guards): the same names give the same answer.
    g = P.gh_primary_name
    ok(g([("PKG-MUTANT-SHOP.elf", 900), ("PKG-MUTANT-SHOP-PS5.elf", 950)], "pkg-mutant-shop", "")
       == "", "the PS5's builds share our stem and are never our primary", "")
    ok(g([("PKG-MUTANT-SHOP.elf", 900), ("pkg-mutant-shop-ps4-3.99.6.elf", 990),
          ("PKG-MUTANT-SHOP-PS4.elf", 100)], "pkg-mutant-shop", "") == "PKG-MUTANT-SHOP-PS4.elf",
       "...of our PS4 builds, the name GoldHEN starts, however old")
    ok(g([("PKG-MUTANT-SHOP.elf", 999), ("pkg-mutant-shop-ps4-3.99.6.elf", 990)],
         "pkg-mutant-shop", "") == "pkg-mutant-shop-ps4-3.99.6.elf",
       "...else the newest PS4 build, never the newer PS5 one")
    ok(g([("omnipad-ps5.elf", 300), ("OmniPad-PS5-1.0.4.elf", 300)], "omnipad", "")
       == "OmniPad-PS5-1.0.4.elf", "a tie goes to the first by name, whatever the folder lists first")
    ok(g([("ftpsrv-ps4.elf", 5)], "ftpsrv", "x.elf") == "ftpsrv-ps4.elf"
       and g([], "nothing", "x.elf") == "x.elf", "...the one copy, or the caller's name with none")
    names = {"PKG-MUTANT-SHOP-PS4.elf": True, "pkg-mutant-shop_ps4.elf": True,
             "PKG-MUTANT-SHOP-PS4-3.99.6.elf": True, "PKG-MUTANT-SHOP.elf": False,
             "PKG-MUTANT-SHOP-PS5.elf": False, "pkg-mutant-shop-ps4x.elf": False,
             "PKG-MUTANT-SHOP-PS4-PS5.elf": False, "": False}
    bad = [k for k, v in names.items() if P.ours_ps4_name(k) is not v]
    ok(not bad, "our PS4 build by its name: a [-_]ps4 word in any case, and no ps5 word", bad)
    # ...and the api:2 lane names the same copy: the PS5's build is never gh_copy's answer for ours.
    it4 = {"id": "pkg-mutant-shop-ps4", "ours": True, "platform": "PS4", "kind": "payload",
           "file": "PKG-MUTANT-SHOP-PS4.elf"}
    cst = P.parse_console_doc(api2_answer("PS4", "cid4", {"gh": [dict(ps5, primary=True)]}))
    ok(P.gh_copy(None, cst, it4) == "PKG-MUTANT-SHOP-PS4.elf",
       "gh_copy of ours on a 3.99.5 PS4 never answers the PS5's build", P.gh_copy(None, cst, it4))


def t_deliver_payload_apply():
    """C2's payload row against a stand-in 3.99.5 PS5: PB_DIR over the file API, then apply with
    the sha, the record and the slot; restart=1 only when it runs and C3.1 says so; the console's
    restart worker followed to the end."""
    elf = os.path.join(_TMP, "shadowmountplus.elf")
    with io.open(elf, "wb") as f:
        f.write(b"\x7fELF" + b"\x01" * 2000)
    esha = P.sha256(elf)
    smp = dict(SMP, sha256=esha, path="Payloads/PS5/ShadowMountPlus/shadowmountplus.elf")

    def answer(running):
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", dict({
            "live_asked": ["shadowmountplus"],
            "have": [{"n": "shadowmountplus.elf", "s": 9, "v": "1.7beta6-fix2", "m": 1,
                      "sha": "ec" * 32, "rv": "1.7beta6-fix2", "vf": "bundle", "ns": "ec" * 32,
                      "by": "boot"}],
            "pm": [{"n": "shadowmountplus", "slot": "shadowmountplus", "f": "shadowmountplus.elf",
                    "layout": 2, "primary": True, "s": 9, "m": 1, "sha": "ec" * 32,
                    "rv": "1.7beta6-fix2", "vf": "known"}]},
            **({"live": ["shadowmountplus.elf"], "live_x": [{"n": "shadowmountplus",
                                                             "pid": 104}]} if running else {})))
    for running in (False, True):
        srv = make_server()
        answer(running)
        calls = []

        def fake_json(ip, path, post=False, timeout=8, _r=running):
            calls.append((path, post))
            if path.startswith("/api/payloads/apply"):
                return 200, {"ok": True, "staged": "/data/pldmgr/payloads/local/shadowmountplus/"
                                                  "shadowmountplus.elf",
                             "restart": "started" if "restart=1" in path else "skipped",
                             "rid": 3 if "restart=1" in path else None, "running": _r,
                             "steps": [{"k": "note", "state": "done"},
                                       {"k": "stage", "state": "done"}]}
            if path.startswith("/api/payloads/restarted"):
                return 200, {"ok": True, "id": 3, "state": "done", "why": "", "msg": ""}
            return 404, None
        h = S._DetachedHandler(srv)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", fake_json)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([smp]))
        stub(P, "local_path", lambda cfg, it: elf)
        stub(P, "known_versions", lambda root=None: {})
        try:
            r = h._payloads_deliver({"id": "shadowmountplus", "platform": "PS5", "console": "ps5",
                                     "tag": "1.7beta7", "sha": esha})
        finally:
            unstub()
        d = r[0] if isinstance(r, tuple) else r
        b5 = srv.fleet.bridges["ps5"]
        ap = [c for c in calls if c[0].startswith("/api/payloads/apply")]
        q = ap[0][0] if ap else ""
        ok(b5.writes and b5.writes[0][0] == "/data/pkg-mutant-shop/payloads/shadowmountplus.elf"
           and len(b5.writes) == 1,
           "%s: the PC writes PB_DIR only, and lets the console stage its slot (B2)"
           % ("running" if running else "stopped"), repr([w[0] for w in b5.writes]))
        ok(ap and ap[0][1] is True and "name=shadowmountplus.elf" in q
           and "pm=shadowmountplus.elf" in q and ("sha=" + esha) in q and "by=pc" in q
           and "stage=1" in q and "tag=1.7beta7" in q and "host=TEST-PC" in q,
           "...then POSTs apply with the sha, the tag, by=pc and the slot's own name", q)
        if running:
            ok("restart=1" in q and any(c[0].startswith("/api/payloads/restarted?id=3")
                                        for c in calls)
               and d.get("outcome") == "running"
               and any(s.get("k") == "restart" and s.get("state") == "done"
                       for s in d.get("steps") or []),
               "...running and allowed: restart=1, the console's worker followed to 'running'",
               repr(d)[:400])
        else:
            ok("restart=0" in q and d.get("outcome") == "staged" and d.get("staged_how") == "idle"
               and not any(c[0].startswith("/api/payloads/restarted") for c in calls),
               "...stopped: staged, never restarted, 'start it from its tile'", repr(d)[:300])


# =================================================================================================
# PASS 2: every fix below and every behaviour the first pass left unpinned has a check of its own,
# each perturbed once (scratchpad perturb2.py) to prove it fails.
# =================================================================================================
class FakePM(object):
    """Payload Manager as the bridge exposes it: what was loaded, nothing running."""
    def __init__(self):
        self.loaded = []

    def load(self, path):
        self.loaded.append(path)
        return True

    def layout(self):
        return 1

    def processes(self):
        return []


class FakeBridge2(FakeBridge):
    """A bridge with a Payload Manager, file sizes it can list and the PC-side restart."""
    def __init__(self, c, plat, apps=None, sizes=None):
        FakeBridge.__init__(self, c, plat, apps)
        self.pm = FakePM()
        self.sizes = dict(sizes or {})
        self.restarts = []

    @property
    def pldmgr(self):
        return self.pm

    def fs_list(self, path, timeout=0):
        out = []
        for p, s in self.sizes.items():
            parent, _, name = p.rpartition("/")
            if parent == path:
                out.append({"name": name, "size": s})
        return out

    def restart_payload(self, stem, path):
        self.restarts.append((stem, path))
        return {"state": "done", "why": "", "msg": ""}


def _elf(name, body=b"\x01" * 300):
    p = os.path.join(_TMP, name)
    with io.open(p, "wb") as f:
        f.write(b"\x7fELF" + body)
    return p


def _doc(r):
    return r[0] if isinstance(r, tuple) else r


FTP5 = {"id": "ftpsrv", "kind": "payload", "platform": "PS5", "file": "ftpsrv-ps5.elf",
        "asset": "ftpsrv", "size": 304, "version": "1.16", "version_from": "release",
        "shape": "elf", "port": 2121, "on_update": "restart", "have": True, "title": "ftpsrv",
        "repo": "a/ftpsrv"}


def t_download_steps_and_extras():
    """D1/C2 step 2: an Update that delivers fetches the item's extras even when its own file was
    already here, says what came down as the row's own steps (sizes included), and downloads
    nothing this PC already proves; without deliver it stays 3.99.4's Update."""
    srv = make_server()
    root = tempfile.mkdtemp(prefix="pms-sx2-")
    app = os.path.join(root, "PPSA99203")
    os.makedirs(app)
    with io.open(os.path.join(app, "eboot.bin"), "wb") as f:
        f.write(b"EBOOT")
    helper = os.path.join(root, "PS5SXHelper.elf")
    with io.open(helper, "wb") as f:
        f.write(b"\x7fELF" + b"\x01" * 100)                 # the OLD helper (vk-285-171's)
    new = b"\x7fELF" + b"\x02" * 2996                      # 3,000 bytes, vk-285-177's
    hdig = hashlib.sha256(new).hexdigest()
    it = {"id": "PPSA99203", "kind": "homebrew", "platform": "PS5", "title": "PS5SX2",
          "title_id": "PPSA99203", "shape": "folder", "repo": "x/ps5sx2", "version": "vk-285-177",
          "version_from": "release", "have": True, "asset": "PS5SX2", "ext": ".zip",
          "extras": [{"asset": "PS5SXHelper", "ext": ".elf"}]}
    rel = {"tag": "vk-285-177", "lane": "api", "assets": [
        {"name": "PS5SX2-vk-285-177.zip", "size": 9, "digest": "sha256:" + "ab" * 32, "url": "a"},
        {"name": "PS5SXHelper.elf", "size": 3000, "digest": "sha256:" + hdig, "url": "b"}]}
    got, kept = [], []

    def fake_dl(cfg, item, a, **kw):
        got.append(a["name"])
        if a["name"] == "PS5SXHelper.elf":
            with io.open(helper, "wb") as f:
                f.write(new)
        return True, "%s downloaded." % a["name"], ""
    stub(P, "live_catalog", catalogue([it]))
    stub(P, "upstream_lanes", lambda item, **kw: (json.loads(json.dumps(rel)), []))
    stub(P, "pick_asset", lambda r, x: next(
        (a for a in r.get("assets") or [] if a["name"].lower().startswith(str(x.get("asset")).lower())
         and a["name"].lower().endswith(str(x.get("ext") or "").lower())), None))
    stub(P, "download_asset", fake_dl)
    stub(P, "local_path", lambda cfg, x: app if x.get("id") == "PPSA99203" else None)
    stub(P, "read_release_note", lambda path: "vk-285-177" if path == app else "")
    stub(P, "remember_version", lambda item, tag, repo, name, root=None: (
        kept.append(((item or {}).get("sha256"), tag, name)) or True))
    h = S._DetachedHandler(srv)
    try:
        d = _doc(h._payloads_update({"id": "PPSA99203", "platform": "PS5", "_job": 1,
                                     "deliver": 1}))
        ex = [s for s in d.get("steps") or [] if s.get("k") == "extras"]
        ok(d.get("skipped") is True and "PS5SX2-vk-285-177.zip" not in got,
           "C2 step 2: a PC copy that proves the release is not downloaded again", repr(got))
        ok(got == ["PS5SXHelper.elf"],
           "C2: an Update that delivers fetches the extras even when the main file was here",
           repr(got))
        ok(ex and ex[0].get("state") == "done" and ex[0].get("msg") == "PS5SXHelper.elf 3,000 B",
           "D1: the row's extras step names each file that came down with its size", repr(ex))
        ok((hdig, "vk-285-177", "PS5SXHelper.elf") in kept,
           "B2: a helper fetched by its release's digest is remembered under that release",
           repr(kept))
        del got[:], kept[:]
        d = _doc(h._payloads_update({"id": "PPSA99203", "platform": "PS5", "_job": 1,
                                     "deliver": 1}))
        ex = [s for s in d.get("steps") or [] if s.get("k") == "extras"]
        ok(not got and ex and ex[0].get("state") == "skipped"
           and (hdig, "vk-285-177", "PS5SXHelper.elf") in kept,
           "...a helper already here by its digest is not fetched, and still names its release",
           repr((got, ex, kept)))
        del got[:]
        stub(S._DetachedHandler, "_open_archive",
             lambda self, ident, plat, **kw: (True, "Opened the app folder", {}))
        d = _doc(h._payloads_update({"id": "PPSA99203", "platform": "PS5", "_job": 1}))
        un = [s for s in d.get("steps") or [] if s.get("k") == "unpack"]
        ok(got == ["PS5SX2-vk-285-177.zip"] and un and un[0].get("state") == "done"
           and not [s for s in d.get("steps") or [] if s.get("k") == "extras"],
           "...without deliver: downloaded and opened (an unpack step), extras left as 3.99.4 did",
           repr((got, d.get("steps"))))
    finally:
        unstub()


def t_jailbreak_press():
    """C1: an Update of the jailbreak layer asks first, with the autoload sentence, queuing
    nothing."""
    kst = {"id": "kstuff", "kind": "payload", "platform": "PS5", "file": "kstuff.elf",
           "asset": "kstuff", "layer": "jailbreak", "title": "kstuff", "repo": "a/kstuff",
           "have": True, "shape": "elf", "version": "v1.10", "version_from": "known"}
    for auto, want in ((True, "It is in Payload Manager's autoload, so the new copy starts at the "
                              "next boot."), (False, "It is not started now.")):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
            "autoload": ["kstuff"] if auto else [],
            "pm": [{"n": "kstuff", "slot": "kstuff", "f": "kstuff.elf", "layout": 2,
                    "primary": True, "s": 1, "m": 1, "sha": "55" * 32, "rv": "v1.10",
                    "vf": "known"}]})
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([kst]))
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_update(
                {"id": "kstuff", "platform": "PS5", "async": 1, "deliver": 1, "console": "ps5"}))
        finally:
            unstub()
        ok(d.get("needs_confirm") and want in str(d.get("message"))
           and not srv.queue.snapshot(),
           "C1: a jailbreak-layer Update (autoload %s) asks first and queues nothing" % auto,
           repr(d)[:300])


def t_row_states_and_retry():
    """D1: a row every console failed reads error; C2: a row done on one console and failed on
    another (partial, playable) is retried for the console that failed only."""
    it = {"id": "smp", "platform": "PS5", "title": "SMP"}
    srv = make_server()
    q = srv.queue
    S.queue_fetch(srv, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "smp", "console": "ps5"}}],
                  targets=["ps5"])
    t = q.tasks[q.order[-1]]
    stub(S._DetachedHandler, "_payloads_update",
         lambda self, body: {"ok": True, "tag": "1.7beta7", "sha256": "cd" * 32, "proven": True})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: {
        "ok": False, "outcome": "failed", "message": "no",
        "steps": [{"k": "deliver", "state": "error"}]})
    try:
        q._run_fetch(t)
    finally:
        unstub()
    ok(t["phb"]["outcome"] == "failed" and t["state"] == "error",
       "D1: a row that every console refused reads failed, in the error state",
       repr((t["phb"].get("outcome"), t.get("state"))))
    srv = make_server()
    q = srv.queue
    S.queue_fetch(srv, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "smp", "console": "ps5"}},
                        {"what": "deliver", "body": {"id": "smp", "console": "ps4"}}],
                  targets=["ps5", "ps4"])
    t = q.tasks[q.order[-1]]

    def peer(p, action, body, timeout=900):
        if body.get("console") == "ps5":
            return {"ok": True, "outcome": "staged", "staged_how": "idle",
                    "steps": [{"k": "deliver", "state": "done"}, {"k": "note", "state": "done"}]}
        return {"ok": False, "outcome": "failed", "message": "no",
                "steps": [{"k": "deliver", "state": "error"}]}
    stub(S._DetachedHandler, "_payloads_update",
         lambda self, body: {"ok": True, "tag": "1.7beta7", "sha256": "cd" * 32, "proven": True})
    stub(P, "ask_peer", peer)
    try:
        q._run_fetch(t)
    finally:
        unstub()
    ok((t["phb"]["outcome"], t["state"]) == ("partial", "playable"),
       "D1: done on one console and not the other is partial, in the playable state",
       repr((t["phb"].get("outcome"), t.get("state"))))
    ok(q.retry(t["id"]) and t["state"] == "queued"
       and [e["body"]["console"] for e in t["fetch"]["then"]] == ["ps4"],
       "C2: a partial row is retried, for the console that failed only",
       repr((t.get("state"), t["fetch"].get("then"))))
    ok(any(s.get("console") == "ps5" and s.get("k") == "deliver" and s.get("state") == "done"
           for s in t["phb"]["steps"]) and "ps5" in (t["phb"].get("per") or {})
       and not any(s.get("console") == "ps4" for s in t["phb"]["steps"]),
       "...keeping what the console that was reached did, and starting the other afresh",
       repr(t["phb"]))


def t_helper_delivery():
    """C2 helper row and B2: a helper not running leaves "start it from Payload Manager", and its
    bytes are recorded under the release THEY came from - never the app's new tag."""
    gdir = tempfile.mkdtemp(prefix="pms-helper-")
    app = os.path.join(gdir, "PPSA99203")
    os.makedirs(app)
    with io.open(os.path.join(app, "eboot.bin"), "wb") as f:
        f.write(b"EBOOT")
    hp = os.path.join(gdir, "PS5SXHelper.elf")
    with io.open(hp, "wb") as f:
        f.write(b"\x7fELF" + b"\x02" * 100)
    hsha = P.sha256(hp)
    P.note_helpers(gdir, ["PS5SXHelper.elf"], "vk-285-171")
    it = {"id": "PPSA99203", "kind": "homebrew", "platform": "PS5", "title": "PS5SX2",
          "title_id": "PPSA99203", "shape": "folder", "extras": [{"asset": "PS5SXHelper",
                                                                  "ext": ".elf"}]}
    for known, want in (({}, None), ({hsha: {"version": "vk-285-171"}}, "vk-285-171")):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"live_asked": ["ps5sxhelper"]})
        applies = []
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
            applies.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped",
                                           "steps": []})))
        stub(P, "local_path", lambda cfg, x: app)
        stub(P, "known_versions", lambda root=None, _k=known: dict(_k))
        try:
            h = S._DetachedHandler(srv)
            cst = P.parse_console_doc(ANSWERS["10.250.0.5"])
            res = {"steps": [], "outcome": "", "next": "", "staged_how": "", "helper": "",
                   "ids": [], "bytes": 0, "message": ""}
            h._pl_deliver_extras(srv.fleet.bridges["ps5"], it, cst, "ps5", "vk-285-177", "PC",
                                 {}, res)
        finally:
            unstub()
        ap = [a for a in applies if a.startswith("/api/payloads/apply")]
        q = ap[0] if ap else ""
        ok(ap and "tag=vk-285-177" not in q and ((("tag=" + want) in q) if want
                                                 else "tag=" not in q),
           "B2: a helper's bytes carry %s, never the app's release tag" % (
               "the release they came from" if want else "no tag when nothing proves one"), q)
        ok(res.get("next") == "start-helper" and res.get("helper") == "PS5SXHelper.elf"
           and any(s.get("k") == "helpers" for s in res["steps"]),
           "...a helper that is not running leaves next start-helper with its file name",
           repr(res)[:300])


def t_pc_busy():
    """A6 pc_busy: a transfer this PC has queued to that console counts, a download row never."""
    srv = make_server()
    h = S._DetachedHandler(srv)
    srv.queue.add({"name": "d", "kind": "fetch", "lane": "fetch", "console": "ps5"})
    srv.queue.add({"name": "c", "kind": "fetch", "lane": "console-fetch", "console": "ps5"})
    ok(h._pl_pc_busy("ps5") is False, "A6: a download row is not a transfer to a console")
    srv.queue.add({"name": "game", "kind": "base", "lane": "install", "console": "ps5"})
    ok(h._pl_pc_busy("ps5") is True and h._pl_pc_busy("ps4") is False,
       "...an install queued to that console is, and only for that console")


def t_csig_held_while_naming():
    """A6 csig: while the console is still naming its files at boot (fp_pending) the update
    signal is held, so a boot does not set off one check per file."""
    srv = make_server()
    h = S._DetachedHandler(srv)
    h.path = "/api/payloads?console=ps5"

    def answer(rv, pending):
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
            "live_asked": ["shadowmountplus"],
            "pm": [{"n": "shadowmountplus", "slot": "shadowmountplus", "f": "shadowmountplus.elf",
                    "layout": 2, "primary": True, "s": 1, "m": 1, "sha": "ec" * 32, "rv": rv,
                    "vf": "known" if rv else ""}]}, fp_pending=pending)
        srv.__dict__.get("_pl_state_cache", {}).clear()
        srv.__dict__.get("_pl_probe_cache", {}).clear()
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([SMP]))
    stub(P, "local_path", lambda cfg, it: None)
    try:
        answer("", 3)
        c1 = _doc(h._payloads_list({})).get("csig")
        answer("1.7beta6-fix2", 2)
        c2 = _doc(h._payloads_list({})).get("csig")
        answer("1.7beta6-fix2", 0)
        c3 = _doc(h._payloads_list({})).get("csig")
    finally:
        unstub()
    ok(c1 and c1 == c2, "A6: csig is held while the console still names its files", (c1, c2))
    ok(c3 and c3 != c1, "...and moves once it has named them", (c1, c3))


def t_downgrade_guards():
    """C1 / G4 T-A1: an older copy over a newer one needs a second press, on the tile verbs and on
    a delivery; downgrade:1 is that press."""
    pkg = os.path.join(_TMP, "IV0000-DOLP00001_00-DOLPHINPS4000000.pkg")
    with io.open(pkg, "wb") as f:
        f.write(b"\x7fCNT" + b"\x01" * 4092)
    dol = {"id": "DOLP00001", "kind": "homebrew", "platform": "PS4", "title_id": "DOLP00001",
           "file": os.path.basename(pkg), "asset": "DolphinPS4", "size": 4096, "version": "04.16",
           "version_from": "", "shape": "pkg", "ext": ".pkg", "port": 0, "app_version": "04.16",
           "have": True, "sha256": P.sha256(pkg), "repo": "x/dolphin", "title": "DolphinPS4",
           "path": "Homebrews/PS4/DolphinPS4/" + os.path.basename(pkg)}
    srv = make_server(apps4=[{"title_id": "DOLP00001", "app_ver": "04.17", "install_status": 0}])
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {
        "apps": ["DOLP00001"], "taken": [{"t": "dolp00001", "v": "v04.17", "ns": "", "by": "pc",
                                          "eboot": "", "m": 1}]})
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([dol]))
    stub(P, "local_path", lambda cfg, it: pkg)
    stub(P, "known_versions", lambda root=None: {})
    seen = []
    try:
        h = S._DetachedHandler(srv)
        h._install = lambda body: seen.append(body) or {"ok": True, "ids": ["job-1"]}
        for what in ("install", "seed"):
            d = _doc(h._payloads_act(what, {"id": "DOLP00001", "platform": "PS4", "console": "ps4",
                                            "force": 1}))
            ok(d.get("needs_confirm") and d.get("downgrade") and "older" in str(d.get("message"))
               and not seen,
               "T-A1: %s of DolphinPS4 04.16 over v04.17 asks for a second press" % what,
               repr(d)[:300])
        d = _doc(h._payloads_act("install", {"id": "DOLP00001", "platform": "PS4",
                                             "console": "ps4", "force": 1, "downgrade": 1}))
        ok(seen and d.get("ok"), "...and downgrade:1 installs it", repr(d)[:300])
        del seen[:]
        d = _doc(h._payloads_deliver({"id": "DOLP00001", "platform": "PS4", "console": "ps4",
                                      "tag": "v04.16"}))
        ok(d.get("needs_confirm") and d.get("downgrade") and not seen,
           "C1: a delivery of a tag older than the console's asks first and installs nothing",
           repr(d)[:300])
    finally:
        unstub()


def t_run_and_send():
    """C1 / B2 / C7: Run of a running payload starts nothing; Send and Run on an older console,
    and on a 3.99.5 one for a stem nobody checked, deliver the bytes WITH their record and start
    them through Payload Manager or the console's own copy - never 3.99.4's unrecorded send and
    never GoldHEN's loader for a third-party payload."""
    elf = _elf("ftpsrv-ps5.elf")
    ftp = dict(FTP5, size=os.path.getsize(elf))
    called = []
    for legacy in (False, True):
        srv = make_server()
        ANSWERS.clear()
        st = {"live": ["ftpsrv.elf"], "have": [{"n": "ftpsrv.elf", "s": 9, "v": ""}]}
        if legacy:
            ANSWERS["10.250.0.5"] = {"ok": True, "on_console": True, "platform": "PS5",
                                     "console": "cid5", "shop_version": "3.99.4", "state": st}
        else:
            ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", dict(
                st, live_x=[{"n": "ftpsrv", "pid": 7}], live_asked=["ftpsrv"]))
        stub(P, "console_state", fake_console_state)
        stub(P, "live_catalog", catalogue([ftp]))
        stub(P, "local_path", lambda cfg, it: elf)
        stub(P, "send_ps5", lambda *a, **k: called.append("send_ps5") or (True, "x"))
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_act(
                "run", {"id": "ftpsrv", "platform": "PS5", "console": "ps5"}))
        finally:
            unstub()
        ok(d.get("ok") and d.get("already_running") and not srv.fleet.bridges["ps5"].writes
           and not called,
           "C1: Run of a running payload starts nothing (%s console)" % (
               "3.99.4" if legacy else "3.99.5"), repr(d)[:200])
    # AN OLDER PS5, STOPPED: the slot, PB_DIR and the note, then Payload Manager.
    srv = make_server()
    b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = {"ok": True, "on_console": True, "platform": "PS5", "console": "cid5",
                             "shop_version": "3.99.4",
                             "state": {"live": [], "have": [{"n": "ftpsrv.elf", "s": 9, "v": ""}]}}
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([ftp]))
    stub(P, "local_path", lambda cfg, it: elf)
    stub(P, "send_ps5", lambda *a, **k: called.append("send_ps5") or (True, "x"))
    stub(P, "send_ps4", lambda *a, **k: called.append("send_ps4") or (True, "x"))
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act(
            "send", {"id": "ftpsrv", "platform": "PS5", "console": "ps5"}))
    finally:
        unstub()
    w = [x[0] for x in b5.writes]
    slot = P.ps5_payload_dest(ftp)
    ok(d.get("ok") and slot in w and "/data/pkg-mutant-shop/payloads/ftpsrv.elf" in w
       and "/data/pkg-mutant-shop/payloads/.ftpsrv.ver" in w and b5.pm.loaded == [slot]
       and not called,
       "B2/C7: Send to an older PS5 writes the slot, PB_DIR and the note, then Payload Manager "
       "loads the slot", repr((d, w, b5.pm.loaded, called))[:400])
    # ...RUN OF A COPY IT HOLDS AT A LENGTH THAT VOUCHES FOR IT: nothing written, still started.
    srv = make_server()
    sz = os.path.getsize(elf)
    b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5", sizes={
        slot: sz, "/data/pkg-mutant-shop/payloads/ftpsrv.elf": sz})
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([ftp]))
    stub(P, "local_path", lambda cfg, it: elf)
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act(
            "run", {"id": "ftpsrv", "platform": "PS5", "console": "ps5"}))
    finally:
        unstub()
    ok(d.get("ok") and not b5.writes and b5.pm.loaded == [slot],
       "...a Run of the copy it already holds writes nothing and starts it",
       repr((d, b5.writes, b5.pm.loaded))[:300])
    # ...RUNNING, AND THE UPDATE DECISION SAYS RESTART: this PC restarts it (C3.3, C7).
    srv = make_server()
    b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
    ANSWERS["10.250.0.5"] = {"ok": True, "on_console": True, "platform": "PS5", "console": "cid5",
                             "shop_version": "3.99.4",
                             "state": {"live": ["ftpsrv.elf"],
                                       "have": [{"n": "ftpsrv.elf", "s": 9, "v": ""}]}}
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([ftp]))
    stub(P, "local_path", lambda cfg, it: elf)
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act(
            "send", {"id": "ftpsrv", "platform": "PS5", "console": "ps5"}))
    finally:
        unstub()
    ok(d.get("restarted") and b5.restarts == [("ftpsrv", slot)] and not b5.pm.loaded,
       "...a Send to a running payload on an older PS5 restarts it from this PC, never a second "
       "instance", repr((d, b5.restarts, b5.pm.loaded))[:300])
    # AN OLDER PS4: GoldHEN's copy, PB_DIR and the note, then the console starts its own copy.
    p4 = _elf("ps4mount-ps4.elf")
    pm4 = {"id": "ps4mount-ps4", "kind": "payload", "platform": "PS4", "file": "ps4mount-ps4.elf",
           "asset": "ps4mount", "size": os.path.getsize(p4), "version": "v0.6.1",
           "version_from": "release", "shape": "elf", "port": 8770, "on_update": "restart",
           "have": True, "title": "PS4Mount", "repo": "a/ps4mount"}
    srv = make_server()
    b4 = srv.fleet.bridges["ps4"]
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = {"ok": True, "on_console": True, "platform": "PS4", "console": "cid4",
                             "shop_version": "3.99.4", "state": {"live": [], "have": []}}
    loads = []
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([pm4]))
    stub(P, "local_path", lambda cfg, it: p4)
    stub(P, "console_load", lambda b, item, timeout=60: loads.append(item.get("file")) or True)
    stub(P, "send_ps4", lambda *a, **k: called.append("send_ps4") or (True, "x"))
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act(
            "send", {"id": "ps4mount-ps4", "platform": "PS4", "console": "ps4"}))
    finally:
        unstub()
    w = [x[0] for x in b4.writes]
    ok(d.get("ok") and "/data/payloads/ps4mount-ps4.elf" in w
       and "/data/pkg-mutant-shop/payloads/ps4mount.elf" in w
       and "/data/pkg-mutant-shop/payloads/.ps4mount.ver" in w and loads == ["ps4mount.elf"]
       and not called,
       "B2: Send to an older PS4 writes GoldHEN's copy, PB_DIR and the note, and the console "
       "starts its own copy - nothing goes to :9090", repr((d, w, loads, called))[:400])
    # A 3.99.5 PS5 THAT DID NOT CHECK THE STEM (running unknown): deployed through apply, started.
    srv = make_server()
    b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"live_asked": []})
    applies = []
    stub(P, "console_state", fake_console_state)
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
        applies.append(path) or (200, {"ok": True, "staged": "/data/pldmgr/payloads/local/ftpsrv/"
                                                            "ftpsrv-ps5.elf",
                                       "restart": "skipped", "steps": []})))
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([ftp]))
    stub(P, "local_path", lambda cfg, it: elf)
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act(
            "send", {"id": "ftpsrv", "platform": "PS5", "console": "ps5"}))
    finally:
        unstub()
    ok(d.get("ok") and any(a.startswith("/api/payloads/apply") for a in applies)
       and b5.pm.loaded == ["/data/pldmgr/payloads/local/ftpsrv/ftpsrv-ps5.elf"] and not called,
       "...and a 3.99.5 PS5 that never checked the stem is deployed through apply and started "
       "from what it staged", repr((d, applies, b5.pm.loaded, called))[:400])


def t_restart_press():
    """C3.2: the Restart press is refused, saying why and contacting nothing, for a PS4, a
    running game, OmniPad and a stopped payload; ours' hand-over posts the copy ours_source chose
    and never an older build than the one answering."""
    calls = []
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: calls.append(path) or (200, {}))
    stub(P, "console_record", lambda *a, **k: True)
    try:
        for plat, item, live, game, why in (
                ("PS4", dict(SMP, id="ps4mount-ps4", platform="PS4", file="ps4mount-ps4.elf",
                             port=8770, game_guard=True, same_size=False), True, "",
                 "ps4-cannot-stop"),
                ("PS5", dict(SMP), True, "PPSA01234", "game-running"),
                ("PS5", dict(SMP, id="omnipad-ps5", file="OmniPad-PS5.elf", on_update="manual",
                             game_guard=False, port=8095), True, "", "manual"),
                ("PS5", dict(SMP), False, "", "not-running")):
            srv = make_server()
            cid, ip = ("cid4", "10.250.0.4") if plat == "PS4" else ("cid5", "10.250.0.5")
            stem = P.item_stem(item)
            st = {"live_asked": [stem]}
            top = {}
            if plat == "PS4":
                top = {"live_ports": [8770] if live else [], "live_ports_asked": [8770]}
            elif live:
                st.update(live=[stem + ".elf"], live_x=[{"n": stem, "pid": 5}])
            ANSWERS.clear()
            ANSWERS[ip] = api2_answer(plat, cid, st, game=game, **top)
            stub(P, "console_state", fake_console_state)
            stub(P, "live_catalog", catalogue([item]))
            del calls[:]
            d = _doc(S._DetachedHandler(srv)._payloads_restart(
                {"id": item["id"], "platform": plat, "console": plat.lower(), "confirm": 1}))
            ok(d.get("ok") is False and d.get("why") == why and not calls and d.get("message"),
               "C3.2: the Restart press is refused for %s (%s), and nothing is sent"
               % (item["id"], why), repr(d)[:300] + " calls=%r" % calls)
    finally:
        unstub()
    newer, older = _elf("bundled-PKG-MUTANT-SHOP-PS4.elf"), _elf("folder-PKG-MUTANT-SHOP-PS4.elf")
    ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS4", "ours": True,
            "file": "PKG-MUTANT-SHOP-PS4.elf", "title": "PKG MUTANT SHOP", "have": True}
    for src, v, want in ((newer, "3.99.6", "posted"), (older, "3.99.4", "refused")):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {}, shop_version="3.99.5")
        posted = []
        stub(P, "console_state", fake_console_state)
        stub(P, "live_catalog", catalogue([ours]))
        stub(P, "ours_source", lambda cfg, it, _s=src, _v=v: (_s, _v))
        stub(P, "local_path", lambda cfg, it: older)
        stub(P, "send_ps4", lambda ip, cfg, it, log=None, **kw: (
            posted.append(kw.get("src") or P.local_path(cfg, it)) or (True, "ok")))
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_restart(
                {"id": "pkg-mutant-shop", "platform": "PS4", "console": "ps4", "confirm": 1}))
        finally:
            unstub()
        if want == "posted":
            ok(posted == [newer] and d.get("ok"),
               "X1: ours' hand-over on a PS4 posts the copy ours_source chose", repr(posted))
        else:
            ok(not posted and d.get("ok") is False and d.get("why") == "older-than-console",
               "...and never an older build than the one answering", repr((d, posted))[:300])


def t_signals_e3():
    """E3: only a moved payloads_sig drops THAT console's cached answer and bumps pl_gen - and the
    game library's signal is never touched."""
    srv = make_server()
    srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, {"x": 1}),
                           "PS4|10.250.0.4": (time.time(), None, None, None, {"y": 1})}
    con = {"console_id": "cid5", "ip": "10.250.0.5", "name": "PS5"}
    g0 = srv.pl_gen
    a = S.note_payloads_change(srv.fleet, {"payloads_sig": "aaaa"}, con)
    b = S.note_payloads_change(srv.fleet, {"payloads_sig": "aaaa"}, con)
    c = S.note_payloads_change(srv.fleet, {"payloads_sig": "bbbb"}, con)
    ok(not a and not b and c and "PS5|10.250.0.5" not in srv._pl_state_cache
       and "PS4|10.250.0.4" in srv._pl_state_cache and srv.pl_gen == g0 + 1
       and srv.library.gen == 0,
       "E3: a moved payloads_sig drops that console's answer and bumps pl_gen, nothing else",
       repr((a, b, c, list(srv._pl_state_cache), srv.pl_gen)))


def t_teach():
    """A9: the names this PC knows for bytes a console reported unnamed - slots and a folder
    app's eboot.bin - are posted in the background; one the console did not take is posted again
    after the back-off, and one it took never again."""
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
        "pm": [{"n": "ps4mount", "slot": "ps4mount", "f": "ps4mount.elf", "layout": 2,
                "primary": True, "s": 1, "m": 1, "sha": "23" * 32, "rv": "", "vf": ""}],
        "apps": ["PPSA99203"],
        "apps_fp": [{"t": "PPSA99203", "s": 5, "m": 1, "sha": "e1" * 32, "rv": "",
                     "root": "/mnt/ext1/homebrew"}]})
    known = {"23" * 32: {"version": "v0.5.1"}, "e1" * 32: {"version": "vk-285-171"}}
    cst = P.parse_console_doc(ANSWERS["10.250.0.5"])
    stub(P, "known_versions", lambda root=None: dict(known))
    try:
        pairs = sorted(P.teach_pairs(cst))
    finally:
        unstub()
    ok(("e1" * 32, "vk-285-171", "PPSA99203/eboot.bin") in pairs
       and ("23" * 32, "v0.5.1", "ps4mount.elf") in pairs,
       "A9: teach_pairs names an unnamed slot and an unnamed folder app's eboot.bin", repr(pairs))
    posts, answers = [], [False, False]
    stub(P, "console_state", fake_console_state)
    stub(P, "known_versions", lambda root=None: dict(known))
    stub(P, "live_catalog", catalogue([]))
    stub(P, "console_record", lambda ip, **kw: posts.append(kw.get("name")) or (
        answers.pop(0) if answers else True))
    h = S._DetachedHandler(srv)
    b = srv.fleet.bridges["ps5"]

    def read(n):
        h._pl_cst(b, force=True, plat="PS5")
        end = time.time() + 3
        while len(posts) < n and time.time() < end:
            time.sleep(0.02)
        time.sleep(0.1)
    try:
        h._PL_TEACH_RETRY_S = 3600.0
        read(2)
        ok(len(posts) == 2 and "PPSA99203/eboot.bin" in posts,
           "...each one is posted to the console", repr(posts))
        read(2)
        ok(len(posts) == 2, "...a refusal is not posted again on every read", repr(posts))
        h._PL_TEACH_RETRY_S = 0.0
        read(4)
        ok(len(posts) == 4, "...it is posted again once the back-off has passed", repr(posts))
        read(4)
        ok(len(posts) == 4, "...and a name the console took is never posted again", repr(posts))
    finally:
        unstub()


def t_sweep_max_age():
    """E6: the Updates sweep reads release answers an hour old at most with a token, two without,
    and a forced Check forces."""
    got = []
    srv = make_server()
    stub(P, "live_catalog", catalogue([SMP]))
    stub(P, "sweep_upstreams", lambda its, **kw: got.append(dict(kw)) or [{"error": "x"}
                                                                            for _ in its])
    try:
        h = S._DetachedHandler(srv)
        for tok in ("tok", ""):
            stub(P, "gh_token", lambda cfg, _t=tok: _t)
            h._payloads_updates({})
        h._payloads_updates({"force": ["1"]})
    finally:
        unstub()
    ok([g.get("max_age") for g in got] == [3600, 7200, None] and got[2].get("force") is True,
       "E6: max_age 3600 with a token, 7200 without, none on a forced Check",
       repr([(g.get("max_age"), g.get("force")) for g in got]))


def t_note_carries_eboot():
    """B1/B2: the TAKEN note a verdict writes names the archive's sha AND the folder app's eboot."""
    b = FakeBridge({"ip": "10.250.0.5", "name": "PS5", "id": "ps5"}, "PS5")
    okn = P.note_taken_on_console(b, {"title_id": "PPSA99203"}, "vk-285-177", log=lambda m: None,
                                  sha="ab" * 32, by="pc", host="TEST-PC", eboot="cd" * 32)
    text = b.writes[-1][1].decode("utf-8") if b.writes else ""
    n = P.parse_note(text)
    ok(okn and n.get("tag") == "vk-285-177" and n.get("sha") == "ab" * 32
       and n.get("eboot") == "cd" * 32 and n.get("by") == "pc",
       "B2: a folder app's TAKEN note carries its eboot.bin's sha", repr(text))


def t_deploy_skips_named_bytes():
    """C2 / B2: the PB_DIR copy is not written again when the console already names those very
    bytes there - apply alone records and stages them."""
    elf = _elf("shadowmountplus-x.elf", b"\x07" * 400)
    fsha = P.sha256(elf)
    srv = make_server()
    b5 = srv.fleet.bridges["ps5"]
    cst = P.parse_console_doc(api2_answer("PS5", "cid5", {
        "have": [{"n": "shadowmountplus.elf", "s": 404, "v": "1.7beta7", "m": 1, "sha": fsha,
                  "rv": "1.7beta7", "vf": "journal", "ns": fsha, "by": "pc"}]}))
    calls = []
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
        calls.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped",
                                     "steps": [{"k": "note", "state": "done"}]})))
    try:
        r = P.deploy_payload(b5, CFG, dict(SMP), cst, tag="1.7beta7", host="TEST-PC", src=elf,
                             stem="shadowmountplus")
    finally:
        unstub()
    ok(r.get("ok") and not b5.writes and r.get("bytes") == 0
       and any(c.startswith("/api/payloads/apply") and ("sha=" + fsha) in c for c in calls),
       "C2: bytes the console already names in PB_DIR are not sent again; apply still records "
       "them", repr((r, b5.writes, calls))[:300])


class _Resp(object):
    def __init__(self, body):
        self.b = body.encode("utf-8")

    def read(self):
        return self.b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def t_console_state_sig():
    """E5: console_state asks again with ?sig= and an unchanged answer is the earlier parse; a
    different question, and a 3.99.4 console, are never answered from that memo."""
    urls = []
    doc = api2_answer("PS5", "cidX", {"live": ["shadowmountplus.elf"],
                                      "live_x": [{"n": "shadowmountplus", "pid": 9}],
                                      "live_asked": ["shadowmountplus"]})
    st = {"unchanged": False}

    def fake_open(url, timeout=0):
        u = url if isinstance(url, str) else url.full_url
        urls.append(u)
        if st["unchanged"]:
            return _Resp(json.dumps({"ok": True, "api": 2, "sig": doc["sig"], "usig": "u",
                                     "unchanged": True}))
        return _Resp(json.dumps(doc))
    stub(P.urllib.request, "urlopen", fake_open)
    try:
        ip = "10.250.9.%d" % (int(time.time() * 1000) % 200 + 20)
        a = P.console_state(ip, stems="shadowmountplus,ftpsrv")
        ok(a and "sig=" not in urls[-1] and "stems=shadowmountplus,ftpsrv" in urls[-1],
           "E5: the first ask carries ?stems= and no ?sig=", urls[-1:])
        st["unchanged"] = True
        b = P.console_state(ip, stems="shadowmountplus,ftpsrv")
        ok(("sig=" + doc["sig"]) in urls[-1] and b and b.get("live_x") == a.get("live_x"),
           "...the next sends ?sig= and an unchanged answer is the earlier parse", urls[-1:])
        P.console_state(ip, stems="other")
        ok("sig=" not in urls[-1], "...another question is never answered from that memo",
           urls[-1:])
        old = dict(doc)
        old.pop("api")
        old.pop("sig")
        st["unchanged"] = False
        stub(P.urllib.request, "urlopen", lambda url, timeout=0: (
            urls.append(url if isinstance(url, str) else url.full_url) or _Resp(json.dumps(old))))
        P.console_state(ip + "1")
        P.console_state(ip + "1")
        ok("sig=" not in urls[-1], "...and a 3.99.4 console is never sent ?sig=", urls[-1:])
    finally:
        unstub()


def t_never_answered_is_cached():
    """A6/E4: a console that never answered is asked once per four seconds, not on every read -
    and its rows claim nothing."""
    srv = make_server()
    asked = []
    stub(P, "console_state", lambda ip, timeout=6.0, **kw: asked.append(ip) or None)
    stub(P, "live_catalog", catalogue([SMP]))
    stub(P, "local_path", lambda cfg, it: None)
    stub(P, "live_ports", lambda ip, ports, timeout=0.9: set())     # (nothing is probed here)
    try:
        h = S._DetachedHandler(srv)
        b = srv.fleet.bridges["ps5"]
        for _ in range(3):
            h._pl_cst(b, plat="PS5")
        ok(len(asked) == 1, "A6: a console that never answered is not asked again within 4 s",
           "asked %d times" % len(asked))
        del asked[:]
        srv._pl_state_cache.clear()
        h.path = "/api/payloads?console=ps5"
        h._payloads_list({})
        d = _doc(h._payloads_list({}))
        con = (d.get("items") or [{}])[0].get("con") or {}
        ok(len(asked) == 1 and d.get("console_answered") is False and con.get("answered") is False
           and con.get("held") is None,
           "...two panel reads ask it once, and its con block claims nothing (E4)",
           repr((len(asked), {k: con.get(k) for k in ("answered", "held")})))
    finally:
        unstub()


def t_updates_pending_uses_pc_busy():
    """A7.0: the Updates row's pending is computed with this PC's own pc_busy, as the tile's is."""
    srv = make_server()
    ftp = dict(FTP5, sha256="11" * 32)
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
        "live": ["ftpsrv.elf"], "live_x": [{"n": "ftpsrv", "pid": 7}], "live_asked": ["ftpsrv"],
        "pm": [{"n": "ftpsrv", "slot": "ftpsrv", "f": "ftpsrv.elf", "layout": 2, "primary": True,
                "s": 1, "m": 1, "sha": "22" * 32, "rv": "1.17", "vf": "journal"}],
        "ran": [{"n": "ftpsrv", "sha": "33" * 32, "rv": "1.16", "path": "/x", "at": 1,
                 "boot": 1792888611, "up": 1, "now": True, "by": "autoload"}]})
    srv.queue.add({"name": "game", "kind": "base", "lane": "install", "console": "ps5"})
    rel = {"tag": "1.17", "lane": "api", "assets": [{"name": "ftpsrv.elf", "size": 1,
                                                     "digest": "sha256:" + "22" * 32}]}
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([ftp]))
    stub(P, "local_path", lambda cfg, it: None)
    stub(P, "sweep_upstreams", lambda its, **kw: [dict(rel) for _ in its])
    stub(P, "gh_token", lambda cfg: "")
    try:
        h = S._DetachedHandler(srv)
        h.path = "/api/payloads?console=ps5"
        lp = ((_doc(h._payloads_list({})).get("items") or [{}])[0].get("con") or {}).get("pending")
        up = ((_doc(h._payloads_updates({"console": ["ps5"]})).get("items") or [{}])[0]
              ).get("pending")
    finally:
        unstub()
    ok((lp or {}).get("why") == "transfer-running" and (up or {}).get("why") == "transfer-running",
       "A7.0: the tile and the Updates row say the same pending while this PC pushes to it",
       repr((lp, up)))


def t_silent_console_old_keys():
    """A6/C7: a console that went silent - the 3.99.4 keys `live` and `installed` say unknown, its
    last good answer stays in `con` for 3.99.5 pages."""
    srv = make_server()
    pkg = dict(RARCH, platform="PS5", title_id="PPSA00001", id="PPSA00001")
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
        "live": ["shadowmountplus.elf"], "live_x": [{"n": "shadowmountplus", "pid": 104}],
        "live_asked": ["shadowmountplus"], "apps": ["PPSA00001"]})
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([SMP, pkg]))
    stub(P, "local_path", lambda cfg, it: None)
    try:
        h = S._DetachedHandler(srv)
        h.path = "/api/payloads?console=ps5"
        d1 = _doc(h._payloads_list({}))
        ANSWERS.clear()
        srv._pl_state_cache.clear()
        srv._pl_probe_cache.clear()
        d2 = _doc(h._payloads_list({}))
    finally:
        unstub()
    r1 = dict((r["id"], r) for r in d1.get("items") or [])
    r2 = dict((r["id"], r) for r in d2.get("items") or [])
    ok(r1["shadowmountplus"].get("live") is True and r1["PPSA00001"].get("installed") is True,
       "(the console answering: live and installed are its own)", repr(r1)[:200])
    ok(d2.get("console_answered") is False and r2["shadowmountplus"].get("live") is None
       and r2["PPSA00001"].get("installed") is None
       and (r2["shadowmountplus"].get("con") or {}).get("running") is True,
       "C7: a silent console's old keys say unknown; its last good answer stays in con",
       repr({k: (r2[k].get("live"), r2[k].get("installed")) for k in r2}))


def t_ours_staged_how():
    """D1: ours delivered into a slot that is in Payload Manager's autoload starts at the next boot;
    otherwise its tile's Restart starts it."""
    elf = _elf("PKG-MUTANT-SHOP.elf")
    ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True,
            "file": "PKG-MUTANT-SHOP.elf", "title": "PKG MUTANT SHOP", "have": True,
            "version": "3.99.6", "version_from": "file"}
    for auto, want in ((True, "boot"), (False, "idle")):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
            "autoload": ["pkg-mutant-shop"] if auto else [],
            "pm": [{"n": "pkg-mutant-shop", "slot": "pkg-mutant-shop", "f": "PKG-MUTANT-SHOP.elf",
                    "layout": 2, "primary": True, "s": 1, "m": 1, "sha": "44" * 32,
                    "rv": "3.99.5", "vf": "embedded"}]})
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([ours]))
        stub(P, "ours_source", lambda cfg, it: (elf, "3.99.6"))
        stub(P, "ours_version", lambda p: "3.99.6")
        stub(S._DetachedHandler, "_place_ours",
             lambda self, it, **kw: " Put on ps5 where the payload manager will find it.")
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_deliver(
                {"id": "pkg-mutant-shop", "platform": "PS5", "console": "ps5"}))
        finally:
            unstub()
        ok(d.get("outcome") == "staged" and d.get("staged_how") == want
           and d.get("next") == "restart",
           "D1: ours staged %s autoload reads staged_how %s" % ("into" if auto else "outside",
                                                                want), repr(d)[:300])


def t_press_ids():
    """E1: an Update or Get press answers which console it was for, both ways."""
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {})
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([SMP]))
    stub(P, "local_path", lambda cfg, it: None)
    try:
        h = S._DetachedHandler(srv)
        for fn in (h._payloads_update, h._payloads_get):
            d = _doc(fn({"id": "shadowmountplus", "platform": "PS5", "async": 1, "deliver": 1,
                         "console": "cid5"}))
            ok(d.get("console") == "ps5" and d.get("console_id") == "cid5",
               "E1: %s's press answer names the console both ways" % fn.__name__, repr(d)[:300])
        d = _doc(h._payloads_update({"id": "shadowmountplus", "platform": "PS5", "async": 1,
                                     "console": "all"}))
        ok(d.get("console") == "all", "...and a press for every console says so", repr(d)[:200])
    finally:
        unstub()


def t_pc_ahead_behind_shape():
    """A7.4: a package number does not rank against a tag that only adds a build count to it
    (RArch); every other number still ranks, so the downgrade guard still asks."""
    it4 = {"kind": "homebrew", "platform": "PS4", "title_id": "X"}
    pc = lambda v: {"held": True, "version": v, "version_from": ""}        # noqa: E731
    con = lambda v: {"version": v, "version_from": "taken"}                 # noqa: E731
    ok(P.pc_ahead_behind(it4, con("rarch-v1.22.2-14"), pc("1.22.2")) ==
       {"pc_ahead": False, "pc_behind": False},
       "RArch's APP_VER 1.22.2 is not ranked against rarch-v1.22.2-14")
    ok(P.pc_ahead_behind(it4, con("v1.12.1"), pc("01.12"))["pc_behind"] is True,
       "...but 01.12 against v1.12.1 is this PC behind, so the downgrade guard asks")
    ok(P.pc_ahead_behind(it4, con("v04.17"), pc("04.16"))["pc_behind"] is True,
       "...and DolphinPS4's 04.16 against v04.17 is behind (T-A1)")


def t_restart_left_out_is_a_step():
    """D1 / G4 T-C1: a running payload that is only staged has a restart step that says why it
    was left - a game running here - and the row says what is left to do."""
    elf = _elf("shadowmountplus.elf", b"\x01" * 2000)
    esha = P.sha256(elf)
    smp = dict(SMP, sha256=esha)
    run = {"live": ["shadowmountplus.elf"], "live_x": [{"n": "shadowmountplus", "pid": 104}],
           "live_asked": ["shadowmountplus"]}
    for current in (False, True):
        srv = make_server()
        ANSWERS.clear()
        sha = esha if current else "ec" * 32
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", dict(run, **{
            "have": [{"n": "shadowmountplus.elf", "s": 9, "m": 1, "sha": sha, "rv": "",
                      "vf": "", "ns": sha, "by": "pc"}],
            "pm": [{"n": "shadowmountplus", "slot": "shadowmountplus", "f": "shadowmountplus.elf",
                    "layout": 2, "primary": True, "s": 9, "m": 1, "sha": sha, "rv": "",
                    "vf": ""}],
            "ran": [{"n": "shadowmountplus", "sha": "bb" * 32, "rv": "1.7beta6-fix2", "path": "/x",
                     "at": 1, "boot": 1792888611, "up": 1, "now": True, "by": "autoload"}]}),
            game="PPSA01234")
        calls = []
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
            calls.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped",
                                         "steps": [{"k": "note", "state": "done"}]})))
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([smp]))
        stub(P, "local_path", lambda cfg, it: elf)
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_deliver(
                {"id": "shadowmountplus", "platform": "PS5", "console": "ps5", "tag": "1.7beta7",
                 "sha": esha}))
        finally:
            unstub()
        rs = [s for s in d.get("steps") or [] if s.get("k") == "restart"]
        ok(rs and rs[0].get("state") == "skipped" and rs[0].get("why") == "game-running"
           and d.get("next") == "after-game" and d.get("outcome") == "staged"
           and not any("restart=1" in c for c in calls),
           "T-C1: %s, a game running: the restart step is skipped, saying why, and the row says "
           "close the game first" % ("already holding the release" if current else "delivered"),
           repr(d)[:400])


def t_record_step_at_the_verdict():
    """D1: a folder app's delivery is a copy step handed to the mount lane, its "Record the
    version" step waits for the install's verdict, then reads done - or skipped when that install
    did not finish; the item's needs are said; the lane's start and verdict are logged."""
    root = tempfile.mkdtemp(prefix="pms-folder-")
    app = os.path.join(root, "FAKE77031")
    os.makedirs(app)
    with io.open(os.path.join(app, "eboot.bin"), "wb") as f:
        f.write(b"EBOOT")
    it = {"id": "FAKE77031", "kind": "homebrew", "platform": "PS5", "title": "Playden",
          "title_id": "FAKE77031", "shape": "folder", "version": "v0.7.0",
          "version_from": "release", "have": True, "size": 5,
          "needs": "needs kstuff, ShadowMountPlus and the ELF loader running",
          "console_lines": [{"file": "/data/x.txt", "line": "FAKE77031"}]}
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {})
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([it]))
    stub(P, "local_path", lambda cfg, x: app)
    stub(P, "ensure_console_lines", lambda b, x, log=None, **kw: (True, "Added its line.", 1))
    h = S._DetachedHandler(srv)
    h._payloads_act = lambda what, body: ({"ok": True, "ids": ["job-9"]}, 200)
    h._space_refusal = lambda body, targets: None
    out = io.StringIO()
    _so = sys.stdout
    try:
        sys.stdout = out
        d = _doc(h._payloads_deliver({"id": "FAKE77031", "platform": "PS5", "console": "ps5",
                                      "tag": "v0.7.0"}))
    finally:
        sys.stdout = _so
        unstub()
    st = d.get("steps") or []
    ok(st and st[0].get("k") == "deliver" and st[0].get("child") == "job-9"
       and any(s.get("k") == "lines" for s in st)
       and st[-1].get("k") == "note" and st[-1].get("state") == "todo",
       "D1: a folder app's delivery is a copy handed to the mount lane; what goes with it next; "
       "the record last, waiting", repr(st))
    ok("It needs kstuff, ShadowMountPlus and the ELF loader running." in str(d.get("message")),
       "...and the delivery says what has to be running for it to work", d.get("message"))
    ok(d.get("needs") == "It needs kstuff, ShadowMountPlus and the ELF loader running.",
       "...and hands that sentence on by itself, for the download row's own words (D1)",
       d.get("needs"))
    ok("Playden v0.7.0 -> ps5: handed to the mount lane (job-9)" in out.getvalue(),
       "C2: the mount lane's start is logged", out.getvalue()[-300:])
    # THE ROW, THE VERDICT AND THE NOTE.
    q = srv.queue
    S.queue_fetch(srv, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "FAKE77031", "console": "ps5"}}],
                  targets=["ps5"])
    t = q.tasks[q.order[-1]]
    stub(S._DetachedHandler, "_payloads_update",
         lambda self, body: {"ok": True, "tag": "v0.7.0", "sha256": "ab" * 32, "proven": True})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: dict(d, ids=["job-9"]))
    try:
        q._run_fetch(t)
    finally:
        unstub()
    srv._pl_child_facts["job-9"] = {"tid": "FAKE77031", "plat": "PS5", "console": "ps5",
                                    "tag": "v0.7.0", "sha": "ab" * 32, "eboot": "cd" * 32,
                                    "by": "pc", "title": "Playden"}
    stub(P, "note_taken_on_console", lambda b, x, tag, **kw: True)
    stub(P, "live_catalog", catalogue([it]))
    out = io.StringIO()
    try:
        sys.stdout = out
        q._finished_installing({"id": "job-9", "console": "ps5", "title_id": "FAKE77031"})
        end = time.time() + 3
        while time.time() < end and not any(
                s.get("k") == "note" and s.get("state") == "done" for s in t["phb"]["steps"]):
            time.sleep(0.02)
    finally:
        sys.stdout = _so
        unstub()
    notes = [s for s in t["phb"]["steps"] if s.get("k") == "note"]
    ok(notes and notes[0].get("state") == "done",
       "D1: the record step reads done once the install's verdict wrote the note", repr(notes))
    _cp = [s for s in t["phb"]["steps"] if s.get("child") == "job-9"]
    ok(_cp and _cp[0].get("state") == "done" and t["phb"].get("outcome") == "installed"
       and (t["phb"].get("per") or {}).get("ps5", {}).get("outcome") in ("installed", None),
       "D1: ...and the copy step itself reads done and the row says installed, in the data - not "
       "only on a page that can still see the install row (found live: PSFlyCast stayed 'queued')",
       repr((_cp, t["phb"].get("outcome"), t["phb"].get("per"))))
    ok("Playden v0.7.0 -> ps5: installed (job-9)" in out.getvalue(),
       "C2: ...and the lane's verdict is logged", out.getvalue()[-300:])
    # AN INSTALL THAT ENDED WITHOUT INSTALLING: the record step reads skipped on /api/queue.
    for s in t["phb"]["steps"]:
        if s.get("k") == "note":
            s["state"] = "todo"
    q.add({"name": "Playden", "kind": "backup", "lane": "mount", "console": "ps5"})
    child = q.tasks[q.order[-1]]
    child["state"] = "error"
    for s in t["phb"]["steps"]:
        if s.get("child"):
            s["child"] = child["id"]
    rows = S._phb_settle_notes(q.snapshot())
    row = next(r for r in rows if r.get("id") == t["id"])
    ok([s.get("state") for s in row["phb"]["steps"] if s.get("k") == "note"] == ["skipped"]
       and [s.get("state") for s in t["phb"]["steps"] if s.get("k") == "note"] == ["todo"],
       "...one whose install ended without installing reads skipped (on what /api/queue shows)",
       repr(row["phb"]["steps"]))
    # ...and a copy step still waiting on that install row reads how it ended: error, or skipped
    # for a canceled one (snapshot only, as the note)
    for _cs, _want in (("error", "error"), ("canceled", "skipped")):
        child["state"] = _cs
        for s in t["phb"]["steps"]:
            if s.get("child"):
                s["state"] = "queued"
        rows = S._phb_settle_notes(q.snapshot())
        row = next(r for r in rows if r.get("id") == t["id"])
        ok([s.get("state") for s in row["phb"]["steps"] if s.get("child")] == [_want]
           and [s.get("state") for s in t["phb"]["steps"] if s.get("child")] == ["queued"],
           "...a copy step whose install row ended %s reads %s on what /api/queue shows" % (_cs, _want),
           repr(row["phb"]["steps"]))
    child["state"] = "error"
    # A VERDICT BEFORE THE ROW HAS ITS STEPS is kept and applied when they land.
    srv2 = make_server()
    srv2.queue._phb_note_step("job-44", "done")
    S.queue_fetch(srv2, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "FAKE77031", "console": "ps5"}}],
                  targets=["ps5"])
    t2 = srv2.queue.tasks[srv2.queue.order[-1]]
    stub(S._DetachedHandler, "_payloads_update",
         lambda self, body: {"ok": True, "tag": "v0.7.0", "sha256": "ab" * 32, "proven": True})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: {
        "ok": True, "outcome": "delivered", "ids": ["job-44"],
        "steps": [{"k": "deliver", "state": "queued", "child": "job-44"},
                  {"k": "note", "state": "todo"}]})
    try:
        srv2.queue._run_fetch(t2)
    finally:
        unstub()
    ok([s.get("state") for s in t2["phb"]["steps"] if s.get("k") == "note"] == ["done"],
       "...and a verdict that came before the row had its steps is applied when they land",
       repr(t2["phb"]["steps"]))


# =================================================================================================
# PASS 3 (CONTRACT 0.6, the G4 trace): one named check per finding fixed in this pass, each
# perturbed once to prove it fails (scratchpad v3995/fix3/perturb3.py).
# =================================================================================================
def t_pending_row_kept():
    """A8 / G4 T-C1: a payload whose release is staged while the old copy still runs stays a
    drawer row that names what runs and says it only waits - when this PC already holds the
    release's bytes (what its own Update leaves), and for a payload that is not same_size, whose
    console copy is the release's exact length."""
    doc = json.load(io.open(os.path.join(HERE, "fixtures", "update_rows_cases.json"),
                            encoding="utf-8"))
    rows = dict((c["id"], c) for c in doc.get("cases_3995") or [])
    # ...AND ONE WHOSE RUNNING COPY NOBODY HAS NAMED YET: still a row, with nothing to name it by.
    un = json.loads(json.dumps(rows.get("pending-is-release-pc-holds-new") or {}))
    if un:
        un["id"] = "pending-is-release-running-unnamed"
        for r in un["answer"]["state"].get("ran") or []:
            r["rv"] = ""
        un["expect"] = dict(un["expect"], have="")
        rows[un["id"]] = un
    # ...AND ONE WHOSE STAGED COPY THE CONSOLE CANNOT NAME YET: only its sha says it is the release.
    sn = json.loads(json.dumps(rows.get("pending-is-release-pc-holds-new") or {}))
    if sn:
        sn["id"] = "pending-is-release-staged-unnamed"
        for r in (sn["answer"]["state"].get("pm") or []) + (sn["answer"]["state"].get("have")
                                                            or []):
            r.update(rv="", vf="")
            if "v" in r:
                r["v"] = ""
        rows[sn["id"]] = sn
    for cid, nodig in (("pending-is-release-pc-holds-new", False),
                       ("pending-not-same-size-ftpsrv", False),
                       ("pending-is-release-running-unnamed", False),
                       ("pending-is-release-staged-unnamed", False),
                       # ...AND A RELEASE THAT STATES NO sha256 (a direct source, an older asset):
                       # the console's own name for the staged copy says it is the release.
                       ("pending-is-release-pc-holds-new", True),
                       ("pending-not-same-size-ftpsrv", True)):
        c = rows.get(cid)
        ok(c is not None, "update_rows_cases.json has %s" % cid)
        if c is None:
            continue
        srv = make_server()
        ANSWERS.clear()
        ans = json.loads(json.dumps(c["answer"]))
        ans["console"] = "cid5"
        ANSWERS["10.250.0.5"] = ans
        it = dict(c["item"])
        rel = json.loads(json.dumps(dict(c["release"], url="u", published="x")))
        if nodig:
            for a in rel.get("assets") or []:
                a.pop("digest", None)
            cid += " (no digest)"
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([it]))
        stub(P, "local_path", lambda cfg, x: None)
        stub(P, "sweep_upstreams", lambda its, **kw: [dict(rel) for _ in its])
        stub(P, "gh_token", lambda cfg: "")
        stub(P, "remember_version", lambda *a, **k: True)
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_updates({"console": ["ps5"]}))
        finally:
            unstub()
        row = (d.get("items") or [{}])[0]
        ok(row.get("newer") is True and row.get("pending_release") is True
           and row.get("have") == c["expect"]["have"] and not row.get("why")
           and (row.get("pending") or {}).get("why") == "restart",
           "A8: %s - the row stays in the drawer, names what runs, and says the release only "
           "waits for a restart" % cid,
           repr(dict((k, row.get(k)) for k in ("newer", "have", "have_from", "why",
                                               "pending_release", "pending"))))


def t_restart_failure_says_why():
    """C3.3 / D1: a restart the console tried and could not do is an error step with the console's
    own sentence, and `next` is one of D1's words or nothing - never "restart it from its tile"
    beside a press the console would refuse the same way. On the Restart press, on an Update's
    own delivery and on the restart-only step. One held back (another restart running) stays
    skipped and says restart it."""
    said = "It is not in Payload Manager's list, so it was not restarted - start it from its tile"
    elf = _elf("shadowmountplus-r.elf", b"\x05" * 900)
    esha = P.sha256(elf)
    smp = dict(SMP, sha256=esha)

    def answer(slot_sha):
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
            "live": ["shadowmountplus.elf"], "live_x": [{"n": "shadowmountplus", "pid": 104}],
            "live_asked": ["shadowmountplus"],
            "have": [{"n": "shadowmountplus.elf", "s": 9, "m": 1, "sha": slot_sha, "rv": "",
                      "vf": "", "ns": slot_sha, "by": "pc"}],
            "pm": [{"n": "shadowmountplus", "slot": "shadowmountplus", "f": "shadowmountplus.elf",
                    "layout": 2, "primary": True, "s": 9, "m": 1, "sha": slot_sha, "rv": "",
                    "vf": ""}],
            "ran": [{"n": "shadowmountplus", "sha": "bb" * 32, "rv": "1.7beta6-fix2", "path": "/x",
                     "at": 1, "boot": 1792888611, "up": 1, "now": True, "by": "autoload"}]})

    def apply_says(rword, why, msg, calls, poll=None):
        def fj(ip, path, post=False, timeout=8):
            calls.append(path)
            if path.startswith("/api/payloads/apply"):
                asked = "restart=1" in path
                j = {"ok": True, "staged": "/x", "restart": rword if asked else "skipped",
                     "rid": 3 if (asked and rword == "started") else 0,
                     "why": why if asked else "", "running": True,
                     "steps": [{"k": "note", "state": "done"}, {"k": "stage", "state": "done"}]
                     + ([{"k": "restart", "state": "error" if rword == "failed" else
                          "doing" if rword == "started" else "skipped"}] if asked else [])}
                if msg and asked:
                    j["message"] = msg
                return 200, j
            if path.startswith("/api/payloads/restarted") and poll:
                return 200, dict(poll, ok=True, id=3)
            return 404, None
        return fj

    def run(fn, body, slot_sha, rword, why, msg, poll=None):
        srv = make_server()
        answer(slot_sha)
        calls = []
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", apply_says(rword, why, msg, calls, poll))
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([smp]))
        stub(P, "local_path", lambda cfg, it: elf)
        stub(P, "known_versions", lambda root=None: {})
        try:
            return _doc(getattr(S._DetachedHandler(srv), fn)(dict(body))), calls
        finally:
            unstub()
    press = {"id": "shadowmountplus", "platform": "PS5", "console": "ps5", "confirm": 1}
    d, calls = run("_payloads_restart", press, esha, "failed", "no-process", said)
    ok(d.get("ok") is False and d.get("why") == "no-process" and d.get("message") == said + "."
       and d.get("next") == "" and any("restart=1" in c for c in calls),
       "C3.3: the Restart press answers with the console's own sentence and no stray `next`",
       repr(d)[:300])
    up = {"id": "shadowmountplus", "platform": "PS5", "console": "ps5", "tag": "1.7beta7",
          "sha": esha}
    for label, slot in (("an Update's own delivery", "ec" * 32),
                        ("the restart-only step", esha)):
        d, calls = run("_payloads_deliver", up, slot, "failed", "no-process", said)
        rs = [s for s in d.get("steps") or [] if s.get("k") == "restart"]
        ok(len(rs) == 1 and rs[0].get("state") == "error" and rs[0].get("msg") == said + "."
           and rs[0].get("why") == "no-process" and d.get("next") in ("",) + P.D1_NEXT
           and d.get("next") != "restart" and any("restart=1" in c for c in calls),
           "D1: on %s a failed restart is an error step carrying the console's sentence, and the "
           "row does not say restart it" % label, repr(d)[:500])
    for label, slot in (("an Update's own delivery", "ec" * 32),
                        ("the restart-only step", esha)):
        d, calls = run("_payloads_deliver", up, slot, "busy", "busy", "")
        rs = [s for s in d.get("steps") or [] if s.get("k") == "restart"]
        ok(len(rs) == 1 and rs[0].get("state") == "skipped" and rs[0].get("why") == "busy"
           and d.get("next") == "restart",
           "...while on %s one held back by another restart is skipped and says restart it"
           % label, repr(d)[:400])
    d, calls = run("_payloads_restart", press, esha, "busy", "busy", "")
    ok(d.get("ok") is False and d.get("next") == "restart"
       and d.get("message") == "ShadowMountPlus is already being restarted.",
       "...and the press says it is already being restarted, and to restart it", repr(d)[:300])
    # THE CONSOLE'S OWN GUARD SAID NO (it saw a game or a transfer this PC had not): on every path
    # the row says to wait for it - never "restart it from its tile", which it would refuse again.
    for why, want in (("game-running", "after-game"), ("transfer-running", "after-transfer")):
        for label, slot in (("an Update's own delivery", "ec" * 32),
                            ("the restart-only step", esha)):
            d, calls = run("_payloads_deliver", up, slot, "skipped", why, "")
            rs = [s for s in d.get("steps") or [] if s.get("k") == "restart"]
            ok(len(rs) == 1 and rs[0].get("state") == "skipped" and rs[0].get("why") == why
               and d.get("next") == want and any("restart=1" in c for c in calls),
               "C3.1: on %s a restart the console declined (%s) says %s" % (label, why, want),
               repr((rs, d.get("next")))[:400])
    # THE CONSOLE'S WORKER STARTED IT AND IT DID NOT COME BACK: the worker's own sentence, no
    # "restart it" beside it - on the press and on a delivery.
    back = "It did not come back - start it from its tile"
    poll = {"state": "failed", "why": "did-not-come-back", "msg": back}
    d, calls = run("_payloads_restart", press, esha, "started", "", "", poll)
    ok(d.get("ok") is False and d.get("message") == back + "." and d.get("next") == ""
       and any(c.startswith("/api/payloads/restarted?id=3") for c in calls),
       "C3.3: a restart the worker could not bring back answers with its sentence and no `next`",
       repr(d)[:300])
    d, calls = run("_payloads_deliver", up, "ec" * 32, "started", "", "", poll)
    rs = [s for s in d.get("steps") or [] if s.get("k") == "restart"]
    ok(len(rs) == 1 and rs[0].get("state") == "error" and rs[0].get("msg") == back + "."
       and d.get("next") == "",
       "...and on a delivery the restart step carries it, with no 'restart it' beside it",
       repr(d)[:400])
    # THE PC'S OWN RESTART OF AN OLDER CONSOLE SAYS WHAT TO DO WHEN THE OLD COPY WILL NOT STOP.
    class _PM(object):
        def processes(self):
            return [{"pid": 5, "name": "shadowmountplus.elf"}]

        def kill(self, pid):
            return True

        def load(self, path):
            return True
    br = S.Ps5Bridge.__new__(S.Ps5Bridge)
    br._pldmgr = _PM()
    rr = br.restart_payload("shadowmountplus", "/data/pldmgr/payloads/local/smp/smp.elf",
                            kill_wait=0)
    ok(rr.get("why") == "did-not-stop" and "restart the console" in str(rr.get("msg")),
       "C3.3: the PC's restart says restart the console when the old copy will not stop",
       repr(rr))
    ok(P.restart_next("no-process") == "" and P.restart_next("game-running") == "after-game"
       and P.restart_next("did-not-stop") == "restart-console"
       and P.restart_next("never", autoload=True) == "next-boot"
       and all(P.restart_next(w) in ("",) + P.D1_NEXT for w in (
           "no-process", "no-slot", "load-refused", "did-not-come-back", "timeout", "busy",
           "no-thread", "no-memory", "manual", "never", "helper", "not-running",
           "not-in-catalogue", "stage-only", "transfer-running", "ps4-cannot-stop")),
       "restart_next answers in D1's words only")


def t_download_step_sentence():
    """D1 / C1: the download step says what came down and nothing else - never "send it from its
    tile" on a row that delivers it (an ELF and an archive alike), never the unpack step's
    sentence a second time - while a download that only fetches keeps its 3.99.4 sentence."""
    elfp = _elf("ps5-linux-loader.elf", b"\x09" * 5000)
    loader = {"id": "ps5-linux-loader", "kind": "payload", "platform": "PS5",
              "file": "ps5-linux-loader.elf", "asset": "ps5-linux-loader", "ext": ".elf",
              "shape": "elf", "title": "PS5 Linux loader", "repo": "a/loader", "have": False}
    zipped = {"id": "playden", "kind": "homebrew", "platform": "PS5", "asset": "playden-ps5",
              "ext": ".zip", "shape": "zip", "title": "Playden", "repo": "a/playden",
              "have": False}
    rel = {"tag": "v1", "lane": "api", "assets": [
        {"name": "ps5-linux-loader.elf", "size": 313088, "digest": "sha256:" + "2e" * 32,
         "url": "u"},
        {"name": "playden-ps5-0.7.0.zip", "size": 0, "digest": "sha256:" + "3e" * 32,
         "url": "u"}]}

    def fake_dl(cfg, item, a, **kw):
        info = kw.get("info")
        if info is not None:
            info.update(bytes=313088 if a["name"].endswith(".elf") else 2097152, name=a["name"])
        return True, "Downloaded %s." % a["name"], ""
    srv = make_server()
    stub(P, "live_catalog", catalogue([loader, zipped]))
    stub(P, "upstream_lanes", lambda it, **kw: (json.loads(json.dumps(rel)), []))
    stub(P, "download_asset", fake_dl)
    stub(P, "local_path", lambda cfg, it: elfp if it.get("kind") == "payload" else None)
    stub(P, "remember_version", lambda *a, **k: True)
    h = S._DetachedHandler(srv)
    try:
        dl = _doc(h._payloads_get({"id": "ps5-linux-loader", "platform": "PS5", "_job": 1,
                                   "deliver": 1, "force": 1}))
        plain = _doc(h._payloads_get({"id": "ps5-linux-loader", "platform": "PS5", "_job": 1,
                                      "force": 1}))
        stub(S._DetachedHandler, "_open_archive",
             lambda self, ident, plat, **kw: (True, "Opened the app folder.", {}))
        zd = _doc(h._payloads_get({"id": "playden", "platform": "PS5", "_job": 1, "deliver": 1,
                                   "force": 1}))
        zu = _doc(h._payloads_update({"id": "playden", "platform": "PS5", "_job": 1,
                                      "deliver": 1, "force": 1}))
    finally:
        unstub()
    ok(dl.get("download_msg") == "Downloaded ps5-linux-loader.elf (306 KB)"
       and "from its tile" not in str(dl.get("message"))
       and "from its tile" not in str(dl.get("download_msg")),
       "C1: a Get that delivers says what came down, never 'send it from its tile'", repr(dl)[:300])
    ok(str(plain.get("message")).endswith("Send it to a console from its tile.")
       and plain.get("download_msg") == "Downloaded ps5-linux-loader.elf (306 KB)",
       "...while a Get that only fetches keeps that sentence (3.99.4)", repr(plain)[:300])
    ok("ready to send from its tile" not in str(zd.get("message"))
       and "Opened" not in str(zd.get("download_msg"))
       and zd.get("download_msg") == "Downloaded playden-ps5-0.7.0.zip (2.00 MB)"
       and any(s.get("k") == "unpack" and s.get("msg") == "Opened the app folder."
               for s in zd.get("steps") or []),
       "...an archive's Get that delivers neither says so nor repeats the unpack sentence",
       repr(zd)[:400])
    ok("Opened" not in str(zu.get("download_msg"))
       and str(zu.get("download_msg")).startswith("Downloaded playden-ps5-0.7.0.zip")
       and any(s.get("k") == "unpack" for s in zu.get("steps") or []),
       "D1: an Update's download step does not repeat the unpack step's sentence",
       repr(zu)[:400])


def t_get_own_numbers_not_kept():
    """A Get of a build numbered apart from its tags is never refused as "yours is newer": RArch's
    cores say 2.22 in a release tagged rarch-v1.22.2-15 (found in the owner's test of 3.99.5). A
    copy that really is newer by one numbering is still kept."""
    pkgp = _elf("IV0000-BGEN00071_00-RARCHCOREINST000.pkg", b"\x7fCNT" + b"\x00" * 4000)
    cores = {"id": "BGEN00071", "kind": "homebrew", "platform": "PS4", "title": "RArch cores",
             "title_id": "BGEN00071", "file": "IV0000-BGEN00071_00-RARCHCOREINST000.pkg",
             "asset": "BGEN00071", "ext": ".pkg", "shape": "pkg", "repo": "gen04177/rarch-ps4",
             "have": True, "version": "2.22", "app_version": "2.22", "own_numbers": True}
    xpl = {"id": "PS4XPLR", "kind": "homebrew", "platform": "PS4", "title": "PS4-Xplorer",
           "title_id": "PS4XPLR00", "file": "PS4-Xplorer.pkg", "asset": "PS4-Xplorer",
           "ext": ".pkg", "shape": "pkg", "repo": "a/xplorer", "have": True, "version": "2.08"}
    rels = {"gen04177/rarch-ps4": {"tag": "rarch-v1.22.2-15", "lane": "api", "assets": [
                {"name": "IV0000-BGEN00071_00-RARCHCOREINST000.pkg", "size": 4005,
                 "digest": "sha256:" + "4c" * 32, "url": "u"}]},
            "a/xplorer": {"tag": "2.07", "lane": "api", "assets": [
                {"name": "PS4-Xplorer.pkg", "size": 10, "digest": "sha256:" + "5d" * 32,
                 "url": "u"}]}}
    fetched = []

    def fake_dl(cfg, item, a, **kw):
        fetched.append(a["name"])
        return True, "Downloaded %s." % a["name"], ""
    srv = make_server()
    stub(P, "live_catalog", catalogue([cores, xpl]))
    stub(P, "upstream_lanes", lambda it, **kw: (json.loads(json.dumps(rels[it["repo"]])), []))
    stub(P, "download_asset", fake_dl)
    stub(P, "local_path", lambda cfg, it: pkgp)
    stub(P, "remember_version", lambda *a, **k: True)
    h = S._DetachedHandler(srv)
    try:
        c = _doc(h._payloads_get({"id": "BGEN00071", "platform": "PS4", "_job": 1}))
        x = _doc(h._payloads_get({"id": "PS4XPLR", "platform": "PS4", "_job": 1}))
    finally:
        unstub()
    ok(c.get("ok") and not c.get("kept") and c.get("error_code") != "older"
       and "IV0000-BGEN00071_00-RARCHCOREINST000.pkg" in fetched,
       "a Get of an own-numbered build (cores 2.22, tag rarch-v1.22.2-15) is not refused as "
       "'yours is newer' - it fetches the release", repr(c)[:300])
    ok(x.get("kept") and x.get("error_code") == "older" and "PS4-Xplorer.pkg" not in fetched,
       "...while a copy that really is newer by one numbering (2.08 over 2.07) is still kept",
       repr(x)[:300])


class FakeBridgeDev(FakeBridge):
    """A bridge whose console reports its drives (the real _space_refusal reads /api/devices)."""
    def __init__(self, c, plat, apps=None, free=0):
        FakeBridge.__init__(self, c, plat, apps)
        self.free = free
        # The console's own answer for a folder app it already has (Ps5Bridge.already_installed).
        self._already = "RetroArch is already mounted on PS5"

    def _shop(self, path, timeout=0):
        if path == "/api/devices":
            return {"ps5": [{"id": "ext1", "detected": True, "free": self.free, "label": "M.2"}]}
        return {}

    def title_is_mounted(self, tid):
        return True


RA = {"id": "PPSA99169", "kind": "homebrew", "platform": "PS5", "title_id": "PPSA99169",
      "title": "RetroArch", "shape": "folder", "version": "v4.0.0-beta-4",
      "version_from": "release", "have": True, "size": 2472706579, "app_version": "01.00"}


def _ra_folder():
    root = tempfile.mkdtemp(prefix="pms-ra-")
    app = os.path.join(root, "PPSA99169")
    os.makedirs(app)
    with io.open(os.path.join(app, "eboot.bin"), "wb") as f:
        f.write(b"EBOOT2")
    return app


def _ra_answer(root):
    st = {"apps": ["PPSA99169"] if root else [],
          "taken": [{"t": "ppsa99169", "v": "v2.0.0-beta-2", "ns": "", "by": "pc",
                     "eboot": "c3" * 32, "m": 1}] if root else [],
          "apps_fp": [{"t": "PPSA99169", "root": root, "s": 5, "m": 2, "sha": "d4" * 32,
                       "rv": ""}] if root else []}
    return api2_answer("PS5", "cid5", st, hb_root="/mnt/ext1/homebrew")


def t_second_press_joins():
    """C2 / 0.6: a second Update while the first one's copy or install is still under way joins
    it - an app folder and a package alike - instead of queueing a second 2.47 GB copy or a second
    install; and a delivery never sends force (0.4: reinstall only)."""
    app = _ra_folder()
    for joined in (True, False):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = _ra_answer("/mnt/ext1/homebrew")
        if joined:
            srv.queue.add({"name": "RetroArch", "title_id": "PPSA99169", "kind": "backup",
                           "lane": "mount", "console": "ps5"})
        acts = []
        h = S._DetachedHandler(srv)
        h._payloads_act = lambda what, body: (acts.append(dict(body))
                                              or ({"ok": True, "ids": ["job-77"]}, 200))
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([RA]))
        stub(P, "local_path", lambda cfg, x: app)
        try:
            d = _doc(h._payloads_deliver({"id": "PPSA99169", "platform": "PS5", "console": "ps5",
                                          "tag": "v4.0.0-beta-4"}))
        finally:
            unstub()
        st = [s for s in d.get("steps") or [] if s.get("k") == "deliver"]
        if joined:
            mine = [t["id"] for t in srv.queue.snapshot() if t.get("lane") == "mount"]
            ok(not acts and len(mine) == 1 and st and st[0].get("child") == mine[0]
               and st[0].get("state") == "queued" and st[0].get("why") == "joined"
               and d.get("outcome") == "delivered",
               "C2: a second Update joins the app folder's copy already under way - no second copy",
               repr((acts, mine, d))[:400])
        else:
            ok(acts and not acts[0].get("force") and acts[0].get("reinstall") == 1
               and acts[0].get("drive") == "ext1",
               "0.4/0.6: an app folder's delivery sends reinstall into the console's own root, "
               "never force", repr(acts)[:300])
    srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0}])
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"], "taken": [
        {"t": "bgen00070", "v": "rarch-v1.22.2-14", "ns": "4c" * 32, "by": "pc", "eboot": "",
         "m": 1}]})
    srv.queue.add({"name": "RArch", "title_id": "BGEN00070", "kind": "base", "lane": "install",
                   "console": "ps4"})
    acts = []
    h = S._DetachedHandler(srv)
    h._payloads_act = lambda what, body: (acts.append(dict(body))
                                          or ({"ok": True, "ids": ["job-78"]}, 200))
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([RARCH]))
    stub(P, "local_path", lambda cfg, x: _PKG)
    stub(P, "known_versions", lambda root=None: {})
    try:
        d = _doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4",
                                      "tag": "rarch-v1.22.2-15", "sha": _PKG_SHA}))
    finally:
        unstub()
    st = [s for s in d.get("steps") or [] if s.get("k") == "install"]
    ok(not acts and st and st[0].get("why") == "joined" and st[0].get("state") == "queued",
       "...and a package's delivery joins its install already in the queue", repr((acts, d))[:400])

    # WHAT IS NOT JOINED: the same title going to the OTHER console, and a row of the same title
    # and console that puts nothing on it (a copy to this PC, a download).
    def deliver_with(rows):
        srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2",
                                  "install_status": 0}])
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"]})
        for r in rows:
            srv.queue.add(dict({"name": "RArch", "title_id": "BGEN00070", "kind": "base"}, **r))
        acts = []
        h = S._DetachedHandler(srv)
        h._payloads_act = lambda what, body: (acts.append(dict(body))
                                              or ({"ok": True, "ids": ["job-79"]}, 200))
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([RARCH]))
        stub(P, "local_path", lambda cfg, x: _PKG)
        stub(P, "known_versions", lambda root=None: {})
        try:
            d = _doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4",
                                          "tag": "rarch-v1.22.2-15", "sha": _PKG_SHA}))
        finally:
            unstub()
        return acts, [s for s in d.get("steps") or [] if s.get("k") == "install"]
    acts, st = deliver_with([{"lane": "install", "console": "ps5"}])
    ok(len(acts) == 1 and st and st[0].get("why") != "joined",
       "C2: an install of the same title on the other console is not joined", repr((acts, st)))
    acts, st = deliver_with([{"lane": "pc-copy", "console": "ps4"},
                             {"lane": "fetch", "console": "ps4"}])
    ok(len(acts) == 1 and st and st[0].get("why") != "joined",
       "...nor a row that puts nothing on that console (a copy to this PC, a download)",
       repr((acts, st)))

    # TWO DELIVERIES AT ONCE (two windows, ThreadingHTTPServer): one install, and the other joins.
    srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0}])
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"]})
    acts, outs = [], []

    def slow_act(what, body):
        acts.append(dict(body))
        time.sleep(0.4)                     # the console's checks before anything is queued
        jid = srv.queue.add({"name": "RArch", "title_id": "BGEN00070", "kind": "base",
                             "lane": "install", "console": "ps4"})
        return {"ok": True, "ids": [jid]}, 200

    def press():
        h = S._DetachedHandler(srv)
        h._payloads_act = slow_act
        outs.append(_doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4",
                                               "console": "ps4", "tag": "rarch-v1.22.2-15",
                                               "sha": _PKG_SHA})))
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([RARCH]))
    stub(P, "local_path", lambda cfg, x: _PKG)
    stub(P, "known_versions", lambda root=None: {})
    try:
        ths = [threading.Thread(target=press) for _ in range(2)]
        for th in ths:
            th.start()
        for th in ths:
            th.join(20)
    finally:
        unstub()
    whys = sorted(str(s.get("why") or "") for d in outs for s in d.get("steps") or []
                  if s.get("k") == "install")
    ok(len(acts) == 1 and len(outs) == 2 and whys == ["", "joined"],
       "C2: two deliveries of one title to one console at once make one install; the other joins",
       repr((len(acts), whys)))


def t_folder_space_real():
    """C2 folder row through the REAL _payloads_act, _install and _space_refusal: an app folder's
    copy is charged its whole size - a first copy and a copy over the folder the console already
    has alike (C2: a copy that stops half way leaves a folder that is neither build); the copy goes
    into the root the console's copy is in, and a root this PC cannot send to is refused rather
    than doubled."""
    app = _ra_folder()
    key = P.serve_key(RA)
    for label, root, free, cfg, want in (
            ("a copy over the console's own in ext1", "/mnt/ext1/homebrew", 8 << 30, None,
             ("queued", "ext1", "/mnt/ext1/homebrew")),
            ("a copy over the console's own in /data/homebrew", "/data/homebrew", 8 << 30, None,
             ("queued", "internal", "/data/homebrew")),
            ("a copy over the console's own that does not fit", "/mnt/ext1/homebrew", 1 << 30,
             None, ("space",)),
            ("a first copy that does not fit", "", 1 << 30, None, ("space",)),
            ("a first copy that fits", "", 8 << 30, None, ("queued", "ext1", "/mnt/ext1/homebrew")),
            ("a copy in a root this PC sends nothing to", "/data/homebrew", 8 << 30,
             {"shadowmount": {"scan_path": "/data/elsewhere"}}, ("root",))):
        srv = make_server()
        if cfg:
            srv.cfg = dict(CFG, **cfg)
        srv.fleet.bridges["ps5"] = FakeBridgeDev(srv.fleet.consoles[0], "PS5", free=free)
        srv.library.file_registry[key] = app
        srv.library.file_sizes[key] = RA["size"]
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = _ra_answer(root)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([RA]))
        stub(P, "local_path", lambda cfg_, x: app)
        stub(P, "register_local", lambda reg, sizes, cfg_, it: True)
        stub(P, "send_extras", lambda *a, **k: (True, "", 0))
        stub(P, "known_versions", lambda root_=None: {})
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_deliver(
                {"id": "PPSA99169", "platform": "PS5", "console": "ps5", "tag": "v4.0.0-beta-4"}))
        finally:
            unstub()
        mounts = [t for t in srv.queue.snapshot() if t.get("lane") == "mount"]
        st = [s for s in d.get("steps") or [] if s.get("k") == "deliver"]
        if want[0] == "queued":
            ok(len(mounts) == 1 and mounts[0].get("drive") == want[1]
               and mounts[0].get("dest") == want[2] and st and st[0].get("state") == "queued",
               "C2: %s is queued, into %s" % (label, want[2]),
               repr((mounts, d.get("steps"), d.get("message")))[:500])
        elif want[0] == "space":
            ok(not mounts and st and st[0].get("state") == "error" and d.get("outcome") == "failed"
               and "free some space there" in str(st[0].get("msg")),
               "C2: %s is refused by the space check, saying so" % label, repr(d)[:400])
        else:
            ok(not mounts and st and st[0].get("state") == "error"
               and st[0].get("msg") == ("RetroArch is already in /data/homebrew, so a second copy "
                                        "is not made."),
               "F2: %s is refused, never made twice" % label, repr(d)[:400])


def t_data_files_step():
    """D1 / G4 T-C3: the data tree a folder app takes along is one "Data files" step that reads
    done only when it wrote something - never a second "Extra files" step that always read done."""
    app = _ra_folder()
    for n_written, want in ((0, "skipped"), (5, "done")):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = _ra_answer("")
        h = S._DetachedHandler(srv)
        h._payloads_act = lambda what, body, _n=n_written: ({
            "ok": True, "ids": ["job-3"],
            "extras": ("Put 5 PCSX2 file(s) in /data/PCSX2." if _n
                       else "Its PCSX2 files were already on the console."),
            "extras_n": _n}, 200)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([RA]))
        stub(P, "local_path", lambda cfg, x: app)
        try:
            d = _doc(h._payloads_deliver({"id": "PPSA99169", "platform": "PS5", "console": "ps5",
                                          "tag": "v4.0.0-beta-4"}))
        finally:
            unstub()
        ks = [s.get("k") for s in d.get("steps") or []]
        ok([s.get("state") for s in d.get("steps") or [] if s.get("k") == "data"] == [want]
           and "extras" not in ks,
           "D1: the data tree is one Data files step, %s when %d file(s) went" % (want, n_written),
           repr(d.get("steps")))
    # ...AND THE INSTALL BRANCH SAYS HOW MANY WENT.
    srv = make_server()
    key = P.serve_key(RA)
    srv.library.file_registry[key] = app
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = _ra_answer("")
    h = S._DetachedHandler(srv)
    h._install = lambda a: ({"ok": True, "ids": ["job-4"]}, 200)
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([RA]))
    stub(P, "local_path", lambda cfg, x: app)
    stub(P, "register_local", lambda reg, sizes, cfg, it: True)
    stub(P, "send_extras", lambda *a, **k: (True, "Put 5 PCSX2 file(s) in /data/PCSX2.", 5))
    try:
        o = _doc(h._payloads_act("install", {"id": "PPSA99169", "platform": "PS5",
                                             "console": "ps5", "_deliver": 1}))
    finally:
        unstub()
    ok(o.get("extras_n") == 5, "...and the install branch says how many files went", repr(o))


def t_copy_answer_rename():
    """C2 step 2: a download's answer names this PC's copy even when the offer that was pressed
    lands under another id (psflycast opens as PPSA99247)."""
    srv = make_server()
    root = tempfile.mkdtemp(prefix="pms-fly-")
    app = os.path.join(root, "PPSA99247")
    os.makedirs(app)
    row = {"id": "PPSA99247", "curated_key": "psflycast", "platform": "PS5", "kind": "homebrew",
           "shape": "folder", "title": "PSFlyCast", "have": True}
    stub(P, "live_catalog", catalogue([row]))
    stub(P, "local_path", lambda cfg, x: app if x.get("id") == "PPSA99247" else None)
    stub(P, "read_release_doc", lambda path: {"sha256": "ab" * 32} if path == app else {})
    stub(P, "source_root", lambda cfg: root)
    try:
        a = S._DetachedHandler(srv)._pl_copy_answer(
            {"id": "psflycast", "platform": "PS5"}, {"tag": "v1.3.2"},
            {"name": "PSFlyCast-v1.3.2.zip", "digest": "sha256:" + "ab" * 32})
    finally:
        unstub()
    ok(a.get("sha256") == "ab" * 32 and a.get("path") == "PPSA99247",
       "C2: the answer names the row the offer turned into - its sha and its path", repr(a))


CORES = {"id": "rarch-cores", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00071",
         "asset": "BGEN00071", "ext": ".pkg", "shape": "pkg", "title": "RArch cores",
         "repo": "gen04177/rarch-ps4", "own_numbers": True, "app_version": "2.22",
         "needs": "needs opening once from the home screen after it installs"}


def t_partners_on_deliver():
    """C2 partners row / 0.6: an RArch delivery judges its cores against THAT release - left when
    already the newest there; installed from this PC's copy only when it is the release's file;
    otherwise downloaded first by a row of its own that installs it next - never the older copy
    this PC holds, and never by a length. The install branch leaves partners to the delivery."""
    cores_pkg = os.path.join(_TMP, "IV0000-BGEN00071_00-RARCHCOREINST000.pkg")
    with io.open(cores_pkg, "wb") as f:
        f.write(b"\x7fCNT" + b"\x02" * 4092)
    csha = P.sha256(cores_pkg)
    rel = {"tag": "rarch-v1.22.2-16", "lane": "api", "assets": [
        {"name": "IV0000-BGEN00070_00-RARCH00000000000.pkg", "size": 4096,
         "digest": "sha256:" + _PKG_SHA},
        {"name": "IV0000-BGEN00071_00-RARCHCOREINST000.pkg", "size": 4096,
         "digest": "sha256:" + csha}]}
    rarch = dict(RARCH, **{"with": ["BGEN00071"]})
    held = dict(CORES, have=True, file=os.path.basename(cores_pkg), size=4096)
    for label, row, note, want in (
            ("no copy on this PC", dict(CORES, have=False, offer=True), None, "fetch-get"),
            ("an older copy on this PC", dict(held, sha256="0d" * 32), None, "fetch-update"),
            ("this release's copy on this PC", dict(held, sha256=csha), None, "install"),
            ("already the newest on the console", dict(CORES, have=False, offer=True),
             {"t": "bgen00071", "v": "rarch-v1.22.2-16", "ns": csha, "by": "pc", "eboot": "",
              "m": 1}, "skipped")):
        srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0},
                                 {"title_id": "BGEN00071", "app_ver": "2.22", "install_status": 0}])
        ANSWERS.clear()
        taken = [{"t": "bgen00070", "v": "rarch-v1.22.2-15", "ns": "4c" * 32, "by": "pc",
                  "eboot": "", "m": 1}] + ([note] if note else [])
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070", "BGEN00071"],
                                                            "taken": taken,
                                                            "live_asked": ["ftpsrv"]})
        acts = []
        h = S._DetachedHandler(srv)
        h._payloads_act = lambda what, body: (acts.append(dict(body)) or (
            {"ok": True, "ids": ["job-%d" % (40 + len(acts))]}, 200))
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([rarch, row]))
        stub(P, "local_path", lambda cfg, x: _PKG if x.get("id") == "BGEN00070"
             else (cores_pkg if x.get("have") else None))
        stub(P, "upstream_lanes", lambda it, **kw: (json.loads(json.dumps(rel)), []))
        stub(P, "known_versions", lambda root=None: {})
        try:
            d = _doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4",
                                          "tag": "rarch-v1.22.2-16", "sha": _PKG_SHA}))
        finally:
            unstub()
        ps = [s for s in d.get("steps") or [] if s.get("k") == "partners"]
        fetch = [t for t in srv.queue.snapshot() if t.get("lane") == "fetch"
                 and (t.get("fetch") or {}).get("id") == "rarch-cores"]
        part = [a for a in acts if a.get("id") == "rarch-cores"]
        main = [a for a in acts if a.get("id") == "BGEN00070"]
        good = bool(main) and main[0].get("_deliver") == 1 and not main[0].get("force")
        if want.startswith("fetch"):
            f = (fetch[0].get("fetch") or {}) if fetch else {}
            thn = f.get("then") or [{}]
            good = good and (len(ps) == 1 and ps[0].get("state") == "queued" and not part
                             and ps[0].get("child") == fetch[0]["id"]
                             and f.get("mode") == want.split("-")[1]
                             and [e.get("body", {}).get("console") for e in thn] == ["ps4"]
                             and thn[0].get("body", {}).get("partner_of") == "BGEN00070")
        elif want == "install":
            good = good and (len(ps) == 1 and ps[0].get("state") == "queued" and part
                             and part[0].get("taken_tag") == "rarch-v1.22.2-16"
                             and part[0].get("_partner") and not part[0].get("force")
                             and ps[0].get("child") and not fetch)
        else:
            good = good and (len(ps) == 1 and ps[0].get("state") == "skipped" and not part
                             and not fetch)
        ok(good, "C2: RArch's cores with %s - %s" % (label, {
            "fetch-get": "downloaded first, by a row of its own that installs them next",
            "fetch-update": "this release's file fetched; the older copy never installed",
            "install": "installed from this PC's copy, recording the release",
            "skipped": "left as they are, saying so"}[want]),
           repr((ps, [(t.get("fetch") or {}).get("mode") for t in fetch], acts))[:600])
    # THE FRONT END NOT INSTALLED (G4 T-C11 as measured: no note for either package, so the
    # installer refuses RArch as the same APP_VER; or a refusal for space): the cores still get
    # their own step - judged against the release when the front end is merely the same version,
    # left as they are, saying why, when it was not taken at all.
    same = ({"ok": True, "skipped": True, "ids": [], "reason": "already_installed",
             "message": "RArch is already installed on PS4"}, 200)
    nospace = ({"ok": False, "error": "no_space",
                "message": "RArch needs 4 KB and no drive on the PS4 has that much free."}, 409)
    for label, main_says, row, cores_say, want in (
            ("refused as the same version, this release's cores here", same,
             dict(held, sha256=csha), ({"ok": True, "ids": ["job-c"]}, 200), "install"),
            ("refused as the same version, no cores here", same,
             dict(CORES, have=False, offer=True), None, "fetch"),
            ("refused as the same version, the cores refused too", same,
             dict(held, sha256=csha),
             ({"ok": True, "skipped": True, "ids": [], "reason": "already_installed",
               "message": "RArch cores is already installed on PS4"}, 200), "refused"),
            ("refused for space", nospace, dict(held, sha256=csha), None, "left"),
            ("refused as the same version, the cores refused with only a code", same,
             dict(held, sha256=csha), ({"ok": False, "error": "busy"}, 409), "code")):
        srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0},
                                 {"title_id": "BGEN00071", "app_ver": "2.22", "install_status": 0}])
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070", "BGEN00071"],
                                                            "live_asked": ["ftpsrv"]})
        acts = []
        h = S._DetachedHandler(srv)

        def act(what, body, _m=main_says, _c=cores_say):
            acts.append(dict(body))
            return _m if body.get("id") == "BGEN00070" else (_c or ({"ok": True, "ids": ["x"]}, 200))
        h._payloads_act = act
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([rarch, row]))
        stub(P, "local_path", lambda cfg, x: _PKG if x.get("id") == "BGEN00070"
             else (cores_pkg if x.get("have") else None))
        stub(P, "upstream_lanes", lambda it, **kw: (json.loads(json.dumps(rel)), []))
        stub(P, "known_versions", lambda root=None: {})
        try:
            d = _doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4",
                                          "tag": "rarch-v1.22.2-16", "sha": _PKG_SHA}))
        finally:
            unstub()
        ps = [s for s in d.get("steps") or [] if s.get("k") == "partners"]
        part = [a for a in acts if a.get("id") == "rarch-cores"]
        fetch = [t for t in srv.queue.snapshot() if t.get("lane") == "fetch"
                 and (t.get("fetch") or {}).get("id") == "rarch-cores"]
        main = [s for s in d.get("steps") or [] if s.get("k") == "install"]
        good = len(ps) == 1 and bool(main) and main[0].get("state") == "error"
        if want == "install":
            good = good and ps[0].get("state") == "queued" and len(part) == 1 and not fetch \
                and d.get("next") == "send-again"
        elif want == "fetch":
            good = good and ps[0].get("state") == "queued" and not part and len(fetch) == 1
        elif want == "refused":
            good = good and ps[0].get("state") == "error" and ps[0].get("why") == "same-app-version" \
                and ps[0].get("msg") == "RArch cores is already installed on PS4." \
                and d.get("next") == "send-again"
        elif want == "code":
            good = good and ps[0].get("state") == "error" and ps[0].get("msg") == (
                "RArch cores could not be installed with it: the console did not take it.")
        else:
            good = good and ps[0].get("state") == "skipped" and not part and not fetch \
                and ps[0].get("why") == "not-installed" \
                and ps[0].get("msg") == ("RArch cores was left as it is, because RArch was not "
                                         "installed.")
        ok(good, "C2: RArch %s - the cores still have their own step (%s)" % (label, want),
           repr((ps, main, d.get("next"), [a.get("id") for a in acts], len(fetch)))[:600])
    # THE INSTALL BRANCH LEAVES THE PARTNERS TO THE DELIVERY; the tile's own press keeps its rule.
    srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0}])
    srv.library.file_registry[P.serve_key(rarch)] = _PKG
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"]})
    calls = []
    h = S._DetachedHandler(srv)
    h._pl_partners = lambda b, it, body: calls.append(body.get("_deliver")) or []
    h._pl_after_install = lambda *a, **k: []
    h._install = lambda a: ({"ok": True, "ids": ["job-1"]}, 200)
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([rarch]))
    stub(P, "local_path", lambda cfg, x: _PKG)
    stub(P, "register_local", lambda reg, sizes, cfg, it: True)
    stub(P, "known_versions", lambda root=None: {})
    try:
        h._payloads_act("install", {"id": "BGEN00070", "platform": "PS4", "console": "ps4",
                                    "_deliver": 1, "taken_tag": "rarch-v1.22.2-16"})
        h._payloads_act("install", {"id": "BGEN00070", "platform": "PS4", "console": "ps4"})
    finally:
        unstub()
    ok(calls == [None], "...and the install branch installs partners only for the tile's own "
                        "press, never inside a delivery", repr(calls))


def t_needs_in_row():
    """D1 / G4 T-C13: what has to be in place for an item to work reaches the download row's own
    words - HENkaku needs the Vita's system files put in by hand."""
    srv = make_server()
    q = srv.queue
    it = {"id": "VITA00003", "platform": "PS4", "title": "HENkaku"}
    S.queue_fetch(srv, it, "get", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "VITA00003", "console": "ps4"}}],
                  targets=["ps4"])
    t = q.tasks[q.order[-1]]
    stub(S._DetachedHandler, "_payloads_get", lambda self, body: {
        "ok": True, "tag": "v1.12", "sha256": "ab" * 32, "proven": True,
        "download_msg": "Downloaded HENkaku-v01.12.pkg (35.00 MB)"})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: {
        "ok": True, "outcome": "delivered", "ids": ["job-5"],
        "needs": "It needs the PS Vita system files.",
        "steps": [{"k": "install", "state": "queued", "child": "job-5"},
                  {"k": "note", "state": "todo"}]})
    try:
        q._run_fetch(t)
    finally:
        unstub()
    ok(t.get("msg") == "Downloaded and delivered. It needs the PS Vita system files."
       and t["phb"]["steps"][0].get("msg") == "Downloaded HENkaku-v01.12.pkg (35.00 MB)",
       "D1: the row says what the item needs, and its download step what came down",
       repr((t.get("msg"), t["phb"]["steps"][:1])))


def t_verdict_refreshes():
    """C2 / owner point 6: an install's verdict drops that console's cached answers and moves every
    window's signal at once; on a 3.99.5 console the TAKEN note goes through its own route (which
    moves the console's own signal too) - over the file API only when that route is not there."""
    for route_ok in (True, False):
        srv = make_server()
        cst = P.parse_console_doc(api2_answer("PS4", "cid4", {}))
        srv._pl_state_cache = {"PS4|10.250.0.4": (time.time(), None, None, None, cst, False)}
        srv._pl_probe_cache = {"PS4|10.250.0.4": (time.time(), set(), None, [], False)}
        srv._pl_child_facts["job-8"] = {"tid": "BGEN00070", "plat": "PS4", "console": "ps4",
                                        "tag": "rarch-v1.22.2-16", "sha": "ab" * 32, "eboot": "",
                                        "by": "pc", "title": "RArch"}
        g0 = srv.pl_gen
        posts, files = [], []

        def slow_route(ip, path, post=False, timeout=8, _ok=route_ok):
            time.sleep(0.3)                       # the note is written AFTER the verdict's refresh
            posts.append((path, post))
            return 200, ({"ok": True} if _ok else {})
        stub(P, "console_json", slow_route)
        stub(P, "note_taken_on_console", lambda b, it, tag, **kw: files.append(tag) or True)
        stub(P, "live_catalog", catalogue([RARCH]))
        try:
            srv.queue._finished_installing({"id": "job-8", "console": "ps4",
                                            "title_id": "BGEN00070"})
            gone = ("PS4|10.250.0.4" not in srv._pl_state_cache
                    and "PS4|10.250.0.4" not in srv._pl_probe_cache and srv.pl_gen == g0 + 1)
            end = time.time() + 4
            while time.time() < end and srv.pl_gen < g0 + 2:
                time.sleep(0.02)
            time.sleep(0.05)
        finally:
            unstub()
        twice = srv.pl_gen == g0 + 2
        if route_ok:
            ok(gone and twice and posts and posts[0][1] is True
               and posts[0][0].startswith("/api/payloads/taken?") and "tid=BGEN00070" in posts[0][0]
               and "tag=rarch-v1.22.2-16" in posts[0][0] and ("sha=" + "ab" * 32) in posts[0][0]
               and "by=pc" in posts[0][0] and not files,
               "C2: the verdict refreshes every window at once and again once the note is in, and "
               "a 3.99.5 console records the release through its own route",
               repr((gone, srv.pl_gen - g0, posts, files))[:400])
        else:
            ok(gone and twice and files == ["rarch-v1.22.2-16"],
               "...and a console whose route does not answer gets the note over the file API",
               repr((gone, srv.pl_gen - g0, posts, files))[:300])


def t_two_roots_parse():
    """A7.4 / A9: one title in two roots - the copy in the console's homebrew root is the one the
    parse names, whatever the order; every copy is kept, and every unnamed one taught."""
    for order in (("real", "stray"), ("stray", "real")):
        e = {"real": {"t": "PPSA99203", "root": "/mnt/ext1/homebrew", "s": 5, "m": 2,
                      "sha": "77" * 32, "rv": ""},
             "stray": {"t": "PPSA99203", "root": "/data/homebrew", "s": 4, "m": 1,
                       "sha": "39" * 32, "rv": ""}}
        cst = P.parse_console_doc(api2_answer("PS5", "cid5", {
            "apps": ["PPSA99203"], "apps_fp": [e[k] for k in order]},
            hb_root="/mnt/ext1/homebrew"))
        ok(cst["apps_fp"]["PPSA99203"]["root"] == "/mnt/ext1/homebrew"
           and len(cst["apps_fp_all"]["PPSA99203"]) == 2,
           "A7.4: listed %s first, the copy in the homebrew root is the one named" % order[0],
           repr(cst.get("apps_fp")))
    stub(P, "known_versions", lambda root=None: {"77" * 32: {"version": "vk-285-177"},
                                                 "39" * 32: {"version": "vk-285-139"}})
    try:
        pairs = sorted(P.teach_pairs(cst))
    finally:
        unstub()
    ok(("39" * 32, "vk-285-139", "PPSA99203/eboot.bin") in pairs
       and ("77" * 32, "vk-285-177", "PPSA99203/eboot.bin") in pairs,
       "A9: both copies' bytes are taught, so the tile can name the other one", repr(pairs))


def t_record_steps_per_item():
    """D1: the "Record the version" step belongs to the item's own copy or install - a partner's
    install finishing first, or failing, never marks it - and every row that joined one install
    reads that install's verdict."""
    def row(child_main, child_partner):
        return {"steps": [{"k": "install", "console": "ps4", "state": "queued",
                           "child": child_main},
                          {"k": "partners", "console": "ps4", "state": "queued",
                           "child": child_partner},
                          {"k": "note", "console": "ps4", "state": "todo"}]}
    phb = row("job-A", "job-B")
    S._phb_set_note(phb, "job-B", "done")
    first = [s["state"] for s in phb["steps"] if s["k"] == "note"]
    S._phb_set_note(phb, "job-A", "done")
    ok(first == ["todo"] and [s["state"] for s in phb["steps"] if s["k"] == "note"] == ["done"],
       "D1: a partner's verdict leaves the item's record step alone; the item's own sets it",
       repr((first, phb["steps"])))
    rows = [dict(id="f1", lane="fetch", phb=row("job-A", "job-B")),
            {"id": "job-A", "lane": "install", "state": "queued"},
            {"id": "job-B", "lane": "install", "state": "error"}]
    out = S._phb_settle_notes(rows)
    ok([s["state"] for s in out[0]["phb"]["steps"] if s["k"] == "note"] == ["todo"],
       "...a partner's install that failed does not settle it either", repr(out[0]["phb"]))
    srv = make_server()
    q = srv.queue
    for _ in range(2):
        q.add({"name": "RArch", "kind": "fetch", "lane": "fetch", "console": "",
               "phb": row("job-J", "job-K")})
    q._phb_note_step("job-J", "done")
    ok(all([s["state"] for s in t["phb"]["steps"] if s["k"] == "note"] == ["done"]
           for t in q.tasks.values() if t.get("lane") == "fetch"),
       "...and both rows that joined one install read its verdict",
       repr([t.get("phb") for t in q.tasks.values()])[:300])
    # A JOINED INSTALL THE GAMES GRID STARTED has no facts recorded; its verdict still reaches the
    # row that joined it.
    srv = make_server()
    q = srv.queue
    q.add({"name": "RArch", "kind": "fetch", "lane": "fetch", "console": "",
           "phb": row("job-G", "job-H")})
    stub(P, "live_catalog", catalogue([RARCH]))
    stub(P, "local_path", lambda cfg, x: _PKG)
    stub(P, "known_versions", lambda root=None: {_PKG_SHA: {"version": "rarch-v1.22.2-15"}})
    stub(P, "note_taken_on_console", lambda b, it, tag, **kw: True)
    stub(P, "console_json", lambda *a, **k: (0, None))
    try:
        q._finished_installing({"id": "job-G", "console": "ps4", "title_id": "BGEN00070"})
        t = next(x for x in q.tasks.values() if x.get("lane") == "fetch")
        end = time.time() + 3
        while time.time() < end and [s["state"] for s in t["phb"]["steps"]
                                     if s["k"] == "note"] != ["done"]:
            time.sleep(0.02)
    finally:
        unstub()
    ok([s["state"] for s in t["phb"]["steps"] if s["k"] == "note"] == ["done"],
       "...including one that joined an install nobody recorded facts for", repr(t["phb"]))


def t_download_counts_bytes():
    """D1: a download says how many bytes came down and under which name, for its step's own
    sentence - the size a release read off GitHub's own page cannot state."""
    wd = tempfile.mkdtemp(prefix="pms-count-")
    cfg = {"payloads": {"source": wd}}
    item = {"id": "omnipad-ps5", "title": "OmniPad PS5", "kind": "payload", "platform": "PS5",
            "dest_dir": "Payloads/PS5/OmniPad"}

    def fake_fetch(url, part, **kw):
        with io.open(part, "wb") as f:
            f.write(b"\x7fELF" + b"\x00" * 1996)
        return True, 2000, {"lane": "py"}
    stub(P, "fetch_file", fake_fetch)
    stub(P, "source_root", lambda c: wd)
    try:
        info = {}
        okd, msg, _v = P.download_asset(cfg, item, {"name": "OmniPad-PS5-1.0.4.elf", "url": "u"},
                                        log=lambda m: None, info=info)
    finally:
        unstub()
    ok(okd and info.get("bytes") == 2000 and info.get("name") == "OmniPad-PS5-1.0.4.elf",
       "D1: a download records its byte count and its name for the step's sentence", repr(info))


def t_mirror_refresh_and_outcome():
    """D1.1 (amended by 0.6) and D2: while a console's own job runs, this PC reads that console
    again at most every 3 s, in the background, so the dock moves with no panel open; the mirror
    carries the job's tag, outcome, staged_how and next as the console's own row does; a stale ✕
    is answered in words; a job dismissed on the console is gone here too."""
    srv = make_server()
    job = {"id": 7, "state": "downloading", "item": "ps4mount", "platform": "PS5", "pct": 42,
           "done": 10, "total": 20, "ended": 0, "steps": [{"k": "download", "state": "doing"}]}
    cst = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=job))
    cst["answered"] = True
    srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 5, None, None, None, cst, False)}
    asked = []
    after = dict(job, pct=60, done=12)
    stub(P, "console_state", lambda ip, timeout=6.0, **kw: (
        asked.append(ip) or P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=after))))
    stub(P, "live_catalog", catalogue([{"id": "ps4mount", "platform": "PS5", "title": "PS4Mount",
                                        "kind": "payload"}]))
    stub(P, "console_record", lambda *a, **k: True)
    h = S._DetachedHandler(srv)
    try:
        rows = h._pl_console_rows()
        end = time.time() + 3
        while time.time() < end and not asked:
            time.sleep(0.02)
        time.sleep(0.2)
        n1 = len(asked)
        rows2 = h._pl_console_rows()
        time.sleep(0.2)
        n2 = len(asked)
        ok(rows and n1 == 1 and n2 == 1 and rows2 and rows2[0].get("pct") == 60,
           "D1.1: a running console job is read again in the background, at most every 3 s",
           repr((n1, n2, [r.get("pct") for r in rows2])))
        done = dict(job, state="done", pct=100, ended=int(time.time()), tag="v0.7.0",
                    outcome="staged", staged_how="idle", next="restart")
        c2 = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=done))
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 5, None, None, None, c2, False)}
        del asked[:]
        rows = h._pl_console_rows()
        time.sleep(0.2)
        phb = (rows[0] if rows else {}).get("phb") or {}
        ok((phb.get("tag"), phb.get("outcome"), phb.get("staged_how"), phb.get("next")) ==
           ("v0.7.0", "staged", "idle", "restart") and not asked,
           "D2: the mirror says how the console's job ended, as the console's own row does, and "
           "an ended job is not read again", repr((phb, asked)))
        c3 = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=dict(job, outcome="staged")))
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, c3, False)}
        rows = h._pl_console_rows()
        ok(rows and rows[0]["phb"].get("outcome") == "",
           "...a job still running has no outcome yet", repr(rows[:1]))
        c4 = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=dict(done, dismissed=True)))
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, c4, False)}
        ok(not h._pl_console_rows(), "...and a job dismissed on the console is gone here too")
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
            409, {"ok": False, "error": "not_current_job"}))
        d = _doc(h._pl_console_row_verb("ps5", 7, "cancel"))
        ok(d.get("ok") is False and d.get("message") == ("That download had already finished on "
                                                         "the console, so nothing was stopped."),
           "D1.1: a cancel on a row the console has moved past is answered in words, not a code",
           repr(d))
    finally:
        unstub()


def t_mirror_miss_and_single_flight():
    """D1.1: one missed read keeps the running console job on the dock (it is still an answer at
    most 30 s old) - one older than that is gone - and a read still in flight is never doubled."""
    job = {"id": 9, "state": "downloading", "item": "ps4mount", "platform": "PS5", "pct": 30,
           "done": 3, "total": 10, "ended": 0, "steps": []}
    stub(P, "live_catalog", catalogue([{"id": "ps4mount", "platform": "PS5", "title": "PS4Mount",
                                        "kind": "payload"}]))
    try:
        for age, shown in ((5, True), (40, False)):
            srv = make_server()
            cst = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=job))
            cst.update(answered=False, age_s=age)
            srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 1, None, None, None, cst,
                                                      False)}
            srv._pl_job_refreshing = {"ps5": time.time()}     # no read from here
            rows = S._DetachedHandler(srv)._pl_console_rows()
            ok(bool(rows) == shown,
               "D1.1: a missed read %d s after the last good one %s the job's row" % (
                   age, "keeps" if shown else "drops"), repr(rows)[:200])
        # TWO ANSWERS HELD FOR ONE ADDRESS (one read before the platform was known): the newer one
        # is the row's, whichever was stored first.
        srv = make_server()
        new = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=dict(job, pct=70)))
        old = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=dict(job, pct=20)))
        new["answered"] = old["answered"] = True
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 1, None, None, None, new, False),
                               "|10.250.0.5": (time.time() - 20, None, None, None, old, False)}
        srv._pl_job_refreshing = {"ps5": time.time()}
        rows = S._DetachedHandler(srv)._pl_console_rows()
        ok(rows and rows[0].get("pct") == 70,
           "D1.1: of two answers held for one console the newer is the row's", repr(rows)[:200])
        srv = make_server()
        cst = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=job))
        cst["answered"] = True
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 5, None, None, None, cst, False)}
        asked = []

        def slow(ip, timeout=6.0, **kw):
            asked.append(ip)
            time.sleep(0.6)
            return None
        stub(P, "console_state", slow)
        h = S._DetachedHandler(srv)
        h._pl_console_rows()
        time.sleep(0.15)
        h._pl_console_rows()
        h._pl_console_rows()
        time.sleep(0.15)
        n_during = len(asked)
        end = time.time() + 3
        while time.time() < end and (getattr(srv, "_pl_job_refreshing", None) or {}).get("ps5"):
            time.sleep(0.02)
        ok(n_during == 1, "D1.1: while one read of a console is in flight no second one starts",
           repr(asked))
    finally:
        unstub()


def t_bundled_get_delivers():
    """C1/C2: a Get that delivers the one item this app carries (the Internet Browser) is one
    download row that copies it into the folder and then delivers it - and that row's step says
    what came in, never "send it from its tile"; a Get that only fetches answers as in 3.99.4."""
    br = {"id": "MOUU12023", "kind": "homebrew", "platform": "PS5", "title_id": "MOUU12023",
          "title": "Internet Browser", "shape": "pkg", "ext": ".pkg", "bundled": "seed/x.pkg",
          "repo": None, "have": False}
    srv = make_server()
    seeded = []
    stub(P, "live_catalog", catalogue([br]))
    stub(P, "seed_bundled", lambda cfg, it, log=None: (seeded.append(it.get("id"))
                                                       or (True, "Internet Browser is in your "
                                                                 "folder.")))
    stub(P, "console_state", fake_console_state)
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {})
    h = S._DetachedHandler(srv)
    h._pl_reregister = lambda: None
    try:
        q = _doc(h._payloads_get({"id": "MOUU12023", "platform": "PS5", "async": 1, "deliver": 1,
                                  "console": "ps5"}))
        rows = [t for t in srv.queue.snapshot() if t.get("lane") == "fetch"]
        seeded_at_press = list(seeded)
        j = _doc(h._payloads_get({"id": "MOUU12023", "platform": "PS5", "_job": 1, "deliver": 1}))
        plain = _doc(h._payloads_get({"id": "MOUU12023", "platform": "PS5"}))
    finally:
        unstub()
    thn = ((rows[0].get("fetch") or {}).get("then") or []) if rows else []
    ok(q.get("ok") and q.get("job_id") and len(rows) == 1 and not seeded_at_press
       and [e.get("what") for e in thn] == ["deliver"]
       and (thn[0].get("body") or {}).get("console") == "ps5",
       "C2: a delivering Get of the carried browser is one row that delivers it to the console",
       repr((q, thn, seeded_at_press))[:400])
    ok(j.get("ok") and j.get("download_msg") == "Internet Browser is in your folder."
       and "from its tile" not in str(j.get("message")),
       "...whose step says it is in the folder, never 'send it from its tile'", repr(j))
    ok(str(plain.get("message")).endswith("Send it to a console from its tile."),
       "...while a Get that only fetches keeps that sentence (3.99.4)", repr(plain))


def t_joined_row_reads_an_early_verdict():
    """D1: a second row that joined an install reads its verdict even when the verdict landed
    before that row's own steps were written (its delivery answered after the install ended)."""
    srv = make_server()
    q = srv.queue
    q.add({"name": "RArch", "kind": "fetch", "lane": "fetch", "console": "",
           "phb": {"steps": [{"k": "install", "console": "ps4", "state": "queued",
                              "child": "job-E"}, {"k": "note", "console": "ps4",
                                                  "state": "todo"}]}})
    q._phb_note_step("job-E", "done")
    late = []
    for ident in ("BGEN00070", "rarch-again"):
        # (two rows, so the verdict must be read by each, not taken by the first)
        S.queue_fetch(srv, {"id": ident, "platform": "PS4", "title": "RArch"}, "update",
                      {"deliver": 1}, then=[{"what": "deliver", "body": {"id": ident,
                                                                         "console": "ps4"}}],
                      targets=["ps4"])
        late.append(q.tasks[q.order[-1]])
    stub(S._DetachedHandler, "_payloads_update", lambda self, body: {
        "ok": True, "tag": "rarch-v1.22.2-16", "sha256": "ab" * 32, "proven": True,
        "skipped": True})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: {
        "ok": True, "outcome": "delivered",
        "steps": [{"k": "install", "state": "queued", "child": "job-E", "why": "joined"},
                  {"k": "note", "state": "todo"}]})
    try:
        for t in late:
            q._run_fetch(t)
    finally:
        unstub()
    ok(all([s.get("state") for s in t["phb"]["steps"] if s.get("k") == "note"] == ["done"]
           for t in late),
       "D1: rows that joined an install read its verdict even when it came first",
       repr([t["phb"]["steps"] for t in late])[:400])


def t_mirror_says_the_consoles_error():
    """CONTRACT 0.7.1: the A1 job carries `n` (the file it lands under) and `err` (a failed job's own
    sentence). A mirrored console row that failed says that sentence instead of the fixed "The
    console's download did not finish"; a console that sends none, or only a reason's code, keeps
    the fixed sentence; a job that has not failed says what it is doing whatever err holds."""
    srv = make_server()
    stub(P, "live_catalog", catalogue([{"id": "PPSA99810", "platform": "PS5", "title": "PSBox",
                                        "kind": "homebrew"}]))
    h = S._DetachedHandler(srv)
    said = "There is not enough free space on the console for it"
    base = {"id": 7, "state": "error", "item": "PPSA99810", "platform": "PS5", "pct": 30,
            "done": 3, "total": 9, "ended": int(time.time()) - 30,
            "steps": [{"k": "download", "state": "error"}], "outcome": "failed",
            "n": "PPSA99810.zip", "err": said}

    def row(job):
        cst = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=job))
        cst["answered"] = True
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, cst, False)}
        rows = h._pl_console_rows()
        return cst, (rows[0] if rows else {})

    try:
        cst, r = row(base)
        ok((cst.get("job") or {}).get("n") == "PPSA99810.zip"
           and (cst.get("job") or {}).get("err") == said,
           "console_state parses the A1 job's n and err (CONTRACT 0.7.1)", repr(cst.get("job")))
        ok(r.get("state") == "error" and r.get("msg") == said,
           "a mirrored console row that failed says the console's own sentence", repr(r)[:300])
        for label, err in (("no err", ""), ("only a reason's code", "no-space"),
                           ("only spaces", "   ")):
            _c, r = row(dict(base, err=err))
            ok(r.get("msg") == "The console's download did not finish",
               "...and with %s, the sentence it always had" % label, repr(r.get("msg")))
        _c, r = row(dict(base, err=None))
        ok(r.get("msg") == "The console's download did not finish",
           "...an older console that sends no err at all keeps it too", repr(r.get("msg")))
        _c, r = row(dict(base, state="downloading", ended=0, outcome=""))
        ok(r.get("msg") == "Downloading on the console",
           "...and a job that has not failed says what it is doing, whatever err holds",
           repr(r.get("msg")))
    finally:
        unstub()


def t_reason_code_is_never_a_sentence():
    """A console's reason code ("did-not-come-back") is never printed as words on the PC lane: the
    one test (payloads.is_reason_code) is the page's qStepsTip test, character for character, and
    every funnel a console's words reach a step or a toast through drops it for its own sentence."""
    html = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    at = html.find("function qStepsTip(")
    body = html[at:html.find("\n}\n", at)] if at >= 0 else ""
    import re as _re
    m = _re.search(r"!/(\^[^/]*\$)/\.test\(String\(s\.msg\)\)", body)
    ok(bool(m) and m.group(1) == P._REASON_CODE_RE.pattern,
       "payloads' reason-code test is the page's qStepsTip test, character for character",
       repr((m.group(1) if m else None, P._REASON_CODE_RE.pattern)))
    at = html.find("function phbSaid(")
    body = html[at:html.find("\n}\n", at)] if at >= 0 else ""
    m = _re.search(r"/(\^[^/]*\$)/\.test\(s\)", body)
    ok(bool(m) and m.group(1) == P._REASON_CODE_RE.pattern,
       "...and so is phbSaid's, the guard of every console-lane toast on the page",
       repr((m.group(1) if m else None, P._REASON_CODE_RE.pattern)))
    for text, code in (("game-running", True), ("did-not-come-back", True), ("busy", True),
                       ("not-installed", True), ("2121", True), ("A game is running", False),
                       ("Game-running", False), ("game running", False), ("game--running", False),
                       ("-x", False), ("", False), ("game-running.", False)):
        ok(P.is_reason_code(text) is code, "%r is %sa reason's code" % (text, "" if code else "not "))
    ok(P.console_sentence("did-not-come-back", "It was not restarted.") == "It was not restarted."
       and P.console_sentence("  It did not come back  ", "x") == "It did not come back"
       and P.console_sentence(None, "y") == "y" and P.console_sentence(" busy ") == "",
       "console_sentence keeps the console's words and drops a code or nothing for the fallback")
    ok(S._pl_sentence("did-not-come-back") == "" and
       S._pl_sentence("It did not come back") == "It did not come back.",
       "a step's console sentence is never a code with a full stop added",
       repr((S._pl_sentence("did-not-come-back"), S._pl_sentence("It did not come back"))))
    res = {"steps": [], "next": ""}
    S._DetachedHandler(make_server())._pl_restart_left(
        res, {"restart": "failed", "why": "did-not-come-back", "message": "did-not-come-back"}, False)
    st = (res["steps"] or [{}])[-1]
    ok(st.get("state") == "error" and st.get("msg") == "It was not restarted - start it from its tile.",
       "a failed restart whose console sent only a code says this PC's own sentence",
       repr(res["steps"]))


def t_send_restart_code_is_not_said():
    """A Send to a running payload whose restart did not come back says the console's own sentence,
    or - when the console answered with a bare code - this PC's ("It did not come back - start it
    from its tile"), on both paths: the 3.99.5 PS5's own worker and an older PS5 restarted from
    here. "Sent ftpsrv. did-not-come-back." is never the toast."""
    srv = make_server()
    it = {"id": "ftpsrv-ps5", "kind": "payload", "platform": "PS5", "file": "ftpsrv-ps5.elf",
          "title": "ftpsrv", "on_update": "restart", "port": 2121, "version": "1.16"}
    b = srv.fleet.bridge("ps5")
    h = S._DetachedHandler(srv)
    stub(P, "deploy_payload", lambda *a, **k: {"ok": True, "bytes": 10, "restart": "started",
                                               "rid": 3, "staged": "/data/x/ftpsrv-ps5.elf"})
    try:
        for api2, said in ((2, "did-not-come-back"), (0, "did-not-come-back"),
                           (2, "It is not in Payload Manager's list")):
            rr = {"state": "failed", "why": "did-not-come-back", "msg": said}
            stub(P, "poll_restarted", lambda ip, rid, **k: dict(rr))
            b.restart_payload = lambda stem, path: dict(rr)
            d = _doc(h._pl_send_deployed(b, it, {"api": api2, "game": "", "busy": 0},
                                         {"running": True, "autoload": False}, "send", {}))
            want = ("Sent ftpsrv. It did not come back - start it from its tile."
                    if said == "did-not-come-back" else "Sent ftpsrv. %s." % said)
            ok(d.get("message") == want,
               "a Send's failed restart says %s (%s console)" % (
                   "this PC's sentence for a bare code" if said == "did-not-come-back"
                   else "the console's own sentence", "3.99.5" if api2 else "older"),
               repr(d.get("message")))
    finally:
        try:
            del b.restart_payload
        except AttributeError:
            pass
        unstub()


def t_writers_name_an_unmarked_copy():
    """A7.1 for WRITERS: where the console marks no copy of a stem primary (a layout-1 slot Payload
    Manager's autoload does not name), the con block has none - but a writer still needs a file
    name. deploy_payload's pm=, gh_copy and ours' hand-over name the first copy the console listed
    (payloads._write_target): the console's own staging decides the slot. The helper writer is
    strict, as the page's phbConsoleHelpers is: the slot the console marks, else the helper's own
    name - never an old copy nobody starts."""
    # deploy_payload: pm= is the unmarked copy's own file name
    elf = _elf("ps4mount.elf", b"\x05" * 400)
    pm_rows = [{"n": "ps4mount", "slot": "ps4mount", "f": "ps4mount-old.elf", "layout": 1,
                "primary": False, "s": 9, "m": 1, "sha": "ab" * 32, "rv": "v0.4.0", "vf": "known"}]
    cst5 = P.parse_console_doc(api2_answer("PS5", "cid5", {"pm": pm_rows}))
    calls = []
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
        calls.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped", "steps": []})))
    try:
        it = {"id": "ps4mount", "kind": "payload", "platform": "PS5", "file": "ps4mount.elf",
              "title": "PS4Mount"}
        r = P.deploy_payload(FakeBridge(CFG["consoles"][0], "PS5"), CFG, it, cst5, src=elf)
    finally:
        unstub()
    ap = [c for c in calls if c.startswith("/api/payloads/apply")]
    ok(r.get("ok") and ap and "pm=ps4mount-old.elf" in ap[0],
       "A7.1 writers: deploy_payload names the copy the console listed when none is marked primary",
       repr((r.get("message"), ap))[:300])
    # gh_copy: the first GoldHEN copy listed, not the item's own file name
    gh_rows = [{"n": "ftpsrv", "f": "ftpsrv-old.elf", "primary": False, "s": 9, "m": 1,
                "sha": "cd" * 32, "rv": "", "vf": ""},
               {"n": "ftpsrv", "f": "ftpsrv.elf", "primary": False, "s": 9, "m": 2,
                "sha": "ce" * 32, "rv": "", "vf": ""}]
    cst4 = P.parse_console_doc(api2_answer("PS4", "cid4", {"gh": gh_rows}))
    got = P.gh_copy(None, cst4, {"id": "ftpsrv", "platform": "PS4", "file": "ftpsrv-ps4.elf"})
    ok(got == "ftpsrv-old.elf",
       "...gh_copy names the first GoldHEN copy listed when none is marked primary", repr(got))
    # ours' hand-over on a PS5: the unmarked copy's own path is loaded
    ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True,
            "file": "PKG-MUTANT-SHOP.elf", "title": "PKG MUTANT SHOP", "have": True}
    srv = make_server()
    b5 = FakeBridge2(srv.fleet.consoles[0], "PS5")
    srv.fleet.bridges["ps5"] = b5
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"pm": [
        {"n": "pkg-mutant-shop", "slot": "shop-old", "f": "PKG-MUTANT-SHOP.elf", "layout": 1,
         "primary": False, "s": 9, "m": 1, "sha": "ef" * 32, "rv": "3.99.6", "vf": "embedded"}]},
        shop_version="3.99.5")
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([ours]))
    stub(P, "ours_source", lambda cfg, it: (None, ""))
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_restart(
            {"id": "pkg-mutant-shop", "platform": "PS5", "console": "ps5", "confirm": 1}))
    finally:
        unstub()
    want = "%s/shop-old/PKG-MUTANT-SHOP.elf" % P.PLDMGR_DIR
    ok(d.get("ok") and b5.pm.loaded == [want],
       "...ours' hand-over loads the copy the console listed when none is marked primary",
       repr((d, b5.pm.loaded))[:300])
    # the helper writer: never under an old copy nobody starts
    gdir = tempfile.mkdtemp(prefix="pms-helper-strict-")
    app = os.path.join(gdir, "PPSA99203")
    os.makedirs(app)
    with io.open(os.path.join(app, "eboot.bin"), "wb") as f:
        f.write(b"EBOOT")
    with io.open(os.path.join(gdir, "PS5SXHelper.elf"), "wb") as f:
        f.write(b"\x7fELF" + b"\x03" * 100)
    hit = {"id": "PPSA99203", "kind": "homebrew", "platform": "PS5", "title": "PS5SX2",
           "title_id": "PPSA99203", "shape": "folder", "extras": [{"asset": "PS5SXHelper",
                                                                   "ext": ".elf"}]}
    srv = make_server()
    applies = []
    cst = P.parse_console_doc(api2_answer("PS5", "cid5", {"live_asked": ["ps5sxhelper"], "pm": [
        {"n": "ps5sxhelper", "slot": "helper", "f": "helper.elf", "layout": 1, "primary": False,
         "s": 9, "m": 1, "sha": "77" * 32, "rv": "", "vf": ""}]}))
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
        applies.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped",
                                       "steps": []})))
    stub(P, "local_path", lambda cfg, x: app)
    stub(P, "known_versions", lambda root=None: {})
    try:
        res = {"steps": [], "outcome": "", "next": "", "staged_how": "", "helper": "",
               "ids": [], "bytes": 0, "message": ""}
        S._DetachedHandler(srv)._pl_deliver_extras(srv.fleet.bridges["ps5"], hit, cst, "ps5",
                                                   "vk-285-177", "PC", {}, res)
    finally:
        unstub()
    hs = [s for s in res["steps"] if s.get("k") == "helpers"]
    ap = [a for a in applies if a.startswith("/api/payloads/apply")]
    ok(hs and hs[0].get("msg") == "PS5SXHelper.elf" and res.get("helper") == "PS5SXHelper.elf"
       and ap and "pm=PS5SXHelper.elf" in ap[0],
       "...and a helper lands under its own name, never under an old copy nobody marked",
       repr((hs, res.get("helper"), ap))[:400])


def main():
    for fn in (t_deliver_payload_apply, t_ps4_own_copy_c6, t_ours_ps4_by_name,
               t_resolve_and_install_target,
               t_child_facts_written,
               t_add_or_join,
               t_run_fetch_cancel_and_retry, t_step0_no_place_no_partners, t_reinstall_rows,
               t_install_reinstall_is_narrow, t_list_a6, t_queue_mirror, t_release_route,
               t_walk_back_and_marker,
               t_download_steps_and_extras, t_jailbreak_press, t_row_states_and_retry,
               t_helper_delivery, t_pc_busy, t_csig_held_while_naming, t_downgrade_guards,
               t_run_and_send, t_restart_press, t_signals_e3, t_teach, t_sweep_max_age,
               t_note_carries_eboot, t_deploy_skips_named_bytes, t_console_state_sig,
               t_never_answered_is_cached, t_updates_pending_uses_pc_busy,
               t_silent_console_old_keys, t_ours_staged_how, t_press_ids,
               t_pc_ahead_behind_shape, t_restart_left_out_is_a_step,
               t_record_step_at_the_verdict,
               t_pending_row_kept, t_restart_failure_says_why, t_download_step_sentence,
               t_get_own_numbers_not_kept,
               t_second_press_joins, t_folder_space_real, t_data_files_step,
               t_copy_answer_rename, t_partners_on_deliver, t_needs_in_row,
               t_verdict_refreshes, t_two_roots_parse, t_record_steps_per_item,
               t_download_counts_bytes, t_mirror_refresh_and_outcome,
               t_mirror_miss_and_single_flight, t_bundled_get_delivers,
               t_joined_row_reads_an_early_verdict, t_mirror_says_the_consoles_error,
               t_reason_code_is_never_a_sentence, t_send_restart_code_is_not_said,
               t_writers_name_an_unmarked_copy):
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            ok(False, "%s ran" % fn.__name__, repr(e))
        finally:
            unstub()
    print("test_pl_deliver: %s (%d checks)" % ("FAIL" if fails else "OK", n[0]))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
