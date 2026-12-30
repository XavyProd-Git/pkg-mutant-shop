# -*- coding: utf-8 -*-
"""One PC, one entry - wherever it moves (4.0.4).

THE DEFECT THIS EXISTS FOR WAS MEASURED in a house with two PCs and two PS5s. A laptop was moved from its cable to
Wi-Fi while the app ran: its address changed, the app took the new one by itself and announced it - and both PS5s then
listed the laptop TWICE: under its name at the old address, where nothing answered any more but which still read
"online", and nameless at the new one. A console kept its PCs by address alone. The old entry never aged out either:
the other PC still listed that address among the PCs it knew (with "online": false), the PS5's peer-of-peer discovery
took it from there on every library merge, and dialled it once a minute on its accept loop. The other PC had the laptop
offline until its next five-minute sweep. So:

  * a PC's announcement (/api/register-pc) names its device id, and the name its federation document gives;
  * a console keeps ONE entry per machine: the entry at the announced address takes the id, any other entry with that
    id is retired at once, and an address another machine had starts empty - on the PS5 and on the PS4;
  * the PS5's peer-of-peer discovery takes no row that says "online": false, none naming a machine it already holds at
    another address, and no address it has just retired;
  * (Wi-Fi) a peer's row goes through the one door, asked about in the lock section that keeps it: the entry it
    makes holds the row's id, so that PC's own announcement from elsewhere retires it; it never ends a back-off, and
    keeps fresh a PC the console could not reach only a minute after a first failed dial, twice that after each one
    more, ten minutes at most; an old entry, or one the console could not reach, keeps no machine out; and a retired
    address keeps nothing of the machine that left it, not even what was written into it after the move;
  * a PC finds a peer that moved through the consoles' own lists (/api/pcs) on its keepalive beat, not at the next
    sweep.

No console and no network: the C is the real functions lifted from both servers and compiled in WSL; the Python runs
against stand-ins, and a request none of them expected fails the check. Every address is made up.

    python tools/test_moved_pc.py
    python tools/test_moved_pc.py --perturb     each perturbation below must turn a check red
"""
import io
import os
import subprocess
import sys
import tempfile
import threading
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
PS5_C = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
PS4_C = os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")
SHARED = os.path.join(ROOT, "shared")
_CFG_DIR = tempfile.mkdtemp(prefix="pms-moved-pc-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
os.environ.setdefault("PMS_TEST_MODE", "1")
sys.path.insert(0, COMPANION)
sys.path.insert(0, HERE)
from ps4_sync_cheat_core import defn, region   # noqa: E402
for _st in (sys.stdout, sys.stderr):                 # a name in the details is any language
    try:
        _st.reconfigure(errors="backslashreplace")
    except Exception:                                 # noqa: BLE001
        pass

# (perturbation, which file, the text in it, what it becomes) - each must turn at least one check red
PERTURB = [
    ("the PS5 never retires the old entry", "ps5",
     "            g_pcs[i].last_ms = PC_RETIRED_MS;\n", ""),
    ("the PS5 carries no name or counts to the new entry", "ps5",
     "            if (!e->name[0] && g_pcs[i].name[0]) snprintf(e->name, sizeof(e->name), \"%s\", g_pcs[i].name);\n"
     "            if (!e->count && !e->bytes) { e->count = g_pcs[i].count; e->bytes = g_pcs[i].bytes; }\n", ""),
    ("an address another machine had keeps that machine's name (PS5)", "ps5",
     "            e->name[0] = 0;\n            e->ver[0] = 0;\n", ""),
    ("the PS5 takes a row that says online:false", "ps5",
     "kport > 0 && kon && strcmp(kip, ip) != 0 &&", "kport > 0 && strcmp(kip, ip) != 0 &&"),
    ("the PS5 takes the old address of a machine it holds elsewhere", "ps5",
     "} else if (id && id[0] && !strcmp(g_pcs[i].id, id) && now - g_pcs[i].last_ms <= PC_STALE_MS &&",
     "} else if (0 &&"),
    ("the PS5 takes back an address it just retired", "ps5",
     "            if (g_pcs[i].last_ms == PC_RETIRED_MS) return 0;\n", ""),
    ("the PS5 names no machine from an announcement", "ps5",
     "            pc_set_identity(ipb, port, idb, nmb);\n", ""),
    ("the PS5 keeps an id with a quote in it", "ps5",
     "           id[strspn(id, \"0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_\")] == 0;",
     "           1;"),
    ("the PS5 keeps a name's control bytes", "ps5",
     "if ((unsigned char)*c < 0x20 || *c == 0x7f) *c = ' ';", "if ((unsigned char)*c < 0x20 || *c == 0x7f) (void)0;"),
    ("the PS5's merge takes a peer's row as the PC's own announcement", "ps5",
     "pc_register(kip, kport, kid);", "pc_register(kip, kport, NULL);"),
    ("the PS5's merge reads \"online\" past the row", "ps5",
     "if (op && op < q) {", "if (op) {"),
    # 4.0.4, Wi-Fi: a peer's row, through the one door
    ("the PS5 asks about a peer's row outside the lock section that keeps it", "ps5",
     "    pthread_mutex_lock(&g_pcs_lock);\n    if (row_id && !pc_adopt_ok(ip, row_id, now)) {\n"
     "        pthread_mutex_unlock(&g_pcs_lock);\n        return 0;\n    }\n",
     "    if (row_id && !pc_adopt_ok(ip, row_id, now)) return 0;\n    pthread_mutex_lock(&g_pcs_lock);\n"),
    ("an entry taken from a peer's row holds no id", "ps5",
     "        if (pc_id_ok(row_id)) snprintf(g_pcs[slot].id, sizeof(g_pcs[slot].id), \"%s\", row_id);\n", ""),
    ("a peer's row ends a back-off and keeps fresh a PC this console could not reach", "ps5",
     "    } else if (!g_pcs[slot].fail_ms || now - g_pcs[slot].fail_ms >= pc_row_wait(g_pcs[slot].dial_fails)) {\n",
     "    } else if (1) {\n        g_pcs[slot].fail_ms = 0;\n"),
    ("a peer's row never keeps a PC fresh again", "ps5",
     "    } else if (!g_pcs[slot].fail_ms || now - g_pcs[slot].fail_ms >= pc_row_wait(g_pcs[slot].dial_fails)) {\n",
     "    } else if (!g_pcs[slot].fail_ms) {\n"),
    ("a peer's row leaves a PC out for ten minutes after one failed dial", "ps5",
     "now - g_pcs[slot].fail_ms >= pc_row_wait(g_pcs[slot].dial_fails)) {",
     "now - g_pcs[slot].fail_ms >= PC_STALE_MS) {"),
    ("the wait after a failed dial does not grow with the failures in a row", "ps5",
     "    for (int i = 1; i < fails && w < PC_STALE_MS; i++) w *= 2;\n", ""),
    ("the wait after a failed dial has no ceiling", "ps5",
     "    return w < PC_STALE_MS ? w : PC_STALE_MS;", "    return w;"),
    ("a retired entry handed to the next PC on its address keeps what was written into it", "ps5",
     "    int handed = strcmp(g_pcs[slot].ip, ip) != 0 || g_pcs[slot].last_ms == PC_RETIRED_MS;",
     "    int handed = strcmp(g_pcs[slot].ip, ip) != 0;"),
    ("an address another machine had keeps that machine's dial record", "ps5",
     "            e->dial_fails = 0;\n            e->dial_ms = 0;\n", ""),
    ("an old entry holding a machine's id keeps it out for good", "ps5",
     "now - g_pcs[i].last_ms <= PC_STALE_MS &&", ""),
    ("an entry this console could not reach keeps its machine out of a new address", "ps5",
     "                   !(g_pcs[i].fail_ms && g_pcs[i].fail_ms >= g_pcs[i].last_ms)) {", "                   1) {"),
    ("a retired address keeps the old machine's name, version and counts", "ps5",
     "            g_pcs[i].name[0] = 0;\n            g_pcs[i].ver[0] = 0;\n            g_pcs[i].count = 0;\n"
     "            g_pcs[i].bytes = 0;\n", ""),
    ("the PC's own announcement no longer ends a back-off", "ps5",
     "        g_pcs[slot].fail_ms = 0;\n    } else if (handed) {", "    } else if (handed) {"),
    ("the PS4 never retires the old entry", "ps4",
     "            g_pcs[i].last_ms = PC_RETIRED_MS;\n", ""),
    ("the PS4 carries no name to the new entry", "ps4",
     "            if (!e->name[0] && g_pcs[i].name[0]) snprintf(e->name, sizeof(e->name), \"%s\", g_pcs[i].name);\n",
     ""),
    ("the PS4's announcement names no machine", "ps4",
     "                pc_set_identity(ip, pn, idb);\n", ""),
    ("a PC's announcement names no id", "py",
     "quote(my_name), quote(my_id[:23])),", "quote(my_name), \"\"),"),
    ("a PC's announcement names its host name, not the name it shows", "py",
     "                my_name = str((cfg.get(\"federation\", {}) or {}).get(\"name\") or _dev.get(\"name\")\n"
     "                              or socket.gethostname())\n",
     "                my_name = socket.gethostname()\n"),
    ("known_pcs rows carry no id", "py",
     ",\n                        \"id\": str(p.get(\"id\") or \"\")})", "})"),
    ("a moved peer is not looked for in the consoles' lists", "py",
     "                    if self.adopt_due():\n"
     "                        self.adopt_from_consoles(getattr(srv, \"fleet\", None))\n", ""),
    ("a lost peer waits for the five-minute pass", "py",
     "        return self.lost_lately(now) or now - int(self.adopted_at or 0) >= self.ADOPT_EVERY_MS",
     "        return now - int(self.adopted_at or 0) >= self.ADOPT_EVERY_MS"),
    ("a PC gone for hours is looked for every 20 s", "py",
     "now - int(p.get(\"last_seen\") or 0) < self.LOST_LATELY_MS", "now - int(p.get(\"last_seen\") or 0) < 10 ** 15"),
    ("a peer that answers is looked for too", "py",
     "        return any(not p.get(\"online\") and now", "        return any(now"),
    ("a long name is cut inside a character", "py",
     "            while len(my_name.encode(\"utf-8\")) > 60:\n                my_name = my_name[:-1]\n", ""),
    ("addresses this PC already knows are asked again", "py",
     "        with self.lock:\n            known = {p.get(\"lan_ip\") for p in self.peers.values() if p.get(\"lan_ip\")}\n",
     "        known = set()\n"),
    ("this PC's own address is asked who it is", "py",
     " or ip in mine or ip in known:", " or ip in known:"),
    ("a console that is not up is asked", "py",
     "                if b is not None and not b.up():\n                    continue\n            except Exception:\n"
     "                pass\n            doc = get(",
     "                pass\n            except Exception:\n                pass\n            doc = get("),
    ("the PS4's url rows are not read", "py",
     "                if not ip and row.get(\"url\"):           # the PS4 lists \"url\" instead\n",
     "                if False:\n"),
    ("an answer that is this PC itself is merged", "py",
     "got.get(\"id\") != me:\n                    got[\"lan_ip\"]", "got.get(\"id\") != \"\":\n                    got[\"lan_ip\"]"),
    ("the test mode asks the network when no stand-in is given", "py",
     "        if fleet is None or (PMS_TEST_MODE and get is None):", "        if fleet is None:"),
]

_SRC = {"py": os.path.join(COMPANION, "server.py"), "ps5": PS5_C, "ps4": PS4_C}
_TEXT = {k: io.open(p, encoding="utf-8", errors="replace").read() for k, p in _SRC.items()}
_one = os.environ.get("PMS_MOVED_PERTURB", "")
if _one and "--perturb" not in sys.argv:
    _lab, _which, _old, _new = PERTURB[int(_one)]
    if _TEXT[_which].count(_old) != 1:
        raise SystemExit("PERTURB-MISS: the text occurs %d times in %s, not once"
                         % (_TEXT[_which].count(_old), os.path.basename(_SRC[_which])))
    _TEXT[_which] = _TEXT[_which].replace(_old, _new)
if "--perturb" not in sys.argv:
    S = types.ModuleType("server")
    S.__file__ = _SRC["py"]
    sys.modules["server"] = S
    exec(compile(_TEXT["py"], S.__file__, "exec"), S.__dict__)

RESULTS = []


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name, ("" if cond or detail == "" else "  - %s" % (detail,))))
    return bool(cond)


