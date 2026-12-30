# -*- coding: utf-8 -*-
"""The consoles of a house, the same on every PC of it (4.0.4 fix).

THE DEFECT THIS EXISTS FOR WAS MEASURED in a house with two PCs and two PS5s - one on 13.60, the other on 14.42. One
PC knew both, as "PS5" and "PS5 2". The other PC, running the very same build, knew ONE: the 14.42 one, as "PS5".
Its PS5 entry had been moved onto that console by the bug 4.0.2 fixed, and nothing since could add the other one - a PC
added another console of a kind it had only when that console answered at an entry's address or turned up while an
entry of its kind was looked for, and that PC's PS5 entry answered. So:

  * every PC tells the others the consoles it knows (federation_self's "consoles", in keys no console reads);
  * a PC adds a console another PC names only when that console answers at that address AS THAT CONSOLE, never on
    the other PC's word, and never one the person told it to forget;
  * the PC that met the consoles of a kind later takes the names and the order of the PC that met them first, so "PS5"
    is the same console on both - and nothing flips back and forth afterwards;
  * the tracker's own sweep adds a second console of a kind too, under the same guards;
  * a forget is written down, and an address the person gives an entry takes it off the list again.

No console, no PC and no network: every look is a stand-in, and a request none of them caught fails at once.

    python tools/test_peer_consoles.py
    python tools/test_peer_consoles.py --perturb     each perturbation below must turn a check red
"""
import io
import json
import os
import subprocess
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
_CFG_DIR = tempfile.mkdtemp(prefix="pms-peer-consoles-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
os.environ.setdefault("PMS_TEST_MODE", "1")
sys.path.insert(0, COMPANION)

# (perturbation, the text in companion/server.py, what it becomes) - each must turn at least one check red
PERTURB = [
    ("a peer's word is taken without the console's own answer",
     "if not (isinstance(h, dict) and str(h.get(\"console_id\") or \"\") == r[\"cid\"] and _plat_of(h) == plat):",
     "if not isinstance(h, dict):"),
    ("a forgotten console is added back from a peer",
     "if r[\"cid\"] in known or r[\"at\"] in held or _is_forgotten(cfg, r[\"cid\"], r[\"at\"], plat):",
     "if r[\"cid\"] in known or r[\"at\"] in held:"),
    ("the names are never put in step",
     "                   if theirs else None)",
     "                   if False else None)"),
    ("the peer pass adds beside an entry that could be that console",
     "            if mine_maybe[plat]:\n                continue",
     "            if False:\n                continue"),
    ("a tie keeps each PC's own names",
     "    if not earlier and not (peer_id and me_id and str(peer_id) < str(me_id)):",
     "    if not earlier:"),
    ("the fleet ids never follow",
     "             and not (news & others) and any(str(c.get(\"id\")) != want[id(c)] for c in mine))",
     "             and False)"),
    ("fleet ids move while something waits under them",
     "            rekey = not busy(olds | news)",
     "            rekey = True"),
    ("the box stays on the console its id had before",
     "                cfg[_key] = str(_own.get(\"ip\")).strip()",
     "                pass"),
    ("a pass whose settings were replaced meanwhile still saves",
     "            stale = live is not None and not live()",
     "            stale = False"),
    ("a record with no id is matched only by a console with none",
     "and (not cid or not x[\"cid\"]):",
     "and not cid:"),
    ("the PC that met them first takes the later PC's names",
     "        if pm > mm:\n            return None",
     "        if pm > mm and False:\n            return None"),
    ("two PCs that met them first: every one is followed in turn",
     "                moved = moved or got[1]\n                break",
     "                moved = moved or got[1]"),
    ("a name the person gave follows another PC's",
     "    if by == \"person\":\n        return False",
     "    if by == \"person\":\n        return True"),
    ("the sweep adds a second console while an entry of its kind is quiet",
     "if not hid or hid in peer_ids or not all(i in here and conf[i].get(\"console_id\") for i in mine):",
     "if not hid or hid in peer_ids:"),
    ("the sweep adds a console another PC knows, under its own name",
     "if not hid or hid in peer_ids or not all(",
     "if not hid or not all("),
    ("the sweep brings a forgotten console back",
     "        if _is_forgotten(cfg, hid, ip, p):\n            continue",
     "        if False:\n            continue"),
    ("a save that forgets a console writes nothing down",
     "            if fid not in a:\n                _forget_console(cfg, c)",
     "            if fid not in a:\n                pass"),
    ("a body may set the forgotten list",
     "    if \"consoles_forgotten\" in upd:\n        upd.pop(\"consoles_forgotten\")",
     "    if False:\n        upd.pop(\"consoles_forgotten\")"),
    ("the console list is not last in /api/federation",
     "            \"known_pcs\": _known_pc_addrs(srv),\n",
     "            \"consoles\": _consoles_for_peers(srv.cfg), \"known_pcs\": _known_pc_addrs(srv),\n"),
    ("a row spells a key a console searches for",
     "        out.append({\"cid\": cid, \"plat\": _plat_of(c), \"label\":",
     "        out.append({\"cid\": cid, \"platform\": _plat_of(c), \"plat\": _plat_of(c), \"label\":"),
]

_one = os.environ.get("PMS_PEER_PERTURB", "")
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
elif "--perturb" not in sys.argv:
    import server as S                                               # noqa: E402

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name, ("" if cond or detail == "" else "  - %s" % (detail,))))
    return bool(cond)


