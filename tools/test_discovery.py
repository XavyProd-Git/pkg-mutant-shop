# -*- coding: utf-8 -*-
# PERTURBED: pldmgr_identity marks its two GETs with X-PLDMGR-Request -> A2: Payload Manager was asked /version and /list_payloads only, unmarked, and nothing was POSTed
# PERTURBED: any JSON on 8084 is Payload Manager (its document's shape not checked) -> A3: other JSON on 8084 is no console
# PERTURBED: Sony's discovery takes any system-version (the shipped list ignored) -> B2: system-version: 08050001 is no firmware, 15000001 is 15.00, 14410001 is none, garbage is none, A4: a PS5 named only by its FTP server and Sony's discovery is found as state ftp, and 08.05 is no firmware
# PERTURBED: Sony's discovery drops a firmware newer than its list -> B2: system-version: 08050001 is no firmware, 15000001 is 15.00, 14410001 is none, garbage is none, D6: a firmware above PS5_FW_SUPPORTED is refused in words, and nothing is sent
# PERTURBED: Sony's discovery asked from any local port (9303-9319 not bound) -> A1: its firmware is Sony's discovery's - 14.42, fw_from sony, its name and host id, A16: Sony's discovery was asked from a local port in 9303-9319, of the hosts the sweep found only, on port 9302
# PERTURBED: the first phase back to 0.35 s a port -> A11: a 0.5 s handshake is found with the default time per port
# PERTURBED: the first phase's threads waited for a fixed 3 s -> A12: the first phase waits as long as its slowest host can take (a 3.9 s host at 1.0 s a port)
# PERTURBED: a loader port from the config is swept (DISCOVERY_NEVER_PORTS not applied) -> A10: no look opens 744, 9020, 9021 or 9090 - not even when the config names 9090 as the FTP port
# PERTURBED: no pms.log line for a look -> A13: one pms.log line per look, naming the network and what each console said
# PERTURBED: a PS5 found by its Payload Manager comes back with 4.0.1's empty platform -> A1: a PS5 with Payload Manager and no shop is found - platform ps5, state pldmgr, not confirmed, Payload Manager 0.6.6
# PERTURBED: a found shop's own firmware never read -> A7: a console our shop answers on - confirmed, shop, state shop, its version and firmware (fw_from shop)
# PERTURBED: _identifies_as_console does not pass on the shop's version and firmware -> A7: a console our shop answers on - confirmed, shop, state shop, its version and firmware (fw_from shop)
# PERTURBED: a host whose shop says it is a PC is kept -> A9: a host whose shop says it is a PC is dropped, even with Payload Manager's answers on 8084
# PERTURBED: Start it there loads as a GET -> D1: Start it there: manage:check, the upload (mode replace for the slot there, octet-stream, every byte), the load, then the shop answers, D2: every request that changes something is a POST with X-PLDMGR-Request, and no state change went as a GET
# PERTURBED: Payload Manager's own header dropped from the start lane -> D1: Start it there: manage:check, the upload (mode replace for the slot there, octet-stream, every byte), the load, then the shop answers
# PERTURBED: Start it there loads a predicted path -> D3: the load is of the path Payload Manager lists after the upload, never a predicted one (mode new)
# PERTURBED: Start it there does not ask whether the address is Payload Manager -> D4: an address that is not Payload Manager is refused, and nothing is POSTed to it
# PERTURBED: Start it there sends to a firmware above PS5_FW_SUPPORTED -> D6: a firmware above PS5_FW_SUPPORTED is refused in words, and nothing is sent
# PERTURBED: two starts at once for one address -> D7: one start at a time per address
# PERTURBED: started when Payload Manager took the bytes (no wait for the shop) -> D8: a shop that never answers is did_not_start, within the wait, D11: a different build answering is said - not started
# PERTURBED: any version answering counts as started -> D11: a different build answering is said - not started
# PERTURBED: a non-loopback address taken in test mode -> D5: in test mode a non-loopback address is refused before anything is asked
# PERTURBED: a public address taken -> D5: a public address is refused before anything is asked
# PERTURBED: the route takes a POST without X-PMS-Request -> G1: an unmarked POST is refused and starts nothing
# PERTURBED: the route takes a page that hides where it is from, and a cross-site request -> G2: a page that hides where it is from (Referer null) is refused, G3: a cross-site request with no Origin of this network is refused
# PERTURBED: a different console id at an entry's address taken over again (4.0.1) -> E2: a different console id at an entry's address is a console of its own - the entry keeps its id and firmware
# PERTURBED: the fallback moves an entry onto a console that names another id (4.0.1) -> E1: two PS5s - the first PS5's entry keeps its address, id and firmware while the second answers (no move, no firmware line)
# PERTURBED: a firmware line for an id learned in the same pass -> E3: no firmware line for an id learned in the same pass
# PERTURBED: "newer SDK" for a firmware this build runs on -> E3: no "newer SDK" for a firmware this build runs on; kept above it
# PERTURBED: an address set by hand keeps the old console's id and firmware -> E4: an address set by hand forgets the console id and firmware; the same address keeps them
# PERTURBED: the tracker's own entry kept beside the person's -> E5: the tracker's own entry goes when the person's entry learns the same console (one entry per console)
# PERTURBED: (page) a PS5 found without our shop is a bare chip again -> F1: a PS5 found by Payload Manager is one line - address, not running, firmware - with Start it there and Use this address
# PERTURBED: (page) the line over the cards blank after a look -> F5: the line over the cards is never blank after a look - found n, or none found in the new words
# PERTURBED: (page) Start it there offered for a firmware this version cannot run on -> F2: a firmware newer than this version supports: the words say so, no Start it there
# PERTURBED: (page) Start it there sent without X-PMS-Request -> F8: Start it there posts /api/console/start-shop with X-PMS-Request and the address, and holds both buttons while it runs
# PERTURBED: (page) Use this address offered for the address already set -> F4: no Use this address for the address already set
# PERTURBED: (page) the buttons pressable while a start runs -> F8: Start it there posts /api/console/start-shop with X-PMS-Request and the address, and holds both buttons while it runs
# PERTURBED: (page) an answer said by the PC's English, its key ignored -> F9: a refusal is said by its key, in the reader's language, not by the PC's English
# PERTURBED: (de) the caption names Start it there by another word -> I2: in every language the caption and the sentences name Start it there and Use this address as the buttons do
# PERTURBED: pldmgr_identity takes /version as text only (a JSON object's version refused) -> C3: /version as a JSON object's "version" is read, as our PS5 build reads it (a list from before 0.6)
# PERTURBED: Payload Manager's own self id ignored when /version is of neither shape -> C4: Payload Manager's own self id names it whatever /version says - its version is then the list's
# PERTURBED: an etaHEN greeting does not name a PS5 -> A18: an FTP server that names etaHEN is a PS5 (state ftp) - by its name alone, without Sony's discovery
# PERTURBED: ftpsrv's greeting alone names a PS5 (Sony's discovery not needed) -> A18: ftpsrv's greeting names a PS5 only beside Sony's discovery - alone it is no console
# PERTURBED: a shop port that took the connect without an answer is said not to run -> A19: a shop port that took the connect and never answered is state shop, not confirmed - never said not to run
# PERTURBED: the greeting not asked of a host whose 8084 is something else (4.0.1's gate) -> A20: a router's page on 8084 beside GoldHEN's FTP greeting is a jailbroken PS4 - the greeting is asked
# PERTURBED: discovery.connect_timeout not held to 0.2-3 s -> A21: discovery.connect_timeout is held to 0.2-3 s, and one that is not a number is the default
# PERTURBED: the PS4 build may be sent as the PS5 one -> D15: the PS4 build is never sent as the PS5 one (it shares the name) - said as no build, nothing is sent
# PERTURBED: no FTP lane for a Payload Manager without /manage:upload -> D10: a Payload Manager with no upload route gets the FTP lane, for that address and that file
# PERTURBED: a legacy address key moved twice in one pass (keys_moved) -> E2: ...and two consoles that swapped addresses are put right by their ids without a sweep
# PERTURBED: a PS4 entry never moves onto a console that names another id (the PS5 rule on every platform) -> E7: a PS4 that moved and re-created its id is followed, as in 4.0.1 - the entry moves and takes the new id, the PS4 address follows, no second PS4
# PERTURBED: a PS4 whose address answers with a new id is another console (the PS5 rule on every platform) -> E8: a PS4 whose address answers with a new id takes it, in 4.0.1's words - one PS4 entry, no firmware line, E9: the background tracker looks (a pass that may sweep) for a PS5 entry whose address answers with another console's id - not while every console answers as itself, nor for a PS4's new id
# PERTURBED: the background tracker does not look for an entry whose address another console answers on -> E9: the background tracker looks (a pass that may sweep) for a PS5 entry whose address answers with another console's id - not while every console answers as itself, nor for a PS4's new id
# PERTURBED: choosing the address already set again changes nothing (console_chosen ignored) -> E10: choosing the address already set again (console_chosen) forgets that entry's console id and firmware - the key is never kept - and the next pass learns the console there and drops the tracker's own entry
# PERTURBED: a console heard at an entry's address is asked again by the look -> E11: a console heard at an entry's address is asked once in a pass - the look does not ask it again
# PERTURBED: start-up's auto-find takes any console of the entry's kind for it (its id not asked) -> E12: start-up's auto-find never moves the one entry onto another PS5 - one that answers with its own id is added beside it (PS5 2) and the entry keeps its address, id and firmware; the same console at a new address, a guess, an entry with no id and a PS4's new id are 4.0.1's
# PERTURBED: start-up's auto-find moves ps5_ip onto the other PS5 it adds -> E12: start-up's auto-find never moves the one entry onto another PS5 - one that answers with its own id is added beside it (PS5 2) and the entry keeps its address, id and firmware; the same console at a new address, a guess, an entry with no id and a PS4's new id are 4.0.1's
# PERTURBED: (page) the chip of the address already set does what an unchanged box does (nothing) -> F14: the chip of the console at the address already set chooses it again (console_chosen); another address is put in the box and saved, as before
# PERTURBED: (page) the line's buttons after its words (a row of their own where they do not fit beside them) -> F12: the line's buttons stand in one group before its words, so the words flow round them
# PERTURBED: (page) "start it from the console" said beside a firmware this version cannot run on -> F2: ...found without Payload Manager on such a firmware: no "start it from the console", and the caption says there is no PKG MUTANT SHOP for it yet
# PERTURBED: (page) the caption for a firmware this version cannot run on still tells to start it -> F2: ...found without Payload Manager on such a firmware: no "start it from the console", and the caption says there is no PKG MUTANT SHOP for it yet
# PERTURBED: (page) the caption claims an FTP server and Sony's discovery whatever answered -> F13: the caption says what answered - its FTP server alone, Sony's discovery alone, or both
# PERTURBED: a look's firmware read by a rule of its own again (4.0.1's regex) -> B4: a look reads a firmware by the one rule every lane compares (payloads.fw_num, fw_str)
# PERTURBED: no line for what no longer fits a console on another firmware -> EF1: a console on another firmware now - its line names the slot copy made for other firmware, from its own answer, and only that one
# PERTURBED: what no longer fits named by the slot's file name, not by its bytes -> EF1: a console on another firmware now - its line names the slot copy made for other firmware, from its own answer, and only that one
# PERTURBED: the start-up pass reads no answer kept on disk -> EF2: a firmware change seen at start-up (no server yet) still names what no longer fits, from the answer kept on disk
# PERTURBED: the line names the first catalogue row that shares the stem -> EF2: ...by the project whose bytes it is, and nothing for a copy whose project nobody names
"""Gate: finding a console, and starting PKG MUTANT SHOP on a PS5 found without it (4.0.2).

    python tools/test_discovery.py              the checks (about half a minute)
    python tools/test_discovery.py --perturb    every PERTURBED line above, each must go red (each child runs only
                                                the groups of the checks it names: --groups AE)
    python tools/test_discovery.py --audit      headless Chrome: Settings > Your consoles never scrolls with
                                                what Find found drawn under the cards

WHY THIS EXISTS (4.0.2). The PC's search did not find a PS5 that was on the network. That PS5 (a second
one, on firmware 14.42) had Payload Manager on 8084 and FTP on 2121, and our shop was not running there.
4.0.1 took any open 8084 for a PS5 without asking it anything, drew a chip with only an address on it,
blanked the line over the cards, and said "No console found ... with PKG MUTANT SHOP loaded" when the
handshake took longer than 0.35 s. This gate holds what replaced that:

    A  discover_ps5, against stand-ins: two phases (ports, then "what are you"); Payload Manager known by its
       own answers, unmarked; the PS4 jailbreak's greeting; Sony's own discovery for a PS5's identity and
       firmware, from a local port in 9303-9319; about 0.6 s a port, waited for in full; no loader port
       and no debugger port; one pms.log line; the old keys keep their meaning
    B  Sony's discovery answers read (only firmware Sony shipped, or newer than all of it)
    C  Payload Manager before 0.6 is Payload Manager too
    D  start_shop_on, against a stand-in Payload Manager: its own upload contract (check, upload with its
       header, list read back, load of the listed path), its guards (private / loopback in test mode,
       Payload Manager answering, firmware, one at a time), its waits and every way it can end
    G  POST /api/console/start-shop: the request checks before anything is sent
    E  track_consoles and reconcile_consoles: a different console id is a different console (the two-PS5
       house), a firmware line only for the same console, an address set by hand forgets the console
    F  the page (its own functions, run in node): the line for a PS5 found without our shop, its buttons,
       the line over the cards, Start it there and what it says
    I  every new sentence in English and the 24 languages, naming the buttons as they are labelled

NOTHING HERE TOUCHES A CONSOLE OR THIS PC'S OWN COMPANION. An audit hook installed before the companion is
imported refuses every TCP connect that is not to 127.0.0.x, refuses EVERY connect to port 8710 (this PC's
companion listens on 0.0.0.0:8710, so 127.0.0.x:8710 would reach it - our "shop" is a stand-in on another
port), refuses ports 744, 9020, 9021 and 9090, and refuses any datagram to an address outside 127.0.0.x.
Each refusal of an address outside loopback, or of a loader port, is recorded and fails A17. The stand-ins
are threads of this process on 127.0.0.102-113. The companion's config, logs and caches are in a
temporary folder (test mode); discover_ps5 runs with test mode switched off IN THIS PROCESS ONLY, under
that hook, with its networks set to 127.0.0.x.
"""
import importlib.util
import io
import json
import os
import re
import shutil
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import types
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
WORK = tempfile.mkdtemp(prefix="pms-discovery-")
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")
sys.path.insert(0, COMPANION)


def _arg(name, default):
    return os.path.abspath(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


SERVER_PATH = _arg("--server", os.path.join(COMPANION, "server.py"))
PAGE_PATH = _arg("--page", os.path.join(ROOT, "web", "index.html"))
LANG_DIR = _arg("--lang-dir", os.path.join(ROOT, "web", "lang"))

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    if not cond:
        print("FAIL %s%s" % (name, (" - " + str(detail)[:1500]) if detail else ""))
    return bool(cond)


# --------------------------------------------------------------------------------------------- #
# the guard: nothing leaves loopback, nothing reaches port 8710                                  #
# --------------------------------------------------------------------------------------------- #
NET = {"connects": [], "sendtos": [], "binds": [], "violations": [], "lat": {}}
NEVER = (744, 9020, 9021, 9090)
_NET_LOCK = threading.Lock()


def _hp(addr):
    try:
        return str(addr[0]), int(addr[1])
    except Exception:
        return "", -1


def _guard(event, args):
    if event == "socket.connect":
        sk = args[0]
        if getattr(sk, "type", None) == socket.SOCK_DGRAM:
            return                                  # a UDP connect sends nothing (lan_ip and the like)
        host, port = _hp(args[1])
        with _NET_LOCK:
            NET["connects"].append((host, port))
        if port in NEVER:
            with _NET_LOCK:
                NET["violations"].append(("a loader or debugger port", host, port))
            raise ConnectionRefusedError("harness: port %d is never opened" % port)
        if not host.startswith("127."):
            with _NET_LOCK:
                NET["violations"].append(("not loopback", host, port))
            raise ConnectionRefusedError("harness: only 127.0.0.x is reachable from this test")
        lat = NET["lat"].get((host, port))
        if lat is not None:
            to = sk.gettimeout()
            if to is not None and lat >= to:
                time.sleep(to)
                raise socket.timeout("timed out (harness: a %.2f s handshake)" % lat)
            time.sleep(lat)
        if port == 8710:
            raise ConnectionRefusedError("harness: port 8710 is this PC's own companion - never contacted")
    elif event == "socket.sendto":
        host, port = _hp(args[-1])
        with _NET_LOCK:
            NET["sendtos"].append((host, port))
        if not host.startswith("127."):
            with _NET_LOCK:
                NET["violations"].append(("a datagram out of loopback", host, port))
            raise OSError("harness: no datagram leaves loopback")
    elif event == "socket.bind":
        host, port = _hp(args[1])
        with _NET_LOCK:
            NET["binds"].append((host, port))
    elif event in ("webbrowser.open", "os.startfile"):
        raise OSError("harness: no programs")


sys.addaudithook(_guard)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S = None                 # the companion under test - loaded by setup(), for the check run only


# --------------------------------------------------------------------------------------------- #
# stand-ins on 127.0.0.x                                                                          #
# --------------------------------------------------------------------------------------------- #
FRIEND_SLOTS = [("local/eymenhuda-elninoautoloader", "eymenhuda-elninoautoloader.elf"),
                ("local/kstuff14.xx", "kstuff14.xx.elf"),
                ("local/shadowmountplus", "shadowmountplus-14.xx.elf"),
                ("local/pkg-mutant-shop", "PKG-MUTANT-SHOP.elf"),
                ("local/ftpsrv", "ftpsrv-ps5.elf"),
                ("local/ps5debug-ng", "ps5debug-NG_v1.3.4.elf")]


class Pm(BaseHTTPRequestHandler):
    """Payload Manager 0.6.6 as its own page talks to it: state changes are POSTs with X-PLDMGR-Request: 1.
    kind "html" is a router's page and "json" another program, on 8084."""
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="text/plain"):
        b = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(b)
        self.close_connection = True

    def _go(self, method):
        st = self.server.st
        n = int(self.headers.get("Content-Length") or 0)
        got = 0
        while got < n:
            c = self.rfile.read(min(1 << 20, n - got))
            if not c:
                break
            got += len(c)
        marked = (self.headers.get("X-PLDMGR-Request") or "") == "1"
        st["seen"].append({"m": method, "path": self.path, "marked": marked, "body": got,
                           "ctype": self.headers.get("Content-Type") or ""})
        u = urlparse(self.path)
        path, q = u.path, parse_qs(u.query)
        kind = st["kind"]
        if kind == "html":
            return self._send(200, "<!doctype html><html><body>router admin</body></html>", "text/html")
        if kind == "json":
            if path == "/version":
                return self._send(200, "1.0.3")
            return self._send(200, json.dumps({"version": "1.0", "items": [{"path": "C:/x"}]}), "application/json")
        if path == "/version":
            if st.get("version_as") == "json":
                return self._send(200, json.dumps({"version": st["version"]}), "application/json")
            if st.get("version_as") == "word":
                return self._send(200, "running")
            return self._send(200, st["version"])
        if path == "/list_payloads":
            if kind == "legacy":
                return self._send(200, json.dumps({"payloads": ["/data/pldmgr/%s" % f for _s, f in st["slots"]]}),
                                  "application/json")
            items = [{"slot": s, "path": "/data/pldmgr/payloads/%s/%s" % (s, f), "kind": "local", "filename": f,
                      "name": f.rsplit(".", 1)[0]} for s, f in st["slots"]]
            return self._send(200, json.dumps({"self": {"id": "pldmgr", "running_version": st["version"]},
                                               "items": items, "usb": [],
                                               "payloads": [i["path"] for i in items]}), "application/json")
        if path == "/manage:check":
            fn = (q.get("filename") or [""])[0]
            hit = [s for s, f in st["slots"] if f.lower() == fn.lower()]
            return self._send(200, json.dumps({"existing": bool(hit), "key": hit[0] if hit else ""}),
                              "application/json")
        if path == "/manage:upload":
            if not st.get("upload_route", True):
                return self._send(404, "Not Found")
            if method != "POST":
                return self._send(405, "Method Not Allowed")
            if not marked:
                return self._send(403, "Forbidden")
            if st.get("upload_delay"):
                time.sleep(st["upload_delay"])
            fn = (q.get("filename") or [""])[0]
            mode = (q.get("mode") or ["new"])[0]
            st["uploads"].append({"filename": fn, "mode": mode, "bytes": got,
                                  "ctype": self.headers.get("Content-Type") or ""})
            if mode == "new":
                st["slots"].append((st.get("new_slot") or "local/" + fn.rsplit(".", 1)[0].lower(), fn))
            return self._send(200, json.dumps({"ok": True}), "application/json")
        if path.startswith("/loadpayload:"):
            if method != "POST":
                return self._send(405, "Method Not Allowed")
            if not marked:
                return self._send(403, "Forbidden")
            st["loads"].append(unquote(path[len("/loadpayload:"):]))
            return self._send(200, "OK")
        if path in ("/get_config", "/autoload_status", "/processes_list"):
            return self._send(200, "{}", "application/json")
        return self._send(404, "Not Found")

    def do_GET(self):
        self._go("GET")

    def do_POST(self):
        self._go("POST")


