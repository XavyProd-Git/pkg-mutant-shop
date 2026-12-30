# LIVE - talks to real consoles; never in ready_check --offline, only run by hand
# -*- coding: utf-8 -*-
"""Two-console regression suite for the PC companion, run from source on a spare port.

A LIVE TEST: it asks both consoles real questions, so tools/ready_check.py never starts it (a first
line "# LIVE" is refused there). Run it by hand, with both consoles awake.

WHERE THE CONSOLES ARE. The suite itself looks for them first (find_consoles: one GET of
:8710/api/health per address of this PC's /24 - never :9090) and then NAMES BOTH in every config it
writes. The companion it starts runs in test mode, and a test-mode companion sweeps nothing
: it never looks through the network for a console or a peer PC, never follows a
console to an address its config does not name, and asks only the addresses that config names. So
nothing here may wait for the companion to discover a console - it never will.
tools/test_real_roots.py holds this file to that (static: every config names both consoles, nothing
waits on a discovery). Discovery itself - a console ADDED, never one replaced, never a PS5 put on a
PS4 entry - is covered with no network at all by tools/test_console_tracker.py's fake discover_ps5.

SUITE 1 - both consoles configured, the PS5 entry at an address nothing answers on with an identity
          no console has. A test companion sweeps nothing: it says so in its log, /api/discover
          finds nothing and says why, the list stays exactly the two configured entries, the silent
          PS5 entry is followed nowhere (ps5_ip included), and the PS4 is still asked where its
          config names it.
SUITE 2 - both consoles configured at their real addresses (the user's real setup). Nothing is
          rewritten, install targeting must pick the console that can actually install, an
          explicit target must win, and a PS5 package must be refused for a PS4.

Nothing is installed: every install probe is a dry run, and the server is killed afterwards.
It runs on a private config (PMS_CONFIG); companion/config.json is never touched. The shipped exe
keeps its own config on the Desktop.
"""
import json
import os
import socket
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

# A # LIVE TEST RUNS ONLY BY HAND (4.0.0): it talks to real consoles, so it refuses to start unless the
# person running it sets PMS_LIVE=1 - an automated run once reached a real PS4 and cleared its install
# queue. Exit 3 is "not run", never a pass. tools/ready_check.py gates that this comes before any
# network use in the file.
if os.environ.get("PMS_LIVE") != "1":
    print("%s: a # LIVE test - it talks to real consoles. Set PMS_LIVE=1 to run it by hand. Not run."
          % os.path.basename(__file__))
    sys.exit(3)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# A PRIVATE CONFIG, never companion/config.json. This suite used to save that file, write its
# own and put the original back afterwards - and two suites doing that at once (this one and
# test_psn_blocker.py) left one suite's config in place of the real one. server.py reads
# PMS_CONFIG once, at start, so the companion this starts never sees the developer's file.
CFG_DIR = tempfile.mkdtemp(prefix="pms-regress-")
CFG = os.path.join(CFG_DIR, "config.json")
# ITS OWN EMPTY FOLDERS: "library": {} made the companion adopt, create and scan - and rename in - the
# real games folder. The games root and the payload root are temporary ones of this suite's own.
MAIN_ROOT = os.path.join(CFG_DIR, "main")
PAY_ROOT = os.path.join(CFG_DIR, "payloads")
# The companion's own output. A pipe nobody reads fills up and stalls the companion mid-suite; a
# file does not. In test mode it also keeps pms.log beside its config (CFG_DIR), one flushed line
# at a time.
OUT_LOG = os.path.join(CFG_DIR, "companion-out.log")
PMS_LOG = os.path.join(CFG_DIR, "pms.log")
PORT = 8791
BASE = "http://127.0.0.1:%d" % PORT
DEAD_IP = "10.0.0.250"        # nothing answers here - a configured console that is silent
# What a test-mode companion logs the first time it declines to look for consoles (server.py,
# _say_no_sweep("consoles")). Its start-up asks discover_ps5 whenever a console is configured, so
# the line is there before /api/health first answers.
NO_SWEEP_LINE = "[consoles] test mode: the network is not looked through"


