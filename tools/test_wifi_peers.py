# -*- coding: utf-8 -*-
"""Other PCs on Wi-Fi (4.0.4): a row for another PC's file follows that PC when it moves, one missed answer is not
"offline", a PC that is slow to answer or on another of this PC's networks is still found, and a lost answer never
has two PCs send one backup.

THE DEFECTS THIS EXISTS FOR: a laptop moved from its cable to Wi-Fi (a new address) while the app ran. A row queued on
the other PC for one of the laptop's games kept the address the laptop had when the row was added, and the console was
sent there at the row's turn and on every Retry - though the other PC's registry knew within seconds where the laptop
was. A console that then could not fetch the file was written down against the PC that ran the row ("allow it through
the firewall"), although the URL named the laptop. One missed federation answer took a peer offline at once, and its
games out of every library for a beat. The peer sweep looked through the default route's network alone, at 0.35 s a
connect, and the consoles' lists of PCs were read only for a peer that was lost - so a PC never met stayed unseen.
And a request to the PC that holds a backup whose answer was lost in a Wi-Fi drop was taken for a refusal: this PC
copied the whole image as well, and the console refused the second download after tens of GB.

  follow    A row for a file another PC holds carries that PC's device id (from_id): the backup the console pulls,
            the install, the copy to this PC, and a held row kept for the next start of the app. At its turn,
            scheme://host:port of its url, owner_url and progress_url is rewritten to where the registry has that PC
            now - the key after it byte for byte. By the id alone, never a name; never a row without one; never a PC
            that still has the row's address (the one it gives itself counts); a rewritten row takes the address on
            its console's network - the one that PC gives itself first (its cable, when it is on its cable and Wi-Fi
            there). A PC the registry has lost is looked for in the consoles' lists first, once for all the rows that
            run within 20 s. Every lane rebases before it uses the address: the console's pull and its first-bytes
            look, the copy through this PC, the delegate's request and its status polls (whether the old address
            answers nothing or answers without the job), the PC-to-PC copy, the install hand-off (url and
            progress_url) - and the console's new pull and the copy's new try after a dropped link.
  blame     A console that could not fetch a file is held against this PC's firewall only when the URL named this PC.
  miss      One missed federation answer leaves a peer online and has the consoles' lists read on that beat; two in a
            row, or one after a minute of silence, make it offline; an answer resets the count; a miss never lands on
            an entry merged meanwhile at another address.
  find      The peer sweep looks through the default route's network (as before) and the network of every console this
            PC has saved - private ranges only, at most three - not through every network this PC is on (a virtual
            adapter, a VPN), with the console look's connect time, never dials this PC's own addresses, and its
            deadline covers every network. The consoles' lists are read every five minutes when no peer is lost.
  lost      A request to the PC that holds a backup, sent and its answer lost: that PC's queue is looked at - where that
            PC is now, found in the consoles' lists when it moved before it answered - and its job for this file and
            this console is followed; nothing is copied here. Only two answers of that PC without such a job copy here;
            no answer for a minute ends the row (nothing copied), and its Retry looks before it asks again. X pressed
            meanwhile still has that PC's job stopped. A request that never got there, or a refusal, copies here at
            once, as before; a job for another console, another file, another title, one that has ended, or the
            console's own download listed beside it is not taken for this one.

No console and no network: stand-ins only, every address made up (10.250.x.x), and a request nobody expected fails the
check. A loop is run on a clock of its own (sleep moves time and monotonic alike) and its stand-ins count their asks,
so one that does not end fails at once instead of spinning for minutes. The server is the real companion/server.py,
executed from its text (an in-memory copy for --perturb).

    python tools/test_wifi_peers.py
    python tools/test_wifi_peers.py --perturb     each perturbation below must turn a check red
"""
import http.client
import io
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import types
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
_CFG_DIR = tempfile.mkdtemp(prefix="pms-wifi-peers-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
os.environ["PMS_TEST_MODE"] = "1"
sys.path.insert(0, COMPANION)
for _st in (sys.stdout, sys.stderr):
    try:
        _st.reconfigure(errors="backslashreplace")
    except Exception:                                 # noqa: BLE001
        pass

# (perturbation, the text in companion/server.py, what it becomes) - each must turn at least one check red
PERTURB = [
    ("the lost-answer look reads that PC's whole house queue",
     'doc = http_get_json(owner + "/api/queue?own=1", timeout=8) if owner else None',
     'doc = http_get_json(owner + "/api/queue", timeout=8) if owner else None'),
    ("a row relayed from elsewhere in the house is taken for that PC's job",
     'and not x.get("remote") and not str(x.get("id") or "").startswith("peer:")', 'and True'),
    ("a held job there is released with the house's Start",
     'urllib.request.urlopen(owner + "/api/queue/start?own=1", data=b"{}", timeout=8).read()',
     'urllib.request.urlopen(owner + "/api/queue/start", data=b"{}", timeout=8).read()'),
    ("a peer's file carries no device id",
     "                   \"peer_id\": str(info.get(\"id\") or \"\")}", "                   \"peer_id\": \"\"}"),
    ("the backup the console pulls keeps no device id",
     "\"from_pc\": g.get(\"source_pc\"), \"from_id\": from_id,\n                    \"owner_url\"",
     "\"from_pc\": g.get(\"source_pc\"),\n                    \"owner_url\""),
    ("the install of another PC's file keeps no device id",
     "                               **({\"from_id\": from_id} if from_id else {})}) for cid in targets]",
     "                               }) for cid in targets]"),
    ("the copy to this PC keeps no device id",
     "                                 \"from_id\": str(item.get(\"peer_id\") or \"\"),      # (4.0.4, Queue._rebase_peer)\n",
     ""),
    ("a held row forgets whose file it is",
     "\"_over\", \"_had\", \"fail_reason\", \"_by_itself\", \"_no\",\n                 \"from_id\")",
     "\"_over\", \"_had\", \"fail_reason\", \"_by_itself\", \"_no\")"),
    ("a row is never rewritten",
     "                t[k] = root + v[len(was[3]):]\n", "                pass\n"),
    ("a row is rewritten although its PC still has that address",
     "        hosts = [h for h in (host_now, str(info.get(\"lan_ip\") or \"\")) if h]\n",
     "        hosts = [host_now]\n"),
    ("a rewritten row does not take the address on its console's network",
     "        best = next((h for h in (str(info.get(\"lan_ip\") or \"\"), host_now)\n"
     "                     if h and cip and h.rsplit(\".\", 1)[0] == cip.rsplit(\".\", 1)[0]), host_now)\n",
     "        best = host_now\n"),
    ("a rewritten row takes the address the sweep dialled before the one that PC gives itself",
     "        best = next((h for h in (str(info.get(\"lan_ip\") or \"\"), host_now)\n",
     "        best = next((h for h in (host_now, str(info.get(\"lan_ip\") or \"\"))\n"),
    ("a lost PC is not looked for before its row runs",
     "        if look and (lost or not info or not info.get(\"online\") or int(info.get(\"misses\") or 0) > 0):\n",
     "        if False:\n"),
    ("the port of that PC's address is not compared",
     "                if was is None or (was[1] in hosts and was[2] == port_now):\n",
     "                if was is None or (was[1] in hosts):\n"),
    ("every row asks the consoles again",
     "            if fresh_ms and now_ms() - int(self.adopted_at or 0) < fresh_ms:\n", "            if False:\n"),
    ("the console's pull is not rebased",
     "        self._rebase_peer(t)                       # (4.0.4) another PC's file: that PC's address as it is now\n",
     ""),
    ("the copy through this PC is not rebased",
     "        self._rebase_peer(t)                       # (4.0.4) that PC's address as it is now, not as it was queued\n"
     "        if self._peer_look(t, t.get(\"file\"), looked):",
     "        if self._peer_look(t, t.get(\"file\"), looked):"),
    ("the delegate's request is not rebased",
     "        self._rebase_peer(t)                       # (4.0.4) that PC's address as it is now, not as it was queued\n"
     "        owner = t.get(\"owner_url\")",
     "        owner = t.get(\"owner_url\")"),
    ("the delegate's status polls do not follow a PC whose old address answers without the job",
     "                if self._rebase_peer(t, look=False):     # (4.0.4) it moved: asked where it is now\n"
     "                    owner = t.get(\"owner_url\")\n", ""),
    ("the delegate's status polls do not follow a PC that moved and is silent where it was",
     "                if self._rebase_peer(t, look=False):     # (4.0.4) no answer where it was: followed where it is now\n"
     "                    owner = t.get(\"owner_url\")\n", ""),
    ("the install hand-off is not rebased",
     "            # ...AND ANOTHER PC'S, by that PC's device id (4.0.4): url and progress_url follow it if it moved.\n"
     "            self._rebase_peer(t)\n", ""),
    ("the PC-to-PC copy is not rebased",
     "        self._rebase_peer(t)                       # (4.0.4) the PC that has it, at its address as it is now\n", ""),
    ("the console's new pull after a dropped link keeps the address that PC had",
     "            self._rebase_peer(t, lost=True)            # (4.0.4) another PC's file: where that PC is now\n", ""),
    ("the copy's new try after a dropped link keeps the address that PC had",
     "                if not t[\"cancel\"] and self._rebase_peer(t, lost=True):\n                    url = t.get(\"url\")\n", ""),
    ("a fetch that failed from another PC is held against this PC",
     "    if host not in mine or float(_SEEN_FROM.get(cip) or 0) >= since:\n",
     "    if float(_SEEN_FROM.get(cip) or 0) >= since:\n"),
    ("one missed answer is offline", "    OFFLINE_AFTER_MISSES = 2\n", "    OFFLINE_AFTER_MISSES = 1\n"),
    ("a minute of silence is not offline",
     "                or now_ms() - int(cur.get(\"last_seen\") or 0) > self.OFFLINE_AFTER_MS):\n",
     "                or False):\n"),
    ("a stale miss lands on an entry merged meanwhile",
     "        if cur is None or cur.get(\"url\") != url:\n", "        if cur is None:\n"),
    ("a first miss does not have the consoles' lists read",
     "                   or (p.get(\"online\") and int(p.get(\"misses\") or 0) > 0)\n", ""),
    ("the consoles' lists are read only for a lost peer",
     "    ADOPT_EVERY_MS = 5 * 60 * 1000\n", "    ADOPT_EVERY_MS = 10 ** 15\n"),
    ("the sweep looks at the default route's network alone",
     "    bases = _peer_sweep_bases(cfg)\n", "    bases = [lan_ip().rsplit(\".\", 1)[0]]\n"),
    ("the sweep looks through every private network this PC is on, consoles there or not",
     "    bases = _peer_sweep_bases(cfg)\n", "    bases = sweep_bases()\n"),
    ("a default route outside the private ranges is not swept any more",
     "    if \".\" in first and not first.startswith(\"127.\"):\n        bases.append(first.rsplit(\".\", 1)[0])\n",
     "    if \".\" in first and _is_private_v4(first):\n        bases.append(first.rsplit(\".\", 1)[0])\n"),
    ("a console's network outside the private ranges is swept",
     " and _is_private_v4(ip) and ip.rsplit(\".\", 1)[0] not in bases:\n",
     " and ip.rsplit(\".\", 1)[0] not in bases:\n"),
    ("more than three networks are swept", "    return bases[:3]\n", "    return bases\n"),
    ("the sweep connects for 0.35 s again",
     "    timeout = _discovery_timeout(cfg) if timeout is None else timeout\n",
     "    timeout = 0.35 if timeout is None else timeout\n"),
    ("the sweep dials this PC's own addresses",
     " for b in bases for i in range(1, 255)) if h not in mine]", " for b in bases for i in range(1, 255))]"),
    ("the sweep keeps its flat 12 s",
     "    deadline = time.time() + len(bases) * -(-254 // 32) * timeout + 9.0\n",
     "    deadline = time.time() + 12.0\n"),
    ("every lost answer copies here",
     "                ans = self._owner_took_it(t, e)\n",
     "                ans = {\"ok\": False, \"error\": str(e)}\n"),
    ("a request that never got there looks at that PC's queue too",
     "            except urllib.error.URLError as e:           # nothing reached it, or it said no (an HTTPError is one)\n"
     "                ans = {\"ok\": False, \"error\": str(e)}\n", ""),
    ("a job for another console is followed",
     "                and str(x.get(\"console\") or \"\") == con and x.get(\"state\") not in self.TERMINAL\n",
     "                and x.get(\"state\") not in self.TERMINAL\n"),
    ("a job that has ended is followed",
     "                and str(x.get(\"console\") or \"\") == con and x.get(\"state\") not in self.TERMINAL\n",
     "                and str(x.get(\"console\") or \"\") == con\n"),
    ("the lost-answer look does not go by the key",
     "                if isinstance(x, dict) and key and str(x.get(\"key\") or \"\") == key\n",
     "                if isinstance(x, dict) and key\n"),
    ("the lost-answer look does not go by the title",
     "                and (not tid or not x.get(\"title_id\") or str(x.get(\"title_id\")).upper() == tid)]\n",
     "                ]\n"),
    ("the lost-answer look keeps the address the request went to",
     "            self._rebase_peer(t, lost=not reached)\n", ""),
    ("a look that reached nothing does not have the consoles' lists read",
     "        if look and (lost or not info", "        if look and (not info"),
    ("an answer lost for good copies here all the same",
     "        if empty:\n            return {\"ok\": False, \"error\"", "        if True:\n            return {\"ok\": False, \"error\""),
    ("the lost-answer look gives up after one look",
     "        for n in range(self.OWNER_LOOKS):\n", "        for n in range(1):\n"),
    ("the lost-answer look goes on past its minute",
     "        deadline = time.time() + self.OWNER_LOOK_S\n", "        deadline = time.time() + 10 ** 9\n"),
    ("a Retry after a lost answer asks that PC again without looking",
     "        if not oid and asked_before:\n", "        if False:\n"),
    ("X pressed while the answer was awaited is not seen by the look",
     "            if stop or empty >= 2 or time.time() >= deadline:\n",
     "            if empty >= 2 or time.time() >= deadline:\n"),
    ("X pressed while the answer was awaited copies here all the same",
     "        if t.get(\"cancel\"):\n            self._set(t, state=\"canceled\", pct=0,\n"
     "                      msg=\"Canceled before it started\" if reached\n",
     "        if False:\n            self._set(t, state=\"canceled\", pct=0,\n"
     "                      msg=\"Canceled before it started\" if reached\n"),
    ("X pressed while the answer was awaited skips the look, and that PC's job runs on",
     "            stop = bool(t.get(\"cancel\"))\n            self._rebase_peer(t, lost=not reached)\n",
     "            stop = bool(t.get(\"cancel\"))\n            if stop:\n                break\n"
     "            self._rebase_peer(t, lost=not reached)\n"),
]

_SRC = os.path.join(COMPANION, "server.py")
_TEXT = io.open(_SRC, encoding="utf-8", errors="replace").read()
_one = os.environ.get("PMS_WIFI_PEERS_PERTURB", "")
if _one and "--perturb" not in sys.argv:
    _lab, _old, _new = PERTURB[int(_one)]
    if _TEXT.count(_old) != 1:
        raise SystemExit("PERTURB-MISS: the text occurs %d times in server.py, not once" % _TEXT.count(_old))
    _TEXT = _TEXT.replace(_old, _new)
if "--perturb" not in sys.argv:
    with io.open(os.environ["PMS_CONFIG"], "w", encoding="utf-8") as _f:
        json.dump({"device": {"id": "me00000000000000", "name": "THIS-PC"}}, _f)
    S = types.ModuleType("server")
    S.__file__ = _SRC
    sys.modules["server"] = S
    exec(compile(_TEXT, S.__file__, "exec"), S.__dict__)

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    # (a failure's detail is cut: a loop that does not end can leave a list of millions behind it)
    said = "" if cond or detail == "" else "  - %s" % (repr(detail)[:900],)
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name, said))
    return bool(cond)