# ---- the house -------------------------------------------------------------------------------------------------------
# (made-up addresses: a test never names a console of a real network)
A_IP, B_IP, P4_IP, C_IP = "10.250.0.80", "10.250.0.102", "10.250.0.91", "10.250.0.120"
A, B, P4, C = "25301f11020487ef", "12d736d95e0a7c31", "d125ea52a73e6877", "c0ffee0000000003"
NET = {}                     # ip -> (platform, console id, firmware) of a console that answers now
ASKED = []                   # every address a look went to


def net(**hosts):
    NET.clear()
    NET.update(hosts)
    del ASKED[:]


def probe(ip, timeout=1.5):
    ASKED.append(ip)
    if ip not in NET:
        return None
    plat, cid, fw = NET[ip]
    d = {"ok": True, "on_console": True, "lan_ip": ip, "fw": fw}
    if plat == "ps4":
        d["platform"] = "ps4"
    if cid:
        d["console_id"] = cid
    return d


def discover(cfg):
    return [{"ip": ip, "ports": [8710], "confirmed": True, "platform": NET[ip][0]} for ip in sorted(NET)]


def _no_network(url, *a, **k):
    raise OSError("test_peer_consoles: no network (%s)" % (getattr(url, "full_url", url),))


SAVES = []


def rig():
    S.urllib.request.urlopen = _no_network
    S.console_probe = probe
    S.discover_ps5 = discover
    S.save_config = lambda *a, **k: SAVES.append(1) or True
    S._PEER_CON_TRIED.clear()
    del SAVES[:]


def casita():
    """The second PC as it was measured: one PS5 entry, the 14.42 one, called "PS5" - older than "met"."""
    return {"ftp": {"port": 2121}, "ps5_ip": B_IP, "ps4_ip": P4_IP,
            "consoles": [{"id": "ps5", "name": "PS5", "ip": B_IP, "platform": "ps5", "console_id": B, "fw": "14.42",
                          "ftp_port": 2121},
                         {"id": "ps4", "name": "PS4", "ip": P4_IP, "platform": "ps4", "console_id": P4,
                          "ftp_port": 2121}]}


def laptop():
    """This laptop: both PS5s and the PS4, all met before "met" existed."""
    return {"ftp": {"port": 2121}, "ps5_ip": A_IP, "ps4_ip": P4_IP,
            "consoles": [{"id": "ps5", "name": "PS5", "ip": A_IP, "platform": "ps5", "console_id": A, "fw": "13.60"},
                         {"id": "ps5-1", "name": "PS5 2", "ip": B_IP, "platform": "ps5", "console_id": B,
                          "added_by": "tracker", "fw": "14.42"},
                         {"id": "ps4", "name": "PS4", "ip": P4_IP, "platform": "ps4", "console_id": P4}]}


def peer(cfg, pid="06173f23d8c25b6e", name="ASUS-LAP", online=True):
    """Another PC as the peer registry holds it: its /api/federation document's console rows."""
    return {"id": pid, "name": name, "online": online, "consoles": S._consoles_for_peers(cfg)}


def fleet_view(cfg):
    return [(c.get("id"), c.get("name"), c.get("ip"), c.get("console_id")) for c in cfg["consoles"]]


class FakeFleet(object):
    def __init__(self):
        self.reloads = 0

    def reload(self):
        self.reloads += 1


def learn(cfg, peers, now=1000000.0, fleet=None, **kw):
    return S.learn_peer_consoles(cfg, fleet, peers, log=lambda m: None, probe=probe, now=now, **kw)


# ======================================================================================================================
def t_rows():
    print("what a PC tells the others")
    rows = S._consoles_for_peers(laptop())
    ok("one row per console that knows its id, in this PC's order",
       [r["cid"] for r in rows] == [A, B, P4], rows)
    ok("...with its kind, name, address, firmware and when this PC met it",
       rows[0] == {"cid": A, "plat": "ps5", "label": "PS5", "at": A_IP, "fw": "13.60", "met": 0, "own": False,
                   "fid": "ps5"}, rows[0])
    cfg = laptop()
    cfg["consoles"].append({"id": "ps5-2", "name": "PS5 3", "ip": "10.250.0.130", "platform": "ps5"})
    ok("an entry that knows no console id is not told", len(S._consoles_for_peers(cfg)) == 3)
    cfg["consoles"][0]["named_by"] = "person"
    ok("a name the person gave says so", S._consoles_for_peers(cfg)[0]["own"] is True)
    # THE KEYS A CONSOLE SEARCHES FOR: server.c merge_pc_library reads this same document with string searches that can
    # run past the end of a game (json_str_after(obj, "format"), "version", "kind", "file", ...)
    read_by_console = {"name", "version", "file", "install_key", "kind", "lan_ip", "format", "icon_url", "platform",
                       "thumb_url", "title_id", "bytes", "count", "games", "known_pcs", "size", "port", "items",
                       "update_only"}
    keys = set()
    for r in rows:
        keys |= set(r)
    ok("a row spells no key a console reads in this document", not (keys & read_by_console), sorted(keys & read_by_console))


