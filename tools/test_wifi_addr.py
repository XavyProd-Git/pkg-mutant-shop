# -*- coding: utf-8 -*-
"""This PC's own addresses - on a cable, on Wi-Fi, and on both at once (4.0.4).

WHAT WAS MEASURED. A laptop with its cable and its Wi-Fi in one network, then moved from the cable to Wi-Fi while
the app ran. Its half-hourly look for consoles connected to its own Wi-Fi address every time - the list of this PC's
addresses came from resolving its host name and left that address out - and the address each console is given was
the first of that list in text order, which on a PC with both links up is whichever number sorts first, not the cable.
Every address the app put in a reply was the default route's, so a VPN that holds the route put its own address in
every cover and library URL a console was handed. The PSN blocker's DNS socket was bound once, at start, and stayed on
the cable's address after the move. So:

  * the address a console is given (companion_ip_for) is chosen by road: a cable before Wi-Fi, then the lower metric,
    then the operating system's own pick - never by text order, never a VPN's route over an address on the console's
    network - and it stays put until a better road has held for TOLD_SWITCH_S, or it is gone;
  * this PC's addresses come from Windows' adapter table (local_ips): an adapter that is up, an address in use, read
    with classes made once (ctypes keeps every pointer type it makes - classes made at every read grew the app by
    about 22 KB a read) - and lan_ip() asks about a public address first;
  * every address this PC puts in a reply is its best road on the network the asker reached (/api/federation,
    /api/library, /api/network, /api/health) - a cable before Wi-Fi - with the same keys as before;
  * the PSN blocker answers on this PC's address toward each console, and on the default route's only on a saved
    console's network (never a VPN's), private addresses only; it takes a new address beside the old ones and lets an
    address go only when this PC no longer has it, so a cable plugged in beside Wi-Fi does not cut off a console whose
    DNS names the Wi-Fi address; it tries a failed address again (said once), says a listen_ip it cannot use, and the
    connection check names a device whose DNS still points at an address this PC no longer has; its own thread,
    on loopback, answers a real question;
  * a look for consoles takes the saved consoles' networks first, a 172.16-31 network and a tunnel's last, and goes on
    past the first network with a console only into the network of a saved console that is unaccounted for;
  * the connection check says which address each console pulls from, and over which link (never "the cable" for a
    virtual adapter);
  * a peer's row for this PC at another of its addresses is not fetched.

No console and no network: every address is made up, and the adapter table, the routes, the sockets and every host a
look meets are stand-ins. The exceptions are local: a read of this PC's own adapter table, on Windows only, and the
PSN blocker's thread answering on 127.0.0.1 at a port the system picks.

    python tools/test_wifi_addr.py
    python tools/test_wifi_addr.py --perturb     each perturbation below must turn a check red
"""
import io
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
_CFG_DIR = tempfile.mkdtemp(prefix="pms-wifi-addr-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
os.environ.setdefault("PMS_TEST_MODE", "1")
sys.path.insert(0, COMPANION)
sys.path.insert(0, HERE)
for _st in (sys.stdout, sys.stderr):
    try:
        _st.reconfigure(errors="backslashreplace")
    except Exception:                                 # noqa: BLE001
        pass

# (perturbation, the text in companion/server.py, what it becomes) - each must turn at least one check red
PERTURB = [
    ("the console is given the first address in text order",
     "    cands.sort(key=lambda ip: (_link_rank(ip, route, kinds), ip))\n", "    cands.sort()\n"),
    ("Wi-Fi ranks before a cable",
     "    rank = {IF_TYPE_CABLE: 0, IF_TYPE_WIFI: 1, None: 2}.get(t, 3)\n",
     "    rank = {IF_TYPE_CABLE: 1, IF_TYPE_WIFI: 0, None: 2}.get(t, 3)\n"),
    ("the operating system's route is not asked",
     "    route = _route_source(target_ip)\n    cands = [", "    route = \"\"\n    cands = ["),
    ("a route answer off the console's network is taken as an address on it",
     "    if route and route.rsplit(\".\", 1)[0] == tp and route not in cands:\n",
     "    if route and route not in cands:\n"),
    ("a better road takes over at once, with no hold",
     "        if st.get(\"want\") != best:\n            st[\"want\"], st[\"since\"] = best, now\n"
     "        elif now - st[\"since\"] >= TOLD_SWITCH_S:",
     "        if False:\n            pass\n        elif True:"),
    ("the address a console was given is kept after it is gone",
     "        if cur == best or cur not in cands:", "        if cur == best or cur is None:"),
    ("an address as good as the best one is moved off after the hold",
     "        if _link_rank(cur, route, kinds) <= _link_rank(best, route, kinds):\n", "        if False:\n"),
    ("lan_ip asks 10.255.255.255 first",
     "    for probe in (\"8.8.8.8\", \"10.255.255.255\"):", "    for probe in (\"10.255.255.255\", \"8.8.8.8\"):"),
    ("local_ips ignores the adapter table",
     "    if rows is not None:\n        ips.update(r[\"ip\"] for r in rows)\n    else:\n",
     "    if False:\n        pass\n    else:\n"),
    # ---- the adapter table itself (these five could not fail at first)
    ("an adapter that is down is read too (an unplugged cable's last address)",
     "        if a.OperStatus == 1 and a.IfType != IF_TYPE_LOOPBACK:          # 1 = IfOperStatusUp\n",
     "        if a.IfType != IF_TYPE_LOOPBACK:\n"),
    ("an address not in use (being checked, a duplicate, given up) is read too",
     " and ua.DadState == 4:        # 4 = IpDadStatePreferred\n", ":\n"),
    ("the table's layout is wrong (no Mtu: IfType reads the MTU)",
     "(\"Flags\", ctypes.c_ulong), (\"Mtu\", ctypes.c_ulong), (\"IfType\", ctypes.c_ulong),",
     "(\"Flags\", ctypes.c_ulong), (\"IfType\", ctypes.c_ulong),"),
    ("the table's classes are made at every read (ctypes keeps every pointer type: 22 KB a read)",
     "        if _ADAPTER_API:\n            return _ADAPTER_API\n", ""),
    ("link_kind never says Wi-Fi",
     "            if r.get(\"type\") == IF_TYPE_WIFI:\n                return \"Wi-Fi\"\n",
     "            if False:\n                return \"Wi-Fi\"\n"),
    ("link_kind never says the cable",
     "            return \"cable\" if r.get(\"type\") == IF_TYPE_CABLE and not _tunnel_adapter(r) else \"\"\n",
     "            return \"\"\n"),
    ("a Hyper-V switch or a VPN's TAP adapter is called the cable",
     "            return \"cable\" if r.get(\"type\") == IF_TYPE_CABLE and not _tunnel_adapter(r) else \"\"\n",
     "            return \"cable\" if r.get(\"type\") == IF_TYPE_CABLE else \"\"\n"),
    ("an Ethernet adapter that says it is virtual is taken for a cable",
     "    return t != IF_TYPE_CABLE or any(w in said for w in _NOT_A_CABLE)", "    return t != IF_TYPE_CABLE"),
    ("a 172.16-31 network is not looked through last",
     "        return (1 if _tunnel_adapter(by_ip.get(ip)) else 0, 0 if ip == first else 1, _virtual_range(ip))",
     "        return (1 if _tunnel_adapter(by_ip.get(ip)) else 0, 0 if ip == first else 1, 0)"),
    ("a tunnel's network is not looked through last",
     "        return (1 if _tunnel_adapter(by_ip.get(ip)) else 0, 0 if ip == first else 1, _virtual_range(ip))",
     "        return (0, 0 if ip == first else 1, _virtual_range(ip))"),
    ("the saved consoles' networks are not looked through first",
     "    return (pref + [b for b in own if b not in pref])[:3]", "    return own[:3]"),
    ("a saved console's network this PC is not on is looked through",
     "        if _is_private_v4(ip) and base in own and base not in pref:",
     "        if _is_private_v4(ip) and base not in pref:"),
    ("the look is not told the saved consoles",
     "    bases = sweep_bases(_pref) if _pref else sweep_bases()", "    bases = sweep_bases()"),
    ("the look stops at the first network with a console", "            if not left or (base not in {",
     "            if True or (base not in {"),
    ("the look never stops early",
     "        if any(f.get(\"confirmed\") for f in found):\n            # A console said so itself",
     "        if False:\n            # A console said so itself"),
    ("the look goes through every network while a saved console is unaccounted for",
     "                            and (_virtual_range(here) or _tunnel_adapter(by_ip.get(here)))):",
     "                            and False):"),
    ("the look goes through a tunnel's network for a saved console (only 172.16-31 kept out)",
     "                            and (_virtual_range(here) or _tunnel_adapter(by_ip.get(here)))):",
     "                            and _virtual_range(here)):"),
    ("the look never goes into a home network a saved console may have moved to",
     "            if not left or (base not in {str(c.get(\"ip\") or \"\").rsplit(\".\", 1)[0] for c in left}\n"
     "                            and (_virtual_range(here) or _tunnel_adapter(by_ip.get(here)))):",
     "            if not left or base not in {str(c.get(\"ip\") or \"\").rsplit(\".\", 1)[0] for c in left}:"),
    ("a console found by its id at a new address is unaccounted for",
     "    return [c for c in saved if c.get(\"ip\") not in at and not (c.get(\"console_id\") and c[\"console_id\"] in ids)]",
     "    return [c for c in saved if c.get(\"ip\") not in at]"),
    ("the console id a shop gives is not noted",
     "        if says:\n            ids_at[host] = str(said.get(\"console_id\") or \"\")\n", ""),
    ("the blocker takes every private address of this PC",
     "            li = lan_ip()\n            nets = self._console_nets(cons)\n"
     "            if li not in ips and (not nets or str(li).rsplit(\".\", 1)[0] in nets):\n                ips.append(li)\n",
     "            ips.extend(x for x in local_ips() + [lan_ip()] if x not in ips)\n"),
    ("the blocker takes the default route's address off every console's network (a VPN's)",
     "            if li not in ips and (not nets or str(li).rsplit(\".\", 1)[0] in nets):",
     "            if li not in ips:"),
    ("with no console saved the blocker takes no address of its own",
     "            if li not in ips and (not nets or str(li).rsplit(\".\", 1)[0] in nets):",
     "            if li not in ips and str(li).rsplit(\".\", 1)[0] in nets:"),
    ("the blocker takes a public or unspecified address",
     "        return [ip for ip in ips if _is_private_v4(ip)]", "        return ips"),
    ("the blocker keeps an address this PC no longer has",
     "        for ip in [ip for ip in self.socks if not self._keep(ip, want, local, nets)]:", "        for ip in []:"),
    ("the blocker lets go of an address a console may still use (this PC still has it)",
     "        return ip in local and (not nets or ip.rsplit(\".\", 1)[0] in nets)", "        return False"),
    ("the blocker keeps a socket off every console's network",
     "        return ip in local and (not nets or ip.rsplit(\".\", 1)[0] in nets)", "        return ip in local"),
    ("the address to set a console's DNS to moves off one still answered on",
     "        if self._said in self.socks:\n            first = self._said\n",
     "        if False:\n            first = self._said\n"),
    ("a failed address is tried on every look",
     "            if last and 0 <= now - last[0] < self.RETRY_S:", "            if False:"),
    ("a failed address is said on every try",
     "                if not last or last[1] != str(e):", "                if True:"),
    ("a listen_ip that is not a private address is ignored without a word",
     "        if self.listen_ip and not _is_private_v4(self.listen_ip):", "        if False:"),
    ("a listen_ip that is not a private address is said at every look",
     "            if self._refused != self.listen_ip:", "            if True:"),
    ("no change of address is recorded", "        if first and self._gone:", "        if False:"),
    ("an address that came back is taken for a change of address",
     "            self._gone.pop(ip)                       # it came back", "            pass  # it came back"),
    ("a device using a second address that went away is not named",
     "            if gone and (users or ip == self._said):", "            if gone and ip == self._said:"),
    ("an address let go for being off every console's network is called a change of address",
     "            if gone and (users or ip == self._said):", "            if users or ip == self._said:"),
    ("a device still waiting from an earlier change is forgotten at the next",
     "            users = sorted(set(u for us in self._gone.values() for u in us) | set(self._waiting()))",
     "            users = sorted(set(u for us in self._gone.values() for u in us))"),
    ("the warning ignores who asked since",
     "        return [u for u in (m.get(\"users\") or []) if (self.asked.get(u) or (0, \"\"))[0] < m[\"at\"]]",
     "        return list(m.get(\"users\") or [])"),
    ("a device on an address that stayed is named as moved",
     "on == ip and t - at < self.USERS_S", "t - at < self.USERS_S"),
    ("the blocker's thread never works out its addresses", "                    self._rebind(now)\n",
     "                    pass\n"),
    ("the blocker's thread never answers a question",
     "                self._answer(srv, data, peer, on.get(srv, \"\"))\n", "                pass\n"),
    ("the DNS advice is the default route's address whatever is bound",
     "            out[\"set_console_dns_to\"] = out.get(\"listening_on\") or (out.get(\"wanted\") or [\"\"])[0]",
     "            out[\"set_console_dns_to\"] = lan_ip()"),
    ("a loopback address counts as the one the asker reached",
     "        if \":\" in ip or ip.startswith(\"127.\") or ip in (\"\", \"0.0.0.0\"):", "        if \":\" in ip or ip == \"\":"),
    ("an IPv4 address on an IPv6 socket is not read",
     "        if ip.startswith(\"::ffff:\"):\n            ip = ip[7:]\n", ""),
    ("a reply names the address dialled, not the best road on that network", "        return best_on_network(ip)\n",
     "        return ip\n"),
    ("the best road on a network is taken by text order",
     "        return min(cands, key=lambda x: (_link_rank(x, ip, kinds), x))", "        return min(cands)"),
    ("a peer's row for this PC at another of its addresses is fetched",
     "            if not ip or ip in mine:\n                continue\n            with self.lock:",
     "            if not ip or ip == lan_ip():\n                continue\n            with self.lock:"),
    ("the federation document names the default route's address",
     "    ip = here or lan_ip()\n    # WHAT THIS PC CAN HAND OVER", "    ip = lan_ip()\n    # WHAT THIS PC CAN HAND OVER"),
    ("local covers name the default route's address", "    _ip = here or lan_ip()", "    _ip = lan_ip()"),
    ("the federation route does not pass the address the asker reached",
     "            return self._json(federation_self(srv, here=self._here_ip()))",
     "            return self._json(federation_self(srv))"),
    ("the library route does not pass it",
     "            return self._json(build_federated_library(srv, here=self._here_ip()))",
     "            return self._json(build_federated_library(srv))"),
    ("the phone address is the default route's",
     "            _me_ip = self._here_ip() or pc_ip_for_page(srv)", "            _me_ip = lan_ip()"),
    ("a page on this PC is shown the default route's address",
     "    return ip or lan_ip()\n\n\ndef assemble_sources", "    return lan_ip()\n\n\ndef assemble_sources"),
    ("health names the default route's address",
     "                               \"lan_ip\": self._here_ip() or pc_ip_for_page(srv),",
     "                               \"lan_ip\": lan_ip(),"),
    ("known_pcs names the peer's own word first",
     "            url = p.get(\"url\") or \"\"\n"
     "            ip = url.split(\"//\")[-1].split(\"/\")[0].split(\":\")[0] if \"//\" in url else \"\"\n",
     "            ip = p.get(\"lan_ip\") or \"\"\n"),
    ("the check says the default route's address as the one told",
     "        ip = (_REGISTER_STATE.get(c.get(\"id\") or c.get(\"ip\")) or {}).get(\"told\")\n"
     "        if not ip or ip not in mine:\n            ip = companion_ip_for(c.get(\"ip\"))\n",
     "        ip = lan_ip()\n"),
    ("the check names an announcement's address this PC no longer has",
     "        if not ip or ip not in mine:\n            ip = companion_ip_for(c.get(\"ip\"))\n",
     "        if not ip:\n            ip = companion_ip_for(c.get(\"ip\"))\n"),
    ("the connection check does not say what each console is told",
     "            consoles_told_said(srv),\n", "            \"consoles are told %s\" % lan_ip(),\n"),
    ("the connection check never names a DNS that still points at the old address",
     "        if _mw:\n            add(\"pc-dns\", \"warn\", _mw[0], _mw[1], _mw[2])", "        if False:\n            pass"),
]

_SRC = os.path.join(COMPANION, "server.py")
_TEXT = io.open(_SRC, encoding="utf-8", errors="replace").read()
_one = os.environ.get("PMS_WIFI_ADDR_PERTURB", "")
if _one and "--perturb" not in sys.argv:
    _lab, _old, _new = PERTURB[int(_one)]
    if _TEXT.count(_old) != 1:
        raise SystemExit("PERTURB-MISS: the text occurs %d times in server.py, not once" % _TEXT.count(_old))
    _TEXT = _TEXT.replace(_old, _new)
if "--perturb" not in sys.argv:
    S = types.ModuleType("server")
    S.__file__ = _SRC
    sys.modules["server"] = S
    exec(compile(_TEXT, S.__file__, "exec"), S.__dict__)

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name, ("" if cond or detail == "" else "  - %s" % (detail,))))
    return bool(cond)


