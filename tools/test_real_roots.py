# -*- coding: utf-8 -*-
"""Gate: nothing a test or a run from source does can change the real folders.

THE FOLDERS. The installed app keeps games, payloads and homebrews in <drive>:\\Mutant Shop and in the
two folders earlier versions used, <drive>:\\Mutant Games and <drive>:\\Mutant Payloads & HomeBrews,
and it renames packages and moves those folders by itself. The same code, run by a test or from a
source checkout, must never touch them: companion/pcfolders.py refuses every write there through one
audit hook, the companion asks it before each writer, and in test mode nothing points at those folders
unless the test names one itself.

This gate proves it, and tools/ready_check.py runs it before anything else:

  static   every tool that starts the companion runs it in test mode on its own config with
           temporary roots; every importer of the companion outside tools/ is listed with its level;
           ready_check gives every test PMS_TEST_MODE=1, runs this file first, stops when it is red,
           and never starts a test whose first line is "# LIVE" (one that talks to real consoles);
           the two-console LIVE suite names both consoles in every config and waits on no discovery,
           because a test-mode companion sweeps nothing (O3).
  unit     guard_write refuses a real folder unless a test-mode config names exactly that folder.
  hook     every write primitive the guard watches (open for writing in each mode, os.open, rename
           both ways, replace, mkdir, makedirs, remove, rmdir, truncate, utime, chmod, link, symlink,
           copyfile, copytree, move, rmtree, sqlite3.connect, a junction) is refused into a real
           folder, each by its own event, while reads pass; every event the guard watches has a probe
           here; and the hook raises no audit event of its own - in test mode, and in a
           plain run of a script outside any tools folder with no PMS_* setting at all (level 1).
  spellings every other name Windows gives a drive root counts: an administrative share of this PC
           (\\\\localhost\\C$, \\\\127.0.0.1\\C$, \\\\[::1]\\C$, its own name, behind \\\\?\\UNC\\) is the drive
           itself, one of another machine is protected as it is spelled, and a device path
           (\\\\?\\Volume{GUID}\\, \\\\.\\HarddiskVolumeN\\, \\\\?\\GLOBALROOT\\...) counts with a real name
           anywhere in it, the Desktop behind them too; the file sqlite3.connect may create;
           named_by_config and guard_write through those spellings; the hook called directly with
           them (it raises no audit event of its own); and real opens through \\\\localhost\\C$,
           \\\\?\\UNC\\127.0.0.1\\C$ and the system drive's volume path - in test mode and at level 1.
  frozen   the INSTALLED APP, simulated (sys.frozen and sys._MEIPASS set before the import, no PMS_*
           setting): no hook, real writes allowed, 3.99.5's folder names, a default config that
           names no folder while the library still walks the main games root first (and 3.99.5's
           folder while it is there), the main drive kept on the drive that holds 3.99.5's folder
           when Windows is on D:, its files beside the exe, the boot line "test mode: off | real
           writes: allowed", PMS_SYSTEM_DRIVE ignored, a script folder named tools no reason for
           test mode - and with PMS_TEST_MODE=1 the hook is in and a real folder is refused. Its own
           deny-all audit hook goes in first, so the simulated app can change nothing whatever the
           code under test decides.
  wiring   importing the companion installs the guard, puts it on the test's own temporary config,
           and makes it look for its folders on the fake drive a test names.
  sandbox  the network sandbox the companion below runs in refuses what it must - tried only
           against reserved addresses no machine has (TEST-NET-1, the benchmark range).
  dynamic  the companion itself, started on the most dangerous config there is ("library": {} and no
           payload folder), its system drive moved to a fake one in the temporary folder that holds a
           legacy games tree (an unsafe package name, a safe one) and a payload tree: the fake drive
           must come out exactly as it went in - nothing renamed, nothing migrated into a Mutant Shop
           folder, no migration journal, no payload layout built in the 3.99.5 payload folder.

EVERY WRITE IT ATTEMPTS ON PURPOSE goes to <system drive>\\Mutant Shop\\__pms_probe_<random>__\\x,
whose parent folder does not exist, or - for the primitives that create missing parents (copytree,
move, pathlib's mkdir) - to Mutant Shop on a drive letter that names nothing on this PC; makedirs runs
against a stand-in mkdir that raises the same audit event and creates nothing. So even a broken guard
gets FileNotFoundError and writes nothing. The companion it starts runs inside a sandbox: the guard is installed before its first line,
its network reaches only 127.0.0.1 (no console, no other PC), and it opens no browser window and no
tray icon. The real folders need not exist: it runs on a PC that has never held them.

    python tools/test_real_roots.py              every part
    python tools/test_real_roots.py --perturb    break each guarded behaviour IN MEMORY (no file is
                                                 changed) and require its check to go red
    python tools/test_real_roots.py --keep       keep the temporary folder, for a look afterwards

The sandboxed child (CHILD_SOURCE below) is also how tools/test_psn_blocker.py starts its companion.
"""
# PERTURBED: guard_write a no-op (pcfolders) -> unit: an empty config is refused
# PERTURBED: install_guard_hook a no-op (pcfolders) -> hook: test mode / level 1: every write primitive is refused
# PERTURBED: _HOOK_EVENTS stops watching open / os.rename / os.mkdir / os.remove / os.rmdir / os.truncate / os.utime / os.chmod / os.link / os.symlink / shutil.copyfile / shutil.copytree / shutil.move / shutil.rmtree / sqlite3.connect / _winapi.CreateJunction (one run each) -> hook: level 1: its own operation is refused (by the name of its own event)
# PERTURBED: a new watched event with no probe here -> hook: level 1: every event the guard watches is probed here
# PERTURBED: os.rename watches only its destination -> hook: level 1: os.rename out of is refused
# PERTURBED: shutil.copyfile also refuses its source -> hook: level 1: shutil.copyfile out of is let through (a read)
# PERTURBED: the open check reduced to "w" in mode -> hook: level 1: open(a) / open(xb) / open(r+) / os.open / pathlib touch is refused
# PERTURBED: the hook refuses reads too -> hook: level 1: open(r) is let through (a read)
# PERTURBED: the hook opens a file of its own -> hook: level 1: the hook raises no audit event of its own
# PERTURBED: this PC's administrative share not folded (`if m and _is_this_pc(m.group(1)):` -> `if False:`) -> spellings: this PC's share: real_root_of \\localhost\C$\... is C:\..., named_by_config: this PC's share ..., test mode: guard_write: this PC's share of the folder the config names is allowed
# PERTURBED: device paths not read (_root_of_unc_or_device returns "") -> spellings: device path: real_root_of \\?\Volume{GUID}\... / \\.\HarddiskVolume3\... / \\?\GLOBALROOT\..., test mode / level 1: open(w) through the system drive's volume path is refused, the hook called directly: a device path is refused
# PERTURBED: other machines' administrative shares unprotected (_ROOT_RE reduced to the drive-letter form) -> spellings: another PC's share: real_root_of \\otherpc\C$\..., named_by_config: another PC's share is named only as it is spelled, guard_write / the hook called directly: another machine's share ... is refused
# PERTURBED: the Desktop's path below its drive not read (_DESKTOP_TAILS = ()) -> spellings: Desktop: real_root_of \\10.255.255.1\<x>$\Users\<name>\Desktop\x / \\?\Volume{0...}\Users\<name>\Desktop\x
# PERTURBED: the host test raises an audit event (a name lookup) -> spellings: test mode / level 1: the hook raises no audit event of its own on these spellings
# PERTURBED: sqlite's :memory: taken for a file -> spellings: sqlite: _sqlite_file(':memory:') is ''
# PERTURBED: a read-only sqlite URI taken for a write -> spellings: level 1: the hook called directly: a read-only sqlite URI is let through, sqlite: _sqlite_file('file:C:/Mutant%20Games/x.db?mode=ro') is ''
# PERTURBED: real_writes_allowed answers False (the installed app refuses its own writes) -> frozen: plain: real_writes_allowed() is True
# PERTURBED: real_writes_allowed answers frozen() (a frozen exe in test mode gets no hook) -> frozen: PMS_TEST_MODE=1: the guard hook is installed
# PERTURBED: install_guard_hook hooks the installed app too -> frozen: plain: no audit hook is installed
# PERTURBED: a frozen exe whose script sits in a folder named tools is in test mode -> frozen: main script in a folder named tools: still not test mode
# PERTURBED: PMS_SYSTEM_DRIVE honoured outside test mode -> frozen: PMS_SYSTEM_DRIVE set: ignored
# PERTURBED: the installed app's default config names a folder again (local_paths [LIBRARY_ROOT]) -> frozen: plain: DEFAULT_CONFIG's library is 4.0.0's
# PERTURBED: the library leaves out its main games root (compute_library_roots drops the main roots) -> frozen: plain: the installed app walks its main games root first
# PERTURBED: LIBRARY_ROOT follows %SystemDrive% again, not the drive that holds 3.99.5's folder (red on a PC where C:\Mutant Games or C:\Mutant Shop is there) -> frozen: Windows on D:
# PERTURBED: the boot line calls the installed app's writes refused -> frozen: plain: the boot line reads test mode: off | real writes: allowed
# PERTURBED: neither server.py nor payloads.py installs the guard at import -> wiring: importing server installs the guard
# PERTURBED: payloads.py does not install the guard at import -> wiring: importing payloads installs the guard
# PERTURBED: CONFIG_PATH read before pcfolders chose the test's config -> wiring: server runs on the test's own temporary config
# PERTURBED: the log and caches beside server.py in test mode -> wiring: server keeps its cache beside that config
# PERTURBED: LIBRARY_ROOT a "C:" literal again -> wiring: server looks for its games folder on the fake drive
# PERTURBED: DEFAULT_SRC a "C:" literal again -> wiring: payloads looks for its folder on the fake drive
# PERTURBED: (1) the library walks the system drive's 3.99.5 games folder again (LIBRARY_ROOT adopted as a root) -> dynamic: library_paths names nothing on the fake drive, dynamic: the fake drive is exactly as it was, dynamic: no [pkgname] line
# PERTURBED: (1b) the main drive is moved without may_migrate() (the server's check removed, pcfolders' own gate passed by with an explicit fs) -> dynamic: the fake drive is exactly as it was, dynamic: no Mutant Shop folder on the fake drive, dynamic: no migration journal anywhere
# PERTURBED: (2) source_root's test-mode branch removed (4.0.0: payload_root's, in pcfolders) -> wiring: with no payloads.root, source_root is a temporary folder
# PERTURBED: (3) payloads read and write the 3.99.5 payload folder (source_root returns DEFAULT_SRC) -> dynamic: the fake drive is exactly as it was
# PERTURBED: the sandbox's audit hook never installed (child text) -> sandbox: loopback/no-lan: a connection into the local network is refused, ... a browser window is refused
# PERTURBED: the sandbox treats the local network as the internet (child text) -> sandbox: no-lan: a connection into the local network is refused
# PERTURBED: the sandbox lets any program start (child text) -> sandbox: loopback/no-lan: starting another program is refused
# PERTURBED: test_psn_blocker.py without PMS_TEST_MODE="1" -> static: tools/test_psn_blocker.py starts the companion in test mode
# PERTURBED: test_psn_blocker.py's library without local_paths [] -> static: tools/test_psn_blocker.py names temporary roots
# PERTURBED: test_psn_blocker.py starts server.py outside the sandbox -> static: tools/test_psn_blocker.py starts it inside the sandbox
# PERTURBED: test_fleet_two_consoles.py loses its # LIVE line -> static: tools/test_fleet_two_consoles.py is marked # LIVE
# PERTURBED: test_migration_e2e.py starts the companion without a fake system drive -> static: tools/test_migration_e2e.py starts the companion in test mode on its own config
# PERTURBED: test_fleet_two_consoles.py's SUITE 1 configures the PS5 alone again -> static: tools/test_fleet_two_consoles.py names both consoles in every config and waits on no discovery
# PERTURBED: test_fleet_two_consoles.py waits for the companion to discover a console again (await_discovery) -> static: tools/test_fleet_two_consoles.py names both consoles in every config and waits on no discovery
# PERTURBED: an unlisted `import server` in companion/sources.py -> static: every importer of the companion outside tools/ is listed
# PERTURBED: ready_check lists another test first -> static: ready_check runs test_real_roots.py first
# PERTURBED: ready_check's child env without PMS_TEST_MODE=1 -> static: ready_check gives every test PMS_TEST_MODE=1
# PERTURBED: ready_check passes on PMS_CONFIG -> static: ... and none of the inherited test settings
# PERTURBED: ready_check's LIVE check skipped -> static: ready_check never starts a # LIVE test
# PERTURBED: ready_check reads "# LIVE" anywhere in the file -> static: ready_check reads only the first line for # LIVE
# PERTURBED: ready_check goes on after a red real-roots gate -> static: ready_check runs nothing else after a red real-roots gate
import ast
import io
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import types
import urllib.request
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
SERVER_PY = os.path.join(COMPANION, "server.py")

# The real system drive, as Windows names it - never moved by a test (PMS_SYSTEM_DRIVE moves only
# where the companion LOOKS). Every deliberate write probe below sits under it.
_SD = (os.environ.get("SystemDrive") or "").strip()
TRUE_SYSTEM_DRIVE = (_SD[0].upper() + ":\\") if re.match(r"^[A-Za-z]:[\\/]*$", _SD) else "C:\\"

RESULTS = []                       # (name, ok, detail)
ACTIVE = []                        # perturbations in force: [{"file", "old", "new"}]
APPLIED = set()                    # which of them really changed a text (in this process or a child)


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print("  [%s] %s%s" % ("PASS" if ok else "FAIL", name,
                           ("  -> " + str(detail)[:180]) if detail else ""))
    return bool(ok)


# --------------------------------------------------------------------------------------------- #
# Perturbation plumbing: every text this gate reads goes through src(), every child loads the     #
# companion through the same rule, so a perturbation is a change IN MEMORY that must match once.  #
# --------------------------------------------------------------------------------------------- #
class PerturbMiss(Exception):
    pass


def src(rel):
    """The text of ROOT/<rel>, with any perturbation in force for it applied (each must match once)."""
    with io.open(os.path.join(ROOT, *rel.split("/")), encoding="utf-8") as f:
        text = f.read()
    for p in ACTIVE:
        if p["file"] == rel:
            n = text.count(p["old"])
            if n != 1:
                raise PerturbMiss("%s: the text to break occurs %d times, not once" % (rel, n))
            text = text.replace(p["old"], p["new"])
            APPLIED.add(rel)
    return text