# ---- the PS5's PC table, compiled from server.c ------------------------------------------------------------------------
LAP = "a1b2c3d4e5f60718"          # the laptop's device id (made up)

PRELUDE5 = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <pthread.h>
#include <time.h>
#include <arpa/inet.h>
static long long g_now = 5000000LL;            /* the console's clock, moved by the driver */
static void ilog(const char *fmt, ...) { (void)fmt; }
static char g_pc_url[128];
'''

AFTER_REGION5 = r'''
static long long now_ms_local(void) { return g_now; }
/* this console is 10.250.0.80; every other address is another machine (the address rule has suites of its own) */
static int pc_addr_ok(const char *ip, int port) { return ip && ip[0] && strcmp(ip, "10.250.0.80") != 0 && port > 0; }
'''

DRIVER5 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) fails++; printf("  [%s] %s\n", c ? "PASS" : "FAIL", what); }
static int fresh(pcpeer_t t[PC_MAX]) {
    pc_table_fresh(t, PC_STALE_MS);
    int n = 0;
    for (int i = 0; i < PC_MAX; i++) if (t[i].ip[0]) n++;
    return n;
}
static const pcpeer_t *at(const pcpeer_t t[PC_MAX], const char *ip) {
    for (int i = 0; i < PC_MAX; i++) if (t[i].ip[0] && !strcmp(t[i].ip, ip)) return &t[i];
    return NULL;
}
static int slot_of(const char *ip) {
    for (int i = 0; i < PC_MAX; i++) if (!strcmp(g_pcs[i].ip, ip)) return i;
    return -1;
}
#define LAP "@LAP@"
#define ME "10.250.0.80"
#define RP "/api/register-pc?"

int main(void) {
    pcpeer_t t[PC_MAX];
    const pcpeer_t *e;
    int n, s;
    /* 1. the laptop on its cable, named, its games counted by a merge; the other PC on an older build (no id) */
    pc_announce(RP "ip=10.250.0.89&port=8710&ver=4.0.4&version=4.0.4&name=LAPTOP&id=" LAP, ME);
    s = slot_of("10.250.0.89");
    if (s >= 0) { g_pcs[s].count = 52; g_pcs[s].bytes = 123456; }
    pc_announce(RP "ip=10.250.0.79&port=8710&ver=4.0.3", ME);
    n = fresh(t);
    e = at(t, "10.250.0.89");
    ok(n == 2 && e && !strcmp(e->name, "LAPTOP") && !strcmp(e->id, LAP) && !strcmp(e->ver, "4.0.4"),
       "PS5: an announcement names its machine and the name its PC shows");

    /* 2. the cable comes out: Wi-Fi, a new address, the same machine - no name in this announcement */
    g_now += 8000;
    pc_announce(RP "ip=10.250.0.87&port=8710&ver=4.0.4&id=" LAP, ME);
    n = fresh(t);
    e = at(t, "10.250.0.87");
    ok(n == 2 && e && !at(t, "10.250.0.89"),
       "PS5: a PC that moved is ONE entry at once - its old address is gone now, not in ten minutes");
    ok(e && !strcmp(e->name, "LAPTOP") && e->count == 52 && e->bytes == 123456 && !strcmp(e->id, LAP),
       "PS5: ...and it keeps its name and counts there before any library merge");
    ok(at(t, "10.250.0.79") != NULL, "PS5: ...and the PC that names no id is untouched");

    /* 3. the other PC still lists the old address among the PCs it knows - a row of its list, through the one door */
    ok(!pc_register("10.250.0.89", 8710, ""), "PS5: an address just retired is not taken back from a peer's list");
    ok(!pc_register("10.250.0.89", 8710, LAP), "PS5: nor a row naming the moved machine at its old address");
    ok(!pc_register("10.250.0.88", 8710, LAP),
       "PS5: nor a row naming that machine at an address this console never had for it - its own word says where it is");
    n = fresh(t);
    ok(n == 2 && !at(t, "10.250.0.89") && !at(t, "10.250.0.88"), "PS5: ...and a row refused makes no entry");
    ok(pc_adopt_ok("10.250.0.55", "", g_now) && pc_adopt_ok("10.250.0.87", LAP, g_now),
       "PS5: a PC a peer can reach may still be taken on, and the moved one at its new address too");

    /* 4. the cable goes back in: the first address again */
    g_now += 8000;
    pc_announce(RP "ip=10.250.0.89&port=8710&ver=4.0.4&name=LAPTOP&id=" LAP, ME);
    n = fresh(t);
    ok(n == 2 && at(t, "10.250.0.89") && !at(t, "10.250.0.87"),
       "PS5: back on its first address it is one entry there, and the Wi-Fi one is retired");

    /* 5. a new lease: another machine on an address the laptop had */
    g_now += 8000;
    s = slot_of("10.250.0.89");
    if (s >= 0) { g_pcs[s].dial_fails = 3; g_pcs[s].dial_ms = 2500; }   /* the laptop's merges went badly */
    pc_announce(RP "ip=10.250.0.89&port=8710&ver=4.0.2&name=DESK&id=ffff000011112222", ME);
    n = fresh(t);
    e = at(t, "10.250.0.89");
    ok(e && !strcmp(e->id, "ffff000011112222") && !strcmp(e->name, "DESK") && !strcmp(e->ver, "4.0.2") &&
       e->count == 0 && e->bytes == 0,
       "PS5: an address another machine had starts empty for the new one - its own name and version, no counts");
    ok(e && e->dial_fails == 0 && e->dial_ms == 0,
       "PS5: ...and no record of the old one's merges - it is not dialled last for another machine's failures");

    /* 6. ids this console does not keep */
    g_now += 8000;
    pc_announce(RP "ip=10.250.0.60&port=8710&ver=4.0.4&name=Q&id=ab%22cd", ME);
    pc_announce(RP "ip=10.250.0.61&port=8710&ver=4.0.4&name=R&id=0123456789012345678901234", ME);
    n = fresh(t);
    ok(at(t, "10.250.0.60") && !at(t, "10.250.0.60")->id[0] && at(t, "10.250.0.61") && !at(t, "10.250.0.61")->id[0],
       "PS5: an id with a quote in it, or one too long, is not kept - the PC is, as one that names no id");

    /* 7. a name's control bytes */
    pc_announce(RP "ip=10.250.0.62&port=8710&ver=4.0.4&name=A%0AB&id=abcdef0123456789", ME);
    n = fresh(t);
    e = at(t, "10.250.0.62");
    ok(e && !strcmp(e->name, "A B"), "PS5: a name keeps no control byte");

    /* 8. a full table: the retired entry goes to a new PC first, and no live one is dropped */
    g_now += 8000;
    pc_announce(RP "ip=10.250.0.63&port=8710&ver=4.0.4", ME);
    pc_announce(RP "ip=10.250.0.64&port=8710&ver=4.0.4", ME);
    int r87 = slot_of("10.250.0.87");
    pc_announce(RP "ip=10.250.0.65&port=8710&ver=4.0.4&name=NEW&id=0000111122223333", ME);
    n = fresh(t);
    ok(r87 >= 0 && slot_of("10.250.0.65") == r87 && n == 8 && at(t, "10.250.0.89") && at(t, "10.250.0.79"),
       "PS5: a full table hands the retired entry to a new PC first, and drops no live one");

    /* ==== Wi-Fi (4.0.4): what a peer's row may and may not do, on an empty table ==== */
    memset(g_pcs, 0, sizeof(g_pcs));
    g_now += 3600000LL;

    /* 9. a PC known here only through a peer's list moves */
    ok(pc_register("10.250.0.70", 8710, "beef000000000001") == 1 && (s = slot_of("10.250.0.70")) >= 0 &&
       !strcmp(g_pcs[s].id, "beef000000000001"),
       "PS5: a PC taken from a peer's list holds the id that row names");
    g_now += 8000;
    pc_announce(RP "ip=10.250.0.71&port=8710&ver=4.0.4&name=MOVER&id=beef000000000001", ME);
    n = fresh(t);
    ok(n == 1 && at(t, "10.250.0.71") && !at(t, "10.250.0.70"),
       "PS5: ...so its own announcement from a new address retires that entry at once - not one machine twice for ten minutes");
    ok(pc_register("10.250.0.90", 8710, "ab\"cd") == 1 && (s = slot_of("10.250.0.90")) >= 0 && !g_pcs[s].id[0],
       "PS5: a row's id with a quote in it is not kept - the PC is, as one that names no id");

    /* 10. a peer's row for a PC this console could not reach */
    ok(pc_register("10.250.0.72", 8710, "") == 1, "PS5: a PC a peer names is taken on");
    s = slot_of("10.250.0.72");
    g_now += 1000;
    pc_dial_note("10.250.0.72", 8710, -1, 3000);              /* the merge could not reach it */
    long long failed_at = g_now, l72 = s >= 0 ? g_pcs[s].last_ms : 0;
    g_now += 20000;
    ok(pc_register("10.250.0.72", 8710, "") == 1 && s >= 0 && g_pcs[s].last_ms == l72 && g_pcs[s].fail_ms == failed_at,
       "PS5: a peer's row for a PC this console could not reach neither ends its back-off nor keeps it fresh");
    g_now += 30000;
    pc_register("10.250.0.72", 8710, "");
    ok(s >= 0 && g_now - g_pcs[s].last_ms > PC_DIAL_STALE_MS,
       "PS5: ...so it ages out of the merge's dial set by itself, whatever the peer keeps saying");
    g_now = failed_at + PC_FAIL_BACKOFF_MS - 1000;
    pc_register("10.250.0.72", 8710, "");
    long long early1 = s >= 0 ? g_pcs[s].last_ms : 0;
    g_now = failed_at + PC_FAIL_BACKOFF_MS;
    ok(early1 == l72 && pc_register("10.250.0.72", 8710, "") == 1 && s >= 0 && g_pcs[s].last_ms == g_now,
       "PS5: ...and a peer's row keeps it fresh again a minute after a first failed dial - a lost SYN costs a PC known "
       "only through its peers a minute of its games, not ten");
    pc_dial_note("10.250.0.72", 8710, -1, 3000);              /* a second failure in a row */
    failed_at = g_now;
    long long l2 = s >= 0 ? g_pcs[s].last_ms : 0;
    g_now = failed_at + 2 * PC_FAIL_BACKOFF_MS - 1000;
    pc_register("10.250.0.72", 8710, "");
    long long early2 = s >= 0 ? g_pcs[s].last_ms : 0;
    g_now = failed_at + 2 * PC_FAIL_BACKOFF_MS;
    pc_register("10.250.0.72", 8710, "");
    ok(early2 == l2 && s >= 0 && g_pcs[s].last_ms == g_now, "PS5: ...two minutes after a second one in a row");
    for (int k = 0; k < 8; k++) pc_dial_note("10.250.0.72", 8710, -1, 3000);   /* one that keeps failing */
    failed_at = g_now;
    long long l3 = s >= 0 ? g_pcs[s].last_ms : 0;
    g_now = failed_at + PC_STALE_MS - 1000;
    pc_register("10.250.0.72", 8710, "");
    long long early3 = s >= 0 ? g_pcs[s].last_ms : 0;
    g_now = failed_at + PC_STALE_MS;
    pc_register("10.250.0.72", 8710, "");
    ok(early3 == l3 && s >= 0 && g_pcs[s].last_ms == g_now,
       "PS5: ...and ten minutes at most for a PC that keeps failing - one behind a wall the other PC is not behind is "
       "dialled once in ten minutes, not at every rebuild");
    pc_dial_note("10.250.0.72", 8710, -1, 3000);
    g_now += 1000;
    pc_announce(RP "ip=10.250.0.72&port=8710&ver=4.0.4", ME);
    ok(s >= 0 && g_pcs[s].fail_ms == 0 && g_pcs[s].last_ms == g_now,
       "PS5: ...while the PC's own announcement still ends the back-off at once - only its own word says it is up");

    /* 11. an entry holding a machine's id that is old, or that this console failed to reach */
    pc_announce(RP "ip=10.250.0.73&port=8710&ver=4.0.4&id=cafe000000000002", ME);
    g_now += PC_STALE_MS + 1000;
    ok(pc_register("10.250.0.74", 8710, "cafe000000000002") == 1,
       "PS5: an entry older than PC_STALE_MS that holds a machine's id does not keep that machine out for good");
    pc_announce(RP "ip=10.250.0.75&port=8710&ver=4.0.4&id=dead000000000003", ME);
    g_now += 1000;
    pc_dial_note("10.250.0.75", 8710, -1, 3000);
    ok(pc_register("10.250.0.76", 8710, "dead000000000003") == 1,
       "PS5: nor does one this console has failed to reach since it was last heard - a PC that moved while only its "
       "peers named it here");
    pc_announce(RP "ip=10.250.0.77&port=8710&ver=4.0.4&id=f00d000000000004", ME);
    g_now += 1000;
    ok(!pc_register("10.250.0.78", 8710, "f00d000000000004"),
       "PS5: ...while one heard from and not failed keeps a row naming its machine elsewhere out");

    /* 12. retirement leaves nothing of the machine at the address it left */
    memset(g_pcs, 0, sizeof(g_pcs));
    g_now += 8000;
    pc_announce(RP "ip=10.250.0.79&port=8710&ver=4.0.3&name=OLDBOX&id=0101010101010101", ME);
    s = slot_of("10.250.0.79");
    if (s >= 0) { g_pcs[s].count = 9; g_pcs[s].bytes = 999; }
    g_now += 8000;
    pc_announce(RP "ip=10.250.0.81&port=8710&ver=4.0.3&id=0101010101010101", ME);
    ok(s >= 0 && g_pcs[s].last_ms == PC_RETIRED_MS && !strcmp(g_pcs[s].ip, "10.250.0.79") && !g_pcs[s].name[0] &&
       !g_pcs[s].ver[0] && g_pcs[s].count == 0 && g_pcs[s].bytes == 0,
       "PS5: a retired entry keeps its address and the mark, and nothing else of the machine that left");
    /* what is written into it afterwards: a merge or a release ask that was talking to the old machine when it moved */
    if (s >= 0) {
        snprintf(g_pcs[s].name, sizeof(g_pcs[s].name), "OLDBOX");
        g_pcs[s].count = 9; g_pcs[s].bytes = 999; g_pcs[s].up_fail_ms = g_now; g_pcs[s].dial_fails = 2;
    }
    g_now += 8000;
    pc_announce(RP "ip=10.250.0.79&port=8710&ver=4.0.1", ME);   /* the next PC on that address names no id */
    n = fresh(t);
    e = at(t, "10.250.0.79");
    ok(e && !e->name[0] && e->count == 0 && e->bytes == 0 && !strcmp(e->ver, "4.0.1") && !e->up_fail_ms &&
       !e->dial_fails && at(t, "10.250.0.81") && !strcmp(at(t, "10.250.0.81")->name, "OLDBOX"),
       "PS5: ...so the next PC on that address shows nothing of the old one - not even what was written into the "
       "retired entry after it moved - while the old one keeps its name where it went");

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

# ---- the PS4's, compiled from server_ps4.c ------------------------------------------------------------------------------
PRELUDE4 = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
static long long g_now = 5000000LL;
'''