class Patch(object):
    """Attributes of the server module, swapped for the length of a with-block."""

    def __init__(self, **kw):
        self.kw, self.old = kw, {}

    def __enter__(self):
        for k, v in self.kw.items():
            self.old[k] = getattr(S, k)
            setattr(S, k, v)
        return self

    def __exit__(self, *a):
        for k, v in self.old.items():
            setattr(S, k, v)


class FakeTime(object):
    """time, as the module reads it: a clock moved by the test."""

    def __init__(self, t=1000.0):
        self.t = t

    def monotonic(self):
        return self.t

    def time(self):
        return 1.7e9 + self.t

    def sleep(self, s):
        self.t += s


class Quiet(object):
    """Captures what the module prints."""

    def __enter__(self):
        self.buf, self.was = io.StringIO(), sys.stdout
        sys.stdout = self.buf
        return self

    def __exit__(self, *a):
        sys.stdout = self.was

    def text(self):
        return self.buf.getvalue()


CABLE, WIFI, VPN = 6, 71, 53
CON = "10.250.0.80"


def rows(*spec):
    """An adapter table: (address, IfType, metric) per row."""
    return [{"ip": ip, "type": t, "metric": m, "index": i + 1, "name": ""} for i, (ip, t, m) in enumerate(spec)]


def pick(ips, table, route, target=CON, lan="10.250.9.9"):
    with Patch(local_ips=lambda: sorted(ips), _addr_rows=lambda: table, _route_source=lambda t: route,
               lan_ip=lambda: lan):
        return S.companion_ip_for(target)


