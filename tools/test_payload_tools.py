# -*- coding: utf-8 -*-
# PERTURBED: gen_payload_catalog does not look at `retired` -> curated: a retired entry names another payload of its stem and console that stands, what its own bytes are told by, and is neither offered nor carried (control: the real one is)
# PERTURBED: test_marker_drift asks for a retired project's release -> drift: every payload with a marker and an upstream is asked, on the consoles that get it - the bundled ones that name no console too, and never a local_only, a source-only or a retired one
# PERTURBED: gen_payload_catalog asks its own 3.99.5 folder literal instead of the resolver -> resolver: gen_payload_catalog reads the folder payloads.default_source_root() names, resolver: no tool spells a payloads folder of its own, resolver: gen_payload_catalog follows PMS_PAYLOAD_SRC through the resolver
# PERTURBED: sync_payload_bins asks its own 3.99.5 folder literal instead of the resolver -> resolver: sync_payload_bins reads the folder payloads.default_source_root() names, resolver: no tool spells a payloads folder of its own, resolver: sync_payload_bins follows PMS_PAYLOAD_SRC through the resolver
# PERTURBED: sync_seed asks its own 3.99.5 folder literal instead of the resolver -> resolver: sync_seed reads the folder payloads.default_source_root() names, resolver: no tool spells a payloads folder of its own, resolver: sync_seed follows PMS_PAYLOAD_SRC through the resolver
# PERTURBED: gen_payload_catalog no longer prints the folder it read -> printed: gen_payload_catalog says which folder it read, and why
# PERTURBED: sync_payload_bins no longer prints the folder it read -> printed: sync_payload_bins says which folder it read, and why
# PERTURBED: sync_seed no longer prints the folder it read -> printed: sync_seed says which folder it read, and why
# PERTURBED: gen_payload_catalog's missing-folder failure removed (build's bare SystemExit answers) -> silent: gen_payload_catalog without its folder fails and says what to do (check and write)
# PERTURBED: gen_payload_catalog's empty-catalogue refusal removed -> silent: gen_payload_catalog refuses a folder that holds nothing (no empty catalogue written, --check says why)
# PERTURBED: describe_diff names nothing -> gen: a stale --check names the item and the field that changed
# PERTURBED: our own build's checksum follows every build again -> gen: our own rows keep their sha256 and size at one version, every other row and a new version do not
# PERTURBED: gen_payload_catalog writes the folder's own name into source_name -> identity: gen_payload_catalog makes the same catalogue byte for byte from the 3.99.5 folder and the merged Mutant Shop tree
# PERTURBED: sync_payload_bins walks the whole folder instead of Payloads\<console> -> identity: sync_payload_bins copies and writes the same files from the 3.99.5 folder and the merged tree (Games and Game Mods untouched)
# PERTURBED: sync_payload_bins' missing-folder failure removed (the old "no payloads to copy" pass) -> silent: sync_payload_bins --check fails without the folder the catalogue came from, silent: sync_payload_bins writes nothing without the folder the catalogue came from
# PERTURBED: sync_seed's missing-folder failure removed -> silent: sync_seed --check fails without the folder the catalogue came from, silent: sync_seed removes nothing from the store without the folder
# PERTURBED: sync_seed's per-file MISSING removed (a held seed file that is gone reads "absent") -> silent: sync_seed fails when a file the catalogue says the folder holds is gone
# PERTURBED: sync_seed answers every failure with 'Run it without --check' again -> seed: a file gone from the folder is not answered with 'Run it without --check' (it cannot put that right)
# PERTURBED: doctor scans with rename=True again (lib.scan()) -> doctor: a doctor run lists the library and renames nothing, doctor: every library scan in doctor.py passes rename=False
# PERTURBED: this test's docstring names the resolver's order by a workflow step again -> voice: no workflow step and no person in the five tools or this test
# PERTURBED: sync_payload_bins names a person in its stale-copy failure again -> voice: no workflow step and no person in the five tools or this test
# PERTURBED: gen_payload_catalog's refusals are never asked -> curated: what is refused is written nowhere and passes no --check, every line of it said
# PERTURBED: refusals takes a local_only entry whose repo is not null -> curated: a local_only entry with a bundled, a repo that is not null or a source_index is refused
# PERTURBED: refusals reads an empty repo as none -> curated: a local_only entry with a bundled, a repo that is not null or a source_index is refused
# PERTURBED: refusals takes a game payload with a top-level title_id -> curated: a game item that claims the title id of a game is refused - a payload with any top-level title_id, an app whose own id is one of its game's
# PERTURBED: refusals does not look at an app's own id -> curated: a game item that claims the title id of a game is refused - a payload with any top-level title_id, an app whose own id is one of its game's
# PERTURBED: a ',' in a pack's folder is let through (the console reads the map as 'KEY:/path,KEY:/path') -> curated: a data pack's folder that the consoles' rule refuses is refused, with the rule's own name
# PERTURBED: a pack map of any length -> curated: a data pack's folder that the consoles' rule refuses is refused, with the rule's own name
# PERTURBED: protected_folders leaves out rom_homes -> curated: a pack folder that is, or holds, an entry's data folder, app root or games folder is refused (protected)
# PERTURBED: protected_folders leaves out app_root -> curated: a pack folder that is, or holds, an entry's data folder, app root or games folder is refused (protected)
# PERTURBED: a pack inside a folder this app or Payload Manager owns is let through -> curated: a pack folder that is inside /data/homebrew, /data/pkg-mutant-shop or /data/pldmgr is refused (ours); one whose name only starts alike is not (control)
# PERTURBED: a pack inside another pack's folder is let through -> curated: a pack folder inside, around or equal to another entry's pack folder is refused (nested); a sibling whose name only starts alike is not (control)
# PERTURBED: a pack beside another whose name only starts alike is refused -> curated: a pack folder inside, around or equal to another entry's pack folder is refused (nested); a sibling whose name only starts alike is not (control)
# PERTURBED: what an entry requires is never asked -> curated: a `requires` that names no other payload of that console which can be started by itself is refused, at the top of an entry as in its game block (control: OnionHEN's kstuff and Leonida Menu's debugger)
# PERTURBED: one that requires another one itself may be required -> curated: a `requires` that names no other payload of that console which can be started by itself is refused, at the top of an entry as in its game block (control: OnionHEN's kstuff and Leonida Menu's debugger)
# PERTURBED: only an entry's own requires is asked, not its game block's -> curated: a `requires` that names no other payload of that console which can be started by itself is refused, at the top of an entry as in its game block (control: OnionHEN's kstuff and Leonida Menu's debugger)
# PERTURBED: lost_fields is never asked -> fields: a catalogue that lost a field is never written and passes no --check
# PERTURBED: lost_fields only looks for a field that is missing -> fields: a field left behind, or changed on the way, is named with its row
# PERTURBED: entry_key does not find an offer -> fields: a scanned row and an offer are traced to the entry they were made from, fields: a field left behind, or changed on the way, is named with its row
# PERTURBED: FIELDS_400 forgets confirm_note -> fields: curated.json uses every field the generator follows (control)
# PERTURBED: any word may stand in stays -> curated: a `stays` no reader knows, or "game" on an item of no game, is refused - and so is a process name Payload Manager cannot show, or everybody's (payload)
# PERTURBED: any word may stand in game.resident -> curated: a game item that goes on when its game is closed says `resident`: true - never an app, and never beside `stays` "game", which says that it ends with it
# PERTURBED: ...and beside stays "game", which says the opposite -> curated: a game item that goes on when its game is closed says `resident`: true - never an app, and never beside `stays` "game", which says that it ends with it
# PERTURBED: a blurb of any length (4.0.3) -> curated: a tooltip says a blurb of 1 to 110 characters and a must of up to 90, with no path, web address, port or raw code, and an entry with a long needs has a must (4.0.3)
# PERTURBED: a console path in a tip is let through (4.0.3) -> curated: a tooltip says a blurb of 1 to 110 characters and a must of up to 90, with no path, web address, port or raw code, and an entry with a long needs has a must (4.0.3)
# PERTURBED: a long needs may stand without a must (4.0.3) -> curated: a tooltip says a blurb of 1 to 110 characters and a must of up to 90, with no path, web address, port or raw code, and an entry with a long needs has a must (4.0.3)
# PERTURBED: the tooltip gate is never asked (4.0.3) -> curated: a tooltip says a blurb of 1 to 110 characters and a must of up to 90, with no path, web address, port or raw code, and an entry with a long needs has a must (4.0.3)
# PERTURBED: a confirm_note is not read for a path (4.0.4) -> curated: the question a press asks (confirm_note) holds no path, web address, port or raw code (4.0.4)
# PERTURBED: fw_upto may be any word (4.0.3) -> curated: fw_upto is a version with a number beside fw_range or fw_since, and bundled_in says the exe for a console whose file this app carries (4.0.3)
# PERTURBED: bundled_in may say anything (4.0.3) -> curated: fw_upto is a version with a number beside fw_range or fw_since, and bundled_in says the exe for a console whose file this app carries (4.0.3)
# PERTURBED: the field check forgets 4.0.3's fields -> fields: 4.0.3's must and fw_upto are on every row of their entry, and a row that lost them is named
# PERTURBED: a process may be called payload -> curated: a `stays` no reader knows, or "game" on an item of no game, is refused - and so is a process name Payload Manager cannot show, or everybody's (payload)
# PERTURBED: a process name of any length -> curated: a `stays` no reader knows, or "game" on an item of no game, is refused - and so is a process name Payload Manager cannot show, or everybody's (payload)
# PERTURBED: the generator ships the whole curated table again -> fields: the generator writes that copy into the catalogue
# PERTURBED: the shipped copy loses every note_*, the one a row carries too -> fields: the shipped copy of the curated table leaves out the _README and the notes no row carries, and nothing else
# PERTURBED: the shipped copy loses ver_re and the sources with the notes -> fields: the shipped copy of the curated table leaves out the _README and the notes no row carries, and nothing else, fields: a rescan with the shipped copy makes the same rows as with curated.json
# PERTURBED: sync_payload_bins reads no bytes for a local_only marker -> local: sync_payload_bins copies no local_only payload, not even one renamed after an embedded payload, and says why
# PERTURBED: test_marker_drift asks an entry only on the console it names (3.99.5) -> drift: every payload with a marker and an upstream is asked, on the consoles that get it - the bundled ones that name no console too, and never a local_only, a source-only or a retired one
# PERTURBED: test_marker_drift asks an entry that names no console on both -> drift: every payload with a marker and an upstream is asked, on the consoles that get it - the bundled ones that name no console too, and never a local_only, a source-only or a retired one
# PERTURBED: test_marker_drift does not ask ver_re -> drift: a release whose version ver_re no longer reads is a drift (the WebKit installer, 0.8.0), drift: our own program carries every marker and is asked for its own and its version only
# PERTURBED: test_marker_drift does not compare the number -> drift: a version inside that is not its release's number is a drift; the same number written another way is not (control)
# PERTURBED: test_marker_drift compares the number as text -> drift: a version inside that is not its release's number is a drift; the same number written another way is not (control)
# PERTURBED: test_marker_drift does not look for the entry's own marker -> drift: a release without its entry's marker is a drift
# PERTURBED: test_marker_drift does not ask whose file it is (3.99.5) -> drift: a release that is identified as another entry, whose marker it carries too, is a drift
# PERTURBED: test_marker_drift takes a file told by a marker's length -> drift: a release only the length of a marker tells from another entry is a drift
# PERTURBED: test_marker_drift judges our own program by every marker -> drift: our own program carries every marker and is asked for its own and its version only
# PERTURBED: test_marker_drift calls an unreachable release a drift -> drift: a release that cannot be read is said and fails nothing
# PERTURBED: test_marker_drift takes whatever is newest (no test-build question) -> drift: a project whose full release has the entry's file while a pre-release is taken is a drift, for an app as for a payload
# PERTURBED: test_marker_drift calls every pre-release a drift -> drift: a project with test builds only, or whose full release has no file of this entry, is taken as it is (control)
# PERTURBED: test_marker_drift asks stable_only of the pre-release fw_upto names (4.0.3) -> drift: the pre-release an entry's fw_upto names was read on purpose and is no drift, however the name is written - a newer one is (4.0.3)
# PERTURBED: test_marker_drift takes any pre-release of an entry with a fw_upto (4.0.3) -> drift: the pre-release an entry's fw_upto names was read on purpose and is no drift, however the name is written - a newer one is (4.0.3)
# PERTURBED: test_marker_drift compares fw_upto as it is written (4.0.3) -> drift: the pre-release an entry's fw_upto names was read on purpose and is no drift, however the name is written - a newer one is (4.0.3)
# PERTURBED: test_marker_drift asks the payloads only whose build they take -> drift: every entry the app downloads is asked whose build it takes, apps too, and never our own, a source-only or a local_only one, drift: a project whose full release has the entry's file while a pre-release is taken is a drift, for an app as for a payload
# PERTURBED: test_marker_drift names a person again -> voice: no workflow step and no person in the five tools or this test
# PERTURBED: refusals forbids every app its own title id in a game item -> curated: the real curated.json passes (VCFG00001 and SwitchLauncher among it; control)
# PERTURBED: FIELDS_400 follows a field no row carries -> fields: every 4.0.0 field of every entry is on every one of its rows
# PERTURBED: test_marker_drift does not read overrides -> drift: two releases that are what the catalogue says are no drift - one of them built from the other, with its marker inside and an overrides edge (control)
# PERTURBED: the generator takes a pack folder three deep -> packs: the table reaches every answer of the rule (control), packs: the generator's rule for a pack's folder is shared/pms_zplan.h's own, case for case, name for name
# PERTURBED: the generator asks the rule with no protected folders -> packs: the table reaches every answer of the rule (control), packs: the generator's rule for a pack's folder is shared/pms_zplan.h's own, case for case, name for name
# PERTURBED: the generator asks the rule without a protected folder's NAME: spelling -> packs: the generator's rule for a pack's folder is shared/pms_zplan.h's own, case for case, name for name
# PERTURBED: the generator takes a longer map than the PS5 server has room for -> packs: the longest map the generator takes is the one the PS5 server has room for (PL_PACK_SPEC_MAX)
# PERTURBED: the generator takes a carried file the repository does not hold -> carried: an entry whose carried file or folder is not in the repository, is another console's, or is not its payload, is refused
# PERTURBED: the generator takes a carried file without its entry's marker -> carried: an entry whose carried file or folder is not in the repository, is another console's, or is not its payload, is refused
# PERTURBED: the generator lets a carried entry name a project -> carried: a carried entry that also names where it is published is refused
# PERTURBED: the generator takes any merge word -> carried: a merge nobody knows, a carried file that is no list of texts, a folder to make outside /data - refused
# PERTURBED: the generator takes any place for a file's earlier one -> carried: an earlier place that is none, a folder beside the file that is a path and lines that are no names are refused
# PERTURBED: the generator takes a path for the folder beside the file -> carried: an earlier place that is none, a folder beside the file that is a path and lines that are no names are refused
# PERTURBED: the generator lists a carried item as the folder's older copy -> carried: the catalogue lists the build this app carries where the folder's is older, and the folder's where that one is newer
# PERTURBED: sync_payload_bins looks for a carried game item under Payloads only -> carried: the folder's copy of a carried game item is the one the builds take, from Game Mods
# PERTURBED: sync_payload_bins copies an older carried build over a later one -> carried: ...but never an older one over it, by its version or - at one version - by the day it was built
# PERTURBED: sync_payload_bins believes a packed copy it finds -> carried: a packed copy that does not unpack to exactly its file is made again, and --check fails on it
# PERTURBED: sync_payload_bins reads a packed row's .z as the payload -> carried: the version and sha256 a console is told of a packed payload are the file's
"""Gate: the tools that read the payloads folder read it through ONE resolver, say which folder they
read, never pass without it, and make the same output under the 3.99.5 folder name and the merged
Mutant Shop tree; the doctor renames nothing (4.0.0, CONTRACT C7 and C0.4). And the generator refuses
what no catalogue may say, loses no 4.0.0 field, and the drift check judges a release as it says it does
(E7.14, E2).

    python tools/test_payload_tools.py              the checks (a few seconds)
    python tools/test_payload_tools.py --perturb    every PERTURBED line above, each must go red
                                                    (about half a minute)

WHAT IS HELD, in temporary folders only (never the user's folders, never the repo's generated files -
a snapshot of those is taken before and compared after every run):

  resolver   tools/gen_payload_catalog.py, tools/sync_payload_bins.py and tools/sync_seed.py ask
             payloads.default_source_root() (PMS_PAYLOAD_SRC, else <system drive>\\Mutant Shop once it
             holds Payloads or Homebrews, else the 3.99.5 folder) - none spells a folder of its own;
             --src overrides it. The resolver's ORDER is pinned in test_payloads.py, by its checks of
             default_source_root() on a fake drive; this test pins that each tool asks it.
  printed   each prints "<tool>: reading <folder> (<why>)" before anything else
  silent     a folder that is not on this PC while the catalogue lists files from it (have:true) is
             a failure that says what to do, in --check AND in write mode, and nothing is written,
             copied or removed; gen_payload_catalog also refuses a folder that holds nothing (never
             an empty catalogue); sync_seed fails for a held file that is gone, and says what puts
             it right (never "run it without --check", which cannot); controls: a catalogue that
             lists nothing from a folder still lets a PC without one through
  identity   one synthetic payloads folder of the 3.99.5 shape, catalogued; RENAMED (as the 4.0.0
             migration renames it) to <drive>\\Mutant Shop beside Games\\PS4|PS5 holding readable
             packages and an empty Game Mods\\PS4|PS5; catalogued again, and once more through
             PMS_PAYLOAD_SRC: the three catalogues are byte-identical and hold no game. The same
             folder through sync_payload_bins (into temporary copies of its outputs) gives the same
             copies and the same payload_versions.h, a game mod beside it changing nothing
  curated    the generator refuses, by name, in --check and in write mode with nothing written: a
             local_only entry that names an upstream or a carried file, a game item with the title id of
             a game, a data pack whose folder may not be replaced or touches another pack's; controls:
             the real curated.json, VCFG00001 (a game item with its own app id) and SwitchLauncher pass
  packs      the generator's pack folder rule gives shared/pms_zplan.h's own answer (zp_pack_dest_rule,
             compiled from tools/archive_harness.c) over one table and some hundreds of made-up folders
  fields     every 4.0.0 field of curated.json is on every catalogue row of its entry; one that is lost on
             the way, or changed, is a failure that names the row and the field. And the copy of the
             curated table the catalogue carries has everything a rescan reads and none of the
             maintainer's notes
  local      sync_payload_bins copies no local_only payload - not one renamed after an embedded payload -
             and says why
  carried    what nobody publishes and this app brings (Leonida Menu): the generator refuses an entry whose
             carried file is not in the repository or not its payload, one that names a project too, and a
             merge or a folder it does not know; sync_payload_bins takes the folder's copy from Game Mods,
             never an older one; the packed copy unpacks to exactly the file; the exe's spec and the PS5's
             bundle bring the same bytes; and the PS5's build keeps two MiB under what a console takes
  drift      tools/test_marker_drift.py, with the network replaced: which entries it asks (the bundled ones
             that name no console too; never a local_only one), and what it calls a drift - a marker that
             is gone, another entry's marker that takes the file over, one told by its length alone, a
             version its ver_re no longer reads, a number that is not the release's - and, of payloads
             and apps alike, a test build taken over a full release
  doctor     companion/doctor.py's diagnostics, with every network call replaced, lists a library
             holding an unsafe-named package and renames nothing - while the app's own scan of the
             same folder renames it (the trap is armed); every .scan() in doctor.py says rename=False
  voice      the five tools and this file are published with the source (CONTRACT R6): none names a
             workflow step (a capital W and a digit) or a person (R6's words); controls: the rule
             sees the phrasings it forbids and lets owner/repo through

Every subprocess runs a tool's TEXT through a small runner with the tool's real __file__ (so --perturb
can run a perturbed copy without writing into tools/), PMS_TEST_MODE=1 and a temporary PMS_CONFIG.
"""
import ast
import contextlib
import hashlib
import io
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
WORK = tempfile.mkdtemp(prefix="pms-ptools-")
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")
for _k in ("PMS_PAYLOAD_SRC", "PMS_RENAME_START_S", "PMS_SYSTEM_DRIVE", "PMS_ALLOW_MIGRATION"):
    os.environ.pop(_k, None)