def t_federation():
    print("/api/federation")
    cfg = laptop()
    cfg.update(companion={"port": 8710}, device={"id": "06173f23d8c25b6e", "name": "ASUS-LAP"})
    srv = types.SimpleNamespace(cfg=cfg, library=types.SimpleNamespace(games=[]), peers=None, fleet=None)
    keep = {}
    for k, v in (("_first_bridge", lambda s: None), ("_library_counts", lambda s: {"total": 0}),
                 ("_library_capacity", lambda s: {}), ("_library_drives", lambda s: []),
                 ("lan_ip", lambda *a, **k: "10.250.0.89")):
        keep[k] = getattr(S, k)
        setattr(S, k, v)
    try:
        doc = S.federation_self(srv)
    finally:
        for k, v in keep.items():
            setattr(S, k, v)
    ok("the console list is in the document", [r["cid"] for r in doc.get("consoles") or []] == [A, B, P4])
    ok("...and it is the last key, after known_pcs", list(doc)[-1] == "consoles", list(doc)[-3:])
    text = json.dumps(doc)
    first_name = text.split('"name": "', 1)[1].split('"', 1)[0]
    ok("a console's first \"name\" in the document is still this PC's", first_name == "ASUS-LAP", first_name)


def t_casita():
    print("the measured case: the second PC learns the 13.60 PS5")
    rig()
    net(**{A_IP: ("ps5", A, "13.60"), B_IP: ("ps5", B, "14.42")})
    cfg, fl = casita(), FakeFleet()
    said = learn(cfg, [peer(laptop())], fleet=fl)
    ok("the PS5 the laptop knows is added - and both PS5s have the laptop's names AND fleet ids, in its order",
       fleet_view(cfg) == [("ps5", "PS5", A_IP, A), ("ps5-1", "PS5 2", B_IP, B), ("ps4", "PS4", P4_IP, P4)],
       fleet_view(cfg))
    e = cfg["consoles"][0]
    ok("...with its own firmware, from its own answer", e.get("fw") == "13.60", e)
    ok("...and when this PC met it", e.get("met") == 1000000, e.get("met"))
    ok("the PS5 box follows the entry that has the id \"ps5\" now (reconcile would move it back otherwise)",
       cfg["ps5_ip"] == A_IP, cfg["ps5_ip"])
    _r = S.reconcile_consoles(json.loads(json.dumps(cfg)))
    _c2 = json.loads(json.dumps(cfg))
    S.reconcile_consoles(_c2)
    ok("...and a save's reconcile leaves every console where it is", fleet_view(_c2) == fleet_view(cfg), fleet_view(_c2))
    ok("it was asked at the address the laptop gave, and nothing else was asked", ASKED == [A_IP], ASKED)
    ok("what changed is said: where the console was heard of, the new name and the new id",
       any("ASUS-LAP knows a PS5 at %s" % A_IP in m for m in said) and
       any("is called PS5 2 now, as on ASUS-LAP" in m for m in said) and
       any("is ps5-1 on this PC too, as on ASUS-LAP" in m for m in said), said)
    ok("...the added console's line names the name it ends with, and says nothing of a name it had for a moment",
       any(m.startswith("ASUS-LAP knows a PS5 at %s" % A_IP) and m.endswith("added as PS5") for m in said) and
       not any(("%s is called" % A_IP) in m or ("at %s is called" % A_IP) in m for m in said), said)
    ok("saved once, the fleet reloaded once", len(SAVES) == 1 and fl.reloads == 1, (len(SAVES), fl.reloads))
    del SAVES[:]
    del ASKED[:]
    again = learn(cfg, [peer(laptop())], now=1000045.0)
    ok("the next pass changes nothing and asks nothing", again == [] and not SAVES and ASKED == [], (again, ASKED))
    lap = laptop()
    back = learn(lap, [peer(cfg, pid="ba232bd9f1476e0c", name="Casita")], now=1000090.0)
    ok("...and the laptop, told the second PC's list, changes nothing either",
       back == [] and fleet_view(lap) == fleet_view(laptop()), (back, fleet_view(lap)))