class Health(BaseHTTPRequestHandler):
    """Our shop's /api/health (on a port that is not 8710), or a PC's."""
    def log_message(self, *a):
        pass

    def do_GET(self):
        b = json.dumps(self.server.doc).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


class QuickServer(ThreadingHTTPServer):
    """ThreadingHTTPServer without its name lookup: HTTPServer.server_bind asks socket.getfqdn() for the address
    it binds, a reverse lookup that took about five seconds for every 127.0.0.x stand-in on Windows - over a
    minute of each run, and of each --perturb child."""
    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[0], self.server_address[1]


def http_on(ip, port, handler, **st):
    srv = QuickServer((ip, port), handler)
    srv.daemon_threads = True
    for k, v in st.items():
        setattr(srv, k, v)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def pm_state(kind="pldmgr", version="0.6.6", slots=None, **extra):
    st = {"kind": kind, "version": version, "slots": list(slots if slots is not None else FRIEND_SLOTS),
          "seen": [], "uploads": [], "loads": []}
    st.update(extra)
    return st


def ftp_greeter(ip, port, text):
    sk = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sk.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sk.bind((ip, port))
    sk.listen(16)

    def one(c):
        try:
            c.sendall(text.encode())
            c.settimeout(2.0)
            try:
                c.recv(64)
            except OSError:
                pass
        finally:
            try:
                c.close()
            except OSError:
                pass

    def run():
        while True:
            try:
                c, _a = sk.accept()
            except OSError:
                return
            threading.Thread(target=one, args=(c,), daemon=True).start()
    threading.Thread(target=run, daemon=True).start()


DDP_SEEN = {}


def ddp_responder(ip, body):
    """A PS5's discovery: it answers a search only when it comes from a local port in 9303-9319."""
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    u.bind((ip, 9302))
    DDP_SEEN[ip] = []

    def run():
        while True:
            try:
                data, addr = u.recvfrom(2048)
            except OSError:
                time.sleep(0.01)
                continue
            DDP_SEEN[ip].append(addr[1])
            if data.startswith(b"SRCH * HTTP/1.1") and 9303 <= addr[1] <= 9319:
                try:
                    u.sendto(body.encode(), addr)
                except OSError:
                    pass
    threading.Thread(target=run, daemon=True).start()


H = "127.0.0."
FRIEND, HTML, OTHERJSON, FTPPS5, GOLDHEN, NAS, SHOP, PEER, LEGACY, NOTUP, NEWSLOT, NOUPLOAD, NEWER = (
    H + "102", H + "103", H + "104", H + "105", H + "106", H + "107", H + "108", H + "109", H + "110",
    H + "199", H + "111", H + "112", H + "113")
# (4.0.2) a PS5 named only by etaHEN's FTP greeting; ftpsrv's greeting with no Sony discovery; a router's
# page on 8084 beside GoldHEN's FTP; a shop port that takes the connect and never answers; Payload Manager with
# /version as JSON (and a list from before 0.6), and with a /version of neither shape
ETAHEN, FTPNODDP, HTMLGH, SLOWSHOP, JSONVER, ODDVER = (H + "114", H + "115", H + "116", H + "117", H + "118",
                                                       H + "119")
SHOP_PORT = 18710
FTPSRV_GREETING = ("220-Welcome to ftpsrv.elf running on pid 77\r\n220-Version: 1.16.2-ng (built Dec 24 2026 "
                   "19:35:54)\r\n220 Service is ready\r\n")



ON_SWEEP = [FRIEND, HTML, OTHERJSON, FTPPS5, GOLDHEN, NAS, SHOP, PEER]      # the house the look runs in
SIM8710 = {SHOP, PEER}                     # "8710 open" - answered by the stand-in on SHOP_PORT instead
SLOW8710 = {SLOWSHOP}                      # "8710 open" - and its /api/health never answers


def setup():
    """The companion (under the guard) and the stand-ins on 127.0.0.x - for the check run only: the
    --perturb parent must not hold the addresses its children bind, and --audit needs neither."""
    global S, PM_FRIEND, PM_HTML, PM_JSON, PM_PEER, PM_LEGACY, PM_NEWSLOT, PM_NOUPLOAD, PM_NEWER
    global PM_HTMLGH, PM_JSONVER, PM_ODDVER
    global REAL_IDENT, REAL_SWEEP, REAL_DISCOVER
    S = _load("server", SERVER_PATH)
    S.save_config = lambda *a, **k: True                       # never a real config (the tests count their own)
    PM_FRIEND = http_on(FRIEND, 8084, Pm, st=pm_state())
    ftp_greeter(FRIEND, 2121, FTPSRV_GREETING)
    ddp_responder(FRIEND, "HTTP/1.1 620 Server Standby\nhost-id:0123456789AB\nhost-type:PS5\nhost-name:PS5-123\n"
                          "host-request-port:997\ndevice-discovery-protocol-version:00030010\nsystem-version:14420001\n")
    PM_HTML = http_on(HTML, 8084, Pm, st=pm_state(kind="html"))
    PM_JSON = http_on(OTHERJSON, 8084, Pm, st=pm_state(kind="json"))
    ftp_greeter(FTPPS5, 2121, FTPSRV_GREETING)
    ddp_responder(FTPPS5, "HTTP/1.1 200 Ok\nhost-id:0123456789AC\nhost-type:PS5\nhost-name:PS5-9\n"
                          "host-request-port:997\ndevice-discovery-protocol-version:00030010\nsystem-version:08050001\n")
    ftp_greeter(GOLDHEN, 2121, "220 GoldHEN FTP server v2.2\r\n")
    ftp_greeter(NAS, 2121, "220 NAS FTP server ready\r\n")
    http_on(SHOP, SHOP_PORT, Health, doc={"ok": True, "on_console": True, "server": "on-console", "version": "4.0.2",
                                          "fw": "13.60", "console_id": "25301f11020487ef"})
    http_on(PEER, SHOP_PORT, Health, doc={"ok": True, "on_console": False, "server": "companion", "version": "4.0.2"})
    PM_PEER = http_on(PEER, 8084, Pm, st=pm_state())
    PM_LEGACY = http_on(LEGACY, 8084, Pm, st=pm_state(kind="legacy", version="0.5.3"))
    PM_NEWSLOT = http_on(NEWSLOT, 8084, Pm, st=pm_state(slots=[("local/ftpsrv", "ftpsrv-ps5.elf")],
                                                           new_slot="local/pkg-mutant-shop-q7"))
    PM_NOUPLOAD = http_on(NOUPLOAD, 8084, Pm, st=pm_state(version="0.5.3", upload_route=False))
    PM_NEWER = http_on(NEWER, 8084, Pm, st=pm_state())
    ddp_responder(NEWER, "HTTP/1.1 200 Ok\nhost-id:0123456789AD\nhost-type:PS5\nhost-name:PS5-next\n"
                         "device-discovery-protocol-version:00030010\nsystem-version:15000001\n")
    ftp_greeter(ETAHEN, 1337, "220 etaHEN FTP server ready\r\n")
    ftp_greeter(FTPNODDP, 2121, FTPSRV_GREETING)
    PM_HTMLGH = http_on(HTMLGH, 8084, Pm, st=pm_state(kind="html"))
    ftp_greeter(HTMLGH, 2121, "220 GoldHEN FTP server v2.2\r\n")
    ddp_responder(SLOWSHOP, "HTTP/1.1 200 Ok\nhost-id:0123456789AE\nhost-type:PS5\nhost-name:PS5-slow\n"
                            "device-discovery-protocol-version:00030010\nsystem-version:13600000\n")
    PM_JSONVER = http_on(JSONVER, 8084, Pm, st=pm_state(kind="legacy", version="0.5.9", version_as="json"))
    PM_ODDVER = http_on(ODDVER, 8084, Pm, st=pm_state(version="0.6.6", version_as="word"))

    REAL_IDENT = S._identifies_as_console
    REAL_SWEEP = S._sweep_ports
    REAL_DISCOVER = S.discover_ps5


def ident(host, port=8710, timeout=1.6, out=None):
    """_identifies_as_console - the companion's own - asked of the stand-in shop's port, never 8710."""
    if host not in SIM8710:
        return None
    return REAL_IDENT(host, port=SHOP_PORT, timeout=timeout, out=out)


def sweep_only(hosts_on):
    """_sweep_ports (the companion's own, under the guard) over `hosts_on` only - the rest of 127.0.0.x is
    'this PC' (local_ips) - with 8710 open on the stand-in shop and the stand-in PC."""
    def sweep(hosts, ports, timeout):
        got = REAL_SWEEP([h for h in hosts if h in hosts_on], ports, timeout)
        for h in SIM8710 | SLOW8710:
            if h in hosts_on and 8710 in ports:
                got[h] = [8710] + [p for p in got.get(h, []) if p != 8710]
        return got
    return sweep


def look(hosts_on=None, cfg=None):
    """discover_ps5 as /api/discover runs it: (entries, what it printed). Test mode off in this process only."""
    hosts_on = list(hosts_on or ON_SWEEP)
    S._sweep_ports = sweep_only(set(hosts_on))
    S._identifies_as_console = ident
    S.sweep_bases = lambda: ["127.0.0"]
    S.lan_ip = lambda: "127.0.0.1"
    S.local_ips = lambda: ["127.0.0.%d" % i for i in range(1, 255) if ("127.0.0.%d" % i) not in hosts_on]
    out = io.StringIO()
    was_tm, was_stdout = S.PMS_TEST_MODE, sys.stdout
    S.PMS_TEST_MODE = False
    sys.stdout = out
    try:
        found = REAL_DISCOVER(cfg or {"ftp": {"port": 2121}})
    finally:
        sys.stdout = was_stdout
        S.PMS_TEST_MODE = was_tm
        S._sweep_ports = REAL_SWEEP
    return found, out.getvalue()


def by_ip(found):
    return dict((f["ip"], f) for f in found)


# --------------------------------------------------------------------------------------------- #
# A - discover_ps5                                                                                #
# --------------------------------------------------------------------------------------------- #
def t_a_discovery():
    sup = S.PS5_FW_SUPPORTED
    S.PS5_FW_SUPPORTED = "14.42"            # what this release ships (another part sets it in the source)
    for st in (PM_FRIEND.st, PM_HTML.st, PM_JSON.st, PM_PEER.st):
        del st["seen"][:]
    n_sent = len(NET["sendtos"])
    n_bind = len(NET["binds"])
    try:
        t0 = time.time()
        found, said = look()
        secs = time.time() - t0
    finally:
        S.PS5_FW_SUPPORTED = sup
    f = by_ip(found)
    e = f.get(FRIEND) or {}
    ok("A1: a PS5 with Payload Manager and no shop is found - platform ps5, state pldmgr, not confirmed, "
       "Payload Manager 0.6.6",
       e.get("platform") == "ps5" and e.get("state") == "pldmgr" and e.get("confirmed") is False
       and e.get("shop") is False and e.get("pldmgr") == "0.6.6" and e.get("loader") is False
       and e.get("ports") == [8084, 2121], e)
    ok("A1: its firmware is Sony's discovery's - 14.42, fw_from sony, its name and host id",
       e.get("fw") == "14.42" and e.get("fw_from") == "sony" and e.get("name") == "PS5-123"
       and e.get("host_id") == "0123456789AB", e)
    was = S.PS5_FW_SUPPORTED
    try:
        S.PS5_FW_SUPPORTED = "13.60"
        low = S.ps5_fw_supported("14.42")
        S.PS5_FW_SUPPORTED = "14.42"
        high = S.ps5_fw_supported("14.42")
    finally:
        S.PS5_FW_SUPPORTED = was
    ok("A1: supported follows PS5_FW_SUPPORTED (14.42 -> True on a 14.42 build, False on a 13.60 one)",
       e.get("supported") is True and low is False and high is True and S.ps5_fw_supported("") is None,
       (e.get("supported"), low, high))
    seen = [(s["m"], s["path"], s["marked"]) for s in PM_FRIEND.st["seen"]]
    ok("A2: Payload Manager was asked /version and /list_payloads only, unmarked, and nothing was POSTed",
       sorted(set(p for _m, p, _k in seen)) == ["/list_payloads", "/version"]
       and all(m == "GET" and not k for m, _p, k in seen), seen)
    ok("A3: HTML on 8084 is no console", HTML not in f, f.get(HTML))
    ok("A3: other JSON on 8084 is no console", OTHERJSON not in f, f.get(OTHERJSON))
    p = f.get(FTPPS5) or {}
    ok("A4: a PS5 named only by its FTP server and Sony's discovery is found as state ftp, and 08.05 is no "
       "firmware",
       p.get("state") == "ftp" and p.get("platform") == "ps5" and p.get("confirmed") is False
       and p.get("pldmgr") == "" and p.get("fw") == "" and p.get("supported") is None
       and p.get("name") == "PS5-9", p)
    g = f.get(GOLDHEN) or {}
    ok("A5: a jailbroken PS4 is found by its FTP greeting - loader, platform ps4, state ftp (as 4.0.1)",
       g.get("loader") is True and g.get("platform") == "ps4" and g.get("confirmed") is False
       and g.get("state") == "ftp" and g.get("supported") is None, g)
    ok("A6: an FTP server that is nothing of ours is no console", NAS not in f, f.get(NAS))
    s = f.get(SHOP) or {}
    ok("A7: a console our shop answers on - confirmed, shop, state shop, its version and firmware (fw_from shop)",
       s.get("confirmed") is True and s.get("shop") is True and s.get("state") == "shop"
       and s.get("version") == "4.0.2" and s.get("fw") == "13.60" and s.get("fw_from") == "shop"
       and s.get("platform") == "ps5" and s.get("loader") is False and s.get("supported") is True, s)
    ok("A8: confirmed consoles come first, then by address",
       [x["ip"] for x in found] == sorted([x["ip"] for x in found],
                                          key=lambda i: (0 if f[i].get("confirmed") else 1, i))
       and found and found[0]["ip"] == SHOP, [x["ip"] for x in found])
    ok("A9: a host whose shop says it is a PC is dropped, even with Payload Manager's answers on 8084",
       PEER not in f and not PM_PEER.st["seen"], (f.get(PEER), PM_PEER.st["seen"][:3]))
    keys_old = ("ip", "ports", "confirmed", "loader", "platform")
    keys_new = ("shop", "version", "pldmgr", "fw", "fw_from", "supported", "name", "host_id", "state")
    ok("A14: every entry keeps ip, ports, confirmed, loader, platform, and carries shop, version, pldmgr, fw, "
       "fw_from, supported, name, host_id, state",
       found and all(all(k in x for k in keys_old + keys_new) for x in found)
       and all(isinstance(x["confirmed"], bool) and isinstance(x["loader"], bool)
               and isinstance(x["ports"], list) and x["state"] in ("shop", "pldmgr", "ftp") for x in found),
       [sorted(x) for x in found][:1])
    lines = [ln for ln in said.splitlines() if ln.startswith("[consoles]")]
    ok("A13: one pms.log line per look, naming the network and what each console said",
       len(lines) == 1 and "looked through 127.0.0.x" in lines[0]
       and "PS5 %s (PKG MUTANT SHOP not running, Payload Manager 0.6.6, firmware 14.42" % FRIEND in lines[0]
       and "PS4 %s" % GOLDHEN in lines[0] and "PKG MUTANT SHOP 4.0.2 answering" in lines[0], said[-700:])
    sends = NET["sendtos"][n_sent:]
    ddp_to = sorted(set(h for h, pt in sends if pt == 9302))
    binds = [pt for _h, pt in NET["binds"][n_bind:] if 9300 <= pt <= 9330]
    ok("A16: Sony's discovery was asked from a local port in 9303-9319, of the hosts the sweep found only, on "
       "port 9302",
       binds and all(9303 <= pt <= 9319 for pt in binds) and FRIEND in ddp_to
       and set(ddp_to) <= set(ON_SWEEP) and all(pt == 9302 or not h.startswith("127.0.0.1")
                                                for h, pt in sends if h in ON_SWEEP)
       and DDP_SEEN.get(FRIEND) and all(9303 <= pt <= 9319 for pt in DDP_SEEN[FRIEND]),
       (binds, ddp_to, DDP_SEEN.get(FRIEND)))
    print("  (a look over %d hosts took %.1f s)" % (len(ON_SWEEP), secs))

    # A10: never a loader port - also when the config names one as the FTP port
    n0 = len(NET["connects"])
    look([FRIEND, GOLDHEN], cfg={"ftp": {"port": 9090}})
    touched = sorted(set(pt for _h, pt in NET["connects"][n0:]))
    ok("A10: no look opens 744, 9020, 9021 or 9090 - not even when the config names 9090 as the FTP port",
       not (set(touched) & set(NEVER)) and 8084 in touched and 2121 in touched, touched)

    # A11: about 0.6 s a port finds a 0.5 s handshake; 0.35 s does not
    NET["lat"].update({(FRIEND, 8084): 0.5, (FRIEND, 2121): 0.5})
    try:
        f1 = by_ip(look([FRIEND])[0])
        f2 = by_ip(look([FRIEND], cfg={"ftp": {"port": 2121}, "discovery": {"connect_timeout": 0.35}})[0])
    finally:
        NET["lat"].pop((FRIEND, 8084), None)
        NET["lat"].pop((FRIEND, 2121), None)
    ok("A11: a 0.5 s handshake is found with the default time per port",
       (f1.get(FRIEND) or {}).get("state") == "pldmgr", f1)
    ok("A11: ...and missed at 0.35 s a port (discovery.connect_timeout is read)", FRIEND not in f2, f2)

    # A12: the threads are waited for as long as the slowest can take
    NET["lat"].update({(GOLDHEN, 8710): 9, (GOLDHEN, 8084): 9, (GOLDHEN, 2121): 0.9, (GOLDHEN, 1337): 9})
    try:
        f3 = by_ip(look([GOLDHEN], cfg={"ftp": {"port": 2121}, "discovery": {"connect_timeout": 1.0}})[0])
    finally:
        for k in [k for k in NET["lat"] if k[0] == GOLDHEN]:
            NET["lat"].pop(k, None)
    ok("A12: the first phase waits as long as its slowest host can take (a 3.9 s host at 1.0 s a port)",
       (f3.get(GOLDHEN) or {}).get("loader") is True, f3)
    ok("A21: discovery.connect_timeout is held to 0.2-3 s, and one that is not a number is the default",
       S._discovery_timeout({"discovery": {"connect_timeout": 0.01}}) == 0.2
       and S._discovery_timeout({"discovery": {"connect_timeout": 99}}) == 3.0
       and S._discovery_timeout({"discovery": {"connect_timeout": 1.0}}) == 1.0
       and S._discovery_timeout({"discovery": {"connect_timeout": "x"}}) == S.DISCOVERY_CONNECT_TIMEOUT
       and S._discovery_timeout({}) == S.DISCOVERY_CONNECT_TIMEOUT,
       [S._discovery_timeout({"discovery": {"connect_timeout": v}}) for v in (0.01, 99, 1.0, "x")])

    # A18-A20: WHAT NAMED IT, said as it is - a PS5's FTP server by its name, the greeting asked beside a router's
    # page on 8084, and a shop port that answers nothing
    f4, said4 = look([ETAHEN, FTPNODDP, HTMLGH, SLOWSHOP])
    f4 = by_ip(f4)
    et = f4.get(ETAHEN) or {}
    ok("A18: an FTP server that names etaHEN is a PS5 (state ftp) - by its name alone, without Sony's discovery",
       et.get("platform") == "ps5" and et.get("state") == "ftp" and et.get("confirmed") is False
       and et.get("ftp") == "etahen" and et.get("sony") is False and et.get("loader") is False
       and et.get("pldmgr") == "", et)
    ok("A18: ftpsrv's greeting names a PS5 only beside Sony's discovery - alone it is no console",
       FTPNODDP not in f4 and p.get("ftp") == "ftpsrv" and p.get("sony") is True, (f4.get(FTPNODDP), p))
    gh = f4.get(HTMLGH) or {}
    ok("A20: a router's page on 8084 beside GoldHEN's FTP greeting is a jailbroken PS4 - the greeting is asked",
       gh.get("platform") == "ps4" and gh.get("loader") is True and gh.get("pldmgr") == ""
       and gh.get("state") == "ftp", gh)
    sl = f4.get(SLOWSHOP) or {}
    line4 = ([ln for ln in said4.splitlines() if ln.startswith("[consoles]")] or [""])[0]
    ok("A19: a shop port that took the connect and never answered is state shop, not confirmed - never said not to "
       "run",
       sl.get("state") == "shop" and sl.get("confirmed") is False and sl.get("shop") is False
       and sl.get("platform") == "ps5" and sl.get("fw") == "13.60" and sl.get("sony") is True
       and ("PS5 %s (port 8710 open, PKG MUTANT SHOP did not answer in time" % SLOWSHOP) in line4
       and ("PS5 %s (PKG MUTANT SHOP not running" % SLOWSHOP) not in line4, (sl, line4[-400:]))

    # A15: the tracker adopts nothing and saves nothing for PS5s found without our shop
    cfg = {"consoles": [{"id": "ps5", "name": "PS5", "platform": "ps5", "ip": "198.51.100.80",
                         "console_id": "25301f11020487ef", "fw": "13.60", "ftp_port": 2121},
                        {"id": "ps4", "name": "PS4", "platform": "ps4", "ip": "198.51.100.91",
                         "console_id": "d125ea52a73e6877", "ftp_port": 2121}],
           "ps5_ip": "198.51.100.80", "ps4_ip": "198.51.100.91", "ftp": {"port": 2121}}
    before = json.dumps(cfg, sort_keys=True)
    saves = []
    was_probe, was_save, was_disc = S.console_probe, S.save_config, S.discover_ps5
    S.console_probe = lambda ip, timeout=1.5: None
    S.save_config = lambda *a, **k: saves.append(1) or True
    S.discover_ps5 = lambda c: look([FRIEND, FTPPS5])[0]
    try:
        changed = S.track_consoles(cfg, None, log=lambda m: None, scan=True)
    finally:
        S.console_probe, S.save_config, S.discover_ps5 = was_probe, was_save, was_disc
    ok("A15: track_consoles saves nothing and adopts nothing for PS5s found without our shop",
       changed == [] and not saves and json.dumps(cfg, sort_keys=True) == before, (changed, saves))