sys.path.insert(0, COMPANION)
sys.path.insert(0, os.path.join(HERE, "fixtures"))

import payloads as P                                                  # noqa: E402
import pkg_builder as PB                                              # noqa: E402

GEN = "tools/gen_payload_catalog.py"
SPB = "tools/sync_payload_bins.py"
SEED = "tools/sync_seed.py"
DOCTOR = "companion/doctor.py"
DRIFT = "tools/test_marker_drift.py"
SELF = "tools/test_payload_tools.py"
TOOLS = {"gen_payload_catalog": GEN, "sync_payload_bins": SPB, "sync_seed": SEED}
LEGACY = "Mutant Payloads & HomeBrews"
MERGED = "Mutant Shop"

RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print("  [%s] %s" % ("ok" if cond else "FAIL", name))
    if not cond:
        print("        %s" % str(detail)[:900].replace("\n", "\n        "))


def read(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


_N = [0]


def read_abs(path):
    with io.open(path, encoding="utf-8") as f:
        return f.read()


def tmpdir(tag):
    _N[0] += 1
    d = os.path.join(WORK, "%02d-%s" % (_N[0], tag))
    os.makedirs(d)
    return d


def load_text(rel, text, name):
    """A module made from `text` with the REAL file's __file__ (its ROOT, CURATED, ... are the repo's)."""
    real = os.path.join(ROOT, rel)
    m = types.ModuleType(name)
    m.__file__ = real
    exec(compile(text, real, "exec"), m.__dict__)
    return m


RUNNER = os.path.join(WORK, "run_tool.py")
with io.open(RUNNER, "w", encoding="utf-8") as _f:
    _f.write("import os, sys\n"
             "text_path, real = sys.argv[1], sys.argv[2]\n"
             "sys.argv = [real] + sys.argv[3:]\n"
             "sys.path.insert(0, os.path.dirname(real))\n"
             "with open(text_path, encoding='utf-8') as f:\n"
             "    src = f.read()\n"
             "g = {'__name__': '__main__', '__file__': real, '__builtins__': __builtins__}\n"
             "exec(compile(src, real, 'exec'), g)\n")


def run_tool(rel, text, args, env_extra=None):
    """(exit code, stdout+stderr) of one tool run from `text` as its own command line runs it."""
    _N[0] += 1
    tp = os.path.join(WORK, "under-test-%03d.py" % _N[0])
    with io.open(tp, "w", encoding="utf-8") as f:
        f.write(text)
    env = dict(os.environ)
    for k in ("PMS_PAYLOAD_SRC", "PMS_RENAME_START_S"):
        env.pop(k, None)
    env["PMS_TEST_MODE"] = "1"
    env["PMS_CONFIG"] = os.path.join(WORK, "sub-config.json")
    env["PYTHONIOENCODING"] = "utf-8"
    env.update(env_extra or {})
    r = subprocess.run([sys.executable, "-B", RUNNER, tp, os.path.join(ROOT, rel)] + list(args),
                       cwd=ROOT, env=env, capture_output=True, timeout=600)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    return r.returncode, out


@contextlib.contextmanager
def captured():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        yield buf


@contextlib.contextmanager
def env(**kw):
    old = dict((k, os.environ.get(k)) for k in kw)
    try:
        for k, v in kw.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def listing(root):
    """{relative path: (size, sha256)} of every file under root, and every directory as None."""
    out = {}
    for dp, dn, fn in os.walk(root):
        for d in dn:
            out[os.path.relpath(os.path.join(dp, d), root).replace("\\", "/") + "/"] = None
        for f in fn:
            p = os.path.join(dp, f)
            with io.open(p, "rb") as fh:
                out[os.path.relpath(p, root).replace("\\", "/")] = (
                    os.path.getsize(p), hashlib.sha256(fh.read()).hexdigest())
    return out


# --------------------------------------------------------------------------------------------- #
# The repo's generated files: this test may never change one                                     #
# --------------------------------------------------------------------------------------------- #
GUARDED = ["web/assets/payloads-catalog.json", "ps5-app/onconsole/payload_versions.h",
           "ps4-app/onconsole/payload_versions.h"]
GUARDED_DIRS = ["ps5-app/onconsole/payloads", "ps4-app/onconsole/payloads", "assets/payloads/seed"]


def repo_snapshot():
    snap = {}
    for rel in GUARDED:
        p = os.path.join(ROOT, rel)
        snap[rel] = open(p, "rb").read() if os.path.isfile(p) else None
    for rel in GUARDED_DIRS:
        d = os.path.join(ROOT, rel)
        for dp, _dn, fn in os.walk(d):
            for f in fn:
                p = os.path.join(dp, f)
                st = os.stat(p)
                snap[os.path.relpath(p, ROOT)] = (st.st_size, st.st_mtime_ns)
    return snap


def repo_restore(snap):
    """Put back any guarded FILE a broken run rewrote (only the three generated files hold bytes)."""
    for rel in GUARDED:
        if snap.get(rel) is not None:
            p = os.path.join(ROOT, rel)
            if not os.path.isfile(p) or open(p, "rb").read() != snap[rel]:
                with open(p, "wb") as f:
                    f.write(snap[rel])


# --------------------------------------------------------------------------------------------- #
# A synthetic payloads folder of the 3.99.5 shape                                                #
# --------------------------------------------------------------------------------------------- #
CURATED = json.load(io.open(os.path.join(ROOT, "assets", "payloads", "curated.json"), encoding="utf-8"))
CUR_P = CURATED.get("payloads") or {}


def fake_elf(marker, seed):
    # (a header the app takes for a payload: 64-bit x86-64, no segments - payloads.elf_fault)
    return (b"\x7fELF\x02\x01\x01" + b"\x00" * 9 + b"\x03\x00\x3e\x00" + b"\x00" * 44 + PB.noise(2048, seed.encode()) +
            marker.encode("utf-8") + b"\x00" + PB.noise(512, seed.encode() + b"-tail"))


def write(path, data, age=None):
    PB.write(path, data, age)


def make_payload_tree(root):
    """Payloads and Homebrews of every shape scan() reads, with names of the shape the real folder has."""
    p5, p4 = os.path.join(root, "Payloads", "PS5"), os.path.join(root, "Payloads", "PS4")
    h5, h4 = os.path.join(root, "Homebrews", "PS5"), os.path.join(root, "Homebrews", "PS4")
    write(os.path.join(p5, "ftpsrv", "ftpsrv-ps5.elf"), fake_elf(CUR_P["ftpsrv"]["marker"], "f5"))
    write(os.path.join(p4, "ftpsrv", "ftpsrv-ps4.elf"), fake_elf(CUR_P["ftpsrv"]["marker"], "f4"))
    write(os.path.join(p5, "nanodns", "nanodns.elf"), fake_elf(CUR_P["nanodns"]["marker"], "n5"))
    write(os.path.join(p5, "Some Unknown Thing", "thing-v1.2.elf"), fake_elf("no marker at all", "u5"))
    y2 = [k for k, c in CUR_P.items() if isinstance(c, dict) and c.get("place") and c.get("asset")]
    if y2:
        c = CUR_P[y2[0]]
        write(os.path.join(p5, "Placed Thing", c["asset"] + (c.get("ext") or ".bin")), PB.noise(4096, b"pl"))
        write(os.path.join(p5, "Placed Thing", "mutant-release.json"), b'{"tag": "v1.0"}')
    write(os.path.join(h4, "Some App", "Some App v1.00.pkg"),
          PB.cnt(title="Some Test App", title_id="TEST00001", category="gd", app_ver="01.00"))
    write(os.path.join(h5, "Browser", "Browser-PS5.pkg"),
          PB.fih(title_id="MOUU99999", title="Test Browser", content_type=PB.CT_PS5_APP))
    app = os.path.join(h5, "Emu", "PPSA99999")
    write(os.path.join(app, "eboot.bin"), PB.noise(1024, b"eb"))
    write(os.path.join(app, "sce_sys", "param.json"),
          PB.param_json(title_id="PPSA99999", titles={"en-US": "Test Emulator"}))
    write(os.path.join(app, "mutant-release.json"), b'{"tag": "v2.0"}')
    write(os.path.join(h5, "Emu", "Emu-Helper.elf"), fake_elf("helper", "hp"))
    write(os.path.join(h5, "Zip App", "PPSA88888.zip"), PB.stored_zip({"a.txt": b"x"}))
    return root


def make_merged_extras(root):
    """What the merged tree holds beside the payloads: games (readable packages the generator must never
    catalogue) and the empty Game Mods folders the 4.0.0 layout makes."""
    write(os.path.join(root, "Games", "PS4", "Some Game (CUSA00001)", "Some Game.pkg"),
          PB.ps4_package("Some Game", "CUSA00001"))
    write(os.path.join(root, "Games", "PS5", "DIGGING_GAME.pkg"),
          PB.fih(title_id="PPSA30552", title="A Game About Digging A Hole"))
    for plat in ("PS4", "PS5"):
        os.makedirs(os.path.join(root, "Game Mods", plat), exist_ok=True)


def catalogue_copy(tag, mutate=None):
    """A copy of the committed catalogue in a temporary folder, optionally changed by `mutate(doc)`."""
    with io.open(os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8") as f:
        doc = json.load(f)
    if mutate:
        mutate(doc)
    p = os.path.join(tmpdir(tag), "payloads-catalog.json")
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    return p


# --------------------------------------------------------------------------------------------- #
# resolver                                                                                       #
# --------------------------------------------------------------------------------------------- #
FOLDER_WORDS = ("mutant payloads", "mutant shop", "mutant games")


def folder_literals(text):
    """String constants (not docstrings) in a tool that name one of the user's folders."""
    tree = ast.parse(text)
    docs = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            b = getattr(n, "body", None) or []
            if b and isinstance(b[0], ast.Expr) and isinstance(getattr(b[0], "value", None), ast.Constant):
                docs.add(id(b[0].value))
    hits = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs:
            low = n.value.lower()
            # a help= sentence may NAME the folders it falls back to; a path literal may not
            if any(w in low for w in FOLDER_WORDS) and not low.startswith("the payloads folder to read"):
                hits.append(n.value)
    return hits


def t_resolver(texts):
    print("\n-- resolver")
    sentinel = os.path.join(WORK, "resolver-sentinel")
    saved = P.default_source_root
    try:
        P.default_source_root = lambda: sentinel
        for tool, rel in sorted(TOOLS.items()):
            m = load_text(rel, texts[rel], "_pt_" + tool)
            with env(PMS_PAYLOAD_SRC=None):
                got = m.source_folder(None)
                given = m.source_folder(os.path.join(WORK, "given") + os.sep)
            check("resolver: %s reads the folder payloads.default_source_root() names" % tool,
                  got[0] == sentinel and given[0] == os.path.join(WORK, "given") and given[1] == "--src",
                  (got, given))
    finally:
        P.default_source_root = saved
    old = 'DEFAULT_SRC = os.path.join("C:" + os.sep, "Mutant Payloads & HomeBrews")\n'
    check("resolver: the folder-literal rule sees 3.99.5's DEFAULT_SRC (control)",
          folder_literals(old) == ["Mutant Payloads & HomeBrews"], folder_literals(old))
    bad = dict((rel, folder_literals(texts[rel])) for rel in TOOLS.values())
    check("resolver: no tool spells a payloads folder of its own",
          not any(bad.values()), dict((k, v) for k, v in bad.items() if v))
    # The resolver's env branch, end to end: PMS_PAYLOAD_SRC and no --src.
    tree = make_payload_tree(os.path.join(tmpdir("envsrc"), LEGACY))
    out_json = os.path.join(WORK, "env-out.json")
    for tool, rel, args in (("gen_payload_catalog", GEN, ["--out", out_json]),
                            ("sync_payload_bins", SPB, ["--check"]),
                            ("sync_seed", SEED, ["--check"])):
        rc, out = run_tool(rel, texts[rel], args, {"PMS_PAYLOAD_SRC": tree})
        first = (out.strip().splitlines() or [""])[0]
        check("resolver: %s follows PMS_PAYLOAD_SRC through the resolver" % tool,
              first == "%s: reading %s (PMS_PAYLOAD_SRC)" % (tool, tree), first or out[-400:])


# --------------------------------------------------------------------------------------------- #
# printed + gen's own failures                                                                   #
# --------------------------------------------------------------------------------------------- #
def t_printed(texts):
    print("\n-- printed")
    tree = make_payload_tree(os.path.join(tmpdir("printed"), LEGACY))
    out_json = os.path.join(WORK, "printed-out.json")
    for tool, rel, args in (("gen_payload_catalog", GEN, ["--src", tree, "--out", out_json]),
                            ("sync_payload_bins", SPB, ["--check", "--src", tree]),
                            ("sync_seed", SEED, ["--check", "--src=" + tree])):
        rc, out = run_tool(rel, texts[rel], args)
        first = (out.strip().splitlines() or [""])[0]
        check("printed: %s says which folder it read, and why" % tool,
              first == "%s: reading %s (--src)" % (tool, tree), first or out[-400:])
    # The runner runs a tool as its own command line does (control): same output, same exit code.
    rc1, o1 = run_tool(GEN, read(GEN), ["--check", "--src", tree, "--out", out_json])
    r = subprocess.run([sys.executable, "-B", os.path.join(ROOT, GEN), "--check", "--src", tree,
                        "--out", out_json], cwd=ROOT, capture_output=True, timeout=600,
                       env=dict(os.environ, PMS_TEST_MODE="1", PYTHONIOENCODING="utf-8",
                                PMS_CONFIG=os.path.join(WORK, "sub-config.json")))
    o2 = (r.stdout + r.stderr).decode("utf-8", "replace")
    check("printed: the runner runs a tool exactly as its own command line does (control)",
          rc1 == r.returncode == 0 and o1 == o2, (rc1, r.returncode, o1[-300:], o2[-300:]))


def t_gen(texts):
    print("\n-- gen_payload_catalog")
    t = texts[GEN]
    nowhere = os.path.join(WORK, "nowhere", LEGACY)
    good = catalogue_copy("gen-good")
    before = open(good, "rb").read()
    n_held = sum(1 for i in json.loads(before.decode("utf-8"))["items"] if i.get("have"))
    rc_c, out_c = run_tool(GEN, t, ["--check", "--src", nowhere, "--out", good])
    rc_w, out_w = run_tool(GEN, t, ["--src", nowhere, "--out", good])
    want = ("not on this PC: %s" % nowhere, "lists %d file(s) from it (have:true)" % n_held,
            "PMS_PAYLOAD_SRC")
    check("silent: gen_payload_catalog without its folder fails and says what to do (check and write)",
          rc_c == 1 and rc_w == 1 and all(w in out_c and w in out_w for w in want)
          and open(good, "rb").read() == before, (rc_c, rc_w, out_c[-500:], out_w[-500:]))

    empty = os.path.join(tmpdir("gen-empty"), MERGED)
    for d in ("Payloads/PS4", "Payloads/PS5", "Homebrews/PS4", "Homebrews/PS5", "Game Mods/PS5", "Games/PS5"):
        os.makedirs(os.path.join(empty, d))
    write(os.path.join(empty, "Games", "PS5", "DIGGING_GAME.pkg"), PB.fih(title_id="PPSA30552"))
    fresh = os.path.join(WORK, "gen-empty-out.json")
    rc_w, out_w = run_tool(GEN, t, ["--src", empty, "--out", fresh])
    rc_c, out_c = run_tool(GEN, t, ["--check", "--src", empty, "--out", good])
    check("silent: gen_payload_catalog refuses a folder that holds nothing (no empty catalogue written, "
          "--check says why)",
          rc_w == 1 and not os.path.exists(fresh) and rc_c == 1
          and "found no payload or homebrew in %s" % empty in out_w
          and "found no payload or homebrew in %s" % empty in out_c
          and "not what the folder says" not in out_c, (rc_w, rc_c, out_w[-400:], out_c[-400:]))

    tree = make_payload_tree(os.path.join(tmpdir("gen-diff"), LEGACY))
    mine = os.path.join(WORK, "gen-diff-out.json")
    rc0, out0 = run_tool(GEN, t, ["--src", tree, "--out", mine])
    rc1, out1 = run_tool(GEN, t, ["--check", "--src", tree, "--out", mine])
    doc = json.load(io.open(mine, encoding="utf-8")) if os.path.isfile(mine) else {"items": []}
    victim = next((i for i in doc["items"] if i.get("have") and i.get("kind") == "homebrew"), None)
    if victim:
        victim["version"] = "99.99"
    doc["source_name"] = "Mutant Payloads & HomeBrews"
    stale = os.path.join(WORK, "gen-diff-stale.json")
    with io.open(stale, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    rc2, out2 = run_tool(GEN, t, ["--check", "--src", tree, "--out", stale])
    check("gen: a current catalogue passes --check and says how many rows came from the folder",
          rc0 == 0 and rc1 == 0 and "gen_payload_catalog: current (" in out1 and "from the folder)" in out1,
          (rc0, rc1, out1[-300:]))
    m = load_text(GEN, t, "_pt_gen_own")
    real = m.P.build

    def own(sha, ver="4.0.0", other="aa"):
        m.P.build = lambda src, cur: {"counts": {}, "items": [
            {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True, "have": True, "version": ver,
             "sha256": sha, "size": len(sha)},
            {"id": "x", "kind": "payload", "platform": "PS5", "have": True, "version": "1", "sha256": other, "size": 1}]}
        m.refusals, m.lost_fields = (lambda c_: []), (lambda a_, b_: [])
        with captured():
            rc = m.main(["--src", tree, "--out", os.path.join(WORK, "gen-own.json")])
        j = json.load(io.open(os.path.join(WORK, "gen-own.json"), encoding="utf-8"))["items"]
        return rc, j[0]["sha256"], j[0]["size"], j[1]["sha256"]
    try:
        got = [own("one"), own("second"), own("third", other="bb"), own("fourth", ver="4.0.1")]
    finally:
        m.P.build = real
    check("gen: our own rows keep their sha256 and size at one version, every other row and a new version do not",
          got == [(0, "one", 3, "aa"), (0, "one", 3, "aa"), (0, "one", 3, "bb"), (0, "fourth", 6, "aa")], got)
    vkey = victim and "%s/%s/%s: version" % (victim["kind"], victim["platform"], victim["id"])
    check("gen: a stale --check names the item and the field that changed",
          rc2 == 1 and bool(vkey) and vkey in out2
          and "source_name: 'Mutant Payloads & HomeBrews' -> 'Payloads & Homebrews'" in out2,
          (vkey, out2[-600:]))


# --------------------------------------------------------------------------------------------- #
# identity: the 3.99.5 folder and the merged tree                                                #
# --------------------------------------------------------------------------------------------- #
def spb_run(texts, src, tag, catalog=None, curated=None):
    """sync_payload_bins (write mode) with every output redirected into a temporary folder:
    (exit code, printed lines without the 'reading' line, {output file: bytes} listing, wanted())."""
    m = load_text(SPB, texts[SPB], "_pt_spb_" + tag)
    out = tmpdir("spb-" + tag)
    m.DEST = {"PS5": os.path.join(out, "ps5-payloads"), "PS4": os.path.join(out, "ps4-payloads")}
    m.VERSIONS_H = {"PS5": os.path.join(out, "ps5-payload_versions.h"),
                    "PS4": os.path.join(out, "ps4-payload_versions.h")}
    if catalog:
        m.CATALOG = catalog
    if curated:
        m.CURATED = curated
    with captured() as buf:
        rc = m.main(["--src", src])
    # The run's own output folder is named in its "wrote" lines; it is ours, not the tool's.
    lines = [ln.replace(os.path.relpath(out, ROOT), "<out>").replace(out, "<out>")
             for ln in buf.getvalue().splitlines() if not ln.startswith("sync_payload_bins: reading ")]
    w = m.wanted(src) if os.path.isdir(src) else ([], [])
    rows = ([(pl, nm, os.path.relpath(p, src).replace("\\", "/")) for pl, nm, p in w[0]], w[1])
    return rc, lines, listing(out), rows


def t_identity(texts):
    print("\n-- identity")
    drive = tmpdir("drive")
    legacy = make_payload_tree(os.path.join(drive, LEGACY))
    out_a, out_b, out_c = (os.path.join(WORK, "cat-%s.json" % x) for x in ("legacy", "merged", "env"))
    rc_a, o_a = run_tool(GEN, texts[GEN], ["--src", legacy, "--out", out_a])
    s_a = spb_run(texts, legacy, "legacy")
    # THE 4.0.0 MIGRATION IS A RENAME of the payloads folder to <drive>\Mutant Shop, then Games and
    # Game Mods beside Payloads and Homebrews.
    merged = os.path.join(drive, MERGED)
    os.rename(legacy, merged)
    make_merged_extras(merged)
    rc_b, o_b = run_tool(GEN, texts[GEN], ["--src", merged, "--out", out_b])
    rc_c, o_c = run_tool(GEN, texts[GEN], ["--out", out_c], {"PMS_PAYLOAD_SRC": merged})
    ba = open(out_a, "rb").read() if os.path.isfile(out_a) else b"a"
    bb = open(out_b, "rb").read() if os.path.isfile(out_b) else b"b"
    bc = open(out_c, "rb").read() if os.path.isfile(out_c) else b"c"
    doc = json.loads(ba.decode("utf-8")) if ba != b"a" else {"items": []}
    held = [i for i in doc["items"] if i.get("have")]
    games = [i for i in doc["items"] if str(i.get("path") or "").startswith(("Games/", "Game Mods/"))
             or i.get("title_id") in ("CUSA00001", "PPSA30552")]
    check("identity: gen_payload_catalog makes the same catalogue byte for byte from the 3.99.5 folder "
          "and the merged Mutant Shop tree",
          rc_a == rc_b == rc_c == 0 and ba == bb == bc and len(held) >= 8 and not games,
          (rc_a, rc_b, rc_c, ba == bb, bb == bc, len(held), games, o_b[-400:]))
    check("identity: the catalogue names no folder (source_name is the constant)",
          doc.get("source_name") == P.SOURCE_NAME and LEGACY not in ba.decode("utf-8")
          and MERGED not in ba.decode("utf-8"), doc.get("source_name"))
    # A game mod beside it changes nothing sync_payload_bins makes: it reads Payloads\<console> only.
    write(os.path.join(merged, "Game Mods", "PS5", "GTA 6", "LeonidaLoader_v0.4b.elf"),
          fake_elf("LeonidaLoader", "lm"))
    s_b = spb_run(texts, merged, "merged")
    check("identity: sync_payload_bins copies and writes the same files from the 3.99.5 folder and the "
          "merged tree (Games and Game Mods untouched)",
          s_a[0] == s_b[0] == 0 and s_a[2] == s_b[2] and s_a[3] == s_b[3] and s_a[1] == s_b[1]
          and any(k.endswith("ftpsrv.elf") for k in s_a[2]) and any(k.endswith(".h") for k in s_a[2]),
          (s_a[0], s_b[0], s_a[3], s_b[3], sorted(set(s_a[2]) ^ set(s_b[2])), s_a[1][-5:], s_b[1][-5:]))


# --------------------------------------------------------------------------------------------- #
# sync_payload_bins and sync_seed without their folder                                           #
# --------------------------------------------------------------------------------------------- #
def t_spb(texts):
    print("\n-- sync_payload_bins")
    nowhere = os.path.join(WORK, "nowhere", MERGED)
    rc, out = run_tool(SPB, texts[SPB], ["--check", "--src", nowhere])
    check("silent: sync_payload_bins --check fails without the folder the catalogue came from",
          rc == 1 and "not on this PC: %s" % nowhere in out and "(have:true)" in out
          and "PMS_PAYLOAD_SRC" in out and "current" not in out, (rc, out[-500:]))
    rc, lines, files, _rows = spb_run(texts, nowhere, "nofolder")
    check("silent: sync_payload_bins writes nothing without the folder the catalogue came from",
          rc == 1 and files == {} and any("not on this PC" in ln for ln in lines), (rc, files, lines[-4:]))
    nothing_held = catalogue_copy("spb-unheld", lambda d: [i.update(have=False) for i in d["items"]])
    rc, lines, files, _rows = spb_run(texts, nowhere, "unheld", catalog=nothing_held)
    check("silent: a catalogue that lists nothing from a folder lets a PC without one through "
          "(headers from the repo; control)",
          rc == 0 and any(k.endswith("payload_versions.h") for k in files)
          and any("lists nothing" in ln for ln in lines), (rc, sorted(files), lines[-4:]))


def seed_module(texts, tag, catalog=None):
    m = load_text(SEED, texts[SEED], "_pt_seed_" + tag)
    m.STORE = os.path.join(tmpdir("store-" + tag), "seed")
    if catalog:
        m.CATALOG = catalog
    return m


def t_seed(texts):
    print("\n-- sync_seed")
    nowhere = os.path.join(WORK, "nowhere", MERGED)
    rc, out = run_tool(SEED, texts[SEED], ["--check", "--src=" + nowhere])
    check("silent: sync_seed --check fails without the folder the catalogue came from",
          rc == 1 and "not on this PC: %s" % nowhere in out and "(have:true)" in out
          and "PMS_PAYLOAD_SRC" in out and "sync_seed: OK" not in out, (rc, out[-500:]))
    m = seed_module(texts, "nofolder")
    write(os.path.join(m.STORE, "PS5", "LEFTOVER.pkg"), b"left")
    with captured() as buf:
        rc = m.main(["--src=" + nowhere])
    check("silent: sync_seed removes nothing from the store without the folder",
          rc == 1 and os.path.isfile(os.path.join(m.STORE, "PS5", "LEFTOVER.pkg")), (rc, buf.getvalue()[-400:]))

    # A seed the catalogue says the folder holds, in a folder that exists and lacks it.
    def seed_cat(have):
        def mut(d):
            d["items"] = [{"id": "SEED00001", "kind": "homebrew", "platform": "PS5", "have": have,
                           "path": "Homebrews/PS5/Seeded/Seeded.pkg", "sha256": "0" * 64,
                           "bundled": "seed/PS5/SEED00001.pkg", "title": "Seeded"}]
        return mut
    folder = os.path.join(tmpdir("seed-folder"), MERGED)
    os.makedirs(os.path.join(folder, "Homebrews", "PS5", "Seeded"))
    m = seed_module(texts, "held", catalogue_copy("seed-held", seed_cat(True)))
    with captured() as buf:
        rc = m.main(["--check", "--src=" + folder])
    check("silent: sync_seed fails when a file the catalogue says the folder holds is gone",
          rc == 1 and "[MISSING]" in buf.getvalue(), (rc, buf.getvalue()[-400:]))
    check("seed: a file gone from the folder is not answered with 'Run it without --check' (it cannot "
          "put that right)",
          rc == 1 and "Run it without --check" not in buf.getvalue()
          and "Put the folder's files back, or run tools/gen_payload_catalog.py first." in buf.getvalue(),
          buf.getvalue()[-400:])
    m = seed_module(texts, "unheld", catalogue_copy("seed-unheld", seed_cat(False)))
    with captured() as buf:
        rc = m.main(["--check", "--src=" + folder])
    check("silent: a seed the catalogue does not claim is only 'absent' (control)",
          rc == 0 and "[absent ]" in buf.getvalue() and "[MISSING]" not in buf.getvalue(),
          (rc, buf.getvalue()[-400:]))
    write(os.path.join(m.STORE, "PS5", "EXTRA.pkg"), b"extra")
    with captured() as buf:
        rc = m.main(["--check", "--src=" + folder])
    check("seed: a store-only difference is still answered with 'Run it without --check' (control)",
          rc == 1 and "[EXTRA  ]" in buf.getvalue() and "Run it without --check." in buf.getvalue(),
          buf.getvalue()[-400:])


# --------------------------------------------------------------------------------------------- #
# curated: what the generator refuses (E7.14)                                                    #
# --------------------------------------------------------------------------------------------- #
PACK = "/data/prosperoeden/launchers/switch-ui"


def changed(*edits):
    """A copy of curated.json with (group, key, field, value) written into it. (4.0.3: an entry made up here has a blurb -
    the tooltip gate refuses one without - so each check is still about the one field it writes.)"""
    c = json.loads(json.dumps(CURATED))
    for group, key, field, value in edits:
        c[group].setdefault(key, {"title": key, "platform": "PS5", "blurb": "An entry made up for this check."})[field] = value
    return c


def pack(value, *more):
    return changed(("homebrews", "switchlauncher", "pack_dir", value), *more)


def gen_module(texts, tag, curated):
    m = load_text(GEN, texts[GEN], "_pt_gen_" + tag)
    m.CURATED = os.path.join(tmpdir("curated-" + tag), "curated.json")
    with io.open(m.CURATED, "w", encoding="utf-8") as f:
        f.write(json.dumps(curated))
    return m


def t_curated(texts):
    print("\n-- curated")
    m = load_text(GEN, texts[GEN], "_pt_gen_curated")
    check("curated: the real curated.json passes (VCFG00001 and SwitchLauncher among it; control)",
          m.refusals(CURATED) == [] and CURATED["homebrews"]["VCFG00001"]["game"]
          and CURATED["homebrews"]["switchlauncher"]["pack_dir"] == {"switch-ui": PACK}, m.refusals(CURATED))

    def said(cur, *words):
        out = m.refusals(cur)
        return len(out) == 1 and all(w in out[0] for w in words), out
    # REWRITTEN 4.0.0: an invented entry - the one local_only item, Leonida Menu, comes with the app now.
    lone = ("payloads", "lonely-tool")
    own = lone + ("local_only", True)
    got = [said(changed(own, lone + ("bundled", {"PS5": "seed/PS5/x.elf"})), "lonely-tool", "bundled"),
           said(changed(own, lone + ("repo", "some/project")), "lonely-tool", "names repo"),
           said(changed(own, lone + ("repo", "")), "lonely-tool", "names repo"),
           said(changed(own, lone + ("source_index", "https://example.org/")), "lonely-tool", "source_index"),
           (m.refusals(changed(own)) == [], "with none of them (control)")]
    check("curated: a local_only entry with a bundled, a repo that is not null or a source_index is refused",
          all(g for g, _o in got), got)
    old = ("payloads", "kstuff")
    got = [said(changed(old + ("retired", v)), "payloads/kstuff is retired", w) for v, w in (
        ("no-such-entry", "no other payload entry"), ("kstuff", "no other payload entry"), (True, "no other payload entry"),
        ("onionhen", "another file"), ("ps4debug-ng", "another file"))]
    # (REWRITTEN 4.0.0: the two are counted by their words - OnionHEN, which needs the one retired here, is refused too.)
    got += [(len([r for r in m.refusals(changed(("payloads", "kstuff-ng", "retired", "kstuff"))) if "is retired, but" in r]) == 2,
             "two that name each other")]
    got += [said(changed(old + (f, v)), "payloads/kstuff is retired", w) for f, v, w in (
        ("catalog", True, "identity only"), ("bundled", {"PS5": "x.elf"}, "identity only"), ("repo", None, "names no repo"),
        ("marker", "", "names no marker"), ("platform", "PS4", "another console"))]
    got += [said(changed(("homebrews", "PPSA99170", "retired", "kstuff-ng")), "homebrews/PPSA99170 is retired", "only a payload")]
    check("curated: a retired entry names another payload of its stem and console that stands, what its own bytes are told "
          "by, and is neither offered nor carried (control: the real one is)",
          all(g for g, _o in got) and CUR_P["kstuff"]["retired"] == "kstuff-ng", got)
    got = [said(changed(("payloads", "vi-patch", "title_id", "PPSA38500")), "payloads/vi-patch", "IS that game"),
           said(changed(("homebrews", "VCFG00001", "game", dict(CURATED["homebrews"]["VCFG00001"]["game"],
                                                                title_ids=["VCFG00001"]))),
                "homebrews/VCFG00001", "IS that game"),
           said(changed(("homebrews", "PPSA38500", "game", {"name": "x", "title_ids": ["PPSA38500"]})),
                "homebrews/PPSA38500", "IS that game")]
    check("curated: a game item that claims the title id of a game is refused - a payload with any top-level "
          "title_id, an app whose own id is one of its game's", all(g for g, _o in got), got)
    fps = ("payloads", "gtavi-unlockfps")
    got = [said(changed(fps + ("stays", "for ever")), "gtavi-unlockfps", "stays is 'for ever'"),
           said(changed(("payloads", "hyperhen", "stays", "game")), "hyperhen", "by its title ids"),
           # (made for every game, so by no title id - and without its `resident`, which `stays` "game" contradicts by itself)
           said(changed(("payloads", "ps-patch-system", "stays", "game"), ("payloads", "ps-patch-system", "game", dict(
               CUR_P["ps-patch-system"]["game"], resident=None))), "ps-patch-system", "by its title ids"),
           said(changed(fps + ("proc", "payload")), "gtavi-unlockfps", "its proc is 'payload'"),
           said(changed(fps + ("proc", "Payload.elf")), "gtavi-unlockfps", "its proc is 'Payload.elf'"),
           said(changed(fps + ("proc", "gtavi_fps_unlock")), "gtavi-unlockfps", "19 characters"),
           said(changed(fps + ("proc", "")), "gtavi-unlockfps", "its proc is ''"),
           said(changed(("homebrews", "ps5sx2", "extras", [{"asset": "x", "ext": ".elf", "proc": "payload"}])), "ps5sx2", "a helper's proc"),
           (m.refusals(changed(fps + ("proc", "gtavi_fps_unloc"), ("payloads", "hyperhen", "proc", "hyperhen"))) == [],
            "nineteen characters with .elf, and a name beside stays (control)")]
    check("curated: a `stays` no reader knows, or \"game\" on an item of no game, is refused - and so is a process name "
          "Payload Manager cannot show, or everybody's (payload)", all(g for g, _o in got), got)
    # 4.0.3 (CONTRACT 3.3): WHAT A TOOLTIP SAYS - the blurb and the must - is held here, not by care.
    tip = ("payloads", "vi-patch")
    long_b, long_m = "B" * 111, "M" * 91
    got = [said(changed(tip + ("blurb", long_b)), "payloads/vi-patch", "blurb is", "110"),
           said(changed(tip + ("blurb", "")), "payloads/vi-patch", "blurb is"),
           said(changed(tip + ("blurb", "One line,\nand another.")), "payloads/vi-patch", "blurb is"),
           said(changed(("payloads", "lonely-tool", "blurb", None)), "payloads/lonely-tool", "blurb is None"),
           said(changed(tip + ("must", long_m)), "payloads/vi-patch", "must is", "90"),
           said(changed(tip + ("must", "")), "payloads/vi-patch", "must is"),
           said(changed(tip + ("must", "Put it in /data/vi-patch first.")), "payloads/vi-patch", "a console path", "/data/"),
           said(changed(tip + ("blurb", "Read https://example.org first.")), "payloads/vi-patch", "a web address"),
           said(changed(tip + ("must", "Needs the ELF loader on :9021.")), "payloads/vi-patch", "a :port", ":9021"),
           said(changed(tip + ("blurb", "Stops error 0x80B2116F.")), "payloads/vi-patch", "a raw 0x code"),
           said(changed(("homebrews", "PPSA99170", "must", None)), "homebrews/PPSA99170", "longer than 90", "no must"),
           (m.refusals(changed(tip + ("blurb", "B" * 110), tip + ("must", "M" * 90))) == [],
            "110 and 90 characters, and no path (control)"),
           (m.refusals(changed(("payloads", "kstuff", "blurb", None))) == [], "a retired entry is never shown (control)")]
    check("curated: a tooltip says a blurb of 1 to 110 characters and a must of up to 90, with no path, web address, port or "
          "raw code, and an entry with a long needs has a must (4.0.3)", all(g for g, _o in got), got)
    # 4.0.4: ...AND THE QUESTION A PRESS ASKS - a confirm_note, which phbQuestion shows on the TV in place
    # of the must - is held to the same words: nexHEN's PS4 build named its folder by its path there, and nothing read it
    ask = ("payloads", "pswloader")
    got = [said(changed(ask + ("confirm_note", "It replaces the payloads in /data/payloads.")), "payloads/pswloader",
                "confirm_note holds a console path", "/data/"),
           said(changed(ask + ("confirm_note", "Read https://example.org first.")), "payloads/pswloader", "a web address"),
           said(changed(ask + ("confirm_note", "It opens a loader on :9021.")), "payloads/pswloader", "a :port", ":9021"),
           (m.refusals(changed(ask + ("confirm_note", "It replaces the ELF loader with its own."))) == [],
            "words alone (control)")]
    check("curated: the question a press asks (confirm_note) holds no path, web address, port or raw code (4.0.4)",
          all(g for g, _o in got), got)
    got = [said(changed(("payloads", "kraken-mount", "fw_upto", "latest")), "payloads/kraken-mount", "fw_upto is 'latest'"),
           said(changed(("payloads", "kraken-mount", "fw_upto", 64)), "payloads/kraken-mount", "fw_upto is 64"),
           said(changed(("payloads", "vi-patch", "fw_upto", "v1.9.5")), "payloads/vi-patch", "beside no fw_range"),
           (m.refusals(changed(("payloads", "kraken-mount", "fw_upto", "v0.6.5"))) == [], "a version beside fw_since (control)"),
           said(changed(("payloads", "leonidaloader", "bundled_in", {"PS5": "build"})), "payloads/leonidaloader", "bundled_in is"),
           said(changed(("payloads", "leonidaloader", "bundled_in", {"PS4": "exe"})), "payloads/leonidaloader", "bundled_in is"),
           said(changed(("payloads", "vi-patch", "bundled_in", {"PS5": "exe"})), "payloads/vi-patch", "bundled_in is"),
           (CUR_P["leonidaloader"].get("bundled_in") == {"PS5": "exe"}, "the real one: the exe alone carries the menu (control)")]
    check("curated: fw_upto is a version with a number beside fw_range or fw_since, and bundled_in says the exe for a "
          "console whose file this app carries (4.0.3)", all(g for g, _o in got), got)
    lpz = lambda v: ("payloads", "lpz-framegen", "game", dict(CUR_P["lpz-framegen"]["game"], resident=v))      # noqa: E731
    got = [said(changed(lpz("yes")), "lpz-framegen", "game.resident is 'yes'"),
           said(changed(lpz(False)), "lpz-framegen", "game.resident is False"),
           # (REWRITTEN 4.0.3: ViceTuner v2.x stays running with the game - resident, no `stays` - so the clash is written in)
           said(changed(fps + ("stays", "game")), "gtavi-unlockfps", "stays: 'game'"),
           said(changed(("homebrews", "VCFG00001", "game", dict(CURATED["homebrews"]["VCFG00001"]["game"], resident=True))),
                "homebrews/VCFG00001", "on a payload"),
           (CUR_P["lpz-framegen"]["game"].get("resident") is True and m.refusals(CURATED) == [], "the real one (control)")]
    check("curated: a game item that goes on when its game is closed says `resident`: true - never an app, and never beside "
          "`stays` \"game\", which says that it ends with it", all(g for g, _o in got), got)
    oni, leo = ("payloads", "onionhen", "requires"), CUR_P["leonidaloader"]["game"]
    got = [said(changed(oni + (["no-such-entry"],)), "payloads/onionhen", "no other payload entry"),
           said(changed(oni + (["onionhen"],)), "payloads/onionhen", "no other payload entry"),
           said(changed(oni + (["kstuff"],)), "payloads/onionhen", "no other payload entry"),
           said(changed(("payloads", "tool4", "platform", "PS4"), ("payloads", "leonidaloader", "game", dict(leo, requires=["tool4"]))),
                "payloads/leonidaloader", "another console"),
           said(changed(oni + (["leonidaloader"],)), "payloads/onionhen", "requires another one itself"),
           said(changed(oni + ("kstuff-ng",)), "payloads/onionhen", "a list of payload entries"),
           said(changed(("homebrews", "PPSA99170", "requires", ["kstuff-ng"])), "homebrews/PPSA99170", "on a payload"),
           said(changed(("payloads", "leonidaloader", "game", dict(leo, requires=["no-such-entry"]))),
                "payloads/leonidaloader", "no other payload entry")]
    check("curated: a `requires` that names no other payload of that console which can be started by itself is refused, at "
          "the top of an entry as in its game block (control: OnionHEN's kstuff and Leonida Menu's debugger)",
          all(g for g, _o in got) and (CUR_P["onionhen"]["requires"], leo["requires"]) == (["kstuff-ng"], ["ps5debug-ng"]), got)
    long_mid = "/data/a/%s/switch-ui" % ("b" * 372)         # 389 bytes: the folder may be one, the map may not
    cases = [({"a/b": "/data/x/y/a/b"}, "(bad-key)"), ({"switch-ui": "/user/data/x/switch-ui"}, "(not-data)"),
             ({"switch-ui": "/data/prosperoeden/../launchers/switch-ui"}, "(dotdot)"),
             ({"switch-ui": "/data/prosperoeden//launchers/switch-ui"}, "(bad-path)"),
             ({"switch-ui": "/data/prosperoeden"}, "(shallow)"), ({"PCSX2": "/data/PCSX2"}, "(shallow)"),
             ({"switch-ui": "/data/prosperoeden/launchers/other"}, "(not-key)"),
             ({"switch-ui": "/data/a,b/launchers/switch-ui"}, "(bad-path)"), ({"switch-ui": long_mid}, "(bad-path)"),
             ([], "is not {"), ("/data/a/b/c", "is not {")]
    got = [said(pack(v), "homebrews/switchlauncher", w) for v, w in cases]
    check("curated: a data pack's folder that the consoles' rule refuses is refused, with the rule's own name",
          all(g for g, _o in got), [(c, o) for c, (g, o) in zip(cases, got) if not g])
    got = [said(pack({"games": "/data/PCSX2/x/games"}, ("homebrews", "ps5sx2", "data_dirs", {"P": "/data/PCSX2/x/games"})),
                "(protected)"),
           said(pack({"games": "/data/dolphin/user/games"}, ("homebrews", "porpoise", "rom_homes",
                                                              {"iso": "/data/dolphin/user/games/gc"})), "(protected)"),
           said(pack({"app": "/data/a/b/app"}, ("homebrews", "FAKE77031", "app_root", "/data/a/b/app/inner/")),
                "(protected)")]
    check("curated: a pack folder that is, or holds, an entry's data folder, app root or games folder is refused "
          "(protected)", all(g for g, _o in got), got)
    owned = re.findall(r'^#define PL_PACK_PROTECT +"([^"]+)"', read("ps5-app/onconsole/server.c"), re.M)
    check("curated: the folders no pack may be inside are the PS5 server's own three (PL_PACK_PROTECT)",
          owned == [",".join(m.P.PACK_OURS)] and len(m.P.PACK_OURS) == 3, (owned, m.P.PACK_OURS))
    got = [said(pack({"ui": p + "/x/ui"}), "homebrews/switchlauncher", "(ours)") for p in m.P.PACK_OURS]
    got += [said(pack({"local": "/data/pldmgr/payloads/local"}), "homebrews/switchlauncher", "(ours)"),
            (m.refusals(pack({"ui": "/data/pldmgr2/x/ui"})) == [], "a name that starts alike (control)")]
    check("curated: a pack folder that is inside /data/homebrew, /data/pkg-mutant-shop or /data/pldmgr is refused "
          "(ours); one whose name only starts alike is not (control)", all(g for g, _o in got), got)
    other = ("homebrews", "another-pack", "pack_dir")
    got = [said(changed(other + ({"inner": PACK + "/inner"},)), "another-pack", "(nested)"),
           said(changed(other + ({"launchers": "/data/prosperoeden/x/launchers"},),
                        ("homebrews", "switchlauncher", "pack_dir",
                         {"switch-ui": "/data/prosperoeden/x/launchers/switch-ui"})), "another-pack", "(nested)"),
           said(changed(other + ({"switch-ui": PACK},)), "another-pack", "(nested)"),
           (m.refusals(changed(other + ({"switch-ui-2": PACK + "-2"},))) == [], "a sibling (control)")]
    check("curated: a pack folder inside, around or equal to another entry's pack folder is refused (nested); a "
          "sibling whose name only starts alike is not (control)", all(g for g, _o in got), got)
    bad = changed(own, lone + ("repo", "some/project"), ("payloads", "vi-patch", "title_id", "PPSA38500"))
    tree = make_payload_tree(os.path.join(tmpdir("curated-tree"), LEGACY))
    g = gen_module(texts, "bad", bad)
    fresh = os.path.join(WORK, "curated-out.json")
    with captured() as buf:
        rcs = [g.main(["--src", tree, "--out", fresh]), g.main(["--check", "--src", tree, "--out", fresh])]
    out = buf.getvalue()
    check("curated: what is refused is written nowhere and passes no --check, every line of it said",
          rcs == [1, 1] and not os.path.exists(fresh) and out.count("lonely-tool is local_only") == 2
          and out.count("vi-patch is a game item") == 2 and "does not exist" not in out, (rcs, out[-700:]))


# --------------------------------------------------------------------------------------------- #
# packs: one rule for a pack's folder, here and on the consoles                                  #
# --------------------------------------------------------------------------------------------- #
def sq(v):
    return "'" + v.replace("'", "'\\''") + "'"


def wsl_path(pth):
    pth = os.path.abspath(pth).replace("\\", "/")
    return "/mnt/%s%s" % (pth[0].lower(), pth[2:])


def console_rule(cases):
    """[answer names] of shared/pms_zplan.h's zp_pack_dest_rule over (key, dest, protect text) - compiled
    once from tools/archive_harness.c in WSL. Raises RuntimeError with what went wrong."""
    sh = os.path.join(WORK, "rule.sh")
    exe = "/tmp/pms-pack-rule-%d" % os.getpid()
    lines = ["gcc -O1 -w -o %s %s || exit 9" % (exe, sq(wsl_path(os.path.join(HERE, "archive_harness.c"))))]
    lines += ["%s rule %s %s %s" % (exe, sq(k), sq(d), sq(pr)) for k, d, pr in cases] + ["rm -f %s" % exe]
    with io.open(sh, "wb") as f:
        f.write(("\n".join(lines) + "\n").encode("utf-8"))
    r = subprocess.run(["wsl", "-e", "bash", wsl_path(sh)], capture_output=True, timeout=600)
    out = r.stdout.decode("utf-8", "replace")
    got = re.findall(r'^\{"rc":-?\d+,"code":"([a-z-]+)"', out, re.M)
    if len(got) != len(cases):
        raise RuntimeError("%d answers for %d cases: %s" % (len(got), len(cases),
                                                            (out + r.stderr.decode("utf-8", "replace"))[-600:]))
    return ["" if g == "ok" else g for g in got]


def pack_cases():
    """(key, dest, [protect]): one case per rule and corner, then folders put together at random."""
    k95, k96 = "k" * 95, "k" * 96
    d399 = "/data/a/" + "b" * (399 - len("/data/a//c")) + "/c"
    out = [("switch-ui", PACK, []), ("switch-ui", PACK, ["/data/prosperoeden", "/data/homebrew"]),
           ("switch-ui", PACK, [PACK]), ("switch-ui", PACK, ["SL:" + PACK]), ("switch-ui", PACK, [PACK + "/roms"]),
           ("switch-ui", PACK, ["/data/x", "PCSX2:" + PACK + "/roms"]), ("switch-ui", PACK, [PACK + "-old"]),
           ("switch-ui", "/data/prosperoeden", []), ("prosperoeden", "/data/prosperoeden", []),
           ("switch-ui", "/data/prosperoeden/switch-ui", []), ("switch-ui", PACK + "/", []), ("switch-ui", PACK + "/x", []),
           ("switch-ui", "", []), ("switch-ui", "/data", []), ("switch-ui", "/data/", []), ("switch-ui", PACK[1:], []),
           ("switch-ui", "/Data/a/b/switch-ui", []), ("switch-ui", "/data/a/./switch-ui", []),
           ("switch-ui", "/data/a..b/c/switch-ui", []), ("..", "/data/a/b/..", []), (".", "/data/a/b/.", []),
           ("", PACK, []), ("a:b", "/data/x/y/a:b", []), ("a,b", "/data/x/y/a,b", []), ("a\\b", "/data/x/y/a\\b", []),
           ("a\tb", "/data/x/y/a\tb", []), ("c", "/data/a/\x01/c", []), ("c", "/data/a\\b/d/c", []),
           (k95, "/data/a/b/" + k95, []), (k96, "/data/a/b/" + k96, []), ("c", d399, []), ("c", d399 + "c", []),
           ("\u00fc" * 47, "/data/a/b/" + "\u00fc" * 47, []), ("\u00fc" * 48, "/data/a/b/" + "\u00fc" * 48, []),
           ("c", "/data/\u00fc/b/c", ["/data/\u00fc/b/c/d"])]
    rnd = random.Random(400)
    bits = ["a", "b", "c", "d", "", ".", "..", "x y", "\u00e9", "a\\b", "...", "a.b", "-c"]
    for _i in range(400):
        parts = [rnd.choice(bits if rnd.random() < 0.35 else bits[:4]) for _n in range(rnd.randint(1, 5))]
        dest = rnd.choice(["/data/", "/data/", "/data/", "/data/", "/data", "data/", "/user/"]) + "/".join(parts)
        key = parts[-1] if rnd.random() < 0.7 else rnd.choice(bits)
        prot = []
        for _n in range(rnd.randint(0, 3)):
            at = rnd.choice([dest, dest + "/z", dest + "z", dest.rsplit("/", 1)[0], "/data/a", "/data/a/b/c"])
            if "," not in at:
                prot.append(rnd.choice(["", "", "N:"]) + at)
        out.append((key, dest, prot))
    return out


def t_packs(texts):
    print("\n-- packs")
    m = load_text(GEN, texts[GEN], "_pt_gen_packs")
    cases = pack_cases()
    mine = [m.pack_dest_rule(k, d, pr) for k, d, pr in cases]
    names = set(mine)
    check("packs: the table reaches every answer of the rule (control)",
          names == {"", "bad-key", "not-data", "dotdot", "bad-path", "shallow", "not-key", "protected"}, sorted(names))
    room = re.findall(r"^#define PL_PACK_SPEC_MAX +(\d+)", read("ps5-app/onconsole/server.c"), re.M)
    check("packs: the longest map the generator takes is the one the PS5 server has room for (PL_PACK_SPEC_MAX)",
          room == [str(m.PACK_SPEC_MAX)], (room, m.PACK_SPEC_MAX))
    if not shutil.which("wsl"):
        print("  SKIPPED: no WSL here - the consoles' own rule is compiled there")
        return
    theirs = console_rule([(k, d, ",".join(pr)) for k, d, pr in cases])
    diff = [(c, a or "taken", b or "taken") for c, a, b in zip(cases, mine, theirs) if a != b]
    check("packs: the generator's rule for a pack's folder is shared/pms_zplan.h's own, case for case, name for "
          "name", len(theirs) == len(cases) and not diff, "%d of %d differ: %r" % (len(diff), len(cases), diff[:4]))


# --------------------------------------------------------------------------------------------- #
# fields: every 4.0.0 field reaches the catalogue                                                #
# --------------------------------------------------------------------------------------------- #
def t_fields(texts):
    print("\n-- fields")
    tree = make_payload_tree(os.path.join(tmpdir("fields"), LEGACY))
    write(os.path.join(tree, "Homebrews", "PS4", "VCFG", "vcfg.pkg"),
          PB.cnt(title="Config Tool", title_id="VCFG00001", category="gd", app_ver="01.00"))
    m = load_text(GEN, texts[GEN], "_pt_gen_fields")
    cat = P.build(tree, CURATED)
    used = set(f for grp in ("payloads", "homebrews") for c in CURATED[grp].values() if isinstance(c, dict)
               for f in m.FIELDS_400 if c.get(f) is not None)
    # (REWRITTEN 4.0.0: local_only is a field no entry uses today - Leonida Menu comes with the app. Its rules stay.)
    check("fields: curated.json uses every field the generator follows (control)",
          used | {"local_only"} == set(m.FIELDS_400),
          sorted(set(m.FIELDS_400) ^ used))
    rows = [(i["id"], i["platform"], m.entry_key(i, CURATED)) for i in cat["items"]]
    check("fields: a scanned row and an offer are traced to the entry they were made from",
          ("ftpsrv", "PS5", "ftpsrv") in rows and ("kraken-mount", "PS5", "kraken-mount") in rows
          and ("switchlauncher", "PS5", "switchlauncher") in rows and ("onefamily", "PS4", "XBOX00001") in rows
          and any(k == "VCFG00001" for _i, _p, k in rows)
          and any(i == "some-unknown-thing" and not k for i, _p, k in rows), rows[:60])
    check("fields: every 4.0.0 field of every entry is on every one of its rows", m.lost_fields(cat, CURATED) == [],
          m.lost_fields(cat, CURATED)[:12])
    # THE SHIPPED COPY OF THE CURATED TABLE. What no row carries and no rescan reads stays in curated.json; what
    # a rescan on any PC is made from has to be there, or the live panel and the shipped one drift apart.
    kept = P.CURATED_FIELDS
    ship = m.shipped_curated(CURATED)
    off = ["%s/%s: %s" % (g, k, sorted(set(c) ^ set(ship[g].get(k) or {})))
           for g in ("payloads", "homebrews") for k, c in CURATED[g].items()
           if (ship[g].get(k) or {}) != dict((f, v) for f, v in c.items() if f in kept or f[:5] != "note_")]
    gone = set(f for g in ("payloads", "homebrews") for c in CURATED[g].values() for f in c) - set(
        f for g in ("payloads", "homebrews") for c in ship[g].values() for f in c)
    check("fields: the shipped copy of the curated table leaves out the _README and the notes no row carries, and "
          "nothing else",
          not off and "_README" not in ship and "_README" in CURATED and ship["ignore"] == CURATED["ignore"]
          and {"note_marker", "note_assets", "note_version"} <= gone and all(f[:5] == "note_" for f in gone)
          and ship["payloads"]["pldmgr"].get("note_update"), (off[:4], sorted(gone)[:40]))
    again = P.build(tree, ship)
    check("fields: a rescan with the shipped copy makes the same rows as with curated.json",
          again["items"] == cat["items"] and again["counts"] == cat["counts"] and len(cat["items"]) > 40,
          [a["id"] for a, b in zip(again["items"], cat["items"]) if a != b][:8])
    made = os.path.join(WORK, "fields-ship.json")
    with captured() as buf:
        rc = m.main(["--src", tree, "--out", made])
    doc = json.loads(read_abs(made)) if os.path.exists(made) else {}
    check("fields: the generator writes that copy into the catalogue",
          rc == 0 and doc.get("curated") == ship and doc.get("items") == cat["items"], (rc, buf.getvalue()[-400:]))
    cut = json.loads(json.dumps(cat))
    for it in cut["items"]:
        if it["id"] == "kraken-mount":
            it.pop("conflicts", None)
        if it["id"] == "ftpsrv" and it["platform"] == "PS5":
            it["section"] = "games"
    want = ["payload/PS5/ftpsrv: section", "payload/PS5/kraken-mount: conflicts"]
    check("fields: a field left behind, or changed on the way, is named with its row",
          sorted(m.lost_fields(cut, CURATED)) == want, m.lost_fields(cut, CURATED)[:12])
    # 4.0.3: the tooltip's must and the firmware rule's fw_upto are copied to every row as well, and a row without them named
    cut3 = json.loads(json.dumps(cat))
    for it in cut3["items"]:
        if it["id"] == "kraken-mount":
            it.pop("must", None)
            it.pop("fw_upto", None)
    used3 = set(f for grp in ("payloads", "homebrews") for c in CURATED[grp].values() if isinstance(c, dict)
                for f in m.FIELDS_403 if c.get(f) is not None)
    check("fields: 4.0.3's must and fw_upto are on every row of their entry, and a row that lost them is named",
          used3 == set(m.FIELDS_403) == {"must", "fw_upto"} and set(m.FIELDS_403) <= set(P.CURATED_FIELDS)
          and sorted(m.lost_fields(cut3, CURATED)) == ["payload/PS5/kraken-mount: must, fw_upto"],
          (sorted(used3), m.lost_fields(cut3, CURATED)[:6]))
    fresh = os.path.join(WORK, "fields-out.json")
    real = P.build
    try:
        P.build = lambda src, curated, known=None: json.loads(json.dumps(cut))
        with captured() as buf:
            rcs = [m.main(["--src", tree, "--out", fresh]), m.main(["--check", "--src", tree, "--out", fresh])]
    finally:
        P.build = real
    check("fields: a catalogue that lost a field is never written and passes no --check",
          rcs == [1, 1] and not os.path.exists(fresh) and all(buf.getvalue().count(w) == 2 for w in want)
          and "apply_curated() and in _offer_row()" in buf.getvalue(), (rcs, buf.getvalue()[-600:]))


# --------------------------------------------------------------------------------------------- #
# local: a payload nobody publishes is never carried                                             #
# --------------------------------------------------------------------------------------------- #
def t_local(texts):
    print("\n-- local")
    # REWRITTEN 4.0.0: on an invented entry (Leonida Menu comes with the app now).
    tree = make_payload_tree(os.path.join(tmpdir("local"), LEGACY))
    mark = "LONELY TOOL 1 "
    cur = os.path.join(tmpdir("local-curated"), "curated.json")
    with io.open(cur, "w", encoding="utf-8") as f:
        f.write(json.dumps(changed(("payloads", "lonely-tool", "local_only", True),
                                   ("payloads", "lonely-tool", "marker", mark))))
    write(os.path.join(tree, "Payloads", "PS5", "Renamed", "kstuff.elf"), fake_elf(mark, "lk"))
    write(os.path.join(tree, "Payloads", "PS5", "Lonely", "lonely-tool.elf"), fake_elf(mark, "ll"))
    rc, lines, files, _rows = spb_run(texts, tree, "local", curated=cur)
    said = [ln for ln in lines if "PS5/lonely-tool.elf (local_only: nothing publishes it" in ln]
    check("local: sync_payload_bins copies no local_only payload, not even one renamed after an embedded payload, "
          "and says why",
          rc == 0 and len(said) == 2 and "ps5-payloads/ftpsrv.elf" in files
          and not [f for f in files if "kstuff" in f or "lonely" in f], (rc, said, sorted(files), lines[-6:]))


# --------------------------------------------------------------------------------------------- #
# carried: what nobody publishes comes with the app (4.0.0)                                      #
# --------------------------------------------------------------------------------------------- #
LEO = CUR_P["leonidaloader"]
LEO_DIR = os.path.join(ROOT, "ps5-app", "onconsole", "payloads")


def leo_elf(ver, built, seed="leo"):
    """A build of it, as far as anything here can tell."""
    return fake_elf("%s1.8, menu %%s, built %s\0==== Leonida menu v%s boot" % (LEO["marker"], built, ver), seed)


def leo_cat(rel):
    """A catalogue that says this PC's folder holds the item at `rel`."""
    p = os.path.join(tmpdir("carried-cat"), "cat.json")
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(json.dumps({"items": [{"id": "leonidaloader", "kind": "payload", "platform": "PS5", "have": True,
                                       "file": os.path.basename(rel), "path": rel, "repo": None,
                                       "bundled": LEO["bundled"]["PS5"]}]}))
    return p


def t_carried(texts):
    print("\n-- carried")
    m = load_text(GEN, texts[GEN], "_pt_gen_carried")
    leo = ("payloads", "leonidaloader")

    def said(cur, *words):
        out = m.refusals(cur)
        return len(out) == 1 and all(w in out[0] for w in words), out
    got = [said(changed(leo + ("bundled", {"PS5": "carried/PS5/not-there.elf"})), "leonidaloader", "does not hold"),
           said(changed(leo + ("bundled", {"PS4": "carried/PS5/leonidaloader.elf"}), leo + ("bundled_in", None)),
                "does not hold for PS4"),                         # (4.0.3: and no bundled_in for a PS5 file it no longer names)
           said(changed(leo + ("bundled", {"PS5": "carried/PS5/../payload_bundle.h"})), "does not hold"),
           said(changed(leo + ("bundled", {"PS5": "carried/PS5/leonida"})), "does not hold"),
           said(changed(leo + ("bundled", {"PS5": "carried/PS5/ftpsrv.elf"})), "does not have its marker"),
           said(changed(leo + ("bundled_with", {"PS5": "carried/PS5/nowhere"})), "bundled_with", "does not hold"),
           said(changed(leo + ("bundled_with", {"PS5": "seed/PS5/leonida"})), "a folder inside this app")]
    check("carried: an entry whose carried file or folder is not in the repository, is another console's, or is not "
          "its payload, is refused", all(g for g, _o in got), [o for g, o in got if not g])
    got = [said(changed(leo + ("repo", "some/project")), "leonidaloader", "never embed what can be fetched"),
           said(changed(leo + ("source_index", "https://example.org/")), "never embed what can be fetched")]
    got = [(bool(o) and all("never embed" in x for x in o), o) for _g, o in got]
    check("carried: a carried entry that also names where it is published is refused", all(g for g, _o in got), got)
    dest = "/data/leonida/language.json"
    got = [said(changed(leo + ("data_files", {"language.json": {"dest": dest, "merge": "newest"}})), "merge is 'newest'"),
           said(changed(leo + ("data_files", {"CHANGELOG.txt": {"dest": dest, "merge": "filled"}})), "no JSON object"),
           said(changed(leo + ("make_dirs", ["/user/leonida"])), "make_dirs"),
           said(changed(leo + ("make_dirs", "/data/leonida/player")), "make_dirs"),
           said(changed(("payloads", "vi-patch", "make_dirs", ["/data/x"])), "vi-patch", "make_dirs")]
    check("carried: a merge nobody knows, a carried file that is no list of texts, a folder to make outside /data - "
          "refused", all(g for g, _o in got), [o for g, o in got if not g])
    real, cfgf = LEO["data_files"]["language.json"], LEO["data_files"]["webrender.cfg"]
    got = [said(changed(leo + ("data_files", {"language.json": dict(real, was=w)})), "was is") for w in
           ("/user/x.json", real["dest"], "", ["/data/x"], "/data/a/../x")]
    got += [said(changed(leo + ("data_files", {"webrender.cfg": dict(cfgf, was="/data/x.cfg")})), "was is")]
    got += [said(changed(leo + ("data_files", {"webrender.cfg": dict(cfgf, **{"in": w})})), "in is") for w in
            ("", "..", "a/b", "C:", 3)]
    got += [said(changed(leo + ("data_files", {"webrender.cfg": dict(cfgf, lines=w)})), "lines is") for w in ([], "token", [""], [1])]
    check("carried: an earlier place that is none, a folder beside the file that is a path and lines that are no names are refused",
          all(g for g, _o in got) and not m.refusals(changed()), [o for g, o in got if not g])   # (and the real entry's are taken)

    # ---- the repository, the two builds and the catalogue are about one file
    elf = os.path.join(LEO_DIR, "leonidaloader.elf")
    row = next((i for i in json.loads(read("web/assets/payloads-catalog.json"))["items"]
                if i.get("id") == "leonidaloader"), {})
    sha = P.sha256(elf)
    ver, built = P.build_facts(elf, LEO["ver_re"])
    kv = json.loads(read("assets/payloads/known-versions.json"))["versions"]
    check("carried: the shipped catalogue's row, its known version and the file in the repository are one build",
          row.get("sha256") == sha and row.get("have") is True and row.get("version") == ver and ver and built
          and re.sub(r"-[0-9]+$", "", (kv.get(sha) or {}).get("version") or "") == "v" + ver and kv[sha]["from"] == "",
          (row.get("sha256"), sha, row.get("version"), ver, built, kv.get(sha)))
    names = [v["version"] for v in kv.values() if not v.get("from") and v["asset"].endswith(".elf")]
    check("carried: no two builds of it have one name - a console ranks them by that alone, so a file published again under "
          "the version it had is \"v<version>-2\"", len(names) >= 3 and len(set(names)) == len(names), names)
    spec = read("companion/PKG-MUTANT-SHOP.spec")
    import check_stale_exe as CSE
    names = sorted(a for a, _d, _w in CSE.CARRIED)
    check("carried: the exe brings the same file and everything published beside it, and a built one without them is "
          "called incomplete",
          "('../ps5-app/onconsole/payloads/leonidaloader.elf', 'carried/PS5')" in spec
          and "('../ps5-app/onconsole/payloads/leonida', 'carried/PS5/leonida')" in spec
          and names == ["carried/PS5/leonida/" + n for n in P.beside_files(os.path.join(LEO_DIR, "leonida"))]
          + ["carried/PS5/leonidaloader.elf"] and "carried/PS5/leonida/LeonidaWebServer/server.mjs" in names
          and all(os.path.isfile(d) for _a, d, _w in CSE.CARRIED)
          and sum(1 for ms, _w in CSE.NEED if any(b"carried/" in x for x in ms)) == len(names), names)
    spb = load_text(SPB, texts[SPB], "_pt_spb_carried")
    # REWRITTEN 4.0.3: the PS5 build no longer embeds the Leonida Menu (its v0.7.1 does not fit; the exe carries it), so its
    # one packed row is ShadowMountPlus for 14.xx (4.0.2, payloads/fw14/, packed for size) - held to the same: what a console
    # is told is the file's, never its .z's.
    smp14 = os.path.join(LEO_DIR, "fw14", "shadowmountplus.elf")
    vrow = [(f, v, h) for f, v, h, lo, _hi in (spb.version_rows_fw("PS5") or []) if f == "shadowmountplus.elf" and lo >= 1400]
    check("carried: the version and sha256 a console is told of a packed payload are the file's",
          vrow == [("shadowmountplus.elf", (kv.get(P.sha256(smp14)) or {}).get("version"), P.sha256(smp14))]
          and [os.path.relpath(a, LEO_DIR).replace(os.sep, "/") for a, _b in spb.packed_rows("PS5")] == ["fw14/shadowmountplus.elf"]
          and ("shadowmountplus.elf", "payloads/fw14/shadowmountplus.elf") in (spb.bundle_rows("PS5") or [])
          and not [r for r in (spb.version_rows("PS5") or []) if r[0] == "leonidaloader.elf"], vrow)
    check("carried: the packed copy in the repository is that file, and well under half its size (and the menu the exe "
          "alone carries is packed nowhere)",
          spb.unpacks_to(smp14 + ".z", smp14) and os.path.getsize(smp14 + ".z") * 2 < os.path.getsize(smp14)
          and not os.path.exists(elf + ".z"), (os.path.getsize(smp14 + ".z"), os.path.getsize(smp14)))

    # ---- the generator, on a folder whose copy is older than the one in the repository, and on one whose is newer
    tree = make_payload_tree(os.path.join(tmpdir("carried-old"), MERGED))
    got = []
    for old in ("0.1b", "99.1"):
        at = os.path.join(tree, "Game Mods", "PS5", "GTA 6", "LeonidaLoader_v%s.elf" % old)
        write(at, leo_elf(old, "Dec  3 2026 02:17:46"))
        made = os.path.join(WORK, "gen-carried.json")
        with captured():
            rc = m.main(["--src", tree, "--out", made])
        r = next((i for i in json.load(io.open(made, encoding="utf-8"))["items"] if i["id"] == "leonidaloader"), {})
        got.append((rc, r.get("version"), r.get("path"), r.get("sha256"), r.get("size"), r.get("have")))
        want = P.sha256(at), os.path.getsize(at)
        os.remove(at)
    check("carried: the catalogue lists the build this app carries where the folder's is older, and the folder's where that one is newer",
          got == [(0, ver, "Game Mods/PS5/GTA 6/LeonidaLoader_v%s.elf" % ver, sha, os.path.getsize(elf), True),
                  (0, "99.1", "Game Mods/PS5/GTA 6/LeonidaLoader_v99.1.elf") + want + (True,)], got)

    # ---- sync_payload_bins
    tree = make_payload_tree(os.path.join(tmpdir("carried"), MERGED))
    rel = "Game Mods/PS5/GTA 6/LeonidaLoader_v0.6b.elf"
    at = os.path.join(tree, *rel.split("/"))
    newer = leo_elf("0.6b", "Dec 20 2026 10:00:00")
    write(at, newer)

    def take(body, base=None):
        write(at, body)
        s = load_text(SPB, texts[SPB], "_pt_spb_take")
        s.DEST = {"PS5": tmpdir("carried-dest"), "PS4": tmpdir("carried-dest4")}
        s.CATALOG = leo_cat(rel)
        if base is not None:
            write(os.path.join(s.DEST["PS5"], "leonidaloader.elf"), base)
        return [(pl, nm) for pl, nm, p in s.wanted(tree)[0] if nm == "leonidaloader.elf" and p == at]
    mine = leo_elf("0.5b", "Dec  3 2026 02:17:46")
    check("carried: the folder's copy of a carried game item is the one the builds take, from Game Mods",
          take(newer, mine) == [("PS5", "leonidaloader.elf")] and take(newer) == [("PS5", "leonidaloader.elf")]
          and take(mine, mine) == [("PS5", "leonidaloader.elf")], (take(newer, mine), take(newer)))
    late = leo_elf("0.5b", "Dec  4 2026 09:00:00", "late")
    check("carried: ...but never an older one over it, by its version or - at one version - by the day it was built",
          take(mine, newer) == [] and take(mine, late) == [] and take(late, mine) == [("PS5", "leonidaloader.elf")],
          (take(mine, newer), take(mine, late), take(late, mine)))
    box = tmpdir("carried-pack")
    s = load_text(SPB, texts[SPB], "_pt_spb_pack")
    write(os.path.join(box, "payloads", "x.elf"), newer)
    write(os.path.join(box, "payload_bundle.h"),
          b'PB_INCBIN(pb_x, "payloads/x.elf.z")\nstatic const pb_entry_t R[] = {\n'
          b'  { "x", "x.elf", 0, 0, 0, pb_x, pb_x_end, 1 },\n};\n')
    s.BUNDLE = {"PS5": os.path.join(box, "payload_bundle.h")}
    z = os.path.join(box, "payloads", "x.elf.z")
    with captured():
        seen = [len(s.sync_packed(True)), os.path.exists(z), len(s.sync_packed(False)), s.unpacks_to(z, z[:-2]),
                len(s.sync_packed(True))]
        whole = open(z, "rb").read()
        for bad in (whole[:-40], whole + b"tail", b"", b"not deflate at all"):
            write(z, bad)
            seen.append((len(s.sync_packed(True)), len(s.sync_packed(False)), open(z, "rb").read() == whole))
    check("carried: a packed copy that does not unpack to exactly its file is made again, and --check fails on it",
          seen == [1, False, 1, True, 0] + [(1, 1, True)] * 4, seen)
    write(os.path.join(box, "payload_bundle.h"),
          b'PB_INCBIN(pb_x, "payloads/x.elf.z")\nstatic const pb_entry_t R[] = {\n'
          b'  { "x", "x.elf", 0, 0, 0, pb_x, pb_x_end },\n};\n')
    err = ""
    try:
        s.packed_rows("PS5")
    except ValueError as e:
        err = str(e)
    check("carried: a row that embeds a packed file and does not say so is an error, not a payload", "says packed is 0" in err,
          err)

    # ---- the size a console takes
    top = re.search(r"#define PLACE_MAX_BYTES \((\d+)LL << 20\)", read("ps5-app/onconsole/server.c"))
    sh = read("ps5-app/onconsole/build-wsl.sh")
    gate = re.search(r"^ELF_MAX=\$\(\((\d+) \* 1024 \* 1024\)\)$", sh, re.M)
    size = os.path.getsize(os.path.join(ROOT, "ps5-app", "onconsole", "PKG-MUTANT-SHOP.elf"))
    check("carried: the PS5's build stops two MiB under what a console takes as a payload, after its link, and the "
          "built one is under that",
          bool(top and gate) and int(gate.group(1)) == int(top.group(1)) - 2 and size < int(gate.group(1)) << 20
          and sh.index("-o \"$HERE/PKG-MUTANT-SHOP.elf\"") < sh.index("ELF_MAX=") < sh.index("-ge \"$ELF_MAX\"")
          < sh.index('echo "BUILT:'), (top and top.group(0), gate and gate.group(0), size))


# --------------------------------------------------------------------------------------------- #
# drift: what tools/test_marker_drift.py asks, and what it calls a drift                         #
# --------------------------------------------------------------------------------------------- #
def t_drift(texts):
    print("\n-- drift")
    m = load_text(DRIFT, texts[DRIFT], "_pt_drift")
    asked = set((i, pl) for i, pl, _it in m.entries())
    check("drift: every payload with a marker and an upstream is asked, on the consoles that get it - the bundled "
          "ones that name no console too, and never a local_only, a source-only or a retired one",
          {("webkit-autoloader-installer", "PS5"), ("ftpsrv", "PS5"), ("ftpsrv", "PS4"), ("pldmgr", "PS5"),
           ("ps4debug-ng", "PS4"), ("pswloader", "PS5"), ("pkg-mutant-shop", "PS4")} <= asked
          and not {("webkit-autoloader-installer", "PS4"), ("pldmgr", "PS4"), ("ps4mount", "PS4")} & asked
          and not [i for i, _p in asked if CUR_P[i].get("local_only") or CUR_P[i].get("source_only") or CUR_P[i].get("retired")]
          and len(set(i for i, _p in asked)) == len([1 for c in CUR_P.values() if isinstance(c, dict) and not c.get("retired")
                                                     and c.get("marker") and c.get("repo") and not c.get("source_only")])
          # (4.0.3: every bundled entry that is one console's names it now - CONTRACT 4.4 - so the rule for one that names
          #  none is asked of Payload Manager's entry without its platform, as it was until 4.0.3: the PS5 alone carries it)
          and m.consoles_of("pldmgr", dict((k, v) for k, v in CUR_P["pldmgr"].items() if k != "platform"), CUR_P) == ["PS5"],
          sorted(asked))

    got = m.downloads()
    asked = set((i, pl) for i, pl, _it in got)
    # REWRITTEN 4.0.0: ...nor one this app brings itself (Leonida Menu, which was the local_only one), nor a retired one.
    none = set(k for k, c in CUR_P.items() if c.get("ours") or c.get("source_only") or c.get("local_only") or c.get("retired")
               or "carried/" in json.dumps(c.get("bundled") or ""))
    check("drift: every entry the app downloads is asked whose build it takes, apps too, and never our own, a "
          "source-only or a local_only one",
          {("onionhen", "PS5"), ("playden", "PS5"), ("ps-patch-system", "PS5"), ("onefamily", "PS4"),
           ("itemzflow-game-manager", "PS4"), ("itemzflow-game-manager", "PS5")} <= asked
          and not [i for i, _p in asked if i in none] and none >= {"pkg-mutant-shop", "leonidaloader"}
          and not [it["id"] for _i, _p, it in got if it.get("source_only") or not (it.get("repo") or P.source_key(it))],
          sorted(asked))

    def run_drift(pays, files, tags=None, apps=None, rels=None):
        """main() over a made-up catalogue: `files` {entry: bytes, None = unreachable}, `rels` {entry: the
        release answer itself, whose files the real pick_asset chooses from}. (rc, output)"""
        saved = (P.upstream_lanes, P.pick_asset, P.fetch_file, m.curated_payloads, m.curated_apps)
        try:
            m.curated_payloads = lambda: pays
            m.curated_apps = lambda: apps or {}

            def lanes(it, **_k):
                if (rels or {}).get(it["id"]):
                    return json.loads(json.dumps(rels[it["id"]])), []
                if files.get(it["id"]) is None:
                    return {"error": "no network", "error_code": "offline"}, []
                return {"tag": (tags or {}).get(it["id"], "v1.2")}, []

            def fetch(url, part, **_k):
                with io.open(part, "wb") as f:
                    f.write(files[url])
                return True, len(files[url]), {}
            P.upstream_lanes, P.fetch_file = lanes, fetch
            if not rels:
                P.pick_asset = lambda rel, it: {"name": it["id"] + ".elf", "url": it["id"], "size": 0}
            with captured() as buf:
                rc = m.main([])
            return rc, buf.getvalue()
        finally:
            P.upstream_lanes, P.pick_asset, P.fetch_file, m.curated_payloads, m.curated_apps = saved

    def entry(marker, **kw):
        return dict({"title": marker, "platform": "PS5", "repo": "x/" + marker.split()[0].lower(), "ext": ".elf",
                     "asset": marker.split()[0].lower(), "marker": marker, "catalog": True}, **kw)

    def elf(*strings):
        return b"\x7fELF" + b"\0" * 60 + b"\0".join(x.encode() for x in strings) + b"\0"
    pays = {"base": entry("BASE marker"), "built": entry("BUILT marker", overrides=["base"],
                                                        ver_re="BUILT v([0-9][0-9.]*)")}
    good = {"base": elf("BASE marker"), "built": elf("BASE marker", "BUILT marker", "BUILT v1.2")}
    rc, out = run_drift(pays, good)
    check("drift: two releases that are what the catalogue says are no drift - one of them built from the other, "
          "with its marker inside and an overrides edge (control)",
          rc == 0 and out.count("  ok     ") == 2 and "OK (2 checked, 0 not reachable, 0 drifted)" in out, out)
    rc, out = run_drift(pays, dict(good, built=elf("BASE marker", "BUILT marker", "/app/1.2/vendor")))
    check("drift: a release whose version ver_re no longer reads is a drift (the WebKit installer, 0.8.0)",
          rc == 1 and "built PS5: v1.2 built.elf has no version its ver_re reads" in out, out)
    rc, out = run_drift(pays, good, {"built": "v1.3"})
    rc2, out2 = run_drift(pays, good, {"built": "v1.2.0-fix", "base": "nightly-2026-12-02"})
    check("drift: a version inside that is not its release's number is a drift; the same number written another way "
          "is not (control)", rc == 1 and "says version 1.2 inside, and its release is v1.3" in out and rc2 == 0,
          (out, out2))
    rc, out = run_drift(pays, dict(good, base=elf("BASE renamed")))
    check("drift: a release without its entry's marker is a drift",
          rc == 1 and "base PS5: v1.2 base.elf does not carry the marker 'BASE marker'" in out, out)
    stolen = {"base": entry("BASE marker that is longer"), "built": entry("BUILT marker")}
    rc, out = run_drift(stolen, {"base": elf("BASE marker that is longer"),
                                 "built": elf("BASE marker that is longer", "BUILT marker")})
    check("drift: a release that is identified as another entry, whose marker it carries too, is a drift",
          rc == 1 and "built PS5: v1.2 built.elf is identified as base - it carries the marker of base and built" in out
          and out.count("  DRIFT  ") == 1, out)
    byl = {"base": entry("BASE marker"), "built": entry("BUILT marker that is longer")}
    rc, out = run_drift(byl, {"base": elf("BASE marker"), "built": elf("BASE marker", "BUILT marker that is longer")})
    check("drift: a release only the length of a marker tells from another entry is a drift",
          rc == 1 and "built PS5: v1.2 built.elf is told from base by nothing but the length of its marker" in out, out)
    rc, out = run_drift(dict(pays, gone=entry("GONE marker")), dict(good, gone=None))
    check("drift: a release that cannot be read is said and fails nothing",
          rc == 0 and "  ?      gone PS5: offline" in out and "(2 checked, 1 not reachable, 0 drifted)" in out, out)
    # WHOSE BUILD THE APP TAKES: a payload's nightly and an app's beta, each over a full release with its file...
    def listing_of(tag, pre, *older, **kw):
        ext = kw.get("ext", ".elf")
        one = lambda g, p, x=ext: {"tag": g, "prerelease": p, "published_at": "2026-12-0%d" % (len(g) % 9 + 1),   # noqa: E731
                                   "assets": [{"name": "base%s" % x, "url": "base", "size": 0}]}
        return dict(one(tag, pre), at=1, repo="x/base", older=[one(*o) for o in older])
    hen = {"base": entry("BASE marker")}
    app = {"BASE00001": {"title": "base app", "platform": "PS5", "repo": "x/base", "asset": "base", "ext": ".zip",
                         "title_id": "BASE00001", "catalog": True}}
    rc, out = run_drift(hen, {"base": elf("BASE marker")}, apps=app, rels={
        "base": listing_of("nightly-2026-12-02", True, ("v0.9.0", False)),
        "base-app": listing_of("v0.13.0-beta.2", True, ("v0.12.0", False), ext=".zip")})
    check("drift: a project whose full release has the entry's file while a pre-release is taken is a drift, for an "
          "app as for a payload",
          rc == 1 and "base PS5: nightly-2026-12-02 is a test build (a pre-release), and the full release v0.9.0" in out
          and "base-app PS5: v0.13.0-beta.2 is a test build" in out and out.count("  DRIFT  ") == 2, out)
    rc, out = run_drift(hen, {"base": elf("BASE marker")}, apps=app, rels={
        "base": listing_of("v10-alpha", True, ("v9-alpha", True)),
        "base-app": listing_of("v2-beta", True, ("v1", False, ".txt"), ext=".zip")})
    rc2, out2 = run_drift(hen, {"base": elf("BASE marker")}, rels={"base": listing_of("v1", False, ("v0-beta", True))})
    check("drift: a project with test builds only, or whose full release has no file of this entry, is taken as it "
          "is (control)", rc == 0 and rc2 == 0 and "0 drifted" in out and "0 drifted" in out2, (out, out2))
    # (4.0.3) THE PRE-RELEASE AN ENTRY'S fw_upto NAMES WAS READ ON PURPOSE: ftpsrv's 1.16.2-ng, the only build for PS5 14.24 to
    # 14.42 beside the full 1.16.1-ng, is taken as 4.0.2 took it - with stable_only every lane fell back to 1.16.1-ng, on 13.60
    # too. The same name written another way is that release; a newer pre-release than the one read is asked about again.
    read = {"base": entry("BASE marker", fw_upto="v1.1-beta", fw_range="-14.42")}
    rc, out = run_drift(read, {"base": elf("BASE marker")}, rels={"base": listing_of("v1.1-beta", True, ("v1.0", False))})
    rc2, out2 = run_drift(read, {"base": elf("BASE marker")}, rels={"base": listing_of("v1.2-beta", True, ("v1.0", False))})
    rc3, out3 = run_drift({"base": dict(read["base"], fw_upto="1.1-BETA")}, {"base": elf("BASE marker")},
                          rels={"base": listing_of("v1.1-beta", True, ("v1.0", False))})
    check("drift: the pre-release an entry's fw_upto names was read on purpose and is no drift, however the name is "
          "written - a newer one is (4.0.3)",
          rc == 0 and "0 drifted" in out and rc3 == 0 and "0 drifted" in out3
          and rc2 == 1 and "base PS5: v1.2-beta is a test build (a pre-release), and the full release v1.0" in out2,
          (out, out2, out3))
    ours = dict(pays, shop=entry("SHOP marker", ours=True, ver_re="SHOP ([0-9.]+)"))
    rc, out = run_drift(ours, dict(good, shop=elf("BASE marker", "BUILT marker", "SHOP marker", "SHOP 1.2")))
    rc2, out2 = run_drift(ours, dict(good, shop=elf("BASE marker", "BUILT marker", "SHOP marker")))
    check("drift: our own program carries every marker and is asked for its own and its version only",
          rc == 0 and rc2 == 1 and "shop PS5: v1.2 shop.elf has no version" in out2, (out, out2))


# --------------------------------------------------------------------------------------------- #
# the doctor                                                                                     #
# --------------------------------------------------------------------------------------------- #
DIG = dict(title_id="PPSA30552", title="A Game About Digging A Hole", content_version="01.100.000",
           cid="EP5049-PPSA30552_00-DIGGINGGAME00000")
UNSAFE = "Digging Game (fake) [site].pkg"
_SERVER = []


def server_module():
    if not _SERVER:
        import server as S                                            # noqa: E402
        S.payload_engine.live_catalog = lambda cfg, web: ({"items": []}, "")
        S._real_print = lambda *a, **k: None
        _SERVER.append(S)
    return _SERVER[0]


def scan_calls(text):
    """[(line, passes rename=False)] for every `<x>.scan(...)` call in a file."""
    out = []
    for n in ast.walk(ast.parse(text)):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "scan":
            good = any(k.arg == "rename" and isinstance(k.value, ast.Constant) and k.value.value is False
                       for k in n.keywords)
            out.append((n.lineno, good))
    return out


def _no_network(*_a, **_k):
    raise OSError("this test reaches no network")


def t_doctor(texts):
    print("\n-- doctor")
    S = server_module()
    D = load_text(DOCTOR, texts[DOCTOR], "_pt_doctor")
    D.api = _no_network
    D.tcp = lambda *a, **k: False
    D.lan_ip = lambda: "192.0.2.1"
    lib = tmpdir("doctor-lib")
    write(os.path.join(lib, UNSAFE), PB.fih(**DIG), 7200)
    cfg = {"library": {"local_paths": [lib], "main_root": os.path.join(WORK, "no-main")}, "consoles": []}
    err = ""
    with env(PMS_RENAME_START_S="0"), captured() as buf:
        try:
            D.diagnostics(cfg)
        except Exception as e:                                         # noqa: BLE001
            err = repr(e)
    check("doctor: a doctor run lists the library and renames nothing",
          not err and os.listdir(lib) == [UNSAFE] and "PPSA30552" in buf.getvalue(),
          (err, os.listdir(lib), buf.getvalue()[-500:]))
    ctl = tmpdir("doctor-control")
    write(os.path.join(ctl, UNSAFE), PB.fih(**DIG), 7200)
    with env(PMS_RENAME_START_S="0"), captured():
        S.Library({"library": {"local_paths": [ctl], "main_root": os.path.join(WORK, "no-main")}}).scan()
    check("doctor: the app's own scan renames that same file (control: the trap is armed)",
          os.listdir(ctl) != [UNSAFE] and len(os.listdir(ctl)) == 1, os.listdir(ctl))
    check("doctor: the scan rule flags a bare scan() and passes scan(rename=False) (control)",
          scan_calls("lib.scan()\n") == [(1, False)] and scan_calls("lib.scan(rename=False)\n") == [(1, True)])
    calls = scan_calls(texts[DOCTOR])
    check("doctor: every library scan in doctor.py passes rename=False",
          calls and all(g for _l, g in calls), calls)


# --------------------------------------------------------------------------------------------- #
# voice: these files are published with the source (CONTRACT R6)                                 #
# --------------------------------------------------------------------------------------------- #
# A workflow step is a capital W and a digit (the label a check name once carried); a person is
# R6's list. "owner/repo" is GitHub's own word for a project and stays. The patterns below cannot
# match their own source text (a word character stands before each), and every forbidden phrasing
# this file spells for a control or a perturbation is split, so the rule can scan this file too.
VOICE = (("workflow step", re.compile(r"\bW\d+[a-z]?\b")),
         ("person", re.compile(r"\b[Tt]he owner(?![/\w])|\bowner's\b|\bhis\b|\byou asked\b")))


def voice_hits(text):
    """[(line number, what, the line)] for every line of `text` that names a workflow step or a person."""
    out = []
    for n, ln in enumerate(text.splitlines(), 1):
        for what, rx in VOICE:
            if rx.search(ln):
                out.append((n, what, ln.strip()[:160]))
    return out


def t_voice(texts):
    print("\n-- voice")
    bad_lines = ("ORDER is test_payloads.py's (W" + "0 default_source_root).",
                 "a payload the own" + "er keeps but neither console carries",
                 "FAIL - the repo's copies are not the own" + "er's:",
                 "by the own" + "er's name.")
    fine_lines = ("the project that published those bytes, as owner/repo: the",
                  "GitHub matches owner and repo names in any case",
                  "    owners, want = {}, {}",
                  "PS5 and PS4 payloads (C7); this test pins it")
    check("voice: the rule sees a workflow step and a person, and lets owner/repo through (control)",
          all(voice_hits(s) for s in bad_lines) and not any(voice_hits(s) for s in fine_lines),
          ([s for s in bad_lines if not voice_hits(s)], [voice_hits(s) for s in fine_lines]))
    hits = dict((rel, voice_hits(texts[rel])) for rel in (GEN, SPB, SEED, DOCTOR, DRIFT, SELF))
    check("voice: no workflow step and no person in the five tools or this test",
          not any(hits.values()), dict((k, v) for k, v in hits.items() if v))


GROUPS = (("resolver", t_resolver), ("printed", t_printed), ("gen", t_gen), ("identity", t_identity),
          ("spb", t_spb), ("seed", t_seed), ("curated", t_curated), ("packs", t_packs), ("fields", t_fields),
          ("local", t_local), ("carried", t_carried), ("drift", t_drift), ("doctor", t_doctor),
          ("voice", t_voice))


def run(texts, only=None):
    del RESULTS[:]
    for name, fn in GROUPS:
        if only is None or name in only:
            try:
                fn(texts)
            except Exception as e:                                     # noqa: BLE001
                import traceback
                check("%s: the group ran to its end" % name, False, traceback.format_exc()[-1500:])
                print("  (%r)" % e)
    return list(RESULTS)


# --------------------------------------------------------------------------------------------- #
# perturbations - each must turn its named checks red                                            #
# --------------------------------------------------------------------------------------------- #
_LIT = 'os.path.join("C:" + os.sep, "Mutant Payloads & HomeBrews")'
PERTURB = [
    ("gen_payload_catalog asks its own 3.99.5 folder literal instead of the resolver", GEN,
     "    return P.default_source_root(), why\n", "    return %s, why\n" % _LIT, ("resolver",),
     ["resolver: gen_payload_catalog reads the folder payloads.default_source_root() names",
      "resolver: no tool spells a payloads folder of its own",
      "resolver: gen_payload_catalog follows PMS_PAYLOAD_SRC through the resolver"]),
    ("sync_payload_bins asks its own 3.99.5 folder literal instead of the resolver", SPB,
     "    return P.default_source_root(), why\n", "    return %s, why\n" % _LIT, ("resolver",),
     ["resolver: sync_payload_bins reads the folder payloads.default_source_root() names",
      "resolver: no tool spells a payloads folder of its own",
      "resolver: sync_payload_bins follows PMS_PAYLOAD_SRC through the resolver"]),
    ("sync_seed asks its own 3.99.5 folder literal instead of the resolver", SEED,
     "    return P.default_source_root(), why\n", "    return %s, why\n" % _LIT, ("resolver",),
     ["resolver: sync_seed reads the folder payloads.default_source_root() names",
      "resolver: no tool spells a payloads folder of its own",
      "resolver: sync_seed follows PMS_PAYLOAD_SRC through the resolver"]),
    ("gen_payload_catalog no longer prints the folder it read", GEN,
     '    print("gen_payload_catalog: reading %s (%s)" % (src, why))\n', "", ("printed",),
     ["printed: gen_payload_catalog says which folder it read, and why"]),
    ("sync_payload_bins no longer prints the folder it read", SPB,
     '    print("sync_payload_bins: reading %s (%s)" % (folder, why))\n', "", ("printed",),
     ["printed: sync_payload_bins says which folder it read, and why"]),
    ("sync_seed no longer prints the folder it read", SEED,
     '    print("sync_seed: reading %s (%s)" % (src_root, why))\n', "", ("printed",),
     ["printed: sync_seed says which folder it read, and why"]),
    ("gen_payload_catalog's missing-folder failure removed (build's bare SystemExit answers)", GEN,
     "    if not os.path.isdir(src):\n", "    if False:\n", ("gen",),
     ["silent: gen_payload_catalog without its folder fails and says what to do (check and write)"]),
    ("gen_payload_catalog's empty-catalogue refusal removed", GEN,
     "    if not n:\n", "    if False:\n", ("gen",),
     ["silent: gen_payload_catalog refuses a folder that holds nothing (no empty catalogue written, "
      "--check says why)"]),
    ("describe_diff names nothing", GEN,
     "    if len(out) > limit:\n", "    out = []\n    if len(out) > limit:\n", ("gen",),
     ["gen: a stale --check names the item and the field that changed"]),
    ("our own build's checksum follows every build again", GEN,
     "    keep_own_facts(cat, read_catalogue(a.out))\n", "", ("gen",),
     ["gen: our own rows keep their sha256 and size at one version, every other row and a new version do not"]),
    ("gen_payload_catalog writes the folder's own name into source_name", GEN,
     "    cat = P.build(src, curated)\n",
     "    cat = P.build(src, curated)\n    cat['source_name'] = os.path.basename(os.path.normpath(src))\n",
     ("identity",),
     ["identity: gen_payload_catalog makes the same catalogue byte for byte from the 3.99.5 folder and "
      "the merged Mutant Shop tree"]),
    ("sync_payload_bins walks the whole folder instead of Payloads\\<console>", SPB,
     '        base = os.path.join(src, "Payloads", plat)\n', "        base = src\n", ("identity",),
     ["identity: sync_payload_bins copies and writes the same files from the 3.99.5 folder and the merged "
      "tree (Games and Game Mods untouched)"]),
    ("sync_payload_bins' missing-folder failure removed (the old \"no payloads to copy\" pass)", SPB,
     "        if n:\n", "        if False:\n", ("spb",),
     ["silent: sync_payload_bins --check fails without the folder the catalogue came from",
      "silent: sync_payload_bins writes nothing without the folder the catalogue came from"]),
    ("sync_seed's missing-folder failure removed", SEED,
     "    if not os.path.isdir(src_root) and held:\n", "    if False:\n", ("seed",),
     ["silent: sync_seed --check fails without the folder the catalogue came from",
      "silent: sync_seed removes nothing from the store without the folder"]),
    ("sync_seed's per-file MISSING removed (a held seed file that is gone reads \"absent\")", SEED,
     "            if path in held:\n", "            if False:\n", ("seed",),
     ["silent: sync_seed fails when a file the catalogue says the folder holds is gone"]),
    ("sync_seed answers every failure with 'Run it without --check' again", SEED,
     '"Run it without --check." if fixable == bad else', '"Run it without --check." if True else',
     ("seed",),
     ["seed: a file gone from the folder is not answered with 'Run it without --check' (it cannot put "
      "that right)"]),
    ("doctor scans with rename=True again (lib.scan())", DOCTOR,
     "    lib.scan(rename=False)\n", "    lib.scan()\n", ("doctor",),
     ["doctor: a doctor run lists the library and renames nothing",
      "doctor: every library scan in doctor.py passes rename=False"]),
    ("this test's docstring names the resolver's order by a workflow step again", SELF,
     "\n             default_source_root() on a fake drive;",
     " (W" + "0 default_source_root)\n             default_source_root() on a fake drive;", ("voice",),
     ["voice: no workflow step and no person in the five tools or this test"]),
    ("sync_payload_bins names a person in its stale-copy failure again", SPB,
     "the repo's copies are not the folder's:", "the repo's copies are not the own" + "er's:", ("voice",),
     ["voice: no workflow step and no person in the five tools or this test"]),
    ("gen_payload_catalog's refusals are never asked", GEN,
     '    if bad:\n',
     '    if False:\n', ('curated',),
     ['curated: what is refused is written nowhere and passes no --check, every line of it said']),
    ('refusals takes a local_only entry whose repo is not null', GEN,
     'for f in ("bundled", "repo", "source_index")',
     'for f in ("bundled", "source_index")', ('curated',),
     ['curated: a local_only entry with a bundled, a repo that is not null or a source_index is refused']),
    ('refusals reads an empty repo as none', GEN,
     'if c.get(f) is not None]\n            if named:',
     'if c.get(f)]\n            if named:', ('curated',),
     ['curated: a local_only entry with a bundled, a repo that is not null or a source_index is refused']),
    ('refusals takes a game payload with a top-level title_id', GEN,
     '            if group == "payloads" and own:\n',
     '            if False:\n', ('curated',),
     ["curated: a game item that claims the title id of a game is refused - a payload with any top-level "
      "title_id, an app whose own id is one of its game's"]),
    ("refusals does not look at an app's own id", GEN,
     '            elif group == "homebrews" and ids and (own or key.upper()) in ids:\n',
     '            elif False:\n', ('curated',),
     ["curated: a game item that claims the title id of a game is refused - a payload with any top-level "
      "title_id, an app whose own id is one of its game's"]),
    ("a ',' in a pack's folder is let through (the console reads the map as 'KEY:/path,KEY:/path')", GEN,
     '                if not why and "," in dest:\n',
     '                if False:\n', ('curated',),
     ["curated: a data pack's folder that the consoles' rule refuses is refused, with the rule's own name"]),
    ('a pack map of any length', GEN,
     '            if len(spec.encode("utf-8", "replace")) >= PACK_SPEC_MAX:\n',
     '            if False:\n', ('curated',),
     ["curated: a data pack's folder that the consoles' rule refuses is refused, with the rule's own name"]),
    ('protected_folders leaves out rom_homes', GEN,
     '        found += [("", p, "rom_homes") for p in (c.get("rom_homes") or {}).values()]\n',
     '', ('curated',),
     ["curated: a pack folder that is, or holds, an entry's data folder, app root or games folder is "
      "refused (protected)"]),
    ('protected_folders leaves out app_root', GEN,
     '        if c.get("app_root"):\n',
     '        if False:\n', ('curated',),
     ["curated: a pack folder that is, or holds, an entry's data folder, app root or games folder is "
      "refused (protected)"]),
    ("a pack inside a folder this app or Payload Manager owns is let through", GEN,
     '                if not why and P.pack_dest_ours(dest):\n',
     '                if False:\n', ('curated',),
     ["curated: a pack folder that is inside /data/homebrew, /data/pkg-mutant-shop or /data/pldmgr is refused "
      "(ours); one whose name only starts alike is not (control)"]),
    ("a pack inside another pack's folder is let through", GEN,
     'if dest == dest2 or dest.startswith(dest2 + "/") or dest2.startswith(dest + "/"):',
     'if dest == dest2:', ('curated',),
     ["curated: a pack folder inside, around or equal to another entry's pack folder is refused "
      "(nested); a sibling whose name only starts alike is not (control)"]),
    ('a pack beside another whose name only starts alike is refused', GEN,
     'dest2.startswith(dest + "/"):',
     'dest2.startswith(dest):', ('curated',),
     ["curated: a pack folder inside, around or equal to another entry's pack folder is refused "
      "(nested); a sibling whose name only starts alike is not (control)"]),
    ('any word may stand in stays', GEN,
     'if stays is not None and (stays not in STAYS or (stays == "game" and not (',
     'if stays is not None and (False or (stays == "game" and not (', ('curated',),
     ['curated: a `stays` no reader knows, or "game" on an item of no game, is refused - and so is a process name '
      "Payload Manager cannot show, or everybody's (payload)"]),
    ('any word may stand in game.resident', GEN,
     'res is not None and (res is not True or ', 'res is not None and (', ('curated',),
     ['curated: a game item that goes on when its game is closed says `resident`: true - never an app, and never beside '
      '`stays` "game", which says that it ends with it']),
    ('...and beside stays "game", which says the opposite', GEN,
     ' or stays == "game"):\n', '):\n', ('curated',),
     ['curated: a game item that goes on when its game is closed says `resident`: true - never an app, and never beside '
      '`stays` "game", which says that it ends with it']),
    # (4.0.3: the two lines at the top of this file named these, and no entry here was them - so a run never made them)
    ("gen_payload_catalog does not look at `retired`", GEN,
     '        if c.get("retired") is not None:\n            why = retired_refusal(group, key, c, curated)\n',
     '        if False:\n            why = retired_refusal(group, key, c, curated)\n', ('curated',),
     ["curated: a retired entry names another payload of its stem and console that stands, what its own bytes are told "
      "by, and is neither offered nor carried (control: the real one is)"]),
    ("test_marker_drift asks for a retired project's release", DRIFT,
     '        for plat in ([] if c.get("retired") else consoles_of(key, c, pays)):\n',
     '        for plat in consoles_of(key, c, pays):\n', ('drift',),
     ["drift: every payload with a marker and an upstream is asked, on the consoles that get it - the "
      "bundled ones that name no console too, and never a local_only, a source-only or a retired one"]),
    ("a blurb of any length (4.0.3)", GEN, "BLURB_MAX = 110 ", "BLURB_MAX = 999 ", ('curated',),
     ["curated: a tooltip says a blurb of 1 to 110 characters and a must of up to 90, with no path, web address, port or "
      "raw code, and an entry with a long needs has a must (4.0.3)"]),
    ("a console path in a tip is let through (4.0.3)", GEN, 'TIP_BANNED = ((re.compile(r"/(?:data|user|mnt)/"),',
     'TIP_BANNED = ((re.compile(r"(?!)"),', ('curated',),
     ["curated: a tooltip says a blurb of 1 to 110 characters and a must of up to 90, with no path, web address, port or "
      "raw code, and an entry with a long needs has a must (4.0.3)"]),
    ("a long needs may stand without a must (4.0.3)", GEN,
     '    if any(isinstance(s, str) and len(s) > MUST_MAX for s in said) and not', '    if False and not', ('curated',),
     ["curated: a tooltip says a blurb of 1 to 110 characters and a must of up to 90, with no path, web address, port or "
      "raw code, and an entry with a long needs has a must (4.0.3)"]),
    ("the tooltip gate is never asked (4.0.3)", GEN, "        out.extend(tip_refusals(group, key, c))\n", "", ('curated',),
     ["curated: a tooltip says a blurb of 1 to 110 characters and a must of up to 90, with no path, web address, port or "
      "raw code, and an entry with a long needs has a must (4.0.3)"]),
    ("a confirm_note is not read for a path (4.0.4)", GEN, '(("blurb", blurb), ("must", must), ("confirm_note", ask))',
     '(("blurb", blurb), ("must", must))', ('curated',),
     ["curated: the question a press asks (confirm_note) holds no path, web address, port or raw code (4.0.4)"]),
    ("fw_upto may be any word (4.0.3)", GEN, "or not P.version_parts(upto)[0]:", "or False:", ('curated',),
     ["curated: fw_upto is a version with a number beside fw_range or fw_since, and bundled_in says the exe for a console "
      "whose file this app carries (4.0.3)"]),
    ("bundled_in may say anything (4.0.3)", GEN, '                v != "exe" or not str(', '                False and not str(',
     ('curated',),
     ["curated: fw_upto is a version with a number beside fw_range or fw_since, and bundled_in says the exe for a console "
      "whose file this app carries (4.0.3)"]),
    ("the field check forgets 4.0.3's fields", GEN, "FIELDS_400 + FIELDS_402 + FIELDS_403", "FIELDS_400 + FIELDS_402",
     ('fields',), ["fields: 4.0.3's must and fw_upto are on every row of their entry, and a row that lost them is named"]),
    ('a process may be called payload', GEN,
     'in ("", "payload") or len(', 'in ("",) or len(', ('curated',),
     ['curated: a `stays` no reader knows, or "game" on an item of no game, is refused - and so is a process name '
      "Payload Manager cannot show, or everybody's (payload)"]),
    ('a process name of any length', GEN,
     'PROC_MAX = 19 ', 'PROC_MAX = 99 ', ('curated',),
     ['curated: a `stays` no reader knows, or "game" on an item of no game, is refused - and so is a process name '
      "Payload Manager cannot show, or everybody's (payload)"]),
    ('what an entry requires is never asked', GEN,
     '        why = requires_refusal(group, key, c, curated)\n', "        why = ''\n", ('curated',),
     ["curated: a `requires` that names no other payload of that console which can be started by itself is refused, at "
      "the top of an entry as in its game block (control: OnionHEN's kstuff and Leonida Menu's debugger)"]),
    ('one that requires another one itself may be required', GEN,
     '            if P.requires_of(need):\n', '            if False:\n', ('curated',),
     ["curated: a `requires` that names no other payload of that console which can be started by itself is refused, at "
      "the top of an entry as in its game block (control: OnionHEN's kstuff and Leonida Menu's debugger)"]),
    ("only an entry's own requires is asked, not its game block's", GEN,
     "    for v in (c.get(\"requires\"), game.get(\"requires\")):\n", "    for v in (c.get(\"requires\"),):\n", ('curated',),
     ["curated: a `requires` that names no other payload of that console which can be started by itself is refused, at "
      "the top of an entry as in its game block (control: OnionHEN's kstuff and Leonida Menu's debugger)"]),
    ('lost_fields is never asked', GEN,
     '    if lost:\n        print(',
     '    if False:\n        print(', ('fields',),
     ['fields: a catalogue that lost a field is never written and passes no --check']),
    ('lost_fields only looks for a field that is missing', GEN,
     'if isinstance(c, dict) and c.get(f) is not None and it.get(f) != c[f]]',
     'if isinstance(c, dict) and c.get(f) is not None and f not in it]', ('fields',),
     ['fields: a field left behind, or changed on the way, is named with its row']),
    ('entry_key does not find an offer', GEN,
     '        if ident == it.get("id"):\n',
     '        if False:\n', ('fields',),
     ["fields: a scanned row and an offer are traced to the entry they were made from",
      "fields: a field left behind, or changed on the way, is named with its row"]),
    ('FIELDS_400 forgets confirm_note', GEN,
     '"rom_homes", "confirm_note", "source_api",',
     '"rom_homes", "source_api", "not_a_field",', ('fields',),
     ['fields: curated.json uses every field the generator follows (control)']),
    ('the generator ships the whole curated table again', GEN,
     '    cat["curated"] = shipped_curated(curated)\n',
     '', ('fields',),
     ['fields: the generator writes that copy into the catalogue']),
    ('the shipped copy loses every note_*, the one a row carries too', GEN,
     'if not f.startswith("note_") or f in P.CURATED_FIELDS)',
     'if not f.startswith("note_"))', ('fields',),
     ['fields: the shipped copy of the curated table leaves out the _README and the notes no row carries, and '
      'nothing else']),
    ('the shipped copy loses ver_re and the sources with the notes', GEN,
     'if not f.startswith("note_") or f in P.CURATED_FIELDS)',
     'if f in P.CURATED_FIELDS)', ('fields',),
     ['fields: the shipped copy of the curated table leaves out the _README and the notes no row carries, and '
      'nothing else',
      'fields: a rescan with the shipped copy makes the same rows as with curated.json']),
    ('sync_payload_bins reads no bytes for a local_only marker', SPB,
     'ident if ident in local else local_only_bytes(os.path.join(dp, f), plat, local)',
     'ident if ident in local else None', ('local',),
     ["local: sync_payload_bins copies no local_only payload, not even one renamed after an embedded "
      "payload, and says why"]),
    ('test_marker_drift asks an entry only on the console it names (3.99.5)', DRIFT,
     '    return here or ["PS5", "PS4"]\n',
     '    return []\n', ('drift',),
     ["drift: every payload with a marker and an upstream is asked, on the consoles that get it - the "
      "bundled ones that name no console too, and never a local_only, a source-only or a retired one"]),
    ('test_marker_drift asks an entry that names no console on both', DRIFT,
     '    return here or ["PS5", "PS4"]\n',
     '    return ["PS5", "PS4"]\n', ('drift',),
     ["drift: every payload with a marker and an upstream is asked, on the consoles that get it - the "
      "bundled ones that name no console too, and never a local_only, a source-only or a retired one"]),
    ('test_marker_drift does not ask ver_re', DRIFT,
     '    if rx and not ver:\n',
     '    if False:\n', ('drift',),
     ["drift: a release whose version ver_re no longer reads is a drift (the WebKit installer, 0.8.0)",
      "drift: our own program carries every marker and is asked for its own and its version only"]),
    ('test_marker_drift does not compare the number', DRIFT,
     '        if a and b and P._strip_zeros(a) != P._strip_zeros(b):\n',
     '        if False:\n', ('drift',),
     ["drift: a version inside that is not its release's number is a drift; the same number written "
      "another way is not (control)"]),
    ('test_marker_drift compares the number as text', DRIFT,
     '        if a and b and P._strip_zeros(a) != P._strip_zeros(b):\n',
     "        if ver != tag.lstrip('v'):\n", ('drift',),
     ["drift: a version inside that is not its release's number is a drift; the same number written "
      "another way is not (control)"]),
    ("test_marker_drift does not look for the entry's own marker", DRIFT,
     '    if not P._marker_in(path, c["marker"]):\n',
     '    if False:\n', ('drift',),
     ["drift: a release without its entry's marker is a drift"]),
    ('test_marker_drift does not ask whose file it is (3.99.5)', DRIFT,
     '        if got != key:\n',
     '        if False:\n', ('drift',),
     ['drift: a release that is identified as another entry, whose marker it carries too, is a drift']),
    ("test_marker_drift takes a file told by a marker's length", DRIFT,
     '        if len(left) > 1:\n',
     '        if False:\n', ('drift',),
     ['drift: a release only the length of a marker tells from another entry is a drift']),
    ('test_marker_drift judges our own program by every marker', DRIFT,
     '    if c.get("ours"):\n',
     '    if False:\n', ('drift',),
     ['drift: our own program carries every marker and is asked for its own and its version only']),
    ('test_marker_drift calls an unreachable release a drift', DRIFT,
     '            unchecked.append("%s %s: %s" % (ident, plat, rel.get("error_code") or rel.get("error")))\n',
     '            drift.append("%s %s: %s" % (ident, plat, rel.get("error_code") or rel.get("error")))\n', ('drift',),
     ['drift: a release that cannot be read is said and fails nothing']),
    ('test_marker_drift takes whatever is newest (no test-build question)', DRIFT,
     '        bad = test_build(rel, it)\n',
     '        bad = ""\n', ('drift',),
     ["drift: a project whose full release has the entry's file while a pre-release is taken is a drift, for an app "
      "as for a payload"]),
    ('test_marker_drift calls every pre-release a drift', DRIFT,
     '    if full.get("error") or not P.pick_asset(full, it):\n',
     '    if False:\n', ('drift',),
     ["drift: a project with test builds only, or whose full release has no file of this entry, is taken as it is "
      "(control)"]),
    ("test_marker_drift asks stable_only of the pre-release fw_upto names (4.0.3)", DRIFT,
     '    if read_on_purpose(rel.get("tag"), it):\n        return ""\n',
     '', ('drift',),
     ["drift: the pre-release an entry's fw_upto names was read on purpose and is no drift, however the name is written "
      "- a newer one is (4.0.3)"]),
    ("test_marker_drift takes any pre-release of an entry with a fw_upto (4.0.3)", DRIFT,
     '    return bool(up) and _tag_word(tag) == up\n',
     '    return bool(up)\n', ('drift',),
     ["drift: the pre-release an entry's fw_upto names was read on purpose and is no drift, however the name is written "
      "- a newer one is (4.0.3)"]),
    ("test_marker_drift compares fw_upto as it is written (4.0.3)", DRIFT,
     '    return str(s or "").strip().lower().lstrip("v")\n',
     '    return str(s or "")\n', ('drift',),
     ["drift: the pre-release an entry's fw_upto names was read on purpose and is no drift, however the name is written "
      "- a newer one is (4.0.3)"]),
    ('test_marker_drift asks the payloads only whose build they take', DRIFT,
     '    for kind, table in (("payload", pays), ("homebrew", apps)):\n',
     '    for kind, table in (("payload", pays),):\n', ('drift',),
     ["drift: every entry the app downloads is asked whose build it takes, apps too, and never our own, a source-only "
      "or a local_only one",
      "drift: a project whose full release has the entry's file while a pre-release is taken is a drift, for an app "
      "as for a payload"]),
    ('test_marker_drift names a person again', DRIFT,
     'whoever updates that payload first meets the refusal',
     "the own" + "er first meets the refusal", ('voice',),
     ['voice: no workflow step and no person in the five tools or this test']),
    ('refusals forbids every app its own title id in a game item', GEN,
     '            elif group == "homebrews" and ids and (own or key.upper()) in ids:\n',
     '            elif group == "homebrews":\n', ('curated',),
     ['curated: the real curated.json passes (VCFG00001 and SwitchLauncher among it; control)']),
    ('FIELDS_400 follows a field no row carries', GEN,
     '"extras", "probe", "make_dirs", "stays", "requires")',
     '"extras", "probe", "make_dirs", "stays", "requires", "note_marker")', ('fields',),
     ['fields: every 4.0.0 field of every entry is on every one of its rows']),
    ('test_marker_drift does not read overrides', DRIFT,
     '    return [h for h in hits if h not in beaten]\n',
     '    return hits\n', ('drift',),
     ["drift: two releases that are what the catalogue says are no drift - one of them built from the "
      "other, with its marker inside and an overrides edge (control)"]),
    ('the generator takes a pack folder three deep', GEN,
     '    return "" if why == "ok" else why\n',
     '    return "" if why in ("ok", "shallow") else why\n', ('packs',),
     ["packs: the table reaches every answer of the rule (control)",
      "packs: the generator's rule for a pack's folder is shared/pms_zplan.h's own, case for case, name "
      "for name"]),
    ('the generator asks the rule with no protected folders', GEN,
     'P.pack_dest_rule(key, dest, list(protect))',
     'P.pack_dest_rule(key, dest, [])', ('packs',),
     ["packs: the table reaches every answer of the rule (control)",
      "packs: the generator's rule for a pack's folder is shared/pms_zplan.h's own, case for case, name "
      "for name"]),
    ("the generator asks the rule without a protected folder's NAME: spelling", GEN,
     'P.pack_dest_rule(key, dest, list(protect))',
     'P.pack_dest_rule(key, dest, [p for p in protect if p.startswith("/")])', ('packs',),
     ["packs: the generator's rule for a pack's folder is shared/pms_zplan.h's own, case for case, name for name"]),
    ('the generator takes a longer map than the PS5 server has room for', GEN,
     "PACK_SPEC_MAX = 400 ", "PACK_SPEC_MAX = 4000 ", ("packs",),
     ['packs: the longest map the generator takes is the one the PS5 server has room for (PL_PACK_SPEC_MAX)']),
    ('the generator takes a carried file the repository does not hold', GEN,
     '            if not p or os.path.isdir(p) != (field == "bundled_with"):\n',
     '            if not p:\n                continue\n            if os.path.isdir(p) != (field == "bundled_with"):\n', ('carried',),
     ["carried: an entry whose carried file or folder is not in the repository, is another console's, or is not its payload, is refused"]),
    ("the generator takes a carried file without its entry's marker", GEN,
     '            elif c.get("marker") and not P._marker_in(p, str(c["marker"])):\n',
     '            elif False:\n', ('carried',),
     ["carried: an entry whose carried file or folder is not in the repository, is another console's, or is not its payload, is refused"]),
    ('the generator lets a carried entry name a project', GEN,
     '            if c.get("repo") or c.get("source_index"):\n',
     '            if False:\n', ('carried',),
     ['carried: a carried entry that also names where it is published is refused']),
    ('the generator takes any merge word', GEN,
     '        if ent["merge"] != "filled":\n',
     '        if False:\n', ('carried',),
     ['carried: a merge nobody knows, a carried file that is no list of texts, a folder to make outside /data - refused']),
    ("the generator takes any place for a file's earlier one", GEN,
     '        if was is not None and not (ent.get("merge") and P._data_dest_ok(was) and was != ent.get("dest")):\n',
     '        if False:\n', ('carried',),
     ["carried: an earlier place that is none, a folder beside the file that is a path and lines that are no names are refused"]),
    ("the generator takes a path for the folder beside the file", GEN,
     '        if sub is not None and not (', '        if False and not (', ('carried',),
     ["carried: an earlier place that is none, a folder beside the file that is a path and lines that are no names are refused"]),
    ("the generator lists a carried item as the folder's older copy", GEN,
     "    name_carried(cat, curated, src)\n", "", ('carried',),
     ["carried: the catalogue lists the build this app carries where the folder's is older, and the folder's where that one is newer"]),
    ('sync_payload_bins looks for a carried game item under Payloads only', SPB,
     '        if not (P.is_carried(it) and it.get("have") and rel.startswith(P.GAME_MODS + "/")):\n',
     '        if not (P.is_carried(it) and it.get("have") and rel.startswith("Payloads/")):\n', ('carried',),
     ["carried: the folder's copy of a carried game item is the one the builds take, from Game Mods"]),
    ('sync_payload_bins copies an older carried build over a later one', SPB,
     '    return bool(mine[0]) and P.build_cmp(mine, P.build_facts(path, str(c.get("ver_re") or ""))) == 1\n',
     '    return False\n', ('carried',),
     ['carried: ...but never an older one over it, by its version or - at one version - by the day it was built']),
    ('sync_payload_bins believes a packed copy it finds', SPB,
     '            if unpacks_to(packed, path):\n                continue\n',
     '            if os.path.isfile(packed):\n                continue\n', ('carried',),
     ['carried: a packed copy that does not unpack to exactly its file is made again, and --check fails on it']),
    ("sync_payload_bins reads a packed row's .z as the payload", SPB,
     '        (fname, rel[:-len(PACKED)] if packed and rel.endswith(PACKED) else rel) for fname, rel, packed in rows]\n',
     '        (fname, rel) for fname, rel, packed in rows]\n', ('carried',),
     ["carried: the version and sha256 a console is told of a packed payload are the file's"]),

]


def header_lines():
    with io.open(os.path.abspath(__file__), encoding="utf-8") as f:
        return [ln[len("# PERTURBED: "):].rstrip("\n") for ln in f if ln.startswith("# PERTURBED: ")]


def perturb(texts):
    bad = []
    heads = header_lines()
    for label, rel, old, new, groups, names in PERTURB:
        n = texts[rel].count(old)
        if n != 1:
            bad.append("%s: its replacement matched %d times" % (label, n))
            print("[MISS] %s (matched %d times)" % (label, n))
            continue
        t2 = dict(texts)
        t2[rel] = texts[rel].replace(old, new)
        with captured():
            res = run(t2, only=groups)
        red = set(nm for nm, good, _d in res if not good)
        missing = [nm for nm in names if nm not in red]
        known = set(nm for nm, _g, _d in res)
        unknown = [nm for nm in names if nm not in known]
        if missing or unknown:
            bad.append("%s: still green: %s%s" % (label, missing, (" unknown: %s" % unknown) if unknown else ""))
            print("[MISS] %s" % label)
        else:
            print("[red ] %s" % label)
        line = "%s -> %s" % (label, ", ".join(names))
        if line not in heads:
            bad.append("%s: no matching '# PERTURBED:' header line" % label)
    if len(heads) != len(PERTURB):
        bad.append("%d '# PERTURBED:' header lines for %d perturbations" % (len(heads), len(PERTURB)))
    return bad


def main():
    texts = dict((rel, read(rel)) for rel in (GEN, SPB, SEED, DOCTOR, DRIFT, SELF))
    snap = repo_snapshot()
    try:
        if "--perturb" in sys.argv:
            res = run(texts)
            fails = [nm for nm, good, _d in res if not good]
            if fails:
                print("\nthe real code is not green - fix that first: %s" % fails)
                return 1
            print("\n== perturbations")
            bad = perturb(texts)
            after = repo_snapshot()
            if after != snap:
                bad.append("the repo's generated files changed during the run: %s"
                           % sorted(k for k in set(snap) | set(after) if snap.get(k) != after.get(k)))
            for b in bad:
                print("FAIL %s" % b)
            print("\n%s (%d perturbations, %d checks)" % ("OK" if not bad else "FAILED", len(PERTURB), len(res)))
            return 1 if bad else 0
        res = run(texts)
        after = repo_snapshot()
        check("the run changed none of the repo's generated files (catalogue, both payload_versions.h, "
              "the embedded payload copies, the seed store)", after == snap,
              sorted(k for k in set(snap) | set(after) if snap.get(k) != after.get(k)))
        res = list(RESULTS)
        fails = [nm for nm, good, _d in res if not good]
        print("\n%s (%d checks%s)" % ("OK" if not fails else "FAILED", len(res),
                                     ", %d failed" % len(fails) if fails else ""))
        return 1 if fails else 0
    finally:
        repo_restore(snap)
        shutil.rmtree(WORK, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