AFTER_REGION4 = r'''
static long long now_ms(void) { return g_now; }
static int pc_addr_ok(const char *ip, int port) { return ip && ip[0] && strcmp(ip, "10.250.0.91") != 0 && port > 0; }
#define FRESH_MS (10 * 60 * 1000LL)
'''

DRIVER4 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) fails++; printf("  [%s] %s\n", c ? "PASS" : "FAIL", what); }
static int fresh(pcpeer_t t[PC_MAX]) {
    pc_table_fresh(t, FRESH_MS);
    int n = 0;
    for (int i = 0; i < PC_MAX; i++) if (t[i].ip[0]) n++;
    return n;
}
static const pcpeer_t *at(const pcpeer_t t[PC_MAX], const char *ip) {
    for (int i = 0; i < PC_MAX; i++) if (t[i].ip[0] && !strcmp(t[i].ip, ip)) return &t[i];
    return NULL;
}
static int slot_of(const char *ip) {
    for (int i = 0; i < PC_MAX; i++) if (!strcmp(g_pcs[i].ip, ip)) return i;
    return -1;
}
static void announce(const char *ip, const char *name, const char *ver, const char *id) {
    pc_register(ip, 8710, name, ver);
    if (id) pc_set_identity(ip, 8710, id);
}
#define LAP "@LAP@"