def t_refusals():
    print("what is never added")
    rig()
    net(**{B_IP: ("ps5", B, "14.42")})                     # the 13.60 PS5 does not answer
    cfg = casita()
    said = learn(cfg, [peer(laptop())])
    ok("a console that does not answer is not added - and nothing is renamed", said == [] and
       fleet_view(cfg) == fleet_view(casita()), (said, fleet_view(cfg)))
    del ASKED[:]
    learn(cfg, [peer(laptop())], now=1000000.0 + 10)
    ok("...and it is not asked again at once", ASKED == [], ASKED)
    learn(cfg, [peer(laptop())], now=1000000.0 + S.PEER_CON_RETRY_S + 1)
    ok("...but after PEER_CON_RETRY_S it is", ASKED == [A_IP], ASKED)

    rig()
    net(**{A_IP: ("ps5", C, "13.60"), B_IP: ("ps5", B, "14.42")})   # another console at that address
    cfg = casita()
    ok("a console that answers there with another id is not the one the laptop named",
       learn(cfg, [peer(laptop())]) == [] and len(cfg["consoles"]) == 2, fleet_view(cfg))
    rig()
    net(**{A_IP: ("ps4", A, ""), B_IP: ("ps5", B, "14.42")})
    cfg = casita()
    ok("...nor one that answers as another kind of console",
       learn(cfg, [peer(laptop())]) == [] and len(cfg["consoles"]) == 2, fleet_view(cfg))

    rig()
    net(**{A_IP: ("ps5", A, "13.60"), B_IP: ("ps5", B, "14.42")})
    cfg = casita()
    cfg["consoles_forgotten"] = [{"cid": A, "ip": A_IP, "plat": "ps5", "at": 5}]
    ok("a console the person had this PC forget is not added back, nor asked",
       learn(cfg, [peer(laptop())]) == [] and ASKED == [] and len(cfg["consoles"]) == 2, (ASKED, fleet_view(cfg)))

    rig()
    net(**{A_IP: ("ps5", A, "13.60"), B_IP: ("ps5", B, "14.42")})
    cfg = casita()
    cfg["consoles"][0]["ip"] = A_IP                         # an entry here holds that address (the tracker's business)
    ok("an address an entry here holds is the tracker's, not this pass's",
       learn(cfg, [peer(laptop())]) == [] and ASKED == [], ASKED)

    rig()
    net(**{A_IP: ("ps5", A, "13.60"), B_IP: ("ps5", B, "14.42")})
    cfg = casita()
    ok("a PC that does not answer now is not listened to",
       learn(cfg, [peer(laptop(), online=False)]) == [] and ASKED == [], ASKED)
    p_old = peer(laptop())
    p_old.pop("consoles")
    ok("...nor one older than 4.0.4, which says nothing about its consoles", learn(cfg, [p_old]) == [] and ASKED == [])
    bad = peer(laptop())
    bad["consoles"] = [{"cid": "x", "plat": "ps5", "label": "PS5", "at": A_IP},
                       {"cid": A, "plat": "ps5", "label": "PS5", "at": "8.8.8.8"},
                       {"cid": A, "plat": "ps5", "label": "PS5", "at": "not an address"}, "row", None]
    ok("rows with no real id, an address off this network or no address at all are dropped unasked",
       learn(cfg, [bad]) == [] and ASKED == [], ASKED)