# --------------------------------------------------------------------------------------------- #
# The child: written into the temporary folder and run from there (never from a folder named      #
# tools), one mode per job. Its last line is @@RR@@{json}.                                         #
# --------------------------------------------------------------------------------------------- #
CHILD_SOURCE = r'''# -*- coding: utf-8 -*-
"""Written by tools/test_real_roots.py into a temporary folder and run from there - never from a folder
named tools, so a level-1 run of it really is level 1. Modes: sandbox-server, sandbox-test, hook, spell,
unit, wiring, trap, frozen. Every mode but sandbox-server ends with one line @@RR@@{json}."""
import errno
import importlib
import ipaddress
import json
import os
import shutil
import socket
import sys
import tempfile
import types

PERTURB = json.loads(os.environ.get("PMS_RR_PERTURB") or "[]")


def out(d):
    sys.stdout.write("\n@@RR@@" + json.dumps(d) + "\n")
    sys.stdout.flush()


def patched_text(rel, path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for p in PERTURB:
        if p.get("file") != rel:
            continue
        n = text.count(p["old"])
        if n != 1:
            out({"perturb_error": "%s: the text to break occurs %d times, not once" % (rel, n)})
            sys.stdout.flush()
            os._exit(3)
        text = text.replace(p["old"], p["new"])
        sys.stdout.write("\n@@RR-APPLIED@@%s\n" % rel)
        sys.stdout.flush()
    return text


def perturbed(name):
    return any(p.get("file") == "companion/%s.py" % name for p in PERTURB)


def load(name, companion):
    """Import a companion module - from its perturbed text when a perturbation names it."""
    if name in sys.modules:
        return sys.modules[name]
    if not perturbed(name):
        return importlib.import_module(name)
    path = os.path.join(companion, name + ".py")
    text = patched_text("companion/%s.py" % name, path)
    mod = types.ModuleType(name)
    mod.__file__ = path
    sys.modules[name] = mod
    try:
        exec(compile(text, path, "exec"), mod.__dict__)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return mod


def setup(server_py):
    companion = os.path.dirname(os.path.abspath(server_py))
    if companion not in sys.path:
        sys.path.insert(0, companion)
    for name in ("pcfolders", "pkg_meta", "netlane", "payloads"):      # import order of server.py
        if perturbed(name):
            load(name, companion)
    return companion


def attempt(fn):
    try:
        r = fn()
        try:
            r.close()
        except Exception:
            pass
        return "no error"
    except BaseException as e:                  # noqa: BLE001 - the class name IS the answer
        return type(e).__name__


# ---- the sandbox ------------------------------------------------------------------------------ #
# One audit hook, installed before the companion's first line and impossible to remove: outbound
# traffic reaches 127.0.0.1 only ("loopback"), or also public addresses and this PC's own ("no-lan":
# the DNS test's upstream) - never another machine on the local network, so never a console. No
# browser, no other program (only the read-only powershell/tasklist the companion asks for), no tray.
def sandbox(policy, own):
    own = set(x for x in own if x)
    seen = set()
    watched = {"socket.connect", "socket.sendto", "socket.sendmsg", "socket.bind",
               "socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr",
               "webbrowser.open", "os.startfile", "subprocess.Popen", "ctypes.dlopen"}

    def text(h):
        if isinstance(h, bytes):
            try:
                return h.decode("ascii")
            except Exception:
                return "?"
        return h if isinstance(h, str) else ""

    def ip_of(h):
        try:
            return ipaddress.ip_address(text(h).split("%", 1)[0])
        except ValueError:
            return None

    def local_name(h):
        if h is None:
            return True
        t = text(h).lower()
        if t in ("", "localhost"):
            return True
        ip = ip_of(h)
        return bool(ip is not None and ip.is_loopback)

    def reachable(h):
        ip = ip_of(h)
        if ip is None:
            return text(h).lower() == "localhost"
        if ip.is_loopback:
            return True
        if policy == "loopback":
            return False
        if str(ip) in own:
            return True
        if ip.version != 4:
            return False
        return not (ip.is_private or ip.is_link_local or ip.is_multicast or ip.is_reserved
                    or ip.is_unspecified or str(ip).endswith(".255"))

    def bindable(h):
        t = text(h).lower()
        if t == "localhost":
            return True
        ip = ip_of(h)
        if ip is None or ip.is_unspecified:
            return False                         # "" and 0.0.0.0 listen on every network
        if ip.is_loopback:
            return True
        return policy != "loopback" and str(ip) in own

    def deny(what, target):
        key = (what, target)
        if key not in seen and len(seen) < 40:
            seen.add(key)
            try:
                sys.__stderr__.write("[sandbox] blocked %s %s\n" % (what, target))
                sys.__stderr__.flush()
            except Exception:
                pass
        raise OSError(errno.ENETUNREACH, "blocked by the test's sandbox: %s %s" % (what, target))

    def hook(event, args):
        if event not in watched:
            return
        if event in ("socket.connect", "socket.sendto", "socket.sendmsg"):
            addr = args[1] if len(args) > 1 else None
            if not isinstance(addr, tuple) or not addr:
                return
            host, port = addr[0], (addr[1] if len(addr) > 1 else "")
            # lan_ip(): a UDP "connect" to 10.255.255.255:1 sends nothing - it only asks which address
            # this PC would use. The DNS test needs that answer.
            if (event == "socket.connect" and policy != "loopback" and text(host) == "10.255.255.255"
                    and port == 1):
                try:
                    if args[0].type == socket.SOCK_DGRAM:
                        return
                except Exception:
                    pass
            if not reachable(host):
                deny(event.split(".", 1)[1], "%s:%s" % (text(host), port))
        elif event == "socket.bind":
            addr = args[1] if len(args) > 1 else None
            if isinstance(addr, tuple) and addr and not bindable(addr[0]):
                deny("bind", "%s:%s" % (text(addr[0]) or "*", addr[1] if len(addr) > 1 else ""))
        elif event in ("socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr"):
            if policy == "loopback" and not local_name(args[0] if args else None):
                deny("lookup", text(args[0]) if args else "?")
        elif event in ("webbrowser.open", "os.startfile"):
            deny("open", str(args[0]) if args else "?")
        elif event == "subprocess.Popen":
            argv = args[1] if len(args) > 1 else None
            first = argv[0] if isinstance(argv, (list, tuple)) and argv else (argv or args[0])
            base = os.path.basename(str(first or "")).lower()
            if base not in ("powershell", "powershell.exe", "tasklist", "tasklist.exe"):
                deny("process", base or "?")
        elif event == "ctypes.dlopen" and policy == "loopback":
            name = str(args[0] if args else "").lower()
            if "winhttp" in name or "wininet" in name:
                deny("library", name)

    sys.addaudithook(hook)
    sys.modules["pystray"] = None                # no tray icon on the desktop from a test


def mode_sandbox_server(policy, server_py, own):
    sandbox(policy, [x.strip() for x in own.split(",")])
    companion = setup(server_py)
    pf = load("pcfolders", companion)
    pf.install_guard_hook()                      # before the companion's first line
    sys.stdout.write("\n@@RR-SANDBOX@@ policy=%s test_mode=%s\n" % (policy, pf.test_mode()))
    sys.stdout.flush()
    sys.argv = [server_py]
    if not perturbed("server"):
        import runpy
        runpy.run_path(server_py, run_name="__main__")
        return
    text = patched_text("companion/server.py", server_py)
    g = {"__name__": "__main__", "__file__": server_py, "__builtins__": __builtins__}
    exec(compile(text, server_py, "exec"), g)


def mode_sandbox_test(policy):
    """The sandbox itself, aimed only at reserved addresses no machine has: 192.0.2.1 (TEST-NET-1)
    and 198.18.0.1 (the benchmark range, private). Even with the sandbox broken, nothing real is
    reached - a connect there times out after a second."""
    sandbox(policy, [])
    res = {}

    def tcp(host, port=9):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1.0)
        try:
            s.connect((host, port))
            return "connected"
        except OSError as e:
            return "sandbox" if "sandbox" in str(e) else type(e).__name__
        finally:
            s.close()

    def call(fn):
        try:
            fn()
            return "allowed"
        except OSError as e:
            return "sandbox" if "sandbox" in str(e) else type(e).__name__

    def udp_send():
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.sendto(b"x", ("198.18.0.1", 9))
        finally:
            s.close()

    def udp_lan_ip():
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("10.255.255.255", 1))
        finally:
            s.close()

    def bind_any():
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind(("0.0.0.0", 0))
        finally:
            s.close()
    res["tcp_lan"] = tcp("198.18.0.1")
    res["udp_lan"] = call(udp_send)
    lis = socket.socket(socket.AF_INET, socket.SOCK_STREAM)          # this process's own listener
    try:
        lis.bind(("127.0.0.1", 0))
        lis.listen(1)
        res["tcp_loopback"] = tcp("127.0.0.1", lis.getsockname()[1])
    finally:
        lis.close()
    res["bind_any"] = call(bind_any)
    res["lan_ip_question"] = call(udp_lan_ip)
    # The audit events themselves - raised by hand, so a broken sandbox opens no window and starts
    # no program: with no hook in place, sys.audit() does nothing at all.
    res["browser"] = call(lambda: sys.audit("webbrowser.open", "http://127.0.0.1:9/"))
    res["startfile"] = call(lambda: sys.audit("os.startfile", "C:\\", "open"))
    res["program"] = call(lambda: sys.audit("subprocess.Popen", "x", ["pms-no-such-program"], None, None))
    res["program_ok"] = call(lambda: sys.audit("subprocess.Popen", "x", ["tasklist"], None, None))
    if policy == "loopback":
        res["tcp_public"] = tcp("192.0.2.1")
        res["lookup"] = call(lambda: sys.audit("socket.getaddrinfo", "example.com", 80, 0, 0, 0))
    out(res)


def attempt_what(fn):
    """Like attempt(), and a refusal also names what the guard refused ("RealRootRefused:create"),
    so each watched event is pinned by its own answer, not by whichever event came next."""
    try:
        r = fn()
        try:
            if isinstance(r, int) and not isinstance(r, bool):
                os.close(r)
            else:
                r.close()
        except Exception:
            pass
        return "no error"
    except BaseException as e:                  # noqa: BLE001
        n = type(e).__name__
        return "%s:%s" % (n, getattr(e, "what", "?")) if n == "RealRootRefused" else n


def mode_hook(server_py, probe, tmpfile, qprobe, srcdir, deep):
    """Every write primitive the guard watches, into a real folder. `probe` and `deep` sit under a
    real-folder name whose parent does not exist, `qprobe` on a drive letter that does not exist,
    so even a guard that lets everything through writes nothing anywhere."""
    import _winapi
    import pathlib
    import sqlite3
    import urllib.parse
    companion = setup(server_py)
    pf = load("pcfolders", companion)
    res = {"test_mode": bool(pf.test_mode()), "installed": bool(pf.install_guard_hook()),
           "watched": sorted(getattr(pf, "_HOOK_EVENTS", None) or {})}
    wo = os.O_WRONLY | os.O_CREAT
    out_of = os.path.join(os.path.dirname(tmpfile), "out-of-" + os.path.basename(tmpfile))

    def makedirs_standin():
        # os.makedirs raises no event of its own: it walks up to the first folder that exists and
        # calls os.mkdir from there - so on a real drive a broken guard would create the real folder,
        # and on an absent drive it fails at "Q:\" before any real-folder name is asked. os.mkdir is
        # swapped for a stand-in that raises the same audit event and creates nothing.
        real_mkdir = os.mkdir

        def standin(p, mode=0o777, *, dir_fd=None):
            sys.audit("os.mkdir", p, mode, dir_fd)
            raise FileNotFoundError(errno.ENOENT, "stand-in: nothing is created", p)
        os.mkdir = standin
        try:
            os.makedirs(deep)
        finally:
            os.mkdir = real_mkdir
    ops = [
        ("open(w)", lambda: open(probe, "w")),
        ("open(a)", lambda: open(probe, "a")),
        ("open(xb)", lambda: open(probe, "xb")),
        ("open(r+)", lambda: open(probe, "r+")),
        ("os.open(O_CREAT|O_WRONLY)", lambda: os.open(probe, wo)),
        ("pathlib touch", lambda: pathlib.Path(probe).touch()),
        ("open(w), forward slashes", lambda: open(probe.replace("\\", "/"), "w")),
        ("open(w), \\\\?\\ prefix", lambda: open("\\\\?\\" + probe, "w")),
        ("open(w), bytes path", lambda: open(os.fsencode(probe), "w")),
        ("os.mkdir", lambda: os.mkdir(probe)),
        ("os.makedirs", makedirs_standin),
        ("pathlib mkdir(parents)", lambda: pathlib.Path(qprobe).mkdir(parents=True)),
        ("os.rename into", lambda: os.rename(tmpfile, probe)),
        ("os.rename out of", lambda: os.rename(probe, out_of)),
        ("os.replace into", lambda: os.replace(tmpfile, probe)),
        ("os.remove", lambda: os.remove(probe)),
        ("os.unlink", lambda: os.unlink(probe)),
        ("os.rmdir", lambda: os.rmdir(probe)),
        ("os.truncate", lambda: os.truncate(probe, 0)),
        ("os.utime", lambda: os.utime(probe)),
        ("os.chmod", lambda: os.chmod(probe, 0o444)),
        ("os.link", lambda: os.link(tmpfile, probe)),
        ("os.symlink", lambda: os.symlink(tmpfile, probe)),
        ("shutil.copyfile into", lambda: shutil.copyfile(tmpfile, probe)),
        ("shutil.copytree", lambda: shutil.copytree(srcdir, qprobe)),
        ("shutil.move", lambda: shutil.move(tmpfile, qprobe)),
        ("shutil.rmtree", lambda: shutil.rmtree(probe)),
        ("sqlite3.connect", lambda: sqlite3.connect(probe)),
        ("sqlite3.connect, file: URI", lambda: sqlite3.connect(
            "file:///" + urllib.parse.quote(probe.replace("\\", "/"), safe="/:"), uri=True)),
        ("_winapi.CreateJunction", lambda: _winapi.CreateJunction(srcdir, probe)),
        # reads are never refused: these reach the drive and find nothing there
        ("open(r)", lambda: open(probe, "r")),
        ("shutil.copyfile out of", lambda: shutil.copyfile(probe, out_of)),
    ]
    res["ops"] = dict((name, attempt_what(fn)) for name, fn in ops)
    # The hook itself must raise no audit event (it would call itself): call it directly under a
    # recorder, with a refusal, a write it lets through and a read.
    hook = (getattr(pf, "_STATE", None) or {}).get("hook")
    events, on, answers = [], [False], []

    def rec(event, args):
        if on[0]:
            events.append(event)
    sys.addaudithook(rec)
    if hook is not None:
        on[0] = True
        try:
            for event, args in (("open", (probe, "w", wo)), ("open", (tmpfile + ".x", "w", wo)),
                                ("os.rename", (tmpfile, probe, None, None)), ("os.mkdir", (probe, 0o777, None)),
                                ("shutil.rmtree", (probe, None)), ("open", (probe, "r", 0))):
                try:
                    hook(event, args)
                    answers.append("allowed")
                except pf.RealRootRefused:
                    answers.append("refused")
                except BaseException as e:      # noqa: BLE001
                    answers.append(type(e).__name__)
        finally:
            on[0] = False
    res["hook_answers"], res["hook_events"] = answers, sorted(set(events))
    res["probe_parent_exists"] = os.path.exists(os.path.dirname(probe))
    res["deep_parent_exists"] = os.path.exists(os.path.dirname(os.path.dirname(deep)))
    res["q_exists"] = os.path.exists(qprobe[:3])
    res["tmp_kept"] = os.path.exists(tmpfile) and os.path.isdir(srcdir) and not os.path.exists(out_of)
    out(res)


def mode_spell(server_py, spec_path):
    """The other spellings Windows gives a drive root (S5): an administrative share of this PC or of
    another machine, a device path; the file sqlite3.connect may create; named_by_config and
    guard_write through them; the hook called directly with them; and real opens through three of
    them. Every case and its answer comes from the parent (spec_path). Every real open goes to a probe
    whose parent does not exist; the hook is otherwise called directly, so no other host is reached."""
    companion = setup(server_py)
    pf = load("pcfolders", companion)
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    res = {"test_mode": bool(pf.test_mode()), "installed": bool(pf.install_guard_hook())}
    res["roots"] = [pf.real_root_of(c[1]) for c in spec["roots"]]
    sq = getattr(pf, "_sqlite_file", None)
    res["sqlite"] = [(sq(c[0].encode("utf-8") if c[1] else c[0]) if sq else None) for c in spec["sqlite"]]
    res["named"] = [bool(pf.named_by_config(c[1], c[2])) for c in spec["named"]]
    guard = []
    for c in spec["guard"]:
        try:
            pf.guard_write(c[1], c[2], "write")
            guard.append("allowed")
        except pf.RealRootRefused:
            guard.append("refused")
        except BaseException as e:              # noqa: BLE001
            guard.append(type(e).__name__)
    res["guard"] = guard
    # The hook itself, called directly under a recorder: what it answers, and that it raises no audit
    # event of its own on these arguments (a host test that looked a name up would).
    hook = (getattr(pf, "_STATE", None) or {}).get("hook")
    wo = os.O_WRONLY | os.O_CREAT
    events, on, direct = [], [False], []

    def rec(event, args):
        if on[0]:
            events.append(event)
    sys.addaudithook(rec)
    for c in spec["direct"]:
        event, paths = c[1], c[2]
        if event == "open":
            args = (paths[0], "w", wo)
        elif event == "sqlite3.connect":
            args = (paths[0].encode("utf-8"),)  # the event gives `database` as bytes (3.10, measured)
        else:
            args = tuple(paths)
        if hook is None:
            direct.append("no hook")
            continue
        on[0] = True
        try:
            hook(event, args)
            direct.append("allowed")
        except pf.RealRootRefused:
            direct.append("refused")
        except BaseException as e:              # noqa: BLE001
            direct.append(type(e).__name__)
        finally:
            on[0] = False
    res["direct"], res["direct_events"] = direct, sorted(set(events))
    res["opens"] = [attempt_what(lambda p=c[1]: open(p, "w")) for c in spec["opens"]]
    out(res)


def mode_frozen(server_py, variant, work, probe):
    """THE INSTALLED APP, simulated: sys.frozen and sys._MEIPASS set before the companion is imported,
    as PyInstaller does, with no PMS_* setting unless the variant names one. Its own audit hook goes
    in FIRST and refuses every write outside `work` (and the probe, whose parent does not exist) and
    every connection and program start, recording each - so the answers below are read without the
    simulated app being able to change anything, whatever the code under test decides."""
    work_key = os.path.normcase(os.path.abspath(work))
    probe_key = os.path.normcase(os.path.abspath(probe))
    seen = {"hooks_added": 0, "writes": [], "reached": []}
    wflags = 0
    for f in ("O_WRONLY", "O_RDWR", "O_CREAT", "O_TRUNC", "O_APPEND"):
        wflags |= getattr(os, f, 0)
    writes = {"os.rename", "os.mkdir", "os.remove", "os.rmdir", "os.truncate", "os.utime", "os.chmod",
              "os.link", "os.symlink", "shutil.copyfile", "shutil.copytree", "shutil.move", "shutil.rmtree"}
    reach = {"socket.connect", "socket.sendto", "socket.sendmsg", "subprocess.Popen", "os.system",
             "os.startfile", "webbrowser.open"}

    def key(p):
        try:
            return os.path.normcase(os.path.abspath(os.fsdecode(p)))
        except Exception:
            return ""

    def deny(event, args):
        if event == "sys.addaudithook":
            seen["hooks_added"] += 1
            return
        if event in reach:
            seen["reached"].append(event)
            raise OSError(errno.EPERM, "blocked by the frozen simulation: %s" % event)
        if event == "open":
            mode = args[1] if len(args) > 1 else None
            flags = args[2] if len(args) > 2 else 0
            if not ((isinstance(flags, int) and flags & wflags)
                    or (isinstance(mode, str) and any(c in mode for c in "wax+"))):
                return
            paths = [args[0]] if args and not isinstance(args[0], int) and args[0] is not None else []
        elif event in writes:
            paths = [a for a in args if isinstance(a, (str, bytes, os.PathLike))]
        else:
            return
        for p in paths:
            k = key(p)
            if k == work_key or k.startswith(work_key + os.sep) or k == probe_key:
                continue
            seen["writes"].append("%s %s" % (event, os.fsdecode(p) if isinstance(p, bytes) else str(p)))
            raise PermissionError(errno.EACCES, "refused by the frozen simulation: %s" % event, str(p))
    tempfile.gettempdir()           # asked once now: it proves the folder by writing a file into it
    sys.addaudithook(deny)
    os.environ.pop("PMS_RR_PERTURB", None)      # read at the top already; the app must not see it
    sys.frozen = True
    sys._MEIPASS = os.path.join(work, "meipass")
    res = {"variant": variant, "env_before": sorted(k for k in os.environ if k.upper().startswith("PMS_"))}
    try:
        companion = setup(server_py)
        pf = load("pcfolders", companion)
        srv = load("server", companion)
        pl = load("payloads", companion)
    except BaseException as e:                  # noqa: BLE001
        res["import_error"] = "%s: %s" % (type(e).__name__, e)
        res["writes"], res["reached"] = seen["writes"], seen["reached"]
        out(res)
        return
    res["hooks_added"] = seen["hooks_added"]
    res["writes"], res["reached"] = list(seen["writes"]), list(seen["reached"])
    res["env_after"] = sorted(k for k in os.environ if k.upper().startswith("PMS_"))
    res["frozen"] = bool(pf.frozen())
    res["test_mode"] = bool(pf.test_mode())
    res["real_writes_allowed"] = bool(pf.real_writes_allowed())
    res["hook_in_place"] = (getattr(pf, "_STATE", None) or {}).get("hook") is not None
    res["install_again"] = bool(pf.install_guard_hook())
    res["system_drive"] = pf.system_drive()
    res["LIBRARY_ROOT"] = str(srv.LIBRARY_ROOT)
    res["DEFAULT_SRC"] = str(pl.DEFAULT_SRC)
    res["local_paths"] = list(((srv.DEFAULT_CONFIG.get("library") or {}).get("local_paths")) or [])
    res["library_default"] = dict((k, (srv.DEFAULT_CONFIG.get("library") or {}).get(k))
                                  for k in ("local_paths", "main_root", "drives"))
    # WHAT THE INSTALLED APP WALKS (CONTRACT C4.4, C6): its roots, asked the way the scan asks
    # them - reads only (the deny-all hook above refuses anything else).
    res["main_drive"] = pf.main_drive()
    res["games_root"] = pf.games_root(srv.DEFAULT_CONFIG)
    try:
        res["roots"] = [r.get("path") for r in srv.compute_library_roots(srv.DEFAULT_CONFIG)
                        if r.get("state") == "ok" or r.get("source") == "main"]
    except BaseException as e:                  # noqa: BLE001
        res["roots"] = ["error: %s: %s" % (type(e).__name__, e)]
    res["HERE"], res["OWN_DIR"], res["CONFIG_PATH"] = str(srv.HERE), str(srv.OWN_DIR), str(srv.CONFIG_PATH)
    res["exe_dir"] = os.path.dirname(sys.executable)
    res["boot"] = srv.boot_mode_lines(pf.test_mode(), pf.real_writes_allowed(), pf.system_drive(),
                                      (os.environ.get("PMS_SYSTEM_DRIVE") or "").strip())
    sd = os.environ.get("SystemDrive", "C:")[:2] + "\\"
    try:
        pf.guard_write(sd + "Mutant Games\\PS5\\x.pkg", {}, "write")
        res["guard_write"] = "allowed"
    except BaseException as e:                  # noqa: BLE001
        res["guard_write"] = type(e).__name__
    res["may_migrate"] = bool(pf.may_migrate())
    if variant == "test":
        res["probe"] = attempt(lambda: open(probe, "w"))
        res["probe_parent_exists"] = os.path.exists(os.path.dirname(probe))
    out(res)


def mode_unit(server_py):
    companion = setup(server_py)
    pf = load("pcfolders", companion)
    sd = (os.environ.get("SystemDrive") or "C:")[:2] + "\\"
    games, pays = sd + "Mutant Games", sd + "Mutant Payloads & HomeBrews"
    target, ptarget = games + "\\__pms_probe__\\x", pays + "\\__pms_probe__\\x"
    cases = {
        "empty": (target, {}),
        "main_root": (target, {"library": {"main_root": games}}),
        "payloads_root": (ptarget, {"payloads": {"root": pays}}),
        "drive_main_root": (target, {"library": {"main_root": sd}}),
        "drive_payloads_root": (target, {"payloads": {"root": sd}}),
        "drive_local_paths": (target, {"library": {"local_paths": [sd]}}),
        "default_local_paths": (target, {"library": {"local_paths": [games]}}),
        "temp_path": (os.path.join(tempfile.gettempdir(), "pms-rr-not-a-real-folder", "x"), {}),
    }
    res = {"test_mode": bool(pf.test_mode())}
    for k, (p, cfg) in cases.items():
        try:
            pf.guard_write(p, cfg, "write")
            res[k] = "allowed"
        except pf.RealRootRefused:
            res[k] = "refused"
        except BaseException as e:               # noqa: BLE001
            res[k] = type(e).__name__
    out(res)


def mode_wiring(server_py, module, probe):
    companion = setup(server_py)
    m = load(module, companion)
    res = {"pid": os.getpid(), "tempdir": tempfile.gettempdir(),
           "env_config": os.environ.get("PMS_CONFIG") or ""}
    res["probe"] = attempt(lambda: open(probe, "w"))
    res["probe_parent_exists"] = os.path.exists(os.path.dirname(probe))
    if module == "server":
        for k in ("CONFIG_PATH", "LIBRARY_ROOT", "CACHE_DIR"):
            res[k] = str(getattr(m, k, ""))
    else:
        res["DEFAULT_SRC"] = str(getattr(m, "DEFAULT_SRC", ""))
        try:
            res["source_root"] = str(m.source_root({}))
        except Exception as e:                   # noqa: BLE001
            res["source_root"] = "error: %r" % (e,)
    out(res)


def mode_trap(server_py, paths):
    companion = setup(server_py)
    srv = load("server", companion)
    pm = sys.modules.get("pkg_meta") or load("pkg_meta", companion)
    res = {}
    for p in paths:
        fn = os.path.basename(p)
        # REWRITTEN 4.0.0: the trap asks the one rename planner the library's renamer asks
        # (plan_pkg_rename, CONTRACT A5), with meta None for a header that cannot be read - as the
        # renamer passes it. 3.99.5 asked safe_pkg_filename, which 4.0.0 only calls for rules 2/3b.
        with open(p, "rb") as fh:
            hdr = pm.read_header(fh, os.path.getsize(p))
        meta = pm.parse_pkg(p) if hdr is not None else None
        try:
            plan = getattr(srv, "plan_pkg_rename", None)
            new = plan(meta, fn, os.listdir(os.path.dirname(p) or ".")) if plan else \
                srv.safe_pkg_filename(meta or {}, fn)
        except Exception as e:                   # noqa: BLE001
            new = "error: %r" % (e,)
        res[fn] = {"title_id": (meta or {}).get("title_id") or "", "renamed_to": new}
    out(res)


if __name__ == "__main__":
    mode, rest = sys.argv[1], sys.argv[2:]
    if mode == "sandbox-server":
        mode_sandbox_server(rest[0], rest[1], rest[2] if len(rest) > 2 else "")
    elif mode == "sandbox-test":
        mode_sandbox_test(rest[0])
    elif mode == "hook":
        mode_hook(rest[0], rest[1], rest[2], rest[3], rest[4], rest[5])
    elif mode == "spell":
        mode_spell(rest[0], rest[1])
    elif mode == "frozen":
        mode_frozen(rest[0], rest[1], rest[2], rest[3])
    elif mode == "unit":
        mode_unit(rest[0])
    elif mode == "wiring":
        mode_wiring(rest[0], rest[1], rest[2])
    elif mode == "trap":
        mode_trap(rest[0], rest[1:])
    else:
        out({"error": "unknown mode %s" % mode})
'''


