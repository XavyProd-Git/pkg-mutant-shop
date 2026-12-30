# -*- coding: utf-8 -*-
"""The house's queue (4.0.4, CONTRACT Q4): every PC's /api/queue carries what the other PCs of the house are doing.

THE DEFECT THIS EXISTS FOR WAS MEASURED in a house with two PCs: one of them ran eighteen installs for the consoles, and
the other one's Queue was empty. A PC's /api/queue held its own tasks and nothing else; the consoles showed those
eighteen only because they had picked that PC as the one they ask. So:

  * GET /api/queue?own=1 answers a PC's OWN rows - its Queue's tasks and what its presses still owe a console - and no
    console's mirror row, no other PC's row, and it asks no PC anything itself;
  * GET /api/queue carries each online peer's own rows, marked "remote": true with "pc": {"id", "name"}, called
    "peer:<pc id>:<id>", and every `child` their steps name called the same way - merged in by time;
  * they come from a cache per PC that no request waits for: asked in the background, at most every 2 s, only while
    somebody asks /api/queue; a PC that stops answering keeps its last rows for 15 s, then they go;
  * a row that follows another PC's job (the PC that holds a backup sends it, the one where it was pressed follows
    it) and that job are one row: the follower on the PC where it was pressed, the job everywhere else - that PC known
    by its device id, whichever of its addresses the row names (a cable and Wi-Fi, a move, this PC's own old address);
  * the X, Retry and dismiss of another PC's row are handed to that PC alone (its own route, X-PMS-Request: 1, a short
    timeout) and its answer is the answer; a row of a PC nobody knows is refused and nothing is sent;
  * Clear takes this PC's own finished rows, and none of another PC's - and another PC's finished job that a row
    cleared here stood for does not come back as a row of its own (nor on that PC, the other way round);
  * a look after a quiet spell says that another PC's rows are on their way ("house": {"asking": n}) - once per PC,
    a silent one included - and the page looks once more 1.2 s on;
  * /api/health asks the other PCs too (every open page asks it every 6 s, so the drawer opens on rows in hand), and
    carries a mark of their rows (house_q): the page asks the queue when it changes, and when its drawer opens;
  * Start queue is handed to each PC whose rows in the list hold one held for a press - ?own=1, so it goes no further -
    and a PC that does not answer is named; the page says so, and the X of a row whose PC is silent says it once.

The companion's own Handler on 127.0.0.1 at ports the system picks (never 8710), stand-ins for other PCs beside it, the
page's own functions in node (test_phb_lanes' harness), and nothing else: no console, no other machine.

    python tools/test_house_queue.py
    python tools/test_house_queue.py --perturb     each perturbation below must turn a check red
"""
import http.client
import io
import json
import os
import re
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import types
from http.server import BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
_CFG_DIR = tempfile.mkdtemp(prefix="pms-house-queue-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
os.environ.setdefault("PMS_TEST_MODE", "1")
# (every address here is this PC's own loopback: no proxy may stand in between)
for _k in ("HTTP_PROXY", "http_proxy", "HTTPS_PROXY", "https_proxy", "ALL_PROXY", "all_proxy"):
    os.environ.pop(_k, None)
os.environ["NO_PROXY"] = "127.0.0.1,localhost"
sys.path.insert(0, COMPANION)

# (perturbation, the text in companion/server.py, what it becomes) - each must turn at least one check red
PERTURB = [
    ("?own=1 carries the consoles' mirror rows",
     '                return self._json({"tasks": own, "own": True, "pc": house_me(srv)})',
     '                return self._json({"tasks": own + self._pl_console_rows(), "own": True, "pc": house_me(srv)})'),
    ("?own=1 answers the house's queue (and asks the other PCs itself)",
     '                return self._json({"tasks": own, "own": True, "pc": house_me(srv)})',
     '                return self._json({"tasks": house_queue(srv, own), "own": True, "pc": house_me(srv)})'),
    ("the waiting rows are left out of every list",
     "            own = pl_owed_rows(srv, _phb_settle_notes(srv.queue.snapshot()))",
     "            own = _phb_settle_notes(srv.queue.snapshot())"),
    ("/api/queue carries no other PC's rows",
     '            doc = {"tasks": house_queue(srv, own + self._pl_console_rows())}',
     '            doc = {"tasks": own + self._pl_console_rows()}'),
    ("another PC's row keeps its own id",
     '    out = dict(row, id=HOUSE_Q_PREFIX + pid + ":" + oid, remote=True, pc={"id": pid, "name": name})',
     '    out = dict(row, remote=True, pc={"id": pid, "name": name})'),
    ("another PC's row is not marked as one",
     '    out = dict(row, id=HOUSE_Q_PREFIX + pid + ":" + oid, remote=True, pc={"id": pid, "name": name})',
     '    out = dict(row, id=HOUSE_Q_PREFIX + pid + ":" + oid)'),
    ("the children its steps name keep their own ids",
     '            steps.append(dict(s, child=HOUSE_Q_PREFIX + pid + ":" + kid) if _HOUSE_ID_RE.match(kid) else s)',
     '            steps.append(s)'),
    ("an older PC's console mirror rows are shown",
     ' or row.get("lane") == "console-fetch":',
     ':'),
    ("a row id may hold a ':' (another PC's row inside a row, a verb handed on twice)",
     '_HOUSE_ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,96}$")',
     '_HOUSE_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{1,96}$")'),
    ("a packed answer is not unpacked",
     '        if (r.headers.get("Content-Encoding") or "").strip().lower() == "gzip":',
     '        if False:'),
    ("another PC is asked at every look",
     '                if st["busy"] or (st["asked"] is not None and now - st["asked"] < HOUSE_Q_EVERY_S):',
     '                if st["busy"]:'),
    ("2 s is half a second",
     "HOUSE_Q_EVERY_S = 2.0 ",
     "HOUSE_Q_EVERY_S = 0.5 "),
    ("a PC that does not answer is asked again before its last ask ended",
     '                if st["busy"] or (st["asked"] is not None and now - st["asked"] < HOUSE_Q_EVERY_S):',
     '                if (st["asked"] is not None and now - st["asked"] < HOUSE_Q_EVERY_S):'),
    ("the ask is made inside the request",
     "                self.spawn(lambda pid=pid, url=url, name=name, at=now: self._ask(pid, url, name, at))",
     "                (lambda pid=pid, url=url, name=name, at=now: self._ask(pid, url, name, at))()"),
    ("a PC the registry says is off is asked, answered here or not",
     '                if not online and not (st is not None and st["ok"] is not None and now - st["ok"] <= HOUSE_Q_GRACE_S):',
     '                if False:'),
    ("the registry's word alone: a PC it has just marked off is asked no more while it answers here",
     '                if not online and not (st is not None and st["ok"] is not None and now - st["ok"] <= HOUSE_Q_GRACE_S):',
     '                if not online:'),
    ("a missed answer takes that PC's rows away at once",
     '            if rows is not None:\n                st["rows"], st["ok"] = rows, self.clock()',
     '            st["rows"] = rows or []\n            if rows is not None:\n                st["ok"] = self.clock()'),
    ("a PC that stopped answering keeps its rows for ever",
     '                if st["ok"] is None or now - st["ok"] > HOUSE_Q_GRACE_S:\n                    continue\n'
     '                k = _house_addr(st.get("url"))',
     '                if st["ok"] is None:\n                    continue\n'
     '                k = _house_addr(st.get("url"))'),
    ("15 s is a minute",
     "HOUSE_Q_GRACE_S = 15.0 ",
     "HOUSE_Q_GRACE_S = 60.0 "),
    ("nothing stands for another row",
     "        drop = self._dedupe(srv, local, theirs)",
     "        drop = set()"),
    ("another PC's follower is shown beside the job it follows",
     '            drop.add((who, job) if pid == "" else (pid, oid))',
     '            if pid == "":\n                drop.add((who, job))'),
    ("a follower hides a job of that id on every PC (ids are a PC's own)",
     '            drop.add((who, job) if pid == "" else (pid, oid))\n        return drop',
     '            drop.add((who, job) if pid == "" else (pid, oid))\n'
     '        drop |= set((p, str(r.get("owner_job"))) for x, _o, r in mirrors if x == "" for p, _u, _r in theirs)\n'
     '        return drop'),
    ("the house's rows are put after this PC's, not in time",
     "    return _house_order([local] + theirs) if theirs else local",
     "    return (local + [r for rows in theirs for r in rows]) if theirs else local"),
    ("what waits is not kept below what happens now",
     "    return merge(waits) + merge(rest)",
     "    return merge([w + r for w, r in zip(waits, rest)])"),
    ("a PC that is this one in its own registry is asked",
     '            if pid != me and _HOUSE_ID_RE.match(pid) and url.startswith(("http://", "https://")):',
     '            if _HOUSE_ID_RE.match(pid) and url.startswith(("http://", "https://")):'),
    ("a row of a PC nobody knows is not refused",
     '    if peer is None:\n        return {"ok": False, "error": "unknown_pc"',
     '    if peer is None and False:\n        return {"ok": False, "error": "unknown_pc"'),
    ("the verb goes without the mark",
     'verb), data=b"{}", method="POST",\n                                headers={"Content-Type": "application/json", "X-PMS-Request": "1"})',
     'verb), data=b"{}", method="POST",\n                                headers={"Content-Type": "application/json"})'),
    ("a handed-over verb waits as long as it takes",
     "        with urllib.request.urlopen(rq, timeout=HOUSE_Q_VERB_S) as r:\n            code, raw",
     "        with urllib.request.urlopen(rq, timeout=30) as r:\n            code, raw"),
    ("5 s is half a minute",
     "HOUSE_Q_VERB_S = 5.0 ",
     "HOUSE_Q_VERB_S = 30.0 "),
    ("a dismissed row stays until the next answer",
     '                st["gone"][oid] = self.clock()',
     '                pass'),
    ("after a verb that PC is asked again only 2 s later",
     '            st["asked"] = None\n            if verb == "dismiss"',
     '            if verb == "dismiss"'),
    ("Clear takes the other PCs' rows too",
     '            srv.queue.clear_done()\n            return self._json({"ok": True})',
     '            srv.queue.clear_done()\n            house_q_of(srv).pcs.clear()\n            return self._json({"ok": True})'),
    ("the other PC's job is followed on its whole list",
     '            doc = http_get_json(owner + "/api/queue?own=1", timeout=8)\n            if doc is None:',
     '            doc = http_get_json(owner + "/api/queue", timeout=8)\n            if doc is None:'),
    # - after a quiet spell, and health (another PC's rows on their way; health asking for them, and its house_q mark)
    ("a look never says that another PC's rows are on their way",
     '            if n_asking:\n                doc["house"] = {"asking": n_asking}',
     '            if False:\n                doc["house"] = {"asking": n_asking}'),
    ("a PC nobody looked at for a while is asked as one that was asked all along",
     '                if st is not None and self._forgot(st, now):\n                    self.pcs.pop(pid, None)',
     '                if False:\n                    self.pcs.pop(pid, None)'),
    ("a PC that does not answer is on its way at every ask",
     'if st["busy"] and st["ok"] is None and st["n"] <= 1)',
     'if st["busy"] and st["ok"] is None)'),
    ("health asks nobody",
     '        hq.kick(srv)\n        return hq.sig()',
     '        return hq.sig()'),
    ("health's mark is the same whatever the rows",
     '        return hashlib.sha1("\\n".join(seen).encode("utf-8")).hexdigest()[:12] if seen else ""',
     '        return "4a6299c65c0d" if seen else ""'),
    ("health's mark stays when the rows are gone",
     '                          if st["ok"] is not None and now - st["ok"] <= HOUSE_Q_GRACE_S\n'
     '                          for oid, r in st["rows"] if oid not in st["gone"])',
     '                          if st["ok"] is not None\n'
     '                          for oid, r in st["rows"] if oid not in st["gone"])'),
    # - Start queue (handed to each PC whose rows hold one held for a press; a PC that does not answer is named)
    ("Start is not handed to the other PCs",
     '            more, missed = house_start(srv)',
     '            more, missed = 0, []'),
    ("a press handed over is handed on again",
     '            if str((parse_qs(urlparse(self.path).query).get("own") or [""])[0]).strip().lower() in ("1", "true", '
     '"yes"):\n                return self._json({"ok": True, "started": n_started})',
     '            if False:\n                return self._json({"ok": True, "started": n_started})'),
    ("Start is handed over as a press of the whole house",
     'url + "/api/queue/start?own=1"',
     'url + "/api/queue/start"'),
    ("Start is handed over unmarked",
     '"/api/queue/start?own=1", data=b"{}", method="POST",\n'
     '                                    headers={"Content-Type": "application/json", "X-PMS-Request": "1"})',
     '"/api/queue/start?own=1", data=b"{}", method="POST",\n'
     '                                    headers={"Content-Type": "application/json"})'),
    ("a PC whose rows hold nothing held is asked",
     '                  and any(r.get("state") == "held" and not r.get("waits")',
     '                  and any(r.get("state") is not None'),
    ("what waits for its console by itself counts as held for a press",
     '                  and any(r.get("state") == "held" and not r.get("waits")',
     '                  and any(r.get("state") == "held"'),
    ("a PC that did not answer Start is not named",
     '            if missed:\n                ans.update(',
     '            if False:\n                ans.update('),
    ("what the other PCs started is not counted",
     '            ans = {"ok": True, "started": n_started + more}',
     '            ans = {"ok": True, "started": n_started}'),
    # - a row that stood for another PC's job (cleared here, that job does not come back as a row of its own)
    ("a row that stood for another takes nothing with it when it goes",
     '        drop |= self._stood_rows(theirs, drop, now)\n',
     ''),
    ("a job hidden so stays hidden at work again",
     'if r is None or r.get("state") not in Queue.TERMINAL or _house_what(r) != what:',
     'if r is None or _house_what(r) != what:'),
    ("another job under that id stays hidden",
     'if r is None or r.get("state") not in Queue.TERMINAL or _house_what(r) != what:',
     'if r is None or r.get("state") not in Queue.TERMINAL:'),
    ("what is gone from its PC's list is remembered",
     'if r is None or r.get("state") not in Queue.TERMINAL or _house_what(r) != what:\n'
     '                    stood.pop(k, None)\n                    continue',
     'if r is None:\n                    continue\n'
     '                if r.get("state") not in Queue.TERMINAL or _house_what(r) != what:\n'
     '                    stood.pop(k, None)\n                    continue'),
    ("a row that follows a job hides another game's job under that id",
     '    return a == b if a and b else True',
     '    return True'),
    # - the PC a row follows, by its device id, whichever of its addresses the row names
    ("the PC a row follows is found by the address in the row alone",
     '            who = ("" if fid == me else fid) if fid else None\n',
     '            who = None\n'),
    ("a row that follows this PC's own job is taken for one of another PC's",
     '            who = ("" if fid == me else fid) if fid else None\n',
     '            who = fid or None\n'),
]

_one = os.environ.get("PMS_HOUSE_PERTURB", "")
if _one and "--perturb" not in sys.argv:
    _lab, _old, _new = PERTURB[int(_one)]
    with io.open(os.path.join(COMPANION, "server.py"), encoding="utf-8") as _f:
        _src = _f.read()
    if _src.count(_old) != 1:
        raise SystemExit("PERTURB-MISS: the text occurs %d times in server.py, not once" % _src.count(_old))
    S = types.ModuleType("server")
    S.__file__ = os.path.join(COMPANION, "server.py")
    sys.modules["server"] = S
    exec(compile(_src.replace(_old, _new), S.__file__, "exec"), S.__dict__)
else:
    import server as S                                               # noqa: E402 - (the --perturb parent runs none of it)

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    said = "" if cond or detail == "" else "  - %s" % (detail,)
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name, said[:900]))
    return bool(cond)