def t_names():
    print("names")
    rig()
    net(**{A_IP: ("ps5", A, "13.60"), B_IP: ("ps5", B, "14.42")})
    cfg = casita()
    cfg["consoles"][0].update(name="Living room", named_by="person")
    learn(cfg, [peer(laptop())])
    ok("a name the person gave stays; the new console takes the laptop's name (and both the laptop's ids)",
       fleet_view(cfg)[:2] == [("ps5", "PS5", A_IP, A), ("ps5-1", "Living room", B_IP, B)], fleet_view(cfg))
    rig()
    cfg = casita()
    cfg["consoles"][0]["name"] = "Den"                      # typed into config.json before named_by existed
    learn(cfg, [peer(laptop())])
    ok("...and so does a name this app never gives, from before named_by",
       [c["name"] for c in cfg["consoles"]][:2] == ["PS5", "Den"], fleet_view(cfg))
    rig()
    cfg = casita()
    cfg["consoles"][0].update(name="PS5 2", named_by="person")
    learn(cfg, [peer(laptop())])
    names = [c["name"] for c in cfg["consoles"]]
    ok("no two entries ever share a name", len(set(names)) == len(names) and "PS5 2" in names, names)

    rig()                                                   # the edge: this PC met the 13.60 PS5 on its own, later
    cfg = casita()
    cfg["consoles"].insert(1, {"id": "ps5-1", "name": "PS5 2", "ip": A_IP, "platform": "ps5", "console_id": A,
                               "added_by": "tracker", "met": 999000})
    learn(cfg, [peer(laptop())])
    ok("the same consoles, the laptop met one earlier: its names, ids and order are taken",
       fleet_view(cfg) == [("ps5", "PS5", A_IP, A), ("ps5-1", "PS5 2", B_IP, B), ("ps4", "PS4", P4_IP, P4)],
       fleet_view(cfg))
    rig()
    lap = laptop()
    other = laptop()
    other["consoles"][0]["met"] = 999000
    other["consoles"][0]["name"], other["consoles"][1]["name"] = "PS5 2", "PS5"
    ok("...never the other way round: the PC that met them first keeps its names",
       learn(lap, [peer(other, pid="aaaa", name="LATE-PC")]) == [] and fleet_view(lap) == fleet_view(laptop()),
       fleet_view(lap))
    rig()
    lap = laptop()
    other = laptop()
    other["consoles"][0]["name"], other["consoles"][1]["name"] = "PS5 2", "PS5"
    ok("...and two PCs that met them at the same time keep their own", learn(lap, [peer(other)]) == [])
    rig()                                                   # each PC met one of them first: neither names them for both
    lap = laptop()
    lap["consoles"][1]["met"] = 999000                      # this PC met the 14.42 one later...
    other = laptop()
    other["consoles"][0]["met"] = 999500                    # ...the other PC met the 13.60 one later
    other["consoles"][0]["name"], other["consoles"][1]["name"] = "PS5 2", "PS5"
    ok("...and where each PC met one of them first, each keeps its own names",
       learn(lap, [peer(other, pid="aaaa", name="MIXED-PC")]) == [] and
       [c["name"] for c in lap["consoles"]] == ["PS5", "PS5 2", "PS4"], fleet_view(lap))

    rig()                                                   # two PCs met them first, each with names of its own
    one, two = laptop(), laptop()
    two["consoles"][0]["name"], two["consoles"][1]["name"] = "PS5 2", "PS5"
    cfg = casita()
    cfg["consoles"].insert(1, {"id": "ps5-1", "name": "PS5 2", "ip": A_IP, "platform": "ps5", "console_id": A,
                               "met": 999000})
    peers = [peer(two, pid="bbbb", name="TWO"), peer(one, pid="aaaa", name="ONE")]
    learn(cfg, peers)
    first = fleet_view(cfg)
    learn(cfg, peers, now=1000045.0)
    learn(cfg, peers, now=1000090.0)
    ok("of two PCs that met them first, the first by id is followed - and the names stay put pass after pass",
       first == fleet_view(cfg) and [c["name"] for c in cfg["consoles"]][:2] == ["PS5", "PS5 2"], (first, fleet_view(cfg)))

    rig()
    cfg = casita()
    cfg["consoles"].insert(1, {"id": "ps5-1", "name": "PS5 3", "ip": "10.250.0.130", "platform": "ps5"})
    net(**{A_IP: ("ps5", A, "13.60")})
    learn(cfg, [peer(laptop())])
    ok("with an entry of that kind that knows no id, the names are left alone",
       [c["name"] for c in cfg["consoles"] if c.get("console_id") == B] == ["PS5"], fleet_view(cfg))


