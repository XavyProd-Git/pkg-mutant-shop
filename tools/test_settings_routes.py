# -*- coding: utf-8 -*-
"""Gate: the companion's Settings-facing routes do what they say, and say what they did (3.99.4).

    python tools/test_settings_routes.py

WHAT IS HELD HERE, each because getting it wrong has a named consequence:

    POST /api/config     "saved" is true only when config.json was written; an empty ps4_ip/ps5_ip
                         no longer deletes a console - only "forget" does; an address that is not
                         one is refused; the fleet is rebuilt only when a console changed;
                         "Install at once" applies without a restart
    save_config          writes only a dict load_config() returned (a test's hand-built cfg once
                         replaced the owner's file), never over a config.json someone else put
                         there while the app ran (whatever device id it carries), and two saves at
                         once never refuse each other
    POST /api/engine/agent   {"autoarm":0|1} reaches the PS4 - its real off switch
    GET /api/network?scan=0  the Settings poll repaints without sweeping the /24
    static files         the catalogue revalidates (a week-old one judged updates against the
                         wrong build); .js says it is UTF-8; pictures keep their week
    the connection check     silence is information; only a console that was asked to fetch from
                         this PC and could not is "bad"
    POST /api/install    a package already ON the console ("local:<path>") gets the same checks as
                         a file on this PC, and dry_run answers the verdict without queueing
    a push to a console  a 3.99.4 console is asked (GET /api/fs/check) before gigabytes are sent;
                         its refusal is final - no FTP, its file API not marked dead - and its own
                         sentence is what the person reads, in every lane that writes; an older
                         console, or one without the route, is pushed as before; a write that
                         failed after its body went across never says "nothing was sent"; a send
                         cut off after a passed check goes once more over HTTP, never FTP

NOTHING HERE TOUCHES A CONSOLE OR THE INTERNET. The companion's real handler serves on 127.0.0.1;
the consoles are its own bridge class with every method that would reach one replaced; config.json
is a file in a temporary folder (PMS_CONFIG), and the end of the run checks the owner's own
companion/config.json did not move.
"""
import gzip
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import types
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WORK = tempfile.mkdtemp(prefix="pms-settings-")
os.environ["PMS_TEST_MODE"] = "1"
# BEFORE the import: CONFIG_PATH is read once, when server.py loads.
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")
sys.path.insert(0, os.path.join(ROOT, "companion"))
import server as S                                                   # noqa: E402

REAL_CFG = os.path.join(ROOT, "companion", "config.json")

fails = []
n = 0


def ok(cond, what, detail=""):
    global n
    n += 1
    if not cond:
        fails.append("%s%s" % (what, (" - " + str(detail)) if detail else ""))


def _sha(path):
    try:
        with io.open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return None


# --------------------------------------------------------------------------- #
# a fleet whose consoles answer nothing - every method that would reach one is replaced
# --------------------------------------------------------------------------- #
def make_bridge(c, cfg):
    b = S.Ps5Bridge(c, cfg)
    b.sent = []

    def _post(path, body, timeout=20):
        b.sent.append((path, dict(body)))
        return {"ok": True, "echo": dict(body)}

    b._shop_post = _post
    b._shop = lambda path, timeout=8: {}
    b.up = lambda *a, **k: False
    b.console_usb_packages_cached = lambda: None
    return b


class FakeFleet(object):
    def __init__(self, cfg):
        self.cfg = cfg
        self.reloads = 0
        self._build()

    def _build(self):
        self.consoles = S.consoles_from_cfg(self.cfg)
        self.bridges = dict((c["id"], make_bridge(c, self.cfg)) for c in self.consoles)

    def reload(self):
        self.reloads += 1
        self._build()

    def ids(self):
        return [c["id"] for c in self.consoles]

    def bridge(self, cid):
        if cid in self.bridges:
            return self.bridges[cid]
        if len(self.bridges) == 1:
            return next(iter(self.bridges.values()))
        return None

    def status(self):
        return [dict(c, online=False) for c in self.consoles]


class FakePeers(object):
    scanning = False

    def __init__(self):
        self.scans = 0

    def scan_async(self):
        self.scans += 1

    def known(self):
        return []