# ---- the house -------------------------------------------------------------------------------------------------------
LAP, CAS = "a1a1a1a1a1a1a1a1", "b2b2b2b2b2b2b2b2"          # this laptop, and Casita (made-up device ids)
HEARD = {}                   # label -> [(method, path, {header: value})] of every request a PC was asked
CLOCK = {}                   # label -> [the time its HouseQueue reads]
SPAWNS = {}                  # label -> how many asks its HouseQueue started
HELD = {}                    # label -> asks held back (a list) while a check needs the answer before them
SERVERS = []
CONSOLE_ROW = {"id": "ps5-dl-7", "lane": "console-fetch", "console": "ps5", "name": "Leonida", "state": "transferring",
               "pct": 30, "msg": "Downloading on the console", "ts": 4000}


def _console_rows(self):
    """What each PC mirrors of a console's own download - every PC of this house has the same one."""
    return [dict(CONSOLE_ROW)]


_REAL_OWED_ROWS = None


def _owed_rows(srv, rows):
    """pl_owed_rows, and what a PC's presses owe that its `owed_rows` names (the waiting rows' own rules are test_owed's)."""
    return [dict(r) for r in getattr(srv, "owed_rows", ())] + _REAL_OWED_ROWS(srv, rows)


def rig():
    global _REAL_OWED_ROWS
    if _REAL_OWED_ROWS is None:
        _REAL_OWED_ROWS = S.pl_owed_rows
    S.pl_owed_rows = _owed_rows
    S.Handler._pl_console_rows = _console_rows
    HEARD.clear()


class NoWorkQueue(S.Queue):
    def _grow_workers(self, n):
        self._workers = n


class QuickServer(S.ThreadingHTTPServer):
    """ThreadingHTTPServer without the name lookup of its bind (seconds per server on Windows)."""
    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[0], self.server_address[1]


def _heard(h):
    HEARD.setdefault(h.server.label, []).append((h.command, h.path, dict((k.lower(), v) for k, v in h.headers.items())))


class Ear(S.Handler):
    """The companion's own Handler, every request written down first."""
    def log_message(self, *a):
        pass

    def do_GET(self):
        _heard(self)
        if getattr(self.server, "mute", False) and self.path.startswith("/api/queue"):
            self.send_response(503)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        return S.Handler.do_GET(self)

    def do_POST(self):
        _heard(self)
        # (`start_once`: a second Start queue is refused, so one handed round between two PCs ends at the second hop
        # instead of going on for ever - the checks see the hop, and the run is not lost to it)
        if getattr(self.server, "start_once", False) and self.path.startswith("/api/queue/start") and len(
                [h for h in HEARD.get(self.server.label, []) if h[0] == "POST" and h[1].startswith("/api/queue/start")]) > 1:
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            self.send_response(503)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        return S.Handler.do_POST(self)


def companion(label, pid, name):
    """A PC of the house: the real Handler, its own Queue (no workers), its own registry and its own HouseQueue, whose
    clock is CLOCK[label] and whose asks are counted (and can be held back)."""
    srv = QuickServer(("127.0.0.1", 0), Ear)
    srv.daemon_threads = True
    port = srv.server_address[1]
    cfg = {"queue": {"max_parallel": 1}, "companion": {"port": port, "host": "127.0.0.1"}, "library": {},
           "device": {"id": pid, "name": name}, "ftp": {"port": 2121}, "consoles": []}
    srv.cfg = cfg
    srv.fleet = S.Fleet(cfg)
    srv.queue = NoWorkQueue(srv.fleet, {}, cfg)
    srv.queue.server = srv
    srv.fleet.server = srv
    srv.library = types.SimpleNamespace(file_registry={}, file_sizes={}, games=[], gen=0, last_scan_ms=0, cfg=cfg,
                                        is_empty=True, scan=lambda *a, **k: None)
    srv.transfers = {}
    srv.peers = S.PeerRegistry(cfg)
    srv.label, srv.pid, srv.name, srv.url = label, pid, name, "http://127.0.0.1:%d" % port
    CLOCK[label], SPAWNS[label] = [1000.0], 0

    def spawn(fn, label=label):
        SPAWNS[label] += 1
        if HELD.get(label) is not None:
            HELD[label].append(fn)
        else:
            S._house_spawn(fn)
    srv.house_q = S.HouseQueue(clock=lambda label=label: CLOCK[label][0], spawn=spawn)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    SERVERS.append(srv)
    return srv