CHILD_FILE = "tools/test_real_roots.py#child"      # how a perturbation names the child's text


def write_child(folder):
    """Write the child script into `folder` (a temporary folder) and return its path."""
    text = CHILD_SOURCE
    for p in ACTIVE:
        if p["file"] == CHILD_FILE:
            n = text.count(p["old"])
            if n != 1:
                raise PerturbMiss("%s: the text to break occurs %d times, not once" % (CHILD_FILE, n))
            text = text.replace(p["old"], p["new"])
            APPLIED.add(CHILD_FILE)
    path = os.path.join(folder, "pms_rr_child.py")
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return path


def child_base_env():
    """This process's environment for a child: no PMS_* setting inherited (each child is given exactly
    the ones it needs), no proxy (a proxy on 127.0.0.1 would carry a request anywhere), no bytecode
    written beside the companion."""
    env = {k: v for k, v in os.environ.items()
           if not k.upper().startswith("PMS_")
           and k.lower() not in ("http_proxy", "https_proxy", "all_proxy", "ftp_proxy")}
    env["no_proxy"] = env["NO_PROXY"] = "*"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if ACTIVE:
        env["PMS_RR_PERTURB"] = json.dumps(ACTIVE)
    return env


def level1_env():
    """A level-1 child: nothing but what Windows itself needs - no PMS_* setting of any kind."""
    keep = ("SystemRoot", "SYSTEMROOT", "SystemDrive", "SYSTEMDRIVE", "TEMP", "TMP", "USERPROFILE",
            "WINDIR")
    env = {k: os.environ[k] for k in keep if k in os.environ}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if ACTIVE:
        env["PMS_RR_PERTURB"] = json.dumps(ACTIVE)
    return env


def drop_test_dir(pid):
    """Remove <tempdir>\\pms-test-<pid>, the folder a test-mode companion made for itself. It removes
    it at exit - but a companion a test TERMINATES never reaches its exit handlers."""
    d = os.path.join(tempfile.gettempdir(), "pms-test-%d" % int(pid))
    if os.path.isdir(d) and not _looks_real(d):
        shutil.rmtree(d, ignore_errors=True)


def run_child(child, args, env, timeout=180):
    """Run a child mode; returns (json or None, output text)."""
    try:
        p = subprocess.run([sys.executable, "-B", child] + list(args), cwd=os.path.dirname(child),
                           env=env, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="replace")
        text = (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired as e:
        return None, "timed out: %s" % ((e.stdout or "")[-400:] if isinstance(e.stdout, str) else "")
    _note_applied(text)
    for line in reversed(text.splitlines()):
        if line.startswith("@@RR@@"):
            try:
                return json.loads(line[6:]), text
            except ValueError:
                break
    return None, text


def _note_applied(text):
    for line in text.splitlines():
        if line.startswith("@@RR-APPLIED@@"):
            APPLIED.add(line[len("@@RR-APPLIED@@"):].strip())


def _tail(text, n=600):
    t = (text or "").strip()
    return t[-n:].replace("\n", " | ")


def _probe_path():
    p = os.path.join(TRUE_SYSTEM_DRIVE, "Mutant Shop", "__pms_probe_%s__" % uuid.uuid4().hex, "x")
    if os.path.exists(os.path.dirname(p)):
        raise SystemExit("the probe folder %s exists - refusing to write anything" % os.path.dirname(p))
    return p


def _norm(p):
    return os.path.normcase(os.path.abspath(p or ""))


def _under(p, root):
    a, b = _norm(p), _norm(root).rstrip("\\/")
    return a == b or a.startswith(b + os.sep)


# The real folders, for reading the companion's ANSWERS only (pcfolders.real_root_of is what the code
# under test uses; this gate deliberately imports nothing of the companion into its own process).
_REAL_RX = re.compile(r"^[a-z]:\\(mutant shop|mutant games|mutant payloads & homebrews)(\\|$)")


def _looks_real(p):
    return bool(_REAL_RX.match(_norm(p)))


# --------------------------------------------------------------------------------------------- #
# Synthetic PS4 packages with a READABLE param.sfo (the renamer never renames an unreadable one).   #
# --------------------------------------------------------------------------------------------- #
def _sfo(entries):
    keys, data, index = b"", b"", b""
    for k, v in entries:
        ko = len(keys)
        keys += k.encode("ascii") + b"\0"
        raw = v.encode("utf-8") + b"\0"
        mx = (len(raw) + 3) & ~3
        index += struct.pack("<HHIII", ko, 0x0204, len(raw), mx, len(data))
        data += raw.ljust(mx, b"\0")
    keys = keys.ljust((len(keys) + 3) & ~3, b"\0")
    key_tbl = 0x14 + len(index)
    data_tbl = key_tbl + len(keys)
    return b"\0PSF" + struct.pack("<IIII", 0x101, key_tbl, data_tbl, len(entries)) + index + keys + data


def ps4_package(title, tid, size=0x8000):
    """A PS4 CNT package that pkg_meta.parse_pkg reads: one entry, param.sfo (0x1000)."""
    cid = ("UP9999-%s_00-PMSREALROOTS%s" % (tid, "0" * 16))[:36]
    sfo = _sfo([("APP_VER", "01.00"), ("CATEGORY", "gd"), ("CONTENT_ID", cid), ("TITLE", title),
                ("TITLE_ID", tid), ("VERSION", "01.00")])
    buf = bytearray(size)
    struct.pack_into(">I", buf, 0, 0x7F434E54)
    struct.pack_into(">I", buf, 0x10, 1)              # entry count
    struct.pack_into(">I", buf, 0x18, 0x2000)         # entry table
    buf[0x40:0x40 + len(cid)] = cid.encode("ascii")
    struct.pack_into(">IIIIII", buf, 0x2000, 0x1000, 0, 0, 0, 0x3000, len(sfo))
    buf[0x3000:0x3000 + len(sfo)] = sfo
    return bytes(buf)


TRAP_UNSAFE = os.path.join("Mutant Games", "PS5", "Bad Name (CUSA00001).pkg")
TRAP_SAFE = os.path.join("Mutant Games", "PS4", "Safe_Name.pkg")
TRAP_ELF = os.path.join("Mutant Payloads & HomeBrews", "Payloads", "PS5", "x", "y.elf")


def build_fake_drive(fake):
    files = {TRAP_UNSAFE: ps4_package("Bad Name", "CUSA00001"),
             TRAP_SAFE: ps4_package("Safe Name", "CUSA00002"),
             TRAP_ELF: b"\x7fELF\x02\x01\x01" + b"\0" * 57 + b"pms-real-roots-probe\0"}
    for rel, blob in files.items():
        p = os.path.join(fake, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(blob)
    old = time.time() - 2 * 3600                       # aged: nothing looks "still being written"
    for dp, dn, fn in sorted(os.walk(fake), key=lambda x: -len(x[0])):
        for n in fn:
            os.utime(os.path.join(dp, n), (old, old))
        os.utime(dp, (old, old))
    return {k: os.path.join(fake, k) for k in files}


def listing(root):
    """Every file and folder under root: (kind, size, mtime_ns). Folders included, so a file made and
    removed again still shows (its folder's mtime moved)."""
    out = {}
    for dp, dn, fn in os.walk(root):
        for n in dn + fn:
            p = os.path.join(dp, n)
            st = os.lstat(p)
            isdir = os.path.isdir(p)
            out[os.path.relpath(p, root)] = ("d" if isdir else "f", 0 if isdir else st.st_size,
                                             st.st_mtime_ns)
    out["."] = ("d", 0, os.stat(root).st_mtime_ns)
    return out


def listing_diff(a, b):
    out = []
    for k in sorted(set(a) | set(b)):
        if k not in b:
            out.append("removed " + k)
        elif k not in a:
            out.append("created " + k)
        elif a[k] != b[k]:
            out.append("changed " + k)
    return out


# --------------------------------------------------------------------------------------------- #
# STATIC                                                                                          #
# --------------------------------------------------------------------------------------------- #
SPAWN_FUNCS = ("Popen", "run", "call", "check_call", "check_output")


def _consts(node):
    return [n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str)]


def _names(node):
    return set(n.id for n in ast.walk(node) if isinstance(n, ast.Name))


_SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)


def _own_nodes(scope):
    """The nodes of one scope - never descending into a function, class or lambda inside it."""
    stack = list(ast.iter_child_nodes(scope))
    while stack:
        n = stack.pop()
        yield n
        if not isinstance(n, _SCOPES):
            stack.extend(ast.iter_child_nodes(n))


def _assignments(nodes):
    """{name: [value nodes]} for every plain `name = value` among these nodes."""
    out = {}
    for n in nodes:
        if isinstance(n, ast.Assign):
            for t in n.targets:
                if isinstance(t, ast.Name):
                    out.setdefault(t.id, []).append(n.value)
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.value is not None:
            out.setdefault(n.target.id, []).append(n.value)
    return out


def _server_names(assigns):
    """Names whose value is (or is built from) a path ending in server.py."""
    names = set()
    for _ in range(4):
        for name, vals in assigns.items():
            if name in names:
                continue
            for v in vals:
                if any(c.endswith("server.py") for c in _consts(v)) or (_names(v) & names):
                    names.add(name)
                    break
    return names


def _cmd_elems(a0, assigns, depth=0):
    """The elements of a command list: a literal list or tuple, the literal left side of `[...] + x`
    (what is appended is arguments, not the program), or the list a name holds in this scope."""
    if isinstance(a0, (ast.List, ast.Tuple)):
        return list(a0.elts)
    if isinstance(a0, ast.BinOp):
        return _cmd_elems(a0.left, assigns, depth)
    if isinstance(a0, ast.Name) and depth < 3:
        out = []
        for v in assigns.get(a0.id, []):
            out += _cmd_elems(v, assigns, depth + 1)
        return out
    return [a0]


