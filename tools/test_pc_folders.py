# -*- coding: utf-8 -*-
"""Gate: companion/pcfolders.py - the 4.0.0 folders and drives (CONTRACT C1-C5).

One root, <drive>\\Mutant Shop, holds Games, Game Mods, Homebrews and Payloads (each with PS4 and
PS5). The first 4.0.0 start moves the two 3.99.5 folders into it with same-drive renames only, and
every fixed or removable drive that holds the folder is a library root too - never a network drive,
never cloud storage. This gate pins every helper of pcfolders.py that the companion uses for that:

  layout   the C2 tree, the roots (main_root, games_root, payload_root, copy_dest) in test mode and
           on a fake drive, and the 3.99.5 main-drive rule (a Windows on D: with C:\\Mutant Games
           keeps C:).
  tree     ensure_main_tree: exactly the C2 tree on a fresh PC; nothing under the new name while a
           legacy folder waits (also Games inside the payload folder, which waits for the user);
           only the Games side while the payloads stay in a legacy folder; a legacy folder that
           never moves (a link, another volume, the app inside) holds nothing back.
  other    migrate on a fresh main drive (state fresh, the C2 tree, a second start changes nothing);
           a fresh start cut short before its journal and a Mutant Shop made by hand stay fresh (no
           invented moves); a main drive whose legacy folders are skipped for good still gets its
           new folder and layout - and no move is invented beside it (a start cut short before its
           journal, the skipped folder removed later, a hand-made Mutant Shop\\Games, a games move
           that waits); another drive: nothing made where no folder of ours is, only what it had
           plus Games where one is, its journal entry keyed by the volume serial.
  s1       legacy only: two renames, never a copy (shutil.copy*/copytree/rmtree/move and os.replace
           into the tree raise during the run), every file keeps its relative path, size, mtime and
           bytes, the journal says done, run["moved"] maps both folders, hashes.json follows them.
  idem     a second run changes nothing: no mkdir, rename, rmdir or journal write.
  crash    a start cut short right after the first rename, or after both, is completed by the next
           start (the config that still names the games folder shows it moved); so is one cut short
           after a games move that waited (in use), after moving a payload folder that only
           payloads.root names, and after the games move of a drive switched off and then on.
  inuse    a REAL open file: a games file open defers only the games move (the legacy folder stays a
           library root); a payload file open defers the whole drive with nothing created under the
           new name; both finish once the file is closed.
  comp     the payload step is all or nothing: the second rename of a pair refused (1 + 3 tries,
           0.5 s apart) renames the first back.
  merge    both exist: free names move, taken names stay in the legacy folder and are listed, nothing
           in the new folder is overwritten, no file is lost, folders left empty go (deepest first:
           a downgrade's empty legacy trees vanish entirely), never os.replace.
  pre      the preconditions: reparse, cloud (attributes and OneDrive), other volume, the app inside,
           Games inside the payload folder, a reparse destination, a drive switched off.
  gate     in test mode migrate() moves nothing unless may_migrate() (a fake drive in the temporary
           folder that a test asked for) - spied on os.rename / os.mkdir / os.rmdir.
  plan     plan_only only reads, and its plan is exactly what the real run then does.
  disc     discovery over a fake os_api: FIXED and REMOVABLE kept; network, disc, RAM disk and SUBST
           left out; not-ready, not-answering (a hung probe, never a second thread), cloud markers
           (also one that is the payload folder too), junctions onto a network drive, a share, a
           disc drive, a RAM disk, a letter with no volume or a drive of unknown type, a junction to
           a local volume, the marker order (a new folder beats a legacy one),
           SEM_FAILCRITICALERRORS first in every probe thread.
  cache    DriveCache re-probes on a changed bitmask or after 60 s, never otherwise; no discovery in
           test mode.
  roots    library_roots / payload_roots: the order, equal and nested roots once (a root inside a
           Mutant Shop root's pruned Games is its own root), a configured network path kept (also a
           legacy or custom folder that links onto a share), cloud and missing paths not walked, a
           cloud payload folder never active, a drive switched off by serial (across a letter
           change), the key namespace per root, drives_view's main and use, SEM_FAILCRITICALERRORS
           on the calling thread; test mode adds no drive.
  paywait  payload_roots while the payloads still wait in their 3.99.5 folder (its move deferred):
           the main drive's Mutant Shop that holds Game Mods is a root of its own (a game's mod
           placed there is read); not once the payloads are in Mutant Shop, nor when the config
           names a payload folder, nor without Game Mods there.
  keys     main-drive keys are 3.99.5's Library._register byte for byte (read from git 8401f8a),
           also for a file named like a drive key (the root picks the collision spelling, not the
           text); other drives' keys are PMSDRV-<SERIAL8>-<quote(basename)>, a collision numbered
           before the extension; unplugging a drive changes no remaining key's target.
  ident    item_identity / fold_copies: one item per identity, its copies, versions and sizes apart,
           packages with no content id kept apart by name.
  walk     walk_root: os.walk on a plain tree; a junction to a local folder followed, a junction
           loop walked once; links onto a network drive, a disc drive, a RAM disk, a letter with no
           volume, a drive of unknown type, into the cloud and a OneDrive folder pruned and listed;
           RESERVED_TOP pruned only at a Mutant Shop root; SEM_FAILCRITICALERRORS on the thread
           that walks, before its first read (stat, lstat, scandir).
  hash     rewrite_hash_keys / rewrite_hash_paths: prefixes and single files, never a sibling.
  eq       real_paths_equal across case, a \\\\?\\ prefix, slashes, a trailing separator, the
           administrative share of this PC.
  down     downgrade_safe_config (a pure function on a dict) and what 3.99.5's own Library.scan and
           payloads.source_root (git 8401f8a, run in a child process) find over the rewritten config.
  exit     the clean-up of a test's own <temp>\\pms-test-<pid>\\Mutant Shop at exit removes that
           folder, and never the folder a link left under that name points at (child processes).
  guard    every RealFs write (mkdir, rename both ends, rmdir, the journal) asks guard_write itself:
           refused under a real folder in a process with no audit hook (child processes).
  real     the real OsApi answers (shape only - it never depends on which drives this PC has).

Temporary folders and fake os_api / fs seams only: nothing here reads or writes the real folders
(the guard's audit hook is installed first, as a backstop; a child that runs without it only aims at
a folder that does not exist under a real one, so even a broken guard changes nothing).

    python tools/test_pc_folders.py               every part
    python tools/test_pc_folders.py <part> ...    those parts
    python tools/test_pc_folders.py --perturb     break each checked behaviour IN MEMORY (a patched
                                                  copy of pcfolders.py, never the file) and require
                                                  its check to go red; --perturb <text> runs the
                                                  perturbations whose name holds <text>
"""
# PERTURBED: ensure_main_tree creates the tree while a legacy folder waits -> tree: nothing under the new name while a legacy folder waits
# PERTURBED: ensure_main_tree makes Payloads while the payloads stay in a legacy folder -> tree: only the Games side while the payloads stay in a legacy folder
# PERTURBED: a fresh main drive gets no tree from migrate (S0 layout skipped) -> other: a fresh main drive gets the C2 tree through migrate
# PERTURBED: another drive gets the whole C2 tree -> other: another drive gets only what it had plus Games
# PERTURBED: the extra top-level folders not listed -> s1: the extra top-level folder moved with it is listed in the journal
# PERTURBED: RealFs.rename copies and deletes (shutil.copytree + rmtree) -> s1: never a copy
# PERTURBED: the journal rewritten on every run -> idem: a second run changes nothing
# PERTURBED: the layout makes folders that are there -> idem: a second run changes nothing
# PERTURBED: the games step skipped once the new folder exists -> crash: every file is in the new tree exactly once
# PERTURBED: a refused payload rename no longer defers the drive -> inuse: an open payload file defers the whole drive
# PERTURBED: an in-use refusal not recognised (_is_in_use False) -> inuse: an open games file defers the games move (in_use)
# PERTURBED: no compensation (run.undo skipped) -> comp: the first rename is renamed back
# PERTURBED: RealFs.rename uses os.replace -> merge: never os.replace or a copy
# PERTURBED: the games merge does not enter same-named folders (depth 0) -> merge: free names moved
# PERTURBED: folders left empty are not removed -> merge: folders left empty were removed
# PERTURBED: emptied folders removed shallowest first -> merge: a downgrade's empty legacy trees vanish entirely
# PERTURBED: the reparse precondition removed -> pre: a junction legacy folder is skipped (reparse)
# PERTURBED: the cloud precondition removed -> pre: a cloud payload folder is skipped (cloud)
# PERTURBED: the exe-inside precondition removed -> pre: the app inside the games folder skips it (exe_inside)
# PERTURBED: the same-volume precondition removed -> pre: a games folder on another volume is skipped (other_volume)
# PERTURBED: the games-inside precondition removed -> pre: Games inside the payload folder defers the drive (games_inside)
# PERTURBED: a drive switched off is migrated anyway -> pre: a drive switched off is not touched (off)
# PERTURBED: migrate's may_migrate() gate removed -> gate: test mode migrates nothing without may_migrate()
# PERTURBED: plan_only renames for real -> plan: plan_only changes nothing
# PERTURBED: network drives kept (_KEPT_TYPES + DRIVE_REMOTE) -> disc: network, disc, RAM disk and SUBST are left out
# PERTURBED: a SUBST letter not left out -> disc: network, disc, RAM disk and SUBST are left out
# PERTURBED: SEM_FAILCRITICALERRORS not asked for -> disc: every probe thread asked for SEM_FAILCRITICALERRORS first
# PERTURBED: a hung drive gets a new probe thread every time -> disc: a hung drive gets no second probe thread
# PERTURBED: a cloud marker folder used -> disc: a cloud marker folder is not used
# PERTURBED: a junction onto a network drive followed -> disc: a junction onto a network drive is not used
# PERTURBED: DriveCache re-probes on every tick -> cache: an unchanged bitmask within 60 s is not re-probed
# PERTURBED: equal and nested roots not folded (_dedupe_roots skipped) -> roots: equal and nested roots are walked once
# PERTURBED: the main drive's legacy games folder not a root -> roots: the order
# PERTURBED: removable drives before fixed ones -> roots: the order
# PERTURBED: a share not taken for a network path -> roots: a configured network path stays a root
# PERTURBED: test mode adds discovered drives and the legacy folder -> roots: test mode adds no drive and no legacy folder
# PERTURBED: the drive choice not read by serial (drive_use None) -> roots: a drive switched off stays off under another letter
# PERTURBED: base_key without the drive namespace -> keys: unplugging a drive changes no remaining key's target
# PERTURBED: register_key keeps a taken key -> keys: main-drive keys are 3.99.5's, byte for byte
# PERTURBED: item_identity without the size -> ident: different version or size -> different items
# PERTURBED: walk_root without the visited set -> walk: a junction loop is walked once
# PERTURBED: walk_root does not prune RESERVED_TOP -> walk: a Mutant Shop root never walks Games, Payloads, Homebrews or Game Mods
# PERTURBED: walk_root follows a link onto a network drive -> walk: a link onto a network drive is pruned and listed
# PERTURBED: the hash prefix without its separator -> hash: a sibling folder is not moved
# PERTURBED: real_paths_equal compares the raw strings -> eq: the same path in another spelling is equal
# PERTURBED: downgrade_safe_config does not replace the moved games folder -> down: local_paths names the moved games folder
# PERTURBED: downgrade_safe_config leaves payloads.root absent -> down: payloads.root is the main root
# PERTURBED: a payloads.root on another drive does not follow its folder -> down: a payloads.root on another drive follows its folder
# PERTURBED: a payload folder that is the cloud marker itself not checked -> disc: a cloud Mutant Shop that is the marker AND the payload folder is not used for payloads either
# PERTURBED: payload_roots turns a cloud marker that is the payload folder back on -> roots: payload_roots: a cloud Mutant Shop that is also the marker is listed cloud, never used
# PERTURBED: a legacy games folder linked onto a share listed cloud -> roots: the main drive's legacy games folder that links onto a share stays an active root, flagged network
# PERTURBED: a custom path linked onto a share not flagged network -> roots: a custom path that links onto a share is flagged network
# PERTURBED: the exit clean-up removes the folder without asking whether it is its own -> exit: the clean-up never empties the folder a link left under that name points at
# PERTURBED: the exit clean-up of the test's own root not registered -> exit: a test's own <temp>\pms-test-<pid>\Mutant Shop is removed when the process ends
# PERTURBED: a drive key numbered after its extension -> keys: a collision on another drive is numbered before the extension
# PERTURBED: a gone legacy folder journaled 'already' with nothing to show it was there -> other: a fresh start cut short before its journal, and a Mutant Shop made by hand, stay fresh
# PERTURBED: what the disk shows outweighs this drive's journal entry -> other: a games move that waits (a file in use) beside the layout: the next start invents no payload move
# PERTURBED: a config naming the legacy folder not taken as a sign it moved -> crash: cut short after both renames, the next start reports both moves
# PERTURBED: a root inside a Mutant Shop root's pruned Games counted as walked -> roots: a root inside the pruned Games of a Mutant Shop root is walked as its own root
# PERTURBED: a link onto a disc drive followed -> disc: a junction onto a disc drive is not used
# PERTURBED: walk_root follows a link onto a disc drive -> walk: a link onto a disc drive is pruned and listed
# PERTURBED: library_roots leaves the calling thread's error mode alone -> roots: library_roots asks SEM_FAILCRITICALERRORS for the calling thread before any read
# PERTURBED: walk_root leaves the walking thread's error mode alone -> walk: the walking thread asks SEM_FAILCRITICALERRORS before its first read
# PERTURBED: drives_view ignores a legacy payload folder -> roots: drives_view: a drive holding only a legacy payload folder is in use
# PERTURBED: ensure_main_tree waits for a legacy folder that never moves -> tree: a legacy folder that never moves (a link, another volume, the app inside) does not hold the tree back
# PERTURBED: migrate makes no new folder beside a legacy folder skipped for good -> other: a main drive whose only legacy folder is skipped for good still gets its new folder and the C2 tree, once
# PERTURBED: migrate makes no new folder when both legacy folders are skipped for good -> other: both legacy folders skipped for good: the new folder holds the Games side only
# PERTURBED: RealFs.mkdir without guard_write -> guard: RealFs.mkdir asks guard_write itself
# PERTURBED: RealFs.rename without guard_write on its source -> guard: RealFs.rename (its source) asks guard_write itself
# PERTURBED: RealFs.rename without guard_write on its destination -> guard: RealFs.rename (its destination) asks guard_write itself
# PERTURBED: RealFs.rmdir without guard_write -> guard: RealFs.rmdir asks guard_write itself
# PERTURBED: RealFs.write_text_atomic without guard_write -> guard: RealFs.write_text_atomic (the journal) asks guard_write itself
# PERTURBED: a legacy Mutant Games beats Mutant Shop\Games -> disc: the marker folder, first match wins
# PERTURBED: a legacy Mutant Games beats a Mutant Shop holding PS4 -> disc: the marker folder, first match wins
# PERTURBED: drives_view lets the main drive be switched off -> roots: drives_view: the main drive is always used
# PERTURBED: a package with no content id not named -> ident: two packages with a title id but no content id are told apart by their names
# PERTURBED: downgrade_safe_config neither replaces the moved games folder nor adds Games -> down: 3.99.5's own Library.scan (git 8401f8a) over the rewritten config registers every moved game
# PERTURBED: downgrade_safe_config leaves payloads.root absent (3.99.5 reads its old folder) -> down: 3.99.5's source_root (git 8401f8a) over the rewritten config finds the payloads
# PERTURBED: downgrade_safe_config ignores a main drive skipped for good -> down: a main drive whose legacy folders are skipped for good (its new folder made beside them) adds <main>\Games
# PERTURBED: an earlier step skipped for good taken as a sign the folder moved -> other: a legacy folder skipped for good and then removed by the user is no move: its step stays skipped, the config keeps its path
# PERTURBED: a games folder skipped for good taken as a sign the payloads moved -> other: a start cut short before its journal beside a games folder skipped for good invents no payload move
# PERTURBED: a new folder holding no Payloads or Homebrews taken as a moved payload folder -> other: a Mutant Shop\Games made by hand beside a legacy Mutant Games (no payload folder) journals no payload step
# PERTURBED: Games inside the payload folder counted a folder that never moves -> tree: Games inside the legacy payload folder (precondition 7) holds the tree back - its move waits for the user
# PERTURBED: walk_root asks for SEM_FAILCRITICALERRORS only after its first read (the stat of the root) -> walk: the walking thread asks SEM_FAILCRITICALERRORS before its first read
# PERTURBED: a link onto a RAM disk, a letter with no volume or an unknown drive followed (only a disc refused) -> disc: a junction onto a RAM disk, a letter with no volume or a drive of unknown type is not used
# PERTURBED: walk_root follows a link onto a RAM disk, a letter with no volume or an unknown drive -> walk: a link onto a RAM disk, a letter with no volume or a drive of unknown type is pruned and listed
# PERTURBED: register_key numbers a main-drive key by its text -> keys: main-drive keys are 3.99.5's, byte for byte (collisions .1 .2 included, also for a file named like a drive key)
# PERTURBED: a step skipped only because the drive was switched off not taken as a sign the folder moved -> crash: a drive switched off and then on: its games move cut short before its journal is reported by the next start (already), and the config follows it
# PERTURBED: a games move that waited (deferred) not taken as a sign the folder moved -> crash: a games move that waited (a file in use), then made by a start cut short before its journal, is reported by the next start (already, not deferred for good), and the config names the new games folder
# PERTURBED: the main drive's Mutant Shop\Game Mods not listed while the payloads wait in their 3.99.5 folder -> paywait: while the payloads wait in their 3.99.5 folder, the main Mutant Shop holding Game Mods is the second payload root
# PERTURBED: downgrade_safe_config names the new games folder twice when the list already holds it -> down: a 3.99.5 that put its folder back in front of the new one: the new place is named once
# PERTURBED: the config naming the legacy payload folder not taken as a sign it moved (p_seen without named(lp)) -> crash: a main drive with only a legacy payload folder (payloads.root names it), its move cut short before its journal: the next start reports it, and payload_root names a folder that is there
# PERTURBED: walk_root enters a Mutant Shop's payload side below its root -> walk: below its root a Mutant Shop folder's Payloads, Homebrews and Game Mods are not walked, nor a 3.99.5 payload folder; its Games and any other Payloads are
# PERTURBED: walk_root enters a 3.99.5 payload folder below its root -> walk: below its root a Mutant Shop folder's Payloads, Homebrews and Game Mods are not walked, nor a 3.99.5 payload folder; its Games and any other Payloads are
# PERTURBED: copy_dest makes the new folder while the move waits -> tree: while the move waits a copy lands in 3.99.5's games folder; once the new folder is there, in its Games
# PERTURBED: a folder the app made is not noted in the drive cache -> cache: a folder the app made is noted in its drive's record at once (no probe)
import ast
import contextlib
import hashlib
import io
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
from types import SimpleNamespace as NS
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
PF_FILE = os.path.join(COMPANION, "pcfolders.py")
if COMPANION not in sys.path:
    sys.path.insert(0, COMPANION)

# Importing it from a script in tools/ puts this process in test mode (PMS_TEST_MODE=1, a temporary
# PMS_CONFIG). The guard's audit hook goes in first: whatever a perturbation breaks, a write into a
# real folder raises instead of happening.
import pcfolders as _PF_IMPORTED                                        # noqa: E402
_PF_IMPORTED.install_guard_hook()

LG = "Mutant Games"
LP = "Mutant Payloads & HomeBrews"
MS = "Mutant Shop"
TAG_JUNCTION = 0xA0000003
IS_WIN = sys.platform == "win32"

RESULTS = []
ACTIVE = []                  # the perturbation in force: [(old, new)]


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print("  [%s] %s%s" % ("PASS" if ok else "FAIL", name,
                           ("  -> " + str(detail)[:200]) if detail and not ok else ""))
    return bool(ok)


class PerturbMiss(Exception):
    pass


def pf_source():
    """The text of companion/pcfolders.py with the perturbation in force applied (each text must
    match exactly once). The file itself is never changed."""
    with io.open(PF_FILE, encoding="utf-8") as f:
        text = f.read()
    for old, new in ACTIVE:
        n = text.count(old)
        if n != 1:
            raise PerturbMiss("pcfolders.py: the text to break occurs %d times, not once: %r"
                              % (n, old[:80]))
        text = text.replace(old, new)
    return text


def load_pf():
    """A fresh copy of companion/pcfolders.py, with the perturbation in force applied."""
    text = pf_source()
    mod = types.ModuleType("pcfolders_under_test")
    mod.__file__ = PF_FILE
    exec(compile(text, PF_FILE, "exec"), mod.__dict__)
    return mod


def run_child(tmp, name, script, args=(), env_extra=None):
    """Run `script` in a fresh Python whose `import pcfolders` is the module under test (the
    perturbation in force applied), from a new folder under `tmp` that is not named tools, with no
    PMS_* variable of this process (env_extra adds its own). Returns (its last line as JSON or
    {"error": ...}, the CompletedProcess)."""
    d = os.path.join(tmp, name)
    os.makedirs(d)
    with io.open(os.path.join(d, "pcfolders.py"), "w", encoding="utf-8") as f:
        f.write(pf_source())
    with io.open(os.path.join(d, "child.py"), "w", encoding="utf-8") as f:
        f.write(script)
    e = dict((k, v) for k, v in os.environ.items() if not k.startswith("PMS_") and k != "PYTHONPATH")
    e.update(env_extra or {})
    r = subprocess.run([sys.executable, "-B", os.path.join(d, "child.py")] + list(args), cwd=d, env=e,
                       capture_output=True, text=True, encoding="utf-8", timeout=180)
    try:
        doc = json.loads((r.stdout or "").strip().splitlines()[-1])
    except (ValueError, IndexError):
        doc = {"error": ((r.stderr or "") + (r.stdout or ""))[-600:], "rc": r.returncode}
    return doc, r


# --------------------------------------------------------------------------------------------- #
# Helpers: temporary trees, the environment, spies                                               #
# --------------------------------------------------------------------------------------------- #
def nc(p):
    return os.path.normcase(os.path.abspath(p))


