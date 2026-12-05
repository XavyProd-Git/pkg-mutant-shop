# -*- coding: utf-8 -*-
"""The app's folders on this PC, and the guard that keeps every test and every source run out of them.

PKG MUTANT SHOP keeps games, payloads and homebrews in folders at the root of a drive: `Mutant Shop`
and the two folders earlier versions used, `Mutant Games` and `Mutant Payloads & HomeBrews`. The
installed app is the only program that may change them. This module tells, from the path alone,
whether a path is inside one of them (`real_root_of`), and refuses a change there from anything that
is not the installed app.

Two levels:

* Level 1 - every process that is not the frozen exe (a run from source, a tool, a test). Nothing is
  written, renamed, created or removed under a real folder. `install_guard_hook()` adds ONE Python
  audit hook to the process; it refuses the write primitives (open for writing, rename and replace,
  mkdir, remove, rmdir, truncate, utime, chmod, link, symlink, copyfile, copytree, move, rmtree, and
  the two that create a file in C without either: sqlite3.connect and _winapi.CreateJunction) on such
  a path. Reads are never refused, so a source run still shows the real library.
* Level 2 - test mode: PMS_TEST_MODE is set, or the main script of a source run lives in a folder
  named `tools` (every test of this repository, a single test started by hand). Importing this module
  in test mode sets PMS_TEST_MODE=1 and, when PMS_CONFIG is not set, points PMS_CONFIG at a fresh
  temporary folder, so the companion never reads or writes the config beside the code. Only in test
  mode may a config name a real folder on purpose, and then only that exact folder.

The frozen exe outside test mode installs no hook and pays nothing on its serving path.

WHERE THE CODE LOOKS and WHAT IS PROTECTED are kept apart on purpose. `system_drive()` is where the
app looks for its folders; a test may move it to a fake drive inside the temporary folder
(PMS_SYSTEM_DRIVE, honoured only in test mode). `real_root_of()` is never redirected: it is a plain
string test on the path, the same in every process, so a test that moves the drive still cannot reach
the real folders.

A refusal is a `RealRootRefused`, which is an OSError: code that already handles a failed write (a
full disk, a locked file) handles this one the same way, and `os.makedirs(..., exist_ok=True)` on a
real folder that already exists stays quiet instead of failing.

This module imports nothing from the rest of the companion. server.py and payloads.py import it
before they compute a single path and call install_guard_hook() at import.

THE FOLDERS THEMSELVES (4.0.0). One root, <drive>\\Mutant Shop, holds Games\\PS4|PS5, Game
Mods\\PS4|PS5, Homebrews\\PS4|PS5 and Payloads\\PS4|PS5; the main drive is the one that held the
3.99.5 folders (main_drive), its Mutant Shop is the main root and the payload root, and its Games
the main library root. The rest of the module answers where things are (main_root, games_root,
payload_root, copy_dest), moves the two legacy folders into the new one with same-drive renames
only (migrate, its read-only plan mode, the journal folders-4.0.0.json; downgrade_safe_config and
rewrite_hash_paths for what follows a move), finds every fixed or removable drive that holds the
folder - never a network drive, never cloud storage (list_drives, DriveCache, library_roots,
payload_roots) - and walks a library root (walk_root) with the keys and the identity that keep
two drives apart (drive_key, base_key, item_identity, fold_copies, real_paths_equal). The
filesystem and the system are behind two seams a test replaces: `fs` (RealFs) and `os_api`
(OsApi). Nothing of it runs at import, and in test mode no drive is discovered and nothing is
moved unless may_migrate() says so.
"""
import atexit
import copy
import errno
import io
import json
import ntpath
import os
import re
import shutil
import socket
import sys
import tempfile
import threading
import time
from urllib.parse import quote

MAIN_NAME = "Mutant Shop"
LEGACY_GAMES = "Mutant Games"
LEGACY_PAYLOADS = "Mutant Payloads & HomeBrews"

# The per-process folder a test-mode process uses when nobody named one: <tempdir>\pms-test-<pid>.
_TEST_DIR_PREFIX = "pms-test-"


# ---------------------------------------------------------------------------------------------------
# Which process this is
# ---------------------------------------------------------------------------------------------------

def frozen():
    """True in the packaged exe (PyInstaller sets sys.frozen)."""
    return bool(getattr(sys, "frozen", False))


def _main_script_in_tools():
    """True when the main script of a source run sits in a folder named `tools`, at any depth.

    That covers tools/*.py, tools/ps4-itest/*.py, a single test started by hand and every test that
    imports the companion in-process. Never in the frozen exe: its main script is unpacked under the
    temporary folder, and a user whose Windows account or temporary folder happens to be called
    "tools" must not get an app that runs on a throw-away config. A frozen process is in test mode
    only through PMS_TEST_MODE."""
    if frozen():
        return False
    main = sys.modules.get("__main__")
    f = getattr(main, "__file__", None)
    if not isinstance(f, str) or not f:
        return False                    # python -c, an interactive session: no script to place
    try:
        p = os.path.realpath(f)
    except (OSError, ValueError):
        p = os.path.abspath(f)
    parts = os.path.normcase(os.path.dirname(p)).replace("/", os.sep).split(os.sep)
    return "tools" in parts


def _env_test_mode():
    # Any non-empty value, exactly as server.py has always read it.
    return bool(os.environ.get("PMS_TEST_MODE"))


# Decided once, at import. Test mode is sticky for the life of the process: a test that later drops
# PMS_TEST_MODE from its environment does not turn its process into one allowed to write.
_TEST_AT_IMPORT = _main_script_in_tools() or _env_test_mode()


def test_mode():
    """True in a test: PMS_TEST_MODE is set, or the main script of a source run lives in a `tools`
    folder (decided at import, see _main_script_in_tools). When it was true at import, the import set
    PMS_TEST_MODE=1 and, if PMS_CONFIG was unset, a temporary PMS_CONFIG
    (<tempdir>\\pms-test-<pid>\\config.json) for this process and the processes it starts."""
    return _TEST_AT_IMPORT or _env_test_mode()


def real_writes_allowed():
    """True only in the frozen exe outside test mode: the one process that may change the real
    folders. Every other process gets the audit hook and is refused there."""
    return frozen() and not test_mode()


# ---------------------------------------------------------------------------------------------------
# Where the code looks: the system drive
# ---------------------------------------------------------------------------------------------------

_DRIVE_ONLY = re.compile(r"^[A-Za-z]:[\\/]*$")


def _true_system_drive():
    """%SystemDrive% as "X:\\" (never redirected), else "C:\\"."""
    v = (os.environ.get("SystemDrive") or "").strip()
    if _DRIVE_ONLY.match(v):
        return v[0].upper() + ":\\"
    return "C:\\"


def _as_drive_dir(value):
    v = value.strip().strip('"')
    if _DRIVE_ONLY.match(v):
        return v[0].upper() + ":\\"     # "D:" alone would be D:'s CURRENT folder, not its root
    v = os.path.abspath(v)
    return v if v.endswith(("\\", "/")) else v + os.sep


def system_drive():
    """WHERE THE CODE LOOKS for its folders, ALWAYS ending in a path separator ("C:\\"), so both
    `system_drive() + MAIN_NAME` and os.path.join(system_drive(), MAIN_NAME) give a full path - a bare
    "C:" would give "C:Mutant Shop", a path relative to the drive's current folder.

    In test mode PMS_SYSTEM_DRIVE (a folder, the fake drive of a test) wins; outside test mode it is
    ignored and the caller's start-up log says so. Else %SystemDrive%, else "C:\\".

    This moves where the code LOOKS; it never changes what real_root_of() protects."""
    if test_mode():
        v = os.environ.get("PMS_SYSTEM_DRIVE")
        if v and v.strip():
            return _as_drive_dir(v)
    return _true_system_drive()


def _test_dir():
    """<tempdir>\\pms-test-<pid>: the folder a test-mode process uses for what nobody named for it
    (its config when PMS_CONFIG is unset; its payload and main roots when the config names none)."""
    return os.path.join(tempfile.gettempdir(), "%s%d" % (_TEST_DIR_PREFIX, os.getpid()))


def _real_key(p):
    try:
        p = os.path.realpath(p)
    except (OSError, ValueError):
        p = os.path.abspath(p)
    return os.path.normcase(os.path.normpath(p))


def _strictly_inside(child, parent):
    c, p = _real_key(child), _real_key(parent)
    return c != p and c.startswith(p.rstrip("\\/") + os.sep)


def may_migrate():
    """True when this process may move the app's folders: the frozen exe outside test mode; or a
    test that asked for it (PMS_ALLOW_MIGRATION == "1") AND whose system drive is a fake one strictly
    inside the temporary folder. Nothing else - a test that forgets PMS_SYSTEM_DRIVE never migrates
    the real drive."""
    if real_writes_allowed():
        return True
    if not test_mode() or os.environ.get("PMS_ALLOW_MIGRATION") != "1":
        return False
    try:
        return _strictly_inside(system_drive(), tempfile.gettempdir())
    except Exception:
        return False


# ---------------------------------------------------------------------------------------------------
# What is protected: the real folders
# ---------------------------------------------------------------------------------------------------

# At a DRIVE ROOT, any letter, matched on normcase(abspath(path)). abspath applies Windows' own
# rules for a name it rewrites ("Mutant Shop.\x" IS "Mutant Shop\x": one trailing dot of a folder, the
# trailing dots and spaces of the last name - measured), so the pattern needs no tolerance of its own
# and does not claim a name Windows reads as another folder ("Mutant Shop..\x"). An 8.3 short name
# (MUTANT~1, or the hashed MUxxxx~1 form) can name any of the three; such a name at a drive root is
# treated as one of them. ":" ends the name too (an alternate data stream).
#
# The same drive root has other spellings Windows makes by itself (all measured on this PC, read-only):
# the drive's administrative share (\\localhost\C$, \\127.0.0.1\C$, \\::1\C$, \\[::1]\C$,
# \\0--1.ipv6-literal.net\C$, \\<computer name>\C$, also behind \\?\UNC\ and \\.\UNC\) and the device
# namespace (\\?\Volume{GUID}\, \\.\HarddiskVolume3\, \\?\GLOBALROOT\Device\HarddiskVolume3\,
# \\?\GLOBALROOT\??\C:\, \\?\GLOBALROOT\Device\Mup\localhost\C$\). An administrative share of THIS PC
# is folded to the drive letter (_strip_device_prefix); one of any other machine is a drive root of
# that machine and is protected as it is spelled. A device path names its volume in a way a string
# cannot map to a letter, so in a device path a folder of one of these names ANYWHERE counts.
_NAME_RX = (r"(mutant shop|mutant games|mutant payloads & homebrews"
            r"|mutant~[0-9]+|mu[0-9a-f]{4}~[0-9]+)(?=\\|:|$)")
_ROOT_RE = re.compile(r"(?:([a-z]):|\\\\([^\\]+)\\([a-z])\$)\\" + _NAME_RX)
_DEVICE_NAME_RE = re.compile(r"\\" + _NAME_RX)
_ADMIN_SHARE_KEY_RE = re.compile(r"\\\\[^\\]+\\[a-z]\$(?=\\|$)")
_REAL_NAMES = {"mutant shop": MAIN_NAME, "mutant games": LEGACY_GAMES,
               "mutant payloads & homebrews": LEGACY_PAYLOADS}


def _as_text(path):
    """A path argument as text, or "" when it is not a path (a file descriptor, None, an object)."""
    if isinstance(path, str):
        return path
    if isinstance(path, bytes):
        try:
            return os.fsdecode(path)
        except (UnicodeError, ValueError):
            return ""
    if path is None or isinstance(path, int):
        return ""
    try:
        p = os.fspath(path)
    except TypeError:
        return ""
    return _as_text(p) if isinstance(p, (str, bytes)) else ""


# \\<host>\<letter>$ - a drive's administrative share, on any machine.
_ADMIN_SHARE_RE = re.compile(r"\\\\([^\\]+)\\([A-Za-z])\$(?=\\|$)")
_IPV6_LITERAL = ".ipv6-literal.net"


def _this_pc_names():
    """The names this PC answers to in a UNC path besides its addresses: localhost, the computer name
    and the host name (with the DNS domain when there is one). Worked out ONCE at import; no name is
    looked up."""
    names = {"localhost"}
    found = [os.environ.get("COMPUTERNAME") or ""]
    try:
        found.append(socket.gethostname())
    except Exception:
        pass
    dom = (os.environ.get("USERDNSDOMAIN") or "").strip().lower()
    for v in found:
        v = (v or "").strip().lower()
        if v:
            names.add(v)
            if dom:
                names.add(v + "." + dom)
    return frozenset(names)


_THIS_PC = _this_pc_names()


def _is_this_pc(host):
    """True when a UNC host is this PC: one of its names, or a loopback address (127.0.0.0/8, ::1, the
    IPv4-mapped ::ffff:127.x.x.x; bare, in brackets or in the ipv6-literal.net spelling). Pure string
    work, no lookup: an address of this PC on the LAN is not recognised, and its administrative share
    stays protected as the share of another machine (real_root_of)."""
    h = host.lower()
    if h in _THIS_PC:
        return True
    if h.endswith(_IPV6_LITERAL):
        h = h[:-len(_IPV6_LITERAL)].replace("-", ":").split("s", 1)[0]     # "s" starts a zone id
    elif h.startswith("[") and h.endswith("]"):
        h = h[1:-1]
    h = h.split("%", 1)[0]
    try:
        if ":" in h:
            a = socket.inet_pton(socket.AF_INET6, h)
            return a == b"\0" * 15 + b"\1" or (a[:12] == b"\0" * 10 + b"\xff\xff" and a[12] == 127)
        return socket.inet_pton(socket.AF_INET, h)[0] == 127
    except (OSError, ValueError, TypeError, AttributeError):
        return False


def _strip_device_prefix(s):
    """One spelling for a path that has several (`s` uses backslashes): \\\\?\\C:\\x and \\\\.\\C:\\x
    name C:\\x; \\\\?\\UNC\\srv\\share and \\\\.\\UNC\\srv\\share name \\\\srv\\share; and the
    administrative share of a drive of THIS PC (\\\\localhost\\C$\\x, \\\\127.0.0.1\\c$\\x,
    \\\\<computer name>\\C$\\x, also behind \\\\?\\UNC\\) names C:\\x. Any other device path is
    returned as it is - real_root_of reads it on its own."""
    if s.startswith("\\\\?\\") or s.startswith("\\\\.\\"):
        rest = s[4:]
        if len(rest) >= 2 and rest[1] == ":" and rest[0].isalpha():
            return rest
        if rest[:4].lower() != "unc\\":
            return s
        s = "\\\\" + rest[4:]
    if s.startswith("\\\\"):
        m = _ADMIN_SHARE_RE.match(s)
        if m and _is_this_pc(m.group(1)):
            return m.group(2).upper() + ":" + (s[m.end():] or "\\")    # "C:" alone is not the root
    return s


def _abs_key(text):
    """normcase(abspath(text)) with a device prefix dropped. Pure string work and the process's
    current folder: no file is opened and no audit event is raised (measured on Python 3.10), so the
    audit hook can call it without calling itself."""
    s = _strip_device_prefix(text.replace("/", "\\"))
    try:
        s = ntpath.abspath(s)
    except (OSError, ValueError, TypeError):
        s = ntpath.normpath(s)
    return ntpath.normcase(s)