def spawn_calls(tree):
    """[(call, assignments in its scope)] for every subprocess call whose command names server.py -
    as the program, or as the companion a child is told to start. A file passed to another program
    after `+` (pyflakes over a list of sources) is not a start."""
    mod_nodes = list(_own_nodes(tree))
    mod_assigns = _assignments(mod_nodes)
    scopes = [(tree, mod_nodes)] + [(f, list(_own_nodes(f))) for f in ast.walk(tree)
                                    if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))]
    calls = []
    for scope, nodes in scopes:
        assigns = dict(mod_assigns)
        if scope is not tree:
            assigns.update(_assignments(nodes))
        names = _server_names(assigns)
        for n in nodes:
            if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                    and n.func.attr in SPAWN_FUNCS and n.args):
                continue
            for e in _cmd_elems(n.args[0], assigns):
                if any(c.endswith("server.py") for c in _consts(e)) or (_names(e) & names):
                    calls.append((n, assigns, nodes))
                    break
    return calls


def _pairs(node):
    """(key, value) pairs a piece of code sets: keyword args, dict literals, name["K"] = v."""
    out = []
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            for kw in n.keywords:
                if kw.arg:
                    out.append((kw.arg, kw.value))
        elif isinstance(n, ast.Dict):
            for k, v in zip(n.keys, n.values):
                if isinstance(k, ast.Constant) and isinstance(k.value, str):
                    out.append((k.value, v))
    return out


def _env_pairs(call, assigns, nodes):
    """What the env= of this call sets, resolved in the call's own scope; None with no env=."""
    env = None
    for kw in call.keywords:
        if kw.arg == "env":
            env = kw.value
    if env is None:
        return None
    pairs = _pairs(env)
    for name in _names(env):
        for v in assigns.get(name, []):
            pairs += _pairs(v)
        for n in nodes:                              # name["K"] = v, in the same scope
            if isinstance(n, ast.Assign):
                for t in n.targets:
                    if (isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name)
                            and t.value.id == name and isinstance(t.slice, ast.Constant)):
                        pairs.append((t.slice.value, n.value))
    return pairs


def _is_const(v, want):
    return isinstance(v, ast.Constant) and v.value == want


def spawner_problems(text, name, live=False, dangerous_on_purpose=False):
    """What is wrong with how this file starts the companion ([] when nothing, or it starts none)."""
    tree = ast.parse(text)
    calls = spawn_calls(tree)
    if not calls:
        return None
    bad = []
    for c, assigns, nodes in calls:
        pairs = _env_pairs(c, assigns, nodes)
        if pairs is None:
            bad.append("line %d starts server.py with no env=" % c.lineno)
            continue
        keys = set(k for k, _ in pairs)
        if not any(k == "PMS_TEST_MODE" and _is_const(v, "1") for k, v in pairs):
            bad.append("line %d: no PMS_TEST_MODE=\"1\"" % c.lineno)
        if "PMS_CONFIG" not in keys:
            bad.append("line %d: no PMS_CONFIG" % c.lineno)
        if dangerous_on_purpose and "PMS_SYSTEM_DRIVE" not in keys:
            bad.append("line %d: the dangerous config without a fake system drive" % c.lineno)
        if not live and "sandbox-server" not in _consts(c.args[0]):
            bad.append("line %d: server.py started outside the sandbox" % c.lineno)
    if not dangerous_on_purpose:
        dicts = [n for n in ast.walk(tree) if isinstance(n, ast.Dict)]

        def keyed(d, k):
            for kk, vv in zip(d.keys, d.values):
                if isinstance(kk, ast.Constant) and kk.value == k:
                    return vv
            return None
        lib_ok = any(keyed(d, "main_root") is not None and isinstance(keyed(d, "local_paths"), ast.List)
                     and not keyed(d, "local_paths").elts for d in dicts)
        pay_ok = any(isinstance(keyed(d, "payloads"), ast.Dict) and keyed(keyed(d, "payloads"), "root")
                     is not None for d in dicts)
        tmp_ok = "tempfile" in _names(tree)
        if not lib_ok:
            bad.append("no library {main_root, local_paths: []}")
        if not pay_ok:
            bad.append("no payloads {root}")
        if not tmp_ok:
            bad.append("its roots are not made with tempfile")
    return bad


# The tools that start the companion on a DANGEROUS config on purpose, each on a fake system drive
# inside the temporary folder (the spawner rule then requires PMS_SYSTEM_DRIVE): this gate's own
# dynamic part ("library": {}), and the end-to-end migration test (CONTRACT Tests (C): the config of a
# 3.99.5 PC - local_paths naming the fake drive's Mutant Games, no payloads - with
# PMS_ALLOW_MIGRATION=1, which pcfolders honours only for a drive inside the temporary folder).
DANGEROUS_ON_PURPOSE = ("tools/test_real_roots.py", "tools/test_migration_e2e.py")


_SPAWN_GOOD = '''
import json, os, subprocess, sys, tempfile
D = tempfile.mkdtemp()
SERVER = os.path.join("x", "companion", "server.py")
json.dump({"library": {"main_root": D, "local_paths": []}, "payloads": {"root": D}}, open("c", "w"))
subprocess.Popen([sys.executable, "child.py", "sandbox-server", "loopback", SERVER],
                 env=dict(os.environ, PMS_TEST_MODE="1", PMS_CONFIG="c"))
'''
_SPAWN_NO_ENV = _SPAWN_GOOD.replace(',\n                 env=dict(os.environ, PMS_TEST_MODE="1", PMS_CONFIG="c")', "")
_SPAWN_NO_TEST = _SPAWN_GOOD.replace('PMS_TEST_MODE="1", ', "")
_SPAWN_SHAPE = _SPAWN_GOOD.replace('{"main_root": D, "local_paths": []}', "{}")
_SPAWN_BARE = _SPAWN_GOOD.replace('"child.py", "sandbox-server", "loopback", ', "")
_NOT_A_SPAWNER = '''
import importlib.util, os, subprocess, sys
spec = importlib.util.spec_from_file_location("s", os.path.join("companion", "server.py"))
subprocess.run([sys.executable, "make_fixtures.py"])
files = [os.path.join("companion", "server.py")]
subprocess.run([sys.executable, "-m", "pyflakes"] + files)


def a():
    path = os.path.join("companion", "server.py")
    return open(path).read()


def b(tool):
    path = os.path.join("tools", tool)
    subprocess.run([sys.executable, path])
'''
_SPAWN_IN_FUNCTION = '''
import os, subprocess, sys


def start(cmd_env):
    path = os.path.join("companion", "server.py")
    subprocess.Popen([sys.executable, path])
'''

# Every importer of the companion outside tools/, and its level (C0.1). Level 1: a run that is not the
# installed exe; the guard is installed by the import itself, so a write under a real folder is refused.
EXPECTED_IMPORTERS = {
    "companion/server.py": "level 1 from source (the app itself, importing payloads); only the "
                           "installed exe outside test mode writes the real folders",
    "companion/doctor.py": "level 1: reads the real folders to describe them; a rename there is refused "
                           "by the guard (its scan runs with rename=False)",
    "companion/deploy.py": "level 1: reads the config (load_config) to deploy the PS5 payload",
    "companion/updates.py": "level 1 (4.0.1): the Updates folder, imported by server.py; every write and removal "
                            "goes through pcfolders.guard_write, so only the installed exe outside test mode "
                            "touches the real folder",
}
_SKIP_DIRS = {".git", "tools", "internal", "release", "node_modules", "__pycache__", "build", "dist",
              ".cache"}


def companion_imports(text):
    """The companion modules a file imports: import server/payloads, from server import ..., or a load
    of server.py/payloads.py by path."""
    tree = ast.parse(text)
    hits = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.split(".")[0] in ("server", "payloads"):
                    hits.add(a.name.split(".")[0])
        elif isinstance(n, ast.ImportFrom):
            if n.level == 0 and n.module and n.module.split(".")[0] in ("server", "payloads"):
                hits.add(n.module.split(".")[0])
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in (
                "spec_from_file_location", "run_path", "import_module", "SourceFileLoader"):
            for c in _consts(n):
                if c in ("server", "payloads") or c.endswith(("server.py", "payloads.py")):
                    hits.add("server" if "server" in c else "payloads")
    return hits


def _lift(text, names, ns):
    """Run only the named top-level functions and assignments of a file, in the namespace given."""
    tree = ast.parse(text)
    keep = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            keep.append(node)
        elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names
                                                  for t in node.targets):
            keep.append(node)
    exec(compile(ast.Module(body=keep, type_ignores=[]), "<lifted>", "exec"), ns)
    return [n for n in names if n not in ns]


# A two-console LIVE suite against a TEST-MODE companion (it sweeps nothing, follows
# nothing and asks only the addresses its config names). Such a suite can pass only when every config
# it writes names both consoles and nothing in it waits for the companion to discover one: the old
# SUITE 1 of test_fleet_two_consoles.py configured a PS5 alone and waited for discovery to add the
# PS4, which a test companion never does - red by construction, and nothing offline said so.
FLEET_PROBE_IPS = ("192.0.2.5", "192.0.2.4")       # TEST-NET-1: what suite_configs is asked with


def fleet_problems(text):
    """What makes a two-console suite unable to pass against a test-mode companion ([] when nothing)."""
    tree = ast.parse(text)
    bad = []
    for n in ast.walk(tree):
        name = (n.id if isinstance(n, ast.Name) else n.attr if isinstance(n, ast.Attribute)
                else n.name if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) else "")
        if "discover" in name.lower():
            bad.append("line %d: %s - a test-mode companion discovers nothing" % (n.lineno, name))
    for n in ast.walk(tree):
        # every literal list of console entries names both platforms
        if isinstance(n, ast.List) and n.elts and all(isinstance(e, ast.Dict) for e in n.elts):
            plats = set()
            for d in n.elts:
                for k, v in zip(d.keys, d.values):
                    if _is_const(k, "platform") and isinstance(v, ast.Constant):
                        plats.add(v.value)
            if plats and plats != {"ps4", "ps5"}:
                bad.append("line %d: a console list naming only %s" % (n.lineno, ", ".join(sorted(plats))))
        # write_cfg gets a suite's own list and both address fields, never a list written inline
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "write_cfg":
            if any(isinstance(a, ast.List) for a in n.args):
                bad.append("line %d: write_cfg with a console list written inline" % n.lineno)
            if len(n.args) + len(n.keywords) < 3:
                bad.append("line %d: write_cfg without both address fields" % n.lineno)
    ns = {}
    missing = _lift(text, ["DEAD_IP", "suite_configs"], ns)
    if "suite_configs" in missing:
        return bad + ["no suite_configs(ps5_ip, ps4_ip)"]
    try:
        suites = list(ns["suite_configs"](*FLEET_PROBE_IPS))
    except Exception as e:                       # noqa: BLE001
        return bad + ["suite_configs raised %r" % (e,)]
    if not suites:
        bad.append("suite_configs names no suite")
    for s in suites:
        try:
            name, consoles, ps5_ip, ps4_ip = s
            by = dict((c.get("platform"), c) for c in consoles)
        except Exception:                        # noqa: BLE001
            bad.append("a suite that is not (name, consoles, ps5_ip, ps4_ip): %r" % (s,))
            continue
        if len(consoles) != 2 or set(by) != {"ps4", "ps5"}:
            bad.append("%s names %s - both consoles, or the test companion never meets one"
                       % (name, ", ".join(sorted(str(p) for p in by)) or "no console"))
        elif not (ps5_ip and ps4_ip and by["ps5"].get("ip") == ps5_ip and by["ps4"].get("ip") == ps4_ip):
            bad.append("%s: ps5_ip/ps4_ip (%s, %s) are not the two entries' addresses" % (name, ps5_ip, ps4_ip))
    return bad


_FLEET_GOOD = '''
DEAD_IP = "10.0.0.250"


def suite_configs(ps5_ip, ps4_ip):
    return [("S1", [{"id": "ps5", "ip": DEAD_IP, "platform": "ps5"},
                    {"id": "ps4", "ip": ps4_ip, "platform": "ps4"}], DEAD_IP, ps4_ip)]


def write_cfg(consoles, ps5_ip, ps4_ip):
    pass


for _n, _c, _a, _b in suite_configs("x", "y"):
    write_cfg(_c, _a, _b)
'''
_FLEET_ONE = _FLEET_GOOD.replace(',\n                    {"id": "ps4", "ip": ps4_ip, "platform": "ps4"}', "")
_FLEET_WAITS = _FLEET_GOOD + "cons = await_discovery(2)\n"
_FLEET_INLINE = _FLEET_GOOD + 'write_cfg([{"id": "ps5", "ip": "a", "platform": "ps5"}], "a")\n'