class Env(object):
    """Attributes set for the length of a with-block, and put back after it."""

    def __init__(self):
        self.saved = []

    def attr(self, obj, name, value):
        self.saved.append((obj, name, getattr(obj, name)))
        setattr(obj, name, value)
        return self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        for obj, name, value in reversed(self.saved):
            setattr(obj, name, value)


def clock_time():
    """The time module on a clock of its own that only sleep moves: a look every few seconds for a minute takes no
    time, and the minute still ends."""
    m = types.ModuleType("time")
    m.__dict__.update(time.__dict__)
    now = [time.time()]
    m.time = lambda: now[0]

    def sleep(s):
        now[0] += s
    m.sleep = sleep
    return m


def both_clock():
    """clock_time() with time.monotonic on that same clock: a loop timed on monotonic (a silence of five minutes)
    ends on it too, at once - with a sleep that does nothing and the real monotonic, such a loop spun for the whole
    five minutes, and a check that wrote down every look filled the memory and the log."""
    m = clock_time()
    m.monotonic = m.time
    return m


class Runaway(Exception):
    """A stand-in asked more often than any run of the code under test asks it: a loop that does not end."""


# ---- stand-ins ---------------------------------------------------------------------------------------------------------
LAP = "a1b2c3d4e5f60718"             # the laptop's device id
OLD, NEW = "10.250.0.89", "10.250.0.87"
CON_IP = "10.250.1.10"
KEY = "Some%20Game%20%5Bv1%5D-PPSA01234.ffpfsc"   # a key with an alias's own characters, kept byte for byte