# --------------------------------------------------------------------------------------------- #
# B, C - Sony's discovery and Payload Manager, as units                                          #
# --------------------------------------------------------------------------------------------- #
def t_b_c_units():
    d = S.ddp_parse(b"HTTP/1.1 620 Server Standby\nhost-id:0123456789AB\nhost-type:PS5\nhost-name:PS5-123\n"
                    b"system-version:14420001\n")
    ok("B1: a PS5's answer in rest mode reads as PS5, 14.42, rest",
       d and d["platform"] == "ps5" and d["fw"] == "14.42" and d["state"] == "rest" and d["status"] == 620
       and S.ddp_parse(b"garbage") is None and S.ddp_parse(b"") is None, d)
    ok("B2: system-version: 08050001 is no firmware, 15000001 is 15.00, 14410001 is none, garbage is none",
       S.ddp_fw("08050001") == "" and S.ddp_fw("15000001") == "15.00" and S.ddp_fw("14410001") == ""
       and S.ddp_fw("13600000") == "13.60" and S.ddp_fw("14420001") == "14.42" and S.ddp_fw("1442") == ""
       and S.ddp_fw("abcdefgh") == "" and S.ddp_fw("00990001") == "",
       [S.ddp_fw(x) for x in ("08050001", "15000001", "14410001", "13600000", "1442", "00990001")])
    t0 = time.time()
    got = S.ddp_ask([NOTUP], timeout=0.6)
    ok("B3: no answer -> {}, within its time", got == {} and time.time() - t0 < 2.5, got)
    _pe = S.payload_engine
    _xs = ("14.42", " 13.60 ", "14.42.01", 0x14420001, "0x13600000", 1442, "1442", "", None, "x", "0.50")
    ok("B4: a look reads a firmware by the one rule every lane compares (payloads.fw_num, fw_str)",
       all(S._fw_num(x) == _pe.fw_num(x) for x in _xs) and S._fw_num(0x14420001) == 1442
       and all(S._fw_text(n) == _pe.fw_str(n) for n in (1442, 1360, 900, 0, 50)) and S._fw_text(1442) == "14.42",
       [(x, S._fw_num(x), _pe.fw_num(x)) for x in _xs])
    leg = S.pldmgr_identity(LEGACY)
    ok("C1: a Payload Manager before 0.6 (a list of console paths) is Payload Manager",
       leg and leg["version"] == "0.5.3", leg)
    fr = S.pldmgr_identity(FRIEND)
    ok("C2: our ELF's place in Payload Manager is read from its list",
       fr and fr["shop_copy"] == "/data/pldmgr/payloads/local/pkg-mutant-shop/PKG-MUTANT-SHOP.elf"
       and S.pldmgr_identity(HTML) is None and S.pldmgr_identity(OTHERJSON) is None
       and S.pldmgr_identity(NOTUP) is None, fr)
    jv = S.pldmgr_identity(JSONVER)
    ok("C3: /version as a JSON object's \"version\" is read, as our PS5 build reads it (a list from before 0.6)",
       jv and jv["version"] == "0.5.9", jv)
    od = S.pldmgr_identity(ODDVER)
    ok("C4: Payload Manager's own self id names it whatever /version says - its version is then the list's",
       od and od["version"] == "0.6.6", od)


# --------------------------------------------------------------------------------------------- #
# D - start_shop_on                                                                              #
# --------------------------------------------------------------------------------------------- #
ELF = os.path.join(WORK, "PKG-MUTANT-SHOP.elf")
with io.open(ELF, "wb") as _f:
    _f.write(b"\x7fELF\x02\x01\x01" + os.urandom(1536 * 1024 + 77))
PROBE = {"ip": None, "before": None, "after": None, "st": None}


def fake_probe(ip, timeout=1.5):
    if ip == PROBE["ip"] and PROBE["before"]:
        return dict(PROBE["before"])
    st = PROBE["st"]
    if ip == PROBE["ip"] and st is not None and st["loads"] and PROBE["after"]:
        return dict(PROBE["after"])
    return None


def start(ip, st=None, before=None, after=None, ours=(ELF, "4.0.2")):
    """start_shop_on(ip) with this test's console_probe (the stand-in's shop "answers" once Payload Manager
    was asked to load it), its ELF as this PC's PS5 build, and a short wait."""
    PROBE.update(ip=ip, before=before, after=after, st=st)
    if st is not None:
        for k in ("seen", "uploads", "loads"):
            del st[k][:]
    was = (S.console_probe, S.payload_engine.ours_source, S.START_SHOP_WAIT_S, S.START_SHOP_STEP_S,
           getattr(S, "START_SHOP_AGAIN_S", 0.0))
    S.console_probe = fake_probe
    S.payload_engine.ours_source = lambda cfg, it: ours
    S.START_SHOP_WAIT_S, S.START_SHOP_STEP_S = 1.2, 0.1
    S.START_SHOP_AGAIN_S = 0.05          # (4.0.4 Wi-Fi: the second look before anything is sent - tools/test_wifi_live.py)
    try:
        t0 = time.time()
        code, ans = S.start_shop_on(ip, {"ftp": {"port": 2121}}, log=lambda m: None)
        return code, ans, time.time() - t0
    finally:
        (S.console_probe, S.payload_engine.ours_source, S.START_SHOP_WAIT_S, S.START_SHOP_STEP_S,
         S.START_SHOP_AGAIN_S) = was


def t_d_start_shop():
    sup = S.PS5_FW_SUPPORTED
    S.PS5_FW_SUPPORTED = "14.42"
    saves = []
    was_save = S.save_config
    S.save_config = lambda *a, **k: saves.append(1) or True
    whys = []
    try:
        st = PM_FRIEND.st
        code, ans, _s = start(FRIEND, st, after={"on_console": True, "version": "4.0.2", "fw": "14.42"})
        whys.append(ans)
        up = st["uploads"][0] if st["uploads"] else {}
        order = [s["path"].split("?")[0] for s in st["seen"]]
        last_list = len(order) - 1 - order[::-1].index("/list_payloads") if "/list_payloads" in order else -1
        ok("D1: Start it there: manage:check, the upload (mode replace for the slot there, octet-stream, every "
           "byte), the load, then the shop answers",
           code == 200 and ans.get("ok") is True and ans.get("why") == "msg_start_running"
           and ans.get("version") == "4.0.2" and up.get("mode") == "replace"
           and up.get("bytes") == os.path.getsize(ELF) and up.get("ctype") == "application/octet-stream"
           and up.get("filename") == "PKG-MUTANT-SHOP.elf"
           and st["loads"] == ["/data/pldmgr/payloads/local/pkg-mutant-shop/PKG-MUTANT-SHOP.elf"]
           and "/manage:upload" in order and order.index("/manage:check") < order.index("/manage:upload")
           < last_list < len(order) - 1 and order[-1].startswith("/loadpayload:"),
           (code, ans, st["uploads"], st["loads"], order))
        ok("D2: every request that changes something is a POST with X-PLDMGR-Request, and no state change went "
           "as a GET",
           all(s["marked"] for s in st["seen"] if s["m"] == "POST")
           and not any(s["m"] == "GET" and (s["path"].startswith("/loadpayload") or "/manage:upload" in s["path"])
                       for s in st["seen"]) and any(s["m"] == "POST" for s in st["seen"]),
           [(s["m"], s["path"].split("?")[0], s["marked"]) for s in st["seen"]])
        ok("D2: autoload and Payload Manager's config are never touched",
           not any(("autoload" in s["path"] or "config" in s["path"]) for s in st["seen"]),
           [s["path"] for s in st["seen"]])

        st = PM_NEWSLOT.st
        st["slots"][:] = [("local/ftpsrv", "ftpsrv-ps5.elf")]
        code, ans, _s = start(NEWSLOT, st, after={"on_console": True, "version": "4.0.2"})
        ok("D3: the load is of the path Payload Manager lists after the upload, never a predicted one (mode new)",
           code == 200 and st["uploads"] and st["uploads"][0]["mode"] == "new"
           and st["loads"] == ["/data/pldmgr/payloads/local/pkg-mutant-shop-q7/PKG-MUTANT-SHOP.elf"],
           (code, ans, st["uploads"], st["loads"]))

        st = PM_HTML.st
        code, ans, _s = start(HTML, st, after={"on_console": True, "version": "4.0.2"})
        whys.append(ans)
        ok("D4: an address that is not Payload Manager is refused, and nothing is POSTed to it",
           code == 409 and ans.get("why") == "msg_start_not_pldmgr" and ans.get("ok") is False
           and not any(s["m"] == "POST" for s in st["seen"]), (code, ans, st["seen"][:4]))

        n0 = len(NET["connects"])
        S.PMS_TEST_MODE = False
        try:
            code, ans, _s = start("8.8.8.8")
        finally:
            S.PMS_TEST_MODE = True
        whys.append(ans)
        ok("D5: a public address is refused before anything is asked",
           code == 400 and ans.get("error") == "bad_address" and ans.get("why") == "msg_start_bad_address"
           and not NET["connects"][n0:], (code, ans, NET["connects"][n0:][:3]))
        n0 = len(NET["connects"])
        code, ans, _s = start("10.0.0.102")
        ok("D5: in test mode a non-loopback address is refused before anything is asked",
           code == 403 and ans.get("error") == "test_mode" and not NET["connects"][n0:],
           (code, ans, NET["connects"][n0:][:3]))

        st = PM_NEWER.st
        code, ans, _s = start(NEWER, st, after={"on_console": True, "version": "4.0.2"})
        whys.append(ans)
        ok("D6: a firmware above PS5_FW_SUPPORTED is refused in words, and nothing is sent",
           code == 409 and ans.get("why") == "msg_start_fw_newer" and ans.get("args", {}).get("fw") == "15.00"
           and ans.get("args", {}).get("top") == "14.42" and not st["uploads"]
           and not any(s["m"] == "POST" for s in st["seen"]), (code, ans, st["seen"][:4]))

        st = PM_FRIEND.st
        st["upload_delay"] = 1.0
        box = {}
        th = threading.Thread(target=lambda: box.update(r=start(FRIEND, st, after={"on_console": True,
                                                                                   "version": "4.0.2"})))
        th.start()
        time.sleep(0.4)
        code2, ans2 = S.start_shop_on(FRIEND, {"ftp": {"port": 2121}}, log=lambda m: None)
        th.join(20)
        st["upload_delay"] = 0
        whys.append(ans2)
        ok("D7: one start at a time per address",
           code2 == 409 and ans2.get("why") == "msg_start_busy" and (box.get("r") or (0,))[0] == 200
           and len(st["uploads"]) == 1, (code2, ans2, box.get("r")))

        code, ans, secs = start(FRIEND, st, after=None)
        whys.append(ans)
        code3, ans3, _s = start(NEWSLOT, PM_NEWSLOT.st, after=None)
        whys.append(ans3)
        ok("D8: a shop that never answers is did_not_start, within the wait",
           code == 504 and ans.get("error") == "did_not_start" and ans.get("ok") is False and secs < 6,
           (code, ans, secs))
        ok("D8: ...with the firmware words when the firmware is not known, without them when it is one this "
           "build runs on",
           ans.get("why") == "msg_start_silent_fw" and ans3.get("why") == "msg_start_silent"
           and ans3.get("args", {}).get("top") == "14.42", (ans.get("why"), ans3.get("why")))

        code, ans, _s = start(FRIEND, st, before={"on_console": True, "version": "4.0.2"})
        whys.append(ans)
        ok("D9: a shop already running there is said, and nothing is sent",
           code == 200 and ans.get("why") == "msg_start_already" and ans.get("ok") is True
           and not st["seen"], (code, ans, st["seen"][:3]))

        sent = []
        was_send = S.payload_engine.send_ps5

        def fake_send(bridge, cfg, item, log=None, src=None):
            sent.append((getattr(bridge, "ip", None), src, item.get("file")))
            PM_NOUPLOAD.st["loads"].append("ftp:" + str(src))
            return True, "Sent PKG MUTANT SHOP to the PS5."
        S.payload_engine.send_ps5 = fake_send
        try:
            code, ans, _s = start(NOUPLOAD, PM_NOUPLOAD.st, after={"on_console": True, "version": "4.0.2"})
        finally:
            S.payload_engine.send_ps5 = was_send
        ok("D10: a Payload Manager with no upload route gets the FTP lane, for that address and that file",
           code == 200 and ans.get("why") == "msg_start_running" and sent == [(NOUPLOAD, ELF, "PKG-MUTANT-SHOP.elf")],
           (code, ans, sent))

        code, ans, _s = start(FRIEND, st, after={"on_console": True, "version": "4.0.1"})
        whys.append(ans)
        ok("D11: a different build answering is said - not started",
           code == 409 and ans.get("why") == "msg_start_other" and ans.get("args", {}).get("ver") == "4.0.1"
           and ans.get("args", {}).get("sent") == "4.0.2", (code, ans))

        code, ans, _s = start(FRIEND, st, after={"on_console": True, "version": "4.0.2"}, ours=(None, ""))
        whys.append(ans)
        ok("D12: no PS5 build on this PC is said, and nothing is sent",
           code == 409 and ans.get("why") == "msg_start_no_build" and not st["uploads"], (code, ans))
        elf4 = os.path.join(WORK, "PKG-MUTANT-SHOP-PS4.elf")
        shutil.copyfile(ELF, elf4)
        code, ans, _s = start(FRIEND, st, after={"on_console": True, "version": "4.0.2"}, ours=(elf4, "4.0.2"))
        whys.append(ans)
        ok("D15: the PS4 build is never sent as the PS5 one (it shares the name) - said as no build, nothing is sent",
           code == 409 and ans.get("why") == "msg_start_no_build" and not st["uploads"] and not st["loads"]
           and not any(s["m"] == "POST" for s in st["seen"]), (code, ans, st["uploads"], st["loads"]))
        ok("D13: nothing is saved by a start", not saves, saves)
        bad = []
        for a in whys:
            k, args = a.get("why"), a.get("args") or {}
            want = S.SENTENCE_EN.get(k, "")
            for q, v in args.items():
                want = want.replace("{%s}" % q, str(v))
            if not k or not S.SENTENCE_EN.get(k) or a.get("message") != want or "{" in want:
                bad.append((k, a.get("message"), want))
        ok("D14: every sentence the lane answers with has its English (SENTENCE_EN), with its placeholders filled",
           not bad and len(whys) >= 9, bad[:3])
    finally:
        S.save_config = was_save
        S.PS5_FW_SUPPORTED = sup