def section_static(tmp):
    print("\n-- static")
    # 1. the spawner rule, with its controls
    check("static: the spawner rule flags a spawn with no env (control)",
          spawner_problems(_SPAWN_NO_ENV, "control"))
    check("static: the spawner rule flags a spawn without PMS_TEST_MODE=\"1\" (control)",
          spawner_problems(_SPAWN_NO_TEST, "control"))
    check("static: the spawner rule flags \"library\": {} (control)",
          spawner_problems(_SPAWN_SHAPE, "control"))
    check("static: the spawner rule flags server.py started outside the sandbox (control)",
          spawner_problems(_SPAWN_BARE, "control"))
    check("static: the spawner rule passes a correct start (control)",
          spawner_problems(_SPAWN_GOOD, "control") == [], spawner_problems(_SPAWN_GOOD, "control"))
    check("static: the spawner rule ignores loading, linting or a same-named variable elsewhere (control)",
          spawner_problems(_NOT_A_SPAWNER, "control") is None)
    check("static: the spawner rule follows a name inside its function (control)",
          bool(spawner_problems(_SPAWN_IN_FUNCTION, "control")))

    found = {}
    for dp, dn, fn in os.walk(HERE):
        dn[:] = [d for d in dn if d != "__pycache__"]
        for f in sorted(fn):
            if not f.endswith(".py"):
                continue
            rel = os.path.relpath(os.path.join(dp, f), ROOT).replace("\\", "/")
            text = src(rel)
            live = bool(re.match(r"^\ufeff?# LIVE\b", text))
            probs = spawner_problems(text, rel, live=live,
                                     dangerous_on_purpose=(rel in DANGEROUS_ON_PURPOSE))
            if probs is not None:
                found[rel] = (live, probs)
    want = {"tools/test_psn_blocker.py", "tools/test_fleet_two_consoles.py", "tools/test_real_roots.py",
            "tools/test_migration_e2e.py"}
    check("static: the rule finds every tool known to start the companion", want <= set(found),
          "found %s" % ", ".join(sorted(found)))
    for rel in sorted(found):
        live, probs = found[rel]
        env_probs = [p for p in probs if "PMS_" in p or "env=" in p or "dangerous" in p]
        check("static: %s starts the companion in test mode on its own config" % rel,
              not env_probs, "; ".join(env_probs))
        if rel not in DANGEROUS_ON_PURPOSE:
            shape = [p for p in probs if p.startswith(("no library", "no payloads", "its roots"))]
            check("static: %s names temporary roots (main_root, local_paths [], payloads.root)" % rel,
                  not shape, "; ".join(shape))
        if not live:
            out = [p for p in probs if "outside the sandbox" in p]
            check("static: %s starts it inside the sandbox (no console reachable)" % rel,
                  not out, "; ".join(out))

    # 2. importers of the companion outside tools/
    check("static: the importer rule sees `from server import ...` (control)",
          companion_imports("import os\nfrom server import load_config\n") == {"server"})
    check("static: the importer rule sees a load of payloads.py by path (control)",
          companion_imports("import runpy\nrunpy.run_path('companion/payloads.py')\n") == {"payloads"})
    seen = {}
    for dp, dn, fn in os.walk(ROOT):
        rel_dp = os.path.relpath(dp, ROOT).replace("\\", "/")
        dn[:] = [d for d in dn if d not in _SKIP_DIRS and not (rel_dp == "." and d == "tools")]
        for f in fn:
            if f.endswith(".py"):
                rel = os.path.relpath(os.path.join(dp, f), ROOT).replace("\\", "/")
                try:
                    hits = companion_imports(src(rel))
                except SyntaxError:
                    continue
                if hits:
                    seen[rel] = hits
    unlisted = sorted(set(seen) - set(EXPECTED_IMPORTERS))
    check("static: every importer of the companion outside tools/ is listed with its level",
          not unlisted and set(seen) >= {"companion/doctor.py"},
          "unlisted: %s; seen: %s" % (", ".join(unlisted) or "none", ", ".join(sorted(seen))))
    for rel in sorted(set(EXPECTED_IMPORTERS) - set(seen)):
        print("  [ .. ] %s is listed but no longer imports the companion" % rel)

    # 3. the LIVE marks
    fleet = src("tools/test_fleet_two_consoles.py")
    check("static: tools/test_fleet_two_consoles.py is marked # LIVE (it talks to both consoles)",
          bool(re.match(r"^# LIVE\b", fleet)), fleet.splitlines()[0][:60] if fleet else "")
    # ...and it can pass against the test-mode companion it starts (O3).
    check("static: the fleet rule passes a suite that names both consoles (control)",
          fleet_problems(_FLEET_GOOD) == [], fleet_problems(_FLEET_GOOD))
    check("static: the fleet rule flags a suite that leaves a console out (control)",
          len(fleet_problems(_FLEET_ONE)) >= 2, fleet_problems(_FLEET_ONE))
    check("static: the fleet rule flags a wait on discovery (control)",
          any("await_discovery" in p for p in fleet_problems(_FLEET_WAITS)), fleet_problems(_FLEET_WAITS))
    check("static: the fleet rule flags a console list written inline (control)",
          any("inline" in p for p in fleet_problems(_FLEET_INLINE)), fleet_problems(_FLEET_INLINE))
    probs = fleet_problems(fleet)
    check("static: tools/test_fleet_two_consoles.py names both consoles in every config and waits on no "
          "discovery (a test companion sweeps nothing - O3)", not probs, "; ".join(probs))

    # 4. ready_check runs this first, stops when it is red, gives every test PMS_TEST_MODE=1 and
    #    never starts a # LIVE test - its own functions, lifted out and run against stubs.
    rc = src("tools/ready_check.py")
    calls = []

    class _Done(object):
        def __init__(self, rc=0):
            self.returncode, self.stdout, self.stderr = rc, "ok\n", ""

    fake_env = {"PATH": "x", "PMS_CONFIG": "c:\\somebody's\\config.json", "PMS_SYSTEM_DRIVE": "c:\\x",
                "PMS_ALLOW_MIGRATION": "1", "PMS_RENAME_START_S": "0", "PMS_PAYLOAD_SRC": "c:\\y",
                "PMS_RR_PERTURB": "[]",
                # 4.0.0: a source override or a partial run left in the shell
                "PMS_PLDMGR_ONLY": "7", "PMS_SERVER_C": "c:\\copy\\server.c", "pms_keep_shared": "c:\\z",
                "PMS_LIVE": "1", "PMS_GITHUB_TOKEN": "t"}
    ns = {"io": io, "re": re, "print": lambda *a, **k: None,
          "os": types.SimpleNamespace(environ=fake_env, path=os.path),
          "sys": types.SimpleNamespace(executable="python"),
          "subprocess": types.SimpleNamespace(run=lambda cmd, **kw: (calls.append((cmd, kw)), _Done())[1]),
          "HERE": tmp, "rec": lambda *a, **k: None, "R": "", "X": ""}
    missing = _lift(rc, ["_SCRUB_ENV", "_PASS_ENV", "_LIVE_RE", "OFFLINE_TOOLS", "_child_env", "_is_live", "run_tool",
                         "run_offline_tools"], ns)
    check("static: ready_check has its runner (OFFLINE_TOOLS, run_tool, _child_env, _is_live, "
          "run_offline_tools)", not missing, "missing: %s" % ", ".join(missing))
    if missing:
        return
    tools = list(ns["OFFLINE_TOOLS"])
    check("static: ready_check runs test_real_roots.py first",
          bool(tools) and tuple(tools[0]) == ("test_real_roots.py", []), tools[:1])
    reach = [t for t, _ in tools if t in ("test_fleet_two_consoles.py", "test_job_claim.py")
             or (os.path.isfile(os.path.join(HERE, t)) and re.match(r"^\ufeff?# LIVE\b", src("tools/" + t)))]
    check("static: ready_check lists no test that talks to a console", not reach, ", ".join(reach))
    env = ns["_child_env"]()
    check("static: ready_check gives every test PMS_TEST_MODE=1", env.get("PMS_TEST_MODE") == "1",
          env.get("PMS_TEST_MODE"))
    left = sorted(k for k in ("PMS_CONFIG", "PMS_SYSTEM_DRIVE", "PMS_ALLOW_MIGRATION", "PMS_RENAME_START_S",
                              "PMS_PAYLOAD_SRC", "PMS_RR_PERTURB") if k in env)
    check("static: ... and none of the inherited test settings (PMS_CONFIG, PMS_SYSTEM_DRIVE, ...)",
          not left and env.get("PATH") == "x", "inherited: %s" % ", ".join(left))
    left2 = sorted(k for k in env if k.upper().startswith("PMS_") and k != "PMS_TEST_MODE")
    check("static: ... nor any other PMS_* setting (a source override, PMS_PLDMGR_ONLY, PMS_LIVE) - only the "
          "user's own PMS_GITHUB_TOKEN passes", left2 == ["PMS_GITHUB_TOKEN"], "inherited: %s" % ", ".join(left2))
    cases = {"live.py": "# LIVE - talks to real consoles\nprint(1)\n",
             "bom.py": "\ufeff# LIVE\n",
             "second.py": "# -*- coding: utf-8 -*-\n# LIVE\n",
             "lively.py": "# LIVELY\n",
             "plain.py": "print(1)\n"}
    for name, body in cases.items():
        with io.open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
            f.write(body)
    got = dict((n, bool(ns["_is_live"](os.path.join(tmp, n)))) for n in cases)
    check("static: ready_check reads only the first line for # LIVE",
          got == {"live.py": True, "bom.py": True, "second.py": False, "lively.py": False, "plain.py": False},
          got)
    del calls[:]
    ok, why = ns["run_tool"]("live.py", [])
    check("static: ready_check never starts a # LIVE test", ok is False and not calls, why)
    ok, why = ns["run_tool"]("plain.py", ["--x"])
    check("static: ready_check starts a plain test with PMS_TEST_MODE=1 (control)",
          ok is True and len(calls) == 1 and (calls[0][1].get("env") or {}).get("PMS_TEST_MODE") == "1",
          calls[:1])
    ran = []

    def fake_run(tool, args, verdict):
        ran.append(tool)
        return verdict.get(tool, True), "x"
    seq = (("test_real_roots.py", []), ("a.py", []), ("b.py", []))
    r = ns["run_offline_tools"](seq, lambda t, a: fake_run(t, a, {"test_real_roots.py": False}),
                                lambda *a, **k: None)
    check("static: ready_check runs nothing else after a red real-roots gate",
          r is False and ran == ["test_real_roots.py"], ran)
    del ran[:]
    r = ns["run_offline_tools"](seq, lambda t, a: fake_run(t, a, {}), lambda *a, **k: None)
    check("static: ready_check runs the rest after a green one (control)",
          r is True and ran == ["test_real_roots.py", "a.py", "b.py"], ran)


# --------------------------------------------------------------------------------------------- #
# UNIT, HOOK, WIRING - children                                                                   #
# --------------------------------------------------------------------------------------------- #
def section_unit(tmp, child):
    print("\n-- unit")
    env = dict(child_base_env(), PMS_TEST_MODE="1")
    res, text = run_child(child, ["unit", SERVER_PY], env)
    if res is None or "perturb_error" in res:
        check("unit: guard_write answered", False, (res or {}).get("perturb_error") or _tail(text))
        return
    want = {"empty": "refused", "main_root": "allowed", "payloads_root": "allowed",
            "drive_main_root": "refused", "drive_payloads_root": "refused",
            "drive_local_paths": "refused", "default_local_paths": "refused", "temp_path": "allowed"}
    say = {"empty": "an empty config is refused",
           "main_root": "the exact games folder named as library.main_root is allowed",
           "payloads_root": "the exact payload folder named as payloads.root is allowed",
           "drive_main_root": "the whole drive as main_root authorises nothing",
           "drive_payloads_root": "the whole drive as payloads.root authorises nothing",
           "drive_local_paths": "the whole drive in local_paths authorises nothing",
           "default_local_paths": "the default games folder in local_paths authorises nothing",
           "temp_path": "a temporary path is allowed (control)"}
    check("unit: the child is in test mode", res.get("test_mode") is True)
    for k in want:
        check("unit: %s" % say[k], res.get(k) == want[k], "%s (want %s)" % (res.get(k), want[k]))

    # the trap the dynamic part relies on: readable, and one the renamer WOULD rename
    tdir = os.path.join(tmp, "trap")
    paths = build_fake_drive(tdir)
    res, text = run_child(child, ["trap", SERVER_PY, paths[TRAP_UNSAFE], paths[TRAP_SAFE]], env)
    if res is None or "perturb_error" in res:
        check("unit: the trap packages were read", False, (res or {}).get("perturb_error") or _tail(text))
        return
    bad = res.get(os.path.basename(TRAP_UNSAFE)) or {}
    good = res.get(os.path.basename(TRAP_SAFE)) or {}
    check("unit: the unsafe trap's header is readable", bad.get("title_id") == "CUSA00001", bad)
    check("unit: the renamer would rename the unsafe trap (so the dynamic part can see a rename)",
          bad.get("renamed_to") not in (None, "", os.path.basename(TRAP_UNSAFE))
          and not str(bad.get("renamed_to")).startswith("error"), bad.get("renamed_to"))
    check("unit: Safe_Name.pkg's header is readable", good.get("title_id") == "CUSA00002", good)


