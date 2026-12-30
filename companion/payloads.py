# -*- coding: utf-8 -*-
"""Payloads & Homebrews: the catalogue, the two send lanes, and state nobody has to take on trust.

WHAT THIS IS. The owner keeps a folder of third-party payload ELFs and homebrew packages. This
module turns that folder into something the panel can show and press, on either console, and it is
deliberately small: every hard part already exists somewhere in this app and is called, not
reimplemented.

  * the catalogue is built at BUILD time by tools/gen_payload_catalog.py into
    web/assets/payloads-catalog.json, which both ELFs embed and the exe carries, so the panel works
    on a console with every PC switched off;
  * a payload reaches a PS5 through Payload Manager, exactly the way our own installer does, and a
    PS4 through GoldHEN's loader, exactly the way our own shop does;
  * a homebrew package is installed by THE SAME install engine the games use - it is handed to the
    queue as an ordinary install against a key this module registers for serving, which is how the
    PS4's home-screen package has always been shipped (PS4_TILE_KEY);
  * "is it running" is a port that answered, never an assumption, and a payload with nothing
    listening says so rather than showing a light nobody can back.

WHAT THIS MODULE MUST NEVER DO, each learned the hard way somewhere else in this repo:

  * never make the payload tree a library root. Since 4.0.0 one folder, <drive>\\Mutant Shop, holds
    Games beside Payloads, Homebrews and Game Mods (CONTRACT C2); the library walks Games only (the
    walker prunes the other three at a Mutant Shop root), and the payload tree must never be added
    to library.local_paths: Library.scan() registers every .pkg it finds as a game and
    normalise_pkg_names() RENAMES files on disk whose stem has characters outside [A-Za-z0-9._-] -
    it would rewrite the user's "PS4-Xplorer 2.0 (LAPY20009) - 2.08.pkg" and put five homebrews
    on the game shelf;
  * never TCP-probe a PS4's :9090. Opening GoldHEN's payload port and closing it again stops it
    listening. The POST of an ELF is the probe;
  * never resolve a PS5 payload load by bare basename. Payload Manager resolves /loadpayload by
    BASENAME against its own registered directory, so a file uploaded anywhere else can silently
    run an older copy. Everything here writes to /data/pldmgr/payloads/<stem>/<file>, which is the
    convention companion/deploy.py already uses for our own ELF;
  * never start a jailbreak-layer payload as a side effect. payload_bundle.h states the rule in its
    own words and this module enforces it with `layer == "jailbreak"` needing an explicit confirm;
  * never write into the user's real folders from a test or a run from source (4.0.0, CONTRACT C0).
    pcfolders is imported first and its audit hook installed before a single path is computed, and
    every writer below asks pcfolders.guard_write() before it writes, so a refusal is one sentence
    and a skipped step instead of a half-made folder. Only the installed exe writes there.
"""
import contextlib
import copy
import functools
import hashlib
import io
import json
import os
import re
import socket
import stat
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

# FIRST, BEFORE ANY PATH: the guard that keeps every test and every run from source out of the
# user's real folders (CONTRACT C0.1). Importing it in a test also puts the process in test mode
# (a temporary config); install_guard_hook() is a no-op in the installed exe outside test mode.
import pcfolders
pcfolders.install_guard_hook()

import filetypes                                                   # noqa: E402
import netlane                                                     # noqa: E402

# Where the console keeps what we give it. Both consoles already own SHOP_DATA_DIR and both already
# write into it at boot, so this is a subfolder of a folder that exists, not a new place on disk.
CONSOLE_PAYLOAD_DIR = "/data/pkg-mutant-shop/payloads"
CONSOLE_HOMEBREW_DIR = "/data/pkg-mutant-shop/homebrews"
# Payload Manager's OWN directory. /loadpayload resolves by basename against this, so a payload has
# to be here to be the one that actually runs. See companion/deploy.py's header.
PLDMGR_DIR = "/data/pldmgr/payloads"
# GoldHEN's own payload folder on a PS4 - a flat directory of .elf files, which is what its
# payload menu lists. Our send lane POSTs to the loader on :9090 and writes no file, so until now
# nothing this app did ever put our ELF where that menu could see it.
GOLDHEN_PAYLOAD_DIR = "/data/payloads"

CATALOG_NAME = "payloads-catalog.json"
# THE 3.99.5 FOLDER on the system drive, COMPUTED rather than written as "C:" (CONTRACT C0.2). A
# test can move the system drive to a fake one inside the temporary folder (PMS_SYSTEM_DRIVE,
# honoured only in test mode), so a gate that breaks shows up there and never in the user's
# folders. Since 4.0.0 (CONTRACT C7) it is no longer where the code looks: source_root() is
# pcfolders.payload_root(), which keeps this folder only while its move into Mutant Shop waits, and
# the tools read default_source_root(). What is PROTECTED is pcfolders.real_root_of(), which
# nothing redirects.
DEFAULT_SRC = os.path.join(pcfolders.system_drive(), pcfolders.LEGACY_PAYLOADS)

# The key prefix under which a homebrew is registered for serving. It is NOT a library title: the
# registry entry is added after `games` is assembled, the way PS4_TILE_KEY is, so nothing about it
# can reach the owner's game shelf.
SERVE_PREFIX = "PMS-HOMEBREW/"


class _Unset(object):
    """A family not given (4.0.0, CONTRACT D2): the caller has no catalogue to say whether a payload
    stem is shared by two projects - see console_facts. Tested by type, never by identity, so a
    second copy of this module still recognises it."""

    def __repr__(self):
        return "FAM_UNSET"


FAM_UNSET = _Unset()


def _fam_unset(fam):
    return isinstance(fam, _Unset)

_cat_lock = threading.Lock()
_cat = {"path": None, "mtime": 0.0, "data": None}

_rel_lock = threading.Lock()
_rel_cache = {}                    # repo -> {"at": ts, "tag": str, "assets": [...], "error": str}
RELEASE_TTL_S = 6 * 3600           # a release check is not urgent; six hours is plenty
ANSWER_TTL_S = 3600                # "has published nothing" is an answer, asked again in an hour
RETRY_S = 300                      # a failure is asked again in five minutes
RELEASE_CACHE_NAME = "release-cache.json"
_rel_cache_file = [""]             # where the cache is kept between runs; "" = memory only


# --------------------------------------------------------------------------- #
# the catalogue                                                                #
# --------------------------------------------------------------------------- #
def catalog_path(web_dir):
    return os.path.join(web_dir, "assets", CATALOG_NAME)


def catalog(web_dir):
    """The shipped catalogue, re-read only when the file changes.

    Returns {} rather than raising when it is missing: a build without one must show an empty panel
    and keep the rest of the app working, not fail a request the header polls.
    """
    p = catalog_path(web_dir)
    try:
        mt = os.path.getmtime(p)
    except OSError:
        return {}
    with _cat_lock:
        if _cat["path"] == p and _cat["mtime"] == mt and _cat["data"] is not None:
            return _cat["data"]
    try:
        with io.open(p, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return {}
    with _cat_lock:
        _cat.update({"path": p, "mtime": mt, "data": data})
    return data


# THE SHAPE scan() WALKS, WRITTEN DOWN ONCE. scan() iterates
# (("payload", "Payloads"), ("homebrew", "Homebrews")) x PLATFORMS, and since 4.0.0 Game Mods x
# PLATFORMS as well (CONTRACT C7, F6: per-game payloads and mods, Game Mods\<PS4|PS5>\<game>\...),
# so these six directories are exactly the places it will ever look. Keeping the list here rather
# than in the maker means the folders that get created and the folders that get read cannot drift
# apart - and test_payloads.py derives one from the other rather than hard-coding either.
GAME_MODS = pcfolders.GAME_MODS_DIR
SCAN_TOPS = (("payload", "Payloads"), ("homebrew", "Homebrews"))
SOURCE_LAYOUT = tuple(os.path.join(top, plat)
                      for top in ("Payloads", "Homebrews", GAME_MODS)
                      for plat in ("PS4", "PS5"))
# The name every catalogue carries for its folder (CONTRACT C7). A constant: nothing reads it, and
# the folder's own name inside all three artifacts would make tools/gen_payload_catalog.py --check
# fail the day the folder moved from "Mutant Payloads & HomeBrews" to "Mutant Shop".
SOURCE_NAME = "Payloads & Homebrews"


def source_layout_for(root):
    """The folders ensure_source_tree() makes inside `root`: SOURCE_LAYOUT - except Game Mods inside a
    3.99.5 "Mutant Payloads & HomeBrews" folder. That one is still the payload root while its move
    into Mutant Shop waits (a file in use at the first start), and a Game Mods folder made in it
    would stop that move for good: the migration refuses a legacy payload folder that holds Games
    or Game Mods of its own (CONTRACT C3 precondition 7)."""
    name = os.path.basename(os.path.normpath(str(root or ""))).lower()
    if name == pcfolders.LEGACY_PAYLOADS.lower():
        return tuple(d for d in SOURCE_LAYOUT if d.split(os.sep)[0] != GAME_MODS)
    return SOURCE_LAYOUT


def ensure_tree(root, subdirs, cfg=None):
    """Create `root` and each of `subdirs` inside it. Returns {ok, root, created, error?, refused?}.

    A MISSING FOLDER IS NOT A CONDITION TO REPORT, IT IS ONE TO FIX. The app used to tell the owner
    "That folder is not on this PC: C:/Mutant Payloads & HomeBrews" and leave them to go and make
    it - on a machine where the app knows the path, knows the layout, and had just decided it could
    do nothing without it. The games side has had a button for this since early on; the only thing
    a button adds over doing it is a chance to not press it.

    Deliberately forgiving: it creates what is missing and says so, and a root that cannot be made
    (a drive that is not there, a path with no permission) is an error returned, never an
    exception - this runs on the startup path and from inside a request, and neither may die
    because a folder could not be made.

    EACH FOLDER IT WOULD CREATE IS ASKED FOR FIRST (pcfolders.guard_write, CONTRACT C0.2): a test or
    a run from source never creates a folder under the user's real folders. A refusal answers
    {"ok": False, "refused": True, "error": <the sentence>} and creates nothing more - the same
    shape as server.ensure_library_tree. A folder that is already there is never asked about,
    because nothing is written to it. `cfg` is the config that may name a real folder on purpose
    (test mode only); None is the one the server handed pcfolders.set_guard_config().
    """
    created, base = [], os.path.normpath(root or "")
    if not base:
        return {"ok": False, "error": "no folder to create", "created": [], "root": base}
    for p in [base] + [os.path.join(base, d) for d in (subdirs or ())]:
        try:
            if not os.path.isdir(p):
                pcfolders.guard_write(p, cfg, "create")
                os.makedirs(p)
                created.append(p)
        except pcfolders.RealRootRefused as e:
            return {"ok": False, "refused": True, "error": str(e), "created": created,
                    "root": base}
        except OSError as e:
            return {"ok": False, "error": str(e), "created": created, "root": base}
    return {"ok": True, "root": base, "created": created}


def ensure_source_tree(cfg):
    """Make sure the payload folder exists, with the directories scan() reads (source_layout_for)."""
    root = source_root(cfg)
    return ensure_tree(root, source_layout_for(root), cfg=cfg)


def source_root(cfg):
    """Where the payload folder is - THE MAIN PAYLOAD ROOT, the only one anything is ever written to.

    pcfolders.payload_root(cfg) since 4.0.0 (CONTRACT C7), so the library, this panel, the tools and
    the migration agree on one answer: payloads.root when the config names one; else the main
    Mutant Shop folder once it holds Payloads or Homebrews (or once the 3.99.5 folder is gone); else
    the 3.99.5 "Mutant Payloads & HomeBrews" folder while its move waits.

    IN TEST MODE A CONFIG THAT NAMES NO FOLDER GETS A TEMPORARY ONE (CONTRACT C0.2), and that rule
    lives in payload_root too: the tests run on a config they built themselves, and one that forgot
    payloads.root used to land on the user's real folder - where ensure_source_tree() built the
    layout and the update lane downloaded. It is the test's own main root now
    (<tempdir>\\pms-test-<pid>\\Mutant Shop unless the config names library.main_root), removed
    when the process ends, never DEFAULT_SRC - so not even a fake legacy tree on a fake drive gets
    the layout built inside it. Only a test that may migrate (its fake drive inside the temporary
    folder) sees the fake drive's folders. A test that wants to READ the user's folder asks
    default_source_root(), which never writes.

    Other drives' payload folders are READ-ONLY extra roots (CONTRACT C5) - see scan_roots()."""
    return pcfolders.payload_root(cfg)


def _system_drive_root():
    """%SystemDrive% as "X:\\", else "C:\\" - the REAL system drive, which test mode never moves."""
    v = (os.environ.get("SystemDrive") or "").strip()
    if re.match(r"^[A-Za-z]:[\\/]*$", v):
        return v[0].upper() + ":\\"
    return "C:\\"


def default_source_root():
    """THE USER'S PAYLOADS FOLDER, FOR READING ONLY (CONTRACT C7). The tools and the gates that read
    what the user keeps (the catalogue's generator, the sync tools, test_payloads' "every curated
    entry is reached") ask this instead of source_root(cfg), which a test redirects to a temporary
    folder. In order:
      PMS_PAYLOAD_SRC, when it is set;
      <system drive>\\Mutant Shop, when it holds Payloads or Homebrews (the merged folder of 4.0.0);
      <system drive>\\Mutant Payloads & HomeBrews, the folder 3.99.5 used, while it is there;
      <system drive>\\Mutant Shop otherwise.
    The system drive is the real one: test mode and PMS_SYSTEM_DRIVE never move it. Nothing here
    writes, creates or checks more than whether a folder exists."""
    env = (os.environ.get("PMS_PAYLOAD_SRC") or "").strip()
    if env:
        return os.path.normpath(env)
    drive = _system_drive_root()
    merged = os.path.join(drive, pcfolders.MAIN_NAME)
    if any(os.path.isdir(os.path.join(merged, top)) for top in ("Payloads", "Homebrews")):
        return merged
    legacy = os.path.join(drive, pcfolders.LEGACY_PAYLOADS)
    if os.path.isdir(legacy):
        return legacy
    return merged


def bundled_ours(item):
    """Our own artifact as the running exe carries it, or None.

    THE EXE SHIPS THE PS4 PAYLOAD. server.py has bundled `ps4-elf/PKG-MUTANT-SHOP-PS4.elf` since
    long before this panel existed, for the reason written there: it is the difference between
    "switch the PS4 on" and "switch the PS4 on, then go and find the icon". So a second PC with no
    source folder was reporting "not on this PC" about a file it was carrying inside itself - the
    owner saw exactly that on Casita. The PS5's 34 MB ELF is deliberately NOT bundled, so this
    answers None for it and the peer lane takes over.

    Read from the frozen bundle only. From source the ordinary folder lookup already finds the repo
    copy, and pointing at ../ps5-app/onconsole here would make a dev checkout claim to hold a build
    it may not have made yet.
    """
    if not getattr(sys, "frozen", False):
        return None
    fname = (item or {}).get("file")
    if fname == "PKG-MUTANT-SHOP.elf":
        # ...AND THE PS5 ONE IS RIGHT BESIDE THE EXE. It is deliberately not inside it (47 MB
        # unpacked into %TEMP% on every launch), but the release zip ships the two side by side,
        # and a fresh PC that had just unzipped it reported "not on this PC" about a file one
        # folder entry away - until GitHub answered, and for ever when it did not. Accepted only
        # when it is THIS build: a stray older ELF in the same folder must never be sent as ours.
        try:
            p5 = os.path.join(os.path.dirname(os.path.abspath(sys.executable)), fname)
            if os.path.isfile(p5) and ours_version(p5) == _running_version[0] \
                    and _running_version[0]:
                return p5
        except Exception:
            pass
        return None
    if fname != "PKG-MUTANT-SHOP-PS4.elf":
        return None
    p = os.path.join(getattr(sys, "_MEIPASS", ""), "ps4-elf", "PKG-MUTANT-SHOP-PS4.elf")
    return p if p and os.path.exists(p) else None


_running_version = [""]          # set by the server at start: the build that is answering


def set_running_version(v):
    _running_version[0] = str(v or "")


# --------------------------------------------------------------------------- #
# the seed store: files this app carries because nothing else publishes them    #
# --------------------------------------------------------------------------- #
SEED_DIR = "seed"


def seed_roots():
    """Where a seed file may be found, best first: beside the exe, then the source tree."""
    out = []
    try:
        if getattr(sys, "frozen", False):
            out.append(os.path.join(os.path.dirname(os.path.abspath(sys.executable)), SEED_DIR))
            out.append(os.path.join(getattr(sys, "_MEIPASS", ""), SEED_DIR))
        else:
            here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            out.append(os.path.join(here, "assets", "payloads", SEED_DIR))
    except Exception:
        pass
    return [d for d in out if d]


def seed_source(item):
    """The carried copy of a `bundled` item, or None.

    `bundled` reads "seed/<PLAT>/<name>"; the part after "seed/" is looked for under each seed
    root. Nothing outside those roots is ever answered, whatever the catalogue says. A file inside
    this app itself ("carried/...") is looked for in its one place (carried_path).
    """
    rel = str((item or {}).get("bundled") or "").replace("\\", "/")
    if is_carried(item):
        p = carried_path(rel)
        return p if p and os.path.isfile(p) else None
    if not rel.startswith(SEED_DIR + "/") or ".." in rel.split("/"):
        return None
    tail = rel[len(SEED_DIR) + 1:].replace("/", os.sep)
    for root in seed_roots():
        p = os.path.join(root, tail)
        if os.path.isfile(p):
            return p
    return None


# --------------------------------------------------------------------------- #
# carried: files inside this app, for what nobody publishes (4.0.0)             #
# --------------------------------------------------------------------------- #
# THE SEED STORE IS ONE PC'S; THIS IS EVERYBODY'S. A release that only ever existed as a file handed round (the
# Leonida Menu) cannot be downloaded by a new user and cannot be checked for a newer one, so the app brings
# it: in the exe, in the PS5's own build, and in the repository both are made from. To every lane such a
# file is a RELEASE WHOSE ONE FILE IS HERE ALREADY, exactly as our own build is one (ours_release) - an
# older copy on this PC or on a console gets an ordinary Update, with no network - and a newer copy of the
# user's own is the release instead of it.
CARRIED_DIR = "carried"


def is_carried(item):
    """Does this item's file travel inside the app ("carried/<PLAT>/...") with nothing else to fetch it from?"""
    it = item or {}
    return (str(it.get("bundled") or "").replace("\\", "/").startswith(CARRIED_DIR + "/")
            and not it.get("repo") and not source_key(it))


def carried_here(item):
    """...and does THIS copy of the app hold it? Then it has a release, though no project (ours_release)."""
    return is_carried(item) and seed_source(item) is not None


def carried_path(rel):
    """The path "carried/<PLAT>/<name>" (a file or a folder) names on this machine, or None.

    In the exe it is unpacked with it; from source it is the copy under <plat>-app/onconsole/payloads that
    the console's own build embeds - one copy in the repository for both."""
    parts = str(rel or "").replace("\\", "/").split("/")
    if (len(parts) < 3 or parts[0] != CARRIED_DIR or parts[1] not in PLATFORMS
            or any(x in ("", ".", "..") or ":" in x for x in parts)):
        return None
    if getattr(sys, "frozen", False):
        root = os.path.join(getattr(sys, "_MEIPASS", ""), CARRIED_DIR, parts[1])
    else:
        root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "%s-app" % parts[1].lower(), "onconsole", "payloads")
    p = os.path.join(root, *parts[2:])
    return p if os.path.exists(p) else None


# THE DAY A PAYLOAD WAS BUILT, where its compiler wrote it in ("built Dec  3 2026 02:17:46"). A project that
# publishes its file again under the version it already had leaves nothing else that says which is the later.
_BUILT_RE = re.compile(rb"built ([A-Z][a-z]{2}) ([ 0-3][0-9]) (20[0-9]{2}) ([0-2][0-9]):([0-5][0-9]):([0-5][0-9])")
_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
_build_memo = {}                               # (path, version pattern) -> (size, mtime_ns, version, built)


def build_facts(path, ver_re=""):
    """(version, built) out of a payload's own bytes: what `ver_re` reads ("" without one), and the day and time it
    was built as one number, 20261203021746 - 0 when it says none, or two different ones."""
    try:
        st = os.stat(path)
        sig = (st.st_size, getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9)))
        hit = _build_memo.get((path, ver_re))
        if hit and hit[:2] == sig:
            return hit[2:]
        with io.open(path, "rb") as f:
            blob = f.read()
    except OSError:
        return "", 0
    m = re.search(ver_re.encode("utf-8", "replace"), blob) if ver_re else None
    days = set(int("%s%02d%02d%s%s%s" % (y.decode(), _MONTHS.index(mo.decode()) + 1, int(d),
                                         h.decode(), mi.decode(), s.decode()))
               for mo, d, y, h, mi, s in _BUILT_RE.findall(blob) if mo.decode() in _MONTHS)
    out = (m.group(1).decode("ascii", "replace") if m else "", days.pop() if len(days) == 1 else 0)
    if len(_build_memo) > 64:
        _build_memo.clear()
    _build_memo[(path, ver_re)] = sig + out
    return out


def build_cmp(a, b):
    """1 / -1 / 0: is the copy `a` (version, built) later than `b`? By the version rule; where that says the
    same or cannot tell, by the two build days; 0 when those do not say either."""
    c = version_cmp(a[0], b[0])
    if c:
        return c
    return (a[1] > b[1]) - (a[1] < b[1]) if a[1] and b[1] else 0


def _entry_of(it):
    """The curated entry a payload row is made from, out of the catalogue in hand; {} without one."""
    key = str((it or {}).get("curated_key") or (it or {}).get("id") or "")
    for cat in (_live["cat"], _cat["data"]):
        c = (((cat or {}).get("curated") or {}).get("payloads") or {}).get(key)
        if isinstance(c, dict):
            return c
    return {}


def build_name(path, v):
    """What a copy whose file says version `v` is called: known-versions' name for these very bytes when that counts the
    builds of this version ("v0.5b-2", the second file published as v0.5b) - a console that has the first one
    can tell them apart by nothing else - else `v`."""
    k = str((known_versions().get(sha256_cached(path)) or {}).get("version") or "").lstrip("vV")
    return k if v and k.startswith(v + "-") and k[len(v) + 1:].isdigit() else v


def carried_source(cfg, it):
    """(path, version, older) - the copy of a carried item to deliver: the newer of the folder's and the one
    inside this app. `older` holds the sha256 of the copy it beats. THE USER'S OWN STAYS unless the app's is
    later - by version, or, at one version, by the day it was built - so a build they added by hand is
    never undone by the one the app came with."""
    src = seed_source(it) if is_carried(it) else None
    mine = local_path(cfg, it)
    mine = mine if mine and os.path.isfile(mine) else None
    if not src:
        return mine, str((it or {}).get("version") or "") if mine else "", []
    ours = _carried_facts(it, src)
    if not mine:
        return src, build_name(src, ours[0]), []
    held = (str((it or {}).get("version") or ""), build_facts(mine, str(_entry_of(it).get("ver_re") or ""))[1])
    a, b = sha256_cached(src), sha256_cached(mine)
    rank = 0 if a == b else build_cmp(ours, held)
    if rank == 1:
        return src, build_name(src, ours[0]), [b]
    return mine, build_name(mine, held[0]), [a] if rank == -1 else []


def _carried_facts(it, src):
    """build_facts of the app's own copy; a file that does not say its version has known-versions' name for it."""
    v, built = build_facts(src, str(_entry_of(it).get("ver_re") or ""))
    return v or str((known_versions().get(sha256_cached(src)) or {}).get("version") or ""), built


def from_app(item):
    """The row of a carried item AS THE APP'S OWN COPY OF IT: local_path answers that file, so every lane that sends
    "this PC's copy" sends those bytes. For a folder that could not take them - the older file is open in
    another program, or nobody may write there: the newer build goes to the console all the same, and the
    older one never goes instead of it."""
    src = seed_source(item) if is_carried(item) else None
    if not src:
        return item
    return dict(item, _from_app=True, version=build_name(src, _carried_facts(item, src)[0]), version_from="file",
                size=os.path.getsize(src), sha256=sha256_cached(src))


# ONE PRESS AT A TIME WRITES A CARRIED COPY. Two Sends, or a Send and the queue's Update, used one .part and one .bak in the
# same folder: either could find the other's half-way and answer that the old file could not be replaced.
carried_lock = threading.RLock()


def _carried_one_by_one(fn):
    """download_asset, under carried_lock for a carried item; any other item's as it is."""
    @functools.wraps(fn)
    def run(cfg, item, *a, **k):
        with (carried_lock if is_carried(item) else contextlib.nullcontext()):
            return fn(cfg, item, *a, **k)
    return run


def take_carried(cfg, item, log=None):
    """The folder's copy of a carried item, made the newest one this PC can give, with the files published beside
    it. Returns (ok, sentence). Nothing is fetched: the bytes are inside this app."""
    title = (item or {}).get("title") or (item or {}).get("id") or "it"
    with carried_lock:
        rel = ours_release(cfg, item, {})
        asset = pick_asset(rel, item) if rel.get("carried") else None
        if not asset:
            return False, "%s is not carried by this copy of the app." % title
        mine = local_path(cfg, item)
        if mine and sha256_cached(mine) == str(asset["digest"]).replace("sha256:", ""):
            carried_with(cfg, item, log=log)
            return True, "%s is already in your folder." % title
        ok, msg, _ver = download_asset(cfg, item, asset, log=log)
    return (True, "%s is in your folder." % title) if ok else (False, msg)


def beside_files(box):
    """The files published beside a payload, each by its path in their folder ("LeonidaWebServer/server.mjs"), sorted."""
    out = []
    for dp, _dn, fn in os.walk(box or ""):
        out += [os.path.relpath(os.path.join(dp, f), box).replace(os.sep, "/") for f in fn]
    return sorted(out)


def carried_with(cfg, item, sha="", log=None, refresh=False):
    """THE FILES PUBLISHED BESIDE A CARRIED PAYLOAD (`bundled_with`), in the item's own folder on this PC: its
    documents, the folders that came with them, and the empty file the user fills in. Returns how many were written;
    never a failure.

    Only beside the carried copy itself (`sha`, else this PC's copy): a newer one of the user's own has
    documents of its own. What is missing is put there. WHAT IS THERE IS REPLACED ONLY WHEN IT IS PROVEN TO BE A
    RELEASE'S OWN FILE (_published): every mod has a CHANGELOG.txt, and one with a line of the user's own in it is
    theirs. The file the user fills in keeps what they wrote and gets the texts of a new version when that very
    version has just come in (`refresh`; merge_filled)."""
    say = log or (lambda m: None)
    src, box = seed_source(item), carried_path((item or {}).get("bundled_with"))
    if not src or not box or not os.path.isdir(box):
        return 0
    mine = local_path(cfg, item)
    sha = sha or (sha256_cached(mine) if mine and os.path.isfile(mine) else "")
    if sha != sha256_cached(src) or ((item or {}).get("root_id") and not refresh):
        return 0                                         # (another drive's folder is as the user made it: read only)
    done = 0
    with carried_lock:
        try:
            home = carried_home(cfg, item)
            if not home:
                return 0
            pcfolders.guard_write(home, cfg, "write the documents into")
        except (pcfolders.RealRootRefused, OSError) as e:
            say("[payloads] %s" % e)
            return 0
        kv = known_versions()
        for name in beside_files(box):
            try:
                done += put_beside(cfg, item, os.path.join(box, *name.split("/")), home, name, kv, refresh)
            except OSError as e:                         # (one that is open in another program keeps no other from coming)
                say("[payloads] %s beside %s: %r" % (name, (item or {}).get("id"), e))
    if done:
        say("[payloads] %s: %d file(s) of its release beside it in %s" % ((item or {}).get("id"), done, home))
    return done


def put_beside(cfg, item, src, home, name, kv=None, refresh=False):
    """One file published beside a payload, `name` its path there, into the item's own folder `home` by carried_with's
    rule: 1 when it was written, else 0. `refresh` when the very version it belongs to has just come in."""
    dest = os.path.join(home, *name.split("/"))
    with io.open(src, "rb") as f:
        body = f.read()
    # THE ONE THE USER FILLS IN MAY LIE BESIDE THE ELF, where its makers say to put it: that one is it, and an
    # empty second one in the item's own folder would be read instead of it.
    own = owner_data_file(cfg, item, name) if _merges(item, name) else None
    if own and os.path.normcase(os.path.dirname(own)) in [os.path.normcase(d) for d in
                                                          (home, write_folder(cfg, item))]:
        dest = own                                       # (one on another drive is read, and stays as it is)
    old = own or (dest if os.path.exists(dest) else "")
    if old and not _published(old, name, kv):
        new, was = _json_object(body), _json_object(_bytes_of(old)) if own else None
        if not refresh or new is None or was is None:
            return 0                                     # theirs, or not one this app can read: left alone
        both = merge_filled(new, was)
        if both == was and old == dest:
            return 0
        body = _filled_bytes(both)
    if body == _bytes_of(dest):
        return 0
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with io.open(dest + ".part", "wb") as f:
        f.write(body)
    os.replace(dest + ".part", dest)
    return 1


def _bytes_of(path):
    """A small file's bytes, None when there is none to read."""
    try:
        with io.open(path, "rb") as f:
            return f.read()
    except OSError:
        return None


def _published(path, name, kv=None):
    """Is the file at `path` one a release of a carried item came with under that name, byte for byte? known-versions has the
    sha256 of each (written by hand, as the builds' are) under its path beside the payload, and so has every later version
    of this app - which is how it knows an earlier release's CHANGELOG.txt from the user's own, or another mod's."""
    try:
        rec = (known_versions() if kv is None else kv).get(sha256_cached(path)) or {}
    except OSError:
        return False
    return not rec.get("from") and str(rec.get("asset") or "").lower() == str(name).lower()


def _named_after(folder, item):
    """Is this folder the item's own - named as it is - and not one that may hold other things beside it?"""
    return (os.path.basename(os.path.normpath(folder)).lower()
            == str((item or {}).get("title") or (item or {}).get("id")).lower())


def carried_home(cfg, item):
    """The folder a carried item's own files lie in: where its copy is written when that folder is ITS OWN - it has the
    item's name, or a release's files are in it (the folder its makers packed) - and else one of that name
    inside it. The folder of a copy put there by hand can be any: a game's, whatever it is called, or one
    with everything the user has. "" when nothing may be written now."""
    home = write_folder(cfg, item)
    if not home or _named_after(home, item):
        return home
    box, kv = carried_path((item or {}).get("bundled_with")), known_versions()
    if any(_published(os.path.join(home, n), n, kv) for n in beside_files(box)):
        return home
    return os.path.join(home, str((item or {}).get("title") or (item or {}).get("id")))


def seed_bundled(cfg, item, log=None):
    """Copy a carried file into the owner's folder. Returns (ok, sentence).

    ONE CATALOGUE ENTRY HAS NO DOWNLOAD ADDRESS ANYWHERE, so the app carries it. It is COPIED
    INTO THE FOLDER rather than answered from where it sits: once it is there every lane that
    already exists - the scan, the serve registry, Send, Keep on the console, a second PC asking
    this one - works unchanged, and nothing has to learn a special case. (Answering with a path
    inside the app's own files is the mistake download_asset's header records: an update was
    once written into PyInstaller's temp folder and vanished with the process.)

    Never over a file that is already there: what is in the owner's folder is the owner's. (A file
    inside this app is a release, so its older copy is brought up to it - take_carried.)
    """
    if is_carried(item):
        return take_carried(cfg, item, log)
    say = log or (lambda m: None)
    title = (item or {}).get("title") or (item or {}).get("id") or "it"
    src = seed_source(item)
    if not src:
        return False, "%s is not carried by this copy of the app." % title
    rel = str((item or {}).get("path") or "").replace("/", os.sep)
    if rel:
        wr = write_root(cfg, item, rel)
        dest = os.path.join(wr, rel)
    else:
        dd = str((item or {}).get("dest_dir") or "").replace("/", os.sep)
        if not dd:
            return False, "There is no recorded place for that file."
        wr = write_root(cfg, item, dd)
        dest = os.path.join(wr, dd, os.path.basename(src))
    if not wr:
        return False, pcfolders.MOVE_WAITS_SENTENCE      # a game's mod while the main move waits
    if os.path.exists(dest):
        return True, "%s is already in your folder." % title
    # ASKED FIRST (CONTRACT C0.2): a test or a run from source never copies into the user's folder.
    try:
        pcfolders.guard_write(dest, cfg, "copy into")
    except pcfolders.RealRootRefused as e:
        say("[payloads] %s" % e)
        return False, refused_sentence(title)
    try:
        folder = os.path.dirname(dest)
        if not os.path.isdir(folder):
            os.makedirs(folder)
        part = dest + ".part"
        with io.open(src, "rb") as a, io.open(part, "wb") as b:
            while True:
                chunk = a.read(1 << 20)
                if not chunk:
                    break
                b.write(chunk)
        os.replace(part, dest)
    except OSError as e:
        try:
            os.remove(dest + ".part")
        except OSError:
            pass
        return False, "%s could not be copied into your folder (%s)." % (
            title, e.__class__.__name__)
    say("[payloads] seeded %s from the app's own copy" % dest)
    return True, "%s is in your folder." % title


def refused_sentence(title):
    """What a writer says when pcfolders refused it (CONTRACT C0.2, house style: what happened and
    what to do, no path on a television - the path goes to the log line beside it)."""
    return ("%s was not written to your folder: this copy of the app is a test or a run from "
            "source, and only the installed app changes that folder. Use the installed app."
            % (title or "It"))


def kept_match(kept, item):
    """The path of this homebrew's package ON THE CONSOLE, out of the console's own kept list, or "".

    `kept` is {byte count: path} - the console reports every package it can reach and the owner
    renames files, so a byte count is the honest primary key: it is a fact about the contents.

    IT IS NOT ENOUGH ON ITS OWN. The size being compared is `item["size"]`, and for any item this
    machine does not hold that is the size the CATALOGUE recorded - the author's folder, for the
    release they had. DolphinPS4 is recorded at 202,244,096 bytes for v03.51 while the owner's
    console holds v04.00, so the console's copy was invisible to a panel that had its path in
    hand. The title id is what survives a version change, and the console reports it inside the
    path it gives us.
    """
    if not kept:
        return ""
    try:
        sz = int((item or {}).get("size") or 0)
    except (TypeError, ValueError):
        sz = 0
    # ...BUT NOT FOR A PROJECT WHOSE RELEASES SHARE ONE LENGTH (`same_size`, 3.99.5). Every public
    # XCloud4 package is 12,713,984 bytes and every VCFG one 6,619,136, so a byte count there names
    # no release; the title id in the path still does (CONTRACT A7.1).
    if sz and sz in kept and not (item or {}).get("same_size"):
        return kept[sz] or ""
    tid = str((item or {}).get("title_id") or "").strip().upper()
    if not tid:
        return ""
    for p in kept.values():
        if tid in str(p or "").upper():
            return p or ""
    return ""


def register_local(registry, sizes, cfg, item):
    """Teach a serve registry about an item whose bytes are on THIS machine. Returns the key or "".

    WHY THIS EXISTS. The registry is built inside the library scan, and a scan is a moment:
    everything this panel downloads arrives after it, and nothing in the download lane triggers
    another. So the install route read the registry as if it were the filesystem and refused with
    "X is not on this PC" about a file it had just written there - which is what the owner hit,
    on a package they had downloaded seconds earlier.

    An empty answer means the bytes genuinely are not here, which is a different lane's problem
    (a peer may hold them, or they can be fetched). Nothing is invented: the path is only
    registered when os.path.exists agrees.
    """
    p = local_path(cfg, item)
    if not p:
        return ""
    key = serve_key(item)
    if not key:
        return ""
    registry[key] = p
    if sizes is not None:
        try:
            # A FOLDER APP HAS NO st_size WORTH HAVING - its size is the tree's, which the
            # catalogue already measured.
            sizes[key] = (item.get("size") or 0) if os.path.isdir(p) else os.path.getsize(p)
        except OSError:
            pass
    return key


def local_path(cfg, item):
    """Absolute path of an item's bytes on THIS PC, or None when the folder is not here.

    None is an ordinary answer, not an error: the exe runs on machines that never had the source
    folder, and the panel says "not on this PC" instead of pretending the file is reachable.

    AN ITEM FOUND ON ANOTHER DRIVE (CONTRACT C5) carries root_id, and its `path` is relative to
    THAT drive's folder: it is served, sent and installed from where it is. A drive that has gone
    since the scan answers None, like any folder that is not here - and so does a file at that path
    that is no longer the one the scan found (see _still_the_scanned).

    A SUPERSEDED COPY (two files of one item, see mark_superseded) answers None too: it stays in the
    catalogue so its tile can name it, but no lane may serve, send or install it - the item is the
    newer copy, and this is the one place every lane asks.
    """
    if (item or {}).get("superseded"):
        return None
    if (item or {}).get("_from_app"):
        return seed_source(item)                 # the folder could not take it (from_app)
    rel = (item or {}).get("path")
    if not rel:
        return None
    root = item_root(cfg, item)
    if root:
        p = os.path.join(root, rel.replace("/", os.sep))
        if os.path.exists(p) and (not (item or {}).get("root_id") or _still_the_scanned(p, item)):
            return p
    return bundled_ours(item) if (item or {}).get("ours") else None


def _still_the_scanned(p, item):
    """Is the file (or folder app) at `p` still the one the scan found for this item? (CONTRACT C5)

    ASKED ONLY FOR AN ITEM ON ANOTHER DRIVE. Its folder comes from the root map of the last look
    (_ro_roots), and a drive's LETTER can change under that map: two drives that swap letters put
    drive B's folder at the path the map gives for drive A, and pcfolders' drive cache can keep the
    old letters for up to a minute. root_id is the volume serial, so the next look is right again -
    until then the path would hand out drive B's bytes under drive A's version and sha256. So the
    bytes are checked here: the size (a stat), then the sha256 through sha256_cached - for the file
    the scan hashed at this very path that is a dictionary lookup, and only a file that changed is
    read again. A folder app has no sha256: its title id and its tree's size (dir_stats, remembered
    the same way) are checked instead. Any doubt answers False - "not on this PC" until the next
    look, never another file under this item's name."""
    try:
        if (item or {}).get("shape") == "folder":
            if not os.path.isdir(p):
                return False
            pj = folder_app(p) or {}
            tid = str((item or {}).get("title_id") or "").strip()
            if tid and (pj.get("titleId") or os.path.basename(p) or "").strip() != tid:
                return False
            want = (item or {}).get("size")
            return want is None or dir_stats(p)[1] == int(want or 0)
        if not os.path.isfile(p):
            return False
        want = (item or {}).get("size")
        if want is not None and os.path.getsize(p) != int(want or 0):
            return False
        sha = str((item or {}).get("sha256") or "")
        return not sha or sha256_cached(p) == sha
    except (OSError, TypeError, ValueError):
        return False


# --------------------------------------------------------------------------- #
# the roots: the main one, written to; other drives' folders, read only (C5)    #
# --------------------------------------------------------------------------- #
_roots_lock = threading.Lock()
_ro_roots = {}          # root_id -> path of the read-only payload roots the last look found
# THE COMPANION'S CACHED PAYLOAD ROOTS (CONTRACT C4.3): the running server hands its own cache in
# (set_roots_provider) - the roots its library scan and watch thread asked pcfolders for - so a
# request that builds the catalogue (/api/payloads, every lane that looks an item up) stats no other
# drive's folder. The provider answers None before the first scan; then pcfolders is asked here.
_ROOTS_PROVIDER = [None]


def set_roots_provider(fn):
    """fn() -> the payload roots (pcfolders.payload_roots' shape) the companion cached, or None."""
    _ROOTS_PROVIDER[0] = fn


def _payload_roots(cfg):
    fn = _ROOTS_PROVIDER[0]
    if fn is not None:
        roots = fn()
        if roots is not None:
            # THE MAIN DRIVE'S OWN MUTANT SHOP IS LOOKED AT NOW, never taken from the cache: while the
            # payloads wait in their 3.99.5 folder a game's mod is written there (write_root), and
            # the file a Get wrote a moment ago is listed by the very next look - not after the next
            # watch tick. A few stats on the main drive (pcfolders.main_shop_root), no drive probe.
            out = [r for r in roots if (r or {}).get("root_id") != pcfolders.MAIN_SHOP_ROOT_ID]
            ms = pcfolders.main_shop_root(cfg)
            if ms is not None:
                out.insert(1 if out else 0, ms)
            return out
    return pcfolders.payload_roots(cfg)


def scan_roots(cfg):
    """[(path, root_id)] - every payload root live_catalog() scans, the main one first.

    The main root is source_root(cfg), root_id "". The others are the read-only extra roots
    pcfolders.payload_roots() lists (CONTRACT C5): each used drive's Mutant Shop that holds Payloads,
    Homebrews or Game Mods (and a 3.99.5 payload folder on such a drive), only in state "ok", never
    the main root again. Their root_id is the drive's volume serial; a second root on the same drive
    gets "<serial>-2" so an id still names exactly one folder. The drive list is pcfolders' cache -
    nothing here probes a drive - and in test mode it is empty unless a test hands one in. In the
    running companion the roots themselves are its cache (set_roots_provider): no folder of another
    drive is statted to list them."""
    main = source_root(cfg)
    out, seen = [(main, "")], set()
    try:
        roots = _payload_roots(cfg)
    except Exception as e:
        print("[payloads] the other drives' folders could not be listed: %r" % (e,))
        roots = []
    for r in roots or ():
        rid = str((r or {}).get("root_id") or "").strip()
        path = str((r or {}).get("path") or "").strip()
        if not rid or not path or (r or {}).get("state") != "ok":
            continue
        if pcfolders.real_paths_equal(path, main):
            continue
        base, k = rid, 1
        while rid in seen:
            k += 1
            rid = "%s-%d" % (base, k)
        seen.add(rid)
        out.append((os.path.normpath(path), rid))
    with _roots_lock:
        _ro_roots.clear()
        _ro_roots.update((rid, p) for p, rid in out[1:])
    return out


def _root_path(cfg, rid):
    """The folder of read-only root `rid`, or "" when no drive holds it now."""
    with _roots_lock:
        p = _ro_roots.get(rid)
    if p is None:
        p = dict((r, q) for q, r in scan_roots(cfg)[1:]).get(rid)
    return p or ""


def item_root(cfg, item):
    """The folder an item's `path` is relative to: its own drive's folder when it carries root_id
    (CONTRACT C5), else the main payload root. "" when that drive is not here."""
    rid = str((item or {}).get("root_id") or "").strip()
    if not rid:
        return source_root(cfg)
    return _root_path(cfg, rid)


def write_root(cfg, item=None, rel=""):
    """The folder a catalogue path (`rel`: an item's path or dest_dir) is WRITTEN under: the main
    payload root (source_root) - except while that is still the 3.99.5 "Mutant Payloads & HomeBrews"
    folder (its move into Mutant Shop waits, C3): then a GAME MODS path, or an item read from the main
    Mutant Shop (root_id pcfolders.MAIN_SHOP_ROOT_ID), is written under <main>\\Mutant Shop - the very
    place payload_roots reads it from. A Game Mods folder made inside the 3.99.5 folder would stop its
    move for good (C3 precondition 7: source_layout_for never makes one there either).
    "" - NOWHERE, NOW - for such a write while the main drive's move itself waits and <main>\\Mutant
    Shop is not there yet (pcfolders.main_move_waits, C3 "S1, P refused"): making it would turn the
    move's one rename into a merge. Every caller answers pcfolders.MOVE_WAITS_SENTENCE then."""
    root = source_root(cfg)
    if os.path.basename(os.path.normpath(str(root or ""))).lower() != pcfolders.LEGACY_PAYLOADS.lower():
        return root                              # not the 3.99.5 folder: everything goes here
    rid = str((item or {}).get("root_id") or "").strip()
    head = str(rel or "").replace("\\", "/").lstrip("/").split("/", 1)[0].lower()
    if rid == pcfolders.MAIN_SHOP_ROOT_ID or head == GAME_MODS.lower():
        if pcfolders.main_move_waits(cfg):
            return ""                            # nothing under the new name while its move waits
        return pcfolders.main_root(cfg)
    return root


def write_folder(cfg, item):
    """The folder an item's files are WRITTEN to - always under the MAIN payload root (CONTRACT C5:
    downloads, unpacks and release notes never go to another drive). For an item held there, its
    own folder; for one held on another drive, the same place under the main root; for one not
    downloaded yet, its dest_dir. "" when nothing says where - or, for a game's mod, while the main
    drive's move waits (write_root). A game's mod while the payloads still wait in their 3.99.5
    folder: under the main Mutant Shop (write_root)."""
    rel = str((item or {}).get("path") or "").replace("/", os.sep)
    dd = "" if rel else str((item or {}).get("dest_dir") or "").replace("/", os.sep)
    wr = write_root(cfg, item, rel or dd) if (rel or dd) else ""
    if not wr:
        return ""
    if rel:
        return os.path.dirname(os.path.join(wr, rel))
    return os.path.join(wr, dd)


def read_only_root_of(path):
    """The read-only payload root on another drive that holds `path`, or "" (CONTRACT C5).

    Asked by every writer here that is handed a folder rather than an item (the release note, the
    helpers note, an archive's own rename): nothing is ever written into another drive's folder. It
    knows the roots the last scan_roots() found - the panel's catalogue is built at start-up and on
    every look, so they are known before anything is downloaded."""
    if not path:
        return ""
    with _roots_lock:
        # The main Mutant Shop listed while the payloads wait in their 3.99.5 folder (root_id
        # MAIN_SHOP_ROOT_ID) is the main drive's own folder - written to, never read only.
        roots = [p_ for rid_, p_ in _ro_roots.items() if rid_ != pcfolders.MAIN_SHOP_ROOT_ID]
    p = os.path.abspath(str(path))
    while True:
        for r in roots:
            if pcfolders.real_paths_equal(p, r):
                return r
        up = os.path.dirname(p)
        if up == p:
            return ""
        p = up


def _read_only_refused(path, what):
    """One log line and True when `path` is inside another drive's (read-only) payload folder."""
    ro = read_only_root_of(path)
    if ro:
        print("[payloads] Did not %s %s - it is in %s, a folder on another drive this app only "
              "reads; its own files go to the main folder." % (what, path, ro))
        return True
    return False


def serve_key(item):
    """The /library/<key> a homebrew is served under.

    IT HAS TO BE CLEAN, AND THAT IS NOT TIDINESS - IT IS THE WHOLE INSTALL.

    This used to be the file's path inside the owner's folder, verbatim. The console is handed that
    as a URL and gives it to its own installer, and **BGFT cannot fetch a URL with spaces or
    brackets in it**. Measured on the PS4, in its own install log:

        install: register failed rc=0x80991400 id=ED1633-PKGI13337_00-...
                 uri=http://10.0.0.76:8710/library/PMS-HOMEBREW/Homebrews/PS4/PKGI PS4/FPKGi_...pkg

    One space, in a folder the owner named "PKGI PS4". Itemzflow installed perfectly from the next
    folder along because that one happens to be called "Itemzflow". That is the entire difference
    between the homebrew that worked and the ones that did not, and it caught FPKGi on both
    consoles, PS4-Xplorer (spaces AND brackets) and the PS5's Internet Browser.

    Percent-escaping does not help - the PS5's own local lane says so from its own measurements:
    "It cannot fetch a percent-escaped URL ... the same request with a clean name returns res:0,
    the escaped one 'install failed'." That lane solves it by serving through a token url. This is
    the same answer for the lane where the PC does the serving.

    GAMES NEVER HIT THIS because the library renames them on disk - normalise_pkg_names() rewrites
    any stem with characters outside [A-Za-z0-9._-]. Homebrews are deliberately NOT in
    library.local_paths (that renamer would rewrite the owner's own files), so nothing was cleaning
    their names and nothing was meant to: the fix belongs here, on the way out, not on their disk.

    Built from the title id and the platform because both are stable, so a package that is renamed
    or moved inside the owner's folder keeps the same URL. It ends in .pkg because a url that does
    not is refused outright with 0x80990033.
    """
    plat = str((item or {}).get("platform") or "").upper()
    ident = str((item or {}).get("id") or "")
    key = re.sub(r"[^A-Za-z0-9._-]+", "-", "%s-%s" % (plat or "ANY", ident or "item")).strip("-")
    # Only a package gets the extension. A folder app is never fetched over HTTP by the console -
    # it is pushed into the drive ShadowMountPlus watches - so calling its key ".pkg" would be a
    # label that lies, and the install lane keys its routing off what the path actually is.
    return SERVE_PREFIX + key + (".pkg" if (item or {}).get("shape") == "pkg" else "")


def items_for(web_dir, platform=None, kind=None):
    out = []
    for it in (catalog(web_dir).get("items") or []):
        if platform and str(it.get("platform", "")).upper() != str(platform).upper():
            continue
        if kind and it.get("kind") != kind:
            continue
        out.append(it)
    return out


# --------------------------------------------------------------------------- #
# state: what is observably true right now                                      #
# --------------------------------------------------------------------------- #

def proc_stem(name):
    """The comparable stem of a payload filename.

    Payload Manager reports the name the payload was BUILT as, which is not always the name the
    file has on disk: measured on this console, "ftpsrv-ps5.elf" runs as "ftpsrv.elf" and
    "pldmgr_v0.5.2.elf" as "pldmgr.elf". Comparing raw filenames therefore reports two live
    payloads as stopped. Strip the extension, the platform suffix and a version suffix, and the two
    names meet in the middle.

    ONE PASS WAS NOT ENOUGH, SO IT IS A FIXPOINT (3.99.5). OmniPad publishes OmniPad-PS5-1.0.4.elf:
    one pass stripped the version and left "omnipad-ps5", while the offer (OmniPad-PS5.elf) and the
    console lane's copy (omnipad-ps5.elf) both gave "omnipad" - so the PC lane never matched the
    console's copy of it. The two strips now repeat until a round changes nothing (at most four),
    and the console's pm_stem/p4_stem and the page's phbStem follow the same rule character for
    character (CONTRACT E8). stem(stem(x) + ".elf") == stem(x) for every name.

    A PS4 PAYLOAD MAY BE A .bin (4.0.0, CONTRACT E5): that extension goes exactly as .elf does, so
    onefamily.bin is "onefamily" here, in the page and in server_ps4.c's p4_stem.

    A FIRMWARE FAMILY ON THE END IS NOT PART OF THE NAME (4.0.2): [-_. ]?1[0-9]\\.?xx, while something is
    left before it. A 14.42 console's slots hold kstuff14.xx.elf and shadowmountplus-14.xx.elf, Kstuff-NG
    v1.06 publishes kstuff-14xx.elf: each is the payload of that stem - kstuff to every once-per-boot,
    never-auto and slot rule, shadowmountplus to its slot. The same rule in pm_stem, p4_stem and phbStem;
    tools/test_fw_rule.py holds the four to tools/fixtures/fw_cases.json.

    A PRE-RELEASE TAG RIGHT AFTER THE VERSION GOES WITH IT (4.0.2): "-pre", or "-pre-" and 7 to 40 hex
    characters. PLK publishes webkit-autoloader-installer_v0.9.1-pre-8736bec.elf: the hash went as a
    version and "-pre" stayed, so the folder scan made it a program of its own beside its v0.8.4. Only
    "-pre", never a "pre" inside a word, one with no version before it, or a hex tail without it.
    """
    n = (name or "").strip().lower()
    if n.endswith((".elf", ".bin")):
        n = n[:-4]
    for _round in range(4):
        m = re.sub(r"[-_](ps4|ps5)$", "", n)
        m = re.sub(r"[-_]v?\d+(\.\d+)*[a-z0-9]*(-pre(-[0-9a-f]{7,40})?)?$", "", m)
        f = re.sub(r"[-_. ]?1[0-9]\.?xx\Z", "", m)
        if f:
            m = f
        if m == n:
            break
        n = m
    return n


def item_stem(item):
    """The stem a console knows this payload by - from its file, or for an OFFER from its asset.

    An offered payload has no `file`: nothing has been downloaded on this PC. But a console with no
    PC fetches it itself and lands it as <stem of the asset>.elf (the page's own lane), so keying on
    the file alone gave "" for every offer, which matches nothing - and a PS4Mount-PS4, HyperHEN or
    Linux loader the console had fetched and was running read as not held, with no Run and no
    version, on the PC lane and the console lane alike. The asset hint is the name the console
    used, so it is the name to look for.

    ONE NAME PER PAYLOAD (4.0.0, CONTRACT E5): an entry with `file_as` lands under that name whatever
    its release calls the file - ps4debug-ng_v1.3.4_release_2026-11-05.bin is ps4debug-ng.bin in the
    folder and on the console - so its stem is that name's, also while the folder still holds a copy
    under the release's own name.
    """
    it = item or {}
    name = it.get("file_as") or it.get("file") or ""
    if not name and it.get("asset"):
        name = str(it.get("asset")) + ".elf"
    return proc_stem(name)


# THE STEMS THIS APP NEVER STAGES AT BOOT AND NEVER RESTARTS, on any lane, automatic or explicit.
# A homebrew enabler, kstuff, the Linux loader or the WebKit installer must not run twice in one
# boot, killing Payload Manager kills the manager itself, and our own program and its installer are
# replaced by the hand-over, never by a kill. 4.0.0 (CONTRACT E7.13) adds: NoUpdate, which changes
# the console's DNS; PSWloader and the Bazzite loader, which start another system; the two debuggers,
# which open the console's memory to the network (F7); PS Patch System, which patches the system shell;
# and BrowserPS5, whose file is an installer. Each name is the file's stem, without its version. The
# SAME LITERAL LIST is the page's PHB_NEVER_AUTO and shared/pms_keep.h's PMS_NEVER_AUTO;
# tools/test_payloads.py fails when the three differ. 4.0.3 adds the El Nino autoloader installer, which
# the catalogue offers now: an installer, as the WebKit one is (its file's stem). 4.0.4 adds
# nexHEN, a homebrew enabler the catalogue offers now (its file lands as nexhen.elf).
NEVER_AUTO = ("pldmgr", "pms-installer", "pkg-mutant-shop", "kstuff", "onionhen", "hyperhen",
              "webkit-autoloader-installer", "ps5-linux-loader", "byepervisor",
              "byepervisor-reborn", "byepervisor_reborn", "etahen",
              "noupdate", "pswloader", "browserps5", "bazzite-bootc-loader", "ps4debug-ng",
              "ps5debug-ng", "patch-bundle-loader-prospero", "eymenhuda-elninoautoloader", "nexhen")
# THE STEMS THAT ARE LOADED ONCE IN ONE BOOT, WHATEVER IS PRESSED (4.0.0): kstuff and the homebrew enablers. Each
# patches the kernel for as long as the console is on, so a second one finds the first one's patches: the good
# ones end by themselves without a word on the TV, and killing the first is reported to panic the console. A
# new copy starts when the console starts again. shared/pms_keep.h's PMS_ONCE_PER_BOOT is the same list
# (tools/test_payloads.py); the console's own load refuses by it too. (4.0.4: and nexHEN.)
ONCE_PER_BOOT = ("kstuff", "onionhen", "hyperhen", "byepervisor", "byepervisor-reborn",
                 "byepervisor_reborn", "etahen", "nexhen")
# THE STEMS THAT TAKE THEIR OWN RUNNING COPY'S PLACE WHEN THEY ARE STARTED AGAIN (4.0.0): OmniPad and Kraken Mount ask
# the one that runs to end, PS Patch System replaces its own parts. No restart of this app's is safe for them - their
# process has no name of its own, or is another file's - and none is needed: Run again is a plain load. Nothing
# else is ever loaded beside itself. shared/pms_keep.h's PMS_SELF_REPLACING is the same list (the console's load
# takes again=1 for these alone; tools/test_payloads.py). 4.0.4 adds PS5Upload's helper: a new copy
# raises its takeover flag, the running one shuts down by itself and leaves its jobs resumable, and the new one waits
# for it - its maker's code says one still finishing its exit "must not be killed mid-flush", and a kill skips the
# clean-up its signal handler does (payload/src/main.c at v14.0.18).
SELF_REPLACING = ("omnipad", "kraken-mount", "patch-bundle-loader-prospero", "ps5upload")
# THE STEMS WHOSE RESTART CAN TAKE A RUNNING GAME WITH IT: the three that mount games (Kraken Mount
# since 4.0.0), and nanodns, which is the console's DNS when it points at 127.0.0.1. The page's
# PHB_GAME_GUARD and shared/pms_keep.h's PMS_GAME_GUARD carry the same list. The catalogue's
# `game_guard` flag is set on exactly these infrastructure entries and on every PAYLOAD with a `game`
# block, which works inside the game it is made for (tools/test_payloads.py checks all four).
GAME_GUARD = ("shadowmountplus", "ps4mount", "nanodns", "kraken-mount")
# GOLDHEN'S OWN LISTENERS ON A PS4: its FTP (2121, measured: "220 GoldHEN FTP server v2.2") and its
# other port. An answer there proves nothing about OUR payloads, so neither is ever a live proof.
# 9090 is its loader and is never probed at all (see the module header). The page and server_ps4.c
# carry the same two numbers.
P4_GOLDHEN_PORTS = (2121, 1337)

ON_UPDATE = ("restart", "stage", "manual", "run-once", "self-update")


def on_update_of(item, helper=False):
    """What an Update does to this payload: "restart", "stage", "manual", "run-once" or "self-update".

    The catalogue's `on_update` (CONTRACT C3.4), with its defaults: the jailbreak layer is ALWAYS
    "stage", whatever the field says - a homebrew enabler loaded twice in one boot is how a console
    is lost; our own program and a helper default to "stage" (the hand-over replaces ours, and a
    helper is never started by this app); anything else defaults to "restart". The console's
    PAYLOAD_POLICY table is generated from this same function (tools/sync_payload_bins.py), so the
    console applies the rule it was told rather than one of its own.

    TWO WORDS SINCE 4.0.0 (CONTRACT D6), neither of which ever RESTARTS anything:
      run-once     an installer whose update is one run of the staged copy that leaves nothing
                   running (the WebKit autoloader installer). That run is an action of its own -
                   console_run_once() - never a restart;
      self-update  Payload Manager: its new copy is placed in its own self-update folder by the
                   console, and it switches to it by itself at its next start.
    """
    it = item or {}
    if str(it.get("layer") or "") == "jailbreak":
        return "stage"
    v = str(it.get("on_update") or "").strip().lower()
    if v in ON_UPDATE:
        return v
    if it.get("ours") or helper or it.get("helper_for"):
        return "stage"
    return "restart"


def _decision_inputs(stem, running, on_update, jailbreak, ours, helper, game_guard,
                     game_running, proc=""):
    """(names, running, on_update, guarded) read the way shared/pms_keep.h reads them.

    `running` counts only when it is known: True (or a count above 0); None means unknown and is
    not running. An empty on_update takes the C3.4 default, and a word the rule does not know reads
    "stage" - an unknown policy never restarts anything. The game guard is the catalogue flag OR
    the stem's place in GAME_GUARD, so a row that lost its flag is still guarded.

    TWO NAMES, BOTH CHECKED (3.99.5). `stem` is the catalogue's and `proc` the name Payload Manager
    lists the process under when the catalogue gives one (F2). The NEVER set, the game guard and
    the ftpsrv rule are keyed by catalogue stems, so a caller that handed over only the process
    name could otherwise restart Payload Manager under a name of its own; pms_keep.h and the page
    test both names the same way.
    """
    names = {str(stem or "").strip().lower(), str(proc or "").strip().lower()} - {""}
    run = running is True or (type(running) is int and running > 0)
    u = str(on_update or "").strip().lower()
    if not u:
        u = "stage" if (jailbreak or ours or helper) else "restart"
    elif u not in ON_UPDATE:
        u = "stage"
    guarded = bool(game_guard or (names & set(GAME_GUARD))) and bool(game_running)
    return names, run, u, guarded


def restart_decision(stem, plat, running, ours=False, on_update="", jailbreak=False,
                     helper=False, game_guard=False, game_running=False, transfer_running=False,
                     proc=""):
    """What an UPDATE does to a running payload (CONTRACT C3.1): {"action", "why"}.

    "stage" puts the new copy where it starts next and leaves the running one alone; "restart"
    stops the old copy and starts the new one. ONE PURE FUNCTION, THREE TIMES: this, the page's
    phbRestartWanted and shared/pms_keep.h's pms_restart_decide, and tools/fixtures/
    restart_cases.json runs all three on every row and fails when they disagree. The order of the
    rules is the contract's; each answer names the rule that gave it. `stem` is the catalogue
    stem and `proc` the process name when the catalogue gives one; either may name a set member.
    """
    s, run, on_update, guarded = _decision_inputs(stem, running, on_update, jailbreak, ours,
                                                  helper, game_guard, game_running, proc)
    if not run:
        return {"action": "stage", "why": "not-running"}
    if ours or (s & set(NEVER_AUTO)):
        return {"action": "stage", "why": "never"}
    if jailbreak:
        return {"action": "stage", "why": "jailbreak-layer"}
    if helper:
        return {"action": "stage", "why": "helper"}
    if str(plat or "").upper() == "PS4":
        return {"action": "stage", "why": "ps4-cannot-stop"}
    if on_update == "manual":
        return {"action": "stage", "why": "manual"}
    # THE TWO 4.0.0 WORDS BEFORE THE STAGE-ONLY RULE (CONTRACT D6), each under its own reason:
    # "stage-only" says the new copy waits for a restart nobody may do, and neither of these does.
    if on_update in ("run-once", "self-update"):
        return {"action": "stage", "why": on_update}
    if on_update != "restart":
        return {"action": "stage", "why": "stage-only"}
    if guarded:
        return {"action": "stage", "why": "game-running"}
    if "ftpsrv" in s and transfer_running:
        return {"action": "stage", "why": "transfer-running"}
    return {"action": "restart", "why": ""}


def explicit_restart_decision(stem, plat, running, ours=False, on_update="",
                              jailbreak=False, helper=False, game_guard=False,
                              game_running=False, transfer_running=False, proc=""):
    """What the owner's Restart press does (CONTRACT C3.2): {"action", "why"}.

    The press is two presses, so it is explicit - which is why rule 7 of the update decision
    (stage-only) does not apply here: a payload that an Update only stages can still be restarted
    on request. Everything that protects the console still does: a HEN, the loader, Payload
    Manager, the installer and a helper are never restarted, a PS4 cannot stop a payload, OmniPad
    is the owner's own panel's to stop, and a running game or a transfer holds the restart back.
    Ours is the hand-over ("restart-ours"), which the page offers only when a newer build of ours
    is waiting.

    4.0.0 (CONTRACT D6): an installer that runs once, and a program that updates itself, are never
    restarted on request either - refused by their own word, after the manual rule and before the
    game and the transfer, which is shared/pms_keep.h's order.
    """
    s, run, on_update, guarded = _decision_inputs(stem, running, on_update, jailbreak, ours,
                                                  helper, game_guard, game_running, proc)
    if ours:
        return {"action": "restart-ours", "why": ""}
    if not run:
        return {"action": "refuse", "why": "not-running"}
    if s & set(NEVER_AUTO):
        return {"action": "refuse", "why": "never"}
    if jailbreak:
        return {"action": "refuse", "why": "jailbreak-layer"}
    if helper:
        return {"action": "refuse", "why": "helper"}
    if str(plat or "").upper() == "PS4":
        return {"action": "refuse", "why": "ps4-cannot-stop"}
    if on_update == "manual":
        return {"action": "refuse", "why": "manual"}
    if on_update in ("run-once", "self-update"):
        return {"action": "refuse", "why": on_update}
    if guarded:
        return {"action": "refuse", "why": "game-running"}
    if "ftpsrv" in s and transfer_running:
        return {"action": "refuse", "why": "transfer-running"}
    return {"action": "restart", "why": ""}


def run_again(it, con, plat, game=False, transfer=False, loaded=False):
    """WHAT A TILE'S RUN DOES, AND HOW A SEND AGAIN ENDS, ON A PAYLOAD THAT MAY BE AT WORK ALREADY (4.0.0): {"action", "why"}.

      load      a plain load: nothing of it runs, or a new start takes the running copy's place (SELF_REPLACING)
      restart   the explicit restart (explicit_restart_decision) - the old process is stopped, the new copy started
      handover  our own shop: the new build takes over from the one that answers
      wait      a running game or a transfer holds it back (`why`); it is done when that has ended, by itself
      no        nothing is started, and `why` says what to say: "self-update" (Payload Manager), "once-per-boot" (a kstuff,
                a homebrew enabler, a debugger that has moved into the system), "ps4-cannot-stop", "game-item" and
                "resident" (game_why), "manual" (its own page stops it), "running" (an installer or a loader in the
                middle of its work)

    `con` is the console's con block, `loaded` loaded_once() of the same answer, `game` / `transfer` whether something
    runs there that a restart would cut off. tools/fixtures/run_again_cases.json is its table."""
    it, con = it or {}, con or {}
    plat = str(plat or it.get("platform") or "").upper()
    stem, rstem = item_stem(it), run_stem(it)
    names = {stem, rstem} - {""}
    runs = con.get("running") is True
    if it.get("ours"):
        return {"action": "handover", "why": ""}
    if is_pldmgr(it):
        return {"action": "no", "why": "self-update"}
    if loaded:
        return {"action": "no", "why": "once-per-boot"}
    if not (runs or stays_on(it, con)):
        return {"action": "load", "why": ""}
    if plat == "PS4":
        return {"action": "no", "why": "ps4-cannot-stop"}
    if names & set(ONCE_PER_BOOT):
        return {"action": "no", "why": "once-per-boot"}
    guarded = bool(game) and bool(it.get("game_guard") or (names & set(GAME_GUARD)))
    if names & set(SELF_REPLACING):
        return {"action": "wait", "why": "game-running"} if guarded else {"action": "load", "why": ""}
    if not runs:
        return {"action": "no", "why": game_why(it) if isinstance(it.get("game"), dict) else "once-per-boot"}
    if "ps5debug-ng" in names:
        return {"action": "no", "why": "once-per-boot"}
    if isinstance(it.get("game"), dict) and (on_update_of(it) == "manual" or it.get("curated") is False):
        # ONE THIS APP CANNOT STOP: it names no process (Leonida Menu, LPZ Framegen), and refuses a second copy of itself -
        # or is the user's own, and nobody can say. A game item that has a process is stopped and started like any other.
        return {"action": "no", "why": game_why(it)}
    x = explicit_restart_decision(stem, plat, True, on_update=str(it.get("on_update") or ""),
                                  jailbreak=it.get("layer") == "jailbreak", helper=bool(it.get("helper_for")),
                                  game_guard=bool(it.get("game_guard")), game_running=bool(game),
                                  transfer_running=bool(transfer), proc=(rstem if rstem != stem else ""))
    if x["action"] == "restart":
        return {"action": "restart", "why": ""}
    if x["why"] in ("game-running", "transfer-running"):
        return {"action": "wait", "why": x["why"]}
    return {"action": "no", "why": "manual" if x["why"] == "manual" else "running"}


def game_why(it):
    """WHEN A NEW COPY OF A GAME ITEM STARTS THAT IS AT WORK AND CANNOT BE STOPPED: "game-item" - with the next start of its
    game, which it ends with - or "resident" - when the console starts again: the catalogue's `game.resident` says that
    it goes on when the game is closed, so the game's next start finds the old copy (the page's phbRunAgain)."""
    g = (it or {}).get("game")
    return "resident" if isinstance(g, dict) and g.get("resident") is True else "game-item"


def pending_why(explicit, autoload=False):
    """Why a running payload still runs the old copy (CONTRACT A7.2), from the explicit decision.

    "restart" when a Restart press would switch it now; "game-running" / "transfer-running" when
    that press would wait for the game or the transfer; "restart-console" for a PS4 or OmniPad,
    which only a console restart switches; and for a HEN, the loader, Payload Manager or a helper,
    "next-boot" when Payload Manager's autoload starts it, else "restart-console". A program that
    updates itself (4.0.0, CONTRACT D6) switches at its own next start whatever the autoload list
    holds: "next-boot"; an installer that ran once left nothing running to switch: "". The same
    table is shared/pms_keep.h's pms_pending_why and the page's.
    """
    a = str((explicit or {}).get("action") or "")
    w = str((explicit or {}).get("why") or "")
    if a in ("restart", "restart-ours"):
        return "restart"
    if w in ("game-running", "transfer-running"):
        return w
    if w in ("ps4-cannot-stop", "manual"):
        return "restart-console"
    if w == "self-update":
        return "next-boot"
    if w in ("never", "jailbreak-layer", "helper"):
        return "next-boot" if autoload else "restart-console"
    return ""


def next_for_why(why):
    """The Queue row's `next` for a pending.why (CONTRACT D1): the two waits get their own words."""
    return {"game-running": "after-game", "transfer-running": "after-transfer"}.get(why or "",
                                                                                  why or "")


# THE WORDS D1 HAS FOR WHAT IS LEFT TO DO - the page has a sentence for each of these and for
# nothing else, so a reason ("no-process") handed over as `next` drew no sentence at all.
D1_NEXT = ("restart", "restart-console", "next-boot", "after-game", "after-transfer",
           "console-off", "send-again", "start-helper", "confirm")
# A RESTART THAT FAILED FOR A PASSING REASON is worth pressing again; one whose own sentence says
# what to do ("start it from its tile", "send it again") needs no second word beside it.
_RESTART_AGAIN = ("busy", "no-thread", "no-memory", "stage-only")


def restart_next(why, autoload=False):
    """D1's `next` for a restart that was not done, from its reason - one of D1_NEXT, or "".

    The two waits say wait; a passing failure says restart it; a PS4, OmniPad, or a copy that would
    not stop switches when the console restarts; a HEN, a loader or a helper at the next boot when
    Payload Manager autoloads it, else when the console restarts; a program that updates itself at
    the next boot. Everything else - no process to stop, no copy to start, it did not come back, an
    installer that ran once - is said by its own sentence, and needs no `next`."""
    w = str(why or "")
    if w in ("game-running", "transfer-running"):
        return next_for_why(w)
    if w in _RESTART_AGAIN:
        return "restart"
    if w in ("ps4-cannot-stop", "manual", "did-not-stop"):
        return "restart-console"
    if w == "self-update":
        return "next-boot"
    if w in ("never", "jailbreak-layer", "helper"):
        return "next-boot" if autoload else "restart-console"
    return ""


def run_stem(item):
    """The name a RUNNING payload is known by: the catalogue's `proc` when it gives one (Payload
    Manager reports the name a payload was built as), else the file's stem - an offer's asset stem
    while it has no file. The page's phbRunStem is the same rule."""
    it = item or {}
    if it.get("proc"):
        return proc_stem(str(it["proc"]))
    return item_stem(it)


# HOW MANY STEMS ONE ?stems= MAY NAME, AND HOW LONG IT MAY BE (4.0.0, CONTRACT E7.1). Sixteen was the
# whole PS5 catalogue in 3.99.5; it is twenty-six stems now. The console holds 48 (server.c
# `stems[48]`) and refuses a request target of 1024 bytes or more, so the query stops at 800 bytes
# as well. The page's phbLiveQuery and the console carry the same two numbers.
LIVE_STEMS_MAX = 48
LIVE_STEMS_BYTES = 800


def live_query(items, plat):
    """PS5 ?stems= (CONTRACT A7.0): which payloads the console is asked about.

    A console can only call a payload stopped when it was asked about it; one it was not asked about
    is unknown. The platform's payload rows that are not placed files, not ours and not helpers, in
    catalogue order; then its helpers - rows marked helper_for, and the .elf extras of its homebrew
    rows (the extra's `proc`, else its `stem`, else its asset) - SORTED, because one lane may carry a
    helper as a row and the other only as an extra; de-duplicated, comma-joined. The query is the
    LONGEST PREFIX of that list that holds at most LIVE_STEMS_MAX stems in at most LIVE_STEMS_BYTES
    bytes: nothing after the first stem that does not fit is asked, so every lane leaves out the same
    ones whatever their lengths. The page's phbLiveQuery gives the same string, and
    tools/test_console_facts.py holds them equal on the rows each lane really has.
    """
    want = str(plat or "").upper()
    seen, out, helpers = set(), [], []

    def put(lst, s):
        if s and s not in seen:
            seen.add(s)
            lst.append(s)

    for it in items or []:
        if not it or str(it.get("platform") or "").upper() != want:
            continue
        if (it.get("kind") != "payload" or it.get("helper_for") or it.get("ours")
                or it.get("place") or str(it.get("shape") or "") == "file"):
            continue
        put(out, run_stem(it))
    for it in items or []:
        if not it or str(it.get("platform") or "").upper() != want:
            continue
        if it.get("helper_for"):
            put(helpers, run_stem(it))
            continue
        if it.get("kind") != "homebrew":
            continue
        for x in it.get("extras") or []:
            if not isinstance(x, dict) or x.get("place") or str(x.get("ext") or "").lower() != ".elf":
                continue
            put(helpers, proc_stem(str(x["proc"])) if x.get("proc")
                else proc_stem(str(x.get("stem") or x.get("asset") or "") + ".elf"))
    helpers.sort()
    picked, used = [], 0
    for s in (out + helpers)[:LIVE_STEMS_MAX]:
        used += len(s.encode("utf-8", "replace")) + (1 if picked else 0)
        if used > LIVE_STEMS_BYTES:
            break
        picked.append(s)
    return ",".join(picked)


# A 3.99.5 PS5 READS ONLY THE FIRST SIXTEEN STEMS OF A QUESTION (its `stems[16]`) and says nothing about
# the rest, so a payload asked about as the twentieth read "there is no way to tell" - on a console
# that can tell.
LIVE_STEMS_3995 = 16


def live_query_rest(stems, cst):
    """What a console older than 4.0.0 has still to be asked of live_query()'s `stems`: further ?stems=
    questions of at most sixteen each, for the ones after the sixteenth that its answer does not name
    in `live_asked`. [] for a console that reports `caps` (it reads all forty-eight), for one that
    lists nothing it was asked about, and when the question fitted."""
    asked = (cst or {}).get("live_asked")
    if asked is None or (cst or {}).get("caps"):
        return []
    left = [s for s in str(stems or "").split(",")[LIVE_STEMS_3995:] if s and s not in asked]
    return [",".join(left[i:i + LIVE_STEMS_3995]) for i in range(0, len(left), LIVE_STEMS_3995)]


def live_merge(cst, more):
    """`cst` with what the answer to a further question says is running: live, live_x and live_asked, in
    the parsed sets and in the document that is kept as the console's last good answer. Everything else
    is the first answer's. A new dictionary - the parse itself may be console_state()'s memo."""
    if not more:
        return cst
    out = dict(cst)
    for k in ("live", "live_asked"):
        if more.get(k) is not None:
            out[k] = set(cst.get(k) or ()) | set(more[k])
    out["live_x"] = dict(more.get("live_x") or {}, **(cst.get("live_x") or {}))
    d1, d2 = cst.get("_doc"), more.get("_doc")
    if isinstance(d1, dict) and isinstance(d2, dict):
        st, s2 = dict(d1.get("state") or {}), d2.get("state") or {}
        for k in ("live", "live_x", "live_asked"):
            st[k] = list(st.get(k) or []) + [e for e in (s2.get(k) or []) if e not in (st.get(k) or [])]
        out["_doc"] = dict(d1, state=st)
    return out


def live_ports_query(items):
    """PS4 ?ports= (CONTRACT A7.0): the TCP ports of the PS4's payload rows, never 9090 and never
    GoldHEN's own (P4_GOLDHEN_PORTS), de-duplicated, at most sixteen, in catalogue order. The
    page's phbLivePortsQuery gives the same string.

    ONLY PORTS A TCP CONNECT CAN ANSWER FOR. nanodns serves DNS over UDP (its row says probe:"udp"),
    so asking the console to connect to 53 cost a connect on every poll and proved nothing - the
    console already reports nanodns as a bundle stem. And ours is never asked about: a console that
    answered at all is running it (A7.1), so its 8710 would only be a connect to itself.
    """
    out = []
    for it in items or []:
        if not it or it.get("kind") != "payload" or str(it.get("platform") or "").upper() != "PS4":
            continue
        if it.get("ours") or str(it.get("probe") or "").strip().lower() == "udp":
            continue
        try:
            p = int(it.get("port") or 0)
        except (TypeError, ValueError):
            continue
        if p <= 0 or p == 9090 or p in P4_GOLDHEN_PORTS:
            continue
        if p not in out and len(out) < 16:
            out.append(p)
    return ",".join(str(p) for p in out)


def helper_stems(item):
    """[(stem, proc)] for the helper ELFs an app's `extras` name, in the catalogue's order.

    A helper extra lands under its own `stem` when the catalogue gives one (XPSemu's is published
    as the generic "helper.elf", which another project may ship too), else under the stem of its
    asset name - the same name the page's console lane gives it. `proc` is the name Payload
    Manager reports for it when that differs (CONTRACT F2).
    """
    out = []
    for x in ((item or {}).get("extras") or []):
        if not isinstance(x, dict) or x.get("place"):
            continue
        if str(x.get("ext") or "").lower() != ".elf":
            continue
        st = proc_stem(str(x.get("stem") or "") + ".elf") if x.get("stem") else \
            proc_stem(str(x.get("asset") or "") + ".elf")
        if st and st not in [a for a, _b in out]:
            out.append((st, str(x.get("proc") or "")))
    return out


def tcp_port(item):
    """The port a TCP connect can ask about this payload, else 0: one whose row says probe "udp" (nanodns,
    ps5debug-NG) is proven by the console alone, which looks whether the port is taken. A connect to it
    from here proves nothing, and to a debugger it is a client that left."""
    it = item or {}
    return 0 if str(it.get("probe") or "").strip().lower() == "udp" else _int(it.get("port"))


def port_open(ip, port, timeout=0.9):
    if not ip or not port:
        return False
    s = socket.socket()
    s.settimeout(timeout)
    try:
        s.connect((ip, int(port)))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass


# THE PORTS THAT ARE ASKED WITH ONE HTTP READ, never a connect closed again (4.0.0, CONTRACT E1
# `probe: "http"`, E7.7): Kraken Mount's page. tools/test_payloads.py holds this to the catalogue.
HTTP_PROBE_PORTS = (8097,)
_http_seen = {}                     # (ip, port) -> (when, answered): an answer stands for 30 seconds
HTTP_PROBE_S = 30.0


def http_alive(ip, port, timeout=1.0):
    """Does something answer ONE `GET /` on this port with an HTTP status line, within a second?

    A connect that is closed without a word is what a port scan looks like, and to a small server it is
    a request that never came. This asks the question the port is for and reads the first line."""
    if not ip or not port:
        return False
    key, now = (str(ip), int(port)), time.time()
    hit = _http_seen.get(key)
    if hit and now - hit[0] < HTTP_PROBE_S:
        return hit[1]
    s, alive = socket.socket(), False
    s.settimeout(timeout)
    try:
        s.connect(key)
        s.sendall(("GET / HTTP/1.0\r\nHost: %s\r\n\r\n" % ip).encode("ascii", "replace"))
        alive = s.recv(64).startswith(b"HTTP/")
    except Exception:
        alive = False
    finally:
        try:
            s.close()
        except Exception:
            pass
    if len(_http_seen) > 64:
        _http_seen.clear()
    _http_seen[key] = (now, alive)
    return alive


def live_ports(ip, ports, timeout=0.9):
    """Probe several ports at once and return the set that answered.

    Threads because the panel asks about up to eight payloads and a console's accept loop should be
    touched briefly, once, rather than eight times in series while somebody watches a spinner.

    :9090 IS NOT PROBEABLE and is never in `ports` - see the module header.
    """
    # 9090 IS DROPPED HERE TOO, whatever the caller passed: a catalogue entry is hand-written, and
    # one typo there must not be able to stop the PS4's loader listening.
    ports = sorted({int(p) for p in ports if p and int(p) != 9090})
    if not ip or not ports:
        return set()
    out, lock = set(), threading.Lock()

    def one(p):
        if http_alive(ip, p) if p in HTTP_PROBE_PORTS else port_open(ip, p, timeout):
            with lock:
                out.add(p)

    ts = [threading.Thread(target=one, args=(p,), daemon=True) for p in ports]
    for t in ts:
        t.start()
    for t in ts:
        t.join(timeout + 0.4)
    return out


# --------------------------------------------------------------------------- #
# sending a payload                                                             #
# --------------------------------------------------------------------------- #
def ps5_payload_dest(item):
    """Where a payload has to live for Payload Manager to actually run THAT copy (before 0.6.0)."""
    fname = item.get("file_as") or item.get("file") or os.path.basename(item.get("path") or "")
    stem = re.sub(r"\.elf$", "", fname, flags=re.I) or "payload"
    return "%s/%s/%s" % (PLDMGR_DIR, stem, fname)


PLDMGR_LOCAL = PLDMGR_DIR + "/local"


def pm_slot_dest(listing, fname):
    """Payload Manager 0.6.0's slot for a payload: (path to write, new slot dir or "").

    0.6.0 KEEPS EVERY PAYLOAD IN A SLOT - /data/pldmgr/payloads/local/<slot>/<file> with a
    meta.json beside it - and moved every existing folder into one when it was installed, so the
    folder this app used to write to is read by nothing and the owner's list and autoload went on
    naming the previous build. The slot is found by what the payload IS (the same stem rule the
    console uses) and written under the slot's OWN filename, so its name and its place in the
    autoload list stay the owner's. A payload with no slot yet gets one named after it, and the
    caller writes its meta.json (pm_slot_meta).
    """
    want = proc_stem(fname)
    for it in (listing or {}).get("items") or []:
        pth = str((it or {}).get("path") or "")
        if not pth.startswith(PLDMGR_LOCAL + "/"):
            continue
        name = str((it or {}).get("filename") or pth.rsplit("/", 1)[-1])
        if want and proc_stem(name) == want:
            return pth, ""
    slug = re.sub(r"[^a-z0-9_-]", "-", (re.sub(r"\.elf$", "", fname, flags=re.I) or "payload").lower())
    d = "%s/%s" % (PLDMGR_LOCAL, slug)
    return "%s/%s" % (d, fname), d


# WHAT IS SAID OF PAYLOAD MANAGER'S OWN COPY (4.0.0, CONTRACT D4). It starts from its own self-update
# folder, refuses /loadpayload of itself and never reads the slot 3.99.x wrote - so this PC neither
# writes that slot nor asks it to load itself. A console whose shop can place it says so (caps).
PLDMGR_NOT_RUN = ("Payload Manager is not started from here - an Update puts the new copy where it "
                  "updates itself from, and it switches to it at its next start.")
NEED_SHOP_FOR_PLDMGR = ("Update PKG MUTANT SHOP on the PS5 first - the one there cannot place Payload "
                        "Manager.")


def is_pldmgr(item):
    """Is this catalogue row Payload Manager itself? By its stem, and only for a row (a bare file name
    with nothing else is a question about a slot's shape, not about this payload)."""
    it = item or {}
    return (bool(it.get("platform") or it.get("kind") or it.get("on_update"))
            and str(it.get("platform") or "").upper() != "PS4" and item_stem(it) == "pldmgr")


def console_fw(cst):
    """The firmware a console said it is on in THIS answer ("14.42"), or "" (4.0.2).

    "" when the answer is not a fresh one - a console that did not answer and is described by its last good
    answer (answered False) may have been updated since, and a firmware remembered from an earlier boot is
    exactly the one that is wrong after an update - and when the console did not say (a shop older than
    4.0.2). Every firmware verdict on the PC reads the console's firmware through here; fw_verdict and
    fw_variant turn "" into "unknown".
    """
    if not isinstance(cst, dict) or cst.get("answered", True) is False:
        return ""
    v = cst.get("fw")
    return fw_str(fw_parse(v)) if isinstance(v, str) else ""


def console_cap(cst, name):
    """Can this console's shop do `name` (caps of GET /api/payloads: pldmgr_self, pldmgr_handover,
    handover, run_once, defer, project, own_copy)? False for a console that does not say - 3.99.5 and older, and
    every PS4 - so a lane asks for nothing that console has no route for (CONTRACT D4.3)."""
    return _int(((cst or {}).get("caps") or {}).get(name)) == 1


def ps5_payload_dest_for(bridge, item):
    """(path to write, new slot dir or "") on THIS console's Payload Manager, whichever version.

    ("", "") FOR PAYLOAD MANAGER ITSELF (4.0.0, CONTRACT D4.1): its slot is a copy nothing starts, and
    its self-update folder is written by the console's own shop only (console_apply)."""
    if is_pldmgr(item):
        return "", ""
    fname = item.get("file_as") or item.get("file") or os.path.basename(item.get("path") or "")
    pm = getattr(bridge, "pldmgr", None) if bridge is not None else None
    if callable(pm):
        pm = pm()
    try:
        if pm is not None and pm.layout() == 2:
            return pm_slot_dest(pm.listing(), fname)
    except Exception:
        pass
    return ps5_payload_dest(item), ""


def pm_slot_meta(bridge, slot_dir, fname, say=None):
    """A new 0.6.0 slot's meta.json, in the shape Payload Manager writes for its own uploads."""
    side = slot_dir + "/meta.json"
    try:
        if console_file_size(bridge, side) is not None:
            return                                              # theirs; never rewritten
    except Exception:
        return
    body = json.dumps({"schema": 2, "kind": "local", "filename": fname,
                       "installed_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                       "origin": "web_upload", "origin_detail": ""}, indent=2).encode("utf-8")
    try:
        if bridge.fs_write(side, body, size=len(body), timeout=30) and say:
            say("[payloads] made Payload Manager slot %s" % slot_dir)
    except Exception:
        pass


class bridge_ip_shim(object):
    """console_load() wants something with an .ip; send_ps4 is handed the address itself."""
    def __init__(self, ip):
        self.ip = ip


def console_payload_sizes(ip, timeout=6.0):
    """{stem: size} for the payloads a console holds in PB_DIR, or None if it could not say.

    PB_DIR is the folder /api/payloads/load runs from, so this is the only set of sizes worth
    comparing against before deciding a send can be skipped. By stem, because the console carries
    each payload under the stable catalogue id while this PC has whatever the owner's file is
    called.
    """
    if not ip:
        return None
    try:
        with urllib.request.urlopen("http://%s:8710/api/payloads" % ip, timeout=timeout) as r:
            j = json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None
    have = ((j.get("state") or {}).get("have"))
    if have is None:
        return None
    out = {}
    for e in have:
        try:
            out[proc_stem(e.get("n"))] = int(e.get("s") or 0)
        except Exception:
            continue
    return out


def console_copy_is_current(bridge, cfg, item, src=None):
    """Does the copy the console would RUN match the one on this PC?

    AFTER AN UPDATE IT DOES NOT, AND THAT IS THE WHOLE POINT. Both ELFs write the payloads they
    carry to PB_DIR at boot, so "start the console's own copy" is normally free and correct - but
    the moment the update button replaces a file here, the console is still holding the previous
    build, and starting it would silently run the old version while the panel showed the new number.

    IT HAS TO BE THE COPY THAT WOULD ACTUALLY RUN. Comparing against the file we last uploaded to
    Payload Manager's folder answers a different question: /api/payloads/load resolves by stem
    against PB_DIR, so PB_DIR is what decides. Getting that wrong meant the first press sent the new
    bytes and the second happily started the old ones.

    Unknown - the console could not be asked, or this PC has no copy to compare - counts as current:
    refusing to start something on a doubt is worse than starting the copy that is there.
    `src` is this PC's copy when it is not the folder's own (ours_source, for our own ELF).
    """
    src = src or local_path(cfg, item)
    if not src:
        return True
    try:
        want = os.path.getsize(src)
    except OSError:
        return True
    st = console_state(getattr(bridge, "ip", ""))
    sizes = (st or {}).get("have")
    if sizes is None:
        return True
    stem = item_stem(item) or proc_stem(os.path.basename(src))
    got = sizes.get(stem)
    if got is None:
        return False          # the console does not carry it at all - send it
    # THE CONSOLE'S OWN SHA DECIDES WHEN IT REPORTS ONE (3.99.5, CONTRACT F2). A 3.99.5 console
    # names every file it holds by its sha256 (have_x, CONTRACT E5), which settles the question the
    # length could only guess at - for a same_size project and for our own build alike, whose
    # releases share one length. "" means it has not hashed that file yet: the length rule stands.
    csha = str((((st or {}).get("have_x") or {}).get(stem) or {}).get("sha") or "").lower()
    if csha:
        try:
            return csha == sha256_cached(src)
        except OSError:
            return True       # this PC's copy cannot be read: the doubt rule above
    if not size_can_vouch(item):
        return False          # our own build: same length, different bytes - see size_can_vouch
    return got == want


def size_can_vouch(item):
    """Is "same number of bytes" good enough to call a console's copy current?

    NOT FOR OUR OWN ARTIFACTS, AND THE NUMBERS SAY SO. A build of this app differs from the last
    one by a version string of identical width, so the length does not move:

        PKG-MUTANT-SHOP-PS4.elf   3.89.0 / 3.89.1 / 3.90.0   all 9,522,528 bytes
        PKG-MUTANT-SHOP.elf       3.89.0 and 3.90.0          both 45,367,592 bytes

    Three releases, one length. Every size shortcut in this module therefore reports our freshly
    updated payload as already on the console and skips the send - and console_copy_is_current()
    then says the console's own copy is current, so the Run shortcut starts the OLD build. The
    docstring there says that check exists precisely to stop "starting it would silently run the
    old version while the panel showed the new number"; for the one payload we actually publish,
    it could not do that job.

    Somebody else's payload is a different matter: those carry their version in the FILENAME, so a
    new release is a new name and a different length, and skipping a 34 MB upload that is already
    there is worth having. This narrows the shortcut rather than removing it.

    ...AND NOT FOR A PROJECT WHOSE RELEASES SHARE A LENGTH (`same_size`, 3.99.5). ShadowMountPlus
    1.7beta6-fix1 and -fix2 are both 2,517,224 bytes; VCFG has published six releases in a day at
    6,619,136 bytes each, XCloud4 every public release at 12,713,984. For those a length proves
    nothing, so the sha256 decides or nothing does.
    """
    it = item or {}
    return not (it.get("ours") or it.get("same_size"))


class LoadRefusal(dict):
    """A console that did not start a payload: FALSE, and its own answer.

    `if console_load(...)` reads as it always did, and the caller that wants to say why has the
    refusal's body - error ("unknown-raw-payload", "elf_not_payload", "elf_wrong_arch", "conflict",
    "pldmgr-self", ...), why, detail, other - and `status`, the HTTP status (0: it did not answer, and
    the body is empty). Never `(r or {}).get(...)`: it is false, so that reads the empty one."""

    def __init__(self, body=None, status=0):
        dict.__init__(self, body if isinstance(body, dict) else {})
        self.status = _int(status)

    def __bool__(self):
        return False


class LoadAnswer(dict):
    """A console that started a payload, or says why it had to start none: TRUE, and its own answer -
    `already_running`, `version` and `why` (which copy it started), `message`."""

    def __bool__(self):
        return True


def console_load(bridge, item, timeout=60, cst=None, again=0):
    """Ask the console to start a payload out of the copy ITS OWN ELF carries.

    Both ELFs write the bundled payloads to /data/pkg-mutant-shop/payloads at boot, so on any
    console running 3.84.0 or newer this is both faster than uploading two megabytes again and the
    only thing that works from a PC that has never had the user's folder. A LoadAnswer only when
    the console says it started it; anything else falls back to the upload path, so an older payload
    on the console behaves exactly as it did before this existed.

    ANYTHING ELSE IS A LoadRefusal (4.0.0): false to every caller that only asks, and the console's
    own body to the one that words it. A bare False threw away "this raw payload is not one I know"
    and the panel said "The console did not start X" instead.

    The copy is asked for by the name it lands under there (`file_as` when the entry has one).

    A CONSOLE THAT STARTS WHAT ONLY PAYLOAD MANAGER HOLDS DOES IT FOR A MARKED POST ALONE (`cst`, its answer:
    caps.load_slot), so that is how it is asked. `again` is that request's word for a payload that takes its own running
    copy's place (SELF_REPLACING); the console reads it for nothing else, and an older one not at all.
    """
    it = item or {}
    fname = it.get("file_as") or it.get("file") or ""
    ip = getattr(bridge, "ip", "")
    if not (ip and fname):
        return LoadRefusal()
    marked = console_cap(cst, "load_slot")
    kw = {"post": True} if marked else {}
    code, j = console_json(ip, "/api/payloads/load?name=%s%s" % (urllib.parse.quote(str(fname)),
                                                                 "&again=1" if again and marked else ""),
                           timeout=timeout, **kw)
    if isinstance(j, dict) and j.get("ok"):
        return LoadAnswer(j)
    return LoadRefusal(j, code)


def send_ps5(bridge, cfg, item, log=None, src=None, cst=None):
    """Upload a payload to the PS5 and ask Payload Manager to run it.

    Returns (ok, sentence). The sentence is what the owner reads, so it says what happened rather
    than what was attempted. `src` is the file to send when it is not the folder's own copy (ours_source,
    for our own ELF).

    THE CONSOLE'S FIRMWARE FIRST (4.0.2, fw_send_check): a build made for another firmware is refused before
    anything is uploaded or loaded, an entry with a build for each firmware sends the one made for this console's
    (Kstuff-NG's kstuff-14xx.elf on 14.42) - and nothing of one at all while that firmware is not known. `cst` is
    the console's answer when the caller has it; it is read here only for an entry the rule speaks of.
    """
    say = log or (lambda m: None)
    if is_pldmgr(item):
        return False, PLDMGR_NOT_RUN              # it refuses to load itself (CONTRACT D4.5)
    given = bool(src)
    src = src or local_path(cfg, item)
    src, fw_no, cst = fw_send_check(cfg, item, src, cst, getattr(bridge, "ip", ""), given=given)
    if fw_no:
        say("[payloads] %s not sent: %s" % (item.get("title") or item.get("id"), fw_no))
        return False, fw_no
    if not src:
        # NOT ON THIS PC IS NOT THE END OF IT. The console carries this payload too, so ask it to
        # start its own copy rather than refusing - which is what makes the panel work from a PC
        # that has never had the owner's folder.
        r = console_load(bridge, item)
        if r:
            return True, "Started %s from the console's own copy." % (item.get("title") or item.get("id"))
        # ...AND A CONSOLE THAT WILL NOT START ITS OWN COPY FOR ITS FIRMWARE SAYS WHY (4.0.2), in its words.
        fs = fw_load_said(r, item, "PS5")
        if fs:
            return False, fs["msg"]
        return False, "That file is not on this PC, and the console does not carry it either."
    why = elf_refusal(item, src)
    if why:
        say("[payloads] %s not sent: %s" % (src, why))
        return False, why
    dest, new_slot = ps5_payload_dest_for(bridge, item)
    size = os.path.getsize(src)
    sent = False
    if size_can_vouch(item) and console_file_size(bridge, dest) == size:
        say("[payloads] %s is already on the console - not sending it again" % dest)
    else:
        sent = True
        try:
            with io.open(src, "rb") as f:
                ok = bridge.fs_write(dest, f, size=size, timeout=600)
        except Exception as e:
            return False, "The console did not take the file (%s)." % e.__class__.__name__
        if not ok:
            return False, refusal_text(ok) or "The console did not take the file."
        say("[payloads] uploaded %s (%d bytes)" % (dest, size))
        # ...AND INTO THE CONSOLE'S OWN FOLDER, under the name it carries this payload as. PB_DIR is
        # what /api/payloads/load runs from and what console_copy_is_current() compares against, so
        # without this the console keeps answering with the build its ELF shipped and every press
        # would send the same bytes again for ever. It is overwritten from the ELF at the next boot,
        # which is correct: the embedded copy is only refreshed by a rebuild, and
        # sync_payload_bins --check is what makes sure that build happens.
        # (The row's name, not the file's: the console starts x.elf, and "x (1).elf" beside it is a copy
        # of the same payload that nothing there ever starts.)
        mirror = "%s/%s" % (CONSOLE_PAYLOAD_DIR,
                            (item_stem(item) or proc_stem(plain_name(os.path.basename(src)))) + ".elf")
        try:
            with io.open(src, "rb") as f:
                if bridge.fs_write(mirror, f, size=size, timeout=600):
                    say("[payloads] refreshed the console's own copy at %s" % mirror)
        except Exception:
            pass          # best effort: the load below uses the path we already wrote
        # OUR OWN ELF GETS PAYLOAD MANAGER'S METADATA TOO. `dest` above is already
        # /data/pldmgr/payloads/PKG-MUTANT-SHOP/PKG-MUTANT-SHOP.elf for our build, so the bytes
        # have landed in the right folder since this lane was written - but a console that has
        # never had the payload has no <file>.json beside it, and that is what Payload Manager's
        # own upload writes and what makes the folder appear in its list.
        if new_slot:
            pm_slot_meta(bridge, new_slot, os.path.basename(dest), say)
        elif manager_dest(item) and not dest.startswith(PLDMGR_LOCAL + "/"):
            _pldmgr_sidecar(bridge, dest, item, say)

    # A PROPERTY, NOT A METHOD. Ps5Bridge.pldmgr is @property and calling it raised
    # "'PayloadManager' object is not callable" AFTER the upload had already succeeded - the file
    # landed and the press still reported failure. getattr keeps working if it ever becomes a
    # method again.
    pm = bridge.pldmgr
    if callable(pm):
        pm = pm()
    if not pm:
        return False, "Payload Manager is not answering, so nothing can be started."
    if not pm.load(dest):
        return False, "Payload Manager did not take it."
    # SAY WHICH OF THE TWO THINGS HAPPENED. "Sent" when nothing was sent is a small lie that makes
    # the owner think a copy went over the network every time they press Run.
    title = item.get("title") or item.get("id")
    return True, (("Sent %s to the PS5." % title) if sent
                  else ("Started %s on the PS5 - it was already there." % title))


# A RAW PS4 PAYLOAD IS SMALL (4.0.0, CONTRACT E5): under 8 MiB, the rule the phone's place and
# server_ps4.c (P4_RAW_BIN_MAX) keep. A bigger .bin that is no ELF is a disc image somebody named .bin.
RAW_BIN_MAX = 8 << 20


def is_elf(path):
    """Does this file begin with the ELF magic? False when it cannot be read."""
    try:
        with io.open(path, "rb") as f:
            return f.read(4) == b"\x7fELF"
    except (OSError, TypeError):
        return False


def raw_bin_refusal(item, path, body=None):
    """WHY A RAW .bin IS NOT HANDED TO A PS4, as a sentence - "" when it may go (CONTRACT E5).

    GoldHEN's loader runs whatever it is given and arbitrary bytes there take the console down, so a
    .bin that is no ELF goes only when the scan recognised it (`runnable`: exactly one catalogue
    marker names it), it is under RAW_BIN_MAX, and the entry's marker is in the very bytes about to
    be sent. A file of any other name, and ELF bytes under a .bin name, are not this rule's business.
    The PS4's own rule (p4_raw_bin_known) is the second side."""
    if not str(path or "").lower().endswith(".bin"):
        return ""
    it = item or {}
    no = ("%s was not recognised - this app does not run unknown raw payloads."
          % (it.get("title") or it.get("file") or "That file"))
    try:
        if body is None:
            if os.path.getsize(path) >= RAW_BIN_MAX:
                return "" if is_elf(path) else no
            with io.open(path, "rb") as f:
                body = f.read()
    except OSError:
        return "That file could not be read."
    if body[:4] == b"\x7fELF":
        return ""
    mark = str(it.get("marker") or "").encode("utf-8", "replace")
    if it.get("runnable") is not True or not mark or len(body) >= RAW_BIN_MAX or mark not in body:
        return no
    return ""


def elf_refusal(item, path, body=None):
    """WHY AN ELF PAYLOAD IS NOT HANDED TO A CONSOLE, as a sentence - "" when it may go (4.0.0, CONTRACT B4).

    The file is asked, not the row: elf_fault() on the very bytes about to be sent, for an .elf and for ELF
    bytes under a .bin name (a raw .bin is raw_bin_refusal's). While the console's shop answers its own
    gate refuses the same; GoldHEN's loader alone does not, and runs whatever it is handed. A row the scan
    says is the other console's build (_mark_other_console) goes nowhere either, and neither does a build
    of ours whose bytes are the other console's (ours_console)."""
    it = item or {}
    why, theirs = str(it.get("why_not") or ""), ""
    if it.get("runnable") is False and why.startswith("phb_add_ps"):
        theirs = why[8:11].upper()
    elif it.get("ours") and it.get("platform"):
        theirs = ours_console(path, body)
        theirs = "" if theirs == str(it["platform"]).upper() else theirs
    if theirs:
        return "This is a %s payload - a %s cannot run it." % (theirs, "PS5" if theirs == "PS4" else "PS4")
    try:
        if not str(path or "").lower().endswith(".elf") and not (
                body[:4] == b"\x7fELF" if body is not None else is_elf(path)):
            return ""
        fault = elf_fault(path, body)
    except OSError:
        return "That file could not be read."
    return ELF_FAULTS[fault][1] if fault else ""


# --------------------------------------------------------------------------- #
# the console's firmware on this PC's own lanes (4.0.2)                        #
# --------------------------------------------------------------------------- #
# THE PAGE'S FOUR SENTENCES, word for word as server.py's SENTENCE_EN has them (tools/test_pl_deliver.py holds
# the two tables equal), so a lane here says a refusal in the words every other lane uses.
FW_SENTENCES = {
    "phb_fw_other": "{name} is made for firmware {range} - this {console} is on {fw}",
    "phb_fw_unknown": "{name} waits until this {console} says which firmware it is on - start PKG MUTANT SHOP on it first",
    "phb_fw_none": "There is no {name} for firmware {fw} yet",
    "phb_fw_moved": "{console} is on firmware {fw} now - {name} there is the build for {range}",
}
# ...and the word a row, a step or an owed entry is told each one by.
FW_WHY = {"phb_fw_other": "fw-other", "phb_fw_unknown": "fw-unknown", "phb_fw_none": "fw-none",
          "phb_fw_moved": "fw-moved"}
# WHAT A 4.0.2 CONSOLE ANSWERS when it will not start its own copy for its firmware (its /api/payloads/load): any of
# these words as its `error` (or `why`), with its own sentence or its key, or the range and firmware it judged by.
FW_LOAD_ERRORS = ("other-firmware", "fw-other", "fw-none", "fw-unknown", "unknown-firmware")
# 13.60 AND BELOW ARE WHAT THEY WERE IN 4.0.1: on a console at or below this firmware nothing 4.0.1 offered, sent or
# ran is refused - not below a range's low end either (PS5 Linux loader's 10.00-13.60 on 9.60 goes, as it went) - and
# an entry with a build for each firmware takes the build 4.0.1 takes (its default one). The one thing refused there
# is a build made for newer firmware only (kstuff-14xx.elf), which 4.0.1 never knew of. The page (phbFw401) and the
# console (pl_fw_refuses) hold the same line.
FW_401 = 1360
# WHERE THE OLDER SHOP'S FIRMWARE IS FOLDED INTO A CONSOLE'S ANSWER: (ip, cst) -> None, filling cst["fw"] from that
# console's own /api/health read in its current boot (server.py sets it to fold_health_fw - Handler._pl_cst folds every
# answer it makes the same way). None: nothing to fold (this module alone, a tool).
CST_FOLD = None


def fw_refuses(rng, fw):
    """Is a build made for `rng` refused on firmware `fw` (4.0.2)? True when the range is known and leaves that
    firmware out - but at 13.60 and below only when every span of it is above 13.60 (FW_401). False when either is
    not known: that is fw_refusal's question, not this one's."""
    n = fw_num(fw)
    if n is None or fw_in(rng, n) is not False:
        return False
    return n > FW_401 or all(lo > FW_401 for lo, _hi in (_fw_spans(rng) or [(0, 0)]))


def fw_takes(item, fw, platform=None):
    """THE BUILD A CONSOLE ON FIRMWARE `fw` TAKES of an entry with `variants` (4.0.2): fw_variant's, but at 13.60 and
    below always the default one - the build 4.0.1 takes (FW_401). None: no build for it, or no variants; "unknown":
    the firmware is not known."""
    v = fw_variant(item, fw, platform)
    n = fw_num(fw)
    if v == "unknown" or n is None or n > FW_401 or not _fw_variants(item):
        return v
    return next((x for x in _fw_variants(item) if x.get("default") is True), v)


def fw_said(key, **args):
    """One of FW_SENTENCES as a refusal: {"why", "say", "args", "msg"} - the page's key, its placeholders, and the
    English with them filled in."""
    msg, out = FW_SENTENCES.get(key, ""), {}
    for k, v in args.items():
        out[k] = str(v if v is not None else "")
        msg = msg.replace("{%s}" % k, out[k])
    return {"why": FW_WHY.get(key, "fw-other"), "say": key, "args": out, "msg": msg}


def _fw_read(r):
    return r if _fw_spans(r) is not None else None


def _fw_name_of(row, kv):
    """The name the project published a PC copy's bytes under: known-versions' asset when the record is that
    project's, else the file's own name - the name _builds identifies a variant by."""
    name = os.path.basename(str((row or {}).get("path") or (row or {}).get("file") or ""))
    rec = (kv or {}).get(str((row or {}).get("sha256") or "").lower()) or {}
    if rec.get("asset") and _s(rec.get("from")).strip().lower() == _s((row or {}).get("repo")).strip().lower():
        name = str(rec["asset"])
    return name


def fw_refusal(item, cst, platform=None, path=None, sha=None, version=None, asset=None, auto=False, kv=None,
               name="", build=True):
    """WHY THIS BUILD DOES NOT GO TO, OR START ON, THAT CONSOLE BY ITS FIRMWARE - fw_said()'s refusal, or None when
    it may (4.0.2). Asked beside elf_refusal, before anything is uploaded, staged or started.

    The console's firmware is console_fw(cst): what that console said in THIS answer (or in its own /api/health in
    this boot, for a shop older than 4.0.2 - Handler._pl_cst folds that in), never a number remembered from another
    boot. The build is the file at `path` (its sha256 and name; or `sha`, `asset`, `version`), judged by
    fw_range_for; `build` False judges no file at all - the console's own copy - by the entry alone.

      firmware known     a build whose range is known and leaves that firmware out: phb_fw_other; an entry with a
                         build for each firmware and none for this one: phb_fw_none. A copy of such an entry that
                         nothing names is its default build (as _builds and 4.0.1's pick take it). AT 13.60 AND BELOW
                         (FW_401, fw_refuses) only a build made for newer firmware only is refused: everything else
                         goes as in 4.0.1, and phb_fw_none is never said there.
      firmware unknown   an entry with variants or fw_layer: phb_fw_unknown - nothing is sent, run or staged, and a
                         variant is never guessed; one with a range: phb_fw_unknown only for an automatic lane
                         (`auto`: owed, Update all, the Updates folder) - a press goes as in 4.0.1.
    AN ENTRY THE RULE SAYS NOTHING ABOUT - no variants, no fw_layer, no range for this build - IS 4.0.1's: None,
    whatever the console. `name` is what the sentence calls it (the item's title by default)."""
    it = item if isinstance(item, dict) else {}
    plat = str(platform or it.get("platform") or "PS5").strip().upper()
    vs, layer = _fw_variants(it), it.get("fw_layer") is True
    fname = str(asset or (os.path.basename(str(path)) if path else "") or "")
    if build and sha is None and path:
        # (a payload's own bytes - small; a package or an app is never read whole for this: the scan's sha256 says it)
        try:
            sha = (sha256_cached(path) if os.path.isfile(path) else "") if str(it.get("kind") or "payload") == "payload" \
                else str(it.get("sha256") or "")
        except OSError:
            sha = ""
    ver = it.get("version") if version is None else version
    if build:
        rng = fw_range_for(it, plat, ver, sha, fname, kv)
        if rng is None and vs:
            dv = next((v for v in vs if v.get("default") is True), None)
            rng = _fw_read(_fw_pick(dv.get("fw_range"), plat)) if dv is not None else None
    else:
        # (the console's own copy: whatever build it is, the entry's own range still holds - a variant it decides)
        rng = None if vs else _fw_read(_fw_pick(it.get("fw_range"), plat))
    if not vs and not layer and rng is None:
        return None
    title = str(name or it.get("title") or it.get("id") or fname or "It")
    fw = console_fw(cst)
    if fw:
        if vs and not isinstance(fw_takes(it, fw, plat), dict):
            return dict(fw_said("phb_fw_none", name=title, fw=fw), fw=fw, range="")
        if rng is not None and fw_refuses(rng, fw):
            return dict(fw_said("phb_fw_other", name=title, range=rng, console=plat, fw=fw), fw=fw, range=rng)
        return None
    if vs or layer or (auto and rng is not None):
        return dict(fw_said("phb_fw_unknown", name=title, console=plat), fw="", range=rng or "")
    return None


def fw_copy(item, cst, items, platform=None, kv=None):
    """WHICH OF THIS PC'S COPIES OF AN ENTRY WITH A BUILD FOR EACH FIRMWARE GOES TO THAT CONSOLE (4.0.2): the catalogue
    row of `items` (the live catalogue) whose file is the variant made for its firmware - Kstuff-NG's kstuff-14xx.elf
    for a PS5 on 14.42, kstuff.elf for one on 13.60 - else `item` itself when that variant is the default one (the file
    4.0.1 sends), else None: this PC holds no copy of the build that console needs. THE PC FOLDER MAY HOLD BOTH, and one
    is never folded into the other. `item` itself for an entry without variants, and while the firmware is not known
    (fw_refusal says what happens then). At 13.60 and below the build 4.0.1 takes (fw_takes)."""
    it = item if isinstance(item, dict) else {}
    vs, fw = _fw_variants(it), console_fw(cst)
    if not vs or not fw:
        return item
    plat = str(platform or it.get("platform") or "PS5").strip().upper()
    want = fw_takes(it, fw, plat)
    if not isinstance(want, dict):
        return item
    row = fw_variant_copy(it, want, items, plat, kv)
    if row is not None:
        return row
    return item if want.get("default") is True else None


def fw_variant_copy(item, variant, items, platform=None, kv=None):
    """The row of `items` (the live catalogue, `item` itself first) whose file is that one of the entry's `variants`
    - by the name its project published those bytes under (_fw_name_of), as _builds tells the builds apart - or None
    when this PC holds no copy of it."""
    it = item if isinstance(item, dict) else {}
    vs = _fw_variants(it)
    if not vs or not isinstance(variant, dict):
        return None
    plat = str(platform or it.get("platform") or "PS5").strip().upper()
    table = known_versions() if kv is None else kv
    key = str(it.get("curated_key") or "")
    for r in [it] + [x for x in (items or []) if isinstance(x, dict) and x is not it]:
        if (str(r.get("platform") or "").upper() != plat or r.get("superseded") or r.get("offer")
                or not r.get("path") or (str(r.get("curated_key") or "") != key if key else r.get("id") != it.get("id"))):
            continue
        if _fw_variant_of(vs, _fw_name_of(r, table)) is variant:
            return r
    return None


def fw_variant_named(asset, repo, cat):
    """(entry, variant) when `asset` - the name a release published some bytes under - is one of an entry's builds
    for a firmware (its `variants`), else None. `repo` is the project those bytes came from (known-versions' `from`;
    any project when it is not known); `cat` the live catalogue ({items, curated})."""
    name = str(asset or "")
    if not name or not isinstance(cat, dict):
        return None
    frm = _s(repo).strip().lower()
    cur = cat.get("curated") if isinstance(cat.get("curated"), dict) else {}
    pool = [r for r in (cat.get("items") or []) if isinstance(r, dict)]
    pool += [e for e in (cur.get("payloads") or {}).values() if isinstance(e, dict)] if isinstance(
        cur.get("payloads"), dict) else []
    for e in pool:
        vs = _fw_variants(e)
        if vs and (not frm or _s(e.get("repo")).strip().lower() == frm):
            v = _fw_variant_of(vs, name)
            if v is not None:
                return e, v
    return None


def fw_load_said(refused, item=None, platform=None):
    """A console's refusal to start its own copy FOR ITS FIRMWARE (a 4.0.2 console's load, FW_LOAD_ERRORS), as
    fw_said()'s refusal - its own key, else its own sentence, else the range and firmware it names - or None when the
    refusal is about something else."""
    j = refused if isinstance(refused, dict) else {}
    it = item if isinstance(item, dict) else {}
    title = str(it.get("title") or it.get("id") or "It")
    plat = str(platform or it.get("platform") or "PS5").strip().upper()
    err = str(j.get("error") or j.get("why") or "").strip().lower()
    # (a 4.0.2 PS5 answers {"error": "other-firmware", "why": "phb_fw_other", "args": {range, console, fw}, "fw",
    # "range", "detail"} - its key in `why`, and no name: it knows stems, never the catalogue's names)
    why = str(j.get("why") or "").strip()
    key = str(j.get("say") or (why if why in FW_SENTENCES else "") or (err if err in FW_SENTENCES else ""))
    if not (err in FW_LOAD_ERRORS or why.lower() in FW_LOAD_ERRORS or key in FW_SENTENCES):
        return None
    fw, rng = fw_str(fw_parse(j.get("fw"))) if isinstance(j.get("fw"), str) else "", _fw_read(j.get("range"))
    args = dict(j.get("args")) if isinstance(j.get("args"), dict) else {}
    if key in FW_SENTENCES and (args or fw or rng):
        # ...said in the page's sentence, by the name this catalogue gives it
        if not str(args.get("name") or "").strip() or str(args.get("name")).strip() == "It":
            args["name"] = title
        args.setdefault("console", plat)
        if fw and not args.get("fw"):
            args["fw"] = fw
        if rng and not args.get("range"):
            args["range"] = rng
        if key != "phb_fw_unknown" and not args.get("fw"):
            key = ""                                 # (no firmware to say it with: the console's own words, below)
        elif key == "phb_fw_other" and not args.get("range"):
            key = "phb_fw_none"
        if key:
            return fw_said(key, **args)
    own = console_sentence(j.get("message") or j.get("detail"))
    if own:
        if own.startswith("It ") and it:
            own = title + own[2:]                    # (the console calls every build "It": the name is this PC's)
        return {"why": FW_WHY.get(key, "fw-other"), "say": "", "args": {}, "msg": own}
    if "unknown" in err:
        return fw_said("phb_fw_unknown", name=title, console=plat)
    if err == "fw-none" and fw:
        return fw_said("phb_fw_none", name=title, fw=fw)
    if fw and rng:
        return fw_said("phb_fw_other", name=title, range=rng, console=plat, fw=fw)
    return {"why": "fw-other", "say": "", "args": {},
            "msg": "The %s did not start %s - its copy there is not made for the firmware it is on." % (plat, title)}


def fw_send_check(cfg, item, src, cst, ip, given=False, items=None):
    """send_ps5's and send_ps4's firmware question (4.0.2): (the file that goes - None: ask the console for its own -,
    the refusal's sentence or "", the console's answer it was judged by). Nothing is asked of the console for an entry
    the rule says nothing about; for one it does, the answer `cst` (read here when the caller has none). A file the
    caller hands over (`given`) is judged as it is; otherwise an entry with a build for each firmware sends the copy
    made for that console's (fw_copy) - or, when this PC holds none, asks the console to start its own."""
    it = item if isinstance(item, dict) else {}
    if it.get("ours"):
        return src, "", cst                      # (our own build: what it runs on is PS5_FW_SUPPORTED's, start_shop_on)
    plat = str(it.get("platform") or "PS5").strip().upper()
    vs, layer = _fw_variants(it), it.get("fw_layer") is True
    rng = None
    if src and os.path.isfile(src):
        try:
            rng = fw_range_for(it, plat, it.get("version"), sha256_cached(src), os.path.basename(src))
        except OSError:
            rng = None
    elif not vs:
        rng = _fw_read(_fw_pick(it.get("fw_range"), plat))
    if not vs and not layer and rng is None:
        return src, "", cst
    if cst is None:
        cst = console_state(ip) if ip else None
        if cst is not None and callable(CST_FOLD):
            # (read here, past Handler._pl_cst: the older shop's firmware is folded in the same way - server.py's
            # fold_health_fw - so a 4.0.1 shop on 13.60 reads 13.60 on this lane too, never "not known")
            CST_FOLD(ip, cst)
    judged, path = it, src
    if vs and not given:
        row = fw_copy(it, cst, (_live.get("cat") or {}).get("items") if items is None else items)
        if row is None:
            path = None
        elif row is not it:
            judged, path = row, local_path(cfg, row)
    no = fw_refusal(judged, cst, plat, path=path, name=str(it.get("title") or it.get("id") or ""),
                    build=bool(path))
    return path, (no or {}).get("msg", ""), cst


def wrong_project(item, path, fam=FAM_UNSET):
    """WHOSE FILE IS ABOUT TO BE SENT AS THIS ITEM (4.0.0, CONTRACT D2): "" when it is the item's own or
    nobody can tell, else what another project's file is called. Asked of the FILE, for a stem two catalogue
    projects share - the slot's own question (slot_refusal) compares the console's copy with the ITEM, and
    said yes to Kstuff-NG's bytes under kstuff's name. With no family handed in, the last look's is used."""
    it = item or {}
    if it.get("kind") != "payload" or it.get("ours"):
        return ""
    if _fam_unset(fam):
        fam = family_for(it, _live["cat"])
    mine = _s(it.get("repo")).strip().lower()
    if not mine or not isinstance(fam, (list, tuple)) or len(fam) < 2:
        return ""
    who = project_of(item_stem(it), sha256_cached(path), path=path, fam=fam) or ""
    return _fam_title(fam, who) if who and who.lower() != mine else ""


def file_refusal(item, path, fam=FAM_UNSET):
    """(sentence, error code) when the file at `path` does not go to a console as this item, else ("", ""):
    is it something that console starts (elf_refusal, B4), and is it this item's (wrong_project, D2) -
    whatever the row it came from says. Asked before a byte moves, by every lane that writes one."""
    no, code = elf_refusal(item, path), "not-a-payload"
    other = "" if no else wrong_project(item, path, fam)
    if other:
        no, code = ("The file on this PC is %s, not %s, so it was not sent."
                    % (other, (item or {}).get("title") or (item or {}).get("id"))), "not-the-project"
    return (no, code) if no else ("", "")


def send_ps4(ip, cfg, item, log=None, timeout=120, bridge=None, src=None, cst=None):
    """Hand a payload to GoldHEN's loader on a PS4.

    THE POST IS THE PROBE. There is no connect-first check anywhere in this function, deliberately:
    opening :9090 and closing it again stops the loader listening, which is why the rest of this
    app refuses to touch that port any other way.

    `src` is the file to post when it is not the folder's own copy: our ELF's hand-over posts the
    newer of the folder's build and the one this exe carries (ours_source), never an older one.

    A RAW .bin IS POSTED ONLY WHEN IT IS KNOWN (4.0.0, CONTRACT E5): raw_bin_refusal() is asked of the
    bytes already read, before the port is touched.

    THE PS4'S FIRMWARE TOO (4.0.2): fw_send_check, as send_ps5 asks it - before the port is touched. A PS4 says
    its firmware from 4.0.2 on; an older shop says none, which is "not known".
    """
    say = log or (lambda m: None)
    given = bool(src)
    src = src or local_path(cfg, item)
    src, fw_no, cst = fw_send_check(cfg, item, src, cst, ip, given=given)
    if fw_no:
        say("[payloads] %s not sent: %s" % (item.get("title") or item.get("id"), fw_no))
        return False, fw_no
    if not src:
        r = console_load(bridge_ip_shim(ip), item)
        if r:
            return True, "Started %s from the console's own copy." % (item.get("title") or item.get("id"))
        fs = fw_load_said(r, item, "PS4")
        if fs:
            return False, fs["msg"]
        return False, "That file is not on this PC, and the console does not carry it either."
    try:
        body = io.open(src, "rb").read()
    except Exception:
        return False, "That file could not be read."
    why = raw_bin_refusal(item, src, body)
    if why:
        say("[payloads] %s not sent: a raw payload nothing in the catalogue names" % src)
        return False, why
    why = elf_refusal(item, src, body)
    if why:
        say("[payloads] %s not sent: %s" % (src, why))
        return False, why
    req = urllib.request.Request("http://%s:9090/" % ip, data=body,
                                 headers={"Content-Type": "application/octet-stream"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            r.read()
    except Exception as e:
        return False, "The payload loader did not take it (%s)." % e.__class__.__name__
    say("[payloads] posted %s to %s:9090" % (item.get("file"), ip))
    # ...AND LEAVE A COPY WHERE GOLDHEN'S MENU LOOKS. The POST above hands the bytes straight to
    # the loader, which runs them and keeps nothing: switch the console off and our payload is
    # gone again. GoldHEN reads a flat /data/payloads, so writing it there is what makes it
    # startable from the console on its own afterwards.
    #
    # Over the file API on :8710, never :9090. That port is the loader and this app's standing
    # rule is that the POST is the only thing allowed to touch it - opening it any other way
    # stops it listening.
    extra = ""
    if bridge is not None and manager_dest(item):
        iok, iwhere = install_ours(bridge, cfg, item, log=say, src=src)
        if iok and iwhere:
            extra = " It is in the PS4's payload folder too."
        elif not iok:
            extra = " It is running, but the copy for the payload menu %s." % iwhere
    return True, ("Sent %s to the PS4.%s" % ((item.get("title") or item.get("id")), extra))


# --------------------------------------------------------------------------- #
# seeding a homebrew onto the console, so no PC is needed afterwards            #
# --------------------------------------------------------------------------- #
def manager_dest(item):
    """Where this console's payload manager will find our ELF. "" for anything that is not ours.

    Only our own two artifacts, which is what OURS lists and what the owner asked for. Every other
    payload keeps going exactly where it goes today.
    """
    if not (item or {}).get("ours"):
        return ""
    fname = item.get("file") or os.path.basename(item.get("path") or "")
    if not fname:
        return ""
    if str(item.get("platform") or "").upper() == "PS4":
        return "%s/%s" % (GOLDHEN_PAYLOAD_DIR, fname)      # GoldHEN reads a flat folder
    return ps5_payload_dest(item)                          # already /data/pldmgr/payloads/<stem>/<file>


def _pldmgr_sidecar(bridge, dest, item, say):
    """Payload Manager's own metadata file, written only when there is not one already.

    Its web upload writes <file>.json beside the ELF. A console that has never had this payload
    has no such file, and writing one is what makes Payload Manager list the folder rather than
    ignore it. A sidecar that already exists belongs to Payload Manager - it may carry a source,
    a category or a checksum the owner set - so it is left exactly as it is.

    ASKED FIRST LIKE EVERY WRITER (CONTRACT C0.2). `dest` is a console path, which no real folder of
    this PC ever is, so in the app the question is always yes; it is asked so that a bridge whose
    "console" is a folder on this PC (a test's) can never be pointed at the user's folders.
    """
    side = dest + ".json"
    try:
        pcfolders.guard_write(side, None, "write")
    except pcfolders.RealRootRefused as e:
        say("[payloads] %s" % e)
        return
    try:
        if console_file_size(bridge, side) is not None:
            return                                          # theirs; do not touch it
    except Exception:
        return
    body = json.dumps({
        "name": os.path.basename(dest),
        "filename": os.path.basename(dest),
        "url": "", "source": "", "source_direct": "", "description": "",
        "last_update": "", "version": str(item.get("version") or ""),
        "checksum": "", "category": "",
        "downloaded_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "install_source": "pkg-mutant-shop", "install_source_detail": "", "source_name": "",
    }, indent=2).encode("utf-8")
    try:
        if bridge.fs_write(side, body, size=len(body), timeout=30):
            say("[payloads] wrote %s" % side)
    except Exception:
        pass                                                # metadata; never worth a failure


def refusal_text(result):
    """The console's own sentence when a write came back refused, else "".

    bridge.fs_write() answers a refusal (a full drive, an unplugged USB, a folder it does not take)
    with a falsy object carrying that sentence (server.FsRefusal), so a person is told what the
    console said instead of only that the copy did not happen."""
    if result:
        return ""
    return str(getattr(result, "detail", "") or "").strip()


def install_ours(bridge, cfg, item, log=None, src=None):
    """Copy our own ELF into the console's payload-manager folder.

    Returns (ok, sentence). `ok` is False only when there was something to do and it did not
    happen - "this is not our ELF" and "there is no console here" are both (True, "").

    BEST EFFORT, ON PURPOSE. The lanes that call this - download, update, send, install - must
    keep working with every console switched off, which is how they work today. A console that is
    asleep, or has no room, is reported in the sentence and changes nothing else.
    """
    say = log or (lambda m: None)
    dest = manager_dest(item)
    if not dest or bridge is None:
        return True, ""
    new_slot = ""
    if str((item or {}).get("platform") or "").upper() != "PS4":
        dest, new_slot = ps5_payload_dest_for(bridge, item)
    src = src or local_path(cfg, item)
    if not src or not os.path.isfile(src):
        return True, ""
    if item.get("platform") and ours_console(src) not in ("", str(item["platform"]).upper()):
        return False, "could not be copied (it is the other console's build)"
    try:
        size = os.path.getsize(src)
    except OSError:
        return True, ""
    # THE LENGTH CANNOT VOUCH FOR OUR OWN BUILD, AND THIS IS THE ONE PLACE THAT ONLY EVER HANDLES
    # OUR OWN BUILD. size_can_vouch() exists for exactly these two filenames and says why in
    # numbers: PKG-MUTANT-SHOP-PS4.elf was 9,522,528 bytes across 3.89.0, 3.89.1 AND 3.90.0, and
    # PKG-MUTANT-SHOP.elf was 45,367,592 across two releases - a version string of fixed width
    # does not move the length. The first version of this function compared the size alone, which
    # is the precise failure that function was written to prevent: the lane would log "already
    # current", leave the previous build in the payload manager's folder, and nothing would ever
    # refresh it, because no boot path mirrors these two paths.
    #
    # So the shortcut is asked for properly and, for ours, always declines - which is what
    # send_ps5 above already does with the same call on the same files. The cost is re-writing a
    # file that may not have changed; the alternative is a console quietly running last week's
    # build with the panel showing this week's number.
    try:
        if size_can_vouch(item) and console_file_size(bridge, dest) == size:
            say("[payloads] %s is already current" % dest)
            return True, ""
    except Exception:
        pass
    try:
        with io.open(src, "rb") as f:
            ok = bridge.fs_write(dest, f, size=size, timeout=900)
    except Exception as e:
        return False, "could not be copied to %s (%s)" % (dest, e.__class__.__name__)
    if not ok:
        _why = refusal_text(ok).rstrip(". ")
        return False, ("could not be copied to %s (%s)" % (dest, _why) if _why
                       else "could not be copied to %s" % dest)
    say("[payloads] installed %s (%d bytes)" % (dest, size))
    if new_slot:
        pm_slot_meta(bridge, new_slot, os.path.basename(dest), say)
    elif dest.startswith(PLDMGR_DIR + "/") and not dest.startswith(PLDMGR_LOCAL + "/"):
        _pldmgr_sidecar(bridge, dest, item, say)
    return True, dest


# --------------------------------------------------------------------------- #
# delivering a payload, recorded (CONTRACT B2, C2)                              #
# --------------------------------------------------------------------------- #
def payload_note_path(stem):
    """PB_DIR/.<stem>.ver - the console's own rule for a note's name (dl_note_path, pm_stem)."""
    return "%s/.%s.ver" % (CONSOLE_PAYLOAD_DIR, proc_stem(str(stem or "") + ".elf"))


def note_payload_on_console(bridge, stem, tag, sha="", by="pc", host="", log=None):
    """Write a payload's v2 note beside its PB_DIR copy, over the file API (B2: an older console,
    which has no /api/payloads/apply to do it). Only for bytes this PC just delivered. True when
    the console took it; best effort, never the delivery's failure."""
    text = note_text(tag, sha=sha, by=by, host=host, at=int(time.time()))
    if bridge is None or not text.strip():
        return False
    try:
        ok = bool(bridge.fs_write(payload_note_path(stem), text.encode("utf-8"), timeout=20))
    except Exception:
        ok = False
    if ok and log:
        log("[payloads] %s: the console now records %s" % (stem, tag or sha[:12]))
    return ok


# OUR OWN PS4 BUILD, BY ITS NAME (CONTRACT C6, A1.1). The stem rule folds "-ps4" and "-ps5" away,
# so the PS5's build of this shop (PKG-MUTANT-SHOP.elf, as its releases name it) shares our stem with
# PKG-MUTANT-SHOP-PS4.elf - and the PS5's ELF does not run on a PS4. In GoldHEN's folder only a name
# that says ps4 is a copy of this program; a PS5 build left there is never written over and never
# taken for ours. The PS4's own rule (server_ps4.c p4_ours_ps4_name), character for character.
OURS_STEM = "pkg-mutant-shop"
OURS_PS4_FILE = "PKG-MUTANT-SHOP-PS4.elf"


def ours_ps4_name(name):
    """Is `name` our PS4 build by its name: a [-_]ps4 word in it and no [-_]ps5 word, in any case.
    A word ends at the name's end or at -, _ or a dot ("-ps4x" is no word)."""
    n = str(name or "")
    ps4 = False
    for i in range(1, len(n) - 2):
        if n[i - 1] not in "-_" or n[i] not in "pP" or n[i + 1] not in "sS":
            continue
        after = n[i + 3] if i + 3 < len(n) else ""
        if after and after not in "-_.":
            continue
        if n[i + 2] == "5":
            return False
        if n[i + 2] == "4":
            ps4 = True
    return ps4


def ours_ps4_copy(rows, fname=OURS_PS4_FILE):
    """The console's copy of our PS4 build, out of its gh[] rows for our stem (CONTRACT C6): the one
    named like the file this PC writes, else the console's primary, else the newest - and never a
    row whose name is not a PS4 build's. None when there is none.

    NO FALLBACK TO ANOTHER ROW. Taking the first row of the stem read the PS5's build (3.99.9, say)
    as "the console's own copy is newer", so this PC left GoldHEN's folder with no PS4 build at all
    for the next power cycle - and the console's C6 rightly refuses to start the PS5's."""
    mine = [r for r in (rows or []) if isinstance(r, dict) and ours_ps4_name(r.get("f"))]
    for r in mine:
        if str(r.get("f") or "").lower() == str(fname or "").lower():
            return r
    for r in mine:
        if r.get("primary"):
            return r
    mine.sort(key=lambda r: (-_int(r.get("m")), str(r.get("f") or "")))
    return mine[0] if mine else None


def gh_primary_name(names, stem, fallback, bundled_name=""):
    """GoldHEN's primary file for a stem among /data/payloads names (CONTRACT A1.1), PC side.

    The existing file whose stem is this stem; with several, the bundled file name when one of them
    is it, else the newest, else the first by name (the console's own order, whichever way the folder
    lists them). For OUR stem only our PS4 build counts (ours_ps4_name), and its preferred name is
    PKG-MUTANT-SHOP-PS4.elf - the one GoldHEN starts. `names` is [(name, mtime)]. `fallback` when
    there is none."""
    want = proc_stem(str(stem or "") + ".elf")
    hits = [(n, m) for n, m in (names or []) if n.lower().endswith(".elf") and proc_stem(n) == want]
    if want == OURS_STEM:
        hits = [(n, m) for n, m in hits if ours_ps4_name(n)]
        bundled_name = bundled_name or OURS_PS4_FILE
    if not hits:
        return fallback
    if bundled_name:
        for n, _m in hits:
            if n == bundled_name:
                return n
    return sorted(hits, key=lambda x: (-(x[1] or 0), x[0]))[0][0]


def gh_copy(bridge, cst, item):
    """The file name of this payload's primary copy in GoldHEN's /data/payloads (A1.1).

    A 3.99.5 PS4 says which it is (gh[] primary); an older one is listed and the same rule applied,
    so GoldHEN's menu keeps one file per payload. The item's own file name when there is none.
    For ours, only our PS4 build is ever the copy (ours_ps4_copy)."""
    stem = item_stem(item)
    fallback = str((item or {}).get("file") or "") or (stem + ".elf")
    if cst is not None and int(cst.get("api") or 0) >= 2:
        rows = (cst.get("gh") or {}).get(stem) or []
        prim = (ours_ps4_copy(rows, fallback) if stem == OURS_STEM else _write_target(rows))
        return (prim or {}).get("f") or fallback
    try:
        rows = bridge.fs_list(GOLDHEN_PAYLOAD_DIR, timeout=15) if bridge is not None else None
    except Exception:
        rows = None
    names = [(str(e.get("name") or ""), _int(e.get("mtime") or e.get("m")))
             for e in (rows or []) if not e.get("dir")]
    return gh_primary_name(names, stem, fallback)


def replace_other_flag(v):
    """1 for a press that says replace_other=1 (1, "1" or True), else 0 - never for "01", "1x", 2,
    "yes" or anything else (CONTRACT D2). The one reading of the flag on this PC, whichever way a
    caller got it (a page's JSON body, a query string, a keyword)."""
    if v is True:
        return 1
    if v is None or isinstance(v, bool):
        return 0
    return 1 if str(v).strip() == "1" else 0


def console_apply(ip, name, pm="", tag="", sha="", by="pc", host="", stage=1, restart=0,
                  explicit=0, pc_busy=False, timeout=60.0, replace_other=0, defer=0):
    """POST /api/payloads/apply on a 3.99.5 console (CONTRACT C4): note, journal, stage the
    primary copy, and - with restart=1 - the console's own restart decision and worker. Returns
    (status, answer); (0, None) when it did not answer.

    `replace_other` (4.0.0, CONTRACT D2) is a tile's SECOND press, after
    the question that names both projects: 1 lets a 4.0.0 console put these bytes into the copy its
    boot chain starts although that copy holds another project's bytes, or bytes nobody can name.
    It is sent ONLY as a parameter of this marked POST (X-PMS-Request: 1 - R14: the console honours
    it on nothing else) and only for the value 1 (replace_other_flag). An Update sends it over a
    RETIRED project's copy alone (takes_over), where there is nothing to ask. A
    console older than 4.0.0 ignores it and has no choke point at all - there the PC's own question
    (slot_refusal) is the only one, asked before anything is written.

    `defer` (4.0.0, CONTRACT D6): a restart this console cannot do now - a game runs, or its own lane
    is taken - becomes a row it performs itself when the blocker clears ({"restart": "deferred"}). For
    a console whose caps.defer is 1 (console_cap) and, like replace_other, only as this marked POST's
    parameter. NEVER FOR A HOLD THIS PC CAUSED: the console cannot see this PC's transfer end, so with
    `pc_busy` nothing is deferred here either (the caller keeps that action itself)."""
    q = [("name", name), ("stage", "1" if stage else "0"), ("restart", "1" if restart else "0"),
         ("by", by or "pc")]
    if replace_other_flag(replace_other):
        q.append(("replace_other", "1"))
    if defer and restart and not pc_busy:
        q.append(("defer", "1"))
    if pm:
        q.append(("pm", pm))
    if tag:
        q.append(("tag", tag))
    if sha:
        q.append(("sha", sha))
    if host:
        q.append(("host", host))
    if explicit:
        q.append(("explicit", "1"))
    if pc_busy:
        q.append(("pc_busy", "1"))
    return console_json(ip, "/api/payloads/apply?" + urllib.parse.urlencode(q), post=True,
                        timeout=timeout)


def console_run_once(ip, stem, sha, timeout=30.0):
    """POST /api/payloads/run-once on a 4.0.0 PS5 (CONTRACT D6): start the staged copy of an installer
    ONCE to finish its update. (status, answer): {ok, ran} when it ran; 409 {error: "deferred",
    deferred, why, detail} when a game runs or the console is not idle - the console keeps it as a
    row of its own; 409 "not-run-once" for a payload that is not one. Only for a console whose
    caps.run_once is 1, and only for bytes this PC just staged: the console compares `sha` with the
    copy it would start. (0, None) when it did not answer."""
    q = urllib.parse.urlencode([("stem", str(stem or "")), ("sha", str(sha or "").lower())])
    return console_json(ip, "/api/payloads/run-once?" + q, post=True, timeout=timeout)


def console_pack(ip, name, sha, spec, item="", timeout=60.0):
    """POST /api/payloads/apply?action=pack on a 4.0.0 PS5 (CONTRACT E7.12, D6): put a data pack whose
    zip is already in PB_DIR/packs/<name> in place of the folder `spec` names (pack_spec(item)).
    (status, answer): {ok, started, job_id} - the console does it on its own job lane; 409 "deferred"
    (a game or app runs: it waits as a row), "too_many_waiting" / "not_kept" (no row for it: nothing
    waits there, and its zip is gone), "no-app" (the program it belongs to is not installed),
    "sha_mismatch"; 404 "no_such_file"; 400 "bad_pack" {why, detail}. (0, None): no answer."""
    q = urllib.parse.urlencode([("action", "pack"), ("name", str(name or "")),
                                ("sha", str(sha or "").lower()), ("pack", str(spec or "")),
                                ("item", str(item or ""))])
    return console_json(ip, "/api/payloads/apply?" + q, post=True, timeout=timeout)


def poll_restarted(ip, rid, limit=45.0, every=2.0, tick=None):
    """Follow a console's restart worker (GET /api/payloads/restarted?id=) every 2 s for at most
    45 s (CONTRACT C3.3). Returns its last answer ({state: doing|done|failed, why, msg}).
    `tick(answer)` is called on every answer, so a step can read "doing" meanwhile."""
    end = time.time() + float(limit)
    last = {"state": "doing", "why": "", "msg": ""}
    while time.time() < end:
        code, j = console_json(ip, "/api/payloads/restarted?id=%s" % urllib.parse.quote(str(rid)),
                               timeout=6)
        if isinstance(j, dict) and j.get("state"):
            last = j
            if tick:
                try:
                    tick(j)
                except Exception:
                    pass
            if j["state"] in ("done", "failed"):
                return j
        elif code == 404:
            return {"state": "failed", "why": "no_such_restart",
                    "msg": "The console no longer knows that restart - look at its tile"}
        time.sleep(every)
    return {"state": last.get("state") if last.get("state") in ("done", "failed") else "failed",
            "why": last.get("why") or "timeout",
            "msg": last.get("msg") or "It did not come back - start it from its tile"}


def bin_landing(item, path):
    """The name a PS4 .bin payload lands under on the console (CONTRACT E5), or "" when this is not
    one: the entry's `file_as`, else its stem and .bin - one name per payload, whatever the release
    calls the file."""
    it = item or {}
    if str(it.get("platform") or "").upper() != "PS4" or not str(path or "").lower().endswith(".bin"):
        return ""
    fa = os.path.basename(str(it.get("file_as") or "").replace("\\", "/"))
    if fa.lower().endswith(".bin"):
        return fa
    st = item_stem(it) or proc_stem(os.path.basename(str(path)))
    return (st + ".bin") if st else ""


NEED_SHOP_FOR_BIN = "Update PKG MUTANT SHOP on the %s first - the one there cannot do this"


def ps4_lists_bin(cst):
    """Can the shop on this PS4 list and start a .bin payload? Every reader of its two payload folders took
    .elf names only before 4.0.0. False when it answers and is older: by its version, or by a payload
    document older than 3.99.5's - True for one that already lists a .bin, or does not say."""
    c = cst or {}
    if not c:
        return True
    rows = list((c.get("have_x") or {}).values()) + [r for v in (c.get("gh") or {}).values() for r in v or []]
    if any(str((r or {}).get("f") or "").lower().endswith(".bin") for r in rows):
        return True
    return _int(c.get("api")) >= 2 and version_cmp(c.get("version"), "4.0.0") != -1


def _deploy_ps4_bin(bridge, it, cst, out, src, landing, write, tag, host, vouch, say):
    """deploy_payload's PS4 .bin lane (4.0.0, CONTRACT E5): the bytes into PB_DIR and into GoldHEN's
    payload folder under `landing`, and the note beside PB_DIR's copy that names them.

    ONLY TO A SHOP THAT LISTS THEM (ps4_lists_bin). An older one was sent the bytes, its row said "on the PS4",
    and its tile went on saying "Not on this console" - the same press, offered for ever. It is told
    to update the shop there first, and nothing is written.

    OVER THE FILE API. The PS4's /api/payloads/apply takes .elf names only, and
    a raw .bin under an .elf name would be raw bytes the payload menu calls an ELF. The note is what
    lets that console run a raw one later: it starts a raw .bin only when its table or such a note -
    a release tag and these very bytes, by=pc - names it (p4_raw_bin_known). Nothing is started."""
    why = raw_bin_refusal(it, src)
    if why:
        out.update(message=why, error_code="not-runnable",
                   steps=[{"k": "deliver", "state": "skipped", "why": "not-runnable", "msg": why}])
        return out
    if not ps4_lists_bin(cst):
        name = str(getattr(bridge, "name", "") or "PS4")
        msg = NEED_SHOP_FOR_BIN % name
        say("[payloads] %s: not sent - the shop on that PS4 does not list .bin payloads" % landing)
        out.update(message=msg + ".", error_code="need-shop-update",
                   steps=[{"k": "deliver", "state": "skipped", "why": "need-shop-update", "msg": msg,
                           "say": "phb_upd_need_shop_update", "args": {"console": name}}])
        return out
    stem, size, fsha = item_stem(it) or proc_stem(landing), os.path.getsize(src), out["sha"]
    pb_path = "%s/%s" % (CONSOLE_PAYLOAD_DIR, landing)
    gh_path = "%s/%s" % (GOLDHEN_PAYLOAD_DIR, landing)
    have = ((cst or {}).get("have_x") or {}).get(stem) or {}
    held = bool(have.get("sha")) and have["sha"] == fsha and \
        str(have.get("f") or "").lower() == landing.lower()
    todo = []
    for d in (pb_path, gh_path):
        if d == pb_path and held:
            say("[payloads] %s is already in the console's folder - not sent again" % landing)
            continue
        try:
            same = (held or vouch) and size_can_vouch(it) and console_file_size(bridge, d) == size
        except Exception:
            same = False
        if not same:
            todo.append(d)
    for d in todo:
        ok, msg = write(d)
        if not ok:
            out.update(message=msg, error_code="write-failed",
                       steps=[{"k": "deliver", "state": "error", "msg": msg}])
            return out
        out["bytes"] = size
        say("[payloads] uploaded %s (%d bytes)" % (d, size))
    # THE RELEASE IN THE NOTE. A note with no tag is one the console does not run a raw .bin on, so the
    # version the file itself names stands in when the caller has proven no tag.
    tag = str(tag or "") or (str(it.get("version") or "") if it.get("version_from") in _PC_NAMED else "")
    noted = note_payload_on_console(bridge, stem, tag, sha=fsha, by="pc", host=host, log=say)
    if tag and _int((cst or {}).get("api")) >= 2:
        console_record(getattr(bridge, "ip", ""), sha=fsha, tag=tag, name=landing, by="pc", host=host)
    live = (cst or {}).get("live")
    out.update(ok=True, staged=gh_path, running=(run_stem(it) in live if live is not None else None),
               steps=[{"k": "deliver", "state": "done" if out["bytes"] else "skipped"},
                      {"k": "note", "state": "done" if noted else "error"},
                      {"k": "stage", "state": "done" if gh_path in todo else "skipped"}])
    return out


# What a console's apply says about a copy that did not arrive as it was sent: one more write mends it.
_SENT_AGAIN = ("sha_mismatch", "no_such_file")


def proven_tag(item, fsha, tag, log=None):
    """THE TAG THAT GOES WITH THESE BYTES (4.0.4, P1's backstop): `tag`, unless known_versions() records the very bytes
    `fsha` as ANOTHER release of this item's own project (its repo, any case) - then that release, said in the log. A tag
    of one release never travels with another release's file: an older PC delivered the WebKit autoloader installer's
    v0.8.4 file under the tag of the release v0.9.1-pre-8736bec, the console noted and journaled those bytes so, and every
    reader then read "the same tag, other bytes" - re-published - for ever. An empty tag stays empty (a family's copy goes
    unnamed on purpose: tag_for_console), and so does a tag for bytes nobody has proven.
    ONLY A NAME THAT RANKS AGAINST THE TAG CONTRADICTS IT (4.0.4) - the rule both consoles' C1 follows: two versions the
    rule cannot compare are no contradiction. known-versions names ViceTuner's v1.11 file "latest", the tag its project
    gave it; read as one, the "v1.11" a press had right went out as "latest", and the console's row then offered no
    newer release over it ("cannot tell"). ...BUT A TAG WITH NO NUMBER GIVES WAY TO A NAME WITH ONE (4.0.4), as on
    both consoles: "latest" over bytes known-versions calls v1.11 goes as v1.11 - a number is one the version rule
    reads (version_core), and a name with none still never replaces a tag."""
    t = _s(tag).strip()
    repo = _s((item or {}).get("repo")).strip().lower()
    if not t or not repo or not re.match(r"^[0-9a-f]{64}$", _s(fsha).lower()):
        return tag
    rec = known_versions().get(_s(fsha).lower()) or {}
    kv = _s(rec.get("version")).strip()
    if (not kv or _s(rec.get("from")).strip().lower() != repo
            or not (version_cmp(t, kv) in (1, -1) or (not version_core(t) and version_core(kv)))):
        return tag
    if log:
        log("[payloads] %s: %.12s is %s by its sha256, not %s - sent as %s"
            % ((item or {}).get("title") or (item or {}).get("id") or "a payload", fsha, kv, t, kv))
    return kv


def deploy_payload(bridge, cfg, item, cst, tag="", host="", restart=0, pc_busy=False, log=None,
                   src=None, stem=None, pm=None, vouch=False, replace_other=0, fam=FAM_UNSET,
                   defer=0, cancelled=None):
    """Put a payload's bytes on a console, with the record of what they are (CONTRACT B2, C2).

    Starts nothing by itself: a load is the caller's, a restart the console's own decision.

      3.99.5 console  PB_DIR/<stem>.elf over the file API - skipped when the console already names
                      those exact bytes there - then POST /api/payloads/apply, which checks the
                      sha, writes the note and the journal and stages the primary Payload Manager
                      slot (PS5) or GoldHEN copy (PS4) itself, so it can first record what was
                      running from the copy it replaces (A5).
      older console   the primary slot or GoldHEN copy and PB_DIR, both over the file API, and the
                      note beside PB_DIR's copy - send_ps5's write half, generalised. Never :9090.
                      With `vouch` (a Run or a Send, as send_ps5 always did), both copies already at
                      this file's length - where a length can vouch for the bytes - are not written
                      again, and no note is written either: nothing was delivered.

    PROJECT IDENTITY (4.0.0, CONTRACT D2; O2). For a stem two catalogue projects share, the copy the
    boot chain starts is never written over another project's bytes, or bytes nobody can name,
    unless `replace_other` is 1 - a tile's second press, which goes on to the console's apply as its
    marked POST parameter (console_apply: a 4.0.0 console honours it, a 3.99.5 one ignores it). Two
    sides:
      this PC     with `fam` the catalogue's family of the stem (family_for), slot_refusal() is
                  asked BEFORE anything is written - the only question a console older than 4.0.0
                  ever gets, since it has no choke point of its own. FAM_UNSET or None: not asked
                  here (the caller asked, or the stem is one project's). A RETIRED PROJECT'S COPY is
                  not asked about (takes_over); the caller then passes replace_other, for a console
                  whose own rule knows no direction yet (server._pl_over_retired).
      the console a 4.0.0 console's apply answers 409 slot-other-project / slot-unproven: carried
                  as error_code, `other` (the repo in the slot), `detail` (the console's own
                  sentence) and a message in this PC's words (project_refusal) - the step reads
                  skipped with its reason, because nothing was replaced.

    PAYLOAD MANAGER ITSELF (4.0.0, CONTRACT D4) goes through the console's apply alone, which puts it
    in its self-update folder: never into a slot, by any console age. A console that cannot
    (caps.pldmgr_self is not 1) is sent nothing - error_code "need-shop-update" and its sentence. The
    answer carries `placed` and `handover` ("pending" or "next-boot"); "pldmgr-not-newer" and
    "pldmgr-name-taken" are final answers in the console's own words (`detail`), never retried.

    A PS4 .bin (4.0.0, CONTRACT E5) takes its own lane (_deploy_ps4_bin).

    `defer` (4.0.0, CONTRACT D6): see console_apply; honoured only with restart=1, only where
    caps.defer is 1 and never while this PC is what keeps the console busy. `deferred` says the console
    keeps the restart as its own row, `defer_why` why it did not.

    `cancelled` (4.0.3, CONTRACT 1.5): a callable that says the row which asked for this was stopped - asked before
    the write and before the apply, never in the middle of either. Stopped before the write, nothing moved; between the
    write and the apply, the copy is in the console's own folder and nothing it starts from was changed. Either way the
    answer is error_code "canceled", its step skipped with why "canceled".

    Returns {ok, message, error_code, staged, restart, rid, why, restart_msg, running, steps, bytes,
    sha, other, detail, placed, handover, deferred, defer_why}: `restart_msg` is the console's own
    sentence when it could not restart it."""
    say = log or (lambda m: None)
    it = item or {}

    def _stopped():
        try:
            return bool(cancelled and cancelled())
        except Exception:                            # noqa: BLE001 - a question that fails stops nothing
            return False
    src = src or local_path(cfg, it)
    title = it.get("title") or it.get("id")
    if not src or not os.path.isfile(src):
        return {"ok": False, "error_code": "not-on-this-pc", "steps": [], "bytes": 0,
                "message": "%s is not on this PC." % title, "other": "", "detail": ""}
    plat = str(it.get("platform") or "").upper()
    stem = stem or item_stem(it) or proc_stem(os.path.basename(src))
    size = os.path.getsize(src)
    fsha = sha256_cached(src)
    # (4.0.4, P1) never a tag of one release beside another release's bytes - whoever called
    tag = proven_tag(it, fsha, tag, say)
    pb_name = stem + ".elf"
    pb_path = "%s/%s" % (CONSOLE_PAYLOAD_DIR, pb_name)
    ip = getattr(bridge, "ip", "")
    ro = replace_other_flag(replace_other)
    out = {"ok": False, "message": "", "error_code": "", "staged": "", "restart": "skipped",
           "rid": None, "why": "", "restart_msg": "", "running": None, "steps": [], "bytes": 0,
           "sha": fsha, "other": "", "detail": "", "placed": False, "handover": "",
           "deferred": False, "defer_why": ""}
    own_pm = is_pldmgr(it)
    if own_pm and not console_cap(cst, "pldmgr_self"):
        say("[payloads] Payload Manager: not sent - this console's shop cannot place it")
        out.update(message=NEED_SHOP_FOR_PLDMGR, error_code="need-shop-update",
                   steps=[{"k": "deliver", "state": "skipped", "why": "need-shop-update",
                           "msg": NEED_SHOP_FOR_PLDMGR}])
        return out

    # THE FILE ITSELF, BEFORE A SINGLE BYTE MOVES.
    no, code = file_refusal(it, src, fam)
    if no:
        say("[payloads] %s: %s not written - %s" % (stem, src, no))
        out.update(message=no, error_code=code,
                   steps=[{"k": "deliver", "state": "skipped", "why": code, "msg": no}])
        return out

    # THIS PC'S SIDE OF D2, BEFORE A SINGLE BYTE MOVES: the same question an Update's delivery asks.
    if isinstance(fam, (list, tuple)) and len(fam) > 1:
        g = slot_refusal(it, cst, fam, src_sha=fsha, replace_other=ro)
        if g:
            say("[payloads] %s: not written - %s" % (stem, g["why"]))
            out.update(message=g["msg"], error_code=g["why"], other=g["other"],
                       steps=[{"k": "deliver", "state": "skipped", "why": g["why"],
                               "msg": g["msg"]}])
            return out

    def _write(dest):
        try:
            with io.open(src, "rb") as f:
                ok = bridge.fs_write(dest, f, size=size, timeout=600)
        except Exception as e:
            return False, "The console did not take the file (%s)." % e.__class__.__name__
        if not ok:
            return False, refusal_text(ok) or "The console did not take the file."
        return True, ""

    # STOPPED BEFORE THE WRITE (4.0.3, CONTRACT 1.5): nothing has moved yet, and nothing does.
    if _stopped():
        say("[payloads] %s: stopped before anything was sent" % stem)
        out.update(message="Stopped before anything was sent.", error_code="canceled",
                   steps=[{"k": "deliver", "state": "skipped", "why": "canceled", "say": "phb_stop_not_sent", "args": {},
                           "msg": "Stopped - nothing was sent"}])
        return out

    landing = bin_landing(it, src)
    if landing:
        return _deploy_ps4_bin(bridge, it, cst, out, src, landing, _write, tag, host, vouch, say)

    if cst is not None and int(cst.get("api") or 0) >= 2:
        # (Under the name the apply below is about: a copy somebody put there under another one is not that file.)
        have = (cst.get("have_x") or {}).get(stem) or {}
        if have.get("sha") and have["sha"] == fsha and _s(have.get("f") or pb_name).lower() == pb_name.lower():
            say("[payloads] %s is already in the console's folder - not sent again" % pb_name)
        else:
            ok, why = _write(pb_path)
            if not ok:
                out.update(message=why, error_code="write-failed",
                           steps=[{"k": "deliver", "state": "error", "msg": why}])
                return out
            out["bytes"] = size
            say("[payloads] uploaded %s (%d bytes)" % (pb_path, size))
        if own_pm:
            pm = ""                              # it has no slot this app writes (CONTRACT D4)
        if pm is None:
            prim = _write_target(((cst.get("pm") if plat == "PS5" else cst.get("gh")) or {})
                                 .get(stem) or [])
            # A COPY NOBODY HAS YET IS CALLED BY THE ENTRY'S ONE NAME (E5): a file put in the folder by hand
            # keeps its release's, and the console refuses a copy whose stem is not the payload's.
            pm = (prim or {}).get("f") or str(it.get("file_as") or it.get("file") or "") or pb_name
        kw = {"defer": 1} if (defer and restart and not pc_busy and plat == "PS5"
                              and console_cap(cst, "defer")) else {}
        # STOPPED BETWEEN THE WRITE AND THE APPLY (4.0.3, CONTRACT 1.5): the copy is in the console's own folder, and
        # nothing it starts from - the slot, the restart - is changed.
        if _stopped():
            say("[payloads] %s: stopped before it was put in place - the copy is in the console's own folder" % stem)
            out.update(message="Stopped - the copy is in the console's own folder, and nothing it starts was changed.",
                       error_code="canceled",
                       steps=[{"k": "deliver", "state": "done" if out["bytes"] else "skipped"},
                              {"k": "stage", "state": "skipped", "why": "canceled", "say": "phb_stop_not_placed", "args": {},
                               "msg": "Stopped - copied to the console, not put in place"}])
            return out
        for again in (0, 1):
            code, j = console_apply(ip, pb_name, pm=pm, tag=tag, sha=fsha, by="pc", host=host, stage=1,
                                    restart=1 if (restart and plat == "PS5") else 0, pc_busy=pc_busy,
                                    replace_other=ro, **kw)
            if again or not (isinstance(j, dict) and not j.get("ok")
                             and str(j.get("error") or "") in _SENT_AGAIN):
                break
            # IT DID NOT ARRIVE AS IT WAS SENT: written once more by itself (4.0.0), also where the console had
            # named these very bytes a moment ago - "send it again" was a press for what one more write mends.
            say("[payloads] %s: the copy did not arrive as it was sent (%s) - sent once more"
                % (stem, j.get("error")))
            ok, _why = _write(pb_path)
            if not ok:
                break
            out["bytes"] = size
        if j is None:
            out.update(message="The console did not answer, so the copy it starts from was not "
                               "changed.", error_code="console-not-answering",
                       steps=[{"k": "deliver", "state": "done" if out["bytes"] else "skipped"},
                              {"k": "note", "state": "error"}])
            return out
        if not j.get("ok"):
            err = str(j.get("error") or "")
            if err in (SLOT_OTHER_PROJECT, REASON_SLOT_UNPROVEN):
                # THE CONSOLE'S OWN SIDE OF D2: its choke point kept the copy its boot chain starts.
                # Whose copy that is (`other`) and the console's sentence (`detail`) go back with
                # it, so the caller never has to guess which project is in the slot.
                other = _s(j.get("other")).strip() if err == SLOT_OTHER_PROJECT else ""
                msg = project_refusal(err, it, _fam_title(fam, other) if other else "",
                                      stem=stem, platform=plat)
                out.update(message=msg, error_code=err, other=other,
                           detail=console_sentence(j.get("detail"), ""),
                           steps=[{"k": "deliver", "state": "skipped", "why": err, "msg": msg}])
                return out
            if err in ("pldmgr-not-newer", "pldmgr-name-taken", "pldmgr-no-marker"):
                # PAYLOAD MANAGER'S OWN ANSWERS (D4.1): the copy there stays, and pressing again would
                # say the same - what happened is the console's own sentence, with this PC's behind it.
                msg = console_sentence(j.get("detail") or j.get("message"), {
                    "pldmgr-not-newer": "The PS5 already runs this Payload Manager or a newer one, so "
                                        "nothing was changed.",
                    "pldmgr-name-taken": "Payload Manager's own folder already has a different copy of "
                                         "that version, so it was left as it is.",
                    "pldmgr-no-marker": "That file is not a Payload Manager build it would start from, "
                                        "so it was not put in place."}[err])
                out.update(message=msg, error_code=err, detail=msg,
                           steps=[{"k": "deliver", "state": "skipped", "why": err, "msg": msg}])
                return out
            msg = {"sha_mismatch": "The copy that reached the console is not the file that was "
                                   "sent, so it was not used.",
                   "not_elf": "That file is not a payload the console can start.",
                   "stage_failed": "The console could not put it where it starts from.",
                   "no_such_file": "The file did not reach the console's folder."}.get(
                       err, "The console did not take it.")
            out.update(message=msg, error_code=err or "apply-refused",
                       steps=[{"k": "deliver", "state": "error", "msg": msg}])
            return out
        out.update(ok=True, staged=str(j.get("staged") or ""), restart=str(j.get("restart") or ""),
                   rid=j.get("rid"), why=str(j.get("why") or ""), running=j.get("running"),
                   # 4.0.0: where Payload Manager's copy went and how it takes over (D4.1), and
                   # whether the console keeps a blocked restart as its own row (D6).
                   placed=j.get("placed") is True, handover=str(j.get("handover") or ""),
                   deferred=(j.get("deferred") is True or str(j.get("restart") or "") == "deferred"),
                   defer_why=str(j.get("defer_why") or ""),
                   # THE CONSOLE'S OWN SENTENCE FOR A RESTART IT COULD NOT DO ("It is not in
                   # Payload Manager's list, so it was not restarted - start it from its tile"),
                   # kept for the restart step: it says what to do, which no word here can.
                   restart_msg=str(j.get("message") or ""))
        out["steps"] = ([{"k": "deliver", "state": "done" if out["bytes"] else "skipped"}]
                        + [dict(s) for s in (j.get("steps") or []) if isinstance(s, dict)])
        return out

    # AN OLDER CONSOLE: every write over the file API, and the note this PC writes itself.
    if plat == "PS4":
        dest = "%s/%s" % (GOLDHEN_PAYLOAD_DIR, gh_copy(bridge, cst, it))
        new_slot = ""
    else:
        dest, new_slot = ps5_payload_dest_for(bridge, it)
    # A COPY THE CONSOLE ALREADY HOLDS, BY A LENGTH THAT CAN VOUCH FOR IT (3.99.4's send_ps5 rule,
    # now for both copies: the PS4 starts its PB_DIR copy, the PS5 its slot). A note is a claim about
    # bytes a lane put there (B1), so a copy that was left as it was gets none.
    if vouch:
        try:
            same = all(size_can_vouch(it) and console_file_size(bridge, d) == size
                       for d in (dest, pb_path))
        except Exception:
            same = False
        if same:
            say("[payloads] %s is already on the console - not sending it again" % dest)
            out.update(ok=True, staged=dest, steps=[{"k": "deliver", "state": "skipped"}])
            return out
    for d in (dest, pb_path):
        ok, why = _write(d)
        if not ok:
            out.update(message=why, error_code="write-failed",
                       steps=[{"k": "deliver", "state": "error", "msg": why}])
            return out
        say("[payloads] uploaded %s (%d bytes)" % (d, size))
    out["bytes"] = size
    if plat != "PS4":
        if new_slot:
            pm_slot_meta(bridge, new_slot, os.path.basename(dest), say)
        elif manager_dest(it) and not dest.startswith(PLDMGR_LOCAL + "/"):
            _pldmgr_sidecar(bridge, dest, it, say)
    noted = note_payload_on_console(bridge, stem, tag, sha=fsha, by="pc", host=host, log=say)
    out.update(ok=True, staged=dest, steps=[{"k": "deliver", "state": "done"},
                                            {"k": "note", "state": "done" if noted else "error"}])
    return out


def ours_source(cfg, it):
    """The copy of our own ELF to deliver: the newer (by its own embedded version) of the folder's
    and the one this exe carries. Never an older build when a newer one is at hand (C2). At one version
    the exe's own: the folder's can be another build of it (a test build has the release's number).
    An item this app carries for its makers is asked the same question by its own rule (carried_source)."""
    if is_carried(it):
        return carried_source(cfg, it)[:2]
    a = local_path(cfg, it)
    b = bundled_ours(it)
    best, bv = None, ""
    for p in (b, a):
        if p and os.path.isfile(p):
            v = ours_version(p)
            if best is None or (v and newer_than(v, bv)):
                best, bv = p, v
    return best, bv


def ours_release(cfg, it, rel):
    """THE RELEASE WHOSE ONE FILE IS HERE ALREADY: of our own program, and of an item this app carries.

    The newest release of OUR OWN program this PC can give a console: its project's (`rel`), or the build
    this PC carries when that one is newer - or when the project could not be asked - as a release of its
    own, whose one file is here already (asset["here"]: download_asset copies it and fetches nothing).

    MEASURED on the first 4.0.0 test: the exe was 4.0.0, the project's newest release 3.99.5, and both
    consoles on 3.99.5 read "current" in the Updates list - while Send, which asks ours_source, would have
    sent 4.0.0. The same happens to an exe copied to a PC by hand, to one whose release answer is from
    before the exe updated itself, and to a PC with no internet.

    AN ITEM NOBODY PUBLISHES HAS ONLY THIS ONE (`bundled` "carried/...", 4.0.0): the newer of the copy in the
    folder and the one inside this app, so a console behind either is offered it. `carried` says so and
    `older` names the sha256 of the copy it beats - the only bytes that may read as "published again under
    the same version", because nothing here can date any other."""
    it, older = it or {}, None
    if is_carried(it):
        src, v, older = carried_source(cfg, it)
    elif not it.get("ours"):
        return rel
    else:
        src, v = ours_source(cfg, it)
    if not src or not v:
        return rel
    rel = rel or {}
    tag = "" if rel.get("error") else str(rel.get("tag") or "")
    if tag and not newer_than(v, tag):
        return rel
    try:
        a = {"name": os.path.basename(src), "size": os.path.getsize(src), "url": "", "here": src,
             "digest": "sha256:" + sha256_cached(src)}
    except OSError:
        return rel
    out = {"repo": rel.get("repo") or it.get("repo") or "", "tag": "v" + v.lstrip("vV"), "url": "",
           "published": "", "prerelease": False, "assets": [a], "here": True}
    if older is not None:
        out.update(carried=True, older=older)
        if src == seed_source(it):
            # ITS OWN RELEASE'S NAME, not the one it has inside this app: LeonidaLoader_v0.5b.elf
            a["name"] = _drop_name(it).replace("v*", re.sub(r"-[0-9]+\Z", "", out["tag"])) or a["name"]
    return out


def taken_facts_for(cfg, tid, plat, items=None):
    """{tag, sha, eboot} for the catalogue homebrew row of `tid` on this PC, or None (B2's fallback
    at a verdict whose queue-time facts were lost to a PC restart). The tag only where it is
    proven for these bytes: the sha this PC has proven, or a folder app's own release note."""
    want = str(tid or "").strip().upper()
    plat = str(plat or "").upper()
    if not want:
        return None
    for it in (items or []):
        if (it.get("kind") != "homebrew" or str(it.get("platform") or "").upper() != plat
                or str(it.get("title_id") or "").upper() != want):
            continue
        lp = local_path(cfg, it)
        if not lp:
            return None
        if os.path.isdir(lp):
            eb = os.path.join(lp, "eboot.bin")
            esha = sha256_cached(eb) if os.path.isfile(eb) else ""
            note = read_release_doc(lp)
            tag = str(note.get("tag") or "") if it.get("version_from") == "release" else ""
            return {"tag": tag or (str(it.get("version") or "")
                                   if it.get("version_from") == "release" else ""),
                    "sha": str(note.get("sha256") or ""), "eboot": esha}
        try:
            psha = sha256_cached(lp)
        except OSError:
            return None
        kv = (known_versions().get(psha) or {}).get("version") or ""
        return {"tag": str(kv), "sha": psha, "eboot": ""}
    return None


def helper_deliveries(cfg, item):
    """[(helper file, stem, proc)]: each helper ELF beside an app, with the name it lands under.

    A helper extra's `stem` when the catalogue gives one (XPSemu's is published as the generic
    helper.elf), else the stem of its own name - the console lane's rule (F2)."""
    extras = [x for x in ((item or {}).get("extras") or [])
              if isinstance(x, dict) and str(x.get("ext") or ".elf").lower() == ".elf"
              and not x.get("place")]
    out = []
    for h in helper_files(cfg, item):
        low = h["name"].lower()
        ex = next((x for x in extras if str(x.get("asset") or "").lower()
                   and str(x.get("asset")).lower() in low), None)
        if ex and ex.get("stem"):
            st = proc_stem(str(ex["stem"]) + ".elf")
        else:
            st = proc_stem(h["name"])
        out.append((h, st, str((ex or {}).get("proc") or "")))
    return out


def console_homebrew_path(item):
    fname = item.get("file") or os.path.basename(item.get("path") or "")
    return "%s/%s" % (CONSOLE_HOMEBREW_DIR, fname)


def seed_homebrew(bridge, cfg, item, log=None, progress=None):
    """Copy a homebrew package onto the console's own disk, once.

    This is what makes requirement 7 true in the only way the arithmetic allows: the packages are
    264 MB and cannot ride inside an ELF that is loaded into RAM, but they can sit in the console's
    own data folder for ever. Once seeded, the console installs them with every PC switched off,
    because pkgfile_path_allowed() already accepts /data/...*.pkg and serves it to the installer
    over loopback.
    """
    say = log or (lambda m: None)
    src = local_path(cfg, item)
    if not src:
        return False, "That file is not on this PC."
    dest = console_homebrew_path(item)
    size = os.path.getsize(src)
    if size_can_vouch(item) and console_file_size(bridge, dest) == size:
        return True, "Already on the console."
    try:
        with io.open(src, "rb") as f:
            ok = bridge.fs_write(dest, f, size=size, timeout=3600)
    except Exception as e:
        return False, "The copy did not finish (%s)." % e.__class__.__name__
    if not ok:
        return False, refusal_text(ok) or "The copy did not finish."
    say("[payloads] seeded %s (%d bytes)" % (dest, size))
    return True, "Copied to the console."


# --------------------------------------------------------------------------- #
# upstream releases                                                             #
# --------------------------------------------------------------------------- #
def gh_token(cfg):
    """A GitHub token, if the owner has given us one. "" is the normal answer.

    IT IS ONLY EVER NEEDED FOR A REPOSITORY THAT IS NOT PUBLIC, which right now is ours: the app's
    own releases are private while they are being prepared, and api.github.com answers 404 to an
    unauthenticated request for a private repository - indistinguishable from "this project has no
    releases". Every third-party upstream in curated.json is public and needs none of this.

    Read from config (`updates.github_token`) or the environment, never written anywhere, never
    logged, and never sent to any host but api.github.com / objects.githubusercontent.com.
    """
    t = ""
    try:
        t = str(((cfg or {}).get("updates") or {}).get("github_token") or "").strip()
    except Exception:
        t = ""
    return t or str(os.environ.get("PMS_GITHUB_TOKEN") or "").strip()


def source_key(item):
    """The cache key for a non-GitHub source, or "".

    Deliberately the same string the console uses - "direct:<index>|<pattern>" - because the page
    hands this key to /api/payloads/upstream on a console with no PC, and one spelling of it means
    the two cannot disagree about what was checked.
    """
    idx = str((item or {}).get("source_index") or "").strip()
    pat = str((item or {}).get("source_match") or "").strip()
    if not idx or not pat or (item or {}).get("local_only"):
        return ""
    if not idx.startswith(("http://", "https://")) or not pat.startswith("/") or ".." in pat:
        return ""
    return "direct:%s|%s" % (idx, pat)


# PKG-ZONE'S OWN CATALOGUE (4.0.0, CONTRACT E7.5; curated `source_api: "pkg-zone"`). Its details pages
# are written by a script now, so the version no longer stands in the page's text; the JSON the
# page itself reads says it, with the exact size of every build:
#   {"items": [{"titleId": "ITEM00001", "latest": {"ps5": {"version": "1.14"}},
#               "releases": [{"console": "ps5", "version": "1.14", "size": 62849024, "active": true}]}]}
# The consoles know it by the index's path (their key is the same "direct:<index>|<pattern>" string),
# so this PC takes either word.
PKG_ZONE_PATH = "/api/v1/catalog"
_PZ_PAT_RE = re.compile(r"/download/(ps4|ps5)/([A-Za-z0-9]{1,39})/", re.I)
_PZ_VER_RE = re.compile(r"[A-Za-z0-9._-]+")
_pz_lock = threading.Lock()
_pz_memo = {}                       # index -> (when, body, None) or (when, "", the NetError)
PZ_MEMO_S = 60.0                    # one catalogue answers for every entry that names it
PZ_AGAIN_S = 5.0                    # ...and a press, or a host that did not answer, is asked again after this


def is_pkg_zone(item, idx=""):
    """Is this entry's index pkg-zone's JSON catalogue, rather than a page with links on it?"""
    if str((item or {}).get("source_api") or "").strip().lower() == "pkg-zone":
        return True
    try:
        return urllib.parse.urlsplit(str(idx or (item or {}).get("source_index") or "")).path \
            == PKG_ZONE_PATH
    except ValueError:
        return False


def pkg_zone_pick(doc, pattern):
    """(version, size, error) of one download in pkg-zone's catalogue - server.c direct_latest's rule.

    The entry is the one whose titleId IS the id in the pattern (/download/<ps4|ps5>/<ID>/), never one
    that begins alike (LAPY20011, PS5 only, is listed right before LAPY20009) - the first of them with a
    build for this console, should two carry one id. Its version is
    latest.<console>.version, else that console's ACTIVE release, else its highest by the version
    rule; its size that release's own `size` (the active row's when two rows carry one version), 0
    when it states none. "latest" is an alias and no version. `error` is the console's sentence when
    there is nothing to take, "" otherwise."""
    m = _PZ_PAT_RE.fullmatch(str(pattern or ""))
    if not m:
        return "", 0, "that download is not one the catalogue can name"
    plat, ident = m.group(1).lower(), m.group(2).lower()
    rows = doc.get("items") if isinstance(doc, dict) else None
    ents = [r for r in (rows if isinstance(rows, list) else [])
            if isinstance(r, dict) and _s(r.get("titleId")).lower() == ident]
    for ent in ents:
        ver, size = _pkg_zone_build(ent, plat)
        if ver:
            return ver, size, ""
    return "", 0, ("that catalogue lists no version of this download for this console" if ents
                   else "that catalogue does not list this download")


def _pkg_zone_build(ent, plat):
    """(version, size) of the build one of pkg-zone's entries has for that console; ("", 0) for none."""
    lat = ent.get("latest")
    lat = lat.get(plat) if isinstance(lat, dict) else None
    ver = _s(lat.get("version")).strip() if isinstance(lat, dict) else ""
    mine = []
    for r in (ent.get("releases") if isinstance(ent.get("releases"), list) else []):
        if isinstance(r, dict) and _s(r.get("console")).lower() == plat and _s(r.get("version")).strip():
            mine.append((_s(r.get("version")).strip(), max(0, _int(r.get("size"))),
                         r.get("active") is True))
    size = 0
    if ver:
        same = [r for r in mine if r[0] == ver]
        hit = next((r for r in same if r[2]), same[0] if same else None)
        size = hit[1] if hit else 0
    elif mine:
        best = next((r for r in mine if r[2]), None)
        if best is None:
            for r in mine:
                if best is None or version_cmp(r[0], best[0]) == 1:
                    best = r
        ver, size = best[0], best[1]
    if not ver or ver.lower() == "latest" or not _PZ_VER_RE.fullmatch(ver):
        return "", 0
    return ver, size


def direct_latest(item, timeout=12.0, force=False, max_age=None):
    """The newest build a project offers on its OWN page, in github_latest()'s shape.

    A removed entry is why this exists - the owner's word was that its updates came from
    pkg-zone rather than from GitHub - and Itemzflow and PS4-Xplorer are why it stays: both are
    published the same way, and Itemzflow with a separate link per console.
    GitHub, and pkg-zone publishes one link per console -

        https://pkg-zone.com/download/ps4/ITEM00001/2.1.6  ->  PS4_ITEM00001_v2.1.6.pkg
        https://pkg-zone.com/download/ps5/ITEM00001/2.1.6  ->  PS5_ITEM00001_v2.1.6.pkg

    THE PATTERN IS THE WHOLE PARSER, exactly as in the console's copy: the link prefix is searched
    for as plain text and whatever follows it up to a delimiter is the version. No HTML is
    interpreted - this has to survive a page redesign rather than be clever about one. A link
    reading "latest" is skipped: it is an alias, and recording it as the version taken would mean
    every later check compared "latest" with "latest" and never saw a new release again.

    NEWEST BY NUMBER, not by position. pkg-zone lists newest first today; so did GitHub's
    /releases until it did not, and that cost this project a release.

    ONLY THE DETAILS PAGE IS EVER READ HERE. Every request to one of that site's /download/ links
    counts as a download on its public counter - a HEAD and a one-byte range included, measured -
    so nothing probes them: the link is used once, when the owner asks for the file.

    NO PUBLISHED CHECKSUM, and that is stated rather than hidden: the page states no size and no
    hash, so the asset carries size 0 and the download is checked against its own Content-Length
    and against the first bytes a package has to begin with (see download_asset). Pkg-zone's own JSON
    catalogue (4.0.0, is_pkg_zone / pkg_zone_pick) does state the size, and the asset carries it.

    TWELVE SECONDS, NOT TWENTY. Twenty was chosen for the one good reply that was once measured
    at 18.5 s - and measured again with the host not answering at all, it meant a pressed "Check
    for updates" sat at Working for forty-five seconds: this lane's wait, then Windows' own
    stack's, for each of three entries. A reply that slow is now a miss, and a miss costs
    nothing: the last good answer is kept and shown (_cache_store), and the host is asked again
    in five minutes.
    """
    key = source_key(item)
    if not key:
        return {"error": "no upstream", "error_code": "no-upstream"}
    idx, pat = key[len("direct:"):].split("|", 1)
    hit = _cache_fresh(key, force, max_age)
    if hit is not None:
        return hit
    with _key_lock(key):
        return _direct_latest_ask(item, key, idx, pat, timeout, force)


def _direct_latest_ask(item, key, idx, pat, timeout, force):
    """direct_latest's one request, made while holding that source's lock."""
    hit = _cache_just_asked(key)
    if hit is not None:
        return hit
    now = time.time()
    host = netlane.host_of(idx)
    out = {"at": now, "repo": key, "url": idx, "host": host, "lane": "direct"}
    pz = is_pkg_zone(item, idx)
    if pz:
        # ONE CATALOGUE, SEVERAL ENTRIES: ITEM00001 for both consoles and LAPY20009 are read out of the
        # same body, so a sweep asks the host for it once.
        with _pz_lock:
            return _direct_latest_read(item, key, idx, pat, timeout, force, out, host, pz)
    return _direct_latest_read(item, key, idx, pat, timeout, force, out, host, pz)


def _direct_latest_read(item, key, idx, pat, timeout, force, out, host, pz):
    """_direct_latest_ask's body: read the index (a page, or pkg-zone's JSON) and choose the build."""
    try:
        # A FEW MORE TRIES, AND ONLY FOR THE ONE FAILURE THEY CAN CURE. Measured on pkg-zone: every
        # URL on the host answering 500 with a 6,609-byte error page, then 200 200 200 200 on the
        # same page, then 500 500 200 200 200 200 within one minute - it flaps, in bursts that
        # outlasted the four tries this used to make (four in a row over 7.6 seconds). A page that
        # will not load, a name that will not resolve and a certificate that will not verify are
        # not cured by asking again, and used to cost seven seconds to say the same thing four
        # times. This host has no allowance to protect, so the flap is waited out.
        # HOW LONG DEPENDS ON WHO IS WAITING. A press (force) is somebody watching one row and is
        # given six tries; a sweep of every project is given three, because it asks about this
        # host two or three times in a row and a burst would otherwise cost a minute of a panel
        # that is waiting on all of them.
        body, last = "", None
        tries = 6 if force else 3
        memo = _pz_memo.get(idx) if pz else None
        if memo and time.time() - memo[0] < (PZ_AGAIN_S if force or memo[2] else PZ_MEMO_S):
            body, last, tries = memo[1], memo[2], 0
        for attempt in range(tries):
            try:
                raw, _h = _net_get(idx, None, timeout, max_bytes=2 << 20)
                body = raw.decode("utf-8", "replace")
                last = None
                break
            except netlane.NetError as e:
                last = e
                if not (e.kind.startswith("http-5") and attempt < tries - 1):
                    break
                time.sleep(1.5 + attempt)
        if pz and tries:
            # WHAT THE HOST SAID, GOOD OR BAD, IS THE NEXT ENTRY'S ANSWER TOO: three entries waiting out a
            # host that is down one after another would take three times as long to say so.
            _pz_memo[idx] = (time.time(), body, last)
        if last is not None:
            raise last
        best, size, none = "", 0, "that page lists no version of this download"
        if pz:
            try:
                doc = json.loads(body)
            except ValueError:
                _pz_memo.pop(idx, None)                 # not the catalogue: never kept for the next entry
                raise
            best, size, none = pkg_zone_pick(doc, pat)
        for m in (() if pz else re.finditer(re.escape(pat) + r"([A-Za-z0-9._-]+)", body)):
            ver = m.group(1)
            if ver.lower() == "latest":
                continue
            if not best or version_tuple(ver) > version_tuple(best):
                best = ver
        if not best:
            out["error"] = none
            out["error_code"] = "no-asset"
        else:
            # The name the file lands under. The URL's own tail is the VERSION, and both console
            # fetch routes fall back to the URL tail when no name is given - a file called
            # "1.10.0" is then refused by the installer for not ending .pkg. The pattern names the
            # platform and the id, so the name is built from those, and it is the same rule the
            # console's copy of this uses.
            parts = [x for x in pat.split("/") if x]
            plat = parts[1].upper() if len(parts) > 1 else ""
            ident = parts[2] if len(parts) > 2 else ""
            name = ("%s_%s_v%s.pkg" % (plat, ident, best)) if (plat and ident) else (best + ".pkg")
            out["tag"] = best
            out["published"] = ""
            out["prerelease"] = False
            out["stable_tag"] = best
            # (pkg-zone states the build's exact size, and the download is held to it; a page states none)
            out["assets"] = [{"name": name, "size": size, "digest": "",
                              "url": idx.split("/")[0] + "//" + idx.split("/")[2] + pat + best,
                              "api_url": ""}]
    except netlane.NetError as e:
        # "HTTP 500" stays spelled the way it always was; everything else is the transport's own
        # word for what happened, with the line that says why kept for the log.
        out["error"] = ("HTTP %d" % e.status) if e.status else e.kind
        out["error_code"] = e.kind
        out["detail"] = e.detail
        _net_log("page", host, e)
    except Exception as e:
        out["error"] = e.__class__.__name__
        out["error_code"] = "bad-reply"
    return _cache_store(key, out)


def upstream_name(item):
    """What to CALL this item's upstream in a sentence the owner reads.

    "Could not reach GitHub" about a project that does not publish on GitHub is the kind of
    message that sends somebody looking in the wrong place, so the host is named from the source
    the catalogue actually points at.
    """
    idx = str((item or {}).get("source_index") or "")
    if idx:
        try:
            return idx.split("/")[2]
        except Exception:
            return "that download page"
    return "GitHub"


def upstream_refusal(item, rel):
    """(sentence, error_code, http status) for an upstream answer that carries no usable release.

    ONE SENTENCE USED TO COVER TWELVE CAUSES: "Could not reach GitHub (X)." was printed for a rate
    limit, for a project that has simply published nothing, for a repository this address cannot
    see, for a missing root certificate, a dead DNS, a refused connection and a timeout - and X
    was a Python class name. Three of those are not "could not reach" at all: GitHub was reached
    and gave an answer.

    The code travels with the sentence. The page prints its own translation for a code it knows
    (the consoles and the page's own reader have used "no releases" and "rate-limited" all along,
    which is why the PC lane was the only one whose errors were English in every language) and
    falls back to this sentence for one it does not.
    """
    code = str((rel or {}).get("error_code") or "")
    err = str((rel or {}).get("error") or "")
    if not code:
        code = {"no releases": "no-releases", "not visible": "not-visible",
                "rate-limited": "rate-limited", "no upstream": "no-upstream"}.get(err, "")
    host = str((rel or {}).get("host") or "") or upstream_name(item)
    title = (item or {}).get("title") or (item or {}).get("id") or "This project"
    if (rel or {}).get("tags_only") and (rel or {}).get("tag"):
        # NOT A FAILURE OF OURS, AND NOT AN EMPTY PROJECT: the version is right there, and what is
        # missing is a file attached to it. Naming the version is the whole difference between
        # "this is broken" and "there is nothing to take yet".
        return ("%s is at %s, published as a tag with no file attached - its page has the download."
                % (title, rel.get("tag")), "tag-only", 404)
    if code == "no-releases":
        return "%s has published nothing to download yet." % title, code, 404
    if code == "no-stable":
        return ("%s has published only test builds lately, and this app waits for a full release."
                % title), code, 404
    if code == "not-visible":
        return ("%s's releases cannot be seen from here - the project may have moved or been "
                "made private." % title), code, 404
    if code == "no-upstream":
        return "There is no upstream recorded for this one.", code, 400
    if code == "no-asset":
        return "%s lists no download for this console right now." % host, code, 404
    if code == "rate-limited":
        when = ""
        try:
            at = int((rel or {}).get("retry_after") or 0)
            if at > time.time():
                when = " until %s" % time.strftime("%H:%M", time.localtime(at))
        except (TypeError, ValueError):
            when = ""
        return ("GitHub's hourly limit for this address is used up%s." % when), code, 429
    if code == "bad-reply":
        return "%s answered with something this app could not read." % host, code, 502
    if code:
        return netlane.sentence(code, host) + ".", code, 502
    return "Could not reach %s (%s)." % (host, err or "no answer"), "unreachable", 502


def upstream_latest(item, force=False, token="", max_age=None):
    """What this item's upstream has published, whichever kind of upstream it is.

    A DIRECT SOURCE WINS over `repo`. `repo` stays on an entry that has one - it is shown on the
    tile, and curated.json is explicit that the upstream is visible precisely so that pointing an
    updater at the wrong fork is fixable rather than silent - but when the catalogue says the
    builds come from somewhere else, that is where they come from.
    """
    return upstream_lanes(item, force=force, token=token, max_age=max_age)[0]


def upstream_lanes(item, force=False, token="", max_age=None):
    """(answer, tried) - the first of this item's sources that HAS A FILE FOR IT, best first.

    ONE SOURCE WAS ONE POINT OF FAILURE. FPKGi was moved to its project's own page, which answers
    500 in bursts longer than any sensible retry (measured: four in a row over 7.6 seconds, and
    one good reply that took 18.5), and the entry still named the GitHub project that publishes
    the very same bytes - with a checksum, which the page does not. The lane ended at "Could not
    reach pkg-zone.com (HTTP 500)" with the answer one field away.

    So every source the entry names is a lane, in the order the entry means them: the project's
    own page first when it has one (the owner's word is that this is where its builds come from),
    then the GitHub project. A lane wins when it answered AND pick_asset() finds this item's file
    in what it said - a release with nothing attached is an answer, and not a download. When none
    wins, the FIRST lane's answer is what is reported, because that is the source the entry says
    the thing comes from and the sentence should name it.

    `tried` is [(lane, error-or-"no file")...] for the ones that did not win, so the caller can
    say what was tried without asking again.
    """
    lanes = []
    if source_key(item):
        lanes.append("direct")
    repo = str((item or {}).get("repo") or "").strip()
    # A LOCAL-ONLY ITEM HAS NO UPSTREAM (4.0.0, CONTRACT F6), whatever else a row of it may say.
    if repo and not (item or {}).get("local_only"):
        lanes.append("github")
    if not lanes:
        return {"error": "no upstream", "error_code": "no-upstream"}, []
    first, tried = None, []
    for lane in lanes:
        if lane == "direct":
            rel = direct_latest(item, force=force, max_age=max_age)
        else:
            rel = github_latest(repo, force=force, token=token, max_age=max_age)
            if (item or {}).get("stable_only"):
                rel = _stable_of(rel, repo, token)
        if not rel.get("error") and pick_asset(rel, item):
            if rel.get("lane") != lane:
                rel = dict(rel)
                rel["lane"] = lane
            return rel, tried
        # THE NEWEST RELEASE HAS NO FILE FOR IT: the newest one before it that does (F3).
        if not rel.get("error") and lane == "github":
            back = walk_back(rel, item, repo)
            if back is not None:
                return back, tried
        tried.append((lane, rel.get("error") or "no file"))
        if first is None:
            first = rel
    return first, tried


def release_known(item):
    """THE RELEASE THIS PC HAS READ OF AN ITEM'S PROJECT ALREADY - the first of its lanes with a file for it - or None: nothing
    is asked for here. What a press decides by is what this PC knows; looking is the Updates list's."""
    it = item or {}
    repo = str(it.get("repo") or "").strip().strip("/")
    if it.get("local_only"):
        return None
    base = (STABLE_KEY if it.get("stable_only") else "") + repo if repo else ""
    with _rel_lock:
        rows = [_rel_cache.get(k) for k in (source_key(it), base and base + "|auth", base) if k]
    return next((r for r in rows if isinstance(r, dict) and not r.get("error") and r.get("tag")
                 and pick_asset(r, it)), None)


# ONLY A FULL RELEASE (4.0.0, CONTRACT E1 `stable_only`): the newest one that is NOT marked pre-release,
# for a project that publishes its test builds in the same list (PSWloader: seven betas over v1.3.1).
# Kept under its own key, "stable:<owner>/<name>" - the key the page and a console ask for it by, so
# this PC's release reader (/api/payloads/release) answers it out of the same cache.
STABLE_KEY = "stable:"


def _gh_full_release(repo, timeout, token=""):
    """The project's newest FULL release as one row of `older` ({tag, assets, published, url, linked}), or
    None when it has none: GitHub's /releases/latest, which is defined as "the newest that is neither a
    pre-release nor a draft" - wrong for every other question this module asks (see _gh_api_latest), and
    exactly this one. Raises netlane.NetError, with `host` the one that was asked."""
    hdrs = {"Accept": "application/vnd.github+json", "User-Agent": "PKG-MUTANT-SHOP"}
    if token:
        hdrs["Authorization"] = "Bearer " + token
    try:
        raw, _h = _net_get("%s/repos/%s/releases/latest" % (_gh_api_base(), repo), hdrs, timeout)
    except netlane.NetError as e:
        if e.kind == "http-404":
            return None
        e.host = netlane.host_of(_gh_api_base())
        raise
    j = json.loads(raw.decode("utf-8", "replace"))
    tag = str(j.get("tag_name") or "").strip()
    if not tag or j.get("prerelease") or j.get("draft"):
        return None
    return dict({"tag": tag, "assets": _api_assets(j), "published": str(j.get("published_at") or "")[:10],
                 "url": str(j.get("html_url") or ""), "linked": linked_assets(j.get("body") or "", repo)},
                **_notes_of(j.get("body")))


def stable_release(rel, repo="", timeout=10.0, token=""):
    """github_latest()'s answer, narrowed to full releases: the newest that is not a pre-release among
    the ten releases it read, with only full releases behind it (so walk_back walks nothing else).

    The API lane lists the older releases with their files; github.com's page lists their tags only,
    and the files of the one chosen are fetched here. TEN TEST BUILDS MAY BE NEWER THAN THE RELEASE THE
    PROJECT CALLS ITS LATEST (PSWloader's newest seven were, on one day): when none of the ten is a full
    release the project's latest full one is asked for once more (_gh_full_release), and only when
    there is none is the answer error_code "no-stable" - never the newest test build. An error, and a
    project that publishes by tag alone, pass through. Raises netlane.NetError when what is missing
    cannot be read."""
    if not isinstance(rel, dict) or rel.get("error") or rel.get("tags_only"):
        return rel

    def full(rows):
        return [o for o in rows if isinstance(o, dict) and o.get("tag") and not o.get("prerelease")]

    older, tags = rel.get("older"), rel.get("older_tags")
    out = dict(rel)
    # WHICH DAY EACH TEST BUILD IS OF, for a copy held under such a name (held_day).
    out["pre"] = dict((str(o["tag"]), str(o.get("published_at") or o.get("published") or "")[:10])
                      for o in [rel] + list(tags or older or [])
                      if isinstance(o, dict) and o.get("tag") and o.get("prerelease"))
    if older is not None:
        out["older"] = full(older)
    if tags is not None:
        out["older_tags"] = full(tags)
    if not rel.get("prerelease"):
        return out
    behind = full(tags if tags else (older or []))
    held = None
    if not behind:
        held = _gh_full_release(repo, timeout, token) if repo else None
        if held is None:
            return {"at": rel.get("at"), "repo": rel.get("repo") or repo, "error": "no stable release",
                    "error_code": "no-stable", "host": netlane.host_of(_gh_web_base())}
    else:
        o = behind[0]
        held = next((x for x in full(older or []) if x["tag"] == o["tag"]), None)
    if held is None:
        raw, _h = _net_get("%s/%s/releases/expanded_assets/%s"
                           % (_gh_web_base(), repo, o.get("tag_enc") or ""), None, timeout,
                           max_bytes=2 << 20)
        held = {"tag": o["tag"], "assets": web_release_assets(raw.decode("utf-8", "replace"),
                                                              _gh_web_base()),
                "published": str(o.get("published_at") or "")[:10],
                "url": "%s/%s/releases/tag/%s" % (_gh_web_base(), repo, o.get("tag_enc") or "")}
    out.update(tag=held["tag"], assets=list(held.get("assets") or []), prerelease=False,
               published=(held.get("published") or str(held.get("published_at") or "")[:10]),
               url=held.get("url") or rel.get("url") or "", linked=list(held.get("linked") or []),
               stable_tag=held["tag"],
               # (4.0.3: ITS OWN NOTES, never the pre-release's it was read beside - "" where nothing read them)
               notes=str(held.get("notes") or ""), fw_said=str(held.get("fw_said") or ""))
    for k in ("older", "older_tags"):
        if out.get(k) is not None:
            out[k] = [x for x in out[k] if x["tag"] != held["tag"]]
    return out


def _stable_of(rel, repo, token=""):
    """stable_release() of an answer just read, remembered under its own key for as long as that answer
    stands - so the page lane's extra request is made once per release list, never once per row."""
    if not isinstance(rel, dict) or rel.get("error"):
        return rel
    key = STABLE_KEY + repo + ("|auth" if token else "")
    at = rel.get("at")
    with _rel_lock:
        c = _rel_cache.get(key)
    # A REQUEST THAT FAILED IS NOT MADE AGAIN BY THE NEXT ROW, nor by the next look at the panel: it waits as
    # long as any other failure does, unless the project's list was read again since.
    tried = max(float((c or {}).get("at") or 0) if (c or {}).get("error") else 0.0,
                float((c or {}).get("tried_at") or 0))
    if c and at and tried >= float(at) and time.time() - tried < RETRY_S:
        return c
    if c and at and c.get("raw_at") == at and c.get("raw_tag") == rel.get("tag"):
        # ...and the raw answer may have gone stale since (a failed refresh keeps `at`): say so too.
        late = dict((k, rel[k]) for k in ("stale", "tried_at", "last_error", "last_error_code",
                                          "last_error_host") if k in rel)
        return dict(c, **late) if late else c
    try:
        out = stable_release(rel, repo, token=token)
    except netlane.NetError as e:
        host = getattr(e, "host", "") or netlane.host_of(_gh_web_base())
        _net_log("releases", host, e)
        return _cache_store(key, {"repo": repo, "error": e.kind, "error_code": e.kind, "host": host,
                                  "detail": e.detail, "retry_after": str(getattr(e, "retry_at", "") or "")})
    except Exception as e:                                  # a page that changed shape
        return _cache_store(key, {"repo": repo, "error": e.__class__.__name__,
                                  "error_code": "bad-reply",
                                  "host": netlane.host_of(_gh_web_base())})
    out = dict(out, raw_at=at, raw_tag=rel.get("tag"))
    if at:
        with _rel_lock:
            _rel_cache[key] = out
        _cache_save()
    return out


def walk_back(rel, item, repo="", timeout=10.0):
    """The newest OLDER release that has this item's file, as an answer, or None (CONTRACT F3).

    Marked `walked_from` with the newest tag, so a row can say it is not the newest release. From
    the API lane's `older` list, which arrives with the newest; the page lane (github.com) lists
    the older tags only, and their files are fetched here, a few at most and once - each answer is
    kept in the cached release."""
    older = rel.get("older")
    if older is None and rel.get("older_tags") and repo:
        older = []
        for o in (rel.get("older_tags") or [])[:3]:
            try:
                raw, _h = _net_get("%s/%s/releases/expanded_assets/%s"
                                   % (_gh_web_base(), repo, o.get("tag_enc") or ""), None,
                                   timeout, max_bytes=2 << 20)
                assets = web_release_assets(raw.decode("utf-8", "replace"), _gh_web_base())
            except Exception:
                break
            older.append({"tag": o.get("tag") or "", "assets": assets,
                          "prerelease": bool(o.get("prerelease")),
                          "published": str(o.get("published_at") or "")[:10],
                          "url": "%s/%s/releases/tag/%s" % (_gh_web_base(), repo,
                                                            o.get("tag_enc") or "")})
        try:
            rel["older"] = older                 # the cached answer keeps what was fetched
        except Exception:
            pass
    for o in (older or []):
        if not isinstance(o, dict) or not o.get("tag"):
            continue
        cand = dict(rel)
        cand.pop("older", None)
        cand.pop("older_tags", None)
        cand.update(tag=o["tag"], assets=list(o.get("assets") or []),
                    prerelease=bool(o.get("prerelease")), published=o.get("published") or "",
                    url=o.get("url") or rel.get("url") or "", linked=[],
                    walked_from=rel.get("tag") or "", lane="github",
                    # (4.0.3: never the newest release's notes - its own range where the list carried its notes)
                    notes="", fw_said=str(o.get("fw_said") or ""))
        if pick_asset(cand, item):
            return cand
    return None


def set_cache_dir(folder):
    """Keep what the projects have released between runs, in `folder`. Loads what is there.

    THE CACHE WAS A DICT IN MEMORY. Every restart of the app - including the one it performs on
    itself after taking an update - forgot every answer and asked GitHub about every project
    again, from an allowance of sixty an hour that the consoles and the page's own browser draw
    on too. Kept on disk, a restart costs nothing, and a PC that cannot reach GitHub right now
    still knows what it knew this morning.
    """
    if not folder:
        return
    path = os.path.join(folder, RELEASE_CACHE_NAME)
    _rel_cache_file[0] = path
    try:
        with io.open(path, encoding="utf-8") as f:
            doc = json.load(f)
        rows = doc.get("releases") if isinstance(doc, dict) else None
        if isinstance(rows, dict):
            with _rel_lock:
                for k, v in rows.items():
                    if isinstance(v, dict) and k not in _rel_cache:
                        _rel_cache[k] = v
    except Exception:
        pass                                    # no file yet, or an unreadable one: start empty


def _cache_save():
    path = _rel_cache_file[0]
    if not path:
        return
    try:
        with _rel_lock:
            # Never the token-authenticated answers: a private repository's release list does not
            # belong in a file beside the app.
            rows = dict((k, v) for k, v in _rel_cache.items() if not k.endswith("|auth"))
        tmp = path + ".part"
        with io.open(tmp, "w", encoding="utf-8") as f:
            f.write(json.dumps({"schema": 1, "releases": rows}, sort_keys=True))
        os.replace(tmp, path)
    except Exception:
        pass                                    # a cache that cannot be written is only slower


_ask_locks_lock = threading.Lock()
_ask_locks = {}


def _key_lock(key):
    """One lock per upstream, so two callers asking about one project make ONE request.

    The update sweep asks about every item at once, and several items share a project (one
    release supplies both consoles' builds of ftpsrv). The second caller waits for the first and
    then reads what it stored.
    """
    with _ask_locks_lock:
        lk = _ask_locks.get(key)
        if lk is None:
            lk = _ask_locks[key] = threading.Lock()
        return lk


def _cache_just_asked(key, within=5.0):
    """What was stored for `key` a moment ago, whatever it says - or None."""
    with _rel_lock:
        c = _rel_cache.get(key)
    if not c:
        return None
    at = max(float(c.get("at") or 0), float(c.get("tried_at") or 0))
    return c if (time.time() - at) < within else None


def sweep_upstreams(items, force=False, token="", deadline=25.0, workers=6, max_age=None, ages=None):
    """upstream_lanes() for every item at once. Returns a list of answers, in the items' order.

    `max_age` is how old a cached answer may be and still be used (3.99.5, CONTRACT E6: an hour
    with a GitHub token, two without, from the Updates sweep); None keeps the six-hour default.
    The rate-limit back-off is the cache's own and is unchanged. `ages` (4.0.3), a list beside
    `items`, gives one item another: what a console's firmware hides is only asked so a release
    made for it is noticed, and six hours is soon enough for that (server.py's fw-now rows) - so an
    item given an age of its own is never forced, not by a forced sweep either: each would cost a
    request of GitHub's sixty-an-hour anonymous allowance per Check, for nothing anybody asked.

    ONE AFTER ANOTHER, THE SWEEP COULD NOT FINISH. Each project was asked in turn with its own
    timeout, so a line that was merely slow turned "check for updates" into minutes - longer than
    the page was prepared to wait, which then said "That did not work" while the sweep carried on
    behind it. Asked together, the sweep takes as long as the slowest answer, and `deadline` is
    the whole budget: a project that has not answered by then is reported as not having answered
    (its thread finishes in the background and the cache has the answer next time).
    """
    out = [None] * len(items)
    todo = list(enumerate(items))
    lock = threading.Lock()

    def work():
        while True:
            with lock:
                if not todo:
                    return
                i, it = todo.pop(0)
            own = isinstance(ages, (list, tuple)) and i < len(ages) and ages[i] is not None
            try:
                out[i] = upstream_lanes(it, force=force and not own, token=token,
                                        max_age=ages[i] if own else max_age)[0]
            except Exception as e:
                out[i] = {"error": e.__class__.__name__, "error_code": "bad-reply"}

    threads = [threading.Thread(target=work, daemon=True)
               for _ in range(max(1, min(workers, len(items))))]
    for t in threads:
        t.start()
    stop = time.time() + max(1.0, float(deadline))
    for t in threads:
        t.join(max(0.0, stop - time.time()))
    for i, it in enumerate(items):
        if out[i] is None:
            # STILL WAITING IS NOT "FAILED" WHEN THE ANSWER IS ALREADY KNOWN. The thread asking
            # about this one has not come back - a host that has stopped answering takes two
            # lanes' worth of timeout to say so - but what it said the last time it did answer is
            # right here, and that is what a row should show: the previous answer, marked as not
            # refreshed, rather than an error about a version nobody doubts.
            known = _last_good(it)
            if known is not None:
                known = dict(known)
                known["stale"] = True
                known["pending"] = True
                out[i] = known
            else:
                out[i] = {"error": "timeout", "error_code": "timeout",
                          "host": upstream_name(it), "pending": True}
    return out


def _last_good(item):
    """The newest answer already held for this item that names a file for it, or None."""
    keys = []
    k = source_key(item)
    if k:
        keys.append(k)
    repo = str((item or {}).get("repo") or "").strip()
    if repo:
        keys.append((STABLE_KEY + repo) if (item or {}).get("stable_only") else repo)
    with _rel_lock:
        cands = [_rel_cache.get(x) for x in keys]
    for c in cands:
        if c and not c.get("error") and pick_asset(c, item):
            return c
    return None


def _cache_fresh(key, force=False, max_age=None):
    """The cached answer for `key` when it is young enough to use without asking, else None."""
    if force:
        return None
    with _rel_lock:
        c = _rel_cache.get(key)
    if not c:
        return None
    age = time.time() - float(c.get("at") or 0)
    if c.get("error"):
        # An ANSWER ("nothing published", "not visible") is good for an hour; a FAILURE for five
        # minutes. They used to share the five, so a project with no releases was asked about
        # again on every check, for ever.
        ttl = ANSWER_TTL_S if c.get("error_code") in ("no-releases", "not-visible",
                                                      "no-asset", "no-stable") else RETRY_S
        return c if age < ttl else None
    if c.get("stale"):
        return c if (time.time() - float(c.get("tried_at") or 0)) < RETRY_S else None
    ttl = RELEASE_TTL_S if max_age is None else max_age
    # A TAGS-ONLY ANSWER IS THE SAME KIND OF FACT AS "NOTHING PUBLISHED" - it says there is no
    # release yet - and it was being kept like a real release, six hours and across restarts.
    # Crema went from tags to two real releases in two days (v03.16, then v03.30) and the panel
    # went on saying "published as a tag with no file attached" for hours after each. It gets the
    # same hour "no-releases" gets.
    if c.get("tags_only"):
        ttl = min(ttl, ANSWER_TTL_S)
    return c if age < ttl else None


def _cache_store(key, out):
    """Remember `out` for `key` and return what the caller should answer with.

    A FAILURE NEVER REPLACES A GOOD ANSWER. One bad reply used to overwrite a perfectly good
    six-hour entry, and every row in the drawer flipped to an error for five minutes - on a line
    that had only hiccupped. The last good answer is handed back instead, marked `stale` with the
    reason it could not be refreshed beside it, so the panel goes on showing what is true as far
    as anyone knows and can still say that it could not check.
    """
    now = time.time()
    with _rel_lock:
        prev = _rel_cache.get(key)
        definitive = out.get("error_code") in ("no-releases", "not-visible")
        if out.get("error") and not definitive and prev and not prev.get("error"):
            kept = dict(prev)
            kept["stale"] = True
            kept["tried_at"] = now
            kept["last_error"] = out.get("error")
            kept["last_error_code"] = out.get("error_code") or ""
            kept["last_error_host"] = out.get("host") or ""
            _rel_cache[key] = kept
            ans = kept
        else:
            out["at"] = now
            _rel_cache[key] = out
            ans = out
    if not out.get("error"):
        _cache_save()
    return ans


def _net_log(stage, host, e):
    """One line in pms.log for a network failure - the line that says WHY.

    The panel is given a sentence; this is where the transport's own words go. Until now a failed
    check wrote nothing anywhere, so a report from somebody else's PC could only be guessed at.
    """
    try:
        print("[net] %s %s via %s: %s (%s)%s" % (
            stage, host or "?", getattr(e, "lane", "") or "?", getattr(e, "kind", "?"),
            str(getattr(e, "detail", "") or "")[:200],
            ("  tried: " + " | ".join("%s=%s" % (a, b) for a, b, _c in e.tried))
            if len(getattr(e, "tried", []) or []) > 1 else ""))
    except Exception:
        pass


def _gh_api_base():
    return (os.environ.get("PMS_GITHUB_API") or "https://api.github.com").rstrip("/")


def _gh_web_base():
    return (os.environ.get("PMS_GITHUB_WEB") or "https://github.com").rstrip("/")


def _net_get(url, headers=None, timeout=10.0, max_bytes=8 << 20):
    """One GET -> (body bytes, response headers), or netlane.NetError.

    https goes down netlane, which is the whole point of it. Anything else is not the internet:
    the only plain-http addresses this module is ever given are a test double standing in for
    GitHub on 127.0.0.1 (PMS_GITHUB_API / PMS_GITHUB_WEB), and those are answered by urllib with
    the same error shape so the callers cannot tell the difference.
    """
    if str(url).startswith("https://"):
        r = netlane.open_url(url, headers, timeout, max_bytes=max_bytes)
        return r.body, r.headers
    hdrs = {"User-Agent": "PKG-MUTANT-SHOP"}
    hdrs.update(headers or {})
    req = urllib.request.Request(url, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(max_bytes), dict((k.lower(), v) for k, v in r.headers.items())
    except urllib.error.HTTPError as e:
        raise netlane._http_error(e.code, dict((k.lower(), v) for k, v in e.headers.items()),
                                  e.read(2048), "py")
    except Exception as e:
        raise netlane.NetError("connect", "%s: %s" % (netlane.host_of(url), e.__class__.__name__),
                               "py")


def _api_assets(x):
    """One release's files as api.github.com lists them ({name, size, url, api_url, digest})."""
    return [{"name": a.get("name"), "size": a.get("size"),
             "url": a.get("browser_download_url"), "api_url": a.get("url"),
             "digest": str(a.get("digest") or "").lower()}
            for a in (x.get("assets") or []) if a.get("name")]


# A RELEASE KEEPS WHAT ITS NOTES SAY (4.0.3): their text, cut to this many characters, and the PS5 firmware range they
# state (fw_from_notes) - read from the whole of them before the cut.
RELEASE_NOTES_MAX = 2000


def _notes_of(raw, html_=None):
    """{"notes", "fw_said"} of one release's notes - the API's markdown, or (`html_`) its block of github.com's page. HTML
    inside markdown (a table written as one) is read as a page's."""
    raw = str(raw or "")
    if html_ is None:
        html_ = bool(re.search(r"(?i)<\s*/?\s*(?:td|th|tr|table|br|p|li|div)\b", raw))
    text = release_notes_text(raw, html_=html_)
    return {"notes": text[:RELEASE_NOTES_MAX], "fw_said": fw_from_notes(text)}


def _gh_api_latest(repo, timeout, token):
    """The newest release, read from api.github.com. Raises _NoRelease or netlane.NetError."""
    hdrs = {"Accept": "application/vnd.github+json",
            # GitHub refuses a request with no User-Agent.
            "User-Agent": "PKG-MUTANT-SHOP"}
    if token:
        hdrs["Authorization"] = "Bearer " + token
    # NOT /releases/latest. GITHUB DEFINES THAT ENDPOINT AS "THE NEWEST RELEASE THAT IS NOT A
    # PRE-RELEASE", and the projects this panel tracks ship pre-releases as a matter of course.
    # Measured 2026-10-02: ShadowMountPlus had 1.7beta3 published while /releases/latest still
    # answered 1.7beta2, so the panel reported everything up to date and the owner could see the
    # newer build on the project's own page. That is the whole of "it is not picking up the latest
    # releases".
    raw, _h = _net_get("%s/repos/%s/releases?per_page=10" % (_gh_api_base(), repo), hdrs, timeout)
    doc = json.loads(raw.decode("utf-8", "replace"))
    rels = [x for x in doc if isinstance(x, dict) and not x.get("draft")] \
        if isinstance(doc, list) else []
    if not rels:
        # A repo can have tags and no releases at all. Say so plainly rather than reporting an
        # empty version that reads as "up to date".
        raise _NoRelease()
    # AND THE LIST IS NOT IN ORDER. Measured on drakmor/ShadowMountPlus on 2026-10-10: index [0]
    # was 1.7beta5 published at 16:12 and index [1] was 1.7-beta5fix1 published at 18:36 - two
    # hours newer, and the one GitHub itself badges as Latest. So the panel offered the wrong
    # release as the update. THE NEWEST BY WHEN IT WAS PUBLISHED, not by where it sits in the
    # list; published_at is null for a release that was never published, so created_at is the
    # fallback and the list position is the last resort - a stable sort, so equal timestamps
    # keep GitHub's own order rather than shuffling between calls.
    rels = sorted(rels,
                  key=lambda x: (str(x.get("published_at") or ""),
                                 str(x.get("created_at") or "")),
                  reverse=True)
    j = rels[0]
    # What the project itself calls stable, when it differs - so the panel can say which.
    _stable = next((x for x in rels if not x.get("prerelease")), None)

    return {
        # THE RELEASES BEHIND THE NEWEST, for a project whose newest has no file for this item
        # (3.99.5, CONTRACT F3): XCloud4 publishes a lab build as its own pre-release seconds before
        # the public one, so the newest can carry only the lab package. upstream_lanes walks back.
        "older": [{"tag": str(x.get("tag_name") or x.get("name") or "").strip(),
                   "assets": _api_assets(x), "prerelease": bool(x.get("prerelease")),
                   "published": str(x.get("published_at") or "")[:10],
                   "url": str(x.get("html_url") or ""),
                   # (4.0.3: the range its own notes state - a release walked back to is judged by its own words)
                   "fw_said": _notes_of(x.get("body"))["fw_said"]} for x in rels[1:10]],
        "lane": "api",
        "prerelease": bool(j.get("prerelease")),
        "stable_tag": str((_stable or {}).get("tag_name") or "").strip(),
        "tag": str(j.get("tag_name") or j.get("name") or "").strip(),
        "url": str(j.get("html_url") or ""),
        "published": str(j.get("published_at") or "")[:10],
        # `api_url` IS NOT THE SAME LINK AND IS NEEDED FOR A PRIVATE RELEASE. browser_download_url
        # is only fetchable without credentials on a public repo; an asset of a private release is
        # fetched from the API url with the token and Accept: application/octet-stream. Both are
        # recorded so download_asset can choose without asking GitHub twice.
        # `digest` IS THE PROJECT'S OWN sha256 OF THE FILE, and it used to be thrown away here. It
        # is the check that a download is the file the release names, and it is what lets a
        # download that stopped be continued instead of started again.
        "assets": _api_assets(j),
        # ...AND WHAT THE NOTES LINK TO, for a project that keeps its builds on a branch.
        "linked": linked_assets(j.get("body") or "", repo),
        # ...AND WHAT THEY SAY (4.0.3): their text, and the PS5 firmware range they state (fw_said, fw_from_notes).
        **_notes_of(j.get("body")),
    }


_LINK_RE = re.compile(
    r'(https://(?:github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/(?:raw|blob)/'
    r'|raw\.githubusercontent\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/)'
    r'[^\s"\'<>)\]]+)')
_HEX64_RE = re.compile(r'\b([0-9a-fA-F]{64})\b')


def linked_assets(text, repo):
    """Files a release LINKS to in its notes instead of attaching them, as asset rows.

    A PROJECT MAY KEEP ITS BUILDS ON A BRANCH. PS5-ECAM (formerly PS5CEMU-HAR) stopped attaching
    its zip at 4.0.0: the release carries a SHA256SUMS.txt and nothing else, and the notes link
    https://github.com/premohq/PS5-ECAM/raw/releases/PS5-ECAM-v5.0.0.zip - a file on a branch
    called `releases`, with its sha256 printed beside the link. Read only from the attachments,
    that release had "no file that could replace this one" and the drawer offered the project's
    page instead of an update. It is a published build like any other, so it is read like one.

    Only links INTO THIS SAME REPOSITORY count - a release note can link anything, and a file in
    somebody else's project is not this project's build. A link to /blob/ is turned into its
    /raw/ form (blob is the HTML viewer). The sha256 is taken from the notes when one is printed
    within a short distance after the link, which is how this author and the common SHA256SUMS
    layout both write it; with none, the download is checked by its length and by the bytes a file
    of its kind must begin with, exactly as a page-lane asset is.

    The rows carry `linked: true` and no api_url, and pick_asset() only falls back to them when
    nothing ATTACHED matches - an attachment is always the stronger statement. Fetched by a PC:
    the links are on github.com, which a console's TLS cannot read (see host_unreachable_here).
    """
    import html as _html
    want = str(repo or "").strip().lower()
    if not text or not want:
        return []
    text = _html.unescape(str(text))
    out, seen = [], set()
    for m in _LINK_RE.finditer(text):
        url = m.group(1).rstrip(".,;:")
        owner_repo = (m.group(2) or m.group(3) or "").lower()
        if owner_repo != want:
            continue
        if "/blob/" in url:
            url = url.replace("/blob/", "/raw/", 1)
        url = url.split("#", 1)[0].split("?", 1)[0]
        name = urllib.parse.unquote(url.rsplit("/", 1)[-1])
        if not name or "." not in name or name in seen:
            continue
        seen.add(name)
        near = text[m.end():m.end() + 600]
        dg = _HEX64_RE.search(near)
        out.append({"name": name, "size": 0, "url": url, "api_url": "",
                    "digest": ("sha256:" + dg.group(1).lower()) if dg else "",
                    "linked": True})
    return out


class _PageShape(Exception):
    """GitHub's releases page did not have the shape this reads. Not an answer about the project."""


def web_release_list(page):
    """Every release block on a /releases list page, in page order.

    A block opens with  <section id="release-  and inside it, in this order:
        href="/<o>/<r>/releases/tag/<percent-encoded tag>"      the tag
        Label--warning ...>Pre-release</span>                   only on a pre-release
        <relative-time ... datetime="<published_at>">
    The label is only looked for BEFORE the first <relative-time, because everything after it is
    the author's own release notes and may say anything.
    """
    import html as _html
    out = []
    for sec in page.split('<section id="release-')[1:]:
        m = re.search(r'/releases/tag/([^"]+)"', sec)
        t = re.search(r'<relative-time[^>]*\bdatetime="([^"]+)"', sec)
        if not m or not t:
            continue
        head = sec[:t.start()]
        enc = _html.unescape(m.group(1))
        out.append({
            "tag_enc": enc,                                     # as it must be put in a URL
            "tag": urllib.parse.unquote(enc),                   # what the API calls tag_name
            "published_at": t.group(1),
            "prerelease": bool(re.search(r"Label--warning[^>]*>\s*Pre-release\s*</span>", head)),
        })
    return out


def web_release_assets(fragment, base=""):
    """The uploaded files in a /releases/expanded_assets/<tag> fragment, in page order.

    One <li ...> per row. A row is an uploaded file when its first link contains
    /releases/download/ ; the two "Source code" rows point at /archive/refs/tags/ and are skipped,
    exactly as the API's `assets` array leaves them out. The sha256 GitHub shows beside each file
    is the same `digest` the API states.
    """
    import html as _html
    out = []
    for li in fragment.split("<li ")[1:]:
        m = re.search(r'<a href="([^"]+)"', li)
        if not m or "/releases/download/" not in m.group(1):
            continue
        href = _html.unescape(m.group(1))
        dg = re.search(r'value="(sha256:[0-9a-fA-F]{64})"', li)
        # THE FILE'S NAME IS ITS ADDRESS', NEVER THE TEXT SHOWN FOR IT. The page shows the label its
        # uploader gave: PSBox's PS4 package reads "PSBoxCloudGaming[PS4]-v1.9.0.pkg" there and is
        # PSBoxCloudGaming.PS4.-v1.9.0.pkg, which is what the API names and the catalogue matches - so with
        # the API's allowance used up, the newest release had "no file for this console".
        name = urllib.parse.unquote(href.split("?")[0].rsplit("/", 1)[-1])
        out.append({
            "name": name,
            # EXACT OR NOTHING. The page prints a rounded size ("1.66 MB"); a guess here would
            # fail a good download for being a few bytes off, so the length is taken from the
            # transfer itself and the digest does the proving.
            "size": 0,
            "url": href if href.startswith("http") else (base or _gh_web_base()) + href,
            "api_url": "",                                       # the page has no asset id
            "digest": dg.group(1).lower() if dg else "",
        })
    return out


def _gh_web_latest(repo, timeout):
    """The newest release, read from github.com's own pages - WITHOUT the API.

    THE API ALLOWS SIXTY QUESTIONS AN HOUR FROM ONE ADDRESS, and that address is shared: this PC,
    each console's own lane and the page's browser fallback all draw on it, and the catalogue
    follows two dozen projects. One sweep by each of two things is the whole hour. These two
    pages carry no such allowance, and what they say was compared with the API project by
    project - same tag, same pre-release flag, same files, same sha256, eighteen of eighteen.

      1. <repo>/releases                          the list: tags, dates, pre-release labels
      2. <repo>/releases/expanded_assets/<tag>    the files of the one release chosen

    Raises _NoRelease (nothing published), _PageShape (the page changed - ask the API instead)
    or netlane.NetError.
    """
    base = "%s/%s" % (_gh_web_base(), repo)
    # Turbo-Frame makes GitHub send only the page's content frame - about two thirds the bytes.
    raw, _h = _net_get(base + "/releases", {"Turbo-Frame": "repo-content-turbo-frame"}, timeout,
                       max_bytes=4 << 20)
    page = raw.decode("utf-8", "replace")
    rels = web_release_list(page)
    if not rels:
        if "any releases here" in page:
            raise _NoRelease()
        raise _PageShape()
    # NEWEST BY published_at, NOT BY POSITION - the same rule as the API lane, for the same
    # measured reason.
    rels = sorted(rels, key=lambda x: x["published_at"], reverse=True)
    j = rels[0]
    stable = next((x for x in rels if not x["prerelease"]), None)
    raw2, _h2 = _net_get(base + "/releases/expanded_assets/" + j["tag_enc"], None, timeout,
                         max_bytes=2 << 20)
    frag = raw2.decode("utf-8", "replace")
    assets = web_release_assets(frag, _gh_web_base())
    if not assets and "/releases/download/" not in frag and "<li" not in frag:
        # Not even the two source-code rows every release has: this is not that fragment.
        raise _PageShape()
    # THE CHOSEN RELEASE'S OWN NOTES, for linked_assets(): its <section> on the list page, which
    # is the only place this lane sees them. Matched by its tag link, so another release's notes
    # on the same page can never be read as this one's.
    _notes = ""
    for _sec in page.split('<section id="release-')[1:]:
        if ('/releases/tag/%s"' % j["tag_enc"]) in _sec:
            _notes = _sec
            break
    return {
        "lane": "web",
        # The tags behind the newest; their files are read only if a walk-back needs them (F3).
        "older_tags": [{"tag": x["tag"], "tag_enc": x["tag_enc"], "prerelease": x["prerelease"],
                        "published_at": x["published_at"]} for x in rels[1:10]],
        "prerelease": j["prerelease"],
        "stable_tag": (stable or {}).get("tag", ""),
        "tag": j["tag"],
        "url": base + "/releases/tag/" + j["tag_enc"],
        "published": j["published_at"][:10],
        "assets": assets,
        "linked": linked_assets(_notes, repo),
        # (4.0.3: what that block says, as text, and the PS5 firmware range it states - _notes_of)
        **_notes_of(_notes, html_=True),
    }


def github_latest(repo, timeout=10.0, force=False, token="", max_age=None):
    """The newest release of a GitHub project, cached - and asked two different ways.

    Returns a dict that always has "at" and "repo", and either the release
    (tag, url, published, prerelease, stable_tag, assets[name, size, url, api_url, digest]) or
    "error" with "error_code", "host" and "detail". It never raises into a request the panel
    polls: an owner who blocks Sony does not necessarily allow GitHub, and a firewall that drops
    this must cost one greyed line in a panel, never a broken app.

    TWO LANES. github.com's own release pages first, because they draw on no allowance (see
    _gh_web_latest); the API when those pages cannot be read or have changed shape. With a token
    the order is the other way round: an authenticated API call has five thousand an hour and is
    the only lane that can see a private repository.

    THE THREE WORDS THE PAGE COMPARES ARE KEPT EXACTLY: "rate-limited", "no releases",
    "not visible". Everything else is the transport's own code for what went wrong - dns, connect,
    timeout, tls-trust, tls-other, clock, http-<n> - instead of a Python class name, which is all
    this used to keep: a missing root certificate, a dead DNS, a refused connection and a timeout
    were one word, "URLError", on screen and nowhere else.
    """
    repo = (repo or "").strip().strip("/")
    if repo.startswith(STABLE_KEY):
        # THE SAME QUESTION, ANSWERED WITH A FULL RELEASE ONLY - the key a stable_only row is asked by.
        repo = repo[len(STABLE_KEY):].strip("/")
        return _stable_of(github_latest(repo, timeout=timeout, force=force, token=token,
                                        max_age=max_age), repo, token)
    if not re.match(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", repo):
        return {"error": "no upstream", "error_code": "no-upstream"}
    # THE CACHE KEY CARRIES WHETHER WE WERE AUTHENTICATED. Without that, one unauthenticated 404 on
    # our own private repo would be served back to a caller that now HAS a token.
    ckey = repo + ("|auth" if token else "")
    hit = _cache_fresh(ckey, force, max_age)
    if hit is not None:
        return hit
    with _key_lock(ckey):
        return _github_latest_ask(repo, ckey, timeout, token)


def _github_latest_ask(repo, ckey, timeout, token):
    """github_latest's request, made while holding that project's lock."""
    hit = _cache_just_asked(ckey)
    if hit is not None:
        return hit
    out = {"at": time.time(), "repo": repo}
    lanes = ("api", "web") if token else ("web", "api")
    first_err = None
    for lane in lanes:
        host = netlane.host_of(_gh_api_base() if lane == "api" else _gh_web_base())
        try:
            got = (_gh_api_latest(repo, timeout, token) if lane == "api"
                   else _gh_web_latest(repo, timeout))
            out.update(got)
            first_err = None
            break
        except _NoRelease:
            # A definitive answer about RELEASES from whichever lane gave it; the other would say
            # the same. But a project can publish by TAG alone, and then "nothing published" is
            # false - so the tags are asked before that sentence is believed.
            try:
                got = _gh_tags_latest(repo, timeout, token)
                out.update(got)
                first_err = None
                break
            except _NoRelease:
                pass
            except netlane.NetError as e2:
                _net_log("tags", host, e2)
            except Exception:
                pass
            first_err = {"error": "no releases", "error_code": "no-releases", "host": host}
            break
        except _PageShape:
            first_err = first_err or {"error": "page shape", "error_code": "bad-reply",
                                      "host": host}
        except netlane.NetError as e:
            _net_log("releases", host, e)
            if e.kind == "http-404":
                # 404 MEANS TWO DIFFERENT THINGS AND ONLY A TOKEN TELLS THEM APART. Authenticated,
                # it is definitive: the repo is there and has published nothing. Without one,
                # GitHub answers a PRIVATE repository exactly as it answers one that does not
                # exist, deliberately, so that a private name cannot be probed - on the page and
                # on the API alike. Reporting "no releases" for that would be a claim we cannot
                # back, and it would go on being reported after the first release was published.
                first_err = ({"error": "no releases", "error_code": "no-releases", "host": host}
                             if (token and lane == "api") else
                             {"error": "not visible", "error_code": "not-visible", "host": host})
                break
            err = {"error": e.kind, "error_code": e.kind, "host": host, "detail": e.detail}
            if e.kind == "rate-limited":
                # THE REASON MATTERS. A rate limit is the ordinary failure of the API lane and it
                # must not read the same as "this project has no releases"; when GitHub says when
                # it lifts, that is kept so the panel can say a time instead of "a few minutes".
                err["retry_after"] = str(e.retry_at or "")
            first_err = first_err or err
        except Exception as e:
            first_err = first_err or {"error": e.__class__.__name__, "error_code": "bad-reply",
                                      "host": host}
    if first_err:
        out.update(first_err)
    return _cache_store(ckey, out)


class _NoRelease(Exception):
    """This repo publishes no releases at all - not a network failure, and not an update."""


def web_tag_list(page):
    """Every tag on a /tags page, newest first by the date beside it.

    THE SAME SHAPE AS THE RELEASES PAGE, read the same way: each tag is a link to
    /<owner>/<repo>/releases/tag/<percent-encoded name>, and the <relative-time> that follows it
    is when the tag was made. Nothing else on that page is interpreted.
    """
    import html as _html
    out = []
    for m in re.finditer(r'/releases/tag/([^"]+)"', page):
        t = re.search(r'<relative-time[^>]*\bdatetime="([^"]+)"', page[m.end():m.end() + 4000])
        enc = _html.unescape(m.group(1))
        name = urllib.parse.unquote(enc)
        if any(x["tag"] == name for x in out):
            continue
        out.append({"tag_enc": enc, "tag": name,
                    "published_at": t.group(1) if t else ""})
    out.sort(key=lambda x: x["published_at"], reverse=True)
    return out


def _gh_tags_latest(repo, timeout, token):
    """The newest TAG of a project that publishes no releases. Raises _NoRelease when it has none.

    A TAG IS A VERSION, NOT A BUILD. GitHub attaches files to RELEASES; a tag is a name for a
    commit, and the only things you can download from one are the source archives it generates.
    So this answers with NO assets at all and says so (`tags_only`), and every caller treats that
    as "the project is at this version and there is nothing here to fetch" - which is the honest
    answer, and a far more useful one than "this project has published nothing to download yet"
    about a project whose own page shows a version.

    It exists because that is how at least one project here publishes: Crema's builds are tagged
    (v01.19, stable-v02.07) with no release object behind them, and the app said it had published
    nothing. The day any of them attaches a file to a release, the release lane answers first and
    this is never reached.
    """
    base = "%s/%s" % (_gh_web_base(), repo)
    tags = []
    try:
        raw, _h = _net_get(base + "/tags", {"Turbo-Frame": "repo-content-turbo-frame"}, timeout,
                           max_bytes=2 << 20)
        tags = web_tag_list(raw.decode("utf-8", "replace"))
    except netlane.NetError:
        tags = []
    if not tags:
        # The API's own list, which is ordered by the project rather than by date and carries no
        # dates at all - so the newest is decided by version number, the same comparison the
        # update check uses everywhere else.
        hdrs = {"Accept": "application/vnd.github+json", "User-Agent": "PKG-MUTANT-SHOP"}
        if token:
            hdrs["Authorization"] = "Bearer " + token
        raw, _h = _net_get("%s/repos/%s/tags?per_page=20" % (_gh_api_base(), repo), hdrs, timeout)
        doc = json.loads(raw.decode("utf-8", "replace"))
        if not isinstance(doc, list) or not doc:
            raise _NoRelease()
        names = [str(x.get("name") or "") for x in doc if isinstance(x, dict) and x.get("name")]
        if not names:
            raise _NoRelease()
        names.sort(key=version_tuple, reverse=True)
        tags = [{"tag": names[0], "tag_enc": urllib.parse.quote(names[0], safe=""),
                 "published_at": ""}]
    best = tags[0]
    return {
        "lane": "tags", "tags_only": True,
        "tag": best["tag"], "prerelease": False, "stable_tag": "",
        "url": base + "/releases/tag/" + best["tag_enc"],
        "published": (best.get("published_at") or "")[:10],
        "assets": [],
    }


# A COMMIT HASH ON THE END OF A TAG IS NOT PART OF THE VERSION. One project tags its releases
# "v1.0.0-fb17d16" - a version, then the commit it was built from - and read as plain digits that
# is (1, 0, 0, 17): the 17 and the 16 are letters' neighbours inside a hash. Two builds of 1.0.0
# then compared as different versions, in whichever order their hashes happened to fall.
# Only a real hash is dropped: seven or more hex characters after a dash, with at least one letter
# among them, so "1.16-ng-stable", "vk-285-163" and a date like "-20261012" are left alone.
# \Z, NOT $: Python's $ also matches before a final newline and the page's does not, so
# "1.0-abcdef1\n" lost its hash here and kept it there - one rule, two answers.
_HASH_TAIL_RE = re.compile(r"-(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\Z", re.I)

# ONE VERSION RULE, THE SAME IN THE PAGE, HERE AND IN BOTH CONSOLES (3.99.4). Every digit run used
# to be a version number, so a pre-release's own counter was read as a fourth component:
# "v0.9.0-beta2" became (0, 9, 0, 2) and outranked the "v0.9.0" final that replaced it - OnionHEN's
# real update was hidden on every lane - while "v0.4.17-beta" and "v0.4.17" compared equal and
# "-dev" builds equal to releases. So a version is read as three things:
#   core   every digit run BEFORE a pre-release marker (all of them when there is none);
#   pre    whether such a marker is there at all;
#   tail   the digit runs after it ("beta6-fix2" -> 6, 2).
# A marker counts only DIRECTLY AFTER A DIGIT (optionally after one "-", "." or "_"): "1.7beta6",
# "v0.9.0-beta2", "0.4.17-beta". "Alpha-2.1" is a plain 2.1 - the word starts the tag, it does not
# qualify a number. Cores compare padded with zeros; on an equal core a final beats a
# pre-release, and two pre-releases compare their tails. A string with NO digits at all can only
# be the same as an identical string (Vita3K's only tag is "alpha", so "alpha" is "alpha"); two
# different digitless tags are "cannot tell", never "the same".
# The reference implementation and the 39 live pairs it was measured on are in the 3.99.4 notes;
# tools/test_payloads.py runs every one of them through this.
_PRE_RE = re.compile(r"([0-9])[-._]?(alpha|beta|rc|pre|preview|dev|test)", re.I)
_RUN_RE = re.compile(r"[0-9]+")


def version_parts(s):
    """(core, is_prerelease, tail, normalised) for one version string - see the rule above."""
    s = _HASH_TAIL_RE.sub("", str(s or ""))
    m = _PRE_RE.search(s)
    core = s[:m.start() + 1] if m else s
    tail = s[m.start() + 1:] if m else ""
    norm = s.lower()
    if norm.startswith("v"):
        norm = norm[1:]
    return ([int(x) for x in _RUN_RE.findall(core)], bool(m),
            [int(x) for x in _RUN_RE.findall(tail)], norm)


def _cmp_runs(a, b):
    for i in range(max(len(a), len(b))):
        x = a[i] if i < len(a) else 0
        y = b[i] if i < len(b) else 0
        if x != y:
            return 1 if x > y else -1
    return 0


def version_cmp(a, b):
    """1 when `a` is newer, -1 when it is older, 0 when they are the same, None when it cannot be
    told. None is an answer, not an error: two numbering systems, or two different words."""
    ca, pa, ta, na = version_parts(a)
    cb, pb, tb, nb = version_parts(b)
    if not ca or not cb:
        return 0 if (na and na == nb) else None
    c = _cmp_runs(ca, cb)
    if c:
        return c
    if pa != pb:
        return -1 if pa else 1             # a final beats its own pre-release
    return _cmp_runs(ta, tb)


def version_core(s):
    """The core numbers alone, as a tuple: "v0.6.0-beta2" -> (0, 6, 0). For a feature gate
    ("is this Payload Manager on the 0.6 line?"), which is not a question about releases."""
    return tuple(version_parts(s)[0])


def _strip_zeros(nums):
    nums = list(nums)
    while nums and nums[-1] == 0:
        nums.pop()
    return tuple(nums)


def version_tuple(s):
    """A sort key that orders versions by the rule above; () when the string has no digits.

    Trailing zeros are dropped from the core and the tail, which is what makes Python's tuple
    order the same as "padded with zeros" (1.2 == 1.2.0), and a -1 (final) or -2 (pre-release)
    sits between them, below any digit, so 1.2 < 1.2.1, 1.2beta < 1.2 and 1.2beta2 < 1.2beta3.
    An empty tuple is falsy, which is how callers already tell "no version" apart.
    """
    core, pre, tail, _n = version_parts(s)
    if not core:
        return ()
    return _strip_zeros(core) + ((-2,) + _strip_zeros(tail) if pre else (-1,))


def newer_than(tag, have):
    """Is `tag` a higher version than `have`? Unknown answers False, never True.

    A release check that guesses "newer" pushes somebody to replace a working payload for nothing.
    """
    return version_cmp(tag, have) == 1


# A TEST BUILD NAMED AFTER ITS DAY (nightly-2026-12-02). Read as numbers a day is above every version, so the
# project's next release was "older" than it for ever.
_DAY_NAME_RE = re.compile(r"[A-Za-z]+[-_.](20[0-9]{2}-[0-9]{2}-[0-9]{2})\Z")


def held_day(have, rel):
    """The day a copy whose name is no version was published: the one in the name, or - for a name with no
    digit in it ("nightly") - the one the project's own list gives that pre-release (stable_release's
    `pre`). "" when the name is a version, or nobody says."""
    have = str(have or "").strip()
    m = _DAY_NAME_RE.match(have)
    if m:
        return m.group(1)
    return "" if (not have or re.search(r"[0-9]", have)) else str(((rel or {}).get("pre") or {}).get(have) or "")


def day_rank(rel, have):
    """Is this numbered release later (1) or earlier (-1) than the held copy, whose name is no version? By the
    two days; the same day is later, because a release follows the build it was tested in. None: the
    name is a version, or a day is not known - version_cmp() decides, as ever."""
    tag, pub = str((rel or {}).get("tag") or ""), str((rel or {}).get("published") or "")[:10]
    day = held_day(have, rel)
    if not day or not pub or _DAY_NAME_RE.match(tag) or not version_core(tag):
        return None
    return 1 if pub >= day else -1


def same_version(a, b):
    """Are these two the same release by the version rule? Unknown answers False."""
    return version_cmp(a, b) == 0


# THE FIRST TWO NUMBERS OF A VERSION, as "1.3": leading zeros gone, so 01.003.079 reads 1.3 and
# v1.3.0 reads 1.3. "" when there are not two. The page's phbMajorMinor, character for character:
# [0-9] because JS's \d is ASCII only.
_MM_RE = re.compile(r"([0-9]+)[^0-9]+([0-9]+)")


def major_minor(v):
    m = _MM_RE.search(str(v or ""))
    return ("%d.%d" % (int(m.group(1)), int(m.group(2)))) if m else ""


def param_mm(it):
    """Does only major.minor of this item's own version follow its tag? (param_is_tag "major.minor")

    param_is_tag has two values. true: the app's param number IS the tag's numbers (PSP5 01.000.100
    is v1.000.100). "major.minor": only the first two follow the tag and the third is the build's
    own counter (PSFlyCast 01.002.064 is v1.2.0, 01.003.079 is v1.3.0) - read whole, a v1.3.1 is
    older than the 1.3.79 that is really v1.3.0, so only those two are compared.
    Exactly that string, as the page tests it - any other true value is the first mode."""
    return (it or {}).get("param_is_tag") == "major.minor"


def is_that_release(it, inst, note, tag):
    """Is an app whose own number reads `inst` the release `tag`, for an entry whose first two numbers alone
    are compared ("major.minor")? Yes when all of the number IS the tag's: Playden 00.012.001 is v0.12.1,
    which it installed itself while this app's note still said v0.12.0. Never for a pre-release, and not
    when the note names one of that very version - a beta carries its final's number - or that release
    itself, whose checksum then says more (the same tag published again). (A build counter, PSFlyCast's
    01.003.079, is no release's third number.)"""
    if not param_mm(it) or not tag or same_version(note, tag):
        return False
    a, b, c = version_parts(inst), version_parts(tag), version_parts(note)
    if b[1] or len(b[0]) < 2 or _cmp_runs(a[0], b[0]):
        return False
    return not (c[1] and not _cmp_runs(c[0], b[0]))


# --------------------------------------------------------------------------- #
# the folder scan - shared with tools/gen_payload_catalog.py                    #
# --------------------------------------------------------------------------- #
# OUR OWN ARTIFACTS, BY NAME. The owner keeps a copy of the shop in that folder, which is useful to
# them and must never become an .incbin: an artifact carrying a copy of itself is the recursion
# ps4-app/build-all-wsl.sh exists to prevent. Catalogued and marked, never embedded.
OURS = ("PKG-MUTANT-SHOP.elf", "PKG-MUTANT-SHOP-PS4.elf")
OURS_ID = "pkg-mutant-shop"                    # ...and the catalogue entry both of them are
OURS_CARRIES = 3                               # ...and fewer other entries' markers than either carries
# OUR OWN VERSION, READ THE ONE WAY THAT WORKS FOR OUR OWN ARTIFACT.
#
# A MARKER cannot be used on these and it is worth writing down why, because the reason is
# the whole shape of this app: the PS5 ELF EMBEDS ftpsrv, nanodns, kstuff, OnionHEN, Payload
# Manager and the WebKit autoloader, so every one of those projects' markers is inside it. That is
# also why `ours` items skipped identification entirely and consequently showed no version at all.
#
# THE SAME STRING SAYS THAT IT IS OURS (4.0.0): since the most specific of several markers names a file, a
# copy of our own ELF under any other name was listed, started and updated as one of the projects it
# carries. So wherever markers are read this is asked first - identify_elf, marker_winner - and a
# file that only names this app (pms-installer.elf does) is not our build.
#
# So it is read by the one string only our own build writes: the web bundle's APP_VERSION. That
# line is generated from the single source of the version at build time, appears in both ELFs, and
# the other five-digit-looking numbers in the binary (a 3.84.0 quoted inside a code comment) do not
# match it. Nothing is guessed here: either that exact line is present or the version is unknown.
OURS_VER_RE = b'var APP_VERSION="([0-9][0-9.]*)"'


_ours_ver_memo = {}                            # path -> (size, mtime_ns, version)


def ours_version(path):
    """The version of one of OUR OWN ELFs, out of the binary. "" when the line is not there. A file is read
    once while it stands still: every look at the updates asks this about 13 and 50 MB of them."""
    try:
        st = os.stat(path)
        sig = (st.st_size, getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9)))
        hit = _ours_ver_memo.get(path)
        if hit and hit[:2] == sig:
            return hit[2]
        with io.open(path, "rb") as f:
            blob = f.read()
    except Exception:
        return ""
    m = re.search(OURS_VER_RE, blob)
    try:
        v = m.group(1).decode("ascii", "replace") if m else ""
    except Exception:
        v = ""
    if len(_ours_ver_memo) > 64:
        _ours_ver_memo.clear()
    _ours_ver_memo[path] = sig + (v,)
    return v


# ...AND WHICH CONSOLE THAT BUILD IS FOR (4.0.0), by the line the program itself writes into its log when it
# starts: the PS4's says "PKG MUTANT SHOP PS4 <version>" there and the PS5's does not. Both programs have
# had it since there were two of them; the name of the file says neither.
OURS_BOOT_RE = re.compile(rb"==== BOOT: PKG MUTANT SHOP (PS4 )?%s")
_ours_memo = {}                                # path -> (size, mtime_ns, "PS4" / "PS5" / "")


def ours_console(path, body=None):
    """"PS5" or "PS4": the console a build of ours is for. "" when the file does not say - it is not ours, or
    cannot be read - and then its name decides, as it always did. `body` is its bytes when the caller has
    them; a file is read once while it stands still, 50 MB of it being asked about at every look."""
    sig = None
    if body is None:
        try:
            st = os.stat(path)
            sig = (st.st_size, getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9)))
            hit = _ours_memo.get(path)
            if hit and hit[:2] == sig:
                return hit[2]
            with io.open(path, "rb") as f:
                body = f.read()
        except (OSError, TypeError, ValueError):
            return ""
    m = OURS_BOOT_RE.search(body)
    con = ("PS4" if m.group(1) else "PS5") if m else ""
    if sig:
        if len(_ours_memo) > 64:
            _ours_memo.clear()
        _ours_memo[path] = sig + (con,)
    return con


# ...AND ANY OTHER ELF PAYLOAD (4.0.0), by the start code its SDK links into it: the PS5 payload SDK's looks
# sceKernelDlsym up by that name, the PS4's has words of its own for a libkernel it cannot find. Every published
# file made with one of the two holds its own line and never the other's (tools/test_marker_matrix.py asks the
# payloads this app ships). A file that holds neither, or both, does not say - and a raw .bin, which is no
# ELF, may look the same symbol up by itself.
SDK_LINES = {"PS5": b"\x00sceKernelDlsym\x00", "PS4": b"unable to determine libkernel handle"}
_sdk_memo = {}                                 # sha256 -> "PS4" / "PS5" / ""


def _only(got):
    got = list(got)
    return got[0] if len(got) == 1 else ""


def elf_console(path, sha=""):
    """"PS5" or "PS4": the console the ELF at `path` was built for, out of its own bytes; "" when they do not say.
    Read once for each `sha`."""
    con = _sdk_memo.get(sha) if sha else None
    if con is None:
        try:
            with io.open(path, "rb") as f:
                body = f.read()
        except (OSError, TypeError, ValueError):
            return ""
        con = _only(c for c, line in SDK_LINES.items() if line in body) if body[:4] == b"\x7fELF" else ""
        if sha:
            if len(_sdk_memo) > 4096:
                _sdk_memo.clear()
            _sdk_memo[sha] = con
    return con


def ours_for(path, plat):
    """Is the file at `path` a build of ours for this console?"""
    return bool(ours_version(path)) and ours_console(path) in ("", str(plat or "").upper())


# What a browser and Windows add to the name of a second copy: "x (1).elf", "x - Copy.elf", "x - Copy (2).elf".
_COPY_RE = re.compile(r"\s*(?:-\s*copy\s*)?\(\d+\)$|\s*-\s*copy$", re.I)


def plain_name(name):
    """A file's name without the suffix a second copy of it was given. It is what a recognised payload is
    called on every lane (a row's `file`): the console's copy of "kstuff (1).elf" is kstuff.elf."""
    stem, ext = os.path.splitext(str(name or ""))
    return (_COPY_RE.sub("", stem).rstrip() or stem) + ext


def ours_name(name):
    """Which of OURS a file of this name is, in any case and with any copy suffix; "" for neither."""
    low = plain_name(name).lower()
    return next((o for o in OURS if o.lower() == low), "")


# WHAT AN .elf THAT IS NO PAYLOAD IS (4.0.0, CONTRACT B4) - elf_fault's word -> (the page's sentence key, its
# English). Every side asks the same gate: the scan, a finished download and whatever hands a file to a
# console. A row the scan lists and never runs carries the key as `why_not`.
ELF_FAULTS = {
    "not-elf": ("send_elf_wrong_arch", "This program is not built for a PlayStation."),
    "wrong_arch": ("send_elf_wrong_arch", "This program is not built for a PlayStation."),
    "prx": ("send_elf_not_payload", "This is a plugin, not a payload."),
    "cut": ("phb_elf_cut", "This file is not complete - download it again."),
}


def elf_fault(path, body=None):
    """WHY AN .elf IS NOT SOMETHING A CONSOLE CAN START: "" when it is, else a key of ELF_FAULTS.

    filetypes.elf_kind - the consoles' own gate - on the header, and then whether the file holds all
    of itself: every segment the header names, and the section table behind them. A download that
    stopped keeps a good header and its marker, and nothing else about it says that it stopped.
    `body` is the file's bytes when the caller has them. An unreadable file raises OSError."""
    if body is not None:
        size, head = len(body), bytes(body[:4096])
    else:
        with io.open(path, "rb") as f:
            head = f.read(4096)
            size = os.fstat(f.fileno()).st_size
    if not size:
        return "cut"
    kind = filetypes.elf_kind(head)
    if kind != "payload":
        return kind or "not-elf"
    if len(head) < 64:
        return "cut"
    phoff, shoff = (int.from_bytes(head[o:o + 8], "little") for o in (0x20, 0x28))
    ehs, phes, phn, shes, shn = (int.from_bytes(head[o:o + 2], "little") for o in (0x34, 0x36, 0x38, 0x3A, 0x3C))
    if ehs != 64 or (phn and phes != 56) or (shn and shes != 64):
        return ""                                    # a header that says nothing about the file's length
    need = max(64, (phoff + phes * phn) if phn else 0, (shoff + shes * shn) if shoff and shn else 0)
    for i in range(phn):
        ph = head[phoff + i * phes:phoff + i * phes + 56]
        if len(ph) == 56 and ph[:4] == b"\x01\x00\x00\x00":                        # PT_LOAD
            need = max(need, int.from_bytes(ph[8:16], "little") + int.from_bytes(ph[32:40], "little"))
    return "cut" if need > size else ""


PLATFORMS = ("PS4", "PS5")

# THE PANEL'S SECTIONS, in the order its strip shows them (4.0.0, CONTRACT F1). A closed set: every curated
# entry carries one, and section_of() files a row that has none. It only files - whether a payload is
# started, staged or warned about is `layer`'s and the other fields' business. The page's phbSectionOf
# and the labels are held to the same table (tools/fixtures/sections_cases.json).
SECTIONS = ("jailbreak", "system", "mounts", "emulators", "apps", "tools", "os", "games")


def section_of(it):
    """Which section lists this row: its own `section` when that is one of SECTIONS, else by one rule, in
    order - a `game` block or a file under Game Mods is "games"; `emulates` is "emulators"; the
    jailbreak layer "jailbreak"; a homebrew "apps"; anything else "system"."""
    it = it or {}
    s = str(it.get("section") or "").strip().lower()
    if s in SECTIONS:
        return s
    path = str(it.get("path") or "").replace("\\", "/").lstrip("/")
    if isinstance(it.get("game"), dict) or path.lower().startswith(GAME_MODS.lower() + "/"):
        return "games"
    if it.get("emulates"):
        return "emulators"
    if str(it.get("layer") or "") == "jailbreak":
        return "jailbreak"
    return "apps" if it.get("kind") == "homebrew" else "system"


# ONE NAME KEY ON EVERY LANE (4.0.0, CONTRACT F2). Three sorts disagreed in method - the page's two
# localeCompare calls and this PC's str.lower() - so one list came out in two orders. A name is sorted
# by what it reads as in plain letters: every letter of Latin-1 Supplement and Latin Extended-A through
# the table below (written out; never NFKD, whose answers belong to one Unicode version, never the
# page's String.prototype.normalize, which the consoles' browsers do not have), then lowercase, then
# everything in front that is no letter and no digit dropped, so "\u2605Internet Browser" sorts under i.
# The page's phbNameKey carries the same table; tools/fixtures/sections_cases.json states it.
NAME_FOLD = {}
for _dst, _src in (("a", "ÀÁÂÃÄÅàáâãäåĀāĂăĄą"), ("ae", "Ææ"), ("c", "ÇçĆćĈĉĊċČč"), ("d", "ÐðĎďĐđ"),
                   ("e", "ÈÉÊËèéêëĒēĔĕĖėĘęĚě"), ("g", "ĜĝĞğĠġĢģ"), ("h", "ĤĥĦħ"),
                   ("i", "ÌÍÎÏìíîïĨĩĪīĬĭĮįİı"), ("ij", "Ĳĳ"), ("j", "Ĵĵ"), ("k", "Ķķĸ"),
                   ("l", "ĹĺĻļĽľĿŀŁł"), ("n", "ÑñŃńŅņŇňŉ"), ("ng", "Ŋŋ"),
                   ("o", "ÒÓÔÕÖØòóôõöøŌōŎŏŐő"), ("oe", "Œœ"), ("r", "ŔŕŖŗŘř"), ("s", "ŚśŜŝŞşŠšſ"),
                   ("ss", "ß"), ("t", "ŢţŤťŦŧ"), ("th", "Þþ"), ("u", "ÙÚÛÜùúûüŨũŪūŬŭŮůŰűŲų"),
                   ("w", "Ŵŵ"), ("y", "ÝýÿŶŷŸ"), ("z", "ŹźŻżŽž")):
    for _c in _src:
        NAME_FOLD[_c] = _dst
del _dst, _src, _c


def name_key(s):
    """The plain letters a name is sorted by - see NAME_FOLD. "" for a name with none (wholly in
    another script, or only decoration), which name_sort_key() puts last."""
    t = "".join(NAME_FOLD.get(c, c) for c in str(s if s is not None else "")).lower()
    for i, c in enumerate(t):
        if "a" <= c <= "z" or "0" <= c <= "9":
            return t[i:]
    return ""


def _code_units(s):
    """A string's UTF-16 code units, as bytes that compare the way the page's < compares the string."""
    return str(s if s is not None else "").encode("utf-16-be", "surrogatepass")


def name_sort_key(s):
    """THE SORT KEY OF A NAME: by name_key(), the names with an empty one after every other, ties on the
    original string by code units - the order the page gives, on every lane. For an item:
    name_sort_key(it.get("title") or it.get("id"))."""
    k = name_key(s)
    return (not k, _code_units(k), _code_units(s))


def slug(s):
    """A name as an id. NEVER "" FOR A NAME THAT IS ONE (4.0.0): a folder named in a script with no Latin
    letter had no id at all, and everything in every such folder was one item. It is a short hash of the
    name then. "" only for no name."""
    raw = (s or "").strip().lower()
    out = re.sub(r"-+", "-", re.sub(r"[^A-Za-z0-9]+", "-", raw)).strip("-")
    return out or (("x" + hashlib.sha1(raw.encode("utf-8", "replace")).hexdigest()[:8]) if raw else "")


def _slugs(*parts):
    """One id out of several names - each of them in it, whatever script it is written in."""
    return "-".join(x for x in (slug(p) for p in parts) if x)


def sha256(path):
    # (4.0.4) READ INTO ONE BUFFER, NOT A NEW bytes PER MEGABYTE: 1.54 GB/s where the read() loop made 1.18, measured on
    # a 500 MB file from the cache - the same digest, a quarter less time for every file the scan hashes.
    h = hashlib.sha256()
    buf = bytearray(1 << 20)
    view = memoryview(buf)
    with io.open(path, "rb", buffering=0) as f:
        while True:
            n = f.readinto(buf)
            if not n:
                break
            h.update(view[:n])
    return h.hexdigest()


_sha_lock = threading.Lock()
_sha_memo = {}          # path -> (size, mtime_ns, hexdigest)


def sha256_cached(path):
    """sha256(path), remembered for as long as the file's size and modification time stand still.

    THE SCAN HASHED EVERY FILE EVERY TIME ANYTHING IN THE FOLDER MOVED, and during a download
    something moves several times a second: the growing `.part` changed the folder's fingerprint,
    the panel polls every three seconds, and each poll therefore re-read the whole folder to work
    out digests that had not changed. Measured on the owner's PC with a warm disk cache: 642 MB
    hashed, 1.1 seconds, per poll - and it grows with everything a fresh PC downloads.

    A file whose size and mtime are what they were is the same file for this purpose. Anything
    that rewrites it moves the mtime, and the entry is then simply recomputed. Not persisted: a
    restart rehashes once, which is the honest cost of not trusting a stale file on disk.
    """
    try:
        st = os.stat(path)
    except OSError:
        return sha256(path)                     # let the caller see the real error
    key = os.path.normcase(os.path.abspath(path))
    sig = (st.st_size, getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9)))
    with _sha_lock:
        hit = _sha_memo.get(key)
        if hit and hit[0] == sig[0] and hit[1] == sig[1]:
            return hit[2]
    digest = sha256(path)
    with _sha_lock:
        if len(_sha_memo) > 4096:               # a folder is dozens of files; this is a backstop
            _sha_memo.clear()
        _sha_memo[key] = (sig[0], sig[1], digest)
    return digest


def sha256_known(path, digest):
    """Remember `digest` as the sha256 of the file at `path` AS IT STANDS NOW - its size and modification time - for
    sha256_cached (4.0.4). For bytes whose digest was worked out while they were written (a download hashes what it
    writes): the next look at the folder then reads nothing again. What is remembered holds only while the size and the
    time stand still, as every entry of the memo does. Never raises; False when nothing was remembered."""
    d = str(digest or "").strip().lower()
    if not re.match(r"^[0-9a-f]{64}$", d):
        return False
    try:
        st = os.stat(path)
        key = os.path.normcase(os.path.abspath(path))
    except (OSError, TypeError, ValueError):
        return False
    with _sha_lock:
        if len(_sha_memo) > 4096:
            _sha_memo.clear()
        _sha_memo[key] = (st.st_size, getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9)), d)
    return True


def sha256_moved(old, new):
    """The file that was at `old` is at `new` now (4.0.4): a rename keeps its bytes, its size and its modification time,
    so what sha256_cached remembers of it goes with it - only when `new` stands exactly as the remembered file stood,
    and never a digest nobody worked out. Never raises; True when an entry moved."""
    try:
        ko, kn = os.path.normcase(os.path.abspath(old)), os.path.normcase(os.path.abspath(new))
        with _sha_lock:
            hit = _sha_memo.get(ko)
        if not hit or ko == kn:
            return False
        st = os.stat(new)
    except (OSError, TypeError, ValueError):
        return False
    if (st.st_size, getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9))) != (hit[0], hit[1]):
        return False
    with _sha_lock:
        _sha_memo[kn] = hit
        _sha_memo.pop(ko, None)
    return True


def version_from_name(name):
    """The version a filename admits to, or "".

    Only Payload Manager writes a version into its own binary; everything else here carries it in
    the filename if at all. Reading it from the name and SAYING that is where it came from is
    honest; inventing one is not.
    """
    m = re.search(r"[_\- ]v?(\d+\.\d+(?:\.\d+)?(?:[a-z]+\d*)?)(?=[_\-. ]|$)", name, re.I)
    return m.group(1) if m else ""


def param_json_in(path, limit=2 << 20):
    """A PS5 param.json embedded near the front of a file, or None.

    A FALLBACK ONLY since 4.0.0 (CONTRACT A10). InternetBrowser-PS5M.pkg begins \\x7fFIH and holds a
    real package further in, which 3.99.5's parser could not read, so its name and content id came
    from the plain param.json in its header region - found by this search. companion/pkg_meta.py
    now reads PS5 packages (\\x7fFIH and \\x7fLIH) through their own header, so scan_group() asks
    this only for a package whose header pkg_meta cannot read.
    """
    try:
        with io.open(path, "rb") as f:
            head = f.read(limit)
    except Exception:
        return None
    i = head.find(b'"contentId"')
    if i < 0:
        return None
    start = head.rfind(b"{", 0, i)
    while start >= 0:
        depth, j, ins, esc = 0, start, False, False
        while j < len(head):
            c = head[j:j + 1]
            if ins:
                if esc:
                    esc = False
                elif c == b"\\":
                    esc = True
                elif c == b'"':
                    ins = False
            elif c == b'"':
                ins = True
            elif c == b"{":
                depth += 1
            elif c == b"}":
                depth -= 1
                if depth == 0:
                    try:
                        obj = json.loads(head[start:j + 1].decode("utf-8", "replace"))
                    except Exception:
                        obj = None
                    # IT PARSED IS NOT THE SAME AS IT IS THE RIGHT ONE. The nearest "{" before the
                    # key is usually a SIBLING that closed before it - here it is "ageLevel": {...},
                    # which is perfectly good JSON - and returning that silently loses the title and
                    # the content id. Keep walking outwards until the object actually holds the key
                    # we came looking for.
                    if isinstance(obj, dict) and "contentId" in obj:
                        return obj
                    break
            j += 1
        start = head.rfind(b"{", 0, start)
    return None


def curated_serves(c, plat):
    """Can this curated entry describe something on `plat` ("PS4"/"PS5")?

    An entry that names no platform is universal: ftpsrv and nanodns serve whichever console the
    folder is for. kstuff is NOT one of them since 4.0.0 - it and Kstuff-NG name the PS5, the only
    console either runs on. One that names `platform` or `platforms` describes only those - and that
    is not a nicety: gasb07's PS4Mount is a PS5 payload and Vld439's PS4Mount-PS4 is its PS4 port,
    both called PS4Mount inside. Matched without the platform, the PS4 port was identified as the
    PS5 entry, its update lane read gasb07's releases, and a PS5 ELF was offered as its "update".
    No platform to ask about (`plat` empty) means no filter, as before.
    """
    plat = str(plat or "").strip().upper()
    if not plat or not isinstance(c, dict):
        return True
    plats = c.get("platforms")
    if isinstance(plats, (list, tuple)) and plats:
        return plat in [str(x or "").strip().upper() for x in plats]
    p = str(c.get("platform") or "").strip().upper()
    return not p or p == plat


def marker_winner(hits, table):
    """WHICH OF SEVERAL MARKERS FOUND IN ONE FILE NAMES IT (4.0.0, CONTRACT E2): (entry id or None, how).

    A project built from another one carries its strings: PSWloader and PS5 Bazzite Deck hold the PS5
    Linux loader's progress table, marker included. Answering "unknown" for such a file - what 3.99.5
    did - lost its port, its upstream and its warnings. So THE MOST SPECIFIC MARKER WINS, in order:
      "ours"       our own entry's is there beside OURS_CARRIES others: our build carries half the
                   catalogue inside it. With fewer it is a file that only names this app;
      "one"        one entry's marker is there, and it is that entry;
      "overrides"  one hit is left once every hit another hit lists in its `overrides` is out;
      "length"     several are left: the one with the longest marker. A last resort - tools/
                   test_marker_matrix.py fails when a known binary needs it;
      "tie"        the longest two are the same length: None, and the folder decides.
    "" for no hits. `table` is the curated payloads table. ONE RULE FOR EVERY READER OF MARKERS: the
    scan (identify_elf) and the add route, which finds the same markers while a file streams in."""
    hits = [h for h in hits if h]
    if not hits:
        return None, ""
    mine = [h for h in hits if ((table or {}).get(h) or {}).get("ours")]
    if mine:
        rest = [h for h in hits if h not in mine]
        if len(rest) >= OURS_CARRIES:
            return mine[0], "ours"
        hits = rest                                  # it only names this app, as its installer does
        if not hits:
            return None, ""
    if len(hits) == 1:
        return hits[0], "one"

    def over(h):
        v = ((table or {}).get(h) or {}).get("overrides") or []
        return v if isinstance(v, (list, tuple)) else []

    left = [h for h in hits if not any(h in over(o) for o in hits if o != h)]
    if len(left) == 1:
        return left[0], "overrides"
    if not left:
        return None, "tie"                           # two that each claim the other: nobody's word

    def size(h):
        return len(str(((table or {}).get(h) or {}).get("marker") or "").encode("utf-8", "replace"))

    best = max(size(h) for h in left)
    top = [h for h in left if size(h) == best]
    return (top[0], "length") if len(top) == 1 else (None, "tie")


_tie_said = set()


def identify_elf(path, curated_payloads, platform=None):
    """Which project this payload is, read out of the FILE rather than its name.

    PEOPLE RENAME THINGS. A payload called anything at all is still ftpsrv if the
    ftpsrv banner is inside it, and it keeps its port, its upstream and its warnings. Matching on
    the filename would lose every one of those the moment somebody tidied a folder.

    Returns (id or None, version or "", where the version came from). When several projects' markers
    are in one file the most specific wins (marker_winner, 4.0.0); an exact tie identifies nothing -
    the folder decides - and is said once in the log, because it is a marker that needs to be better.

    `platform` is the console the folder is for, and an entry made for the other console is not a
    candidate at all - see curated_serves().

    OUR OWN BUILD FIRST (4.0.0), by the line only it writes (OURS_VER_RE), before any marker counts: it
    carries most of them. And only by that line - a file that merely names this app is not it.
    """
    try:
        with io.open(path, "rb") as f:
            blob = f.read()
    except Exception:
        return None, "", ""
    m = re.search(OURS_VER_RE, blob)
    if m:
        return OURS_ID, m.group(1).decode("ascii", "replace"), "file"
    hits = []
    for pid, c in (curated_payloads or {}).items():
        if c.get("ours") or not curated_serves(c, platform):
            continue
        mark = c.get("marker")
        if mark and mark.encode("utf-8", "replace") in blob:
            hits.append(pid)
    pid, how = marker_winner(hits, curated_payloads)
    if pid is None:
        if how == "tie":
            said = (os.path.basename(str(path)), len(blob), tuple(hits))
            if said not in _tie_said:
                _tie_said.add(said)
                print("[payloads] two catalogue entries match %s: %s"
                      % (os.path.basename(str(path)), ", ".join(hits)))
        return None, "", ""
    rx = (curated_payloads.get(pid) or {}).get("ver_re")
    if rx:
        m = re.search(rx.encode("utf-8", "replace"), blob)
        if m:
            try:
                return pid, m.group(1).decode("ascii", "replace"), "file"
            except Exception:
                pass
    return pid, "", ""


# --------------------------------------------------------------------------- #
# project identity: two projects, one stem (4.0.0, CONTRACT D2)                 #
# --------------------------------------------------------------------------- #
# kstuff-lite and Kstuff-NG are both kstuff.elf, run as kstuff.elf from Payload Manager's one kstuff
# slot. Such a stem is a FAMILY, and no lane writes the copy the boot chain starts (the slot on a
# PS5, the PS4's own payload copy) over another project's bytes or over bytes nobody can name, and
# no lane ranks one project's version against the other's. The consoles decide from their generated
# PAYLOAD_PROJECTS table (tools/sync_payload_bins.py); this PC decides from the catalogue's curated
# table, by the same rule: a stem two or more catalogue PROJECTS (distinct repos) give a payload on
# one console, a placed file never counting.
# ONE OF THE TWO MAY BE RETIRED (curated.json's `retired`; kstuff-lite, whose successor is Kstuff-NG). It stays a
# member, because its bytes are on consoles and have to be told from the successor's - and the rule has a
# direction for it: the successor goes over it without a question, as an ordinary Update; it never goes over
# the successor; and the two numbers are still never ranked (1.11 of the one is older than 1.00 of the other).
REASON_OTHER_PROJECT = "other-project"     # the update row's reason; the con block's version_from
REASON_SLOT_UNPROVEN = "slot-unproven"     # ...when nobody can name the bytes in the slot
REASON_REPLACES = "replaces"               # console_have's `from` over a retired project's copy: an update
SLOT_OTHER_PROJECT = "slot-other-project"  # the delivery's refusal (the consoles' 409 says it too)
PROJECT_SCAN_MAX = 16 << 20                # a family payload is a few MB; more proves nothing


def _curated_payloads(curated):
    """The curated `payloads` table out of the whole curated document, or the table itself."""
    if not isinstance(curated, dict):
        return {}
    pays = curated.get("payloads")
    return pays if isinstance(pays, dict) else curated


def family_of(stem, platform, curated=None, items=None):
    """The FAMILY of a payload stem on one console: [{repo, title, key, marker}] for every catalogue
    project that ships a payload under that stem there, sorted by repo - or None when fewer than two
    projects do (the stem is one project's, and nothing of D2 applies to it). A member another one took
    the place of has `retired` True as well (takes_over).

    Counted from the curated table (an entry's `asset` names the file a console lands it as) and,
    when given, the catalogue rows (`items`: a scanned file names its entry by curated_key, an offer
    by its id or its repo). One repo is one project, however many entries name it; an entry with no
    repo cannot be told apart and is not counted; a placed file (`place`, shape "file") is written
    to its own path, never run from a slot, and never counts. `platform` "" counts every console."""
    st = str(stem or "").strip().lower()
    if not st:
        return None
    pays = _curated_payloads(curated)
    plat = str(platform or "").strip().upper()
    members = {}

    def _add(key, c):
        if not isinstance(c, dict) or c.get("place"):
            return
        repo = _s(c.get("repo")).strip()
        if not repo or (plat and not curated_serves(c, plat)):
            return
        m = {"repo": repo, "title": _s(c.get("title")) or str(key), "key": str(key),
             "marker": _s(c.get("marker"))}
        if c.get("retired"):
            m["retired"] = True
        members.setdefault(repo.lower(), m)

    for key, c in pays.items():
        if isinstance(c, dict) and c.get("asset") and item_stem({"asset": c.get("asset")}) == st:
            _add(key, c)
    for row in (items or ()):
        if not isinstance(row, dict) or row.get("kind") != "payload":
            continue
        if row.get("place") or str(row.get("shape") or "") == "file" or row.get("ours"):
            continue
        if plat and str(row.get("platform") or "").upper() != plat:
            continue
        if item_stem(row) != st:
            continue
        key = str(row.get("curated_key") or "")
        if key not in pays:
            key = str(row.get("id") or "") if str(row.get("id") or "") in pays else ""
        if not key and row.get("repo"):
            hit = [k for k, c in pays.items() if isinstance(c, dict)
                   and _s(c.get("repo")).strip().lower() == _s(row.get("repo")).strip().lower()]
            key = hit[0] if len(hit) == 1 else ""
        if key:
            _add(key, pays[key])
    if len(members) < 2:
        return None
    return sorted(members.values(), key=lambda m: m["repo"].lower())


def family_for(it, cat):
    """family_of() for one catalogue row, out of the catalogue it came from ({items, curated}):
    what the server hands console_facts / console_have as `fam` (None: not a family)."""
    it = it or {}
    if (it.get("kind") != "payload" or it.get("ours") or it.get("place")
            or str(it.get("shape") or "") == "file"):
        return None
    cat = cat or {}
    return family_of(item_stem(it), it.get("platform"), cat.get("curated"), cat.get("items"))


def project_of(stem, sha, path=None, curated=None, platform=None, items=None, known=None,
               fam=FAM_UNSET):
    """WHOSE BYTES THESE ARE, on this PC (CONTRACT D2): the repo of the project that published them
    ("EchoStretch/kstuff-ng"); "" when that cannot be proven; None when the stem is not a family
    (nothing to decide).

    The rule the consoles' pl_project_of follows: (1) the project known-versions.json records for
    the sha; else (2) the ONE family member whose curated marker is inside the file at `path` (a
    file on this PC, at most PROJECT_SCAN_MAX bytes, read once); else "" - neither marker, or both.
    The family is `fam` when given, else family_of(stem, platform, curated, items). The answer is
    spelled the way the catalogue spells the repo."""
    if _fam_unset(fam):
        fam = family_of(stem, platform, curated, items)
    if not isinstance(fam, (list, tuple)) or len(fam) < 2:
        return None
    kv = known_versions() if known is None else (known or {})
    rec = kv.get(_sha_of(sha)) if _sha_of(sha) else None
    frm = _s((rec or {}).get("from")).strip() if isinstance(rec, dict) else ""
    if frm:
        for m in fam:
            if _s(m.get("repo")).strip().lower() == frm.lower():
                return m["repo"]
        return frm
    if path:
        try:
            size = os.path.getsize(path)
            if 0 < size <= PROJECT_SCAN_MAX:
                with io.open(path, "rb") as f:
                    blob = f.read()
                hits = [m["repo"] for m in fam if m.get("marker")
                        and m["marker"].encode("utf-8", "replace") in blob]
                if len(hits) == 1:
                    return hits[0]
        except OSError:
            pass
    return ""


def takes_over(it, frm, fam):
    """DOES THIS ITEM TAKE THE PLACE OF PROJECT `frm` IN THE SLOT THEY SHARE, WITHOUT A QUESTION (4.0.0)? True only
    for a `frm` somebody has proven and the catalogue calls retired, and an item that is not. Asked by
    every reader of a family - the slot guard, the con block, the Updates rows, the delivery - and by the
    page (phbTakesOver) and the PS5 (pl_retired_for, from its generated PAYLOAD_RETIRED). With no catalogue
    to tell (`fam` not a list) nothing is retired."""
    rows = [m for m in (fam if isinstance(fam, (list, tuple)) else ()) if isinstance(m, dict)]
    gone = set(_s(m.get("repo")).strip().lower() for m in rows if m.get("retired"))
    mine = _s((it or {}).get("repo")).strip().lower()
    return bool(mine) and mine not in gone and _s(frm).strip().lower() in gone


def slot_project(it, cst, known=None):
    """The project of the copy one console's boot chain starts this stem from, as its repo: the console's own
    word for it, else what this PC's known versions record for its sha. "" when nobody can name it, and
    None when there is no such copy, or the console is too old to list one."""
    if cst is None or _int(cst.get("api")) < 2:
        return None
    rows = (cst.get("pm") if str((it or {}).get("platform") or "").upper() == "PS5" else cst.get("gh")) or {}
    prim = _primary(rows.get(item_stem(it)) or [])
    if prim is None:
        return None
    frm = prim.get("from") or ""
    if not frm and prim.get("sha"):
        kv = known_versions() if known is None else (known or {})
        frm = _s((kv.get(prim["sha"]) or {}).get("from")).strip()
    return frm


def slot_taken_over(it, cst, fam):
    """Is the copy that console starts this stem from a retired project's, whose place this item takes?"""
    return takes_over(it, slot_project(it, cst), fam)


def slot_guard(it, cst, fam=FAM_UNSET, known=None):
    """THIS PC'S SIDE OF THE BOOT-CHAIN GUARD (CONTRACT D2), decided from one console's own answer
    BEFORE anything is downloaded: may this item's bytes go into the copy the console starts the
    stem from? {"why": "", "other": "", "title": ""} when they may; why SLOT_OTHER_PROJECT with
    `other` (the repo) and `title` when another project's bytes are there; why REASON_SLOT_UNPROVEN
    when the console's copy cannot be proven to be this project. The console's own refusal (its
    409) is the second side - either one refuses.

    The slot copy's project: the console's own `from` for it; else what this PC's known-versions
    names its sha; else nothing - unproven, which is what a 3.99.5 console's copy the PC cannot name
    is. A stem with no copy in the boot chain has nothing to protect. Only a FAMILY is guarded: `fam`
    None (the catalogue says the stem is this item's alone) never refuses; FAM_UNSET (no catalogue)
    refuses only another project the console or the PC can name, never "unproven". A RETIRED PROJECT'S
    COPY IS NO REASON TO REFUSE ITS SUCCESSOR (takes_over) - and every other way round it is. AN ITEM NO
    ENTRY NAMES (a kstuff.elf of the user's own) is no project's, so any copy in a shared slot is another's:
    the PS5's own choke point says the same, and a 3.99.5 console has none."""
    out = {"why": "", "other": "", "title": ""}
    it = it or {}
    if (it.get("kind") != "payload" or it.get("ours") or it.get("place")
            or str(it.get("shape") or "") == "file"):
        return out
    mine = _s(it.get("repo")).strip().lower()
    is_fam = isinstance(fam, (list, tuple)) and len(fam) > 1
    if not (is_fam or (mine and _fam_unset(fam))) or cst is None:
        return out
    if _int(cst.get("api")) < 2:
        # A CONSOLE OLDER THAN 3.99.5 NAMES NO SLOT COPY AT ALL: nothing can prove whose it is.
        if is_fam:
            out["why"] = REASON_SLOT_UNPROVEN
        return out
    frm = slot_project(it, cst, known)
    if frm is None:
        return out
    if not frm:
        if is_fam:
            out["why"] = REASON_SLOT_UNPROVEN
        return out
    if frm.lower() != mine and not takes_over(it, frm, fam):
        out.update(why=SLOT_OTHER_PROJECT, other=frm, title=_fam_title(fam, frm))
    return out


def slot_refusal(it, cst, fam=FAM_UNSET, src_sha="", replace_other=0, known=None):
    """THIS PC'S QUESTION BEFORE A PRESS WRITES THE COPY A CONSOLE'S BOOT CHAIN STARTS (CONTRACT D2;
    4.0.0) - an Update's delivery and a tile's Send, Run or Install alike, from
    one console's own answer, before anything is downloaded or written. None when the press may go
    on; else {why, other, title, msg}: why SLOT_OTHER_PROJECT (`other` the repo in the slot, `title`
    what to call it) or REASON_SLOT_UNPROVEN, and the sentence to say.

    slot_guard's rule, with the two passes every caller makes:
      * a tile's SECOND press (`replace_other` 1, replace_other_flag) is the answer to the question
        that names both projects: nothing is refused here, and the console's apply is sent the same
        flag (console_apply);
      * a copy that already holds these very bytes (`src_sha`, on a console that names its copy's
        sha) is no reason to refuse - nothing would change.
    `fam` is family_for()'s: None or a one-member list is a stem only one project uses, never
    refused. The question matters most on a console older than 4.0.0: it has no choke point of its
    own and writes whatever it is sent, so this is the only side there."""
    if replace_other_flag(replace_other):
        return None
    if fam is None or (isinstance(fam, (list, tuple)) and len(fam) < 2):
        return None
    it = it or {}
    plat = str(it.get("platform") or "").upper()
    want = _s(src_sha).strip().lower()
    if want and cst is not None and _int(cst.get("api")) >= 2:
        rows = ((cst.get("pm") if plat == "PS5" else cst.get("gh")) or {}).get(item_stem(it)) or []
        prim = _primary(rows)
        if prim is not None and _s(prim.get("sha")).strip().lower() == want:
            return None                                 # these very bytes are there already
    g = slot_guard(it, cst, fam, known=known) or {}
    why = str(g.get("why") or "")
    if not why:
        return None
    title = str(g.get("title") or "")
    return {"why": why, "other": str(g.get("other") or ""), "title": title,
            "msg": project_refusal(why, it, title, platform=plat)}


def other_project_why(have):
    """The update row's reason for a console_have() answer: REASON_OTHER_PROJECT when another
    project's bytes are where this item starts from, REASON_SLOT_UNPROVEN when nobody can name
    them, else "". Such a row is never newer and offers no button in any bucket (CONTRACT D2). A retired
    project's copy is no such reason (REASON_REPLACES): its row is an update."""
    f = str((have or {}).get("from") or "")
    return f if f in (REASON_OTHER_PROJECT, REASON_SLOT_UNPROVEN) else ""


def project_refusal(why, it, other_title="", stem="", platform=""):
    """The sentence a D2 refusal or reason is said in (house style: what happened, what to do; no
    path, no code). "" for a `why` that is not one of D2's."""
    it = it or {}
    name = it.get("title") or it.get("id") or "This payload"
    stem = stem or item_stem(it) or "its"
    plat = str(platform or it.get("platform") or "").upper()
    where = (("Payload Manager's %s slot" % stem) if plat == "PS5"
             else ("this console's %s slot" % stem))
    if why in (SLOT_OTHER_PROJECT, REASON_OTHER_PROJECT):
        return "%s is in %s - %s was not put there." % (other_title or "Another project", where,
                                                        name)
    if why == REASON_SLOT_UNPROVEN:
        return ("This console's %s slot holds a copy this app cannot name - send the one you want "
                "from its tile." % stem)
    return ""


def read_pkg(path):
    """Title/id/version out of a package, using the app's OWN parser.

    The library and this panel must agree about what a package is, so this calls the same
    companion/pkg_meta.py the library calls rather than a second implementation that could drift.
    Since 4.0.0 that reads a PS5 package too (\\x7fFIH, \\x7fLIH - CONTRACT A1, A10): title, ids,
    contentVersion and a category made from its header (gd / gp / ac).

    ITS `platform` IS NOT THIS PANEL'S. pkg_meta calls a \\x7fCNT package "PS4" unless its title id
    starts PPSA - and a PS5 homebrew is very often a CNT package with an id like ITEM00001 or
    PKGI13337. An item's console is the folder it sits in (scan_group) or, for one not downloaded,
    the catalogue entry; the header's default never decides it.
    """
    try:
        import pkg_meta
    except Exception:
        return None
    try:
        return pkg_meta.parse_pkg(path)
    except Exception:
        return None


def folder_app(d):
    """A PS5 app folder (eboot.bin + sce_sys/param.json), or None.

    This is the RetroArch shape. It is not a package and must never be sent down the package lane;
    it goes where a game backup goes.
    """
    pj = os.path.join(d, "sce_sys", "param.json")
    if not (os.path.isfile(pj) and os.path.isfile(os.path.join(d, "eboot.bin"))):
        return None
    try:
        with io.open(pj, encoding="utf-8", errors="replace") as f:
            return json.load(f)
    except Exception:
        return None


_dirstat_memo = {}


def dir_stats(d):
    """Files and bytes under a folder-shaped app, remembered between scans.

    RetroArch alone is 3,000 files. Walking it on every live rescan - which now happens while the
    panel is open - would make the panel the most expensive thing in the app. The folder's own mtime
    changes when anything is added or removed at its top level, and for a shipped app that is the
    only thing that ever changes, so it is a sound key. A cold cache costs exactly one walk.
    """
    try:
        key = (d, os.path.getmtime(d))
    except OSError:
        return 0, 0
    hit = _dirstat_memo.get(key)
    if hit:
        return hit
    n = 0
    total = 0
    for dp, _dn, fn in os.walk(d):
        for f in fn:
            try:
                total += os.path.getsize(os.path.join(dp, f))
                n += 1
            except OSError:
                pass
    if len(_dirstat_memo) > 64:
        _dirstat_memo.clear()
    _dirstat_memo[key] = (n, total)
    return n, total


def scan(src, curated=None):
    """Every item in one payload root: Payloads\\, Homebrews\\ and (4.0.0) Game Mods\\, each x PS4|PS5
    - exactly SOURCE_LAYOUT. Paths are relative to `src`."""
    items = []
    for kind, top in SCAN_TOPS:
        for plat in PLATFORMS:
            base = os.path.join(src, top, plat)
            if not os.path.isdir(base):
                continue
            for group in sorted(os.listdir(base)):
                gdir = os.path.join(base, group)
                if not os.path.isdir(gdir):
                    continue
                items.extend(scan_group(kind, plat, group, gdir, src, curated))
    # GAME MODS (CONTRACT F6): Game Mods\<plat>\<game folder>\..., read by scan_game_mods.
    for plat in PLATFORMS:
        base = os.path.join(src, GAME_MODS, plat)
        if not os.path.isdir(base):
            continue
        for game in sorted(os.listdir(base)):
            gdir = os.path.join(base, game)
            if os.path.isdir(gdir):
                items.extend(scan_game_mods(plat, game, gdir, src, curated))
    items.sort(key=lambda it: (it["kind"], it["platform"], it["id"]))
    return items


def _ps4_bin(p, curated_payloads):
    """What a .bin in a PS4 payload folder is (4.0.0, CONTRACT E5): (id or None, version, where the version
    came from, shape, runnable, sha256).

    ELF BYTES UNDER A .bin NAME are an ELF payload like any other (shape "elf"; runnable None). A RAW one
    is shape "bin": runnable when it is under RAW_BIN_MAX and a catalogue marker names it, and otherwise
    listed and never run - GoldHEN's loader runs whatever it is handed. A .bin past that size is not a
    payload (a disc image named .bin): it is neither searched nor hashed, on every look, for ever."""
    if is_elf(p):
        if elf_fault(p):
            return None, "", "", "elf", False, sha256_cached(p)
        det, dver, dfrom = identify_elf(p, curated_payloads, "PS4")
        return det, dver, dfrom, "elf", None, sha256_cached(p)
    if os.path.getsize(p) >= RAW_BIN_MAX:
        return None, "", "", "bin", False, ""
    det, dver, dfrom = identify_elf(p, curated_payloads, "PS4")
    return det, dver, dfrom, "bin", bool(det), sha256_cached(p)


# WHAT THIS THREAD'S LOOK COULD NOT READ (4.0.0): live_catalog() hands scan() a list through this, and keeps an
# answer that has something in it only while that is still so - see _unread().
_look = threading.local()
_unread_said = set()
_row_memo = {}                  # file -> ((size, mtime_ns), what the last look that could read it made of it)


def _rows_of(path, read):
    """`read()`: the rows of one file. WHILE ANOTHER PROGRAM HOLDS IT OPEN, WHAT THE LAST LOOK SAID, as long as
    its size and time are what they were: the file is still the same one, and it stays in the panel. A
    file that was never read, or has changed since, is left out of this look (_unread)."""
    sig = None
    try:
        st = os.stat(path)
        sig = (st.st_size, getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9)))
    except OSError:
        pass
    try:
        rows = read()
    except OSError as e:
        hit = _row_memo.get(path)
        if hit and hit[0] == sig:
            return copy.deepcopy(hit[1])
        _unread(path, e)
        return []
    if sig and rows and not os.path.isdir(path):
        if len(_row_memo) > 4096:
            _row_memo.clear()
        _row_memo[path] = (sig, copy.deepcopy(rows))
    return rows


def _unread(path, e):
    """ONE FILE ANOTHER PROGRAM HOLDS OPEN IS LEFT OUT OF THIS LOOK, and nothing else is. Its sha256 raised
    for the whole scan, and the panel then showed the shipped list for as long as the lock lasted - a
    large package being copied into the folder is enough. Said once in the log, read as soon as it opens
    (live_catalog asks the file the error names)."""
    if path not in _unread_said:
        _unread_said.add(path)
        print("[payloads] %s could not be read (%s) - it is listed as soon as it can be"
              % (path, getattr(e, "strerror", "") or e.__class__.__name__))
    seen = getattr(_look, "unread", None)
    if seen is not None:
        seen.append((path, e.filename if isinstance(e.filename, str) else path))


def _readable(path):
    """Raise OSError now when the file cannot be read - before anything reads it as a file nobody knows."""
    with io.open(path, "rb") as f:
        f.read(1)


def _still_held(path):
    """Is this file there and still not to be read? (A folder never opens as a file, so it is never "held".)"""
    try:
        _readable(path)
    except OSError:
        return os.path.isfile(path)
    return False


def _elf_row(why):
    """What a row says of an .elf the gate refuses (elf_fault's word): listed, and never run."""
    return {"runnable": False, "why_not": ELF_FAULTS[why][0]}


def _own_id(it, taken):
    """An id for a file that is nobody's but the user's: its folder's name and its own - so it is the same
    at every look, whatever lies beside it, and never one of `taken` (an entry's key, another row's id)."""
    parts = str(it.get("path") or "").replace("\\", "/").split("/")[2:] or [str(it.get("group") or "")]
    if it.get("shape") != "folder":
        parts[-1] = os.path.splitext(parts[-1])[0] or parts[-1]
    base = _slugs(*parts)
    if base in taken:
        where = "%s/%s" % (it.get("root_id") or "", it.get("path") or "")
        base += "-" + hashlib.sha1(where.encode("utf-8", "replace")).hexdigest()[:6]
    return base


def _entry_ids(curated):
    """Every id the catalogue itself uses: an entry's key and the id an offer of it gets (_offer_row)."""
    out = set()
    for section in ("payloads", "homebrews"):
        for k, c in ((curated or {}).get(section) or {}).items():
            out.add(k)
            if isinstance(c, dict):
                out.add(slug(c.get("title") or k) or k)
    return out


def _settle_folder(rows, group, plat, curated):
    """WHOSE NAME DO THE UNMARKED PAYLOADS OF ONE FOLDER TAKE (4.0.0)? Each took the folder's, and two files of
    one id were folded into one tile: four tools in "My tools" were one tool, and a stranger in the folder
    of an entry became that entry's item - which an Update then replaces.

      one unmarked file       is what its folder says, as it always was - unless the folder is named after
                              an entry whose marker ANOTHER file here carries;
      several, entry's folder those whose name holds the entry's `asset` are taken for it, the rest are not;
      several, any other      each is a tile of its own.
    A file that is not the folder's gets an id and a title of its own and wears no entry (`_nobody`,
    apply_curated). A file a marker names, and one that is listed and never run, has its id already."""
    loose = [r for r in rows if r.get("identified_by") == "folder" and r.get("shape") == "elf"
             and r.get("runnable") is not False and not r.get("ours")]
    if not loose:
        return
    key = slug(group)
    c = ((curated or {}).get("payloads") or {}).get(key)
    c = c if isinstance(c, dict) and curated_serves(c, plat) else None
    # (Our own entry is never a folder's word: what wears it is handed over to a running console. Nor is a retired
    # project's: it names that project's bytes and nothing else, and a file no marker names is the user's own.)
    carried = (any(r.get("id") == key for r in rows if r not in loose)
               or bool((c or {}).get("ours") or (c or {}).get("retired")))
    needle = str((c or {}).get("asset") or "").lower()
    taken = _entry_ids(curated)
    # (a second copy of the same file is not a second file)
    alone = len(set((plain_name(os.path.basename(str(r.get("path") or ""))).lower(), r.get("sha256")) for r in loose)) == 1
    for r in loose:
        name = os.path.basename(str(r.get("path") or ""))
        if not carried and (alone or (needle and needle in name.lower())):
            continue
        r["id"], r["title"] = _own_id(r, taken), os.path.splitext(name)[0]
        if c is not None:
            r["_nobody"] = True


def scan_group(kind, plat, group, gdir, src, curated=None):
    out = []
    for name in sorted(os.listdir(gdir)):
        out.extend(_rows_of(os.path.join(gdir, name),
                            lambda: _scan_names(kind, plat, group, gdir, src, curated, [name])))
    if kind == "payload":
        _settle_folder(out, group, plat, curated)
    return out


def _scan_names(kind, plat, group, gdir, src, curated, names):
    """scan_group()'s rows for `names` of one folder. Raises OSError for a file that cannot be read."""
    out = []
    gslug = slug(group)
    opened = read_unpacked_note(gdir) if kind == "homebrew" else {}
    for name in names:
        p = os.path.join(gdir, name)

        if os.path.isdir(p):
            pj = folder_app(p)
            if pj and kind == "homebrew":
                nfiles, total = dir_stats(p)
                tid = (pj.get("titleId") or name or "").strip()
                loc = (pj.get("localizedParameters") or {})
                title = ((loc.get(loc.get("defaultLanguage") or "en-US") or {}).get("titleName")
                         or group)
                # THE RELEASE, IF WE PUT IT THERE. param.json's version belongs to the app and
                # never moves; the release tag is the thing the update lane can compare. When both
                # are known the release wins and `version_from` says so, which is what stops a
                # just-downloaded emulator reporting an update to itself.
                rtag = read_release_note(p)
                pver = pj.get("masterVersion") or pj.get("contentVersion") or ""
                out.append({
                    "id": tid or gslug, "kind": kind, "platform": plat, "group": group,
                    "shape": "folder", "path": os.path.relpath(p, src).replace("\\", "/"),
                    "title": title, "title_id": tid,
                    "content_id": pj.get("contentId") or "",
                    "version": rtag or pver,
                    # "release" when we wrote it down, "param" when it is the app's own number -
                    # which cannot be lined up against a release tag at all.
                    "version_from": "release" if rtag else ("param" if pver else ""),
                    "app_version": pver,
                    "files": nfiles, "size": total,
                })
                # WHICH ARCHIVE IT CAME OUT OF, for the one question mark_opened() asks (never shipped).
                asha = str(read_release_doc(p).get("sha256") or opened.get(name.lower()) or "")
                if asha:
                    out[-1]["_from_archive"] = asha
            continue

        low = name.lower()
        if low.endswith((".elf", ".bin", ".zip", ".pkg")):
            _readable(p)
        if kind == "homebrew" and low.endswith(".elf"):
            # A HELPER IS NOT CATALOGUED, AND THAT IS DELIBERATE.
            #
            # 688e679 catalogued every .elf found under Homebrews/ as kind:"payload", to give the
            # two helpers that an emulator will not start without a Run button. It cost more than
            # it bought: four rows appeared in the Payloads grid named after other people's
            # projects ("PS5SX2 - PS5SXHelper", "PS5X360 - PS5X360-AutoLog"), and because a helper
            # has no repo of its own, four MORE rows appeared in the Download drawer that nothing
            # could ever fetch - which is four of the five that badge counts on a console with no
            # PC. The owner's words: "Emulators, autologs and installers of emulators shouldnt go
            # there."
            #
            # NOTHING IS LOST, AND FROM 3.99.0 THAT IS FINALLY TRUE. This comment used to say
            # "send_extras already ... sends it with its emulator", and it did not: send_extras
            # copies data trees. The helper was downloaded beside the emulator and stayed on the
            # PC. send_helpers() now puts each one in Payload Manager's folder when its emulator
            # is installed, and never starts it - see the note there. Being a tile was never what
            # made them work: at 3.96.0, which is the panel the owner describes as perfect, an
            # .elf under Homebrews/ fell through every branch exactly like this.
            continue

        if kind == "payload" and low.endswith(".elf"):
            # CONTENT FIRST, FOLDER SECOND. The marker inside the binary decides what this is; the
            # folder name is only the fallback for something we have never seen before.
            det, dver, dfrom = (None, "", "")
            why = elf_fault(p)
            # OURS BY ITS BYTES OR BY ITS NAME (4.0.0: the bytes too - a browser calls a second download
            # "PKG-MUTANT-SHOP (1).elf"). Its `file` is the name every lane knows it by.
            mine = ours_name(name)
            if not why:
                det, dver, dfrom = identify_elf(p, (curated or {}).get("payloads"), plat)
            if det == OURS_ID:
                con = ours_console(p)
                mine = OURS[con == "PS4"] if con else mine or (
                    OURS[1] if ours_ps4_name(plain_name(name)) or plat == "PS4" else OURS[0])
            elif mine and det:
                det, dver, dfrom = None, "", ""          # our name, and no build of ours inside it
            ver = dver or version_from_name(name)
            out.append({
                "id": det or gslug, "kind": kind, "platform": plat, "group": group,
                "shape": "elf", "path": os.path.relpath(p, src).replace("\\", "/"),
                "file": mine or (plain_name(name) if det else name), "title": group, "version": ver,
                "version_from": (dfrom or ("name" if ver else "")),
                "identified_by": "content" if det and not (det == OURS_ID and name in OURS) else "folder",
                "size": os.path.getsize(p), "sha256": sha256_cached(p),
                "ours": bool(mine) and not why,
            })
            if why:
                out[-1].update(_elf_row(why), file=name, title=os.path.splitext(name)[0])
                out[-1]["id"] = _own_id(out[-1], _entry_ids(curated))
        elif (kind == "payload" and plat == "PS4" and low.endswith(".bin")
              and not placed_key(name, (curated or {}).get("payloads"))):
            # A PS4 PAYLOAD MAY BE A .bin (4.0.0, CONTRACT E5) - ps4debug-NG is published as nothing else.
            # Never on a PS5, whose loader takes ELF files only.
            det, dver, dfrom, shape, runnable, bsha = _ps4_bin(p, (curated or {}).get("payloads"))
            bsize = os.path.getsize(p)
            ver = dver or version_from_name(name)
            known = det is not None or (shape == "elf" and runnable is not False)
            it = {
                # AN UNRECOGNISED RAW FILE IS NOT THE FOLDER'S PROJECT: it keeps an id of its own, so it
                # never takes the entry its folder is named after (see apply_curated's `runnable`).
                "id": det or (gslug if known else slug("%s-%s" % (group, proc_stem(name))) or gslug),
                "kind": kind, "platform": plat, "group": group,
                "shape": shape, "path": os.path.relpath(p, src).replace("\\", "/"),
                "file": name, "title": group if known else os.path.splitext(name)[0],
                "version": ver, "version_from": (dfrom or ("name" if ver else "")),
                "identified_by": "content" if det else "folder",
                "size": bsize, "sha256": bsha, "ours": False,
            }
            if det and shape == "elf":
                it["file"] = plain_name(name)
            if shape == "bin":
                it["runnable"] = runnable
            elif runnable is False:
                it.update(_elf_row(elf_fault(p)))
            out.append(it)
        elif kind == "payload" and placed_key(name, (curated or {}).get("payloads")):
            # A FILE THAT IS DELIVERED, NOT RUN. Some things in this folder are not an ELF at all:
            # the YouTube-app autoloader is a data image and an update archive that its own
            # program reads from a fixed path. The curated entry says where (`place`), and the
            # file is recognised by the name and type that entry describes - there is no binary
            # marker to read out of something that is not a binary. Shape "file": never handed to
            # a payload loader, never opened, written under the exact name the entry gives.
            pkey = placed_key(name, (curated or {}).get("payloads"))
            try:
                psize = os.path.getsize(p)
            except OSError:
                continue
            out.append({
                "id": pkey, "kind": kind, "platform": plat, "group": group,
                "shape": "file", "path": os.path.relpath(p, src).replace("\\", "/"),
                "file": name, "title": group,
                "version": read_release_note(gdir), "version_from":
                    ("release" if read_release_note(gdir) else ""),
                "identified_by": "name",
                "size": psize, "sha256": sha256_cached(p),
                "ours": False,
            })
            # ...AND WHETHER THE ENTRY'S MARKER IS IN IT (4.0.0), the one thing that makes two such files
            # copies of one (_proven_as).
            mk = str((((curated or {}).get("payloads") or {}).get(pkey) or {}).get("marker") or "")
            out[-1]["_marked"] = bool(mk) and _marker_in(p, mk)
        elif kind == "homebrew" and low.endswith(".zip"):
            # A ZIP IS HOW MOST OF THE EMULATORS SHIP. Nothing here read one, so a download that
            # had plainly arrived - the file sitting in the folder it was put in - was invisible
            # to the catalogue, and its tile went on offering the download for ever.
            # It is not opened: what is inside is the console's business, and reading a 700 MB
            # archive on every folder scan to learn something the catalogue already states would
            # cost far more than it tells us. Identified by its folder, like a folder app.
            try:
                zsize = os.path.getsize(p)
            except OSError:
                continue
            # THE TITLE ID, WHEN THE NAME CARRIES IT. Several of these ship as PPSA50011.zip or
            # PPSA97358.zip - the console's own id for the app. That is what the panel matches
            # against the console's installed list, so picking it up here is the difference
            # between a tile that can say "Installed" and one that can only say it is on this PC.
            # Nothing is invented: no id in the name means no id, and the tile says less.
            ztid = ""
            zm = re.search(r"(?:PPSA|CUSA|PLAS|NPXS)\d{4,5}", name, re.I)
            if not zm:
                zm = re.search(r"(?:PPSA|CUSA|PLAS|NPXS)\d{4,5}", group, re.I)
            if zm:
                ztid = zm.group(0).upper()
            out.append({
                "id": gslug, "kind": kind, "platform": plat, "group": group,
                "shape": "zip", "path": os.path.relpath(p, src).replace("\\", "/"),
                "file": name, "size": zsize, "sha256": sha256_cached(p),
                "title_id": ztid,
                "version": "", "version_from": "",
                "identified_by": "folder",
                # Which app is inside, and when the file was put here: what tells an older archive of one
                # app from a newer one, whose own version is nowhere (mark_superseded; never shipped).
                "_app_tid": zip_app(p)[0], "_mtime": os.path.getmtime(p),
            })
            if not name_key(group) and not re.search("[0-9]", group):
                out[-1]["title"] = group          # its id is a hash then, and a tile with no title shows the id

        elif kind == "homebrew" and low.endswith(".pkg"):
            # THE HEADER FIRST (CONTRACT A10): pkg_meta reads PS4 and PS5 packages alike, so the
            # Internet Browser's \x7fFIH package is read like any other; the param.json search is
            # the fallback for a header it cannot read. The item's console is `plat` - THE FOLDER -
            # never the header's "PS4" default for a CNT package without a PPSA id (read_pkg).
            m = read_pkg(p) or {}
            pj = None if m else param_json_in(p)
            tid = (m.get("title_id") or "").strip()
            cid = (m.get("content_id") or "").strip()
            title = (m.get("title") or "").strip()
            unreadable = not m
            if pj:
                cid = cid or (pj.get("contentId") or "")
                loc = (pj.get("localizedParameters") or {})
                title = title or ((loc.get(loc.get("defaultLanguage") or "en-US") or {})
                                  .get("titleName") or "")
            if not tid and cid:
                mm = re.match(r"[A-Z0-9]{6}-([A-Z0-9]{9})_", cid)
                if mm:
                    tid = mm.group(1)
            out.append({
                "id": tid or gslug, "kind": kind, "platform": plat, "group": group,
                "shape": "pkg", "path": os.path.relpath(p, src).replace("\\", "/"),
                "file": name, "title": title or group, "title_id": tid, "content_id": cid,
                # THE FILENAME WINS ONLY WHEN param.sfo IS DEMONSTRABLY STALE, which is when it
                # sits BEHIND the version the file's own name states. param.sfo's APP_VER is the
                # right answer wherever it is maintained; one entry here shipped 01.00 in every
                # release including v1.10.0, so comparing that against a release tag offered the
                # same update for ever - pressing Update fetched a byte-identical 85 MB package,
                # the next scan re-read 01.00, and the row came back.
                # NOT "prefer the filename", which was this fix's own first bug: the first number
                # in "PS4-Xplorer 2.0 (LAPY20009) - 2.08.pkg" is part of the product name, so
                # that read 2.0 where param.sfo correctly says 02.08. A filename number that is
                # LOWER is an incidental match, not a version.
                # version_from is set only in the case it is true of, so every other .pkg row
                # keeps the comparison it has today - marking them "param" would make the two
                # "a param number is not a release tag" guards refuse to compare DolphinPS4 and
                # Itemzflow, which compare perfectly well.
                "version": _pkg_version(name, m)[0],
                "version_from": _pkg_version(name, m)[1],
                # What the package says about itself, kept beside the comparable number - the
                # panel already shows this when the two differ.
                "app_version": (m.get("app_ver") or m.get("version") or ""),
                "category": m.get("category") or "",
                "size": os.path.getsize(p), "sha256": sha256_cached(p),
                # NOT A FAILURE, A FACT. A package whose header nothing here can read is still
                # listed, and the console decides - carried with the flag set rather than dropped.
                # (Until 4.0.0 that was every PS5 package; since A10 it is only a damaged one.)
                "unreadable": unreadable,
            })
            if opened.get(low):
                out[-1]["_from_archive"] = opened[low]
    return out


_GAME_TID_RE = re.compile(r"[A-Z]{4}[0-9]{5}")

# WHAT CHANGES FROM ONE COPY OF A MOD TO THE NEXT, at the end of its file name (CONTRACT F6): a copy
# suffix Windows adds (_COPY_RE) and a version after a space, "_", or "-" ("x v0.4c", "x_v0.4b", "x-0.4b").
# A NUMBER IS A VERSION ONLY WITH A DOT IN IT OR A "v" BEFORE IT: unlock-30fps, -60fps and -120fps are three
# mods, not three versions of one. A console suffix names a build and stays.
_MOD_TAIL_RE = re.compile(r"[ _-](?:v\d+(?:\.\d+)*|\d+(?:\.\d+)+)[a-z0-9]*(?=(?:[ ._-]ps[45])?$)", re.I)


def _mod_stem(name):
    """An unmarked Game Mods file's own name: the same for every copy and every version of it.

    proc_stem() is the rule the page and both consoles share (E8), and it strips a version only
    after "-" or "_". A file name keeps whatever its download gave it, so "LeonidaLoader v0.4c.elf"
    and "leonidaloader_v0.4b (1).elf" are the same mod as "LeonidaLoader_v0.4b.elf" - read through
    proc_stem they became three items instead of one item and two superseded copies. Repeated until
    nothing changes, like proc_stem."""
    n = (name or "").strip().lower()
    if n.endswith((".elf", ".bin")):
        n = n[:-4]
    for _round in range(6):
        m = _MOD_TAIL_RE.sub("", _COPY_RE.sub("", n).rstrip()).rstrip()
        if m == n or not m:
            break
        n = m
    return n


def scan_game_mods(plat, game, gdir, src, curated=None):
    """Game Mods\\<plat>\\<game folder>\\: per-game payloads and mods (CONTRACT F6, C7).

    Two shapes, nothing deeper: <game folder>\\<file> and <game folder>\\<item folder>\\<file>.
    Files are .elf on both consoles and .bin on a PS4 (CONTRACT E5, _ps4_bin). The group is the item folder
    when there is one, else the game folder. A file is identified by the marker inside it first, exactly
    as under Payloads\\ - a renamed copy is still itself; an ELF no marker names becomes a games item
    of its own: game.name is the game folder's name and title_ids every PPSA/CUSA-shaped id in the
    folder or file names. Its version: the marker's, else the release note in its own folder when that
    note names this file (or names none), else the file name's.

    NEVER A LIBRARY ROOT: a .pkg here is not a game and not a homebrew - nothing but the files above
    is listed, and the library's walker never enters Game Mods."""
    out = []
    try:
        names = sorted(os.listdir(gdir))
    except OSError:
        return out

    def one(folder, p):
        return _rows_of(p, lambda: [x for x in (_game_mod_item(plat, game, folder, p, src, curated),) if x])
    for name in names:
        p = os.path.join(gdir, name)
        if os.path.isdir(p):
            try:
                inner = sorted(os.listdir(p))
            except OSError:
                continue
            rows = []
            for n2 in inner:
                rows.extend(one(name, os.path.join(p, n2)))
            _settle_mods(rows, game, name, plat, curated)
            out.extend(rows)
            continue
        out.extend(one("", p))
    return out


def _settle_mods(rows, game, folder, plat, curated):
    """The unmarked files of one item folder (see _settle_folder): one mod - every copy and version of it
    (_mod_stem) - is the folder's item, and two different ones are two items of their own. A folder named
    after an entry makes no file that entry's when another file in it carries the marker."""
    loose = [r for r in rows if r.get("identified_by") == "folder" and r.get("runnable") is not False]
    stems = set(_mod_stem(os.path.basename(r["path"])) for r in loose)
    c = ((curated or {}).get("payloads") or {}).get(slug(folder))
    c = c if isinstance(c, dict) and curated_serves(c, plat) else None
    carried = any(r.get("id") == slug(folder) for r in rows if r not in loose)
    needle = str((c or {}).get("asset") or "").lower()
    for r in loose:
        name = os.path.basename(r["path"])
        if len(stems) > 1 or (c is not None and carried):
            r["id"] = _slugs(game, folder, _mod_stem(name))
            r["title"] = os.path.splitext(name)[0]
        if c is not None and (carried or (len(stems) > 1 and not (needle and needle in name.lower()))):
            r["_nobody"] = True


def _game_mod_item(plat, game, folder, p, src, curated):
    """One row of scan_game_mods(), or None for a file that is not a game payload."""
    name = os.path.basename(p)
    low = name.lower()
    is_bin = plat == "PS4" and low.endswith(".bin")
    if _working_name(low) or not (low.endswith(".elf") or is_bin) or not os.path.isfile(p):
        return None
    group = folder or game
    shape, runnable, bsha, why = "elf", None, None, ""
    _readable(p)
    if is_bin:
        det, ver, vfrom, shape, runnable, bsha = _ps4_bin(p, (curated or {}).get("payloads"))
        why = elf_fault(p) if shape == "elf" and runnable is False else ""
    else:
        why = elf_fault(p)
        det, ver, vfrom = ((None, "", "") if why else
                           identify_elf(p, (curated or {}).get("payloads"), plat))
    if not ver:
        doc = read_release_doc(os.path.dirname(p))
        named = str(doc.get("asset") or "")
        if doc.get("tag") and (not named or named.lower() == low):
            ver, vfrom = str(doc.get("tag")), "release"
    if not ver:
        ver = version_from_name(name)
        vfrom = "name" if ver else ""
    size = os.path.getsize(p)
    it = {
        # THE GAME IS PART OF AN UNNAMED FILE'S ID: two games may well each hold a "Menu" folder or
        # an "fpsunlock.elf", and one id for both would make one of them a duplicate of the other.
        # ...AND THE FILE'S SPELLING IS NOT: every copy and version of one mod is one id (_mod_stem).
        "id": det or _slugs(game, folder or _mod_stem(name)),
        "kind": "payload", "platform": plat, "group": group,
        "shape": shape, "path": os.path.relpath(p, src).replace("\\", "/"),
        "file": plain_name(name) if det else name, "title": folder or os.path.splitext(name)[0],
        "version": ver, "version_from": vfrom,
        "identified_by": "content" if det else "folder",
        "size": size, "sha256": sha256_cached(p) if bsha is None else bsha,
        "ours": False,
    }
    if shape == "bin":
        it["runnable"] = runnable
    elif why:
        it.update(_elf_row(why), title=os.path.splitext(name)[0])
        it["id"] = _own_id(it, _entry_ids(curated))
    if not det:
        # WHICH MOD IT IS, BY NAME - and whether it states a version that can be ranked (mark_superseded; never
        # shipped).
        _ms = _mod_stem(name)
        it["_mod"] = (game.lower(), folder.lower(), _ms, bool(version_tuple(ver)))
        tids = []
        for t in _GAME_TID_RE.findall("%s %s %s" % (game, folder, name)):
            if t not in tids:
                tids.append(t)
        it["game"] = {"name": game, "folder": game, "title_ids": tids}
    return it


def placed_key(name, table):
    """The curated payload key a non-ELF file belongs to, or "".

    Only an entry that says `place` can claim one, and only for a file whose name carries the
    entry's `asset` and ends in its `ext`. The files its `extras` describe are not claimed: like a
    helper beside an emulator, they travel with the entry rather than being entries themselves.
    """
    low = str(name or "").lower()
    if _working_name(low) or low.endswith(UNPACKED_SUFFIX):
        return ""
    for key, c in (table or {}).items():
        if not isinstance(c, dict) or not c.get("place"):
            continue
        ext = str(c.get("ext") or "").lower()
        needle = str(c.get("asset") or "").lower()
        if ext and needle and low.endswith(ext) and needle in low:
            return key
    return ""


def _curated_source(it, c):
    """Carry a non-GitHub download source onto an item, resolved for ITS console.

    One curated entry serves both platforms and this field does not: pkg-zone publishes Itemzflow's
    PS4 and PS5 builds behind separate links, which is the whole of "download each version
    respectively ps4 or ps5". So source_match may be written as a dict keyed by platform and is
    collapsed here, once, to the one string this item needs - nothing downstream has to know the
    field can be either shape.

    Done in its own function rather than inside the whitelists above because `data_dirs` and
    `extras` are a dict and a list that must be copied WHOLE; resolving every dict per platform
    would quietly empty them.
    """
    plat = str(it.get("platform") or "").upper()
    for k in ("source_index", "source_match", "source_api"):
        v = c.get(k)
        if v is None:
            continue
        if isinstance(v, dict):
            v = v.get(plat) or v.get(plat.lower()) or ""
        if v:
            it[k] = v
    # BOTH HALVES OR NEITHER. Half a direct source is worse than none: the page would offer a
    # download it cannot address, and the GitHub lane it would otherwise have used is skipped.
    # (`source_api` only says how the index is read - is_pkg_zone - so it goes with them.)
    if not (it.get("source_index") and it.get("source_match")):
        it.pop("source_index", None)
        it.pop("source_match", None)
        it.pop("source_api", None)
    # THE SAME COLLAPSE FOR THE TWO OTHER FACTS THAT DIFFER BY CONSOLE.
    #   needs    what has to be running on THAT console for this to work at all. The case it
    #            was written for was one package for both consoles that needed nothing extra on a
    #            PS4 and asked etaHEN for two services on a PS5 - so the sentence belongs to one
    #            platform's row, not to the entry. That entry was removed in 3.99.1 and no other
    #            carries `needs`; the collapse costs nothing and the next one will want it.
    #   bundled  the file this app carries for that console when there is nowhere to download it.
    # A plain string means "the same for every console this entry serves".
    #   bundled_with  the folder of files published beside that one (4.0.0).
    for k in ("needs", "bundled", "bundled_with"):
        v = c.get(k)
        if v is None:
            continue
        if isinstance(v, dict):
            v = v.get(plat) or v.get(plat.lower()) or ""
        if v:
            it[k] = str(v)
        else:
            it.pop(k, None)


def _pkg_version(name, sfo):
    """(version, version_from) for a .pkg, out of its param.sfo and its filename.

    The rule and the measurement that produced it are stated at the call site in scan_group.
    Returns version_from "name" ONLY when the filename's number is strictly newer than
    param.sfo's, which is the one case where param.sfo is proven stale; "" otherwise, so every
    row that compares correctly today goes on doing so.
    """
    vn = version_from_name(name) or ""
    vp = str((sfo or {}).get("app_ver") or (sfo or {}).get("version") or "")
    if vn and (not vp or newer_than(vn, vp)):
        return vn, "name"
    return (vp or vn or ""), ""


# EVERY CURATED FIELD A CATALOGUE ROW CARRIES, ONCE (4.0.0). A scanned row (apply_curated) and an offer
# (_offer_row) each had a list of their own, and a field added to one reached half the rows: the
# page, the consoles and this PC all read it off the row. What the two do not share stands at each.
CURATED_FIELDS = (
    # `marker` travels with the item because the update lane checks it INSIDE a download before
    # letting it replace a working payload.
    "title", "blurb", "port", "autostart", "layer", "repo", "asset", "marker", "probe",
    # `ext` matters even for an installed one: pick_asset otherwise only ever accepts .pkg for a
    # homebrew and .elf for a payload, and several of these ship a .zip.
    "ext", "extras", "emulates", "fw", "homepage", "note", "source_only", "catalog", "data_dirs",
    # 3.99: one named file that travels with an item (data_files), and a file that is delivered to one
    # fixed path on the console instead of being run or installed (place). Both are copied whole;
    # the _README describes each.
    "data_files", "place", "console_lines",
    # 3.99.3: the entries this one is installed together with - see partners().
    "with",
    # 3.99.4: the app's own param.json version follows its release tag (param_is_tag), or each build
    # is numbered apart from the project's tags (own_numbers()) - see the _README.
    "param_is_tag", "own_numbers",
    # 3.99.5 (CONTRACT F2): what an Update does to it while it runs, whether its restart can take a
    # running game with it, the name Payload Manager reports for it, whether its releases share one
    # length, the one console folder an app has to live in, and what an Update of it changes.
    "on_update", "game_guard", "proc", "same_size", "app_root", "note_update",
    # 4.0.0 (CONTRACT E1), each described in the _README: which part of the panel lists it and what it
    # does for which game; what it must not run beside and whose marker it beats; that it has no
    # upstream; the one name it lands under; that only a full release is taken; the data pack it is;
    # the title an installer creates and the file that says its version; where an emulator reads its
    # games; and the sentence a tile adds to its question.
    "section", "game", "conflicts", "overrides", "local_only", "file_as", "stable_only", "pack_dir",
    "installs", "version_file", "rom_homes", "confirm_note",
    # ...the console folders its program reads the user's own files from...
    "make_dirs",
    # ...how long a start of it counts for one that leaves nothing to look for - see works()
    "stays",
    # ...and the entries that have to work before it is started - see requires_of()
    "requires",
    # 4.0.2 (the firmware rule, fw_range_for and fw_variant): which firmware it is made for, its builds for each
    # firmware, the firmware its releases added by version, and that it is never sent while a console's
    # firmware is not known. Copied whole, never collapsed by console: the rule picks the console's own.
    "fw_range", "variants", "fw_since", "fw_layer",
    # 4.0.3: the one thing to know before pressing it, which the tooltip shows after the blurb (`must`), and the newest
    # release an entry's fw_range or fw_since was verified against (`fw_upto`, read by fw_range_for and the page's twin).
    "must", "fw_upto")


def requires_of(it):
    """The entry ids that have to be at work before this one is started (4.0.0): its own `requires` - OnionHEN's kstuff -
    and its `game` block's, Leonida Menu's debugger. The page reads the same two."""
    it = it or {}
    g = it.get("game") if isinstance(it.get("game"), dict) else {}
    out = []
    for v in (it.get("requires"), g.get("requires")):
        for x in (v if isinstance(v, (list, tuple)) else ()):
            x = str(x or "").strip()
            if x and x not in out:
                out.append(x)
    return out


def conflicts_of(it):
    """The entry ids this one must never run beside (CONTRACT AR1): its own `conflicts` - a non-game
    entry's, such as Kraken Mount against ShadowMountPlus - and its `game` block's."""
    it = it or {}
    g = it.get("game") if isinstance(it.get("game"), dict) else {}
    out = []
    for v in (it.get("conflicts"), g.get("conflicts")):
        for x in (v if isinstance(v, (list, tuple)) else ()):
            x = str(x or "").strip()
            if x and x not in out:
                out.append(x)
    return out


def conflict_running(it, items, cst, apps=None):
    """THE PAYLOAD THAT MUST STOP BEFORE THIS ONE STARTS (CONTRACT E7.7): the catalogue row of the other half
    of a top-level `conflicts` pair while it works, or None. Read both ways round - the catalogue writes the
    pair once, on Kraken Mount - for this item's console, from that console's own answer. A game item's
    conflicts are asked about on its tile, never refused, and are not this function's business.
    AT WORK, OR THERE FOR THIS BOOT (loaded_once): a homebrew enabler that was loaded cannot be stopped, and what
    of it still has a process says nothing about what it has changed."""
    it = it or {}
    plat = str(it.get("platform") or "").upper()
    if it.get("kind") != "payload" or cst is None:
        return None

    def ids(row):
        return {str(row.get("curated_key") or ""), str(row.get("id") or "")} - {""}

    def names(row):
        v = row.get("conflicts")
        return set(str(x) for x in (v if isinstance(v, (list, tuple)) else ()))

    for o in items or []:
        if (o.get("kind") != "payload" or str(o.get("platform") or "").upper() != plat
                or o.get("superseded") or ids(o) & ids(it)):
            continue
        if (names(it) & ids(o)) or (names(o) & ids(it)):
            if works(o, console_facts(o, cst, apps or [])) or (cst.get("answered", True) is not False and loaded_once(o, cst)):
                return o
    return None


def apply_curated(items, curated):
    for it in items:
        section = "payloads" if it["kind"] == "payload" else "homebrews"
        table = curated.get(section, {})
        tid = str(it.get("title_id") or "").strip().upper()
        # WHICH KEY MATCHED, recorded on the item. There are four ways in and they have a
        # precedence; a test that re-derives them is a second copy of this rule that can disagree
        # with it, and the one gate that watches for an unreachable curated entry was exactly that.
        # ...AND ONLY AN ENTRY FOR THIS ITEM'S CONSOLE. A PS4 folder called "PS4Mount" slugs to
        # the PS5 entry's key, and the key alone handed that PS4 item gasb07's PS5 project as its
        # upstream - see curated_serves().
        plat = it.get("platform")
        ckey = ""
        # A RAW .bin NOTHING NAMES IS NOBODY'S (4.0.0, CONTRACT E5): not its folder's entry either, whose
        # upstream, warnings and Run button it would otherwise wear.
        # ...NOR IS A FILE THE SCAN KNOWS IS NOT ITS FOLDER'S ENTRY (_settle_folder).
        nobody = it.pop("_nobody", False)
        if it.get("runnable") is False or nobody:
            table = {}
        for cand in (it.get("title_id") or "", it["id"], slug(it.get("group", ""))):
            if cand and cand in table and curated_serves(table.get(cand), plat):
                if (table.get(cand) or {}).get("retired") and it.get("identified_by") != "content":
                    continue                         # (a retired project's entry: by the marker alone)
                ckey = cand
                break
        c = table.get(ckey) if ckey else None
        if not c and tid:
            for k2, c2 in table.items():
                if (str((c2 or {}).get("title_id") or "").strip().upper() == tid
                        and curated_serves(c2, plat)):
                    ckey, c = k2, c2
                    break
        c = c or {}
        it["curated_key"] = ckey if c else ""
        for k in CURATED_FIELDS + ("ours",):
            if k in c and c[k] is not None and (k != "title" or c[k]):
                it[k] = c[k]
        _curated_source(it, c)
        it.setdefault("port", 0)
        it.setdefault("autostart", False)
        it.setdefault("repo", None)
        _local_only(it)
        _pack_ours(it)
        it["curated"] = bool(c)
        # Everything apply_curated() is handed came from a directory scan, so the file is here.
        # available_items() below produces the other kind.
        it.setdefault("have", True)
    return items


def _local_only(it):
    """AN ITEM WITH NO UPSTREAM HAS NONE ON ANY LANE (4.0.0, CONTRACT F6): whatever a row of a `local_only`
    entry was given, it names no project, no page and no file this app carries."""
    if it.get("local_only"):
        it["repo"] = None
        for k in ("source_index", "source_match", "source_api", "bundled", "bundled_with"):
            it.pop(k, None)


def _pack_ours(it):
    """A DATA PACK THAT WOULD REPLACE A FOLDER THIS APP OR PAYLOAD MANAGER OWNS IS NO PACK (4.0.0, CONTRACT
    E7.12): the row loses its map, so no lane of this PC ever sends it, and says so - unpack_zip answers
    with the refusal. The generator refuses such an entry before a catalogue is written, and a PS5 refuses
    it as well (pack_dest_ours); this is the same answer before a byte goes out."""
    m = it.get("pack_dir")
    if isinstance(m, dict) and any(pack_dest_ours(d) for d in m.values()):
        it.pop("pack_dir")
        it["pack_refused"] = True


def _drop_name(c):
    """What a local-only item's file is called, for the tile that says where to put one: the marker's own
    word, any version, the entry's type - "LeonidaLoader_v*.elf". "" when the marker has no such word."""
    word = re.sub(r"[^A-Za-z0-9]+", "", str(c.get("marker") or ""))
    return "%s_v*%s" % (word, str(c.get("ext") or ".elf").lower()) if word else ""


def already_here(c, key, items):
    """Is the thing this curated entry describes ALREADY in the folder, under any name?

    It very often is, under a name that shares nothing with the catalogue's. The owner's RetroArch
    sits in "RetroArch - Alpha 5 - PS5" and the entry for it is keyed `retroarch-ps5`: matching on
    the id alone offered a fresh 261 MB download of an emulator that was already installed and
    working, which is the one thing this list must never do.

    Three ways to recognise it, in order of how much they prove:
      * the console's own title id - PPSA99169 is PPSA99169 whoever named the folder;
      * the upstream it came from, WHEN NEITHER SIDE'S ID CONTRADICTS IT (see below);
      * the id, which is what matched before and still catches the simple case.
    A match on any of them means the panel should be offering an UPDATE, not a download, and the
    update drawer is already looking at the present copy.

    "TWO ENTRIES FOR ONE REPO ARE THE SAME PROGRAM" IS FALSE, AND IT COST THE OWNER AN ENTRY.
    RArch publishes its front end (BGEN00070) and its 116 cores (BGEN00071) as two packages in one
    release. The moment he downloaded the front end, the cores matched on the shared repo, counted
    as "already here", and left the catalogue altogether - so the one thing he still needed could
    not be offered at all. The repo still matches, because an entry that knows no title id has
    nothing else to be recognised by; it stops mattering the moment both sides name an id and the
    ids differ. Same rule as _merged() and the page's phbDedupePrograms.
    """
    tid = str(c.get("title_id") or "").strip().upper()
    repo = str(c.get("repo") or "").strip().lower()
    ids = set()
    for i in items:
        ids.add(i.get("id"))
        itid = str(i.get("title_id") or "").strip().upper()
        if tid and itid == tid:
            return True
        if repo and str(i.get("repo") or "").strip().lower() == repo:
            if not (tid and itid and tid != itid):
                return True
    return key in ids or (slug(c.get("title") or key) or key) in ids


def available_items(curated, items):
    """Curated entries marked `catalog` that are NOT in the folder, as items the panel can show.

    THE CATALOGUE COULD ONLY EVER DESCRIBE A FILE THAT WAS ALREADY ON DISK. Every item came out of
    scan(), so the panel's answer to "what is there?" and its answer to "what exists?" were the
    same list - and an emulator nobody had downloaded yet could not be mentioned at all, let alone
    offered. These fill that gap: same shape as a scanned item, `have` false, and a `dest_dir`
    saying where the download belongs, because there is no existing path to derive it from.

    `items` is what the folder scan found, so nothing already here is listed as available - see
    already_here() for the three ways one of these is recognised under a different name.
    """
    out = []
    for section, kind in (("payloads", "payload"), ("homebrews", "homebrew")):
        for key, c in (curated.get(section) or {}).items():
            if not c.get("catalog"):
                continue
            # ONE ENTRY MAY SERVE BOTH CONSOLES, and then it is offered once per console. Itemzflow
            # and PS4-Xplorer are single entries keyed by a title id both consoles share; with only a
            # single `platform` to say, neither could be offered at all, so both existed in the
            # panel only because the folder this catalogue was BUILT from happened to hold them.
            plats = c.get("platforms")
            if not isinstance(plats, (list, tuple)) or not plats:
                plats = [c.get("platform")]
            for plat in plats:
                it = _offer_row(kind, key, c, str(plat or "").upper(), items)
                if it is not None:
                    out.append(it)
    out.sort(key=lambda i: (i["kind"], i["platform"], str(i.get("title") or i["id"]).lower()))
    return out


_TID_RE = re.compile(r"^[A-Z]{4}[0-9]{5}$")


def partners(items, it):
    """The catalogue rows `it` is installed WITH - its curated `with` list - for the same console.

    RArch is two packages in one release: the front end (BGEN00070) and its 116 cores
    (BGEN00071). Nothing tied them together, so one Install press put a front end on the console
    with nothing for it to run - measured on the owner's PS4: BGEN00070 installed five times, the
    511 MB cores package downloaded onto the console and never installed. `with` names the partner
    and the install lanes act on what this returns.

    MATCHED BY TITLE ID, never by row id. The partner is often an OFFER - a row this app invented
    for something no folder holds - whose id is a slug of its title ("rarch-cores") and which
    carries no curated_key, so the only key that is the same on every lane, the console's baked
    catalogue included, is the title id. A real row beats an offer for the same title (it has a
    file, a size and a sha256); the entry itself is never its own partner, and a partner on the
    other console is never one either.
    """
    want = []
    for x in (it or {}).get("with") or []:
        x = str(x or "").strip().upper()
        if x and x not in want:
            want.append(x)
    if not want:
        return []
    plat = str((it or {}).get("platform") or "").upper()
    own = str((it or {}).get("title_id") or "").upper()
    best = {}
    for c in items or []:
        if c is it or c.get("kind") != "homebrew":
            continue
        tid = str(c.get("title_id") or "").upper()
        if not tid or tid == own or tid not in want:
            continue
        if str(c.get("platform") or "").upper() != plat:
            continue
        cur = best.get(tid)
        if cur is None or (cur.get("offer") and not c.get("offer")):
            best[tid] = c
    return [best[t] for t in want if t in best]


TAKEN_DIR = "/data/pkg-mutant-shop/taken"


def taken_note_path(tid):
    """Where a console keeps "the release this title was installed from" - both ELFs read it.

    The ELFs write `.<stem>.ver` in TAKEN_DIR through dl_take_note(), where the stem is
    pms_file_stem() of the title id: lowercased, and a title id has nothing else that rule would
    strip. Both consoles list that directory as `taken` in /api/payloads, and the page reads it
    as the console's own version of an installed title - which is the one fact a console with no
    PC has about a package it did not fetch itself.
    """
    t = str(tid or "").strip()
    if not _TID_RE.match(t.upper()):
        return ""
    return "%s/.%s.ver" % (TAKEN_DIR, t.lower())


def note_taken_on_console(bridge, it, tag, log=print, dry_run=False, sha="", by="", host="",
                          eboot=""):
    """Tell the console which release it was just handed, so it can answer for itself later.

    A package installed FROM A PC left the console with no record of its release: its taken list
    only ever held what the console fetched on its own, so with the PC asleep the panel had nothing
    but the catalogue's version - the build machine's, not the console's - and RArch read as
    "? -> rarch-v1.22.2-15" with an offer to take it again. Written after the install has been
    accepted, never before (a refused install must leave no claim behind), and only with a tag
    that was PROVEN for these exact bytes by the caller. Best effort: a note that could not be
    written costs the console-only lane its answer, never the install.
    """
    path = taken_note_path((it or {}).get("title_id"))
    tag = str(tag or "").strip()
    # 3.99.5 (CONTRACT B1/B2): A NOTE THAT NAMES THE BYTES. The sha of the package (or the zip of
    # a folder app) that was handed over, who handed it over and, for a folder app, its eboot.bin's
    # sha - so the console can tell its note is about these bytes, and the update check can prove
    # "current" by sha. A tag alone is still written as the one line old readers know; with no tag
    # but a sha, the sha still names it (A7.4, A9).
    if not path or bridge is None or "\n" in tag or len(tag) > 120:
        return False
    if not (tag or _hex64(sha or "") or _hex64(eboot or "")):
        return False
    text = note_text(tag, sha=sha, by=by, host=host, eboot=eboot,
                     at=int(time.time()) if by else 0)
    if dry_run:
        return True
    try:
        ok = bool(bridge.fs_write(path, text.encode("utf-8"), timeout=20))
    except Exception as e:
        log("[payloads] the release note for %s was not written: %r" % (it.get("title_id"), e))
        return False
    if ok:
        log("[payloads] %s: the console now records %s" % (it.get("title_id"), tag or "its bytes"))
    return ok


def console_have(it, plat, cst, apps, own=None, pc_busy=False, fam=FAM_UNSET):
    """What ONE console runs of one catalogue item - the `have` of the per-console update lane.

    THE UPDATE LANE ANSWERED FOR THE PC'S FOLDER. With a PC up, Resonance 01.39 -> v01.41 and
    PSFlycast v1.2.0 -> v1.3.0 were offered nowhere, because neither is in the folder; and the
    PS5's ProsperoEden, PS5SX2 and RetroArch read as current because the FOLDER held the newest
    while the console ran older releases. "Newer" has to mean newer than what that console runs.

    In order, the first that answers:
      taken      the console's own note of the release it took (a payload's note beside its file,
                 a title's note in TAKEN_DIR) - only for a title that is still installed, when the
                 console said what is installed;
      installed  the version the console reports for the installed title (app.db), or for OUR
                 OWN payload the shop version answering;
      folder     this PC's copy - when the console holds NO copy, or holds one that is provably
                 this one (a payload of the same byte count, an installed package whose own
                 version is the folder copy's). "folder" even when that copy names no version, so
                 its checksum can still prove it.
    A console copy that is none of these has no version: "" with `size` set, so the caller can
    still prove it by the console's own byte count, never by the folder's checksum.

    A PAYLOAD'S BYTES BEAT ITS NOTE. The PC's Send replaces the file on the console and leaves the
    note beside it, so a console holding this PC's copy (same byte count) runs THAT copy whatever
    its old note says - an older one sent over a newer note included. The folder copy's version
    answers then (from "folder", same_as_folder, the note kept in `note`); a folder copy that names
    no version leaves the note to answer (from "taken"). Either way `bytes` and same_as_folder are
    set, and the caller proves those bytes against the release exactly as it proves this PC's own
    copy - the checksum when there are two, else the length - whatever the note says.

    THE NEWER OF TWO, for a title with both a note and an installed number: the installed one is
    used when it is newer by the item's rule - the app updated itself, or was installed from
    somewhere else since this lane fetched it. Compared only where the installed number is
    comparable at all (not a PS5 app folder's own number, unless the catalogue says param_is_tag).
    An installed number AHEAD of every release is then simply ahead: nothing is offered, and it is
    never handed back to an older note (PS4-Xplorer 02.08 with a note of 2.06 against 2.07 was
    offered 2.07, a downgrade).

    ...EXCEPT FOR A BUILD NUMBERED APART FROM ITS TAGS (`own`, curated "own_numbers" - see
    own_numbers()). Itemzflow's PS5 package says 1.14 while its project's tags say 1.08: those two
    are never ranked against each other, nor against a note. The note answers (the release this
    console took), and `inst` carries the installed number so the caller can let the BYTES decide
    first - same_as_folder is set on a note row too - and fall back to the build's own number,
    marked `own`, which no tag can be ranked against.

    `cst` is console_state() for that console (None: it did not answer); `apps` its console_apps()
    (None: unknown); `pc_busy` whether this PC has a transfer to it queued (A6), which the con block
    of a 3.99.5 console needs for `pending` - the Updates row and the tile read the same one. Returns {have, from, held, size, param, mm, same_as_folder, note, inst, own,
    bytes}: `param` marks a PS5 app's own param.json number rather than a release tag; `mm` one
    that is only that number's major.minor (param_is_tag "major.minor": "1.3" for 01.003.079);
    `note` the console's note for this item, whichever answer won; `inst` a title's installed
    number; `own` that `have` is an own-numbered build's number (see above); `bytes` that the
    console holds a payload of this PC's byte count - this PC's file, whose bytes beat its note.

    ANOTHER PROJECT'S COPY IS NOT THIS ITEM'S (4.0.0, CONTRACT D2). When the console's con block says
    another project's bytes are where this payload starts from (`other_project`), the answer is
    held True, have "", from "other-project" - or "slot-unproven" when nobody can name them - with
    `other_project` carried; no length and no sha of those bytes is offered to prove anything about
    this item. `fam` is console_facts()'s (the catalogue's family of the stem; FAM_UNSET: none
    known). other_project_why() turns the answer into the update row's reason. A RETIRED PROJECT'S copy
    (`old`) is from "replaces" instead: just as unranked, and an ordinary update of this item.
    """
    it = it or {}
    plat = str(plat or "").upper()
    if own is None:
        own = bool(it.get("own_numbers"))
    out = {"have": "", "from": "", "held": False, "size": 0, "param": False, "mm": False,
           "same_as_folder": False, "note": "", "inst": "", "own": False, "bytes": False,
           "other_project": None}
    folder_have = it.get("have") is not False
    folder_v = str(it.get("version") or "")
    # ONLY TWO NUMBERS OF THE APP'S OWN VERSION FOLLOW ITS TAG (PSFlyCast: 01.003.079 is v1.3.0, the
    # third is the build's own counter), so only those two are what the console is said to run.
    mm = param_mm(it)
    folder_param = it.get("version_from") == "param"

    def _from_folder():
        if mm and folder_param and folder_v:
            out["have"] = major_minor(folder_v)
            out["mm"] = bool(out["have"])
        else:
            out["have"] = folder_v
        # THE FOLDER'S EVEN WITH NO VERSION. "" here skipped the folder's checksum proof, so a
        # versionless copy whose bytes ARE the newest asset read as "unknown version" per console.
        out["from"] = "folder"
        out["param"] = folder_param
        # A number this app read out of the build is the build's own; a release it recorded is a tag.
        out["own"] = bool(own and out["have"] and not folder_param
                          and it.get("version_from") != "release")
        return out

    if cst is not None and _int(cst.get("api")) >= 2:
        return _console_have_v2(it, plat, cst, apps, own, out, folder_have, _from_folder,
                                pc_busy=pc_busy, fam=fam)
    if it.get("kind") == "payload":
        # A FILE PLACED AT A NAMED PATH IS NOT IN THE PAYLOAD DIRECTORY. Y2JB's update archive is
        # written to /data/y2jb_update.zip; a stray /data/pkg-mutant-shop/payloads/
        # y2jb_update.zip.elf has the same stem and proves nothing about it - read as the console's
        # copy, its old note offered the same update for ever, because taking it never touches
        # that note. The console reports nothing about the placed file, so it holds no comparable
        # copy: the folder answers, as for a console that has none.
        if it.get("place") or str(it.get("shape") or "") == "file":
            return _from_folder() if folder_have else out
        if it.get("ours") and (cst or {}).get("version"):
            out.update(have=str(cst["version"]), held=True)
            out["from"] = "installed"
            return out
        stem = item_stem(it)
        chave = (cst or {}).get("have") or {}
        notes = (cst or {}).get("have_v") or {}
        note = str(notes.get(stem) or "") if stem else ""
        if stem and (note or stem in chave):
            try:
                csz = int(chave.get(stem) or 0)
            except (TypeError, ValueError):
                csz = 0
            try:
                fsz = int(it.get("size") or 0)
            except (TypeError, ValueError):
                fsz = 0
            out.update(held=True, size=csz, note=note)
            # ...EXCEPT WHERE A LENGTH PROVES NOTHING (`same_size`, 3.99.5). ShadowMountPlus
            # 1.7beta6-fix1 and -fix2 are both 2,517,224 bytes, so a 3.99.4 console holding fix1 at
            # this PC's length read as this PC's fix2 and its update was never offered. This is the
            # same rule as A7.L's "bytes-size" in console_facts and the page's phbFromConsole
            # (CONTRACT A7.L, F2): for such a project the console's note answers.
            if folder_have and csz and csz == fsz and not it.get("same_size"):
                # THIS PC'S FILE, EVEN WHEN IT NAMES NO VERSION. A versionless copy (nanodns, ftpsrv)
                # sent over an old note was handed to that note with nothing marking it as this PC's,
                # so its checksum was never asked and the old note's update was offered for ever.
                out.update(same_as_folder=True, bytes=True)
                if folder_v or not note:
                    out["have"] = folder_v
                    out["from"] = "folder"
                else:
                    out["have"] = note
                    out["from"] = "taken"
            elif note:
                out["have"] = note
                out["from"] = "taken"
        elif folder_have:
            _from_folder()
        return out
    tid = str(it.get("title_id") or "").strip().upper()
    inst = None
    if apps is not None:
        inst = {}
        for a in apps or []:
            if not a.get("install_status"):
                inst[str(a.get("title_id") or "").strip().upper()] = str(a.get("app_ver") or "")
    installed = bool(tid) and inst is not None and tid in inst
    # A PS5 app placed as a folder reports param.json's contentVersion, which belongs to the app
    # and need not follow its releases (MihawkOS says 01.000.000 in every one) - see param_is_tag.
    folder_app = ps5_app_folder(it, plat)
    taken = ((cst or {}).get("taken") or {}).get(tid) if tid else ""
    iv = (inst.get(tid) or "") if installed else ""
    out["inst"] = iv
    av = str(it.get("app_version") or "")
    # THIS PC'S COPY, BY ITS OWN NUMBER: an installed package whose own version is the folder copy's.
    same_folder = bool(folder_have and iv and av and not folder_app and same_version(iv, av))
    if taken and (installed or inst is None):
        out["note"] = str(taken)
        # The newer of the two - see above. Under "major.minor" only those two numbers of each.
        if iv and not own and (not folder_app or it.get("param_is_tag")):
            fresher = (version_cmp(major_minor(iv), major_minor(taken)) if mm
                       else version_cmp(iv, taken)) == 1
        else:
            fresher = False
        if not fresher:
            out.update(have=taken, held=True)
            out["from"] = "taken"
            # An own-numbered build's note can still be outranked by the bytes (the caller asks).
            if own and same_folder:
                out["same_as_folder"] = True
            return out
    if installed:
        out.update(held=True, param=bool(iv) and folder_app)
        if mm and iv:
            # Not two numbers to read: nothing comparable, the same "" the page arrives at.
            out["have"] = major_minor(iv)
            out["mm"] = bool(out["have"])
        else:
            out["have"] = iv
        out["from"] = "installed" if out["have"] else ""
        out["own"] = bool(own and out["have"] and not out["param"])
        if same_folder:
            out["same_as_folder"] = True
    elif folder_have:
        _from_folder()
    return out


# --------------------------------------------------------------------------- #
# the con block: what ONE console holds and runs, from that console's own answer #
# --------------------------------------------------------------------------- #
# The words a version may come from on the console side that name a release (CONTRACT A7.4), and
# on the PC side ({release, known, file, bundled}: a proven tag, a sha the PC's table names, a
# version read out of the binary, our own build's number).
_CON_NAMED = ("bytes", "taken", "running", "payload-manager", "goldhen", "shop-folder", "shop",
              # 4.0.0: Payload Manager's own word for what it runs (D4.3), a program's own version
              # file (E7.9)
              "pm-self", "version-file")
_PC_NAMED = ("release", "known", "file", "bundled")
# A copy named by its bytes: the console found its sha in its journal, its table, its bundle or
# (ours) the version string inside the file (CONTRACT A3, A7.5).
_VF_BYTES = ("journal", "known", "bundle", "embedded")


# HOW FAR TWO READINGS OF ONE BOOT'S MARK MAY LIE APART, in seconds: shared/pms_note.h's pms_ran_now.
SAME_BOOT_S = 120


def same_boot(then, now, up_then=None, up_now=None):
    """DO TWO BOOT MARKS NAME ONE START OF THE CONSOLE? A mark is its wall clock minus its uptime, each cut to
    whole seconds, so two readings of one boot are a second apart as often as not, and a clock set after
    the start moves it further. Compared with ==, a payload started this boot read "not this boot" in one
    answer out of three. The consoles' own rule (pms_ran_now): at most SAME_BOOT_S apart, and a record
    made at an uptime this boot has not reached is an earlier boot's. False when either mark is unknown;
    an uptime nobody gives is not asked about. The page's phbSameBoot is the same rule."""
    a, b, ua, ub = _int(then), _int(now), _int(up_then), _int(up_now)
    return a > 0 and b > 0 and abs(a - b) <= SAME_BOOT_S and not (ua > 0 and ub > 0 and ua > ub)


def other_boot(then, now):
    """Was the console started again in between? Only when both marks are known and say so."""
    return _int(then) > 0 and _int(now) > 0 and not same_boot(then, now)


def works(it, con):
    """IS THIS PAYLOAD AT WORK ON THAT CONSOLE NOW? One answer for everything that asks: the tile's colour and
    word, the game's own panel, what must not run beside it and what it needs first. The page's phbWorks is
    the same rule, and tools/fixtures/console_facts_cases.json holds the two to one table.

    It runs (its process, or its port); it is an installer whose app is there (`installs`); or it leaves
    nothing to look for, and then the console's record of its start counts for as long as the catalogue's
    `stays` says the start lasts: "boot", until the console is started again (a homebrew enabler); "game",
    while one of its own games runs (a patch that lives in the running game). A record alone is nothing
    for a payload that can end by itself - an installer that finished, a menu whose game was closed - and
    a console that does not answer runs nothing this app can speak for.

    `running` stays what it is, evidence: what restarts, refuses or ranks a copy reads that."""
    it, con = it or {}, con or {}
    if con.get("answered") is False:
        return False
    return (con.get("running") is True or (bool(it.get("installs")) and con.get("installed") is True)
            or stays_on(it, con))


def stays_on(it, con):
    """...by the record of its start alone: the part of works() that also says WHICH COPY is at work - the one
    that was started, whatever was put in its place since (_facts_payload). The page's phbStaysOn."""
    stays = str((it or {}).get("stays") or "")
    return bool((con or {}).get("ran_boot") is True
                and (stays == "boot" or (stays == "game" and bool(con.get("game_now")))))


def con_block_empty():
    """The con block of a console that never answered (CONTRACT A6, E4): nothing is claimed."""
    return {"console_id": "", "api": 0, "answered": False, "age_s": None,
            "held": None, "version": "", "version_from": "", "running": None,
            "run_version": "", "run_sha": "", "pending": None, "restart_needed": False,
            "installed": None, "inst_ver": "", "pb": None, "pm": None, "gh": None,
            "autoload": False, "taken": None, "kept": None, "fp": None,
            "copies_differ": False, "other": None, "note_stale": False, "cannot_compare": False,
            "job": None, "pc_ahead": False, "pc_behind": False,
            # 4.0.0 (CONTRACT E7.3): THE COPY PAYLOAD MANAGER INSTALLED FROM ITS OWN REPOSITORY, {f, s, m,
            # sha, v, vf, primary: False}, or None. This app never writes it and never names a delivery after it.
            # A press is held against it like any other copy (copies_there), and starts it when it is the newest.
            "pm_repo": None,
            # 4.0.0 (CONTRACT D6): this console keeps a restart that a game or a transfer holds back and does
            # it by itself (caps.defer) - so the Update press of a PC's window is enough there too.
            "defer": False,
            # 4.0.0 (CONTRACT D2): ANOTHER PROJECT'S BYTES WHERE THIS PAYLOAD STARTS FROM, {from,
            # title} - {"from": "", "title": ""} when the console cannot name them - else None. With
            # `old` True it is a retired project's, whose place this one takes: nothing is asked.
            "other_project": None,
            # 4.0.0 (CONTRACT F4): it was started since this console's last start (its ran record says
            # this boot - same_boot), and the running game's title id when it is one this item is made for.
            "ran_boot": False, "game_now": "",
            # 4.0.0 (CONTRACT D2): ANOTHER PROJECT'S COPY RUNNING UNDER THIS PAYLOAD'S NAME, {from, title, v},
            # else None - whatever the slot holds, which is `other_project`'s question.
            "other_runs": None}


def _pub(row):
    """A copy row as the con block publishes it: {f, s, m, sha, v, vf, primary}."""
    if not row:
        return None
    return {"f": row.get("f", ""), "s": row.get("s", 0), "m": row.get("m", 0),
            "sha": row.get("sha", ""), "v": row.get("v", ""), "vf": row.get("vf", ""),
            "primary": bool(row.get("primary"))}


def _primary(rows):
    """The console's primary copy of a stem (A1.1): the one it marks primary, or None.

    NONE MARKED IS NONE, NOT THE FIRST (A7.1). The console marks the copy it starts the stem from;
    a stem whose only copies are ones it never starts from (a layout-1 copy Payload Manager's
    autoload does not name) has none, and reading the first of them as that copy gave the tile a
    version, an inferred run and a pending restart nobody could vouch for. The page's
    phbConsoleFacts follows the same rule, so both windows say the same thing."""
    for r in rows or []:
        if r.get("primary"):
            return r
    return None


def _write_target(rows):
    """The copy a WRITER names: the console's primary, else the first it listed. A delivery needs a
    file name to send even where the console marks none; the console's own staging still decides
    the slot (pm_slot_find, gh_primary_name), so this is a hint, never a fact about what runs."""
    rows = rows or []
    return _primary(rows) or (rows[0] if rows else None)


def kept_entry(kept_x, item):
    """The console's kept package for a homebrew, out of its full kept list, or None.

    The order A7.1 gives: the title id the console read out of the package's own header, then the
    byte count (never for a `same_size` project), then the title id inside the path - so a package
    the owner renamed is still found, and a same-length release of another title never is."""
    it = item or {}
    tid = str(it.get("title_id") or "").strip().upper()
    rows = [e for e in (kept_x or []) if isinstance(e, dict)]
    if tid:
        for e in rows:
            if str(e.get("t") or "").upper() == tid:
                return e
    sz = _int(it.get("size"))
    if sz and not it.get("same_size"):
        for e in rows:
            if _int(e.get("s")) == sz:
                return e
    if tid:
        for e in rows:
            if tid in str(e.get("p") or e.get("n") or "").upper():
                return e
    return None


def _inst_comparable(it, plat, iv, strict=False):
    """Rule 5 of A7.4: an installed number a release tag can be ranked against, as (version, ok).

    A PS4 package's APP_VER; a PS5 folder app's only when the catalogue says it follows the tag
    (param_is_tag - whole, or its first two numbers for "major.minor"); an own-numbered build's
    number is still the installed version, marked apart by own_numbers.

    A PS5 PACKAGE'S NUMBER ON A 3.99.5 CONSOLE (`strict`) IS RULE 5'S OWN LIST: it ranks only when
    the catalogue says it follows the tag (param_is_tag) or it is an own-numbered build. Its APP_VER
    is the app's param.json number, as a folder app's is, and this PC's side never ranks one either
    (version_comparable). Without `strict` - a 3.99.4 console, A7.L - console_have's rules stand."""
    iv = str(iv or "")
    if not iv:
        return "", False
    if ps5_app_folder(it, plat) and not (it or {}).get("param_is_tag"):
        return "", False
    if (strict and str(plat or "").upper() == "PS5" and not (it or {}).get("param_is_tag")
            and not (it or {}).get("own_numbers")):
        return "", False
    if param_mm(it):
        mm = major_minor(iv)
        return mm, bool(mm)
    return iv, True


def _job_for(cst, it):
    """The console's own download job for this item while it runs or for 15 minutes after."""
    jb = (cst or {}).get("job")
    if not isinstance(jb, dict) or not jb.get("item") or jb.get("item") != (it or {}).get("id"):
        return None
    ended = _int(jb.get("ended"))
    if ended and time.time() - ended >= 900:
        return None
    return {"state": jb.get("state", ""), "pct": _int(jb.get("pct")), "done": _int(jb.get("done")),
            "total": _int(jb.get("total")), "steps": list(jb.get("steps") or [])}


def console_facts(it, cst, apps, pc_busy=False, fam=FAM_UNSET):
    """The con block (CONTRACT A7): what ONE console holds and runs of one catalogue item.

    ONE ALGORITHM, TWO LANES, THE SAME INPUTS. The page's phbConsoleFacts runs this same table on a
    console-served page, and tools/test_console_facts.py fails the moment the two disagree - the
    owner's first point was "different versions in each window", and two readings of one answer is
    how that happens. So this reads only the catalogue row, the console's own answer (`cst`,
    console_state()), its app list and whether this PC is pushing to it (`pc_busy`). Nothing of
    this PC's folder, no release answer, no table of this PC's: a sha the console cannot name is
    taught to the console (A9), never named here, so every lane computes from the same answer. (One
    exception, for a console older than 4.0.0, which names no project: whose its copy of a shared stem
    is - folder_copy_of.)

    `cst` None: the console has never answered - nothing is claimed. A last good answer arrives
    with answered False and is used, labelled stale. An answer without api 2 (a 3.99.4 console)
    takes the legacy rules (A7.L), which are 3.99.4's own size and note rules.

    `fam` (4.0.0, CONTRACT D2) is the catalogue's word on whether this payload's stem is SHARED by
    two or more projects on its platform - family_of()'s [{repo, title, ...}], or None for a stem
    that is this item's alone. Left out (FAM_UNSET), the caller has no catalogue to tell: the
    console's own word that a copy is another project's is then believed, and a copy nobody can
    name is never called unproven. The page's phbConsoleFacts takes the same fifth argument with
    the same three meanings (undefined / null / a list), so the two lanes stay one algorithm.
    """
    it = it or {}
    con = con_block_empty()
    if cst is None:
        return con
    plat = str(it.get("platform") or "").upper()
    answered = cst.get("answered", True) is not False
    con["console_id"] = str(cst.get("console_id") or "")
    con["api"] = _int(cst.get("api"))
    con["answered"] = answered
    con["defer"] = console_cap(cst, "defer")
    age = cst.get("age_s")
    if age is None and cst.get("at") and answered:
        age = max(0, int(time.time() - float(cst["at"])))
    con["age_s"] = age
    con["job"] = _job_for(cst, it)
    g = it.get("game")                                   # (first: stays_on asks it)
    if isinstance(g, dict):
        now = str(cst.get("game") or "").strip().upper()
        ids = [str(t or "").strip().upper() for t in (g.get("title_ids") or [])]
        con["game_now"] = now if now and now in ids else ""
    if it.get("kind") == "homebrew":
        _facts_homebrew(con, it, plat, cst, apps)
        if it.get("pack_dir"):
            _facts_pack(con, it, cst)
    elif con["api"] >= 2:
        _facts_payload(con, it, plat, cst, answered, pc_busy, fam)
    else:
        _facts_payload_legacy(con, it, plat, cst, answered)
    if it.get("kind") != "homebrew" and it.get("installs"):
        _facts_installs(con, it, cst, apps)
    con["restart_needed"] = con["pending"] is not None
    return con


def _facts_installs(con, it, cst, apps):
    """AN INSTALLER'S TILE IS ABOUT WHAT IT INSTALLS (4.0.0, CONTRACT E7.10): `installs` names the title id
    the payload creates, and "Installed" is that title in the console's own app list - with the app's
    number - the way a homebrew's is. None when the console listed no apps at all: an answer without a
    list, and an app list that is empty, do not say "not installed"."""
    tid = str(it.get("installs") or "").strip().upper()
    inst = dict((str(a.get("title_id") or "").strip().upper(), str(a.get("app_ver") or ""))
                for a in (apps or []) if not a.get("install_status"))
    listed = cst.get("apps")
    if listed is None and not apps:
        return
    con["installed"] = bool(tid) and tid in (listed if listed is not None else inst)
    con["inst_ver"] = inst.get(tid, "")


def _fam_title(fam, frm):
    """What to call project `frm` (owner/repo): its catalogue title when the family names it, else
    the repo's own name ("EchoStretch/kstuff-ng" -> "kstuff-ng"). phbConsoleFacts' famTitle."""
    lf = str(frm).lower()
    for f in (fam if isinstance(fam, (list, tuple)) else ()):
        if isinstance(f, dict) and _s(f.get("repo")).strip().lower() == lf:
            return _s(f.get("title")) or str(frm)
    parts = str(frm).split("/")
    return parts[-1] or str(frm)


def family_named(cst, stem, rstem, fam=FAM_UNSET):
    """A CONSOLE'S COPIES OF A SHARED STEM, NAMED BY WHAT THIS PC HAS PROVEN (4.0.0, CONTRACT D2): `cst`, or
    a copy of it in which a copy that names no project (`from` "" or absent) carries the one
    known-versions records for its sha. slot_guard refuses a press by that record, so the tile and the
    Updates row have to read the same one: a 3.99.5 console names no project at all, and over its
    Kstuff-NG both kstuff tiles claimed to run.

    THE VERSION COMES WITH IT ONLY ON A CONSOLE THAT IS NEVER TAUGHT IT (teach_pairs: no caps.project).
    Every other console is told the name and says it itself, in every window alike. Nothing changes
    for a stem one project uses, or when no catalogue says (fam FAM_UNSET)."""
    if not cst or not (isinstance(fam, (list, tuple)) and len(fam) > 1):
        return cst
    kv, untaught = None, not console_cap(cst, "project")
    out = dict(cst)

    def _named(e, vk):
        nonlocal kv
        if not isinstance(e, dict) or e.get("from") or not e.get("sha"):
            return e
        kv = (known_versions() or {}) if kv is None else kv
        rec = kv.get(e["sha"]) or {}
        frm = _s(rec.get("from")).strip()
        if not frm:
            return e
        e = dict(e)
        e["from"] = frm
        if untaught and not e.get(vk) and rec.get("version"):
            e[vk] = str(rec["version"])
            if "vf" in e:
                e["vf"] = "known"
        return e
    for key in ("pm", "gh"):
        rows = (cst.get(key) or {}).get(stem)
        if rows:
            out[key] = dict(cst[key], **{stem: [_named(e, "v") for e in rows]})
    if (cst.get("have_x") or {}).get(stem):
        out["have_x"] = dict(cst["have_x"], **{stem: _named(cst["have_x"][stem], "rv")})
    ran = cst.get("ran") or {}
    if rstem in ran or stem in ran:
        out["ran"] = dict(ran, **dict((k, _named(ran[k], "rv")) for k in (rstem, stem) if k in ran))
    return out


def _fam_mine(it, fam=FAM_UNSET):
    """This item's project, lower case, where CONTRACT D2 applies to it: its stem is shared (`fam` a list of two or
    more), or the caller has no catalogue to tell. "" otherwise - an item with no repo, or a stem the
    catalogue says is this item's alone."""
    if not (_fam_unset(fam) or (isinstance(fam, (list, tuple)) and len(fam) > 1)):
        return ""
    return _s((it or {}).get("repo")).strip().lower()


def other_project_of(it, prim, fam=FAM_UNSET):
    """ANOTHER PROJECT WHERE THIS PAYLOAD STARTS FROM (4.0.0, CONTRACT D2), as the con block says it:
    {from, title}, {"from": "", "title": ""} for unproven, or None - and {from, title, old: True, v} for a
    retired project's copy, which this item replaces as it would replace an older one of its own (`v` is
    that copy's version, to be said and never ranked).

    Two projects can ship one stem - kstuff-lite and Kstuff-NG are both kstuff.elf, run as
    kstuff.elf from Payload Manager's one kstuff slot - and the console names whose bytes each copy
    is (`from`). For this item a copy is its own only when it is this project's. `prim` is the copy
    the console starts the stem from (Payload Manager's slot on a PS5, the PS4's own payload copy):
      another project's -> that project;
      for a stem the catalogue KNOWS is shared (`fam` a list of two or more), one the console hashed
      and nobody has named - "" from, or no `from` at all, which is every copy of a console older
      than 4.0.0 (family_named has put in what this PC has proven) -> unproven.
    THE SLOT ALONE, as slot_guard asks it, so the tile, the Updates row and the press's refusal are one
    answer. What RUNS is another question (_facts_shared_run): with kstuff-lite put there while
    Kstuff-NG still ran, "Kstuff-NG is in this console's kstuff slot" was false, and the press went
    through. This app's own folder copy (PB_DIR) follows whatever was delivered last and is never the
    reason. Nothing applies to our own program, to a placed file, and where _fam_mine says so."""
    mine = _fam_mine(it, fam)
    if not mine or not prim:
        return None
    frm = _s(prim.get("from"))
    if frm:
        if frm.lower() == mine:
            return None
        op = {"from": frm, "title": _fam_title(fam, frm)}
        return dict(op, old=True, v=_s(prim.get("v"))) if takes_over(it, frm, fam) else op
    return {"from": "", "title": ""} if prim.get("sha") and not _fam_unset(fam) else None


def stem_runs(it, cst):
    """Does a program run under this payload's process name on that console, WHOEVER'S COPY IT IS - by the console's
    own process list (and, on a PS4, the port it answers on) and nothing else? What a start has to ask:
    con.running is about THIS project, and is False while the other project of a shared stem runs."""
    cst, rstem = cst or {}, run_stem(it)
    if not rstem:
        return False
    port = _int((it or {}).get("port"))
    return (rstem in (cst.get("live") or ()) or rstem in (cst.get("live_x") or {})
            or (str((it or {}).get("platform") or "").upper() == "PS4" and port > 0 and port != 9090
                and port not in P4_GOLDHEN_PORTS and port in (cst.get("live_ports") or ())))


def loaded_once(it, cst):
    """IS A PAYLOAD THAT IS LOADED ONCE IN ONE BOOT THERE ALREADY (ONCE_PER_BOOT)? By the console's process list, or
    by its own record that it started one since it booted - whoever's copy that was: a HEN keeps no process
    of its file's name, and a second kstuff is a second one whichever project's the first is.

    ONE WHOSE PROCESS THE CATALOGUE KNOWS (`proc`) IS JUDGED BY THE LIST ALONE, where the console read it and looked for
    that name: OnionHEN ends by itself when no kstuff runs, and the record of that start then refused it until the
    console was restarted, with "already loaded". A start of the last seconds counts until its process had time to
    come (the console's pl_loaded_once is the same rule)."""
    if str((it or {}).get("platform") or "").upper() != "PS5" or item_stem(it) not in ONCE_PER_BOOT:
        return False
    if stem_runs(it, cst):
        return True
    rec = _ran_rec(it, cst)
    if rec.get("now") is not True:
        return False
    if it.get("proc") and run_stem(it) in ((cst or {}).get("live_asked") or ()):
        since = _int((cst or {}).get("up")) - _int(rec.get("up"))
        return _int(rec.get("up")) > 0 and 0 <= since <= START_S
    return True


# How long a payload that was just started may take to show its process: the console's PL_START_MS (3 s), as two
# uptimes cut to whole seconds can show it.
START_S = 4


def _ran_rec(it, cst):
    """The console's record of the last start of this item's stem, {} without one."""
    ran = (cst or {}).get("ran") or {}
    return ran.get(run_stem(it)) or ran.get(item_stem(it)) or {}


def loaded_other(it, cst, con, fam=FAM_UNSET):
    """WHOSE COPY IS LOADED UNDER A STEM TWO PROJECTS SHARE, WHEN IT IS NOT THIS ITEM'S (4.0.0): {from, title}, both ""
    for a copy nobody can name, None when it is this item's. Asked only where something of that stem runs or
    was started in this boot. The facts' own answer first (con.other_runs, con.running); else the console's
    record of what it started, which names a copy the process list does not show - "Kstuff-NG is already
    loaded" was said of kstuff-lite."""
    con, mine = con or {}, _fam_mine(it, fam)
    o = con.get("other_runs")
    if o:
        return {"from": _s(o.get("from")), "title": _s(o.get("title")) or _s(o.get("from"))}
    rec = _ran_rec(it, cst)
    frm = _row_project(rec) if rec.get("now") is True else ""
    if mine and (con.get("running") is True or frm == mine):
        return None
    frm = next((m["repo"] for m in (fam if isinstance(fam, (list, tuple)) else ())
                if _s(m.get("repo")).strip().lower() == frm), frm) if frm else ""
    return {"from": frm, "title": _fam_title(fam, frm) if frm else ""}


def _boot_copy(cst, prim, autoload, plat, fam):
    """THE COPY OF A SHARED STEM THAT THE CONSOLE STARTED WHEN IT BOOTED, when nothing was recorded: {} when nothing
    says which.

    Payload Manager starts what its autoload list names - its own slot, or a copy it installed from its
    repository, which goes by another file name (kstuff-ng_v1.02.elf) and which this app never writes. A slot
    the list does not name is no evidence: with a repository copy of kstuff-lite started at every boot,
    Kstuff-NG in the slot read "Running". Two copies in the list: nobody can say. (A PS4 has no such list.)"""
    boot = _int(cst.get("boot"))
    if not boot:
        return {}
    if plat != "PS5" or not (isinstance(fam, (list, tuple)) and len(fam) > 1):
        return prim if prim and _int(prim.get("m")) < boot else {}
    repos = set(_s(m.get("repo")).strip().lower() for m in fam if isinstance(m, dict))
    on = [prim] if prim and autoload else []
    for rows in (cst.get("pm_repo") or {}).values():
        on += [r for r in rows or [] if r.get("auto") and _s(r.get("from")).strip().lower() in repos]
    return on[0] if len(on) == 1 and _int(on[0].get("m")) < boot else {}


def _facts_shared_run(con, it, cst, prim, pb, copies, stem, rstem, fam, op):
    """WHAT RUNS UNDER A STEM TWO PROJECTS SHARE, put into the block (4.0.0, CONTRACT D2). True when it is this item.

    A QUESTION OF ITS OWN, beside whose copy the slot holds (`op`, other_project_of): a copy put there this
    boot starts at the next one, and until then the other project's goes on running. The console's
    record of what it started, while that runs, says whose it is; with no record, the copy its autoload
    list names, when that is older than the console's last start (_boot_copy).
      Another project's: not this item running, and `other_runs` names it. A slot copy of THIS project is
      then what starts next: the item's version, and pending. With no such copy nothing is.
      Nobody's in particular: a record of bytes nobody can name is this item's old copy while a copy of
      this project is there, as ever. With no record nobody can say, whatever the slot holds, and the
      version is that copy's.
    The page's phbConsoleFacts holds the same rule."""
    mine = _fam_mine(it, fam)
    if not mine:
        return False
    rec = (cst.get("ran") or {}).get(rstem) or (cst.get("ran") or {}).get(stem) or {}
    if _s(rec.get("from")) and rec["from"].lower() != mine:
        con["ran_boot"] = False                      # whatever was started this boot was not this item
    if con["running"] is False:
        return False
    plat = str(it.get("platform") or "").upper()
    row = rec if rec.get("now") else {}
    if not row and con["running"] is True:
        row = _boot_copy(cst, prim, con["autoload"], plat, fam)
    frm = _s(row.get("from"))
    # PAYLOAD MANAGER'S OWN REPOSITORY COPY, which it starts at every boot, whatever this app puts in the slot:
    # what the slot holds starts neither next nor after a restart, and nothing is said to wait.
    repo_copy = bool(row) and row is not rec and row is not prim

    def not_this():
        """Nothing that runs is this item's: its version is the copy's that starts next, when it has one."""
        con["pending"] = None
        con["run_sha"] = con["run_version"] = con["version"] = con["version_from"] = ""
        if prim and not op:
            con["version"] = prim.get("v", "")
            con["version_from"] = "payload-manager" if plat == "PS5" else "goldhen"
        elif pb and not copies:
            con["version"], con["version_from"] = pb.get("rv", ""), "shop-folder"

    if not frm:
        if (con["running"] is True and not _fam_unset(fam) and not op
                and not (rec.get("now") and (pb or copies))):
            con["running"] = None
            not_this()
        return False
    if frm.lower() == mine:
        if con["running"] is True and repo_copy:
            con["run_sha"], con["run_version"], con["pending"] = row.get("sha", ""), row.get("v", ""), None
            con["version"], con["version_from"] = row.get("v", ""), "running" if row.get("v") else "running-unknown"
        return con["running"] is True
    con["other_runs"] = {"from": frm, "title": _fam_title(fam, frm), "v": _s(row.get("rv") or row.get("v"))}
    con["running"] = False
    not_this()
    if prim and not op and prim.get("sha") and not repo_copy:
        con["pending"] = {"sha": prim["sha"], "v": prim.get("v", ""),
                          "why": "next-boot" if con["autoload"] else "restart-console"}
    return False


def _row_project(row):
    """The project a console's copy or ran record is of, lower case: the console's own word for it
    (`from`; "" when it says it cannot tell) - or, from a console older than 4.0.0, which never says,
    what this PC has proven those bytes to be. "" when nobody can say."""
    frm = (row or {}).get("from")
    if frm is None and (row or {}).get("sha"):
        frm = ((known_versions() or {}).get(row["sha"]) or {}).get("from")
    return _s(frm).strip().lower()


def folder_copy_of(it, cst, fam=FAM_UNSET):
    """THIS APP'S OWN FOLDER ON THE CONSOLE (PB_DIR), READ FOR ONE ITEM (4.0.0, CONTRACT D2): the console's
    row for the copy of its stem there, or None.

    For a stem two catalogue projects share that copy is this item's only when it is this project's. The
    PS5's shop writes the kstuff-lite it carries there on every PS5, so Kstuff-NG read "Not running v1.11"
    - a version it never had - and no update of it was offered; a Run of it started kstuff-lite.
    A copy nobody can name is neither project's. Every other stem, and a caller with no catalogue to
    tell (`fam` FAM_UNSET), gets the row as the console reported it. The page's phbConsoleFacts holds
    the same rule, and never meets a console that does not say."""
    row = ((cst or {}).get("have_x") or {}).get(item_stem(it))
    if not row or not (isinstance(fam, (list, tuple)) and len(fam) > 1):
        return row
    mine = _s((it or {}).get("repo")).strip().lower()
    return row if mine and _row_project(row) == mine else None


def _facts_payload(con, it, plat, cst, answered, pc_busy, fam=FAM_UNSET):
    stem, rstem = item_stem(it), run_stem(it)
    cst = family_named(cst, stem, rstem, fam)
    ours = bool(it.get("ours"))
    placed = bool(it.get("place") or str(it.get("shape") or "") == "file")
    # PAYLOAD MANAGER SAYS ITSELF WHAT IT RUNS AND WHAT WAITS (4.0.0, CONTRACT D4.3), through a console
    # that reports pm_self. It starts from its own folder and never from the slot 3.99.x wrote, so on
    # such a console no slot and no ran record ever names its version - with nothing known ("" while
    # the console's refresh runs), nothing is said. A console that does not report it keeps the old
    # reading: the slot is all it knows.
    own_pm = (plat == "PS5" and stem == "pldmgr" and not ours and not placed
              and isinstance(cst.get("pm_self"), dict))
    pms = (cst.get("pm_self") or {}) if own_pm else {}
    pb = folder_copy_of(it, cst, fam)
    slots = (cst.get("pm") or {}).get(stem) or [] if plat == "PS5" else []
    ghs = (cst.get("gh") or {}).get(stem) or [] if plat == "PS4" else []
    # OURS ON A PS4 IS ONLY OUR PS4 BUILD (C6, A1.1). The PS5's build of this shop shares our stem
    # and does not run there. Counted as a copy of ours, a PS4 holding only the PS5's
    # PKG-MUTANT-SHOP.elf read "Running the old copy - restart it to switch" and offered a Restart
    # for an ELF that cannot start; beside our own build it was "another copy" of the shop. The PS4
    # never marks it primary (gh_counts_for), and a console that did is not believed either. The
    # page's phbConsoleFacts keeps the same rows by the same name rule (phbOursPs4Name).
    if ours and plat == "PS4":
        ghs = [r for r in ghs if ours_ps4_name(r.get("f"))]
    copies = slots if plat == "PS5" else ghs
    prim = _primary(copies)
    con["held"] = bool(pb or slots or ghs)
    con["pb"] = ({"f": pb["f"], "s": pb["s"], "m": pb["m"], "sha": pb["sha"], "v": pb["rv"],
                  "vf": pb["vf"], "primary": True} if pb else None)
    con["pm"] = _pub(prim) if plat == "PS5" else None
    con["gh"] = _pub(prim) if plat == "PS4" else None
    con["autoload"] = bool(plat == "PS5" and prim and prim.get("slot")
                           and prim["slot"] in (cst.get("autoload") or []))
    # PAYLOAD MANAGER'S OWN COPY (E7.3), the first that names a version and that the console says is this
    # project's. A FILE'S NAME IS NO PROOF OF THAT, for any stem: Payload Manager's own repository lists
    # ps5-payload-dev's ftpsrv v0.22 and ps5-linux's loader v2.5 under the stems of two payloads this
    # catalogue takes from other projects - the FTP server read "In Payload Manager: v0.22", and while
    # those bytes ran, v0.22 was offered drakmor's 1.16 as its update.
    _mine = _s(it.get("repo")).strip().lower()
    repos = []
    if plat == "PS5" and _mine and not (ours or placed or own_pm):
        repos = [r for r in (cst.get("pm_repo") or {}).get(stem) or []
                 if r.get("v") and _s(r.get("from")).strip().lower() == _mine]
    con["pm_repo"] = _pub(repos[0]) if repos else None
    # COPIES THAT DIFFER: any copy whose sha is known and is not the primary's known sha (A1.1) -
    # and THE FIRST OF THEM, NAMED, PB_DIR first, then the console's other copies in its own order
    # (A8 sub 5: "Another copy on the console is {v}"). It is a field of the block, so the PC's
    # window says the version the console's own window says: carried only by the page's console
    # lane, a second slot read "another build" on the PC and "v0.5.1" on the console.
    ref = (prim or {}).get("sha") or ""
    if ref:
        others = ([(pb.get("sha", ""), pb.get("rv", ""), "pb")] if pb else []) + \
            [(c.get("sha", ""), c.get("v", ""), "pm" if plat == "PS5" else "gh")
             for c in copies if c is not prim]
        hit = next((o for o in others if o[0] and o[0] != ref), None)
        con["copies_differ"] = hit is not None
        con["other"] = {"v": hit[1] or "", "where": hit[2]} if hit else None
    # ---- running, by the run stem (A7.1)
    if ours:
        con["running"] = True if answered else None
    elif placed:
        con["running"] = None
    elif plat == "PS5":
        live = cst.get("live") or set()
        lx = cst.get("live_x") or {}
        asked = cst.get("live_asked")
        if rstem in live or rstem in lx:
            con["running"] = True
        elif asked is not None and rstem in asked:
            con["running"] = False
    else:
        live = cst.get("live") or set()
        lp = cst.get("live_ports") or set()
        lpa = cst.get("live_ports_asked") or set()
        asked = cst.get("live_asked")
        port = _int(it.get("port"))
        port_ok = port > 0 and port != 9090 and port not in P4_GOLDHEN_PORTS
        if rstem in live or (port_ok and port in lp):
            con["running"] = True
        elif (asked is not None and rstem in asked) or (port_ok and port in lpa):
            con["running"] = False
    # ---- what runs (A7.2)
    if ours:
        sv = str(cst.get("version") or "")
        if prim and prim.get("v") and sv and newer_than(prim["v"], sv):
            con["pending"] = {"sha": prim.get("sha", ""), "v": prim["v"], "why": "restart"}
    elif own_pm:
        ran = (cst.get("ran") or {}).get(rstem) or (cst.get("ran") or {}).get(stem)
        con["ran_boot"] = bool(ran) and same_boot(ran.get("boot"), cst.get("boot"), ran.get("up"), cst.get("up"))
        if pms.get("running"):
            con["running"], con["run_version"] = True, pms["running"]
        if pms.get("pending") and not same_version(pms["pending"], pms.get("running")):
            con["pending"] = {"sha": "", "v": pms["pending"], "why": "next-boot"}
    elif not placed:
        ran = (cst.get("ran") or {}).get(rstem) or (cst.get("ran") or {}).get(stem)
        boot = _int(cst.get("boot"))
        con["ran_boot"] = bool(ran) and same_boot(ran.get("boot"), boot, ran.get("up"), cst.get("up"))
        if ran and ran.get("now"):
            con["run_sha"], con["run_version"] = ran.get("sha", ""), ran.get("rv", "")
            if con["run_sha"] and not con["run_version"]:     # those very bytes, named by Payload Manager
                con["run_version"] = next((r["v"] for r in repos if r["sha"] == con["run_sha"]), "")
        elif con["running"] is True and prim and boot and _int(prim.get("m")) < boot:
            con["run_sha"], con["run_version"] = prim.get("sha", ""), prim.get("v", "")
        nxt = prim or pb
        nsha = (nxt or {}).get("sha", "")
        if (con["running"] is True or stays_on(it, con)) and con["run_sha"] and nsha and nsha != con["run_sha"]:
            x = explicit_restart_decision(
                stem, plat, True, ours=False, on_update=str(it.get("on_update") or ""),
                proc=(rstem if rstem != stem else ""),
                jailbreak=str(it.get("layer") or "") == "jailbreak",
                helper=bool(it.get("helper_for")), game_guard=bool(it.get("game_guard")),
                game_running=bool(cst.get("game")),
                transfer_running=(cst.get("busy") == 1 or bool(pc_busy)))
            # (A payload of the user's own has no row in the console's table: it is never restarted there -
            # "restart it to switch" asked for a press the console answers with "does not know it".)
            con["pending"] = {"sha": nsha, "v": (nxt.get("rv") if nxt is pb else nxt.get("v")) or "",
                              "why": ("restart-console" if it.get("curated") is False and x["action"] == "restart"
                                      else pending_why(x, con["autoload"]))}
    # ---- the version (A7.3)
    if ours:
        sv = str(cst.get("version") or "")
        con["version"], con["version_from"] = (sv, "shop") if sv else ("", "")
    elif placed:
        con["version"], con["version_from"] = "", "placed"
    elif own_pm:
        con["version"] = con["run_version"]
        con["version_from"] = ("pm-self" if con["version"] else
                               "running-unknown" if con["running"] is True else "")
    # THE COPY THAT IS AT WORK, ALSO WHERE ONLY THE RECORD OF ITS START SAYS SO (stays_on): the copy an Update has
    # put in its slot since was never started, and "Started this boot - v0.9.5" was said of a v0.9.2.
    elif (con["running"] is True or stays_on(it, con)) and con["run_version"]:
        con["version"], con["version_from"] = con["run_version"], "running"
    elif (con["running"] is True or stays_on(it, con)) and con["run_sha"]:
        con["version"], con["version_from"] = "", "running-unnamed"
    elif con["running"] is True:
        con["version"], con["version_from"] = "", "running-unknown"
    elif prim and plat == "PS5":
        con["version"], con["version_from"] = prim.get("v", ""), "payload-manager"
    elif prim and plat == "PS4":
        con["version"], con["version_from"] = prim.get("v", ""), "goldhen"
    # NEVER THIS APP'S FOLDER COPY WHILE A SLOT OR GOLDHEN COPY EXISTS (A7.3), marked primary or not.
    # Payload Manager or GoldHEN may start the copy nobody marked, so "Not running - v0.7.0" from
    # PB_DIR beside a layout-1 v0.4.0 named a version the console may never start. Unsure says
    # nothing; the page's phbConsoleFacts holds the same rule.
    elif pb and not copies:
        con["version"], con["version_from"] = pb.get("rv", ""), "shop-folder"
    # A PROGRAM THAT UPDATES ITSELF SAYS ITS OWN VERSION (4.0.0, CONTRACT E7.9): the first line of the file
    # its catalogue entry names (BrowserPS5's release.txt). The copy this app delivered is the installer
    # of an older release the moment the program has updated itself, so the file beats every copy.
    _vf = (cst.get("vfile") or {}).get(stem)
    if _vf and not ours and not placed and not own_pm:
        con["version"], con["version_from"] = str(_vf), "version-file"
    # ---- another project in this payload's slot (4.0.0, CONTRACT D2)
    # What the console holds there is not this item's version, not behind it and not this item
    # running: no version, no run, nothing pending. Unproven bytes are not "not running" either -
    # nobody can say, so running is None. The copies themselves (pb, pm, gh, other) are reported
    # as they are; only the block's reading of them changes.
    # ...AND WHAT RUNS MAY BE THE OTHER ONE OF THE TWO (_facts_shared_run): this item, from a copy that is no
    # longer in the slot - it runs, at its own version, and what starts next is not its own.
    if not ours and not placed:
        op = other_project_of(it, prim, fam)
        if _facts_shared_run(con, it, cst, prim, pb, copies, stem, rstem, fam, op) and op is not None:
            con["other_project"], con["pending"] = op, None
        elif op is not None:
            con["other_project"] = op
            if con["other_runs"] is None:
                con["running"] = False if op["from"] and con["running"] is not True else None
            con["run_sha"], con["run_version"] = "", ""
            con["pending"] = None
            con["ran_boot"] = False                  # whatever ran this boot was not this item
            con["version"], con["version_from"] = "", "other-project"
        elif not pb and not copies and (cst.get("have_x") or {}).get(stem):
            # THE ONLY COPY OF THE STEM THERE IS NOT THIS PROJECT'S (folder_copy_of). A process of that name
            # is then this item only when the console's own record of what it started says so: the two
            # projects run under one name. Anything else is "nobody can say", never "running".
            rn = (cst.get("ran") or {}).get(rstem) or (cst.get("ran") or {}).get(stem)
            mine_ran = bool(rn) and _row_project(rn) == _mine
            con["ran_boot"] = con["ran_boot"] and mine_ran
            if con["running"] is True and not (mine_ran and rn.get("now")):
                con["running"] = None
                con["run_sha"] = con["run_version"] = con["version"] = con["version_from"] = ""


def _facts_payload_legacy(con, it, plat, cst, answered):
    """A7.L: a console that does not answer api 2 - 3.99.4's own size and note rules, as one."""
    stem, rstem = item_stem(it), run_stem(it)
    have = cst.get("have") or {}
    con["held"] = stem in have
    if it.get("ours"):
        con["running"] = True if answered else None
        sv = str(cst.get("version") or "")
        con["version"], con["version_from"] = (sv, "shop") if sv else ("", "")
        return
    if it.get("place") or str(it.get("shape") or "") == "file":
        con["version"], con["version_from"] = "", "placed"
        return
    live = cst.get("live")
    extra = cst.get("extra_live") or set()
    if plat == "PS4" and _int(it.get("port")) in P4_GOLDHEN_PORTS:
        # A 3.99.4 PS4 lists ftpsrv as live because GoldHEN's own FTP answers on 2121.
        con["running"] = None
    elif (live is not None and rstem in live) or rstem in extra:
        con["running"] = True
    elif live is not None:
        con["running"] = False
    csz = _int(have.get(stem)) if stem in have else 0
    note = str((cst.get("have_v") or {}).get(stem) or "")
    if not it.get("same_size") and _int(it.get("size")) and it.get("version") \
            and csz and csz == _int(it.get("size")):
        con["version"], con["version_from"] = str(it["version"]), "bytes-size"
    elif note:
        con["version"], con["version_from"] = note, "taken"


def _facts_homebrew(con, it, plat, cst, apps):
    """A7.1 presence and A7.4 the version, for a package or a folder app (both API levels)."""
    tid = str(it.get("title_id") or "").strip().upper()
    capps = cst.get("apps")
    inst_map = {}
    for a in (apps or []):
        if not a.get("install_status"):
            inst_map[str(a.get("title_id") or "").strip().upper()] = str(a.get("app_ver") or "")
    if capps is None:
        capps = set(inst_map)                          # a console that sends no list of its own
    con["installed"] = bool(tid) and tid in capps
    iv = inst_map.get(tid, "") if tid else ""
    con["inst_ver"] = iv
    k = kept_entry(cst.get("kept_x") or [], it)
    if k is None and _int(cst.get("api")) < 2:
        p = kept_match(cst.get("kept") or {}, it)
        if p:
            k = {"p": p, "n": "", "s": 0, "v": "", "t": "", "ns": "", "pv": ""}
            for _s2, _p in (cst.get("kept") or {}).items():
                if _p == p:
                    k["s"] = _int(_s2)
                    break
    con["kept"] = ({"p": k.get("p", ""), "s": _int(k.get("s")), "v": k.get("v", ""),
                    "t": k.get("t", ""), "ns": k.get("ns", ""), "pv": k.get("pv", "")}
                   if k else None)
    con["held"] = bool(con["installed"] or k)
    tk = (cst.get("taken_x") or {}).get(tid) if tid else None
    if tk is None and tid and (cst.get("taken") or {}).get(tid):
        tk = {"v": cst["taken"][tid], "ns": "", "by": "", "eboot": "", "m": 0}
    con["taken"] = ({"v": tk.get("v", ""), "sha": tk.get("ns", ""), "by": tk.get("by", ""),
                     "eboot": tk.get("eboot", ""), "m": _int(tk.get("m"))} if tk else None)
    # WHICH COPY OF A FOLDER APP SPEAKS FOR IT (A7.4): the one in its own app_root, then the one in
    # the root the console delivers folder apps to, else the first the console listed - never a
    # stray second copy. A second copy is SAID (fp.other, and copies_differ when its bytes are not
    # the same), so the tile can say "Another copy on the console is ..." (A8 sub 5).
    rows = (cst.get("apps_fp_all") or {}).get(tid) if tid else None
    if rows is None:
        rows = [x for x in [(cst.get("apps_fp") or {}).get(tid) if tid else None] if x]
    fp = fp_pick(rows, it.get("app_root"), cst.get("hb_root"))
    other = None
    if fp is not None:
        others = [r for r in rows if r is not fp]
        other = next((r for r in others if r.get("sha") and fp.get("sha")
                      and r["sha"] != fp["sha"]), None) or (others[0] if others else None)
    con["fp"] = ({"sha": fp.get("sha", ""), "rv": fp.get("rv", ""), "s": _int(fp.get("s")),
                  "m": _int(fp.get("m")), "root": str(fp.get("root") or ""),
                  "other": ({"root": str(other.get("root") or ""), "sha": other.get("sha", ""),
                             "rv": other.get("rv", "")} if other else None)} if fp else None)
    if fp is not None and other is not None and fp.get("sha") and other.get("sha") \
            and fp["sha"] != other["sha"]:
        con["copies_differ"] = True
    if con["installed"] is not True:
        return                                        # rule 1: a kept package's tag stays in kept
    own = bool(it.get("own_numbers"))
    folder_app = ps5_app_folder(it, plat)
    mm = param_mm(it)
    if _int(cst.get("api")) < 2:
        # A7.L: console_have()'s homebrew rules on the console's own note and number, never the
        # folder's - which is what the legacy lane always answered.
        note = (tk or {}).get("v", "")
        con["version"], con["version_from"] = _note_or_inst(it, plat, note, iv, own, folder_app,
                                                            mm)
        return
    if fp and fp.get("rv"):                            # rule 2: the journal names the eboot
        con["version"], con["version_from"] = fp["rv"], "bytes"
        return
    note = tk.get("v", "") if tk else ""
    stale = False
    if tk and fp:
        if tk.get("eboot") and fp.get("sha") and tk["eboot"] != fp["sha"]:
            stale = True
        elif not tk.get("eboot") and _int(fp.get("m")) and _int(tk.get("m")) \
                and _int(fp.get("m")) > _int(tk.get("m")) + 300:
            stale = True
    if note and not stale:                             # rule 4: console_have's note rules
        con["version"], con["version_from"] = _note_or_inst(it, plat, note, iv, own, folder_app,
                                                            mm, strict=True)
        return
    v, ok = _inst_comparable(it, plat, iv, strict=True)   # rule 5
    if ok:
        con["version"], con["version_from"] = v, "installed"
    else:
        con["version"], con["version_from"] = "", ""
        con["cannot_compare"] = True
        con["note_stale"] = stale                      # rule 6: only when 5 did not answer


def _facts_pack(con, it, cst):
    """A DATA PACK IS NO TITLE (4.0.0, CONTRACT E7.12): a folder inside another app's data, with no tile and
    no package. It is there when the console read a version out of that folder's own manifest, and that
    version names no bytes - the pack also updates itself."""
    vf = cst.get("vfile") or {}
    v = next((vf[k] for k in (str(it.get(f) or "").strip().lower() for f in ("id", "curated_key"))
              if k and vf.get(k)), "")
    if v:
        con.update(installed=True, held=True, version=v, version_from="version-file", cannot_compare=False)


def _note_or_inst(it, plat, note, iv, own, folder_app, mm, strict=False):
    """console_have()'s newer-of-two: the note, unless the installed number is newer by the item's
    rule where it can be ranked at all. ("", "") when neither answers. `strict`: rule 5's own list
    decides what can be ranked (_inst_comparable), so a number that cannot never outranks a note."""
    if note:
        fresher = False
        if (iv and not own and (not folder_app or it.get("param_is_tag"))
                and _inst_comparable(it, plat, iv, strict)[1]):
            fresher = (version_cmp(major_minor(iv), major_minor(note)) if mm
                       else version_cmp(iv, note)) == 1
        if not fresher:
            return note, "taken"
    v, ok = _inst_comparable(it, plat, iv, strict)
    return (v, "installed") if ok else ("", "")


def version_comparable(it, side, who):
    """Can this side's version be ranked against a release tag? (CONTRACT A7.4; the C1 downgrade
    guard inherits it.) `who` is "pc" for this PC's copy (the pc block) or "console" (con).

    An own-numbered build is never ranked (Itemzflow, XCloud4). On the PC side a proven tag, a sha
    the PC's table names, a version read out of the binary or our own build's number ranks; so does
    a package or app number rule 5 accepts; a filename never does. On the console side, every name
    A7.3 and A7.4 give except "" and an unnamed run."""
    it = it or {}
    side = side or {}
    if it.get("own_numbers") or not str(side.get("version") or ""):
        return False
    if _DAY_NAME_RE.match(str(side["version"]).strip()):
        return False                                # a day is no version: day_rank() places it, with a release
    vf = str(side.get("version_from") or "")
    if who == "pc":
        if vf in _PC_NAMED:
            return True
        if vf in ("", "param"):
            plat = str(it.get("platform") or "").upper()
            if it.get("kind") == "homebrew" and plat == "PS4":
                return True
            if plat == "PS5" and it.get("param_is_tag"):
                return True
        return False
    return vf in _CON_NAMED or vf == "installed"


# A release tag that is a project's name, a version and a build count: rarch-v1.22.2-14.
_TAG_BUILD_COUNT_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*-[vV]?(\d+(?:\.\d+)*)-(\d+)$")


def rebuild_tag(tag):
    """Is `tag` one rebuild of one version - a project's name, a version and a build count
    (rarch-v1.22.2-16)? Such a release line is rebuilt under the same numbers: RArch's front end
    says APP_VER 1.22.2 in every rarch-v1.22.2-N, and nothing says its cores' own counter (2.22
    under -15) moves with N - so an equal own number cannot say which rebuild a console holds."""
    return bool(_TAG_BUILD_COUNT_RE.match(str(tag or "").strip()))


def pc_ahead_behind(it, con, pc):
    """{pc_ahead, pc_behind}: this PC's copy against what the console holds (CONTRACT A7.4).

    Computed only when BOTH sides can be ranked - a PS5 folder app's 01.000.000 never reads as newer
    than v0.9.8 - and then by the one version rule. The page's console lane has no pc block, so
    there both are false; on the PC lane the PC sends them inside con.

    ...and `local_differs` (4.0.0, CONTRACT F6), for an item with no upstream: {a, b} when this PC's
    file is not the one the console holds - "This PC has v<a>, the PS5 has v<b>" - else None. It is a
    state of the tile, whose Send sends it, never an update. THE BYTES DECIDE, and the version rule
    only keeps an older file quiet: 0.4b and 0.4c compare equal by that rule and are two builds."""
    pc = pc or {}
    out = {"pc_ahead": False, "pc_behind": False, "local_differs": local_differs(it, con, pc)}
    if not pc.get("held") or same_copy(con, pc) or not version_comparable(it, pc, "pc") \
            or not version_comparable(it, con, "console"):
        return out
    pv = str(pc.get("version") or "")
    cv = str((con or {}).get("version") or "")
    if param_mm(it) and str(pc.get("version_from") or "") in ("", "param"):
        pv = major_minor(pv)
        if not pv:
            return out
    # A PACKAGE NUMBER IS NOT RANKED AGAINST A TAG THAT ONLY ADDS A BUILD COUNT TO IT. RArch's
    # package says 1.22.2 in every release of rarch-v1.22.2-N, so "1.22.2" against the console's
    # note of rarch-v1.22.2-14 read as this PC being BEHIND - and Send again asked to confirm a
    # downgrade of the very build line it was about to reinstall. Only that measured shape stops
    # the ranking: a project's name, this PC's very numbers, then "-<count>". A package at 01.12
    # against a console's v1.12.1 still ranks (behind), so the downgrade guard still asks there.
    if str(pc.get("version_from") or "") in ("", "param"):
        m = _TAG_BUILD_COUNT_RE.match(cv.strip())
        a = version_parts(pv)[0]
        if m and a and version_parts(m.group(1))[0] == a:
            return out
    r = version_cmp(pv, cv)
    out["pc_ahead"] = r == 1
    out["pc_behind"] = r == -1
    return out


def same_copy(con, pc):
    """Is the copy the console starts from this PC's file, byte for byte (4.0.0)? Then neither is the older one, WHATEVER
    EACH SIDE CALLS IT: a build published again under its version is "v0.5b-2" to whoever has read that in
    known-versions and "0.5b" in its own bytes - and the very file a console holds was asked about as older."""
    ref = (con or {}).get("pm") or (con or {}).get("gh") or (con or {}).get("pb") or {}
    mine = _sha_of((pc or {}).get("sha256"))
    return bool(mine) and mine == _sha_of(ref.get("sha"))


def _stored_copies(it, con, cst=None):
    """The copies of THIS payload that lie on the console and that a delivery would write over: the one it starts from -
    the first of them where it marks none (_write_target), unless that is another project's - and the one in this
    app's own folder. One the console cannot name carries the version this PC knows those bytes by."""
    con, prim = con or {}, None
    if not con.get("other_project"):
        prim = con.get("pm") or con.get("gh")
        if not prim and cst:
            ps4 = str((it or {}).get("platform") or "").upper() == "PS4"
            row = _write_target(((cst.get("gh" if ps4 else "pm")) or {}).get(item_stem(it)))
            mine = _s((it or {}).get("repo")).strip().lower()
            if row and _s(row.get("from")).strip().lower() in ("", mine) and not (
                    ps4 and (it or {}).get("ours") and not ours_ps4_name(row.get("f"))):
                prim = _pub(row)
    return _with_names(it, [r for r in (prim, con.get("pb")) if r])


def _with_names(it, rows):
    """These copies, each that the console cannot name under the version this PC knows those bytes by."""
    out = list(rows)
    if any(r.get("sha") and not r.get("v") for r in out):
        known, repo = known_versions() or {}, _s((it or {}).get("repo")).strip().lower()
        for i, r in enumerate(out):
            rec = {} if r.get("v") else known.get(_sha_of(r.get("sha"))) or {}
            if rec.get("version") and _s(rec.get("from")).strip().lower() in ("", repo):
                out[i] = dict(r, v=str(rec["version"]))
    return out


def copies_there(it, con, cst=None):
    """EVERY COPY OF THIS PAYLOAD ON THE CONSOLE THAT A PRESS IS HELD AGAINST: the ones a delivery writes over
    (_stored_copies) and the one Payload Manager installed from its own repository, which no delivery writes and which
    starts like any other - beside a newer one of those, an older slot was filled and started.
    PAYLOAD MANAGER'S OWN is what waits for its next start, where it says so itself: its slot is a copy nothing starts."""
    con = con or {}
    if is_pldmgr(it) and isinstance((cst or {}).get("pm_self"), dict):
        return [r for r in (con.get("pb"), {"sha": "", "v": (con.get("pending") or {}).get("v") or ""}) if r and (r.get("v") or r.get("sha"))]
    return _stored_copies(it, con, cst) + ([con["pm_repo"]] if con.get("pm_repo") else [])


def at_work(it, con):
    """(THE VERSION THAT IS AT WORK THERE, the sha of its bytes), ("", "") when nothing says: the copy that was started,
    which may lie on the console no longer - or what a program that updates itself says it is (version-file), whatever
    installer of it lies there. Of a running copy the console has no name for, this PC's name of those bytes."""
    con = con or {}
    frm, v, sha = str(con.get("version_from") or ""), str(con.get("version") or ""), _sha_of(con.get("run_sha"))
    if frm == "running-unnamed":
        return str(_with_names(it, [{"sha": sha, "v": ""}])[0].get("v") or ""), sha
    return (v, sha if frm == "running" else "") if frm in ("running", "version-file", "pm-self") else ("", "")


def outruns_copies(it, con, cst):
    """THE VERSION AT WORK THERE THAT IS PROVEN NEWER THAN EVERY COPY THAT COULD BE STARTED IN ITS PLACE, "" when not: a start
    of one of those would put the console back - the installer of an older browser over the browser that has
    updated itself since, or a slot that was filled with an older build under the copy that runs."""
    v, _sha = at_work(it, con)
    rows = copies_there(it, con, cst)
    return v if v and rows and not (it or {}).get("own_numbers") and all(
        version_cmp(v, r.get("v")) == 1 for r in rows) else ""


def repo_first(it, con, cst):
    """THE COPY PAYLOAD MANAGER INSTALLED FROM ITS OWN REPOSITORY, WHERE THAT ONE IS WHAT STARTS: {path, sha, v}, when it is
    the only one of this payload on the console or proven newer than each other; else None. Nothing is copied out
    of it: it is started from where it lies, and stays Payload Manager's to update."""
    rp = (con or {}).get("pm_repo")
    if not rp or not all(version_cmp(rp.get("v"), r.get("v")) == 1 for r in _stored_copies(it, con, cst)):
        return None
    slot = next((str(r.get("slot") or "") for r in ((cst or {}).get("pm_repo") or {}).get(item_stem(it)) or []
                 if r.get("f") == rp.get("f") and r.get("sha") == rp.get("sha")), "")
    if not re.match(r"repo/[^/]+\Z", slot) or ".." in slot or not rp.get("f") or "/" in rp["f"]:
        return None
    return {"path": "%s/%s/%s" % (PLDMGR_DIR, slot, rp["f"]), "sha": rp.get("sha") or "", "v": rp.get("v") or ""}


def own_newer(it, con, cst=None):
    """THE VERSION OF THE COPY IN THIS APP'S OWN FOLDER THERE, when it is proven newer than the one the payload starts from
    (Payload Manager's, GoldHEN's); "" when not, or with one of them alone. The console's own load puts the newer one in
    place first only where it can name both, and a start by anything else never does."""
    rows = _stored_copies(it, con, cst)
    return str(rows[1]["v"]) if len(rows) == 2 and version_cmp(rows[1].get("v"), rows[0].get("v")) == 1 else ""


def newer_there(it, con, cst, pc, tag=""):
    """THE VERSION OF A COPY ON THIS CONSOLE THAT IS PROVEN NEWER THAN THIS PC'S, "" WHEN NONE IS (4.0.0). The one rule every
    press and every delivery asks before it writes: none of them ever puts an older copy over a newer one.

    `pc` is this PC's copy (its pc block), `tag` the release a delivery goes under. A payload is held against EVERY copy
    that lies there, each by its own name (copies_there), and against what is at work (at_work) - by the bytes of THAT one:
    these very bytes in the slot say nothing about a newer copy that still runs. A copy that is
    byte for byte this PC's is never the newer one, whatever either side calls it. THIS PC'S NUMBER NEED NOT BE
    PROVEN TO BE THE OLDER ONE: what a file is called is enough to keep it back, and never enough to send it (pc_goes).
    An app is ranked as its tile is (pc_ahead_behind); for one that lives in one folder its copies elsewhere count
    too, because they go after the one that is put there. A day is no version, and an own-numbered build is never ranked."""
    it, con, pc = it or {}, con or {}, pc or {}
    mine = str(tag or pc.get("version") or "")
    if not mine or it.get("own_numbers") or _DAY_NAME_RE.match(mine.strip()):
        return ""
    cv = str(con.get("version") or "") if version_comparable(it, con, "console") else ""
    if it.get("kind") == "payload":
        sha, best = _sha_of(pc.get("sha256")), ""
        run, run_sha = at_work(it, con)
        for r in copies_there(it, con, cst) + [{"v": run, "sha": run_sha}]:
            v = str(r.get("v") or "")
            if (sha and _sha_of(r.get("sha")) == sha) or not v or _DAY_NAME_RE.match(v.strip()):
                continue
            if version_cmp(v, best or mine) == 1:
                best = v
        # (Our own shop is the one that answers: no copy of it takes over from a newer one, however it lies there.)
        if cv and not run and (it.get("ours") or not same_copy(con, pc)) and version_cmp(cv, best or mine) == 1:
            best = cv
        return best
    by_name = bool(tag) or str(pc.get("version_from") or "") == "name"
    if cv and (version_cmp(cv, mine) == 1 if by_name else pc_ahead_behind(it, con, pc)["pc_behind"]):
        return cv
    return newer_copy(it, cst, mine) if it.get("app_root") and (by_name or version_comparable(it, pc, "pc")) else ""


def pc_goes(it, con, cst, pc):
    """DOES A RUN PUT THIS PC'S COPY OF A PAYLOAD ON THE CONSOLE FIRST? (4.0.0) Run starts the newest copy the console can have
    now, and that is its own unless this PC's is proven better: there is none there, or this PC's is later than each of
    them, or one that nothing publishes and that differs - the user has just built it. The same bytes need no sending,
    and of two that nothing can rank the console's own stays. A console that says neither bytes nor versions (older than
    3.99.5) is sent this PC's, as ever - never over one its note says is newer."""
    it, con, pc = it or {}, con or {}, pc or {}
    if not pc.get("held") or newer_there(it, con, cst, pc):
        return False
    rows = copies_there(it, con, cst)
    if _int((cst or {}).get("api")) < 2 or not rows:
        return True
    sha = _sha_of(pc.get("sha256"))
    other = [r for r in rows if not sha or _sha_of(r.get("sha")) != sha]
    if not other:
        return False
    if it.get("local_only") or (it.get("curated") is False and not it.get("repo") and not source_key(it)):
        return True
    return (version_comparable(it, pc, "pc") and len(other) == len(rows)
            and all(version_cmp(pc.get("version"), r.get("v")) == 1 for r in other))


def local_differs(it, con, pc):
    """{a, b}: this PC's version and the console's of an item that has no upstream (`local_only`), when
    the two files are not the same bytes and this PC's is not older by the version rule (CONTRACT F6) -
    else None. The console's copy is the one it starts from (Payload Manager's slot, GoldHEN's copy),
    else this app's own folder copy; a copy it has not hashed yet says nothing."""
    con, pc = con or {}, pc or {}
    if not (it or {}).get("local_only") or not pc.get("held"):
        return None
    ref = con.get("pm") or con.get("gh") or con.get("pb") or {}
    mine, theirs = _sha_of(pc.get("sha256")), _sha_of(ref.get("sha"))
    if not mine or not theirs or mine == theirs:
        return None
    a, b = str(pc.get("version") or ""), str(ref.get("v") or con.get("version") or "")
    if version_cmp(a, b) == -1:
        return None
    return {"a": a, "b": b}


def _console_have_v2(it, plat, cst, apps, own, out, folder_have, from_folder, pc_busy=False,
                     fam=FAM_UNSET):
    """console_have() for a console that answers api 2 (CONTRACT A7.5): the con block's version,
    and the two shas it carries kept apart - `sha`, the bytes the console holds (a payload's
    primary copy, a folder app's eboot.bin), and `ns`, what the console's note says was delivered
    (the package or archive). They are never mixed: an eboot's sha is not the zip's digest.

    The same rows as before otherwise. A console holding nothing, or not answering, still gets
    this PC's copy marked "folder", which the panel prints as this PC's and never as the console's.
    """
    if it.get("kind") == "payload":
        cst = family_named(cst, item_stem(it), run_stem(it), fam)      # the same names the con block reads
    con = console_facts(it, cst, apps, pc_busy=pc_busy, fam=fam)
    out["con"] = con
    out["sha"], out["ns"] = "", ""
    out["other_project"] = None
    if it.get("kind") == "payload":
        if it.get("place") or str(it.get("shape") or "") == "file":
            return from_folder() if folder_have else out
        if it.get("ours") and cst.get("version"):
            out.update(have=str(cst["version"]), held=True)
            out["from"] = "installed"
            return out
        # ANOTHER PROJECT'S BYTES WHERE THIS ONE STARTS FROM (D2): nothing of them is this item's -
        # no version, no length, no sha that a release could be "proven" against.
        op = con.get("other_project")
        if op:
            out.update(held=True, have="", size=0, sha="", same_as_folder=False, bytes=False,
                       other_project=dict(op))
            out["from"] = (REASON_REPLACES if op.get("old") else
                           REASON_OTHER_PROJECT if op.get("from") else REASON_SLOT_UNPROVEN)
            return out
        # PAYLOAD MANAGER'S OWN WORD, AND A PROGRAM'S OWN VERSION FILE (4.0.0, D4.3, E7.9), NAME NO BYTES.
        # The slot or folder copy beside them is another build's, so its sha and its length prove
        # nothing about what the console has: a release "proven" by the dead Payload Manager slot read
        # current while 0.6.3 ran, and BrowserPS5's old installer read re-published under its own tag.
        if plat == "PS5" and item_stem(it) == "pldmgr" and isinstance(cst.get("pm_self"), dict):
            if not (con.get("version") or con.get("held") or con.get("running")):
                return from_folder() if folder_have else out
            out.update(held=True, have=str(con.get("version") or ""))
            out["from"] = str(con.get("version_from") or "") if out["have"] else ""
            return out
        if con.get("version_from") == "version-file":
            out.update(held=True, have=str(con.get("version") or ""))
            out["from"] = "version-file"
            return out
        # IT RUNS, FROM BYTES NO LONGER ON THE CONSOLE (a payload started this boot whose PB_DIR and
        # slot copies are gone since): the console's ran record names what runs, and that is what it
        # has - the same version the tile prints (A7.5), never "" beside a tile that names it. Its
        # sha is the bytes that run, so the Updates row can still prove them the release.
        if not con.get("held") and con.get("version_from") == "running" and con.get("version"):
            out.update(held=True, have=str(con["version"]), sha=str(con.get("run_sha") or ""))
            out["from"] = "bytes"
            return out
        if not con.get("held"):
            return from_folder() if folder_have else out
        stem = item_stem(it)
        copies = (cst.get("pm") if plat == "PS5" else cst.get("gh")) or {}
        prim = _primary(copies.get(stem) or [])
        pb = folder_copy_of(it, cst, fam)
        ref = prim or (dict(pb, v=pb.get("rv", "")) if pb else None) or {}
        vf_src = ""
        vfr = con.get("version_from")
        if vfr == "running":
            hit = [c for c in (copies.get(stem) or []) + ([pb] if pb else [])
                   if c and c.get("sha") and c.get("sha") == con.get("run_sha")]
            vf_src = hit[0].get("vf", "") if hit else "journal"
        elif vfr in ("payload-manager", "goldhen"):
            vf_src = (prim or {}).get("vf", "")
        elif vfr == "shop-folder":
            vf_src = (pb or {}).get("vf", "")
        out.update(held=True, have=con.get("version") or "",
                   size=_int(ref.get("s")), sha=str(ref.get("sha") or ""),
                   note=str((pb or {}).get("v") or ""))
        out["from"] = ("" if not out["have"] else "bytes" if vf_src in _VF_BYTES else "taken")
        psha = str(it.get("sha256") or "").lower()
        if folder_have and psha and out["sha"] and out["sha"] == psha:
            out.update(same_as_folder=True, bytes=True)
        return out
    # homebrew
    if not con.get("held"):
        return from_folder() if folder_have else out
    folder_app = ps5_app_folder(it, plat)
    vfr = con.get("version_from") or ""
    iv = con.get("inst_ver") or ""
    tk = con.get("taken") or {}
    out.update(held=True, inst=iv, note=str(tk.get("v") or ""))
    if con.get("installed"):
        # A NOTE THE INSTALLED NUMBER HAS OUTRANKED DESCRIBES WHAT WAS THERE BEFORE: the app updated itself,
        # or a newer package was installed by hand. Its checksum held against the release made the very
        # version that is installed read "re-published", a counted update for ever. A note that names
        # no version was never outranked - its checksum is all it says.
        out["ns"] = "" if (vfr == "installed" and tk.get("v")) else str(tk.get("sha") or "")
        out["sha"] = str((con.get("fp") or {}).get("sha") or "")
    else:
        out["ns"] = str((con.get("kept") or {}).get("ns") or "")
    if con.get("version"):
        out["have"] = con["version"]
        out["from"] = vfr
        out["mm"] = bool(vfr == "installed" and param_mm(it))
        out["param"] = bool(vfr == "installed" and folder_app)
        out["own"] = bool(own and vfr == "installed")
    # (con.cannot_compare: nothing the console holds can be ranked - `have` stays "" and the update
    # lane says "cannot compare" from the con block itself, showing the app's own number.)
    # THIS PC'S COPY, BY THE BYTES THE CONSOLE NAMES: the package its note says it was given, or
    # the folder app's eboot.bin - else, for a package with no note, its own number as before.
    psha = str(it.get("sha256") or "").lower()
    peb = str(it.get("eboot_sha") or "").lower()
    if folder_have:
        if out["ns"] and psha and out["ns"] == psha:
            out["same_as_folder"] = True
        elif out["sha"] and peb and out["sha"] == peb:
            out["same_as_folder"] = True
        elif (not out["ns"] and iv and not folder_app and it.get("app_version")
              and same_version(iv, str(it.get("app_version")))):
            out["same_as_folder"] = True
    return out


def ps5_app_folder(it, plat):
    """Is this a PS5 app placed as a FOLDER - whose installed number is its own, not a tag?

    ONE TEST FOR EVERY SHAPE IT COMES IN. A folder the scan found says shape "folder"; an offer
    row for one (MihawkOS, Vita3K) says shape "zip", or only ext ".zip". Asked as `shape ==
    "folder"` alone, an offer's 01.000.000 is ranked against its release note (v0.3-alpha) and
    hides the next release (v0.4-alpha)."""
    return (str(plat or "").upper() == "PS5"
            and (str((it or {}).get("shape") or "") in ("folder", "zip")
                 or str((it or {}).get("ext") or "").lower() == ".zip"))


def own_numbers(it, rel=None):
    """Is this build numbered apart from the release `rel` names? (curated "own_numbers")

    DECIDED BY THE ITEM, NOT BY WHETHER A NOTE EXISTS. Itemzflow's PS5 package says 1.14 while its
    project's GitHub tags say 1.08 - two numbering systems, each console's build on its own - so
    whether 1.14 was "ahead" of a 1.09 depended on whether a stale note happened to be there: with
    one a real update was offered, without one the same console showed nothing. For such an item
    an installed or folder number is never ranked against a tag: the bytes decide, else the
    console's note, else the row offers the release without claiming to have ranked it.

    A VERSION READ OFF THE ITEM'S OWN DOWNLOAD PAGE IS THE BUILD'S. pkg-zone names each console's
    build by its own number (/download/ps5/ITEM00001/1.14 lands as PS5_ITEM00001_v1.14.pkg), so a
    release from the direct source (lane "direct") is ranked as usual - kept apart, the live
    Itemzflow rows (1.14 against 1.14, 01.08 against 1.08) would read "Update to" the version
    already there. Only a tag from elsewhere (the GitHub project) is kept apart.
    """
    if not (it or {}).get("own_numbers"):
        return False
    return str((rel or {}).get("lane") or "") != "direct"


def _home_dir(kind, plat, title, game=None):
    """The folder an item's own files belong in, as the catalogue writes it: Payloads|Homebrews\\<console>\\<title>,
    and for a game's payload (`game`, its block) Game Mods\\<console>\\<game folder>\\<title>."""
    if kind == "payload" and isinstance(game, dict):
        return "%s/%s/%s/%s" % (GAME_MODS, plat, str(game.get("folder") or game.get("name") or title), title)
    return "%s/%s/%s" % ("Payloads" if kind == "payload" else "Homebrews", plat, title)


def _offer_row(kind, key, c, plat, items):
    """One invented row for one console, or None when it is already here or cannot be placed."""
    if plat not in PLATFORMS:
        return None                           # an entry with no platform cannot be placed
    # ALREADY HERE IS A QUESTION ABOUT ONE CONSOLE'S FOLDER. Asked of the whole catalogue, an entry
    # present for the PS4 hid its own PS5 offer - and one project supplies both consoles more often
    # than not (ftpsrv, nanodns, Itemzflow, PS4-Xplorer).
    if already_here(c, key, [i for i in items
                             if str(i.get("platform") or "").upper() == plat]):
        return None
    title = c.get("title") or key
    # THE SAME ID THE SCAN WILL PRODUCE once this has been downloaded. The file lands in a folder
    # named after the title and scan_group() ids it by slug(folder), so deriving it any other way
    # means the downloaded copy and the offer never recognise each other - the item would be listed
    # twice, once as present and once as still available.
    # A PAYLOAD WITH A MARKER IS THE EXCEPTION: the scan identifies it by what is inside the file
    # and ids it by the curated KEY, whatever its folder is called.
    ident = key if (kind == "payload" and c.get("marker")) else (slug(title) or key)
    # A GAME'S MOD GOES WITH ITS GAME (4.0.0, CONTRACT F6): Game Mods\\<console>\\<game folder>\\<title>, a
    # folder of its own so two projects' files and release notes never meet. (A homebrew package that
    # serves games is still a homebrew: nothing under Game Mods is ever a package.)
    g = c.get("game") if isinstance(c.get("game"), dict) else None
    dest = _home_dir(kind, plat, title, g)
    if kind == "payload" and g is not None and c.get("local_only"):
        dest = dest.rpartition("/")[0]                       # where a copy is put by hand
    it = {
        "id": ident, "kind": kind, "platform": plat, "group": title,
        # WHAT IT WILL BE ONCE IT IS HERE. This answered "zip" for anything that was not a
        # .pkg, which is right for an emulator's archive and wrong for a payload: an
        # offered payload came out as an archive with no version, and the panel's own rule
        # is that only a homebrew is ever an archive. No payload had ever been offered
        # before one was (the entry for a project nobody had downloaded yet), so this
        # branch had simply never run.
        # ...AND A FIFTH SHAPE, "file": something that is neither run, installed nor opened, but
        # written to one fixed path on the console under an exact name (`place`). The archive it
        # may happen to be is not ours to open - the program it belongs to opens it.
        "shape": ("file" if c.get("place")
                  else "elf" if (kind == "payload"
                                 and str(c.get("ext") or ".elf").lower() == ".elf")
                  # ...and a SIXTH, "bin" (4.0.0, CONTRACT E5): a raw PS4 payload, never an archive.
                  else "bin" if (kind == "payload" and str(c.get("ext") or "").lower() == ".bin")
                  else "pkg" if str(c.get("ext") or "").lower() == ".pkg" else "zip"),
        "path": "", "dest_dir": dest,
        "size": 0, "sha256": "", "version": "", "version_from": "",
        # AN INVENTED ROW, not a file. The grid hides these - there is nothing to
        # press - while a real entry with have:false is a genuine item this PC happens
        # not to hold, and its tile must still show.
        "have": False, "offer": True, "curated": True,
    }
    for k in CURATED_FIELDS + ("title_id",):
        if k in c and c[k] is not None:
            it[k] = c[k]
    # THE KEY IS OFTEN THE TITLE ID ITSELF (ITEM00001, LAPY20009), and an offer that does
    # not carry it cannot be matched against what the console lists as installed - the one
    # thing a tile for something not downloaded yet can still say.
    if not it.get("title_id") and kind == "homebrew" and _TID_RE.match(str(key)):
        it["title_id"] = str(key)
    _curated_source(it, c)
    it.setdefault("port", 0)
    it.setdefault("autostart", False)
    _local_only(it)
    _pack_ours(it)
    if is_carried(it):
        # NO ASSET NAMES IT EITHER, and a console's own build writes it out under the name it has inside this
        # app - which is the name a console's copy is known by while this PC has none.
        it["file"] = os.path.basename(str(it["bundled"]))
    if it.get("local_only"):
        # NOT AN OFFER TO DOWNLOAD, AND STILL A TILE: the panel shows it dimmed, saying which file to put
        # in which folder (`drop_file` in `dest_dir`) - the only thing that can be done about it.
        it["drop_file"] = _drop_name(c)
        # ...and it has no `asset` a console's copy of it could be known by, so the name that copy has
        # is said here: the entry's own key, as in the consoles' generated tables. A console that
        # holds or runs the file is then read as holding it while no PC does.
        it.setdefault("file_as", key + str(c.get("ext") or ".elf").lower())
    return it


def known_versions(root=None):
    """Versions this app has PROVEN, keyed by the file's own sha256.

    Some payloads carry no version anywhere - not in the binary, not in the filename - so the only
    honest answer would be a blank. But a file that is byte-for-byte the size of an asset in an
    upstream release IS that release, and the running app makes that comparison every time it
    checks for updates. What it learns is written to assets/payloads/known-versions.json and
    stamped in here, so the answer ships inside both ELFs and is there on a console with no PC and
    no internet. Keyed by sha256, so a different build of the same project never inherits it.
    """
    # A PACKAGED BUILD HAS NO assets/ BESIDE IT. __file__ is inside the one-file extraction, so the
    # path below resolves to somewhere that does not exist and this returned {} in every shipped
    # exe - which is how six payloads ended up with no version, and therefore no update, for ever.
    if root is None and getattr(sys, "frozen", False):
        # ...AND WHAT THIS PC HAS PROVEN SINCE, kept beside its config (see set_versions_dir).
        # The table the build carries is a snapshot: a payload that writes no version of its own
        # and was updated after that build has only this to name it. Without it the version came
        # up blank the moment a newer release appeared - and a blank cannot be compared, so that
        # newer release was never offered. The build's own answer wins for any file both know: it
        # is the one every console was shipped with. A build whose own table did not unpack still
        # has this one; the repository path below never exists inside a packaged build.
        out = dict(_read_versions(_kv_learned[0]) or {}) if _kv_learned[0] else {}
        out.update(_read_versions(_bundled_versions_path()) or {})
        return out
    here = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(here, "assets", "payloads", "known-versions.json")
    return _read_versions(p) or {}


def fw_known_live(kv=None):
    """THE CATALOGUE'S fw_known AS THIS PC KNOWS IT NOW (4.0.3): {sha256: {"fw_range": range}} for every build the table of
    proven versions (known_versions(), or `kv`) gives a range - the build's own table and what this PC proved since,
    ranges its releases stated included (remember_version). The panel's answer carries it, so a page judges a build by
    what this PC judges it by, not by the table of the day the catalogue was generated (tools/gen_payload_catalog.py
    fw_known_table builds that one the same way)."""
    table = known_versions() if kv is None else kv
    if not isinstance(table, dict):
        return {}
    return dict((str(h).lower(), {"fw_range": r["fw_range"]})
                for h, r in sorted(table.items(), key=lambda x: str(x[0]))
                if isinstance(r, dict) and r.get("fw_range") is not None)


def _bundled_versions_path():
    """The table a packaged build carries inside itself (PKG-MUTANT-SHOP.spec, payload-versions)."""
    return os.path.join(getattr(sys, "_MEIPASS", ""), "payload-versions", "known-versions.json")


def _read_versions(path):
    """The "versions" table of a known-versions file, or None when it cannot be read."""
    try:
        with io.open(path, encoding="utf-8") as f:
            doc = json.load(f)
        v = doc.get("versions") if isinstance(doc, dict) else None
        return v if isinstance(v, dict) else {}
    except Exception:
        return None


# WHERE A PACKAGED APP KEEPS THE VERSIONS IT PROVES. None until set_versions_dir() names a folder;
# a source checkout always uses the repository's own table and never looks here.
LEARNED_VERSIONS_NAME = "known-versions.json"
_kv_learned = [None]
# Bumped whenever a version is learned that was not known before. live_catalog() folds it into
# its signature, so the catalogue is rebuilt - and the panel repaints - without waiting for the
# folder itself to change, which a recorded version never does.
_kv_gen = [0]


def set_versions_dir(folder):
    """Keep the versions a PACKAGED app proves in `folder` (the one beside its config).

    remember_version() wrote them to a path inside the exe's own extraction - a temporary folder
    that is deleted when the app exits, and that known_versions() never read anyway. So a payload
    with no version of its own, updated through the app, was nameless again on the next check.
    """
    path = os.path.join(folder, LEARNED_VERSIONS_NAME) if folder else None
    with _kv_lock:
        if path != _kv_learned[0]:
            _kv_learned[0] = path
            # A catalogue built before this was known is missing what the file names, and its
            # cache key would not move by itself - so move it.
            _kv_gen[0] += 1


def retired_entry(curated, key, sha, known):
    """The RETIRED project's entry a payload's bytes are of - by the entry its marker names (`key`), else by the
    project `known` (the table of proven versions) records for its sha256 - or None."""
    pays = _curated_payloads(curated)
    ent = pays.get(str(key or ""))
    if isinstance(ent, dict) and ent.get("retired"):
        return ent
    frm = _s(((known or {}).get(str(sha or "").lower()) or {}).get("from")).strip().lower()
    return next((c for c in pays.values() if isinstance(c, dict) and c.get("retired")
                 and _s(c.get("repo")).strip().lower() == frm), None) if frm else None


def ignored(curated, it, known=None):
    """Is this item one the catalogue is told to leave out?

    REMOVING AN ENTRY IS NOT THE SAME AS REMOVING THE THING. Everything in the owner's folder is
    catalogued whether or not there is a curated entry for it - that is the whole point of the
    scan - so deleting an entry leaves the same row behind, named by the title id inside the file
    and stripped of everything the entry knew. "Remove it from the app" has to mean the list stops
    mentioning it while the owner's files are left exactly where they are, which is what this is.

    Matched against the three names one item can be known by: the console's title id, the id the
    scan gave it (a marker's key, or the folder's slug) and the curated key it matched. Case and
    separators are ignored, so "PKGI13337" and "pkgi13337" are the same instruction.

    A RETIRED PROJECT'S FILE IS LEFT OUT BY WHAT IT IS (4.0.0): its entry is there to name those bytes and
    for nothing else. By the marker in it, or by its sha256 (`known`, the table of proven versions), and never
    by its name or its folder's: kstuff-lite and Kstuff-NG are both kstuff.elf, a Kstuff-NG in a folder called
    "kstuff" is the one the panel is about, and a file nobody can name in that folder is the user's own
    (apply_curated gives it no such entry) - listed, and asked about before it goes into a shared slot
    (slot_guard).
    """
    if it.get("kind") == "payload" and retired_entry(curated, it.get("curated_key"), it.get("sha256"), known):
        return True
    want = set()
    for x in (curated or {}).get("ignore") or []:
        k = re.sub(r"[^a-z0-9]+", "", str(x).lower())
        if k:
            want.add(k)
    if not want:
        return False
    for cand in (it.get("title_id"), it.get("id"), it.get("curated_key"), it.get("group")):
        k = re.sub(r"[^a-z0-9]+", "", str(cand or "").lower())
        if k and k in want:
            return True
    return False


def build(src, curated, known=None):
    """The catalogue for a folder. `curated` is the hand-written table, passed in by the caller.

    It is passed in rather than read here because the two callers get it from different places: the
    build tool reads assets/payloads/curated.json, and the running app reads the copy the generator
    embeds in the catalogue itself - so a live rescan needs no file the exe does not carry.

    THE EMBEDDED CATALOGUE COMES FROM THE MAIN ROOT ONLY (CONTRACT C5): one folder, `src`. The other
    drives' folders are the running app's business - live_catalog().
    """
    if not os.path.isdir(src):
        raise SystemExit("source folder not found: %s" % src)
    return _catalog_doc(_catalog_items(_scan_root(src, curated), curated, known), curated)


def named_console(name):
    """"PS4" / "PS5": the one console a file's name tags - the rule a download is picked by - "" for none or both."""
    return _only(c for c in PLATFORMS if _names_console(str(name or "").lower(), c.lower()))


def built_for_other(path, name, plat, pays, sha="", known=None, named=False, ours=False, seen=None):
    """"PS4" / "PS5" when the payload at `path` is that console's and not `plat`'s, else "" (4.0.0).

    `name` is what it is called, `named` whether a marker names it for `plat`, `ours` whether it is our own,
    `seen` what the caller has read out of its bytes: (elf_console's answer, the entry a marker names it for on
    the OTHER console).

    WHICH CONSOLE IT IS FOR, by the first of these that says: the name its project published these very bytes
    under (known-versions' `asset`: ftpsrv and nanodns publish both consoles' ELFs in one release, one marker in
    both), the start code in them, and the file's own name - that one only for bytes nobody has published: PS4Mount
    is a PS5 program, and "PS4 Mount.elf" is what somebody calls it. When nothing says it, a file that only an
    entry of the other console's names is the other console's.

    Only where the bytes are known to be a project's: a marker names them, for either console, or they are our
    own. A file of the user's own that only has "ps4" in its name is as sendable as it ever was."""
    other = "PS4" if plat == "PS5" else "PS5"
    if ours:
        # OUR OWN BY ITS BYTES (ours_console): "mutant shop 3.99.5.elf" does not say which console it is for.
        con = ours_console(path)
        theirs = con != plat if con else (
            ours_ps4_name(plain_name(name)) if plat == "PS5" else ours_name(name) == OURS[0])
    else:
        pub = ((known or {}).get(str(sha or "")) or {}).get("asset")
        says = named_console(pub)
        if not says:
            says = (seen[0] if seen else elf_console(path, sha)) or ("" if pub else named_console(name))
        if says == plat or (named and not says):
            return ""
        theirs = named or (seen[1] if seen else identify_elf(path, pays, other)[0])
    return other if theirs else ""


def _mark_other_console(rows, root, curated):
    """A file the other console runs (built_for_other) is listed, says so, and is never this console's item -
    nor sent to it."""
    pays = (curated or {}).get("payloads") or {}
    kv = known_versions() if rows else {}
    for it in rows:
        if it.get("kind") != "payload" or it.get("runnable") is False or it.get("shape") not in ("elf", "bin"):
            continue
        plat = str(it.get("platform") or "").upper()
        name = os.path.basename(str(it.get("path") or ""))
        theirs = built_for_other(os.path.join(root, *str(it["path"]).split("/")), name, plat, pays,
                                 sha=it.get("sha256"), known=kv,
                                 named=it.get("identified_by") == "content", ours=it.get("ours"))
        if theirs:
            it.update(runnable=False, why_not="phb_add_%s_payload" % theirs.lower(), ours=False, file=name,
                      title=os.path.splitext(name)[0])
            it["id"] = _own_id(it, _entry_ids(curated))


def _scan_root(path, curated, rid=""):
    """One root's items, curated - with `root_id` on each when the root is another drive's (C5)."""
    rows = scan(path, curated)
    _mark_other_console(rows, path, curated)
    items = apply_curated(rows, curated)
    for it in items:
        if is_carried(it) and it.get("identified_by") == "content":
            # WHICH OF TWO BUILDS OF ONE VERSION IS THE LATER (mark_superseded; never shipped).
            it["_built"] = build_facts(os.path.join(path, *str(it.get("path") or "").split("/")))[1]
        if it.get("pack_dir") and it.get("shape") == "zip" and not it.get("version"):
            # A DATA PACK NAMES ITS OWN VERSION (4.0.0, CONTRACT E7.12): manifest.json in its one folder.
            v = pack_zip_version(os.path.join(path, *str(it.get("path") or "").split("/")),
                                 it.get("pack_dir"))
            if v:
                it["version"], it["version_from"] = v, "file"
    if rid:
        for it in items:
            it["root_id"] = rid
    return items


def _catalog_items(scanned, curated, known=None):
    """What a catalogue lists, given every root's scanned items (the main root's first).

    The scanned items, then everything the curated table says EXISTS but no root holds; minus what
    the table ignores; payload versions proven by sha256; two files of one item marked superseded.
    One root in, the same list 3.99.5's build() made (in the same order) - that is what keeps the
    generated catalogue unchanged by this function existing."""
    # ...and then everything the curated table says EXISTS but this folder does not hold. The panel
    # needs both to answer "what can I get?" without pretending the folder is the whole world.
    # Asked of EVERY root (C5): a program held only on another drive is here, not on offer.
    offers = available_items(curated, scanned)
    # ...minus whatever the table says to leave out, scanned or invented alike (see ignored()).
    kv = known if known is not None else known_versions()
    held = [it for it in scanned if not ignored(curated, it, kv)]
    offers = [it for it in offers if not ignored(curated, it, kv)]
    for it in held + offers:
        if it.get("version") or it.get("kind") != "payload":
            continue
        hit = kv.get(it.get("sha256") or "")
        if hit and hit.get("version"):
            it["version"] = hit["version"]
            it["version_from"] = "release"
    for it in held + offers:
        it["section"] = section_of(it)               # every row, so the page never has to work it out
    mark_opened(held)                                # first: an archive already opened is no candidate below
    mark_superseded(held, _entry_ids(curated))
    # The scan's own order (kind, platform, id), stable - with the copy that IS the item first
    # among its superseded twins, so a lane that takes the first match by id takes it.
    held.sort(key=lambda it: (it["kind"], it["platform"], it["id"], bool(it.get("superseded"))))
    return held + offers


def _catalog_doc(items, curated):
    tot = {}
    for it in items:
        if it.get("superseded"):
            continue                    # a second file of an item is not a second item
        key = "%s_%s" % (it["kind"], it["platform"].lower())
        tot[key] = tot.get(key, 0) + 1
    return {
        # NO TIMESTAMP. A generated file that changes every run cannot be compared by --check, and
        # this project already has a gate that exists because a stale blob shipped unnoticed.
        "schema": 1,
        # THE CURATED TABLE TRAVELS WITH THE CATALOGUE. A live rescan - after the update button
        # replaces a payload, or the user drops a file in while the panel is open - needs the
        # markers, ports and upstreams, and this way it needs no file the exe does not already ship.
        "curated": curated,
        # A CONSTANT, NOT THE FOLDER'S NAME (CONTRACT C7): the same catalogue whether the folder is
        # still "Mutant Payloads & HomeBrews" or already "Mutant Shop".
        "source_name": SOURCE_NAME,
        "counts": tot,
        "items": items,
    }


def mark_opened(items):
    """AN ARCHIVE ON ANOTHER DRIVE THAT HAS BEEN OPENED IS NOT A SECOND ITEM (CONTRACT C5). It is read where
    it is and its app is unpacked into the main folder; that drive is read only, so the archive cannot
    be renamed *.zip.unpacked the way one in the main folder is, and its row stayed beside the app it
    had already become. THE BYTES SAY SO: the row of an archive on another drive is superseded by the
    app (or package) on the same console that was opened out of an archive with that very sha256 - its
    release note's, or the note unpack_zip leaves beside what it opened. A newer archive of the same
    program has other bytes and stays listed; so does this one when the app is gone. `superseded_by`
    names the app, whose id is not the archive's. Returns `items` without their `_from_archive`."""
    by = {}
    for it in items:
        sha = it.pop("_from_archive", "")
        if sha:
            by.setdefault((str(it.get("platform") or "").upper(), sha), it.get("id"))
    for it in items:
        if it.get("shape") != "zip" or not it.get("root_id"):
            continue
        if it["root_id"] == pcfolders.MAIN_SHOP_ROOT_ID:
            continue                                 # the main drive's own folder: written to, renamed
        hit = by.get((str(it.get("platform") or "").upper(), str(it.get("sha256") or "")))
        if hit and it.get("sha256"):
            it.update(superseded=True, have=False, superseded_by=hit)
    return items


def _other_type(it):
    """1 for a payload file that is not of the type its entry names - see mark_superseded, 2."""
    return int(it.get("kind") == "payload"
               and not str(it.get("file") or "").lower().endswith(str(it.get("ext") or ".elf").lower()))


# A version - with what says it came before one (-rc1, -beta2, -fix1) - or a date inside a file name, between the
# separators names are made of.
_BUILD_VER_RE = re.compile(r"(?:^|(?<=[ ._-]))(?:(?:v?\d+(?:\.\d+)+[a-z]*\d*|v\d+[a-z]*\d*)"
                           r"(?:[ ._-](?:alpha|beta|rc|pre|preview|fix|hotfix)\d*(?=$|[ ._-]))*"
                           r"|20\d\d[-_.]?\d\d[-_.]?\d\d)(?=$|[ ._-])", re.I)


def _build_stem(name):
    """Which BUILD of a project a file is, by its name: without type, copy suffix, version and date.
    auto-baseps5.elf and auto-mvfg120.elf are two builds of every release of one project;
    pldmgr_v0.6.3.elf and pldmgr_v0.6.5.elf are one build of two releases."""
    n = os.path.splitext(plain_name(name))[0].lower()
    return re.sub(r"[ ._-]+", "-", _BUILD_VER_RE.sub("", n)).strip("-")


# A pre-release's tag ends in "-pre-<its commit>" (webkit-autoloader-installer_v0.9.1-pre-8736bec.elf): the hash is no build.
_PRE_HASH_RE = re.compile(r"([-_]v?\d+(\.\d+)*[a-z0-9]*-pre)-[0-9a-f]{7,40}$", re.I)


def _build_key(name):
    """WHICH BUILD A FILE IS, AS EVERY LANE ASKS IT (4.0.4): _build_stem of its name - with the 7 to 40 hex characters a
    pre-release's tag ends in cut off first ("..._v0.9.1-pre-8736bec" is "..._v0.9.1-pre"). _builds (one item) and own_copy (a
    download's older copy) ask this one key. They asked two: _builds cut the hash and own_copy did not, so the release
    v0.9.1-pre-8736bec downloaded beside v0.8.4 was one item of two files - and the older one was kept, "not known to be an
    older copy of this one", for good. Only a name that ends in such a tag is changed."""
    base, ext = os.path.splitext(plain_name(name))
    cut = _PRE_HASH_RE.sub(r"\1", base)
    return _build_stem(cut + ext if cut != base else name)


def _builds(rows):
    """{id(row): which build of its project the file is} for every payload a marker names: _build_stem of the name
    the project published these bytes under, when known-versions has them, else of the file's own. An
    entry with `file_as` is one build whatever its releases call the file, and the same bytes are one.

    A BUILD FOR OTHER FIRMWARE IS ANOTHER BUILD (4.0.2). Kstuff-NG v1.06's kstuff.elf and
    kstuff-14xx.elf carry one marker and one version, and the entry's file_as made both "kstuff.elf": one
    build, so mark_superseded kept the lower sha256 - the 14xx file - and hid the other from every console.
    A name one of the entry's `variants` names is that variant's build, under its own file_as.

    A PRE-RELEASE'S HASH IS NO BUILD (4.0.2). PLK publishes webkit-autoloader-installer_v0.9.1-pre-8736bec.elf:
    _build_stem takes "v0.9.1-pre" for a version and keeps "8736bec", so the folder scan made the pre-release a
    program of its own, with an id of its own, beside the v0.8.4. The 7 to 40 hex characters after
    "<version>-pre" go, as proc_stem's rule takes them. Only a name that ends in that tag is rewritten: every
    other name reaches _build_stem as it did in 4.0.1, which takes ONE copy suffix off - "pldmgr (1) (2).elf"
    stays a build of its own beside pldmgr.elf, and neither hides the other."""
    kv, out, by = None, {}, {}
    for it in rows:
        if it.get("kind") != "payload" or it.get("identified_by") != "content":
            continue
        kv = known_versions() if kv is None else kv
        rec = kv.get(str(it.get("sha256") or "")) or {}
        name = os.path.basename(str(it.get("path") or ""))
        if rec.get("asset") and _s(rec.get("from")).strip().lower() == _s(it.get("repo")).strip().lower():
            name = str(rec["asset"])
        var = _fw_variant_of(_fw_variants(it), name)
        if var is not None:
            name = str(var.get("file_as") or name)
        elif it.get("file_as") and it.get("asset") and str(it["asset"]).lower() in name.lower():
            name = str(it["file_as"])
        out[id(it)] = _build_key(name)               # (4.0.4: the one key own_copy asks too)
        by.setdefault((it.get("platform"), it.get("id"), it.get("sha256") or id(it)), []).append(it)
    for same in by.values():
        one = min((out[id(it)] for it in same), key=lambda b: (len(b), b))
        out.update((id(it), one) for it in same)
    return out


def _proven_as(it, build=""):
    """WHAT THIS FILE IS PROVEN TO BE, as a key two files of one item share - None when nothing proves it
    (then only the very same bytes under the same name are the same thing). Never its folder's name:
      our own build        by the line only it writes;
      a payload            by the marker inside it and the build it is (_builds), WHATEVER THE VERSIONS ARE: the
                           Chinese 0.3 is not an older copy of the English 0.4, nor the standard PS5's
                           build one of the Pro's, nor the file that tags a console one of the file that
                           does not;
      a placed file        by its entry's marker;
      a game's mod         by its own name and a version of its own (_mod_stem): "menu v1.1" and "menu v1.2"
                           are two versions of one mod. "menu" and "menu (1)" are two files nothing ranks;
      a package            by the title id and the kind (base, update, add-on) in its header;
      an app folder        by the title id in its param.json;
      an archive           by the title id of the app inside it, or the data pack it holds."""
    if it.get("runnable") is False:
        return None
    if it.get("kind") == "payload":
        if it.get("ours"):
            return ("ours",) if it.get("version_from") == "file" else None
        if it.get("identified_by") == "content":
            return ("is", str(it.get("id") or ""), build)
        if it.get("_marked"):
            return ("placed", str(it.get("id") or ""))
        return ("mod",) + tuple(it["_mod"][:3]) if it.get("_mod") and it["_mod"][3] else None
    tid, shape = str(it.get("title_id") or "").strip().upper(), it.get("shape")
    if shape == "zip":
        if it.get("_app_tid"):
            return ("zip", it["_app_tid"])
        return (("pack", str(it.get("curated_key") or ""))
                if it.get("pack_dir") and it.get("version_from") == "file" else None)
    if not tid:
        return None
    if shape == "folder":
        return ("app", tid)
    cat = str(it.get("category") or "").lower()
    if it.get("unreadable") or not cat:
        return None
    # (Every add-on of a title carries the title's id: which one it is, its content id says.)
    return ("pkg", tid, cat, str(it.get("content_id") or "") if cat.startswith("ac") else "")


def _copies(rows):
    """`rows` in groups of files that are one item (_proven_as, or the same file twice) - one list each."""
    up = list(range(len(rows)))

    def top(i):
        while up[i] != i:
            i = up[i]
        return i
    at, build = {}, _builds(rows)
    for i, it in enumerate(rows):
        base = (str(it.get("platform") or "").upper(), it.get("kind"))
        keys = []
        k = _proven_as(it, build.get(id(it), ""))
        if k:
            keys.append(base + k)
        if it.get("sha256") and it.get("size") != 0:
            # THE SAME BYTES UNDER THE SAME NAME, a copy suffix aside. (Under another name they are a file the
            # user calls something else, and the same file kept for two games is two games' file.)
            keys.append(base + ("bytes", it["sha256"], it.get("runnable") is False, plain_name(
                os.path.basename(str(it.get("path") or ""))).lower(), it["_mod"][0] if it.get("_mod") else ""))
        for key in keys:
            j = at.setdefault(key, i)
            if top(j) != top(i):
                up[max(top(i), top(j))] = min(top(i), top(j))
    out = {}
    for i, it in enumerate(rows):
        out.setdefault(top(i), []).append(it)
    return [out[i] for i in sorted(out)]


def _best_copy(its):
    """(the copy that IS the item, the rows it stands for, the rows it does not) - see mark_superseded."""
    zips = [it for it in its if it.get("shape") == "zip" and it.get("version_from") != "file"]
    if len(zips) == len(its):
        # ARCHIVES: the number in the file name when each has one, else - and between equals - when it was
        # put here. None of it inside the archive: an app's own version very often never moves.
        nums = [version_tuple(version_from_name(os.path.basename(str(it.get("path") or "")))) for it in its]
        if not all(nums):
            nums = [()] * len(its)
        ranks = [(v, int(it.get("_mtime") or 0)) for v, it in zip(nums, its)]
    else:
        # () - no digits, nothing rule V can rank - is below every real key, so it is the top only
        # when no copy has a version (1), and then every copy is a candidate.
        ranks = [version_tuple(it.get("version") or "") for it in its]
    top = max(ranks)

    def order(it):
        name = os.path.basename(str(it.get("path") or ""))
        return (_other_type(it), -int(it.get("_built") or 0),
                0 if name == plain_name(it.get("file") or name) else 1,
                1 if it.get("root_id") else 0,
                str(it.get("sha256") or ""), str(it.get("path") or ""), str(it.get("root_id") or ""))
    best = min((it for it, r in zip(its, ranks) if r == top), key=order)
    mine, rest = [], []
    for it, r in zip(its, ranks):
        if it is best:
            continue
        # TWO ARCHIVES, OR TWO FILES OF A MOD NO MARKER NAMES, WITH OTHER BYTES AND NOTHING THAT RANKS THEM are
        # two things: both stay. So are two of one version of an entry with a build for each firmware (4.0.2,
        # D2): bytes nothing names may be either build, and a sha256's order is never what picks one.
        apart = (r == top and it.get("sha256") and it.get("sha256") != best.get("sha256")
                 and (len(zips) == len(its) or it.get("_mod") or _fw_variants(it)))
        (rest if apart else mine).append(it)
    return best, mine, rest


def _claim(it):
    """Which of several different things that share one id keeps it (the lowest): what its bytes prove
    before what its folder says, the entry's own build before a file that only has its `asset` in the name
    and of two others the shorter name (pick_asset's rule), a base package before an update, a file's own
    name before a second copy's."""
    name = os.path.basename(str(it.get("path") or "")).lower()
    asset = str(it.get("asset") or "").lower()

    def build(n):
        return re.sub(r"-ps[45]$", "", _build_stem(n))
    entry = (asset or str(it.get("curated_key") or "").lower()) if it.get("kind") == "payload" else ""
    return (0 if it.get("identified_by") == "content" or it.get("ours") else 1,
            1 if it.get("runnable") is False else 0,
            0 if entry and build(name) == build(entry + ".elf") else 1 if asset and asset in name else 2,
            0 if it.get("kind") == "payload" and _names_console(name, str(it.get("platform") or "").lower())
            else 1,
            len(build(name)) if it.get("identified_by") == "content" else 0,
            {"gd": 0, "": 1}.get(str(it.get("category") or "").lower(), 2),
            0 if name == plain_name(name) else 1,
            1 if it.get("root_id") else 0, str(it.get("kind") or ""), str(it.get("path") or ""),
            str(it.get("root_id") or ""))


def _not_the_entry(it):
    """A row that wore a catalogue entry another file PROVED to be: it is the user's own file again - without
    that entry's upstream, warnings and name."""
    for k in CURATED_FIELDS + ("needs", "bundled", "bundled_with", "source_index", "source_match",
                               "source_api"):
        if k != "game" or not it.get("_mod"):
            it.pop(k, None)
    it.update(title=os.path.splitext(os.path.basename(str(it.get("path") or "")))[0], port=0,
              autostart=False, repo=None, curated=False, curated_key="", ours=False)
    it["section"] = section_of(it)


def mark_superseded(items, taken=()):
    """TWO FILES OF ONE ITEM (CONTRACT C5, F6): a copy on another drive, two versions of one payload in one
    folder. One of them is the item; every other gets superseded: True and have: False (kept in the
    list, so the tile can name it; hidden from the grid; never served, sent or installed - local_path()
    answers None for it, and a lane that keys on `have` is told the same thing).

    NOTHING THE USER HAS DISAPPEARS. Only files PROVEN to be the same item are folded (_proven_as, or the same
    bytes under one name) - never two that merely share a folder, a file name or an id, and never two
    builds of one project (_builds), however far apart their versions are. Every other file
    keeps a row, and an id of its own: of several different things under one id the one that can prove
    it keeps it (_claim), and the rest are called by their folder and file name (_own_id; `taken`: the
    ids the catalogue uses). A press names an id, so two rows of one id were one that could not be sent.

    Which copy is the item - A TOTAL ORDER, so the input order and the drives' letters never decide:
      1. a copy whose version rule V can rank (it has digits) before every copy whose version it
         cannot: a version that cannot be read never wins over one that can, and never stands
         between two that can (a pairwise "cannot tell, so the main root wins" made a cycle -
         main 1.2 < D: "" < E: 1.3 < main 1.2 - and the input order picked the item);
      2. among those, the newest by rule V - version_tuple is its sort key (the version table in
         tools/test_payloads.py holds the two to the same answers). Archives, which say no version:
         _best_copy. Of two payload files of one version, the type the entry names (its `ext`, .elf
         without one): a PS4 project may publish the same build as an .elf and as a .bin (CONTRACT
         E5); then, for one this app carries, the build made later (build_facts); then one under its own
         name before a renamed one;
      3. the main root's copy before another drive's - and every other drive equal: a drive's letter
         (pcfolders' order) is not a reason, so re-lettering a drive never moves the item;
      4. the lower sha256, so every run picks the same one;
      5. the path;
      6. the root_id - the drive's volume serial, which a new letter does not change. An app FOLDER
         has no sha256, and its copies on two other drives share one relative path, so 4 and 5 tie
         there and only this keeps the item where it is when a drive is re-lettered.
    Offers and rows with no file take no part, and neither does an archive mark_opened() found already
    opened: chosen as the item, it hid the newer archive beside it, and both were gone from the list.
    Called once per look, on freshly scanned rows. Returns `items`."""
    rows = [it for it in items if not it.get("offer") and it.get("path") and not it.get("superseded_by")]
    live, behind = [], {}
    for group in _copies(rows):
        while group:
            best, mine, group = _best_copy(group)
            best.pop("superseded", None)
            live.append(best)
            behind[id(best)] = mine
            for it in mine:
                it["superseded"] = True
                it["have"] = False
                if it.get("kind") == "payload":
                    it["file"] = os.path.basename(str(it.get("path") or ""))   # the tile names the file itself
    by = {}
    for it in live:
        by.setdefault((str(it.get("platform") or "").upper(), str(it.get("id") or "")), []).append(it)
    used = set(i for _p, i in by) | set(taken)
    for its in by.values():
        its.sort(key=_claim)
        for it in its[1:]:
            proven = its[0].get("identified_by") == "content" or its[0].get("ours")
            same = it.get("curated_key") and it.get("curated_key") == its[0].get("curated_key")
            if same and proven and it.get("kind") == "payload" and it.get("identified_by") != "content":
                _not_the_entry(it)
            elif (it.get("kind") == "payload" and (same or it.get("title") == its[0].get("title"))) \
                    or not it.get("title"):
                # two tiles of one name are told apart by their files (a tile with no title shows its id)
                it["title"] = "%s - %s" % (it.get("title") or it.get("group") or it["id"], os.path.splitext(
                    os.path.basename(str(it["path"])))[0])
            it["id"] = _own_id(it, used)
            used.add(it["id"])
        for it in its:
            for x in behind[id(it)]:
                x["id"] = it["id"]                       # (one item is one id: the tile finds its copies by it)
    for it in items:
        for k in ("_mod", "_marked", "_app_tid", "_mtime", "_built"):
            it.pop(k, None)
    return items


# --------------------------------------------------------------------------- #
# the live view                                                                 #
# --------------------------------------------------------------------------- #
_live_lock = threading.Lock()
_live = {"sig": None, "cat": None, "unread": ()}


def _working_name(name):
    """Is this one of OUR OWN in-flight files rather than something the owner keeps?

    <x>.part is a download that has not finished, <x>.part.from records where it was coming from so
    it can be resumed, <x>.bak is the previous copy during the half second a replacement takes, and
    .unpack-<pid> is where an archive is opened before the result is moved into place.
    """
    low = str(name or "").lower()
    return (low.endswith(".part") or low.endswith(".part.from") or low.endswith(".bak")
            or low.startswith(".unpack-"))


def folder_sig(root):
    """A cheap fingerprint of the source folder: what is there, how big, how recently touched.

    DELIBERATELY SHALLOW. Payloads are walked fully - eleven files - but a homebrew is identified by
    its own entry rather than by everything inside it, because one of them is a 3,000-file app
    folder and this runs while somebody watches a panel. Adding, removing, renaming or replacing
    anything the catalogue can see changes this string; editing a texture three levels inside
    RetroArch does not, which is the right trade. Game Mods (4.0.0) is walked to the depth its scan
    reads - its FILES: an item folder is in the string by its name alone, never by its own time, which
    a download still arriving inside it moves (so the string changed or not by whether a second had
    passed) and which says nothing the files in it do not.
    """
    parts = []
    for _kind, top in SCAN_TOPS:
        base = os.path.join(root, top)
        if not os.path.isdir(base):
            continue
        for plat in PLATFORMS:
            pdir = os.path.join(base, plat)
            if not os.path.isdir(pdir):
                continue
            try:
                groups = sorted(os.listdir(pdir))
            except OSError:
                continue
            for g in groups:
                gdir = os.path.join(pdir, g)
                try:
                    names = sorted(os.listdir(gdir))
                except OSError:
                    continue
                for n in names:
                    # A FILE STILL ARRIVING IS NOT PART OF THE FOLDER YET. The download writes
                    # <name>.part and only moves it into place once it is whole and verified, so
                    # nothing the catalogue can see changes until that move - but the .part grows
                    # the whole time, and counting it made the fingerprint change on every poll
                    # and every change is a full rescan. Same for the staging folder an archive is
                    # opened into. The finished file landing still changes this string, which is
                    # the only moment the panel needs to hear about.
                    if _working_name(n):
                        continue
                    p = os.path.join(gdir, n)
                    try:
                        st = os.stat(p)
                    except OSError:
                        continue
                    parts.append("%s/%s/%s|%d|%d" % (plat, g, n, st.st_size, int(st.st_mtime)))
    # GAME MODS (CONTRACT C7, F6): <plat>\<game>\<file> and <plat>\<game>\<item folder>\<file> are
    # what scan_game_mods() reads, so both depths are in the fingerprint - a mod replaced inside its
    # item folder changes that folder's file, not the folder.
    gm = os.path.join(root, GAME_MODS)
    for plat in (PLATFORMS if os.path.isdir(gm) else ()):
        pdir = os.path.join(gm, plat)
        try:
            games = sorted(os.listdir(pdir))
        except OSError:
            continue
        for g in games:
            gdir = os.path.join(pdir, g)
            try:
                names = sorted(os.listdir(gdir))
            except OSError:
                continue
            for n in names:
                if _working_name(n):
                    continue
                p = os.path.join(gdir, n)
                if not os.path.isdir(p):
                    try:
                        st = os.stat(p)
                    except OSError:
                        continue
                    parts.append("GM/%s/%s/%s|%d|%d" % (plat, g, n, st.st_size, int(st.st_mtime)))
                    continue
                parts.append("GM/%s/%s/%s/" % (plat, g, n))
                try:
                    inner = sorted(os.listdir(p))
                except OSError:
                    continue
                for n2 in inner:
                    p2 = os.path.join(p, n2)
                    if _working_name(n2) or os.path.isdir(p2):     # nothing deeper is read
                        continue
                    try:
                        st = os.stat(p2)
                    except OSError:
                        continue
                    parts.append("GM/%s/%s/%s/%s|%d|%d" % (plat, g, n, n2, st.st_size,
                                                          int(st.st_mtime)))
    return hashlib.sha256("\n".join(parts).encode("utf-8", "replace")).hexdigest()[:16]


def live_catalog(cfg, web_dir):
    """The catalogue as the folder is RIGHT NOW, or the shipped one when the folder is not here.

    WHY THIS EXISTS. The catalogue is generated at build time so a console with no PC still has one.
    But the panel also has to notice a payload the update button just replaced, and a file the owner
    dropped in while looking at it - neither of which a baked file can show. So the PC rescans when
    the folder's fingerprint changes and serves that; a PC without the folder, and both consoles,
    keep using the shipped copy.

    The curated table comes from the shipped catalogue itself, so this needs no file the exe does
    not already carry.

    EVERY DRIVE'S FOLDER, NOT ONLY C:'S (CONTRACT C5). The main root is scanned exactly as before;
    then each read-only extra root scan_roots() lists (another drive's Mutant Shop holding
    Payloads, Homebrews or Game Mods) with the same scan. Its items carry root_id and a path
    relative to THEIR root, so local_path() finds them where they are; nothing is ever written
    there. Two files of one item anywhere are folded by mark_superseded(). A drive that cannot be
    read is left out of this look, never the whole catalogue.
    """
    baked = catalog(web_dir)
    root = source_root(cfg)
    if not os.path.isdir(root):
        # MAKE IT, THEN CARRY ON. This is the moment the app discovers the folder is missing, so it
        # is the moment to create it rather than to report it. This module is Python and therefore
        # only ever runs on a PC companion - both consoles answer /api/payloads from their own C
        # server and the baked catalogue - so there is no device here that should be left without
        # the folder. If it still cannot be made (a drive that is not plugged in, a path with no
        # permission) ensure_tree returns that as a value and the baked catalogue is served, which
        # is exactly what happened before and is still the right fallback.
        # ...AND A TEST OR A RUN FROM SOURCE IS REFUSED BY ensure_tree (CONTRACT C0.2), which is
        # the same fallback: a real folder that is not there is not made from here.
        ensure_tree(root, source_layout_for(root), cfg=cfg)
        if not os.path.isdir(root):
            return _own_have(baked, cfg), ""
    extras = scan_roots(cfg)[1:]
    try:
        # ...AND WHICH VERSIONS HAVE BEEN PROVEN. A version learned for a file already here changes
        # what the catalogue says about it without changing the folder, so with the folder alone
        # as the key the rebuilt answer waited for something unrelated to move.
        sig = "%s|kv%d" % (folder_sig(root), _kv_gen[0])
        # ...AND EVERY OTHER DRIVE'S FOLDER, by id: plugging a drive in or out changes the answer.
        for _p, _rid in extras:
            sig += "|%s:%s" % (_rid, folder_sig(_p))
    except Exception:
        return _own_have(baked, cfg), ""
    with _live_lock:
        if _live["sig"] == sig and _live["cat"] is not None:
            return _live["cat"], sig
        last, lsig, held = _live["cat"], str(_live["sig"] or ""), _live["unread"]
    # THE SAME FOLDER, AND WHAT THE LAST LOOK COULD NOT READ STILL CANNOT BE: the same answer. Reading the whole
    # folder again for it was half a second of every poll, for as long as another program held one file.
    if last is not None and held and lsig.startswith(sig + "|unread:") and all(_still_held(p) for p in held):
        return last, lsig
    curated = baked.get("curated") or {}
    _look.unread = unread = []
    try:
        # The main root the way build() reads it, SystemExit included.
        if not os.path.isdir(root):
            raise SystemExit("source folder not found: %s" % root)
        scanned = _scan_root(root, curated)
    # BaseException, not Exception: build() raises SystemExit as its ordinary "the folder is not
    # there any more" path, and SystemExit is not an Exception - so a drive unplugged between the
    # isdir() above and this call killed the request thread instead of falling back.
    except BaseException:
        return _own_have(baked, cfg), sig
    for _p, _rid in extras:
        try:
            scanned.extend(_scan_root(_p, curated, _rid))
        except Exception as e:
            print("[payloads] the folder on another drive was left out of this look (%s): %r"
                  % (_p, e))
    try:
        cat = _catalog_doc(_catalog_items(scanned, curated), curated)
    except BaseException:
        return _own_have(baked, cfg), sig
    cat = _merged(baked, cat, cfg)
    _look.unread = None
    if unread:
        # A FILE COULD NOT BE READ (_unread): a lock that goes away changes nothing the fingerprint sees, so this
        # answer has one no folder ever has - the look after the lock reads the folder again, and a page
        # that compares the two repaints when the file is there.
        sig += "|unread:" + hashlib.sha1("|".join(sorted(p for p, _f in unread)).encode(
            "utf-8", "replace")).hexdigest()[:8]
    with _live_lock:
        _live["sig"], _live["cat"], _live["unread"] = sig, cat, tuple(f for _p, f in unread)
    return cat, sig


def _shipped_here(cfg, it, others=()):
    """IS THE FILE THIS SHIPPED ROW DESCRIBES ON THIS PC (4.0.0)? The row is the build machine's, and a file at
    its path is only its file when the bytes are: kstuff-lite and Kstuff-NG are both kstuff.elf, and with
    one at the other's path both tiles claimed it - an Update then sent one project's bytes as the
    other's release. `others` are the paths this look found something else at.

    (held, taken): held when the length and then the sha256 are the row's (an app folder: its title id; our
    own build: that it is one); taken when something else is there."""
    p = local_path(cfg, it)
    if not p:
        return False, False
    if it.get("ours"):
        mine = ours_for(p, it.get("platform"))
        return mine, not mine
    if str(it.get("path") or "").lower() in others:
        return False, True
    try:
        if os.path.isdir(p):
            tid = str(it.get("title_id") or "").strip()
            same = not tid or (folder_app(p) or {}).get("titleId") == tid
        else:
            sha, size = str(it.get("sha256") or ""), it.get("size")
            same = ((size is None or os.path.getsize(p) == _int(size))
                    and (not sha or sha256_cached(p) == sha))
    except OSError:
        same = False
    return same, not same


def _shipped_have(cfg, it, others=()):
    """`have` on a copy of a shipped row. With another file at its path the row has NO path - nothing may
    send that file as this item - and the folder its own download goes to instead."""
    it["have"], other = _shipped_here(cfg, it, others)
    if other:
        it["dest_dir"], it["path"] = str(it.get("path") or "").rpartition("/")[0], ""
    if not it["have"] and is_carried(it) and isinstance(it.get("game"), dict):
        # ONE THIS APP BRINGS GOES INTO A FOLDER OF ITS OWN, with the files published beside it - not straight
        # into the game's folder, where the build machine happened to keep its copy.
        home = _home_dir("payload", it.get("platform"), it.get("title"), it.get("game"))
        path = "%s/%s" % (home, os.path.basename(str(it.get("path") or "") or str(it.get("file") or "")))
        root = item_root(cfg, it)
        it["dest_dir"] = home
        it["path"] = "" if root and os.path.exists(os.path.join(root, *path.split("/"))) else path


def _own_have(baked, cfg):
    """A copy of the shipped catalogue whose `have` is about THIS machine.

    For the three ways out of live_catalog that never reach _merged: the folder could not be made,
    its signature could not be read, or the scan raised. Those are exactly the machines least
    likely to hold the files, and they were being served the author's `have` verbatim - so the
    Download drawer hid every item ("you already have this") while the tile refused to install it
    ("Not on this PC"). The owner saw that on three homebrews their console had installed.

    Copied, never written through: catalog() hands out one memoised object and the nested item
    dicts come with it.
    """
    if cfg is None:
        return baked
    out = []
    for it in (baked.get("items") or []):
        it = dict(it)
        it.setdefault("section", section_of(it))
        if not it.get("offer"):
            _shipped_have(cfg, it)
        out.append(it)
    fixed = dict(baked)
    fixed["items"] = out
    return fixed


def _merged(baked, live, cfg=None):
    """Everything this build knows about, with the folder's own copy winning where there is one.

    THE PANEL IS NOT A DIRECTORY LISTING. It is the fleet's catalogue: eighteen things that exist,
    each annotated with where it can be had from - this PC, the console, or another PC. Returning
    only what is in this folder makes a second PC's panel collapse to whatever it happens to hold.

    That is not hypothetical, and the way it happened is worth writing down. A PC with no folder
    served the baked catalogue, so all eighteen tiles appeared and could be pressed. Then the folder
    started being created automatically, so an empty scan could happen - guarded by falling back to
    baked when the scan found NOTHING. The owner then took an update on that PC, which downloaded
    one file into the new folder. The scan was no longer empty, the guard no longer fired, and the
    whole panel became that single file: "Nothing here for this console" on the other tab, and no
    payloads or homebrews anywhere. One successful download emptied the shelf.

    An "or" between two catalogues was always the wrong shape. A folder that holds some of the
    items is the ORDINARY case - it is what every PC looks like between the first download and the
    last - so the two are merged: the live entry wherever the folder has the file (its real
    version, size and hash, which is what an update and a send need), the shipped entry everywhere
    else (so the tile is still there, and `here` can honestly say the bytes are elsewhere).

    Keyed on id + platform, which is what the rest of this module already treats as an item's
    identity; anything in the folder that the build has never heard of is kept as well.
    """
    def _same(it):
        """What makes two entries the same PROGRAM, whatever each is keyed by."""
        plat = str(it.get("platform") or "").upper()
        tid = str(it.get("title_id") or "").strip().upper()
        repo = str(it.get("repo") or "").strip().lower()
        out = []
        if is_carried(it):
            out.append((plat, "carried", str(it["bundled"]).lower()))     # it has neither of the other two
        if tid:
            out.append((plat, "tid", tid))
        if repo:
            out.append((plat, "repo", repo))
        return out

    def _tid_clash(a, b):
        """Do these two rows BOTH know their title id, and name different ones?

        A SHARED UPSTREAM IS NOT PROOF OF THE SAME PROGRAM. The repo key above exists so that an
        offer which knows only the project it came from can still meet the real entry, which knows
        the title id inside the file. It quietly assumed one project publishes one program, and
        the first project here that does not is RArch: one release, two packages, BGEN00070 the
        front end and BGEN00071 its 116 cores. Keyed on the repo alone the second overwrote the
        first and one of the two silently left the panel.

        So the repo still MATCHES, and a disagreement between two KNOWN ids overrules it. A row
        that does not know its id is unchanged, which is the case the repo key was added for.
        """
        ta = str((a or {}).get("title_id") or "").strip().upper()
        tb = str((b or {}).get("title_id") or "").strip().upper()
        return bool(ta and tb and ta != tb)

    # THE BAKED SIDE'S PROGRAMS, before anything is decided. A live OFFER for one of these is the
    # same program described twice - the offer by the project's name, the baked entry by the title
    # id inside the file - and only one of them may reach the panel.
    baked_real = {}
    for it in (baked.get("items") or []):
        if it.get("offer") or it.get("have") is False:
            continue
        for k in _same(it):
            # A LIST, NOT THE LAST ONE TO ARRIVE. Two programs from one project share their repo
            # key, and `=` meant the second simply replaced the first here.
            baked_real.setdefault(k, []).append(it)

    # WHICH SHIPPED ENTRIES A LIVE OFFER PROVED ARE NOT HERE. Carried as keys and applied to the
    # COPY further down, because `baked` is the memoised object catalog() hands to every caller:
    # writing "have" into it made the catalogue's own shape depend on how many times it had been
    # read (measured: 29 items, then 36, because the pass above skips entries whose have is False).
    no_bytes = set()
    found = set(str(i.get("path") or "").lower() for i in (live.get("items") or [])
                if i.get("path") and not i.get("root_id"))
    out, seen = [], set()
    for it in (live.get("items") or []):
        if it.get("offer"):
            hit = None
            for k in _same(it):
                for cand in baked_real.get(k) or ():
                    if not _tid_clash(it, cand):
                        hit = cand
                        break
                if hit is not None:
                    break
            if hit is not None:
                # Let the baked entry carry it - it knows the title id, the size and the version -
                # and remember what the offer knew: this PC does not hold the file. Remembered
                # rather than written, see no_bytes above.
                no_bytes.add((hit.get("id"), str(hit.get("platform") or "").upper()))
                continue
        out.append(it)
        seen.add((it.get("id"), str(it.get("platform") or "").upper()))
    # AN OFFER IS NOT A THING THAT EXISTS SOMEWHERE ELSE. Every other baked entry describes a file
    # that is real on some machine, which is the whole reason this merge keeps them. An entry with
    # `have` false describes a file that is real nowhere - it is this build's list of what COULD be
    # downloaded, and the live scan computes that same list from the same curated table, against
    # what is in the folder now.
    #
    # Keeping both is not a duplicate by id, which is why the key above did not catch it: a
    # downloaded emulator is identified by the title id inside it (PPSA50011) and the offer by the
    # slug of its name (ps5x360). Three emulators were downloaded, unpacked and installed, and the
    # drawer went on offering all three as if nothing had happened.
    # Safe unconditionally: this function is reached only with a catalogue that came out of
    # build(), and build() always runs available_items(). Every path where the scan could not be
    # done returns the baked catalogue whole, without coming through here - so "the live side
    # produced no offers" means everything is downloaded, not that nothing was computed. Gating on
    # "are there any" would have brought all of them back at exactly that moment.
    for it in (baked.get("items") or []):
        if (it.get("id"), str(it.get("platform") or "").upper()) in seen:
            continue
        # A STUB, not merely something this PC lacks. Those are two different things now: the
        # loop above can mark a real baked entry have:false to say "the bytes are not on this
        # machine", and that entry's tile must still be drawn. A stub is the row available_items
        # invents, which has no file anywhere - `offer`, or no path at all on an older catalogue
        # built before that flag existed.
        if it.get("offer") or (it.get("have") is False and not it.get("path")):
            continue
        # `have` IS A FACT ABOUT THIS MACHINE, AND IT WAS BEING INHERITED FROM THE AUTHOR'S.
        # The baked catalogue is generated by scanning the author's folder, so its `have` is true
        # for every file THEY hold. Shipped verbatim, a second PC reported "have: true" and
        # "from: peer" in the same breath - the file is here, and also the file is on the other
        # machine - and because the Download drawer keys "you already have this" on `have`, it
        # hid the item while the tile refused to install it. With the other PC switched off that
        # left a dead tile and no way to fetch what it was refusing: measured on three PS4
        # homebrews the console already had installed.
        #
        # The filesystem is asked instead, so this is right either way - the author's path often
        # does exist here as well, and then the drawer is correct to hide it. Four lines below,
        # the same reasoning already corrects `version` for the same reason.
        # A SHIPPED ENTRY DESCRIBES THE MACHINE THAT BUILT THE APP, NOT THIS ONE. The catalogue is
        # generated by scanning the author's folder at build time, so every field in it - including
        # `version` and `version_from: "file"` - is a fact about a folder on another computer at
        # another moment. Reported verbatim, a PC that does not hold the file says it read a
        # version out of a file it does not have.
        #
        # That is not cosmetic: it is why our own PS4 tile offered "3.89.0 -> v3.90.0" on a PC
        # already carrying 3.90.0. The shipped catalogue inside the 3.90.0 build genuinely records
        # 3.89.0, because that is what the author's folder held when 3.90.0 was built - a release
        # behind, by construction, for ever.
        #
        # Where the running exe CARRIES the file (our PS4 payload, see bundled_ours) the true
        # version is readable right here, and it is the version that would actually be sent.
        # Otherwise the entry keeps its shipped number and says so, so nothing claims to have read
        # a file that is not on this machine.
        it = dict(it)
        # ...AND THAT INCLUDES WHETHER THE FILE IS HERE. Done on the copy, which is the whole
        # reason the copy exists: the same line placed above it wrote into the memoised shipped
        # catalogue and left have=False on every item for the life of the process.
        if cfg is not None:
            _shipped_have(cfg, it, found)
        if (it.get("id"), str(it.get("platform") or "").upper()) in no_bytes:
            it["have"] = False
        it.setdefault("section", section_of(it))
        _b = bundled_ours(it) if it.get("ours") else None
        _v = ours_version(_b) if _b else ""
        if _v:
            it["version"], it["version_from"] = _v, "bundled"
        elif it.get("version"):
            it["version_from"] = "shipped"
        out.append(it)
    merged = dict(baked)
    merged.update(live)
    merged["items"] = out
    return merged


# --------------------------------------------------------------------------- #
# updating a payload from its upstream release                                  #
# --------------------------------------------------------------------------- #
def running_exe():
    """The .exe this process is running from, or None when it is not a frozen build."""
    if not getattr(sys, "frozen", False):
        return None
    p = os.path.abspath(sys.executable or "")
    return p if p.lower().endswith(".exe") and os.path.isfile(p) else None


def sweep_old_exe():
    """Remove what an update left beside the app. Called once at startup; finishes in the background.

    TWO FILES, BOTH MEASURED ON THE OWNER'S PC after a self-update:

      <exe>.old   the build that was running. It cannot be deleted at the moment of the swap -
                  that is the file the process is executing from - so it is left for the next
                  start. But the next start is quick: this one waits only for the PORT to come
                  free, and Windows can still hold the image for a moment after that, so a single
                  attempt at startup loses the race and the 38 MB file simply stays. Measured
                  exactly that: the app restarted itself correctly and the .old was still there.

      <exe>.new   a download that did not finish. Nothing reads it, so it was invisible - and after
                  a restart interrupted one, 25 MB of a half-fetched exe sat next to the app for
                  ever.

    So both are swept, and the sweep retries for a minute in the background rather than giving up
    on the first refusal. It never touches anything else, and a failure is not worth a word to the
    owner - it is housekeeping, and the next start tries again.
    """
    cur = running_exe()
    if not cur:
        return

    def _try(left):
        for ending in list(left):
            p = cur + ending
            try:
                os.remove(p)
                print("[update] cleared %s" % os.path.basename(p))
                left.remove(ending)
            except OSError:
                pass              # still mapped; try again shortly
        return left

    # ONE ATTEMPT INLINE, which is all it usually takes, and only then a background retry. Doing it
    # all in a thread would make the ordinary case racy for anything that looks straight afterwards.
    left = _try([e for e in (".old", ".new") if os.path.exists(cur + e)])
    if not left:
        return

    def _go():
        for _ in range(30):
            time.sleep(2.0)
            if not _try(left):
                return

    threading.Thread(target=_go, daemon=True).start()


# Releases whose exe this process has already put in place. See update_self().
_swapped_to = set()
_swap_lock = threading.Lock()


def update_self(cfg, rel, log=None):
    """Replace this companion's own .exe with the one in `rel`. Returns (ok, sentence).

    WINDOWS WILL NOT LET A RUNNING .EXE BE OVERWRITTEN - AND WILL LET IT BE RENAMED. That single
    fact is the whole method, and it is why this is safe rather than clever:

        download -> <exe>.new        nothing live is touched
        <exe>    -> <exe>.old        allowed while running; this process keeps executing from it
        <exe>.new -> <exe>           the next launch is the new build
        <exe>.old                    deleted by sweep_old_exe() on that next start

    If the second rename fails the first is undone, so the worst outcome is the build that was
    already running, still running, under its own name.

    THIS IS WHY IT EXISTS. The panel could update every payload and every homebrew and the one
    thing it could not update was itself: pick_asset() only ever matches .elf, so a PC took the
    update, reported the new version for the console, and went on running the old companion. The
    owner hit that twice and reasonably read it as the update not having worked.
    """
    say = log or (lambda m: None)
    cur = running_exe()
    if not cur:
        return False, "This is not the packaged app, so there is nothing to replace."
    # ONCE PER RELEASE, NOT ONCE PER TILE. Our own entry appears twice in the catalogue - one per
    # console - and taking both, which "Update all" does in one go, called this twice. The second
    # call found the running image already renamed aside by the first and failed trying to move it
    # again, so a PC that had just updated itself perfectly reported "Could not set the running app
    # aside (PermissionError)". Measured on the owner's second PC: the PS5 row said it had updated
    # and the PS4 row, half a second later, said that.
    #
    # The swap is per RELEASE, so remembering the tag is the whole guard. The exe on disk cannot be
    # read back to answer this - it is a PyInstaller archive and its copy of the page is compressed,
    # which is why tools/release.py has to extract the bundle to read a version out of one.
    tag = str((rel or {}).get("tag") or "")
    with _swap_lock:
        if tag and tag in _swapped_to:
            return True, "Updated. Close the app and open it again to use the new version."
    asset = None
    for a in (rel.get("assets") or []):
        if str(a.get("name") or "").lower().endswith(".exe"):
            asset = a
            break
    if not asset:
        return False, "That release has no Windows app in it."

    url = asset.get("url")
    tok = gh_token(cfg)
    if tok and asset.get("api_url"):
        url = asset["api_url"]
    new, old = cur + ".new", cur + ".old"
    hdrs = {"User-Agent": "PKG-MUTANT-SHOP"}
    if tok and url == asset.get("api_url"):
        hdrs["Authorization"] = "Bearer " + tok
        hdrs["Accept"] = "application/octet-stream"
    # THE SAME ROAD AND THE SAME CHECKS AS EVERY OTHER DOWNLOAD - the length, the sha256 the
    # release publishes for the file, and "IS IT A WINDOWS PROGRAM AT ALL?" (.exe must begin MZ).
    # A redirect to an error page is the shape this has to refuse, because the next step renames
    # what came down over the app.
    fok, _got, finfo = fetch_file(url, new, headers=hdrs,
                                  expect_size=int(asset.get("size") or 0),
                                  digest=str(asset.get("digest") or ""),
                                  name=str(asset.get("name") or "app.exe"), stall=120, say=say)
    if not fok:
        try: os.remove(new)
        except OSError: pass
        try: os.remove(new + ".key")
        except OSError: pass
        if finfo.get("code") == "wrong-kind":
            return False, "What came down is not a Windows program, so it was not used."
        return False, finfo.get("sentence") or "The download did not finish."

    try:
        if os.path.exists(old):
            os.remove(old)
    except OSError:
        pass
    try:
        os.replace(cur, old)
    except Exception as e:
        try: os.remove(new)
        except OSError: pass
        return False, "Could not set the running app aside (%s)." % e.__class__.__name__
    try:
        os.replace(new, cur)
    except Exception as e:
        try: os.replace(old, cur)        # put it back exactly as it was
        except OSError: pass
        return False, "Could not put the new app in place (%s)." % e.__class__.__name__
    with _swap_lock:
        if tag:
            _swapped_to.add(tag)
    say("[update] the app on disk is now the new build; the old one is %s" % os.path.basename(old))
    return True, "Updated. Close the app and open it again to use the new version."


# WHAT A CONSOLE IS CALLED IN A FILE NAME. "orbis" is the PS4's own name and "prospero" the PS5's, and
# a project built with the consoles' SDK names often tags its files with those (PS Patch System:
# patch-bundle-loader-orbis.elf, patch-bundle-loader-prospero.elf) - read as neutral, the shorter name
# won and a PS5 was handed the PS4 build (4.0.0, CONTRACT E7.4). The page's phbPickAsset has the same four.
_CONSOLE_WORDS = {"ps4": ("ps4", "orbis"), "ps5": ("ps5", "prospero")}


def _names_console(low, plat):
    """Does this (lower-cased) asset name TAG a console, as opposed to merely containing its letters?

    `ftpsrv-ps4.elf` is the PS4 build of ftpsrv. `ps4mount.elf` is a PS5 payload whose PROJECT is
    called PS4Mount - and the plain substring test that used to be here read it as "the other
    console's build" and refused the only file in the release, for every lane, with no value of
    `asset` or `ext` able to change that. Measured against the real v0.4.1 release: None for the
    PS5 it is written for, and a confident pick for a PS4, which cannot run it.

    So a console's name only counts when it is not the start of a longer word: followed by the end
    of the name, a dot, a dash, an underscore - anything but another letter or digit. Checked
    against every pick the shipped catalogue makes (tools/fixtures/releases.json): none moves.
    The page's phbPickAsset carries the same rule, and tools/test_payloads.py runs both on the
    same releases and requires the same answer. The same holds for the console's other name
    (_CONSOLE_WORDS): "prosperoeden" names an emulator, not a PS5.
    """
    return bool(plat) and any(re.search(re.escape(w) + r"(?![a-z0-9])", low) is not None
                              for w in _CONSOLE_WORDS.get(plat, (plat,)))


def proves_release(asset, item, checksum_only=False):
    """Is the file we hold byte-for-byte the asset of the release we are comparing against?

    THE STRONGEST THING ANY OF THIS KNOWS. Every other answer to "which version is this?" is a
    string somebody wrote: param.sfo's APP_VER, a number in a filename, a tag. This one is the
    bytes. When it is true the held version IS that release, whatever the file says about itself -
    and when it is false nothing is claimed.

    Two proofs, in order of strength:
      * the sha256 the project publishes for that asset, when it publishes one (GitHub's API
        does; its release PAGES do not, which is why the size is still here);
      * the exact byte count, which is what the page lane has for every release.

    It exists because two shapes of lie were being told. A package whose own version cannot be
    compared with its project's tag (RArch ships param.sfo 1.22.2 out of rarch-v1.22.2-15) read as
    permanently out of date against the very release it came from; and a payload with no version
    at all (ftpsrv, nanodns) could not be named. Both are answered by the same fact.

    The page carries this rule too, in phbRowsFor - a console with no PC does its own comparing.

    `checksum_only`: THE SIZE MAY NOT OVERRULE A CONSOLE'S NOTE. A padded package of the same
    length as a newer release (see below) read as that release over the note of the one the
    console really took, so where a note would otherwise answer only the checksum proves anything.
    """
    if not asset or not item:
        return False
    sha = str(item.get("sha256") or "").strip().lower()
    dig = str(asset.get("digest") or "").strip().lower()
    if dig.startswith("sha256:"):
        dig = dig[7:]
    if checksum_only and not (sha and dig):
        return False
    # A PROJECT WHOSE RELEASES SHARE ONE LENGTH IS NEVER PROVEN BY IT (curated `same_size`). The
    # page's size fallback follows the same flag.
    if item.get("same_size") and not (sha and dig):
        return False
    # THE CHECKSUM DECIDES WHENEVER THERE ARE TWO TO COMPARE - in BOTH directions. A size is a
    # weak witness on these consoles: a fake PKG is padded to whole 64 KiB blocks, so consecutive
    # releases are very often byte-for-byte the SAME LENGTH. Measured 2026-10-20: M33 1.02, 1.03
    # and 1.04 are all 112,001,024 bytes, and Resonance v01.39, v01.40 and v01.41 all
    # 55,443,456. Decided by size first, a held 1.02 was "proven" to be 1.04: the update was
    # hidden and the wrong version written into known-versions.json for every later build.
    if sha and dig:
        return sha == dig
    try:
        asz = int(asset.get("size") or 0)
    except (TypeError, ValueError):
        asz = 0
    try:
        isz = int(item.get("size") or -1)
    except (TypeError, ValueError):
        isz = -1
    # ONLY WHEN THERE IS NO CHECKSUM TO ASK, the length - and never for a folder app, whose `size`
    # is the total of an unpacked folder while the asset is the archive it came out of.
    return bool(asz > 0 and asz == isz and str(item.get("shape") or "") != "folder")


# --------------------------------------------------------------------------- #
# firmware: which build fits which console (4.0.2)                              #
# --------------------------------------------------------------------------- #
# ONE RULE, WRITTEN THREE TIMES AND HELD TO ONE TABLE. This block, the page's phbFw* functions (beside
# phbPickAsset) and shared/pms_fw.h (both consoles) answer the same questions the same way, and
# tools/test_fw_rule.py runs every case of tools/fixtures/fw_cases.json through all three.
#
# A FIRMWARE is "MM.mm" ("14.42", "9.00"), or as a number major*100+minor (1442). A console reports it as
# a BCD word, 0x14420001 on 14.42: the high byte is the major, the next the minor, and the low half is
# not always zero - it is never read.
#
# A RANGE is a string of comma-separated spans: "a-b", "-b" (up to b), "a-" (from a), or one firmware
# "a" - "3.00-7.61,10.00-13.60". It may be a dict keyed by console, {"PS5": "...", "PS4": "..."}. A range
# that is ABSENT says nothing: unknown, never "every firmware". One that cannot be read says nothing
# either - a span with no end, an end that is no firmware, a span whose low end is above its high end.
#
# WHERE A BUILD'S RANGE COMES FROM, first answer wins (fw_range_for):
#   1. known-versions.json's record for its sha256, when it carries `fw_range` - the decisive answer
#      for those exact bytes (a range there that cannot be read is "unknown", never a step further);
#   2. the entry's `variants` entry whose `asset_name` is the file's name - Kstuff-NG v1.06 publishes
#      kstuff.elf (13.60 and below) and kstuff-14xx.elf (14.00 to 14.42), one marker and one version;
#   3. (4.0.3) what the build's OWN RELEASE says, `said` - the PS5 range its notes state in a phrasing
#      fw_from_notes reads - never for a system-level entry (fw_layer) nor one with a build per firmware
#      (variants): those stay what a person wrote down. AND ONLY EVER ADDED TO what the entry says of that version
#      (steps 4 and 5, read past fw_upto), never in its place: ftpsrv's maker writes "Support PS5 FW 14.00-14.42"
#      of a release that runs on every firmware from 1.00 (its fw_since says 1.00-14.42), and taken for the build's
#      whole range that line turned the build down on the 13.60 PS5. So the answer is the union of the two; where the
#      entry says nothing, the statement alone - unless every firmware in it is above 13.60, which reads the same
#      whether it means "made for 14.xx alone" or "14.xx added", and so says nothing of the firmware below (fw_said_adds);
#   4. the entry's `fw_since`, {"<version>": range}: the greatest version at or below the copy's;
#   5. the entry's own `fw_range`;
# and nothing else: no answer is unknown. An entry WITH variants and no fw_range of its own says nothing
# about a copy no fact names (no sha256, file name or version it knows) - such a copy may be either
# build, so it is unknown, never "fits" because SOME build fits. Which build a firmware takes is
# fw_variant's question, not this one's.
# (4.0.3) A RANGE IS ABOUT THE RELEASES IT WAS READ FROM: an entry's `fw_upto` is the newest release whose own
# words gave its fw_since / fw_range, and steps 4 and 5 say nothing of a build whose version is newer than
# that - a later release of OmniPad may well run on 14.42, and is "unknown" (shown, offered, pressed as in
# 4.0.1) until something says otherwise. EXCEPT the system layer (fw_layer): its last proven range holds until
# a fact names the new build (a known-versions record, a catalogue update). A version that cannot be compared
# with fw_upto, or none, keeps the range: the cap only ever lifts a range off a build provably newer.

_FW_WS = " \t\r\n"
_FW_END_RE = re.compile(r"([0-9]{1,2})\.([0-9]{2})\Z")
_FW_TEXT_RE = re.compile(r"([0-9]{1,2})\.([0-9]{2})(?:\.[0-9]+)?\Z")
_FW_HEX_RE = re.compile(r"0[xX]([0-9a-fA-F]{1,8})\Z")


def fw_parse(x):
    """A firmware as major*100+minor (1442), or None: "14.42", "14.42.01" (the third part is not read),
    the console's BCD word 0x14420001 (an int) or its text "0x14420001". Nothing else - not "1442",
    not 14.42 as a float, not a major of 0. Surrounding spaces, tabs and line ends are ignored."""
    if isinstance(x, bool):
        return None
    if isinstance(x, int):
        if x < 0 or x > 0xFFFFFFFF:
            return None
        hi, lo = (x >> 24) & 0xFF, (x >> 16) & 0xFF
        if (hi >> 4) > 9 or (hi & 0xF) > 9 or (lo >> 4) > 9 or (lo & 0xF) > 9:
            return None
        major, minor = (hi >> 4) * 10 + (hi & 0xF), (lo >> 4) * 10 + (lo & 0xF)
        return major * 100 + minor if major >= 1 else None
    if not isinstance(x, str):
        return None
    s = x.strip(_FW_WS)
    m = _FW_HEX_RE.match(s)
    if m:
        return fw_parse(int(m.group(1), 16))
    m = _FW_TEXT_RE.match(s)
    if not m or int(m.group(1)) < 1:
        return None
    return int(m.group(1)) * 100 + int(m.group(2))


def fw_num(x):
    """A firmware given to a rule: the number itself (100..9999), or anything fw_parse reads."""
    if isinstance(x, int) and not isinstance(x, bool) and 100 <= x <= 9999:
        return x
    return fw_parse(x)


def fw_str(n):
    """"14.42" for 1442 (or for anything fw_parse reads), "" for what is no firmware."""
    v = fw_num(n)
    return "%d.%02d" % (v // 100, v % 100) if v is not None else ""


def _fw_end(s):
    m = _FW_END_RE.match(s)
    if not m or int(m.group(1)) < 1:
        return None
    return int(m.group(1)) * 100 + int(m.group(2))


def _fw_spans(rng):
    """[(low, high)] of a range string, or None when it is no range (absent, empty, unreadable)."""
    if not isinstance(rng, str):
        return None
    s = rng.strip(_FW_WS)
    if not s:
        return None
    out = []
    for part in s.split(","):
        part = part.strip(_FW_WS)
        if not part:
            return None
        if "-" in part:
            a, _sep, b = part.partition("-")
            if "-" in b:
                return None
            a, b = a.strip(_FW_WS), b.strip(_FW_WS)
            if not a and not b:
                return None
            lo = _fw_end(a) if a else 0
            hi = _fw_end(b) if b else 9999
        else:
            lo = hi = _fw_end(part)
        if lo is None or hi is None or lo > hi:
            return None
        out.append((lo, hi))
    return out


def fw_range_ok(rng):
    """Is this a range a catalogue may carry: a readable range string, or a dict of PS4/PS5 to one?"""
    if isinstance(rng, dict):
        return bool(rng) and all(k in PLATFORMS and _fw_spans(v) is not None for k, v in rng.items())
    return _fw_spans(rng) is not None


def fw_in(rng, fw):
    """True when the firmware is in the range, False when it is not, None when either is unknown: the
    range is absent, empty, unreadable or a dict (fw_range_for picks the console's own), or the
    firmware is not one."""
    spans, n = _fw_spans(rng), fw_num(fw)
    if spans is None or n is None:
        return None
    return any(lo <= n <= hi for lo, hi in spans)


def _fw_pick(v, plat):
    """The range a value gives one console: a dict by PS4/PS5, or one string for every console."""
    if isinstance(v, dict):
        x = v.get(str(plat or "").strip(_FW_WS).upper())
        return x if isinstance(x, str) else None
    return v if isinstance(v, str) else None


def _fw_variants(item):
    v = (item or {}).get("variants") if isinstance(item, dict) else None
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def _fw_asset_is(pattern, name):
    """Does a variant's asset_name name this file: the exact name (case aside), or "/regex/" found in it."""
    p, n = str(pattern or ""), str(name or "")
    if not p or not n:
        return False
    if len(p) > 2 and p.startswith("/") and p.endswith("/"):
        try:
            return re.search(p[1:-1], n, re.I) is not None
        except re.error:
            return False
    return p.lower() == n.lower()


def _fw_variant_of(vs, name):
    """The first variant whose asset_name names this file, or None."""
    return next((v for v in vs if _fw_asset_is(v.get("asset_name"), name)), None)


def _fw_at_or_below(k, ver):
    """Is fw_since's version `k` at or below the copy's `ver`, by rule V (version_cmp)? Where rule V calls two
    versions the same, their letters have to be the same too: "0.4a" is no "0.4" - nanoDNS published both, one
    made for 14.42 and one that stops at 13.60 - and "1.7beta13" (14.23) no "1.7beta13b" (14.42)."""
    c = version_cmp(k, ver)
    return c == -1 or (c == 0 and re.sub(r"[^a-z]", "", version_parts(k)[3]) ==
                       re.sub(r"[^a-z]", "", version_parts(ver)[3]))


def fw_upto_passed(item, version):
    """(4.0.3) Is this build NEWER than the release the entry's range was read from (`fw_upto`)? False when the
    entry names none, the build's version is not known, or the two cannot be compared (rule V, version_cmp):
    the range then holds, as in 4.0.2."""
    up = (item or {}).get("fw_upto") if isinstance(item, dict) else None
    ver = str(version or "").strip(_FW_WS)
    if not isinstance(up, str) or not up.strip(_FW_WS) or not ver:
        return False
    return version_cmp(ver, up.strip(_FW_WS)) == 1


def _fw_entry_range(it, plat, ver):
    """What the ENTRY says of a build of version `ver` on `plat` - fw_range_for's own steps 4 and 5 (fw_since's greatest
    version at or below it, else the entry's fw_range), asked past fw_upto and of no bytes or file name - or None."""
    return fw_range_for(dict(it, fw_upto=None), plat, version=ver or None, kv={})


def _fw_span_text(lo, hi):
    """One span as a range reads it: "1.00-14.42", "-13.60" (from the first firmware there is), "14.00-" (no end), "13.60"
    - and every firmware as "1.00-" (a range has no word for both ends open; nothing is below 1.00)."""
    if lo <= 0 and hi >= 9999:
        return "1.00-"
    if lo <= 0:
        return "-" + fw_str(hi)
    if hi >= 9999:
        return fw_str(lo) + "-"
    return fw_str(lo) if lo == hi else "%s-%s" % (fw_str(lo), fw_str(hi))


def fw_said_adds(said, own):
    """(4.0.3) WHAT A BUILD'S OWN RELEASE STATES (`said`, a readable range) ADDED TO WHAT ITS ENTRY SAYS OF IT (`own`, None
    where the entry names nothing): every firmware of either - spans that overlap or touch made one ("1.00-14.42" with
    "14.00-14.50" is "1.00-14.50"; OmniPad's "7.00-13.60" with "14.00-14.42" is "7.00-13.60,14.00-14.42") - and the range
    given as it was written where the other adds nothing to it. Never less than the entry says. Where the entry names
    nothing, the statement as it is - unless every firmware in it is above 13.60 (FW_401): None then, as for a statement
    that cannot be read. The page's phbFwRangeFor holds the same rule."""
    ss = _fw_spans(said) if isinstance(said, str) else None
    if ss is None:
        return None
    os_ = _fw_spans(own) if isinstance(own, str) else None
    if os_ is None:
        return said if any(lo <= FW_401 for lo, _hi in ss) else None
    both = _fw_merge(os_ + ss)
    if both == _fw_merge(os_):
        return own                               # (the release adds nothing to the entry's range)
    if both == _fw_merge(ss):
        return said                              # (...or the entry adds nothing to the release's)
    return ",".join(_fw_span_text(lo, hi) for lo, hi in both)


def _fw_merge(spans):
    """Spans in order, those that overlap or touch made one (fw_said_adds): [(100, 1442), (1400, 1450)] is [(100, 1450)]."""
    out = []
    for lo, hi in sorted(spans):
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def fw_range_for(item, platform, version=None, sha=None, asset=None, kv=None, stated=None):
    """The firmware range of one build of `item` on `platform` ("PS4"/"PS5"), or None when nothing says.

    `sha` is the build's sha256, `asset` the name its project published it under (or the file's own),
    `version` its version, `kv` the table of proven versions (known_versions() when None), `stated` the range the
    build's own release states (its `fw_said`, fw_from_notes: a PS5 range, or {console: range}) - handed in only
    with the version of that very release. The order of the answers is the block's comment above."""
    it = item if isinstance(item, dict) else {}
    plat = str(platform or it.get("platform") or "").strip(_FW_WS).upper()
    s = str(sha or "").strip(_FW_WS).lower()
    a = str(asset or "").strip(_FW_WS)
    ver = str(version or "").strip(_FW_WS)

    def said(r):
        return r if _fw_spans(r) is not None else None
    if s:
        table = known_versions() if kv is None else kv
        rec = table.get(s) if isinstance(table, dict) else None
        if isinstance(rec, dict) and rec.get("fw_range") is not None:
            return said(_fw_pick(rec["fw_range"], plat))
    vs = _fw_variants(it)
    if vs and a:
        v = _fw_variant_of(vs, a)
        if v is not None:
            return said(_fw_pick(v.get("fw_range"), plat))
    layer = it.get("fw_layer") is True
    # (4.0.3) WHAT THE BUILD'S OWN RELEASE SAYS - a PS5 range alone, never of the system layer or a build per firmware - ADDED
    # TO what the entry says of that version, never in its place (fw_said_adds)
    if stated and not layer and not vs:
        r = (stated if plat == "PS5" else None) if isinstance(stated, str) else (
            _fw_pick(stated, plat) if isinstance(stated, dict) else None)
        r = fw_said_adds(r, _fw_entry_range(it, plat, ver)) if r is not None else None
        if r is not None:
            return r
    # (4.0.3) ...AND THE ENTRY'S OWN RANGES ONLY UP TO THE RELEASE THEY WERE READ FROM (fw_upto) - the system layer aside
    if not layer and fw_upto_passed(it, ver):
        return None
    since = it.get("fw_since")
    if ver and isinstance(since, dict):
        best = None
        for k in since:
            if _fw_at_or_below(k, ver) and (best is None or version_cmp(k, best) == 1):
                best = k
        if best is not None:
            return said(_fw_pick(since[best], plat))
    own = _fw_pick(it.get("fw_range"), plat)
    if own is not None:
        return said(own)
    return None


def fw_variant(item, fw, platform=None):
    """Which of an entry's `variants` is the build for this firmware: the variant (the default one when
    it fits, else the first that does), None when none is made for it - and None for an entry with no
    variants - or "unknown" when the entry has variants and the firmware is not known.

    `platform` is the console's; none given is the item's own, and the PS5 when the item names none -
    as fw_range_for, pick_asset and the page's phbFwVariant read it (a PS4 entry's {"PS4": ...} ranges
    are never read as a PS5's because nobody said which console)."""
    vs = _fw_variants(item)
    if not vs:
        return None
    n = fw_num(fw)
    if n is None:
        return "unknown"
    plat = str(platform or (item or {}).get("platform") or "PS5").strip(_FW_WS).upper()
    fits = [v for v in vs if fw_in(_fw_pick(v.get("fw_range"), plat), n) is True]
    if not fits:
        return None
    return next((v for v in fits if v.get("default") is True), fits[0])


def fw_verdict(item, fw, platform, version=None, sha=None, asset=None, kv=None):
    """"fits", "other" or "unknown": is this build of `item` (sha256, file name, version - or none of them:
    the entry's own fw_range) made for this console's firmware? Unknown when the firmware is not known or
    nothing gives the build a range - an entry with variants that no fact narrows to one included (ask
    fw_variant which build a firmware takes)."""
    n = fw_num(fw)
    if n is None:
        return "unknown"
    ok = fw_in(fw_range_for(item, platform, version, sha, asset, kv), n)
    return "fits" if ok is True else ("other" if ok is False else "unknown")


# --------------------------------------------------------------------------- #
# WHAT A RELEASE'S OWN NOTES SAY OF FIRMWARE (4.0.3)                          #
# --------------------------------------------------------------------------- #
# The projects say it, release by release, in a handful of set phrases - "Supports Firmware 1.00-14.42" (ftpsrv,
# 1.16.2-ng), "Support PS5 FW 14.00-14.42", "FW PS5 1.00-14.42, PS4 1.00-14.04" (nanoDNS 0.4a), "Support for firmware up
# to 14.42" (Kraken Mount 0.6.2), "Support up to FW 14.42" (ShadowMountPlus), a table row "Firmware | PS5 4.03 - 13.60"
# (OnionHEN) - and an entry's curated range was the only way this app learned any of it, a release after the fact.
# fw_from_notes reads ONLY those phrasings, and gives up on anything less than plain:
#   * one PS5 range at most - two different ones (a changelog of several releases, a build per firmware listed in one
#     release) say nothing;
#   * never out of a sentence with a negation or a doubt in it ("not", "no", "doesn't", "won't", "unsupported", "yet",
#     "except", "experimental", "crash", "coming soon" ...) - "No support for firmware up to 14.42 yet" is no range;
#   * a range only the PS4 is given ("FW PS4 1.00-14.04", "Firmware up to 12.02 (PS4)") is not the PS5's;
#   * A LIST IS READ WHOLE: "Supports Firmware 1.00-13.60, 14.00-14.42" is both spans - its first alone was a range that
#     left 14.42 out of a build its maker says runs there;
#   * a test report is no limit: "Tested on firmware up to 13.60", "Confirmed working on firmware up to 13.60" (a word of
#     testing beside "up to", or beside a console's list) state nothing;
#   * and NOTHING THE NOTES NAME FALLS OUTSIDE IT: a firmware they name anywhere else - "Supports firmware 1.00-13.60. Also
#     works on 14.00-14.42" - that the range leaves out, a PS4's aside, means they state no range this reader can trust.
# What it gives is a release's `fw_said`, read by fw_range_for (step 3) for that release's own build - never for the
# system layer or a build per firmware, never by Update all or any automatic lane (the Updates drawer's fw-now rows are
# a person's press) - and only ever ADDED TO what the entry says of that build (fw_said_adds). tools/test_fw_rule.py holds
# it to tools/fixtures/fw_cases.json's "notes" section, both ways.
_FWN_TOK = r"(?<![\w.])([0-9]{1,2}\.[0-9]{2})(?![\w.]*[0-9])"
_FWN_RANGE = _FWN_TOK + r"\s*(?:-|\u2010|\u2011|\u2012|\u2013|\u2014|~|\bto\b)\s*" + _FWN_TOK
_FWN_KEY = r"(?:fw|firmwares?)"
_FWN_CON = r"(?:(ps5|ps4)\s*:?\s*)?"
_FWN_PHRASES = (
    # "Supports Firmware 1.00-14.42", "Support PS5 FW 14.00-14.42", "Supports FW: 14.00 - 14.42"
    ("range", re.compile(r"\bsupports?\s+" + _FWN_CON + _FWN_KEY + r"\b\s*:?\s*" + _FWN_RANGE)),
    # "firmware up to 14.42", "Support for firmware up to 14.42", "Supports PS5 firmware up to 14.42"
    ("upto", re.compile(r"(?:\b(ps5|ps4)\s+)?\b" + _FWN_KEY + r"\b\s+up\s+to\s+(?:(ps5|ps4)\s+)?(?:fw\s+)?" + _FWN_TOK)),
    # "Support up to FW 14.42"
    ("upto", re.compile(r"\bsupports?\s+up\s+to\s+" + _FWN_CON + _FWN_KEY + r"\b\s*:?\s*" + _FWN_TOK)),
)
# ...and how a range goes on: ", 14.00-14.42", " and 14.00-14.42", " / 14.50" - one console's still, unless it names another
_FWN_SEP = r"\s*(?:,|/|&|\+|\band\b|\bor\b)\s*"
_FWN_MORE = re.compile(_FWN_SEP + r"(?:(ps5|ps4)\b\s*:?\s*)?(?:" + _FWN_RANGE + r"|" + _FWN_TOK + r")")
# "FW PS5 1.00-14.42, PS4 1.00-14.04", "Firmware | PS5 4.03 - 13.60", "Firmware: PS4 9.00-12.02 / PS5 1.00-14.42",
# "FW PS5 1.00-13.60, 14.00-14.42" (a span with no console after one is that console's)
_FWN_LIST = re.compile(r"\b" + _FWN_KEY + r"\b(?:\s*[:|])*\s*(?=(?:ps5|ps4)\b)")
_FWN_ELEM = re.compile(r"(?:\s*(?:[,/&|+]|\band\b))*\s*(?:(ps5|ps4)\b\s*[:|]?\s*)?" + _FWN_RANGE)
# WHAT IS SAID OF A PS4 - "PS4 1.00-14.04", "PS4 - 14.04", "PS4: 9.00-12.02", "PS4 firmware up to 12.02", "12.02 (PS4)",
# "5.05-12.02 for PS4": its firmwares are the PS4's, never the PS5's, and never stand against the PS5's range
_FWN_ANY = r"(?:" + _FWN_RANGE + r"|" + _FWN_TOK + r")"
_FWN_PS4 = re.compile(r"\bps4\b\s*(?:[:|\-\u2013]\s*)?(?:" + _FWN_KEY + r"\b\s*:?\s*)?(?:up\s+to\s+)?" + _FWN_ANY +
                      r"(?:" + _FWN_SEP + _FWN_ANY + r")*"
                      r"|" + _FWN_ANY + r"\s*(?:\(\s*(?:on\s+|for\s+)?(?:the\s+)?ps4\s*\)|(?:on|for)\s+(?:the\s+)?ps4\b)")
_FWN_PS4_AFTER = re.compile(r"\s*(?:\(\s*(?:on\s+|for\s+)?(?:the\s+)?ps4\s*\)|(?:on|for)\s+(?:the\s+)?ps4\b)")
# A WORD OF TESTING beside "up to" or a console's list: a report of where it was tried, not where it stops
_FWN_TESTED = re.compile(r"\b(?:test|tests|tested|testing|tester|testers|confirm|confirmed|confirms|verify|verified|"
                         r"verifies|working|works|worked|reported|reports)\b")
# A SENTENCE WITH ANY OF THESE IN IT STATES NO RANGE: a negation, a doubt, a promise, a fault, a removal.
_FWN_DOUBT = re.compile(
    r"\b(?:not|no|nor|non|never|none|cannot|cant|doesnt|dont|isnt|arent|wont|didnt|wasnt|unsupported|unsupport|"
    r"yet|without|except|excluding|exclude|untested|experimental|partial|partially|broken|breaks|fail|fails|failed|"
    r"failing|crash|crashes|crashed|crashing|issue|issues|bug|bugs|unstable|soon|planned|coming|wip|todo|removed|"
    r"remove|dropped|drop|maybe|might|probably|hopefully|should|unknown|unofficial)\b|n't\b|n\u2019t\b")


def release_notes_text(raw, html_=False, limit=None):
    """A release's notes as plain lines of text (4.0.3): the API's markdown as it is, or - `html_` - the release's block
    of github.com's page with its tags taken out (a table's cells kept apart by " | ", a line per paragraph, row and list
    item), spaces folded and empty lines dropped; cut to `limit` characters when one is given."""
    import html as _html
    s = str(raw or "")
    if html_:
        s = re.sub(r"(?is)<(script|style)\b.*?</\1\s*>", " ", s)
        s = re.sub(r"(?i)<\s*(?:br|hr|/?p|/?div|/?li|/?h[1-6]|/?tr|/?ul|/?ol|/?table|/?pre|/?blockquote)\b[^>]*>", "\n", s)
        s = re.sub(r"(?i)<\s*/?\s*(?:td|th)\b[^>]*>", " | ", s)
        s = re.sub(r"<[^>]*>", " ", s)
        s = _html.unescape(s)
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[ \t\u00a0\u2007\u202f]+", " ", ln).strip() for ln in s.split("\n")]
    s = "\n".join(ln for ln in lines if ln)
    return s[:int(limit)] if limit else s


def _fwn_norm(lo, hi):
    """A range out of two firmware words ("" for none, the low end open), "" when it is none (low above high)."""
    a, b = (fw_parse(lo) if lo else 0), fw_parse(hi)
    if a is None or b is None or a > b:
        return ""
    return ("%s-%s" % (fw_str(a), fw_str(b))) if a else "-%s" % fw_str(b)


def _fwn_more(low, at):
    """The spans a range read up to `at` goes on with - ", 14.00-14.42", " and 14.50" - until one names the PS4 (the rest is
    the PS4's): each as _fwn_norm gives it, "" for one that cannot be."""
    out = []
    while True:
        m = _FWN_MORE.match(low, at)
        if not m or m.group(1) == "ps4":
            return out
        out.append(_fwn_norm(m.group(2), m.group(3)) if m.group(2) else _fwn_norm(m.group(4), m.group(4)))
        at = m.end()


def _fwn_join(parts):
    """One range out of the ranges a list states ("1.00-13.60" and "14.00-14.42" are "1.00-13.60,14.00-14.42"; spans that
    overlap or touch made one), "" when any of them is none."""
    spans = []
    for p in parts:
        sp = _fw_spans(p) if p else None
        if not sp:
            return ""
        spans += sp
    return ",".join(_fw_span_text(lo, hi) for lo, hi in _fw_merge(spans)) if spans else ""


def fw_from_notes(text):
    """THE ONE PS5 FIRMWARE RANGE A RELEASE'S NOTES STATE, in one of the phrasings above ("1.00-14.42", "-14.42", a list
    "1.00-13.60,14.00-14.42"), or "" when they state none, more than one, only in a sentence that doubts it or a report of
    a test, or name a firmware it leaves out. `text` is release_notes_text()'s (or the raw markdown - its marks are read
    past)."""
    s = str(text or "")
    if not s:
        return ""
    s = s.replace("\u2019", "'")
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)           # a link is its words
    s = re.sub(r"[*_`#>]+", " ", s)                           # markdown's emphasis, code, headings and quotes
    found, named = [], []
    for line in s.split("\n"):
        for sent in re.split(r"(?<=[.!?;])\s+(?=\S)", line):
            low = sent.lower()
            # EVERY FIRMWARE THE SENTENCE NAMES, what it says of a PS4 aside - whatever else it says (below)
            ps4 = [m.span() for m in _FWN_PS4.finditer(low)]
            for t in re.finditer(_FWN_TOK, low):
                n = fw_parse(t.group(1))
                if n is not None and not any(a <= t.start() < b for a, b in ps4):
                    named.append(n)
            if "firm" not in low and "fw" not in low:
                continue
            if _FWN_DOUBT.search(low.replace("'", "")) or re.search(r"n't\b", low):
                continue
            tested = _FWN_TESTED.search(low) is not None
            for kind, rx in _FWN_PHRASES:
                for m in rx.finditer(low):
                    cons = [g for g in m.groups() if g in ("ps4", "ps5")]
                    if "ps4" in cons:
                        continue
                    if _FWN_PS4_AFTER.match(low, m.end()):
                        continue                         # ("Firmware up to 12.02 (PS4)": the PS4's)
                    if kind == "upto" and tested:
                        continue                         # ("Tested on firmware up to 13.60": where it was tried)
                    toks = [g for g in m.groups() if g and g not in ("ps4", "ps5")]
                    r = _fwn_norm(toks[0], toks[1]) if kind == "range" and len(toks) == 2 else (
                        _fwn_norm("", toks[-1]) if kind == "upto" and toks else "")
                    if r and kind == "range":
                        r = _fwn_join([r] + _fwn_more(low, m.end()))     # (...and the spans the list goes on with)
                    if r:
                        found.append(r)
            for m in _FWN_LIST.finditer(low):
                if tested:
                    continue
                parts, con, at = [], None, m.end()
                while True:
                    e = _FWN_ELEM.match(low, at)
                    if not e or not (e.group(1) or con):
                        break
                    con, at = e.group(1) or con, e.end()
                    if con == "ps5":
                        parts.append(_fwn_norm(e.group(2), e.group(3)))
                r = _fwn_join(parts)
                if r:
                    found.append(r)
    # NOTHING NAMED ELSEWHERE FALLS OUTSIDE IT: "Supports firmware 1.00-13.60. Also works on 14.00-14.42" states no range
    if found and any(not any(fw_in(r, n) for r in found) for n in named):
        return ""
    # ONE RANGE: the same firmwares said twice ("1.00-14.42" and "up to 14.42" - nothing is below 1.00) are one
    spans = set(tuple((max(lo, 100), hi) for lo, hi in (_fw_spans(r) or [])) for r in found)
    return found[0] if len(spans) == 1 else ""


def release_fw_said(rel):
    """The PS5 range a release read here says of its own build (its `fw_said`), or "" (4.0.3). A release from before 4.0.3's
    cache that kept its `notes` is read again; one that kept none says nothing."""
    if not isinstance(rel, dict) or rel.get("error"):
        return ""
    v = rel.get("fw_said")
    if isinstance(v, str):
        return v if _fw_spans(v) is not None else ""
    return fw_from_notes(rel.get("notes")) if isinstance(rel.get("notes"), str) else ""


def release_said_for(rel, item, platform):
    """What fw_range_for's step 3 is handed for the build of `rel` an `item` takes on `platform`: the release's fw_said
    (release_fw_said) - "" for the system layer, a build per firmware, a console that is no PS5, a file somebody dropped
    (whose release is this PC's own reading of its bytes, `local`) and our own or a carried build (`carried`). A release
    walked back to carries its own words or none (walk_back).
    PAYLOADS ONLY: an ELF built for a console's kernel stops at the firmware its SDK knew, which is what a payload's
    notes are about; a homebrew package runs on what the jailbreak of the day reaches, and "supports 1.00-13.60" in an
    app's notes is usually the newest jailbreak there was - read as a limit it would hide apps that work on 14.xx."""
    it = item if isinstance(item, dict) else {}
    if (not isinstance(rel, dict) or rel.get("local") or rel.get("carried") or it.get("fw_layer") is True
            or _fw_variants(it) or it.get("ours") or str(it.get("kind") or "payload") != "payload"
            or str(platform or it.get("platform") or "").strip().upper() != "PS5"):
        return ""
    return release_fw_said(rel)


def _same_build(rel, item, want_ext, other):
    """The release's own file of the BUILD this PC holds, or None (4.0.0). A project may publish several
    builds that all carry its marker - ps5-mvfg's auto-baseps5.elf is for the standard PS5 and the
    entry's auto-mvfg120.elf for the Pro - and an Update that took the entry's put the other console
    model's build over the one its user chose. So a held file that its marker names is replaced by
    the file of its own name, version aside - the name the project published these bytes under, when
    known-versions has them; the entry's `asset` is for a first download and for a copy under a name
    its project never used.

    ONLY AMONG THIS CONSOLE'S FILES. nanoDNS publishes nanodns-ps4.elf and nanodns.elf, and the second is the
    PS5's: where a file of the release that fits the entry tags this console, one that tags none is the
    other's, whatever the held copy is called (pick_asset's own rule)."""
    if item.get("offer") or item.get("identified_by") != "content" or not item.get("marker"):
        return None
    held, rec = str(item.get("file") or "").lower(), known_versions().get(str(item.get("sha256") or "")) or {}
    if rec.get("asset") and _s(rec.get("from")).strip().lower() == _s(item.get("repo")).strip().lower():
        held = str(rec["asset"]).lower()
    plat, needle = "ps5" if other == "ps4" else "ps4", str(item.get("asset") or "").lower()
    pool = [(str(a.get("name") or "").lower(), a) for a in (rel.get("assets") or [])]
    pool = [(low, a) for low, a in pool if low.endswith(want_ext) and not _names_console(low, other)]
    if any(needle in low and _names_console(low, plat) for low, _a in pool):
        pool = [(low, a) for low, a in pool if _names_console(low, plat)]
    pool = [a for _low, a in pool]
    hit = [a for a in pool if str(a.get("name") or "").lower() == held]
    if not hit and held.endswith(want_ext):
        hit = [a for a in pool if _build_stem(a.get("name")) == _build_stem(held)]
    return hit[0] if len(hit) == 1 else None


def pick_asset(rel, item, fw=None, platform=None, variant=None):
    """The one file in a release that would replace THIS item, or None.

    A release usually carries several things - the WebKit autoloader ships an installer ELF, a
    Python host and a Windows exe - and only one of them is the payload we hold. The curated
    `asset` substring narrows it, and the extension decides the rest: a payload is an .elf and a
    homebrew is a .pkg, so a release of host tools is correctly "no update for this".

    A BUILD FOR EACH FIRMWARE (4.0.2). An entry with `variants` - Kstuff-NG v1.06 publishes kstuff.elf
    for 13.60 and below and kstuff-14xx.elf for 14.00 to 14.42, one marker and one version, and
    neither checks the firmware it is on - is picked by the console's firmware `fw` (as fw_num reads
    it; `platform` is the console's, the item's own by default): only the file of the variant made for
    it (fw_variant), and None when there is none. `variant` - one of the entry's variants, or its
    asset_name - picks that variant's file whatever the firmware. With no firmware and no variant it is
    the pick of 4.0.1 exactly, the drop, the held build and the shortest name included: the entry's
    "default" variant is the file that pick takes (tools/gen_payload_catalog.py refuses one that is
    not), and the page's phbPickAsset is the same rule (tools/test_fw_rule.py).
    """
    # THE ITEM MAY SAY. A homebrew is a .pkg and a payload is a .elf often enough to be a good
    # default, but it is only a default: several of the emulators ship a .zip that is unpacked on
    # the console, and with the default alone pick_asset returned None for every one of them -
    # which the panel reports, correctly but uselessly, as "no file that could replace this one".
    want_ext = str(item.get("ext") or "").lower() or (
        ".pkg" if item.get("kind") == "homebrew" else ".elf")
    needle = str(item.get("asset") or "").lower()
    # THE VARIANT FIRST (4.0.2): the one asked for, else the one made for this firmware - None when the entry has
    # none for it. A firmware nobody knows picks as 4.0.1 did.
    vs, var = _fw_variants(item), None
    if vs and variant is not None:
        want = variant.get("asset_name") if isinstance(variant, dict) else variant
        var = next((v for v in vs if v is variant or _fw_asset_is(v.get("asset_name"), want)), None)
        if var is None:
            return None
    elif vs and fw_num(fw) is not None:
        var = fw_variant(item, fw, platform or item.get("platform") or "PS5")
        if not isinstance(var, dict):
            return None
    # A FILE SOMEBODY PUT INTO THE UPDATES FOLDER IS THE ITEM'S BY WHAT IS IN IT (updates.py), whatever it is called.
    # (Of an entry with variants, for a known firmware, only when it is that variant's file: below, by its name.)
    drop = next((a for a in (rel.get("assets") or []) if a.get("drop")), None)
    if drop is not None and not item.get("_extra") and var is None:
        return drop
    plat = str(item.get("platform") or "").lower()          # "ps4" / "ps5"
    other = "ps4" if plat == "ps5" else "ps5"
    same = _same_build(rel, item, want_ext, other) if var is None else None
    if same is not None:
        return same
    def _cands(pool):
        got = []
        for a in (pool or []):
            name = str(a.get("name") or "")
            low = name.lower()
            if not low.endswith(want_ext):
                continue
            if var is not None:
                if not _fw_asset_is(var.get("asset_name"), name):
                    continue
            elif needle and needle not in low:
                continue
            got.append((low, a))
        return got

    cands = _cands(rel.get("assets"))
    # NOTHING ATTACHED? THEN WHAT THE NOTES LINK TO, IN THE SAME REPOSITORY. See linked_assets():
    # a project that keeps its builds on a branch still publishes them, it just does not attach
    # them. An attachment always wins when there is one.
    if not cands:
        cands = _cands(rel.get("linked"))
    if not cands:
        return None
    # THE PLATFORM IS PART OF THE MATCH, and leaving it out was a real bug: ftpsrv publishes
    # ftpsrv-ps4.elf and ftpsrv-ps5.elf in one release, and picking "the shortest name that ends
    # .elf" offered the PS4 build as the PS5's update. An asset naming the OTHER console is never
    # a candidate; one naming this console wins; anything neutral is the fallback.
    named = [a for low, a in cands if _names_console(low, plat)]
    if named:
        return min(named, key=lambda a: len(str(a.get("name") or "")))
    neutral = [a for low, a in cands if not _names_console(low, other)]
    if not neutral:
        return None
    return min(neutral, key=lambda a: len(str(a.get("name") or "")))


class DownloadCancelled(Exception):
    """The owner stopped a download. What came down is kept so the next press can carry on."""


# The first bytes a file of each kind has to begin with. A host that answers 200 with an error
# page instead of the file - measured: a project's own page sends {"error":"Package not found."}
# with status 200 for a title it does not hold - is refused here rather than saved as a package.
FILE_MAGIC = {
    # \x7fLIH is a PS5 update package (CONTRACT A10) - companion/pkg_meta.py reads all three.
    ".pkg": (b"\x7fCNT", b"\x7fFIH", b"\x7fLIH"),
    ".elf": (b"\x7fELF",),
    ".zip": (b"PK\x03\x04",),
    ".exe": (b"MZ",),
}
# ...AND WHAT A FILE OF A KIND WITH NO MAGIC OF ITS OWN NEVER BEGINS WITH (4.0.0, CONTRACT E5). A raw PS4
# payload is bare code, so nothing can say it is one; an error page or an error document sent in its
# place begins with one of these two.
FILE_NOT_MAGIC = {".bin": (b"<", b"{")}


def _magic_ok(path, name):
    ext = os.path.splitext(str(name or ""))[1].lower()
    want, never = FILE_MAGIC.get(ext), FILE_NOT_MAGIC.get(ext)
    if not want and not never:
        return True
    if ext == ".elf":
        # FOUR BYTES DO NOT MAKE A PAYLOAD (4.0.0, CONTRACT B4): a plugin and a program for another machine
        # begin with them too.
        try:
            return not elf_fault(path)
        except OSError:
            return False
    try:
        with io.open(path, "rb") as f:
            head = f.read(8)
    except OSError:
        return False
    if never:
        return bool(head) and not any(head.startswith(w) for w in never)
    return any(head.startswith(w) for w in want)


def _marker_in(path, mark):
    """Is `mark` anywhere in the file? Read in pieces - our own PS5 ELF is 47 MB."""
    needle = mark.encode("utf-8", "replace")
    if not needle:
        return True
    keep = b""
    try:
        with io.open(path, "rb") as f:
            while True:
                chunk = f.read(1 << 20)
                if not chunk:
                    return False
                if needle in keep + chunk:
                    return True
                keep = chunk[-(len(needle) - 1):] if len(needle) > 1 else b""
    except OSError:
        return False


def fetch_file(url, part, headers=None, expect_size=0, digest="", name="", progress=None,
               cancel=None, stall=60, say=None):
    """Bring `url` down into the working file `part`. Returns (ok, bytes, info).

    info is {"code", "host", "detail", "sentence", "lane", "keep"}: `code` is netlane's word for
    what went wrong ("" on success), `sentence` is the English for the owner, and `keep` says
    whether what is in `part` is worth leaving there for the next press to continue.

    WHAT IS CHECKED, IN ORDER, BEFORE THE CALLER IS TOLD IT WORKED:
      the length    against the release's own byte count when it states one, and always against
                    the Content-Length of the transfer itself (a cut-off body used to be saved as
                    the whole file - a read that ends early returns b"", it does not raise);
      the digest    the sha256 the project published for that file, when it published one;
      the kind      the first bytes a file of that type must begin with.

    A DOWNLOAD THAT STOPPED IS CONTINUED, NOT RESTARTED - but only under the same key (the
    digest, else the address, which names the release). Half of yesterday's file and half of
    today's is the right length and is not a file, and several projects publish every release
    under one name.
    """
    log = say or (lambda m: None)
    host = netlane.host_of(url)
    info = {"code": "", "host": host, "detail": "", "sentence": "", "lane": "", "keep": False}

    def tick(done, total):
        if cancel and cancel():
            raise DownloadCancelled()
        if progress:
            try:
                progress(done, total or expect_size or 0)
            except DownloadCancelled:
                raise
            except Exception:
                pass

    key = str(digest or "") or str(url)
    got = 0
    # (4.0.4) THE sha256 OF THE BYTES AS THEY WERE WRITTEN, when the lane worked it out on the way in: the digest check
    # below then reads nothing again - it used to read the whole file a second time, and the user watched a finished
    # bar while it did (0.27 s for a 321 MB archive on a processor with SHA instructions, three times that without).
    streamed = ""
    # (A PART AN EARLIER PRESS LEFT - only one netlane carries on: its .key reads this key. One under another key is
    # thrown away first, and every byte the part then holds came in this press.)
    before = 0
    try:
        with io.open(part + ".key", "r", encoding="utf-8") as f:
            if f.read(4096) == key and os.path.isfile(part):
                before = os.path.getsize(part)
    except (OSError, UnicodeError):
        pass
    try:
        if str(url).startswith("https://"):
            res = netlane.download(url, part, progress_cb=tick, headers=headers, timeout=stall,
                                   expect_size=int(expect_size or 0), resume_key=key)
            got = int(res.get("bytes") or 0)
            info["lane"] = res.get("lane") or ""
            streamed = str(res.get("sha256") or "")
        else:
            # NOT THE INTERNET: a file:// path or a test double on 127.0.0.1. Plain urllib, with
            # the same length check the real lane makes.
            req = urllib.request.Request(url, headers=dict(headers or {}))
            h = hashlib.sha256()
            with urllib.request.urlopen(req, timeout=stall) as r, io.open(part, "wb") as f:
                try:
                    clen = int(r.headers.get("Content-Length") or 0)
                except (TypeError, ValueError):
                    clen = 0
                while True:
                    chunk = r.read(1 << 18)
                    if not chunk:
                        break
                    f.write(chunk)
                    h.update(chunk)
                    got += len(chunk)
                    tick(got, clen)
            if clen and got != clen:
                raise netlane.NetError("connect", "the transfer ended at %d of %d bytes"
                                       % (got, clen), "py")
            streamed = h.hexdigest()
    except DownloadCancelled:
        info.update(code="cancelled", sentence="Canceled.", keep=True)
        return False, got, info
    except netlane.NetError as e:
        _net_log("download", host, e)
        # A drop or a stall leaves something a second press can continue; a refusal, a wrong
        # certificate or a missing file leaves nothing worth keeping. A NAME THAT COULD NOT BE LOOKED UP
        # IS A DROP TOO (4.0.4, Wi-Fi): the gap of a reconnect fails the lookup first, and that threw
        # away a part four fifths down. Its .key still lets only the same release carry it on.
        keep = e.kind in ("connect", "timeout", "dns")
        if not keep:
            for junk in (part, part + ".key"):
                try:
                    os.remove(junk)
                except OSError:
                    pass
        text, code = netlane.sentence(e.kind, host), e.kind
        # (A LOOKUP THAT FAILED BEFORE ANY BYTE OF THIS PRESS CAME is said as one, the part kept all the same: on a PC with
        # no route out at all "stopped arriving" hid the reason - only a part an earlier press left was there.)
        if keep and os.path.exists(part) and (e.kind != "dns" or os.path.getsize(part) > before):
            # ITS OWN CODE, because it is its own situation: the page has a sentence for "stopped"
            # in every language, and "could not connect" is the wrong thing to say about a file
            # that is two thirds here and will carry on from there.
            text = ("The download stopped arriving. What came down is kept - press again to "
                    "carry on")
            code = "stopped"
        info.update(code=code, detail=e.detail, sentence=text + ".", lane=e.lane, keep=keep)
        return False, got, info
    except urllib.error.HTTPError as e:
        info.update(code="http-%d" % e.code, detail="HTTP %d" % e.code,
                    sentence=netlane.sentence("http-%d" % e.code, host or "That address") + ".")
        try:
            os.remove(part)
        except OSError:
            pass
        return False, got, info
    except OSError as e:
        # The disk, not the network: full, read-only, or the folder went away.
        code = "disk-full" if getattr(e, "errno", 0) == 28 else "write-failed"
        info.update(code=code, detail=repr(e)[:160],
                    sentence=("This PC ran out of room for it." if code == "disk-full"
                              else "This PC could not write the file (%s)." % e.__class__.__name__))
        return False, got, info
    except Exception as e:
        info.update(code="bad-reply", detail=repr(e)[:160],
                    sentence="The download did not finish (%s)." % e.__class__.__name__)
        try:
            os.remove(part)
        except OSError:
            pass
        return False, got, info

    def refuse(code, sentence):
        for junk in (part, part + ".key"):
            try:
                os.remove(junk)
            except OSError:
                pass
        info.update(code=code, sentence=sentence)
        log("[net] download %s: %s" % (host, code))
        return False, got, info

    want = int(expect_size or 0)
    if want and got != want:
        return refuse("size-mismatch", "The download was %d bytes and should be %d." % (got, want))
    # ...ONLY FOR THE FILE AS IT IS NOW: the bytes that were hashed are all the file holds.
    try:
        if not re.match(r"^[0-9a-f]{64}$", streamed) or os.path.getsize(part) != got:
            streamed = ""
    except OSError:
        streamed = ""
    dg = str(digest or "").lower()
    if dg.startswith("sha256:") and len(dg) == 71:
        try:
            have = streamed or sha256(part)
        except OSError:
            have = ""
        if have != dg[7:]:
            return refuse("digest-mismatch", "What came down is not the file that release "
                                             "publishes, so it was not used.")
        streamed = have
    if not _magic_ok(part, name or url):
        return refuse("wrong-kind", "What came down is not a %s file, so it was not used."
                      % (os.path.splitext(str(name or ""))[1].lstrip(".") or "usable"))
    # (4.0.4) ...AND REMEMBERED FOR THE FILE IT BECOMES (sha256_moved, after the move into place): the scan that lists
    # it next, and its own-copy check, read it whole otherwise.
    if streamed:
        sha256_known(part, streamed)
    return True, got, info


def _drop_old(path):
    """Delete a file this app moved aside; False when Windows will not. A read-only one is deleted as well:
    it is the old copy, and the new one is already in its place."""
    try:
        try:
            os.remove(path)
        except PermissionError:
            os.chmod(path, stat.S_IWRITE)
            os.remove(path)
        return True
    except OSError:
        return False


def _free_name(path, going=()):
    """`path`, or the first "<name> (2)" beside it that nothing has - the suffix plain_name() takes off again.
    (One of `going` is the copy being replaced, and gives its name up.)"""
    stem, ext = os.path.splitext(path)
    k = 1
    while os.path.exists(path) and path not in going:
        k += 1
        path = "%s (%d)%s" % (stem, k, ext)
    return path


def _entry_tid(it):
    """The title id this item's app has: its catalogue entry's, else the row's own (which a closed archive has only
    when its file or folder is named after one)."""
    table = ((_live["cat"] or {}).get("curated") or {}).get("homebrews") or {}
    for k in (it.get("curated_key"), it.get("id")):
        c = table.get(str(k or ""))
        if isinstance(c, dict) and c.get("title_id"):
            return str(c["title_id"]).strip().upper()
    return str(it.get("title_id") or "").strip().upper()


def own_copy(item, path, new="", new_name="", digest=""):
    """IS THE FILE AT `path` THIS ITEM'S OWN OLDER COPY, PROVEN BY WHAT IS IN IT (4.0.0)? Only then may a
    download replace or delete it. A name proves nothing: kstuff-lite and Kstuff-NG are both kstuff.elf,
    and a stranger in an entry's folder was its "old copy".

    Proven: an empty file (there is nothing in it), the very bytes that came down (`new`, or their
    `digest`), bytes known-versions records as this project's - of the same build, when the two names
    differ in more than a version - and then, by kind, what the scan goes by: the marker, our own build's
    line, the title id in a package's header or in an archive's app. A placed file has only its name."""
    it = item or {}
    try:
        size = os.path.getsize(path)
        if not size:
            return True
        sha = sha256_cached(path)
        if sha == _sha_of(str(digest or "").lower().replace("sha256:", "")) or (
                new and os.path.getsize(new) == size and sha256_cached(new) == sha):
            return True
    except OSError:
        return False
    rec, repo = known_versions().get(sha) or {}, _s(it.get("repo")).strip().lower()
    if repo and _s(rec.get("from")).strip().lower() == repo:
        # (4.0.4) ONE BUILD KEY with _builds: a pre-release's hash is no build of its own
        return (not new_name or not rec.get("asset") or it.get("kind") != "payload"
                or _build_key(rec["asset"]) == _build_key(new_name))
    low = str(path).lower()
    if it.get("ours"):
        return ours_for(path, it.get("platform"))
    if it.get("place") or it.get("shape") == "file":
        return placed_key(os.path.basename(path), {"x": dict(it, place=it.get("place") or True)}) == "x"
    if it.get("kind") == "payload":
        key = str(it.get("curated_key") or it.get("id") or "")
        table = ((_live["cat"] or {}).get("curated") or {}).get("payloads") or {}
        if key not in table:
            table = {key: {"marker": it.get("marker")}}
        return identify_elf(path, table, it.get("platform"))[0] == key
    tid = str(it.get("title_id") or "").strip().upper()
    if low.endswith(".zip"):
        if it.get("pack_dir"):
            return bool(pack_zip_version(path, it.get("pack_dir")))
        app = zip_app(path)[0]
        return bool(app) and app in (_entry_tid(it), zip_app(new)[0] if new else "")
    m, n = read_pkg(path) or {}, (read_pkg(new) or {}) if new else {}
    mine = str(m.get("title_id") or "").strip().upper()
    return (bool(mine) and mine == (str(n.get("title_id") or "").strip().upper() or tid)
            and (not n or m.get("category") == n.get("category"))
            and (str(m.get("category") or "").lower()[:2] != "ac" or m.get("content_id") == n.get("content_id")))


def _copy_here(src, part, digest, progress=None, cancel=None):
    """fetch_file's answer for a file this PC already holds elsewhere (ours_release): copied into `part`, and
    checked against the sha256 it had when it was offered."""
    info = {"code": "", "host": "", "detail": "", "sentence": "", "lane": "here", "keep": False}
    h, done = hashlib.sha256(), 0
    try:
        total = os.path.getsize(src)
        with io.open(src, "rb") as f, io.open(part, "wb") as g:
            while True:
                if cancel and cancel():
                    info.update(code="cancelled", sentence="Canceled.")
                    break
                b = f.read(1 << 20)
                if not b:
                    break
                g.write(b)
                h.update(b)
                done += len(b)
                if progress:
                    progress(done, total)
        if not info["code"] and h.hexdigest() != digest.lower().replace("sha256:", ""):
            info.update(code="digest", sentence="The file changed while it was copied - press again.")
    except OSError as e:
        info.update(code="write-failed", detail=repr(e)[:120],
                    sentence="Could not copy it into the folder (%s)." % e.__class__.__name__)
    if info["code"]:
        try:
            os.remove(part)
        except OSError:
            pass
        return False, done, info
    sha256_known(part, h.hexdigest())               # (4.0.4: the bytes were hashed as they were copied)
    return True, done, info


@_carried_one_by_one
def download_asset(cfg, item, asset, log=None, timeout=180, progress=None, cancel=None,  # noqa: C901
                   extra=False, info=None):
    """Fetch a release asset and put it where the old file was.

    Returns (ok, sentence, new_version). `info`, when a dict is passed, is filled with what
    fetch_file() learned - the error code, the host, which lane answered.

    THREE THINGS THIS REFUSES TO DO, each of which would be worse than not updating:

      * overwrite before the download is complete - it writes <name>.part and only then moves it
        into place, so a dropped connection leaves the working payload untouched;
      * accept a file that is not the thing it replaces - the marker that identifies the project is
        checked INSIDE the downloaded bytes before anything is moved. A release whose asset names
        drifted, or a redirect to something else entirely, is refused rather than installed;
      * leave two copies behind. The new file usually has a new name (…_v0.5.1.elf beside
        …_v0.5.0.elf) and both would then be catalogued as the same project, so the old one is
        removed once the new one is in place - and kept as .bak until that moment.

    ...AND A FOURTH (4.0.0): replace or delete a file that is not PROVEN to be this item's own older copy
    (own_copy). Such a file keeps its name and the new one gets one that does not collide
    ("kstuff (2).elf"), which the sentence says. An archive is opened by its release's own name, so
    for one the place is refused instead, before anything is fetched.

    `extra` IS A FILE THAT TRAVELS WITH THE ITEM, NOT THE ITEM. A helper ELF or a data image named
    in the entry's `extras` lands in the same folder under its own name and replaces nothing but
    an older copy of ITSELF. Without the flag the item's own file was treated as "the old copy of
    this download": harmless while every item with extras was a folder (a folder is never an old
    file), and a deleted package the first time one was not.

    `progress(done, total)` is called a few times a second; `cancel()` returning true stops the
    transfer and keeps what came down, so the next press continues it.
    """
    say = log or (lambda m: None)
    if info is None:
        info = {}
    # THE DESTINATION IS THE OWNER'S FOLDER, ALWAYS - NEVER WHEREVER THE OLD COPY HAPPENED TO BE.
    #
    # local_path() answers with the copy INSIDE THE RUNNING EXE when the folder has none: the exe
    # bundles PKG-MUTANT-SHOP-PS4.elf on purpose (bundled_ours), so a second PC can seed a PS4 that
    # has nothing. Taking that answer as the place to WRITE meant an update downloaded into
    # PyInstaller's own temp extraction directory. It then read the version back out of the file it
    # had just written and honestly reported success - and the bytes went with the process when it
    # exited. Nothing in the owner's folder changed, so the panel offered the same update again on
    # the next poll, for ever.
    #
    # Measured on the owner's second PC: POST /api/payloads/update for our PS4 entry answered
    # {"ok":true,"version":"3.90.0"} and the folder fingerprint did not move - byte for byte the
    # same sixteen-character hash before and after. PS4 only, because bundled_ours() matches no
    # other file, which is exactly why the PS5 half of the same tile updated and the PS4 half did
    # not. The owner reported it as "I installed the update and it shows the update again".
    #
    # So the folder is derived from the item's recorded path under source_root() and an existing
    # file is only treated as something to replace when it is actually THERE.
    rel = str((item or {}).get("path") or "").replace("/", os.sep)
    if rel:
        wr = write_root(cfg, item, rel)
        folder = os.path.dirname(os.path.join(wr, rel))
    else:
        # NOTHING TO REPLACE, SO NOTHING TO DERIVE A FOLDER FROM. An item that is not in the folder
        # yet carries dest_dir instead - the place the layout says it belongs - and the folder is
        # made on the way rather than reported as missing.
        dd = str((item or {}).get("dest_dir") or "").replace("/", os.sep)
        if not dd:
            return False, "There is no recorded place for that file.", ""
        wr = write_root(cfg, item, dd)
        folder = os.path.join(wr, dd)
    # A GAME'S MOD WHILE THE MAIN DRIVE'S MOVE WAITS (write_root ""): nothing is made under the new
    # name and nothing is fetched - the move's one rename would become a merge (C3 "S1, P refused").
    if not wr:
        info["code"] = "move-waits"
        return False, pcfolders.MOVE_WAITS_SENTENCE, ""
    # ASKED BEFORE ANYTHING IS FETCHED (CONTRACT C0.2): a test or a run from source never downloads
    # into the user's folder - the folder, the .part, the new file and the old copy's .bak all
    # live in `folder`. Refused, nothing is made and nothing comes over the network.
    try:
        pcfolders.guard_write(folder, cfg, "download into")
    except pcfolders.RealRootRefused as e:
        say("[payloads] %s" % e)
        info["code"] = "refused-real-root"
        return False, refused_sentence((item or {}).get("title") or (item or {}).get("id")), ""
    src = "" if extra else local_path(cfg, item)
    if src and os.path.normcase(os.path.dirname(os.path.abspath(src))) != \
            os.path.normcase(os.path.abspath(folder)):
        src = None          # the copy we found is the bundled one; it is not ours to replace
    made_folder = not os.path.isdir(folder)
    if not src:
        # NOT HAVING IT IS A REASON TO FETCH IT, NOT A REASON TO REFUSE. This used to answer "that
        # file is not on this PC, so there is nothing to replace", which is true and useless: the
        # owner pressed Update on a device that had just been told an update exists, and the app
        # knows the project, the release, the asset and exactly where the file belongs.
        try:
            if not os.path.isdir(folder):
                os.makedirs(folder)
        except OSError as e:
            return False, "Could not make a place to put it (%s)." % e.__class__.__name__, ""
        # EMPTY WHEN THERE IS NO OLD FILE AT ALL, and that distinction matters a few lines
        # down. `rel` is the item's recorded path; an item that has never been downloaded has
        # none, and os.path.basename("") is "" - so this produced src == folder, the DIRECTORY.
        # `had_old` then saw a thing that exists and the backup step renamed the folder aside,
        # taking the .part file inside it along, and the move failed with a bare OSError that
        # named the old file it was supposedly replacing. There was no old file.
        src = os.path.join(folder, os.path.basename(rel)) if (rel and not extra) else ""
        if not extra:
            say("[payloads] %s is not in the folder yet - fetching it into %s" % (
                (item or {}).get("title") or "it", folder))
    # A PRIVATE RELEASE IS NOT FETCHED FROM THE BROWSER LINK. With a token we ask the API for the
    # asset itself, which is the only route that works while our own repository is private; without
    # one the public browser link is right and nothing changes for the third-party upstreams.
    tok = gh_token(cfg)
    url = (asset.get("api_url") if (tok and asset.get("api_url")) else asset.get("url"))
    here = str(asset.get("here") or "")               # our own build, carried by this PC (ours_release)
    if not url and not here:
        return False, "That release has no download for this file.", ""
    relname = os.path.basename(str(asset.get("name") or "")) or os.path.basename(src or "")
    newname = relname
    # ONE NAME PER PAYLOAD (4.0.0, CONTRACT E5): an entry whose releases name the file differently every
    # time says the one name it lands under. The version is still read off the release's own name.
    _as = os.path.basename(str((item or {}).get("file_as") or "").replace("\\", "/"))
    # 4.0.2 (the one place every lane downloads through): A BUILD FOR
    # ANOTHER FIRMWARE IS ANOTHER FILE. An entry with `variants` - Kstuff-NG v1.06's kstuff.elf and kstuff-14xx.elf -
    # lands each build under ITS variant's file_as, never the entry's one name, and a download of one build never
    # replaces the other's file: a copy here that is another variant is not this download's old copy. (One nothing
    # names is the default build, as everywhere else - so 4.0.1's case is 4.0.1's.)
    _vs = [] if extra else _fw_variants(item)
    _var = _fw_variant_of(_vs, relname) if _vs else None
    if _var is not None:
        _as = os.path.basename(str(_var.get("file_as") or relname).replace("\\", "/"))
        if src and os.path.isfile(src):
            try:
                _held = _fw_variant_of(_vs, _fw_name_of({"path": src, "sha256": sha256_cached(src),
                                                         "repo": (item or {}).get("repo")}, known_versions()))
            except OSError:
                _held = None
            _held = _held or next((v for v in _vs if v.get("default") is True), None)
            if _held is not _var:
                src = ""
    if _as and not extra:
        newname = _as
    if not newname:
        return False, "That release has no download for this file.", ""
    dest = os.path.join(folder, newname)
    part = dest + ".part"
    if (newname.lower().endswith(".zip") and not extra and os.path.isfile(dest)
            and not own_copy(item, dest, new_name=relname, digest=asset.get("digest"))):
        info["code"] = "exists"
        say("[payloads] %s: %s is another file - nothing was downloaded" % ((item or {}).get("id"), dest))
        return False, ("%s already holds a different file named %s. Move that one away, then press again."
                       % (os.path.basename(folder), newname)), ""
    dh = {"User-Agent": "PKG-MUTANT-SHOP"}
    if tok and url == asset.get("api_url"):
        dh["Authorization"] = "Bearer " + tok
        dh["Accept"] = "application/octet-stream"
    if here:
        fok, got, finfo = _copy_here(here, part, str(asset.get("here_sha") or asset.get("digest") or ""), progress, cancel)
    else:
        fok, got, finfo = fetch_file(url, part, headers=dh,
                                     expect_size=int(asset.get("size") or 0),
                                     digest=str(asset.get("digest") or ""), name=newname,
                                     progress=progress, cancel=cancel,
                                     stall=max(30, min(int(timeout or 60), 60)), say=say)
    info.update(finfo)
    if not fok:
        return False, finfo.get("sentence") or "The download did not finish.", ""

    # IS IT STILL THE SAME PROJECT? The marker is what identifies this payload no matter what the
    # file is called, so it is also the right thing to check before letting a download replace it.
    mark = "" if extra else ((item or {}).get("marker") or "")
    if mark and not _marker_in(part, mark):
        try:
            os.remove(part)
        except OSError:
            pass
        info["code"] = "not-the-project"
        # THE REFUSAL SAYS WHAT IT IS (3.99.5, CONTRACT F3). The owner saw only "not the file that
        # was asked for" about the PS5 Linux loader, whose marker had changed under a new build;
        # the log now names the asset and the marker, so the next one is a catalogue edit, not a
        # hunt. The whole file DID arrive (got_all), so the row reads finished, not stuck at 20 %.
        say("[payloads] %s: %s does not carry the marker %s - not used, the catalogue entry needs "
            "updating" % ((item or {}).get("title") or (item or {}).get("id"), newname, mark))
        info["got_all"] = True
        # ...and a folder made for this download alone is not left behind empty.
        if made_folder:
            try:
                if os.path.isdir(folder) and not os.listdir(folder):
                    os.rmdir(folder)
            except OSError:
                pass
        return False, "That download is not %s, so it was not used." % (
            item.get("title") or item.get("id")), ""

    # WHAT THIS DOWNLOAD MAY REPLACE: the item's present copy, and a file that has the new one's name - each
    # only when it is proven to be this item's (own_copy; an `extra` is known by its name alone).
    # THERE MAY BE NOTHING TO BACK UP. Since an update can now also be a first download, `src` is
    # a file that does not exist yet - and os.replace() on a missing source raises, which would
    # have turned every first fetch into "could not replace the old file".
    # A FOLDER IS NOT AN OLD FILE. For an app folder the item's recorded path IS the folder, so
    # local_path() answers with a directory - and this backup step then tried to rename the whole
    # mounted app aside, which Windows refuses outright (PermissionError) and which would be wrong
    # even where it succeeded. What is downloaded for one of those is an ARCHIVE that lands beside
    # the folder; replacing the folder is unpack_zip's job, and it keeps the old copy until the new
    # one is in place exactly as this does for a file. Measured: re-taking XPSemu answered "could
    # not replace the old file" and changed nothing.
    olds, kept = [], []
    for p in ([src] if src else []) + ([dest] if not src or os.path.normcase(os.path.abspath(dest))
                                       != os.path.normcase(os.path.abspath(src)) else []):
        if os.path.isfile(p):
            (olds if extra or own_copy(item, p, part, relname) else kept).append(p)
    if any(os.path.normcase(os.path.abspath(p)) == os.path.normcase(os.path.abspath(dest)) for p in kept):
        dest = _free_name(dest, olds)
    had_old, moved = bool(olds), []
    try:
        for p in olds:
            if os.path.exists(p + ".bak") and not _drop_old(p + ".bak"):
                raise PermissionError(p + ".bak")
            os.replace(p, p + ".bak")     # the old one survives until the new one is in place
            moved.append(p)
        os.replace(part, dest)
    except Exception as e:
        # put it back exactly as it was
        for p in moved:
            try:
                if not os.path.exists(p) and os.path.exists(p + ".bak"):
                    os.replace(p + ".bak", p)
            except OSError:
                pass
        try:
            os.remove(part)
        except OSError:
            pass
        info["code"] = "write-failed"
        return False, "Could not replace the old file (%s)." % e.__class__.__name__, ""
    # THE NEW FILE IS IN PLACE: from here on nothing is a failure.
    sha256_moved(part, dest)        # (4.0.4: the digest worked out on the way in names it there too - never raises)
    stuck = [os.path.basename(p) for p in moved if not _drop_old(p + ".bak")]
    newname = os.path.basename(dest)
    more = "".join([" %s was kept - it is not known to be an older copy of this one." % os.path.basename(p)
                    for p in kept]
                   + [" The old copy could not be removed - it is %s.bak now." % n for n in stuck])
    if more:
        say("[payloads] %s:%s" % ((item or {}).get("id"), more))

    # SAY WHICH OF THE TWO THINGS HAPPENED. A first download used to log and report itself as
    # "updated <the catalogue's file name> -> <the new one>" about a folder that had held nothing.
    say("[payloads] %s %s (%d bytes%s)"
        % (("updated %s ->" % os.path.basename(olds[0])) if had_old else "downloaded", newname, got,
           (", via %s" % finfo.get("lane")) if finfo.get("lane") not in ("", "py") else ""))
    # THE VERSION WE JUST INSTALLED, out of the file where the name does not carry it. Our own
    # releases publish PKG-MUTANT-SHOP.elf with no version in the filename - deliberately, because
    # the name is a contract the update lane matches on - so version_from_name() answered "" and the
    # panel reported an update with no version at all. Our artifacts say it inside themselves.
    ver = version_from_name(relname)
    if not ver and (item or {}).get("ours"):
        ver = ours_version(dest)
    # WHAT CAME DOWN, for the download row's own step (D1: "Downloaded <asset> (<size>)") - a
    # release read off GitHub's own page states no exact size, the transfer does.
    info.update(bytes=int(got or 0), name=newname, kept=[os.path.basename(p) for p in kept])
    if here and not extra and is_carried(item):
        carried_with(cfg, item, sha=str(asset.get("digest") or "").replace("sha256:", ""), log=say, refresh=True)
    return True, ("Updated to %s." if had_old else "Copied %s." if here else "Downloaded %s.") % newname + more, ver


_kv_lock = threading.Lock()


# --------------------------------------------------------------------------- #
# archives                                                                     #
# --------------------------------------------------------------------------- #
# MOST OF THE EMULATORS SHIP A .ZIP, AND NOTHING ON EITHER CONSOLE CAN BE HANDED ONE.
# A package goes to the installer, an app folder goes to the folder ShadowMountPlus watches, and an
# archive goes nowhere at all: downloading one left a file sitting in a folder with every button
# that could act on it refusing, which reads exactly like a broken download.
#
# The upstreams say what is inside and where it belongs, in their own words:
#   PS5X360   "copy the complete PPSA50011 folder to /data/homebrew/PPSA50011"
#   PS5SX2    "ShadowMountPlus mounts PS5SX2 from /data/homebrew/PPSA99203/"
#             "put PCSX2 patch files in /data/PCSX2/patches/"
#   XPSemu    the archive is PPSA97358/, the same shape
# /data/homebrew is already where mount_dest_for_drive() puts a folder app, so once the archive is
# opened the existing lane does the rest and nobody touches an FTP client. The data trees beside the
# app (PS5SX2's PCSX2/) are the one thing that lane has no place for, so they are kept beside the
# app with a note saying where each one goes, and the install lane reads that note.

RELEASE_NOTE = "mutant-release.json"   # which release this app folder came out of
EXTRAS_DIR = "_extras"           # beside the app, never a folder app itself, so the scan skips it
EXTRAS_NOTE = "mutant-extras.json"
UNPACKED_SUFFIX = ".unpacked"    # the archive is KEPT, under a name no scanner branch matches
# ...unless this app made it itself, of an app folder in the Updates folder (updates.Drops.ready): it says so inside it.
PACKED_MARK = b"PKG MUTANT SHOP: an app folder from the Updates folder, packed for the lane that opens it"


def _zip_safe(name):
    """Would extracting this member write outside the folder we chose? (zip-slip)

    Nothing downloaded from the internet gets to pick its own absolute path or walk up out of the
    directory it was given, however well-known the repository is.
    """
    if not name or name.startswith("/") or name.startswith("\\"):
        return False
    if ":" in name.split("/", 1)[0]:          # C:/... on Windows
        return False
    parts = name.replace("\\", "/").split("/")
    return ".." not in parts


# A DATA PACK (4.0.0, CONTRACT E7.12): an archive whose ONE top folder REPLACES a folder of an app that is
# already on the console - SwitchLauncher's switch-ui, a launcher of ProsperoEden. It is the only
# delivery that deletes (the files the new pack no longer ships), so where it may go is a rule, the same
# on every side: shared/pms_zplan.h's zp_pack_dest_rule, this, and the catalogue generator.
# tools/test_archive.py runs the C and this over the same archives and the same destinations.
PACK_KEY_MAX = 96
PACK_DEST_MAX = 400
PACK_REFUSED = ("Nothing was changed: the folder this pack would replace could hold other files. "
                "Update the shop, then try again.")


def pack_dest_rule(key, dest, protect=""):
    """MAY A PACK WHOSE TOP FOLDER IS `key` REPLACE `dest` ON THE CONSOLE? "ok", or the name of the first
    rule it breaks (shared/pms_zplan.h, zp_pack_dest_rule):
      bad-key    the key is one folder name: 1-95 bytes, not "." or "..", none of / \\ : , no control byte
      not-data   the destination starts "/data/"
      dotdot     it holds no ".." anywhere
      bad-path   under 400 bytes, no empty and no "." component, no backslash, no control byte
      shallow    at least four components, so it is never an app's whole data root nor an app folder
      not-key    its last component is the key
      protected  it is none of `protect`'s folders and holds none of them (being INSIDE one is allowed:
                 switch-ui is inside ProsperoEden's data root)
    `protect` is a list of paths, or the console's own spelling: "/path,NAME:/path"."""
    k = str(key if key is not None else "").encode("utf-8", "surrogateescape")
    d = str(dest if dest is not None else "").encode("utf-8", "surrogateescape")
    if (not k or len(k) >= PACK_KEY_MAX or k in (b".", b"..")
            or any(c in b"/\\:," or c < 0x20 for c in k)):
        return "bad-key"
    if not d.startswith(b"/data/"):
        return "not-data"
    if b".." in d:
        return "dotdot"
    if len(d) >= PACK_DEST_MAX or any(c == 0x5C or c < 0x20 for c in d):
        return "bad-path"
    comps = d[1:].split(b"/")
    if any(c in (b"", b".") for c in comps):
        return "bad-path"
    if len(comps) < 4:
        return "shallow"
    if comps[-1] != k:
        return "not-key"
    for p in (protect.split(",") if isinstance(protect, str) else (protect or ())):
        p = str(p or "")
        if not p.startswith("/"):
            p = p.split(":", 1)[1] if ":" in p else ""
        b = p.encode("utf-8", "surrogateescape")
        if b.startswith(b"/") and (b == d or b.startswith(d + b"/")):
            return "protected"
    return "ok"


# THE THREE FOLDERS THIS APP AND PAYLOAD MANAGER OWN ON A CONSOLE (PL_PACK_PROTECT of the PS5's server.c). Being
# INSIDE a protected folder is what a pack is for - switch-ui is inside ProsperoEden's data - so the rule
# above allows it; inside one of these three a pack would replace games, this app's own files or every
# payload Payload Manager holds (/data/pldmgr/payloads/local). So it is a check of its own beside that
# rule, as it is on the console (pl_pack_dest_ours): pack_dest_rule stays zp_pack_dest_rule, name for name.
PACK_OURS = ("/data/homebrew", "/data/pkg-mutant-shop", "/data/pldmgr")


def pack_dest_ours(dest):
    """Is this console folder one of PACK_OURS, or inside one? No data pack ever goes there."""
    d = str(dest if dest is not None else "")
    return any(d == p or d.startswith(p + "/") for p in PACK_OURS)


def pack_protect(curated):
    """Every folder a pack may never be or hold: each entry's app root, where its data goes and where its
    games are kept (data_dirs, app_root, rom_homes) - the catalogue generator's protected_folders(), which
    is what the consoles are built with."""
    out = []
    for sec in ("payloads", "homebrews"):
        for c in ((curated or {}).get(sec) or {}).values():
            if not isinstance(c, dict):
                continue
            dirs = [c.get("app_root")]
            for d in (c.get("data_dirs"), c.get("rom_homes")):
                dirs += list(d.values()) if isinstance(d, dict) else []
            for p in dirs:
                p = str(p or "").rstrip("/")
                if p.startswith("/") and p not in out:
                    out.append(p)
    return out


def pack_spec(item):
    """The item's `pack_dir` in the shape the console's route takes: "KEY:/data/path[,KEY:/path]"."""
    pd = (item or {}).get("pack_dir")
    return ",".join("%s:%s" % (k, v) for k, v in pd.items()) if isinstance(pd, dict) else ""


_pack_lock = threading.Lock()
_pack_vmemo = {}                    # path -> (size, mtime_ns, version)


def pack_zip_version(path, pack_dir):
    """`version` in <top folder>/manifest.json of a data pack's archive, or "" - what the console's
    zp_pack_version reads once it is in place. Remembered while the file stands still: this is asked
    on every look at the folder."""
    try:
        st = os.stat(path)
    except OSError:
        return ""
    sig = (st.st_size, getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9)))
    with _pack_lock:
        hit = _pack_vmemo.get(path)
    if hit and hit[:2] == sig:
        return hit[2]
    ver = ""
    plan = zip_plan(path, pack_dir=pack_dir)
    if plan["kind"] == "pack" and plan["ok"]:
        import zipfile
        try:
            with zipfile.ZipFile(path) as z, z.open(plan["pack"]["top"] + "/manifest.json") as f:
                ver = note_tag(json.loads(f.read(64 << 10).decode("utf-8", "replace")).get("version"))
        except Exception:
            ver = ""
    with _pack_lock:
        if len(_pack_vmemo) > 64:
            _pack_vmemo.clear()
        _pack_vmemo[path] = sig + (ver,)
    return ver


_zip_amemo = {}


def zip_app(path):
    """(title id, contentVersion) of the app folder inside an archive, out of its own param.json - ("", "") when
    it holds none. Remembered while the file stands still: the scan asks at every look."""
    try:
        st = os.stat(path)
    except OSError:
        return "", ""
    sig = (st.st_size, getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9)))
    with _pack_lock:
        hit = _zip_amemo.get(path)
    if hit and hit[:2] == sig:
        return hit[2]
    out = ("", "")
    plan = zip_plan(path)
    if plan["ok"] and plan["kind"] == "app":
        import zipfile
        pj = {}
        try:
            with zipfile.ZipFile(path) as z, z.open(plan["app_root"] + "/sce_sys/param.json") as f:
                pj = json.loads(f.read(1 << 20).decode("utf-8", "replace"))
        except Exception:
            pj = {}
        pj = pj if isinstance(pj, dict) else {}
        out = (str(plan["tid"] or pj.get("titleId") or "").strip().upper(),
               str(pj.get("contentVersion") or pj.get("masterVersion") or ""))
    with _pack_lock:
        if len(_zip_amemo) > 64:
            _zip_amemo.clear()
        _zip_amemo[path] = sig + (out,)
    return out


def _pack_top(infos):
    """(top folder, files, bytes) when every entry lies under ONE top folder and at least one is a file,
    else None - shared/pms_zplan.h's zp_top1, entry for entry (an empty second folder is a second one)."""
    top, files, size = None, 0, 0
    for zi in infos:
        nm = zi.filename.replace("\\", "/")
        head, sl, _rest = nm.partition("/")
        if not sl or not head or len(head.encode("utf-8", "surrogateescape")) >= PACK_KEY_MAX:
            return None                               # a loose file at the top, or no usable folder
        if top is None:
            top = head
        elif top != head:
            return None
        if not nm.endswith("/"):
            files += 1
            size += max(0, int(zi.file_size or 0))
    return (top, files, size) if top is not None and files else None


def zip_plan(path, limit=60000, pack_dir=None, protect=""):
    """What an archive holds, read from its central directory.

    The central directory is a few KB whatever the archive weighs, so this costs the same for
    Porpoise's 30 MB as it would for RetroArch's 261 MB: the member names and sizes, no inflation.

    Answers one of four kinds:
      app      an app folder (eboot.bin + sce_sys/param.json), possibly inside a wrapper directory,
               possibly with data trees beside it
      pkg      one or more packages, which the installer takes directly
      data     files but no app and no package - a data drop for something already installed
      unknown  nothing recognisable, which is reported rather than guessed at

    ...and a fifth ONLY WHEN ASKED with the item's `pack_dir` ({"<top folder>": "/data/..."}, 4.0.0,
    CONTRACT E7.12): "pack", a refinement of "data" - no app, no package, one top folder that is a key of
    the map, and at least one file. Every other archive keeps its answer above, field for field.
    `pack` is then {top, dest, files, bytes, code}: `code` is pack_dest_rule()'s answer, and a destination
    it refuses makes the plan `ok` False with the sentence in `why`.
    """
    import zipfile
    out = {"ok": False, "kind": "unknown", "why": "", "app_root": "", "tid": "",
           "pkgs": [], "data_roots": [], "entries": 0, "unsafe": []}
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            out["entries"] = len(names)
            if len(names) > limit:
                out["why"] = "the archive has %d entries" % len(names)
                return out
            out["unsafe"] = [n for n in names if not _zip_safe(n)][:5]
            if out["unsafe"]:
                out["why"] = "it wants to write outside the folder"
                return out
            files = set(n.replace("\\", "/") for n in names if not n.endswith("/"))
            dirs = set()
            for n in files:
                p = n.split("/")
                for i in range(1, len(p)):
                    dirs.add("/".join(p[:i]))

            # A PACKAGE WINS. It is the lane with the fewest unknowns: the console's own installer
            # reads it and decides, exactly as it does for a game.
            pkgs = sorted(n for n in files if n.lower().endswith(".pkg"))
            if pkgs:
                out.update({"ok": True, "kind": "pkg", "pkgs": pkgs})
                return out

            # AN APP FOLDER, at any depth: eboot.bin with a param.json beside it in sce_sys.
            roots = sorted(d for d in dirs
                           if (d + "/eboot.bin") in files and (d + "/sce_sys/param.json") in files)
            if not roots:
                # eboot.bin alone still identifies it; a missing param.json only costs us the title.
                roots = sorted(d for d in dirs if (d + "/eboot.bin") in files)
            if roots:
                app = roots[0]
                out["app_root"] = app
                tid = app.rsplit("/", 1)[-1]
                m = re.match(r"^(?:PPSA|CUSA|PLAS|NPXS)\d{4,5}$", tid, re.I)
                if m:
                    out["tid"] = tid.upper()
                else:
                    try:
                        with zipfile.ZipFile(path) as z2:
                            pj = json.loads(z2.read(app + "/sce_sys/param.json")
                                            .decode("utf-8", "replace"))
                        out["tid"] = str(pj.get("titleId") or "").strip().upper()
                    except Exception:
                        out["tid"] = ""
                # WHAT ELSE TRAVELLED WITH IT. PS5SX2 ships PCSX2/ beside PPSA99203/ inside one
                # wrapper directory; those are the console's data, not part of the app, and copying
                # them into the app folder would put PCSX2/ inside the mounted title.
                wrap = app.rsplit("/", 1)[0] if "/" in app else ""
                here = wrap + "/" if wrap else ""
                tops = set()
                for n in files:
                    if wrap and not n.startswith(here):
                        continue
                    rest = n[len(here):]
                    if "/" in rest:
                        tops.add(rest.split("/", 1)[0])
                out["data_roots"] = sorted(here + t for t in tops
                                           if (here + t) != app)
                out.update({"ok": True, "kind": "app"})
                return out

            if files:
                # EVERY TOP-LEVEL TREE, SINCE THERE IS NO APP TO SIT BESIDE. This branch returned
                # with data_roots still empty while shared/pms_zplan.h fills them here - its
                # comment says so in as many words - so the two planners disagreed about this
                # field for every archive that holds neither an app nor a package. Nothing reads
                # it for this kind (the install lane refuses the archive outright), which is why
                # it went unnoticed; tools/test_archive.py compares every field for a reason, and
                # found it the first time it was given an archive of this shape to plan.
                tops = set()
                for n in files:
                    if "/" in n:
                        tops.add(n.split("/", 1)[0])
                out["data_roots"] = sorted(tops)
                out.update({"ok": True, "kind": "data", "why": "no app and no package inside"})
                if isinstance(pack_dir, dict) and pack_dir:
                    t = _pack_top(z.infolist())
                    if t and t[0] in pack_dir:
                        dest = str(pack_dir[t[0]] if pack_dir[t[0]] is not None else "")
                        code = pack_dest_rule(t[0], dest, protect)
                        out.update(kind="pack", ok=(code == "ok"),
                                   why="" if code == "ok" else PACK_REFUSED,
                                   pack={"top": t[0], "dest": dest, "files": t[1], "bytes": t[2],
                                         "code": code})
                return out
            out["why"] = "the archive is empty"
            return out
    except Exception as e:
        out["why"] = "the archive could not be read (%s)" % e.__class__.__name__
        return out


def _carry_over(old, new):
    """Move into `new` everything `old` holds that `new` does not. Returns how many things moved.

    What the archive ships wins wherever both have it; what only the old copy had survives. Whole
    directories are moved in one rename when the new copy has none of that name, and walked into
    when it does - PS5X360 keeps its games in assets/roms/ and ships an assets/ of its own.
    """
    moved = 0
    try:
        names = os.listdir(old)
    except OSError:
        return 0
    for n in names:
        if n in (RELEASE_NOTE,):
            continue                             # ours, and about the copy that is going away
        a, b = os.path.join(old, n), os.path.join(new, n)
        if not os.path.exists(b):
            try:
                os.rename(a, b)
                moved += 1
            except OSError:
                pass
        elif os.path.isdir(a) and os.path.isdir(b):
            moved += _carry_over(a, b)
    return moved


def _replace_dir(final, staged, keep_extra=False):
    """Put `staged` where `final` is, keeping the old one until the new one is in place.

    rename() does not replace an existing directory on Windows any more than it replaces a file on
    the consoles, so the old copy is moved aside first and only deleted once the new one has
    landed. A failure part-way leaves the old copy recoverable instead of leaving nothing.

    `keep_extra` IS FOR AN APP FOLDER, where "replace" was quietly deleting the owner's things.
    Several of these emulators keep the owner's games, saves and settings INSIDE the app - PSP5 in
    PPSA99131/memstick/, PS5X360 in assets/roms/ - and their own authors' update instruction is
    "replace the files inside, leave the rest". The console lane has always merged; this one
    swapped the whole folder and then removed the old copy, so an owner who kept games in the PC
    copy (so that sending the app carried them) lost them from the PC at the next update. Measured
    with the real function before this change: memstick/ present before, gone after.
    """
    import shutil
    # The parent may not exist yet: the extras live one level down (_extras/PCSX2) and nothing has
    # made _extras before this. rename() into a missing directory is a FileNotFoundError, which read
    # as "the archive did not open" - a true statement about a destination problem.
    parent = os.path.dirname(final)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    old = ""
    if os.path.exists(final):
        for i in range(1, 50):
            cand = "%s.old-%d" % (final, i)
            if not os.path.exists(cand):
                old = cand
                break
        if not old:
            raise OSError("too many leftover copies of %s" % os.path.basename(final))
        os.rename(final, old)
    try:
        os.rename(staged, final)
    except OSError:
        if old:
            os.rename(old, final)        # put it back; nothing was lost
        raise
    if old:
        if keep_extra:
            _carry_over(old, final)
        shutil.rmtree(old, ignore_errors=True)


def _replace_file(final, staged):
    """Same as _replace_dir, for one file."""
    old = ""
    if os.path.exists(final):
        old = final + ".old"
        if os.path.exists(old):
            os.remove(old)
        os.rename(final, old)
    try:
        os.rename(staged, final)
    except OSError:
        if old:
            os.rename(old, final)
        raise
    if old:
        try:
            os.remove(old)
        except OSError:
            pass


def write_release_note(folder, tag, repo, asset="", sha=""):
    """Record which release an app folder came out of, inside the folder.

    A FOLDER APP HAS NO VERSION A RELEASE TAG CAN BE COMPARED WITH. param.json says 01.00 and will
    say 01.00 for ever; the release says v2.5, Alpha-2, vk-285-130. Compared as numbers those read
    as an update that is permanently available - all three emulators reported one the moment they
    were downloaded, against the very release they had just come from.

    The archive's own sha256 cannot vouch for the folder either, which is how every other item
    proves its version, so the one honest answer is to write down what we know at the only moment
    anybody knows it: the download. A folder with no note is reported as not comparable, which is
    the truth for one the owner installed by hand.
    """
    doc = {"tag": tag or "", "repo": repo or "", "asset": asset or "", "at": int(time.time())}
    # ...AND THE ARCHIVE'S OWN sha256 when the download verified it (3.99.5, CONTRACT B2): the
    # console's TAKEN note for this folder app then names the zip the release published, which is
    # what the update check compares with the release's digest.
    if re.match(r"^[0-9a-f]{64}$", str(sha or "").lower()):
        doc["sha256"] = str(sha).lower()
    # ASKED FIRST (CONTRACT C0.2): the note is written into the user's folder; a test or a run from
    # source is refused, and the caller hears False as for any note that could not be written.
    try:
        pcfolders.guard_write(os.path.join(folder, RELEASE_NOTE), None, "write")
    except pcfolders.RealRootRefused as e:
        print("[payloads] %s" % e)
        return False
    # ...AND NEVER INTO ANOTHER DRIVE'S FOLDER (CONTRACT C5): those are read only, whatever runs.
    if _read_only_refused(os.path.join(folder, RELEASE_NOTE), "write"):
        return False
    try:
        with io.open(os.path.join(folder, RELEASE_NOTE), "w", encoding="utf-8") as f:
            f.write(json.dumps(doc, indent=1, sort_keys=True))
        return True
    except OSError:
        return False


def read_release_note(folder):
    """The tag written by write_release_note(), or ""."""
    try:
        with io.open(os.path.join(folder, RELEASE_NOTE), encoding="utf-8") as f:
            return str((json.load(f) or {}).get("tag") or "")
    except Exception:
        return ""


def read_release_doc(folder):
    """Everything write_release_note() wrote ({tag, repo, asset, at, sha256?}), or {}."""
    try:
        with io.open(os.path.join(folder, RELEASE_NOTE), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def archive_of_folder(folder):
    """The archive this app folder was opened from, still beside it and still those very bytes: the path, or "".
    Its name and its sha256 are the folder's own release note's (write_release_note)."""
    doc = read_release_doc(folder)
    name, sha = os.path.basename(str(doc.get("asset") or "")), str(doc.get("sha256") or "").lower()
    if not name.lower().endswith(".zip") or not re.match(r"^[0-9a-f]{64}$", sha):
        return ""
    gdir = os.path.dirname(os.path.abspath(folder))
    for p in (os.path.join(gdir, name + UNPACKED_SUFFIX), os.path.join(gdir, name)):
        try:
            if os.path.isfile(p) and sha256_cached(p) == sha:
                return p
        except OSError:
            pass
    return ""


class ReleaseFiles(object):
    """What the archive an app folder was opened from holds of it (4.0.0): the files this PC took away from the folder
    since, or keeps locked, are read out of it one by one. `files` is {path inside the app, lower case: (path inside
    the app, size)} - empty when there is no such archive beside the folder any more."""

    def __init__(self, folder):
        import zipfile
        self.files, self._names, self._z = {}, {}, None
        arc = archive_of_folder(folder)
        plan = zip_plan(arc) if arc else {}
        root = str(plan.get("app_root") or "")
        if plan.get("kind") != "app" or not root:
            return
        try:
            self._z = zipfile.ZipFile(arc)
            for i in self._z.infolist():
                nn = i.filename.replace("\\", "/")
                tail = nn[len(root) + 1:]
                if nn.endswith("/") or not nn.startswith(root + "/") or \
                        any(x in ("", ".", "..") or ":" in x for x in tail.split("/")):
                    continue
                self.files[tail.lower()] = (tail, i.file_size)
                self._names[tail.lower()] = i
        except Exception as e:                                       # noqa: BLE001 - then nothing is known
            print("[payloads] %s cannot be read: %s" % (os.path.basename(arc), e))
            self.close()

    def gone(self, folder):
        """The paths of the release's files which are not in the folder any more."""
        return [tail for tail, _n in self.files.values() if not os.path.exists(os.path.join(folder, *tail.split("/")))]

    def open(self, tail):
        return self._z.open(self._names[tail.lower()])

    def close(self):
        z, self._z, self.files = self._z, None, {}
        if z is not None:
            z.close()


UNPACKED_NOTE = "mutant-unpacked.json"   # which archive on another drive this folder's items came out of


def note_unpacked(gdir, made, archive):
    """Record, beside what an archive ON ANOTHER DRIVE was opened into, that archive's sha256 - best
    effort, and asked first like every note (CONTRACT C0.2, C5). {name in lower case: sha256}, an entry
    for a name replaced by the next archive opened over it."""
    path = os.path.join(gdir, UNPACKED_NOTE)
    try:
        pcfolders.guard_write(path, None, "write")
    except pcfolders.RealRootRefused as e:
        print("[payloads] %s" % e)
        return False
    if _read_only_refused(path, "write"):
        return False
    names = [str(m).replace("\\", "/") for m in made or [] if "/" not in str(m).replace("\\", "/")]
    if not names:
        return False
    try:
        got = read_unpacked_note(gdir)
        sha = sha256_cached(archive)
        got.update((m.lower(), sha) for m in names)
        with io.open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps({"from": got}, indent=1, sort_keys=True))
        return True
    except OSError:
        return False


def read_unpacked_note(gdir):
    """What note_unpacked() wrote in this folder ({name: archive's sha256}), or {}."""
    try:
        with io.open(os.path.join(gdir, UNPACKED_NOTE), encoding="utf-8") as f:
            d = (json.load(f) or {}).get("from")
        return dict((str(k).lower(), _sha_of(v)) for k, v in d.items() if _sha_of(v))
    except Exception:
        return {}


def _older_archive(src, app_dir):
    """(the archive's version, the app folder's) when the archive is the OLDER one, else None: by the two
    param.json's contentVersion, and - for an app whose own number never moves - by the number in the
    archive's name against the release the folder was opened from."""
    pj = folder_app(app_dir) if os.path.isdir(app_dir) else None
    if not pj:
        return None
    for a, b in ((zip_app(src)[1], str(pj.get("contentVersion") or pj.get("masterVersion") or "")),
                 (version_from_name(os.path.basename(src)), read_release_note(app_dir))):
        if a and b and version_cmp(a, b) == -1:
            return a, b
    return None


# AN ARCHIVE OF MANY FILES IS OPENED BY SEVERAL WORKERS AT ONCE (4.0.4). One at a time, an archive's files spent their
# time in zlib, in creating each file and in closing it, and all three let other threads run: measured on a 16-thread
# laptop, PC5's 5,119 files (924 MB) took 5.7 s and with four workers 2.1 s; PS5X360's 658 took 0.97 s and 0.35 s.
# Past four the gain is small (1.9 s with eight), so four it is, or fewer on a PC with fewer processors. The workers
# write the very files the one-at-a-time loop writes, into the same staging tree, before anything is moved into place
# - and an archive whose names could land two of its files on one path of this PC is opened by that loop, as before.
UNPACK_WORKERS = 4
UNPACK_BUF = 4 << 20             # read and written 4 MiB at a time: a big member inflates 10 % faster than at 1 MiB
_BAD_PART = re.compile(r'[\x00-\x1f\x7f<>:"/\\|?*]')
_DEVICES = frozenset(["con", "prn", "aux", "nul", "conin$", "conout$", "clock$"]
                     + [d + c for d in ("com", "lpt") for c in u"0123456789\u00b9\u00b2\u00b3"])


def _plain_part(p):
    """Is this one component of a name inside an archive a name that only its own spelling reaches on this PC? None of
    the characters Windows refuses or reads as a stream; not ending in a dot or a space (Windows drops them); no
    device name; and no tilde where it could be another file's short 8.3 name. Any other component makes the archive
    the one-at-a-time loop's."""
    if not p or p in (".", "..") or p[-1] in ". " or _BAD_PART.search(p):
        return False
    if p.split(".", 1)[0].rstrip(" ").lower() in _DEVICES:
        return False
    if "~" in p and " " not in p:
        stem, _dot, ext = p.rpartition(".") if "." in p else (p, "", "")
        if len(stem) <= 8 and len(ext) <= 3:
            return False
    return True


def _path_key(p):
    """One spelling for every name of one file. NTFS compares names through an upper-case table, and the case
    mappings Unicode has only ever grown, so upper() joins every pair of names NTFS takes as one - and some it does
    not (ß and ss), which only sends such an archive to the one-at-a-time loop."""
    return os.path.normcase(p).upper()


def _unpack_jobs(names, wanted, staging):
    """What unpack_zip's one-at-a-time loop writes for these members (`names`, in the archive's order) and `wanted`
    ([(prefix inside the archive, folder under staging)]): ([(folder, how many of the files that loop writes before
    it makes that folder)], [(member, path)]), each in the order that loop meets them - or None when the workers may
    not take it: a name that is not plain (_plain_part), two members that land on one path, or a file where a folder
    goes (a folder the archive names, any folder above one, any folder above a file). That loop then opens it,
    exactly as it always did."""
    dirs, files, fkeys, dkeys = [], [], set(), set()
    for prefix, rel in wanted:
        base = os.path.join(staging, rel)
        pre = (prefix + "/") if prefix else ""
        rparts = rel.replace("\\", "/").split("/")
        for n in names:
            nn = n.replace("\\", "/")
            if not nn.startswith(pre):
                continue
            tail = nn[len(pre):]
            if not tail:
                continue
            parts = tail.rstrip("/").split("/")
            if not all(_plain_part(x) for x in parts + rparts):
                return None
            dst = os.path.join(base, *parts)
            key = _path_key(dst)
            if nn.endswith("/"):
                dd = dst
                dirs.append((dd, len(files)))
            else:
                if key in fkeys:
                    return None
                fkeys.add(key)
                dd = os.path.dirname(dst)
                dirs.append((dd, len(files)))             # (made before the file is written)
                files.append((n, dst))
            while len(dd) > len(staging):
                dkeys.add(_path_key(dd))
                dd = os.path.dirname(dd)
    return None if fkeys & dkeys else (dirs, files)


def _unpack_parallel(src, infos, dirs, files, workers, own=None):
    """Write `files` ([(member, path)]) out of the archive at `src` with `workers` threads, each reading the archive
    through its own handle; the folders first (`dirs`: [(folder, how many of `files` the loop writes before it)]).
    Members of a megabyte or more go first, the biggest first (one big member last is a tail with one worker at
    work), the rest in the archive's order, so the reads stay near each other.

    WHAT FAILS IS WHAT THE ONE-AT-A-TIME LOOP MEETS FIRST. After a failure the workers still write every file that
    loop writes before it and start none it never reaches, so the failure raised is the first in that loop's order
    - a folder that cannot be made included - whichever worker met which first. A worker that cannot open the
    archive leaves its share to the others, and what no worker took (none could start, none could open it) this
    thread writes, through `own` - the caller's handle - when it is given. Every worker has stopped before this
    returns or raises: nothing writes into the staging tree after it."""
    import shutil
    import zipfile
    errs = []                    # [(where the loop meets it, error)]: file i at i, a folder made before file m at m - 0.5
    bound = [len(files)]         # no file from this one on is started: the loop never reaches it
    made = set()
    for d, before in dirs:
        k = os.path.normcase(d)
        if k in made:
            continue
        try:
            if not os.path.isdir(d):
                os.makedirs(d)
        except Exception as e:                                       # noqa: BLE001 - raised again below
            errs.append((before - 0.5, e))
            bound[0] = before
            break
        made.add(k)
    size = lambda i: int(getattr(infos.get(files[i][0]), "compress_size", 0) or 0)   # noqa: E731
    big = sorted((i for i in range(len(files)) if size(i) >= (1 << 20)), key=lambda i: (-size(i), i))
    order = big + [i for i in range(len(files)) if size(i) < (1 << 20)]
    lock, at, stop = threading.Lock(), [0], [False]

    def take():
        with lock:
            while at[0] < len(order) and order[at[0]] >= bound[0]:
                at[0] += 1                                   # (past the first failure: the loop never got there)
            if stop[0] or at[0] >= len(order):
                return -1
            at[0] += 1
            return order[at[0] - 1]

    def run(zz):
        while True:
            i = take()
            if i < 0:
                return
            n, dst = files[i]
            try:
                with zz.open(n) as fh, io.open(dst, "wb") as out:
                    shutil.copyfileobj(fh, out, UNPACK_BUF)
            except BaseException as e:                               # noqa: BLE001 - raised again below
                with lock:
                    errs.append((i, e))
                    bound[0] = min(bound[0], i)
                    if not isinstance(e, Exception):
                        stop[0] = True                               # (no file's failure: everything stops)

    def work():
        try:
            zz = zipfile.ZipFile(src)
        except Exception:                                            # noqa: BLE001 - its share is the others'
            return
        with zz:
            run(zz)

    def left():
        with lock:
            return not stop[0] and any(i < bound[0] for i in order[at[0]:])
    ts = []
    for k in range(workers if bound[0] else 0):
        t = threading.Thread(target=work, name="unpack-%d" % k, daemon=True)
        try:
            t.start()
        except RuntimeError:
            break                                                    # (a thread that cannot start: its share too)
        ts.append(t)
    try:
        for t in ts:
            while t.is_alive():
                t.join(0.5)
        if left():
            if own is not None:
                run(own)
            else:
                with zipfile.ZipFile(src) as zz:
                    run(zz)
    finally:
        stop[0] = True
        for t in ts:
            t.join()
    if errs:
        # (an interrupt before any file's failure; then the first failure in the loop's order)
        raise min(errs, key=lambda x: (isinstance(x[1], Exception), x[0]))[1]


def unpack_zip(cfg, item, log=None, tag="", repo="", sha="", older=False):
    """Open a downloaded archive into what the console lane actually takes.

    `tag` and `repo` are what the release resolution already knows and the folder cannot work out
    for itself; they are written inside the app folder so the update lane has something it can
    actually compare next time. Opening an archive nobody downloaded through us passes neither, and
    the folder then honestly reports no release.

    Returns (ok, message, info). The archive itself is kept, renamed so no scanner branch matches
    it again - this app does not delete the owner's downloads, and the renamed copy is also the
    record of what was opened.

    AN ARCHIVE OLDER THAN THE APP IT WOULD REPLACE IS ASKED ABOUT (4.0.0): an Install of one - never an
    Update, which names its release - is answered with the two versions (needs_confirm in `info`), and only a
    press that says yes to the older one (`older`) opens it. An old archive left on another drive is a tile of
    its own, and one press of it put the app back. Nothing remembers that it has asked: the next press may be
    another window's, or one made long after the question was read.
    """
    import shutil
    import zipfile
    say = log or (lambda m: None)
    src = local_path(cfg, item)
    if not src or not os.path.isfile(src):
        return False, "That archive is not on this PC.", {}
    if not src.lower().endswith(".zip"):
        return False, "That is not an archive.", {}
    gdir = os.path.dirname(src)
    # AN ARCHIVE ON ANOTHER DRIVE IS READ THERE AND OPENED INTO THE MAIN FOLDER (CONTRACT C5): that
    # drive's folder is read only, so the app folder, its notes and the staging tree go to the same
    # place under the main root, and the archive itself is left exactly as it is (no rename).
    on_other_drive = bool((item or {}).get("root_id")) or bool(read_only_root_of(src))
    if on_other_drive:
        gdir = write_folder(cfg, item)
        if not gdir:                             # (a game's mod while the main move waits: write_root)
            return False, (pcfolders.MOVE_WAITS_SENTENCE if pcfolders.main_move_waits(cfg)
                           else "There is no recorded place for that file."), {}
    if (item or {}).get("pack_refused"):
        return False, PACK_REFUSED, {}           # see _pack_ours: not opened, not renamed, not sent
    plan = zip_plan(src, pack_dir=(item or {}).get("pack_dir"))
    if plan["kind"] == "pack":
        # A DATA PACK GOES ON THE CONSOLE AS THE ARCHIVE IT IS (CONTRACT E7.12): the console opens it over the
        # folder it replaces, all of it or nothing. Opened here, the archive would be renamed away and
        # the files would lie in _extras, which nothing sends for a pack.
        plan["made"] = []
        if not plan["ok"]:
            return False, plan["why"], plan
        return True, "%s is ready to send." % ((item or {}).get("title") or os.path.basename(src)), plan
    if not plan.get("ok"):
        return False, "Nothing recognisable inside: %s." % (plan.get("why") or "unknown shape"), plan

    # ASKED FIRST, ONCE, FOR THE WHOLE FOLDER (CONTRACT C0.2). Everything this writes lives in the
    # archive's own folder: the staging tree, the app folder and the _extras trees it becomes, the
    # release note, the extras note, and the archive's own rename to *.zip.unpacked. A test or a run
    # from source is refused before the first of them, so nothing is left half-opened.
    try:
        pcfolders.guard_write(os.path.join(gdir, ".unpack-%d" % os.getpid()), cfg, "unpack into")
    except pcfolders.RealRootRefused as e:
        say("[payloads] %s" % e)
        return False, refused_sentence((item or {}).get("title") or os.path.basename(src)), plan

    if plan["kind"] == "app" and not (tag or sha or older):
        two = _older_archive(src, os.path.join(gdir, plan.get("tid")
                                               or os.path.basename(plan.get("app_root") or "")))
        if two:
            plan["needs_confirm"] = True
            return False, ("%s is %s and the app here is %s. Press again to put the older one in its place."
                           % (os.path.basename(src), two[0], two[1])), plan
    staging = os.path.join(gdir, ".unpack-%d" % os.getpid())
    shutil.rmtree(staging, ignore_errors=True)
    made = []
    packed = False
    try:
        os.makedirs(staging)
        with zipfile.ZipFile(src) as z:
            packed = z.comment == PACKED_MARK
            if plan["kind"] == "pkg":
                # Flattened: a package's own name is its identity, and the folder it sat in inside
                # the archive tells a reader nothing.
                for n in plan["pkgs"]:
                    with z.open(n) as fh, io.open(os.path.join(staging,
                                                               os.path.basename(n)), "wb") as out:
                        shutil.copyfileobj(fh, out, UNPACK_BUF)
                for n in sorted(os.listdir(staging)):
                    _replace_file(os.path.join(gdir, n), os.path.join(staging, n))
                    made.append(n)
            else:
                wanted = []
                app = plan.get("app_root") or ""
                tid = plan.get("tid") or (app.rsplit("/", 1)[-1] if app else "")
                dests = {}
                if app:
                    wanted.append((app, tid or os.path.basename(app)))
                for d in plan.get("data_roots") or []:
                    wanted.append((d, os.path.join(EXTRAS_DIR, d.rsplit("/", 1)[-1])))
                if not wanted:
                    wanted.append(("", EXTRAS_DIR))       # a bare data drop
                # (4.0.4) SEVERAL WORKERS FOR AN ARCHIVE OF MANY FILES (_unpack_parallel): the files this loop
                # writes, into the same tree. The loop itself opens one they may not take (_unpack_jobs), and
                # opens everything on a PC with a single processor.
                jobs = _unpack_jobs(z.namelist(), wanted, staging)
                workers = min(UNPACK_WORKERS, os.cpu_count() or 1, len(jobs[1])) if jobs else 0
                if workers >= 2:
                    _unpack_parallel(src, dict((i.filename, i) for i in z.infolist()), jobs[0], jobs[1], workers,
                                     own=z)
                    for prefix, rel in wanted:
                        dests[rel.replace("\\", "/")] = prefix
                for prefix, rel in ([] if workers >= 2 else wanted):
                    base = os.path.join(staging, rel)
                    pre = (prefix + "/") if prefix else ""
                    for n in z.namelist():
                        nn = n.replace("\\", "/")
                        if not nn.startswith(pre):
                            continue
                        tail = nn[len(pre):]
                        if not tail:
                            continue
                        dst = os.path.join(base, *tail.rstrip("/").split("/"))
                        # AN EMPTY FOLDER IN THE ARCHIVE IS STILL AN INSTRUCTION. PS5SX2 ships
                        # PCSX2/bios/ and PCSX2/games/ with nothing in them: that is where the
                        # owner's BIOS dump and discs go, and an emulator that finds no such folder
                        # reports a broken install rather than an empty library.
                        if nn.endswith("/"):
                            if not os.path.isdir(dst):
                                os.makedirs(dst)
                            continue
                        dd = os.path.dirname(dst)
                        if dd and not os.path.isdir(dd):
                            os.makedirs(dd)
                        with z.open(n) as fh, io.open(dst, "wb") as out:
                            shutil.copyfileobj(fh, out, UNPACK_BUF)
                    dests[rel.replace("\\", "/")] = prefix
                for _prefix, rel in wanted:
                    # Only the APP keeps what was inside it. The trees under _extras are this
                    # app's own staging copies of an archive's defaults, and are replaced whole.
                    _replace_dir(os.path.join(gdir, rel), os.path.join(staging, rel),
                                 keep_extra=bool(app) and rel == (tid or os.path.basename(app)))
                    made.append(rel.replace("\\", "/"))
                    if tag and app and rel == (tid or os.path.basename(app)):
                        write_release_note(os.path.join(gdir, rel), tag, repo,
                                           os.path.basename(src), sha=sha)
                        # THE APP'S eboot.bin IS NAMED BY ITS BYTES TOO (B2): a console that hashes
                        # it (apps_fp) can then be told which release it is (A9), and so can a
                        # console with no PC once the next build ships the table.
                        _eb = os.path.join(gdir, rel, "eboot.bin")
                        if os.path.isfile(_eb):
                            try:
                                # (4.0.4: remembered - the panel asks for the same digest of it next)
                                remember_version({"sha256": sha256_cached(_eb)}, tag, repo,
                                                 "%s/eboot.bin" % (tid or rel))
                            except Exception:
                                pass
                # WHERE EACH DATA TREE GOES ON THE CONSOLE, in the upstream's own words, carried in
                # the curated entry. No path is invented here: an entry that does not say gets a
                # note with no destination and the panel says the files are on this PC and nothing
                # more. Written AFTER the move, into the folder that survived it: a note written in
                # the staging tree sat in the one directory _replace_dir never moved (it moves the
                # trees inside _extras, not _extras itself), so it was deleted with the staging area
                # and every unpack reported an extras folder with no note in it.
                dmap = {}
                for name, where in ((item.get("data_dirs") or {}).items()):
                    dmap[str(name)] = str(where)
                ex = os.path.join(gdir, EXTRAS_DIR)
                if os.path.isdir(ex):
                    note = {"from": os.path.basename(src), "dirs": {}}
                    for n in sorted(os.listdir(ex)):
                        if n == EXTRAS_NOTE:
                            continue
                        note["dirs"][n] = dmap.get(n, "")
                    with io.open(os.path.join(ex, EXTRAS_NOTE), "w", encoding="utf-8") as f:
                        f.write(json.dumps(note, indent=1, sort_keys=True))
    except Exception as e:
        shutil.rmtree(staging, ignore_errors=True)
        return False, "The archive did not open (%s)." % e.__class__.__name__, plan
    shutil.rmtree(staging, ignore_errors=True)

    # THE ARCHIVE IS KEPT. Renaming it is what stops the scan offering it as an inert .zip item
    # beside the folder it just became - two entries for one thing, one of them unusable.
    # Never on another drive (CONTRACT C5): that folder is read only, the archive stays as it is.
    kept = src + UNPACKED_SUFFIX
    try:
        if not on_other_drive and packed:
            os.remove(src)                       # (a second, uncompressed copy of the app nobody downloaded)
        elif not on_other_drive:
            if os.path.exists(kept):
                os.remove(kept)
            os.rename(src, kept)
            sha256_moved(src, kept)              # (4.0.4: its digest goes with it - it is read whole otherwise)
    except OSError:
        pass
    if on_other_drive:
        # ...so what came out of it says which bytes it came out of: mark_opened() reads that and the
        # archive's row goes the way a renamed one's does.
        note_unpacked(gdir, made, src)
    say("[payloads] unpacked %s -> %s" % (os.path.basename(src), ", ".join(made)))
    plan["made"] = made
    what = "the app folder" if plan["kind"] == "app" else (
        "the package" if plan["kind"] == "pkg" else "the files")
    extra = ""
    if len(made) > 1:
        extra = " and %d set%s of files beside it" % (len(made) - 1, "" if len(made) == 2 else "s")
    return True, "Opened %s%s." % (what, extra), plan


def extras_for(cfg, item):
    """The data trees unpacked beside this app, and where each belongs on the console.

    Read from the note unpack_zip() left in _extras/, so the destination is whatever the upstream
    said at the time rather than something inferred here. A tree with no recorded destination is
    returned with an empty one: the panel says the files are on this PC and stops, because putting
    somebody's emulator data in a guessed directory is worse than not putting it anywhere.
    """
    rel = item.get("path") or ""
    if not rel:
        return []
    root = item_root(cfg, item)               # its own drive's folder when it is held there (C5)
    if not root:
        return []
    gdir = os.path.dirname(os.path.join(root, *rel.split("/")))
    ex = os.path.join(gdir, EXTRAS_DIR)
    note = os.path.join(ex, EXTRAS_NOTE)
    if not os.path.isfile(note):
        return []
    try:
        with io.open(note, encoding="utf-8") as f:
            doc = json.load(f)
    except Exception:
        return []
    out = []
    for name, dest in sorted((doc.get("dirs") or {}).items()):
        d = os.path.join(ex, name)
        if os.path.isdir(d):
            nfiles, total = dir_stats(d)
            out.append({"name": name, "local": d, "dest": str(dest or ""),
                        "files": nfiles, "size": total})
    return out


def send_extras(bridge, cfg, item, log=None, dry_run=False):
    """Copy those trees to the console, creating nothing that is already there.

    `dry_run` reports what this WOULD copy and touches nothing. It is not a nicety: /api/install
    grew a dry run because a two-console test suite installed real games on the owner's console,
    and this step runs BEFORE that route is reached - so for one build "ask what it would do"
    answered by writing 56 files into /data/PCSX2. Measured, on the owner's PS5.

    NOTHING IS OVERWRITTEN. What ships in PS5SX2's PCSX2/ folder is a set of DEFAULTS - gs.ini, the
    per-game .ini files, the renderer flags - and after the first run they are the owner's tuned
    settings. An update that copied them back over the top would quietly undo every change they had
    made, so a file that exists on the console is left exactly as it is and only what is missing is
    written. The empty folders in the archive (bios/, games/) are created, because that is where the
    owner's own BIOS dump and discs go and an emulator that finds no such folder says it is broken.
    """
    say = log or (lambda m: None)
    trees = extras_for(cfg, item)
    if not trees:
        return True, "", 0
    if dry_run:
        said = ["%d %s file(s) would go to %s" % (t["files"], t["name"], t["dest"])
                for t in trees if t["dest"]]
        return True, ("; ".join(said) + "." if said else ""), 0
    wrote = skipped = 0
    placed = []
    for t in trees:
        dest = t["dest"].rstrip("/")
        if not dest:
            continue
        for dp, dn, fn in os.walk(t["local"]):
            sub = os.path.relpath(dp, t["local"]).replace("\\", "/")
            rdir = dest if sub in (".", "") else "%s/%s" % (dest, sub)
            # ONE LISTING PER DIRECTORY, not one per file. console_file_size() asks for the parent
            # directory every time it is called, so using it here would have cost a round trip per
            # file - 60 of them for PCSX2, each with its own timeout.
            try:
                rows = bridge.fs_list(rdir, timeout=15) or []
            except Exception:
                rows = []
            have = set(str(e.get("name") or "") for e in rows if not e.get("dir"))
            if not rows:
                try:
                    bridge.fs_mkdir(rdir, timeout=15)
                except Exception:
                    pass
            for d in dn:                     # bios/ and games/ ship empty and must still exist
                try:
                    bridge.fs_mkdir("%s/%s" % (rdir, d), timeout=15)
                except Exception:
                    pass
            for f in sorted(fn):
                if f in have:
                    skipped += 1
                    continue
                lp = os.path.join(dp, f)
                try:
                    size = os.path.getsize(lp)
                    with io.open(lp, "rb") as fh:
                        ok = bridge.fs_write("%s/%s" % (rdir, f), fh, size=size, timeout=300)
                except Exception:
                    ok = False
                if ok:
                    wrote += 1
                else:
                    _why = refusal_text(ok)
                    return False, ("%s could not be copied to %s.%s"
                                   % (f, rdir, (" " + _why) if _why else "")), wrote
        placed.append("%s -> %s" % (t["name"], dest))
    if not placed:
        return True, "", 0
    say("[payloads] extras: %s (%d written, %d already there)"
        % ("; ".join(placed), wrote, skipped))
    if not wrote:
        return True, "Its %s files were already on the console." % trees[0]["name"], 0
    return True, "Put %d %s file(s) in %s." % (wrote, trees[0]["name"],
                                               trees[0]["dest"]), wrote


# --------------------------------------------------------------------------- #
# one named file, one line, one helper: the small things an app needs beside it #
# --------------------------------------------------------------------------- #
DATA_FILE_MAX = 8 << 20          # a list of links is a few hundred KB; this is a backstop


def _console_has(bridge, path, timeout=15):
    """Is this exact file on the console? (True/False, size) or (None, 0) when it could not say.

    THREE ANSWERS, BECAUSE "COULD NOT ASK" IS NOT "IS NOT THERE". Both of the things that depend on
    this either create a file or leave one alone, and reading a console that did not answer as
    "nothing there" would write over somebody's own file the moment it came back.

    The NAME IS COMPARED EXACTLY. These consoles' filesystems are case-sensitive and the programs
    reading these files open one spelling: FPKGi opens GAMES.json and ignores games.json, measured.
    """
    parent, _, name = str(path).rpartition("/")
    try:
        rows = bridge.fs_list(parent or "/", timeout=timeout)
    except Exception:
        rows = None
    if rows is None:
        # A directory that is not there and a console that is not answering look the same from
        # here, so ask about a directory that is always there.
        try:
            alive = bridge.fs_list("/data", timeout=timeout)
        except Exception:
            alive = None
        return (False, 0) if alive is not None else (None, 0)
    for e in rows:
        if str(e.get("name") or "") == name and not e.get("dir"):
            try:
                return True, int(e.get("size") or 0)
            except (TypeError, ValueError):
                return True, 0
    return False, 0


def _data_dest_ok(dest):
    """Only ever a file under /data, by a path that says exactly where it is going."""
    d = str(dest or "")
    return (d.startswith("/data/") and ".." not in d.split("/") and not d.endswith("/")
            and "\\" not in d and "\n" not in d and "\r" not in d)


def owner_data_file(cfg, item, name):
    """The owner's own copy of a `data_files` entry: the file of that name BESIDE the package.

    Matched without regard to case, because Windows has none and the owner may have typed it
    either way; the name it is written under on the console always comes from the catalogue.

    IT IS READ FROM THE OWNER'S FOLDER AT THE MOMENT IT IS SENT AND GOES NOWHERE ELSE. Not into the
    catalogue, not into a build, not into the serve registry: scan_group has no branch for it, and
    that is deliberate. What such a file holds is the owner's business.

    `in` on the entry names the folder beside the package that it lies in: webrender.cfg is written by the program in
    LeonidaWebServer, on the user's PC.
    """
    src = local_path(cfg, item)
    dirs, ours = [os.path.dirname(src) if src else ""], None
    spec = (item or {}).get("data_files")
    sub = str(((spec if isinstance(spec, dict) else {}).get(name) or {}).get("in") or "")
    if is_carried(item):
        # ITS OWN FOLDER FIRST (carried_home), then beside the ELF - and there only a file that is recognisably this one:
        # every mod with a menu has a language.json.
        dirs = [carried_home(cfg, item)] + dirs + [write_folder(cfg, item)]
        box = carried_path(item.get("bundled_with"))
        ours = None if sub else (_json_object(_bytes_of(os.path.join(box, str(name)))) if box else None) or {}
    for gdir in dirs:
        gdir = os.path.join(gdir, sub) if gdir and sub else gdir
        try:
            for n in (os.listdir(gdir) if gdir else ()):
                p = os.path.join(gdir, n)
                if n.lower() == str(name).lower() and os.path.isfile(p) and (
                        ours is None or _named_after(gdir, item) or _mostly_of(_json_object(_bytes_of(p)), ours)):
                    return p
        except OSError:
            pass
    return None


def _mostly_of(doc, ours):
    """Are at least half the texts of this file the release's? Some are always others: an older version's, a newer one's."""
    return bool(doc) and 2 * sum(1 for k in doc if k in ours) >= len(doc)


def _filled(v):
    return v is not None and v != ""


def _typed(doc):
    """What somebody has written into such a file: its filled values, without the notes of its makers (their keys start
    with "_", and the program reads none of them)."""
    return dict((k, v) for k, v in (doc or {}).items() if _filled(v) and not str(k).startswith("_"))


def merge_filled(template, console, mine=None):
    """THE FILE A USER FILLS IN, BROUGHT TO A NEW VERSION (4.0.0; curated `merge`: "filled"). Three flat JSON
    objects in, one out; nothing is read or written here. An empty value ("") is a gap, anything else is
    filled - a single space is somebody's choice.

        a text of the new version      the console's value when it is filled, else this PC's, else the
                                       template's own; in the template's order
        any other the console has      kept, filled or not: an empty one is a text still to be translated
                                       when that file is the newer version's, and nobody here can tell
        one only this PC's file has    kept when it is filled
        a note of its makers ("_2_how")   the new version's: an older one says where the file went then

    So no text of the console's file ever goes, a filled value is never replaced by an empty one, the console's
    is never replaced at all, and doing it twice changes nothing."""
    t, c, m = template or {}, console or {}, mine or {}
    out = {}
    for k, v in list(t.items()) + list(c.items()):
        if k not in out:
            out[k] = (t[k] if _filled(t.get(k)) and str(k).startswith("_") else
                      c[k] if _filled(c.get(k)) else m[k] if _filled(m.get(k)) else v)
    for k, v in m.items():
        if k not in out and _filled(v):
            out[k] = v
    return out


def _json_object(body):
    """The JSON object in `body` (a BOM is not part of it), or None when it is not one."""
    try:
        doc = json.loads(bytes(body).decode("utf-8-sig"))
    except (ValueError, TypeError, RecursionError):
        return None
    return doc if isinstance(doc, dict) else None


def _filled_bytes(doc):
    """A filled-in file as its makers write it: UTF-8, one text a line, two spaces, LF."""
    try:
        return (json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    except UnicodeEncodeError:                           # half a character, written as an escape
        return (json.dumps(doc, indent=2) + "\n").encode("ascii")


def _merges(item, name):
    """Is `name` a file the user fills in (a data_files entry that says merge: "filled")?"""
    spec = (item or {}).get("data_files")
    return any(str(k).lower() == str(name).lower() and (v or {}).get("merge") == "filled"
               for k, v in (spec.items() if isinstance(spec, dict) else ()))


def _send_filled(bridge, cfg, item, name, ent, has, dry_run, say):
    """One `merge`: "filled" file of send_data_files: (ok, sentence, wrote). The same on every press - there is no
    second press that replaces it, because what would be lost is hours of somebody's typing.

    WHERE AN EARLIER VERSION READ IT (`was`, 4.0.1) is looked at first, by the payload's own rule: it moves a file it finds
    there over the one in the new place and keeps that one as "<name>.old". So what is filled in there wins over the new
    place's own value, the new place's file is kept under that name first when one of its values is replaced, and once
    the merged one is written and read back the old one is removed (_old_place). A shop older than WAS_SINCE is sent none
    of it (send_data_files)."""
    dest, was = str(ent.get("dest") or ""), str(ent.get("was") or "")
    own, box = owner_data_file(cfg, item, name), carried_path((item or {}).get("bundled_with"))
    empty = os.path.join(box, name) if box else ""
    said, mine, new, old, oldb = [], None, None, {}, None
    try:
        if own and os.path.getsize(own) <= DATA_FILE_MAX:
            with io.open(own, "rb") as f:
                mine = _json_object(f.read())
        if empty and os.path.isfile(empty):
            with io.open(empty, "rb") as f:
                new = _json_object(f.read())
    except OSError:
        pass
    if own and mine is None:
        said.append("Your %s is not valid JSON, so it was not used." % name)

    def on_console(path):
        """(the file there as an object, its bytes) - no object when it is left as it is, and then that is said."""
        try:
            cur = bridge.fs_read(path, timeout=60)
        except Exception:
            cur = None
        if cur is None or len(cur) > DATA_FILE_MAX:
            said.append("The console's %s could not be read, so it was left as it is." % name)
            return None, None
        doc = _json_object(cur)
        if doc is None:
            said.append("The console's %s is not valid JSON, so it was left as it is." % name)
        return doc, cur
    if _data_dest_ok(was):
        at_old, _size = _console_has(bridge, was)
        if at_old is None:
            return False, "The console did not answer, so %s was not checked." % name, 0
        if at_old:
            old, oldb = on_console(was)
            if old is None:
                return False, " ".join(said), 0
            old = _typed(old)
    # WHOSE LIST OF TEXTS IT IS: the app's, for the copy the app brings. A copy of the user's own has a list of its own, or
    # none here: this PC's file is it only when it has a text to fill in that the app's does not. The one the app
    # itself put there is not - it is its own version's, with or without the user's translation in it - and
    # over another version's file it would only add what that one dropped. What is filled in on this PC goes
    # in all the same; and with no file on the console at all, the app's list is better than none.
    lp, src = local_path(cfg, item), seed_source(item)
    if lp and src and sha256_cached(lp) != sha256_cached(src):
        if any(k not in (new or {}) and not _filled(v) for k, v in (mine or {}).items()):
            new = mine
        elif has:
            # (A value that is the release's own, its notes, is nobody's translation.)
            mine = dict((k, v) for k, v in _typed(mine).items() if v != (new or {}).get(k))
            new = {}
    mine = dict(mine or {}, **old) if old else mine          # the console's old file before this PC's
    if new is None and (has or mine is None):
        return not said, " ".join(said), 0
    there, cur = {}, None
    if has:
        there, cur = on_console(dest)
        if there is None:
            return False, " ".join(said), 0
    both = merge_filled(new, dict(there, **old), mine)       # (the old place's filled values over the new place's)
    body, wrote, what = _filled_bytes(both), 0, []
    if not has or both != there:
        if dry_run:
            return not said, " ".join(said + ["%s would be written." % name]), 0
        kept = _keep_aside(bridge, dest, cur) if any(both.get(k) != v for k, v in _typed(there).items()) else ""
        if kept is None:
            said.append("%s could not be kept beside the new one on the console, so nothing was changed." % name)
            return False, " ".join(said), 0
        try:
            done = bridge.fs_write(dest, body, size=len(body), timeout=120)
        except Exception:
            done = False
        if not done:
            why = refusal_text(done)
            said.append("%s could not be written to the console.%s" % (name, (" " + why) if why else ""))
            return False, " ".join(said), 0
        say("[payloads] %s: wrote %s (%d bytes)" % ((item or {}).get("title") or "it", dest, len(body)))
        wrote = 1
        what = ["The console's %s was brought up to date - what it had filled in was kept." % name if has or old else
                "Your %s is on the console." % name if mine and both != new else
                "Its %s is on the console now." % name] + (["The one it replaced is kept beside it as %s." % kept] if kept else [])
    if not dry_run and oldb is not None:
        _old_place(bridge, was, dest, oldb, both, say)
    return not said, " ".join(what + said), wrote


def _keep_aside(bridge, dest, body):
    """The file in the new place, kept beside it before the one from the old place goes over it: under the name the
    payload itself gives one that is in its way ("<name>.old", else .old1, .old2 ...). That name, or None when it could
    not be written."""
    try:
        folder, _s, base = dest.rpartition("/")
        names = set(str(e.get("name") or "") for e in (bridge.fs_list(folder, timeout=15) or []))
        keep = next(n for n in [base + ".old"] + ["%s.old%d" % (base, i) for i in range(1, 1000)] if n not in names)
        return keep if bridge.fs_write(folder + "/" + keep, body, size=len(body), timeout=120) else None
    except Exception:                                    # noqa: BLE001 - not kept is not written over
        return None


# THE FIRST SHOP THAT KNOWS WHERE THE FILE WENT. An older one makes an empty file in the old place at every start of the
# payload when none is there - the payload then moves that one over the translation - and cannot remove the old one.
WAS_SINCE = "4.0.1"


def _shop_of(bridge):
    """The version of our shop that console runs, "" when it cannot be told - for a caller that did not read it from the
    console itself (send_data_files `shop`).

    ASKED ONCE MORE BEFORE IT IS TAKEN FOR AN OLDER ONE. The bridge remembers the console's answer for two minutes
    (Ps5Bridge.SHOP_VER_TTL), and every file written to it renews that - the shop's own new ELF too. So right after the
    shop was updated it still names the one it replaced, while the press, which reads the console itself (moved_refusal),
    has already let the menu go: its translation was refused, and the person told to update a shop that was new."""
    try:
        ver = str(bridge.shop_version() or "")
    except Exception:                                    # noqa: BLE001 - a bridge that cannot say
        return ""
    if shop_knows_moved(ver):
        return ver
    try:
        return str(bridge.shop_version(fresh=True) or "") or ver
    except Exception:                                    # noqa: BLE001 - one that cannot be asked again: what it said
        return ver


def shop_knows_moved(ver):
    """Does a shop of this version know where a file of `data_files` with a `was` went (WAS_SINCE)? Not one that does not
    say which it is."""
    return bool(str(ver or "")) and version_cmp(str(ver), WAS_SINCE) in (0, 1)


def moved_refusal(item, cst, name):
    """NOTHING OF AN ITEM WHOSE FILE MOVED GOES TO A SHOP OLDER THAN WAS_SINCE (4.0.1) - no copy, no start, no data file:
    from then on that shop would make an empty file in the old place before every start, and the payload would move it
    over the translation in the new one. The step that says so, in the words of every other shop that has to be updated
    first (key phb_upd_need_shop_update), or None. `cst` is the console's answer (its `version`); None, a console that did not
    answer, is not judged here."""
    spec = (item or {}).get("data_files")
    if cst is None or not any(isinstance(e, dict) and e.get("was") for e in (spec.values() if isinstance(spec, dict) else ())):
        return None
    if shop_knows_moved(cst.get("version")):
        return None
    msg = NEED_SHOP_FOR_BIN % name
    return {"k": "deliver", "state": "skipped", "why": "need-shop-update", "msg": msg,
            "say": "phb_upd_need_shop_update", "args": {"console": name}}


def _old_place(bridge, was, dest, oldb, both, say):
    """The file an earlier version read, at `was` (`oldb` its bytes), once the new one is written - and READ BACK: until
    what is in the new place is proven to be it, the old one stays. Then it goes."""
    try:
        now = bridge.fs_read(dest, timeout=60)
        if now is None or _json_object(now) != both:
            return
        if bridge.fs_delete(was):
            say("[payloads] %s is now %s" % (was, dest))
    except Exception as e:                               # noqa: BLE001 - both files are there, and the next press does it
        say("[payloads] %s: %r" % (was, e))


def _lines_of(body):
    """{name: value} of a settings file of "name=value" lines."""
    out = {}
    for ln in bytes(body or b"").decode("utf-8", "replace").splitlines():
        k, eq, v = ln.partition("=")
        if eq:
            out[k.strip()] = v.strip()
    return out


def send_data_files(bridge, cfg, item, log=None, dry_run=False, force=False, shop=""):
    """Deliver the named files a homebrew reads beside its own data. Returns (ok, sentence, wrote).

    WHAT THIS IS FOR. FPKGi lists what it can install from /data/FPKGi/ContentJSONs/GAMES.json. The
    owner keeps their own GAMES.json beside the package in their folder, and nothing in this app
    ever carried it across: the PS4 was found holding the 270-byte placeholder FPKGi writes for
    itself on first launch while the owner's list sat on the PC.

    THE RULE, one row per case, for each entry of the item's `data_files`:

        console has          owner's file here    press        what happens
        nothing              yes                  any          the owner's file is written
        nothing              no                   any          `create` is written (an empty, valid one)
        the app's own stock  yes                  any          the owner's file is written
        the app's own stock  no                   any          left alone - as harmless as an empty one
        a real file          yes, same bytes      any          nothing; said so
        a real file          yes, different       first        LEFT ALONE; said so
        a real file          yes, different       again        the owner's file is written
        a real file          no                   any          left alone - `create` never replaces
        any file             (merge: "filled")    any          filled in, never replaced - _send_filled
        one of the same      yes, different       any          this PC's is written: `lines` are what a whole one
          origin (`lines`)                                     says, and the first of them whose it is

    "Stock" is the placeholder the homebrew writes for itself, recognised by `stock` (a marker the
    catalogue records, here the invented host every placeholder row uses) in a file no bigger than
    `stock_max`. It is nobody's data, so replacing it with the owner's is not overwriting anything.

    A FAILURE HERE IS NEVER A FAILED INSTALL. It is a sentence added to the install's answer, and
    `ok` is False only so the caller can word it; nothing above it stops.
    `dry_run` writes nothing - this runs from the same route that had to learn that twice.
    `shop` is the version of our shop the press itself read from the console (its `version`, which moved_refusal
    let through): a file that moved is judged by that, and the bridge is asked (_shop_of) only when none is given -
    right after the shop was updated its answer can still be the one it replaced, or no answer at all.
    """
    say = log or (lambda m: None)
    spec = (item or {}).get("data_files")
    if not isinstance(spec, dict) or not spec or bridge is None:
        return True, "", 0
    title = (item or {}).get("title") or (item or {}).get("id") or "it"
    wrote, said, ok_all = 0, [], True
    for name in sorted(spec):
        ent = spec.get(name) or {}
        dest = str(ent.get("dest") or "")
        if not _data_dest_ok(dest):
            continue                                  # a catalogue mistake; never a guess
        if ent.get("was") and not shop_knows_moved(shop or _shop_of(bridge)):
            # (Every press asks moved_refusal before anything goes; this is for whatever else comes here.)
            ok_all = False
            said.append(NEED_SHOP_FOR_BIN % (getattr(bridge, "name", "") or "console") + ".")
            continue
        has, csize = _console_has(bridge, dest)
        if has is None:
            ok_all = False
            said.append("The console did not answer, so %s was not checked." % name)
            continue
        if ent.get("merge") == "filled":
            _ok, _msg, _n = _send_filled(bridge, cfg, item, name, ent, has, dry_run, say)
            ok_all, wrote = ok_all and _ok, wrote + _n
            if _msg:
                said.append(_msg)
            continue
        own = owner_data_file(cfg, item, name)
        body, what = None, ""
        stock = False
        if has:
            smax = int(ent.get("stock_max") or 0)
            smark = str(ent.get("stock") or "")
            if smark and smax and csize <= smax:
                try:
                    cur = bridge.fs_read(dest, timeout=20)
                except Exception:
                    cur = None
                stock = bool(cur) and smark.encode("utf-8", "replace") in cur
        if own:
            try:
                osize = os.path.getsize(own)
                if osize > DATA_FILE_MAX:
                    raise ValueError("too large")
                with io.open(own, "rb") as f:
                    odata = f.read()
            except Exception:
                ok_all = False
                said.append("Your %s could not be read." % name)
                continue
            # WHAT IT HAS TO BE TO BE WORTH SENDING. The catalogue says which top-level key a
            # valid document carries; a file without it would make the homebrew show an empty or
            # broken list, and the owner would be told it had been delivered.
            need = str(ent.get("json_key") or "")
            if need:
                try:
                    doc = json.loads(odata.decode("utf-8-sig"))
                    if not isinstance(doc, dict) or not isinstance(doc.get(need), dict):
                        raise ValueError("shape")
                except Exception:
                    ok_all = False
                    said.append("Your %s is not a list %s can read, so it was not sent."
                                % (name, title))
                    continue
            # A SETTINGS FILE A PROGRAM ON THIS PC WRITES, AND WRITES AGAIN when this PC's address changes: one that lacks a
            # line is not sent, and the console's is replaced without a word when it is that very program's.
            lines = [str(x) for x in (ent.get("lines") or ())]
            mine = _lines_of(odata) if lines else {}
            if any(not mine.get(x) for x in lines):
                ok_all = False
                said.append("Your %s is not complete, so it was not sent." % name)
                continue
            if has and not stock:
                same, cur = None, None
                if csize == len(odata) or lines:
                    try:
                        cur = bridge.fs_read(dest, timeout=60)
                        same = (cur == odata)
                    except Exception:
                        same = None
                if same:
                    if not lines:
                        said.append("Your %s is already on the console." % name)
                    continue
                if not force and not (lines and _lines_of(cur).get(lines[0]) == mine[lines[0]]):
                    said.append("The console has its own %s, so yours was not sent over it - "
                                "send again to replace it." % name)
                    continue
            body, what = odata, "Your %s is on the console." % name
        elif not has:
            made = ent.get("create")
            if not isinstance(made, str) or not made:
                continue
            body, what = made.encode("utf-8"), "An empty %s was created for it." % name
        else:
            continue                                  # stock or real, and nothing of the owner's
        if dry_run:
            said.append("%s would be written." % name)
            continue
        try:
            done = bridge.fs_write(dest, body, size=len(body), timeout=120)
        except Exception:
            done = False
        if done:
            wrote += 1
            said.append(what)
            say("[payloads] %s: wrote %s (%d bytes)" % (title, dest, len(body)))
        else:
            ok_all = False
            # ...and why, in the console's words when it gave any (a full drive, a folder it
            # does not take) - "could not be written" alone sends a person looking at the wrong
            # thing.
            _why = refusal_text(done)
            said.append("%s could not be written to the console.%s"
                        % (name, (" " + _why) if _why else ""))
    # ...AND THE FOLDERS THE PROGRAM READS THE USER'S OWN FILES FROM (4.0.0, `make_dirs`): made when they are not there,
    # never looked into. Not a word about it - an empty folder is nothing to read about - unless it failed.
    for d in (() if dry_run else ((item or {}).get("make_dirs") or ())):
        try:
            made = _data_dest_ok(d) and bridge.fs_mkdir(d)
        except Exception:
            made = False
        if not made:
            ok_all = False
            said.append("The folder %s could not be made on the console." % str(d).rsplit("/", 1)[-1])
    return ok_all, " ".join(said), wrote


def ensure_console_lines(bridge, item, log=None, dry_run=False):
    """Make sure each line the catalogue names is present in a text file on the console.

    Vita3K is why: its author's instructions are "add PPSA99300 to /data/whitelist.txt, or the
    helper will not answer". That file belongs to another program and may already list other
    titles, so this only ever ADDS a line that is missing - nothing is rewritten, reordered or
    removed, and a file that cannot be read is left exactly as it is.

    LF ONLY, AND THAT IS NOT TIDINESS. The helper's parser accepts a title id followed by end of
    line, a blank or '#', and a carriage return is not in that set: a line written with Windows
    endings is silently not matched, and the only symptom is the app starting shut inside its
    sandbox. So the bytes are built here and never pass through text mode.

    Returns (ok, sentence, added).
    """
    say = log or (lambda m: None)
    spec = (item or {}).get("console_lines")
    if not isinstance(spec, dict) or not spec or bridge is None:
        return True, "", 0
    added, said, ok_all = 0, [], True
    for dest in sorted(spec):
        want = [str(x).strip() for x in (spec.get(dest) or []) if str(x).strip()]
        if not want or not _data_dest_ok(dest):
            continue
        if any(("\n" in w or "\r" in w) for w in want):
            continue
        has, _size = _console_has(bridge, dest)
        if has is None:
            ok_all = False
            said.append("The console did not answer, so %s was not checked." % dest)
            continue
        cur = b""
        if has:
            try:
                cur = bridge.fs_read(dest, timeout=20)
            except Exception:
                cur = None
            if cur is None or len(cur) > (1 << 20):
                ok_all = False
                said.append("%s could not be read, so it was left as it is." % dest)
                continue
        have = set()
        for ln in cur.replace(b"\r", b"\n").split(b"\n"):
            t = ln.split(b"#", 1)[0].strip()
            if t:
                have.add(t.decode("utf-8", "replace").split()[0])
        missing = [w for w in want if w not in have]
        if not missing:
            continue
        if dry_run:
            said.append("%s would be added to %s." % (", ".join(missing), dest))
            continue
        body = cur
        if body and not body.endswith(b"\n"):
            body += b"\n"
        body += b"".join(w.encode("utf-8") + b"\n" for w in missing)
        try:
            done = bridge.fs_write(dest, body, size=len(body), timeout=60)
        except Exception:
            done = False
        if done:
            added += len(missing)
            said.append("Added %s to %s." % (", ".join(missing), dest))
            say("[payloads] %s: %s" % ((item or {}).get("title") or "", said[-1]))
        else:
            ok_all = False
            _why = refusal_text(done)                 # the console's reason, when it gave one
            said.append("%s could not be written.%s" % (dest, (" " + _why) if _why else ""))
    return ok_all, " ".join(said), added


def helper_files(cfg, item):
    """The helper ELFs sitting beside this app in the owner's folder.

    The download lane fetches each curated `extras` entry into the emulator's own folder. The scan
    deliberately does not catalogue them - an .elf under Homebrews/ is somebody's helper, not a
    payload in its own right - and for a long time the comment explaining that said "send_extras
    sends it with its emulator", which it never did: send_extras copies data TREES. The helper
    stayed on the PC, and "the helper has to be running" was unreachable from the panel.
    """
    src = local_path(cfg, item)
    if not src:
        return []
    gdir = os.path.dirname(src)
    out = []
    try:
        names = sorted(os.listdir(gdir))
    except OSError:
        return []
    # WHICH ONES. The names the download lane wrote down for the release in the folder now, when
    # it did - a helper gets renamed upstream (one project's has had three names in eight days)
    # and the old files stay behind in the owner's folder, where this app does not delete them.
    # With no such record, the ones the catalogue's own `extras` describe. An .elf neither of
    # those accounts for is not this app's to move anywhere.
    # ...AND NOT ONE FOR AN APP THAT HAS NO HELPER ANY MORE (4.0.0, CONTRACT E4). XPSemu stopped publishing
    # one at v3; the note of the last Alpha still named helper.elf, and every delivery went on putting
    # that obsolete payload in Payload Manager until the folder was refreshed. An entry that declares
    # no .elf extra has none, whatever the note says.
    needles = [str(e.get("asset") or "").lower() for e in ((item or {}).get("extras") or [])
               if isinstance(e, dict) and not e.get("place")
               and str(e.get("ext") or ".elf").lower() == ".elf"]
    if not needles:
        return []
    noted = read_helper_note(gdir)
    for n in names:
        p = os.path.join(gdir, n)
        if not (n.lower().endswith(".elf") and os.path.isfile(p)) or _working_name(n):
            continue
        if noted:
            if n not in noted:
                continue
        elif not any(nd and nd in n.lower() for nd in needles):
            continue
        try:
            out.append({"name": n, "local": p, "size": os.path.getsize(p)})
        except OSError:
            continue
    return out


HELPERS_NOTE = "mutant-helpers.json"     # which helper files came with the release in this folder


def note_helpers(folder, names, tag=""):
    """Record the helper files a download just brought, beside them. Best effort.

    Asked first, like the release note (CONTRACT C0.2): refused in a test or a run from source."""
    try:
        pcfolders.guard_write(os.path.join(folder, HELPERS_NOTE), None, "write")
    except pcfolders.RealRootRefused as e:
        print("[payloads] %s" % e)
        return False
    if _read_only_refused(os.path.join(folder, HELPERS_NOTE), "write"):      # CONTRACT C5
        return False
    try:
        with io.open(os.path.join(folder, HELPERS_NOTE), "w", encoding="utf-8") as f:
            f.write(json.dumps({"files": sorted(set(names)), "tag": tag or "",
                                "at": int(time.time())}, indent=1, sort_keys=True))
        return True
    except OSError:
        return False


def read_helper_note(folder):
    """The names note_helpers() wrote, or [] - and only the ones that are still there."""
    try:
        with io.open(os.path.join(folder, HELPERS_NOTE), encoding="utf-8") as f:
            doc = json.load(f)
        return [n for n in (doc.get("files") or [])
                if isinstance(n, str) and os.path.isfile(os.path.join(folder, n))]
    except Exception:
        return []


def send_helpers(bridge, cfg, item, log=None, dry_run=False):
    """Put an app's helper ELFs where the console's payload manager lists them. NEVER STARTS ONE.

    A helper is somebody else's payload and several of them do more than their name says - one
    lets a title out of its sandbox, one installs its emulator from the internet every time it is
    sent. Starting it is the owner's decision, made in Payload Manager where they can see what it
    is; what this app owes them is that the file is THERE, under its own name, and a sentence
    saying it has to be started before the emulator.

    PS5: /data/pldmgr/payloads/<name without .elf>/<name>, the layout every other payload
    this app sends uses, with Payload Manager's own metadata file when there is none. A PS4 has no
    folder apps to need a helper; what it has (4.0.0, CONTRACT E5) is an extra with one fixed `place`
    beside a package - see send_ps4_extras().

    Returns (ok, sentence, sent).
    """
    say = log or (lambda m: None)
    if bridge is not None and str((item or {}).get("platform") or "").upper() == "PS4":
        return send_ps4_extras(bridge, cfg, item, log=log, dry_run=dry_run)
    if bridge is None or str((item or {}).get("platform") or "").upper() != "PS5":
        return True, "", 0
    helpers = helper_files(cfg, item)
    if not helpers:
        return True, "", 0
    if dry_run:
        return True, "%s would be put in Payload Manager." % ", ".join(
            h["name"] for h in helpers), 0
    sent, names, failed, whys = 0, [], [], []
    for h in helpers:
        dest, new_slot = ps5_payload_dest_for(bridge, {"file": h["name"]})
        try:
            # Somebody else's file, whose releases change its length - the case a byte count can
            # vouch for. size_can_vouch() answers for the app it belongs to, which is never ours.
            if size_can_vouch(item) and console_file_size(bridge, dest) == h["size"]:
                names.append(h["name"])
                continue
            with io.open(h["local"], "rb") as f:
                done = bridge.fs_write(dest, f, size=h["size"], timeout=300)
        except Exception:
            done = False
        if not done:
            failed.append(h["name"])
            # A helper is often over a megabyte, so the console is asked first and its no comes
            # back with a reason: that reason is the sentence, said once however many it stopped.
            _why = refusal_text(done)
            if _why and _why not in whys:
                whys.append(_why)
            continue
        sent += 1
        names.append(h["name"])
        say("[payloads] helper %s -> %s (%d bytes)" % (h["name"], dest, h["size"]))
        if new_slot:
            pm_slot_meta(bridge, new_slot, os.path.basename(dest), say)
        elif not dest.startswith(PLDMGR_LOCAL + "/"):
            _pldmgr_sidecar(bridge, dest, {"version": ""}, say)
    _said = (" " + " ".join(whys)) if whys else ""
    if failed and not names:
        return False, ("Its helper %s could not be copied to the console.%s"
                       % (", ".join(failed), _said)), 0
    msg = ("%s is in Payload Manager - start it there before the app."
           % ", ".join(names)) if names else ""
    if failed:
        msg += " %s could not be copied.%s" % (", ".join(failed), _said)
    return (not failed), msg.strip(), sent


def send_ps4_extras(bridge, cfg, item, log=None, dry_run=False):
    """Put the files a PS4 package needs beside it at the paths its entry names (4.0.0, CONTRACT E5). NEVER
    STARTS ONE. OneFamily is why: its companion app is a package, and the controller service it talks
    to is onefamily.bin in /data/payloads, which GoldHEN starts at every boot.

    The rule, for each `extras` item with a `place` whose file is beside the package in the folder:
      nothing there                     written;
      the same bytes there              nothing, and not sent again (read back and compared - the
                                        releases of such a file may share one length);
      other bytes, replace_on_update    written over: the service and the app are one release;
      other bytes, without it           left as it is, and said.
    A failure here is a sentence, never a failed install. Returns (ok, sentence, sent)."""
    say = log or (lambda m: None)
    it = item or {}
    if bridge is None or str(it.get("place") or "") or it.get("shape") == "file":
        return True, "", 0                             # a placed item's extras are send_placed's
    sent, said, ok_all = 0, [], True
    for ex, lp in placed_extras(cfg, it):
        name = os.path.basename(lp)
        dest, why = resolve_place(bridge, ex.get("place"))
        if not dest:
            ok_all = False
            said.append("%s was not put on the PS4: %s" % (name, why))
            continue
        has, csize = _console_has(bridge, dest)
        if has is None:
            ok_all = False
            said.append("%s was not put on the PS4: the console did not answer." % name)
            continue
        try:
            with io.open(lp, "rb") as f:
                body = f.read()
        except OSError:
            ok_all = False
            said.append("%s could not be read on this PC." % name)
            continue
        if not body or len(body) > DATA_FILE_MAX:
            continue                                     # a catalogue mistake; never a guess
        if has and csize == len(body):
            try:
                same = bridge.fs_read(dest, timeout=60) == body
            except Exception:
                same = False
            if same:
                continue
        if has and not ex.get("replace_on_update"):
            said.append("%s is already on the PS4 and was left as it is." % name)
            continue
        if dry_run:
            said.append("%s would be put on the PS4." % name)
            continue
        try:
            done = bridge.fs_write(dest, body, size=len(body), timeout=300)
        except Exception:
            done = False
        if not done:
            ok_all = False
            _why = refusal_text(done)
            said.append("%s could not be copied to the PS4.%s" % (name, (" " + _why) if _why else ""))
            continue
        sent += 1
        said.append("%s is on the PS4 too. It was not started." % name)
        say("[payloads] extra %s -> %s (%d bytes)" % (name, dest, len(body)))
    return ok_all, " ".join(said), sent


# --------------------------------------------------------------------------- #
# a file that is PLACED: one fixed path, one exact name                         #
# --------------------------------------------------------------------------- #
def _place_ok(path):
    """A console path this app is willing to write a placed file to."""
    d = str(path or "")
    if not d.startswith("/") or d.endswith("/") or "\\" in d or "\n" in d or "\r" in d:
        return False
    if ".." in d.split("/") or "*" in d:
        return False
    return d.startswith("/data/") or d.startswith("/user/download/")


def resolve_place(bridge, pattern, timeout=15):
    """The real path a `place` pattern names on THIS console, or "" when it names none.

    `?` in the DIRECTORY part stands for exactly one character of a folder that ALREADY EXISTS -
    the YouTube app is PPSA01650, 51 or 52 depending on its region, and the file belongs in
    whichever one this console has. It is matched against a listing, never created: writing a
    data image into a folder for an app that is not installed is how a console ends up with a
    stray 321 MB nobody can find. More than one match is refused for the same reason.
    Returns (path, why) - why is the sentence when path is "".
    """
    pat = str(pattern or "")
    if not _place_ok(pat):
        return "", "That destination is not one this app writes to."
    if "?" not in pat:
        return pat, ""
    parent, _, fname = pat.rpartition("/")
    if "?" in fname or parent.count("/") < 2:
        return "", "That destination is not one this app writes to."
    base, _, leaf = parent.rpartition("/")
    if "?" in base:
        return "", "That destination is not one this app writes to."
    try:
        rows = bridge.fs_list(base, timeout=timeout)
    except Exception:
        rows = None
    if rows is None:
        return "", "The console did not answer."
    rx = re.compile("^" + "".join("." if ch == "?" else re.escape(ch) for ch in leaf) + "$")
    hits = sorted(str(e.get("name") or "") for e in rows
                  if e.get("dir") and rx.match(str(e.get("name") or "")))
    if not hits:
        return "", "The app it belongs to is not installed on this console."
    if len(hits) > 1:
        return "", "More than one folder matches (%s), so nothing was written." % ", ".join(hits)
    return "%s/%s/%s" % (base, hits[0], fname), ""


def placed_extras(cfg, item):
    """The files beside a placed item that its `extras` say are placed too: [(spec, local path)]."""
    src = local_path(cfg, item)
    if not src:
        return []
    gdir = os.path.dirname(src)
    try:
        names = sorted(os.listdir(gdir))
    except OSError:
        return []
    out = []
    for ex in ((item or {}).get("extras") or []):
        if not ex.get("place"):
            continue
        ext = str(ex.get("ext") or "").lower()
        needle = str(ex.get("asset") or "").lower()
        for n in names:
            low = n.lower()
            if _working_name(low) or not (ext and needle and low.endswith(ext) and needle in low):
                continue
            out.append((ex, os.path.join(gdir, n)))
            break
    return out


def send_placed(bridge, cfg, item, log=None, dry_run=False, force=False):
    """Write a placed item's files to the paths its entry names. Returns (ok, sentence).

    THE MAIN FILE IS ALWAYS WRITTEN: it is the small one, the program it belongs to consumes it
    and removes it, and sending it twice costs nothing.

    AN EXTRA THAT IS ALREADY THERE IS LEFT ALONE unless this is the deliberate second press
    (`force`). The one extra that exists today is a whole data image for another app - replacing
    it is an install, not a refresh, and its length is the same in every release, so there is no
    way to tell from outside whether the copy in place is older. That is the owner's call, said in
    a sentence, and the choice row already asks twice for anything on the jailbreak layer.
    """
    say = log or (lambda m: None)
    title = (item or {}).get("title") or (item or {}).get("id") or "it"
    src = local_path(cfg, item)
    if not src or not os.path.isfile(src):
        return False, "%s is not on this PC." % title
    dest, why = resolve_place(bridge, (item or {}).get("place"))
    if not dest:
        return False, why
    jobs = [(dest, src, True)]
    notes = []
    for ex, lp in placed_extras(cfg, item):
        d2, why2 = resolve_place(bridge, ex.get("place"))
        if not d2:
            notes.append("%s was not placed: %s" % (os.path.basename(lp), why2))
            continue
        has, _sz = _console_has(bridge, d2)
        if has is None:
            notes.append("%s was not placed: the console did not answer." % os.path.basename(lp))
            continue
        if has and not force:
            notes.append("%s is already on the console and was left as it is - send again to "
                         "replace it." % os.path.basename(lp))
            continue
        jobs.append((d2, lp, False))
    if dry_run:
        return True, "%s would be written to %s." % (title, ", ".join(j[0] for j in jobs))
    done = []
    for d, lp, is_main in jobs:
        try:
            size = os.path.getsize(lp)
            with io.open(lp, "rb") as f:
                ok = bridge.fs_write(d, f, size=size, timeout=3600)
        except Exception as e:
            ok = False
            say("[payloads] %s -> %s failed: %r" % (lp, d, e))
        if not ok:
            _why = refusal_text(ok)
            if is_main:
                return False, ("The console did not take %s. %s" % (os.path.basename(lp), _why)
                               if _why else "The console did not take %s." % os.path.basename(lp))
            notes.append(("%s could not be written. %s" % (os.path.basename(lp), _why)) if _why
                         else "%s could not be written." % os.path.basename(lp))
            continue
        done.append(d)
        say("[payloads] placed %s -> %s (%d bytes)" % (os.path.basename(lp), d, size))
    msg = "%s is on the console (%s)." % (title, ", ".join(done))
    if notes:
        msg += " " + " ".join(notes)
    return True, msg


def remember_version(item, tag, repo, asset_name, root=None, fw_range=None):
    """Write a proven version into assets/payloads/known-versions.json.

    Best effort and never fatal: this runs inside a request the panel polls, on a PC that may have
    the repository checked out read-only, and a version we could not write down is a cosmetic loss
    - the app simply proves it again next time. Writes through a .part and renames, because a
    half-written JSON here would make the next BUILD blind rather than just this run.

    (4.0.3) THE RECORD IS ADDED TO, NEVER REPLACED WHOLE: a hand-written record's `fw_range` - the decisive answer for
    those bytes - stayed only until the next proof wrote {version, from, asset} over it (U4 B9). And `fw_range`, when
    given, is written down for that sha256 where the record names none, so this PC and the page (fw_known_live) judge the
    copy as it was judged when it was offered. server.py's pl_learner hands one in - the range those bytes were judged by
    with what their release states (fw_range_for step 3) - only where the record goes to this PC's own table (a packaged
    app's), never into a source checkout's, which is the next build's data. A range already there is kept; one that
    cannot be read is not written.
    """
    sha = (item or {}).get("sha256")
    if not (sha and tag):
        return False
    rng = fw_range if (isinstance(fw_range, (str, dict)) and fw_range and fw_range_ok(fw_range)) else None
    if root is None and getattr(sys, "frozen", False):
        # A PACKAGED APP HAS NO REPOSITORY TO WRITE INTO. The path below resolves inside the exe's
        # own extraction, which is thrown away when it exits and was never read back, so every
        # version proven here was lost. It goes beside the config instead (set_versions_dir),
        # where known_versions() looks - and a file the build already names is left to the build.
        bundled = _read_versions(_bundled_versions_path()) or {}
        if sha in bundled:
            return bundled[sha].get("version") == tag
        p = _kv_learned[0]
        if not p:
            return False
        readme = ["VERSIONS THIS PC HAS PROVEN SINCE ITS BUILD WAS MADE, KEYED BY THE FILE'S sha256.",
                  "",
                  "The app writes this when a payload's bytes are exactly a release's asset, so a",
                  "payload that names no version of its own still has one after it is updated.",
                  "The build's own table wins for any file both know. Safe to delete."]
    else:
        here = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        p = os.path.join(here, "assets", "payloads", "known-versions.json")
        readme = None
    with _kv_lock:
        try:
            with io.open(p, encoding="utf-8") as f:
                doc = json.load(f)
        except Exception:
            doc = {"versions": {}}
        # VALID JSON IS NOT NECESSARILY A TABLE. `null`, `[]` or a "versions" that is a list would
        # raise below, and the update check calls this with no guard of its own - so one hand
        # edit of a file that invites being opened would fail every later check. Start clean.
        if not isinstance(doc, dict):
            doc = {}
        if not isinstance(doc.get("versions"), dict):
            doc["versions"] = {}
        if readme and "_README" not in doc:
            doc = {"_README": readme, "versions": doc["versions"]}
        vers = doc["versions"]
        old = vers.get(sha) if isinstance(vers.get(sha), dict) else {}
        if old.get("version") == tag and (rng is None or old.get("fw_range") is not None):
            return True                         # already known - do not rewrite the file
        rec = dict(old)                         # (4.0.3: what the record says beyond the version stays - its range above all)
        rec.update({"version": tag, "from": repo or "", "asset": asset_name})
        if rng is not None and rec.get("fw_range") is None:
            rec["fw_range"] = rng
        vers[sha] = rec
        try:
            tmp = p + ".part"
            with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
            os.replace(tmp, p)
            _kv_gen[0] += 1
            return True
        except Exception:
            try:
                os.remove(p + ".part")
            except OSError:
                pass
            return False


_CST_MEMO = {}          # (ip, query) -> (sig, parsed): what ?sig= lets a console leave unsaid
_CST_MEMO_LOCK = threading.Lock()


def _int(v, default=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def console_state(ip, timeout=6.0, stems=None, ports=None, tids=None, sig=None):
    """Everything a console knows about payloads and homebrews, in ONE request.

    console_live() and console_payload_sizes() each asked the same route for a different field,
    which on a PS5 - one accept loop - is two round trips for one answer. This is that answer:

        live  {stem}          what is running, by comparable stem
        have  {stem: size}    the payloads it holds in PB_DIR, i.e. what it could start by itself
        kept  {size: path}    every homebrew package it can reach, on /data or a USB stick

    None when the console did not answer. "It told me nothing is running" and "it did not tell me"
    are different, and only the first should grey a tile.

    A 3.99.5 CONSOLE SAYS MORE, AND IS ASKED THE SAME QUESTION AS THE PAGE (CONTRACT A1, A7.0, E5).
    `stems` (PS5 ?stems=, live_query) and `ports` (PS4 ?ports=, live_ports_query) are exactly what
    the page passes, so both lanes are told the same `live_asked` and the same running set; `tids`
    asks for the stat that proves an install. Its answer is parsed into have_x, pm, gh, autoload,
    ran, kept_x, taken_x, apps, apps_st and apps_fp beside the old keys, whose shapes are unchanged.
    ?sig= is sent with the last signature this console gave for the same question, and an
    `unchanged` answer returns that parse again - a 100 KB document every three seconds per window
    is what the signature exists to save.
    """
    if not ip:
        return None
    q = []
    if stems:
        q.append("stems=" + urllib.parse.quote(str(stems), safe=",-_."))
    if ports:
        q.append("ports=" + urllib.parse.quote(str(ports), safe=","))
    if tids:
        q.append("tids=" + urllib.parse.quote(str(tids), safe=","))
    mkey = (str(ip), "&".join(q))
    with _CST_MEMO_LOCK:
        prev = _CST_MEMO.get(mkey)
    ask = list(q)
    if sig is not False and prev and prev[0]:
        ask.append("sig=" + urllib.parse.quote(str(sig or prev[0])))
    url = "http://%s:8710/api/payloads" % ip + ("?" + "&".join(ask) if ask else "")
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            j = json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None
    if not isinstance(j, dict):
        return None
    if j.get("unchanged") and prev is not None and prev[1] is not None:
        out = dict(prev[1])
        out["at"] = time.time()
        return out
    st = j.get("state")
    if not isinstance(st, dict):
        return None
    out = _parse_console_state(j, st)
    if out.get("api", 0) >= 2 and out.get("sig"):
        with _CST_MEMO_LOCK:
            _CST_MEMO[mkey] = (out["sig"], out)
            while len(_CST_MEMO) > 64:
                _CST_MEMO.pop(next(iter(_CST_MEMO)))
    return dict(out)


def _parse_console_state(j, st):
    """The parse half of console_state(): one /api/payloads document into the shapes of E5."""
    out = {"live": None, "have": None, "kept": {},
           # The release each held payload was taken from, by stem ({stem: tag}), and the release
           # each installed title was installed from, by title id ({TID: tag}) - the console's own
           # notes. The per-console update lane compares these, not the build machine's versions.
           "have_v": {}, "taken": {},
           # Which build is answering. The panel needs this for OUR OWN tile: the catalogue records
           # what the owner's folder held when the ELF was built, so it can never describe the ELF
           # that is running.
           # ONLY A STRING IS A VERSION. str(x or "") read the number 0 as "" while the page read
           # "0", and True as "True" against "true": one answer, two versions in two windows. A
           # console always sends a string; anything else names no version on either lane.
           "version": (j["shop_version"].strip() if isinstance(j.get("shop_version"), str)
                       else ""),
           # Where this console keeps its folder apps (HOMEBREW_DIR, PS5; "" on a PS4). An app the
           # catalogue places under /data/homebrew instead (`app_root`) must not be there as well:
           # one title in two scanned roots is one app shown twice (CONTRACT F2).
           "hb_root": str(j.get("hb_root") or "").strip(),
           # WHICH FIRMWARE THIS CONSOLE IS ON (4.0.2), as its own answer says it ("14.42"; "" when it does not say:
           # a shop older than 4.0.2, or no firmware it could read). Read through fw_parse, so only a firmware.
           "fw": fw_str(fw_parse(j.get("fw"))) if isinstance(j.get("fw"), str) else ""}
    # ...AND WHO SAID IT (4.0.2): "payloads", this very answer. A shop older than 4.0.2 says it only in its /api/health,
    # which Handler._pl_cst folds in where the state is made ("health", read in the console's current boot).
    out["fw_from"] = "payloads" if out["fw"] else ""
    # THE MOMENT THIS CONSOLE'S BOOT BEGAN, on this PC's clock (time.monotonic() minus its uptime), taken when its answer
    # is read - and kept with it: an "unchanged" answer replays this very parse, `up` included, so an uptime read then is
    # as old as the last full answer, while this moment is not. What server.health_fw holds a health answer against.
    _up = _int(j.get("up"))
    out["boot_at"] = (time.monotonic() - _up) if _up > 0 else None
    if st.get("live") is not None:
        out["live"] = {proc_stem(n) for n in st["live"] if n}
    if st.get("have") is not None:
        out["have"] = {}
        for e in st["have"]:
            try:
                stem = proc_stem(e.get("n"))
                out["have"][stem] = int(e.get("s") or 0)
                v = note_tag(e.get("v"))
                if v:
                    out["have_v"][stem] = v
            except Exception:
                continue
    for e in (st.get("kept") or []):
        try:
            if e.get("s"):
                out["kept"][int(e["s"])] = e.get("p") or e.get("n")
        except Exception:
            continue
    for e in (st.get("taken") or []):
        try:
            t, v = str(e.get("t") or "").strip().upper(), note_tag(e.get("v"))
            # ONE NOTE PER TITLE: THE LAST ONE LISTED, as the con block reads it (taken_x). Keeping
            # the last one that named a version made console_have say "v04.17" beside a tile that
            # said "04.17" when a title had two note files and the later one named none. The page's
            # phbLoad reads its drawer's notes by the same rule.
            if t and v:
                out["taken"][t] = v
            elif t:
                out["taken"].pop(t, None)
        except Exception:
            continue
    _parse_console_state_v2(j, st, out)
    return out


def _s(v):
    return str(v if v is not None else "")


# A REASON'S CODE IS NOT A SENTENCE: "game-running", "did-not-come-back" - lowercase letters and
# digits joined by hyphens, nothing else. A console that hands one over where its own sentence
# belongs (a step's msg, a failed job's err) is never shown it on any lane: the caller's sentence,
# or the row's next line, says what to do instead. The page's qStepsTip applies the same test, and
# tools/test_pl_deliver.py holds the two equal.
_REASON_CODE_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def is_reason_code(text):
    """Is `text`, exactly as it came, a bare reason code rather than words?"""
    return bool(_REASON_CODE_RE.match(str(text if text is not None else "")))


def console_sentence(text, fallback=""):
    """A console's own words, trimmed, as a row or a step may print them: `fallback` when there are
    none or when they are only a reason's code."""
    s = str(text if text is not None else "").strip()
    return fallback if (not s or is_reason_code(s)) else s


def _sha_of(v):
    s = _s(v).strip().lower()
    return s if re.match(r"^[0-9a-f]{64}$", s) else ""


def _from_of(e):
    """WHOSE BYTES A COPY IS, as the console says (4.0.0, CONTRACT D2): the project's owner/repo it
    names by the copy's sha or, for a stem two projects share, by the project's marker in its bytes;
    "" when it says it cannot; None when the row does not say at all (a console older than 4.0.0).
    The page's phbConsoleFacts reads `from` by the same rule (FR)."""
    if not isinstance(e, dict) or "from" not in e:
        return None
    return _s(e.get("from")).strip()


def _copy_row(e):
    """One payload copy as the con block carries it (A7.1: {f, s, m, sha, v, vf, primary}).
    `from` (D2) rides along for the block's own decision and is never published (_pub)."""
    return {"f": _s(e.get("f") or e.get("n")), "s": _int(e.get("s")), "m": _int(e.get("m")),
            "sha": _sha_of(e.get("sha")), "v": note_tag(e.get("rv")), "vf": _s(e.get("vf")),
            "primary": e.get("primary") is True,
            # Payload Manager's slot directory (PS5), for its autoload list.
            "slot": _s(e.get("slot")), "layout": _int(e.get("layout")),
            "from": _from_of(e)}


def _repo_version(e):
    """What a repository row (CONTRACT E7.3) says its bytes are: the console's own name for them, else the
    `version` Payload Manager recorded when it installed the file - which is about the
    bytes with that `checksum`, so it names none that the console hashed to something else."""
    if note_tag(e.get("rv")):
        return note_tag(e.get("rv"))
    sha, rec = _sha_of(e.get("sha")), _sha_of(e.get("checksum"))
    return "" if sha and rec and sha != rec else note_tag(e.get("version"))


def fp_pick(rows, *roots):
    """The copy of a folder app whose bytes name its version, out of every copy the console listed
    for that title (CONTRACT A7.4): the one in the first of `roots` that holds one - the app's own
    app_root, then the console's homebrew root - else the first copy the console listed. A stray
    copy in another scanned root never decides the version. None when there is no copy."""
    rows = [r for r in (rows or []) if isinstance(r, dict)]
    for want in roots:
        want = str(want or "").rstrip("/")
        if not want:
            continue
        for r in rows:
            if str(r.get("root") or "").rstrip("/") == want:
                return r
    return rows[0] if rows else None


def newer_copy(it, cst, tag):
    """The version of the newest copy of a folder app in ANY of the console's folders that is newer than
    `tag`, "" when there is none. For an app whose other copies go after the one that is put there (the
    catalogue's app_root): fp_pick lets the copy in its own folder speak for it, and a copy elsewhere can
    be the newer one - put there by a PC that does not know the app's folder yet. A copy is named by the
    console's journal (`rv`) or by the note about its very bytes; one nobody can name says nothing."""
    tid = str((it or {}).get("title_id") or "").strip().upper()
    note = ((cst or {}).get("taken_x") or {}).get(tid) or {}
    best = ""
    for r in ((cst or {}).get("apps_fp_all") or {}).get(tid) or []:
        v = str(r.get("rv") or "")
        if not v and r.get("sha") and note.get("eboot") == r["sha"]:
            v = str(note.get("v") or "")
        if (tag and v and version_comparable(it, {"version": v, "version_from": "bytes"}, "console")
                and version_cmp(v, best or tag) == 1):
            best = v
    return best


def _named_rows(st):
    """A console's `state` with every copy's name in `rv`, where its readers look (4.0.0, CONTRACT D2). A
    console leaves `rv` "" for a copy of a shared stem that is not the project 3.99.5 knows under it -
    that reader would take the number for its own project's - and gives the name in `nv`, beside the
    `from` this one reads it with. The page's phbConsoleFacts does the same."""
    out = dict(st)
    for k in ("have", "pm", "ran"):
        if isinstance(st.get(k), list):
            out[k] = [dict(e, rv=e["nv"]) if isinstance(e, dict) and not e.get("rv") and e.get("nv") else e
                      for e in st[k]]
    return out


def _parse_console_state_v2(j, st, out):
    """What a 3.99.5 console adds (CONTRACT A1, E5). Every key is present whatever the console's
    age, so readers test `api` and nothing else: an old console's answer fills them empty."""
    st = _named_rows(st)
    api = _int(j.get("api"))
    out.update({
        "api": api, "console_id": _s(j.get("console")).strip(),
        "platform": _s(j.get("platform")).strip().upper(),
        "sig": _s(j.get("sig")), "usig": _s(j.get("usig")),
        "boot": _int(j.get("boot")), "up": _int(j.get("up")),
        "fp_pending": _int(j.get("fp_pending")), "game": _s(j.get("game")).strip(),
        "busy": _int(j.get("busy")), "job": None, "restarts": [],
        "live_x": {}, "live_asked": None, "live_ports": None, "live_ports_asked": None,
        "truncated": [_s(x) for x in (j.get("truncated") or []) if x],
        "have_x": {}, "pm": {}, "gh": {}, "autoload": [], "ran": {}, "kept_x": [],
        # 4.0.0 (CONTRACT E7.3): Payload Manager's repository copies by stem - KEPT APART FROM `pm`, so no
        # reader of the copies this app writes and starts from can take one for such a copy.
        "pm_repo": {},
        "taken_x": {}, "apps": None, "apps_st": {}, "apps_fp": {}, "apps_fp_all": {},
        # 4.0.0: what this console's shop can do (caps, {} for one that does not say - console_cap),
        # what Payload Manager says it runs and has waiting (pm_self, None for a console that does not
        # report it; "" in it is "not known", never "nothing"), and each self-updating program's own
        # version file ({stem: first line}, CONTRACT E7.9).
        "caps": {}, "pm_self": None, "vfile": {},
        "answered": True, "age_s": None, "at": time.time()})
    if isinstance(j.get("caps"), dict):
        out["caps"] = dict((_s(k), _int(v)) for k, v in j["caps"].items())
    if isinstance(j.get("pm_self"), dict):
        out["pm_self"] = {"running": note_tag(j["pm_self"].get("running")),
                          "pending": note_tag(j["pm_self"].get("pending"))}
    for e in (st.get("vfile") or []):
        if isinstance(e, dict) and e.get("n") and note_tag(e.get("v")):
            out["vfile"][_s(e["n"]).strip().lower()] = note_tag(e.get("v"))   # a payload's stem, a pack's id
    if isinstance(j.get("job"), dict):
        jb = j["job"]
        out["job"] = {"id": jb.get("id"), "state": _s(jb.get("state")), "item": _s(jb.get("item")),
                      "platform": _s(jb.get("platform")).upper(), "pct": _int(jb.get("pct")),
                      "done": _int(jb.get("done")), "total": _int(jb.get("total")),
                      "ended": _int(jb.get("ended")),
                      "steps": [dict(x) for x in (jb.get("steps") or []) if isinstance(x, dict)],
                      # HOW THE CONSOLE'S OWN JOB ENDED, so this PC's mirror of it (D1.1) says what the
                      # console's own Queue says - "On the PS5 - start it from its tile", not only
                      # "Downloaded on the console". A console that sends none of these reads "".
                      "tag": _s(jb.get("tag")), "title": _s(jb.get("title")),
                      "outcome": _s(jb.get("outcome")), "staged_how": _s(jb.get("staged_how")),
                      "next": _s(jb.get("next")),
                      # THE FILE IT LANDS UNDER, AND A FAILED JOB'S OWN SENTENCE (CONTRACT 0.7.1), so
                      # this PC's mirror says why the console's download failed, as the console's
                      # own Queue does, not only that it did.
                      "n": _s(jb.get("n")), "err": _s(jb.get("err")),
                      # DISMISSED ON THE CONSOLE: its own row is gone, so this PC's copy goes too.
                      "dismissed": jb.get("dismissed") is True}
    for r in (j.get("restarts") or []):
        if isinstance(r, dict):
            out["restarts"].append({"id": r.get("id"), "n": _s(r.get("n")),
                                    "state": _s(r.get("state")), "why": _s(r.get("why")),
                                    "msg": _s(r.get("msg")), "at": _int(r.get("at"))})
    # THE PS4'S PORT ANSWERS LIVE AT THE TOP LEVEL (its 3.99.4 `live_ports`, CONTRACT A1).
    for k in ("live_ports", "live_ports_asked"):
        if isinstance(j.get(k), list):
            out[k] = {_int(p) for p in j[k] if _int(p) > 0}
    for e in (st.get("live_x") or []):
        if isinstance(e, dict) and e.get("n"):
            out["live_x"][proc_stem(_s(e["n"]) + ".elf")] = _int(e.get("pid"))
    if isinstance(st.get("live_asked"), list):
        out["live_asked"] = {proc_stem(_s(n) + ".elf") for n in st["live_asked"] if n}
    for e in (st.get("have") or []):
        if not isinstance(e, dict) or not e.get("n"):
            continue
        stem = proc_stem(_s(e["n"]))
        out["have_x"][stem] = {"f": _s(e["n"]), "s": _int(e.get("s")), "m": _int(e.get("m")),
                               "sha": _sha_of(e.get("sha")), "v": note_tag(e.get("v")),
                               "rv": note_tag(e.get("rv")), "vf": _s(e.get("vf")),
                               "ns": _sha_of(e.get("ns")), "by": _s(e.get("by")),
                               "from": _from_of(e)}
    # (a console lists Payload Manager's repository copies in a list of their own, `pm_repo`, where a 3.99.5
    # PC never reads them - or marks them kind "repo" among its slots: read the same either way)
    for key in ("pm", "gh", "pm_repo"):
        for e in (st.get(key) or []):
            if not isinstance(e, dict):
                continue
            # `n` is a stem or a file name, `f` a file name: an extension is added only to a name that
            # has none, so a PS4's .bin is read by its own stem (CONTRACT E5).
            _nm = _s(e.get("n") or e.get("f"))
            stem = proc_stem(_nm + ("" if _nm.lower().endswith((".elf", ".bin")) else ".elf"))
            if key == "pm_repo" or (key == "pm" and _s(e.get("kind")) == "repo"):
                out["pm_repo"].setdefault(stem, []).append(dict(_copy_row(e), primary=False, v=_repo_version(e),
                                                               auto=e.get("auto") is True))
                continue
            out[key].setdefault(stem, []).append(_copy_row(e))
    out["autoload"] = [_s(x).strip() for x in (st.get("autoload") or []) if _s(x).strip()]
    for e in (st.get("ran") or []):
        if isinstance(e, dict) and e.get("n"):
            out["ran"][proc_stem(_s(e["n"]) + ".elf")] = {
                "sha": _sha_of(e.get("sha")), "rv": note_tag(e.get("rv")), "path": _s(e.get("path")),
                "now": e.get("now") is True, "by": _s(e.get("by")), "at": _int(e.get("at")),
                # the boot it was started in, and how far into it, for "started this boot" (4.0.0, CONTRACT F4)
                "boot": _int(e.get("boot")), "up": _int(e.get("up")), "from": _from_of(e)}
    for e in (st.get("kept") or []):
        if isinstance(e, dict):
            out["kept_x"].append({"p": _s(e.get("p") or e.get("n")), "n": _s(e.get("n")),
                                  "s": _int(e.get("s")), "v": note_tag(e.get("v")),
                                  "t": _s(e.get("t")).strip().upper(), "ns": _sha_of(e.get("ns")),
                                  "pv": _s(e.get("pv"))})
    for e in (st.get("taken") or []):
        if isinstance(e, dict) and e.get("t"):
            out["taken_x"][_s(e["t"]).strip().upper()] = {
                "v": note_tag(e.get("v")), "ns": _sha_of(e.get("ns")),
                "by": _s(e.get("by")) if _s(e.get("by")) in NOTE_BY else "",
                "eboot": _sha_of(e.get("eboot")), "m": _int(e.get("m"))}
    if isinstance(st.get("apps"), list):
        # DEDUPED AND UPPERCASED (measured: one console listed three titles twice).
        out["apps"] = {_s(t).strip().upper() for t in st["apps"] if _s(t).strip()}
    for e in (st.get("apps_st") or []):
        if isinstance(e, dict) and e.get("t"):
            out["apps_st"][_s(e["t"]).strip().upper()] = {"k": _s(e.get("k")), "s": _int(e.get("s")),
                                                         "m": _int(e.get("m"))}
    # ONE TITLE CAN SIT IN TWO ROOTS (measured: PS5SX2 and PS5X360 unpacked into /data/homebrew by
    # an older console lane, beside the real copies in /mnt/ext1/homebrew). Keyed by title id, the
    # LAST one listed used to win, so a stray copy decided the version on every tile. Every copy is
    # kept, in the console's order, and `apps_fp` names the one in the root this console delivers
    # its folder apps to (hb_root), else the first it listed (fp_pick; CONTRACT A7.4).
    _hbr = str(out.get("hb_root") or "").rstrip("/")
    for e in (st.get("apps_fp") or []):
        if isinstance(e, dict) and e.get("t"):
            out["apps_fp_all"].setdefault(_s(e["t"]).strip().upper(), []).append({
                "s": _int(e.get("s")), "m": _int(e.get("m")), "sha": _sha_of(e.get("sha")),
                "rv": note_tag(e.get("rv")), "root": _s(e.get("root")).rstrip("/")})
    for _t, _rows in out["apps_fp_all"].items():
        out["apps_fp"][_t] = fp_pick(_rows, _hbr)
    # THE ANSWER AS IT CAME, kept so the PC can hold a console's last good answer on disk and read
    # it back through this same parse (CONTRACT E4) - a copy of the parse would carry sets.
    out["_doc"] = j
    return out


def parse_console_doc(doc):
    """A stored /api/payloads document parsed exactly as console_state() parses it, or None."""
    if not isinstance(doc, dict) or not isinstance(doc.get("state"), dict):
        return None
    try:
        return _parse_console_state(doc, doc["state"])
    except Exception:
        return None


def _digest_names():
    """{sha: (tag, asset name)} from every release answer already held - no network."""
    out = {}
    with _rel_lock:
        rows = list(_rel_cache.values())
    for rel in rows:
        if not isinstance(rel, dict) or rel.get("error"):
            continue
        for r in [rel] + [x for x in (rel.get("older") or []) if isinstance(x, dict)]:
            tag = str(r.get("tag") or "").strip()
            for a in (r.get("assets") or []):
                d = str((a or {}).get("digest") or "").lower()
                if d.startswith("sha256:"):
                    d = d[7:]
                if tag and re.match(r"^[0-9a-f]{64}$", d) and d not in out:
                    out[d] = (tag, str(a.get("name") or ""))
    return out


def tag_for_console(cst, it, fam, tag):
    """THE RELEASE A DELIVERY MAY TELL A CONSOLE ITS BYTES ARE (4.0.0, CONTRACT D2): `tag` - or "" for the
    bytes of a project that shares its stem, on a console that does not know projects (no
    caps.project). teach_pairs says why a name is harm there; a tag sent with the delivery (its apply,
    or a record) writes the same journal line. The stem's own project keeps its tag: those are the
    releases such a console's own tables and its embedded copy are about, so it ranks like with like.
    This PC names the copy for itself meanwhile (family_named)."""
    if not (isinstance(fam, (list, tuple)) and len(fam) > 1) or console_cap(cst, "project"):
        return tag
    mine = _s((it or {}).get("repo")).strip().lower()
    own = [m for m in fam if str(m.get("key") or "").strip().lower() == item_stem(it)]
    return tag if any(_s(m.get("repo")).strip().lower() == mine for m in own) else ""


def teach_pairs(cst, cat=None):
    """[(sha, tag, file name)] a console reported unnamed and this PC can name (CONTRACT A9).

    Unnamed means rv "" on a copy the console hashed: PB_DIR, a Payload Manager slot, GoldHEN's
    folder, a ran record, a folder app's eboot.bin. The names come from what this PC has PROVEN
    (known_versions, eboot shas included) or a digest in a release answer already in hand.

    NEVER THE BYTES OF A STEM TWO PROJECTS SHARE, TO A CONSOLE THAT DOES NOT KNOW PROJECTS (4.0.0,
    CONTRACT D2: no caps.project). A 3.99.5 console ranks every named copy of a stem as one program, so
    "nobody can name it" is the only thing that keeps Kstuff-NG in its kstuff slot: once its journal
    holds "v1.00" - for good - its next Run puts the embedded kstuff-lite v1.11 over it, as the newer
    copy. `cat` is the live catalogue ({items, curated}) the shared stems are read off; without one, a
    stem is shared when this PC's known versions hold files of that name from two projects. A journal
    line names a sha wherever it lies, so every stem those bytes lie under there counts, and the name
    their release publishes them by."""
    if not cst or int(cst.get("api") or 0) < 2:
        return []
    want = []
    for stem, e in (cst.get("have_x") or {}).items():
        if e.get("sha") and not e.get("rv"):
            want.append((e["sha"], e.get("f") or stem + ".elf"))
    for key in ("pm", "gh", "pm_repo"):
        for stem, rows in (cst.get(key) or {}).items():
            for e in rows or []:
                if e.get("sha") and not e.get("v"):
                    want.append((e["sha"], e.get("f") or stem + ".elf"))
    for stem, e in (cst.get("ran") or {}).items():
        if e.get("sha") and not e.get("rv"):
            want.append((e["sha"], stem + ".elf"))
    # EVERY COPY OF A FOLDER APP, a second one in another root included: a name for its bytes is
    # what lets the tile say which build that other copy is.
    _fps = cst.get("apps_fp_all") or dict((t, [e]) for t, e in (cst.get("apps_fp") or {}).items())
    for tid, rows in _fps.items():
        for e in rows or []:
            if e.get("sha") and not e.get("rv"):
                want.append((e["sha"], "%s/eboot.bin" % tid))
    if not want:
        return []
    known = known_versions() or {}
    digests = None

    def may_name(sha, asset):
        if console_cap(cst, "project"):
            return True
        stems = {proc_stem(asset)}
        for key in ("have_x", "pm", "gh", "ran"):
            for st, es in (cst.get(key) or {}).items():
                if any(e.get("sha") == sha for e in (es if isinstance(es, list) else [es])):
                    stems.add(st)
        if cat is None:
            return len({_s(r.get("from")).lower() for r in known.values()
                        if r.get("from") and proc_stem(r.get("asset")) in stems}) < 2
        return not any(family_of(st, cst.get("platform"), cat.get("curated"), cat.get("items")) for st in stems)

    # A BUILD FOR ONE FIRMWARE IS NAMED ONLY TO A CONSOLE ON THAT FIRMWARE (4.0.2): Kstuff-NG v1.06 is two files under
    # one version, and a console that knows no builds ranks "v1.06" as the newer kstuff whichever it is - so a
    # variant's tag goes to a console whose firmware is known (console_fw: its own answer, or a 4.0.1 shop's health
    # in this boot) and that build is not refused on (fw_refuses - at 13.60 and below as 4.0.1 taught it, a build made
    # for newer firmware only aside), never to one whose firmware nobody knows (fw_variant_named).
    fw = console_fw(cst)
    pool = cat if isinstance(cat, dict) else _live.get("cat")

    def may_fw(sha, asset):
        hit = fw_variant_named(asset, (known.get(sha) or {}).get("from"), pool)
        if hit is None:
            return True
        entry, var = hit
        rng = fw_range_for(entry, str(cst.get("platform") or entry.get("platform") or "PS5"), sha=sha, asset=asset,
                           kv=known)
        return bool(fw) and rng is not None and not fw_refuses(rng, fw)
    out, seen = [], set()
    for sha, name in want:
        if sha in seen:
            continue
        tag = str((known.get(sha) or {}).get("version") or "")
        asset = str((known.get(sha) or {}).get("asset") or "")
        if not tag:
            if digests is None:
                digests = _digest_names()
            tag, asset = digests.get(sha) or ("", "")
        if tag and may_name(sha, asset) and may_fw(sha, asset):
            seen.add(sha)
            out.append((sha, tag, name))
    return out


def console_json(ip, path, post=False, timeout=8.0):
    """(status, answer) from one of a 3.99.5 console's Payloads & Homebrews routes.

    Every state-changing route those consoles added is a POST that refuses a request without
    X-PMS-Request: 1 (CONTRACT C4), so a hostile page cannot fire one; the header is sent on every
    call here, GET included. (0, None) when the console did not answer; an HTTP error with a JSON
    body is that body - a refusal is an answer, never "did not answer"."""
    if not ip:
        return 0, None
    url = "http://%s:8710%s" % (ip, path)
    hdrs = {"X-PMS-Request": "1"}
    if post:
        hdrs["Content-Length"] = "0"
    req = urllib.request.Request(url, data=(b"" if post else None), headers=hdrs,
                                 method="POST" if post else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode("utf-8", "replace")
            code = getattr(r, "status", 200) or 200
    except urllib.error.HTTPError as e:
        try:
            raw = e.read().decode("utf-8", "replace")
        except Exception:
            raw = ""
        code = e.code
    except Exception:
        return 0, None
    try:
        j = json.loads(raw or "{}")
    except ValueError:
        j = None
    return code, (j if isinstance(j, dict) else None)


def console_record(ip, sha="", tag="", name="", by="pc", host="", ran=False, path="",
                   timeout=8.0):
    """POST /api/payloads/record on a 3.99.5 console (CONTRACT B3, A5). True when it said ok.

    Without ran: one journal line - "these bytes are this release" - which the console then uses
    to name every copy with that sha. With ran: the ran record of a payload this PC just started,
    so the console knows which bytes run. It never touches a payload file. State-changing, so it
    carries the X-PMS-Request header every new console route requires."""
    if not ip or not re.match(r"^[0-9a-fA-F]{64}$", str(sha or "")):
        return False
    q = {"sha": str(sha).lower(), "by": by or "pc"}
    if tag:
        q["tag"] = tag
    if name:
        q["name"] = name
    if host:
        q["host"] = host
    if ran:
        q["ran"] = "1"
        q["path"] = path
    url = "http://%s:8710/api/payloads/record?%s" % (ip, urllib.parse.urlencode(q))
    req = urllib.request.Request(url, data=b"", method="POST",
                                 headers={"X-PMS-Request": "1", "Content-Length": "0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            j = json.loads(r.read().decode("utf-8", "replace") or "{}")
        return bool(isinstance(j, dict) and j.get("ok"))
    except Exception:
        return False


def note_tag(v):
    """The tag out of a console's release note: its first line.

    A note is "<tag>" or, from 3.99.4, "<tag>\\n<sha256 of the asset>" - the digest lets a moving
    tag (Vita3K's "alpha") be told apart from a re-upload under the same name. Readers that only
    want the tag take the first line, so a two-line note never reaches a comparison as one string.

    CUT AND TRIMMED EXACTLY AS THE CONSOLES DO (3.99.5). This took str.strip(), which also ate a
    non-breaking space and kept a tab, a vertical tab and DEL inside the tag - so one note read as
    two different tags on the PC and on the console that wrote it. It is shared/pms_note.h's rule
    now: stop at the first control byte, trim ASCII spaces only, at most 119 bytes.
    """
    return _note_clean(_note_bytes(v), NOTE_TAG_MAX)


# THE VERSION NOTE, v2 (CONTRACT B1): one reader and one writer, the same bytes as
# shared/pms_note.h's pms_note_parse / pms_note_format. tools/test_boot_keep_c.py runs both on the
# same cases, so a rule that drifts here fails there.
NOTE_TAG_MAX = 119
NOTE_HOST_MAX = 32
NOTE_BY = ("pc", "console", "phone", "boot", "slot", "bundle", "self")
_NUM_MAX = 10 ** 18 - 1


def _note_bytes(v):
    """A note's text as the consoles see it: UTF-8 bytes, ending at the first NUL."""
    if isinstance(v, bytes):
        b = v
    else:
        b = str(v if v is not None else "").encode("utf-8", "replace")
    nul = b.find(b"\x00")
    return b[:nul] if nul >= 0 else b


def _note_clean(b, limit):
    """pms_note_clean: leading spaces, then up to a control byte, trailing spaces, at most `limit`
    bytes never cut inside a UTF-8 character. ONLY the space 0x20 is trimmed."""
    s = 0
    while s < len(b) and b[s] == 0x20:
        s += 1
    e = s
    while e < len(b) and not (b[e] < 0x20 or b[e] == 0x7F):
        e += 1
    while e > s and b[e - 1] == 0x20:
        e -= 1
    n = e - s
    if n > limit:
        n = limit
        while n > 0 and (b[s + n] & 0xC0) == 0x80:
            n -= 1
        while n > 0 and b[s + n - 1] == 0x20:
            n -= 1
    return b[s:s + n].decode("utf-8", "replace")


def _hex64(b):
    """64 hex digits, lowercased, or "" - pms_hex64_copy."""
    if isinstance(b, str):
        b = b.encode("ascii", "replace")
    if len(b) != 64 or not all(c in b"0123456789abcdefABCDEF" for c in b):
        return ""
    return b.decode("ascii").lower()


def parse_note(text):
    """A console note (CONTRACT B1) as {tag, sha, by, at, host, eboot, lines}.

    Line 1 is read the way old readers read it (up to the first control byte, trimmed of ASCII
    spaces); line 2 counts only when it is exactly 64 hex; on line 3 the LAST value of a key wins
    even when it is not a valid one ("by=pc;by=bad!" reads as no `by`), `by` is one of B1's seven
    writers or "", `at` is 1 to 18 digits or 0. A trailing CR or space on a line is ignored. A note
    with no sha line names no bytes - nothing is invented for it.
    """
    out = {"tag": "", "sha": "", "by": "", "at": 0, "host": "", "eboot": "", "lines": 0}
    b = _note_bytes(text)
    if not b:
        return out
    lines, p = [], 0
    while True:
        nl = b.find(b"\n", p)
        lines.append(b[p:] if nl < 0 else b[p:nl])
        if nl < 0:
            break
        p = nl + 1
        if p >= len(b):
            break                                   # "tag\n" is one line
    out["lines"] = len(lines)
    lines = [ln.rstrip(b"\r ") for ln in lines[:3]]
    out["tag"] = _note_clean(lines[0], NOTE_TAG_MAX)
    if len(lines) >= 2:
        out["sha"] = _hex64(lines[1])
    if len(lines) >= 3:
        for part in lines[2].split(b";"):
            if b"=" not in part:
                continue
            k, v = part.split(b"=", 1)
            if k == b"by":
                w = v.decode("ascii", "replace")
                out["by"] = w if w in NOTE_BY else ""
            elif k == b"host":
                out["host"] = _note_clean(v, NOTE_HOST_MAX)
            elif k == b"at":
                out["at"] = int(v) if (1 <= len(v) <= 18 and v.isdigit()) else 0
            elif k == b"eboot":
                out["eboot"] = _hex64(v)
    return out


def note_text(tag, sha="", by="", host="", eboot="", at=0):
    """The text of a v2 note (CONTRACT B1), exactly what pms_note_format writes.

    Every field but the tag is optional, and one that is not what B1 allows - a sha that is not 64
    hex, a `by` outside B1's seven, a time outside 1..10^18-1 - is left out rather than written
    wrong. The host loses ';', '=' and control bytes and is cut to 32 bytes. Keys go in the order
    by, host, at, eboot. A note with no sha and nothing else is the one-line note old readers know.
    """
    t = _note_clean(_note_bytes(tag), NOTE_TAG_MAX)
    hs = _hex64(sha or "")
    he = _hex64(eboot or "")
    raw = _note_bytes(host or "").replace(b";", b"").replace(b"=", b"")[:NOTE_HOST_MAX * 4 + 7]
    h = _note_clean(raw, NOTE_HOST_MAX)
    meta = []
    if by in NOTE_BY:
        meta.append("by=" + by)
    if h:
        meta.append("host=" + h)
    try:
        at = int(at or 0)
    except (TypeError, ValueError):
        at = 0
    if 0 < at <= _NUM_MAX:
        meta.append("at=%d" % at)
    if he:
        meta.append("eboot=" + he)
    if meta:
        return "%s\n%s\n%s" % (t, hs, ";".join(meta))
    if hs:
        return "%s\n%s" % (t, hs)
    return t


def console_live(ip, timeout=6.0):
    """The payloads a console says are running, as comparable stems, or None if it could not say.

    THE CONSOLE IS THE ONLY ONE THAT CAN SEE SOME OF THEM. A PC can probe a TCP port from outside,
    but nanodns listens on UDP and answers no query sent to it from the LAN even while running -
    measured on both consoles - so the only observable fact is that its port is taken, and only
    something running ON the console can try to take it. The PS5 additionally has Payload Manager's
    process list, which catches kstuff and ShadowMountPlus. Asking the console gets all of that for
    one request; probing from here gets none of it.

    None, not an empty set, when the console did not answer: "it told me nothing is running" and
    "it did not tell me" are different, and the second must not turn every tile grey.
    """
    if not ip:
        return None
    try:
        with urllib.request.urlopen("http://%s:8710/api/payloads" % ip, timeout=timeout) as r:
            j = json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None
    live = ((j.get("state") or {}).get("live"))
    if live is None:
        return None
    return {proc_stem(n) for n in live if n}


def console_file_size(bridge, path, timeout=15):
    """Size of one file on a console, or None when it is not there / could not be asked.

    There is no fs_stat on the bridge - only fs_list - so this asks for the parent directory and
    picks the entry out. That matters more than it sounds: seed_homebrew() guarded on a
    `hasattr(bridge, "fs_stat")` that was never true, so it re-copied a 60 MB package every single
    time instead of noticing the console already had it.
    """
    if not path or bridge is None:
        return None
    parent, _, name = path.rpartition("/")
    if not (parent and name):
        return None
    try:
        rows = bridge.fs_list(parent, timeout=timeout)
    except Exception:
        return None
    if rows is None:
        return None
    for e in rows:
        try:
            if not e.get("dir") and str(e.get("name") or "") == name:
                return int(e.get("size") or 0)
        except Exception:
            continue
    return None


# --------------------------------------------------------------------------- #
# the fleet: this PC, the console, and any other companion on the network       #
# --------------------------------------------------------------------------- #
def fleet_summary(cfg, web_dir):
    """What THIS companion can hand over, compact enough to advertise to peers.

    A second PC running this exe has no copy of the owner's folder, so on its own every tile reads
    "not on this PC" and nothing can be pressed. But the bytes exist - on a console, or on the
    machine that does have the folder - and the app is meant to behave as one thing however many
    devices are looking at it. This is the half of that a peer can see.
    """
    cat, _sig = live_catalog(cfg, web_dir)
    out = []
    for it in (cat.get("items") or []):
        # OUR OWN ARTIFACTS ARE ADVERTISED NOW. They were skipped here on the reasoning that every
        # machine builds its own, but that is not the situation the owner is in: the PS5's ELF is
        # 34 MB and deliberately not bundled in the exe, so a second PC has no copy at all and the
        # tile read "not on this PC" for the one payload the fleet most obviously has - while the PC
        # that built it sat on the same LAN. peer_with() matches on size, so a peer can only stand
        # in for a byte-identical build, and ask_peer() has the peer run its OWN deploy lane
        # (version-expect, .prev backup, pldmgr staging), not a raw copy of bytes we shipped it.
        if not local_path(cfg, it):
            continue
        out.append({"id": it.get("id"), "platform": it.get("platform"),
                    "kind": it.get("kind"), "size": it.get("size", 0),
                    "sha256": it.get("sha256", ""), "version": it.get("version", "")})
    return out


# ---- WHAT A PRESS STILL OWES A CONSOLE (4.0.0) ---------------------------------------------------
# The companion keeps one entry per console and item a press was for (server.py, pl_owed_*). These say what an
# answer means for that entry - the answer's own words in, one word out:
#   done     it is there                        final    pressing again would say the same
#   child    a copy or an install of its own has it; that one's verdict ends it
#   off      the console was not there          shop     the shop there has to be newer first
#   app      the app itself runs there          later    the project could not be asked
#   busy     something else is under way there by now - another PC's copy of the same, for one
#   after    another release of it stands in this PC's Queue first, and waits for a person
#   again    something went wrong: a few more tries, further and further apart
#   verdict  handed over, and not known to be installed: NEVER SENT A SECOND TIME, whatever happens
#   behind   held behind such a one, and not handed over itself
#   check    copied, and the console has not added it yet: looked at, never copied again

# Nothing was changed, and the same press would be told the same.
_OWED_FINAL = frozenset((
    "console-newer", "older-than-console", "slot-other-project", "slot-unproven", "not-held", "other-root",
    "refused", "not-runnable", "not_elf", "pldmgr-not-newer", "pldmgr-name-taken", "pldmgr-no-marker",
    "pldmgr-kept", "no-app", "bad_pack", "bad_name", "bad_sha", "bad_item", "same-app-version", "downgrade",
    "confirm", "canceled"))
# There is a newer release, and its file is not used: that is said, whatever goes to the console in its place.
OWED_REFUSED_FILE = ("not-the-project", "exists", "refused-real-root")
# What the project itself says about its releases, or a download that is not the project's: asking again
# changes nothing. Every other failed download is one that may work later.
_OWED_NO_FILE = frozenset(OWED_REFUSED_FILE + (
    "tag-only", "no-asset", "no-releases", "no-stable", "not-visible", "no-upstream", "not-in-catalogue"))
# No road to the project right now. Nothing about the item is wrong, so no number of tries is too many.
_OWED_NO_ROAD = ("dns", "connect", "timeout", "tls-trust", "tls-other", "clock", "rate-limited", "unreachable",
                 "bad-reply")


def owed_after(outcome, code="", child=False):
    """What is left of a press on one console once its delivery ended `outcome` with the reason `code`
    (`child`: it handed its work to a row of its own)."""
    o, c = str(outcome or ""), str(code or "")
    if o == "delivered" and child:
        return "child"
    if o in ("running", "staged", "current", "installed", "delivered", "downloaded"):
        return "done"
    if c == "console-not-answering":
        return "off" if o == "skipped" else "again"
    if c == "need-shop-update":
        return "shop"
    if c == "app-running":
        return "app"
    if c == "console-busy":
        return "busy"
    if c == "after":
        return "after"
    if c == "fw-unknown":
        # (4.0.2: that console has not said its firmware yet - it is waited for, as the step says, and asked again by
        # server.py's Handler._pl_owed_fw. A build made for another firmware, or none for this one, is final.)
        return "fw-unknown"
    return "final" if o == "skipped" or c in _OWED_FINAL else "again"


def owed_download(code):
    """...once its download ended without a file, with the reason `code`."""
    c = str(code or "")
    if c in _OWED_NO_FILE:
        return "final"
    return "later" if c in _OWED_NO_ROAD or c.startswith("http-") else "again"


def owed_child(state, reason="", package=False, handed=True):
    """...once the row that copies or installs it ended, or was held: `reason` is that row's fail_reason, `handed`
    whether the console was asked to take it.

    A PACKAGE IS NEVER HANDED OVER TWICE ON A GUESS. Two submissions of one package have taken a PS5 down, so
    everything after the hand-over - no verdict, a transfer that stood still, an install the console gave
    up - is that console's to say, and a person's to press again. A folder copy merges file by file and
    can simply run once more."""
    st, why = str(state or ""), str(reason or "")
    if st == "playable":
        return "done"
    if st == "canceled":
        return "final"
    if why == "console_offline":
        return "off"
    if package:
        if why == "lane_busy":                       # (its installer was at another one, and took nothing)
            return "busy"
        if st == "held" and not handed and why != "console_busy":
            return "behind"
        return "verdict" if st in ("held", "submitted") else "final"
    if why == "mount_not_registered":
        return "check"
    if why in ("app_running", "need_shop_update"):  # (the app was started, or that shop is too old to move it: nothing was lost)
        return "app" if why == "app_running" else "shop"
    if why == "console_newer":
        return "final"
    if why in ("file_unreadable", "image_bad_magic"):
        return "final"
    return "off" if why == "console_unreachable" else "again"


def owed_there(it, con, tag, sha=""):
    """Do this console's own facts (its con block) show the release a press owes it, or a newer one?

    By the bytes it names where both sides name them - the copy a payload starts from, the package or archive
    an app was installed from - and they beat the tag: a release published again under its old name is not
    there because the name is. Else by the one version rule. Never from another project's copy, never from
    an answer the console gave a while ago, and not while the old copy of a payload still runs over the
    new one: its restart is owed as well."""
    con = con or {}
    if con.get("answered") is False or con.get("other_project") or con.get("note_stale"):
        return False
    if con.get("pending") and con.get("running") is True:
        return False
    plat = str((it or {}).get("platform") or "").upper()
    if (it or {}).get("kind") == "payload":
        held = str((((con.get("pm") if plat == "PS5" else con.get("gh")) or {}).get("sha")) or "").lower()
    else:
        held = str(((con.get("taken") or {}).get("sha")) or "").lower()
    want = str(sha or "").lower()
    if held and want and held == want:
        return True
    ver = str(con.get("version") or "")
    if not ver or not tag or not version_comparable(it, con, "console"):
        return False
    if (it or {}).get("kind") != "payload" and con.get("version_from") not in ("bytes", "taken", "version-file"):
        return False                                # an app's own number is not its release
    if same_version(ver, tag):
        return not (held and want)
    return version_cmp(ver, tag) == 1


def peer_with(peers, item):
    """The first peer advertising this exact item, or None.

    Matched on id + platform + size: the id says which project, and the size says it is the same
    build. A peer holding an older release of the same payload is not a substitute for this one.
    """
    want_id = (item or {}).get("id")
    want_plat = str((item or {}).get("platform") or "").upper()
    want_size = int((item or {}).get("size") or 0)
    # SIZE IS NOT PART OF THE MATCH FOR OUR OWN ARTIFACT, and the difference is the whole question
    # being asked. For a third-party payload it is "is this the same build the tile is describing?",
    # and a peer holding a different ftpsrv is not a substitute - it would quietly downgrade or
    # upgrade something the owner chose. For OUR app the question is "can anyone here give me the
    # shop at all?", and any build of it is an answer: a PC with no folder has no copy to be
    # inconsistent with, and the peer runs its own deploy lane and sends whatever it actually has.
    #
    # Measured, which is why this is not a hypothetical: a second PC's baked catalogue recorded our
    # PS5 ELF at 34,139,632 bytes (the 3.83.3 copy that was in the folder when its exe was built),
    # the PC beside it was advertising the 45,350,920-byte 3.86.0 build, and the sizes disagreeing
    # made the tile read "nobody has this" about a file on the same LAN.
    ours = bool((item or {}).get("ours"))
    for p in (peers or []):
        if not p.get("online"):
            continue
        for e in (p.get("payloads") or []):
            if (e.get("id") == want_id
                    and str(e.get("platform") or "").upper() == want_plat
                    and (ours or not want_size or int(e.get("size") or 0) == want_size)):
                return p
    return None


def peer_entry(peer, item):
    """What that PC says of its own copy of an item - {id, platform, size, sha256, version, ...} - or {}."""
    it = item or {}
    return next((e for e in (peer or {}).get("payloads") or [] if isinstance(e, dict) and e.get("id") == it.get("id")
                 and str(e.get("platform") or "").upper() == str(it.get("platform") or "").upper()), {})


def ask_peer(peer, action, body, timeout=900):
    """Have another companion carry out an action this one cannot.

    IT IS THE SAME REQUEST, SENT ONE HOP FURTHER. The peer has the file and the same LAN access to
    the same consoles, so the honest way for a PC without the folder to start a payload is to ask a
    PC that has it - not to invent a way of moving bytes it does not hold. The reply is passed back
    untouched, so the owner reads the peer's own words.
    """
    url = str(peer.get("url") or "").rstrip("/")
    if not url:
        return None
    try:
        data = json.dumps(dict(body or {}, via_peer=1)).encode("utf-8")
        req = urllib.request.Request(url + "/api/payloads/" + action, data=data,
                                     headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as ex:
        # THE PEER ANSWERED. urlopen raises for every 4xx and 5xx, and every refusal the peer can
        # emit - "that one is for a PS5 and this console is a PS4", "is already in your folder",
        # "out of space" - arrives as one of those. Swallowed, it became indistinguishable from a
        # peer that was switched off, and this PC printed its own wrong sentence instead of the
        # one the machine holding the file had just given us.
        try:
            return json.loads(ex.read().decode("utf-8", "replace"))
        except Exception:
            return None
    except Exception:
        return None