class Stand(BaseHTTPRequestHandler):
    """Another PC as far as its queue goes: its /api/queue answer (`answer`), after `hang` seconds; a verb after
    `post_hang` seconds, answered `verb`."""
    def log_message(self, *a):
        pass

    def _say(self, doc, code=200):
        b = json.dumps(doc).encode("utf-8")
        try:
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        except OSError:
            pass                                     # (the asker gave up on it - that is what a hang is for)

    def do_GET(self):
        _heard(self)
        st = self.server.st
        if st.get("hang"):
            time.sleep(st["hang"])
        if self.path.split("?")[0] == "/api/queue":
            return self._say(st["answer"])
        return self._say({"error": "not found"}, 404)

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        _heard(self)
        st = self.server.st
        if st.get("post_hang"):
            time.sleep(st["post_hang"])
        return self._say(st.get("verb") or {"ok": True})


def stand_in(label, pid, name, rows, own=True, **st):
    srv = QuickServer(("127.0.0.1", 0), Stand)
    srv.daemon_threads = True
    doc = {"tasks": rows}
    if own:
        doc.update(own=True, pc={"id": pid, "name": name})
    srv.st = dict(st, answer=doc)
    srv.label, srv.pid, srv.name, srv.url = label, pid, name, "http://127.0.0.1:%d" % srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    SERVERS.append(srv)
    return srv


def closed_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def done():
    while SERVERS:
        s = SERVERS.pop()
        try:
            s.shutdown()
            s.server_close()
        except Exception:                            # noqa: BLE001
            pass
    HELD.clear()


def know(srv, *others, **kw):
    """`others` in srv's peer registry, as keepalive would have them (online unless online=False)."""
    for o in others:
        srv.peers.peers[o.pid] = {"id": o.pid, "name": o.name, "url": o.url, "lan_ip": "127.0.0.1",
                                  "online": kw.get("online", True)}


def ask(srv, method, path, timeout=40):
    """(status, answer, seconds) of one request, as a page sends it."""
    c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=timeout)
    t0 = time.time()
    c.request(method, path, body=b"{}" if method == "POST" else None, headers={"Content-Type": "application/json"})
    r = c.getresponse()
    raw = r.read()
    c.close()
    try:
        doc = json.loads(raw.decode("utf-8"))
    except ValueError:
        doc = {"raw": raw[:200]}
    return r.status, doc, time.time() - t0


def look(srv, path="/api/queue"):
    code, doc, _s = ask(srv, "GET", path)
    return doc.get("tasks") if code == 200 and isinstance(doc, dict) else doc


def ids(rows):
    return [r.get("id") for r in rows] if isinstance(rows, list) else rows


def settle(srv, pids=None, limit=10.0):
    """Wait until srv's asks (of `pids`, default every PC) have ended."""
    end = time.time() + limit
    while time.time() < end:
        with srv.house_q.lock:
            if not any(st["busy"] for p, st in srv.house_q.pcs.items() if pids is None or p in pids):
                return True
        time.sleep(0.01)
    return False


def tick(srv, s):
    CLOCK[srv.label][0] += s


def hold(srv):
    """srv's next asks wait (release starts them): a look meanwhile is answered from what the last answers left."""
    HELD[srv.label] = []


def release(srv):
    for fn in HELD.pop(srv.label, None) or []:
        S._house_spawn(fn)


def heard(srv, method=None, start=""):
    return [h for h in HEARD.get(srv.label, []) if (method is None or h[0] == method) and h[1].startswith(start)]


def task(srv, **kw):
    """A row of srv's Queue, as its lanes would have left it."""
    tid = srv.queue.add(dict(kw))
    with srv.queue.lock:
        srv.queue.tasks[tid].update(kw)
    return tid


def casita_rows(cas, lap=None):
    """Casita as it was measured: a homebrew that is a backup (a download row and the install it handed over), a plain
    payload on its way, a backup it sends to the console for a press on the laptop, and a waiting row."""
    task(cas, name="PC5", lane="fetch", kind="fetch", console="", state="playable", pct=100, ts=1000,
         msg="PC5 is on the PS5 2 (14.42).",
         phb={"item": "pc5", "outcome": "installed", "steps": [
             {"k": "download", "state": "done"}, {"k": "unpack", "state": "done"},
             {"k": "deliver", "state": "done", "console": "ps5-1", "child": "job-2"},
             {"k": "note", "state": "done", "console": "ps5-1"}]})
    task(cas, name="PC5", lane="mount", kind="backup", console="ps5-1", state="playable", pct=100, ts=1500,
         msg="Installed from the drive")
    task(cas, name="Leonida", lane="fetch", kind="fetch", console="", state="transferring", pct=40, ts=3000,
         msg="Downloading", detail="x" * 6000,             # (an answer of more than 4 KB comes packed)
         phb={"item": "leonida", "outcome": "", "steps": [{"k": "download", "state": "doing"},
                                                          {"k": "deliver", "state": "todo", "console": "ps5"}]})
    task(cas, name="Game", lane="mount", kind="backup", console="ps5", state="transferring", pct=20, ts=3500,
         msg="Uploading backup")
    cas.owed_rows = [{"id": "owed-0123456789ab", "name": "ShadowMountPlus", "lane": "fetch", "kind": "fetch",
                      "console": "", "state": "held", "waits": "console-off", "pct": 0, "ts": 5000,
                      "msg": "It goes to the PS5 by itself when it is on", "phb": {"steps": [], "outcome": ""}}]


def laptop_rows(lap, cas):
    """The laptop: a game queued, the task that follows Casita's job-4, one that follows a job-3 of ANOTHER PC (ids are
    a PC's own), and a download of its own with the install it handed over."""
    task(lap, name="Astro", lane="install", kind="base", console="ps5", state="queued", ts=2000)
    task(lap, name="Game", lane="peer-delegate", kind="backup", console="ps5", state="transferring", pct=20, ts=3400,
         owner_url=cas.url, owner_job="job-4", from_pc="Casita", msg="Uploading backup (on Casita)")
    task(lap, name="Other", lane="peer-delegate", kind="backup", console="ps5", state="transferring", ts=3600,
         owner_url="http://127.0.0.1:9", owner_job="job-3", from_pc="Den")
    task(lap, name="Mupen64Plus", lane="fetch", kind="fetch", console="", state="playable", ts=2500,
         phb={"item": "mupen", "outcome": "installed", "steps": [{"k": "deliver", "state": "done", "child": "job-5"}]})
    task(lap, name="Mupen64Plus", lane="install", kind="app", console="ps5", state="playable", ts=2600)


# ---- ?own=1 ----------------------------------------------------------------------------------------------------------
def t_own():
    print("?own=1: a PC's own rows")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    try:
        casita_rows(cas)
        laptop_rows(lap, cas)
        know(cas, lap)
        own = ask(cas, "GET", "/api/queue?own=1")[1]
        ok("own: its waiting rows, then its Queue's tasks, in its own order - and it says which PC it is",
           ids(own.get("tasks")) == ["owed-0123456789ab", "job-1", "job-2", "job-3", "job-4"] and own.get("own") is True
           and own.get("pc") == {"id": CAS, "name": "Casita"}, (ids(own.get("tasks")), own.get("pc")))
        full = look(cas)
        ok("own: no console's mirror row (each PC draws its own), while its whole list has one",
           "ps5-dl-7" in ids(full) and "ps5-dl-7" not in ids(own.get("tasks")), (ids(full), ids(own.get("tasks"))))
        settle(cas)
        tick(cas, 2.5)
        full = look(cas)                                     # (the laptop's rows are in hand now)
        settle(cas)
        own = ask(cas, "GET", "/api/queue?own=1")[1]
        ok("own: no other PC's row, even with the laptop's in hand",
           any(str(i).startswith("peer:%s:" % LAP) for i in ids(full))
           and not [r for r in own.get("tasks") or [] if r.get("remote") or str(r.get("id")).startswith("peer:")],
           (ids(full), ids(own.get("tasks"))))
        n, m = SPAWNS["cas"], len(heard(lap, "GET", "/api/queue?own=1"))
        for _ in range(3):
            tick(cas, 2.5)
            ask(cas, "GET", "/api/queue?own=1")
        settle(cas)
        ok("own: asks no PC anything itself", SPAWNS["cas"] == n and len(heard(lap, "GET", "/api/queue?own=1")) == m,
           (SPAWNS["cas"], n, heard(lap, "GET", "/api/queue")))
    finally:
        done()