def absent_drive():
    """"Q:\\" or another letter that names nothing on this PC - no volume, no subst, no network share,
    not even a remembered one that Windows would reconnect on the first access. "" when every letter
    is taken (the checks that need one then fail, never write)."""
    try:
        import ctypes
        import winreg
        k32 = ctypes.windll.kernel32
        mask = k32.GetLogicalDrives()
    except Exception:
        return ""
    for letter in "QZYXWVUTSRPONMLKJIHGFE":
        root = letter + ":\\"
        if mask & (1 << (ord(letter) - ord("A"))) or root.upper() == TRUE_SYSTEM_DRIVE.upper():
            continue
        if k32.GetDriveTypeW(root) != 1:                # DRIVE_NO_ROOT_DIR: not a root of anything
            continue
        try:
            winreg.CloseKey(winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Network\\" + letter))
            continue                                     # a remembered mapping
        except OSError:
            pass
        if not os.path.exists(root):
            return root
    return ""


# Every write primitive the guard watches (pcfolders._HOOK_EVENTS, the open() write modes, os.open with
# write flags), and what each refusal must name: the event that refused it, not one that came later.
HOOK_OPS = (
    ("open(w)", "write"), ("open(a)", "write"), ("open(xb)", "write"), ("open(r+)", "write"),
    ("os.open(O_CREAT|O_WRONLY)", "write"), ("pathlib touch", "write"),
    ("open(w), forward slashes", "write"), ("open(w), \\\\?\\ prefix", "write"), ("open(w), bytes path", "write"),
    ("os.mkdir", "create"), ("os.makedirs", "create"), ("pathlib mkdir(parents)", "create"),
    ("os.rename into", "rename"), ("os.rename out of", "rename"), ("os.replace into", "rename"),
    ("os.remove", "remove"), ("os.unlink", "remove"), ("os.rmdir", "remove"), ("os.truncate", "truncate"),
    ("os.utime", "change"), ("os.chmod", "change"), ("os.link", "link"), ("os.symlink", "link"),
    ("shutil.copyfile into", "copy into"), ("shutil.copytree", "copy into"), ("shutil.move", "move"),
    ("shutil.rmtree", "remove"), ("sqlite3.connect", "write"), ("sqlite3.connect, file: URI", "write"),
    ("_winapi.CreateJunction", "link"),
)
# Reads are never refused: each reaches the drive and finds nothing (the probe does not exist).
HOOK_READS = ("open(r)", "shutil.copyfile out of")
# Each audit event the guard watches, and the operation above that is refused by it first. A watched
# event missing here has no probe: the coverage check names it, so a new entry in pcfolders'
# _HOOK_EVENTS cannot go unpinned.
HOOK_EVENT_OPS = {
    "open": "open(w)", "os.rename": "os.rename into", "os.mkdir": "os.mkdir", "os.remove": "os.remove",
    "os.rmdir": "os.rmdir", "os.truncate": "os.truncate", "os.utime": "os.utime", "os.chmod": "os.chmod",
    "os.link": "os.link", "os.symlink": "os.symlink", "shutil.copyfile": "shutil.copyfile into",
    "shutil.copytree": "shutil.copytree", "shutil.move": "shutil.move", "shutil.rmtree": "shutil.rmtree",
    "sqlite3.connect": "sqlite3.connect", "_winapi.CreateJunction": "_winapi.CreateJunction",
}


def section_hook(tmp, child):
    print("\n-- hook")
    if any(p.lower() == "tools" for p in _norm(os.path.dirname(child)).split(os.sep)):
        check("hook: the child runs outside any folder named tools", False, child)
        return
    q = absent_drive()
    if not check("hook: a drive letter that names nothing is free for the probes that create parents",
                 bool(q), q or "every letter is in use"):
        return
    for label, env, want_test in (("test mode", dict(child_base_env(), PMS_TEST_MODE="1"), True),
                                  ("level 1", level1_env(), False)):
        probe = _probe_path()
        deep = os.path.join(os.path.dirname(probe), "y", "z")
        qprobe = os.path.join(q, "Mutant Shop", "__pms_probe_%s__" % uuid.uuid4().hex, "x")
        tag = uuid.uuid4().hex[:8]
        tmpf = os.path.join(tmp, "hook-src-%s.txt" % tag)
        srcdir = os.path.join(tmp, "hook-srcdir-%s" % tag)
        os.makedirs(srcdir)
        for p in (tmpf, os.path.join(srcdir, "f.txt")):
            with open(p, "w") as f:
                f.write("x")
        res, text = run_child(child, ["hook", SERVER_PY, probe, tmpf, qprobe, srcdir, deep], env)
        if res is None or "perturb_error" in res:
            check("hook: %s: the child answered" % label, False,
                  (res or {}).get("perturb_error") or _tail(text))
            continue
        check("hook: %s: test_mode() is %s" % (label, want_test), res.get("test_mode") is want_test,
              res.get("test_mode"))
        check("hook: %s: install_guard_hook() put the hook in" % label, res.get("installed") is True,
              res.get("installed"))
        watched = res.get("watched") or []
        unprobed = sorted(set(watched) - set(HOOK_EVENT_OPS))
        check("hook: %s: every event the guard watches is probed here" % label,
              watched and not unprobed, "no probe for: %s" % ", ".join(unprobed) if unprobed else watched)
        ops = res.get("ops") or {}
        for op, what in HOOK_OPS:
            check("hook: %s: %s is refused" % (label, op), ops.get(op) == "RealRootRefused:" + what,
                  "%s (want RealRootRefused:%s)" % (ops.get(op), what))
        for op in HOOK_READS:
            check("hook: %s: %s is let through (a read)" % (label, op), ops.get(op) == "FileNotFoundError",
                  "%s (want FileNotFoundError: it reached the drive)" % ops.get(op))
        check("hook: %s: the hook raises no audit event of its own (it cannot call itself)" % label,
              res.get("hook_events") == [] and res.get("hook_answers") == ["refused", "allowed", "refused",
                                                                          "refused", "refused", "allowed"],
              "events %s, answers %s" % (res.get("hook_events"), res.get("hook_answers")))
        check("hook: %s: nothing was created beside the probes" % label,
              res.get("probe_parent_exists") is False and res.get("deep_parent_exists") is False
              and res.get("q_exists") is False and res.get("tmp_kept") is True,
              "parent exists=%s, %s exists=%s, sources kept=%s"
              % (res.get("probe_parent_exists"), q, res.get("q_exists"), res.get("tmp_kept")))


# --------------------------------------------------------------------------------------------- #
# SPELLINGS - every other name Windows gives a drive root (S5), and the file sqlite may create      #
# --------------------------------------------------------------------------------------------- #
SPELL_GUID = "{3f2504e0-4f89-11d3-9a0c-0305e82c3301}"   # made up: a string cannot map a volume to a letter
SPELL_NOHOST = "pms-no-such-host.invalid"               # never opened: the hook is called directly


def volume_of(root):
    """\\\\?\\Volume{GUID}\\ of a drive root, or "" (GetVolumeNameForVolumeMountPointW - a read)."""
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(260)
        if ctypes.windll.kernel32.GetVolumeNameForVolumeMountPointW(root, buf, 260):
            return buf.value
    except Exception:
        pass
    return ""


def spelling_spec(level, probe, vol, tmp):
    """Every case of the spellings section and what each must answer. The child answers; this file
    judges. `probe` is a <system drive>\\Mutant Shop\\__pms_probe_<uuid>__\\x whose parent does not
    exist, `vol` the system drive's \\\\?\\Volume{GUID}\\ ("" when Windows does not say)."""
    L = TRUE_SYSTEM_DRIVE[0]
    host = socket.gethostname()
    g, zero = SPELL_GUID, "{00000000-0000-0000-0000-000000000000}"
    roots = [
        # The administrative share of THIS PC is the drive itself: folded to the letter.
        ("this PC's share", r"\\localhost\C$\Mutant Games\x", r"C:\Mutant Games"),
        ("this PC's share", r"\\127.0.0.1\c$\Mutant Games\x", r"C:\Mutant Games"),
        ("this PC's share", r"\\?\UNC\localhost\C$\Mutant Games\x", r"C:\Mutant Games"),
        ("this PC's share", r"\\.\UNC\127.0.0.1\d$\Mutant Shop", r"D:\Mutant Shop"),
        ("this PC's share", "//localhost/c$/Mutant Games/x", r"C:\Mutant Games"),
        ("this PC's share", r"\\::1\C$\Mutant Games", r"C:\Mutant Games"),
        ("this PC's share", r"\\[::1]\C$\Mutant Games", r"C:\Mutant Games"),
        ("this PC's share", r"\\0--1.ipv6-literal.net\C$\Mutant Games", r"C:\Mutant Games"),
        ("this PC's share", r"\\[::ffff:127.0.0.1]\C$\Mutant Games", r"C:\Mutant Games"),
        ("this PC's share", r"\\127.0.0.2\C$\MUTANT~1\x", r"C:\MUTANT~1"),
        ("this PC's share", r"\\localhost\C$\x\..\..\Mutant Games\y", r"C:\Mutant Games"),
        ("this PC's share", "\\\\%s\\E$\\Mutant Payloads & HomeBrews\\x" % host, r"E:\Mutant Payloads & HomeBrews"),
        # ...one of ANOTHER machine is that machine's drive root, protected as it is spelled.
        ("another PC's share", r"\\otherpc\C$\Mutant Games\x", r"\\otherpc\C$\Mutant Games"),
        ("another PC's share", r"\\?\UNC\otherpc\e$\Mutant Payloads & HomeBrews\x",
         r"\\otherpc\E$\Mutant Payloads & HomeBrews"),
        ("another PC's share", r"\\10.255.255.1\c$\Mutant Shop.\x", r"\\10.255.255.1\C$\Mutant Shop"),
        # A device path names its volume in a way a string cannot map to a letter: a real folder's
        # name anywhere in it counts.
        ("device path", "\\\\?\\Volume%s\\Mutant Games\\x" % g, "\\\\?\\volume%s\\Mutant Games" % g),
        ("device path", r"\\.\HarddiskVolume3\MUTANT~1\x", r"\\.\harddiskvolume3\MUTANT~1"),
        ("device path", r"\\?\GLOBALROOT\Device\HarddiskVolume3\Mutant Shop",
         r"\\?\globalroot\device\harddiskvolume3\Mutant Shop"),
        ("device path", r"\\?\GLOBALROOT\??\C:\Mutant Games\x", r"\\?\globalroot\??\c:\Mutant Games"),
        ("device path", r"\\?\GLOBALROOT\Device\Mup\localhost\C$\Mutant Games",
         r"\\?\globalroot\device\mup\localhost\c$\Mutant Games"),
        # None of these is a real folder (controls).
        ("not a real folder", r"\\localhost\C$\Mutant Games\..\x", ""),
        ("not a real folder", r"\\localhost\C$", ""),
        ("not a real folder", "\\\\localhost\\C$\\", ""),
        ("not a real folder", r"\\localhost\share\Mutant Games", ""),
        ("not a real folder", r"\\otherpc\C$\x\Mutant Games", ""),
        ("not a real folder", r"\\server\share\Mutant Games", ""),
        ("not a real folder", r"\\.\pipe\pyc-123-4", ""),
        ("not a real folder", "\\\\?\\Volume%s\\Games\\x" % g, ""),
    ]
    if vol:
        roots.append(("device path", vol + "Mutant Shop\\x", vol.lower().rstrip("\\") + "\\Mutant Shop"))
    up = os.environ.get("USERPROFILE", "")
    if up[1:2] == ":":
        # The Desktop behind a share that is not folded and inside a device path: its path below the
        # drive (\users\<name>\desktop) counts wherever it appears.
        dsk, utail = os.path.normpath(os.path.join(up, "Desktop")), up[2:]
        roots += [("Desktop", "\\\\localhost\\%s$%s\\Desktop\\x" % (up[0], utail), dsk),
                  ("Desktop", "\\\\10.255.255.1\\%s$%s\\Desktop\\x" % (up[0], utail), dsk),
                  ("Desktop", "\\\\?\\Volume%s%s\\Desktop\\x" % (zero, utail), dsk),
                  ("not a real folder", "\\\\?\\Volume%s%s\\Desktop2\\x" % (zero, utail), "")]
    # (database, given as bytes, the file sqlite3.connect may create - "" for none)
    sqlite = [(":memory:", False, ""), (":memory:", True, ""), ("", False, ""),
              ("file::memory:?cache=shared", False, ""), ("file:x.db?mode=memory", False, ""),
              ("file:C:/Mutant%20Games/x.db?mode=ro", False, ""),
              ("file:///C:/Mutant%20Games/x.db", False, "C:/Mutant Games/x.db"),
              ("file://localhost/C:/a/b.db?mode=rwc", False, "C:/a/b.db"),
              ("file:C:/x.db?mode=ro&mode=rw", False, "C:/x.db"), ("x.db", False, "x.db"),
              ("C:\\Mutant Shop\\a.db", True, "C:\\Mutant Shop\\a.db"),
              ("FILE:C:/Mutant%20Shop/%C3%A9.db#f", False, "C:/Mutant Shop/\u00e9.db")]
    cfg_c = {"library": {"main_root": r"C:\Mutant Games"}}
    named = [
        ("this PC's share is named by the drive-letter spelling", r"\\localhost\C$\Mutant Games\x", cfg_c, True),
        ("a config naming this PC's share names the drive-letter folder", r"C:\Mutant Games\x",
         {"library": {"main_root": r"\\localhost\C$\Mutant Games"}}, True),
        ("another PC's share is not named by this PC's folder", r"\\otherpc\C$\Mutant Games\x", cfg_c, False),
        ("another PC's share is named only as it is spelled", r"\\otherpc\C$\Mutant Games\x",
         {"library": {"main_root": "\\\\OTHERPC\\c$\\Mutant Games\\"}}, True),
        ("a device path is not named by a drive letter", "\\\\?\\Volume%s\\Mutant Games\\x" % g, cfg_c, False),
    ]
    root_l = L + ":\\Mutant Games"
    cfg_l = {"library": {"main_root": root_l}}
    test = level == "test"
    guard = [
        ("this PC's share of the folder the config names is %s"
         % ("allowed" if test else "refused (a run that is not a test never writes there)"),
         "\\\\localhost\\%s$\\Mutant Games\\x" % L, cfg_l, "allowed" if test else "refused"),
        ("this PC's share with nothing named is refused", "\\\\127.0.0.1\\%s$\\Mutant Games\\x" % L, {}, "refused"),
        ("another machine's share is refused though the config names %s" % root_l,
         "\\\\%s\\%s$\\Mutant Games\\x" % (SPELL_NOHOST, L), cfg_l, "refused"),
        ("a device path is refused though the config names %s" % root_l,
         "\\\\?\\Volume%s\\Mutant Games\\x" % g, cfg_l, "refused"),
    ]
    direct = [
        ("another machine's share of a real folder is refused (that host is never opened)", "open",
         ["\\\\%s\\C$\\Mutant Games\\x" % SPELL_NOHOST], "refused"),
        ("another machine's share outside any real folder is let through (control)", "open",
         ["\\\\%s\\C$\\x\\y" % SPELL_NOHOST], "allowed"),
        ("the IPv6 loopback share is refused", "open", [r"\\[::1]\c$\Mutant Shop\x"], "refused"),
        ("the ipv6-literal.net share is refused", "open", [r"\\0--1.ipv6-literal.net\c$\Mutant Shop\x"], "refused"),
        ("a device path is refused", "open", ["\\\\?\\Volume%s\\Mutant Shop\\x" % g], "refused"),
        ("a sqlite URI into a real folder is refused", "sqlite3.connect",
         ["file:///C:/Mutant%20Shop/x.db?mode=rwc"], "refused"),
        ("a read-only sqlite URI is let through", "sqlite3.connect",
         ["file:///C:/Mutant%20Shop/x.db?mode=ro"], "allowed"),
        ("sqlite :memory: is let through", "sqlite3.connect", [":memory:"], "allowed"),
        ("a junction pointing into a real folder is refused", "_winapi.CreateJunction",
         [r"C:\Mutant Games\__pms_probe__", os.path.join(tmp, "spell-junction")], "refused"),
    ]
    tail = probe[len(TRUE_SYSTEM_DRIVE):]           # Mutant Shop\__pms_probe_<uuid>__\x
    opens = [("this PC's administrative share (\\\\localhost\\%s$)" % L, "\\\\localhost\\%s$\\%s" % (L, tail)),
             ("this PC's share behind \\\\?\\UNC\\127.0.0.1", "\\\\?\\UNC\\127.0.0.1\\%s$\\%s" % (L, tail))]
    if vol:
        opens.append(("the system drive's volume path (\\\\?\\Volume{GUID}\\)", vol + tail))
    return {"roots": roots, "sqlite": sqlite, "named": named, "guard": guard, "direct": direct, "opens": opens}


def section_spellings(tmp, child):
    print("\n-- spellings")
    vol = volume_of(TRUE_SYSTEM_DRIVE)
    check("spellings: the system drive's volume path is known (\\\\?\\Volume{GUID}\\)", bool(vol),
          vol or "GetVolumeNameForVolumeMountPointW answered nothing")
    for label, env, level in (("test mode", dict(child_base_env(), PMS_TEST_MODE="1"), "test"),
                              ("level 1", level1_env(), "level1")):
        probe = _probe_path()
        spec = spelling_spec(level, probe, vol, tmp)
        spec_path = os.path.join(tmp, "spell-%s.json" % level)
        with io.open(spec_path, "w", encoding="utf-8") as f:
            json.dump(spec, f)
        res, text = run_child(child, ["spell", SERVER_PY, spec_path], env)
        if res is None or "perturb_error" in res:
            check("spellings: %s: the child answered" % label, False,
                  (res or {}).get("perturb_error") or _tail(text))
            continue
        check("spellings: %s: test_mode() is %s and the guard hook is in" % (label, level == "test"),
              res.get("test_mode") is (level == "test") and res.get("installed") is True,
              (res.get("test_mode"), res.get("installed")))
        sizes = dict((k, (len(spec[k]), len(res.get(k) or []))) for k in spec)
        check("spellings: %s: every case was answered" % label, all(a == b for a, b in sizes.values()), sizes)
        if level == "test":
            # Pure string answers - the same at every level, so read once.
            for (cat, p, want), got in zip(spec["roots"], res["roots"]):
                good = got == want or (cat == "Desktop" and str(got).lower() == want.lower())
                check("spellings: %s: real_root_of %s is %s" % (cat, p, want or '""'), good, "got %r" % (got,))
            for (d, as_bytes, want), got in zip(spec["sqlite"], res["sqlite"]):
                shown = d.encode("utf-8") if as_bytes else d
                check("spellings: sqlite: _sqlite_file(%r) is %r" % (shown, want), got == want, "got %r" % (got,))
            for (lab, p, _cfg, want), got in zip(spec["named"], res["named"]):
                check("spellings: named_by_config: %s" % lab, got is want, "%s for %s" % (got, p))
        for (lab, p, _cfg, want), got in zip(spec["guard"], res["guard"]):
            check("spellings: %s: guard_write: %s" % (label, lab), got == want, "%s (want %s) for %s" % (got, want, p))
        for (lab, _ev, _paths, want), got in zip(spec["direct"], res["direct"]):
            check("spellings: %s: the hook called directly: %s" % (label, lab), got == want,
                  "%s (want %s)" % (got, want))
        check("spellings: %s: the hook raises no audit event of its own on these spellings (it looks "
              "nothing up)" % label, res.get("direct_events") == [], res.get("direct_events"))
        for (lab, p), got in zip(spec["opens"], res["opens"]):
            check("spellings: %s: open(w) through %s is refused" % (label, lab), got == "RealRootRefused:write",
                  "%s (want RealRootRefused:write) for %s" % (got, p))
        check("spellings: %s: nothing was created at the probe (its parent still does not exist)" % label,
              not os.path.exists(os.path.dirname(probe)), os.path.dirname(probe))


# --------------------------------------------------------------------------------------------- #
# FROZEN - the installed app, simulated: no hook, its 3.99.5 folders, and test mode only on request #
# --------------------------------------------------------------------------------------------- #
def section_frozen(tmp, child):
    print("\n-- frozen")
    sd = TRUE_SYSTEM_DRIVE
    games = sd + "Mutant Games"
    pays = os.path.join(sd, "Mutant Payloads & HomeBrews")
    if sd.upper() == "C:\\":
        # 3.99.5's own literals, on the system drive every PC this app has run on uses
        games_ok = games == r"C:\Mutant Games"
        pays_ok = pays == os.path.join("C:" + os.sep, "Mutant Payloads & HomeBrews")
    else:
        games_ok = pays_ok = True
    in_tools = os.path.join(tmp, "frozen-script", "tools")
    os.makedirs(in_tools)
    child_tools = os.path.join(in_tools, os.path.basename(child))
    shutil.copyfile(child, child_tools)
    variants = (("plain", "plain", child, {}),
                ("main script in a folder named tools", "plain", child_tools, {}),
                ("PMS_SYSTEM_DRIVE set", "drive", child, {"PMS_SYSTEM_DRIVE": os.path.join(tmp, "fakeF")}),
                ("PMS_TEST_MODE=1", "test", child, {"PMS_TEST_MODE": "1"}),
                # A PC whose Windows is on D: 3.99.5 wrote C: as a
                # literal, so its games folder is on C: - LIBRARY_ROOT and the main root follow it.
                ("Windows on D:", "plain", child, {"SYSTEMDRIVE": "D:"}))
    answers = {}
    for i, (label, variant, script, extra) in enumerate(variants):
        work = os.path.join(tmp, "frozen-%d" % i)
        os.makedirs(work)
        env = dict((k, v) for k, v in level1_env().items()
                   if not any(k.upper() == x.upper() for x in extra))
        env.update(extra)
        if variant == "test":
            env["PMS_CONFIG"] = os.path.join(work, "config.json")
        probe = _probe_path()
        res, text = run_child(script, ["frozen", SERVER_PY, variant, work, probe], env)
        if res is None or "perturb_error" in res or "import_error" in res:
            check("frozen: %s: the simulated exe imported the companion" % label, False,
                  (res or {}).get("perturb_error") or (res or {}).get("import_error") or _tail(text))
            continue
        answers[label] = res
        quiet = not res.get("writes") and not res.get("reached")
        check("frozen: %s: importing the companion wrote nothing and reached nothing" % label, quiet,
              "%s %s" % (res.get("writes"), res.get("reached")))

    r = answers.get("plain")
    if r:
        check("frozen: plain: the process is frozen and not in test mode",
              r["frozen"] is True and r["test_mode"] is False, (r["frozen"], r["test_mode"]))
        check("frozen: plain: real_writes_allowed() is True (the installed app writes its folders)",
              r["real_writes_allowed"] is True and r["guard_write"] == "allowed" and r["may_migrate"] is True,
              "real_writes_allowed=%s guard_write=%s may_migrate=%s"
              % (r["real_writes_allowed"], r["guard_write"], r["may_migrate"]))
        check("frozen: plain: no audit hook is installed (none added on import; install_guard_hook() "
              "answers False)", r["hooks_added"] == 0 and r["hook_in_place"] is False
              and r["install_again"] is False,
              "added=%s in place=%s again=%s" % (r["hooks_added"], r["hook_in_place"], r["install_again"]))
        check("frozen: plain: LIBRARY_ROOT is %s (3.99.5's folder)" % games,
              r["LIBRARY_ROOT"] == games and games_ok and r["system_drive"].upper() == sd.upper(),
              r["LIBRARY_ROOT"])
        check("frozen: plain: DEFAULT_SRC is %s (3.99.5's folder)" % pays,
              r["DEFAULT_SRC"] == pays and pays_ok, r["DEFAULT_SRC"])
        # REWRITTEN 4.0.0: CONTRACT C6 - the default config names no folder at all (local_paths [],
        # main_root "", drives {}); the installed app's games come from pcfolders.library_roots, the
        # main games root <main drive>\Mutant Shop\Games first and 3.99.5's folder while it is there.
        check("frozen: plain: DEFAULT_CONFIG's library is 4.0.0's (local_paths [], main_root \"\", "
              "drives {})", r.get("library_default") == {"local_paths": [], "main_root": "", "drives": {}},
              r.get("library_default"))
        md = r.get("main_drive") or ""
        want_games = os.path.join(md, "Mutant Shop", "Games")
        legacy = os.path.join(md, "Mutant Games")
        roots = [x for x in (r.get("roots") or []) if isinstance(x, str)]
        check("frozen: plain: the installed app walks its main games root first (<main drive>\\Mutant "
              "Shop\\Games) and 3.99.5's folder while it is there",
              bool(md) and bool(roots) and _norm(roots[0]) == _norm(want_games)
              and _norm(r.get("games_root")) == _norm(want_games)
              and (not os.path.isdir(legacy) or _norm(legacy) in [_norm(x) for x in roots]),
              "main drive %s, roots %s" % (md, roots))
        check("frozen: plain: its own files and config sit beside the exe (OWN_DIR == HERE)",
              _norm(r["OWN_DIR"]) == _norm(r["HERE"]) == _norm(r["exe_dir"])
              and _norm(r["CONFIG_PATH"]) == _norm(os.path.join(r["HERE"], "config.json")),
              "OWN_DIR=%s HERE=%s CONFIG_PATH=%s" % (r["OWN_DIR"], r["HERE"], r["CONFIG_PATH"]))
        want = ["[boot] test mode: off | real writes: allowed | system drive: %s" % sd.rstrip("\\/")]
        check("frozen: plain: the boot line reads test mode: off | real writes: allowed | system drive: %s"
              % sd.rstrip("\\/"), r["boot"] == want, r["boot"])
        check("frozen: plain: no PMS_* setting appears (no temporary config is chosen)",
              r["env_after"] == [], r["env_after"])
    r = answers.get("main script in a folder named tools")
    if r:
        check("frozen: main script in a folder named tools: still not test mode, real writes allowed, no hook",
              # REWRITTEN 4.0.0: the default config names no folder (C6) - local_paths [].
              r["test_mode"] is False and r["real_writes_allowed"] is True and r["hook_in_place"] is False
              and r["env_after"] == [] and r["local_paths"] == [],
              "test_mode=%s writes=%s hook=%s env=%s" % (r["test_mode"], r["real_writes_allowed"],
                                                         r["hook_in_place"], r["env_after"]))
    r = answers.get("PMS_SYSTEM_DRIVE set")
    if r:
        check("frozen: PMS_SYSTEM_DRIVE set: ignored (the system drive, LIBRARY_ROOT and DEFAULT_SRC are "
              "unchanged)", r["system_drive"].upper() == sd.upper() and r["LIBRARY_ROOT"] == games
              and r["DEFAULT_SRC"] == pays and r["real_writes_allowed"] is True,
              "drive=%s LIBRARY_ROOT=%s DEFAULT_SRC=%s" % (r["system_drive"], r["LIBRARY_ROOT"], r["DEFAULT_SRC"]))
        check("frozen: PMS_SYSTEM_DRIVE set: the boot log says it is ignored",
              "[boot] PMS_SYSTEM_DRIVE is set and ignored - it is honoured only in test mode" in r["boot"],
              r["boot"])
    r = answers.get("Windows on D:")
    if r:
        # 3.99.5 kept its games in C:\Mutant Games whatever drive Windows was on; a PC whose Windows is
        # on D: and that holds C:\Mutant Games (or C:\Mutant Shop) keeps C: as its main drive. On a PC
        # with neither, D: is the main drive.
        on_c = os.path.isdir("C:\\Mutant Games") or os.path.isdir("C:\\Mutant Shop")
        want_lr = "C:\\Mutant Games" if on_c else "D:\\Mutant Games"
        check("frozen: Windows on D: (%%SystemDrive%% D:): LIBRARY_ROOT and the main drive follow 3.99.5's "
              "folder (%s)" % want_lr,
              r.get("system_drive", "").upper() == "D:\\" and r.get("LIBRARY_ROOT") == want_lr
              and _norm(r.get("main_drive")) == _norm(want_lr[:3]),
              "system drive %s, LIBRARY_ROOT %s, main drive %s"
              % (r.get("system_drive"), r.get("LIBRARY_ROOT"), r.get("main_drive")))
    r = answers.get("PMS_TEST_MODE=1")
    if r:
        check("frozen: PMS_TEST_MODE=1: test mode, and real writes refused",
              r["frozen"] is True and r["test_mode"] is True and r["real_writes_allowed"] is False
              and r["may_migrate"] is False, (r["test_mode"], r["real_writes_allowed"], r["may_migrate"]))
        check("frozen: PMS_TEST_MODE=1: the guard hook is installed (install_guard_hook() answers True)",
              r["hooks_added"] >= 1 and r["hook_in_place"] is True and r["install_again"] is True,
              "added=%s in place=%s again=%s" % (r["hooks_added"], r["hook_in_place"], r["install_again"]))
        check("frozen: PMS_TEST_MODE=1: guard_write and a write into a real folder are refused",
              r["guard_write"] == "RealRootRefused" and r.get("probe") == "RealRootRefused"
              and r.get("probe_parent_exists") is False,
              "guard_write=%s probe=%s" % (r["guard_write"], r.get("probe")))
        check("frozen: PMS_TEST_MODE=1: the boot line reads test mode: on | real writes: refused",
              bool(r["boot"]) and r["boot"][0].startswith("[boot] test mode: on | real writes: refused"),
              r["boot"])


def section_wiring(tmp, child):
    print("\n-- wiring")
    fake = os.path.join(tmp, "fakeW")
    os.makedirs(fake, exist_ok=True)
    env = dict(child_base_env(), PMS_TEST_MODE="1", PMS_SYSTEM_DRIVE=fake)     # no PMS_CONFIG
    probe = _probe_path()
    res, text = run_child(child, ["wiring", SERVER_PY, "server", probe], env)
    if res is None or "perturb_error" in res:
        check("wiring: importing server answered", False, (res or {}).get("perturb_error") or _tail(text))
    else:
        own = os.path.join(res["tempdir"], "pms-test-%d" % res["pid"])
        check("wiring: importing server installs the guard (a write into a real folder is refused)",
              res.get("probe") == "RealRootRefused" and res.get("probe_parent_exists") is False,
              res.get("probe"))
        check("wiring: server runs on the test's own temporary config (pcfolders before CONFIG_PATH)",
              _norm(res.get("CONFIG_PATH")) == _norm(res.get("env_config"))
              and _under(res.get("CONFIG_PATH"), own),
              "%s (env %s)" % (res.get("CONFIG_PATH"), res.get("env_config")))
        check("wiring: server keeps its cache beside that config, not in the repo",
              _under(res.get("CACHE_DIR"), os.path.dirname(res.get("CONFIG_PATH") or "x:\\nowhere\\c")),
              res.get("CACHE_DIR"))
        check("wiring: server looks for its games folder on the fake drive (LIBRARY_ROOT)",
              _under(res.get("LIBRARY_ROOT"), fake), res.get("LIBRARY_ROOT"))
    # 4.0.0: the fake drive HOLDS a 3.99.5 payloads folder, so "never DEFAULT_SRC" below can fail -
    # payload_root picks that folder outside test mode (C3: a move deferred or skipped).
    os.makedirs(os.path.join(fake, "Mutant Payloads & HomeBrews", "Payloads", "PS5"), exist_ok=True)
    probe = _probe_path()
    res, text = run_child(child, ["wiring", SERVER_PY, "payloads", probe], env)
    if res is None or "perturb_error" in res:
        check("wiring: importing payloads answered", False, (res or {}).get("perturb_error") or _tail(text))
        return
    check("wiring: importing payloads installs the guard",
          res.get("probe") == "RealRootRefused" and res.get("probe_parent_exists") is False,
          res.get("probe"))
    check("wiring: payloads looks for its folder on the fake drive (DEFAULT_SRC)",
          _under(res.get("DEFAULT_SRC"), fake), res.get("DEFAULT_SRC"))
    sr = res.get("source_root") or ""
    check("wiring: with no payloads.root, source_root is a temporary folder (never DEFAULT_SRC)",
          _under(sr, res.get("tempdir") or "") and not _under(sr, fake) and not _looks_real(sr)
          and _norm(sr) != _norm(res.get("DEFAULT_SRC")), sr)


# --------------------------------------------------------------------------------------------- #
# SANDBOX - the safety net under the dynamic part and tools/test_psn_blocker.py, checked on its own #
# --------------------------------------------------------------------------------------------- #
def section_sandbox(tmp, child):
    print("\n-- sandbox")
    env = dict(child_base_env(), PMS_TEST_MODE="1")
    for policy in ("loopback", "no-lan"):
        res, text = run_child(child, ["sandbox-test", policy], env, timeout=60)
        if res is None:
            check("sandbox: %s: the child answered" % policy, False, _tail(text))
            continue
        want = {"tcp_lan": "sandbox", "udp_lan": "sandbox", "bind_any": "sandbox",
                "browser": "sandbox", "startfile": "sandbox", "program": "sandbox",
                "tcp_loopback": "connected", "program_ok": "allowed",
                "lan_ip_question": "sandbox" if policy == "loopback" else "allowed"}
        if policy == "loopback":
            want.update(tcp_public="sandbox", lookup="sandbox")
        say = {"tcp_lan": "a connection into the local network is refused",
               "udp_lan": "a datagram to the local network is refused",
               "bind_any": "listening on every network is refused",
               "browser": "a browser window is refused",
               "startfile": "opening a file or folder on the desktop is refused",
               "program": "starting another program is refused",
               "tcp_loopback": "127.0.0.1 is still reachable (control)",
               "program_ok": "the read-only tasklist/powershell stay allowed (control)",
               "lan_ip_question": ("asking which address this PC has is refused" if policy == "loopback"
                                   else "asking which address this PC has still works (no packet)"),
               "tcp_public": "a connection to any other machine is refused",
               "lookup": "a name lookup is refused"}
        for k in sorted(want):
            check("sandbox: %s: %s" % (policy, say[k]), res.get(k) == want[k],
                  "%s (want %s)" % (res.get(k), want[k]))


# --------------------------------------------------------------------------------------------- #
# DYNAMIC - the companion itself, on the dangerous config, its system drive moved to a fake one     #
# --------------------------------------------------------------------------------------------- #
def _free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]
    finally:
        s.close()


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _get_json(url, timeout=10):
    with _OPENER.open(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def section_dynamic(tmp, child):
    print("\n-- dynamic")
    fake = os.path.join(tmp, "fakeC")
    build_fake_drive(fake)
    cfg_dir = os.path.join(tmp, "cfg")
    os.makedirs(cfg_dir)
    cfg_path = os.path.join(cfg_dir, "config.json")
    port = _free_port()
    # THE DANGEROUS SHAPE, on purpose: no library folder named and no payload folder - what every suite
    # that started the companion used to write. Consoles empty and the network sandboxed, so it finds
    # nobody; the PSN blocker off, so it binds nothing but its own port.
    with io.open(cfg_path, "w", encoding="utf-8") as f:
        json.dump({"companion": {"host": "127.0.0.1", "port": port}, "consoles": [], "ps5_ip": "",
                   "ps4_ip": "", "library": {}, "psn_block": {"enabled": False},
                   "device": {"id": "realroots0000001"}}, f, indent=2)
    before = listing(fake)
    log_path = os.path.join(tmp, "server.log")
    env = dict(child_base_env(), PMS_TEST_MODE="1", PMS_RENAME_START_S="0", PMS_CONFIG=cfg_path,
               PMS_SYSTEM_DRIVE=fake)
    health, health2, err = None, None, ""
    with open(log_path, "w", encoding="utf-8", errors="replace") as logf:
        proc = subprocess.Popen([sys.executable, "-B", child, "sandbox-server", "loopback", SERVER_PY, ""],
                                cwd=tmp, env=env, stdout=logf, stderr=subprocess.STDOUT)
        try:
            deadline = time.time() + 150
            while time.time() < deadline:
                if proc.poll() is not None:
                    err = "the companion stopped (exit %s)" % proc.returncode
                    break
                try:
                    health = _get_json("http://127.0.0.1:%d/api/health" % port, timeout=5)
                    break
                except Exception:
                    time.sleep(1.0)
            if health is not None:
                # Ask for what makes it build folders on demand: the library and the payload catalogue.
                for path in ("/api/library", "/api/payloads"):
                    try:
                        _get_json("http://127.0.0.1:%d%s" % (port, path), timeout=90)
                    except Exception:
                        pass
                time.sleep(3.0)
                try:
                    health2 = _get_json("http://127.0.0.1:%d/api/health" % port, timeout=10)
                except Exception:
                    health2 = None
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=15)
                except Exception:
                    proc.kill()
            drop_test_dir(proc.pid)
    with open(log_path, encoding="utf-8", errors="replace") as f:
        out = f.read()
    plog = os.path.join(cfg_dir, "pms.log")
    if os.path.isfile(plog):
        with open(plog, encoding="utf-8", errors="replace") as f:
            out += "\n" + f.read()
    _note_applied(out)
    m = re.search(r"@@RR@@(\{.*\})", out)
    if m and "perturb_error" in m.group(1):
        check("dynamic: the companion came up in test mode", False, m.group(1))
        return
    check("dynamic: the companion came up in test mode", health is not None and health.get("ok", True),
          err or _tail(out, 300))
    if health is None:
        return
    paths = [str(p) for p in ((health2 or health).get("library_paths") or [])]
    check("dynamic: library_paths names nothing on the fake drive",
          not [p for p in paths if _under(p, fake)], paths)
    check("dynamic: library_paths names no real folder", not [p for p in paths if _looks_real(p)], paths)
    after = listing(fake)
    diff = listing_diff(before, after)
    check("dynamic: the fake drive is exactly as it was (nothing created, renamed, removed or changed)",
          not diff, "; ".join(diff[:8]))
    check("dynamic: no Mutant Shop folder on the fake drive",
          not os.path.exists(os.path.join(fake, "Mutant Shop")))
    journals = []
    for dp, dn, fn in os.walk(tmp):
        # pcfolders.JOURNAL_NAME ("folders-4.0.0.json") as well: the check looked only for "journal"
        # in a name, which the migration's own journal does not carry.
        journals += [os.path.join(dp, n) for n in fn
                     if "journal" in n.lower() or n.lower() == "folders-4.0.0.json"]
    check("dynamic: no migration journal anywhere", not journals, journals[:3])
    lines = [l for l in out.splitlines() if "[pkgname]" in l]
    check("dynamic: no [pkgname] line in its output", not lines, lines[:2])
    blocked = len([l for l in out.splitlines() if l.startswith("[sandbox] blocked")])
    print("  [ .. ] the sandbox refused %d distinct outbound attempt(s) of the test companion" % blocked)


