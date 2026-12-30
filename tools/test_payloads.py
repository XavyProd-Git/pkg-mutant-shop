# -*- coding: utf-8 -*-
"""The Payloads & Homebrews catalogue and its rules, on a PC, with no console needed.

Every check here was written because getting it wrong has a specific, nameable consequence - and
each one was perturbed and watched to fail before it was believed.
"""
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# NEVER THE OWNER'S CONFIG. server.py reads PMS_CONFIG once, when it is first imported, and the
# update-lane checks below hand its handler a cfg they built themselves - the shape that once
# replaced the owner's companion/config.json through device_identity(). main() proves it did not move.
# ...and in test mode (CONTRACT C0.2): no folder of this PC is ever an answer, nor a place to write.
os.environ["PMS_TEST_MODE"] = "1"
_CFG_DIR = tempfile.mkdtemp(prefix="pms-payloads-cfg-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
REAL_CFG = os.path.join(ROOT, "companion", "config.json")
sys.path.insert(0, os.path.join(ROOT, "companion"))
import payloads as P                                             # noqa: E402

CAT = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")
CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")

fails = []
n = 0


def _cfg_stamp(path):
    """(sha256, mtime) of a file, None when it is not there."""
    try:
        with io.open(path, "rb") as f:
            return (hashlib.sha256(f.read()).hexdigest(), os.stat(path).st_mtime_ns)
    except OSError:
        return None


_REAL_BEFORE = _cfg_stamp(REAL_CFG)


# THE HEADER EVERY ELF MADE HERE BEGINS WITH: a 64-bit x86-64 program with no segments, whole at any length.
# Every payload lane asks for that much before it lists, downloads or sends a file (payloads.elf_fault).
ELF_HEAD = b"\x7fELF\x02\x01\x01" + b"\x00" * 9 + b"\x03\x00\x3e\x00" + b"\x00" * 44


def ok(cond, what, detail=""):
    global n
    n += 1
    if not cond:
        fails.append("%s%s" % (what, (" - " + detail) if detail else ""))


# =================================================================================================
# 4.0.0 (CONTRACT C0.2 payloads half, C7 default_source_root, D2 PC half, D1/D2 case rows)
# =================================================================================================
# Run by main() on the real module, and by `--perturb-w0` on in-memory copies of
# companion/payloads.py with one line broken each: every perturbation must turn its named check red
# and asserts that its own replacement matched exactly once (nothing on disk is ever changed).
# The children run from a temporary folder (never one named `tools`) and write only there.
#
# PERTURBED: a stem taken out of PMS_SELF_REPLACING -> "the payloads that take their own running copy's place are one list in the companion and on the console"
# PERTURBED: ignored() lists a retired project's file -> "retired: kstuff-lite's file is no row under any name or folder"
# PERTURBED: a retired project's entry taken from the folder again (_settle_folder and apply_curated without `retired`) -> "retired: a file nobody can name is the user's own"; retired_entry asks the marker alone -> "retired: ...and one no marker names is hidden by its sha256"
# PERTURBED: slot_guard passes an item with no project -> "retired: a kstuff nobody can name is asked about before it goes into the shared slot"
# PERTURBED: loaded_other without con.other_runs, without the console's record, without this item's own -> "once per boot: whose copy is loaded"
# PERTURBED: item_stem off the file's own name (without file_as) -> "once per boot: a kstuff or a HEN is one whatever its file is called"
# PERTURBED: takes_over says no, or both ways -> "retired: the successor takes the place of that project's copy alone" + "retired: slot_guard lets Kstuff-NG over kstuff-lite's copy" + the d2-ret- rows
# PERTURBED: loaded_once asks the process list alone -> "once per boot: a kstuff or a HEN is there when its process is"
# PERTURBED: DEFAULT_SRC back to the literal "C:" path -> test mode: DEFAULT_SRC is computed from the system drive
# PERTURBED: source_root's test-mode branch removed -> source_root({}) is this test's own root / test mode: the layout lands in the test's own root, never the fake legacy tree
#   REWRITTEN 4.0.0 (C7): source_root is pcfolders.payload_root; re-perturbed both ways -
# PERTURBED: source_root returns DEFAULT_SRC instead of pcfolders.payload_root -> test mode: the layout lands in the test's own root, never the fake legacy tree
# PERTURBED: pcfolders.payload_root's test-mode branch removed (child only) -> test mode: the layout lands in the test's own root, never the fake legacy tree
# PERTURBED: the test root's clean-up at exit not registered -> test mode: the test's own root is gone when the process ends
#   REWRITTEN 4.0.0 (C7): the clean-up is pcfolders._test_main_root's now (perturbed there, child only)
# PERTURBED: default_source_root asks pcfolders.system_drive() -> test mode: default_source_root is never redirected by test mode
# PERTURBED: default_source_root ignores the merged folder -> default_source_root: the merged folder wins once it holds Payloads
# PERTURBED: ensure_tree's guard_write removed -> guard: ensure_tree refuses under a real folder / level 1: ensure_tree is refused before anything is made
# PERTURBED: ensure_tree drops cfg (guard asks the server's config) -> guard: a config naming the real folder on purpose still gets its tree
# PERTURBED: live_catalog creates without its cfg -> guard: live_catalog makes a root its config names on purpose
# PERTURBED: seed_bundled's guard_write removed -> guard: seed_bundled copies nothing into a real folder
# PERTURBED: download_asset's guard_write removed -> guard: download_asset fetches nothing for a real folder
# PERTURBED: unpack_zip's guard_write removed -> guard: unpack_zip opens nothing in a real folder
# PERTURBED: write_release_note's guard_write removed -> guard: the release note is not written into a real folder
# PERTURBED: note_helpers' guard_write removed -> guard: the helpers note is not written into a real folder
# PERTURBED: _pldmgr_sidecar's guard_write removed -> guard: Payload Manager's sidecar asks first
# PERTURBED: other_project_of ignores the primary copy -> D2 con d2-lite-ng-slot-not-running: other_project (and d2-ps4-synthetic-family)
# PERTURBED: what runs is the slot's reason again -> D2 con d2-lite-no-slot-ng-runs: version
# PERTURBED: the unproven branch removed -> D2 con d2-unnamed-copy: other_project with its family
# PERTURBED: the family gate always open -> D2 con ...: a stem the catalogue gives one project is never another's
# PERTURBED: console_facts does not hand fam on -> D2 con d2-unnamed-copy: other_project with its family
# PERTURBED: a row without `from` read as "" -> D2 con d2-old-console-no-from: other_project with its family
# PERTURBED: the con block keeps the other project's version -> D2 con d2-lite-ng-slot-by-sha: version_from
# PERTURBED: console_have's other-project branch removed -> D2 console_have d2-lite-ng-slot-by-sha
# PERTURBED: the title falls back to the whole repo -> D2 con d2-ng-lite-slot: other_project
# PERTURBED: family_of keys projects by entry, not by repo -> D2 family_of: one repo in two entries is one project
# PERTURBED: family_of counts a placed file -> D2 family_of: a placed file never counts
# PERTURBED: project_of's marker step removed -> D2 project_of: an unknown sha with NG's marker is NG
# PERTURBED: project_of takes any marker, not exactly one -> D2 project_of: both markers prove neither
# PERTURBED: slot_guard's known-table fallback removed -> D2 slot_guard: a 3.99.5 console's slot copy the PC knows by sha
# PERTURBED: slot_guard never says unproven -> D2 slot_guard: a slot copy nobody can name is unproven
# PERTURBED: slot_guard compares nothing -> D2 slot_guard: Kstuff-NG in the slot refuses kstuff-lite
# The same in-memory way:
# PERTURBED: console_apply never sends replace_other -> O2 console_apply: replace_other=1 goes as the marked POST's parameter
# PERTURBED: console_apply always sends replace_other -> O2 console_apply: a press without the flag sends none
# PERTURBED: replace_other_flag reads "01"/1.0 as 1 (_int) -> O2 replace_other_flag: only the value 1 is the second press
# PERTURBED: console_apply posts=False (a GET) -> O2: replace_other is never on a GET or an unmarked request
# PERTURBED: deploy_payload does not hand replace_other to console_apply -> O2 deploy_payload: the second press reaches the console's apply
# PERTURBED: deploy_payload drops the 409's `other` -> O2 deploy_payload: the console's 409 keeps whose copy, its sentence and a slot message
# PERTURBED: deploy_payload drops the 409's `detail` -> O2 deploy_payload: the console's 409 keeps whose copy, its sentence and a slot message
# PERTURBED: deploy_payload reads slot-* as "The console did not take it." -> O2 deploy_payload: ...named by its catalogue title, and an unproven slot said as one
# PERTURBED: deploy_payload skips its own pre-check (g = None) -> O2 deploy_payload: with its family, nothing is written over another project's copy
# PERTURBED: slot_refusal ignores replace_other -> O2 slot_refusal: the second press is the answer
# PERTURBED: slot_refusal refuses these very bytes -> O2 slot_refusal: these very bytes in the slot are no reason to refuse
# PERTURBED: project_refusal's PS4 sentence names GoldHEN -> words: payloads.py's own sentences pass message_report's house style
# PERTURBED: refused_sentence shows /data/pkg-mutant-shop -> words: ...and show no path, no code and no placeholder
# PERTURBED: curated_serves' docstring calls kstuff universal again -> curated_serves: the docstring says what curated.json says of kstuff
# PERTURBED: seed_bundled's comment says "the owner's folder" again -> voice: payloads.py adds no 'the owner' (R6)
#
# The checks main() itself rewrote for 4.0.0 were perturbed by monkeypatching in a child process
# (nothing on disk changed), each turning its check red:
# PERTURBED: sync_payload_bins.family_rows returns no rows -> payloads.family_of names the PS5's PAYLOAD_PROJECTS rows exactly
# PERTURBED: sync_payload_bins.known_rows writes from "" -> ...and every PS5 row's `from` is the project known-versions.json records
# PERTURBED: the header's PAYLOAD_KNOWN rows lose their `from` column -> ...each PAYLOAD_KNOWN row is {stem, sha256, version, from}
# 4.0.2, each run on a COPY of the tree:
# PERTURBED: payload_bundle.h's 13.60 kstuff row made for 1.00-13.50 -> 4.0.2: a PS5 on firmware 13.60 reads exactly 4.0.1's PAYLOAD_VERSIONS
# PERTURBED: sync_payload_bins.known_fw_rows writes nothing -> 4.0.2: PAYLOAD_KNOWN_FW gives each Kstuff-NG v1.06 build its own firmware
# PERTURBED: Playden's row (FAKE77031) without app_root in the catalogue -> the catalogue row of FAKE77031 carries app_root
# PERTURBED: the install branch names no folder for an app_root app (server.py) -> an app_root app goes into its own folder, whatever the press named
# PERTURBED: an app_root app the console has elsewhere is "already installed" (server.py) -> ...one the console already has elsewhere is no 'already installed'
# PERTURBED: title_keep_only without its running guard (server.c) -> ...and a running game is refused, as the delete already does
# PERTURBED: the dedupe route clears by an update's narrower rule (server.c) -> the route leaves what goes to the one function that decides it
# PERTURBED: title_keep_only counts the copies once, before its loop (server.c) -> it re-counts before every removal and stops at one, never at zero
# PERTURBED: Y2JB's placed row read as an elf -> a release-proven version is recorded by sha256 - y2jb-autoloader
# PERTURBED: Y2JB's sha recorded under another version -> ...a placed file's sha record agrees with its release note
# PERTURBED: default_source_root() an empty folder -> curated entry is reached, by the scan or by the offer list
# PERTURBED: send_ps4 never posts -> ...while it is still sent (the "writes no file at all" beside it stays green: it was vacuous)
# PERTURBED: server.c stages from `to_part` / passes 0 for outsz, server_ps4.c publishes `part` -> the PS5 stages it after the file is in place / the PS4 publishes it into GoldHEN's folder the same way / the Run lane and the download lane share one copy routine
# PERTURBED: console_facts drops `pending` for shadowmountplus/ftpsrv -> PC lane, case pending-is-release-restart: the row carries the pending copy that IS the release (expect_pending_release)
# PERTURBED: _facts_payload takes a repository copy nobody names the project of for this payload's -> PC lane, api:2 console, case repo-copy-of-a-namesake-runs -> nowhere
_W0_CHILD = r'''
import io, json, os, sys, types, uuid
REPO, MODE = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(REPO, "companion"))
old, new = os.environ.pop("PMS_W0_OLD", None), os.environ.pop("PMS_W0_NEW", None)
# 4.0.0 (C7): a perturbation may name pcfolders.py (source_root IS pcfolders.payload_root, C7).
target = os.environ.pop("PMS_W0_FILE", "") or "payloads"
def _load(name, broken):
    path = os.path.join(REPO, "companion", name + ".py")
    src = io.open(path, encoding="utf-8").read()
    if broken and old is not None:
        if src.count(old) != 1:
            print(json.dumps({"perturb_miss": src.count(old)}))
            sys.exit(3)
        src = src.replace(old, new)
    M = types.ModuleType(name)
    M.__file__ = path
    sys.modules[name] = M
    exec(compile(src, path, "exec"), M.__dict__)
    return M
if target == "pcfolders":
    _load("pcfolders", True)
P = _load("payloads", target == "payloads")
import pcfolders as PF
out = {"pid": os.getpid(), "test_mode": PF.test_mode(), "hook": PF._STATE.get("hook") is not None,
       "default_src": P.DEFAULT_SRC, "source_root": P.source_root({}),
       "payload_root": PF.payload_root({}),
       "legacy_here": os.path.isdir(P.DEFAULT_SRC),
       "merged_holds": any(os.path.isdir(os.path.join(PF.main_root({}), t))
                           for t in ("Payloads", "Homebrews")),
       "default_source_root": P.default_source_root(), "system_drive": PF.system_drive()}
if MODE == "level1":
    made = []
    _real = os.makedirs
    def _rec(p, *a, **k):
        made.append(str(p))
        raise OSError("recorded - never created")
    os.makedirs = _rec
    probe = os.path.join(P._system_drive_root(), PF.MAIN_NAME, "__pms_probe_%s__" % uuid.uuid4().hex)
    try:
        r = P.ensure_tree(probe, P.SOURCE_LAYOUT)
    finally:
        os.makedirs = _real
    out.update(probe=probe, refused=bool(r.get("refused")), ok=bool(r.get("ok")), made=made)
elif MODE == "testmode":
    out["ensure"] = P.ensure_source_tree({})
print(json.dumps(out))
'''


def _w0_listing(root):
    """Every entry under `root` with its size and mtime - what 'nothing changed' is compared on."""
    rows = []
    for dp, dn, fn in os.walk(root):
        for nm in sorted(dn) + sorted(fn):
            p = os.path.join(dp, nm)
            try:
                st = os.stat(p)
                rows.append((os.path.relpath(p, root), st.st_size, st.st_mtime_ns))
            except OSError:
                rows.append((os.path.relpath(p, root), -1, -1))
    return sorted(rows)


def _w0_child(mode, env_extra, perturb=None):
    """Run the child from a fresh temporary folder (not one named `tools`). Returns its JSON."""
    import subprocess
    wd = tempfile.mkdtemp(prefix="pms-w0child-")
    try:
        script = os.path.join(wd, "w0_child.py")
        with io.open(script, "w", encoding="utf-8") as f:
            f.write(_W0_CHILD)
        env = dict((k, v) for k, v in os.environ.items() if not k.startswith("PMS_"))
        env.update(env_extra or {})
        if perturb:
            env["PMS_W0_OLD"], env["PMS_W0_NEW"] = perturb[0], perturb[1]
            if len(perturb) > 2:
                env["PMS_W0_FILE"] = perturb[2]
        r = subprocess.run([sys.executable, "-B", script, ROOT, mode], cwd=wd, env=env,
                           capture_output=True, text=True, encoding="utf-8", timeout=120)
        try:
            doc = json.loads((r.stdout or "").strip().splitlines()[-1])
        except Exception:
            doc = {"error": (r.stderr or r.stdout or "")[-400:], "rc": r.returncode}
        doc["rc"] = r.returncode
        return doc
    finally:
        shutil.rmtree(wd, ignore_errors=True)


def _w0_isolation(PM, perturb=None):
    """CONTRACT C0.2 (payloads half) and C7's default_source_root."""
    import pcfolders as PF
    tmp = tempfile.mkdtemp(prefix="pms-w0-")
    try:
        # ---- where the code looks, computed
        ok(PM.DEFAULT_SRC == os.path.join(PF.system_drive(), PF.LEGACY_PAYLOADS),
           "DEFAULT_SRC is the system drive's legacy folder, computed",
           "%r / %r" % (PM.DEFAULT_SRC, PF.system_drive()))
        _tr = os.path.join(PF._test_dir(), PF.MAIN_NAME)
        ok(PF.test_mode() and PM.source_root({}) == _tr and PM.source_root({}) != PM.DEFAULT_SRC,
           "source_root({}) is this test's own root, never DEFAULT_SRC", PM.source_root({}))
        _named = os.path.join(tmp, "named")
        ok(PM.source_root({"payloads": {"root": _named + os.sep}}) == os.path.normpath(_named),
           "source_root: a root the config names is that root")

        # ---- default_source_root: the resolver order, on a fake drive, and nothing made
        drv = os.path.join(tmp, "drv") + os.sep
        os.makedirs(drv)
        _sd, _env = PM._system_drive_root, os.environ.pop("PMS_PAYLOAD_SRC", None)
        PM._system_drive_root = lambda: drv
        try:
            merged = os.path.join(drv, PF.MAIN_NAME)
            legacy = os.path.join(drv, PF.LEGACY_PAYLOADS)
            a = PM.default_source_root()
            os.makedirs(os.path.join(legacy, "Payloads"))
            b = PM.default_source_root()
            os.makedirs(os.path.join(merged, "Games"))
            c = PM.default_source_root()
            os.makedirs(os.path.join(merged, "Homebrews"))
            d = PM.default_source_root()
            before = _w0_listing(drv)
            os.environ["PMS_PAYLOAD_SRC"] = os.path.join(tmp, "elsewhere")
            e = PM.default_source_root()
            ok(a == merged, "default_source_root: neither folder there -> the merged one", a)
            ok(b == legacy, "default_source_root: only the legacy folder -> it", b)
            ok(c == legacy, "default_source_root: a merged folder holding no Payloads or Homebrews "
                            "is not the payload folder yet", c)
            ok(d == merged, "default_source_root: the merged folder wins once it holds Payloads", d)
            ok(e == os.path.normpath(os.path.join(tmp, "elsewhere")),
               "default_source_root: PMS_PAYLOAD_SRC first", e)
            ok(_w0_listing(drv) == before and not os.path.exists(os.path.join(tmp, "elsewhere")),
               "default_source_root creates nothing")
        finally:
            PM._system_drive_root = _sd
            os.environ.pop("PMS_PAYLOAD_SRC", None)
            if _env is not None:
                os.environ["PMS_PAYLOAD_SRC"] = _env

        # ---- every C0.2 writer asks pcfolders.guard_write first. Two temporary folders are made
        # "real" for guard_write alone (pcfolders.real_root_of patched); the audit hook keeps its own
        # copy, so a writer that forgets to ask is not stopped by it here and the check sees the
        # write. Nothing outside the temporary folder is ever named.
        fakes = [os.path.join(tmp, "REALA"), os.path.join(tmp, "REALB")]
        os.makedirs(fakes[0])
        _rro = PF.real_root_of

        def _fake_rro(path):
            t = PF._as_text(path)
            if t:
                if "/data/pldmgr/" in t.replace("\\", "/"):
                    return fakes[0]
                k = os.path.normcase(os.path.abspath(t))
                for fr in fakes:
                    fk = os.path.normcase(fr)
                    if k == fk or k.startswith(fk + os.sep):
                        return fr
            return _rro(path)

        free = os.path.join(tmp, "free")
        PF.real_root_of = _fake_rro
        try:
            _guard_writers(PM, fakes, free)
        finally:
            PF.real_root_of = _rro
        # ...and the sidecar's positive control, with the real real_root_of: it is written.
        _sb = _W0Bridge()
        PM._pldmgr_sidecar(_sb, "/data/pldmgr/payloads/x/x.elf", {"version": "1"}, lambda m: None)
        ok([p for p, _s in _sb.wrote] == ["/data/pldmgr/payloads/x/x.elf.json"],
           "guard: ...and a console path is never a real folder, so the app writes it", repr(_sb.wrote))

        # ---- a level-1 child (a run from source: no test mode, a temporary folder that is not
        # `tools`): the hook is in place, source_root is the real folder (read only), and a tree
        # under the real folder is refused before os.makedirs is reached (it is a recorder there).
        l1 = _w0_child("level1", {}, perturb)
        ok(l1.get("rc") == 0 and l1.get("test_mode") is False and l1.get("hook") is True,
           "level 1: a run from source is not in test mode and has the guard's hook", repr(l1)[:300])
        # REWRITTEN 4.0.0 (CONTRACT C7): source_root IS pcfolders.payload_root - the 3.99.5 folder
        # (DEFAULT_SRC) only while it is there and the merged one holds no Payloads/Homebrews, else
        # the merged Mutant Shop folder - so a fresh PC with neither folder is right too.
        _l1_want = l1.get("default_src") if (l1.get("legacy_here") and not l1.get("merged_holds")) \
            else l1.get("payload_root")
        ok(l1.get("source_root") == l1.get("payload_root") and l1.get("source_root") == _l1_want
           and l1.get("source_root") and not os.path.normcase(str(l1.get("source_root"))).startswith(
               os.path.normcase(tempfile.gettempdir())),
           "level 1: source_root({}) reads the real folder", repr(l1)[:300])
        ok(l1.get("refused") is True and not l1.get("made"),
           "level 1: ensure_tree is refused before anything is made", repr(l1)[:300])

        # ---- a test-mode child on a fake system drive holding a fake legacy tree
        fakec = os.path.join(tmp, "fakeC")
        _leg = os.path.join(fakec, PF.LEGACY_PAYLOADS, "Payloads", "PS5", "x")
        os.makedirs(_leg)
        with io.open(os.path.join(_leg, "y.elf"), "wb") as f:
            f.write(b"\x7fELF")
        before = _w0_listing(fakec)
        tm = _w0_child("testmode", {"PMS_TEST_MODE": "1", "PMS_SYSTEM_DRIVE": fakec,
                                    "PMS_CONFIG": os.path.join(tmp, "cfg", "config.json")}, perturb)
        fk = os.path.normcase(fakec)
        ok(tm.get("rc") == 0 and os.path.normcase(str(tm.get("default_src"))).startswith(fk + os.sep),
           "test mode: DEFAULT_SRC is computed from the system drive", repr(tm)[:300])
        ok(not os.path.normcase(str(tm.get("default_source_root"))).startswith(fk + os.sep)
           and tm.get("default_source_root"),
           "test mode: default_source_root is never redirected by test mode",
           repr(tm.get("default_source_root")))
        _troot = os.path.join(tempfile.gettempdir(), "pms-test-%s" % tm.get("pid"), PF.MAIN_NAME)
        ok(tm.get("source_root") == _troot and (tm.get("ensure") or {}).get("root") == _troot,
           "test mode: the layout lands in the test's own root, never the fake legacy tree",
           repr((tm.get("source_root"), (tm.get("ensure") or {}).get("root"))))
        ok(_w0_listing(fakec) == before,
           "test mode: the fake drive is exactly as it was - nothing made, renamed or removed")
        ok(not os.path.exists(_troot) and not os.path.exists(os.path.dirname(_troot)),
           "test mode: the test's own root is gone when the process ends", _troot)
        shutil.rmtree(os.path.dirname(_troot), ignore_errors=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class _W0Bridge(object):
    """A console that records what it is asked to write; it holds nothing."""

    def __init__(self):
        self.wrote = []
        self.ip = "10.255.0.9"

    def fs_write(self, path, data, size=None, timeout=None):
        self.wrote.append((path, size))
        return True

    def fs_list(self, path, timeout=None):
        return []


def _guard_writers(PM, fakes, free):
    """The writers of C0.2, each refused under a (fake) real folder and each working beside it."""
    import zipfile
    real, real2 = fakes
    lay = PM.SOURCE_LAYOUT
    # ensure_tree
    r = PM.ensure_tree(os.path.join(real, "a"), lay)
    ok(r.get("refused") is True and not r.get("ok") and not r.get("created")
       and not os.path.exists(os.path.join(real, "a")),
       "guard: ensure_tree refuses under a real folder", repr(r)[:200])
    r = PM.ensure_tree(os.path.join(free, "a"), lay)
    ok(r.get("ok") and len(r.get("created") or []) == 1 + len(lay),
       "guard: ...and makes the tree anywhere else", repr(r)[:200])
    r = PM.ensure_tree(os.path.join(real, "b"), lay, cfg={"payloads": {"root": real}})
    ok(r.get("ok") and os.path.isdir(os.path.join(real, "b")),
       "guard: a config naming the real folder on purpose still gets its tree (test mode)",
       repr(r)[:200])
    r = PM.ensure_source_tree({"payloads": {"root": os.path.join(real, "c")}})
    ok(r.get("refused") is True and not os.path.exists(os.path.join(real, "c")),
       "guard: ...but a config naming a folder INSIDE it names nothing", repr(r)[:200])
    # live_catalog: a missing real root is not made; one its config names on purpose is
    web = os.path.join(ROOT, "web")
    cat, _sig = PM.live_catalog({"payloads": {"root": os.path.join(real, "d")}}, web)
    ok(not os.path.exists(os.path.join(real, "d")) and len(cat.get("items") or []) > 0,
       "guard: live_catalog makes no real folder and still serves the shipped catalogue")
    PM.live_catalog({"payloads": {"root": real2}}, web)
    ok(os.path.isdir(os.path.join(real2, "Payloads", "PS5")),
       "guard: live_catalog makes a root its config names on purpose (test mode)")
    # seed_bundled
    _seed = os.path.join(free, "seedsrc.elf")
    os.makedirs(free, exist_ok=True)
    with io.open(_seed, "wb") as f:
        f.write(b"\x7fELF-seed")
    _ss = PM.seed_source
    PM.seed_source = lambda it: _seed
    try:
        _it = {"title": "Seedy", "path": "Payloads/PS4/Seedy/seedy.elf",
               "bundled": "seed/PS4/seedy.elf"}
        sok, smsg = PM.seed_bundled({"payloads": {"root": os.path.join(real, "e")}}, _it)
        ok(not sok and "installed app" in smsg and "\\" not in smsg and "/" not in smsg
           and not os.path.exists(os.path.join(real, "e")),
           "guard: seed_bundled copies nothing into a real folder, and says so without a path",
           repr((sok, smsg)))
        sok, smsg = PM.seed_bundled({"payloads": {"root": os.path.join(free, "e")}}, _it)
        ok(sok and os.path.isfile(os.path.join(free, "e", "Payloads", "PS4", "Seedy", "seedy.elf")),
           "guard: ...and copies it anywhere else", repr((sok, smsg)))
    finally:
        PM.seed_source = _ss
    # download_asset: refused BEFORE anything comes over the network
    _ff = PM.fetch_file
    _calls = []

    def _fake_fetch(url, part, **kw):
        _calls.append(part)
        with io.open(part, "wb") as fh:
            fh.write(b"\x7fELF" + b"\x00" * 6)
        return True, 10, {"lane": "py"}
    PM.fetch_file = _fake_fetch
    try:
        _it = {"title": "Dl", "id": "dl", "dest_dir": "Payloads/PS5/Dl", "path": ""}
        _as = {"name": "dl.elf", "url": "http://127.0.0.1:9/never", "size": 10}
        _inf = {}
        dok, dmsg, _v = PM.download_asset({"payloads": {"root": os.path.join(real, "f")}}, _it, _as,
                                          info=_inf)
        ok(not dok and not _calls and _inf.get("code") == "refused-real-root"
           and not os.path.exists(os.path.join(real, "f")),
           "guard: download_asset fetches nothing for a real folder", repr((dok, dmsg, _calls, _inf)))
        dok, dmsg, _v = PM.download_asset({"payloads": {"root": os.path.join(free, "f")}}, _it, _as)
        ok(dok and _calls and os.path.isfile(os.path.join(free, "f", "Payloads", "PS5", "Dl", "dl.elf")),
           "guard: ...and fetches it anywhere else", repr((dok, dmsg)))
    finally:
        PM.fetch_file = _ff
    # unpack_zip: nothing opened, staged or renamed
    for base in (os.path.join(real, "g"), os.path.join(free, "g")):
        zd = os.path.join(base, "Homebrews", "PS5", "Zippy")
        os.makedirs(zd, exist_ok=True)
        with zipfile.ZipFile(os.path.join(zd, "zippy.zip"), "w") as z:
            z.writestr("Zippy-1.0.pkg", b"\x7fCNT" + b"\x00" * 60)
    _it = {"title": "Zippy", "path": "Homebrews/PS5/Zippy/zippy.zip", "shape": "zip"}
    uok, umsg, _pl = PM.unpack_zip({"payloads": {"root": os.path.join(real, "g")}}, _it)
    zd = os.path.join(real, "g", "Homebrews", "PS5", "Zippy")
    ok(not uok and sorted(os.listdir(zd)) == ["zippy.zip"],
       "guard: unpack_zip opens nothing in a real folder (no staging, no package, no rename)",
       repr((uok, umsg, os.listdir(zd))))
    uok, umsg, _pl = PM.unpack_zip({"payloads": {"root": os.path.join(free, "g")}}, _it)
    zd = os.path.join(free, "g", "Homebrews", "PS5", "Zippy")
    ok(uok and sorted(os.listdir(zd)) == ["Zippy-1.0.pkg", "zippy.zip.unpacked"],
       "guard: ...and opens it anywhere else, keeping the archive as *.zip.unpacked",
       repr((uok, umsg, os.listdir(zd))))
    # the two notes the app writes into a folder
    hd = os.path.join(real, "h")
    os.makedirs(hd)
    ok(PM.write_release_note(hd, "v1", "o/r") is False and not os.listdir(hd),
       "guard: the release note is not written into a real folder")
    ok(PM.note_helpers(hd, ["a.elf"], "v1") is False and not os.listdir(hd),
       "guard: the helpers note is not written into a real folder")
    fd = os.path.join(free, "h")
    os.makedirs(fd)
    ok(PM.write_release_note(fd, "v1", "o/r") is True and PM.note_helpers(fd, ["a.elf"]) is True
       and sorted(os.listdir(fd)) == sorted([PM.RELEASE_NOTE, PM.HELPERS_NOTE]),
       "guard: ...and both are written anywhere else", repr(os.listdir(fd)))
    # Payload Manager's sidecar: asked first, and a refusal writes nothing and asks nothing
    _sb = _W0Bridge()
    PM._pldmgr_sidecar(_sb, "/data/pldmgr/payloads/x/x.elf", {"version": "1"}, lambda m: None)
    ok(not _sb.wrote, "guard: Payload Manager's sidecar asks first", repr(_sb.wrote))


_W0_LITE = "ab9a6cb4d3b1daf139d4d646e402b1cf569071acd64599c936d7a3a6164dc779"
_W0_NG100 = "bcd6374418c96c1c52cee0bc2d1940e45d997e4ecd4f81ef032db65ca9aa195c"


def _w0_identity(PM):
    """CONTRACT D2, the PC half: the family, whose bytes a copy is, the con block's other_project,
    console_have's reason, and the delivery's pre-check."""
    cur = json.load(io.open(CURATED, encoding="utf-8"))
    cf = json.load(io.open(os.path.join(HERE, "fixtures", "console_facts_cases.json"),
                           encoding="utf-8"))
    # ---- the family, out of the catalogue
    fam5 = PM.family_of("kstuff", "PS5", cur)
    # 4.0.2 (the firmware rule): ElKerninoStuff, a third project's kstuff for 14.xx, is a member too.
    ok([m.get("repo") for m in fam5 or []] == ["EchoStretch/kstuff-lite", "EchoStretch/kstuff-ng", "Fenix46/kstuff-ng-14.xx"]
       and [m.get("title") for m in fam5] == ["kstuff-lite", "Kstuff-NG", "ElKerninoStuff"]
       and [m.get("marker") for m in fam5] == ["Kstuff Lite", "Welcome To Kstuff NG", "Welcome To ElKerninoStuff"]
       and [m.get("retired") for m in fam5] == [True, None, None],
       "D2 family_of: kstuff on the PS5 is Kstuff-NG and kstuff-lite, whose place it took, with their markers "
       "(and, 4.0.2, ElKerninoStuff)", repr(fam5))
    ok(PM.family_of("kstuff", "PS4", cur) is None and PM.family_of("ftpsrv", "PS5", cur) is None
       and PM.family_of("y2jb_update", "PS5", cur) is None,
       "D2 family_of: no family on the PS4, none for a one-project stem or a placed file")
    syn = {"payloads": {
        "a1": {"repo": "o/a", "asset": "fam", "marker": "A1", "title": "A"},
        "a2": {"repo": "O/A", "asset": "fam", "marker": "A2"},
        "b": {"repo": "o/b", "asset": "fam", "marker": "B", "platform": "PS5"},
        "c": {"asset": "fam", "marker": "C"},
        "p": {"repo": "o/p", "asset": "fam", "marker": "P", "place": "/data/fam.zip"},
        "d": {"repo": "o/d", "asset": "fam", "marker": "D", "platform": "PS4"}}}
    ok([m["repo"] for m in PM.family_of("fam", "PS5", syn) or []] == ["o/a", "o/b"],
       "D2 family_of: one repo in two entries is one project, a repo-less entry and another "
       "console's are not counted", repr(PM.family_of("fam", "PS5", syn)))
    ok([m["repo"] for m in PM.family_of("fam", "PS4", syn) or []] == ["o/a", "o/d"],
       "D2 family_of: ...and on the PS4 its own members")
    _syn2 = {"payloads": dict((k, v) for k, v in syn["payloads"].items() if k in ("a1", "a2", "p"))}
    ok(PM.family_of("fam", "PS5", _syn2) is None,
       "D2 family_of: a placed file never counts", repr(PM.family_of("fam", "PS5", _syn2)))
    _rows = [{"kind": "payload", "platform": "PS5", "file": "fam-ps5.elf", "curated_key": "b"}]
    _syn3 = {"payloads": dict((k, v) for k, v in syn["payloads"].items() if k != "b")}
    _syn3["payloads"]["b"] = dict(syn["payloads"]["b"], asset="other")
    ok([m["repo"] for m in PM.family_of("fam", "PS5", _syn3, _rows) or []] == ["o/a", "o/b"],
       "D2 family_of: a scanned file names its entry by curated_key")
    cat = json.load(io.open(CAT, encoding="utf-8"))
    _rk = dict((i["id"], PM.family_for(i, cat)) for i in cat["items"]
               if i.get("kind") == "payload" and i.get("platform") == "PS5")
    # REWRITTEN 4.0.0: kstuff-lite is no row of the catalogue any more; its curated entry still makes the stem a shared one.
    ok("kstuff" not in _rk and [k for k, v in _rk.items() if v] == ["kstuff-ng"] and _rk["kstuff-ng"] == fam5,
       "D2 family_for: in the shipped catalogue only Kstuff-NG has one - with the project it took the place of",
       repr(sorted(k for k, v in _rk.items() if v)))
    _w0_retired(PM, cur, fam5, dict((c["id"], c) for c in cf["cases"]))

    # ---- whose bytes these are, on this PC
    ok(PM.project_of("kstuff", _W0_LITE, curated=cur, platform="PS5") == "EchoStretch/kstuff-lite",
       "D2 project_of: the lite sha known-versions.json records is kstuff-lite")
    ok(PM.project_of("kstuff", _W0_NG100, curated=cur, platform="PS5",
                     known={_W0_NG100: {"from": "echostretch/KSTUFF-NG"}})
       == "EchoStretch/kstuff-ng",
       "D2 project_of: ...a recorded sha's project, spelled the catalogue's way")
    ok(PM.project_of("ftpsrv", _W0_LITE, curated=cur, platform="PS5") is None,
       "D2 project_of: a stem one project ships is no question at all (None)")
    tmp = tempfile.mkdtemp(prefix="pms-w0id-")
    try:
        def _blob(name, data, pad=0):
            p = os.path.join(tmp, name)
            with io.open(p, "wb") as f:
                f.write(b"\x7fELF" + data)
                if pad:
                    f.seek(pad)
                    f.write(b"\x00")
            return p
        ng = _blob("ng.elf", b"..Welcome To Kstuff NG 1.02..")
        both = _blob("both.elf", b"Welcome To Kstuff NG / Kstuff Lite")
        none = _blob("none.elf", b"kstuff, of some kind")
        big = _blob("big.elf", b"Welcome To Kstuff NG", pad=PM.PROJECT_SCAN_MAX + 1)
        unk = "ee" * 32
        ok(PM.project_of("kstuff", unk, path=ng, curated=cur, platform="PS5")
           == "EchoStretch/kstuff-ng",
           "D2 project_of: an unknown sha with NG's marker is NG")
        ok(PM.project_of("kstuff", unk, path=both, curated=cur, platform="PS5") == ""
           and PM.project_of("kstuff", unk, path=none, curated=cur, platform="PS5") == "",
           "D2 project_of: both markers prove neither, and no marker proves nothing")
        ok(PM.project_of("kstuff", unk, path=big, curated=cur, platform="PS5") == "",
           "D2 project_of: a file over 16 MB is not read")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # ---- the con block, every D2 case of the shared table, both ways
    d2 = [c for c in cf.get("cases") or [] if "expect_other_project" in c]
    ok(len(d2) >= 7, "D2: console_facts_cases.json has its D2 cases", len(d2))
    _tags = set(t for c in d2 for t in c.get("covers") or [])
    ok({"d2-other-project", "d2-by-sha", "d2-by-marker", "d2-pb-follows", "d2-old-console",
        "d2-unproven", "d2-ps4", "d2-ran-other"} <= _tags,
       "D2: ...covering by sha, by marker, a running other project, the folder copy, an old "
       "console, unproven and the PS4", sorted(_tags))
    for c in d2:
        it = c["it"]
        cst = PM.parse_console_doc(json.loads(json.dumps(c["answer"])))
        con = PM.console_facts(it, cst, c.get("apps") or [], pc_busy=bool(c.get("pc_busy")))
        ok(con.get("other_project") == c["expect_other_project"],
           "D2 con %s: other_project" % c["id"], repr(con.get("other_project")))
        for k, v in c["expect"].items():
            ok(con.get(k) == v, "D2 con %s: %s" % (c["id"], k), "got %r want %r" % (con.get(k), v))
        fam = PM.family_of(PM.item_stem(it), it.get("platform"), c.get("curated"))
        conf = PM.console_facts(it, cst, c.get("apps") or [], pc_busy=bool(c.get("pc_busy")),
                                fam=fam)
        ok(conf.get("other_project") == c["expect_other_project_fam"],
           "D2 con %s: other_project with its family" % c["id"], repr(conf.get("other_project")))
        if c["expect_other_project_fam"] == {"from": "", "title": ""}:
            ok(conf.get("running") is None and conf.get("version_from") == "other-project"
               and conf.get("version") == "",
               "D2 con %s: unproven is 'nobody can say' - running null, no version" % c["id"],
               repr({k: conf.get(k) for k in ("running", "version", "version_from")}))
        conn = PM.console_facts(it, cst, c.get("apps") or [], fam=None)
        ok(conn.get("other_project") is None,
           "D2 con %s: a stem the catalogue gives one project is never another's" % c["id"])
        ch = PM.console_have(it, it.get("platform"), cst, c.get("apps") or [], fam=fam)
        op = c["expect_other_project_fam"]
        if op:
            # REWRITTEN 4.0.0: a retired project's copy (`old`) is from "replaces" - just as unranked, and no reason.
            ok(ch.get("from") == ("replaces" if op.get("old") else "other-project" if op.get("from") else "slot-unproven")
               and ch.get("have") == "" and ch.get("held") is True and ch.get("size") == 0
               and ch.get("sha") == "" and not ch.get("bytes") and ch.get("other_project") == op
               and PM.other_project_why(ch) == ("" if op.get("old") else ch.get("from")),
               "D2 console_have %s: another project's bytes prove nothing of this item" % c["id"],
               repr({k: ch.get(k) for k in ("from", "have", "held", "size", "sha", "other_project")}))
        else:
            ok(ch.get("other_project") is None and PM.other_project_why(ch) == "",
               "D2 console_have %s: no reason when it is this project's" % c["id"],
               repr({k: ch.get(k) for k in ("from", "have", "other_project")}))
    ok(PM._from_of({"from": " o/r "}) == "o/r" and PM._from_of({}) is None
       and PM._from_of({"from": None}) == "",
       "D2: a row's `from` - stripped; absent is None (an older console), null is \"\"")

    # ---- the delivery's pre-check (slot_guard), from one console's own answer
    by = dict((c["id"], c) for c in d2)

    def _cst(cid):
        return PM.parse_console_doc(json.loads(json.dumps(by[cid]["answer"])))
    lite = by["d2-lite-ng-slot-by-sha"]["it"]
    ng = by["d2-ng-lite-slot"]["it"]
    g = PM.slot_guard(lite, _cst("d2-lite-ng-slot-by-sha"), fam=fam5)
    ok(g == {"why": "slot-other-project", "other": "EchoStretch/kstuff-ng", "title": "Kstuff-NG"},
       "D2 slot_guard: Kstuff-NG in the slot refuses kstuff-lite, naming it", repr(g))
    ok(PM.slot_guard(ng, _cst("d2-lite-ng-slot-by-sha"), fam=fam5)["why"] == ""
       and PM.slot_guard(lite, _cst("d2-ng-lite-slot"), fam=fam5)["why"] == "",
       "D2 slot_guard: ...and lets each project over its own copy")
    ok(PM.slot_guard(lite, _cst("d2-unnamed-copy"), fam=fam5)["why"] == "slot-unproven"
       and PM.slot_guard(lite, _cst("d2-unnamed-copy"), fam=PM.FAM_UNSET)["why"] == "",
       "D2 slot_guard: a slot copy nobody can name is unproven - when the catalogue knows the "
       "stem is shared")
    _old = _cst("d2-old-console-no-from")
    ok(PM.slot_guard(lite, _old, fam=fam5)["why"] == "slot-unproven",
       "D2 slot_guard: a 3.99.5 console's copy the PC cannot name is unproven")
    _old2 = json.loads(json.dumps(by["d2-old-console-no-from"]["answer"]))
    _old2["state"]["pm"][0]["sha"] = _W0_LITE
    _old3 = json.loads(json.dumps(_old2))
    _old3["state"]["pm"][0]["sha"] = _W0_NG100
    ok(PM.slot_guard(lite, PM.parse_console_doc(_old2), fam=fam5)["why"] == ""
       and PM.slot_guard(lite, PM.parse_console_doc(_old3), fam=fam5,
                         known={_W0_NG100: {"from": "EchoStretch/kstuff-ng"}})["why"]
       == "slot-other-project",
       "D2 slot_guard: a 3.99.5 console's slot copy the PC knows by sha is named by that sha")
    _empty = json.loads(json.dumps(by["d2-lite-ng-slot-by-sha"]["answer"]))
    _empty["state"]["pm"] = []
    _legacy = {"ok": True, "platform": "PS5", "state": {"have": [], "live": []}}
    ok(PM.slot_guard(lite, PM.parse_console_doc(_empty), fam=fam5)["why"] == ""
       and PM.slot_guard(lite, _cst("d2-lite-ng-slot-by-sha"), fam=None)["why"] == ""
       and PM.slot_guard(lite, None, fam=fam5)["why"] == ""
       and PM.slot_guard(lite, PM.parse_console_doc(_legacy), fam=fam5)["why"] == "slot-unproven",
       "D2 slot_guard: no slot copy and a one-project stem pass; a console that names no slot "
       "copy at all cannot prove it")
    ok(PM.project_refusal("slot-other-project", lite, "Kstuff-NG", "kstuff", "PS5")
       == "Kstuff-NG is in Payload Manager's kstuff slot - kstuff was not put there."
       and PM.project_refusal("slot-unproven", lite, "", "kstuff", "PS5")
       == "This console's kstuff slot holds a copy this app cannot name - send the one you want "
          "from its tile."
       and PM.project_refusal("", lite) == "",
       "D2: the refusals' sentences (what happened, what to do; no path, no code)")


def _w0_retired(PM, cur, fam, cases):
    """A RETIRED PROJECT (4.0.0): kstuff-lite's entry only names its bytes. No row and no offer is made of it,
    whatever its file is called and wherever it lies; Kstuff-NG goes over its copy with nothing asked and never
    by a number; and one that is loaded once in a boot is seen there by the process list or by the record."""
    import shutil
    import tempfile
    tree = tempfile.mkdtemp(prefix="pms-retired-")
    try:
        def put(rel, mark):
            p = os.path.join(tree, *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with io.open(p, "wb") as f:
                f.write(ELF_HEAD + mark)
        lite, ng = b"Welcome To Kstuff Lite 1.11", b"Welcome To Kstuff NG 1.03"
        put("Payloads/PS5/kstuff/kstuff.elf", lite)
        put("Payloads/PS5/my old one/something.elf", lite)
        put("Payloads/PS5/KSTUFF (2)/kstuff.elf", ng)
        put("Payloads/PS5/a tool/tool.elf", b"nothing known")
        doc = PM.build(tree, cur)
        rows = [(i["id"], i["path"]) for i in doc["items"] if i.get("have") and i.get("kind") == "payload"]
        offers = [i["id"] for i in doc["items"] if not i.get("have") and i.get("platform") == "PS5"]
        ok(sorted(rows) == [("a-tool", "Payloads/PS5/a tool/tool.elf"), ("kstuff-ng", "Payloads/PS5/KSTUFF (2)/kstuff.elf")]
           and "kstuff" not in offers and "kstuff-ng" not in offers and "kstuff" in doc["curated"]["payloads"]
           and os.path.isfile(os.path.join(tree, "Payloads", "PS5", "kstuff", "kstuff.elf")),
           "retired: kstuff-lite's file is no row under any name or folder, Kstuff-NG's is - in a folder called kstuff too - and the "
           "user's file stays where it is", repr((rows, "kstuff" in offers)))
    finally:
        shutil.rmtree(tree, True)
    # WHAT NOBODY CAN NAME IS THE USER'S OWN, whatever its folder or the file is called - and a kstuff-lite that carries no
    # marker is hidden by its sha256 all the same.
    tree = tempfile.mkdtemp(prefix="pms-retired-")
    try:
        odd, bare = ELF_HEAD + b"nothing known", ELF_HEAD + b"an old kstuff-lite without its banner"
        def files(*rows):
            shutil.rmtree(tree, True)
            for rel, b in rows:
                p = os.path.join(tree, *rel.split("/"))
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with io.open(p, "wb") as f:
                    f.write(b)

        def listed(kv):
            return dict((i["path"], i) for i in PM.build(tree, cur, kv)["items"] if i.get("path") and i.get("kind") == "payload")
        ng, seen = ("Payloads/PS5/kstuff/kstuff.elf", ELF_HEAD + b"Welcome To Kstuff NG 1.03"), []
        for more in ([], [ng], [("Payloads/PS5/kstuff/kstuff.elf", odd + b" 2")]):
            files(("Payloads/PS5/kstuff/mytool.elf", odd), ("Game Mods/PS5/A game/kstuff/mod.elf", odd + b" 3"), *more)
            rows = listed({})
            seen.append(sorted((k.split("/")[-1], r["title"], r["curated_key"], bool(r.get("repo")), r["id"] in cur["payloads"])
                               for k, r in rows.items()))
        files(("Payloads/PS5/kstuff/kstuff.elf", odd + b" 2"))
        alone = list(listed({}).values())
        own = [("mod.elf", "kstuff", "", False, False), ("mytool.elf", "mytool", "", False, False)]
        ok(seen[0] == own and seen[1] == sorted(own + [("kstuff.elf", "Kstuff-NG", "kstuff-ng", True, True)])
           and seen[2] == sorted(own + [("kstuff.elf", "kstuff", "", False, False)])
           and [(r["title"], r["curated_key"], r["id"] in cur["payloads"]) for r in alone] == [("kstuff", "", False)],
           "retired: a file nobody can name is the user's own and stays a tile - in a folder called kstuff, or called kstuff.elf itself, "
           "also beside the Kstuff-NG there", repr((seen, alone)))
        files(("Payloads/PS5/Kstuff-NG/old.elf", bare))
        sha = PM.sha256(os.path.join(tree, "Payloads", "PS5", "Kstuff-NG", "old.elf"))
        ok(not listed({sha: {"version": "v1.00", "from": "echostretch/KSTUFF-lite", "asset": "kstuff.elf"}}) and len(listed({})) == 1,
           "retired: ...and one no marker names is hidden by its sha256 (control: not known, it is listed)")
        mine = dict(alone[0]) if alone else {}
        odd_fam = PM.family_for(mine, {"curated": cur})
    finally:
        shutil.rmtree(tree, True)
    # (its stem is the shared one, so it goes the way of a shared stem: a console that has no rule of its own would write it)
    guard = [PM.slot_guard(mine, PM.parse_console_doc(json.loads(json.dumps(cases[k]["answer"]))), fam=odd_fam)["why"] for k in (
        "d2-ret-ng-put-there", "d2-ret-lite-slot-runs", "d2-ret-3995", "d2-ret-unnamed-slot")]
    none = PM.slot_guard(mine, {"api": 2, "pm": {}, "gh": {}}, fam=odd_fam)["why"]
    ok(len(odd_fam or []) == 3 and guard == ["slot-other-project", "slot-other-project", "slot-other-project", "slot-unproven"] and none == ""
       and PM.slot_guard(mine, {"api": 1}, fam=odd_fam)["why"] == "slot-unproven"
       and PM.slot_guard(mine, {"api": 1})["why"] == "" and PM.slot_guard(mine, {"api": 1}, fam=None)["why"] == "",
       "retired: a kstuff nobody can name is asked about before it goes into the shared slot, over any project's copy", repr((guard, none)))
    lite_it, ng_it = cases["d2-lite-ng-slot-by-sha"]["it"], cases["d2-ng-lite-slot"]["it"]
    cst = dict((k, PM.parse_console_doc(json.loads(json.dumps(cases[k]["answer"])))) for k in
               ("d2-ret-lite-slot-runs", "d2-ret-3995", "d2-ret-unnamed-slot", "d2-ret-never-the-other-way", "d2-ret-ng-put-there",
                "d2-ret-lite-slot-nothing-runs"))
    L, N = "EchoStretch/kstuff-lite", "EchoStretch/kstuff-ng"
    pair = [dict((k, v) for k, v in m.items() if k != "retired") for m in fam]
    ok(PM.takes_over(ng_it, L, fam) and PM.takes_over(ng_it, L.upper(), fam) and not PM.takes_over(lite_it, N, fam)
       and not PM.takes_over(ng_it, N, fam) and not PM.takes_over(ng_it, "", fam) and not PM.takes_over(ng_it, "x/other", fam)
       and not PM.takes_over(ng_it, L, pair) and not PM.takes_over(ng_it, L, None) and not PM.takes_over(ng_it, L, PM.FAM_UNSET)
       and not PM.takes_over({}, L, fam),
       "retired: the successor takes the place of that project's copy alone - never the other way round, never without the catalogue's word")
    got = [(PM.slot_guard(i, cst[k], fam=f)["why"], bool(PM.slot_refusal(i, cst[k], f)), PM.slot_taken_over(i, cst[k], f)) for i, k, f in (
        (ng_it, "d2-ret-lite-slot-runs", fam), (ng_it, "d2-ret-3995", fam), (ng_it, "d2-ret-lite-slot-runs", pair),
        (lite_it, "d2-ret-never-the-other-way", fam), (ng_it, "d2-ret-unnamed-slot", fam), (ng_it, "d2-ret-ng-put-there", fam))]
    ok(got == [("", False, True), ("", False, True), ("slot-other-project", True, False), ("slot-other-project", True, False),
               ("slot-unproven", True, False), ("", False, False)],
       "retired: slot_guard lets Kstuff-NG over kstuff-lite's copy (a 3.99.5 console's too, by its sha), and refuses as ever what is "
       "another standing project's, the old one over the new one, and what nobody can name", repr(got))
    hen = {"kind": "payload", "platform": "PS5", "file": "OnionHEN.elf", "repo": "a/b", "layer": "jailbreak"}
    ftp = dict(hen, file="ftpsrv.elf")
    ran = lambda st, now: {"ran": {st: {"now": now, "sha": "x"}}, "live": set(), "live_x": {}}        # noqa: E731
    ok(PM.loaded_once(ng_it, cst["d2-ret-lite-slot-runs"]) and not PM.loaded_once(ng_it, cst["d2-ret-lite-slot-nothing-runs"])
       and PM.loaded_once(hen, ran("onionhen", True)) and not PM.loaded_once(hen, ran("onionhen", False))
       and PM.loaded_once(hen, {"live": {"onionhen"}}) and not PM.loaded_once(ftp, ran("ftpsrv", True))
       and not PM.loaded_once(dict(hen, platform="PS4"), ran("onionhen", True)) and not PM.loaded_once(hen, None),
       "once per boot: a kstuff or a HEN is there when its process is - whoever's copy - or when this boot's record says it was started")
    # WHOSE COPY IT IS THAT IS LOADED: the facts' word, else the record's, else nobody's - and None for this item's own
    rec = lambda frm, now=True: {"ran": {"kstuff": {"now": now, "sha": "x", "from": frm}}, "live": set(), "live_x": {}}   # noqa: E731
    lite = {"from": L, "title": "kstuff-lite"}
    got = [PM.loaded_other(ng_it, c, con, fam) for c, con in (
        (rec(L.upper()), {"running": False}), (rec(N), {"running": False}), (rec(""), {"running": None}), (rec(L, False), {}),
        (rec(N), {"running": False, "other_runs": dict(lite, v="v1.11")}), (rec(""), {"running": True}), ({}, None))]
    ok(got == [lite, None, {"from": "", "title": ""}, {"from": "", "title": ""}, lite, None, {"from": "", "title": ""}]
       and PM.loaded_other(mine, rec(N), {"running": True}, fam) == {"from": N, "title": "Kstuff-NG"},
       "once per boot: whose copy is loaded is the facts' word, else the console's record's, else nobody's - and this item's own only when one "
       "of them says so", repr(got))


def _w0_tables():
    """The D1 / D2 rows of the shared update-row table (the PC lane runs them in main())."""
    ur = json.load(io.open(os.path.join(HERE, "fixtures", "update_rows_cases.json"),
                           encoding="utf-8"))
    rows = dict((c.get("id"), c) for c in ur.get("cases_3995") or [])
    _d2 = [c for c in rows.values() if str(c.get("id")).startswith("d2-")]
    ok(any(c["expect"].get("why") == "other-project" and c["item"]["id"] == "kstuff" for c in _d2)
       and any(c["expect"].get("why") == "other-project" and c["item"]["id"] == "kstuff-ng"
               for c in _d2)
       and any(c["expect"].get("why") == "slot-unproven" for c in _d2)
       and any(c["expect"].get("bucket") == "rows" and c["item"]["id"] == "kstuff-ng" for c in _d2)
       and "d2-non-family-untouched" in rows,
       "tables: the update rows hold D2's cases - lite row vs NG slot, NG row vs lite slot, "
       "unproven, NG over a lite folder copy, a one-project stem untouched")
    ok(all(c["expect"].get("newer") is False and c["expect"]["have"] == ""
           and c.get("expect_page", {}).get("button") is False and c.get("curated")
           for c in _d2 if c["expect"].get("why")),
       "tables: ...every D2 reason row: never newer, no have, no button, its catalogue given")
    _rw = [c for c in rows.values() if c.get("rewritten") and c["expect"].get("have_from") != "folder"]
    ok(len(_rw) == 5 and all(c["expect_page"] == {"button": True} and c.get("expect_pending_release")
                             and "REWRITTEN 4.0.0" in c["rewritten"] for c in _rw),
       "tables: the five restart-class pending rows are rewritten for D1 - the Update button stays",
       repr(sorted(c["id"] for c in _rw)))
    _jb = rows.get("d1-pending-jailbreak-next-boot") or {}
    ok(_jb.get("expect_page") == {"prints": "q_next_boot", "button": False, "restart_button": False}
       and _jb.get("item", {}).get("layer") == "jailbreak",
       "tables: a jailbreak-layer pending row says 'next boot' and offers nothing")
    _game = rows.get("pending-is-release-game") or {}
    ok((_game.get("expect_page") or {}).get("button") is False,
       "tables: a pending row a game holds back keeps no button")
    _blob = json.dumps(ur) + io.open(os.path.join(HERE, "fixtures", "console_facts_cases.json"),
                                     encoding="utf-8").read()
    ok("phb_arm" not in _blob and "needs_confirm" not in _blob and "phb_jb_ask" not in _blob,
       "tables: no case of either table pins an arm or a second press (D1)")


class _W0Rsp(object):
    """What urlopen hands back: a body and a status."""

    def __init__(self, raw, code=200):
        self.raw, self.status = raw, code

    def read(self):
        return self.raw

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _w0_press(PM):
    """replace_other on this PC.

    The flag's one reading (replace_other_flag); console_apply sends it ONLY as the parameter of its
    marked POST (R14) and only for 1; deploy_payload hands the second press on, refuses before any
    write when it is given the family (a console older than 4.0.0 has no choke point), and carries
    the console's own 409 - whose copy (`other`), the console's sentence (`detail`) and a slot-*
    message - instead of "The console did not take it."; slot_refusal is the pre-check a tile press
    shares with an Update's delivery. Every HTTP request is recorded by a stand-in urlopen: nothing
    leaves this process."""
    import urllib.error
    import urllib.parse
    cur = json.load(io.open(CURATED, encoding="utf-8"))
    cf = json.load(io.open(os.path.join(HERE, "fixtures", "console_facts_cases.json"),
                           encoding="utf-8"))
    by = dict((c["id"], c) for c in cf.get("cases") or [] if "expect_other_project" in c)
    fam5 = PM.family_of("kstuff", "PS5", cur)

    def _cst(cid):
        return PM.parse_console_doc(json.loads(json.dumps(by[cid]["answer"])))
    lite = dict(by["d2-lite-ng-slot-by-sha"]["it"])
    ng_said = "Kstuff-NG is in Payload Manager's kstuff slot - kstuff was not put there."
    unproven_said = ("This console's kstuff slot holds a copy this app cannot name - send the one "
                     "you want from its tile.")

    # ---- the flag's one reading
    yes = [1, "1", True, " 1 "]
    no = [0, "0", "", None, False, "01", "1x", 2, "2", "yes", "true", 1.0]
    ok([PM.replace_other_flag(v) for v in yes] == [1] * len(yes)
       and [PM.replace_other_flag(v) for v in no] == [0] * len(no),
       "O2 replace_other_flag: only the value 1 is the second press",
       repr([(v, PM.replace_other_flag(v)) for v in yes + no]))

    reqs, answers, every = [], [], []

    def _fake_open(req, timeout=None, **_k):
        reqs.append({"url": req.full_url, "method": req.get_method(),
                     "marked": req.get_header("X-pms-request"), "data": req.data})
        every.append(reqs[-1])
        code, body = (answers.pop(0) if answers
                      else (200, {"ok": True, "staged": "/x", "restart": "skipped", "steps": []}))
        raw = json.dumps(body).encode("utf-8")
        if code >= 400:
            raise urllib.error.HTTPError(req.full_url, code, "refused", {}, io.BytesIO(raw))
        return _W0Rsp(raw, code)

    def _q(r):
        return urllib.parse.parse_qs(urllib.parse.urlsplit(r["url"]).query, keep_blank_values=True)

    def _marked_post(r):
        return r["method"] == "POST" and r["marked"] == "1" and r["data"] == b""

    tmp = tempfile.mkdtemp(prefix="pms-w0press-")
    saved = PM.urllib.request.urlopen
    PM.urllib.request.urlopen = _fake_open
    try:
        src = os.path.join(tmp, "kstuff.elf")
        with io.open(src, "wb") as f:
            f.write(ELF_HEAD + b"Kstuff Lite 1.11 (a test copy)")
        # ---- console_apply: the flag rides on the marked POST, and only for 1
        del reqs[:]
        PM.console_apply("10.255.0.9", "kstuff.elf", pm="kstuff.elf", sha="ab" * 32)
        plain = list(reqs)
        del reqs[:]
        PM.console_apply("10.255.0.9", "kstuff.elf", pm="kstuff.elf", sha="ab" * 32, replace_other=1)
        second = list(reqs)
        ok(len(plain) == 1 and _marked_post(plain[0]) and "replace_other" not in _q(plain[0])
           and "/api/payloads/apply?" in plain[0]["url"],
           "O2 console_apply: a press without the flag sends none", repr(plain))
        ok(len(second) == 1 and _marked_post(second[0])
           and _q(second[0]).get("replace_other") == ["1"]
           and urllib.parse.urlsplit(second[0]["url"]).path == "/api/payloads/apply",
           "O2 console_apply: replace_other=1 goes as the marked POST's parameter", repr(second))
        del reqs[:]
        for v in no:
            PM.console_apply("10.255.0.9", "kstuff.elf", replace_other=v)
        off = list(reqs)
        del reqs[:]
        for v in yes:
            PM.console_apply("10.255.0.9", "kstuff.elf", replace_other=v)
        on = list(reqs)
        ok(len(off) == len(no) and not any("replace_other" in _q(r) for r in off)
           and len(on) == len(yes) and all(_q(r).get("replace_other") == ["1"] for r in on),
           "O2 console_apply: ...never without the press (0, \"01\", 2, \"yes\", None send nothing)",
           repr([r["url"] for r in off + on])[:400])

        # ---- deploy_payload, the console's side: its 409 keeps whose copy and its sentence
        con_said = "kstuff-ng is in Payload Manager's kstuff slot - kstuff-lite was not put there."
        del reqs[:]
        answers[:] = [(409, {"ok": False, "error": "slot-other-project",
                             "other": "EchoStretch/kstuff-ng", "detail": con_said})]
        b = _W0Bridge()
        r = PM.deploy_payload(b, {}, lite, _cst("d2-lite-ng-slot-by-sha"), src=src, stem="kstuff")
        ap = [x for x in reqs if "/api/payloads/apply" in x["url"]]
        ok(not r.get("ok") and r.get("error_code") == "slot-other-project"
           and r.get("other") == "EchoStretch/kstuff-ng" and r.get("detail") == con_said
           and r.get("message") == ("kstuff-ng is in Payload Manager's kstuff slot - kstuff was "
                                    "not put there.")
           and r.get("steps") == [{"k": "deliver", "state": "skipped", "why": "slot-other-project",
                                   "msg": r.get("message")}]
           and len(ap) == 1 and "replace_other" not in _q(ap[0]),
           "O2 deploy_payload: the console's 409 keeps whose copy, its sentence and a slot "
           "message", repr({k: r.get(k) for k in ("ok", "error_code", "other", "detail", "message",
                                                   "steps")}))
        # ...with the family, the catalogue's title (the PC saw its own project's copy: a race)
        answers[:] = [(409, {"ok": False, "error": "slot-other-project",
                             "other": "EchoStretch/kstuff-ng", "detail": con_said})]
        r2 = PM.deploy_payload(_W0Bridge(), {}, lite, _cst("d2-ng-lite-slot"), src=src,
                               stem="kstuff", fam=fam5)
        answers[:] = [(409, {"ok": False, "error": "slot-unproven",
                             "detail": "This console's kstuff slot holds a copy this app cannot "
                                       "name - send the one you want from its tile."})]
        r3 = PM.deploy_payload(_W0Bridge(), {}, lite, _cst("d2-ng-lite-slot"), src=src,
                               stem="kstuff", fam=fam5)
        ok(r2.get("error_code") == "slot-other-project" and r2.get("message") == ng_said
           and r3.get("error_code") == "slot-unproven" and r3.get("other") == ""
           and r3.get("message") == unproven_said and r3.get("detail")
           and r3["steps"][0].get("state") == "skipped",
           "O2 deploy_payload: ...named by its catalogue title, and an unproven slot said as one",
           repr([(x.get("error_code"), x.get("message"), x.get("other")) for x in (r2, r3)]))
        # ---- deploy_payload, this PC's side: with the family, nothing is written first
        del reqs[:]
        b = _W0Bridge()
        r = PM.deploy_payload(b, {}, lite, _cst("d2-lite-ng-slot-by-sha"), src=src, stem="kstuff",
                              fam=fam5)
        ok(not r.get("ok") and r.get("error_code") == "slot-other-project"
           and r.get("other") == "EchoStretch/kstuff-ng" and r.get("message") == ng_said
           and not b.wrote and not reqs,
           "O2 deploy_payload: with its family, nothing is written over another project's copy",
           repr((r.get("error_code"), r.get("message"), b.wrote, reqs))[:400])
        del reqs[:]
        b = _W0Bridge()
        r = PM.deploy_payload(b, {}, lite, _cst("d2-lite-ng-slot-by-sha"), src=src, stem="kstuff",
                              fam=fam5, replace_other=1)
        ap = [x for x in reqs if "/api/payloads/apply" in x["url"]]
        ok(r.get("ok") and b.wrote and len(ap) == 1 and _marked_post(ap[0])
           and _q(ap[0]).get("replace_other") == ["1"],
           "O2 deploy_payload: the second press reaches the console's apply",
           repr((r.get("message"), b.wrote, [x["url"] for x in reqs]))[:400])
        # ...and on a console older than 3.99.5, which has no choke point at all
        legacy = PM.parse_console_doc({"ok": True, "platform": "PS5",
                                       "state": {"have": [], "live": []}})
        del reqs[:]
        b1 = _W0Bridge()
        r1 = PM.deploy_payload(b1, {}, lite, legacy, src=src, stem="kstuff", fam=fam5)
        b2 = _W0Bridge()
        r2 = PM.deploy_payload(b2, {}, lite, legacy, src=src, stem="kstuff", fam=fam5,
                               replace_other=1)
        b3 = _W0Bridge()
        r3 = PM.deploy_payload(b3, {}, lite, legacy, src=src, stem="kstuff")
        ok(r1.get("error_code") == "slot-unproven" and not b1.wrote
           and r2.get("ok") and any(p.startswith(PM.PLDMGR_DIR + "/") for p, _s in b2.wrote)
           and r3.get("ok") and b3.wrote
           and not any("replace_other" in _q(x) for x in reqs),
           "O2 deploy_payload: an older console's slot is asked about first, written on the "
           "second press, and a caller without the family is not changed",
           repr([(x.get("error_code"), x.get("ok")) for x in (r1, r2, r3)]))

        # ---- slot_refusal: the one pre-check, Update and tile alike
        g = PM.slot_refusal(lite, _cst("d2-lite-ng-slot-by-sha"), fam5)
        ok(g == {"why": "slot-other-project", "other": "EchoStretch/kstuff-ng",
                 "title": "Kstuff-NG", "msg": ng_said},
           "O2 slot_refusal: Kstuff-NG in the slot refuses kstuff-lite, with the sentence",
           repr(g))
        ok(PM.slot_refusal(lite, _cst("d2-lite-ng-slot-by-sha"), fam5, replace_other=1) is None
           and PM.slot_refusal(lite, _cst("d2-lite-ng-slot-by-sha"), fam5, replace_other="01")
           and PM.slot_refusal(lite, _cst("d2-lite-ng-slot-by-sha"), fam5, replace_other=0),
           "O2 slot_refusal: the second press is the answer - and only the value 1 is one")
        ok(PM.slot_refusal(lite, _cst("d2-lite-ng-slot-by-sha"), fam5, src_sha=_W0_NG100.upper())
           is None,
           "O2 slot_refusal: these very bytes in the slot are no reason to refuse")
        g_un = PM.slot_refusal(lite, _cst("d2-unnamed-copy"), fam5)
        g_old = PM.slot_refusal(lite, _cst("d2-old-console-no-from"), fam5)
        ok((g_un or {}).get("why") == "slot-unproven" and (g_un or {}).get("msg") == unproven_said
           and (g_old or {}).get("why") == "slot-unproven"
           and PM.slot_refusal(lite, _cst("d2-ng-lite-slot"), fam5) is None
           and PM.slot_refusal(lite, _cst("d2-lite-ng-slot-by-sha"), None) is None
           and PM.slot_refusal(lite, _cst("d2-lite-ng-slot-by-sha"), fam5[:1]) is None,
           "O2 slot_refusal: unproven on a 4.0.0 and a 3.99.5 console; its own project's copy "
           "and a one-project stem pass", repr((g_un, g_old)))
        _same = True
        for cid in sorted(by):
            c = by[cid]
            if str(c["it"].get("platform")) != "PS5":
                continue
            sg = PM.slot_guard(c["it"], _cst(cid), fam5)
            sr = PM.slot_refusal(c["it"], _cst(cid), fam5)
            want = (None if not sg["why"] else
                    {"why": sg["why"], "other": sg["other"], "title": sg["title"],
                     "msg": PM.project_refusal(sg["why"], c["it"], sg["title"], platform="PS5")})
            _same = _same and sr == want
        ok(_same, "O2 slot_refusal: one rule with slot_guard and project_refusal on every D2 case")
        # every request this test made that carried the flag was a marked POST to apply
        _flagged = [x for x in every if "replace_other" in _q(x)]
        ok(len(_flagged) >= 2 and all(_marked_post(x) and "/api/payloads/apply" in x["url"]
                                      for x in _flagged),
           "O2: replace_other is never on a GET or an unmarked request",
           repr([(x["method"], x["marked"], x["url"]) for x in _flagged])[:400])
    finally:
        PM.urllib.request.urlopen = saved
        shutil.rmtree(tmp, ignore_errors=True)


def _w0_words(PM):
    """R10 / R21: the sentences payloads.py itself says - refused_sentence
    (C0.2) and project_refusal (D2) - reach the page through the server's answers, but
    tools/message_report.py reads only server.py, server.c, server_ps4.c and index.html. They are
    held to the same lint here, plus what that lint does not read for a companion row: no path, no
    reason code and no placeholder. Also curated_serves' word on kstuff."""
    sys.path.insert(0, HERE)
    try:
        import message_report as MR
    finally:
        sys.path.remove(HERE)
    it5 = {"id": "kstuff", "title": "kstuff", "platform": "PS5", "file": "kstuff.elf"}
    it4 = dict(it5, platform="PS4")
    texts = [PM.refused_sentence("kstuff"), PM.refused_sentence("")]
    for why in ("slot-other-project", "other-project", "slot-unproven"):
        for it, plat in ((it5, "PS5"), (it4, "PS4")):
            texts.append(PM.project_refusal(why, it, "Kstuff-NG", "kstuff", plat))
            texts.append(PM.project_refusal(why, it, "", "", plat))
    rows = [{"text": t, "file": "companion/payloads.py", "line": 0, "where": "API message",
             "who": "companion"} for t in texts]
    ok(MR.lint([{"text": "GoldHEN failed", "file": "x", "line": 0, "where": "x",
                 "who": "companion"}]),
       "words: message_report's lint refuses a sentence it must (positive control)")
    bad = MR.lint(rows)
    ok(texts and all(texts) and not bad,
       "words: payloads.py's own sentences pass message_report's house style",
       repr([(r["text"], why) for r, why in bad])[:400])
    _path = re.compile(r"[A-Za-z]:[\\/]|\\\\|(^|[\s(])/[A-Za-z0-9_.-]+/")
    _codes = ("slot-other-project", "slot-unproven", "other-project", "replace_other", "refused-")
    ok(all(not _path.search(t) and not any(c in t for c in _codes) and "%" not in t
           and t.rstrip().endswith(".") for t in texts),
       "words: ...and show no path, no code and no placeholder",
       repr([t for t in texts if _path.search(t) or any(c in t for c in _codes) or "%" in t])[:400])
    # curated_serves says of kstuff what curated.json says
    cur = json.load(io.open(CURATED, encoding="utf-8"))["payloads"]
    doc = PM.curated_serves.__doc__ or ""
    ok(str(cur["kstuff"].get("platform") or "").upper() == "PS5"
       and str(cur["kstuff-ng"].get("platform") or "").upper() == "PS5"
       and PM.curated_serves(cur["kstuff"], "PS5") and not PM.curated_serves(cur["kstuff"], "PS4")
       and not any(cur[k].get("platform") or cur[k].get("platforms") for k in ("ftpsrv", "nanodns")),
       "curated_serves: kstuff and Kstuff-NG serve the PS5 only; ftpsrv and nanodns any console")
    ok(not re.search(r"kstuff[^.;:]*\bserve", doc, re.I) and "kstuff is NOT one of them" in doc,
       "curated_serves: the docstring says what curated.json says of kstuff", doc[:200])


# R6: public source speaks in a neutral voice. 3.99.5's payloads.py said
# "the owner" / "owner's" 90 times; rewrote its own new comments and one old line, leaving 89. A
# ratchet: the count may fall, never rise. (4.0.0's C7 work rewrote three more it touched: 86; the
# catalogue's new lanes another 2: 84; telling our own build by its bytes one: 83.)
_W0_VOICE_MAX = 83
_W0_VOICE_RX = re.compile(r"\bthe owner\b|\bowner's\b", re.I)


def _w0_voice(perturb=None):
    """No new "the owner" in companion/payloads.py (R6). Reads the source a perturbation made."""
    src = io.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    if perturb and len(perturb) < 3:
        src = src.replace(perturb[0], perturb[1])
    k = len(_W0_VOICE_RX.findall(src))
    ok(len(_W0_VOICE_RX.findall("into the owner's folder; ask the owner; owner/repo")) == 2,
       "voice: the counter sees the owner's voice and not a repo's owner/name (control)")
    ok(k <= _W0_VOICE_MAX,
       "voice: payloads.py adds no 'the owner' (R6) - at most %d" % _W0_VOICE_MAX, "%d" % k)


def w0_checks(PM, perturb=None):
    """Every check, on module PM (the real payloads, or an in-memory perturbed copy)."""
    _w0_isolation(PM, perturb)
    _w0_identity(PM)
    _w0_tables()
    _w0_press(PM)
    _w0_words(PM)
    _w0_voice(perturb)


# (label, the exact text of companion/payloads.py, its broken replacement, the check that must go red)
_W0_PERTURBATIONS = (
    ("DEFAULT_SRC literal",
     "DEFAULT_SRC = os.path.join(pcfolders.system_drive(), pcfolders.LEGACY_PAYLOADS)",
     'DEFAULT_SRC = os.path.join("C:" + os.sep, "Mutant Payloads & HomeBrews")',
     "test mode: DEFAULT_SRC is computed from the system drive"),
    # REWRITTEN 4.0.0 (CONTRACT C7): source_root is pcfolders.payload_root, whose test-mode branch
    # is the one this gate guards now; payloads.py's half of it is the delegation itself.
    ("source_root test branch",
     "    return pcfolders.payload_root(cfg)",
     "    return DEFAULT_SRC",
     "test mode: the layout lands in the test's own root, never the fake legacy tree"),
    ("source_root test branch (pcfolders half)",
     "    if test_mode() and not may_migrate():\n        return mr\n",
     "",
     "test mode: the layout lands in the test's own root, never the fake legacy tree",
     "pcfolders"),
    ("test root clean-up",
     "        atexit.register(_drop_test_main, d, os.getpid())",
     "        pass",
     "test mode: the test's own root is gone when the process ends",
     "pcfolders"),
    ("default_source_root redirected",
     "    drive = _system_drive_root()\n",
     "    drive = pcfolders.system_drive()\n",
     "test mode: default_source_root is never redirected by test mode"),
    ("default_source_root merged ignored",
     "    if any(os.path.isdir(os.path.join(merged, top)) for top in (\"Payloads\", \"Homebrews\")):",
     "    if False:",
     "default_source_root: the merged folder wins once it holds Payloads"),
    ("ensure_tree guard",
     "                pcfolders.guard_write(p, cfg, \"create\")\n",
     "",
     "level 1: ensure_tree is refused before anything is made"),
    ("ensure_tree drops cfg",
     "                pcfolders.guard_write(p, cfg, \"create\")\n",
     "                pcfolders.guard_write(p, None, \"create\")\n",
     "guard: a config naming the real folder on purpose still gets its tree"),
    # REWRITTEN 4.0.0 (C7): the layout is source_layout_for(root) (no Game Mods in a 3.99.5 folder)
    ("live_catalog drops cfg",
     "        ensure_tree(root, source_layout_for(root), cfg=cfg)",
     "        ensure_tree(root, source_layout_for(root))",
     "guard: live_catalog makes a root its config names on purpose"),
    ("seed_bundled guard",
     "        pcfolders.guard_write(dest, cfg, \"copy into\")",
     "        pass",
     "guard: seed_bundled copies nothing into a real folder"),
    ("download_asset guard",
     "        pcfolders.guard_write(folder, cfg, \"download into\")",
     "        pass",
     "guard: download_asset fetches nothing for a real folder"),
    ("unpack_zip guard",
     "        pcfolders.guard_write(os.path.join(gdir, \".unpack-%d\" % os.getpid()), cfg, \"unpack into\")",
     "        pass",
     "guard: unpack_zip opens nothing in a real folder"),
    ("release note guard",
     "        pcfolders.guard_write(os.path.join(folder, RELEASE_NOTE), None, \"write\")",
     "        pass",
     "guard: the release note is not written into a real folder"),
    ("helpers note guard",
     "        pcfolders.guard_write(os.path.join(folder, HELPERS_NOTE), None, \"write\")",
     "        pass",
     "guard: the helpers note is not written into a real folder"),
    ("sidecar guard",
     "        pcfolders.guard_write(side, None, \"write\")",
     "        pass",
     "guard: Payload Manager's sidecar asks first"),
    ("D2 primary ignored",
     "    if prim and _other(prim.get(\"from\")):",
     "    if False:",
     "D2 con d2-lite-ng-slot-not-running: other_project"),
    ("D2 ran ignored",
     "    if isinstance(rn, dict) and _other(rn.get(\"from\")):",
     "    if False:",
     "D2 con d2-lite-staged-ng-runs: other_project"),
    ("D2 unproven removed",
     "    if is_fam and prim and prim.get(\"sha\") and prim.get(\"from\") == \"\":",
     "    if False:",
     "D2 con d2-unnamed-copy: other_project with its family"),
    ("D2 family gate open",
     "    if not mine or not (is_fam or not fam_known):",
     "    if not mine:",
     "a stem the catalogue gives one project is never another's"),
    ("D2 fam not handed on",
     "        _facts_payload(con, it, plat, cst, answered, pc_busy, fam)",
     "        _facts_payload(con, it, plat, cst, answered, pc_busy)",
     "D2 con d2-unnamed-copy: other_project with its family"),
    ("D2 absent from read as empty",
     "    if not isinstance(e, dict) or \"from\" not in e:\n        return None",
     "    if not isinstance(e, dict):\n        return None",
     "D2 con d2-old-console-no-from: other_project with its family"),
    ("D2 version kept",
     "            con[\"version\"], con[\"version_from\"] = \"\", \"other-project\"",
     "            pass",
     "D2 con d2-lite-ng-slot-by-sha: version_from"),
    ("D2 console_have branch removed",
     "        op = con.get(\"other_project\")\n        if op:",
     "        op = con.get(\"other_project\")\n        if False:",
     "D2 console_have d2-lite-ng-slot-by-sha"),
    ("D2 title not shortened",
     "    return parts[-1] or str(frm)",
     "    return str(frm)",
     "D2 con d2-ng-lite-slot: other_project"),
    ("D2 family by entry",
     "        members.setdefault(repo.lower(), {",
     "        members.setdefault(str(key), {",
     "D2 family_of: one repo in two entries is one project"),
    ("D2 family counts placed",
     "        if not isinstance(c, dict) or c.get(\"place\"):\n            return",
     "        if not isinstance(c, dict):\n            return",
     "D2 family_of: a placed file never counts"),
    ("D2 project_of marker step",
     "                if len(hits) == 1:\n                    return hits[0]",
     "                pass",
     "D2 project_of: an unknown sha with NG's marker is NG"),
    ("D2 project_of any marker",
     "                if len(hits) == 1:\n                    return hits[0]",
     "                if hits:\n                    return hits[0]",
     "D2 project_of: both markers prove neither"),
    ("D2 slot_guard known fallback",
     "    if not frm and prim.get(\"sha\"):\n        kv = known_versions() if known is None else (known or {})",
     "    if False:\n        kv = {}",
     "D2 slot_guard: a 3.99.5 console's slot copy the PC knows by sha"),
    ("D2 slot_guard never unproven",
     "    if not frm:\n        if is_fam:\n            out[\"why\"] = REASON_SLOT_UNPROVEN\n        return out\n    if frm.lower()",
     "    if not frm:\n        return out\n    if frm.lower()",
     "D2 slot_guard: a slot copy nobody can name is unproven"),
    ("D2 slot_guard compares nothing",
     "    if frm.lower() != mine:\n        out.update(",
     "    if False:\n        out.update(",
     "D2 slot_guard: Kstuff-NG in the slot refuses kstuff-lite"),
    # ----
    ("O2 console_apply never sends the flag",
     "    if replace_other_flag(replace_other):\n        q.append((\"replace_other\", \"1\"))",
     "    if False:\n        q.append((\"replace_other\", \"1\"))",
     "O2 console_apply: replace_other=1 goes as the marked POST's parameter"),
    ("O2 console_apply always sends the flag",
     "    if replace_other_flag(replace_other):\n        q.append((\"replace_other\", \"1\"))",
     "    if True:\n        q.append((\"replace_other\", \"1\"))",
     "O2 console_apply: a press without the flag sends none"),
    ("O2 the flag read loosely",
     "    return 1 if str(v).strip() == \"1\" else 0",
     "    return 1 if _int(v) == 1 else 0",
     "O2 replace_other_flag: only the value 1 is the second press"),
    ("O2 apply sent as a GET",
     "return console_json(ip, \"/api/payloads/apply?\" + urllib.parse.urlencode(q), post=True,",
     "return console_json(ip, \"/api/payloads/apply?\" + urllib.parse.urlencode(q), post=False,",
     "O2: replace_other is never on a GET or an unmarked request"),
    ("O2 deploy drops the second press",
     "pc_busy=pc_busy,\n                                replace_other=ro, **kw)",
     "pc_busy=pc_busy, **kw)",
     "O2 deploy_payload: the second press reaches the console's apply"),
    ("O2 deploy loses whose copy",
     "other = _s(j.get(\"other\")).strip() if err == SLOT_OTHER_PROJECT else \"\"",
     "other = \"\"",
     "O2 deploy_payload: the console's 409 keeps whose copy"),
    ("O2 deploy loses the console's sentence",
     "detail=console_sentence(j.get(\"detail\"), \"\"),",
     "detail=\"\",",
     "O2 deploy_payload: the console's 409 keeps whose copy"),
    ("O2 deploy reads the 409 as 'did not take it'",
     "            if err in (SLOT_OTHER_PROJECT, REASON_SLOT_UNPROVEN):",
     "            if False:",
     "O2 deploy_payload: ...named by its catalogue title"),
    ("O2 deploy skips its own pre-check",
     "g = slot_refusal(it, cst, fam, src_sha=fsha, replace_other=ro)",
     "g = None",
     "O2 deploy_payload: with its family, nothing is written over another project's copy"),
    ("O2 slot_refusal ignores the second press",
     "    if replace_other_flag(replace_other):\n        return None\n",
     "",
     "O2 slot_refusal: the second press is the answer"),
    ("O2 slot_refusal refuses these very bytes",
     "            return None                                 # these very bytes are there already",
     "            pass",
     "O2 slot_refusal: these very bytes"),
    ("V10 a sentence names software not shipped",
     "             else (\"this console's %s slot\" % stem))",
     "             else (\"GoldHEN's %s copy\" % stem))",
     "words: payloads.py's own sentences pass message_report's house style"),
    ("V10 a sentence shows a path",
     "\"source, and only the installed app changes that folder. Use the installed app.\"",
     "\"source, and only the installed app changes /data/pkg-mutant-shop. Use the installed app.\"",
     "words: ...and show no path"),
    ("O-pay-doc kstuff universal again",
     "    An entry that names no platform is universal: ftpsrv and nanodns serve whichever console the\n"
     "    folder is for. kstuff is NOT one of them since 4.0.0 - it and Kstuff-NG name the PS5, the only\n"
     "    console either runs on.",
     "    An entry that names no platform is universal (ftpsrv, nanodns, kstuff serve whichever console\n"
     "    the folder is for).",
     "curated_serves: the docstring says what curated.json says of kstuff"),
    ("V12 owner voice back in a comment",
     "    # ASKED FIRST (CONTRACT C0.2): a test or a run from source never copies into the user's folder.",
     "    # ASKED FIRST (CONTRACT C0.2): a test or a run from source never copies into the owner's folder.",
     "voice: payloads.py adds no 'the owner'"),
)


def perturb_w0():
    """Each perturbation on an in-memory copy of companion/payloads.py: its named check goes red."""
    import types
    global fails, n
    path = os.path.join(ROOT, "companion", "payloads.py")
    src = io.open(path, encoding="utf-8").read()
    bad = []
    saved = (fails, n)
    for entry in _W0_PERTURBATIONS:
        label, old, new, check = entry[:4]
        # A FIFTH ELEMENT NAMES ANOTHER FILE (4.0.0, C7: "pcfolders"): only the children load the
        # perturbed copy of it; the in-process module stays the real payloads.py.
        target = entry[4] if len(entry) > 4 else "payloads"
        tsrc = src if target == "payloads" else io.open(
            os.path.join(ROOT, "companion", target + ".py"), encoding="utf-8").read()
        cnt = tsrc.count(old)
        if cnt != 1:
            bad.append("%s: the replacement matched %d times (it must match once)" % (label, cnt))
            continue
        mod = types.ModuleType("payloads_w0_%d" % len(bad))
        mod.__file__ = path
        try:
            exec(compile(src.replace(old, new) if target == "payloads" else src, path, "exec"),
                 mod.__dict__)
        except Exception as e:
            bad.append("%s: the perturbed module did not load (%r)" % (label, e))
            continue
        fails, n = [], 0
        try:
            w0_checks(mod, perturb=(old, new) if target == "payloads" else (old, new, target))
        except Exception as e:
            fails.append("raised %r" % e)
        red = [f for f in fails if check in f]
        print("  %-36s %s (%d red)" % (label, "RED" if red else "STILL GREEN", len(fails)))
        if not red:
            bad.append("%s: '%s' did not go red (%s)" % (label, check, "; ".join(fails[:3])))
    fails, n = saved
    # ...and the unperturbed module is green on the same checks
    fails, n = [], 0
    w0_checks(P)
    clean = list(fails)
    fails, n = saved
    if clean:
        bad.append("the real module is not green: %s" % "; ".join(clean[:5]))
    print("perturb_w0: %s (%d perturbations)" % ("FAIL" if bad else "OK", len(_W0_PERTURBATIONS)))
    for b in bad:
        print("   %s" % b)
    return 1 if bad else 0


# =================================================================================================
# 4.0.0 PAYLOAD FOLDERS (CONTRACT A10: the panel reads packages through pkg_meta; C7: the merged
# folder - source_root is pcfolders.payload_root, Game Mods, one source_name; C5: every drive's
# folder, two files of one item; F6: the Game Mods scan)
# =================================================================================================
# Run by main() on the real module, and by `--perturb-folders` on in-memory copies of
# companion/payloads.py with one line broken each: every perturbation must turn its named check red
# and asserts that its own replacement matched exactly once (nothing on disk is ever changed).
# Everything is written in temporary folders; the user's payload folder is only READ (A10's own
# package, when it is there).
#
# PERTURBED: read_pkg reads only \x7fCNT again (3.99.5) -> A10 scan: the PS5 app package is read through pkg_meta
# PERTURBED: param_json_in asked for every package -> A10: param_json_in is a fallback only
# PERTURBED: FILE_MAGIC[".pkg"] without \x7fLIH -> A10: a download named .pkg may be a PS5 update
# PERTURBED: a homebrew package takes the header's platform -> A10 platform: a CNT homebrew with a non-PPSA id takes its console from its folder
# PERTURBED: source_root returns DEFAULT_SRC -> C7 source_root is pcfolders.payload_root
# PERTURBED: Game Mods left out of SOURCE_LAYOUT -> C7 SOURCE_LAYOUT is Payloads, Homebrews and Game Mods
# PERTURBED: Game Mods made inside a 3.99.5 payloads folder -> C7: a 3.99.5 payloads folder gets no Game Mods
# PERTURBED: scan() does not read Game Mods -> C7: every folder the layout makes is one scan() reads
# PERTURBED: a Game Mods item's group is always the game folder -> F6 Game Mods: the item folder is its group
# PERTURBED: title ids not read from the folder and file names -> F6 Game Mods: the item folder is its group
# PERTURBED: a release note that names another file is believed -> F6 Game Mods: a release note naming another file
# PERTURBED: every file in Game Mods listed, not only .elf -> F6 Game Mods: .elf files at the two depths
# PERTURBED: a mod is told without its game -> F6 Game Mods: two games' files of one name are two items
# PERTURBED: folder_sig does not read Game Mods -> C7 folder_sig: a mod added beside the game folder
# PERTURBED: folder_sig skips the item folders -> C7 folder_sig: a mod replaced inside its item folder
# PERTURBED: build() names the folder in source_name again -> C7: the catalogue is identical under either folder name
# PERTURBED: _catalog_items puts the offers first -> C7: one folder in, build() makes 3.99.5's catalogue
# PERTURBED: item_root ignores root_id -> C5: local_path joins root_id's folder
# PERTURBED: a gone drive's item falls back to the main folder AND local_path skips the bytes check (either guard alone holds it) -> C5: an item of a drive that has gone has no local path
# PERTURBED: live_catalog scans no other drive -> C5: another drive's item carries root_id
# PERTURBED: _scan_root sets no root_id -> C5: another drive's item carries root_id
# PERTURBED: mark_superseded keeps the OLDEST version (min for max) -> C5 superseded: the newer copy on another drive is the item
# PERTURBED: mark_superseded prefers another drive on equal versions -> C5 superseded: the same version on two drives
# PERTURBED: mark_superseded's sha256 tie-break reversed -> C5 superseded: two files of one item in one folder tree
# PERTURBED: local_path answers for a superseded copy -> C5: registering every row in catalogue order serves the item
# PERTURBED: offers asked of the main root alone -> C5: a program held only on another drive is here
# PERTURBED: counts count superseded copies -> C5: counts count items
# PERTURBED: the signature leaves the other drives out -> C5: a drive unplugged changes the answer
# PERTURBED: the signature changes on every look -> C5: ...and plugged back in, the same answer as before
# PERTURBED: a drive that cannot be read fails the whole look -> C5: a drive that cannot be read is left out
# PERTURBED: unpack_zip opens another drive's archive in place -> C5 read only: an archive on another drive is opened into the main folder
# PERTURBED: unpack_zip renames another drive's archive -> C5 read only: another drive's folder is exactly as it was
# PERTURBED: the release note written into another drive's folder -> C5 read only: the release note and the helpers note
# PERTURBED: the helpers note written into another drive's folder -> C5 read only: the release note and the helpers note
# PERTURBED: scan_roots keeps a drive that is switched off -> C5 scan_roots: only roots in state ok
# PERTURBED: two roots of one drive share their root_id -> C5 scan_roots: only roots in state ok
# PERTURBED: extras_for reads the main folder for another drive's app -> C5: the extras beside an app on another drive are read there
# Which copy is the item, a drive's letter changing (C5) and one mod's spellings (F6), the same way:
# PERTURBED: an unmarked mod is told by proc_stem (keeps " v0.4c", " (1)") -> F6 Game Mods: every copy and version of one unmarked mod is one item
# PERTURBED: _mod_stem keeps a Windows copy suffix -> F6 Game Mods: every copy and version of one unmarked mod is one item
# PERTURBED: a version-less copy joins the newest version's candidates -> C5 superseded: a copy whose version cannot be read never decides
# PERTURBED: (the same, through live_catalog) -> C5 superseded (three roots, both letter orders): the newest readable version is the item
# PERTURBED: another drive's id decides before sha256 -> C5 superseded: the same version on two other drives - the lower sha256 is the item
# PERTURBED: (the same, through live_catalog) -> C5 superseded (both letter orders): the same version on two other drives
# PERTURBED: the drive's serial is no tie key (an app folder's copies keep the input order) -> C5 superseded: the same app folder (no sha256, one path) on two other drives
# PERTURBED: (the same, through live_catalog) -> C5 superseded (both letter orders): the same app folder on two other drives
# PERTURBED: a superseded copy keeps have: true -> C5 superseded: a superseded copy says have: false
# PERTURBED: (the same, in the live catalogue) -> C5: ...and the live catalogue says have: false for it
# PERTURBED: local_path trusts the root map of the last look -> C5 letters swapped: the other drive's file at an item's path is not served
# PERTURBED: another drive's file checked by its size alone -> C5 letters swapped: the other drive's file at an item's path is not served
# PERTURBED: another drive's app folder not checked by its tree's size -> C5 letters swapped: ...nor the other drive's app folder
# PERTURBED: another drive's app folder not checked by its title id -> C5 letters swapped: ...nor the other drive's app folder
_W2A_CUR = {
    "payloads": {
        "ftpx": {"title": "FTP X", "marker": "TST-FTPX-MARK", "ver_re": "TST-FTPX v([0-9.]+)",
                 "repo": "o/ftpx", "asset": "ftpx", "catalog": True, "platform": "PS5"},
        "dnsx": {"title": "DNS X", "marker": "TST-DNSX-MARK", "ver_re": "TST-DNSX v([0-9.]+)",
                 "repo": "o/dnsx", "asset": "dnsx", "catalog": True, "platform": "PS5"},
        "twin": {"title": "Twin", "marker": "TST-TWIN-MARK", "ver_re": "TST-TWIN v([0-9.]+)",
                 "repo": "o/twin", "asset": "twin", "catalog": True, "platform": "PS5"},
    },
    "homebrews": {
        "APPX00001": {"title": "App X", "catalog": True, "platform": "PS5", "ext": ".pkg",
                      "repo": "o/appx", "asset": "APPX"},
    },
}


def _w2a_pb():
    """tools/fixtures/pkg_builder.py - the shared synthetic-package builder."""
    fx = os.path.join(HERE, "fixtures")
    sys.path.insert(0, fx)
    try:
        import pkg_builder
    finally:
        sys.path.remove(fx)
    return pkg_builder


def _w2a_put(root, rel, data):
    """Write `data` at root/rel (folders made) and return the path. Temporary folders only."""
    p = os.path.join(root, *rel.split("/"))
    d = os.path.dirname(p)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(p, "wb") as f:
        f.write(bytes(data))
    return p


def _w2a_elf(text, pad=0):
    return ELF_HEAD + text.encode("utf-8") + b"\x00" * pad


_W2A_OLD = []


def _w2a_old_payloads():
    """3.99.5's companion/payloads.py (git 8401f8a) as a module, or None without that history."""
    if _W2A_OLD:
        return _W2A_OLD[0]
    import subprocess
    import types
    mod = None
    try:
        r = subprocess.run(["git", "-C", ROOT, "show", "8401f8a:companion/payloads.py"],
                           capture_output=True, timeout=60)
        if r.returncode == 0 and r.stdout:
            mod = types.ModuleType("payloads_3995")
            mod.__file__ = os.path.join(ROOT, "companion", "payloads.py")
            exec(compile(r.stdout.decode("utf-8"), mod.__file__, "exec"), mod.__dict__)
    except Exception as e:
        print("   (3.99.5's payloads.py could not be loaded: %r)" % (e,))
        mod = None
    _W2A_OLD.append(mod)
    return mod


def _w2a_a10(PM):
    """CONTRACT A10: Payloads & Homebrews reads packages through pkg_meta."""
    PB = _w2a_pb()
    cur = json.load(io.open(CURATED, encoding="utf-8"))
    tmp = tempfile.mkdtemp(prefix="pms-a10-")
    try:
        root = os.path.join(tmp, "Mutant Shop")
        _w2a_put(root, "Homebrews/PS5/Internet Browser PS5/InternetBrowser-PS5M.pkg",
                 PB.fih(title_id="MOUU12023", title=u"\u2605Internet Browser",
                        content_type=PB.CT_PS5_APP, content_flags=0x06020000,
                        cid="IV9999-MOUU12023_00-XXXXXXXXXXXXXXXX", content_version="01.000.000",
                        required_fw="0x0000000000000000"))
        _w2a_put(root, "Homebrews/PS5/Test Update/upd.pkg",
                 PB.lih(title_id="PPSA30552", title="Test Game", content_version="01.100.001",
                        origin_version="01.100.000"))
        _w2a_put(root, "Homebrews/PS5/Broken/broken.pkg", PB.malformed()["fih_format_0"])
        i5 = _w2a_put(root, "Homebrews/PS5/Itemzflow/PS5_ITEM00001_v1.14.pkg",
                      PB.cnt(title="Itemzflow", title_id="ITEM00001", app_ver="1.14", version="1.14"))
        _w2a_put(root, "Homebrews/PS4/Itemzflow/PS4_ITEM00001_v1.08.pkg",
                 PB.cnt(title="Itemzflow", title_id="ITEM00001", app_ver="01.08", version="01.08"))
        _w2a_put(root, "Homebrews/PS5/PKGI PS5/FPKGi_PS5.pkg",
                 PB.cnt(title="FPKGi", title_id="PKGI13337"))
        asked = []
        _pj = PM.param_json_in

        def _spy(p, *a, **k):
            asked.append(os.path.basename(p))
            return _pj(p, *a, **k)
        PM.param_json_in = _spy
        try:
            items = PM.scan(root, cur)
        finally:
            PM.param_json_in = _pj
        by = dict(((i["platform"], i["id"]), i) for i in items)
        br = dict(by.get(("PS5", "MOUU12023")) or {})
        ok(br.get("unreadable") is False and br.get("title_id") == "MOUU12023"
           and br.get("content_id") == "IV9999-MOUU12023_00-XXXXXXXXXXXXXXXX"
           and br.get("app_version") == "01.000.000" and br.get("version") == "01.000.000"
           and br.get("category") == "gd" and br.get("shape") == "pkg",
           "A10 scan: the PS5 app package is read through pkg_meta (not unreadable, its "
           "contentVersion, an app)", repr(br)[:300])
        ok(br.get("title") == u"\u2605Internet Browser",
           "A10 scan: ...its title is the header's own, star and all (the fold is F2's)",
           repr(br.get("title")))
        PM.apply_curated([br], cur)
        ok(br.get("title") == "Internet Browser" and br.get("curated_key") == "MOUU12023",
           "A10 scan: ...and its catalogue entry still names it", repr(br.get("title")))
        up = by.get(("PS5", "PPSA30552")) or {}
        ok(up.get("unreadable") is False and up.get("version") == "01.100.001"
           and up.get("category") == "gp",
           "A10 scan: a PS5 update package (\\x7fLIH) is read too", repr(up)[:300])
        bk = [i for i in items if i.get("group") == "Broken"]
        ok(len(bk) == 1 and bk[0].get("unreadable") is True and bk[0].get("title_id") == "PPSA09001"
           and bk[0].get("title") == "Malformed",
           "A10 scan: a package whose header cannot be read is still listed, named by the "
           "param.json search (the fallback)", repr(bk)[:300])
        ok(asked == ["broken.pkg"],
           "A10: param_json_in is a fallback only - asked for the unreadable package alone",
           repr(asked))
        # ---- the console comes from the folder (or the entry), never the header's PS4 default
        hdr = PM.read_pkg(i5) or {}
        ok(hdr.get("platform") == "PS4" and hdr.get("wrapper") == "cnt",
           "A10 platform: (control) the header's default calls this CNT package PS4",
           repr((hdr.get("platform"), hdr.get("wrapper"))))
        it5 = by.get(("PS5", "ITEM00001")) or {}
        it4 = by.get(("PS4", "ITEM00001")) or {}
        pk = by.get(("PS5", "PKGI13337")) or {}
        ok(it5.get("platform") == "PS5" and pk.get("platform") == "PS5"
           and it4.get("platform") == "PS4" and it5.get("unreadable") is False,
           "A10 platform: a CNT homebrew with a non-PPSA id takes its console from its folder, "
           "never from the header's PS4 default",
           repr([(i.get("id"), i.get("platform")) for i in (it5, it4, pk)]))
        offers = PM.available_items(cur, [])
        oi = sorted(o["platform"] for o in offers if o.get("title_id") == "ITEM00001")
        ok(oi == ["PS4", "PS5"],
           "A10 platform: ...and one not downloaded takes it from its catalogue entry", repr(oi))
        # ---- a download named .pkg: CNT, FIH and LIH are packages; an archive is not
        mag = {}
        for nm, data in (("lih", PB.lih()), ("fih", PB.fih()), ("cnt", PB.cnt()),
                         ("zip", PB.stored_zip())):
            mag[nm] = PM._magic_ok(_w2a_put(tmp, "magic/%s.bin" % nm, data), "x.pkg")
        ok(mag == {"lih": True, "fih": True, "cnt": True, "zip": False},
           "A10: a download named .pkg may be a PS5 update (\\x7fLIH) as well as \\x7fCNT or "
           "\\x7fFIH - and an archive is still refused", repr(mag))
        # ---- the real package, when this PC holds it (read only: the scan opens it for reading)
        src = PM.default_source_root()
        g = os.path.join(src, "Homebrews", "PS5", "Internet Browser PS5")
        if os.path.isfile(os.path.join(g, "InternetBrowser-PS5M.pkg")):
            rr = [r for r in PM.scan_group("homebrew", "PS5", "Internet Browser PS5", g, src, cur)
                  if r.get("file") == "InternetBrowser-PS5M.pkg"]
            ok(len(rr) == 1 and rr[0].get("unreadable") is False
               and rr[0].get("title_id") == "MOUU12023" and rr[0].get("app_version") == "01.000.000"
               and rr[0].get("category") == "gd",
               "A10 (the real package, read only): MOUU12023 is read through its header",
               repr(rr)[:300])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _w2a_c7(PM):
    """CONTRACT C7 (and F6's scan): one root module, Game Mods, a constant source_name."""
    import pcfolders as PF
    PB = _w2a_pb()
    tmp = tempfile.mkdtemp(prefix="pms-c7-")
    try:
        # ---- source_root IS pcfolders.payload_root
        sentinel = os.path.join(tmp, "sentinel-root")
        _pr = PF.payload_root
        PF.payload_root = lambda cfg=None, fs=None: sentinel
        try:
            got = PM.source_root({"payloads": {}})
        finally:
            PF.payload_root = _pr
        _named = {"payloads": {"root": tmp}}
        ok(got == sentinel and PM.source_root({}) == PF.payload_root({})
           and PM.source_root(_named) == PF.payload_root(_named),
           "C7 source_root is pcfolders.payload_root (one answer for the library, the panel and "
           "the tools)", repr((got, PM.source_root({}), PF.payload_root({}))))
        # ---- the layout: created == read
        want = set(os.path.join(t, p) for t in ("Payloads", "Homebrews", "Game Mods")
                   for p in ("PS4", "PS5"))
        ok(set(PM.SOURCE_LAYOUT) == want and PM.GAME_MODS == PF.GAME_MODS_DIR == "Game Mods",
           "C7 SOURCE_LAYOUT is Payloads, Homebrews and Game Mods, each PS4 and PS5",
           repr(PM.SOURCE_LAYOUT))
        lay = os.path.join(tmp, "lay", "Mutant Shop")
        for d in PM.SOURCE_LAYOUT:
            top, plat = d.split(os.sep)
            if top == "Homebrews":
                _w2a_put(lay, "%s/%s/G/x.zip" % (top, plat), b"PK\x03\x04" + b"\x00" * 26)
            else:
                _w2a_put(lay, "%s/%s/G/x.elf" % (top, plat), _w2a_elf("layout " + d))
        found = set(os.path.join(*i["path"].split("/")[:2]) for i in PM.scan(lay, {}))
        ok(found == want,
           "C7: every folder the layout makes is one scan() reads", repr(sorted(found)))
        a = os.path.join(tmp, "a", "Mutant Shop")
        ra = PM.ensure_source_tree({"payloads": {"root": a}})
        ok(ra.get("ok") and all(os.path.isdir(os.path.join(a, d)) for d in want),
           "C7: the merged folder gets the whole layout, Game Mods included", repr(ra)[:200])
        b = os.path.join(tmp, "b", pcfolders_legacy_payloads())
        rb = PM.ensure_source_tree({"payloads": {"root": b}})
        ok(rb.get("ok") and os.path.isdir(os.path.join(b, "Payloads", "PS5"))
           and os.path.isdir(os.path.join(b, "Homebrews", "PS4"))
           and not os.path.exists(os.path.join(b, "Game Mods")),
           "C7: a 3.99.5 payloads folder gets no Game Mods (it would stop that folder's own "
           "move: C3 precondition 7)", repr(rb)[:200])

        # ---- Game Mods (F6's scan)
        gm = os.path.join(tmp, "gm", "Mutant Shop")
        _w2a_put(gm, "Game Mods/PS5/GTA 6/LeonidaLoader_v0.4b.elf", _w2a_elf("leonida, no marker"))
        _w2a_put(gm, "Game Mods/PS5/GTA 6 (PPSA38500)/Menu/menu.elf", _w2a_elf("menu"))
        _w2a_put(gm, "Game Mods/PS5/GTA 6 (PPSA38500)/Menu/" + PM.RELEASE_NOTE,
                 json.dumps({"tag": "v2.1", "asset": "menu.elf"}).encode("utf-8"))
        _w2a_put(gm, "Game Mods/PS5/GTA 6 (PPSA38500)/Other/other_v3.0.elf", _w2a_elf("other"))
        _w2a_put(gm, "Game Mods/PS5/GTA 6 (PPSA38500)/Other/" + PM.RELEASE_NOTE,
                 json.dumps({"tag": "v9.9", "asset": "else.elf"}).encode("utf-8"))
        _w2a_put(gm, "Game Mods/PS5/Some Game/ftp.elf", _w2a_elf("TST-FTPX-MARK TST-FTPX v1.5"))
        _w2a_put(gm, "Game Mods/PS5/Some Game/readme.txt", b"hello")
        _w2a_put(gm, "Game Mods/PS5/Some Game/mod.pkg", PB.cnt(title="Mod", title_id="CUSA00777"))
        _w2a_put(gm, "Game Mods/PS5/Some Game/a/b/deep.elf", _w2a_elf("deep"))
        _w2a_put(gm, "Game Mods/PS5/Some Game/new.elf.part", _w2a_elf("partial"))
        _w2a_put(gm, "Game Mods/PS4/Bloodborne CUSA00900/fps.elf", _w2a_elf("bb fps"))
        _w2a_put(gm, "Game Mods/PS5/Game A/fps_v1.0.elf", _w2a_elf("one fps file for both"))
        _w2a_put(gm, "Game Mods/PS5/Game B/fps_v1.1.elf", _w2a_elf("one fps file for both"))
        rows = PM.scan(gm, _W2A_CUR)
        byp = dict((i["path"], i) for i in rows)
        ok(set(byp) == {"Game Mods/PS5/GTA 6/LeonidaLoader_v0.4b.elf",
                        "Game Mods/PS5/GTA 6 (PPSA38500)/Menu/menu.elf",
                        "Game Mods/PS5/GTA 6 (PPSA38500)/Other/other_v3.0.elf",
                        "Game Mods/PS5/Some Game/ftp.elf",
                        "Game Mods/PS4/Bloodborne CUSA00900/fps.elf",
                        "Game Mods/PS5/Game A/fps_v1.0.elf", "Game Mods/PS5/Game B/fps_v1.1.elf"},
           "F6 Game Mods: .elf files at the two depths F6 names are listed - no package, no "
           "text, no third level, no file still arriving", repr(sorted(byp)))
        lo = byp.get("Game Mods/PS5/GTA 6/LeonidaLoader_v0.4b.elf") or {}
        ok(lo.get("id") == "gta-6-leonidaloader" and lo.get("kind") == "payload"
           and lo.get("platform") == "PS5" and lo.get("group") == "GTA 6"
           and lo.get("shape") == "elf" and lo.get("version") == "0.4b"
           and lo.get("version_from") == "name" and lo.get("identified_by") == "folder"
           and lo.get("game") == {"name": "GTA 6", "folder": "GTA 6", "title_ids": []},
           "F6 Game Mods: an ELF no marker names is a games item of its own (game.name = its "
           "game folder, version from its name)", repr(lo)[:400])
        me = byp.get("Game Mods/PS5/GTA 6 (PPSA38500)/Menu/menu.elf") or {}
        ok(me.get("group") == "Menu" and me.get("version") == "v2.1"
           and me.get("version_from") == "release"
           and (me.get("game") or {}).get("title_ids") == ["PPSA38500"]
           and (me.get("game") or {}).get("name") == "GTA 6 (PPSA38500)",
           "F6 Game Mods: the item folder is its group, the title id comes from the names, the "
           "release note in its own folder is its version", repr(me)[:400])
        ot = byp.get("Game Mods/PS5/GTA 6 (PPSA38500)/Other/other_v3.0.elf") or {}
        ok(ot.get("version") == "3.0" and ot.get("version_from") == "name",
           "F6 Game Mods: a release note naming another file is not this file's version",
           repr(ot)[:300])
        fx = byp.get("Game Mods/PS5/Some Game/ftp.elf") or {}
        ok(fx.get("id") == "ftpx" and fx.get("identified_by") == "content"
           and fx.get("version") == "1.5" and fx.get("version_from") == "file"
           and "game" not in fx,
           "F6 Game Mods: a file a marker names is that project, like any payload",
           repr(fx)[:300])
        bb = byp.get("Game Mods/PS4/Bloodborne CUSA00900/fps.elf") or {}
        ok(bb.get("platform") == "PS4" and (bb.get("game") or {}).get("title_ids") == ["CUSA00900"],
           "F6 Game Mods: a PS4 game's mods are PS4 items", repr(bb)[:300])
        fa = byp.get("Game Mods/PS5/Game A/fps_v1.0.elf") or {}
        fb = byp.get("Game Mods/PS5/Game B/fps_v1.1.elf") or {}
        PM.mark_superseded(rows)
        ok(fa.get("id") and fb.get("id") and fa.get("id") != fb.get("id")
           and not fa.get("superseded") and not fb.get("superseded"),
           "F6 Game Mods: two games' files of one name are two items, neither a copy of the "
           "other", repr((fa.get("id"), fb.get("id"))))
        # ONE UNMARKED MOD, SPELLED FIVE WAYS: a version after a space, "_" or "-", either case, a
        # Windows copy suffix. One id; the newest readable version is the item, the rest copies. A copy
        # with other bytes and no version ("- Copy") is not known to be older or newer: it stays.
        g6 = os.path.join(tmp, "gm6", "Mutant Shop")
        spell = ["LeonidaLoader_v0.4b.elf", "LeonidaLoader-0.4b.elf", "LEONIDALOADER_V0.5.ELF",
                 "LeonidaLoader v0.4c.elf", "leonidaloader_v0.4b (1).elf", "LeonidaLoader - Copy.elf"]
        for k, nm in enumerate(spell):
            _w2a_put(g6, "Game Mods/PS5/GTA 6/" + nm, _w2a_elf("leonida copy %d" % k))
        _w2a_put(g6, "Game Mods/PS5/GTA 6/Trainer v1.0.elf", _w2a_elf("another mod"))
        r6 = PM.mark_superseded(PM.scan(g6, _W2A_CUR))
        lid = sorted(set(i.get("id") for i in r6 if i.get("file") in spell[:-1]))
        live6 = [i.get("file") for i in r6 if not i.get("superseded")]
        ok(lid == ["gta-6-leonidaloader"] and sorted(live6) == ["LEONIDALOADER_V0.5.ELF", spell[-1],
                                                               "Trainer v1.0.elf"]
           and len(r6) == 7,
           "F6 Game Mods: every copy and version of one unmarked mod is one item (the newest "
           "readable version), never one item per spelling - and another mod stays its own",
           repr(sorted((i.get("file"), i.get("id"), bool(i.get("superseded"))) for i in r6)))

        # ---- folder_sig sees Game Mods at both depths
        sr = os.path.join(tmp, "sig", "Mutant Shop")
        _w2a_put(sr, "Game Mods/PS5/G/Item/x.elf", _w2a_elf("x"))
        s1 = PM.folder_sig(sr)
        _w2a_put(sr, "Game Mods/PS5/G/Item/x.elf", _w2a_elf("x", pad=10))
        s2 = PM.folder_sig(sr)
        _w2a_put(sr, "Game Mods/PS5/G/y.elf", _w2a_elf("y"))
        s3 = PM.folder_sig(sr)
        _w2a_put(sr, "Game Mods/PS5/G/Item/z.elf.part", _w2a_elf("z"))
        s4 = PM.folder_sig(sr)
        ok(s1 != s2, "C7 folder_sig: a mod replaced inside its item folder changes the "
                     "fingerprint")
        ok(s2 != s3, "C7 folder_sig: a mod added beside the game folder changes it")
        ok(s3 == s4, "C7 folder_sig: ...and a file still arriving does not")

        # ---- one catalogue under either folder name (source_name is a constant)
        n1 = os.path.join(tmp, "n1", pcfolders_legacy_payloads())
        n2 = os.path.join(tmp, "n2", "Mutant Shop")
        for r in (n1, n2):
            _w2a_put(r, "Payloads/PS5/FTP X/ftpx.elf", _w2a_elf("TST-FTPX-MARK TST-FTPX v1.2"))
            _w2a_put(r, "Homebrews/PS5/App X/appx.pkg", PB.cnt(title="App X", title_id="APPX00001"))
        c1 = PM.build(n1, _W2A_CUR, known={})
        c2 = PM.build(n2, _W2A_CUR, known={})
        ok(json.dumps(c1, sort_keys=True) == json.dumps(c2, sort_keys=True)
           and c1.get("source_name") == "Payloads & Homebrews" == PM.SOURCE_NAME,
           "C7: the catalogue is identical under either folder name (source_name is a "
           "constant)", repr((c1.get("source_name"), c2.get("source_name"))))

        # ---- one folder in, 3.99.5's catalogue out (the refactor of build changes nothing else)
        old = _w2a_old_payloads()
        if old is None:
            print("   (git 8401f8a is not here - build() against 3.99.5's was not compared)")
        else:
            t = os.path.join(tmp, "eq", pcfolders_legacy_payloads())
            _w2a_put(t, "Payloads/PS5/FTP X/ftpx.elf", _w2a_elf("TST-FTPX-MARK TST-FTPX v1.2"))
            _w2a_put(t, "Payloads/PS4/Thing/thing_v1.0.elf", _w2a_elf("thing"))
            _w2a_put(t, "Payloads/PS4/Loose/loose_v2.1.elf", _w2a_elf("loose"))
            _w2a_put(t, "Homebrews/PS5/App X/appx.pkg", PB.cnt(title="App X", title_id="APPX00001"))
            _w2a_put(t, "Homebrews/PS4/Itemz/x.pkg", PB.cnt(title="Itemzflow", title_id="ITEM00001"))
            _w2a_put(t, "Homebrews/PS5/Zip X/zipx.zip", b"PK\x03\x04" + b"\x00" * 26)
            _w2a_put(t, "Homebrews/PS5/Emu/PPSA99999/eboot.bin", b"\x00" * 16)
            _w2a_put(t, "Homebrews/PS5/Emu/PPSA99999/sce_sys/param.json", json.dumps({
                "titleId": "PPSA99999", "contentId": "UP9999-PPSA99999_00-EMU0000000000000",
                "contentVersion": "01.000.000", "localizedParameters": {
                    "defaultLanguage": "en-US", "en-US": {"titleName": "Emu"}}}).encode("utf-8"))
            ceq = dict(_W2A_CUR, ignore=["thing"])
            cn = PM.build(t, ceq, known={})
            co = old.build(t, ceq, known={})
            # REWRITTEN 4.0.0 (CONTRACT F1): every row carries the section that lists it - and nothing else is new.
            ok(all(i.get("section") == PM.section_of(dict(i, section="")) for i in cn["items"]),
               "F1: every row of the catalogue carries its section",
               repr([(i.get("id"), i.get("section")) for i in cn["items"]])[:300])
            cn["items"] = [dict((k, v) for k, v in i.items() if k != "section") for i in cn["items"]]
            ok(cn["items"] == co["items"] and cn["counts"] == co["counts"]
               and cn["curated"] == co["curated"] and len(cn["items"]) >= 6
               and co["source_name"] == pcfolders_legacy_payloads()
               and cn["source_name"] == PM.SOURCE_NAME,
               "C7: one folder in, build() makes 3.99.5's catalogue (same items in the same "
               "order) - only source_name and each row's section differ",
               repr([(i.get("id"), i.get("platform")) for i in cn["items"]])[:300] + " / "
               + repr([(i.get("id"), i.get("platform")) for i in co["items"]])[:300])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def pcfolders_legacy_payloads():
    import pcfolders as PF
    return PF.LEGACY_PAYLOADS


def _w2a_c5(PM):
    """CONTRACT C5: other drives' payload folders - scanned, read only, duplicates superseded."""
    import zipfile
    import pcfolders as PF
    PB = _w2a_pb()
    tmp = tempfile.mkdtemp(prefix="pms-c5-")
    _real_pr = PF.payload_roots
    try:
        main = os.path.join(tmp, "C", "Mutant Shop")
        extra = os.path.join(tmp, "D", "Mutant Shop")
        web = os.path.join(tmp, "web")
        _w2a_put(web, "assets/" + PM.CATALOG_NAME,
                 json.dumps({"schema": 1, "curated": _W2A_CUR, "items": []}).encode("utf-8"))
        _w2a_put(main, "Payloads/PS5/FTP X/ftpx.elf", _w2a_elf("TST-FTPX-MARK TST-FTPX v1.2"))
        _w2a_put(extra, "Payloads/PS5/FTP X/ftpx.elf", _w2a_elf("TST-FTPX-MARK TST-FTPX v1.3"))
        _w2a_put(main, "Payloads/PS5/DNS X/dnsx.elf", _w2a_elf("TST-DNSX-MARK TST-DNSX v2.0"))
        _w2a_put(extra, "Payloads/PS5/DNS/dnsx.elf", _w2a_elf("TST-DNSX-MARK TST-DNSX v2.0", pad=64))
        _w2a_put(main, "Payloads/PS5/Twin A/twin.elf", _w2a_elf("TST-TWIN-MARK TST-TWIN v1.0 a"))
        _w2a_put(main, "Payloads/PS5/Twin B/twin.elf", _w2a_elf("TST-TWIN-MARK TST-TWIN v1.0 b"))
        _w2a_put(extra, "Homebrews/PS5/App X/appx.pkg", PB.cnt(title="App X", title_id="APPX00001"))
        zp = os.path.join(extra, "Homebrews", "PS5", "Zip X", "zipx.zip")
        os.makedirs(os.path.dirname(zp))
        with zipfile.ZipFile(zp, "w") as z:
            z.writestr("ZipX-1.0.pkg", b"\x7fCNT" + b"\x00" * 60)
        emu = os.path.join(extra, "Homebrews", "PS5", "Emu")
        _w2a_put(emu, "PPSA99999/eboot.bin", b"\x00" * 16)
        _w2a_put(emu, "PPSA99999/sce_sys/param.json", json.dumps({
            "titleId": "PPSA99999", "contentId": "UP9999-PPSA99999_00-EMU0000000000000",
            "contentVersion": "01.000.000", "localizedParameters": {
                "defaultLanguage": "en-US", "en-US": {"titleName": "Emu"}}}).encode("utf-8"))
        _w2a_put(emu, "_extras/data/x.bin", b"x")
        _w2a_put(emu, "_extras/" + PM.EXTRAS_NOTE,
                 json.dumps({"from": "emu.zip", "dirs": {"data": "/data/emu"}}).encode("utf-8"))
        cfg = {"payloads": {"root": main}}
        drives = [{"letter": "Q:", "serial": "1234ABCD", "type": "fixed", "label": "Data",
                   "state": "ok", "payload_folder": extra, "folder": ""}]
        use = [drives]
        # pcfolders' own payload_roots, handed a drive list (in test mode it never discovers one)
        PF.payload_roots = lambda cfg=None, drives=None, fs=None: _real_pr(cfg, drives=use[0], fs=fs)
        before = _w0_listing(extra)
        cat, sig = PM.live_catalog(cfg, web)
        its = list(cat.get("items") or [])
        # ---- the roots move: a drive unplugged (nothing else changes between the two looks)
        use[0] = []
        cat2, sig2 = PM.live_catalog(cfg, web)
        f2 = [i for i in cat2.get("items") or [] if i.get("id") == "ftpx"]
        ok(sig2 != sig and not any(i.get("root_id") for i in cat2.get("items") or [])
           and len(f2) == 1 and not f2[0].get("superseded"),
           "C5: a drive unplugged changes the answer - its items go, the main folder's copy is "
           "the item again", repr((sig, sig2, f2))[:300])
        _gone = [i for i in its if i.get("id") == "ftpx" and i.get("root_id")]
        ok(bool(_gone) and PM.local_path(cfg, _gone[0]) is None,
           "C5: an item of a drive that has gone has no local path (never the main folder's "
           "file of the same name)", repr(PM.local_path(cfg, _gone[0]) if _gone else None))
        use[0] = drives
        _cat1b, sig1b = PM.live_catalog(cfg, web)
        ok(sig1b == sig, "C5: ...and plugged back in, the same answer as before", sig1b)

        def _rows(ident):
            return [i for i in its if i.get("id") == ident and i.get("platform") == "PS5"]
        fx = _rows("ftpx")
        fm = [i for i in fx if not i.get("root_id")]
        fe = [i for i in fx if i.get("root_id")]
        ok(len(fm) == 1 and len(fe) == 1 and fe[0].get("root_id") == "1234ABCD"
           and fe[0].get("path") == "Payloads/PS5/FTP X/ftpx.elf" and fe[0].get("version") == "1.3",
           "C5: another drive's item carries root_id and a path relative to its own folder",
           repr(fx)[:400])
        ok(bool(fe) and PM.local_path(cfg, fe[0]) == os.path.join(extra, "Payloads", "PS5", "FTP X",
                                                                    "ftpx.elf"),
           "C5: local_path joins root_id's folder (served and sent from where it is)",
           repr(PM.local_path(cfg, fe[0]) if fe else None))
        ok(bool(fm) and bool(fe) and fm[0].get("superseded") is True and not fe[0].get("superseded")
           and its.index(fe[0]) < its.index(fm[0]),
           "C5 superseded: the newer copy on another drive is the item; the main folder's older "
           "one is superseded (and listed after it)", repr(fx)[:400])
        dx = _rows("dnsx")
        ok(len(dx) == 2 and [bool(i.get("superseded")) for i in dx] == [False, True]
           and not dx[0].get("root_id") and dx[1].get("root_id") == "1234ABCD",
           "C5 superseded: the same version on two drives - the main folder's copy is the item",
           repr(dx)[:400])
        tw = _rows("twin")
        win = [i for i in tw if not i.get("superseded")]
        ok(len(tw) == 2 and len(win) == 1 and win[0].get("sha256") == min(i["sha256"] for i in tw),
           "C5 superseded: two files of one item in one folder tree, same version - the lower "
           "sha256 is the item, every run", repr(tw)[:400])
        sup = [i for i in its if i.get("superseded")]
        ok(len(sup) == 3 and all(PM.local_path(cfg, i) is None for i in sup)
           and bool(dx) and PM.local_path(cfg, dx[0]) == os.path.join(main, "Payloads", "PS5",
                                                                       "DNS X", "dnsx.elf"),
           "C5: a superseded copy has no local path - no lane serves, sends or installs it",
           repr([i.get("path") for i in sup]))
        ok(len(sup) == 3 and all(i.get("have") is False for i in sup)
           and bool(fe) and bool(dx) and bool(win)
           and all(i.get("have") is True for i in (fe[0], dx[0], win[0])),
           "C5: ...and the live catalogue says have: false for it (a lane keyed on `have` is told "
           "the same) - the item itself have: true",
           repr([(i.get("path"), i.get("root_id"), i.get("have")) for i in fx + dx + tw]))
        reg = {}
        for i in its:
            PM.register_local(reg, {}, cfg, i)
        ok(bool(fe) and bool(win) and reg.get(PM.serve_key(fe[0])) == PM.local_path(cfg, fe[0])
           and reg.get(PM.serve_key(dx[0])) == PM.local_path(cfg, dx[0])
           and reg.get(PM.serve_key(win[0])) == PM.local_path(cfg, win[0])
           and None not in reg.values(),
           "C5: registering every row in catalogue order serves the item, never a superseded "
           "copy", repr(reg)[:400])
        ap = [i for i in its if i.get("title_id") == "APPX00001"]
        ok(len(ap) == 1 and ap[0].get("root_id") == "1234ABCD" and not ap[0].get("offer"),
           "C5: a program held only on another drive is here - not offered for download",
           repr(ap)[:300])
        nps = len([i for i in its if i.get("kind") == "payload" and i.get("platform") == "PS5"
                   and not i.get("superseded")])
        ok((cat.get("counts") or {}).get("payload_ps5") == nps and nps == 3,
           "C5: counts count items, not the second files of one",
           repr((cat.get("counts"), nps)))
        emu_it = [i for i in its if i.get("shape") == "folder" and i.get("root_id")]
        ex_ = PM.extras_for(cfg, emu_it[0]) if emu_it else []
        ok(len(ex_) == 1 and ex_[0].get("dest") == "/data/emu"
           and os.path.normcase(ex_[0].get("local") or "").startswith(os.path.normcase(extra)),
           "C5: the extras beside an app on another drive are read there", repr(ex_)[:300])

        # ---- read only: nothing of this app's is ever written into another drive's folder
        zi = [i for i in its if i.get("shape") == "zip" and i.get("root_id")]
        uok, umsg, _pl = PM.unpack_zip(cfg, zi[0]) if zi else (False, "no zip row", {})
        ok(uok and os.path.isfile(os.path.join(main, "Homebrews", "PS5", "Zip X", "ZipX-1.0.pkg")),
           "C5 read only: an archive on another drive is opened into the main folder",
           repr((uok, umsg)))
        exd = os.path.join(extra, "Payloads", "PS5", "FTP X")
        ok(PM.write_release_note(exd, "v1", "o/r") is False and PM.note_helpers(exd, ["a.elf"]) is False,
           "C5 read only: the release note and the helpers note are never written into another "
           "drive's folder")
        mxd = os.path.join(main, "Payloads", "PS5", "FTP X")
        ok(PM.write_release_note(mxd, "v1", "o/r") is True and PM.note_helpers(mxd, ["a.elf"]) is True,
           "C5 read only: ...and both are written in the main folder (control)")
        _ff = PM.fetch_file

        def _fake_fetch(url, part, **kw):
            with io.open(part, "wb") as fh:
                fh.write(_w2a_elf("TST-FTPX-MARK TST-FTPX v1.4"))
            return True, 40, {"lane": "py"}
        PM.fetch_file = _fake_fetch
        try:
            dok, dmsg, _dv = PM.download_asset(cfg, fe[0], {"name": "ftpx.elf", "size": 0,
                                                            "url": "http://127.0.0.1:9/never"}) \
                if fe else (False, "no row", "")
        finally:
            PM.fetch_file = _ff
        with io.open(os.path.join(mxd, "ftpx.elf"), "rb") as f:
            _mb = f.read()
        ok(dok and b"TST-FTPX v1.4" in _mb,
           "C5 read only: an update of an item held on another drive downloads into the main "
           "folder", repr((dok, dmsg)))
        ok(_w0_listing(extra) == before,
           "C5 read only: another drive's folder is exactly as it was after a look, an unpack, "
           "two notes and a download")

        # ---- a drive that cannot be read
        _sc = PM.scan
        _droot = os.path.normcase(os.path.join(tmp, "D"))

        def _boom(src, curated=None):
            if os.path.normcase(src).startswith(_droot):
                raise OSError("the drive went away")
            return _sc(src, curated)
        PM.scan = _boom
        PM._live["sig"] = None
        try:
            cat3, _s3 = PM.live_catalog(cfg, web)
        except Exception as e:
            cat3 = {"items": [], "raised": repr(e)}
        finally:
            PM.scan = _sc
        i3 = cat3.get("items") or []
        ok(any(i.get("id") == "dnsx" and not i.get("root_id") for i in i3)
           and not any(i.get("root_id") for i in i3),
           "C5: a drive that cannot be read is left out of the look; the main folder is still "
           "served", repr(cat3.get("raised") or [i.get("id") for i in i3])[:300])
        b = PM.build(main, _W2A_CUR, known={})
        ok(b.get("items") and not any(i.get("root_id") for i in b["items"]),
           "C5: the embedded catalogue comes from the main folder only")

        # ---- scan_roots: ok roots only, the main one never twice, one id per folder
        X, Y, Z = (os.path.join(tmp, n) for n in ("X", "Y", "Z"))
        PF.payload_roots = lambda cfg=None, drives=None, fs=None: [
            {"path": main, "root_id": "", "state": "ok"},
            {"path": X, "root_id": "AAAA0001", "state": "ok"},
            {"path": Y, "root_id": "AAAA0001", "state": "ok"},
            {"path": Z, "root_id": "BBBB0002", "state": "off"},
            {"path": main + os.sep, "root_id": "CCCC0003", "state": "ok"}]
        srt = PM.scan_roots(cfg)
        ok(srt == [(main, ""), (X, "AAAA0001"), (Y, "AAAA0001-2")]
           and PM.read_only_root_of(os.path.join(Y, "Payloads", "x.elf")) == Y
           and PM.read_only_root_of(os.path.join(main, "Payloads")) == ""
           and PM.read_only_root_of(Z) == "",
           "C5 scan_roots: only roots in state ok, the main folder never twice, one id per "
           "folder - and those are the read-only ones", repr(srt))
    finally:
        PF.payload_roots = _real_pr
        PM.scan_roots({})                       # forget the temporary roots
        shutil.rmtree(tmp, ignore_errors=True)


def _w2a_superseded(PM):
    """CONTRACT C5/F6: mark_superseded is a TOTAL order - one item whatever the input order, the
    drives' ids or letters; a version that cannot be read never decides; the losers say have: false."""
    import itertools

    def _row(path, ver, sha, rid=""):
        # (recognised by a marker: only what is proven to be one item is folded)
        r = {"id": "x", "platform": "PS5", "kind": "payload", "path": path, "version": ver,
             "identified_by": "content", "sha256": sha, "have": True}
        if rid:
            r["root_id"] = rid
        return r

    def _winners(rows):
        """The set of items mark_superseded picks over every input order of `rows`."""
        out = set()
        for perm in itertools.permutations(range(len(rows))):
            its = [dict(rows[i]) for i in perm]
            PM.mark_superseded(its)
            out.add(tuple(sorted(i["path"] for i in its if not i.get("superseded"))))
        return out
    # main 1.2, D: a copy whose version is not readable, E: 1.3 - pairwise "cannot tell, so the
    # main root" made a cycle (main < D < E < main) and the input order picked the item.
    three = [_row("main/x.elf", "1.2", "aa"), _row("d/x.elf", "", "bb", "DDDD0001"),
             _row("e/x.elf", "1.3", "cc", "EEEE0002")]
    w1 = _winners(three)
    ok(w1 == {("e/x.elf",)},
       "C5 superseded: a copy whose version cannot be read never decides - the newest readable "
       "version is the item in every input order", repr(sorted(w1)))
    w2 = _winners([_row("d/x.elf", "", "aa", "DDDD0001"), _row("main/x.elf", "", "zz"),
                   _row("e/x.elf", "alpha", "bb", "EEEE0002")])
    w3 = _winners([_row("d/x.elf", "beta", "bb", "DDDD0001"), _row("e/x.elf", "", "aa", "EEEE0002")])
    ok(w2 == {("main/x.elf",)} and w3 == {("e/x.elf",)},
       "C5 superseded: with no readable version anywhere - the main root's copy, then the lower "
       "sha256", repr((sorted(w2), sorted(w3))))
    # The same version on two OTHER drives: the drive whose id (or letter) sorts first is no reason.
    other = [_row("a/x.elf", "1.3", "bb", "AAAA0001"), _row("b/x.elf", "1.3", "aa", "BBBB0002")]
    w4 = _winners(other)
    w5 = _winners(other + [_row("main/x.elf", "v1.3.0", "ff")])
    ok(w4 == {("b/x.elf",)} and w5 == {("main/x.elf",)},
       "C5 superseded: the same version on two other drives - the lower sha256 is the item, never "
       "the drive's id or letter (and the main root's copy before both)",
       repr((sorted(w4), sorted(w5))))
    # An app FOLDER has no sha256, and its copies on two other drives share one relative path: the
    # sha256 and the path tie, so the input order (pcfolders' drive-letter order) picked the item.
    # The drive's volume serial (root_id) is the last key - a letter change does not move it.
    fold = []
    for rid, size in (("BBBB0002", 406), ("AAAA0001", 306)):
        fold.append({"id": "RETR00001", "platform": "PS5", "kind": "homebrew", "shape": "folder",
                     "path": "Homebrews/PS5/Retro/RETR00001", "version": "01.000.000",
                     "title_id": "RETR00001", "size": size, "have": True, "root_id": rid})
    wf = set()
    for perm in itertools.permutations(range(len(fold))):
        its = [dict(fold[i]) for i in perm]
        PM.mark_superseded(its)
        wf.add(tuple(sorted(i["root_id"] for i in its if not i.get("superseded"))))
    ok(wf == {("AAAA0001",)},
       "C5 superseded: the same app folder (no sha256, one path) on two other drives - one item in "
       "every input order, chosen by the drive's serial", repr(sorted(wf)))
    rows = [dict(r) for r in three]
    PM.mark_superseded(rows)
    ok([r.get("have") for r in rows] == [False, False, True]
       and [bool(r.get("superseded")) for r in rows] == [True, True, False],
       "C5 superseded: a superseded copy says have: false - no lane may use its bytes - and the "
       "item keeps have: true", repr([(r["path"], r.get("have"), r.get("superseded")) for r in rows]))


def _w2a_c5_letters(PM):
    """CONTRACT C5 through the real live_catalog: the main root and two other drives, in both
    letter orders - the item is the same copy whichever drive pcfolders lists first."""
    import pcfolders as PF
    tmp = tempfile.mkdtemp(prefix="pms-c5l-")
    _real_pr = PF.payload_roots
    try:
        main = os.path.join(tmp, "C", "Mutant Shop")
        d1 = os.path.join(tmp, "D1", "Mutant Shop")
        d2 = os.path.join(tmp, "D2", "Mutant Shop")
        web = os.path.join(tmp, "web")
        _w2a_put(web, "assets/" + PM.CATALOG_NAME,
                 json.dumps({"schema": 1, "curated": _W2A_CUR, "items": []}).encode("utf-8"))
        _w2a_put(main, "Payloads/PS5/FTP X/ftpx.elf", _w2a_elf("TST-FTPX-MARK TST-FTPX v1.2"))
        v13 = _w2a_elf("TST-FTPX-MARK TST-FTPX v1.3")
        _w2a_put(d1, "Payloads/PS5/FTP X/ftpx.elf", v13)
        # The version-less copy hashes LOWER than v1.3's, on purpose: a rule that let it compete
        # with the newest version would pick it by sha256 - so this check cannot pass by luck.
        k = 0
        while True:
            nov = _w2a_elf("TST-FTPX-MARK a build whose version is not in it %d" % k)
            if hashlib.sha256(nov).hexdigest() < hashlib.sha256(v13).hexdigest():
                break
            k += 1
        _w2a_put(d2, "Payloads/PS5/FTP X/ftpx.elf", nov)
        # dnsx v2.0 on both other drives: the copy with the LOWER sha256 goes on the drive whose
        # serial sorts LAST, so neither "the first drive" nor "the lower id" can pass for sha256.
        c1 = _w2a_elf("TST-DNSX-MARK TST-DNSX v2.0 one")
        c2 = _w2a_elf("TST-DNSX-MARK TST-DNSX v2.0 two")
        lo, hi = sorted((c1, c2), key=lambda b: hashlib.sha256(b).hexdigest())
        _w2a_put(d1, "Payloads/PS5/DNS X/dnsx.elf", hi)
        _w2a_put(d2, "Payloads/PS5/DNS X/dnsx.elf", lo)
        lo_sha = hashlib.sha256(lo).hexdigest()
        # One app FOLDER, one version, on both other drives, two different trees: no sha256 and one
        # relative path, so only the drive's serial can keep the item on one drive.
        for droot, extra in ((d1, b"a" * 100), (d2, b"b" * 200)):
            base = "Homebrews/PS5/Retro/RETR00001/"
            _w2a_put(droot, base + "eboot.bin", b"\x7fELF" + b"\x00" * 60)
            _w2a_put(droot, base + "data.bin", extra)
            _w2a_put(droot, base + "sce_sys/param.json", json.dumps({
                "titleId": "RETR00001", "contentVersion": "01.000.000", "localizedParameters": {
                    "defaultLanguage": "en-US", "en-US": {"titleName": "Retro"}}}).encode("utf-8"))
        cfg = {"payloads": {"root": main}}
        got = []
        for l1, l2 in (("D:", "E:"), ("F:", "E:")):
            drives = [{"letter": l1, "serial": "AAAA0001", "type": "fixed", "label": "One",
                       "state": "ok", "payload_folder": d1, "folder": ""},
                      {"letter": l2, "serial": "BBBB0002", "type": "fixed", "label": "Two",
                       "state": "ok", "payload_folder": d2, "folder": ""}]
            PF.payload_roots = (lambda cfg=None, drives=None, fs=None, _d=drives:
                                _real_pr(cfg, drives=_d, fs=fs))
            PM._live["sig"] = None
            cat, _sig = PM.live_catalog(cfg, web)
            its = cat.get("items") or []
            fx = [i for i in its if i.get("id") == "ftpx" and not i.get("superseded")]
            dx = [i for i in its if i.get("id") == "dnsx" and not i.get("superseded")]
            rx = [i for i in its if i.get("title_id") == "RETR00001"]
            got.append(([(i.get("root_id"), i.get("version")) for i in fx],
                        [(i.get("root_id"), i.get("sha256")) for i in dx],
                        sorted((i.get("root_id"), i.get("shape"), bool(i.get("superseded")))
                               for i in rx)))
        ok(all(g[0] == [("AAAA0001", "1.3")] for g in got) and len(got) == 2,
           "C5 superseded (three roots, both letter orders): the newest readable version is the "
           "item - a copy whose version cannot be read never decides", repr(got)[:400])
        ok(all(g[1] == [("BBBB0002", lo_sha)] for g in got) and len(got) == 2,
           "C5 superseded (both letter orders): the same version on two other drives - the lower "
           "sha256 is the item whichever drive is listed first", repr(got)[:400])
        ok(all(g[2] == [("AAAA0001", "folder", False), ("BBBB0002", "folder", True)] for g in got)
           and len(got) == 2,
           "C5 superseded (both letter orders): the same app folder on two other drives is the item "
           "on one drive whichever drive is listed first", repr([g[2] for g in got]))
    finally:
        PF.payload_roots = _real_pr
        PM.scan_roots({})                       # forget the temporary roots
        shutil.rmtree(tmp, ignore_errors=True)


def _w2a_c5_swap(PM):
    """CONTRACT C5: two drives swap letters between two looks. Until the next look the root map is
    stale, and another drive's file (or app folder) at an item's path is not that item."""
    import time
    import pcfolders as PF
    tmp = tempfile.mkdtemp(prefix="pms-c5s-")
    _real_pr = PF.payload_roots
    try:
        main = os.path.join(tmp, "C", "Mutant Shop")
        qa = os.path.join(tmp, "Q", "Mutant Shop")         # drive A, on Q:
        rb = os.path.join(tmp, "R", "Mutant Shop")         # drive B, on R:
        web = os.path.join(tmp, "web")
        _w2a_put(web, "assets/" + PM.CATALOG_NAME,
                 json.dumps({"schema": 1, "curated": _W2A_CUR, "items": []}).encode("utf-8"))
        _w2a_put(main, "Payloads/PS5/Other/o.elf", _w2a_elf("other thing"))
        # The same size on both drives, so the size alone cannot tell them apart.
        _w2a_put(qa, "Payloads/PS5/FTP X/ftpx.elf", _w2a_elf("TST-FTPX-MARK TST-FTPX v1.3 driveA"))
        _w2a_put(rb, "Payloads/PS5/FTP X/ftpx.elf", _w2a_elf("TST-FTPX-MARK TST-FTPX v1.1 driveB"))

        def _app(root, rel, tid, ver, extra=b""):
            d = os.path.join(root, *rel.split("/"))
            _w2a_put(d, "eboot.bin", b"\x00" * 16)
            if extra:
                _w2a_put(d, "more.bin", extra)
            _w2a_put(d, "sce_sys/param.json", json.dumps({
                "titleId": tid, "contentId": "UP9999-%s_00-EMU0000000000000" % tid,
                "contentVersion": ver, "localizedParameters": {
                    "defaultLanguage": "en-US", "en-US": {"titleName": "Emu"}}}).encode("utf-8"))
            return d
        # Emu: one title id on both drives, B's tree is bigger. Emu2: the same size on both, B's
        # folder holds ANOTHER title id - each tells the two apart by one fact only.
        apps = [_app(qa, "Homebrews/PS5/Emu/PPSA99999", "PPSA99999", "01.100.000"),
                _app(rb, "Homebrews/PS5/Emu/PPSA99999", "PPSA99999", "01.000.000", b"12345"),
                _app(qa, "Homebrews/PS5/Emu2/APPA00001", "APPA00001", "01.000.000"),
                _app(rb, "Homebrews/PS5/Emu2/APPA00001", "APPB00002", "01.000.000")]
        # Distinct modification times: a copy on another drive is another file, written at another
        # moment (sha256_cached and dir_stats trust a path whose size and mtime stand still).
        now = int(time.time())
        for k, base in ((1000, qa), (2000, rb)):
            for dp, _dn, fn in os.walk(base):
                for f in fn:
                    os.utime(os.path.join(dp, f), (now - k, now - k))
        for k, d in zip((1000, 2000, 1000, 2000), apps):
            os.utime(d, (now - k, now - k))
        cfg = {"payloads": {"root": main}}
        A = {"letter": "Q:", "serial": "AAAA0001", "type": "removable", "label": "A", "state": "ok",
             "payload_folder": qa, "folder": ""}
        B = {"letter": "R:", "serial": "BBBB0002", "type": "removable", "label": "B", "state": "ok",
             "payload_folder": rb, "folder": ""}
        use = [[A, B]]
        PF.payload_roots = lambda cfg=None, drives=None, fs=None: _real_pr(cfg, drives=use[0], fs=fs)
        PM._live["sig"] = None
        cat, _sig = PM.live_catalog(cfg, web)

        def _mine(c, ident):
            return [i for i in c.get("items") or [] if i.get("id") == ident
                    and i.get("root_id") == "AAAA0001" and not i.get("superseded")]
        af, ae, ae2 = _mine(cat, "ftpx"), _mine(cat, "PPSA99999"), _mine(cat, "APPA00001")
        lp0 = [PM.local_path(cfg, x[0]) if x else None for x in (af, ae, ae2)]
        # the letters swap: A is on R: now, B on Q: (the two folders change places on disk)
        swp = os.path.join(tmp, "swap")
        os.rename(os.path.join(tmp, "Q"), swp)
        os.rename(os.path.join(tmp, "R"), os.path.join(tmp, "Q"))
        os.rename(swp, os.path.join(tmp, "R"))
        use[0] = [dict(A, letter="R:", payload_folder=rb), dict(B, letter="Q:", payload_folder=qa)]
        lp1 = [PM.local_path(cfg, x[0]) if x else "no item" for x in (af, ae, ae2)]
        ok(bool(af) and lp0[0] == os.path.join(qa, "Payloads", "PS5", "FTP X", "ftpx.elf")
           and lp1[0] is None,
           "C5 letters swapped: the other drive's file at an item's path is not served under that "
           "item (no local path until the next look)", repr((lp0, lp1)))
        ok(bool(ae) and bool(ae2) and lp0[1] and lp0[2] and lp1[1] is None and lp1[2] is None,
           "C5 letters swapped: ...nor the other drive's app folder - a bigger tree, or another "
           "title id", repr((lp0, lp1)))
        PM._live["sig"] = None
        cat2, _sig2 = PM.live_catalog(cfg, web)
        af2 = _mine(cat2, "ftpx")
        p2 = PM.local_path(cfg, af2[0]) if af2 else None
        with io.open(p2 or os.devnull, "rb") as f:
            b2 = f.read()
        ok(p2 == os.path.join(rb, "Payloads", "PS5", "FTP X", "ftpx.elf") and b"driveA" in b2
           and af2[0].get("version") == "1.3",
           "C5 letters swapped: after the next look the item is served from its own drive again",
           repr(p2))
    finally:
        PF.payload_roots = _real_pr
        PM.scan_roots({})                       # forget the temporary roots
        shutil.rmtree(tmp, ignore_errors=True)


def w2a_checks(PM):
    """Every A10/C7/C5/F6 check, on module PM (the real payloads, or an in-memory perturbed copy)."""
    _w2a_a10(PM)
    _w2a_c7(PM)
    _w2a_c5(PM)
    _w2a_superseded(PM)
    _w2a_c5_letters(PM)
    _w2a_c5_swap(PM)


# NO WORK-WAVE LABEL IN THIS FILE (R6): a check name, a comment or a PERTURBED line names the feature
# (A10, C5, C7, F2, F6...), never the wave of work that wrote it - check names are printed, and this
# file goes to GitHub. Run by main(); `--perturb-folders` puts the one label this rule removed
# back into a copy of this file's text and requires the check to see it.
# PERTURBED: the A10 star check's name names the wave that owns the fold again -> R6: no check name, comment or PERTURBED line in this file names a work wave
_WAVE_LABEL_RX = re.compile(r"\bW[0-9][a-z]?\b")
_WAVE_LABEL_FIXED = "(the fold is F2's)"


def _wave_labels(text=None):
    """The lines of tools/test_payloads.py (or of `text`) that name a work wave."""
    if text is None:
        text = io.open(os.path.abspath(__file__), encoding="utf-8").read()
    return [ln.strip() for ln in text.splitlines() if _WAVE_LABEL_RX.search(ln)]


def _wave_label_check(text=None):
    hits = _wave_labels(text)
    ok(not hits,
       "R6: no check name, comment or PERTURBED line in this file names a work wave - the feature "
       "names it", repr(hits[:3]))


# (label, the exact text of companion/payloads.py, its broken replacement, the check that must go red)
_W2A_PERTURBATIONS = (
    ("A10 read_pkg reads only CNT",
     "        return pkg_meta.parse_pkg(path)\n",
     "        return pkg_meta.parse_pkg(path) if io.open(path, \"rb\").read(4) == b\"\\x7fCNT\" "
     "else None\n",
     "A10 scan: the PS5 app package is read through pkg_meta"),
    ("A10 param_json_in always asked",
     "            pj = None if m else param_json_in(p)",
     "            pj = param_json_in(p)",
     "A10: param_json_in is a fallback only"),
    ("A10 FILE_MAGIC without LIH",
     "    \".pkg\": (b\"\\x7fCNT\", b\"\\x7fFIH\", b\"\\x7fLIH\"),",
     "    \".pkg\": (b\"\\x7fCNT\", b\"\\x7fFIH\"),",
     "A10: a download named .pkg may be a PS5 update"),
    ("A10 the header's platform",
     "                \"id\": tid or gslug, \"kind\": kind, \"platform\": plat, \"group\": group,\n"
     "                \"shape\": \"pkg\",",
     "                \"id\": tid or gslug, \"kind\": kind, \"platform\": m.get(\"platform\") or plat,"
     " \"group\": group,\n                \"shape\": \"pkg\",",
     "A10 platform: a CNT homebrew with a non-PPSA id takes its console from its folder"),
    ("C7 source_root is DEFAULT_SRC",
     "    return pcfolders.payload_root(cfg)",
     "    return DEFAULT_SRC",
     "C7 source_root is pcfolders.payload_root"),
    ("C7 SOURCE_LAYOUT without Game Mods",
     "                      for top in (\"Payloads\", \"Homebrews\", GAME_MODS)",
     "                      for top in (\"Payloads\", \"Homebrews\")",
     "C7 SOURCE_LAYOUT is Payloads, Homebrews and Game Mods"),
    ("C7 Game Mods in a legacy folder",
     "    if name == pcfolders.LEGACY_PAYLOADS.lower():",
     "    if False:",
     "C7: a 3.99.5 payloads folder gets no Game Mods"),
    ("C7 scan skips Game Mods",
     "        base = os.path.join(src, GAME_MODS, plat)",
     "        base = os.path.join(src, \"No Game Mods\", plat)",
     "C7: every folder the layout makes is one scan() reads"),
    ("F6 group always the game",
     "    group = folder or game\n",
     "    group = game\n",
     "F6 Game Mods: the item folder is its group"),
    ("F6 no title ids",
     "        it[\"game\"] = {\"name\": game, \"folder\": game, \"title_ids\": tids}",
     "        it[\"game\"] = {\"name\": game, \"folder\": game, \"title_ids\": []}",
     "F6 Game Mods: the item folder is its group"),
    ("F6 any release note believed",
     "        if doc.get(\"tag\") and (not named or named.lower() == low):",
     "        if doc.get(\"tag\"):",
     "F6 Game Mods: a release note naming another file"),
    ("F6 every file listed",
     "    if _working_name(low) or not (low.endswith(\".elf\") or is_bin) or not os.path.isfile(p):",
     "    if _working_name(low) or not os.path.isfile(p):",
     "F6 Game Mods: .elf files at the two depths"),
    ("F6 a mod without its game",
     "        it[\"_mod\"] = (game.lower(), folder.lower(), _ms,",
     "        it[\"_mod\"] = (\"\", folder.lower(), _ms,",
     "F6 Game Mods: two games' files of one name are two items"),
    ("F6 a mod keeps its spelling",
     "        _ms = _mod_stem(name)\n",
     "        _ms = proc_stem(name)\n",
     "F6 Game Mods: every copy and version of one unmarked mod is one item"),
    ("F6 a Windows copy suffix kept",
     "        m = _MOD_TAIL_RE.sub(\"\", _COPY_RE.sub(\"\", n).rstrip()).rstrip()",
     "        m = _MOD_TAIL_RE.sub(\"\", n).rstrip()",
     "F6 Game Mods: every copy and version of one unmarked mod is one item"),
    ("C7 folder_sig without Game Mods",
     "    gm = os.path.join(root, GAME_MODS)",
     "    gm = os.path.join(root, \"No Game Mods\")",
     "C7 folder_sig: a mod added beside the game folder"),
    ("C7 folder_sig skips item folders",
     "                try:\n                    inner = sorted(os.listdir(p))",
     "                try:\n                    inner = []",
     "C7 folder_sig: a mod replaced inside its item folder"),
    ("C7 source_name is the folder's name",
     "    return _catalog_doc(_catalog_items(_scan_root(src, curated), curated, known), curated)",
     "    return dict(_catalog_doc(_catalog_items(_scan_root(src, curated), curated, known), "
     "curated), source_name=os.path.basename(src.rstrip(\"\\\\/\")))",
     "C7: the catalogue is identical under either folder name"),
    ("C7 offers first",
     "    return held + offers\n",
     "    return offers + held\n",
     "C7: one folder in, build() makes 3.99.5's catalogue"),
    ("C5 item_root ignores root_id",
     "    if not rid:\n        return source_root(cfg)\n    return _root_path(cfg, rid)",
     "    return source_root(cfg)",
     "C5: local_path joins root_id's folder"),
    # TWO GUARDS, BROKEN TOGETHER: _root_path answers "" for a drive that has gone, and the bytes
    # check (_still_the_scanned) refuses the main folder's different file at that path - either one
    # alone keeps this check green, so the perturbation takes both away (a tuple = several edits).
    ("C5 a gone drive's item read from the main folder, its bytes unchecked",
     ("    return _root_path(cfg, rid)\n",
      "        if os.path.exists(p) and (not (item or {}).get(\"root_id\") or _still_the_scanned(p, item)):"),
     ("    return _root_path(cfg, rid) or source_root(cfg)\n",
      "        if os.path.exists(p):"),
     "C5: an item of a drive that has gone has no local path"),
    ("C5 no other drive scanned",
     "    extras = scan_roots(cfg)[1:]",
     "    extras = []",
     "C5: another drive's item carries root_id"),
    ("C5 no root_id",
     "    if rid:\n        for it in items:\n            it[\"root_id\"] = rid",
     "    if False:\n        for it in items:\n            it[\"root_id\"] = rid",
     "C5: another drive's item carries root_id"),
    ("C5 the older version wins",
     "    top = max(ranks)\n",
     "    top = min(ranks)\n",
     "C5 superseded: the newer copy on another drive is the item"),
    ("C5 another drive preferred",
     "                1 if it.get(\"root_id\") else 0,\n                str(it.get(\"sha256\")",
     "                0 if it.get(\"root_id\") else 1,\n                str(it.get(\"sha256\")",
     "C5 superseded: the same version on two drives"),
    ("C5 sha tie-break reversed",
     "                str(it.get(\"sha256\") or \"\"), str(it.get(\"path\") or \"\"), str(it.get(\"root_id\") or \"\"))\n    best",
     "                \"\".join(chr(255 - ord(c)) for c in str(it.get(\"sha256\") or \"\")), str(it.get(\"path\") or \"\"),"
     " str(it.get(\"root_id\") or \"\"))\n    best",
     "C5 superseded: two files of one item in one folder tree"),
    ("C5 an app folder's copies tie on the drive letter",
     "                str(it.get(\"sha256\") or \"\"), str(it.get(\"path\") or \"\"), str(it.get(\"root_id\") or \"\"))\n    best",
     "                str(it.get(\"sha256\") or \"\"), str(it.get(\"path\") or \"\"), \"\")\n    best",
     "C5 superseded: the same app folder (no sha256, one path) on two other drives"),
    ("C5 an app folder's copies tie on the drive letter in the live look",
     "                str(it.get(\"sha256\") or \"\"), str(it.get(\"path\") or \"\"), str(it.get(\"root_id\") or \"\"))\n    best",
     "                str(it.get(\"sha256\") or \"\"), str(it.get(\"path\") or \"\"), \"\")\n    best",
     "C5 superseded (both letter orders): the same app folder on two other drives"),
    ("C5 an unreadable version stands between two",
     "    best = min((it for it, r in zip(its, ranks) if r == top), key=order)\n",
     "    best = min((it for it, r in zip(its, ranks) if r == top or not r), key=order)\n",
     "C5 superseded: a copy whose version cannot be read never decides"),
    ("C5 the unreadable version wins in the live look",
     "    best = min((it for it, r in zip(its, ranks) if r == top), key=order)\n",
     "    best = min((it for it, r in zip(its, ranks) if r == top or not r), key=order)\n",
     "C5 superseded (three roots, both letter orders): the newest readable version is the item"),
    ("C5 a drive's id before sha256",
     "                1 if it.get(\"root_id\") else 0,\n                str(it.get(\"sha256\")",
     "                str(it.get(\"root_id\") or \"\"),\n                str(it.get(\"sha256\")",
     "C5 superseded: the same version on two other drives - the lower sha256 is the item"),
    ("C5 a drive's id before sha256 in the live look",
     "                1 if it.get(\"root_id\") else 0,\n                str(it.get(\"sha256\")",
     "                str(it.get(\"root_id\") or \"\"),\n                str(it.get(\"sha256\")",
     "C5 superseded (both letter orders): the same version on two other drives"),
    ("C5 a superseded copy keeps have",
     "                it[\"superseded\"] = True\n                it[\"have\"] = False\n",
     "                it[\"superseded\"] = True\n",
     "C5 superseded: a superseded copy says have: false"),
    ("C5 a superseded live row keeps have",
     "                it[\"superseded\"] = True\n                it[\"have\"] = False\n",
     "                it[\"superseded\"] = True\n",
     "C5: ...and the live catalogue says have: false for it"),
    ("C5 local_path trusts the stale root map",
     "        if os.path.exists(p) and (not (item or {}).get(\"root_id\") or _still_the_scanned(p, item)):",
     "        if os.path.exists(p):",
     "C5 letters swapped: the other drive's file at an item's path is not served"),
    ("C5 another drive's sha256 not compared",
     "        return not sha or sha256_cached(p) == sha",
     "        return True",
     "C5 letters swapped: the other drive's file at an item's path is not served"),
    ("C5 another drive's app folder size not compared",
     "            return want is None or dir_stats(p)[1] == int(want or 0)",
     "            return True",
     "C5 letters swapped: ...nor the other drive's app folder"),
    ("C5 another drive's app folder title id not compared",
     "            if tid and (pj.get(\"titleId\") or os.path.basename(p) or \"\").strip() != tid:",
     "            if False:",
     "C5 letters swapped: ...nor the other drive's app folder"),
    ("C5 a superseded copy is servable",
     "    if (item or {}).get(\"superseded\"):\n        return None\n    rel = (item or {}).get(\"path\")",
     "    rel = (item or {}).get(\"path\")",
     "C5: registering every row in catalogue order serves the item"),
    ("C5 offers of the main root only",
     "    offers = available_items(curated, scanned)",
     "    offers = available_items(curated, [i for i in scanned if not i.get(\"root_id\")])",
     "C5: a program held only on another drive is here"),
    ("C5 counts count copies",
     "        if it.get(\"superseded\"):\n            continue                    # a second file",
     "        if False:\n            continue                    # a second file",
     "C5: counts count items"),
    ("C5 sig without the drives",
     "            sig += \"|%s:%s\" % (_rid, folder_sig(_p))",
     "            pass",
     "C5: a drive unplugged changes the answer"),
    ("C5 sig not stable",
     "            sig += \"|%s:%s\" % (_rid, folder_sig(_p))",
     "            sig += \"|%s:%s:%r\" % (_rid, folder_sig(_p), time.time())",
     "C5: ...and plugged back in, the same answer as before"),
    ("C5 an unreadable drive fails the look",
     "            scanned.extend(_scan_root(_p, curated, _rid))\n        except Exception as e:",
     "            scanned.extend(_scan_root(_p, curated, _rid))\n        except ZeroDivisionError as e:",
     "C5: a drive that cannot be read is left out"),
    ("C5 unpack in place on another drive",
     "    if on_other_drive:\n        gdir = write_folder(cfg, item)\n",
     "    if False:\n        gdir = write_folder(cfg, item)\n",
     "C5 read only: an archive on another drive is opened into the main folder"),
    ("C5 the archive renamed on another drive",
     "        if not on_other_drive:\n            if os.path.exists(kept):",
     "        if True:\n            if os.path.exists(kept):",
     "C5 read only: another drive's folder is exactly as it was"),
    ("C5 release note into another drive",
     "    if _read_only_refused(os.path.join(folder, RELEASE_NOTE), \"write\"):\n        return False",
     "    if False:\n        return False",
     "C5 read only: the release note and the helpers note"),
    ("C5 helpers note into another drive",
     "    if _read_only_refused(os.path.join(folder, HELPERS_NOTE), \"write\"):      # CONTRACT C5",
     "    if False:      # CONTRACT C5",
     "C5 read only: the release note and the helpers note"),
    ("C5 a switched-off drive kept",
     "        if not rid or not path or (r or {}).get(\"state\") != \"ok\":",
     "        if not rid or not path:",
     "C5 scan_roots: only roots in state ok"),
    ("C5 one id for two roots",
     "        while rid in seen:",
     "        while False:",
     "C5 scan_roots: only roots in state ok"),
    ("C5 extras_for reads the main folder",
     "    root = item_root(cfg, item)               # its own drive's folder when it is held there (C5)",
     "    root = source_root(cfg)",
     "C5: the extras beside an app on another drive are read there"),
)


def perturb_w2a():
    """Each perturbation on an in-memory copy of companion/payloads.py: its named check goes red."""
    import types
    global fails, n
    path = os.path.join(ROOT, "companion", "payloads.py")
    src = io.open(path, encoding="utf-8").read()
    bad = []
    saved = (fails, n)
    for label, old, new, check in _W2A_PERTURBATIONS:
        # A TUPLE IS SEVERAL EDITS MADE TOGETHER (two guards of one rule); each must match once.
        pairs = list(zip(old, new)) if isinstance(old, tuple) else [(old, new)]
        cnts = [src.count(o) for o, _nw in pairs]
        if cnts != [1] * len(pairs) or (isinstance(old, tuple) and len(old) != len(new)):
            bad.append("%s: the replacement matched %r times (each must match once)" % (label, cnts))
            continue
        psrc = src
        for o, nw in pairs:
            psrc = psrc.replace(o, nw)
        mod = types.ModuleType("payloads_w2a_%d" % len(bad))
        mod.__file__ = path
        try:
            exec(compile(psrc, path, "exec"), mod.__dict__)
        except Exception as e:
            bad.append("%s: the perturbed module did not load (%r)" % (label, e))
            continue
        fails, n = [], 0
        try:
            w2a_checks(mod)
        except Exception as e:
            fails.append("raised %r" % e)
        red = [f for f in fails if check in f]
        print("  %-40s %s (%d red)" % (label, "RED" if red else "STILL GREEN", len(fails)))
        if not red:
            bad.append("%s: '%s' did not go red (%s)" % (label, check, "; ".join(fails[:3])))
    fails, n = [], 0
    w2a_checks(P)
    _wave_label_check()
    clean = list(fails)
    fails, n = saved
    if clean:
        bad.append("the real module is not green: %s" % "; ".join(clean[:5]))
    # The wave-label check (R6), on this file's text with the label it removed put back in memory.
    own = io.open(os.path.abspath(__file__), encoding="utf-8").read()
    fails, n = [], 0
    if own.count(_WAVE_LABEL_FIXED) == 2:       # the check's name, and the constant above
        _wave_label_check(own.replace(_WAVE_LABEL_FIXED, "(the fold is %s's, F2)" % ("W" + "4"), 1))
        red = [f for f in fails if "R6: no check name, comment or PERTURBED line" in f]
        print("  %-40s %s (%d red)" % ("R6 a wave label back in a check name",
                                       "RED" if red else "STILL GREEN", len(fails)))
        if not red:
            bad.append("R6 a wave label back in a check name: the label check did not go red")
    else:
        bad.append("R6 a wave label back in a check name: the fixed name occurs %d times (2 expected)"
                   % own.count(_WAVE_LABEL_FIXED))
    fails, n = saved
    # every perturbation is recorded in the header, and nothing is recorded that is not run
    hdr = io.open(os.path.abspath(__file__), encoding="utf-8").read()
    hdr = hdr.split("_W2A_CUR = {", 1)[0].rsplit("# 4.0.0 PAYLOAD FOLDERS", 1)[-1]
    recorded = len(re.findall(r"^# PERTURBED: ", hdr, re.M))
    if recorded != len(_W2A_PERTURBATIONS):
        bad.append("%d '# PERTURBED:' lines for %d perturbations" % (recorded,
                                                                     len(_W2A_PERTURBATIONS)))
    print("perturb (A10, C5, C7, F6): %s (%d perturbations)" % ("FAIL" if bad else "OK",
                                                                 len(_W2A_PERTURBATIONS)))
    for b in bad:
        print("   %s" % b)
    return 1 if bad else 0




# =================================================================================================
# 4.0.0 "ADD A FILE FROM THIS DEVICE" (CONTRACT F6, AR34: POST /api/payloads/add) - companion/server.py
# =================================================================================================
# Run by main() on the real server module, and by `--perturb-add` on in-memory copies of
# companion/server.py with one behaviour broken each: every perturbation must turn its named check red
# and asserts that its own replacement matched exactly once (nothing on disk is changed; the copies
# load from a temporary folder). Everything runs on a fake system drive inside the temporary folder
# (PMS_SYSTEM_DRIVE + PMS_ALLOW_MIGRATION, as the folder tests do) in three shapes: the merged Mutant
# Shop tree; the payloads still waiting in their 3.99.5 folder (its move deferred); the main drive's
# own move still waiting. The route's raw body is handed to the handler in process; one 300 MiB body
# goes through a real socket.
#
# PERTURBED: the route reads its body through _body() (the JSON reader) -> F6 add: an unmarked ELF named for a game lands in Game Mods/PS5/GTA 6 (merged tree)
# PERTURBED: the classification of the first bytes skipped (every file stored) -> F6 add: firmware, a Windows program, archives, a plugin, a program for another machine and an unknown file are refused before anything is stored
# PERTURBED: the first bytes classified only after the whole body was read -> F6 add: a refusal is decided from the first 0x10560 bytes - before the rest is read
# PERTURBED: a game's mod put into the 3.99.5 payload folder while its move waits -> F6 add: while the payloads wait in their 3.99.5 folder, a game's mod goes to the main Mutant Shop's Game Mods - never inside the 3.99.5 folder - and the panel lists it there
# PERTURBED: the main drive's waiting move ignored (the new folder made) -> F6 add: while the main drive's own move waits, a game's mod is refused with the Finish moving sentence and nothing is made
# PERTURBED: a file of that name replaced -> F6 add: never over another file - the same bytes are already there, a different file of that name is refused and kept
# PERTURBED: the same bytes stored again as a refusal -> F6 add: never over another file - the same bytes are already there, a different file of that name is refused and kept
# PERTURBED: a broken upload keeps its .part -> F6 add: a body cut short is refused and leaves no .part
# PERTURBED: ?path= taken from any address -> F6 add: ?path= copies a file of this PC only for 127.0.0.1
# PERTURBED: the mark not required -> F6 add: the request rules - a mark, a raw body with its length, at most 512 MiB, a plain file name and PS4 or PS5
# PERTURBED: guard_write not asked -> F6 add: a write the guard refuses stores nothing
# PERTURBED: the body held in memory before it is written -> F6 add: a 300 MiB body streams through a real socket with the process's memory growth under 64 MiB
# PERTURBED: a marked game item put in Payloads -> F6 add: a payload a marker names goes to its home - a game item to Game Mods/<plat>/<game folder>, another payload to Payloads/<plat>/<title>
# PERTURBED: a homebrew package filed by its name -> F6 add: a homebrew package whose header names a catalogue homebrew goes to Homebrews/<plat>/<title>; a game package is refused
# PERTURBED: a raw .bin no marker names stored as an unidentified payload -> F6 add: a raw PS4 .bin a marker names goes to Payloads/PS4/<title>; one no marker names is refused (phb_not_runnable) and not stored
# PERTURBED: the .part written outside the destination tree -> F6 add: the file streams into a .part beside where it goes, and is renamed only once it is whole
# PERTURBED: the add route's own origin rule skipped (Origin null let through) -> F6 add: a page that hides its origin (Origin or Referer null) or a cross-site page of no private address stores nothing ...
# PERTURBED: Origin or Referer null not refused (only the cross-site rule kept) -> F6 add: a page that hides its origin (Origin or Referer null) ...
# PERTURBED: a file stored under the name it was sent with -> F6 add: a file is stored under the extension its kind needs (.elf, .pkg) and the panel lists it
# PERTURBED: a name the panel takes for a file in flight stored (.part, .bak) -> F6 add: the request rules
# PERTURBED: a named game wins over the marker's home -> F6 add: a payload a marker names goes to its catalogue home whatever game the request names, and no folder for that game is made
# PERTURBED: ':' allowed in a name (a drive letter, a second stream) -> F6 add: the request rules
# PERTURBED: a trailing dot allowed in a name -> F6 add: the request rules
# PERTURBED: the console's device names CONIN$ / CONOUT$ allowed -> F6 add: the request rules
# PERTURBED: COM0 / LPT0 allowed -> F6 add: the request rules
# PERTURBED: the unmarked answer reads no more of the body -> F6 add: the request rules
# PERTURBED: the destination's own guard not asked -> F6 add: the destination's own guard is asked - refused there, nothing is stored and no .part or folder is left
# PERTURBED: the rename replaces a file that arrived after the check -> F6 add: a file of that name that arrives between the check and the rename is kept - the add is refused, nothing replaced
# PERTURBED: a homebrew filed for a console its entry does not serve -> F6 add: a homebrew's package sent for a console its catalogue entry does not serve is refused, and nothing is stored
# PERTURBED: the .part opened over a file of its name -> F6 add: the .part is a new file of its own - a file already holding its name is left as it was
# PERTURBED: folders a request made left behind -> F6 add: a homebrew's package sent for a console its catalogue entry does not serve is refused, and nothing is stored
# PERTURBED: a big ELF filed unidentified (identity only up to 32 MiB) -> F6 add: a catalogue payload of any size is identified while it streams ...
# PERTURBED: a marker split across two pieces missed -> F6 add: a catalogue payload of any size is identified while it streams ...
# PERTURBED: a long name filed in a shared folder (not shortened) -> F6 add: an unidentified ELF with a long name gets a folder of its own, its name shortened
# PERTURBED: the tail kept between pieces one byte short -> F6 add: the tail kept between pieces is exactly the longest marker less one byte ...
# PERTURBED: the other console's build stored -> F6 add: a payload built for the other console is refused with its own sentence ...
# PERTURBED: a renamed copy of the other console's build stored -> F6 add: a payload built for the other console is refused with its own sentence ...
# PERTURBED: our own build asked by its name alone -> F6 add: a payload built for the other console is refused with its own sentence ...
# PERTURBED: a name with the other console in it refused -> F6 add: ...and a console's own build, and a tool of the user's own with a console in its name, are added
# PERTURBED: the start code not looked for while it streams -> F6 add: ...also under a name that says nothing ...
# PERTURBED: the other console's entry not asked for while it streams -> F6 add: ...also under a name that says nothing ...
# PERTURBED: a raw .bin told by an SDK's line -> F6 add: ...and a console's own build, and a tool of the user's own ...
# PERTURBED: the stored file read again for its console -> F6 add: a 300 MiB body streams through a real socket with the process's memory growth under 64 MiB
# PERTURBED: an ELF that stopped half way stored -> F6 add: an ELF that does not hold all of itself is refused ...
_ADD_CUR = {
    "payloads": {
        "ftpx": {"title": "FTP X", "marker": "TST-FTPX-MARK", "platform": "PS5"},
        "binx": {"title": "BIN X", "marker": "TST-BINX-MARK", "platform": "PS4", "ext": ".bin"},
        "leonidaloader": {"title": "Leonida Menu", "platform": "PS5", "marker": "LeonidaLoader ",
                          "local_only": True,
                          "game": {"name": "Grand Theft Auto VI", "folder": "GTA 6",
                                   "title_ids": ["PPSA38500"], "when": "running"}},
    },
    "homebrews": {
        "APPX00001": {"title": "App X", "platform": "PS5", "ext": ".pkg"},
    },
}
_ADD_MS, _ADD_LP, _ADD_LG = "Mutant Shop", "Mutant Payloads & HomeBrews", "Mutant Games"


def _add_elf(text="", size=4096, etype=3, machine=0x3E):
    import struct
    h = bytearray(64)
    h[0:4], h[4], h[5], h[6] = b"\x7fELF", 2, 1, 1
    struct.pack_into("<HH", h, 0x10, etype, machine)
    body = bytes(h) + text.encode("utf-8")
    pad = bytearray()
    x = 99
    while len(body) + len(pad) < size:
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        pad.append(((x >> 16) & 0xFF) or 1)
    return body + bytes(pad)


class _AddHeaders(dict):
    def get(self, k, d=None):
        for kk, v in self.items():
            if kk.lower() == str(k).lower():
                return v
        return d


class _AddBody(io.BytesIO):
    """The request body; `tell_at_answer` is where the route had read to when it wrote its answer, and
    `on_read(pos)` runs on every read."""
    on_read = None


class _AddOut(io.BytesIO):
    def __init__(self, rf):
        io.BytesIO.__init__(self)
        self.rf, self.at = rf, None

    def write(self, b):
        if self.at is None:
            self.at = self.rf.tell()
        return io.BytesIO.write(self, b)


def _add_post(S, cfg, query, body=b"", headers=None, client="127.0.0.1", on_read=None):
    """(status, answer, the body's file) of one POST /api/payloads/add through Handler._do_POST."""
    h = S.Handler.__new__(S.Handler)
    h.server = types.SimpleNamespace(cfg=cfg)
    h.path = "/api/payloads/add?" + query
    hd = {"Content-Length": str(len(body)), "Content-Type": "application/octet-stream",
          "X-PMS-Request": "1"}
    for k, v in (headers or {}).items():
        if v is None:
            hd.pop(k, None)
        else:
            hd[k] = v
    h.headers = _AddHeaders(hd)
    rf = _AddBody(body)
    if on_read is not None:
        real = rf.read

        def rd(n=-1):
            on_read(rf.tell())
            return real(n)
        rf.read = rd
    h.rfile = rf
    h.wfile = _AddOut(rf)
    st = {}
    h.send_response = lambda code, msg=None: st.__setitem__("code", code)
    h.send_header = lambda *a, **k: None
    h.end_headers = lambda: None
    h.client_address = (client, 50000)
    h._do_POST()
    raw = h.wfile.getvalue()
    try:
        doc = json.loads(raw.decode("utf-8")) if raw else {}
    except ValueError:
        doc = {"_raw": raw[:200]}
    return st.get("code"), doc, rf


def _add_code(S, cfg, query, body=b"", **kw):
    """The status of one POST, or what it raised - a rule broken by a perturbation may make the route
    raise instead of answer, and that must read as a wrong answer, not stop the checks."""
    try:
        return _add_post(S, cfg, query, body, **kw)[0]
    except Exception as e:                                             # noqa: BLE001
        return "raised %s" % type(e).__name__


def _add_free_letter():
    """A drive letter no drive answers to (\"Q:\" ... ), so a drive-relative name can never write a byte."""
    for letter in "QZYXWVUTSRPONMLKJIHG":
        if not os.path.exists(letter + ":\\"):
            return letter + ":"
    return "Q:"


def _add_q(name, plat="PS5", game=None, path=None):
    import urllib.parse as _up
    q = [("name", name), ("platform", plat)]
    if game is not None:
        q.append(("game", game))
    if path is not None:
        q.append(("path", path))
    return _up.urlencode(q)


def _add_tree(root):
    """Every file AND folder under `root` (a folder ends in "/"), so "nothing was stored" also sees a
    folder a request made and left behind."""
    out = []
    for dp, dn, fs in os.walk(root):
        for f in fs:
            out.append(os.path.relpath(os.path.join(dp, f), root).replace("\\", "/"))
        for d in dn:
            out.append(os.path.relpath(os.path.join(dp, d), root).replace("\\", "/") + "/")
    return sorted(out)


class _AddEnv(object):
    """PMS_SYSTEM_DRIVE / PMS_ALLOW_MIGRATION and module attributes for one block; restored after."""

    def __init__(self, fake):
        self.fake, self.saved, self.attrs = fake, {}, []

    def attr(self, obj, name, value):
        self.attrs.append((obj, name, getattr(obj, name)))
        setattr(obj, name, value)
        return self

    def __enter__(self):
        for k, v in (("PMS_SYSTEM_DRIVE", self.fake + os.sep), ("PMS_ALLOW_MIGRATION", "1")):
            self.saved[k] = os.environ.get(k)
            os.environ[k] = v
        return self

    def __exit__(self, *a):
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        for obj, name, value in reversed(self.attrs):
            setattr(obj, name, value)


def _add_shape(base, shape):
    """A fake system drive: "merged" (Mutant Shop with Payloads), "deferred" (Mutant Shop with Games, the
    payloads still in their 3.99.5 folder) or "waits" (only the two 3.99.5 folders)."""
    fake = os.path.join(base, shape, "fakeC")
    if shape == "merged":
        os.makedirs(os.path.join(fake, _ADD_MS, "Payloads", "PS5"))
        os.makedirs(os.path.join(fake, _ADD_MS, "Games", "PS5"))
    elif shape == "deferred":
        os.makedirs(os.path.join(fake, _ADD_MS, "Games", "PS4"))
        os.makedirs(os.path.join(fake, _ADD_LP, "Payloads", "PS5", "grp"))
    else:
        os.makedirs(os.path.join(fake, _ADD_LG, "PS4"))
        os.makedirs(os.path.join(fake, _ADD_LP, "Payloads", "PS5", "grp"))
    return fake


def add_checks(S, label=""):
    """Every F6 add-route check, on server module S (the real one, or an in-memory perturbed copy)."""
    import tempfile as _tf
    PF = S.pcfolders
    PMx = S.payload_engine
    base = _tf.mkdtemp(prefix="pms-payadd-")
    drives = types.SimpleNamespace(drives=lambda: [], left_out=lambda: [], tick=lambda force=False: False,
                                   network_letters=lambda: set(),
                                   report=lambda: {"drives": [], "left_out": []})
    leo = _add_elf("Leonida menu v0.4b ... LeonidaLoader is ready", size=200000)
    leo_unmarked = _add_elf("Leonida menu v0.4b - a mod menu", size=200000)
    try:
        # ---- the merged tree ------------------------------------------------------------------------
        fake = _add_shape(base, "merged")
        cfg = {}
        with _AddEnv(fake).attr(PF, "DRIVES", drives) \
                .attr(S.Handler, "_pl_add_curated", staticmethod(lambda: {"payloads": {}, "homebrews": {}})):
            code, a, _rf = _add_post(S, cfg, _add_q("LeonidaLoader_v0.4b.elf", game="GTA 6"), leo_unmarked)
            want = os.path.join(fake, _ADD_MS, "Game Mods", "PS5", "GTA 6", "LeonidaLoader_v0.4b.elf")
            held = io.open(want, "rb").read() if os.path.isfile(want) else b""
            cat, _sig = PMx.live_catalog(cfg, os.path.join(ROOT, "web"))
            seen = [(i.get("path"), i.get("root_id") or "") for i in cat.get("items") or []
                    if "LeonidaLoader" in str(i.get("path") or "") and i.get("have")]
            ok(code == 200 and a.get("ok") is True and a.get("why") == "phb_add_done"
               and a.get("folder") == "Game Mods/PS5/GTA 6" and held == leo_unmarked
               and a.get("args") == {"name": "LeonidaLoader_v0.4b.elf", "folder": "Game Mods/PS5/GTA 6"}
               and a.get("message") == "LeonidaLoader_v0.4b.elf is now in Game Mods/PS5/GTA 6"
               and not [f for f in _add_tree(fake) if f.endswith(".part")]
               and seen == [("Game Mods/PS5/GTA 6/LeonidaLoader_v0.4b.elf", "")],
               "F6 add: an unmarked ELF named for a game lands in Game Mods/PS5/GTA 6 (merged tree)",
               repr((code, a, seen)))
            # never over another file
            code2, a2, _r2 = _add_post(S, cfg, _add_q("LeonidaLoader_v0.4b.elf", game="GTA 6"), leo_unmarked)
            other = leo_unmarked[:-1] + b"\x02"
            code3, a3, _r3 = _add_post(S, cfg, _add_q("LeonidaLoader_v0.4b.elf", game="GTA 6"), other)
            ok(code2 == 200 and a2.get("already") is True and a2.get("why") == "phb_add_already"
               and a2.get("message") == "LeonidaLoader_v0.4b.elf is already in Game Mods/PS5/GTA 6"
               and code3 == 409 and a3.get("why") == "phb_add_exists" and a3.get("ok") is False
               and io.open(want, "rb").read() == leo_unmarked
               and not [f for f in _add_tree(fake) if f.endswith(".part")],
               "F6 add: never over another file - the same bytes are already there, a different file of "
               "that name is refused and kept", repr((code2, a2.get("why"), code3, a3.get("why"))))
            # an ELF no marker names, no game -> Payloads/PS5/<file stem>
            code4, a4, _r4 = _add_post(S, cfg, _add_q("Some Tool v1.2.elf"), _add_elf("nothing known"))
            ok(code4 == 200 and a4.get("folder") == "Payloads/PS5/Some Tool v1.2"
               and os.path.isfile(os.path.join(fake, _ADD_MS, "Payloads", "PS5", "Some Tool v1.2",
                                               "Some Tool v1.2.elf")),
               "F6 add: an ELF no marker names goes to Payloads/<plat>/<file stem>", repr((code4, a4)))
            # where the .part is while the body streams: in the platform folder of the tree it goes to
            # (Game Mods/PS5), and no folder the request names (Hades) exists until the file is whole and
            # its home is known; then the .part is renamed into it and nothing is left beside
            parts, early = [], []
            pdir = os.path.join(fake, _ADD_MS, "Game Mods", "PS5")
            sdir = os.path.join(pdir, "Hades")

            def look(pos):
                if pos >= 0x10560 and os.path.isdir(pdir):
                    parts.extend(f for f in os.listdir(pdir) if f.endswith(".part"))
                    early.append(os.path.isdir(sdir))
            big = _add_elf("a game's mod", size=(3 << 20) + 5)
            code5, a5, _r5 = _add_post(S, cfg, _add_q("hadesmod.elf", game="Hades"), big, on_read=look)
            ok(code5 == 200 and parts and all(p.startswith("hadesmod.elf.") for p in parts)
               and early and not any(early)
               and os.listdir(sdir) == ["hadesmod.elf"] and not [f for f in os.listdir(pdir) if f.endswith(".part")]
               and io.open(os.path.join(sdir, "hadesmod.elf"), "rb").read() == big,
               "F6 add: the file streams into a .part beside where it goes, and is renamed only once it is "
               "whole", repr((code5, parts[:2], early[:2], os.listdir(sdir) if os.path.isdir(sdir) else None)))
        # identity: markers and packages
        with _AddEnv(fake).attr(PF, "DRIVES", drives).attr(S.Handler, "_pl_add_curated",
                                                            staticmethod(lambda: _ADD_CUR)):
            codeA, aA, _ = _add_post(S, cfg, _add_q("menu-latest.elf"), leo)
            codeB, aB, _ = _add_post(S, cfg, _add_q("ftp-renamed.elf"), _add_elf("xx TST-FTPX-MARK yy"))
            ok(codeA == 200 and aA.get("id") == "leonidaloader" and aA.get("folder") == "Game Mods/PS5/GTA 6"
               and os.path.isfile(os.path.join(fake, _ADD_MS, "Game Mods", "PS5", "GTA 6", "menu-latest.elf"))
               and codeB == 200 and aB.get("id") == "ftpx" and aB.get("folder") == "Payloads/PS5/FTP X"
               and os.path.isfile(os.path.join(fake, _ADD_MS, "Payloads", "PS5", "FTP X", "ftp-renamed.elf")),
               "F6 add: a payload a marker names goes to its home - a game item to Game Mods/<plat>/<game "
               "folder>, another payload to Payloads/<plat>/<title>", repr((codeA, aA, codeB, aB)))
            PB = _w2a_pb()
            app = bytes(PB.fih(title_id="APPX00001", title="App X", content_type=PB.CT_PS5_APP))
            game = bytes(PB.cnt(title="A Game", title_id="CUSA00001"))
            codeC, aC, _ = _add_post(S, cfg, _add_q("anything.pkg"), app)
            before = _add_tree(fake)
            codeD, aD, _ = _add_post(S, cfg, _add_q("A-Game-CUSA00001.pkg", plat="PS4"), game)
            codeE, aE, _ = _add_post(S, cfg, _add_q("app.pkg", plat="PS4"), app)
            after_de = _add_tree(fake)
            before_bin = _add_tree(fake)
            codeF, aF, _ = _add_post(S, cfg, _add_q("stranger.bin", plat="PS4"), b"\x01\x02\x03\x04" * 1000)
            mid_bin = _add_tree(fake)
            codeG, aG, _ = _add_post(S, cfg, _add_q("renamed.bin", plat="PS4"),
                                     b"\x01\x02" * 500 + b"TST-BINX-MARK" + b"\x03\x04" * 500)
            ok(codeF == 422 and aF.get("why") == "phb_not_runnable" and mid_bin == before_bin
               and codeG == 200 and aG.get("id") == "binx" and aG.get("folder") == "Payloads/PS4/BIN X"
               and os.path.isfile(os.path.join(fake, _ADD_MS, "Payloads", "PS4", "BIN X", "renamed.bin")),
               "F6 add: a raw PS4 .bin a marker names goes to Payloads/PS4/<title>; one no marker names is "
               "refused (phb_not_runnable) and not stored", repr((codeF, aF.get("why"), codeG, aG)))
            ok(codeC == 200 and aC.get("id") == "APPX00001" and aC.get("folder") == "Homebrews/PS5/App X"
               and os.path.isfile(os.path.join(fake, _ADD_MS, "Homebrews", "PS5", "App X", "anything.pkg"))
               and codeD == 422 and aD.get("why") == "phb_add_refused" and codeE == 422
               and aE.get("why") == "snd_err_ps5_on_ps4" and after_de == before,
               "F6 add: a homebrew package whose header names a catalogue homebrew goes to "
               "Homebrews/<plat>/<title>; a game package is refused", repr((codeC, aC, codeD, aD, codeE, aE)))
            # refused before anything is stored, with their own sentences
            import zipfile as _zf
            zb = io.BytesIO()
            with _zf.ZipFile(zb, "w") as z:
                z.writestr("a.txt", "x" * 1000)
            cases = [("PS5UPDATE.PUP", b"SCEUF" + b"\x01" * 9000, "send_firmware_refused"),
                     ("tool.exe", b"MZ\x90\x00" + b"\x01" * 9000, "send_exe_refused"),
                     ("pack.zip", zb.getvalue(), "send_archive_unpack"),
                     ("pack.7z", b"7z\xbc\xaf\x27\x1c\x00\x04" + b"\x01" * 9000, "send_archive_unpack"),
                     ("pack.rar", b"Rar!\x1a\x07\x01\x00" + b"\x01" * 9000, "send_archive_unpack"),
                     ("plugin.prx", _add_elf("p", etype=0xFE18), "send_plugin_prx"),
                     ("notapayload.elf", _add_elf("p", etype=0xFE18), "send_elf_not_payload"),
                     ("arm.elf", _add_elf("arm", machine=0xB7), "send_elf_wrong_arch"),
                     ("data.dat", b"\x00\x01\x02\x03" * 3000, "phb_add_refused"),
                     ("raw.bin", b"\x01\x02\x03\x04" * 1000, "phb_add_ps4_payload")]
            got, before = [], _add_tree(fake)
            for nm, data, why in cases:
                c_, a_, rf_ = _add_post(S, cfg, _add_q(nm), data)
                got.append((nm, c_, a_.get("why"), rf_.tell() == len(data), why))
            bad = [g for g in got if g[1] != 422 or g[2] != g[4] or not g[3]]
            ok(not bad and _add_tree(fake) == before,
               "F6 add: firmware, a Windows program, archives, a plugin, a program for another machine and an "
               "unknown file are refused before anything is stored", repr(bad))
            # decided from the head: the answer is written when only the first 0x10560 bytes were read,
            # and the rest is read (and dropped) only after it, so the sender reads the answer
            big_zip = b"7z\xbc\xaf\x27\x1c\x00\x04" + b"\x01" * (2 << 20)
            at, code6, left6 = _add_answer_at(S, cfg, _add_q("big.7z"), big_zip)
            ok(at == 0x10560 and code6 == 422 and left6 == len(big_zip),
               "F6 add: a refusal is decided from the first 0x10560 bytes - before the rest is read",
               repr((at, code6, left6)))
        # a body cut short, and the request rules
        with _AddEnv(fake).attr(PF, "DRIVES", drives).attr(S.Handler, "_pl_add_curated",
                                                            staticmethod(lambda: _ADD_CUR)):
            before = _add_tree(fake)
            body = _add_elf("short", size=300000)
            cb, ab, _ = _add_post(S, cfg, _add_q("short.elf", game="Cut"), body,
                                  headers={"Content-Length": str(len(body) + 5000)})
            ok(cb == 400 and ab.get("error") == "broken_upload"
               and not [f for f in _add_tree(fake) if f.endswith(".part")]
               and not os.path.isfile(os.path.join(fake, _ADD_MS, "Game Mods", "PS5", "Cut", "short.elf")),
               "F6 add: a body cut short is refused and leaves no .part", repr((cb, ab, _add_tree(fake)[-3:])))
            el = _add_elf("rules")
            _cu, _au, rfu = _add_post(S, cfg, _add_q("x.elf"), el, headers={"X-PMS-Request": None})
            rules = [
                (_cu if rfu.tell() == len(el) else "body not read to its end", 403),
                (_add_post(S, cfg, _add_q("x.elf"), el, headers={"Content-Length": None})[0], 411),
                (_add_post(S, cfg, _add_q("x.elf"), el, headers={"Content-Length": str((512 << 20) + 1)})[0], 413),
                (_add_post(S, cfg, _add_q("x.elf"), el, headers={"Content-Type": "application/json"})[0], 415),
                (_add_post(S, cfg, _add_q("../x.elf"), el)[0], 400),
                (_add_post(S, cfg, _add_q("a\\b.elf"), el)[0], 400),
                (_add_post(S, cfg, _add_q("CON.elf"), el)[0], 400),
                (_add_post(S, cfg, _add_q("x.elf", plat="PS3"), el)[0], 400),
                (_add_post(S, cfg, _add_q("x.elf", game="../up"), el)[0], 400),
                (_add_post(S, cfg, _add_q("x.elf"), b"")[0], 400),
                # a drive-relative name lands outside the tree (a letter no drive has, so a broken rule
                # writes nothing anywhere), a:b is a second stream, a trailing dot is dropped by Windows;
                # a name the panel takes for a file in flight is never stored
                (_add_code(S, cfg, _add_q(_add_free_letter() + "x.elf"), el), 400),
                (_add_code(S, cfg, _add_q("ab:c.elf"), el), 400),
                (_add_code(S, cfg, _add_q("x.elf::$DATA"), el), 400),
                (_add_code(S, cfg, _add_q("x.elf."), el), 400),
                (_add_code(S, cfg, _add_q("x.elf.add-1-1.part"), el), 400),
                (_add_code(S, cfg, _add_q("x.elf.bak"), el), 400),
                # Windows' device names, the newer ones too
                (_add_post(S, cfg, _add_q("COM0.elf"), el)[0], 400),
                (_add_post(S, cfg, _add_q(u"LPT\u00b9.elf"), el)[0], 400),
                (_add_post(S, cfg, _add_q("CONIN$.elf"), el)[0], 400),
            ]
            ok([r[0] for r in rules] == [r[1] for r in rules] and _add_tree(fake) == before,
               "F6 add: the request rules - a mark, a raw body with its length, at most 512 MiB, a plain file "
               "name and PS4 or PS5", repr(rules))
            # ?path=: this PC's own file, for this PC only
            src = os.path.join(base, "src", "copied.elf")
            os.makedirs(os.path.dirname(src))
            with io.open(src, "wb") as f:
                f.write(_add_elf("copied"))
            cr, ar, _ = _add_post(S, cfg, _add_q("copied.elf", path=src), b"", client="10.0.0.5")
            mid = _add_tree(fake)
            cl, al, _ = _add_post(S, cfg, _add_q("copied.elf", path=src), b"", client="127.0.0.1")
            cboth, _ab, _ = _add_post(S, cfg, _add_q("copied.elf", path=src), b"x" * 10)
            ok(cr == 403 and ar.get("error") == "path_local_only" and mid == before and cl == 200
               and os.path.isfile(src)
               and os.path.isfile(os.path.join(fake, _ADD_MS, "Payloads", "PS5", "copied", "copied.elf"))
               and cboth == 400,
               "F6 add: ?path= copies a file of this PC only for 127.0.0.1", repr((cr, ar, cl, al, cboth)))
            # the guard
            asked = []

            def gw(path, cfg=None, what="write"):
                asked.append(path)
                raise PF.RealRootRefused(what, path)
            before = _add_tree(fake)
            with _AddEnv(fake).attr(PF, "guard_write", gw):
                cg, ag, rfg = _add_post(S, cfg, _add_q("guarded.elf"), _add_elf("g", size=200000))
            ok(cg == 403 and ag.get("error") == "refused" and asked and _add_tree(fake) == before
               and rfg.tell() == 200000, "F6 add: a write the guard refuses stores nothing", repr((cg, ag, asked)))
        # ---- the payloads still in their 3.99.5 folder (the move deferred) ----------------------------
        fake = _add_shape(base, "deferred")
        with _AddEnv(fake).attr(PF, "DRIVES", drives) \
                .attr(S.Handler, "_pl_add_curated", staticmethod(lambda: {"payloads": {}, "homebrews": {}})):
            code, a, _ = _add_post(S, cfg, _add_q("LeonidaLoader_v0.4b.elf", game="GTA 6"), leo_unmarked)
            code2, a2, _ = _add_post(S, cfg, _add_q("Loose Tool.elf"), _add_elf("loose"))
            want = os.path.join(fake, _ADD_MS, "Game Mods", "PS5", "GTA 6", "LeonidaLoader_v0.4b.elf")
            roots = [(r.get("root_id"), r.get("path")) for r in PF.payload_roots(cfg)]
            cat, _sig = PMx.live_catalog(cfg, os.path.join(ROOT, "web"))
            seen = [(i.get("path"), i.get("root_id")) for i in cat.get("items") or []
                    if "LeonidaLoader" in str(i.get("path") or "") and i.get("have")]
            plan = PF.migrate(cfg, os.path.join(base, "plan-journal.json"), plan_only=True)
            ok(code == 200 and os.path.isfile(want) and a.get("folder") == "Game Mods/PS5/GTA 6"
               and not os.path.exists(os.path.join(fake, _ADD_LP, "Game Mods"))
               and (PF.MAIN_SHOP_ROOT_ID, os.path.join(fake, _ADD_MS)) in roots
               and seen == [("Game Mods/PS5/GTA 6/LeonidaLoader_v0.4b.elf", PF.MAIN_SHOP_ROOT_ID)]
               and (plan.get("run") or {}).get("why") != "games_inside"
               and code2 == 200
               and os.path.isfile(os.path.join(fake, _ADD_LP, "Payloads", "PS5", "Loose Tool", "Loose Tool.elf")),
               "F6 add: while the payloads wait in their 3.99.5 folder, a game's mod goes to the main Mutant Shop's "
               "Game Mods - never inside the 3.99.5 folder - and the panel lists it there",
               repr((code, a, roots, seen, (plan.get("run") or {}).get("why"), code2)))
        # ---- the main drive's own move waiting --------------------------------------------------------
        fake = _add_shape(base, "waits")
        with _AddEnv(fake).attr(PF, "DRIVES", drives) \
                .attr(S.Handler, "_pl_add_curated", staticmethod(lambda: {"payloads": {}, "homebrews": {}})):
            before = _add_tree(fake)
            body = _add_elf("waits", size=150000)
            code, a, rfw = _add_post(S, cfg, _add_q("LeonidaLoader_v0.4b.elf", game="GTA 6"), body)
            ok(code == 409 and a.get("message") == PF.MOVE_WAITS_SENTENCE and _add_tree(fake) == before
               and not os.path.exists(os.path.join(fake, _ADD_MS)) and rfw.tell() == len(body),
               "F6 add: while the main drive's own move waits, a game's mod is refused with the Finish moving "
               "sentence and nothing is made", repr((code, a, _add_tree(fake))))
        # ---- 300 MiB through a real socket ------------------------------------------------------------
        fake = _add_shape(os.path.join(base, "big"), "merged")
        with _AddEnv(fake).attr(PF, "DRIVES", drives) \
                .attr(S.Handler, "_pl_add_curated", staticmethod(lambda: {"payloads": {}, "homebrews": {}})):
            grow, code, a, size = _add_stream(S, cfg, 300 << 20)
            dest = os.path.join(fake, _ADD_MS, "Payloads", "PS5", "huge", "huge.elf")
            ok(code == 200 and size == (300 << 20) and grow < (64 << 20) and os.path.isfile(dest)
               and os.path.getsize(dest) == (300 << 20),
               "F6 add: a 300 MiB body streams through a real socket with the process's memory growth under "
               "64 MiB", repr((code, a.get("error"), size, grow >> 20)))
            if os.path.isfile(dest):
                os.remove(dest)
        _add_more(S, base, drives)
        _add_other_console(S, base, drives)
    finally:
        shutil.rmtree(base, ignore_errors=True)


_ADD_CUR2 = {
    "payloads": {
        "ftpx": {"title": "FTP X", "marker": "TST-FTPX-MARK", "platform": "PS5"},
        "splitx": {"title": "Split X", "marker": "TST-SPLIT-MARKER, LONGER THAN ANYTHING ELSE THAT IS LOOKED FOR",
                   "platform": "PS5"},
    },
    "homebrews": {
        "APPY00002": {"title": "App Y", "platform": "PS4", "ext": ".pkg"},
    },
}


# THE LINE EACH CONSOLE'S PAYLOAD SDK LINKS INTO EVERY PROGRAM IT BUILDS, as the published files hold it.
_SDK5, _SDK4 = "\0sceKernelDlsym\0", "\0unable to determine libkernel handle\n\0"

# One release, one marker, two files (TWO X); a project of one console (FOUR X the PS4's, FIVE X the PS5's, RAW X a
# PS4's raw .bin); and our own build, which carries the markers of half the catalogue.
_ADD_CUR3 = {
    "payloads": dict(
        [("twox", {"title": "Two X", "marker": "TST-TWOX-MARK"}),
         ("fourx", {"title": "Four X", "marker": "TST-FOURX-MARK", "platform": "PS4"}),
         ("fivex", {"title": "Five X", "marker": "TST-FIVEX-MARK", "platform": "PS5"}),
         ("rawx", {"title": "Raw X", "marker": "TST-RAWX-MARK", "platform": "PS4", "ext": ".bin"}),
         ("pkg-mutant-shop", {"title": "PKG MUTANT SHOP", "marker": "PKG MUTANT SHOP", "ours": True})]
        + [("c%d" % i, {"title": "C%d" % i, "marker": "TST-CARRIED-%d" % i}) for i in range(8)]),
    "homebrews": {},
}


def _add_other_console(S, base, drives):
    """What the panel would list and never send is not added: the other console's build of a project, and an ELF that
    stopped half way. The scan's own questions (payloads.built_for_other, elf_fault), asked of the whole file."""
    import struct
    PF, PMx = S.pcfolders, S.payload_engine
    fake = _add_shape(os.path.join(base, "other"), "merged")
    cfg = {}
    said = dict((c, "This is a %s payload - a %s cannot run it." % (c, o)) for c, o in (("PS4", "PS5"), ("PS5", "PS4")))
    build = [_add_elf("TST-TWOX-MARK for the " + c, size=9000) for c in ("PS4", "PS5")]
    four = _add_elf("TST-FOURX-MARK", size=9000)
    ours4 = _add_elf(" ".join("TST-CARRIED-%d" % i for i in range(8)) + ' PKG MUTANT SHOP var APP_VERSION="4.0.0" '
                     "==== BOOT: PKG MUTANT SHOP PS4 %s ====", size=9000)
    plain = _add_elf("TST-TWOX-MARK, published as twox.elf", size=9000)
    known = {hashlib.sha256(build[0]).hexdigest(): {"version": "1.16", "from": "o/twox", "asset": "twox-ps4.elf"},
             hashlib.sha256(plain).hexdigest(): {"version": "1.16", "from": "o/twox", "asset": "twox.elf"}}
    split = bytearray(_add_elf("TST-TWOX-MARK", size=90000))
    split[0x10560 - 6:0x10560 - 6 + len(_SDK5)] = _SDK5.encode("ascii")      # the first piece ends inside it
    with _AddEnv(fake).attr(PF, "DRIVES", drives).attr(PMx, "known_versions", lambda root=None: known) \
            .attr(S.Handler, "_pl_add_curated", staticmethod(lambda: _ADD_CUR3)):
        before = _add_tree(fake)
        cases = [("twox-ps4.elf", "PS5", build[0], "PS4"),                   # by its own name
                 ("twox-ps5.elf", "PS4", build[1], "PS5"),
                 ("mine.elf", "PS5", build[0], "PS4"),                       # by the name its project gave these bytes
                 ("loader-ps4.elf", "PS5", four, "PS4"),                     # a marker names it for the other console alone
                 ("mutant shop.elf", "PS5", ours4, "PS4")]                   # our own, by its bytes
        got = []
        for nm, plat, data, whose in cases:
            c_, a_, rf_ = _add_post(S, cfg, _add_q(nm, plat=plat), data)
            got.append((nm, c_, a_.get("why"), a_.get("message") == said[whose], a_.get("ok"), whose))
        ok(all(g[1] == 422 and g[2] == "phb_add_%s_payload" % g[5].lower() and g[3] and g[4] is False for g in got)
           and _add_tree(fake) == before,
           "F6 add: a payload built for the other console is refused with its own sentence - by its name, by the name "
           "its project published the same bytes under, by its bytes for a build of ours - and nothing is stored",
           repr((got, sorted(set(_add_tree(fake)) ^ set(before)))))
        # A NAME THAT SAYS NOTHING, which is what most projects of one console publish: the start code in the file, or
        # the one entry its marker names.
        got = []
        for nm, plat, data, whose in (
                ("twox.elf", "PS4", _add_elf("TST-TWOX-MARK" + _SDK5, size=9000), "PS5"),
                ("twox (2).elf", "PS5", _add_elf("TST-TWOX-MARK" + _SDK4, size=9000), "PS4"),
                ("split.elf", "PS4", bytes(split), "PS5"),
                ("five.elf", "PS4", _add_elf("TST-FIVEX-MARK", size=9000), "PS5"),
                ("five.elf", "PS4", _add_elf("TST-FIVEX-MARK" + _SDK5, size=9000), "PS5"),
                ("four.elf", "PS5", _add_elf("TST-FOURX-MARK", size=9000), "PS4")):
            c_, a_, rf_ = _add_post(S, cfg, _add_q(nm, plat=plat), data)
            got.append((nm, c_, a_.get("why"), a_.get("message") == said[whose], whose))
        ok(all(g[1] == 422 and g[2] == "phb_add_%s_payload" % g[4].lower() and g[3] for g in got)
           and _add_tree(fake) == before,
           "F6 add: ...also under a name that says nothing - by the start code in it (split across two pieces too), or "
           "by a marker of the other console's entry alone", repr((got, sorted(set(_add_tree(fake)) ^ set(before)))))
        fine = [_add_post(S, cfg, _add_q(nm, plat=plat), data)[:2] for nm, plat, data in (
            ("twox-ps5.elf", "PS5", build[1]), ("backup-to-ps4.elf", "PS5", _add_elf("a tool", size=9000)),
            ("mutant shop.elf", "PS4", ours4),
            ("twox (from ps4 stick).elf", "PS5", plain),                     # published under a name with no console in it
            ("PS4 Twox.elf", "PS5", _add_elf("TST-TWOX-MARK" + _SDK5, size=9100)),                # nobody published this one
            ("renamed.elf", "PS4", _add_elf("TST-FIVEX-MARK" + _SDK4, size=9000)),                # the PS4 build of a PS5 entry's
            ("both.elf", "PS4", _add_elf("TST-TWOX-MARK" + _SDK4 + _SDK5, size=9000)),            # it does not say
            ("rawx.bin", "PS4", b"\x01\x02" * 500 + b"TST-RAWX-MARK" + _SDK5.encode("ascii")),
            ("a tool.elf", "PS4", _add_elf("a tool" + _SDK5, size=9000)))]
        want = ["PS5/Two X", "PS5/backup-to-ps4", "PS4/PKG MUTANT SHOP", "PS5/Two X", "PS5/Two X", "PS4/renamed", "PS4/Two X",
                "PS4/Raw X", "PS4/a tool"]
        ok([(c_, a_.get("folder")) for c_, a_ in fine] == [(200, "Payloads/" + w) for w in want],
           "F6 add: ...and a console's own build, and a tool of the user's own with a console in its name, are added - "
           "whatever the file is called, when its bytes or the name it was published under say otherwise",
           repr([(c_, a_.get("why"), a_.get("folder")) for c_, a_ in fine]))
        # A header that names 9,000 bytes, and 5,000 of them.
        whole = bytearray(_add_elf("TST-TWOX-MARK whole", size=9000))
        struct.pack_into("<QQ", whole, 0x20, 64, 0)
        struct.pack_into("<HHHHHH", whole, 0x34, 64, 56, 1, 64, 0, 0)
        struct.pack_into("<IIQQQQQQ", whole, 64, 1, 5, 0, 0, 0, 9000, 9000, 4096)
        whole[200:213] = b"TST-TWOX-MARK"
        before = _add_tree(fake)
        c_c, a_c, _r = _add_post(S, cfg, _add_q("half.elf"), bytes(whole[:5000]))
        mid = _add_tree(fake)
        c_w, a_w, _r = _add_post(S, cfg, _add_q("half.elf"), bytes(whole))
        ok(c_c == 422 and a_c.get("why") == "phb_elf_cut" and mid == before and c_w == 200
           and a_c.get("message") == "This file is not complete - download it again." and a_w.get("id") == "twox",
           "F6 add: an ELF that does not hold all of itself is refused, and nothing is stored - the whole file is added",
           repr((c_c, a_c, c_w, a_w.get("folder"))))


def _add_more(S, base, drives):
    """The add route's rules the first checks leave open: where a request may come from, the name a file
    is stored under, identity over a named game and at any size, the guard and the rename at the moment
    they matter, a .part that is never another file, and folders a request made."""
    PF = S.pcfolders
    PMx = S.payload_engine
    fake = _add_shape(os.path.join(base, "more"), "merged")
    cfg = {}
    pay5 = os.path.join(fake, _ADD_MS, "Payloads", "PS5")
    with _AddEnv(fake).attr(PF, "DRIVES", drives).attr(S.Handler, "_pl_add_curated",
                                                        staticmethod(lambda: _ADD_CUR2)):
        # A PAGE THAT HIDES WHERE IT IS FROM - Origin or Referer "null" (a sandboxed frame, a no-referrer
        # page) - stores nothing, also with the mark; nor does a browser's cross-site request whose Origin
        # is no page of this network. A console-served page (a private address) is let through.
        el = _add_elf("origin", size=150000)
        before = _add_tree(fake)
        o_null = _add_post(S, cfg, _add_q("o1.elf"), el, headers={"Origin": "null", "Sec-Fetch-Mode": "cors"})
        o_ref = _add_post(S, cfg, _add_q("o2.elf"), el, headers={"Referer": "null"})
        o_x = _add_post(S, cfg, _add_q("o3.elf"), el, headers={"Sec-Fetch-Site": "cross-site"})
        src = os.path.join(base, "more-src", "c.elf")
        os.makedirs(os.path.dirname(src))
        with io.open(src, "wb") as f:
            f.write(_add_elf("copied", size=9000))
        o_path = _add_post(S, cfg, _add_q("c.elf", path=src), b"", headers={"Origin": "null"})
        mid = _add_tree(fake)
        o_con = _add_post(S, cfg, _add_q("o4.elf"), el, headers={"Origin": "http://10.0.0.99",
                                                                  "Sec-Fetch-Site": "cross-site"})
        ok([r[0] for r in (o_null, o_ref, o_x, o_path)] == [403] * 4
           and all(r[1].get("error") == "forbidden_origin" for r in (o_null, o_ref, o_x, o_path))
           and o_null[2].tell() == len(el) and mid == before
           and o_con[0] == 200 and os.path.isfile(os.path.join(pay5, "o4", "o4.elf")),
           "F6 add: a page that hides its origin (Origin or Referer null) or a cross-site page of no private "
           "address stores nothing, even with the mark; a console-served page is let through",
           repr([(r[0], r[1].get("error")) for r in (o_null, o_ref, o_x, o_path, o_con)]))
        # THE NAME IT IS STORED UNDER: the extension its kind needs, so the panel lists what the answer
        # says was added.
        named = []
        for nm in ("tool.txt", "tool2", "x.pkg", "desktop.ini"):
            c_, a_, _r = _add_post(S, cfg, _add_q(nm), _add_elf("nm " + nm, size=9000))
            named.append((nm, c_, a_.get("name"), a_.get("folder"), (a_.get("args") or {}).get("name")))
        PB = _w2a_pb()
        app = bytes(PB.cnt(title="App Y", title_id="APPY00002", category="gd"))
        c_app, a_app, _r = _add_post(S, cfg, _add_q("appy", plat="PS4"), app)
        cat, _sig = PMx.live_catalog(cfg, os.path.join(ROOT, "web"))
        listed = set(str(i.get("path") or "") for i in cat.get("items") or [])
        want_n = [("tool.txt", "tool.txt.elf"), ("tool2", "tool2.elf"), ("x.pkg", "x.pkg.elf"),
                  ("desktop.ini", "desktop.ini.elf")]
        ok(all(n[1] == 200 and n[2] == w and n[4] == w and ("%s/%s" % (n[3], w)) in listed
               for n, (_o, w) in zip(named, want_n))
           and c_app == 200 and a_app.get("name") == "appy.pkg"
           and ("%s/appy.pkg" % a_app.get("folder")) in listed,
           "F6 add: a file is stored under the extension its kind needs (.elf, .pkg) and the panel lists it",
           repr((named, c_app, a_app.get("name"), a_app.get("folder"), sorted(listed)[:12])))
        # IDENTITY WINS OVER A NAMED GAME, and the game's folder is never made for it.
        c_id, a_id, _r = _add_post(S, cfg, _add_q("mine.elf", game="Some Game"), _add_elf("xx TST-FTPX-MARK yy"))
        ok(c_id == 200 and a_id.get("id") == "ftpx" and a_id.get("folder") == "Payloads/PS5/FTP X"
           and os.path.isfile(os.path.join(pay5, "FTP X", "mine.elf"))
           and not os.path.exists(os.path.join(fake, _ADD_MS, "Game Mods")),
           "F6 add: a payload a marker names goes to its catalogue home whatever game the request names, and "
           "no folder for that game is made (nor one the file only passed through)", repr((c_id, a_id)))
        # IDENTITY AT ANY SIZE, IN ONE READ: a 40 MiB ELF whose marker is near its end, and one whose marker
        # straddles two of the 1 MiB pieces the body is read in.
        big = bytearray(_add_elf("big", size=40 << 20))
        mk = _ADD_CUR2["payloads"]["splitx"]["marker"].encode("utf-8")
        at = len(big) - 4096
        big[at:at + len(mk)] = mk
        c_big, a_big, _r = _add_post(S, cfg, _add_q("big-menu.elf"), bytes(big))
        del big
        edge = bytearray(_add_elf("edge", size=3 << 20))
        cut = 0x10560 + (1 << 20) - 7                 # a piece ends 7 bytes into the marker
        edge[cut:cut + len(mk)] = mk
        c_edge, a_edge, _r = _add_post(S, cfg, _add_q("edge-menu.elf"), bytes(edge))
        ok(c_big == 200 and a_big.get("id") == "splitx" and a_big.get("folder") == "Payloads/PS5/Split X"
           and c_edge == 200 and a_edge.get("id") == "splitx",
           "F6 add: a catalogue payload of any size is identified while it streams - a marker near the end "
           "of a 40 MiB file and one split across two pieces", repr((c_big, a_big.get("folder"), c_edge,
                                                                     a_edge.get("folder"))))
        # THE TAIL KEPT BETWEEN PIECES IS EXACTLY len(longest marker) - 1 BYTES: the longest thing looked for
        # (splitx's marker) with all but its last byte at the end of a piece - a 1 MiB piece and the
        # 0x10560-byte head - and one with only its first byte there.
        longest = max([c["marker"].encode("utf-8") for c in _ADD_CUR2["payloads"].values()]
                      + list(S.payload_engine.SDK_LINES.values()), key=len)
        cuts =(("piece-l1", 0x10560 + (2 << 20) - (len(mk) - 1)),
                ("head-l1", 0x10560 - (len(mk) - 1)),
                ("piece-1", 0x10560 + (1 << 20) - 1))
        tails = []
        for tag, cut_ in cuts:
            ed = bytearray(_add_elf("tail " + tag, size=3 << 20))
            ed[cut_:cut_ + len(mk)] = mk
            c_t, a_t, _r = _add_post(S, cfg, _add_q("%s-menu.elf" % tag), bytes(ed))
            tails.append((tag, c_t, a_t.get("id"), a_t.get("folder")))
            del ed
        ok(mk == longest
           and all(t_[1] == 200 and t_[2] == "splitx" and t_[3] == "Payloads/PS5/Split X" for t_ in tails),
           "F6 add: the tail kept between pieces is exactly the longest marker less one byte - a marker with "
           "all but its last byte at a piece's end (a 1 MiB piece, the head) and one with only its first "
           "byte there are both found", repr(tails))
        # A PS4-only homebrew's package sent for a PS5: the catalogue entry is not for that console.
        before = _add_tree(fake)
        c_hb, a_hb, _r = _add_post(S, cfg, _add_q("appy5.pkg", plat="PS5"), app)
        ok(c_hb == 422 and a_hb.get("why") == "phb_add_refused" and _add_tree(fake) == before,
           "F6 add: a homebrew's package sent for a console its catalogue entry does not serve is refused, and "
           "nothing is stored", repr((c_hb, a_hb)))
        # THE GUARD ON THE DESTINATION: the .part's guard lets it through, the final file's refuses.
        seen_g = []
        real_g = PF.guard_write

        def gw2(path, cfg=None, what="write"):
            seen_g.append(path)
            if len(seen_g) >= 2:
                raise PF.RealRootRefused(what, path)
            return real_g(path, cfg, what)
        before = _add_tree(fake)
        with _AddEnv(fake).attr(PF, "guard_write", gw2):
            c_g2, a_g2, rf_g2 = _add_post(S, cfg, _add_q("guarded2.elf"), _add_elf("g2", size=200000))
        ok(c_g2 == 403 and a_g2.get("error") == "refused" and len(seen_g) == 2 and _add_tree(fake) == before,
           "F6 add: the destination's own guard is asked - refused there, nothing is stored and no .part or "
           "folder is left", repr((c_g2, a_g2, seen_g, sorted(set(_add_tree(fake)) ^ set(before)))))
        # THE RENAME NEVER REPLACES: another file of that name arrives between the check and the rename.
        other = b"another file, put there a moment ago"
        dest_r = os.path.join(pay5, "racy", "racy.elf")

        def gw3(path, cfg=None, what="write"):
            if os.path.normcase(str(path)) == os.path.normcase(dest_r):
                os.makedirs(os.path.dirname(dest_r), exist_ok=True)
                with io.open(dest_r, "wb") as f_:
                    f_.write(other)
            return real_g(path, cfg, what)
        with _AddEnv(fake).attr(PF, "guard_write", gw3):
            c_r, a_r, _r = _add_post(S, cfg, _add_q("racy.elf"), _add_elf("racy", size=9000))
        ok(c_r == 409 and a_r.get("why") == "phb_add_exists" and io.open(dest_r, "rb").read() == other
           and not [f for f in os.listdir(os.path.dirname(dest_r)) if f.endswith(".part")]
           and not [f for f in os.listdir(pay5) if f.endswith(".part")],
           "F6 add: a file of that name that arrives between the check and the rename is kept - the add is "
           "refused, nothing replaced", repr((c_r, a_r.get("why"))))
        # A .part NAME ALREADY TAKEN is never another file: the next free one is used.
        n_next = S._ADD_COUNTER[0] + 1
        squat = os.path.join(pay5, "sq.elf.add-%d-%d.part" % (os.getpid(), n_next))
        with io.open(squat, "wb") as f_:
            f_.write(b"somebody else's file")
        sq_body = _add_elf("sq", size=9000)
        c_sq, a_sq, _r = _add_post(S, cfg, _add_q("sq.elf"), sq_body)

        def _bytes(p):
            return io.open(p, "rb").read() if os.path.isfile(p) else None
        ok(c_sq == 200 and _bytes(squat) == b"somebody else's file"
           and _bytes(os.path.join(pay5, "sq", "sq.elf")) == sq_body,
           "F6 add: the .part is a new file of its own - a file already holding its name is left as it was",
           repr((c_sq, a_sq.get("path"), _bytes(squat))))
        if os.path.isfile(squat):
            os.remove(squat)
        # A LONG NAME is shortened for its folder, never filed in a shared one.
        long_nm = "A" * 150 + ".elf"
        c_l, a_l, _r = _add_post(S, cfg, _add_q(long_nm), _add_elf("long", size=9000))
        ok(c_l == 200 and a_l.get("folder") == "Payloads/PS5/" + "A" * 120,
           "F6 add: an unidentified ELF with a long name gets a folder of its own, its name shortened",
           repr((c_l, a_l.get("folder"))))


def _add_answer_at(S, cfg, query, body):
    """(where in the body the route had read to when it wrote its answer, the status, where it had
    read to at the end)."""
    h = S.Handler.__new__(S.Handler)
    h.server = types.SimpleNamespace(cfg=cfg)
    h.path = "/api/payloads/add?" + query
    h.headers = _AddHeaders({"Content-Length": str(len(body)), "Content-Type": "application/octet-stream",
                             "X-PMS-Request": "1"})
    h.rfile = _AddBody(body)
    h.wfile = _AddOut(h.rfile)
    st = {}
    h.send_response = lambda code, msg=None: st.__setitem__("code", code)
    h.send_header = lambda *a, **k: None
    h.end_headers = lambda: None
    h.client_address = ("127.0.0.1", 50000)
    h._do_POST()
    return h.wfile.at, st.get("code"), h.rfile.tell()


class _AddStreamBody(object):
    """A body of `n` bytes made as it is read - an ELF header, then filler - never held whole."""

    def __init__(self, n):
        self.n, self.pos = n, 0
        self.head = _add_elf("huge", size=4096)
        self.block = bytes(bytearray((i * 7 + 1) & 0xFF or 1 for i in range(1 << 16)))

    def read(self, k=-1):
        if self.pos >= self.n:
            return b""
        k = (self.n - self.pos) if k is None or k < 0 else min(k, self.n - self.pos)
        if self.pos < len(self.head):
            out = self.head[self.pos:self.pos + k]
        else:
            off = (self.pos - len(self.head)) % len(self.block)
            out = (self.block[off:] + self.block)[:k]
        self.pos += len(out)
        return out


def _add_stream(S, cfg, n):
    """(peak memory growth in bytes, status, answer, the size the route stored) of one POST of `n`
    bytes through a real HTTP server on 127.0.0.1 - tracemalloc counts every allocation of this
    process, the server's threads included."""
    import http.client
    import threading as _th
    import tracemalloc
    from http.server import ThreadingHTTPServer
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    srv.cfg = cfg
    _th.Thread(target=srv.serve_forever, daemon=True).start()
    tracemalloc.start()
    try:
        base, _peak = tracemalloc.get_traced_memory()
        tracemalloc.reset_peak()
        conn = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=600)
        conn.request("POST", "/api/payloads/add?" + _add_q("huge.elf"), body=_AddStreamBody(n),
                     headers={"Content-Length": str(n), "Content-Type": "application/octet-stream",
                              "X-PMS-Request": "1"})
        r = conn.getresponse()
        doc = json.loads(r.read().decode("utf-8") or "{}")
        code = r.status
        conn.close()
        _cur, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
        srv.shutdown()
        srv.server_close()
    return peak - base, code, doc, int(doc.get("size") or 0)


# (label, [(the exact text of companion/server.py, its broken replacement)], the check that must go red)
_ADD_PERTURBATIONS = (
    ("the route reads its body through _body() (the JSON reader)",
     [("        if path == \"/api/payloads/add\":\n            # A RAW BODY (CONTRACT F6), read in chunks by the route itself - never through _body(),\n",
       "        if path == \"/api/payloads/add\":\n            self._body()\n            # A RAW BODY (CONTRACT F6), read in chunks by the route itself - never through _body(),\n")],
     "F6 add: an unmarked ELF named for a game lands in Game Mods/PS5/GTA 6 (merged tree)"),
    ("the classification of the first bytes skipped (every file stored)",
     [("            refused = add_refusal_for(verdict, plat, name)\n", "            refused = None\n")],
     "F6 add: firmware, a Windows program, archives, a plugin, a program for another machine and an unknown file are refused before anything is stored"),
    ("the first bytes classified only after the whole body was read",
     [("            refused = add_refusal_for(verdict, plat, name)\n",
       "            refused = add_refusal_for(verdict, plat, name)\n            if refused and not src_path:\n                self._add_drain(clen - len(head))\n                got = clen\n")],
     "F6 add: a refusal is decided from the first 0x10560 bytes - before the rest is read"),
    ("a game's mod put into the 3.99.5 payload folder while its move waits",
     [("            sroot = payload_engine.write_root(srv.cfg, None, srel)\n",
       "            sroot = payload_engine.source_root(srv.cfg)\n"),
      ("            root = payload_engine.write_root(srv.cfg, None, rel)\n",
       "            root = payload_engine.source_root(srv.cfg)\n")],
     "F6 add: while the payloads wait in their 3.99.5 folder, a game's mod goes to the main Mutant Shop's Game Mods"),
    ("the main drive's waiting move ignored (the new folder made)",
     [("            sroot = payload_engine.write_root(srv.cfg, None, srel)\n",
       "            sroot = payload_engine.write_root(srv.cfg, None, srel) or pcfolders.main_root(srv.cfg)\n"),
      ("            root = payload_engine.write_root(srv.cfg, None, rel)\n",
       "            root = payload_engine.write_root(srv.cfg, None, rel) or pcfolders.main_root(srv.cfg)\n")],
     "F6 add: while the main drive's own move waits, a game's mod is refused with the Finish moving sentence"),
    ("a file of that name replaced",
     [("            if os.path.exists(final):\n                if os.path.isfile(final) and _sha256_file(final) == sha:\n",
       "            if os.path.exists(final):\n                os.remove(final)\n            if False:\n                if os.path.isfile(final) and _sha256_file(final) == sha:\n")],
     "F6 add: never over another file"),
    ("the same bytes stored again as a refusal",
     [("            if os.path.exists(final):\n                if os.path.isfile(final) and _sha256_file(final) == sha:\n",
       "            if os.path.exists(final):\n                if False:\n")],
     "F6 add: never over another file"),
    ("a broken upload keeps its .part",
     [("            if part and not placed:\n                _drop_file(part)\n",
       "            if part and not placed and os.path.isfile(part) and os.path.getsize(part) >= clen:\n                _drop_file(part)\n")],
     "F6 add: a body cut short is refused and leaves no .part"),
    ("?path= taken from any address",
     [("            if str((self.client_address or (\"\",))[0]) != \"127.0.0.1\":\n", "            if False:\n")],
     "F6 add: ?path= copies a file of this PC only for 127.0.0.1"),
    ("the mark not required",
     [("        if (self.headers.get(\"X-PMS-Request\") or \"\").strip() != \"1\":\n", "        if False:\n")],
     "F6 add: the request rules"),
    ("guard_write not asked",
     [("                    pcfolders.guard_write(cand, srv.cfg, \"write\")\n", ""),
      ("            pcfolders.guard_write(final, srv.cfg, \"write\")\n", "")],
     "F6 add: a write the guard refuses stores nothing"),
    ("the body held in memory before it is written",
     [("                while got < clen:\n                    b = src.read(min(PL_ADD_CHUNK, clen - got))\n",
       "                _all = src.read(clen - got)\n                src = io.BytesIO(_all)\n                while got < clen:\n                    b = src.read(min(PL_ADD_CHUNK, clen - got))\n")],
     "F6 add: a 300 MiB body streams through a real socket"),
    ("a marked game item put in Payloads",
     [("            if isinstance(g, dict) and (g.get(\"folder\") or g.get(\"name\")):\n", "            if False:\n")],
     "F6 add: a payload a marker names goes to its home"),
    ("a homebrew package filed by its name",
     [("        if tid not in (str(key).upper(), str(c.get(\"title_id\") or \"\").upper()):\n",
       "        if str(key).upper() not in name.upper():\n")],
     "F6 add: a homebrew package whose header names a catalogue homebrew"),
    ("a raw .bin no marker names stored as an unidentified payload",
     [("        if kind == \"bin_payload\":\n            return {\"refuse\": (422, add_answer(\"phb_not_runnable\", ok=False, error=\"unknown_raw_payload\",\n",
       "        if False:\n            return {\"refuse\": (422, add_answer(\"phb_not_runnable\", ok=False, error=\"unknown_raw_payload\",\n")],
     "F6 add: a raw PS4 .bin a marker names goes to Payloads/PS4/<title>"),
    ("the .part written outside the destination tree",
     [("                    cand = os.path.join(sdir, \"%s.add-%d-%d.part\" % (name, os.getpid(), n_))\n",
       "                    cand = os.path.join(tempfile.gettempdir(), \"%s.add-%d-%d.part\" % (name, os.getpid(), n_))\n")],
     "F6 add: the file streams into a .part beside where it goes"),
    ("the add route's own origin rule skipped (Origin null let through)",
     [("        if not self._add_origin_ok():\n", "        if False:\n")],
     "F6 add: a page that hides its origin"),
    ("Origin or Referer null not refused (only the cross-site rule kept)",
     [("            if self._hdr(hdr).strip() == \"null\":\n", "            if False:\n")],
     "F6 add: a page that hides its origin"),
    ("a file stored under the name it was sent with",
     [("    if want and not str(name).lower().endswith(want):\n", "    if False:\n")],
     "F6 add: a file is stored under the extension its kind needs"),
    ("a name the panel takes for a file in flight stored (.part, .bak)",
     [("    if payload_engine._working_name(s) or s.lower().endswith(payload_engine.UNPACKED_SUFFIX):\n",
       "    if False:\n")],
     "F6 add: the request rules"),
    ("a named game wins over the marker's home",
     [("        if det:\n            c = pays.get(det) or {}\n", "        if det and not game:\n            c = pays.get(det) or {}\n")],
     "F6 add: a payload a marker names goes to its catalogue home whatever game"),
    ("':' allowed in a name (a drive letter, a second stream)",
     [("_ADD_BAD_CHARS = re.compile(r'[<>:\"/\\\\|?*\\x00-\\x1f\\x7f]')\n",
       "_ADD_BAD_CHARS = re.compile(r'[<>\"/\\\\|?*\\x00-\\x1f\\x7f]')\n")],
     "F6 add: the request rules"),
    ("a trailing dot allowed in a name",
     [("    if not s or len(s) > maxlen or _ADD_BAD_CHARS.search(s) or s in (\".\", \"..\") or s[-1] in \". \":\n",
       "    if not s or len(s) > maxlen or _ADD_BAD_CHARS.search(s) or s in (\".\", \"..\"):\n")],
     "F6 add: the request rules"),
    ("the console's device names CONIN$ / CONOUT$ allowed",
     [("_ADD_RESERVED = set([\"con\", \"prn\", \"aux\", \"nul\", \"conin$\", \"conout$\"]\n",
       "_ADD_RESERVED = set([\"con\", \"prn\", \"aux\", \"nul\"]\n")],
     "F6 add: the request rules"),
    ("COM0 / LPT0 allowed",
     [("                       for i in list(\"0123456789\") + [",
       "                       for i in list(\"123456789\") + [")],
     "F6 add: the request rules"),
    ("the unmarked answer reads no more of the body",
     [("                                       \"message\": \"This request is not one this app sends, so nothing \"\n"
       "                                                  \"was stored.\"}, drain)\n",
       "                                       \"message\": \"This request is not one this app sends, so nothing \"\n"
       "                                                  \"was stored.\"})\n")],
     "F6 add: the request rules"),
    ("the destination's own guard not asked",
     [("            pcfolders.guard_write(final, srv.cfg, \"write\")\n", "")],
     "F6 add: the destination's own guard is asked"),
    ("the rename replaces a file that arrived after the check",
     [("    if os.path.exists(dst):\n        raise FileExistsError(dst)\n    try:\n        if os.name == \"nt\":\n"
       "            os.rename(src, dst)\n",
       "    try:\n        if os.name == \"nt\":\n            os.replace(src, dst)\n")],
     "F6 add: a file of that name that arrives between the check and the rename is kept"),
    ("a homebrew filed for a console its entry does not serve",
     [("        if not payload_engine.curated_serves(c, plat):\n            continue\n", "")],
     "F6 add: a homebrew's package sent for a console its catalogue entry does not serve"),
    ("the .part opened over a file of its name",
     [("                        out = open(cand, \"xb\")       # a file already of that name is never taken over\n",
       "                        out = open(cand, \"wb\")\n")],
     "F6 add: the .part is a new file of its own"),
    ("folders a request made left behind",
     [("            if made:\n", "            if False:\n")],
     "F6 add: a homebrew's package sent for a console its catalogue entry does not serve"),
    ("a big ELF filed unidentified (identity only up to 32 MiB)",
     [("                                    det=ident.result() if ident is not None else _ADD_UNREAD, sha=sha,\n",
       "                                    det=(ident.result() if clen <= (32 << 20) else None) if ident is not None else _ADD_UNREAD, sha=sha,\n")],
     "F6 add: a catalogue payload of any size is identified while it streams"),
    ("a marker split across two pieces missed",
     [("        self.tail = buf[-self.keep:] if self.keep else b\"\"\n", "        self.tail = b\"\"\n")],
     "F6 add: a catalogue payload of any size is identified while it streams"),
    ("a long name filed in a shared folder (not shortened)",
     [("    s = _ADD_BAD_CHARS.sub(\"_\", str(s or \"\")).strip()[:_ADD_FOLDER_MAX].rstrip(\". \")\n",
       "    s = _ADD_BAD_CHARS.sub(\"_\", str(s or \"\")).strip().rstrip(\". \")\n")],
     "F6 add: an unidentified ELF with a long name gets a folder of its own"),
    ("the tail kept between pieces one byte short",
     [("        self.keep = max(len(m) for m in self.marks.values()) - 1\n",
       "        self.keep = max(len(m) for m in self.marks.values()) - 2\n")],
     "F6 add: the tail kept between pieces is exactly the longest marker less one byte"),
    ("the other console's build stored", [("        if theirs:\n            return {\"refuse\"", "        if False:\n            return {\"refuse\"")],
     "F6 add: a payload built for the other console is refused"),
    ("a renamed copy of the other console's build stored",
     [("                                                known=payload_engine.known_versions(), named=bool(det),\n",
       "                                                known={}, named=bool(det),\n")],
     "F6 add: a payload built for the other console is refused"),
    ("our own build asked by its name alone",
     [("                                                ours=det == payload_engine.OURS_ID, seen=seen)\n",
       "                                                ours=False, seen=seen)\n")],
     "F6 add: a payload built for the other console is refused"),
    ("a name with the other console in it refused",
     [("                                                known=payload_engine.known_versions(), named=bool(det),\n",
       "                                                known=payload_engine.known_versions(), named=True,\n")],
     "F6 add: ...and a console's own build, and a tool of the user's own"),
    ("the start code not looked for while it streams",
     [("        self.marks = dict(((\"sdk\", con), line) for con, line in payload_engine.SDK_LINES.items())\n",
       "        self.marks = {(\"sdk\", \"\"): b\"nothing like it\"}\n")],
     "F6 add: ...also under a name that says nothing"),
    ("the other console's entry not asked for while it streams",
     [("                self._named(\"PS4\" if self.plat == \"PS5\" else \"PS5\"))\n", "                None)\n")],
     "F6 add: ...also under a name that says nothing"),
    ("a raw .bin told by an SDK's line", [(" if self.elf and (\"sdk\", c) in self.found),\n", " if (\"sdk\", c) in self.found),\n")],
     "F6 add: ...and a console's own build, and a tool of the user's own"),
    ("the stored file read again for its console",
     [("                                    seen=ident.seen() if ident is not None else None)\n",
       "                                    seen=None)\n")],
     "F6 add: a 300 MiB body streams through a real socket with the process's memory growth under"),
    ("an ELF that stopped half way stored", [("        if cut:\n", "        if False:\n")],
     "F6 add: an ELF that does not hold all of itself is refused"),
)


def perturb_add():
    """Each perturbation on a copy of companion/server.py loaded from a temporary folder: its named
    check goes red; the real module is green."""
    import importlib.util as _ilu
    import tempfile as _tf
    global fails, n
    path = os.path.join(ROOT, "companion", "server.py")
    src = io.open(path, encoding="utf-8").read()
    bad = []
    saved = (fails, n)
    for i, (label, pairs, check) in enumerate(_ADD_PERTURBATIONS):
        cnts = [src.count(o) for o, _nw in pairs]
        if cnts != [1] * len(pairs):
            bad.append("%s: the replacement matched %r times (each must match once)" % (label, cnts))
            continue
        if "--texts" in sys.argv[1:]:
            continue
        psrc = src
        for o, nw in pairs:
            psrc = psrc.replace(o, nw)
        d = _tf.mkdtemp(prefix="pms-payadd-p-")
        p = os.path.join(d, "server_add_%d.py" % i)
        io.open(p, "w", encoding="utf-8").write(psrc)
        try:
            spec = _ilu.spec_from_file_location("server_add_%d" % i, p)
            mod = _ilu.module_from_spec(spec)
            sys.modules[spec.name] = mod
            spec.loader.exec_module(mod)
            mod._real_print = lambda *a, **k: None
        except Exception as e:
            bad.append("%s: the perturbed module did not load (%r)" % (label, e))
            shutil.rmtree(d, ignore_errors=True)
            continue
        fails, n = [], 0
        try:
            add_checks(mod)
        except Exception as e:
            fails.append("raised %r" % e)
        red = [f for f in fails if check in f]
        print("  %-60s %s (%d red)" % (label[:60], "RED" if red else "STILL GREEN", len(fails)))
        if not red:
            bad.append("%s: '%s' did not go red (%s)" % (label, check, "; ".join(fails[:3])))
        sys.modules.pop(spec.name, None)
        shutil.rmtree(d, ignore_errors=True)
    if "--texts" not in sys.argv[1:]:
        import server as _S
        fails, n = [], 0
        add_checks(_S)
        clean = list(fails)
        if clean:
            bad.append("the real module is not green: %s" % "; ".join(clean[:5]))
    fails, n = saved
    own = io.open(os.path.abspath(__file__), encoding="utf-8").read()
    blk = own.split("_ADD_CUR = {", 1)[0].rsplit("# 4.0.0 \"ADD A FILE FROM THIS DEVICE\"", 1)[-1]
    recorded = [x[len("# PERTURBED: "):].split(" -> ")[0].strip()
                for x in blk.splitlines() if x.startswith("# PERTURBED: ")]
    if recorded != [p_[0] for p_ in _ADD_PERTURBATIONS]:
        bad.append("the '# PERTURBED:' lines of the add block are not its perturbations")
    print("perturb (F6 add): %s (%d perturbations)" % ("FAIL" if bad else "OK", len(_ADD_PERTURBATIONS)))
    for b in bad:
        print("   %s" % b)
    return 1 if bad else 0


# =================================================================================================
# 4.0.0 THE CATALOGUE'S NEW LANES (CONTRACT D4, D6, E1, E2, E4, E5, E7, F1, F2, F4, F6) - companion/payloads.py
# =================================================================================================
# Run by main() on the real module, and by `--perturb-lanes` on in-memory copies of companion/payloads.py
# with one behaviour broken each: every perturbation must turn its named check red and asserts that its
# own replacement matched exactly once (nothing on disk is changed). The shared tables are the spec:
# tools/fixtures/sections_cases.json, pkgzone_catalog.json, releases.json (_picks, _release_picks) and
# console_facts_cases.json (stems_query) - the same files the page's and the consoles' tests read. Temporary
# folders and a console made of a dictionary only; nothing here reaches a network.
#
# PERTURBED: the curated fields lose `game` -> E1: every field the contract adds reaches a scanned row and an offer alike
# PERTURBED: source_api left behind when half a source is dropped -> E1: source_api goes with the source it describes
# PERTURBED: a local-only row keeps a repo it was given -> F6: an item with no upstream has none on any lane
# PERTURBED: upstream_lanes asks GitHub about a local-only item -> F6: an item with no upstream has none on any lane
# PERTURBED: the offer of a .bin is an archive again -> E5: an offered .bin payload is "bin", and lands in its own folder
# PERTURBED: a game payload's download goes to Payloads -> F6: a game item's download lands with its game
# PERTURBED: a local-only tile does not say which file -> F6: an item with no upstream is still a tile that says which file to put where
# PERTURBED: a .bin scanned on a PS5 -> E5: a .bin under a PS5 folder is nothing
# PERTURBED: a raw .bin nothing names is runnable -> E5: an unrecognised raw .bin is nobody's, not its folder's project either
# PERTURBED: a 9 MiB raw .bin is searched for markers -> E5: the scan - ELF bytes are an ELF, a raw one is run only when a marker names it
# PERTURBED: an unrecognised raw .bin takes its folder's entry -> E5: an unrecognised raw .bin is nobody's, not its folder's project either
# PERTURBED: the same version's .bin beats its .elf by sha -> E5: of one build as .elf and .bin, the type its entry names is the item
# PERTURBED: a download keeps the release's own name -> E5: a download lands under file_as, replaces the old copy and keeps the version the release's name says
# PERTURBED: a .bin download takes an error page -> E5: a .bin that begins like a page or a JSON document is refused
# PERTURBED: an unknown raw .bin is posted to the loader -> E5: the loader is posted a raw .bin only when the scan recognised it
# PERTURBED: a raw .bin is run on the scan's word alone -> E5: the loader is posted a raw .bin only when the scan recognised it
# PERTURBED: a .bin delivered under an .elf name -> E5: a .bin is delivered as a .bin
# PERTURBED: a .bin's note without its release -> E5: a .bin is delivered as a .bin
# PERTURBED: a PS4 extra replaced whatever its entry says -> E5: a PS4 extra with a place is written, left, or replaced by its own rule
# PERTURBED: a PS4 extra written again over the same bytes -> E5: a PS4 extra with a place is written, left, or replaced by its own rule
# PERTURBED: a noted helper counts for an app that has none -> E4: an app that declares no helper has none, whatever the folder's note says
# PERTURBED: the query has no byte cap -> E7.1: the ?stems= query, case e71-byte-cap-800
# PERTURBED: the query still stops at sixteen -> E7.1: the ?stems= query, case e71-count-cap-48
# PERTURBED: a stem that does not fit is skipped, not the end -> E7.1: the ?stems= query, case e71-prefix-never-best-fit
# PERTURBED: orbis and prospero name no console -> E7.4: the file of a release, pick pps-never-orbis-for-ps5
# PERTURBED: "prospero" matched inside a longer word -> E7.4: a console's name counts only as a word of its own
# PERTURBED: stable_only ignored -> E1: stable_only, release pick pswloader-stable-only
# PERTURBED: with no full release the newest test build is taken -> E1: a project with test builds only has nothing for a stable_only item
# PERTURBED: ten test builds in front and the latest full release is not asked for -> E1: stable_only, release pick pswloader-ten-betas-newer
# PERTURBED: a failed second question is asked again by every row -> E1: a latest full release that could not be read is a failure with its own reason
# PERTURBED: the stable answer is not kept under its key -> E1: the release reader's key stable:<owner>/<name> is answered by a full release
# PERTURBED: the page lane's stable release keeps the pre-release's files -> E1: off GitHub's own page the full release's files are fetched once
# PERTURBED: pkg-zone read as a page -> E7.5: pkg-zone's catalogue, case item-ps5
# PERTURBED: pkg-zone's entry matched by the start of its id -> E7.5: pkg-zone's catalogue, case xplorer-no-ps5
# PERTURBED: only the first of two entries with one id is asked -> E7.5: pkg-zone's catalogue, case edge-twice-ps5
# PERTURBED: the highest release beats the active one -> E7.5: pkg-zone's catalogue, case edge-active
# PERTURBED: the first row's size, active or not -> E7.5: pkg-zone's catalogue, case edge-rows
# PERTURBED: the catalogue is downloaded once per entry -> E7.5: three entries cost one read of the catalogue
# PERTURBED: the installer in the slot proves a program that updated itself -> E7.9: a version file names the version and no bytes
# PERTURBED: the version file does not beat the slot -> E7.9: a version file names the version and no bytes
# PERTURBED: the dead slot's bytes prove Payload Manager -> D4.3: what Payload Manager says it runs names no bytes
# PERTURBED: an unknown running version falls back to the slot -> D4.3: what Payload Manager says it runs names no bytes
# PERTURBED: a data pack's version is not read off the console -> E7.12: a data pack in place is the version its own folder says
# PERTURBED: any version file is the pack's -> E7.12: a data pack in place is the version its own folder says
# PERTURBED: caps default to yes -> D4.3: a console that does not say what it can do can do none of it
# PERTURBED: Payload Manager written into its slot by a console that cannot place it -> D4.1: Payload Manager is placed by a console's own apply, or not at all
# PERTURBED: Payload Manager loaded like any payload -> D4.5: Payload Manager is never asked to load itself
# PERTURBED: a name already taken reads "The console did not take it." -> D4.1: Payload Manager is placed by a console's own apply, or not at all
# PERTURBED: a repository copy read as one of the slots this app writes -> E7.3: a delivery is named after the slot this app writes
# PERTURBED: a repository copy nobody names is left without a name -> E7.3: a repository copy with no version is named for the console
# PERTURBED: defer sent while this PC is what keeps the console busy -> D6: defer=1 goes to a console that can wait, and never for this PC's own transfer
# PERTURBED: defer sent to a console that never heard of it -> D6: defer=1 goes to a console that can wait, and never for this PC's own transfer
# PERTURBED: a refusal's body is thrown away -> E5: a load the console refuses is false and carries the console's own answer
# PERTURBED: a refusal is true -> E5: a load the console refuses is false and carries the console's own answer
# PERTURBED: run-once asked by a GET -> D6, E7.12: run-once and a pack are marked POSTs
# PERTURBED: a data pack is unpacked like any archive -> E7.12: a data pack stays the archive it is
# PERTURBED: a pack's version is not read -> E7.12: a data pack names its own version
# PERTURBED: a pack may go into Payload Manager's own folder -> E7.12: a pack that would replace a folder this app or Payload Manager owns is refused
# PERTURBED: the folders an emulator keeps its games in are not protected -> E7.12: what no pack may replace is one list
# PERTURBED: the jailbreak layer asked before what it emulates -> F1: the section rule, emulates-before-layer
# PERTURBED: a Game Mods path is no game -> F1: the section rule, game-mods-path
# PERTURBED: an unknown section word is taken -> F1: the section rule, unknown-section-ignored
# PERTURBED: the name key lowercases first -> F2: the name key of U+0130
# PERTURBED: no leading strip -> F2: the sort, decorated-and-digit-led
# PERTURBED: empty keys sort first -> F2: the sort, empty-keys-last
# PERTURBED: a tie is broken by code points -> F2: a tie is broken by UTF-16 code units, as the page breaks it
# PERTURBED: a letter missing from the fold -> F2: the fold is exactly the table's
# PERTURBED: "started this boot" from any boot -> F4: started this boot and the game running now
# PERTURBED: any running game is the item's -> F4: started this boot and the game running now
# PERTURBED: an empty list of apps says "not installed" -> E7.10: a console that listed no apps does not say an installer's app is missing
# PERTURBED: Payload Manager never counts as started this boot -> F4: Payload Manager started this boot is read off the console's record
# PERTURBED: local_differs ignores the version rule -> F6: this PC's file is not the console's
# PERTURBED: local_differs by version, not bytes -> F6: this PC's file is not the console's
# PERTURBED: folder_sig takes the item folder's own time -> F6: the folder's fingerprint is the files' - an item folder's own time is not in it
# PERTURBED: an archive opened from another drive stays listed -> C5: an archive on another drive that was opened is superseded by what came out of it
# PERTURBED: an opened archive still stands for the newer one -> C5: an archive on another drive that was opened is superseded by what came out of it
# PERTURBED: a newer archive of the same program is hidden too -> C5: an archive on another drive that was opened is superseded by what came out of it
# PERTURBED: no note says which archive a folder came out of -> C5: an archive on another drive that was opened is superseded by what came out of it
# PERTURBED: the mounters' pair read one way only -> E7.7: the running half of a pair that must never run together
# PERTURBED: Kraken Mount's port is connected to and closed -> E7.7: Kraken Mount's port is asked one question and read
# PERTURBED: a conflict is looked for among what is listed alone -> E7.7: ...by the same answer its tile is green by
# PERTURBED: a udp row's port is dialled -> this PC connects to no port whose row says udp
# PERTURBED: Payload Manager loaded like any other -> run again: case payload-manager
# PERTURBED: a kstuff that is loaded is loaded again -> run again: case kstuff-loaded
# PERTURBED: a kstuff that runs is judged like any payload -> run again: case kstuff-runs
# PERTURBED: a PS4 payload is restarted -> run again: case ps4-debugger-by-its-start
# PERTURBED: one that takes its own copy's place is restarted -> run again: case omnipad-runs
# PERTURBED: ...and loaded under a game that stands on it -> run again: case kraken-runs-game
# PERTURBED: the catalogue's own game guard is not asked there -> run again: case pps-runs-game
# PERTURBED: a debugger that holds its port is restarted -> run again: case ps5debug-runs
# PERTURBED: a mod this app cannot stop is restarted -> run again: case leonida-runs
# PERTURBED: a mod that has a process of its own name is taken for one that has none -> run again: case vi-patch-runs
# PERTURBED: one that goes on when its game is closed takes a new copy with the game's next start -> run again: case lpz-runs
# PERTURBED: a mod that works in the running game is loaded beside itself -> run again: case patch-worked-in-this-game (REWRITTEN 4.0.3: was unlockfps-worked-in-this-game)
# PERTURBED: a press that a game holds back is refused -> run again: case shadowmount-runs-game
# PERTURBED: what a game item needs is not read -> what an item needs running is read from its entry and its game block
# PERTURBED: only the copy a payload starts from is held against this PC's -> newest copy: only this app's folder is newer
# PERTURBED: a copy the console cannot name has no version -> newest copy: a newer copy only this PC can name
# PERTURBED: ...or any project's -> newest copy: another project's number is none of this one's
# PERTURBED: the very same bytes are called newer by their name -> newest copy: the same bytes, whatever each side calls them
# PERTURBED: a day is ranked as a version -> newest copy: a day is no version
# PERTURBED: a number only a file's name gives keeps nothing back -> newest copy: this PC's number is only its file's name: kept back by it
# PERTURBED: ...and sends it -> newest copy: ...and never sent by it
# PERTURBED: a delivery is ranked by this PC's file, not by its release -> newest copy: an app is never put over a newer one
# PERTURBED: the copy that runs is not asked -> newest copy: what runs is newer than every file
# PERTURBED: ...or only where the slot has other bytes -> newest copy: a newer one runs over these bytes in the slot
# PERTURBED: ...or only where the console can name it -> newest copy: ...that only this PC can name
# PERTURBED: what a program says of itself is not asked -> newest copy: it has updated itself since
# PERTURBED: the note's number keeps nothing back -> newest copy: a console that names no bytes is sent this PC's, never over one its note says is newer
# PERTURBED: the copy in Payload Manager's repository is none -> newest copy: Payload Manager's repository holds the newer one
# PERTURBED: Payload Manager's dead slot counts, and what waits for its next start does not -> newest copy: Payload Manager's is the one that runs, and the one that waits
# PERTURBED: a copy nobody can rank is older than what is at work -> newest copy: a start would put the console back only where each copy of it is proven older
# PERTURBED: ...or one that is the same -> newest copy: a start would put the console back only where each copy of it is proven older
# PERTURBED: the repository's copy starts before one that is as new -> newest copy: Payload Manager's repository copy is started where it is the newest
# PERTURBED: ...from any path -> newest copy: Payload Manager's repository copy is started where it is the newest
# PERTURBED: a homebrew enabler that was loaded is no conflict once its process is gone -> E7.7: ...and of two homebrew enablers the one that was loaded in this boot
# PERTURBED: the console's own copy counts as the newer one by being another -> newest copy: the console's own newer one, by the names either side has
# PERTURBED: own numbers are ranked -> newest copy: numbers of its own rank nothing
# PERTURBED: the slot alone decides whether a Run sends -> newest copy: a console that names no bytes is sent this PC's, never over one its note says is newer
# PERTURBED: a file nobody publishes is ranked like any other -> newest copy: a file nobody publishes and that differs goes
# PERTURBED: ...and sent though the console has it -> newest copy: ...the same bytes do not
# PERTURBED: another project's copy counts where none is marked -> newest copy: what a delivery would write over counts where the console marks no first copy
# PERTURBED: ...and where none is marked, none counts -> newest copy: what a delivery would write over counts where the console marks no first copy
# PERTURBED: a folder app's copies elsewhere are not asked -> newest copy: an app is never put over a newer one
# PERTURBED: the record of OnionHEN's start counts for the whole boot -> once per boot: one whose process is known
# PERTURBED: ...a list nobody asked for it is proof -> once per boot: one whose process is known
# PERTURBED: ...and a start of a moment ago counts for nothing -> once per boot: one whose process is known
# PERTURBED: the console is asked for a start without the mark -> a start of a copy that may lie in Payload Manager's folder alone is a marked POST
# PERTURBED: again=1 goes to a console that never heard of it -> a start of a copy that may lie in Payload Manager's folder alone is a marked POST
# PERTURBED: a release with no file for the item is one -> a press decides by the release this PC has read already
# PERTURBED: a test build read for an item that takes full releases -> a press decides by the release this PC has read already
# PERTURBED: (catalogue) SwitchLauncher filed under apps -> F1: every curated entry carries the section the table gives it
# PERTURBED: (catalogue) a game's payload filed under tools -> F4: a `game` block and the games section are the same entries
# PERTURBED: (catalogue) a `when` the page has no word for -> F4: vi-patch says when to send it, what it does and for which game
# PERTURBED: (catalogue) a mod carries its game's title_id -> F4: vi-patch carries no title_id of its own
# PERTURBED: (catalogue) a game payload starts by itself -> F4: vi-patch never starts by itself
# PERTURBED: (catalogue) a conflict with an entry there is none of -> F4: what an entry requires or conflicts with is an entry
# PERTURBED: (catalogue) a game payload embedded in the PS5 build -> F4: no game item is embedded in a console build but the one its entry says this app brings
# PERTURBED: (catalogue) Leonida Menu given a project -> F6: the one item with no upstream names none, comes with the app, and says whose it is
# PERTURBED: (catalogue) a pkg-zone package's length taken for proof -> E7.5: an entry read out of pkg-zone's catalogue never takes a length for proof
# PERTURBED: (catalogue) ps5debug-NG's command port asked -> F7: ps5debug-ng is never started as a side effect
# PERTURBED: (catalogue) ps5debug-NG's beacon asked by a connect -> F7: ps5debug-ng is never started as a side effect
# PERTURBED: [index.html] phbPaintTile's `absent` without the console's own copy -> "the tile calls something unreachable only when nobody can get it"; out of reach before at work in the tile's colour -> "at work is decided BEFORE out of reach"
# PERTURBED: [index.html] phbTileLine asks it.here for "Not on the PS5 yet" -> "...and no line of a tile is decided by which machine has the file"
# PERTURBED: [index.html] phbActs without phbFetchRun -> "a payload the console can download offers run"
# PERTURBED: [index.html] phbQuestion asks for the jailbreak layer, and not for an entry's own warning -> "...and pressing a stopped jailbreak-layer payload does it", "...and pressing a stopped payload with a warning of its own asks"
# PERTURBED: (catalogue) ps5debug-NG asks before it runs again -> F7: the entries whose first press asks are the ones whose start costs something
# PERTURBED: (catalogue) a start of Leonida Menu counts until the next boot -> a start counts for a homebrew enabler and a debugger that leave no process
# PERTURBED: (catalogue) LPZ Framegen ends with its game -> which game items go on when their game is closed
# PERTURBED: (catalogue) the FPS unlocker's start counts for the whole boot -> a start counts for a homebrew enabler and a debugger that leave no process
# PERTURBED: (catalogue) OnionHEN looked for under its file's name -> the four that run under another name than their file's say which
# PERTURBED: (catalogue) a process name Payload Manager cuts short -> the four that run under another name than their file's say which
# PERTURBED: (catalogue) Leonida Menu no longer says what it needs -> F7: ...and what needs one says so
# PERTURBED: (catalogue) the page knows no system names -> E7.4: the page's choice of a release's file, on every pick of the table
# PERTURBED: (catalogue) a letter the renamer folds differently -> F2: the renamer's fold is the name key's
# PERTURBED: (catalogue) OnionHEN's nightlies taken again -> E1: stable_only is on the projects that publish test builds beside their releases
# PERTURBED: (catalogue) Playden's betas taken again -> E1: stable_only is on the projects that publish test builds beside their releases
# PERTURBED: (catalogue) stable_only gone from the four entries that had it first -> E1: stable_only is on the projects that publish test builds beside their releases
# PERTURBED: (catalogue) the PS5 Linux loader lands under each release's own name -> E5: the file a payload's release names is the one a console knows it by
# PERTURBED: (catalogue) Kstuff-NG is called what its file is called -> once per boot: a kstuff or a HEN is one whatever its file is called
# PERTURBED: (catalogue) ...and OnionHEN -> once per boot: a kstuff or a HEN is one whatever its file is called
# PERTURBED: (catalogue) the PS5 Linux loader asks no more than the jailbreak question -> F7: ps5-linux-loader's question says it ends in rest mode
# PERTURBED: (catalogue) PS4Mount says nothing before its first start -> F7: ps4mount's question says what rest mode does to the console
# PERTURBED: (catalogue) ps5-mvfg and the FPS Unlocker forget each other -> F4: two items that change one game's frames ask before they run together
# PERTURBED: (catalogue) the FPS Unlocker forgets PS Patch System -> F4: two items that change one game's frames ask before they run together
# PERTURBED: (catalogue) Android TV's needle takes the Android 16 package -> E3: Android TV 13 and 16 are two programs
# PERTURBED: (catalogue) VCFG is a tool again -> F4: an item that generates frames says so
# PERTURBED: (catalogue) ProsperoEden links to a page that is gone -> E4: an entry whose project moved names where it is now (REWRITTEN 4.0.3)
# PERTURBED: (catalogue) NoUpdate links to its page that is gone -> E4: an entry whose project is gone names no project and no page (4.0.3)
# PERTURBED: (catalogue) Playden's older note beaten by any newer number -> E4: FAKE77031 says in `note_param`
# PERTURBED: (catalogue) a pkg-zone entry that names another id -> E3: a pkg-zone entry is found by its own title id
# PERTURBED: (catalogue) HyperHEN without its Byepervisor step -> E4: hyperhen says in `needs`
# PERTURBED: (catalogue) Byepervisor Reborn's builds nowhere to be found -> E4: byepervisor-reborn says in `note`
# PERTURBED: (catalogue) MihawkOS untested on 13.60 again -> E4: PPSA99170 says in `fw`
# PERTURBED: (catalogue) MihawkOS beside any homebrew enabler -> E4: PPSA99170 says in `needs`
# PERTURBED: (catalogue) a source-only row that promises to pick a file up by itself -> E4: ATVX13001 says in `note_source_only`
# PERTURBED: (catalogue) XCloud4 forgets the sign-in for ever -> E4: XCLD00003 says in `note`
# PERTURBED: (catalogue) XCloud4's releases all one length -> E4: XCLD00003 says in `note_assets`
# PERTURBED: (catalogue) PS5 Bazzite Deck without 10.xx -> E4: ps5-bazzite-deck says in `fw`
# PERTURBED: (catalogue) PS5SX2 on 13.60 only -> E4: ps5sx2 says in `fw`
# PERTURBED: (catalogue) Porpoise needs nothing -> E4: porpoise says in `needs`
# PERTURBED: (catalogue) LPZ Framegen for one game version -> E4: lpz-framegen names both game versions its README does
# PERTURBED: (catalogue) the WebKit installer without its one restart -> E4: webkit-autoloader-installer says in `note`
# PERTURBED: (catalogue) Itemzflow's one GitHub release -> E4: ITEM00001 says in `note_own_numbers`
# PERTURBED: (catalogue) ps5-mvfg asks its renamed project again -> 4.0.4 E2: ps5-mvfg asks no lane
# PERTURBED: (catalogue) the PS5 Linux loader taken from its old home -> 4.0.4 E2: the PS5 Linux loader is taken from soniciso1/ps5-linux
# PERTURBED: (catalogue) the two OmniPads run together -> 4.0.4 E2: OmniPad CE, which goes to 14.42, and OmniPad PS5 never run together
# PERTURBED: (catalogue) Leonida Enhanced Edition's test builds taken -> 4.0.4 E2: Leonida Enhanced Edition takes its releases
# PERTURBED: (catalogue) PS5SX3 put in one folder, which removes the other copy with its games -> 4.0.4 E1: the new apps name their title id
# PERTURBED: (catalogue) SwanStationPS5 given a range its maker never states -> 4.0.4 E1: a firmware range only where its maker states one
# PERTURBED: (catalogue) a new payload told by no marker -> 4.0.4 E1: the new payloads are tools for the PS5
# PERTURBED: (catalogue) OrbisWeb's reason forgotten -> 4.0.4 E3: what was read and left out is named with its reason
# PERTURBED: (catalogue) ps5-mvfg a source-only entry with no successor -> 4.0.4 E2: ps5-mvfg asks no lane
# PERTURBED: (catalogue) ps5-mvfg's successor no entry of the catalogue -> 4.0.4 E2: a source_only that names an entry names the one that took its place
# PERTURBED: (catalogue) something held for a decision back in the public table -> 4.0.4 E3: what was read and left out is named with its reason
# PERTURBED: (catalogue) the digests' canary in the public table, a word that names nothing -> 4.0.4 E3: what was read and left out is named with its reason - none of it by a name the public text never carries
# PERTURBED: (catalogue) the digests' canary in a tracked file -> 4.0.4 E3: no tracked file carries a name the public text never carries
# PERTURBED: (catalogue) the tracked files read without this one -> 4.0.4 E3: no tracked file carries a name the public text never carries
# PERTURBED: (catalogue) Garlic SaveMgr back in the catalogue -> 4.0.4 E3: what was read and left out is named with its reason
# PERTURBED: (catalogue) SwanStationPS5's build-tool pre-releases taken again -> E1: stable_only is on the projects that publish test builds beside their releases
# PERTURBED: (catalogue) Mupen64Plus PS5's pre-releases taken again -> E1: stable_only is on the projects that publish test builds beside their releases
# PERTURBED: (catalogue) Mupen64Plus PS5's cartridge types back in rom_homes -> 4.0.4 E5: every home an emulator's rom_homes names is one Send from this device files a game in
# PERTURBED: (catalogue) FBNeo PS5's archives back in rom_homes -> 4.0.4 E5: every home an emulator's rom_homes names is one Send from this device files a game in
# PERTURBED: (catalogue) PS5SX3 says nothing of KB-RPCS3 before it is installed -> 4.0.4 E6: PS5SX3 says before it is installed that it and KB-RPCS3 overwrite each other's files
# PERTURBED: (catalogue) PS5SX3's tooltip without its ShadowMountPlus floor -> 4.0.4 E6: ...and its tooltip still says it needs kstuff, ShadowMountPlus 1.7beta5 or newer and your own PS3 firmware
# PERTURBED: (catalogue) Mariachii takes its source tarball -> 4.0.4 R2: every release the fixture holds gives each new entry its own file
# PERTURBED: (catalogue) nexHEN's PS5 entry takes the PS4 build -> 4.0.4 R1: the six projects are the entries read
# PERTURBED: (catalogue) EglantinePS5's needle pinned to one release -> 4.0.4 R2: every release the fixture holds gives each new entry its own file
# PERTURBED: (catalogue) RecompStore's own number read as its tag -> 4.0.4 R3: param_is_tag where every release's param.json is its tag's numbers
# PERTURBED: (catalogue) nexHEN's version read out of either console's line -> 4.0.4 R3: param_is_tag where every release's param.json is its tag's numbers
# PERTURBED: (catalogue) Mariachii given stable_only -> 4.0.4 R4: no stable_only on the two projects with pre-releases only
# PERTURBED: (catalogue) nexHEN started without its kstuff -> 4.0.4 R5: nexHEN is the jailbreak layer
# PERTURBED: (catalogue) nexHEN's PS4 build offered -> 4.0.4 R5: nexHEN is the jailbreak layer
# PERTURBED: (catalogue) nexHEN's question without its 14.xx crash -> 4.0.4 R5: nexHEN's question says that v1.50 can crash the home screen on 14.xx
# PERTURBED: (catalogue) ProsperoStore given a range its makers never state -> 4.0.4 R6: a firmware range only where its makers state one
# PERTURBED: (catalogue) nexHEN back among what is left out -> 4.0.4 R7: RecompStore and nexHEN, entries now, are no longer named among what is left out
# PERTURBED: (catalogue) Overdrive taken off the stores line -> 4.0.4 R7: the two stores read and not added
# PERTURBED: (catalogue) BlackBox taken off the stores line -> 4.0.4 R7: the two stores read and not added
_C4_FIELDS = ("section", "game", "conflicts", "overrides", "local_only", "file_as", "stable_only", "pack_dir",
              "installs", "version_file", "rom_homes", "confirm_note", "stays", "requires")


def _fx4(name):
    with io.open(os.path.join(HERE, "fixtures", name), encoding="utf-8") as f:
        return json.load(f)


class _C4Console(object):
    """A console that is a dictionary of files: the bridge calls payloads.py makes, every write recorded."""

    def __init__(self, files=None, platform="PS4", ip="10.255.0.7"):
        self.ip, self.files, self.writes = ip, dict(files or {}), []
        self.platform = platform
        self.loaded = []
        self.pldmgr = types.SimpleNamespace(load=lambda p: self.loaded.append(p) or True, layout=lambda: 2,
                                            listing=lambda: {"items": []})

    def fs_list(self, d, timeout=15):
        rows = [{"name": p.rsplit("/", 1)[1], "size": len(b), "dir": False} for p, b in self.files.items()
                if p.rsplit("/", 1)[0] == d]
        return rows if rows or d in ("/data", "/data/payloads", "/data/pkg-mutant-shop/payloads") else None

    def fs_read(self, p, timeout=20):
        return self.files.get(p)

    def fs_write(self, p, data, size=None, timeout=60):
        b = data.read() if hasattr(data, "read") else bytes(data)
        self.files[p] = b
        self.writes.append(p)
        return True


def _c4_raw(text, pad=200):
    """A raw PS4 payload: code, no ELF."""
    return b"\xe9\x10\x00\x00" + b"\x90" * 60 + text.encode("utf-8") + b"\x00" * pad


_C4_CUR = {
    "ignore": [],
    "payloads": {
        "dbg": {"title": "Dbg", "platform": "PS4", "catalog": True, "repo": "x/dbg", "asset": "dbg-ng",
                "ext": ".bin", "file_as": "dbg-ng.bin", "marker": "TST-DBG-MARK", "ver_re": "TST-DBG v([0-9.]+)",
                "layer": "jailbreak"},
        "both": {"title": "Both", "platform": "PS4", "catalog": True, "repo": "x/both", "asset": "both",
                 "ext": ".elf", "marker": "TST-BOTH-MARK"},
        "mod": {"title": "Mod", "platform": "PS5", "catalog": True, "repo": "x/mod", "asset": "mod",
                "ext": ".elf", "marker": "TST-MOD-MARK", "section": "games",
                "game": {"name": "Some Game", "folder": "SG", "title_ids": ["PPSA00001"], "when": "before"}},
        "lonely": {"title": "Lonely", "platform": "PS5", "catalog": True, "repo": "x/never", "local_only": True,
                   "source_index": "https://example.invalid/x", "source_match": "/a/", "ext": ".elf",
                   "marker": "LonelyTool ", "section": "games",
                   "game": {"name": "Some Game", "folder": "SG", "title_ids": ["PPSA00001"], "when": "running"}},
    },
    "homebrews": {
        "pack-x": {"title": "Pack X", "platform": "PS5", "catalog": True, "repo": "x/pack", "asset": "pack",
                 "ext": ".zip", "pack_dir": {"ui": "/data/emu/launchers/ui"}},
        "ONEF00001": {"title": "One F", "platform": "PS4", "catalog": True, "repo": "x/onef", "ext": ".pkg",
                      "asset": "onef_companion",
                      "extras": [{"asset": "onef", "ext": ".bin", "stem": "onef",
                                  "place": "/data/payloads/onef.bin", "replace_on_update": True},
                                 {"asset": "kept", "ext": ".dat", "place": "/data/onef/kept.dat"}]},
    },
}


def _c4_fields(PM):
    """E1: the fields, on both kinds of row; F6: an item with no upstream; where a game's mod goes."""
    vals = {"section": "games", "game": {"name": "G", "folder": "G", "title_ids": ["PPSA00009"]},
            "conflicts": ["other"], "overrides": ["other"], "local_only": False, "file_as": "one.elf",
            "stable_only": True, "pack_dir": {"ui": "/data/a/b/ui"}, "installs": "PPSA00010",
            "version_file": "/data/v.txt", "rom_homes": {"iso": "/data/emu/games"}, "confirm_note": "A sentence.",
            "stays": "boot", "requires": ["other"]}
    ok(set(_C4_FIELDS) <= set(PM.CURATED_FIELDS) and set(vals) == set(_C4_FIELDS),
       "E1: the fourteen new fields are in the one list both kinds of row are made from",
       repr(sorted(set(_C4_FIELDS) - set(PM.CURATED_FIELDS))))
    ent = dict(vals, title="New One", platform="PS5", catalog=True, repo="x/new", asset="new", ext=".elf",
               marker="TST-NEW-MARK", source_index="https://example.invalid/api/v1/catalog",
               source_match="/download/ps5/NEWW00001/", source_api="pkg-zone")
    cur = {"payloads": {"newone": ent}, "homebrews": {}}
    tmp = tempfile.mkdtemp(prefix="pms-e1-")
    try:
        offer = PM.build(tmp, cur, known={})["items"]
        _w2a_put(tmp, "Payloads/PS5/New One/x.elf", _w2a_elf("TST-NEW-MARK"))
        held = PM.build(tmp, cur, known={})["items"]
        bad = [(k, (r or [{}])[0].get(k)) for k in vals for r in (offer, held)
               if not r or r[0].get(k) != vals[k]]
        ok(len(offer) == 1 and offer[0].get("offer") and len(held) == 1 and not held[0].get("offer") and not bad,
           "E1: every field the contract adds reaches a scanned row and an offer alike", repr(bad))
        half = {"payloads": {"h": dict(ent, source_match="")}, "homebrews": {}}
        a = [PM.build(os.path.join(tmp, d), c, known={})["items"][0] for d, c in (("", cur), ("", half))]
        hb = {"payloads": {}, "homebrews": {"NEWW00001": {"title": "Z", "platform": "PS5", "catalog": True,
                                                          "ext": ".pkg", "source_api": "pkg-zone"}}}
        os.makedirs(os.path.join(tmp, "e"))
        z = PM.build(os.path.join(tmp, "e"), hb, known={})["items"][0]
        ok(a[0].get("source_api") == "pkg-zone" and "source_api" not in z and "source_index" not in z,
           "E1: source_api goes with the source it describes, and never without it", repr((a[0].get("source_api"), z)))

        # F6: no upstream, on any lane, whatever the entry or a row of it says.
        rows = dict((i["id"], i) for i in PM.build(os.path.join(tmp, "e"), _C4_CUR, known={})["items"])
        lone = rows.get("lonely") or {}
        real = PM.github_latest
        asked = []
        PM.github_latest = lambda repo, **kw: asked.append(repo) or {"tag": "v9", "assets": [
            {"name": "lonely.elf", "size": 1, "url": "u"}]}
        try:
            rel, _t = PM.upstream_lanes(dict(lone, repo="x/never"))
        finally:
            PM.github_latest = real
        ok(lone.get("repo") is None and "source_index" not in lone and PM.source_key(dict(
            lone, source_index="https://e.invalid/x", source_match="/a/")) == ""
           and rel.get("error_code") == "no-upstream" and not asked,
           "F6: an item with no upstream has none on any lane", repr((lone, rel, asked)))
        ok(lone.get("offer") and lone.get("have") is False and lone.get("local_only") is True
           and lone.get("dest_dir") == "Game Mods/PS5/SG" and lone.get("drop_file") == "LonelyTool_v*.elf"
           and PM.item_stem(lone) == "lonely" and lone.get("section") == "games",
           "F6: an item with no upstream is still a tile that says which file to put where, and its console "
           "copy is known by its entry's name", repr(lone))
        mod = rows.get("mod") or {}
        ok(mod.get("dest_dir") == "Game Mods/PS5/SG/Mod" and (rows.get("both") or {}).get("dest_dir")
           == "Payloads/PS4/Both" and not mod.get("drop_file"),
           "F6: a game item's download lands with its game, in a folder of its own; any other in Payloads",
           repr((mod.get("dest_dir"), (rows.get("both") or {}).get("dest_dir"))))
        dbg = rows.get("dbg") or {}
        ok(dbg.get("shape") == "bin" and dbg.get("dest_dir") == "Payloads/PS4/Dbg"
           and PM.item_stem(dbg) == "dbg-ng" and (rows.get("both") or {}).get("shape") == "elf",
           "E5: an offered .bin payload is \"bin\", and lands in its own folder", repr(dbg))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _c4_bin_scan(PM):
    """E5: what a .bin in a PS4 folder is, and never on a PS5."""
    tmp = tempfile.mkdtemp(prefix="pms-e5-")
    try:
        _w2a_put(tmp, "Payloads/PS4/Dbg/dbg-ng_v1.3.4_release_2026-11-05.bin", _c4_raw("TST-DBG-MARK TST-DBG v1.3.4"))
        _w2a_put(tmp, "Payloads/PS4/Elfish/dbg-ng.bin", _w2a_elf("TST-DBG-MARK TST-DBG v1.2", 50))
        _w2a_put(tmp, "Payloads/PS4/Both/both.elf", _w2a_elf("TST-BOTH-MARK", 1))
        # the .bin hashes lower than the .elf, so only the type can make the .elf the item
        esha = hashlib.sha256(_w2a_elf("TST-BOTH-MARK", 1)).hexdigest()
        for pad in range(1, 400):
            if hashlib.sha256(_c4_raw("TST-BOTH-MARK", pad)).hexdigest() < esha:
                break
        _w2a_put(tmp, "Payloads/PS4/Both/both.bin", _c4_raw("TST-BOTH-MARK", pad))
        _w2a_put(tmp, "Payloads/PS4/Both/stranger.bin", _c4_raw("nobody"))
        big = _w2a_put(tmp, "Payloads/PS4/Disc/game.bin", _c4_raw("TST-DBG-MARK"))
        with io.open(big, "r+b") as f:
            f.truncate(PM.RAW_BIN_MAX)
        _w2a_put(tmp, "Payloads/PS5/Dbg/dbg-ng.bin", _c4_raw("TST-DBG-MARK"))
        _w2a_put(tmp, "Game Mods/PS4/SG/raw-mod.bin", _c4_raw("nobody"))
        _w2a_put(tmp, "Game Mods/PS4/SG/Dbg/dbg-ng.bin", _c4_raw("TST-DBG-MARK TST-DBG v1.3.3"))
        _w2a_put(tmp, "Game Mods/PS5/SG/raw-mod.bin", _c4_raw("nobody"))
        cat = PM.build(tmp, _C4_CUR, known={})
        rows = dict((i["path"], i) for i in cat["items"] if i.get("path"))
        ok(not [p for p in rows if "/PS5/" in p], "E5: a .bin under a PS5 folder is nothing", repr(sorted(rows)))
        pick = lambda p, *ks: tuple((rows.get(p) or {}).get(k) for k in ks)                     # noqa: E731
        a = pick("Payloads/PS4/Dbg/dbg-ng_v1.3.4_release_2026-11-05.bin", "id", "shape", "runnable", "version",
                 "version_from", "repo")
        b = pick("Payloads/PS4/Elfish/dbg-ng.bin", "id", "shape", "runnable", "version")
        c = pick("Payloads/PS4/Disc/game.bin", "shape", "runnable", "sha256", "curated_key")
        ok(a == ("dbg", "bin", True, "1.3.4", "file", "x/dbg") and b == ("dbg", "elf", None, "1.2")
           and c == ("bin", False, "", ""),
           "E5: the scan - ELF bytes are an ELF, a raw one is run only when a marker names it and it is under "
           "8 MiB, and a disc image named .bin is neither searched nor hashed", repr((a, b, c)))
        s = rows.get("Payloads/PS4/Both/stranger.bin") or {}
        ok(s.get("runnable") is False and s.get("id") == "both-stranger" and s.get("repo") is None
           and not s.get("curated") and s.get("title") == "stranger" and not s.get("layer"),
           "E5: an unrecognised raw .bin is nobody's, not its folder's project either", repr(s))
        e, r = rows.get("Payloads/PS4/Both/both.elf") or {}, rows.get("Payloads/PS4/Both/both.bin") or {}
        ok(e.get("id") == r.get("id") == "both" and not e.get("superseded") and r.get("superseded") is True
           and r["sha256"] < e["sha256"],
           "E5: of one build as .elf and .bin, the type its entry names is the item", repr((e, r))[:400])
        g = pick("Game Mods/PS4/SG/raw-mod.bin", "id", "shape", "runnable", "section")
        g2 = pick("Game Mods/PS4/SG/Dbg/dbg-ng.bin", "id", "shape", "runnable", "version")
        ok(g == ("sg-raw-mod", "bin", False, "games") and g2 == ("dbg", "bin", True, "1.3.3"),
           "E5: Game Mods of a PS4 takes a .bin by the same rule", repr((g, g2)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _c4_bin_lanes(PM):
    """E5: the download, the loader, the delivery and the files a PS4 package needs beside it."""
    import urllib.request as _ur
    tmp = tempfile.mkdtemp(prefix="pms-e5l-")
    try:
        root = os.path.join(tmp, "Mutant Shop")
        cfg = {"payloads": {"root": root}}
        old = _w2a_put(root, "Payloads/PS4/Dbg/dbg-ng_v1.3.2_release_2026-09-20.bin",
                       _c4_raw("TST-DBG-MARK TST-DBG v1.3.2"))
        it = next(i for i in PM.build(root, _C4_CUR, known={})["items"] if i["id"] == "dbg" and i.get("path"))
        new = _c4_raw("TST-DBG-MARK TST-DBG v1.3.4")
        srcf = _w2a_put(tmp, "net/dbg-ng_v1.3.4_release_2026-11-05.bin", new)
        url = "file:///" + srcf.replace("\\", "/")
        asset = {"name": os.path.basename(srcf), "size": len(new), "url": url,
                 "digest": "sha256:" + hashlib.sha256(new).hexdigest()}
        info = {}
        okd, msg, ver = PM.download_asset(cfg, it, asset, info=info)
        here = sorted(os.listdir(os.path.dirname(old)))
        ok(okd and here == ["dbg-ng.bin"] and ver == "1.3.4" and "dbg-ng.bin" in msg
           and info.get("name") == "dbg-ng.bin",
           "E5: a download lands under file_as, replaces the old copy and keeps the version the release's name "
           "says", repr((okd, msg, ver, here)))
        dest = os.path.join(os.path.dirname(old), "dbg-ng.bin")
        bad = []
        for body in (b"<!doctype html><title>404</title>", b'{"error":"Package not found."}', b""):
            e = _w2a_put(tmp, "net/err.bin", body)
            # (no marker: what begins like a page is refused for that alone)
            o2, m2, _v = PM.download_asset(cfg, dict(it, marker=""), {"name": "dbg-ng_v1.4.bin", "size": 0, "url":
                                                     "file:///" + e.replace("\\", "/")})
            if o2 or io.open(dest, "rb").read() != new:
                bad.append((body[:10], m2))
        ok(not bad and PM._magic_ok(dest, "dbg-ng.bin"),
           "E5: a .bin that begins like a page or a JSON document is refused, and the old copy stays", repr(bad))

        # the loader: one POST, only of a known raw payload (or of ELF bytes)
        posts, real = [], _ur.urlopen

        class _R(object):
            def read(self, *a):
                return b""

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def _open(req, timeout=0):
            posts.append((getattr(req, "full_url", req), getattr(req, "data", None)))
            return _R()
        it = next(i for i in PM.build(root, _C4_CUR, known={})["items"] if i["id"] == "dbg" and i.get("path"))
        stranger = _w2a_put(root, "Payloads/PS4/Odd/odd.bin", _c4_raw("nobody"))
        elfb = _w2a_put(root, "Payloads/PS4/Odd/elf.bin", _w2a_elf("anything", 40))
        rows = dict((i.get("file"), i) for i in PM.build(root, _C4_CUR, known={})["items"] if i.get("path"))
        _ur.urlopen = _open
        try:
            good = PM.send_ps4("10.255.0.7", cfg, it)
            n_good = len(posts)
            no = PM.send_ps4("10.255.0.7", cfg, rows["odd.bin"])
            # marked runnable by a stale row, but the bytes are not that project's any more
            no2 = PM.send_ps4("10.255.0.7", cfg, dict(it, path="Payloads/PS4/Odd/odd.bin", file="odd.bin"))
            n_no = len(posts)
            asis = PM.send_ps4("10.255.0.7", cfg, rows["elf.bin"])
        finally:
            _ur.urlopen = real
        ok(good[0] and n_good == 1 and posts[0] == ("http://10.255.0.7:9090/", new) and not no[0] and not no2[0]
           and n_no == 1 and "not recognised" in no[1] and asis[0] and len(posts) == 2
           and stranger and elfb,
           "E5: the loader is posted a raw .bin only when the scan recognised it and the bytes still carry its "
           "marker; ELF bytes go under any name", repr((good, no, no2, asis, len(posts))))

        # the delivery: a .bin is a .bin in both folders, with the note that lets the PS4 run it
        rec, jr = [], PM.console_record
        PM.console_record = lambda ip, **kw: rec.append(kw) or True
        applied, ja = [], PM.console_apply
        PM.console_apply = lambda *a, **kw: applied.append((a, kw)) or (200, {"ok": True})
        try:
            con = _C4Console()
            cst = {"api": 2, "have_x": {}, "gh": {}, "live": set(), "caps": {}}
            r = PM.deploy_payload(con, cfg, it, cst, tag="1.3.4", host="PC")
            note = con.files.get("/data/pkg-mutant-shop/payloads/.dbg-ng.ver", b"").decode("utf-8")
            sha = hashlib.sha256(new).hexdigest()
            con2 = _C4Console(con.files)
            r2 = PM.deploy_payload(con2, cfg, it, dict(cst, have_x={"dbg-ng": {"f": "dbg-ng.bin", "sha": sha}}),
                                   tag="1.3.4", host="PC")
            con3 = _C4Console()
            r3 = PM.deploy_payload(con3, cfg, rows["odd.bin"], cst, tag="", host="PC")
        finally:
            PM.console_record, PM.console_apply = jr, ja
        p = PM.parse_note(note) if note else {}
        ok(r["ok"] and not applied and sorted(con.files) == [
            "/data/payloads/dbg-ng.bin", "/data/pkg-mutant-shop/payloads/.dbg-ng.ver",
            "/data/pkg-mutant-shop/payloads/dbg-ng.bin"] and con.files["/data/payloads/dbg-ng.bin"] == new
           and p.get("tag") == "1.3.4" and p.get("sha") == sha and p.get("by") == "pc"
           and [x.get("name") for x in rec] == ["dbg-ng.bin", "dbg-ng.bin"] and r["staged"] == "/data/payloads/dbg-ng.bin"
           and r2["ok"] and r2["bytes"] == 0 and [w for w in con2.writes if w.endswith(".bin")] == []
           and not r3["ok"] and r3["error_code"] == "not-runnable" and not con3.writes,
           "E5: a .bin is delivered as a .bin into both folders with the note that names it, is not sent again, "
           "and one nothing names is not delivered at all", repr((r, p, sorted(con.files), r2["steps"], r3))[:700])

        # the files a PS4 package needs beside it
        PB = _w2a_pb()
        _w2a_put(root, "Homebrews/PS4/One F/onef_companion.pkg", PB.cnt(title="One F", title_id="ONEF00001"))
        svc, kept = b"SERVICE-2" + b"\x00" * 40, b"KEPT-2"
        _w2a_put(root, "Homebrews/PS4/One F/onef.bin", svc)
        _w2a_put(root, "Homebrews/PS4/One F/kept.dat", kept)
        app = next(i for i in PM.build(root, _C4_CUR, known={})["items"] if i.get("title_id") == "ONEF00001"
                   and i.get("path"))
        c1 = _C4Console({"/data/onef/x": b""})
        s1 = PM.send_helpers(c1, cfg, app)
        c2 = _C4Console({"/data/payloads/onef.bin": b"SERVICE-1" + b"\x00" * 40, "/data/onef/kept.dat": b"KEPT-1"})
        s2 = PM.send_helpers(c2, cfg, app)
        c3 = _C4Console(c1.files)
        s3 = PM.send_helpers(c3, cfg, app)
        c4 = _C4Console({"/data/onef/x": b""})
        s4 = PM.send_helpers(c4, cfg, app, dry_run=True)
        ok(s1[0] and s1[2] == 2 and c1.files["/data/payloads/onef.bin"] == svc and not c1.loaded
           and s2[0] and c2.writes == ["/data/payloads/onef.bin"] and c2.files["/data/onef/kept.dat"] == b"KEPT-1"
           and "left as it is" in s2[1] and s3 == (True, "", 0) and not c3.writes and not c4.writes and s4[2] == 0,
           "E5: a PS4 extra with a place is written, left, or replaced by its own rule, and never started",
           repr((s1, s2, s3, c2.writes, s4)))
        ok(PM.send_helpers(_C4Console(platform="PS5"), cfg, dict(app, platform="PS5"))[2] == 0,
           "E5: ...and that lane is the PS4's alone")

        # E4: a helper an app no longer declares is not delivered, whatever the folder's note says
        hd = os.path.join(root, "Homebrews", "PS5", "Emu X")
        _w2a_put(root, "Homebrews/PS5/Emu X/emu.zip", b"PK\x03\x04" + b"\x00" * 30)
        _w2a_put(root, "Homebrews/PS5/Emu X/helper.elf", _w2a_elf("old helper"))
        _w2a_put(root, "Homebrews/PS5/Emu X/mutant-helpers.json", json.dumps({"files": ["helper.elf"]}).encode())
        emu = {"id": "emu-x", "kind": "homebrew", "platform": "PS5", "shape": "zip", "path":
               "Homebrews/PS5/Emu X/emu.zip", "title": "Emu X"}
        ext = [{"asset": "SomeHelper", "ext": ".elf"}]
        got = [[h["name"] for h in PM.helper_files(cfg, dict(emu, extras=x))]
               for x in (None, [], [{"asset": "data", "ext": ".dat"}],
                         [{"asset": "helper", "ext": ".elf", "place": "/data/x.elf"}], ext)]
        ok(got == [[], [], [], [], ["helper.elf"]] and os.path.isdir(hd),
           "E4: an app that declares no helper has none, whatever the folder's note says - and one that does "
           "still goes by the note", repr(got))

        # E7.11: the user's own file beside a PAYLOAD goes with it
        _w2a_put(root, "Game Mods/PS5/SG/Mod/mod.elf", _w2a_elf("TST-MOD-MARK"))
        _w2a_put(root, "Game Mods/PS5/SG/Mod/lossless.DLL", b"THE USER'S OWN FILE")
        pay = dict(next(i for i in PM.build(root, _C4_CUR, known={})["items"] if i["id"] == "mod"),
                   data_files={"Lossless.dll": {"dest": "/data/ps5-lsfg/Lossless.dll"}})
        c5 = _C4Console({"/data/x/y": b""}, platform="PS5")
        d1 = PM.send_data_files(c5, cfg, pay)
        os.remove(os.path.join(root, "Game Mods", "PS5", "SG", "Mod", "lossless.DLL"))
        c6 = _C4Console({"/data/x/y": b""}, platform="PS5")
        d2 = PM.send_data_files(c6, cfg, pay)
        ok(d1[0] and d1[2] == 1 and c5.files.get("/data/ps5-lsfg/Lossless.dll") == b"THE USER'S OWN FILE"
           and d2 == (True, "", 0) and not c6.writes,
           "E7.11: a payload's data file is the user's own, sent from beside it - and without one nothing is "
           "made up", repr((d1, d2)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _c4_releases(PM):
    """E1 stable_only, E7.1, E7.4, E7.5: the shared tables through this PC's own lanes."""
    cf = _fx4("console_facts_cases.json")["stems_query"]
    ok(PM.LIVE_STEMS_MAX == cf["max_count"] == 48 and PM.LIVE_STEMS_BYTES == cf["max_bytes"] == 800,
       "E7.1: the two caps are the table's")
    for c in cf["cases"]:
        got = PM.live_query(c["items"], "PS5")
        ok(got == c["want"] and len(got.split(",")) == c["want_count"] and len(got) == c["want_bytes"],
           "E7.1: the ?stems= query, case %s" % c["id"], "%d stems, %d bytes" % (len(got.split(",")), len(got)))
    d = _fx4("releases.json")
    ok(len(d["_picks"]) >= 30 and len(d["_release_picks"]) >= 12, "the release table has its picks")
    for c in d["_picks"]:
        rel = d[c["repo"]] if c["release"] == "newest" else next(r for r in d["_lists"][c["repo"]]
                                                                  if r["tag"] == c["release"])
        a = PM.pick_asset(rel, c["item"])
        ok((a or {}).get("name") == c["want"], "E7.4: the file of a release, pick %s" % c["id"],
           repr(((a or {}).get("name"), c["want"])))
    names = [(PM._names_console(x, "ps4"), PM._names_console(x, "ps5")) for x in (
        "patch-bundle-loader-orbis.elf", "patch-bundle-loader-prospero.elf", "prosperoeden-v1.zip", "orbisweb.pkg",
        "x-ps5.elf", "ps5debug-ng_v1.3.3.elf")]
    ok(names == [(True, False), (False, True), (False, False), (False, False), (False, True), (False, False)],
       "E7.4: a console's name counts only as a word of its own - orbis is the PS4, prospero the PS5", repr(names))

    saved = (PM.github_latest, dict(PM._rel_cache), PM._rel_cache_file[0], PM._net_get)
    PM._rel_cache_file[0] = ""
    try:
        from test_update_rows import pick_list              # the table's own listing, one builder for both lanes

        def raw(c):
            """GitHub's answer as this PC's reader gives it: ten releases, the newest first."""
            ls = pick_list(c, d["_lists"])[:10]
            top = dict(ls[0], at=1.0, repo=c["repo"], lane="api", linked=[],
                       stable_tag=next((r["tag"] for r in ls if not r["prerelease"]), ""))
            top["older"] = [dict((k, r.get(k)) for k in ("tag", "assets", "prerelease", "published"))
                            for r in ls[1:]]
            return top
        full_asks = []

        def latest(ls, fault=None):
            """GitHub's /releases/latest out of a listing: the newest that is no pre-release and no draft, else 404."""
            def get(url, headers=None, timeout=10.0, max_bytes=0):
                full_asks.append(url)
                top = next((r for r in ls if not r["prerelease"]), None)
                if fault or top is None or not url.endswith("/releases/latest"):
                    raise PM.netlane.NetError(*(fault or ("http-404", "", "", 404)))
                return json.dumps({"tag_name": top["tag"], "published_at": top["published_at"], "html_url": "u", "body": "",
                                   "assets": [{"name": a["name"], "size": a["size"], "url": "api", "digest":
                                               "sha256:" + str(a.get("digest") or ""), "browser_download_url": a.get("url")}
                                              for a in top["assets"]]}).encode("utf-8"), {}
            return get
        for c in d["_release_picks"]:
            if "pc" not in c["lanes"]:
                continue
            PM._rel_cache.clear()
            del full_asks[:]
            ls = pick_list(c, d["_lists"])
            PM.github_latest = lambda repo, _c=c, **kw: raw(_c)
            PM._net_get = latest(ls)
            rel, _t = PM.upstream_lanes(dict(c["item"], repo=c["repo"]))
            a = PM.pick_asset(rel, c["item"])
            ok((rel.get("tag") or "") == c["want_tag"] and (a or {}).get("name", "") == c["want_asset"]
               and not (c["item"].get("stable_only") and rel.get("prerelease"))
               and (c["want_tag"] or rel.get("error_code") == "no-stable"),
               "E1: stable_only, release pick %s" % c["id"] if c["item"].get("stable_only")
               else "E1: the release pick without it, %s" % c["id"], repr((rel.get("tag"), (a or {}).get("name"))))
            more = bool(c["item"].get("stable_only")) and not any(not r["prerelease"] for r in ls[:10])
            PM.upstream_lanes(dict(c["item"], repo=c["repo"]))
            ok(full_asks == (["https://api.github.com/repos/%s/releases/latest" % c["repo"]] if more else []),
               "E1: the project's latest full release is asked for once, and only when the ten newest hold none - %s"
               % c["id"], repr(full_asks))

        # the second question that failed: said as what it is, not asked again by the next row, and a good answer stays
        ten = next(c for c in d["_release_picks"] if c["id"] == "pswloader-ten-betas-newer")
        ls, it = pick_list(ten, d["_lists"]), dict(ten["item"], repo=ten["repo"])
        PM._rel_cache.clear()
        del full_asks[:]
        now = PM.time.time()
        when = [now - 5]
        PM.github_latest = lambda repo, **kw: dict(raw(ten), at=when[0])
        PM._net_get = latest(ls, ("rate-limited", "", "", 403))
        bad = [PM.upstream_lanes(it)[0] for _k in range(3)]
        asked1 = len(full_asks)
        PM._net_get = latest(ls)
        PM._rel_cache["stable:" + ten["repo"]]["at"] = now - PM.RETRY_S - 1
        good = PM.upstream_lanes(it)[0]
        PM._net_get = latest(ls, ("timeout", "", "", 0))
        when[0] = now - 1                               # the list was read again
        late = [PM.upstream_lanes(it)[0] for _k in range(2)]
        ok([b.get("error_code") for b in bad] == ["rate-limited"] * 3 and asked1 == 1
           and bad[0].get("host") == "api.github.com" and good.get("tag") == "v1.3.1" and not good.get("error")
           and [(x.get("tag"), x.get("stale"), x.get("last_error_code")) for x in late] == [("v1.3.1", True, "timeout")] * 2
           and len(full_asks) == 3,
           "E1: a latest full release that could not be read is a failure with its own reason, asked again after "
           "five minutes or when the list was read again, and never in place of a good answer",
           repr((bad[0], asked1, good.get("tag"), [(x.get("tag"), x.get("stale")) for x in late], len(full_asks)))[:700])

        only = {"tag": "v2-beta", "prerelease": True, "at": 5.0, "assets": [{"name": "a.elf"}], "older": [
            {"tag": "v1-beta", "prerelease": True, "assets": [{"name": "a.elf"}]}]}
        PM._net_get = latest([])
        PM._rel_cache.clear()
        PM.github_latest = lambda repo, **kw: dict(only)
        rel, _t = PM.upstream_lanes({"kind": "payload", "platform": "PS5", "repo": "x/y", "stable_only": True})
        say = PM.upstream_refusal({"title": "Thing"}, rel)
        ok(rel.get("error_code") == "no-stable" and not PM.pick_asset(rel, {"kind": "payload", "platform": "PS5"})
           and say[1] == "no-stable" and say[2] == 404 and "test builds" in say[0],
           "E1: a project with test builds only has nothing for a stable_only item, and says so", repr((rel, say)))

        # the release reader's own key, and what it keeps
        rp = next(c for c in d["_release_picks"] if c["id"] == "pswloader-stable-only")
        PM._rel_cache.clear()
        PM.github_latest = saved[0]
        PM._rel_cache["mr-Native/PSWloader"] = dict(raw(rp), at=PM.time.time())
        ans = PM.github_latest("stable:mr-Native/PSWloader")
        kept = PM._rel_cache.get("stable:mr-Native/PSWloader") or {}
        ok(ans.get("tag") == "v1.3.1" and ans.get("prerelease") is False and kept.get("tag") == "v1.3.1"
           and not [o for o in kept.get("older") or [] if o.get("prerelease")]
           and PM._last_good({"kind": "payload", "platform": "PS5", "repo": "mr-Native/PSWloader",
                              "asset": "PSWloader", "stable_only": True}).get("tag") == "v1.3.1",
           "E1: the release reader's key stable:<owner>/<name> is answered by a full release, from the same cache",
           repr((ans.get("tag"), kept.get("tag"))))

        # GitHub's own page (no API) lists the older tags only: the chosen one's files are fetched, once
        asks = []

        def net(url, headers=None, timeout=10.0, max_bytes=0):
            asks.append(url)
            return (b'<li class="x"><a href="/x/y/releases/download/v1.0/a-v1.0.elf">'
                    b'<span class="text-bold">a-v1.0.elf</span></a> value="sha256:' + b"ab" * 32 + b'"</li>'), {}
        PM._net_get = net
        web = {"at": 7.0, "repo": "x/y", "lane": "web", "tag": "v1.1-rc1", "prerelease": True, "linked": [],
               "assets": [{"name": "a-v1.1-rc1.elf"}], "older_tags": [
                   {"tag": "v1.1-beta", "tag_enc": "v1.1-beta", "prerelease": True, "published_at": "2026-11-03"},
                   {"tag": "v1.0", "tag_enc": "v1.0", "prerelease": False, "published_at": "2026-11-01T00:00:00Z"}]}
        PM._rel_cache.clear()
        two = [PM._stable_of(dict(web), "x/y") for _k in range(2)]
        ok([t.get("tag") for t in two] == ["v1.0", "v1.0"] and len(asks) == 1
           and asks[0].endswith("/x/y/releases/expanded_assets/v1.0")
           and [a["name"] for a in two[0]["assets"]] == ["a-v1.0.elf"] and two[0]["published"] == "2026-11-01"
           and two[0]["older_tags"] == [],
           "E1: off GitHub's own page the full release's files are fetched once, and they are its own",
           repr((two[0], asks))[:500])

        # pkg-zone's own catalogue
        pz = _fx4("pkgzone_catalog.json")
        body = json.dumps(pz).encode("utf-8")
        reads = []
        PM._net_get = lambda url, headers=None, timeout=10.0, max_bytes=0: reads.append(url) or (body, {})
        idx = "https://pkg-zone.com/api/v1/catalog"
        for how, extra in (("", {"source_api": "pkg-zone"}), (" (by the index's path)", {})):
            for c in pz["_cases"]:
                PM._rel_cache.clear()
                PM._pz_memo.clear()
                it = dict(extra, kind="homebrew", platform=c["console"].upper(), ext=".pkg", asset=c["title_id"],
                          source_index=idx, source_match=c["pattern"])
                rel = PM.direct_latest(it)
                a = (rel.get("assets") or [{}])[0]
                got = (rel.get("tag") or "", a.get("size") or 0, a.get("url") or "", rel.get("error") or "")
                ok(got == (c["version"], c["size"], c["url"], c["error"])
                   and (bool(c["error"]) == (rel.get("error_code") == "no-asset"))
                   and (bool(c["error"]) or a["name"] == "%s_%s_v%s.pkg" % (
                       c["console"].upper(), c["title_id"], c["version"])),
                   "E7.5: pkg-zone's catalogue, case %s%s" % (c["id"], how), repr(got))
        PM._rel_cache.clear()
        PM._pz_memo.clear()
        del reads[:]
        three = PM.sweep_upstreams([{"kind": "homebrew", "platform": p_, "ext": ".pkg", "source_api": "pkg-zone",
                                     "source_index": idx, "source_match": "/download/%s/%s/" % (p_.lower(), t_)}
                                    for p_, t_ in (("PS4", "ITEM00001"), ("PS5", "ITEM00001"), ("PS4", "LAPY20009"))])
        ok([t.get("tag") for t in three] == ["1.08", "1.14", "2.10"] and reads == [idx],
           "E7.5: three entries cost one read of the catalogue", repr(([t.get("tag") for t in three], reads)))
        body = b"<html>maintenance</html>"
        PM._rel_cache.clear()
        PM._pz_memo.clear()
        err = PM.direct_latest({"source_api": "pkg-zone", "source_index": idx, "source_match":
                                "/download/ps5/ITEM00001/"})
        ok(err.get("error_code") == "bad-reply" and not PM._pz_memo,
           "E7.5: an answer that is not the catalogue is an error, and is not kept", repr(err))
    finally:
        PM.github_latest, PM._net_get = saved[0], saved[3]
        PM._rel_cache.clear()
        PM._rel_cache.update(saved[1])
        PM._rel_cache_file[0] = saved[2]
        PM._pz_memo.clear()


def _c4_facts(PM):
    """D4.3, E7.9, F4, F6: the facts that name no bytes, and what the Updates lane may make of them."""
    cases = dict((c["id"], c) for c in _fx4("console_facts_cases.json")["cases"])
    parse = PM.parse_console_doc

    vf = cases["e79-vfile-beats-slot"]
    cst = parse(vf["answer"])
    h = PM.console_have(vf["it"], "PS5", cst, [])
    ok(h["have"] == "1.0.0-rc17" and h["from"] == "version-file" and h["held"] and not h["sha"] and not h["size"]
       and not h["same_as_folder"] and not h["bytes"]
       and PM.version_comparable(vf["it"], h["con"], "console"),
       "E7.9: a version file names the version and no bytes - the installer in the slot proves nothing about "
       "the program that updated itself", repr(h)[:300])
    pm = cases["d43-pldmgr-pm-self"]
    cst = parse(pm["answer"])
    h = PM.console_have(pm["it"], "PS5", cst, [])
    # the same console with its slot written before this boot: what the old reading calls "running"
    blank = json.loads(json.dumps(pm["answer"]))
    blank["state"]["pm"][0]["m"] = blank["boot"] - 100
    blank["pm_self"] = {"running": "", "pending": ""}
    hb = PM.console_have(pm["it"], "PS5", parse(blank), [])
    none = json.loads(json.dumps(blank))
    none.pop("pm_self")
    cn = PM.console_facts(pm["it"], parse(none), [])
    ok((h["have"], h["from"], h["held"], h["sha"], h["size"]) == ("0.6.3", "pm-self", True, "", 0)
       and h["con"]["pending"] == {"sha": "", "v": "0.6.5", "why": "next-boot"}
       and (hb["have"], hb["from"], hb["held"], hb["sha"]) == ("", "", True, "")
       and hb["con"]["version_from"] == "running-unknown" and hb["con"]["pending"] is None
       and hb["con"]["running"] is True and PM.version_comparable(pm["it"], h["con"], "console")
       # ...and a console that does not report it is read as before: the slot is all it knows
       and (cn["version"], cn["version_from"]) == ("v0.6.5", "running"),
       "D4.3: what Payload Manager says it runs names no bytes - not its dead slot's - and \"\" is not known, "
       "never nothing", repr((h["have"], h["from"], h["sha"], hb["have"], hb["con"]["version_from"],
                              cn["version_from"])))
    old = {"api": 2, "caps": {}}
    ok(PM.console_cap(cst, "pldmgr_self") and PM.console_cap(cst, "run_once")
       and not PM.console_cap(cst, "pldmgr_handover") and not PM.console_cap(cst, "fly")
       and not PM.console_cap(old, "defer") and not PM.console_cap(None, "defer")
       and parse(none)["pm_self"] is None and parse(pm["answer"])["caps"]["defer"] == 1,
       "D4.3: a console that does not say what it can do can do none of it")

    # E7.12: a data pack is in place when its folder's own manifest says a version - and that names no bytes
    pk = {"id": "pack-x", "kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip", "title": "Pack X",
          "pack_dir": {"ui": "/data/emu/launchers/ui"}, "version": "1.006.000", "version_from": "file", "have": True,
          "sha256": "ab" * 32}
    ans = json.loads(json.dumps(vf["answer"]))
    ans["state"]["vfile"] = [{"n": "Pack-X", "v": "1.005.000"}]
    hp = PM.console_have(pk, "PS5", parse(ans), [])
    ans["state"]["vfile"] = [{"n": "browserps5", "v": "1.0.0"}]
    hn = PM.console_have(dict(pk, have=False), "PS5", parse(ans), [])
    ok((hp["have"], hp["from"], hp["held"], hp["sha"], hp["ns"], hp["same_as_folder"])
       == ("1.005.000", "version-file", True, "", "", False) and hp["con"]["installed"] is True
       and not hn["held"] and not hn["con"]["installed"] and not hn["con"]["version"],
       "E7.12: a data pack in place is the version its own folder says, and names no bytes; another item's "
       "version is not its", repr((hp["have"], hp["from"], hp["con"]["installed"], hn["con"]["version"])))

    f4 = cases["f4-ran-boot-game-now"]
    con = PM.console_facts(f4["it"], parse(f4["answer"]), [])
    con2 = PM.console_facts(cases["f4-ran-earlier-boot"]["it"], parse(cases["f4-ran-earlier-boot"]["answer"]), [])
    oth = cases["f4-game-now-other-game"]
    con3 = PM.console_facts(oth["it"], parse(oth["answer"]), [])
    every = PM.console_facts(dict(f4["it"], game={"name": "", "title_ids": []}), parse(f4["answer"]), [])
    ok((con["ran_boot"], con["game_now"]) == (True, "PPSA38500") and (con2["ran_boot"], con2["game_now"])
       == (False, "") and (con3["ran_boot"], con3["game_now"]) == (True, "") and every["game_now"] == ""
       and PM.con_block_empty()["ran_boot"] is False and PM.con_block_empty()["game_now"] == "",
       "F4: started this boot and the game running now, when it is one of the item's",
       repr((con["ran_boot"], con["game_now"], con2["ran_boot"], con3["game_now"])))

    # E7.10: what an installer installs - "not installed" is said only by a console that listed its apps
    ic = cases["e710-installs-not-installed"]
    bare = json.loads(json.dumps(ic["answer"]))
    bare["state"].pop("apps")
    tid = ic["it"]["installs"]
    ins = [PM.console_facts(ic["it"], parse(bare), ap) for ap in (
        [], [{"title_id": tid, "app_ver": "01.02", "install_status": 0}], [{"title_id": "CUSA00001"}])]
    one = PM.console_facts(ic["it"], parse(ic["answer"]), [])
    ok([i["installed"] for i in ins] == [None, True, False] and ins[1]["inst_ver"] == "01.02"
       and one["installed"] is False,
       "E7.10: a console that listed no apps does not say an installer's app is missing",
       repr([i["installed"] for i in ins] + [one["installed"]]))
    ran = json.loads(json.dumps(pm["answer"]))
    ran["state"]["ran"] = [{"n": "pldmgr", "sha": "65" * 32, "rv": "v0.6.5", "m": ran["boot"] + 5, "boot": ran["boot"],
                            "now": False}]
    rb = [PM.console_facts(pm["it"], parse(ran), [])["ran_boot"], PM.console_facts(pm["it"], parse(pm["answer"]), [])["ran_boot"]]
    ok(rb == [True, False], "F4: Payload Manager started this boot is read off the console's record like any other", repr(rb))

    # F6: this PC's file and the console's, of an item with no upstream
    it = {"id": "lonely", "kind": "payload", "platform": "PS5", "local_only": True}
    pc = {"held": True, "version": "0.4b", "version_from": "file", "sha256": "aa" * 32}
    cc = lambda v, s: {"pm": {"sha": s, "v": v}, "version": v, "version_from": "payload-manager"}  # noqa: E731
    got = [PM.local_differs(it, cc("0.4b", "aa" * 32), pc), PM.local_differs(it, cc("0.3b1", "bb" * 32), pc),
           PM.local_differs(it, cc("0.4c", "bb" * 32), pc), PM.local_differs(it, cc("0.5", "bb" * 32), pc),
           PM.local_differs(it, cc("0.3", ""), pc), PM.local_differs(dict(it, local_only=False), cc("0.3", "bb" * 32), pc),
           PM.local_differs(it, cc("", "bb" * 32), pc), PM.local_differs(it, cc("0.3", "bb" * 32), {"held": False}),
           PM.local_differs(it, {"pb": {"sha": "cc" * 32, "v": "0.2"}}, pc)]
    ok(got == [None, {"a": "0.4b", "b": "0.3b1"}, {"a": "0.4b", "b": "0.4c"}, None, None, None,
               {"a": "0.4b", "b": ""}, None, {"a": "0.4b", "b": "0.2"}]
       and PM.pc_ahead_behind(it, cc("0.3b1", "bb" * 32), pc)["local_differs"] == got[1]
       and PM.pc_ahead_behind({"id": "x"}, {}, {})["local_differs"] is None,
       "F6: this PC's file is not the console's - by the bytes, quiet when it is the older one", repr(got))


def _c4_deliver(PM):
    """D4, D6: Payload Manager's own lane, a restart the console can wait for, and a refusal's own words."""
    tmp = tempfile.mkdtemp(prefix="pms-d4-")
    saved = (PM.console_json, PM.console_apply)
    try:
        root = os.path.join(tmp, "Mutant Shop")
        cfg = {"payloads": {"root": root}}
        _w2a_put(root, "Payloads/PS5/pldmgr/pldmgr_v0.6.5.elf", _w2a_elf("Payload Manager v0.6.5", 300))
        _w2a_put(root, "Payloads/PS5/ftpsrv/ftpsrv-ps5.elf", _w2a_elf("ftp", 30))
        pm = {"id": "pldmgr", "kind": "payload", "platform": "PS5", "file": "pldmgr_v0.6.5.elf", "title":
              "Payload Manager", "on_update": "self-update", "path": "Payloads/PS5/pldmgr/pldmgr_v0.6.5.elf",
              "same_size": True, "version": "0.6.5", "version_from": "file"}
        ftp = {"id": "ftpsrv", "kind": "payload", "platform": "PS5", "file": "ftpsrv-ps5.elf", "title": "FTP server",
               "path": "Payloads/PS5/ftpsrv/ftpsrv-ps5.elf"}
        asked, answer = [], [(200, {"ok": True})]

        def cj(ip, path, post=False, timeout=8.0):
            asked.append((path, post))
            return answer[0]
        PM.console_json = cj
        yes = {"api": 2, "have_x": {}, "pm": {"pldmgr": [{"f": "pldmgr_v0.6.0.elf", "primary": True, "sha": ""}]},
               "caps": {"pldmgr_self": 1, "defer": 1, "run_once": 1}}
        out, wrote = [], []
        for cst in (dict(yes, caps={}), dict(yes, caps={"pldmgr_self": 0}), {"api": 0}, None):
            c = _C4Console(platform="PS5")
            out.append(PM.deploy_payload(c, cfg, pm, cst, tag="v0.6.5"))
            wrote += c.writes
        c = _C4Console(platform="PS5")
        answer[0] = (200, {"ok": True, "placed": True, "handover": "next-boot", "rid": 7, "restart": "skipped",
                           "staged": "/data/pldmgr/payloads/pldmgr/pldmgr_v0.6.5.elf"})
        good = PM.deploy_payload(c, cfg, pm, yes, tag="v0.6.5")
        q = asked[-1][0] if asked else ""
        answer[0] = (409, {"ok": False, "error": "pldmgr-name-taken", "detail": "Its folder holds another 0.6.5."})
        taken = PM.deploy_payload(_C4Console(platform="PS5"), cfg, pm, yes, tag="v0.6.5")
        answer[0] = (409, {"ok": False, "error": "pldmgr-not-newer", "detail": ""})
        older = PM.deploy_payload(_C4Console(platform="PS5"), cfg, pm, yes, tag="v0.6.5")
        ok([o["error_code"] for o in out] == ["need-shop-update"] * 4 and not wrote
           and all(o["message"] == PM.NEED_SHOP_FOR_PLDMGR and o["steps"][0]["state"] == "skipped" for o in out)
           and good["ok"] and good["placed"] is True and good["handover"] == "next-boot" and good["rid"] == 7
           and c.writes == ["/data/pkg-mutant-shop/payloads/pldmgr.elf"] and "&pm=" not in q and "name=pldmgr.elf" in q
           and taken["error_code"] == "pldmgr-name-taken" and taken["message"] == "Its folder holds another 0.6.5."
           and taken["steps"][0]["state"] == "skipped" and older["error_code"] == "pldmgr-not-newer"
           and "already runs" in older["message"],
           "D4.1: Payload Manager is placed by a console's own apply, or not at all - never in its slot, never by "
           "a console that cannot", repr((out[0], good, c.writes, q, taken, older))[:800])
        c = _C4Console(platform="PS5")
        s = PM.send_ps5(c, cfg, pm)
        ok(s == (False, PM.PLDMGR_NOT_RUN) and not c.writes and not c.loaded and PM.is_pldmgr(pm)
           and PM.ps5_payload_dest_for(c, pm) == ("", "")
           and not PM.is_pldmgr(ftp) and not PM.is_pldmgr({"file": "pldmgr_v0.6.5.elf"}),
           "D4.5: Payload Manager is never asked to load itself, and no slot of it is ever a place to write", repr(s))

        # defer (D6): a parameter of the marked POST, for a console that can wait, never for this PC's own push
        def ask(cst, busy=False, defer=1, restart=1):
            del asked[:]
            answer[0] = (200, {"ok": True, "restart": "deferred", "why": "game-running", "deferred": True})
            r = PM.deploy_payload(_C4Console(platform="PS5"), cfg, ftp, cst, restart=restart, pc_busy=busy, defer=defer)
            return "defer=1" in asked[-1][0], asked[-1][1], r["deferred"], r["why"]
        got = [ask(yes), ask(dict(yes, caps={})), ask(yes, busy=True), ask(yes, defer=0), ask(yes, restart=0)]
        ok([g[0] for g in got] == [True, False, False, False, False] and all(g[1] is True for g in got)
           and got[0][2:] == (True, "game-running"),
           "D6: defer=1 goes to a console that can wait, and never for this PC's own transfer", repr(got))
        # E7.3: PAYLOAD MANAGER'S OWN REPOSITORY COPY IS NEVER WHAT A DELIVERY IS NAMED AFTER - through the console's
        # answer as it comes, with the repository copy alone, as a .bin, and beside the slot this app writes
        def named(*rows):
            del asked[:]
            answer[0] = (200, {"ok": True, "staged": "x", "restart": "skipped"})
            cst = PM.parse_console_doc({"ok": True, "api": 2, "platform": "PS5", "state": {"pm": [
                dict({"n": "ftpsrv", "slot": "repo/ftpsrv@e8cce5d1", "layout": 2, "primary": False, "s": 1, "m": 1,
                      "sha": "b" * 64, "rv": "", "kind": "repo", "version": "v0.22", "checksum": "b" * 64}, **r)
                for r in rows]}})
            PM.deploy_payload(_C4Console(platform="PS5"), cfg, ftp, cst, tag="v0.23")
            return re.search(r"[?&]pm=([^&]*)", asked[-1][0]).group(1), [r["f"] for r in cst["pm"].get("ftpsrv") or []]
        slot = {"f": "ftp-local.elf", "slot": "ftpsrv", "primary": True, "kind": "", "version": ""}
        got = [named(), named({"f": "ftpsrv_v0.22.elf"}), named({"f": "ftpsrv_v0.22.bin"}),
               named({"f": "ftpsrv_v0.22.elf"}, slot), named({"f": "ftpsrv_v0.22.elf"}, dict(slot, primary=False))]
        ok(got == [("ftpsrv-ps5.elf", []), ("ftpsrv-ps5.elf", []), ("ftpsrv-ps5.elf", [])]
           + [("ftp-local.elf", ["ftp-local.elf"])] * 2,
           "E7.3: a delivery is named after the slot this app writes, else the payload's own file - never after the "
           "copy Payload Manager installed from its repository", repr(got))
        # ...and a repository copy nobody can name is named for the console like any other, from what this PC has proven
        doc = {"ok": True, "api": 2, "platform": "PS5", "state": {"pm": [
            {"n": "a", "f": "a.elf", "kind": "repo", "sha": "ab" * 32, "rv": "", "version": "", "checksum": ""},
            {"n": "b", "f": "b.elf", "kind": "repo", "sha": "cd" * 32, "rv": "", "version": "v2", "checksum": "cd" * 32}]}}
        kv = PM.known_versions
        PM.known_versions = lambda root=None: {"ab" * 32: {"version": "v1"}, "cd" * 32: {"version": "v2"}}
        try:
            taught = PM.teach_pairs(PM.parse_console_doc(doc))
        finally:
            PM.known_versions = kv
        ok(taught == [("ab" * 32, "v1", "a.elf")], "E7.3: a repository copy with no version is named for the console by "
           "what this PC has proven, and one with a version needs no name", repr(taught))
        del asked[:]
        PM.console_run_once("10.255.0.7", "webkit-autoloader-installer", "AB" * 32)
        PM.console_pack("10.255.0.7", "Pack X.zip", "cd" * 32, PM.pack_spec(_C4_CUR["homebrews"]["pack-x"]), "pack-x")
        ok([a[1] for a in asked] == [True, True]
           and asked[0][0] == "/api/payloads/run-once?stem=webkit-autoloader-installer&sha=" + "ab" * 32
           and asked[1][0] == ("/api/payloads/apply?action=pack&name=Pack+X.zip&sha=" + "cd" * 32
                               + "&pack=ui%3A%2Fdata%2Femu%2Flaunchers%2Fui&item=pack-x"),
           "D6, E7.12: run-once and a pack are marked POSTs that carry the bytes they are about", repr(asked))

        # a load the console refuses
        PM.console_json = lambda ip, path, post=False, timeout=8.0: asked.append((path, post)) or answer[0]
        del asked[:]
        br = types.SimpleNamespace(ip="10.255.0.7")
        answer[0] = (409, {"ok": False, "error": "unknown-raw-payload", "why": "phb_not_runnable", "detail": "No."})
        no = PM.console_load(br, {"file": "dbg-ng_v1.3.4.bin", "file_as": "dbg-ng.bin"})
        answer[0] = (200, {"ok": True})
        yes_ = PM.console_load(br, ftp)
        answer[0] = (0, None)
        mute = PM.console_load(br, ftp)
        nofile = PM.console_load(br, {"asset": "x"})
        # (REWRITTEN 4.0.0: a load that worked carries the console's answer too - it says what ran already, and which copy.)
        ok(not no and no.get("error") == "unknown-raw-payload" and no.status == 409 and yes_ and yes_.get("ok") is True
           and not mute and dict(mute) == {} and mute.status == 0 and not nofile
           and [a[0] for a in asked] == ["/api/payloads/load?name=dbg-ng.bin"] + ["/api/payloads/load?name=ftpsrv-ps5.elf"] * 2
           and not any(a[1] for a in asked),
           "E5: a load the console refuses is false and carries the console's own answer", repr((no, mute, asked)))
    finally:
        PM.console_json, PM.console_apply = saved
        shutil.rmtree(tmp, ignore_errors=True)


def _c4_packs(PM):
    """E7.12 on this PC: the archive of a data pack stays one, and says which version it is."""
    import zipfile
    tmp = tempfile.mkdtemp(prefix="pms-e712-")
    try:
        root = os.path.join(tmp, "Mutant Shop")
        cfg = {"payloads": {"root": root}}
        d = os.path.join(root, "Homebrews", "PS5", "Pack X")
        os.makedirs(d)

        def pack(name, ver):
            with zipfile.ZipFile(os.path.join(d, name), "w") as z:
                z.writestr("ui/manifest.json", json.dumps({"version": ver}))
                z.writestr("ui/art/a.png", "x" * 50)
        pack("pack-1.005.000.zip", "1.005.000")
        it = next(i for i in PM.build(root, _C4_CUR, known={})["items"] if i.get("pack_dir") and i.get("path"))
        ok(it["version"] == "1.005.000" and it["version_from"] == "file" and it["shape"] == "zip"
           and PM.version_comparable(it, {"version": it["version"], "version_from": it["version_from"]}, "pc")
           and PM.same_version("v1.005.000", it["version"]),
           "E7.12: a data pack names its own version, and a release's tag can be ranked against it", repr(it)[:300])
        before = sorted(os.listdir(d))
        okz, msg, plan = PM.unpack_zip(cfg, it, tag="v1.005.000", repo="x/pack")
        bad = PM.unpack_zip(cfg, dict(it, pack_dir={"ui": "/data/emu"}))
        ok(okz and plan["kind"] == "pack" and plan["pack"]["dest"] == "/data/emu/launchers/ui" and plan["made"] == []
           and sorted(os.listdir(d)) == before and PM.local_path(cfg, it) and "ready" in msg
           and not bad[0] and bad[1] == PM.PACK_REFUSED and sorted(os.listdir(d)) == before,
           "E7.12: a data pack stays the archive it is - nothing is opened, renamed or left beside it",
           repr((okz, msg, plan, sorted(os.listdir(d)), bad[:2])))
        # A PACK INSIDE A FOLDER THIS APP OR PAYLOAD MANAGER OWNS IS NO PACK: no row carries its map - a file's or an
        # offer's - and the archive is refused with the reason, untouched
        got = []
        for dest, want in (("/data/pldmgr/payloads/ui", True), ("/data/pkg-mutant-shop/a/ui", True),
                           ("/data/homebrew/x/ui", True), ("/data/homebrews/x/ui", False), ("/data/emu/pldmgr/ui", False)):
            c2 = json.loads(json.dumps(_C4_CUR))
            c2["homebrews"]["pack-x"]["pack_dir"] = {"ui": dest}
            row = next(i for i in PM.build(root, c2, known={})["items"] if i.get("path") and i.get("shape") == "zip")
            off = next(i for i in PM.available_items(c2, []) if i.get("asset") == "pack")
            r = PM.unpack_zip(cfg, row)
            got.append([bool(i.get("pack_dir")) for i in (row, off)] == [not want] * 2 and r[0] is (not want)
                       and (not want or r[1] == PM.PACK_REFUSED) and PM.pack_spec(row) == ("" if want else "ui:" + dest)
                       and sorted(os.listdir(d)) == before)
        ok(got == [True] * 5 and PM.pack_dest_rule("ui", "/data/pldmgr/payloads/ui", PM.PACK_OURS) == "ok",
           "E7.12: a pack that would replace a folder this app or Payload Manager owns is refused before anything is "
           "sent, beside the rule the consoles share", repr(got))
        cur = json.load(io.open(CURATED, encoding="utf-8"))
        prot = PM.pack_protect(cur)
        bads = [(k, p, r) for k, c in cur["homebrews"].items() for p, r in (c.get("pack_dir") or {}).items()
                if PM.pack_dest_rule(p, r, prot) != "ok"]
        ok(not bads and "/data/homebrew" in prot and "/data/PCSX2" in prot
           and PM.pack_spec(cur["homebrews"]["switchlauncher"])
           == "switch-ui:/data/prosperoeden/launchers/switch-ui",
           "E7.12: every pack the catalogue ships may go where it says, beside no app's own folder", repr((bads, prot)))
        sys.path.insert(0, HERE)
        try:
            import gen_payload_catalog as G
        finally:
            sys.path.remove(HERE)
        gen = sorted(set(x if x.startswith("/") else x.split(":", 1)[1] for x in G.protected_folders(cur)))
        ok(sorted(prot) == gen and "/data/PCSX2/games" in gen,
           "E7.12: what no pack may replace is one list - this PC's is the one the consoles are built with",
           repr(sorted(set(prot) ^ set(gen))))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _c4_sections(PM):
    """F1, F2: the sections and the one name key, on the shared table."""
    fx = _fx4("sections_cases.json")
    ok(list(PM.SECTIONS) == fx["sections"], "F1: the closed set, in the strip's order", repr(PM.SECTIONS))
    for c in fx["rules"]:
        ok(PM.section_of(c["item"]) == c["want"], "F1: the section rule, %s" % c["id"], PM.section_of(c["item"]))
    for c in fx["strips"]:
        mine = [i for i in c["items"] if not i.get("platform") or i["platform"] == c["tab"]]
        got = ["all"] + ["%s %d" % (s, len([i for i in mine if PM.section_of(i) == s])) for s in PM.SECTIONS
                         if any(PM.section_of(i) == s for i in mine)]
        ok(got == c["want"], "F1, F3: the sections of one tab, %s" % c["id"], repr(got))
    diff = [(k, PM.NAME_FOLD.get(k), fx["fold"].get(k)) for k in sorted(set(PM.NAME_FOLD) | set(fx["fold"]))
            if PM.NAME_FOLD.get(k) != fx["fold"].get(k)]
    ok(not diff and len(fx["fold"]) >= 180, "F2: the fold is exactly the table's", repr(diff[:5]))
    for c in fx["name_keys"]:
        ok(PM.name_key(c["s"]) == c["key"], "F2: the name key of %s" % (
            "U+%04X" % ord(c["s"][0]) if c["s"] and ord(c["s"][0]) > 126 else repr(c["s"])), repr(PM.name_key(c["s"])))
    for c in fx["sorts"]:
        got = sorted(c["in"], key=PM.name_sort_key)
        ok(got == c["want"], "F2: the sort, %s" % c["id"], ascii(got))
    for c in fx["item_sorts"]:
        got = [i["id"] for i in sorted(c["in"], key=lambda i: PM.name_sort_key(i.get("title") or i.get("id")))]
        ok(got == c["want"], "F2: the sort of items, %s" % c["id"], repr(got))
    for c in fx["lib_sorts"]:
        key = (lambda g: PM.name_sort_key(g["name"])) if c["by"] == "name" else \
            (lambda g: (g["platform"],) + PM.name_sort_key(g["name"]))
        got = [g["name"] if c["by"] == "name" else [g["platform"], g["name"]] for g in sorted(c["in"], key=key)]
        ok(got == c["want"], "F2: the library's order, %s" % c["id"], ascii(got))
    for c in fx["games"]:
        lib = dict((g["title_id"], g["name"]) for g in c.get("library") or [])
        gs = {}
        for i in c["items"]:
            ids = (i.get("game") or {}).get("title_ids") or []
            gs.setdefault(ids[0] if ids else "", []).append(i)
        rows = [{"group": t, "name": (lib.get(t) or (v[0].get("game") or {}).get("name") or "") if t else "",
                 "items": [x["id"] for x in sorted(v, key=lambda x: PM.name_sort_key(x.get("title") or x["id"]))]}
                for t, v in gs.items()]
        rows.sort(key=lambda r: (bool(r["group"]),) + PM.name_sort_key(r["name"]))
        ok(rows == c["want"], "F4: the groups of the Games section, %s" % c["id"], ascii(rows)[:400])
    # A LETTER PAST U+FFFF is two code units, and the first of them sorts before U+FB01: the page compares
    # code units, Python code points - the key compares what the page does.
    ok(sorted(["\U0001d400", "ﬁ"], key=PM.name_sort_key) == ["\U0001d400", "ﬁ"]
       and sorted(["aﬁ", "a\U0001d400"], key=PM.name_sort_key) == ["a\U0001d400", "aﬁ"],
       "F2: a tie is broken by UTF-16 code units, as the page breaks it")


def _c4_folders(PM):
    """F6, C5: the folder's fingerprint is made of files, and an archive opened from another drive."""
    import zipfile
    import pcfolders as PF
    tmp = tempfile.mkdtemp(prefix="pms-sig-")
    real_pr = PF.payload_roots
    try:
        sr = os.path.join(tmp, "Mutant Shop")
        x = _w2a_put(sr, "Game Mods/PS5/G/Item/x.elf", _w2a_elf("x"))
        _w2a_put(sr, "Game Mods/PS5/G/y.elf", _w2a_elf("y"))
        item = os.path.dirname(x)
        t0 = os.stat(x).st_mtime
        s = [PM.folder_sig(sr)]
        os.utime(item, (t0 + 500, t0 + 500))                      # what a .part arriving inside it does
        s.append(PM.folder_sig(sr))
        _w2a_put(sr, "Game Mods/PS5/G/Item/z.elf.part", b"half")
        os.utime(item, (t0 + 900, t0 + 900))
        s.append(PM.folder_sig(sr))
        _w2a_put(sr, "Game Mods/PS5/G/Item/deeper/never-read.elf", b"x")
        os.remove(os.path.join(item, "z.elf.part"))
        s.append(PM.folder_sig(sr))
        _w2a_put(sr, "Game Mods/PS5/G/Item/z.elf", _w2a_elf("z"))
        s.append(PM.folder_sig(sr))
        os.makedirs(os.path.join(sr, "Game Mods", "PS5", "G", "Empty"))
        s.append(PM.folder_sig(sr))
        ok(s[0] == s[1] == s[2] == s[3] and s[4] != s[3] and s[5] != s[4],
           "F6: the folder's fingerprint is the files' - an item folder's own time is not in it, whenever a "
           "download arrives; a finished file and a new folder are", repr(s))

        # C5: an archive on another drive
        main, other = os.path.join(tmp, "C", "Mutant Shop"), os.path.join(tmp, "D", "Mutant Shop")
        for r in (main, other):
            os.makedirs(os.path.join(r, "Homebrews", "PS5"))

        def zipapp(name, ver, lower=""):
            # the same bytes every run, and the first archive's sha256 is the lower one: of two archives with
            # no version of their own the lower is the item, so it is the opened one that could hide the other
            tid = "PPSA77777"
            for pad in range(500):
                b = io.BytesIO()
                with zipfile.ZipFile(b, "w") as z:
                    for nm, body in ((tid + "/eboot.bin", "boot %s %d" % (ver, pad)),
                                     (tid + "/sce_sys/param.json",
                                      json.dumps({"titleId": tid, "contentVersion": ver}))):
                        z.writestr(zipfile.ZipInfo(nm, (2026, 1, 1, 0, 0, 0)), body)
                if hashlib.sha256(b.getvalue()).hexdigest() > lower:
                    break
            # (one time for both, so neither says it is the newer: two archives nothing can rank are two tiles)
            os.utime(_w2a_put(other, "Homebrews/PS5/Emu Y/" + name, b.getvalue()), (1700000000, 1700000000))
            return hashlib.sha256(b.getvalue()).hexdigest()
        sha1 = zipapp("emu-y-1.zip", "01.000.000")
        cfg = {"payloads": {"root": main}}
        PF.payload_roots = lambda cfg_=None: [
            {"root_id": "", "path": main, "state": "ok"}, {"root_id": "AAAA0001", "path": other, "state": "ok"}]
        web = os.path.join(tmp, "web")
        _w2a_put(web, "assets/payloads-catalog.json", json.dumps({"curated": {"payloads": {}, "homebrews": {}},
                                                                  "items": []}).encode())

        def look():
            cat, _sig = PM.live_catalog(cfg, web)
            return dict((str(i.get("file") or i["id"]), i) for i in cat["items"])
        a = look()
        z = a.get("emu-y-1.zip") or {}
        okz, _m, _p = PM.unpack_zip(cfg, z)
        b = look()
        sha2 = zipapp("emu-y-2.zip", "02.000.000", sha1)
        c = look()
        app = os.path.join(main, "Homebrews", "PS5", "Emu Y", "PPSA77777")
        shutil.rmtree(app)
        d = look()
        left = sorted(os.listdir(os.path.join(other, "Homebrews", "PS5", "Emu Y")))
        b1, c1, c2, d1 = b.get("emu-y-1.zip") or {}, c.get("emu-y-1.zip") or {}, c.get("emu-y-2.zip") or {}, \
            d.get("emu-y-1.zip") or {}
        ok(z.get("root_id") == "AAAA0001" and not z.get("superseded") and okz and "PPSA77777" in b
           and b1.get("superseded") is True and b1.get("have") is False and b1.get("superseded_by") == "PPSA77777"
           and PM.local_path(cfg, b1) is None and not [i for i in b.values() if "_from_archive" in i]
           and c1.get("superseded") is True and not c2.get("superseded") and c2.get("have") is True
           and sha1 < sha2 and not d1.get("superseded") and d1.get("have") is True and "superseded_by" not in d1
           and left == ["emu-y-1.zip", "emu-y-2.zip"],
           "C5: an archive on another drive that was opened is superseded by what came out of it - a newer one is "
           "not, and neither is this one once the app is gone", repr((b1, c2, d1, left))[:700])
    finally:
        PF.payload_roots = real_pr
        PM._live.update(sig=None, cat=None)
        shutil.rmtree(tmp, ignore_errors=True)


def _c4_pairs(PM):
    """E7.7: what must not run beside what, and the one port that is asked a question."""
    import socket
    import threading
    kr = {"id": "kraken-mount", "kind": "payload", "platform": "PS5", "file": "kraken-mount.elf",
          "conflicts": ["shadowmountplus"], "title": "Kraken Mount"}
    sm = {"id": "shadowmountplus", "kind": "payload", "platform": "PS5", "file": "shadowmountplus.elf",
          "title": "ShadowMountPlus"}
    g1 = {"id": "g1", "kind": "payload", "platform": "PS5", "file": "g1.elf", "game": {"conflicts": ["g2"]}}
    g2 = {"id": "g2", "kind": "payload", "platform": "PS5", "file": "g2.elf", "game": {"name": "G"}}
    rows = [kr, sm, g1, g2, dict(sm, platform="PS4")]

    def cst(*live):
        return {"api": 2, "live": set(live), "live_asked": {"kraken-mount", "shadowmountplus", "g1", "g2"}}
    got = [PM.conflict_running(sm, rows, cst("kraken-mount")), PM.conflict_running(kr, rows, cst("shadowmountplus")),
           PM.conflict_running(kr, rows, cst()), PM.conflict_running(g1, rows, cst("g2")),
           PM.conflict_running(dict(sm, platform="PS4"), rows, cst("kraken-mount")), PM.conflict_running(sm, rows, None)]
    ok([g and g["id"] for g in got] == ["kraken-mount", "shadowmountplus", None, None, None, None]
       and PM.conflicts_of(kr) == ["shadowmountplus"] and PM.conflicts_of(g1) == ["g2"]
       and PM.conflicts_of({"conflicts": ["a", "b"], "game": {"conflicts": ["b", "c"]}}) == ["a", "b", "c"]
       and PM.conflicts_of({}) == [],
       "E7.7: the running half of a pair that must never run together, read both ways round - a game item's "
       "conflicts are asked about, never refused", repr([g and g["id"] for g in got]))
    # ...AT WORK IS ONE ANSWER (works): a mounter that leaves nothing to look for counts by its start - and a console
    # that has gone silent runs nothing anybody can speak for.
    kb = dict(kr, stays="boot")
    ran = dict(cst(), boot=1000000000, up=500, ran={"kraken-mount": {"sha": "", "rv": "", "boot": 1000000001, "up": 40, "now": True}})
    got = [PM.conflict_running(sm, [kb, sm], ran), PM.conflict_running(sm, [kr, sm], ran),
           PM.conflict_running(sm, [kb, sm], dict(ran, answered=False)), PM.conflict_running(sm, rows, dict(cst("kraken-mount"), answered=False))]
    ok([g and g["id"] for g in got] == ["kraken-mount", None, None, None],
       "E7.7: ...by the same answer its tile is green by: a start this boot where the start lasts, and nothing of a "
       "console that does not answer", repr([g and g["id"] for g in got]))
    # ...AND TWO HOMEBREW ENABLERS BY THE RECORD OF A START: one of them has no process to be listed by.
    on = {"id": "onionhen", "kind": "payload", "platform": "PS5", "file": "OnionHEN.elf", "proc": "onion_daemon"}
    hy = {"id": "hyperhen", "kind": "payload", "platform": "PS5", "file": "hyperhen.elf", "conflicts": ["onionhen"]}

    def had(stem, **more):
        return dict({"api": 2, "live": set(), "live_asked": {"onion_daemon", "hyperhen"}, "boot": 1000000000, "up": 500,
                     "ran": {stem: {"sha": "", "rv": "", "boot": 1000000001, "up": 40, "now": True}}}, **more)
    got = [PM.conflict_running(on, [on, hy], had("hyperhen")), PM.conflict_running(hy, [on, hy], had("onion_daemon")),
           PM.conflict_running(hy, [on, hy], had("onion_daemon", live={"onion_daemon"})), PM.conflict_running(on, [on, hy], had("x")),
           PM.conflict_running(on, [on, hy], had("hyperhen", answered=False))]
    ok([g and g["id"] for g in got] == ["hyperhen", None, "onionhen", None, None],
       "E7.7: ...and of two homebrew enablers the one that was loaded in this boot, whatever of it is still listed",
       repr([g and g["id"] for g in got]))

    # THE PORT: a server that counts what is said to it. A connect closed again without a word is the thing
    # that must not happen.
    lst = socket.socket()
    lst.bind(("127.0.0.1", 0))
    lst.listen(8)
    port, said = lst.getsockname()[1], []

    def serve():
        while True:
            try:
                s, _a = lst.accept()
            except OSError:
                return
            s.settimeout(2)
            try:
                b = s.recv(200)
            except OSError:
                b = b""
            said.append(b)
            if b:
                s.sendall(b"HTTP/1.0 200 OK\r\n\r\n")
            s.close()
    th = threading.Thread(target=serve, daemon=True)
    th.start()
    keep = PM.HTTP_PROBE_PORTS
    PM.HTTP_PROBE_PORTS = (port,)
    PM._http_seen.clear()
    try:
        up = PM.live_ports("127.0.0.1", {port})
        again = PM.live_ports("127.0.0.1", {port})
    finally:
        PM.HTTP_PROBE_PORTS = keep
        PM._http_seen.clear()
        lst.close()
        th.join(3)
    ok(up == {port} and again == {port} and len(said) == 1 and said[0].startswith(b"GET / HTTP/1.0\r\n"),
       "E7.7: Kraken Mount's port is asked one question and read, and the answer stands for 30 seconds - never a "
       "connect closed again", repr((up, again, said)))
    http = sorted(int(c.get("port") or 0) for c in (json.load(io.open(CURATED, encoding="utf-8"))["payloads"]).values()
                  if c.get("probe") == "http")
    ok(http == sorted(PM.HTTP_PROBE_PORTS) == [8097], "E7.7: ...and those ports are the catalogue's `probe: http`",
       repr(http))
    # A PORT ONLY THE CONSOLE CAN ASK ABOUT is no port of this PC's: a UDP service answers no connect, and a connect
    # to a debugger is a client that left.
    tp = [PM.tcp_port(x) for x in ({"port": 1010, "probe": "udp"}, {"port": 53, "probe": " UDP "}, {"port": 8097, "probe": "http"},
                                   {"port": "8095"}, {"port": None}, {}, None)]
    ok(tp == [0, 0, 8097, 8095, 0, 0, 0] and PM.live_ports_query([{"kind": "payload", "platform": "PS4", "port": 1010, "probe": "udp"}]) == "",
       "this PC connects to no port whose row says udp", repr(tp))


def _c4_press(PM):
    """4.0.0: what a press does on a payload that may run already, and which copy goes to the console."""
    import types as _t
    cat = dict(("%s/%s" % (i["platform"], i["id"]), i)
               for i in json.load(io.open(os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8"))["items"]
               if i["kind"] == "payload")
    seen = set()
    for c in _fx4("run_again_cases.json")["cases"]:
        it = c["item"] if isinstance(c["item"], dict) else cat.get(c["item"]) or {}
        seen.add(c["item"] if isinstance(c["item"], str) else "")
        got = PM.run_again(it, c["con"], it.get("platform"), c.get("game", False), c.get("transfer", False), c.get("loaded", False))
        ok(it and got == c["want"], "run again: case %s" % c["id"], "%r, want %r" % (got, c["want"]))
    ok(seen - {""} == set(cat), "run again: every payload the catalogue ships is in that table", repr(sorted(set(cat) ^ (seen - {""}))))

    # WHAT AN ITEM NEEDS FIRST: its own list and its game block's, each once.
    ok([PM.requires_of(x) for x in ({"requires": ["a", "b"], "game": {"requires": ["b", "c", ""]}}, {"requires": "a"}, {}, None)]
       == [["a", "b", "c"], [], [], []] and PM.requires_of(cat["PS5/onionhen"]) == ["kstuff-ng"]
       and PM.requires_of(cat["PS5/leonidaloader"]) == ["ps5debug-ng"],
       "what an item needs running is read from its entry and its game block")

    # WHICH COPY IS THE NEWER ONE. Four copies of one payload by four bytes; `pc` is this PC's.
    sha = dict((v, "%02d" % i * 32) for i, v in enumerate(("1.0", "1.1", "1.2", "x"), 1))
    pay = {"id": "t", "kind": "payload", "platform": "PS5", "file": "t.elf", "repo": "o/t", "curated": True}

    def row(v, name=True):
        return {"f": "t.elf", "s": 1, "sha": sha[v], "v": v if name else "", "vf": "journal" if name else "", "primary": True}

    def mine(v, how="release", **more):
        return dict({"held": True, "version": v, "version_from": how, "sha256": sha.get(v, "")}, **more)
    st, kv = {"api": 2}, PM.known_versions
    PM.known_versions = lambda: {sha["1.2"]: {"version": "1.2", "from": "o/t"}, sha["x"]: {"version": "9", "from": "other/project"}}
    try:
        cases = [   # id, item, con, pc, tag -> the newer version there, does a Run send this PC's
            ("the slot is newer", pay, {"pm": row("1.1")}, mine("1.0"), "", "1.1", False),
            ("the slot is older", pay, {"pm": row("1.0")}, mine("1.1"), "", "", True),
            ("the same bytes, whatever each side calls them", pay, {"pm": dict(row("1.1"), v="1.1-2")}, mine("1.1"), "", "", False),
            ("only this app's folder is newer", pay, {"pm": row("1.0"), "pb": row("1.2")}, mine("1.1"), "", "1.2", False),
            ("this app's folder has this PC's bytes, the slot is newer", pay, {"pm": row("1.2"), "pb": row("1.1")}, mine("1.1"), "", "1.2", False),
            ("a newer copy only this PC can name", pay, {"pm": row("1.2", False)}, mine("1.1"), "", "1.2", False),
            ("a copy nobody can name", pay, {"pm": row("1.0", False)}, mine("1.1"), "", "", False),
            ("another project's number is none of this one's", pay, {"pm": row("x", False)}, mine("1.1"), "", "", False),
            ("this PC's number is only its file's name: kept back by it", pay, {"pm": row("1.1")}, mine("1.0", "name"), "", "1.1", False),
            ("...and never sent by it", pay, {"pm": row("1.0")}, mine("1.1", "name"), "", "", False),
            ("a release older than what is there", pay, {"pm": row("1.2")}, mine("1.2"), "1.1", "", False),
            ("a release older than what is there, under this PC's older file", pay, {"pm": row("1.2")}, mine("1.1"), "1.1", "1.2", False),
            ("what runs is newer than every file", pay, {"pm": row("1.0"), "version": "1.2", "version_from": "running", "running": True},
             mine("1.1"), "", "1.2", False),
            ("Payload Manager's repository holds the newer one", pay, {"pm": row("1.0"), "pm_repo": row("1.2")}, mine("1.1"), "", "1.2", False),
            ("...and nothing else does", pay, {"pm_repo": row("1.2")}, mine("1.1"), "", "1.2", False),
            ("...or an older one", pay, {"pm_repo": row("1.0")}, mine("1.1"), "", "", True),
            ("...or these bytes", pay, {"pm_repo": row("1.1")}, mine("1.1"), "", "", False),
            ("a newer one runs over these bytes in the slot", pay,
             {"pm": row("1.1"), "version": "1.2", "version_from": "running", "run_sha": sha["1.2"], "running": True}, mine("1.1"), "", "1.2", False),
            ("...that only this PC can name", pay,
             {"pm": row("1.1"), "version": "", "version_from": "running-unnamed", "run_sha": sha["1.2"], "running": True}, mine("1.1"), "", "1.2", False),
            ("these very bytes run, whatever they are called", pay,
             {"pm": row("1.1"), "version": "1.2", "version_from": "running", "run_sha": sha["1.1"], "running": True}, mine("1.1"), "", "", False),
            ("it has updated itself since", pay, {"pm": row("1.1"), "version": "1.2", "version_from": "version-file"}, mine("1.1"), "", "1.2", False),
            ("nothing is there", pay, {}, mine("1.0"), "", "", True),
            ("this PC has no file", pay, {}, dict(mine("1.0"), held=False), "", "", False),
            ("a day is no version", pay, {"pm": dict(row("1.1"), v="nightly-2026-12-02")}, mine("1.0"), "", "", False),
            ("numbers of its own rank nothing", dict(pay, own_numbers=True), {"pm": row("1.1")}, mine("1.0"), "", "", False),
            ("a file nobody publishes and that differs goes", dict(pay, repo="", curated=False), {"pm": row("1.0", False)},
             mine("x", "", version=""), "", "", True),
            ("...the same bytes do not", dict(pay, repo="", curated=False), {"pm": row("x", False)}, mine("x", "", version=""), "", "", False),
        ]
        for what, it, con, pc, tag, newer, goes in cases:
            got = (PM.newer_there(it, con, st, pc, tag), PM.pc_goes(it, con, st, pc))
            ok(got == (newer, goes), "newest copy: %s" % what, "%r, want %r" % (got, (newer, goes)))
        # ...A COPY THE CONSOLE MARKS AS NONE OF ITS FIRST (two files in one slot) is still written over by a delivery.
        lst = dict(st, pm={"t": [{"f": "t.elf", "s": 1, "m": 1, "sha": sha["1.2"], "v": "1.2", "vf": "journal", "from": "o/t"}]})
        oth = dict(st, pm={"t": [{"f": "t.elf", "s": 1, "m": 1, "sha": sha["1.2"], "v": "1.2", "vf": "journal", "from": "other/project"}]})
        ok(PM.newer_there(pay, {}, lst, mine("1.1")) == "1.2" and PM.newer_there(pay, {}, oth, mine("1.1")) == ""
           and PM.newer_there(pay, {"pm": row("1.2"), "other_project": {"from": "other/project"}}, st, mine("1.1")) == "",
           "newest copy: what a delivery would write over counts where the console marks no first copy - another project's never")
        ok(PM.pc_goes(pay, {"pm": row("1.0")}, {"api": 1}, mine("1.0")) is True
           and PM.pc_goes(pay, {"version": "1.1", "version_from": "taken"}, {"api": 1}, mine("1.0")) is False,
           "newest copy: a console that names no bytes is sent this PC's, never over one its note says is newer")
        # PAYLOAD MANAGER UPDATES ITSELF: what runs and what waits for its next start count, the copy in its own slot does not.
        pmgr = dict(pay, id="pldmgr", file="pldmgr.elf")
        slf = dict(st, pm_self={"v": "1.0"})
        got = [PM.newer_there(pmgr, dict({"pm": row("1.2"), "version": v, "version_from": "pm-self"}, **more), slf, mine("1.1"))
               for v, more in (("1.2", {}), ("1.0", {}), ("1.0", {"pending": {"v": "1.2"}}))]
        ok(got == ["1.2", "", "1.2"], "newest copy: Payload Manager's is the one that runs, and the one that waits", repr(got))
        # WHAT IS AT WORK IS NEWER THAN EVERYTHING THAT COULD BE STARTED IN ITS PLACE
        def at(v, frm="running", **more):
            return dict({"version": v, "version_from": frm, "running": True}, **more)
        got = [PM.outruns_copies(i, c, st) for i, c in (
            (pay, at("1.2", pm=row("1.0"), pb=row("1.1"))), (pay, at("1.2", pm=row("1.0"), pb=row("1.2"))), (pay, at("1.2", pm=row("1.0"), pm_repo=row("1.2"))),
            (pay, at("1.2", "version-file", pm=row("1.1"))), (pay, at("1.2", pm=row("x", False))), (pay, at("1.2")),
            (pay, at("1.2", "taken", pm=row("1.0"))), (dict(pay, own_numbers=True), at("1.2", pm=row("1.0"))))]
        ok(got == ["1.2", "", "", "1.2", "", "", "", ""],
           "newest copy: a start would put the console back only where each copy of it is proven older than what is at work", repr(got))
        # THE REPOSITORY'S COPY IS WHAT STARTS when it is the only one, or proven newer than each other - from its own folder.
        def lies(slot="repo/t@0a1b", f="t.elf", v="1.2"):
            return dict(st, pm_repo={"t": [{"f": f, "s": 1, "m": 1, "sha": sha[v], "v": v, "slot": slot}]})
        rp = row("1.2")
        want = {"path": "/data/pldmgr/payloads/repo/t@0a1b/t.elf", "sha": sha["1.2"], "v": "1.2"}
        got = [PM.repo_first(pay, c, s) for c, s in (
            ({"pm_repo": rp}, lies()), ({"pm_repo": rp, "pm": row("1.1"), "pb": row("1.0")}, lies()), ({"pm_repo": rp, "pm": row("1.1"), "pb": row("1.2")}, lies()),
            ({"pm_repo": rp, "pm": row("x", False)}, lies()), ({}, lies()), ({"pm_repo": rp}, lies("local/t")), ({"pm_repo": rp}, lies("repo/../x")),
            ({"pm_repo": dict(rp, f="../t.elf")}, lies(f="../t.elf")), ({"pm_repo": rp}, lies(v="1.1")))]
        ok(got == [want, want] + [None] * 7,
           "newest copy: Payload Manager's repository copy is started where it is the newest, by the path the console gave and no other", repr(got))
        # OF THE CONSOLE'S OWN TWO, the one in this app's folder is put where the payload starts from only when it is the newer.
        got = [PM.own_newer(pay, {"pm": a, "pb": b_}, st) for a, b_ in (
            (row("1.0"), row("1.1")), (row("1.1"), row("1.0")), (row("1.0"), row("1.2", False)), (row("1.0"), row("x", False)),
            (row("1.0", False), row("1.1")), (None, row("1.1")), (row("1.1"), row("1.1")))]
        ok(got == ["1.1", "", "1.2", "", "", "", ""], "newest copy: the console's own newer one, by the names either side has", repr(got))
    finally:
        PM.known_versions = kv
    # AN APP: a package by its tile's own ranking, a folder app that lives in one folder by its copies elsewhere too.
    pkg = {"id": "p", "kind": "homebrew", "platform": "PS4", "file": "p.pkg", "title_id": "AAAA00001"}
    app = {"id": "f", "kind": "homebrew", "platform": "PS5", "file": "PPSA00001", "title_id": "PPSA00001", "param_is_tag": True}
    far = {"api": 2, "apps_fp_all": {"PPSA00001": [{"p": "/mnt/usb0/homebrew/PPSA00001", "rv": "01.300.000"}]}}
    has, own = ({"held": True, "version": "1.2", "version_from": "taken"},
                {"held": True, "version": "1.1", "version_from": "param", "sha256": "", "size": 1})
    got = [PM.newer_there(pkg, has, st, own), PM.newer_there(pkg, dict(has, version="1.0"), st, own),
           PM.newer_there(pkg, has, st, dict(own, version_from="name")), PM.newer_there(pkg, has, st, dict(own, version="1.3"), "1.0"),
           PM.newer_there(dict(app, app_root="/data/homebrew"), {}, far, dict(own, version="01.200.000")),
           PM.newer_there(app, {}, far, dict(own, version="01.200.000")),
           PM.newer_there(dict(app, app_root="/data/homebrew"), {}, far, dict(own, version="01.300.000"))]
    ok(got == ["1.2", "", "1.2", "1.2", "01.300.000", "", ""], "newest copy: an app is never put over a newer one, by its number or by its release's",
       repr(got))

    # ONCE PER BOOT, FOR ONE WHOSE PROCESS THE CATALOGUE NAMES.
    on, ks = cat["PS5/onionhen"], cat["PS5/kstuff-ng"]
    rec = {"sha": "", "rv": "", "boot": 1, "up": 100, "now": True}

    def told(it, live=(), asked=("onion_daemon", "kstuff"), up=500, ran=True):
        return PM.loaded_once(it, {"api": 2, "live": set(live), "live_asked": set(asked), "up": up,
                                   "ran": {PM.run_stem(it): rec} if ran else {}})
    got = [told(on, ["onion_daemon"]), told(on), told(on, up=103), told(on, asked=()), told(on, ran=False),
           told(ks, ["kstuff"]), told(ks), told(ks, ran=False), told(dict(on, platform="PS4"), ["onion_daemon"])]
    ok(got == [True, False, True, True, False, True, True, False, False],
       "once per boot: one whose process is known is loaded while the list shows it, or was started a moment ago - by its record only where "
       "nobody looked; a kstuff by either", repr(got))

    # HOW THE CONSOLE IS ASKED
    asked, cj = [], PM.console_json
    PM.console_json = lambda ip, path, post=False, timeout=8.0: asked.append((path, post)) or (200, {"ok": True, "already_running": True})
    try:
        br, slot = _t.SimpleNamespace(ip="10.255.0.7"), {"caps": {"load_slot": 1}}
        got = [PM.console_load(br, pay, cst=slot), PM.console_load(br, pay, cst=slot, again=1), PM.console_load(br, pay, cst={"caps": {}}, again=1)]
    finally:
        PM.console_json = cj
    ok(asked == [("/api/payloads/load?name=t.elf", True), ("/api/payloads/load?name=t.elf&again=1", True), ("/api/payloads/load?name=t.elf", False)]
       and all(got) and got[0].get("already_running") is True,
       "a start of a copy that may lie in Payload Manager's folder alone is a marked POST, and so is one beside a copy that runs", repr(asked))

    # WHAT IS PUBLISHED, AS FAR AS THIS PC HAS READ IT: no question is asked for it.
    keep, gone = dict(PM._rel_cache), PM.upstream_lanes
    PM.upstream_lanes = lambda *a, **k: 1 / 0
    try:
        PM._rel_cache.clear()
        PM._rel_cache.update({"o/t": {"tag": "1.1", "assets": [{"name": "t.elf", "url": "u", "size": 1}]},
                              "o/empty": {"tag": "1.1", "assets": []}, "o/bad": {"error": "x", "tag": "1.1", "assets": [{"name": "t.elf"}]},
                              PM.STABLE_KEY + "o/t": {"tag": "1.0", "assets": [{"name": "t.elf", "url": "u", "size": 1}]}})
        got = [(PM.release_known(x) or {}).get("tag") for x in
               (pay, dict(pay, repo="o/empty"), dict(pay, repo="o/bad"), dict(pay, repo="o/never"), dict(pay, stable_only=True),
                dict(pay, local_only=True), {})]
    finally:
        PM.upstream_lanes = gone
        PM._rel_cache.clear()
        PM._rel_cache.update(keep)
    ok(got == ["1.1", None, None, None, "1.0", None, None],
       "a press decides by the release this PC has read already, of the kind the item is taken from", repr(got))


def lane_checks(PM):
    """Every check of this block, on module PM (the real payloads, or an in-memory perturbed copy)."""
    _c4_fields(PM)
    _c4_bin_scan(PM)
    _c4_bin_lanes(PM)
    _c4_releases(PM)
    _c4_facts(PM)
    _c4_deliver(PM)
    _c4_packs(PM)
    _c4_sections(PM)
    _c4_folders(PM)
    _c4_pairs(PM)
    _c4_press(PM)


def _c4_page_picks(d, edit=None):
    """The page's phbPickAsset over releases.json `_picks`, in node: the file names it chooses. `edit` is
    (text, replacement), one perturbation of that function. None when node is not there or it did not run."""
    import subprocess
    ui = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    i = ui.index("function phbPickAsset(")
    src = ui[i:ui.index("\n}\n", i) + 2]
    if edit:
        if src.count(edit[0]) != 1:
            return None
        src = src.replace(edit[0], edit[1])
    work = []
    for c in d["_picks"]:
        rel = d[c["repo"]] if c["release"] == "newest" else next(
            r for r in d["_lists"][c["repo"]] if r["tag"] == c["release"])
        work.append({"rel": rel, "it": c["item"]})
    js = (src + "\nvar W=" + json.dumps(work) + ";\nconsole.log(JSON.stringify(W.map(function(w){"
          "var a=phbPickAsset(w.rel,w.it);return a?a.name:null;})));\n")
    fd, p = tempfile.mkstemp(suffix=".js")
    try:
        with io.open(fd, "w", encoding="utf-8") as f:
            f.write(js)
        r = subprocess.run(["node", p], capture_output=True, text=True, timeout=120)
        return json.loads(r.stdout) if r.returncode == 0 else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    finally:
        os.remove(p)


def _c4_shipped():
    """What catalogue_checks() is asked of: the curated table, what the two console builds embed, the
    renamer's fold and the page's answers - one dictionary, so a perturbation breaks one of them."""
    import server as _S2
    rd = lambda *p: io.open(os.path.join(ROOT, *p), encoding="utf-8").read()                       # noqa: E731
    return {"cur": json.load(io.open(CURATED, encoding="utf-8")), "fold": dict(_S2._ASCII_FOLD),
            "h5": rd("ps5-app", "onconsole", "payload_bundle.h"),
            "h4": rd("ps4-app", "onconsole", "payload_bundle_ps4.h"), "edit": None}


# THE PROJECTS THAT PUBLISH TEST BUILDS IN THE SAME LIST AS THEIR RELEASES (E1). A pre-release taken by an Update is an
# untested build over a working one - and a nightly's date, read as a version, is above every version after it.
# tools/test_marker_drift.py asks every project which build the app would take today.
# (4.0.3, CONTRACT 4.4: VCFG, at vcfg-labs/vcfg, and Playtendoh publish test builds beside their releases too. ftpsrv and the
# WebKit installer do as well, and are NOT on the list, on purpose: the pre-release each one's lanes take - ftpsrv 1.16.2-ng, the
# only build for PS5 14.24 to 14.42, and the WebKit installer's v0.9.1-pre-8736bec - is the one 4.0.2 took and the one its
# fw_upto names, so tools/test_marker_drift.py takes it as read and asks again when a newer pre-release comes. With
# stable_only every lane fell back to 1.16.1-ng, made for 1.00 to 14.23, and to v0.9.0 - on 13.60 too.)
# (4.0.4: and Leonida Enhanced Edition, whose 'Test version of 3.3.0' (test-3.3.0-1) is a pre-release over v3.2.0.)
# (4.0.4, ON PURPOSE: and SwanStationPS5 (PPSA98510), whose build tools are pre-releases in its list -
# deps-radv-7b59ef27 was its newest release for six and a half hours on 2026-10-12, with no app and a tag that is no version -
# and Mupen64Plus PS5 (PPSA99064), whose list holds the pre-release 00.006.001.)
# (4.0.4, ON PURPOSE: and PS5Upload, 42 of whose 343 releases are pre-releases in its one list - v13.0.11
# was its newest for two and a half hours over the full v13.0.10 on 2026-11-30 - and ProsperoStore (PPSA99000), whose
# pre-releases v1.000.000 to v1.000.101 and a build-cache release with no app sit in the list of its full releases.)
_STABLE_ONLY = ["ATVX13001", "FAKE77031", "PPSA11018", "PPSA98510", "PPSA99000", "PPSA99064", "VCFG00001", "XBOX00001",
                "leonida-ee", "onionhen", "ps-patch-system", "ps5-bazzite-deck", "ps5cemu-har", "ps5upload", "pswloader"]

# WHAT A TOOLTIP SAYS IS WHAT THE PROJECT SAYS (each README read on 2026-12-02): (table, entry, field, what has to be
# in it, what may not be in it any more).
_E4_SAYS = (
    ("payloads", "hyperhen", "needs",
     ("9.40, 12.70, 13.00, 13.20 and 13.60", "Byepervisor", "rest mode and a resume", "close the browser by hand"), ()),
    ("payloads", "byepervisor-reborn", "note", ("HyperHEN's project hosts prebuilt files",), ()),
    ("payloads", "byepervisor-reborn", "note_source_only", ("source_only has to be taken out",), ("picks it up",)),
    ("payloads", "webkit-autoloader-installer", "note", ("restart the console once", "after an Update too"), ()),
    ("payloads", "ps5-bazzite-deck", "fw", ("10.00 to 13.60", "3.00 to 7.61", "not on 8.xx or 9.xx"), ("11.00",)),
    ("homebrews", "PPSA99170", "fw", ("10.01", "13.40 and 13.60"), ("untested", "failing")),
    ("homebrews", "PPSA99170", "needs", ("never OnionHEN",), ()),
    ("homebrews", "ps5sx2", "fw", ("any firmware", "up to 13.60"), ()),
    ("homebrews", "porpoise", "needs",
     ("1.7 beta 4 or newer", "kstuff", "PPSA99764", "/data/OnionHEN/config.ini"), ()),
    ("homebrews", "XCLD00003", "note",
     ("can remember the sign-in", "/data/pkg", "for Fortnite a free Microsoft account"), ("only in memory",)),
    ("homebrews", "XCLD00003", "note_assets", ("16,646,144", "18,219,008"), ("All public releases",)),
    ("homebrews", "ITEM00001", "note_own_numbers", ("nine releases", "PS4-1.09"), ("only release",)),
    ("homebrews", "ATVX13001", "note_source_only", ("source_only has to be taken out",), ("picks it up",)),
    # ...and what this app does with its own number is what the shared update rows say (playden-*).
    ("homebrews", "FAKE77031", "note_param", ("every beta carries its final's", "by its first two numbers"),
     ("A newer installed number still beats",)),
)


# PERTURBED: deploy_payload names Payload Manager's copy by the folder's file before the entry's file_as -> E5: ...also the copy of it that was put into the folder by hand
def _c4_hand_named(rels, cur):
    """(ids, what went wrong) over the PS5 payloads with a `file_as`: each is found in the folder under the name its
    newest release gives it and delivered, the real way, to a console that has no copy yet."""
    import sync_payload_bins as _S5
    sent, off, named = [], [], []
    saved = (P.console_apply, P.known_versions)
    d = tempfile.mkdtemp(prefix="pms-handnamed-")
    P.console_apply = lambda ip, name, pm="", **k: (named.append((name, pm)), (200, {"ok": True, "staged": "x"}))[1]
    P.known_versions = lambda root=None: {}
    try:
        for row in _S5._curated_rows("PS5", cur):
            rel = rels.get(str(row.get("repo") or ""))
            a = P.pick_asset(rel, row) if (rel and row.get("file_as")) else None
            if row.get("kind") != "payload" or not a:
                continue
            path = os.path.join(d, a["name"])
            with io.open(path, "wb") as f:
                # (a whole header: x86-64, a shared object - what both consoles' loaders take - and the entry's marker)
                f.write(b"\x7fELF\x02\x01\x01" + b"\0" * 9 + b"\x03\0\x3e\0" + b"\0" * 44
                        + str(cur["payloads"][row["id"]].get("marker") or "").encode("utf-8") + b"\0" * 300)
            it = dict(row, file=a["name"], have=True)
            del named[:]
            cst = {"api": 2, "platform": "PS5", "pm": {}, "gh": {}, "have_x": {}, "caps": {}}
            br = type("B", (), {"ip": "198.51.100.1", "fs_write": lambda s, dest, f, size=0, timeout=0: True})()
            P.deploy_payload(br, {}, it, cst, src=path)
            sent.append(row["id"])
            if len(named) != 1 or len(set(P.proc_stem(x) for x in named[0])) != 1 or P.proc_stem(named[0][0]) != P.item_stem(row):
                off.append("%s (%s): the console is told %r" % (row["id"], a["name"], named))
    finally:
        P.console_apply, P.known_versions = saved
        shutil.rmtree(d, ignore_errors=True)
    return sent, off


def _names_only(ent):
    """4.0.2: a payload entry that only NAMES a file - made for one console by `platform`, and neither offered,
    carried, retired, local_only nor ours (ElKerninoStuff, the El Nino installer)."""
    ent = ent or {}
    return bool(ent.get("marker") and ent.get("repo") and (ent.get("platform") or ent.get("platforms"))
                and not any(ent.get(f) for f in ("catalog", "retired", "local_only", "ours", "place", "bundled")))


def _reached_by_marker(key, ent, cur):
    """Is the entry reached by the scan of a file that carries its marker, in a folder of its own?"""
    plat = str(ent.get("platform") or (ent.get("platforms") or ["PS5"])[0]).upper()
    tree = tempfile.mkdtemp(prefix="pms-reach-")
    try:
        gdir = os.path.join(tree, "Payloads", plat, "a folder named after nothing")
        os.makedirs(gdir)
        with io.open(os.path.join(gdir, "renamed by hand.elf"), "wb") as f:
            f.write(ELF_HEAD + str(ent.get("marker")).encode("utf-8") + b"\0" * 64)
        rows = P.scan(tree, cur)
        P.apply_curated(rows, cur)
        return any(r.get("curated_key") == key for r in rows)
    finally:
        shutil.rmtree(tree, True)


# PERTURBED: one of the newest entries missing from the table (ATVX16001, tools/fixtures/sections_cases.json) -> F1: every curated entry carries the section the table gives it, and the table knows every entry
def catalogue_checks(ctx=None):
    """F1, F2, F4, F6, F7 gates on assets/payloads/curated.json itself, and the two tables that must be one."""
    ctx = ctx or _c4_shipped()
    cur = ctx["cur"]
    fx = _fx4("sections_cases.json")
    ents = dict((s, dict((k, v) for k, v in cur[s].items() if isinstance(v, dict))) for s in ("payloads", "homebrews"))
    bad = []
    for s in ("payloads", "homebrews"):
        filed = fx["entries"][s]
        for k in sorted(set(ents[s]) | set(filed)):
            if (ents[s].get(k) or {}).get("section") != filed.get(k) or filed.get(k) not in P.SECTIONS:
                bad.append("%s/%s: %r, the table says %r" % (s, k, (ents[s].get(k) or {}).get("section"),
                                                             filed.get(k)))
    ok(not bad, "F1: every curated entry carries the section the table gives it, and the table knows every entry",
       "; ".join(bad[:5]))
    both = dict(ents["payloads"], **ents["homebrews"])
    games = dict((k, v) for k, v in both.items() if isinstance(v.get("game"), dict))
    words = {"fps", "framegen", "fix", "graphics", "mod", "menu", "patch", "tool"}
    # (4.0.3: nine - FGNG, which replaces ps5-mvfg, and Leonida Enhanced Edition are two more GTA VI items)
    ok(sorted(games) == sorted(k for k, v in both.items() if v.get("section") == "games") and len(games) == 9,
       "F4: a `game` block and the games section are the same entries", repr(sorted(games)))
    for k, v in sorted(games.items()):
        g = v["game"]
        ok(g.get("when") in ("before", "running", "any") and g.get("does") and set(g["does"]) <= words
           and all(re.match(r"^[A-Z]{4}\d{5}$", t) for t in g.get("title_ids") or [])
           and isinstance(g.get("name"), str) and g.get("folder") and not re.search(r'[\\/:*?"<>|]', g["folder"]),
           "F4: %s says when to send it, what it does and for which game, in the contract's words" % k, repr(g))
        ok(k in ents["homebrews"] or not v.get("title_id"),
           "F4: %s carries no title_id of its own - that would say the mod IS the game" % k)
        # (REWRITTEN 4.0.0: one of them comes with the app - that is no start. Its bundle row says autostart 0: L5 of
        # test_payload_projects.py.)
        ok(v.get("autostart") is not True, "F4: %s never starts by itself" % k)
    refs = [(k, r) for k, v in both.items()
            for r in P.conflicts_of(v) + P.requires_of(v) if r not in both]
    ok(not refs, "F4: what an entry requires or conflicts with is an entry", repr(refs))
    emb = set(re.findall(r'([A-Za-z0-9_.-]+)\.(?:elf|bin)', ctx["h5"] + ctx["h4"]))
    inb = sorted(k for k, v in games.items() if {k, P.item_stem(dict(v, file=""))} & emb)
    brings = sorted(k for k, v in games.items() if "carried/" in json.dumps(v.get("bundled") or ""))
    # REWRITTEN 4.0.0: Leonida Menu, which nobody publishes, is the one a build embeds - because its entry says so.
    # REWRITTEN 4.0.3: ...and since its v0.7.1 does not fit the PS5 build, the entry says the exe alone carries it
    # (`bundled_in`), so no console build embeds a game item: what a build embeds is what this app brings less that.
    built = sorted(k for k in brings if (games[k].get("bundled_in") or {}).get("PS5") != "exe")
    ok(inb == built == [] and brings == ["leonidaloader"] and games["leonidaloader"].get("bundled_in") == {"PS5": "exe"}
       and "shadowmountplus" in emb and len(emb) >= 8,
       "F4: no game item is embedded in a console build but the one its entry says this app brings", repr((inb, brings)))
    loc = [k for k, v in both.items() if v.get("local_only")]
    leo = both["leonidaloader"]
    # REWRITTEN 4.0.3: NoUpdate is local_only again - its project and its maker's account are gone (404), so the copy in
    # the user's own folder is the only one there is; it is not offered, and names no project and no page (E4 below).
    # The Leonida Menu comes with the exe alone (`bundled_in`).
    ok(loc == ["noupdate"] and not both["noupdate"].get("catalog") and both["noupdate"].get("repo") is None
       and leo.get("repo") is None and not leo.get("source_index") and not leo.get("asset")
       and leo.get("bundled") == {"PS5": "carried/PS5/leonidaloader.elf"} and leo.get("bundled_in") == {"PS5": "exe"}
       # REWRITTEN 4.0.1: v0.6 reads the translation in lang/, and a settings file its web server writes on a PC.
       and leo.get("data_files") == {
           "language.json": {"dest": "/data/leonida/lang/language.json", "was": "/data/leonida/language.json", "merge": "filled"},
           "webrender.cfg": {"dest": "/data/leonida/webrender.cfg", "in": "LeonidaWebServer", "lines": ["token", "host", "port"]}}
       and all(n in leo.get("note", "") for n in ("AlexZero", "goodfeelings", "LeonidaVI", "comes with this app")),
       "F6: the one item with no upstream names none, comes with the app, and says whose it is", repr((loc, leo)))
    # E7.5: PKG-ZONE STATES A LENGTH AND NO CHECKSUM, and its packages repeat a length - so a length is never proof
    # of one of them, on any lane (proves_release, the page's twin), or a newer one is never offered.
    zone = sorted(k for k, v in both.items() if v.get("source_api") == "pkg-zone")
    ok(zone == ["ATVX16001", "ITEM00001", "LAPY20009", "LAPY20011"] and all(both[k].get("same_size") is True for k in zone),
       "E7.5: an entry read out of pkg-zone's catalogue never takes a length for proof", repr(zone))
    # F7: what opens the console's memory to the network, and what nothing may start by itself
    # REWRITTEN 4.0.0: ps5debug-NG has a port - its UDP beacon, which the console looks at. No TCP port of a debugger
    # is one: the first writes kernel memory for whoever connects.
    for k in ("ps5debug-ng", "ps4debug-ng"):
        st = P.item_stem(dict(both[k], file=""))
        ok(both[k].get("layer") == "jailbreak" and both[k].get("autostart") is False
           and (both[k].get("port"), both[k].get("probe"), both[k].get("stays")) == ((1010, "udp", None) if k == "ps5debug-ng"
                                                                                     else (0, None, "boot"))
           and st in P.NEVER_AUTO and "any device on your network can read and change the console's memory" in str(both[k].get("note"))
           and not both[k].get("confirm_note"),
           # REWRITTEN 4.0.0: its question said so. One press runs it, and its tooltip says what it opens.
           "F7: %s is never started as a side effect, and its tooltip says what it opens" % k, st)
    # ONE PRESS RUNS A PAYLOAD. What asks first is what costs something: the console itself, its data, or its settings.
    asks = sorted(k for k, v in both.items() if str(v.get("confirm_note") or "").strip())
    # REWRITTEN 4.0.4: and nexHEN on both consoles - it replaces the ELF loader, writes into the system's
    # folders and deletes a downloaded system update; on a PS4 with GoldHEN it ends the process this app's program runs in.
    ok(asks == ["nexhen", "nexhen-ps4", "noupdate", "ps4mount", "ps5-bazzite-deck", "ps5-linux-loader", "pswloader"],
       "F7: the entries whose first press asks are the ones whose start costs something, and no other", repr(asks))
    # GREEN MEANS IT WORKS: whose start counts with nothing left to look for - and how long. Everything else has a
    # process or a port of its own, or ends by itself, and then a start this boot says nothing.
    st = dict((k, v["stays"]) for k, v in both.items() if v.get("stays") is not None)
    # (REWRITTEN 4.0.3: no patch in the running game says it any more - the GTA VI FPS Unlocker, a v1.x build that patched
    # once and ended, became ViceTuner, whose v2 stays running with its game and serves its own page: `resident`, below)
    # (REWRITTEN 4.0.4: and nexHEN on both consoles - its daemon's name, "nexHEN Daemon", has a space no
    # console's question about running payloads carries, so the record of its start counts)
    ok(st == {"hyperhen": "boot", "byepervisor-reborn": "boot", "ps4debug-ng": "boot", "nexhen": "boot", "nexhen-ps4": "boot"},
       "a start counts for a homebrew enabler and a debugger that leave no process, until the console starts again, and "
       "for a patch in the running game while it runs - and on no other entry", repr(st))
    # WHEN A NEW COPY OF A MOD STARTS, where this app cannot stop the one that runs (payloads.game_why): with the next start of its game,
    # or with the console's. Each from its project's own words: LPZ Framegen's second copy says "To load another version, restart the
    # PS5", VI-Patch's settings file that it stays until rest mode or power off, ps5-mvfg's README that it arms every start of the
    # game; PS Patch System leaves its patch server. Leonida Menu ends with the game, and the FPS unlocker once it has patched it.
    res = sorted(k for k, v in games.items() if (v.get("game") or {}).get("resident") is not None)
    # (4.0.3: and ViceTuner, whose v2 is a daemon; FGNG, which arms each start of the game; Leonida Enhanced Edition, which
    # like VI-Patch keeps its settings and runs on - each from its own source or README)
    ok(res == ["gtavi-unlockfps", "leonida-ee", "lpz-framegen", "ps-patch-system", "ps5-fgng", "ps5-mvfg", "vi-patch"]
       and all(games[k]["game"]["resident"] is True for k in res)
       and sorted(k for k, v in games.items() if v.get("on_update") == "manual") == ["leonidaloader", "lpz-framegen"],
       "which game items go on when their game is closed, and which two of all this app cannot stop", repr(res))
    procs = dict((k, v["proc"]) for k, v in both.items() if v.get("proc") is not None)
    # (4.0.3: ViceTuner runs as ViceTuner.elf - its source's PROC_NAME - and lands as gtavi.unlockfps.elf, its slot's name)
    ok(procs == {"onionhen": "onion_daemon", "ps5-mvfg": "auto-ps5-mvfg", "ps-patch-system": "patch-server", "gtavi-unlockfps": "vicetuner"}
       and all(len(p + ".elf") <= 19 and P.proc_stem(p) == P.proc_stem(p + ".elf") == p != "payload" for p in procs.values()),
       "the four that run under another name than their file's say which - one Payload Manager can show whole (19 "
       "characters with .elf), and never payload, which is this app's own there", repr(procs))
    ok((both["leonidaloader"].get("game") or {}).get("requires") == ["ps5debug-ng"],
       "F7: ...and what needs one says so, as a fact and not a chain")
    # ...and what takes the console away, or can: said in the question, not in a tooltip nobody has open.
    systems = sorted(k for k, v in ents["payloads"].items() if v.get("section") == "os")
    ok(systems == ["ps5-bazzite-deck", "ps5-linux-loader", "pswloader"],
       "F7: the payloads that start another system (control)", repr(systems))
    for k in systems:
        q = str(both[k].get("confirm_note") or "")
        ok("rest mode" in q and "this app loses" in q,
           "F7: %s's question says it ends in rest mode and takes the console from this app" % k, repr(q))
    q = str(both["ps4mount"].get("confirm_note") or "")
    ok("rest mode" in q and "erase everything" in q and "Power Saving" in q and q in str(both["ps4mount"].get("note")),
       "F7: ps4mount's question says what rest mode does to the console, and its tooltip the same sentence", repr(q))
    # E1: WHICH PROJECTS ARE TAKEN BY THEIR FULL RELEASES, every one by name: a field every lane reads was on four
    # entries, nothing said which, and two projects with nightlies and betas had none.
    so = sorted(k for k, v in both.items() if v.get("stable_only"))
    ok(so == _STABLE_ONLY and all(both[k]["stable_only"] is True for k in so),
       "E1: stable_only is on the projects that publish test builds beside their releases, and on no other",
       "missing %r, extra %r" % (sorted(set(_STABLE_ONLY) - set(so)), sorted(set(so) - set(_STABLE_ONLY))))
    # E5: ONE NAME PER PAYLOAD. A release that names its file after its day lands in a slot of its own each time, the
    # tile does not find it and the restart rules do not know it - unless the entry says the one name (`file_as`).
    import sync_payload_bins as _S5
    rels, named, odd = _fx4("releases.json"), [], []
    for plat in ("PS5", "PS4"):
        for row in _S5._curated_rows(plat, cur):
            rel = rels.get(str(row.get("repo") or ""))
            if row.get("kind") != "payload" or row.get("place") or not rel:
                continue
            a = P.pick_asset(rel, row)
            if not a:
                continue
            lands, knows = P.proc_stem(str(row.get("file_as") or "") or a["name"]), P.item_stem(row)
            named.append(row["id"])
            if lands != knows:
                odd.append("%s %s: %s lands as %r, the console is asked for %r" % (plat, row["id"], a["name"], lands,
                                                                                  knows))
    ok(not odd and len(set(named)) >= 20 and {"ps5-linux-loader", "ps4debug-ng", "onionhen", "hyperhen"} <= set(named),
       "E5: the file a payload's release names is the one a console knows it by", "; ".join(odd) or repr(sorted(named)))
    # ...AND A COPY PUT INTO THE FOLDER BY HAND KEEPS ITS RELEASE'S NAME. The console holds the name it was sent and the
    # name of Payload Manager's copy to one stem (pl_route_apply: "That is another payload's copy"), so the moment an
    # entry has a `file_as`, every lane has to call Payload Manager's copy by it too.
    sent, off = _c4_hand_named(rels, cur)
    ok(sent and "ps5-linux-loader" in sent and not off,
       "E5: ...also the copy of it that was put into the folder by hand, for the console and Payload Manager alike",
       "; ".join(off) or repr(sent))
    # ...AND WHAT IS LOADED ONCE IN ONE BOOT IS THAT WHATEVER ITS FILE IS CALLED (4.0.0): Payload Manager's repository names
    # Kstuff-NG's file kstuff-ng_v1.03.elf, and by that name's stem it was no kstuff - nothing asked whose copy the slot holds,
    # and it was started beside the one that runs. Read by the scan, from its bytes, under such a name.
    # (REWRITTEN 4.0.4: the PS5's entries - loaded_once is a PS5 rule, and nexHEN's PS4 build, whose stem
    # is nexhen too, is never scanned out of a PS5 folder; nexHEN joins the list)
    once = sorted(k for k, v in ents["payloads"].items()
                  if not v.get("retired") and P.curated_serves(v, "PS5")
                  and P.item_stem({"asset": v.get("asset")}) in P.ONCE_PER_BOOT)
    off, live = [], {"live": {"kstuff", "onion_daemon", "hyperhen", "byepervisor", "nexhen"}}
    tree = tempfile.mkdtemp(prefix="pms-once-")
    try:
        for k in once:
            gdir = os.path.join(tree, "Payloads", "PS5", ents["payloads"][k]["title"])
            os.makedirs(gdir)
            for name in ("%s_v9.9-beta2.elf" % k, "renamed by hand.elf"):
                with io.open(os.path.join(gdir, name), "wb") as f:
                    f.write(ELF_HEAD + str(ents["payloads"][k].get("marker") or "nothing known").encode("utf-8") + name.encode())
                row = next((i for i in P.build(tree, cur, {})["items"] if i.get("path") and i.get("curated_key") == k), {})
                if not (P.item_stem(row) in P.ONCE_PER_BOOT and P.loaded_once(row, live) and row.get("file")):
                    off.append("%s: %s -> %r" % (k, name, P.item_stem(row)))
                os.remove(os.path.join(gdir, name))
    finally:
        shutil.rmtree(tree, True)
    # (the stem and .elf: a console's own download lands under file_as, beside the copy its shop wrote there at boot)
    off += ["%s: lands as %r" % (k, ents["payloads"][k].get("file_as")) for k in once
            if ents["payloads"][k].get("file_as") != P.item_stem({"asset": ents["payloads"][k]["asset"]}) + ".elf"]
    ok(once == ["byepervisor-reborn", "elkerninostuff", "hyperhen", "kstuff-ng", "nexhen", "onionhen"] and not off,
       "once per boot: a kstuff or a HEN is one whatever its file is called", "; ".join(off) or repr(once))
    # F4: WHAT CHANGES ONE GAME'S FRAMES IS ASKED ABOUT BEFORE A SECOND ONE RUNS (phbConflictOf reads either side).
    def clash(a, b):
        return b in P.conflicts_of(both[a]) or a in P.conflicts_of(both[b])
    frames = sorted(k for k, v in games.items()
                    if {"fps", "framegen"} & set(v["game"]["does"]) and "PPSA38500" in v["game"]["title_ids"])
    open_ = [(a, b) for i, a in enumerate(frames) for b in frames[i + 1:] if not clash(a, b)]
    open_ += [(a, "ps-patch-system") for a in ("vi-patch", "ps5-mvfg", "gtavi-unlockfps") if not clash(a, "ps-patch-system")]
    # (4.0.3: FGNG and Leonida Enhanced Edition change the same frames - each pair asks, from the makers' own words)
    ok(frames == ["gtavi-unlockfps", "leonida-ee", "lpz-framegen", "ps5-fgng", "ps5-mvfg", "vi-patch"] and not open_,
       "F4: two items that change one game's frames ask before they run together", repr((frames, open_)))
    mute = [k for k, v in games.items() if str(v.get("blurb") or "").startswith("Frame generation")
            and "framegen" not in v["game"]["does"]]
    ok(not mute, "F4: an item that generates frames says so in `does`", repr(mute))
    # E3: Android TV is two programs in one project. The 13's needle without its dot is inside the 16's file name.
    a13, a16 = both["ATVX13001"], both["ATVX16001"]
    files = {"assets": [{"name": n_} for n_ in ("Android-TV-for-PS4-16-v0.2.pkg", "Android-TV-for-PS4-1.1-b132.pkg")]}
    got = P.pick_asset(files, dict(a13, kind="homebrew")) or {}
    only = P.pick_asset({"assets": files["assets"][:1]}, dict(a13, kind="homebrew"))
    ok(got.get("name") == "Android-TV-for-PS4-1.1-b132.pkg" and only is None and a16.get("repo") is None
       and a16.get("title_id") == "ATVX16001" and a13.get("title_id") == "ATVX13001",
       "E3: Android TV 13 and 16 are two programs, and neither takes the other's file", repr((got, only)))
    zone = dict((k, v) for k, v in ents["homebrews"].items() if v.get("source_api") == "pkg-zone")
    off = [k for k, v in zone.items()
           if v.get("source_match") != dict((p_, "/download/%s/%s/" % (p_.lower(), k))
                                            for p_ in (v.get("platforms") or [v.get("platform")])) or v.get("asset") != k]
    ok(sorted(zone) == ["ATVX16001", "ITEM00001", "LAPY20009", "LAPY20011"] and not off,
       "E3: a pkg-zone entry is found by its own title id, on the consoles it is for", repr((sorted(zone), off)))
    # E4: an entry whose project is gone gives nobody a button to a dead page (Get more lists what has an upstream).
    # REWRITTEN 4.0.3: ProsperoEden's project is back (Swordpdf/ProsperoEden), and NoUpdate's is the one gone - its
    # repository and its maker's account answer 404 - so the rule is held on NoUpdate, and ProsperoEden names its new home.
    nu, pe = both["noupdate"], both["prosperoeden"]
    ok(nu.get("repo") is None and not nu.get("homepage") and not nu.get("source_index") and nu.get("local_only") is True
       and not nu.get("catalog") and "Gone:" in str(nu.get("note_source")),
       "E4: an entry whose project is gone names no project and no page, and says what happened",
       repr((nu.get("repo"), nu.get("homepage"))))
    ok(pe.get("repo") == "Swordpdf/ProsperoEden" and pe.get("homepage") == "https://github.com/Swordpdf/ProsperoEden"
       and not pe.get("source_only") and "Removed by its author" not in str(pe.get("note")),
       "E4: an entry whose project moved names where it is now, and no longer says it was removed (ProsperoEden, 4.0.3)",
       repr((pe.get("repo"), pe.get("homepage"), pe.get("source_only"))))
    for s, k, field, must, gone in _E4_SAYS:
        txt = str(ents[s][k].get(field) or "")
        ok(all(m in txt for m in must) and not any(g in txt for g in gone),
           "E4: %s says in `%s` what its project says" % (k, field),
           repr(([m for m in must if m not in txt], [g for g in gone if g in txt])))
    ok(both["lpz-framegen"]["game"]["versions"] == ["01.002.001", "01.002.002"],
       "E4: lpz-framegen names both game versions its README does", repr(both["lpz-framegen"]["game"]["versions"]))
    # E7.4: THE PAGE CHOOSES THE SAME FILE. The same table as the PC's pick, in node - and the rule is what
    # makes the difference: without the systems' own names the PS4's shorter file is taken again.
    d = _fx4("releases.json")
    got = _c4_page_picks(d, ctx["edit"])
    off = [(c["id"], g, c["want"]) for c, g in zip(d["_picks"], got or []) if g != c["want"]]
    ok(got is not None and len(got) == len(d["_picks"]) and not off,
       "E7.4: the page's choice of a release's file, on every pick of the table", repr(off[:4] if got else got))
    old = _c4_page_picks(d, ('["ps4","orbis"]:(p==="ps5")?["ps5","prospero"]', '["ps4"]:(p==="ps5")?["ps5"]'))
    ok(old is not None and [c["id"] for c, g in zip(d["_picks"], old) if g != c["want"]]
       == ["pps-never-orbis-for-ps5", "pps-bundle-ps5-shortest-prospero"],
       "E7.4: ...and without the systems' own names exactly the two PS Patch System picks go wrong",
       repr([c["id"] for c, g in zip(d["_picks"], old or []) if g != c["want"]]))
    # F2: ONE FOLD TABLE. The renamer folds a title into a file name with a table of its own, which keeps the
    # case and knows a few marks beside letters; over the letters of F2's range the two are one.
    off = [(k, ctx["fold"].get(k), v) for k, v in sorted(P.NAME_FOLD.items())
           if str(ctx["fold"].get(k, "")).lower() != v]
    ok(not off, "F2: the renamer's fold is the name key's, over every letter of the table", ascii(off[:6]))
    _c4_catalogue_404(ctx, both, ents)
    _c4_catalogue_404b(ctx, both, ents)


# 4.0.4: the entries 4.0.4 adds (E1), the ones it moves (E2) and what it leaves out (E3)
# (Garlic SaveMgr is not in 4.0.4 - its project's release list mixes its Android and iOS apps with the PS5 build - so
# it is one of what is left out, in curated.json's _LEFT_OUT)
_E404_PAY = ("haul", "web-file-manager", "omnipad-ce")
_E404_APPS = ("PPSA99303", "PPSA99249", "PPSA98510", "PPSA99251", "PPSA99064", "PPSA99924", "PPSA98567", "PPSA85300",
              "RPCS00001", "KBMP00001")
# WHAT IS LEFT OUT IS NAMED WITH ITS REASON, IN PLAIN WORDS (E3). curated.json is public: its _LEFT_OUT names what is
# left out and why, and the words it must never carry are pinned here by their digests - the sha256 of each one as a
# lower-case word of a text (runs of [a-z0-9]) - for the table and for every tracked file, this one included: each goes
# to GitHub. This file carries one digest, a canary's: _E3_CANARY, a word that names nothing (spelt in two halves, so
# this file never carries it). A perturbation puts it into the table, another into a tracked file, and each check goes
# red by its digest alone. The others are read at import from a git-ignored file, where there is one: a sha256 a line,
# '#' to the end of a line a comment.
_E3_UNSAID = ("223ff4b984520001056679a916ccc5be507aa2fae550c59df2778afe0a301351",)
_E3_CANARY = "pmse1" + "canary"


def _e3_digests(path):
    """The digests in the file at `path`, in lower case - one a line, '#' to the end of a line a comment - or () where
    there is no such file."""
    try:
        with io.open(path, encoding="utf-8-sig") as f:
            return tuple(w for w in (ln.split("#", 1)[0].strip().lower() for ln in f) if w)
    except OSError:
        return ()


_E3_UNSAID = frozenset(_E3_UNSAID + _e3_digests(os.path.join(ROOT, "internal", "e3_unsaid.txt")))
# ...and words the table never carries, in any case: each a regular expression over its keys and strings
_E3_MOVED = (r"(?i)\bdecision", r"(?i)\bpiracy\b", r"(?i)\bthe[ ]owner\b")
# (what is never read as text: a file of one of these types, or with a NUL in its first 8 KB - and what this app carries of
# other makers': the payloads it carries with their documents, the Leonida Menu's translations among them, the game patches
# and the cheat files, whose words are theirs and as opaque here as the payloads' bytes)
_E3_BINARY = (".elf", ".oelf", ".prx", ".exe", ".pkg", ".bin", ".z", ".zip", ".db", ".sfo", ".mc4", ".png", ".jpg", ".jpeg",
              ".gif", ".ico", ".webp", ".ttf", ".woff", ".woff2")
_E3_THEIRS = ("ps5-app/onconsole/payloads/", "ps5-app/patches-lib/", "assets/cheats/")
_E3_READ = {}


def _e3_unsaid(text):
    """The lower-case words of `text` (runs of [a-z0-9]) whose sha256 is one of _E3_UNSAID, sorted."""
    seen = _E3_READ.setdefault("sha", {})
    out = set()
    for w in set(re.findall(r"[a-z0-9]+", text.lower())):
        h = seen.get(w)
        if h is None:
            h = seen[w] = hashlib.sha256(w.encode("utf-8")).hexdigest()
        if h in _E3_UNSAID:
            out.add(w)
    return sorted(out)


def _e3_tracked():
    """[(file, word)] of every tracked text file whose words take in one of _E3_UNSAID's, but _E3_THEIRS - read once a run;
    None where git cannot list the files (_E3_READ["read"] is the files read). Files git does not list are never
    read (a git-ignored file added by force is listed, and read)."""
    if "hits" not in _E3_READ:
        import subprocess
        try:
            r = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, timeout=120)
            files = [f for f in r.stdout.decode("utf-8", "replace").split("\0") if f] if r.returncode == 0 else None
        except (OSError, subprocess.SubprocessError):
            files = None
        hits, read = (None if not files else []), set()
        for rel in files or []:
            if rel.startswith(_E3_THEIRS) or rel.lower().endswith(_E3_BINARY):
                continue
            try:
                with io.open(os.path.join(ROOT, rel), "rb") as f:
                    data = f.read()
            except OSError:
                continue
            if b"\0" not in data[:8192]:
                read.add(rel)
                hits.extend((rel, w) for w in _e3_unsaid(data.decode("utf-8", "replace")))
        _E3_READ["hits"], _E3_READ["read"] = hits, read
    return _E3_READ["hits"]


def _c4_js_fn(src, name):
    """The text of one function of the page, bounded by its own braces ("" when the page has none)."""
    i = src.find("function %s(" % name)
    if i < 0:
        return ""
    d = 0
    for j in range(src.index("{", i), len(src)):
        if src[j] == "{":
            d += 1
        elif src[j] == "}":
            d -= 1
            if d == 0:
                return src[i:j + 1]
    return ""


def _c4_succ_lanes(cur):
    """4.0.4 E2: WHAT THE UPDATE LANES ASK ABOUT, RUN AND NOT READ - the PC's own list (server.py
    _payloads_updates, no console named) and a console's own Check (the page's phbConsoleSweep, in node), given the shipped
    catalogue row of ps5-mvfg with the source_only `cur` gives it, held on both sides, and a control: the same row as a
    source-only entry that names no successor (another id), which both lanes still ask about. (PC ids, page ids or None)."""
    import server as _SV
    cat = json.load(io.open(CAT, encoding="utf-8"))
    row = dict(next(i for i in cat["items"] if i.get("id") == "ps5-mvfg" and i.get("platform") == "PS5"))
    so = ((cur.get("payloads") or {}).get("ps5-mvfg") or {}).get("source_only")
    if so is None:
        row.pop("source_only", None)
    else:
        row["source_only"] = so
    ctl = dict(row, id="mvfg-no-successor", source_only=True)
    pe, asked = _SV.payload_engine, []
    saved = (pe.live_catalog, pe.sweep_upstreams, pe.remember_version, pe.console_record)

    def sweep(its, **kw):
        asked.extend(str(i.get("id")) for i in its)
        return [{"tag": "v1.0.0", "url": "u", "published": "x", "assets": [{"name": "ps5-fg-ng-1.0.0.elf", "size": 1}]}
                for _i in its]
    try:
        pe.live_catalog = lambda cfg, web: ({"items": [dict(row), dict(ctl)]}, "sig")
        pe.sweep_upstreams = sweep
        pe.remember_version = lambda *a, **k: True
        pe.console_record = lambda *a, **k: False
        sv = types.SimpleNamespace(cfg={}, fleet=types.SimpleNamespace(ids=lambda: [], bridge=lambda c: None))
        _SV._DetachedHandler(sv)._payloads_updates({})
    finally:
        (pe.live_catalog, pe.sweep_upstreams, pe.remember_version, pe.console_record) = saved
    import subprocess
    ui = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    fns = [_c4_js_fn(ui, f) for f in ("phbConsoleSweep", "phbHasUpstream", "phbSourceKey", "phbConHas")]
    if not all(fns):
        return asked, None
    js = ("var PHB={items:[],platform:'PS5',checkGen:1,base:'',console:'c'};\n" + "\n".join(fns) + r"""
var ASK=[]; function phbUpstreamFor(it){ ASK.push(String(it.id)); return Promise.resolve(null); }
function phbUpstream(r){ ASK.push(String(r)); return Promise.resolve(null); }
function phbRowsFor(){ return []; } function phbUpsPaint(){} function phbFwNowAsk(){ return false; } function phbItemFor(){ return null; }
PHB.items=""" + json.dumps([dict(row, here=True), dict(ctl, here=True)]) + r""";
phbConsoleSweep(false).then(function(){},function(){}).then(function(){ console.log(JSON.stringify(ASK)); process.exit(0); });
""")
    fd, p = tempfile.mkstemp(suffix=".js")
    try:
        with io.open(fd, "w", encoding="utf-8") as f:
            f.write(js)
        r = subprocess.run(["node", p], capture_output=True, text=True, timeout=60)
        return asked, (json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 and r.stdout.strip() else None)
    except (OSError, ValueError, subprocess.SubprocessError):
        return asked, None
    finally:
        os.remove(p)


def _c4_catalogue_404(ctx, both, ents):
    cur = ctx["cur"]
    mv, fg = both["ps5-mvfg"], both["ps5-fgng"]
    # REWRITTEN 4.0.4 (E2): it checked the flag alone, while both update lanes still asked about ps5-mvfg and a
    # console's own drawer showed "ps5-mvfg 0.9 -> v1.0.0 - the newest release has no file that could replace this one" -
    # FGNG's release. source_only names its successor now, and the lanes themselves are run: neither asks about it, both
    # still ask about a source-only entry with no successor (tools/fixtures/update_rows_cases.json mvfg-successor-asks-no-lane
    # holds the rows of both lanes to it).
    pc_ask, page_ask = _c4_succ_lanes(cur)
    ok(mv.get("source_only") == "ps5-fgng" and mv.get("repo") == "Swordpdf/ps5-mvfg" and fg.get("repo") == "Swordpdf/ps5-fgng"
       and not fg.get("source_only") and "1476748221" in str(mv.get("note_source_only")) and not mv.get("local_only")
       and pc_ask == ["mvfg-no-successor"] and page_ask == ["mvfg-no-successor"],
       "4.0.4 E2: ps5-mvfg asks no lane - its renamed repository publishes FGNG, the one lane of that project - and keeps its "
       "old name as its identity: neither this PC's Updates list nor a console's own Check asks about it",
       repr((mv.get("source_only"), mv.get("repo"), fg.get("repo"), pc_ask, page_ask)))
    succ = [(s, k, v["source_only"]) for s in ("payloads", "homebrews") for k, v in sorted(ents[s].items())
            if isinstance(v.get("source_only"), str)]
    bad = [x for x in succ if not (isinstance(ents[x[0]].get(x[2]), dict) and x[2] != x[1]
                                   and not ents[x[0]][x[2]].get("source_only") and ents[x[0]][x[2]].get("catalog")
                                   and ents[x[0]][x[2]].get("platform") == ents[x[0]][x[1]].get("platform"))]
    ok(succ == [("payloads", "ps5-mvfg", "ps5-fgng")] and not bad
       and all(v.get("source_only") in (None, True) or isinstance(v.get("source_only"), str)
               for s in ("payloads", "homebrews") for v in ents[s].values()),
       "4.0.4 E2: a source_only that names an entry names the one that took its place - offered, for the same console, "
       "and no source-only entry itself", repr((succ, bad)))
    lx = both["ps5-linux-loader"]
    kv = (json.load(io.open(os.path.join(ROOT, "assets", "payloads", "known-versions.json"), encoding="utf-8"))
          .get("versions") or {})
    old = [r for r in kv.values() if r.get("from") == "soniciso1/ps5-linux-loader-standalone"]
    ok(lx.get("repo") == "soniciso1/ps5-linux" and lx.get("asset") == "ps5-linux-loader" and lx.get("file_as") == "ps5-linux-loader.elf"
       and lx.get("layer") == "jailbreak" and lx.get("autostart") is False and lx.get("fw_range") == "10.00-13.60"
       and lx.get("fw_since") == {"v2026.12.03-all8-13-pro": "8.00-13.60"} and len(old) == 3
       and all(r.get("file_as") == "ps5-linux-loader.elf" and r.get("fw_range") == "10.00-13.60" for r in old),
       "4.0.4 E2: the PS5 Linux loader is taken from soniciso1/ps5-linux, still the jailbreak layer and never started by "
       "itself - and its builds from the old home keep their one name and their range on their own records",
       repr((lx.get("repo"), [(r.get("file_as"), r.get("fw_range")) for r in old])))
    ce, op = both["omnipad-ce"], both["omnipad-ps5"]
    ok(ce.get("conflicts") == ["omnipad-ps5"] and ce.get("on_update") == op.get("on_update") == "manual"
       and ce.get("fw_since") == {"1.7.7": "7.00-14.42"} and op.get("fw_range") == ce.get("fw_range") == "7.00-13.60"
       and "omnipad-ce" in str(op.get("note_successor")) and P.item_stem(ce) != P.item_stem(op),
       "4.0.4 E2: OmniPad CE, which goes to 14.42, and OmniPad PS5 never run together, and neither is stopped by this app",
       repr((ce.get("conflicts"), ce.get("fw_since"))))
    ok(both["leonida-ee"].get("stable_only") is True and "test-3.3.0-1" in str(both["leonida-ee"].get("note_updates")),
       "4.0.4 E2: Leonida Enhanced Edition takes its releases, never its test builds")
    ok("archived" in str(both["vita3k"].get("note")) and "no successor" in str(both["vita3k"].get("note_archived")),
       "4.0.4 E2: Vita3K says its project is archived and that nobody follows it")
    # E1: every new folder app names its own title id, is a zip on the PS5 and a package on the PS4, and none takes app_root:
    # each keeps its user's files inside its folder or in a /data folder of its own, and an install merges into it
    hb = ents["homebrews"]
    bad = [k for k in _E404_APPS if hb.get(k, {}).get("title_id") != k or hb[k].get("app_root")
           or hb[k].get("ext") != (".zip" if hb[k].get("platform") == "PS5" else ".pkg") or not hb[k].get("catalog")
           or hb[k].get("section") not in ("emulators", "apps", "tools")]
    ok(not bad and all(k in hb for k in _E404_APPS),
       "4.0.4 E1: the new apps name their title id, take the archive or package their project publishes, and never an "
       "app_root", repr(bad))
    # ...a range only where the maker states one - and then the release it was read from and where
    ranged = sorted(k for k in _E404_PAY + _E404_APPS if both[k].get("fw_range") or both[k].get("fw_since"))
    bare = [k for k in ranged if not both[k].get("fw_upto") or "https://" not in str(both[k].get("note_fw"))]
    ok(ranged == ["PPSA99249", "PPSA99251", "PPSA99303", "omnipad-ce"] and not bare,
       "4.0.4 E1: a firmware range only where its maker states one, each with the release it was read against and the page "
       "it was read on", repr((ranged, bare)))
    # ...and every new payload is told by a marker of its own
    pays = ents["payloads"]
    ok(all(pays[k].get("marker") and pays[k].get("catalog") and pays[k].get("platform") == "PS5" and pays[k].get("section") == "tools"
           and pays[k].get("autostart") is False and not pays[k].get("layer") for k in _E404_PAY),
       "4.0.4 E1: the new payloads are tools for the PS5, offered, told by a marker, never started by themselves")
    # E3: WHAT WAS READ AND LEFT OUT SAYS WHY. curated.json is public: its _LEFT_OUT names what is left out and why,
    # Garlic SaveMgr among it, and the words it must never carry are pinned here - by _E3_MOVED, and by their digests
    # (_E3_UNSAID), because this file is public too. The table is read as its keys and strings, never as its JSON, where
    # an escape (\n) runs into the word after it.
    lo = " ".join(cur.get("_LEFT_OUT") or [])
    # (REWRITTEN 4.0.4: RecompStore and nexHEN are entries now - _c4_catalogue_404b holds the table to
    # naming neither)
    names = ("OrbisWeb", "OpenLeonidaMenu", "Stremio", "Patch Radar", "CheatRunner", "Home Screen Manager",
             "PSSwanStation", "PSGopher", "Garlic SaveMgr")
    raw = json.dumps(cur, ensure_ascii=False)

    def _e3_strings(x):
        if isinstance(x, dict):
            return [s for k_, v_ in x.items() for s in [k_] + _e3_strings(v_)]
        return [s for v_ in x for s in _e3_strings(v_)] if isinstance(x, list) else [x] if isinstance(x, str) else []
    txt = "\n".join(_e3_strings(cur))
    moved = [w for w in _E3_MOVED if re.search(w, txt)]
    unsaid = _e3_unsaid(txt)
    ok(all(n_ in lo for n_ in names) and not moved and "garlic-savemgr" not in cur.get("payloads", {})
       and "android-v2.0.2" in lo,
       "4.0.4 E3: what was read and left out is named with its reason, Garlic SaveMgr's too, in plain words - and in "
       "none of the words the table never carries", repr(([n_ for n_ in names if n_ not in lo], moved)))
    ok(not unsaid and "etahen" not in raw.lower(),
       "4.0.4 E3: what was read and left out is named with its reason - none of it by a name the public text never carries",
       repr(unsaid))
    # ...AND NO TRACKED FILE CARRIES THOSE NAMES: every tracked file goes to GitHub, and a check that kept them in its
    # own text would publish them. Every tracked text file is read for the same digests (_e3_tracked, once a run) -
    # this file and the table among them, or the reading itself is what failed. A perturbation's text is
    # ctx["tracked_more"], {file: text}, read as if it were tracked; ctx["tracked_unread"] names files it takes out of
    # what was read.
    hits = _e3_tracked()
    more = [(f_, w) for f_, s_ in sorted((ctx.get("tracked_more") or {}).items()) for w in _e3_unsaid(s_)]
    unread = sorted({"tools/test_payloads.py", "assets/payloads/curated.json"}
                    - (_E3_READ.get("read") or set()) | set(ctx.get("tracked_unread") or ()))
    if hits is None:
        print("  (4.0.4 E3: git could not list the tracked files here - only the table was read for those names)")
    ok(not (hits or []) + more and (hits is None or not unread),
       "4.0.4 E3: no tracked file carries a name the public text never carries, this one included",
       repr((((hits or []) + more)[:6], unread)))
    # E5: A HOME SEND NEVER USES IS NO HOME. Send from this device files a file as a game only by the file-type
    # classifier's own word (rom_home: a disc image, a sheet and its tracks) or, for a file of no known type, by the page's
    # SEND_ROMS types - an archive is opened, or unpacked on a PC, first. Mupen64Plus PS5's "z64 n64 v64" (a .z64 reads as a
    # part of a split archive, the other two as no known type) and FBNeo PS5's "zip 7z" named no type it files there.
    import filetypes as _FT
    ui = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    m_ = re.search(r"\nvar SEND_ROMS=\{(.*?)\n\};", ui, re.S)
    send = set(e for ex in re.findall(r'exts:"([^"]+)"', m_.group(1) if m_ else "") for e in ex.split())

    def files_a_game(ext):
        v = _FT.classify("x." + ext, 4096, lambda off, n_: b"\0" * max(0, min(n_, 4096 - off)))
        return v.get("action") == "rom_home" or (v.get("kind") == "unknown" and ext in send)
    homes, dead = 0, []
    for k, c in sorted(both.items()):
        for key, home in sorted((c.get("rom_homes") or {}).items()):
            if key.strip().lower() == "bios":
                continue
            homes += 1
            if not any(files_a_game(e) for e in key.lower().split()):
                dead.append("%s %r -> %s" % (k, key, home))
    ok(len(send) >= 20 and homes >= 10 and not dead and files_a_game("iso") and not files_a_game("zip")
       and not files_a_game("n64"),
       "4.0.4 E5: every home an emulator's rom_homes names is one Send from this device files a game in", repr(dead))
    # E6: what a user must know before installing PS5SX3 is in what its tooltip says, both ways
    sx3 = str(both["PPSA99303"].get("must") or "")
    ok(re.search(r"KB-RPCS3\b.*\beach overwrites the other", sx3) is not None and len(sx3) <= 90
       and "KB-RPCS3" in str(both["PPSA99303"].get("note_id")),
       "4.0.4 E6: PS5SX3 says before it is installed that it and KB-RPCS3 overwrite each other's files", repr(sx3))
    # ...AND WHAT IT NEEDS, which the must said before KB-RPCS3 took its place: the page's tooltip is the blurb
    # and the must - `needs` stands in only for an entry with no must (phbTipMust; tools/test_phb_sections.py holds every
    # tooltip to that) - so between them they carry its kstuff and its ShadowMountPlus floor as well as the firmware file
    tip = "%s %s" % (both["PPSA99303"].get("blurb") or "", sx3)
    ok(all(re.search(w, tip) for w in (r"\bkstuff\b", r"\bShadowMountPlus 1\.7beta5 or newer\b",
                                       r"\byour own PS3 firmware\b")),
       "4.0.4 E6: ...and its tooltip still says it needs kstuff, ShadowMountPlus 1.7beta5 or newer and your own PS3 firmware",
       repr(tip))


# 4.0.4, SIX MORE PROJECTS (2026-12-29): Mariachii and EglantinePS5 (Switch 2 emulators), ProsperoStore and RecompStore
# (app stores), nexHEN (a homebrew enabler, its PS4 build named but never offered) and PS5Upload's helper - each read
# out of its real releases with gh api GET.
_E404B_APPS = {"PPSA99021": ("mihawk-99/PS5_Mariachii", "PPSA99021", "emulators"),
               "PPSA98515": ("heydemoura/EglantinePS5", "EglantinePS5", "emulators"),
               "PPSA99000": ("darkxex/ProsperoStore", "PPSA99000", "apps"),
               "PPSA92000": ("elripalda/RecompStore", "PPSA92000", "apps")}
_E404B_PAY = {"nexhen": ("ItsJokerZz/nexHEN", "nexHEN-PS5", "PS5", "jailbreak", True),
              "nexhen-ps4": ("ItsJokerZz/nexHEN", "nexHEN-PS4", "PS4", "jailbreak", False),
              "ps5upload": ("phantomptr/ps5upload", "ps5upload", "PS5", "tools", True)}
# THE FILE EACH ENTRY TAKES OUT OF EVERY RELEASE THE FIXTURE HOLDS (its newest, and its whole `_lists` listing): one rule per
# entry, by the release's tag - and no file at all where the release has none of this entry's.
_E404B_WANT = {"PPSA99021": lambda t: "Mariachii-Alpha-1-Legacy-PPSA99021.zip" if t == "01.000.001" else "PPSA99021.zip",
               "PPSA98515": lambda t: "EglantinePS5-%s.zip" % t,
               "PPSA99000": lambda t: "PPSA99000.zip",
               "PPSA92000": lambda t: "PPSA92000.zip",
               "nexhen": lambda t: "nexHEN-PS5.elf",
               "nexhen-ps4": lambda t: "nexHEN-PS4.elf",
               "ps5upload": lambda t: "ps5upload-%s.elf" % t.lstrip("v")}
# WHAT A VERSION RULE IS ASKED (each read on 2026-12-29): an app's contentVersion beside its release's tag, out of every zip
# read; a payload's own line its ver_re reads, out of the file itself.
_E404B_PARAM = {"PPSA99021": [("01.000.001", "01.000.001"), ("01.000.002", "01.000.002"), ("01.000.003", "01.000.003"),
                              ("01.000.004", "01.000.004")],
                "PPSA98515": [("01.000.001", "v1.000.001"), ("01.000.002", "v1.000.002"), ("01.000.003", "v1.000.003"),
                              ("01.000.004", "v1.000.004")],
                "PPSA99000": [("01.000.000", "v1.000.000"), ("01.000.101", "v1.000.101"), ("01.000.102", "v1.000.102"),
                              ("01.000.123", "v1.000.123"), ("01.000.124", "v1.000.124")],
                "PPSA92000": [("04.030.000", "v4.0.3")]}
_E404B_LINES = {"nexhen": [('"platform":"PS5","version":"v1.50","build":"240"', "v1.50"),
                           ('"platform":"PS5","version":"v1.00","build":"902"', "v1.00"),
                           ('"platform":"PS4","version":"v1.50","build":"142"', None)],
                "nexhen-ps4": [('"platform":"PS4","version":"v1.50","build":"142"', "v1.50"),
                               ('"platform":"PS5","version":"v1.50","build":"240"', None)],
                "ps5upload": [("PS5UPLOAD_HELPER_VERSION=14.0.18;", "v14.0.18"),
                              ("PS5UPLOAD_HELPER_VERSION=13.1.48;", "v13.1.48")]}


def _c4_catalogue_404b(ctx, both, ents):
    cur, hb, pays = ctx["cur"], ents["homebrews"], ents["payloads"]
    # R1: each new entry is the project that was read, for the console it was read for, in the section it was filed in
    bad = [k for k, (repo, needle, sec) in _E404B_APPS.items()
           if (hb.get(k) or {}).get("repo") != repo or hb[k].get("asset") != needle or hb[k].get("section") != sec
           or hb[k].get("title_id") != k or hb[k].get("ext") != ".zip" or hb[k].get("platform") != "PS5"
           or hb[k].get("catalog") is not True or hb[k].get("app_root")]
    bad += [k for k, (repo, needle, plat, sec, offered) in _E404B_PAY.items()
            if (pays.get(k) or {}).get("repo") != repo or pays[k].get("asset") != needle or pays[k].get("platform") != plat
            or pays[k].get("section") != sec or bool(pays[k].get("catalog")) is not offered or pays[k].get("ext") != ".elf"
            or pays[k].get("file_as") != P.proc_stem(needle + ".elf") + ".elf" or not pays[k].get("marker")
            or pays[k].get("autostart") is not False]
    ok(not bad, "4.0.4 R1: the six projects are the entries read - their repo, file, console and section - each app "
       "naming its own title id in a zip with no app_root, each payload one name and a marker of its own", repr(bad))
    # R2: EVERY RELEASE THE FIXTURE HOLDS GIVES EACH ENTRY ITS OWN FILE, AND NOTHING ELSE: the entry's own fields through the
    # real pick_asset, over its project's newest release and its whole `_lists` listing
    rels = _fx4("releases.json")
    seen, off = 0, []
    for k, want in sorted(_E404B_WANT.items()):
        c = hb.get(k) or pays.get(k) or {}
        item = dict(c, kind="homebrew" if k in hb else "payload")
        repo = str(c.get("repo") or "")
        listed = [rels[repo]] if isinstance(rels.get(repo), dict) else []
        listed += [r for r in (rels.get("_lists") or {}).get(repo) or [] if r.get("tag") != (listed[0]["tag"] if listed else "")]
        for r in listed:
            seen += 1
            a = P.pick_asset(r, item)
            if (a or {}).get("name") != want(r["tag"]):
                off.append("%s %s: %r, not %r" % (k, r["tag"], (a or {}).get("name"), want(r["tag"])))
    ok(seen >= 21 and not off, "4.0.4 R2: every release the fixture holds gives each new entry its own file and "
       "nothing else", "; ".join(off[:4]) or seen)
    # R3: THE VERSION RULES. An app whose param.json follows its tag says so (param_is_tag), one whose number is its own does
    # not; a payload's ver_re reads its own release line - and never the other console's
    off = []
    for k, pairs in sorted(_E404B_PARAM.items()):
        same = all(P.version_cmp(cv, tag) == 0 for cv, tag in pairs)
        if bool(hb[k].get("param_is_tag")) is not same or (same and hb[k].get("param_is_tag") is not True):
            off.append("%s: param_is_tag %r, its numbers %s" % (k, hb[k].get("param_is_tag"), pairs))
    for k, lines in sorted(_E404B_LINES.items()):
        for line, tag in lines:
            m = re.search(str(pays[k].get("ver_re") or "(?!)"), line)
            got = m.group(1) if m else None
            if (tag is None and got is not None) or (tag is not None and (got is None or P.version_cmp(got, tag) != 0)):
                off.append("%s reads %r out of %r" % (k, got, line))
    ok(not off, "4.0.4 R3: param_is_tag where every release's param.json is its tag's numbers and nowhere else, "
       "and each payload's ver_re reads its own release line and no other console's", "; ".join(off[:4]))
    # R4: THE RIGHT RELEASE RULE. Mariachii and EglantinePS5 have published pre-releases only: a stable_only would offer
    # nothing. PS5Upload and ProsperoStore keep test builds in the list of their releases: stable_only.
    lists = rels.get("_lists") or {}
    pre_only = [k for k in ("PPSA99021", "PPSA98515")
                if lists.get(hb[k]["repo"]) and all(r.get("prerelease") for r in lists[hb[k]["repo"]])
                and rels[hb[k]["repo"]].get("prerelease") is True and not hb[k].get("stable_only")]
    ok(pre_only == ["PPSA99021", "PPSA98515"] and pays["ps5upload"].get("stable_only") is True
       and hb["PPSA99000"].get("stable_only") is True and not hb["PPSA92000"].get("stable_only")
       and not pays["nexhen"].get("stable_only"),
       "4.0.4 R4: no stable_only on the two projects with pre-releases only - it would offer nothing - and stable_only "
       "on the two that keep test builds beside their releases", repr(pre_only))
    # R5: A HOMEBREW ENABLER IS NEVER STARTED BY ITSELF, ASKS FIRST, STARTS ITS KSTUFF FIRST AND IS ONE OF A BOOT
    nx, n4 = pays["nexhen"], pays["nexhen-ps4"]
    q, q4 = str(nx.get("confirm_note") or ""), str(n4.get("confirm_note") or "")
    ok(nx.get("layer") == n4.get("layer") == "jailbreak" and nx.get("port") == n4.get("port") == 0
       and nx.get("requires") == ["kstuff-ng"] and sorted(nx.get("conflicts") or []) == ["hyperhen", "onionhen"]
       and nx.get("stays") == n4.get("stays") == "boot" and not nx.get("proc") and not n4.get("proc")
       and nx.get("fw_layer") is True and n4.get("fw_layer") is True
       and "ELF loader" in q and "updates itself" in q and "this app's own program on the PS4" in q4
       and P.item_stem(nx) == P.item_stem(n4) == "nexhen" and "nexhen" in P.NEVER_AUTO and "nexhen" in P.ONCE_PER_BOOT
       and not n4.get("catalog"),
       "4.0.4 R5: nexHEN is the jailbreak layer - never started by itself, asked about before its first press, its "
       "kstuff started first, one homebrew enabler of a boot - and its PS4 build, which ends the process this app runs in on "
       "a PS4, is named and never offered", repr((nx.get("requires"), nx.get("conflicts"), n4.get("catalog"))))
    # ...AND ITS QUESTION SAYS WHAT A PRESS CAN COST: on 14.xx v1.50 can crash the home screen and come back without
    # it (its maker, issue 196), and ONCE_PER_BOOT refuses another start until the console restarts - the question a press
    # shows is the confirm_note, never the must, so both are said there
    ok("14.xx" in q and "crash the home screen" in q and "second start needs a restart" in q,
       "4.0.4 R5: nexHEN's question says that v1.50 can crash the home screen on 14.xx and that a second start needs "
       "a restart", q)
    # R6: A RANGE ONLY WHERE THE MAKERS STATE ONE, with the release it was read against and the page it was read on
    new = list(_E404B_APPS) + list(_E404B_PAY)
    ranged = sorted(k for k in new if both[k].get("fw_range") or both[k].get("fw_since"))
    bare = [k for k in ranged if not both[k].get("fw_upto") or "https://" not in str(both[k].get("note_fw"))]
    ok(ranged == ["PPSA92000", "nexhen", "nexhen-ps4", "ps5upload"] and not bare
       and all("https://" in str(both[k].get("note_fw")) for k in new),
       "4.0.4 R6: a firmware range only where its makers state one, each with the release it was read against - "
       "and every new entry says where it looked", repr((ranged, bare)))
    # R7: WHAT IS ADDED NOW IS NO LONGER AMONG WHAT IS LEFT OUT - and the lines they left still say what they say
    lo = " ".join(cur.get("_LEFT_OUT") or [])
    ok("RecompStore" not in lo and "nexHEN" not in lo and "recompilation" not in lo.lower()
       and all(w in lo for w in ("Padrino", "switch-store", "MaxHEN", "AniketosHEN", "Mochi Builder", "the game's own files")),
       "4.0.4 R7: RecompStore and nexHEN, entries now, are no longer named among what is left out, and the lines they "
       "left keep their own names and reasons", repr([w for w in ("RecompStore", "nexHEN") if w in lo]))
    # ...AND THE TWO STORES READ AND NOT ADDED: Overdrive and BlackBox exist to fetch commercial
    # games, so they stand on the stores line beside Padrino and switch-store, under that line's own reason
    stores = next((" ".join(cur["_LEFT_OUT"][i:i + 3]) for i, x in enumerate(cur.get("_LEFT_OUT") or [])
                   if str(x).startswith("Stores, download managers and catalogues of games:")), "")
    ok(all(w in stores for w in ("Padrino", "switch-store", "Overdrive", "BlackBox", "exist to fetch")),
       "4.0.4 R7: the two stores read and not added - Overdrive and BlackBox - are on the stores line, "
       "with its reason", repr([w for w in ("Overdrive", "BlackBox", "exist to fetch") if w not in stores]))


# (label, the text in companion/payloads.py, what replaces it, the check that must go red, the part of the
# block it is in). A tuple of texts is one perturbation made of several edits.
_C4_E1 = "E1: every field the contract adds reaches a scanned row and an offer alike"
_C4_NOUP = "F6: an item with no upstream has none on any lane"
_C4_SCAN = "E5: the scan - ELF bytes are an ELF, a raw one is run only when a marker names it"
_C4_LDR = "E5: the loader is posted a raw .bin only when the scan recognised it"
_C4_DLV = "E5: a .bin is delivered as a .bin"
_C4_EXT = "E5: a PS4 extra with a place is written, left, or replaced by its own rule"
_C4_VFILE = "E7.9: a version file names the version and no bytes"
_C4_PMS = "D4.3: what Payload Manager says it runs names no bytes"
_C4_PM1 = "D4.1: Payload Manager is placed by a console's own apply, or not at all"
_C4_DEF = "D6: defer=1 goes to a console that can wait, and never for this PC's own transfer"
_C4_REF = "E5: a load the console refuses is false and carries the console's own answer"
_C4_NOW = "F4: started this boot and the game running now"
_C4_DIFF = "F6: this PC's file is not the console's"
_C4_OPEN = "C5: an archive on another drive that was opened is superseded by what came out of it"
_C4_PERTURBATIONS = (
    ("the curated fields lose `game`",
     "    \"section\", \"game\", \"conflicts\", \"overrides\", \"local_only\", \"file_as\",",
     "    \"section\", \"conflicts\", \"overrides\", \"local_only\", \"file_as\",", _C4_E1, _c4_fields),
    ("source_api left behind when half a source is dropped",
     "        it.pop(\"source_match\", None)\n        it.pop(\"source_api\", None)\n",
     "        it.pop(\"source_match\", None)\n",
     "E1: source_api goes with the source it describes", _c4_fields),
    ("a local-only row keeps a repo it was given", "        it[\"repo\"] = None\n        for k in (\"source_index\"",
     "        for k in (\"source_index\"", _C4_NOUP, _c4_fields),
    ("upstream_lanes asks GitHub about a local-only item",
     "    if repo and not (item or {}).get(\"local_only\"):\n        lanes.append(\"github\")",
     "    if repo:\n        lanes.append(\"github\")", _C4_NOUP, _c4_fields),
    ("the offer of a .bin is an archive again",
     "                  else \"bin\" if (kind == \"payload\" and str(c.get(\"ext\") or \"\").lower() == \".bin\")\n", "",
     "E5: an offered .bin payload is \"bin\", and lands in its own folder", _c4_fields),
    ("a game payload's download goes to Payloads", "    if kind == \"payload\" and isinstance(game, dict):\n",
     "    if False:\n", "F6: a game item's download lands with its game", _c4_fields),
    ("a local-only tile does not say which file", "        it[\"drop_file\"] = _drop_name(c)\n", "",
     "F6: an item with no upstream is still a tile that says which file to put where", _c4_fields),
    ("a .bin scanned on a PS5", "        elif (kind == \"payload\" and plat == \"PS4\" and low.endswith(\".bin\")",
     "        elif (kind == \"payload\" and low.endswith(\".bin\")","E5: a .bin under a PS5 folder is nothing", _c4_bin_scan),
    ("a raw .bin nothing names is runnable", "    return det, dver, dfrom, \"bin\", bool(det), sha256_cached(p)",
     "    return det, dver, dfrom, \"bin\", True, sha256_cached(p)",
     "E5: an unrecognised raw .bin is nobody's, not its folder's project either", _c4_bin_scan),
    ("a 9 MiB raw .bin is searched for markers",
     "    if os.path.getsize(p) >= RAW_BIN_MAX:\n        return None, \"\", \"\", \"bin\", False, \"\"\n", "",
     _C4_SCAN, _c4_bin_scan),
    ("an unrecognised raw .bin takes its folder's entry",
     "        if it.get(\"runnable\") is False or nobody:\n            table = {}\n", "",
     "E5: an unrecognised raw .bin is nobody's, not its folder's project either", _c4_bin_scan),
    ("the same version's .bin beats its .elf by sha",
     "        return (_other_type(it), -int(", "        return (-int(",
     "E5: of one build as .elf and .bin, the type its entry names is the item", _c4_bin_scan),
    ("a download keeps the release's own name", "    if _as and not extra:\n        newname = _as\n", "",
     "E5: a download lands under file_as, replaces the old copy and keeps the version the release's name says",
     _c4_bin_lanes),
    ("a .bin download takes an error page", "FILE_NOT_MAGIC = {\".bin\": (b\"<\", b\"{\")}", "FILE_NOT_MAGIC = {}",
     "E5: a .bin that begins like a page or a JSON document is refused", _c4_bin_lanes),
    ("an unknown raw .bin is posted to the loader",
     "    why = raw_bin_refusal(item, src, body)\n    if why:\n", "    why = \"\"\n    if why:\n", _C4_LDR, _c4_bin_lanes),
    ("a raw .bin is run on the scan's word alone",
     "len(body) >= RAW_BIN_MAX or mark not in body:", "len(body) >= RAW_BIN_MAX:", _C4_LDR, _c4_bin_lanes),
    ("a .bin delivered under an .elf name",
     "    if landing:\n        return _deploy_ps4_bin(", "    if False:\n        return _deploy_ps4_bin(", _C4_DLV, _c4_bin_lanes),
    ("a .bin's note without its release",
     "    noted = note_payload_on_console(bridge, stem, tag, sha=fsha, by=\"pc\", host=host, log=say)\n"
     "    if tag and _int((cst or {}).get(\"api\")) >= 2:",
     "    noted = note_payload_on_console(bridge, stem, \"\", sha=fsha, by=\"pc\", host=host, log=say)\n"
     "    if tag and _int((cst or {}).get(\"api\")) >= 2:", _C4_DLV, _c4_bin_lanes),
    ("a PS4 extra replaced whatever its entry says",
     "        if has and not ex.get(\"replace_on_update\"):\n            said.append(\"%s is already on the PS4",
     "        if False:\n            said.append(\"%s is already on the PS4", _C4_EXT, _c4_bin_lanes),
    ("a PS4 extra written again over the same bytes",
     "                same = bridge.fs_read(dest, timeout=60) == body\n            except Exception:\n"
     "                same = False\n            if same:\n                continue\n"
     "        if has and not ex.get(\"replace_on_update\"):",
     "                same = False\n            except Exception:\n"
     "                same = False\n            if same:\n                continue\n"
     "        if has and not ex.get(\"replace_on_update\"):", _C4_EXT, _c4_bin_lanes),
    ("a noted helper counts for an app that has none", "    if not needles:\n        return []\n    noted =",
     "    noted =", "E4: an app that declares no helper has none, whatever the folder's note says", _c4_bin_lanes),
    ("the query has no byte cap", "        if used > LIVE_STEMS_BYTES:\n            break\n", "",
     "E7.1: the ?stems= query, case e71-byte-cap-800", _c4_releases),
    ("the query still stops at sixteen", "    for s in (out + helpers)[:LIVE_STEMS_MAX]:",
     "    for s in (out + helpers)[:16]:", "E7.1: the ?stems= query, case e71-count-cap-48", _c4_releases),
    ("a stem that does not fit is skipped, not the end", "        if used > LIVE_STEMS_BYTES:\n            break\n",
     "        if used > LIVE_STEMS_BYTES:\n            used -= len(s.encode(\"utf-8\", \"replace\")) + 1\n"
     "            continue\n", "E7.1: the ?stems= query, case e71-prefix-never-best-fit", _c4_releases),
    ("orbis and prospero name no console", "{\"ps4\": (\"ps4\", \"orbis\"), \"ps5\": (\"ps5\", \"prospero\")}",
     "{\"ps4\": (\"ps4\",), \"ps5\": (\"ps5\",)}", "E7.4: the file of a release, pick pps-never-orbis-for-ps5", _c4_releases),
    ("\"prospero\" matched inside a longer word", "re.search(re.escape(w) + r\"(?![a-z0-9])\", low) is not None",
     "re.search(re.escape(w), low) is not None", "E7.4: a console's name counts only as a word of its own", _c4_releases),
    ("stable_only ignored", "            if (item or {}).get(\"stable_only\"):\n                rel = _stable_of(rel, repo, token)\n",
     "", "E1: stable_only, release pick pswloader-stable-only", _c4_releases),
    ("with no full release the newest test build is taken",
     "        if held is None:\n            return {\"at\": rel.get(\"at\"), \"repo\"",
     "        if held is None:\n            return out\n            return {\"at\": rel.get(\"at\"), \"repo\"",
     "E1: a project with test builds only has nothing for a stable_only item", _c4_releases),
    ("ten test builds in front and the latest full release is not asked for",
     "        held = _gh_full_release(repo, timeout, token) if repo else None\n", "        held = None\n",
     "E1: stable_only, release pick pswloader-ten-betas-newer", _c4_releases),
    ("a failed second question is asked again by every row",
     "    if c and at and tried >= float(at) and time.time() - tried < RETRY_S:\n        return c\n", "",
     "E1: a latest full release that could not be read is a failure with its own reason", _c4_releases),
    ("the stable answer is not kept under its key", "            _rel_cache[key] = out\n        _cache_save()\n    return out\n\n\ndef walk_back",
     "            pass\n        _cache_save()\n    return out\n\n\ndef walk_back",
     "E1: the release reader's key stable:<owner>/<name> is answered by a full release", _c4_releases),
    ("the page lane's stable release keeps the pre-release's files",
     "    out.update(tag=held[\"tag\"], assets=list(held.get(\"assets\") or []), prerelease=False,",
     "    out.update(tag=held[\"tag\"], prerelease=False,",
     "E1: off GitHub's own page the full release's files are fetched once", _c4_releases),
    ("pkg-zone read as a page", "    pz = is_pkg_zone(item, idx)\n", "    pz = False\n",
     "E7.5: pkg-zone's catalogue, case item-ps5", _c4_releases),
    ("pkg-zone's entry matched by the start of its id", "and _s(r.get(\"titleId\")).lower() == ident]",
     "and _s(r.get(\"titleId\")).lower()[:6] == ident[:6]]",
     "E7.5: pkg-zone's catalogue, case xplorer-no-ps5", _c4_releases),
    ("only the first of two entries with one id is asked", "    for ent in ents:\n        ver, size = _pkg_zone_build(",
     "    for ent in ents[:1]:\n        ver, size = _pkg_zone_build(",
     "E7.5: pkg-zone's catalogue, case edge-twice-ps5", _c4_releases),
    ("the highest release beats the active one", "        best = next((r for r in mine if r[2]), None)\n",
     "        best = None\n", "E7.5: pkg-zone's catalogue, case edge-active", _c4_releases),
    ("the first row's size, active or not", "        hit = next((r for r in same if r[2]), same[0] if same else None)\n",
     "        hit = same[0] if same else None\n", "E7.5: pkg-zone's catalogue, case edge-rows", _c4_releases),
    ("the catalogue is downloaded once per entry", "            _pz_memo[idx] = (time.time(), body, last)\n",
     "            pass\n", "E7.5: three entries cost one read of the catalogue", _c4_releases),
    ("the installer in the slot proves a program that updated itself",
     "        if con.get(\"version_from\") == \"version-file\":\n            out.update(", "        if False:\n            out.update(",
     _C4_VFILE, _c4_facts),
    ("the version file does not beat the slot", "    if _vf and not ours and not placed and not own_pm:\n",
     "    if _vf and not con[\"version\"] and not ours and not placed and not own_pm:\n", _C4_VFILE, _c4_facts),
    ("the dead slot's bytes prove Payload Manager",
     "        if plat == \"PS5\" and item_stem(it) == \"pldmgr\" and isinstance(cst.get(\"pm_self\"), dict):\n",
     "        if False:\n", _C4_PMS, _c4_facts),
    ("an unknown running version falls back to the slot",
     "              and isinstance(cst.get(\"pm_self\"), dict))\n    pms =",
     "              and isinstance(cst.get(\"pm_self\"), dict) and any(cst[\"pm_self\"].values()))\n    pms =",
     _C4_PMS, _c4_facts),
    ("a data pack's version is not read off the console", "        if it.get(\"pack_dir\"):\n            _facts_pack(con, it, cst)\n",
     "", "E7.12: a data pack in place is the version its own folder says", _c4_facts),
    ("any version file is the pack's", "              if k and vf.get(k)), \"\")\n    if v:",
     "              if k and vf.get(k)), \"\") or next(iter(vf.values()), \"\")\n    if v:",
     "E7.12: a data pack in place is the version its own folder says", _c4_facts),
    ("caps default to yes", "    return _int(((cst or {}).get(\"caps\") or {}).get(name)) == 1\n",
     "    return _int(((cst or {}).get(\"caps\") or {}).get(name, 1)) == 1\n",
     "D4.3: a console that does not say what it can do can do none of it", _c4_facts),
    ("Payload Manager written into its slot by a console that cannot place it",
     "    if own_pm and not console_cap(cst, \"pldmgr_self\"):\n", "    if False:\n", _C4_PM1, _c4_deliver),
    ("Payload Manager loaded like any payload",
     "    if is_pldmgr(item):\n        return False, PLDMGR_NOT_RUN              #",
     "    if False:\n        return False, PLDMGR_NOT_RUN              #",
     "D4.5: Payload Manager is never asked to load itself", _c4_deliver),
    ("a name already taken reads \"The console did not take it.\"",
     "            if err in (\"pldmgr-not-newer\", \"pldmgr-name-taken\", \"pldmgr-no-marker\"):\n",
     "            if False:\n", _C4_PM1, _c4_deliver),
    ("a repository copy read as one of the slots this app writes",
     "            if key == \"pm_repo\" or (key == \"pm\" and _s(e.get(\"kind\")) == \"repo\"):\n", "            if key == \"pm_repo\":\n",
     "E7.3: a delivery is named after the slot this app writes", _c4_deliver),
    ("a repository copy nobody names is left without a name",
     "    for key in (\"pm\", \"gh\", \"pm_repo\"):\n        for stem, rows in", "    for key in (\"pm\", \"gh\"):\n        for stem, rows in",
     "E7.3: a repository copy with no version is named for the console", _c4_deliver),
    ("defer sent while this PC is what keeps the console busy",
     ("        kw = {\"defer\": 1} if (defer and restart and not pc_busy and plat",
      "    if defer and restart and not pc_busy:\n"),
     ("        kw = {\"defer\": 1} if (defer and restart and plat", "    if defer and restart:\n"), _C4_DEF, _c4_deliver),
    ("defer sent to a console that never heard of it",
     "                              and console_cap(cst, \"defer\")) else {}", "                              ) else {}",
     _C4_DEF, _c4_deliver),
    ("a refusal's body is thrown away", "    return LoadRefusal(j, code)\n", "    return LoadRefusal()\n", _C4_REF, _c4_deliver),
    ("a refusal is true", "    def __bool__(self):\n        return False\n", "    def __bool__(self):\n        return True\n",
     _C4_REF, _c4_deliver),
    ("run-once asked by a GET", "\"/api/payloads/run-once?\" + q, post=True, timeout=timeout)",
     "\"/api/payloads/run-once?\" + q, timeout=timeout)", "D6, E7.12: run-once and a pack are marked POSTs", _c4_deliver),
    ("a data pack is unpacked like any archive", "    if plan[\"kind\"] == \"pack\":\n        # A DATA PACK GOES",
     "    if False:\n        # A DATA PACK GOES", "E7.12: a data pack stays the archive it is", _c4_packs),
    ("a pack's version is not read",
     "            if v:\n                it[\"version\"], it[\"version_from\"] = v, \"file\"\n    if rid:",
     "            if False:\n                it[\"version\"], it[\"version_from\"] = v, \"file\"\n    if rid:",
     "E7.12: a data pack names its own version", _c4_packs),
    ("a pack may go into Payload Manager's own folder",
     "    if isinstance(m, dict) and any(pack_dest_ours(d) for d in m.values()):\n", "    if False:\n",
     "E7.12: a pack that would replace a folder this app or Payload Manager owns is refused", _c4_packs),
    ("the folders an emulator keeps its games in are not protected",
     "            for d in (c.get(\"data_dirs\"), c.get(\"rom_homes\")):\n", "            for d in (c.get(\"data_dirs\"),):\n",
     "E7.12: what no pack may replace is one list", _c4_packs),
    ("the jailbreak layer asked before what it emulates",
     "    if it.get(\"emulates\"):\n        return \"emulators\"\n    if str(it.get(\"layer\") or \"\") == \"jailbreak\":\n"
     "        return \"jailbreak\"\n",
     "    if str(it.get(\"layer\") or \"\") == \"jailbreak\":\n        return \"jailbreak\"\n"
     "    if it.get(\"emulates\"):\n        return \"emulators\"\n",
     "F1: the section rule, emulates-before-layer", _c4_sections),
    ("a Game Mods path is no game",
     "    if isinstance(it.get(\"game\"), dict) or path.lower().startswith(GAME_MODS.lower() + \"/\"):\n        return \"games\"",
     "    if isinstance(it.get(\"game\"), dict):\n        return \"games\"", "F1: the section rule, game-mods-path", _c4_sections),
    ("an unknown section word is taken", "    if s in SECTIONS:\n        return s\n", "    if s:\n        return s\n",
     "F1: the section rule, unknown-section-ignored", _c4_sections),
    ("the name key lowercases first",
     "    t = \"\".join(NAME_FOLD.get(c, c) for c in str(s if s is not None else \"\")).lower()\n",
     "    t = \"\".join(NAME_FOLD.get(c, c) for c in str(s if s is not None else \"\").lower())\n",
     "F2: the name key of U+0130", _c4_sections),
    ("no leading strip", "    for i, c in enumerate(t):\n        if \"a\" <= c <= \"z\" or \"0\" <= c <= \"9\":\n            return t[i:]\n    return \"\"\n",
     "    return t\n", "F2: the sort, decorated-and-digit-led", _c4_sections),
    ("empty keys sort first", "    return (not k, _code_units(k), _code_units(s))", "    return (_code_units(k), _code_units(s))",
     "F2: the sort, empty-keys-last", _c4_sections),
    ("a tie is broken by code points", "    return str(s if s is not None else \"\").encode(\"utf-16-be\", \"surrogatepass\")",
     "    return str(s if s is not None else \"\")", "F2: a tie is broken by UTF-16 code units, as the page breaks it",
     _c4_sections),
    ("a letter missing from the fold", "(\"oe\", \"Œœ\"), ", "", "F2: the fold is exactly the table's", _c4_sections),
    ("\"started this boot\" from any boot",
     "        con[\"ran_boot\"] = bool(ran) and same_boot(ran.get(\"boot\"), boot, ran.get(\"up\"), cst.get(\"up\"))\n",
     "        con[\"ran_boot\"] = bool(ran)\n", _C4_NOW, _c4_facts),
    ("any running game is the item's", "        con[\"game_now\"] = now if now and now in ids else \"\"\n",
     "        con[\"game_now\"] = now\n", _C4_NOW, _c4_facts),
    ("an empty list of apps says \"not installed\"", "    if listed is None and not apps:\n        return\n",
     "    if listed is None and apps is None:\n        return\n",
     "E7.10: a console that listed no apps does not say an installer's app is missing", _c4_facts),
    ("Payload Manager never counts as started this boot",
     "        con[\"ran_boot\"] = bool(ran) and same_boot(ran.get(\"boot\"), cst.get(\"boot\"),",
     "        con[\"ran_boot\"] = False and same_boot(ran.get(\"boot\"), cst.get(\"boot\"),",
     "F4: Payload Manager started this boot is read off the console's record", _c4_facts),
    ("local_differs ignores the version rule", "    if version_cmp(a, b) == -1:\n        return None\n    return {\"a\": a, \"b\": b}",
     "    return {\"a\": a, \"b\": b}", _C4_DIFF, _c4_facts),
    ("local_differs by version, not bytes", "    if not mine or not theirs or mine == theirs:\n        return None\n    a, b =",
     "    if not mine or pc.get(\"version\") == ref.get(\"v\"):\n        return None\n    a, b =", _C4_DIFF, _c4_facts),
    ("folder_sig takes the item folder's own time", "                parts.append(\"GM/%s/%s/%s/\" % (plat, g, n))\n",
     "                parts.append(\"GM/%s/%s/%s/|%d\" % (plat, g, n, int(os.stat(p).st_mtime)))\n",
     "F6: the folder's fingerprint is the files' - an item folder's own time is not in it", _c4_folders),
    ("an archive opened from another drive stays listed",
     "    mark_opened(held)                                # first", "    [i.pop(\"_from_archive\", \"\") for i in held]      # first",
     _C4_OPEN, _c4_folders),
    ("an opened archive still stands for the newer one",
     "if not it.get(\"offer\") and it.get(\"path\") and not it.get(\"superseded_by\")]\n",
     "if not it.get(\"offer\") and it.get(\"path\")]\n", _C4_OPEN, _c4_folders),
    ("a newer archive of the same program is hidden too",
     "            by.setdefault((str(it.get(\"platform\") or \"\").upper(), sha), it.get(\"id\"))\n",
     "            by.setdefault((str(it.get(\"platform\") or \"\").upper(), sha), it.get(\"id\"))\n"
     "            for _z in items:\n"
     "                if _z.get(\"shape\") == \"zip\" and _z.get(\"group\") == it.get(\"group\"):\n"
     "                    by.setdefault((str(it.get(\"platform\") or \"\").upper(), _z.get(\"sha256\")), it.get(\"id\"))\n",
     _C4_OPEN, _c4_folders),
    ("no note says which archive a folder came out of", "        note_unpacked(gdir, made, src)\n", "        pass\n",
     _C4_OPEN, _c4_folders),
    ("the mounters' pair read one way only", "        if (names(it) & ids(o)) or (names(o) & ids(it)):\n",
     "        if names(it) & ids(o):\n", "E7.7: the running half of a pair that must never run together", _c4_pairs),
    ("Kraken Mount's port is connected to and closed",
     "        if http_alive(ip, p) if p in HTTP_PROBE_PORTS else port_open(ip, p, timeout):\n",
     "        if port_open(ip, p, timeout):\n", "E7.7: Kraken Mount's port is asked one question and read", _c4_pairs),
    ("a conflict is looked for among what is listed alone", "            if works(o, console_facts(o, cst, apps or [])) or (",
     "            if console_facts(o, cst, apps or []).get(\"running\") is True or (",
     "E7.7: ...by the same answer its tile is green by", _c4_pairs),
    ("a udp row's port is dialled", "    return 0 if str(it.get(\"probe\") or \"\").strip().lower() == \"udp\" else _int(it.get(\"port\"))",
     "    return _int(it.get(\"port\"))", "this PC connects to no port whose row says udp", _c4_pairs),
    ('Payload Manager loaded like any other',
     '    if is_pldmgr(it):\n        return {"action": "no", "why": "self-update"}\n    if loaded:',
     '    if loaded:',
     'run again: case payload-manager', _c4_press),
    ('a kstuff that is loaded is loaded again',
     '    if loaded:\n        return {"action": "no", "why": "once-per-boot"}\n',
     '',
     'run again: case kstuff-loaded', _c4_press),
    ('a kstuff that runs is judged like any payload',
     '    if names & set(ONCE_PER_BOOT):\n        return {"action": "no", "why": "once-per-boot"}\n    guarded',
     '    guarded',
     'run again: case kstuff-runs', _c4_press),
    ('a PS4 payload is restarted',
     '    if plat == "PS4":\n        return {"action": "no", "why": "ps4-cannot-stop"}\n    if names',
     '    if names',
     'run again: case ps4-debugger-by-its-start', _c4_press),
    ("one that takes its own copy's place is restarted",
     '    if names & set(SELF_REPLACING):\n        return {"action": "wait", "why": "game-running"} if guarded else {"action": "load", "why": ""}\n',
     '',
     'run again: case omnipad-runs', _c4_press),
    ('...and loaded under a game that stands on it',
     '        return {"action": "wait", "why": "game-running"} if guarded else {"action": "load", "why": ""}\n',
     '        return {"action": "load", "why": ""}\n',
     'run again: case kraken-runs-game', _c4_press),
    ("the catalogue's own game guard is not asked there",
     'bool(game) and bool(it.get("game_guard") or (names & set(GAME_GUARD)))',
     'bool(game) and bool(names & set(GAME_GUARD))',
     'run again: case pps-runs-game', _c4_press),
    ('a debugger that holds its port is restarted',
     '    if "ps5debug-ng" in names:\n        return {"action": "no", "why": "once-per-boot"}\n',
     '',
     'run again: case ps5debug-runs', _c4_press),
    ('a mod this app cannot stop is restarted',
     '    if isinstance(it.get("game"), dict) and (on_update_of(it) == "manual" or it.get("curated") is False):\n',
     '    if False:\n',
     'run again: case leonida-runs', _c4_press),
    ('a mod that has a process of its own name is taken for one that has none',
     '(on_update_of(it) == "manual" or it.get("curated") is False):\n',
     'not it.get("proc"):\n',
     'run again: case vi-patch-runs', _c4_press),
    ("one that goes on when its game is closed takes a new copy with the game's next start",
     '    return "resident" if isinstance(g, dict) and g.get("resident") is True else "game-item"\n',
     '    return "game-item"\n',
     'run again: case lpz-runs', _c4_press),
    ('a mod that works in the running game is loaded beside itself',
     '    if not (runs or stays_on(it, con)):\n        return {"action": "load", "why": ""}\n    if plat',
     '    if not runs:\n        return {"action": "load", "why": ""}\n    if plat',
     'run again: case patch-worked-in-this-game', _c4_press),     # (REWRITTEN 4.0.3: a row of its own, see the case)
    ('a press that a game holds back is refused',
     '    if x["why"] in ("game-running", "transfer-running"):\n        return {"action": "wait", "why": x["why"]}\n',
     '',
     'run again: case shadowmount-runs-game', _c4_press),
    ('what a game item needs is not read',
     '    for v in (it.get("requires"), g.get("requires")):\n',
     '    for v in (it.get("requires"),):\n',
     'what an item needs running is read from its entry and its game block', _c4_press),
    ("only the copy a payload starts from is held against this PC's",
     '    return _with_names(it, [r for r in (prim, con.get("pb")) if r])\n',
     '    return _with_names(it, [r for r in (prim,) if r])\n',
     "newest copy: only this app's folder is newer", _c4_press),
    ('a copy the console cannot name has no version',
     '    if any(r.get("sha") and not r.get("v") for r in out):\n',
     '    if False:\n',
     'newest copy: a newer copy only this PC can name', _c4_press),
    ("...or any project's",
     '            if rec.get("version") and _s(rec.get("from")).strip().lower() in ("", repo):\n',
     '            if rec.get("version"):\n',
     "newest copy: another project's number is none of this one's", _c4_press),
    ('the very same bytes are called newer by their name',
     '            if (sha and _sha_of(r.get("sha")) == sha) or not v or _DAY_NAME_RE.match(v.strip()):\n',
     '            if not v or _DAY_NAME_RE.match(v.strip()):\n',
     'newest copy: the same bytes, whatever each side calls them', _c4_press),
    ('a day is ranked as a version',
     ' or not v or _DAY_NAME_RE.match(v.strip()):\n',
     ' or not v:\n',
     'newest copy: a day is no version', _c4_press),
    ("a number only a file's name gives keeps nothing back",
     '    mine = str(tag or pc.get("version") or "")\n    if not mine or it.get("own_numbers")',
     '    mine = str(tag or (pc.get("version") if version_comparable(it, pc, "pc") else "") or "")\n    if not mine or it.get("own_numbers")',
     "newest copy: this PC's number is only its file's name: kept back by it", _c4_press),
    ('...and sends it',
     '    return (version_comparable(it, pc, "pc") and len(other) == len(rows)\n',
     '    return (len(other) == len(rows)\n',
     'newest copy: ...and never sent by it', _c4_press),
    ("a delivery is ranked by this PC's file, not by its release",
     '    mine = str(tag or pc.get("version") or "")\n    if not mine or it.get("own_numbers")',
     '    mine = str(pc.get("version") or "")\n    if not mine or it.get("own_numbers")',
     'newest copy: an app is never put over a newer one', _c4_press),
    ('the copy that runs is not asked',
     '        for r in copies_there(it, con, cst) + [{"v": run, "sha": run_sha}]:\n',
     '        for r in copies_there(it, con, cst):\n',
     'newest copy: what runs is newer than every file', _c4_press),
    ('...or only where the slot has other bytes',
     '        for r in copies_there(it, con, cst) + [{"v": run, "sha": run_sha}]:\n',
     '        for r in copies_there(it, con, cst) + [{"v": run, "sha": (con.get("pm") or {}).get("sha")}]:\n',
     'newest copy: a newer one runs over these bytes in the slot', _c4_press),
    ('...or only where the console can name it',
     '    if frm == "running-unnamed":\n',
     '    if False:\n',
     'newest copy: ...that only this PC can name', _c4_press),
    ('what a program says of itself is not asked',
     'if frm in ("running", "version-file", "pm-self") else ("", "")',
     'if frm in ("running", "pm-self") else ("", "")',
     'newest copy: it has updated itself since', _c4_press),
    ("the note's number keeps nothing back",
     '        if cv and not run and (it.get("ours") or not same_copy(con, pc)) and version_cmp(cv, best or mine) == 1:\n',
     '        if False:\n',
     "newest copy: a console that names no bytes is sent this PC's, never over one its note says is newer", _c4_press),
    ("the copy in Payload Manager's repository is none",
     '    return _stored_copies(it, con, cst) + ([con["pm_repo"]] if con.get("pm_repo") else [])\n',
     '    return _stored_copies(it, con, cst)\n',
     "newest copy: Payload Manager's repository holds the newer one", _c4_press),
    ("Payload Manager's dead slot counts, and what waits for its next start does not",
     '    if is_pldmgr(it) and isinstance((cst or {}).get("pm_self"), dict):\n',
     '    if False:\n',
     "newest copy: Payload Manager's is the one that runs, and the one that waits", _c4_press),
    ('a copy nobody can rank is older than what is at work',
     '        version_cmp(v, r.get("v")) == 1 for r in rows) else ""\n',
     '        version_cmp(v, r.get("v")) in (1, None) for r in rows) else ""\n',
     'newest copy: a start would put the console back only where each copy of it is proven older', _c4_press),
    ("...or one that is the same",
     '        version_cmp(v, r.get("v")) == 1 for r in rows) else ""\n',
     '        version_cmp(v, r.get("v")) != -1 for r in rows) else ""\n',
     'newest copy: a start would put the console back only where each copy of it is proven older', _c4_press),
    ("the repository's copy starts before one that is as new",
     'if not rp or not all(version_cmp(rp.get("v"), r.get("v")) == 1 for r in _stored_copies(it, con, cst)):\n',
     'if not rp or not all(version_cmp(rp.get("v"), r.get("v")) != -1 for r in _stored_copies(it, con, cst)):\n',
     "newest copy: Payload Manager's repository copy is started where it is the newest", _c4_press),
    ('...from any path',
     '    if not re.match(r"repo/[^/]+\\Z", slot) or ".." in slot or not rp.get("f") or "/" in rp["f"]:\n',
     '    if not slot:\n',
     "newest copy: Payload Manager's repository copy is started where it is the newest", _c4_press),
    ('a homebrew enabler that was loaded is no conflict once its process is gone',
     ' or (cst.get("answered", True) is not False and loaded_once(o, cst)):\n',
     ':\n',
     'E7.7: ...and of two homebrew enablers the one that was loaded in this boot', _c4_pairs),
    ("the console's own copy counts as the newer one by being another",
     'if len(rows) == 2 and version_cmp(rows[1].get("v"), rows[0].get("v")) == 1 else ""',
     'if len(rows) == 2 and version_cmp(rows[1].get("v"), rows[0].get("v")) != 0 else ""',
     "newest copy: the console's own newer one, by the names either side has", _c4_press),
    ('own numbers are ranked',
     '    if not mine or it.get("own_numbers") or _DAY_NAME_RE',
     '    if not mine or _DAY_NAME_RE',
     'newest copy: numbers of its own rank nothing', _c4_press),
    ('the slot alone decides whether a Run sends',
     '    if not pc.get("held") or newer_there(it, con, cst, pc):\n        return False\n',
     '    if not pc.get("held"):\n        return False\n',
     "newest copy: a console that names no bytes is sent this PC's, never over one its note says is newer", _c4_press),
    ('a file nobody publishes is ranked like any other',
     '    if it.get("local_only") or (it.get("curated") is False and not it.get("repo") and not source_key(it)):\n        return True\n',
     '',
     'newest copy: a file nobody publishes and that differs goes', _c4_press),
    ('...and sent though the console has it',
     '    if not other:\n        return False\n    if it.get("local_only")',
     '    if it.get("local_only")',
     'newest copy: ...the same bytes do not', _c4_press),
    ("another project's copy counts where none is marked",
     '            if row and _s(row.get("from")).strip().lower() in ("", mine) and not (\n',
     '            if row and not (\n',
     'newest copy: what a delivery would write over counts where the console marks no first copy', _c4_press),
    ('...and where none is marked, none counts',
     '        if not prim and cst:\n            ps4 = str(',
     '        if False:\n            ps4 = str(',
     'newest copy: what a delivery would write over counts where the console marks no first copy', _c4_press),
    ("a folder app's copies elsewhere are not asked",
     '    return newer_copy(it, cst, mine) if it.get("app_root") and',
     '    return newer_copy(it, cst, mine) if False and',
     'newest copy: an app is never put over a newer one', _c4_press),
    ("the record of OnionHEN's start counts for the whole boot",
     '    if it.get("proc") and run_stem(it) in ((cst or {}).get("live_asked") or ()):\n',
     '    if False:\n',
     'once per boot: one whose process is known', _c4_press),
    ('...a list nobody asked for it is proof',
     '    if it.get("proc") and run_stem(it) in ((cst or {}).get("live_asked") or ()):\n',
     '    if it.get("proc"):\n',
     'once per boot: one whose process is known', _c4_press),
    ('...and a start of a moment ago counts for nothing',
     '        return _int(rec.get("up")) > 0 and 0 <= since <= START_S\n',
     '        return False\n',
     'once per boot: one whose process is known', _c4_press),
    ('the console is asked for a start without the mark',
     '    kw = {"post": True} if marked else {}\n',
     '    kw = {}\n',
     "a start of a copy that may lie in Payload Manager's folder alone is a marked POST", _c4_press),
    ('again=1 goes to a console that never heard of it',
     '"&again=1" if again and marked else ""',
     '"&again=1" if again else ""',
     "a start of a copy that may lie in Payload Manager's folder alone is a marked POST", _c4_press),
    ('a release with no file for the item is one',
     '                 and pick_asset(r, it)), None)\n',
     '                 ), None)\n',
     'a press decides by the release this PC has read already', _c4_press),
    ('a test build read for an item that takes full releases',
     '    base = (STABLE_KEY if it.get("stable_only") else "") + repo if repo else ""\n',
     '    base = repo\n',
     'a press decides by the release this PC has read already', _c4_press),
)

# ...and of what is shipped: each breaks one fact of _c4_shipped() in memory.
_C4_VI = lambda ctx: ctx["cur"]["payloads"]["vi-patch"]                                            # noqa: E731
_C4_PL = lambda ctx: ctx["cur"]["payloads"]                                                        # noqa: E731
_C4_HB = lambda ctx: ctx["cur"]["homebrews"]                                                       # noqa: E731
_C4_SO = "E1: stable_only is on the projects that publish test builds beside their releases"
_C4_FR = "F4: two items that change one game's frames ask before they run together"
_C4_CAT_PERTURBATIONS = (
    ("(catalogue) SwitchLauncher filed under apps",
     lambda c: c["cur"]["homebrews"]["switchlauncher"].update(section="apps"),
     "F1: every curated entry carries the section the table gives it"),
    ("(catalogue) a game's payload filed under tools", lambda c: _C4_VI(c).update(section="tools"),
     "F4: a `game` block and the games section are the same entries"),
    ("(catalogue) a `when` the page has no word for", lambda c: _C4_VI(c)["game"].update(when="later"),
     "F4: vi-patch says when to send it, what it does and for which game"),
    ("(catalogue) a mod carries its game's title_id", lambda c: _C4_VI(c).update(title_id="PPSA38500"),
     "F4: vi-patch carries no title_id of its own"),
    ("(catalogue) a game payload starts by itself", lambda c: _C4_VI(c).update(autostart=True),
     "F4: vi-patch never starts by itself"),
    ("(catalogue) a conflict with an entry there is none of", lambda c: _C4_VI(c)["game"].update(conflicts=["nobody"]),
     "F4: what an entry requires or conflicts with is an entry"),
    ("(catalogue) a game payload embedded in the PS5 build",
     lambda c: c.update(h5=c["h5"] + ' .incbin "payloads/vi-patch.elf"'),
     "F4: no game item is embedded in a console build but the one its entry says this app brings"),
    ("(catalogue) Leonida Menu given a project",
     lambda c: c["cur"]["payloads"]["leonidaloader"].update(repo="x/leonida"),
     "F6: the one item with no upstream names none, comes with the app, and says whose it is"),
    ("(catalogue) a pkg-zone package's length taken for proof",
     lambda c: c["cur"]["homebrews"]["LAPY20009"].pop("same_size"),
     "E7.5: an entry read out of pkg-zone's catalogue never takes a length for proof"),
    ("(catalogue) ps5debug-NG's command port asked", lambda c: c["cur"]["payloads"]["ps5debug-ng"].update(port=744),
     "F7: ps5debug-ng is never started as a side effect"),
    ("(catalogue) ps5debug-NG's beacon asked by a connect", lambda c: c["cur"]["payloads"]["ps5debug-ng"].pop("probe"),
     "F7: ps5debug-ng is never started as a side effect"),
    ("(catalogue) ps5debug-NG asks before it runs again", lambda c: c["cur"]["payloads"]["ps5debug-ng"].update(confirm_note="It opens the console."),
     "F7: the entries whose first press asks are the ones whose start costs something"),
    ("(catalogue) LPZ Framegen ends with its game", lambda c: c["cur"]["payloads"]["lpz-framegen"]["game"].pop("resident"),
     "which game items go on when their game is closed"),
    ("(catalogue) a start of Leonida Menu counts until the next boot", lambda c: c["cur"]["payloads"]["leonidaloader"].update(stays="boot"),
     "a start counts for a homebrew enabler and a debugger that leave no process"),
    ("(catalogue) the FPS unlocker's start counts for the whole boot",
     lambda c: c["cur"]["payloads"]["gtavi-unlockfps"].update(stays="boot"),
     "a start counts for a homebrew enabler and a debugger that leave no process"),
    ("(catalogue) OnionHEN looked for under its file's name", lambda c: c["cur"]["payloads"]["onionhen"].pop("proc"),
     "the four that run under another name than their file's say which"),
    ("(catalogue) a process name Payload Manager cuts short",
     lambda c: c["cur"]["payloads"]["ps5-mvfg"].update(proc="auto-ps5-mvfg-120fps"),
     "the four that run under another name than their file's say which"),
    ("(catalogue) Leonida Menu no longer says what it needs",
     lambda c: c["cur"]["payloads"]["leonidaloader"]["game"].pop("requires"),
     "F7: ...and what needs one says so"),
    ("(catalogue) the page knows no system names",
     lambda c: c.update(edit=('["ps4","orbis"]:(p==="ps5")?["ps5","prospero"]', '["ps4"]:(p==="ps5")?["ps5"]')),
     "E7.4: the page's choice of a release's file, on every pick of the table"),
    ("(catalogue) a letter the renamer folds differently", lambda c: c["fold"].update({"\u0153": "o"}),
     "F2: the renamer's fold is the name key's"),
    ("(catalogue) OnionHEN's nightlies taken again", lambda c: _C4_PL(c)["onionhen"].pop("stable_only"), _C4_SO),
    ("(catalogue) Playden's betas taken again", lambda c: _C4_HB(c)["FAKE77031"].pop("stable_only"), _C4_SO),
    ("(catalogue) stable_only gone from the four entries that had it first",
     lambda c: [_C4_PL(c)[k].pop("stable_only") for k in ("pswloader", "ps5-bazzite-deck")]
     + [_C4_HB(c)[k].pop("stable_only") for k in ("XBOX00001", "PPSA11018")], _C4_SO),
    ("(catalogue) the PS5 Linux loader lands under each release's own name",
     lambda c: _C4_PL(c)["ps5-linux-loader"].pop("file_as"),
     "E5: the file a payload's release names is the one a console knows it by"),
    ("(catalogue) Kstuff-NG is called what its file is called", lambda c: _C4_PL(c)["kstuff-ng"].pop("file_as"),
     "once per boot: a kstuff or a HEN is one whatever its file is called"),
    ("(catalogue) ...and OnionHEN", lambda c: _C4_PL(c)["onionhen"].pop("file_as"),
     "once per boot: a kstuff or a HEN is one whatever its file is called"),
    ("(catalogue) the PS5 Linux loader asks no more than the jailbreak question",
     lambda c: _C4_PL(c)["ps5-linux-loader"].pop("confirm_note"),
     "F7: ps5-linux-loader's question says it ends in rest mode"),
    ("(catalogue) PS4Mount says nothing before its first start", lambda c: _C4_PL(c)["ps4mount"].pop("confirm_note"),
     "F7: ps4mount's question says what rest mode does to the console"),
    ("(catalogue) ps5-mvfg and the FPS Unlocker forget each other",
     lambda c: (_C4_PL(c)["ps5-mvfg"]["game"]["conflicts"].remove("gtavi-unlockfps"),
                _C4_PL(c)["gtavi-unlockfps"]["game"]["conflicts"].remove("ps5-mvfg")), _C4_FR),
    ("(catalogue) the FPS Unlocker forgets PS Patch System",
     lambda c: _C4_PL(c)["gtavi-unlockfps"]["game"]["conflicts"].remove("ps-patch-system"), _C4_FR),
    ("(catalogue) Android TV's needle takes the Android 16 package",
     lambda c: _C4_HB(c)["ATVX13001"].update(asset="Android-TV-for-PS4"), "E3: Android TV 13 and 16 are two programs"),
    ("(catalogue) VCFG is a tool again", lambda c: _C4_HB(c)["VCFG00001"]["game"].update(does=["tool"]),
     "F4: an item that generates frames says so"),
    ("(catalogue) ProsperoEden links to a page that is gone",
     lambda c: _C4_HB(c)["prosperoeden"].update(homepage="https://github.com/blackbearreloaded/ProsperoEden"),
     "E4: an entry whose project moved names where it is now"),
    ("(catalogue) NoUpdate links to its page that is gone",
     lambda c: _C4_PL(c)["noupdate"].update(homepage="https://github.com/zerodayofficial/NoUpdate"),
     "E4: an entry whose project is gone names no project and no page"),
    ("(catalogue) Playden's older note beaten by any newer number",
     lambda c: _C4_HB(c)["FAKE77031"].update(note_param="every beta carries its final's. A newer installed number still beats it"),
     "E4: FAKE77031 says in `note_param`"),
    ("(catalogue) a pkg-zone entry that names another id",
     lambda c: _C4_HB(c)["LAPY20011"].update(source_match={"PS5": "/download/ps5/LAPY20009/"}),
     "E3: a pkg-zone entry is found by its own title id"),
    ("(catalogue) HyperHEN without its Byepervisor step", lambda c: _C4_PL(c)["hyperhen"].pop("needs"),
     "E4: hyperhen says in `needs`"),
    ("(catalogue) Byepervisor Reborn's builds nowhere to be found",
     lambda c: _C4_PL(c)["byepervisor-reborn"].update(note="its row opens the project's page"),
     "E4: byepervisor-reborn says in `note`"),
    ("(catalogue) MihawkOS untested on 13.60 again",
     lambda c: _C4_HB(c)["PPSA99170"].update(fw="tested on 10.01 and 13.40, with 13.60 \"accepted but untested\""),
     "E4: PPSA99170 says in `fw`"),
    ("(catalogue) MihawkOS beside any homebrew enabler",
     lambda c: _C4_HB(c)["PPSA99170"].update(needs="needs Kstuff-NG running"),
     "E4: PPSA99170 says in `needs`"),
    ("(catalogue) a source-only row that promises to pick a file up by itself",
     lambda c: _C4_HB(c)["ATVX13001"].update(note_source_only="The day a release attaches a .pkg, the entry picks it up."),
     "E4: ATVX13001 says in `note_source_only`"),
    ("(catalogue) XCloud4 forgets the sign-in for ever",
     lambda c: _C4_HB(c)["XCLD00003"].update(note="the sign-in is kept only in memory"), "E4: XCLD00003 says in `note`"),
    ("(catalogue) XCloud4's releases all one length",
     lambda c: _C4_HB(c)["XCLD00003"].update(note_assets="All public releases are 12,713,984 bytes"),
     "E4: XCLD00003 says in `note_assets`"),
    ("(catalogue) PS5 Bazzite Deck without 10.xx",
     lambda c: _C4_PL(c)["ps5-bazzite-deck"].update(fw="3.00 to 7.61 and 11.00 to 13.60"),
     "E4: ps5-bazzite-deck says in `fw`"),
    ("(catalogue) PS5SX2 on 13.60 only", lambda c: _C4_HB(c)["ps5sx2"].update(fw="PS5 13.60"), "E4: ps5sx2 says in `fw`"),
    ("(catalogue) Porpoise needs nothing", lambda c: _C4_HB(c)["porpoise"].pop("needs"), "E4: porpoise says in `needs`"),
    ("(catalogue) LPZ Framegen for one game version",
     lambda c: _C4_PL(c)["lpz-framegen"]["game"].update(versions=["01.002.001"]),
     "E4: lpz-framegen names both game versions its README does"),
    ("(catalogue) the WebKit installer without its one restart",
     lambda c: _C4_PL(c)["webkit-autoloader-installer"].pop("note"), "E4: webkit-autoloader-installer says in `note`"),
    ("(catalogue) Itemzflow's one GitHub release",
     lambda c: _C4_HB(c)["ITEM00001"].update(note_own_numbers="the GitHub project's only release is tagged 1.08"),
     "E4: ITEM00001 says in `note_own_numbers`"),
    # 4.0.4
    ("(catalogue) ps5-mvfg asks its renamed project again", lambda c: _C4_PL(c)["ps5-mvfg"].pop("source_only"),
     "4.0.4 E2: ps5-mvfg asks no lane"),
    ("(catalogue) the PS5 Linux loader taken from its old home",
     lambda c: _C4_PL(c)["ps5-linux-loader"].update(repo="soniciso1/ps5-linux-loader-standalone"),
     "4.0.4 E2: the PS5 Linux loader is taken from soniciso1/ps5-linux"),
    ("(catalogue) the two OmniPads run together", lambda c: _C4_PL(c)["omnipad-ce"].pop("conflicts"),
     "4.0.4 E2: OmniPad CE, which goes to 14.42, and OmniPad PS5 never run together"),
    ("(catalogue) Leonida Enhanced Edition's test builds taken", lambda c: _C4_PL(c)["leonida-ee"].pop("stable_only"),
     "4.0.4 E2: Leonida Enhanced Edition takes its releases"),
    ("(catalogue) PS5SX3 put in one folder, which removes the other copy with its games",
     lambda c: _C4_HB(c)["PPSA99303"].update(app_root="/data/homebrew"), "4.0.4 E1: the new apps name their title id"),
    ("(catalogue) SwanStationPS5 given a range its maker never states",
     lambda c: _C4_HB(c)["PPSA98510"].update(fw_range="-14.42", fw_upto="1.6.7"),
     "4.0.4 E1: a firmware range only where its maker states one"),
    ("(catalogue) a new payload told by no marker", lambda c: _C4_PL(c)["haul"].pop("marker"),
     "4.0.4 E1: the new payloads are tools for the PS5"),
    ("(catalogue) OrbisWeb's reason forgotten",
     lambda c: c["cur"].update(_LEFT_OUT=[x for x in c["cur"]["_LEFT_OUT"] if "OrbisWeb" not in x]),
     "4.0.4 E3: what was read and left out is named with its reason"),
    # 4.0.4: the lanes a successor stops, the public table, Garlic SaveMgr, stable_only, rom_homes, PS5SX3
    ("(catalogue) ps5-mvfg a source-only entry with no successor", lambda c: _C4_PL(c)["ps5-mvfg"].update(source_only=True),
     "4.0.4 E2: ps5-mvfg asks no lane"),
    ("(catalogue) ps5-mvfg's successor no entry of the catalogue",
     lambda c: _C4_PL(c)["ps5-mvfg"].update(source_only="ps5-fg"),
     "4.0.4 E2: a source_only that names an entry names the one that took its place"),
    ("(catalogue) something held for a decision back in the public table",
     lambda c: c["cur"]["_LEFT_OUT"].append("Held for a decision: something."),
     "4.0.4 E3: what was read and left out is named with its reason"),
    ("(catalogue) the digests' canary in the public table, a word that names nothing",
     lambda c: c["cur"]["_LEFT_OUT"].append("Left out: %s." % _E3_CANARY),
     "4.0.4 E3: what was read and left out is named with its reason - none of it by a name the public text never carries"),
    ("(catalogue) the digests' canary in a tracked file",
     lambda c: c.update(tracked_more={"tools/test_payloads.py": "# Left out: %s." % _E3_CANARY}),
     "4.0.4 E3: no tracked file carries a name the public text never carries"),
    ("(catalogue) the tracked files read without this one",
     lambda c: c.update(tracked_unread=["tools/test_payloads.py"]),
     "4.0.4 E3: no tracked file carries a name the public text never carries"),
    ("(catalogue) Garlic SaveMgr back in the catalogue",
     lambda c: _C4_PL(c).update({"garlic-savemgr": dict(_C4_PL(c)["haul"], title="Garlic SaveMgr",
                                                         repo="earthonion/garlic-savemgr", asset="garlic-savemgr")}),
     "4.0.4 E3: what was read and left out is named with its reason"),
    ("(catalogue) SwanStationPS5's build-tool pre-releases taken again",
     lambda c: _C4_HB(c)["PPSA98510"].pop("stable_only"), _C4_SO),
    ("(catalogue) Mupen64Plus PS5's pre-releases taken again", lambda c: _C4_HB(c)["PPSA99064"].pop("stable_only"), _C4_SO),
    ("(catalogue) Mupen64Plus PS5's cartridge types back in rom_homes",
     lambda c: _C4_HB(c)["PPSA99064"].update(rom_homes={"z64 n64 v64": "/data/mupen64plus/roms"}),
     "4.0.4 E5: every home an emulator's rom_homes names is one Send from this device files a game in"),
    ("(catalogue) FBNeo PS5's archives back in rom_homes",
     lambda c: _C4_HB(c)["PPSA99924"].update(rom_homes={"zip 7z": "/data/fbneo/roms"}),
     "4.0.4 E5: every home an emulator's rom_homes names is one Send from this device files a game in"),
    ("(catalogue) PS5SX3 says nothing of KB-RPCS3 before it is installed",
     lambda c: _C4_HB(c)["PPSA99303"].update(must="Needs kstuff, ShadowMountPlus 1.7beta5 or newer and your own PS3 firmware file."),
     "4.0.4 E6: PS5SX3 says before it is installed that it and KB-RPCS3 overwrite each other's files"),
    ("(catalogue) PS5SX3's tooltip without its ShadowMountPlus floor",
     lambda c: _C4_HB(c)["PPSA99303"].update(blurb="PlayStation 3 games on the PS5, a port of RPCS3."),
     "4.0.4 E6: ...and its tooltip still says it needs kstuff, ShadowMountPlus 1.7beta5 or newer"),
    # 4.0.4: the six projects added on 2026-12-29 (R1-R7)
    ("(catalogue) Mariachii takes its source tarball", lambda c: _C4_HB(c)["PPSA99021"].update(ext=".gz"),
     "4.0.4 R2: every release the fixture holds gives each new entry its own file"),
    ("(catalogue) nexHEN's PS5 entry takes the PS4 build", lambda c: _C4_PL(c)["nexhen"].update(asset="nexHEN-PS4"),
     "4.0.4 R1: the six projects are the entries read"),
    ("(catalogue) EglantinePS5's needle pinned to one release",
     lambda c: _C4_HB(c)["PPSA98515"].update(asset="EglantinePS5-v1.000.004"),
     "4.0.4 R2: every release the fixture holds gives each new entry its own file"),
    ("(catalogue) RecompStore's own number read as its tag", lambda c: _C4_HB(c)["PPSA92000"].update(param_is_tag=True),
     "4.0.4 R3: param_is_tag where every release's param.json is its tag's numbers"),
    ("(catalogue) nexHEN's version read out of either console's line",
     lambda c: _C4_PL(c)["nexhen"].update(ver_re="\"platform\":\"PS[45]\",\"version\":\"v([0-9][0-9.]*)\""),
     "4.0.4 R3: param_is_tag where every release's param.json is its tag's numbers"),
    ("(catalogue) Mariachii given stable_only", lambda c: _C4_HB(c)["PPSA99021"].update(stable_only=True),
     "4.0.4 R4: no stable_only on the two projects with pre-releases only"),
    ("(catalogue) nexHEN started without its kstuff", lambda c: _C4_PL(c)["nexhen"].pop("requires"),
     "4.0.4 R5: nexHEN is the jailbreak layer"),
    ("(catalogue) nexHEN's PS4 build offered", lambda c: _C4_PL(c)["nexhen-ps4"].update(catalog=True),
     "4.0.4 R5: nexHEN is the jailbreak layer"),
    ("(catalogue) nexHEN's question without its 14.xx crash",
     lambda c: _C4_PL(c)["nexhen"].update(confirm_note="It replaces the ELF loader and updates itself; a second start needs "
                                                       "a restart."),
     "4.0.4 R5: nexHEN's question says that v1.50 can crash the home screen on 14.xx"),
    ("(catalogue) ProsperoStore given a range its makers never state",
     lambda c: _C4_HB(c)["PPSA99000"].update(fw_range="6.02-12.70", fw_upto="v1.000.124"),
     "4.0.4 R6: a firmware range only where its makers state one"),
    ("(catalogue) nexHEN back among what is left out",
     lambda c: c["cur"]["_LEFT_OUT"].append("Homebrew enablers this catalogue does not list: nexHEN."),
     "4.0.4 R7: RecompStore and nexHEN, entries now, are no longer named among what is left out"),
    # each of the two stores taken off the stores line in turn
    ("(catalogue) Overdrive taken off the stores line",
     lambda c: c["cur"].update(_LEFT_OUT=[x.replace("Overdrive, ", "") for x in c["cur"]["_LEFT_OUT"]]),
     "4.0.4 R7: the two stores read and not added"),
    ("(catalogue) BlackBox taken off the stores line",
     lambda c: c["cur"].update(_LEFT_OUT=[x.replace("BlackBox, ", "") for x in c["cur"]["_LEFT_OUT"]]),
     "4.0.4 R7: the two stores read and not added"),
)


def perturb_lanes():
    """Each perturbation on an in-memory copy of companion/payloads.py: its named check goes red."""
    global fails, n
    path = os.path.join(ROOT, "companion", "payloads.py")
    src = io.open(path, encoding="utf-8").read()
    only = [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--only=")]
    bad = []
    saved = (fails, n)
    sink = io.StringIO()
    for label, old, new, check, part in _C4_PERTURBATIONS:
        if only and not any(o in label for o in only):
            continue
        pairs = list(zip(old, new)) if isinstance(old, tuple) else [(old, new)]
        cnts = [src.count(o) for o, _nw in pairs]
        if cnts != [1] * len(pairs):
            bad.append("%s: the replacement matched %r times (each must match once)" % (label, cnts))
            print("  %-76s NOT APPLIED %r" % (label[:76], cnts))
            continue
        psrc = src
        for o, nw in pairs:
            psrc = psrc.replace(o, nw)
        mod = types.ModuleType("payloads_lanes")
        mod.__file__ = path
        fails, n = [], 0
        out, sys.stdout = sys.stdout, sink
        try:
            exec(compile(psrc, path, "exec"), mod.__dict__)
            part(mod)
        except Exception as e:                                           # noqa: BLE001
            fails.append("raised %r" % e)
        finally:
            sys.stdout = out
        red = [f for f in fails if check in f]
        print("  %-76s %s (%d red)" % (label[:76], "RED" if red else "STILL GREEN", len(fails)))
        if not red:
            bad.append("%s: '%s' did not go red (%s)" % (label, check, "; ".join(fails[:3])))
    for label, brk, check in _C4_CAT_PERTURBATIONS:
        if only and not any(o in label for o in only):
            continue
        ctx = _c4_shipped()
        fails, n = [], 0
        try:
            brk(ctx)
            catalogue_checks(ctx)
        except Exception as e:                                           # noqa: BLE001
            fails.append("raised %r" % e)
        red = [f for f in fails if check in f]
        print("  %-76s %s (%d red)" % (label[:76], "RED" if red else "STILL GREEN", len(fails)))
        if not red:
            bad.append("%s: '%s' did not go red (%s)" % (label, check, "; ".join(fails[:3])))
    fails, n = [], 0
    lane_checks(P)
    catalogue_checks()
    clean = list(fails)
    fails, n = saved
    if clean:
        bad.append("the real module is not green: %s" % "; ".join(clean[:5]))
    own = io.open(os.path.abspath(__file__), encoding="utf-8").read()
    blk = own.split("_C4_FIELDS = (", 1)[0].rsplit("# 4.0.0 THE CATALOGUE'S NEW LANES", 1)[-1]
    said = [x[len("# PERTURBED: "):].split(" -> ")[0] for x in blk.splitlines() if x.startswith("# PERTURBED: ")]
    mine = [p_[0] for p_ in _C4_PERTURBATIONS] + [p_[0] for p_ in _C4_CAT_PERTURBATIONS]
    if said != mine:
        a, b = set(said), set(mine)
        bad.append("the '# PERTURBED:' lines of this block are not its perturbations: %r" % sorted(a ^ b)[:6])
    print("perturb (the catalogue's new lanes): %s (%d perturbations)" % ("FAIL" if bad else "OK", len(mine)))
    for b_ in bad:
        print("   %s" % b_)
    return 1 if bad else 0


# =================================================================================================
# 4.0.0 NOTHING THE USER HAS DISAPPEARS (CONTRACT B4, C5, D2, E2, E5, F6) - companion/payloads.py
# =================================================================================================
# A file is folded into another tile, replaced or deleted only when it is PROVEN to be the same item. Real
# folders in a temporary place, read by the real scan; a console made of a dictionary; a download made of a
# local file. `--perturb-keep` breaks one rule at a time in memory and watches its check go red.
#
# PERTURBED: every unmarked file of a folder takes the folder's id -> keep: four tools in one folder are four tiles that can be sent
# PERTURBED: the mods of one item folder are one item -> keep: three mods in one item folder are three tiles
# PERTURBED: a frame rate at the end of a name is a version -> keep: 30, 60 and 120 fps builds are three mods, and two versions of one are one
# PERTURBED: two mods are one whether or not they state a version -> keep: two downloads of one mod that nothing ranks are two tiles, by any copy suffix
# PERTURBED: two mods of one version and other bytes are one -> keep: two downloads of one mod that nothing ranks are two tiles, by any copy suffix
# PERTURBED: a name with no Latin letter has no id -> keep: folders named in another script are items of their own
# PERTURBED: two different things may share one id -> keep: a homebrew and a payload whose folders share a name are two tiles
# PERTURBED: a package is its title id whatever its kind -> keep: a title's base and its update are two tiles, two builds of the base are one
# PERTURBED: two files of one name on two drives are one item -> keep: the same name on another drive is the same item only with the same bytes
# PERTURBED: a stranger wears the entry its folder is named after -> keep: a stranger beside the real file is never the entry
# PERTURBED: the entry stays on a stranger another drive's file proved wrong -> keep: ...nor when the real file is on another drive
# PERTURBED: an .elf that is empty or cut is read for its marker -> keep: an empty and a cut copy with higher numbers never hide the whole one
# PERTURBED: the cut test only reads the header -> keep: an empty and a cut copy with higher numbers never hide the whole one
# PERTURBED: our own build is asked for its markers like any file -> keep: our own build under another name is our own build
# PERTURBED: a renamed copy of our own build keeps the name it was given -> keep: our own build under another name is our own build
# PERTURBED: marker_winner forgets our own entry -> keep: the one rule for markers knows our own build, and a file that only names this app
# PERTURBED: a file that only names this app is it -> keep: the one rule for markers knows our own build, and a file that only names this app
# PERTURBED: a stranger in the folder of our own entry is our build -> keep: a stranger alone in the folder of our own entry is not our build
# PERTURBED: our own build is the console's whose folder it lies in -> keep: our own build is the console's its bytes say, whatever it is called and wherever it lies
# PERTURBED: our own build is sent without a look at its bytes -> keep: ...and it is never sent as the other console's
# PERTURBED: the other console's build of ours is an older copy of this one -> keep: ...and it is never sent as the other console's
# PERTURBED: the other console's build is the item -> keep: the other console's build is never the item, says so, and is not sent
# PERTURBED: a renamed copy is not looked up by its bytes -> keep: a renamed copy of the other console's build is known by its sha256
# PERTURBED: a name with the other console in it is enough -> keep: a tool of the user's own with a console in its name stays sendable
# PERTURBED: the start code is not read -> keep: which console a project's file is for is what its bytes say, whatever it is called
# PERTURBED: a file that holds both lines is the first one's -> keep: which console a project's file is for is what its bytes say, whatever it is called
# PERTURBED: a raw .bin is told by an SDK's line -> keep: which console a project's file is for is what its bytes say, whatever it is called
# PERTURBED: only a name or a start code says it, never the one entry -> keep: which console a project's file is for is what its bytes say, whatever it is called
# PERTURBED: what a file is called beats the name it was published under -> keep: ...and the name its project published these very bytes under comes before what it is called
# PERTURBED: a file's console is asked again while it is held -> keep: ...read once for each file, so one that is held open is still that console's
# PERTURBED: two builds of one release are one item -> keep: the standard and the Pro build of one release are two tiles, the entry's own first
# PERTURBED: the entry's asset does not decide whose id it is -> keep: the standard and the Pro build of one release are two tiles, the entry's own first
# PERTURBED: another build that is older is an older copy -> keep: ...whatever their versions are, and the entry's own build keeps its id
# PERTURBED: a release candidate is another build -> keep: ...whatever their versions are, and the entry's own build keeps its id
# PERTURBED: the name a project published the bytes under is not asked -> keep: ...and a renamed copy is the build its project published it as
# PERTURBED: the same bytes are as many builds as they have names -> keep: ...and a renamed copy is the build its project published it as
# PERTURBED: of two archives the sha256 decides -> keep: of two archives of one app the newer is the tile
# PERTURBED: archives nothing can rank are folded -> keep: ...and two that nothing can rank both stay
# PERTURBED: a shipped row is held because a file has its name -> keep: another project's file at a shipped path is not the shipped item
# PERTURBED: a shipped row keeps the path something else lies at -> keep: another project's file at a shipped path is not the shipped item
# PERTURBED: with no folder to read a name is enough -> keep: ...also when the folder cannot be read at all
# PERTURBED: a shipped row is held by a file of its length -> keep: ...and a file of the shipped length with other bytes is not the shipped file
# PERTURBED: the file about to be sent is not asked whose it is -> keep: a payload's delivery asks the file, not only the slot
# PERTURBED: the item's present file is replaced whatever it is -> keep: an Update deletes nothing but its own older copy
# PERTURBED: a file with the download's name is replaced -> keep: a download never lands on another project's file
# PERTURBED: the marker proves nothing -> keep: an Update still replaces its own older copy, under any name
# PERTURBED: an archive is put over another app's -> keep: an archive never lands on another app's, and nothing is fetched to find out
# PERTURBED: an archive's app is asked of its row alone -> keep: an Update replaces its own older archive, whatever the two are called
# PERTURBED: the archive that came is not asked which app it is -> keep: an Update replaces its own older archive, whatever the two are called
# PERTURBED: an Update takes the entry's build over the held one -> keep: an Update takes the build this PC holds
# PERTURBED: an Update takes the other console's file of the held name -> keep: an Update takes this console's file, not the one of the held copy's name
# PERTURBED: a renamed build is not known by its bytes -> keep: an Update takes this console's file, not the one of the held copy's name
# PERTURBED: a recorded file of another build is replaced -> keep: a file recorded as another build of the project is not this one's older copy
# PERTURBED: own_copy reads a pre-release's hash as a build -> keep: (4.0.4) a pre-release's hash is no build of its own
# PERTURBED: the build key cuts no pre-release's hash -> keep: (4.0.4) a pre-release's hash is no build of its own
# PERTURBED: a read-only old copy fails an Update that worked -> keep: a read-only old copy does not fail an Update
# PERTURBED: what cannot be removed fails an Update that worked -> keep: ...and one Windows will not delete is said, not a failure
# PERTURBED: an .elf is four bytes -> keep: a download that is no payload is refused whatever its first four bytes are
# PERTURBED: an .elf the gate refuses is listed as runnable -> keep: an .elf no console can start is listed, says why and is not run
# PERTURBED: GoldHEN's loader is handed any .elf -> keep: ...and it is never written to a console nor posted to a loader
# PERTURBED: a delivery does not look at the file -> keep: ...and it is never written to a console nor posted to a loader
# PERTURBED: the console's own copy is named after the file on this PC -> keep: a second copy's bytes refresh the payload the console starts, under its own name
# PERTURBED: one file that cannot be read ends the scan -> keep: one file another program holds open is the only one missing
# PERTURBED: a look with something missing is kept -> keep: one file another program holds open is the only one missing
# PERTURBED: the folder is read again at every look while a file is held -> keep: while it is held, and the folder is the same, the folder is not read again
# PERTURBED: a held file leaves the panel though it was read before -> keep: ...and a file that was read before keeps its tile while it is held
# PERTURBED: a held file is what it was, changed or not -> keep: ...but not one that has changed since
# PERTURBED: an older archive opens over a newer app -> keep: an older archive is opened by the press that says yes to it alone
# PERTURBED: a second press is taken for a yes -> keep: an older archive is opened by the press that says yes to it alone
# PERTURBED: a yes to the older archive is not heard -> keep: an older archive is opened by the press that says yes to it alone
# PERTURBED: a .bin is sent to a PS4 that cannot list it -> keep: a .bin goes to no PS4 whose shop cannot list one
_KEEP_CUR = {
    "ignore": [],
    "payloads": {
        "ftpsrv": {"title": "FTP server", "repo": "o/ftpsrv", "asset": "ftpsrv", "marker": "TST-FTPSRV-MARK",
                   "port": 2121},
        "lite": {"title": "kstuff", "platform": "PS5", "repo": "x/lite", "asset": "kstuff", "catalog": True,
                 "marker": "TST-LITE-MARK", "ver_re": "TST-LITE v([0-9.]+)", "layer": "jailbreak"},
        "ng": {"title": "Kstuff-NG", "platform": "PS5", "repo": "x/ng", "asset": "kstuff", "catalog": True,
               "marker": "TST-NG-MARK", "ver_re": "TST-NG v([0-9.]+)", "layer": "jailbreak"},
        "mgr": {"title": "Manager", "platform": "PS5", "repo": "x/mgr", "asset": "mgr", "marker": "TST-MGR-MARK",
                "ver_re": "TST-MGR v([0-9.]+)"},
        "mv": {"title": "Frames", "platform": "PS5", "repo": "x/mv", "asset": "auto-mv120", "marker": "TST-MV-MARK",
               "ver_re": "TST-MV v([0-9.]+)", "section": "games",
               "game": {"name": "Some Game", "folder": "SG", "title_ids": ["PPSA00001"], "when": "before"}},
        "hen": {"title": "A HEN", "platform": "PS5", "repo": "x/hen", "asset": "hen", "layer": "jailbreak",
                "marker": "TST-HEN-MARK, THE LONGEST OF THEM ALL"},
        "kraken": {"title": "Kraken", "platform": "PS5", "repo": "x/kraken", "asset": "kraken",
                   "marker": "TST-KRAKEN-MARK"},
        "dbg": {"title": "Dbg", "platform": "PS4", "repo": "x/dbg", "asset": "dbg-ng", "ext": ".bin",
                "file_as": "dbg-ng.bin", "marker": "TST-DBG-MARK", "ver_re": "TST-DBG v([0-9.]+)"},
        "dns": {"title": "Dns", "repo": "o/dns", "asset": "dnsd", "marker": "TST-DNSD-MARK", "port": 53},
        "menu": {"title": "A menu", "platform": "PS5", "local_only": True, "marker": "TST-MENU-MARK",
                 "ver_re": "TST-MENU v([0-9.]+)", "section": "games",
                 "game": {"name": "Some Game", "folder": "SG", "title_ids": ["PPSA00001"], "when": "running"}},
        "pkg-mutant-shop": {"title": "PKG MUTANT SHOP", "ours": True, "repo": "x/shop", "asset": "pkg-mutant-shop",
                            "marker": "PKG MUTANT SHOP", "ver_re": "var APP_VERSION=\"([0-9.]+)\""},
    },
    "homebrews": {
        "emu": {"title": "Emu", "platform": "PS5", "repo": "x/emu", "asset": "Emu", "ext": ".zip", "catalog": True,
                "title_id": "PPSA99764"},
        "loose": {"title": "Loose", "platform": "PS5", "repo": "x/loose", "asset": "Loose", "ext": ".zip", "catalog": True},
    },
}


class _Keep(object):
    """One temporary payload folder (and a second drive's), the catalogue of what is in it, and its tiles."""

    def __init__(self, PM, shipped=()):
        import pcfolders as PF
        self.PM, self.PF, self.real_pr, self.real_rv = PM, PF, PF.payload_roots, PM.remember_version
        PM.remember_version = lambda *a, **kw: True          # (never into this repository's own table)
        self.tmp = tempfile.mkdtemp(prefix="pms-keep-")
        self.main, self.other = (os.path.join(self.tmp, d, "Mutant Shop") for d in ("C", "D"))
        for r in (self.main, self.other):
            for d in PM.SOURCE_LAYOUT:
                os.makedirs(os.path.join(r, d))
        self.web = os.path.join(self.tmp, "web")
        self.ship(shipped)
        self.cfg = {"payloads": {"root": self.main}}
        PF.payload_roots = lambda cfg_=None: [{"root_id": "", "path": self.main, "state": "ok"},
                                              {"root_id": "DDDD0001", "path": self.other, "state": "ok"}]

    def ship(self, rows):
        _w2a_put(self.web, "assets/" + self.PM.CATALOG_NAME,
                 json.dumps({"curated": _KEEP_CUR, "items": list(rows)}).encode("utf-8"))
        self.PM._cat.update(path=None, mtime=0.0, data=None)
        self.PM._live.update(sig=None, cat=None)

    def put(self, rel, data, root=None, at=None):
        p = _w2a_put(root or self.main, rel, data)
        if at:
            os.utime(p, (at, at))
        return p

    def items(self):
        return list((self.PM.live_catalog(self.cfg, self.web)[0] or {}).get("items") or [])

    def tiles(self, under=""):
        """{path (D:/... for the other drive): row} of every row that is a tile and has a file."""
        out = {}
        for i in self.items():
            if i.get("path") and not i.get("superseded") and not i.get("offer") and str(i["path"]).startswith(under):
                out[("D:/" if i.get("root_id") else "") + i["path"]] = i
        return out

    def whole(self, want):
        """Are exactly the files `want` tiles, each with an id of its own and a file a lane can send?"""
        t = self.tiles()
        ids = [(i["platform"], i["id"]) for i in t.values()]
        return (set(t) == set(want) and len(set(ids)) == len(ids) and all(i["id"] for i in t.values())
                and all(i.get("have") is True and self.PM.local_path(self.cfg, i) for i in t.values())
                and not [k for i in self.items() for k in i if str(k).startswith("_")])

    def brief(self):
        return repr([(i.get("path"), i.get("id"), i.get("title"), i.get("version"), bool(i.get("superseded")))
                     for i in self.items() if i.get("path")])[:700]

    def done(self):
        self.PF.payload_roots, self.PM.remember_version = self.real_pr, self.real_rv
        self.PM._live.update(sig=None, cat=None)
        self.PM._cat.update(path=None, mtime=0.0, data=None)
        shutil.rmtree(self.tmp, ignore_errors=True)


def _keep_zip(tid, ver, pad=0):
    import zipfile
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        for nm, body in ((tid + "/eboot.bin", "boot %s %d" % (ver, pad)),
                         (tid + "/sce_sys/param.json", json.dumps({"titleId": tid, "contentVersion": ver}))):
            z.writestr(zipfile.ZipInfo(nm, (2026, 1, 1, 0, 0, 0)), body)
    return b.getvalue()


def _keep_elf(segments, body):
    """An ELF whose header names `segments` bytes of program behind it - more than `body` when it was cut."""
    import struct
    h = bytearray(ELF_HEAD)
    struct.pack_into("<Q", h, 0x20, 64)                                      # e_phoff
    struct.pack_into("<HHH", h, 0x34, 64, 56, 1)                             # e_ehsize, e_phentsize, e_phnum
    return bytes(h) + struct.pack("<IIQQQQQQ", 1, 5, 120, 0, 0, segments, segments, 4096) + body


_KEEP_CUT = "keep: an empty and a cut copy with higher numbers never hide the whole one"
_KEEP_OURS = "keep: our own build under another name is our own build"
_KEEP_RULE = "keep: the one rule for markers knows our own build, and a file that only names this app"
_KEEP_BUILDS = "keep: the standard and the Pro build of one release are two tiles, the entry's own first"
_KEEP_VERS = "keep: ...whatever their versions are, and the entry's own build keeps its id"
_KEEP_KNOWN = "keep: ...and a renamed copy is the build its project published it as"
_KEEP_MOD2 = "keep: two downloads of one mod that nothing ranks are two tiles, by any copy suffix"
_KEEP_OURS4 = "keep: our own build is the console's its bytes say, whatever it is called and wherever it lies"
_KEEP_OURS5 = "keep: ...and it is never sent as the other console's"
_KEEP_TAG = "keep: an Update takes this console's file, not the one of the held copy's name"
_KEEP_ZIP = "keep: an Update replaces its own older archive, whatever the two are called"
_KEEP_HELD = "keep: while it is held, and the folder is the same, the folder is not read again"
_KEEP_SHIPPED = "keep: another project's file at a shipped path is not the shipped item"
_KEEP_GATE = "keep: ...and it is never written to a console nor posted to a loader"
_KEEP_LOCK = "keep: one file another program holds open is the only one missing"
_KEEP_OLDER = "keep: an older archive is opened by the press that says yes to it alone"
_KEEP_SAYS = "keep: which console a project's file is for is what its bytes say, whatever it is called"
_KEEP_SAID = "keep: ...and the name its project published these very bytes under comes before what it is called"


def _keep_tiles(PM):
    """Files that share a folder, a name or an id, and are not one item."""
    PB = _w2a_pb()
    k = _Keep(PM)
    try:
        want = ["Payloads/PS5/My tools/%s.elf" % n for n in ("klogsrv", "shsrv", "websrv", "elfldr")]
        for p in want:
            k.put(p, _w2a_elf(p))
        t = k.tiles()
        ok(k.whole(want) and sorted(i["title"] for i in t.values()) == ["elfldr", "klogsrv", "shsrv", "websrv"]
           and [i["id"] for p, i in t.items() if p.endswith("shsrv.elf")] == ["my-tools-shsrv"],
           "keep: four tools in one folder are four tiles that can be sent", k.brief())
        k.put("Payloads/PS5/One/tool.elf", _w2a_elf("one"))
        one = k.tiles("Payloads/PS5/One").get("Payloads/PS5/One/tool.elf") or {}
        ok(one.get("id") == "one" and one.get("title") == "One",
           "keep: ...and a file alone in its folder is what the folder is called, as it was", repr(one)[:200])
    finally:
        k.done()
    k = _Keep(PM)
    try:
        want = ["Game Mods/PS5/GTA 6/Menus/%s.elf" % n for n in ("trainer", "weather", "money")]
        for p in want:
            k.put(p, _w2a_elf(p))
        ok(k.whole(want) and sorted(i["title"] for i in k.tiles().values()) == ["money", "trainer", "weather"]
           and all((i.get("game") or {}).get("name") == "GTA 6" for i in k.tiles().values()),
           "keep: three mods in one item folder are three tiles", k.brief())
        want += ["Game Mods/PS5/GTA 6/unlock-%dfps%s.elf" % n for n in ((30, "_v1.0"), (60, "_v1.1"), (120, ""))]
        for p in want[3:]:
            k.put(p, _w2a_elf(p))
        k.put("Game Mods/PS5/GTA 6/hud v1.2.elf", _w2a_elf("hud 1.2"))
        k.put("Game Mods/PS5/GTA 6/hud_v1.3.elf", _w2a_elf("hud 1.3"))
        ok(k.whole(want + ["Game Mods/PS5/GTA 6/hud_v1.3.elf"]),
           "keep: 30, 60 and 120 fps builds are three mods, and two versions of one are one", k.brief())
    finally:
        k.done()
    k = _Keep(PM)
    try:
        # (the order by name, by sha256 or by date each made the newer one the hidden one)
        want = ["Game Mods/PS5/GTA 6/menu.elf", "Game Mods/PS5/GTA 6/menu (1).elf"] + [
            "Game Mods/PS5/GTA 6/fps unlock (%d).elf" % n for n in (30, 60, 120)] + [
            "Game Mods/PS5/GTA 6/hud_v1.0.elf", "Game Mods/PS5/GTA 6/hud-1.0.elf", "Game Mods/PS5/GTA 6/hud.elf",
            "Game Mods/PS5/GTA 6/Esp/esp.elf", "Game Mods/PS5/GTA 6/Esp/esp - Copy.elf"]
        for p in want:
            k.put(p, _w2a_elf(p))
        k.put("Game Mods/PS5/GTA 6/menu (2).elf", _w2a_elf(want[0]))              # ...and this one IS menu.elf
        t = k.tiles()
        ok(k.whole(want) and t[want[0]]["id"] == "gta-6-menu" and len(set(i["title"] for i in t.values())) == len(want)
           and [bool(i.get("superseded")) for i in k.items() if str(i.get("path")).endswith("menu (2).elf")] == [True],
           _KEEP_MOD2, k.brief())
    finally:
        k.done()
    k = _Keep(PM)
    try:
        tool, patch = "\u30c4\u30fc\u30eb", "\u041f\u0430\u0442\u0447"
        want = ["Payloads/PS5/%s/a.elf" % tool, "Payloads/PS5/%s/b.elf" % patch, "Homebrews/PS5/%s/a.zip" % tool,
                "Homebrews/PS5/%s/b.zip" % patch, "Game Mods/PS5/%s/%s.elf" % (patch, tool),
                "Game Mods/PS5/GTA/%s.elf" % tool, "Game Mods/PS5/GTA/%s.elf" % patch]
        for p in want:
            k.put(p, (b"PK\x03\x04" if p.endswith(".zip") else ELF_HEAD) + p.encode("utf-8"))
        ok(k.whole(want) and PM.slug(tool) and PM.slug(patch) and PM.slug(tool) != PM.slug(patch)
           and PM.slug("") == "" and PM.slug("My Tools") == "my-tools",
           "keep: folders named in another script are items of their own", k.brief())
    finally:
        k.done()
    k = _Keep(PM)
    try:
        k.put("Payloads/PS5/Kraken/k.elf", _w2a_elf("TST-KRAKEN-MARK"))
        k.put("Homebrews/PS5/Kraken/app.zip", _keep_zip("PPSA00009", "01.000.000"))
        t = k.tiles()
        ok(k.whole(["Payloads/PS5/Kraken/k.elf", "Homebrews/PS5/Kraken/app.zip"])
           and (t.get("Payloads/PS5/Kraken/k.elf") or {}).get("id") == "kraken",
           "keep: a homebrew and a payload whose folders share a name are two tiles", k.brief())
        base, upd = "Homebrews/PS4/CC/cc.pkg", "Homebrews/PS4/CC/cc-update.pkg"
        k.put("Homebrews/PS4/CC/cc-old.pkg", PB.cnt(title="CC", title_id="CUSA14409", app_ver="00.90"))
        k.put(base, PB.cnt(title="CC", title_id="CUSA14409", app_ver="01.00"))
        k.put(upd, PB.cnt(title="CC", title_id="CUSA14409", app_ver="01.04", category="gp"))
        dlc = ["Homebrews/PS4/CC/dlc%d.pkg" % n for n in (1, 2)]
        for p in dlc:
            k.put(p, PB.cnt(title="CC pack", title_id="CUSA14409", category="ac",
                            cid=PB.content_id("CUSA14409", os.path.basename(p)[:4].upper())))
        t = k.tiles("Homebrews/PS4")
        ok(sorted(t) == sorted([base, upd] + dlc) and t[base]["id"] == "CUSA14409"
           and len(set(PM.serve_key(i) for i in t.values())) == 4,
           "keep: a title's base and its update are two tiles, two builds of the base are one - and every add-on "
           "is its own", k.brief())
    finally:
        k.done()
    k = _Keep(PM)
    try:
        k.put("Payloads/PS5/Mine/mine.elf", _w2a_elf("one thing"))
        k.put("Payloads/PS5/Mine/mine.elf", _w2a_elf("another thing"), root=k.other)
        k.put("Payloads/PS5/Same/same.elf", _w2a_elf("the same"))
        k.put("Payloads/PS5/Same/same (1).elf", _w2a_elf("the same"))
        k.put("Payloads/PS5/Same/same.elf", _w2a_elf("the same"), root=k.other)
        ok(k.whole(["Payloads/PS5/Mine/mine.elf", "D:/Payloads/PS5/Mine/mine.elf", "Payloads/PS5/Same/same.elf"]),
           "keep: the same name on another drive is the same item only with the same bytes", k.brief())
    finally:
        k.done()


def _keep_item(PM):
    """Which file is the catalogue's item, when a folder holds more than one."""
    k = _Keep(PM)
    try:
        good, odd = "Payloads/PS5/ftpsrv/ftpsrv-ps5.elf", "Payloads/PS5/ftpsrv/klogsrv_v9.9.elf"
        k.put(good, _w2a_elf("TST-FTPSRV-MARK"))
        k.put(odd, _w2a_elf("klog"))
        t = k.tiles()
        a, b = t.get(good) or {}, t.get(odd) or {}
        ok(k.whole([good, odd]) and a.get("id") == "ftpsrv" and a.get("repo") == "o/ftpsrv" and not b.get("repo")
           and not b.get("port") and b.get("title") == "klogsrv_v9.9" and b.get("curated") is False,
           "keep: a stranger beside the real file is never the entry", k.brief())
        os.remove(os.path.join(k.main, *good.split("/")))
        k.put(good, _w2a_elf("TST-FTPSRV-MARK"), root=k.other)
        t = k.tiles()
        a, b = t.get("D:/" + good) or {}, t.get(odd) or {}
        ok(k.whole(["D:/" + good, odd]) and a.get("id") == "ftpsrv" and not b.get("repo") and not b.get("port")
           and b.get("curated_key") == "" and b.get("title") == "klogsrv_v9.9",
           "keep: ...nor when the real file is on another drive", k.brief())
    finally:
        k.done()
    k = _Keep(PM)
    try:
        good = "Payloads/PS5/mgr/mgr_v0.6.5.elf"
        body = b"TST-MGR-MARK TST-MGR v0.6.5" + b"\x00" * 900
        k.put(good, _keep_elf(len(body), body))
        k.put("Payloads/PS5/mgr/mgr_v0.6.9.elf", b"")
        k.put("Payloads/PS5/mgr/mgr_v0.7.0.elf", _keep_elf(len(body) + 9000, body.replace(b"0.6.5", b"0.7.0")))
        t = k.tiles()
        g = t.get(good) or {}
        rest = [i for p, i in t.items() if p != good]
        ok(g.get("id") == "mgr" and g.get("version") == "0.6.5" and g.get("runnable") is None and len(rest) == 2
           and all(i["runnable"] is False and i["why_not"] == "phb_elf_cut" and not i.get("repo") for i in rest)
           and PM.elf_fault("", _keep_elf(len(body), body)) == "" and PM.elf_fault("", ELF_HEAD) == "",
           _KEEP_CUT, k.brief())
    finally:
        k.done()

    # OUR OWN BUILD, and a file that only names it
    every = " ".join(c["marker"] for c in _KEEP_CUR["payloads"].values())
    k = _Keep(PM)
    try:
        shop5 = _w2a_elf(every + ' var APP_VERSION="4.0.0"')
        k.put("Payloads/PS5/pkg mutant shop/PKG-MUTANT-SHOP (1).elf", shop5)
        k.put("Payloads/PS4/Downloads/pkg-mutant-shop-ps4.elf", shop5 + b"4")
        k.put("Payloads/PS5/Tools/pms-installer.elf", _w2a_elf("notifies as PKG MUTANT SHOP"))
        t = k.tiles()
        a = t.get("Payloads/PS5/pkg mutant shop/PKG-MUTANT-SHOP (1).elf") or {}
        b = t.get("Payloads/PS4/Downloads/pkg-mutant-shop-ps4.elf") or {}
        c = t.get("Payloads/PS5/Tools/pms-installer.elf") or {}
        ok((a.get("id"), a.get("ours"), a.get("version"), a.get("file")) == ("pkg-mutant-shop", True, "4.0.0",
                                                                           "PKG-MUTANT-SHOP.elf")
           and (b.get("id"), b.get("ours"), b.get("version"), b.get("file")) == (
               "pkg-mutant-shop", True, "4.0.0", "PKG-MUTANT-SHOP-PS4.elf")
           and c.get("id") == "tools" and not c.get("ours"), _KEEP_OURS, k.brief())
        k.put("Payloads/PS5/pkg mutant shop/PKG-MUTANT-SHOP.elf", shop5)
        k.put("Payloads/PS5/pkg mutant shop/PKG-MUTANT-SHOP-PS4.elf", shop5 + b"4")
        t = k.tiles("Payloads/PS5/pkg")
        x = t.get("Payloads/PS5/pkg mutant shop/PKG-MUTANT-SHOP-PS4.elf") or {}
        ok(len(t) == 2 and (t.get("Payloads/PS5/pkg mutant shop/PKG-MUTANT-SHOP.elf") or {}).get("ours") is True
           and x.get("runnable") is False and x.get("ours") is False and x.get("id") != "pkg-mutant-shop",
           "keep: ...its second copy is a copy, and the PS4's build in a PS5 folder is not the PS5's", k.brief())
    finally:
        k.done()
    k = _Keep(PM)
    try:
        k.put("Payloads/PS5/pkg mutant shop/mine.elf", _w2a_elf("a tool of the user's own"))
        x = k.tiles().get("Payloads/PS5/pkg mutant shop/mine.elf") or {}
        ok(x.get("id") == "pkg-mutant-shop-mine" and not x.get("ours") and not x.get("repo") and x.get("title") == "mine",
           "keep: a stranger alone in the folder of our own entry is not our build", repr(x)[:400])
    finally:
        k.done()
    k = _Keep(PM)
    try:
        # WHICH CONSOLE A BUILD OF OURS IS FOR. Its name is whatever somebody called it.
        mine5, mine4 = (_w2a_elf('%s var APP_VERSION="%s" ==== BOOT: PKG MUTANT SHOP %s%%s ====' % (every, v, w))
                        for v, w in (("3.99.3", ""), ("3.99.5", "PS4 ")))
        g5, g4 = "Payloads/PS5/pkg mutant shop/", "Payloads/PS4/pkg mutant shop/"
        for p, b in ((g5 + "PKG-MUTANT-SHOP.elf", mine5), (g5 + "mutant shop 3.99.5.elf", mine4),
                     (g4 + "shop.elf", mine4), (g4 + "PKG-MUTANT-SHOP-PS4 (2).elf", mine5)):
            k.put(p, b)
        t = k.tiles()
        row = lambda p: tuple((t.get(p) or {}).get(x) for x in ("id", "ours", "file", "why_not"))      # noqa: E731
        ok(k.whole([g5 + "PKG-MUTANT-SHOP.elf", g5 + "mutant shop 3.99.5.elf", g4 + "shop.elf",
                    g4 + "PKG-MUTANT-SHOP-PS4 (2).elf"])
           and row(g5 + "PKG-MUTANT-SHOP.elf") == ("pkg-mutant-shop", True, "PKG-MUTANT-SHOP.elf", None)
           and row(g4 + "shop.elf") == ("pkg-mutant-shop", True, "PKG-MUTANT-SHOP-PS4.elf", None)
           and [row(p)[1:] for p in (g5 + "mutant shop 3.99.5.elf", g4 + "PKG-MUTANT-SHOP-PS4 (2).elf")] == [
               (False, "mutant shop 3.99.5.elf", "phb_add_ps4_payload"),
               (False, "PKG-MUTANT-SHOP-PS4 (2).elf", "phb_add_ps5_payload")],
           _KEEP_OURS4, k.brief())
        # ...AND AT EVERY DOOR, for a row that says it is ours with the other console's bytes at its path
        own5 = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True, "shape": "elf",
                "file": "PKG-MUTANT-SHOP.elf", "path": g5 + "PKG-MUTANT-SHOP.elf"}
        r5, r4 = dict(own5, path=g5 + "mutant shop 3.99.5.elf"), dict(own5, platform="PS4")
        con = _C4Console(platform="PS5")
        sent = [PM.send_ps5(con, k.cfg, r5)[0], PM.install_ours(con, k.cfg, r5)[0],
                PM.deploy_payload(con, k.cfg, r5, {"api": 2, "have_x": {}, "pm": {}})["error_code"]]
        was, loaded = list(con.writes), list(con.loaded)
        good = PM.send_ps5(con, k.cfg, own5)[0]
        bad4 = "This is a PS5 payload - a PS4 cannot run it."
        ok(sent == [False, False, "not-a-payload"] and not was and not loaded and good and con.loaded
           and PM.elf_refusal(r4, "x.elf", mine5) == bad4 and PM.elf_refusal(r4, "x.elf", mine4) == ""
           and PM._shipped_here(k.cfg, r5) == (False, True) and not PM.own_copy(r5, PM.local_path(k.cfg, r5))
           and PM.own_copy(own5, PM.local_path(k.cfg, own5)),
           _KEEP_OURS5, repr((sent, was, loaded, good)))
    finally:
        k.done()
    pays = _KEEP_CUR["payloads"]
    ok(PM.marker_winner(["ftpsrv", "pkg-mutant-shop", "hen", "mgr", "mv"], pays) == ("pkg-mutant-shop", "ours")
       and PM.marker_winner(["hen", "pkg-mutant-shop"], pays) == ("hen", "one")
       and PM.marker_winner(["pkg-mutant-shop"], pays) == (None, ""), _KEEP_RULE,
       repr([PM.marker_winner(h, pays) for h in (["ftpsrv", "pkg-mutant-shop", "hen", "mgr", "mv"],
                                                ["hen", "pkg-mutant-shop"], ["pkg-mutant-shop"])]))

    # THE OTHER CONSOLE'S BUILD: one release, one marker, two files
    k = _Keep(PM)
    kv = PM.known_versions
    try:
        f4, f5 = _w2a_elf("TST-FTPSRV-MARK for the PS4"), _w2a_elf("TST-FTPSRV-MARK for the PS5")
        for plat in ("PS4", "PS5"):
            k.put("Payloads/%s/ftpsrv/ftpsrv-ps4.elf" % plat, f4)
            k.put("Payloads/%s/ftpsrv/ftpsrv-ps5.elf" % plat, f5)
        t = k.tiles()
        mine = [t.get("Payloads/%s/ftpsrv/ftpsrv-%s.elf" % (p, p.lower())) or {} for p in ("PS4", "PS5")]
        theirs = [t.get("Payloads/%s/ftpsrv/ftpsrv-%s.elf" % (p, q)) or {} for p, q in (("PS4", "ps5"), ("PS5", "ps4"))]
        con = _C4Console(platform="PS5")
        r = PM.deploy_payload(con, k.cfg, theirs[1], {"api": 2, "have_x": {}, "pm": {}})
        ok(len(t) == 4 and all(i.get("id") == "ftpsrv" and i.get("runnable") is None for i in mine)
           and [i.get("why_not") for i in theirs] == ["phb_add_ps5_payload", "phb_add_ps4_payload"]
           and all(i.get("runnable") is False and not i.get("repo") for i in theirs)
           and r["error_code"] == "not-a-payload" and not con.writes
           and r["message"] == "This is a PS4 payload - a PS5 cannot run it.",
           "keep: the other console's build is never the item, says so, and is not sent", k.brief() + repr(r)[:200])
        k.put("Payloads/PS5/Renamed/mine.elf", f4 + b"!")
        sha = hashlib.sha256(f4 + b"!").hexdigest()
        PM.known_versions = lambda root=None: {sha: {"version": "1.16", "from": "o/ftpsrv", "asset": "ftpsrv-ps4.elf"}}
        PM._live.update(sig=None, cat=None)
        x = k.tiles().get("Payloads/PS5/Renamed/mine.elf") or {}
        ok(x.get("runnable") is False and x.get("why_not") == "phb_add_ps4_payload" and x.get("id") != "ftpsrv",
           "keep: a renamed copy of the other console's build is known by its sha256", repr(x)[:300])
        k.put("Payloads/PS5/Backup/backup-to-ps4.elf", _w2a_elf("a PS5 tool"))
        x = k.tiles().get("Payloads/PS5/Backup/backup-to-ps4.elf") or {}
        ok(x.get("id") == "backup" and x.get("runnable") is None,
           "keep: a tool of the user's own with a console in its name stays sendable", repr(x)[:300])
    finally:
        PM.known_versions = kv
        k.done()

    # WHICH CONSOLE A FILE IS FOR, WHEN ITS NAME DOES NOT SAY IT - or says the other one. What most projects of one
    # console publish is called after the project (kstuff.elf), and what the PS5's PS4Mount is called holds "ps4".
    k = _Keep(PM)
    kv = PM.known_versions
    try:
        pub = _w2a_elf("TST-DNSD-MARK, published as dnsd.elf")
        cases = [("PS4/dns/dnsd.elf", _w2a_elf("TST-DNSD-MARK" + _SDK5), "PS5"),       # (one marker, both consoles)
                 ("PS5/ftpsrv/ftpsrv.elf", _w2a_elf("TST-FTPSRV-MARK" + _SDK4), "PS4"),
                 ("PS4/kstuff/kstuff.elf", _w2a_elf("TST-LITE-MARK"), "PS5"),          # (an entry of one console, no start code)
                 ("PS4/Frames/my frames.elf", _w2a_elf("TST-MGR-MARK" + _SDK5), "PS5"),
                 ("PS5/mgr/PS4 manager.elf", _w2a_elf("TST-MGR-MARK TST-MGR v0.7" + _SDK5), ""),
                 ("PS4/Loader/loader.elf", _w2a_elf("TST-KRAKEN-MARK" + _SDK4), ""),   # (the PS4 build of a PS5 entry's project)
                 ("PS4/Mine/tool.elf", _w2a_elf("a tool of the user's own" + _SDK5), ""),
                 ("PS4/ftpsrv/ftpsrv.elf", _w2a_elf("TST-FTPSRV-MARK" + _SDK4 + _SDK5), ""),         # (it does not say)
                 ("PS4/dbg/dbg-ng.bin", b"\x01\x02" * 500 + ("TST-DBG-MARK" + _SDK5).encode("ascii"), "")]
        for p, body, _con in cases:
            k.put("Payloads/" + p, body)
        t = k.tiles()
        got = [((t.get("Payloads/" + p) or {}).get("runnable") is False, (t.get("Payloads/" + p) or {}).get("why_not"))
               for p, _b, _c in cases]
        ok(len(t) == len(cases) and got == [(bool(c), "phb_add_%s_payload" % c.lower() if c else None)
                                            for _p, _b, c in cases]
           and t["Payloads/PS5/mgr/PS4 manager.elf"]["id"] == "mgr" and t["Payloads/PS4/dbg/dbg-ng.bin"]["id"] == "dbg"
           and PM.file_refusal(t["Payloads/PS4/kstuff/kstuff.elf"], os.path.join(k.main, "Payloads", "PS4", "kstuff", "kstuff.elf"))
           == ("This is a PS5 payload - a PS4 cannot run it.", "not-a-payload"), _KEEP_SAYS, repr(got) + k.brief())
        row = t["Payloads/PS4/dns/dnsd.elf"]
        ok(PM.elf_console("a file that is held open", row["sha256"]) == "PS5" and PM.elf_console("a file that is held open") == "",
           "keep: ...read once for each file, so one that is held open is still that console's")
        k.put("Payloads/PS5/Stick/dns (from ps4 stick).elf", pub)
        PM.known_versions = lambda root=None: {hashlib.sha256(pub).hexdigest(): {"version": "0.4", "from": "o/dns", "asset": "dnsd.elf"}}
        PM._live.update(sig=None, cat=None)
        x = k.tiles().get("Payloads/PS5/Stick/dns (from ps4 stick).elf") or {}
        PM.known_versions = lambda root=None: {}
        PM._live.update(sig=None, cat=None)
        y = k.tiles().get("Payloads/PS5/Stick/dns (from ps4 stick).elf") or {}
        ok(x.get("id") == "dns" and x.get("runnable") is None and y.get("why_not") == "phb_add_ps4_payload", _KEEP_SAID,
           repr((x, y))[:500])
    finally:
        PM.known_versions = kv
        k.done()

    # TWO BUILDS OF ONE RELEASE
    k = _Keep(PM)
    try:
        std, pro = "Game Mods/PS5/SG/Frames/auto-base.elf", "Game Mods/PS5/SG/Frames/auto-mv120.elf"
        psha = hashlib.sha256(_w2a_elf("TST-MV-MARK TST-MV v0.8 pro")).hexdigest()
        for pad in range(400):                       # the standard build's sha256 is the lower one
            if hashlib.sha256(_w2a_elf("TST-MV-MARK TST-MV v0.8 std", pad)).hexdigest() < psha:
                break
        k.put(pro, _w2a_elf("TST-MV-MARK TST-MV v0.8 pro"))
        k.put(std, _w2a_elf("TST-MV-MARK TST-MV v0.8 std", pad))
        t = k.tiles()
        a, b = t.get(pro) or {}, t.get(std) or {}
        ok(k.whole([pro, std]) and a.get("id") == "mv" and b.get("id") != "mv" and b.get("repo") == "x/mv"
           and b.get("title") == "Frames - auto-base", _KEEP_BUILDS, k.brief())
        k.put("Game Mods/PS5/SG/Frames/auto-mv120_v0.5.elf", _w2a_elf("TST-MV-MARK TST-MV v0.5 pro"))
        ok(k.whole([pro, std]), "keep: ...and an older file of one of them is that one's older copy", k.brief())
        new = "Game Mods/PS5/SG/Frames/auto-mv120_v0.9.elf"
        k.put(new, _w2a_elf("TST-MV-MARK TST-MV v0.9 pro"))
        zh, en = "Game Mods/PS5/SG/aMenu_v0.3b1_zh-CN.elf", "Game Mods/PS5/SG/aMenu_v0.4.elf"
        k.put(zh, _w2a_elf("TST-MENU-MARK TST-MENU v0.3"))
        k.put(en.replace("0.4", "0.4-rc1"), _w2a_elf("TST-MENU-MARK TST-MENU v0.3.9"))
        k.put(en, _w2a_elf("TST-MENU-MARK TST-MENU v0.4"))
        t = k.tiles()
        ok(k.whole([new, std, zh, en]) and t[new]["id"] == "mv"
           and t[std]["version"] == "0.8" and t[zh]["version"] == "0.3" and t[zh]["id"] != "menu"
           and t[zh]["title"] == "A menu - aMenu_v0.3b1_zh-CN", _KEEP_VERS, k.brief())
    finally:
        k.done()
    k = _Keep(PM)
    kv = PM.known_versions
    try:
        body = [_w2a_elf("TST-MGR-MARK TST-MGR v0.6.%d" % n) for n in (3, 4, 5)]
        sha = [hashlib.sha256(b).hexdigest() for b in body]
        PM.known_versions = lambda root=None: {sha[0]: {"version": "v0.6.3", "from": "x/mgr", "asset": "mgr_v0.6.3.elf"},
                                               sha[1]: {"version": "v0.6.4", "from": "x/other", "asset": "mgr.elf"}}
        for n, nm in enumerate(("before the update.elf", "not this project's.elf", "mgr_v0.6.5.elf")):
            k.put("Payloads/PS5/mgr/" + nm, body[n])
        k.put("Payloads/PS5/mgr/the newest.elf", body[2])
        t = k.tiles()
        ok(k.whole(["Payloads/PS5/mgr/not this project's.elf", "Payloads/PS5/mgr/mgr_v0.6.5.elf"])
           and t["Payloads/PS5/mgr/mgr_v0.6.5.elf"]["id"] == "mgr", _KEEP_KNOWN, k.brief())
    finally:
        PM.known_versions = kv
        k.done()


def _keep_archives(PM):
    """Archives of one app: which is the tile, and what opening an old one over a newer app asks first."""
    k = _Keep(PM)
    try:
        old, new = "Homebrews/PS5/Emu/Emu-5.0.zip", "Homebrews/PS5/Emu/Emu-6.0.zip"
        nb = _keep_zip("PPSA99764", "01.000.000", 1)
        for pad in range(2, 400):                    # the older one's sha256 is the lower one, and it was copied last
            ob = _keep_zip("PPSA99764", "01.000.000", pad)
            if hashlib.sha256(ob).hexdigest() < hashlib.sha256(nb).hexdigest():
                break
        k.put(new, nb, at=1700000000)
        k.put(old, ob, at=1700009000)
        t = k.tiles()
        k2 = [i for i in k.items() if i.get("path") == old]
        ok(list(t) == [new] and t[new]["id"] == "emu" and k2 and k2[0].get("superseded") is True
           and k2[0]["id"] == "emu", "keep: of two archives of one app the newer is the tile", k.brief())
        for p in (old, new):
            os.remove(os.path.join(k.main, *p.split("/")))
        a, b, c = ("Homebrews/PS5/Emu/%s.zip" % n for n in ("first", "second", "other-app"))
        k.put(a, ob, at=1700000000)
        k.put(b, nb, at=1700009000)
        k.put(c, _keep_zip("PPSA00002", "01.000.000"), at=1700000000)
        one = k.whole([b, c])
        os.utime(os.path.join(k.main, *b.split("/")), (1700000000, 1700000000))
        ok(one and k.whole([a, b, c]), "keep: ...and two that nothing can rank both stay", k.brief())
    finally:
        k.done()
    k = _Keep(PM)
    try:
        def boot():
            with io.open(os.path.join(k.main, "Homebrews", "PS5", "Emu", "PPSA99764", "eboot.bin"), "rb") as f:
                return f.read().decode()

        def tile(root=""):
            return next((i for p, i in k.tiles().items() if i.get("shape") == "zip" and p.startswith(root)), {})
        k.put("Homebrews/PS5/Emu/Emu-1.1.zip", _keep_zip("PPSA99764", "01.001.000"))
        first = PM.unpack_zip(k.cfg, tile())
        k.put("Homebrews/PS5/Emu/Emu-1.0.zip", _keep_zip("PPSA99764", "01.000.000"), root=k.other)
        got = [PM.unpack_zip(k.cfg, tile("D:/")) for _n in range(2)]        # (the second may be another window's)
        was = boot()
        got.append(PM.unpack_zip(k.cfg, tile("D:/"), older=True))
        now = boot()
        ok(first[0] and all(not g[0] and g[2].get("needs_confirm") is True and "01.000.000" in g[1]
                            and "01.001.000" in g[1] for g in got[:2]) and was.startswith("boot 01.001") and got[2][0]
           and now.startswith("boot 01.000"), _KEEP_OLDER, repr((first[:2], [g[:2] for g in got], was, now)))
        k.put("Homebrews/PS5/Emu/Emu-1.1.zip", _keep_zip("PPSA99764", "01.001.000", 5))
        PM.unpack_zip(k.cfg, tile(), tag="v1.1")
        upd = PM.unpack_zip(k.cfg, dict(tile("D:/") or {"root_id": "DDDD0001", "path":
                                                       "Homebrews/PS5/Emu/Emu-1.0.zip"}), tag="v1.0")
        ok(upd[0] and boot().startswith("boot 01.000"),
           "keep: ...an Update, which names its release, is never asked", repr(upd[:2]))
    finally:
        k.done()


def _keep_shipped(PM):
    """A row of the catalogue this app ships, when its path holds something else."""
    lite, ng = _w2a_elf("TST-LITE-MARK TST-LITE v1.11"), _w2a_elf("TST-NG-MARK TST-NG v1.02")
    path = "Payloads/PS5/kstuff/kstuff.elf"
    row = dict(_KEEP_CUR["payloads"]["lite"], id="lite", kind="payload", platform="PS5", group="kstuff", shape="elf",
               path=path, file="kstuff.elf", version="1.11", version_from="file", size=len(lite),
               sha256=hashlib.sha256(lite).hexdigest(), have=True, curated_key="lite", identified_by="content")
    k = _Keep(PM, [row])
    try:
        k.put(path, ng)
        rows = dict((i["id"], i) for i in k.items())
        a, b = rows.get("lite") or {}, rows.get("ng") or {}
        ok(b.get("path") == path and b.get("have") is True and a.get("have") is False and a.get("path") == ""
           and a.get("dest_dir") == "Payloads/PS5/kstuff" and PM.local_path(k.cfg, a) is None
           and a.get("version") == "1.11" and a.get("file") == "kstuff.elf", _KEEP_SHIPPED, repr((a, b))[:700])
        baked = PM._own_have(PM.catalog(k.web), k.cfg)["items"][0]
        k.put(path, lite)
        mine = PM._own_have(PM.catalog(k.web), k.cfg)["items"][0]
        ok(baked["have"] is False and baked["path"] == "" and mine["have"] is True and mine["path"] == path,
           "keep: ...also when the folder cannot be read at all", repr((baked, mine))[:500])
        # ONE LENGTH, OTHER BYTES: releases of one project share a length, and so may two projects'
        k.put(path, lite.replace(b"v1.11", b"v1.12"), at=1700000000)
        same = PM._own_have(PM.catalog(k.web), k.cfg)["items"][0]
        ok(same["have"] is False and same["path"] == "" and os.path.getsize(os.path.join(k.main, *path.split("/")))
           == len(lite), "keep: ...and a file of the shipped length with other bytes is not the shipped file",
           repr(same)[:400])

        # THE SECOND SIDE: the file itself is asked before it is sent
        k.put(path, ng)
        con = _C4Console(platform="PS5")
        cst = {"api": 2, "have_x": {}, "pm": {}}
        k.items()
        r = PM.deploy_payload(con, k.cfg, dict(row), cst, tag="v1.11")
        k.put(path, lite)
        applied, real = [], PM.console_apply
        PM.console_apply = lambda *a_, **kw: applied.append(kw) or (200, {"ok": True})
        try:
            r2 = PM.deploy_payload(con, k.cfg, dict(row), cst, tag="v1.11")
        finally:
            PM.console_apply = real
        ok(not r["ok"] and r["error_code"] == "not-the-project" and "Kstuff-NG" in r["message"] and r2["ok"]
           and con.writes == ["/data/pkg-mutant-shop/payloads/kstuff.elf"] and len(applied) == 1,
           "keep: a payload's delivery asks the file, not only the slot", repr((r, r2, con.writes))[:500])
    finally:
        k.done()


def _keep_downloads(PM):
    """What a download may replace or delete: this item's own older copy, proven by what is in it."""
    k = _Keep(PM)
    fetched = []

    def get(it, name, data, digest=True, info=None):
        p = _w2a_put(k.tmp, "net/" + name, data)
        real = PM.fetch_file
        PM.fetch_file = lambda *a, **kw: fetched.append(name) or real(*a, **kw)
        try:
            return PM.download_asset(k.cfg, dict(it), {
                "name": name, "size": len(data), "url": "file:///" + p.replace("\\", "/"),
                "digest": ("sha256:" + hashlib.sha256(data).hexdigest()) if digest else ""}, info=info)
        finally:
            PM.fetch_file = real

    def row(ident, plat="PS5"):
        return next((i for i in k.items() if i["id"] == ident and i["platform"] == plat and not i.get("superseded")), {})

    def names(rel):
        d = os.path.join(k.main, *rel.split("/"))
        return dict((n, io.open(os.path.join(d, n), "rb").read()) for n in sorted(os.listdir(d)))
    try:
        # a stranger that is the folder's only file, so it is the entry's item: kept all the same
        new = _w2a_elf("TST-FTPSRV-MARK 1.17")
        odd = _w2a_elf("klog")
        k.put("Payloads/PS5/ftpsrv/klogsrv_v9.9.elf", odd)
        r = get(row("ftpsrv"), "ftpsrv-ps5.elf", new)
        ok(r[0] and names("Payloads/PS5/ftpsrv") == {"ftpsrv-ps5.elf": new, "klogsrv_v9.9.elf": odd}
           and "klogsrv_v9.9.elf was kept" in r[1] and r[1].startswith("Downloaded ftpsrv-ps5.elf."),
           "keep: an Update deletes nothing but its own older copy", repr((r, sorted(names("Payloads/PS5/ftpsrv")))))
        # ...and what IS its own older copy goes, under any name
        k.put("Payloads/PS5/mgr/mgr_v0.6.3.elf", _w2a_elf("TST-MGR-MARK TST-MGR v0.6.3"))
        k.put("Payloads/PS5/Mine/frames.elf", _w2a_elf("TST-KRAKEN-MARK old"))
        r1 = get(row("mgr"), "mgr_v0.6.5.elf", _w2a_elf("TST-MGR-MARK TST-MGR v0.6.5"))
        r2 = get(row("kraken"), "kraken.elf", _w2a_elf("TST-KRAKEN-MARK new"))
        ok(r1 == (True, "Updated to mgr_v0.6.5.elf.", "0.6.5") and list(names("Payloads/PS5/mgr")) == ["mgr_v0.6.5.elf"]
           and r2[0] and list(names("Payloads/PS5/Mine")) == ["kraken.elf"],
           "keep: an Update still replaces its own older copy, under any name",
           repr((r1, r2, list(names("Payloads/PS5/mgr")), list(names("Payloads/PS5/Mine")))))
        # two projects, one file name
        lite1, lite2 = (_w2a_elf("TST-LITE-MARK TST-LITE v1.1%d" % n) for n in (0, 1))
        ng = _w2a_elf("TST-NG-MARK TST-NG v1.02")
        k.put("Payloads/PS5/kstuff/kstuff-lite.elf", lite1)
        k.put("Payloads/PS5/kstuff/kstuff.elf", ng)
        info = {}
        r = get(row("lite"), "kstuff.elf", lite2, info=info)
        got = names("Payloads/PS5/kstuff")
        li = row("lite")
        again = get(li, "kstuff.elf", _w2a_elf("TST-LITE-MARK TST-LITE v1.12"))
        ok(r[0] and got == {"kstuff (2).elf": lite2, "kstuff.elf": ng} and info.get("name") == "kstuff (2).elf"
           and info.get("kept") == ["kstuff.elf"] and "kstuff.elf was kept" in r[1]
           and li.get("version") == "1.11" and PM.item_stem(li) == "kstuff" and row("ng").get("version") == "1.02"
           and again[0] and sorted(names("Payloads/PS5/kstuff")) == ["kstuff (2).elf", "kstuff.elf"],
           "keep: a download never lands on another project's file", repr((r, sorted(got), li, again))[:600])
        # an archive, which is opened by its release's own name
        theirs = _keep_zip("PPSA00002", "01.000.000")
        z = k.put("Homebrews/PS5/Emu/Emu.zip", theirs)
        del fetched[:]
        offer = dict(_KEEP_CUR["homebrews"]["emu"], id="emu", kind="homebrew", platform="PS5", curated_key="emu",
                     dest_dir="Homebrews/PS5/Emu", path="")
        info = {}
        r = get(offer, "Emu.zip", _keep_zip("PPSA99764", "01.002.000"), info=info)
        was = io.open(z, "rb").read()
        none = list(fetched)
        # (a time of its own: what an archive holds is remembered by its size and time, and both are this length)
        k.put("Homebrews/PS5/Emu/Emu.zip", _keep_zip("PPSA99764", "01.000.000"), at=1700000000)
        r2 = get(offer, "Emu.zip", _keep_zip("PPSA99764", "01.002.000"))
        ok(not r[0] and info.get("code") == "exists" and "Emu.zip" in r[1] and was == theirs and not none and r2[0]
           and io.open(z, "rb").read() == _keep_zip("PPSA99764", "01.002.000"),
           "keep: an archive never lands on another app's, and nothing is fetched to find out",
           repr((r, none, r2)))
        # ...WHILE AN OLDER ARCHIVE OF THIS APP IS ITS OWN OLDER COPY: by the entry's title id, which the closed
        # archive's row does not have, and for an app whose entry says none by the archive that came.
        os.remove(z)
        got = []
        for d, ident, old_, new_, tid in (("Emu", "emu", "Emu-5.0.zip", "Emu-6.0.zip", "PPSA99764"),
                                          ("Emu", "emu", "Emu-6.0.zip", "Emu-6.0.zip", "PPSA99764"),
                                          ("Loose", "loose", "Loose-1.zip", "Loose-2.zip", "PPSA00077")):
            k.put("Homebrews/PS5/%s/%s" % (d, old_), _keep_zip(tid, "01.000.000", 3))
            nb = _keep_zip(tid, "01.000.000", 4)
            r = get(row(ident), new_, nb, digest=False)
            got.append(r[:2] == (True, "Updated to %s." % new_) and names("Homebrews/PS5/" + d) == {new_: nb})
        k.put("Homebrews/PS5/Loose/Loose-2.zip", _keep_zip("PPSA00078", "01.000.000"))
        r = get(row("loose"), "Loose-3.zip", _keep_zip("PPSA00077", "01.000.000", 5))
        got.append(r[0] and sorted(names("Homebrews/PS5/Loose")) == ["Loose-2.zip", "Loose-3.zip"])
        ok(got == [True] * 4, _KEEP_ZIP, repr((got, r)))

        # THE BUILD THIS PC HOLDS
        k.put("Game Mods/PS5/SG/Frames/auto-std.elf", _w2a_elf("TST-MV-MARK TST-MV v0.5 std"))
        rel = {"assets": [{"name": n_} for n_ in ("auto-mv120.elf", "auto-std.elf", "auto-std-ps4.elf", "probe.elf")]}
        held = row("mv")
        ver = {"assets": [{"name": n_} for n_ in ("auto-mv120_v0.8.elf", "auto-std_v0.8.elf")]}
        pick = [(PM.pick_asset(rl, it) or {}).get("name") for rl, it in (
            (rel, held), (ver, held), (rel, dict(held, file="my frames.elf")),
            (rel, dict(_KEEP_CUR["payloads"]["mv"], kind="payload", platform="PS5", offer=True)),
            (rel, dict(held, identified_by="folder")))]
        ok(pick == ["auto-std.elf", "auto-std_v0.8.elf", "auto-mv120.elf", "auto-mv120.elf", "auto-mv120.elf"],
           "keep: an Update takes the build this PC holds - the entry's own is for a first download and a copy "
           "under a name of the user's", repr(pick))
        # A release that holds both consoles' files, one of them without a console in its name (it is the PS5's)
        both = {"assets": [{"name": "dnsd.elf"}, {"name": "dnsd-ps4.elf"}]}
        pick = []
        for plat, nm in (("PS4", "dnsd.elf"), ("PS4", "dnsd (1).elf"), ("PS4", "dnsd-ps4.elf"), ("PS5", "dnsd.elf")):
            p = k.put("Payloads/%s/dns/%s" % (plat, nm), _w2a_elf("TST-DNSD-MARK for a " + plat))
            pick.append((PM.pick_asset(both, row("dns", plat)) or {}).get("name"))
            os.remove(p)
        kv, hsha = PM.known_versions, hashlib.sha256(b"x").hexdigest()
        PM.known_versions = lambda root=None: {hsha: {"version": "0.5", "from": "x/mv", "asset": "auto-std.elf"}}
        try:
            pick.append((PM.pick_asset(rel, dict(held, file="my frames.elf", sha256=hsha)) or {}).get("name"))
            # ...AND THE OTHER WAY ROUND: recorded as another build of this project, it is no older copy of this one
            other = _w2a_elf("TST-MV-MARK TST-MV v0.7 std")
            PM.known_versions = lambda root=None: {hashlib.sha256(other).hexdigest(): {
                "version": "v0.7", "from": "x/mv", "asset": "auto-std_v0.7.elf"}}
            k.put("Game Mods/PS5/SG/Frames/auto-mv120.elf", other)
            os.remove(os.path.join(k.main, "Game Mods", "PS5", "SG", "Frames", "auto-std.elf"))
            pro = _w2a_elf("TST-MV-MARK TST-MV v0.8 pro")
            r = get(dict(row("mv"), file="auto-mv120.elf"), "auto-mv120.elf", pro)
            two = names("Game Mods/PS5/SG/Frames")
        finally:
            PM.known_versions = kv
        ok(pick == ["dnsd-ps4.elf"] * 3 + ["dnsd.elf", "auto-std.elf"], _KEEP_TAG, repr(pick))
        ok(r[0] and two == {"auto-mv120.elf": other, "auto-mv120 (2).elf": pro} and "auto-mv120.elf was kept" in r[1],
           "keep: a file recorded as another build of the project is not this one's older copy",
           repr((r, sorted(two))))
        # (4.0.4, P2) ONE BUILD KEY FOR A DOWNLOAD AND THE CATALOGUE: a pre-release's hash is no build of its own. The copy
        # known-versions records as this project's kraken_v0.9.0.elf IS the older copy of kraken_v0.9.1-pre-8736bec.elf, as
        # _builds already reads the two (one item) - so it goes, and the folder holds one copy. (The WebKit autoloader
        # installer's v0.8.4 was kept beside the release v0.9.1-pre-8736bec that way: "not known to be an older copy".)
        held = io.open(os.path.join(k.main, "Payloads", "PS5", "Mine", "kraken.elf"), "rb").read()
        PM.known_versions = lambda root=None: {hashlib.sha256(held).hexdigest(): {
            "version": "v0.9.0", "from": "x/kraken", "asset": "kraken_v0.9.0.elf"}}
        try:
            pre = _w2a_elf("TST-KRAKEN-MARK the pre-release")
            r = get(row("kraken"), "kraken_v0.9.1-pre-8736bec.elf", pre)
            mine = names("Payloads/PS5/Mine")
            keys = (PM._build_key("webkit-autoloader-installer_v0.9.1-pre-8736bec.elf"),
                    PM._build_key("webkit-autoloader-installer_v0.8.4.elf"),
                    PM._build_key("webkit-autoloader-host_v0.9.1-pre-8736bec.elf"))
        finally:
            PM.known_versions = kv
        ok(r[0] and mine == {"kraken_v0.9.1-pre-8736bec.elf": pre} and "was kept" not in r[1]
           and keys[0] == keys[1] != keys[2],
           "keep: (4.0.4) a pre-release's hash is no build of its own - the copy it proves older is replaced, one copy stays "
           "(and another build of the project is still another build)", repr((r, sorted(mine), keys)))

        # WINDOWS' READ-ONLY ATTRIBUTE
        p = os.path.join(k.main, "Payloads", "PS5", "mgr", "mgr_v0.6.5.elf")
        os.chmod(p, 0o444)
        r = get(row("mgr"), "mgr_v0.6.6.elf", _w2a_elf("TST-MGR-MARK TST-MGR v0.6.6"))
        ok(r[0] and list(names("Payloads/PS5/mgr")) == ["mgr_v0.6.6.elf"],
           "keep: a read-only old copy does not fail an Update", repr((r, list(names("Payloads/PS5/mgr")))))
        rm, ch = os.remove, os.chmod

        def no(path, *a):
            if str(path).endswith(".bak"):
                raise PermissionError(path)
            return rm(path, *a)
        os.remove = no
        try:
            r = get(row("mgr"), "mgr_v0.6.7.elf", _w2a_elf("TST-MGR-MARK TST-MGR v0.6.7"))
        finally:
            os.remove, os.chmod = rm, ch
        ok(r[0] and "could not be removed" in r[1] and "mgr_v0.6.6.elf.bak" in r[1]
           and row("mgr").get("version") == "0.6.7",
           "keep: ...and one Windows will not delete is said, not a failure", repr(r))
    finally:
        k.done()


def _keep_gate(PM):
    """B4 on this PC: what is no payload is not downloaded, not run and not sent - however it got here."""
    import urllib.request as _ur
    bad = {"empty.elf": (b"", "phb_elf_cut"), "page.elf": (b"<html>404</html>", "send_elf_wrong_arch"),
           "plugin.elf": (ELF_HEAD[:16] + b"\x18\xfe" + ELF_HEAD[18:] + b"prx", "send_elf_not_payload"),
           "arm.elf": (ELF_HEAD[:18] + b"\xb7\x00" + ELF_HEAD[20:] + b"arm", "send_elf_wrong_arch")}
    k = _Keep(PM)
    posts, real = [], _ur.urlopen
    try:
        src = [_w2a_put(k.tmp, "net/" + n_, b_) for n_, (b_, _w) in sorted(bad.items())]
        fine = _w2a_put(k.tmp, "net/fine.elf", _w2a_elf("fine"))
        ok([PM._magic_ok(p, os.path.basename(p)) for p in src] == [False] * 4 and PM._magic_ok(fine, "fine.elf")
           and not PM._magic_ok(os.path.join(k.tmp, "nothing.elf"), "nothing.elf"),
           "keep: a download that is no payload is refused whatever its first four bytes are")
        for plat in ("PS4", "PS5"):
            for n_, (b_, _w) in bad.items():
                k.put("Payloads/%s/Odd/%s" % (plat, n_), b_)
        k.put("Payloads/PS4/Fine/fine.elf", _w2a_elf("fine"))
        k.put("Game Mods/PS5/SG/plugin.elf", bad["plugin.elf"][0])
        t = k.tiles()
        rows = [(i, bad[os.path.basename(p)][1]) for p, i in t.items() if os.path.basename(p) in bad]
        ok(len(rows) == 9 and all(i.get("runnable") is False and i.get("why_not") == w and i["have"] is True for i, w in rows)
           and (t.get("Payloads/PS4/Fine/fine.elf") or {}).get("runnable") is None and len(t) == 10,
           "keep: an .elf no console can start is listed, says why and is not run", k.brief())

        def _open(req, timeout=0):
            posts.append(getattr(req, "full_url", req))
            raise OSError("no network in a test")
        _ur.urlopen = _open
        sent, put = [], []
        for i, _why in rows:
            if i["platform"] == "PS4":
                sent.append(PM.send_ps4("10.255.0.7", k.cfg, i))
            con = _C4Console(platform=i["platform"])
            r = PM.deploy_payload(con, k.cfg, i, {"api": 2, "have_x": {}, "pm": {}, "gh": {}})
            put.append((r["ok"], r["error_code"], con.writes))
        none = list(posts)
        PM.send_ps4("10.255.0.7", k.cfg, t["Payloads/PS4/Fine/fine.elf"])
        ok(len(sent) == 4 and not any(s[0] for s in sent) and not none and len(posts) == 1
           and put == [(False, "not-a-payload", [])] * 9
           and "This is a plugin, not a payload." in [s[1] for s in sent], _KEEP_GATE, repr((sent, put[:2], none, posts)))
    finally:
        _ur.urlopen = real
        k.done()


def _keep_mirror(PM):
    """Where the PS5's own copy of a payload is written."""
    k = _Keep(PM)
    try:
        got = []
        for p, text in (("kstuff/kstuff (2).elf", "TST-LITE-MARK TST-LITE v1.11"), ("Tools/my tool (3).elf", "a tool")):
            k.put("Payloads/PS5/" + p, _w2a_elf(text))
            con = _C4Console(platform="PS5")
            r = PM.send_ps5(con, k.cfg, k.tiles()["Payloads/PS5/" + p])
            got.append((r[0], [w.rsplit("/", 1)[1] for w in con.writes if w.startswith(PM.CONSOLE_PAYLOAD_DIR + "/")]))
        ok(got == [(True, ["kstuff.elf"]), (True, ["my tool (3).elf"])],
           "keep: a second copy's bytes refresh the payload the console starts, under its own name", repr(got))
    finally:
        k.done()


def _keep_locked(PM):
    """A file another program holds open."""
    k = _Keep(PM)
    try:
        rels = {"Payloads/PS5/Other/other.elf": _w2a_elf("other"), "Payloads/PS4/Dbg/dbg.bin": _c4_raw("TST-DBG-MARK"),
                "Homebrews/PS4/App/app.pkg": _w2a_pb().cnt(title="App", title_id="APPX00009"),
                "Homebrews/PS5/Emu/emu.zip": _keep_zip("PPSA99764", "01.000.000"),
                "Game Mods/PS5/SG/menu.elf": _w2a_elf("menu")}
        for p, b in rels.items():
            k.put(p, b)
        want = set(rels)
        bad, again, gone, looks, real = [], [], [], [], PM._scan_root

        def look(*a, **kw):
            looks.append(1)
            return real(*a, **kw)
        PM._scan_root = look
        for rel in sorted(rels):
            p = os.path.join(k.main, *rel.split("/"))
            for m in (PM._sha_memo, PM._row_memo):
                m.clear()
            PM._live.update(sig=None, cat=None)
            lock = _keep_lock(p)
            try:
                one, sig1 = set(k.tiles()), PM.live_catalog(k.cfg, k.web)[1]
                del looks[:]
                k.items()
                if looks or PM.live_catalog(k.cfg, k.web)[1] != sig1:
                    again.append((rel, len(looks)))
            finally:
                lock()
            two, sig2 = set(k.tiles()), PM.live_catalog(k.cfg, k.web)[1]
            if one != want - {rel} or two != want or sig1 == sig2:
                bad.append((rel, sorted(one), sorted(two), sig1 == sig2))
            # ...AND A FILE THE LAST LOOK HAD READ stays what it was: nothing about it has changed
            was = k.tiles().get(rel)
            PM._live.update(sig=None, cat=None)
            lock = _keep_lock(p)
            try:
                now, sig3 = k.tiles(), PM.live_catalog(k.cfg, k.web)[1]
                os.utime(os.path.dirname(p))
                PM._live.update(sig=None, cat=None)
                if set(now) != want or now.get(rel) != was or sig3 != sig2 or k.tiles().get(rel) != was:
                    gone.append((rel, sorted(now), now.get(rel) == was, sig3 == sig2))
            finally:
                lock()
        ok(not bad, _KEEP_LOCK + " - and it is there at the next look", repr(bad)[:600])
        ok(not again, _KEEP_HELD, repr(again))
        ok(not gone, "keep: ...and a file that was read before keeps its tile while it is held", repr(gone)[:600])
        # (a file that is written meanwhile is not the one that was read)
        p = os.path.join(k.main, *"Payloads/PS5/Other/other.elf".split("/"))
        k.put("Payloads/PS5/Other/other.elf", _w2a_elf("other, and more of it"))
        lock = _keep_lock(p)
        try:
            t = set(k.tiles())
        finally:
            lock()
        ok(t == want - {"Payloads/PS5/Other/other.elf"}, "keep: ...but not one that has changed since", repr(sorted(t)))
    finally:
        k.done()


def _keep_lock(path):
    """Hold `path` so that nothing else can read it; returns the function that lets go."""
    if os.name != "nt":
        os.chmod(path, 0)
        return lambda: os.chmod(path, 0o644)
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.restype = wintypes.HANDLE
    k32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD,
                                wintypes.DWORD, wintypes.HANDLE]
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    h = k32.CreateFileW(path, 0xC0000000, 0, None, 3, 0x80, None)            # read and write, shared with nobody
    if h == wintypes.HANDLE(-1).value:
        raise OSError("could not hold %s" % path)
    return lambda: k32.CloseHandle(h)


def _keep_ps4_bin(PM):
    """A .bin payload and a PS4 whose shop reads .elf names only."""
    k = _Keep(PM)
    saved = (PM.console_record, PM.console_apply)
    PM.console_record = lambda *a, **kw: True
    PM.console_apply = lambda *a, **kw: (200, {"ok": True})
    try:
        k.put("Payloads/PS4/Dbg/dbg-ng.bin", _c4_raw("TST-DBG-MARK TST-DBG v1.3"))
        it = k.tiles().get("Payloads/PS4/Dbg/dbg-ng.bin") or {}
        new = {"api": 2, "have_x": {}, "gh": {}, "version": "4.0.0"}
        held = dict(new, version="3.99.5", have_x={"dbg-ng": {"f": "dbg-ng.bin", "sha": "ab" * 32}})
        got = []
        for cst in (dict(new, version="3.99.5"), {"api": 0}, new, dict(new, version="4.0.1"), dict(new, version=""), held):
            con = _C4Console()
            con.name = "Living room"
            r = PM.deploy_payload(con, k.cfg, it, cst, tag="1.3")
            got.append((r["ok"], r["error_code"], len(con.writes)))
        s = PM.deploy_payload(con, k.cfg, it, dict(new, version="3.99.5"))["steps"][0]
        ok(got == [(False, "need-shop-update", 0)] * 2 + [(True, "", 3)] * 4 and s.get("state") == "skipped"
           and s.get("say") == "phb_upd_need_shop_update" and s.get("args") == {"console": "Living room"}
           and s.get("msg") == "Update PKG MUTANT SHOP on the Living room first - the one there cannot do this",
           "keep: a .bin goes to no PS4 whose shop cannot list one", repr((got, s)))
    finally:
        PM.console_record, PM.console_apply = saved
        k.done()


def keep_checks(PM):
    """Every check of this block, on module PM (the real payloads, or an in-memory perturbed copy)."""
    for part in (_keep_tiles, _keep_item, _keep_archives, _keep_shipped, _keep_downloads, _keep_gate, _keep_mirror,
                 _keep_locked, _keep_ps4_bin):
        part(PM)


# (label, the exact text of companion/payloads.py - or several -, its broken replacement, the check that goes red, part)
_KEEP_PERTURBATIONS = (
    ("every unmarked file of a folder takes the folder's id",
     ("        if not carried and (alone or (needle and needle in name.lower())):\n",
      "    if it.get(\"runnable\") is False:\n        return None\n    if it.get(\"kind\") == \"payload\":\n"
      "        if it.get(\"ours\"):\n"),
     ("        if not carried:\n",
      "    if it.get(\"kind\") == \"payload\":\n        return (\"id\", it.get(\"id\"))\n"
      "        if it.get(\"ours\"):\n"),
     "keep: four tools in one folder are four tiles that can be sent", _keep_tiles),
    ("the mods of one item folder are one item", "        if len(stems) > 1 or (c is not None and carried):\n",
     "        if False:\n", "keep: three mods in one item folder are three tiles", _keep_tiles),
    ("a frame rate at the end of a name is a version",
     "(?:v\\d+(?:\\.\\d+)*|\\d+(?:\\.\\d+)+)[a-z0-9]*(?=(?:[ ._-]ps[45])?$)\"",
     "v?\\d+(?:\\.\\d+)*[a-z0-9]*$\"",
     "keep: 30, 60 and 120 fps builds are three mods, and two versions of one are one", _keep_tiles),
    ("two mods are one whether or not they state a version",
     "if it.get(\"_mod\") and it[\"_mod\"][3] else None\n",
     "if it.get(\"_mod\") else None\n",
     _KEEP_MOD2, _keep_tiles),
    ("two mods of one version and other bytes are one",
     "                 and (len(zips) == len(its) or it.get(\"_mod\")))\n",
     "                 and len(zips) == len(its))\n",
     _KEEP_MOD2, _keep_tiles),
    ("a name with no Latin letter has no id",
     "    return out or ((\"x\" + hashlib.sha1(raw.encode(\"utf-8\", \"replace\")).hexdigest()[:8]) if raw else \"\")\n",
     "    return out\n", "keep: folders named in another script are items of their own", _keep_tiles),
    ("two different things may share one id", "            it[\"id\"] = _own_id(it, used)\n", "",
     "keep: a homebrew and a payload whose folders share a name are two tiles", _keep_tiles),
    ("a package is its title id whatever its kind",
     "    return (\"pkg\", tid, cat, str(it.get(\"content_id\") or \"\") if cat.startswith(\"ac\") else \"\")\n",
     "    return (\"pkg\", tid)\n",
     "keep: a title's base and its update are two tiles, two builds of the base are one", _keep_tiles),
    ("two files of one name on two drives are one item", "            keys.append(base + (\"bytes\", it[\"sha256\"], ",
     "            keys.append(base + (\"bytes\", \"\", ",
     "keep: the same name on another drive is the same item only with the same bytes", _keep_tiles),
    ("a stranger wears the entry its folder is named after",
     "        r[\"id\"], r[\"title\"] = _own_id(r, taken), os.path.splitext(name)[0]\n        if c is not None:\n",
     "        r[\"id\"], r[\"title\"] = _own_id(r, taken), os.path.splitext(name)[0]\n        if False:\n",
     "keep: a stranger beside the real file is never the entry", _keep_item),
    ("the entry stays on a stranger another drive's file proved wrong",
     "            if same and proven and it.get(\"kind\") == \"payload\" and it.get(\"identified_by\") != \"content\":\n",
     "            if False:\n",
     "keep: ...nor when the real file is on another drive", _keep_item),
    ("an .elf that is empty or cut is read for its marker",
     "            why = elf_fault(p)\n            # OURS BY", "            why = \"\"\n            # OURS BY",
     _KEEP_CUT, _keep_item),
    ("the cut test only reads the header", "    return \"cut\" if need > size else \"\"\n", "    return \"\"\n",
     _KEEP_CUT, _keep_item),
    ("our own build is asked for its markers like any file", "    if m:\n        return OURS_ID, ",
     "    if False:\n        return OURS_ID, ", _KEEP_OURS, _keep_item),
    ("a renamed copy of our own build keeps the name it was given",
     "                \"file\": mine or (plain_name(name) if det else name), ",
     "                \"file\": plain_name(name) if det else name, ", _KEEP_OURS, _keep_item),
    ("marker_winner forgets our own entry",
     "        if len(rest) >= OURS_CARRIES:\n            return mine[0], \"ours\"\n", "", _KEEP_RULE, _keep_item),
    ("a file that only names this app is it", "        hits = rest  ", "        hits = hits  ", _KEEP_RULE, _keep_item),
    ("a stranger in the folder of our own entry is our build",
     " or bool((c or {}).get(\"ours\"))\n",
     "\n",
     "keep: a stranger alone in the folder of our own entry is not our build", _keep_item),
    ("our own build is the console's whose folder it lies in",
     "    m = OURS_BOOT_RE.search(body)\n",
     "    m = None\n",
     _KEEP_OURS4, _keep_item),
    ("our own build is sent without a look at its bytes",
     "    elif it.get(\"ours\") and it.get(\"platform\"):\n",
     "    elif False:\n",
     _KEEP_OURS5, _keep_item),
    ("the other console's build of ours is an older copy of this one",
     "    return bool(ours_version(path)) and ours_console(path) in (\"\", str(plat or \"\").upper())\n",
     "    return bool(ours_version(path))\n",
     _KEEP_OURS5, _keep_item),
    ("the other console's build is the item", "    _mark_other_console(rows, path, curated)\n", "",
     "keep: the other console's build is never the item, says so, and is not sent", _keep_item),
    ("a renamed copy is not looked up by its bytes",
     "        pub = ((known or {}).get(str(sha or \"\")) or {}).get(\"asset\")\n", "        pub = \"\"\n",
     "keep: a renamed copy of the other console's build is known by its sha256", _keep_item),
    ("a name with the other console in it is enough",
     "        theirs = named or (seen[1] if seen else identify_elf(path, pays, other)[0])\n", "        theirs = True\n",
     "keep: a tool of the user's own with a console in its name stays sendable", _keep_item),
    ("the start code is not read", "(seen[0] if seen else elf_console(path, sha)) or (", "(", _KEEP_SAYS, _keep_item),
    ("a file that holds both lines is the first one's",
     "        con = _only(c for c, line in SDK_LINES.items() if line in body) if body[:4] == b\"\\x7fELF\" else \"\"\n",
     "        con = next((c for c, line in SDK_LINES.items() if line in body), \"\") if body[:4] == b\"\\x7fELF\" else \"\"\n",
     _KEEP_SAYS, _keep_item),
    ("a raw .bin is told by an SDK's line", " if body[:4] == b\"\\x7fELF\" else \"\"\n        if sha:\n", "\n        if sha:\n",
     _KEEP_SAYS, _keep_item),
    ("only a name or a start code says it, never the one entry", "        if says == plat or (named and not says):\n",
     "        if says == plat or not says:\n", _KEEP_SAYS, _keep_item),
    ("what a file is called beats the name it was published under", "(\"\" if pub else named_console(name))",
     "named_console(name)", _KEEP_SAID, _keep_item),
    ("a file's console is asked again while it is held", "    con = _sdk_memo.get(sha) if sha else None\n", "    con = None\n",
     "keep: ...read once for each file, so one that is held open is still that console's", _keep_item),
    ("two builds of one release are one item", "            return (\"is\", str(it.get(\"id\") or \"\"), build)\n",
     "            return (\"is\", str(it.get(\"id\") or \"\"))\n", _KEEP_BUILDS, _keep_item),
    ("the entry's asset does not decide whose id it is",
     "            0 if entry and build(name) == build(entry + \".elf\") else 1 if asset and asset in name else 2,\n", "",
     _KEEP_BUILDS, _keep_item),
    ("another build that is older is an older copy",
     ("            return (\"is\", str(it.get(\"id\") or \"\"), build)\n",
      "                 and (len(zips) == len(its) or it.get(\"_mod\")))\n"),
     ("            return (\"is\", str(it.get(\"id\") or \"\"))\n",
      "                 and (len(zips) == len(its) or it.get(\"_mod\") or _builds([it, best])[id(it)]\n                      != _builds([it, best])[id(best)]))\n"),
     _KEEP_VERS, _keep_item),
    ("a release candidate is another build",
     "r\"(?:[ ._-](?:alpha|beta|rc|pre|preview|fix|hotfix)\\d*(?=$|[ ._-]))*\"",
     "r\"\"",
     _KEEP_VERS, _keep_item),
    ("the name a project published the bytes under is not asked",
     "            name = str(rec[\"asset\"])\n",
     "            pass\n",
     _KEEP_KNOWN, _keep_item),
    ("the same bytes are as many builds as they have names",
     "        out.update((id(it), one) for it in same)\n",
     "        pass\n",
     _KEEP_KNOWN, _keep_item),
    ("of two archives the sha256 decides",
     ("        ranks = [(v, int(it.get(\"_mtime\") or 0)) for v, it in zip(nums, its)]\n",
      "                 and (len(zips) == len(its) or it.get(\"_mod\")))\n"),
     ("        ranks = [((), 0)] * len(its)\n", "                 and it.get(\"_mod\"))\n"),
     "keep: of two archives of one app the newer is the tile", _keep_archives),
    ("archives nothing can rank are folded", "                 and (len(zips) == len(its) or it.get(\"_mod\")))\n",
     "                 and it.get(\"_mod\"))\n", "keep: ...and two that nothing can rank both stay", _keep_archives),
    ("a shipped row is held because a file has its name",
     ("    if str(it.get(\"path\") or \"\").lower() in others:\n", "    return same, not same\n"),
     ("    if False:\n", "    return True, False\n"), _KEEP_SHIPPED, _keep_shipped),
    ("a shipped row keeps the path something else lies at",
     "        it[\"dest_dir\"], it[\"path\"] = str(it.get(\"path\") or \"\").rpartition(\"/\")[0], \"\"\n", "        pass\n",
     _KEEP_SHIPPED, _keep_shipped),
    ("with no folder to read a name is enough", "            _shipped_have(cfg, it)\n        out.append(it)\n",
     "            it[\"have\"] = local_path(cfg, it) is not None\n        out.append(it)\n",
     "keep: ...also when the folder cannot be read at all", _keep_shipped),
    ("a shipped row is held by a file of its length",
     "                    and (not sha or sha256_cached(p) == sha))\n",
     "                    )\n",
     "keep: ...and a file of the shipped length with other bytes is not the shipped file", _keep_shipped),
    ("the file about to be sent is not asked whose it is",
     "    other = \"\" if no else wrong_project(item, path, fam)\n", "    other = \"\"\n",
     "keep: a payload's delivery asks the file, not only the slot", _keep_shipped),
    ("the item's present file is replaced whatever it is",
     "            (olds if extra or own_copy(item, p, part, relname) else kept).append(p)\n",
     "            (olds if extra or p == src or own_copy(item, p, part, relname) else kept).append(p)\n",
     "keep: an Update deletes nothing but its own older copy", _keep_downloads),
    ("a file with the download's name is replaced",
     "            (olds if extra or own_copy(item, p, part, relname) else kept).append(p)\n",
     "            (olds if extra or p == dest or own_copy(item, p, part, relname) else kept).append(p)\n",
     "keep: a download never lands on another project's file", _keep_downloads),
    ("the marker proves nothing", "        return identify_elf(path, table, it.get(\"platform\"))[0] == key\n",
     "        return False\n", "keep: an Update still replaces its own older copy, under any name", _keep_downloads),
    ("an archive is put over another app's",
     "            and not own_copy(item, dest, new_name=relname, digest=asset.get(\"digest\"))):\n",
     "            and False):\n",
     "keep: an archive never lands on another app's, and nothing is fetched to find out", _keep_downloads),
    ("an archive's app is asked of its row alone",
     "        return bool(app) and app in (_entry_tid(it), zip_app(new)[0] if new else \"\")\n",
     "        return bool(app) and app == str(it.get(\"title_id\") or \"\")\n",
     _KEEP_ZIP, _keep_downloads),
    ("the archive that came is not asked which app it is",
     "app in (_entry_tid(it), zip_app(new)[0] if new else \"\")\n",
     "app == _entry_tid(it)\n",
     _KEEP_ZIP, _keep_downloads),
    ("an Update takes the entry's build over the held one", "    if same is not None:\n        return same\n", "",
     "keep: an Update takes the build this PC holds", _keep_downloads),
    ("an Update takes the other console's file of the held name",
     "    if any(needle in low and _names_console(low, plat) for low, _a in pool):\n",
     "    if False:\n",
     _KEEP_TAG, _keep_downloads),
    ("a renamed build is not known by its bytes",
     "        held = str(rec[\"asset\"]).lower()\n",
     "        pass\n",
     _KEEP_TAG, _keep_downloads),
    ("a recorded file of another build is replaced",
     "                or _build_key(rec[\"asset\"]) == _build_key(new_name))\n",
     "                or True)\n",
     "keep: a file recorded as another build of the project is not this one's older copy", _keep_downloads),
    # 4.0.4 (P2): own_copy's build key without the pre-release cut (_build_stem again, as before 4.0.4)
    ("own_copy reads a pre-release's hash as a build",
     "                or _build_key(rec[\"asset\"]) == _build_key(new_name))\n",
     "                or _build_stem(rec[\"asset\"]) == _build_stem(new_name))\n",
     "keep: (4.0.4) a pre-release's hash is no build of its own", _keep_downloads),
    ("the build key cuts no pre-release's hash",
     "    cut = _PRE_HASH_RE.sub(r\"\\1\", base)\n",
     "    cut = base\n",
     "keep: (4.0.4) a pre-release's hash is no build of its own", _keep_downloads),
    ("a read-only old copy fails an Update that worked",
     "            os.chmod(path, stat.S_IWRITE)\n            os.remove(path)\n", "            return False\n",
     "keep: a read-only old copy does not fail an Update", _keep_downloads),
    ("what cannot be removed fails an Update that worked",
     "    newname = os.path.basename(dest)\n    more = ",
     "    if stuck:\n        return False, \"Could not replace the old file (PermissionError).\", \"\"\n"
     "    newname = os.path.basename(dest)\n    more = ",
     "keep: ...and one Windows will not delete is said, not a failure", _keep_downloads),
    ("an .elf is four bytes", "    if ext == \".elf\":\n        # FOUR BYTES", "    if False:\n        # FOUR BYTES",
     "keep: a download that is no payload is refused whatever its first four bytes are", _keep_gate),
    ("an .elf the gate refuses is listed as runnable", "    return {\"runnable\": False, \"why_not\": ELF_FAULTS[why][0]}\n",
     "    return {\"why_not\": ELF_FAULTS[why][0]}\n",
     "keep: an .elf no console can start is listed, says why and is not run", _keep_gate),
    ("GoldHEN's loader is handed any .elf", "    why = elf_refusal(item, src, body)\n", "    why = \"\"\n",
     _KEEP_GATE, _keep_gate),
    ("a delivery does not look at the file", "    no, code = elf_refusal(item, path), \"not-a-payload\"\n",
     "    no, code = \"\", \"not-a-payload\"\n", _KEEP_GATE, _keep_gate),
    ("the console's own copy is named after the file on this PC",
     "(item_stem(item) or proc_stem(plain_name(os.path.basename(src)))) + ",
     "proc_stem(os.path.basename(src)) + ",
     "keep: a second copy's bytes refresh the payload the console starts, under its own name", _keep_mirror),
    ("one file that cannot be read ends the scan", "        _unread(path, e)\n        return []\n", "        raise\n",
     _KEEP_LOCK, _keep_locked),
    ("a look with something missing is kept", "    if unread:\n        # A FILE COULD NOT BE READ",
     "    if False:\n        # A FILE COULD NOT BE READ", _KEEP_LOCK, _keep_locked),
    ("the folder is read again at every look while a file is held",
     "    if last is not None and held and ",
     "    if False and ",
     _KEEP_HELD, _keep_locked),
    ("a held file leaves the panel though it was read before",
     "        if hit and hit[0] == sig:\n            return copy.deepcopy(hit[1])\n",
     "        hit = None\n",
     "keep: ...and a file that was read before keeps its tile while it is held", _keep_locked),
    ("a held file is what it was, changed or not",
     "        if hit and hit[0] == sig:\n            return copy.deepcopy(hit[1])\n",
     "        if hit:\n            return copy.deepcopy(hit[1])\n",
     "keep: ...but not one that has changed since", _keep_locked),
    ("an older archive opens over a newer app", "        if two:\n            plan[\"needs_confirm\"] = True\n",
     "        if False:\n            plan[\"needs_confirm\"] = True\n", _KEEP_OLDER, _keep_archives),
    ("a second press is taken for a yes", "        if two:\n            plan[\"needs_confirm\"] = True\n",
     "        if two and src not in _tie_said:\n            _tie_said.add(src)\n            plan[\"needs_confirm\"] = True\n",
     _KEEP_OLDER, _keep_archives),
    ("a yes to the older archive is not heard", "    if plan[\"kind\"] == \"app\" and not (tag or sha or older):\n",
     "    if plan[\"kind\"] == \"app\" and not (tag or sha):\n", _KEEP_OLDER, _keep_archives),
    ("a .bin is sent to a PS4 that cannot list it", "    if not ps4_lists_bin(cst):\n", "    if False:\n",
     "keep: a .bin goes to no PS4 whose shop cannot list one", _keep_ps4_bin),
)


def perturb_keep():
    """Each perturbation on an in-memory copy of companion/payloads.py: its named check goes red."""
    global fails, n
    path = os.path.join(ROOT, "companion", "payloads.py")
    src = io.open(path, encoding="utf-8").read()
    only = [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--only=")]
    bad, saved, sink = [], (fails, n), io.StringIO()
    for label, old, new, check, part in _KEEP_PERTURBATIONS:
        if only and not any(o in label for o in only):
            continue
        pairs = list(zip(old, new)) if isinstance(old, tuple) else [(old, new)]
        cnts = [src.count(o) for o, _nw in pairs]
        if cnts != [1] * len(pairs):
            bad.append("%s: the replacement matched %r times (each must match once)" % (label, cnts))
            print("  %-76s NOT APPLIED %r" % (label[:76], cnts))
            continue
        psrc = src
        for o, nw in pairs:
            psrc = psrc.replace(o, nw)
        mod = types.ModuleType("payloads_keep")
        mod.__file__ = path
        fails, n = [], 0
        out, sys.stdout = sys.stdout, sink
        try:
            exec(compile(psrc, path, "exec"), mod.__dict__)
            part(mod)
        except Exception as e:                                           # noqa: BLE001
            fails.append("raised %r" % e)
        finally:
            sys.stdout = out
        red = [f for f in fails if check in f]
        print("  %-76s %s (%d red)" % (label[:76], "RED" if red else "STILL GREEN", len(fails)))
        if not red:
            bad.append("%s: '%s' did not go red (%s)" % (label, check, "; ".join(fails[:3])[:600]))
    fails, n = [], 0
    keep_checks(P)
    clean, (fails, n) = list(fails), saved
    if clean:
        bad.append("the real module is not green: %s" % "; ".join(clean[:5]))
    own = io.open(os.path.abspath(__file__), encoding="utf-8").read()
    blk = own.split("_KEEP_CUR = {", 1)[0].rsplit("# 4.0.0 NOTHING THE USER HAS DISAPPEARS", 1)[-1]
    said = [x[len("# PERTURBED: "):].split(" -> ") for x in blk.splitlines() if x.startswith("# PERTURBED: ")]
    if [x[0] for x in said] != [p_[0] for p_ in _KEEP_PERTURBATIONS] or [
            s_ for s_, p_ in zip(said, _KEEP_PERTURBATIONS) if len(s_) != 2 or s_[1] != p_[3]]:
        bad.append("the '# PERTURBED:' lines of this block are not its perturbations: %r" % [
            (s_, p_[0]) for s_, p_ in zip(said, _KEEP_PERTURBATIONS) if s_ != [p_[0], p_[3]]][:2])
    print("perturb (nothing the user has disappears): %s (%d perturbations)" % ("FAIL" if bad else "OK",
                                                                              len(_KEEP_PERTURBATIONS)))
    for b_ in bad:
        print("   %s" % b_)
    return 1 if bad else 0


# THE GATES OF main() THAT 4.0.0's CATALOGUE CHANGED (each is marked REWRITTEN 4.0.0 where it stands). They read the
# catalogue, the generated headers and the shared rows, so each was watched red in a copy of the tree with
# its own catalogue and headers made again after the edit - the copy without an edit is green.
# PERTURBED: the WebKit installer back in the jailbreak layer (curated.json) -> the jailbreak-layer payloads are marked, and the WebKit installer is not one of them | ...which an Update runs once and nothing ever restarts
# PERTURBED: PSBox's PS4 build without own_numbers (curated.json) -> own_numbers is set for the RArch cores, Itemzflow, XCloud4, OneFamily, Android TV, Apollo and PSBox's PS4 build only | ...and the catalogue carries it on every one of their rows
# PERTURBED: PSFlyCast major.minor again (curated.json) -> param_is_tag is set where a release's param.json was read and lined up with its tag | PC5, PSP5 and PS5-Xplorer follow their tags in all three numbers
# PERTURBED: Playden's number read whole again (curated.json, param_is_tag true) -> PC5, PSP5 and PS5-Xplorer follow their tags in all three numbers
# PERTURBED: XPSemu's helper declared again (curated.json) -> XPSemu asks for no helper any more
# PERTURBED: a game payload without its guard (curated.json) -> game_guard is set on exactly the infrastructure entries and the game payloads | ...and the game guard is set on exactly the game-guard set and the game items, on both consoles
# PERTURBED: Payload Manager staged like any other (curated.json) -> ...OmniPad and ps4mount manual, kstuff staged, ShadowMountPlus guarded, PS5SX2's helper a helper, Payload Manager 'u'
# PERTURBED: Kraken Mount's one length not said (curated.json) -> same_size is set on the projects whose releases share one length
# PERTURBED: MihawkOS without its folder (curated.json) -> app_root is used by Playden and MihawkOS only
# PERTURBED: BrowserPS5's installer restarted by an Update (curated.json) -> an installer payload is staged or run once, and never restarted | on_update is written where the contract writes it, and nowhere else
# PERTURBED: a PS5 row of shape "bin" in the catalogue -> a raw .bin is a PS4 payload, and a scanned one says whether it may be run
# PERTURBED: a program that updates itself has nothing to say (payloads.restart_next) -> D6: a program that updates itself switches at the next boot
# PERTURBED: a .bin's extension kept (payloads.proc_stem) -> E5: a .bin's stem is its .elf's on the PC, the page and the PS4
# PERTURBED: file_as not read (payloads.item_stem) -> E5: an item's stem is the name it lands under
# PERTURBED: a local-only row without its file's name (payloads._offer_row) -> leonidaloader either has an upstream or says it has none
# PERTURBED: no section on a row (payloads._catalog_items) -> F1: every row of the catalogue carries its section
# PERTURBED: a raw .bin for a PS5 called "not a payload" (server.add_refusal_for) -> F6 add: firmware, a Windows program, archives, a plugin
# PERTURBED: NoUpdate missing from the NEVER list (payloads.py) -> the companion carries the contract's three literal lists
# PERTURBED: the WebKit installer's character unknown (sync_payload_bins.py) -> ...each PAYLOAD_POLICY row is {stem, proc, jb, helper, guard, r|s|m|o|u}
# PERTURBED: a local-only row expected, and a re-published row's reason (update_rows_cases.json) -> PC lane, shared case local-only-no-row | PC lane, shared case republished-nanodns-ps4-pc | the shared cases cover an item with no upstream | the shared cases cover a tag re-published with other bytes
# PERTURBED: stable_only ignored (payloads.upstream_lanes) -> PC lane, shared case (every stable_only row with older releases)
# PERTURBED: PS5-Xplorer without same_size (curated.json) -> same_size is set on the projects whose releases share one length
# PERTURBED: _console_have_v2 keeps the checksum of a note the installed number has outranked -> api:2 case wineps4-api2-newer-by-hand
# PERTURBED: ...and drops the checksum of every note -> api:2 case rarch-api2-note-without-a-name
# PERTURBED: is_that_release without its pre-release rule -> shared case playden-patch-beta-then-final
# PERTURBED: ...without its same-release rule -> api:2 case playden-api2-republished
# PERTURBED: the row keeps an older note's checksum -> api:2 case playden-api2-updated-itself-to-patch-unhashed
# PERTURBED: stable_release keeps no days -> shared case onionhen-undated-nightly-no-downgrade
# PERTURBED: held_day reads no day in a name -> shared case onionhen-nightly-then-numbered
# PERTURBED: day_rank always answers 1 -> shared case onionhen-nightly-no-downgrade
# PERTURBED: the rows of the catalogue's 2026-12-02 additions with one fact undone in update_rows_cases.json, each red on the PC lane and on the page's (tools/test_update_rows.py): OnionHEN without stable_only -> shared case onionhen-v090-only-nightlies-newer | Playden without stable_only -> playden-v0120-only-betas-newer | Playden with param_is_tag true -> playden-beta-then-final, playden-api2-beta-then-final | PS5-Xplorer without param_is_tag -> ps5xplorer-api2-same, ps5xplorer-api2-behind | Apollo without own_numbers -> apollo-own-number-no-note | Android TV 13 without stable_only -> androidtv13-not-the-16-release | Android TV 13 with the needle "Android-TV-for-PS4" -> androidtv13-never-the-16-package
def main():
    import io as _io2
    cat = json.load(io.open(CAT, encoding="utf-8"))
    items = cat["items"]
    ok(len(items) >= 10, "the catalogue has entries", "%d" % len(items))

    # ---- identity ------------------------------------------------------------------------------
    for it in items:
        ok(it.get("id"), "every item has an id", str(it)[:80])
        ok(it.get("platform") in ("PS4", "PS5"), "every item names a platform", it.get("id"))
        ok(it.get("kind") in ("payload", "homebrew"), "every item names a kind", it.get("id"))
        # "file" (3.99): something written to one fixed console path under an exact name, neither
        # run nor installed nor opened - see `place` in curated.json's _README.
        # "bin" (4.0.0, CONTRACT E5): a raw PS4 payload - never an archive, never on a PS5.
        ok(it.get("shape") in ("elf", "pkg", "folder", "zip", "file", "bin"), "every item names a shape",
           it.get("id"))
        if it.get("shape") == "bin":
            ok(it.get("kind") == "payload" and it.get("platform") == "PS4"
               and (it.get("offer") or it.get("runnable") in (True, False)),
               "a raw .bin is a PS4 payload, and a scanned one says whether it may be run", it.get("id"))
        if it.get("shape") == "file":
            ok(bool(it.get("place")), "a placed file says where it is placed", it.get("id"))
        if it.get("shape") == "zip":
            ok(it.get("kind") == "homebrew", "only a homebrew is ever an archive", it.get("id"))

    # ---- THE PLATFORM COMES FROM THE FOLDER, NOT FROM A FILENAME -------------------------------
    # A PS5 package handed to a PS4 comes back refused once per press, with the PS4 blamed for it.
    ps4 = [i["id"] for i in items if i["platform"] == "PS4"]
    ps5 = [i["id"] for i in items if i["platform"] == "PS5"]
    # THE FOLDER IS THE RULE, AND THE OWNER MOVES THINGS. FPKGi was PS5-only until the owner split
    # their "PKGI PS4-PS5" folder into one per console, at which point it correctly became
    # available on both - so pinning THAT item as single-platform was pinning a decision that is
    # theirs to change. These two are single-platform by what they are: PS4-Xplorer is a PS4
    # package and the Internet Browser is a PS5 one.
    ok("LAPY20009" in ps4, "the PS4-only homebrew is on the PS4 side")
    ok("LAPY20009" not in ps5, "...and is not offered to the PS5")
    ok("MOUU12023" in ps5, "the PS5-only homebrew is on the PS5 side")
    ok("MOUU12023" not in ps4, "...and is not offered to the PS4")

    # ---- THE SAME TITLE ON BOTH CONSOLES IS TWO ITEMS, NOT A DUPLICATE -------------------------
    item = [i for i in items if i["id"] == "ITEM00001"]
    ok(len(item) == 2, "Itemzflow appears once per console", "%d" % len(item))
    ok({i["platform"] for i in item} == {"PS4", "PS5"}, "...one PS4, one PS5")

    # ---- OUR OWN ARTIFACTS ARE MARKED AND NEVER EMBEDDED ---------------------------------------
    ours = [i for i in items if i.get("ours")]
    ok(len(ours) == 2, "both copies of our own ELF are flagged `ours`", "%d" % len(ours))
    for i in ours:
        ok(i["kind"] == "payload", "...and they are payloads")

    # ---- A JAILBREAK-LAYER PAYLOAD NEVER AUTO-STARTS -------------------------------------------
    # payload_bundle.h states the rule: that is the owner's call, never a side effect of ours.
    for i in items:
        if i.get("layer") == "jailbreak":
            ok(not i.get("autostart"), "a jailbreak-layer payload does not auto-start", i["id"])
    jb = {i["id"] for i in items if i.get("layer") == "jailbreak"}
    # REWRITTEN 4.0.0 (CONTRACT E4, AR38): the WebKit autoloader installer is no longer the layer - it
    # installs a home-screen app and exits - and an Update runs it once. It is still never started at
    # boot and never restarted (NEVER_AUTO). The layer is the enablers, the loaders, the two debuggers
    # (F7) and what patches the system.
    # REWRITTEN 4.0.0: there is one kstuff, Kstuff-NG.
    ok("kstuff" not in jb and {"kstuff-ng", "onionhen", "hyperhen", "y2jb-autoloader", "ps5-linux-loader",
        "ps5-bazzite-deck", "pswloader", "noupdate", "ps-patch-system", "ps5debug-ng",
        "ps4debug-ng"} <= jb and "webkit-autoloader-installer" not in jb,
       "the jailbreak-layer payloads are marked, and the WebKit installer is not one of them",
       ", ".join(sorted(jb)))
    ok([P.on_update_of(i) for i in items if i["id"] == "webkit-autoloader-installer"] == ["run-once"]
       and "webkit-autoloader-installer" in P.NEVER_AUTO,
       "...which an Update runs once and nothing ever restarts")

    # ---- A PORT OF 0 MEANS "NOTHING TO OBSERVE", NEVER "AUTO-START IT" --------------------------
    # The 9021-vs-10101 mix-up made the "is it up?" test permanently true for months.
    for i in items:
        if i.get("autostart"):
            ok(int(i.get("port") or 0) > 0,
               "anything that auto-starts has a port to test first", i["id"])

    # ---- THE FOLDER-SHAPED APP IS NOT A PACKAGE ------------------------------------------------
    ra = [i for i in items if i["id"] == "PPSA99169"]
    ok(len(ra) == 1 and ra[0]["shape"] == "folder",
       "RetroArch is carried as a folder, not a package")
    ok(ra and ra[0].get("title_id") == "PPSA99169", "...and keeps its real title id")

    # ---- THE INTERNET BROWSER'S PACKAGE IS READ, AND STILL NAMED -------------------------------
    # REWRITTEN 4.0.0 (CONTRACT A10; J "gates this contract turns red on purpose"): 3.99.5's
    # parser read only \x7fCNT, so this \x7fFIH package was carried flagged `unreadable` and named
    # from the param.json found in its header region. companion/pkg_meta.py reads PS5 packages
    # now, and the committed catalogue is made by 4.0.0's generator: it carries what the header
    # says - not unreadable, its contentVersion, and a category made from its kind (an app: "gd") -
    # and the constant source_name (C7). There is no branch for a catalogue made before 4.0.0: one
    # put back (a revert, a stale copy) is red here, not only in gen_payload_catalog.py --check.
    # The curated title is the name (the header's own title starts with a star, U+2605 - the F2
    # fold's business where it is shown).
    # Perturbed with catalogue copies in a scratch folder (main() run with CAT pointed at each):
    # PERTURBED: the catalogue committed before 4.0.0 (git 6cf401b's) -> ...read through its own header (A10) / the catalogue is made by 4.0.0's generator
    # PERTURBED: a 4.0.0-generated catalogue whose MOUU12023 still says unreadable -> ...read through its own header (A10)
    # PERTURBED: a 4.0.0-generated catalogue without the header's app_version -> ...read through its own header (A10)
    # PERTURBED: a 4.0.0-generated catalogue with the folder's name as source_name -> the catalogue is made by 4.0.0's generator
    ok(cat.get("source_name") == P.SOURCE_NAME,
       "the catalogue is made by 4.0.0's generator (C7: source_name is the constant, never the "
       "folder's name)", repr(cat.get("source_name")))
    br = [i for i in items if i["id"] == "MOUU12023"]
    ok(len(br) == 1, "the browser package is in the catalogue")
    if br:
        ok(br[0].get("unreadable") is False and br[0].get("app_version") == "01.000.000"
           and br[0].get("version") == "01.000.000" and br[0].get("category") == "gd",
           "...read through its own header (A10): not unreadable, 01.000.000, an app",
           repr(dict((k, br[0].get(k)) for k in ("unreadable", "app_version", "version",
                                                   "category"))))
        ok(br[0].get("title") == "Internet Browser", "...but still correctly named",
           br[0].get("title"))

    # ---- SERVE KEYS ARE NOT LIBRARY KEYS -------------------------------------------------------
    # Registering one of these as a game would put five homebrews on the owner's shelf, and
    # normalise_pkg_names() would rename their files on disk.
    for i in items:
        if i["kind"] == "homebrew":
            k = P.serve_key(i)
            ok(k.startswith("PMS-HOMEBREW/"), "a homebrew serve key is namespaced", k)

    # ---- STEM MATCHING, THE THING THAT MADE TWO LIVE PAYLOADS LOOK STOPPED ----------------------
    # Payload Manager reports the name a payload was BUILT as, not the filename we ship.
    ok(P.proc_stem("ftpsrv-ps5.elf") == P.proc_stem("ftpsrv.elf"),
       "ftpsrv-ps5.elf matches the running ftpsrv.elf")
    ok(P.proc_stem("pldmgr_v0.5.2.elf") == P.proc_stem("pldmgr.elf"),
       "pldmgr_v0.5.2.elf matches the running pldmgr.elf")
    ok(P.proc_stem("nanodns-ps4.elf") == "nanodns", "the PS4 build matches too")
    ok(P.proc_stem("shadowmountplus.elf") == "shadowmountplus", "an exact name is left alone")
    ok(P.proc_stem("kstuff.elf") != P.proc_stem("ftpsrv.elf"),
       "two different payloads do not collide")

    # ---- A NEWER VERSION IS ONLY EVER A COMPARISON WE COULD ACTUALLY MAKE -----------------------
    ok(P.newer_than("1.7", "1.6") is True, "1.7 is newer than 1.6")
    ok(P.newer_than("1.6", "1.7") is False, "1.6 is not newer than 1.7")
    ok(P.newer_than("", "1.6") is False, "an unknown upstream is never 'newer'")
    ok(P.newer_than("v2.0", "") is False, "an unknown local version is never 'older'")

    # ---- ONE VERSION RULE (3.99.4) - the same answers as the page and both consoles -------------
    # Every (held, published) pair read off the two consoles and this PC during the 3.99.4 pass,
    # with the answer the rule must give for "published against held": 1 newer, 0 the same, -1
    # older, None cannot tell. The page's phbNewer/phbVerSame and the consoles' ver_cmp are held
    # to the same table. Four of these changed with the rule, all on purpose: OnionHEN's
    # v0.9.0-beta2 -> v0.9.0 is an update (the -beta2 was read as a fourth number and outranked the
    # final, hiding it), "alpha" is "alpha", a -dev build is older than its release, and a -beta is
    # older than its final.
    _VPAIRS = [
        ("04.16", "v04.17", 1), ("v3.0", "v4.0", 1), ("v0.6.0", "v1.0.0", 1),
        ("v1.3.2", "v1.4.0", 1), ("1.7beta6-fix2", "1.7beta7", 1),
        ("1.7-beta5fix1", "1.7beta7", 1), ("v0.9.0-beta2", "v0.9.0", 1),
        ("01.08", "1.08", 0), ("1.14", "1.14", 0), ("v1.11", "v1.11", 0), ("0.4", "0.4", 0),
        ("v0.6.3", "v0.6.3", 0), ("3.99.3", "v3.99.3", 0), ("v1.005.000", "v1.005.000", 0),
        ("v1.003.000", "v1.005.000", 1), ("02.08", "2.07", -1), ("v0.6.1", "v0.6.1", 0),
        ("v0.5.1", "v0.6.1", 1), ("v5.0.0", "v5.0.1", 1), ("vk-285-171", "vk-285-177", 1),
        ("vk-285-177", "vk-285-177", 0), ("rarch-v1.22.2-15", "rarch-v1.22.2-15", 0),
        ("v2.0.0-beta-2", "v4.0.0-beta-4", 1), ("v4.0.0-beta-4", "v4.0.0-beta-4", 0),
        ("v0.39", "v0.39", 0), ("00.39", "v0.39", 0), ("Alpha-2.1", "Alpha-2.1", 0),
        ("v1.0.2-254c85f", "v1.0.3-185cdf8", 1), ("v1.0.3-185cdf8", "v1.0.3-185cdf8", 0),
        ("v0.9.8", "v1.4.0", 1), ("alpha", "alpha", 0), ("01.00", "01.00", 0),
        ("01.39", "v01.41", 1), ("01.002.064", "v1.3.0", 1),
        ("1.16-ng-stable", "1.16-ng-stable", 0), ("v1.0.0-dev-fb17d16", "v1.0.0-fb17d16", 1),
        ("v0.4.16-beta", "v0.4.17-beta", 1), ("v0.4.17-beta", "v0.4.17", 1),
        ("1.7beta5", "1.7-beta5fix1", 1),
    ]
    ok(len(_VPAIRS) == 39, "all 39 live pairs are in the table", "%d" % len(_VPAIRS))
    for _held, _tag, _want in _VPAIRS:
        _got = P.version_cmp(_tag, _held)
        ok(_got == _want, "%s against %s is %r" % (_tag, _held, _want), "got %r" % (_got,))
        # ...and the sort key orders them the same way, wherever both have digits.
        _kt, _kh = P.version_tuple(_tag), P.version_tuple(_held)
        if _kt and _kh:
            ok(((_kt > _kh) - (_kt < _kh)) == _got,
               "the sort key agrees about %s and %s" % (_tag, _held), "%r %r" % (_kt, _kh))
    for _a, _b, _want, _why in (
            ("1.7beta6-fix2", "1.7beta7", -1, "a fix of beta 6 is older than beta 7"),
            ("1.7-beta5fix1", "1.7beta6", -1, "a fix of beta 5 is older than beta 6"),
            ("v0.9.0-beta2", "v0.9.0", -1, "a pre-release is older than its own final"),
            ("alpha", "alpha", 0, "two identical tags with no digits are the same release"),
            ("alpha", "beta", None, "two DIFFERENT tags with no digits cannot be told apart"),
            ("02.08", "2.07", 1, "numbers, not strings: 02.08 is newer than 2.07"),
            ("Alpha-2.1", "Alpha-2.1", 0, "a word at the START of a tag is not a pre-release"),
            ("v1.0.0-dev-fb17d16", "v1.0.0-fb17d16", -1,
             "a -dev build is older than the release, and the commit hash is not a version")):
        ok(P.version_cmp(_a, _b) == _want, _why, "%s vs %s: %r" % (_a, _b, P.version_cmp(_a, _b)))
    ok(P.same_version("v0.4.17-beta", "0.4.17-beta") and not P.same_version("alpha", "beta"),
       "same_version is the 0 of that rule and nothing looser")
    ok(P.newer_than("v0.9.0", "v0.9.0-beta2") and not P.newer_than("beta", "alpha"),
       "newer_than is the 1 of it - and never a guess")
    # THE TABLE BITES. Every digit run read as a version number - the rule this replaced - must
    # disagree with it on at least those four pairs, or the table is not testing the new rule.
    def _old_rule(a, b):
        ta = tuple(int(x) for x in re.findall(r"\d+", P._HASH_TAIL_RE.sub("", a)))
        tb = tuple(int(x) for x in re.findall(r"\d+", P._HASH_TAIL_RE.sub("", b)))
        return None if not ta or not tb else (ta > tb) - (ta < tb)
    _moved = [p for p in _VPAIRS if _old_rule(p[1], p[0]) != p[2]]
    ok(len(_moved) >= 4, "the old every-digit rule answers differently on the changed pairs",
       repr(_moved))
    ok(sorted(["v0.9.0", "v0.9.0-beta2", "v0.8.5", "v0.9.0-beta1", "v0.9.1-beta"],
              key=P.version_tuple)
       == ["v0.8.5", "v0.9.0-beta1", "v0.9.0-beta2", "v0.9.0", "v0.9.1-beta"],
       "the sort key puts pre-releases before their final and after the release before")
    ok(P.version_core("v0.6.0-beta2") == (0, 6, 0) and P.version_core("alpha") == (),
       "the core numbers alone, for a feature gate")
    # THE SAME ANSWER AS THE PAGE ON A TRAILING NEWLINE. Python's $ also matches before a final
    # "\n" and the page's does not, so the hash came off here and stayed on there: 0 against 1.
    ok(P.version_cmp("1.0-abcdef1\n", "1.0") == 1
       and P.version_tuple("1.0-abcdef1\n") > P.version_tuple("1.0")
       and P.version_cmp("1.0-abcdef1", "1.0") == 0,
       "a hash followed by a newline is not a hash tail - as in the page",
       "%r %r" % (P.version_cmp("1.0-abcdef1\n", "1.0"), P.version_tuple("1.0-abcdef1\n")))
    # THE FIRST TWO NUMBERS, as the page's phbMajorMinor reads them.
    ok(P.major_minor("01.003.079") == "1.3" and P.major_minor("v1.3.0") == "1.3"
       and P.major_minor("v1.3") == "1.3" and P.major_minor("01") == ""
       and P.major_minor("") == "" and P.major_minor("Alpha-2.1") == "2.1",
       "major.minor of a version is its first two numbers, leading zeros gone")
    ok(P.param_mm({"param_is_tag": "major.minor"}) and not P.param_mm({"param_is_tag": True})
       and not P.param_mm({}),
       "param_is_tag \"major.minor\" is its own mode; true is the other one")
    # A console's release note may carry the asset's digest on a second line (3.99.4).
    ok(P.note_tag("v1.0.3-185cdf8\n" + "ab" * 32) == "v1.0.3-185cdf8"
       and P.note_tag("v0.6.1") == "v0.6.1" and P.note_tag("alpha\r\n" + "cd" * 32) == "alpha",
       "a two-line release note reads as its tag")

    # ---- THE RESTART DECISIONS, THE COMPANION'S HALF (tools/fixtures/restart_cases.json) -------
    # One table, three implementations: payloads.restart_decision / explicit_restart_decision here,
    # shared/pms_keep.h in tools/test_boot_keep_c.py, the page's phbRestartWanted /
    # phbExplicitRestart in node (CONTRACT C3, G2.3). Every expectation in the table is written
    # by hand from the contract, so this is a check against the contract, not against itself.
    _rcp = os.path.join(HERE, "fixtures", "restart_cases.json")
    try:
        _RC = json.load(io.open(_rcp, encoding="utf-8"))
    except Exception as _e:
        _RC = {}
        ok(False, "the restart cases can be read", repr(_e))
    _rcs = _RC.get("cases") or []
    ok(len(_rcs) >= 40 and len({c["name"] for c in _rcs}) == len(_rcs),
       "the restart table has its cases, each with its own name", "%d" % len(_rcs))
    _whys_u = {c["update"]["why"] for c in _rcs}
    _whys_x = {c["explicit"]["why"] for c in _rcs if c["explicit"]["action"] == "refuse"}
    ok(_whys_u >= {"not-running", "never", "jailbreak-layer", "helper", "ps4-cannot-stop",
                   "manual", "run-once", "self-update", "stage-only", "game-running",
                   "transfer-running", ""}
       and _whys_x >= {"not-running", "never", "jailbreak-layer", "helper", "ps4-cannot-stop",
                       "manual", "run-once", "self-update", "game-running", "transfer-running"}
       and {c["explicit"]["action"] for c in _rcs} == {"refuse", "restart", "restart-ours"},
       "...covering every rule of C3.1 (1-10) and C3.2 (X1-X10)",
       repr((sorted(_whys_u), sorted(_whys_x))))
    for _c in _rcs:
        _u = P.restart_decision(**_c["in"])
        _x = P.explicit_restart_decision(**_c["in"])
        ok(_u == _c["update"], "Update decision: %s" % _c["name"], repr(_u))
        ok(_x == _c["explicit"], "Restart press: %s" % _c["name"], repr(_x))
        ok(P.pending_why(_x, _c.get("autoload")) == _c["pending_why"],
           "pending.why: %s" % _c["name"], repr(P.pending_why(_x, _c.get("autoload"))))
    ok(P.next_for_why("game-running") == "after-game"
       and P.next_for_why("transfer-running") == "after-transfer"
       and P.next_for_why("next-boot") == "next-boot" and P.next_for_why("") == "",
       "a pending reason becomes the Queue's next by the D1 table")
    ok(P.restart_next("self-update") == "next-boot" and P.restart_next("run-once") == ""
       and P.restart_next("never", True) == "next-boot" and P.restart_next("manual") == "restart-console",
       "D6: a program that updates itself switches at the next boot; an installer that ran once leaves "
       "nothing to do", repr((P.restart_next("self-update"), P.restart_next("run-once"))))
    ok(len(_RC.get("policy_cases") or []) >= 10,
       "...and the console's own guard has its cases, for the C half")

    # ---- TWO CONSOLES, ONE NAME: PS4Mount and its PS4 port (3.99.4) -----------------------------
    # gasb07/ps4mount is a PS5 payload; Vld439/PS4Mount-PS4 is its PS4 port; both binaries say
    # "PS4Mount". Matched by that name, platform-blind, a PS4 copy of the port was identified as
    # the PS5 entry, its update lane read gasb07's releases, and the PS5 ELF was offered as its
    # update - which would have put a PS5 payload on a PS4.
    _cur = json.load(io.open(CURATED, encoding="utf-8"))
    _pl = _cur.get("payloads") or {}
    _p5, _p4 = _pl.get("ps4mount") or {}, _pl.get("ps4mount-ps4") or {}
    # 3.99.5: "<PS5 IP>", not "<PS5 IP>:8770". v0.7.0 prints its panel address as
    # http://%s:8770 and keeps "<PS5 IP>" on its own, so the old marker refused the release as not
    # this project (CONTRACT F1, read out of v0.5.1, v0.6.1 and v0.7.0; the PS4 port has none).
    ok(_p5.get("marker") == "<PS5 IP>" and _p5.get("platform") == "PS5"
       and _p5.get("repo") == "gasb07/ps4mount",
       "the PS5 entry is recognised by the placeholder only its build writes",
       repr(_p5.get("marker")))
    ok(_p4.get("marker") == "<PS4 IP>:8770" and _p4.get("platform") == "PS4"
       and _p4.get("repo") == "Vld439/PS4Mount-PS4" and _p4.get("asset") == "ps4mount-ps4"
       and _p4.get("ext") == ".elf" and _p4.get("port") == 8770
       and _p4.get("autostart") is False and _p4.get("catalog") is True
       and not _p4.get("layer") and _p4.get("title") == "PS4Mount PS4"
       and P.slug(_p4.get("title")) == "ps4mount-ps4",
       "the PS4 port is its own entry: own key, own project, own marker, its folder slug is its key",
       repr({k: _p4.get(k) for k in ("marker", "platform", "repo", "asset", "ext", "port")}))
    ok(re.search(_p4.get("ver_re") or "x", "PS4Mount 0.4.17-beta running")
       and re.search(_p4["ver_re"], "PS4Mount 0.4.17-beta running").group(1) == "0.4.17-beta",
       "...and its version keeps the -beta, which the version rule reads as a pre-release")
    ok(P.curated_serves(_p5, "PS5") and not P.curated_serves(_p5, "PS4")
       and P.curated_serves(_p4, "PS4") and not P.curated_serves(_p4, "PS5")
       and P.curated_serves(_pl.get("ftpsrv"), "PS4") and P.curated_serves(_pl.get("ftpsrv"), "PS5")
       and P.curated_serves(_p5, ""),
       "an entry with a platform describes that console only; one without describes both")
    import tempfile as _tmpP
    import shutil as _shP
    _wd = _tmpP.mkdtemp(prefix="pms-ps4mount-")
    try:
        def _elf(path, text):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with io.open(path, "wb") as _f:
                _f.write(ELF_HEAD + text.encode() + b"\x00" * 64)
        _elf(os.path.join(_wd, "Payloads", "PS4", "PS4Mount", "ps4mount-ps4.elf"),
             "PS4Mount 0.4.17-beta running. Panel at http://<PS4 IP>:8770")
        # THE v0.7.0 SHAPE: the notice prints the address through %s and the placeholder stands
        # on its own - what the old "<PS5 IP>:8770" marker refused.
        _elf(os.path.join(_wd, "Payloads", "PS5", "PS4Mount", "ps4mount.elf"),
             "PS4Mount 0.7.0 running. Panel in the Media tab or http://%s:8770\x00<PS5 IP>")
        # A PS4 file carrying the PS5 BUILD'S marker - what only the platform rule can refuse.
        _elf(os.path.join(_wd, "Payloads", "PS4", "PS4Mount", "odd.elf"),
             "PS4Mount 0.6.1 running. Panel at http://<PS5 IP>:8770")
        _cat = P.build(_wd, _cur, known={})
        _rows = {(i["platform"], i.get("file")): i for i in _cat["items"] if i.get("file")}
        _r4 = _rows.get(("PS4", "ps4mount-ps4.elf")) or {}
        _r5 = _rows.get(("PS5", "ps4mount.elf")) or {}
        _rx = _rows.get(("PS4", "odd.elf")) or {}
        ok(_r4.get("id") == "ps4mount-ps4" and _r4.get("identified_by") == "content"
           and _r4.get("repo") == "Vld439/PS4Mount-PS4" and _r4.get("version") == "0.4.17-beta",
           "the PS4 port in a PS4 folder is the PS4 entry, read by content",
           repr({k: _r4.get(k) for k in ("id", "identified_by", "repo", "version")}))
        ok(_r5.get("id") == "ps4mount" and _r5.get("repo") == "gasb07/ps4mount"
           and _r5.get("version") == "0.7.0" and _r5.get("identified_by") == "content",
           "the PS5 original in a PS5 folder is still the PS5 entry, v0.7.0's shape included",
           repr({k: _r5.get(k) for k in ("id", "repo", "version")}))
        ok(_rx and _rx.get("repo") != "gasb07/ps4mount" and not _rx.get("curated")
           and _rx.get("identified_by") == "folder",
           "a PS4 folder called PS4Mount never takes the PS5 project, even holding its marker",
           repr({k: _rx.get(k) for k in ("id", "repo", "curated", "identified_by")}))
        ok(not [i for i in _cat["items"] if i.get("platform") == "PS4"
                and i.get("repo") == "gasb07/ps4mount"],
           "...and no PS4 row anywhere points at gasb07/ps4mount")
        ok(not [i for i in _cat["items"] if i.get("offer") and i.get("id") == "ps4mount-ps4"],
           "the port, once in the folder, is not offered again beside itself")
        # AND THE RULE IS WHAT DOES IT: platform-blind, the odd file is the PS5 entry.
        _blind = P.identify_elf(os.path.join(_wd, "Payloads", "PS4", "PS4Mount", "odd.elf"), _pl)
        _aware = P.identify_elf(os.path.join(_wd, "Payloads", "PS4", "PS4Mount", "odd.elf"),
                                _pl, "PS4")
        ok(_blind[0] == "ps4mount" and _aware[0] is None,
           "...which is the platform rule's doing: without it the PS4 file IS the PS5 entry",
           "%r / %r" % (_blind, _aware))
    finally:
        _shP.rmtree(_wd, ignore_errors=True)
    _off = [i for i in items if i.get("id") == "ps4mount-ps4" and i.get("platform") == "PS4"]
    # (an offer, or - on a PC that has taken it - the row of its own copy: one folder either way)
    _at = (_off[0].get("dest_dir") or "/".join(str(_off[0].get("path") or "").split("/")[:-1])) if _off else ""
    ok(len(_off) == 1 and (_off[0].get("offer") or _off[0].get("path")) and _off[0].get("shape") == "elf"
       and _at == "Payloads/PS4/PS4Mount PS4"
       and _off[0].get("marker") == "<PS4 IP>:8770",
       "the shipped catalogue offers the PS4 port to a PS4, landing in its own folder",
       repr([(i.get("offer"), i.get("dest_dir")) for i in _off]))
    # THE OFFER IS KNOWN BY ITS ASSET UNTIL IT HAS A FILE. A console that fetched it itself holds
    # it as <stem of the asset>.elf, and the panel has to see that.
    ok(P.item_stem({"asset": "ps4mount-ps4"}) == "ps4mount"
       and P.item_stem({"asset": "HyperHEN"}) == "hyperhen"
       and P.item_stem({"file": "ftpsrv-ps5.elf", "asset": "ftpsrv"}) == "ftpsrv"
       and P.item_stem({}) == "",
       "an offer's stem comes from its asset when it has no file")
    _srvP = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    _plist = _srvP.split("    def _payloads_list(", 1)[1].split("\n    def ", 1)[0]
    ok("payload_engine.item_stem(it) in _chave" in _plist
       and "payload_engine.item_stem(it) if it.get(\"kind\") == \"payload\"" in _plist,
       "...and the panel's here and live use it, on the PC lane")

    # ---- own_numbers: builds numbered apart from their project's tags ---------------------------
    # Set from the entry's note and its real releases (Itemzflow: PS5 package 1.14, PS4 01.08, the
    # GitHub project's only release 1.08 with nothing attached), never guessed - and it must reach
    # BOTH of the entry's catalogue rows, because the page and the PC read it there.
    _own = sorted(k for sec in ("payloads", "homebrews")
                  for k, v in (_cur.get(sec) or {}).items()
                  if isinstance(v, dict) and v.get("own_numbers"))
    # 3.99.5: XCloud4 too - APP_VER 01.03 in v1.0.2-beta, 01.04 in v1.1.0-beta (CONTRACT F5) - and
    # the RArch cores, measured at APP_VER 2.22 under rarch-v1.22.2-15 (G4 trace, 0.6).
    # REWRITTEN 4.0.0 (CONTRACT E3, E6): four new packages squeeze their tag into an APP_VER of two digits
    # and two - OneFamily v1.2.3 is 01.23, PSBox v1.9.0 is 01.90, Apollo v2.4.0 is 02.40, Android TV's is its
    # own count.
    ok(_own == ["APOL00004", "ATVX13001", "BGEN00071", "ITEM00001", "PSBX00001", "XBOX00001", "XCLD00003"],
       "own_numbers is set for the RArch cores, Itemzflow, XCloud4, OneFamily, Android TV, Apollo and PSBox's "
       "PS4 build only", repr(_own))
    _ownc = sorted((i.get("title_id"), i.get("platform")) for i in items
                   if i.get("own_numbers") is True)
    ok(_ownc == [("APOL00004", "PS4"), ("ATVX13001", "PS4"), ("BGEN00071", "PS4"), ("ITEM00001", "PS4"),
                 ("ITEM00001", "PS5"), ("PSBX00001", "PS4"), ("XBOX00001", "PS4"), ("XCLD00003", "PS4")],
       "...and the catalogue carries it on every one of their rows, both of Itemzflow's",
       repr(_ownc))
    ok(any("own_numbers" in ln for ln in _cur.get("_README") or [])
       and any("OWN download page" in ln for ln in _cur.get("_README") or []),
       "...and the _README says what it means, including the download page that names the build")
    # 3.99.5 (G4 trace, 0.6): THE CONSOLE LANE NOW DOES WHAT THESE TWO NOTES TOLD THE OWNER TO DO BY
    # HAND (Vita3K's allowlist line, PS5SX2's helper), so neither sends him to do it any more - in
    # the catalogue and in what both ELFs carry.
    _cnotes = dict((k, str(((_cur.get("homebrews") or {}).get(k) or {}).get("note") or ""))
                   for k in ("vita3k", "ps5sx2"))
    _bnotes = dict((str(i.get("curated_key") or i.get("id")), str(i.get("note") or ""))
                   for i in items if str(i.get("title_id") or "") in ("PPSA99300", "PPSA99203"))
    ok(all("from the console alone" not in n and "yourself" not in n
           for n in list(_cnotes.values()) + list(_bnotes.values()))
       and "installing it adds the line it needs to /data/whitelist.txt" in _cnotes["vita3k"]
       and "installing it puts the helper in Payload Manager too" in _cnotes["ps5sx2"]
       and len(_bnotes) == 2,
       "Vita3K's and PS5SX2's notes no longer tell the owner to do by hand what the console "
       "lane now does", repr((_cnotes, _bnotes))[:400])

    # ---- param_is_tag: an installed app's own version that follows its tag ----------------------
    _hb = _cur.get("homebrews") or {}
    _pit = sorted(str(v.get("title_id") or k) for k, v in _hb.items() if v.get("param_is_tag"))
    # 3.99.5: Playden - contentVersion 00.007.000 is v0.7.0 (CONTRACT F5).
    # REWRITTEN 4.0.0 (CONTRACT E3, E4): PC5 - 02.006.001 is v2.6.1 - and no longer PSFlyCast, whose v1.4.x
    # are 01.003.107, .110 and .117: read as major.minor every one of them was 1.3 and v1.4.3 was
    # offered for ever. And PS5-Xplorer: the package pkg-zone names 01.007.001 says contentVersion 01.007.001.
    # REWRITTEN 4.0.4: and three new emulators whose zip's param.json was read - SwanStationPS5 1.6.7 says 01.006.007,
    # YmirPS5 v0.7.7 00.007.007, Mupen64Plus PS5 0.7.5 00.007.005 (its README: the build stops when the two differ).
    # REWRITTEN 4.0.4: and three more whose every release's param.json was read on 2026-12-29 - Mariachii
    # (PPSA99021) 01.000.001 to 01.000.004, EglantinePS5 (PPSA98515) 01.000.001 to 01.000.004, ProsperoStore (PPSA99000)
    # 01.000.000 to 01.000.124 - each the tag's own numbers. RecompStore (PPSA92000) says 04.030.000 for v4.0.3: not one.
    ok(_pit == ["FAKE77031", "LAPY20011", "PPSA11018", "PPSA98510", "PPSA98515", "PPSA98567", "PPSA99000", "PPSA99021",
                "PPSA99064", "PPSA99131"],
       "param_is_tag is set where a release's param.json was read and lined up with its tag",
       repr(_pit))
    ok(any("param_is_tag" in ln for ln in _cur.get("_README") or []),
       "...and the _README says what it means")
    for _t in ("FAKE77031", "PPSA99131", "PPSA11018", "LAPY20011"):
        ok(any(i.get("title_id") == _t and i.get("param_is_tag") for i in items),
           "the catalogue carries param_is_tag for %s, so every lane can read it" % _t)
    # ...AS GIVEN. It has two values, and a catalogue that turned "major.minor" into true would put a
    # build counter into the comparison - or, for Playden, call a beta its final: every beta says its final's
    # number (v0.13.0-beta.2 is 00.013.000), so only the console's note can tell the two apart.
    _pv = dict((str(v.get("title_id") or k), v.get("param_is_tag")) for k, v in _hb.items()
               if v.get("param_is_tag"))
    ok(_pv == {"LAPY20011": True, "PPSA11018": True, "PPSA99131": True, "FAKE77031": "major.minor",
               "PPSA98510": True, "PPSA98567": True, "PPSA99064": True,
               "PPSA99021": True, "PPSA98515": True, "PPSA99000": True},
       "PC5, PSP5 and PS5-Xplorer follow their tags in all three numbers, Playden's betas carry their final's, and "
       "PSFlyCast's number is its own", repr(_pv))
    for _t, _v in _pv.items():
        _cv = [i.get("param_is_tag") for i in items if i.get("title_id") == _t]
        ok(_cv and all(c == _v and type(c) is type(_v) for c in _cv),
           "the catalogue carries %s's param_is_tag exactly as curated.json gives it" % _t,
           "%r vs %r" % (_cv, _v))
    ok(any("major.minor" in ln for ln in _cur.get("_README") or [])
       and any("ON THE PC LANE TOO" in ln for ln in _cur.get("_README") or []),
       "the _README says what each value means, and that the PC lane reads it too")

    # ---- WHAT ONE CONSOLE RUNS (payload_engine.console_have) ------------------------------------
    _fold = {"kind": "payload", "platform": "PS5", "file": "ps4mount.elf", "have": True,
             "version": "0.6.1", "size": 1492560}
    _ch = P.console_have(_fold, "PS5", {"have": {"ps4mount": 1490512},
                                        "have_v": {"ps4mount": "v0.5.1"}}, None)
    ok(_ch["have"] == "v0.5.1" and _ch["from"] == "taken" and _ch["held"],
       "a payload the console took names the release it took, not the folder's", repr(_ch))
    _ch = P.console_have(_fold, "PS5", {"have": {"ps4mount": 1492560}, "have_v": {}}, None)
    ok(_ch["have"] == "0.6.1" and _ch["from"] == "folder" and _ch["same_as_folder"],
       "a console copy of the folder's length is the folder's copy", repr(_ch))
    _ch = P.console_have(_fold, "PS5", {"have": {"ps4mount": 1490512}, "have_v": {}}, None)
    ok(_ch["have"] == "" and _ch["from"] == "" and _ch["size"] == 1490512 and _ch["held"],
       "a console copy of ANOTHER length has no version - only its own length to prove it by",
       repr(_ch))
    _ch = P.console_have(_fold, "PS5", {"have": {}, "have_v": {}}, None)
    ok(_ch["have"] == "0.6.1" and _ch["from"] == "folder" and not _ch["held"],
       "a console holding none is described by the copy this PC would send", repr(_ch))
    _ch = P.console_have({"kind": "payload", "platform": "PS4", "asset": "ps4mount-ps4",
                          "have": False, "offer": True}, "PS4",
                         {"have": {"ps4mount": 2340160}, "have_v": {"ps4mount": "v0.4.16-beta"}},
                         None)
    ok(_ch["have"] == "v0.4.16-beta" and _ch["held"],
       "an OFFER the console fetched itself is found by its asset's stem", repr(_ch))
    _ch = P.console_have({"kind": "payload", "ours": True, "file": "PKG-MUTANT-SHOP.elf",
                          "have": True, "version": "3.99.2"}, "PS5", {"version": "3.99.3"}, None)
    ok(_ch["have"] == "3.99.3" and _ch["from"] == "installed",
       "our own row is the build the console is running", repr(_ch))
    _res = {"kind": "homebrew", "platform": "PS4", "shape": "pkg", "title_id": "DCST00001",
            "have": False, "offer": True}
    _ch = P.console_have(_res, "PS4", {"taken": {}},
                         [{"title_id": "DCST00001", "app_ver": "01.39", "install_status": 0}])
    ok(_ch["have"] == "01.39" and _ch["from"] == "installed" and not _ch["param"],
       "an installed package's own version is what that console runs", repr(_ch))
    _ch = P.console_have(_res, "PS4", {"taken": {"DCST00001": "v01.41"}},
                         [{"title_id": "DCST00001", "app_ver": "01.39", "install_status": 0}])
    ok(_ch["have"] == "v01.41" and _ch["from"] == "taken",
       "...and the console's own note of the release beats it", repr(_ch))
    _ch = P.console_have(_res, "PS4", {"taken": {"DCST00001": "v01.41"}}, [])
    ok(_ch["have"] == "" and not _ch["held"],
       "...but not for a title that is no longer installed", repr(_ch))
    _ch = P.console_have({"kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
                          "title_id": "PPSA99170", "have": False}, "PS5", {},
                         [{"title_id": "PPSA99170", "app_ver": "01.000.000", "install_status": 0}])
    ok(_ch["have"] == "01.000.000" and _ch["param"],
       "a PS5 app folder's own number is marked as such", repr(_ch))
    _ch = P.console_have({"kind": "homebrew", "platform": "PS4", "shape": "pkg",
                          "title_id": "BGEN00070", "have": True, "version": "rarch-v1.22.2-15",
                          "app_version": "1.22.2"}, "PS4", {},
                         [{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0}])
    ok(_ch["from"] == "installed" and _ch["same_as_folder"],
       "an installed package whose own version is the folder copy's IS the folder copy",
       repr(_ch))
    # A FILE PLACED AT A NAMED PATH IS NOT THE PAYLOAD DIRECTORY'S COPY. Y2JB's archive goes to
    # /data/y2jb_update.zip; the PS5 also held a stray /data/pkg-mutant-shop/payloads/
    # y2jb_update.zip.elf with an old note, whose stem is the same string - and read as the
    # console's copy it offered v1.0.3 for ever, because taking it never touches that note.
    _y2 = {"kind": "payload", "platform": "PS5", "shape": "file", "file": "y2jb_update.zip",
           "place": "/data/y2jb_update.zip", "ext": ".zip", "asset": "y2jb_update", "have": True,
           "version": "v1.0.3-185cdf8", "version_from": "release", "size": 1405397}
    _y2s = P.item_stem(_y2)
    ok(_y2s and P.proc_stem("y2jb_update.zip.elf") == _y2s,
       "(the stray copy's stem really is the placed file's - the collision this guards)",
       "%r / %r" % (_y2s, P.proc_stem("y2jb_update.zip.elf")))
    _ch = P.console_have(_y2, "PS5", {"have": {_y2s: 1286632},
                                      "have_v": {_y2s: "v1.0.2-254c85f"}}, None)
    ok(_ch["have"] == "v1.0.3-185cdf8" and _ch["from"] == "folder" and not _ch["held"],
       "a placed file never takes its version from a stray copy in the payload directory",
       repr(_ch))
    _ch = P.console_have(dict(_y2, have=False, version=""), "PS5",
                         {"have": {_y2s: 1286632}, "have_v": {_y2s: "v1.0.2-254c85f"}}, None)
    ok(_ch["have"] == "" and not _ch["held"],
       "...nor its \"held\": a PC without the file has nothing for that console to compare",
       repr(_ch))
    # THE NEWER OF TWO: a note and an installed number for one title.
    _ch = P.console_have(_res, "PS4", {"taken": {"DCST00001": "v01.41"}},
                         [{"title_id": "DCST00001", "app_ver": "01.42", "install_status": 0}])
    ok(_ch["have"] == "01.42" and _ch["from"] == "installed",
       "an installed package NEWER than the note is what the console runs (installed elsewhere)",
       repr(_ch))
    _ch = P.console_have({"kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
                          "title_id": "PPSA99170", "have": False}, "PS5",
                         {"taken": {"PPSA99170": "v0.3-alpha"}},
                         [{"title_id": "PPSA99170", "app_ver": "01.000.000", "install_status": 0}])
    ok(_ch["have"] == "v0.3-alpha" and _ch["from"] == "taken",
       "...but an app folder's own number is never ranked against the note", repr(_ch))
    _fly = {"kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
            "title_id": "PPSA99247", "have": False, "param_is_tag": "major.minor"}
    _ch = P.console_have(_fly, "PS5", {"taken": {"PPSA99247": "v1.2.0"}},
                         [{"title_id": "PPSA99247", "app_ver": "01.003.079", "install_status": 0}])
    ok(_ch["have"] == "1.3" and _ch["from"] == "installed" and _ch["mm"],
       "PSFlyCast updated itself past its note: 01.003.079 is what it runs, read as 1.3",
       repr(_ch))
    _ch = P.console_have(_fly, "PS5", {"taken": {"PPSA99247": "v1.3.1"}},
                         [{"title_id": "PPSA99247", "app_ver": "01.003.085", "install_status": 0}])
    ok(_ch["have"] == "v1.3.1" and _ch["from"] == "taken" and not _ch["mm"],
       "...and a note with the same two numbers decides (\"major.minor\" compares only those)",
       repr(_ch))
    _ch = P.console_have(dict(_fly, param_is_tag=True), "PS5", {"taken": {"PPSA99247": "v1.3.1"}},
                         [{"title_id": "PPSA99247", "app_ver": "01.003.085", "install_status": 0}])
    ok(_ch["have"] == "01.003.085" and _ch["from"] == "installed",
       "(read whole, as param_is_tag true does, the build counter would outrank the note)",
       repr(_ch))
    # THE FOLDER'S COPY UNDER "major.minor": a console holding none is described by this PC's
    # copy, and only the first two numbers of its param.json version follow the tag.
    _ch = P.console_have(dict(_fly, have=True, version="01.003.079", version_from="param"), "PS5",
                         {"taken": {}}, [])
    ok(_ch["have"] == "1.3" and _ch["from"] == "folder" and _ch["mm"] is True
       and _ch["held"] is False and _ch["param"] is True,
       "a console holding no PSFlyCast is described by the folder's 01.003.079, read as 1.3",
       repr(_ch))
    # A BUILD NUMBERED APART FROM ITS TAGS (curated own_numbers). Itemzflow PS5's package says 1.14
    # while its GitHub project tags 1.08, so its number is never ranked against a note: the note
    # answers, and the installed number travels in `inst` for the bytes to decide first.
    _itz = {"kind": "homebrew", "platform": "PS5", "shape": "pkg", "ext": ".pkg",
            "title_id": "ITEM00001", "have": False, "own_numbers": True}
    _itza = [{"title_id": "ITEM00001", "app_ver": "1.14", "install_status": 0}]
    _ch = P.console_have(_itz, "PS5", {"taken": {"ITEM00001": "1.08"}}, _itza)
    ok(_ch["have"] == "1.08" and _ch["from"] == "taken" and _ch["inst"] == "1.14"
       and _ch["note"] == "1.08" and not _ch["own"],
       "an own-numbered build's installed number never outranks the console's note", repr(_ch))
    _ch = P.console_have(_itz, "PS5", {"taken": {}}, _itza)
    ok(_ch["have"] == "1.14" and _ch["from"] == "installed" and _ch["own"] and _ch["note"] == "",
       "...and with no note it is the build's own number, marked so", repr(_ch))
    _ch = P.console_have(dict(_itz, own_numbers=False), "PS5", {"taken": {"ITEM00001": "1.08"}},
                         _itza)
    ok(_ch["have"] == "1.14" and _ch["from"] == "installed" and not _ch["own"]
       and _ch["note"] == "1.08",
       "an item WITHOUT own_numbers keeps the newer of two, and says which note it beat",
       repr(_ch))
    _ch = P.console_have(_itz, "PS5", {"taken": {"ITEM00001": "1.08"}}, _itza, own=False)
    ok(_ch["have"] == "1.14" and not _ch["own"],
       "the caller's `own` (False for a release read off the build's own page) decides", repr(_ch))
    _itf = dict(_itz, have=True, version="1.14", app_version="1.14", size=5, sha256="73" * 32)
    _ch = P.console_have(_itf, "PS5", {"taken": {"ITEM00001": "1.08"}}, _itza)
    ok(_ch["from"] == "taken" and _ch["same_as_folder"],
       "...a note row still says when the console holds this PC's copy, so the bytes can decide",
       repr(_ch))
    _ch = P.console_have(dict(_itf, own_numbers=False), "PS5", {"taken": {"ITEM00001": "1.14"}},
                         _itza)
    ok(_ch["from"] == "taken" and not _ch["same_as_folder"],
       "(an item without own_numbers is decided by its note as before)", repr(_ch))
    _ch = P.console_have(_itf, "PS5", {"taken": {}}, [])
    ok(_ch["have"] == "1.14" and _ch["from"] == "folder" and _ch["own"],
       "a console holding none is answered by this PC's copy - its own number, unranked", repr(_ch))
    _ch = P.console_have(dict(_itf, version_from="release", version="1.09"), "PS5", {"taken": {}},
                         [])
    ok(_ch["have"] == "1.09" and not _ch["own"],
       "...but a release this app recorded for the folder's copy is a tag", repr(_ch))
    ok(P.own_numbers({"own_numbers": True}, {"lane": "github"})
       and P.own_numbers({"own_numbers": True}, {})
       and not P.own_numbers({"own_numbers": True}, {"lane": "direct"})
       and not P.own_numbers({}, {"lane": "github"}),
       "own_numbers: only for a flagged item, never for a release read off its own download page")
    _ch = P.console_have(dict(_fly, param_is_tag=True), "PS5", {"taken": {"PPSA99247": "v1.2.0"}},
                         [{"title_id": "PPSA99247", "app_ver": "01.004.000", "install_status": 0}])
    ok(_ch["from"] == "installed" and _ch["have"] == "01.004.000" and not _ch["own"],
       "a param_is_tag number ahead of its note is what the console runs - ahead, not a note's",
       repr(_ch))
    # A PAYLOAD'S BYTES BEAT ITS NOTE. The PC's Send replaces the file and leaves the note beside it.
    _p4 = {"kind": "payload", "platform": "PS4", "file": "ps4mount-ps4.elf", "have": True,
           "version": "v0.4.16-beta", "size": 2330112}
    _ch = P.console_have(_p4, "PS4", {"have": {"ps4mount": 2330112},
                                      "have_v": {"ps4mount": "v0.4.17-beta"}}, None)
    ok(_ch["have"] == "v0.4.16-beta" and _ch["from"] == "folder" and _ch["same_as_folder"]
       and _ch["note"] == "v0.4.17-beta" and _ch["bytes"],
       "a console holding this PC's copy (its length) runs it, whatever its newer note says",
       repr(_ch))
    _ch = P.console_have(dict(_p4, version=""), "PS4", {"have": {"ps4mount": 2330112},
                                                        "have_v": {"ps4mount": "v0.4.17-beta"}},
                         None)
    ok(_ch["have"] == "v0.4.17-beta" and _ch["from"] == "taken",
       "...but a folder copy that names no version leaves the note to answer", repr(_ch))
    ok(_ch["bytes"] and _ch["same_as_folder"],
       "...still marked as this PC's bytes, so the caller proves them against the release",
       repr(_ch))
    _ch = P.console_have(_p4, "PS4", {"have": {"ps4mount": 2330000},
                                      "have_v": {"ps4mount": "v0.4.17-beta"}}, None)
    ok(not _ch["bytes"] and not _ch["same_as_folder"] and _ch["from"] == "taken",
       "a copy of another length is not this PC's bytes", repr(_ch))
    _ch = P.console_have({"kind": "payload", "platform": "PS5", "file": "nanodns.elf",
                          "have": True, "version": "", "size": 132352}, "PS5",
                         {"have": {}, "have_v": {}}, None)
    ok(_ch["from"] == "folder" and _ch["have"] == "",
       "a versionless folder copy still answers as the folder's, so its checksum can prove it",
       repr(_ch))
    _a62 = {"size": 62849024, "digest": ""}
    ok(P.proves_release(_a62, {"size": 62849024})
       and not P.proves_release(_a62, {"size": 62849024}, checksum_only=True),
       "a size proves a release - but never where only a checksum may overrule a note")
    ok(P.proves_release({"size": 1, "digest": "sha256:" + "ab" * 32},
                        {"size": 2, "sha256": "ab" * 32}, checksum_only=True)
       and not P.proves_release({"size": 1, "digest": "sha256:" + "ab" * 32},
                                {"size": 1, "sha256": "cd" * 32}, checksum_only=True),
       "...while the checksum still does, both ways")
    # A PS5 APP FOLDER IN EVERY SHAPE IT COMES IN: shape "folder", an offer's "zip", or only its
    # ".zip" - each keeps its own number out of the newer-of-two and out of the comparison.
    for _sh in ({"shape": "folder"}, {"shape": "zip"}, {"ext": ".zip"}, {"ext": ".ZIP"}):
        _mi = dict({"kind": "homebrew", "platform": "PS5", "title_id": "PPSA99170",
                    "have": False}, **_sh)
        ok(P.ps5_app_folder(_mi, "PS5") and not P.ps5_app_folder(_mi, "PS4"),
           "%r is a PS5 app folder (and only on a PS5)" % _sh)
        _ch = P.console_have(_mi, "PS5", {"taken": {"PPSA99170": "v0.3-alpha"}},
                             [{"title_id": "PPSA99170", "app_ver": "01.000.000",
                               "install_status": 0}])
        ok(_ch["have"] == "v0.3-alpha" and _ch["from"] == "taken" and _ch["note"] == "v0.3-alpha",
           "...whose own 01.000.000 is never ranked against the note: %r" % _sh, repr(_ch))
        _ch = P.console_have(_mi, "PS5", {"taken": {}},
                             [{"title_id": "PPSA99170", "app_ver": "01.000.000",
                               "install_status": 0}])
        ok(_ch["have"] == "01.000.000" and _ch["param"] is True,
           "...and is marked as the app's own number: %r" % _sh, repr(_ch))
    ok(not P.ps5_app_folder({"shape": "pkg", "ext": ".pkg"}, "PS5"),
       "a package is not an app folder")

    # ---- THE UPDATES LANE, PER CONSOLE (GET /api/payloads/updates?console=<id>) ------------------
    # Run through the companion's own handler with a fake fleet, a fixed catalogue and fixed
    # upstream answers - no network, no console. The cases are the live ones from the 3.99.4 pass.
    import server as _SU
    import types as _ty

    class _UB(object):
        def __init__(self, cid, plat, ip, apps):
            self.c, self.ip, self.name, self._plat, self._apps = {"id": cid}, ip, cid, plat, apps

        def is_ps4(self):
            return self._plat == "PS4"

        def console_apps(self, force=False):
            return self._apps

    _UCAT = [
        {"id": "resonance", "kind": "homebrew", "platform": "PS4", "shape": "pkg", "ext": ".pkg",
         "title": "Resonance", "title_id": "DCST00001", "repo": "iHaiDeeZ/Resonance",
         "asset": "Resonance", "have": False, "offer": True, "version": "", "size": 0},
        {"id": "ps4sx2", "kind": "homebrew", "platform": "PS4", "shape": "pkg", "ext": ".pkg",
         "title": "PS4SX2", "title_id": "PCSX20007", "repo": "Phoenixx1202/PS4SX2",
         "asset": "PCSX20007", "have": False, "offer": True, "version": "", "size": 0},
        {"id": "dolphinps4", "kind": "homebrew", "platform": "PS4", "shape": "pkg", "ext": ".pkg",
         "title": "DolphinPS4", "repo": "iHaiDeeZ/DolphinPS4", "asset": "DolphinPS4",
         "have": False, "offer": True, "version": "", "size": 0},
        {"id": "ftpsrv", "kind": "payload", "platform": "PS4", "shape": "elf",
         "file": "ftpsrv-ps4.elf", "title": "FTP server", "repo": "drakmor/ftpsrv",
         "asset": "ftpsrv", "have": True, "version": "1.16-ng-stable", "version_from": "release",
         "size": 166072, "sha256": "aa" * 32},
        {"id": "ps4mount-ps4", "kind": "payload", "platform": "PS4", "shape": "elf",
         "title": "PS4Mount PS4", "repo": "Vld439/PS4Mount-PS4", "asset": "ps4mount-ps4",
         "ext": ".elf", "have": False, "offer": True, "version": "", "size": 0},
        {"id": "psflycast", "kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
         "title": "PSFlyCast", "title_id": "PPSA99247", "repo": "Press5elect/PSFlycast",
         "asset": "PSFlyCast", "have": False, "offer": True, "param_is_tag": True},
        {"id": "mihawkos", "kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
         "title": "MihawkOS", "title_id": "PPSA99170", "repo": "mihawk-99/PS5_MihawkOS",
         "asset": "PPSA99170", "have": False, "offer": True},
        {"id": "vita3k", "kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
         "title": "Vita3K", "title_id": "PPSA99300", "repo": "tsuramatsu1/Vita3K-PS5",
         "asset": "PPSA99300", "have": False, "offer": True},
        {"id": "onionhen", "kind": "payload", "platform": "PS5", "shape": "elf",
         "file": "OnionHEN.elf", "title": "OnionHEN", "repo": "aydencharles/onionHEN",
         "asset": "onionhen", "have": True, "version": "v0.9.0-beta2", "version_from": "release",
         "size": 4675888, "sha256": "dd" * 32},
        {"id": "ps4mount", "kind": "payload", "platform": "PS5", "shape": "elf",
         "file": "ps4mount.elf", "title": "PS4Mount", "repo": "gasb07/ps4mount",
         "asset": "ps4mount", "have": True, "version": "0.6.1", "version_from": "file",
         "size": 1492560, "sha256": "e8" * 32},
        {"id": "hyperhen", "kind": "payload", "platform": "PS5", "shape": "elf",
         "title": "HyperHEN", "repo": "Michele-M-Media/HYPERHEN", "asset": "HyperHEN",
         "ext": ".elf", "have": False, "offer": True, "version": "", "size": 0},
        {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "shape": "elf",
         "file": "PKG-MUTANT-SHOP.elf", "ours": True, "title": "PKG MUTANT SHOP",
         "repo": "XavyProd-Git/pkg-mutant-shop", "asset": "pkg-mutant-shop", "have": True,
         "version": "3.99.2", "version_from": "file", "size": 50101080, "sha256": "33" * 32},
    ]

    def _ua(tag, *assets):
        return {"tag": tag, "url": "u", "published": "2026-10-22",
                "assets": [{"name": n, "size": z, "digest": "sha256:" + d} for n, z, d in assets]}

    _UUP = {
        "resonance": _ua("v01.41", ("Resonance-v01.41.pkg", 55443456, "47" * 32),
                         ("Resonance-v01.41-update.tar", 100, "48" * 32)),
        "ps4sx2": _ua("01.00", ("IV0000-PCSX20007_00-PS4SX2EMU0000001.pkg", 53149696, "0f" * 32)),
        "dolphinps4": _ua("v04.17", ("DolphinPS4-v04.17.pkg", 1, "11" * 32)),
        "ftpsrv": _ua("1.16-ng-stable", ("ftpsrv-ps4.elf", 166072, "aa" * 32),
                      ("ftpsrv-ps5.elf", 230640, "bb" * 32)),
        "ps4mount-ps4": _ua("v0.4.17-beta", ("ps4mount-ps4.elf", 2340160, "61" * 32),
                            ("ps4mount-ps4.bin", 2340624, "0b" * 32)),
        "psflycast": _ua("v1.3.0", ("PSFlyCast-v1.3.0.zip", 21985830, "ef" * 32)),
        "mihawkos": _ua("v0.3-alpha", ("PPSA99170.zip", 9, "12" * 32)),
        "vita3k": _ua("alpha", ("PPSA99300.zip", 19523688, "be" * 32)),
        "onionhen": _ua("v0.9.0", ("OnionHEN.elf", 4676224, "1f" * 32)),
        "ps4mount": _ua("v0.6.1", ("ps4mount.elf", 1492560, "e8" * 32)),
        "hyperhen": _ua("v0.9.2", ("HyperHEN-v0.9.2.elf", 123456, "ab" * 32)),
        "pkg-mutant-shop": _ua("v3.99.4", ("PKG-MUTANT-SHOP.elf", 50, "34" * 32)),
    }
    _UCST = {
        # 2300000, NOT the v0.4.17 asset's 2340160: a console copy of the newest asset's length
        # IS that release whatever its note says (the PC's Send leaves the old note behind).
        "10.255.0.4": {"live": set(), "have": {"ftpsrv": 166072, "ps4mount": 2300000},
                       "have_v": {"ps4mount": "v0.4.16-beta"}, "kept": {}, "taken": {},
                       "version": "3.99.3"},
        "10.255.0.5": {"live": set(), "have": {"onionhen": 4675888, "ps4mount": 1490512,
                                               "hyperhen": 123456},
                       "have_v": {"ps4mount": "v0.5.1"}, "kept": {},
                       "taken": {"PPSA99300": "alpha"}, "version": "3.99.3"},
    }
    _ufleet = {
        "ps4": _UB("ps4", "PS4", "10.255.0.4",
                   [{"title_id": "DCST00001", "app_ver": "01.39", "install_status": 0},
                    {"title_id": "PCSX20007", "app_ver": "01.00", "install_status": 0}]),
        "ps5": _UB("ps5", "PS5", "10.255.0.5",
                   [{"title_id": "PPSA99247", "app_ver": "01.002.064", "install_status": 0},
                    {"title_id": "PPSA99170", "app_ver": "01.000.000", "install_status": 0},
                    {"title_id": "PPSA99300", "app_ver": "01.000.000", "install_status": 0}]),
    }
    _usrv = _ty.SimpleNamespace(
        cfg={}, fleet=_ty.SimpleNamespace(ids=lambda: list(_ufleet), bridge=_ufleet.get))
    _uh = _SU._DetachedHandler(_usrv)
    _usaved = (_SU.payload_engine.live_catalog, _SU.payload_engine.sweep_upstreams,
               _SU.payload_engine.console_state, _SU.payload_engine.remember_version)
    try:
        # (remember_version would write a proven version into the repo's known-versions.json.)
        _SU.payload_engine.remember_version = lambda *a, **k: True
        _SU.payload_engine.live_catalog = lambda cfg, web: ({"items": _UCAT}, "sig")
        _SU.payload_engine.sweep_upstreams = (
            lambda its, **kw: [dict(_UUP.get(i["id"]) or {"error": "x"}) for i in its])
        # (3.99.5: the PC asks with the page's ?stems= / ?ports= - see Handler._pl_cst.)
        _SU.payload_engine.console_state = lambda ip, timeout=6.0, **kw: _UCST.get(ip)

        def _ups(qs):
            _r = _uh._payloads_updates(qs)
            _doc = _r[0] if isinstance(_r, tuple) else _r
            return _doc, dict((r["id"], r) for r in (_doc.get("items") or []))

        _d4, _r4 = _ups({"console": ["ps4"]})
        ok(_d4.get("per_console") is True and _d4.get("console") == "ps4"
           and _d4.get("platform") == "PS4" and _d4.get("console_answered") is True,
           "?console=ps4 answers for the PS4, and says so", repr({k: _d4.get(k) for k in
                                                                  ("console", "per_console")}))
        ok(set(_r4) == {"resonance", "ps4sx2", "ftpsrv", "ps4mount-ps4"},
           "...every project the PS4 holds, including ones this PC's folder never had, and "
           "nothing it does not hold or that belongs to the other console", repr(sorted(_r4)))
        _rr = _r4.get("resonance") or {}
        ok(_rr.get("newer") is True and _rr.get("have") == "01.39"
           and _rr.get("have_from") == "installed",
           "Resonance installed at 01.39 is offered v01.41 - invisible on the PC lane before",
           repr({k: _rr.get(k) for k in ("have", "have_from", "newer", "why")}))
        _rs = _r4.get("ps4sx2") or {}
        ok(_rs.get("newer") is False and _rs.get("why") == "",
           "PS4SX2 at 01.00 against its only release, 01.00, is current - not 'open its page'",
           repr({k: _rs.get(k) for k in ("have", "newer", "why")}))
        _rf = _r4.get("ftpsrv") or {}
        ok(_rf.get("have_from") == "release" and _rf.get("have") == "1.16-ng-stable"
           and _rf.get("newer") is False,
           "a console copy of the folder's length is proved by the folder's checksum",
           repr({k: _rf.get(k) for k in ("have", "have_from", "newer")}))
        _rp = _r4.get("ps4mount-ps4") or {}
        ok(_rp.get("newer") is True and _rp.get("have") == "v0.4.16-beta"
           and _rp.get("have_from") == "taken" and _rp.get("asset") == "ps4mount-ps4.elf",
           "the PS4 port the console fetched itself is offered its next pre-release",
           repr({k: _rp.get(k) for k in ("have", "have_from", "newer", "asset")}))

        _d5, _r5 = _ups({"console": ["ps5"]})
        _rq = _r5.get("psflycast") or {}
        ok(_rq.get("newer") is True and _rq.get("have") == "01.002.064",
           "PSFlyCast installed at 01.002.064 is offered v1.3.0 (param_is_tag)",
           repr({k: _rq.get(k) for k in ("have", "have_from", "newer", "why")}))
        _rm = _r5.get("mihawkos") or {}
        ok(_rm.get("newer") is False and _rm.get("why") == "cannot-compare"
           and _rm.get("app_version") == "01.000.000",
           "an app folder's own number without param_is_tag is never compared with a tag",
           repr({k: _rm.get(k) for k in ("have", "newer", "why", "app_version")}))
        _rv = _r5.get("vita3k") or {}
        ok(_rv.get("newer") is False and _rv.get("why") == "" and _rv.get("have_from") == "taken",
           "Vita3K's taken 'alpha' against the release 'alpha' is current",
           repr({k: _rv.get(k) for k in ("have", "newer", "why")}))
        _ro = _r5.get("onionhen") or {}
        ok(_ro.get("newer") is True and _ro.get("have") == "v0.9.0-beta2",
           "OnionHEN v0.9.0-beta2 is offered the v0.9.0 final", repr(_ro)[:200])
        _rk = _r5.get("ps4mount") or {}
        ok(_rk.get("newer") is True and _rk.get("have") == "v0.5.1"
           and _rk.get("have_from") == "taken",
           "the PS5 running a taken v0.5.1 PS4Mount is offered v0.6.1, whatever the folder holds",
           repr({k: _rk.get(k) for k in ("have", "have_from", "newer")}))
        _rh = _r5.get("hyperhen") or {}
        ok(_rh.get("have_from") == "release" and _rh.get("have") == "v0.9.2"
           and _rh.get("newer") is False,
           "a console copy with no note is proved by ITS OWN length", repr(_rh)[:200])
        _rw = _r5.get("pkg-mutant-shop") or {}
        ok(_rw.get("newer") is True and _rw.get("have") == "3.99.3",
           "our own row compares the build the console runs", repr(_rw)[:200])

        _dn, _rn = _ups({})
        ok(set(_rn) == {"ftpsrv", "onionhen", "ps4mount", "pkg-mutant-shop"}
           and "per_console" not in _dn,
           "without ?console= the lane is what it was: this PC's folder", repr(sorted(_rn)))
        ok((_rn.get("ps4mount") or {}).get("have_from") == "release"
           and (_rn.get("ps4mount") or {}).get("newer") is False,
           "...where the folder's v0.6.1 is current, as it is for the folder")
        _dx, _rx2 = _ups({"console": ["xbox"]})
        ok(_dx.get("per_console") is False and _dx.get("console") == "" and set(_rx2) == set(_rn),
           "a console this PC does not know is answered as the folder, and says so",
           repr({k: _dx.get(k) for k in ("console", "per_console")}))
    finally:
        (_SU.payload_engine.live_catalog, _SU.payload_engine.sweep_upstreams,
         _SU.payload_engine.console_state, _SU.payload_engine.remember_version) = _usaved

    # ---- THE SHARED UPDATE-ROW CASES, THROUGH THE PC LANE (3.99.4) -------------------------------
    # tools/fixtures/update_rows_cases.json is ONE table of what the drawer must show for each case
    # read off the consoles and the real releases. tools/test_update_rows.py holds the page's own
    # lane to it; this holds the PC's. Each case becomes a catalogue item, a console that reports
    # exactly its facts, and an upstream answer; the companion's own _payloads_updates gives the
    # row, and the drawer's rule (the fixture's _README - phbUpsBuckets implements it) says where it
    # lands. The table is read here, not the page's test, so either side can change its harness.
    _ucp = os.path.join(HERE, "fixtures", "update_rows_cases.json")
    try:
        _UC = json.load(io.open(_ucp, encoding="utf-8"))
    except Exception as _e:
        _UC = {}
        ok(False, "the shared update-row cases can be read", repr(_e))
    _cases = _UC.get("cases") or []
    _ids = [c.get("id") for c in _cases]
    ok(len(_cases) >= 50 and len(set(_ids)) == len(_ids) and all(_ids),
       "the shared cases are there, each with its own id", "%d cases" % len(_cases))
    ok(all(c.get("lane") in ("pc", "console") and isinstance(c.get("item"), dict)
           and isinstance(c.get("release"), dict)
           and (c.get("expect") or {}).get("bucket") in ("rows", "unsure", "nowhere")
           and "have" in (c.get("expect") or {})
           and ((c.get("console") is None) == (c.get("lane") == "pc"))
           for c in _cases),
       "...every one with a lane, an item, a release and an expected bucket and have")
    ok(any(ln.startswith("THE DRAWER'S RULE") for ln in _UC.get("_README") or []),
       "...and the _README states the drawer's rule both lanes are bucketed by")

    # 3.99.5 (CONTRACT G2.6): the cases for consoles that report sha256s live under their own key,
    # so this 3.99.4 runner keeps reading `cases`. The table must hold what the contract lists;
    # the PC lane runs them once it reads api:2 answers (py-2) and the page once it does (page-2).
    _c95 = _UC.get("cases_3995") or []
    _i95 = [c.get("id") for c in _c95]
    ok(len(_c95) >= 12 and len(set(_i95)) == len(_i95) and not set(_i95) & set(_ids),
       "the 3.99.5 update-row cases are there, each with its own id", "%d" % len(_c95))
    ok(all(isinstance(c.get("item"), dict) and isinstance(c.get("release"), dict)
           and (c.get("expect") or {}).get("bucket") in ("rows", "unsure", "nowhere")
           and "have" in (c.get("expect") or {})
           and (c.get("answer") is None or isinstance(c["answer"], dict)) for c in _c95),
       "...each with an item, a raw console answer (or none), a release and an expected bucket")
    for _what, _pred in (
            ("a payload proven current by its sha",
             lambda c: c["item"].get("kind") == "payload" and c["expect"].get("have_from") == "bytes"
             and c["expect"]["bucket"] == "nowhere"),
            ("a same-length payload the sha says is not the release",
             lambda c: c["item"].get("same_size") and c["expect"]["bucket"] == "rows"
             and (c.get("answer") or {}).get("api") == 2),
            ("a same_size item a length must not prove (3.99.4 console)",
             lambda c: c["item"].get("same_size") and c.get("answer")
             and not c["answer"].get("api")),
            ("a package proven by its note's sha (ns)",
             lambda c: c["item"].get("shape") == "pkg" and c["expect"]["bucket"] == "nowhere"
             and any(t.get("ns") for t in ((c.get("answer") or {}).get("state") or {}).get("taken")
                     or [])),
            ("a moving tag re-published under the same name",
             lambda c: c["release"]["tag"] == c["expect"].get("have") and c["expect"]["bucket"] == "rows"),
            ("the folder-app bytes-differ row",
             lambda c: c["expect"].get("have_from") == "bytes-differ"),
            ("a folder row printed as this PC's",
             lambda c: (c.get("expect_page") or {}).get("prints") == "phb_on_pc"),
            ("a row whose pending sha is the release",
             lambda c: str((c.get("expect_page") or {}).get("prints") or "").startswith("q_next_")),
            ("RArch at an unchanged APP_VER, unproven: Send again, never current",
             lambda c: (c.get("expect_deliver") or {}).get("next") == "send-again"),
            ("RArch proven another build: reinstalled",
             lambda c: (c.get("expect_deliver") or {}).get("install_reinstall") == 1)):
        ok(any(_pred(c) for c in _c95), "the 3.99.5 cases cover %s" % _what)
    _cfp = os.path.join(HERE, "fixtures", "console_facts_cases.json")
    _r95 = __import__("subprocess").run([sys.executable, os.path.join(HERE, "test_console_facts.py"),
                                         "--fixture-only"], capture_output=True, text=True,
                                        timeout=120)
    ok(os.path.exists(_cfp) and _r95.returncode == 0,
       "the console-facts table is sound and covers CONTRACT G2.1 (test_console_facts "
       "--fixture-only)", (_r95.stdout or "")[-300:])

    def _has(pred):
        return any(pred(c) for c in _cases)

    _cn = lambda c: c.get("console") or {}                                        # noqa: E731
    for _what, _pred in (
            ("PSFlyCast (major.minor)",
             lambda c: c["item"].get("param_is_tag") == "major.minor"),
            ("PSP5 (true)", lambda c: c["item"].get("param_is_tag") is True),
            ("Resonance (a package)", lambda c: c["item"].get("title_id") == "DCST00001"),
            ("Itemzflow (own_numbers) with a note and a proof",
             lambda c: c["item"].get("own_numbers") and _cn(c).get("note")
             and c["expect"].get("have_from") == "release"),
            ("Itemzflow with a note and no proof",
             lambda c: c["item"].get("own_numbers") and _cn(c).get("note")
             and c["expect"].get("have_from") == "taken"),
            ("Itemzflow with no note and no proof",
             lambda c: c["item"].get("own_numbers") and c.get("console") is not None
             and not _cn(c).get("note") and c["expect"]["bucket"] == "unsure"),
            ("Itemzflow read off its own download page",
             lambda c: c["item"].get("own_numbers") and c["release"].get("lane") == "direct"),
            ("RetroArch 01.00 against v1.0.0-beta.1",
             lambda c: c["item"].get("title_id") == "PPSA99169"
             and c["release"]["tag"] == "v1.0.0-beta.1" and c["expect"]["have"] == "01.00"),
            ("RetroArch 01.00 against the v1.0.0 final, unsure",
             lambda c: c["item"].get("title_id") == "PPSA99169" and c["release"]["tag"] == "v1.0.0"
             and c["expect"]["have"] == "01.00" and c["expect"]["bucket"] == "unsure"),
            ("MihawkOS (shape zip)", lambda c: c["item"].get("shape") == "zip"
             and c["item"].get("title_id") == "PPSA99170"),
            ("PS4-Xplorer 02.08 against 2.07", lambda c: c["item"].get("title_id") == "LAPY20009"
             and c["release"]["tag"] == "2.07"),
            ("a payload replaced by Send under an old note",
             lambda c: c["item"].get("kind") == "payload" and _cn(c).get("note")
             and c["expect"].get("have_from") == "release"),
            ("the y2jb placed file", lambda c: bool(c["item"].get("place"))),
            ("a versionless folder copy", lambda c: c["item"].get("have") is True
             and not c["item"].get("version")),
            # 4.0.0 (CONTRACT Tests E 4)
            ("stable_only under newer pre-releases, on both lanes",
             lambda c: c["item"].get("stable_only") and c["release"].get("older") and c["lane"] == "pc"),
            ("an item with no upstream, which gets no row",
             lambda c: c["item"].get("local_only") and (c.get("expect_400") or {}).get("row") is False),
            ("a newer pkg-zone package as long as the copy it replaces, its length stated and no checksum",
             lambda c: c["item"].get("source_api") == "pkg-zone" and c["item"].get("same_size")
             and c["expect"]["bucket"] == "rows" and c["lane"] == "pc" and any(
                 a["size"] == c["item"]["size"] and not a["digest"] for a in c["release"]["assets"])),
            ("a tag re-published with other bytes",
             lambda c: (c.get("expect_400") or {}).get("why") == "republished"),
            ("a tag with no number against a numbered copy",
             lambda c: c["release"]["tag"] == "latest" and c["expect"]["bucket"] == "nowhere"),
            ("a copy ahead of the newest release", lambda c: c["expect"]["bucket"] == "nowhere"
             and c["expect"].get("app_version") == "" and "ahead" in c["id"]),
            # THE LANE THE APP USES WITHOUT A TOKEN: GitHub's own release page, no sizes at all.
            ("GitHub's release page (every asset's size 0, a digest)",
             lambda c: c["release"].get("lane") == "github" and c["release"].get("assets")
             and all(not a.get("size") for a in c["release"]["assets"])
             and any(a.get("digest") for a in c["release"]["assets"])),
            ("a versionless copy sent over a note, proven by the page's digest",
             lambda c: c["item"].get("kind") == "payload" and not c["item"].get("version")
             and _cn(c).get("note") and c["id"].endswith("-web")
             and c["expect"].get("have_from") == "release"),
            ("a payload at this PC's length with no checksum pair, under a note",
             lambda c: c["item"].get("kind") == "payload" and _cn(c).get("note")
             and (_cn(c).get("payload") or {}).get("size") == c["item"].get("size")
             and not any(a.get("digest") for a in c["release"]["assets"])
             and c["expect"].get("have_from") == "release"),
            # ...AND A VERSIONLESS ONE: its note answers ("taken"), so only `same_bytes` keeps it from
            # being held to the checksum alone - which, with no digest, offered it for ever.
            ("a versionless copy at this PC's length under a note, no checksum pair",
             lambda c: c["item"].get("kind") == "payload" and not c["item"].get("version")
             and _cn(c).get("note")
             and (_cn(c).get("payload") or {}).get("size") == c["item"].get("size")
             and not any(a.get("digest") for a in c["release"]["assets"])
             and c["expect"].get("have_from") == "release"),
            ("a payload at this PC's length whose checksum is not the release's",
             lambda c: c["item"].get("kind") == "payload" and c.get("console") is not None
             and (_cn(c).get("payload") or {}).get("size") == c["item"].get("size")
             and c["expect"]["bucket"] == "rows" and any(
                 a.get("size") == c["item"].get("size") for a in c["release"]["assets"]))):
        ok(_has(_pred), "the shared cases cover %s" % _what)
    ok(any(ln.find("WITHOUT A TOKEN") >= 0 and ln.find("SIZES") >= 0
           for ln in _UC.get("_README") or []),
       "...and the _README says a GitHub release read without a token carries no sizes")

    def _facts(c):
        _it, _c = c["item"], c.get("console")
        if _c is None:
            return None, None
        _tid = str(_it.get("title_id") or "").upper()
        _cst = {"live": set(), "have": {}, "have_v": {}, "taken": {}, "kept": {}, "version": ""}
        _pay = _c.get("payload")
        if _it.get("kind") == "payload":
            if _pay:
                _cst["have"][_pay["stem"]] = _pay["size"]
                if _c.get("note"):
                    _cst["have_v"][_pay["stem"]] = _c["note"]
        elif _c.get("note"):
            _cst["taken"][_tid] = _c["note"]
        _apps = None
        if _c.get("apps", True):
            _apps = []
            if _c.get("installed") is not None:
                _apps.append({"title_id": _tid, "app_ver": _c["installed"], "install_status": 0})
        return _cst, _apps

    def _drawer(u):
        """The drawer's rule from the fixture's _README - phbUpsBuckets' contract."""
        if u.get("newer"):
            return "rows"
        if u.get("error"):
            return "probs"
        if not u.get("why"):
            return "nowhere"
        _held = u.get("app_version") or u.get("have") or ""
        if u.get("why") == "cannot-compare" and u.get("app_version") and _held == u["app_version"]:
            return "unsure"
        if P.same_version(_held, u.get("tag")) or P.newer_than(_held, u.get("tag")):
            return "nowhere"
        return "unsure"

    def _rel(tag, name):
        return {"tag": tag, "url": "u", "published": "x", "assets": [{"name": name, "size": 1000}]}

    _pcrows = []
    _usaved = (_SU.payload_engine.live_catalog, _SU.payload_engine.sweep_upstreams,
               _SU.payload_engine.console_state, _SU.payload_engine.remember_version,
               _SU.payload_engine.running_exe, _SU.VERSION)
    # NO CONSOLE IS EVER TAUGHT FROM HERE (A9 posts to the console it read): the stand-in answers
    # carry shas this PC can name, and the address they came from is nobody's.
    _rec_saved = _SU.payload_engine.console_record
    _SU.payload_engine.console_record = lambda *a, **k: False
    try:
        _SU.payload_engine.remember_version = lambda *a, **k: True

        _rel_real = (_SU.payload_engine.github_latest, _SU.payload_engine.walk_back)

        def _lane_answer(it, rel):
            """What the PC's own lane makes of GitHub's RAW answer (a case's release carries `older`, the
            releases behind the newest): the pick runs before the row is built (E1 stable_only)."""
            _raw = dict(rel, published=str(rel.get("published_at") or "")[:10],
                        older=[dict(o, published=str(o.get("published_at") or "")[:10], url="u")
                               for o in rel["older"]])
            _SU.payload_engine.github_latest = lambda repo, **kw: dict(_raw)
            try:
                return dict(_SU.payload_engine.upstream_lanes(it)[0])
            finally:
                _SU.payload_engine.github_latest = _rel_real[0]

        def _one(it, cst, apps, rel, q, curated=None):
            if rel.get("older"):
                rel = _lane_answer(it, rel)
            _fl = {"c": _UB("c", it["platform"], "10.255.0.9", apps)}
            _sv = _ty.SimpleNamespace(cfg={}, fleet=_ty.SimpleNamespace(ids=lambda: list(_fl),
                                                                        bridge=_fl.get))
            # A CASE MAY CARRY THE CATALOGUE'S CURATED TABLE (4.0.0, D2): the family of a stem two
            # projects share is read out of it on both lanes, exactly as the shipped catalogue
            # carries it - so the lane is given the catalogue the case describes, not the real one.
            _catd = {"items": [it]}
            if curated is not None:
                _catd["curated"] = curated
            _SU.payload_engine.live_catalog = lambda cfg, web: (_catd, "sig")
            _SU.payload_engine.sweep_upstreams = lambda its, **kw: [dict(rel) for _i in its]
            _SU.payload_engine.console_state = lambda ip, timeout=6.0, **kw: cst
            _r = _SU._DetachedHandler(_sv)._payloads_updates(q)
            _doc = _r[0] if isinstance(_r, tuple) else _r
            return _doc, (_doc.get("items") or [None])[0]

        for _c in _cases:
            _cst, _apps = _facts(_c)
            _d, _row = _one(dict(_c["item"]), _cst, _apps,
                            dict(_c["release"], url="u", published="x"),
                            {"console": ["c"]} if _c["lane"] == "console" else {})
            # `expect_400` (4.0.0): what the 3.99.5 runners did not read - the reason and whether it is
            # counted, and `row` false: the lane gives NO row at all (an item with no upstream).
            _e4 = dict(_c.get("expect_400") or {})
            _want_row = _e4.pop("row", True) is not False
            _there = bool(_row)
            _row = _row or {}
            if _want_row:
                _pcrows.append((_c, _row))
            _e = dict(_c["expect"], **_e4)
            _got = {"bucket": _drawer(_row), "have": _row.get("have"),
                    "have_from": _row.get("have_from"), "app_version": _row.get("app_version"),
                    "why": _row.get("why"), "newer": _row.get("newer")}
            _bad = dict((k, (_e[k], _got.get(k))) for k in _e if _e[k] != _got.get(k))
            ok(not _bad and _there is _want_row
               and (_c["lane"] == "pc" or _d.get("per_console") is True),
               "PC lane, shared case %s: %s -> %s" % (_c["id"], _c.get("what"), _e["bucket"]),
               "%r; row %r" % (_bad, {k: _row.get(k) for k in ("have", "tag", "why", "newer",
                                                               "app_version", "have_from")}))

        # 3.99.5 (CONTRACT G2.6, A7.L): THE LEGACY SECTION OF cases_3995, THROUGH THE SAME LANE NOW.
        # Each row is a 3.99.4 console's raw /api/payloads answer, parsed by the real console_state
        # (served in place of the network), so the drawer row this PC builds for an old console is
        # pinned before any api:2 parse exists - same_size included: ShadowMountPlus fix1 at fix2's
        # exact length must be offered fix2, which neither console_have's "bytes beat note" nor the
        # console-length proof may undo. The api:2 rows join once the PC lane reads api:2 (py-2).
        _real_cs = _usaved[2]

        def _parse(ans):
            _body = json.dumps(ans).encode("utf-8")

            class _Rsp(object):
                def read(self, *a):
                    return _body

                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False
            _sv_open = P.urllib.request.urlopen
            P.urllib.request.urlopen = lambda *a, **k: _Rsp()
            try:
                return _real_cs("10.255.0.9")
            finally:
                P.urllib.request.urlopen = _sv_open

        _leg = [c for c in _c95 if c.get("answer") and not c["answer"].get("api")]
        ok(len(_leg) >= 5 and all(c.get("expect_con") for c in _leg)
           and {"same-size-legacy-length-no-proof", "legacy-ps4-goldhen-port"} <= {
               c["id"] for c in _leg},
           "the 3.99.5 table has its legacy section (A7.L), every row with the con it pins",
           repr(sorted(c["id"] for c in _leg)))
        # ...AND EVERY OTHER ROW OF THE TABLE NOW (py-2): the api:2 consoles, parsed by the same
        # console_state, and the console that never answered (its rows stay this PC's, "folder").
        _api2 = [c for c in _c95 if (c.get("answer") or {}).get("api") == 2]
        _never = [c for c in _c95 if c.get("answered") is False]
        ok(len(_api2) >= 10 and _never, "the 3.99.5 table runs its api:2 rows and a console that "
                                        "never answered through the PC lane",
           (len(_api2), len(_never)))
        for _c in _leg + _api2 + _never:
            _cst = _parse(_c["answer"]) if _c.get("answer") else None
            _it = dict(_c["item"])
            if (_c.get("pc") or {}).get("eboot_sha"):
                _it["eboot_sha"] = _c["pc"]["eboot_sha"]       # this PC's folder app's eboot.bin
            _d, _row = _one(_it, _cst, [dict(a) for a in _c.get("apps") or []],
                            dict(_c["release"], url="u", published="x"), {"console": ["c"]},
                            curated=_c.get("curated"))
            _row = _row or {}
            _e = _c["expect"]
            # `why` and `newer` are compared where a case names them (4.0.0: the D2 rows' reason).
            _got = {"bucket": _drawer(_row), "have": _row.get("have"),
                    "have_from": _row.get("have_from"), "app_version": _row.get("app_version"),
                    "why": _row.get("why"), "newer": _row.get("newer")}
            _bad = dict((k, (_e[k], _got[k])) for k in _e if _e[k] != _got.get(k))
            _ok_cst = (_cst is None) if _c.get("answered") is False else (_cst is not None)
            ok(_ok_cst and not _bad and bool(_row) and _d.get("per_console") is True,
               "PC lane, %s console, case %s -> %s" % (
                   "3.99.4" if _c in _leg else "silent" if _c in _never else "api:2",
                   _c["id"], _e["bucket"]),
               "%r; row %r" % (_bad, {k: _row.get(k) for k in ("have", "tag", "why", "newer",
                                                               "have_from")}))
            # A ROW WHOSE PENDING SHA IS THE RELEASE carries the pending block, so the drawer can
            # print what is left to do in place of an Update button (A8).
            _pp = str((_c.get("expect_page") or {}).get("prints") or "")
            # 4.0.0 (D1): a row that keeps its Update button because the press restarts carries the
            # same pending block - it is what tells the press to restart and not download again.
            if _pp.startswith("q_next_") or _c.get("expect_pending_release"):
                _dg = str(((_c["release"].get("assets") or [{}])[0]).get("digest") or "")
                _pd = _row.get("pending")
                # ...BY ITS DIGEST, OR - A RELEASE THAT STATES NONE (the -no-digest twin) - BY THE
                # NAME THE CONSOLE GIVES THE STAGED COPY, which is that release's tag.
                ok(isinstance(_pd, dict) and _row.get("pending_release") is True
                   and (("sha256:" + str(_pd.get("sha")) == _dg) if _dg else
                        P.same_version(str(_pd.get("v") or ""), _c["release"]["tag"])),
                   "PC lane, case %s: the row carries the pending copy that IS the release"
                   % _c["id"], repr((_row.get("pending_release"), _pd)))
        # ...and console_have itself: the length names a same_size project for nobody.
        _smp_l = {"kind": "payload", "platform": "PS5", "file": "shadowmountplus.elf",
                  "version": "1.7beta6-fix2", "size": 2517224, "have": True}
        _cst_l = {"have": {"shadowmountplus": 2517224}, "have_v": {"shadowmountplus": "1.7beta6-fix1"}}
        _ch_s = P.console_have(dict(_smp_l, same_size=True), "PS5", _cst_l, [])
        _ch_n = P.console_have(_smp_l, "PS5", _cst_l, [])
        ok((_ch_s.get("have"), _ch_s.get("from"), _ch_s.get("bytes")) == ("1.7beta6-fix1", "taken",
                                                                          False)
           and (_ch_n.get("have"), _ch_n.get("from"), _ch_n.get("bytes")) == ("1.7beta6-fix2",
                                                                              "folder", True),
           "console_have: this PC's length is this PC's bytes - unless the project is same_size, "
           "where the console's note answers", repr((_ch_s, _ch_n)))

        # A CONSOLE ROW'S app_version IS THAT CONSOLE'S. The folder holds an Itemzflow-like package
        # whose own number is 9.99; the console runs the release it took, v1.14.
        _iz = {"id": "itemz", "title": "Itemzflow", "kind": "homebrew", "platform": "PS4",
               "shape": "pkg", "ext": ".pkg", "title_id": "ITEM00001", "repo": "x/itemz",
               "have": True, "version": "9.99", "app_version": "9.99", "size": 7}
        _d, _row = _one(_iz, {"have": {}, "have_v": {}, "taken": {"ITEM00001": "v1.14"}},
                        [{"title_id": "ITEM00001", "app_ver": "1.14", "install_status": 0}],
                        _rel("v1.15", "Itemzflow-v1.15.pkg"), {"console": ["c"]})
        ok((_row or {}).get("have_from") == "taken" and (_row or {}).get("app_version") == "",
           "a console row never carries this PC's own number as the app's version",
           repr(_row)[:300])
        # ...nor does the folder's row: 9.99 is its `have`, ranked against v1.15 and found ahead.
        _d, _row = _one(_iz, None, None, _rel("v1.15", "Itemzflow-v1.15.pkg"), {})
        ok((_row or {}).get("app_version") == "" and (_row or {}).get("have") == "9.99"
           and (_row or {}).get("newer") is False and _drawer(_row or {}) == "nowhere",
           "...and the folder's row, whose 9.99 was ranked and is ahead, offers no downgrade",
           repr(_row)[:300])

        # OUR OWN ROW, PER CONSOLE, IS THAT CONSOLE'S. A console already on the newest ELF was drawn
        # "3.99.4 -> v3.99.4" with an Update button because THIS PC's exe was behind; the exe's own
        # update is the banner's business (update_ready). Without ?console= the row still answers
        # for the app doing the asking.
        _ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "shape": "elf",
                 "file": "PKG-MUTANT-SHOP.elf", "ours": True, "title": "PKG MUTANT SHOP",
                 "repo": "XavyProd-Git/pkg-mutant-shop", "asset": "pkg-mutant-shop", "have": True,
                 "version": "3.99.4", "version_from": "file", "size": 50, "sha256": "33" * 32}
        _SU.payload_engine.running_exe = lambda: r"C:\x\PKG-MUTANT-SHOP.exe"
        _SU.VERSION = "3.99.3"
        _orel = {"tag": "v3.99.4", "url": "u", "published": "x",
                 "assets": [{"name": "PKG-MUTANT-SHOP.elf", "size": 51, "digest": ""}]}
        _d, _row = _one(_ours, {"have": {}, "have_v": {}, "taken": {}, "version": "3.99.4"}, [],
                        _orel, {"console": ["c"]})
        _row = _row or {}
        ok(_row.get("newer") is False and _row.get("app_newer") is True
           and _row.get("app_have") == "3.99.3" and _row.get("have") == "3.99.4",
           "per console, our row is current for a console on the newest ELF - this PC's exe being "
           "behind stays in app_have/app_newer", repr({k: _row.get(k) for k in
                                                       ("have", "newer", "app_have", "app_newer")}))
        _d, _row = _one(_ours, {"have": {}, "have_v": {}, "taken": {}, "version": "3.99.3"}, [],
                        _orel, {"console": ["c"]})
        ok((_row or {}).get("newer") is True, "...and offered to a console that runs an older one",
           repr(_row)[:200])
        _d, _row = _one(_ours, None, None, _orel, {})
        ok((_row or {}).get("newer") is True and (_row or {}).get("app_newer") is True,
           "...while without ?console= the row is offered when this PC's exe is behind",
           repr(_row)[:200])

        # A CONSOLE WHOSE PLATFORM CANNOT BE TOLD gets the folder's answer, saying so - not
        # "for that console, nothing", which reads as "nothing to update".
        class _Blind(_UB):
            def is_ps4(self):
                raise IOError("no answer")

        _fl2 = {"c": _Blind("c", "PS5", "10.255.0.9", [])}
        _sv2 = _ty.SimpleNamespace(cfg={}, fleet=_ty.SimpleNamespace(ids=lambda: list(_fl2),
                                                                     bridge=_fl2.get))
        _SU.payload_engine.live_catalog = lambda cfg, web: ({"items": [_iz]}, "sig")
        _SU.payload_engine.sweep_upstreams = (
            lambda its, **kw: [_rel("v1.15", "Itemzflow-v1.15.pkg") for _i in its])
        _r = _SU._DetachedHandler(_sv2)._payloads_updates({"console": ["c"]})
        _doc = _r[0] if isinstance(_r, tuple) else _r
        ok(_doc.get("per_console") is False and _doc.get("console") == ""
           and len(_doc.get("items") or []) == 1,
           "a console whose platform cannot be told is answered as the folder, and says so",
           repr({k: _doc.get(k) for k in ("console", "per_console", "platform")}))
    finally:
        (_SU.payload_engine.live_catalog, _SU.payload_engine.sweep_upstreams,
         _SU.payload_engine.console_state, _SU.payload_engine.remember_version,
         _SU.payload_engine.running_exe, _SU.VERSION) = _usaved
        _SU.payload_engine.console_record = _rec_saved

    # THE PAGE'S OWN DRAWER, ON THE PC'S ROWS. The PC-served drawer is phbUpsBuckets over exactly
    # these rows, so the page's real function buckets each one too and must agree with the rule -
    # except the cases that wait for the page to test an app's own number BEFORE "the same release"
    # (page_side of 3.99.4: RetroArch's 01.00 is not v1.0.0). Those are listed, not hidden, each
    # with the bucket today's page gives it: the rule's bucket or that one, and nothing else.
    # 3.99.4: the page tests an app's own number first now, so nothing waits on it any more. Kept as
    # the place to list a case honestly if the page ever has to trail the PC lane again.
    _PAGE_PENDING = {}
    ok(set(_PAGE_PENDING) <= set(_ids), "every case waiting on the page is in the shared table",
       sorted(set(_PAGE_PENDING) - set(_ids)))
    _tsrc = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()

    def _pgfn(name):
        at = _tsrc.find("function %s(" % name)
        if at < 0:
            return ""
        d, j = 0, _tsrc.index("{", at)
        for k in range(j, len(_tsrc)):
            if _tsrc[k] == "{":
                d += 1
            elif _tsrc[k] == "}":
                d -= 1
                if d == 0:
                    return _tsrc[at:k + 1]
        return ""

    _tfn = [_pgfn(f) for f in ("phbUpsBuckets", "phbVerSame", "phbNewer")]
    ok(all(_tfn), "the page's drawer can be lifted out of it")
    import tempfile as _tmpT
    import subprocess as _subT
    _fT = _tmpT.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fT.write("\n".join(_tfn) + "\nvar X=" + json.dumps([r for _c, r in _pcrows]) + ";\n"
              "console.log(JSON.stringify(X.map(function(r){ var w=phbUpsBuckets([r],r.platform);\n"
              "  return w.rows.length?'rows':w.probs.length?'probs':w.unsure.length?'unsure':"
              "'nowhere'; })));\n")
    _fT.close()
    try:
        _rT = _subT.run(["node", _fT.name], capture_output=True, text=True, timeout=90)
    finally:
        os.unlink(_fT.name)
    ok(_rT.returncode == 0, "the page's drawer runs clean on the PC's rows", (_rT.stderr or "")[:300])
    if _rT.returncode == 0:
        _gT = json.loads(_rT.stdout)
        ok(len(_gT) == len(_pcrows), "...every PC row was bucketed by it")
        _waiting = []
        for (_c, _row), _b in zip(_pcrows, _gT):
            if _c["id"] in _PAGE_PENDING:
                ok(_b in (_drawer(_row), _PAGE_PENDING[_c["id"]]),
                   "the page's drawer puts the PC's row for %s where the rule does (%s) or where "
                   "it does today (%s)" % (_c["id"], _drawer(_row), _PAGE_PENDING[_c["id"]]),
                   "the page says %r" % _b)
                if _b != _drawer(_row):
                    _waiting.append(_c["id"])
                continue
            ok(_b == _drawer(_row),
               "the page's drawer puts the PC's row for %s where the rule does (%s)"
               % (_c["id"], _drawer(_row)), "the page says %r" % _b)
        if _waiting:
            print("  (page_side, not yet in web/index.html: phbUpsBuckets ranks an app's own number "
                  "as \"the same release\" for %s)" % ", ".join(sorted(_waiting)))

    # ---- THE EMBEDDED PAYLOADS' VERSIONS (tools/sync_payload_bins.py -> payload_versions.h) -----
    sys.path.insert(0, HERE)
    import sync_payload_bins as _SPB
    # THREE TABLES SINCE 3.99.5 (CONTRACT F4): the bundle's versions WITH their sha256, the
    # versions every proven sha256 names, and the restart policy the console applies by itself.
    def _hblock(txt, name):
        """The row lines of one table of a generated header."""
        at = (txt or "").find(" %s[]" % name)
        if at < 0:
            return []
        body = txt[txt.index("{", txt.index("=", at)) + 1:]
        return [ln.strip() for ln in body[:body.index("\n};")].split("\n") if ln.strip()]

    _HV, _HK, _HP, _HJ = {}, {}, {}, {}
    for _plat in ("PS5", "PS4"):
        _txt = _SPB.versions_header(_plat)
        ok(bool(_txt), "the %s versions header can be generated" % _plat)
        _lines = (_txt or "").split("\n")
        # REWRITTEN 4.0.0: D2 adds `from` to PAYLOAD_KNOWN (the project that published those bytes)
        # and the PAYLOAD_PROJECTS table {stem, from, marker}, one row per project of a stem two
        # projects share - four tables, four counts.
        # REWRITTEN 4.0.2: PAYLOAD_VERSIONS names the firmware each row is for (fw_lo, fw_hi; one row per bundle
        # row) and says so (PAYLOAD_VERSIONS_FW); PAYLOAD_KNOWN_FW gives the range of every known build.
        ok(_lines[0] == "/* generated by tools/sync_payload_bins.py from the catalogue - do not "
                        "edit */"
           and "static const struct { const char *file; const char *version; const char *sha256; "
               "int fw_lo; int fw_hi; } PAYLOAD_VERSIONS[] = {" in _lines
           and "#define PAYLOAD_VERSIONS_FW 1" in _lines
           and "static const struct { const char *sha256; const char *fw; } PAYLOAD_KNOWN_FW[] "
               "__attribute__((unused)) = {" in _lines
           and "static const struct { const char *stem; const char *sha256; const char *version; "
               "const char *from; } PAYLOAD_KNOWN[] __attribute__((unused)) = {" in _lines
           and "static const struct { const char *stem; const char *from; const char *marker; } "
               "PAYLOAD_PROJECTS[] __attribute__((unused)) = {" in _lines
           and "static const struct { const char *stem; const char *proc; unsigned char "
               "jailbreak, helper, game_guard; char on_update; } PAYLOAD_POLICY[] "
               "__attribute__((unused)) = {" in _lines
           and all("#define %s_COUNT ((int)(sizeof(%s)/sizeof(%s[0])))" % (t, t, t) in _lines
                   for t in ("PAYLOAD_VERSIONS", "PAYLOAD_KNOWN", "PAYLOAD_KNOWN_FW", "PAYLOAD_PROJECTS",
                             "PAYLOAD_POLICY")),
           "...in exactly the form both ELFs include (four tables, four counts)",
           repr(_lines[:3]))
        try:
            _disk = io.open(_SPB.VERSIONS_H[_plat], encoding="utf-8", newline="").read()
        except Exception:
            _disk = None
        ok(_disk == _txt, "the %s payload_versions.h on disk is what the catalogue says" % _plat)
        _bb = [(f, lo, hi) for f, _r, lo, hi in (_SPB.bundle_bands(_plat) or []) if f not in _SPB.OWN_PARTS]
        _vf = [re.match(r'\{ "([^"]+)", "([^"]*)", "([0-9a-f]{64})", (\d+), (\d+) \},$', ln)
               for ln in _hblock(_txt, "PAYLOAD_VERSIONS")]
        ok(_vf and all(_vf), "...each PAYLOAD_VERSIONS row is {file, version, sha256, fw_lo, fw_hi}",
           repr(_hblock(_txt, "PAYLOAD_VERSIONS"))[:300])
        _HVR = [(m.group(1), m.group(2), m.group(3), int(m.group(4)), int(m.group(5))) for m in _vf if m]
        # THE TABLE A CONSOLE ON 13.60 READS (a row for every firmware, or one that takes 13.60): one row per name
        _HV[_plat] = dict((f, (v, h)) for f, v, h, lo, hi in _HVR if (not lo or lo <= 1360) and (not hi or 1360 <= hi))
        ok(sorted((f, lo, hi) for f, _v, _h, lo, hi in _HVR) == sorted(_bb),
           "...one for every bundle row the %s carries but our own installer, with that row's firmware" % _plat,
           repr(sorted((f, lo, hi) for f, _v, _h, lo, hi in _HVR)))
        _odir = os.path.dirname(_SPB.BUNDLE[_plat])
        for _f, _rel, _lo, _hi in (_SPB.bundle_bands(_plat) or []):
            _hit = [h for f, _v, h, lo, hi in _HVR if (f, lo, hi) == (_f, _lo, _hi)]
            if _hit:
                ok(_hit[0] == _SPB.sha(os.path.join(_odir, _rel.replace("/", os.sep))),
                   "...with the sha256 of the very bytes the %s build embeds for %s (%s)" % (_plat, _f, _rel))
        # REWRITTEN 4.0.0 (D2): a fourth field, `from`. Groups 1-3 keep their meaning.
        _kf = [re.match(r'\{ "([^"]+)", "([0-9a-f]{64})", "([^"]+)", "([^"]*)" \},$', ln)
               for ln in _hblock(_txt, "PAYLOAD_KNOWN")]
        ok(_kf and all(_kf), "...each PAYLOAD_KNOWN row is {stem, sha256, version, from}",
           repr([ln for ln, m in zip(_hblock(_txt, "PAYLOAD_KNOWN"), _kf) if not m][:3]))
        _HK[_plat] = dict((m.group(2), (m.group(1), m.group(3))) for m in _kf if m)
        ok(len(_HK[_plat]) == len(_kf), "...one row per sha256 in the %s table" % _plat)
        # THE PROJECT OF EVERY KNOWN SHA IS THE ONE known-versions.json RECORDS FOR IT (D2), spelled
        # the catalogue's way - a C strcmp against PAYLOAD_PROJECTS.from must never miss on case.
        _kvf = json.load(io.open(os.path.join(ROOT, "assets", "payloads", "known-versions.json"),
                                 encoding="utf-8")).get("versions") or {}
        _cspell = {}
        for _sec in ("payloads", "homebrews"):
            for _ce in (json.load(io.open(CURATED, encoding="utf-8")).get(_sec) or {}).values():
                if isinstance(_ce, dict) and _ce.get("repo"):
                    _cspell.setdefault(str(_ce["repo"]).strip().lower(), str(_ce["repo"]).strip())
        _kbad = [(m.group(1), m.group(2)[:12], m.group(4)) for m in _kf if m
                 and (_kvf.get(m.group(2)) or {}).get("from")
                 and m.group(4) != _cspell.get(str(_kvf[m.group(2)]["from"]).lower(),
                                               _kvf[m.group(2)]["from"])]
        ok(not _kbad, "...and every %s row's `from` is the project known-versions.json records for "
                      "its sha, spelled as the catalogue spells it" % _plat, repr(_kbad[:4]))
        _HJ[_plat] = [re.match(r'\{ "([^"]*)", "([^"]*)", "([^"]*)" \},$', ln)
                      for ln in _hblock(_txt, "PAYLOAD_PROJECTS")]
        ok(_HJ[_plat] and all(_HJ[_plat]),
           "...each PAYLOAD_PROJECTS row is {stem, from, marker}", repr(_hblock(_txt, "PAYLOAD_PROJECTS"))[:200])
        # ONE NAME PER SHA (CONTRACT A3: two copies with the same sha carry the same version). A
        # bundle row is named in PAYLOAD_KNOWN by exactly its PAYLOAD_VERSIONS string, and that
        # string is the release known-versions.json proves for those bytes whenever it proves one.
        _kvb = json.load(io.open(os.path.join(ROOT, "assets", "payloads", "known-versions.json"),
                                 encoding="utf-8")).get("versions") or {}
        for _f, (_v, _h) in _HV[_plat].items():
            if _v:
                ok(_HK[_plat].get(_h, ("", ""))[1] == _v,
                   "...and every named bundle row is in PAYLOAD_KNOWN under the same name (%s %s: "
                   "%r / %r)" % (_plat, _f, _v, _HK[_plat].get(_h, ("", ""))[1]))
            if (_kvb.get(_h) or {}).get("version"):
                ok(_v == _kvb[_h]["version"],
                   "...named as known-versions.json names its bytes (%s %s)" % (_plat, _f),
                   "%r / %r" % (_v, _kvb[_h]["version"]))
        _pf = [re.match(r'\{ "([^"]+)", "([^"]*)", ([01]), ([01]), ([01]), \'([rsmou])\' \},$', ln)
               for ln in _hblock(_txt, "PAYLOAD_POLICY")]
        ok(_pf and all(_pf), "...each PAYLOAD_POLICY row is {stem, proc, jb, helper, guard, r|s|m|o|u}",
           repr(_hblock(_txt, "PAYLOAD_POLICY"))[:300])
        _HP[_plat] = dict((m.group(1), (m.group(2), int(m.group(3)), int(m.group(4)),
                                        int(m.group(5)), m.group(6))) for m in _pf if m)
    # THE PC'S FAMILY RULE AND THE CONSOLES' TABLE ARE ONE RULE (4.0.0, CONTRACT D2). The consoles
    # decide "is this stem shared by two projects" from PAYLOAD_PROJECTS; this PC decides it with
    # payloads.family_of over the catalogue. Every stem either side knows, both sides must name the
    # same projects with the same markers - or the PC would let through a write a console refuses.
    for _plat in ("PS5", "PS4"):
        _hrows = set((m.group(1), m.group(2), m.group(3)) for m in _HJ.get(_plat) or []
                     if m and m.group(1))
        _stems = set(P.item_stem(i) for i in items
                     if i["kind"] == "payload" and i["platform"] == _plat)
        _stems |= set(P.item_stem({"asset": c.get("asset")})
                      for c in (_cur.get("payloads") or {}).values()
                      if isinstance(c, dict) and c.get("asset"))
        _prows = set()
        for _st in _stems:
            for _m in (P.family_of(_st, _plat, _cur, items) or []):
                _prows.add((_st, _m["repo"], _m["marker"]))
        ok(_prows == _hrows,
           "payloads.family_of names the %s's PAYLOAD_PROJECTS rows exactly, stem for stem" % _plat,
           repr(sorted(_prows ^ _hrows))[:300])
    ok(set((m.group(1), m.group(2)) for m in _HJ.get("PS5") or [] if m and m.group(1))
       == {("kstuff", "EchoStretch/kstuff-lite"), ("kstuff", "EchoStretch/kstuff-ng"),
           ("kstuff", "Fenix46/kstuff-ng-14.xx")}
       and not [m for m in _HJ.get("PS4") or [] if m and m.group(1)],
       "...which today is kstuff-lite and Kstuff-NG on the PS5, and no family on the PS4",
       repr([m.groups() for m in _HJ.get("PS5") or [] if m]))
    _v5 = dict((f, v) for f, (v, _h) in _HV.get("PS5", {}).items())
    ok(_v5.get("ps4mount.elf") and _v5.get("onionhen.elf") and "pms-installer.elf" not in _v5,
       "every third-party payload the PS5 carries has its version; our own installer has no row",
       repr(_v5))
    # 4.0.2 - ON 13.60 AND BELOW THE PS5 READS 4.0.1's TABLE, ROW FOR ROW: the release, the sha256 and the name of every
    # build 4.0.1 carried (its payload_versions.h, written out here), and nothing else; on 14.xx the four builds made
    # for it, one row per name.
    # REWRITTEN 4.0.3, ON PURPOSE: 4.0.1's table LESS THE LEONIDA MENU. Its v0.7.1 is 35 MB, 17.9 MB packed, and does not fit
    # the PS5 build (build-wsl.sh stops at 62 MiB with 1.4 MB to spare), so the exe alone carries the menu (curated.json
    # `bundled_in`) and no row of the PS5 names any Leonida build, on any firmware; a console 4.0.2 wrote v0.6 to keeps that
    # copy (a stem with no row is no twin to sweep).
    # REWRITTEN 4.0.4, ON PURPOSE (CONTRACT D3): 4.0.1's rows, one per payload in its order and
    # under its names, each with the newest build its project published for 13.60 and below - ShadowMountPlus 1.17beta13b,
    # ftpsrv 1.16.2-ng and nanoDNS 0.4a (the 14.xx rows' builds), Kstuff-NG v1.05 (v1.06's kstuff.elf is untested there, by
    # its own notes), OnionHEN v1.0.0-beta10, Payload Manager v0.6.7, the WebKit autoloader installer v0.9.1;
    # PS4Mount v0.8.0 as it was.
    # (Watched red: run with 4.0.3's _t401 over the re-pinned table, all four firmwares below fail.)
    _t401 = {"shadowmountplus.elf": ("1.17beta13b", "ae28a25402ffa3d11edf0de835aab052d2514ac7b1a4b0a50c38ddb853b5986e"),
             "ftpsrv.elf": ("1.16.2-ng", "284783dbf014235c44904ed83a2900398576191ce49dc2ccdc258d802a35a673"),
             "nanodns.elf": ("0.4a", "9accb9763d126fd012eb75d870791d6ed104036424d63cefd7bbc37713b1f464"),
             "kstuff.elf": ("v1.05", "9eaf97eb17fe570ae8d30d553ff4b980252304ee06826070a5c565245e20bdcf"),
             "onionhen.elf": ("v1.0.0-beta10", "5da49a32c9b555e075834224e10ef788bf6b8fb0978ddb7dac501795b2b0f44b"),
             "pldmgr.elf": ("v0.6.7", "08a7d721f2f266f292cbb13d64d6b1e21f671b75e8d7c87b2cb098e9ccb844fb"),
             "webkit-autoloader-installer.elf": ("v0.9.1",
                                                 "ef36d77f5bc83fca3a580326c6cef74820b96321578d7d344ec246f858271904"),
             "ps4mount.elf": ("v0.8.0", "2f7d548cdb5c2beba631299fa9f1e5c18cca65c648443f9f36ffab9940a6a5ac")}
    _rows5 = [re.match(r'\{ "([^"]+)", "([^"]*)", "([0-9a-f]{64})", (\d+), (\d+) \},$', ln)
              for ln in _hblock(_SPB.versions_header("PS5") or "", "PAYLOAD_VERSIONS")]
    _rows5 = [(m.group(1), m.group(2), m.group(3), int(m.group(4)), int(m.group(5))) for m in _rows5 if m]
    for _fwn in (1360, 1000, 403, 100):
        _on = [(f, (v, h)) for f, v, h, lo, hi in _rows5 if (not lo or lo <= _fwn) and (not hi or _fwn <= hi)]
        ok(dict(_on) == _t401 and len(_on) == len(_t401),
           "4.0.4: a PS5 on firmware %d.%02d reads 4.0.1's rows of PAYLOAD_VERSIONS, each with the newest build for it - "
           "the builds this release carries" % (_fwn // 100, _fwn % 100), repr(_on))
    def _exe_alone(rows, cur=None):
        return (not [r for r in rows if r[0] == "leonidaloader.elf"]
                and "leonidaloader" not in _SPB.built_in_names("PS5", cur).values()
                and _SPB.carried_names("PS5", cur).get("leonidaloader.elf") == "leonidaloader")
    ok(_exe_alone(_rows5),
       "4.0.3: the Leonida Menu is carried by the exe alone - no PS5 row names a build of it, while the catalogue still says "
       "this app brings it", repr([r for r in _rows5 if "leonida" in r[0]]))
    # (the same rule on what a 4.0.2-shaped build would give it - the menu's row put back in the PS5 table, or
    #  bundled_in taken off its entry - is red, so the check above can fail)
    _cur_nb = json.loads(json.dumps(_SPB._curated()))
    _cur_nb["payloads"]["leonidaloader"].pop("bundled_in", None)
    _row_back = ("leonidaloader.elf", "v0.7.1", "c9742632003c7fa05a2c5fd17c2bd7265b35b3653144b91c15c639babd41abbc", 100, 1360)
    ok(not _exe_alone(_rows5 + [_row_back]) and not _exe_alone(_rows5, _cur_nb),
       "4.0.3: ...and the same rule is red for a PS5 table with the menu's row put back, and for an entry without bundled_in "
       "(control)", repr((_exe_alone(_rows5 + [_row_back]), _exe_alone(_rows5, _cur_nb))))
    _on14 = sorted((f, v, h[:8]) for f, v, h, lo, hi in _rows5 if lo and lo <= 1442 <= hi)
    ok(_on14 == [("ftpsrv.elf", "1.16.2-ng", "284783db"), ("kstuff.elf", "v1.06", "4774ca67"),
                 ("nanodns.elf", "0.4a", "9accb976"), ("shadowmountplus.elf", "1.17beta13b", "ae28a254")],
       "4.0.2: a PS5 on 14.42 reads one row for each of the four builds made for 14.xx, and no row made for 13.60",
       repr(_on14))
    _kfw = dict(re.match(r'\{ "([0-9a-f]{64})", "([^"]*)" \},$', ln).groups()
                for ln in _hblock(_SPB.versions_header("PS5") or "", "PAYLOAD_KNOWN_FW")
                if re.match(r'\{ "([0-9a-f]{64})", "([^"]*)" \},$', ln))
    # REWRITTEN 4.0.3 (U4 B2): the builds 4.0.2 carried for 13.60 and below alone - Leonida Menu v0.6 and PS4Mount v0.8.0 -
    # had no range of their own, and the console gave them their row's band anyway (pl_known_range): a Run the page offered
    # on 14.42 came back "made for 1.00-13.60". known-versions.json says so for exactly those bytes now, and for v0.7.1, which
    # was measured on 14.42: loaded, never started. VI-Patch v1.9.5 is a build nobody said a range of (control).
    # (4.0.3: NoUpdate v1.0.0 keeps the 6.00-13.60 its entry gave it until 4.0.2 - its project is gone, the entry
    # names no repo, so its record says it for those bytes - and Kstuff-ng-p2k, a kstuff for every firmware in one file, has
    # its own 1.00-14.42.)
    ok(_kfw.get("4774ca67f714d2ea2e26b7cd24f59ea949ecf51ecd3545908e84b903046df002") == "14.00-14.42"
       and _kfw.get("6dc551d67cbdf35fcaa5bf7f6f23c69e41b0304ebad8f32c5c5a19f1563663e3") == "1.00-13.60"
       and _kfw.get("e026e08c000faba8a9efc22e37380f689f4978133ed2bfaff7f2f7d863bb0d00") == "1.00-13.60"
       and _kfw.get("c4024da2a8e6e1958fb61c83de31e1427ddce7d9740f81f20db515cd6a8dccf0") == "-13.60"
       and _kfw.get("2f7d548cdb5c2beba631299fa9f1e5c18cca65c648443f9f36ffab9940a6a5ac") == "-13.60"
       and _kfw.get("c9742632003c7fa05a2c5fd17c2bd7265b35b3653144b91c15c639babd41abbc") == "-13.60"
       and _kfw.get("ff2443663899210b5a8aebf1fcac6c953d266f2ae10f2b8521866dce7df9d3cd") == "6.00-13.60"
       and _kfw.get("1f534836ca24a13cd904f239e2c197313e72277a782441e849c74e952f722b76") == "1.00-14.42"
       and "eb73a9fa21c6a35dd64bcc231e640bb06e7eb2a1233687849e7861ce20f83aa6" not in _kfw,
       "4.0.2: PAYLOAD_KNOWN_FW gives each Kstuff-NG v1.06 build its own firmware, and no range to a build nobody "
       "said one of (4.0.3: and the band 4.0.2 carried them in to Leonida Menu v0.6 and PS4Mount v0.8.0, NoUpdate v1.0.0 "
       "the range its entry gave it, Kstuff-ng-p2k its own)",
       repr(dict((h[:8], r) for h, r in _kfw.items()
                 if h[:8] in ("4774ca67", "6dc551d6", "e026e08c", "c4024da2", "2f7d548c", "c9742632", "ff244366",
                              "1f534836", "eb73a9fa"))))

    # PAYLOAD_KNOWN NAMES WHAT A CONSOLE HOLDS WITH NO NOTE. The measured cases: the PS5's
    # Payload Manager slot of PS4Mount is v0.5.1 (23ef9969) and its OnionHEN slot v0.0.12
    # (a5c8dafe) - both named only by the release digests --learn reads (CONTRACT F4, A9).
    _k5 = _HK.get("PS5", {})
    _k5p = dict((h[:8], v) for h, v in _k5.items())
    ok(_k5p.get("23ef9969") == ("ps4mount", "v0.5.1")
       and _k5p.get("a5c8dafe") == ("onionhen", "v0.0.12"),
       "the PS5 table names the measured PS4Mount v0.5.1 and OnionHEN v0.0.12 slots",
       repr([(h, v) for h, v in _k5p.items() if h in ("23ef9969", "a5c8dafe")]))
    _kvall = json.load(io.open(os.path.join(ROOT, "assets", "payloads", "known-versions.json"),
                               encoding="utf-8")).get("versions") or {}
    # XPSemu stopped publishing its helper at v3 and its entry declares none (CONTRACT E4). The two Alpha builds
    # of it known-versions.json proves keep their row, under their file's own name: a sha names one file.
    for _h, _rec in _kvall.items():
        if (str(_rec.get("asset") or "").lower().endswith(".elf")
                and "pkg-mutant-shop" not in str(_rec.get("from") or "").lower()):
            ok(_h in _HK.get("PS5", {}) or _h in _HK.get("PS4", {}),
               "every payload and helper version known-versions.json proves reaches a console "
               "table", "%s %s" % (_h[:12], _rec.get("asset")))
    ok(not [h for t in _HK.values() for h, (_s, _v) in t.items()
            if "pkg-mutant-shop" in str((_kvall.get(h) or {}).get("from") or "").lower()],
       "...and none of our own builds: ours is named by the version string inside it")
    ok(not [h for h, _x in _HK.get("PS4", {}).items()
            if str((_kvall.get(h) or {}).get("asset") or "").lower().endswith("-ps5.elf")]
       and not [h for h, _x in _HK.get("PS5", {}).items()
                if str((_kvall.get(h) or {}).get("asset") or "").lower().endswith("-ps4.elf")],
       "...and an asset that names one console goes to that console's table only")

    # PAYLOAD_POLICY IS THE CATALOGUE'S RESTART RULE, DERIVED HERE A SECOND WAY. The console has no
    # catalogue, so this table is all it knows about which stem is a HEN, a helper or OmniPad.
    for _plat in ("PS5", "PS4"):
        _want = {}
        for _i in items:
            if _i["kind"] != "payload" or _i["platform"] != _plat or _i.get("shape") == "file":
                continue
            # REWRITTEN 4.0.0 (D6): the two new words have letters of their own - never a word's first
            # letter, which made the WebKit installer's "run-once" a RESTART. The name a row lands under
            # (`file_as`, E5), and for an item with no upstream its key, is its stem.
            _st = P.proc_stem(_i.get("file_as") or _i.get("file")
                              or (str(_i.get("asset") or _i.get("id")) + ".elf"))
            _jb = 1 if _i.get("layer") == "jailbreak" else 0
            _ou = ("s" if _jb else {"restart": "r", "stage": "s", "manual": "m", "run-once": "o",
                                    "self-update": "u"}.get(str(_i.get("on_update") or ""),
                                                            "s" if _i.get("ours") else "r"))
            _want[_st] = (str(_i.get("proc") or ""), _jb, 0, 1 if _i.get("game_guard") else 0, _ou)
        for _i in items:
            if _i["kind"] != "homebrew" or _i["platform"] != _plat:
                continue
            for _x in _i.get("extras") or []:
                if str(_x.get("ext") or "").lower() == ".elf" and not _x.get("place"):
                    _st = P.proc_stem(str(_x.get("stem") or _x.get("asset") or "") + ".elf")
                    _want[_st] = (str(_x.get("proc") or ""), 0, 1, 0, "s")
        # 4.0.2: and every entry that only names a file this console may already run (ElKerninoStuff, the El Nino
        # installer), as tools/sync_payload_bins.py's _curated_rows gives it one - a row of the catalogue's goes first
        # (4.0.3: ShadowMountPlus, Payload Manager, OnionHEN and the WebKit installer name the PS5 now - curated platform -
        # and are rowed by their bundle row, as _curated_rows' `seen` skips them: an embedded entry names no file only)
        _rowed = set(os.path.splitext(os.path.basename(_rel))[0] for _f, _rel in (_SPB.bundle_rows(_plat) or []))
        for _k, _c in sorted((_cur.get("payloads") or {}).items()):
            if isinstance(_c, dict) and _names_only(_c) and P.curated_serves(_c, _plat) and _k not in _rowed:
                _jb = 1 if _c.get("layer") == "jailbreak" else 0
                _ou = ("s" if _jb else {"restart": "r", "stage": "s", "manual": "m", "run-once": "o",
                                        "self-update": "u"}.get(str(_c.get("on_update") or ""), "r"))
                _want.setdefault(P.item_stem(_c), (str(_c.get("proc") or ""), _jb, 0, 1 if _c.get("game_guard") else 0, _ou))
        ok(_HP.get(_plat) == _want,
           "the %s PAYLOAD_POLICY table is the catalogue's restart rule, row for row" % _plat,
           repr(sorted(set(_HP.get(_plat, {}).items()) ^ set(_want.items())))[:400])
    _p5 = _HP.get("PS5", {})
    ok(_p5.get("omnipad", ("",))[-1] == "m" and _p5.get("kstuff", ("",))[-1] == "s"
       and _p5.get("shadowmountplus") == ("", 0, 0, 1, "r")
       # REWRITTEN 4.0.0 (CONTRACT E4, D4, D6): XPSemu has no helper any more - PS5SX2's is the helper row -
       # and Payload Manager updates itself, the WebKit installer runs once.
       and _p5.get("xpsemu-helper") is None and _p5.get("ps5sxhelper") == ("", 0, 1, 0, "s")
       and _p5.get("ps4mount", ("",))[-1] == "m"
       and _p5.get("pldmgr", ("",))[-1] == "u" and _p5.get("pkg-mutant-shop", ("",))[-1] == "s"
       and _p5.get("webkit-autoloader-installer", ("",))[-1] == "o",
       "...OmniPad and ps4mount manual, kstuff staged, ShadowMountPlus guarded, PS5SX2's helper a helper, "
       "Payload Manager 'u' and the WebKit installer 'o'",
       repr({k: _p5.get(k) for k in ("omnipad", "kstuff", "shadowmountplus", "xpsemu-helper", "ps5sxhelper",
                                     "pldmgr", "webkit-autoloader-installer")}))
    # REWRITTEN 4.0.0 (CONTRACT E7.13): ...and on every payload with a `game` block, which works inside its game.
    _gst = set(P.item_stem(i) or i["id"] for i in items
               if i["kind"] == "payload" and (_cur["payloads"].get(i.get("curated_key") or i["id"])
                                               or {}).get("game"))
    # (4.0.3: eight - FGNG and Leonida Enhanced Edition)
    ok(set(_p5) | set(_HP.get("PS4", {})) >= set(P.GAME_GUARD) | _gst and len(_gst) == 8
       and all(v[3] == (1 if k in P.GAME_GUARD or k in _gst else 0)
               for t in _HP.values() for k, v in t.items()),
       "...and the game guard is set on exactly the game-guard set and the game items, on both consoles",
       repr(sorted(_gst)))

    # NOT FROM THE BUILD MACHINE'S FOLDER ALONE. The bundled payloads are not offered (`catalog`
    # unset), so the generated catalogue lists them only when the folder it was built from held
    # them: a PC missing kstuff would ship a PS5 with no PAYLOAD_POLICY row for it (never
    # restarted, "not-in-catalogue") and stop learning its releases, with every other gate green.
    # Built from a catalogue that holds NONE of the scanned payloads - only what is offered - every
    # table must come out exactly the same.
    _thin = [i for i in items if not (i["kind"] == "payload" and not i.get("offer"))]
    ok(len(_thin) < len(items) and any(i["kind"] == "payload" for i in _thin),
       "a catalogue without the folder's payloads can be made for this check")
    for _plat in ("PS5", "PS4"):
        ok(_SPB.policy_rows(_plat, _thin) == _SPB.policy_rows(_plat, items),
           "the %s PAYLOAD_POLICY does not depend on which payloads the build folder holds" % _plat,
           repr(sorted(set(_SPB.policy_rows(_plat, items)) - set(_SPB.policy_rows(_plat, _thin)))))
        ok(_SPB.version_rows(_plat, _thin) == _SPB.version_rows(_plat, items),
           "...nor its PAYLOAD_VERSIONS", repr(_SPB.version_rows(_plat, _thin))[:300])
        ok(_SPB.known_rows(_plat, _thin) == _SPB.known_rows(_plat, items),
           "...nor its PAYLOAD_KNOWN",
           repr(sorted(set(_SPB.known_rows(_plat, items)) ^ set(_SPB.known_rows(_plat, _thin))))[:300])
    ok(_SPB.learn_targets(_thin) == _SPB.learn_targets(items),
       "...and --learn asks the same repos for the same stems either way",
       repr(sorted(set(_SPB.learn_targets(items)) ^ set(_SPB.learn_targets(_thin)))))
    _p5t = dict((r[0], r) for r in _SPB.policy_rows("PS5", _thin))
    ok(all(s in _p5t for s in ("ftpsrv", "nanodns", "kstuff", "shadowmountplus", "pldmgr",
                               "onionhen", "webkit-autoloader-installer", "ps4mount",
                               "pkg-mutant-shop")),
       "...every payload the PS5 build embeds, and ours, has its row from curated.json alone",
       repr(sorted(_p5t)))

    # --learn READS RELEASES, NEVER RENAMES BYTES (offline: a release list it is handed).
    _kvl = {"aa" * 32: {"version": "v0.1", "from": "x/y", "asset": "a.elf"}}
    _rels = [{"tag_name": "v2", "assets": [
                 {"name": "foo-ps5.elf", "digest": "sha256:" + "bb" * 32},
                 {"name": "foo.elf.sha256", "digest": "sha256:" + "cc" * 32},
                 {"name": "Foo-v2.elf", "digest": "sha256:" + "aa" * 32},
                 {"name": "bar.elf", "digest": "sha256:" + "dd" * 32},
                 {"name": "MyHelper.elf", "digest": "sha256:" + "ee" * 32},
                 {"name": "foo.elf", "digest": ""}]},
             {"tag_name": "v3", "draft": True, "assets": [
                 {"name": "foo.elf", "digest": "sha256:" + "ff" * 32}]}]
    _add = _SPB.learn_from_releases("x/foo", _rels, {"stems": {"foo"}, "needles": {"myhelper"}},
                                    _kvl)
    ok(sorted(h[:2] for h, _r in _add) == ["bb", "ee"]
       and _kvl["aa" * 32]["version"] == "v0.1" and _kvl["bb" * 32]["version"] == "v2"
       and _kvl["bb" * 32] == {"version": "v2", "from": "x/foo", "asset": "foo-ps5.elf"},
       "--learn records a matching ELF by its digest, by stem or helper needle, and never "
       "replaces a sha, a checksum file, a draft or an asset with no digest",
       repr(_add))
    _tg = _SPB.learn_targets(items)
    ok(not [r for r in _tg if "pkg-mutant-shop" in r.lower()]
       and "itsPLK/ps5-y2jb-autoloader" not in _tg and "PS5Dev/Byepervisor-Reborn" not in _tg
       and "ps5sxhelper" in (_tg.get("Swordpdf/PS5SX2") or {}).get("needles", set())
       and "omnipad" in (_tg.get("diegobarbosaa/OmniPad-PS5") or {}).get("stems", set()),
       "...it asks every payload and helper repo but ours, a placed file and a source-only one",
       repr(sorted(_tg))[:300])
    _wdh = _tmpP.mkdtemp(prefix="pms-pv-")
    _hsaved = dict(_SPB.VERSIONS_H)
    try:
        for _plat in ("PS5", "PS4"):
            _SPB.VERSIONS_H[_plat] = os.path.join(_wdh, _plat + ".h")
            io.open(_SPB.VERSIONS_H[_plat], "w", encoding="utf-8", newline="\n").write(
                _SPB.versions_header(_plat))
        ok(_SPB.sync_headers(True) == [], "the drift check passes on a header that matches")
        io.open(_SPB.VERSIONS_H["PS4"], "w", encoding="utf-8", newline="\n").write(
            _SPB.versions_header("PS4").replace("1.16-ng-stable", "1.15"))
        ok(_SPB.sync_headers(True) == [os.path.relpath(_SPB.VERSIONS_H["PS4"], _SPB.ROOT)],
           "...and fails on one that does not", repr(_SPB.sync_headers(True)))
        # A payload the owner keeps that no bundle carries is not copied into the repo.
        _src = os.path.join(_wdh, "src")
        for _rel, _txt2 in ((("PS4", "ftpsrv", "ftpsrv-ps4.elf"), "220-Welcome to ftpsrv"),
                            (("PS4", "PS4Mount PS4", "ps4mount-ps4.elf"), "<PS4 IP>:8770")):
            _p = os.path.join(_src, "Payloads", *_rel)
            os.makedirs(os.path.dirname(_p), exist_ok=True)
            io.open(_p, "wb").write(ELF_HEAD + _txt2.encode())
        _w, _sk = _SPB.wanted(_src)
        ok([(_a, _b) for _a, _b, _c in _w] == [("PS4", "ftpsrv.elf")]
           and _sk == ["PS4/ps4mount-ps4.elf"],
           "only what a bundle header embeds is copied; the rest is named and left alone",
           repr((_w, _sk)))
    finally:
        _SPB.VERSIONS_H.update(_hsaved)
        _shP.rmtree(_wdh, ignore_errors=True)

    # ---- IDENTITY COMES FROM THE FILE, NOT ITS NAME --------------------------------------------
    # The owner renames things and said so. A payload called anything at all must keep its port,
    # its upstream and its jailbreak warning, and a version we can read from inside beats one
    # guessed from a filename.
    byc = [i for i in items if i["kind"] == "payload" and i.get("identified_by") == "content"]
    ok(len(byc) >= 7, "payloads are identified by what is inside them", "%d of them" % len(byc))
    for i in items:
        # A HELPER IS NOT RECOGNISED BY CONTENT BECAUSE THERE IS NOTHING TO RECOGNISE IT BY. This
        # rule is about the payloads the project curates: each has a marker recorded for it, so a
        # renamed file keeps its port, its upstream and its jailbreak warning. A helper ELF shipped
        # beside an emulator has no marker, no curated entry and no upstream - identifying it by
        # anything other than the folder it was downloaded into would mean matching it against
        # some other project's marker, which is worse than saying "folder".
        # ...AND AN OFFER HAS NO FILE TO LOOK INSIDE YET, while a placed file is not a binary at
        # all - it is recognised by the name and type its entry describes. Both say so in their
        # own fields (`offer`, shape "file") rather than being left out of the catalogue.
        if (i["kind"] == "payload" and not i.get("ours") and not i.get("helper_for")
                and not i.get("offer") and i.get("shape") != "file"):
            ok(i.get("identified_by") == "content",
               "every third-party payload is recognised by content", i["id"])
        # ...AND A PROJECT THAT PUBLISHES NO BINARY HAS NOTHING TO CARRY A MARKER. A marker is a
        # string read out of the file, so it can only be written down once there is a file to read
        # it out of: an entry marked source_only is listed precisely because there is none. Those
        # are matched by their folder, which is the same fallback the scan uses for anything it
        # has never seen - and the entry says so in its own note_key.
        if (i["kind"] == "payload" and i.get("offer") and i.get("shape") == "elf"
                and not i.get("source_only")):
            ok(bool(i.get("marker")),
               "an offered payload carries the marker it will be recognised by once it is here",
               i["id"])
    # THE VALUE IS NOT THE INVARIANT - the update button exists to change it, and pinning "0.5.0"
    # here meant a successful update turned this test red. What must hold is that these three are
    # read OUT OF THE BINARY and look like versions.
    import re as _re
    for want in ("kstuff-ng", "pldmgr", "webkit-autoloader-installer"):
        hit = [i for i in items if i["id"] == want]
        ok(bool(hit), "%s is in the catalogue" % want)
        if not hit:
            continue
        ok(hit[0].get("version_from") == "file",
           "%s's version comes from inside the file" % want, hit[0].get("version_from"))
        ok(bool(_re.match(r"^\d+\.\d+", str(hit[0].get("version") or ""))),
           "...and reads like a version", hit[0].get("version"))

    # ---- THREE IMPLEMENTATIONS OF "SAME PAYLOAD" MUST AGREE -------------------------------------
    # The PC (payloads.proc_stem), the page (phbStem) and both consoles (pm_stem / p4_stem) each
    # reduce a filename to a comparable stem, and they must produce the same answer or the panel
    # reports a live payload as stopped. Observed exactly that way: the bundled copies were renamed
    # to stable ids and three running payloads went grey because only two of the three knew.
    web = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    ok("function phbStem(" in web, "the page has a stem function")
    for src, fn in ((os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), "pm_stem"),
                    (os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"), "p4_stem")):
        txt = io.open(src, encoding="utf-8").read()
        ok(("static void %s(" % fn) in txt, "%s exists in %s" % (fn, os.path.basename(src)))
        ok(("%s(want, wstem" % fn) in txt,
           "...and the load route matches with it, not with strcmp on the filename")
    for name, want in (("ftpsrv-ps5.elf", "ftpsrv"), ("ftpsrv.elf", "ftpsrv"),
                       ("pldmgr_v0.5.2.elf", "pldmgr"), ("pldmgr.elf", "pldmgr"),
                       ("webkit-autoloader-installer_v0.5.1.elf", "webkit-autoloader-installer"),
                       ("webkit-autoloader-installer.elf", "webkit-autoloader-installer"),
                       # 3.99.5 (CONTRACT E8): the rule is a fixpoint. One pass left OmniPad's
                       # published OmniPad-PS5-1.0.4.elf as "omnipad-ps5" while its offer and the
                       # console lane's copy were "omnipad".
                       ("x-1.7beta7.elf", "x"), ("x_v0.6.1b.elf", "x"),
                       ("OmniPad-PS5-1.0.4.elf", "omnipad"), ("omnipad-ps5.elf", "omnipad"),
                       ("OmniPad-PS5.elf", "omnipad"), ("x-PS4-0.7.0.elf", "x")):
        ok(P.proc_stem(name) == want, "the PC reduces %s correctly" % name, P.proc_stem(name))
    _names = set()
    for _i in items:
        for _nm in (_i.get("file"), (str(_i["asset"]) + ".elf") if _i.get("asset") else ""):
            if _nm:
                _names.add(_nm)
        for _x in _i.get("extras") or []:
            if _x.get("asset"):
                _names.add(str(_x["asset"]) + ".elf")
    _notfix = [x for x in sorted(_names) if P.proc_stem(P.proc_stem(x) + ".elf") != P.proc_stem(x)]
    ok(len(_names) > 30 and not _notfix,
       "stem(stem(x) + '.elf') == stem(x) for every catalogue file and asset name", repr(_notfix))
    ok(len({P.item_stem({"asset": "OmniPad-PS5"}), P.proc_stem("OmniPad-PS5-1.0.4.elf"),
            P.proc_stem("omnipad-ps5.elf")}) == 1,
       "OmniPad's offer, its published file and the console lane's copy are one stem")

    # ---- ONE LIST, EVERY HOME (3.99.5, CONTRACT "Words") ---------------------------------------
    # The NEVER set (never staged at boot, never restarted), the game-guard set and GoldHEN's own
    # ports decide what a console may do to a running payload. Each is written out literally in
    # the companion, the page and the console header, and a list that differs in one home is a
    # restart one lane refuses and another performs. A home that has not got the list yet is named.
    _pms_keep = os.path.join(ROOT, "shared", "pms_keep.h")
    _keep_txt = io.open(_pms_keep, encoding="utf-8").read() if os.path.exists(_pms_keep) else ""
    _page_txt = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _c4_txt = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"),
                      encoding="utf-8").read()

    def _c_list(txt, name):
        m = re.search(r"\b%s\s*\[\s*\]\s*=\s*\{([^}]*)\}" % re.escape(name), txt)
        if not m:
            return None
        body = m.group(1)
        strs = re.findall(r'"([^"]*)"', body)
        return tuple(strs) if strs else tuple(int(x) for x in re.findall(r"\b\d+\b", body))

    def _js_list(txt, name):
        m = re.search(r"\bvar\s+%s\s*=\s*\[([^\]]*)\]" % re.escape(name), txt)
        if not m:
            return None
        body = m.group(1)
        strs = re.findall(r'"([^"]*)"', body)
        return tuple(strs) if strs else tuple(int(x) for x in re.findall(r"\b\d+\b", body))

    # REWRITTEN 4.0.0 (CONTRACT E7.13): seven stems join the NEVER set and one the game guard, in all three homes.
    # (4.0.3: and the El Nino autoloader installer, which the catalogue offers now - "an installer payload is staged or
    # run once, and never restarted" below asks it of every catalogue row that installs an app)
    ok(P.NEVER_AUTO == ("pldmgr", "pms-installer", "pkg-mutant-shop", "kstuff", "onionhen",
                        "hyperhen", "webkit-autoloader-installer", "ps5-linux-loader",
                        "byepervisor", "byepervisor-reborn", "byepervisor_reborn", "etahen",
                        "noupdate", "pswloader", "browserps5", "bazzite-bootc-loader", "ps4debug-ng",
                        "ps5debug-ng", "patch-bundle-loader-prospero", "eymenhuda-elninoautoloader",
                        # REWRITTEN 4.0.4: nexHEN, a homebrew enabler the catalogue offers now
                        "nexhen")
       and P.GAME_GUARD == ("shadowmountplus", "ps4mount", "nanodns", "kraken-mount")
       and P.P4_GOLDHEN_PORTS == (2121, 1337),
       "the companion carries the contract's three literal lists",
       repr((P.NEVER_AUTO, P.GAME_GUARD, P.P4_GOLDHEN_PORTS)))
    ok(bool(_keep_txt), "shared/pms_keep.h is there, and it is the console's home of the lists")
    # (REWRITTEN 4.0.4: and nexHEN, a homebrew enabler offered now)
    ok(P.ONCE_PER_BOOT == ("kstuff", "onionhen", "hyperhen", "byepervisor", "byepervisor-reborn", "byepervisor_reborn",
                           "etahen", "nexhen") == _c_list(_keep_txt, "PMS_ONCE_PER_BOOT") and set(P.ONCE_PER_BOOT) < set(P.NEVER_AUTO),
       "the payloads loaded once in one boot are one list in the companion and on the console, each of them one nothing starts by itself",
       repr((P.ONCE_PER_BOOT, _c_list(_keep_txt, "PMS_ONCE_PER_BOOT"))))
    # (REWRITTEN 4.0.4: and PS5Upload's helper, whose new copy takes the running one's place by itself)
    ok(P.SELF_REPLACING == ("omnipad", "kraken-mount", "patch-bundle-loader-prospero", "ps5upload")
       == _c_list(_keep_txt, "PMS_SELF_REPLACING"),
       "the payloads that take their own running copy's place are one list in the companion and on the console",
       repr((P.SELF_REPLACING, _c_list(_keep_txt, "PMS_SELF_REPLACING"))))
    _waiting = []
    for _plist, _homes in ((P.NEVER_AUTO, (("shared/pms_keep.h", _keep_txt, _c_list,
                                            "PMS_NEVER_AUTO", True),
                                           ("web/index.html", _page_txt, _js_list,
                                            "PHB_NEVER_AUTO", True))),
                           (P.GAME_GUARD, (("shared/pms_keep.h", _keep_txt, _c_list,
                                            "PMS_GAME_GUARD", True),
                                           ("web/index.html", _page_txt, _js_list,
                                            "PHB_GAME_GUARD", True))),
                           # server_ps4.c's list may be missing: it is named as not there yet until it is.
                           (P.P4_GOLDHEN_PORTS, (("web/index.html", _page_txt, _js_list,
                                                  "PHB_GOLDHEN_PORTS", True),
                                                 ("server_ps4.c", _c4_txt, _c_list,
                                                  "P4_GOLDHEN_PORTS", False))),
                           # (4.0.4) ...and the page's own list of those that take their running
                           # copy's place, which its Run reads (phbRunAgain): PS5Upload joined all three homes at once
                           (P.SELF_REPLACING, (("web/index.html", _page_txt, _js_list,
                                                "PHB_SELF_REPLACING", True),))):
        for _hname, _htxt, _hfn, _var, _required in _homes:
            _got = _hfn(_htxt, _var)
            ok(_got is not None or not _required, "%s declares %s" % (_hname, _var))
            if _got is None and not _required:
                _waiting.append("%s %s" % (_hname, _var))
                continue
            ok(_got == tuple(_plist), "%s's %s is the companion's list, item for item"
               % (_hname, _var), repr(_got))
    if _waiting:
        print("  (literal lists not in their home yet: %s)" % ", ".join(_waiting))

    # ---- THE CATALOGUE FIELDS OF 3.99.5 (CONTRACT F2) -------------------------------------------
    _cpl, _chb = _cur.get("payloads") or {}, _cur.get("homebrews") or {}
    _gg = sorted(k for k, v in list(_cpl.items()) + list(_chb.items())
                 if isinstance(v, dict) and v.get("game_guard"))
    # REWRITTEN 4.0.0 (CONTRACT E7.13): the five infrastructure entries - what mounts games, and the console's
    # DNS - and every PAYLOAD with a `game` block: it works inside the game it is made for, so nothing
    # restarts it while that game runs. (A homebrew game item, VCFG00001, is a package: no flag.)
    _ggi = ["kraken-mount", "nanodns", "ps4mount", "ps4mount-ps4", "shadowmountplus"]
    _ggg = sorted(k for k, v in _cpl.items() if isinstance(v, dict) and isinstance(v.get("game"), dict))
    ok(_gg == sorted(_ggi + _ggg) and len(_ggg) == 8 and "VCFG00001" not in _gg,     # (4.0.3: + ps5-fgng, leonida-ee)
       "game_guard is set on exactly the infrastructure entries and the game payloads", repr(_gg))
    # ...and the literal list in every home is the infrastructure's alone: a game item's guard is its flag.
    _ggs = {P.item_stem(i) for i in items if (i.get("curated_key") or i["id"]) in _ggi}
    ok(_ggs == set(P.GAME_GUARD),
       "...whose stems are the game-guard set, the literal list in every home", repr(_ggs))
    ok(all(i.get("game_guard") for i in items
           if i["kind"] == "payload" and P.item_stem(i) in P.GAME_GUARD),
       "...and every catalogue row of those stems carries the flag")
    _ou = dict((k, v.get("on_update")) for k, v in _cpl.items() if v.get("on_update"))
    # REWRITTEN 4.0.0 (CONTRACT E3, E4, E7.13): the table of the words this version writes. BrowserPS5's installer
    # stays "stage" until its run has been measured (H.5).
    ok(_ou == {"ftpsrv": "restart", "nanodns": "restart", "shadowmountplus": "restart",
               "ps4mount": "manual", "ps4mount-ps4": "restart", "pldmgr": "self-update",
               "webkit-autoloader-installer": "run-once", "pkg-mutant-shop": "stage",
               # ...and the two game payloads that name no process and refuse a second copy of themselves are never
               # restarted by this app, now that it can see them run.
               "omnipad-ps5": "manual", "vi-patch": "stage", "lpz-framegen": "manual", "ps5-mvfg": "stage",
               "ps-patch-system": "stage", "browserps5": "stage", "kraken-mount": "stage",
               "gtavi-unlockfps": "stage", "leonidaloader": "manual",
               # 4.0.2: the El Nino autoloader installer runs once, as PLK's does
               "elnino-autoloader": "run-once",
               # 4.0.3: the new entries are staged - two tools and two game payloads with a process of their own
               "prefbar": "stage", "hearbridge": "stage", "ps5-fgng": "stage", "leonida-ee": "stage",
               # 4.0.4: two tools whose restart would end a move or a copy under way are staged, and one that names no
               # process of its own and hands over to a new copy itself is never stopped by this app (Garlic
               # SaveMgr, the other such one, is left out of 4.0.4)
               "haul": "stage", "web-file-manager": "stage", "omnipad-ce": "manual",
               # 4.0.4: PS5Upload's helper - a new copy takes over from the running one by itself, and a
               # stop ends the installs and extractions it drives - is staged
               "ps5upload": "stage"},
       "on_update is written where the contract writes it, and nowhere else", repr(_ou))
    ok(all(v in P.ON_UPDATE for v in _ou.values())
       and P.ON_UPDATE == ("restart", "stage", "manual", "run-once", "self-update"),
       "...always one of the five words")
    for _i in items:
        if _i.get("installs"):
            ok(P.on_update_of(_i) in ("stage", "run-once") and P.item_stem(_i) in P.NEVER_AUTO,
               "an installer payload is staged or run once, and never restarted", _i["id"])
    for _i in items:
        if _i["kind"] == "payload" and _i.get("layer") == "jailbreak":
            ok(P.on_update_of(_i) == "stage", "a jailbreak-layer payload is only ever staged",
               _i["id"])
    ok(P.on_update_of({"layer": "jailbreak", "on_update": "restart"}) == "stage"
       and P.on_update_of({"ours": True}) == "stage" and P.on_update_of({}) == "restart"
       and P.on_update_of({}, helper=True) == "stage"
       and P.on_update_of({"on_update": "manual"}) == "manual"
       and P.on_update_of({"on_update": "run-once"}) == "run-once"
       and P.on_update_of({"on_update": " Self-Update "}) == "self-update"
       and P.on_update_of({"layer": "jailbreak", "on_update": "run-once"}) == "stage"
       and P.on_update_of({"on_update": "sometimes"}) == "restart",
       "on_update's defaults: the jailbreak layer always stages, ours and helpers stage, the rest "
       "restart - and the two 4.0.0 words are themselves")
    ok("changes over to it by itself within seconds" in _cpl.get("pldmgr", {}).get("note_update", "")
       and any(i.get("note_update") for i in items if i["id"] == "pldmgr"),
       "Payload Manager's tile says what its Update changes, and the row carries it")
    _ss = sorted(str(v.get("title_id") or k) for k, v in list(_cpl.items()) + list(_chb.items())
                 if isinstance(v, dict) and v.get("same_size"))
    # REWRITTEN 4.0.0 (CONTRACT E3): the new projects whose consecutive releases were measured at one length.
    # REWRITTEN 4.0.0 (CONTRACT E7.5): what is read out of pkg-zone - it states a length now, and no checksum.
    ok(_ss == ["APOL00004", "ATVX16001", "DCST00001", "ITEM00001", "LAPY20009", "LAPY20011", "MRCH00033",
               "VCFG00001", "XBOX00001", "XCLD00003",
               # 4.0.2: ElKerninoStuff 0.1.3-0.1.5, the El Nino installer 1.0.3-1.0.6, ftpsrv 1.16-ng-stable/.1/.2
               # 4.0.4: Haul 2.4.1-2.4.3 (1,427,040 bytes), Web File Manager 1.15-1.16 (1,019,312) - read out of their
               # release listings (Garlic SaveMgr, 2.0.11-2.0.12, is left out of 4.0.4)
               "elkerninostuff", "elnino-autoloader", "ftpsrv",
               "gtavi-unlockfps", "haul",
               "kraken-mount", "kstuff-ng", "lpz-framegen", "pldmgr", "ps-patch-system", "ps5-bazzite-deck", "ps5-mvfg",
               # 4.0.4: PS5Upload 14.0.17 and 14.0.18 (12,921,400 bytes), read out of its listing
               "ps5debug-ng", "ps5upload", "pswloader", "shadowmountplus", "web-file-manager"],
       "same_size is set on the projects whose releases share one length", repr(_ss))
    _ar = dict((k, v.get("app_root")) for k, v in _chb.items() if v.get("app_root"))
    # REWRITTEN 4.0.0 (CONTRACT E4): MihawkOS hardcodes the same folder since Alpha 10.
    ok(_ar == {"FAKE77031": "/data/homebrew", "PPSA99170": "/data/homebrew"},
       "app_root is used by Playden and MihawkOS only, and only as /data/homebrew", repr(_ar))
    # Every new field reaches a scanned row and an offered row alike - the two whitelists.
    # REWRITTEN 4.0.0: a homebrew is named by its TITLE ID, which its offer row and its downloaded
    # row both carry. "playden" is only the offer's id: once Playden was downloaded through the app
    # its row became FAKE77031 and this check failed on the folder's state, not on the whitelist -
    # a check that depends on what the owner has downloaded is not a check.
    for _fld, _rid in (("on_update", "shadowmountplus"), ("game_guard", "ps4mount"),
                       ("same_size", "pldmgr"), ("on_update", "omnipad-ps5"),
                       ("app_root", "FAKE77031"), ("same_size", "VCFG00001"),
                       ("game_guard", "ps4mount-ps4")):
        ok(any((i["id"] == _rid or (i["kind"] == "homebrew" and i.get("title_id") == _rid))
               and _fld in i for i in items),
           "the catalogue row of %s carries %s" % (_rid, _fld))
    _x2 = [i for i in items if i.get("title_id") == "PPSA99203"]
    ok(_x2 and [x.get("asset") for x in _x2[0].get("extras") or []] == ["PS5SXHelper"],
       "PS5SX2's helper is picked by PS5SXHelper, never its installer or -no-data-mount build")
    ok(P.pick_asset({"assets": [{"name": n} for n in ("PS5SX2-vk-285-177.zip",
                                                      "PS5SX2Installer.elf",
                                                      "PS5SXHelper-no-data-mount.elf",
                                                      "PS5SXHelper.elf")]},
                    {"kind": "payload", "platform": "PS5", "asset": "PS5SXHelper",
                     "ext": ".elf"}).get("name") == "PS5SXHelper.elf",
       "...which on vk-285-177's real asset list is PS5SXHelper.elf")
    ok(not [i for i in items if i.get("title_id") == "PPSA50011" and i.get("extras")],
       "PS5X360 asks for no extra any more: AutoLog is no longer published")
    _xp = [x for i in items if i.get("title_id") == "PPSA97358" for x in i.get("extras") or []]
    # REWRITTEN 4.0.0 (CONTRACT E4): XPSemu publishes no helper since v3; the stem rule is asked of the shape its
    # entry had (a generic "helper.elf" that lands under a name of its own).
    ok(_xp == [], "XPSemu asks for no helper any more: v3 publishes none", repr(_xp))
    ok(P.helper_stems({"extras": [{"asset": "helper", "ext": ".elf", "stem": "xpsemu-helper"}]})
       == [("xpsemu-helper", "")]
       and P.helper_stems({"extras": [{"asset": "PS5SXHelper", "ext": ".elf"},
                                      {"asset": "download0", "ext": ".dat", "place": "/x"}]})
       == [("ps5sxhelper", "")],
       "a helper's stem is its own `stem`, else its asset's; a placed or non-ELF extra has none")
    # A LENGTH NEVER PROVES A same_size PROJECT. ShadowMountPlus 1.7beta6-fix1 and -fix2 are both
    # 2,517,224 bytes; VCFG has six releases at 6,619,136.
    _smp = {"kind": "payload", "same_size": True, "size": 2517224, "sha256": ""}
    _ast = {"name": "shadowmountplus.elf", "size": 2517224, "digest": ""}
    ok(not P.proves_release(_ast, _smp)
       and P.proves_release(_ast, dict(_smp, same_size=False))
       and P.proves_release(dict(_ast, digest="sha256:" + "ab" * 32),
                            dict(_smp, sha256="ab" * 32))
       and not P.proves_release(dict(_ast, digest="sha256:" + "ab" * 32),
                                dict(_smp, sha256="cd" * 32)),
       "same_size: the length proves nothing, the sha256 still decides both ways")
    ok(not P.size_can_vouch({"same_size": True}) and not P.size_can_vouch({"ours": True})
       and P.size_can_vouch({}),
       "...and no send or seed shortcut takes a same_size length as the console's copy")
    # ...AND WHEN THE CONSOLE NAMES ITS COPY BY SHA (have_x, CONTRACT E5), THE SHA DECIDES - both
    # ways, for a same_size project too, whatever the two lengths say.
    _ccw = _tmpP.mkdtemp(prefix="pms-ccc-")
    try:
        _ccf = os.path.join(_ccw, "shadowmountplus.elf")
        io.open(_ccf, "wb").write(b"\x7fELF" + b"\x01" * 60)
        _ccs = P.sha256(_ccf)
        _ccsv = (P.local_path, P.console_state)
        P.local_path = lambda cfg, it: _ccf
        _ccst = [None]
        P.console_state = lambda ip, timeout=6.0: _ccst[0]
        try:
            _cci = {"kind": "payload", "platform": "PS5", "file": "shadowmountplus.elf",
                    "same_size": True}
            _ccb = _ty.SimpleNamespace(ip="10.255.0.9")
            _ccr = []
            for _hx in ({"sha": _ccs}, {"sha": "ab" * 32}, {"sha": ""}, None):
                _ccst[0] = {"have": {"shadowmountplus": 64},
                            "have_x": ({"shadowmountplus": _hx} if _hx is not None else {})}
                _ccr.append(P.console_copy_is_current(_ccb, {}, _cci))
            _ccst[0] = {"have": {"shadowmountplus": 64}, "have_x": {"shadowmountplus": {"sha": ""}}}
            _ccr.append(P.console_copy_is_current(_ccb, {}, dict(_cci, same_size=False)))
        finally:
            P.local_path, P.console_state = _ccsv
        ok(_ccr == [True, False, False, False, True],
           "the console's own sha says whether its copy is this PC's; with none reported a "
           "same_size length still proves nothing and another project's length still does",
           repr(_ccr))
    finally:
        _shP.rmtree(_ccw, ignore_errors=True)

    # ---- THE FIVE NEW ENTRIES (CONTRACT F5) -----------------------------------------------------
    _new = {"omnipad-ps5": ("payloads", "PS5"), "FAKE77031": ("homebrews", "PS5"),
            "XCLD00003": ("homebrews", "PS4"), "VCFG00001": ("homebrews", "PS4"),
            "VITA00003": ("homebrews", "PS4"),
            # 4.0.0, read out of the real packages: a file manager and Android TV 16 over pkg-zone, a save manager and
            # Wine over GitHub.
            "LAPY20011": ("homebrews", "PS5"), "ATVX16001": ("homebrews", "PS4"),
            "APOL00004": ("homebrews", "PS4"), "WINE00002": ("homebrews", "PS4")}
    for _k, (_sec, _pl) in _new.items():
        _e = (_cur.get(_sec) or {}).get(_k) or {}
        ok(_e.get("catalog") is True and _e.get("platform") == _pl and (_e.get("repo") or _e.get("source_index"))
           and _e.get("asset") and _e.get("ext") and _e.get("homepage") and _e.get("fw"),
           "%s is a complete entry for the %s" % (_k, _pl), repr(sorted(_e))[:200])
        ok(any(i.get("curated") and (i.get("curated_key") == _k or i.get("title_id") == _k
                                     or i.get("id") == _k) and i["platform"] == _pl
               for i in items),
           "...and the catalogue offers it")
    _om = _cpl.get("omnipad-ps5") or {}
    ok(_om.get("marker") == "OmniPad PS5 v%s-b%d Active!" and _om.get("on_update") == "manual"
       and "fdd8bc43" in (_om.get("note_marker") or "")
       and "00677d6c" in (_om.get("note_marker") or "") and not _om.get("ver_re")
       and _om.get("port") == 8095 and not _om.get("autostart"),
       "OmniPad: its start notice as the marker, checked in BOTH releases (hotfix1 and the "
       "beta-test build), manual, its dashboard port, never auto-started, no ver_re")
    _lx = _cpl.get("ps5-linux-loader") or {}
    ok(_lx.get("marker") == "SCK>B1-patch_hv-done" and "13.42" in (_lx.get("fw") or "")
       and "419b393f" in (_lx.get("note_marker") or "")
       and "2ecaaac6" in (_lx.get("note_marker") or ""),
       "the PS5 Linux loader is recognised by a string both of its builds carry (CONTRACT F1)",
       repr(_lx.get("marker")))
    _pmm = _cpl.get("ps4mount") or {}
    ok(all(h in (_pmm.get("note_marker") or "") for h in ("23ef9969", "e8730c81", "9a99fdeb")),
       "...and PS4Mount's note names the three builds its new marker was read out of")

    # ---- REINSTALL IS NARROWER THAN FORCE (3.99.5, CONTRACT 0.4 item 1) -------------------------
    # A release can be another build at the same APP_VER (RArch 1.22.2 across rarch-v1.22.2-N,
    # FPKGi 01.00 in every release), so _install skipped it as "already installed". `force` installs
    # it but also drops the space check, the hand-over debounce and the live-BGFT-job guard - the
    # guards built after a duplicate install onto a live job took a console down. `reinstall` skips
    # the already-installed refusal and nothing else. Run through the real _install, no console.
    import types as _tyR
    _rwd = _tmpP.mkdtemp(prefix="pms-reinstall-")
    try:
        _rkey = P.SERVE_PREFIX + "PS4-BGEN00070.pkg"
        _rpath = os.path.join(_rwd, "rarch.pkg")
        io.open(_rpath, "wb").write(b"\x7fCNT" + b"\x00" * 60)

        class _RB(object):
            def __init__(self):
                self.c, self.ip, self.name = {"id": "p4"}, "10.255.0.4", "PS4"
                self.asked = 0

            def is_ps4(self):
                return True

            def already_installed(self, kind, tid, version="", content_id="", pkg_bytes=0):
                self.asked += 1
                return "RArch is already installed on PS4"

            def console_apps(self, force=False):
                return [{"title_id": "BGEN00070", "app_ver": "1.22.2"}]

            def installed_titles(self):
                return ["BGEN00070"]

        _rb, _radded = _RB(), []
        _rsrv = _tyR.SimpleNamespace(
            fleet=_tyR.SimpleNamespace(ids=lambda: ["p4"], bridge=lambda c: _rb if c == "p4" else None),
            library=_tyR.SimpleNamespace(file_registry={_rkey: _rpath}, file_sizes={_rkey: 64},
                                         games=[]),
            queue=_tyR.SimpleNamespace(add=lambda t: (_radded.append(t), "job-%d" % len(_radded))[1],
                                       allow_ppc=False),
            engine=_tyR.SimpleNamespace(sources=[], resolve=lambda f: (None, None, None)),
            cfg={"companion": {"port": 8799}})
        _rh = _SU._DetachedHandler(_rsrv)
        _rspace = []
        _rh._space_refusal = lambda body, targets: (_rspace.append(1), _rspace_answer[0])[1]
        _rspace_answer = [None]
        _rbody = {"install_key": _rkey, "title_id": "BGEN00070", "kind": "base", "name": "RArch",
                  "version": "1.22.2", "size": 64, "console": "p4"}
        _r0, _c0 = _rh._install(dict(_rbody))
        ok(_r0.get("skipped") and _r0.get("reason") == "already_installed" and not _radded,
           "without reinstall, the same APP_VER is skipped as already installed", repr(_r0))
        _r1, _c1 = _rh._install(dict(_rbody, reinstall=1))
        ok(_r1.get("ok") and _r1.get("ids") and len(_radded) == 1
           and _radded[0].get("force") is False and _rspace,
           "with reinstall it is queued - with force off, so the debounce and the live-BGFT "
           "guard stay on, and after the space check ran", repr((_r1, _radded[-1:])))
        _rspace_answer[0] = "No drive on PS4 has room for it."
        _r2, _c2 = _rh._install(dict(_rbody, reinstall=1))
        ok(_c2 == 409 and _r2.get("error") == "no_space" and len(_radded) == 1,
           "...and a reinstall the console has no room for is still refused by the space check",
           repr(_r2))
        _rspace_answer[0] = None
        _r3, _c3 = _rh._install(dict(_rbody, reinstall=1, kind="update", title_id="CUSA00001"))
        ok(_r3.get("error") == "base_not_installed" and len(_radded) == 1,
           "...and an add-on still needs its base game", repr(_r3))
        # _payloads_act install forwards it for a package, and only for a package.
        _rcap = []
        _rh._install = lambda a: (_rcap.append(dict(a)), ({"ok": True, "ids": ["j"]}, 200))[1]
        _rh._pl_platform_of = lambda b: "PS4"
        _rh._pl_after_install = lambda *a, **k: []
        _rh._pl_partners = lambda *a, **k: []
        _rit = {"id": "BGEN00070", "kind": "homebrew", "platform": "PS4", "shape": "pkg",
                "title": "RArch", "title_id": "BGEN00070", "app_version": "1.22.2", "size": 64}
        _rh._pl_find = lambda i, p: dict(_rit)
        _rsv = (_SU._bridge_for, _SU.payload_engine.local_path, _SU.payload_engine.register_local)
        try:
            _SU._bridge_for = lambda srv, handler=None, body=None, want=None: _rb
            _SU.payload_engine.local_path = lambda cfg, it: _rpath
            _SU.payload_engine.register_local = lambda reg, sizes, cfg, it: True
            _rsrv.library.file_registry[P.serve_key(_rit)] = _rpath
            _rh._payloads_act("install", {"id": "BGEN00070", "platform": "PS4", "console": "p4",
                                          "reinstall": 1})
            _rh._payloads_act("install", {"id": "BGEN00070", "platform": "PS4", "console": "p4"})
            _rit["shape"] = "folder"
            _rit["platform"] = "PS4"
            _rh._pl_find = lambda i, p: dict(_rit, platform="PS5")
            _rh._pl_platform_of = lambda b: "PS5"
            _rsrv.library.file_registry[P.serve_key(dict(_rit, platform="PS5"))] = _rwd
            _SU.payload_engine.send_extras_saved = _SU.payload_engine.send_extras
            _SU.payload_engine.send_extras = lambda *a, **k: (True, "", 0)
            try:
                _rh._payloads_act("install", {"id": "BGEN00070", "platform": "PS5", "console": "p4",
                                              "reinstall": 1})
            finally:
                _SU.payload_engine.send_extras = _SU.payload_engine.send_extras_saved
                del _SU.payload_engine.send_extras_saved
        finally:
            (_SU._bridge_for, _SU.payload_engine.local_path,
             _SU.payload_engine.register_local) = _rsv
        # 3.99.5 (CONTRACT 0.4, 0.6): an app folder's delivery sends reinstall in place of the
        # force it used to send - a delivery never sends force - so it is forwarded there too.
        ok([c.get("reinstall") for c in _rcap] == [1, 0, 1]
           and all(not c.get("force") for c in _rcap),
           "the install verb forwards reinstall for a package and an app folder, and never turns "
           "it into force",
           repr([(c.get("reinstall"), c.get("force"), c.get("kind")) for c in _rcap]))

        # ...AND ON THE KEPT-COPY PATH. With no file on this PC the console's own kept package is
        # installed through the queue - a second _install call, which must carry the same narrow
        # flag (and never force), or a delivery from the console's copy ends "Send again".
        _rcap2 = []
        _rh._install = lambda a: (_rcap2.append(dict(a)), ({"ok": True, "ids": ["k"]}, 200))[1]
        _rpk = {"id": "BGEN00070", "kind": "homebrew", "platform": "PS4", "shape": "pkg",
                "title": "RArch", "title_id": "BGEN00070", "app_version": "1.22.2", "size": 64}
        _rh._pl_find = lambda i, p: dict(_rpk)
        _rh._pl_platform_of = lambda b: "PS4"
        _kpath = "/data/pkg-mutant-shop/homebrews/IV0000-BGEN00070_00-RARCH00000000000.pkg"
        _rsv2 = (_SU._bridge_for, _SU.payload_engine.local_path, _SU.payload_engine.register_local,
                 _SU.payload_engine.console_state, _SU.payload_engine.kept_match)
        try:
            _SU._bridge_for = lambda srv, handler=None, body=None, want=None: _rb
            _SU.payload_engine.local_path = lambda cfg, it: None
            _SU.payload_engine.register_local = lambda reg, sizes, cfg, it: False
            _SU.payload_engine.console_state = lambda ip, timeout=6.0: {"kept": {64: _kpath}}
            _SU.payload_engine.kept_match = lambda kmap, it: _kpath
            _rsrv.library.file_registry.pop(P.serve_key(_rpk), None)
            _k1 = _rh._payloads_act("install", {"id": "BGEN00070", "platform": "PS4",
                                                "console": "p4", "reinstall": 1})
            _k2 = _rh._payloads_act("install", {"id": "BGEN00070", "platform": "PS4",
                                                "console": "p4"})
        finally:
            (_SU._bridge_for, _SU.payload_engine.local_path, _SU.payload_engine.register_local,
             _SU.payload_engine.console_state, _SU.payload_engine.kept_match) = _rsv2
        ok([c.get("reinstall") for c in _rcap2] == [1, 0]
           and all(not c.get("force") for c in _rcap2)
           and all(c.get("install_key") == "local:" + _kpath for c in _rcap2)
           and all((_k[0] if isinstance(_k, tuple) else _k).get("from") == "console"
                   for _k in (_k1, _k2)),
           "...and the console's own kept copy is installed with the same flag, never as force",
           repr([(c.get("install_key"), c.get("reinstall"), c.get("force")) for c in _rcap2]))

        # ---- app_root (3.99.5, CONTRACT F2): Playden goes to /data/homebrew, once ----------------
        # Its own files are looked for at /data/homebrew/FAKE77031, and the mount lane puts a
        # folder app wherever its drive maps (ext1 by default). So the install branch names that
        # folder itself, and the mount lane takes a copy in another folder away once the new one is
        # whole (tools/test_one_copy.py runs the whole of it).
        _rcap3 = []
        _rh._install = lambda a: (_rcap3.append(dict(a)), ({"ok": True, "ids": ["m"]}, 200))[1]
        _pd = {"id": "FAKE77031", "kind": "homebrew", "platform": "PS5", "shape": "folder",
               "title": "Playden", "title_id": "FAKE77031", "app_root": "/data/homebrew",
               "size": 64}
        _pdx = dict(_pd, id="PPSA99810", title="PSBox", title_id="PPSA99810")
        _pdx.pop("app_root")
        _cur_it = [_pd]
        _rh._pl_find = lambda i, p: dict(_cur_it[0])
        _rh._pl_platform_of = lambda b: "PS5"
        _fsl, _asked_ls = {}, []
        _rb.fs_list = lambda path, timeout=15: (_asked_ls.append(path), _fsl.get(path))[1]
        _rb.up = lambda: True
        _rsv3 = (_SU._bridge_for, _SU.payload_engine.local_path, _SU.payload_engine.register_local,
                 _SU.payload_engine.console_state, _SU.payload_engine.send_extras)
        _cfg_saved = _rsrv.cfg
        _ar_out = []
        try:
            _SU._bridge_for = lambda srv, handler=None, body=None, want=None: _rb
            _SU.payload_engine.local_path = lambda cfg, it: _rwd
            _SU.payload_engine.register_local = lambda reg, sizes, cfg, it: True
            _SU.payload_engine.console_state = lambda ip, timeout=6.0: {
                "hb_root": "/mnt/ext1/homebrew", "caps": {"own_copy": 1}}
            _SU.payload_engine.send_extras = lambda *a, **k: (True, "", 0)
            for _x in (_pd, _pdx):
                _rsrv.library.file_registry[P.serve_key(_x)] = _rwd
            _body = {"id": "FAKE77031", "platform": "PS5", "console": "p4", "drive": "ext1"}
            _ar_out.append(_rh._payloads_act("install", dict(_body)))           # 1 placed
            _fsl["/mnt/ext1/homebrew/FAKE77031"] = [{"name": "eboot.bin", "dir": False, "size": 9}]
            _ar_out.append(_rh._payloads_act("install", dict(_body)))           # 2 a second copy
            _fsl.clear()
            _rsrv.cfg = dict(_cfg_saved, shadowmount={"scan_path": "/data/homebrew",
                                                      "scan_paths_by_drive": {
                                                          "internal": "/mnt/ext1/homebrew"}})
            _ar_out.append(_rh._payloads_act("install", dict(_body)))           # 3 remapped
            _rsrv.cfg = _cfg_saved
            _cur_it[0] = _pdx
            _ar_out.append(_rh._payloads_act("install", dict(_body, id="PPSA99810")))  # 4 no root
        finally:
            (_SU._bridge_for, _SU.payload_engine.local_path, _SU.payload_engine.register_local,
             _SU.payload_engine.console_state, _SU.payload_engine.send_extras) = _rsv3
            _rsrv.cfg = _cfg_saved
            del _rb.fs_list, _rb.up
        _ar = [(_o[0] if isinstance(_o, tuple) else _o, _o[1] if isinstance(_o, tuple) else 200)
               for _o in _ar_out]
        # REWRITTEN 4.0.0: a copy in the console's own root, and a PC whose drive settings send the internal drive
        # elsewhere, were refused (409), so the app stayed on the PC. It moves: into its own folder, named as
        # such, with the order to clear the copy elsewhere after it.
        ok([c.get("drive") for c in _rcap3] == ["internal", "internal", "internal", "ext1"]
           and [c.get("title_id") for c in _rcap3] == ["FAKE77031"] * 3 + ["PPSA99810"]
           and [(c.get("_root"), c.get("_one")) for c in _rcap3] == [("/data/homebrew", 1)] * 3 + [(None, None)]
           and all(a[1] == 200 for a in _ar),
           "an app_root app goes into its own folder, whatever the press named and whatever drive this PC's "
           "settings map; any other folder app keeps the drive it was given",
           repr([(c.get("title_id"), c.get("drive"), c.get("_root")) for c in _rcap3]))
        ok([c.get("reinstall") for c in _rcap3] == [0, 1, 0, 0] and "/mnt/ext1/homebrew/FAKE77031" in _asked_ls,
           "...one the console already has elsewhere is no 'already installed': it is sent, and moved",
           repr([c.get("reinstall") for c in _rcap3]))
    finally:
        _shP.rmtree(_rwd, ignore_errors=True)

    # ---- THE BUNDLES NAME THEIR FILES BY ID, NOT BY VERSION -------------------------------------
    # Every .incbin path is a literal, so a versioned filename there breaks the build the first
    # time the update button takes a new release. That is not hypothetical: it happened.
    for hdr in (os.path.join(ROOT, "ps5-app", "onconsole", "payload_bundle.h"),
                os.path.join(ROOT, "ps4-app", "onconsole", "payload_bundle_ps4.h")):
        txt = io.open(hdr, encoding="utf-8").read()
        for m in re.findall(r'\.incbin \\"" file', txt) or [""]:
            pass
        bad = re.findall(r'INCBIN\([^,]+,\s*"payloads/([^"]+)"', txt)
        for f in bad:
            ok(not re.search(r"[-_]v?\d+\.\d", f),
               "an embedded payload path carries no version", "%s in %s" % (f, os.path.basename(hdr)))

    # ---- EVERY PAYLOAD NAMES ITS VERSION, AND SAYS WHERE IT GOT IT ------------------------------
    # Some carry one in the binary; the rest are proven by being byte-for-byte the size of an asset
    # in an upstream release, and that proof is recorded so it ships to a console with no PC and no
    # internet. A blank where a version belongs is the thing this replaced.
    kv = json.load(io.open(os.path.join(ROOT, "assets", "payloads", "known-versions.json"),
                           encoding="utf-8")).get("versions") or {}
    for i in items:
        if i["kind"] != "payload" or i.get("ours"):
            continue
        if i.get("helper_for"):
            # A HELPER HAS NO UPSTREAM OF ITS OWN, so it has no version to name - see the block
            # below, which is the rule that does apply to it.
            continue
        if i.get("offer"):
            # NOTHING HAS BEEN DOWNLOADED, so there is no file whose version could be named. The
            # row says so itself - have:false, offer:true - and the version arrives with the file.
            ok(i.get("have") is False and not i.get("version"),
               "an offered payload claims no version it cannot have", i["id"])
            continue
        ok(bool(i.get("version")), "%s names a version" % i["id"], i.get("version"))
        ok(i.get("version_from") in ("file", "name", "release"),
           "...and says where it came from", "%s: %r" % (i["id"], i.get("version_from")))
        # REWRITTEN 4.0.0: A PLACED FILE'S RELEASE IS NAMED BY ITS FOLDER'S RELEASE NOTE (scan_group
        # reads mutant-release.json, which the app's own download writes), not by a sha record -
        # so the Y2JB archive the app itself updated (v1.1.0-ba879c8) failed here on the owner's
        # folder, not on a rule. No console names a placed file by its sha (its con block says
        # "placed"), so the record is not what ships its version. Every other release-proven
        # version is still held to its sha record; a placed one only when it has one.
        if i.get("version_from") == "release" and i.get("shape") != "file":
            ok(i.get("sha256") in kv,
               "a release-proven version is recorded by sha256", i["id"])
            ok(kv.get(i.get("sha256"), {}).get("version") == i.get("version"),
               "...and the record agrees with the catalogue", i["id"])
        elif i.get("version_from") == "release" and i.get("sha256") in kv:
            ok(kv[i["sha256"]].get("version") == i.get("version"),
               "...a placed file's sha record agrees with its release note", i["id"])
    # A recorded version belongs to ONE build of one file. Keyed by anything weaker and a different
    # build of the same project would inherit a version it never had.
    for sha in kv:
        ok(len(sha) == 64 and all(c in "0123456789abcdef" for c in sha),
           "known-versions is keyed by a full sha256", sha[:20])

    # ---- A JAILBROKEN PS4 WITH NO PAYLOAD RUNNING IS STILL THE CONSOLE -------------------------
    # The owner's report: on a new network the app never finds the PS4 and the address has to be
    # typed in. Three causes, all of them in the finder.
    #
    #   * discover_ps5 only accepted a host our own shop answered on, or one with Payload Manager
    #     on 8084. A PS4 that has just booted has neither - our payload does not survive a reboot -
    #     so it was invisible.
    #   * track_consoles returned before sweeping whenever every CONFIGURED console answered, so
    #     once the PS5 was adopted the PS4 was never looked for again.
    #   * the first fingerprint tried was GoldHEN's payload loader on 9090. Measured on the owner's
    #     console: it refused every connection for five probes in a row while FTP answered
    #     "220 GoldHEN FTP server v2.2" every time. A signal that is sometimes absent is not one.
    #
    # Driven against real sockets so no console needs to be awake.
    import socket as _sk
    import threading as _th
    import server as _S

    def _greeter(text, hold=0.4):
        """A socket that greets like an FTP server and then goes away. Returns its port."""
        srv = _sk.socket(_sk.AF_INET, _sk.SOCK_STREAM)
        srv.setsockopt(_sk.SOL_SOCKET, _sk.SO_REUSEADDR, 1)
        srv.bind(("127.0.0.1", 0))
        srv.listen(4)
        port = srv.getsockname()[1]

        def run():
            srv.settimeout(6)
            try:
                c, _ = srv.accept()
            except Exception:
                try:
                    srv.close()
                except Exception:
                    pass
                return
            try:
                if text:
                    c.sendall(text.encode("ascii"))
                import time as _t
                _t.sleep(hold)
            except Exception:
                pass
            finally:
                try:
                    c.close()
                except Exception:
                    pass
                try:
                    srv.close()
                except Exception:
                    pass

        t = _th.Thread(target=run)
        t.daemon = True
        t.start()
        return port

    # The companion's own source, read once: two of the assertions below are about what the code
    # DOES NOT do, and only the text can show that.
    _srvS = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    _srvD = _srvS
    # A port nothing is listening on, for the "no console here" answer.
    _dead = _sk.socket(_sk.AF_INET, _sk.SOCK_STREAM)
    _dead.bind(("127.0.0.1", 0))
    _deadport = _dead.getsockname()[1]
    _dead.close()

    _gh = _greeter("220 GoldHEN FTP server v2.2\r\n")
    ok(_S._identifies_as_ps4_jailbreak("127.0.0.1", timeout=2.0, ftp_ports=(_gh,)) is True,
       "a greeting that names GoldHEN identifies a jailbroken PS4")

    _other = _greeter("220 ProFTPD 1.3.5 Server ready\r\n")
    ok(_S._identifies_as_ps4_jailbreak("127.0.0.1", timeout=2.0, ftp_ports=(_other,)) is False,
       "...and somebody else's FTP server does not",
       "an open FTP port is not a console - that is why the NAME is required")

    ok(_S._identifies_as_ps4_jailbreak("127.0.0.1", timeout=1.0, ftp_ports=(_deadport,)) is False,
       "...and a host with nothing listening is not a console either")

    # THE FINGERPRINT MUST NOT TOUCH THE LOADER, which is the opposite of what it used to do. It
    # took a loader_port and asked it for /status as a second opinion; GoldHEN's BinLoader stops
    # listening when a connection brings it anything that is not an ELF, and it is the only lane
    # by which a new PS4 payload gets loaded. Read out of the source, because a signature with no
    # parameter still proves nothing about what the body does.
    _fsrc = _srvS.split("def _identifies_as_ps4_jailbreak(", 1)[1].split(chr(10) + "def ", 1)[0]
    ok("loader_port" not in _fsrc.split(chr(34) * 3, 2)[-1],
       "the jailbreak fingerprint never opens GoldHEN's loader",
       "it is the one lane that loads a new PS4 build, and a non-ELF connection kills it")
    # THE CODE, NOT THE COMMENTS. The body deliberately explains why that port is left alone -
    # "2121 answered five times out of five while 9090 refused five out of five" - and a comment
    # recording the measurement that chose the greeting is the opposite of a defect.
    _fcode = chr(10).join(ln.split("#", 1)[0]
                          for ln in _fsrc.split(chr(34) * 3, 2)[-1].splitlines())
    ok("9090" not in _fcode,
       "...and no line of its code names that port either",
       "the comments may, and should")

    # THE SWEEP MUST ASK. These are the two conditions that made the console invisible; both are
    # read out of the function rather than trusted to a comment.
    _dsrc = _srvD.split("def discover_ps5(", 1)[1].split(chr(10) + "def ", 1)[0]
    # THE PORTS TUPLE ITSELF, not the function's prose. Either way round, this has to read the
    # list rather than the comment above it, because the comment explains whichever answer is
    # current.
    #
    # AND THE ANSWER IS NOW THE OPPOSITE ONE. This asserted that the sweep PROBES 9090 - it was
    # there to find a PS4 that had just booted, since our payload does not survive a reboot. What
    # it actually did was open GoldHEN's BinLoader and close it again, 254 times, which stops that
    # loader listening; and the loader is the only way a new PS4 build gets loaded. The measured
    # alternative is better anyway: GoldHEN's FTP greeting answered five probes out of five on the
    # owner's console while 9090 refused five out of five, and 2121 and 1337 are both in the list
    # below. companion/payloads.py's own module header has said "never TCP-probe a PS4's :9090"
    # all along; two other files disagreed with it.
    _plist = _dsrc.split("ports = tuple(", 1)[1].split("))", 1)[0] if "ports = tuple(" in _dsrc else ""
    ok("9090" not in _plist, "the sweep does NOT probe GoldHEN's loader port",
       "ports = %s" % _plist.strip())
    ok("1337" in _plist and "2121" in _plist,
       "...and sweeps both FTP ports instead, which is how a payload-less PS4 is found",
       "the greeting names GoldHEN; the port alone proves nothing")
    ok("_identifies_as_ps4_jailbreak(" in _dsrc,
       "...and asks whether the host announces a PS4 jailbreak when our shop cannot be asked")
    ok('"loader"' in _dsrc,
       "...and reports which hosts were found that way, so a caller can tell a console that needs "
       "its payload from one that is ready")

    _tsrc = _srvD.split("def track_consoles(", 1)[1].split(chr(10) + "def ", 1)[0]
    # THE CONDITION, not merely the name. Reverting just the `if` left the two assignments above
    # it in place, so looking for the name anywhere in the function passed while the early return
    # was back.
    _guard = [ln for ln in _tsrc.splitlines() if ln.strip().startswith("if (not silent")
              or ln.strip().startswith("if not silent")]
    ok(bool(_guard), "the finder still has its cheap-half guard")
    ok(_guard and "_missing_plat" in _guard[0],
       "the finder keeps looking while a platform has no entry at all",
       "guard reads: %s" % (_guard[0].strip() if _guard else "<gone>"))
    ok("jb4" in _tsrc,
       "...and can follow or adopt a PS4 that has no payload running")
    ok("dict(seen).get(" in _tsrc,
       "...without assuming every match was a host our shop answered on",
       "dict(seen)[ip] raises for a PS4 matched by its jailbreak alone")

    # ---- `have` IS A FACT ABOUT THIS MACHINE, NOT THE ONE THAT BUILT THE APP --------------------
    # MEASURED on the owner's second PC: three PS4 homebrews reported have=true and from="peer" in
    # the same reply - "the file is in this folder" and "the file is on the other machine", about
    # one file. That PC held none of them; have=true came out of the baked catalogue, which is
    # generated by scanning the AUTHOR's folder and shipped inside all three artifacts.
    #
    # It is not cosmetic. The Download drawer keys "you already have this" on `have`, so it hid
    # all three, while `here` - computed honestly from the filesystem - made the tile say "Not on
    # this PC". When the other PC left the network there was nothing left but a refusal, on tiles
    # for programs the console already had installed. That is what the owner saw.
    #
    # Driven against a real folder holding exactly ONE of the catalogue's files, which is what
    # every PC looks like between its first download and its last.
    import shutil as _sh7
    import tempfile as _tf7
    _root7 = _tf7.mkdtemp(prefix="pms-gate-secondpc-")
    try:
        _cfg7 = {"payloads": {"root": _root7}}
        ok(P.source_root(_cfg7) == _root7, "a second PC's folder can be pointed somewhere else")
        # READ FRESH, AND PICKED DETERMINISTICALLY. `items` was loaded at the top of this run,
        # and ready_check regenerates the catalogue from the owner's live folder before getting
        # here - so a download finishing mid-run could leave the list this gate reasons about out
        # of step with the one on disk. This gate failed exactly once that way and passed six
        # times after; a check that depends on what the owner is doing is not a check.
        _items7 = json.load(io.open(CAT, encoding="utf-8"))["items"]
        _cand7 = sorted([_i7 for _i7 in _items7
                         if _i7.get("kind") == "homebrew" and _i7.get("shape") == "pkg"
                         and _i7.get("path")],
                        key=lambda _x: _x["path"])
        _held7 = _cand7[0] if _cand7 else None
        ok(_held7 is not None, "the catalogue has a package to stand in for the one file we hold")
        _hp7 = os.path.join(_root7, _held7["path"].replace("/", os.sep))
        os.makedirs(os.path.dirname(_hp7))
        io.open(_hp7, "wb").write(b"\0" * 2048)
        # (the row that describes this very file: a shipped row is held by its bytes, never by a name)
        _items7 = [dict(_x, size=2048, sha256=hashlib.sha256(b"\0" * 2048).hexdigest())
                   if _x is _held7 else _x for _x in _items7]

        _m7 = P._merged({"items": [dict(_x) for _x in _items7]}, {"items": []}, _cfg7)["items"]
        _lies7, _rows7 = [], 0
        for _r7 in _m7:
            if _r7.get("kind") != "homebrew" or not _r7.get("path"):
                continue
            _rows7 += 1
            _real7 = os.path.exists(os.path.join(_root7, _r7["path"].replace("/", os.sep)))
            if bool(_r7.get("have")) != _real7:
                _lies7.append("%s says have=%s, the file is %s"
                              % (_r7.get("title"), bool(_r7.get("have")),
                                 "there" if _real7 else "NOT there"))
        ok(_rows7 >= 4, "enough shipped entries to be worth checking", "%d row(s)" % _rows7)
        ok(not _lies7,
           "no shipped entry claims this machine holds a file it does not",
           "; ".join(_lies7[:4]))
        # ...AND NOT BY ANSWERING FALSE TO EVERYTHING, which would pass a check that only looked
        # for the lie.
        _mine7 = [_x for _x in _m7 if _x.get("path") == _held7.get("path")]
        ok(bool(_mine7), "the one file this machine holds is still in the catalogue")
        ok(_mine7 and bool(_mine7[0].get("have")),
           "...and still reports have=true, so this is not 'always false'")
    finally:
        _sh7.rmtree(_root7, ignore_errors=True)

    # ---- READING THE CATALOGUE MUST NOT CHANGE IT -----------------------------------------------
    # catalog() memoises the parsed shipped JSON and hands THE SAME nested dicts to every caller.
    # _merged() used to write `have` into them, so the second merge saw a catalogue whose entries
    # all read have=False, stopped collapsing the live offers onto them, and returned 36 rows for
    # a 29-row catalogue - seven programs twice over, DolphinPS4 among them. That is the pair the
    # owner was looking at: an offer row in the drawer and a tile reading "Not on this PC".
    #
    # The gate written for `have` an hour earlier could not see any of it, because it hands
    # _merged a freshly copied list and calls it once. This calls it twice on ONE shared object,
    # which is what the server does: the second merge is what a finished download triggers.
    _shared9 = {"items": [dict(_x) for _x in _items7]}
    _before9 = [bool(_x.get("have")) for _x in _shared9["items"]]
    _live9 = {"items": []}
    _r9a = P._merged(_shared9, _live9, None)
    _r9b = P._merged(_shared9, _live9, None)
    ok(len(_r9a["items"]) == len(_r9b["items"]),
       "reading the catalogue twice returns the same number of rows",
       "%d then %d" % (len(_r9a["items"]), len(_r9b["items"])))
    ok([bool(_x.get("have")) for _x in _shared9["items"]] == _before9,
       "...and leaves the shipped catalogue's own `have` untouched",
       "a merge that writes into it makes every later read disagree with the first")
    # AND NO PROGRAM MAY APPEAR TWICE. Keyed the way the panel keys a tile.
    _seen9 = {}
    _dupes9 = []
    for _x in _r9b["items"]:
        _k9 = (str(_x.get("platform") or "").upper(), _x.get("id"))
        _seen9[_k9] = _seen9.get(_k9, 0) + 1
        if _seen9[_k9] == 2:
            _dupes9.append("%s/%s" % _k9)
    ok(not _dupes9, "...and no program is listed twice", ", ".join(_dupes9[:6]))

    # ---- A FILE THAT ARRIVES AFTER THE SCAN IS STILL ON THIS PC ---------------------------------
    # The owner downloaded DolphinPS4 from the console, it landed in the answering PC's folder, and
    # pressing Install answered "DolphinPS4 is not on this PC." srv.library.file_registry is built
    # inside Library.scan(), and a scan is a moment: every file this panel downloads arrives after
    # it and nothing in the download lane triggers another, so the install route was reading a
    # snapshot as if it were the filesystem.
    _root8 = _tf7.mkdtemp(prefix="pms-gate-afterscan-")
    try:
        _cfg8 = {"payloads": {"root": _root8}}
        _it8 = {"id": "DLPH00010", "platform": "PS4", "kind": "homebrew", "shape": "pkg",
                "title_id": "DLPH00010", "file": "DolphinPS4-v04.00.pkg", "size": 0,
                "path": "Homebrews/PS4/DolphinPS4/DolphinPS4-v04.00.pkg"}
        _reg8, _sz8 = {}, {}
        ok(P.register_local(_reg8, _sz8, _cfg8, _it8) == "",
           "a file that is genuinely not here registers nothing", "%r" % (_reg8,))
        ok(not _reg8, "...and leaves the registry alone")
        _p8 = os.path.join(_root8, _it8["path"].replace("/", os.sep))
        os.makedirs(os.path.dirname(_p8))
        io.open(_p8, "wb").write(b"x" * 321)
        _k8 = P.register_local(_reg8, _sz8, _cfg8, _it8)
        ok(bool(_k8), "a file that arrived after the scan registers itself", "%r" % _k8)
        ok(_reg8.get(_k8) == _p8, "...under the path it is really at", "%r" % _reg8.get(_k8))
        ok(_sz8.get(_k8) == 321, "...with its real size", "%r" % _sz8.get(_k8))
        ok(_k8 == P.serve_key(_it8), "...and under the key the install lane will look up")
    finally:
        _sh7.rmtree(_root8, ignore_errors=True)

    # AND THE REFUSAL MUST NOT BE REACHABLE WITHOUT ASKING FIRST. Found by shape, not by a list:
    # every place in the payload routes that says "is not on this PC" has to sit in a block that
    # consulted the filesystem. A fifth one gets caught the day it is written.
    _srvA = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    _actsrc = _srvA.split("def _payloads_act(", 1)[1].split(chr(10) + "    def ", 1)[0]
    # ORDER, NOT DISTANCE. A character window is the wrong measure - it was satisfied by an
    # unrelated local_path() elsewhere in this long method, and it then broke the moment a second
    # legitimate check (the console's own copy) was added between the guard and the refusal. What
    # the rule actually says is: before this route tells the reader a file is nowhere, it must
    # have asked both places it could be.
    _ins = _actsrc.split('if what == "install":', 1)
    ok(len(_ins) == 2, "the install branch is still where this rule applies")
    _insb = _ins[1]
    ok('"%s is not on this PC."' in _insb,
       "the refusal this is about is still in the install branch")
    _at = _insb.index('"%s is not on this PC."')
    _before = _insb[:_at]
    ok("register_local(" in _before,
       "the install branch asks the filesystem before saying a file is nowhere",
       "nothing registers a local file before that refusal")
    ok("kept_match(" in _before,
       "...and asks whether the console is holding it",
       "the panel proves a console copy exists for the tile and then refuses anyway")
    # 3.99.5 (CONTRACT A7.1): A LENGTH NAMES NO PACKAGE OF A same_size PROJECT. Every public
    # XCloud4 package is 12,713,984 bytes; another title's package of that length is not it.
    _kmx = {12713984: "/data/pkg-mutant-shop/homebrews/Other-title.pkg",
            6619136: "/data/pkg-mutant-shop/homebrews/VCFG00001-v2.33.pkg"}
    ok(P.kept_match(_kmx, {"size": 12713984, "title_id": "XCLD00003", "same_size": True}) == ""
       and P.kept_match(_kmx, {"size": 12713984, "title_id": "XCLD00003"}) == _kmx[12713984]
       and P.kept_match(_kmx, {"size": 6619136, "title_id": "VCFG00001", "same_size": True})
       == _kmx[6619136],
       "kept_match: a same_size project is found by its title id, never by its length alone")

    # ---- A HELPER ELF IS NOT CATALOGUED AT ALL, WHICH IS HOW 3.96.0 HAD IT ------------------
    # 688e679 catalogued every .elf found under Homebrews/ as kind:"payload", to give the two
    # helpers an emulator will not start without a Run button. It cost four tiles in the Payloads
    # grid named after other people's projects, and - because a helper has no repo - four rows in
    # the Download drawer that nothing could ever fetch, which is four of the five that badge
    # counted on a console with no PC. The owner's words: "Emulators, autologs and installers of
    # emulators shouldnt go there."
    #
    # NOTHING IS LOST, and that is the part worth asserting: send_extras still fetches each helper
    # from the curated `extras` list and sends it with its emulator, into the emulator's own folder.
    _helpers = [i for i in items if i.get("helper_for")]
    ok(not _helpers, "no helper ELF is catalogued as a payload of its own",
       "%d still are: %s" % (len(_helpers), ", ".join(h["id"] for h in _helpers)))
    _psrc = io.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    ok('if kind == "homebrew" and low.endswith(".elf"):' in _psrc
       and "A HELPER IS NOT CATALOGUED" in _psrc,
       "...and the branch that used to catalogue them says why it does not")
    ok("def send_extras" in _psrc,
       "...and the extras lane that actually delivers them is still there")

    # ---- A UDP SERVICE IS SEEN BY TAKING ITS PORT, NOT BY CONNECTING TO IT ----------------------
    # nanodns listens on UDP 53 and answers nothing sent to it from the LAN - measured against its
    # own spoofing domains on both consoles - so a TCP connect and a DNS query both report "nothing
    # there" while it is running. The owner started it from this panel and the tile stayed grey.
    nd = [i for i in items if i["id"] == "nanodns"]
    ok(len(nd) == 2, "nanodns is catalogued for both consoles", "%d" % len(nd))
    for i in nd:
        ok(int(i.get("port") or 0) == 53, "...on port 53", i.get("port"))
        ok(i.get("probe") == "udp", "...and is probed by binding, not by connecting", i.get("probe"))
        ok(not i.get("autostart"), "...and is still never auto-started")
    for src, table in ((os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), "PAYLOAD_BUNDLE"),
                       (os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"), "PS4_PAYLOAD")):
        txt = io.open(src, encoding="utf-8").read()
        ok("udp_port_taken" in txt, "%s tests a UDP port by binding it" % os.path.basename(src))
        # SO_REUSEADDR would make the bind succeed beside the running server, and the test would
        # answer "free" for ever - the same permanently-wrong shape as the 9021 port mix-up.
        i = txt.find("static int udp_port_taken")
        ok(i > 0 and "SO_REUSEADDR" not in txt[i:i + 1400],
           "...without SO_REUSEADDR, which would make it always say free",
           os.path.basename(src))
    for hdr, ent in ((os.path.join(ROOT, "ps5-app", "onconsole", "payload_bundle.h"), "nanodns.elf"),
                     (os.path.join(ROOT, "ps4-app", "onconsole", "payload_bundle_ps4.h"), "nanodns.elf")):
        txt = io.open(hdr, encoding="utf-8").read()
        line = [l for l in txt.splitlines() if '"nanodns"' in l and ent in l]
        ok(bool(line), "nanodns is in %s" % os.path.basename(hdr))
        if line:
            ok(" 53," in line[0], "...at port 53", line[0].strip()[:70])

    # ---- qparam() TAKES THE PATH, NOT THE REQUEST -----------------------------------------------
    # Handing it the whole request text still finds a "?" - in the request LINE - so it parses a
    # value with " HTTP/1.1" stuck on the end and silently matches nothing. The console then
    # answered "this build does not carry that one" about a payload it was holding. Every other
    # caller in both files passes rawpath; this makes sure they keep doing that.
    for src in (os.path.join(ROOT, "ps5-app", "onconsole", "server.c"),
                os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")):
        txt = io.open(src, encoding="utf-8").read()
        bad = re.findall(r"qparam\(\s*req\s*,", txt)
        ok(not bad, "no route reads a query parameter out of the raw request",
           "%s: %d call(s)" % (os.path.basename(src), len(bad)))

    # ---- A DEVICE WITHOUT THE FILES IS STILL PART OF THE FLEET ----------------------------------
    # The owner put the exe on a second PC and every tile read "not on this PC" with no status at
    # all - while the console next to it was carrying every payload and running half of them.
    # "This PC does not have it" and "nobody has it" are different answers.
    srv = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    ok("fleet_summary" in srv, "a companion advertises what it can hand over to peers")
    ok('"payloads": payloads_have' in srv, "...and it rides the federation reply")
    ok("peer_with(" in srv, "an action can find a peer that holds the file")
    ok("ask_peer(" in srv, "...and ask it to do the work")
    ok('it["from"]' in srv, "the list says WHERE each item would come from")
    for fn in ("fleet_summary", "peer_with", "ask_peer", "console_state"):
        ok(hasattr(P, fn), "payloads.%s exists" % fn)
    web = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    # What a tile says and its colour must not be gated on the file being local, or a payload running on the console
    # reads as out of reach from every other machine.
    i = web.find("function phbPaintTile(")
    j = web.find("function phbUpFor(", i)
    seg = web[i:j if j > i else i + 4000]
    # (3.99: "not reachable" is `absent` - not here AND nothing this PC could fetch it from - and it is worked out once.)
    # REWRITTEN 4.0.0: what the console itself holds is not out of reach either, nor what it can download - Run starts that copy.
    # (4.0.2: and a build this console's firmware refuses, phbFwNo, is out of reach too - nothing can be pressed on it)
    ok("var absent=phbFwNo(it) || (!it.here && !phbCanFetchFor(it) && !(it.con && it.con.held===true) && !(PHB.onConsole && phbFetchRun(it)));" in seg,
       "the tile calls something unreachable only when nobody can get it",
       "a file this PC can fetch, or the console holds, is one press away, not out of reach")
    # REWRITTEN 4.0.0: the state's words had a case for where the file is. They are the console's alone now (phbTileLine),
    # and the order is the colour's: at work wins over out of reach.
    cls = re.search(r'b\.className="row modtile phbtile tip "\+\(([^;]+);', seg)
    cls = cls.group(1) if cls else ""
    a, b = cls.find('on?"on"'), cls.find('absent?"na"')
    ok(a >= 0, "the tile decides the colour of one that is at work", cls)
    ok(b >= 0, "...and has one for the bytes not being reachable", cls)
    ok(a >= 0 and b >= 0 and a < b,
       "at work is decided BEFORE out of reach",
       "on at %d, absent at %d" % (a, b))
    # ...AND ITS WORDS NEVER ASK WHICH MACHINE HAS THE FILE, once the console answered - but for a file nobody publishes,
    # which its user has to bring.
    line = web[web.find("function phbTileLine("):]
    line = line[line.find('  var slotV="";'):line.find("\nfunction ")]
    where = [x for x in line.split("\n") if re.search(r"\bit\.(?:here|have)\b|\bpc_behind\b", x) and "it.local_only &&" not in x]
    ok(len(line) > 5000 and not where, "...and no line of a tile is decided by which machine has the file", "; ".join(where))

    # ---- THE CATALOGUE IS SMALL ENOUGH TO SHIP EVERYWHERE --------------------------------------
    # It rides inside both ELFs through gen_web_bundle.py's assets/ allow-list.
    sz = os.path.getsize(CAT)
    # REWRITTEN 4.0.4: 256 KiB, was 200. Fourteen entries more made it 227,468 bytes (191,166 in 4.0.3); both
    # ELFs carry it with its gzip copy (53,744 bytes, 45,564 before), so each build grows by about 44 KB for them.
    ok(sz < 256 * 1024, "the catalogue is small enough to embed", "%d bytes" % sz)

    # ---- EVERY CURATED ENTRY IS REACHED --------------------------------------------------------
    # A curated key nothing matches is a port, an upstream and a warning that silently do nothing.
    # ASKED OF THE REAL RESOLVER, not of a copy of its rules. There are four ways a curated entry
    # is reached - its key as a title id, its key as an item id, its key as the slug of the folder
    # name, and the title id it declares - and this check used to know two of them. Three entries
    # then went unreachable-looking the moment their items started being identified by title id
    # instead of folder slug, while they were in fact matching perfectly.
    cur = json.load(io.open(CURATED, encoding="utf-8"))
    # REWRITTEN 4.0.0: a test is in test mode (CONTRACT C0.2), where source_root({}) is a temporary
    # folder and never the owner's - so the folder these entries are reached in is asked of
    # default_source_root() (C7), which only ever reads it, as the catalogue's generator does.
    _scanned = P.scan(P.default_source_root(), cur)
    P.apply_curated(_scanned, cur)
    _used = set((i["kind"], i.get("curated_key")) for i in _scanned if i.get("curated_key"))
    _offered = set((i["kind"], i.get("id")) for i in items if i.get("have") is False)
    for kind, table in (("payload", cur["payloads"]), ("homebrew", cur["homebrews"])):
        for key, ent in table.items():
            if (kind, key) in _used:
                continue
            # An entry for something NOT downloaded yet is reached by available_items() instead,
            # and that is the whole point of it - so it counts as reached, by the other lane.
            ident = P.slug((ent or {}).get("title") or key) or key
            if kind == "payload" and _names_only(ent):
                # 4.0.2: AN ENTRY THAT ONLY NAMES A FILE (made for one console, never offered or carried -
                # ElKerninoStuff, the El Nino installer) is reached by a file carrying its marker, whatever
                # this PC's folder holds: one is written to a folder of its own here and scanned.
                ok(_reached_by_marker(key, ent, cur), "curated entry is reached, by the scan or by the offer list",
                   "%s/%s (by a file carrying its marker)" % (kind, key))
                continue
            ok((kind, ident) in _offered or (kind, key) in _offered,
               "curated entry is reached, by the scan or by the offer list",
               "%s/%s" % (kind, key))

    # ---- ONE FLEET: EVERY DEVICE, INCLUDING FOR OUR OWN ARTIFACTS ------------------------------
    # The owner put the exe on a second PC and read "Not on this PC" on our own shop tile, in both
    # console sections, while the console beside it was plainly running it. Three separate defects
    # met there, and each one is pinned on its own because fixing any two still leaves a wrong tile.
    eng = io.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    srv = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()

    # (1) THE EXE CARRIES THE PS4 ELF, so a PC with no source folder still holds those bytes.
    ok("def bundled_ours(" in eng, "our own artifacts have a second home: inside the exe")
    ok('"ps4-elf"' in eng and "_MEIPASS" in eng,
       "...resolved from the frozen bundle server.py already ships")
    _NXT = chr(10) + "def "
    _lp = eng.split("def local_path(", 1)[1].split(_NXT, 1)[0]
    ok("bundled_ours(item)" in _lp, "...and local_path falls back to it for an `ours` item")
    ok("frozen" in eng.split("def bundled_ours(", 1)[1].split(_NXT, 1)[0],
       "...only when frozen, so a dev checkout cannot claim a build it has not made")

    # (2) WHAT WE ADVERTISE INCLUDES OUR OWN. The PS5 ELF is 34 MB and deliberately not bundled, so
    # a second PC can only ever get it from the PC that built it - which means offering it.
    _fs = eng.split("def fleet_summary(", 1)[1].split(_NXT, 1)[0]
    ok('it.get("ours")' not in _fs.split("out.append", 1)[0],
       "our own artifacts are advertised to peers, not skipped")
    ok("not local_path(cfg, it)" in _fs, "...and what we cannot reach is still not advertised")

    # (2b) A PEER STANDS IN FOR OUR OWN APP WHATEVER BUILD IT HOLDS. A second PC's baked catalogue
    # records the size our ELF was when ITS exe was built, so requiring a byte-exact match made the
    # tile say "nobody has this" about a file on the same LAN. For a third-party payload the strict
    # match must stay: a peer holding a different ftpsrv is not a substitute for the one described.
    sys.path.insert(0, os.path.join(ROOT, "companion"))
    import payloads as _P
    _peer = [{"online": True, "name": "OTHER",
              "payloads": [{"id": "pkg-mutant-shop", "platform": "PS5", "size": 45350920},
                           {"id": "ftpsrv", "platform": "PS5", "size": 999}]}]
    ok(_P.peer_with(_peer, {"id": "pkg-mutant-shop", "platform": "PS5",
                            "size": 34139632, "ours": True}) is not None,
       "a peer offering a DIFFERENT build of our own app still counts")
    ok(_P.peer_with(_peer, {"id": "ftpsrv", "platform": "PS5", "size": 123}) is None,
       "...but a third-party payload still needs the byte-exact build")
    ok(_P.peer_with(_peer, {"id": "pkg-mutant-shop", "platform": "PS4",
                            "size": 0, "ours": True}) is None,
       "...and the platform is still part of the match")

    # (3) THE FEDERATION FLAG MUST NOT REPORT A CONFIG FIELD THAT GATES NOTHING. It said False on a
    # fully-paired machine, which is what sent the owner looking for a pairing fault that was not
    # there. Auto-discovery is unconditional; `enabled` now answers "are we federated?".
    _pr = srv.split('if path == "/api/federation/peers":', 1)[1][:1200]
    ok('"enabled": bool(_known)' in _pr,
       "/api/federation/peers reports whether peers were actually found")
    ok('"discovery": True' in _pr, "...and says discovery is always on")

    # ---- A MISSING FOLDER IS MADE, NOT REPORTED ------------------------------------------------
    # The owner's complaint: "our app is not creating the folders it needs in the users pc ... our
    # app needs to be intelligent about everything and if it doesnt find them it creates them."
    _d = tempfile.mkdtemp()
    try:
        # REWRITTEN 4.0.0 (CONTRACT C7): the folder is "Mutant Shop" and scan() reads Game Mods as
        # well; a 3.99.5-named folder gets no Game Mods (the C7 checks further down pin that).
        _root = os.path.join(_d, "Mutant Shop")
        _r = _P.ensure_source_tree({"payloads": {"root": _root}})
        ok(_r.get("ok"), "the payloads tree is created when it is missing")
        # READ BACK, NOT DERIVED FROM THE SAME CONSTANTS. A file goes into every folder the layout
        # creates and scan() is asked where it found things, so the folders that get CREATED and the
        # folders that get READ are checked against each other. Re-listing SCAN_TOPS + GAME_MODS -
        # the constants SOURCE_LAYOUT is built from - stayed green with scan() looking elsewhere.
        # PERTURBED: scan() reads Game Mods from "No Such Dir" (a perturbed payloads module) -> ...and the layout it creates is the one scan() walks
        _probe = os.path.join(_d, "read-back", "Mutant Shop")
        for _sub in _P.SOURCE_LAYOUT:
            _top = _sub.split(os.sep)[0]
            _f = os.path.join(_probe, _sub, "G", "x.zip" if _top == "Homebrews" else "x.elf")
            os.makedirs(os.path.dirname(_f))
            _body = (b"PK\x03\x04" + b"\x00" * 26) if _top == "Homebrews" else \
                (ELF_HEAD + _sub.encode("utf-8"))
            with io.open(_f, "wb") as _fh:
                _fh.write(_body)
        _read = set(os.path.join(*_i["path"].split("/")[:2]) for _i in _P.scan(_probe, {}))
        ok(set(_P.SOURCE_LAYOUT) == _read and len(_read) == 6,
           "...and the layout it creates is the one scan() walks",
           "created %s, read %s" % (sorted(_P.SOURCE_LAYOUT), sorted(_read)))
        for _sub in _P.SOURCE_LAYOUT:
            ok(os.path.isdir(os.path.join(_root, _sub)), "...%s exists on disk" % _sub)

        # AN EMPTY FOLDER IS NOT AN EMPTY CATALOGUE. This is the regression creating the folder
        # introduced: a PC with no folder used to fall into the "not a directory" branch and serve
        # the BAKED catalogue, which is what puts the whole fleet's payloads in front of a second
        # PC that holds none of the files. Create the folder and that branch stops being taken.
        _cat, _sig = _P.live_catalog({"payloads": {"root": _root}}, os.path.join(ROOT, "web"))
        ok(len(_cat.get("items") or []) > 0,
           "a freshly created, EMPTY folder still shows the fleet's payloads",
           "%d items" % len(_cat.get("items") or []))
    finally:
        shutil.rmtree(_d, ignore_errors=True)

    # ---- THE PANEL HEADER IS IN THE OWNER'S ORDER ----------------------------------------------
    # Back, the console toggle, the title, the updates dropdown, the close.
    _ui = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _hd = _ui.split('<header class="sethead phbhead">', 1)[1].split("</header>", 1)[0]
    _order = []
    for _id, _name in (("backPHB", "back"), ("phbTabs", "tabs"), ("phb_title", "title"),
                       ("phbDropBtn", "files"), ("phbGetdrop", "get more"), ("phbUpdrop", "updates"), ("closePHB", "close")):
        _order.append((_hd.find(_id), _name))
    ok(all(i >= 0 for i, _n in _order), "every header control is present",
       ", ".join("%s@%d" % (n, i) for i, n in _order))
    ok(_order == sorted(_order), "the header row reads back, tabs, title, files, get more, updates, close",
       " -> ".join(n for _i, n in sorted(_order)))

    # ---- THE DRAWER LEAVES #phb WHEN IT OPENS, SO ITS CSS MUST NOT BE SCOPED TO IT --------------
    # placeMenu() re-parents to <body> (any transform on an ancestor breaks position:fixed, and
    # .sheet's overflow-y:auto clips an absolute child - measured at 310px of a nine-row drawer).
    # (The head id is an argument rather than a literal.)
    ok('placeMenu(b,$("#"+headId),true)' in _ui,
       "a drawer is placed by placeMenu, not by CSS offsets",
       "...and with below=true, so a dropdown drops DOWN - its pill is in the panel header and "
       "the default preference is upward, which flew the list to the top of the screen")
    # REWRITTEN 4.0.1: there were two such drawers. Get more is a view of the panel now, with no box of its own.
    ok('phbDropOpen("phbUpdrop","phbUps","phbUpdHead"' in _ui and 'id="phbGets"' not in _ui and _ui.count('class="phbups"') == 1,
       "...and Updates is the one drawer that is left")
    ok(".phbups{position:fixed" in _ui, "...and is position:fixed")
    ok("#phb .phbups" not in _ui,
       "...and no rule scopes it to #phb, which it is no longer inside when open")
    ok("phbUpdOpen(false)" in _ui.split("function _showPHB", 1)[1][:600],
       "closing the panel closes the drawer, which <body> would otherwise keep showing")

    # ---- TWO MESSAGES THE OWNER ASKED TO BE RID OF ---------------------------------------------
    ok("phb_upd_private" not in _ui,
       "the \"our releases are private for now\" message is gone, from the code and all 15 dictionaries")
    ok("phb_where" not in _ui,
       "the \"that folder is not on this PC\" message is gone - the folder is created instead")

    # ---- "INSTALLED" MEANS THE GAME'S DATA IS THERE ---------------------------------------------
    # The owner pressed Install on a homebrew the console did not have, was told "Done", and then
    # saw it listed as Installed. The title list was built from /user/appmeta, which is artwork: it
    # is written early, left behind by a failed install, and survives a database reset - the same
    # thing that once reported 53 titles installed on a console holding none of them.
    _ps5c = io.open(os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), encoding="utf-8").read()
    _ps4c = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"), encoding="utf-8").read()
    for _name, _src in (("PS5", _ps5c), ("PS4", _ps4c)):
        _fn = _src.split("static int app_ids_json(char *out, size_t outsz) {", 1)[1].split("\nstatic ", 1)[0]
        ok("APPMETA_ROOTS" not in _fn,
           "%s: the installed-title list is not read from appmeta" % _name)
        # THE CALL, NOT A MENTION OF IT. Testing for the bare function name passed with the guard
        # deleted, because the comment above the guard names the function too - a check that a
        # comment can satisfy is not a check.
        ok("title_has_data(de->d_name)" in _fn or "installed_app_pkg(de->d_name)" in _fn,
           "%s: ...it requires the title's own app.pkg" % _name)
    # A MOUNTED TITLE HAS NO app.pkg AND NEVER WILL - nothing was installed, the container is
    # mounted in place. ShadowMount leaves mount.lnk for exactly that, and this server already
    # looks for it elsewhere. RetroArch is a folder app and would otherwise read "not installed"
    # while sitting on the home screen.
    _thd = _ps5c.split("static int title_has_data(", 1)[1].split(_NXT, 1)[0]
    ok("mount.lnk" in _thd, "PS5: a MOUNTED title counts as present too")
    ok("APPMETA_ROOTS" not in _ps5c and "APPMETA_ROOTS" not in _ps4c,
       "neither console still defines the appmeta roots")

    # ---- A RUNNING PROGRAM KNOWS ITS OWN VERSION ------------------------------------------------
    # The catalogue baked into an ELF records what the owner's folder held when that ELF was built,
    # so it is one release behind by construction: a console running 3.87.0 said "Running - 3.86.0"
    # and was offered an update it already had.
    # BOUNDED ON THE END OF THE REPLY, NOT ON A BYTE COUNT. This read the first 1600 bytes
    # after the opening brace, which is a magic number about how long the comments inside that
    # snprintf happen to be - adding one broke a check about something else entirely. The reply
    # has a real end: `state` is its last field.
    # (3.99.5: the reply is built in a heap buffer and `state` may be spliced in as "%s", so the
    # end is the field's name, whatever follows it.)
    def _reply_block(src, name):
        b = src.split('on_console\\":true,\\"platform\\":\\"%s' % name, 1)[1]
        return b[:b.index('\\"state\\":')]
    for _name, _src in (("PS5", _ps5c), ("PS4", _ps4c)):
        _blk = _reply_block(_src, _name)
        ok('shop_version' in _blk, "%s: /api/payloads reports the build that is answering" % _name)
    _ps4blk = _reply_block(_ps4c, "PS4")
    ok('\\"bundled\\":%d' in _ps4blk, "the PS4 reply carries `bundled`, like the PS5's")

    _ui = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    ok("PHB.consoleVer" in _ui, "the page keeps the console's own version")
    ok("it.ours && on && PHB.consoleVer" in _ui,
       "...and our own tile shows it while the shop is running")

    # ---- NOT HAVING A FILE IS A REASON TO FETCH IT ----------------------------------------------
    # A second PC answered "that file is not on this PC, so there is nothing to replace" for every
    # update it offered - live_catalog falls back to the baked catalogue when the folder is empty,
    # so a companion with no folder lists everything and could take none of it.
    _eng = io.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    _da = _eng.split("def download_asset(", 1)[1].split("\ndef ", 1)[0]
    ok('return False, "That file is not on this PC' not in _da,
       "an update no longer refuses because the file is absent")
    # ...and it lands IN THE OWNER'S FOLDER, which is the whole of the next check. Asserting the
    # name of a local variable here said nothing about where the bytes go; this drives the real
    # function and then looks on disk.
    _d4 = tempfile.mkdtemp()
    _real_bundled = _P.bundled_ours
    try:
        _root4 = os.path.join(_d4, "folder")
        _P.ensure_source_tree({"payloads": {"root": _root4}})
        _cfg4 = {"payloads": {"root": _root4}}
        # THE EXE'S OWN COPY, somewhere else entirely - this is PyInstaller's temp extraction
        # directory in the real thing, and it is what local_path() answers with when the folder has
        # no copy of its own.
        _meipass = os.path.join(_d4, "_MEI12345", "ps4-elf")
        os.makedirs(_meipass)
        _bund = os.path.join(_meipass, "PKG-MUTANT-SHOP-PS4.elf")
        with io.open(_bund, "wb") as f:
            f.write(ELF_HEAD + b" PKG MUTANT SHOP var APP_VERSION=\"3.90.0\" old")
        _P.bundled_ours = lambda it: (_bund if (it or {}).get("file") ==
                                      "PKG-MUTANT-SHOP-PS4.elf" else None)
        _newelf = os.path.join(_d4, "release-PKG-MUTANT-SHOP-PS4.elf")
        with io.open(_newelf, "wb") as f:
            # A REAL ELF BEGINS \x7fELF, and from 3.99.0 a download is checked for it: a host
            # that answers 200 with an error page used to be saved as the payload.
            f.write(ELF_HEAD + b" PKG MUTANT SHOP var APP_VERSION=\"3.99.9\" new")
        _item4 = {"id": "pkg-mutant-shop", "platform": "PS4", "ours": True, "kind": "payload",
                  "file": "PKG-MUTANT-SHOP-PS4.elf", "marker": "PKG MUTANT SHOP",
                  "title": "PKG MUTANT SHOP",
                  "path": "Payloads/PS4/pkg mutant shop/PKG-MUTANT-SHOP-PS4.elf"}
        _asset4 = {"name": "PKG-MUTANT-SHOP-PS4.elf", "size": os.path.getsize(_newelf),
                   "url": "file:///" + _newelf.replace(os.sep, "/")}
        _ok4, _msg4, _ver4 = _P.download_asset(_cfg4, _item4, _asset4)
        _want = os.path.join(_root4, "Payloads", "PS4", "pkg mutant shop",
                             "PKG-MUTANT-SHOP-PS4.elf")
        ok(_ok4, "an update with no copy in the folder still downloads", _msg4)
        ok(os.path.exists(_want), "...and the bytes land in the OWNER'S FOLDER", _want)
        # THE BUG THIS REPLACES: the download went next to the bundled copy - inside the running
        # exe's temp directory - so it reported the new version, vanished with the process, and the
        # panel offered the same update for ever.
        ok(not os.path.exists(os.path.join(_meipass, "PKG-MUTANT-SHOP-PS4.elf.part")),
           "...and nothing was written beside the copy inside the app")
        ok(io.open(_bund, "rb").read().endswith(b"old"),
           "...the copy the app carries is left exactly as it was")
        ok(_ver4 == "3.99.9", "...and the version reported is the one now in the folder", _ver4)

        # AND THE FOLDER'S FINGERPRINT MOVED, which is what the panel polls. The owner's report was
        # "it says Done and then shows the update again"; measured, the fingerprint had not changed
        # at all, because nothing inside the scanned tree had.
        ok(_P.folder_sig(_root4) != _P.folder_sig(os.path.join(_d4, "nope")),
           "...so the folder the panel watches has really changed")
    finally:
        _P.bundled_ours = _real_bundled
        shutil.rmtree(_d4, ignore_errors=True)

    # ---- A SHIPPED ENTRY MUST NOT CLAIM IT READ A FILE ------------------------------------------
    # The catalogue is baked by scanning the author's folder at build time, so its `version` is a
    # release behind by construction and `version_from` says "file" about a file on another
    # computer. On a PC that did not hold our PS4 payload that read as "3.89.0 -> v3.90.0" while
    # the app itself was already 3.90.0 and carrying 3.90.0 inside it.
    _d5 = tempfile.mkdtemp()
    _real_bundled5 = _P.bundled_ours
    try:
        _b5 = os.path.join(_d5, "PKG-MUTANT-SHOP-PS4.elf")
        with io.open(_b5, "wb") as f:
            f.write(b"\x7fELF PKG MUTANT SHOP var APP_VERSION=\"3.90.0\"")
        _baked5 = {"items": [
            {"id": "pkg-mutant-shop", "platform": "PS4", "ours": True,
             "file": "PKG-MUTANT-SHOP-PS4.elf", "version": "3.89.0", "version_from": "file"},
            {"id": "ftpsrv", "platform": "PS5", "version": "1.16", "version_from": "file"}]}
        _P.bundled_ours = lambda it: (_b5 if (it or {}).get("file") ==
                                      "PKG-MUTANT-SHOP-PS4.elf" else None)
        _m5 = _P._merged(_baked5, {"items": []})
        _by = {(i["id"], i["platform"]): i for i in _m5["items"]}
        _mine = _by[("pkg-mutant-shop", "PS4")]
        ok(_mine["version"] == "3.90.0",
           "a shipped entry reports the version the app actually CARRIES", _mine["version"])
        ok(_mine["version_from"] == "bundled",
           "...and says the number came from the app, not from a file here",
           _mine["version_from"])
        ok(_by[("ftpsrv", "PS5")]["version_from"] == "shipped",
           "...and one with nothing to read says 'shipped' rather than 'file'",
           _by[("ftpsrv", "PS5")]["version_from"])
        # The live entry still wins outright - that is what _merged is for.
        _m6 = _P._merged(_baked5, {"items": [
            {"id": "pkg-mutant-shop", "platform": "PS4", "ours": True,
             "version": "4.0.0", "version_from": "file"}]})
        _mine6 = [i for i in _m6["items"] if i["id"] == "pkg-mutant-shop"][0]
        ok(_mine6["version"] == "4.0.0" and _mine6["version_from"] == "file",
           "...while a file that IS in the folder still describes itself")
        # ONE PROJECT, TWO PROGRAMS. RArch publishes its front end and its 116 cores as two
        # packages with two title ids in ONE release, and this merge recognised a program by its
        # title id OR its repo - so the second baked row simply replaced the first under the
        # shared repo key, and a live offer for either one matched whichever had won. The rule is
        # that two rows which BOTH know their id and name different ones are different programs;
        # a row that does not know its id still matches on the repo, which is what that key was
        # added for.
        # THE SHAPE THE OWNER WILL ACTUALLY MEET: an installed app whose baked catalogue was
        # built before the second program existed, and a live offer for that second program. The
        # tid key finds nothing, so the repo key answers - and it used to answer with the OTHER
        # program, which both swallowed the new row and marked the installed one as "not on this
        # PC". Deterministic in either key order, which is why it is written this way round.
        _bakedR = {"items": [
            {"id": "rarch", "platform": "PS4", "title_id": "BGEN00070", "kind": "homebrew",
             "repo": "gen04177/rarch-ps4", "have": True, "path": "Homebrews/PS4/a/a.pkg"}]}
        _mR = _P._merged({"items": [dict(_x) for _x in _bakedR["items"]]}, {"items": [
            {"id": "rarch-cores", "platform": "PS4", "title_id": "BGEN00071", "kind": "homebrew",
             "repo": "gen04177/rarch-ps4", "offer": True, "have": False, "path": ""}]})["items"]
        _tids = sorted(str(i.get("title_id") or "") for i in _mR)
        ok(_tids == ["BGEN00070", "BGEN00071"],
           "a second program from a project already in the catalogue keeps its own row",
           "got %s" % _tids)
        _byt = {str(i.get("title_id") or ""): i for i in _mR}
        ok(_byt.get("BGEN00070", {}).get("have") is not False,
           "...and the one that IS here is not marked absent by the other one's offer",
           repr(_byt.get("BGEN00070")))
        # ...AND THE COLLAPSE IT WAS WRITTEN FOR STILL HAPPENS. An offer that knows only the
        # project it came from must still meet the real entry that knows the id.
        _mN = _P._merged({"items": [
            {"id": "nanodns", "platform": "PS5", "title_id": "", "repo": "drakmor/nanoDNS",
             "have": True, "path": "Payloads/PS5/nanodns/nanodns.elf"}]},
            {"items": [{"id": "nanodns", "platform": "PS5", "repo": "drakmor/nanoDNS",
                        "offer": True, "have": False, "path": ""}]})["items"]
        ok(len(_mN) == 1 and _mN[0].get("path"),
           "...while one program described twice is still one row",
           "got %d row(s)" % len(_mN))
    finally:
        _P.bundled_ours = _real_bundled5
        shutil.rmtree(_d5, ignore_errors=True)
    ok("had_old" in _da, "...and does not try to back up a file that was never there")

    # ---- A 200 {} IS NOT AN EMPTY LIST ----------------------------------------------------------
    # Neither console implements /api/payloads/updates, and an unknown route answers 200 {}. The
    # page read that as "checked, nothing found" and said everything was up to date.
    ok("r.items !== undefined" in _ui,
       "the page tells 'could not check' apart from 'nothing to update'")
    ok("phbSelfCheck" in _ui and "api.github.com" in _ui,
       "...and a console with no companion asks GitHub from the page, which has TLS")
    ok("phb_upd_cantcheck" in _ui, "...and says so when even that fails")

    # ---- "DONE" WAS SAID BEFORE A BYTE MOVED ----------------------------------------------------
    _do = _ui.split("function phbDo(", 1)[1].split("\nfunction ", 1)[0]
    ok('act==="install"' in _do and "phb_queued" in _do,
       "an install reports that it was queued, not that it is done")

    # ---- A STALE CONSOLE ID MUST NOT PIN A DEAD ADDRESS FOR EVER ------------------------------
    # The owner's PS4 moved address AND regenerated its id, so the saved pair matched nothing: the
    # id-first lookup found no candidate and the platform fallback was skipped because an id was
    # merely PRESENT. The companion asked a dead address for days while the console answered on
    # another one - and every PS4 tile in this panel read as unreachable because of it.
    _trk = srv.split("def track_consoles(", 1)[1].split(_NXT, 1)[0]
    ok("want_id not in seen_ids" in _trk,
       "an id nothing on the network reports is treated as no id at all")
    ok("len(cands) == 1" in _trk,
       "...while a second console of the same platform is still refused")

    # ---- ASKING WHAT IT WOULD DO MUST NOT DO IT ------------------------------------------------
    # /api/install grew dry_run after a test suite installed real games on the owner's console.
    # /api/payloads/install builds its own body for that lane and was not copying the flag across,
    # so the trap was reintroduced one layer up - a "dry run" here performed a real install.
    _act = srv.split("def _payloads_act(", 1)[1].split(_NXT, 1)[0]
    ok('"dry_run": body.get("dry_run")' in _act,
       "a homebrew install forwards dry_run to the install lane")

    # ---- A FINISHED JOB IS NOT A RUNNING ONE ---------------------------------------------------
    # `active` outlives a job so its outcome can still be shown. The accept gate knew that; the
    # engine-state route did not, so after the payload installed its own icon at boot the PS4
    # reported "busy" for ever and read as a wedged install lane.
    ok("static int job_running(void)" in _ps4c, "the PS4 has one definition of 'an install is running'")
    _st = _ps4c.split('if (!strcmp(path, "/api/engine/state"))', 1)[1][:1800]
    ok("job_running()" in _st,
       "...and the engine state uses it instead of the bare active flag")
    # A STATE THAT IS NEVER REFRESHED IS A STATE THAT NEVER ENDS. job_refresh() is what turns a
    # finished transfer into "installed"; without it this route reported busy for ever even after
    # the busy test itself was correct.
    ok("job_refresh()" in _st, "...after asking the console what the job is actually doing")

    # ---- THE URL THE CONSOLE IS HANDED MUST BE CLEAN -------------------------------------------
    # BGFT cannot fetch a URL with spaces or brackets in it, and percent-escaping does not help -
    # the PS5's local lane proved that and solved it with a token url. The PC-served lane was still
    # handing over the file's path verbatim, so one space in a folder the owner named "PKGI PS4"
    # was the whole difference between the homebrew that installed and the ones that did not.
    # Measured in the PS4's own log: register failed rc=0x80991400 ... uri=.../PKGI PS4/FPKGi....pkg
    import re as _re
    _bad = _re.compile(r"[^A-Za-z0-9._/-]")
    for _it in items:
        if _it.get("kind") != "homebrew":
            continue
        _k = _P.serve_key(_it)
        ok(not _bad.search(_k),
           "the serve key for %s has nothing a console installer cannot fetch" % _it["title"][:22],
           _k)
        if _it.get("shape") == "pkg":
            ok(_k.endswith(".pkg"),
               "...and a package's key ends in .pkg (a url that does not is refused outright)", _k)
    # Distinct per item, or two homebrews would serve each other's bytes.
    _keys = [_P.serve_key(i) for i in items if i.get("kind") == "homebrew"]
    ok(len(_keys) == len(set(_keys)), "every homebrew serves under its own key",
       "%d keys, %d distinct" % (len(_keys), len(set(_keys))))

    # ---- A FOLDER APP IS INSTALLABLE, NOT A REFUSAL --------------------------------------------
    # RetroArch is an app FOLDER. It goes to the drive ShadowMountPlus watches and mounts itself,
    # which is exactly what a game stored unpacked already does - so it takes that same lane. The
    # registry skipped folder-shaped items, so pressing Install could only ever answer "that is a
    # folder, not a package".
    _reg = srv.split("catalogue not registered", 1)[0]
    _tail = _reg[-1400:]
    ok('_it.get("shape") != "pkg"' not in _tail,
       "folder-shaped homebrews are registered, so the mount lane can find them")
    _act2 = srv.split("def _payloads_act(", 1)[1].split(_NXT, 1)[0]
    ok('"PS5"' in _act2 and "folder app" in _act2,
       "...and a folder is refused only on the console that cannot mount one")
    ok('"backup" if it.get("shape") != "pkg" else "base"' in _act2,
       "...and goes down the backup lane rather than the package lane")

    # ---- AND THE PAGE MUST OFFER IT -------------------------------------------------------------
    # THE GATE ABOVE WAS GREEN WHILE NONE OF THEM COULD BE PRESSED. It asks the server, and the
    # server was right all along: the refusal was in the page, where phbPress() toasted and
    # returned for any homebrew whose shape was not "pkg" - all six PS5 folder apps, every
    # emulator in the panel. Gating one side of a two-sided decision is exactly how that survived
    # a release.
    #
    # So this one RUNS the page's decision instead of reading it. phbActs() is lifted out of
    # web/index.html and executed against items built to be each case, on both lanes.
    import json as _json4
    import subprocess as _sub4
    import tempfile as _tmp4

    def _jsfn(src, name):
        """The text of one function, bounded by its own braces rather than by a blank line."""
        i = src.index("function %s(" % name)
        d, started = 0, False
        for j in range(i, len(src)):
            if src[j] == "{":
                d += 1
                started = True
            elif src[j] == "}":
                d -= 1
                if started and d == 0:
                    return src[i:j + 1]
        return ""

    _uiA = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _acts_src = _jsfn(_uiA, "phbActs")
    _why_src = _jsfn(_uiA, "phbWhyNot")
    # THE REAL SOURCE GATE, not a stub. phbActs and phbWhyNot both ask phbHasUpstream now, because
    # "is there anywhere to fetch this from" stopped being the same question as "does it have a
    # GitHub project": FPKGi publishes on pkg-zone, per console. Stubbing it would be asserting
    # that this harness is right rather than that the page is.
    _up_src = _jsfn(_uiA, "phbHasUpstream")
    _skey_src = _jsfn(_uiA, "phbSourceKey")
    # phbWhyNot asks this too, now that a console can say it cannot reach an https host.
    _canf_src = _jsfn(_uiA, "phbConsoleCanFetch")
    # ...and phbActs asks whether the PC that is answering could go and get the thing.
    _canf_src += "\n" + _jsfn(_uiA, "phbCanFetchFor")
    # ...and, on a console's own page, what that console can download and run, and whether our own new build can take over.
    _canf_src += "\n" + "\n".join(_jsfn(_uiA, _f) for _f in ("phbFetchRun", "phbOursRun", "phbCap", "phbUpsMine", "phbSameRules"))
    # ...and (4.0.2) whether the build fits the console's firmware: phbActs and phbWhyNot ask phbFwFit first
    _canf_src += "\n" + "\n".join(_jsfn(_uiA, _f) for _f in (
        "phbFwParse", "phbFwNum", "phbFwStr", "phbFwSpans", "phbFwIn", "phbFwPick", "phbFwVariants", "phbFwAssetIs", "phbFwRangeFor",
        "phbFwVariant", "phbFwOf", "phbFwRangeText", "phbFwBuild", "phbFwBuildName", "phbFw401", "phbFwAbove", "phbFwFit", "phbFwNo",
        "phbPressConsole"))
    ok(bool(_acts_src) and bool(_why_src),
       "the page decides what a tile offers in one named place")

    # (label, lane, item, must offer, must NOT offer)
    _CASES = (
        ("a PS5 folder app not installed", False,
         {"kind": "homebrew", "shape": "folder", "platform": "PS5", "here": True,
          "installed": False, "title_id": "PPSA50011"}, ["install"], ["get"]),
        ("a PS5 folder app already installed", False,
         {"kind": "homebrew", "shape": "folder", "platform": "PS5", "here": True,
          "installed": True}, ["install"], []),
        ("a PS5 folder app with no way to tell", False,
         {"kind": "homebrew", "shape": "folder", "platform": "PS5", "here": True,
          "installed": None}, ["install"], []),
        ("a PS5 package homebrew", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": True,
          "installed": False}, ["install"], []),
        ("a PS4 package homebrew", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS4", "here": True,
          "installed": False}, ["install"], []),
        ("a stopped payload", False,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": True,
          "live": False}, ["run", "send"], []),
        ("a running payload", False,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": True,
          "live": True}, ["run", "send"], []),
        ("a payload no PC holds", False,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": False,
          "live": None}, ["run"], ["send"]),
        # SOMETHING NOBODY HOLDS YET, THAT THIS PC CAN FETCH, IS INSTALLED BY THE SAME VERB.
        # This row used to expect NOTHING - "a tile offers nothing for something nobody holds,
        # and says so" - and that rule is what a friend on a fresh PC ran into: every homebrew
        # tile answered "Not on this PC" with the companion running, and the owner's words were
        # that it "should download what it needs directly from the repo source". The verb is
        # still Install, not a third one: the PC downloads it first and carries on.
        ("something nobody has, with an upstream", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "repo": "someone/thing", "installed": None}, ["install"], ["get", "send"]),
        ("something nobody has, carried by the app itself", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "bundled": "seed/PS5/X.pkg", "installed": None}, ["install"], ["get"]),
        ("something nobody has, whose project publishes no build", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "repo": "someone/thing", "source_only": True, "installed": None}, [],
         ["install", "get"]),
        ("a folder app nobody has, aimed at a PS4", False,
         {"kind": "homebrew", "shape": "zip", "platform": "PS4", "here": False,
          "repo": "someone/thing", "installed": None}, [], ["install"]),
        # A FILE THAT IS PLACED HAS ONE VERB, and only where a PC delivers it.
        ("a placed file this PC holds", False,
         {"kind": "payload", "shape": "file", "platform": "PS5", "here": True,
          "place": "/data/x.zip", "live": None}, ["send"], ["run", "get"]),
        ("a placed file nobody holds, with an upstream", False,
         {"kind": "payload", "shape": "file", "platform": "PS5", "here": False,
          "place": "/data/x.zip", "repo": "someone/thing", "live": None}, ["send"], ["run"]),
        ("a placed file, console answering alone", True,
         {"kind": "payload", "shape": "file", "platform": "PS5", "here": False,
          "place": "/data/x.zip", "repo": "someone/thing", "live": None}, [],
         ["send", "run", "install"]),
        ("something nobody has and no upstream", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "installed": None}, [], ["install", "get"]),
        ("a folder app aimed at a PS4", False,
         {"kind": "homebrew", "shape": "folder", "platform": "PS4", "here": True,
          "installed": False}, [], ["install"]),
        # THE CONSOLE ALONE HAS TWO VERBS AND NO MORE. /api/payloads/send and /api/payloads/get
        # live on the companion only, and a route on one server and not the other is a silent
        # dead button.
        ("a payload, console answering alone", True,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": True,
          "live": False}, ["run"], ["send", "get"]),
        ("a package the console can reach", True,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": True,
          "installed": False}, ["install"], ["get"]),
        ("a folder app, console answering alone", True,
         {"kind": "homebrew", "shape": "folder", "platform": "PS5", "here": True,
          "installed": False}, [], ["install"]),
        # `here` ON THAT LANE IS THE CONSOLE'S OWN LIST, and these two are not on it. A helper ELF
        # lives in the owner's folder and is never bundled into the ELF; our own entry is the
        # program serving the page rather than a file in the payload directory. The console answers
        # "This build does not carry that one" for both, so Run must not be offered for either.
        ("a payload the console does not carry", True,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": False,
          "live": False, "helper_for": "PPSA97358"}, [], ["run", "send", "get"]),
        # ...AND ONE IT CAN DOWNLOAD IS RUN BY THE SAME PRESS, as it is beside a PC.
        ("a payload the console can download", True,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": False,
          "live": False, "repo": "someone/thing"}, ["run"], ["install", "send", "get"]),
        ("our own entry on a console with no PC awake", True,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": False,
          "live": True, "ours": True}, [], ["run", "send", "get"]),
        # THE OWNER'S COMPLAINT, IN ONE ROW. The console has it installed; no machine the app can
        # see holds the package. There is nothing to press - and the one thing it must not say is
        # that the thing is absent.
        ("an installed homebrew whose bytes are on no machine", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS4", "here": False,
          "installed": True}, [], ["install", "get"]),
        # REWRITTEN 4.0.0: the jailbreak layer asked twice. ONE PRESS RUNS WHAT IS NOT RUNNING, whatever its layer.
        ("a stopped jailbreak-layer payload, console answering alone", True,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": True,
          "live": False, "layer": "jailbreak"}, ["run"], ["send", "get"]),
        ("a stopped jailbreak-layer payload", False,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": True,
          "live": False, "layer": "jailbreak"}, ["run"], ["get"]),
        ("a running jailbreak-layer payload no PC holds", False,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": False,
          "live": True, "layer": "jailbreak"}, ["run", "send"], ["get"]),
        # ...WHAT ASKS FIRST IS ONE WHOSE START COSTS SOMETHING, with the sentence its entry carries.
        ("a stopped payload with a warning of its own", False,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": True,
          "live": False, "confirm_note": "It turns the PSN blocker off."}, ["run"], ["get"]),
        # A PROJECT THAT PUBLISHES SOMEWHERE OTHER THAN GITHUB IS STILL FETCHABLE. FPKGi's builds
        # come from pkg-zone, per console, and every one of these gates used to read `it.repo` -
        # so an entry pointed there answered "a PC running this app has to fetch it" on a console
        # that could fetch it perfectly well. The pair below is the whole of that rule: a direct
        # source is enough on its own, and an entry with NEITHER still offers nothing.
        # here:False ON PURPOSE - a package the console ALREADY holds is offered Install by the
        # branch above this one, so a case with here:True would pass whatever the source gate
        # said. Not on the console is the only state in which the upstream decides.
        ("a package with a direct source and no GitHub project", True,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "installed": False,
          "source_index": "https://pkg-zone.com/details/PKGI13337",
          "source_match": "/download/ps5/PKGI13337/"}, ["install"], ["get", "send"]),
        ("a package with half a direct source is not fetchable", True,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "installed": False,
          "source_index": "https://pkg-zone.com/details/PKGI13337"}, [], ["install"]),
    )

    # THE REAL phbPress RUNS. It only ever calls toast, phbPaintTile and phbDo, so those three are
    # stubbed and what it DID is recorded. Asserting the text of the condition inside it - which
    # is what this used to do - proves a line was typed, not that a press does anything.
    _press_src = "\n".join(_jsfn(_uiA, _f) for _f in ("phbStaysOn", "phbWorks", "phbWorksWord", "phbSlotAsk", "phbAskOf", "phbNames", "phbConflictOf",
                                                      "phbSoon", "phbHasRow", "phbQuestion", "phbOpenQ", "phbVerb", "phbYes", "phbPress"))
    # THE REAL ONES, not stubs: phbActs now asks phbHelpers which helper ELFs belong to the item
    # it is deciding about, and names them with phbHelperName. Stubbing either would be asserting
    # that this harness is right rather than that the page is.
    _help_src = _jsfn(_uiA, "phbHelpers")
    _hname_src = _jsfn(_uiA, "phbHelperName")
    # (the row with `stays` is what a PC of this page's age sends: phbSameRules)
    _js = ("var PHB={onConsole:false,choice:\"\",items:[{id:\"s\",stays:\"boot\"}],tls:\"ok\",upsFor:null,console:\"\"};\n"
           "function t(k){return k;}\n"
           "function tsub(k){return k;}\n"
           "var DID=\"\";\n"
           "function toast(m){DID=\"toast:\"+m;}\n"
           "function phbPaintTile(){DID=\"ask\";}\n"
           "function phbAsk(){}\n"
           "function setTimeout(){}\n"
           "function phbDo(i,b,a){DID=\"do:\"+a;}\n"
           + _skey_src + "\n" + _up_src + "\n" + _canf_src + "\n"
           + _help_src + "\n" + _hname_src + "\n"
           + _acts_src + "\n" + _why_src + "\n" + _press_src + "\n"
           + "var C=" + _json4.dumps([[c[0], c[1], c[2]] for c in _CASES]) + ";\n"
           + "var out=[];\n"
           "C.forEach(function(c){ PHB.onConsole=c[1]; PHB.choice=\"\";\n"
           "  var it=c[2]; it._k=\"k\";\n"
           "  var a=phbActs(it);\n"
           "  DID=\"\"; phbPress(it,{});\n"
           "  out.push({label:c[0], keys:a.map(function(x){return x.k;}),\n"
           "            words:a.map(function(x){return x.w;}),\n"
           "            did:DID,\n"
           "            why:a.length?'':phbWhyNot(it)}); });\n"
           "console.log(JSON.stringify(out));\n")
    _f4 = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _f4.write(_js)
    _f4.close()
    try:
        _r4 = _sub4.run(["node", _f4.name], capture_output=True, text=True, timeout=90)
    except Exception as _e4:
        _r4 = None
        ok(False, "the tile's own decision can be run", "node: %s" % _e4)
    if _r4 is not None:
        ok(_r4.returncode == 0, "the tile's own decision runs clean",
           (_r4.stderr or "")[:400])
        if _r4.returncode == 0:
            _got4 = _json4.loads(_r4.stdout)
            for _c, _g in zip(_CASES, _got4):
                _label, _lane, _item, _must, _mustnot = _c
                _keys = _g["keys"]
                ok(all(m in _keys for m in _must),
                   "%s offers %s" % (_label, " + ".join(_must) or "nothing"),
                   "offered %s" % (_keys or "nothing"))
                ok(not any(m in _keys for m in _mustnot),
                   "...and %s does not offer %s" % (_label, " or ".join(_mustnot) or "-"),
                   "offered %s" % (_keys or "nothing"))
                # A BUTTON WITH NO WORDS ON IT IS NOT AN OFFER.
                ok(all(bool(w) for w in _g["words"]),
                   "...and every button it offers is labelled")
                if not _must:
                    ok(bool(_g["why"]),
                       "...and %s says why there is nothing to press" % _label)
                    ok(_g["did"].startswith("toast:"),
                       "...and pressing %s says so rather than doing nothing" % _label,
                       "it did %r" % _g["did"])
                    # AND THE REASON MUST BE TRUE. "Not on this console" about the program the
                    # reader is looking at is the one sentence here that would be plainly false.
                    if _item.get("live") is True:
                        ok(_g["why"] == "phb_running",
                           "...and a running payload is never reported as absent",
                           "it said %r" % _g["why"])
                    if _item.get("installed") is True:
                        ok(_g["why"] == "phb_installed",
                           "...and an installed homebrew is never reported as absent",
                           "it said %r" % _g["why"])
                else:
                    # THE ONE RULE OF A PRESS, written here in the same shape the page has it, so the two
                    # cannot drift:
                    #     on = payload ? phbWorks(it) : installed!==false   (with no facts, its own `live`)
                    #     on: the row of its verbs. Not on: it is done at once - or asked first, by an
                    #     entry with a warning of its own.
                    # Note what is NOT in it: the number of verbs. It had grown an
                    # `acts.length>1` arm, which meant every tile that picked up a second verb
                    # took two presses - and verbs kept being added, so that was most of them.
                    # An UNKNOWN state of an app still opens its row, because reading null as "not
                    # installed" is how one press came to queue a reinstall onto a console nobody had
                    # asked about.
                    # REWRITTEN 4.0.0: the jailbreak layer was in it.
                    _on = (_item.get("live") is True) if _item["kind"] == "payload" \
                        else (_item.get("installed") is not False)
                    _want = ("ask" if (_on or _item.get("confirm_note"))
                             else ("do:" + _must[0]))
                    ok(_g["did"] == _want,
                       "...and pressing %s %s" % (_label,
                                                  "asks" if _want == "ask" else "does it"),
                       "wanted %r, it did %r" % (_want, _g["did"]))

    # ---- AND THE TILE IT BUILDS FROM THE CONSOLE'S OWN REPLY ------------------------------------
    # On the lane with no PC awake, every field a tile shows is derived from one reply. That
    # derivation was four lines inside a .map() inside a promise chain, and nothing could run it:
    # putting back its old answer - "the ELF carries every payload" - left every check in this
    # file green while the panel offered Run on five files the console cannot start, and said
    # "This build does not carry that one" to each of them.
    _map_src = (_jsfn(_uiA, "phbFromConsole") + "\n"
                + "\n".join(_jsfn(_uiA, _f) for _f in ("phbAppFolder", "phbMajorMinor", "phbNewer", "phbVerSame")))
    _stem_src = _jsfn(_uiA, "phbStem")
    ok(bool(_map_src), "the console-to-tile mapping is a function that can be driven")

    # A reply shaped the way both ELFs send one: `have` is the payload FILES it wrote to its own
    # directory, `kept` the packages it can reach keyed by byte count, `live` what is running.
    _REPLY = {
        "have": [{"n": "ftpsrv.elf", "s": 230640}, {"n": "kstuff.elf", "s": 1737080}],
        "kept": [{"n": "PS5_ITEM00001_v1.14.pkg", "s": 62849024,
                  "p": "/data/pkg-mutant-shop/homebrews/PS5_ITEM00001_v1.14.pkg"}],
        "live": ["kstuff.elf"],
        "apps": ["PPSA50011"],
    }
    _ITEMS = [
        # (label, catalogue entry, here, live, installed)
        ("a bundled payload the console holds",
         {"kind": "payload", "file": "ftpsrv-ps5.elf", "id": "ftpsrv"}, True, False, None),
        ("a bundled payload it is running",
         {"kind": "payload", "file": "kstuff.elf", "id": "kstuff"}, True, True, None),
        ("a helper out of the owner's folder",
         {"kind": "payload", "file": "helper.elf", "id": "xpsemu-helper",
          "helper_for": "PPSA97358"}, False, False, None),
        ("our own entry, which is the running program",
         {"kind": "payload", "file": "PKG-MUTANT-SHOP.elf", "id": "pkg-mutant-shop",
          "ours": True}, False, True, None),
        ("a package the console can reach",
         {"kind": "homebrew", "shape": "pkg", "size": 62849024, "id": "ITEM00001",
          "title_id": "ITEM00001"}, True, None, False),
        ("a package it cannot reach",
         {"kind": "homebrew", "shape": "pkg", "size": 85458944, "id": "PKGI13337",
          "title_id": "PKGI13337"}, False, None, False),
        ("a folder app, whose bytes are on the PC",
         {"kind": "homebrew", "shape": "folder", "size": 44782964, "id": "PPSA50011",
          "title_id": "PPSA50011"}, False, None, True),
        # THE VERSION-DRIFT CASE, which is the one the owner hit. The console holds this package
        # under a path carrying its title id; the size the catalogue recorded is the author's, for
        # an older release, so it is NOT in the kept list. A byte-count match alone could never
        # find it, and on this lane that is the only way a homebrew can be installed at all.
        ("a package the console holds in a different release",
         {"kind": "homebrew", "shape": "pkg", "size": 999999999, "id": "ITEM00001",
          "title_id": "ITEM00001"}, True, None, False),
    ]
    # phbFromConsole leans on phbKeptFor to find the console's copy by title id as well as by
    # byte count, so the harness needs that function too.
    _kept_src = _jsfn(_uiA, "phbKeptFor")
    ok(bool(_kept_src), "the console-copy matcher is a function of its own")
    _js2 = ("function t(k){return k;}\n" + _stem_src + "\n" + _kept_src + "\n" + _map_src + "\n"
            + "var R=" + _json4.dumps(_REPLY) + ";\n"
            + "var IT=" + _json4.dumps([[a, b] for a, b, _c, _d, _e in _ITEMS]) + ";\n"
            + "var live={},kept={},chave={};\n"
              "(R.live||[]).forEach(function(n){ live[phbStem(n)]=1; });\n"
              "(R.kept||[]).forEach(function(e){ if(e&&e.s) kept[e.s]=e.p||e.n; });\n"
              "(R.have||[]).forEach(function(e){ if(e&&e.n) chave[phbStem(e.n)]=1; });\n"
              "var apps=(R.apps||[]).map(function(a){return String(a).toUpperCase();});\n"
              "var out=IT.map(function(p){\n"
              "  var o=phbFromConsole(p[1],live,kept,chave,apps);\n"
              "  return {label:p[0], here:o.here, live:o.live, installed:o.installed,\n"
              "          kept_path:o.kept_path||''}; });\n"
              "console.log(JSON.stringify(out));\n")
    _f5 = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _f5.write(_js2)
    _f5.close()
    _r5 = _sub4.run(["node", _f5.name], capture_output=True, text=True, timeout=90)
    ok(_r5.returncode == 0, "the mapping runs clean", (_r5.stderr or "")[:400])
    if _r5.returncode == 0:
        for _c5, _g5 in zip(_ITEMS, _json4.loads(_r5.stdout)):
            _lbl, _ent, _where, _lv, _inst = _c5
            ok(_g5["here"] is _where,
               "%s: here is %s" % (_lbl, _where), "it said %r" % _g5["here"])
            ok(_g5["live"] is _lv,
               "...and live is %s" % _lv, "%s: it said %r" % (_lbl, _g5["live"]))
            ok(_g5["installed"] is _inst,
               "...and installed is %s" % _inst, "%s: it said %r" % (_lbl, _g5["installed"]))
        # A PACKAGE IS MATCHED BY BYTE COUNT, so the path the console gave has to come back with
        # it - that path is what the install call on this lane is built from.
        ok(_json4.loads(_r5.stdout)[4]["kept_path"].endswith("PS5_ITEM00001_v1.14.pkg"),
           "...and a reachable package carries the path the console gave for it")
    # AN EMPTY TITLE LIST IS "COULD NOT SAY", NOT "NOTHING IS INSTALLED".
    _js3 = _js2.replace('"apps": ["PPSA50011"]', '"apps": []')
    ok(_js3 != _js2, "the no-titles reply can be built")
    _f6 = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _f6.write(_js3)
    _f6.close()
    _r6 = _sub4.run(["node", _f6.name], capture_output=True, text=True, timeout=90)
    if _r6.returncode == 0:
        ok(all(_x["installed"] is None for _x in _json4.loads(_r6.stdout)),
           "a console that listed no titles at all is 'could not say', never 'not installed'")

    # ---- WITH NO PC ANSWERING, ART MUST NEVER BE ASKED OF A PC ---------------------------------
    # `thumb_url` and `icon_url` are a COMPANION's absolute addresses, written onto each title and
    # still served by the console long after that companion has gone. On the lane where no PC
    # answered they are requests that hang rather than fail: measured in the console's browser,
    # every cover pending for ever, nothing painted, nothing fell back to initials either.
    #
    # Run, not read: iconUrl() is a pure function of the game and the page's state.
    _icon_src = _jsfn(_uiA, "iconUrl")
    _full_src = _jsfn(_uiA, "iconUrlFull")
    ok(bool(_icon_src) and bool(_full_src), "the page decides a cover's URL in one place")

    _ART = [
        # (label, state, game, must contain, must NOT contain)
        ("on the console, no PC, a build with thumbnails",
         {"onConsole": True, "health": {"thumb_route": True}, "healthSeen": True, "API": "", "webp": None},
         {"title_id": "PPSA01289", "has_icon": True,
          "thumb_url": "http://10.0.0.76:8710/thumb/PPSA01289.webp",
          "icon_url": "http://10.0.0.76:8710/icon/PPSA01289.png"},
         "/thumb/PPSA01289.jpg", "10.0.0.76"),
        # THE TWO CASES THAT USED TO BE ONE. `health: {}` is what state.health holds before the
        # first reply arrives AND what an older build's reply looks like, and the grid is built
        # before that reply lands - so treating both as "no thumbnail route" sent every cover to
        # the full-size original. Measured on the owner's PS5: 22,993,635 bytes of originals
        # against 2,206,568 of card-sized covers for the same 68 titles, one cover 461,681 against
        # 38,432, and nothing ever re-rendered them. healthSeen is what tells them apart.
        ("on the console, health has not answered yet - guess the small cover",
         {"onConsole": True, "health": {}, "healthSeen": False, "API": "", "webp": None},
         {"title_id": "PPSA01289", "has_icon": True,
          "thumb_url": "http://10.0.0.76:8710/thumb/PPSA01289.webp"},
         "/thumb/PPSA01289.jpg", "10.0.0.76"),
        ("on the console, health HAS answered and names no thumbnail route - take it at its word",
         {"onConsole": True, "health": {}, "healthSeen": True, "API": "", "webp": None},
         {"title_id": "PPSA01289", "has_icon": True,
          "thumb_url": "http://10.0.0.76:8710/thumb/PPSA01289.webp"},
         "/icon/PPSA01289.png", "10.0.0.76"),
        ("a PC is answering, so its thumbnail is the right one",
         {"onConsole": False, "health": {}, "healthSeen": True, "API": "http://10.0.0.76:8710", "webp": None},
         {"title_id": "PPSA01289", "has_icon": True,
          "thumb_url": "http://10.0.0.76:8710/thumb/PPSA01289.webp"},
         "10.0.0.76:8710/thumb/PPSA01289.webp", ""),
    ]
    _js7 = ("var state={}, PROFILE={}, API=null;\n"
            + _icon_src + "\n"
            + "function safeArtUrl(u){ return !!u && /^https?:\\/\\//.test(String(u)); }\n"
            + "var C=" + _json4.dumps([[a, b, c] for a, b, c, _d, _e in _ART]) + ";\n"
            + "var out=C.map(function(c){\n"
              "  state.onConsole=c[1].onConsole; state.health=c[1].health;\n  state.healthSeen=!!c[1].healthSeen;\n"
              "  API=c[1].API; PROFILE.webp=c[1].webp;\n"
              "  return iconUrl(c[2]); });\n"
              "console.log(JSON.stringify(out));\n")
    _f7 = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _f7.write(_js7)
    _f7.close()
    _r7 = _sub4.run(["node", _f7.name], capture_output=True, text=True, timeout=90)
    ok(_r7.returncode == 0, "the cover-URL rule runs clean", (_r7.stderr or "")[:300])
    if _r7.returncode == 0:
        for _c7, _got7 in zip(_ART, _json4.loads(_r7.stdout)):
            _lbl, _st, _g, _must, _never = _c7
            ok(_must in str(_got7), "%s -> %s" % (_lbl, _must), "it asked for %r" % _got7)
            if _never:
                ok(_never not in str(_got7),
                   "...and never a PC that is not answering",
                   "%s asked %r" % (_lbl, _got7))

    # ...and the same for the full-size cover the game panel's banner loads.
    ok("state.onConsole" in _full_src,
       "the full-size cover is not asked of a PC on the console-only lane either",
       "iconUrlFull reads icon_url, which is a companion's address")

    # THE CONSOLES MUST ANSWER THE ROUTE THE PAGE NOW ASKS FOR, and answer it with the original
    # when they have no thumbnail - a 404 would run the cover's error path and leave initials.
    for _src7, _who7 in ((_ps5c, "PS5"), (_ps4c, "PS4")):
        ok('"/thumb/"' in _src7, "the %s serves /thumb/" % _who7)
    # AND THEY MAKE ONE FIRST. The fallback is still there and still matters - a shape
    # shared/pms_thumb.h will not decode, or a title with no art at all - but it is now the THIRD
    # answer, after the cache and after making one on the spot. It used to be the second, and with
    # no PC on the network the cache was always empty, so every card fell back to the full-size
    # 512 px PNG: 25 MB to paint the owner's PS5 library, 7 MB for the PS4's.
    ok("thumb_fill_one" in _ps5c and "thumb_make" in _ps5c,
       "the PS5 makes its own card-sized covers, from the games' own files")
    ok("thumb_fill_one" in _ps4c and "thumb_make" in _ps4c,
       "...and so does the PS4, which with no PC had no small cover at all")
    ok("send_thumb" in _ps5c and "send_icon(fd, tid, req)" in _ps5c,
       "...and the PS5 still falls back to the original rather than 404ing")
    ok("icon_path_for(tid, ip2" in _ps4c,
       "...and so does the PS4")
    ok("thumb_route" in _ps5c and "thumb_route" in _ps4c,
       "...and both say so in /api/health, so an older build is never asked")

    # THE PRESS AND THE ROW READ THE SAME MATRIX. Built separately they drift, which is how a
    # homebrew came to be offered "Send again" and nothing else on a lane where the word for what
    # the button did was "Install".
    _press4 = _jsfn(_uiA, "phbPress")
    ok("phbActs(" in _press4, "the press asks that one place what the item can do")
    _paint4 = _jsfn(_uiA, "phbPaintTile")
    ok("phbActs(" in _paint4, "...and so does the row of buttons it opens")
    ok('it.shape!=="pkg"' not in _press4 and "shape !== \"pkg\"" not in _press4,
       "the press carries no shape refusal of its own")

    # ---- THE REPLY BUFFER MUST FIT ITS PARTS ---------------------------------------------------
    # snprintf truncates in silence. out[2600] held a reply whose parts total about 6.7 KB, so the
    # PS5 answered exactly 2599 bytes of invalid JSON the moment one more field was added - the same
    # shape of failure a 900-byte buffer once caused by cutting a 117-entry title list off at 72.
    # COMMENTS ARE NOT CODE, and this check read one. The note above the buffer explains the bug by
    # naming the old size, so the pattern found "out[2600]" in prose and measured that - which is
    # why shrinking the real buffer back to 2600 left this green. Strip comments first.
    import re as _re2
    # THE WHOLE ROUTE, NOT THE FIRST 9000 BYTES OF IT. The window was a magic number, and the
    # route grew past it: "it was truncated" landed at offset 9024 and this check went red over
    # twenty-four characters, having found nothing wrong. The next route's own `if (!strcmp(path,`
    # is where this one ends, which is the boundary the check actually means - and it keeps the
    # reason the window existed at all, which is that a LATER route declares its own out[340] and
    # would be measured instead.
    # COMMENTS STRIPPED BEFORE THE CUT, not after: a comment 296 bytes into this route quotes
    # `if (!strcmp(path, "/api/payloads"))` while explaining an old bug, so cutting first ended the
    # slice inside the prose and found none of the code.
    _pl = _re2.sub(r"/\*.*?\*/", "", _ps5c, flags=_re2.S)
    _pl = _pl.split('if (!strcmp(path, "/api/payloads"))', 1)[1]
    _cut = _pl.find('if (!strcmp(path, "/api/')
    if _cut > 0:
        _pl = _pl[:_cut]
    # FIRST occurrence of each, not the last. `out` shares a line with esc2 so anchoring on "char "
    # missed it - and a dict comprehension over every match then picked up the NEXT route's own
    # out[340] instead, which made this check pass with the buffer shrunk back to 2600. A check that
    # survives its own perturbation is not a check.
    _sizes = {}
    for _m in _re2.finditer(r"\b(live|have|apps|have_p|esc2|out)\[(\d+)\]", _pl):
        _sizes.setdefault(_m.group(1), int(_m.group(2)))
    _need = sum(v for k, v in _sizes.items() if k != "out")
    ok(_sizes.get("out", 0) >= _need,
       "the /api/payloads reply buffer is at least as big as the parts it concatenates",
       "out=%d, parts=%d %s" % (_sizes.get("out", 0), _need, _sizes))
    ok("it was truncated" in _pl,
       "...and says so if it ever is, instead of sending half a document")

    # ---- ONE DOWNLOAD MUST NOT EMPTY THE SHELF -------------------------------------------------
    # A PC with no folder served the shipped catalogue, so all eighteen tiles appeared and could be
    # pressed. The folder then started being created automatically, so an empty scan became
    # possible - guarded by falling back to the shipped copy when the scan found NOTHING. Then the
    # owner took an update on that PC, one file landed in the new folder, the scan was no longer
    # empty, the guard no longer fired, and the whole panel became that single file: "Nothing here
    # for this console" on the other tab, and no payloads or homebrews anywhere.
    #
    # A folder holding SOME of the items is the ordinary case - it is what every PC looks like
    # between the first download and the last - so this builds exactly that and checks the panel
    # still describes the whole fleet.
    _d2 = tempfile.mkdtemp()
    try:
        _root2 = os.path.join(_d2, "Mutant Payloads & HomeBrews")
        _P.ensure_source_tree({"payloads": {"root": _root2}})
        _sub = os.path.join(_root2, "Payloads", "PS5", "pkg mutant shop")
        os.makedirs(_sub, exist_ok=True)
        _src = os.path.join(ROOT, "ps5-app", "onconsole", "PKG-MUTANT-SHOP.elf")
        if os.path.exists(_src):
            shutil.copy(_src, os.path.join(_sub, "PKG-MUTANT-SHOP.elf"))
        _c2, _s2 = _P.live_catalog({"payloads": {"root": _root2}}, os.path.join(ROOT, "web"))
        _i2 = _c2.get("items") or []
        # EXACTLY THE CATALOGUE, NOT "AT LEAST". `>=` passes for 36 rows as happily as for 29,
        # and that is not hypothetical: a merge that wrote into the memoised shipped catalogue
        # returned 36 rows for this 29-row catalogue, seven programs duplicated, and this
        # assertion was green throughout. A count is either right or it is not.
        ok(len(_i2) == len(items),
           "a folder holding ONE file shows the whole catalogue and nothing twice",
           "%d items with one file present, %d shipped" % (len(_i2), len(items)))
        _plats = {str(i.get("platform") or "").upper() for i in _i2}
        ok({"PS4", "PS5"} <= _plats,
           "...and both consoles still have something to show", "%s" % sorted(_plats))
        # The copy that IS there must be described by the file, not by the shipped record - that is
        # the whole reason for preferring the live entry.
        _ours5 = [i for i in _i2 if i.get("ours") and i.get("platform") == "PS5"]
        ok(bool(_ours5) and _ours5[0].get("version") == _P.ours_version(
            os.path.join(_sub, "PKG-MUTANT-SHOP.elf")),
           "...and the file that is present is described by the file")
    finally:
        shutil.rmtree(_d2, ignore_errors=True)

    # ---- THE APP CAN REPLACE ITS OWN EXE -------------------------------------------------------
    # The panel could update every payload and every homebrew and not the one file running it, so a
    # PC took an update, reported the new version, and stayed the old companion. This drives the
    # real swap: a file:// "release", the actual download, the size and MZ checks, both renames.
    _d3 = tempfile.mkdtemp()
    _real_running = _P.running_exe
    try:
        _exe = os.path.join(_d3, "PKG-MUTANT-SHOP.exe")
        with io.open(_exe, "wb") as f:
            f.write(b"MZ" + b"old build" * 64)
        _newbytes = b"MZ" + b"new build" * 64
        _src3 = os.path.join(_d3, "release.exe")
        with io.open(_src3, "wb") as f:
            f.write(_newbytes)

        # EACH CASE IS ITS OWN RELEASE. update_self() replaces the exe once per release tag - our
        # own entry appears once per console, so "Update all" calls it twice for one release and the
        # second call must not try to move the running image again. Reusing one tag here would make
        # the download-integrity cases below skip the download entirely and pass for the wrong
        # reason, which is how this file found that guard's edge in the first place.
        _tagn = [0]

        def _rel_for(path, size, tag=None):
            if tag is None:
                _tagn[0] += 1
                tag = "v9.9.%d" % _tagn[0]
            return {"tag": tag, "assets": [
                {"name": "PKG-MUTANT-SHOP.exe",
                 "url": "file:///" + path.replace(os.sep, "/"), "size": size}]}

        _P.running_exe = lambda: _exe
        _ok3, _msg3 = _P.update_self({}, _rel_for(_src3, len(_newbytes)))
        ok(_ok3, "the app replaces its own exe", _msg3)
        ok(io.open(_exe, "rb").read() == _newbytes,
           "...and the file under the app's own name IS the new build")
        # The build that was running has to survive under a name of its own: it is the file this
        # process is still executing from, so deleting it at swap time would pull the floor out.
        ok(os.path.exists(_exe + ".old"), "...and the running build is kept aside, not deleted")
        ok(not os.path.exists(_exe + ".new"), "...and no half-finished download is left behind")
        _P.sweep_old_exe()
        ok(not os.path.exists(_exe + ".old"), "...and the next start clears the old build away")

        # A TRUNCATED OR WRONG DOWNLOAD MUST NOT BECOME THE APP. Both of these used to be the way
        # an update lane destroys a working install, and the running build has to be untouched
        # afterwards - not restored, never moved.
        _short = os.path.join(_d3, "short.exe")
        with io.open(_short, "wb") as f:
            f.write(_newbytes[:20])
        _ok4, _msg4 = _P.update_self({}, _rel_for(_short, len(_newbytes)))
        ok(not _ok4 and io.open(_exe, "rb").read() == _newbytes,
           "a short download is refused and the app is left alone", _msg4)
        _html = os.path.join(_d3, "notanexe.bin")
        with io.open(_html, "wb") as f:
            f.write(b"<html>rate limited</html>")
        _ok5, _msg5 = _P.update_self({}, _rel_for(_html, os.path.getsize(_html)))
        ok(not _ok5 and io.open(_exe, "rb").read() == _newbytes,
           "something that is not a Windows program is refused", _msg5)
        ok(not os.path.exists(_exe + ".new"),
           "...and neither refusal leaves a stray file next to the app")

        # Running from source, there is no exe to replace and it must say so rather than guess.
        _P.running_exe = lambda: None
        _ok6, _ = _P.update_self({}, _rel_for(_src3, len(_newbytes)))
        ok(not _ok6, "running from source, there is nothing to replace")

        # TAKING BOTH OF OUR TILES IS ONE UPDATE, NOT TWO. Our own entry appears once per console,
        # so "Update all" calls this twice within a second. The second call used to find the running
        # image already renamed aside by the first and fail trying to move it again - so a PC that
        # had just updated itself perfectly told the owner "Could not set the running app aside
        # (PermissionError)". Measured on the owner's second PC, PS5 row then PS4 row.
        _P.running_exe = lambda: _exe
        _rel7 = _rel_for(_src3, len(_newbytes), tag="v9.9.100")
        _P._swapped_to.clear()
        _okA, _msgA = _P.update_self({}, _rel7)
        # AND THE SLOT THE FIRST SWAP USED IS NOT AVAILABLE TWICE. In the real thing <exe>.old is
        # the image this process is executing from, so it can be neither deleted nor replaced until
        # the process ends - which is what made the second call fail. A directory in its place is
        # the same refusal from the filesystem, and it is reproducible on any machine.
        _oldp = _exe + ".old"
        if os.path.exists(_oldp):
            os.remove(_oldp)
        os.makedirs(_oldp)
        _okB, _msgB = _P.update_self({}, _rel7)
        shutil.rmtree(_oldp, ignore_errors=True)
        ok(_okA and _okB, "taking the second of our two tiles is not a failure",
           "first=%r second=%r" % (_msgA, _msgB))
        ok("ermission" not in _msgB and "aside" not in _msgB,
           "...and it does not report a permission error for work already done", _msgB)
        ok(io.open(_exe, "rb").read() == _newbytes,
           "...and the app on disk is still the new build")
        # A DIFFERENT release must still be taken: the guard is per release, not for ever.
        _P._swapped_to.clear()
        _newer = os.path.join(_d3, "newer.exe")
        with io.open(_newer, "wb") as f:
            f.write(b"MZ" + b"newer build" * 64)
        _okC, _ = _P.update_self({}, {"tag": "v9.9.10", "assets": [
            {"name": "PKG-MUTANT-SHOP.exe",
             "url": "file:///" + _newer.replace(os.sep, "/"),
             "size": os.path.getsize(_newer)}]})
        ok(_okC and io.open(_exe, "rb").read().endswith(b"newer build"),
           "...while the next release is still installed")
    finally:
        _P.running_exe = _real_running
        shutil.rmtree(_d3, ignore_errors=True)

    # running_exe() IS THE GATE on all of the above, so it has to be honest about this process:
    # under the test runner nothing is frozen, and a stub that returned a path anyway would let the
    # swap loose on whatever sys.executable happens to be - the python interpreter.
    ok(_P.running_exe() is None, "running_exe() names no exe when the build is not frozen",
       "%r" % (_P.running_exe(),))

    # ---- SIZE CANNOT VOUCH FOR OUR OWN ARTIFACT ------------------------------------------------
    # Every "already on the console" shortcut in the engine compares lengths. A build of this app
    # differs from the last by a version string of the same width, so the length does not move -
    # three consecutive releases of the PS4 payload are all 9,522,528 bytes. The shortcut therefore
    # reported a freshly updated payload as already there, skipped the send, and the Run shortcut
    # started the console's OLD copy while the panel showed the new number.
    ok(_P.size_can_vouch({"ours": False}) is True,
       "a third-party payload may still be vouched for by its size")
    ok(_P.size_can_vouch({"ours": True}) is False,
       "our own artifact may not - its length does not change between builds")
    ok(_P.size_can_vouch({}) is True, "an item that says nothing is not ours")
    # ...and the three shortcuts really consult it, rather than each keeping its own rule.
    _eng2 = io.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    # FOUND, NOT LISTED. This used to name three functions and check each of them, which passed
    # for as long as those were the only three. A fourth size shortcut was then added -
    # install_ours(), placing our own ELF in the payload managers' folders - and it compared the
    # length alone, which is the exact mistake size_can_vouch() exists to prevent, on the exact
    # two files its docstring is about. The gate could not see it: a hardcoded list cannot catch
    # the case nobody thought to add to it.
    #
    # The shortcut has one shape - ask the console how big a file is, compare that to the local
    # length, skip the write if they match - so every line that does it must also ask whether a
    # length can be trusted. Asking console_file_size() for anything else is fine and common:
    # _pldmgr_sidecar uses `is not None` to find out whether a file exists at all, which is a
    # different question and needs no such guard.
    _shortcuts, _unguarded = [], []
    for _ln in _eng2.split("\n"):
        _t = _ln.strip()
        if _t.startswith("#") or "console_file_size(" not in _t or "==" not in _t:
            continue
        _shortcuts.append(_t[:84])
        if "size_can_vouch(" not in _t:
            _unguarded.append(_t[:84])
    ok(len(_shortcuts) >= 3,
       "the gate found the size shortcuts rather than being told them",
       "%d found" % len(_shortcuts))
    ok(not _unguarded,
       "every size shortcut asks whether a length can be trusted",
       "our own ELF keeps its length across releases, so these would skip a real update: "
       + " | ".join(_unguarded))

    # The evidence itself, so this cannot quietly stop being true: our own catalogue entries record
    # the PS4 and PS5 artifacts, and a build that changed one byte of version would otherwise look
    # like a different file.
    _ours = [i for i in items if i.get("ours")]
    ok(len(_ours) == 2, "the catalogue carries both of our artifacts", "%d" % len(_ours))

    # ---- THE PANEL HAS THREE ANSWERS FOR "INSTALLED", NOT TWO ----------------------------------
    # installed arrives true / false / null, and null means the reply is not about that console.
    # Printing "Not installed" for null asserts a fact about a console nobody asked.
    _ui2 = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    ok('(it.installed===false)?t("phb_notinstalled")' in _ui2,
       "the tile prints Not installed only when the console actually said so")
    ok('t("phb_unkinst")' in _ui2, "...and an unknown state has a word of its own")
    ok('(it.installed===true)?t("phb_installed")' in _ui2,
       "...and Installed only when the console actually said so")
    # A press on an unknown must ASK, not install over the top. CHECKED BY RUNNING IT, further
    # down ("AND THE PAGE MUST OFFER IT") - this used to look for the literal text of the
    # condition, which survives inverting it and dies on reformatting it. What is left here is the
    # part that is genuinely about the words on the tile.
    ok('t("phb_unknown")' in _ui2,
       "a payload nothing listens for has a sentence of its own")
    # The badge must be re-derived from the server, never assumed.
    ok("PHB.ups=PHB.ups.filter" not in _ui2,
       "taking an update no longer empties the update row on trust alone")
    _upone = _ui2.split("function phbUpOne(", 1)[1].split("\nfunction ", 1)[0]
    # phbCheck(FALSE), not true. It must re-ask - assuming the row is gone is how "I installed the
    # update and it shows the update again" went unexplained - but `true` is FORCE, and force on
    # this lane means "ask GitHub again about every tracked project": ten serial reads on the
    # console's single upstream worker, half a minute of "Working..." in the drawer the owner is
    # still looking at. It bought nothing. The only fact that changed is which version this
    # console now holds, and that comes from the note the download lane just wrote.
    # 3.99.5 (CONTRACT D4): the re-ask is phbAfter(), the one tail every PHB action shares -
    # load, then phbCheck(false). Either spelling is the same check; force is still never it.
    _after = _ui2.split("function phbAfter(", 1)[1].split("\nfunction ", 1)[0] \
        if "function phbAfter(" in _ui2 else ""
    ok("phbCheck(false)" in _upone
       or ("phbAfter(" in _upone and "phbCheck(false)" in _after),
       "...it re-asks what is still outstanding, without re-reading every project's release page")
    ok("phbCheck(true)" not in _upone and "phbCheck(true)" not in _after,
       "...and taking one update does not force a cold sweep of the other nine")

    # ---- EVERY P.X THE SERVER CALLS MUST EXIST --------------------------------------
    # A name that is only ever reached through a module attribute is invisible to the linter and to
    # every test that does not execute that exact line. Writing this gate caught a real one the
    # same hour: _payloads_get called P.invalidate_live_catalog(), which does not
    # exist and never did - it parsed, it linted clean, and it would have thrown the first time
    # anybody finished a download.
    import re as _re2
    _srv = _io2.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    _called = sorted(set(_re2.findall(r"payload_engine\.([A-Za-z_][A-Za-z0-9_]*)", _srv)))
    _absent = [x for x in _called if not hasattr(P, x)]
    ok(not _absent, "every P.* the server calls exists", ", ".join(_absent))
    ok(len(_called) > 15, "...and the check is actually looking at something", str(len(_called)))

    # ---- AN APP FOLDER IS NOT A FILE TO BE REPLACED ----------------------------------------------
    # For a folder-shaped app the item's recorded path IS the folder, so local_path() answers with a
    # directory. download_asset's backup step then tried to rename the whole app aside, which
    # Windows refuses outright - re-taking XPSemu answered "could not replace the old file" and
    # changed nothing at all. What is downloaded for one of those is an archive BESIDE the folder.
    _pl2 = _io2.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    _da = _pl2.split("def download_asset(", 1)[1].split("\ndef ", 1)[0]
    ok("        if os.path.isfile(p):\n            (olds if " in _da,
       "download_asset only backs up an old FILE",
       "os.path.exists() is true for the app folder and renaming it fails")
    ok('os.replace(p, p + ".bak")' in _da, "...and the backup is still what it was")

    # ---- THE ARCHIVE IS FOUND BY THE NAME IT LANDED AS -------------------------------------------
    # The folder keeps the title id inside it (PPSA97358) and the new archive is identified by the
    # folder it landed in (xpsemu), so looking it up by the updated item's id found nothing: the
    # update reported success and left the archive closed with the old app still in place.
    _oa = _srv.split("def _open_archive(", 1)[1].split("\n    def ", 1)[0]
    ok("fname" in _oa.split("\n", 1)[0], "_open_archive takes the file name")
    ok('c.get("file")' in _oa, "...and matches on it")
    for _lane in ("_payloads_get", "_payloads_update"):
        _body = _srv.split("def %s(" % _lane, 1)[1].split("\n    def ", 1)[0]
        ok("_open_archive(" in _body, "%s opens an archive it fetched" % _lane)
        _args = _body.split("_open_archive(", 1)[1].split("\n\n", 1)[0]
        ok("fname=" in _args, "...and tells it the name it was downloaded as",
           "%s: %s" % (_lane, _args.strip()[:100]))

    # ---- TWO PCs, ONE OF THEM MISSING FILES THE OTHER HAS ----------------------------------------
    # The second PC runs the same exe, so it carries the same BAKED catalogue - built on the first
    # PC, where the emulators are present - while its own folder has none of them. Its live scan
    # therefore offers each one, keyed by the project's name, beside a baked entry for the same
    # program keyed by the title id inside the file. Different keys, so a merge on (id, platform)
    # kept both: the owner's PS5 showed 32 rows where the catalogue has 25, with seven programs
    # listed twice - once "Download", once "Download again".
    #
    # Built here rather than mocked: the baked half is the real catalogue, and the live half is
    # the real one with the emulators taken out, which is exactly what that PC's scan returns.
    _baked = json.load(io.open(CAT, encoding="utf-8"))
    _kept = [i for i in _baked["items"] if i.get("shape") != "folder"]
    _gone = [i for i in _baked["items"] if i.get("shape") == "folder"]
    ok(len(_gone) >= 3, "the catalogue has folder apps to take away", str(len(_gone)))
    _live = {"items": list(_kept) + P.available_items(cur, _kept)}
    _m = P._merged({"items": [dict(i) for i in _baked["items"]]}, _live)["items"]

    _by = {}
    for i in _m:
        _by.setdefault((i.get("platform"), str(i.get("title") or i["id"]).lower()), []).append(i)
    _dup = dict((k, v) for k, v in _by.items() if len(v) > 1)
    ok(not _dup, "a PC missing a file does not list that program twice",
       "; ".join("%s x%d" % (k[1], len(v)) for k, v in sorted(_dup.items())[:4]))

    # ...and the surviving row is the useful one: it still knows the title id, and it says this
    # PC does not hold the bytes so the drawer can offer the download.
    for _g in _gone:
        _row = [i for i in _m
                if str(i.get("title_id") or "") == str(_g.get("title_id") or "")
                and i.get("platform") == _g.get("platform")]
        ok(len(_row) == 1, "%s survives exactly once" % _g.get("title_id"), str(len(_row)))
        if _row:
            ok(_row[0].get("have") is False,
               "...and says this PC does not have it",
               "%s have=%r" % (_g.get("title_id"), _row[0].get("have")))
            ok(not _row[0].get("offer"),
               "...and is a real entry, so its tile still shows",
               "%s offer=%r" % (_g.get("title_id"), _row[0].get("offer")))

    # ---- THE ITEM'S NAME IS NEVER GREYED --------------------------------------------------------------
    # REWRITTEN 4.0.1: Get more was a list whose names were all coloured, told apart from the sentence beside them by
    # nothing else, and a rule left behind further down greyed the names of what was there already. It is tiles now, in the
    # look of the main view: what is new to get is coloured, and the name of what is there is as bright as any tile's.
    # Source order is the whole mechanism here, so the check reads it: nothing after the two rules sets the colour again.
    _pg = _io2.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _css = _pg.split("<style", 1)[1].split("</style>", 1)[0]
    _at = _css.find("#phb .phbtile.get .n{")
    _at2 = _css.find("#phb .phbtile.get.got .n{")
    ok(0 < _at < _at2, "a tile of Get more has a rule for its name, and one for the name of what is there")
    ok("color:var(--accent)" in _css[_at:_css.find("}", _at)] and "color:inherit" in _css[_at2:_css.find("}", _at2)],
       "...what is new to get is coloured, what is there has the tile's own ink")
    _after = _css[_css.find("}", _at2):]
    _later = [ln.strip() for ln in _after.split("\n") if ".n{" in ln and "color:" in ln and ".phbtile.get" in ln]
    ok(not _later, "...and nothing later re-colours either", "a rule after it wins on source order: " + "; ".join(_later)[:120])

    # ---- OUR OWN ELF GOES WHERE THE CONSOLE'S PAYLOAD MANAGER LOOKS ------------------------------
    # The owner asked for our two ELFs to be placed in the folders their payload managers read, so
    # a console can start the app on its own with no PC awake: Payload Manager's
    # /data/pldmgr/payloads/<stem>/<file> on the PS5, GoldHEN's flat /data/payloads on the PS4.
    # ONLY ours - every other payload keeps going exactly where it went before.
    ok(P.GOLDHEN_PAYLOAD_DIR == "/data/payloads",
       "GoldHEN's folder is where GoldHEN reads", P.GOLDHEN_PAYLOAD_DIR)
    ok(P.PLDMGR_DIR == "/data/pldmgr/payloads",
       "Payload Manager's folder is where it resolves /loadpayload against", P.PLDMGR_DIR)

    _ours = [i for i in _scanned if i.get("ours")]
    ok(len(_ours) == 2, "both of our ELFs are in the catalogue", str(len(_ours)))
    _want = {
        "PKG-MUTANT-SHOP.elf": "/data/pldmgr/payloads/PKG-MUTANT-SHOP/PKG-MUTANT-SHOP.elf",
        "PKG-MUTANT-SHOP-PS4.elf": "/data/payloads/PKG-MUTANT-SHOP-PS4.elf",
    }
    for i in _ours:
        ok(P.manager_dest(i) == _want.get(i.get("file")),
           "%s lands where its payload manager looks" % i.get("file"),
           "%r, wanted %r" % (P.manager_dest(i), _want.get(i.get("file"))))
    for i in _scanned:
        if i.get("ours"):
            continue
        ok(P.manager_dest(i) == "",
           "%s is left exactly where it was" % i.get("file"),
           "this feature is for our own ELFs and nothing else")

    # ---- AND EVERY LANE THAT BRINGS A NEW COPY IN REACHES THEM -----------------------------------
    # Traced end to end: the two sends, the Run shortcut that returns early, the download, the
    # update, and the unattended PS4 hand-over. Missing one is the whole defect - it is how the
    # console ends up holding the build before last with nothing on screen to say so.
    _pl3 = _io2.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    # DRIVEN, NOT GREPPED. The first version of this asked whether the function body contained
    # "install_ours(" - and it passed with that call sitting inside `if False:`. A grep cannot
    # tell a reachable call from a dead one. So both send lanes are run here against a bridge
    # that records what it is asked to write, with the loader POST stubbed out, and what is
    # checked is the write.
    class _RecBridge(object):
        def __init__(self):
            self.wrote = []
            self.ip = "10.0.0.1"

        def fs_write(self, path, data, size=None, timeout=None):
            self.wrote.append((path, size))
            return True

        def fs_list(self, path, timeout=None):
            return []                       # nothing on this console yet

    _ourps4 = [i for i in _ours if i.get("platform") == "PS4"]
    _ourps5 = [i for i in _ours if i.get("platform") == "PS5"]
    ok(_ourps4 and _ourps5, "both of ours are available to drive")

    # REWRITTEN 4.0.0: THE SENDS READ A FOLDER OF THEIR OWN. They were handed cfg {} and so read the
    # owner's folder; in test mode (CONTRACT C0.2) cfg {} is a temporary folder, and a test never
    # names the owner's. What these checks are about is WHERE the bytes go, not which bytes, so each
    # item sent below gets a small stand-in at its own relative path in a temporary root.
    _send_root = tempfile.mkdtemp(prefix="pms-send-")
    _send_cfg = {"payloads": {"root": _send_root}}

    def _standin(_it):
        _sp = os.path.join(_send_root, str(_it.get("path") or _it.get("file") or "x.elf")
                           .replace("/", os.sep))
        os.makedirs(os.path.dirname(_sp), exist_ok=True)
        with io.open(_sp, "wb") as _fh:
            _fh.write(ELF_HEAD)
        return _it

    if _ourps4:
        _posted = []
        _real_open = P.urllib.request.urlopen

        class _Resp(object):
            def read(self):
                return b""

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def _fake_open(req, timeout=None):
            _posted.append(getattr(req, "full_url", str(req)))
            return _Resp()

        _rb = _RecBridge()
        P.urllib.request.urlopen = _fake_open
        try:
            _ok4, _msg4 = P.send_ps4("10.0.0.1", _send_cfg, _standin(_ourps4[0]), bridge=_rb)
        finally:
            P.urllib.request.urlopen = _real_open
        ok(_ok4, "the PS4 send still succeeds", str(_msg4)[:80])
        ok(any(":9090" in u for u in _posted),
           "...still hands the bytes to GoldHEN's loader",
           "that POST is what RUNS the payload and must not be replaced by the file write")
        ok(any(p == "/data/payloads/PKG-MUTANT-SHOP-PS4.elf" for p, _z in _rb.wrote),
           "...and leaves a copy where GoldHEN's menu looks",
           "wrote: %r" % ([p for p, _z in _rb.wrote],))

    if _ourps5:
        _rb5 = _RecBridge()
        _rb5.pldmgr = None                  # no Payload Manager: the upload still has to happen
        _ok5, _msg5 = P.send_ps5(_rb5, _send_cfg, _standin(_ourps5[0]))
        ok(any(p == "/data/pldmgr/payloads/PKG-MUTANT-SHOP/PKG-MUTANT-SHOP.elf"
               for p, _z in _rb5.wrote),
           "the PS5 send writes Payload Manager's own copy",
           "wrote: %r" % ([p for p, _z in _rb5.wrote],))
        ok(any(p.endswith("PKG-MUTANT-SHOP.elf.json") for p, _z in _rb5.wrote),
           "...and the sidecar beside it, so a console that never had it lists the folder")

    # A HELPER TAKES THE SAME LANE, AND MUST NOT TAKE OURS. Driven here rather than over the LAN
    # because send_ps5() starts what it uploads - there is no copy-without-running verb for a
    # payload - and rehearsing that would load an unknown payload onto an idle console.
    _helper5 = [i for i in _scanned
                if i.get("helper_for") and i.get("platform") == "PS5"]
    if _helper5:
        _hb5 = _RecBridge()
        _hb5.pldmgr = None
        _hok, _hmsg = P.send_ps5(_hb5, _send_cfg, _standin(_helper5[0]))
        _hdest = P.ps5_payload_dest(_helper5[0])
        ok(any(p == _hdest for p, _z in _hb5.wrote),
           "a helper is uploaded where Payload Manager will run THAT copy",
           "wanted %s, wrote %r" % (_hdest, [p for p, _z in _hb5.wrote]))
        ok(not any("PKG-MUTANT-SHOP" in p for p, _z in _hb5.wrote),
           "...and nothing of ours is written for a payload that is not ours",
           "wrote: %r" % ([p for p, _z in _hb5.wrote],))
        ok(P.manager_dest(_helper5[0]) == "",
           "...which is decided by manager_dest, not by the caller remembering to ask")

    # ...and nothing of ours happens for a payload that is not ours.
    _other4 = [i for i in _scanned
               if i.get("platform") == "PS4" and i["kind"] == "payload" and not i.get("ours")]
    if _other4:
        _posted2 = []
        _real_open2 = P.urllib.request.urlopen

        class _R2(object):
            def read(self):
                return b""

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def _fake2(req, timeout=None):
            _posted2.append(getattr(req, "full_url", str(req)))
            return _R2()

        _rb2 = _RecBridge()
        P.urllib.request.urlopen = _fake2
        try:
            P.send_ps4("10.0.0.1", _send_cfg, _standin(_other4[0]), bridge=_rb2)
        finally:
            P.urllib.request.urlopen = _real_open2
        ok(not _rb2.wrote,
           "sending somebody else's payload writes no file at all",
           "that lane is unchanged for everything but ours; wrote %r" % (_rb2.wrote,))
        ok(any(":9090" in u for u in _posted2),
           "...while it is still sent - so the 'no file' above is about the copy, not a send that "
           "never happened", repr(_posted2)[:120])
    shutil.rmtree(_send_root, ignore_errors=True)

    for _lane in ("_payloads_update", "_payloads_get"):
        _body = _srv.split("def %s(" % _lane, 1)[1].split("\n    def ", 1)[0]
        ok("_place_ours(" in _body, "%s places our ELF on the consoles" % _lane,
           "this is the owner's 'downloading it, updating it' case")
    # (REWRITTEN 4.0.0: both presses on our own shop are one method now.)
    _run = _srv.split("def _pl_press_ours(", 1)[1].split("\n    def ", 1)[0]
    ok("there.%s\" % (title, self._place_ours(" in _run,
       "the PS4 Run shortcut places one too",
       "it returns early when the console's copy is current, so it reached no placement at all")
    _auto = _srv.split("def ps4_start_shop(", 1)[1].split("\ndef ", 1)[0]
    # (3.99.5, CONTRACT C6: the copy is left by _ps4_leave_our_copy, after the shop answers and
    # only when the console's own copy is not newer.)
    if "_ps4_leave_our_copy(" in _auto:
        _auto += _srv.split("def _ps4_leave_our_copy(", 1)[1].split("\ndef ", 1)[0]
    ok("install_ours(" in _auto,
       "the unattended PS4 hand-over leaves a copy behind",
       "a PS4 payload never survives a reboot, so this is how ours usually arrives at all")

    # ---- NONE OF IT MAY FAIL ITS CALLER ----------------------------------------------------------
    # A download works today with every console switched off and has to keep working that way.
    _po = _srv.split("def _place_ours(", 1)[1].split("\n    def ", 1)[0]
    ok("try:" in _po and "except Exception" in _po,
       "placing on a console cannot raise into the lane that called it")
    _io_ours = _pl3.split("def install_ours(", 1)[1].split("\ndef ", 1)[0]
    ok('return True, ""' in _io_ours,
       "...and 'not ours' and 'no console' are both success, not failure")

    # ---- A DRY RUN WRITES NOTHING, ANYWHERE ON THE WAY --------------------------------------------
    # /api/install has honoured dry_run since a test suite installed real games on the owner's
    # console. The extras copy runs BEFORE that route is reached, so for one build "ask what this
    # would do" answered by writing 56 files into /data/PCSX2 - measured. Every console-touching
    # step between the button and _install() has to consult the same flag.
    _pl = _io2.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    _se = _pl.split("def send_extras(", 1)[1].split("\ndef ", 1)[0]
    ok("dry_run" in _se.split("\n", 1)[0], "send_extras takes a dry run")
    _before = _se.split("if dry_run:", 1)[0] if "if dry_run:" in _se else _se
    ok("if dry_run:" in _se, "...and acts on it")
    ok("fs_write" not in _before and "fs_mkdir" not in _before,
       "...before it touches the console",
       "a write above the dry-run return happens whatever the caller asked")
    _act = _srv.split('if what == "install":', 1)[1].split("\n        if what ==", 1)[0]
    ok("send_extras(" in _act, "the install lane places the extras")
    # Up to the line that checks the result - splitting on the first ")" lands inside
    # "log=lambda m: print(m)" and reads an empty argument list, which is a check that passes
    # whatever is written there.
    _call = _act.split("send_extras(", 1)[1].split("if not _exok", 1)[0]
    ok("dry_run" in _call, "...and passes the dry run straight through",
       "the flag exists one layer down and is never consulted: " + _call.strip()[:90])

    # ---- THE CATALOGUE DESCRIBES WHAT IS NOT HERE, AND THE PANEL CAN OFFER IT --------------------
    # The panel's list used to BE the folder listing, so nothing could be offered that had not
    # already been downloaded - the one thing a "get this" feature needs.
    # THE MECHANISM, NOT THE INVENTORY. This asserted that at least one item had have:False - i.e.
    # that the owner's folder was missing something - which makes the suite a coin toss on what
    # they happen to have downloaded. It went red the day the folder became complete (25 of 25
    # have:True), which is the best possible state and not a fault. What must hold is that the
    # catalogue CAN say "not here" and that the drawer reads it: the field is present on every
    # item, the generator can emit False, and the Download drawer filters on it.
    ok(all("have" in i for i in items),
       "every catalogue item says whether this machine holds it",
       "%d of %d carry a `have` field" % (sum(1 for i in items if "have" in i), len(items)))
    # SET IN companion/payloads.py, not in the generator - the generator only serialises what
    # catalog() built. Three sites decide it: a default of True (:1290), an offer row that is
    # False by construction (:1358), and the live answer from whether this machine holds the file
    # (:1548). The last is the one that matters, and `have` is the BUILD machine's fact in a
    # shipped catalogue, which is why the console overrides it in phbFromConsole.
    _paysrc = io.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    ok(_paysrc.count("_shipped_have(cfg, it") == 3 and "p = local_path(cfg, it)" in
       _paysrc.split("def _shipped_here(", 1)[1].split("\ndef ", 1)[0],
       "...and it is decided by whether this machine actually holds the file")
    ok('"have": False, "offer": True' in _paysrc,
       "...and an offered item is marked not-held by construction")
    _avail = [i for i in items if i.get("have") is False]
    if _avail:
        ok(True, "...and %d item(s) are currently offered rather than held" % len(_avail))
    else:
        ok(True, "...and the owner's folder currently holds every catalogue item (25 of 25)")
    for i in _avail:
        ok(i.get("offer") is True,
           "%s is marked as an invented row" % i.get("id"),
           "the grid hides stubs by this flag, so an unmarked one is drawn as a dead tile")
        ok(bool(i.get("dest_dir")),
           "%s says where it would be downloaded to" % i.get("id"),
           "without dest_dir the download has no destination and refuses")
        ok(bool(i.get("platform")),
           "%s says which console it is for" % i.get("id"))
        # (4.0.0: an item with no upstream at all is `local_only` - the tile says which file to put where - or comes with
        # the app, "carried/...".)
        ok(bool(i.get("repo")) or bool(i.get("source_only")) or bool(P.source_key(i)) or P.carried_here(i)
           or (i.get("local_only") is True and i.get("repo") is None and bool(i.get("drop_file"))),
           "%s either has an upstream or says it has none" % i.get("id"))

    # An extension that pick_asset would reject makes an item permanently un-gettable, and the
    # panel reports that as "no file for this console" - true, and impossible to act on.
    for i in items:
        _ext = str(i.get("ext") or "").lower()
        if _ext:
            ok(_ext.startswith("."), "%s's ext is an extension" % i.get("id"), repr(_ext))

    # ---- ONE PROJECT, TWO PROGRAMS, IN THE OFFER LIST -------------------------------------------
    # The third place that read a shared upstream as proof of the same program, and the one that
    # cost the most: the owner downloaded RArch's front end (BGEN00070) and its cores (BGEN00071)
    # left the catalogue entirely, so the half he still needed could not be offered at all.
    _hereA = P.already_here({"title_id": "BGEN00071", "repo": "gen04177/rarch-ps4",
                             "title": "RArch cores"}, "rarch-cores",
                            [{"id": "BGEN00070", "title_id": "BGEN00070",
                              "repo": "gen04177/rarch-ps4"}])
    ok(_hereA is False,
       "a second program from a project already in the folder is still offered",
       "already_here said %r" % _hereA)
    # ...AND THE MATCH THAT RULE EXISTS FOR STILL WORKS. An entry that knows no title id has
    # nothing else to be recognised by, and the owner's folder names things his own way.
    _hereB = P.already_here({"repo": "drakmor/ftpsrv", "title": "FTP server"}, "ftpsrv",
                            [{"id": "ftpsrv", "title_id": "", "repo": "drakmor/ftpsrv"}])
    ok(_hereB is True,
       "...while one program described twice is still recognised by its upstream alone",
       "already_here said %r" % _hereB)
    _hereC = P.already_here({"title_id": "PPSA99169", "repo": "x/y", "title": "RetroArch"},
                            "retroarch-ps5",
                            [{"id": "PPSA99169", "title_id": "PPSA99169", "repo": ""}])
    ok(_hereC is True,
       "...and by its title id whatever the folder is called",
       "already_here said %r" % _hereC)

    # ---- A FILE THAT IS THE RELEASE IS NOT OUT OF DATE -------------------------------------------
    # RArch's package says 1.22.2 inside and comes out of a release tagged rarch-v1.22.2-15, so
    # read as numbers [1,22,2] against [1,22,2,15] the project looked permanently newer than the
    # very file it had just handed over. The bytes settle it, and this is the one place that rule
    # lives on the PC side.
    _A = {"name": "IV0000-BGEN00070_00-RARCH00000000000.pkg", "size": 21823488, "digest": ""}
    ok(P.proves_release(_A, {"size": 21823488, "version": "1.22.2"}) is True,
       "a file the exact size of the release's asset IS that release")
    ok(P.proves_release(_A, {"size": 21823489, "version": "1.22.2"}) is False,
       "...and one byte out is not")
    _B = {"name": "x.elf", "size": 0, "digest": "sha256:" + ("c" * 64)}
    ok(P.proves_release(_B, {"size": 999, "sha256": "C" * 64}) is True,
       "...the published sha256 proves it too, whatever the case and the sha256: prefix")
    ok(P.proves_release(_B, {"size": 999, "sha256": "d" * 64}) is False,
       "...and a different sha256 proves nothing")
    ok(P.proves_release(None, {"size": 1}) is False and P.proves_release(_A, None) is False,
       "...and nothing at all proves nothing")
    # THE CHECKSUM OUTRANKS THE LENGTH, BOTH WAYS. A fake PKG is padded to whole 64 KiB blocks, so
    # consecutive releases are often the same size to the byte: M33 1.02, 1.03 and 1.04 are all
    # 112,001,024 bytes. Decided by size, a held 1.02 was "proven" to be 1.04 - the update was
    # hidden and the wrong version written into known-versions.json.
    _M = {"name": "M33-v1.04.pkg", "size": 112001024, "digest": "sha256:" + ("1c" * 32)}
    ok(P.proves_release(_M, {"size": 112001024, "sha256": "88" * 32}) is False,
       "a file of the same LENGTH but a different checksum is not that release")
    ok(P.proves_release(_M, {"size": 112001024, "sha256": "1c" * 32}) is True,
       "...the same checksum is")
    ok(P.proves_release({"name": "a.zip", "size": 5000}, {"size": 5000, "shape": "folder"}) is False,
       "...and a folder app's total is never compared with an archive's length")

    # ---- A RELEASE WHOSE FILE IS LINKED, NOT ATTACHED --------------------------------------------
    # PS5-ECAM (formerly PS5CEMU-HAR) stopped attaching its zip at 4.0.0: the release carries a
    # SHA256SUMS.txt and the notes link the zip on a branch, with its sha256 beside the link. Read
    # only from the attachments that was "no file that could replace this one" and the drawer
    # offered the project's page instead of the update the owner expected.
    _NOTES = ("## Download\n**[PS5-ECAM-v5.0.0.zip](https://github.com/premohq/PS5-ECAM/raw/releases/"
              "PS5-ECAM-v5.0.0.zip)** (81.5 MB)\nSHA-256: `" + "5e" * 32 + "`\n"
              "See [the guide](https://github.com/premohq/PS5-ECAM/blob/PS5-ECAM/docs/GUIDE.md#x) and "
              "[a fork](https://github.com/someone/PS5-ECAM/raw/releases/PS5-ECAM-v5.0.0.zip).")
    _lk = P.linked_assets(_NOTES, "premohq/PS5-ECAM")
    _lz = [x for x in _lk if x["name"] == "PS5-ECAM-v5.0.0.zip"]
    ok(len(_lz) == 1, "a file the release notes link to in the same project is read as a file",
       repr(_lk)[:200])
    ok(bool(_lz) and _lz[0]["digest"] == "sha256:" + "5e" * 32,
       "...with the sha256 printed beside the link", repr(_lz)[:200])
    ok(bool(_lz) and "github.com/premohq/PS5-ECAM/raw/releases/" in _lz[0]["url"],
       "...at the link's own address")
    ok(not [x for x in _lk if "someone/" in x["url"]],
       "...and a link into somebody else's project is never this project's build")
    _gd = [x for x in _lk if x["name"] == "GUIDE.md"]
    ok(bool(_gd) and "/raw/" in _gd[0]["url"] and "#" not in _gd[0]["url"],
       "...and a /blob/ viewer link is read as its /raw/ file, without the anchor")
    _item = {"kind": "homebrew", "platform": "PS5", "ext": ".zip", "asset": "PS5-ECAM"}
    _relL = {"tag": "v5.0.0", "assets": [{"name": "SHA256SUMS.txt", "size": 86}], "linked": _lk}
    ok((P.pick_asset(_relL, _item) or {}).get("name") == "PS5-ECAM-v5.0.0.zip",
       "a release with nothing usable attached offers the linked file")
    _relA = {"tag": "v5.0.0", "linked": _lk,
             "assets": [{"name": "PS5-ECAM-v5.0.0.zip", "size": 81474275, "url": "attached"}]}
    ok((P.pick_asset(_relA, _item) or {}).get("url") == "attached",
       "...and an ATTACHED file always wins over a linked one")

    # ---- A TAGS-ONLY ANSWER IS NOT KEPT LIKE A RELEASE -------------------------------------------
    # Crema went from tags to two real releases in two days, and a tags-only answer was being kept
    # for six hours and across restarts - so the panel went on saying "no file attached" long after
    # there was one. It gets the hour "nothing published" gets.
    _k = "test/tags-ttl"
    try:
        with P._rel_lock:
            P._rel_cache[_k] = {"tag": "v1", "tags_only": True, "assets": [],
                                "at": __import__("time").time() - P.ANSWER_TTL_S - 5}
        ok(P._cache_fresh(_k) is None,
           "a tags-only answer older than an hour is asked again",
           "it was still served")
        with P._rel_lock:
            P._rel_cache[_k] = {"tag": "v1", "assets": [],
                                "at": __import__("time").time() - P.ANSWER_TTL_S - 5}
        ok(P._cache_fresh(_k) is not None,
           "...while a real release of the same age is still the answer")
    finally:
        with P._rel_lock:
            P._rel_cache.pop(_k, None)
    _c5 = io.open(os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), encoding="utf-8").read()
    ok("r.tags_only ? (UP_TTL_S - 3600)" in _c5,
       "...and a console keeps one for an hour, not the six a release gets")
    ok("if(r&&r.ok&&!r.tags_only) PHB.gh[repo]=r;" in _ui,
       "...and the page never keeps one for the rest of its life")

    # ---- THE GRID SHOWS WHAT IS HERE; THE DRAWER OFFERS WHAT IS NOT -----------------------------
    _ui3 = _io2.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _fill = _ui3.split("function phbFill(", 1)[1].split("\nfunction ", 1)[0]
    # ON `offer`, NOT `have`. A second PC whose folder is missing something the first one has
    # gets a REAL entry with have:false - its tile belongs in the grid, saying the bytes are on
    # the other machine - while only the invented stubs must be hidden.
    ok("i.offer===true" in _fill.replace(" ", ""),
       "the tile grid leaves out the invented offer rows",
       "otherwise every offer is also drawn as a dead tile saying 'Not on this PC'")
    # A stub is also recognised by having no path, because an older companion on the LAN does not
    # send `offer` at all - and the console takes its data from whichever PC answers. What must
    # NOT happen is hiding a row that HAS a path: that is a real item this PC merely lacks, and
    # its tile exists to say the bytes are on another machine.
    ok("i.have===false&&!i.path" in _fill.replace(" ", ""),
       "...and recognises a stub from an older companion by its missing path")
    ok("i.have===false)return" not in _fill.replace(" ", ""),
       "...without hiding a real item this PC merely lacks",
       "that is the tile whose whole job is to say the file is on another machine")
    ok("function phbGetList(" in _ui3, "there is one list of what Get more offers")
    ok("phbGetsPaint()" in _ui3.split("function phbPaint(", 1)[-1][:4000],
       "...and its button is repainted with the panel, not only when built")
    ok('id="phbGetdrop"' in _ui3 and 'id="phbUpdrop"' in _ui3,
       "Get and Updates are both there")
    ok(_ui3.find('id="phbGetdrop"') < _ui3.find('id="phbUpdrop"'),
       "...with Get before Updates, as asked")
    # 3.99.5 (CONTRACT C5): every PHB request goes through apiAt(<base>, ...).
    ok(re.search(r'\bapi(?:At\(\s*\w+\s*,\s*|\()"/api/payloads/get"', _ui3) is not None,
       "the Download button calls the get route")
    ok('"/api/payloads/get"' in _srv, "...and the server answers it")
    _get = _srv.split("def _payloads_get(", 1)[1].split("\n    def ", 1)[0]
    ok("already" in _get and "force" in _get,
       "a second press on something already here asks before fetching it again")
    ok("extras" in _get, "...and the files an item does not work without come with it")

    # ---- ...AND THE FILTER ITSELF RUNS -----------------------------------------------------------
    # THE THREE CHECKS ABOVE READ THE LINE; THIS ONE EXECUTES IT. They are substring tests, and
    # every one of them stayed green through the whole of the defect the owner reported: Vita3K and
    # PSP5 were installed on his PS5 and neither had a tile, because the clause that hides the
    # invented offer rows never asked whether the console had the thing. Both literals were present
    # the entire time. So the predicate is lifted out of phbFill as text and driven, the way
    # phbActs and phbPress are a thousand lines above.
    def _cbody(src, after):
        """The body of the callback that opens right after `after`, by its own braces."""
        at = src.index(after) + len(after)
        d = 1
        for j in range(at, len(src)):
            if src[j] == "{":
                d += 1
            elif src[j] == "}":
                d -= 1
                if d == 0:
                    return src[at:j]
        return ""

    _predbody = _cbody(_fill, "PHB.items.filter(function(i){")
    ok(bool(_predbody.strip()), "the grid's filter is one callback that can be driven")
    # (label, the column being filled, the panel's console, the row, is it drawn)
    _FILL_CASES = (
        ("an invented offer row nobody holds", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "offer": True, "have": False, "path": ""},
         False),
        # THE OWNER'S TWO, EXACTLY AS BOTH LANES SEND THEM. `installed` is stamped on the row by
        # companion/server.py and by phbFromConsole, and it outranks every other fact here: the
        # file being in no folder does not make the program absent from the console the panel is
        # pointed at. This pair is the Vita3K/PSP5 report.
        ("...the same row, installed on the console", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "offer": True, "have": False, "path": "",
          "installed": True}, True),
        ("a stub from an older companion, which sends no offer flag", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "have": False, "path": ""}, False),
        ("...the same stub, installed on the console", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "have": False, "path": "",
          "installed": True}, True),
        # NOT A STUB: a real entry this PC is simply missing. Its tile is the one whose whole job
        # is to say the bytes are on the other machine, so hiding it is the opposite defect.
        ("a real item another PC holds", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "have": False,
          "path": "Homebrews/PS5/Thing/thing.pkg"}, True),
        ("a helper ELF, which belongs to its parent's tile", "payload", "PS5",
         {"kind": "payload", "platform": "PS5", "helper_for": "PPSA97358"}, False),
        ("the other console's row", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS4"}, False),
        ("the other column's row", "homebrew", "PS5",
         {"kind": "payload", "platform": "PS5"}, False),
        ("something that is simply here", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "have": True,
          "path": "Homebrews/PS5/Thing/thing.pkg"}, True),
        # THE RARCH CORES CASE. Downloaded onto the PS4 and verified, never installed, and an
        # offer on every PC that never downloaded them - so they had no tile and no way to be
        # installed from where they already were.
        ("an offered package the console holds, though no folder does", "homebrew", "PS4",
         {"kind": "homebrew", "platform": "PS4", "offer": True, "have": False, "path": "",
          "here": True}, True),
        # ...AND A PAYLOAD TOO, FROM 3.99.5 (CONTRACT A8): one the console fetched for itself gets
        # its tile and its Run, like the package above.
        ("...and so is an offered payload the console holds", "payload", "PS5",
         {"kind": "payload", "platform": "PS5", "offer": True, "have": False, "path": "",
          "here": True}, True),
    )
    _jsF = ("""var PHB={platform:"PS5"};
function pred(kind){ return function(i){""" + _predbody + """}; }
var C=""" + _json4.dumps([[c[0], c[1], c[2], c[3]] for c in _FILL_CASES]) + """;
var out=C.map(function(c){ PHB.platform=c[2];
  return pred(c[1])(c[3])!==false; });
console.log(JSON.stringify(out));
""")
    _fF = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fF.write(_jsF)
    _fF.close()
    try:
        _rF = _sub4.run(["node", _fF.name], capture_output=True, text=True, timeout=90)
    except Exception as _eF:
        _rF = None
        ok(False, "the grid's filter can be run", "node: %s" % _eF)
    if _rF is not None:
        ok(_rF.returncode == 0, "the grid's filter runs clean", (_rF.stderr or "")[:400])
        if _rF.returncode == 0:
            for _c, _g in zip(_FILL_CASES, _json4.loads(_rF.stdout)):
                ok(_g == _c[4],
                   "%s %s a tile" % (_c[0], "gets" if _c[4] else "gets no"),
                   "it %s one" % ("got" if _g else "did not get"))
    try:
        os.unlink(_fF.name)
    except Exception:
        pass

    # ---- ONE PROJECT, TWO PROGRAMS, IN THE DRAWER ---------------------------------------------
    # The page collapses rows that describe the same program, because the console takes its data
    # from whichever PC answers first and an older companion sends both an offer and a real entry
    # for one thing. It recognised a program by its title id OR its upstream - and the first
    # project here to publish TWO programs in one release (RArch: BGEN00070 the front end,
    # BGEN00071 its cores) was therefore folded into one row, with the other silently gone.
    # The loop is a named function now precisely so this can RUN it rather than read it.
    _dedupe_src = _jsfn(_ui3, "phbDedupePrograms")
    ok(bool(_dedupe_src), "the drawer's program matching is a function that can be driven")
    _DEDUPE_CASES = (
        ("two programs from one project, both with their own id",
         [{"id": "rarch-retroarch", "title_id": "BGEN00070", "repo": "gen04177/rarch-ps4"},
          {"id": "rarch-cores", "title_id": "BGEN00071", "repo": "gen04177/rarch-ps4"}],
         ["rarch-retroarch", "rarch-cores"]),
        ("one program described twice, the offer knowing only its project",
         [{"id": "nanodns", "repo": "drakmor/nanoDNS", "have": False},
          {"id": "nanodns", "title_id": "", "repo": "drakmor/nanoDNS",
           "path": "Payloads/PS5/nanodns/nanodns.elf"}],
         ["nanodns"]),
        ("one program described twice, both knowing the same id",
         [{"id": "crema", "title_id": "CREM00001", "repo": "iHaiDeeZ/Crema", "have": False},
          {"id": "CREM00001", "title_id": "CREM00001", "repo": "iHaiDeeZ/Crema",
           "path": "Homebrews/PS4/Crema/c.pkg"}],
         ["CREM00001"]),
        ("two unrelated programs",
         [{"id": "a", "title_id": "AAAA00001", "repo": "x/a"},
          {"id": "b", "title_id": "BBBB00002", "repo": "y/b"}],
         ["a", "b"]),
    )
    _jsD = (_dedupe_src + "\n"
            + "var C=" + _json4.dumps([[c[0], c[1]] for c in _DEDUPE_CASES]) + ";\n"
            + "var out=C.map(function(c){ return phbDedupePrograms(c[1])"
              ".map(function(r){return r.id;}); });\n"
            + "console.log(JSON.stringify(out));\n")
    _fD = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fD.write(_jsD)
    _fD.close()
    try:
        _rD = _sub4.run(["node", _fD.name], capture_output=True, text=True, timeout=90)
    except Exception as _eD:
        _rD = None
        ok(False, "the drawer's program matching can be run", "node: %s" % _eD)
    if _rD is not None:
        ok(_rD.returncode == 0, "the drawer's program matching runs clean",
           (_rD.stderr or "")[:400])
        if _rD.returncode == 0:
            for _c, _g in zip(_DEDUPE_CASES, _json4.loads(_rD.stdout)):
                ok(sorted(_g) == sorted(_c[2]),
                   "%s -> %d row(s)" % (_c[0], len(_c[2])),
                   "got %s, wanted %s" % (_g, list(_c[2])))
    try:
        os.unlink(_fD.name)
    except Exception:
        pass
    # ...and the drawer still calls it, rather than keeping a copy of the loop.
    ok("phbDedupePrograms(" in _jsfn(_ui3, "phbGetList"),
       "...and Get more uses that one function")

    # ---- THE PAYLOADS & HOMEBREWS BUTTON SITS UNDER THE QUEUE ------------------------------------
    # The owner: centred under the install queue, which is not centred on anything - it sits
    # between two equal spacers on row 1 and moves with the console picker, the status text and the
    # logo. phbShiftFor() is the pure half of the alignment, RUN here: rectangles in, shift out.
    _shift_src = _jsfn(_ui3, "phbShiftFor")
    ok(bool(_shift_src), "the button's alignment is one pure function that can be driven")
    def _rect(l, r, t=100, b=136):
        return {"left": l, "right": r, "top": t, "bottom": b, "width": r - l, "height": b - t}
    _SHIFT_CASES = (
        ("already under the queue", _rect(800, 1000, 30, 70), _rect(790, 1010), _rect(44, 1876),
         [], 0, 0),
        ("the queue 30px left of the button", _rect(770, 970, 30, 70), _rect(790, 1010),
         _rect(44, 1876), [], 0, -30),
        ("the shift already applied is taken back out first", _rect(770, 970, 30, 70),
         _rect(760, 980), _rect(44, 1876), [], -30, -30),
        ("the summary is in the way: stay at the designed place", _rect(1200, 1400, 30, 70),
         _rect(790, 1010), _rect(44, 1876), [_rect(1150, 1876, 109, 127)], 0, 0),
        ("a sibling on another line is not in the way", _rect(1200, 1400, 30, 70),
         _rect(790, 1010), _rect(44, 1876), [_rect(1150, 1876, 200, 220)], 0, 400),
        ("nothing laid out yet: write nothing", _rect(0, 0, 0, 0), _rect(790, 1010),
         _rect(44, 1876), [], 0, None),
    )
    _jsS = (_shift_src + "\n"
            + "var C=" + _json4.dumps([[c[1], c[2], c[3], c[4], c[5]] for c in _SHIFT_CASES]) + ";\n"
            + "console.log(JSON.stringify(C.map(function(c){"
              " return phbShiftFor(c[0],c[1],c[2],c[3],c[4]); })));\n")
    _fS = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fS.write(_jsS)
    _fS.close()
    try:
        _rS = _sub4.run(["node", _fS.name], capture_output=True, text=True, timeout=90)
    except Exception as _eS:
        _rS = None
        ok(False, "the alignment maths can be run", "node: %s" % _eS)
    if _rS is not None:
        ok(_rS.returncode == 0, "the alignment maths runs clean", (_rS.stderr or "")[:300])
        if _rS.returncode == 0:
            for _c, _g in zip(_SHIFT_CASES, _json4.loads(_rS.stdout)):
                ok(_g == _c[6], "%s -> %r" % (_c[0], _c[6]), "got %r" % (_g,))
    try:
        os.unlink(_fS.name)
    except Exception:
        pass
    ok("phbAlignSoon" in _ui3.split("function setConn(", 1)[1][:600],
       "...and it follows the status pill, which moves the queue")
    ok("setInterval(phbAlign" not in _ui3 and "setInterval(phbAlignSoon" not in _ui3,
       "...and it is never put on a timer")

    # ---- INSTALLED WITH: RArch AND ITS CORES ------------------------------------------------------
    # The owner: "the RetroArch cores are not being installed with RetroArch". Measured on his PS4:
    # the front end installed five times, the 511 MB cores package downloaded onto the console and
    # never installed, and no lane anywhere tied the two together. `with` does, and each lane that
    # acts on it is RUN here rather than grepped.
    _PI = [
        {"id": "BGEN00070", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00070",
         "with": ["BGEN00071", "bgen00071"]},
        {"id": "rarch-cores", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00071",
         "offer": True},
        {"id": "BGEN00071", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00071",
         "path": "Homebrews/PS4/RArch cores/x.pkg"},
        {"id": "other-console", "kind": "homebrew", "platform": "PS5", "title_id": "BGEN00071"},
        {"id": "a-payload", "kind": "payload", "platform": "PS4", "title_id": "BGEN00071"},
    ]
    _PCASES = (
        ("a real row beats an offer for the same title", _PI, 0, ["BGEN00071"]),
        ("...an offer is found by its title id when it is all there is",
         [_PI[0], _PI[1], _PI[3]], 0, ["rarch-cores"]),
        ("...never the other console's row, never a payload", [_PI[0], _PI[3], _PI[4]], 0, []),
        ("...and an entry with no `with` has no partners", _PI, 1, []),
        ("...and an entry is never its own partner",
         [{"id": "x", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00071",
           "with": ["BGEN00071"]}] + _PI[1:3], 0, []),
    )
    for _lbl, _items, _ix, _want in _PCASES:
        _got = [x.get("id") for x in P.partners(_items, _items[_ix])]
        ok(_got == _want, "partners: " + _lbl, "got %r" % (_got,))
    _shipped = {x.get("id"): x for x in (_json4.load(io.open(
        os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8"))
        .get("items") or [])}
    ok((_shipped.get("BGEN00070") or {}).get("with") == ["BGEN00071"],
       "the shipped catalogue carries RArch's `with`, so a console with no PC knows it too",
       repr((_shipped.get("BGEN00070") or {}).get("with")))
    ok([x.get("id") for x in P.partners(list(_shipped.values()), _shipped.get("BGEN00070") or {})]
       in (["rarch-cores"], ["BGEN00071"]),
       "...and in it RArch's partner is its cores")
    _crd = _json4.load(io.open(os.path.join(ROOT, "assets", "payloads", "curated.json"),
                               encoding="utf-8"))
    ok(any(str(l).startswith("  with ") for l in _crd.get("_README") or []),
       "...and the catalogue's own README says what `with` means")

    # THE PAGE'S COPY OF THE SAME RULE, run against the same cases.
    _pof = _jsfn(_ui3, "phbPartnersOf")
    ok(bool(_pof), "the page has its own partners rule")
    _jsP = (_pof + "\n" + "var C=" + _json4.dumps([[c[1], c[2]] for c in _PCASES]) + ";\n"
            + "console.log(JSON.stringify(C.map(function(c){"
              " return phbPartnersOf(c[0], c[0][c[1]]).map(function(x){ return x.id; }); })));\n")
    _fP = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fP.write(_jsP)
    _fP.close()
    try:
        _rP = _sub4.run(["node", _fP.name], capture_output=True, text=True, timeout=90)
    except Exception as _eP:
        _rP = None
        ok(False, "the page's partners rule can be run", "node: %s" % _eP)
    if _rP is not None:
        ok(_rP.returncode == 0, "the page's partners rule runs clean", (_rP.stderr or "")[:300])
        if _rP.returncode == 0:
            for _c, _g in zip(_PCASES, _json4.loads(_rP.stdout)):
                ok(_g == _c[3], "page partners: " + _c[0], "got %r" % (_g,))
    try:
        os.unlink(_fP.name)
    except Exception:
        pass

    # THE COMPANION'S INSTALL LANE, driven: a fake console, the real method.
    class _PB(object):
        def __init__(self, apps, sizes=None):
            self.c = {"id": "ps4-test"}
            self._apps = apps
            self._sizes = sizes or {}
            self.writes = []

        def console_apps(self, force=False):
            if isinstance(self._apps, Exception):
                raise self._apps
            return self._apps

        def fs_list(self, parent, timeout=15):
            return [{"name": n.rsplit("/", 1)[1], "size": z, "dir": False}
                    for n, z in self._sizes.items() if n.rsplit("/", 1)[0] == parent]

        def fs_write(self, path, data, timeout=900, size=None):
            self.writes.append((path, data))
            return True

    _cat_items = [dict(_PI[0], **{"title": "RArch"}),
                  dict(_PI[1], **{"title": "RArch cores", "repo": "gen04177/rarch-ps4"})]
    _orig = (_S.payload_engine.live_catalog, _S.payload_engine.local_path)
    _h = _S.Handler.__new__(_S.Handler)
    _h.server = type("_Srv", (), {"cfg": {}})()
    _calls = []

    def _fake_act(what, body):
        _calls.append((what, dict(body)))
        return ({"ok": True, "ids": ["j1"]}, 200)

    _h._payloads_act = _fake_act
    try:
        _S.payload_engine.live_catalog = lambda cfg, web: ({"items": _cat_items}, "sig")
        _S.payload_engine.local_path = lambda cfg, it: None

        _said = _h._pl_partners(_PB([]), _cat_items[0], {"console": "ps4-test", "dry_run": 1,
                                                          "force": 1, "mode": "queued"})
        ok(len(_calls) == 1 and _calls[0][0] == "install"
           and _calls[0][1].get("id") == "rarch-cores",
           "installing RArch presses Install on its cores, by the cores' own row", repr(_calls))
        _sb = _calls[0][1] if _calls else {}
        ok(_sb.get("_partner") == 1 and _sb.get("async") == 1,
           "...marked as a partner (so it starts none of its own) and allowed to download first")
        ok(_sb.get("dry_run") == 1 and _sb.get("mode") == "queued",
           "...carrying dry_run and the queue mode across - this route builds its own body")
        ok("force" not in _sb,
           "...and NOT force: Send again on a 21 MB front end must not re-send 511 MB of cores")
        ok(_said and "RArch cores" in _said[0], "...and the answer says so", repr(_said))

        del _calls[:]
        _h._pl_partners(_PB([]), _cat_items[0], {"_partner": 1})
        ok(not _calls, "a partner being installed starts no partners of its own")

        del _calls[:]
        _h._pl_partners(_PB([{"title_id": "BGEN00071", "install_status": 0}]), _cat_items[0], {})
        ok(not _calls, "cores the console lists as installed are left alone")

        del _calls[:]
        _h._pl_partners(_PB(None), _cat_items[0], {})
        _h._pl_partners(_PB(RuntimeError("down")), _cat_items[0], {})
        ok(not _calls, "...and a console that cannot say what it has gets nothing it may hold")

        # A REFUSAL WHOSE ONLY WORDS ARE A CODE IS NOT PRINTED AS WORDS (3.99.5): "busy." was the
        # whole reason the answer gave; the PC's own sentence says it instead, and a real one stays.
        _h._payloads_act = lambda what, body: ({"ok": False, "error": "busy"}, 409)
        _said = _h._pl_partners(_PB([]), _cat_items[0], {})
        ok(_said == ["RArch cores could not be installed with it: the console did not take it."],
           "a partner refused with only a code says this PC's sentence, never the code", repr(_said))
        _h._payloads_act = lambda what, body: ({"ok": False, "error": "no_space",
                                                "message": "No drive on the PS4 has room for it"}, 409)
        _said = _h._pl_partners(_PB([]), _cat_items[0], {})
        ok(_said == ["RArch cores could not be installed with it: No drive on the PS4 has room for "
                     "it."], "...and one refused with a sentence says that sentence", repr(_said))
        _h._payloads_act = _fake_act

        # INSTALLED BUT PROVABLY DIFFERENT: a different length, and only that, sends them again.
        _tmpf = _tmp4.NamedTemporaryFile("wb", suffix=".pkg", delete=False)
        _tmpf.write(b"x" * 1000)
        _tmpf.close()
        _S.payload_engine.local_path = lambda cfg, it: _tmpf.name
        _inst = [{"title_id": "BGEN00071", "install_status": 0}]
        del _calls[:]
        _h._pl_partners(_PB(_inst, {"/user/app/BGEN00071/app.pkg": 1000}), _cat_items[0], {})
        ok(not _calls, "installed cores of the same length are not sent again")
        _h._pl_partners(_PB(_inst, {"/user/app/BGEN00071/app.pkg": 2000}), _cat_items[0], {})
        ok(len(_calls) == 1, "...and installed cores of a different length are", repr(_calls))
        os.unlink(_tmpf.name)
    finally:
        _S.payload_engine.live_catalog, _S.payload_engine.local_path = _orig

    # THE DOWNLOAD AND UPDATE LANES QUEUE THE PARTNER'S OWN DOWNLOAD.
    _orig2 = (_S.payload_engine.live_catalog, _S.payload_engine.local_path, _S.queue_fetch,
              _S.payload_engine.upstream_lanes)
    _q = []
    try:
        _S.payload_engine.live_catalog = lambda cfg, web: ({"items": _cat_items}, "sig")
        _S.payload_engine.local_path = lambda cfg, it: None
        _S.queue_fetch = lambda srv, it, mode="get", body=None, then=None: (
            _q.append((it.get("id"), mode)) or {"ok": True, "job_id": "f1"})
        _m = _h._pl_partner_fetches(_cat_items[0], "get", {"console": "ps4-test"})
        ok(_q == [("rarch-cores", "get")], "downloading RArch queues its cores as their own row",
           repr(_q))
        ok("RArch cores" in _m, "...and says so", _m)
        del _q[:]
        _cat_items[1]["have"] = True
        _S.payload_engine.local_path = lambda cfg, it: "C:/x.pkg"
        _h._pl_partner_fetches(_cat_items[0], "get", {})
        ok(not _q, "...but not when they are already in the folder")
        _S.payload_engine.upstream_lanes = lambda it, **kw: (
            {"tag": "rarch-v1.22.2-15", "assets": [
                {"name": "IV0000-BGEN00071_00-RARCHCOREINST000.pkg", "size": 535625728,
                 "digest": "sha256:" + "ab" * 32}]}, [])
        _cat_items[1].update({"sha256": "ab" * 32, "size": 535625728, "asset": "BGEN00071",
                              "ext": ".pkg", "shape": "pkg"})
        _h._pl_partner_fetches(_cat_items[0], "update", {})
        ok(not _q, "updating RArch leaves cores that ARE the newest release alone")
        _cat_items[1]["sha256"] = "cd" * 32
        _h._pl_partner_fetches(_cat_items[0], "update", {})
        ok(_q == [("rarch-cores", "update")], "...and updates cores that are not", repr(_q))
    finally:
        (_S.payload_engine.live_catalog, _S.payload_engine.local_path, _S.queue_fetch,
         _S.payload_engine.upstream_lanes) = _orig2
        for _k in ("have", "sha256", "size", "asset", "ext", "shape"):
            _cat_items[1].pop(_k, None)

    # WHERE THE LANES CALL IT, and the one install that used to jump the queue.
    _srvW = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    _actW = _srvW.split("def _payloads_act(", 1)[1].split(chr(10) + "    def ", 1)[0]
    ok(_actW.count("self._pl_partners(b, it, body)") >= 3,
       "both install arms - this PC's file and the console's own copy - install the partners")
    ok("b.install_local_on_console(" not in _actW,
       "...and the console's own copy goes through the queue, not around it",
       "a PS4 has one install slot; a direct call is refused while the front end installs")
    ok("_pl_partner_fetches(it, \"get\", body)" in _srvW
       and "_pl_partner_fetches(it, \"update\", body)" in _srvW,
       "the Download and Update lanes queue the partner's download")

    # THE RELEASE IS WRITTEN DOWN ON THE CONSOLE - at the end, never before.
    _nb = _PB([])
    ok(P.taken_note_path("BGEN00071") == "/data/pkg-mutant-shop/taken/.bgen00071.ver",
       "the console's release note for a title is where both ELFs read it")
    ok(P.taken_note_path("../etc") == "" and P.taken_note_path("") == "",
       "...and nothing that is not a title id names a path")
    ok(P.note_taken_on_console(_nb, {"title_id": "BGEN00071"}, "rarch-v1.22.2-15")
       and _nb.writes == [("/data/pkg-mutant-shop/taken/.bgen00071.ver", b"rarch-v1.22.2-15")],
       "...and the tag is written there, and nothing else", repr(_nb.writes))
    ok(not P.note_taken_on_console(_PB([]), {"title_id": "BGEN00071"}, "a" + chr(10) + "b"),
       "...and a tag that is not one line is refused")
    # (The whole method, not its first 1500 characters: 3.99.5 refreshes every window there first.)
    ok('"taken_tag": str(body.get("taken_tag") or "")[:120]' in _srvW
       and "note_taken_on_console(" in _srvW.split("def _finished_installing(", 1)[1]
       .split(chr(10) + "    def ", 1)[0],
       "...and it is written when the queue says the install has FINISHED")
    _p4W = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"),
                   encoding="utf-8").read()
    _hbW = _p4W.split("static int hb_list_json(", 1)[1][:1800]
    ok('\\"v\\":\\"%s\\"' in _hbW and "dl_taken_version(HB_ROOTS[r]" in _hbW,
       "the PS4's kept list carries each package's release, as the PS5's always has")
    ok("dl_take_note(TAKEN_DIR, g_job.tid, g_job.taken)" in _p4W
       and 'ilog("install: refused %s - %s", local, err)' in _p4W,
       "...and it records what it installed from its own copy, and logs what it refused")

    # THE CONSOLE'S OWN COPY ON THE PAGE: found by its path, and its release read from it.
    _fc = (_jsfn(_ui3, "phbFromConsole") + "\n"
           + "\n".join(_jsfn(_ui3, _f) for _f in ("phbAppFolder", "phbMajorMinor", "phbNewer", "phbVerSame")))
    _kf = _jsfn(_ui3, "phbKeptFor")
    _st = _jsfn(_ui3, "phbStem")
    _CP = "/data/pkg-mutant-shop/homebrews/IV0000-BGEN00071_00-RARCHCOREINST000.pkg"
    _jsK = ("function t(k){return k;}\n" + _st + "\n" + _kf + "\n" + _fc + "\n"
            + "var kept={}, cver={};\n"
            + "kept[535625728]=" + _json4.dumps(_CP) + ";\n"
            + "cver['p'+" + _json4.dumps(_CP) + "]='rarch-v1.22.2-15';\n"
            + "var o=phbFromConsole({kind:'homebrew',shape:'pkg',size:0,title_id:'BGEN00071',"
              "offer:true},{},kept,{},['BGEN00070'],cver);\n"
            + "console.log(JSON.stringify(o));\n")
    _fK = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fK.write(_jsK)
    _fK.close()
    try:
        _rK = _sub4.run(["node", _fK.name], capture_output=True, text=True, timeout=90)
    except Exception as _eK:
        _rK = None
        ok(False, "the console-copy reading can be run", "node: %s" % _eK)
    if _rK is not None:
        ok(_rK.returncode == 0, "the console-copy reading runs clean", (_rK.stderr or "")[:300])
        if _rK.returncode == 0:
            _oK = _json4.loads(_rK.stdout)
            ok(_oK.get("here") is True and _oK.get("kept_path") == _CP,
               "the cores the console holds are found by title id, with no size to go on")
            ok(_oK.get("kept_size") == 535625728 and _oK.get("kept_v") == "rarch-v1.22.2-15",
               "...with the copy's length and the release the console wrote down", repr(_oK))
            ok(_oK.get("console_version") == "rarch-v1.22.2-15",
               "...so the Updates drawer compares the console's release, not '?'")
    try:
        os.unlink(_fK.name)
    except Exception:
        pass
    _ld = _jsfn(_ui3, "phbLoad")
    ok('cver["p"+e.p]=e.v' in _ld, "...and the page builds that key from the console's reply")
    _cg = _jsfn(_ui3, "phbConsoleGet")
    ok("phbInstallLocal(it, it.kept_path, nested" in _cg
       and _cg.index("phbInstallLocal(it, it.kept_path") < _cg.index("/api/engine/fetch"),
       "the console installs its own copy of this very release BEFORE it would download it")
    _il = _jsfn(_ui3, "phbInstallLocal")
    ok("phbConsoleWith(" in _il and "if(!nested)" in _il,
       "...and a console-only install starts its partners, unless it IS one")
    _cw = _jsfn(_ui3, "phbConsoleWith")
    ok("phbInstallIdle(" in _cw and _cw.index("phbInstallIdle(") < _cw.index("phbConsoleGet("),
       "...one at a time, only once the console's single install slot is free")

    # ---------------------------------------------------------------- the console's own lane
    #
    # WITH NO PC, THE CONSOLE FETCHES. Three things said "a PC running this app has to fetch it"
    # because neither ELF had ever called its TLS library. Both now do, so the panel asks the
    # console - and the choosing stays in ONE place, which is what these checks hold.
    _uiL = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _ps5L = io.open(os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), encoding="utf-8").read()

    for _fn in ("phbUpstream", "phbPickAsset", "phbJobWatch", "phbConsoleGet",
                "phbConsoleCheck", "phbVerSame"):
        ok(("function %s(" % _fn) in _uiL, "the page has %s" % _fn)

    ok('"/api/payloads/upstream"' in _ps5L,
       "the console answers what a project has released")
    ok("GH_BUF_BYTES" in _ps5L and "per_page=3" in _ps5L,
       "...from the list endpoint, not /releases/latest",
       "/releases/latest hides pre-releases, which is what started this")
    ok("upstream_worker" in _ps5L and "pthread_create" in _ps5L,
       "...on a worker thread, because that server answers inline on one accept loop")
    ok("https_download" in _ps5L and 'strncmp(url, "https://", 8)' in _ps5L,
       "the console's existing download lane took on TLS rather than growing a second one")
    ok("host_unreachable_here" in _ps5L,
       "the two hosts this console's TLS cannot reach are named, not discovered as a hex code")
    ok("sha256_file" in _ps5L and "does not match what the project published" in _ps5L,
       "a download is checked against the digest the release stated, before it is put in place")
    ok("signal(SIGPIPE, SIG_IGN)" in _ps5L,
       "a client that hangs up mid-transfer cannot kill the PS5 shop",
       "the PS4 has had this for some time; this build had nothing")

    # THE GATE THAT WOULD HAVE CAUGHT THE FIRST DRAFT. Both matchers, same inputs, same answers.
    _fx = os.path.join(ROOT, "tools", "fixtures", "releases.json")
    ok(os.path.exists(_fx), "the real release documents are checked in to compare against")
    if os.path.exists(_fx):
        _rels = _json4.loads(io.open(_fx, encoding="utf-8").read())
        _pick_src = _jsfn(_uiL, "phbPickAsset")
        ok(bool(_pick_src), "the page's asset choice is one named function")

        # Every catalogue item that names a project, against that project's real release.
        _work = []
        for _it in items:
            _repo = _it.get("repo")
            if not _repo or _repo not in _rels:
                continue
            _work.append({
                "id": _it.get("id"), "platform": _it.get("platform"),
                "kind": _it.get("kind"), "asset": _it.get("asset"), "ext": _it.get("ext"),
                "repo": _repo,
            })
        ok(len(_work) >= 15,
           "there are enough real items to compare (%d)" % len(_work))

        # ...as the page answers it, in node.
        _jsL = ("var REL=" + _json4.dumps(_rels) + ";\n"
                + "var IT=" + _json4.dumps(_work) + ";\n"
                + _pick_src + "\n"
                + "console.log(JSON.stringify(IT.map(function(it){\n"
                  "  var a=phbPickAsset(REL[it.repo],it);\n"
                  "  return a?a.name:null; })));\n")
        _fL = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
        _fL.write(_jsL)
        _fL.close()
        _rL = _sub4.run(["node", _fL.name], capture_output=True, text=True, timeout=120)
        ok(_rL.returncode == 0, "the page's asset choice runs clean",
           (_rL.stderr or "")[:300])

        if _rL.returncode == 0:
            _js_ans = _json4.loads(_rL.stdout)
            # ...and as the companion answers it, in process.
            _agree, _differ = 0, []
            for _w, _got in zip(_work, _js_ans):
                _rel = _rels[_w["repo"]]
                # github_latest() shapes assets as name/size/url/api_url; the fixture carries the
                # first three, which is all pick_asset reads.
                _pyA = P.pick_asset(_rel, _w)
                _want = (_pyA or {}).get("name")
                if _want == _got:
                    _agree += 1
                else:
                    _differ.append("%s/%s: page %r, companion %r"
                                   % (_w["platform"], _w["id"], _got, _want))
            ok(not _differ,
               "the page and the companion choose the same file for all %d items" % len(_work),
               "; ".join(_differ[:4]))

            # AND THE CHECK CAN FAIL. Drop the platform rule the way the first draft did and the
            # comparison above must go red - otherwise it is proving nothing.
            _broken = _pick_src.replace(
                "var named=cands.filter(function(a){", "var named=[].filter(function(a){", 1)
            ok(_broken != _pick_src, "the platform rule is where the check thinks it is")
            _jsB = ("var REL=" + _json4.dumps(_rels) + ";\n"
                    + "var IT=" + _json4.dumps(_work) + ";\n"
                    + _broken.replace("phbPickAsset", "phbPickBroken") + "\n"
                    + "console.log(JSON.stringify(IT.map(function(it){\n"
                      "  var a=phbPickBroken(REL[it.repo],it);\n"
                      "  return a?a.name:null; })));\n")
            _fB = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
            _fB.write(_jsB)
            _fB.close()
            _rB = _sub4.run(["node", _fB.name], capture_output=True, text=True, timeout=120)
            if _rB.returncode == 0:
                _bad = _json4.loads(_rB.stdout)
                _moved = [i for i in range(len(_work)) if _bad[i] != _js_ans[i]]
                ok(bool(_moved),
                   "...and without the platform rule it answers differently, so the check bites",
                   "removing it changed nothing, which means nothing is being tested")

    # WHAT FILE IS THIS? Three implementations - pm_stem on the PS5, p4_stem on the PS4 and
    # phbStem in the page - and they must agree, because every comparison in this panel is made
    # across them: the console reports the name it carries a payload under, the page holds the
    # name the owner sees, and the download lane decides what a new file replaces.
    #
    # They did not agree. Both consoles' walk back over a version suffix stopped on the 'v' and
    # broke, so the branch written to skip it was unreachable and nothing was ever stripped, while
    # the page's regex removed it. Measured on the PS5: after downloading
    # webkit-autoloader-installer_v0.6.1.elf, the _v0.5.0 copy was still sitting beside it.
    _STEMS = [
        "webkit-autoloader-installer_v0.6.1.elf",
        "webkit-autoloader-installer_v0.5.0.elf",
        "webkit-autoloader-installer.elf",
        "pldmgr_v0.5.2.elf",
        "pldmgr.elf",
        "ftpsrv-ps4.elf",
        "ftpsrv-ps5.elf",
        "ftpsrv.elf",
        "nanodns-ps4.elf",
        "nanodns.elf",
        "shadowmountplus.elf",
        "OnionHEN.elf",
        "PKG-MUTANT-SHOP.elf",
        "PKG-MUTANT-SHOP-PS4.elf",
        "pms-installer.elf",
        "kstuff.elf",
        "payload2.elf",
        "ftpsrv-1.16-ng-stable.elf",
    ]
    _stem_js = _jsfn(_uiL, "phbStem")
    ok(bool(_stem_js), "the page's stem rule is one named function")
    _jsS = (_stem_js + "\n"
            + "var N=" + _json4.dumps(_STEMS) + ";\n"
            + "console.log(JSON.stringify(N.map(phbStem)));\n")
    _fS = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fS.write(_jsS)
    _fS.close()
    _rS = _sub4.run(["node", _fS.name], capture_output=True, text=True, timeout=90)
    ok(_rS.returncode == 0, "the page's stem rule runs clean", (_rS.stderr or "")[:300])

    # ...and the two C ones, compiled from the files that ship them.
    def _cstem(src_text, fname, names):
        """Compile one console's stem function and run it over `names`."""
        i = src_text.index("static void %s(const char *name, char *out, size_t outsz) {" % fname)
        d, started = 0, False
        body = ""
        for j in range(i, len(src_text)):
            if src_text[j] == "{":
                d += 1
                started = True
            elif src_text[j] == "}":
                d -= 1
                if started and d == 0:
                    body = src_text[i:j + 1]
                    break
        if not body:
            return None
        prog = ('#include <stdio.h>\n#include <string.h>\n\n' + body + '\n'
                'int main(void){\n'
                '  const char *N[] = {' + ",".join('"%s"' % n for n in names) + '};\n'
                '  char o[256];\n'
                '  for (unsigned i=0;i<sizeof(N)/sizeof(N[0]);i++){ %s(N[i],o,sizeof(o));'
                ' printf("%%s\\n", o); }\n'
                '  return 0;\n}\n' % fname)
        cf = _tmp4.NamedTemporaryFile("w", suffix=".c", delete=False, encoding="utf-8")
        cf.write(prog)
        cf.close()
        exe = cf.name[:-2] + ".bin"
        cc = _sub4.run(["gcc", "-O1", "-o", exe, cf.name], capture_output=True, text=True,
                       timeout=120)
        if cc.returncode != 0:
            return ("COMPILE", cc.stderr[:300])
        rr = _sub4.run([exe], capture_output=True, text=True, timeout=60)
        if rr.returncode != 0:
            return ("RUN", rr.stderr[:300])
        return rr.stdout.strip().split("\n")

    _ps4src = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"),
                      encoding="utf-8").read()
    # gcc is not a build dependency of this project - the consoles are cross-compiled - so a
    # machine without one skips the two C halves rather than failing. node is already required.
    try:
        _have_cc = _sub4.run(["gcc", "--version"], capture_output=True,
                             text=True, timeout=30).returncode == 0
    except Exception:
        _have_cc = False
    # A PS4 PAYLOAD MAY BE A .bin (4.0.0, CONTRACT E5): the PC, the page and the PS4 strip it as they strip .elf.
    # The PS5's rule is not asked - its loader takes ELF files only, and nothing there is a .bin.
    _BINS = ["onefamily.bin", "ps4debug-ng.bin", "ps4debug-ng_v1.3.4_release_2026-11-05.bin",
             "ps4mount-ps4.bin", "ONEFAMILY.BIN", "x.bin.elf", "onefamily.elf"]
    _fB2 = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fB2.write(_stem_js + "\nconsole.log(JSON.stringify(" + _json4.dumps(_BINS) + ".map(phbStem)));\n")
    _fB2.close()
    _rB2 = _sub4.run(["node", _fB2.name], capture_output=True, text=True, timeout=90)
    _bjs = _json4.loads(_rB2.stdout) if _rB2.returncode == 0 else None
    _bpy = [P.proc_stem(x) for x in _BINS]
    _b4 = _cstem(_ps4src, "p4_stem", _BINS) if _have_cc else _bpy
    ok(_bpy == _bjs == _b4
       and _bpy[:2] == ["onefamily", "ps4debug-ng"] and _bpy[3] == "ps4mount" and _bpy[4] == "onefamily"
       and all(P.proc_stem(P.proc_stem(x) + ".elf") == P.proc_stem(x) for x in _BINS),
       "E5: a .bin's stem is its .elf's on the PC, the page and the PS4, and a stem is its own stem",
       "PC %r, page %r, PS4 %r" % (_bpy, _bjs, _b4))
    ok(P.item_stem({"file": _BINS[2], "file_as": "ps4debug-ng.bin"}) == "ps4debug-ng"
       and P.item_stem({"asset": "ps4debug-ng", "file_as": "ps4debug-ng.bin"}) == "ps4debug-ng"
       and P.run_stem({"file": _BINS[2], "file_as": "ps4debug-ng.bin"}) == "ps4debug-ng",
       "E5: an item's stem is the name it lands under, whatever its release calls the file")
    _a5 = _cstem(_ps5L, "pm_stem", _STEMS) if _have_cc else None
    _a4 = _cstem(_ps4src, "p4_stem", _STEMS) if _have_cc else None
    if not _have_cc:
        ok(True, "the two consoles' stem rules (skipped - no gcc to run them with)")
    else:
        ok(isinstance(_a5, list), "the PS5's stem rule compiles and runs",
           str(_a5)[:300] if not isinstance(_a5, list) else "")
        ok(isinstance(_a4, list), "the PS4's stem rule compiles and runs",
           str(_a4)[:300] if not isinstance(_a4, list) else "")
    if _rS.returncode == 0 and isinstance(_a5, list) and isinstance(_a4, list):
        _ajs = _json4.loads(_rS.stdout)
        _bad = []
        for _k, _nm in enumerate(_STEMS):
            if not (_ajs[_k] == _a5[_k] == _a4[_k]):
                _bad.append("%s -> page %r, PS5 %r, PS4 %r" % (_nm, _ajs[_k], _a5[_k], _a4[_k]))
        ok(not _bad,
           "all three stem rules agree on %d real payload names" % len(_STEMS),
           "; ".join(_bad[:4]))
        # ...and the specific thing that was wrong: a version suffix really is removed.
        ok(_a5[0] == "webkit-autoloader-installer" and _a4[0] == "webkit-autoloader-installer",
           "a _v1.2.3 suffix is stripped on both consoles",
           "PS5 %r / PS4 %r" % (_a5[0], _a4[0]))
        ok(_a5[0] == _a5[1] == _a5[2],
           "two downloads and the bundled copy of one payload share a stem",
           "which is what makes 'replace the previous copy' possible")

    # A CONSOLE THAT CANNOT ANSWER MUST NOT READ AS "NO RELEASES" - and now it does not have to
    # answer at all, because the PAGE can read GitHub itself.
    #
    # Both consoles reply 200 {} to a route they do not have, and the PS4's own GitHub lane fails
    # before TLS is reached at all (send=0x804101e2, which is libnet's RESOLVER_ETIMEDOUT - the
    # name never resolves inside that process). Either way the old answer was null, every project
    # landed in none of the drawer's buckets, and the drawer printed "Everything matches the
    # newest release" about a check that never happened. That is "the ps4 updates are not showing
    # up at all": not "checked and found nothing" but "could not check and said nothing".
    #
    # The page runs in the console's own browser, which has TLS and a resolver that work, and
    # api.github.com sends permissive CORS for public reads - phbSelfCheck has relied on that for
    # this app's own release all along. Three cases, all run:
    #   1 a route that is not there      -> the page reads GitHub and gets the release
    #   2 the console answers an error   -> same, and the page's answer wins
    #   3 GitHub cannot be reached       -> a refusal CARRYING A REASON, never "no releases"
    _REL = ('{"tag_name":"v2.0","html_url":"p","published_at":"2026-10-09T00:00:00Z",'
            '"prerelease":false,"draft":false,'
            '"assets":[{"name":"a.elf","url":"u","size":9,"digest":"sha256:ab"}]}')
    _jsU = ("var CALLS=[],MODE='empty',FETCHES=0;\n"
            # 3.99.5 (CONTRACT C5): the page asks through apiAt(base, ...); here every base is the
            # one stub.
            "function apiAt(b,u,o,ms){ return api(u,o,ms); }\n"
            "function api(u){ CALLS.push(u);\n"
            "  if(MODE==='error') return Promise.resolve({ok:false,error:'could not reach GitHub'});\n"
            "  return Promise.resolve({}); }\n"
            "function fetch(u,o){ FETCHES++;\n"
            "  if(MODE==='nogh') return Promise.reject(new Error('offline'));\n"
            "  return Promise.resolve({ok:true,status:200,\n"
            "    json:function(){ return Promise.resolve([" + _REL + "]); }}); }\n"
            + _jsfn(_uiL, "phbLinkedIn") + "\n"
            + _jsfn(_uiL, "phbGhRelease") + "\n"
            + _jsfn(_uiL, "phbUpstream") + "\n"
            "var OUT={};\n"
            "function one(name,mode){ return new Promise(function(done){\n"
            "  MODE=mode; CALLS=[]; FETCHES=0; PHB.gh={};\n"
            "  phbUpstream('owner/'+name, false).then(function(r){\n"
            "    OUT[name]={ok:!!(r&&r.ok), tag:(r&&r.tag)||'', err:(r&&r.error)||'',\n"
            "                isNull:(r===null), api:CALLS.length, gh:FETCHES};\n"
            "    done(); }); }); }\n"
            "one('noroute','empty').then(function(){ return one('conerr','error'); })\n"
            " .then(function(){ return one('nogh','nogh'); })\n"
            " .then(function(){ console.log(JSON.stringify(OUT)); });\n")
    _fU = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fU.write("var PHB={gh:{}};\n" + _jsU)
    _fU.close()
    _rU = _sub4.run(["node", _fU.name], capture_output=True, text=True, timeout=90)
    ok(_rU.returncode == 0, "the upstream ask runs clean", (_rU.stderr or "")[:400])
    if _rU.returncode == 0:
        _dU = _json4.loads(_rU.stdout)
        ok(_dU["noroute"]["ok"] and _dU["noroute"]["tag"] == "v2.0",
           "a console with no such route: the PAGE reads the release instead",
           "got %r" % (_dU["noroute"],))
        ok(_dU["noroute"]["gh"] == 1 and _dU["noroute"]["api"] == 1,
           "...asking the console once and GitHub once, not fourteen times",
           "api=%d github=%d" % (_dU["noroute"]["api"], _dU["noroute"]["gh"]))
        ok(_dU["conerr"]["ok"] and _dU["conerr"]["tag"] == "v2.0",
           "a console that answers an error: the page's own read wins",
           "got %r" % (_dU["conerr"],))
        ok((not _dU["nogh"]["ok"]) and _dU["nogh"]["err"] and not _dU["nogh"]["isNull"],
           "neither reachable: a refusal that carries a reason, never 'no releases'",
           "got %r" % (_dU["nogh"],))
        # RATE LIMITING IS THE ONE ERROR NOT WORTH RE-ASKING. It is GitHub refusing this address,
        # and asking again from the same address is how one refusal becomes an hour of them.
        ok("rate-limited" in _jsfn(_uiL, "phbUpstream"),
           "...and a rate-limited console is not re-asked from the same address")
    # phbConsoleCheck is the guard that makes sure the list exists; phbConsoleSweep is the body
    # that does the asking, so the "nobody answered" refusal lives there.
    ok("cannot check for updates" in _jsfn(_uiL, "phbConsoleSweep"),
       "a sweep where nothing answered hands back to the fallback rather than reporting nothing")

    # THE PS4 HAS THE SAME LANE, FROM THE SAME SOURCE. A route on one console only is a silent
    # dead button on the other, which this project has a rule about.
    _ps4L = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"),
                    encoding="utf-8").read()
    _lane = os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h")
    ok(os.path.exists(_lane), "the PS4 carries the generated GitHub lane")
    ok('#include "github_lane.h"' in _ps4L, "...and includes it")
    for _r4 in ('"/api/payloads/upstream"', '"/api/engine/fetch"', '"/api/download/status"'):
        ok(_r4 in _ps4L, "the PS4 answers %s" % _r4.strip('"'))
        ok(_r4 in _ps5L, "the PS5 answers %s" % _r4.strip('"'))
    for _hook in ("pms_dl_progress", "pms_dl_cancelled", "pms_dl_expected"):
        ok(("static void %s(" % _hook) in _ps4L or ("static int %s(" % _hook) in _ps4L
           or ("static long long %s(" % _hook) in _ps4L,
           "the PS4 implements %s over its own download job" % _hook)
    ok("signal(SIGPIPE, SIG_IGN)" in _ps4L, "the PS4 still ignores SIGPIPE")
    _b4 = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "build-wsl.sh"),
                  encoding="utf-8").read()
    _b5 = io.open(os.path.join(ROOT, "ps5-app", "onconsole", "build-wsl.sh"),
                  encoding="utf-8").read()
    ok("-lSceSsl" in _b4 and "-lSceHttp" in _b4, "the PS4 links the TLS libraries")
    for _bs, _who in ((_b4, "PS4"), (_b5, "PS5")):
        ok("ps4_sync_github_lane.py" in _bs,
           "the %s build refuses a drifted copy of the lane" % _who,
           "a copy nobody checks is a copy that rots")

    # ---------------------------------------------------------------- the Updates drawer, no PC
    #
    # Reported by the owner: "the updates are not being fetched when the companion is off, only
    # works when the companion is up". It was call ORDER. openPHB fired phbLoad() and
    # phbCheck(false) in the same breath, and phbLoad is asynchronous - it asks /api/payloads,
    # fetches the catalogue, and only THEN sets PHB.items. With a companion that did not matter,
    # because /api/payloads/updates answers from the server's own catalogue; with none, the sweep
    # is built FROM PHB.items, so it found no projects, asked nobody, and reported nothing - which
    # on this drawer is indistinguishable from "everything is current".
    #
    # The test exercises the ORDER: the real functions, PHB.items empty, rows required back.
    _UPD_PAY = {
        "ok": True, "on_console": True, "platform": "PS5", "console": "c1",
        "shop_version": "3.97.0", "items": None,
        "hb_dir": "/data/pkg-mutant-shop/homebrews",
        "state": {"live": ["ftpsrv.elf"], "kept": [], "apps": ["PPSA50011", "BGEN00070"],
                  # 229,112 bytes: an OLDER ftpsrv than 1.16-ng-stable's 230,640. From 3.99.4
                  # the console lane proves a copy by ITS OWN length, so a console holding the
                  # release's exact length would rightly read as current - this one must not.
                  "have": [{"n": "ftpsrv.elf", "s": 229112, "v": ""},
                           {"n": "webkit-autoloader-installer.elf", "s": 2311424, "v": ""}]},
    }
    _UPD_CAT = {"items": [
        {"id": "ftpsrv", "platform": "PS5", "kind": "payload", "title": "FTP server",
         "repo": "drakmor/ftpsrv", "asset": "ftpsrv", "file": "ftpsrv.elf",
         "version": "1.15-ng-stable", "version_from": "release",
         # the folder's copy, which is the one this console holds (229,112 bytes, below)
         "size": 229112},
        {"id": "webkit-autoloader-installer", "platform": "PS5", "kind": "payload",
         "title": "WebKit autoloader installer", "repo": "itsPLK/ps5-webkit-autoloader",
         "asset": "installer", "file": "webkit-autoloader-installer.elf",
         "version": "0.5.2", "version_from": "release", "size": 2311424},
        # An INSTALLED FOLDER APP: the console holds no package file for it, which is the case
        # that used to be left out of the comparison altogether.
        {"id": "PPSA50011", "platform": "PS5", "kind": "homebrew", "title": "PS5X360",
         "repo": "BrinooTk/PS5X360", "asset": "PPSA50011", "ext": ".zip",
         "title_id": "PPSA50011", "version": "v0.5.7-fix.1", "version_from": "release"},
        # A PACKAGE WHOSE PROJECT TAGS ITS RELEASES WITH MORE THAN THE PACKAGE CAN CARRY. This is
        # RArch, which the owner met an hour after 3.99.2 went out: param.sfo says 1.22.2 and the
        # release is rarch-v1.22.2-15, so as numbers the release is for ever newer than the file
        # it came from. The bytes are the same bytes, and that is what settles it. (A PS4 package
        # in life; the console this harness drives is a PS5 and the rule knows nothing about
        # platforms.)
        {"id": "BGEN00070", "platform": "PS5", "kind": "homebrew", "title": "RArch",
         "repo": "gen04177/rarch-ps4", "asset": "BGEN00070", "ext": ".pkg",
         "title_id": "BGEN00070", "version": "1.22.2", "version_from": "",
         "size": 21823488, "sha256": "e" * 64, "app_version": "1.22.2"},
    ]}
    _UPD_UP = {
        "gen04177/rarch-ps4": {
            "ok": True, "tag": "rarch-v1.22.2-15", "page": "p", "published": "2026-09-19",
            "prerelease": False, "stable_tag": "", "error": "", "age": 1,
            "assets": [{"name": "IV0000-BGEN00070_00-RARCH00000000000.pkg", "url": "ur",
                        "size": 21823488, "digest": ""},
                       {"name": "IV0000-BGEN00071_00-RARCHCOREINST000.pkg", "url": "uc",
                        "size": 535625728, "digest": ""}],
        },
        "drakmor/ftpsrv": {
            "ok": True, "tag": "1.16-ng-stable", "page": "p", "published": "2026-09-20",
            "prerelease": False, "stable_tag": "", "error": "", "age": 1,
            "assets": [{"name": "ftpsrv-ps4.elf", "url": "u1", "size": 166072, "digest": "a" * 64},
                       {"name": "ftpsrv-ps5.elf", "url": "u2", "size": 230640,
                        "digest": "b" * 64}]},
        "itsPLK/ps5-webkit-autoloader": {
            "ok": True, "tag": "v0.6.1", "page": "p", "published": "2026-10-01",
            "prerelease": False, "stable_tag": "", "error": "", "age": 1,
            "assets": [{"name": "webkit-autoloader-installer_v0.6.1.elf", "url": "u3",
                        "size": 3556608, "digest": "c" * 64}]},
        "BrinooTk/PS5X360": {
            "ok": True, "tag": "v0.5.8-fix1", "page": "p", "published": "2026-10-02",
            "prerelease": False, "stable_tag": "", "error": "", "age": 1,
            "assets": [{"name": "PPSA50011.zip", "url": "u4", "size": 99, "digest": "d" * 64}]},
    }
    _UPD_FNS = ["phbStem", "phbKeptFor", "phbFromConsole", "phbSort", "phbLoad", "phbUpstream",
                "phbPickAsset", "phbNewer", "phbVerSame", "phbConsoleCheck", "phbConsoleSweep",
                "phbConHas", "phbRowsFor",
                # (4.0.3: phbRowsFor folds an entry's builds with the panel's own phbFwFold)
                "phbFwFold",
                # Where an item's upstream is, which is no longer always a GitHub project.
                "phbSourceKey", "phbHasUpstream",
                # What phbFromConsole and phbRowsFor read since 3.99.4.
                "phbAppFolder", "phbMajorMinor",
                "phbIsThatRelease", "phbHeldDay", "phbDayRank", "phbRelNewer"]
    # 3.99.4: the sweep asks each item through phbUpstreamFor (its own page first, then its
    # GitHub project), the same rule as the companion's upstream_lanes - lifted when the page has it.
    _uiS = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    if "function phbUpstreamFor(" in _uiS:
        _UPD_FNS.append("phbUpstreamFor")
    # 3.99.5 (CONTRACT A7.0, E2): phbLoad asks the console with ?stems=/?ports= and knows when the
    # PC cannot reach the console that served the page - lifted when the page has them.
    # ...and reads a console's notes and fields by the con block's own two text rules.
    for _f5 in ("phbRunStem", "phbLiveQuery", "phbLivePortsQuery", "phbCantReach", "phbPyStrip",
                "phbNoteTag"):
        if "function %s(" % _f5 in _uiS:
            _UPD_FNS.append(_f5)

    def _sweep_js(src, pay=None):
        return ("var CALLS=[];\n"
                # The console's library: RArch installed at its own number, 1.22.2 - the number the
                # folder's copy carries, so the folder's proof is about this console's copy too.
                "var state={games:[{title_id:'BGEN00070',installed_version:'1.22.2'}]};\n"
                "var PHB={open:true,items:[],ups:[],platform:\"\",console:\"\",sig:\"\","
                "onConsole:false,consoleVer:\"\",dl:null};\n"
                "var PAY=" + _json4.dumps(pay or _UPD_PAY) + ";\n"
                "var CAT=" + _json4.dumps(_UPD_CAT) + ";\n"
                "var UP=" + _json4.dumps(_UPD_UP) + ";\n"
                "function t(k){ return k; }\n"
                "function toast(){}\n"
                "function phbPaint(){}\n"
                "function phbUpsPaint(){}\n"
                "function esc(x){ return String(x); }\n"
                # 3.99.5 (CONTRACT C5, E2): every PHB request names its base; one stub serves all
                # of them, and the automatic check the poll schedules is not this sweep's business.
                "var PHB_GOLDHEN_PORTS=[2121,1337], API='', API_ORIGIN='';\n"
                "function apiAt(b,u,o,ms){ return api(u,o,ms); }\n"
                "function phbAutoCheck(){ return Promise.resolve(null); }\n"
                "function pollQueue(){}\n"
                "function api(u){\n"
                "  CALLS.push(u);\n"
                "  if(u.indexOf('/api/payloads/upstream')===0){\n"
                "    var m=/repo=([^&]+)/.exec(u);\n"
                "    return Promise.resolve(UP[m?decodeURIComponent(m[1]):'']||{});\n"
                "  }\n"
                "  if(u.indexOf('/api/payloads')===0) return Promise.resolve(PAY);\n"
                "  if(u.indexOf('assets/payloads-catalog.json')===0) return Promise.resolve(CAT);\n"
                "  return Promise.resolve({});\n"
                "}\n"
                + "\n".join(_jsfn(src, f) for f in _UPD_FNS) + "\n"
                "phbConsoleCheck(false).then(function(rows){\n"
                "  console.log(JSON.stringify({rows:rows.length,\n"
                "    updates:rows.filter(function(r){return r.newer;}).length,\n"
                "    titles:rows.filter(function(r){return r.newer;})\n"
                "            .map(function(r){return r.title+' -> '+r.asset;}),\n"
                "    haves:rows.map(function(r){return r.title+'='+r.have;}),\n"
                "    asked:CALLS.filter(function(c){return c.indexOf('upstream')>=0;}).length}));\n"
                "}).catch(function(e){ console.log(JSON.stringify({error:String(e)})); });\n")

    def _sweep_run(src, pay=None):
        _f = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
        _f.write(_sweep_js(src, pay))
        _f.close()
        _r = _sub4.run(["node", _f.name], capture_output=True, text=True, timeout=120)
        if _r.returncode != 0:
            return {"error": (_r.stderr or "")[:300]}
        try:
            return _json4.loads(_r.stdout)
        except Exception as _e:
            return {"error": "%s / %s" % (_e, (_r.stdout or "")[:200])}

    _uiL = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _ps5L = io.open(os.path.join(ROOT, "ps5-app", "onconsole", "server.c"),
                    encoding="utf-8").read()
    _ps4A = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"),
                    encoding="utf-8").read()

    _sw = _sweep_run(_uiL)
    ok(not _sw.get("error"), "the update sweep runs from a cold panel", str(_sw.get("error"))[:300])
    ok(_sw.get("rows") == 4, "...and builds a row for every project this console has",
       "it built %r rows" % _sw.get("rows"))
    ok(_sw.get("updates") == 3,
       "...finds the three real updates, including the installed folder app",
       "found %r: %r" % (_sw.get("updates"), _sw.get("titles")))
    ok(_sw.get("asked") == 4, "...and actually asked the console about each project",
       "it asked %r times" % _sw.get("asked"))
    # ...AND THE FOURTH IS NOT ONE OF THEM. RArch's package carries 1.22.2 and its release is
    # tagged rarch-v1.22.2-15, so as numbers the release wins for ever - but the file is the exact
    # size of that release's asset, so it IS that release and there is nothing to take.
    ok(not any("RArch" in x for x in (_sw.get("titles") or [])),
       "a file that is byte-for-byte the newest release is not offered as an update",
       "offered: %r" % (_sw.get("titles"),))
    ok("RArch=rarch-v1.22.2-15" in (_sw.get("haves") or []),
       "...and the row says which release it is, not what the file calls itself",
       "haves: %r" % (_sw.get("haves"),))
    ok(any("ftpsrv-ps5.elf" in x for x in (_sw.get("titles") or [])),
       "...and picked the PS5 file out of a release that ships both")

    # AND THE CHECK BITES. Remove the guard - the state the owner reported - and it must go back
    # to reporting nothing.
    _GUARD = ("""  if(!(PHB.items||[]).length)
    return Promise.resolve(phbLoad(true)).then(function(){ return phbConsoleSweep(force); });
  return phbConsoleSweep(force);""")
    ok(_GUARD in _uiL, "the guard is where this check thinks it is")
    if _GUARD in _uiL:
        _sw2 = _sweep_run(_uiL.replace(_GUARD, "  return phbConsoleSweep(force);", 1))
        ok(_sw2.get("rows") == 0 and _sw2.get("asked") == 0,
           "...and without it the sweep reports nothing, which is what was reported",
           "removing the guard changed nothing: %r" % (_sw2,))

    # THE VERSION THE CONSOLE TOOK beats the catalogue's, which is what stops a row offering the
    # same update for ever.
    _pay2 = _json4.loads(_json4.dumps(_UPD_PAY))
    _pay2["state"]["have"][0]["v"] = "1.16-ng-stable"      # ftpsrv, already taken...
    _pay2["state"]["have"][0]["s"] = 230640                # ...so the console holds 1.16's bytes
    _sw3 = _sweep_run(_uiL, _pay2)
    ok(not _sw3.get("error"), "the sweep runs with a version recorded on the console")
    ok("FTP server=1.16-ng-stable" in (_sw3.get("haves") or []),
       "a payload compares against the release the CONSOLE took, not the catalogue's",
       "%r" % (_sw3.get("haves"),))
    ok(_sw3.get("updates") == 2,
       "...so an update already taken stops being offered",
       "still offering %r" % (_sw3.get("titles"),))

    # The console writes that version down, and reports it.
    ok("dl_take_note" in _ps5L and "dl_taken_version" in _ps5L,
       "the console records which release it took, beside the file")
    # 3.99.4 reads query values with a reader that refuses one that does not fit (qparam_fit).
    ok(('qparam(rawpath, "tag", rtag' in _ps5L or 'qparam_fit(rawpath, "tag", rtag' in _ps5L)
       and ('qparam(rawpath, "tag", rtag' in _ps4A or 'qparam_fit(rawpath, "tag", rtag' in _ps4A),
       "both consoles accept the release tag on a download")
    ok('"v":"%s"' in _ps5L or '\\"v\\":\\"%s\\"' in _ps5L,
       "...and report it in the lists the panel reads")
    ok("&tag=" in _uiL, "the page sends the tag with the download")

    # RUN THE COPY THE OWNER DOWNLOADED - but only one this lane put there.
    # REWRITTEN 4.0.0: the note has to name those very bytes (pb_twin_first, run by tools/test_pldmgr_c.py).
    ok("if (pb_twin_first(dn, dtag, sizeof(dtag))) {" in _ps5L and "if (its && n.tag[0]) {" in _ps5L,
       "Run prefers a downloaded payload only when this lane recorded its release",
       "'not bundled' does not mean 'newer' - the folder holds copies a PC left behind")

    # The rest of the drawer's confirmed defects.
    _ups = _jsfn(_uiL, "phbUpstream")
    # A PENDING REPLY IS NEVER COUNTED AS CHECKED - that is what filled the drawer with dimmed
    # "1.16-ng-stable -> ?" rows under a green "Everything matches the newest release". It no
    # longer answers null either: after the last try the PAGE reads GitHub itself, which is what
    # makes a PS4 - whose own GitHub lane cannot resolve a name at all - able to check.
    ok("if(tries>0)" in _ups and "phbGhRelease(repo,force)" in _ups,
       "a project still pending after the last try is read by the page itself",
       "a pending reply counted as checked, and it carries no version")
    ok("return null;" not in _ups,
       "...so 'nobody answered' is no longer the end of the question")
    for _src, _who in ((_ps5L, "PS5"), (_ps4A, "PS4")):
        ok("if (force && e) e->at = 0;" in _src,
           "a forced update check really refreshes on the %s" % _who,
           "the page's own poll carries no force, so the old answer wins")
    _jw = _jsfn(_uiL, "phbJobWatch")
    ok('j.state==="idle"' in _jw, "a cancelled download ends the wait rather than spinning")
    ok("missed>10" in _jw, "...and so does a job that never appears")
    # 3.99.5 (CONTRACT D4): PHB.dls maps each job to the base it runs on.
    ok(("PHB.dl=jobId" in _jw or "PHB.dls[" in _jw) and "phbDlDone" in _uiL,
       "a running download is visible to the drawer, so it can offer a Cancel")
    ok('id="phbUpStop"' in _uiL and '"/api/download/cancel"' in _uiL,
       "...and that Cancel exists and is wired",
       "phb_cancel was in all fifteen dictionaries and used nowhere")
    _upaint = _jsfn(_uiL, "phbUpsPaint")
    # THE TWO LISTS MUST AGREE, and the test is that they use the same words. The drawer draws a
    # row either as a button or as a link, and "Update all" walks a separately filtered list; while
    # one dropped archives and the other counted them, "Update all" under three visible rows did
    # nothing at all on a PC-less PS5 whose updates were all emulators.
    #
    # AND NEITHER DROPS AN ARCHIVE ANY MORE. Both used to, because neither ELF could open a .zip -
    # which is what turned an available emulator update into a link to somebody's GitHub page.
    # The console installs archives now, so an archive row is a button like every other row and
    # "Update all" takes it. Our own release on a PC is the one case still drawn as a link, and it
    # is the one case both lists still skip: the exe replaces itself down a different road.
    ok("u.archive && PHB.onConsole) return false" not in _upaint,
       "Update all no longer skips an archive on the console",
       "the console can install one now, so there is nothing to skip")
    ok("u.self && !PHB.onConsole) return false" in _upaint,
       "...and still skips our own release on a PC, which replaces itself another way")
    ok("_took++" in _upaint and "phb_upd_took" in _upaint,
       "...carries on past a refusal, and says how many it took",
       "it stopped at the first archive and said nothing")
    ok("!(u.archive && PHB.onConsole)" not in _upaint,
       "Take it anyway is offered for an archive on the console too",
       "it was withheld because every press refused; the press works now")
    # A LINK IS NOW LEFT FOR EXACTLY ONE CASE, and that is worth pinning: an archive row drawn as
    # an <a> to a release page is the owner's original complaint, in markup.
    ok("u.archive && PHB.onConsole && u.url" not in _upaint,
       "an archive update is not drawn as a link to the project's release page",
       "that redirect is the thing the on-console archive lane was built to end")
    ok("Promise.race" in _jsfn(_uiL, "phbSelfCheck"),
       "the page's own release check cannot hang for ever")
    _sweepfn = _jsfn(_uiL, "phbConsoleSweep")
    ok("cannot check for updates" in _sweepfn,
       "a sweep where nothing answered hands back to the fallback")
    ok("no project could be reached" in _uiL,
       "...and so does one where every project errored",
       "a console whose TLS does not work should still get the page's own read")
    ok("phbLoad(true)" in _jsfn(_uiL, "phbConsoleCheck"),
       "a sweep asked before the list exists loads it first",
       "that is the order openPHB used, and it reported nothing")
    ok("i*80" in _sweepfn and "repos.reduce(" not in _sweepfn,
       "every project is asked at once rather than in a chain",
       "the chain left a cold panel at 'working' for over half a minute")

    # And the tiles / Get more drawer.
    ok('want=ext || (it.kind==="homebrew" ? ".pkg" : ".elf")' in _uiL,
       "a package with no `ext` in the catalogue is still installed after downloading",
       "Itemzflow's two entries carry none, so the install step never ran")
    ok("PHB.hbDir ||" in _jsfn(_uiL, "phbConsoleDest"),
       "a downloaded package lands in the folder the console lists")
    ok("o.have = !!(o.here || o.installed===true);" in _jsfn(_uiL, "phbFromConsole"),
       "the build machine's `have` does not reach the console lane")
    ok("o.console_version" in _jsfn(_uiL, "phbFromConsole"),
       "...and the console's own version is carried onto the item")
    _acts = _jsfn(_uiL, "phbActs")
    # NO `get` ON A TILE, which is how 3.96.0 had it - phbActs did not exist there and the row was
    # nine hardcoded lines offering Run and Send again. Fetching belongs to the Download drawer:
    # that drawer is a list of things to get, which is a different question from what this tile can
    # do, and a third verb is what turned one press into a menu.
    ok('k:"get"' not in _acts,
       "a tile does not offer to fetch - that is the Download drawer's job",
       "the owner: \"we only had two buttons in each selection... Run and Send Again\"")
    ok('k:"seed"' not in _acts and "helper_for" not in _acts and "help:" not in _acts,
       "...and it offers no Keep on the console, and no row per helper either")
    # SIX PUSHES, AND THAT IS THE WHOLE MATRIX. Counting them is how this file notices a verb
    # arriving, and it has done its job twice now - the fifth was wrong and was removed, the sixth
    # is this one and is deliberate:
    #   console lane  Run (a payload the console holds)
    #                 Install (a package the console holds)
    #                 Install (anything else the console can FETCH for itself)   <-- the sixth
    #   PC lane       Run + Send again (a payload)
    #                 Send again (a homebrew)
    # The sixth exists because without it a folder app had NO verb at all on a console with no PC:
    # `here` comes from the console's kept list and that lists .pkg files only, so all six
    # emulators returned an empty matrix. Measured before the fix: 8 of 9 homebrew tiles on the
    # PS5 and 4 of 4 on the PS4 answered a press with the word "Installed" and did nothing.
    # EIGHT FROM 3.99.0, and the two new ones are each one of the same three words:
    #   PC lane       Send again (a file that is PLACED rather than run - its only verb)
    #                 Install (a homebrew nobody holds yet that this PC can fetch)   <-- see _CASES
    # Neither is a third verb on any tile: a tile still shows one or two.
    # REWRITTEN 4.0.0: TEN. Our own shop on a page the console serves has two of its own, one at a time: Run, which is its new
    # build taking over, and the download of one that is not on the console yet. It had the verb of a file there is no such file of.
    ok(_acts.count('out.push(') == 10,
       "...so phbActs pushes exactly ten verbs, and they are Run, Install and Send again",
       "%d push(es)" % _acts.count('out.push('))
    ok(sorted(set(re.findall(r'out\.push\(\{k:"([a-z]+)"', _acts))) == ["install", "run", "send"],
       "...three words and no more",
       ", ".join(sorted(set(re.findall(r'out\.push\(\{k:"([a-z]+)"', _acts)))))
    # AND THE SIXTH IS GATED ON BEING ABLE TO ACTUALLY LAND IT. A package goes to the console's own
    # installer and needs no root; a folder app or an archive is placed by us and needs one, and
    # phbConsoleRoot answers "" on a console that mounts no app folders (every PS4).
    # THIS WAS THE TEXT OF THE CONDITION, which proves a line was typed. The two cases added to
    # _CASES above RUN it instead - a direct source with no repo gets Install, half a direct
    # source gets nothing - and the place that needs holding is that all three gates ask the SAME
    # question, so one of them cannot be taught about a new kind of upstream and the others not.
    ok("phbHasUpstream(" in _acts and "phbHasUpstream(" in _jsfn(_uiL, "phbWhyNot")
       and "phbHasUpstream(" in _jsfn(_uiL, "phbConsoleSweep"),
       "...and every gate asks one place whether this item has an upstream at all",
       "phbActs, phbWhyNot and the update sweep")
    ok('phbConsoleRoot(it)' in _acts,
       "...and the console only offers what it can both fetch and place",
       "a root is required for anything we place ourselves")
    # The PC lane keeps the word twice and correctly - a send really does send. What matters is
    # the console branch, which reads the package off the console's own disk.
    _consbranch = _acts[_acts.index("if(PHB.onConsole){"):_acts.index("  if(it.kind===\"payload\"){")]
    ok('t("phb_reinstall")' not in _consbranch,
       "the console branch does not say Send again, because nothing is sent",
       "the console reads the package off its own disk and installs it there")
    ok('phb_ours_downloaded' in _uiL,
       "taking our own release says what is left to do rather than 'Downloaded'")

    # THE PAGE MUST NOT ASK A PC FOR SOMETHING THE CONSOLE CAN DO. The archive row used to carry
    # "a PC running this app unpacks it", which was true until the console carried its own ZIP
    # reader; leaving it there made the drawer contradict the tile - the row said a PC was needed
    # and the console had just unpacked one. It places the app folder at /data/homebrew/<TITLEID>
    # and MERGES into it, which is byte-for-byte what _run_mount does when a PC pushes the same
    # folder (companion/server.py, the `os.path.isdir(local)` branch).
    _gets = _jsfn(_uiL, "phbGetList") + _jsfn(_uiL, "phbGetTile") + _jsfn(_uiL, "phbPaintGet") + _jsfn(_uiL, "phbGetsPaint")
    ok('t("phb_archive_pc")' not in _gets,
       "no row tells the owner a PC is needed to unpack something the console unpacks itself")
    ok("phbHasUpstream(" in _gets and "i.source_only" in _gets and "i.ours" in _gets,
       "...and the drawer lists only what pressing it would actually download",
       "a helper with no upstream, or our own app, is not a thing to 'get more' of")
    ok(_gets.count('t("phb_needs_pc")') <= 1,
       "every other row offers a button",
       "the drawer still tells the owner to go and find a PC")
    _upone = _jsfn(_uiL, "phbUpOne")
    ok("phbConsoleGet" in _upone,
       "Update takes the file on the console instead of reporting that it cannot")


    # ---- WHERE A FOLDER APP GOES, AND IT IS NOT THE SYSTEM PARTITION -------------------------
    # MEASURED ON THE PS5 OVER FTP during the restore pass: /mnt/ext1/homebrew held PPSA99203 and
    # PPSA50011 from the PC lane, and /data/homebrew held PPSA99203, PPSA50011 and PPSA99008 from
    # the console's own lane - the SAME title ids in two folders the backup service both scans,
    # with different eboot sizes, because the console installed its updates beside the PC's copies
    # instead of replacing them. That is the owner's "now we have duplicated things inside the
    # folders like homebrew folders", and the cause was one invented default in the page.
    _root = _jsfn(_uiL, "phbConsoleRoot")
    ok('"/data/homebrew"' not in _root and "'/data/homebrew'" not in _root,
       "the page never sends a folder app to /data/homebrew",
       # NOT "the 31 GB system partition", which this said and which is simply wrong: measured,
       # the internal drive is 673.9 GB with 351.6 GB free and /data/homebrew alone holds
       # 147.6 GB. The reason is that it is a SECOND scanned root for the same thing, and two
       # scanned roots is how one app becomes two.
       "a second root the backup service also scans")
    ok("PHB.hbRoot" in _root,
       "...it uses the root the console itself reports")
    ok('PHB.hbRoot=r.hb_root' in _uiL.replace(" ", ""),
       "...which is read out of the /api/payloads reply")
    # The quotes are backslash-escaped in the C source, so the needle carries them too.
    ok('hb_root\\":\\"%s' in _ps5c and "HOMEBREW_DIR" in _ps5c,
       "...and the PS5 puts that root in the reply, from its own constant")
    # AND THE CONSOLE DOES NOT TAKE THE PAGE'S WORD FOR IT. An absolute path was the only test, so
    # a page cached from an older build could still spend 752 MB writing an emulator onto /data.
    ok('strcmp(aroot, HOMEBREW_DIR)' in _ps5c,
       "the console refuses an unpack root that is not its own app drive or a USB drive")

    # ---- AN ARROW BETWEEN TWO EQUAL NUMBERS IS NOT AN UPDATE ---------------------------------
    # Itemzflow holds 01.08 on the PS4 and publishes 1.08: identical. On the PS5 it holds 1.14
    # against an upstream 1.08: we are AHEAD. Both were drawn as "x -> y" rows with a link, in the
    # drawer whose only other output is a count of updates. Both read as an update; one of them
    # offered a downgrade.
    # RUN, NOT READ. This was two substring checks, and both passed while the code was broken on
    # purpose: putting `false &&` in front of phbNewer leaves its text exactly where it was. The
    # decision lives in phbUpsBuckets now - a plain function of its arguments - so the cases
    # measured on the two consoles can be put through the real one.
    _buckets = _jsfn(_uiL, "phbUpsBuckets")
    _same = _jsfn(_uiL, "phbVerSame")
    _newer = _jsfn(_uiL, "phbNewer")
    ok(bool(_buckets) and bool(_same) and bool(_newer),
       "the update drawer's bucket decision is one runnable function")
    # (label, tab, row, bucket) - every row was read off a live console during this pass.
    # "nowhere" means the drawer draws nothing for it: either it is not this tab's console, or
    # there is genuinely nothing to report about it.
    _UPS = [
        ("Itemzflow on the PS4: holds 01.08, publishes 1.08 - the same number", "PS4",
         {"id": "ITEM00001", "platform": "PS4", "have": "01.08", "tag": "1.08",
          "why": "no-files", "newer": False, "error": ""}, "nowhere"),
        ("Itemzflow on the PS5: holds 1.14 against an upstream 1.08 - we are ahead", "PS5",
         {"id": "ITEM00001", "platform": "PS5", "have": "1.14", "tag": "1.08",
          "why": "no-files", "newer": False, "error": ""}, "nowhere"),
        ("RetroArch on the PS5: 01.00 against v1.0.0-beta.1, and there is a file to take", "PS5",
         {"id": "PPSA99169", "platform": "PS5", "have": "01.00", "app_version": "01.00",
          "tag": "v1.0.0-beta.1", "why": "cannot-compare", "newer": False, "error": "",
          "asset": True}, "unsure"),
        ("DolphinPS4: 03.51 -> v04.02, and the lane is sure", "PS4",
         {"id": "DLPH00010", "platform": "PS4", "have": "03.51", "tag": "v04.02",
          "why": "", "newer": True, "error": ""}, "rows"),
        ("a check that failed is a problem, not an update", "PS4",
         {"id": "x", "platform": "PS4", "have": "1", "tag": "2", "newer": False,
          "error": "rate-limited"}, "probs"),
        # THE DRAWER IS PER TAB. A PS5 tab once listed five PS4 payloads and wrote "PS5" beside
        # fourteen rows on a panel whose header already said PS5.
        ("a PS4 update is not drawn on the PS5 tab, however sure the lane is", "PS5",
         {"id": "y", "platform": "PS4", "have": "1", "tag": "2", "newer": True,
          "error": ""}, "not this tab"),
    ]
    _jsU2 = (_same + "\n" + _newer + "\n" + _buckets + "\n"
             + "var C=" + _json4.dumps([[a, b, c] for a, b, c, _d in _UPS]) + ";\n"
             + "var out=C.map(function(c){\n"
               "  var w=phbUpsBuckets([c[2]], c[1]);\n"
               "  if(!w.mine.length)  return 'not this tab';\n"
               "  if(w.rows.length)   return 'rows';\n"
               "  if(w.probs.length)  return 'probs';\n"
               "  if(w.unsure.length) return 'unsure';\n"
               "  return 'nowhere'; });\n"
               "console.log(JSON.stringify(out));\n")
    _fU2 = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fU2.write(_jsU2)
    _fU2.close()
    _rU2 = _sub4.run(["node", _fU2.name], capture_output=True, text=True, timeout=90)
    ok(_rU2.returncode == 0, "...and it runs clean", (_rU2.stderr or "")[:300])
    if _rU2.returncode == 0:
        for (_lbl, _tab, _row, _want), _got in zip(_UPS, _json4.loads(_rU2.stdout)):
            ok(_got == _want, "%s -> %s" % (_lbl, _want), "it landed in %r" % _got)

    # AND THE WATCHER'S THREE BUDGETS ARE DECLARED, not left to become implicit globals. Dropping
    # `odd` from the declaration kept every mention of it in the body, so the old check passed -
    # and `odd` became a global shared by every watcher that ever runs.
    _watchD = _jsfn(_uiL, "phbJobWatch")
    for _c in ("missed", "gone", "odd"):
        ok(("var " + _c + "=0") in _watchD.replace(", ", ", var ").replace("var var ", "var ")
           or (_c + "=0") in _watchD.split("return new Promise")[0],
           "the job watcher declares its %s budget before using it" % _c,
           "an undeclared counter is shared by every watcher at once")

    # ---- A PATCH ON A STICK MUST BE INSTALLABLE ----------------------------------------------
    # The PS4 sorts a USB patch into `updates` and leaves `base` empty, which is correct - but it
    # never emitted update_only, so updOnly() was false for every PS4 row and the footer took the
    # st==="none" road, found no base[0] and toasted "No installable base". The button two blocks
    # below already read "Install update" and was already enabled, so the press refused a label
    # that promised otherwise.
    ok('\\"update_only\\":%s' in _ps4c,
       "the PS4 says when a USB package has no base game of its own")
    ok("g.updates[g.updates.length-1],\"update\",$(\"#installAll\")" in _uiL.replace(" ", "").replace(
           "g.updates[g.updates.length-1],\"update\",$(\"#installAll\")",
           "g.updates[g.updates.length-1],\"update\",$(\"#installAll\")")
       or 'g.updates&&g.updates.length) installItem(g,g.updates[g.updates.length-1],"update"' in _uiL,
       "...and a title with no base installs the update instead of refusing")

    # ---- RUN STARTS WHAT WAS DOWNLOADED, NOT WHAT WAS SHIPPED --------------------------------
    # The PS4's /api/payloads/load asked the bundle FIRST and returned, so the scan for a
    # self-downloaded copy could only be reached for a stem the bundle has no entry for at all.
    # p4_stem strips the version suffix, so an update shares its stem with the shipped build: the
    # owner took an update, pressed Run, and the compiled-in build started.
    _load4 = _ps4c.split('if (!strcmp(path, "/api/payloads/load"))', 1)[1][:8000]
    _dl_at = _load4.find("dl_taken_version")
    # ...AND THE LOOP THAT RUNS THE BUNDLED COPY, not the other mention of the
    # bundle in here: the new block skips names the bundle already covers, so it
    # names PS4_PAYLOAD_BUNDLE too, earlier, and the short needle found that one.
    _bundle_at = _load4.find("const p4pb_entry_t *e = &PS4_PAYLOAD_BUNDLE[i]")
    ok(0 < _dl_at < _bundle_at,
       "the PS4 looks for a downloaded copy BEFORE the bundled one",
       "downloaded check at %d, bundle loop at %d" % (_dl_at, _bundle_at))
    # ...AND ONLY ONE IT DOWNLOADED ITSELF. Preferring any non-bundled file was tried on the PS5
    # and reversed: a second copy a PC left behind can be OLDER (OnionHEN.elf there is 350 KB
    # smaller than the shipped onionhen.elf). The release note is the proof of provenance.
    ok("if (!dtag[0]) continue;" in _load4,
       "...and prefers it only when this lane's own release note is beside it")

    # ---- NO PRESS IS LEFT SAYING "WORKING" FOR EVER -------------------------------------------
    # phbJobWatch gave a job four hours and asked nothing of it in between. Three arms retried
    # without a budget: a reply that was not ok, a transport failure, and a state it does not
    # handle. The owner: "it even gets stuck always".
    _watch = _jsfn(_uiL, "phbJobWatch")
    ok("gone" in _watch and "odd" in _watch,
       "the job watcher budgets transport failures and unknown states, not only time")
    ok(_watch.count("done({ok:false") >= 4,
       "...so every way of not finishing ends the wait and gives the button back",
       "%d terminal arms" % _watch.count("done({ok:false"))
    # SEPARATE COUNTERS, which is not a style point. companion/server.py:4673 carries the warning
    # in its own words: one unlucky connect spent all three strikes in four seconds, on an install
    # that was running perfectly.
    ok(_watch.count("gone=0") >= 1 and "++missed" in _watch,
       "...and a transport failure does not spend the registration budget")

    # ---- A CHAIN THAT THROWS MUST STILL CLEAN UP ---------------------------------------------
    # Each of these disables a control and clears it in a LATER .then, which a throw skips. One
    # throw left PHB.getting true for the rest of the session, and this function refuses every
    # press while it is set - no way back but a reload.
    # FROM 3.99.0 THE CLEAN-UP IS NOT IN EITHER FUNCTION, WHICH IS THE POINT. Both run their work
    # inside phbHeld(), which ends the hold in the same tick the work ends - resolved, rejected,
    # or thrown before it returned a promise - and tools/test_fresh_pc.py RUNS that against a
    # refusal, a throw and a job that never reports. What is pinned here is only that neither
    # function has gone back to writing a busy label into a node and hoping to take it back.
    for _fn, _what in (("phbUpOne", "the Update button comes back if the console lane throws"),
                       ("phbGetOne", "the Download drawer is not left refusing every press")):
        _src = _jsfn(_uiL, _fn)
        ok("phbHeld(hk," in _src and ".catch(function(){" in _src, _what,
           "%s does not run its work inside phbHeld" % _fn)
        ok("btn.textContent" not in _src and "btn.disabled" not in _src,
           "%s writes no busy label into the node that was pressed" % _fn,
           "the node is rebuilt under a running download, and never rebuilt after a failure")
    _held = _jsfn(_uiL, "phbHeld")
    ok("try{ p=work(); }catch(e){ p=Promise.reject(e); }" in _held
       and "if(PHB.hold[key]===mine) delete PHB.hold[key]" in _held,
       "a held press is let go however the work ends, and only by the press that took it")
    ok("confirm(" not in _jsfn(_uiL, "phbGetOne"),
       "'download it again?' is asked on the row, not in a dialog",
       "window.confirm() has never been measured on either console's browser")

    # ---- THE CHECK BUTTON SAYS WHEN IT IS BUSY ------------------------------------------------
    # phbCheck returns at once while a sweep runs - rightly - but the button looked as pressable as
    # ever, and a cold console sweep takes tens of seconds. So the press was thrown away in silence.
    # Read from phbUpsPaint itself: the variable this used to borrow was the old filter block's,
    # and extracting phbUpsBuckets took it away - leaving the check reading something else and
    # reporting a failure about a line that was perfectly fine.
    _upsPaint = _jsfn(_uiL, "phbUpsPaint")
    ok("PHB.checking?' disabled'" in _upsPaint,
       "the Check button is disabled while a check is running")

    # ---- THE TILE GRID CAN REBUILD ITSELF ----------------------------------------------------
    # data-of lives on the element and its children do not have to: anything that empties the box
    # without clearing the attribute leaves a grid that can never rebuild, and the panel then works
    # in every respect except that it has no tiles. The drawer has guarded this for a while.
    _fill = _jsfn(_uiL, "phbFill")
    ok("!box.firstChild" in _fill,
       "an emptied tile grid repaints instead of staying blank for ever")

    # ---- NOTHING SAYS "could not reach GitHub" IN ENGLISH ON A TELEVISION ---------------------
    # The four GitHub markers are codes - phbUpsPaint compares error==="rate-limited" - so they
    # cannot be sentences at the source. They reached the reader through errText, which passes
    # anything already written as a sentence straight through. It is the message the owner quoted.
    ok('"could not reach GitHub":"msg_err_github_unreachable"' in _uiL,
       "the GitHub failure the owner quoted has a key, in all fifteen languages")
    ok('"no releases":"msg_err_no_releases"' in _uiL
       and '"not visible":"msg_err_not_visible"' in _uiL
       and '"rate-limited":"phb_ratelimited"' in _uiL,
       "...and so do the other three answers that lane gives")

    # ---- GOLDHEN'S LOADER IS NEVER PROBED, BY EITHER GATE ------------------------------------
    # :9090 stops listening when something connects and closes without POSTing an ELF, and it is
    # the only road a new PS4 build travels. ready_check dropped it; verify_console kept probing
    # it against the same possibly-PS4 address, so the hazard was still live in one of the two.
    _vc = io.open(os.path.join(ROOT, "tools", "verify_console.py"), encoding="utf-8").read()
    _rc = io.open(os.path.join(ROOT, "tools", "ready_check.py"), encoding="utf-8").read()
    # STRINGS ARE NOT CODE EITHER. Both files now name this port in the sentence that says
    # they do not probe it - "9090 is GoldHEN's loader and is never probed" - so stripping
    # comments alone left the digits behind and this read them as a probe. What must not
    # exist is the port inside a collection handed to port_open.
    import re as _re9
    for _src, _nm in ((_vc, "verify_console"), (_rc, "ready_check")):
        _code = "\n".join(l for l in _src.splitlines() if not l.lstrip().startswith("#"))
        _code = _re9.sub('"[^"\\n]*"', '""', _code)
        _code = _re9.sub("'[^'\\n]*'", "''", _code)
        ok("9090" not in _code, "%s never TCP-probes GoldHEN's loader on :9090" % _nm,
           "a bare connect kills it and only the owner can switch it back on")

    # ================= THE PAYLOAD-MANAGER COPY, ONE RULE FOR BOTH LANES ======================
    # With a companion awake, send_ps5() writes /data/pldmgr/payloads/<file minus .elf>/<file> -
    # the owner's own filename - and install_ours() writes the same path for ours. The console's
    # own download lane wrote only into /data/pkg-mutant-shop/payloads, where Payload Manager
    # never looks, so an ELF taken with no PC on never replaced the entry the owner taps.
    #
    # THE TRAP THIS GUARDS. /loadpayload resolves BY BASENAME against Payload Manager's registry,
    # so two names for one payload is two entries in the owner's list. The companion's rule and a
    # stem-based rule disagree for five of the eight PS5 payloads (ftpsrv-ps5 vs ftpsrv,
    # pldmgr_v0.5.2 vs pldmgr, OnionHEN vs onionhen, webkit-autoloader-installer_v0.6.1 vs the
    # bare name, PKG-MUTANT-SHOP vs pkg-mutant-shop). So this does not check that a line was
    # typed: it RUNS the page's own choice of name and compares the resulting path with
    # ps5_payload_dest()'s, for every payload in the catalogue.
    # (An offer has no file yet, so there is no catalogue filename to compare; a placed file is
    # never handed to a payload manager at all. Both are covered where they belong.)
    # REWRITTEN 4.0.0: the page's choice is phbConsoleGet's, which takes an entry's one name (`file_as`) before the file's.
    _pmjs = ("var CAT=" + _json4.dumps([i for i in items if i.get("kind") == "payload"
                                        and not i.get("offer") and i.get("shape") != "file"])
             + ";\n"
             "var out=[];\n"
             "CAT.forEach(function(it){\n"
             "  var isPayload=(it.kind===\"payload\");\n"
             "  var pmname=\"\";\n"
             "  if(isPayload){\n"
             "    var _pf=String(it.file_as||it.file||\"\");\n"
             "    if(_pf && _pf.indexOf(\"/\")<0 && _pf.indexOf(\"\\\\\")<0 && _pf.indexOf(\"..\")<0 &&\n"
             "       _pf.toLowerCase().slice(-4)===\".elf\") pmname=_pf;\n"
             "  }\n"
             "  out.push({id:it.id, platform:it.platform, pm:pmname});\n"
             "});\n"
             "console.log(JSON.stringify(out));\n")
    _fpm = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fpm.write(_pmjs)
    _fpm.close()
    try:
        _pr = _sub4.run(["node", _fpm.name], capture_output=True, text=True, timeout=60)
        _pmrows = _json4.loads(_pr.stdout) if _pr.returncode == 0 else None
    except Exception:
        _pmrows = None
    finally:
        try:
            os.unlink(_fpm.name)
        except Exception:
            pass
    ok(bool(_pmrows), "the page's Payload Manager name runs clean",
       (_pr.stderr or "")[:200] if _pmrows is None else "")
    if _pmrows:
        _bysrc = {(i.get("platform"), i.get("id")): i for i in items
                  if i.get("kind") == "payload"}
        for _r in _pmrows:
            _it = _bysrc.get((_r["platform"], _r["id"])) or {}
            if _r["platform"] == "PS4" and str(_it.get("file") or "").lower().endswith(".bin"):
                continue                             # (a raw PS4 payload: no Payload Manager there, and no name for one)
            ok(bool(_r["pm"]), "%s/%s tells the console a Payload Manager name"
               % (_r["platform"], _r["id"]), _r["pm"])
            if not _r["pm"]:
                continue
            # The two sides, asked the same question. P.ps5_payload_dest builds the
            # path the companion writes; the page sends only the filename and the console builds
            # the same shape from it, so comparing the filename IS comparing the path.
            _want = P.ps5_payload_dest(_it)
            ok(_want.endswith("/" + _r["pm"]) and ("/" + _r["pm"][:-4] + "/") in _want,
               "...and it is the same name the companion uses, so there is one entry not two",
               "%s vs %s" % (_r["pm"], _want))
    # AND BOTH CONSOLES TAKE IT. A parameter the page sends and the ELF ignores is a silent
    # no-op, which is exactly the shape of the bug being fixed.
    ok('"pm"' in _ps5c and "pm_file" in _ps5c, "the PS5 reads the pm parameter onto the job")
    ok('"pm"' in _ps4c and "pm_file" in _ps4c, "the PS4 reads it too")
    # THE WHOLE DECISION AGAIN. "the call is in the file" stayed green under `if (0 && ...)`,
    # which is the same trap the PS4 line above was caught by. The guard is the part that
    # would be disabled, so the guard is the part that has to be asserted.
    # ALL THREE LANES UNDER ONE NAME. Run is called with name=<the catalogue file> and used it
    # only to find a stem, so /data/pldmgr/payloads holds ftpsrv AND ftpsrv-ps5 for one payload -
    # measured on the owner console, with four spellings of the WebKit installer beside it.
    # (3.99.5: each call site names the slot file from the page's name and loads it through
    # pl_load_guarded - the B4 guard and the A5 record - so the name is taken in one line and used
    # by the load right after it. Both lines are pinned as they stand: a site that took the name and
    # then loaded something else would pass a count of the first line alone.)
    _lines = _ps5c.split(chr(10))
    _named = [i for i, ln in enumerate(_lines)
              if ln.strip() == 'snprintf(pmn, sizeof(pmn), "%s", wpm[0] ? wpm : "");']
    _used = [i for i in _named
             if any("pl_load_guarded(" in ln and ", pmn, full, sizeof(full), &staged, &why);" in ln
                    for ln in _lines[i + 1:i + 4])]
    ok(len(_named) == 3 and _used == _named,
       "Run stages under the name the page asked with, at all three of its call sites",
       "/loadpayload resolves by basename, so a second name is a second entry: %r"
       % [(i, i in _used) for i in _named])
    # THE WHOLE DECISION, guard included, AFTER the delivery: the stage of a .elf, checked against
    # the sha just named, only once the file is in place (never from the .part).
    # REWRITTEN 4.0.0: D2's one choke point (pb_stage_keep_ran) takes the other project's name back
    # and its refusal is reported in the step, so the call grew arguments and its result is kept.
    # The pin is the call's head - the .elf guard, the final path `to` (never the .part), the sha
    # just named - found once, after the delivery.
    _stage_rx = re.compile(r'path_ext_is\(pmn, "\.elf"\)\s*(?:&&|\?)\s*'
                           r'pb_stage_keep_ran\(to, pmn, fsha\[0\] \? fsha : NULL, staged, '
                           r'sizeof\(staged\)')
    _dl5 = _ps5c.find('ilog("fetch: delivered %s", to);')
    _st5m = list(_stage_rx.finditer(_ps5c))
    _st5 = _st5m[0].start() if _st5m else -1
    ok(_dl5 >= 0 and _st5 > _dl5 and _st5 - _dl5 < 3000 and len(_st5m) == 1,
       "...and the PS5 stages it after the file is in place, not from the .part",
       "a half-written image in that folder is an ELF Payload Manager would run")
    # THE WHOLE DECISION, guard included. "the call is in the file" survived `if (0 && ...)`
    # when this was perturbed - a disabled call keeps its text, which is a trap this project has
    # already been caught by once. Running the ELF is the only stronger test, and the hardware
    # check for it is that the file appears in /data/payloads after an update.
    # REWRITTEN 4.0.0: D2 keeps the result to say whose copy was kept (P4_ERR_OTHER_PROJECT), so
    # the call is an assignment now; the pin is the guard and the call's head, once, after delivery.
    _pub4_rx = re.compile(r'    if \(pmf\[0\]\) \{\s*char pstem\[128\];\s*'
                          r'p4_stem\(pmf, pstem, sizeof\(pstem\)\);\s*'
                          r'(?:int \w+ = |if \()p4_publish_keep_ran\(final, pmf, '
                          r'fsha\[0\] \? fsha : NULL, pstem, 0\)')
    _dl4 = _ps4c.find('ilog("fetch: delivered %s", final);')
    _pb4m = list(_pub4_rx.finditer(_ps4c))
    _pb4 = _pb4m[0].start() if _pb4m else -1
    ok(_dl4 >= 0 and _pb4 > _dl4 and _pb4 - _dl4 < 1500 and len(_pb4m) == 1,
       "...and the PS4 publishes it into GoldHEN's folder the same way",
       "guarded on the page having named one, and on nothing else")
    ok("pb_sidecar_if_absent" in _ps5c,
       "...and writes the metadata file when there is none, so the folder is listed",
       "never over one that exists - it is Payload Manager's own")
    # ONE COPY ROUTINE, so the Run lane and the download lane cannot drift apart.
    # rindex, not index: the FORWARD DECLARATION of this function comes first in the file and
    # slicing from it spans every byte in between, write loops included.
    _sfp = _ps5c[_ps5c.rindex("static int pb_stage_for_pldmgr(const char *name, char *out,"):]
    _sfp = _sfp[:_sfp.index("#define PM_LIST_MAX")]
    # REWRITTEN 4.0.0: the D2 choke point's extra arguments (the other project, the flags) follow
    # the five that say what is copied where; the Run lane never passes replace_other.
    ok(re.search(r"return pb_stage_keep_ran\(src, pmn, NULL, out, outsz[,)]", _sfp)
       and "open(part" not in _sfp,
       "the Run lane and the download lane share one copy routine",
       "pb_stage_for_pldmgr delegates and carries no write loop of its own")

    # ================= THE DUPLICATE: COUNTED, REPORTED, AND CLEARABLE =========================
    # MEASURED on the owner's PS5: PPSA99008 as a .ffpfsc in /data/homebrew and as a folder app in
    # /mnt/ext1/homebrew, with the backup service logging "Duplicate PPSA99008 ignored" and this
    # app showing an ordinary card. attach_backups walked every root for every title and threw the
    # second hit away at the line that said "first root wins".
    ok("rows[i].copies++" in _ps5c and 'if (rows[i].has_backup) {' in _ps5c,
       "attach_backups counts the copies instead of stopping at the first",
       "it is already standing on the second one when it finds it")
    ok('\\"copies\\":%d' in _ps5c and '\\"other_path\\"' in _ps5c,
       "...and the library row says so when there is more than one")
    # The whole ternary, for the same reason as above: the fragment alone stayed green under
    # perturbation. The real check is on hardware - the duplicated title's card must report its
    # actual size rather than 64 KB.
    # 3.99.4 caches the walk per folder (tree_bytes_cached, keyed by the folder's mtime and inode);
    # what is measured is still the tree.
    ok("rows[i].backup_size = rows[i].backup_dir ? tree_bytes(rows[i].backup, 0)" in _ps5c
       or "rows[i].backup_size = rows[i].backup_dir ? tree_bytes_cached(rows[i].backup)" in _ps5c,
       "a folder app reports what is inside it, not the directory's own st_size",
       "all seven on the console reported 65536 bytes - ProsperoEden is 109.5 MB over 67 files")
    ok('snprintf(bfmt, sizeof(bfmt), "folder")' in _ps5c,
       "...and says it is a folder rather than calling itself an ffpfsc container")
    # THE CLEAR IS ITS OWN VERB, and it must not be the delete. Since 3.98.0 delete-backup removes
    # EVERY copy on purpose; on the measured case that is the owner's installed 109.5 MB emulator
    # first and the 26 MB container second, leaving them with nothing.
    ok("/api/game/dedupe" in _ps5c, "there is a verb that clears a duplicate")
    _exact = _ps5c[_ps5c.index('"/api/engine/fetch", "/api/tile/install"'):]
    _exact = _exact[:_exact.index("NULL")]
    ok('"/api/game/dedupe"' in _exact,
       "...and it is Sec-Fetch-gated like every other route that removes files",
       "a route left out of that table is reachable from any page on the network")
    _dd = _ps5c[_ps5c.index('if (!strcmp(path, "/api/game/dedupe"))'):]
    _dd = _dd[:_dd.index('if (!strcmp(path, "/api/game/delete-backup"))')]
    # The invariant as a property: the count is taken again INSIDE the removal loop, and the loop
    # stops at one rather than at zero. A count taken once at the top would pass a text check and
    # still remove the last copy if the first removal raced something else.
    # REWRITTEN 4.0.0: the work is title_keep_only's, which the route and the archive job share, so it is read
    # there (and run by tools/test_one_copy.py).
    ok("title_keep_only(tid, keep, 0, &k1)" in _dd, "the route leaves what goes to the one function that decides it")
    _ko = _ps5c[_ps5c.index("static int title_keep_only("):]
    _ko = _ko[:_ko.index("\n}\n")]
    _loop = _ko[_ko.index("for (int round = 0"):]
    ok("title_copies(tid, own, now, 12)" in _loop and "if (nn < 2) break;" in _loop and
       "return own ? app_folders_for_tid(tid, out, max) : find_backups_for_tid(tid, out, max);" in _ps5c,
       "it re-counts before every removal and stops at one, never at zero")
    ok("remove_tree" in _ko and "unlink(" in _ko,
       "...and removes a folder app with the bounded delete that refuses to leave a watch folder")
    ok("that is not one of the copies this" in _dd and "return KEEP_ONE_NOT_FOUND;" in _ko,
       "a `keep` the caller invented is refused",
       "only one of the paths our own scan just produced")
    ok("if (title_runs(tid)) return KEEP_ONE_RUNS;" in _ko and "running_game(" in
       _ps5c[_ps5c.index("static int title_runs("):_ps5c.index("static int title_keep_only(")],
       "...and a running game is refused, as the delete already does")
    # The enumerator must not return early, which is the whole difference from find_backup_for_tid.
    _fb = _ps5c[_ps5c.index("static int find_backups_for_tid("):]
    _fb = _fb[:_fb.index("\nstatic int under_homebrew_root(")]
    ok("return 1;" not in _fb and "n++;" in _fb,
       "find_backups_for_tid enumerates rather than answering with the first hit")
    ok("S_ISLNK(cst.st_mode)) continue;" in _fb,
       "...with the same symlink rule as the lane it was split from",
       "a link inside a watch folder must be unlinked as a link, never followed")

    # ================= THE GAME PANEL ASKS FOR THE COVER, NOT THE ORIGINAL =====================
    # MEASURED over the owner's library on the console: the originals are 339,911 bytes on average
    # against 32,442 for the card-sized cover, 25.15 MB against 2.40 MB across the 74 titles that
    # have art, and about a megabyte of decoded RGBA each - to fill a box .art draws at 160x160.
    _od = _jsfn(_uiL, "openDrawer")
    ok("new Image()" not in _od,
       "the panel does not preload the full-size original behind the cover it already has",
       "a 320px source in a 160px box is already 2x")
    ok('im.setAttribute("data-full",full)' in _od,
       "...but it still records it, because artFail steps up to it when a cover genuinely 404s")
    ok("_bannerSame" in _od and "db.getAttribute(\"data-tid\")" in _od,
       "a repaint for the same title rebuilds nothing",
       "openDrawer(g,true) is called by the console picker, the mods tab, a language change "
       "and a library refresh")
    # THE BELT FROM 3.98.3 WAS REACHING THE PANEL. img.art is also the banner's foreground image,
    # so an unscoped sweep rewrote it six seconds after it opened and left .artbg - a class that
    # selector cannot match - on a different file from .art.
    ok("'#grid img.art[src*=\"/icon/\"]'" in _uiL,
       "the /icon -> /thumb belt is scoped to the grid it was written for")
    # AND NOTHING ASKS FOR ART THIS LANE CANNOT HAVE. 50 of 124 rows on the owner's console claim
    # has_icon with their picture at a PC address; on the console-alone lane that is three requests
    # per card that 404 and initials anyway.
    _hasart = _jsfn(_uiL, "hasArt")
    ok("g.console_icon===false" in _hasart and "state.onConsole" in _hasart,
       "a row the console has no icon for is not asked for three times",
       "about 150 pointless 404s a library browse, each one on the single accept loop")
    ok('\\"console_icon\\":%s' in _ps5c and "icon_exists(tid) ? " in _ps5c,
       "...and the console is the side that says so, from its own files")

    # ================= A PROJECT THAT PUBLISHES SOMEWHERE OTHER THAN GITHUB ====================
    # FPKGi's builds come from pkg-zone, per console. The cache key is the one string all three
    # sides use, and a disagreement about its spelling would mean the page asked about something
    # the console never checked - silently, because the console answers 200 {} to anything it does
    # not recognise.
    _skjs = (_jsfn(_uiL, "phbSourceKey") + "\n"
             "var IT=" + _json4.dumps([
                 {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337",
                  "source_match": "/download/ps5/PKGI13337/"},
                 {"platform": "PS4", "source_index": "https://pkg-zone.com/details/PKGI13337",
                  "source_match": "/download/ps4/PKGI13337/"},
                 {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337"},
                 {"platform": "PS5", "source_match": "/download/ps5/PKGI13337/"},
                 {"platform": "PS5", "source_index": "ftp://pkg-zone.com/x",
                  "source_match": "/download/ps5/PKGI13337/"},
                 {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337",
                  "source_match": "/download/../etc/"},
             ]) + ";\n"
             "console.log(JSON.stringify(IT.map(phbSourceKey)));\n")
    _fsk = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fsk.write(_skjs)
    _fsk.close()
    try:
        _sr = _sub4.run(["node", _fsk.name], capture_output=True, text=True, timeout=60)
        _skeys = _json4.loads(_sr.stdout) if _sr.returncode == 0 else None
    except Exception:
        _skeys = None
    finally:
        try:
            os.unlink(_fsk.name)
        except Exception:
            pass
    ok(bool(_skeys), "phbSourceKey runs clean", (_sr.stderr or "")[:200] if not _skeys else "")
    if _skeys:
        _pykeys = [P.source_key(i) for i in [
            {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337",
             "source_match": "/download/ps5/PKGI13337/"},
            {"platform": "PS4", "source_index": "https://pkg-zone.com/details/PKGI13337",
             "source_match": "/download/ps4/PKGI13337/"},
            {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337"},
            {"platform": "PS5", "source_match": "/download/ps5/PKGI13337/"},
            {"platform": "PS5", "source_index": "ftp://pkg-zone.com/x",
             "source_match": "/download/ps5/PKGI13337/"},
            {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337",
             "source_match": "/download/../etc/"},
        ]]
        ok(_skeys == _pykeys,
           "the page and the companion spell the source key identically",
           "page %r / pc %r" % (_skeys, _pykeys))
        ok(_skeys[0] and _skeys[1] and _skeys[0] != _skeys[1],
           "...and the two consoles' builds are two different questions",
           "pkg-zone publishes them behind separate links")
        ok(_skeys[2] == "" and _skeys[3] == "",
           "half a source is no source", "the lane would skip GitHub and have nothing to address")
        ok(_skeys[4] == "" and _skeys[5] == "",
           "...and neither a non-http page nor a traversing pattern is one either")
    # THE CONSOLE SPLITS THE SAME STRING. A separator or prefix that drifted here would make every
    # direct check read as a GitHub project named "direct:https:".
    ok('strncmp(key, "direct:", 7)' in _ps5c and "strchr(key + 7, '|')" in _ps5c,
       "the console splits that key on the same prefix and separator")
    ok("direct_key_split(repo, didx" in _ps5c,
       "...and the upstream worker branches on it, so the page needs no second protocol",
       "same queue, same cache, same six hours, same pending reply")
    ok('if(direct) return {ok:false,error:t("phb_src_unread")};' in _uiL,
       "a direct source never falls through to the GitHub fallback",
       "api.github.com/repos/direct:https://... is not a question, and that host sends no CORS "
       "header a browser could use anyway")
    # ONE ENTRY, TWO CONSOLES, TWO LINKS. The worked example used to be FPKGi, which is no longer
    # in the catalogue (the owner had it removed in 3.99.1 - it is a store front for game lists we
    # do not ship, and its own links were usually down). Itemzflow is the same shape and is still
    # here: one curated entry keyed by a title id both consoles share, published on pkg-zone behind
    # a separate link per console, on separate version numbers.
    _fp = [i for i in items if i.get("id") == "ITEM00001"]
    ok(len(_fp) == 2, "a one-entry-two-consoles item is catalogued for both",
       "%d row(s)" % len(_fp))
    for _i in _fp:
        ok((_i.get("source_match") or "").lower() == "/download/%s/item00001/"
           % str(_i.get("platform")).lower(),
           "...and each row carries its own console's download link", _i.get("source_match"))
        ok(bool(_i.get("version")),
           "...and the version it holds", "%s %r" % (_i.get("platform"), _i.get("version")))
    # ...AND NOTHING THE OWNER ASKED TO BE REMOVED COMES BACK. The files are still in their folder
    # - removing an entry must not delete anything - so the scan would catalogue them again under
    # their title id if the ignore list did not exist.
    ok(not [i for i in items if str(i.get("title_id") or "").upper() == "PKGI13337"
            or "fpkgi" in str(i.get("title") or "").lower()],
       "an ignored title is in no catalogue row, however the folder is filled",
       ", ".join(sorted(str(i.get("id")) for i in items
                        if str(i.get("title_id") or "").upper() == "PKGI13337")))
    # AND THE RULE IS NARROW. "Prefer the filename" was this fix's first cut and it read
    # "PS4-Xplorer 2.0 (LAPY20009) - 2.08.pkg" as version 2.0, because the first number in that
    # name is part of the PRODUCT name. The filename wins only when it is strictly NEWER, which
    # is the one case where param.sfo is proven stale.
    ok(P._pkg_version("PS4-Xplorer 2.0 (LAPY20009) - 2.08.pkg",
                                   {"app_ver": "02.08"}) == ("02.08", ""),
       "a filename number LOWER than param.sfo's is an incidental match, not a version")
    ok(P._pkg_version("SomeApp_v1.10.0-release.pkg",
                                   {"app_ver": "01.00"}) == ("1.10.0", "name"),
       "...and a filename number higher than it proves param.sfo stale")
    ok(P._pkg_version("DolphinPS4-v04.04.pkg",
                                   {"app_ver": "04.04"}) == ("04.04", ""),
       "...and two that agree change nothing")
    ok(P._pkg_version("InternetBrowser-PS5M.pkg", {}) == ("", ""),
       "...and a package that states no version anywhere still states none")

    # ================= THE TLS LANE SAYS THE SAME THING ON BOTH CONSOLES ======================
    # MEASURED at 3.98.3, both consoles, same question: the PS5 answered GoldHEN/GoldHEN's release
    # in twelve seconds and the PS4 answered send=0x8095f006 - the unknown-CA code in the libSsl
    # verification family, which means the handshake happened and the chain was refused. The lane
    # has always INTENDED not to verify (its SSL callback's whole body is `return 0`, with the
    # release's own sha256 as the compensating control), and one way of saying so was not enough.
    _gl = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h"),
                  encoding="utf-8").read()
    for _src, _nm in ((_ps5c, "PS5"), (_gl, "PS4")):
        ok(_src.count("tls_relax(httpctx, tmpl") == 2,
           "%s: both HTTPS primitives relax verification the same way" % _nm,
           "the check and the download, so one cannot work while the other fails")
        # INSIDE tls_relax, not merely somewhere in the file. The PS5 also carries
        # sceHttpsDisableOption(tmpl, 0x3F) in the eight-mode diagnostics probe behind
        # allow-diagnostics, so "it is in the file" was satisfied by a function nothing in the
        # product calls - the shipping lane could have lost the call entirely and this stayed
        # green. Perturbation found it.
        _tr = _src[_src.index("static void tls_relax("):]
        _tr = _tr[:_tr.index("\n}\n") + 2]
        ok("sceHttpsDisableOption(tmpl, 0x3F)" in _tr,
           "%s: ...the whole verification family, not just the first flag" % _nm,
           "server-verify 0x01 alone leaves four checks that fail identically")
        ok("sceHttpsLoadCert(httpctx, 0, NULL, NULL, NULL)" in _tr,
           "%s: ...and the console's own certificate store is loaded" % _nm)
        ok("pms_ssl_accept_cb" in _tr,
           "%s: ...and the callback that was already there stays" % _nm)
        ok(_src.count("pthread_mutex_lock(&g_tls_lock)") == 2
           and _src.count("pthread_mutex_unlock(&g_tls_lock)") == 2,
           "%s: one TLS stack in the process at a time" % _nm,
           "a second sceNet/sceSsl/sceHttp triple fails on every host - measured, net=3000 "
           "ssl=4 http=260")
        ok(_src.count("0x8095F000u") == 2,
           "%s: both failure paths name a refused certificate rather than printing a code" % _nm,
           "the download macro had neither sentence, so the one that says what to do existed "
           "only on the check side")
        ok(_src.count("could not look up the address") == 2,
           "%s: ...and both name the resolver failure that has a cure" % _nm)

    # ---- AND THE CONSOLE SAYS WHETHER IT CAN FETCH ANYTHING AT ALL ---------------------------
    # MEASURED on the owner's PS4 at 3.98.4, after the hardening above and with the net and SSL
    # sysmodules loaded and sceNetInit() returning 0: every https attempt answers 0x8095f006,
    # sceHttpsLoadCert included - a call that makes no connection whatsoever - and
    # sceHttpsDisableOption answers 0x8043506b, libHttp's own "not initialised". That console
    # cannot do TLS, and the useful thing is to SAY so: before this, pressing Update there read
    # "Working..." for the length of a handshake and then showed a transport code, once per
    # payload, every time.
    for _src, _nm in ((_ps5c, "PS5"), (_gl, "PS4")):
        ok("static volatile int g_tls_state;" in _src,
           "%s: the process remembers whether its TLS works" % _nm)
        # THE VERDICT COMES FROM A STATUS CODE, NOT FROM SUCCESS. A 404 or a rate limit proves the
        # transport worked; treating those as failure would send a PS5 owner looking for a PC.
        ok(_src.count("tls_verdict(1)") == 3 and _src.count("tls_verdict(0)") == 2,
           "%s: ...set the moment the far end answers, and only cleared when nothing did" % _nm,
           "three places can prove it works, two can prove it did not")
    # (Its literal may continue with the next field: 3.99.5 builds the reply in a heap buffer.)
    ok('\\"tls\\":\\"%s\\"' in _ps5c and '\\"tls\\":\\"%s\\"' in _ps4c,
       "both consoles report it in /api/payloads")
    for _src, _nm in ((_ps5c, "PS5"), (_ps4c, "PS4")):
        ok('g_tls_state > 0 ? "ok" : (g_tls_state < 0 ? "failed" : "unknown")' in _src,
           "%s: ...as three states, because two would be a lie" % _nm,
           "a freshly loaded payload has tried nothing, and that is not a failure")
    _canf = _jsfn(_uiL, "phbConsoleCanFetch")
    ok('PHB.tls==="failed"' in _canf and "PHB.onConsole" in _canf,
       "the page only believes it on the lane it is about, and only when the console has tried")
    ok("phbConsoleCanFetch()" in _jsfn(_uiL, "phbConsoleGet"),
       "...and a download refuses before the press rather than after the handshake")
    ok('PHB.tls=(typeof r.tls==="string")?r.tls:""' in _uiL,
       "...read from the reply, with an older console's silence meaning 'do not know'")
    # Since 3.99.4 English is in the page and every other language is web/lang/<code>.js.
    _ldir = os.path.join(ROOT, "web", "lang")
    _lf = [f for f in os.listdir(_ldir) if f.endswith(".js")] if os.path.isdir(_ldir) else []
    _have = sum(1 for f in _lf if "phb_no_tls:" in io.open(os.path.join(_ldir, f), encoding="utf-8").read())
    ok("phb_no_tls" in _uiL and _uiL.count("phb_no_tls:") == 1 and _have == len(_lf) and _lf,
       "...and the sentence exists in every language",
       "page %d, %d of %d language files" % (_uiL.count("phb_no_tls:"), _have, len(_lf)))

    # ---- 4.0.0: test isolation (C0.2), the read-only folder (C7), project identity (D2) ----
    w0_checks(P)
    # ---- 4.0.0: packages through pkg_meta (A10), the merged folder (C7), every drive (C5), Game Mods (F6)
    w2a_checks(P)
    # ---- 4.0.0: the catalogue's new lanes, and the catalogue itself ------------------------------
    lane_checks(P)
    catalogue_checks()
    # ---- 4.0.0: nothing the user has disappears ------------------------------------------------
    keep_checks(P)
    _wave_label_check()
    # ---- 4.0.0: "Add a file from this device" (F6, POST /api/payloads/add) ----------------------
    import server as _SA
    add_checks(_SA)

    ok(_cfg_stamp(REAL_CFG) == _REAL_BEFORE,
       "the owner's companion/config.json was not touched (same bytes, same mtime)")
    ok(not os.path.exists(os.environ["PMS_CONFIG"]),
       "...and nothing was saved at all: no cfg here was read from a file", os.environ["PMS_CONFIG"])
    shutil.rmtree(_CFG_DIR, ignore_errors=True)
    if fails:
        print("test_payloads: FAIL")
        for f in fails:
            print("   %s" % f)
        return 1
    print("test_payloads: OK (%d checks, %d catalogue entries)" % (n, len(items)))
    return 0


if __name__ == "__main__":
    if "--perturb-w0" in sys.argv[1:]:
        sys.exit(perturb_w0())
    if "--perturb-folders" in sys.argv[1:] or "--perturb-w2a" in sys.argv[1:]:
        sys.exit(perturb_w2a())
    if "--perturb-add" in sys.argv[1:]:
        sys.exit(perturb_add())
    if "--perturb-lanes" in sys.argv[1:]:
        sys.exit(perturb_lanes())
    if "--perturb-keep" in sys.argv[1:]:
        sys.exit(perturb_keep())
    sys.exit(main())