# --------------------------------------------------------------------------------------------- #
# G - the route                                                                                  #
# --------------------------------------------------------------------------------------------- #
def t_g_route():
    calls = []
    was = S.start_shop_on

    def fake(ip, cfg, ours=None, log=None):
        calls.append(ip)
        return 200, S.add_answer("msg_start_running", {"ip": ip, "ver": "4.0.2"}, ok=True, version="4.0.2")
    S.start_shop_on = fake
    srv = QuickServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    srv.cfg = {"ftp": {"port": 2121}}
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def post(headers, method="POST"):
        body = json.dumps({"ip": FRIEND}).encode() if method == "POST" else None
        req = urllib.request.Request("http://127.0.0.1:%d/api/console/start-shop" % port, data=body,
                                     method=method)
        req.add_header("Content-Type", "application/json")
        for k, v in headers.items():
            req.add_header(k, v)
        try:
            with opener.open(req, timeout=20) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")
    try:
        n = len(calls)
        code, txt = post({})
        ok("G1: an unmarked POST is refused and starts nothing", code == 403 and "not_marked" in txt
           and len(calls) == n, (code, txt[:200]))
        n = len(calls)
        code, txt = post({"X-PMS-Request": "1", "Referer": "null"})
        ok("G2: a page that hides where it is from (Referer null) is refused", code == 403 and len(calls) == n,
           (code, txt[:200]))
        n = len(calls)
        code, txt = post({"X-PMS-Request": "1", "Sec-Fetch-Site": "cross-site"})
        ok("G3: a cross-site request with no Origin of this network is refused", code == 403 and len(calls) == n,
           (code, txt[:200]))
        n = len(calls)
        code, txt = post({"X-PMS-Request": "1", "Origin": "http://10.0.0.99", "Sec-Fetch-Site": "cross-site"})
        ok("G4: a marked POST from a page on this network reaches the lane with its address",
           code == 200 and calls[n:] == [FRIEND] and json.loads(txt).get("why") == "msg_start_running",
           (code, txt[:200], calls[n:]))
        n = len(calls)
        code, txt = post({"X-PMS-Request": "1"}, method="GET")
        ok("G5: a GET starts nothing", len(calls) == n, (code, txt[:120]))
    finally:
        S.start_shop_on = was
        srv.shutdown()
        srv.server_close()


# --------------------------------------------------------------------------------------------- #
# E - the tracker                                                                                #
# --------------------------------------------------------------------------------------------- #
def health(cid, fw, ver="4.0.2", plat=None):
    d = {"ok": True, "on_console": True, "server": "on-console", "console_id": cid, "fw": fw, "version": ver}
    if plat:
        d["platform"] = plat
    return d


def tracker_net(up):
    def probe(ip, timeout=1.5):
        return dict(up[ip]) if ip in up else None

    def disc(cfg):
        return [{"ip": ip, "ports": [8710], "confirmed": True, "loader": False,
                 "platform": str(up[ip].get("platform") or "ps5")} for ip in sorted(up)]
    S.console_probe, S.discover_ps5 = probe, disc


def t_e_tracker():
    was = (S.console_probe, S.discover_ps5, S.save_config, S.PS5_FW_SUPPORTED)
    S.save_config = lambda *a, **k: True
    try:
        S.PS5_FW_SUPPORTED = "14.42"
        owner, friend = ("198.51.100.80", "25301f11020487ef", "13.60"), ("198.51.100.102", "aaaabbbbccccdddd", "14.42")
        cfg = {"consoles": [{"id": "ps5", "name": "PS5", "ip": owner[0], "platform": "ps5", "console_id": owner[1],
                             "fw": owner[2], "ftp_port": 2121},
                            {"id": "ps4", "name": "PS4", "ip": "198.51.100.91", "platform": "ps4",
                             "console_id": "d125ea52a73e6877", "ftp_port": 2121}],
               "ps5_ip": owner[0], "ps4_ip": "198.51.100.91", "ftp": {"port": 2121}}
        up = {friend[0]: health(friend[1], friend[2])}
        tracker_net(up)
        p1 = S.track_consoles(cfg, None, scan=True)
        p2 = S.track_consoles(cfg, None, scan=True)
        mine = cfg["consoles"][0]
        ok("E1: two PS5s - the first PS5's entry keeps its address, id and firmware while the second answers (no "
           "move, no firmware line)",
           (mine.get("ip"), mine.get("console_id"), mine.get("fw")) == owner and cfg["ps5_ip"] == owner[0]
           and not any("moved" in m or "firmware" in m and "now" in m for m in p1 + p2) and p2 == [],
           (mine, p1, p2))
        extra = [c for c in cfg["consoles"] if c.get("console_id") == friend[1]]
        ok("E1: ...the second is added once as a further PS5 with its own id and firmware",
           len(extra) == 1 and extra[0].get("ip") == friend[0] and extra[0].get("fw") == "14.42"
           and extra[0].get("platform") == "ps5" and extra[0].get("id") == "ps5-1" and extra[0].get("name") == "PS5 2"
           and len(p1) == 1, (extra, p1))
        up.clear()
        up[owner[0]] = health(owner[1], owner[2])
        p3 = S.track_consoles(cfg, None, scan=True)
        up[friend[0]] = health(friend[1], friend[2])
        p4 = S.track_consoles(cfg, None, scan=True)
        ok("E1: ...and when the first returns, and both answer, nothing flips",
           p3 == [] and p4 == [] and (mine.get("ip"), mine.get("console_id"), mine.get("fw")) == owner
           and len(cfg["consoles"]) == 3, (p3, p4, cfg["consoles"]))

        # E2: another console at the entry's own address (a lease that moved)
        cfg = {"consoles": [{"id": "ps5", "name": "PS5", "ip": "198.51.100.80", "platform": "ps5",
                             "console_id": owner[1], "fw": "13.60"}],
               "ps5_ip": "198.51.100.80", "ftp": {"port": 2121}}
        up = {"198.51.100.80": health(friend[1], "14.42")}
        tracker_net(up)
        q1 = S.track_consoles(cfg, None, scan=False)
        ent = cfg["consoles"][0]
        ok("E2: a different console id at an entry's address is a console of its own - the entry keeps its id "
           "and firmware",
           ent.get("console_id") == owner[1] and ent.get("fw") == "13.60" and len(cfg["consoles"]) == 2
           and cfg["consoles"][1].get("console_id") == friend[1] and not any("now - it was" in m for m in q1)
           and len(q1) == 1,
           (cfg["consoles"], q1))
        cfg = {"consoles": [{"id": "ps5", "name": "PS5", "ip": "198.51.100.80", "platform": "ps5",
                             "console_id": "aaaa000000000001"},
                            {"id": "ps5-1", "name": "PS5 2", "ip": "198.51.100.81", "platform": "ps5",
                             "console_id": "bbbb000000000002"}], "ps5_ip": "198.51.100.80", "ftp": {"port": 2121}}
        up = {"198.51.100.80": health("bbbb000000000002", "13.60"), "198.51.100.81": health("aaaa000000000001", "13.60")}
        tracker_net(up)
        S.discover_ps5 = lambda c: (_ for _ in ()).throw(AssertionError("no sweep in this pass"))
        q2 = S.track_consoles(cfg, None, scan=False)
        ips = dict((c["console_id"], c["ip"]) for c in cfg["consoles"])
        ok("E2: ...and two consoles that swapped addresses are put right by their ids without a sweep",
           ips == {"aaaa000000000001": "198.51.100.81", "bbbb000000000002": "198.51.100.80"}
           and len(cfg["consoles"]) == 2 and cfg["ps5_ip"] == "198.51.100.81", (ips, q2))

        # E3: firmware lines
        def fwcase(entry, h, top):
            S.PS5_FW_SUPPORTED = top
            c = {"consoles": [dict(entry)], "ps5_ip": entry["ip"], "ps4_ip": "198.51.100.91", "ftp": {"port": 2121}}
            c["consoles"].append({"id": "ps4", "platform": "ps4", "ip": "198.51.100.91", "console_id": "p4"})
            tracker_net({entry["ip"]: h, "198.51.100.91": health("p4", "", plat="ps4")})
            return S.track_consoles(c, None, scan=False), c
        same = {"id": "ps5", "name": "PS5", "ip": "198.51.100.80", "platform": "ps5", "console_id": owner[1],
                "fw": "13.60"}
        r1, c1 = fwcase(same, health(owner[1], "14.42"), "14.42")
        ok("E3: the same console on a new firmware is said once",
           r1 == ["PS5 is on firmware 14.42 now - it was 13.60."] and c1["consoles"][0]["fw"] == "14.42", r1)
        learnt = {"id": "ps5", "name": "PS5", "ip": "198.51.100.80", "platform": "ps5", "fw": "13.60"}
        r2, c2 = fwcase(learnt, health(owner[1], "14.42"), "14.42")
        ok("E3: no firmware line for an id learned in the same pass",
           r2 == [] and c2["consoles"][0].get("fw") == "14.42" and c2["consoles"][0].get("console_id") == owner[1],
           r2)
        r3, _c3 = fwcase(same, health(owner[1], "14.42"), "13.60")
        ok("E3: no \"newer SDK\" for a firmware this build runs on; kept above it",
           "newer SDK" not in " ".join(r1) and r3 == ["PS5 is on firmware 14.42 now - it was 13.60. If its payloads "
                                                       "stop starting, the build needs a newer SDK."], (r1, r3))

        # EF1: what no longer fits a console that is on another firmware now - from its own answer (4.0.2)
        S.PS5_FW_SUPPORTED = "14.42"
        _pe = S.payload_engine
        s13, s14, s_odd = "13" * 32, "14" * 32, "0d" * 32
        kng = {"id": "kstuff-ng", "kind": "payload", "platform": "PS5", "file": "kstuff.elf", "file_as": "kstuff.elf",
               "title": "Kstuff-NG", "repo": "EchoStretch/kstuff-ng", "fw_layer": True,
               "variants": [{"fw_range": "1.00-13.60", "asset_name": "kstuff.elf", "file_as": "kstuff.elf", "default": True},
                            {"fw_range": "14.00-14.42", "asset_name": "kstuff-14xx.elf",
                             "file_as": "kstuff-14xx.elf"}]}
        smp = {"id": "shadowmountplus", "kind": "payload", "platform": "PS5", "file": "shadowmountplus.elf",
               "title": "ShadowMountPlus", "repo": "drakmor/ShadowMountPlus",
               "fw_since": {"1.17beta13b": {"PS5": "1.00-14.42"}}}
        said = _pe.parse_console_doc({"api": 2, "console": owner[1], "platform": "PS5", "up": 60, "state": {"pm": [
            {"n": "kstuff", "f": "kstuff.elf", "slot": "kstuff", "sha": s13, "rv": "", "primary": True, "layout": 2},
            {"n": "kstuff", "f": "kstuff.elf", "slot": "kstuff2", "sha": s14, "rv": "", "layout": 2},
            {"n": "kstuff", "f": "kstuff.elf", "slot": "kstuff3", "sha": "0e" * 32, "rv": "", "layout": 2},
            {"n": "shadowmountplus", "f": "shadowmountplus.elf", "slot": "smp", "sha": s_odd, "rv": "", "layout": 2}]}})
        held = type("Srv", (), {})()
        held._pl_good = {owner[1]: {"at": time.time(), "cst": said}}
        fl7 = type("Fl", (), {"server": held, "reload": lambda self: None})()
        was7 = (_pe.live_catalog, _pe.known_versions)
        _pe.live_catalog = lambda cfg, web: ({"items": [dict(kng), dict(smp)]}, "sig")
        _pe.known_versions = lambda root=None: {
            s13: {"version": "v1.06", "from": "EchoStretch/kstuff-ng", "asset": "kstuff.elf", "fw_range": "1.00-13.60"},
            s14: {"version": "v1.06", "from": "EchoStretch/kstuff-ng", "asset": "kstuff-14xx.elf",
                  "fw_range": "14.00-14.42"}}
        try:
            c7 = {"consoles": [dict(same), {"id": "ps4", "platform": "ps4", "ip": "198.51.100.91", "console_id": "p4"}],
                  "ps5_ip": same["ip"], "ps4_ip": "198.51.100.91", "ftp": {"port": 2121}}
            tracker_net({same["ip"]: health(owner[1], "14.42"), "198.51.100.91": health("p4", "", plat="ps4")})
            r7 = S.track_consoles(c7, fl7, scan=False)
            held._pl_good = {}
            c8 = {"consoles": [dict(same), {"id": "ps4", "platform": "ps4", "ip": "198.51.100.91", "console_id": "p4"}],
                  "ps5_ip": same["ip"], "ps4_ip": "198.51.100.91", "ftp": {"port": 2121}}
            r8 = S.track_consoles(c8, fl7, scan=False)
        finally:
            _pe.live_catalog, _pe.known_versions = was7
        ok("EF1: a console on another firmware now - its line names the slot copy made for other firmware, from its own "
           "answer, and only that one",
           r7 == ["PS5 is on firmware 14.42 now - it was 13.60.",
                  "PS5 is on firmware 14.42 now - Kstuff-NG there is the build for 1.00-13.60"]
           and r8 == ["PS5 is on firmware 14.42 now - it was 13.60."], (r7, r8))

        # EF2: ...SEEN AT START-UP: main()'s first pass runs before the server is set (a Fleet with no .server), and a console
        # updated while this PC's app was closed is seen there, once - so the answer kept on disk is what it reads.
        # And the line names the project WHOSE BYTES the copy is (its own `from`, else known-versions'), never the first
        # catalogue row that shares the stem: "kstuff" is three projects' stem.
        raw = {"api": 2, "console": owner[1], "platform": "PS5", "up": 60, "state": {"pm": [
            {"n": "kstuff", "f": "kstuff.elf", "slot": "kstuff", "sha": s13, "rv": "", "primary": True, "layout": 2},
            {"n": "kstuff", "f": "kstuff.elf", "slot": "kstuff9", "sha": "9a" * 32, "rv": "", "layout": 2}]}}
        elk = {"id": "elkerninostuff", "kind": "payload", "platform": "PS5", "file": "kstuff14.xx.elf",
               "title": "ElKerninoStuff", "repo": "someone/elkerninostuff", "fw_range": "14.00-14.42", "fw_layer": True}
        disk = S._pl_cid_file(owner[1])
        os.makedirs(os.path.dirname(disk), exist_ok=True)
        with io.open(disk, "w", encoding="utf-8") as f:
            json.dump({"at": time.time() - 3600, "cst": raw}, f)
        bare = type("Fl", (), {"reload": lambda self: None})()          # (no .server: main()'s first pass)
        was8 = (_pe.live_catalog, _pe.known_versions)
        _pe.live_catalog = lambda cfg, web: ({"items": [dict(elk, fw_range="1.00-13.60"), dict(kng)]}, "sig")
        _pe.known_versions = lambda root=None: {
            s13: {"version": "v1.06", "from": "EchoStretch/kstuff-ng", "asset": "kstuff.elf", "fw_range": "1.00-13.60"}}
        try:
            c9 = {"consoles": [dict(same), {"id": "ps4", "platform": "ps4", "ip": "198.51.100.91", "console_id": "p4"}],
                  "ps5_ip": same["ip"], "ps4_ip": "198.51.100.91", "ftp": {"port": 2121}}
            tracker_net({same["ip"]: health(owner[1], "14.42"), "198.51.100.91": health("p4", "", plat="ps4")})
            r9 = S.track_consoles(c9, bare, scan=False)
        finally:
            _pe.live_catalog, _pe.known_versions = was8
            os.remove(disk)
        ok("EF2: a firmware change seen at start-up (no server yet) still names what no longer fits, from the answer kept "
           "on disk - by the project whose bytes it is, and nothing for a copy whose project nobody names",
           r9 == ["PS5 is on firmware 14.42 now - it was 13.60.",
                  "PS5 is on firmware 14.42 now - Kstuff-NG there is the build for 1.00-13.60"], r9)

        # E4: an address set by hand
        cfg = {"consoles": [{"id": "ps5", "name": "PS5", "ip": "198.51.100.80", "platform": "ps5",
                             "console_id": owner[1], "fw": "13.60", "ftp_port": 2121}],
               "ps5_ip": "198.51.100.102", "ps4_ip": "", "ftp": {"port": 2121}}
        S.reconcile_consoles(cfg)
        a = cfg["consoles"][0]
        cfg2 = {"consoles": [{"id": "ps5", "name": "PS5", "ip": "198.51.100.80", "platform": "ps5",
                              "console_id": owner[1], "fw": "13.60", "ftp_port": 2121}],
                "ps5_ip": "198.51.100.80", "ps4_ip": "", "ftp": {"port": 2121}}
        S.reconcile_consoles(cfg2)
        b = cfg2["consoles"][0]
        ok("E4: an address set by hand forgets the console id and firmware; the same address keeps them",
           a.get("ip") == "198.51.100.102" and "console_id" not in a and "fw" not in a
           and b.get("console_id") == owner[1] and b.get("fw") == "13.60", (a, b))

        # E5: one entry per console - the person's entry learns the console the tracker had added
        cfg = {"consoles": [{"id": "ps5", "name": "PS5", "ip": "198.51.100.102", "platform": "ps5"},
                            {"id": "ps5-1", "name": "PS5 2", "ip": "198.51.100.102", "platform": "ps5",
                             "console_id": friend[1], "fw": "14.42", "added_by": "tracker"},
                            {"id": "ps4", "platform": "ps4", "ip": "198.51.100.91", "console_id": "p4"}],
               "ps5_ip": "198.51.100.102", "ps4_ip": "198.51.100.91", "ftp": {"port": 2121}}
        tracker_net({"198.51.100.102": health(friend[1], "14.42"), "198.51.100.91": health("p4", "", plat="ps4")})
        r5 = S.track_consoles(cfg, None, scan=False)
        ids = [(c.get("id"), c.get("console_id")) for c in cfg["consoles"]]
        ok("E5: the tracker's own entry goes when the person's entry learns the same console (one entry per console)",
           ids == [("ps5", friend[1]), ("ps4", "p4")] and len(r5) == 1, (ids, r5))

        # E6: 4.0.1's rule for an entry with no id, unchanged
        cfg = {"consoles": [{"id": "ps5", "platform": "ps5", "ip": "198.51.100.250"}], "ftp": {"port": 2121}}
        tracker_net({"198.51.100.99": health("cccc000000000003", "13.60")})
        r6 = S.track_consoles(cfg, None, scan=True)
        ok("E6: an entry with no id still follows the only console of its platform (as 4.0.1)",
           [(c["id"], c["ip"]) for c in cfg["consoles"]] == [("ps5", "198.51.100.99")] and len(r6) == 1,
           (cfg["consoles"], r6))

        # E7, E8: A PS4 KEEPS 4.0.1's RULE - the measured case: a PS4 that re-created the file behind its id
        def house4():
            return {"consoles": [{"id": "ps5", "name": "PS5", "platform": "ps5", "ip": owner[0], "console_id": owner[1],
                                  "fw": owner[2], "ftp_port": 2121},
                                 {"id": "ps4", "name": "PS4", "platform": "ps4", "ip": "198.51.100.87",
                                  "console_id": "d125ea52a73e6877", "ftp_port": 2121}],
                    "ps5_ip": owner[0], "ps4_ip": "198.51.100.87", "ftp": {"port": 2121}}
        cfg = house4()
        tracker_net({owner[0]: health(owner[1], owner[2]), "198.51.100.86": health("0000ffff0000aaaa", "", plat="ps4")})
        r7 = S.track_consoles(cfg, None, scan=True)
        r7b = S.track_consoles(cfg, None, scan=True)
        p4 = [c for c in cfg["consoles"] if c.get("platform") == "ps4"]
        ok("E7: a PS4 that moved and re-created its id is followed, as in 4.0.1 - the entry moves and takes the new "
           "id, the PS4 address follows, no second PS4",
           len(p4) == 1 and p4[0]["ip"] == "198.51.100.86" and p4[0]["console_id"] == "0000ffff0000aaaa"
           and cfg["ps4_ip"] == "198.51.100.86" and len(r7) == 1
           and r7[0].startswith("PS4 moved 198.51.100.87 -> 198.51.100.86") and r7b == [], (cfg["consoles"], r7, r7b))
        cfg = house4()
        tracker_net({owner[0]: health(owner[1], owner[2]), "198.51.100.87": health("0000ffff0000aaaa", "", plat="ps4")})
        r8 = S.track_consoles(cfg, None, scan=False)
        r8b = S.track_consoles(cfg, None, scan=False)
        p4 = [c for c in cfg["consoles"] if c.get("platform") == "ps4"]
        ok("E8: a PS4 whose address answers with a new id takes it, in 4.0.1's words - one PS4 entry, no firmware line",
           len(p4) == 1 and p4[0]["console_id"] == "0000ffff0000aaaa" and p4[0]["ip"] == "198.51.100.87"
           and r8 == ["PS4 at 198.51.100.87 is a different console than before"] and r8b == [],
           (cfg["consoles"], r8, r8b))

        # E9: THE BACKGROUND TRACKER LOOKS FOR AN ENTRY WHOSE ADDRESS ANOTHER CONSOLE ANSWERS ON
        p4h = health("d125ea52a73e6877", "", plat="ps4")
        a9 = loop_once(house4(), {owner[0]: health(friend[1], friend[2]), "198.51.100.87": p4h})
        b9 = loop_once(house4(), {owner[0]: health(owner[1], owner[2]), "198.51.100.87": p4h})
        c9 = loop_once(house4(), {owner[0]: health(owner[1], owner[2]),
                                  "198.51.100.87": health("0000ffff0000aaaa", "", plat="ps4")})
        ok("E9: the background tracker looks (a pass that may sweep) for a PS5 entry whose address answers with another "
           "console's id - not while every console answers as itself, nor for a PS4's new id",
           a9 == [True] and b9 == [False] and c9 == [False], (a9, b9, c9))

        # E10: THE WAY BACK - the chip of the console at the address already set (console_chosen)
        cfg = {"consoles": [{"id": "ps5", "name": "PS5", "ip": owner[0], "platform": "ps5", "console_id": owner[1],
                             "fw": owner[2], "ftp_port": 2121},
                            {"id": "ps5-1", "name": "PS5 2", "ip": owner[0], "platform": "ps5", "console_id": friend[1],
                             "fw": friend[2], "added_by": "tracker", "ftp_port": 2121}],
               "ps5_ip": owner[0], "ftp": {"port": 2121}, "console_chosen": "ps5"}
        S.reconcile_consoles(cfg)
        a10 = dict(cfg["consoles"][0])
        tracker_net({owner[0]: health(friend[1], friend[2])})
        r10 = S.track_consoles(cfg, None, scan=False)
        ok("E10: choosing the address already set again (console_chosen) forgets that entry's console id and firmware - "
           "the key is never kept - and the next pass learns the console there and drops the tracker's own entry",
           "console_id" not in a10 and "fw" not in a10 and "console_chosen" not in cfg
           and [(c["id"], c.get("console_id"), c.get("fw")) for c in cfg["consoles"]] == [("ps5", friend[1], friend[2])]
           and len(r10) == 1, (a10, cfg, r10))

        # E11: a console heard at an entry's address is not asked again by the look of the same pass
        cfg = {"consoles": [{"id": "ps5", "name": "PS5", "ip": owner[0], "platform": "ps5", "console_id": owner[1],
                             "fw": owner[2]}], "ps5_ip": owner[0], "ftp": {"port": 2121}}
        asked = []
        up = {owner[0]: health(friend[1], friend[2])}

        def probe11(ip, timeout=1.5):
            asked.append(ip)
            return dict(up[ip]) if ip in up else None
        S.console_probe = probe11
        S.discover_ps5 = lambda c: [{"ip": owner[0], "ports": [8710], "confirmed": True, "loader": False,
                                     "platform": "ps5"}]
        r11 = S.track_consoles(cfg, None, scan=True)
        ok("E11: a console heard at an entry's address is asked once in a pass - the look does not ask it again",
           asked.count(owner[0]) == 1 and len(r11) == 1, (asked, r11))

        # E12: START-UP'S AUTO-FIND (main) - the one entry is the person's PS5, switched off; another PS5 answers
        def found12(ip, plat="ps5", confirmed=True):
            return {"ip": ip, "ports": [8710], "confirmed": confirmed, "loader": False, "platform": plat}
        up = {"10.250.3.7": health(friend[1], friend[2])}
        S.console_probe = lambda ip, timeout=1.5: dict(up[ip]) if ip in up else None
        one = lambda **k: {"consoles": [dict({"id": "ps5", "name": "PS5", "ip": owner[0], "platform": "ps5",
                                              "console_id": owner[1], "fw": owner[2], "ftp_port": 2121}, **k)],
                           "ps5_ip": owner[0], "ftp": {"port": 2121}}
        cfg = one()
        h12 = S._autofind_other(cfg, found12("10.250.3.7"))
        line = S._further_console(cfg, cfg["consoles"], "10.250.3.7", h12, "PS5") if h12 else ""
        e0 = cfg["consoles"][0]
        up["10.250.3.8"] = health(owner[1], owner[2])
        moved = S._autofind_other(one(), found12("10.250.3.8"))
        no_id = S._autofind_other(one(console_id=""), found12("10.250.3.7"))
        guess = S._autofind_other(one(), found12("10.250.3.7", confirmed=False))
        ps4c = {"consoles": [{"id": "ps4", "name": "PS4", "ip": owner[0], "platform": "ps4", "console_id": "p4old"}],
                "ps4_ip": owner[0], "ftp": {"port": 2121}}
        up["10.250.3.9"] = health("p4new", "", plat="ps4")
        ps4 = S._autofind_other(ps4c, found12("10.250.3.9", plat="ps4"))
        src = io.open(SERVER_PATH, encoding="utf-8").read()              # (the file under test: --perturb passes a copy)
        body = src[src.index("    # If the saved PS5 isn't reachable, auto-find it on the LAN"):src.index("PS5 auto-find skipped")]
        ok("E12: start-up's auto-find never moves the one entry onto another PS5 - one that answers with its own id "
           "is added beside it (PS5 2) and the entry keeps its address, id and firmware; the same console at a new "
           "address, a guess, an entry with no id and a PS4's new id are 4.0.1's",
           h12 is not None and e0["ip"] == owner[0] and e0["console_id"] == owner[1] and e0["fw"] == owner[2]
           and [(c["id"], c["ip"], c.get("console_id")) for c in cfg["consoles"]][1:] == [("ps5-1", "10.250.3.7", friend[1])]
           and cfg["ps5_ip"] == owner[0] and "PS5 keeps its own entry" in line
           and moved is None and no_id is None and guess is None and ps4 is None
           and "other_h = _autofind_other(cfg, found[0])" in body and 'if plat != "ps4" and other_h is None:' in body
           and "_further_console(cfg, cfg[\"consoles\"], newip, other_h," in body,
           (h12, cfg, line, moved, no_id, guess, ps4))
    finally:
        S.console_probe, S.discover_ps5, S.save_config, S.PS5_FW_SUPPORTED = was