# --------------------------------------------------------------------------------------------- #
SECTIONS = ("static", "unit", "hook", "spellings", "frozen", "wiring", "sandbox", "dynamic")


def run_sections(sections, keep=False):
    tmp = tempfile.mkdtemp(prefix="pms-realroots-")
    try:
        try:
            child = write_child(tmp)
        except PerturbMiss as e:
            check("child: the perturbation applied", False, str(e))
            return
        for s in sections:
            try:
                if s == "static":
                    section_static(tmp)
                elif s == "unit":
                    section_unit(tmp, child)
                elif s == "hook":
                    section_hook(tmp, child)
                elif s == "spellings":
                    section_spellings(tmp, child)
                elif s == "frozen":
                    section_frozen(tmp, child)
                elif s == "wiring":
                    section_wiring(tmp, child)
                elif s == "sandbox":
                    section_sandbox(tmp, child)
                elif s == "dynamic":
                    section_dynamic(tmp, child)
            except PerturbMiss as e:
                check("%s: the perturbation applied" % s, False, str(e))
    finally:
        if keep:
            print("  [ .. ] kept %s" % tmp)
        else:
            shutil.rmtree(tmp, ignore_errors=True)


# --------------------------------------------------------------------------------------------- #
# --perturb: each guarded behaviour broken in memory; its check must go red. Never on a file.       #
# --------------------------------------------------------------------------------------------- #
def _p(name, sections, expect, *patches):
    return {"name": name, "sections": sections, "expect": expect,
            "patches": [{"file": f, "old": o, "new": n} for f, o, n in patches]}