# ---- the address a console is given ------------------------------------------------------------------------------------
def t_road():
    S._TOLD.clear()
    ok("cable and Wi-Fi in one network, the route's tie on Wi-Fi: the console is given the cable",
       pick(["10.250.0.87", "10.250.0.89"], rows(("10.250.0.87", WIFI, 25), ("10.250.0.89", CABLE, 25)),
            "10.250.0.87") == "10.250.0.89")
    S._TOLD.clear()
    ok("...whatever order the numbers sort in (10.250.0.100 on Wi-Fi, 10.250.0.87 on the cable)",
       pick(["10.250.0.100", "10.250.0.87"], rows(("10.250.0.100", WIFI, 25), ("10.250.0.87", CABLE, 25)),
            "10.250.0.100") == "10.250.0.87")
    S._TOLD.clear()
    ok("two cables: the lower metric",
       pick(["10.250.0.89", "10.250.0.90"], rows(("10.250.0.89", CABLE, 25), ("10.250.0.90", CABLE, 5)),
            "10.250.0.89") == "10.250.0.90")
    S._TOLD.clear()
    a = pick(["10.250.0.87", "10.250.0.89"], None, "10.250.0.89")
    S._TOLD.clear()
    b = pick(["10.250.0.87", "10.250.0.89"], None, "10.250.0.87")
    ok("with no adapter table (off Windows) the operating system's own pick decides", (a, b) ==
       ("10.250.0.89", "10.250.0.87"), (a, b))
    S._TOLD.clear()
    ok("a VPN holding the route never outranks an address on the console's network",
       pick(["10.250.0.89", "10.8.0.2"], rows(("10.250.0.89", WIFI, 40), ("10.8.0.2", VPN, 1)), "10.8.0.2")
       == "10.250.0.89")
    S._TOLD.clear()
    ok("...also with no adapter table",
       pick(["10.250.0.89", "10.8.0.2"], None, "10.8.0.2") == "10.250.0.89")
    S._TOLD.clear()
    ok("an address the list missed but the route names is the one given",
       pick(["10.250.1.5"], None, "10.250.0.87") == "10.250.0.87")
    S._TOLD.clear()
    a = pick(["10.250.1.5"], None, "10.250.1.5", target="10.250.7.7")
    b = pick(["10.250.1.5"], None, "", target="10.250.7.7")
    ok("nothing on the console's network: the route's answer, else lan_ip() - as before", (a, b) ==
       ("10.250.1.5", "10.250.9.9"), (a, b))
    S._TOLD.clear()
    ok("one address on the console's network is given as it always was",
       pick(["10.250.0.87"], rows(("10.250.0.87", WIFI, 40)), "10.250.0.87") == "10.250.0.87")


def t_sticky():
    ft = FakeTime()
    S._TOLD.clear()
    both = (["10.250.0.87", "10.250.0.89"], rows(("10.250.0.87", WIFI, 40), ("10.250.0.89", CABLE, 5)), "10.250.0.89")
    with Patch(time=ft):
        a = pick(["10.250.0.87"], rows(("10.250.0.87", WIFI, 40)), "10.250.0.87")
        b = pick(*both)
        ft.t += 8
        c = pick(*both)
        ft.t += 13
        d = pick(*both)
        e = pick(["10.250.0.87"], rows(("10.250.0.87", WIFI, 40)), "10.250.0.87")
    ok("on Wi-Fi alone the console is given the Wi-Fi address", a == "10.250.0.87", a)
    ok("a cable plugged in beside it does not move the console at once, nor 8 s later", (b, c) ==
       ("10.250.0.87", "10.250.0.87"), (b, c))
    ok("...it does once the cable has been the better road for %d s" % S.TOLD_SWITCH_S, d == "10.250.0.89", d)
    ok("the cable comes out: back to Wi-Fi at once", e == "10.250.0.87", e)
    S._TOLD.clear()
    seen = []
    two = rows(("10.250.0.87", WIFI, 25), ("10.250.0.88", WIFI, 25))
    with Patch(time=ft):
        seen.append(pick(["10.250.0.87", "10.250.0.88"], two, "10.250.0.87"))
        for i in range(8):
            ft.t += 8
            seen.append(pick(["10.250.0.87", "10.250.0.88"], two, "10.250.0.88" if i % 2 == 0 else "10.250.0.87"))
    ok("a route answer that flips between two equal links does not move the console", set(seen) == {"10.250.0.87"},
       seen)
    S._TOLD.clear()
    with Patch(time=ft):
        f = pick(["10.250.0.88"], two[1:], "")
        g = pick(["10.250.0.87", "10.250.0.88"], two, "")
        ft.t += 60
        h = pick(["10.250.0.87", "10.250.0.88"], two, "")
    ok("an address as good as any other stays - also a minute after another equal one appeared", (f, g, h) ==
       ("10.250.0.88", "10.250.0.88", "10.250.0.88"), (f, g, h))


# ---- this PC's addresses ----------------------------------------------------------------------------------------------
def t_table():
    with Patch(_addr_rows=lambda: rows(("10.250.0.87", WIFI, 40), ("172.20.80.1", CABLE, 15)),
               lan_ip=lambda: "10.250.0.87"):
        got = S.local_ips()
    ok("this PC's addresses are the adapter table's (and lan_ip's) - nothing else", got == ["10.250.0.87", "172.20.80.1"],
       got)
    fake = types.SimpleNamespace(getaddrinfo=lambda *a, **k: [(2, 1, 0, "", ("10.250.5.5", 0))],
                                 gethostname=lambda: "box", AF_INET=2)
    with Patch(_addr_rows=lambda: None, lan_ip=lambda: "127.0.0.1", socket=fake):
        got = S.local_ips()
    ok("...and the host name's addresses when there is no table, as before", got == ["10.250.5.5"], got)
    with Patch(_addr_rows=lambda: rows(("10.250.0.89", CABLE, 5), ("10.250.0.87", WIFI, 40), ("10.8.0.2", VPN, 1))):
        kinds = (S.link_kind("10.250.0.89"), S.link_kind("10.250.0.87"), S.link_kind("10.8.0.2"),
                 S.link_kind("10.250.0.50"))
    ok("an address's link: the cable, Wi-Fi, or not known", kinds == ("cable", "Wi-Fi", "", ""), kinds)
    virt = [{"ip": "10.250.0.95", "type": CABLE, "metric": 5, "index": 9, "name": "vEthernet (External)",
             "desc": "Hyper-V Virtual Ethernet Adapter"},
            {"ip": "10.250.0.96", "type": CABLE, "metric": 5, "index": 10, "name": "Ethernet 3",
             "desc": "TAP-Windows Adapter V9"}]
    with Patch(_addr_rows=lambda: virt):
        v = (S.link_kind("10.250.0.95"), S.link_kind("10.250.0.96"))
    ok("a Hyper-V switch (it can sit on the Wi-Fi) or a VPN's TAP adapter is never called the cable", v == ("", ""), v)


def table(*adapters):
    """An adapter table as GetAdaptersAddresses fills one, made here with the module's own classes:
    (IfType, OperStatus, metric, name, description, [(address, DadState, address family), ...]) per adapter.
    Returns (a pointer to the first adapter, the objects that keep the table alive)."""
    api = S._adapter_api()
    C = api["ctypes"]
    keep, prev, first = [], None, None
    for iftype, oper, metric, name, desc, addrs in adapters:
        a = api["Adapter"]()
        a.Length, a.IfType, a.OperStatus, a.Ipv4Metric = C.sizeof(api["Adapter"]), iftype, oper, metric
        a.FriendlyName, a.Description = name, desc
        uprev = None
        for ip, dad, fam in addrs:
            sa = api["SockAddr"]()
            sa.family = fam
            for i, b in enumerate(socket.inet_aton(ip)):
                sa.data[2 + i] = b                   # sockaddr_in: the port, then the address
            u = api["Unicast"]()
            u.Address.sockaddr = C.pointer(sa)
            u.Address.length = 16
            u.DadState = dad
            keep += [sa, u]
            if uprev is None:
                a.FirstUnicastAddress = C.pointer(u)
            else:
                uprev.Next = C.pointer(u)
            uprev = u
        keep.append(a)
        if prev is None:
            first = a
        else:
            prev.Next = C.pointer(a)
        prev = a
    return C.pointer(first), keep