int main(void) {
    pcpeer_t t[PC_MAX];
    const pcpeer_t *e;
    int n;
    announce("10.250.0.89", "LAPTOP", "4.0.4", LAP);
    announce("10.250.0.79", "OTHER", "4.0.3", NULL);
    n = fresh(t);
    ok(n == 2 && at(t, "10.250.0.89") && !strcmp(at(t, "10.250.0.89")->id, LAP), "PS4: an announcement names its machine");
    g_now += 8000;
    announce("10.250.0.87", "", "4.0.4", LAP);
    n = fresh(t);
    e = at(t, "10.250.0.87");
    ok(n == 2 && e && !at(t, "10.250.0.89"), "PS4: a PC that moved is ONE entry at once");
    ok(e && !strcmp(e->name, "LAPTOP"), "PS4: ...and keeps its name there");
    g_now += 8000;
    announce("10.250.0.89", "LAPTOP", "4.0.4", LAP);
    n = fresh(t);
    ok(n == 2 && at(t, "10.250.0.89") && !at(t, "10.250.0.87"), "PS4: back on its first address it is one entry there");
    g_now += 8000;
    for (int k = 60; k < 66; k++) {
        char ip[24];
        snprintf(ip, sizeof(ip), "10.250.0.%d", k);
        if (k < 65) announce(ip, "X", "4.0.4", NULL);
    }
    int r87 = slot_of("10.250.0.87");
    announce("10.250.0.65", "NEW", "4.0.4", "0000111122223333");
    n = fresh(t);
    ok(r87 >= 0 && slot_of("10.250.0.65") == r87 && at(t, "10.250.0.89") && at(t, "10.250.0.79"),
       "PS4: a full table hands the retired entry to a new PC first, and drops no live one");
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def lift(text, regions, funcs):
    lines = text.split("\n")
    parts = []
    for first, last in regions:
        t = region(lines, first, last)
        if t is None:
            return None, "region %r not found" % first
        parts.append(t)
    body = []
    for fn in funcs:
        t = defn(lines, fn)
        if t is None:
            return None, "%s not found" % fn
        body.append(t)
    return parts, body


def run_c(name, text):
    work = tempfile.mkdtemp(prefix="pms-moved-pc-c-")
    src = os.path.join(work, name + ".c")
    io.open(src, "w", encoding="utf-8", newline="\n").write(text)
    exe = "/tmp/pms-moved-%s-%d" % (name, os.getpid())
    cmd = ('cc -O1 -w -pthread -I "%s" -o %s "%s" && %s; rc=$?; rm -f %s; exit $rc'
           % (wsl_path(SHARED), exe, wsl_path(src), exe, exe))
    try:
        r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True, timeout=600)
    except Exception as e:                           # noqa: BLE001
        return 99, "WSL could not run the program: %r" % (e,)
    return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()