def _shell_desktop():
    """The folder the Desktop really is (moved by the user or by OneDrive), asked once at import."""
    if os.name != "nt":
        return ""
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(1024)
        # CSIDL_DESKTOPDIRECTORY (0x10), SHGFP_TYPE_CURRENT (0): the folder as it is now.
        if ctypes.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, buf) == 0:
            return buf.value
    except Exception:
        pass
    return ""


def _desktop_roots():
    """[(compiled prefix test, the Desktop as shown)] - USERPROFILE\\Desktop, a OneDrive Desktop when
    OneDrive is there, and the Desktop folder the shell reports. Worked out ONCE at import, so
    real_root_of() stays a string test."""
    found = []
    up = os.environ.get("USERPROFILE")
    if up:
        found.append(ntpath.join(up, "Desktop"))
    for var in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        v = os.environ.get(var)
        if v:
            found.append(ntpath.join(v, "Desktop"))
    shell = _shell_desktop()
    if shell:
        found.append(shell)
    out, seen = [], set()
    for p in found:
        k = _abs_key(p)
        if not k or k in seen or len(k) <= 3:          # never a whole drive
            continue
        seen.add(k)
        out.append((re.compile(re.escape(k) + r"(?=\\|:|$)"), ntpath.normpath(p)))
    return tuple(out)


_DESKTOPS = _desktop_roots()


def _desktop_tails(roots):
    """[(compiled test, the Desktop as shown)] for the Desktop's path below its drive
    (\\users\\<name>\\desktop), for a spelling that names the drive in a way a string cannot map to a
    letter: an administrative share real_root_of does not fold, a device path (\\\\?\\Volume{GUID}\\).
    The same path on another drive counts too - refusing that is the careful side."""
    out = []
    for _rx, shown in roots:
        k = _abs_key(shown)
        if len(k) > 3 and k[1] == ":":
            out.append((re.compile(re.escape(k[2:]) + r"(?=\\|:|$)"), shown))
    return tuple(out)


_DESKTOP_TAILS = _desktop_tails(_DESKTOPS)


def _root_of_unc_or_device(key):
    """real_root_of for a key that starts with two backslashes and is not a real folder by _ROOT_RE:
    the Desktop behind an administrative share, and, in a device path that is not a drive letter or
    UNC (\\\\?\\Volume{GUID}\\, \\\\.\\HarddiskVolume3\\, \\\\?\\GLOBALROOT\\...), a folder named like
    a real one anywhere, or the Desktop's path below its drive anywhere."""
    m = _ADMIN_SHARE_KEY_RE.match(key)
    if m:
        for rx, shown in _DESKTOP_TAILS:
            if rx.match(key, m.end()):
                return shown
        return ""
    if key.startswith("\\\\?\\") or key.startswith("\\\\.\\"):
        m = _DEVICE_NAME_RE.search(key, 3)
        if m:
            return key[:m.start()] + "\\" + (_REAL_NAMES.get(m.group(1)) or m.group(1).upper())
        for rx, shown in _DESKTOP_TAILS:
            if rx.search(key, 3):
                return shown
    return ""


def real_root_of(path):
    """WHAT IS PROTECTED. The real folder `path` is at or under, else "".

    A real folder is `<X:>\\Mutant Shop`, `<X:>\\Mutant Games` or `<X:>\\Mutant Payloads & HomeBrews`
    at the root of ANY drive letter, or the user's Desktop. The answer is the folder's canonical
    spelling ("C:\\Mutant Games"; the Desktop as the system names it). A pure string test on
    normcase(abspath(path)): no file is opened and no drive or host is asked, so it is cheap, it works
    for a path that does not exist yet, and it is never redirected - not by PMS_SYSTEM_DRIVE, not by
    test mode.

    Every spelling Windows itself gives a drive root counts (see _ROOT_RE): an administrative share of
    this PC is the drive ("\\\\localhost\\C$\\Mutant Games\\x" -> "C:\\Mutant Games"), one of another
    machine is that machine's drive root ("\\\\pc2\\C$\\Mutant Games" as spelled), and a device path
    ("\\\\?\\Volume{GUID}\\Mutant Games") counts with a real folder's name anywhere in it. It cannot see
    through a junction, a symbolic link or a share that somebody made elsewhere and that points into a
    real folder."""
    text = _as_text(path)
    if not text:
        return ""
    key = _abs_key(text)
    m = _ROOT_RE.match(key)
    if m:
        name = _REAL_NAMES.get(m.group(4)) or m.group(4).upper()
        if m.group(1):
            return m.group(1).upper() + ":\\" + name
        return "\\\\" + m.group(2) + "\\" + m.group(3).upper() + "$\\" + name
    for rx, shown in _DESKTOPS:
        if rx.match(key):
            return shown
    if key.startswith("\\\\"):
        return _root_of_unc_or_device(key)
    return ""


# ---------------------------------------------------------------------------------------------------
# A config that names a real folder on purpose
# ---------------------------------------------------------------------------------------------------

def _cfg_key(value):
    """normcase(normpath()) of a configured folder - never abspath: a relative value names nothing."""
    return ntpath.normcase(ntpath.normpath(_strip_device_prefix(value.replace("/", "\\"))))


def _config_roots(cfg):
    """(where, value) for every folder the config names: library.main_root, payloads.root and each
    entry of library.local_paths."""
    if not isinstance(cfg, dict):
        return
    lib = cfg.get("library")
    pay = cfg.get("payloads")
    if isinstance(lib, dict):
        v = lib.get("main_root")
        if isinstance(v, str) and v.strip():
            yield "main_root", v
    if isinstance(pay, dict):
        v = pay.get("root")
        if isinstance(v, str) and v.strip():
            yield "payloads.root", v
    if isinstance(lib, dict):
        lp = lib.get("local_paths")
        if isinstance(lp, (list, tuple)):
            for v in lp:
                if isinstance(v, str) and v.strip():
                    yield "local_paths", v


def named_by_config(path, cfg):
    """True only when cfg.library.main_root, cfg.payloads.root or an entry of cfg.library.local_paths
    EQUALS (normcase, normpath) real_root_of(path). Never a parent of it: a config naming "C:\\"
    names no real folder. False when `path` is not under a real folder at all."""
    root = real_root_of(path)
    if not root:
        return False
    want = _cfg_key(root)
    for _where, v in _config_roots(cfg):
        if _cfg_key(v) == want:
            return True
    return False


def _default_games_keys():
    # The games folder earlier versions put into library.local_paths BY THEMSELVES (their default
    # config and their start-up both added it). In a merged config it is there whether or not anybody
    # chose it, so it never counts as naming that folder on purpose.
    return (_cfg_key("C:\\" + LEGACY_GAMES), _cfg_key(_true_system_drive() + LEGACY_GAMES))


def _named_on_purpose(root, cfg):
    want = _cfg_key(root)
    defaults = _default_games_keys()
    for where, v in _config_roots(cfg):
        k = _cfg_key(v)
        if k != want:
            continue
        if where == "local_paths" and k in defaults:
            continue
        return True
    return False


def _allowed(root, cfg):
    """May this process change the real folder `root`? Only in test mode, and only when the config
    names exactly that folder on purpose. A run from source that is not a test never may: it reads
    the real folders and never changes them."""
    return test_mode() and _named_on_purpose(root, cfg)


# ---------------------------------------------------------------------------------------------------
# The refusal, the explicit check and the hook
# ---------------------------------------------------------------------------------------------------

class RealRootRefused(OSError):
    """A change to a real folder refused in a process that may not make it.

    An OSError (errno EACCES), so existing handling of a failed write keeps working. Carries
    .what (the action), .path (as given) and .root (the real folder)."""

    def __init__(self, what="write", path="", root=""):
        self.what = what
        self.path = path
        text = _as_text(path) or repr(path)
        self.root = root or real_root_of(path)
        self.message = ("Refused to %s %s - it is inside %s, which only the installed app changes. A "
                        "test or a run from source never writes there; use a temporary folder."
                        % (what, text, self.root or "a real folder"))
        OSError.__init__(self, errno.EACCES, self.message, text)

    def __str__(self):
        return self.message

    def __reduce__(self):
        return (type(self), (self.what, self.path, self.root))


# Shared by every copy of this module in the process (a test may load the file a second time under
# another name): one hook, one config.
_STATE_ATTR = "_pms_real_root_guard"


def _shared_state():
    st = getattr(sys, _STATE_ATTR, None)
    if not isinstance(st, dict):
        st = {"hook": None, "cfg": None, "lock": threading.Lock()}
        setattr(sys, _STATE_ATTR, st)
    return st


_STATE = _shared_state()


def set_guard_config(cfg):
    """Hand the guard the config the server loaded (call again after every save). guard_write() with
    no cfg of its own and the audit hook read it; None forgets it (nothing is then named)."""
    _STATE["cfg"] = cfg if isinstance(cfg, dict) else None


def guard_write(path, cfg=None, what="write"):
    """Raise RealRootRefused(what, path) when `path` is under a real folder and this process may not
    change it; otherwise return. Call it before any write a test or a source run could reach, so the
    caller can log one line and skip - the audit hook is the backstop.

    `cfg` defaults to the config handed to set_guard_config(). Only in test mode can a config allow
    the write, and only by naming exactly that folder as library.main_root, payloads.root or a
    library.local_paths entry - except the legacy games folder of the system drive in local_paths,
    which earlier versions put there by themselves (name it as main_root to mean it)."""
    if real_writes_allowed():
        return
    root = real_root_of(path)
    if not root:
        return
    if _allowed(root, _STATE.get("cfg") if cfg is None else cfg):
        return
    raise RealRootRefused(what, path, root)


_WRITE_FLAGS = 0
for _flag in ("O_WRONLY", "O_RDWR", "O_CREAT", "O_TRUNC", "O_APPEND"):
    _WRITE_FLAGS |= getattr(os, _flag, 0)
del _flag

_PCT_RE = re.compile(r"(?:%[0-9A-Fa-f]{2})+")


def _pct_decode(s):
    """%XX escapes of a URI as UTF-8 text. No import, no audit event (the hook calls it)."""
    if "%" not in s:
        return s
    return _PCT_RE.sub(lambda m: bytes.fromhex(m.group(0).replace("%", "")).decode("utf-8", "replace"), s)


def _sqlite_file(database):
    """The file sqlite3.connect(database) may create or change, or "" when it touches none: ":memory:",
    "" (a private temporary database sqlite places itself), a URI opened read-only (mode=ro) or in
    memory (mode=memory, file::memory:). A "file:" name is read as a URI (uri=True); without uri=True
    sqlite takes it as a plain name, which Windows refuses (a colon inside a name), so reading it as a
    URI is never the less careful reading. The audit event gives `database` as bytes (Python 3.10,
    measured)."""
    text = _as_text(database)
    if not text or text == ":memory:":
        return ""
    if text[:5].lower() != "file:":
        return text
    rest = text[5:].split("#", 1)[0]
    rest, _sep, query = rest.partition("?")
    modes = []
    for part in query.split("&"):
        k, _eq, v = part.partition("=")
        if _pct_decode(k).lower() == "mode":
            modes.append(_pct_decode(v).lower())
    if modes and all(m in ("ro", "memory") for m in modes):
        return ""
    if rest.startswith("//"):                       # file://<authority>/path - "" or localhost
        _auth, slash, tail = rest[2:].partition("/")
        rest = slash + tail
    path = _pct_decode(rest)
    if len(path) >= 3 and path[0] == "/" and path[2] == ":" and path[1].isalpha():
        path = path[1:]                             # file:///C:/x - sqlite drops the slash on Windows
    if path in ("", ":memory:"):
        return ""
    return path


# audit event -> (which positional arguments are paths it changes, what the refusal says it refused).
# copyfile / copytree READ their source: only the destination counts, so copying out of a real folder
# still works. rename, move, link, symlink and a junction change (or point into) both ends. The rest
# change their one path. sqlite3.connect and _winapi.CreateJunction create their file or folder in C
# and raise no "open" / "os.mkdir" (measured, Python 3.10); _winapi.CreateFile is not watched - its
# 3.10 event carries the name garbled (an ANSI name read as UTF-16, measured) and the standard library
# uses it only for named pipes.
_HOOK_EVENTS = {
    "open": ((0,), "write"),
    "os.rename": ((0, 1), "rename"),               # os.replace raises this event too
    "os.mkdir": ((0,), "create"),
    "os.remove": ((0,), "remove"),                 # os.unlink too
    "os.rmdir": ((0,), "remove"),
    "os.truncate": ((0,), "truncate"),
    "os.utime": ((0,), "change"),
    "os.chmod": ((0,), "change"),
    "os.link": ((0, 1), "link"),
    "os.symlink": ((0, 1), "link"),
    "shutil.copyfile": ((1,), "copy into"),
    "shutil.copytree": ((1,), "copy into"),
    "shutil.move": ((0, 1), "move"),
    "shutil.rmtree": ((0,), "remove"),
    "sqlite3.connect": ((0,), "write"),            # (database,): read through _sqlite_file
    "_winapi.CreateJunction": ((0, 1), "link"),    # (target, new junction)
}


def _make_hook(state):
    """The audit hook. Cheap: one dict lookup for every event it does not watch (almost all of them),
    string work only for a write. It opens no file and asks no drive, so it raises no audit event of
    its own and cannot call itself. A fault of its own (a path argument it cannot read, an interpreter
    already tearing its modules down) lets the operation through instead of breaking it; the only
    exception it ever raises is RealRootRefused."""
    events = dict(_HOOK_EVENTS)
    wflags = _WRITE_FLAGS
    root_of = real_root_of
    allowed = _allowed
    refused = RealRootRefused
    sqlite_file = _sqlite_file

    def _pms_real_root_hook(event, args):
        spec = events.get(event)
        if spec is None:
            return
        try:
            if event == "open":
                # (path, mode, flags): mode is "r"/"w"/"a"/"x"/"r+" from open(), None from os.open();
                # flags are always there and carry O_WRONLY/O_RDWR/O_CREAT/O_TRUNC/O_APPEND for a write.
                mode = args[1] if len(args) > 1 else None
                flags = args[2] if len(args) > 2 else 0
                if not ((isinstance(flags, int) and flags & wflags)
                        or (isinstance(mode, str)
                            and ("w" in mode or "a" in mode or "x" in mode or "+" in mode))):
                    return
            elif event == "sqlite3.connect":
                args = (sqlite_file(args[0]) if args else "",)
            for i in spec[0]:
                if i >= len(args):
                    continue
                p = args[i]
                if p is None or isinstance(p, int):
                    continue                    # a file descriptor: nothing to place
                root = root_of(p)
                if root and not allowed(root, state.get("cfg")):
                    raise refused(spec[1], p, root)
        except refused:
            raise
        except Exception:
            return                              # never break an operation over the guard's own fault
    return _pms_real_root_hook


def install_guard_hook():
    """Add the audit hook, ONCE per process and only when this process may not write the real folders
    (not real_writes_allowed()). Returns True when the hook is in place, False in the installed app,
    which never gets one. An audit hook cannot be removed: it lasts as long as the process."""
    if real_writes_allowed():
        return False
    with _STATE["lock"]:
        if _STATE.get("hook") is None:
            hook = _make_hook(_STATE)
            sys.addaudithook(hook)
            _STATE["hook"] = hook
    return True


# ===================================================================================================
# 4.0.0 (CONTRACT C1-C5): one root, the migration, every drive that holds the folder.
# Pure Python + ctypes, with the filesystem and the OS behind two seams a test replaces: `fs` (what
# the migration and ensure_main_tree do to folders - RealFs) and `os_api` (what drive discovery and
# the walker ask the system - OsApi). Nothing below runs at import.
# ===================================================================================================