def t_table_parse():
    """The adapter table's own reader: which adapters and addresses count, its layout, and that reading it makes nothing
    that stays behind."""
    first, _keep = table(
        (CABLE, 2, 5, "Ethernet", "Intel(R) Ethernet Connection", [("10.250.0.89", 4, 2)]),        # unplugged: down
        (WIFI, 1, 40, "Wi-Fi", "Intel(R) Wi-Fi 6", [("10.250.0.87", 4, 2), ("10.250.0.86", 1, 2), ("10.250.0.85", 3, 2),
                                                     ("10.250.0.84", 2, 2), ("169.254.7.7", 4, 2), ("10.250.0.83", 4, 23)]),
        (24, 1, 75, "Loopback Pseudo-Interface 1", "Software Loopback Interface 1", [("127.0.0.1", 4, 2)]),
        (CABLE, 1, 15, "vEthernet (WSL)", "Hyper-V Virtual Ethernet Adapter", [("172.20.80.1", 4, 2)]))
    got = [(r["ip"], r["type"], r["metric"], r["name"], r["desc"]) for r in S._adapter_rows_from(first)]
    ok("an unplugged cable's last address (its adapter down) is not this PC's", "10.250.0.89" not in [g[0] for g in got],
       got)
    ok("...nor an address still being checked, found to be a duplicate or given up (DadState 1, 2, 3)",
       not set(["10.250.0.86", "10.250.0.85", "10.250.0.84"]) & set(g[0] for g in got), got)
    ok("...nor a 169.254 address, an address of another family, or loopback; what is up and in use is, with its kind, "
       "metric, name and description", got == [("10.250.0.87", WIFI, 40, "Wi-Fi", "Intel(R) Wi-Fi 6"),
                                               ("172.20.80.1", CABLE, 15, "vEthernet (WSL)",
                                                "Hyper-V Virtual Ethernet Adapter")], got)
    api = S._adapter_api()
    C = api["ctypes"]
    if C.sizeof(C.c_void_p) == 8:
        A, U = api["Adapter"], api["Unicast"]
        offs = (A.Next.offset, A.FirstUnicastAddress.offset, A.Description.offset, A.FriendlyName.offset,
                A.IfType.offset, A.OperStatus.offset, A.Ipv4Metric.offset, U.Next.offset, U.Address.offset,
                U.DadState.offset)
        ok("the table's layout is iptypes.h's (64-bit offsets of every field read)",
           offs == (8, 24, 64, 72, 100, 104, 216, 8, 16, 40), offs)
    cache = getattr(C, "_pointer_type_cache", None)
    if cache is not None:
        S._adapter_api()
        if sys.platform == "win32":
            S._win_adapter_rows()
        n0 = len(cache)
        for _ in range(300):
            S._adapter_api()
            if sys.platform == "win32":
                S._win_adapter_rows()
        ok("reading the table 300 times makes no new ctypes type (made at every read, it grew the app 22 KB a read)",
           len(cache) == n0, (n0, len(cache)))
    else:
        print("  [ .. ] this Python keeps no ctypes pointer cache - nothing to grow")
    if sys.platform == "win32":
        try:
            real, err = S._win_adapter_rows(), ""
        except Exception as e:                       # noqa: BLE001 - a raise is the failure this reports
            real, err = None, repr(e)
        good = isinstance(real, list) and bool(real) and all(
            isinstance(r.get("type"), int) and r.get("ip", "").count(".") == 3
            and not r["ip"].startswith(("127.", "169.254.")) and (r.get("metric") is None or isinstance(r["metric"], int))
            for r in real)
        ok("this PC's own adapter table is read (a local call) - addresses, kinds and metrics", good, err or real)
        li = S.lan_ip()
        if li != "127.0.0.1":
            ok("...and it holds the address this PC sends from (lan_ip) - the table is read right, not just read",
               li in [r.get("ip") for r in (real or [])], (li, real))
        else:
            print("  [ .. ] this PC has no route out - the table is checked by its layout only")
    else:
        print("  [ .. ] the adapter table is Windows' - not read here")


def t_lan_ip():
    class Udp(object):
        def __init__(self, routes, asked):
            self.routes, self.asked, self.ip = routes, asked, None

        def connect(self, addr):
            self.asked.append(addr[0])
            if addr[0] not in self.routes:
                raise OSError(10051, "no route")
            self.ip = self.routes[addr[0]]

        def getsockname(self):
            return (self.ip, 50000)

        def close(self):
            pass

    def run(routes):
        asked = []
        fake = types.SimpleNamespace(socket=lambda *a: Udp(routes, asked), AF_INET=2, SOCK_DGRAM=2)
        with Patch(socket=fake):
            return S.lan_ip(), asked
    a, asked = run({"8.8.8.8": "10.250.0.89", "10.255.255.255": "10.8.0.2"})
    ok("lan_ip() asks about a public address first - a VPN routing 10.0.0.0/8 does not answer for the house",
       a == "10.250.0.89" and asked[:1] == ["8.8.8.8"], (a, asked))
    b, _ = run({"10.255.255.255": "10.250.0.89"})
    c, _ = run({})
    ok("...then 10.255.255.255, then 127.0.0.1", (b, c) == ("10.250.0.89", "127.0.0.1"), (b, c))


# ---- every address in a reply is the one the asker reached ------------------------------------------------------------
class Conn(object):
    def __init__(self, addr):
        self.addr = addr

    def getsockname(self):
        return self.addr


GAME = {"title_id": "CUSA00001", "name": "Game", "platform": "PS4", "has_icon": True, "size": 1,
        "base": [{"install_key": "k1", "version": "01.00", "size": 1, "file": "g.pkg"}], "updates": [], "dlc": []}


def server(consoles=(), dns=None):
    cfg = {"companion": {"port": 8710}, "console": {"shop_port": 8710}, "federation": {"name": "LAPTOP"},
           "device": {"id": "lap0000000000001", "name": "LAPTOP"}, "consoles": [dict(c) for c in consoles]}
    fleet = types.SimpleNamespace(consoles=[dict(c) for c in consoles], ids=lambda: [], bridge=lambda cid: None,
                                  bridges={})
    return types.SimpleNamespace(cfg=cfg, library=types.SimpleNamespace(games=[dict(GAME)], gen=0, last_scan_ms=0),
                                 peers=None, fleet=fleet, dns=dns)


def get(srv, path, local=None):
    h = S._DetachedHandler(srv)
    if local is not None:
        h.connection = Conn(local)
    h.path = path
    r = h._do_GET()
    return r[0] if isinstance(r, tuple) else r


def t_here():
    h = S._DetachedHandler(server())
    said = []
    for addr in (("10.250.0.87", 8710), ("127.0.0.1", 8710), ("::ffff:10.250.0.87", 8710, 0, 0), ("::1", 8710, 0, 0),
                 ("0.0.0.0", 0)):
        h.connection = Conn(addr)
        said.append(h._here_ip())
    del h.connection
    said.append(h._here_ip())
    ok("the address the asker reached: a LAN one is read, loopback and the rest are not known",
       said[:2] == ["10.250.0.87", ""] and said[3:] == ["", "", ""], said)
    ok("...an IPv4 address on an IPv6 socket is read too", said[2] == "10.250.0.87", said)

    stubs = dict(_first_bridge=lambda s: None, _library_counts=lambda s: {"total": 1}, _library_capacity=lambda s: {},
                 _library_drives=lambda s: [], lan_ip=lambda: "10.250.9.9", _bridge_for=lambda *a, **k: None,
                 build_library=lambda s: {"games": [dict(g) for g in s.library.games]},
                 local_ips=lambda: ["10.250.0.87", "10.250.9.9"], _addr_rows=lambda: None)
    keep_fs = S.payload_engine.fleet_summary
    S.payload_engine.fleet_summary = lambda cfg, web: []
    try:
        with Patch(**stubs):
            srv = server()
            doc = S.federation_self(srv, here="10.250.0.87")
            doc0 = S.federation_self(srv)
            via = get(srv, "/api/federation", ("10.250.0.87", 8710))
            lib = get(srv, "/api/library", ("10.250.0.87", 8710))
            lib0 = S.build_federated_library(srv)
            net = get(srv, "/api/network?scan=0", ("10.250.0.87", 8710))
            with Patch(companion_ip_for=lambda ip: "10.250.0.89" if ip == CON else ""):
                net_lo = get(server([{"id": "ps5", "ip": CON, "platform": "ps5"}]), "/api/network?scan=0",
                             ("127.0.0.1", 8710))
            net_none = get(server(), "/api/network?scan=0", ("127.0.0.1", 8710))
    finally:
        S.payload_engine.fleet_summary = keep_fs
    g = (doc.get("games") or [{}])[0]
    ok("/api/federation names the address the asker reached: url, lan_url, lan_ip",
       (doc.get("url"), doc.get("lan_url"), doc.get("lan_ip")) ==
       ("http://10.250.0.87:8710", "http://10.250.0.87:8710/library/", "10.250.0.87"), doc.get("url"))
    ok("...and every cover and icon URL", (g.get("thumb_url"), g.get("icon_url")) ==
       ("http://10.250.0.87:8710/thumb/CUSA00001.webp", "http://10.250.0.87:8710/icon/CUSA00001.png"), g)
    g0 = (doc0.get("games") or [{}])[0]
    ok("...with every key, in the same order, as the document asked with no address (the PS5 reads fixed keys)",
       list(doc) == list(doc0) and list(g) == list(g0), (list(doc), list(doc0)))
    ok("asked with no address it is lan_ip()'s, as before", doc0.get("url") == "http://10.250.9.9:8710",
       doc0.get("url"))
    ok("the federation route passes the address the asker reached", (via or {}).get("url") == "http://10.250.0.87:8710",
       (via or {}).get("url"))
    lg = ((lib or {}).get("games") or [{}])[0]
    lg0 = ((lib0 or {}).get("games") or [{}])[0]
    ok("/api/library's local covers name the address the asker reached",
       lg.get("thumb_url") == "http://10.250.0.87:8710/thumb/CUSA00001.webp", lg.get("thumb_url"))
    ok("...and lan_ip()'s for the install lanes, which ask with none",
       lg0.get("thumb_url") == "http://10.250.9.9:8710/thumb/CUSA00001.webp", lg0.get("thumb_url"))
    ok("Settings' phone address is the one the asker reached",
       ((net or {}).get("this_pc") or {}).get("url") == "http://10.250.0.87:8710", (net or {}).get("this_pc"))
    ok("...and on this PC's own page, the address its console is given",
       ((net_lo or {}).get("this_pc") or {}).get("url") == "http://10.250.0.89:8710", (net_lo or {}).get("this_pc"))
    ok("...or lan_ip() with no console", ((net_none or {}).get("this_pc") or {}).get("lan_ip") == "10.250.9.9",
       (net_none or {}).get("this_pc"))