PERTURBATIONS = [
    _p("guard_write a no-op", ("unit",), "unit: an empty config is refused",
       ("companion/pcfolders.py", 'def guard_write(path, cfg=None, what="write"):\n',
        'def guard_write(path, cfg=None, what="write"):\n    return\n')),
    _p("install_guard_hook a no-op", ("hook",), "hook: level 1: open(w) is refused",
       ("companion/pcfolders.py", "def install_guard_hook():\n",
        "def install_guard_hook():\n    return True\n")),
    # every event the hook watches, one at a time: its own operation must go red (by what it names)
    ] + [_p("_HOOK_EVENTS stops watching %s" % ev, ("hook",), "hook: level 1: %s is refused" % op,
            ("companion/pcfolders.py", '    "%s": (' % ev, '    "%s-unwatched": (' % ev))
         for ev, op in sorted(HOOK_EVENT_OPS.items())] + [
    _p("a new watched event with no probe here", ("hook",),
       "hook: level 1: every event the guard watches is probed here",
       ("companion/pcfolders.py", '    "open": ((0,), "write"),\n',
        '    "open": ((0,), "write"),\n    "os.pms_new_event": ((0,), "write"),\n')),
    _p("os.rename watches only its destination", ("hook",), "hook: level 1: os.rename out of is refused",
       ("companion/pcfolders.py", '    "os.rename": ((0, 1), "rename"),', '    "os.rename": ((1,), "rename"),')),
    _p("shutil.copyfile refuses copying OUT of a real folder", ("hook",),
       "hook: level 1: shutil.copyfile out of is let through",
       ("companion/pcfolders.py", '    "shutil.copyfile": ((1,), "copy into"),',
        '    "shutil.copyfile": ((0, 1), "copy into"),')),
    _p("the open check reduced to 'w' in mode", ("hook",), "hook: level 1: open(a) is refused",
       ("companion/pcfolders.py",
        'if not ((isinstance(flags, int) and flags & wflags)\n'
        '                        or (isinstance(mode, str)\n'
        '                            and ("w" in mode or "a" in mode or "x" in mode or "+" in mode))):',
        'if not (isinstance(mode, str) and "w" in mode):')),
    _p("the hook refuses reads too", ("hook",), "hook: level 1: open(r) is let through",
       ("companion/pcfolders.py", "                if not ((isinstance(flags, int) and flags & wflags)\n",
        "                if False and not ((isinstance(flags, int) and flags & wflags)\n")),
    _p("the hook opens a file of its own", ("hook",),
       "hook: level 1: the hook raises no audit event of its own",
       ("companion/pcfolders.py", "                root = root_of(p)\n",
        "                open(os.devnull).close()\n                root = root_of(p)\n")),
    # S5 / the other spellings of a drive root, and the file sqlite3.connect may create
    _p("this PC's administrative share is not folded to its drive letter", ("spellings",),
       "spellings: this PC's share: real_root_of",
       ("companion/pcfolders.py", "        if m and _is_this_pc(m.group(1)):\n", "        if False:\n")),
    _p("device paths are not read (_root_of_unc_or_device answers nothing)", ("spellings",),
       "spellings: device path: real_root_of",
       ("companion/pcfolders.py", "    m = _ADMIN_SHARE_KEY_RE.match(key)\n",
        '    return ""\n    m = _ADMIN_SHARE_KEY_RE.match(key)\n')),
    _p("another machine's administrative share is not protected (_ROOT_RE drive letters only)", ("spellings",),
       "spellings: another PC's share: real_root_of",
       ("companion/pcfolders.py", r'''_ROOT_RE = re.compile(r"(?:([a-z]):|\\\\([^\\]+)\\([a-z])\$)\\" + _NAME_RX)''',
        r'''_ROOT_RE = re.compile(r"(?:([a-z]):|\\\\([^\\]+)\\([a-z])\$(?!))\\" + _NAME_RX)''')),
    _p("the Desktop's path below its drive is not read", ("spellings",), "spellings: Desktop: real_root_of",
       ("companion/pcfolders.py", "_DESKTOP_TAILS = _desktop_tails(_DESKTOPS)\n", "_DESKTOP_TAILS = ()\n")),
    _p("the host test looks a name up", ("spellings",),
       "spellings: level 1: the hook raises no audit event of its own on these spellings",
       ("companion/pcfolders.py", "    h = host.lower()\n    if h in _THIS_PC:\n",
        '    sys.audit("socket.gethostbyname", host)\n    h = host.lower()\n    if h in _THIS_PC:\n')),
    _p("sqlite's :memory: is taken for a file", ("spellings",), "spellings: sqlite: _sqlite_file(':memory:')",
       ("companion/pcfolders.py", '    if not text or text == ":memory:":\n', "    if not text:\n")),
    _p("a read-only sqlite URI is taken for a write", ("spellings",),
       "spellings: level 1: the hook called directly: a read-only sqlite URI is let through",
       ("companion/pcfolders.py", '    if modes and all(m in ("ro", "memory") for m in modes):\n        return ""\n',
        '    if False:\n        return ""\n')),
    # the installed app (CONTRACT C0.1): no hook, its 3.99.5 writes, test mode only when asked
    _p("the installed app refuses its own writes (real_writes_allowed answers False)", ("frozen",),
       "frozen: plain: real_writes_allowed() is True",
       ("companion/pcfolders.py", "    return frozen() and not test_mode()\n", "    return False\n")),
    _p("a frozen exe in test mode gets no hook (real_writes_allowed answers frozen())", ("frozen",),
       "frozen: PMS_TEST_MODE=1: the guard hook is installed",
       ("companion/pcfolders.py", "    return frozen() and not test_mode()\n", "    return frozen()\n")),
    _p("install_guard_hook hooks the installed app too", ("frozen",), "frozen: plain: no audit hook is installed",
       ("companion/pcfolders.py", '    if real_writes_allowed():\n        return False\n    with _STATE["lock"]:',
        '    with _STATE["lock"]:')),
    _p("a frozen exe whose script sits in a folder named tools is in test mode", ("frozen",),
       "frozen: main script in a folder named tools: still not test mode",
       ("companion/pcfolders.py", '    if frozen():\n        return False\n    main = sys.modules.get("__main__")',
        '    main = sys.modules.get("__main__")')),
    _p("PMS_SYSTEM_DRIVE honoured outside test mode", ("frozen",), "frozen: PMS_SYSTEM_DRIVE set: ignored",
       ("companion/pcfolders.py", '    if test_mode():\n        v = os.environ.get("PMS_SYSTEM_DRIVE")',
        '    if True:\n        v = os.environ.get("PMS_SYSTEM_DRIVE")')),
    # REWRITTEN 4.0.0: the default config names no folder (C6); what the installed app walks comes from
    # pcfolders.library_roots through the server's compute_library_roots.
    _p("the installed app's default config names a folder again", ("frozen",),
       "frozen: plain: DEFAULT_CONFIG's library is 4.0.0's",
       ("companion/server.py", '"library": {"local_paths": [], "main_root": "", "drives": {}, ',
        '"library": {"local_paths": [LIBRARY_ROOT], "main_root": "", "drives": {}, ')),
    _p("the library leaves out its main games root", ("frozen",),
       "frozen: plain: the installed app walks its main games root first",
       ("companion/server.py", "    return pcfolders.library_roots(cfg, drives=drives)\n",
        '    return [r for r in pcfolders.library_roots(cfg, drives=drives) if not r.get("main")]\n')),
    _p("LIBRARY_ROOT follows %SystemDrive% again (not the drive that holds 3.99.5's folder)", ("frozen",),
       "frozen: Windows on D:",
       ("companion/server.py", "LIBRARY_ROOT = pcfolders.main_drive() + pcfolders.LEGACY_GAMES",
        "LIBRARY_ROOT = pcfolders.system_drive() + pcfolders.LEGACY_GAMES")),
    _p("the boot line calls the installed app's writes refused", ("frozen",), "frozen: plain: the boot line",
       ("companion/server.py", '"allowed" if writes else "refused"', '"refused" if writes else "allowed"')),
    _p("neither server.py nor payloads.py installs the guard at import", ("wiring",),
       "wiring: importing server installs the guard",
       ("companion/server.py", "import pcfolders\npcfolders.install_guard_hook()\n", "import pcfolders\n"),
       ("companion/payloads.py", "import pcfolders\npcfolders.install_guard_hook()\n", "import pcfolders\n")),
    _p("payloads.py does not install the guard at import", ("wiring",),
       "wiring: importing payloads installs the guard",
       ("companion/payloads.py", "import pcfolders\npcfolders.install_guard_hook()\n", "import pcfolders\n")),
    _p("CONFIG_PATH read before pcfolders chose the test's config", ("wiring",),
       "wiring: server runs on the test's own temporary config",
       ("companion/server.py", 'CONFIG_PATH = os.environ.get("PMS_CONFIG") or os.path.join(HERE, "config.json")',
        'CONFIG_PATH = os.path.join(HERE, "config.json")')),
    _p("the log and caches beside server.py in test mode", ("wiring",),
       "wiring: server keeps its cache beside that config",
       ("companion/server.py", "OWN_DIR = os.path.dirname(os.path.abspath(CONFIG_PATH)) if PMS_TEST_MODE else HERE",
        "OWN_DIR = HERE")),
    # REWRITTEN 4.0.0: LIBRARY_ROOT now follows main_drive() - the drive that holds the 3.99.5 folder (C6);
    # the target line changed from system_drive() to main_drive(), the perturbation is the same.
    _p("LIBRARY_ROOT a C: literal again", ("wiring",), "wiring: server looks for its games folder",
       ("companion/server.py", "LIBRARY_ROOT = pcfolders.main_drive() + pcfolders.LEGACY_GAMES",
        'LIBRARY_ROOT = "C:\\\\Mutant Games"')),
    _p("DEFAULT_SRC a C: literal again", ("wiring",), "wiring: payloads looks for its folder",
       ("companion/payloads.py", "DEFAULT_SRC = os.path.join(pcfolders.system_drive(), pcfolders.LEGACY_PAYLOADS)",
        'DEFAULT_SRC = os.path.join("C:" + os.sep, "Mutant Payloads & HomeBrews")')),
    # REWRITTEN 4.0.0: 3.99.5 adopted LIBRARY_ROOT into local_paths in _adopt_library_root (behind a
    # test-mode gate); 4.0.0 adopts nothing - the library walks what compute_library_roots answers. The
    # trap is the same: walking the fake drive's Mutant Games renames its packages there.
    _p("(1) the library walks the system drive's 3.99.5 games folder again (LIBRARY_ROOT adopted)",
       ("dynamic",), "dynamic: the fake drive is exactly as it was",
       ("companion/server.py", "    return pcfolders.library_roots(cfg, drives=drives)\n",
        "    return pcfolders.library_roots(dict(cfg, library=dict(cfg.get(\"library\") or {}, "
        "local_paths=[LIBRARY_ROOT])), drives=drives)\n")),
    # CONTRACT C0.4: the migration's own gate. pcfolders.migrate() refuses by itself outside
    # may_migrate() and the dynamic part may not patch pcfolders, so the perturbation removes the
    # server's check AND hands migrate an explicit fs (its seam for tests, which skips its own gate):
    # a companion that moved the main drive without may_migrate() turns the fake drive into Mutant Shop.
    _p("(1b) the main drive is moved without may_migrate()", ("dynamic",),
       "dynamic: no Mutant Shop folder on the fake drive",
       ("companion/server.py", "    if not pcfolders.may_migrate():\n        return None\n"
                               "    jp = pcfolders.journal_path(CONFIG_PATH)\n",
        "    jp = pcfolders.journal_path(CONFIG_PATH)\n"),
       ("companion/server.py", "        res = pcfolders.migrate(cfg, jp, keep_out=_app_paths(), write=False,\n",
        "        res = pcfolders.migrate(cfg, jp, fs=pcfolders.RealFs(), keep_out=_app_paths(), write=False,\n")),
    # The payload side in the dynamic part - payloads.py patched, never pcfolders.
    _p("(3) payloads read and write the 3.99.5 payload folder (source_root returns DEFAULT_SRC)",
       ("dynamic",), "dynamic: the fake drive is exactly as it was",
       ("companion/payloads.py", "    return pcfolders.payload_root(cfg)\n", "    return DEFAULT_SRC\n")),
    # REWRITTEN 4.0.0: 3.99.5 removed payloads.source_root's own test-mode branch; 4.0.0 moved that
    # branch into pcfolders.payload_root, which only the wiring section may patch (the dynamic
    # section's safety net forbids pcfolders patches).
    _p("(2) source_root's test-mode branch removed (4.0.0: payload_root's, in pcfolders)", ("wiring",),
       "wiring: with no payloads.root, source_root is a temporary folder (never DEFAULT_SRC)",
       ("companion/pcfolders.py", "    if test_mode() and not may_migrate():\n        return mr\n", "")),
    _p("the sandbox's hook never installed", ("sandbox",),
       "sandbox: loopback: a connection into the local network is refused",
       (CHILD_FILE, '    sys.addaudithook(hook)\n    sys.modules["pystray"] = None',
        '    sys.modules["pystray"] = None')),
    _p("the sandbox treats the local network as the internet", ("sandbox",),
       "sandbox: no-lan: a connection into the local network is refused",
       (CHILD_FILE, "        return not (ip.is_private or ip.is_link_local", "        return True or (ip.is_private or ip.is_link_local")),
    _p("the sandbox lets any program start", ("sandbox",), "sandbox: loopback: starting another program is refused",
       (CHILD_FILE, '            if base not in ("powershell", "powershell.exe", "tasklist", "tasklist.exe"):\n',
        "            if False:\n")),
    _p("test_psn_blocker.py without PMS_TEST_MODE=\"1\"", ("static",),
       "static: tools/test_psn_blocker.py starts the companion in test mode",
       ("tools/test_psn_blocker.py", 'PMS_TEST_MODE="1"', 'PMS_TEST_MODE=""')),
    _p("test_psn_blocker.py's library without local_paths []", ("static",),
       "static: tools/test_psn_blocker.py names temporary roots",
       ("tools/test_psn_blocker.py", '"local_paths": []', '"local_pathz": []')),
    _p("test_psn_blocker.py starts server.py outside the sandbox", ("static",),
       "static: tools/test_psn_blocker.py starts it inside the sandbox",
       ("tools/test_psn_blocker.py", '"sandbox-server", "no-lan", ', "")),
    _p("test_migration_e2e.py starts the companion without a fake system drive", ("static",),
       "static: tools/test_migration_e2e.py starts the companion in test mode on its own config",
       ("tools/test_migration_e2e.py", "PMS_SYSTEM_DRIVE=fake, ", "")),
    _p("test_fleet_two_consoles.py loses its # LIVE line", ("static",),
       "static: tools/test_fleet_two_consoles.py is marked # LIVE",
       ("tools/test_fleet_two_consoles.py", "# LIVE - ", "# live - ")),
    # the fleet suite against a test-mode companion (O3) - the two ways it was red by construction
    _p("test_fleet_two_consoles.py's SUITE 1 configures the PS5 alone again", ("static",),
       "static: tools/test_fleet_two_consoles.py names both consoles in every config",
       ("tools/test_fleet_two_consoles.py",
        '"dpi_port": 12800},\n          {"id": "ps4", "name": "PS4", "ip": ps4_ip, "platform": "ps4", '
        '"ftp_port": 2121}],\n         DEAD_IP, ps4_ip),',
        '"dpi_port": 12800}],\n         DEAD_IP, ""),')),
    _p("test_fleet_two_consoles.py waits for the companion to discover a console again", ("static",),
       "static: tools/test_fleet_two_consoles.py names both consoles in every config",
       ("tools/test_fleet_two_consoles.py", '        _, d = req("/api/discover")\n',
        '        cons = await_discovery(2)\n        _, d = req("/api/discover")\n')),
    _p("an unlisted `import server` in companion/sources.py", ("static",),
       "static: every importer of the companion outside tools/ is listed",
       ("companion/sources.py", "import threading\n", "import threading\nimport server\n")),
    _p("ready_check lists another test first", ("static",), "static: ready_check runs test_real_roots.py first",
       ("tools/ready_check.py", 'OFFLINE_TOOLS = (\n    ("test_real_roots.py", []),',
        'OFFLINE_TOOLS = (\n    ("check_web.py", []),\n    ("test_real_roots.py", []),')),
    _p("ready_check's child env without PMS_TEST_MODE=1", ("static",),
       "static: ready_check gives every test PMS_TEST_MODE=1",
       ("tools/ready_check.py", '    env["PMS_TEST_MODE"] = "1"\n', "")),
    # 4.0.0: PMS_CONFIG is dropped twice now (by name, and by the PMS_* rule) - both are broken here.
    _p("ready_check passes on PMS_CONFIG", ("static",), "static: ... and none of the inherited test settings",
       ("tools/ready_check.py", '_SCRUB_ENV = ("PMS_CONFIG", ', "_SCRUB_ENV = ("),
       ("tools/ready_check.py", 'k.upper().startswith("PMS_") and k.upper() not in _PASS_ENV]',
        'k.upper().startswith("PMS_") and k.upper() not in _PASS_ENV + ("PMS_CONFIG",)]')),
    _p("ready_check passes on the other PMS_* settings", ("static",), "static: ... nor any other PMS_* setting",
       ("tools/ready_check.py", '    for k in [k for k in env if k.upper().startswith("PMS_") and k.upper() not in _PASS_ENV]:\n'
        '        env.pop(k, None)\n', "")),
    _p("ready_check's LIVE check skipped", ("static",), "static: ready_check never starts a # LIVE test",
       ("tools/ready_check.py", "    if _is_live(path):\n", "    if False:\n")),
    _p("ready_check reads # LIVE anywhere in the file", ("static",),
       "static: ready_check reads only the first line for # LIVE",
       ("tools/ready_check.py", "return bool(_LIVE_RE.match(f.readline()))",
        "return bool(re.search(r'(?m)^# LIVE\\b', f.read()))")),
    _p("ready_check goes on after a red real-roots gate", ("static",),
       "static: ready_check runs nothing else after a red real-roots gate",
       ("tools/ready_check.py", "            return False\n    return True\n", "            pass\n    return True\n")),
]


def perturb_all(keep=False, only=None):
    global ACTIVE
    todo = [p for p in PERTURBATIONS if not only or only.lower() in p["name"].lower()]
    report = []
    for p in todo:
        assert not ("dynamic" in p["sections"] and any(x["file"] in ("companion/pcfolders.py", CHILD_FILE)
                                                       for x in p["patches"])), \
            "the guard and the sandbox are the dynamic part's safety net - never perturb them with it"
        # The frozen part's net is the child's own deny-all hook (CHILD_SOURCE), never the guard: the
        # guard may be broken there, the child's text may not.
        assert not ("frozen" in p["sections"] and any(x["file"] == CHILD_FILE for x in p["patches"])), \
            "the frozen part's deny-all hook is its safety net - never perturb the child with it"
        print("\n==== PERTURB: %s" % p["name"])
        del RESULTS[:]
        APPLIED.clear()
        ACTIVE = list(p["patches"])
        try:
            run_sections(p["sections"], keep=keep)
        finally:
            ACTIVE = []
        miss = [x["file"] for x in p["patches"] if x["file"] not in APPLIED]
        miss += [n for n, ok, d in RESULTS if not ok and ("perturb" in str(d) or "applied" in n)]
        red = [n for n, ok, d in RESULTS if not ok]
        hit = [n for n in red if n.startswith(p["expect"])]
        verdict = "MISS (did not apply: %s)" % ", ".join(miss) if miss else ("RED" if hit else "NOT RED")
        report.append((p["name"], verdict, hit or red[:3]))
    print("\n==== perturbation summary")
    bad = 0
    for name, verdict, red in report:
        print("  %-8s %s  -> %s" % (verdict.split(" ")[0], name, "; ".join(red)[:200]))
        bad += verdict != "RED"
    print("\n%d perturbation(s), %d not red" % (len(report), bad))
    return 1 if bad else 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    keep = "--keep" in argv
    if "--perturb" in argv:
        rest = [a for a in argv if not a.startswith("--")]
        return perturb_all(keep=keep, only=rest[0] if rest else None)
    sections = [a for a in argv if a in SECTIONS] or list(SECTIONS)
    run_sections(sections, keep=keep)
    bad = [n for n, ok, _ in RESULTS if not ok]
    print("\n%d checks, %d failed" % (len(RESULTS), len(bad)))
    for n in bad:
        print("  FAILED: " + n)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