# ---- the merge -------------------------------------------------------------------------------------------------------
def t_merge():
    print("the house's queue: Casita's rows on the laptop")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    try:
        casita_rows(cas)
        laptop_rows(lap, cas)
        know(lap, cas)
        know(cas, lap)
        hold(lap)
        first = look(lap)
        release(lap)
        ok("merge: the first look answers with the laptop's own rows at once - Casita's come with a later one",
           ids(first) == ["job-1", "job-2", "job-3", "job-4", "job-5", "ps5-dl-7"], ids(first))
        settle(lap)
        rows = look(lap)
        P = "peer:%s:" % CAS
        ok("merge: Casita's own rows among the laptop's, by time - what waits first, Casita's console mirror and the job "
           "the laptop follows left out",
           ids(rows) == [P + "owed-0123456789ab", P + "job-1", P + "job-2", "job-1", P + "job-3", "job-2", "job-3",
                         "job-4", "job-5", "ps5-dl-7"], ids(rows))
        theirs = [r for r in rows if str(r.get("id")).startswith(P)]
        ok("rewrite: each of Casita's rows is marked remote and names its PC",
           len(theirs) == 4 and all(r.get("remote") is True and r.get("pc") == {"id": CAS, "name": "Casita"}
                                    for r in theirs), [(r.get("id"), r.get("remote"), r.get("pc")) for r in theirs])
        by = dict((r.get("id"), r) for r in rows)
        dl = by.get(P + "job-1") or {}
        ok("rewrite: every child its steps name is that PC's row, called the same way - and the rest is as Casita said",
           [s.get("child") for s in (dl.get("phb") or {}).get("steps") or [] if s.get("child")] == [P + "job-2"]
           and P + "job-2" in by and dl.get("state") == "playable" and (dl.get("phb") or {}).get("outcome") == "installed"
           and dl.get("msg") == "PC5 is on the PS5 2 (14.42)." and by[P + "job-2"].get("console") == "ps5-1",
           (dl, by.get(P + "job-2")))
        ok("rewrite: a big answer comes packed and is read whole",
           len((by.get(P + "job-3") or {}).get("detail") or "") == 6000 and (by.get(P + "job-3") or {}).get("pct") == 40,
           (by.get(P + "job-3") or {}).get("pct"))
        mine = [r for r in rows if not str(r.get("id")).startswith("peer:")]
        ok("rewrite: the laptop's own rows are as they were - no mark, their own ids, their own children",
           not [r for r in mine if "remote" in r or "pc" in r]
           and [s.get("child") for s in (by.get("job-4") or {}).get("phb", {}).get("steps", [])] == ["job-5"], mine)
        ok("peer-mount: the laptop's task that follows Casita's job-4 stands for it - that job is not shown beside it",
           P + "job-4" not in by and by.get("job-2", {}).get("owner_job") == "job-4", ids(rows))
        ok("peer-mount: ids are a PC's own - a task that follows another PC's job-3 hides nothing of Casita's",
           P + "job-3" in by, ids(rows))
        look(cas)
        settle(cas)
        crow = look(cas)
        L = "peer:%s:" % LAP
        ok("peer-mount: on Casita, its own job-4 stands for the laptop's task that follows it - the rest of the laptop's "
           "rows are there", "job-4" in ids(crow) and L + "job-2" not in ids(crow)
           and set([L + "job-1", L + "job-3", L + "job-4", L + "job-5"]) <= set(ids(crow)), ids(crow))
    finally:
        done()


def t_third():
    print("a third PC")
    rig()
    lap = companion("lap", LAP, "ASUS-LAP")
    den = stand_in("den", "d4d4d4d4d4d4d4d4", "Den", [{"id": "job-1", "lane": "mount", "kind": "backup", "state":
                                                       "transferring", "ts": 100, "name": "Game"}])
    bea = stand_in("bea", "e5e5e5e5e5e5e5e5", "Bea", [
        {"id": "job-7", "lane": "peer-delegate", "kind": "backup", "state": "transferring", "ts": 101, "name": "Game",
         "owner_url": den.url, "owner_job": "job-1"},
        {"id": "job-8", "lane": "install", "kind": "base", "state": "queued", "ts": 102, "name": "Astro"}])
    try:
        know(lap, bea)
        look(lap)
        settle(lap)
        alone = ids(look(lap))
        know(lap, den)
        tick(lap, 2.5)
        look(lap)
        settle(lap)
        both = ids(look(lap))
        ok("a third PC: with Den's own job in the list, Bea's task that follows it is not shown - the job is",
           "peer:d4d4d4d4d4d4d4d4:job-1" in both and "peer:e5e5e5e5e5e5e5e5:job-7" not in both
           and "peer:e5e5e5e5e5e5e5e5:job-8" in both, both)
        ok("a third PC: ...and with Den not in the list, Bea's task is all there is of it, and it is shown",
           "peer:e5e5e5e5e5e5e5e5:job-7" in alone, alone)
    finally:
        done()


# ---- the PC a row follows, by its device id --------------------------------------------------------------------------
GAME_KEY = "Game%20%5Bv1%5D-PPSA01234.ffpfsc"


def _job(oid, title="PPSA01234"):
    return {"id": oid, "lane": "mount", "kind": "backup", "console": "ps5-0", "title_id": title, "key": GAME_KEY,
            "state": "transferring", "pct": 30, "ts": 2000, "name": "Game"}


def _follower(oid, owner_url, owner_job, from_id):
    """A row that follows another PC's job, as the install route and _run_peer_delegate leave it: owner_url is the
    address it was given (that PC's own word, lan_url), from_id that PC's device id."""
    return {"id": oid, "lane": "peer-delegate", "kind": "backup", "console": "ps5-0", "title_id": "PPSA01234",
            "state": "transferring", "pct": 30, "ts": 1900, "owner_url": owner_url, "owner_job": owner_job,
            "owner_key": GAME_KEY, "from_id": from_id, "from_pc": "ASUS-LAP", "name": "Game"}


class _Mine(object):
    """This PC's addresses as lan_ip() and local_ips() say them, for the length of a with-block."""

    def __init__(self, *ips):
        self.ips = list(ips)

    def __enter__(self):
        self.was = (S.lan_ip, S.local_ips)
        S.lan_ip, S.local_ips = (lambda: self.ips[0]), (lambda: list(self.ips))
        return self

    def __exit__(self, *a):
        S.lan_ip, S.local_ips = self.was


def _house_of(me, name, peer, now):
    """(a stand-in server for the PC `me`, its HouseQueue) - no socket: `peer` = (pc id, its name, its address, the
    address it gives itself) is in the registry, online, and its rows are put in hand by _hand."""
    srv = types.SimpleNamespace(cfg={"companion": {"port": 8710}, "device": {"id": me, "name": name}},
                                peers=S.PeerRegistry({"companion": {"port": 8710}, "device": {"id": me, "name": name}}))
    pid, pname, url, lan = peer
    srv.peers.peers[pid] = {"id": pid, "name": pname, "url": url, "lan_ip": lan, "online": True,
                            "last_seen": S.now_ms()}
    srv.house_q = S.HouseQueue(clock=lambda: now[0], spawn=lambda fn: None)
    return srv, srv.house_q


def _hand(hq, srv, pid, name, rows, now):
    """`rows` as the last answer of `pid`'s ?own=1, given just now."""
    url = srv.peers.by_id(pid)["url"]
    hq.pcs[pid] = {"rows": [x for x in (S.house_row(r, pid, name) for r in rows) if x], "ok": now[0], "asked": now[0],
                   "busy": False, "gone": {}, "off": False, "n": 1, "name": name, "url": url}


def _shown(hq, srv, local):
    return [r.get("id") for r in local] + [r.get("id") for rows in hq.rows(srv, local) for r in rows]


def t_by_id():
    print("the PC a row follows is known by its device id, not by the address in the row")
    P, L = "peer:%s:" % LAP, "peer:%s:" % CAS
    now = [1000.0]
    # ON CASITA: the laptop sends the backup, Casita follows its job-12
    with _Mine("10.250.0.79"):
        # (A) the laptop is on its cable (.89) and its Wi-Fi (.87) in one network: the sweep reached it at .87, and the
        # row was given its own word - the cable
        srv, hq = _house_of(CAS, "Casita", (LAP, "ASUS-LAP", "http://10.250.0.87:8710", "10.250.0.89"), now)
        _hand(hq, srv, LAP, "ASUS-LAP", [_job("job-12")], now)
        local = [_follower("job-3", "http://10.250.0.89:8710", "job-12", LAP)]
        a = _shown(hq, srv, local)
        # (B) the laptop moved to .87, and the row still names .89 (its next poll moves it)
        srv, hq = _house_of(CAS, "Casita", (LAP, "ASUS-LAP", "http://10.250.0.87:8710", "10.250.0.87"), now)
        _hand(hq, srv, LAP, "ASUS-LAP", [_job("job-12")], now)
        b = _shown(hq, srv, local)
        # (control) the laptop's job-12 is another game (the laptop was started again): it is not the one followed
        _hand(hq, srv, LAP, "ASUS-LAP", [_job("job-12", title="CUSA07777")], now)
        other = _shown(hq, srv, local)
    ok("by id: on a PC on its cable and Wi-Fi, one install is one row - the row that follows its job stands for it, "
       "whichever of its addresses each names", a == ["job-3"], a)
    ok("by id: ...and of a PC that moved, before the row follows it to its new address", b == ["job-3"], b)
    ok("by id: ...while a job of another game under that id is shown beside it", other == ["job-3", P + "job-12"],
       other)
    # ON THE LAPTOP: Casita follows the laptop's own job-7
    with _Mine("10.250.0.87") as mine:
        # (C) the laptop moved from .89 to .87, and Casita's row still names .89 - an address this PC no longer has
        srv, hq = _house_of(LAP, "ASUS-LAP", (CAS, "Casita", "http://10.250.0.79:8710", "10.250.0.79"), now)
        _hand(hq, srv, CAS, "Casita", [_follower("job-40", "http://10.250.0.89:8710", "job-7", LAP)], now)
        c = _shown(hq, srv, [_job("job-7")])
        # (D) before the move the laptop's own addresses were read (kept a minute); 30 s after it Casita's row names .87
        mine.ips = ["10.250.0.89"]
        srv, hq = _house_of(LAP, "ASUS-LAP", (CAS, "Casita", "http://10.250.0.79:8710", "10.250.0.79"), now)
        _hand(hq, srv, CAS, "Casita", [_follower("job-40", "http://10.250.0.89:8710", "job-7", LAP)], now)
        d0 = _shown(hq, srv, [_job("job-7")])
        mine.ips = ["10.250.0.87"]
        now[0] += 30
        _hand(hq, srv, CAS, "Casita", [_follower("job-40", "http://10.250.0.87:8710", "job-7", LAP)], now)
        d = _shown(hq, srv, [_job("job-7")])
    ok("by id: on the PC that sends it, another PC's row that follows its job is not shown beside it - also when that "
       "row names the address this PC had before it moved", c == ["job-7"] and L + "job-40" not in c, c)
    ok("by id: ...and in the minute after a move, while this PC's own addresses are the ones it read before",
       d0 == ["job-7"] and d == ["job-7"], (d0, d))