GAMES_DIR = "Games"
GAME_MODS_DIR = "Game Mods"
PAYLOADS_DIR = "Payloads"
HOMEBREWS_DIR = "Homebrews"
# Where somebody puts an update they downloaded themselves (companion/updates.py), in the main Mutant Shop alone.
UPDATES_DIR = "Updates"
# Never library content: walk_root prunes these at depth 0 of a "Mutant Shop" folder.
RESERVED_TOP = (GAMES_DIR, PAYLOADS_DIR, HOMEBREWS_DIR, GAME_MODS_DIR, UPDATES_DIR)
PLAT_DIRS = ("PS4", "PS5")
# The C2 tree under the main root, parents before children, the top level as Explorer lists it.
MAIN_TREE = tuple(d for top in (GAME_MODS_DIR, GAMES_DIR, HOMEBREWS_DIR, PAYLOADS_DIR)
                  for d in [top] + [os.path.join(top, p) for p in PLAT_DIRS]) + (UPDATES_DIR,)
_PAYLOAD_SIDE = (GAME_MODS_DIR, HOMEBREWS_DIR, PAYLOADS_DIR, UPDATES_DIR)
_PAYLOAD_TOPS = (PAYLOADS_DIR.lower(), HOMEBREWS_DIR.lower())   # what a legacy payload folder holds
JOURNAL_NAME = "folders-4.0.0.json"
JOURNAL_SCHEMA = 1
DRIVE_KEY_PREFIX = "PMSDRV-"

# Windows file attributes and reparse tags (winnt.h).
FILE_ATTRIBUTE_REPARSE_POINT = 0x400
FILE_ATTRIBUTE_OFFLINE = 0x1000
FILE_ATTRIBUTE_RECALL_ON_OPEN = 0x40000
FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS = 0x400000
CLOUD_ATTRS = FILE_ATTRIBUTE_OFFLINE | FILE_ATTRIBUTE_RECALL_ON_OPEN | FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS
_TAG_NAME_SURROGATE = 0x20000000          # a junction, a mount point, a symbolic link: names a target
_TAG_ONEDRIVE = 0x80000021                # the old OneDrive tag

# GetDriveTypeW
DRIVE_UNKNOWN, DRIVE_NO_ROOT_DIR, DRIVE_REMOVABLE, DRIVE_FIXED, DRIVE_REMOTE, DRIVE_CDROM, \
    DRIVE_RAMDISK = range(7)
_KEPT_TYPES = (DRIVE_FIXED, DRIVE_REMOVABLE)
_LEFT_OUT_WHY = {DRIVE_REMOTE: "network", DRIVE_CDROM: "disc", DRIVE_RAMDISK: "ram",
                 DRIVE_UNKNOWN: "unknown", DRIVE_NO_ROOT_DIR: "unknown"}
SEM_FAILCRITICALERRORS = 0x0001
PROBE_TIMEOUT_S = 2.0                      # C4.1: a probe that has not answered reads "not answering"
DRIVE_REPROBE_S = 60.0                     # C4.3: a changed bitmask or 60 s re-probes

# The migration's words: the journal's `why` (Settings shows set_why_<why>, CONTRACT C6).
WHY_EXE_INSIDE = "exe_inside"              # the running app, its folder or its config is inside
WHY_CLOUD = "cloud"
WHY_OTHER_VOLUME = "other_volume"
WHY_REPARSE = "reparse"
WHY_GAMES_INSIDE = "games_inside"          # precondition 7: the payload folder holds Games/Game Mods
WHY_IN_USE = "in_use"                      # a rename refused (a file open inside): next start
WHY_OFF = "off"                            # the user switched the drive off
WHY_ERROR = "error"
WHY_REFUSED = "refused"                    # the guard refused it (a test or a run from source)
WHY_NOT_ALLOWED = "not_allowed"            # migrate() where only may_migrate() may move folders
WHY_NOT_WINDOWS = "not_windows"
WHY_SAME_NAME = "same_name_in_new_folder"  # left behind: the new folder already has that name
# A legacy folder failing one of these never moves (C3 preconditions 2-5): nothing waits for it.
_PERMANENT_WHYS = (WHY_REPARSE, WHY_CLOUD, WHY_OTHER_VOLUME, WHY_EXE_INSIDE)
RENAME_RETRIES = 3                         # C3: a refused rename is retried 3 x 0.5 s, then deferred
RENAME_RETRY_S = 0.5
_IN_USE_WINERRORS = (5, 32, 33)            # access denied, sharing violation, lock violation
_NOT_SAME_DEVICE = 17


def _log(line):
    try:
        print("[folders] %s" % line)
    except Exception:
        pass


def _section(cfg, name):
    v = cfg.get(name) if isinstance(cfg, dict) else None
    return v if isinstance(v, dict) else {}


def _calm(fn, *a):
    """fn(*a), or False when it raises: a stat of a drive that went away is a "no", not a crash."""
    try:
        return fn(*a)
    except Exception:
        return False


def _drive_root_of(path):
    """"X:\\" for a path on a drive letter (in any spelling _strip_device_prefix folds), else ""."""
    s = _strip_device_prefix(_as_text(path).replace("/", "\\"))
    if len(s) >= 2 and s[1] == ":" and s[0].isalpha():
        return s[0].upper() + ":\\"
    return ""


def _letter_of(path):
    d = _drive_root_of(path)
    return d[:2] if d else ""


def _cmp(path):
    """The comparison key of a path: normcase(abspath()) with a device prefix dropped, no trailing
    separator (a drive root keeps its "x:\\")."""
    k = _abs_key(_as_text(path))
    return k if len(k) <= 3 else k.rstrip("\\")


def real_paths_equal(a, b):
    """Do two spellings name the same path? normcase(abspath()) of both, a \\\\?\\ (or \\\\.\\) prefix
    dropped and this PC's administrative share folded - pure string work, no file is opened (a
    junction or an 8.3 short name is NOT resolved). Empty, or not a path -> False."""
    ka, kb = _as_text(a), _as_text(b)
    if not ka or not kb:
        return False
    return _cmp(ka) == _cmp(kb)


def _inside(child, parent):
    """`child` equal to or under `parent`, compared as real_paths_equal compares."""
    c, p = _cmp(child), _cmp(parent)
    if not c or not p:
        return False
    return c == p or c.startswith(p.rstrip("\\") + "\\")


def is_shop_folder(path):
    """True for a folder named "Mutant Shop" (any case): the shape where Games, Payloads, Homebrews
    and Game Mods sit directly in the root a walker is given (C4.6)."""
    t = _as_text(path)
    if not t:
        return False
    return ntpath.basename(ntpath.normpath(t.replace("/", "\\"))).lower() == MAIN_NAME.lower()


# ---------------------------------------------------------------------------------------------------
# The seams: RealFs (what migrate does to folders) and OsApi (what discovery and the walker ask)
# ---------------------------------------------------------------------------------------------------

class RealFs(object):
    """The filesystem as migrate() and ensure_main_tree() see it. Reads: isdir, exists, lstat, stat,
    listdir, read_text. Writes - the ONLY ones a migration makes: mkdir, rename and rmdir (os.mkdir,
    os.rename, os.rmdir; never os.replace, never a copy, never rmtree) - plus write_text_atomic for
    the app's own journal beside its config. Each write asks guard_write first, so a test or a run
    from source is refused under a real folder before the audit hook has to."""

    def isdir(self, p):
        return os.path.isdir(p)

    def exists(self, p):
        return os.path.lexists(p)              # a dangling junction still takes the name

    def lstat(self, p):
        return os.lstat(p)

    def stat(self, p):
        return os.stat(p)

    def listdir(self, p):
        return os.listdir(p)

    def mkdir(self, p):
        guard_write(p, None, "create")
        os.mkdir(p)

    def rename(self, src, dst):
        guard_write(src, None, "move")
        guard_write(dst, None, "move")
        os.rename(src, dst)

    def rmdir(self, p):
        guard_write(p, None, "remove")
        os.rmdir(p)

    def read_text(self, p):
        with io.open(p, encoding="utf-8") as f:
            return f.read()

    def write_text_atomic(self, p, text):
        """The app's own small state file (the journal): a temporary file beside it, then
        os.replace - never a folder of the user's."""
        guard_write(p, None, "write")
        d = os.path.dirname(os.path.abspath(p)) or "."
        fd, tmp = tempfile.mkstemp(prefix=".pms_tmp_", dir=d)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(tmp, p)
        except BaseException:
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise


class OsApi(object):
    """The system as drive discovery (list_drives) and the walker (walk_root) see it. The drive calls
    are kernel32 through ctypes, loaded on first use; the rest is os.*. A test hands in a subclass
    that answers for drives this PC does not have."""

    _k32 = None

    def _kernel32(self):
        if OsApi._k32 is None:
            import ctypes
            from ctypes import wintypes
            k = ctypes.WinDLL("kernel32", use_last_error=True)
            k.GetLogicalDrives.restype = wintypes.DWORD
            k.GetLogicalDrives.argtypes = []
            k.GetDriveTypeW.restype = wintypes.UINT
            k.GetDriveTypeW.argtypes = [wintypes.LPCWSTR]
            k.QueryDosDeviceW.restype = wintypes.DWORD
            k.QueryDosDeviceW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
            k.GetVolumeInformationW.restype = wintypes.BOOL
            k.GetVolumeInformationW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD,
                                                ctypes.POINTER(wintypes.DWORD),
                                                ctypes.POINTER(wintypes.DWORD),
                                                ctypes.POINTER(wintypes.DWORD),
                                                wintypes.LPWSTR, wintypes.DWORD]
            k.SetThreadErrorMode.restype = wintypes.BOOL
            k.SetThreadErrorMode.argtypes = [wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
            OsApi._k32 = (ctypes, wintypes, k)
        return OsApi._k32

    def logical_drives(self):
        """GetLogicalDrives(): bit 0 = A:, bit 2 = C:, ..."""
        return int(self._kernel32()[2].GetLogicalDrives())

    def drive_type(self, root):
        """GetDriveTypeW("X:\\"): 2 removable, 3 fixed, 4 network, 5 disc, 6 RAM disk, 0/1 none."""
        return int(self._kernel32()[2].GetDriveTypeW(root))

    def dos_device(self, letter):
        """QueryDosDeviceW("X:"): its first target ("\\Device\\HarddiskVolume3"; "\\??\\C:\\x" for a
        SUBST), "" when it cannot be read."""
        c, _w, k = self._kernel32()
        buf = c.create_unicode_buffer(1024)
        n = k.QueryDosDeviceW(letter.rstrip(":\\") + ":", buf, 1024)
        return buf.value if n else ""

    def volume_info(self, root):
        """GetVolumeInformationW: (label, serial, file system), or None (no medium, locked, gone)."""
        c, w, k = self._kernel32()
        label = c.create_unicode_buffer(261)
        fsn = c.create_unicode_buffer(261)
        serial, maxlen, flags = w.DWORD(0), w.DWORD(0), w.DWORD(0)
        if not k.GetVolumeInformationW(root, label, 261, c.byref(serial), c.byref(maxlen),
                                       c.byref(flags), fsn, 261):
            return None
        return (label.value, int(serial.value), fsn.value)

    def disk_usage(self, root):
        u = shutil.disk_usage(root)
        return (int(u.total), int(u.free))

    def fail_critical_errors(self):
        """SetThreadErrorMode(SEM_FAILCRITICALERRORS) for THIS thread: an empty card reader answers
        "not ready" instead of putting a "There is no disk in the drive" box on the screen."""
        c, w, k = self._kernel32()
        old = w.DWORD(0)
        k.SetThreadErrorMode(SEM_FAILCRITICALERRORS, c.byref(old))

    def isdir(self, p):
        return os.path.isdir(p)

    def lstat(self, p):
        return os.lstat(p)

    def stat(self, p):
        return os.stat(p)

    def readlink(self, p):
        return os.readlink(p)

    def scandir(self, p):
        return os.scandir(p)


_REAL_FS = RealFs()
_REAL_OS = OsApi()


def _attrs_of(st):
    return int(getattr(st, "st_file_attributes", 0) or 0), int(getattr(st, "st_reparse_tag", 0) or 0)


def _is_cloud_tag(tag):
    # IO_REPARSE_TAG_CLOUD and CLOUD_1..CLOUD_F (0x9000x01A), and the old OneDrive tag.
    return (tag & 0xFFFF0FFF) == 0x9000001A or tag == _TAG_ONEDRIVE


def _under_onedrive(path):
    """At or under a OneDrive folder the environment names (OneDrive, OneDriveConsumer,
    OneDriveCommercial) - read when asked."""
    for var in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        v = (os.environ.get(var) or "").strip()
        if v and _inside(path, v):
            return True
    return False


def is_reparse(path, os_api=None):
    """True when `path` itself is a reparse point (attribute 0x400: a junction, a mount point, a
    symbolic link, a cloud placeholder). A path that cannot be read is not one."""
    api = os_api or _REAL_OS
    try:
        a, _t = _attrs_of(api.lstat(path))
    except (OSError, ValueError, TypeError):
        return False
    return bool(a & FILE_ATTRIBUTE_REPARSE_POINT)


def is_cloud(path, os_api=None):
    """True when `path` is cloud storage: its attributes say the data lives elsewhere (OFFLINE
    0x1000, RECALL_ON_OPEN 0x40000, RECALL_ON_DATA_ACCESS 0x400000), its reparse tag is a cloud
    placeholder's, or it is at or under a OneDrive folder the environment names. Reading a game from
    there downloads it first - the slow transfers this rule keeps out."""
    if _under_onedrive(path):
        return True
    api = os_api or _REAL_OS
    try:
        a, t = _attrs_of(api.lstat(path))
    except (OSError, ValueError, TypeError):
        return False
    return bool(a & CLOUD_ATTRS) or _is_cloud_tag(t)


def link_verdict(path, os_api=None, st=None):
    """What a folder is to the walker and to discovery: "" (an ordinary folder, or a link whose
    target is on a local FIXED or REMOVABLE volume - used like a folder), "cloud" (cloud storage, or
    a link into it), "network" (a link to a share or onto a network drive) or "link" (a link whose
    target cannot be read, or lies on a drive discovery never uses: a disc, a RAM disk, a letter
    with no volume). `st` is its lstat when the caller already has one."""
    api = os_api or _REAL_OS
    if st is None:
        try:
            st = api.lstat(path)
        except (OSError, ValueError, TypeError):
            return ""
    a, tag = _attrs_of(st)
    if a & CLOUD_ATTRS or _is_cloud_tag(tag) or _under_onedrive(path):
        return "cloud"
    if not a & FILE_ATTRIBUTE_REPARSE_POINT or not tag & _TAG_NAME_SURROGATE:
        return ""                               # a real folder (also one with a non-link tag)
    try:
        target = _as_text(api.readlink(path))
    except (OSError, ValueError, TypeError, NotImplementedError):
        return "link"
    t = _strip_device_prefix(target.replace("/", "\\"))
    if t.startswith("\\\\?\\") or t.startswith("\\\\.\\"):
        return ""                               # \\?\Volume{GUID}\: a volume of this PC (a mount)
    if t.startswith("\\\\"):
        return "network"                        # a share
    d = _drive_root_of(t)
    if not d:
        return "link"
    try:
        dt = int(api.drive_type(d))
    except Exception:
        dt = DRIVE_UNKNOWN
    if dt == DRIVE_REMOTE:
        return "network"
    if dt not in _KEPT_TYPES:
        return "link"                           # C4.6: followed only onto a FIXED or REMOVABLE volume
    if is_cloud(t, api):
        return "cloud"
    return ""


def _quiet_errors(api):
    """SEM_FAILCRITICALERRORS for the CALLING thread (C4.1), asked before that thread touches a
    folder on a drive that may have no medium. The probes ask for it in their own threads; walk_root
    and library_roots run on the caller's (the library watch thread, a request handler), and a card
    reader keeps its letter when its card is pulled - without it, the first read there could put a
    "There is no disk in the drive" box on the screen. Asked once per call (it only sets a flag of
    the thread); a seam without the call, or a system without it, is left as it is."""
    fn = getattr(api, "fail_critical_errors", None)
    if fn is None:
        return False
    try:
        fn()
        return True
    except Exception:
        return False


def _is_network_path(path, net_letters=()):
    """A share (\\\\server\\share), or a path on a letter discovery found to be a network drive."""
    s = _strip_device_prefix(_as_text(path).replace("/", "\\"))
    if s.startswith("\\\\?\\") or s.startswith("\\\\.\\"):
        return False
    if s.startswith("\\\\"):
        return True
    return bool(_letter_of(s)) and _letter_of(s).upper() in net_letters


# ---------------------------------------------------------------------------------------------------
# Where things are: the main drive and its roots (CONTRACT C1)
# ---------------------------------------------------------------------------------------------------

def _main_drive_for(cfg, isdir, fallback):
    """The 3.99.5 rule on its own (main_drive outside test mode): the drive of library.root when the
    config sets it and that folder is there; else C: when C:\\Mutant Games or C:\\Mutant Shop is
    there (3.99.5 wrote "C:\\Mutant Games" as a literal, so a PC whose Windows is on D: kept its games
    on C:); else `fallback`."""
    r = _section(cfg, "library").get("root")
    if isinstance(r, str) and r.strip():
        d = _drive_root_of(r.strip())
        if d and _calm(isdir, r.strip()):
            return d
    c = "C:\\"
    if _calm(isdir, c + LEGACY_GAMES) or _calm(isdir, c + MAIN_NAME):
        return c
    return fallback


def main_drive(cfg=None, fs=None):
    """THE DRIVE THAT HOLDS THE 3.99.5 ROOT (3.99.5 wrote "C:" as a literal), always "X:\\" with its separator - see
    _main_drive_for; %SystemDrive% only when nothing was there. In test mode: system_drive() (a
    test's fake drive, or the real one: where the code LOOKS). Its roots keep un-namespaced install
    keys (C4.5)."""
    if test_mode():
        return system_drive()
    return _main_drive_for(cfg, (fs or _REAL_FS).isdir, system_drive())


_TEST_MAIN_MADE = []


def _own_test_folder(path, pid):
    """May the exit-time clean-up remove `path`? Only while it is exactly this process's own
    <temporary folder>\\pms-test-<pid>\\Mutant Shop ON DISK: neither it nor the folder above it is a
    junction, a symbolic link or another reparse point, and its real path (every link resolved) is
    that same path under the real temporary folder. shutil.rmtree refuses a link only at the top
    and walks through one in a parent, so a link left under this process's name - pointing at a
    drive's Mutant Shop, say - would otherwise have the clean-up empty the folder it points at."""
    try:
        base = tempfile.gettempdir()
        parent = os.path.join(base, "%s%d" % (_TEST_DIR_PREFIX, pid))
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(os.path.join(parent, MAIN_NAME)):
            return False
        for p in (parent, path):
            if not os.path.lexists(p):
                continue
            if os.path.islink(p) or _attrs_of(os.lstat(p))[0] & FILE_ATTRIBUTE_REPARSE_POINT:
                return False
        want = os.path.join(os.path.realpath(base), "%s%d" % (_TEST_DIR_PREFIX, pid), MAIN_NAME)
        return os.path.normcase(os.path.realpath(path)) == os.path.normcase(want)
    except (OSError, ValueError, TypeError):
        return False


def _drop_test_main(path, pid):
    if os.getpid() != pid:
        return
    if not _own_test_folder(path, pid):
        return
    shutil.rmtree(path, ignore_errors=True)
    try:
        os.rmdir(os.path.dirname(path))        # only when nothing else is left in it
    except OSError:
        pass


def _test_main_root():
    """<tempdir>\\pms-test-<pid>\\Mutant Shop - the folder payloads.source_root gives a test too -
    removed when the process that asked for it ends (only while it is still that plain folder:
    _own_test_folder)."""
    d = os.path.join(_test_dir(), MAIN_NAME)
    if not _TEST_MAIN_MADE and not real_root_of(d):
        _TEST_MAIN_MADE.append(d)
        atexit.register(_drop_test_main, d, os.getpid())
    return d


def main_root(cfg=None, fs=None):
    """The main root: library.main_root when the config names one, else <main drive>\\Mutant Shop.
    In test mode (CONTRACT C0.2) a config that names none gets <tempdir>\\pms-test-<pid>\\Mutant Shop
    - except under may_migrate(), where it is the fake drive's Mutant Shop."""
    v = _section(cfg, "library").get("main_root")
    if isinstance(v, str) and v.strip():
        return os.path.normpath(v.strip())
    if test_mode() and not may_migrate():
        return _test_main_root()
    return os.path.join(main_drive(cfg, fs), MAIN_NAME)


def games_root(cfg=None, fs=None):
    """<main root>\\Games - the main library root."""
    return os.path.join(main_root(cfg, fs), GAMES_DIR)


def payload_root(cfg=None, fs=None):
    """Where payloads, homebrews and game mods live (catalogue paths stay "Payloads/PS5/..." relative
    to it): payloads.root when the config names one; else the main root when it holds Payloads or
    Homebrews, or when the main drive's legacy payload folder is gone; else that legacy folder,
    while its move is deferred or skipped (C3). In test mode without may_migrate() the main root - a
    temporary folder unless the config names one - never a legacy folder (C0.2)."""
    v = _section(cfg, "payloads").get("root")
    if isinstance(v, str) and v.strip():
        return os.path.normpath(v.strip())
    mr = main_root(cfg, fs)
    if test_mode() and not may_migrate():
        return mr
    f = fs or _REAL_FS
    if any(_calm(f.isdir, os.path.join(mr, t)) for t in (PAYLOADS_DIR, HOMEBREWS_DIR)):
        return mr
    legacy = os.path.join(main_drive(cfg, fs), LEGACY_PAYLOADS)
    if _calm(f.isdir, legacy):
        return legacy
    return mr


def copy_dest(cfg, plat, fs=None):
    """Where a game copied from another PC lands: <games root>\\PS4 or \\PS5 (anything else: the games
    root itself, with its separator - the shape the 3.99.5 call sites built).
    WHILE THE MAIN DRIVE'S MOVE WAITS (C3 "S1, P refused": nothing is created under the new name -
    ensure_main_tree answers "deferred" for the same reason) the copy lands in 3.99.5's own games
    folder, <main drive>\\Mutant Games\\PS4|PS5: still a library root, seen by a 3.99.5 started
    meanwhile, and moved with the rest by the one rename that is waiting."""
    p = plat.strip().upper() if isinstance(plat, str) else ""
    waiting = _games_while_move_waits(cfg, fs)
    if waiting:
        return os.path.join(waiting, p if p in PLAT_DIRS else "")
    return os.path.join(games_root(cfg, fs), p if p in PLAT_DIRS else "")


def games_folder_now(cfg=None, fs=None):
    """Where games go now (copy_dest's rule, without the platform folder): the games root, or 3.99.5's
    <main drive>\\Mutant Games while the main drive's move waits."""
    return _games_while_move_waits(cfg, fs) or games_root(cfg, fs)


# What a press that would make the main folder hears while the 3.99.5 folders wait to be moved into
# it (C3 "S1, P refused"): the server's Finish moving answers and a game's mod (payloads.write_root).
MOVE_WAITS_SENTENCE = ("The old folders have not been moved into Mutant Shop yet - close what uses "
                       "them, then press Finish moving.")


def main_move_waits(cfg=None, fs=None):
    """True while the main drive's move waits and the main root is not there yet - ensure_main_tree's
    and copy_dest's condition: nothing may be created under the new name then (C3 "S1, P refused":
    the move makes it with one rename; a folder made first turns that rename into a merge)."""
    return bool(_games_while_move_waits(cfg, fs))


def _games_while_move_waits(cfg, fs=None):
    """<main drive>\\Mutant Games while the main drive's move waits and the main root is not there
    yet (ensure_main_tree's own condition), else ""."""
    f = fs or _REAL_FS
    root = main_root(cfg, fs)
    md = main_drive(cfg, fs)
    if not _calm(f.isdir, root) and real_paths_equal(root, os.path.join(md, MAIN_NAME)) \
            and _a_move_waits(f, md):
        return os.path.join(md, LEGACY_GAMES)
    return ""


def _tree_dirs(root, payload_side=True):
    rel = [d for d in MAIN_TREE if payload_side or d.split(os.sep)[0] not in _PAYLOAD_SIDE]
    return [root] + [os.path.join(root, d) for d in rel]


def _a_move_waits(f, drive, keep_out=()):
    """True when a legacy folder of `drive` is there and its move can still happen - one that fails
    a PERMANENT precondition (reparse, cloud, other_volume, exe_inside: C3 1-5) never moves and
    waits for nothing; Games inside the payload folder (precondition 7) waits for the user."""
    run = _Run(f, _log, True, None)
    keep = [p for p in (keep_out or ()) if p]
    if frozen():
        keep.append(sys.executable)
    for name, payload in ((LEGACY_PAYLOADS, True), (LEGACY_GAMES, False)):
        src = os.path.join(drive, name)
        if run.isdir(src) and _preconditions(run, src, drive, keep, payload) not in _PERMANENT_WHYS:
            return True
    return False


def ensure_main_tree(cfg=None, fs=None, log=None, keep_out=()):
    """Create the C2 tree under the main root - the main drive only; nothing on another drive is ever
    created by itself. {ok, root, created, error?, refused?, deferred?}.
      * NOTHING UNDER THE NEW NAME WHILE A MOVE WAITS (C3 "S1, P refused"): when the main root is the
        main drive's Mutant Shop, is not there yet, and a legacy folder is whose move can still
        happen, nothing is created - the migration makes it with one rename; making it first would
        turn that rename into a merge. A legacy folder that never moves (a link, cloud storage,
        another volume, the app inside it - `keep_out` names the app's own paths as for migrate)
        waits for nothing: the tree is made beside it.
      * While the payloads still live in a legacy folder (its move deferred or skipped, and the
        config names no payloads.root) only the Games side is made: an empty Payloads here would
        make payload_root() turn away from the folder that holds them.
    Each folder is asked for first (guard_write): a test or a run from source never creates one under
    a real folder."""
    f = fs or _REAL_FS
    log = log or _log
    root = main_root(cfg, fs)
    md = main_drive(cfg, fs)
    if not _calm(f.isdir, root) and real_paths_equal(root, os.path.join(md, MAIN_NAME)):
        if _a_move_waits(f, md, keep_out):
            return {"ok": False, "deferred": True, "root": root, "created": [],
                    "error": "the folders have not been moved yet"}
    pv = _section(cfg, "payloads").get("root")
    configured = isinstance(pv, str) and bool(pv.strip())
    payload_side = configured or real_paths_equal(payload_root(cfg, fs), root)
    created = []
    for p in _tree_dirs(root, payload_side):
        try:
            if _calm(f.isdir, p):
                continue
            f.mkdir(p)
            created.append(p)
        except RealRootRefused as e:
            log(str(e))
            return {"ok": False, "refused": True, "error": str(e), "created": created, "root": root}
        except OSError as e:
            return {"ok": False, "error": str(e), "created": created, "root": root}
    return {"ok": True, "root": root, "created": created}


# ---------------------------------------------------------------------------------------------------
# Every drive that holds the folder (CONTRACT C4.1-C4.3)
# ---------------------------------------------------------------------------------------------------

def _norm_serial(serial):
    """A volume serial as 8 upper-case hex digits ("98907206"), or "" when it is not one."""
    if isinstance(serial, bool) or serial is None:
        return ""
    if isinstance(serial, int):
        return "%08X" % (serial & 0xFFFFFFFF) if serial >= 0 else ""
    s = str(serial).strip().upper()
    if s.startswith("0X"):
        s = s[2:]
    if not s or len(s) > 8 or any(ch not in "0123456789ABCDEF" for ch in s):
        return ""
    return s.zfill(8)


def _drive_folders(api, root):
    """The app's folders at a drive root (C4.1). The marker, first match wins: X:\\Mutant Shop\\Games;
    X:\\Mutant Shop holding PS4|PS5 directly; the legacy X:\\Mutant Games."""
    shop = root + MAIN_NAME
    sg = os.path.join(shop, GAMES_DIR)
    lg = root + LEGACY_GAMES
    lp = root + LEGACY_PAYLOADS
    isdir = api.isdir
    has_shop = _calm(isdir, shop)
    out = {"shop": shop if has_shop else "", "folder": "", "legacy": False,
           "legacy_games": lg if _calm(isdir, lg) else "",
           "legacy_payloads": lp if _calm(isdir, lp) else "", "payload_folder": ""}
    if has_shop and _calm(isdir, sg):
        out["folder"] = sg
    elif has_shop and any(_calm(isdir, os.path.join(shop, p)) for p in PLAT_DIRS):
        out["folder"] = shop
    elif out["legacy_games"]:
        out["folder"] = lg
        out["legacy"] = True
    if has_shop and any(_calm(isdir, os.path.join(shop, t)) for t in _PAYLOAD_SIDE if t != UPDATES_DIR):
        out["payload_folder"] = shop
    return out


def _chain_verdict(api, root, path):
    """link_verdict of every folder from below the drive root down to `path`: the first that is not
    "" (a cloud folder, or a link into the cloud or onto a network drive) decides."""
    rel = path[len(root):].strip("\\")
    cur = root.rstrip("\\")
    for part in [p for p in rel.split("\\") if p]:
        cur = cur + "\\" + part
        v = link_verdict(cur, api)
        if v:
            return v
    return ""


def _probe_letter(api, letter, box):
    """One drive, in its own daemon thread (probe_drives waits PROBE_TIMEOUT_S for it). Writes what it
    learns into `box` as it goes, so a probe that hangs half way still says how far it got."""
    try:
        try:
            api.fail_critical_errors()
            box["sem"] = True
        except Exception:
            box["sem"] = False
        root = letter + ":\\"
        box["type_code"] = int(api.drive_type(root))
        if box["type_code"] not in _KEPT_TYPES:
            return
        try:
            dev = _as_text(api.dos_device(letter))
        except Exception:
            dev = ""
        box["dos"] = dev
        if dev.startswith("\\??\\"):
            return                              # SUBST: a folder of another drive under a letter
        vi = api.volume_info(root)
        if not vi:
            box["vol"] = None
            return
        box["vol"] = (str(vi[0] or ""), _norm_serial(vi[1]), str(vi[2] or ""))
        try:
            box["usage"] = tuple(api.disk_usage(root))
        except Exception:
            box["usage"] = None
        f = _drive_folders(api, root)
        verdicts = {}

        def verdict(p):
            if p not in verdicts:
                verdicts[p] = _chain_verdict(api, root, p)
            return verdicts[p]
        for k in ("payload_folder", "legacy_games", "legacy_payloads"):
            if f[k] and verdict(f[k]):
                f[k] = ""                       # a cloud or network one is not used either - also
                                                # when it is the marker folder itself (C4.1, C5)
        if f["folder"]:
            box["cloud"] = verdict(f["folder"])
        box["folders"] = f
    except Exception as e:
        box["error"] = "%s: %s" % (type(e).__name__, e)
    finally:
        box["done"] = True


# Probe threads that never came back, by (id(os_api), letter): a hung drive has ONE probe thread,
# never a new one every minute; the probe after it returns starts afresh.
_HUNG = {}


def _drive_record(letter, box):
    vol = box.get("vol") or ("", "", "")
    usage = box.get("usage") or (None, None)
    f = box.get("folders") or {}
    d = {"letter": letter + ":", "root": letter + ":\\", "serial": vol[1], "label": vol[0],
         "fs": vol[2], "type": "removable" if box.get("type_code") == DRIVE_REMOVABLE else "fixed",
         "total": usage[0], "free": usage[1], "folder": f.get("folder", ""),
         "legacy": bool(f.get("legacy")), "shop": f.get("shop", ""),
         "payload_folder": f.get("payload_folder", ""), "legacy_games": f.get("legacy_games", ""),
         "legacy_payloads": f.get("legacy_payloads", ""), "state": "ok", "why": "", "titles": None}
    if box.get("hung"):
        d["state"] = "not-answering"
        d["type"] = {DRIVE_REMOVABLE: "removable", DRIVE_FIXED: "fixed"}.get(box.get("type_code"), "")
    elif box.get("error") or ("vol" in box and box.get("vol") is None):
        d["state"] = "not-ready"
        d["why"] = box.get("error", "")
    elif box.get("cloud"):
        d["state"] = "cloud"
        d["why"] = box["cloud"]
    return d


def probe_drives(os_api=None, timeout=PROBE_TIMEOUT_S, hung=None, mask=None):
    """Discovery (C4.1), the full answer: {"drives": [Drive], "left_out": [{letter, why}], "mask":
    bitmask, "at": time}. FIXED and REMOVABLE drives are kept (a USB hard disk reports fixed, a stick
    removable); a network drive, a disc, a RAM disk, a letter with no root and a SUBST are left out
    (never scanned; counted for Settings). Each letter is probed in its own daemon thread under
    SEM_FAILCRITICALERRORS; one that has not answered within `timeout` reads "not-answering" and is
    asked again at a later probe (its thread is never doubled). A drive whose volume cannot be read
    (an empty card reader, a locked volume) reads "not-ready". Nothing is created anywhere."""
    api = os_api if os_api is not None else _default_os_api()
    rep = {"drives": [], "left_out": [], "mask": 0, "at": time.time()}
    if api is None:
        return rep
    hung = _HUNG if hung is None else hung
    try:
        mask = int(api.logical_drives()) if mask is None else int(mask)
    except Exception:
        return rep
    rep["mask"] = mask
    slots = []
    for i in range(26):
        if not (mask >> i) & 1:
            continue
        letter = chr(65 + i)
        hk = (id(api), letter)
        prev = hung.get(hk)
        if prev is not None and prev.is_alive():
            slots.append((letter, None, {"hung": True, "type_code": getattr(prev, "pms_type", None)}))
            continue
        hung.pop(hk, None)
        box = {}
        t = threading.Thread(target=_probe_letter, args=(api, letter, box),
                             name="pms-drive-probe-%s" % letter, daemon=True)
        t.start()
        slots.append((letter, t, box))
    deadline = time.monotonic() + max(0.0, float(timeout))
    for letter, t, box in slots:
        if t is not None:
            t.join(max(0.0, deadline - time.monotonic()))
            if t.is_alive() and not box.get("done"):
                t.pms_type = box.get("type_code")
                hung[(id(api), letter)] = t
                box = dict(box, hung=True)
            else:
                box = dict(box)
        tc = box.get("type_code")
        if box.get("hung") and tc in (None,) + _KEPT_TYPES:
            rep["drives"].append(_drive_record(letter, box))
        elif tc not in _KEPT_TYPES:
            rep["left_out"].append({"letter": letter + ":", "why": _LEFT_OUT_WHY.get(tc, "unknown")})
        elif str(box.get("dos") or "").startswith("\\??\\"):
            rep["left_out"].append({"letter": letter + ":", "why": "subst"})
        else:
            rep["drives"].append(_drive_record(letter, box))
    return rep


def list_drives(os_api=None, timeout=PROBE_TIMEOUT_S):
    """[Drive] - every FIXED / REMOVABLE drive of this PC (C4.1). Drive = {letter, root, serial,
    label, fs, type: "fixed"|"removable", free, total, folder (the marker folder, or ""), legacy (the
    marker is a legacy Mutant Games), shop, payload_folder, legacy_games, legacy_payloads, state:
    "ok"|"not-ready"|"not-answering"|"cloud", why, titles (None - the library fills it)}. This
    PROBES the drives: request handlers read DRIVES (the cache) instead."""
    return probe_drives(os_api, timeout)["drives"]


def _default_os_api():
    """The real system - or None where discovery never runs: test mode (C0.2) and off Windows."""
    if test_mode() or sys.platform != "win32":
        return None
    return _REAL_OS


def _drives_sig(rep):
    return (tuple((d.get("letter"), d.get("serial"), d.get("state"), d.get("folder"),
                   d.get("payload_folder"), d.get("legacy_games"), d.get("legacy_payloads"))
                  for d in rep.get("drives") or ()),
            tuple((x.get("letter"), x.get("why")) for x in rep.get("left_out") or ()))


class DriveCache(object):
    """The drive list the app works from (C4.3). The library watch thread calls tick() every tick:
    it reads the bitmask (microseconds) and re-probes only when the bitmask changed or the list is
    `max_age` (60 s) old; tick() returns True when the list changed (the caller rescans at once).
    Everything else reads the cached answer and never probes. In test mode and off Windows no
    discovery runs unless a test hands in its own os_api."""

    def __init__(self, os_api=None, max_age=DRIVE_REPROBE_S, timeout=PROBE_TIMEOUT_S, clock=None):
        self._api = os_api
        self._max_age = float(max_age)
        self._timeout = float(timeout)
        self._clock = clock or time.monotonic
        self._lock = threading.Lock()
        self._rep = {"drives": [], "left_out": [], "mask": 0, "at": 0.0}
        self._probed_at = None
        self._hung = {}

    def tick(self, force=False):
        api = self._api if self._api is not None else _default_os_api()
        if api is None:
            return False
        try:
            mask = int(api.logical_drives())
        except Exception:
            return False
        now = self._clock()
        with self._lock:
            due = (force or self._probed_at is None or mask != self._rep.get("mask")
                   or now - self._probed_at >= self._max_age)
        if not due:
            return False
        rep = probe_drives(api, self._timeout, self._hung, mask=mask)
        with self._lock:
            old, self._rep, self._probed_at = self._rep, rep, now
        return _drives_sig(old) != _drives_sig(rep)

    def drives(self):
        with self._lock:
            return [dict(d) for d in self._rep.get("drives") or ()]

    def left_out(self):
        with self._lock:
            return [dict(x) for x in self._rep.get("left_out") or ()]

    def report(self):
        with self._lock:
            r = dict(self._rep)
        r["drives"] = [dict(d) for d in r.get("drives") or ()]
        r["left_out"] = [dict(x) for x in r.get("left_out") or ()]
        return r

    def network_letters(self):
        with self._lock:
            return set(str(x.get("letter") or "").upper() for x in self._rep.get("left_out") or ()
                       if x.get("why") == "network")

    def note_folder(self, serial, folder, shop=""):
        """The app has just made `folder` (<X:>\\Mutant Shop\\Games) on a listed drive (POST
        /api/pc/drives/folder): its record says so at once, without a probe - Settings and the roots
        must not offer "Make a folder here" again until the next probe, which finds the same folder.
        True when a record of that serial was there."""
        want = _norm_serial(serial)
        if not want or not folder:
            return False
        with self._lock:
            for d in self._rep.get("drives") or ():
                if _norm_serial(d.get("serial")) == want:
                    d["folder"], d["legacy"] = folder, False
                    if shop:
                        d["shop"] = shop
                    return True
        return False


DRIVES = DriveCache()


def drive_use(cfg, serial):
    """The user's choice for a drive, by VOLUME SERIAL (never its letter: letters move between
    plugs) - True, False, or None when they never chose (C4.2: then used when the folder is there).
    cfg.library.drives = {"<serial>": {"use": bool}}."""
    want = _norm_serial(serial)
    d = _section(cfg, "library").get("drives")
    if not want or not isinstance(d, dict):
        return None
    for k, v in d.items():
        if _norm_serial(k) == want and isinstance(v, dict) and isinstance(v.get("use"), bool):
            return v["use"]
    return None


def drives_view(cfg, drives=None, fs=None):
    """The drive list for Settings: each Drive plus `main` (the main drive) and `use` (the choice in
    force: the main drive always; else the user's; else "used when a folder is there" - any folder
    library_roots or payload_roots would use, a legacy one included)."""
    ml = _letter_of(main_drive(cfg, fs))
    out = []
    for d in (DRIVES.drives() if drives is None else drives):
        v = dict(d)
        v["main"] = bool(ml) and str(d.get("letter") or "").upper() == ml
        u = drive_use(cfg, d.get("serial"))
        there = any(d.get(k) for k in ("folder", "payload_folder", "legacy_games", "legacy_payloads"))
        v["use"] = True if v["main"] else (u if u is not None else there)
        out.append(v)
    return out


# ---------------------------------------------------------------------------------------------------
# The roots the library and the payload panel walk (CONTRACT C4.4, C5)
# ---------------------------------------------------------------------------------------------------

def _root(path, kind, **kw):
    r = {"path": path, "kind": kind, "drive_serial": "", "letter": _letter_of(path), "label": "",
         "main": False, "removable": False, "network": False, "state": "ok", "source": "custom",
         "key_serial": "", "shop": is_shop_folder(path), "exclude": [], "why": ""}
    r.update(kw)
    return r


def _walked_by(path, root):
    """Does the walk of the active root `root` reach `path`? At or under it - except under a
    RESERVED_TOP child of a root that prunes them (a Mutant Shop folder: walk_root never enters its
    Games, Payloads, Homebrews or Game Mods)."""
    if not _inside(path, root["path"]):
        return False
    if root.get("shop"):
        rest = _cmp(path)[len(_cmp(root["path"]).rstrip("\\")) + 1:]
        if rest and rest.split("\\", 1)[0] in _RESERVED_LOWER:
            return False
    return True


def _dedupe_roots(cands):
    """Equal or nested roots are walked once (C4.4): a root equal to an earlier one, or one an
    earlier ACTIVE root's walk reaches (_walked_by), is dropped; one that holds earlier active roots
    lists them in `exclude` (walk_root does not enter them)."""
    out, active = [], []
    for r in cands:
        if any(real_paths_equal(r["path"], o["path"]) for o in out):
            continue
        if any(_walked_by(r["path"], a) for a in active):
            continue
        if r["state"] == "ok":
            r["exclude"] = [a["path"] for a in active if _inside(a["path"], r["path"])]
            active.append(r)
        out.append(r)
    return out


def _drive_order(drives):
    return sorted(drives or (), key=lambda d: (0 if d.get("type") == "fixed" else 1,
                                               str(d.get("letter") or "")))


def library_roots(cfg=None, drives=None, fs=None, os_api=None):
    """Every games root, in the order the library walks them (C4.4) - the FIRST holder of a game is
    the item, later ones are its copies (C4.7):
      1. the main games root (<main root>\\Games);
      2. the main drive's legacy Mutant Games while it is there (a deferred move, items left behind,
         or the trees a 3.99.5 recreated) - never in test mode without may_migrate();
      3. each used FIXED drive's marker folder by letter, then each REMOVABLE one (and a legacy
         Mutant Games beside a new folder on the same drive);
      4. the custom library.local_paths entries - a network one is KEPT (network: True: the slower
         cadence and a Settings warning); a cloud one is listed with state "cloud", a gone one
         "missing".
    A folder of rules 2 and 4 that is a link onto a share or a network drive is such a network
    root too (3.99.5 walked it; it stays active, with the cadence and the warning); one that is or
    leads into cloud storage is listed "cloud". The calling thread is put under
    SEM_FAILCRITICALERRORS first (_quiet_errors).
    Root = {path, kind: "games", drive_serial, letter, label, main, removable, network, state:
    "ok"|"missing"|"not-ready"|"not-answering"|"cloud"|"off", source: "main"|"legacy"|"drive"|
    "custom", key_serial ("" = the main drive's 3.99.5 keys, else the serial drive_key uses), shop
    (walk_root prunes RESERVED_TOP at depth 0), exclude, why}. Only roots in state "ok" are walked
    (active_library_paths). `drives` defaults to the CACHED list (DRIVES): this never probes a drive;
    in test mode without may_migrate() no drive and no legacy folder is added at all (C0.2)."""
    f = fs or _REAL_FS
    api = os_api or _REAL_OS
    _quiet_errors(api)
    sandbox = test_mode() and not may_migrate()
    md = main_drive(cfg, fs)
    ml = _letter_of(md)
    if drives is None:
        drives = [] if sandbox else DRIVES.drives()
    labels = dict((str(d.get("letter") or "").upper(), d.get("label") or "") for d in drives)
    by_letter = dict((str(d.get("letter") or "").upper(), d) for d in drives)
    cands = []
    mg = games_root(cfg, fs)
    cands.append(_root(mg, "games", main=True, source="main", label=labels.get(ml, ""),
                       state="ok" if _calm(f.isdir, mg) else "missing"))
    lg = os.path.join(md, LEGACY_GAMES)
    if not sandbox and _calm(f.isdir, lg):
        v = link_verdict(lg, api)
        on_net = v == "network"                  # a link to a share: walked, as 3.99.5 walked it
        cands.append(_root(lg, "games", main=True, source="legacy", label=labels.get(ml, ""),
                           state="cloud" if v == "cloud" else "ok", network=on_net, removable=on_net,
                           why=v))
    for d in _drive_order(drives):
        letter = str(d.get("letter") or "").upper()
        if not letter or letter == ml:
            continue                             # the main drive's roots are 1 and 2
        serial = _norm_serial(d.get("serial"))
        u = drive_use(cfg, serial)
        for path in (d.get("folder") or "", d.get("legacy_games") or ""):
            if not path:
                continue
            st = d.get("state") or "ok"
            if st == "cloud" and path != d.get("folder"):
                st = "ok"                        # the marker was the cloud one, not this folder
            if u is False:
                st = "off"
            cands.append(_root(path, "games", drive_serial=serial, label=d.get("label") or "",
                               removable=d.get("type") == "removable", source="drive", state=st,
                               key_serial=serial, why=WHY_OFF if u is False else d.get("why") or ""))
    net = set() if sandbox else DRIVES.network_letters()
    for p in (_section(cfg, "library").get("local_paths") or []):
        if not isinstance(p, str) or not p.strip():
            continue
        p = os.path.normpath(p.strip())
        if not sandbox and real_paths_equal(p, lg):
            continue                             # the main drive's legacy folder is rule 2's
        network = _is_network_path(p, net)
        letter = _letter_of(p).upper()
        d = by_letter.get(letter) if letter and letter != ml else None
        serial = _norm_serial(d.get("serial")) if d else ""
        v = "" if network else link_verdict(p, api)
        if v == "network":
            network = True                       # a link onto a share or a network drive
        if not _calm(f.isdir, p):
            st = "missing"
        elif v == "cloud":
            st = "cloud"
        else:
            st = "ok"
        cands.append(_root(p, "games", drive_serial=serial, label=(d or {}).get("label") or "",
                           removable=network or bool(d and d.get("type") == "removable"),
                           network=network, source="custom", state=st, key_serial=serial,
                           why="network" if network else ("cloud" if st == "cloud" else "")))
    return _dedupe_roots(cands)


def active_library_paths(cfg=None, drives=None, fs=None, os_api=None):
    """The library roots that are walked, as strings in walk order (/api/health library_paths)."""
    return [r["path"] for r in library_roots(cfg, drives, fs, os_api) if r["state"] == "ok"]


MAIN_SHOP_ROOT_ID = "main-shop"


def main_shop_root(cfg=None, fs=None, pr=None):
    """THE MAIN DRIVE'S MUTANT SHOP WHILE THE PAYLOADS STILL WAIT IN THEIR 3.99.5 FOLDER (C3
    deferred or skipped), as a payload root of its own (root_id MAIN_SHOP_ROOT_ID) - or None. The
    payload root is that 3.99.5 folder then, and a per-game file placed in <main>\\Mutant Shop\\Game
    Mods (where the app puts one - never into the 3.99.5 folder, whose move a Game Mods folder there
    would stop for good, C3 precondition 7) would be read by nothing. Listed once Game Mods is there;
    a few stats on the main drive, never a drive probe - payloads.scan_roots asks it on every look,
    so a mod written a moment ago is listed at once. `pr`: payload_root(cfg), when known."""
    f = fs or _REAL_FS
    pv = _section(cfg, "payloads").get("root")
    if not (isinstance(pv, str) and pv.strip()):
        pr = payload_root(cfg, fs) if pr is None else pr
        mr = main_root(cfg, fs)
        if not real_paths_equal(pr, mr) and _calm(f.isdir, os.path.join(mr, GAME_MODS_DIR)):
            return _root(mr, "payloads", main=True, source="main-shop", root_id=MAIN_SHOP_ROOT_ID,
                         read_only=False, shop=False, state="ok", why="payloads_waiting")
    return None


def payload_roots(cfg=None, drives=None, fs=None):
    """The payload root first (payload_root - the only one anything is ever written to), then each
    used drive's Mutant Shop that holds Payloads, Homebrews or Game Mods, and a legacy Mutant
    Payloads & HomeBrews there (C5, D3) - READ-ONLY: served and sent from where they are, never a
    download target. Root as library_roots' with kind "payloads", plus root_id (the drive serial;
    "" for the main one) and read_only. While the main drive's payloads still wait in their 3.99.5
    folder, the main Mutant Shop is listed second when it holds Game Mods (root_id
    MAIN_SHOP_ROOT_ID), so a game's mod placed there is found."""
    f = fs or _REAL_FS
    sandbox = test_mode() and not may_migrate()
    ml = _letter_of(main_drive(cfg, fs))
    if drives is None:
        drives = [] if sandbox else DRIVES.drives()
    pr = payload_root(cfg, fs)
    cands = [_root(pr, "payloads", main=True, source="main", root_id="", read_only=False,
                   shop=False, state="ok" if _calm(f.isdir, pr) else "missing")]
    # THE MAIN DRIVE'S MUTANT SHOP WHILE THE PAYLOADS STILL WAIT IN THEIR 3.99.5 FOLDER: a root of
    # its own until the move is done (main_shop_root).
    ms = main_shop_root(cfg, fs, pr)
    if ms is not None:
        cands.append(ms)
    for d in _drive_order(drives):
        letter = str(d.get("letter") or "").upper()
        if not letter or letter == ml:
            continue
        serial = _norm_serial(d.get("serial"))
        u = drive_use(cfg, serial)
        for path in (d.get("payload_folder") or "", d.get("legacy_payloads") or ""):
            if not path:
                continue
            st = d.get("state") or "ok"
            if st == "cloud" and not real_paths_equal(path, d.get("folder") or ""):
                st = "ok"                        # the marker was the cloud one, not this folder
                                                 # (discovery drops a cloud payload folder itself)
            if u is False:
                st = "off"
            cands.append(_root(path, "payloads", drive_serial=serial, label=d.get("label") or "",
                               removable=d.get("type") == "removable", source="drive", state=st,
                               key_serial=serial, root_id=serial, read_only=True, shop=False,
                               why=WHY_OFF if u is False else
                               ((d.get("why") or "") if st == "cloud" else "")))
    return _dedupe_roots(cands)


# ---------------------------------------------------------------------------------------------------
# Keys, identity and the walker (CONTRACT C4.5-C4.7)
# ---------------------------------------------------------------------------------------------------

def drive_key(serial, basename):
    """The install key of a file on a drive that is not the main one (C4.5):
    PMSDRV-<SERIAL8>-<quote(basename)> - flat (no slash), ending in the file's own extension, the
    same whichever letter the drive is plugged in as. ValueError for a serial that is not one."""
    s = _norm_serial(serial)
    if not s:
        raise ValueError("not a volume serial: %r" % (serial,))
    return "%s%s-%s" % (DRIVE_KEY_PREFIX, s, quote(_as_text(basename)))


def base_key(root, abspath):
    """The key a file is registered under before the .N collision rule: quote(basename) - 3.99.5's
    key, byte for byte - on the main drive's roots (key_serial ""); drive_key() on another drive's."""
    name = os.path.basename(_as_text(abspath))
    serial = root.get("key_serial") if isinstance(root, dict) else ""
    return drive_key(serial, name) if serial else quote(name)


def _numbered_key(base, i, drive=None):
    """The i-th collision spelling of `base`. A main-drive key is 3.99.5's, byte for byte: key.1,
    key.2 ... A drive key keeps the file's own extension at its end, the counter before it
    (PMSDRV-<SERIAL8>-update.1.pkg): the PS5 local lane refuses a URL that does not end in .pkg
    (C4.5). `drive` says which one `base` is - the ROOT decides, never the text: a main-drive file
    may itself be named PMSDRV-<8 characters>-x.pkg. None (a caller that does not say) falls back
    to the text."""
    if drive is None:
        drive = base.startswith(DRIVE_KEY_PREFIX)
    if drive:
        head = base[:len(DRIVE_KEY_PREFIX) + 9] if base.startswith(DRIVE_KEY_PREFIX) else ""
        stem, ext = os.path.splitext(base[len(head):])
        if stem and ext:
            return "%s%s.%d%s" % (head, stem, i, ext)
    return "%s.%d" % (base, i)


def register_key(reg, key, abspath, drive_key=None):
    """3.99.5's collision rule (Library._register): `key`, else key.1, key.2 ... - the first that is
    free or already names this very path. Stores reg[key] = abspath and returns the key.
    `drive_key` is bool(root["key_serial"]) of the root the file was found in, and picks the
    collision spelling by that root: False (a main-drive root) is 3.99.5's byte for byte whatever
    the file is called; True (another drive) numbers before the extension (_numbered_key). Left out
    (None), the key's text decides - which a main-drive file named PMSDRV-<8 characters>-... would
    fool, so the library passes it: register_key(reg, base_key(r, p), p, bool(r["key_serial"]))."""
    base, i = key, 1
    while key in reg and reg[key] != abspath:
        key, i = _numbered_key(base, i, drive_key), i + 1
    reg[key] = abspath
    return key


def root_of_path(path, roots):
    """The root `path` lies in (the deepest when roots nest), or None. `roots` are Root dicts or
    plain paths."""
    best, blen = None, -1
    for r in roots or ():
        rp = r.get("path") if isinstance(r, dict) else r
        if rp and _inside(path, rp) and len(_cmp(rp)) > blen:
            best, blen = r, len(_cmp(rp))
    return best


def item_identity(item):
    """WHAT MAKES TWO LIBRARY FILES THE SAME GAME on two drives (C4.7): a package
    ("pkg", title_id, kind, content_id, version, size); a container ("mount", title_id, size,
    format); a folder dump ("dir", title_id, size). A package with no content id, and anything with
    no title id, also carries its file name - two unread files are never one game by size alone.
    Different versions or sizes are different items."""
    it = item or {}
    tid = it.get("title_id") or None
    size = it.get("size")
    fmt = str(it.get("format") or "").lower()
    name = str(it.get("file") or "").lower()
    named = False
    if it.get("is_dir") or fmt == "folder":
        ident = ("dir", tid, size)
    elif it.get("kind") == "backup" or (fmt and fmt != "pkg"):
        ident = ("mount", tid, size, fmt)
    else:
        cid = it.get("content_id") or ""
        ident = ("pkg", tid, it.get("kind"), cid, it.get("version"), size)
        if not cid:
            ident, named = ident + (name,), True
    if not tid and not named:
        ident = ident + (name,)
    return ident


def fold_copies(items, identity=None):
    """Items in root order (C4.4) -> one item per identity: the first holder is the item, every later
    one goes into its `copies` [{install_key, drive, label, size}] (registered and servable, not
    listed). Pure: the input is not changed. Fold what is left after a drive goes away and the next
    copy becomes the item."""
    ident = identity or item_identity
    out, index = [], {}
    for it in items or ():
        k = ident(it)
        first = index.get(k)
        if first is None:
            c = dict(it)
            c["copies"] = list(it.get("copies") or [])
            index[k] = c
            out.append(c)
            continue
        first["copies"].append({"install_key": it.get("install_key"), "drive": it.get("drive") or "",
                                "label": it.get("drive_label") or "", "size": it.get("size")})
    return out


def _dir_identity(api, path):
    """(st_dev, st_ino) of a folder (through a link), or its resolved path where the volume gives no
    file id (FAT, exFAT report 0); None when it cannot be read."""
    try:
        st = api.stat(path)
    except (OSError, ValueError):
        return None
    ino = int(getattr(st, "st_ino", 0) or 0)
    if ino:
        return (int(getattr(st, "st_dev", 0) or 0), ino)
    try:
        return ("path", os.path.normcase(os.path.realpath(path)))
    except (OSError, ValueError):
        return ("path", _cmp(path))


_RESERVED_LOWER = frozenset(n.lower() for n in RESERVED_TOP)
# A Mutant Shop folder met INSIDE a walk (a custom library folder that is a drive root, D:\): its
# payload side is never games, and a 3.99.5 payload folder is never entered at all (C2: the library
# never walks the payload tree - its homebrew packages would be listed as games and renamed).
_PAYLOAD_SIDE_LOWER = frozenset(n.lower() for n in _PAYLOAD_SIDE)
_LEGACY_PAYLOADS_LOWER = LEGACY_PAYLOADS.lower()
WALK_MAX_DEPTH = 64


def walk_root(root, skipped=None, os_api=None, prune_reserved=None, exclude=(),
              max_depth=WALK_MAX_DEPTH):
    """os.walk(root) for the library (C4.6): the same top-down (dirpath, dirnames, filenames) in the
    same order, and a caller may prune `dirnames` in place exactly as with os.walk - with three rules:
      * At depth 0 of a "Mutant Shop" folder (prune_reserved None = is_shop_folder(root)) the
        RESERVED_TOP names (Games, Payloads, Homebrews, Game Mods, Updates) are taken out before the first
        yield: the payload tree there is never walked as games. A custom root such as D:\\PS4 keeps
        a child named Games.
      * A folder that is a link (a junction, a symbolic link) is FOLLOWED when its target is on a
        local volume (3.99.5's os.walk followed junctions; a junction to another drive is the obvious
        workaround), with a visited set of (st_dev, st_ino) so a loop is walked once. A link into
        cloud storage or onto a network drive, and a cloud folder, is pruned and listed in `skipped`
        as {path, why: "cloud"|"network"|"link"}.
      * Folders in `exclude` (an earlier root nested inside this one) are not entered.
      * WHEREVER the walk meets a "Mutant Shop" folder below its root, that folder's Payloads,
        Homebrews and Game Mods are not entered (its Games is - unless `exclude` names it), and a
        "Mutant Payloads & HomeBrews" folder is never entered: a custom root such as D:\\ that holds
        the payload tree never lists a homebrew package as a game.
    Unreadable folders are passed over, as os.walk passes them. The thread that iterates is put
    under SEM_FAILCRITICALERRORS before the first read (_quiet_errors): a card pulled from its
    reader reads as an unreadable folder, never as a "no disk" box."""
    api = os_api or _REAL_OS
    t = _as_text(root)
    if not t:
        return
    _quiet_errors(api)
    top = os.path.normpath(t)
    if prune_reserved is None:
        prune_reserved = is_shop_folder(top)
    excl = set(_cmp(p) for p in (exclude or ()) if p)
    visited = set()
    ident = _dir_identity(api, top)
    if ident is not None:
        visited.add(ident)
    for x in _walk(api, top, 0, bool(prune_reserved), excl, visited, skipped, max_depth):
        yield x


def _walk(api, top, depth, prune, excl, visited, skipped, max_depth):
    try:
        it = api.scandir(top)
    except OSError:
        return
    dirs, files, lst = [], [], {}
    try:
        with it:
            while True:
                try:
                    e = next(it)
                except StopIteration:
                    break
                except OSError:
                    return
                try:
                    is_dir = e.is_dir()
                except OSError:
                    is_dir = False
                if is_dir:
                    dirs.append(e.name)
                    try:
                        lst[e.name] = e.stat(follow_symlinks=False)
                    except OSError:
                        lst[e.name] = None
                else:
                    files.append(e.name)
    except OSError:
        return
    if depth == 0 and prune:
        dirs[:] = [d for d in dirs if d.lower() not in _RESERVED_LOWER]
    elif depth > 0 and is_shop_folder(top):
        dirs[:] = [d for d in dirs if d.lower() not in _PAYLOAD_SIDE_LOWER]
    dirs[:] = [d for d in dirs if d.lower() != _LEGACY_PAYLOADS_LOWER]
    yield top, dirs, files
    if depth + 1 > max_depth:
        return
    for name in dirs:
        p = os.path.join(top, name)
        if _cmp(p) in excl:
            continue
        st = lst.get(name)
        a = _attrs_of(st)[0] if st is not None else 0
        if st is None or a & (FILE_ATTRIBUTE_REPARSE_POINT | CLOUD_ATTRS) or _under_onedrive(p):
            try:
                full = api.lstat(p)
            except OSError:
                continue
            v = link_verdict(p, api, full)
            if v:
                if isinstance(skipped, list):
                    skipped.append({"path": p, "why": v})
                continue
        ident = _dir_identity(api, p)
        if ident is None or ident in visited:
            continue
        visited.add(ident)
        for x in _walk(api, p, depth + 1, prune, excl, visited, skipped, max_depth):
            yield x


# ---------------------------------------------------------------------------------------------------
# The hash cache follows a move (CONTRACT C3 after-the-moves 2, A5.11)
# ---------------------------------------------------------------------------------------------------

def _moved_path(path, pairs):
    p = os.path.normpath(path)
    k = os.path.normcase(p)
    for old_k, old_n, new in pairs:
        if k == old_k:
            return new
        if k.startswith(old_k.rstrip("\\/") + os.sep):
            return new.rstrip("\\/") + p[len(old_n.rstrip("\\/")):]
    return None


def rewrite_hash_keys(cache, mapping):
    """The hash cache (keys "<path>|<size>|<mtime>") with every path at or under an `old` of
    `mapping` {old: new} moved to `new` - a folder moved (a prefix) or a file renamed (the whole
    path); a sibling that only starts with the same letters is not touched. A rename keeps size and
    mtime, so the sha256 stays valid. Pure: (new dict, number of keys moved); a key already at the
    new place is kept."""
    pairs = []
    for old, new in (mapping or {}).items():
        o, n = _as_text(old), _as_text(new)
        if o and n:
            on = os.path.normpath(o)
            pairs.append((os.path.normcase(on), on, os.path.normpath(n)))
    pairs.sort(key=lambda x: -len(x[0]))         # the deepest prefix first
    out, later, moved = {}, [], 0
    for k, v in (cache or {}).items():
        parts = k.rsplit("|", 2) if isinstance(k, str) else []
        np_ = _moved_path(parts[0], pairs) if len(parts) == 3 and pairs else None
        if np_ is None:
            out[k] = v
        else:
            later.append(("%s|%s|%s" % (np_, parts[1], parts[2]), v))
            moved += 1
    for nk, v in later:
        out.setdefault(nk, v)
    return out, moved


def rewrite_hash_paths(hash_path, mapping, lock=None):
    """rewrite_hash_keys over the app's hashes.json, written back atomically (a temporary file and a
    replace of the app's own cache file) only when a key moved. Returns how many moved; a missing or
    unreadable cache moves nothing. `lock` is the caller's lock over that file, when it has one."""
    if not mapping:
        return 0
    if lock is not None:
        lock.acquire()
    try:
        try:
            with io.open(hash_path, encoding="utf-8") as f:
                cache = json.load(f)
        except (OSError, ValueError):
            return 0
        if not isinstance(cache, dict):
            return 0
        new, moved = rewrite_hash_keys(cache, mapping)
        if not moved:
            return 0
        guard_write(hash_path, None, "write")
        d = os.path.dirname(os.path.abspath(hash_path)) or "."
        fd, tmp = tempfile.mkstemp(prefix=".pms_tmp_", dir=d)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(new, f)
            os.replace(tmp, hash_path)
        except BaseException:
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise
        return moved
    finally:
        if lock is not None:
            lock.release()


# ---------------------------------------------------------------------------------------------------
# The migration (CONTRACT C3)
# ---------------------------------------------------------------------------------------------------

def journal_path(config_path):
    """folders-4.0.0.json beside the config: the app's own folder, never inside the tree."""
    return os.path.join(os.path.dirname(os.path.abspath(config_path)), JOURNAL_NAME)


def _empty_journal(app=""):
    return {"schema": JOURNAL_SCHEMA, "app": app, "at": "", "drives": {}}


def read_journal(path, fs=None):
    """The journal as last written, or an empty one (missing, unreadable, another shape)."""
    f = fs or _REAL_FS
    try:
        j = json.loads(f.read_text(path))
    except Exception:
        return _empty_journal()
    if not isinstance(j, dict) or not isinstance(j.get("drives"), dict):
        return _empty_journal()
    out = _empty_journal(j.get("app") or "")
    out["at"] = j.get("at") or ""
    out["drives"] = dict((k, v) for k, v in j["drives"].items() if isinstance(v, dict))
    return out


def write_journal(path, journal, fs=None):
    """Write the journal (without the run report) beside the config. True when written."""
    f = fs or _REAL_FS
    j = dict((k, v) for k, v in (journal or {}).items() if k != "run")
    try:
        f.write_text_atomic(path, json.dumps(j, indent=2, sort_keys=True))
        return True
    except OSError as e:
        _log("journal %s: %s" % (path, e))
        return False


def _is_in_use(e):
    if isinstance(e, RealRootRefused):
        return False
    return isinstance(e, PermissionError) or getattr(e, "winerror", None) in _IN_USE_WINERRORS


class _Run(object):
    """One migrate() call: the seam, the log of operations, what moved (or, planning, would move)."""

    def __init__(self, fs, log, plan_only, sleep):
        self.fs, self.log, self.plan, self.sleep = fs, log, plan_only, sleep
        self.ops = []
        self.moved = {}
        self.planned = set()

    def isdir(self, p):
        return bool(_calm(self.fs.isdir, p))

    def visdir(self, p):
        """isdir - and, planning, as the disk would be after the planned moves and folders."""
        if self.isdir(p):
            return True
        if not self.plan:
            return False
        if _cmp(p) in self.planned:
            return True
        best = None                              # the deepest planned destination holding p
        for s, d in self.moved.items():
            if _inside(p, d) and (best is None or len(_cmp(d)) > len(_cmp(best[1]))):
                best = (s, d)
        if best is None:
            return False
        s, d = best
        return self.isdir(s if _cmp(p) == _cmp(d) else os.path.join(s, os.path.relpath(p, d)))

    def exists(self, p):
        return bool(_calm(self.fs.exists, p))

    def attrs(self, p):
        try:
            return _attrs_of(self.fs.lstat(p))
        except Exception:
            return (0, 0)

    def dev(self, p):
        try:
            return int(self.fs.stat(p).st_dev)
        except Exception:
            return None

    def listdir(self, p):
        return sorted(self.fs.listdir(p))

    def mkdir(self, p):
        """None when made (or, planning, would be), else the why."""
        if self.plan:
            self.ops.append({"op": "mkdir", "path": p, "result": "would"})
            self.planned.add(_cmp(p))
            return None
        try:
            self.fs.mkdir(p)
        except RealRootRefused as e:
            self.ops.append({"op": "mkdir", "path": p, "result": "refused"})
            self.log(str(e))
            return WHY_REFUSED
        except OSError as e:
            self.ops.append({"op": "mkdir", "path": p, "result": "error", "error": str(e)})
            return WHY_ERROR
        self.ops.append({"op": "mkdir", "path": p, "result": "ok"})
        return None

    def rename(self, src, dst):
        """None when moved (or, planning, would be), else the why. A refusal of the "in use" kind is
        retried RENAME_RETRIES x RENAME_RETRY_S; never onto a name that is taken."""
        if self.plan:
            self.ops.append({"op": "rename", "from": src, "to": dst, "result": "would"})
            self.moved[src] = dst
            return None
        if self.exists(dst):
            self.ops.append({"op": "rename", "from": src, "to": dst, "result": "taken"})
            return WHY_SAME_NAME
        n = 0
        while True:
            try:
                self.fs.rename(src, dst)
                break
            except RealRootRefused as e:
                self.ops.append({"op": "rename", "from": src, "to": dst, "result": "refused",
                                 "why": WHY_REFUSED})
                self.log(str(e))
                return WHY_REFUSED
            except OSError as e:
                if _is_in_use(e) and n < RENAME_RETRIES:
                    n += 1
                    self.sleep(RENAME_RETRY_S)
                    continue
                why = (WHY_IN_USE if _is_in_use(e) else
                       WHY_OTHER_VOLUME if getattr(e, "winerror", None) == _NOT_SAME_DEVICE else
                       WHY_SAME_NAME if isinstance(e, FileExistsError) else WHY_ERROR)
                self.ops.append({"op": "rename", "from": src, "to": dst, "result": "refused",
                                 "why": why, "error": str(e)})
                return why
        self.ops.append({"op": "rename", "from": src, "to": dst, "result": "ok"})
        self.moved[src] = dst
        return None

    def undo(self, done):
        """Rename back, newest first (the compensation): the payload tree never spans two roots.
        Returns the paths that could not go back."""
        bad = []
        for src, dst in reversed(done):
            if self.plan:
                continue
            try:
                self.fs.rename(dst, src)
                self.ops.append({"op": "rename", "from": dst, "to": src, "result": "undone"})
                self.moved.pop(src, None)
            except OSError as e:
                self.ops.append({"op": "rename", "from": dst, "to": src, "result": "error",
                                 "error": str(e)})
                bad.append(dst)
        return bad

    def rmdir_empty(self, dirs, gone):
        """os.rmdir on each folder of `dirs` (deepest first) that is empty now - or, planning, that
        would be once `gone` (the sources that move) are away. A folder that is not empty stays."""
        will_go = set(_cmp(p) for p in gone)
        for d in sorted(dirs, key=lambda p: -len(_cmp(p))):
            try:
                names = self.fs.listdir(d)
            except Exception:
                continue
            if [n for n in names if _cmp(os.path.join(d, n)) not in will_go]:
                continue
            if self.plan:
                self.ops.append({"op": "rmdir", "path": d, "result": "would"})
                will_go.add(_cmp(d))
                continue
            try:
                self.fs.rmdir(d)
                self.ops.append({"op": "rmdir", "path": d, "result": "ok"})
                will_go.add(_cmp(d))
            except OSError:
                pass


def _plan_merge(run, src, dst, depth, plan, left, listed):
    """The moves that merge folder `src` into the existing folder `dst`: an entry whose name is free
    in `dst` moves whole; a same-named folder is entered `depth` more levels; anything else stays and
    is listed (never deleted, never overwritten, never suffixed)."""
    try:
        names = run.listdir(src)
    except Exception:
        left.append({"path": src, "why": WHY_ERROR})
        return
    listed.append(src)
    for n in names:
        s, d = os.path.join(src, n), os.path.join(dst, n)
        if not run.exists(d):
            plan.append((s, d))
        elif (depth > 0 and run.isdir(s) and run.isdir(d)
              and not run.attrs(s)[0] & FILE_ATTRIBUTE_REPARSE_POINT
              and not run.attrs(d)[0] & FILE_ATTRIBUTE_REPARSE_POINT):
            _plan_merge(run, s, d, depth - 1, plan, left, listed)
        else:
            left.append({"path": s, "why": WHY_SAME_NAME})


def _preconditions(run, src, dst_parent, keep_out, payload):
    """C3's preconditions for one legacy folder: "" when it may move, else the why."""
    a, _t = run.attrs(src)
    if a & FILE_ATTRIBUTE_REPARSE_POINT:
        return WHY_REPARSE
    if a & CLOUD_ATTRS or _under_onedrive(src):
        return WHY_CLOUD
    for p in keep_out:
        if p and _inside(p, src):
            return WHY_EXE_INSIDE
    ds, dd = run.dev(src), run.dev(dst_parent)
    if ds is not None and dd is not None and ds != dd:
        return WHY_OTHER_VOLUME
    if payload and any(run.exists(os.path.join(src, n)) for n in (GAMES_DIR, GAME_MODS_DIR)):
        return WHY_GAMES_INSIDE
    return ""


def _step(sid, src, dst, result, why=""):
    return {"id": sid, "from": src, "to": dst, "result": result, "why": why}


def _state_of(steps, fresh=False):
    """done | partial | deferred | skipped | fresh, from the steps: "partial" and "deferred" are the
    ones another start (or "Finish moving") completes; "done" may still list left_behind items and
    a skipped step (its why says which)."""
    res = [s.get("result") for s in steps]
    good = any(r in ("moved", "already") for r in res)
    if "deferred" in res:
        return "partial" if good else "deferred"
    if "skipped" in res and not good:
        return "skipped"
    if not res and fresh:
        return "fresh"
    return "done"


def _entry_why(steps):
    for want in ("deferred", "skipped"):
        for s in steps:
            if s.get("result") == want and s.get("why"):
                return s["why"]
    return ""


def _volume_key(run, drive):
    d = run.dev(drive)
    if d is not None:
        return _norm_serial(d)
    return "drive-" + (_letter_of(drive) or _cmp(drive)).rstrip(":")


def migrate(cfg, journal_path, fs=None, log=None, plan_only=False, drive=None, serial=None,
            main=None, keep_out=(), sleep=None, app="4.0.0", write=True):
    """Merge the legacy folders of ONE drive into <drive>\\Mutant Shop (CONTRACT C3) - same-drive
    renames only, never a copy. Returns the journal (folders-4.0.0.json beside the config: schema,
    app, at, drives{<serial>: {letter, main, state, why, steps[{id, from, to, result, why}],
    left_behind[{path, why}]}}) plus "run" (never written): {drive, serial, main, plan_only, state,
    why, ops, moved {old: new}, journal_written}.

    WHO MAY CALL IT: only under may_migrate() - the installed app outside test mode, or a test's fake
    drive inside the temporary folder. Anything else gets state "skipped", why "not_allowed", and
    nothing is touched ("a source run never moves or renames the folders"). A test may hand in its
    own `fs` over a temporary tree. plan_only=True (a read-only preview of the move) only reads: no
    folder is made, renamed or removed, no journal is written; ops say "would".

    THE DISK DECIDES, EVERY START (the journal only reports). P = <drive>\\Mutant Payloads &
    HomeBrews, G = <drive>\\Mutant Games, new = <drive>\\Mutant Shop:
      S0 neither, no new: the main drive gets the C2 tree - state "fresh"; another drive nothing.
      S1 legacy only: rename P -> new (mkdir new when there is no P), rename G -> new\\Games, then
         the layout (the main drive the whole C2 tree; another drive Games only). On the main drive
         the new folder and its layout are made even when every legacy folder there is skipped for
         good - only a move that waits (deferred) keeps the new name free.
      S2 both: merge - an entry whose name is free in new moves whole, a same-named folder is entered
         (two levels: Payloads\\<PLAT>\\<group>, Games\\<PLAT>\\<game folder>\\<file>), anything else
         is LEFT in the legacy folder and listed; folders left empty are then removed bottom-up.
      S3 new only: nothing (the main drive's layout is made sure of). A legacy folder that is gone
         is journaled "already" only when something shows it was moved: an earlier step of this
         drive that moved it, waited to, or skipped it only while the drive was switched off (a
         step skipped for good stays as it was), the other legacy folder still there and one a
         start moves (a start cut short between the two renames), or a config that still names it
         (a start cut short before the journal); a new folder nobody moved anything into (a fresh
         start cut short, a Mutant Shop made by hand, the layout made beside a folder skipped for
         good) is "fresh" on the main drive and not journaled on another.
    Preconditions per legacy folder (C3 1-7): a failure SKIPS that folder with its why (reparse,
    cloud, other_volume, exe_inside; off for a drive the user switched off) - it stays an active root
    where it is. The payload step is all or nothing: a refused rename (a file in use; retried
    RENAME_RETRIES x RENAME_RETRY_S) renames back what it moved (the compensation) and DEFERS the
    whole drive - nothing is created under the new name, the drive runs on 3.99.5's folders this
    start; games_inside defers the same way. A refused games rename leaves that item in the legacy
    folder (still a library root) for the next start.

    Primitives: fs.mkdir, fs.rename, fs.rmdir (os.mkdir / os.rename / os.rmdir), each asked of
    guard_write first. Idempotent: a second run is S3 and changes nothing, the journal included. The
    config (downgrade_safe_config), the hash cache (rewrite_hash_paths with run["moved"]) and their
    order are the caller's; write=False leaves the journal to the caller too (write_journal)."""
    log = log or _log
    sleep = sleep or time.sleep
    info = {"drive": drive or "", "serial": "", "main": main, "plan_only": bool(plan_only),
            "state": "", "why": "", "ops": [], "moved": {}, "journal_written": False}
    if fs is None:
        if not plan_only and not may_migrate():
            log("a source run never moves or renames the folders (migration skipped)")
            info.update(state="skipped", why=WHY_NOT_ALLOWED)
            out = read_journal(journal_path)
            out["run"] = info
            return out
        if sys.platform != "win32":
            info.update(state="skipped", why=WHY_NOT_WINDOWS)
            out = read_journal(journal_path)
            out["run"] = info
            return out
        fs = _REAL_FS
    run = _Run(fs, log, bool(plan_only), sleep)
    md = main_drive(cfg, fs)
    drive = _as_drive_dir(drive) if drive else md
    is_main = real_paths_equal(drive, md) if main is None else bool(main)
    key = _norm_serial(serial) or _volume_key(run, drive)
    journal = read_journal(journal_path, fs)
    prev = journal["drives"].get(key) or {}
    keep = [p for p in (keep_out or ()) if p] + [journal_path]
    if frozen():
        keep.append(sys.executable)
    entry = _migrate_drive(run, cfg, drive, key, is_main, prev, keep)
    info.update(drive=drive, serial=key, main=is_main, state=entry["state"], why=entry["why"],
                ops=run.ops, moved=dict(run.moved))
    if entry["state"] != "none":
        before = json.dumps(prev, sort_keys=True)
        journal["drives"][key] = entry
        if json.dumps(entry, sort_keys=True) != before or journal.get("app") != app:
            journal["app"] = app
            journal["at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            if write and not plan_only:
                info["journal_written"] = write_journal(journal_path, journal, fs)
    journal["run"] = info
    return journal


def _migrate_drive(run, cfg, drive, key, is_main, prev, keep):
    lp = os.path.join(drive, LEGACY_PAYLOADS)
    lg = os.path.join(drive, LEGACY_GAMES)
    new = os.path.join(drive, MAIN_NAME)
    new_games = os.path.join(new, GAMES_DIR)
    letter = drive[:2] if re.match(r"^[A-Za-z]:\\$", drive) else drive
    entry = {"letter": letter, "main": bool(is_main), "state": "", "why": "", "steps": [],
             "left_behind": [], "extras": list(prev.get("extras") or [])}
    steps, left = entry["steps"], entry["left_behind"]
    has_lp, has_lg, has_new = run.isdir(lp), run.isdir(lg), run.isdir(new)
    prev_steps = dict((s.get("id"), s) for s in (prev.get("steps") or []) if isinstance(s, dict))

    def finish(fresh=False):
        entry["state"] = _state_of(steps, fresh)
        entry["why"] = _entry_why(steps)
        return entry

    def named(path):
        """The config still names this legacy folder (3.99.5 put its games folder into
        library.local_paths by itself; payloads.root names a payload folder): it was there."""
        want = _cfg_key(path)
        return any(_cfg_key(v) == want for _w, v in _config_roots(cfg))

    def gone(sid, src, dst, seen):
        """A legacy folder that is not there (any more): its earlier step unchanged; "already" when
        the new place holds it AND it was on its way there - an earlier step of this drive's
        journal that moved it, waited to, or skipped it only because the drive was switched off
        (a drive switched off gets no new folder and no layout, so only a move puts the folder in
        the new place once it is on again) - never one skipped for good: the new folder and its
        layout are made beside such a folder, and a user may remove it - or, while this drive has
        no journal entry yet (a start cut short between a rename and the journal), `seen()`: what
        the disk and the config show. An entry lists a step for every legacy folder there at its
        start, so a folder it does not list was not there. A new folder nobody moved anything into
        gets no step."""
        p = prev_steps.get(sid)
        if p and p.get("result") in ("moved", "already") and run.isdir(dst):
            steps.append(dict(p))                # unchanged: a second run writes nothing
        elif run.isdir(dst) and ((p or {}).get("result") in ("moved", "already", "deferred")
                                 or ((p or {}).get("result") == "skipped"
                                     and (p or {}).get("why") not in _PERMANENT_WHYS)
                                 or (not prev and seen())):
            steps.append(_step(sid, src, dst, "already"))
        elif p:
            steps.append(dict(p))                # unchanged (a step skipped for good stays so)

    def games_why(has_new):
        """Why the legacy games folder is not moved: its preconditions (C3 1-5), or a destination
        Games that is a link or on another volume; "" when a start moves it."""
        why = _preconditions(run, lg, new if has_new else drive, keep, False)
        if not why and run.isdir(new_games):
            if run.attrs(new_games)[0] & FILE_ATTRIBUTE_REPARSE_POINT:
                why = WHY_REPARSE
            else:
                da, dg = run.dev(lg), run.dev(new_games)
                if da is not None and dg is not None and da != dg:
                    why = WHY_OTHER_VOLUME
        return why

    def p_seen():
        """What shows a payload folder was moved into `new`: `new` holds what a moved payload
        folder holds, AND the config names that folder, or this drive's legacy games folder is
        still there or named by the config (3.99.5 made both) - one that a start moves: beside a
        games folder skipped for good the new folder and its layout (Payloads too) are made
        without any move."""
        if not any(run.isdir(os.path.join(new, t)) for t in (PAYLOADS_DIR, HOMEBREWS_DIR)):
            return False
        return named(lp) or ((has_lg or named(lg))
                             and games_why(run.isdir(new)) not in _PERMANENT_WHYS)

    def g_seen():
        return named(lg)                         # a games folder: the config naming it

    if not is_main and drive_use(cfg, key) is False:
        for sid, src, dst, there in (("payloads", lp, new, has_lp), ("games", lg, new_games, has_lg)):
            if there:
                steps.append(_step(sid, src, dst, "skipped", WHY_OFF))
        if not steps:
            entry["state"] = "none"
            return entry
        return finish()

    if not has_lp and not has_lg:                # S0 / S3
        if not has_new and not prev_steps and prev.get("state") != "fresh":
            if not is_main:
                entry["state"] = "none"
                return entry
            _layout(run, new, True, True)        # S0: a fresh tree
            return finish(fresh=True)
        if prev.get("state") == "fresh" and not prev_steps:
            if is_main:
                _layout(run, new, True, True)
            return finish(fresh=True)
        gone("payloads", lp, new, p_seen)
        gone("games", lg, new_games, g_seen)
        if not steps:                            # a new folder nobody moved anything into
            if not is_main:
                entry["state"] = "none"
                return entry
            _layout(run, new, True, True)
            return finish(fresh=True)
        if is_main and has_new:
            _layout(run, new, True, True)
        return finish()

    if has_new and run.attrs(new)[0] & FILE_ATTRIBUTE_REPARSE_POINT:
        for sid, src, dst, there in (("payloads", lp, new, has_lp), ("games", lg, new_games, has_lg)):
            if there:
                steps.append(_step(sid, src, dst, "skipped", WHY_REPARSE))
        return finish()

    # ---- P: the payload folder - all or nothing ----
    payload_side = True
    p_why = _preconditions(run, lp, new if has_new else drive, keep, True) if has_lp else ""
    if has_lp and p_why == WHY_GAMES_INSIDE:
        steps.append(_step("payloads", lp, new, "deferred", p_why))
        if has_lg:
            steps.append(_step("games", lg, new_games, "deferred", p_why))
        return finish()                          # nothing under the new name this start
    if has_lp and p_why:
        steps.append(_step("payloads", lp, new, "skipped", p_why))
        payload_side = False                     # the payloads stay where they are: no Payloads here
    elif has_lp and not has_new:                 # S1: one rename
        try:
            extras = [n for n in run.listdir(lp) if n.lower() not in _PAYLOAD_TOPS]
        except Exception:
            extras = []
        why = run.rename(lp, new)
        if why:
            steps.append(_step("payloads", lp, new, "deferred", why))
            if has_lg:
                steps.append(_step("games", lg, new_games, "deferred", why))
            return finish()                      # nothing under the new name this start
        steps.append(_step("payloads", lp, new, "moved"))
        if extras:                               # C3: extra top-level folders move with it, listed
            entry["extras"] = [os.path.join(new, n) for n in extras]
        has_new = True
    elif has_lp:                                 # S2: a merge, compensated
        plan, pleft, listed = [], [], []
        _plan_merge(run, lp, new, 2, plan, pleft, listed)
        done = []
        for s, d in plan:
            why = run.rename(s, d)
            if why == WHY_SAME_NAME:
                pleft.append({"path": s, "why": WHY_SAME_NAME})
                continue
            if why:
                for b in run.undo(done):
                    left.append({"path": b, "why": WHY_ERROR})
                steps.append(_step("payloads", lp, new, "deferred", why))
                if has_lg:
                    steps.append(_step("games", lg, new_games, "deferred", why))
                return finish()
            done.append((s, d))
        run.rmdir_empty(listed, [s for s, _d in done])
        left.extend(pleft)
        steps.append(_step("payloads", lp, new, "moved"))
        extras = [d for s, d in done if real_paths_equal(os.path.dirname(s), lp)
                  and os.path.basename(s).lower() not in _PAYLOAD_TOPS]
        if extras:
            entry["extras"] = extras
    else:
        gone("payloads", lp, new, p_seen)

    # ---- G: the games folder - item by item ----
    if has_lg:
        g_why = games_why(has_new)
        if g_why:
            steps.append(_step("games", lg, new_games, "skipped", g_why))
        else:
            if not has_new:
                why = run.mkdir(new)
                if why:
                    steps.append(_step("games", lg, new_games, "deferred", why))
                    return finish()
                has_new = True
            if not run.visdir(new_games):
                why = run.rename(lg, new_games)
                steps.append(_step("games", lg, new_games, "deferred" if why else "moved",
                                   why or ""))
            else:
                plan, gleft, listed = [], [], []
                _plan_merge(run, lg, new_games, 2, plan, gleft, listed)
                done, refused = [], ""
                for s, d in plan:
                    why = run.rename(s, d)
                    if why == WHY_SAME_NAME:
                        gleft.append({"path": s, "why": WHY_SAME_NAME})
                    elif why:
                        refused = refused or why
                    else:
                        done.append(s)
                run.rmdir_empty(listed, done)
                left.extend(gleft)
                steps.append(_step("games", lg, new_games, "deferred" if refused else "moved",
                                   refused))
    else:
        gone("games", lg, new_games, g_seen)

    if is_main and not has_new and not any(s.get("result") == "deferred" for s in steps):
        # Every legacy folder here was skipped for good (a link, cloud storage, another volume,
        # the app inside it): nothing will ever be renamed onto the new name, so it is made now
        # (C3 S1 "mkdir when no legacy payload root") - the legacy folders stay roots beside it.
        has_new = run.mkdir(new) is None
    if has_new:
        _layout(run, new, is_main, payload_side)
    return finish()


def _layout(run, new, is_main, payload_side):
    """The layout after the moves: the main drive gets the C2 tree (only its Games side while the
    payloads stay in a legacy folder); another drive only its Games folder - it keeps what it had."""
    want = _tree_dirs(new, payload_side) if is_main else [new, os.path.join(new, GAMES_DIR)]
    for p in want:
        if run.visdir(p):
            continue
        if run.mkdir(p):
            return


# ---------------------------------------------------------------------------------------------------
# The config after the moves - downgrade-safe (CONTRACT C3 after-the-moves 1)
# ---------------------------------------------------------------------------------------------------

def downgrade_safe_config(cfg, journal, main_root_path):
    """The config as it must be after the moves - as a NEW dict (the input is not changed) - and
    whether anything changed: (new_cfg, changed).
      * a library.local_paths entry equal (normcase, normpath) to a moved legacy games folder is
        REPLACED by its new place (<X:>\\Mutant Shop\\Games);
      * <main root>\\Games is added (first) when absent - once the main drive's new folder is in place
        (its journal state done, partial, fresh, or skipped: every legacy folder there skipped for
        good, the new folder made beside them); never while its move is deferred, which would have a
        3.99.5 create it under the name the waiting rename needs;
      * payloads.root equal to a legacy payload folder that moved (on any drive) follows it to its
        new place (the main drive's: the main root); absent, it becomes the main root - once the
        main drive's payload folder moved (or there was none to move); any other value stays;
      * config_rev becomes 2 with them.
    A 3.99.5 started after 4.0.0 therefore still finds every game and payload (it reads local_paths
    and payloads.root); the empty legacy trees it recreates are merged back at the next 4.0.0 start,
    and 4.0.0 walks these equal roots once (library_roots)."""
    src = cfg if isinstance(cfg, dict) else {}
    new = copy.deepcopy(src)
    drives = journal.get("drives") if isinstance(journal, dict) else None
    moved_games, moved_payloads, main_entry = [], [], None
    for e in (drives.values() if isinstance(drives, dict) else ()):
        if not isinstance(e, dict):
            continue
        if e.get("main"):
            main_entry = e
        for s in e.get("steps") or ():
            if not (isinstance(s, dict) and s.get("result") in ("moved", "already")
                    and s.get("from") and s.get("to")):
                continue
            if s.get("id") == "games":
                moved_games.append((s["from"], s["to"]))
            elif s.get("id") == "payloads":
                moved_payloads.append(s)
    lib = new.get("library") if isinstance(new.get("library"), dict) else {}
    paths = [p for p in (lib.get("local_paths") or []) if isinstance(p, str)]
    out = []
    for i, p in enumerate(paths):
        q, swapped = p, False
        for old, to in moved_games:
            if _cfg_key(p) == _cfg_key(old):
                q, swapped = to, True
                break
        if swapped and any(_cfg_key(q) == _cfg_key(o) for o in out + paths[i + 1:]):
            continue                             # a moved folder named twice is named once - also
                                                 # when the list already names its new place (a
                                                 # 3.99.5 started after a move puts its folder back
                                                 # in front of it)
        out.append(q)
    ok_main = bool(main_entry) and main_entry.get("state") in ("done", "partial", "fresh", "skipped")
    if ok_main and main_root_path:
        mg = os.path.join(main_root_path, GAMES_DIR)
        if not any(_cfg_key(mg) == _cfg_key(o) for o in out):
            out.insert(0, mg)
    if out != paths or (ok_main and not isinstance(lib.get("local_paths"), list)):
        lib = dict(lib)
        lib["local_paths"] = out
        new["library"] = lib
    pstep = None
    for s in (main_entry or {}).get("steps") or ():
        if isinstance(s, dict) and s.get("id") == "payloads":
            pstep = s
    pay = new.get("payloads") if isinstance(new.get("payloads"), dict) else {}
    cur = pay.get("root") if isinstance(pay.get("root"), str) else ""
    want = ""
    if cur.strip():
        # a payloads.root that names a payload folder that moved (on any drive) follows it
        for s in moved_payloads:
            if _cfg_key(cur) == _cfg_key(s["from"]):
                want = s["to"]
                break
    elif ok_main and main_root_path and (pstep is None or pstep.get("result") in ("moved", "already")):
        want = main_root_path
    if want:
        pay = dict(pay)
        pay["root"] = os.path.normpath(want)
        new["payloads"] = pay
    if ok_main:
        try:
            rev = int(new.get("config_rev") or 0)
        except (TypeError, ValueError):
            rev = 0
        if rev < 2:
            new["config_rev"] = 2
    return new, new != src


# ---------------------------------------------------------------------------------------------------
# Test mode, applied at import
# ---------------------------------------------------------------------------------------------------

def _remove_test_dir(path, pid):
    if os.getpid() == pid:
        shutil.rmtree(path, ignore_errors=True)


def _apply_test_mode():
    """In test mode: PMS_TEST_MODE=1 for this process and what it starts, and - when nobody chose a
    config - a fresh <tempdir>\\pms-test-<pid>\\config.json, removed again when this process ends."""
    if not _TEST_AT_IMPORT:
        return
    os.environ["PMS_TEST_MODE"] = "1"
    if os.environ.get("PMS_CONFIG"):
        return
    d = _test_dir()
    if not real_root_of(d):
        # A folder of this name that already exists belongs to an ended process that had the same
        # process id; its config would leak into this run.
        if os.path.isdir(d):
            shutil.rmtree(d, ignore_errors=True)
        try:
            os.makedirs(d, exist_ok=True)
        except OSError:
            pass
        atexit.register(_remove_test_dir, d, os.getpid())
    os.environ["PMS_CONFIG"] = os.path.join(d, "config.json")


_apply_test_mode()