def run_program(label, out):
    rc, text = out
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("[PASS]") or s.startswith("[FAIL]"):
            ok(s[7:].strip(), s.startswith("[PASS]"))
    ok("%s: the program built and ran to its end" % label, rc in (0, 1) and "check(s)" in text,
       text[-600:] if rc not in (0, 1) or "check(s)" not in text else "")


def t_ps5():
    got = lift(_TEXT["ps5"],
               (("#define PC_MAX 8", "static pthread_mutex_t g_pcs_lock"),
                ("#define PC_STALE_MS", "#define PEER_MERGE_BUDGET_MS")),
               ("hexval", "qparam_raw", "qparam", "qparam_fit", "pc_self_heard", "pc_table_fresh", "pc_id_ok",
                "pc_adopt_ok", "pc_row_wait", "pc_register", "pc_set_version", "pc_set_identity", "pc_dial_note",
                "pc_announce"))
    if got[0] is None:
        ok("PS5: the PC table's functions are found in server.c", False, got[1])
        return
    regions, funcs = got
    text = PRELUDE5 + regions[0] + AFTER_REGION5 + regions[1] + "\n\n" + "\n\n".join(funcs) + DRIVER5.replace("@LAP@", LAP)
    run_program("PS5", run_c("ps5", text))
    # the library merge itself is too large to lift: what it must say, it says
    mg = defn(_TEXT["ps5"].split("\n"), "merge_pc_library") or ""
    ok("PS5: the merge's peer-of-peer discovery hands pc_register a row - its own id, and only one that does not say "
       "\"online\": false",
       "kport > 0 && kon && strcmp(kip, ip) != 0 &&" in mg and "pc_register(kip, kport, kid);" in mg and
       'json_str_after_lim(ko, q, "id", kid, sizeof(kid));' in mg and
       "if (op && op < q) {" in mg and 'if (!strncmp(op, "false", 5)) kon = 0;' in mg)
    # ...and pc_register asks about it in the one lock section that keeps it (the race is not one a single thread shows)
    rg = defn(_TEXT["ps5"].split("\n"), "pc_register") or ""
    ao = defn(_TEXT["ps5"].split("\n"), "pc_adopt_ok") or ""
    i_ok, i_lk = rg.find("if (!pc_addr_ok(ip, port)) return 0;"), rg.find("pthread_mutex_lock(&g_pcs_lock);")
    i_ad = rg.find("if (row_id && !pc_adopt_ok(ip, row_id, now)) {")
    ok("PS5: a peer's row is asked about inside the g_pcs_lock section that keeps it, after pc_addr_ok outside it",
       0 <= i_ok < i_lk < i_ad and rg.count("pthread_mutex_lock(") == 1 and ao and "pthread_mutex" not in ao)
    an = defn(_TEXT["ps5"].split("\n"), "pc_announce") or ""
    ok("PS5: an announcement names its machine before its version is written",
       0 <= an.find("pc_set_identity(ipb, port, idb, nmb);") < an.find("pc_set_version(ipb, port, vb);"))