def t_tie_and_guards():
    print("the house as it was at 07:40: each PC calls the other's PS5 \"PS5\" - a tie")
    rig()
    net(**{A_IP: ("ps5", A, "13.60"), B_IP: ("ps5", B, "14.42")})
    cas = casita()
    cas["device"] = {"id": "ba232bd9f1476e0c", "name": "Casita"}
    cas["consoles"].insert(1, {"id": "ps5-1", "name": "PS5 2", "ip": A_IP, "platform": "ps5", "console_id": A,
                               "fw": "13.60", "added_by": "person"})
    lap = laptop()
    lap["device"] = {"id": "06173f23d8c25b6e", "name": "ASUS-LAP"}
    cas_rows, lap_rows = peer(cas, pid="ba232bd9f1476e0c", name="Casita"), peer(lap)
    said = learn(cas, [lap_rows])
    ok("in a tie the PC with the higher device id takes the other's names, ids and order",
       fleet_view(cas) == [("ps5", "PS5", A_IP, A), ("ps5-1", "PS5 2", B_IP, B), ("ps4", "PS4", P4_IP, P4)]
       and cas["ps5_ip"] == A_IP, (fleet_view(cas), cas["ps5_ip"], said))
    lap2 = laptop()
    lap2["device"] = {"id": "06173f23d8c25b6e", "name": "ASUS-LAP"}
    ok("...and the lower one never takes the higher one's", learn(lap2, [cas_rows]) == [] and
       fleet_view(lap2) == fleet_view(laptop()), fleet_view(lap2))
    ok("...and once they agree, nothing changes on either", learn(cas, [lap_rows], now=1000045.0) == [] and
       learn(lap2, [peer(cas, pid="ba232bd9f1476e0c", name="Casita")], now=1000090.0) == [])

    rig()                                                   # something waits under a fleet id: names follow, ids do not
    cas = casita()
    cas["device"] = {"id": "ba232bd9f1476e0c", "name": "Casita"}
    cas["consoles"].insert(1, {"id": "ps5-1", "name": "PS5 2", "ip": A_IP, "platform": "ps5", "console_id": A,
                               "added_by": "person"})
    srv = types.SimpleNamespace(queue=types.SimpleNamespace(lock=S.threading.Lock(),
                                                            tasks={"t1": {"console": "ps5", "state": "queued"}}))
    fl = FakeFleet()
    fl.server = srv
    learn(cas, [lap_rows], fleet=fl)
    ok("with a job queued under one of them the names follow but no fleet id moves",
       fleet_view(cas)[:2] == [("ps5-1", "PS5", A_IP, A), ("ps5", "PS5 2", B_IP, B)] and cas["ps5_ip"] == B_IP,
       (fleet_view(cas), cas["ps5_ip"]))
    srv.queue.tasks["t1"]["state"] = "done"
    learn(cas, [lap_rows], fleet=fl, now=1000045.0)
    ok("...and when it is over they do", fleet_view(cas)[:2] == [("ps5", "PS5", A_IP, A), ("ps5-1", "PS5 2", B_IP, B)],
       fleet_view(cas))

    rig()                                                   # the names follow a PC that sleeps now, from what it said last
    cas = casita()
    cas["consoles"].insert(1, {"id": "ps5-1", "name": "PS5 2", "ip": A_IP, "platform": "ps5", "console_id": A,
                               "met": 999000})
    learn(cas, [peer(laptop(), online=False)])
    ok("a PC that sleeps still names them (what it said last); nothing is added from it",
       [c["name"] for c in cas["consoles"]][:2] == ["PS5", "PS5 2"] and cas["consoles"][0]["console_id"] == A
       and ASKED == [], (fleet_view(cas), ASKED))

    print("never a second entry for one console")
    rig()                                                   # the PS4 re-created its id: the other PC follows it there
    old_ps4 = {"ftp": {"port": 2121}, "ps5_ip": A_IP, "ps4_ip": P4_IP,
               "consoles": [{"id": "ps5", "name": "PS5", "ip": A_IP, "platform": "ps5", "console_id": A},
                            {"id": "ps4", "name": "PS4", "ip": P4_IP, "platform": "ps4", "console_id": P4}]}
    moved4 = json.loads(json.dumps(old_ps4))
    moved4["consoles"][1].update(ip="10.250.0.92", console_id="fade000000000004")
    net(**{A_IP: ("ps5", A, "13.60"), "10.250.0.92": ("ps4", "fade000000000004", "")})
    learn(old_ps4, [peer(moved4)])
    ok("a PS4 whose id file was made again is not added beside this PC's quiet PS4 (the tracker follows it)",
       [c["id"] for c in old_ps4["consoles"]] == ["ps5", "ps4"], fleet_view(old_ps4))
    learn(old_ps4, [peer(moved4)], quiet={"ps4"}, now=1000050.0)
    ok("...nor when the tracker loop says that PS4 is quiet", [c["id"] for c in old_ps4["consoles"]] == ["ps5", "ps4"])
    rig()
    net(**{A_IP: ("ps5", A, "13.60"), B_IP: ("ps5", B, "14.42")})
    cfg = casita()
    cfg["consoles"][0].pop("console_id")                    # an entry that never learned its console's id
    learn(cfg, [peer(laptop())])
    ok("...nor beside an entry of that kind that knows no id", len(cfg["consoles"]) == 2 and ASKED == [], fleet_view(cfg))

    print("forget, by address")
    rig()
    net(**{A_IP: ("ps5", A, "13.60"), B_IP: ("ps5", B, "14.42")})
    cfg = casita()
    cfg["consoles_forgotten"] = [{"cid": "", "ip": A_IP, "plat": "ps5", "at": 5}]
    ok("a record written for an entry that knew no id still holds once that console names itself",
       learn(cfg, [peer(laptop())]) == [] and len(cfg["consoles"]) == 2, fleet_view(cfg))
    ok("...while a console with ANOTHER id at that address is another console",
       S._is_forgotten({"consoles_forgotten": [{"cid": C, "ip": A_IP, "plat": "ps5"}]}, A, A_IP, "ps5") is False)

    print("the order, and a pass whose settings were replaced")
    rig()
    net(**{A_IP: ("ps5", A, "13.60"), B_IP: ("ps5", B, "14.42")})
    cfg = casita()
    cfg["consoles"][0].pop("id")                            # written by hand, known by its place in the list
    learn(cfg, [peer(laptop())])
    ok("an entry with only the id its place gives it is never moved (its fleet id would go to another console)",
       cfg["consoles"][0].get("console_id") == B and dict(S._patch_fids(cfg)).get("ps5-0", {}).get("console_id") == B,
       fleet_view(cfg))
    rig()
    net(**{A_IP: ("ps5", A, "13.60"), B_IP: ("ps5", B, "14.42")})
    cfg = casita()
    S.learn_peer_consoles(cfg, None, [peer(laptop())], log=lambda m: None, probe=probe, now=1000000.0,
                          live=lambda: False)
    ok("a pass whose settings were saved meanwhile writes nothing", SAVES == [], SAVES)


def track(cfg, peers=None):
    return S.track_consoles(cfg, None, log=lambda m: None, scan=True, peers=peers)