def cfg_():
    return {"companion": {"port": 8710}, "console": {"shop_port": 8710},
            "device": {"id": "me00000000000000", "name": "THIS-PC"}}


def registry(peers):
    reg = S.PeerRegistry(cfg_())
    for p in peers:
        reg.peers[p["id"]] = dict(p)
    return reg


def peer(ip, pid=LAP, online=True, name="LAPTOP", lan_ip=None, port=8710, **kw):
    d = {"id": pid, "name": name, "url": "http://%s:%d" % (ip, port), "lan_ip": lan_ip or ip, "online": online,
         "last_seen": S.now_ms()}
    d.update(kw)
    return d


class Console(object):
    """A console as a queue lane sees it; every answer named, nothing else."""

    def __init__(self, ip=CON_IP, **answers):
        self.ip, self.name, self.answers = ip, "PS5", answers

    def up(self):
        return True

    def __getattr__(self, attr):
        if attr.startswith("__") or attr not in self.__dict__.get("answers", {}):
            raise AttributeError(attr)
        v = self.answers[attr]
        return v if callable(v) else (lambda *a, **k: v)


class Fleet(object):
    def __init__(self, consoles=(), bridge=None):
        self.consoles = list(consoles)
        self._b = bridge or Console()

    def bridge(self, cid):
        return self._b

    def console_id_of(self, cid):
        return "durable-%s" % cid


def queue(reg, fleet=None):
    q = S.Queue.__new__(S.Queue)
    q.lock = threading.Lock()
    q.cfg = S.load_config()
    q.fleet = fleet or Fleet()
    q.server = types.SimpleNamespace(peers=reg)
    q.library = None
    return q


def task(**kw):
    t = {"id": "job-1", "console": "ps5-0", "title_id": "PPSA01234", "name": "Some Game", "cancel": False,
         "state": "queued", "lane": "mount", "from_pc": "LAPTOP", "from_id": LAP,
         "url": "http://%s:8710/library/%s" % (OLD, KEY), "owner_url": "http://%s:8710" % OLD, "owner_key": KEY,
         "progress_url": "http://%s:8710/api/served/%s" % (OLD, KEY)}
    t.update(kw)
    return t


def urls(t):
    return t.get("url"), t.get("owner_url"), t.get("progress_url")


def at(ip, t0=None):
    t0 = t0 or task()
    return tuple(None if v is None else v.replace("//%s:" % OLD, "//%s:" % ip) for v in urls(t0))


def stand_in(docs, asked):
    def get(url, timeout=None):
        asked.append(url)
        if url not in docs:
            raise AssertionError("a request nobody expected: %s" % url)
        return docs[url]
    return get


def recorded_looks(reg):
    looks = []
    real = reg.adopt_from_consoles

    def rec(fleet, get=None, fresh_ms=0):
        looks.append(fresh_ms)
        return real(fleet, get, fresh_ms)
    reg.adopt_from_consoles = rec
    return looks


# ---- follow: the device id on every row, and the rewrite ---------------------------------------------------------------
def t_follow_merge():
    games, by = [], {}
    pg = {"title_id": "PPSA01234", "name": "Some Game", "platform": "PS5", "format": "ffpfsc",
          "items": [{"install_key": KEY, "kind": "base", "file": "Some Game [v1]-PPSA01234.ffpfsc", "size": 1 << 30,
                     "format": "ffpfsc"}]}
    local = {"title_id": "CUSA05555", "name": "Other Game", "platform": "PS4", "source_id": "me00000000000000",
             "base": [{"install_key": "Other-Game-CUSA05555.pkg", "kind": "base", "size": 4096}], "updates": [],
             "dlc": [], "hosts": [{"pc": "THIS-PC", "id": "me00000000000000", "local": True, "url": None}]}
    games.append(local)
    by["CUSA05555"] = local
    upd = {"title_id": "CUSA05555", "name": "Other Game", "platform": "PS4",
           "items": [{"install_key": "Other-Game-Patch-CUSA05555.pkg", "kind": "update", "file": "Patch.pkg",
                      "size": 2048, "wrapper": "cnt", "platform": "PS4"}]}
    S._merge_peer_games({"id": LAP, "name": "LAPTOP", "games": [pg, upd]}, "http://%s:8710/library/" % OLD, games, by)
    card = by.get("PPSA01234") or {}
    it = (card.get("base") or [{}])[0]
    ok("follow: a file merged from another PC names that PC's device id beside its address",
       it.get("peer_id") == LAP and it.get("peer_url") == "http://%s:8710/library/%s" % (OLD, KEY), it)
    patch = (local.get("updates") or [{}])[0]
    ok("follow: ...also one folded into this PC's own card - the file's PC, not the card's",
       patch.get("peer_id") == LAP and local.get("source_id") == "me00000000000000", patch)


class Post(object):
    """One POST through the real route code, without a socket (the server's own _DetachedHandler)."""

    def __init__(self, srv, path, body):
        raw = json.dumps(body).encode("utf-8")
        h = S._DetachedHandler(srv)
        h.path, h.rfile, h.headers = path, io.BytesIO(raw), {"Content-Length": str(len(raw))}
        h._origin_ok = lambda: True
        self.res = h._do_POST()