def t_older():
    print("an older PC, and a registry that holds this PC itself")
    rig()
    lap = companion("lap", LAP, "ASUS-LAP")
    task(lap, name="Astro", lane="install", kind="base", console="ps5", state="queued", ts=2000)
    eld = stand_in("eld", "f6f6f6f6f6f6f6f6", "Eld", [
        dict(CONSOLE_ROW, id="ps5-dl-3"),
        {"id": "peer:0a0a0a0a0a0a0a0a:job-1", "remote": True, "pc": {"id": "0a0a0a0a0a0a0a0a", "name": "Far"},
         "lane": "install", "state": "queued", "ts": 10},
        {"id": "job-1", "lane": "install", "kind": "base", "state": "queued", "ts": 11, "name": "Astro"}], own=False)
    try:
        know(lap, eld, lap)                          # (and this PC itself, as a confused registry could hold it)
        look(lap)
        settle(lap)
        rows = ids(look(lap))
        ok("an older PC that sends its whole list: only its own row is shown - its console mirror row and another PC's "
           "row inside it are left out", [i for i in rows if str(i).startswith("peer:")] == ["peer:f6f6f6f6f6f6f6f6:job-1"],
           rows)
        ok("a registry that holds this PC itself: it never asks itself, and shows none of its own rows twice",
           not heard(lap, "GET", "/api/queue?own=1") and not [i for i in rows if str(i).startswith("peer:%s" % LAP)],
           (heard(lap, "GET"), rows))
    finally:
        done()


# ---- 2 s, 15 s, and never waiting ------------------------------------------------------------------------------------
def t_rate_and_grace():
    print("every 2 s at most, 15 s of grace")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    try:
        casita_rows(cas)
        know(lap, cas)
        asks = lambda: len(heard(cas, "GET", "/api/queue?own=1"))       # noqa: E731
        for _ in range(5):
            look(lap)
            settle(lap)
        ok("2 s: five looks in a row ask Casita once", asks() == 1, asks())
        tick(lap, 1.9)
        look(lap)
        settle(lap)
        n19 = asks()
        tick(lap, 0.2)
        look(lap)
        settle(lap)
        ok("2 s: ...not again 1.9 s after its ask, and again 2.1 s after it", n19 == 1 and asks() == 2, (n19, asks()))
        P = "peer:%s:" % CAS
        cas.mute = True                              # (Casita stops answering)
        t_ok = CLOCK["lap"][0]
        rows_at = {}
        for s in (2.2, 4.4, 6.6, 8.8, 11.0, 13.2, 14.0):
            CLOCK["lap"][0] = t_ok + s
            look(lap)
            settle(lap)
            rows_at[s] = len([i for i in ids(look(lap)) if str(i).startswith(P)])
        ok("15 s: a PC that stops answering keeps its last rows - asked all the while, 14 s after its last answer",
           all(v == 5 for v in rows_at.values()) and asks() > 4, (rows_at, asks()))
        CLOCK["lap"][0] = t_ok + 15.5
        gone = [i for i in ids(look(lap)) if str(i).startswith(P)]
        settle(lap)
        ok("15 s: ...then its rows go", gone == [] and [i for i in ids(look(lap)) if str(i).startswith(P)] == [], gone)
        cas.mute = False
        tick(lap, 2.5)
        look(lap)
        settle(lap)
        back = [i for i in ids(look(lap)) if str(i).startswith(P)]
        ok("15 s: ...and they are back with its next answer", len(back) == 5, back)
    finally:
        done()


def t_registry_off():
    print("a PC the registry has just marked off")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    try:
        casita_rows(cas)
        know(lap, cas)
        look(lap)
        settle(lap)
        P = "peer:%s:" % CAS
        asks = lambda: len(heard(cas, "GET", "/api/queue?own=1"))       # noqa: E731
        lap.peers.peers[CAS]["online"] = False       # (one look at its whole library did not answer in time)
        shown = []
        for _ in range(8):                           # 20 s of looks, 2.5 s apart
            tick(lap, 2.5)
            look(lap)
            settle(lap)
            shown.append(len([i for i in ids(look(lap)) if str(i).startswith(P)]))
        ok("registry: a PC it has just marked off that still answers here is asked on, and its rows stay",
           asks() == 9 and shown == [5] * 8, (asks(), shown))
        cas.mute = True                              # (now it does not answer here either)
        for _ in range(8):
            tick(lap, 2.5)
            look(lap)
            settle(lap)
        n = asks()
        for _ in range(2):
            tick(lap, 2.5)
            look(lap)
            settle(lap)
        ok("registry: ...and once it stops answering here too, its rows go 15 s on and it is asked no more",
           asks() == n and not [i for i in ids(look(lap)) if str(i).startswith(P)], (n, asks()))
    finally:
        done()


def t_never_waits():
    print("a PC that does not answer never holds the Queue up")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    hang = stand_in("hang", "c3c3c3c3c3c3c3c3", "Attic", [{"id": "job-1", "state": "queued", "ts": 1}], hang=6)
    off = stand_in("off", "9b9b9b9b9b9b9b9b", "Shed", [{"id": "job-1", "state": "queued", "ts": 1}])
    try:
        casita_rows(cas)
        know(lap, cas, hang)
        know(lap, off, online=False)
        took = []
        for _ in range(3):
            took.append(ask(lap, "GET", "/api/queue")[2])
            settle(lap, [CAS])
            tick(lap, 2.5)
        ok("never waits: three looks while Attic hangs, each answered at once", max(took) < 1.5, took)
        ok("never waits: ...and Attic is asked once while its ask is out, not at every look",
           len(heard(hang, "GET", "/api/queue")) == 1, heard(hang, "GET"))
        rows = ids(look(lap))
        ok("never waits: ...and the PC that hangs costs none of Casita's rows",
           len([i for i in rows if str(i).startswith("peer:%s:" % CAS)]) == 5
           and not [i for i in rows if str(i).startswith("peer:c3c3")], rows)
        ok("a PC the registry says is off is not asked", not heard(off), heard(off))
    finally:
        done()


# ---- the verbs -------------------------------------------------------------------------------------------------------
def t_verbs():
    print("X, Retry and dismiss of another PC's row")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    hang = stand_in("hang", "c3c3c3c3c3c3c3c3", "Attic", [], post_hang=8)
    dot = types.SimpleNamespace(pid="7c7c7c7c7c7c7c7c", name="Porch", url="http://127.0.0.1:%d" % closed_port())
    try:
        casita_rows(cas)
        task(lap, name="Astro", lane="install", kind="base", console="ps5", state="queued", ts=2000)
        know(lap, cas, hang, dot)
        look(lap)
        settle(lap, [CAS])
        P = "peer:%s:" % CAS
        before = len(heard(cas, "POST"))
        code, ans, _s = ask(lap, "POST", "/api/queue/%sjob-3/cancel" % P)
        st3 = (cas.queue.tasks["job-3"]["state"], cas.queue.tasks["job-3"]["cancel"])
        ok("X: Casita stops its own task (one at work is told to stop), and Casita's answer is the answer",
           code == 200 and ans == {"ok": True} and st3 == ("transferring", True), (code, ans, st3))
        sent = heard(cas, "POST")[before:]
        ok("X: ...handed to Casita's own route once, marked", [(m, p) for m, p, _h in sent] == [
            ("POST", "/api/queue/job-3/cancel")] and sent[0][2].get("x-pms-request") == "1", sent)
        n = SPAWNS["lap"]
        look(lap)
        ok("X: ...and Casita is asked for its rows at the next look, not 2 s later", SPAWNS["lap"] == n + 1,
           (n, SPAWNS["lap"]))
        settle(lap, [CAS])
        with cas.queue.lock:
            cas.queue.tasks["job-3"]["state"] = "canceled"           # (as its lane leaves it once it has stopped)
        code, ans, _s = ask(lap, "POST", "/api/queue/%sjob-3/retry" % P)
        ok("Retry: Casita queues it again", code == 200 and ans.get("ok") is True
           and cas.queue.tasks["job-3"]["state"] == "queued", (code, ans, cas.queue.tasks["job-3"]["state"]))
        code, ans, _s = ask(lap, "POST", "/api/queue/%sjob-3/dismiss" % P)
        ok("dismiss: Casita refuses one that runs - and its refusal is the answer",
           code == 200 and ans == {"ok": False} and "job-3" in cas.queue.tasks, (code, ans))
        hold(lap)                                    # (the next answer waits: the look below is the last answer's)
        code, ans, _s = ask(lap, "POST", "/api/queue/%sjob-1/dismiss" % P)
        now = ids(look(lap))
        release(lap)
        ok("dismiss: a finished row goes from Casita, and from the laptop's next look at once",
           code == 200 and ans.get("ok") is True and "job-1" not in cas.queue.tasks and P + "job-1" not in now
           and P + "job-2" in now, (code, ans, now))
        settle(lap, [CAS])
        code, ans, _s = ask(lap, "POST", "/api/queue/peer%%3A%s%%3Ajob-2/dismiss" % CAS)
        ok("dismiss: an id the page sends encoded is the same row", code == 200 and ans.get("ok") is True
           and "job-2" not in cas.queue.tasks, (code, ans))
        # REFUSED, AND NOTHING SENT ANYWHERE
        sent = sum(len(heard(x, "POST")) for x in (cas, hang, lap))
        bad = [ask(lap, "POST", "/api/queue/peer:0000000000000000:job-4/cancel"),
               ask(lap, "POST", "/api/queue/peer:%s:job-1/cancel" % LAP)]
        ok("refused: a row of a PC nobody knows, and this PC's own row called another's - nothing is changed",
           [(c, a.get("error")) for c, a, _s in bad] == [(404, "unknown_pc")] * 2
           and lap.queue.tasks["job-1"]["state"] == "queued" and cas.queue.tasks["job-4"]["state"] == "transferring",
           [(c, a) for c, a, _s in bad])
        bad = [ask(lap, "POST", "/api/queue/peer:%s:job%%2F4/cancel" % CAS),
               ask(lap, "POST", "/api/queue/peer:%s:peer:%s:job-1/cancel" % (CAS, LAP)),
               ask(lap, "POST", "/api/queue/peer:%s:/cancel" % CAS)]
        ok("refused: an id no Queue gives - a path, another PC's row inside a row, nothing at all",
           [(c, a.get("error")) for c, a, _s in bad] == [(400, "bad_row")] * 3, [(c, a) for c, a, _s in bad])
        ok("refused: ...and nothing was sent to any PC", sum(len(heard(x, "POST")) for x in (cas, hang, lap)) == sent + 5,
           [(h[0], h[1]) for x in (cas, hang, lap) for h in heard(x, "POST")][-8:])
        code, ans, s = ask(lap, "POST", "/api/queue/peer:7c7c7c7c7c7c7c7c:job-1/cancel")
        ok("a PC that is not there: the answer says so by its name", code == 502 and ans.get("error") == "pc_unreachable"
           and "Porch" in str(ans.get("message")), (code, ans, s))
        code, ans, s = ask(lap, "POST", "/api/queue/peer:c3c3c3c3c3c3c3c3:job-1/cancel")
        ok("a PC that does not answer: the answer comes within the short wait (5 s), well before the page's 12 s",
           code == 502 and ans.get("error") == "pc_unreachable" and 4.0 <= s < 7.5, (code, ans, round(s, 2)))
    finally:
        done()


