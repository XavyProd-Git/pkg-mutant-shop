# -*- coding: utf-8 -*-
# PERTURBED: the fPKG note decided by this app's own folder copy, or by the slot alone -> J: what runs decides before the slot, and this app's own folder copy never does
# PERTURBED: the console's verdict is not adopted (_adopt_console_identity returns at once) -> A: a tid-less PS5 package reaches playable 100 with the title the console named
# PERTURBED: the no-identity stop removed (the 3.99.5 loop runs for a task with no title) -> B: no identity -> submitted within seconds, B: no identity -> the bar never shows 99
# PERTURBED: the transfer phase never reads the console's bgft row -> C: a PS5 transfer shorter than the file reaches playable, never transfer_stalled
# PERTURBED: the size proofs use the file's size (row length and install size ignored) -> D: a PS5 package with 3% container overhead reaches playable
# PERTURBED: the promote phase ends 2100 s after it began, whatever moves -> E: a bgft row moving for 50 minutes reaches playable, not install_unconfirmed
# PERTURBED: the PS5 path taken by every task (is_ps5_package_task always True) -> F: a CUSA task on a PS5 never enters the PS5 package phases (it ends playable on 3.99.5's loop), F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (success), F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (stalled transfer), F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (never confirmed), F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (add-on), H: a PS4 task whose last write raised after max == total leaves the transfer phase as 3.99.5
# PERTURBED: the transfer phase leaves only on a terminal bgft status -> G: a row at its full length with status 1009 for five minutes, then 1036, is playable and never stalled
# PERTURBED: _install no longer reads the header of a package with no title id -> I: a tid-less PS5 package is never offered to a PS4
# PERTURBED: the fPKG note ignores the firmware -> J: the fPKG note appears only on 12.00 or newer
# PERTURBED: the fPKG note ignores the wrapper -> J: the fPKG note never on a PS4 package
# PERTURBED: _run_console_local does not adopt the content id the console reports -> K: the console-local lane adopts the content id the console reports
# PERTURBED: install_job_rows drops the rowid tie-break -> rows: install_job_row is 3.99.5's row for every title, ties included, rows: install_job_row is install_job_rows()[tid], the newest row - the later insert winning a last_updated tie
# PERTURBED: the header is not read at hand-off (_identity_from_header returns at once) -> L: a job queued without a title id takes it from its package header
# PERTURBED: PS5_APP_PKG_PROVES_DONE ignored (3.99.5's app.pkg proof whenever this install's row was not seen) -> P: with bgft.db never readable, app.pkg + registration is no proof while PS5_APP_PKG_PROVES_DONE is False
# PERTURBED: the app.pkg proof taken although this install's own row was seen -> P: while this install's own row is at work, a full-size app.pkg and a registered title are not done (every read answers; also with the H1 switch on), P: ...nor after one failed bgft read mid-install (a read that finds no row, a read that fails)
# PERTURBED: the app.pkg proof removed altogether -> P: ...and is one once H1 turns PS5_APP_PKG_PROVES_DONE on (the switch works)
# PERTURBED: PS5_APP_PKG_PROVES_DONE ships True -> P: PS5_APP_PKG_PROVES_DONE ships False
# PERTURBED: a stale finished row taken for this install's when the snapshot could not be read (3.99.5's differs-from-None) -> P: the finished row of an earlier install is never this install's (the snapshot could not be read), T: ...while with a snapshot that could not be read that first row is only a baseline
# PERTURBED: an unreadable snapshot leaves no row fresh (3.99.5's _bgft_before_ok) -> Q: a tid-less job whose bgft snapshot could not be read still follows the console's row to the end
# PERTURBED: a snapshot that read no row is only a baseline again (the judge ignores that it was read) -> T: a tid-less job whose snapshot read no row for the title ends bgft_failed at the first read, T: a PS5 package job with a title id whose snapshot read no row ends bgft_failed at the first read, with the fPKG note, T: a small PS5 package finished before the first read (its snapshot read no row) is playable at once
# PERTURBED: the adoption does not pass on that the snapshot was read -> T: a tid-less job whose snapshot read no row for the title ends bgft_failed at the first read
# PERTURBED: a PS5 package job with a title id snapshots through install_job_row again (no row looks unreadable) -> T: a PS5 package job with a title id whose snapshot read no row ends bgft_failed at the first read, with the fPKG note, T: ...its snapshot is every row (install_job_rows), never install_job_row, T: a small PS5 package finished before the first read (its snapshot read no row) is playable at once
# PERTURBED: the titled snapshot read once (no second try) -> T: a PS5 package job's snapshot is read again when bgft.db does not answer the first time
# PERTURBED: every task with a title id snapshots every row (the 3.99.5 read replaced) -> T: a CUSA task on a PS5 still takes 3.99.5's snapshot (install_job_row, not every row), F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (success)
# PERTURBED: the titled snapshot taken for an external mirror too -> T: a PS5 package from an external mirror keeps 3.99.5's snapshot (install_job_row)
# PERTURBED: the snapshot read once (no second try) -> Q: the snapshot is read again when bgft.db does not answer the first time
# PERTURBED: any change of the console's row counts as progress again (its timestamp included) -> Q: a row whose timestamp alone changes is no progress - the transfer stalls as 3.99.5's did
# PERTURBED: row progress no longer resets the transfer's stall counter -> Q: a console row that keeps progressing while this PC's counter stands still is not a stall
# PERTURBED: the PS5 transfer phase has no ceiling -> Q: the PS5 transfer phase ends after 24 hours whatever the row does
# PERTURBED: the blind clock lowers what a row raised -> Q: the PS5 bar never steps back (a failed read after the row reached its length)
# PERTURBED: a fresh failed row no longer ends the promote phase -> R: a fresh failed row while the PS5 installs ends the install at once, with the fPKG note
# PERTURBED: a fresh failed row no longer ends the transfer phase -> R: a fresh failed row while the PS5 downloads ends the transfer at once
# PERTURBED: the snapshot taken for an external mirror too -> S: a package from an external mirror is not followed, so nothing is asked for its snapshot
# PERTURBED: the header read at hand-off on a PS4 too -> A6.2: a PS4 task with no title id never takes one from the package header, A6.2: a PS4 task with no title id runs exactly as in 3.99.5 (the header is not read)
# PERTURBED: _run_console_local takes no snapshot before the hand-off -> A6.11: the console-local lane judges a title it learns against the snapshot taken before the hand-off
# PERTURBED: the bar is drawn from the console's row alone -> A: the bar moves while the console's row stands at 0 bytes (it is written only when its status changes)
# PERTURBED: what was sent is counted from nothing, whatever the row already holds -> A: a continued download goes on from what the console's row already holds
"""Gate: a PS5 package's install follows the console to 100%, and nothing else changed (4.0.0).

    python tools/test_ps5_pkg_verdict.py              the checks (about 10 s)
    python tools/test_ps5_pkg_verdict.py --perturb    every PERTURBED line above, each must go red

WHAT IS HELD (CONTRACT A6, the "stuck at 99%" report):
    A  a PS5 package handed over with no title id (the GTA VI shape) takes the title the console's
       verdict names, follows the console's own bgft row and ends playable at 100
    B  nothing names the title at all -> "submitted" within seconds, never a 35-minute 99%
    C  the console pulls less than the file holds -> the bgft row ends the transfer, no stall
    D  the container is 3% larger than what the console installs -> still proven (the console's
       own length is the reference, not the file)
    E  a bgft row that keeps moving for 50 minutes is followed to the end (evidence, not a clock)
    F  a PS4 package (CUSA) on a PS5 runs the 3.99.5 loop EXACTLY - compared, call for call and
       state for state, with that loop itself (git show 8401f8a:companion/server.py), on the same
       script of console answers: success, a stalled transfer, an install never confirmed, an add-on
    G  a row at its full length still at 1009 for five minutes, then 1036 -> playable, never stalled
    H  a PS4 task whose last write raised after max == total leaves the transfer phase as 3.99.5
    I  _install with no title id and a \\x7FFIH file never sends it to a PS4 (the header decides)
    J  the fPKG note only for a PS5 package refused on 12.00+ with kstuff-lite running there
    K  the console-local lane adopts a content id the console reports; one that reports none
       behaves as 3.99.5 (compared with that loop)
    L  a job queued without a title id takes it from its package header at hand-off
    P  an app.pkg made at full size when the install starts is never "done" on its own: only this
       install's own bgft row, finished, with app.pkg proves a PS5 game - also after a failed read
       and when the newest row after a snapshot that could not be read was an earlier install's;
       3.99.5's app.pkg proof
       only behind PS5_APP_PKG_PROVES_DONE (H1), shipped False
    Q  a snapshot that could not be read is tried again and still lets the console's row decide; a
       row whose timestamp alone changes is no progress (the transfer stalls as 3.99.5's did); a row
       that progresses is; 24-hour ceiling; the bar never steps back
    R  a fresh failed row ends the transfer or the install at once (with the fPKG note)
    T  a snapshot that was READ and held no row makes the first row after the hand-off this install's
       (a refusal at once -> bgft_failed with the fPKG note; a small package already done -> playable),
       with or without a title id; a PS5 package job with a title id reads every row for it (tried
       again when bgft.db does not answer); a CUSA task keeps 3.99.5's install_job_row read
    S  scope: no snapshot for an external mirror; the header is never read for a PS4 task; the
       console-local lane's snapshot before the hand-off is what a learned title is judged against
    rows   install_job_row(tid) is install_job_rows()[tid] and equal to 3.99.5's on a real sqlite file

THE COMPARISONS WITH 3.99.5 need its git history (commit 8401f8a). A copy without it - an archive of
the repository - skips exactly those, each with a printed NOTE, and runs everything else.

NOTHING HERE TOUCHES A CONSOLE: the bridge is a fake whose answers move with a fake clock; the
companion's config, logs and caches live in a temporary folder (test mode).
"""
import importlib.util
import io
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time as _time
import types
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
WORK = tempfile.mkdtemp(prefix="pms-verdict-")
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")
sys.path.insert(0, COMPANION)
sys.path.insert(0, os.path.join(HERE, "fixtures"))

SERVER_PATH = os.path.join(COMPANION, "server.py")
if "--server" in sys.argv:
    SERVER_PATH = sys.argv[sys.argv.index("--server") + 1]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S = _load("server", SERVER_PATH)
import pkg_builder as PB                                              # noqa: E402

REF_COMMIT = "8401f8a"