def t_follow_jobs():
    added = []
    con = types.SimpleNamespace(is_ps4=lambda: False, name="PS5", ip=CON_IP, already_installed=lambda *a, **k: None,
                                installed_titles=lambda *a, **k: ["PPSA01234"], console_apps=lambda *a, **k: [])
    srv = types.SimpleNamespace(
        cfg=S.load_config(), transfers={},
        library=types.SimpleNamespace(file_registry={}, file_sizes={}, games=[]),
        fleet=types.SimpleNamespace(ids=lambda: ["ps5-0"], bridge=lambda cid: con,
                                    consoles=[{"id": "ps5-0", "ip": CON_IP, "platform": "ps5"}]),
        queue=types.SimpleNamespace(add=lambda job: (added.append(job), "job-%d" % len(added))[1], allow_ppc=False),
        peers=types.SimpleNamespace(known=lambda: [], scan_async=lambda: None, scanning=False),
        engine=types.SimpleNamespace(sources=[], resolve=lambda fn: (None, None, None)))
    pkg = "Other-Game-CUSA05555.pkg"

    def fed(_srv):
        games, by = [], {}
        S._merge_peer_games({"id": LAP, "name": "LAPTOP", "games": [
            {"title_id": "PPSA01234", "name": "Some Game", "platform": "PS5", "format": "ffpfsc",
             "items": [{"install_key": KEY, "kind": "base", "file": "Some Game [v1]-PPSA01234.ffpfsc",
                        "size": 1 << 30, "format": "ffpfsc"}]},
            {"title_id": "CUSA05555", "name": "Other Game", "platform": "PS4",
             "items": [{"install_key": pkg, "kind": "base", "file": pkg, "size": 4096, "wrapper": "cnt",
                        "platform": "PS4", "content_id": "UP0001-CUSA05555_00-OTHERGAMEOTHERGA"}]}]},
            "http://%s:8710/library/" % OLD, games, by)
        return {"games": games}
    with Env().attr(S, "build_federated_library", fed):
        r1 = Post(srv, "/api/install", {"install_key": KEY, "console": "ps5-0", "title_id": "PPSA01234",
                                        "name": "Some Game", "kind": "base"}).res
        j1 = added[-1] if added else {}
        r2 = Post(srv, "/api/install", {"install_key": pkg, "console": "ps5-0", "title_id": "CUSA05555",
                                        "name": "Other Game", "kind": "base"}).res
        j2 = added[-1] if len(added) > 1 else {}
        r3 = Post(srv, "/api/transfer", {"install_key": pkg}).res
        j3 = added[-1] if len(added) > 2 else {}
    ok("follow: the backup another PC holds is queued for the console to pull with that PC's device id",
       j1.get("lane") == "mount" and j1.get("from_id") == LAP and j1.get("owner_url") == "http://%s:8710" % OLD,
       (r1, j1))
    ok("follow: ...an install of another PC's package too, its progress address with it",
       j2.get("lane") == "install" and j2.get("from_id") == LAP
       and j2.get("progress_url") == "http://%s:8710/api/served/%s" % (OLD, pkg), (r2, j2))
    ok("follow: ...and a copy from that PC to this one", j3.get("lane") == "pc-copy" and j3.get("from_id") == LAP,
       (r3, j3))
    t = task(id="job-3", lane="install", state="held", fail_reason="console_offline", console="ps5-0")
    q = types.SimpleNamespace(tasks={"job-3": t}, lock=threading.Lock(), _offline_rows=lambda: [t],
                              _asks=lambda tt, kids=None: False)
    rows = S.pl_held_rows(types.SimpleNamespace(queue=q))
    ok("follow: a held row kept for the next start of the app still names whose file it is",
       len(rows) == 1 and rows[0]["task"].get("from_id") == LAP and rows[0]["task"].get("url") == t["url"], rows)


def t_rebase():
    # 1. it moved, the registry knows
    reg = registry([peer(NEW)])
    looks = recorded_looks(reg)
    t = task()
    moved = queue(reg)._rebase_peer(t)
    ok("follow: a row for a PC that moved takes its new address - url, owner_url and progress_url, the key kept",
       moved is True and urls(t) == at(NEW), urls(t))
    ok("follow: ...and a PC the registry has online is not looked for in the consoles' lists", looks == [], looks)
    # 2. no id: this PC's own file, a mirror
    t = task(from_id=None)
    ok("follow: a row without the device id is never touched",
       queue(reg)._rebase_peer(t) is False and urls(t) == at(OLD), urls(t))
    # 3. still there
    reg = registry([peer(OLD)])
    looks = recorded_looks(reg)
    t = task()
    ok("follow: a row on the address its PC still has is left alone, and nothing is asked",
       queue(reg)._rebase_peer(t) is False and urls(t) == at(OLD) and looks == [], (urls(t), looks))
    # 4. two addresses: the one this PC reached it at, and the one it gives itself
    reg = registry([peer(NEW, lan_ip=OLD)])
    t = task()
    ok("follow: a row on the address that PC gives itself is left alone (Ethernet and Wi-Fi on one network)",
       queue(reg)._rebase_peer(t) is False and urls(t) == at(OLD), urls(t))
    # 5. by the id alone
    reg = registry([peer(NEW, pid="other00000000009", name="LAPTOP")])
    t = task()
    ok("follow: another PC of the same name somewhere else is not this row's PC",
       queue(reg)._rebase_peer(t) is False and urls(t) == at(OLD), urls(t))
    # 6. the registry's address on the console's network wins over the one this PC reached it at
    reg = registry([peer("10.250.5.87", lan_ip="10.250.1.87")])
    t = task()
    queue(reg)._rebase_peer(t)
    t2 = task(console="", lane="pc-copy")
    queue(reg)._rebase_peer(t2)
    ok("follow: a rewritten row takes that PC's address on its console's network; a copy to this PC, the one this "
       "PC reached it at", urls(t) == at("10.250.1.87") and t2.get("url") == at("10.250.5.87")[0], (urls(t), urls(t2)))
    # 7. the same address, another port: the PC answers somewhere else all the same
    reg = registry([peer(OLD, port=8711)])
    t = task()
    moved = queue(reg)._rebase_peer(t)
    ok("follow: a PC still at its address but on another port is followed to that port",
       moved is True and urls(t) == tuple(v.replace("%s:8710" % OLD, "%s:8711" % OLD) for v in at(OLD)), urls(t))
    # 8. a PC on its cable AND Wi-Fi in the console's network: the sweep reached it at the Wi-Fi address, its own answer
    #    names its cable (its best road there) - a row on neither (an older lease) takes the cable
    reg = registry([peer("10.250.1.87", lan_ip="10.250.1.89")])
    t = task(url="http://10.250.1.50:8710/library/%s" % KEY, owner_url="http://10.250.1.50:8710",
             progress_url="http://10.250.1.50:8710/api/served/%s" % KEY)
    moved = queue(reg)._rebase_peer(t)
    ok("follow: a PC on its cable and Wi-Fi in the console's network: a rewritten row takes the address that PC gives "
       "itself (its cable), not the Wi-Fi address the sweep happened to reach",
       moved is True and urls(t) == ("http://10.250.1.89:8710/library/%s" % KEY, "http://10.250.1.89:8710",
                                     "http://10.250.1.89:8710/api/served/%s" % KEY), urls(t))


def t_rebase_look():
    docs = {"http://%s:8710/api/pcs" % CON_IP: {"pcs": [{"ip": NEW, "port": 8710, "name": "", "version": "4.0.4"}]},
            "http://%s:8710/api/federation" % NEW: {"id": LAP, "name": "LAPTOP", "lan_ip": NEW}}
    fleet = Fleet([{"id": "ps5-0", "ip": CON_IP, "platform": "ps5"}])
    res = []
    for state in ({"online": False}, {"misses": 1}):
        reg = registry([peer(OLD, **state)])
        asked = []
        t, t2 = task(), task(id="job-2")
        with Env().attr(S, "PMS_TEST_MODE", False).attr(S, "http_get_json", stand_in(docs, asked)):
            q = queue(reg, fleet)
            q._rebase_peer(t)
            q._rebase_peer(t2)
        res.append((urls(t), urls(t2), list(asked)))
    (u1, v1, a1), (u2, v2, a2) = res
    ok("follow: a PC the registry has lost is looked for in the consoles' lists at its row's turn, and the row "
       "follows it", u1 == at(NEW) and v1 == at(NEW) and a1 == ["http://%s:8710/api/pcs" % CON_IP,
                                                                "http://%s:8710/api/federation" % NEW], (u1, a1))
    ok("follow: ...also one that has just missed an answer and still reads online", u2 == at(NEW), (u2, a2))
    # A PC THAT IS SWITCHED OFF: no console lists it, and every row of it would look again
    reg = registry([peer(OLD, online=False)])
    asked = []
    rows = [task(id="job-%d" % i) for i in range(3)]
    with Env().attr(S, "PMS_TEST_MODE", False).attr(S, "http_get_json",
                                                    stand_in({"http://%s:8710/api/pcs" % CON_IP: {"pcs": []}}, asked)):
        q = queue(reg, fleet)
        for t in rows:
            q._rebase_peer(t)
    ok("follow: three rows of a PC that is switched off ask the consoles once, not three times, and keep their address",
       asked == ["http://%s:8710/api/pcs" % CON_IP] and all(urls(t) == at(OLD) for t in rows), asked)


class _Handed(Exception):
    pass