def start():
    # THROUGH load_config(), like the app. save_config() writes only a dict load_config() returned,
    # so a hand-built cfg here would answer every save with saved:false.
    with io.open(os.environ["PMS_CONFIG"], "w", encoding="utf-8") as f:
        json.dump({"ps5_ip": "10.255.0.5", "ps4_ip": "10.255.0.4",
                   "device": {"id": "settings-test", "name": "settings-test"}}, f)
    cfg = S.load_config()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    srv.cfg = cfg
    srv.fleet = FakeFleet(cfg)
    srv.library = types.SimpleNamespace(cfg=cfg, games=[], file_registry={}, file_sizes={})
    srv.queue = S.Queue(srv.fleet, {}, cfg)
    srv.engine = types.SimpleNamespace(set_sources=lambda s: None)
    srv.peers = FakePeers()
    srv.transfers = {}
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def call(base, method, path, body=None, headers=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    h = {"Content-Type": "application/json"} if data is not None else {}
    h.update(headers or {})
    r = urllib.request.Request(base + path, data=data, method=method, headers=h)
    try:
        with _OPENER.open(r, timeout=20) as resp:
            return resp.status, dict((k.lower(), v) for k, v in resp.headers.items()), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict((k.lower(), v) for k, v in e.headers.items()), e.read()


def jcall(base, method, path, body=None):
    code, _h, raw = call(base, method, path, body)
    try:
        return code, json.loads(raw.decode("utf-8"))
    except Exception:
        return code, {"_raw": raw[:200]}


def _stamp(path):
    """(bytes sha, mtime) of a file, or None when it is not there."""
    try:
        return (_sha(path), os.stat(path).st_mtime_ns)
    except OSError:
        return None


def main():
    real_before = _stamp(REAL_CFG)
    srv = start()
    base = "http://127.0.0.1:%d" % srv.server_address[1]
    try:
        run(srv, base)
    except Exception:
        import traceback
        fails.append("the suite stopped part-way:\n      "
                     + traceback.format_exc().strip().replace("\n", "\n      "))
    finally:
        srv.shutdown()
    ok(_stamp(REAL_CFG) == real_before, "the owner's own companion/config.json was not touched "
       "(same bytes, same mtime)", (real_before, _stamp(REAL_CFG)))
    shutil.rmtree(WORK, ignore_errors=True)
    if fails:
        print("test_settings_routes: FAIL (%d of %d)" % (len(fails), n))
        for f in fails:
            print("  - " + f)
        return 1
    print("test_settings_routes: OK (%d checks)" % n)
    return 0


def run(srv, base):                                                         # noqa: C901
    # =========================================================================================
    # 1. A CONSOLE ADDRESS IS FOUR NUMBERS, WHATEVER WAS PASTED
    # =========================================================================================
    for raw, want in (("10.0.0.99", "10.0.0.99"), (" http://10.0.0.99:8710/ ", "10.0.0.99"),
                      ("10.0.0.99:8710", "10.0.0.99"), ("010.000.000.099", "10.0.0.99"),
                      ("https://192.168.1.20/index.html?x=1", "192.168.1.20"),
                      ("ps5.local", ""), ("300.1.1.1", ""), ("10.0.0", ""), ("0.1.2.3", ""),
                      ("239.1.2.3", ""), ("", ""), (None, "")):
        ok(S.clean_console_address(raw) == want, "%r is the address %r" % (raw, want),
           S.clean_console_address(raw))

    # =========================================================================================
    # 2. POST /api/config
    # =========================================================================================
    cfgfile = os.environ["PMS_CONFIG"]
    code, r = jcall(base, "POST", "/api/config", {"ps5_ip": "10.255.0.5", "ps4_ip": ""})
    ids = [c.get("id") for c in srv.cfg.get("consoles") or []]
    ok(code == 200 and r.get("ok") is True and r.get("saved") is True and r.get("error") == "",
       "a save that was written answers saved:true", (code, r))
    ok("ps4" in ids and srv.cfg.get("ps4_ip") == "10.255.0.4",
       "an EMPTY PS4 address does not delete the PS4 - the page sends both boxes on every save",
       ids)
    ok(r.get("reloaded") is False and srv.fleet.reloads == 0,
       "...and nothing changed, so the consoles' bridges were not rebuilt", (r, srv.fleet.reloads))
    ok(os.path.isfile(cfgfile) and json.load(io.open(cfgfile, encoding="utf-8")).get("ps4_ip")
       == "10.255.0.4", "...and config.json holds it")

    code, r = jcall(base, "POST", "/api/config", {"ps4_ip": "", "forget": "ps4"})
    ids = [c.get("id") for c in srv.cfg.get("consoles") or []]
    ok(code == 200 and r.get("saved") and "ps4" not in ids and not srv.cfg.get("ps4_ip"),
       "\"forget\":\"ps4\" is what removes the PS4", (code, r, ids))
    ok(r.get("reloaded") is True and srv.fleet.reloads == 1 and "ps4" not in srv.fleet.ids(),
       "...and that DOES rebuild the fleet", (r, srv.fleet.reloads))

    code, r = jcall(base, "POST", "/api/config", {"ps4_ip": " http://10.255.0.4:8710/ "})
    c4 = [c for c in srv.cfg.get("consoles") or [] if c.get("id") == "ps4"]
    ok(code == 200 and srv.cfg.get("ps4_ip") == "10.255.0.4" and c4 and c4[0]["ip"] == "10.255.0.4",
       "a pasted address is stored as the address", (code, r, c4))
    ok(r.get("reloaded") is True and srv.fleet.reloads == 2, "...and the fleet takes it")

    before = json.dumps(srv.cfg, sort_keys=True, default=str)
    for body, field in (({"ps5_ip": "ps5.local"}, "ps5_ip"), ({"ps4_ip": "300.1.1.1"}, "ps4_ip"),
                        ({"ps5_ip": "http://"}, "ps5_ip")):
        code, r = jcall(base, "POST", "/api/config", body)
        ok(code == 400 and r.get("ok") is False and r.get("error") == "bad_address"
           and r.get("field") == field and r.get("detail"),
           "%r is refused as bad_address, with a sentence" % body, (code, r))
    for body in ({"forget": "ps3"}, {"forget": "ps5", "ps5_ip": "10.255.0.9"}, {"forget": 0}):
        code, r = jcall(base, "POST", "/api/config", body)
        ok(code == 400 and r.get("error") == "bad_value" and r.get("field") == "forget",
           "%r is refused" % body, (code, r))
    ok(json.dumps(srv.cfg, sort_keys=True, default=str) == before and srv.fleet.reloads == 2,
       "...and a refused save changes nothing at all")
    # AN EMPTY "forget" IS NO "forget": a page that always sends the key, blank when nothing is to
    # be forgotten, must not have every save refused - and must not forget anything either.
    for body in ({"forget": "", "ps4_ip": ""}, {"forget": "  ", "ps5_ip": "10.255.0.5"},
                 {"forget": None}):
        code, r = jcall(base, "POST", "/api/config", body)
        ids = [c.get("id") for c in srv.cfg.get("consoles") or []]
        ok(code == 200 and r.get("ok") is True and "ps4" in ids and "ps5" in ids
           and srv.fleet.reloads == 2,
           "%r is a save that forgets nothing" % body, (code, r, ids))

    old_bridge = srv.fleet.bridges.get("ps5")
    code, r = jcall(base, "POST", "/api/config", {"integrity": {"verify_before_install": False}})
    ok(code == 200 and r.get("reloaded") is False and srv.fleet.reloads == 2
       and srv.fleet.bridges.get("ps5") is old_bridge,
       "\"Check the file first\" keeps the consoles' bridges and everything they remember",
       (r, srv.fleet.reloads))
    ok(old_bridge is not None and old_bridge.cfg is srv.cfg and srv.queue.cfg is srv.cfg
       and srv.library.cfg is srv.cfg,
       "...while every holder of the config reads the saved one")
    ok(srv.cfg["integrity"]["verify_before_install"] is False, "...which says what was saved")
    # A NEW PORT IS A NEW CLIENT. The cheat engine's and Payload Manager's clients are built from
    # their ports once and kept; a save that changes a port must drop them, fleet or no fleet.
    _cr0, _pm0 = old_bridge.cheats, old_bridge.pldmgr
    code, r = jcall(base, "POST", "/api/config", {"integrity": {"verify_before_install": False}})
    ok(code == 200 and old_bridge._cr is _cr0 and old_bridge._pldmgr is _pm0,
       "a save that moves no port keeps both clients", r)
    _cport = int(srv.cfg.get("cheats", {}).get("port") or 0) or S.CheatRunner.PORT
    code, r = jcall(base, "POST", "/api/config", {"cheats": {"port": _cport + 1}})
    ok(code == 200 and r.get("reloaded") is False and srv.fleet.bridges.get("ps5") is old_bridge
       and old_bridge.cheats is not _cr0 and old_bridge.cheats.port == _cport + 1,
       "a new cheat engine port is used at once, without rebuilding the consoles",
       (r, getattr(old_bridge.cheats, "port", None)))
    _pm1 = old_bridge.pldmgr
    _pport = int(srv.cfg.get("dpi", {}).get("pldmgr_port") or 0) or S.PayloadManager.PORT
    code, r = jcall(base, "POST", "/api/config", {"dpi": {"pldmgr_port": _pport + 1}})
    ok(code == 200 and old_bridge.pldmgr is not _pm1 and old_bridge.pldmgr.port == _pport + 1,
       "...and so is a new Payload Manager port", getattr(old_bridge.pldmgr, "port", None))
    jcall(base, "POST", "/api/config", {"cheats": {"port": _cport}, "dpi": {"pldmgr_port": _pport}})

    code, r = jcall(base, "POST", "/api/config", {"queue": {"max_parallel": 3}})
    ok(code == 200 and srv.queue.max_parallel == 3 and srv.queue._workers >= 3,
       "\"Install at once\" applies now - three installs may run without a restart",
       (srv.queue.max_parallel, srv.queue._workers))
    code, r = jcall(base, "POST", "/api/config", {"queue": {"max_parallel": 1}})
    ok(code == 200 and srv.queue.max_parallel == 1, "...and lowering it applies now too",
       srv.queue.max_parallel)
    code, r = jcall(base, "POST", "/api/config", {"queue": {"max_parallel": "lots"}})
    ok(code == 200 and "queue.max_parallel" in (r.get("ignored") or [])
       and srv.queue.max_parallel == 1 and srv.cfg["queue"]["max_parallel"] == 1,
       "a value that is not a number is named in `ignored` and leaves the setting alone", r)
    port_before = srv.cfg["console"].get("shop_port")
    code, r = jcall(base, "POST", "/api/config", {"console": {"shop_port": 99999}})
    ok(code == 200 and "console.shop_port" in (r.get("ignored") or [])
       and srv.cfg["console"].get("shop_port") == port_before and r.get("reloaded") is False,
       "a port outside 1-65535 is ignored, not stored", (r, srv.cfg["console"].get("shop_port")))

    S._CONFIG_UNREADABLE = "test: the file could not be read"
    try:
        code, r = jcall(base, "POST", "/api/config", {"integrity": {"verify_before_install": True}})
    finally:
        S._CONFIG_UNREADABLE = None
    ok(code == 200 and r.get("ok") is True and r.get("saved") is False
       and r.get("error") == "config_unreadable" and r.get("detail"),
       "a save the app refused to write answers saved:false, with the reason", r)
    saved_path = S.CONFIG_PATH
    S.CONFIG_PATH = os.path.join(WORK, "no", "such", "folder", "config.json")
    try:
        code, r = jcall(base, "POST", "/api/config", {"integrity": {"verify_before_install": True}})
    finally:
        S.CONFIG_PATH = saved_path
    ok(code == 200 and r.get("saved") is False and r.get("error") == "write_failed",
       "...and so does a save whose write failed", r)
    ok(srv.cfg["integrity"]["verify_before_install"] is True,
       "...while the change still applies for this session")

    # ONLY A DICT load_config() RETURNED IS EVER WRITTEN. A test's hand-built cfg reached
    # device_identity() through build_storage() and replaced the owner's config.json with three
    # keys and a new device id; every save path goes through save_config(), so it is checked there.
    _disk0 = _stamp(cfgfile)
    _why = []
    _hand = {"companion": {"port": 8710, "host": "0.0.0.0"}, "library": {}}
    ok(S.save_config(_hand, why=_why) is False and _why == ["not_loaded"]
       and _stamp(cfgfile) == _disk0,
       "save_config refuses a dict load_config() did not return, and writes nothing", _why)
    _dev = S.device_identity(_hand)
    ok(_dev.get("id") and _stamp(cfgfile) == _disk0,
       "device_identity on such a dict gives it an id in memory and still writes nothing",
       (_dev, _stamp(cfgfile), _disk0))
    _copy = json.loads(json.dumps(srv.cfg))
    _merged = S.deep_merge(srv.cfg, {"integrity": {"verify_before_install": True}})
    ok(_copy.get(S._CONFIG_MARK) == S._CONFIG_TOKEN and _merged.get(S._CONFIG_MARK) == S._CONFIG_TOKEN,
       "...while a copy or a merge of the loaded dict keeps its mark")
    code, r = jcall(base, "POST", "/api/config", {"_loaded": "forged", "integrity": {}})
    ok(code == 200 and r.get("saved") is True and srv.cfg.get(S._CONFIG_MARK) == S._CONFIG_TOKEN,
       "a body's own \"_\" key never replaces the mark", (r, srv.cfg.get(S._CONFIG_MARK)))
    code, r = jcall(base, "POST", "/api/config", {"_loaded": None, "integrity": {}})
    ok(code == 200 and r.get("saved") is True and srv.cfg.get(S._CONFIG_MARK) == S._CONFIG_TOKEN,
       "...nor removes it", r)
    ok("_loaded" not in json.load(io.open(cfgfile, encoding="utf-8")),
       "...and the mark itself never reaches the file")
    code, gr = jcall(base, "GET", "/api/config")
    ok(code == 200 and S._CONFIG_MARK not in gr, "...nor GET /api/config")
    # A FILE PUT THERE WHILE THE APP RAN IS NOT UNDONE BY A STALE SESSION.
    _keep = io.open(cfgfile, "rb").read()
    with io.open(cfgfile, "w", encoding="utf-8") as f:
        json.dump({"device": {"id": "restored-backup"}, "ps5_ip": "10.255.0.77"}, f)
    _disk1 = _stamp(cfgfile)
    code, r = jcall(base, "POST", "/api/config", {"integrity": {"verify_before_install": False}})
    ok(code == 200 and r.get("saved") is False and r.get("error") == "config_replaced"
       and r.get("detail") and _stamp(cfgfile) == _disk1,
       "a config.json with another device id is not overwritten: saved:false, config_replaced",
       (r, _stamp(cfgfile), _disk1))
    _why = []
    ok(S.save_config(srv.cfg, why=_why) is False and _why == ["replaced"],
       "...and save_config names why", _why)
    # ...WHATEVER ID IT CARRIES. A restored backup with no device id, or with this session's own, was
    # overwritten by the next save with this session's stale settings: the test is "is this the
    # file this session read or wrote", not "does it carry another id".
    _mine = srv.cfg["device"]["id"]
    for _what, _doc in (
            ("with no device id", {"ps5_ip": "10.255.0.77",
                                   "library": {"local_paths": ["D:\\owner"]}}),
            ("with this session's own device id", {"device": {"id": _mine, "name": _mine},
                                                   "ps5_ip": "10.255.0.77",
                                                   "library": {"local_paths": ["D:\\owner"]}})):
        with io.open(cfgfile, "w", encoding="utf-8") as f:
            json.dump(_doc, f)
        _disk2 = _stamp(cfgfile)
        code, r = jcall(base, "POST", "/api/config", {"integrity": {"verify_before_install": False}})
        _why = []
        ok(code == 200 and r.get("saved") is False and r.get("error") == "config_replaced"
           and _stamp(cfgfile) == _disk2 and S.save_config(srv.cfg, why=_why) is False
           and _why == ["replaced"] and _stamp(cfgfile) == _disk2,
           "a restored config.json %s is not overwritten either: config_replaced" % _what,
           (r, _why))
    with io.open(cfgfile, "wb") as f:
        f.write(_keep)
    code, r = jcall(base, "POST", "/api/config", {"integrity": {"verify_before_install": True}})
    ok(code == 200 and r.get("saved") is True, "...and with this session's own file back, saving works",
       r)
    code, r = jcall(base, "POST", "/api/config", {"integrity": {"verify_before_install": False}})
    code2, r2 = jcall(base, "POST", "/api/config", {"integrity": {"verify_before_install": True}})
    ok(r.get("saved") is True and r2.get("saved") is True
       and json.load(io.open(cfgfile, encoding="utf-8"))["integrity"]["verify_before_install"] is True,
       "...and every save that wrote is this session's file from then on (two in a row)", (r, r2))
    # ...AT THIS PATH. The stamp names the file as well as its bytes: the session's very bytes at
    # another path are not the file it read or wrote.
    _other = os.path.join(WORK, "elsewhere", "config.json")
    os.makedirs(os.path.dirname(_other), exist_ok=True)
    shutil.copyfile(cfgfile, _other)
    _disk3, _here = _stamp(_other), S.CONFIG_PATH
    _why = []
    S.CONFIG_PATH = _other
    try:
        _r3 = S.save_config(srv.cfg, why=_why)
    finally:
        S.CONFIG_PATH = _here
    ok(_r3 is False and _why == ["replaced"] and _stamp(_other) == _disk3
       and _sha(_other) == _sha(cfgfile),
       "a byte-identical config.json at another path is not this session's file: replaced",
       (_r3, _why))
    ok(S.save_config(srv.cfg) is True, "...while the session's own path still saves")
    os.remove(cfgfile)
    code, r = jcall(base, "POST", "/api/config", {"integrity": {"verify_before_install": True}})
    ok(r.get("saved") is True and os.path.isfile(cfgfile),
       "a config.json that has gone is written again - there is nothing there to protect", r)
    # A BODY CANNOT CHANGE WHO THIS PC IS: a blank, missing or foreign device id made every later save
    # of the session answer config_replaced, which was untrue.
    for _body, _ign in (({"device": None}, ["device"]),
                        ({"device": {"id": ""}}, ["device.id"]),
                        ({"device": {"id": "other-pc", "name": " Den PC "}}, ["device.id"])):
        code, r = jcall(base, "POST", "/api/config", _body)
        ok(code == 200 and r.get("saved") is True and r.get("ignored") == _ign
           and srv.cfg["device"]["id"] == _mine
           and json.load(io.open(cfgfile, encoding="utf-8"))["device"]["id"] == _mine,
           "a body %s leaves device.id alone, says so in `ignored`, and still saves" % json.dumps(_body),
           (r, srv.cfg.get("device")))
    ok(srv.cfg["device"].get("name") == "Den PC", "...while the name may change",
       srv.cfg.get("device"))
    code, r = jcall(base, "POST", "/api/config", {"integrity": {"verify_before_install": True}})
    ok(r.get("saved") is True, "...and the next save is not refused as replaced", r)
    # TWO SAVES AT ONCE NEVER REFUSE EACH OTHER. They run on the HTTP handler threads and on the
    # console tracker's; a save that checked between another's os.replace and its new stamp was
    # refused as "replaced" (43 of 600 in a probe), and the page asked for a restart.
    _res, _whys = [], []
    _go = threading.Barrier(2)

    def _saver():
        _go.wait()
        for _i in range(40):
            _w = []
            _res.append(S.save_config(srv.cfg, why=_w))
            _whys.extend(_w)

    _ts = [threading.Thread(target=_saver) for _i in range(2)]
    for _t in _ts:
        _t.start()
    for _t in _ts:
        _t.join(120)
    _raw = io.open(cfgfile, "rb").read()
    try:
        _doc = json.loads(_raw.decode("utf-8"))
    except ValueError:
        _doc = None
    ok(len(_res) == 80 and all(_res) and not _whys,
       "two threads saving at once: all 80 saves written, none refused",
       (len(_res), _res.count(False), sorted(set(_whys))))
    ok(isinstance(_doc, dict) and (_doc.get("device") or {}).get("id") == _mine
       and S._CONFIG_SEEN == (os.path.abspath(cfgfile), hashlib.sha256(_raw).hexdigest()),
       "...the file is whole, and the stamp is the sha256 of its bytes", S._CONFIG_SEEN)
    # THE STAMP IS THE BYTES WRITTEN, NEVER THE FILE READ BACK: one read that failed after a write
    # (a sharing violation) stamped "", and every later save of the session was refused as replaced.
    _cs = S._config_sha
    S._config_sha = lambda path: None
    try:
        _r1 = S.save_config(srv.cfg)
    finally:
        S._config_sha = _cs
    _why = []
    _r2 = S.save_config(srv.cfg, why=_why)
    ok(_r1 is True and _r2 is True and not _why,
       "a save whose file could not be read is still stamped with what it wrote: the next save "
       "is not refused", (_r1, _r2, _why))

    # =========================================================================================
    # 3. POST /api/engine/agent RELAYS autoarm
    # =========================================================================================
    b4 = srv.fleet.bridges["ps4"]
    b4._agent_at, b4._agent_cache = time.time(), {"stale": True}
    del b4.sent[:]
    code, r = jcall(base, "POST", "/api/engine/agent", {"console": "ps4", "autoarm": 0})
    ok(code == 200 and b4.sent == [("/api/engine/agent", {"autoarm": 0})],
       "{\"autoarm\":0} reaches the PS4 as exactly that - nothing else rides along", b4.sent)
    ok(b4._agent_at == 0, "...and the cached agent state is dropped, so the switch reads it back")
    # ...AND DROPPED AGAIN WHEN THE POST RETURNS. The health poll runs during a twenty-second POST
    # and caches the state from before the change; clearing only first left that for five seconds.
    _post0 = b4._shop_post

    def _slow_post(path, body, timeout=20):
        b4._agent_at, b4._agent_cache = time.time(), {"stale": "re-cached mid-POST"}
        return _post0(path, body, timeout)

    b4._shop_post = _slow_post
    try:
        for body in ({"console": "ps4", "autoarm": 1}, {"console": "ps4", "enabled": 0}):
            code, r = jcall(base, "POST", "/api/engine/agent", body)
            ok(code == 200 and b4._agent_at == 0,
               "%r: a state cached while the POST ran is dropped when it returns" % body,
               b4._agent_at)
    finally:
        b4._shop_post = _post0
    del b4.sent[:]
    code, r = jcall(base, "POST", "/api/engine/agent", {"console": "ps4", "autoarm": True,
                                                        "enabled": 0})
    ok(code == 200 and b4.sent == [("/api/engine/agent", {"autoarm": 1})],
       "autoarm wins over enabled in one body, as it does on the console", b4.sent)
    del b4.sent[:]
    code, r = jcall(base, "POST", "/api/engine/agent", {"console": "ps4", "autoarm": "off"})
    ok(code == 400 and not b4.sent, "an autoarm that is not 0 or 1 is refused, not guessed", r)
    code, r = jcall(base, "POST", "/api/engine/agent", {"console": "ps4", "enabled": 1,
                                                        "title": "CUSA00001"})
    ok(code == 200 and b4.sent == [("/api/engine/agent", {"enabled": 1, "title": "CUSA00001"})],
       "the per-game switch is relayed as before", b4.sent)
    del b4.sent[:]
    code, r = jcall(base, "POST", "/api/engine/agent", {"console": "ps4"})
    ok(code == 400 and not b4.sent, "...and a body that says neither is still refused", r)

    # =========================================================================================
    # 4. GET /api/network?scan=0
    # =========================================================================================
    s0 = srv.peers.scans
    code, r = jcall(base, "GET", "/api/network?scan=0")
    ok(code == 200 and "this_pc" in r and srv.peers.scans == s0,
       "?scan=0 answers what is known without sweeping the network", (code, srv.peers.scans))
    code, r = jcall(base, "GET", "/api/network")
    ok(code == 200 and srv.peers.scans == s0 + 1, "...and without it the sweep still starts",
       srv.peers.scans)

    # =========================================================================================
    # 5. STATIC FILES: who may keep what, and what charset a script is
    # =========================================================================================
    for path in ("/assets/payloads-catalog.json", "/assets/manifest.json"):
        if not os.path.isfile(os.path.join(ROOT, "web", path.lstrip("/"))):
            continue
        code, h, _b = call(base, "GET", path)
        ok(code == 200 and h.get("cache-control") == "no-cache" and h.get("etag"),
           "%s revalidates (no-cache, with an ETag)" % path, (code, h.get("cache-control")))
    code, h, _b = call(base, "GET", "/assets/icon.png")
    ok(code == 200 and h.get("cache-control") == "public, max-age=604800",
       "a picture in assets/ keeps its week", (code, h.get("cache-control")))
    code, h, _b = call(base, "GET", "/config.js")
    ok(code == 200 and h.get("content-type") == "application/javascript; charset=utf-8"
       and h.get("cache-control") == "no-cache",
       "a script says it is UTF-8", (code, h.get("content-type")))
    code, h, _b = call(base, "HEAD", "/config.js")
    ok(code == 200 and h.get("content-type") == "application/javascript; charset=utf-8",
       "...on HEAD too", h.get("content-type"))
    ok(S.guess_type("x/app.ico").startswith("image/"), "an icon is a picture")
    lang = os.path.join(ROOT, "web", "lang")
    packs = sorted(f for f in (os.listdir(lang) if os.path.isdir(lang) else [])
                   if f.endswith(".js") and os.path.getsize(os.path.join(lang, f)) > 1024)
    if packs:
        code, h, body = call(base, "GET", "/lang/" + packs[0], headers={"Accept-Encoding": "gzip"})
        ok(code == 200 and h.get("content-encoding") == "gzip"
           and h.get("cache-control") == "no-cache"
           and h.get("content-type") == "application/javascript; charset=utf-8"
           and gzip.decompress(body) == io.open(os.path.join(lang, packs[0]), "rb").read(),
           "a language pack is served gzipped, revalidated and as UTF-8", (code, h))

    # =========================================================================================
    # 6. THE CONNECTION CHECK: silence is information, a failed fetch is evidence
    # =========================================================================================
    now = time.time()
    reg = {"ok": True, "n": 942, "told": "10.0.0.76"}
    lvl, txt, det, fix = S.connect_back_line("PS4 (10.0.0.86)", reg, 0, 0, now, 8710, fw={})
    ok(lvl == "info" and "knows where this PC is" in txt and "942" in det and fix,
       "told 942 times and never asked anything is information, not a firewall alarm",
       (lvl, txt))
    lvl, txt, det, fix = S.connect_back_line("PS4 (10.0.0.86)", reg, now - 30, 0, now, 8710, fw={})
    ok(lvl == "ok", "a console that asked this PC something lately reaches it", (lvl, txt))
    lvl, txt, det, fix = S.connect_back_line("PS5 (10.0.0.99)", reg, now - 60, now - 10, now, 8710,
                                             fw={})
    ok(lvl == "bad" and "could not fetch a file from this PC" in txt and "8710" in fix,
       "a console that was asked to fetch from this PC and could not IS a closed road",
       (lvl, txt, fix))
    lvl, txt, det, fix = S.connect_back_line("PS5 (10.0.0.99)", reg, now - 5, now - 60, now, 8710,
                                             fw={})
    ok(lvl == "ok", "...unless it has reached this PC since", (lvl, txt))
    lvl, txt, det, fix = S.connect_back_line("PS5 (10.0.0.99)", {}, 0, 0, now, 8710, fw={})
    ok(lvl == "info" and "has not asked" in txt, "a console never told anything yet is info")
    _src = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    # (4.0.4: by evidence - the URL is this PC's and no request from the console came in between - in
    # road_closed_said, which the spawn verdict asks; tools/test_wifi_diag.py runs it)
    ok("_FETCH_FAILED_FROM[bridge.ip] = time.time()" in _src
       and "said = road_closed_said(self, url, handed_at)" in _src,
       "the evidence is recorded where the console could not come to this PC for the file")

    # =========================================================================================
    # 7. A PACKAGE ALREADY ON THE CONSOLE: the same checks as a file on this PC
    # =========================================================================================
    free = {"bytes": 100 << 30}
    asked = []
    for cid, b in srv.fleet.bridges.items():
        b._shop = (lambda path, timeout=8, _f=free:
                   {"ps5": [{"id": "int", "label": "Internal", "detected": True,
                             "free": _f["bytes"]}]} if path == "/api/devices" else {})

        def _ai(kind, tid, version="", content_id="", pkg_bytes=0, _b=b):
            asked.append((kind, tid))
            if tid == "CUSA00001" and kind == "base":
                return "Tester is already installed on %s" % _b.name
            return ""

        b.already_installed = _ai
        b.installed_titles = lambda force=False: ["CUSA00001"]
        b.console_apps = lambda force=False: []
    key = "local:/data/pkg-mutant-shop/homebrews/test.pkg"
    njobs = len(srv.queue.tasks)

    code, r = jcall(base, "POST", "/api/install", {"install_key": key, "console": "ps4",
                                                   "title_id": "PPSA01234", "dry_run": True})
    ok(code == 400 and r.get("ok") is False and "PS5 game" in str(r.get("error")),
       "a PS5 package already on a PS4 is refused before anything happens", (code, r))
    code, r = jcall(base, "POST", "/api/install", {
        "install_key": key, "console": "ps4", "dry_run": True,
        "content_id": "EP0001-PPSA01234_00-ABCDEFGHIJKLMNOP"})
    ok(code == 400 and "PS5 game" in str(r.get("error")),
       "...also when the page sent only its content id", (code, r))
    code, r = jcall(base, "POST", "/api/install", {"install_key": key, "console": "ps4",
                                                   "title_id": "CUSA00001", "kind": "base",
                                                   "dry_run": True})
    ok(code == 200 and r.get("skipped") is True and r.get("reason") == "already_installed"
       and r.get("dry_run") is True,
       "a game that is already installed is answered as such, in the dry run", (code, r))
    code, r = jcall(base, "POST", "/api/install", {"install_key": key, "console": "ps4",
                                                   "title_id": "CUSA00002", "kind": "base",
                                                   "size": 500 << 30, "dry_run": True})
    ok(code == 409 and r.get("error") == "no_space",
       "a package bigger than any drive with room is refused as no_space", (code, r))
    code, r = jcall(base, "POST", "/api/install", {"install_key": key, "console": "ps4",
                                                   "title_id": "CUSA00003", "kind": "update",
                                                   "version": "01.05", "dry_run": True})
    ok(code == 409 and r.get("error") == "base_not_installed" and r.get("console") == "ps4",
       "an update whose game is not on that console is refused", (code, r))
    code, r = jcall(base, "POST", "/api/install", {"install_key": key, "console": "ps4",
                                                   "title_id": "CUSA00001", "kind": "update",
                                                   "version": "01.05", "dry_run": True})
    ok(code == 200 and r.get("dry_run") is True and r.get("lane") == "console-local"
       and r.get("consoles") == ["ps4"],
       "...and one whose game IS there passes", (code, r))
    code, r = jcall(base, "POST", "/api/install", {"install_key": key, "console": "ps4",
                                                   "title_id": "cusa00004", "kind": "base",
                                                   "size": 1 << 30, "name": "Tester",
                                                   "dry_run": True})
    ok(code == 200 and r.get("dry_run") is True and r.get("lane") == "console-local"
       and r.get("title_id") == "CUSA00004" and r.get("kind") == "base",
       "a package that can go gets the verdict and its lane", (code, r))
    ok(len(srv.queue.tasks) == njobs, "...and nothing at all was queued by any dry run",
       len(srv.queue.tasks))
    del asked[:]
    code, r = jcall(base, "POST", "/api/install", {"install_key": "PS4/Tester.pkg",
                                                   "console": "ps4", "title_id": "CUSA00001",
                                                   "dry_run": True})
    ok(code == 200 and r.get("dry_run") is True and "lane" not in r and not asked,
       "a dry run of a file on this PC answers the targeting alone, as before", (code, r, asked))
    code, r = jcall(base, "POST", "/api/install", {"install_key": key, "console": "ps4",
                                                   "title_id": "CUSA00004", "kind": "base",
                                                   "size": 1 << 30, "name": "Tester",
                                                   "mode": "queued"})
    held = [t for t in srv.queue.tasks.values() if t.get("lane") == "console-local"]
    ok(code == 200 and r.get("lane") == "console-local" and len(held) == 1
       and held[0].get("state") == "held" and held[0].get("title_id") == "CUSA00004"
       and held[0].get("kind") == "base",
       "without dry_run the same request is queued (held here), carrying what the page said",
       (code, r, [(t.get("state"), t.get("title_id")) for t in held]))
    for t in held:
        srv.queue.cancel(t["id"])

    push_checks()


# --------------------------------------------------------------------------- #
# a console on 127.0.0.1 that answers /api/health, /api/fs/check and /api/fs/write
# --------------------------------------------------------------------------- #
class FakeConsole(object):
    """What one of our ELFs would answer, set per case: its version, what /api/fs/check says and
    what the write does. `seen` is every request it got, in order; `marks` the same requests with
    the X-PMS-Request header each carried (None: not sent), and `all_marks` every one of them since
    it started (never cleared). `cut` POSTs are cut off before `write` applies - the way a newer
    marked send of the same file shuts this one down; `bodies` is the sha256 of each body read whole."""

    def __init__(self):
        self.version, self.check, self.write = "3.99.4", "ok", "take"
        self.seen = []
        self.marks = []
        self.all_marks = []
        self.cut = 0
        self.bodies = []
        fc = self
        from http.server import BaseHTTPRequestHandler

        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.0"

            def log_message(self, *a):
                pass

            def _send(self, code, doc):
                raw = json.dumps(doc).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self):
                p = self.path.split("?", 1)[0]
                fc.seen.append(("GET", p))
                fc.marks.append(("GET", p, self.headers.get("X-PMS-Request")))
                fc.all_marks.append(fc.marks[-1])
                if p == "/api/health":
                    return self._send(200, {"ok": True, "on_console": True, "version": fc.version})
                if p == "/api/fs/check":
                    # A list is one answer per check, in order; its last answer then stays.
                    if isinstance(fc.check, list):
                        mode = fc.check.pop(0) if len(fc.check) > 1 else fc.check[0]
                    else:
                        mode = fc.check
                    if mode == "ok":
                        return self._send(200, {"ok": True, "path": "/x", "free": 1 << 40,
                                                "need": 1 << 21, "have": -1})
                    if mode == "no_space":
                        return self._send(507, {"ok": False, "error": "no_space", "need": 300 << 20,
                                                "free": 5 << 20,
                                                "detail": "Not enough room on that drive - this "
                                                          "needs 300 MB and it has 5 MB free."})
                    if mode == "unmounted":
                        return self._send(409, {"ok": False, "error": "drive_not_mounted"})
                    if mode == "busy":
                        return self._send(409, {"ok": False, "error": "busy"})
                    if mode == "empty":
                        return self._send(200, {})
                    # A build without the route: a PS4 before 3.99.4 answers every file operation
                    # it lacks with 200 and this; the PS5's own words for it are "unknown fs op".
                    if mode == "unknown-ps4":
                        return self._send(200, {"ok": False, "error": "unknown file operation"})
                    if mode == "unknown-ps5":
                        return self._send(404, {"ok": False, "error": "unknown fs op"})
                    if mode == "unknown-ps5-200":
                        return self._send(200, {"ok": False, "error": "unknown fs op"})
                    if mode == "e500":
                        return self._send(500, {"ok": False, "error": "something else"})
                if p == "/api/fs/list":
                    return self._send(200, {"ok": True, "entries": []})
                return self._send(404, {"ok": False, "error": "not found"})

            def do_POST(self):
                p = self.path.split("?", 1)[0]
                fc.seen.append(("POST", p))
                fc.marks.append(("POST", p, self.headers.get("X-PMS-Request")))
                fc.all_marks.append(fc.marks[-1])
                cut = fc.cut > 0
                if cut:
                    fc.cut -= 1
                if fc.write == "reset" or cut:
                    # The way a console refuses while the body is still arriving: it closes on
                    # unread bytes, which reaches the sender as a connection reset.
                    import socket as _so
                    import struct as _st
                    self.connection.setsockopt(_so.SOL_SOCKET, _so.SO_LINGER, _st.pack("ii", 1, 0))
                    self.close_connection = True
                    self.connection.close()
                    return
                n = int(self.headers.get("Content-Length") or 0)
                _h = hashlib.sha256()
                while n > 0:
                    got = self.rfile.read(min(n, 1 << 16))
                    if not got:
                        break
                    _h.update(got)
                    n -= len(got)
                if n == 0:
                    fc.bodies.append(_h.hexdigest())
                if fc.write == "unmounted":
                    return self._send(409, {"ok": False, "error": "drive_not_mounted",
                                            "detail": "That drive is not connected. Plug it in, "
                                                      "or choose another drive."})
                # THE WRITE'S OWN FAILURES, after the body arrived - exactly as each ELF words them.
                if fc.write == "short":
                    return self._send(500, {"ok": False, "error": "short write", "written": 0,
                                            "expected": 1, "kept": False, "have": -1})
                if fc.write == "rename":
                    return self._send(500, {"ok": False, "error": "rename failed"})
                if fc.write == "nolen":
                    return self._send(411, {"ok": False, "error": "content-length required"})
                if fc.write == "e500":
                    return self._send(500, {"ok": False, "error": "something else"})
                if fc.write == "ps4fail":
                    return self._send(500, {"ok": False, "error": "write_failed",
                                            "detail": "The console could not write the file - "
                                                      "the drive may be full or read-only."})
                return self._send(200, {"ok": True, "path": "/x", "size": 1})

            def finish(self):
                try:
                    BaseHTTPRequestHandler.finish(self)
                except Exception:
                    pass

        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.srv.daemon_threads = True
        self.srv.handle_error = lambda *a: None
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.port = self.srv.server_address[1]