def suite_configs(ps5_ip, ps4_ip):
    """[(suite, consoles, ps5_ip, ps4_ip)] - what each suite writes. BOTH CONSOLES IN EVERY ONE.

    A test-mode companion sweeps nothing (O3), so a console a config leaves out is a console that
    companion never meets, and a suite that waits for it to be found waits for ever. That is how
    SUITE 1 became red by construction once O3 landed: it configured only a PS5 and waited for
    discovery to add the PS4. tools/test_real_roots.py lifts this function and holds every suite to
    "both platforms named, both address fields given"."""
    return [
        # AN IDENTITY THAT MATCHES NO REAL CONSOLE, deliberately, on an address nothing answers on:
        # outside test mode track_consoles may follow a silent entry to the one unaccounted-for PS5
        # on the network (test_console_tracker.py covers that rule offline). In test mode it has
        # nothing to follow it TO - so the entry must stay exactly where its config put it.
        ("SUITE 1",
         [{"id": "ps5", "name": "PS5", "ip": DEAD_IP, "platform": "ps5",
           "console_id": "dead0000deadbeef", "ftp_port": 2121, "dpi_port": 12800},
          {"id": "ps4", "name": "PS4", "ip": ps4_ip, "platform": "ps4", "ftp_port": 2121}],
         DEAD_IP, ps4_ip),
        ("SUITE 2",
         [{"id": "ps5", "name": "PS5", "ip": ps5_ip, "platform": "ps5",
           "ftp_port": 2121, "dpi_port": 12800},
          {"id": "ps4", "name": "PS4", "ip": ps4_ip, "platform": "ps4", "ftp_port": 2121}],
         ps5_ip, ps4_ip),
    ]


def find_consoles():
    """Ask the network where the consoles are, instead of believing a constant.

    THE SUITE'S OWN LOOK, never the companion's: the companion it starts is in test mode and sweeps
    nothing (O3), so this is the only place the consoles' addresses come from, and every config
    below names what it found.

    These two addresses used to be hardcoded, and the day the PS4 took a new DHCP lease this whole
    suite began failing on a console that was working perfectly - which is the exact fault 3.67.0
    exists to fix everywhere else in the app. A test that asserts an address it invented is testing
    the network's lease table.
    """
    import concurrent.futures as _f
    here = socket.gethostbyname(socket.gethostname())
    base = here.rsplit(".", 1)[0]

    def probe(i, timeout=1.0):
        ip = "%s.%d" % (base, i)
        try:
            with urllib.request.urlopen("http://%s:8710/api/health" % ip, timeout=timeout) as r:
                d = json.loads(r.read().decode("utf-8", "replace"))
            if d.get("on_console"):
                return ip, ("ps4" if str(d.get("platform") or "").lower() == "ps4" else "ps5")
        except Exception:
            pass
        return None

    # TWO SWEEPS, THE SECOND PATIENT. One pass at a second per address across 254 of them missed a
    # console that was demonstrably awake and answering, and the suite then SKIPPED - which reads
    # exactly like a pass. That is how a perturbation that forced a real cross-platform repoint came
    # back green: the suite had not run at all. A sweep that decides whether anything gets tested
    # cannot be the flakiest part of the file.
    out = {}
    for timeout in (1.0, 3.0):
        with _f.ThreadPoolExecutor(max_workers=64) as ex:
            for got in ex.map(lambda i: probe(i, timeout), range(1, 255)):
                if got and got[1] not in out:
                    out[got[1]] = got[0]
        if len(out) >= 2:
            break
    return out


_found = find_consoles()
PS5_IP = _found.get("ps5")
PS4_IP = _found.get("ps4")
if not PS5_IP or not PS4_IP:
    print("test_fleet_two_consoles: needs both consoles awake and running the shop "
          "(found %s) - skipping" % (_found or "none"))
    shutil.rmtree(CFG_DIR, ignore_errors=True)
    sys.exit(0)
print("  consoles found: PS5 %s, PS4 %s" % (PS5_IP, PS4_IP))
REAL_KEY = "Riptide-GP2-CUSA02365.pkg"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print("  [%s] %s%s" % ("PASS" if ok else "FAIL", name, ("  -> " + str(detail)[:150]) if detail else ""))