def t_clear():
    print("Clear")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    try:
        casita_rows(cas)
        task(lap, name="Astro", lane="install", kind="base", console="ps5", state="playable", ts=2000)
        task(lap, name="Bloom", lane="install", kind="base", console="ps5", state="queued", ts=2100)
        know(lap, cas)
        look(lap)
        settle(lap)
        before = len(heard(cas))
        hold(lap)                                    # (the look below is what the laptop holds of Casita's rows)
        code, ans, _s = ask(lap, "POST", "/api/queue/clear")
        rows = ids(look(lap))
        release(lap)
        P = "peer:%s:" % CAS
        ok("Clear: the laptop's own finished rows go, its own unfinished one stays", code == 200 and "job-1" not in rows
           and "job-2" in rows, rows)
        ok("Clear: ...and none of Casita's - they are still on Casita and still in the laptop's Queue",
           sorted(cas.queue.tasks) == ["job-1", "job-2", "job-3", "job-4"] and P + "job-1" in rows and P + "job-2" in rows
           and not [h for h in heard(cas)[before:] if h[0] == "POST"], (sorted(cas.queue.tasks), rows))
    finally:
        done()


def t_loops():
    print("two PCs that know each other")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    try:
        casita_rows(cas)
        laptop_rows(lap, cas)
        know(lap, cas)
        know(cas, lap)
        look(lap)
        settle(lap)
        ok("loops: the laptop's look asks Casita's own rows once, and Casita asks nobody back",
           len(heard(cas, "GET", "/api/queue?own=1")) == 1 and not heard(lap, "GET", "/api/queue?own=1")
           and SPAWNS["cas"] == 0,
           (heard(cas, "GET"), heard(lap, "GET"), SPAWNS["cas"]))
        look(cas)
        settle(cas)
        tick(lap, 2.5)
        look(lap)
        settle(lap)
        rows = look(lap)
        ok("loops: ...and with each PC holding the other's rows, no row comes back to the PC it is from",
           not [r for r in rows if (r.get("pc") or {}).get("id") == LAP or str(r.get("id")).count("peer:") > 1]
           and len(heard(lap, "GET", "/api/queue?own=1")) == 1, ids(rows))
    finally:
        done()


def t_lane():
    print("the lane that follows another PC's job")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    try:
        casita_rows(cas)
        with cas.queue.lock:
            cas.queue.tasks["job-4"].update(state="playable", pct=100, msg="Installed from the drive")
        t = {"id": "job-1", "name": "Game", "lane": "peer-delegate", "kind": "backup", "console": "ps5", "state":
             "transferring", "pct": 0, "cancel": False, "owner_url": cas.url, "owner_job": "job-4", "from_pc": "Casita"}
        th = threading.Thread(target=lap.queue._run_peer_delegate, args=(t,), daemon=True)
        th.start()
        th.join(30)
        got = [p for m, p, _h in heard(cas, "GET")]
        ok("lane: it follows the other PC's job on that PC's own rows, and that PC asks nobody for it",
           t.get("state") == "playable" and got and all(p == "/api/queue?own=1" for p in got) and SPAWNS["cas"] == 0,
           (t.get("state"), got, SPAWNS["cas"]))
    finally:
        done()


# ---- after a quiet spell, and health --------------------------------------------------------------------------------
def t_quiet():
    print("the first look after a quiet spell")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    dot = types.SimpleNamespace(pid="7c7c7c7c7c7c7c7c", name="Porch", url="http://127.0.0.1:%d" % closed_port())
    try:
        casita_rows(cas)
        know(lap, cas)
        P = "peer:%s:" % CAS
        theirs = lambda d: [i for i in ids(d.get("tasks")) if str(i).startswith(P)]    # noqa: E731
        look(lap)
        settle(lap)
        warm = ask(lap, "GET", "/api/queue")[1]
        tick(lap, 16.0)                              # nobody looked at the laptop for 16 s: no page was open
        hold(lap)                                    # (Casita's answer waits: the look below is what was in hand)
        code, cold, _s = ask(lap, "GET", "/api/queue")
        release(lap)
        ok("quiet: 16 s after the last look the first one has none of Casita's rows - and says they are on their way",
           code == 200 and theirs(cold) == [] and cold.get("house") == {"asking": 1}
           and len(theirs(warm)) == 5 and "house" not in warm, (theirs(cold), cold.get("house"), warm.get("house")))
        settle(lap)
        again = ask(lap, "GET", "/api/queue")[1]     # the one more look the page makes 1.2 s on (pollQueue)
        ok("quiet: ...and the look the page makes a moment later has all five, and nothing is on its way any more",
           len(theirs(again)) == 5 and "house" not in again, (theirs(again), again.get("house")))
        know(lap, dot)                               # A PC THAT DOES NOT ANSWER counts once
        tick(lap, 2.5)
        hold(lap)
        first = ask(lap, "GET", "/api/queue")[1]
        release(lap)
        settle(lap)
        tick(lap, 2.5)
        hold(lap)
        later = ask(lap, "GET", "/api/queue")[1]
        release(lap)
        settle(lap)
        ok("quiet: a PC that does not answer is on its way at its first ask only - its later asks are no reason for "
           "the page to ask again", first.get("house") == {"asking": 1} and "house" not in later
           and SPAWNS["lap"] >= 5, (first.get("house"), later.get("house"), SPAWNS["lap"]))
    finally:
        done()


def t_health():
    print("health keeps the house's rows in hand, and says when they changed")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    hang = stand_in("hang", "c3c3c3c3c3c3c3c3", "Attic", [{"id": "job-1", "state": "queued", "ts": 1}], hang=6)
    try:
        casita_rows(cas)
        P = "peer:%s:" % CAS
        theirs = lambda d: [i for i in ids(d.get("tasks")) if str(i).startswith(P)]    # noqa: E731
        mark = lambda: ask(lap, "GET", "/api/health")[1].get("house_q")               # noqa: E731
        alone = mark()
        know(lap, cas)
        for _ in range(4):                           # a page with its drawer shut: health every 6 s, the queue never
            ask(lap, "GET", "/api/health")
            settle(lap)
            tick(lap, 6.0)
        n = len(heard(cas, "GET", "/api/queue?own=1"))
        code, doc, _s = ask(lap, "GET", "/api/queue")                                    # the drawer opens 24 s on
        ok("health: with only health asked for 24 s, Casita is asked for its rows all along - and the drawer that "
           "opens then has them at once", n == 4 and code == 200 and len(theirs(doc)) == 5 and "house" not in doc,
           (n, theirs(doc), doc.get("house")))
        m1 = mark()
        settle(lap)
        tick(lap, 2.5)
        m2 = mark()
        settle(lap)
        ok("health: no mark while this PC knows no other PC; a mark once Casita's rows are in hand - the same one while "
           "nothing changes there", alone == "" and len(m1 or "") == 12 and m2 == m1, (alone, m1, m2))
        task(cas, name="Bloom", lane="install", kind="base", console="ps5", state="queued", ts=6000)
        tick(lap, 2.5)
        mark()
        settle(lap)
        m3 = mark()                                  # (the answer of the ask the last one started)
        settle(lap)
        cas.mute = True                              # Casita stops answering: its rows go 15 s on
        for _ in range(7):
            tick(lap, 2.5)
            mark()
            settle(lap)
        m4 = mark()
        ok("health: ...another mark once Casita started something, and none once its rows are gone",
           m3 not in ("", m1) and m4 == "", (m1, m3, m4))
        cas.mute = False
        know(lap, hang)
        took = []
        for _ in range(3):
            took.append(ask(lap, "GET", "/api/health")[2])
            settle(lap, [CAS])
            tick(lap, 2.5)
        ok("health: never waits for a PC - three asks while Attic hangs, each answered at once", max(took) < 1.5, took)
    finally:
        done()