def mk(path, data=b"", mtime=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    if mtime is not None:
        os.utime(path, (mtime, mtime))


def snapshot(root, skip_top=()):
    """{relative path: (size, mtime_ns, sha1)} of every file under root."""
    out = {}
    if not os.path.isdir(root):
        return out
    for dp, ds, fs in os.walk(root):
        if os.path.normcase(dp) == os.path.normcase(root):
            ds[:] = [d for d in ds if d not in skip_top]
        for f in fs:
            p = os.path.join(dp, f)
            st = os.stat(p)
            with open(p, "rb") as h:
                dig = hashlib.sha1(h.read()).hexdigest()
            out[os.path.relpath(p, root)] = (st.st_size, st.st_mtime_ns, dig)
    return out


def all_dirs(root):
    out = set()
    for dp, ds, _fs in os.walk(root):
        for d in ds:
            out.add(os.path.relpath(os.path.join(dp, d), root))
    return out


def contents(root):
    """Sorted list of the sha1 of every file under root (a multiset: nothing lost, nothing doubled)."""
    return sorted(v[2] for v in snapshot(root).values())


@contextlib.contextmanager
def env(**kw):
    saved = {}
    for k, v in kw.items():
        saved[k] = os.environ.get(k)
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    try:
        yield
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def fake_drive(path):
    """may_migrate() True: a test that asked for it, on a fake system drive inside the temp folder."""
    return env(PMS_SYSTEM_DRIVE=path, PMS_ALLOW_MIGRATION="1")


def sandbox(path):
    """Test mode as every test runs: the fake drive is where the code LOOKS, nothing may migrate."""
    return env(PMS_SYSTEM_DRIVE=path, PMS_ALLOW_MIGRATION=None)


class Forbidden(AssertionError):
    pass


@contextlib.contextmanager
def no_copies(tree):
    """shutil.copy/copy2/copyfile/copytree/rmtree/move raise, and os.replace raises for a path in
    `tree`, for as long as it lasts; the calls are listed."""
    calls = []
    saved = {}

    def deny(name):
        def f(*a, **k):
            calls.append((name, [str(x) for x in a[:2]]))
            raise Forbidden("%s called during the migration" % name)
        return f

    for name in ("copy", "copy2", "copyfile", "copytree", "rmtree", "move"):
        saved[name] = getattr(shutil, name)
        setattr(shutil, name, deny("shutil." + name))
    real_replace = os.replace
    t = nc(tree).rstrip("\\/") + os.sep

    def replace(src, dst, *a, **k):
        if (nc(dst) + os.sep).startswith(t) or (nc(src) + os.sep).startswith(t):
            calls.append(("os.replace", [str(src), str(dst)]))
            raise Forbidden("os.replace into the tree")
        return real_replace(src, dst, *a, **k)

    os.replace = replace
    try:
        yield calls
    finally:
        os.replace = real_replace
        for name, fn in saved.items():
            setattr(shutil, name, fn)


@contextlib.contextmanager
def spy_os():
    """Count os.rename / os.mkdir / os.rmdir / os.replace calls (they still happen)."""
    calls = []
    saved = {}
    for name in ("rename", "mkdir", "rmdir", "replace"):
        real = getattr(os, name)
        saved[name] = real

        def make(n, r):
            def f(*a, **k):
                calls.append((n, [str(x) for x in a[:2]]))
                return r(*a, **k)
            return f
        setattr(os, name, make(name, real))
    try:
        yield calls
    finally:
        for name, fn in saved.items():
            setattr(os, name, fn)


class Crash(BaseException):
    """A start cut short (the process dies): never caught by the code under test."""


class SpyFs(object):
    """The migration's fs seam over a real temporary tree: counts every change; can refuse renames
    of given sources (a file in use, winerror 32), crash after N renames, and lie about attributes
    (lstat) and volumes (stat)."""

    def __init__(self, pf, refuse=(), crash_after=None, attrs=None, devs=None):
        self.inner = pf.RealFs()
        self.calls = []
        self.refuse = set(nc(p) for p in refuse)
        self.attempts = {}
        self.crash_after = crash_after
        self.renamed = 0
        self.attrs = dict((nc(k), v) for k, v in (attrs or {}).items())
        self.devs = dict((nc(k), v) for k, v in (devs or {}).items())

    def isdir(self, p):
        return self.inner.isdir(p)

    def exists(self, p):
        return self.inner.exists(p)

    def lstat(self, p):
        a = self.attrs.get(nc(p))
        if a is not None:
            st = self.inner.lstat(p)
            return NS(st_file_attributes=a[0], st_reparse_tag=a[1], st_dev=st.st_dev, st_ino=st.st_ino)
        return self.inner.lstat(p)

    def stat(self, p):
        st = self.inner.stat(p)
        d = self.devs.get(nc(p))
        if d is not None:
            return NS(st_dev=d, st_ino=st.st_ino, st_size=st.st_size, st_mtime=st.st_mtime)
        return st

    def listdir(self, p):
        return self.inner.listdir(p)

    def mkdir(self, p):
        self.calls.append(("mkdir", p))
        self.inner.mkdir(p)

    def rename(self, s, d):
        self.calls.append(("rename", s, d))
        if nc(s) in self.refuse:
            self.attempts[nc(s)] = self.attempts.get(nc(s), 0) + 1
            raise PermissionError(13, "in use (test)", s, 32)
        self.inner.rename(s, d)
        self.renamed += 1
        if self.crash_after and self.renamed >= self.crash_after:
            raise Crash()

    def rmdir(self, p):
        self.calls.append(("rmdir", p))
        self.inner.rmdir(p)

    def read_text(self, p):
        return self.inner.read_text(p)

    def write_text_atomic(self, p, t):
        self.calls.append(("write", p))
        self.inner.write_text_atomic(p, t)

    def renames(self):
        return [(c[1], c[2]) for c in self.calls if c[0] == "rename"]


def noop_sleep(_s):
    pass


class Sleeps(object):
    def __init__(self):
        self.seen = []

    def __call__(self, s):
        self.seen.append(s)


S1_FILES = {
    LG + r"\PS4\Alpha Game (CUSA00001)\alpha.pkg": b"alpha" * 20,
    LG + r"\PS4\beta.pkg": b"beta",
    LG + r"\PS5\DIGGING_GAME.pkg": b"dig",
    LP + r"\Payloads\PS5\kstuff\kstuff.elf": b"\x7fELF-kstuff",
    LP + r"\Homebrews\PS4\Xplorer\PS4-Xplorer 2.0 (LAPY20009) - 2.08.pkg": b"xplorer",
    LP + r"\Extras\readme.txt": b"readme",
}


def build(drive, files):
    for i, (rel, data) in enumerate(sorted(files.items())):
        mk(os.path.join(drive, rel), data, mtime=1600000000 + i * 61)


def new_drive(tmp, name):
    d = os.path.join(tmp, name)
    os.makedirs(d, exist_ok=True)
    return d + os.sep


def cfg_dir(tmp, name="cfg"):
    d = os.path.join(tmp, name)
    os.makedirs(d, exist_ok=True)
    return d


JUNCTIONS = []


def junction(target, link):
    import _winapi
    _winapi.CreateJunction(target, link)
    JUNCTIONS.append(link)


def drop_junctions():
    for j in reversed(JUNCTIONS):
        try:
            os.rmdir(j)
        except OSError:
            pass
    del JUNCTIONS[:]


def step(res, sid):
    for e in (res.get("drives") or {}).values():
        for s in e.get("steps") or ():
            if s.get("id") == sid:
                return s
    return {}


def entry(res):
    es = list((res.get("drives") or {}).values())
    return es[0] if es else {}


# --------------------------------------------------------------------------------------------- #
# layout: the tree and where things are                                                          #
# --------------------------------------------------------------------------------------------- #
def section_layout(PF, tmp):
    j = os.path.join
    want = ("Game Mods", j("Game Mods", "PS4"), j("Game Mods", "PS5"), "Games", j("Games", "PS4"),
            j("Games", "PS5"), "Homebrews", j("Homebrews", "PS4"), j("Homebrews", "PS5"), "Payloads",
            j("Payloads", "PS4"), j("Payloads", "PS5"), "Updates")
    # REWRITTEN 4.0.1: the Updates folder (companion/updates.py) is made with the rest, and no library walk enters it.
    check("layout: MAIN_TREE is the C2 tree, parents first", PF.MAIN_TREE == want, PF.MAIN_TREE)
    check("layout: RESERVED_TOP is Games, Payloads, Homebrews, Game Mods, Updates",
          set(PF.RESERVED_TOP) == {"Games", "Payloads", "Homebrews", "Game Mods", "Updates"})
    fake = new_drive(tmp, "fakeC")
    os.makedirs(j(fake, LP, "Payloads"))
    with sandbox(fake):
        mr = PF.main_root({})
        check("layout: test mode: main_root is the test's own temporary Mutant Shop",
              mr == j(PF._test_dir(), MS), mr)
        check("layout: test mode: payload_root is never a legacy folder (the fake drive holds one)",
              PF.payload_root({}) == mr, PF.payload_root({}))
        check("layout: test mode: main_drive is system_drive()", PF.main_drive({}) == PF.system_drive())
        x = j(tmp, "custom main")
        c = {"library": {"main_root": x}, "payloads": {"root": j(tmp, "pay")}}
        check("layout: library.main_root and payloads.root win",
              PF.main_root(c) == x and PF.payload_root(c) == j(tmp, "pay"))
        check("layout: games_root is <main root>\\Games", PF.games_root(c) == j(x, "Games"))
        check("layout: copy_dest is <games root>\\PS4|PS5, anything else the games root",
              PF.copy_dest(c, "ps5") == j(x, "Games", "PS5") and PF.copy_dest(c, "PS4") == j(x, "Games", "PS4")
              and PF.copy_dest(c, "BACKUP") == j(x, "Games", "") and PF.copy_dest(c, None) == j(x, "Games", ""))
    dirs = set()

    def isdir(p):
        return os.path.normcase(p) in dirs
    check("layout: main_drive: nothing there -> the system drive",
          PF._main_drive_for({}, isdir, "D:\\") == "D:\\")
    dirs = {os.path.normcase("C:\\" + LG)}
    check("layout: main_drive: Windows on D: with C:\\Mutant Games keeps C: (3.99.5 wrote C: as a literal)",
          PF._main_drive_for({}, isdir, "D:\\") == "C:\\")
    dirs = {os.path.normcase("C:\\" + MS)}
    check("layout: main_drive: C:\\Mutant Shop keeps C:", PF._main_drive_for({}, isdir, "D:\\") == "C:\\")
    dirs = {os.path.normcase("E:\\Lib"), os.path.normcase("C:\\" + LG)}
    check("layout: main_drive: the drive of library.root when that folder is there",
          PF._main_drive_for({"library": {"root": "E:\\Lib"}}, isdir, "D:\\") == "E:\\")
    check("layout: main_drive: a library.root that is gone falls through",
          PF._main_drive_for({"library": {"root": "F:\\Gone"}}, isdir, "D:\\") == "C:\\")
    fake2 = new_drive(tmp, "fakeC2")
    with fake_drive(fake2):
        check("layout: under may_migrate the main root is the fake drive's Mutant Shop",
              PF.may_migrate() and PF.main_root({}) == j(fake2, MS), PF.main_root({}))
        check("layout: payload_root: nothing there -> the main root", PF.payload_root({}) == j(fake2, MS))
        os.makedirs(j(fake2, LP))
        check("layout: payload_root: the legacy payload folder while its move waits",
              PF.payload_root({}) == j(fake2, LP), PF.payload_root({}))
        os.makedirs(j(fake2, MS, "Payloads"))
        check("layout: payload_root: the main root once it holds Payloads",
              PF.payload_root({}) == j(fake2, MS), PF.payload_root({}))


# --------------------------------------------------------------------------------------------- #
# tree: ensure_main_tree                                                                          #
# --------------------------------------------------------------------------------------------- #
def section_tree(PF, tmp):
    j = os.path.join
    fake = new_drive(tmp, "treeC")
    with fake_drive(fake):
        spy = SpyFs(PF)
        r = PF.ensure_main_tree({}, fs=spy)
        got = all_dirs(fake)
        want = {MS} | set(j(MS, d) for d in PF.MAIN_TREE)
        check("tree: a fresh PC gets exactly the C2 tree", r.get("ok") and got == want,
              sorted(got ^ want))
        check("tree: no legacy folder is created", not os.path.exists(j(fake, LG))
              and not os.path.exists(j(fake, LP)))
        spy2 = SpyFs(PF)
        r2 = PF.ensure_main_tree({}, fs=spy2)
        check("tree: a second call creates nothing", r2.get("ok") and not r2.get("created")
              and not spy2.calls, spy2.calls)
    fake = new_drive(tmp, "treeC2")
    os.makedirs(j(fake, LP, "Payloads", "PS5"))
    with fake_drive(fake):
        spy = SpyFs(PF)
        r = PF.ensure_main_tree({}, fs=spy)
        check("tree: nothing under the new name while a legacy folder waits",
              r.get("deferred") and not spy.calls and not os.path.exists(j(fake, MS)), r)
        os.makedirs(j(fake, MS, "Games"))
        spy = SpyFs(PF)
        r = PF.ensure_main_tree({}, fs=spy)
        made = set(os.path.relpath(p, fake) for p in r.get("created") or ())
        check("tree: only the Games side while the payloads stay in a legacy folder",
              r.get("ok") and made == {j(MS, "Games", "PS4"), j(MS, "Games", "PS5")}
              and PF.payload_root({}) == j(fake, LP), sorted(made))
        r = PF.ensure_main_tree({"payloads": {"root": j(tmp, "elsewhere")}}, fs=SpyFs(PF))
        check("tree: a configured payloads.root lets the whole tree be made",
              r.get("ok") and os.path.isdir(j(fake, MS, "Payloads", "PS5")), r)
    # A legacy games folder that never moves (C3 preconditions 2-4) holds nothing back: the tree is
    # made beside it - and one whose move can still happen still holds it back.
    got = []
    for label in ("reparse", "other_volume", "exe_inside", "movable"):
        fake = new_drive(tmp, "treeSkip-" + label)
        mk(j(fake, LG, "PS4", "a.pkg"), b"a")
        keep = ()
        if label == "reparse":
            spy = SpyFs(PF, attrs={j(fake, LG): (0x410, TAG_JUNCTION)})
        elif label == "other_volume":
            spy = SpyFs(PF, devs={j(fake, LG): 0x12345678})
        else:
            spy = SpyFs(PF)
            if label == "exe_inside":
                keep = [j(fake, LG, "app", "PKG-MUTANT-SHOP.exe")]
        with fake_drive(fake):
            r = PF.ensure_main_tree({}, fs=spy, keep_out=keep)
        made = all(os.path.isdir(j(fake, MS, d)) for d in PF.MAIN_TREE)
        got.append((label, bool(r.get("ok")), bool(r.get("deferred")), made,
                    os.path.isfile(j(fake, LG, "PS4", "a.pkg"))))
    check("tree: a legacy folder that never moves (a link, another volume, the app inside) does not hold "
          "the tree back; one that can still move does",
          got == [("reparse", True, False, True, True), ("other_volume", True, False, True, True),
                  ("exe_inside", True, False, True, True), ("movable", False, True, False, True)], got)
    # Games inside the legacy payload folder (C3 precondition 7) is no "never moves": the move waits
    # for the user to take that Games out, so the new name stays free for its one rename.
    gi = new_drive(tmp, "treeGamesInside")
    os.makedirs(j(gi, LP, "Games", "PS4"))
    os.makedirs(j(gi, LP, "Payloads", "PS5"))
    with fake_drive(gi):
        spy = SpyFs(PF)
        r = PF.ensure_main_tree({}, fs=spy)
    check("tree: Games inside the legacy payload folder (precondition 7) holds the tree back - its move "
          "waits for the user",
          r.get("deferred") and not r.get("ok") and not spy.calls and not os.path.exists(j(gi, MS))
          and os.path.isdir(j(gi, LP, "Games", "PS4")), r)
    # A copy from another PC while the move waits lands where the 3.99.5 folder is (C3: nothing under
    # the new name) - and in the games root once nothing waits.
    cw = new_drive(tmp, "treeCopyWait")
    mk(j(cw, LP, "Payloads", "PS5", "x.elf"), b"x")
    with fake_drive(cw):
        waiting = (PF.copy_dest({}, "PS5"), PF.copy_dest({}, "ps4"), PF.games_folder_now({}))
        os.makedirs(j(cw, MS, "Games"))
        moved = (PF.copy_dest({}, "PS5"), PF.games_folder_now({}))
    check("tree: while the move waits a copy lands in 3.99.5's games folder; once the new folder is there, "
          "in its Games",
          [nc(x) for x in waiting] == [nc(j(cw, LG, "PS5")), nc(j(cw, LG, "PS4")), nc(j(cw, LG))]
          and [nc(x) for x in moved] == [nc(j(cw, MS, "Games", "PS5")), nc(j(cw, MS, "Games"))]
          and not os.path.exists(j(cw, LG)), (waiting, moved))


# --------------------------------------------------------------------------------------------- #
# other: S0 through migrate, and a drive that is not the main one                               #
# --------------------------------------------------------------------------------------------- #
def section_other(PF, tmp):
    j = os.path.join
    fake = new_drive(tmp, "freshC")
    jp = j(cfg_dir(tmp, "freshC-cfg"), PF.JOURNAL_NAME)
    with fake_drive(fake):
        spy = SpyFs(PF)
        res = PF.migrate({}, jp, fs=spy, drive=fake, main=True, sleep=noop_sleep)
        got = all_dirs(fake)
        want = {MS} | set(j(MS, d) for d in PF.MAIN_TREE)
        check("other: a fresh main drive gets the C2 tree through migrate (state fresh)",
              entry(res).get("state") == "fresh" and got == want and not spy.renames(),
              (entry(res), sorted(got ^ want)))
        spy2 = SpyFs(PF)
        res2 = PF.migrate({}, jp, fs=spy2, drive=fake, main=True, sleep=noop_sleep)
        check("other: a fresh drive's second start changes nothing and stays fresh",
              not spy2.calls and entry(res2).get("state") == "fresh", (spy2.calls, entry(res2)))
    d0 = new_drive(tmp, "emptyD")
    jd = j(cfg_dir(tmp, "emptyD-cfg"), PF.JOURNAL_NAME)
    with fake_drive(new_drive(tmp, "mainForD")):
        spy = SpyFs(PF)
        res = PF.migrate({}, jd, fs=spy, drive=d0, main=False, serial="1111AAAA", sleep=noop_sleep)
    check("other: another drive with no folder of ours: nothing made, nothing journaled",
          res["run"]["state"] == "none" and not spy.calls and not all_dirs(d0) and not res["drives"],
          (res["run"], spy.calls))
    d1 = new_drive(tmp, "otherD")
    build(d1, S1_FILES)
    every = contents(d1)
    jo = j(cfg_dir(tmp, "otherD-cfg"), PF.JOURNAL_NAME)
    with fake_drive(new_drive(tmp, "mainForD1")):
        res = PF.migrate({}, jo, fs=SpyFs(PF), drive=d1, main=False, serial="0x2222bbbb", sleep=noop_sleep)
    got = all_dirs(j(d1, MS))
    check("other: another drive gets only what it had plus Games",
          entry(res).get("state") == "done" and "Game Mods" not in got
          and j("Payloads", "PS4") not in got and j("Homebrews", "PS5") not in got
          and j("Games", "PS4") in got and contents(j(d1, MS)) == every, sorted(got))
    check("other: its journal entry is keyed by the volume serial, not main",
          list(res["drives"]) == ["2222BBBB"] and entry(res).get("main") is False
          and res["run"]["serial"] == "2222BBBB", list(res["drives"]))
    # No invented moves: a fresh start cut short after its tree but before its journal, and a
    # Mutant Shop made by hand, are fresh on the main drive (no "already" from folders that never
    # existed) and not journaled on another drive.
    cut = new_drive(tmp, "cutC")
    jc = j(cfg_dir(tmp, "cutC-cfg"), PF.JOURNAL_NAME)
    hand = new_drive(tmp, "handC")
    os.makedirs(j(hand, MS, "Games", "PS4"))
    jh = j(cfg_dir(tmp, "handC-cfg"), PF.JOURNAL_NAME)
    with fake_drive(cut):
        PF.migrate({}, jc, fs=SpyFs(PF), drive=cut, main=True, sleep=noop_sleep, write=False)
        r_cut = PF.migrate({}, jc, fs=SpyFs(PF), drive=cut, main=True, sleep=noop_sleep)
    with fake_drive(hand):
        r_hand = PF.migrate({}, jh, fs=SpyFs(PF), drive=hand, main=True, sleep=noop_sleep)
    hd = new_drive(tmp, "handD")
    os.makedirs(j(hd, MS, "Games", "PS4"))
    jhd = j(cfg_dir(tmp, "handD-cfg"), PF.JOURNAL_NAME)
    with fake_drive(new_drive(tmp, "mainForHandD")):
        r_hd = PF.migrate({}, jhd, fs=SpyFs(PF), drive=hd, main=False, serial="3333CCCC", sleep=noop_sleep)
    check("other: a fresh start cut short before its journal, and a Mutant Shop made by hand, stay fresh "
          "(no invented moves); another drive's is not journaled",
          entry(r_cut).get("state") == "fresh" and not entry(r_cut).get("steps")
          and entry(r_hand).get("state") == "fresh" and not entry(r_hand).get("steps")
          and all(os.path.isdir(j(hand, MS, d)) for d in PF.MAIN_TREE)
          and r_hd["run"]["state"] == "none" and not r_hd["drives"],
          (entry(r_cut), entry(r_hand), r_hd["run"]["state"], r_hd["drives"]))
    # A main drive whose legacy folders are all skipped for good still gets its new folder and its
    # layout (C3 S1 "mkdir when no legacy payload root"); the legacy folders stay where they are.
    got = []
    for label in ("reparse", "other_volume", "exe_inside"):
        fake = new_drive(tmp, "skipG-" + label)
        mk(j(fake, LG, "PS4", "a.pkg"), b"a")
        jg = j(cfg_dir(tmp, "skipG-cfg-" + label), PF.JOURNAL_NAME)
        keep = ()
        if label == "reparse":
            mkspy = lambda: SpyFs(PF, attrs={j(fake, LG): (0x410, TAG_JUNCTION)})     # noqa: E731
        elif label == "other_volume":
            mkspy = lambda: SpyFs(PF, devs={j(fake, LG): 0x12345678})                 # noqa: E731
        else:
            mkspy = lambda: SpyFs(PF)                                                  # noqa: E731
            keep = [j(fake, LG, "app", "PKG-MUTANT-SHOP.exe")]
        with fake_drive(fake):
            r1 = PF.migrate({}, jg, fs=mkspy(), drive=fake, main=True, sleep=noop_sleep, keep_out=keep)
            spy2 = mkspy()
            r2 = PF.migrate({}, jg, fs=spy2, drive=fake, main=True, sleep=noop_sleep, keep_out=keep)
            t = PF.ensure_main_tree({}, fs=mkspy(), keep_out=keep)
            pr = PF.payload_root({})
        got.append((label, entry(r1).get("state"), step(r1, "games").get("why"),
                    all(os.path.isdir(j(fake, MS, d)) for d in PF.MAIN_TREE),
                    os.path.isfile(j(fake, LG, "PS4", "a.pkg")),
                    not spy2.calls and entry(r2) == entry(r1) and not r2["run"]["journal_written"],
                    bool(t.get("ok")) and not t.get("created"), pr == j(fake, MS)))
    check("other: a main drive whose only legacy folder is skipped for good still gets its new folder and "
          "the C2 tree, once (the next start changes nothing and invents no move)",
          got == [(lb, "skipped", lb, True, True, True, True, True)
                  for lb in ("reparse", "other_volume", "exe_inside")], got)
    both = new_drive(tmp, "skipBoth")
    build(both, S1_FILES)
    jb = j(cfg_dir(tmp, "skipBoth-cfg"), PF.JOURNAL_NAME)
    spy = SpyFs(PF, attrs={j(both, LP): (0x400010, 0), j(both, LG): (0x410, TAG_JUNCTION)})
    with fake_drive(both):
        rb = PF.migrate({}, jb, fs=spy, drive=both, main=True, sleep=noop_sleep)
        prb = PF.payload_root({})
    made = all_dirs(j(both, MS)) if os.path.isdir(j(both, MS)) else None
    check("other: both legacy folders skipped for good: the new folder holds the Games side only and the "
          "payloads stay where they are",
          entry(rb).get("state") == "skipped" and made == {"Games", j("Games", "PS4"), j("Games", "PS5")}
          and prb == j(both, LP) and not spy.renames(), (entry(rb), made, prb))
    # A step skipped for good is no sign of a move: the user then removes that legacy folder (it was
    # a link) - the next start keeps the step as it was, and the config keeps its path (nothing in
    # local_paths is replaced as if it had moved).
    rm = new_drive(tmp, "goneSkipC")
    mk(j(rm, LG, "PS4", "a.pkg"), b"a")
    jrm = j(cfg_dir(tmp, "goneSkipC-cfg"), PF.JOURNAL_NAME)
    cfg_rm = {"library": {"local_paths": [j(rm, LG)]}}
    with fake_drive(rm):
        r1 = PF.migrate(cfg_rm, jrm, fs=SpyFs(PF, attrs={j(rm, LG): (0x410, TAG_JUNCTION)}), drive=rm,
                        main=True, sleep=noop_sleep)
        shutil.rmtree(j(rm, LG))                    # the user removes the (fake) link
        spy2 = SpyFs(PF)
        r2 = PF.migrate(cfg_rm, jrm, fs=spy2, drive=rm, main=True, sleep=noop_sleep)
        n2, _ch = PF.downgrade_safe_config(cfg_rm, r2, PF.main_root({}))
    check("other: a legacy folder skipped for good and then removed by the user is no move: its step stays "
          "skipped, the config keeps its path",
          step(r1, "games").get("result") == "skipped" and entry(r2) == entry(r1) and not spy2.calls
          and not r2["run"]["journal_written"]
          and n2["library"]["local_paths"] == [j(rm, MS, "Games"), j(rm, LG)],
          (entry(r1), entry(r2), spy2.calls, n2.get("library")))
    # The same first start cut short before its journal: the layout made Payloads beside a games
    # folder that never moves - no payload folder was ever there, so none is "already" moved. Also a
    # games folder whose destination Games is a link (made by hand), and the app inside it.
    got = []
    for label in ("reparse", "other_volume", "exe_inside", "dest_link"):
        ct = new_drive(tmp, "cutSkip-" + label)
        mk(j(ct, LG, "PS4", "a.pkg"), b"a")
        jct = j(cfg_dir(tmp, "cutSkip-cfg-" + label), PF.JOURNAL_NAME)
        cfg_ct = {"library": {"local_paths": [j(ct, LG)]}}
        keep = ()
        if label == "reparse":
            mkspy = lambda: SpyFs(PF, attrs={j(ct, LG): (0x410, TAG_JUNCTION)})       # noqa: E731
        elif label == "other_volume":
            mkspy = lambda: SpyFs(PF, devs={j(ct, LG): 0x12345678})                   # noqa: E731
        elif label == "dest_link":
            os.makedirs(j(ct, MS, "Games"))
            mkspy = lambda: SpyFs(PF, attrs={j(ct, MS, "Games"): (0x410, TAG_JUNCTION)})  # noqa: E731
        else:
            mkspy = lambda: SpyFs(PF)                                                  # noqa: E731
            keep = [j(ct, LG, "app", "PKG-MUTANT-SHOP.exe")]
        with fake_drive(ct):
            PF.migrate(cfg_ct, jct, fs=mkspy(), drive=ct, main=True, sleep=noop_sleep, keep_out=keep,
                       write=False)
            r3 = PF.migrate(cfg_ct, jct, fs=mkspy(), drive=ct, main=True, sleep=noop_sleep, keep_out=keep)
        got.append((label, entry(r3).get("state"),
                    [(s["id"], s["result"]) for s in entry(r3).get("steps") or ()],
                    os.path.isdir(j(ct, MS, "Payloads"))))
    check("other: a start cut short before its journal beside a games folder skipped for good invents no "
          "payload move (the layout made Payloads, nothing moved)",
          got == [(lb, "skipped", [("games", "skipped")], True)
                  for lb in ("reparse", "other_volume", "exe_inside", "dest_link")], got)
    # A Mutant Shop\Games made by hand beside a legacy Mutant Games, and no payload folder anywhere:
    # the new folder holds no Payloads or Homebrews, so nothing shows a payload folder moved.
    hg = new_drive(tmp, "handGamesC")
    mk(j(hg, LG, "PS4", "a.pkg"), b"a")
    os.makedirs(j(hg, MS, "Games", "PS5"))
    jhg = j(cfg_dir(tmp, "handGamesC-cfg"), PF.JOURNAL_NAME)
    with fake_drive(hg):
        rhg = PF.migrate({}, jhg, fs=SpyFs(PF), drive=hg, main=True, sleep=noop_sleep)
    check("other: a Mutant Shop\\Games made by hand beside a legacy Mutant Games (no payload folder) "
          "journals no payload step",
          [(s["id"], s["result"]) for s in entry(rhg).get("steps") or ()] == [("games", "moved")]
          and os.path.isfile(j(hg, MS, "Games", "PS4", "a.pkg")), entry(rhg))
    # A games move that waits (a file in use) on a drive with no payload folder: the layout made
    # Payloads beside it; this drive's journal entry lists no payload folder, so the next start
    # (the file still open) invents no payload move.
    wt = new_drive(tmp, "waitGamesC")
    mk(j(wt, LG, "PS4", "a.pkg"), b"a")
    jwt = j(cfg_dir(tmp, "waitGamesC-cfg"), PF.JOURNAL_NAME)
    busy = [j(wt, LG), j(wt, LG, "PS4", "a.pkg")]
    with fake_drive(wt):
        rw1 = PF.migrate({}, jwt, fs=SpyFs(PF, refuse=busy), drive=wt, main=True, sleep=noop_sleep)
        rw2 = PF.migrate({}, jwt, fs=SpyFs(PF, refuse=busy), drive=wt, main=True, sleep=noop_sleep)
    check("other: a games move that waits (a file in use) beside the layout: the next start invents no "
          "payload move",
          [(s["id"], s["result"], s["why"]) for s in entry(rw1).get("steps") or ()]
          == [("games", "deferred", "in_use")]
          and [(s["id"], s["result"]) for s in entry(rw2).get("steps") or ()] == [("games", "deferred")]
          and os.path.isdir(j(wt, MS, "Payloads")) and os.path.isfile(j(wt, LG, "PS4", "a.pkg")),
          (entry(rw1), entry(rw2)))


# --------------------------------------------------------------------------------------------- #
# s1: legacy only                                                                                 #
# --------------------------------------------------------------------------------------------- #
def run_s1(PF, tmp, name, fs=None, **kw):
    fake = new_drive(tmp, name)
    build(fake, S1_FILES)
    jp = os.path.join(cfg_dir(tmp, name + "-cfg"), PF.JOURNAL_NAME)
    fs = fs if fs is not None else SpyFs(PF)
    return fake, jp, fs


def section_s1(PF, tmp):
    j = os.path.join
    fake, jp, spy = run_s1(PF, tmp, "s1C")
    before_p = snapshot(j(fake, LP))
    before_g = snapshot(j(fake, LG))
    cfg399 = {"library": {"local_paths": [j(fake, LG)], "sources_file": "sources.json"}, "config_rev": 1}
    hp = j(tmp, "s1C-cfg", "hashes.json")
    hk = dict(("%s|%d|%d" % (j(fake, LG, rel), v[0], v[1] // 10 ** 9), "sha-" + v[2])
              for rel, v in before_g.items())
    hk["X:\\Elsewhere\\x.pkg|1|1"] = "sha-x"
    with io.open(hp, "w", encoding="utf-8") as f:
        json.dump(hk, f)
    res, err = None, ""
    with fake_drive(fake):
        with no_copies(fake) as forbidden:
            try:
                res = PF.migrate(cfg399, jp, fs=spy, drive=fake, main=True, sleep=noop_sleep)
            except BaseException as e:            # noqa: BLE001 - the class is the finding
                err = "%s: %s" % (type(e).__name__, e)
        check("s1: never a copy (no shutil copy/rmtree/move, no os.replace into the tree)",
              not forbidden and not err, forbidden or err)
        if res is None:
            check("s1: the migration ran", False, err)
            return
        renames = spy.renames()
        check("s1: two renames - the payload folder to Mutant Shop, the games folder to Games",
              renames == [(j(fake, LP), j(fake, MS)), (j(fake, LG), j(fake, MS, "Games"))], renames)
        check("s1: the legacy folders are gone", not os.path.exists(j(fake, LP))
              and not os.path.exists(j(fake, LG)))
        check("s1: every payload file kept its relative path, size, mtime and bytes",
              snapshot(j(fake, MS), skip_top=("Games",)) == before_p)
        check("s1: every game kept its relative path, size, mtime and bytes",
              snapshot(j(fake, MS, "Games")) == before_g)
        check("s1: the C2 layout is complete", all(os.path.isdir(j(fake, MS, d)) for d in PF.MAIN_TREE))
        e = entry(res)
        check("s1: journal done, both steps moved",
              e.get("state") == "done" and step(res, "payloads").get("result") == "moved"
              and step(res, "games").get("result") == "moved" and e.get("main") is True, e)
        try:
            with io.open(jp, encoding="utf-8") as f:
                on_disk = json.load(f)
        except Exception as ex:                   # noqa: BLE001
            on_disk = {"error": str(ex)}
        mine = dict((k, v) for k, v in res.items() if k != "run")
        check("s1: the journal beside the config is what migrate returned",
              on_disk == mine and on_disk.get("schema") == 1 and on_disk.get("app") == "4.0.0",
              on_disk)
        check("s1: the extra top-level folder moved with it is listed in the journal",
              e.get("extras") == [j(fake, MS, "Extras")], e.get("extras"))
        moved = res["run"]["moved"]
        check("s1: run.moved maps both folders",
              moved == {j(fake, LP): j(fake, MS), j(fake, LG): j(fake, MS, "Games")}, moved)
        new_cfg, changed = PF.downgrade_safe_config(cfg399, res, PF.main_root({}))
        check("s1: config: local_paths names the moved games folder",
              changed and new_cfg["library"]["local_paths"] == [j(fake, MS, "Games")],
              new_cfg.get("library"))
        check("s1: config: payloads.root is the main root, config_rev 2",
              (new_cfg.get("payloads") or {}).get("root") == j(fake, MS) and new_cfg.get("config_rev") == 2,
              new_cfg)
        n = PF.rewrite_hash_paths(hp, moved)
        with io.open(hp, encoding="utf-8") as f:
            after = json.load(f)
        want = dict(("%s|%d|%d" % (j(fake, MS, "Games", rel), v[0], v[1] // 10 ** 9), "sha-" + v[2])
                    for rel, v in before_g.items())
        want["X:\\Elsewhere\\x.pkg|1|1"] = "sha-x"
        check("s1: hashes.json follows the move (sha kept, others untouched)",
              n == len(before_g) and after == want, (n, sorted(set(after) ^ set(want))[:3]))


# --------------------------------------------------------------------------------------------- #
# idem / crash                                                                                    #
# --------------------------------------------------------------------------------------------- #
def section_idem(PF, tmp):
    fake, jp, spy = run_s1(PF, tmp, "idemC")
    with fake_drive(fake):
        r1 = PF.migrate({}, jp, fs=spy, drive=fake, main=True, sleep=noop_sleep)
        spy2 = SpyFs(PF)
        r2 = PF.migrate({}, jp, fs=spy2, drive=fake, main=True, sleep=noop_sleep)
        check("idem: a second run changes nothing (no mkdir, rename, rmdir or journal write)",
              not spy2.calls and not r2["run"]["journal_written"], spy2.calls)
        a = dict((k, v) for k, v in r1.items() if k not in ("run", "at"))
        b = dict((k, v) for k, v in r2.items() if k not in ("run", "at"))
        check("idem: the second run reports the same journal, still done",
              a == b and entry(r2).get("state") == "done", (entry(r1), entry(r2)))


def section_crash(PF, tmp):
    j = os.path.join
    fake, jp, _spy = run_s1(PF, tmp, "crashC")
    every = contents(fake)
    crashed = False
    with fake_drive(fake):
        try:
            PF.migrate({}, jp, fs=SpyFs(PF, crash_after=1), drive=fake, main=True, sleep=noop_sleep)
        except Crash:
            crashed = True
        check("crash: the first rename happened, then the start was cut short (no journal)",
              crashed and os.path.isdir(j(fake, MS)) and os.path.isdir(j(fake, LG))
              and not os.path.exists(jp))
        res = PF.migrate({}, jp, fs=SpyFs(PF), drive=fake, main=True, sleep=noop_sleep)
        check("crash: the next start completes it (payloads already, games moved, done)",
              entry(res).get("state") == "done" and step(res, "payloads").get("result") == "already"
              and step(res, "games").get("result") == "moved", entry(res))
        check("crash: every file is in the new tree exactly once, none left behind",
              contents(j(fake, MS)) == every and not os.path.exists(j(fake, LG))
              and not os.path.exists(j(fake, LP)))
    # Cut short after BOTH renames, before the config and the journal: no legacy folder is left to
    # show it, but the 3.99.5 config still names the games folder - the next start reports both
    # moves, so the downgrade-safe config replaces that path.
    fake, jp, _spy = run_s1(PF, tmp, "crash2C")
    cfg399 = {"library": {"local_paths": [j(fake, LG)]}, "config_rev": 1}
    crashed = False
    with fake_drive(fake):
        try:
            PF.migrate(cfg399, jp, fs=SpyFs(PF, crash_after=2), drive=fake, main=True, sleep=noop_sleep)
        except Crash:
            crashed = True
        res = PF.migrate(cfg399, jp, fs=SpyFs(PF), drive=fake, main=True, sleep=noop_sleep)
        new_cfg, _ch = PF.downgrade_safe_config(cfg399, res, PF.main_root({}))
    check("crash: cut short after both renames, the next start reports both moves (the config names the "
          "games folder) and the config follows them",
          crashed and entry(res).get("state") == "done"
          and step(res, "payloads").get("result") == "already" and step(res, "games").get("result") == "already"
          and new_cfg["library"]["local_paths"] == [j(fake, MS, "Games")]
          and all(os.path.isdir(j(fake, MS, d)) for d in PF.MAIN_TREE), (entry(res), new_cfg.get("library")))
    # A games move that waited (a file in use), then made by a start cut short before its journal:
    # the step that waited shows the folder was on its way, so the start after it reports the move
    # instead of keeping "deferred" for good, and the config names the new games folder (a 3.99.5
    # started afterwards finds those games).
    wc = new_drive(tmp, "waitCutC")
    mk(j(wc, LG, "PS4", "a.pkg"), b"a")
    jw = j(cfg_dir(tmp, "waitCutC-cfg"), PF.JOURNAL_NAME)
    cfg_w = {"library": {"local_paths": [j(wc, LG)]}}
    busy = [j(wc, LG), j(wc, LG, "PS4", "a.pkg")]
    with fake_drive(wc):
        rw1 = PF.migrate(cfg_w, jw, fs=SpyFs(PF, refuse=busy), drive=wc, main=True, sleep=noop_sleep)
        rw2 = PF.migrate(cfg_w, jw, fs=SpyFs(PF), drive=wc, main=True, sleep=noop_sleep, write=False)
        rw3 = PF.migrate(cfg_w, jw, fs=SpyFs(PF), drive=wc, main=True, sleep=noop_sleep)
        nw, _ch = PF.downgrade_safe_config(cfg_w, rw3, PF.main_root({}))
    check("crash: a games move that waited (a file in use), then made by a start cut short before its journal, "
          "is reported by the next start (already, not deferred for good), and the config names the new games "
          "folder",
          [(s["id"], s["result"], s["why"]) for s in entry(rw1).get("steps") or ()]
          == [("games", "deferred", "in_use")]
          and step(rw2, "games").get("result") == "moved" and not rw2["run"]["journal_written"]
          and entry(rw3).get("state") == "done"
          and [(s["id"], s["result"]) for s in entry(rw3).get("steps") or ()] == [("games", "already")]
          and os.path.isfile(j(wc, MS, "Games", "PS4", "a.pkg")) and not os.path.exists(j(wc, LG))
          and nw["library"]["local_paths"] == [j(wc, MS, "Games")],
          (entry(rw1), entry(rw3), nw.get("library")))
    # A main drive with only a legacy payload folder, which payloads.root names (local_paths empty):
    # a start renames it and is cut short before its journal. The config naming that folder shows it
    # moved, so the next start reports the move and payloads.root follows it - payload_root() names
    # a folder that is there, never the legacy one that is gone.
    po = new_drive(tmp, "payOnlyC")
    mk(j(po, LP, "Payloads", "PS5", "k", "k.elf"), b"k")
    jq = j(cfg_dir(tmp, "payOnlyC-cfg"), PF.JOURNAL_NAME)
    cfg_q = {"payloads": {"root": j(po, LP)}, "library": {"local_paths": []}}
    with fake_drive(po):
        rq1 = PF.migrate(cfg_q, jq, fs=SpyFs(PF), drive=po, main=True, sleep=noop_sleep, write=False)
        rq2 = PF.migrate(cfg_q, jq, fs=SpyFs(PF), drive=po, main=True, sleep=noop_sleep)
        nq, _ch = PF.downgrade_safe_config(cfg_q, rq2, PF.main_root({}))
        prq = PF.payload_root(nq)
    check("crash: a main drive with only a legacy payload folder (payloads.root names it), its move cut short "
          "before its journal: the next start reports it, and payload_root names a folder that is there",
          step(rq1, "payloads").get("result") == "moved" and not rq1["run"]["journal_written"]
          and entry(rq2).get("state") == "done"
          and [(s["id"], s["result"]) for s in entry(rq2).get("steps") or ()] == [("payloads", "already")]
          and nq["payloads"]["root"] == j(po, MS) and prq == j(po, MS)
          and os.path.isfile(j(prq, "Payloads", "PS5", "k", "k.elf")) and not os.path.exists(j(po, LP)),
          (entry(rq2), nq.get("payloads"), prq))
    # Another drive the user switched off (its games step skipped "off" - not for good), then on: a
    # start moves its games folder and is cut short before its journal. A drive switched off gets no
    # new folder and no layout, so nothing but that move put Mutant Shop\Games there: the start after
    # it reports the move, and the config names the new games folder instead of the gone one.
    om = new_drive(tmp, "offOnMain")
    od = new_drive(tmp, "offOnD")
    mk(j(od, LG, "PS4", "a.pkg"), b"a")
    jo = j(cfg_dir(tmp, "offOnD-cfg"), PF.JOURNAL_NAME)
    cfg_off = {"library": {"local_paths": [j(od, LG)], "drives": {"5555EEEE": {"use": False}}}}
    cfg_on = {"library": {"local_paths": [j(od, LG)], "drives": {"5555EEEE": {"use": True}}}}
    with fake_drive(om):
        ro1 = PF.migrate(cfg_off, jo, fs=SpyFs(PF), drive=od, main=False, serial="5555EEEE", sleep=noop_sleep)
        ro2 = PF.migrate(cfg_on, jo, fs=SpyFs(PF), drive=od, main=False, serial="5555EEEE", sleep=noop_sleep,
                         write=False)
        ro3 = PF.migrate(cfg_on, jo, fs=SpyFs(PF), drive=od, main=False, serial="5555EEEE", sleep=noop_sleep)
        no, _ch = PF.downgrade_safe_config(cfg_on, ro3, PF.main_root({}))
    check("crash: a drive switched off and then on: its games move cut short before its journal is reported by "
          "the next start (already), and the config follows it",
          [(s["id"], s["result"], s["why"]) for s in entry(ro1).get("steps") or ()] == [("games", "skipped", "off")]
          and step(ro2, "games").get("result") == "moved" and not ro2["run"]["journal_written"]
          and entry(ro3).get("state") == "done"
          and [(s["id"], s["result"]) for s in entry(ro3).get("steps") or ()] == [("games", "already")]
          and os.path.isfile(j(od, MS, "Games", "PS4", "a.pkg")) and not os.path.exists(j(od, LG))
          and no["library"]["local_paths"] == [j(od, MS, "Games")],
          (entry(ro1), entry(ro3), no.get("library")))


# --------------------------------------------------------------------------------------------- #
# inuse: a real open file                                                                         #
# --------------------------------------------------------------------------------------------- #
def section_inuse(PF, tmp):
    j = os.path.join
    if not IS_WIN:
        check("inuse: Windows only (an open file blocks a rename there)", True)
        return
    fake, jp, _spy = run_s1(PF, tmp, "useC")
    every_g = contents(j(fake, LG))
    with fake_drive(fake):
        h = open(j(fake, LG, "PS4", "beta.pkg"), "rb")
        try:
            res = PF.migrate({}, jp, drive=fake, main=True, sleep=noop_sleep)
        finally:
            pass
        g = step(res, "games")
        check("inuse: an open games file defers the games move (in_use)",
              g.get("result") == "deferred" and g.get("why") == "in_use", g)
        check("inuse: the payloads still moved; Games made empty; the legacy games folder intact",
              step(res, "payloads").get("result") == "moved" and os.path.isdir(j(fake, MS, "Games"))
              and contents(j(fake, LG)) == every_g and entry(res).get("state") == "partial", entry(res))
        roots = PF.library_roots({}, drives=[])
        lg_root = [r for r in roots if os.path.normcase(r["path"]) == os.path.normcase(j(fake, LG))]
        check("inuse: the legacy games folder stays a library root meanwhile",
              lg_root and lg_root[0]["state"] == "ok" and lg_root[0]["source"] == "legacy",
              [(r["path"], r["state"]) for r in roots])
        h.close()
        res = PF.migrate({}, jp, drive=fake, main=True, sleep=noop_sleep)
        check("inuse: once the file is closed the next start finishes the games move",
              entry(res).get("state") == "done" and not os.path.exists(j(fake, LG))
              and contents(j(fake, MS, "Games")) == every_g, entry(res))
    fake, jp, _spy = run_s1(PF, tmp, "useC2")
    every = contents(fake)
    with fake_drive(fake):
        h = open(j(fake, LP, "Payloads", "PS5", "kstuff", "kstuff.elf"), "rb")
        try:
            res = PF.migrate({}, jp, drive=fake, main=True, sleep=noop_sleep)
        finally:
            h.close()
        check("inuse: an open payload file defers the whole drive - nothing under the new name",
              entry(res).get("state") == "deferred" and entry(res).get("why") == "in_use"
              and not os.path.exists(j(fake, MS)) and contents(fake) == every, entry(res))
        res = PF.migrate({}, jp, drive=fake, main=True, sleep=noop_sleep)
        check("inuse: an open payload file: closed, the next start moves both",
              entry(res).get("state") == "done" and contents(j(fake, MS)) == every, entry(res))


# --------------------------------------------------------------------------------------------- #
# comp: the payload step is all or nothing                                                        #
# --------------------------------------------------------------------------------------------- #
def section_comp(PF, tmp):
    j = os.path.join
    fake = new_drive(tmp, "compC")
    build(fake, {MS + r"\Games\PS4\keep.pkg": b"k",
                 LP + r"\Homebrews\PS4\h\h.pkg": b"h",
                 LP + r"\Payloads\PS5\k\k.elf": b"e"})
    jp = j(cfg_dir(tmp, "compC-cfg"), PF.JOURNAL_NAME)
    sl = Sleeps()
    spy = SpyFs(PF, refuse=[j(fake, LP, "Payloads")])
    with fake_drive(fake):
        res = PF.migrate({}, jp, fs=spy, drive=fake, main=True, sleep=sl)
        check("comp: the refused rename was tried 1 + 3 times, 0.5 s apart",
              spy.attempts.get(nc(j(fake, LP, "Payloads"))) == 4 and sl.seen == [0.5, 0.5, 0.5],
              (spy.attempts, sl.seen))
        check("comp: the first rename is renamed back (the payload tree never spans two roots)",
              os.path.isdir(j(fake, LP, "Homebrews", "PS4", "h")) and not os.path.exists(j(fake, MS, "Homebrews")),
              spy.renames())
        check("comp: the payload step and the drive are deferred (in_use)",
              step(res, "payloads").get("result") == "deferred" and entry(res).get("state") == "deferred"
              and entry(res).get("why") == "in_use", entry(res))
        check("comp: payload_root stays the legacy folder", PF.payload_root({}) == j(fake, LP),
              PF.payload_root({}))


# --------------------------------------------------------------------------------------------- #
# merge: both exist                                                                               #
# --------------------------------------------------------------------------------------------- #
def section_merge(PF, tmp):
    j = os.path.join
    fake = new_drive(tmp, "mergeC")
    build(fake, {
        MS + r"\Payloads\PS5\grpA\a.elf": b"NEW-a",
        MS + r"\Games\PS4\GameX\same.pkg": b"NEW-same",
        LP + r"\Payloads\PS5\grpA\a.elf": b"OLD-a",
        LP + r"\Payloads\PS5\grpB\b.elf": b"OLD-b",
        LP + r"\Homebrews\PS4\h\h.pkg": b"OLD-h",
        LG + r"\PS4\GameX\same.pkg": b"OLD-same",
        LG + r"\PS4\GameX\other.pkg": b"OLD-other",
        LG + r"\PS4\GameY\y.pkg": b"OLD-y",
        LG + r"\PS4\loose.pkg": b"OLD-loose",
        LG + r"\PS4\GameZ\z2.pkg": b"OLD-z2",
        MS + r"\Games\PS4\GameZ\z1.pkg": b"NEW-z1",
        LG + r"\PS5\z.pkg": b"OLD-z",
    })
    os.makedirs(j(fake, MS, "Payloads", "PS4"))
    os.makedirs(j(fake, LP, "Payloads", "PS4"))          # a downgrade's empty tree
    every = contents(fake)
    jp = j(cfg_dir(tmp, "mergeC-cfg"), PF.JOURNAL_NAME)
    spy = SpyFs(PF)
    res, err = None, ""
    with fake_drive(fake):
        with no_copies(fake) as forbidden:
            try:
                res = PF.migrate({}, jp, fs=spy, drive=fake, main=True, sleep=noop_sleep)
            except BaseException as e:            # noqa: BLE001
                err = "%s: %s" % (type(e).__name__, e)
    check("merge: never os.replace or a copy", not forbidden and not err, forbidden or err)
    if res is None:
        return

    def rd(*parts):
        p = j(fake, *parts)
        if not os.path.isfile(p):
            return None
        with open(p, "rb") as f:
            return f.read()
    check("merge: free names moved",
          rd(MS, "Payloads", "PS5", "grpB", "b.elf") == b"OLD-b"
          and rd(MS, "Homebrews", "PS4", "h", "h.pkg") == b"OLD-h"
          and rd(MS, "Games", "PS4", "GameX", "other.pkg") == b"OLD-other"
          and rd(MS, "Games", "PS4", "GameY", "y.pkg") == b"OLD-y"
          and rd(MS, "Games", "PS4", "loose.pkg") == b"OLD-loose"
          and rd(MS, "Games", "PS4", "GameZ", "z2.pkg") == b"OLD-z2"
          and rd(MS, "Games", "PS4", "GameZ", "z1.pkg") == b"NEW-z1"
          and rd(MS, "Games", "PS5", "z.pkg") == b"OLD-z", sorted(snapshot(j(fake, MS))))
    left = sorted((os.path.relpath(x["path"], fake), x["why"]) for x in entry(res).get("left_behind") or ())
    check("merge: a taken name is left in the legacy folder and listed",
          left == sorted([(j(LP, "Payloads", "PS5", "grpA"), "same_name_in_new_folder"),
                          (j(LG, "PS4", "GameX", "same.pkg"), "same_name_in_new_folder")])
          and rd(LP, "Payloads", "PS5", "grpA", "a.elf") == b"OLD-a"
          and rd(LG, "PS4", "GameX", "same.pkg") == b"OLD-same", left)
    check("merge: nothing in the new folder was overwritten",
          rd(MS, "Payloads", "PS5", "grpA", "a.elf") == b"NEW-a"
          and rd(MS, "Games", "PS4", "GameX", "same.pkg") == b"NEW-same")
    check("merge: no file deleted or duplicated", contents(fake) == every)
    check("merge: folders left empty were removed",
          not os.path.exists(j(fake, LP, "Payloads", "PS4")) and not os.path.exists(j(fake, LP, "Homebrews"))
          and not os.path.exists(j(fake, LG, "PS5")) and not os.path.exists(j(fake, LG, "PS4", "GameY"))
          and not os.path.exists(j(fake, LG, "PS4", "GameZ"))
          and os.path.isdir(j(fake, LG, "PS4", "GameX")), sorted(all_dirs(fake)))
    check("merge: the journal says moved, with the leftovers",
          entry(res).get("state") == "done" and step(res, "games").get("result") == "moved"
          and step(res, "payloads").get("result") == "moved", entry(res))
    # The commonest S2: a downgraded 3.99.5 recreated its two folders, empty, beside the new tree.
    # Each legacy folder empties only once its children are gone - deepest first, both vanish.
    dg = new_drive(tmp, "mergeDown")
    for t in ("Games", "Payloads", "Homebrews", "Game Mods"):
        for p in ("PS4", "PS5"):
            os.makedirs(j(dg, MS, t, p))
    mk(j(dg, MS, "Games", "PS4", "G", "g.pkg"), b"g")
    for p in ("PS4", "PS5"):
        os.makedirs(j(dg, LG, p))
        os.makedirs(j(dg, LP, "Payloads", p))
        os.makedirs(j(dg, LP, "Homebrews", p))
    jd = j(cfg_dir(tmp, "mergeDown-cfg"), PF.JOURNAL_NAME)
    with fake_drive(dg):
        rd_ = PF.migrate({}, jd, fs=SpyFs(PF), drive=dg, main=True, sleep=noop_sleep)
    left = sorted(x for x in all_dirs(dg) if not x.startswith(MS))
    check("merge: a downgrade's empty legacy trees vanish entirely (emptied folders go deepest first)",
          not left and entry(rd_).get("state") == "done"
          and os.path.isfile(j(dg, MS, "Games", "PS4", "G", "g.pkg")), (left, entry(rd_)))


# --------------------------------------------------------------------------------------------- #
# pre: the preconditions                                                                          #
# --------------------------------------------------------------------------------------------- #
def section_pre(PF, tmp):
    j = os.path.join
    # reparse on the games folder
    fake, jp, _ = run_s1(PF, tmp, "preR")
    spy = SpyFs(PF, attrs={j(fake, LG): (0x410, TAG_JUNCTION)})
    with fake_drive(fake):
        res = PF.migrate({}, jp, fs=spy, drive=fake, main=True, sleep=noop_sleep)
    check("pre: a junction legacy folder is skipped (reparse) and stays where it is",
          step(res, "games").get("result") == "skipped" and step(res, "games").get("why") == "reparse"
          and os.path.isdir(j(fake, LG)) and step(res, "payloads").get("result") == "moved",
          entry(res))
    # cloud attributes on the payload folder: the games still move, nothing payload-side is made
    fake, jp, _ = run_s1(PF, tmp, "preCl")
    spy = SpyFs(PF, attrs={j(fake, LP): (0x400010, 0)})
    with fake_drive(fake):
        res = PF.migrate({}, jp, fs=spy, drive=fake, main=True, sleep=noop_sleep)
        pr = PF.payload_root({})
    check("pre: a cloud payload folder is skipped (cloud); the games still move",
          step(res, "payloads").get("why") == "cloud" and os.path.isdir(j(fake, LP))
          and step(res, "games").get("result") == "moved" and os.path.isdir(j(fake, MS, "Games", "PS4")),
          entry(res))
    check("pre: a cloud payload folder: no Payloads, Homebrews or Game Mods made beside the games",
          not any(os.path.exists(j(fake, MS, t)) for t in ("Payloads", "Homebrews", "Game Mods"))
          and pr == j(fake, LP), (sorted(all_dirs(j(fake, MS))), pr))
    # OneDrive names the games folder
    fake, jp, _ = run_s1(PF, tmp, "preOd")
    with fake_drive(fake), env(OneDrive=j(fake, LG)):
        res = PF.migrate({}, jp, fs=SpyFs(PF), drive=fake, main=True, sleep=noop_sleep)
    check("pre: a games folder under OneDrive is skipped (cloud)",
          step(res, "games").get("why") == "cloud" and os.path.isdir(j(fake, LG)), entry(res))
    # another volume
    fake, jp, _ = run_s1(PF, tmp, "preVol")
    spy = SpyFs(PF, devs={j(fake, LG): 0x12345678})
    with fake_drive(fake):
        res = PF.migrate({}, jp, fs=spy, drive=fake, main=True, sleep=noop_sleep)
    check("pre: a games folder on another volume is skipped (other_volume)",
          step(res, "games").get("why") == "other_volume" and os.path.isdir(j(fake, LG)), entry(res))
    # the app inside
    fake, jp, _ = run_s1(PF, tmp, "preExe")
    with fake_drive(fake):
        res = PF.migrate({}, jp, fs=SpyFs(PF), drive=fake, main=True, sleep=noop_sleep,
                         keep_out=[j(fake, LG, "app", "PKG-MUTANT-SHOP.exe")])
    check("pre: the app inside the games folder skips it (exe_inside)",
          step(res, "games").get("why") == "exe_inside" and os.path.isdir(j(fake, LG)), entry(res))
    # Games inside the payload folder (C3 precondition 7)
    fake, jp, _ = run_s1(PF, tmp, "preGi")
    os.makedirs(j(fake, LP, "Games"))
    before = contents(fake)
    spy = SpyFs(PF)
    with fake_drive(fake):
        res = PF.migrate({}, jp, fs=spy, drive=fake, main=True, sleep=noop_sleep)
    check("pre: Games inside the payload folder defers the drive (games_inside), nothing made",
          entry(res).get("state") == "deferred" and entry(res).get("why") == "games_inside"
          and not os.path.exists(j(fake, MS)) and contents(fake) == before
          and not [c for c in spy.calls if c[0] != "write"], entry(res))
    # a reparse destination
    fake, jp, _ = run_s1(PF, tmp, "preDst")
    os.makedirs(j(fake, MS))
    spy = SpyFs(PF, attrs={j(fake, MS): (0x410, TAG_JUNCTION)})
    with fake_drive(fake):
        res = PF.migrate({}, jp, fs=spy, drive=fake, main=True, sleep=noop_sleep)
    check("pre: a Mutant Shop that is a junction is never a destination (reparse)",
          step(res, "payloads").get("why") == "reparse" and step(res, "games").get("why") == "reparse"
          and not spy.renames(), entry(res))
    # a drive switched off (another drive)
    fake, jp, _ = run_s1(PF, tmp, "preOff")
    spy = SpyFs(PF)
    cfg = {"library": {"drives": {"1111aaaa": {"use": False}}}}
    with fake_drive(fake):
        res = PF.migrate(cfg, jp, fs=spy, drive=fake, main=False, serial="1111AAAA", sleep=noop_sleep)
    check("pre: a drive switched off is not touched (off)",
          entry(res).get("why") == "off" and not [c for c in spy.calls if c[0] != "write"]
          and os.path.isdir(j(fake, LG)) and os.path.isdir(j(fake, LP)), entry(res))


# --------------------------------------------------------------------------------------------- #
# gate: may_migrate                                                                               #
# --------------------------------------------------------------------------------------------- #
def section_gate(PF, tmp):
    j = os.path.join
    fake, jp, _ = run_s1(PF, tmp, "gateC")
    before = snapshot(fake)
    with sandbox(fake):
        with spy_os() as calls:
            res = PF.migrate({}, jp, drive=fake, main=True, sleep=noop_sleep)
        moved = [c for c in calls if c[0] in ("rename", "mkdir", "rmdir")]
        check("gate: test mode migrates nothing without may_migrate() (not_allowed, no rename/mkdir/rmdir)",
              not PF.may_migrate() and res["run"]["why"] == "not_allowed" and not moved
              and snapshot(fake) == before and not os.path.exists(jp), (res["run"], moved))
    with env(PMS_SYSTEM_DRIVE="Q:\\nowhere", PMS_ALLOW_MIGRATION="1"):
        check("gate: PMS_ALLOW_MIGRATION with a drive outside the temporary folder: no",
              not PF.may_migrate())
    with fake_drive(fake):
        res = PF.migrate({}, jp, drive=fake, main=True, sleep=noop_sleep)
        check("gate: under may_migrate() the fake drive is migrated",
              PF.may_migrate() and entry(res).get("state") == "done" and os.path.isdir(j(fake, MS, "Games")),
              res.get("run"))


# --------------------------------------------------------------------------------------------- #
# plan: plan_only                                                                                 #
# --------------------------------------------------------------------------------------------- #
def _norm_ops(ops, base):
    out = []
    for o in ops:
        if o.get("result") not in ("ok", "would"):
            continue
        if o["op"] == "rename":
            out.append(("rename", os.path.relpath(o["from"], base), os.path.relpath(o["to"], base)))
        else:
            out.append((o["op"], os.path.relpath(o["path"], base)))
    return out


def _rebase(obj, base):
    """`obj` with the drive folder `base` written as "X:" in every string (two fake drives compared)."""
    b = base.rstrip("\\/")
    if isinstance(obj, dict):
        return dict((k, _rebase(v, base)) for k, v in obj.items())
    if isinstance(obj, list):
        return [_rebase(v, base) for v in obj]
    if isinstance(obj, str):
        return obj.replace(b, "X:")
    return obj


def section_plan(PF, tmp):
    j = os.path.join
    merge_files = {MS + r"\Payloads\PS5\grpA\a.elf": b"n", LP + r"\Payloads\PS5\grpA\a.elf": b"o",
                   LP + r"\Payloads\PS5\grpB\b.elf": b"o", LG + r"\PS4\G\g.pkg": b"o",
                   MS + r"\Games\PS4\G\h.pkg": b"n"}
    for label, files in (("legacy only", S1_FILES), ("both exist", merge_files)):
        a = new_drive(tmp, "planA-" + label.replace(" ", ""))
        b = new_drive(tmp, "planB-" + label.replace(" ", ""))
        build(a, files)
        build(b, files)
        before = snapshot(a)
        spy_a, spy_b = SpyFs(PF), SpyFs(PF)
        ja = j(cfg_dir(tmp, "planA-cfg-" + label.replace(" ", "")), PF.JOURNAL_NAME)
        jb = j(cfg_dir(tmp, "planB-cfg-" + label.replace(" ", "")), PF.JOURNAL_NAME)
        with fake_drive(a):
            plan = PF.migrate({}, ja, fs=spy_a, drive=a, main=True, plan_only=True, sleep=noop_sleep)
        with fake_drive(b):
            real = PF.migrate({}, jb, fs=spy_b, drive=b, main=True, sleep=noop_sleep)
        check("plan: plan_only changes nothing (%s)" % label,
              not spy_a.calls and snapshot(a) == before and not os.path.exists(ja)
              and all(o.get("result") == "would" for o in plan["run"]["ops"]), spy_a.calls)
        check("plan: the plan is exactly what the real run then does (%s)" % label,
              _norm_ops(plan["run"]["ops"], a) == _norm_ops(real["run"]["ops"], b),
              (_norm_ops(plan["run"]["ops"], a), _norm_ops(real["run"]["ops"], b)))
        check("plan: the planned journal equals the real one (%s)" % label,
              _rebase(entry(plan), a) == _rebase(entry(real), b), (entry(plan), entry(real)))
    c = new_drive(tmp, "planSandbox")
    build(c, S1_FILES)
    before = snapshot(c)
    jc = j(cfg_dir(tmp, "planS-cfg"), PF.JOURNAL_NAME)
    with sandbox(c):
        with spy_os() as calls:
            plan = PF.migrate({}, jc, drive=c, main=True, plan_only=True)
    check("plan: a run from a test may preview (reads only) without may_migrate()",
          plan["run"]["state"] == "done" and not [x for x in calls if x[0] != "replace"]
          and snapshot(c) == before, (plan["run"]["state"], calls))


# --------------------------------------------------------------------------------------------- #
# disc: discovery over a fake os_api                                                             #
# --------------------------------------------------------------------------------------------- #
def nd(p):
    return os.path.normcase(os.path.normpath(p))


class FakeOs(object):
    """A system with the drives a test describes: {letter: {type, dos, vol, usage}}."""

    def __init__(self, drives, dirs=(), attrs=None, links=None, block=None, remote=()):
        self.drives = drives
        self.dirs = set(nd(d) for d in dirs)
        self.attrs = dict((nd(k), v) for k, v in (attrs or {}).items())
        self.links = dict((nd(k), v) for k, v in (links or {}).items())
        self.block = block or {}
        self.remote = set(remote)
        self.log = []
        self.lock = threading.Lock()

    def _rec(self, what, arg):
        with self.lock:
            self.log.append((threading.get_ident(), what, arg))

    def logical_drives(self):
        return sum(1 << (ord(L) - 65) for L in self.drives)

    def drive_type(self, root):
        self._rec("type", root)
        L = root[0].upper()
        if L in self.drives:
            return self.drives[L]["type"]
        return 4 if L in self.remote else 1

    def dos_device(self, letter):
        self._rec("dos", letter)
        return self.drives[letter[0].upper()].get("dos", "\\Device\\HarddiskVolume9")

    def volume_info(self, root):
        self._rec("vol", root)
        ev = self.block.get(root[0].upper())
        if ev is not None:
            ev.wait(30)
        return self.drives[root[0].upper()].get("vol")

    def disk_usage(self, root):
        return self.drives[root[0].upper()].get("usage", (1000, 500))

    def fail_critical_errors(self):
        self._rec("sem", None)

    def isdir(self, p):
        return nd(p) in self.dirs

    def lstat(self, p):
        a = self.attrs.get(nd(p))
        if a is not None:
            return NS(st_file_attributes=a[0], st_reparse_tag=a[1])
        if nd(p) in self.dirs:
            return NS(st_file_attributes=0x10, st_reparse_tag=0)
        raise FileNotFoundError(p)

    def stat(self, p):
        return self.lstat(p)

    def readlink(self, p):
        return self.links[nd(p)]

    def calls(self, what, arg=None):
        return [x for x in self.log if x[1] == what and (arg is None or x[2] == arg)]


def disc_fake(block=None):
    FIX, REM = 3, 2
    drives = {
        "C": {"type": FIX, "vol": ("Windows", 0x98907206, "NTFS")},
        "D": {"type": FIX, "vol": ("Seagate", 0x1111AAAA, "NTFS"), "usage": (4000, 1200)},
        "E": {"type": REM, "vol": ("STICK", 0x2222BBBB, "exFAT")},
        "F": {"type": 4},
        "G": {"type": 5},
        "H": {"type": FIX, "dos": "\\??\\C:\\stuff"},
        "I": {"type": REM, "vol": None},
        "J": {"type": FIX, "vol": ("Slow", 0x0A0A0A0A, "NTFS")},
        "K": {"type": FIX, "vol": ("Cloudy", 0x3333CCCC, "NTFS")},
        "L": {"type": FIX, "vol": ("NetLink", 0x4444DDDD, "NTFS")},
        "N": {"type": FIX, "vol": ("LocalLink", 0x5555EEEE, "NTFS")},
        "O": {"type": FIX, "vol": ("Direct", 0x6666FFFF, "NTFS")},
        "P": {"type": FIX, "vol": ("Empty", 0x77770000, "NTFS")},
        "R": {"type": 6},
        "S": {"type": FIX, "vol": ("Old", 0x12345678, "NTFS")},
        "T": {"type": FIX, "vol": ("Share", 0x0B0B0B0B, "NTFS")},
        "U": {"type": FIX, "vol": ("DiscLink", 0x0C0C0C0C, "NTFS")},
        "V": {"type": FIX, "vol": ("CloudBoth", 0x0D0D0D0D, "NTFS")},
    }
    dirs = ["C:\\Mutant Shop", "X:\\Lib\\Games",
            "D:\\Mutant Shop", "D:\\Mutant Shop\\Games", "D:\\Mutant Shop\\Payloads", "D:\\elsewhere",
            "D:\\Mutant Games",
            "E:\\Mutant Games",
            "K:\\Mutant Shop", "K:\\Mutant Shop\\Games",
            "L:\\Mutant Shop", "L:\\Mutant Shop\\Games",
            "N:\\Mutant Shop", "N:\\Mutant Shop\\Games",
            "O:\\Mutant Shop", "O:\\Mutant Shop\\PS4", "O:\\Mutant Games",
            "S:\\Mutant Payloads & HomeBrews",
            "T:\\Mutant Shop", "T:\\Mutant Shop\\Games",
            "U:\\Mutant Shop", "U:\\Mutant Shop\\Games",
            "V:\\Mutant Shop", "V:\\Mutant Shop\\PS4", "V:\\Mutant Shop\\Payloads"]
    attrs = {"K:\\Mutant Shop": (0x400010, 0),
             "L:\\Mutant Shop": (0x410, TAG_JUNCTION), "N:\\Mutant Shop": (0x410, TAG_JUNCTION),
             "T:\\Mutant Shop": (0x410, TAG_JUNCTION), "U:\\Mutant Shop": (0x410, TAG_JUNCTION),
             "V:\\Mutant Shop": (0x400010, 0)}
    links = {"L:\\Mutant Shop": "\\\\?\\M:\\real", "N:\\Mutant Shop": "\\\\?\\D:\\elsewhere",
             "T:\\Mutant Shop": "\\\\?\\UNC\\nas\\share\\x", "U:\\Mutant Shop": "\\\\?\\G:\\disc"}
    return FakeOs(drives, dirs, attrs, links, block=block, remote=("M",))


def section_disc(PF, tmp):
    ev = threading.Event()
    fake = disc_fake(block={"J": ev})
    hung = {}
    try:
        t0 = time.monotonic()
        rep = PF.probe_drives(fake, timeout=0.3, hung=hung)
        took = time.monotonic() - t0
        by = dict((d["letter"], d) for d in rep["drives"])
        check("disc: FIXED and REMOVABLE drives are kept, in letter order",
              [d["letter"] for d in rep["drives"]] == ["C:", "D:", "E:", "I:", "J:", "K:", "L:", "N:",
                                                        "O:", "P:", "S:", "T:", "U:", "V:"],
              [d["letter"] for d in rep["drives"]])
        check("disc: network, disc, RAM disk and SUBST are left out",
              rep["left_out"] == [{"letter": "F:", "why": "network"}, {"letter": "G:", "why": "disc"},
                                  {"letter": "H:", "why": "subst"}, {"letter": "R:", "why": "ram"}],
              rep["left_out"])
        d = by.get("D:", {})
        check("disc: a drive's serial (8 hex digits), label, fs, type and space",
              d.get("serial") == "1111AAAA" and d.get("label") == "Seagate" and d.get("fs") == "NTFS"
              and d.get("type") == "fixed" and d.get("total") == 4000 and d.get("free") == 1200
              and by.get("E:", {}).get("type") == "removable", d)
        check("disc: the marker folder, first match wins (Mutant Shop\\Games, Mutant Shop with PS4|PS5, "
              "legacy Mutant Games)",
              d.get("folder") == "D:\\Mutant Shop\\Games" and not d.get("legacy")
              and d.get("legacy_games") == "D:\\Mutant Games"
              and by["O:"]["folder"] == "O:\\Mutant Shop" and not by["O:"]["legacy"]
              and by["O:"]["legacy_games"] == "O:\\Mutant Games"
              and by["E:"]["folder"] == "E:\\Mutant Games" and by["E:"]["legacy"]
              and by["P:"]["folder"] == "",
              [(x["letter"], x["folder"], x["legacy"], x["legacy_games"]) for x in rep["drives"]])
        check("disc: payload folders are found (Mutant Shop with Payloads; a legacy payload folder)",
              d.get("payload_folder") == "D:\\Mutant Shop"
              and by["S:"]["legacy_payloads"] == "S:\\Mutant Payloads & HomeBrews"
              and by["S:"]["folder"] == "", (d, by["S:"]))
        check("disc: an empty card reader is not-ready", by["I:"]["state"] == "not-ready", by["I:"])
        check("disc: a hung probe reads not-answering within the wait",
              by["J:"]["state"] == "not-answering" and took < 2.0, (by["J:"], took))
        check("disc: a cloud marker folder is not used", by["K:"]["state"] == "cloud", by["K:"])
        check("disc: a cloud Mutant Shop that is the marker AND the payload folder is not used for payloads "
              "either", by["V:"]["state"] == "cloud" and by["V:"]["payload_folder"] == ""
              and by["V:"]["folder"] == "V:\\Mutant Shop", by["V:"])
        check("disc: a junction onto a disc drive is not used (C4.6: only FIXED or REMOVABLE targets)",
              by["U:"]["state"] == "cloud" and by["U:"]["why"] == "link", by["U:"])
        check("disc: a junction onto a network drive is not used",
              by["L:"]["state"] == "cloud" and by["L:"]["why"] == "network", by["L:"])
        check("disc: a junction onto a share is not used",
              by["T:"]["state"] == "cloud" and by["T:"]["why"] == "network", by["T:"])
        check("disc: a junction to a local volume is used like a folder",
              by["N:"]["state"] == "ok" and by["N:"]["folder"] == "N:\\Mutant Shop\\Games", by["N:"])
        # C4.6: a link is followed only onto a FIXED or REMOVABLE volume - not onto a RAM disk (R:), a
        # letter with no volume (Q: is not there: DRIVE_NO_ROOT_DIR) or a drive of unknown type (Z:).
        odd = FakeOs({"W": {"type": 3, "vol": ("RamLink", 0x0E0E0E0E, "NTFS")},
                      "X": {"type": 3, "vol": ("NoRootLink", 0x0F0F0F0F, "NTFS")},
                      "Y": {"type": 3, "vol": ("OddLink", 0x10101010, "NTFS")},
                      "R": {"type": 6}, "Z": {"type": 0}},
                     dirs=[L + ":\\Mutant Shop" for L in "WXY"] + [L + ":\\Mutant Shop\\Games" for L in "WXY"],
                     attrs=dict((L + ":\\Mutant Shop", (0x410, TAG_JUNCTION)) for L in "WXY"),
                     links={"W:\\Mutant Shop": "\\\\?\\R:\\ram", "X:\\Mutant Shop": "\\\\?\\Q:\\gone",
                            "Y:\\Mutant Shop": "\\\\?\\Z:\\odd"})
        ro = dict((x["letter"], x) for x in PF.probe_drives(odd, timeout=2.0, hung={})["drives"])
        got = [(L, ro.get(L, {}).get("state"), ro.get(L, {}).get("why")) for L in ("W:", "X:", "Y:")]
        check("disc: a junction onto a RAM disk, a letter with no volume or a drive of unknown type is not used",
              got == [("W:", "cloud", "link"), ("X:", "cloud", "link"), ("Y:", "cloud", "link")], got)
        main_t = threading.get_ident()
        per = {}
        for tid, what, _arg in fake.log:
            per.setdefault(tid, []).append(what)
        probed = len(fake.drives)
        check("disc: every probe thread asked for SEM_FAILCRITICALERRORS first",
              main_t not in per and len(per) == probed == 18
              and all(seq[0] == "sem" for seq in per.values()),
              (len(per), probed, [seq[:2] for seq in per.values()][:4]))
        rep2 = PF.probe_drives(fake, timeout=0.3, hung=hung)
        j2 = [x for x in rep2["drives"] if x["letter"] == "J:"]
        check("disc: a hung drive gets no second probe thread",
              j2 and j2[0]["state"] == "not-answering" and len(fake.calls("vol", "J:\\")) == 1,
              (j2, len(fake.calls("vol", "J:\\"))))
        ev.set()
        th = hung.get((id(fake), "J"))
        if th is not None:
            th.join(5)
        rep3 = PF.probe_drives(fake, timeout=1.0, hung=hung)
        j3 = [x for x in rep3["drives"] if x["letter"] == "J:"]
        check("disc: a hung drive is asked again once its probe came back",
              j3 and j3[0]["state"] == "ok" and j3[0]["serial"] == "0A0A0A0A", j3)
        check("disc: list_drives is probe_drives' drive list",
              [x["letter"] for x in PF.list_drives(disc_fake(), timeout=1.0)]
              == [x["letter"] for x in rep3["drives"]])
    finally:
        ev.set()


# --------------------------------------------------------------------------------------------- #
# cache: DriveCache                                                                               #
# --------------------------------------------------------------------------------------------- #
def section_cache(PF, tmp):
    fake = FakeOs({"C": {"type": 3, "vol": ("Windows", 1, "NTFS")},
                   "D": {"type": 3, "vol": ("Data", 2, "NTFS")}},
                  dirs=["D:\\Mutant Shop", "D:\\Mutant Shop\\Games"])
    now = [1000.0]
    dc = PF.DriveCache(os_api=fake, clock=lambda: now[0], timeout=1.0)
    first = dc.tick()
    n1 = len(fake.calls("vol"))
    check("cache: the first tick probes", first and n1 == 2 and len(dc.drives()) == 2, (first, n1))
    now[0] += 30
    again = dc.tick()
    check("cache: an unchanged bitmask within 60 s is not re-probed",
          not again and len(fake.calls("vol")) == n1, len(fake.calls("vol")))
    now[0] += 31
    later = dc.tick()
    check("cache: 60 s later it is re-probed; nothing changed, so no rescan",
          not later and len(fake.calls("vol")) == 2 * n1, len(fake.calls("vol")))
    fake.drives["E"] = {"type": 2, "vol": ("Stick", 3, "exFAT")}
    fake.dirs.add(nd("E:\\Mutant Games"))
    now[0] += 1
    changed = dc.tick()
    check("cache: a drive plugged in changes the bitmask: re-probed at once, the list changed",
          changed and [d["letter"] for d in dc.drives()] == ["C:", "D:", "E:"])
    lst = dc.drives()
    lst[0]["letter"] = "Z:"
    check("cache: readers get copies", dc.drives()[0]["letter"] == "C:")
    vols = len(fake.calls("vol"))
    noted = dc.note_folder("00000003", "E:\\Mutant Shop\\Games", "E:\\Mutant Shop")
    e = [d for d in dc.drives() if d["letter"] == "E:"]
    check("cache: a folder the app made is noted in its drive's record at once (no probe)",
          noted and e and e[0]["folder"] == "E:\\Mutant Shop\\Games" and e[0]["shop"] == "E:\\Mutant Shop"
          and e[0]["legacy"] is False and len(fake.calls("vol")) == vols
          and dc.note_folder("0000BEEF", "X:\\y") is False, (noted, e))
    check("cache: no discovery in test mode (no os_api handed in)",
          not PF.DriveCache().tick() and PF.DriveCache().drives() == [] and PF._default_os_api() is None)


# --------------------------------------------------------------------------------------------- #
# roots: library_roots and payload_roots                                                         #
# --------------------------------------------------------------------------------------------- #
class PathFs(object):
    """RealFs reads, but answers isdir for the paths a test names without touching them (a share)."""

    def __init__(self, pf, answers):
        self.inner = pf.RealFs()
        self.answers = dict((nd(k), v) for k, v in answers.items())

    def isdir(self, p):
        k = nd(p)
        if k in self.answers:
            return self.answers[k]
        if p.startswith("\\\\") or (len(p) > 1 and p[1] == ":" and p[0].upper() in "DEFGHXYZ"):
            return False                          # never look at a share or a drive this PC may lack
        return self.inner.isdir(p)

    def __getattr__(self, name):
        return getattr(self.inner, name)


class LstatOs(object):
    """The real OsApi, except that a share or a fake drive letter is never touched, and the folders
    named in `links` read as junctions onto the targets given."""

    def __init__(self, pf, links=None):
        self.inner = pf.OsApi()
        self.links = dict((nd(k), v) for k, v in (links or {}).items())
        self.log = []

    def fail_critical_errors(self):
        self.log.append((threading.get_ident(), "sem", None))
        return self.inner.fail_critical_errors()

    def lstat(self, p):
        self.log.append((threading.get_ident(), "lstat", p))
        if nd(p) in self.links:
            return NS(st_file_attributes=0x410, st_reparse_tag=TAG_JUNCTION)
        if p.startswith("\\\\") or (len(p) > 1 and p[1] == ":" and p[0].upper() in "DEFGHXYZ"):
            return NS(st_file_attributes=0x10, st_reparse_tag=0)
        return self.inner.lstat(p)

    def readlink(self, p):
        if nd(p) in self.links:
            return self.links[nd(p)]
        return self.inner.readlink(p)

    def __getattr__(self, name):
        return getattr(self.inner, name)


def section_roots(PF, tmp):
    j = os.path.join
    fake = new_drive(tmp, "rootsC")
    for d in (j(fake, MS, "Games"), j(fake, MS, "Payloads"), j(fake, LG)):
        os.makedirs(d)
    custom1, sub = j(tmp, "custom1"), j(tmp, "custom1", "sub")
    outer, inner = j(tmp, "outer"), j(tmp, "outer", "inner")
    od, missing = j(tmp, "od"), j(tmp, "missing")
    for d in (sub, inner, od):
        os.makedirs(d)
    share = "\\\\nas\\share\\games"
    drives = [
        {"letter": "D:", "serial": "1111AAAA", "label": "Seagate", "type": "fixed", "state": "ok",
         "folder": "D:\\Mutant Shop\\Games", "payload_folder": "D:\\Mutant Shop", "legacy_games": "",
         "legacy_payloads": ""},
        {"letter": "E:", "serial": "2222BBBB", "label": "STICK", "type": "removable", "state": "ok",
         "folder": "E:\\Mutant Games", "payload_folder": "", "legacy_games": "E:\\Mutant Games",
         "legacy_payloads": "E:\\Mutant Payloads & HomeBrews"},
        {"letter": "F:", "serial": "3333CCCC", "label": "Off", "type": "fixed", "state": "ok",
         "folder": "F:\\Mutant Shop\\Games", "payload_folder": "F:\\Mutant Shop", "legacy_games": "",
         "legacy_payloads": ""},
        {"letter": "G:", "serial": "4444DDDD", "label": "Slow", "type": "fixed", "state": "not-answering",
         "folder": "", "payload_folder": "", "legacy_games": "", "legacy_payloads": ""},
    ]
    cfg = {"library": {"local_paths": [j(fake, LG), inner, custom1, sub, j(fake, MS, "Games"), share,
                                       od, missing, outer, "D:\\Mutant Shop\\Games", "D:\\Other"],
                       "drives": {"3333cccc": {"use": False}}}}
    fs = PathFs(PF, {share: True})
    api = LstatOs(PF)
    with fake_drive(fake), env(OneDrive=od):
        roots = PF.library_roots(cfg, drives=drives, fs=fs, os_api=api)
        paths = [r["path"] for r in roots]
        want = [j(fake, MS, "Games"), j(fake, LG), "D:\\Mutant Shop\\Games", "F:\\Mutant Shop\\Games",
                "E:\\Mutant Games", inner, custom1, share, od, missing, outer, "D:\\Other"]
        check("roots: the order (main games root, the main drive's legacy folder, fixed drives by "
              "letter, removable, then the configured paths)", paths == want, paths)
        by = dict((r["path"], r) for r in roots)
        check("roots: equal and nested roots are walked once",
              sub not in paths and paths.count(j(fake, MS, "Games")) == 1
              and paths.count("D:\\Mutant Shop\\Games") == 1
              and by.get(outer, {}).get("exclude") == [inner], (paths, by.get(outer, {}).get("exclude")))
        s = by.get(share, {})
        check("roots: a configured network path stays a root, with the slower cadence and its warning",
              s.get("state") == "ok" and s.get("network") and s.get("removable") and s.get("why") == "network",
              s)
        act = PF.active_library_paths(cfg, drives=drives, fs=fs, os_api=api)
        check("roots: cloud, missing and switched-off roots are listed, not walked",
              by.get(od, {}).get("state") == "cloud" and by.get(missing, {}).get("state") == "missing"
              and by.get("F:\\Mutant Shop\\Games", {}).get("state") == "off"
              and od not in act and missing not in act and "F:\\Mutant Shop\\Games" not in act
              and share in act, act)
        check("roots: the main drive keeps 3.99.5 keys, other drives (and a path on one) are namespaced",
              by[j(fake, MS, "Games")]["key_serial"] == "" and by[j(fake, LG)]["key_serial"] == ""
              and by[j(fake, LG)]["source"] == "legacy" and by[custom1]["key_serial"] == ""
              and by["D:\\Mutant Shop\\Games"]["key_serial"] == "1111AAAA"
              and by["E:\\Mutant Games"]["key_serial"] == "2222BBBB"
              and by["D:\\Other"]["key_serial"] == "1111AAAA",
              [(r["path"], r["key_serial"]) for r in roots])
        check("roots: a Mutant Shop folder root is marked for RESERVED_TOP pruning, others are not",
              not by[j(fake, MS, "Games")]["shop"] and not by[custom1]["shop"]
              and PF.is_shop_folder("O:\\Mutant Shop") and PF.is_shop_folder(j(tmp, "x", "mutant shop")))
        moved = [dict(drives[2], letter="X:")]
        r2 = PF.library_roots(cfg, drives=moved, fs=fs, os_api=api)
        x = [r for r in r2 if r["path"] == "F:\\Mutant Shop\\Games"]
        check("roots: a drive switched off stays off under another letter (choices by serial)",
              x and x[0]["state"] == "off" and x[0]["key_serial"] == "3333CCCC"
              and PF.drive_use(cfg, 0x3333CCCC) is False and PF.drive_use(cfg, "2222bbbb") is None, x)
        pr = PF.payload_roots(cfg, drives=drives, fs=fs)
        pp = [(r["path"], r["state"], r["read_only"], r["root_id"]) for r in pr]
        check("roots: payload_roots: the main payload root first and writable, other drives read-only "
              "with their root_id, a switched-off drive off",
              pp == [(j(fake, MS), "ok", False, ""),
                     ("D:\\Mutant Shop", "ok", True, "1111AAAA"),
                     ("F:\\Mutant Shop", "off", True, "3333CCCC"),
                     ("E:\\Mutant Payloads & HomeBrews", "ok", True, "2222BBBB")], pp)
        view = dict((d["letter"], d) for d in PF.drives_view(cfg, drives))
        check("roots: drives_view says which drive is used",
              view["D:"]["use"] is True and view["F:"]["use"] is False and view["G:"]["use"] is False
              and not view["D:"]["main"], [(k, v["use"], v["main"]) for k, v in sorted(view.items())])
        # drives_view: a drive whose only folder is a legacy payload folder is in use (payload_roots
        # uses it); the main drive is always used, whatever its switch says.
        ml = PF._letter_of(PF.main_drive({}))
        only_lp = {"letter": "H:", "serial": "5555EEEE", "label": "OldPay", "type": "fixed", "state": "ok",
                   "folder": "", "payload_folder": "", "legacy_games": "",
                   "legacy_payloads": "H:\\Mutant Payloads & HomeBrews"}
        main_d = {"letter": ml, "serial": "98907206", "label": "Windows", "type": "fixed", "state": "ok",
                  "folder": "", "payload_folder": "", "legacy_games": "", "legacy_payloads": ""}
        vcfg = {"library": {"drives": {"98907206": {"use": False}}}}
        v2 = dict((d["letter"], d) for d in PF.drives_view(vcfg, [only_lp, main_d]))
        pr_h = [(r["path"], r["state"]) for r in PF.payload_roots(vcfg, drives=[only_lp], fs=fs)][1:]
        check("roots: drives_view: a drive holding only a legacy payload folder is in use, as payload_roots "
              "uses it", v2["H:"]["use"] is True and pr_h == [("H:\\Mutant Payloads & HomeBrews", "ok")],
              (v2["H:"]["use"], pr_h))
        check("roots: drives_view: the main drive is always used (its switch is ignored)",
              v2[ml]["main"] is True and v2[ml]["use"] is True and v2["H:"]["main"] is False,
              [(k, v["main"], v["use"]) for k, v in sorted(v2.items())])
        # payload_roots: a cloud drive whose marker folder IS its payload folder is never an active root
        cloud_d = {"letter": "O:", "serial": "6666FFFF", "label": "CloudShop", "type": "fixed",
                   "state": "cloud", "why": "cloud", "folder": "O:\\Mutant Shop",
                   "payload_folder": "O:\\Mutant Shop", "legacy_games": "", "legacy_payloads": ""}
        part_d = dict(cloud_d, letter="P:", serial="7777AAAA", folder="P:\\Mutant Shop\\Games",
                      payload_folder="P:\\Mutant Shop")
        prc = [(r["path"], r["state"]) for r in PF.payload_roots({}, drives=[cloud_d, part_d], fs=fs)][1:]
        check("roots: payload_roots: a cloud Mutant Shop that is also the marker is listed cloud, never used; "
              "a payload folder beside a cloud Games is",
              prc == [("O:\\Mutant Shop", "cloud"), ("P:\\Mutant Shop", "ok")], prc)
        # a root inside the pruned Games of a configured Mutant Shop root is a root of its own
        shop = j(tmp, "elsewhere", MS)
        mk(j(shop, "Games", "PS4", "g.pkg"), b"g")
        mk(j(shop, "PS4", "top.pkg"), b"t")
        r3 = PF.library_roots({"library": {"local_paths": [shop, j(shop, "Games")]}}, drives=[], fs=fs,
                              os_api=api)
        seen = []
        for r in r3:
            if r["state"] == "ok":
                seen += [f for _dp, _d, fl in PF.walk_root(r["path"], prune_reserved=r["shop"],
                                                            exclude=r["exclude"]) for f in fl]
        check("roots: a root inside the pruned Games of a Mutant Shop root is walked as its own root",
              sorted(seen).count("g.pkg") == 1 and "top.pkg" in seen,
              ([(r["path"], r["shop"], r["exclude"]) for r in r3], seen))
        # links onto a share: the main drive's legacy games folder and a custom path stay ACTIVE roots,
        # flagged network (the slower cadence and the warning) - 3.99.5 walked them
        netc = j(tmp, "netcustom")
        os.makedirs(netc)
        napi = LstatOs(PF, links={j(fake, LG): "\\\\?\\UNC\\nas\\games", netc: "\\\\?\\UNC\\nas\\more"})
        r4 = dict((r["path"], r) for r in PF.library_roots({"library": {"local_paths": [netc]}}, drives=[],
                                                          fs=fs, os_api=napi))
        lgr, ncr = r4.get(j(fake, LG), {}), r4.get(netc, {})
        check("roots: the main drive's legacy games folder that links onto a share stays an active root, "
              "flagged network",
              lgr.get("state") == "ok" and lgr.get("network") and lgr.get("removable")
              and lgr.get("why") == "network" and lgr.get("source") == "legacy", lgr)
        check("roots: a custom path that links onto a share is flagged network",
              ncr.get("state") == "ok" and ncr.get("network") and ncr.get("removable")
              and ncr.get("why") == "network", ncr)
        # SEM_FAILCRITICALERRORS on the CALLING thread before library_roots touches a folder
        rec = LstatOs(PF)
        box = {}
        th = threading.Thread(target=lambda: box.update(
            tid=threading.get_ident(), roots=PF.library_roots(cfg, drives=drives, fs=fs, os_api=rec)))
        th.start()
        th.join(30)
        mine = [w for t_, w, _a in rec.log if t_ == box.get("tid")]
        check("roots: library_roots asks SEM_FAILCRITICALERRORS for the calling thread before any read",
              mine[:1] == ["sem"] and "lstat" in mine, mine[:4])
    with sandbox(fake):
        roots = PF.library_roots({}, drives=None)
        pr = PF.payload_roots({}, drives=None)
        check("roots: test mode adds no drive and no legacy folder (C0.2)",
              [r["path"] for r in roots] == [j(PF._test_dir(), MS, "Games")]
              and [r["path"] for r in pr] == [j(PF._test_dir(), MS)],
              ([r["path"] for r in roots], [r["path"] for r in pr]))


# --------------------------------------------------------------------------------------------- #
# keys                                                                                            #
# --------------------------------------------------------------------------------------------- #
EMBEDDED_399_REGISTER = '''    def _register(self, abspath, reg=None, sizes=None):
        reg = self.file_registry if reg is None else reg
        sizes = self.file_sizes if sizes is None else sizes
        key = quote(os.path.basename(abspath))
        base, i = key, 1
        while key in reg and reg[key] != abspath:
            key, i = "%s.%d" % (base, i), i + 1
        reg[key] = abspath
        sizes[key] = os.path.getsize(abspath)
        return key'''


def _git_show(rev_path):
    try:
        out = subprocess.run(["git", "-C", ROOT, "show", rev_path], capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return out.stdout.decode("utf-8", "replace")


def _register_399():
    """3.99.5's Library._register (git 8401f8a when git answers; the embedded copy otherwise, which
    the check below holds equal to git)."""
    src = _git_show("8401f8a:companion/server.py")
    text = None
    if src:
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == "Library":
                for fn in node.body:
                    if isinstance(fn, ast.FunctionDef) and fn.name == "_register":
                        seg = ast.get_source_segment(src, fn)
                        text = "    " + seg
        check("keys: the 3.99.5 _register used here is the one in git (8401f8a)",
              text is not None and text.replace("\r\n", "\n") == EMBEDDED_399_REGISTER, text)
    import textwrap
    code = textwrap.dedent(text or EMBEDDED_399_REGISTER)
    g = {"quote": quote, "os": os}
    exec(compile(code, "<3.99.5 Library._register>", "exec"), g)
    return g["_register"]


def section_keys(PF, tmp):
    j = os.path.join
    reg399 = _register_399()
    main = j(tmp, "keysmain")
    names = ["Game (CUSA00001) [v1.00].pkg", "\u00dcn\u00efcode Spiel.pkg", "100% done.pkg", "a+b&c.pkg",
             "space name.pkg", "same.pkg"]
    files = []
    for i, n in enumerate(names):
        p = j(main, "PS4", n)
        mk(p, b"x" * (i + 1))
        files.append(p)
    for sub in ("A", "B", "C"):
        p = j(main, "PS5", sub, "same.pkg")
        mk(p, b"y")
        files.append(p)
    # A main-drive file whose own name looks like a drive key: the ROOT picks the collision spelling
    # (3.99.5's .N), never the text.
    for sub in ("A", "B", "C"):
        p = j(main, "PS5", sub, "PMSDRV-1111AAAA-x.pkg")
        mk(p, b"z")
        files.append(p)
    me = NS(file_registry={}, file_sizes={})
    old_keys = [reg399(me, p) for p in files]
    reg = {}
    root = {"path": main, "key_serial": ""}
    new_keys = [PF.register_key(reg, PF.base_key(root, p), p, bool(root["key_serial"])) for p in files]
    again = [PF.register_key(reg, PF.base_key(root, p), p, drive_key=False) for p in files]
    check("keys: main-drive keys are 3.99.5's, byte for byte (collisions .1 .2 included, also for a file "
          "named like a drive key)",
          old_keys == new_keys == again and me.file_registry == reg and "same.pkg.2" in reg
          and "PMSDRV-1111AAAA-x.pkg.2" in reg, (old_keys, new_keys))
    k = PF.drive_key("1111aaaa", "Game (CUSA00001).pkg")
    import re as _re
    check("keys: other drives' keys are PMSDRV-<SERIAL8>-<quote(basename)>, flat, ending in the extension",
          k == "PMSDRV-1111AAAA-Game%20%28CUSA00001%29.pkg" and k.endswith(".pkg")
          and _re.match(r"^[A-Za-z0-9._%~-]+$", k) and PF.drive_key(0x1111AAAA, "Game (CUSA00001).pkg") == k
          and PF.base_key({"key_serial": "1111AAAA"}, "D:\\x\\Game (CUSA00001).pkg") == k, k)
    dreg, droot = {}, {"key_serial": "1111AAAA"}
    dpaths = ("D:\\Mutant Shop\\Games\\PS4\\A\\update.pkg", "D:\\Mutant Shop\\Games\\PS4\\B\\update.pkg",
              "D:\\Mutant Shop\\Games\\PS4\\C\\update.pkg", "D:\\Mutant Shop\\Games\\PS5\\x.ffpfsc",
              "D:\\Mutant Shop\\Games\\PS5\\y\\x.ffpfsc", "D:\\Mutant Shop\\Games\\PS4\\A\\update.pkg")
    dk = [PF.register_key(dreg, PF.base_key(droot, p), p, bool(droot["key_serial"])) for p in dpaths]
    treg = {}
    dk_text = [PF.register_key(treg, PF.base_key(droot, p), p) for p in dpaths]
    check("keys: a collision on another drive is numbered before the extension (the key still ends in the "
          "file's own extension, C4.5; also when the caller leaves the root out)",
          dk == ["PMSDRV-1111AAAA-update.pkg", "PMSDRV-1111AAAA-update.1.pkg", "PMSDRV-1111AAAA-update.2.pkg",
                 "PMSDRV-1111AAAA-x.ffpfsc", "PMSDRV-1111AAAA-x.1.ffpfsc", "PMSDRV-1111AAAA-update.pkg"]
          and len(dreg) == 5 and dk_text == dk and treg == dreg, (dk, dk_text))
    try:
        PF.drive_key("not-hex", "x.pkg")
        bad = False
    except ValueError:
        bad = True
    check("keys: drive_key refuses a serial that is not one", bad)
    roots = [{"path": "X:\\Lib\\Games", "key_serial": ""},
             {"path": "D:\\Mutant Shop\\Games", "key_serial": "1111AAAA"},
             {"path": "E:\\Mutant Games", "key_serial": "2222BBBB"}]
    plan = [(0, "x.pkg"), (1, "x.pkg"), (1, "z.pkg"), (2, "x.pkg"), (2, "y.pkg"), (0, "x2\\x.pkg")]

    def register(skip):
        r = {}
        for ri, rel in plan:
            if ri == skip:
                continue
            p = j(roots[ri]["path"], rel)
            PF.register_key(r, PF.base_key(roots[ri], p), p, bool(roots[ri]["key_serial"]))
        return r
    full, without_d = register(None), register(1)
    check("keys: unplugging a drive changes no remaining key's target",
          all(full.get(key) == path for key, path in without_d.items()), (full, without_d))
    check("keys: root_of_path finds the deepest root",
          PF.root_of_path("D:\\Mutant Shop\\Games\\PS4\\a.pkg", roots + [{"path": "D:\\Mutant Shop"}])
          is roots[1] and PF.root_of_path("Q:\\x.pkg", roots) is None)


# --------------------------------------------------------------------------------------------- #
# ident: same game on two drives                                                                 #
# --------------------------------------------------------------------------------------------- #
def section_ident(PF, tmp):
    base = {"title_id": "CUSA00001", "kind": "base", "content_id": "UP0001-CUSA00001_00-AAAAAAAAAAAAAAAA",
            "version": "01.00", "size": 100, "file": "Alpha-CUSA00001.pkg"}
    a = dict(base, install_key="Alpha-CUSA00001.pkg", drive="C:", drive_label="Windows")
    b = dict(base, install_key="PMSDRV-1111AAAA-Alpha-CUSA00001.pkg", drive="D:", drive_label="Seagate")
    c = dict(base, install_key="PMSDRV-2222BBBB-Alpha-CUSA00001.pkg", drive="E:", drive_label="STICK")
    d = dict(base, version="01.01", install_key="v2", drive="D:")
    e = dict(base, size=101, install_key="bigger", drive="E:")
    m1 = {"title_id": "PPSA01885", "kind": "backup", "format": "ffpfsc", "size": 5, "file": "E.ffpfsc",
          "install_key": "E.ffpfsc", "drive": "C:"}
    m2 = dict(m1, install_key="PMSDRV-1111AAAA-E.ffpfsc", drive="D:", drive_label="Seagate")
    f1 = {"title_id": "CUSA00002", "kind": "backup", "format": "folder", "is_dir": True, "size": 7,
          "file": "Dump", "install_key": "Dump", "drive": "C:"}
    f2 = dict(f1, install_key="PMSDRV-1111AAAA-Dump", drive="D:")
    u1 = {"title_id": None, "kind": "base", "content_id": "", "version": "", "size": 9, "file": "x.pkg",
          "install_key": "x.pkg"}
    u2 = dict(u1, file="y.pkg", install_key="y.pkg")
    check("ident: the identity tuples (C4.7)",
          PF.item_identity(a) == ("pkg", "CUSA00001", "base", base["content_id"], "01.00", 100)
          and PF.item_identity(m1) == ("mount", "PPSA01885", 5, "ffpfsc")
          and PF.item_identity(f1) == ("dir", "CUSA00002", 7)
          and PF.item_identity(u1) == ("pkg", None, "base", "", "", 9, "x.pkg"),
          (PF.item_identity(a), PF.item_identity(m1), PF.item_identity(f1), PF.item_identity(u1)))
    items = [a, b, c, d, e, m1, m2, f1, f2, u1, u2]
    snap = json.dumps(items, sort_keys=True)
    out = PF.fold_copies(items)
    keys = [o["install_key"] for o in out]
    check("ident: one item per identity, later holders are its copies",
          keys[0] == "Alpha-CUSA00001.pkg" and [x["drive"] for x in out[0]["copies"]] == ["D:", "E:"]
          and out[0]["copies"][0] == {"install_key": b["install_key"], "drive": "D:", "label": "Seagate",
                                      "size": 100}, out[0])
    check("ident: different version or size -> different items",
          keys == ["Alpha-CUSA00001.pkg", "v2", "bigger", "E.ffpfsc", "Dump", "x.pkg", "y.pkg"], keys)
    check("ident: containers and folder dumps fold too",
          [x["install_key"] for x in out[3]["copies"]] == ["PMSDRV-1111AAAA-E.ffpfsc"]
          and [x["install_key"] for x in out[4]["copies"]] == ["PMSDRV-1111AAAA-Dump"])
    check("ident: the input is not changed", json.dumps(items, sort_keys=True) == snap)
    out2 = PF.fold_copies([b, c])
    check("ident: the next copy becomes the item when the first drive goes away",
          len(out2) == 1 and out2[0]["install_key"] == b["install_key"]
          and [x["drive"] for x in out2[0]["copies"]] == ["E:"], out2)
    n1 = {"title_id": "CUSA00003", "kind": "base", "content_id": "", "version": "01.00", "size": 50,
          "file": "First.pkg", "install_key": "First.pkg", "drive": "C:"}
    n2 = dict(n1, file="Second.pkg", install_key="PMSDRV-1111AAAA-Second.pkg", drive="D:")
    out3 = PF.fold_copies([n1, n2])
    check("ident: two packages with a title id but no content id are told apart by their names",
          [o["install_key"] for o in out3] == ["First.pkg", "PMSDRV-1111AAAA-Second.pkg"]
          and PF.item_identity(n1) == ("pkg", "CUSA00003", "base", "", "01.00", 50, "first.pkg"),
          (out3, PF.item_identity(n1)))


# --------------------------------------------------------------------------------------------- #
# walk: walk_root                                                                                 #
# --------------------------------------------------------------------------------------------- #
class WalkOs(object):
    """The real OsApi for a real temporary tree, with these lies: a link that points onto a network
    drive (Z:), one onto a disc drive (Y:), `odd_links` onto a RAM disk (R:), a letter with no volume
    (Q:) and a drive of unknown type (K:), and a link target that is cloud storage. Every call that
    reads (scandir, stat, lstat, readlink, drive_type) is logged with its thread, as is the SEM
    request."""

    TYPES = {"Z": 4, "Y": 5, "R": 6, "Q": 1, "K": 0}

    def __init__(self, pf, net_link, cloud_target, disc_link="", odd_links=None):
        self.inner = pf.OsApi()
        self.net_link = nd(net_link)
        self.cloud_target = nd(cloud_target)
        self.disc_link = nd(disc_link) if disc_link else ""
        self.odd_links = dict((nd(k), v) for k, v in (odd_links or {}).items())
        self.log = []

    def _rec(self, what):
        self.log.append((threading.get_ident(), what))

    def fail_critical_errors(self):
        self._rec("sem")
        return self.inner.fail_critical_errors()

    def scandir(self, p):
        self._rec("scandir")
        return self.inner.scandir(p)

    def stat(self, p):
        self._rec("stat")
        return self.inner.stat(p)

    def readlink(self, p):
        self._rec("readlink")
        if nd(p) == self.net_link:
            return "\\\\?\\Z:\\games"
        if self.disc_link and nd(p) == self.disc_link:
            return "\\\\?\\Y:\\games"
        if nd(p) in self.odd_links:
            return self.odd_links[nd(p)]
        return self.inner.readlink(p)

    def drive_type(self, root):
        self._rec("type")
        if root[0].upper() in self.TYPES:
            return self.TYPES[root[0].upper()]
        return self.inner.drive_type(root)

    def lstat(self, p):
        self._rec("lstat")
        if nd(p) == self.cloud_target:
            st = self.inner.lstat(p)
            return NS(st_file_attributes=st.st_file_attributes | 0x400000, st_reparse_tag=0,
                      st_dev=st.st_dev, st_ino=st.st_ino)
        return self.inner.lstat(p)

    def __getattr__(self, name):
        return getattr(self.inner, name)


def section_walk(PF, tmp):
    j = os.path.join
    W = j(tmp, "walk")
    plain = j(W, "plain")
    rnd = random.Random(7)
    for i in range(40):
        depth = rnd.randint(0, 3)
        parts = [rnd.choice(["PS4", "PS5", "Game A", "Game B", "sub", "x"]) for _ in range(depth)]
        mk(j(plain, *(parts + ["f%d.pkg" % i])), b"p")
    got = [(dp, sorted(ds), sorted(fs)) for dp, ds, fs in PF.walk_root(plain)]
    want = [(dp, sorted(ds), sorted(fs)) for dp, ds, fs in os.walk(plain)]
    check("walk: on a plain tree it is os.walk, step for step", got == want, (len(got), len(want)))
    first = []
    for dp, ds, fs in PF.walk_root(plain):
        first.append(dp)
        ds[:] = []
    check("walk: a caller prunes dirnames in place as with os.walk", first == [plain], first)
    ex = [dp for dp, _d, _f in PF.walk_root(plain, exclude=[j(plain, "PS4")])]
    check("walk: an excluded nested root is not entered",
          not any(os.path.normcase(x).startswith(os.path.normcase(j(plain, "PS4"))) for x in ex)
          and os.path.isdir(j(plain, "PS4")) is True or not os.path.isdir(j(plain, "PS4")), ex)
    shop = j(W, "shopdrive", MS)
    for rel in ("Games\\g.pkg", "Payloads\\PS5\\p.pkg", "Homebrews\\h.pkg", "Game Mods\\m.elf",
                "PS4\\k.pkg", "top.pkg"):
        mk(j(shop, rel), b"s")
    seen = sorted(os.path.relpath(j(dp, f), shop) for dp, _d, fs in PF.walk_root(shop) for f in fs)
    check("walk: a Mutant Shop root never walks Games, Payloads, Homebrews or Game Mods",
          seen == [j("PS4", "k.pkg"), "top.pkg"], seen)
    custom = j(W, "PS4")
    mk(j(custom, "Games", "x.pkg"), b"c")
    seen = [f for _dp, _d, fs in PF.walk_root(custom) for f in fs]
    check("walk: a custom root keeps a child named Games (D:\\PS4\\Games\\x.pkg)", seen == ["x.pkg"], seen)
    # A custom root that is a drive root (D:\) and holds the Mutant Shop folder - and a 3.99.5 payload
    # folder: their payload side is never games; the Mutant Shop's own Games is (no exclude here).
    droot = j(W, "droot")
    for rel in (MS + "\\Games\\PS4\\g.pkg", MS + "\\Payloads\\PS4\\p.pkg", MS + "\\Homebrews\\PS4\\h.pkg",
                MS + "\\Game Mods\\PS5\\m.pkg", LP + "\\Homebrews\\PS4\\old.pkg", "Other\\Payloads\\o.pkg"):
        mk(j(droot, rel), b"d")
    seen = sorted(os.path.relpath(j(dp, f), droot) for dp, _d, fs in PF.walk_root(droot) for f in fs)
    check("walk: below its root a Mutant Shop folder's Payloads, Homebrews and Game Mods are not walked, nor "
          "a 3.99.5 payload folder; its Games and any other Payloads are",
          seen == [j(MS, "Games", "PS4", "g.pkg"), j("Other", "Payloads", "o.pkg")], seen)
    if not IS_WIN:
        return
    root = j(W, "root")
    tgt = j(W, "tgt")
    mk(j(root, "PS4", "a.pkg"), b"a")
    mk(j(tgt, "inner", "b.pkg"), b"b")
    mk(j(W, "nettgt", "n.pkg"), b"n")
    mk(j(W, "cltgt", "c.pkg"), b"c")
    mk(j(W, "disctgt", "d.pkg"), b"d")
    mk(j(root, "od", "o.pkg"), b"o")
    odd = {}
    for name, letter in (("ram", "R"), ("noroot", "Q"), ("unk", "K")):
        mk(j(W, name + "tgt", name + ".pkg"), b"x")
        odd[j(root, name)] = "\\\\?\\%s:\\games" % letter
    try:
        junction(tgt, j(root, "link"))
        junction(root, j(tgt, "back"))                  # a loop
        junction(j(W, "nettgt"), j(root, "net"))
        junction(j(W, "cltgt"), j(root, "cl"))
        junction(j(W, "disctgt"), j(root, "disc"))
        for name in ("ram", "noroot", "unk"):
            junction(j(W, name + "tgt"), j(root, name))
        api = WalkOs(PF, j(root, "net"), j(W, "cltgt"), disc_link=j(root, "disc"), odd_links=odd)
        skipped = []
        box = {}

        def walk_in_thread():
            box["tid"] = threading.get_ident()
            box["walked"] = list(PF.walk_root(root, skipped, os_api=api))
        with env(OneDrive=j(root, "od")):
            th = threading.Thread(target=walk_in_thread)
            th.start()
            th.join(60)
        walked = box.get("walked") or []
        mine = [w for t_, w in api.log if t_ == box.get("tid")]
        check("walk: the walking thread asks SEM_FAILCRITICALERRORS before its first read",
              mine[:1] == ["sem"] and "stat" in mine and "scandir" in mine and "lstat" in mine, mine[:4])
        files = [j(dp, f) for dp, _d, fs in walked for f in fs]
        names = sorted(os.path.basename(f) for f in files)
        check("walk: a junction to a local folder is followed",
              j(root, "link", "inner", "b.pkg") in files, files)
        check("walk: a junction loop is walked once",
              names == ["a.pkg", "b.pkg"] and len(walked) <= 6, (names, [w[0] for w in walked]))
        sk = sorted((os.path.basename(x["path"]), x["why"]) for x in skipped)
        check("walk: a link onto a network drive is pruned and listed", ("net", "network") in sk, sk)
        check("walk: a link onto a disc drive is pruned and listed", ("disc", "link") in sk, sk)
        check("walk: a link onto a RAM disk, a letter with no volume or a drive of unknown type is pruned and "
              "listed", all((n, "link") in sk for n in ("ram", "noroot", "unk")), sk)
        check("walk: a link into cloud storage is pruned and listed", ("cl", "cloud") in sk, sk)
        check("walk: a cloud folder (under OneDrive) is pruned and listed", ("od", "cloud") in sk, sk)
        check("walk: is_reparse / is_cloud / link_verdict on a real junction",
              PF.is_reparse(j(root, "link")) and not PF.is_reparse(j(root, "PS4"))
              and not PF.is_cloud(j(root, "PS4")) and PF.link_verdict(j(root, "link")) == ""
              and PF.link_verdict(j(root, "PS4")) == "")
    finally:
        drop_junctions()


# --------------------------------------------------------------------------------------------- #
# hash / eq / down                                                                               #
# --------------------------------------------------------------------------------------------- #
def section_hash(PF, tmp):
    cache = {"X:\\Old Games\\PS4\\a.pkg|10|100": "h1",
             "x:\\old games\\PS5\\B.pkg|5|50": "h2",
             "X:\\Old Games2\\x.pkg|1|1": "h3",
             "X:\\Other\\y.pkg|1|1": "h4"}
    new, n = PF.rewrite_hash_keys(cache, {"X:\\Old Games": "X:\\Lib\\Games"})
    check("hash: a moved folder moves every key under it (any case), keeping its sha",
          n == 2 and new.get("X:\\Lib\\Games\\PS4\\a.pkg|10|100") == "h1"
          and new.get("X:\\Lib\\Games\\PS5\\B.pkg|5|50") == "h2", new)
    check("hash: a sibling folder is not moved",
          new.get("X:\\Old Games2\\x.pkg|1|1") == "h3" and new.get("X:\\Other\\y.pkg|1|1") == "h4", new)
    new, n = PF.rewrite_hash_keys(cache, {"X:\\Old Games\\PS4\\a.pkg": "X:\\Old Games\\PS4\\A-CUSA1.pkg"})
    check("hash: a renamed file moves its one key",
          n == 1 and new.get("X:\\Old Games\\PS4\\A-CUSA1.pkg|10|100") == "h1" and len(new) == 4, new)
    hp = os.path.join(tmp, "hashes.json")
    with io.open(hp, "w", encoding="utf-8") as f:
        json.dump(cache, f)
    n1 = PF.rewrite_hash_paths(hp, {"X:\\Old Games": "X:\\Lib\\Games"})
    m1 = os.stat(hp).st_mtime_ns
    time.sleep(0.02)
    n2 = PF.rewrite_hash_paths(hp, {"X:\\Old Games": "X:\\Lib\\Games"})
    with io.open(hp, encoding="utf-8") as f:
        on_disk = json.load(f)
    check("hash: hashes.json rewritten once; nothing to move -> not rewritten",
          n1 == 2 and n2 == 0 and os.stat(hp).st_mtime_ns == m1
          and "X:\\Lib\\Games\\PS4\\a.pkg|10|100" in on_disk, (n1, n2))
    check("hash: a missing cache moves nothing",
          PF.rewrite_hash_paths(os.path.join(tmp, "none.json"), {"a": "b"}) == 0)


def section_eq(PF, tmp):
    yes = [("X:\\Lib\\Games\\x.pkg", "x:\\lib\\games\\X.PKG"),
           ("\\\\?\\X:\\Lib\\Games\\x.pkg", "X:\\Lib\\Games\\x.pkg"),
           ("X:/Lib/Games/x.pkg", "X:\\Lib\\Games\\x.pkg"),
           ("X:\\Lib\\Games\\", "X:\\Lib\\Games"),
           ("X:\\Lib\\Games\\.\\x.pkg", "X:\\Lib\\Games\\x.pkg"),
           ("\\\\localhost\\C$\\Data\\x.pkg", "C:\\Data\\x.pkg")]
    no = [("C:\\a\\x.pkg", "C:\\a\\y.pkg"), ("", ""), (None, "C:\\x"), ("C:\\a", "D:\\a"),
          ("C:\\a\\x.pkg", "C:\\a\\x.pkg.1")]
    bad = [p for p in yes if not PF.real_paths_equal(*p)]
    check("eq: the same path in another spelling is equal (case, \\\\?\\, slashes, a trailing "
          "separator, this PC's share)", not bad, bad)
    bad = [p for p in no if PF.real_paths_equal(*p)]
    check("eq: different paths are not", not bad, bad)


def _companion_399(tmp):
    """3.99.5's companion folder (git 8401f8a, this repository's own history) unpacked under `tmp`,
    or None when git cannot answer."""
    try:
        out = subprocess.run(["git", "-C", ROOT, "archive", "--format=tar", "8401f8a", "companion"],
                             capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0 or not out.stdout:
        return None
    import tarfile
    dest = os.path.join(tmp, "v399")
    with tarfile.open(fileobj=io.BytesIO(out.stdout)) as tf:
        tf.extractall(dest)
    return os.path.join(dest, "companion")


# 3.99.5's OWN Library.scan and payloads.source_root/scan over a config, in a child process: the
# 4.0.0 guard's audit hook goes in first (test mode), then 3.99.5's server and payloads are imported
# from the unpacked folder. 3.99.5's literal payload folder on C: is pointed at the fake drive's.
CHILD_399 = r'''
import io, json, os, sys
comp399, cfg_path, legacy_src = sys.argv[1:4]
import pcfolders as G
G.install_guard_hook()
del sys.modules["pcfolders"]
sys.path.insert(0, comp399)
import server as S
import payloads as P
with io.open(cfg_path, encoding="utf-8") as f:
    cfg = json.load(f)
full = json.loads(json.dumps(S.DEFAULT_CONFIG))
for k, v in cfg.items():
    if isinstance(v, dict) and isinstance(full.get(k), dict):
        full[k].update(v)
    else:
        full[k] = v
P.DEFAULT_SRC = legacy_src
lib = S.Library(full)
lib.scan()
src = P.source_root(full)
items = P.scan(src) if os.path.isdir(src) else []
print(json.dumps({"registry": lib.file_registry, "source_root": src,
                  "ids": sorted(set(str(i.get("id")) for i in items)), "server": S.__file__}))
'''


def section_down(PF, tmp):
    j = os.path.join
    M = "X:\\Mutant Shop"
    done = {"drives": {"98907206": {"letter": "X:", "main": True, "state": "done", "left_behind": [],
                                    "steps": [{"id": "payloads", "from": "X:\\" + LP, "to": M, "result": "moved"},
                                              {"id": "games", "from": "X:\\" + LG, "to": M + "\\Games",
                                               "result": "moved"}]}}}
    cfg = {"library": {"local_paths": ["X:\\" + LG, "X:\\Mutant games\\", "D:\\MyGames"],
                       "sources_file": "sources.json"}, "config_rev": 1, "_loaded": "token"}
    snap = json.dumps(cfg, sort_keys=True)
    new, changed = PF.downgrade_safe_config(cfg, done, M)
    check("down: local_paths names the moved games folder (equal spellings once, the rest kept)",
          new["library"]["local_paths"] == [M + "\\Games", "D:\\MyGames"]
          and new["library"]["sources_file"] == "sources.json", new["library"])
    check("down: payloads.root is the main root, config_rev 2, private keys kept",
          changed and new.get("payloads", {}).get("root") == M and new.get("config_rev") == 2
          and new.get("_loaded") == "token", new)
    check("down: the input dict is not changed", json.dumps(cfg, sort_keys=True) == snap)
    again, ch2 = PF.downgrade_safe_config(new, done, M)
    check("down: applied twice it changes nothing more", not ch2 and again == new)
    # A 3.99.5 started after the move put its folder back in front of the new one (its own adoption):
    # the next 4.0.0 start names the new place once.
    back = {"library": {"local_paths": ["X:\\" + LG, M + "\\Games", "D:\\MyGames"]}}
    n9, _ = PF.downgrade_safe_config(back, done, M)
    check("down: a 3.99.5 that put its folder back in front of the new one: the new place is named once",
          n9["library"]["local_paths"] == [M + "\\Games", "D:\\MyGames"], n9["library"])
    deferred = {"drives": {"1": {"main": True, "state": "deferred", "steps": [
        {"id": "payloads", "from": "X:\\" + LP, "to": M, "result": "deferred"},
        {"id": "games", "from": "X:\\" + LG, "to": M + "\\Games", "result": "deferred"}]}}}
    same, ch3 = PF.downgrade_safe_config(cfg, deferred, M)
    check("down: a deferred move changes nothing", not ch3 and same == cfg)
    pskip = {"drives": {"1": {"main": True, "state": "done", "steps": [
        {"id": "payloads", "from": "X:\\" + LP, "to": M, "result": "skipped", "why": "cloud"},
        {"id": "games", "from": "X:\\" + LG, "to": M + "\\Games", "result": "moved"}]}}}
    n4, _ = PF.downgrade_safe_config({"library": {"local_paths": ["X:\\" + LG]}}, pskip, M)
    check("down: a skipped payload folder keeps payloads.root as it was (absent)",
          "payloads" not in n4 and n4["library"]["local_paths"] == [M + "\\Games"], n4)
    n5, _ = PF.downgrade_safe_config({"payloads": {"root": "D:\\MyPayloads"}}, done, M)
    check("down: a payloads.root of the user's own stays", n5["payloads"]["root"] == "D:\\MyPayloads", n5)
    gskip = {"drives": {"1": {"main": True, "state": "skipped", "steps": [
        {"id": "games", "from": "X:\\" + LG, "to": M + "\\Games", "result": "skipped", "why": "reparse"}]}}}
    n8, ch8 = PF.downgrade_safe_config({"library": {"local_paths": ["X:\\" + LG]}}, gskip, M)
    check("down: a main drive whose legacy folders are skipped for good (its new folder made beside them) "
          "adds <main>\\Games, keeps the legacy folder, points payloads.root at the main root",
          ch8 and n8["library"]["local_paths"] == [M + "\\Games", "X:\\" + LG]
          and n8.get("payloads", {}).get("root") == M and n8.get("config_rev") == 2, n8)
    two = {"drives": dict(done["drives"], **{"1111AAAA": {"letter": "D:", "main": False, "state": "done", "steps": [
        {"id": "payloads", "from": "D:\\" + LP, "to": "D:\\" + MS, "result": "moved"},
        {"id": "games", "from": "D:\\" + LG, "to": "D:\\" + MS + "\\Games", "result": "moved"}]}})}
    n7, _ = PF.downgrade_safe_config({"payloads": {"root": "d:\\" + LP.lower()},
                                      "library": {"local_paths": ["D:\\" + LG]}}, two, M)
    check("down: a payloads.root on another drive follows its folder (and its games path too)",
          n7["payloads"]["root"] == "D:\\" + MS
          and n7["library"]["local_paths"] == [M + "\\Games", "D:\\" + MS + "\\Games"], n7)
    fresh = {"drives": {"1": {"main": True, "state": "fresh", "steps": []}}}
    n6, _ = PF.downgrade_safe_config({}, fresh, M)
    check("down: a fresh PC gets local_paths [<main>\\Games] and payloads.root <main>",
          n6.get("library", {}).get("local_paths") == [M + "\\Games"]
          and n6.get("payloads", {}).get("root") == M and n6.get("config_rev") == 2, n6)
    # what 3.99.5 itself reads after a real move
    fake, jp, _spy = run_s1(PF, tmp, "downC")
    pkgs = sorted(rel for rel in S1_FILES if rel.startswith(LG))
    cfg399 = {"library": {"local_paths": [j(fake, LG)]}, "config_rev": 1}
    with fake_drive(fake):
        res = PF.migrate(cfg399, jp, fs=SpyFs(PF), drive=fake, main=True, sleep=noop_sleep)
        new, _ = PF.downgrade_safe_config(cfg399, res, PF.main_root({}))
    comp399 = _companion_399(tmp)
    if not comp399:
        check("down: 3.99.5's companion read from git 8401f8a", False, "git archive failed")
        return
    cp = j(tmp, "down-config.json")
    with io.open(cp, "w", encoding="utf-8") as f:
        json.dump(new, f)
    doc, _r = run_child(tmp, "down399", CHILD_399, [comp399, cp, j(fake, LP)],
                       {"PMS_TEST_MODE": "1", "PMS_CONFIG": j(tmp, "down399-cfg", "config.json")})
    reg = doc.get("registry") or {}
    found = sorted(os.path.relpath(p, j(fake, MS)) for p in reg.values())
    # every package that moved, at its new place: games under Games, homebrew packages where the
    # payload folder went (3.99.5's Library registers those too)
    want = sorted([j("Games", os.path.relpath(rel, LG)) for rel in pkgs]
                  + [os.path.relpath(rel, LP) for rel in S1_FILES if rel.startswith(LP) and rel.endswith(".pkg")])
    in_games = nc(j(fake, MS, "Games")) + os.sep
    game_keys = [(k, p) for k, p in reg.items() if nc(p).startswith(in_games)]
    check("down: 3.99.5's own Library.scan (git 8401f8a) over the rewritten config registers every moved "
          "game and homebrew package, the games under 3.99.5's keys",
          found == want and len(game_keys) == len(pkgs)
          and all(k == quote(os.path.basename(p)) for k, p in game_keys)
          and nc(doc.get("server", "")).startswith(nc(comp399)), (found, want, sorted(reg), doc.get("error")))
    check("down: 3.99.5's source_root (git 8401f8a) over the rewritten config finds the payloads",
          doc.get("source_root") == j(fake, MS) and "kstuff" in (doc.get("ids") or []),
          (doc.get("source_root"), doc.get("ids"), doc.get("error")))


# --------------------------------------------------------------------------------------------- #
# exit: the clean-up of a test's own temporary Mutant Shop                                       #
# --------------------------------------------------------------------------------------------- #
# A test-mode child (PMS_CONFIG set, so the import makes nothing) asks for main_root({}), which
# registers the exit-time clean-up of <temp>\pms-test-<pid>\Mutant Shop. "plain": it makes that folder
# with a file in it. "link": before the import it leaves a junction under its own pms-test-<pid> name
# that points at another folder holding a Mutant Shop.
CHILD_EXIT = r'''
import io, json, os, sys
mode, victim = sys.argv[1], sys.argv[2]
own = os.path.join(os.environ["TEMP"], "pms-test-%d" % os.getpid())
if mode == "link":
    import _winapi
    _winapi.CreateJunction(victim, own)
import pcfolders as PF
mr = PF.main_root({})
if mode == "plain":
    os.makedirs(os.path.join(mr, "Games", "PS4"))
    with io.open(os.path.join(mr, "Games", "PS4", "mine.pkg"), "w", encoding="utf-8") as f:
        f.write("x")
print(json.dumps({"pid": os.getpid(), "main_root": mr, "test_mode": PF.test_mode()}))
'''


def section_exit(PF, tmp):
    j = os.path.join
    if not IS_WIN:
        check("exit: Windows only (junctions)", True)
        return
    t = j(tmp, "temp")                            # the children's temporary folder
    os.makedirs(t)
    victim = j(tmp, "victim")
    mk(j(victim, MS, "Games", "precious.pkg"), b"precious")
    envx = {"PMS_TEST_MODE": "1", "PMS_CONFIG": j(tmp, "cfg", "config.json"), "TEMP": t, "TMP": t, "TMPDIR": t}
    plain, _r = run_child(tmp, "exit-plain", CHILD_EXIT, ["plain", victim], envx)
    own = j(t, "pms-test-%s" % plain.get("pid"))
    check("exit: a test's own <temp>\\pms-test-<pid>\\Mutant Shop is removed when the process ends",
          plain.get("test_mode") is True and plain.get("main_root") == j(own, MS) and not os.path.lexists(own),
          (plain, os.listdir(t)))
    link, _r = run_child(tmp, "exit-link", CHILD_EXIT, ["link", victim], envx)
    lown = j(t, "pms-test-%s" % link.get("pid"))
    survived = os.path.isfile(j(victim, MS, "Games", "precious.pkg"))
    if os.path.lexists(lown):
        try:
            os.rmdir(lown)                        # the junction itself, never its target
        except OSError:
            pass
    check("exit: the clean-up never empties the folder a link left under that name points at",
          link.get("main_root") == j(lown, MS) and survived, (link, survived))


# --------------------------------------------------------------------------------------------- #
# guard: every RealFs write asks guard_write itself                                              #
# --------------------------------------------------------------------------------------------- #
# A child that imports pcfolders ALONE - no audit hook - aims every RealFs write at
# <SystemDrive>\Mutant Shop\__pms_probe_<uuid>__\x, whose parent does not exist: each must be refused
# by guard_write (RealRootRefused) before the system is asked; without it the call fails with "not
# found" instead, and nothing is made either way.
CHILD_GUARD = r'''
import json, os, sys, uuid
import pcfolders as PF
probe = os.path.join(PF._true_system_drive(), PF.MAIN_NAME, "__pms_probe_%s__" % uuid.uuid4().hex)
x = os.path.join(probe, "x")
absent = os.path.join(sys.argv[1], "absent-%s" % uuid.uuid4().hex)
fs = PF.RealFs()
out = {"hook": PF._STATE.get("hook") is not None, "test_mode": PF.test_mode()}
for name, fn, args in (("mkdir", fs.mkdir, (x,)), ("rename_from", fs.rename, (x, absent)),
                       ("rename_to", fs.rename, (absent, x)), ("rmdir", fs.rmdir, (x,)),
                       ("journal", fs.write_text_atomic, (x, "{}"))):
    try:
        fn(*args)
        out[name] = "done"
    except PF.RealRootRefused:
        out[name] = "refused"
    except OSError as e:
        out[name] = type(e).__name__
out["left"] = os.path.lexists(probe) or os.path.lexists(absent)
print(json.dumps(out))
'''


def section_guard(PF, tmp):
    j = os.path.join
    probes = {}
    for mode, extra in (("level 1", {}),
                        ("test mode", {"PMS_TEST_MODE": "1", "PMS_CONFIG": j(tmp, "gcfg", "config.json")})):
        probes[mode], _r = run_child(tmp, "guard-" + mode.replace(" ", ""), CHILD_GUARD, [tmp], extra)
    for what, label in (("mkdir", "RealFs.mkdir"), ("rename_from", "RealFs.rename (its source)"),
                        ("rename_to", "RealFs.rename (its destination)"), ("rmdir", "RealFs.rmdir"),
                        ("journal", "RealFs.write_text_atomic (the journal)")):
        got = [(m, d.get(what), d.get("hook"), d.get("test_mode"), d.get("left"))
               for m, d in sorted(probes.items())]
        check("guard: %s asks guard_write itself - refused under a real folder with no audit hook "
              "(level 1 and test mode)" % label,
              got == [("level 1", "refused", False, False, False), ("test mode", "refused", False, True, False)],
              (got, [d.get("error") for d in probes.values()]))


# --------------------------------------------------------------------------------------------- #
# real: the real OsApi (shape only)                                                              #
# --------------------------------------------------------------------------------------------- #
def section_real(PF, tmp):
    if not IS_WIN:
        check("real: Windows only", True)
        return
    api = PF.OsApi()
    t0 = time.monotonic()
    try:
        api.fail_critical_errors()
        sem = True
    except Exception as e:                        # noqa: BLE001
        sem = str(e)
    rep = PF.probe_drives(api, timeout=2.0, hung={})
    took = time.monotonic() - t0
    keys = {"letter", "root", "serial", "label", "fs", "type", "total", "free", "folder", "legacy", "shop",
            "payload_folder", "legacy_games", "legacy_payloads", "state", "why", "titles"}
    ok = all(set(d) == keys and d["type"] in ("fixed", "removable")
             and d["state"] in ("ok", "not-ready", "not-answering", "cloud") for d in rep["drives"])
    check("real: the real OsApi answers in the Drive shape within the wait",
          sem is True and isinstance(rep["mask"], int) and rep["mask"] > 0 and ok and took < 10,
          (sem, rep["mask"], took))
    check("real: no discovery runs in test mode by itself (DRIVES stays empty)",
          PF.DRIVES.tick() is False and PF.DRIVES.drives() == [])


def section_paywait(PF, tmp):
    """While the main drive's payload move is deferred, payload_root is the 3.99.5
    folder and the main Mutant Shop's Game Mods (where the app places a game's mod, never into the
    3.99.5 folder - C3 precondition 7) would be scanned by nothing: payload_roots lists it second."""
    j = os.path.join
    fake = new_drive(tmp, "waitC")
    mk(j(fake, LP, "Payloads", "PS5", "x", "y.elf"), b"\x7fELF")
    leo = j(fake, MS, "Game Mods", "PS5", "GTA 6", "LeonidaLoader_v0.4b.elf")
    mk(leo, b"\x7fELF")
    with fake_drive(fake):
        pr = PF.payload_root({})
        roots = PF.payload_roots({}, drives=[])
        ids = [(r["path"], r.get("root_id"), r["state"], r.get("source")) for r in roots]
        check("paywait: while the payloads wait in their 3.99.5 folder, the main Mutant Shop holding Game "
              "Mods is the second payload root",
              nc(pr) == nc(j(fake, LP)) and len(roots) == 2 and nc(roots[0]["path"]) == nc(j(fake, LP))
              and roots[0].get("root_id") == "" and nc(roots[1]["path"]) == nc(j(fake, MS))
              and roots[1].get("root_id") == PF.MAIN_SHOP_ROOT_ID and roots[1]["state"] == "ok"
              and roots[1].get("read_only") is False, ids)
        named = PF.payload_roots({"payloads": {"root": j(fake, LP)}}, drives=[])
        check("paywait: ...not when the config names the payload folder (control)",
              [nc(r["path"]) for r in named] == [nc(j(fake, LP))], [r["path"] for r in named])
    os.remove(leo)
    shutil.rmtree(j(fake, MS, "Game Mods"))
    with fake_drive(fake):
        bare = PF.payload_roots({}, drives=[])
        check("paywait: ...nor without a Game Mods folder there (control)",
              [nc(r["path"]) for r in bare] == [nc(j(fake, LP))], [r["path"] for r in bare])
    os.makedirs(j(fake, MS, "Payloads"))
    os.makedirs(j(fake, MS, "Game Mods"))
    with fake_drive(fake):
        moved = PF.payload_roots({}, drives=[])
        check("paywait: ...nor once the payloads are in Mutant Shop (it is the payload root itself)",
              [nc(r["path"]) for r in moved] == [nc(j(fake, MS))], [r["path"] for r in moved])


SECTIONS = (("layout", section_layout), ("tree", section_tree), ("other", section_other),
            ("s1", section_s1), ("idem", section_idem),
            ("crash", section_crash), ("inuse", section_inuse), ("comp", section_comp),
            ("merge", section_merge), ("pre", section_pre), ("gate", section_gate), ("plan", section_plan),
            ("disc", section_disc), ("cache", section_cache), ("roots", section_roots),
            ("paywait", section_paywait), ("keys", section_keys),
            ("ident", section_ident), ("walk", section_walk), ("hash", section_hash), ("eq", section_eq),
            ("down", section_down), ("exit", section_exit), ("guard", section_guard), ("real", section_real))


def run_sections(names):
    PF = load_pf()
    base = tempfile.mkdtemp(prefix="pms-w1f-")
    try:
        for name, fn in SECTIONS:
            if name not in names:
                continue
            tmp = os.path.join(base, name)
            os.makedirs(tmp)
            try:
                fn(PF, tmp)
            except PerturbMiss:
                raise
            except Exception as e:                # noqa: BLE001 - a crash in a part is a red check
                import traceback
                check("%s: the part ran to its end" % name, False,
                      "%s: %s | %s" % (type(e).__name__, e, traceback.format_exc().splitlines()[-3:]))
            finally:
                drop_junctions()
    finally:
        drop_junctions()
        shutil.rmtree(base, ignore_errors=True)


# --------------------------------------------------------------------------------------------- #
# --perturb                                                                                       #
# --------------------------------------------------------------------------------------------- #
def _p(name, sections, expect, *patches):
    return {"name": name, "sections": sections, "expect": expect, "patches": list(patches)}


PERTURBATIONS = [
    _p("downgrade_safe_config names the new games folder twice when the list already holds it", ("down",),
       "down: a 3.99.5 that put its folder back in front of the new one: the new place is named once",
       ("        if swapped and any(_cfg_key(q) == _cfg_key(o) for o in out + paths[i + 1:]):\n",
        "        if swapped and any(_cfg_key(q) == _cfg_key(o) for o in out):\n")),
    _p("the main drive's Mutant Shop\\Game Mods not listed while the payloads wait in their 3.99.5 folder",
       ("paywait",), "paywait: while the payloads wait in their 3.99.5 folder, the main Mutant Shop holding "
       "Game Mods is the second payload root",
       ("        if not real_paths_equal(pr, mr) and _calm(f.isdir, os.path.join(mr, GAME_MODS_DIR)):\n",
        "        if False:\n")),
    _p("ensure_main_tree creates the tree while a legacy folder waits", ("tree",),
       "tree: nothing under the new name while a legacy folder waits",
       ('            return {"ok": False, "deferred": True, "root": root, "created": [],\n',
        '            pass\n            _x = {"ok": False, "deferred": True, "root": root, "created": [],\n')),
    _p("ensure_main_tree makes Payloads while the payloads stay in a legacy folder", ("tree",),
       "tree: only the Games side while the payloads stay in a legacy folder",
       ("    payload_side = configured or real_paths_equal(payload_root(cfg, fs), root)\n",
        "    payload_side = True\n")),
    _p("a fresh main drive gets no tree from migrate", ("other",),
       "other: a fresh main drive gets the C2 tree through migrate",
       ("            _layout(run, new, True, True)        # S0: a fresh tree\n", "            pass\n")),
    _p("another drive gets the whole C2 tree", ("other",), "other: another drive gets only what it had plus Games",
       ("    want = _tree_dirs(new, payload_side) if is_main else [new, os.path.join(new, GAMES_DIR)]\n",
        "    want = _tree_dirs(new, payload_side)\n")),
    _p("ensure_main_tree waits for a legacy folder that never moves", ("tree",),
       "tree: a legacy folder that never moves",
       ("        if run.isdir(src) and _preconditions(run, src, drive, keep, payload) not in _PERMANENT_WHYS:\n",
        "        if run.isdir(src):\n")),
    _p("migrate makes no new folder beside a legacy folder skipped for good", ("other",),
       "other: a main drive whose only legacy folder is skipped for good",
       ("        has_new = run.mkdir(new) is None\n", "        pass\n")),
    _p("migrate makes no new folder when both legacy folders are skipped for good", ("other",),
       "other: both legacy folders skipped for good",
       ("        has_new = run.mkdir(new) is None\n", "        pass\n")),
    _p("a gone legacy folder journaled 'already' with nothing to show it was there", ("other",),
       "other: a fresh start cut short before its journal",
       ('        elif run.isdir(dst) and ((p or {}).get("result") in ("moved", "already", "deferred")\n'
        '                                 or ((p or {}).get("result") == "skipped"\n'
        '                                     and (p or {}).get("why") not in _PERMANENT_WHYS)\n'
        "                                 or (not prev and seen())):\n", "        elif run.isdir(dst):\n")),
    _p("what the disk shows outweighs this drive's journal entry", ("other",),
       "other: a games move that waits (a file in use) beside the layout",
       ("                                 or (not prev and seen())):\n",
        "                                 or seen()):\n")),
    _p("an earlier step skipped for good taken as a sign the folder moved", ("other",),
       "other: a legacy folder skipped for good and then removed by the user is no move",
       ('        elif run.isdir(dst) and ((p or {}).get("result") in ("moved", "already", "deferred")\n',
        "        elif run.isdir(dst) and (bool(p)\n")),
    _p("a games folder skipped for good taken as a sign the payloads moved", ("other",),
       "other: a start cut short before its journal beside a games folder skipped for good",
       ("                             and games_why(run.isdir(new)) not in _PERMANENT_WHYS)\n",
        "                             and True)\n")),
    _p("a new folder holding no Payloads or Homebrews taken as a moved payload folder", ("other",),
       "other: a Mutant Shop\\Games made by hand beside a legacy Mutant Games",
       ("        if not any(run.isdir(os.path.join(new, t)) for t in (PAYLOADS_DIR, HOMEBREWS_DIR)):\n"
        "            return False\n", "")),
    _p("Games inside the payload folder counted a folder that never moves", ("tree",),
       "tree: Games inside the legacy payload folder (precondition 7) holds the tree back",
       ("_PERMANENT_WHYS = (WHY_REPARSE, WHY_CLOUD, WHY_OTHER_VOLUME, WHY_EXE_INSIDE)\n",
        "_PERMANENT_WHYS = (WHY_REPARSE, WHY_CLOUD, WHY_OTHER_VOLUME, WHY_EXE_INSIDE, WHY_GAMES_INSIDE)\n")),
    _p("a config naming the legacy folder not taken as a sign it moved", ("crash",),
       "crash: cut short after both renames",
       ("        return any(_cfg_key(v) == want for _w, v in _config_roots(cfg))\n", "        return False\n")),
    _p("a step skipped only because the drive was switched off not taken as a sign the folder moved", ("crash",),
       "crash: a drive switched off and then on",
       ('                                 or ((p or {}).get("result") == "skipped"\n'
        '                                     and (p or {}).get("why") not in _PERMANENT_WHYS)\n', "")),
    _p("a games move that waited (deferred) not taken as a sign the folder moved", ("crash",),
       "crash: a games move that waited (a file in use)",
       ('        elif run.isdir(dst) and ((p or {}).get("result") in ("moved", "already", "deferred")\n',
        '        elif run.isdir(dst) and ((p or {}).get("result") in ("moved", "already")\n')),
    _p("the config naming the legacy payload folder not taken as a sign it moved (p_seen without named(lp))",
       ("crash",), "crash: a main drive with only a legacy payload folder",
       ("        return named(lp) or ((has_lg or named(lg))\n",
        "        return False or ((has_lg or named(lg))\n")),
    _p("the extra top-level folders not listed", ("s1",),
       "s1: the extra top-level folder moved with it is listed in the journal",
       ("        if extras:                               # C3: extra top-level folders move with it, listed\n",
        "        if False:\n")),
    _p("RealFs.rename copies and deletes", ("s1",), "s1: never a copy",
       ('        guard_write(dst, None, "move")\n        os.rename(src, dst)\n',
        '        guard_write(dst, None, "move")\n        shutil.copytree(src, dst)\n        shutil.rmtree(src)\n')),
    _p("the journal rewritten on every run", ("idem",), "idem: a second run changes nothing",
       ('        if json.dumps(entry, sort_keys=True) != before or journal.get("app") != app:\n',
        '        if True:\n')),
    _p("the layout makes folders that are there", ("idem",), "idem: a second run changes nothing",
       ("        if run.visdir(p):\n            continue\n        if run.mkdir(p):\n",
        "        if False:\n            continue\n        if run.mkdir(p):\n")),
    _p("the games step skipped once the new folder exists", ("crash",),
       "crash: every file is in the new tree exactly once",
       ("    if has_lg:\n        g_why = games_why(", "    if has_lg and not has_new:\n        g_why = games_why(")),
    _p("a refused payload rename no longer defers the drive", ("inuse",),
       "inuse: an open payload file defers the whole drive",
       ("            return finish()                      # nothing under the new name this start\n"
        "        steps.append(_step(\"payloads\", lp, new, \"moved\"))\n",
        "            pass\n"
        "        steps.append(_step(\"payloads\", lp, new, \"moved\"))\n")),
    _p("an in-use refusal not recognised", ("inuse",), "inuse: an open games file defers the games move",
       ("    return isinstance(e, PermissionError) or getattr(e, \"winerror\", None) in _IN_USE_WINERRORS\n",
        "    return False\n")),
    _p("no compensation (run.undo skipped)", ("comp",), "comp: the first rename is renamed back",
       ("                for b in run.undo(done):\n", "                for b in []:\n")),
    _p("RealFs.rename uses os.replace", ("merge",), "merge: never os.replace or a copy",
       ('        guard_write(dst, None, "move")\n        os.rename(src, dst)\n',
        '        guard_write(dst, None, "move")\n        os.replace(src, dst)\n')),
    _p("the games merge does not enter same-named folders", ("merge",), "merge: free names moved",
       ("                _plan_merge(run, lg, new_games, 2, plan, gleft, listed)\n",
        "                _plan_merge(run, lg, new_games, 0, plan, gleft, listed)\n")),
    _p("folders left empty are not removed", ("merge",), "merge: folders left empty were removed",
       ("                run.rmdir_empty(listed, done)\n", "                pass\n")),
    _p("emptied folders removed shallowest first", ("merge",),
       "merge: a downgrade's empty legacy trees vanish entirely",
       ("        for d in sorted(dirs, key=lambda p: -len(_cmp(p))):\n",
        "        for d in sorted(dirs, key=lambda p: len(_cmp(p))):\n")),
    _p("the reparse precondition removed", ("pre",), "pre: a junction legacy folder is skipped",
       ("    if a & FILE_ATTRIBUTE_REPARSE_POINT:\n        return WHY_REPARSE\n",
        "    if False:\n        return WHY_REPARSE\n")),
    _p("the cloud precondition removed", ("pre",), "pre: a cloud payload folder is skipped",
       ("    if a & CLOUD_ATTRS or _under_onedrive(src):\n        return WHY_CLOUD\n",
        "    if False:\n        return WHY_CLOUD\n")),
    _p("the exe-inside precondition removed", ("pre",), "pre: the app inside the games folder skips it",
       ("        if p and _inside(p, src):\n            return WHY_EXE_INSIDE\n",
        "        if False:\n            return WHY_EXE_INSIDE\n")),
    _p("the same-volume precondition removed", ("pre",), "pre: a games folder on another volume is skipped",
       ("    if ds is not None and dd is not None and ds != dd:\n", "    if False:\n")),
    _p("the games-inside precondition removed", ("pre",), "pre: Games inside the payload folder defers",
       ("    if payload and any(run.exists(", "    if False and any(run.exists(")),
    _p("a drive switched off is migrated anyway", ("pre",), "pre: a drive switched off is not touched",
       ("    if not is_main and drive_use(cfg, key) is False:\n", "    if False:\n")),
    _p("migrate's may_migrate() gate removed", ("gate",), "gate: test mode migrates nothing",
       ("        if not plan_only and not may_migrate():\n", "        if False:\n")),
    _p("plan_only renames for real", ("plan",), "plan: plan_only changes nothing",
       ('        if self.plan:\n            self.ops.append({"op": "rename", "from": src, "to": dst, "result": "would"})\n',
        '        if False:\n            self.ops.append({"op": "rename", "from": src, "to": dst, "result": "would"})\n')),
    _p("network drives kept", ("disc",), "disc: network, disc, RAM disk and SUBST are left out",
       ("_KEPT_TYPES = (DRIVE_FIXED, DRIVE_REMOVABLE)\n", "_KEPT_TYPES = (DRIVE_FIXED, DRIVE_REMOVABLE, DRIVE_REMOTE)\n")),
    _p("a SUBST letter not left out", ("disc",), "disc: network, disc, RAM disk and SUBST are left out",
       ('        elif str(box.get("dos") or "").startswith("\\\\??\\\\"):\n',
        '        elif False:\n')),
    _p("SEM_FAILCRITICALERRORS not asked for", ("disc",),
       "disc: every probe thread asked for SEM_FAILCRITICALERRORS first",
       ("            api.fail_critical_errors()\n            box[\"sem\"] = True\n", "            box[\"sem\"] = True\n")),
    _p("a hung drive gets a new probe thread every time", ("disc",), "disc: a hung drive gets no second probe thread",
       ("        if prev is not None and prev.is_alive():\n", "        if False:\n")),
    _p("a cloud marker folder used", ("disc",), "disc: a cloud marker folder is not used",
       ('        if f["folder"]:\n            box["cloud"] = verdict(f["folder"])\n', "")),
    _p("a payload folder that is the cloud marker itself not checked", ("disc",),
       "disc: a cloud Mutant Shop that is the marker AND the payload folder",
       ("            if f[k] and verdict(f[k]):\n", "            if f[k] and f[k] != f[\"folder\"] and verdict(f[k]):\n")),
    _p("a link onto a disc drive followed", ("disc",), "disc: a junction onto a disc drive is not used",
       ("    if dt not in _KEPT_TYPES:\n        return \"link\"", "    if False:\n        return \"link\"")),
    _p("a legacy Mutant Games beats Mutant Shop\\Games", ("disc",), "disc: the marker folder, first match wins",
       ('    if has_shop and _calm(isdir, sg):\n        out["folder"] = sg\n',
        '    if out["legacy_games"]:\n        out["folder"] = lg\n        out["legacy"] = True\n'
        '    elif has_shop and _calm(isdir, sg):\n        out["folder"] = sg\n')),
    _p("a legacy Mutant Games beats a Mutant Shop holding PS4", ("disc",), "disc: the marker folder, first match wins",
       ('    elif has_shop and any(_calm(isdir, os.path.join(shop, p)) for p in PLAT_DIRS):\n'
        '        out["folder"] = shop\n'
        '    elif out["legacy_games"]:\n        out["folder"] = lg\n        out["legacy"] = True\n',
        '    elif out["legacy_games"]:\n        out["folder"] = lg\n        out["legacy"] = True\n'
        '    elif has_shop and any(_calm(isdir, os.path.join(shop, p)) for p in PLAT_DIRS):\n'
        '        out["folder"] = shop\n')),
    _p("a junction onto a network drive followed", ("disc",), "disc: a junction onto a network drive is not used",
       ("    if dt == DRIVE_REMOTE:\n        return \"network\"\n", "    if False:\n        return \"network\"\n")),
    _p("DriveCache re-probes on every tick", ("cache",), "cache: an unchanged bitmask within 60 s is not re-probed",
       ("            due = (force or self._probed_at is None", "            due = (True or self._probed_at is None")),
    _p("equal and nested roots not folded", ("roots",), "roots: equal and nested roots are walked once",
       ("    return _dedupe_roots(cands)\n\n\ndef active_library_paths", "    return cands\n\n\ndef active_library_paths")),
    _p("the main drive's legacy games folder not a root", ("roots",), "roots: the order",
       ("    if not sandbox and _calm(f.isdir, lg):\n", "    if False and _calm(f.isdir, lg):\n")),
    _p("removable drives before fixed ones", ("roots",), "roots: the order",
       ('    return sorted(drives or (), key=lambda d: (0 if d.get("type") == "fixed" else 1,',
        '    return sorted(drives or (), key=lambda d: (1 if d.get("type") == "fixed" else 0,')),
    _p("a share not taken for a network path", ("roots",), "roots: a configured network path stays a root",
       ("    if s.startswith(\"\\\\\\\\\"):\n        return True\n", "    if s.startswith(\"\\\\\\\\\"):\n        return False\n")),
    _p("test mode adds discovered drives and the legacy folder", ("roots",),
       "roots: test mode adds no drive and no legacy folder",
       ("    sandbox = test_mode() and not may_migrate()\n    md = main_drive(cfg, fs)\n",
        "    sandbox = False\n    md = main_drive(cfg, fs)\n")),
    _p("the drive choice not read by serial", ("roots",),
       "roots: a drive switched off stays off under another letter",
       ("        if _norm_serial(k) == want and isinstance(v, dict)", "        if False and isinstance(v, dict)")),
    _p("a legacy games folder linked onto a share listed cloud", ("roots",),
       "roots: the main drive's legacy games folder that links onto a share stays an active root",
       ('state="cloud" if v == "cloud" else "ok", network=on_net',
        'state="cloud" if v in ("cloud", "network") else "ok", network=on_net')),
    _p("a custom path linked onto a share not flagged network", ("roots",),
       "roots: a custom path that links onto a share is flagged network",
       ('        if v == "network":\n            network = True', '        if False:\n            network = True')),
    _p("a root inside a Mutant Shop root's pruned Games counted as walked", ("roots",),
       "roots: a root inside the pruned Games of a Mutant Shop root",
       ('        if rest and rest.split("\\\\", 1)[0] in _RESERVED_LOWER:\n            return False\n', "")),
    _p("payload_roots turns a cloud marker that is the payload folder back on", ("roots",),
       "roots: payload_roots: a cloud Mutant Shop that is also the marker",
       ('            if st == "cloud" and not real_paths_equal(path, d.get("folder") or ""):\n',
        '            if st == "cloud":\n')),
    _p("drives_view ignores a legacy payload folder", ("roots",),
       "roots: drives_view: a drive holding only a legacy payload folder is in use",
       ('        there = any(d.get(k) for k in ("folder", "payload_folder", "legacy_games", "legacy_payloads"))\n',
        '        there = bool(d.get("folder") or d.get("payload_folder"))\n')),
    _p("drives_view lets the main drive be switched off", ("roots",),
       "roots: drives_view: the main drive is always used",
       ('        v["use"] = True if v["main"] else (u if u is not None else there)\n',
        '        v["use"] = u if u is not None else there\n')),
    _p("library_roots leaves the calling thread's error mode alone", ("roots",),
       "roots: library_roots asks SEM_FAILCRITICALERRORS",
       ("    _quiet_errors(api)\n    sandbox = test_mode() and not may_migrate()\n    md",
        "    sandbox = test_mode() and not may_migrate()\n    md")),
    _p("base_key without the drive namespace", ("keys",), "keys: unplugging a drive changes no remaining key's target",
       ("    return drive_key(serial, name) if serial else quote(name)\n", "    return quote(name)\n")),
    _p("register_key keeps a taken key", ("keys",), "keys: main-drive keys are 3.99.5's",
       ("    while key in reg and reg[key] != abspath:\n        key, i = _numbered_key(base, i, drive_key), i + 1\n"
        "    reg[key] = abspath\n    return key\n",
        "    reg[key] = abspath\n    return key\n")),
    _p("register_key numbers a main-drive key by its text", ("keys",), "keys: main-drive keys are 3.99.5's",
       ("        key, i = _numbered_key(base, i, drive_key), i + 1\n",
        "        key, i = _numbered_key(base, i), i + 1\n")),
    _p("a drive key numbered after its extension", ("keys",), "keys: a collision on another drive is numbered",
       ("        if stem and ext:\n            return \"%s%s.%d%s\" % (head, stem, i, ext)\n",
        "        if False:\n            return \"%s%s.%d%s\" % (head, stem, i, ext)\n")),
    _p("item_identity without the size", ("ident",), "ident: different version or size -> different items",
       ('        ident = ("pkg", tid, it.get("kind"), cid, it.get("version"), size)\n',
        '        ident = ("pkg", tid, it.get("kind"), cid, it.get("version"), None)\n')),
    _p("a package with no content id not named", ("ident",),
       "ident: two packages with a title id but no content id are told apart",
       ("        if not cid:\n            ident, named = ident + (name,), True\n",
        "        if False:\n            ident, named = ident + (name,), True\n")),
    _p("walk_root without the visited set", ("walk",), "walk: a junction loop is walked once",
       ("        if ident is None or ident in visited:\n", "        if ident is None:\n")),
    _p("walk_root does not prune RESERVED_TOP", ("walk",),
       "walk: a Mutant Shop root never walks Games, Payloads, Homebrews or Game Mods",
       ("        dirs[:] = [d for d in dirs if d.lower() not in _RESERVED_LOWER]\n", "        pass\n")),
    _p("walk_root follows a link onto a network drive", ("walk",),
       "walk: a link onto a network drive is pruned and listed",
       ("            if v:\n                if isinstance(skipped, list):\n",
        "            if False:\n                if isinstance(skipped, list):\n")),
    _p("walk_root follows a link onto a disc drive", ("walk",), "walk: a link onto a disc drive is pruned and listed",
       ("    if dt not in _KEPT_TYPES:\n        return \"link\"", "    if False:\n        return \"link\"")),
    _p("walk_root leaves the walking thread's error mode alone", ("walk",),
       "walk: the walking thread asks SEM_FAILCRITICALERRORS",
       ("        return\n    _quiet_errors(api)\n    top = os.path.normpath(t)\n",
        "        return\n    top = os.path.normpath(t)\n")),
    _p("walk_root asks for SEM_FAILCRITICALERRORS only after its first read (the stat of the root)", ("walk",),
       "walk: the walking thread asks SEM_FAILCRITICALERRORS",
       ("        return\n    _quiet_errors(api)\n    top = os.path.normpath(t)\n",
        "        return\n    top = os.path.normpath(t)\n"),
       ("    ident = _dir_identity(api, top)\n    if ident is not None:\n        visited.add(ident)\n",
        "    ident = _dir_identity(api, top)\n    _quiet_errors(api)\n    if ident is not None:\n"
        "        visited.add(ident)\n")),
    _p("a link onto a RAM disk, a letter with no volume or an unknown drive followed (only a disc refused)",
       ("disc",), "disc: a junction onto a RAM disk, a letter with no volume or a drive of unknown type",
       ("    if dt not in _KEPT_TYPES:\n        return \"link\"", "    if dt == DRIVE_CDROM:\n        return \"link\"")),
    _p("walk_root follows a link onto a RAM disk, a letter with no volume or an unknown drive", ("walk",),
       "walk: a link onto a RAM disk, a letter with no volume or a drive of unknown type",
       ("    if dt not in _KEPT_TYPES:\n        return \"link\"", "    if dt == DRIVE_CDROM:\n        return \"link\"")),
    _p("the hash prefix without its separator", ("hash",), "hash: a sibling folder is not moved",
       ('        if k.startswith(old_k.rstrip("\\\\/") + os.sep):\n', '        if k.startswith(old_k.rstrip("\\\\/")):\n')),
    _p("real_paths_equal compares the raw strings", ("eq",), "eq: the same path in another spelling is equal",
       ("    return _cmp(ka) == _cmp(kb)\n", "    return ka == kb\n")),
    _p("downgrade_safe_config does not replace the moved games folder", ("down",),
       "down: local_paths names the moved games folder",
       ("            if _cfg_key(p) == _cfg_key(old):\n                q, swapped = to, True\n",
        "            if False:\n                q, swapped = to, True\n")),
    _p("downgrade_safe_config leaves payloads.root absent", ("down",), "down: payloads.root is the main root",
       ("        want = main_root_path\n", "        want = \"\"\n")),
    _p("a payloads.root on another drive does not follow its folder", ("down",),
       "down: a payloads.root on another drive follows its folder",
       ('            if _cfg_key(cur) == _cfg_key(s["from"]):\n', "            if False:\n")),
    _p("downgrade_safe_config neither replaces the moved games folder nor adds Games", ("down",),
       "down: 3.99.5's own Library.scan",
       ("            if _cfg_key(p) == _cfg_key(old):\n                q, swapped = to, True\n",
        "            if False:\n                q, swapped = to, True\n"),
       ("    if ok_main and main_root_path:\n        mg = os.path.join(main_root_path, GAMES_DIR)\n",
        "    if False:\n        mg = os.path.join(main_root_path, GAMES_DIR)\n")),
    _p("downgrade_safe_config ignores a main drive skipped for good", ("down",),
       "down: a main drive whose legacy folders are skipped for good",
       ('main_entry.get("state") in ("done", "partial", "fresh", "skipped")',
        'main_entry.get("state") in ("done", "partial", "fresh")')),
    _p("downgrade_safe_config leaves payloads.root absent (3.99.5 reads its old folder)", ("down",),
       "down: 3.99.5's source_root",
       ("        want = main_root_path\n", "        want = \"\"\n")),
    _p("the exit clean-up removes the folder without asking whether it is its own", ("exit",),
       "exit: the clean-up never empties the folder a link left under that name points at",
       ("    if not _own_test_folder(path, pid):\n        return\n", "")),
    _p("the exit clean-up of the test's own root not registered", ("exit",),
       "exit: a test's own <temp>\\pms-test-<pid>\\Mutant Shop is removed",
       ("        atexit.register(_drop_test_main, d, os.getpid())", "        pass")),
    _p("RealFs.mkdir without guard_write", ("guard",), "guard: RealFs.mkdir asks guard_write itself",
       ('        guard_write(p, None, "create")\n        os.mkdir(p)\n', "        os.mkdir(p)\n")),
    _p("RealFs.rename without guard_write on its source", ("guard",), "guard: RealFs.rename (its source)",
       ('        guard_write(src, None, "move")\n', "")),
    _p("RealFs.rename without guard_write on its destination", ("guard",), "guard: RealFs.rename (its destination)",
       ('        guard_write(dst, None, "move")\n        os.rename(src, dst)\n', "        os.rename(src, dst)\n")),
    _p("RealFs.rmdir without guard_write", ("guard",), "guard: RealFs.rmdir asks guard_write itself",
       ('        guard_write(p, None, "remove")\n        os.rmdir(p)\n', "        os.rmdir(p)\n")),
    _p("RealFs.write_text_atomic without guard_write", ("guard",), "guard: RealFs.write_text_atomic",
       ('        guard_write(p, None, "write")\n        d = os.path.dirname(os.path.abspath(p)) or "."\n',
        '        d = os.path.dirname(os.path.abspath(p)) or "."\n')),
    _p("walk_root enters a Mutant Shop's payload side below its root", ("walk",),
       "walk: below its root a Mutant Shop folder's Payloads, Homebrews and Game Mods are not walked",
       ("    elif depth > 0 and is_shop_folder(top):\n        dirs[:] = [d for d in dirs if d.lower() not in "
        "_PAYLOAD_SIDE_LOWER]\n", "")),
    _p("walk_root enters a 3.99.5 payload folder below its root", ("walk",),
       "walk: below its root a Mutant Shop folder's Payloads, Homebrews and Game Mods are not walked",
       ("    dirs[:] = [d for d in dirs if d.lower() != _LEGACY_PAYLOADS_LOWER]\n", "")),
    _p("copy_dest makes the new folder while the move waits", ("tree",),
       "tree: while the move waits a copy lands in 3.99.5's games folder",
       ("    waiting = _games_while_move_waits(cfg, fs)\n", '    waiting = ""\n')),
    _p("a folder the app made is not noted in the drive cache", ("cache",),
       "cache: a folder the app made is noted in its drive's record at once",
       ('                    d["folder"], d["legacy"] = folder, False\n', "                    pass\n")),
]


def perturb_all(only=None):
    global ACTIVE
    todo = [p for p in PERTURBATIONS if not only or only.lower() in p["name"].lower()]
    report = []
    for p in todo:
        print("\n==== PERTURB: %s" % p["name"])
        del RESULTS[:]
        ACTIVE = list(p["patches"])
        miss = ""
        try:
            run_sections(p["sections"])
        except PerturbMiss as e:
            miss = str(e)
        finally:
            ACTIVE = []
        red = [n for n, ok, _d in RESULTS if not ok]
        hit = [n for n in red if n.startswith(p["expect"])]
        verdict = ("MISS " + miss) if miss else ("RED" if hit else "NOT RED")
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
    if "--perturb" in argv:
        rest = [a for a in argv if not a.startswith("--")]
        return perturb_all(rest[0] if rest else None)
    names = [a for a in argv if a in dict(SECTIONS)] or [n for n, _f in SECTIONS]
    run_sections(names)
    bad = [n for n, ok, _d in RESULTS if not ok]
    print("\n%d checks, %d failed" % (len(RESULTS), len(bad)))
    for n in bad:
        print("  FAILED: " + n)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