def req(path, body=None, timeout=60):
    """Returns (status, parsed-or-text). A 4xx is a legitimate answer here, not an exception."""
    if body is None:
        r = urllib.request.Request(BASE + path)
    else:
        r = urllib.request.Request(BASE + path, data=json.dumps(body).encode(),
                                   headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", "replace")
            code = resp.status
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        code = e.code
    try:
        return code, json.loads(raw)
    except Exception:
        return code, raw


def write_cfg(consoles, ps5_ip, ps4_ip):
    # BOTH address fields, always. reconcile_consoles folds these two settings into the console
    # list and removes the entry a cleared address owns - which is correct and is what it is
    # for. An earlier version of this file wrote the list without ps4_ip, the PS4 entry was duly
    # removed, and the suite only passed because auto-discovery added it back - which in turn
    # only happened while the PS5 was switched off. A test whose result depends on which console
    # is powered is not a test. (And since O3 a test companion discovers nothing at all.)
    with open(CFG, "w", encoding="utf-8") as f:
        json.dump({
            "companion": {"host": "127.0.0.1", "port": PORT},
            "ftp": {"port": 2121},
            "ps5_ip": ps5_ip,
            "ps4_ip": ps4_ip,
            "consoles": consoles,
            "library": {"main_root": MAIN_ROOT, "local_paths": []},
            "payloads": {"root": PAY_ROOT},
            "device": {"id": "regress0000000001"},
        }, f, indent=2)


def companion_log():
    """Everything the companion has said so far: its output and its pms.log."""
    text = ""
    for p in (OUT_LOG, PMS_LOG):
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                text += f.read() + "\n"
        except OSError:
            pass
    return text


def start():
    # PMS_TEST_MODE: this companion serves every route and announces itself to NOTHING.
    #
    # Without it, the instance this suite starts told both real consoles "the PC is at
    # 10.0.0.76:8791" every eight seconds - and the console kept that address after the suite
    # exited and the port died. The owner's PS5 was still handing its browser that dead PC hours
    # later. A test that leaves a trace on the hardware is a test that has changed the thing it
    # was measuring. Test mode also means it sweeps no network (O3): it asks only the consoles
    # the config below names.
    out = open(OUT_LOG, "a", encoding="utf-8", errors="replace")
    p = subprocess.Popen([sys.executable, os.path.join(REPO, "companion", "server.py")],
                         cwd=os.path.join(REPO, "companion"),
                         env=dict(os.environ, PMS_TEST_MODE="1", PMS_CONFIG=CFG, PYTHONUNBUFFERED="1"),
                         stdout=out, stderr=subprocess.STDOUT)
    out.close()                    # the child holds its own handle
    for _ in range(45):
        time.sleep(2)
        try:
            req("/api/health", timeout=6)
            return p
        except Exception:
            if p.poll() is not None:
                print("SERVER DIED:\n" + companion_log()[-2500:])
                return None
    print("SERVER NEVER CAME UP")
    return None


def wait_for_log(needle, secs=60):
    """True once the companion has logged `needle` (it may still be finishing its start-up)."""
    for _ in range(int(secs / 2)):
        if needle in companion_log():
            return True
        time.sleep(2)
    return needle in companion_log()


def online_within(cid, secs=30):
    """The `online` /api/consoles reports for one entry, asked until it is True or `secs` pass.
    None is "the probe did not finish" (Fleet.status's three-state rule), not "down"."""
    seen = None
    for _ in range(max(1, int(secs / 5))):
        try:
            _, c = req("/api/consoles")
            seen = {x.get("id"): x for x in (c.get("consoles") or [])}.get(cid, {}).get("online")
            if seen is True:
                return True
        except Exception:
            pass
        time.sleep(5)
    return seen


def stop(p):
    if p and p.poll() is None:
        p.terminate()
        try:
            p.wait(timeout=10)
        except Exception:
            p.kill()


SUITES = suite_configs(PS5_IP, PS4_IP)
proc = None
try:
    # ======================================================== SUITE 1
    print("\n=== SUITE 1: the configured PS5 silent, both named - a test companion sweeps nothing (O3) ===")
    # The bug this suite was written for - discovery OVERWRITING a configured console instead of
    # adding the one it found, the shape of "discovery adopted a peer PC" - needs a sweep, and a
    # test companion makes none. test_console_tracker.py pins add-never-replace with a fake network.
    # What a LIVE run can prove is the other half: with a real PS5 and a real PS4 awake on this
    # network, a test companion finds neither by itself, follows nothing and adds nothing, and still
    # reaches the console its config names.
    _name, _cons, _ps5, _ps4 = SUITES[0]
    write_cfg(_cons, _ps5, _ps4)
    proc = start()
    if proc:
        check("the test companion logs that it does not look through the network (O3)",
              wait_for_log(NO_SWEEP_LINE), companion_log()[-300:])
        _, d = req("/api/discover")
        check("/api/discover finds nothing in test mode and says why",
              isinstance(d, dict) and d.get("found") == [] and d.get("test_mode") is True, json.dumps(d)[:160])
        _, c = req("/api/consoles")
        cons = c.get("consoles") or []
        by_id = {x.get("id"): x for x in cons}
        check("exactly the two configured consoles - nothing was added",
              len(cons) == 2 and sorted(by_id) == ["ps4", "ps5"], json.dumps(cons)[:200])
        check("the silent PS5 entry stays where its config put it - followed to neither real console",
              by_id.get("ps5", {}).get("ip") == DEAD_IP,
              "%s (real PS5 %s, PS4 %s)" % (by_id.get("ps5", {}).get("ip"), PS5_IP, PS4_IP))
        check("the PS4 stays at the address its config names",
              by_id.get("ps4", {}).get("ip") == PS4_IP, by_id.get("ps4", {}).get("ip"))
        _, h = req("/api/health")
        check("ps5_ip was not repointed", h.get("ps5_ip") == DEAD_IP, str(h.get("ps5_ip")))
        # O3 blocks the sweep, never the consoles a test names: the PS4 is asked where it is.
        on = online_within("ps4")
        check("the PS4 the config names is still asked - it reads online", on is True, on)
    stop(proc)
    proc = None

    # ======================================================== SUITE 2
    print("\n=== SUITE 2: both consoles configured (the real setup) ===")
    _name, _cons, _ps5, _ps4 = SUITES[1]
    write_cfg(_cons, _ps5, _ps4)
    proc = start()
    if proc:
        _, c = req("/api/consoles")
        cons = {x["id"]: x for x in (c.get("consoles") or [])}
        check("both consoles present", set(cons) == {"ps5", "ps4"}, sorted(cons))
        check("the PS5 address was not rewritten", cons.get("ps5", {}).get("ip") == PS5_IP,
              cons.get("ps5", {}).get("ip"))
        check("the PS4 address was not rewritten", cons.get("ps4", {}).get("ip") == PS4_IP,
              cons.get("ps4", {}).get("ip"))
        # Reachability is a fact about the room, not about this code: assert only that each
        # console is reported on, with a boolean, whichever of them is powered today.
        check("each console reports a reachability, whichever is powered",
              isinstance(cons.get("ps4", {}).get("online"), bool)
              and isinstance(cons.get("ps5", {}).get("online"), bool),
              {k: v.get("online") for k, v in cons.items()})

        _, d = req("/api/devices", timeout=60)
        check("/api/devices keeps the legacy `ps5` key", "ps5" in d, sorted(d.keys()))
        check("/api/devices lists both consoles", len(d.get("consoles") or []) == 2,
              len(d.get("consoles") or []))
        ps4row = [x for x in (d.get("consoles") or []) if x.get("platform") == "ps4"]
        check("the PS4 row carries its drives", ps4row and len(ps4row[0].get("devices") or []) > 0,
              len(ps4row[0].get("devices") or []) if ps4row else 0)

        st, r = req("/api/install", {"install_key": REAL_KEY, "title_id": "CUSA02365",
                                     "name": "Regression Probe", "kind": "base", "mode": "queued", "dry_run": True})
        # EVERY INSTALL PROBE BELOW IS A DRY RUN, and that is not a convenience.
        #
        # This suite used to POST real installs at whichever consoles were awake - with force:true,
        # so that "already installed" could not even short-circuit them - and the owner's PS5
        # stopped answering twice in one hour, each time within minutes of this file running. A
        # test that breaks the machine it is run beside is not a test, and these checks never
        # needed the install: what they are about is TARGETING, which /api/install decides and
        # reports before it touches anything.
        #
        # No console is named here on purpose: the answer has to come from the resolver rather than
        # from the caller, which is the whole point of the check.
        check("no console named -> exactly one console is chosen",
              isinstance(r.get("consoles"), list) and len(r.get("consoles") or []) == 1,
              json.dumps(r)[:160])

        st, r = req("/api/install", {"install_key": REAL_KEY, "title_id": "CUSA02365",
                                     "name": "Regression Probe", "kind": "base", "mode": "queued",
                                     "console": "ps5", "dry_run": True})
        check("explicit console=ps5 is honoured", r.get("consoles") == ["ps5"], json.dumps(r)[:160])

        st, r = req("/api/install", {"install_key": REAL_KEY, "title_id": "PPSA00000",
                                     "name": "PS5 Probe", "kind": "base", "mode": "queued",
                                     "console": "ps4", "dry_run": True})
        check("a PS5 package aimed at the PS4 is refused with a reason",
              r.get("ok") is False and "PS4" in str(r.get("error", "")), json.dumps(r)[:200])

        st, r = req("/api/install", {"install_key": REAL_KEY, "title_id": "CUSA02365",
                                     "name": "Both Probe", "kind": "base", "mode": "queued",
                                     "console": "all", "dry_run": True})
        check("console=all targets both", sorted(r.get("consoles") or []) == ["ps4", "ps5"],
              json.dumps(r)[:160])

        code, page = req("/", timeout=60)
        check("the page is served", isinstance(page, str) and len(page) > 200000,
              len(page) if isinstance(page, str) else type(page).__name__)
finally:
    stop(proc)
    shutil.rmtree(CFG_DIR, ignore_errors=True)

bad = [n for n, ok in results if not ok]
print("\n%d checks, %d failed" % (len(results), len(bad)))
for n in bad:
    print("  FAILED: " + n)
sys.exit(1 if bad else 0)