def t_best_road():
    """A PC with its cable and Wi-Fi in one network, dialled at its Wi-Fi address by another PC: every reply names the
    cable, so the URLs that PC hands its consoles for this PC's games cross the cable."""
    both = rows(("10.250.0.87", WIFI, 40), ("10.250.0.89", CABLE, 25))
    with Patch(local_ips=lambda: ["10.250.0.87", "10.250.0.89"], _addr_rows=lambda: both):
        a = (S.best_on_network("10.250.0.87"), S.best_on_network("10.250.0.89"))
    ok("dialled at its Wi-Fi address or at its cable's, this PC names its cable on that network",
       a == ("10.250.0.89", "10.250.0.89"), a)
    two = rows(("10.250.0.87", WIFI, 25), ("10.250.0.88", WIFI, 25))
    with Patch(local_ips=lambda: ["10.250.0.87", "10.250.0.88"], _addr_rows=lambda: two):
        b = S.best_on_network("10.250.0.88")
    ok("...two equal links: the address dialled stays (not the one that sorts first)", b == "10.250.0.88", b)
    with Patch(local_ips=lambda: ["10.250.0.87", "10.250.1.89"],
               _addr_rows=lambda: rows(("10.250.0.87", WIFI, 40), ("10.250.1.89", CABLE, 5))):
        c = S.best_on_network("10.250.0.87")
    ok("...and a cable on another network is never named", c == "10.250.0.87", c)
    stubs = dict(_first_bridge=lambda s: None, _library_counts=lambda s: {"total": 1}, _library_capacity=lambda s: {},
                 _library_drives=lambda s: [], lan_ip=lambda: "10.250.0.87", _bridge_for=lambda *a, **k: None,
                 build_library=lambda s: {"games": [dict(g) for g in s.library.games]},
                 local_ips=lambda: ["10.250.0.87", "10.250.0.89"], _addr_rows=lambda: both)
    keep_fs = S.payload_engine.fleet_summary
    S.payload_engine.fleet_summary = lambda cfg, web: []
    try:
        with Patch(**stubs):
            fed = get(server(), "/api/federation", ("10.250.0.87", 8710))
    finally:
        S.payload_engine.fleet_summary = keep_fs
    g = ((fed or {}).get("games") or [{}])[0]
    ok("/api/federation asked at the Wi-Fi address names the cable: url, lan_url, lan_ip and the covers",
       ((fed or {}).get("url"), (fed or {}).get("lan_url"), (fed or {}).get("lan_ip"), g.get("thumb_url")) ==
       ("http://10.250.0.89:8710", "http://10.250.0.89:8710/library/", "10.250.0.89",
        "http://10.250.0.89:8710/thumb/CUSA00001.webp"), fed and (fed.get("url"), g.get("thumb_url")))


def t_adopt_self():
    """A peer lists this PC at the address it reached it at - on a PC with a cable and Wi-Fi, maybe not the default
    route's: this PC must not fetch its own document from there."""
    cfg = {"companion": {"port": 8710}, "device": {"id": "me00000000000000", "name": "THIS-PC"}}
    reg = S.PeerRegistry(cfg)
    asked = []

    def hget(url, timeout=None):
        asked.append(url)
        return {"id": "cas0000000000002", "name": "CASITA"} if "10.250.0.79" in url else {"id": "me00000000000000"}
    with Patch(http_get_json=hget, lan_ip=lambda: "10.250.0.89", local_ips=lambda: ["10.250.0.87", "10.250.0.89"]):
        reg._adopt({"known_pcs": [{"lan_ip": "10.250.0.87", "port": 8710, "online": True, "id": "me00000000000000"},
                                  {"lan_ip": "10.250.0.79", "port": 8710, "online": True, "id": "cas0000000000002"}]},
                   "me00000000000000")
    ok("a peer's row for this PC at its other address is not fetched (it was this PC's own document)",
       "http://10.250.0.87:8710/api/federation" not in asked, asked)
    ok("...another PC's row still is, and that PC is taken on", "http://10.250.0.79:8710/api/federation" in asked
       and "cas0000000000002" in reg.peers, (asked, sorted(reg.peers)))


def t_health():
    """/api/health's lan_ip, through the route, on a PC with no console."""
    srv = server()
    srv.cfg["library"] = {}
    try:
        with Patch(lan_ip=lambda: "10.250.9.9", companion_ip_for=lambda ip: "10.250.0.89",
                   local_ips=lambda: ["10.250.0.87", "10.250.9.9"], _addr_rows=lambda: None), Quiet():
            h = get(srv, "/api/health", ("10.250.0.87", 8710))
            h_lo = get(srv, "/api/health", ("127.0.0.1", 8710))
        err = ""
    except Exception as e:                           # noqa: BLE001 - a raise is the failure this reports
        h, h_lo, err = {}, {}, repr(e)
    ok("/api/health's lan_ip is the address the asker reached - a phone's page remembers it as this PC",
       (h or {}).get("lan_ip") == "10.250.0.87", err or (h or {}).get("lan_ip"))
    ok("...and lan_ip() on this PC's own page with no console", (h_lo or {}).get("lan_ip") == "10.250.9.9",
       err or (h_lo or {}).get("lan_ip"))


def t_known_pcs():
    cfg = {"companion": {"port": 8710}, "device": {"id": "me00000000000000", "name": "THIS-PC"}}
    reg = S.PeerRegistry(cfg)
    reg.peers["cas"] = {"id": "cas0000000000002", "lan_ip": "10.8.0.6", "url": "http://10.250.0.79:8710",
                        "online": True}
    reg.peers["old"] = {"id": "old0000000000003", "lan_ip": "10.250.0.77", "online": False}
    rows_ = S._known_pc_addrs(types.SimpleNamespace(peers=reg, cfg=cfg))
    got = dict((r["id"], r["lan_ip"]) for r in rows_)
    ok("known_pcs names the address this PC reached a peer at, not the peer's own default route",
       got.get("cas0000000000002") == "10.250.0.79", rows_)
    ok("...and the peer's own word for a row with no url", got.get("old0000000000003") == "10.250.0.77", rows_)


# ---- the PSN blocker --------------------------------------------------------------------------------------------------
class FakeSock(object):
    def __init__(self, ip):
        self.ip, self.closed, self.sent = ip, False, []

    def close(self):
        self.closed = True

    def sendto(self, data, peer):
        self.sent.append((data, peer))


def dns_query(name, qid=0x4242):
    head = struct.pack(">HHHHHH", qid, 0x0100, 1, 0, 0, 0)
    qname = b"".join(bytes([len(p)]) + p.encode() for p in name.split(".")) + b"\x00"
    return head + qname + struct.pack(">HH", 1, 1)


def blocker(consoles=(), psn=None, bind=None):
    d = S.DnsBlocker({"psn_block": dict(psn or {})},
                     fleet=types.SimpleNamespace(consoles=[dict(c) for c in consoles]))
    d._bind = bind or (lambda ip: FakeSock(ip))
    d._forward = lambda data: b"forwarded"          # never the network
    return d


PS4 = {"id": "ps4", "ip": "10.250.0.91", "platform": "ps4"}


def t_dns_wanted():
    with Patch(companion_ip_for=lambda ip: {"10.250.0.91": "10.250.0.89"}.get(ip, ""), lan_ip=lambda: "10.250.0.89",
               local_ips=lambda: ["10.250.0.89", "172.20.80.1"]):
        a = blocker([PS4]).wanted()
    with Patch(companion_ip_for=lambda ip: "10.250.0.89", lan_ip=lambda: "10.250.0.87"):
        b = blocker([PS4]).wanted()
    ok("the blocker answers on this PC's address toward each console - no virtual switch's address",
       a == ["10.250.0.89"], a)
    ok("...and on the default route's too, where a console may already be pointed", b == ["10.250.0.89", "10.250.0.87"],
       b)
    with Patch(companion_ip_for=lambda ip: "10.250.0.87", lan_ip=lambda: "10.8.0.2"):
        vpn = blocker([PS4]).wanted()
    with Patch(lan_ip=lambda: "10.250.0.87"):
        none = blocker([]).wanted()
    ok("...but never when the default route's address is off every console's network - a VPN's", vpn == ["10.250.0.87"],
       vpn)
    ok("...and with no console saved, the default route's address, as before 4.0.4", none == ["10.250.0.87"], none)
    bad = []
    for li in ("0.0.0.0", "127.0.0.1", "100.64.1.2", "203.0.113.9"):
        with Patch(companion_ip_for=lambda ip: li, lan_ip=lambda: li):
            bad.append(blocker([PS4]).wanted())
    ok("never 0.0.0.0, loopback or a public address", bad == [[], [], [], []], bad)
    with Patch(lan_ip=lambda: "10.250.0.87"):
        c = blocker(psn={"listen_ip": "10.250.0.50"}).wanted()
        e = blocker(psn={"listen_ip": "8.8.4.4"}).wanted()
    ok("listen_ip, when set, is the one address - and only when it is a private one", (c, e) == (["10.250.0.50"], []),
       (c, e))
    d = S.DnsBlocker({"psn_block": {}, "consoles": [{"ip": "10.250.0.91", "platform": "ps4"}]})
    with Patch(companion_ip_for=lambda ip: "10.250.0.89" if ip == "10.250.0.91" else "", lan_ip=lambda: "127.0.0.1"):
        f = d.wanted()
    ok("with no fleet handed over, the consoles of its config", f == ["10.250.0.89"], f)


def world(w):
    """The three answers one look of the blocker reads, from a dict the test changes: w["con"] (companion_ip_for),
    w["lan"] (lan_ip) and w["local"] (local_ips)."""
    return dict(companion_ip_for=lambda ip: w["con"], lan_ip=lambda: w["lan"], local_ips=lambda: list(w["local"]))