def t_tracker():
    print("the tracker's own sweep")
    rig()
    net(**{B_IP: ("ps5", B, "14.42"), A_IP: ("ps5", A, "13.60")})      # the PS4 is off, so the sweep runs
    cfg = casita()
    said = track(cfg)
    ok("a second PS5 at an address of its own is added while the first answers",
       [(c["id"], c["ip"], c.get("console_id")) for c in cfg["consoles"]] ==
       [("ps5", B_IP, B), ("ps4", P4_IP, P4), ("ps5-1", A_IP, A)] and any("found another PS5" in m for m in said),
       (fleet_view(cfg), said))
    ok("...as \"PS5 2\", met now, by the tracker",
       cfg["consoles"][2]["name"] == "PS5 2" and cfg["consoles"][2].get("added_by") == "tracker"
       and cfg["consoles"][2].get("met", 0) > 0, cfg["consoles"][2])
    rig()
    net(**{B_IP: ("ps5", B, "14.42"), A_IP: ("ps5", A, "13.60")})
    cfg = casita()
    cfg["consoles_forgotten"] = [{"cid": A, "ip": A_IP, "plat": "ps5", "at": 5}]
    track(cfg)
    ok("...never one the person had this PC forget", len(cfg["consoles"]) == 2, fleet_view(cfg))
    rig()
    net(**{B_IP: ("ps5", B, "14.42"), A_IP: ("ps5", A, "13.60")})
    cfg = casita()
    track(cfg, peers=[peer(laptop())])
    ok("...nor one another PC of the house knows (learn_peer_consoles names it as that PC does)",
       len(cfg["consoles"]) == 2, fleet_view(cfg))
    rig()
    # A QUIET ENTRY OF THAT KIND THAT KNOWS NO ID could be either console: the tracker leaves its address alone ("could
    # be any of 2 consoles") - and this pass must not add both beside it. (A quiet entry that DOES know its id has the
    # consoles that name other ids added by 4.0.2's own rule - `further` - which is not this pass's.)
    net(**{A_IP: ("ps5", A, "13.60"), C_IP: ("ps5", C, "14.42")})
    cfg = casita()
    cfg["consoles"][0].pop("console_id")
    cfg["consoles"][0]["ip"] = "10.250.0.250"
    cfg["ps5_ip"] = "10.250.0.250"
    track(cfg)
    ok("...nor while an entry of that kind is quiet and could be either of them",
       [c["id"] for c in cfg["consoles"]] == ["ps5", "ps4"], fleet_view(cfg))
    rig()
    net(**{B_IP: ("ps5", B, "14.42"), A_IP: ("ps5", None, "")})
    cfg = casita()
    track(cfg)
    ok("...nor a shop that cannot name its console", len(cfg["consoles"]) == 2, fleet_view(cfg))
    rig()
    net(**{B_IP: ("ps5", None, ""), A_IP: ("ps5", A, "13.60")})        # the entry's console answers with no id
    cfg = casita()
    cfg["consoles"][0].pop("console_id")
    track(cfg)
    ok("...nor beside an entry of that kind whose console says no id (it may be the one at the other address)",
       not any(c.get("id") == "ps5-1" for c in cfg["consoles"]), fleet_view(cfg))

    rig()
    net(**{"10.250.0.86": ("ps4", P4, "")})
    cfg = {"ftp": {"port": 2121}, "ps5_ip": B_IP, "ps4_ip": "",
           "consoles": [{"id": "ps5", "name": "PS5", "ip": B_IP, "platform": "ps5", "console_id": B}],
           "consoles_forgotten": [{"cid": P4, "ip": P4_IP, "plat": "ps4", "at": 5}]}
    net(**{B_IP: ("ps5", B, "14.42"), "10.250.0.86": ("ps4", P4, "")})
    track(cfg)
    ok("the only PS4, forgotten, is not adopted again as \"a platform with no entry\"",
       [c["id"] for c in cfg["consoles"]] == ["ps5"], fleet_view(cfg))