# ---- Start queue -----------------------------------------------------------------------------------------------------
def t_start():
    print("Start queue in a house")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    den = stand_in("den", "d4d4d4d4d4d4d4d4", "Den", [
        {"id": "job-1", "lane": "install", "kind": "base", "state": "playable", "ts": 8, "name": "Old"},
        {"id": "owed-0123456789ab", "lane": "fetch", "kind": "fetch", "state": "held", "waits": "console-off", "ts": 7,
         "name": "ShadowMountPlus"}])
    dot = stand_in("dot", "7c7c7c7c7c7c7c7c", "Porch", [
        {"id": "job-1", "lane": "install", "kind": "base", "state": "held", "ts": 9, "name": "Astro"}], post_hang=8)
    try:
        ja = task(cas, name="Astro", lane="install", kind="base", console="ps5", state="held", ts=100)
        jb = task(lap, name="Bloom", lane="install", kind="base", console="ps5", state="held", ts=101)
        know(lap, cas, den)
        know(cas, lap)
        look(lap)
        settle(lap)
        look(cas)
        settle(cas)                                  # (Casita holds the laptop's held row too: a press handed round
        lap.start_once = cas.start_once = True       #  would come back - and the second hop is refused)
        held = [r.get("id") for r in look(lap) if r.get("state") == "held" and not r.get("waits")]
        code, ans, _s = ask(lap, "POST", "/api/queue/start")
        ok("Start: one press on the laptop starts its own held row and Casita's - the two Start queue (2) counted",
           code == 200 and ans.get("started") == 2 and sorted(held) == sorted(["peer:%s:%s" % (CAS, ja), jb])
           and lap.queue.tasks[jb]["state"] == "queued" and cas.queue.tasks[ja]["state"] == "queued",
           (code, ans, held, lap.queue.tasks[jb]["state"], cas.queue.tasks[ja]["state"]))
        sent = heard(cas, "POST")
        ok("Start: ...handed to Casita's own route once, as a press of its own rows, marked",
           [(m, p) for m, p, _h in sent] == [("POST", "/api/queue/start?own=1")]
           and sent[0][2].get("x-pms-request") == "1", sent)
        ok("Start: ...and Casita hands it to nobody - nothing comes back to the laptop, although Casita holds its rows",
           [p for m, p, _h in heard(lap, "POST")] == ["/api/queue/start"], heard(lap, "POST"))
        ok("Start: a PC whose rows hold nothing a press starts is not asked (a finished row; one that waits for its "
           "console by itself)", not heard(den, "POST"), heard(den))
        lap.start_once = cas.start_once = False
        know(lap, dot)
        tick(lap, 2.5)
        look(lap)
        settle(lap)
        code, ans, s = ask(lap, "POST", "/api/queue/start")
        ok("Start: a PC that does not answer is named within the short wait, and nothing is said to be started there",
           code == 200 and ans.get("ok") is True and ans.get("started") == 0 and ans.get("missed") == ["Porch"]
           and "Porch did not answer" in str(ans.get("message")) and s < 7.5, (code, ans, round(s, 2)))
    finally:
        done()


# ---- a row that stood for another PC's -------------------------------------------------------------------------------
def t_stood():
    print("Clear on a PC whose row stood for another PC's")
    rig()
    lap, cas = companion("lap", LAP, "ASUS-LAP"), companion("cas", CAS, "Casita")
    P, L = "peer:%s:" % CAS, "peer:%s:" % LAP

    def pair(name, tid, ts):
        """A backup Casita sent to the console for a press on the laptop: its job, and the laptop's row that followed
        it (_run_peer_delegate) - both over."""
        cj = task(cas, name=name, title_id=tid, lane="mount", kind="backup", console="ps5", state="playable", pct=100,
                  ts=ts + 100, msg="Installed from the drive")
        lj = task(lap, name=name, title_id=tid, lane="peer-delegate", kind="backup", console="ps5", state="playable",
                  pct=100, ts=ts, owner_url=cas.url, owner_job=cj, from_pc="Casita",
                  msg="Installed from the drive - sent from Casita")
        return cj, lj

    def again(srv):
        tick(srv, 2.5)
        look(srv)
        settle(srv)
        return ids(look(srv))
    try:
        know(lap, cas)
        know(cas, lap)
        cj, lj = pair("Game", "PPSA01234", 3400)
        before = again(lap)
        ask(lap, "POST", "/api/queue/clear")
        after = again(lap)
        ok("stood: Clear on the laptop takes its row that followed Casita's job - and that job does not come back as a "
           "row of Casita's", lj in before and P + cj not in before and lj not in after and P + cj not in after,
           (before, after))
        with cas.queue.lock:
            cas.queue.tasks[cj]["state"] = "queued"                  # (a Retry on Casita)
        live = again(lap)
        with cas.queue.lock:
            cas.queue.tasks[cj]["state"] = "playable"
        over = again(lap)
        ok("stood: ...it is shown again once it is at work again there - it is new work, and stays shown when over",
           P + cj in live and P + cj in over, (live, over))
        cj2, lj2 = pair("Bloom", "PPSA05678", 3600)
        again(lap)
        ask(lap, "POST", "/api/queue/%s/dismiss" % lj2)
        hidden = again(lap)
        with cas.queue.lock:                                         # (Casita was started again: its job under that
            cas.queue.tasks[cj2].update(name="Nova", title_id="CUSA07777")   # id is another game, over already)
        other = again(lap)
        ok("stood: the X on such a row hides the job with it too - and another job under that id later is shown",
           P + cj2 not in hidden and P + cj2 in other, (hidden, other))
        cj4, lj4 = pair("Fable", "PPSA04444", 3700)
        again(lap)
        ask(lap, "POST", "/api/queue/%s/dismiss" % lj4)
        again(lap)
        with lap.house_q.lock:
            hidden = sorted(k[1] for k in lap.house_q._stood)
        ask(cas, "POST", "/api/queue/%s/dismiss" % cj4)              # (Casita takes it off its own list)
        again(lap)
        with lap.house_q.lock:
            kept = sorted(k[1] for k in lap.house_q._stood)
        ok("stood: ...and once it is off its own PC's list it is not remembered any more", cj4 in hidden
           and cj4 not in kept, (hidden, kept))
        cj3, lj3 = pair("Echo", "PPSA09999", 3800)                    # THE OTHER WAY: on Casita, its own job stood for
        mid = again(cas)                                             # the laptop's row that followed it
        ask(cas, "POST", "/api/queue/clear")
        gone = again(cas)
        ok("stood: Clear on Casita takes its job, and the laptop's row that followed it does not come back on Casita",
           cj3 in mid and L + lj3 not in mid and cj3 not in gone and L + lj3 not in gone, (mid, gone))
        nj = task(cas, name="Nova", title_id="CUSA07777", lane="mount", kind="backup", console="ps5",
                  state="transferring", pct=10, ts=4000)
        task(lap, name="Game", title_id="PPSA01234", lane="peer-delegate", kind="backup", console="ps5",
             state="playable", pct=100, ts=3900, owner_url=cas.url, owner_job=nj, from_pc="Casita")
        seen = again(lap)
        ok("stood: a row that follows a job of another game under that id (its PC was started again) hides nothing - "
           "the new job is shown", P + nj in seen, seen)
    finally:
        done()


# ---- the page --------------------------------------------------------------------------------------------------------
PAGE_BODY = r"""
API=PC; state.onConsole=false; renderQueue=function(){};
function looks(){ return FETCHES.filter(function(f){ return pathOf(f.url)==="/api/queue"; }).length; }
function posts(){ return FETCHES.filter(function(f){ return f.method==="POST"; }).map(function(f){ return pathOf(f.url); }); }
var NOPC={__status:502,ok:false,error:"pc_unreachable",pc:{id:"b2b2b2b2b2b2b2b2",name:"Casita"},
          message:"Casita did not answer, so nothing was changed there."};
/* X on a row of a PC that does not answer: one toast, and no dismiss asked of it */
NET=function(url,o){ var p=pathOf(url); if(/\/(cancel|dismiss)$/.test(p)) return NOPC; return {tasks:[]}; };
TOASTS=[]; FETCHES=[];
cancelTask({id:"peer:b2b2b2b2b2b2b2b2:job-3",state:"transferring",remote:true,pc:{id:"b2b2b2b2b2b2b2b2",name:"Casita"}});
await advance(5000);
OUT.nopc={toasts:TOASTS.slice(), posts:posts()};
/* ...and the X of one item of two rows there (a download and the copy it handed over): one toast, no dismiss */
TOASTS=[]; FETCHES=[];
cancelUnit({members:[{id:"peer:b2b2b2b2b2b2b2b2:job-4",state:"transferring",remote:true,pc:{id:"b2b2b2b2b2b2b2b2",name:"Casita"}},
                     {id:"peer:b2b2b2b2b2b2b2b2:job-5",state:"queued",remote:true,pc:{id:"b2b2b2b2b2b2b2b2",name:"Casita"}}]});
await advance(5000);
OUT.nopcu={toasts:TOASTS.slice(), posts:posts()};
/* ...and an ordinary stale row (no words) is still removed, as it always was */
NET=function(url,o){ var p=pathOf(url); if(/\/cancel$/.test(p)) return {ok:false}; if(/\/dismiss$/.test(p)) return {ok:true}; return {tasks:[]}; };
TOASTS=[]; FETCHES=[];
cancelTask({id:"job-9",state:"transferring"}); await advance(5000);
OUT.stale={toasts:TOASTS.slice(), posts:posts()};
/* the queue's answer says another PC's rows are on their way: one more look 1.2 s on */
var ANS=[], AT=0;
NET=function(url){ if(pathOf(url)==="/api/queue") return ANS[Math.min(AT++,ANS.length-1)]; return {ok:true}; };
ANS=[{tasks:[],house:{asking:1}},{tasks:[{id:"peer:b2b2b2b2b2b2b2b2:job-1",state:"queued"}]}]; AT=0; FETCHES=[];
pollQueue(); await advance(1100); var a1=looks(); await advance(400); var a2=looks(); await advance(10000);
OUT.asking={at1100:a1, at1500:a2, later:looks(), rows:state.serverTasks.length};
ANS=[{tasks:[],house:{asking:1}},{tasks:[],house:{asking:1}},{tasks:[]}]; AT=0; FETCHES=[];
pollQueue(); await advance(300); pollQueue(); await advance(5000);
OUT.asking.twice=looks();
ANS=[{tasks:[]}]; AT=0; FETCHES=[]; pollQueue(); await advance(5000);
OUT.asking.none=looks();
/* health's mark of the other PCs' rows: the queue is asked when it changes */
NET=function(){ return {tasks:[]}; };
var seq=[{ok:true,house_q:""},{ok:true,house_q:"4a6299c65c0d"},{ok:true,house_q:"4a6299c65c0d"},
         {ok:true,house_q:"77aa00bb11cc"},{ok:true,on_console:true},{ok:true,house_q:""}];
OUT.seen=[];
for(var i=0;i<seq.length;i++){ FETCHES=[]; houseQSeen(seq[i]); await advance(50); OUT.seen.push(looks()); }
/* opening the drawer asks the queue - at most once in 1.5 s */
globalThis.document={documentElement:new FakeEl("html","")};
DOM["#dock"]=new FakeEl("div","dock"); DOM["#dockbody"]=new FakeEl("div","dockbody"); DOM["#dockhead"]=new FakeEl("div","");
FETCHES=[]; dockShow(); await advance(50); var d1=looks();
await advance(500); dockShow(); await advance(50); var d2=looks();
await advance(1500); dockShow(); await advance(50);
OUT.dock=[d1,d2,looks()];
/* Start queue: what the PC said about another PC of the house */
DOM["#startQueue"]=new FakeEl("button","");
START_STMT
var START=DOM["#startQueue"].onclick, SQ=[{ok:true,started:2},{ok:true,started:0},
  {ok:true,started:0,missed:["Porch"],message:"Porch did not answer, so what is held there was not started."},
  {ok:true,started:1,missed:["Porch"],message:"Porch did not answer, so what is held there was not started."}];
OUT.start=[];
for(var j=0;j<SQ.length;j++){
  NET=function(url,o){ if(pathOf(url)==="/api/queue/start") return SQ[j]; return {tasks:[]}; };
  TOASTS=[]; START({stopPropagation:function(){}}); await advance(100); OUT.start.push(TOASTS.slice()); }
"""