def loop_once(cfg, up):
    """start_console_tracker's loop, one pass, on this test's network (console_probe answers from `up`): the `scan`
    it hands track_consoles. Its thread is not started - its body is run here - and its clock is this test's: far
    apart, so the three minutes between looks have passed. Its second sleep ends it."""
    class Stop(BaseException):
        pass
    calls, bodies, ticks = [], [], [0]

    class Clock(object):
        @staticmethod
        def time():
            return 100000.0 + ticks[0] * 1000.0

        @staticmethod
        def sleep(_s):
            ticks[0] += 1
            if ticks[0] >= 2:
                raise Stop()

    class Th(object):
        def __init__(self, target=None, daemon=None, **_k):
            bodies.append(target)

        def start(self):
            pass
    was = (S.threading, S.time, S.track_consoles, S.seed_console_thumbs, S.console_probe)
    S.threading, S.time = types.SimpleNamespace(Thread=Th), Clock
    S.track_consoles = lambda c, fleet, log=None, scan=True, peers=None, live=None: calls.append(scan) or []
    S.seed_console_thumbs = lambda *a, **k: None
    S.console_probe = lambda ip, timeout=1.5: (dict(up[ip]) if ip in up else None)
    try:
        S.start_console_tracker(types.SimpleNamespace(cfg=cfg, fleet=None))
        try:
            bodies[0]()
        except Stop:
            pass
    finally:
        S.threading, S.time, S.track_consoles, S.seed_console_thumbs, S.console_probe = was
    return calls


# --------------------------------------------------------------------------------------------- #
# F, I - the page and its words                                                                  #
# --------------------------------------------------------------------------------------------- #
PAIR = re.compile(r'(?<![\w$.])([A-Za-z_]\w*)\s*:\s*"((?:[^"\\\n]|\\.)*)"')
ENTRY = re.compile(r'(?m)^  ([A-Za-z_]\w*):"((?:[^"\\\n]|\\.)*)"(?:,|\};)$')
NEW_KEYS = ["msg_discover_none_found", "msg_discover_found", "msg_discover_not_running", "msg_discover_fw",
            "msg_discover_fw_newer", "msg_discover_from_console", "msg_discover_start", "msg_discover_use",
            "msg_discover_tip_pldmgr", "msg_discover_tip_ftp", "msg_discover_tip_ftp_only", "msg_discover_tip_sony",
            "msg_discover_starting", "msg_start_running",
            "msg_start_already", "msg_start_other", "msg_start_silent", "msg_start_silent_fw", "msg_start_fw_newer",
            "msg_start_not_pldmgr", "msg_start_busy", "msg_start_no_build", "msg_start_not_taken",
            "msg_start_not_loaded", "msg_start_bad_address"]


def page_en(src):
    i = src.index("en:{", src.index("var I18N="))
    m = re.search(r'\{(?:[^"{}]|"(?:[^"\\\n]|\\.)*")*\}', src[i:])
    return dict((k, json.loads('"' + v + '"')) for k, v in PAIR.findall(m.group(0)))


def jsdef(src, name):
    """A top-level `function name(` of the page, braces matched; or `var name=[...]`."""
    m = re.search(r"(?m)^function\s+%s\s*\(" % re.escape(name), src)
    if not m:
        m = re.search(r"(?m)^var\s+%s\s*=" % re.escape(name), src)
        if not m:
            return ""
        end = src.find("];", m.end())
        return src[m.start():end + 2] if end > 0 else ""
    j, d = src.index("{", m.end()), 0
    for k in range(j, len(src)):
        if src[k] == "{":
            d += 1
        elif src[k] == "}":
            d -= 1
            if d == 0:
                return src[m.start():k + 1]
    return ""


def discover_click(src):
    a = src.find('$("#discover").onclick=function(){')
    if a < 0:
        return ""
    j, d = src.index("{", a), 0
    for k in range(j, len(src)):
        if src[k] == "{":
            d += 1
        elif src[k] == "}":
            d -= 1
            if d == 0:
                return "var DISCOVER_CLICK=" + src[a + len('$("#discover").onclick='):k + 1] + ";"
    return ""


HARNESS = r"""
var EN=__EN__, I18N={en:EN}, API="", APP_VERSION="4.0.2";
function t(k){ return Object.prototype.hasOwnProperty.call(EN,k)?EN[k]:k; }
function tsub(k,v){ var s=t(k),p; for(p in v){ if(v.hasOwnProperty(p)) s=s.split("{"+p+"}").join(String(v[p]==null?"":v[p])); } return s; }
function ico(n){ return "<i:"+n+">"; }
function esc(s){ return String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }
function errText(r,fb){ return (r&&(r.message||r.error))||fb; }
function E(tag){ this.tagName=String(tag||"div").toUpperCase(); this.className=""; this.children=[]; this.attrs={};
  this._text=null; this._html=""; this.style={}; this.disabled=false; this.onclick=null; this.type=""; this.value=""; }
E.prototype.appendChild=function(c){ this.children.push(c); return c; };
E.prototype.setAttribute=function(k,v){ this.attrs[k]=String(v); };
E.prototype.getAttribute=function(k){ return Object.prototype.hasOwnProperty.call(this.attrs,k)?this.attrs[k]:null; };
function textOf(n){ if(n.nodeType===3) return n.data; var s=(n._text!==null?n._text:String(n._html).replace(/<[^>]*>/g,""));
  for(var i=0;i<n.children.length;i++) s+=textOf(n.children[i]); return s; }
Object.defineProperty(E.prototype,"textContent",{get:function(){ return textOf(this); },set:function(v){ this.children=[]; this._html=""; this._text=String(v); }});
Object.defineProperty(E.prototype,"innerHTML",{get:function(){ return this._html; },set:function(v){ this.children=[]; this._text=null; this._html=String(v); }});
function el(tag,cls,html){ var e=new E(tag); if(cls) e.className=cls; if(html!=null) e.innerHTML=html; return e; }
var OUT=new E("div"), BOX={ps5:new E("div"),ps4:new E("div")}, INPUT={ps5:new E("input"),ps4:new E("input")}, RO=false;
INPUT.ps5.attrs["data-plat"]="ps5"; INPUT.ps4.attrs["data-plat"]="ps4";
var DISCOVER_BTN=new E("button");
function $(s){ return s==="#discoverResults"?OUT:(s==="#discover"?DISCOVER_BTN:new E("div")); }
var document={createTextNode:function(s){ return {nodeType:3,data:String(s)}; },
  querySelectorAll:function(s){ return (s==="#conBlocks .afound"&&!RO)?[BOX.ps5,BOX.ps4]:[]; },
  querySelector:function(s){ var m=/input\.addr\[data-plat="(ps[45])"\]/.exec(s); return (m&&!RO)?INPUT[m[1]]:null; }};
function conEl(p,k){ return (k==="found"&&!RO)?BOX[p]:null; }
function setReadOnly(){ return RO; }
var state={config:{ps5_ip:"10.0.0.80",ps4_ip:"10.0.0.91"}}, SET={found:null};
var NETLOG=[], REPLY={}, PENDING={}, TOASTS=[], COMMITS=[], SAVES=[], LOADS=0, HEALTHS=0;
function setSave(p){ SAVES.push(JSON.parse(JSON.stringify(p))); return Promise.resolve(true); }
function api(path,opts,ms){ NETLOG.push({path:path,method:(opts&&opts.method)||"GET",headers:(opts&&opts.headers)||{},body:(opts&&opts.body)||null,ms:ms});
  var r=REPLY[path]; if(r==="pending") return new Promise(function(res,rej){ PENDING[path]={res:res,rej:rej}; });
  if(r==="reject") return Promise.reject(new Error("silent"));
  return Promise.resolve(r===undefined?{}:JSON.parse(JSON.stringify(r))); }
function toast(m,k){ TOASTS.push([String(m),k||""]); }
function setCommitAddr(box){ COMMITS.push(box.attrs["data-plat"]+"="+box.value); }
function loadConsoles(){ LOADS++; } function refreshHealth(){ HEALTHS++; }
__BODY__
/* A line's buttons: its own, and those of its button group (.fbtns), in order. */
function lineButtons(c){ var out=[]; c.children.forEach(function(k){ if(k.tagName==="BUTTON") out.push(k);
  else if(String(k.className).indexOf("fbtns")>=0) k.children.forEach(function(b){ if(b.tagName==="BUTTON") out.push(b); }); }); return out; }
function kids(box){ return box.children.map(function(c){
  if(c.nodeType===3) return {kind:"text",text:c.data};
  if(String(c.className).indexOf("fline")>=0){
    var tx=c.children.filter(function(k){ return k.className==="ftx"; })[0];
    return {kind:"line",text:tx?textOf(tx):"",hint:c.getAttribute("data-hintx"),
            first:c.children.length?String(c.children[0].className||""):"",
            buttons:lineButtons(c).map(function(b){
              return {text:textOf(b),act:b.getAttribute("data-act"),disabled:!!b.disabled,cls:b.className}; })};
  }
  if(c.tagName==="BUTTON") return {kind:"chip",text:textOf(c),hint:c.getAttribute("data-hintx")};
  return {kind:"other",text:textOf(c)}; }); }
function view(){ return {out:textOf(OUT),outKids:kids(OUT),ps5:kids(BOX.ps5),ps4:kids(BOX.ps4)}; }
function btn(box,act){ for(var i=0;i<box.children.length;i++){ var c=box.children[i]; if(String(c.className).indexOf("fline")<0) continue;
  var bs=lineButtons(c); for(var j=0;j<bs.length;j++) if(bs[j].getAttribute("data-act")===act) return bs[j]; } return null; }
function pressChip(box,tag){ for(var i=0;i<box.children.length;i++){ var c=box.children[i]; if(c.tagName==="BUTTON"&&c.onclick){ c.onclick(); return; } }
  MISSING.push(tag+":chip"); }
function settle(){ return new Promise(function(r){ setTimeout(r,5); }); }
/* A press of a button that is not there is recorded, never thrown: every scenario after it still runs. */
var MISSING=[];
function press(box,act,tag){ var b=btn(box,act); if(b&&b.onclick) b.onclick(); else MISSING.push(tag+":"+act); }
var PLD={ip:"10.0.0.102",ports:[8084,2121],confirmed:false,loader:false,platform:"ps5",shop:false,version:"",pldmgr:"0.6.6",
         fw:"14.42",fw_from:"sony",supported:true,name:"PS5-123",host_id:"0123456789AB",state:"pldmgr"};
var SHOPC={ip:"10.0.0.80",ports:[8710,8084],confirmed:true,loader:false,platform:"ps5",shop:true,version:"4.0.2",pldmgr:"0.6.6",
           fw:"13.60",fw_from:"shop",supported:true,name:"",host_id:"",state:"shop"};
var GH={ip:"10.0.0.91",ports:[2121],confirmed:false,loader:true,platform:"ps4",shop:false,version:"",pldmgr:"",fw:"",
        fw_from:"",supported:null,name:"",host_id:"",state:"ftp"};
function copy(o){ return JSON.parse(JSON.stringify(o)); }
var R={};
(async function(){
  SET.found=[copy(SHOPC),copy(PLD),copy(GH)]; setPaintFound(); R.s1=view();
  var p=copy(PLD); p.fw="15.00"; p.supported=false; SET.found=[p]; setPaintFound(); R.s2=view();
  var f=copy(PLD); f.state="ftp"; f.pldmgr=""; f.fw=""; f.supported=null; SET.found=[f]; setPaintFound(); R.s3=view();
  var same=copy(PLD); same.ip="10.0.0.80"; SET.found=[same]; setPaintFound(); R.s4=view();
  SET.found=[]; setPaintFound(); R.s5=view();
  OUT.textContent="(the Find button's own words)"; SET.found=null; setPaintFound(); R.s6=view();
  var old={ip:"10.0.0.102",ports:[8084,2121],confirmed:false,loader:false,platform:""}; SET.found=[old]; setPaintFound(); R.s12=view();
  /* F7: Find never edits a box; Use this address does */
  INPUT.ps5.value="10.0.0.80"; COMMITS=[]; SET.found=[copy(PLD)]; setPaintFound();
  R.s7a={value:INPUT.ps5.value,commits:COMMITS.slice()};
  press(BOX.ps5,"use","s7"); R.s7b={value:INPUT.ps5.value,commits:COMMITS.slice(),net:NETLOG.slice()};
  /* F8: Start it there */
  INPUT.ps5.value="10.0.0.80"; NETLOG=[]; TOASTS=[]; COMMITS=[]; LOADS=0; REPLY["/api/console/start-shop"]="pending";
  SET.found=[copy(PLD)]; setPaintFound(); press(BOX.ps5,"start","s8"); await settle();
  R.s8a={view:view(),net:NETLOG.slice(),commits:COMMITS.slice()};
  if(PENDING["/api/console/start-shop"]) PENDING["/api/console/start-shop"].res({ok:true,why:"msg_start_running",args:{ip:"10.0.0.102",ver:"4.0.2"},version:"4.0.2",message:"PKG MUTANT SHOP 4.0.2 is running on 10.0.0.102"});
  await settle(); await settle();
  R.s8b={view:view(),toasts:TOASTS.slice(),loads:LOADS};
  /* F9: a refusal by its key, not by the PC's words */
  TOASTS=[]; REPLY["/api/console/start-shop"]={ok:false,why:"msg_start_fw_newer",args:{fw:"15.00",top:"14.42"},message:"English words from the PC"};
  SET.found=[copy(PLD)]; setPaintFound(); press(BOX.ps5,"start","s9"); await settle(); await settle();
  R.s9={view:view(),toasts:TOASTS.slice()};
  /* F10: a console's own page */
  BOX.ps5.innerHTML=""; BOX.ps4.innerHTML=""; RO=true; SET.found=[copy(PLD)]; setPaintFound(); R.s10=view(); RO=false;
  /* F11: the Find button's handler */
  REPLY["/api/discover"]={found:[copy(SHOPC),copy(PLD)]}; DISCOVER_CLICK.call(DISCOVER_BTN); await settle(); await settle(); R.s11a=view();
  REPLY["/api/discover"]={found:[]}; DISCOVER_CLICK.call(DISCOVER_BTN); await settle(); await settle(); R.s11b=view();
  /* F13: the caption says what answered - its FTP server alone, Sony's discovery alone, both */
  var e1=copy(PLD); e1.ip="10.0.0.111"; e1.state="ftp"; e1.pldmgr=""; e1.ftp="etahen"; e1.sony=false; e1.fw=""; e1.supported=null;
  var e2=copy(PLD); e2.ip="10.0.0.112"; e2.state="ftp"; e2.pldmgr=""; e2.ftp=""; e2.sony=true;
  var e3=copy(PLD); e3.ip="10.0.0.113"; e3.state="ftp"; e3.pldmgr=""; e3.ftp="ftpsrv"; e3.sony=true;
  SET.found=[e1,e2,e3]; setPaintFound(); R.s13=view();
  /* F2: a firmware this version cannot run on, found without Payload Manager */
  var nf=copy(PLD); nf.state="ftp"; nf.pldmgr=""; nf.ftp="etahen"; nf.sony=true; nf.fw="15.00"; nf.supported=false;
  SET.found=[nf]; setPaintFound(); R.s14=view();
  /* F14: the chip of the console at the address already set chooses it again; another address is put in the box */
  SAVES=[]; COMMITS=[]; LOADS=0; INPUT.ps5.value="10.0.0.80"; SET.found=[copy(SHOPC)]; setPaintFound(); pressChip(BOX.ps5,"s15a");
  await settle(); await settle(); R.s15a={saves:SAVES.slice(),commits:COMMITS.slice(),loads:LOADS};
  var oc=copy(SHOPC); oc.ip="10.0.0.81"; SAVES=[]; COMMITS=[]; SET.found=[oc]; setPaintFound(); pressChip(BOX.ps5,"s15b");
  await settle(); R.s15b={saves:SAVES.slice(),commits:COMMITS.slice(),value:INPUT.ps5.value};
  R.missing=MISSING; console.log(JSON.stringify(R));
})().catch(function(e){ console.log(JSON.stringify({error:String(e&&e.stack||e)})); });
"""