def t_dns_move():
    ft = FakeTime()
    ans = {"ip": "10.250.0.89"}
    d = blocker([PS4])
    q = dns_query("gs2.ww.prod.dl.playstation.net")
    with Patch(time=ft, companion_ip_for=lambda ip: ans["ip"], lan_ip=lambda: ans["ip"],
               local_ips=lambda: [ans["ip"]]), Quiet() as out:
        d._rebind()
        first = (d.bound, list(d.bound_all))
        s89 = d.socks.get("10.250.0.89")
        d._answer(s89, q, ("10.250.0.91", 5353), "10.250.0.89")
        reply = s89.sent[-1][0] if s89 and s89.sent else b""
        ft.t += 60
        ans["ip"] = "10.250.0.87"                    # the cable came out: Wi-Fi now
        d._rebind()
        moved = dict(d.moved or {})
        warn = d.moved_warning({"10.250.0.91": "PS4"})
        st = d.status()
        api = get(server(dns=d), "/api/psn-block")
        ft.t += 5
        d._answer(d.socks.get("10.250.0.87"), q, ("10.250.0.91", 5353), "10.250.0.87")
        after = d.moved_warning({"10.250.0.91": "PS4"})
    ok("the blocker takes this PC's address toward the console", first == ("10.250.0.89", ["10.250.0.89"]), first)
    ok("...and answers a Sony name there with NXDOMAIN", len(reply) > 3 and reply[3] & 0x0F == 3, reply[:4])
    ok("this PC moves to Wi-Fi: the old address is let go and the new one taken",
       s89 is not None and s89.closed and "10.250.0.89" not in d.socks and d.bound == "10.250.0.87", sorted(d.socks))
    ok("...the change is recorded, with the device that used the old address",
       (moved.get("from"), moved.get("to"), moved.get("users")) == ("10.250.0.89", "10.250.0.87", ["10.250.0.91"]),
       moved)
    ok("...and said in the connection check's words: which console, and the address to set",
       bool(warn) and "PS4 (10.250.0.91)" in warn[0] and "10.250.0.87" in warn[2], warn)
    ok("/api/psn-block names the address really taken, and every one", (api or {}).get("set_console_dns_to") ==
       "10.250.0.87" and st.get("listening_on_all") == ["10.250.0.87"], api)
    ok("once the console asks the new address, nothing more is said", after is None, after)
    ok("pms.log says the change once", out.text().count("changed from 10.250.0.89 to 10.250.0.87") == 1, out.text())

    # A phone using the default route's address, which stays; the console's address (the cable's) goes.
    d2 = blocker([PS4])
    ans2 = {"con": "10.250.0.89", "lan": "10.250.0.87", "local": ["10.250.0.87", "10.250.0.89"]}
    with Patch(time=ft, **world(ans2)), Quiet():
        d2._rebind()
        d2._answer(d2.socks["10.250.0.89"], q, ("10.250.0.91", 5353), "10.250.0.89")
        d2._answer(d2.socks["10.250.0.87"], q, ("10.250.0.33", 5353), "10.250.0.87")
        ft.t += 30
        ans2.update(con="10.250.0.87", local=["10.250.0.87"])
        d2._rebind()
    ok("a device that asked an address that stayed is not named as moved",
       (d2.moved or {}).get("users") == ["10.250.0.91"], d2.moved)


def t_dns_dock():
    """A cable plugged in beside Wi-Fi moves the consoles' pulls to the cable; the Wi-Fi address is still this PC's, and a
    console whose DNS names it must go on being answered - and not be told its address changed."""
    ft = FakeTime()
    q = dns_query("gs2.ww.prod.dl.playstation.net")
    names = {"10.250.0.91": "PS4"}
    w = {"con": "10.250.0.87", "lan": "10.250.0.87", "local": ["10.250.0.87"]}
    d = blocker([PS4])
    with Patch(time=ft, **world(w)), Quiet() as out:
        d._rebind()
        s87 = d.socks.get("10.250.0.87")
        d._answer(s87, q, ("10.250.0.91", 5353), "10.250.0.87")
        ft.t += 60
        w.update(con="10.250.0.89", lan="10.250.0.89", local=["10.250.0.87", "10.250.0.89"])
        d._rebind()
        docked = (sorted(d.socks), bool(s87 and s87.closed), d.moved, d.moved_warning(names), d.bound)
        api = get(server(dns=d), "/api/psn-block")
        ft.t += 60
        w.update(con="10.250.0.87", lan="10.250.0.87", local=["10.250.0.87"])
        d._rebind()
        undocked = (sorted(d.socks), d.moved, d.bound)
    ok("a cable plugged in beside Wi-Fi: the Wi-Fi address a console uses for DNS is still answered on, beside the cable's",
       docked[:2] == (["10.250.0.87", "10.250.0.89"], False), docked)
    ok("...no change of address is claimed - the Wi-Fi address is still this PC's", docked[2:4] == (None, None), docked)
    ok("...and the address to set a console's DNS to stays the one it was (not the cable's, gone at the next undock)",
       docked[4] == "10.250.0.87" and (api or {}).get("set_console_dns_to") == "10.250.0.87", (docked[4], api))
    ok("the cable comes out again: its address is let go, nothing moved", undocked == (["10.250.0.87"], None,
                                                                                       "10.250.0.87"), undocked)
    ok("...and pms.log never claims a change of address", "changed from" not in out.text(), out.text())

    # Started on the cable, the PS4 pointed there: the move to Wi-Fi is said once; docking again moves nothing.
    w = {"con": "10.250.0.89", "lan": "10.250.0.89", "local": ["10.250.0.87", "10.250.0.89"]}
    d = blocker([PS4])
    with Patch(time=ft, **world(w)), Quiet() as out:
        d._rebind()
        d._answer(d.socks["10.250.0.89"], q, ("10.250.0.91", 5353), "10.250.0.89")
        ft.t += 60
        w.update(con="10.250.0.87", lan="10.250.0.87", local=["10.250.0.87"])
        d._rebind()
        moved = dict(d.moved or {})
        warn = d.moved_warning(names)
        ft.t += 5
        d._answer(d.socks["10.250.0.87"], q, ("10.250.0.91", 5353), "10.250.0.87")   # its DNS set to the new address
        ft.t += 60
        w.update(con="10.250.0.89", lan="10.250.0.89", local=["10.250.0.87", "10.250.0.89"])
        d._rebind()
        redocked = (sorted(d.socks), d.bound, d.moved_warning(names), dict(d.moved or {}) == moved)
    ok("on the cable, the PS4's DNS there: the move to Wi-Fi names the PS4 and the address to set",
       (moved.get("from"), moved.get("to"), moved.get("users")) == ("10.250.0.89", "10.250.0.87", ["10.250.0.91"])
       and bool(warn) and "10.250.0.87" in warn[2], (moved, warn))
    ok("...and docking again keeps the PS4's new address answered and named, with nothing more to say",
       redocked == (["10.250.0.87", "10.250.0.89"], "10.250.0.87", None, True), redocked)
    ok("...pms.log says the one change once", out.text().count("changed from") == 1, out.text())


def t_dns_more():
    """A VPN, a second address, a Wi-Fi that drops, two changes in a row, a listen_ip that cannot be used."""
    ft = FakeTime()
    q = dns_query("gs2.ww.prod.dl.playstation.net")
    names = {"10.250.0.91": "PS4"}
    w = {"con": "10.250.0.87", "lan": "10.250.0.87", "local": ["10.250.0.87"]}
    d = blocker([PS4])
    with Patch(time=ft, **world(w)), Quiet() as out:
        d._rebind()
        ft.t += 30
        w.update(lan="10.8.0.2", local=["10.250.0.87", "10.8.0.2"])       # a VPN takes the default route
        d._rebind()
    ok("a VPN that takes the default route gets no DNS forwarder on its address",
       sorted(d.socks) == ["10.250.0.87"] and "10.8.0.2" not in out.text(), (sorted(d.socks), out.text()))

    w = {"con": "", "lan": "10.8.0.2", "local": ["10.250.0.87", "10.8.0.2"]}
    d = blocker([])
    with Patch(time=ft, **world(w)), Quiet() as out:
        d._rebind()
        before = sorted(d.socks)
        d.fleet.consoles = [dict(PS4)]                                   # a console found and saved
        w.update(con="10.250.0.87")
        ft.t += 20
        d._rebind()
    ok("with no console saved the default route's address is answered on; once a console is saved, a socket off every "
       "console's network is let go", (before, sorted(d.socks)) == (["10.8.0.2"], ["10.250.0.87"]),
       (before, sorted(d.socks)))
    ok("...which is not a change of this PC's address", d.moved is None and "changed from" not in out.text(),
       (d.moved, out.text()))

    # The consoles are given the cable; the PS4's DNS names the default route's Wi-Fi address; the Wi-Fi goes.
    w = {"con": "10.250.0.89", "lan": "10.250.0.87", "local": ["10.250.0.87", "10.250.0.89"]}
    d = blocker([PS4])
    with Patch(time=ft, **world(w)), Quiet():
        d._rebind()
        d._answer(d.socks["10.250.0.87"], q, ("10.250.0.91", 5353), "10.250.0.87")
        ft.t += 60
        w.update(lan="10.250.0.89", local=["10.250.0.89"])
        d._rebind()
        second = (dict(d.moved or {}), d.moved_warning(names))
    ok("a console using the second address, the one that went away, is named too",
       (second[0].get("from"), second[0].get("users")) == ("10.250.0.87", ["10.250.0.91"]) and bool(second[1]), second)

    # A Wi-Fi that drops and comes back with the same address.
    w = {"con": "10.250.0.87", "lan": "10.250.0.87", "local": ["10.250.0.87"]}
    d = blocker([PS4])
    with Patch(time=ft, **world(w)), Quiet() as out:
        d._rebind()
        d._answer(d.socks["10.250.0.87"], q, ("10.250.0.91", 5353), "10.250.0.87")
        ft.t += 20
        w.update(con="", lan="127.0.0.1", local=[])
        d._rebind()
        gap = sorted(d.socks)
        ft.t += 20
        w.update(con="10.250.0.87", lan="10.250.0.87", local=["10.250.0.87"])
        d._rebind()
    ok("a Wi-Fi that drops and comes back at the same address: answered on again, nothing moved, nothing said",
       (gap, sorted(d.socks), d.moved, "changed from" in out.text()) == ([], ["10.250.0.87"], None, False),
       (gap, sorted(d.socks), d.moved, out.text()))

    # Two changes before the PS4's DNS is set again: it is still named, with the address to set now.
    w = {"con": "10.250.0.89", "lan": "10.250.0.89", "local": ["10.250.0.89"]}
    d = blocker([PS4])
    with Patch(time=ft, **world(w)), Quiet():
        d._rebind()
        d._answer(d.socks["10.250.0.89"], q, ("10.250.0.91", 5353), "10.250.0.89")
        ft.t += 60
        w.update(con="10.250.0.87", lan="10.250.0.87", local=["10.250.0.87"])
        d._rebind()
        ft.t += 60
        w.update(con="10.250.0.86", lan="10.250.0.86", local=["10.250.0.86"])     # a new lease
        d._rebind()
        twice = d.moved_warning(names)
    ok("two changes before the PS4's DNS is set again: still named, with the address to set now",
       bool(twice) and "PS4 (10.250.0.91)" in twice[0] and "10.250.0.86" in twice[2], twice)

    d = blocker([PS4], psn={"listen_ip": "0.0.0.0"})
    with Patch(time=ft, **world({"con": "10.250.0.87", "lan": "10.250.0.87", "local": ["10.250.0.87"]})), Quiet() as out:
        d._rebind()
        ft.t += 20
        d._rebind()
    ok("a listen_ip that is not a private address is said - in its status, and once in pms.log - and not used",
       "listen_ip 0.0.0.0" in str(d.status().get("error")) and out.text().count("listen_ip 0.0.0.0") == 1
       and not d.socks, (d.status().get("error"), out.text()))