def t_forget():
    print("forget and remember")
    cfg = laptop()
    before = [dict(c) for c in cfg["consoles"]]
    got = S.apply_consoles_patch(cfg, [{"id": "ps5-1", "forget": True}])
    S._note_forgotten(before, cfg)
    f = S.consoles_forgotten(cfg)
    ok("a card's forget writes the console down - its id, last address and kind",
       got.get("ok") and [(x["cid"], x["ip"], x["plat"]) for x in f] == [(B, B_IP, "ps5")], (got, f))
    before = [dict(c) for c in cfg["consoles"]]
    S.apply_consoles_patch(cfg, [{"add": True, "platform": "ps5", "ip": B_IP}])
    S._note_forgotten(before, cfg)
    ok("an address the person gives a new entry takes that console off the list", S.consoles_forgotten(cfg) == [],
       S.consoles_forgotten(cfg))
    ok("...and the entry is the person's, met now", cfg["consoles"][-1].get("added_by") == "person" and
       cfg["consoles"][-1].get("met", 0) > 0, cfg["consoles"][-1])

    cfg = laptop()
    before = [dict(c) for c in cfg["consoles"]]
    cfg["ps4_ip"] = ""                                       # the old PS4 box emptied with "forget": reconcile drops it
    S.reconcile_consoles(cfg)
    S._note_forgotten(before, cfg)
    ok("the old box's forget is written down too", [x["cid"] for x in S.consoles_forgotten(cfg)] == [P4],
       S.consoles_forgotten(cfg))
    before = [dict(c) for c in cfg["consoles"]]
    cfg["ps5_ip"] = "10.250.0.81"                            # an address typed by hand: not a forget
    S.reconcile_consoles(cfg)
    S._note_forgotten(before, cfg)
    ok("an address changed by hand forgets nothing", [x["cid"] for x in S.consoles_forgotten(cfg)] == [P4],
       S.consoles_forgotten(cfg))

    rig()
    net(**{A_IP: ("ps5", A, "13.60")})
    cfg = {"ftp": {"port": 2121}, "ps5_ip": A_IP, "consoles": [{"id": "ps5", "name": "PS5", "ip": A_IP,
                                                                  "platform": "ps5", "added_by": "person"}],
           "consoles_forgotten": [{"cid": A, "ip": "10.250.0.7", "plat": "ps5", "at": 5}]}
    S.track_consoles(cfg, None, log=lambda m: None, scan=False)
    ok("an entry the person added that learns a forgotten console's id takes it off the list",
       S.consoles_forgotten(cfg) == [] and cfg["consoles"][0].get("console_id") == A, cfg)
    cfg = {"ftp": {"port": 2121}, "ps5_ip": A_IP, "consoles": [{"id": "ps5", "name": "PS5", "ip": A_IP,
                                                                  "platform": "ps5"}],
           "consoles_forgotten": [{"cid": A, "ip": "10.250.0.7", "plat": "ps5", "at": 5}]}
    S.track_consoles(cfg, None, log=lambda m: None, scan=False)
    ok("...an entry the app made itself (a find at start-up) does not", len(S.consoles_forgotten(cfg)) == 1, cfg)

    upd, bad, ignored = S.config_update({"consoles_forgotten": [], "language": "en"})
    ok("a save's body cannot set the list", bad is None and "consoles_forgotten" not in upd and
       "consoles_forgotten" in ignored, (upd, ignored))
    cfg = laptop()
    S.apply_consoles_patch(cfg, [{"id": "ps5-1", "name": "Friend"}])
    ok("a name typed on a card is the person's", cfg["consoles"][1].get("named_by") == "person", cfg["consoles"][1])
    cfg = {"consoles": []}
    for i in range(S.CONSOLES_FORGOTTEN_MAX + 5):
        S._forget_console(cfg, {"console_id": "%016x" % i, "ip": "10.250.1.%d" % (i % 250 + 1)})
    ok("the list keeps the newest CONSOLES_FORGOTTEN_MAX", len(S.consoles_forgotten(cfg)) == S.CONSOLES_FORGOTTEN_MAX
       and S.consoles_forgotten(cfg)[-1]["cid"] == "%016x" % (S.CONSOLES_FORGOTTEN_MAX + 4))


def t_route():
    """POST /api/config, the real handler: a card's forget reaches consoles_forgotten."""
    print("the save route")
    rig()

    class NoWorkQueue(S.Queue):
        def _grow_workers(self, n):
            self._workers = n

    cfg = laptop()
    cfg.update(queue={"max_parallel": 1}, companion={"port": 8710, "host": "0.0.0.0"}, console={"shop_port": 8710},
               library={}, device={"id": "peer-consoles-test", "name": "PEER-TEST"})
    srv = types.SimpleNamespace()
    srv.cfg = cfg
    srv.fleet = S.Fleet(cfg)
    srv.queue = NoWorkQueue(srv.fleet, {}, cfg)
    srv.library = types.SimpleNamespace(file_registry={}, file_sizes={}, games=[], gen=0, last_scan_ms=0, cfg=cfg,
                                        is_empty=True, scan=lambda *a, **k: None)
    srv.engine = types.SimpleNamespace(sources=[], resolve=lambda fn: (None, None, None), set_sources=lambda s: None)
    srv.peers = None
    srv.queue.server = srv
    srv.fleet.server = srv
    body = json.dumps({"consoles_patch": [{"id": "ps5-1", "forget": True}]}).encode("utf-8")
    h = S._DetachedHandler(srv)
    h.path, h.client_address = "/api/config", ("127.0.0.1", 0)
    h.headers = {"Content-Length": str(len(body)), "Content-Type": "application/json"}
    h.rfile = io.BytesIO(body)
    r = h._do_POST()
    doc = r[0] if isinstance(r, tuple) else r
    ok("the save answers ok", isinstance(doc, dict) and doc.get("ok") is True, doc)
    ok("...the entry is gone and its console is written down",
       [c["id"] for c in srv.cfg["consoles"]] == ["ps5", "ps4"] and
       [x["cid"] for x in S.consoles_forgotten(srv.cfg)] == [B], (srv.cfg.get("consoles"), srv.cfg.get("consoles_forgotten")))


def run():
    for t in (t_rows, t_federation, t_casita, t_refusals, t_names, t_tie_and_guards, t_tracker, t_forget, t_route):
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
    """Each perturbation of server.py must turn at least one check red - else that check cannot fail."""
    missed = []
    for i, (lab, _old, _new) in enumerate(PERTURB):
        env = dict(os.environ, PMS_PEER_PERTURB=str(i))
        p = subprocess.run([sys.executable, os.path.abspath(__file__)], env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=300)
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