def push_checks():
    # =========================================================================================
    # 8. A WRITE THE CONSOLE WOULD REFUSE IS ASKED ABOUT BEFORE IT IS SENT
    # =========================================================================================
    fc = FakeConsole()
    try:
        cfg = {"console": {"shop_port": fc.port}}
        b = S.Ps5Bridge({"id": "t", "name": "Test", "ip": "127.0.0.1", "platform": "ps5"}, cfg)
        ftp_tries = []

        def _no_ftp(timeout=6):
            ftp_tries.append(timeout)
            raise IOError("no FTP here")

        b._ftp = _no_ftp
        # Payload Manager answers "the layout before 0.6.0" - the send lanes ask it where a payload
        # goes, and the real one would be asked on this machine's own port.
        b._pldmgr = types.SimpleNamespace(layout=lambda: 1, listing=lambda: {},
                                          load=lambda *a, **k: True)
        big = b"\0" * (S.Ps5Bridge.FS_CHECK_MIN + 4096)

        def case(version, check, write, data=big, size=None, cut=0):
            fc.version, fc.check, fc.write, fc.cut = version, check, write, cut
            del fc.seen[:]
            del fc.bodies[:]
            del ftp_tries[:]
            b._shop_ver, b._shop_ver_at, b._shop_ver_try = "", 0.0, 0.0
            b._fs_ok, b._fs_ok_at = None, 0.0
            return b.fs_write("/mnt/usb0/homebrew/x.zip", data, timeout=20, size=size)

        wrote = ("POST", "/api/fs/write")
        r = case("3.99.4", "no_space", "take")
        ok(isinstance(r, S.FsRefusal) and not r and r.error == "no_space"
           and r.detail.startswith("Not enough room on that drive"),
           "a 3.99.4 console's refusal comes back as its own sentence", r)
        ok(wrote not in fc.seen and not ftp_tries,
           "...before a byte was sent, and never retried over FTP", (fc.seen, ftp_tries))
        ok(b._fs_ok is True, "...and the console's file API is not marked dead - it answered",
           b._fs_ok)
        r = case("3.99.4", "unmounted", "take")
        ok(not r and "not connected" in getattr(r, "detail", ""),
           "a refusal with no sentence of its own gets one that says what to do", r)
        r = case("3.99.4", "ok", "take")
        ok(r is True and fc.seen.index(("GET", "/api/fs/check")) < fc.seen.index(wrote),
           "a check that passes is followed by the write", fc.seen)
        r = case("3.99.3", "no_space", "take")
        ok(r is True and ("GET", "/api/fs/check") not in fc.seen,
           "an older console is not asked - it is pushed exactly as before", fc.seen)
        for chk in ("404", "empty", "busy", "unknown-ps4", "unknown-ps5", "unknown-ps5-200"):
            r = case("3.99.4", chk, "take")
            ok(r is True and wrote in fc.seen,
               "a console whose check answers %s is pushed as before" % chk, (r, fc.seen))
        # A CHECK SENDS NOTHING, so any refusal it gives may say so; the write's own failures,
        # after the body went across, may not.
        r = case("3.99.4", "e500", "take")
        ok(not r and wrote not in fc.seen and "nothing was sent" in getattr(r, "detail", ""),
           "a refusal from the check alone says nothing was sent - it is true there", r)
        for wmode in ("short", "rename", "nolen", "e500"):
            r = case("3.99.4", "404", wmode)
            ok(isinstance(r, S.FsRefusal) and wrote in fc.seen and not ftp_tries
               and "could not finish writing this file" in r.detail
               and "nothing was sent" not in r.detail,
               "the write's own failure (%s) says it could not finish, never 'nothing was sent'"
               % wmode, (r, ftp_tries))
        r = case("3.99.4", "404", "ps4fail")
        ok(not r and r.detail.startswith("The console could not write the file"),
           "...and a console that words its failure is quoted", r)
        for code in ("short write", "rename failed", "write_failed", "content-length required"):
            ok("nothing was sent" not in S.fs_refusal_sentence({"error": code}),
               "'%s' never says nothing was sent, even from a check" % code)
        for code in ("path_not_allowed", "drive_not_mounted", "bad_size", "too_large"):
            ok("nothing was sent" in S.fs_refusal_sentence({"error": code}, 500, sent=True),
               "'%s' is a guard's refusal, answered before the body: nothing was sent" % code)
        _tl = S.fs_refusal_sentence({"error": "too_large"})
        ok("Send it again" in _tl, "too_large says what to do", _tl)
        r = case("3.99.4", "no_space", "take", data=b"note")
        ok(r is True and ("GET", "/api/fs/check") not in fc.seen,
           "a small write is not asked about first", fc.seen)
        # CUT OFF AFTER A CHECK THAT PASSED: SUPERSEDED OR BROKEN. From 3.99.4 a newer marked send of
        # the same file shuts this one down; FTP then wrote the very .part that send holds, and the
        # file API was marked dead while it was answering.
        _whole = hashlib.sha256(big).hexdigest()
        _chk = ("GET", "/api/fs/check")
        r = case("3.99.4", "ok", "take", cut=1)
        ok(r is True and not ftp_tries and b._fs_ok is True and fc.seen.count(wrote) == 2
           and fc.seen.count(_chk) == 2 and fc.bodies == [_whole],
           "a send cut off after a passed check goes once more over HTTP, whole - never FTP, and "
           "the file API is not marked dead", (r, ftp_tries, b._fs_ok, fc.seen, len(fc.bodies)))
        # ...AND CUT OFF EVERY TIME (4.0.4, Wi-Fi: a link that keeps dropping): it goes again after each
        # of four waits - asked about first each time - and then says the connection kept dropping
        # (FsDropped), still never FTP while the console answers. (The waits are zero here.)
        _waits = S.Ps5Bridge.FS_REDO_WAITS
        S.Ps5Bridge.FS_REDO_WAITS = (0, 0, 0, 0)
        try:
            r = case("3.99.4", "ok", "reset")
            ok(isinstance(r, S.FsDropped) and not r and not isinstance(r, S.FsRefusal)
               and fc.seen.count(wrote) == 5 and fc.seen.count(_chk) == 5 and not ftp_tries
               and b._fs_ok is True,
               "...and cut off every time, it goes again four times, asked about first each time - "
               "then says the connection kept dropping, never FTP", (r, fc.seen, ftp_tries, b._fs_ok))
            # ...EVEN WHEN A LATER CHECK ANSWERED "busy" (a broken try still leaving): that is no
            # refusal of the file, and no dead file API.
            r = case("3.99.4", ["ok", "busy"], "reset")
            ok(isinstance(r, S.FsDropped) and fc.seen.count(wrote) == 5 and fc.seen.count(_chk) == 5
               and not ftp_tries and b._fs_ok is True,
               "...also when a later check answered busy", (r, fc.seen, ftp_tries, b._fs_ok))
        finally:
            S.Ps5Bridge.FS_REDO_WAITS = _waits
        # A FILE GOES AGAIN FROM WHERE ITS BODY STARTED - the queue's progress reader too, whose
        # count goes back with it.
        _cutf = os.path.join(WORK, "cut.bin")
        with io.open(_cutf, "wb") as f:
            f.write(big)
        for _skip, _wrap in ((0, False), (4096, False), (0, True)):
            with io.open(_cutf, "rb") as fh:
                fh.seek(_skip)
                body = S._ProgressReader(fh, lambda _n, _t: None) if _wrap else fh
                r = case("3.99.4", "ok", "take", data=body, size=len(big) - _skip, cut=1)
            ok(r is True and not ftp_tries and fc.bodies == [hashlib.sha256(big[_skip:]).hexdigest()]
               and (not _wrap or body.total == len(big)),
               "a %s from byte %d, cut off once, is sent again whole from that byte"
               % ("progress-read file" if _wrap else "file", _skip),
               (r, ftp_tries, len(fc.bodies), getattr(body, "total", None)))
        r = case("3.99.3", "ok", "reset")
        ok(r is False and not isinstance(r, S.FsRefusal) and ftp_tries and b._fs_ok is False
           and fc.seen.count(wrote) == 1 and _chk not in fc.seen,
           "a reset with no check before it (an older console) is a broken link, handled as before "
           "(FTP next)", (r, ftp_tries, b._fs_ok, fc.seen))
        r = case("3.99.4", "404", "unmounted")
        ok(not r and "not connected" in getattr(r, "detail", "") and not ftp_tries,
           "a refusal the write itself answers carries the console's sentence too", (r, ftp_tries))

        # THE MARK THAT MAY CUT A STALE UPLOAD OF THE SAME FILE OFF goes with the check and the write
        # to a console on 3.99.4 or newer - this PC's retry after a dropped link otherwise meets its
        # own dead try - and never to an older build, which does not know it.
        def marks(method, path):
            return [m for (mm, pp, m) in fc.marks if mm == method and pp == path]

        del fc.marks[:]
        r = case("3.99.4", "ok", "take")
        ok(r is True and marks("GET", "/api/fs/check") == ["1"]
           and marks("POST", "/api/fs/write") == ["1"],
           "a 3.99.4 console's check and write both carry X-PMS-Request: 1", fc.marks)
        del fc.marks[:]
        r = case("3.99.10", "no_space", "take", data=b"note")
        ok(r is True and marks("POST", "/api/fs/write") == ["1"],
           "...a newer console's write too, a small one that is not asked about first included",
           fc.marks)
        for _ver, _what in (("3.99.3", "an older console"),
                            ("", "a console whose build cannot be told")):
            del fc.marks[:]
            r = case(_ver, "ok", "take")
            ok(r is True and marks("POST", "/api/fs/write") == [None]
               and not marks("GET", "/api/fs/check"),
               "%s never gets the mark" % _what, fc.marks)
            del fc.marks[:]
            b._shop_ver, b._shop_ver_at, b._shop_ver_try = "", 0.0, 0.0
            b.fs_check("/mnt/usb0/homebrew/x.zip", 5)
            ok(marks("GET", "/api/fs/check") == [None],
               "...not even on a check asked of it directly", fc.marks)
        # OVER EVERY REQUEST SINCE THE FAKE STARTED, not the last case's (all of them unmarked).
        _carried = [m for (_m, _p, m) in fc.all_marks if m is not None]
        ok(_carried and all(m == "1" for m in _carried),
           "the mark, when sent, is exactly \"1\"", (len(_carried), sorted(set(_carried))))

        # THE SENTENCE REACHES THE PERSON: the homebrew copy lane says what the console said.
        tmp = os.path.join(WORK, "big.pkg")
        with io.open(tmp, "wb") as f:
            f.write(big)
        _lp = S.payload_engine.local_path
        S.payload_engine.local_path = lambda cfg, item: tmp
        try:
            fc.version, fc.check, fc.write = "3.99.4", "no_space", "take"
            b._shop_ver, b._shop_ver_at, b._shop_ver_try = "", 0.0, 0.0
            b._fs_ok, b._fs_ok_at = None, 0.0
            okk, msg = S.payload_engine.seed_homebrew(b, {}, {"file": "big.pkg", "size": 1})
        finally:
            S.payload_engine.local_path = _lp
        ok(okk is False and msg.startswith("Not enough room on that drive"),
           "a copy the console refused tells the person why, in the console's words", msg)

        # ...AND SO DOES EVERY OTHER LANE THAT WRITES TO A CONSOLE. Each is driven against the fake
        # console as it is: a megabyte or more is asked about first and refused for room; a small
        # file is refused by the write itself, for an unplugged drive.
        room = "Not enough room on that drive"
        gone = "That drive is not connected"
        exdir = os.path.join(WORK, "extras-PCSX2")
        os.makedirs(exdir, exist_ok=True)
        with io.open(os.path.join(exdir, "big.bin"), "wb") as f:
            f.write(big)
        PE = S.payload_engine
        _saved = (PE.local_path, PE.extras_for, PE.helper_files)
        PE.local_path = lambda cfg, item: tmp
        PE.extras_for = lambda cfg, item: [{"name": "PCSX2", "local": exdir, "dest": "/data/PCSX2",
                                            "files": 1, "size": len(big)}]
        PE.helper_files = lambda cfg, item: [{"name": "helper.elf", "local": tmp,
                                              "size": len(big)}]

        def lane(check, write, fn):
            fc.version, fc.check, fc.write = "3.99.4", check, write
            b._shop_ver, b._shop_ver_at, b._shop_ver_try = "", 0.0, 0.0
            b._fs_ok, b._fs_ok_at = None, 0.0
            del ftp_tries[:]
            return fn()

        try:
            for name, check, write, want, fn in (
                    ("send_ps5", "no_space", "take", room, lambda: PE.send_ps5(
                        b, {}, {"kind": "payload", "platform": "PS5", "file": "big.elf",
                                "title": "Big"})),
                    ("install_ours", "no_space", "take", room, lambda: PE.install_ours(
                        b, {}, {"kind": "payload", "platform": "PS5", "ours": True,
                                "file": "PKG-MUTANT-SHOP.elf"}, src=tmp)),
                    ("send_placed", "no_space", "take", room, lambda: PE.send_placed(
                        b, {}, {"title": "Y2JB", "file": "y2jb_update.zip",
                                "place": "/data/y2jb_update.zip"})),
                    ("send_extras", "no_space", "take", room, lambda: PE.send_extras(
                        b, {}, {"title": "PS5SX2", "path": "x/PS5SX2"})[:2]),
                    ("send_helpers", "no_space", "take", room, lambda: PE.send_helpers(
                        b, {}, {"platform": "PS5", "title": "Vita3K"})[:2]),
                    ("send_data_files", "404", "unmounted", gone, lambda: PE.send_data_files(
                        b, {}, {"title": "FPKGi", "data_files": {"GAMES.json": {
                            "dest": "/data/FPKGi/GAMES.json", "create": '{"DATA":{}}'}}})[:2]),
                    ("ensure_console_lines", "404", "unmounted", gone,
                     lambda: PE.ensure_console_lines(
                         b, {"title": "Vita3K",
                             "console_lines": {"/data/whitelist.txt": ["PPSA99300"]}})[:2])):
                okk, msg = lane(check, write, fn)
                ok(okk is False and want in (msg or "") and not ftp_tries,
                   "%s tells the person what the console said" % name, (okk, msg, ftp_tries))

            # SOME HELPERS IN, SOME REFUSED: the partly-failed sentence carries the console's
            # reason too, and says it once however many helpers it stopped. A small helper is
            # written without being asked about; the two big ones are asked and refused for room.
            small = os.path.join(WORK, "small-helper.elf")
            with io.open(small, "wb") as f:
                f.write(b"\x7fELF" + b"\0" * 60)
            PE.helper_files = lambda cfg, item: [
                {"name": "small.elf", "local": small, "size": 64},
                {"name": "big1.elf", "local": tmp, "size": len(big)},
                {"name": "big2.elf", "local": tmp, "size": len(big)}]
            okk, msg, nsent = lane("no_space", "take", lambda: PE.send_helpers(
                b, {}, {"platform": "PS5", "title": "Vita3K"}))
            ok(okk is False and nsent == 1 and "small.elf is in Payload Manager" in msg
               and "big1.elf, big2.elf could not be copied" in msg
               and msg.count(room) == 1 and not ftp_tries,
               "send_helpers, partly refused: what went in, what did not, and the console's "
               "reason exactly once", (okk, msg, nsent, ftp_tries))
        finally:
            PE.local_path, PE.extras_for, PE.helper_files = _saved
        # A FILE THE CONSOLE COULD NOT CREATE was refused before a byte was kept - its own sentence,
        # even from the write (sent, 500): never the "could not finish writing" one.
        _cc = S.fs_refusal_sentence({"error": "cannot create file"}, 500, sent=True)
        ok("could not create this file" in _cc and "nothing was written" in _cc
           and "could not finish writing" not in _cc,
           "'cannot create file' says the file could not be created", _cc)

        # ...AND SO DOES A BACKUP PUSHED BY THE INSTALL QUEUE - the row's message is the console's
        # sentence, not "the upload stopped", which would send someone looking at the network.
        said = S.FsRefusal("drive_not_mounted", "That drive is not connected. Plug it in, or "
                                                "choose another drive.", 409)
        fb = types.SimpleNamespace(name="PS5", ip="10.255.0.5", fs_mkdir=lambda *a, **k: True,
                                   fs_write=lambda *a, **k: said,
                                   ensure_register_path=lambda: "ok")
        q = S.Queue(types.SimpleNamespace(bridge=lambda cid: fb), {}, S.coerce_config(
            dict(json.loads(json.dumps(S.DEFAULT_CONFIG)), device={"id": "t", "name": "t"})))
        t = {"id": "push-1", "console": "ps5", "local_path": tmp, "dest": "/mnt/usb0/homebrew",
             "cancel": False, "lane": "push", "state": "transferring"}
        q._run_mount(t)
        ok(t.get("state") == "error" and t.get("msg") == said.detail
           and t.get("fail_reason") == "console_refused",
           "a backup push the console refused reports the console's sentence as the row's message",
           {k: t.get(k) for k in ("state", "msg", "fail_reason")})
    finally:
        fc.srv.shutdown()


if __name__ == "__main__":
    sys.exit(main())