def t_ps4():
    got = lift(_TEXT["ps4"], (("#define PC_MAX 8", "static pthread_mutex_t g_pcs_lock"),),
               ("pc_table_fresh", "pc_register", "pc_set_identity"))
    if got[0] is None:
        ok("PS4: the PC table's functions are found in server_ps4.c", False, got[1])
        return
    regions, funcs = got
    text = PRELUDE4 + regions[0] + AFTER_REGION4 + "\n\n" + "\n\n".join(funcs) + DRIVER4.replace("@LAP@", LAP)
    run_program("PS4", run_c("ps4", text))
    rt = _TEXT["ps4"].split('if (!strcmp(path, "/api/register-pc")) {', 1)
    rt = rt[1].split('if (!strcmp(path, "/api/companion")', 1)[0] if len(rt) == 2 else ""
    ok("PS4: /api/register-pc names the machine after keeping the PC, with an id of letters and digits only",
       0 <= rt.find("pc_register(ip, pn, name, ver);") < rt.find("pc_set_identity(ip, pn, idb);") and
       'qparam_fit(rawpath, "id", idb, sizeof(idb)) == 1' in rt and
       'idb[strspn(idb, "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_")] == 0' in rt)


# ---- the PC side -------------------------------------------------------------------------------------------------------
class Bridge(object):
    def __init__(self, up):
        self._up = up

    def up(self):
        return self._up