def t_lanes():
    seen = []

    def look(t, nm, looked=False):
        seen.append(t.get("url"))
        return True
    # the console's pull: its first-bytes look already uses the new address
    reg = registry([peer(NEW)])
    q = queue(reg)
    q._peer_look = look
    t = task(lane="mount")
    q._run_mount(t)
    ok("follow: the console's pull of another PC's backup uses where that PC is now", seen == [at(NEW)[0]], seen)
    # the copy through this PC (peer-mount)
    del seen[:]
    q = queue(registry([peer(NEW)]))
    q._peer_look = look
    q._run_peer_mount(task(lane="peer-mount", file="Some Game.ffpfsc", dest=_CFG_DIR))
    ok("follow: ...so does the copy through this PC", seen == [at(NEW)[0]], seen)
    # the delegate's request, and the copy it falls back to
    posted, copied = [], []

    def refuse(rq, timeout=None, **k):
        posted.append(getattr(rq, "full_url", rq))
        raise urllib.error.URLError(ConnectionRefusedError("refused"))
    q = queue(registry([peer(NEW)]))
    q._run_peer_mount = lambda t, looked=False: copied.append(t.get("url"))
    with Env().attr(urllib.request, "urlopen", refuse):
        q._run_peer_delegate(task(lane="peer-delegate"))
    ok("follow: the PC that holds a backup is asked to send it at its address now, and the copy it falls back to "
       "is made from there", posted == ["http://%s:8710/api/install" % NEW]
       and copied == ["http://%s:8710/library/%s" % (NEW, KEY)], (posted, copied))
    # the PC-to-PC copy
    opened = []

    def opener(req, timeout=None, **k):
        opened.append(getattr(req, "full_url", req))
        raise urllib.error.URLError(ConnectionRefusedError("refused"))
    q = queue(registry([peer(NEW)]))
    dest = os.path.join(_CFG_DIR, "copies")
    t = task(lane="pc-copy", console="", dest=dest, file="Some Game.ffpfsc")
    with Env().attr(urllib.request, "urlopen", opener).attr(S.pcfolders, "guard_write", lambda *a, **k: None):
        q._run_pc_copy(t)
    ok("follow: a copy from another PC to this one is made from where that PC is now", opened == [at(NEW)[0]],
       (opened, t.get("msg")))
    # the install hand-off: url and progress_url
    handed = []

    def hands_over(t, bridge):
        handed.append((t.get("url"), t.get("progress_url")))
        raise _Handed()
    b = Console(ip=CON_IP, engine_available=True, is_ps4=True, installed_titles=[], install_job_row=None)
    q = queue(registry([peer(NEW)]), Fleet(bridge=b))
    q._hands_over = hands_over
    pkg = "Other-Game-CUSA05555.pkg"
    t = task(lane="install", title_id="CUSA05555", url="http://%s:8710/library/%s" % (OLD, pkg),
             progress_url="http://%s:8710/api/served/%s" % (OLD, pkg), owner_url=None, owner_key=None)
    try:
        q._run(t)
    except _Handed:
        pass
    ok("follow: an install of another PC's package is handed over with that PC's address now, and its progress "
       "read there", handed == [("http://%s:8710/library/%s" % (NEW, pkg), "http://%s:8710/api/served/%s" % (NEW, pkg))],
       (handed, t.get("msg")))
    # the delegate's status polls: the PC moves while it sends - its old address answers nothing at all (its cable is
    # out), or something else answers there without the job; either way the registry knows where it is now
    for old_says, what in ((None, "nothing answers at its old address any more"),
                           ({"tasks": []}, "its old address answers without the job")):
        polled, t, err = delegate_moved(old_says)
        ok("follow: the job the other PC runs is still followed when that PC moves while it sends - %s" % what,
           not err and polled == ["http://%s:8710/api/queue?own=1" % OLD, "http://%s:8710/api/queue?own=1" % NEW]
           and t.get("state") == "playable" and t.get("owner_url") == "http://%s:8710" % NEW,
           (err, polled[:6], len(polled), t.get("state"), t.get("msg")))
    # A DROPPED LINK THAT IS THAT PC MOVING: the automatic new try asks for the file where that PC is now
    asked, t, err = pull_moved()
    ok("follow: the console's new pull after a dropped link goes to where that PC is now - and the backup arrives",
       not err and asked == ["http://%s:8710" % OLD, "http://%s:8710" % NEW] and t.get("state") == "playable",
       (err, asked, t.get("state"), t.get("msg")))
    opened, t, whole, err = copy_moved()
    ok("follow: the copy's new try after a dropped link goes on from its part where that PC is now - the file whole",
       not err and opened == [("http://%s:8710" % OLD, None), ("http://%s:8710" % NEW, "bytes=%d-" % (1 << 20))]
       and t.get("state") == "playable" and whole, (err, opened, t.get("state"), t.get("msg")))


def delegate_moved(old_says):
    """One run of a row that follows the job another PC runs (owner_job), while that PC moves from OLD to NEW: OLD
    answers `old_says` (None: nothing at all, a read that times out) and the registry has NEW from that first poll
    on, as keepalive would. (polled URLs, the row, what the run raised). A clock of its own on time and monotonic
    alike, and more than 20 polls is a loop that does not end - it fails at once instead of polling for five minutes."""
    reg = registry([peer(OLD)])
    polled = []

    def get(url, timeout=None):
        polled.append(url)
        if len(polled) > 20:
            raise Runaway("polled %d times" % len(polled))
        if url == "http://%s:8710/api/queue?own=1" % OLD:
            reg.peers[LAP] = peer(NEW)                   # the registry learns where it went (keepalive)
            return old_says
        if url == "http://%s:8710/api/queue?own=1" % NEW:
            return {"tasks": [{"id": "job-9", "state": "playable", "pct": 100, "msg": "Mounted"}]}
        raise AssertionError("a request nobody expected: %s" % url)
    q = queue(reg)
    q._finished_installing = lambda t: None
    t = task(lane="peer-delegate", owner_job="job-9")
    err = None
    with Env().attr(S, "http_get_json", get).attr(S, "time", both_clock()).attr(S, "remember_installed",
                                                                                   lambda tid: None):
        try:
            q._run_peer_delegate(t)
        except Exception as e:                       # noqa: BLE001 - said by the check
            err = repr(e)
    return polled, t, err


GIB = 1 << 30


class PullConsole(object):
    """A console pulling another PC's backup: its first pull brings 1 GiB, then ends on a dropped link - the moment the
    PC that holds the file moved from OLD to NEW, and this PC's registry learned it. A pull from NEW finishes; at OLD
    nothing answers any more."""
    name, ip = "PS5", CON_IP

    def __init__(self, reg):
        self.reg, self.asked, self.url, self.n, self.looks = reg, [], "", 0, 0

    def kind_label(self):
        return "PS5"

    def up(self, fresh=False):
        return True

    def ensure_register_path(self):
        raise RuntimeError("not asked in this stand-in")

    def fs_mkdir(self, d):
        return True

    def fetch_to(self, url, dest, name, size=None):
        self.asked.append(url.split("/library/")[0])
        if len(self.asked) > 10:
            raise Runaway("asked for the file %d times" % len(self.asked))
        self.url, self.n, self.looks = url, self.n + 1, 0
        return True, {"ok": True, "job_id": self.n}

    def engine_job(self):
        self.looks += 1
        if self.n == 1:
            if self.looks < 3:
                return {"job_id": 1, "state": "downloading", "done": GIB, "total": 10 * GIB}
            self.reg.peers[LAP] = peer(NEW)
            return {"job_id": 1, "state": "error", "why": "net", "msg": "the connection dropped", "done": GIB,
                    "total": 10 * GIB}
        if "//%s:" % OLD in self.url:
            return {"job_id": self.n, "state": "error", "why": "net", "msg": "could not reach the PC", "done": 0,
                    "total": 0}
        if self.looks < 3:
            return {"job_id": self.n, "state": "downloading", "done": 5 * GIB, "total": 10 * GIB}
        return {"job_id": self.n, "state": "done", "done": 10 * GIB, "total": 10 * GIB}


def pull_moved():
    """The console's pull of another PC's backup through the real _run_mount, its link dropped by that PC's move.
    (the addresses the console was asked to pull from, the row, what the run raised)."""
    reg = registry([peer(OLD)])
    con = PullConsole(reg)
    q = queue(reg, Fleet(bridge=con))
    q._peer_look = lambda t, nm, looked=False: False
    q._mount_confirm = lambda t, b, dest: q._set(t, state="playable", pct=100, msg="Mounted (stand-in)")
    t = task(lane="mount", kind="backup", dest="/mnt/ext1/homebrew", remote_name="Some Game.ffpfsc", total=10 * GIB)
    err = None
    with Env().attr(S, "time", both_clock()).attr(S, "local_ips", lambda: ["10.250.1.5"]) \
            .attr(S, "lan_ip", lambda: "10.250.1.5").attr(S, "companion_ip_for", lambda ip=None: "10.250.1.5"):
        try:
            q._run_mount(t)
        except Exception as e:                       # noqa: BLE001 - said by the check
            err = repr(e)
    return con.asked, t, err