START_RE = re.compile(r'\$\("#startQueue"\)\.onclick=function\(e\)\{[\s\S]*?\n\};')

# (where, the text, what it becomes) - each must turn at least one of the page's checks red
PAGE_PERTURB = [
    ("cancelTask", '      if(r.error==="pc_unreachable") return;\n', ''),
    ("cancelUnit", '        if(r&&r.error==="pc_unreachable") silent=true;\n', ''),
    ("cancelUnit", 'if(!silent) setTimeout(drop,1400);', 'setTimeout(drop,1400);'),
    ("pollQueue", '    if(r && r.house && r.house.asking && !_qAgainT) _qAgainT=setTimeout(', '    if(false) _qAgainT=setTimeout('),
    ("pollQueue", 'r.house.asking && !_qAgainT) _qAgainT=', 'r.house.asking) _qAgainT='),
    ("houseQSeen", ' || h.house_q===_houseQ) return false;', ') return false;'),
    ("houseQSeen", '  pollQueue();\n', '\n'),
    ("refreshHealth", 'try{ houseQSeen(h); }catch(e){}', ''),
    ("dockShow", 'try{dockAsk();}catch(e){}', ''),
    ("dockAsk", '  if(Date.now()-_dockAskAt<1500) return false;\n', ''),
    ("START", '    if(r.message) toast((r.missed&&r.missed.length)?tsub("q_err_start_missed",{pc:r.missed.join(", ")}):'
              'String(r.message),"err");\n', ''),
    ("START", '    if(r.started||!r.message) toast(', '    toast('),
]


def page_judge(o, page):
    en = page.en()
    said = lambda n: en["tm_started_smallest_first"].replace("{n}", str(n))     # noqa: E731
    nothing = en["tm_there_was_nothing_waiting_to_start"]
    porch = "Porch did not answer, so what is held there was not started."
    nopc = o.get("nopc") or {}
    nopcu = o.get("nopcu") or {}
    stale = o.get("stale") or {}
    a = o.get("asking") or {}
    return [
        (nopc.get("toasts") == [["Casita did not answer, so nothing was changed there.", "err"]]
         and nopc.get("posts") == ["/api/queue/peer:b2b2b2b2b2b2b2b2:job-3/cancel"],
         "the X on a row of a PC that does not answer says so once, and asks it nothing more", nopc),
        (nopcu.get("toasts") == [["Casita did not answer, so nothing was changed there.", "err"]]
         and sorted(nopcu.get("posts") or []) == ["/api/queue/peer:b2b2b2b2b2b2b2b2:job-4/cancel",
                                                  "/api/queue/peer:b2b2b2b2b2b2b2b2:job-5/cancel"],
         "...and the X of an item of several rows there too (cancelUnit): one toast, no dismiss", nopcu),
        (stale.get("toasts") == [] and stale.get("posts") == ["/api/queue/job-9/cancel", "/api/queue/job-9/dismiss"],
         "...while a row that is over already is still taken away, as it always was", stale),
        (a.get("at1100") == 1 and a.get("at1500") == 2 and a.get("later") == 2 and a.get("rows") == 1,
         "an answer that says another PC's rows are on their way is followed by one more look, 1.2 s on", a),
        (a.get("twice") == 3 and a.get("none") == 1,
         "...one, however many answers say so meanwhile - and none after an answer that says nothing of it", a),
        (o.get("seen") == [0, 1, 0, 1, 0, 1],
         "health's mark: the queue is asked when it changes - not while it stays, nor on a console's own health",
         o.get("seen")),
        ("houseQSeen(h)" in page.fn("refreshHealth"), "...and every health answer is read for it (refreshHealth)", ""),
        (o.get("dock") == [1, 1, 2], "opening the drawer asks the queue at once - at most once in 1.5 s", o.get("dock")),
        (o.get("start") == [[[said(2), "ok"]], [[nothing, "ok"]], [[porch, "err"]], [[said(1), "ok"], [porch, "err"]]],
         "Start queue: a PC that did not answer is named - never 'nothing was waiting' beside rows that are",
         o.get("start")),
    ]


def page_case(L, page, start_stmt):
    return L.case(page, PAGE_BODY.replace("START_STMT", start_stmt))


def t_page():
    print("the page: one more look, health's mark, the drawer, the X and Start queue")
    sys.path.insert(0, HERE)
    import test_phb_lanes as L
    for nm in ("pollQueue", "dockShow", "dockAsk", "houseQSeen", "dockVis", "errText"):     # (the page's real errText)
        if nm not in L.EXTRA_FNS:
            L.EXTRA_FNS.append(nm)
    for nm in ("_houseQ", "DOCK_T", "ERR_KEY", "ERR_CODE_KEY"):
        if nm not in L.VARS:
            L.VARS.append(nm)
    html = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    page = L.Page(html)
    m = START_RE.search(page.js)
    if not ok("page: Start queue's handler is where the page sets it", m is not None):
        return
    out = page_case(L, page, m.group(0))
    if not ok("page: the cases run clean", not out.get("__error"), out.get("__error")):
        return
    for good, what, why in page_judge(out, page):
        ok("page: " + what, good, why)
    for where, old, new in PAGE_PERTURB:
        src = m.group(0) if where == "START" else page.fn(where)
        if not ok("page: the perturbation of %s still finds its text" % where, src.count(old) == 1, (old, src.count(old))):
            continue
        if where == "START":
            bad, stmt = page, src.replace(old, new, 1)
        else:
            bad, stmt = L.Page(html.replace(src, src.replace(old, new, 1), 1)), m.group(0)
        o2 = page_case(L, bad, stmt)
        broken = [w for g, w, _y in page_judge(o2, bad) if not g] if not o2.get("__error") else ["it crashes"]
        ok("page: the checks notice %s without %r" % (where, old.strip()[:60]), bool(broken), o2.get("__error") or "")


def run():
    tests = (t_own, t_merge, t_third, t_by_id, t_older, t_rate_and_grace, t_registry_off, t_never_waits, t_verbs,
             t_clear, t_loops, t_lane, t_quiet, t_health, t_start, t_stood, t_page)
    if _one:
        tests = tests[:-1]                           # (a perturbation of server.py changes nothing the page runs)
    for t in tests:
        try:
            t()
        except Exception as e:                       # noqa: BLE001 - a check that raised is a check that failed
            import traceback
            traceback.print_exc()
            ok("%s ran to its end" % t.__name__, False, repr(e))
            done()
    bad = [n for n, good in RESULTS if not good]
    print("\n%d check(s), %d failure(s)" % (len(RESULTS), len(bad)))
    return 1 if bad else 0


def perturb():
    """Each perturbation of server.py must turn at least one check red - else that check cannot fail. Four at a time
    (each run is the companion's own Handler on ports of its own), each run's words in a file of its own - a pipe
    nobody reads until the end fills up and stops the run that writes to it."""
    missed, procs, out = [], [], {}
    todo = list(enumerate(PERTURB))
    width = max(1, int(os.environ.get("PMS_HOUSE_PERTURB_JOBS") or 4))
    logs = tempfile.mkdtemp(prefix="pms-house-perturb-")
    while todo or procs:
        while todo and len(procs) < width:
            i, (lab, _old, _new) = todo.pop(0)
            env = dict(os.environ, PMS_HOUSE_PERTURB=str(i))
            f = open(os.path.join(logs, "%02d.txt" % i), "wb")
            procs.append((i, lab, f, time.time(), subprocess.Popen([sys.executable, os.path.abspath(__file__)], env=env,
                                                                   stdout=f, stderr=subprocess.STDOUT)))
        time.sleep(0.2)
        for item in list(procs):
            i, lab, f, t0, p = item
            late = p.poll() is None and time.time() - t0 >= 300
            if p.poll() is None and not late:
                continue
            if late:
                p.kill()
                p.wait()
            procs.remove(item)
            f.close()
            with open(f.name, "rb") as g:
                text = g.read().decode("utf-8", "replace")
            out[i] = (lab, "late" if late else p.returncode, text)
    for i in sorted(out):
        lab, code, text = out[i]
        if code == "late":
            missed.append("%s (the run never ended)" % lab)
            print("  [LATE] %s - the run never ended, so nothing was seen to fail" % lab)
        elif "PERTURB-MISS" in text:
            missed.append("%s (the text is not in server.py once)" % lab)
            print("  [MISS] %s" % lab)
        elif code == 0:
            missed.append(lab)
            print("  [GREEN] %s - nothing noticed" % lab)
        else:
            reds = [ln.strip() for ln in text.splitlines() if ln.strip().startswith("[FAIL]")]
            print("  [red] %s -> %s" % (lab, reds[0][:150] if reds else text.strip().splitlines()[-1:]))
    print("\n%d perturbation(s), %d unnoticed" % (len(PERTURB), len(missed)))
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(perturb() if "--perturb" in sys.argv else run())