def _has_history():
    """Is 3.99.5 (REF_COMMIT) in this copy's git history? A copy made from an archive of the
    repository has no history at all; the comparisons with 3.99.5 are then skipped, each with a
    printed note, and every other check still runs."""
    try:
        r = subprocess.run(["git", "-C", ROOT, "cat-file", "-e", REF_COMMIT + "^{commit}"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


HISTORY = _has_history()
SKIPPED = []
# The checks that compare with 3.99.5's own code (from git): skipped, with a note, without its history.
HISTORY_CHECKS = (
    "F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (success)",
    "F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (stalled transfer)",
    "F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (never confirmed)",
    "F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (add-on)",
    "H: a PS4 task whose last write raised after max == total leaves the transfer phase as 3.99.5",
    "H: (the PS4 run itself ended playable - the comparison is not of two failures)",
    "K: a console that reports no content id behaves as 3.99.5",
    "rows: install_job_row is 3.99.5's row for every title, ties included",
    "A6.2: a PS4 task with no title id runs exactly as in 3.99.5 (the header is not read)",
)


def skip(name):
    SKIPPED.append(name)
    print("NOTE %s - skipped: this copy has no git history of 3.99.5 (%s) to compare with"
          % (name, REF_COMMIT))


def git_blob(spec):
    """The bytes of `<commit>:<path>` from this repository's history. Read with `git cat-file --batch`
    (the object name goes in on stdin): reading a file out of git is not starting it."""
    r = subprocess.run(["git", "-C", ROOT, "cat-file", "--batch"], input=(spec + "\n").encode("utf-8"),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    head, _sep, rest = r.stdout.partition(b"\n")
    parts = head.split()
    if len(parts) != 3 or parts[1] != b"blob":
        raise RuntimeError("%s is not in this repository's history (%r)" % (spec, head[:80]))
    return rest[:int(parts[2])]


def load_3995():
    """The 3.99.5 companion, as a module of its own (server3995), from git."""
    raw = git_blob(REF_COMMIT + ":companion/server.py")
    d = os.path.join(WORK, "ref3995")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "server3995.py")
    with open(p, "wb") as f:
        f.write(raw)
    return _load("server3995", p)


if HISTORY:
    try:
        R = load_3995()
        R_ERR = ""
    except Exception as _e:                                           # noqa: BLE001
        R, R_ERR = None, repr(_e)
else:
    R, R_ERR = None, "no git history"

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    if not cond:
        print("FAIL %s\n      %s" % (name, str(detail)[:900]))


# ------------------------------------------------------------------------------------------------ #
# The fake clock and the fake console                                                              #
# ------------------------------------------------------------------------------------------------ #
class FakeClock(object):
    """time.time()/sleep() that never wait; every sleep runs the tick hooks (the served bytes)."""

    def __init__(self, start=1800000000.0, limit=14 * 3600):
        self.now = float(start)
        self.start = float(start)
        self.limit = limit
        self.hooks = []
        self.sleeps = 0

    def time(self):
        return self.now

    def monotonic(self):
        return self.now

    def sleep(self, s):
        self.sleeps += 1
        self.now += max(0.0, float(s))
        if self.now - self.start > self.limit or self.sleeps > 2000000:
            raise RuntimeError("fake clock ran past its limit - the loop never ended")
        for h in self.hooks:
            h(self.now)

    def __getattr__(self, name):
        return getattr(_time, name)


class Script(object):
    """The console's answers as functions of the seconds since the hand-off (None before it)."""

    def __init__(self, **kw):
        self.titles = kw.get("titles", lambda el: [])
        self.row = kw.get("row", lambda tid, el: None)
        self.rows_fn = kw.get("rows")
        self.app_pkg = kw.get("app_pkg", lambda tid, el: None)
        self.verdict = kw.get("verdict", lambda: (True, {"res": "0", "host": "pms-spawn",
                                                         "via": "spawned-process", "content_id": "",
                                                         "rc": "0x00000000"}))
        self.served = kw.get("served", lambda el: (0, 0))
        self.job = kw.get("job", lambda el: {})
        self.status = kw.get("status", lambda el: {})
        self.tids = kw.get("tids", [])

    def rows(self, el):
        if self.rows_fn is not None:
            return self.rows_fn(el)
        out = {}
        for tid in self.tids:
            r = self.row(tid, el)
            if r is not None:
                out[tid] = r
        return out


class FakeBridge(object):
    def __init__(self, clock, script, ps4=False, fw="13.60"):
        self.clock, self.s = clock, script
        self._ps4 = ps4
        self.name = "PS4" if ps4 else "PS5"
        self.ip = "10.255.0.4" if ps4 else "10.255.0.5"
        self.c = {"fw": fw, "platform": "ps4" if ps4 else "ps5", "id": "c1"}
        self.calls = []
        self.t0 = None

    def el(self):
        return None if self.t0 is None else self.clock.now - self.t0

    def _rec(self, *a):
        self.calls.append(a)

    def is_ps4(self):
        return self._ps4

    def kind_label(self):
        return "PS4" if self._ps4 else "PS5"

    def reload_suffix(self):
        return "" if self._ps4 else " from Payload Manager"

    def engine_available(self):
        self._rec("engine_available")
        return True

    def installed_titles(self, force=False):
        self._rec("installed_titles", force)
        return self.s.titles(self.el())

    def install_job_row(self, tid):
        self._rec("install_job_row", tid)
        return self.s.row(tid, self.el())

    def install_job_rows(self):
        self._rec("install_job_rows")
        return self.s.rows(self.el())

    def install_progress(self, tid):
        self._rec("install_progress", tid)
        r = self.s.row(tid, self.el())
        return (r[1], r[2]) if (r and r[2]) else None

    def installed_app_pkg(self, tid):
        self._rec("installed_app_pkg", tid)
        return self.s.app_pkg(tid, self.el())

    def install(self, url, name="", force=False, cancelled=None, pkg=None):
        self._rec("install", url)
        self.t0 = self.clock.now
        return self.s.verdict()

    def engine_job(self):
        self._rec("engine_job")
        return self.s.job(self.el())

    def _shop(self, path, timeout=15):
        self._rec("_shop", path)
        return self.s.status(self.el())

    def install_local_on_console(self, path, name=""):
        self._rec("install_local_on_console", path)
        self.t0 = self.clock.now
        return {"ok": True}

    def invalidate_apps(self):
        pass


def make_queue(mod, bridge, clock, library=None):
    """A Queue of module `mod` with no worker threads, on the fake console and the fake clock."""
    q = mod.Queue.__new__(mod.Queue)
    q.fleet = types.SimpleNamespace(bridge=lambda cid: bridge, ids=lambda: ["c1"])
    q.transfers = {}
    q.cfg = mod.coerce_config(dict(json.loads(json.dumps(mod.DEFAULT_CONFIG)),
                                   device={"id": "t", "name": "t"}))
    q.max_parallel, q.allow_ppc = 1, False
    q.tasks, q.order, q.active = {}, [], set()
    q.lock = threading.Lock()
    q._seq, q._workers = 0, 0
    if library is not None:
        q.library = library
    q.sets = []
    q.finished = []
    _orig = q._set

    def _rec_set(t, **kw):
        q.sets.append(dict(kw))
        return _orig(t, **kw)
    q._set = _rec_set
    q._finished_installing = lambda t: q.finished.append(t.get("title_id"))
    q._pl_cached_cst = lambda b: getattr(q, "cst", None)
    return q


def make_task(**kw):
    t = {"id": "job-1", "name": "Game", "console": "c1", "lane": "install", "state": "claimed",
         "pct": 0, "msg": "", "cancel": False, "url": "http://10.255.0.9:8710/library/game.pkg",
         "key": "game.pkg", "total": 1000000000, "local_progress": True, "progress_url": None,
         "title_id": None, "kind": "base", "content_id": "", "pkg_size": 0, "force": False,
         "relan": False, "source": "companion-lan", "drive": "internal", "hold": False}
    t.update(kw)
    return t


def run_task(mod, t, script, ps4=False, fw="13.60", library=None, cst=None, lane="install",
             limit=14 * 3600):
    """Runs one task through `mod`'s queue. Returns (task, queue, bridge, clock, log lines)."""
    clock = FakeClock(limit=limit)
    br = FakeBridge(clock, script, ps4=ps4, fw=fw)
    q = make_queue(mod, br, clock, library)
    q.cst = cst
    said = []
    saved = (mod.time, mod._real_print, mod.remember_installed)
    mod.time = clock
    mod._real_print = lambda *a, **k: said.append(" ".join(str(x) for x in a))
    mod.remember_installed = lambda tid: said.append("remembered %s" % tid)

    def tick(now):
        if br.t0 is None or not t.get("key"):
            return
        bk = "%s|%s" % (t["key"], br.ip)
        b = q.transfers.get(bk)
        if b is None:
            return
        mx, sent = script.served(now - br.t0)
        b["max"] = mx
        b["total"] = t.get("total") or b.get("total")
        if sent is not None:
            b["sent"] = sent
    clock.hooks.append(tick)
    try:
        if lane == "console-local":
            q._run_console_local(t)
        else:
            q._run(t)
    except Exception as e:                                            # noqa: BLE001
        t["_crash"] = repr(e)
    finally:
        mod.time, mod._real_print, mod.remember_installed = saved
    return t, q, br, clock, said


def pcts(q):
    return [s["pct"] for s in q.sets if "pct" in s]


L = 220640968704                    # GTA VI's bgft length_total, measured
FILE = 221028009318                 # ...and its file


# ------------------------------------------------------------------------------------------------ #
# A, B, C, D, E, G - a PS5 package                                                                #
# ------------------------------------------------------------------------------------------------ #
def t_a_gta_shape():
    cid = "EP1004-PPSA38500_00-GRANDTHEFTAUTO00"
    tid = "PPSA38500"

    def row(t_, el):
        if t_ != tid or el is None or el < 6:
            return None
        if el < 1800:
            return (1009, int(L * min(1.0, el / 1800.0)), L, "2026-11-26T05:%02d" % int(el // 60 % 60))
        return (1036, L, L, "2026-11-26T05:23:20.35Z")
    sc = Script(titles=lambda el: (["CUSA00001"] if (el is None or el < 1900) else ["CUSA00001", tid]),
                row=row, tids=[tid],
                app_pkg=lambda t_, el: (L if (el is not None and el >= 1900) else None),
                verdict=lambda: (True, {"res": "0", "content_id": cid, "rc": "0x00000000"}),
                # The console reads the header near the END first: the highest offset served is at
                # the body end after two seconds, while the bytes actually sent grow with the pull.
                served=lambda el: (L if el > 2 else 0, int(L * min(1.0, el / 1800.0))))
    t, q, br, clock, said = run_task(S, make_task(total=FILE, key="Grand_Theft_Auto_VI.pkg"), sc)
    ok("A: a tid-less PS5 package reaches playable 100 with the title the console named",
       t.get("state") == "playable" and t.get("pct") == 100 and t.get("title_id") == tid
       and t.get("content_id") == cid,
       {k: t.get(k) for k in ("state", "pct", "msg", "title_id", "_crash")})
    down = [s["pct"] for s in q.sets if str(s.get("msg") or "").startswith("Downloading")]
    ok("A: the bar follows the pull, not the tail read (half way shows about half)",
       any(35 <= p <= 55 for p in down) and down and down[0] < 10, down[:3] + down[-3:])
    ok("A: the adoption is logged with the content id",
       any("learned from the console's verdict" in s and tid in s for s in said), said[-6:])
    ok("A: the snapshot before the hand-off was taken (installed titles + every bgft row)",
       ("install_job_rows",) in br.calls and ("installed_titles", True) in br.calls, br.calls[:8])


def t_a2_row_moves_with_its_status():
    """MEASURED (A Game About Digging A Hole, 446 MB, a PS5 on 13.60, 2026-12-03): the
    row is written at 0 bytes when the download starts, at 98.9% when it is nearly over and once more when it
    is done; this PC sent the bytes evenly over 17 s, the read near the file's end first."""
    tid, lt, size = "PPSA30552", 445448192, 446130825

    def row(t_, el):
        if t_ != tid or el is None or el < 1:
            return None
        if el < 17:
            return (1007, 0, lt, "2026-12-03T08:09:11.96Z")
        return (1009, 440729600, lt, "2026-12-03T08:09:28.52Z") if el < 18.5 else (1036, lt, lt, "2026-12-03T08:09:30.02Z")
    sc = Script(row=row, tids=[tid], titles=lambda el: ([tid] if (el is not None and el > 19) else []),
                app_pkg=lambda t_, el: (lt if (el is not None and el > 3) else None),
                verdict=lambda: (True, {"res": "0", "content_id": "EP5049-PPSA30552_00-DIGGINGGAME00000", "rc": "0x00000000"}),
                served=lambda el: (size if el > 0.5 else 0, int(446786185 * min(1.0, el / 17.0))))
    t, q, _br, _c, _s = run_task(S, make_task(title_id=tid, total=size, key="DIGGING_GAME-PPSA30552.pkg"), sc)
    down = [s["pct"] for s in q.sets if str(s.get("msg") or "").startswith("Downloading")]
    ok("A: the bar moves while the console's row stands at 0 bytes (it is written only when its status changes)",
       t.get("state") == "playable" and len(set(down)) >= 8 and any(30 <= p <= 60 for p in down) and down[0] < 15,
       (t.get("state"), down))
    ok("A: ...never backwards, and never past 90 before the row says every byte is in",
       down == sorted(down) and max(down) <= 90, down)


def t_a3_resumed():
    """A download the console continues where it stopped: its row says what it has, and what is sent from then on
    is added to it - not counted from nothing."""
    tid, lt = "PPSA38500", 100000000000

    def row(t_, el):
        if t_ != tid or el is None or el < 3:
            return None
        return (1009, 60000000000, lt, "paused") if el < 600 else (1036, lt, lt, "done")
    sc = Script(row=row, tids=[tid], titles=lambda el: ([tid] if (el and el > 700) else []),
                app_pkg=lambda t_, el: (lt if (el and el > 700) else None),
                served=lambda el: (lt, int(40000000000 * min(1.0, el / 600.0))))
    t, q, _br, _c, _s = run_task(S, make_task(title_id=tid, total=lt), sc)
    down = [s["pct"] for s in q.sets if str(s.get("msg") or "").startswith("Downloading")]
    late = [p for p in down if p >= 54]
    ok("A: a continued download goes on from what the console's row already holds",
       t.get("state") == "playable" and late and 54 <= late[0] <= 56 and any(68 <= p <= 76 for p in down) and max(down) <= 90,
       (t.get("state"), down[:6], down[-6:]))


def t_b_no_identity():
    sc = Script(verdict=lambda: (True, {"res": "0", "content_id": "", "rc": "0x00000000"}),
                served=lambda el: (min(1000000000, int(el * 5e7)), min(1000000000, int(el * 5e7))))
    t, q, br, clock, _said = run_task(S, make_task(), sc)
    ok("B: no identity -> submitted within seconds",
       t.get("state") == "submitted" and t.get("pct") == 0 and clock.now - br.t0 < 10
       and "did not say which game" in str(t.get("msg")),
       {k: t.get(k) for k in ("state", "pct", "msg", "_crash")} if br.t0 else t)
    ok("B: no identity -> the bar never shows 99", 99 not in pcts(q), pcts(q)[-8:])


def t_c_short_transfer():
    tid = "PPSA38500"

    def row(t_, el):
        if el is None or el < 3:
            return None
        if el < 600:
            return (1009, int(L * el / 600.0), L, "u%d" % int(el // 3))
        return (1036, L, L, "done")
    sc = Script(row=row, tids=[tid], titles=lambda el: ([tid] if (el and el > 700) else []),
                app_pkg=lambda t_, el: (L if (el and el > 700) else None),
                served=lambda el: (int(L * min(1.0, el / 600.0)), int(L * min(1.0, el / 600.0))))
    t, q, _br, _c, _s = run_task(S, make_task(title_id=tid, total=FILE), sc)
    ok("C: a PS5 transfer shorter than the file reaches playable, never transfer_stalled",
       t.get("state") == "playable" and t.get("fail_reason") != "transfer_stalled",
       {k: t.get(k) for k in ("state", "pct", "msg", "fail_reason", "_crash")})


def t_d_overhead():
    tid = "PPSA30552"
    lt = int(FILE * 0.97)

    def row(t_, el):
        if el is None or el < 3:
            return None
        return (1036, lt, lt, "done") if el >= 300 else (1009, int(lt * el / 300.0), lt, "u%d" % el)
    sc = Script(row=row, tids=[tid], titles=lambda el: ([tid] if (el and el > 320) else []),
                app_pkg=lambda t_, el: (lt if (el and el > 320) else None),
                served=lambda el: (int(lt * min(1.0, el / 300.0)), int(lt * min(1.0, el / 300.0))))
    t, q, _br, _c, _s = run_task(S, make_task(title_id=tid, total=FILE), sc)
    ok("D: a PS5 package with 3% container overhead reaches playable",
       t.get("state") == "playable" and t.get("pct") == 100,
       {k: t.get(k) for k in ("state", "pct", "msg", "fail_reason", "_crash")})


def t_e_long_install():
    tid = "PPSA38500"

    def row(t_, el):
        if el is None or el < 3:
            return None
        if el < 120:
            return (1009, int(L * el / 120.0), L, "dl%d" % el)
        if el < 120 + 50 * 60:
            return (1009, L, L, "inst%d" % int((el - 120) // 240))     # moves every 4 minutes
        return (1036, L, L, "done")
    sc = Script(row=row, tids=[tid],
                titles=lambda el: ([tid] if (el and el > 120 + 50 * 60 + 10) else []),
                app_pkg=lambda t_, el: (L if (el and el > 120 + 50 * 60 + 10) else None),
                served=lambda el: (int(L * min(1.0, el / 120.0)), int(L * min(1.0, el / 120.0))))
    t, q, _br, _c, _s = run_task(S, make_task(title_id=tid, total=FILE), sc)
    ok("E: a bgft row moving for 50 minutes reaches playable, not install_unconfirmed",
       t.get("state") == "playable" and t.get("fail_reason") != "install_unconfirmed",
       {k: t.get(k) for k in ("state", "pct", "msg", "fail_reason", "_crash")})


def t_g_full_length_1009():
    tid = "PPSA30552"
    lt = 445448192

    def row(t_, el):
        if el is None or el < 3:
            return None
        if el < 60:
            return (1009, int(lt * el / 60.0), lt, "dl%d" % el)
        if el < 60 + 300:
            return (1009, lt, lt, "full")                    # every byte in, still 1009, NOT moving
        return (1036, lt, lt, "done")
    sc = Script(row=row, tids=[tid], titles=lambda el: ([tid] if (el and el > 370) else []),
                app_pkg=lambda t_, el: (lt if (el and el > 370) else None),
                served=lambda el: (int(lt * min(1.0, el / 60.0) * 0.999), int(lt * min(1.0, el / 60.0) * 0.999)))
    t, q, _br, _c, _s = run_task(S, make_task(title_id=tid, total=446130825), sc)
    ok("G: a row at its full length with status 1009 for five minutes, then 1036, is playable and never stalled",
       t.get("state") == "playable" and t.get("fail_reason") != "transfer_stalled",
       {k: t.get(k) for k in ("state", "pct", "msg", "fail_reason", "_crash")})


def t_blind_clock():
    """The blind clock (no fresh row at all) stops at 95 for a PS5 package task."""
    tid = "PPSA30552"
    sc = Script(row=lambda t_, el: None, tids=[tid], titles=lambda el: [],
                served=lambda el: (min(10 ** 8, int(el * 10 ** 7)), min(10 ** 8, int(el * 10 ** 7))))
    t, q, _br, _c, _s = run_task(S, make_task(title_id=tid, total=10 ** 8), sc)
    ok("blind: with no evidence the PS5 bar stops at 95 and ends unconfirmed after 2100 s",
       t.get("state") == "error" and t.get("fail_reason") == "install_unconfirmed"
       and max(p for p in pcts(q) if p != 99) <= 95 and 96 not in pcts(q),
       (t.get("state"), t.get("fail_reason"), sorted(set(pcts(q)))[-6:]))


# ------------------------------------------------------------------------------------------------ #
# P, Q - which row is this install's, and what proves a PS5 game (A6.8, A6.9)                      #
# ------------------------------------------------------------------------------------------------ #
DL = 445448192                       # a PS5 game's install size and bgft length_total
DFILE = 446130825                    # ...and its file
DTID = "PPSA30552"
DCID = "EP5049-PPSA30552_00-DIGGINGGAME00000"


def _dl_row(done_dl=1800, done_inst=3000, gap=None):
    """Downloads to DL by done_dl, installs (1009 at its full length) until done_inst, then 1036.
    gap=(a, b): the reads in that window find no row."""
    def row(t_, el):
        if t_ != DTID or el is None or el < 3:
            return None
        if gap and gap[0] <= el < gap[1]:
            return None
        if el < done_dl:
            return (1009, int(DL * el / float(done_dl)), DL, "dl%d" % int(el // 10))
        if el < done_inst:
            return (1009, DL, DL, "inst%d" % int(el // 60))
        return (1036, DL, DL, "done")
    return row


def _rows_of(row, unreadable=None):
    """rows() for one title; bgft.db cannot be read at all in unreadable=(a, b), nor before the
    hand-off when unreadable == "before"."""
    def rows(el):
        if unreadable == "before" and el is None:
            return None
        if isinstance(unreadable, tuple) and el is not None and unreadable[0] <= el < unreadable[1]:
            return None
        r = row(DTID, el)
        return {DTID: r} if r else {}
    return rows


def _served_until(secs, top=DL):
    return lambda el: (min(top, int(top * el / float(secs))), min(top, int(top * el / float(secs))))


def _prealloc(row, rows=None, served=None):
    """The console registers the title and makes app.pkg at its full size when the install STARTS."""
    return Script(row=row, rows=rows, tids=[DTID], titles=lambda el: [DTID] if (el and el > 5) else [],
                  app_pkg=lambda t_, el: DL if (el and el > 5) else None,
                  verdict=lambda: (True, {"res": "0", "content_id": DCID, "rc": "0x0"}),
                  served=served or _served_until(1800))


def _el(br, clock):
    return None if br.t0 is None else clock.now - br.t0


class _Switch(object):
    def __init__(self, on):
        self.on, self.was = on, None

    def __enter__(self):
        self.was = S.PS5_APP_PKG_PROVES_DONE
        S.PS5_APP_PKG_PROVES_DONE = self.on

    def __exit__(self, *a):
        S.PS5_APP_PKG_PROVES_DONE = self.was


def _ends(sc, task=None, switch=False, **kw):
    with _Switch(switch):
        t, q, br, clock, said = run_task(S, task or make_task(title_id=DTID, total=DFILE), sc, **kw)
    return {"state": t.get("state"), "fail": t.get("fail_reason"), "at": _el(br, clock),
            "msg": t.get("msg"), "crash": t.get("_crash"), "t": t, "q": q, "br": br, "said": said}


def _short(r):
    return dict((k, r[k]) for k in ("state", "fail", "at", "msg", "crash"))


def t_p_prealloc():
    """A6.9: an app.pkg made at full size when the install starts is never 'done' on its own."""
    runs = [_ends(_prealloc(_dl_row()), switch=sw) for sw in (False, True)]
    ok("P: while this install's own row is at work, a full-size app.pkg and a registered title are "
       "not done (every read answers; also with the H1 switch on)",
       all(r["state"] == "playable" and r["at"] >= 3000 for r in runs), [_short(r) for r in runs])
    runs = [_ends(_prealloc(_dl_row(gap=(2000, 2020))), switch=sw) for sw in (False, True)]
    runs += [_ends(_prealloc(_dl_row(), rows=_rows_of(_dl_row(), (2000, 2020))), switch=sw)
             for sw in (False, True)]
    ok("P: ...nor after one failed bgft read mid-install (a read that finds no row, a read that fails)",
       all(r["state"] == "playable" and r["at"] >= 3000 for r in runs), [_short(r) for r in runs])

    def row5(t_, el):
        if t_ != DTID or el is None:
            return None                     # before the hand-off bgft.db cannot be read (_rows_of below)
        if el < 1800:
            return (1036, DL, DL, "an-earlier-install")
        if el < 3000:
            return (1009, DL, DL, "inst")
        return (1036, DL, DL, "done")
    r = _ends(_prealloc(row5, rows=_rows_of(row5, "before")))
    ok("P: the finished row of an earlier install is never this install's (the snapshot could not be read)",
       r["state"] == "playable" and r["at"] >= 3000, _short(r))
    never = Script(row=lambda t_, el: None, rows=lambda el: None, tids=[DTID],
                   titles=lambda el: [DTID] if (el and el > 5) else [],
                   app_pkg=lambda t_, el: DL if (el and el > 5) else None,
                   verdict=lambda: (True, {"res": "0", "content_id": DCID}), served=_served_until(1800))
    task = make_task(title_id=DTID, total=DFILE, install_size=DL, wrapper="fih")
    off = _ends(never, task=dict(task))
    ok("P: with bgft.db never readable, app.pkg + registration is no proof while PS5_APP_PKG_PROVES_DONE "
       "is False", off["state"] == "error" and off["fail"] == "install_unconfirmed", _short(off))
    on = _ends(never, task=dict(task), switch=True)
    ok("P: ...and is one once H1 turns PS5_APP_PKG_PROVES_DONE on (the switch works)",
       on["state"] == "playable" and on["at"] < 2200, _short(on))
    ok("P: PS5_APP_PKG_PROVES_DONE ships False", S.PS5_APP_PKG_PROVES_DONE is False, S.PS5_APP_PKG_PROVES_DONE)


def t_q_snapshot_and_stall():
    # F5: a tid-less job whose snapshot of every bgft row could not be read.
    sc = _prealloc(_dl_row(), rows=_rows_of(_dl_row(), "before"))
    r = _ends(sc, task=make_task(total=DFILE, key="Digging.pkg"))
    ok("Q: a tid-less job whose bgft snapshot could not be read still follows the console's row to the end",
       r["state"] == "playable" and r["at"] >= 3000 and r["t"].get("title_id") == DTID, _short(r))
    tries = {"n": 0}

    def flaky(el):
        if el is None:
            tries["n"] += 1
            return None if tries["n"] == 1 else {}
        return _rows_of(_dl_row())(el)
    r = _ends(_prealloc(_dl_row(), rows=flaky), task=make_task(total=DFILE, key="Digging.pkg"))
    pre = r["br"].calls[:r["br"].calls.index(("install", r["t"]["url"]))] if ("install", r["t"]["url"]) \
        in r["br"].calls else r["br"].calls
    ok("Q: the snapshot is read again when bgft.db does not answer the first time",
       r["t"].get("_bgft_rows_before") == {} and pre.count(("install_job_rows",)) == 2, (pre, _short(r)))
    # F4: a row whose timestamp ticks while nothing moves is not progress.
    tick = Script(row=lambda t_, el: None if (el is None or el < 3) else (1009, DL // 2, DL, "tick%d" % int(el // 30)),
                  tids=[DTID], verdict=lambda: (True, {"res": "0", "content_id": DCID}),
                  served=lambda el: (min(DL // 2, int(DL * el / 600.0)),) * 2)
    r = _ends(tick)
    ok("Q: a row whose timestamp alone changes is no progress - the transfer stalls as 3.99.5's did",
       r["state"] == "error" and r["fail"] == "transfer_stalled" and r["at"] <= 600, _short(r))
    # VP5: the console's row progresses while this PC's counter stands still.
    def row_r(t_, el):
        if t_ != DTID or el is None or el < 3:
            return None
        return (1009, int(DL * el / 400.0), DL, "r%d" % el) if el < 400 else (1036, DL, DL, "done")
    r = _ends(Script(row=row_r, tids=[DTID], titles=lambda el: [DTID] if (el and el > 410) else [],
                     app_pkg=lambda t_, el: DL if (el and el > 410) else None,
                     verdict=lambda: (True, {"res": "0", "content_id": DCID}),
                     served=lambda el: (min(DL // 2, int(DL * el / 120.0)),) * 2))
    ok("Q: a console row that keeps progressing while this PC's counter stands still is not a stall",
       r["state"] == "playable" and r["fail"] != "transfer_stalled", _short(r))
    # F4: a status that keeps changing with nothing transferred ends at the ceiling.
    flip = Script(row=lambda t_, el: None if (el is None or el < 3) else
                  ((1009 if int(el // 30) % 2 == 0 else 1000), DL // 2, DL, "s%d" % int(el // 30)),
                  tids=[DTID], verdict=lambda: (True, {"res": "0", "content_id": DCID}),
                  served=lambda el: (min(DL // 2, int(DL * el / 600.0)),) * 2)
    r = _ends(flip, limit=30 * 3600)
    ok("Q: the PS5 transfer phase ends after 24 hours whatever the row does",
       r["state"] == "error" and r["fail"] == "install_unconfirmed" and "24 hours" in str(r["msg"])
       and 24 * 3600 <= r["at"] < 24 * 3600 + 60, _short(r))
    # F6: the bar never steps back.
    def row4(t_, el):
        if t_ != DTID or el is None or el < 120:
            return None
        if 560 <= el < 580 or 700 <= el < 720:
            return None
        if el < 600:
            return (1009, int(DL * (el - 120) / 480.0), DL, "r%d" % int(el))
        if el < 900:
            return (1009, DL, DL, "inst%d" % int(el // 30))
        return (1036, DL, DL, "done")
    r = _ends(Script(row=row4, tids=[DTID], titles=lambda el: [DTID] if (el and el > 920) else [],
                     app_pkg=lambda t_, el: DL if (el and el > 920) else None,
                     verdict=lambda: (True, {"res": "0", "content_id": DCID}),
                     served=lambda el: (min(DL, int(DL * el / 30.0)),) * 2))
    p = pcts(r["q"])
    back = [(a, b) for a, b in zip(p, p[1:]) if b < a and b != 0]
    ok("Q: the PS5 bar never steps back (a failed read after the row reached its length)",
       r["state"] == "playable" and not back and 99 in p, (sorted(set(back)), _short(r)))


def t_r_failed_rows():
    """A fresh row in a failed status ends either phase at once, with the fPKG note where it applies."""
    lite = {"api": 2, "pm": {"kstuff": [{"from": "EchoStretch/kstuff-lite", "primary": True}]}}

    def row_p(t_, el):
        if t_ != DTID or el is None or el < 3:
            return None
        if el < 60:
            return (1009, int(DL * el / 60.0), DL, "dl%d" % el)
        return (1009, DL, DL, "inst") if el < 200 else (1021, DL, DL, "failed")
    r = _ends(Script(row=row_p, tids=[DTID], verdict=lambda: (True, {"res": "0", "content_id": DCID}),
                     served=_served_until(60)),
              task=make_task(title_id=DTID, total=DFILE, wrapper="fih"), cst=lite)
    ok("R: a fresh failed row while the PS5 installs ends the install at once, with the fPKG note",
       r["state"] == "error" and r["fail"] == "bgft_failed" and 200 <= r["at"] < 215
       and S.Queue.FPKG_NOTE in str(r["msg"]), _short(r))

    def row_t(t_, el):
        if t_ != DTID or el is None or el < 3:
            return None
        return (1009, int(DL * el / 120.0), DL, "dl%d" % el) if el < 30 else (1021, DL // 4, DL, "failed")
    r = _ends(Script(row=row_t, tids=[DTID], verdict=lambda: (True, {"res": "0", "content_id": DCID}),
                     served=_served_until(120)))
    ok("R: a fresh failed row while the PS5 downloads ends the transfer at once",
       r["state"] == "error" and r["fail"] == "bgft_failed" and 30 <= r["at"] < 40, _short(r))


def _pre_handoff(r):
    """The bridge calls made before the hand-off."""
    calls = r["br"].calls
    first = next((i for i, c in enumerate(calls) if c[0] == "install"), len(calls))
    return calls[:first]


def t_t_snapshot_read():
    """A6.5/A6.8: a snapshot that was READ and held no row for the title makes the very first row
    read after the hand-off this install's, whatever its status - a package the console refused at
    once, or a small one finished before the first read. Only a snapshot that could not be read
    leaves the first row as a mere baseline (the P check above)."""
    lite = {"api": 2, "pm": {"kstuff": [{"from": "EchoStretch/kstuff-lite", "primary": True}]}}
    failed = (1021, 0, DL, "refused")
    header_only = lambda el: (65536, 65536) if el > 0.5 else (0, 0)            # noqa: E731
    verdict = lambda: (True, {"res": "0", "content_id": DCID})                    # noqa: E731

    # A1: no title id; the snapshot of every row is read and holds none for the title.
    r = _ends(Script(row=lambda t_, el: None if el is None else failed, tids=[DTID],
                     verdict=verdict, served=header_only),
              task=make_task(total=DFILE, key="Digging.pkg"))
    ok("T: a tid-less job whose snapshot read no row for the title ends bgft_failed at the first read",
       r["state"] == "error" and r["fail"] == "bgft_failed" and r["at"] < 5
       and r["t"].get("title_id") == DTID, _short(r))
    # ...the control: the same answers, but bgft.db could not be read before the hand-off.
    r = _ends(Script(row=lambda t_, el: None if el is None else failed, tids=[DTID],
                     rows=lambda el: None if el is None else {DTID: failed},
                     verdict=verdict, served=header_only),
              task=make_task(total=DFILE, key="Digging.pkg"))
    ok("T: ...while with a snapshot that could not be read that first row is only a baseline",
       r["fail"] != "bgft_failed" and r["t"].get("title_id") == DTID, _short(r))

    # A2: a title id (fPKG shape: FIH, 13.60, kstuff-lite); the console has no row before the hand-off.
    r = _ends(Script(row=lambda t_, el: None if el is None else failed, tids=[DTID],
                     verdict=verdict, served=header_only),
              task=make_task(title_id=DTID, total=DFILE, wrapper="fih"), cst=lite)
    pre = _pre_handoff(r)
    ok("T: a PS5 package job with a title id whose snapshot read no row ends bgft_failed at the first "
       "read, with the fPKG note",
       r["state"] == "error" and r["fail"] == "bgft_failed" and r["at"] < 5
       and S.Queue.FPKG_NOTE in str(r["msg"]), _short(r))
    ok("T: ...its snapshot is every row (install_job_rows), never install_job_row",
       ("install_job_rows",) in pre and not any(c[0] == "install_job_row" for c in pre), pre)

    # A3: a small package the console finished before the first read after the hand-off.
    small = 3 * 1024 * 1024
    r = _ends(Script(row=lambda t_, el: None if el is None else (1036, small, small, "done"), tids=[DTID],
                     titles=lambda el: [DTID] if el is not None else [],
                     app_pkg=lambda t_, el: small if el is not None else None,
                     verdict=verdict, served=lambda el: (small, small)),
              task=make_task(title_id=DTID, total=small, install_size=small))
    ok("T: a small PS5 package finished before the first read (its snapshot read no row) is playable at once",
       r["state"] == "playable" and r["at"] < 30, _short(r))

    # The snapshot of a job with a title id is read again when bgft.db does not answer at first.
    tries = {"n": 0}

    def flaky(el):
        if el is None:
            tries["n"] += 1
            return None if tries["n"] == 1 else {}
        return {DTID: failed}
    r = _ends(Script(row=lambda t_, el: None if el is None else failed, rows=flaky, tids=[DTID],
                     verdict=verdict, served=header_only),
              task=make_task(title_id=DTID, total=DFILE, wrapper="fih"), cst=lite)
    pre = _pre_handoff(r)
    ok("T: a PS5 package job's snapshot is read again when bgft.db does not answer the first time",
       r["fail"] == "bgft_failed" and r["at"] < 5 and pre.count(("install_job_rows",)) == 2, (pre, _short(r)))

    # The 3.99.5 lane keeps its own read: a CUSA task on a PS5 snapshots with install_job_row.
    cusa = "CUSA14409"
    r = _ends(Script(row=lambda t_, el: None, tids=[cusa], served=lambda el: (min(10 ** 6, int(el * 10 ** 5)),) * 2,
                     titles=lambda el: []),
              task=make_task(title_id=cusa, total=10 ** 6), limit=3 * 3600)
    pre = _pre_handoff(r)
    ok("T: a CUSA task on a PS5 still takes 3.99.5's snapshot (install_job_row, not every row)",
       ("install_job_row", cusa) in pre and ("install_job_rows",) not in pre
       and "_bgft_before_known" in r["t"] and r["t"]["_bgft_before_known"] is False, pre)
    # ...and so does a PS5 package from an external mirror: nothing follows it, so no judge needs it.
    url = "http://10.255.0.77/mirror/game.pkg"
    r = _ends(Script(row=lambda t_, el: None, tids=[DTID], verdict=verdict),
              task=make_task(title_id=DTID, local_progress=False, progress_url=None, key=None, url=url))
    pre = _pre_handoff(r)
    ok("T: a PS5 package from an external mirror keeps 3.99.5's snapshot (install_job_row)",
       ("install_job_row", DTID) in pre and ("install_job_rows",) not in pre and len(pre) < len(r["br"].calls),
       pre)


def t_s_scope(cnt_path):
    """A6.3 only for a task that is followed; A6.2 never on a PS4; A6.11's snapshot is taken."""
    sc = Script(verdict=lambda: (True, {"res": "0", "content_id": DCID}), tids=[DTID],
                titles=lambda el: [], row=lambda t_, el: None)
    r = _ends(sc, task=make_task(local_progress=False, progress_url=None, key=None,
                                 url="http://10.255.0.77/mirror/game.pkg"))
    pre = r["br"].calls[:r["br"].calls.index(("install", "http://10.255.0.77/mirror/game.pkg"))] \
        if ("install", "http://10.255.0.77/mirror/game.pkg") in r["br"].calls else r["br"].calls
    ok("S: a package from an external mirror is not followed, so nothing is asked for its snapshot",
       ("install_job_rows",) not in pre and ("installed_titles", True) not in pre and len(pre) < len(r["br"].calls),
       pre)
    # A6.2: never on a PS4 - a PS4 task with no title id keeps it empty, whatever its header says.
    tid = "CUSA14409"
    total = os.path.getsize(cnt_path)

    def ps4_script():
        return Script(served=lambda el: (min(total, int(total * el / 10.0)),) * 2,
                      job=lambda el: ({"active": True, "state": "installed", "title_id": tid}
                                      if (el and el > 40) else {"active": True, "state": "installing"}))
    lib = _fake_library(S, cnt_path)
    t, _q, _br, _c, said = run_task(S, make_task(total=total), ps4_script(), ps4=True, library=lib)
    ok("A6.2: a PS4 task with no title id never takes one from the package header",
       not t.get("title_id") and not t.get("wrapper") and t.get("state") == "playable"
       and not any("read from the package header" in s for s in said),
       {k: t.get(k) for k in ("state", "title_id", "wrapper", "_crash")})
    _same_run("A6.2: a PS4 task with no title id runs exactly as in 3.99.5 (the header is not read)",
              lambda: make_task(total=total), ps4_script, ps4=True, lib_path=cnt_path)
    # A6.11: the console-local lane snapshots BEFORE the hand-off, so a title the console already
    # had and its old finished row are not taken for this install.

    def status(el):
        if el is None or el < 8:
            return {"active": True, "done": False}
        return {"active": False, "done": True, "ok": True, "accepted_only": True, "content_id": DCID}
    sc = Script(status=status, tids=[DTID], titles=lambda el: [DTID],
                row=lambda t_, el: (1036, 1000, 1000, "an-earlier-install") if t_ == DTID else None,
                app_pkg=lambda t_, el: 1000 if t_ == DTID else None)
    t, _q, _br, _c, _s = run_task(S, make_task(lane="console-local", local_path="/mnt/usb0/x.pkg",
                                               key=None, url=None, total=1000), sc, lane="console-local")
    ok("A6.11: the console-local lane judges a title it learns against the snapshot taken before the hand-off",
       t.get("title_id") == DTID and t.get("state") == "error" and t.get("fail_reason") == "local_not_confirmed",
       {k: t.get(k) for k in ("state", "fail_reason", "title_id", "_crash")})


# ------------------------------------------------------------------------------------------------ #
# F, H, K - the 3.99.5 loop itself                                                                  #
# ------------------------------------------------------------------------------------------------ #
def _fake_library(mod, path=None, key="game.pkg"):
    lib = mod.Library({"library": {"local_paths": []}})
    if path:
        lib.file_registry[key] = path
        lib.file_sizes[key] = os.path.getsize(path)
    return lib


def _same_run(name, mk_task, script_fn, ps4=False, lane="install", lib_path=None):
    """Runs the same task and console script through this build and 3.99.5; equal or red."""
    if R is None:
        if not HISTORY:
            skip(name)
        else:
            ok(name, False, "the 3.99.5 reference could not be loaded: " + R_ERR)
        return None
    out = []
    for mod in (S, R):
        lib = _fake_library(mod, lib_path) if lib_path else None
        t, q, br, _c, _said = run_task(mod, mk_task(), script_fn(), ps4=ps4, library=lib, lane=lane)
        pub = dict((k, v) for k, v in t.items() if not str(k).startswith("_"))
        out.append({"sets": q.sets, "calls": br.calls, "task": pub, "finished": q.finished,
                    "crash": t.get("_crash")})
    a, b = out
    ok(name, a == b and not a["crash"],
       {"now": {k: a[k] for k in ("crash",)}, "first_set_diff": next(
           ((i, x, y) for i, (x, y) in enumerate(zip(a["sets"], b["sets"])) if x != y), None),
        "len": (len(a["sets"]), len(b["sets"])),
        "calls_diff": next(((i, x, y) for i, (x, y) in enumerate(zip(a["calls"], b["calls"]))
                            if x != y), (len(a["calls"]), len(b["calls"]))),
        "task_diff": dict((k, (a["task"].get(k), b["task"].get(k))) for k in set(a["task"]) | set(b["task"])
                          if a["task"].get(k) != b["task"].get(k))})
    return a


def t_f_cusa_equal(cnt_path):
    tid = "CUSA14409"
    total = os.path.getsize(cnt_path)

    def mk():
        return make_task(title_id=tid, total=total, content_id="UP2015-CUSA14409_00-CASTLECRASHERSNA")

    def ok_script():
        return Script(row=lambda t_, el: (None if (el is None or el < 30) else
                                          ((1009, total // 2, total, "a") if el < 60 else (1036, total, total, "b"))),
                      tids=[tid], titles=lambda el: ([tid] if (el and el > 70) else []),
                      app_pkg=lambda t_, el: (total if (el and el > 70) else None),
                      verdict=lambda: (True, {"res": "0", "content_id": "UP2015-CUSA14409_00-CASTLECRASHERSNA",
                                              "rc": "0x00000000"}),
                      served=lambda el: (min(total, int(el * total / 20.0)), min(total, int(el * total / 20.0))))
    t0, _q0, _b0, _c0, _s0 = run_task(S, mk(), ok_script(), library=_fake_library(S, cnt_path))
    ok("F: a CUSA task on a PS5 never enters the PS5 package phases (it ends playable on 3.99.5's loop)",
       "_ps5_judge" not in t0 and t0.get("state") == "playable", {k: t0.get(k) for k in ("state", "_crash")})
    _same_run("F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (success)", mk, ok_script,
              lib_path=cnt_path)

    def stall_script():
        return Script(row=lambda t_, el: None, tids=[tid],
                      served=lambda el: (min(int(total * 0.3), int(el * total / 20.0)),
                                         min(int(total * 0.3), int(el * total / 20.0))))
    _same_run("F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (stalled transfer)", mk,
              stall_script, lib_path=cnt_path)

    def never_script():
        return Script(row=lambda t_, el: None, tids=[tid], titles=lambda el: [],
                      served=lambda el: (min(total, int(el * total / 10.0)), min(total, int(el * total / 10.0))))
    _same_run("F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (never confirmed)", mk,
              never_script, lib_path=cnt_path)

    def mk_dlc():
        return make_task(title_id=tid, total=total, kind="dlc")

    def dlc_script():
        return Script(row=lambda t_, el: ((1036, 1, 1, "old") if (el is None or el < 40)
                                          else (1026, total, total, "new")),
                      tids=[tid], titles=lambda el: [tid],
                      served=lambda el: (min(total, int(el * total / 10.0)), min(total, int(el * total / 10.0))))
    _same_run("F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (add-on)", mk_dlc, dlc_script,
              lib_path=cnt_path)


def t_h_ps4_last_write():
    total = 50000000
    chunk = 1048576

    def mk():
        return make_task(title_id="CUSA00002", total=total)

    def sc():
        # Every byte offset reached (max == total), the last write raised: sent is a chunk short.
        return Script(served=lambda el: ((total, total - chunk) if el > 5 else (int(total * el / 6), int(total * el / 6))),
                      job=lambda el: ({"active": True, "state": "installed", "title_id": "CUSA00002"}
                                      if (el and el > 40) else {"active": True, "state": "installing"}))
    a = _same_run("H: a PS4 task whose last write raised after max == total leaves the transfer phase as 3.99.5",
                  mk, sc, ps4=True)
    if a is None and not HISTORY:
        skip("H: (the PS4 run itself ended playable - the comparison is not of two failures)")
    if a is not None:
        ok("H: (the PS4 run itself ended playable - the comparison is not of two failures)",
           a["task"].get("state") == "playable", a["task"].get("state"))


def t_k_console_local():
    cid = "EP5049-PPSA30552_00-DIGGINGGAME00000"
    tid = "PPSA30552"

    def status(el):
        if el is None or el < 8:
            return {"active": True, "done": False}
        return {"active": False, "done": True, "ok": True, "accepted_only": True, "content_id": cid}

    def row(t_, el):
        if t_ != tid or el is None or el < 20:
            return None
        return (1036, 1000, 1000, "fresh")
    sc = Script(status=status, row=row, tids=[tid], titles=lambda el: [],
                app_pkg=lambda t_, el: (1000 if (el and el > 20) else None))
    t, q, br, _c, said = run_task(S, make_task(lane="console-local", local_path="/mnt/usb0/x.pkg",
                                               key=None, url=None, total=1000), sc,
                                  lane="console-local")
    ok("K: the console-local lane adopts the content id the console reports",
       t.get("state") == "playable" and t.get("title_id") == tid,
       {k: t.get(k) for k in ("state", "pct", "msg", "title_id", "_crash")})

    def mk():
        return make_task(lane="console-local", local_path="/mnt/usb0/x.pkg", key=None, url=None, total=1000)

    def old_console():
        return Script(status=lambda el: ({"active": True} if (el is None or el < 8)
                                         else {"done": True, "ok": True, "accepted_only": True}),
                      titles=lambda el: [], row=lambda t_, el: None)
    if R is None:
        if not HISTORY:
            skip("K: a console that reports no content id behaves as 3.99.5")
        else:
            ok("K: a console that reports no content id behaves as 3.99.5", False, R_ERR)
        return
    runs = []
    for mod in (S, R):
        t2, q2, br2, _c2, _s2 = run_task(mod, mk(), old_console(), lane="console-local")
        runs.append((q2.sets, dict((k, v) for k, v in t2.items() if not str(k).startswith("_"))))
    ok("K: a console that reports no content id behaves as 3.99.5",
       runs[0] == runs[1] and runs[0][1].get("state") == "submitted", (runs[0][1], runs[1][1]))


# ------------------------------------------------------------------------------------------------ #
# J - the fPKG note; L - identity from the header; rows                                            #
# ------------------------------------------------------------------------------------------------ #
def t_j_fpkg_note(fih_path, cnt_path):
    refusal = lambda: (False, {"error": "The console could not install this package.",  # noqa: E731
                               "host": "pms-spawn", "rc": "0x80B2116F", "queued": False})
    # REWRITTEN 4.0.0: it fed this app's own folder copy. The shop carries Kstuff-NG, so that copy is Kstuff-NG's on every
    # console; what counts is what the console booted (its record, else the slot its boot chain starts).
    def con(slot="", ran="", pb="EchoStretch/kstuff-ng"):
        row = lambda f: {"from": f, "sha": "", "primary": True, "now": True}    # noqa: E731
        return {"api": 2, "have_x": {"kstuff": row(pb)}, "pm": {"kstuff": [row(slot)]} if slot else {},
                "ran": {"kstuff": row(ran)} if ran else {}}
    lite, ng = con("EchoStretch/kstuff-lite"), con("EchoStretch/kstuff-ng")
    note = S.Queue.FPKG_NOTE

    def run(path, fw, cst):
        lib = _fake_library(S, path)
        t, _q, _b, _c, _s = run_task(S, make_task(title_id="PPSA30552" if path == fih_path else "CUSA00002",
                                                  total=os.path.getsize(path)),
                                     Script(verdict=refusal), fw=fw, library=lib, cst=cst)
        return t
    a = run(fih_path, "13.60", lite)
    ok("J: a PS5 package refused on 13.60 with kstuff-lite in the slot carries the fPKG note",
       a.get("state") == "error" and note in str(a.get("msg")), a.get("msg"))
    b = run(fih_path, "11.00", lite)
    ok("J: the fPKG note appears only on 12.00 or newer", note not in str(b.get("msg")), b.get("msg"))
    c = run(fih_path, "13.60", ng)
    ok("J: no fPKG note when Kstuff-NG is in the slot", note not in str(c.get("msg")), c.get("msg"))
    said = [note in str(run(fih_path, "13.60", x).get("msg")) for x in (
        con("EchoStretch/kstuff-ng", "EchoStretch/kstuff-lite"), con("EchoStretch/kstuff-lite", "EchoStretch/kstuff-ng"),
        con(), con(pb="EchoStretch/kstuff-lite"))]
    ok("J: what runs decides before the slot, and this app's own folder copy never does", said == [True, False, False, False], said)
    d = run(cnt_path, "13.60", lite)
    ok("J: the fPKG note never on a PS4 package", note not in str(d.get("msg"))
       and d.get("state") == "error", d.get("msg"))


def t_l_identity_from_header(fih_path):
    tid = "PPSA30552"
    size = os.path.getsize(fih_path)
    isz = PB.fih(title_id=tid, title="Test Game").facts["install_size"]

    def row(t_, el):
        if t_ != tid or el is None or el < 3:
            return None
        return (1036, isz, isz, "done") if el > 30 else (1009, int(isz * el / 30.0), isz, "u%d" % el)
    sc = Script(row=row, tids=[tid], titles=lambda el: ([tid] if (el and el > 35) else []),
                app_pkg=lambda t_, el: (isz if (el and el > 35) else None),
                verdict=lambda: (True, {"res": "0", "content_id": "", "rc": "0x0"}),
                served=lambda el: (min(isz, int(isz * el / 30.0)), min(isz, int(isz * el / 30.0))))
    lib = _fake_library(S, fih_path)
    t, q, br, _c, said = run_task(S, make_task(total=size), sc, library=lib)
    ok("L: a job queued without a title id takes it from its package header",
       t.get("title_id") == tid and t.get("wrapper") == "fih" and t.get("install_size") == isz
       and t.get("state") == "playable",
       {k: t.get(k) for k in ("state", "title_id", "wrapper", "install_size", "msg", "_crash")})
    ok("L: ...and says so in the log", any("read from the package header" in s for s in said), said[:4])


def t_rows():
    d = os.path.join(WORK, "bgft")
    os.makedirs(d, exist_ok=True)
    db = os.path.join(d, "bgft.db")
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE tbl_downloads (title_id TEXT, status INTEGER, transferred_total INTEGER, "
                "length_total INTEGER, last_updated TEXT)")
    rows = [("PPSA38500", 1009, 5, 10, "2026-11-26T05:00"), ("PPSA38500", 1036, 10, 10, "2026-11-26T05:23"),
            ("CUSA14409", 1036, 7, 7, "2026-11-25T10:00"), ("CUSA14409", 1026, 3, 3, "2026-11-25T10:00"),
            ("PPSA12544", "1036", "2428960768", "2428960768", "2026-11-25T20:26"), (None, 1000, 0, 0, "x")]
    con.executemany("INSERT INTO tbl_downloads VALUES (?,?,?,?,?)", rows)
    con.commit()
    con.close()

    def bridge(mod):
        b = mod.Ps5Bridge.__new__(mod.Ps5Bridge)
        b.c = {"ip": "10.255.0.5"}
        b._pull_db = lambda remote: _copy(db)
        return b

    def _copy(src):
        fd, p = tempfile.mkstemp(prefix="pms_db_", suffix=".db", dir=d)
        os.close(fd)
        shutil.copyfile(src, p)
        return p
    nb = bridge(S)
    allr = nb.install_job_rows()
    own = isinstance(allr, dict) and all(allr.get(tid) == nb.install_job_row(tid)
                                         for tid in ("PPSA38500", "CUSA14409", "PPSA12544", "PPSA00000"))
    ok("rows: install_job_row is install_job_rows()[tid], the newest row - the later insert winning a "
       "last_updated tie",
       own and allr.get("CUSA14409") == (1026, 3, 3, "2026-11-25T10:00")
       and allr.get("PPSA38500") == (1036, 10, 10, "2026-11-26T05:23")
       and allr.get("PPSA12544") == (1036, 2428960768, 2428960768, "2026-11-25T20:26")
       and "PPSA00000" not in allr, allr)
    if R is None and not HISTORY:
        skip("rows: install_job_row is 3.99.5's row for every title, ties included")
    else:
        good = isinstance(allr, dict)
        for tid in ("PPSA38500", "CUSA14409", "PPSA12544", "PPSA00000"):
            mine = nb.install_job_row(tid)
            ref = bridge(R).install_job_row(tid) if R is not None else "no reference"
            good = good and mine == ref and (allr.get(tid) == mine)
        ok("rows: install_job_row is 3.99.5's row for every title, ties included",
           good and allr.get("CUSA14409") == (1026, 3, 3, "2026-11-25T10:00"),
           (allr, R_ERR))
    b2 = S.Ps5Bridge.__new__(S.Ps5Bridge)
    b2.c = {"ip": "10.255.0.5"}
    b2._pull_db = lambda remote: None
    ok("rows: an unreadable bgft.db is None, never an empty answer",
       b2.install_job_rows() is None and b2.install_job_row("PPSA38500") is None, "")


# ------------------------------------------------------------------------------------------------ #
# I - _install over HTTP: a tid-less PS5 package never reaches a PS4                                #
# ------------------------------------------------------------------------------------------------ #
def t_i_install_guard(fih_path):
    from http.server import ThreadingHTTPServer
    with io.open(os.environ["PMS_CONFIG"], "w", encoding="utf-8") as f:
        json.dump({"ps4_ip": "10.255.0.4", "device": {"id": "verdict-test", "name": "verdict-test"}}, f)
    cfg = S.load_config()
    ps4 = types.SimpleNamespace(is_ps4=lambda: True, name="PS4", ip="10.255.0.4",
                                already_installed=lambda *a, **k: None)
    fleet = types.SimpleNamespace(ids=lambda: ["ps4-0"], bridge=lambda cid: ps4,
                                  consoles=[{"id": "ps4-0", "ip": "10.255.0.4", "platform": "ps4"}])
    lib = S.Library(cfg)
    lib.file_registry["Some_Game.pkg"] = fih_path
    lib.file_sizes["Some_Game.pkg"] = os.path.getsize(fih_path)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    srv.cfg, srv.fleet, srv.library = cfg, fleet, lib
    srv.queue = types.SimpleNamespace(add=lambda task: "job-x", allow_ppc=False)
    srv.peers = types.SimpleNamespace(known=lambda: [], scan_async=lambda: None, scanning=False)
    srv.transfers = {}
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        base = "http://127.0.0.1:%d" % srv.server_address[1]
        body = json.dumps({"install_key": "Some_Game.pkg", "console": "ps4-0", "kind": "base",
                           "dry_run": True}).encode("utf-8")
        req = urllib.request.Request(base + "/api/install", data=body, method="POST",
                                     headers={"Content-Type": "application/json"})
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(req, timeout=20) as r:
                code, ans = r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            code, ans = e.code, json.loads(e.read().decode("utf-8"))
        ok("I: a tid-less PS5 package is never offered to a PS4",
           code == 400 and "PS5 game" in str(ans.get("error")), (code, ans))
    finally:
        srv.shutdown()


# ------------------------------------------------------------------------------------------------ #
# perturbations                                                                                     #
# ------------------------------------------------------------------------------------------------ #
PERTURBATIONS = [
    ("the console's verdict is not adopted (_adopt_console_identity returns at once)",
     [("        cid = str((res or {}).get(\"content_id\") or \"\").strip().upper() if isinstance(res, dict) else \"\"\n",
       "        return False\n")],
     ["A: a tid-less PS5 package reaches playable 100 with the title the console named"]),
    ("the no-identity stop removed (the 3.99.5 loop runs for a task with no title)",
     [("                if not bridge.is_ps4() and not t.get(\"title_id\"):\n                    print(\"[install] %s: no title id",
       "                if False:\n                    print(\"[install] %s: no title id")],
     ["B: no identity -> submitted within seconds", "B: no identity -> the bar never shows 99"]),
    ("the transfer phase never reads the console's bgft row",
     [("            if tid and now - row_at >= 3.0:\n", "            if False:\n")],
     ["C: a PS5 transfer shorter than the file reaches playable, never transfer_stalled"]),
    ("the size proofs use the file's size (row length and install size ignored)",
     [("                if fresh_done and got and got >= int(int(row[2]) * 0.98):",
       "                if fresh_done and got and got >= int(file_total * 0.98):"),
      ("            ref = fresh_len or isize or file_total\n            if fresh and int(row[0] or 0) in BGFT_FAILED:",
       "            ref = file_total\n            if fresh and int(row[0] or 0) in BGFT_FAILED:")],
     ["D: a PS5 package with 3% container overhead reaches playable"]),
    ("the promote phase ends 2100 s after it began, whatever moves",
     [("            if now - last_evidence_at > 2100:\n", "            if now - entry > 2100:\n")],
     ["E: a bgft row moving for 50 minutes reaches playable, not install_unconfirmed"]),
    ("the PS5 path taken by every task (is_ps5_package_task always True)",
     [("            if bridge is None or bridge.is_ps4():\n                return False\n        except Exception:\n"
       "            return False\n        return (str(t.get(\"wrapper\") or \"\") in (\"fih\", \"lih\")\n"
       "                or str(t.get(\"title_id\") or \"\").upper().startswith(\"PPSA\"))\n",
       "            return True\n        except Exception:\n            return False\n")],
     ["F: a CUSA task on a PS5 never enters the PS5 package phases (it ends playable on 3.99.5's loop)",
      "F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (success)",
      "F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (stalled transfer)",
      "F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (never confirmed)",
      "F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (add-on)",
      "H: a PS4 task whose last write raised after max == total leaves the transfer phase as 3.99.5"]),
    ("the transfer phase leaves only on a terminal bgft status",
     [("                    if int(row[2] or 0) > 0 and int(row[1] or 0) >= int(row[2]):\n",
       "                    if int(row[2] or 0) > 0 and int(row[1] or 0) >= int(row[2]) and int(row[0]) in BGFT_DONE:\n")],
     ["G: a row at its full length with status 1009 for five minutes, then 1036, is playable and never stalled"]),
    ("_install no longer reads the header of a package with no title id",
     [("                if str((_hf.get(\"hdr\") or {}).get(\"wrapper\") or \"\") in (\"fih\", \"lih\"):\n                    _is_ps5_pkg = True",
       "                if False:\n                    _is_ps5_pkg = True")],
     ["I: a tid-less PS5 package is never offered to a PS4"]),
    ("the fPKG note ignores the firmware",
     [("            if not mfw or (int(mfw.group(1)), int(mfw.group(2))) < (12, 0):\n                return \"\"",
       "            if False:\n                return \"\"")],
     ["J: the fPKG note appears only on 12.00 or newer"]),
    ("the fPKG note ignores the wrapper",
     [("            if str(t.get(\"wrapper\") or \"\") not in (\"fih\", \"lih\") or bridge is None or bridge.is_ps4():",
       "            if bridge is None or bridge.is_ps4():")],
     ["J: the fPKG note never on a PS4 package"]),
    ("_run_console_local does not adopt the content id the console reports",
     [("            if st.get(\"content_id\") and not t.get(\"title_id\") and not bridge.is_ps4():\n",
       "            if False:\n")],
     ["K: the console-local lane adopts the content id the console reports"]),
    ("install_job_rows drops the rowid tie-break",
     [("\"FROM tbl_downloads ORDER BY last_updated DESC, rowid DESC\")",
       "\"FROM tbl_downloads ORDER BY last_updated DESC\")")],
     ["rows: install_job_row is 3.99.5's row for every title, ties included",
      "rows: install_job_row is install_job_rows()[tid], the newest row - the later insert winning a "
      "last_updated tie"]),
    ("the header is not read at hand-off (_identity_from_header returns at once)",
     [("        path = self._task_pkg_path(t)\n        if not path:\n            return\n        facts = self._pkg_facts(path) or {}",
       "        return\n        facts = self._pkg_facts(path) or {}")],
     ["L: a job queued without a title id takes it from its package header"]),
    ("PS5_APP_PKG_PROVES_DONE ignored (3.99.5's app.pkg proof whenever this install's row was not seen)",
     [("                if PS5_APP_PKG_PROVES_DONE and not judge.seen_fresh \\\n",
       "                if not judge.seen_fresh \\\n")],
     ["P: with bgft.db never readable, app.pkg + registration is no proof while PS5_APP_PKG_PROVES_DONE "
      "is False"]),
    ("the app.pkg proof taken although this install's own row was seen",
     [("                if PS5_APP_PKG_PROVES_DONE and not judge.seen_fresh \\\n",
       "                if PS5_APP_PKG_PROVES_DONE \\\n")],
     ["P: while this install's own row is at work, a full-size app.pkg and a registered title are "
      "not done (every read answers; also with the H1 switch on)",
      "P: ...nor after one failed bgft read mid-install (a read that finds no row, a read that fails)"]),
    ("the app.pkg proof removed altogether",
     [("                if PS5_APP_PKG_PROVES_DONE and not judge.seen_fresh \\\n",
       "                if False and PS5_APP_PKG_PROVES_DONE and not judge.seen_fresh \\\n")],
     ["P: ...and is one once H1 turns PS5_APP_PKG_PROVES_DONE on (the switch works)"]),
    ("PS5_APP_PKG_PROVES_DONE ships True",
     [("\nPS5_APP_PKG_PROVES_DONE = False\n", "\nPS5_APP_PKG_PROVES_DONE = True\n")],
     ["P: PS5_APP_PKG_PROVES_DONE ships False"]),
    ("a stale finished row taken for this install's when the snapshot could not be read (3.99.5's differs-from-None)",
     [("            f = self.base_at_work\n", "            f = row is not None\n"),
      ("            f = self.base is None or self.base_at_work or row != self.base\n", "            f = True\n")],
     ["P: the finished row of an earlier install is never this install's (the snapshot could not be read)",
      "T: ...while with a snapshot that could not be read that first row is only a baseline"]),
    ("an unreadable snapshot leaves no row fresh (3.99.5's _bgft_before_ok)",
     [("        tid = str(t.get(\"title_id\") or \"\")\n"
       "        judge = t[\"_ps5_judge\"] = Ps5RowJudge(t.get(\"_bgft_before\"), t.get(\"_bgft_before_known\"))\n",
       "        tid = str(t.get(\"title_id\") or \"\")\n"
       "        judge = t[\"_ps5_judge\"] = Ps5RowJudge(t.get(\"_bgft_before\"), t.get(\"_bgft_before_known\"))\n"
       "        if not t.get(\"_bgft_before_ok\"):\n            judge.fresh = lambda readable, row: False\n")],
     ["Q: a tid-less job whose bgft snapshot could not be read still follows the console's row to the end"]),
    ("a snapshot that read no row is only a baseline again (the judge ignores that it was read)",
     [("        self.known = bool(known) or before is not None\n", "        self.known = before is not None\n")],
     ["T: a tid-less job whose snapshot read no row for the title ends bgft_failed at the first read",
      "T: a PS5 package job with a title id whose snapshot read no row ends bgft_failed at the first read, "
      "with the fPKG note",
      "T: a small PS5 package finished before the first read (its snapshot read no row) is playable at once"]),
    ("the adoption does not pass on that the snapshot was read",
     [("        t[\"_bgft_before_known\"] = isinstance(rows, dict)\n", "")],
     ["T: a tid-less job whose snapshot read no row for the title ends bgft_failed at the first read"]),
    ("a PS5 package job with a title id snapshots through install_job_row again (no row looks unreadable)",
     [("                if _ps5_pkg_snap:\n                    self._snapshot_titled(t, bridge)\n",
       "                if False:\n                    self._snapshot_titled(t, bridge)\n")],
     ["T: a PS5 package job with a title id whose snapshot read no row ends bgft_failed at the first read, "
      "with the fPKG note",
      "T: ...its snapshot is every row (install_job_rows), never install_job_row",
      "T: a small PS5 package finished before the first read (its snapshot read no row) is playable at once"]),
    ("the titled snapshot read once (no second try)",
     [("        for _try in range(3):\n            readable, row = self._ps5_read_row(bridge, t.get(\"title_id\"))\n",
       "        for _try in range(1):\n            readable, row = self._ps5_read_row(bridge, t.get(\"title_id\"))\n")],
     ["T: a PS5 package job's snapshot is read again when bgft.db does not answer the first time"]),
    ("every task with a title id snapshots every row (the 3.99.5 read replaced)",
     [("                if _ps5_pkg_snap:\n                    self._snapshot_titled(t, bridge)\n",
       "                if True:\n                    self._snapshot_titled(t, bridge)\n")],
     ["T: a CUSA task on a PS5 still takes 3.99.5's snapshot (install_job_row, not every row)",
      "F: a CUSA task on a PS5 runs the 3.99.5 loop exactly (success)"]),
    ("the titled snapshot taken for an external mirror too",
     [("                _ps5_pkg_snap = bool(t.get(\"local_progress\") or t.get(\"progress_url\")) \\\n"
       "                    and self.is_ps5_package_task(t, bridge)\n",
       "                _ps5_pkg_snap = self.is_ps5_package_task(t, bridge)\n")],
     ["T: a PS5 package from an external mirror keeps 3.99.5's snapshot (install_job_row)"]),
    ("the snapshot read once (no second try)",
     [("            for _try in range(3):\n                try:\n                    got = read()\n",
       "            for _try in range(1):\n                try:\n                    got = read()\n")],
     ["Q: the snapshot is read again when bgft.db does not answer the first time"]),
    ("any change of the console's row counts as progress again (its timestamp included)",
     [("                    if fresh_row is None or int(row[1] or 0) > int(fresh_row[1] or 0) \\\n"
       "                            or int(row[0] or 0) != int(fresh_row[0] or 0):\n",
       "                    if fresh_row is None or row != fresh_row:\n")],
     ["Q: a row whose timestamp alone changes is no progress - the transfer stalls as 3.99.5's did"]),
    ("row progress no longer resets the transfer's stall counter",
     [("            elif moved:\n                stalled = 0", "            elif False:\n                stalled = 0")],
     ["Q: a console row that keeps progressing while this PC's counter stands still is not a stall"]),
    ("the PS5 transfer phase has no ceiling",
     [("            if now - entry > self.PS5_TRANSFER_CEILING_S:\n", "            if False:\n")],
     ["Q: the PS5 transfer phase ends after 24 hours whatever the row does"]),
    ("the blind clock lowers what a row raised",
     [("                cur = max(cur, min(95, cur + 1))", "                cur = min(95, cur + 1)")],
     ["Q: the PS5 bar never steps back (a failed read after the row reached its length)"]),
    ("a fresh failed row no longer ends the promote phase",
     [("            if fresh and int(row[0] or 0) in BGFT_FAILED:\n", "            if False:\n")],
     ["R: a fresh failed row while the PS5 installs ends the install at once, with the fPKG note"]),
    ("a fresh failed row no longer ends the transfer phase",
     [("                    if int(row[0] or 0) in BGFT_FAILED:\n", "                    if False:\n")],
     ["R: a fresh failed row while the PS5 downloads ends the transfer at once"]),
    ("the snapshot taken for an external mirror too",
     [("                if not bridge.is_ps4() and (t.get(\"local_progress\") or t.get(\"progress_url\")):\n",
       "                if not bridge.is_ps4():\n")],
     ["S: a package from an external mirror is not followed, so nothing is asked for its snapshot"]),
    ("the header read at hand-off on a PS4 too",
     [("            if not bridge.is_ps4():\n                self._identity_from_header(t)\n",
       "            if True:\n                self._identity_from_header(t)\n")],
     ["A6.2: a PS4 task with no title id never takes one from the package header",
      "A6.2: a PS4 task with no title id runs exactly as in 3.99.5 (the header is not read)"]),
    ("_run_console_local takes no snapshot before the hand-off",
     [("        if not tid and not bridge.is_ps4():\n            self._snapshot_untitled(t, bridge)\n",
       "        if False:\n            self._snapshot_untitled(t, bridge)\n")],
     ["A6.11: the console-local lane judges a title it learns against the snapshot taken before the hand-off"]),
    ("the bar is drawn from the console's row alone",
     [("                if isinstance(sent, (int, float)):\n                    inn = max(inn,", "                if False:\n                    inn = max(inn,")],
     ["A: the bar moves while the console's row stands at 0 bytes (it is written only when its status changes)"]),
    ("what was sent is counted from nothing, whatever the row already holds",
     [("inn = max(inn, base_tr + max(0, sent - base_sent))", "inn = max(inn, sent)")],
     ["A: a continued download goes on from what the console's row already holds"]),
]


def perturb():
    src = io.open(os.path.join(COMPANION, "server.py"), encoding="utf-8").read()
    bad = []
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    for label, reps, reds in PERTURBATIONS:
        if only and only not in label:
            continue
        text = src
        for old, new in reps:
            n = text.count(old)
            if n != 1:
                bad.append("%s: its replacement matched %d times" % (label, n))
                text = None
                break
            text = text.replace(old, new)
        if text is None:
            continue
        d = tempfile.mkdtemp(prefix="pms-verdict-p-")
        # A copy loaded in-process by this very test (--server), never started as a companion.
        p = os.path.join(d, "companion_under_test.py")
        io.open(p, "w", encoding="utf-8").write(text)
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--server", p, "--json"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
        out = r.stdout.decode("utf-8", "replace")
        line = [l for l in out.splitlines() if l.startswith("RESULTS ")]
        res = json.JSONDecoder().raw_decode(line[-1][8:])[0] if line else {}   # (a thread's print can follow it on the line)
        need = [n for n in reds if HISTORY or n not in HISTORY_CHECKS]
        shutil.rmtree(d, ignore_errors=True)
        if not need:
            print("%-90s %s" % (label[:90], "skipped (no git history of 3.99.5 to compare with)"))
            continue
        still = [n for n in need if res.get(n) is not False]
        print("%-90s %s" % (label[:90], "red" if not still else "STILL GREEN: %s" % still))
        if still:
            bad.append(label)
    recorded = [l[len("# PERTURBED: "):].split(" -> ")[0].strip()
                for l in io.open(os.path.abspath(__file__), encoding="utf-8").read().splitlines()
                if l.startswith("# PERTURBED: ")]
    listed = [p[0] for p in PERTURBATIONS]
    if recorded != listed:
        bad.append("the # PERTURBED: header lines are not the PERTURBATIONS list")
    print("perturbations: %d, still green or unmatched: %d" % (len(PERTURBATIONS), len(bad)))
    for b in bad:
        print("  " + b)
    return 1 if bad else 0


def main():
    if "--perturb" in sys.argv:
        return perturb()
    fx = os.path.join(WORK, "fx")
    fih_path = PB.write(os.path.join(fx, "Some_Game.pkg"), PB.fih(title_id="PPSA30552", title="Test Game"))
    cnt_path = PB.write(os.path.join(fx, "Castle-CUSA14409.pkg"),
                        PB.cnt(title="Castle", title_id="CUSA14409"))
    for fn in (t_a_gta_shape, t_a2_row_moves_with_its_status, t_a3_resumed, t_b_no_identity, t_c_short_transfer, t_d_overhead, t_e_long_install,
               t_g_full_length_1009, t_blind_clock, t_p_prealloc, t_q_snapshot_and_stall, t_r_failed_rows,
               t_t_snapshot_read, lambda: t_s_scope(cnt_path), lambda: t_f_cusa_equal(cnt_path), t_h_ps4_last_write,
               t_k_console_local, lambda: t_j_fpkg_note(fih_path, cnt_path),
               lambda: t_l_identity_from_header(fih_path), t_rows, lambda: t_i_install_guard(fih_path)):
        try:
            fn()
        except Exception:                                             # noqa: BLE001
            import traceback
            ok("(no group crashes: %s)" % getattr(fn, "__name__", "?"), False,
               traceback.format_exc()[-1500:])
    failed = [n for n, good, _d in RESULTS if not good]
    names = [n for n, _g, _d in RESULTS]
    if len(set(names)) != len(names):
        failed.append("(check names are unique)")
        print("FAIL check names are not unique: %s" % sorted(set(n for n in names if names.count(n) > 1)))
    if "--json" in sys.argv:
        print("RESULTS " + json.dumps(dict((n, good) for n, good, _d in RESULTS)))
    shutil.rmtree(WORK, ignore_errors=True)
    note = (", %d comparison(s) with 3.99.5 skipped - no git history" % len(SKIPPED)) if SKIPPED else ""
    if failed:
        print("test_ps5_pkg_verdict: %d of %d checks FAILED%s" % (len(failed), len(RESULTS), note))
        return 1
    print("test_ps5_pkg_verdict: OK (%d checks%s)" % (len(RESULTS), note))
    return 0


if __name__ == "__main__":
    sys.exit(main())