class _CopyAnswer(object):
    def __init__(self, status, body, headers, cut=None, on_cut=None):
        self.status, self.headers, self._b, self._cut, self._on_cut = status, headers, io.BytesIO(body), cut, on_cut

    def read(self, n=-1):
        if self._cut is not None and self._b.tell() >= self._cut:
            if self._on_cut:
                self._on_cut()
            raise ConnectionResetError(10054, "reset by the peer")
        if self._cut is not None:
            n = min(n if n and n > 0 else self._cut, self._cut - self._b.tell())
        return self._b.read(n)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def copy_moved():
    """A copy from another PC to this one through the real _run_pc_copy: the answer from OLD breaks at 1 MiB - that PC
    moved to NEW, and this PC's registry learned it - and OLD answers nothing after that. (each request's address and
    Range, the row, whether the file arrived whole, what the run raised)."""
    reg = registry([peer(OLD)])
    src = os.urandom(3 << 20)
    opened = []

    def urlopen(req, timeout=None, **k):
        url = getattr(req, "full_url", req)
        rng = req.get_header("Range") if hasattr(req, "get_header") else None
        opened.append((url.split("/library/")[0], rng))
        if len(opened) > 10:
            raise Runaway("asked %d times" % len(opened))
        if "//%s:" % OLD in url:
            if len(opened) > 1:
                raise urllib.error.URLError(socket.timeout("timed out"))
            return _CopyAnswer(200, src, {"Content-Length": str(len(src)), "ETag": '"e1"'}, cut=1 << 20,
                               on_cut=lambda: reg.peers.__setitem__(LAP, peer(NEW)))
        start = int(rng.split("=")[1].rstrip("-")) if rng else 0
        return _CopyAnswer(206 if rng else 200, src[start:],
                           {"Content-Length": str(len(src) - start), "ETag": '"e1"',
                            "Content-Range": "bytes %d-%d/%d" % (start, len(src) - 1, len(src))})
    dest = tempfile.mkdtemp(prefix="copy-moved-", dir=_CFG_DIR)
    q = queue(reg)
    t = task(lane="pc-copy", console="", dest=dest, file="Some Game.ffpfsc", total=len(src))
    err = None
    with Env().attr(urllib.request, "urlopen", urlopen).attr(S.pcfolders, "guard_write", lambda *a, **k: None) \
            .attr(S, "time", both_clock()):
        try:
            q._run_pc_copy(t)
        except Exception as e:                       # noqa: BLE001 - said by the check
            err = repr(e)
    final = os.path.join(dest, "Some Game.ffpfsc")
    whole = os.path.exists(final) and io.open(final, "rb").read() == src
    return opened, t, whole, err


# ---- blame: a failed fetch is this PC's only when the URL named it -----------------------------------------------------
def t_blame():
    def bridge():
        b = S.Ps5Bridge.__new__(S.Ps5Bridge)
        # (its ip is the console entry's, and so is its kind: nothing asks the console what it is)
        b.c = {"id": "ps5-0", "ip": CON_IP, "name": "PS5", "platform": "ps5"}
        b.spawn_status = lambda: {"busy": False}
        b.spawn_cleanup = lambda: None
        b.is_ps4 = lambda: False                                 # (the install's evidence path asks it first)

        def shop(path, timeout=None):
            if path.startswith("/api/engine/install-spawn"):
                return {"ok": True}
            if path == "/api/engine/spawn-result":
                return {"ok": False, "rc": "0x80B22404"}
            raise AssertionError("a request nobody expected: %s" % path)
        b._shop = shop
        return b
    me = "10.250.1.5"                                # this PC (made up), on the console's network
    got, fw_asked = [], []

    def firewall_state(host=None, port=None, **k):  # (the firewall's read is PowerShell's: never run in a suite)
        fw_asked.append(host)
        return {}
    with Env().attr(S, "time", both_clock()).attr(S, "local_ips", lambda: [me]).attr(S, "lan_ip", lambda: me) \
            .attr(S, "companion_ip_for", lambda ip=None: me).attr(S, "firewall_state", firewall_state):
        for url in ("http://%s:8710/library/x.pkg" % NEW, "http://%s:8710/library/x.pkg" % me):
            S._FETCH_FAILED_FROM.pop(CON_IP, None)
            okd, info = S.Ps5Bridge.install_spawn(bridge(), url, "x")
            got.append((okd, CON_IP in S._FETCH_FAILED_FROM, bool(info.get("road_closed"))))
    S._FETCH_FAILED_FROM.pop(CON_IP, None)
    ok("blame: a console that could not fetch another PC's file is not held against this PC's firewall",
       got[:1] == [(False, False, False)], got)
    ok("blame: ...one that could not fetch this PC's own file still is - the firewall read for this PC's address",
       got[1:] == [(False, True, True)] and fw_asked == [me], (got, fw_asked))


# ---- miss: one missed answer is not offline ----------------------------------------------------------------------------
def t_miss():
    answers, asked = [], []

    def get(url, timeout=None):
        asked.append(url)
        return answers.pop(0) if answers else None
    with Env().attr(S, "http_get_json", get):
        reg = registry([peer(NEW)])
        reg.adopted_at = S.now_ms()
        reg.refresh_online()
        p = reg.by_id(LAP) or {}
        ok("miss: one missed answer leaves a peer online - its games stay in the library",
           p.get("online") is True and p.get("misses") == 1, p)
        ok("miss: ...and has the consoles' lists read on that beat", reg.lost_lately() is True and reg.adopt_due(), p)
        reg.refresh_online()
        p = reg.by_id(LAP) or {}
        ok("miss: two in a row make it offline", p.get("online") is False, p)
        answers.append({"id": LAP, "name": "LAPTOP", "lan_ip": NEW})
        reg.refresh_online()
        p = reg.by_id(LAP) or {}
        ok("miss: an answer brings it back and the count starts again", p.get("online") is True and not p.get("misses"),
           p)
        reg = registry([peer(NEW, last_seen=S.now_ms() - 2 * 60 * 1000)])
        reg.refresh_online()
        p = reg.by_id(LAP) or {}
        ok("miss: one miss after a minute of silence is offline", p.get("online") is False, p)

    reg = registry([peer(OLD)])

    def moved_meanwhile(url, timeout=None):
        reg._merge([peer(NEW)])                         # merged again, at its new address, while this asked
        return None
    with Env().attr(S, "http_get_json", moved_meanwhile):
        reg.refresh_online()
    p = reg.by_id(LAP) or {}
    ok("miss: a miss at the old address never lands on the entry merged meanwhile at the new one",
       p.get("url") == "http://%s:8710" % NEW and p.get("online") is True and not p.get("misses"), p)


# ---- find: every network, the console look's patience, never itself ----------------------------------------------------
class _Clock(object):
    """time.time() that moves by `step` with every connect - 32 workers each spending a connect's time."""

    def __init__(self, step):
        self.n, self.step, self.lock = 0, step, threading.Lock()

    def time(self):
        with self.lock:
            return 1000.0 + self.n * self.step

    def tick(self):
        with self.lock:
            self.n += 1