def t_dns_run():
    """The blocker's own thread, on this PC's loopback address at a port the system picks: a real socket and a real
    question; nothing is forwarded anywhere (a stand-in), and the thread is stopped at the end."""
    d = S.DnsBlocker({"psn_block": {}}, fleet=types.SimpleNamespace(consoles=[]))
    d.wanted = lambda: ["127.0.0.1"]

    def bind_lo(ip):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.bind(("127.0.0.1", 0))
        s.settimeout(1.0)
        return s
    d._bind = bind_lo
    d._forward = lambda data: data[:2] + b"\x81\x80" + data[4:]

    def ask(port, name):
        c = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        c.settimeout(3.0)
        try:
            c.sendto(dns_query(name), ("127.0.0.1", port))
            return c.recvfrom(4096)[0]
        except (OSError, ValueError):
            return b""
        finally:
            c.close()
    with Quiet():
        d.start()
        for _ in range(50):
            if d.socks:
                break
            time.sleep(0.1)
        s = d.socks.get("127.0.0.1")
        port = s.getsockname()[1] if s else 0
        sony = ask(port, "gs2.ww.prod.dl.playstation.net") if port else b""
        other = ask(port, "example.invalid") if port else b""
        d.stop()
        d.join(5)
    ok("the blocker's own thread takes its address and answers a Sony name there with NXDOMAIN",
       len(sony) > 3 and sony[3] & 0x0F == 3 and d.blocked_count == 1, (port, sony[:4]))
    ok("...and any other name with what the resolver it forwards to said", len(other) > 3 and other[3] & 0x0F == 0
       and d.passed_count == 1, other[:4])
    ok("...and stops when asked, its socket closed", not d.is_alive() and not d.socks, (d.is_alive(), d.socks))


def t_dns_retry():
    ft = FakeTime()
    calls = []
    fail = {"10.250.0.89": OSError("[WinError 10048] only one usage of each socket address")}

    def bind(ip):
        calls.append(ip)
        if ip in fail:
            raise fail[ip]
        return FakeSock(ip)
    d = blocker([PS4], bind=bind)
    with Patch(time=ft, companion_ip_for=lambda ip: "10.250.0.89", lan_ip=lambda: "10.250.0.87",
               local_ips=lambda: ["10.250.0.87", "10.250.0.89"]), Quiet() as out:
        d._rebind()
        one = (sorted(d.socks), d.bound, "10048" in d.error)
        api = get(server(dns=d), "/api/psn-block")
        ft.t += 20
        d._rebind()
        n20 = calls.count("10.250.0.89")
        ft.t += 11
        d._rebind()
        n31 = calls.count("10.250.0.89")
        said = out.text().count("could not listen on 10.250.0.89:53")
        del fail["10.250.0.89"]
        ft.t += 31
        d._rebind()
        two = (sorted(d.socks), d.bound, d.error, d.moved)
        api2 = get(server(dns=d), "/api/psn-block")
    ok("an address that cannot be taken stops none of the others", one == (["10.250.0.87"], "10.250.0.87", True), one)
    ok("/api/psn-block keeps naming the address it named while that one is answered on - a console may use it",
       (api2 or {}).get("set_console_dns_to") == "10.250.0.87"
       and (api2 or {}).get("listening_on_all") == ["10.250.0.89", "10.250.0.87"], api2)
    ok("...it is not tried again before %d s, and is tried again after" % S.DnsBlocker.RETRY_S, (n20, n31) == (1, 2),
       (n20, n31))
    ok("...and pms.log says it once, not at every try", said == 1, said)
    ok("once it can be taken it is, beside the other, and the error clears - no change of address is claimed",
       two == (["10.250.0.87", "10.250.0.89"], "10.250.0.87", "", None), two)
    ok("/api/psn-block names an address something answers on", (api or {}).get("set_console_dns_to") == "10.250.0.87",
       api)

    busy = blocker([PS4], bind=lambda ip: (_ for _ in ()).throw(OSError("[WinError 10048] busy")))
    with Patch(time=ft, companion_ip_for=lambda ip: "10.250.0.89", lan_ip=lambda: "10.250.0.89",
               local_ips=lambda: ["10.250.0.89"]), Quiet():
        busy._rebind()
        api = get(server(dns=busy), "/api/psn-block")
    ok("another copy of the app holds the port: the advice is still the address it holds",
       (api or {}).get("listening_on") is None and (api or {}).get("set_console_dns_to") == "10.250.0.89", api)

    late = blocker([PS4])
    ans = {"ip": "127.0.0.1"}
    with Patch(time=ft, companion_ip_for=lambda ip: ans["ip"], lan_ip=lambda: ans["ip"],
               local_ips=lambda: [ans["ip"]] if ans["ip"] != "127.0.0.1" else []), Quiet():
        late._rebind()
        before = (late.bound, sorted(late.socks))
        ans["ip"] = "10.250.0.87"
        ft.t += 20
        late._rebind()
    ok("started before the network had an address: nothing is taken, then the address once it has one",
       before == (None, []) and late.bound == "10.250.0.87", (before, late.bound))


# ---- the look for consoles --------------------------------------------------------------------------------------------
def t_sweep_bases():
    four = ["10.8.0.2", "172.20.80.1", "172.29.0.1", "192.168.1.20"]
    with Patch(lan_ip=lambda: "10.8.0.2", local_ips=lambda: list(four), _addr_rows=lambda: None):
        a = S.sweep_bases()
        b = S.sweep_bases(["192.168.1.50"])
        c = S.sweep_bases(["10.99.0.5"])
    ok("a VPN holding the route, WSL and Hyper-V: the house network is still among the three", a ==
       ["10.8.0", "192.168.1", "172.20.80"], a)
    ok("...and first once a console was saved there", b == ["192.168.1", "10.8.0", "172.20.80"], b)
    ok("...but a saved console's network this PC is not on is never looked through", c == a, c)
    tbl = rows(("10.8.0.2", VPN, 1), ("172.20.80.1", CABLE, 15), ("172.29.0.1", CABLE, 15), ("192.168.1.20", WIFI, 40))
    with Patch(lan_ip=lambda: "10.8.0.2", local_ips=lambda: list(four), _addr_rows=lambda: tbl):
        d = S.sweep_bases()
    ok("a tunnel's network (its adapter neither Ethernet nor Wi-Fi) is looked through last, even holding the default "
       "route - here not at all, past three", d == ["192.168.1", "172.20.80", "172.29.0"], d)


HOSTS = {"10.250.1.10": {"platform": "ps5", "console_id": "P5A"}, "10.250.2.20": {"platform": "ps4", "console_id": "P4B"}}


def look(cfg, bases, local=("10.250.1.5", "10.250.2.5"), table=None):
    """discover_ps5 over stand-in networks: `bases` (sweep_bases' answer), this PC's addresses `local` and its adapter
    table `table`; HOSTS are the consoles that answer. (found addresses, the networks looked through, prefer asked)."""
    asked = []

    def sweep_ports(hosts, ports, timeout):
        return dict((h, [8710]) for h in hosts if h in HOSTS)

    def ident(host, port=8710, timeout=1.6, out=None):
        i = HOSTS.get(host)
        if not i:
            return None
        if isinstance(out, dict):
            out.update(platform=i["platform"], version=S.VERSION, fw="", console_id=i["console_id"])
        return True

    def identify_hosts(opened, identify, entry):
        found = []
        for h in sorted(opened):
            e = entry(h, opened[h], identify(h, opened[h]), {})
            if e:
                found.append(e)
        return found

    def sweep_bases(prefer=()):
        asked.append(list(prefer))
        return list(bases)
    with Patch(PMS_TEST_MODE=False, sweep_bases=sweep_bases, local_ips=lambda: list(local), _addr_rows=lambda: table,
               lan_ip=lambda: "10.250.1.5", _sweep_ports=sweep_ports, _identifies_as_console=ident,
               _identify_hosts=identify_hosts, pldmgr_identity=lambda *a, **k: None), Quiet():
        found = S.discover_ps5(cfg)
    return sorted(f["ip"] for f in found), list(S._SWEEP_STATE["bases"]), asked