class Fleet(object):
    def __init__(self, consoles, down=()):
        self.consoles = consoles
        self._down = set(down)

    def bridge(self, cid):
        return Bridge(cid not in self._down)


def registry(peers):
    cfg = {"companion": {"port": 8710}, "console": {"shop_port": 8710},
           "device": {"id": "me00000000000000", "name": "THIS-PC"}}
    reg = S.PeerRegistry(cfg)
    for p in peers:
        reg.peers[p["id"]] = dict(p)
    return reg


def stand_in(docs, asked):
    def get(url, timeout=None):
        asked.append(url)
        if url not in docs:
            raise AssertionError("a request nobody expected: %s" % url)
        return docs[url]
    return get


CONS = [{"id": "ps5", "ip": "10.250.1.10", "platform": "ps5"}, {"id": "ps5-1", "ip": "10.250.1.11", "platform": "ps5"},
        {"id": "ps4", "ip": "10.250.1.12", "platform": "ps4"}]


def t_adopt():
    old = {"id": "lap0000000000001", "name": "LAPTOP", "lan_ip": "10.250.0.89", "url": "http://10.250.0.89:8710",
           "online": False}
    reg = registry([old])
    asked = []
    docs = {
        "http://10.250.1.10:8710/api/pcs": {"pcs": [{"ip": "10.250.0.89", "port": 8710, "name": "LAPTOP", "version": "4.0.4"},
                                                   {"ip": "10.250.0.87", "port": 8710, "name": "", "version": "4.0.4"},
                                                   {"ip": S.lan_ip(), "port": 8710, "name": "THIS-PC", "version": "4.0.4"}]},
        "http://10.250.1.12:8710/api/pcs": {"urls": ["http://10.250.0.88:8710"], "url": "http://10.250.0.88:8710",
                                            "pcs": [{"url": "http://10.250.0.88:8710", "name": "BOX", "ver": "4.0.4"},
                                                    {"url": "http://10.250.0.86:8710", "name": "ME", "ver": "4.0.4"}]},
        "http://10.250.0.87:8710/api/federation": {"id": "lap0000000000001", "name": "LAPTOP", "lan_ip": "10.250.0.87"},
        "http://10.250.0.88:8710/api/federation": {"id": "box0000000000002", "name": "BOX"},
        "http://10.250.0.86:8710/api/federation": {"id": "me00000000000000", "name": "THIS-PC"},
    }
    n = reg.adopt_from_consoles(Fleet(CONS, down=("ps5-1",)), get=stand_in(docs, asked))
    peers = {p["id"]: p for p in reg.known()}
    lap = peers.get("lap0000000000001") or {}
    ok("a peer that moved is found at its new address through a console's list - one entry, online",
       lap.get("url") == "http://10.250.0.87:8710" and lap.get("online") is True and
       len([p for p in reg.known() if p.get("name") == "LAPTOP"]) == 1, reg.known())
    ok("...and a PC a PS4 lists by url is found too", "box0000000000002" in peers, sorted(peers))
    ok("...and an answer that is this PC itself is not taken", "me00000000000000" not in peers, sorted(peers))
    ok("an address this PC already knows, and its own, are not asked who they are",
       "http://10.250.0.89:8710/api/federation" not in asked and
       ("http://%s:8710/api/federation" % S.lan_ip()) not in asked, asked)
    ok("a console that is not up is not asked", not any("10.250.1.11" in u for u in asked), asked)
    ok("the count says what was merged", n == 2, n)