def sweep(lan, mine, answer, cfg=None, nets=()):
    """discover_peers against stand-ins: (found, {host: connect timeout}, federation asks). `lan` is the default
    route's address, `mine` every address of this PC, the consoles are the ones `cfg` saves; `nets` is what
    sweep_bases - the console look's: every private network of this PC - says, which a peer sweep does not go by."""
    cfg = cfg or cfg_()
    probed, fed, lock = {}, [], threading.Lock()
    clock = _Clock(S._discovery_timeout(cfg) / 32.0)

    class _Conn(object):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def connect(addr, timeout=None, **k):
        clock.tick()
        with lock:
            probed[addr[0]] = timeout
        if addr[0] in answer:
            return _Conn()
        raise OSError("no answer")

    def get(url, timeout=None):
        with lock:
            fed.append(url)
        host = url.split("//", 1)[1].split(":", 1)[0]
        if host not in answer:
            raise AssertionError("a request nobody expected: %s" % url)
        return answer[host]
    fsock = types.ModuleType("socket")
    fsock.__dict__.update(socket.__dict__)
    fsock.create_connection = connect
    ftime = types.ModuleType("time")
    ftime.__dict__.update(time.__dict__)
    ftime.time = clock.time
    with Env().attr(S, "PMS_TEST_MODE", False).attr(S, "socket", fsock).attr(S, "time", ftime) \
            .attr(S, "sweep_bases", lambda: list(nets)).attr(S, "lan_ip", lambda: lan) \
            .attr(S, "local_ips", lambda: list(mine)).attr(S, "http_get_json", get):
        found = S.discover_peers(cfg)
    return found, probed, fed


def t_find():
    # The default route's network (10.250.7) and two consoles' (10.250.8, saved twice; 10.250.9). Not swept: a console
    # saved outside the private ranges, a fourth network, and a network of this PC's where no console is (a virtual
    # adapter's) - though the console look's sweep_bases names it.
    cons = [{"ip": "10.250.8.20", "name": "PS5"}, {"ip": "10.250.8.21", "name": "PS4"},
            {"ip": "100.64.9.40", "name": "PS5 3"}, {"ip": "10.250.9.30", "name": "PS5 2"},
            {"ip": "10.250.6.50", "name": "PS5 4"}]
    mine = ["10.250.7.5", "10.250.8.9", "172.31.240.1"]
    answer = {"10.250.9.200": {"id": "box0000000000002", "name": "BOX", "lan_ip": "10.250.9.200"},
              "10.250.7.30": {"name": "not ours"}}
    found, probed, fed = sweep("10.250.7.5", mine, answer, dict(cfg_(), consoles=cons),
                               nets=["10.250.7", "10.250.8", "172.31.240"])
    want = set("%s.%d" % (b, i) for b in ("10.250.7", "10.250.8", "10.250.9") for i in range(1, 255)) - set(mine)
    ok("find: the peer sweep looks through the default route's network and every saved console's, never at this "
       "PC's own addresses", want <= set(probed) and not set(mine) & set(probed),
       (len(probed), sorted(want - set(probed))[:4], sorted(set(mine) & set(probed))))
    extra = sorted(set(h.rsplit(".", 1)[0] for h in set(probed) - want))
    ok("find: ...and nowhere else: not a network of this PC's where no console is, not a console's outside the "
       "private ranges, not a fourth network", not extra, extra)
    ok("find: ...with the console look's time per connect (0.6 s)", set(probed.values()) == {0.6},
       sorted(set(probed.values())))
    ok("find: ...and a peer on the last of three networks is found within the sweep's deadline - one of ours only",
       [(p.get("id"), p.get("url")) for p in found] == [("box0000000000002", "http://10.250.9.200:8710")],
       (found, fed))
    cfg = dict(cfg_(), discovery={"connect_timeout": 0.9})
    _f, probed, _x = sweep("10.250.7.5", mine[:1], {}, cfg)
    ok("find: ...and a slower network's own time when the config sets one", set(probed.values()) == {0.9},
       sorted(set(probed.values())))
    _f, probed, _x = sweep("100.64.3.9", ["100.64.3.9"], {})
    ok("find: a default route outside the private ranges is still swept, as before",
       set(probed) == set("100.64.3.%d" % i for i in range(1, 255)) - {"100.64.3.9"}, len(probed))
    reg = registry([peer(NEW)])
    now = S.now_ms()
    reg.adopted_at = now - 60 * 1000
    due_soon = reg.adopt_due(now)
    reg.adopted_at = now - 5 * 60 * 1000 - 1
    ok("find: the consoles' lists are read every five minutes when every peer answers - and not every beat",
       due_soon is False and reg.adopt_due(now) is True, due_soon)


# ---- lost: the answer was lost, not the request ------------------------------------------------------------------------
# (that PC's OWN rows: its plain /api/queue is the house's, with this PC's own rows relayed back among them)
QUEUE_OLD = "http://%s:8710/api/queue?own=1" % OLD
QUEUE_NEW = "http://%s:8710/api/queue?own=1" % NEW
PCS = "http://%s:8710/api/pcs" % CON_IP


class Ran(object):
    """What one run of a delegate row did: the row, what was copied here, every GET in order, every POST and other
    call to that PC (its /api/install, a job's cancel), and how long it took on the run's own clock."""

    def __init__(self, q, t):
        self.q, self.t, self.copied, self.asked, self.called, self.took = q, t, [], [], [], 0.0


def delegate(answer, docs, q=None, t=None, fleet=None, cancel_on_post=False):
    """One run of a delegate row whose request to the PC that holds the backup ends as `answer` (an exception, the
    answer's bytes, or a dict). `docs`: what each address answers, in turn - {url: [answers]}, and nothing (None) once
    they run out, so a row that follows a job never polls for ever (a list alone: that PC's /api/queue at its old
    address); no answer is a read that timed out, and takes its whole timeout on the run's clock. `q`/`t`: an earlier
    run's queue and row (a Retry). `cancel_on_post`: X is pressed while the answer is awaited."""
    q = q or queue(registry([peer(OLD)]), fleet or Fleet([{"id": "ps5-0", "ip": CON_IP, "platform": "ps5"}]))
    t = t or task(lane="peer-delegate")
    r = Ran(q, t)
    q._run_peer_mount = lambda tt, looked=False: r.copied.append(tt.get("url"))
    q._finished_installing = lambda tt: None
    docs = dict((k, list(v)) for k, v in ({QUEUE_OLD: docs} if isinstance(docs, list) else docs).items())
    clk = clock_time()

    def urlopen(rq, timeout=None, **k):
        u = getattr(rq, "full_url", rq)
        r.called.append(u)
        if not u.endswith("/api/install"):
            return io.BytesIO(b"{}")
        if cancel_on_post:
            t["cancel"] = True
        if isinstance(answer, BaseException):
            raise answer
        return io.BytesIO(answer if isinstance(answer, bytes) else json.dumps(answer).encode("utf-8"))

    def get(url, timeout=None):
        r.asked.append(url)
        if url not in docs:
            raise AssertionError("a request nobody expected: %s" % url)
        if len(r.asked) > 400:
            raise AssertionError("asked %d times - a loop that does not end" % len(r.asked))
        seq = docs[url]
        got = seq.pop(0) if seq else None
        if got is None and timeout:
            clk.sleep(timeout)
        return got
    t0 = clk.time()
    with Env().attr(urllib.request, "urlopen", urlopen).attr(S, "http_get_json", get).attr(S, "PMS_TEST_MODE", False) \
            .attr(S, "time", clk).attr(S, "remember_installed", lambda tid: None):
        q._run_peer_delegate(t)
    r.took = clk.time() - t0
    return r


def row(**kw):
    r = {"id": "job-12", "key": KEY, "console": "ps5-0", "title_id": "PPSA01234", "state": "transferring", "pct": 5,
         "msg": "Sending"}
    r.update(kw)
    return r


DONE = {"tasks": [row(state="playable", pct=100, msg="Mounted")]}
POSTED = "http://%s:8710/api/install" % OLD