def run_page(src, en):
    # (4.0.3: where a find stands and what it may be offered - setFoundFor, setAddrBox, setAddAsBtn, setAddConsole;
    #  tools/test_two_consoles_page.py runs them with two PS5s)
    names = ["setPaintFound", "setFoundLine", "setStartShop", "setStartSaid", "SET_START_SAID",
             "setFoundFor", "setAddrBox", "setAddAsBtn", "setAddConsole"]
    parts = [jsdef(src, n) for n in names] + [discover_click(src)]
    missing = [n for n, p in zip(names + ["#discover"], parts) if not p]
    if missing:
        return None, "the page has no %s" % ", ".join(missing)
    js = HARNESS.replace("__EN__", json.dumps(en)).replace("__BODY__", "\n".join(parts))
    p = os.path.join(WORK, "page_harness.js")
    io.open(p, "w", encoding="utf-8").write(js)
    r = subprocess.run(["node", p], capture_output=True, encoding="utf-8", errors="replace", timeout=120)
    try:
        out = json.loads((r.stdout or "").strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None, "node: %s %s" % ((r.stdout or "")[-400:], (r.stderr or "")[-800:])
    if out.get("error"):
        return None, out["error"][:1500]
    return out, ""


F_CHECKS = (
    "F1: a PS5 found by Payload Manager is one line - address, not running, firmware - with Start it there and Use "
    "this address",
    "F1: ...its caption names Payload Manager's version",
    "F2: a firmware newer than this version supports: the words say so, no Start it there",
    "F3: a PS5 found only by FTP: start it from the console, no Start it there",
    "F4: no Use this address for the address already set",
    "F5: the line over the cards is never blank after a look - found n, or none found in the new words",
    "F5: a look under way leaves that line to the Find button",
    "F6: a console our shop answers on keeps its chip; a PS4 jailbreak keeps its chip; an older PC's find is a chip",
    "F7: Find never edits an address box; Use this address writes it and saves it",
    "F8: Start it there posts /api/console/start-shop with X-PMS-Request and the address, and holds both buttons "
    "while it runs",
    "F8: ...started: the line becomes the console's chip and the line over the cards says so",
    "F9: a refusal is said by its key, in the reader's language, not by the PC's English",
    "F10: on a console's own page the line stands under the line over the cards, with no Use this address",
    "F11: the Find button's own line: found n, or the new none-found words",
    "F12: the line's buttons stand in one group before its words, so the words flow round them",
    "F13: the caption says what answered - its FTP server alone, Sony's discovery alone, or both",
    "F2: ...found without Payload Manager on such a firmware: no \"start it from the console\", and the caption says "
    "there is no PKG MUTANT SHOP for it yet",
    "F14: the chip of the console at the address already set chooses it again (console_chosen); another address is "
    "put in the box and saved, as before")


def t_f_page():
    src = io.open(PAGE_PATH, encoding="utf-8").read()
    en = page_en(src)
    o, why = run_page(src, en)
    if not ok("F0: the page's find-a-console functions run in node", o is not None, why):
        # NOTHING OF THE PAGE COULD BE ASKED, SO NONE OF ITS CHECKS HOLDS: each is failed by name, never
        # left out - a check that is not there reads as green in a perturbation run.
        for n in F_CHECKS:
            ok(n, False, "the page's functions did not run")
        return
    nr, start_l, use_l = en["msg_discover_not_running"], en["msg_discover_start"], en["msg_discover_use"]
    s1 = o["s1"]
    line = [k for k in s1["ps5"] if k["kind"] == "line"]
    ln = line[0] if line else {}
    ok("F1: a PS5 found by Payload Manager is one line - address, not running, firmware - with Start it there and "
       "Use this address",
       len(line) == 1 and ln["text"] == "10.0.0.102 - %s - firmware 14.42" % nr
       and [b["text"] for b in ln["buttons"]] == [start_l, use_l]
       and all(not b["disabled"] for b in ln["buttons"]) and "needspc" in ln["buttons"][0]["cls"], s1)
    ok("F1: ...its caption names Payload Manager's version",
       ln.get("hint") == en["msg_discover_tip_pldmgr"].replace("{pv}", "0.6.6"), ln.get("hint"))
    l2 = [k for k in o["s2"]["ps5"] if k["kind"] == "line"]
    ok("F2: a firmware newer than this version supports: the words say so, no Start it there",
       l2 and l2[0]["text"] == "10.0.0.102 - %s - %s" % (nr, en["msg_discover_fw_newer"].replace("{fw}", "15.00"))
       and [b["act"] for b in l2[0]["buttons"]] == ["use"], o["s2"])
    l3 = [k for k in o["s3"]["ps5"] if k["kind"] == "line"]
    ok("F3: a PS5 found only by FTP: start it from the console, no Start it there",
       l3 and l3[0]["text"] == "10.0.0.102 - %s - %s" % (nr, en["msg_discover_from_console"])
       and [b["act"] for b in l3[0]["buttons"]] == ["use"] and l3[0]["hint"] == en["msg_discover_tip_ftp"], o["s3"])
    l4 = [k for k in o["s4"]["ps5"] if k["kind"] == "line"]
    ok("F4: no Use this address for the address already set",
       l4 and [b["act"] for b in l4[0]["buttons"]] == ["start"], o["s4"])
    ok("F5: the line over the cards is never blank after a look - found n, or none found in the new words",
       s1["out"] == en["msg_discover_found"].replace("{n}", "3") and o["s5"]["out"] == en["msg_discover_none_found"]
       and "Payload Manager" in en["msg_discover_none_found"] and o["s5"]["ps5"] == [] and o["s5"]["ps4"] == [],
       (s1["out"], o["s5"]["out"]))
    ok("F5: a look under way leaves that line to the Find button",
       o["s6"]["out"] == "(the Find button's own words)" and o["s6"]["ps5"] == [], o["s6"])
    chips5 = [k for k in s1["ps5"] if k["kind"] == "chip"]
    chips4 = [k for k in s1["ps4"] if k["kind"] == "chip"]
    ok("F6: a console our shop answers on keeps its chip; a PS4 jailbreak keeps its chip; an older PC's find is a "
       "chip",
       len(chips5) == 1 and "10.0.0.80" in chips5[0]["text"] and "8710, 8084" in (chips5[0]["hint"] or "")
       and len(chips4) == 1 and "10.0.0.91" in chips4[0]["text"]
       and [k["kind"] for k in o["s12"]["ps5"]] == ["chip"], (chips5, chips4, o["s12"]))
    ok("F7: Find never edits an address box; Use this address writes it and saves it",
       o["s7a"] == {"value": "10.0.0.80", "commits": []} and o["s7b"]["value"] == "10.0.0.102"
       and o["s7b"]["commits"] == ["ps5=10.0.0.102"], (o["s7a"], o["s7b"]))
    a = o["s8a"]
    posts = [n for n in a["net"] if n["path"] == "/api/console/start-shop"]
    l8 = [k for k in a["view"]["ps5"] if k["kind"] == "line"]
    ok("F8: Start it there posts /api/console/start-shop with X-PMS-Request and the address, and holds both buttons "
       "while it runs",
       len(posts) == 1 and posts[0]["method"] == "POST" and posts[0]["headers"].get("X-PMS-Request") == "1"
       and json.loads(posts[0]["body"]) == {"ip": "10.0.0.102"} and posts[0]["ms"] >= 360000
       and l8 and all(b["disabled"] for b in l8[0]["buttons"]) and len(l8[0]["buttons"]) == 2
       and a["view"]["out"] == en["msg_discover_starting"].replace("{ip}", "10.0.0.102") and a["commits"] == [],
       a)
    b = o["s8b"]
    want = en["msg_start_running"].replace("{ver}", "4.0.2").replace("{ip}", "10.0.0.102")
    ok("F8: ...started: the line becomes the console's chip and the line over the cards says so",
       [k["kind"] for k in b["view"]["ps5"]] == ["chip"] and b["view"]["out"] == want
       and b["toasts"] == [[want, "ok"]] and b["loads"] == 1, b)
    want9 = en["msg_start_fw_newer"].replace("{fw}", "15.00").replace("{top}", "14.42")
    l9 = [k for k in o["s9"]["view"]["ps5"] if k["kind"] == "line"]
    ok("F9: a refusal is said by its key, in the reader's language, not by the PC's English",
       o["s9"]["view"]["out"] == want9 and o["s9"]["toasts"] == [[want9, "err"]]
       and l9 and not any(x["disabled"] for x in l9[0]["buttons"]), o["s9"])
    s10 = o["s10"]
    l10 = [k for k in s10["outKids"] if k["kind"] == "line"]
    ok("F10: on a console's own page the line stands under the line over the cards, with no Use this address",
       s10["ps5"] == [] and l10 and l10[0]["text"].startswith("PS5 10.0.0.102 - ")
       and [x["act"] for x in l10[0]["buttons"]] == ["start"]
       and s10["outKids"][0] == {"kind": "text", "text": en["msg_discover_found"].replace("{n}", "1")}, s10)
    ok("F11: the Find button's own line: found n, or the new none-found words",
       o["s11a"]["out"] == en["msg_discover_found"].replace("{n}", "2") and o["s11b"]["out"] == en["msg_discover_none_found"]
       and [k["kind"] for k in o["s11a"]["ps5"]] == ["chip", "line"], (o["s11a"]["out"], o["s11b"]["out"]))
    l13 = [k for k in o["s13"]["ps5"] if k["kind"] == "line"]
    ok("F12: the line's buttons stand in one group before its words, so the words flow round them",
       ln.get("first") == "fbtns" and len(l13) == 3 and all(k.get("first") == "fbtns" for k in l13)
       and all(k.get("first") == "fbtns" for k in l2 + l3 + l4), [(k.get("first"), k["text"][:30]) for k in [ln] + l13])
    ok("F13: the caption says what answered - its FTP server alone, Sony's discovery alone, or both",
       [k["hint"] for k in l13] == [en["msg_discover_tip_ftp_only"], en["msg_discover_tip_sony"], en["msg_discover_tip_ftp"]]
       and len(set(en[k] for k in ("msg_discover_tip_ftp_only", "msg_discover_tip_sony", "msg_discover_tip_ftp"))) == 3,
       [k["hint"] for k in l13])
    l14 = [k for k in o["s14"]["ps5"] if k["kind"] == "line"]
    ok("F2: ...found without Payload Manager on such a firmware: no \"start it from the console\", and the caption says "
       "there is no PKG MUTANT SHOP for it yet",
       l14 and l14[0]["text"] == "10.0.0.102 - %s - %s" % (nr, en["msg_discover_fw_newer"].replace("{fw}", "15.00"))
       and l14[0]["hint"] == en["phb_fw_none"].replace("{name}", "PKG MUTANT SHOP").replace("{fw}", "15.00")
       and [b["act"] for b in l14[0]["buttons"]] == ["use"], o["s14"])
    ok("F14: the chip of the console at the address already set chooses it again (console_chosen); another address is "
       "put in the box and saved, as before",
       o["s15a"] == {"saves": [{"ps5_ip": "10.0.0.80", "console_chosen": "ps5"}], "commits": [], "loads": 1}
       and o["s15b"]["commits"] == ["ps5=10.0.0.81"] and o["s15b"]["saves"] == [] and not o.get("missing"),
       (o["s15a"], o["s15b"], o.get("missing")))


def t_i_words():
    src = io.open(PAGE_PATH, encoding="utf-8").read()
    en = page_en(src)
    langs = {}
    for fn in sorted(os.listdir(LANG_DIR)):
        if fn.endswith(".js"):
            langs[fn[:-3]] = dict((k, json.loads('"' + v + '"'))
                                  for k, v in ENTRY.findall(io.open(os.path.join(LANG_DIR, fn), encoding="utf-8").read()))
    ph = re.compile(r"\{[a-z_]+\}")
    bad = []
    for code, d in sorted(langs.items()):
        for k in NEW_KEYS:
            if k not in d:
                bad.append("%s has no %s" % (code, k))
            elif sorted(ph.findall(d[k])) != sorted(ph.findall(en.get(k, ""))):
                bad.append("%s %s: %s" % (code, k, ph.findall(d[k])))
    ok("I1: every new key is in English and in all 24 languages, with the English placeholders",
       len(langs) == 24 and all(k in en for k in NEW_KEYS) and not bad, bad[:6])
    names = []
    every = dict(langs, en=en)
    for code, d in sorted(every.items()):
        st, us = d.get("msg_discover_start", "?").lower(), d.get("msg_discover_use", "?").lower()
        if st not in d.get("msg_discover_tip_pldmgr", "").lower() or us not in d.get("msg_discover_tip_pldmgr", "").lower():
            names.append("%s: msg_discover_tip_pldmgr" % code)
        for k in ("msg_start_other", "msg_start_silent_fw", "msg_start_not_taken"):
            if st not in d.get(k, "").lower():
                names.append("%s: %s" % (code, k))
    ok("I2: in every language the caption and the sentences name Start it there and Use this address as the "
       "buttons do", not names, names[:6])
    lst = re.search(r"var SET_START_SAID=\[([^\]]*)\]", src)
    page_keys = sorted(re.findall(r'"([a-z_]+)"', lst.group(1))) if lst else []
    pc_keys = sorted(k for k in S.SENTENCE_EN if k.startswith("msg_start_"))
    used = sorted(set(re.findall(r'add_answer\("(msg_start_[a-z_]+)"', io.open(SERVER_PATH, encoding="utf-8").read())))
    ok("I3: the page's start sentences are exactly the PC's (SET_START_SAID = SENTENCE_EN's msg_start_*; the same "
       "English)",
       page_keys == pc_keys == used and all(en.get(k) == S.SENTENCE_EN[k] for k in pc_keys),
       (page_keys, pc_keys, used, [k for k in pc_keys if en.get(k) != S.SENTENCE_EN.get(k)]))


# --------------------------------------------------------------------------------------------- #
# perturbations                                                                                  #
# --------------------------------------------------------------------------------------------- #
PERTURBATIONS = [
    ("pldmgr_identity marks its two GETs with X-PLDMGR-Request", "server",
     [('        with urllib.request.urlopen("http://%s:%d%s" % (ip, int(port), path), timeout=timeout) as r:\n',
       '        with urllib.request.urlopen(urllib.request.Request("http://%s:%d%s" % (ip, int(port), path), '
       'headers={"X-PLDMGR-Request": "1"}), timeout=timeout) as r:\n')],
     ["A2: Payload Manager was asked /version and /list_payloads only, unmarked, and nothing was POSTed"]),
    ("any JSON on 8084 is Payload Manager (its document's shape not checked)", "server",
     [('    if not (me.get("id") == "pldmgr" or on_console or (legacy is not None and not paths)):\n        return None\n',
       '    if False:\n        return None\n')],
     ["A3: other JSON on 8084 is no console"]),
    ("Sony's discovery takes any system-version (the shipped list ignored)", "server",
     [("    if n in PS5_FW_SHIPPED or n > max(PS5_FW_SHIPPED):\n", "    if True:\n")],
     ["B2: system-version: 08050001 is no firmware, 15000001 is 15.00, 14410001 is none, garbage is none",
      "A4: a PS5 named only by its FTP server and Sony's discovery is found as state ftp, and 08.05 is no firmware"]),
    ("Sony's discovery drops a firmware newer than its list", "server",
     [("    if n in PS5_FW_SHIPPED or n > max(PS5_FW_SHIPPED):\n", "    if n in PS5_FW_SHIPPED:\n")],
     ["B2: system-version: 08050001 is no firmware, 15000001 is 15.00, 14410001 is none, garbage is none",
      "D6: a firmware above PS5_FW_SUPPORTED is refused in words, and nothing is sent"]),
    ("Sony's discovery asked from any local port (9303-9319 not bound)", "server",
     [('                s.bind(("0.0.0.0", lp))\n', '                s.bind(("0.0.0.0", 0))\n')],
     ["A1: its firmware is Sony's discovery's - 14.42, fw_from sony, its name and host id",
      "A16: Sony's discovery was asked from a local port in 9303-9319, of the hosts the sweep found only, on port 9302"]),
    ("the first phase back to 0.35 s a port", "server",
     [("\nDISCOVERY_CONNECT_TIMEOUT = 0.6\n", "\nDISCOVERY_CONNECT_TIMEOUT = 0.35\n")],
     ["A11: a 0.5 s handshake is found with the default time per port"]),
    ("the first phase's threads waited for a fixed 3 s", "server",
     [("    end = time.monotonic() + len(ports) * timeout + 1.0\n", "    end = time.monotonic() + 3.0\n")],
     ["A12: the first phase waits as long as its slowest host can take (a 3.9 s host at 1.0 s a port)"]),
    ("a loader port from the config is swept (DISCOVERY_NEVER_PORTS not applied)", "server",
     [("                  if 0 < p < 65536 and p not in DISCOVERY_NEVER_PORTS)\n", "                  if 0 < p < 65536)\n")],
     ["A10: no look opens 744, 9020, 9021 or 9090 - not even when the config names 9090 as the FTP port"]),
    ("no pms.log line for a look", "server",
     [('    print(_discovery_said(list(_SWEEP_STATE["bases"]), found, ports, timeout, time.monotonic() - t0))\n',
       "    pass\n")],
     ["A13: one pms.log line per look, naming the network and what each console said"]),
    ("a PS5 found by its Payload Manager comes back with 4.0.1's empty platform", "server",
     [('            plat, state = "ps5", "pldmgr"\n', '            plat, state = "", "pldmgr"\n')],
     ["A1: a PS5 with Payload Manager and no shop is found - platform ps5, state pldmgr, not confirmed, "
      "Payload Manager 0.6.6"]),
    ("a found shop's own firmware never read", "server",
     [('        if says and _fw_num(said.get("fw")) is not None:\n', "        if False:\n")],
     ["A7: a console our shop answers on - confirmed, shop, state shop, its version and firmware (fw_from shop)"]),
    ("_identifies_as_console does not pass on the shop's version and firmware", "server",
     [('        out["version"] = str(h.get("version") or "")\n        out["fw"] = str(h.get("fw") or "")\n', "")],
     ["A7: a console our shop answers on - confirmed, shop, state shop, its version and firmware (fw_from shop)"]),
    ("a host whose shop says it is a PC is kept", "server",
     [("        if says is False:\n            return None                 # it told us it is not a console. Believe it.\n",
       "        if False:\n            return None\n")],
     ["A9: a host whose shop says it is a PC is dropped, even with Payload Manager's answers on 8084"]),
    ("Start it there loads as a GET", "server",
     [('            _pm_call(ip, "/loadpayload:" + quote(target, safe="/:"), method="POST", body=b"", timeout=30)\n',
       '            _pm_call(ip, "/loadpayload:" + quote(target, safe="/:"), method="GET", timeout=30)\n')],
     ["D1: Start it there: manage:check, the upload (mode replace for the slot there, octet-stream, every byte), the "
      "load, then the shop answers",
      "D2: every request that changes something is a POST with X-PLDMGR-Request, and no state change went as a GET"]),
    ("Payload Manager's own header dropped from the start lane", "server",
     [('    hdr = {"X-PLDMGR-Request": "1"} if marked else {}\n', "    hdr = {}\n")],
     ["D1: Start it there: manage:check, the upload (mode replace for the slot there, octet-stream, every byte), the "
      "load, then the shop answers"]),
    ("Start it there loads a predicted path", "server",
     [("        target = _pm_listed_path(ip, key)\n",
       '        target = "/data/pldmgr/payloads/local/pkg-mutant-shop/" + START_SHOP_FILE\n')],
     ["D3: the load is of the path Payload Manager lists after the upload, never a predicted one (mode new)"]),
    ("Start it there does not ask whether the address is Payload Manager", "server",
     [("    pm = pldmgr_identity(ip)\n    if not pm:\n        return 409, add_answer(\"msg_start_not_pldmgr\"",
       "    pm = pldmgr_identity(ip) or {\"version\": \"?\"}\n    if not pm:\n        return 409, add_answer(\"msg_start_not_pldmgr\"")],
     ["D4: an address that is not Payload Manager is refused, and nothing is POSTed to it"]),
    ("Start it there sends to a firmware above PS5_FW_SUPPORTED", "server",
     [("    if fw and ps5_fw_supported(fw) is False:\n        say(", "    if False:\n        say(")],
     ["D6: a firmware above PS5_FW_SUPPORTED is refused in words, and nothing is sent"]),
    ("two starts at once for one address", "server",
     [("        if ip in _START_SHOP_BUSY:\n", "        if False:\n")],
     ["D7: one start at a time per address"]),
    ("started when Payload Manager took the bytes (no wait for the shop)", "server",
     [("    # 5. STARTED ONLY WHEN THE SHOP ANSWERS, and with the version that was sent.\n",
       '    return 200, add_answer("msg_start_running", {"ip": ip, "ver": want}, ok=True, state="started", version=want)\n')],
     ["D8: a shop that never answers is did_not_start, within the wait",
      "D11: a different build answering is said - not started"]),
    ("any version answering counts as started", "server",
     [("        if v == want:\n", "        if v:\n")],
     ["D11: a different build answering is said - not started"]),
    ("a non-loopback address taken in test mode", "server",
     [('    if PMS_TEST_MODE and not ip.startswith("127."):\n', "    if False:\n")],
     ["D5: in test mode a non-loopback address is refused before anything is asked"]),
    ("a public address taken", "server",
     [("    if not PMS_TEST_MODE and not _is_private_v4(ip):\n", "    if False:\n")],
     ["D5: a public address is refused before anything is asked"]),
    ("the route takes a POST without X-PMS-Request", "server",
     [('            return self._json({"ok": False, "error": "not_marked",\n'
       '                               "message": "This request is not one this app sends, so nothing was sent."}, 403)\n',
       "            pass\n")],
     ["G1: an unmarked POST is refused and starts nothing"]),
    ("the route takes a page that hides where it is from, and a cross-site request", "server",
     [("        if not self._add_origin_ok():\n            return self._refuse_cross_site()\n"
       "        if (self.headers.get(\"X-PMS-Request\") or \"\").strip() != \"1\":\n"
       "            return self._json({\"ok\": False, \"error\": \"not_marked\",\n"
       "                               \"message\": \"This request is not one this app sends, so nothing was sent.\"}",
       "        if False:\n            return self._refuse_cross_site()\n"
       "        if (self.headers.get(\"X-PMS-Request\") or \"\").strip() != \"1\":\n"
       "            return self._json({\"ok\": False, \"error\": \"not_marked\",\n"
       "                               \"message\": \"This request is not one this app sends, so nothing was sent.\"}")],
     ["G2: a page that hides where it is from (Referer null) is refused",
      "G3: a cross-site request with no Origin of this network is refused"]),
    ("a different console id at an entry's address taken over again (4.0.1)", "server",
     [("            if _another_console(c, h):\n                others.append(",
       "            if False:\n                others.append(")],
     ["E2: a different console id at an entry's address is a console of its own - the entry keeps its id and firmware"]),
    ("the fallback moves an entry onto a console that names another id (4.0.1)", "server",
     [("            if want_id and want_plat == \"ps5\":\n                other = [", "            if False:\n                other = [")],
     ["E1: two PS5s - the first PS5's entry keeps its address, id and firmware while the second answers (no move, no "
      "firmware line)"]),
    ("a firmware line for an id learned in the same pass", "server",
     [('                if c.get("fw") and was_id and was_id == cid:\n', '                if c.get("fw"):\n')],
     ["E3: no firmware line for an id learned in the same pass"]),
    ("\"newer SDK\" for a firmware this build runs on", "server",
     [('    if _plat_of(c) == "ps5" and ps5_fw_supported(fwv) is True:\n        return line\n',
       "    if False:\n        return line\n")],
     ["E3: no \"newer SDK\" for a firmware this build runs on; kept above it"]),
    ("an address set by hand keeps the old console's id and firmware", "server",
     [('            if str(mine[0].get("ip") or "").strip() != ip or chosen == plat:\n                mine[0].pop("console_id", None)\n',
       '            if chosen == plat:\n                mine[0].pop("console_id", None)\n')],
     ["E4: an address set by hand forgets the console id and firmware; the same address keeps them"]),
    ("the tracker's own entry kept beside the person's", "server",
     [('        for x in [x for x in conf if x.get("added_by") == "tracker" and x.get("console_id") in learned]:\n',
       "        for x in []:\n")],
     ["E5: the tracker's own entry goes when the person's entry learns the same console (one entry per console)"]),
    ("(page) a PS5 found without our shop is a bare chip again", "page",
     [('if(plat==="ps5"&&!x.confirmed&&(x.state==="pldmgr"||x.state==="ftp")){', "if(false){")],
     ["F1: a PS5 found by Payload Manager is one line - address, not running, firmware - with Start it there and Use "
      "this address"]),
    ("(page) the line over the cards blank after a look", "page",
     [('  if(out){ out.innerHTML=""; out.appendChild(document.createTextNode(f.length?tsub("msg_discover_found",'
       '{n:f.length}):none)); }\n', '  if(out){ out.innerHTML=""; }\n')],
     ["F5: the line over the cards is never blank after a look - found n, or none found in the new words"]),
    ("(page) Start it there offered for a firmware this version cannot run on", "page",
     [("  if(pm&&!newer){\n", "  if(pm){\n")],
     ["F2: a firmware newer than this version supports: the words say so, no Start it there"]),
    ("(page) Start it there sent without X-PMS-Request", "page",
     [('headers:{"Content-Type":"application/json","X-PMS-Request":"1"},\n      body:JSON.stringify({ip:x.ip})}',
       'headers:{"Content-Type":"application/json"},\n      body:JSON.stringify({ip:x.ip})}')],
     ["F8: Start it there posts /api/console/start-shop with X-PMS-Request and the address, and holds both buttons "
      "while it runs"]),
    ("(page) Use this address offered for the address already set", "page",
     [('  if(box&&String((state.config||{}).ps5_ip||"")!==x.ip){\n', "  if(box){\n")],
     ["F4: no Use this address for the address already set"]),
    ("(page) the buttons pressable while a start runs", "page",
     [('    b.setAttribute("data-act","start"); b.disabled=st;\n', '    b.setAttribute("data-act","start"); b.disabled=false;\n'),
      ('    b.setAttribute("data-act","use"); b.disabled=st;\n', '    b.setAttribute("data-act","use"); b.disabled=false;\n')],
     ["F8: Start it there posts /api/console/start-shop with X-PMS-Request and the address, and holds both buttons "
      "while it runs"]),
    ("(page) an answer said by the PC's English, its key ignored", "page",
     [("  if(k&&SET_START_SAID.indexOf(k)>=0) return tsub(", "  if(false) return tsub(")],
     ["F9: a refusal is said by its key, in the reader's language, not by the PC's English"]),
    ("(de) the caption names Start it there by another word", "lang:de",
     [("„Dort starten“ schickt", "„Dort starte“ schickt")],
     ["I2: in every language the caption and the sentences name Start it there and Use this address as the buttons do"]),
    ("pldmgr_identity takes /version as text only (a JSON object's version refused)", "server",
     [('    if ver.startswith("{"):\n', "    if False:\n")],
     ["C3: /version as a JSON object's \"version\" is read, as our PS5 build reads it (a list from before 0.6)"]),
    ("Payload Manager's own self id ignored when /version is of neither shape", "server",
     [('        if me.get("id") != "pldmgr":\n            return None\n        ver = str(me.get("running_version")',
       '        return None\n        ver = str(me.get("running_version")')],
     ["C4: Payload Manager's own self id names it whatever /version says - its version is then the list's"]),
    ("an etaHEN greeting does not name a PS5", "server",
     [('        elif ftpn == "etahen" or sony:\n', "        elif sony:\n")],
     ["A18: an FTP server that names etaHEN is a PS5 (state ftp) - by its name alone, without Sony's discovery"]),
    ("ftpsrv's greeting alone names a PS5 (Sony's discovery not needed)", "server",
     [('        elif ftpn == "etahen" or sony:\n', '        elif ftpn in ("etahen", "ftpsrv") or sony:\n')],
     ["A18: ftpsrv's greeting names a PS5 only beside Sony's discovery - alone it is no console"]),
    ("a shop port that took the connect without an answer is said not to run", "server",
     [('        if not says and 8710 in openp:\n            state = "shop"', '        if False:\n            state = "shop"')],
     ["A19: a shop port that took the connect and never answered is state shop, not confirmed - never said not to run"]),
    ("the greeting not asked of a host whose 8084 is something else (4.0.1's gate)", "server",
     [("        if not says and not pm and (8084 not in openp or [p for p in openp if p not in (8710, 8084)]):\n",
       "        if not says and not pm and 8084 not in openp:\n")],
     ["A20: a router's page on 8084 beside GoldHEN's FTP greeting is a jailbroken PS4 - the greeting is asked"]),
    ("discovery.connect_timeout not held to 0.2-3 s", "server",
     [("    return min(3.0, max(0.2, v))\n", "    return v\n")],
     ["A21: discovery.connect_timeout is held to 0.2-3 s, and one that is not a number is the default"]),
    ("the PS4 build may be sent as the PS5 one", "server",
     [('    if not src or not os.path.isfile(src) or "-PS4" in os.path.basename(src).upper():\n',
       "    if not src or not os.path.isfile(src):\n")],
     ["D15: the PS4 build is never sent as the PS5 one (it shares the name) - said as no build, nothing is sent"]),
    ("no FTP lane for a Payload Manager without /manage:upload", "server",
     [("        if e.code not in (404, 405, 501):\n            say(\"[start-shop] %s: Payload Manager refused the upload",
       "        if True:\n            say(\"[start-shop] %s: Payload Manager refused the upload")],
     ["D10: a Payload Manager with no upload route gets the FTP lane, for that address and that file"]),
    ("a legacy address key moved twice in one pass (keys_moved)", "server",
     [("        if cfg.get(_key) == old_ip and _key not in keys_moved:\n", "        if cfg.get(_key) == old_ip:\n")],
     ["E2: ...and two consoles that swapped addresses are put right by their ids without a sweep"]),
    ("a PS4 entry never moves onto a console that names another id (the PS5 rule on every platform)", "server",
     [('            if want_id and want_plat == "ps5":\n                other = [', "            if want_id:\n                other = [")],
     ["E7: a PS4 that moved and re-created its id is followed, as in 4.0.1 - the entry moves and takes the new id, the "
      "PS4 address follows, no second PS4"]),
    ("a PS4 whose address answers with a new id is another console (the PS5 rule on every platform)", "server",
     [('    return _plat_of(c) == "ps5" or _plat_of(h) != _plat_of(c)\n', "    return True\n")],
     ["E8: a PS4 whose address answers with a new id takes it, in 4.0.1's words - one PS4 entry, no firmware line",
      "E9: the background tracker looks (a pass that may sweep) for a PS5 entry whose address answers with another "
      "console's id - not while every console answers as itself, nor for a PS4's new id"]),
    ("the background tracker does not look for an entry whose address another console answers on", "server",
     [('                quiet = [c for c in (cfg.get("consoles") or []) if _console_not_here(c, timeout=1.2)]\n',
       '                quiet = [c for c in (cfg.get("consoles") or []) if not console_probe(c.get("ip"), timeout=1.2)]\n')],
     ["E9: the background tracker looks (a pass that may sweep) for a PS5 entry whose address answers with another "
      "console's id - not while every console answers as itself, nor for a PS4's new id"]),
    ("choosing the address already set again changes nothing (console_chosen ignored)", "server",
     [('            if str(mine[0].get("ip") or "").strip() != ip or chosen == plat:\n',
       '            if str(mine[0].get("ip") or "").strip() != ip:\n')],
     ["E10: choosing the address already set again (console_chosen) forgets that entry's console id and firmware - the "
      "key is never kept - and the next pass learns the console there and drops the tracker's own entry"]),
    ("a console heard at an entry's address is asked again by the look", "server",
     [('        if any(ip == f["ip"] for ip, _h in seen):\n            continue\n', "")],
     ["E11: a console heard at an entry's address is asked once in a pass - the look does not ask it again"]),
    ("start-up's auto-find takes any console of the entry's kind for it (its id not asked)", "server",
     [("    return h if _another_console(c0, h) else None\n", "    return None\n")],
     ["E12: start-up's auto-find never moves the one entry onto another PS5 - one that answers with its own id "
      "is added beside it (PS5 2) and the entry keeps its address, id and firmware; the same console at a new "
      "address, a guess, an entry with no id and a PS4's new id are 4.0.1's"]),
    ("start-up's auto-find moves ps5_ip onto the other PS5 it adds", "server",
     [('                if plat != "ps4" and other_h is None:\n', '                if plat != "ps4":\n')],
     ["E12: start-up's auto-find never moves the one entry onto another PS5 - one that answers with its own id "
      "is added beside it (PS5 2) and the entry keeps its address, id and firmware; the same console at a new "
      "address, a guess, an entry with no id and a PS4's new id are 4.0.1's"]),
    ("(page) the chip of the address already set does what an unchanged box does (nothing)", "page",
     [('      if(String((state.config||{})[key]||"")===x.ip){\n', "      if(false){\n")],
     ["F14: the chip of the console at the address already set chooses it again (console_chosen); another address is "
      "put in the box and saved, as before"]),
    ("(page) the line's buttons after its words (a row of their own where they do not fit beside them)", "page",
     [("  if(bx.children.length) ln.appendChild(bx);\n  ln.appendChild(tx);\n",
       "  ln.appendChild(tx);\n  if(bx.children.length) ln.appendChild(bx);\n")],
     ["F12: the line's buttons stand in one group before its words, so the words flow round them"]),
    ("(page) \"start it from the console\" said beside a firmware this version cannot run on", "page",
     [("  if(!pm&&!newer) w+=", "  if(!pm) w+=")],
     ["F2: ...found without Payload Manager on such a firmware: no \"start it from the console\", and the caption says "
      "there is no PKG MUTANT SHOP for it yet"]),
    ("(page) the caption for a firmware this version cannot run on still tells to start it", "page",
     [('  hint=(newer&&fw)?tsub("phb_fw_none",{name:"PKG MUTANT SHOP",fw:fw})\n      :pm?', "  hint=pm?")],
     ["F2: ...found without Payload Manager on such a firmware: no \"start it from the console\", and the caption says "
      "there is no PKG MUTANT SHOP for it yet"]),
    ("(page) the caption claims an FTP server and Sony's discovery whatever answered", "page",
     [('      :(x.ftp&&x.sony===false)?t("msg_discover_tip_ftp_only")\n      :(x.ftp===""&&x.sony===true)?t("msg_discover_tip_sony")\n',
       "")],
     ["F13: the caption says what answered - its FTP server alone, Sony's discovery alone, or both"]),
    ("a look's firmware read by a rule of its own again (4.0.1's regex)", "server",
     [("    return payload_engine.fw_num(v)\n",
       "    m = re.match(r\"^\\s*([0-9]{1,2})\\.([0-9]{2})(?:\\.[0-9]+)?\\s*$\", str(v if v is not None else \"\"))\n"
       "    return int(m.group(1)) * 100 + int(m.group(2)) if m else None\n")],
     ["B4: a look reads a firmware by the one rule every lane compares (payloads.fw_num, fw_str)"]),
    ("no line for what no longer fits a console on another firmware", "server",
     [("                    changed.extend(_fw_moved_said(cfg, fleet, c, cid, fwv))\n", "")],
     ["EF1: a console on another firmware now - its line names the slot copy made for other firmware, from its own "
      "answer, and only that one"]),
    ("what no longer fits named by the slot's file name, not by its bytes", "server",
     [("            rng = payload_engine.fw_range_for(it, plat, version=str(row.get(\"v\") or \"\") or None, sha=sha)\n",
       "            rng = payload_engine.fw_range_for(it, plat, version=str(row.get(\"v\") or \"\") or None, sha=sha,\n"
       "                                              asset=str(row.get(\"f\") or \"\"))\n")],
     ["EF1: a console on another firmware now - its line names the slot copy made for other firmware, from its own "
      "answer, and only that one"]),
    ("the start-up pass reads no answer kept on disk", "server",
     [("            cst = (_pl_load_good(cid) or {}).get(\"cst\")\n", "            cst = None\n")],
     ["EF2: a firmware change seen at start-up (no server yet) still names what no longer fits, from the answer kept "
      "on disk - by the project whose bytes it is, and nothing for a copy whose project nobody names"]),
    ("the line names the first catalogue row that shares the stem", "server",
     [("            it = (next((i for i in cands if str(i.get(\"repo\") or \"\").strip().lower() == frm), None) if frm\n"
       "                  else (cands[0] if len(cands) == 1 else None))\n", "            it = cands[0]\n")],
     ["EF2: a firmware change seen at start-up (no server yet) still names what no longer fits, from the answer kept "
      "on disk - by the project whose bytes it is, and nothing for a copy whose project nobody names"]),
]


def perturb():
    srcs = {"server": io.open(os.path.join(COMPANION, "server.py"), encoding="utf-8").read(),
            "page": io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()}
    bad = []
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    env = dict(os.environ)
    for k in [k for k in env if k.upper().startswith("PMS_")]:
        env.pop(k, None)
    env["PMS_TEST_MODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    for label, target, reps, reds in PERTURBATIONS:
        if only and only not in label:
            continue
        d = tempfile.mkdtemp(prefix="pms-discovery-p-")
        args = []
        if target.startswith("lang:"):
            ld = os.path.join(d, "lang")
            shutil.copytree(os.path.join(ROOT, "web", "lang"), ld)
            path = os.path.join(ld, target[5:] + ".js")
            text = io.open(path, encoding="utf-8").read()
            args = ["--lang-dir", ld]
        else:
            text = srcs[target]
            path = os.path.join(d, "companion_under_test.py" if target == "server" else "index.html")
            args = ["--server" if target == "server" else "--page", path]
        # ONLY THE GROUPS ITS CHECKS ARE IN (each check is named by its group's letter): a whole run is over a
        # minute, and nothing but the named checks is read from it.
        args += ["--groups", "".join(sorted(set(n[0] for n in reds)))]
        for old, new in reps:
            n = text.count(old)
            if n != 1:
                bad.append("%s: its replacement matched %d times" % (label, n))
                text = None
                break
            text = text.replace(old, new)
        if text is None:
            shutil.rmtree(d, ignore_errors=True)
            continue
        io.open(path, "w", encoding="utf-8").write(text)
        r = subprocess.run([sys.executable, os.path.abspath(__file__)] + args + ["--json"], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=900, env=env)
        out = r.stdout.decode("utf-8", "replace")
        line = [ln for ln in out.splitlines() if ln.startswith("RESULTS ")]
        res = json.JSONDecoder().raw_decode(line[-1][8:])[0] if line else {}   # (a thread's print can follow it on the line)
        shutil.rmtree(d, ignore_errors=True)
        still = [n for n in reds if res.get(n) is not False]
        print("%-92s %s" % (label[:92], "red" if not still else "STILL GREEN: %s" % still))
        sys.stdout.flush()
        if still:
            bad.append(label)
    recorded = [ln[len("# PERTURBED: "):].split(" -> ")[0].strip()
                for ln in io.open(os.path.abspath(__file__), encoding="utf-8").read().splitlines()
                if ln.startswith("# PERTURBED: ")]
    if recorded != [p[0] for p in PERTURBATIONS]:
        bad.append("the # PERTURBED: header lines are not the PERTURBATIONS list")
    print("perturbations: %d, still green or unmatched: %d" % (len(PERTURBATIONS), len(bad)))
    for b in bad:
        print("  " + b)
    return 1 if bad else 0


# --------------------------------------------------------------------------------------------- #
# the headless no-scroll audit (--audit)                                                         #
# --------------------------------------------------------------------------------------------- #
AUDIT_JS = r"""
import { spawn } from "node:child_process";
import fs from "node:fs";
const [,, PAGE, PROF, OUTF, PORT] = process.argv;
const CHROME = __CHROME__;
const proc = spawn(CHROME, ["--headless=new", "--remote-debugging-port=" + PORT, "--user-data-dir=" + PROF,
  "--allow-file-access-from-files", "--no-first-run", "--disable-gpu", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function getWs() {
  for (let i = 0; i < 150; i++) {
    try { const j = await (await fetch("http://127.0.0.1:" + PORT + "/json/list")).json();
          const p = j.find((t) => t.type === "page"); if (p) return p.webSocketDebuggerUrl; } catch (e) {}
    await sleep(200);
  }
  throw new Error("no chrome");
}
const ws = new WebSocket(await getWs());
await new Promise((r) => (ws.onopen = r));
let id = 0; const pend = new Map();
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const UA = { pc: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36",
             ps5: "Mozilla/5.0 (PlayStation 5 13.60) AppleWebKit/605.1.15 (KHTML, like Gecko)",
             ps4: "Mozilla/5.0 (PlayStation 4 13.52) AppleWebKit/605.1.15 (KHTML, like Gecko)" };
const url = "file:///" + PAGE.replace(/\\/g, "/").replace(/ /g, "%20");
const SIZES = [[1280, 720], [1366, 768], [1440, 900], [1920, 1080]];
const LANGS = ["en", "de", "el", "th", "ru", "hu", "uk", "ar", "ja", "fr", "pt", "vi"];
const FOUNDS = __FOUNDS__;
const out = [];
await send("Page.enable");
await send("Runtime.enable");
for (const ua of ["ps5", "ps4", "pc", "ps5-own", "ps4-own"]) {
  const own = ua.endsWith("-own");
  await send("Emulation.setUserAgentOverride", { userAgent: UA[ua.replace("-own", "")] });
  for (const lang of LANGS) {
    for (const [w, h] of SIZES) {
      await send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: false });
      await send("Page.navigate", { url });
      await sleep(900);
      const expr = `(async function(){
        var FOUNDS=${JSON.stringify(FOUNDS)};
        var OWN=${own ? "true" : "false"};
        API=""; state.onConsole=false; PROFILE.onConsole=false;
        /* A console's own page (read-only Settings: one card, no address boxes), whatever the page's own
           boot does to state.health meanwhile. */
        if(OWN) window.setReadOnly=function(){ return true; };
        window.api=function(path){ return Promise.resolve({}); };
        window.apiAt=function(b,path){ return window.api(path); };
        state.health=OWN?{version:APP_VERSION,on_console:true,lan_ip:"192.168.100.102",platform:"${ua.startsWith("ps4") ? "ps4" : ""}"}:{version:APP_VERSION};
        state.config={ps5_ip:"192.168.100.180",ps4_ip:"192.168.100.191",library:{},maintenance:{auto_rescan:true}};
        state.consoles=[{id:"ps5",platform:"ps5",ip:"192.168.100.180",online:false},{id:"ps4",platform:"ps4",ip:"192.168.100.191",online:false}];
        await new Promise(function(r){ setLang("${lang}"); var n=0;
          (function wait(){ if(pmsLang==="${lang}"||n++>60) return r(); setTimeout(wait,100); })(); });
        openSettings(); setShowSec("consoles",true);
        /* the worst state: both consoles set up and not answering, each with its reason line */
        SET.eng.ps5={state:"no-pldmgr",pldmgr_port:8084,ready:false,shop_ok:false};
        SET.eng.ps4={state:"shop-down",platform:"ps4",shop_ok:false};
        setPaintConsoles();
        var m=document.getElementById("setMain"), sec=document.getElementById("sec-consoles");
        function spareNow(){ return Math.floor(m.getBoundingClientRect().bottom-parseFloat(getComputedStyle(m).paddingBottom||"0")-sec.getBoundingClientRect().bottom); }
        var spare0=spareNow(), res=[], fi, i, j;
        /* EACH FIND IN TURN on the same screen: the suite's own, then two PS5s found without our shop. */
        for(fi=0;fi<FOUNDS.length;fi++){
          SET.found=JSON.parse(JSON.stringify(FOUNDS[fi])); setPaintFound();
          /* (openSettings reads the config again and draws the cards - and with them the find - once it
             answers: the line is looked up again after that, and its caption put in the band then.) */
          await new Promise(function(r){ setTimeout(r,250); });
          /* (4.0.3: a look that offers "Use for <console>" / "Add as another PS5" draws its lines in the line over the cards,
             where three buttons have the whole width - counted wherever they stand) */
          var sel=OWN?"#discoverResults .fline":"#conBlocks .fline, #discoverResults .fline", lns=document.querySelectorAll(sel), ln=lns.length?lns[lns.length-1]:null;
          if(ln){ ln.setAttribute("tabindex","0"); ln.focus(); setHintFor(ln); }
          await new Promise(function(r){ setTimeout(r,60); });
          var b=document.getElementById("setHint"), cut=0, hmax=0;
          for(i=0;i<lns.length;i++){
            var lr=lns[i].getBoundingClientRect(), card=(lns[i].closest(".conblock")||lns[i].closest(".setsec")).getBoundingClientRect();
            hmax=Math.max(hmax,Math.round(lr.height));
            var btns=lns[i].querySelectorAll("button");
            for(j=0;j<btns.length;j++){ var br=btns[j].getBoundingClientRect();
              if(br.right>card.right+1||br.left<card.left-1||btns[j].scrollWidth>btns[j].clientWidth+1) cut++; }
          }
          res.push({ch:m.clientHeight,sh:m.scrollHeight,spare:spareNow(),band:b?b.offsetHeight:0,line:hmax,lines:lns.length,cut:cut,
                    status:(document.getElementById("discoverResults").textContent||"").length});
        }
        return JSON.stringify({vw:innerWidth,narrow:document.getElementById("settings").classList.contains("narrow"),lang:pmsLang,
          spare0:spare0,finds:res});
      })()`;
      const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
      const v = r.result && r.result.result && r.result.result.value;
      let parsed = null;
      try { parsed = (typeof v === "string") ? JSON.parse(v) : null; } catch (e) { parsed = null; }
      out.push({ ua, lang, w, h, v: parsed, err: parsed ? "" : JSON.stringify(r.result || r).slice(0, 300) });
    }
  }
}
fs.writeFileSync(OUTF, JSON.stringify(out));
ws.close();
const gone = new Promise((r) => proc.on("exit", r));
proc.kill();
await Promise.race([gone, sleep(5000)]);
process.exit(0);
"""


def audit(page):
    chrome = None
    for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if os.path.isfile(c):
            chrome = c
            break
    if not chrome:
        print("test_discovery --audit: no Chrome or Edge on this PC - nothing measured")
        return 2
    # The finds drawn on every screen, in turn. ONE: the first PS5 answering (its chip) and a second PS5 found by
    # Payload Manager (the line) under the PS5 card, and a jailbroken PS4 (its chip) under the PS4 card. TWO: both
    # PS5s found without our shop (the first just after a restart - the shop is not in Payload Manager's autoload -
    # on a new lease), each a line with both buttons, and the PS4's chip.
    friend = {"ip": "192.168.100.102", "ports": [8084, 2121], "confirmed": False, "loader": False,
              "platform": "ps5", "shop": False, "version": "", "pldmgr": "0.6.6", "fw": "14.42",
              "fw_from": "sony", "supported": True, "name": "PS5-123", "host_id": "0123456789AB",
              "state": "pldmgr", "ftp": "", "sony": True}
    ps4 = {"ip": "192.168.100.191", "ports": [2121], "confirmed": False, "loader": True, "platform": "ps4",
           "shop": False, "version": "", "pldmgr": "", "fw": "", "fw_from": "", "supported": None,
           "name": "", "host_id": "", "state": "ftp", "ftp": "goldhen", "sony": False}
    one = [{"ip": "192.168.100.180", "ports": [8710, 8084, 2121], "confirmed": True, "loader": False,
            "platform": "ps5", "shop": True, "version": "4.0.2", "pldmgr": "0.6.6", "fw": "13.60",
            "fw_from": "shop", "supported": True, "name": "", "host_id": "", "state": "shop", "ftp": "", "sony": False},
           friend, ps4]
    two = [dict(friend, ip="192.168.100.181", fw="13.60", name="PS5-OWN", host_id="0123456789AC"), friend, ps4]
    finds, want, tags = [one, two], [1, 2], ["one line", "two lines"]
    tmp = tempfile.mkdtemp(prefix="pms-discovery-audit-")
    js = os.path.join(tmp, "audit.mjs")
    outf = os.path.join(tmp, "out.json")
    io.open(js, "w", encoding="utf-8").write(AUDIT_JS.replace("__CHROME__", json.dumps(chrome))
                                             .replace("__FOUNDS__", json.dumps(finds)))
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    t0 = time.time()
    r = subprocess.run(["node", js, page, os.path.join(tmp, "prof"), outf, str(port)], capture_output=True,
                       encoding="utf-8", errors="replace", timeout=2400)
    if r.returncode != 0 or not os.path.isfile(outf):
        print("test_discovery --audit: the audit did not run - %s" % (r.stderr or r.stdout)[:800])
        return 1
    rows = json.load(io.open(outf, encoding="utf-8"))
    bad, tight = [], []
    for x in rows:
        v = x["v"]
        if not v:
            bad.append("%s %s %dx%d: no answer %s" % (x["ua"], x["lang"], x["w"], x["h"], x["err"]))
            continue
        if v["narrow"] or v["vw"] != x["w"] or v["lang"] != x["lang"] or len(v.get("finds") or []) != len(finds):
            bad.append("%s %s %dx%d: not the state asked for %r" % (x["ua"], x["lang"], x["w"], x["h"], v))
            continue
        for fi, fv in enumerate(v["finds"]):
            if fv["lines"] != want[fi] or not fv["status"]:
                bad.append("%s %s %dx%d %s: not the state asked for %r" % (x["ua"], x["lang"], x["w"], x["h"], tags[fi],
                                                                           fv))
                continue
            tight.append((fv["spare"], x["ua"], x["lang"], x["w"], x["h"], tags[fi], v["spare0"], fv["line"]))
            if fv["sh"] > fv["ch"] + 1 or fv["spare"] < 0:
                bad.append("%s %s %dx%d: #setMain scrolls by %dpx with %s drawn" % (
                    x["ua"], x["lang"], x["w"], x["h"], max(fv["sh"] - fv["ch"], -fv["spare"]), tags[fi]))
            if fv["cut"]:
                bad.append("%s %s %dx%d: a button runs out of its card with %s drawn" % (x["ua"], x["lang"], x["w"],
                                                                                        x["h"], tags[fi]))
    tight.sort()
    t1 = tight[0] if tight else (0, "-", "-", 0, 0, "-", 0, 0)
    print("test_discovery --audit: %d screens in %.0f s, each with %s; the tightest (%s %s %dx%d, %s) has %dpx to "
          "spare (%dpx before the find; its tallest line is %dpx)" % (len(rows), time.time() - t0, " and ".join(tags),
                                                                      t1[1], t1[2], t1[3], t1[4], t1[5], t1[0], t1[6],
                                                                      t1[7]))
    for b in bad[:40]:
        print("  FAIL: " + b)
    shutil.rmtree(tmp, ignore_errors=True)
    print("test_discovery --audit: %s" % ("FAIL" if bad else "OK - Settings > Your consoles never scrolls"))
    return 1 if bad else 0


# --------------------------------------------------------------------------------------------- #
def main():
    if "--perturb" in sys.argv:
        return perturb()
    if "--audit" in sys.argv:
        return audit(PAGE_PATH)
    setup()
    only = sys.argv[sys.argv.index("--groups") + 1] if "--groups" in sys.argv else ""
    for fn, letters in ((t_b_c_units, "BC"), (t_a_discovery, "A"), (t_d_start_shop, "D"), (t_g_route, "G"),
                        (t_e_tracker, "E"), (t_f_page, "F"), (t_i_words, "I")):
        if only and not (set(only) & set(letters)):
            continue                     # (--groups, a perturbation's child: only the groups it reads)
        try:
            fn()
        except Exception:                                             # noqa: BLE001
            import traceback
            ok("(no group crashes: %s)" % fn.__name__, False, traceback.format_exc()[-1500:])
    ok("A17: no packet and no connect left this PC, and no loader or debugger port was opened",
       not NET["violations"], NET["violations"][:6])
    names = [n for n, _g, _d in RESULTS]
    failed = [n for n, good, _d in RESULTS if not good]
    if len(set(names)) != len(names):
        failed.append("(check names are unique)")
        print("FAIL check names are not unique: %s" % sorted(set(n for n in names if names.count(n) > 1)))
    if "--json" in sys.argv:
        print("RESULTS " + json.dumps(dict((n, good) for n, good, _d in RESULTS)))
    shutil.rmtree(WORK, ignore_errors=True)
    if failed:
        print("test_discovery: %d of %d checks FAILED" % (len(failed), len(RESULTS)))
        return 1
    print("test_discovery: OK (%d checks)" % len(RESULTS))
    return 0


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    os._exit(code)