def t_test_mode():
    reg = registry([])
    calls = []
    real = S.http_get_json
    S.http_get_json = lambda *a, **k: calls.append(a) or {}
    try:
        n = reg.adopt_from_consoles(Fleet(CONS))
    finally:
        S.http_get_json = real
    ok("in test mode no network is asked when no stand-in is given", n == 0 and not calls, calls)


def t_known_pcs():
    reg = registry([{"id": "lap0000000000001", "name": "LAPTOP", "lan_ip": "10.250.0.87",
                     "url": "http://10.250.0.87:8710", "online": True}])
    srv = types.SimpleNamespace(peers=reg, cfg=reg.cfg)
    rows = S._known_pc_addrs(srv)
    ok("known_pcs rows name the machine, so a console holding it elsewhere leaves the row alone",
       rows == [{"lan_ip": "10.250.0.87", "port": 8710, "online": True, "id": "lap0000000000001"}], rows)


def t_keepalive():
    body = S.PeerRegistry.keepalive.__code__.co_consts
    src = _TEXT["py"].split("    def keepalive(self, srv=None):", 1)
    src = src[1].split("\n    def ", 1)[0] if len(src) == 2 else ""
    ok("keepalive looks for a peer that stopped answering in the consoles' lists, on its own beat",
       "if self.adopt_due():" in src and
       "self.adopt_from_consoles(getattr(srv, \"fleet\", None))" in src and body is not None)
    now = 10 ** 9
    reg = registry([{"id": "a", "online": False, "last_seen": now - 10 * 60 * 1000}])
    reg.adopted_at = now - 1000                          # (a pass a second ago: only a lost peer makes another due)
    ok("a peer lost ten minutes ago is looked for", reg.lost_lately(now) is True and reg.adopt_due(now) is True)
    reg = registry([{"id": "a", "online": False, "last_seen": now - 40 * 60 * 1000}])
    ok("...one lost forty minutes ago is left to the sweep", reg.lost_lately(now) is False)
    reg = registry([{"id": "a", "online": True, "last_seen": now - 40 * 60 * 1000},
                    {"id": "b", "online": True, "last_seen": now}])
    ok("...and none is looked for while every peer answers", reg.lost_lately(now) is False)


class _Stop(BaseException):
    pass


def announce_url(cfg):
    seen = []

    def urlopen(url, timeout=None):
        seen.append(url)
        raise _Stop()

    old = (S.PMS_TEST_MODE, S.urllib.request.urlopen, S.companion_ip_for, threading.excepthook)
    S.PMS_TEST_MODE = False
    S.urllib.request.urlopen = urlopen
    S.companion_ip_for = lambda ip: "10.250.0.50"
    threading.excepthook = lambda a: None if a.exc_type is _Stop else old[3](a)
    try:
        S.start_pc_register_thread(cfg, Fleet([{"id": "ps5", "ip": "10.250.1.10"}]))
        end = time.time() + 10
        while not seen and time.time() < end:
            time.sleep(0.05)
    finally:
        S.PMS_TEST_MODE, S.urllib.request.urlopen, S.companion_ip_for = old[0], old[1], old[2]
        time.sleep(0.2)
        threading.excepthook = old[3]
    return seen[0] if seen else ""


def t_announce():
    cfg = {"companion": {"port": 8710}, "console": {"shop_port": 8710},
           "device": {"id": "dev0000000000042", "name": "HOSTNAME-X"}, "federation": {"name": "Casa PC"}}
    url = announce_url(cfg)
    ok("a PC's announcement names its device id", "&id=dev0000000000042" in url, url)
    ok("...and the name its federation document gives, not its host name",
       "&name=Casa%20PC&" in url and "HOSTNAME" not in url, url)
    ok("...and still its address, port and version in both spellings",
       url.startswith("http://10.250.1.10:8710/api/register-pc?ip=10.250.0.50&port=8710&ver=%s&version=%s&"
                      % (S.VERSION, S.VERSION)), url)
    long_name = u"\u5c45\u9593\u306e\u30d1\u30bd\u30b3\u30f3 \U0001F3AE " * 6   # 40 characters of it are 108 bytes
    cfg = {"companion": {"port": 8710}, "console": {"shop_port": 8710},
           "device": {"id": "dev0000000000043", "name": "H"}, "federation": {"name": long_name}}
    url = announce_url(cfg)
    try:
        from urllib.parse import unquote_to_bytes
        raw = unquote_to_bytes(url.split("&name=", 1)[1].split("&", 1)[0])
        said = raw.decode("utf-8")
    except Exception as e:                           # noqa: BLE001
        raw, said = b"", repr(e)
    ok("a long name is sent in whole characters, at most 60 bytes - both consoles keep 63",
       0 < len(raw) <= 60 and long_name.startswith(said), (len(raw), said))


def run():
    for t in (t_ps5, t_ps4, t_adopt, t_test_mode, t_known_pcs, t_keepalive, t_announce):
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
    for i, (lab, _w, _old, _new) in enumerate(PERTURB):
        env = dict(os.environ, PMS_MOVED_PERTURB=str(i))
        p = subprocess.run([sys.executable, os.path.abspath(__file__)], env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=900)
        out = p.stdout + p.stderr
        if "PERTURB-MISS" in out:
            missed.append("%s (the text is not in its file once)" % lab)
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