def t_lost():
    r = delegate(urllib.error.URLError(ConnectionRefusedError("refused")), [])
    ok("lost: a request that never got there copies here at once, as before - its queue is not asked",
       r.copied == ["http://%s:8710/library/%s" % (OLD, KEY)] and r.asked == [], (r.copied, r.asked))
    hdrs = http.client.HTTPMessage()
    r = delegate(urllib.error.HTTPError("http://x", 409, "Conflict", hdrs, io.BytesIO(b"{}")), [])
    ok("lost: ...so does a refusal", len(r.copied) == 1 and r.asked == [], (r.copied, r.asked))
    r = delegate(socket.timeout("timed out"), [{"tasks": [row(id="job-3", state="playable"), row()]}, DONE])
    ok("lost: a request whose answer was lost: that PC's job for this file and console is followed - nothing is "
       "copied here", not r.copied and r.t.get("owner_job") == "job-12" and r.t.get("state") == "playable",
       (r.t, r.copied, r.asked))
    r = delegate(http.client.RemoteDisconnected("closed"),
                 [{"tasks": [row(console="ps5-1"), row(state="error")]},
                  {"tasks": [row(console="ps5-1"), row(state="canceled")]}])
    ok("lost: ...but a job for another console, or one that has ended, is not this row's: after two answers it is "
       "copied here", len(r.copied) == 1 and len(r.asked) == 2 and not r.t.get("owner_job"), (r.copied, r.asked))
    other = "Another%20Game-PPSA05678.ffpfsc"
    r = delegate(socket.timeout("timed out"), [{"tasks": [row(key=other)]}, {"tasks": [row(key=other)]}])
    ok("lost: ...nor a job of that PC's for another file on the same console", len(r.copied) == 1
       and not r.t.get("owner_job"), (r.copied, r.asked, r.t.get("owner_job")))
    r = delegate(socket.timeout("timed out"), [{"tasks": [row(title_id="PPSA09999")]},
                                               {"tasks": [row(title_id="PPSA09999")]}])
    ok("lost: ...nor one under the same name for another title", len(r.copied) == 1 and not r.t.get("owner_job"),
       (r.copied, r.asked, r.t.get("owner_job")))
    fetch = {"id": "ps5-0-dl-7", "lane": "console-fetch", "console": "ps5-0", "name": "Some Homebrew",
             "state": "transferring", "pct": 40, "item": "some-homebrew"}
    r = delegate(socket.timeout("timed out"), [{"tasks": [row(), fetch]}, DONE])
    ok("lost: the console's own download that PC lists after its rows (no key, no title) is not taken for the job",
       not r.copied and r.t.get("owner_job") == "job-12" and r.t.get("state") == "playable",
       (r.t.get("owner_job"), r.t.get("state"), r.copied))
    r = delegate(b"<html>half an answer", [{"tasks": [row()]}, {"tasks": [row(state="playable")]}])
    ok("lost: an answer that cannot be read is a lost one too", not r.copied and r.t.get("owner_job") == "job-12",
       (r.copied, r.asked))
    # THAT PC MOVED BEFORE IT ANSWERED: nothing answers where the request went, the consoles list it at its new address,
    # and its job runs there - followed there, nothing copied (the registry has it online at the old address all along)
    r = delegate(socket.timeout("timed out"), {
        QUEUE_OLD: [None], PCS: [{"pcs": [{"ip": NEW, "port": 8710, "name": "LAPTOP"}]}],
        "http://%s:8710/api/federation" % NEW: [{"id": LAP, "name": "LAPTOP", "lan_ip": NEW}],
        QUEUE_NEW: [{"tasks": [row()]}, DONE]})
    ok("lost: a PC that moved before it answered is looked for in the consoles' lists, and its job followed at its "
       "new address - nothing copied", not r.copied and r.t.get("owner_job") == "job-12"
       and r.t.get("state") == "playable" and r.t.get("owner_url") == "http://%s:8710" % NEW
       and r.asked == [QUEUE_OLD, PCS, "http://%s:8710/api/federation" % NEW, QUEUE_NEW, QUEUE_NEW],
       (r.asked, r.copied, r.t.get("state"), r.t.get("msg")))
    # NOTHING ANSWERS AT ALL for a minute: nothing copied, the row ends saying so - and its Retry looks first
    r = delegate(socket.timeout("timed out"), {QUEUE_OLD: [None], PCS: [{"pcs": []}]})
    looks = r.asked.count(QUEUE_OLD)
    ok("lost: a PC that took the request and then answers nothing is not copied from - the row ends saying so",
       not r.copied and r.t.get("state") == "error" and "stopped answering" in str(r.t.get("msg"))
       and "Retry" in str(r.t.get("msg")) and r.called == [POSTED], (r.copied, r.t.get("state"), r.t.get("msg")))
    ok("lost: ...after looking at its queue more than once, and for about a minute, not longer",
       looks >= 2 and r.took <= S.Queue.OWNER_LOOK_S + 8 + 3, (looks, r.took))
    q, t = r.q, r.t
    r = delegate({"ok": True, "ids": ["job-99"]}, {QUEUE_OLD: [{"tasks": [row()]}, DONE]}, q=q, t=t)
    ok("lost: ...its Retry finds that PC's job and follows it, without asking for a second one",
       r.called == [] and t.get("owner_job") == "job-12" and t.get("state") == "playable",
       (r.called, t.get("owner_job"), t.get("state")))
    # X PRESSED WHILE THE ANSWER WAS AWAITED: one look still goes - a job there is stopped there; none, and it ends here
    r = delegate(socket.timeout("timed out"), [{"tasks": []}], cancel_on_post=True)
    ok("lost: X pressed while the answer was awaited: one look, nothing copied, the row canceled",
       not r.copied and r.asked == [QUEUE_OLD] and r.t.get("state") == "canceled", (r.asked, r.copied, r.t.get("state")))
    r = delegate(socket.timeout("timed out"), [{"tasks": [row()]}], cancel_on_post=True)
    ok("lost: ...and a job that PC already runs for it is stopped there", not r.copied and r.t.get("state") == "canceled"
       and r.called == [POSTED, "http://%s:8710/api/queue/job-12/cancel" % OLD], (r.called, r.t.get("state")))

    # ANOTHER PC'S ROW RELAYED BACK: a 4.0.4 PC's queue may carry rows of the other PCs of the house (this PC's own
    # among them) - never taken for that PC's job, even with the same file, console and title
    relayed = row(id="peer:a1a1a1a1a1a1a1a1:job-1", remote=True)
    r = delegate(socket.timeout("timed out"), [{"tasks": [relayed]}, {"tasks": [relayed]}])
    ok("lost: a row another PC's queue relays from elsewhere in the house is never taken for that PC's job",
       not r.t.get("owner_job") and len(r.copied) == 1, (r.t.get("owner_job"), r.copied, r.asked))
    # A HELD JOB THERE IS RELEASED THERE ALONE: that PC's plain Start is the house's and would start what every PC holds
    r = delegate({"ok": True, "ids": ["job-12"]}, [{"tasks": [row(state="held")]}, {"tasks": [row(state="playable")]}])
    starts = [u for u in r.called if "/api/queue/start" in u]
    ok("follow: a job held on that PC is started there with ?own=1 - never the house's Start, which would start what "
       "this PC and the others hold", starts == ["http://%s:8710/api/queue/start?own=1" % OLD]
       and r.t.get("state") == "playable", (starts, r.t.get("state")))


def run():
    for t in (t_follow_merge, t_follow_jobs, t_rebase, t_rebase_look, t_lanes, t_blame, t_miss, t_find, t_lost):
        try:
            t()
        except Exception as e:                       # noqa: BLE001 - a check that raised is a check that failed
            import traceback
            traceback.print_exc()
            ok("%s ran to its end" % t.__name__, False, repr(e))
    bad = [n for n, good in RESULTS if not good]
    print("\n%d check(s), %d failure(s)" % (len(RESULTS), len(bad)))
    return 1 if bad else 0


def perturb():
    """Each perturbation must turn at least one check red - else that check cannot fail."""
    missed = []
    for i, (lab, _old, _new) in enumerate(PERTURB):
        env = dict(os.environ, PMS_WIFI_PEERS_PERTURB=str(i))
        try:
            p = subprocess.run([sys.executable, os.path.abspath(__file__)], env=env, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=180)
        except subprocess.TimeoutExpired:
            missed.append("%s (the run did not end)" % lab)
            print("  [HUNG] %s - the run did not end in 180 s" % lab)
            continue
        out = p.stdout + p.stderr
        if "PERTURB-MISS" in out:
            missed.append("%s (the text is not in server.py once)" % lab)
            print("  [MISS] %s" % lab)
        elif p.returncode == 0:
            missed.append(lab)
            print("  [GREEN] %s - nothing noticed" % lab)
        else:
            reds = [ln.strip() for ln in out.splitlines() if ln.strip().startswith("[FAIL]")]
            print("  [red] %s -> %s" % (lab, reds[0] if reds else out.strip().splitlines()[-1:]))
    print("\n%d perturbation(s), %d unnoticed" % (len(PERTURB), len(missed)))
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(perturb() if "--perturb" in sys.argv else run())