def t_look():
    p5 = {"id": "ps5", "ip": "10.250.1.10", "platform": "ps5", "console_id": "P5A"}
    p4 = {"id": "ps4", "ip": "10.250.2.20", "platform": "ps4", "console_id": "P4B"}
    got, swept, asked = look({"consoles": [p5, p4]}, ["10.250.1", "10.250.2"])
    ok("a PS5 on one network and a PS4 on another, both saved: both are found", got == ["10.250.1.10", "10.250.2.20"]
       and swept == ["10.250.1", "10.250.2"], (got, swept))
    ok("...and the look is told the saved consoles' addresses", asked == [["10.250.1.10", "10.250.2.20"]], asked)
    got, swept, _ = look({"consoles": [p5]}, ["10.250.1", "10.250.2"])
    ok("only the PS5 saved: the look stops where it answered", got == ["10.250.1.10"] and swept == ["10.250.1"],
       (got, swept))
    moved = dict(p4, ip="10.250.2.99")
    got, swept, _ = look({"consoles": [moved]}, ["10.250.2", "10.250.1"])
    ok("a saved PS4 found at a new address by its own id is accounted for - the look stops there",
       got == ["10.250.2.20"] and swept == ["10.250.2"], (got, swept))
    got, swept, asked = look({}, ["10.250.1", "10.250.2"])
    ok("a PC with no console saved stops at the first network with one, as before", swept == ["10.250.1"] and
       asked == [[]], (got, swept, asked))
    # A saved PS4 that moved to another of this PC's home networks: looked for there, found by its id, and the look
    # ends there.
    old4 = dict(p4, ip="10.250.1.12")
    got, swept, _ = look({"consoles": [p5, old4]}, ["10.250.1", "10.250.2", "10.250.3"],
                         local=("10.250.1.5", "10.250.2.5", "10.250.3.5"))
    ok("a saved PS4 that moved to another home network of this PC is looked for there, past the PS5's - and found",
       got == ["10.250.1.10", "10.250.2.20"] and swept == ["10.250.1", "10.250.2"], (got, swept))
    # A saved PS4 that is switched off, on the PS5's network: no virtual switch's or tunnel's network for it.
    off = {"id": "ps4", "ip": "10.250.1.12", "platform": "ps4", "console_id": "P4C"}      # answers nothing
    tbl = rows(("10.250.1.5", WIFI, 40), ("172.20.80.1", CABLE, 15), ("10.8.0.2", VPN, 1))
    tbl[1].update(name="vEthernet (WSL)", desc="Hyper-V Virtual Ethernet Adapter")
    got, swept, _ = look({"consoles": [p5, off]}, ["10.250.1", "172.20.80", "10.8.0"],
                         local=("10.250.1.5", "172.20.80.1", "10.8.0.2"), table=tbl)
    ok("a saved PS4 that is switched off sends the look through no virtual switch's or tunnel's network",
       got == ["10.250.1.10"] and swept == ["10.250.1"], (got, swept))
    tap = rows(("10.250.1.5", WIFI, 40), ("10.8.0.2", CABLE, 5))
    tap[1].update(name="Ethernet 3", desc="TAP-Windows Adapter V9")
    got, swept, _ = look({"consoles": [p5, off]}, ["10.250.1", "10.8.0"], local=("10.250.1.5", "10.8.0.2"), table=tap)
    ok("...nor a VPN's TAP adapter's network, which Windows lists as Ethernet", swept == ["10.250.1"], (got, swept))
    far = dict(off, ip="172.20.80.7")                                                    # saved there, long ago
    got, swept, _ = look({"consoles": [p5, far]}, ["10.250.1", "172.20.80"], local=("10.250.1.5", "172.20.80.1"),
                         table=tbl)
    ok("...but the network a saved console was saved on is looked through, whatever it is", swept ==
       ["10.250.1", "172.20.80"], (got, swept))


# ---- the connection check ---------------------------------------------------------------------------------------------
def t_told():
    S._REGISTER_STATE.clear()
    S._REGISTER_STATE["ps5"] = {"told": "10.250.0.89", "ok": True, "n": 3}
    srv = types.SimpleNamespace(fleet=types.SimpleNamespace(consoles=[{"id": "ps5", "ip": CON, "platform": "ps5"},
                                                                      dict(PS4)]))
    with Patch(_addr_rows=lambda: rows(("10.250.0.89", CABLE, 5), ("10.250.0.87", WIFI, 40)),
               local_ips=lambda: ["10.250.0.87", "10.250.0.89"],
               companion_ip_for=lambda ip: "10.250.0.87", lan_ip=lambda: "10.250.9.9"):
        said = S.consoles_told_said(srv)
        none = S.consoles_told_said(types.SimpleNamespace(fleet=types.SimpleNamespace(consoles=[])))
    # The PS4 was off through a move from the cable to Wi-Fi: its record still says the cable's address.
    S._REGISTER_STATE["ps4"] = {"told": "10.250.0.89", "ok": True, "n": 9}
    with Patch(_addr_rows=lambda: rows(("10.250.0.87", WIFI, 40)), local_ips=lambda: ["10.250.0.87"],
               companion_ip_for=lambda ip: "10.250.0.87", lan_ip=lambda: "10.250.0.87"):
        after = S.consoles_told_said(srv)
    S._REGISTER_STATE.clear()
    ok("the check says what each console is told, and over which link",
       "the PS5 (10.250.0.80) pulls from 10.250.0.89 over the cable" in said and
       "the PS4 (10.250.0.91) pulls from 10.250.0.87 over Wi-Fi" in said, said)
    ok("...and that there is no console to tell yet", none == "no console to tell yet", none)
    ok("a console that was off through a move is said to pull from this PC's address now, not one it no longer has",
       "the PS4 (10.250.0.91) pulls from 10.250.0.87 over Wi-Fi" in after and "10.250.0.89" not in after, after)


def t_diag():
    """diag_report with every outside question answered by a stand-in that fails at once."""
    real = S.netlane

    def no_net(*a, **k):
        raise real.NetError("dns", "a test asks no network")

    def no_url(*a, **k):
        raise OSError("a test asks no network")
    net = types.SimpleNamespace(NetError=real.NetError, host_of=real.host_of, open_url=no_net,
                                sentence=lambda kind, host: "%s cannot be reached" % host, net_report=lambda: {})
    pe = types.SimpleNamespace(_net_get=no_net, _gh_api_base=lambda: "https://example.invalid")
    ft = FakeTime()
    d = blocker([PS4])
    ans = {"ip": "10.250.0.89"}
    q = dns_query("gs2.ww.prod.dl.playstation.net")
    with Patch(time=ft, companion_ip_for=lambda ip: ans["ip"], lan_ip=lambda: ans["ip"],
               local_ips=lambda: [ans["ip"]]), Quiet():
        d._rebind()
        d._answer(d.socks["10.250.0.89"], q, ("10.250.0.91", 5353), "10.250.0.89")
        ft.t += 60
        ans["ip"] = "10.250.0.87"
        d._rebind()
    srv = server([PS4], dns=d)
    S._REGISTER_STATE.clear()
    with Patch(netlane=net, payload_engine=pe, urllib=types.SimpleNamespace(request=types.SimpleNamespace(urlopen=no_url)),
               firewall_state=lambda: {}, local_ips=lambda: ["10.250.0.87"], lan_ip=lambda: "10.250.9.9",
               companion_ip_for=lambda ip: "10.250.0.87", _addr_rows=lambda: rows(("10.250.0.87", WIFI, 40))), Quiet():
        doc = S.diag_report(srv, "", fresh=True)
    lines = dict((r["id"], r) for r in (doc or {}).get("lines") or [])
    pa = lines.get("pc-addresses") or {}
    dn = lines.get("pc-dns") or {}
    ok("the connection check's address line says what the console is told",
       "the PS4 (10.250.0.91) pulls from 10.250.0.87 over Wi-Fi" in str(pa.get("detail")), pa)
    ok("...and it warns of a console whose DNS still points at this PC's old address",
       dn.get("level") == "warn" and "PS4 (10.250.0.91)" in str(dn.get("text")) and "10.250.0.87" in str(dn.get("fix")),
       dn)


def run():
    for t in (t_road, t_sticky, t_table, t_table_parse, t_lan_ip, t_here, t_best_road, t_adopt_self, t_health,
              t_known_pcs, t_dns_wanted, t_dns_move, t_dns_dock, t_dns_more, t_dns_retry, t_dns_run, t_sweep_bases,
              t_look, t_told, t_diag):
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
        env = dict(os.environ, PMS_WIFI_ADDR_PERTURB=str(i))
        p = subprocess.run([sys.executable, os.path.abspath(__file__)], env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=900)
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
    try:
        rc = perturb() if "--perturb" in sys.argv else run()
    finally:
        shutil.rmtree(_CFG_DIR, ignore_errors=True)
    sys.exit(rc)
