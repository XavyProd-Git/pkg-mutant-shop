# -*- coding: utf-8 -*-
"""shared/pms_inflate.h, pms_zip.h and pms_zplan.h against Python's own zlib and zipfile.

WHY THIS TEST EXISTS. The console can now open an archive on its own - that is what lets it install
and update the emulators with every PC switched off - and the decompressor is code this project
wrote, because neither payload SDK links one. Both ship a zlib.h with nothing behind it; nm over
every object in both target/lib finds no inflate. A decompressor that is subtly wrong does not
crash: it writes a file that is almost right, and the emulator it belongs to fails to start three
weeks later.

So it is checked against something that is not ours.

  1 inflate   492 generated deflate streams against Python's zlib: every block type, every
              compression level, empty, one byte, all-identical, random, text, and sizes on and
              around each 32 KB buffer boundary - the places a streaming decoder goes wrong. Plus
              six CORRUPT streams, which must be refused with a code rather than crash or hang.
  2 zip       every real release archive this app offers is extracted by the shipped reader and by
              Python's zipfile, and the two trees are compared file by file, path and sha256.
  3 plan      the console's planner and companion/payloads.py's zip_plan() are run over the same
              archives and every field compared. Two planners that could drift are only tolerable
              while something holds them together, and this is that something.

    python tools/test_archive.py                 # archives found on this machine, if any
                                                 # (the .zip files in $PMS_SCRATCH/arch, else <temp>/arch)
    python tools/test_archive.py <dir-of-zips>

Stage 1 needs nothing but Python. Stages 2 and 3 need real archives, and say so and skip rather
than report a pass, when there are none to hand.

  5 pack      (4.0.0, CONTRACT E7.12, the console's half) shared/pms_zplan.h's data-pack lane:
              5a no frame of it over 4 KiB (gcc and both console toolchains, zip_find_dir's
              66 KB frame as the control); 5b every archive that is not a pack answers exactly
              as 3.99.5 (the 3.99.5 harness built from git, plan and install compared byte for
              byte, and zip_plan_pack with no map or another folder's map equal to zip_plan);
              5c the destination rule, one case per refusal; 5d which archives are packs; 5e
              placing one on a pretend console (/data moved into a temp folder): exactly the
              pack's tree, the old pack's leftovers gone, links never followed, nothing outside
              it touched, every refusal writing nothing, a damaged pack keeping the old one;
              5f the PC's half - companion/payloads.py's pack_dest_rule, zip_plan with a pack_dir
              and pack_zip_version - gives the console's answer over the same destinations, the
              same archives and the same manifests;
              5g a placement the file system cuts short (a rename, a removal or a folder refused, a
              rename that only says it worked, a full disk, an archive that stops being readable, the
              process ended before any of its renames): what is left still reads as the old version or
              as none, a link inside the old pack is never walked through, and the same pack placed
              once more makes the exact tree.
  6 the run   this suite's own promises: each run works in a folder of its own and removes it, git
              is asked what its history holds, and a stage that did not run is named in the last
              line - the only one ready_check shows.

    python tools/test_archive.py --pack          # stages 5 and 6 only (about a minute)
    python tools/test_archive.py --agree         # stage 5f only
    python tools/test_archive.py --perturb-agree # its '# PERTURBED: (PC half)' lines, watched red
    python tools/test_archive.py --src <tree>    # build from another tree's tools/ + shared/
    PMS_PACK_ZIP=<SwitchLauncher-*.zip>          # also place a real release (optional)
"""
# PERTURBED: zip_plan counts every entry twice (pms_zplan.h) -> 3.99.5: zip_plan answers folder-app.zip byte for byte as before | 3.99.5: zip_plan answers packages.zip byte for byte as before | 3.99.5: zip_plan answers edges.zip byte for byte as before | 3.99.5: zip_plan answers SwitchLauncher-1.005.000.zip byte for byte as before
# PERTURBED: zip_plan's app lane keeps the app among its data folders (pms_zplan.h) -> 3.99.5: zip_plan answers folder-app.zip byte for byte as before | 3.99.5: archive_install places folder-app.zip exactly as before | 3.99.5: archive_install places folder-app-wrapped.zip exactly as before | 3.99.5: archive_install places no-dir-entries.zip exactly as before
# PERTURBED: zip_plan names its package and data kinds differently (pms_zplan.h) -> 3.99.5: archive_install places packages.zip exactly as before | 3.99.5: archive_install places edges.zip exactly as before | 3.99.5: archive_install places SwitchLauncher-1.005.000.zip exactly as before | plan: the switch-ui pack is kind pack
# PERTURBED: zip_plan_pack alters the plan it was handed (pms_zplan.h) -> 3.99.5: zip_plan_pack with no map answers folder-app.zip as zip_plan does | 3.99.5: zip_plan_pack with a map naming another folder answers folder-app.zip as zip_plan does | 3.99.5: zip_plan_pack with no map answers dotdot.zip as zip_plan does
# PERTURBED: a pack may hold an app or a package (zip_plan's kind not asked) (pms_zplan.h) -> plan: an app inside is not a pack | plan: a package inside is not a pack | place: an archive with an app inside is refused (not-pack) | plan: a name with '..' is not a pack
# PERTURBED: one top folder is not required (pms_zplan.h) -> plan: two top folders is not a pack | plan: a loose file at the top is not a pack
# PERTURBED: a pack needs no file (pms_zplan.h) -> plan: folders and no file is not a pack
# PERTURBED: three components are enough (pms_zplan.h) -> rule: a 3-component path is refused (shallow) | rule: an app folder's place is refused (shallow) | plan: a 3-component mapping is a pack the rule refuses (shallow) | place: a 3-component mapping is refused (shallow) | place: ...and nothing at all was written (a 3-component mapping)
# PERTURBED: two components are enough - /data/prosperoeden can be replaced (pms_zplan.h) -> rule: a mapping to /data/prosperoeden named after it is refused (shallow) | plan: a pack whose top folder is prosperoeden can never be mapped to /data/prosperoeden | place: the prosperoeden pack mapped to /data/prosperoeden is refused (shallow) | place: ...and nothing at all was written (the prosperoeden pack mapped to /data/prosperoeden)
# PERTURBED: the last component need not be the key (pms_zplan.h) -> rule: a path not ending in the top folder name is refused (not-key) | rule: a path one folder below the pack is refused (not-key) | plan: a mapping not ending in the top folder name is a pack the rule refuses (not-key) | place: a mapping not ending in the top folder name is refused (not-key) | place: ...and nothing at all was written (a mapping not ending in the top folder name)
# PERTURBED: '..' in the destination is let through (pms_zplan.h) -> rule: '..' in the destination is refused (dotdot) | plan: a mapping with '..' is a pack the rule refuses (dotdot) | place: a mapping with '..' is refused (dotdot) | place: ...and nothing at all was written (a mapping with '..')
# PERTURBED: empty components are let through (pms_zplan.h) -> rule: an empty component is refused (bad-path) | rule: a trailing '/' is refused (bad-path)
# PERTURBED: a '.' component is let through (pms_zplan.h) -> rule: a '.' component is refused (bad-path)
# PERTURBED: a backslash in the destination is let through (pms_zplan.h) -> rule: a backslash is refused (bad-path)
# PERTURBED: a destination of any length (pms_zplan.h) -> rule: a destination of 400 bytes or more is refused (bad-path)
# PERTURBED: a key of '.' or '..' (pms_zplan.h) -> rule: a key of '.' is refused (bad-key) | rule: '..' at the end is refused (bad-key)
# PERTURBED: a key's characters are not checked (pms_zplan.h) -> rule: a key holding '/' is refused (bad-key) | rule: a key holding ',' is refused (bad-key) | rule: a key holding ':' is refused (bad-key)
# PERTURBED: an empty key (pms_zplan.h) -> rule: an empty key is refused (bad-key)
# PERTURBED: protected: the same folder only (pms_zplan.h) -> rule: a destination holding a protected root is refused (protected) | rule: a root written with a trailing '/' is refused (protected)
# PERTURBED: protected: no folder boundary (pms_zplan.h) -> rule: a root that only starts like the pack's is not it (ok)
# PERTURBED: protected: NAME:/path not read (pms_zplan.h) -> rule: a root named as NAME:/path is refused (protected)
# PERTURBED: protected: inside a protected root is refused too (pms_zplan.h) -> rule: inside a data root is allowed (switch-ui in ProsperoEden's) (ok)
# PERTURBED: protect is not consulted (pms_zplan.h) -> rule: an entry's app or data root is refused (protected) | plan: a mapping to a protected root is a pack the rule refuses (protected) | place: a protected destination is refused (protected) | place: ...and nothing at all was written (a protected destination)
# PERTURBED: the map's first item only (pms_zplan.h) -> plan: the key is found among several
# PERTURBED: any key matches (pms_zplan.h) -> plan: a map that does not name the top folder leaves it data | 3.99.5: zip_plan_pack with a map naming another folder answers SwitchLauncher-1.005.000.zip as zip_plan does
# PERTURBED: a pack is not called a pack (pms_zplan.h) -> plan: the switch-ui pack is kind pack | plan: a mapping to /data/prosperoeden is a pack the rule refuses (shallow)
# PERTURBED: no data-root check at place time (pms_zplan.h) -> place: a pack whose app is not installed is refused (no-app) | place: ...and nothing at all was written (a pack whose app is not installed) | place: ...and its data root was not made
# PERTURBED: no app-folder check at place time (pms_zplan.h) -> place: a pack inside an app folder is refused (protected) | place: ...and nothing at all was written (a pack inside an app folder) | place: a destination holding an app is refused (protected)
# PERTURBED: a file or a link accepted as the destination (pms_zplan.h) -> place: a destination that is a file is refused (not-dir) | place: a destination that is a link to the games is refused (not-dir) | place: ...and nothing at all was written (a destination that is a link to the games)
# PERTURBED: the old pack is not pruned (pms_zplan.h) -> place: /data/prosperoeden/launchers/switch-ui holds exactly the pack's tree | place: the old pack's 9 leftovers went
# PERTURBED: the prune and the remove follow links (pms_zplan.h) -> place: the folder the old pack's link pointed at is untouched | place: nothing outside the pack was created, changed or removed
# PERTURBED: the staging folder is left after a failure (pms_zplan.h) -> place: ...the old pack and everything else exactly as they were, no staging left
# PERTURBED: an extraction error is ignored (pms_zplan.h) -> place: a damaged pack is refused (write, the CRC) | place: ...the old pack and everything else exactly as they were, no staging left
# PERTURBED: the staging folder's name may be shipped (pms_zplan.h) -> place: a pack that ships the staging folder's name is refused (not-pack)
# PERTURBED: a staging folder left behind is not cleared (pms_zplan.h) -> place: a staging folder left behind does not stop an update
# PERTURBED: no busy guard (pms_zplan.h) -> place: a second placement while one runs answers busy; the first completes
# PERTURBED: no progress (pms_zplan.h) -> place: progress counts the pack's files to the end
# PERTURBED: a removed file is not counted (pms_zplan.h) -> place: the old pack's 9 leftovers went
# PERTURBED: the version is read from the wrong key (pms_zplan.h) -> version: manifest.json's version is the pack's (1.005.000)
# PERTURBED: the version reader reads through '..' (pms_zplan.h) -> version: a path with '..' is not read
# PERTURBED: a 5000-byte buffer on zp_pack_dest_rule's stack (pms_zplan.h) -> frames: gcc - no pack-lane frame over 4096 bytes | frames: PS5 - no pack-lane frame over 4096 bytes | frames: PS4 - no pack-lane frame over 4096 bytes
# PERTURBED: the pack lane's marker is renamed (pms_zplan.h) -> frames: the pack lane's functions are found in pms_zplan.h
# PERTURBED: the gate's control: zip_find_dir's buffer under 4 KiB (pms_zip.h) -> frames: gcc reports zip_find_dir's 66 KB frame (control) | frames: the PS5 toolchain reports zip_find_dir's frame (control) | frames: the PS4 toolchain reports zip_find_dir's frame (control)
# PERTURBED: the -O0 build is broken (archive_harness.c) -> frames: gcc compiles the harness at -O0 | frames: the PS5 toolchain compiles the harness | frames: the PS4 toolchain compiles the harness
# PERTURBED: the app's data root is read one folder too deep (pms_zplan.h) -> place: a first install places the pack | place: ...exactly its tree | place: ...and outside it only the missing launchers folder was made
# PERTURBED: every old file is removed first, shipped or not (pms_zplan.h) -> place: the same pack again removes nothing | place: the old pack's 9 leftovers went
# PERTURBED: a refused pack is still ok (pms_zplan.h) -> plan: a mapping to /data/prosperoeden is a pack the rule refuses (shallow) | plan: a pack whose top folder is prosperoeden can never be mapped to /data/prosperoeden
# PERTURBED: an accepted destination carries a sentence (pms_zplan.h) -> rule: the SwitchLauncher mapping is taken (ok)
# PERTURBED: a missing archive is called not-a-pack (pms_zplan.h) -> place: an archive that is not there is refused (read)
# PERTURBED: an unsafe name is not named as such (pms_zplan.h) -> place: a pack with a '..' name is refused (unsafe)
# PERTURBED: nothing is committed (pms_zplan.h) -> place: /data/prosperoeden/launchers/switch-ui holds exactly the pack's tree | version: manifest.json's version is the pack's (1.005.000)
# PERTURBED: the pack's empty folder is not made (pms_zplan.h) -> place: /data/prosperoeden/launchers/switch-ui holds exactly the pack's tree
# PERTURBED: a link in the old pack is kept (pms_zplan.h) -> place: /data/prosperoeden/launchers/switch-ui holds exactly the pack's tree
# PERTURBED: a destination outside /data is let through (pms_zplan.h) -> rule: outside /data is refused (not-data) | rule: a relative path is refused (not-data) | rule: /data itself is refused (not-data) | rule: an empty destination is refused (not-data)
# PERTURBED: the staging folder stays after a placement (pms_zplan.h) -> place: no staging folder is left
# PERTURBED: a staging folder beside the pack, a new one each run, never removed (pms_zplan.h) -> place: nothing outside the pack was created, changed or removed | place: ...and nothing outside it | place: ...and outside it only the missing launchers folder was made
# PERTURBED: neither four components nor the key's name is required (pms_zplan.h) -> place: a mapping to /data/prosperoeden is refused (shallow) | place: ...and nothing at all was written (a mapping to /data/prosperoeden)
# PERTURBED: a '..' name passes the planner, the place check and the name check (pms_zplan.h) -> place: a pack with a '..' name is refused (unsafe) | place: ...and nothing at all was written (a pack with a '..' name)
# PERTURBED: two top folders pass the planner and the name check (pms_zplan.h) -> place: an archive with two top folders is refused (not-pack) | place: ...and nothing at all was written (an archive with two top folders)
# PERTURBED: a stray file (a new one each run) is written before any check (pms_zplan.h) -> place: ...and nothing at all was written (an archive that is not there) | place: ...and nothing at all was written (a destination that is a file) | place: ...and nothing at all was written (a mapping to /data/prosperoeden)
# PERTURBED: no name is checked before writing (pms_zplan.h) -> place: a refused shape on a first install leaves no folder behind either | place: a pack that ships the staging folder's name is refused (not-pack)
# PERTURBED: a failed first install keeps the folders it made (pms_zplan.h) -> place: ...and leaves no folder behind (no launchers, no switch-ui)
# PERTURBED: a path past 790 bytes is taken (pms_zplan.h) -> place: a path too long for the console is refused, nothing written
# PERTURBED: manifest.json is moved with the other files (pms_zplan.h) -> fault: ...the old version is read, nothing outside the pack was touched (one file that will not move) | fault: ...the old version is read each time, and none once only the manifest is left to move
# PERTURBED: manifest.json is moved although a file would not (pms_zplan.h) -> fault: ...the old version is read, nothing outside the pack was touched (one file that will not move) | fault: a first install with one file that will not move reads as no version
# PERTURBED: manifest.json is moved although an old file stayed (pms_zplan.h) -> fault: ...the old version is read, nothing outside the pack was touched (an old file that will not go)
# PERTURBED: a file that did not move is not tried again (pms_zplan.h) -> fault: a file moves only at the third try, its old copy gone - placed
# PERTURBED: a rename that answers 0 is believed (pms_zplan.h) -> fault: a rename onto an existing file answers 0 and replaces nothing - placed | fault: ...its exact tree, and nothing outside it (a rename onto an existing file answers 0 and replaces nothing)
# PERTURBED: a failed commit is not said (pms_zplan.h) -> fault: one file that will not move is said (commit) | fault: the manifest that will not move is said (commit)
# PERTURBED: no unlink and rename after a refused replace (pms_zplan.h) -> fault: a rename onto an existing file is refused - placed
# PERTURBED: a failed prune is not said (pms_zplan.h) -> fault: an old file that will not go is said (prune)
# PERTURBED: an app folder is one with eboot.bin only (pms_zplan.h) -> place: a destination with only an app's param.json is refused (protected)
# PERTURBED: only the destination itself is asked whether it is a link (pms_zplan.h) -> place: a pack whose parent folder is a link to another one is refused (not-dir) | place: ...and nothing at all was written (a pack whose parent folder is a link to another one) | place: a pack whose parent folder is a file is refused (not-dir)
# PERTURBED: the app's own folder may not be a link either (pms_zplan.h) -> place: the app's folder is a link to another drive: the pack is placed
# PERTURBED: a '.' component in a name is let through (pms_zplan.h) -> place: a pack with the staging folder's name behind a './' is refused (not-pack)
# PERTURBED: a name of any depth is let through (pms_zplan.h) -> place: a pack 49 folders deep is refused (not-pack)
# PERTURBED: one folder less deep is allowed than can be removed (pms_zplan.h) -> place: a pack 48 folders deep is placed
# PERTURBED: a file under another one's '.part' name is written over (pms_zplan.h) -> place: a pack that ships main.lua.part before main.lua is refused (not-pack)
# PERTURBED: an emptied staging folder that stays fails the whole pack (pms_zplan.h) -> fault: an emptied staging folder that stays does not fail a whole pack
# PERTURBED: the staging folder is left when there is no room (pms_zplan.h) -> fault: ...and the old pack is exactly as it was (a full disk while unpacking)
# PERTURBED: a write that failed is not an error (pms_zplan.h) -> fault: a full disk while unpacking is said (write)
# PERTURBED: the staging folder an ended run left is not cleared (pms_zplan.h) -> fault: ...and the same pack again makes the exact tree each time
# PERTURBED: the staging folder is cleared neither after a placement nor before the next (pms_zplan.h) -> fault: ...and the same pack again makes its exact tree (one file that will not move) | fault: ...and the same pack again makes its exact tree (the manifest that will not move) | fault: ...and the same pack again makes its exact tree (an old file that will not go) | fault: ...and the same pack again makes its exact tree (a first install)
# PERTURBED: a link in the way is walked through (pms_zplan.h) -> fault: a link where the pack has a folder, and will not go, is said (commit), the old version is read | fault: ...the folder it points at is untouched (a link where the pack has a folder) | fault: ...the folder it points at is untouched (the same one folder further down)
# PERTURBED: only the pack's own first folder is asked whether it is a link (pms_zplan.h) -> fault: the same one folder further down, and will not go, is said (commit), the old version is read | fault: ...the folder it points at is untouched (the same one folder further down)
# PERTURBED: a folder that could not be made is not asked about (pms_zplan.h) -> fault: a folder of the pack that cannot be made is said (commit) | fault: ...the old version is read, nothing outside the pack was touched (a folder of the pack that cannot be made)
# PERTURBED: a folder that could not be unpacked is not asked about (pms_zplan.h) -> place: a pack with a file and a folder of one name is refused (write) | place: ...and nothing at all was written (a pack with a file and a folder of one name) | fault: a folder that cannot be made while unpacking is said (write) | fault: ...and the old pack is exactly as it was (a folder that cannot be made while unpacking)
# PERTURBED: the archive is read to its end after the manifest moved (pms_zplan.h) -> fault: an archive that stops being readable once the manifest has moved does not fail a whole pack
# PERTURBED: the archive never stops being readable (archive_harness.c) -> fault: an archive that stops being readable part-way is said (commit), the old version is read
# PERTURBED: one folder for every run (test_archive.py) -> run: every run has a folder of its own, its harness and its settings in it
# PERTURBED: a run's folder is left behind (test_archive.py) -> the last line says its folder could not be removed
# PERTURBED: the folder is removed as Windows can, and no more (test_archive.py) -> run: ...and the folder goes at the end, with a link in it and a name Windows cannot remove
# PERTURBED: any folder is removed (test_archive.py) -> run: ...and only a folder a run made is ever removed that way
# PERTURBED: the planner's scratch file in one folder for every run (test_archive.py) -> run: the planner's scratch file is in this run's folder
# PERTURBED: the consoles' objects at one /tmp name for every run (test_archive.py) -> frames: ...into this run's own folder (PS5) | frames: ...into this run's own folder (PS4)
# PERTURBED: the history is asked of the .git folder (test_archive.py) -> run: a worktree's history is asked as a clone's is
# PERTURBED: a 3.99.5 harness that does not compile is a skip (test_archive.py) -> run: a 3.99.5 harness that does not compile is a failure
# PERTURBED: a skip is not in the last line (test_archive.py) -> run: a stage that did not run is named in what ready_check shows of the last line
# PERTURBED: a skip is said after the counts (test_archive.py) -> run: a stage that did not run is named in what ready_check shows of the last line
# PERTURBED: one of the 3.99.5 files is not taken from git (test_archive.py) -> 3.99.5: its harness is built from its own sources
# THE PC HALF (stage 5f), each run by --perturb-agree on an in-memory copy of companion/payloads.py:
# PERTURBED: (PC half) three components are enough -> agree: rule - a 3-component path is refused | agree: plan - the pack mapped to /data/prosperoeden/switch-ui
# PERTURBED: (PC half) the last component need not be the key -> agree: rule - a path not ending in the top folder name is refused
# PERTURBED: (PC half) '..' asked after the other path rules -> agree: rule - a '..' and an empty component: the same one is named
# PERTURBED: (PC half) a key's length in letters, not bytes -> agree: rule - a key of 96 bytes in 48 letters
# PERTURBED: (PC half) a destination of 400 bytes is taken -> agree: rule - a destination of exactly 400 bytes
# PERTURBED: (PC half) only the very folder is protected, not what holds it -> agree: rule - a destination holding a protected root is refused
# PERTURBED: (PC half) protected without the folder boundary -> agree: rule - a root that only starts like the pack's is not it
# PERTURBED: (PC half) inside a protected root is refused too -> agree: rule - inside a data root is allowed (switch-ui in ProsperoEden's)
# PERTURBED: (PC half) NAME:/path not read -> agree: rule - a root named as NAME:/path is refused
# PERTURBED: (PC half) two top folders are a pack -> agree: plan - two-tops
# PERTURBED: (PC half) an empty second folder is not a second one -> agree: plan - second-empty
# PERTURBED: (PC half) a loose file at the top is a pack -> agree: plan - loose
# PERTURBED: (PC half) folder entries counted as files -> agree: plan - pack
# PERTURBED: (PC half) a pack asked for before an app or a package -> agree: plan - app
# PERTURBED: (PC half) a destination the rule refuses is a plan that is ok -> agree: plan - the pack mapped to /data/prosperoeden/switch-ui
# PERTURBED: (PC half) the map written the other way round -> agree: plan - pack
# PERTURBED: (PC half) the version read from another key -> agree: version - the manifest's own
import hashlib
import io
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
import types
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "companion"))
# The stages that ask companion/payloads.py never see this PC's own settings or folders (main() names
# this run's folder in PMS_CONFIG before any of them imports it).
os.environ["PMS_TEST_MODE"] = "1"

INF_OK, INF_ERR_DATA, INF_ERR_EOF = 0, -3, -4
WIN = 32 * 1024


def wsl(p):
    return p.replace("C:\\", "/mnt/c/").replace("C:/", "/mnt/c/").replace("\\", "/")


def sh(args, timeout=3600):
    return subprocess.run(["wsl", "-e"] + args, capture_output=True, text=True,
                          timeout=timeout, errors="replace")


WORK_PREFIX = "pms-archive-test-"


def work_folder():
    """A new folder for one run, under the PC's own temp folder. Two runs used to share one - the compiled
    harness, the archives and the pretend console - and each then judged the other's tree."""
    return tempfile.mkdtemp(prefix=WORK_PREFIX)


def drop_folder(work):
    """Remove what work_folder() made; True once it is gone. Windows cannot remove everything a WSL run can
    leave (a name ending in a dot, a path past 260 characters), and holds a program that just ran a moment."""
    if not os.path.basename(work).startswith(WORK_PREFIX):
        return False
    for i in range(10):
        shutil.rmtree(work, ignore_errors=True)
        if os.path.isdir(work):
            sh(["bash", "-lc", "rm -rf '%s'" % wsl(work)], timeout=300)
        if not os.path.exists(work):
            return True
        time.sleep(0.5)
    return False


SKIPPED = []                            # what did not run, for the last line


def skipped(what, why):
    SKIPPED.append("%s (%s)" % (what, why))
    print("   SKIP %s: %s" % (what, why))


def last_line(bad, rest, not_run):
    """The suite's answer. ready_check shows this line's first 70 characters and nothing else, so what did
    not run comes before the counts."""
    return "test_archive: %s%s (%s)" % ("OK" if not bad else "FAILED",
                                        ", NOT RUN: " + "; ".join(not_run) if not_run else "", rest)


def shop_dir(out):
    """The harness's SHOP_DATA_DIR (the planner's scratch file): beside the program, so a run's own."""
    return wsl(os.path.join(os.path.dirname(out), "_shop"))


def build(out, src_root=ROOT):
    r = sh(["bash", "-lc", "gcc -O2 -Wall -Wextra -Wno-unused-function -DSHOP_DATA_DIR='\"%s\"' -o '%s' '%s'"
            % (shop_dir(out), wsl(out), wsl(os.path.join(src_root, "tools", "archive_harness.c")))])
    if r.returncode != 0:
        print(r.stdout + r.stderr)
        sys.exit("the harness did not compile")
    for w in [l for l in (r.stderr or "").splitlines() if "warning" in l][:10]:
        print("  warn:", w)


def deflate(raw, level=6, wbits=-15):
    c = zlib.compressobj(level, zlib.DEFLATED, wbits)
    return c.compress(raw) + c.flush()


def stage_inflate(harness, work):
    """Every shape of deflate stream, against Python's own answer."""
    cases = []
    cases.append(("empty", b""))
    cases.append(("one byte", b"A"))
    cases.append(("all identical 100k", b"\x5a" * 100000))
    cases.append(("text", (b"the quick brown fox jumps over the lazy dog. " * 3000)))
    cases.append(("incompressible 200k", bytes(random.Random(7).getrandbits(8)
                                               for _ in range(200000))))
    # A stored block is what level 0 produces, and it has its own code path.
    cases.append(("stored (level 0) 80k", bytes(random.Random(8).getrandbits(8)
                                                for _ in range(80000))))
    # SIZES ON AND AROUND EVERY BUFFER BOUNDARY. A streaming decoder's bugs live here: the window
    # wrap, the input refill, and the flush that happens exactly at the edge.
    edges = []
    for base in (0, WIN, 2 * WIN, 3 * WIN):
        for d in (-2, -1, 0, 1, 2, 17):
            n = base + d
            if n >= 0:
                edges.append(n)
    rnd = random.Random(99)
    for n in sorted(set(edges)):
        cases.append(("edge %d" % n, bytes(rnd.getrandbits(8) for _ in range(n))))
    # 400 random cases, random size and random content mix, so the suite is not only the shapes
    # somebody thought of.
    for i in range(400):
        r = random.Random(1000 + i)
        n = r.choice([r.randint(0, 300), r.randint(0, 9000), r.randint(0, 70000)])
        if r.random() < 0.4:
            raw = bytes(r.getrandbits(8) for _ in range(n))
        elif r.random() < 0.5:
            raw = (b"abcdefgh" * (n // 8 + 1))[:n]
        else:
            raw = bytes(r.choice(b"\x00\x01\xff AB") for _ in range(n))
        cases.append(("random %d (%d B)" % (i, n), raw))

    din = os.path.join(work, "_in.deflate")
    dout = os.path.join(work, "_out.bin")
    bad = 0
    ran = 0
    levels = [0, 1, 6, 9]
    print("== 1. inflate, against Python's zlib ==")
    for i, (name, raw) in enumerate(cases):
        lvl = levels[i % len(levels)]
        comp = deflate(raw, lvl)
        io.open(din, "wb").write(comp)
        r = sh([wsl(harness), "inflate", wsl(din), str(len(comp)), wsl(dout)])
        ran += 1
        got = io.open(dout, "rb").read() if os.path.exists(dout) else b""
        if r.returncode != 0 or got != raw:
            print("  FAIL %-28s level %d: rc=%s, %d B out of %d"
                  % (name, lvl, (r.stdout or r.stderr).strip()[:40], len(got), len(raw)))
            bad += 1
    print("   %d stream(s), %d failure(s)" % (ran, bad))

    print("== corrupt streams must be refused, not crash or hang ==")
    good = deflate(b"x" * 60000 + b"the end", 6)
    muts = [
        ("truncated", good[:len(good) // 2]),
        ("one bit flipped", good[:9] + bytes([good[9] ^ 0x10]) + good[10:]),
        ("tail chopped", good[:-1]),
        ("all 0xFF", b"\xff" * 4096),
        ("zeros", b"\x00" * 4096),
        ("random", bytes(random.Random(5).getrandbits(8) for _ in range(4096))),
    ]
    for name, blob in muts:
        io.open(din, "wb").write(blob)
        try:
            r = sh([wsl(harness), "inflate", wsl(din), str(len(blob)), wsl(dout)], timeout=60)
        except subprocess.TimeoutExpired:
            print("  FAIL %-18s HUNG" % name)
            bad += 1
            continue
        line = (r.stdout or "").strip()
        rc = None
        for tok in line.split():
            if tok.startswith("rc="):
                rc = int(tok[3:])
        if rc is None or rc >= 0:
            print("  FAIL %-18s accepted a corrupt stream (%s)" % (name, line))
            bad += 1
        else:
            print("  %-18s refused with rc=%d" % (name, rc))
    return bad, ran + len(muts)


def tree_of(root):
    out = {}
    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            full = os.path.join(dirpath, f)
            rel = os.path.relpath(full, root).replace("\\", "/")
            h = hashlib.sha256()
            with io.open(full, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            out[rel] = (os.path.getsize(full), h.hexdigest())
    return out


def stage_zip(harness, work, archives):
    """Every real archive, extracted twice and compared byte for byte."""
    print("== 2. the ZIP container, against Python's zipfile ==")
    bad = 0
    for a in archives:
        name = os.path.basename(a)
        # A FRESH PAIR OF DIRECTORIES PER ARCHIVE, PROVEN EMPTY. An earlier run of this reported a
        # failure that was only a left-over tree from an aborted run: ignore_errors on a rmtree
        # will happily leave the files behind. A test that can report a failure it was handed
        # rather than one it found is not a test.
        mine = os.path.join(work, "_mine", name)
        theirs = os.path.join(work, "_theirs", name)
        for d in (mine, theirs):
            shutil.rmtree(d, ignore_errors=True)
            if os.path.exists(d):
                shutil.rmtree(d)
            os.makedirs(d)
            if os.listdir(d):
                sys.exit("%s is not empty, so the comparison would be meaningless" % d)
        r = sh([wsl(harness), "extract", wsl(a), wsl(mine)])
        with zipfile.ZipFile(a) as z:
            z.extractall(theirs)
        tm, tt = tree_of(mine), tree_of(theirs)
        same = tm == tt
        ok = r.returncode == 0
        if not (same and ok):
            bad += 1
        print("   %-34s %-6s %d file(s)   %s"
              % (name, "OK" if (same and ok) else "FAIL", len(tt),
                 (r.stdout or "").strip().splitlines()[-1] if r.stdout.strip() else ""))
        if not same:
            onlym = sorted(set(tm) - set(tt))[:4]
            onlyt = sorted(set(tt) - set(tm))[:4]
            diff = [k for k in (set(tm) & set(tt)) if tm[k] != tt[k]][:4]
            if onlym:
                print("      only ours  :", onlym)
            if onlyt:
                print("      only python:", onlyt)
            if diff:
                print("      differ     :", diff)
        if not ok:
            print("      harness:", (r.stdout + r.stderr).strip()[:300])
        shutil.rmtree(mine, ignore_errors=True)
        shutil.rmtree(theirs, ignore_errors=True)
    return bad


def stage_plan(harness, archives):
    """The console's planner and the companion's must agree on every field."""
    print("== 3. the planner, against companion/payloads.py's zip_plan() ==")
    import json
    try:
        import payloads as P
    except Exception as e:
        skipped("3 the planner against the PC's", "companion/payloads.py would not import: %r" % e)
        return 0
    bad = 0
    for a in archives:
        name = os.path.basename(a)
        r = sh([wsl(harness), "plan", wsl(a)])
        if r.returncode != 0:
            print("   %-34s the C planner failed: %s" % (name, (r.stderr or "")[:100]))
            bad += 1
            continue
        c = json.loads(r.stdout)
        p = P.zip_plan(a)
        diffs = []
        if bool(c["ok"]) != bool(p.get("ok")):
            diffs.append("ok %r != %r" % (c["ok"], p.get("ok")))
        if c["kind"] != (p.get("kind") or ""):
            diffs.append("kind %r != %r" % (c["kind"], p.get("kind")))
        if c["app_root"] != (p.get("app_root") or ""):
            diffs.append("app_root %r != %r" % (c["app_root"], p.get("app_root")))
        if (c["tid"] or "") != (p.get("tid") or ""):
            diffs.append("tid %r != %r" % (c["tid"], p.get("tid")))
        if sorted(c["pkgs"]) != sorted(p.get("pkgs") or []):
            diffs.append("pkgs %r != %r" % (sorted(c["pkgs"])[:3], sorted(p.get("pkgs") or [])[:3]))
        if sorted(c["data_roots"]) != sorted(p.get("data_roots") or []):
            diffs.append("data_roots %r != %r"
                         % (sorted(c["data_roots"]), sorted(p.get("data_roots") or [])))
        if c["entries"] != p.get("entries"):
            diffs.append("entries %r != %r" % (c["entries"], p.get("entries")))
        print("   %-34s %-5s kind=%-5s tid=%-10s app_root=%-26s data=%s"
              % (name, "OK" if not diffs else "DIFF", c["kind"], c["tid"] or "-",
                 (c["app_root"] or "-")[:26], ",".join(c["data_roots"]) or "-"))
        for d in diffs:
            print("        " + d)
            bad += 1
    return bad


def stage_install(harness, work, archives):
    """The whole lane: place each archive the way the console places it, and prove the two
    promises the design rests on.

    1 PLACEMENT    the app folder lands at <root>/<TITLEID>, the emulator's own data directory
                   lands where the catalogue says and NOWHERE ELSE, and loose files at the top of
                   the archive are not copied into the app.
    2 MERGE        installing a second time over a folder the owner has added files to leaves
                   those files alone. This is the promise that matters: PS5X360 reads games from
                   assets/roms/ INSIDE the app folder and RetroArch keeps its whole configuration
                   there, so an update that replaced the folder would destroy a ROM library. A
                   replace would pass stage 1 and fail here, which is the point.
    3 NO GUESSING  an archive with a data directory the catalogue does not name must report that
                   directory BY NAME and leave it in the archive, not pick somewhere for it.
    """
    print("== 4. the install lane, on every real archive ==")
    import json
    bad = 0
    # Known from the catalogue. Anything not listed here must come back as skipped-by-name.
    SPEC = {"PS5SX2-vk-285-139.zip": "PCSX2:%s"}
    for a in archives:
        name = os.path.basename(a)
        root = os.path.join(work, "_hb")
        dataroot = os.path.join(work, "_data", "PCSX2")
        shutil.rmtree(root, ignore_errors=True)
        shutil.rmtree(os.path.join(work, "_data"), ignore_errors=True)
        os.makedirs(root)
        spec = SPEC.get(name, "")
        if spec:
            spec = spec % wsl(dataroot)
        # WHICH OF THE THREE KINDS IS THIS? They promise different things, and judging all of
        # them as app-shaped turned two correct answers into reported failures the first time
        # this stage was given a package archive and an archive with nothing installable in it.
        rp = sh([wsl(harness), "plan", wsl(a)])
        kind = ""
        if rp.returncode == 0:
            try:
                kind = json.loads(rp.stdout).get("kind") or ""
            except Exception:
                kind = ""
        r = sh([wsl(harness), "install", wsl(a), wsl(root), "", spec])
        j = {}
        if r.stdout.strip().startswith("{"):
            try:
                j = json.loads(r.stdout)
            except Exception:
                j = {}

        # A `data` ARCHIVE MUST BE REFUSED, BY NAME. There is no app and no package in it, so
        # there is nothing this lane could honestly place - and placing it somewhere anyway is
        # the "no guessing" promise this stage exists to hold it to.
        if kind == "data":
            said = not j.get("ok") and ("no app" in (j.get("why") or "").lower())
            print("   %-34s %-10s %-5s  %s"
                  % (name, "(no app)", "-",
                     "refused and said why" if said
                     else "SHOULD HAVE REFUSED: %r" % ((j.get("why") or r.stdout).strip()[:90])))
            if not said:
                bad += 1
            continue

        if r.returncode != 0:
            print("   %-34s FAILED %s" % (name, (r.stdout or r.stderr).strip()[:160]))
            bad += 1
            continue

        # A `pkg` ARCHIVE PLACES NO APP FOLDER. What it owes is the package it found, named, so
        # the install lane has something to hand to the installer.
        if kind == "pkg":
            got = (j.get("pkg") or "").strip()
            print("   %-34s %-10s %-5s  %s"
                  % (name, "(package)", "-",
                     "offers %s" % os.path.basename(got) if got
                     else "FOUND NO PACKAGE to install"))
            if not got:
                bad += 1
            continue

        placed = j["placed"].replace(wsl(root) + "/", "")
        here = os.path.join(root, placed)
        n_disk = sum(len(f) for _d, _s, f in os.walk(here))
        line = "   %-34s %-10s %-5d file(s)" % (name, j["tid"], n_disk)
        # 1 - the app folder is named after the title id
        if not placed or placed != j["tid"]:
            print(line + "  PLACED AT %r, not the title id" % placed)
            bad += 1
            continue
        # 1 - the data directory went where it was told, and only there
        if spec:
            if not os.path.isdir(dataroot) or not os.listdir(dataroot):
                print(line + "  the catalogue named %s and nothing arrived there" % dataroot)
                bad += 1
                continue
            line += "  + %d in the recorded data folder" % sum(
                len(f) for _d, _s, f in os.walk(dataroot))
        elif j["skipped"]:
            line += "  skipped (named): " + ",".join(j["skipped"])

        # 2 - MERGE. A file the owner put there survives a second install.
        mine = os.path.join(here, "pms-merge-probe.txt")
        io.open(mine, "w", encoding="utf-8").write("the owner's own file")
        deep = os.path.join(here, "assets", "roms")
        os.makedirs(deep, exist_ok=True)
        rom = os.path.join(deep, "a-game.rom")
        io.open(rom, "w", encoding="utf-8").write("x" * 1024)
        r2 = sh([wsl(harness), "install", wsl(a), wsl(root), "", spec])
        if r2.returncode != 0:
            print(line + "  a SECOND install failed: %s" % (r2.stdout or r2.stderr).strip()[:120])
            bad += 1
            continue
        if not os.path.isfile(mine) or not os.path.isfile(rom):
            print(line + "  a second install DESTROYED the owner's files - it replaced, "
                         "it did not merge")
            bad += 1
            continue
        print(line + "  merge OK")
    # 3 - an unnamed data directory must be reported, not placed
    sx = [a for a in archives if "PS5SX2" in os.path.basename(a)]
    if sx:
        root = os.path.join(work, "_hb2")
        shutil.rmtree(root, ignore_errors=True)
        os.makedirs(root)
        r = sh([wsl(harness), "install", wsl(sx[0]), wsl(root), "", ""])
        j = json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
        named = "PCSX2" in (j.get("skipped") or [])
        said = "PCSX2" in (j.get("why") or "")
        print("   %-34s with NO recorded data folder: %s"
              % (os.path.basename(sx[0]),
                 "named it and left it alone" if (named and said) else "DID NOT SAY"))
        if not (named and said):
            bad += 1
    return bad


def made_archives(work):
    """Archives built here, in the shapes a release archive comes in.

    NOT A STAND-IN FOR A REAL ONE. A real release archive handed to this tool on the command line
    is still read, compared and planned exactly as before, and these do not replace it. They exist
    because stages 2 and 3 were skipped on every machine that had no archive to hand, while the
    last line still said OK - so the container reader and the two planners were unproven by the
    suite that reports on them.

    Each shape below is one a reader can get wrong on its own:
      stored         compress_type=ZIP_STORED - no deflate stream at all, just bytes to copy
      nested         directories several deep, which is where a path join goes wrong
      no-dir-entries many zip writers omit the explicit directory records; the reader has to
                     create the tree from the file paths
      empty          a zero-byte member, which is a deflate stream of no blocks
      boundary       members at and either side of the 32 KB window the decoder slides
      long-path      a path near the limit the reader copies into
      incompressible random bytes, where deflate emits a STORED block inside a deflated member
    """
    import random as _rnd
    import zipfile as _zf

    out = []
    made = os.path.join(work, "_made")
    shutil.rmtree(made, ignore_errors=True)
    os.makedirs(made)

    WIN = 32 * 1024
    _rnd.seed(20261009)          # fixed, so a failure is reproducible

    def write(name, members):
        p = os.path.join(made, name)
        with _zf.ZipFile(p, "w", _zf.ZIP_DEFLATED) as z:
            for path, data, how in members:
                zi = _zf.ZipInfo(path)
                zi.compress_type = how
                zi.external_attr = 0o644 << 16
                z.writestr(zi, data)
        out.append(p)

    text = (b"PKG MUTANT SHOP. " * 64)
    rnd = bytes(bytearray(_rnd.getrandbits(8) for _ in range(WIN + 1017)))

    # A FOLDER APP, which is the shape the console actually installs: one title-id directory at
    # the top with the app inside it. Both planners have to find the app root and the title id.
    write("folder-app.zip", [
        ("PPSA90001/eboot.bin", text * 3, _zf.ZIP_DEFLATED),
        ("PPSA90001/sce_sys/param.json", b'{"titleId":"PPSA90001"}', _zf.ZIP_DEFLATED),
        ("PPSA90001/sce_sys/icon0.png", rnd[:4096], _zf.ZIP_STORED),
        ("PPSA90001/sce_module/libc.prx", text, _zf.ZIP_DEFLATED),
        ("PPSA90001/assets/deep/deeper/deepest/notes.txt", b"", _zf.ZIP_DEFLATED),
    ])

    # THE SAME THING WRAPPED IN A RELEASE FOLDER, because that is how most projects publish:
    # <project>-<tag>/<TITLEID>/... - so the app root is not the first path component.
    write("folder-app-wrapped.zip", [
        ("MyEmu-v1.2.3/PPSA90002/eboot.bin", text * 2, _zf.ZIP_DEFLATED),
        ("MyEmu-v1.2.3/PPSA90002/sce_sys/param.json", b'{"titleId":"PPSA90002"}', _zf.ZIP_DEFLATED),
        ("MyEmu-v1.2.3/README.md", text, _zf.ZIP_DEFLATED),
    ])

    # A PACKAGE ARCHIVE - one or more .pkg files, which is the other kind the planner reports.
    write("packages.zip", [
        ("game.pkg", rnd[:WIN], _zf.ZIP_STORED),
        ("patch.pkg", text * 5, _zf.ZIP_DEFLATED),
    ])

    # THE AWKWARD SHAPES, all in one: sizes on and around the sliding window, a stored member, an
    # empty member, an incompressible member and a path near the length the reader copies into.
    deep = "/".join(["d%02d" % i for i in range(12)])
    write("edges.zip", [
        ("on-the-window.bin", text[:1] * WIN, _zf.ZIP_DEFLATED),
        ("one-under.bin", text[:1] * (WIN - 1), _zf.ZIP_DEFLATED),
        ("one-over.bin", text[:1] * (WIN + 1), _zf.ZIP_DEFLATED),
        ("two-windows-and-a-bit.bin", text[:1] * (WIN * 2 + 7), _zf.ZIP_DEFLATED),
        ("empty.bin", b"", _zf.ZIP_DEFLATED),
        ("stored.bin", rnd, _zf.ZIP_STORED),
        ("incompressible.bin", rnd, _zf.ZIP_DEFLATED),
        ("one-byte.bin", b"x", _zf.ZIP_DEFLATED),
        (deep + "/a-fairly-long-name-for-a-file-inside-a-release.txt", text, _zf.ZIP_DEFLATED),
    ])

    # NO DIRECTORY ENTRIES AT ALL. Written above too - ZipInfo members are files only - so this
    # one says so by name, because a reader that relies on the directory records fails here and
    # nowhere else.
    write("no-dir-entries.zip", [
        ("PPSA90003/sce_sys/param.json", b'{"titleId":"PPSA90003"}', _zf.ZIP_DEFLATED),
        ("PPSA90003/eboot.bin", text, _zf.ZIP_DEFLATED),
    ])

    return out


# ------------------------------------------------------------------------------------------------
# 5. THE PACK LANE (4.0.0, CONTRACT E7.12, the console's half): zip_plan_pack, zp_pack_dest_rule,
#    zp_pack_place and zp_pack_version in shared/pms_zplan.h, run through the harness. The PC's
#    half (payloads.zip_plan with a pack_dir) is held to these answers by its own agreement case.
# ------------------------------------------------------------------------------------------------
OLD_REF = "8401f8a"                     # the 3.99.5 release: what every non-pack answer must stay
OLD_FILES = ("tools/archive_harness.c", "shared/pms_inflate.h", "shared/pms_zip.h",
             "shared/pms_zplan.h", "shared/pms_install.h")
TOP = "switch-ui"
DEST = "/data/prosperoeden/launchers/switch-ui"
SPEC = TOP + ":" + DEST
DEST_REL = DEST.lstrip("/")
PACK_MARK = "4.0.0: A DATA PACK"        # where the pack lane starts in pms_zplan.h
PACK_CODES = {
    0: "ok", -30: "bad-key", -31: "not-data", -32: "dotdot", -33: "bad-path", -34: "shallow",
    -35: "not-key", -36: "protected", -37: "not-pack", -38: "unsafe", -39: "no-app", -40: "not-dir",
    -41: "busy", -42: "read", -43: "write", -44: "too-long", -45: "prune", -46: "commit"}


class Checks:
    """Named checks: each prints ok or FAIL with its name, so a perturbation can see WHICH went red."""

    def __init__(self):
        self.bad = 0
        self.n = 0

    def ok(self, cond, name, detail=""):
        self.n += 1
        if cond:
            print("   ok   " + name)
        else:
            self.bad += 1
            print("   FAIL " + name + ((": " + str(detail)[:700]) if detail != "" else ""))
        return bool(cond)


def hx(harness, *args):
    """One harness call; (rc, parsed JSON or None, raw text)."""
    import json
    r = sh([wsl(harness)] + [str(a) for a in args], timeout=600)
    out = (r.stdout or "").strip()
    j = None
    if out.startswith("{"):
        try:
            j = json.loads(out)
        except Exception:
            j = None
    return r.returncode, j, out + ("\n" + r.stderr if r.stderr else "")


def zwrite(path, members):
    """members: (name, bytes or None for a folder entry, compress_type)."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data, how in members:
            zi = zipfile.ZipInfo(name)
            zi.compress_type = how
            if name.endswith("/"):
                zi.external_attr = (0o40755 << 16) | 0x10
            else:
                zi.external_attr = 0o644 << 16
            z.writestr(zi, b"" if data is None else data)
    return path


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with io.open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pack_members(top=TOP, version="1.005.000", seed=4005):
    """A pack shaped like SwitchLauncher 1.005.000: one folder, a manifest with the version, Lua,
    assets and sounds - and one empty folder, because an empty folder is part of a tree."""
    import json
    r = random.Random(seed)

    def blob(n):
        return bytes(bytearray(r.getrandbits(8) for _ in range(n)))
    D, S = zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED
    man = json.dumps({"schema": 1, "id": "switch-ui", "name": "Switch UI",
                      "api": {"major": 1, "min_minor": 1}, "entry": "main.lua",
                      "version": version}, indent=2).encode("utf-8")
    return [
        (top + "/ASSET_NOTICES.md", b"Notices for the artwork.\n" * 20, D),
        (top + "/LICENSE", b"license text\n" * 200, D),
        (top + "/README.md", b"# Switch UI\n" * 90, D),
        (top + "/main.lua", ("-- main %s\n" % version).encode("ascii") * 400, D),
        (top + "/loading.json", b'{"scene": 2}', D),
        (top + "/manifest.json", man, D),
        (top + "/assets/font.pefont", blob(70000), D),
        (top + "/assets/stock-ui.tga", blob(33000), S),
        (top + "/assets/sounds/focus_01.wav", blob(380), D),
        (top + "/assets/sounds/launch_01.wav", blob(5000), D),
        (top + "/assets/empty/", None, D),
    ]


def pack_zips(work):
    """Every archive the pack stage reads: the pack, and each shape that must NOT be one."""
    d = os.path.join(work, "_packs")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    D = zipfile.ZIP_DEFLATED
    z = {}
    z["pack"] = zwrite(os.path.join(d, "SwitchLauncher-1.005.000.zip"), pack_members())
    z["pack-old"] = zwrite(os.path.join(d, "SwitchLauncher-1.004.000.zip"),
                           pack_members(version="1.004.000", seed=4004))
    z["two-tops"] = zwrite(os.path.join(d, "two-tops.zip"),
                           pack_members() + [("other-ui/main.lua", b"x", D)])
    z["loose"] = zwrite(os.path.join(d, "loose-file.zip"),
                        pack_members() + [("README.md", b"x", D)])
    z["app"] = zwrite(os.path.join(d, "pack-with-app.zip"),
                      pack_members() + [(TOP + "/eboot.bin", b"\x7fELF" + b"x" * 64, D)])
    z["pkg"] = zwrite(os.path.join(d, "pack-with-pkg.zip"),
                      pack_members() + [(TOP + "/extra.pkg", b"\x7fCNT" + b"x" * 64, D)])
    z["dirs-only"] = zwrite(os.path.join(d, "dirs-only.zip"),
                            [(TOP + "/", None, D), (TOP + "/assets/", None, D)])
    z["dotdot"] = zwrite(os.path.join(d, "dotdot.zip"),
                         pack_members() + [(TOP + "/../evil.txt", b"out of the folder", D)])
    z["stage-name"] = zwrite(os.path.join(d, "stage-name.zip"),
                             pack_members() + [(TOP + "/.pms-pack-new/x", b"x", D)])
    # A pack whose top folder IS the emulator's data root: mapped to /data/prosperoeden it would
    # replace the emulator's games and settings. The rule refuses it (shallow).
    z["top-prosperoeden"] = zwrite(os.path.join(d, "prosperoeden-pack.zip"),
                                   pack_members(top="prosperoeden"))
    z["top-assets"] = zwrite(os.path.join(d, "assets-pack.zip"), pack_members(top="assets"))
    # DAMAGED: the last member, stored, with one byte of its data flipped - its CRC no longer
    # matches. Everything before it extracts; the placement must still leave the old pack alone.
    dm = pack_members() + [(TOP + "/zz-last.bin", bytes(bytearray(range(256))) * 64,
                            zipfile.ZIP_STORED)]
    p = zwrite(os.path.join(d, "damaged.zip"), dm)
    with zipfile.ZipFile(p) as zz:
        info = zz.getinfo(TOP + "/zz-last.bin")
    raw = bytearray(io.open(p, "rb").read())
    off = info.header_offset
    nlen = raw[off + 26] | (raw[off + 27] << 8)
    elen = raw[off + 28] | (raw[off + 29] << 8)
    at = off + 30 + nlen + elen + 1000
    raw[at] ^= 0x5A
    io.open(p, "wb").write(bytes(raw))
    z["damaged"] = p
    # NAMES AS LONG AS THE PLANNER TAKES (388 bytes), for the path-length refusal.
    z["long-names"] = zwrite(os.path.join(d, "long-names.zip"), pack_members() + [
        (TOP + "/" + ("d" * 60 + "/") * 6 + "ffffffff.txt", b"deep", D)])
    # A FILE UNDER THE NAME ANOTHER ONE IS EXTRACTED THROUGH ("<name>.part"): shipped first it would be
    # written over; shipped after, both are there.
    z["part-first"] = zwrite(os.path.join(d, "part-first.zip"),
                             [(TOP + "/main.lua.part", b"a file of the pack", D)] + pack_members())
    z["part-after"] = zwrite(os.path.join(d, "part-after.zip"),
                             pack_members() + [(TOP + "/main.lua.part", b"a file of the pack", D)])
    # "./x" IS x on the disk: the staging folder's name in other words, over a file of the pack.
    z["dot-name"] = zwrite(os.path.join(d, "dot-name.zip"),
                           pack_members() + [(TOP + "/./.pms-pack-new/main.lua", b"not the pack's main.lua", D)])
    # ONE NAME, A FILE AND A FOLDER: both cannot be there.
    z["file-and-folder"] = zwrite(os.path.join(d, "file-and-folder.zip"),
                                  pack_members() + [(TOP + "/main.lua/", None, D)])
    # THE MANIFEST NOT LAST IN THE ARCHIVE: its directory has more to read after that entry.
    z["manifest-first"] = zwrite(os.path.join(d, "manifest-first.zip"),
                                 sorted(pack_members(), key=lambda m: not m[0].endswith("/manifest.json")))
    # AS DEEP AS A TREE CAN BE REMOVED AGAIN (48 folders, ZP_PACK_DEPTH), and one deeper.
    for n in (48, 49):
        z["deep-%d" % n] = zwrite(os.path.join(d, "deep-%d.zip" % n),
                                  pack_members() + [(TOP + "/" + "d/" * n + "f", b"deep down", D)])
    return z


def zip_tree(zpath, top):
    """The tree a pack's top folder holds: {rel: sha256} and the set of folders (explicit and implied)."""
    files, dirs = {}, set()
    with zipfile.ZipFile(zpath) as z:
        for i in z.infolist():
            n = i.filename
            if not n.startswith(top + "/"):
                continue
            rel = n[len(top) + 1:]
            if not rel:
                continue
            if n.endswith("/"):
                rel = rel.rstrip("/")
                dirs.add(rel)
            else:
                files[rel] = sha_bytes(z.read(i))
            parts = rel.split("/")
            for k in range(1, len(parts)):
                dirs.add("/".join(parts[:k]))
    return files, dirs


def disk_tree(root):
    """The same shape read from disk: {rel: sha256} of files, folders, and links (never followed)."""
    files, dirs, links = {}, set(), set()
    if not os.path.isdir(root):
        return None
    for dirpath, ds, fs in os.walk(root):
        rd = os.path.relpath(dirpath, root).replace("\\", "/")
        rd = "" if rd == "." else rd + "/"
        keep = []
        for x in ds:
            full = os.path.join(dirpath, x)
            if os.path.islink(full):
                links.add(rd + x)
            else:
                dirs.add(rd + x)
                keep.append(x)
        ds[:] = keep
        for x in fs:
            full = os.path.join(dirpath, x)
            if os.path.islink(full):
                links.add(rd + x)
            else:
                files[rd + x] = sha_file(full)
    return files, dirs, links


def snap(root, skip=None):
    """Every path under `root` except under `skip`: files by (size, sha256, mtime), folders and
    links by kind. Two equal snapshots mean nothing there was created, changed or removed."""
    out = {}
    for dirpath, ds, fs in os.walk(root):
        rd = os.path.relpath(dirpath, root).replace("\\", "/")
        rd = "" if rd == "." else rd + "/"
        keep = []
        for x in ds:
            rel = rd + x
            if skip and (rel == skip or rel.startswith(skip + "/")):
                continue
            full = os.path.join(dirpath, x)
            if os.path.islink(full):
                out[rel] = ("link",)
            else:
                out[rel] = ("dir",)
                keep.append(x)
        ds[:] = keep
        for x in fs:
            rel = rd + x
            if skip and (rel == skip or rel.startswith(skip + "/")):
                continue
            full = os.path.join(dirpath, x)
            if os.path.islink(full):
                out[rel] = ("link",)
                continue
            # A LINK WSL MADE IS NO LINK TO WINDOWS' islink (4.0.2): the outside link the refusal cases plant with
            # `ln -s` is a WSL symlink, and since a Windows update os.stat refuses it outright (WinError 1920,
            # measured on the 4.0.1 tree too). Windows cannot follow it, so it is the link it is.
            try:
                st = os.stat(full)
            except OSError:
                out[rel] = ("link",)
                continue
            out[rel] = ("file", st.st_size, sha_file(full), st.st_mtime_ns)
    return out


def snap_diff(a, b):
    ks = sorted(set(a) | set(b))
    return [k for k in ks if a.get(k) != b.get(k)][:8]


def put(root, rel, data):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, "wb").write(data)


def console_fs(work, name, app=True, old_pack=True, link=True):
    """A pretend console: the emulator's data root with games and settings, a second launcher, a
    sibling whose name starts like the pack's, another emulator's data, an app folder - and, when
    asked, the OLD pack, carrying every shape an update has to clean up. Returns (root, made_link)."""
    root = os.path.join(work, "_fs", name)
    shutil.rmtree(root, ignore_errors=True)
    if os.path.exists(root):
        shutil.rmtree(root)
    os.makedirs(os.path.join(root, "data"))
    r = random.Random(77)
    if app:
        put(root, "data/prosperoeden/games/a-game.iso", bytes(bytearray(r.getrandbits(8) for _ in range(9000))))
        put(root, "data/prosperoeden/config/launcher-state/switch-ui.json", b'{"theme": "dark"}')
        put(root, "data/prosperoeden/config/force-builtin-launcher", b"")
        put(root, "data/prosperoeden/launchers/other-ui/main.lua", b"-- another launcher")
        put(root, "data/prosperoeden/launchers/switch-ui-old/keep.txt", b"a sibling, not the pack")
    put(root, "data/PCSX2/bios/bios.bin", b"another emulator's data")
    put(root, "data/homebrew/PPSA99008/eboot.bin", b"\x7fELF an app")
    put(root, "data/homebrew/PPSA99008/assets/roms/game.rom", b"a game inside an app folder")
    made_link = False
    if app and old_pack:
        old = DEST_REL
        put(root, old + "/main.lua", b"-- main 1.004.000\n")
        put(root, old + "/manifest.json", b'{"version": "1.004.000"}')
        put(root, old + "/stale.lua", b"a file the new pack no longer ships")
        put(root, old + "/assets/font.pefont", b"the old font")
        put(root, old + "/assets/old-only.tga", b"old art")
        put(root, old + "/assets/sounds", b"a FILE where the new pack has a folder")
        put(root, old + "/oldsub/deep/x.bin", b"a whole old folder")
        put(root, old + "/loading.json/inner.txt", b"a FOLDER where the new pack has a file")
        if link:
            lk = wsl(os.path.join(root, *old.split("/"), "link-out"))
            r2 = sh(["bash", "-lc", "ln -s ../../games '%s' && test -L '%s'" % (lk, lk)])
            made_link = r2.returncode == 0
    return root, made_link


def git_has(root, ref):
    """Is commit `ref` in the history `root` belongs to? Git is asked: in a worktree .git is a file, and a
    copy made from an archive of the repository has no history at all."""
    try:
        r = subprocess.run(["git", "-C", root, "cat-file", "-e", ref + "^{commit}"],
                           capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0


def build_old(work, sources=None):
    """The 3.99.5 harness from the 3.99.5 sources: (program, "", ""), or (None, why it was skipped, "") when
    this copy's history does not hold them, or (None, "", what went wrong) - which is a failure."""
    if sources is None:
        if not git_has(ROOT, OLD_REF):
            return None, "%s is not in this copy's git history" % OLD_REF, ""
        sources = {}
        for rel in OLD_FILES:
            r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (OLD_REF, rel)], capture_output=True)
            if r.returncode != 0:
                return None, "", "git did not give %s:%s" % (OLD_REF, rel)
            sources[rel] = r.stdout
    old = os.path.join(work, "_old")
    shutil.rmtree(old, ignore_errors=True)
    out = os.path.join(work, "archive_harness_3995")
    for rel, data in sources.items():
        # its scratch folder was one for every run: this run's instead, as the new harness is built
        put(old, rel, data.replace(b'"/tmp/pms-archive-harness"', ('"%s"' % shop_dir(out)).encode("utf-8")))
    r = sh(["bash", "-lc", "gcc -O2 -Wall -Wextra -Wno-unused-function -o '%s' '%s'"
            % (wsl(out), wsl(os.path.join(old, "tools", "archive_harness.c")))])
    if r.returncode != 0:
        return None, "", "it did not compile: " + (r.stdout + r.stderr)[:300]
    return out, "", ""


def pack_fn_names(src_root):
    """Every function the pack lane defines in pms_zplan.h (after PACK_MARK)."""
    import re
    text = io.open(os.path.join(src_root, "shared", "pms_zplan.h"), encoding="utf-8").read()
    i = text.find(PACK_MARK)
    if i < 0:
        return []
    return sorted(set(re.findall(r"(?m)^static inline [^(;]*?\b(\w+)\(", text[i:])))


def frames_of(text):
    """{function: bytes} for every frame a compiler reported over the limit (gcc and clang forms)."""
    import re
    over = {}
    cur = None
    # Under a UTF-8 locale gcc quotes names with U+2018/U+2019 - the first run of this gate parsed
    # nothing for that reason, and only its control said so. LC_ALL=C is set too; both are read.
    q = "['‘’`]"
    for ln in text.splitlines():
        m = re.search(r"In function %s([A-Za-z_]\w*)%s" % (q, q), ln)
        if m:
            cur = m.group(1)
        m = re.search(r"the frame size of (\d+) bytes is larger than", ln)
        if m and cur:
            over[cur] = int(m.group(1))
        m = re.search(r"stack frame size \((\d+)\) exceeds limit \(\d+\) in %s([A-Za-z_]\w*)%s" % (q, q), ln)
        if m:
            over[m.group(2)] = int(m.group(1))
    return over


def stage_frames(chk, src_root, work):
    """No frame of the pack lane over 4 KiB - gcc, then each console's own toolchain."""
    print("== 5a. the pack lane's stack frames (-Wframe-larger-than=4096) ==")
    names = pack_fn_names(src_root)
    chk.ok(len(names) >= 15 and "zp_pack_place" in names and "zip_plan_pack" in names,
           "frames: the pack lane's functions are found in pms_zplan.h", names)
    hsrc = wsl(os.path.join(src_root, "tools", "archive_harness.c"))
    r = sh(["bash", "-lc", "export LC_ALL=C; gcc -std=gnu99 -O0 -fkeep-inline-functions -fkeep-static-functions "
            "-Wframe-larger-than=4096 -Wno-unused-function -c '%s' -o /dev/null 2>&1; echo rc=$?" % hsrc])
    out = r.stdout or ""
    over = frames_of(out)
    chk.ok("rc=0" in out, "frames: gcc compiles the harness at -O0", out[-600:])
    chk.ok("zip_find_dir" in over, "frames: gcc reports zip_find_dir's 66 KB frame (control)", over)
    bigs = dict((n, over[n]) for n in names if n in over)
    chk.ok(not bigs, "frames: gcc - no pack-lane frame over 4096 bytes", bigs)
    env = ('export LC_ALL=C; export LD_LIBRARY_PATH="$HOME/clang18/usr/lib/llvm-18/lib:'
           '$HOME/clang18/usr/lib/x86_64-linux-gnu"')
    for con, cc in (("PS5", "$HOME/sdk/ps5-payload-sdk/bin/prospero-clang"),
                    ("PS4", "$HOME/sdk/ps4-payload-sdk/bin/orbis-clang")):
        obj = os.path.join(work, "frames-%s.o" % con)
        r = sh(["bash", "-lc", env + "\ncc=%s; [ -x \"$cc\" ] || { echo MISSING; exit 0; }; "
                "\"$cc\" -O0 -Wframe-larger-than=4096 -c '%s' -o '%s' 2>&1; echo rc=$?" % (cc, hsrc, wsl(obj))])
        out = r.stdout or ""
        if out.strip().startswith("MISSING"):
            skipped("5a on the %s's toolchain" % con, "its SDK is not in WSL")
            continue
        over = frames_of(out)
        chk.ok("rc=0" in out, "frames: the %s toolchain compiles the harness" % con, out[-600:])
        chk.ok(os.path.isfile(obj) or "rc=0" not in out, "frames: ...into this run's own folder (%s)" % con, obj)
        chk.ok("zip_find_dir" in over, "frames: the %s toolchain reports zip_find_dir's frame (control)" % con,
               over or out[-300:])
        bigs = dict((n, over[n]) for n in names if n in over)
        chk.ok(not bigs, "frames: %s - no pack-lane frame over 4096 bytes" % con, bigs)


def plan_part(j):
    keys = ("rc", "ok", "kind", "why", "app_root", "tid", "entries", "unsafe", "pkgs", "data_roots")
    return dict((k, j.get(k)) for k in keys) if j else None


def stage_before_after(chk, harness, work, archives, built=None):
    """Every archive that is not a pack answers exactly as 3.99.5 did. `built` is build_old()'s answer."""
    import json
    print("== 5b. every archive that is not a pack: the 3.99.5 answers ==")
    old, why, broken = built or build_old(work)
    if why:
        skipped("5b 3.99.5's answers", why)
        return
    if not chk.ok(old, "3.99.5: its harness is built from its own sources", broken):
        return
    for a in archives:
        nm = os.path.basename(a)
        ro = sh([wsl(old), "plan", wsl(a)])
        rn = sh([wsl(harness), "plan", wsl(a)])
        chk.ok(ro.returncode == rn.returncode and ro.stdout == rn.stdout,
               "3.99.5: zip_plan answers %s byte for byte as before" % nm,
               "3.99.5 %r / now %r" % (ro.stdout.strip()[:300], rn.stdout.strip()[:300]))
        try:
            base = json.loads(rn.stdout)
        except Exception:
            base = None
        for spec in ("", "nothing:/data/a/b/c/nothing"):
            _rc, j, raw = hx(harness, "planpack", wsl(a), spec)
            same = (j is not None and base is not None and plan_part(j) == plan_part(base) and
                    not j["pack"]["is_pack"])
            chk.ok(same, "3.99.5: zip_plan_pack with %s answers %s as zip_plan does"
                   % ("no map" if not spec else "a map naming another folder", nm), raw[:400])
    # The install lane, the same way: the same reply and the same tree, 3.99.5 and now.
    made = [a for a in archives if os.path.basename(a) in
            ("folder-app.zip", "folder-app-wrapped.zip", "packages.zip", "edges.zip",
             "no-dir-entries.zip", "SwitchLauncher-1.005.000.zip")]
    for a in made:
        nm = os.path.basename(a)
        trees, outs = [], []
        for tag, h in (("old", old), ("new", harness)):
            root = os.path.join(work, "_ba", tag)
            shutil.rmtree(root, ignore_errors=True)
            os.makedirs(root)
            r = sh([wsl(h), "install", wsl(a), wsl(root), "", ""])
            outs.append((r.returncode, (r.stdout or "").replace(wsl(root), "<root>")))
            trees.append(disk_tree(root))
        chk.ok(outs[0] == outs[1] and trees[0] == trees[1],
               "3.99.5: archive_install places %s exactly as before" % nm,
               "%r / %r" % (outs[0], outs[1]))


def rule_cases():
    """(what, key, destination, protected roots, the code) - the destination rule, case by case."""
    long_dest = "/data/prosperoeden/launchers/" + "x" * 380 + "/switch-ui"
    return [
        ("the SwitchLauncher mapping is taken", TOP, DEST, "", "ok"),
        ("a deeper mapping ending in its key is taken", "d", "/data/a/b/c/d", "", "ok"),
        ("a mapping to /data/prosperoeden is refused", TOP, "/data/prosperoeden", "", "shallow"),
        ("a mapping to /data/prosperoeden named after it is refused", "prosperoeden",
         "/data/prosperoeden", "", "shallow"),
        ("a 3-component path is refused", TOP, "/data/prosperoeden/switch-ui", "", "shallow"),
        ("an app folder's place is refused", "PPSA99008", "/data/homebrew/PPSA99008", "", "shallow"),
        ("a path not ending in the top folder name is refused", TOP,
         "/data/prosperoeden/launchers/other-ui", "", "not-key"),
        ("a path one folder below the pack is refused", TOP, DEST + "/inner", "", "not-key"),
        ("'..' in the destination is refused", TOP, "/data/prosperoeden/launchers/../switch-ui", "", "dotdot"),
        ("'..' at the end is refused", "..", "/data/prosperoeden/launchers/..", "", "bad-key"),
        ("outside /data is refused", TOP, "/user/data/prosperoeden/launchers/switch-ui", "", "not-data"),
        ("a relative path is refused", TOP, "data/prosperoeden/launchers/switch-ui", "", "not-data"),
        ("/data itself is refused", TOP, "/data", "", "not-data"),
        ("an empty destination is refused", TOP, "", "", "not-data"),
        ("an empty component is refused", TOP, "/data//prosperoeden/launchers/switch-ui", "", "bad-path"),
        ("a trailing '/' is refused", TOP, DEST + "/", "", "bad-path"),
        ("a '.' component is refused", TOP, "/data/prosperoeden/./launchers/switch-ui", "", "bad-path"),
        ("a backslash is refused", TOP, "/data/prosperoeden\\launchers\\x/switch-ui", "", "bad-path"),
        ("a destination of 400 bytes or more is refused", TOP, long_dest, "", "bad-path"),
        ("an empty key is refused", "", DEST, "", "bad-key"),
        ("a key holding '/' is refused", "launchers/switch-ui", DEST, "", "bad-key"),
        ("a key of '.' is refused", ".", "/data/a/b/c/.", "", "bad-key"),
        ("a key holding ',' is refused", "a,b", "/data/a/b/c/a,b", "", "bad-key"),
        ("a key holding ':' is refused", "a:b", "/data/a/b/c/a:b", "", "bad-key"),
        ("an entry's app or data root is refused", TOP, DEST, DEST, "protected"),
        ("a root named as NAME:/path is refused", TOP, DEST, "SL:" + DEST, "protected"),
        ("a root written with a trailing '/' is refused", TOP, DEST, "/data/x/y," + DEST + "/", "protected"),
        ("a destination holding a protected root is refused", TOP, DEST,
         "PCSX2:/data/PCSX2," + DEST + "/roms", "protected"),
        ("inside a data root is allowed (switch-ui in ProsperoEden's)", TOP, DEST,
         "/data/prosperoeden", "ok"),
        ("a root that only starts like the pack's is not it", TOP, DEST,
         DEST + "-old,/data/prosperoeden/launchers/switch", "ok"),
    ]


def stage_pack_rule(chk, harness):
    """zp_pack_dest_rule: each rule, by the code it answers."""
    print("== 5c. the destination rule ==")
    for name, key, dest, protect, want in rule_cases():
        _rc, j, raw = hx(harness, "rule", key, dest, protect)
        got = j.get("code") if j else None
        good = got == want and (want == "ok") == (j.get("why") == "" if j else False)
        chk.ok(good, "rule: %s (%s)" % (name, want), "got %r: %s" % (got, raw[:300]))


def stage_pack_plan(chk, harness, z):
    """zip_plan_pack: kind 'pack' only for one folder of files named by the map."""
    print("== 5d. the planner: which archives are packs ==")
    files, _dirs = zip_tree(z["pack"], TOP)
    _rc, j, raw = hx(harness, "planpack", wsl(z["pack"]), SPEC)
    p = (j or {}).get("pack") or {}
    chk.ok(j and j["kind"] == "pack" and j["ok"] and p.get("is_pack") == 1 and p.get("code") == "ok"
           and p.get("top") == TOP and p.get("dest") == DEST and p.get("files") == len(files)
           and j["data_roots"] == [TOP] and not j["app_root"] and not j["pkgs"],
           "plan: the switch-ui pack is kind pack, mapped to %s with its %d files" % (DEST, len(files)), raw[:600])
    _rc, j, raw = hx(harness, "planpack", wsl(z["pack"]),
                     "a:/data/x/y/z/a,switch-ui:" + DEST + ",b:/data/q/r/s/b")
    chk.ok(j and j["kind"] == "pack" and j["pack"]["dest"] == DEST,
           "plan: the key is found among several", raw[:300])
    for nm, spec, code in (("a mapping to /data/prosperoeden", TOP + ":/data/prosperoeden", "shallow"),
                           ("a 3-component mapping", TOP + ":/data/prosperoeden/switch-ui", "shallow"),
                           ("a mapping not ending in the top folder name",
                            TOP + ":/data/prosperoeden/launchers/other-ui", "not-key"),
                           ("a mapping with '..'", TOP + ":/data/prosperoeden/launchers/../switch-ui", "dotdot"),
                           ("a mapping of 400 bytes or more",
                            TOP + ":/data/p/q/" + "y" * 400 + "/switch-ui", "bad-path"),
                           ("a mapping to a protected root", SPEC, "protected")):
        _rc, j, raw = hx(harness, "planpack", wsl(z["pack"]), spec,
                         DEST if code == "protected" else "")
        p = (j or {}).get("pack") or {}
        chk.ok(j and j["kind"] == "pack" and j["ok"] is False and p.get("is_pack") == 1 and
               p.get("code") == code and j["why"] and j["why"] == p.get("why"),
               "plan: %s is a pack the rule refuses (%s)" % (nm, code), raw[:400])
    _rc, j, raw = hx(harness, "planpack", wsl(z["top-prosperoeden"]), "prosperoeden:/data/prosperoeden")
    chk.ok(j and j["ok"] is False and j["pack"]["code"] == "shallow",
           "plan: a pack whose top folder is prosperoeden can never be mapped to /data/prosperoeden", raw[:300])
    for key, kind, what in (("two-tops", "data", "two top folders"), ("loose", "data", "a loose file at the top"),
                            ("app", "app", "an app inside"), ("pkg", "pkg", "a package inside"),
                            ("dirs-only", "data", "folders and no file"),
                            ("dotdot", "", "a name with '..'")):
        _rc, j, raw = hx(harness, "planpack", wsl(z[key]), SPEC)
        good = j and j["kind"] == kind and j["pack"]["is_pack"] == 0
        if key == "dotdot":
            good = good and j["ok"] is False and j["unsafe"]
        chk.ok(good, "plan: %s is not a pack (kind %r, as 3.99.5)" % (what, kind or '""'), raw[:400])
    _rc, j, raw = hx(harness, "planpack", wsl(z["pack"]), "other-ui:/data/prosperoeden/launchers/other-ui")
    chk.ok(j and j["kind"] == "data" and j["pack"]["is_pack"] == 0,
           "plan: a map that does not name the top folder leaves it data", raw[:300])


_HX_SEEN = {}


def hx1(harness, *args):
    """hx(), each question asked of the console's code once: --perturb-agree breaks the PC's side only."""
    k = (harness,) + args
    if k not in _HX_SEEN:
        _HX_SEEN[k] = hx(harness, *args)
    return _HX_SEEN[k]


def agree_zips(work, z):
    """The pack stage's archives and a few more whose ONE answer both sides have to give."""
    D = zipfile.ZIP_DEFLATED
    d = os.path.join(work, "_agree")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    out = dict(z)
    out["second-empty"] = zwrite(os.path.join(d, "second-empty.zip"), pack_members() + [("empty-ui/", None, D)])
    for n in (95, 96):
        top = "k" * n
        out["top-%d" % n] = zwrite(os.path.join(d, "top-%d.zip" % n), [(top + "/a.lua", b"x", D)])
    out["one-file"] = zwrite(os.path.join(d, "one-file.zip"), [("readme.txt", b"x", D)])
    return out


def stage_pack_agree(chk, harness, work, z, PM):
    """The PC's pack rules against the console's, over the same destinations, archives and manifests."""
    import json
    print("== 5f. the PC's half gives the console's answer ==")
    e = u"\u00e9"
    cases = [(nm, k, d, p) for nm, k, d, p, _want in rule_cases()] + [
        ("a '..' and an empty component: the same one is named", TOP, "/data//x/../switch-ui", ""),
        ("a key of 95 bytes", "k" * 95, "/data/a/b/" + "k" * 95, ""),
        ("a key of 96 bytes", "k" * 96, "/data/a/b/" + "k" * 96, ""),
        ("a key of 96 bytes in 48 letters", e * 48, "/data/a/b/" + e * 48, ""),
        ("a key of 94 bytes in 47 letters", e * 47, "/data/a/b/" + e * 47, ""),
        ("a destination of exactly 399 bytes", "k", "/data/a/" + "x" * 389 + "/k", ""),
        ("a destination of exactly 400 bytes", "k", "/data/a/" + "x" * 390 + "/k", ""),
        ("a key with a backslash", "a\\b", "/data/a/b/a\\b", ""),
        ("protected roots that name nothing", TOP, DEST, ",NAME:,relative/path,:," + TOP),
        ("a protected root that is the whole of /data", TOP, DEST, "/data"),
    ]
    for nm, key, dest, protect in cases:
        _rc, j, raw = hx1(harness, "rule", key, dest, protect)
        c = (j or {}).get("code")
        mine = PM.pack_dest_rule(key, dest, protect)
        asl = PM.pack_dest_rule(key, dest, protect.split(",") if protect else [])
        chk.ok(c is not None and c == mine == asl, "agree: rule - %s (%s)" % (nm, c),
               "console %r, PC %r, PC with a list %r: %s" % (c, mine, asl, raw[:200]))

    zs = agree_zips(work, z)
    maps = [({TOP: DEST}, "", ""), ({}, "", " with no map"),
            ({"other-ui": "/data/prosperoeden/launchers/other-ui"}, "", " with another folder's map"),
            ({"a": "/data/x/y/z/a", TOP: DEST, "b": "/data/q/r/s/b"}, "/data/prosperoeden", " among several")]
    plans = [(nm, m, pr, "%s%s" % (nm, sfx)) for nm in sorted(zs) for m, pr, sfx in maps]
    plans += [("pack", {TOP: "/data/prosperoeden/switch-ui"}, "", "the pack mapped to /data/prosperoeden/switch-ui"),
              ("pack", {TOP: DEST}, DEST + "/inner", "the pack over a protected root"),
              ("pack", {TOP: ""}, "", "the pack mapped nowhere"),
              ("top-prosperoeden", {"prosperoeden": "/data/prosperoeden"}, "", "a pack named after the data root"),
              ("top-95", {"k" * 95: "/data/a/b/" + "k" * 95}, "", "a top folder of 95 bytes, mapped"),
              ("top-96", {"k" * 96: "/data/a/b/" + "k" * 96}, "", "a top folder of 96 bytes, mapped")]
    for nm, m, pr, what in plans:
        _rc, j, raw = hx1(harness, "planpack", wsl(zs[nm]), PM.pack_spec({"pack_dir": m}), pr)
        p = PM.zip_plan(zs[nm], pack_dir=m, protect=pr)
        if j is None:
            chk.ok(False, "agree: plan - %s" % what, "the console's planner did not answer: " + raw[:300])
            continue
        k, q = j["pack"], p.get("pack") or {}
        kind = p["kind"]
        # TWO WORDS THAT DIFFER ON PURPOSE (3.99.5's, and not a pack on either side): an archive nothing can
        # be done with is "" on the console and "unknown" on the PC - one that would write outside its
        # folder, and one that holds folders and no file, which the console calls "data".
        if nm == "dotdot" and j["kind"] == "" and kind == "unknown" and p["unsafe"] and j["unsafe"]:
            kind = ""
        if nm == "dirs-only" and j["kind"] == "data" and kind == "unknown" and not p["ok"]:
            kind, j = "data", dict(j, ok=False, data_roots=[])
        a = (j["kind"], bool(j["ok"]), j["app_root"], j["tid"], sorted(j["pkgs"]), j["entries"], bool(k["is_pack"]))
        b = (kind, p["ok"], p["app_root"], p["tid"], sorted(p["pkgs"]), p["entries"], p["kind"] == "pack")
        if j["kind"] != "app" and not j["unsafe"]:
            a, b = a + (sorted(j["data_roots"]),), b + (sorted(p["data_roots"]),)
        if k["is_pack"]:
            a += (k["code"], k["top"], k["dest"], k["files"], k["bytes"] if k["code"] == "ok" else None, not k["why"])
            b += (q.get("code"), q.get("top"), q.get("dest"), q.get("files"),
                  q.get("bytes") if q.get("code") == "ok" else None, not p["why"])
        chk.ok(a == b, "agree: plan - %s" % what, "console %r / PC %r" % (a, b))

    # THE PACK'S OWN VERSION: the console reads it out of the placed folder, the PC out of the archive.
    D = zipfile.ZIP_DEFLATED
    vd = os.path.join(work, "_agree")
    for i, (what, man) in enumerate((
            ("the manifest's own", json.dumps({"id": "switch-ui", "version": "1.005.000", "name": "V 9"}, indent=2)),
            ("a manifest in one line", json.dumps({"version": "1.006.001-rc1", "api": {"major": 1}})),
            ("a manifest with no version", json.dumps({"id": "switch-ui", "api": {"major": 1}})),
            ("a version that is empty", json.dumps({"version": ""})), ("no manifest at all", None))):
        mem = [(TOP + "/main.lua", b"x", D)] + ([(TOP + "/manifest.json", man.encode("utf-8"), D)] if man else [])
        zp = zwrite(os.path.join(vd, "v%d.zip" % i), mem)
        fs = os.path.join(vd, "fs%d" % i)
        put(fs, DEST_REL + "/main.lua", b"x")
        if man:
            put(fs, DEST_REL + "/manifest.json", man.encode("utf-8"))
        _rc, j, raw = hx1(harness, "version", wsl(fs), DEST)
        v = PM.pack_zip_version(zp, {TOP: DEST})
        chk.ok(j is not None and j["version"] == v and bool(j["ok"]) == bool(v)
               and (i > 1 or v == ("1.005.000", "1.006.001-rc1")[i]),
               "agree: version - %s (%s)" % (what, v or "none"), "PC %r, console %s" % (v, raw[:200]))


# (the '# PERTURBED: (PC half)' label, the text in companion/payloads.py, what replaces it, the check)
AGREE_PERTURBATIONS = (
    ("three components are enough", "    if len(comps) < 4:\n        return \"shallow\"",
     "    if len(comps) < 3:\n        return \"shallow\""),
    ("the last component need not be the key", "    if comps[-1] != k:\n        return \"not-key\"\n", ""),
    ("'..' asked after the other path rules", (
        "    if b\"..\" in d:\n        return \"dotdot\"\n", "    if len(comps) < 4:\n        return \"shallow\""),
     ("", "    if b\"..\" in d:\n        return \"dotdot\"\n    if len(comps) < 4:\n        return \"shallow\"")),
    ("a key's length in letters, not bytes", "    if (not k or len(k) >= PACK_KEY_MAX or k in",
     "    if (not k or len(str(key)) >= PACK_KEY_MAX or k in"),
    ("a destination of 400 bytes is taken", "    if len(d) >= PACK_DEST_MAX or", "    if len(d) > PACK_DEST_MAX or"),
    ("only the very folder is protected, not what holds it", "(b == d or b.startswith(d + b\"/\"))", "(b == d)"),
    ("protected without the folder boundary", "(b == d or b.startswith(d + b\"/\"))", "(b.startswith(d))"),
    ("inside a protected root is refused too", "(b == d or b.startswith(d + b\"/\"))",
     "(b == d or b.startswith(d + b\"/\") or d.startswith(b.rstrip(b\"/\") + b\"/\"))"),
    ("NAME:/path not read", "            p = p.split(\":\", 1)[1] if \":\" in p else \"\"\n", "            p = \"\"\n"),
    ("two top folders are a pack", "        elif top != head:\n            return None\n", ""),
    ("an empty second folder is not a second one", "        elif top != head:\n            return None\n",
     "        elif top != head and not nm.endswith(\"/\"):\n            return None\n"),
    ("a loose file at the top is a pack", "            return None                               # a loose file",
     "            continue                                  # a loose file"),
    ("folder entries counted as files", "        if not nm.endswith(\"/\"):\n            files += 1",
     "        if True:\n            files += 1"),
    ("a pack asked for before an app or a package", "            if pkgs:\n                out.update({\"ok\": True, \"kind\": \"pkg\"",
     "            _t = _pack_top(z.infolist())\n            if pack_dir and _t and _t[0] in pack_dir:\n"
     "                return dict(out, ok=True, kind=\"pack\", pack={\"top\": _t[0], \"dest\": pack_dir[_t[0]], "
     "\"files\": _t[1], \"bytes\": _t[2], \"code\": \"ok\"})\n"
     "            if pkgs:\n                out.update({\"ok\": True, \"kind\": \"pkg\""),
    ("a destination the rule refuses is a plan that is ok", "out.update(kind=\"pack\", ok=(code == \"ok\"),",
     "out.update(kind=\"pack\", ok=True,"),
    ("the map written the other way round", "\",\".join(\"%s:%s\" % (k, v) for k, v in pd.items())",
     "\",\".join(\"%s:%s\" % (v, k) for k, v in pd.items())"),
    ("the version read from another key", ".get(\"version\"))\n        except Exception:\n            ver = \"\"",
     ".get(\"id\"))\n        except Exception:\n            ver = \"\""),
)


def perturb_agree(harness, work):
    """Each '# PERTURBED: (PC half)' line on a copy of companion/payloads.py in memory, watched go red."""
    path = os.path.join(ROOT, "companion", "payloads.py")
    src = io.open(path, encoding="utf-8").read()
    own = io.open(os.path.abspath(__file__), encoding="utf-8").read()
    tag = "# PERTURBED: (PC half) "
    said = [ln[len(tag):].split(" -> ", 1) for ln in own.splitlines() if ln.startswith(tag)]
    z = pack_zips(work)
    bad = []
    if [x[0] for x in said] != [p[0] for p in AGREE_PERTURBATIONS]:
        bad.append("the '(PC half)' lines are not the perturbations")
    want = dict((x[0], x[1].split(" | ")) for x in said)
    for label, old, new in AGREE_PERTURBATIONS:
        pairs = list(zip(old, new)) if isinstance(old, tuple) else [(old, new)]
        if [src.count(o) for o, _n in pairs] != [1] * len(pairs):
            bad.append("%s: its text is not in payloads.py exactly once" % label)
            continue
        t = src
        for o, nw in pairs:
            t = t.replace(o, nw)
        PM = types.ModuleType("payloads_agree")
        PM.__file__ = path
        exec(compile(t, path, "exec"), PM.__dict__)
        chk, red, keep = Checks(), [], sys.stdout
        sys.stdout = cap = io.StringIO()
        try:
            stage_pack_agree(chk, harness, work, z, PM)
        finally:
            sys.stdout = keep
        red = [ln[8:] for ln in cap.getvalue().splitlines() if ln.startswith("   FAIL ")]
        miss = [w for w in want.get(label, ["(no line)"]) if not any(r.startswith(w) for r in red)]
        print("  %-60s %s (%d red)" % (label, "STILL GREEN" if miss else "RED", len(red)))
        if miss:
            bad.append("%s: %r did not go red (%r)" % (label, miss, [r[:80] for r in red[:4]]))
    import payloads as P
    chk = Checks()
    stage_pack_agree(chk, harness, work, z, P)
    if chk.bad:
        bad.append("the real module does not agree")
    print("perturb (the PC half of the pack lane): %s (%d perturbations)"
          % ("FAIL" if bad else "OK", len(AGREE_PERTURBATIONS)))
    for b in bad:
        print("   " + b)
    return 1 if bad else 0


def tree_is(chk, at, files, dirs, label):
    """`at` holds exactly these files (by sha256) and folders, and no link."""
    t = disk_tree(at)
    if t is None:
        return chk.ok(False, label, "the folder is not there")
    f, d, lk = t
    return chk.ok(f == files and d == dirs and not lk, label,
                  "only on disk %s, missing %s, differ %s, folders %s / %s, links %s"
                  % (sorted(set(f) - set(files))[:5], sorted(set(files) - set(f))[:5],
                     [k for k in set(f) & set(files) if f[k] != files[k]][:5],
                     sorted(d - dirs)[:5], sorted(dirs - d)[:5], sorted(lk)[:5]))


def make_link(fs, rel, to):
    """A symbolic link at `rel` on the pretend console, pointing at `to`; False when none can be made here."""
    lk = wsl(os.path.join(fs, *rel.split("/")))
    if sh(["bash", "-lc", "ln -s '%s' '%s' && test -L '%s'" % (to, lk, lk)]).returncode == 0:
        return True
    no_links()
    return False


def no_links():
    if not any(s.startswith("5e's and 5g's links") for s in SKIPPED):
        skipped("5e's and 5g's links", "no symbolic link can be made here")


def stage_pack_place(chk, harness, work, z):
    """zp_pack_place on a pretend console: exactly the tree, nothing outside it."""
    print("== 5e. placing a pack ==")
    files, dirs = zip_tree(z["pack"], TOP)

    def place(fs, zp, spec=SPEC, protect="", extra=None):
        args = ["place", wsl(zp), wsl(fs), spec, protect] + ([extra] if extra else [])
        return hx(harness, *args)

    def exact(fs, label):
        return tree_is(chk, os.path.join(fs, *DEST_REL.split("/")), files, dirs, label)

    # 1. AN UPDATE over the old pack, which carries every shape the update must clean up.
    fs, made_link = console_fs(work, "update")
    if not made_link:
        no_links()
    before = snap(fs, skip=DEST_REL)
    games = snap(os.path.join(fs, "data", "prosperoeden", "games"))
    _rc, j, raw = place(fs, z["pack"])
    p = (j or {}).get("pack") or {}
    chk.ok(j and j["rc"] == 0 and p.get("ok") == 1 and p.get("code") == "ok" and p.get("files") == len(files),
           "place: the switch-ui pack is placed over the old one", raw[:600])
    exact(fs, "place: %s holds exactly the pack's tree - new files, replaced files, its empty folder, "
              "nothing else" % DEST)
    want_removed = 8 + (1 if made_link else 0)
    chk.ok(p.get("removed") == want_removed,
           "place: the old pack's %d leftovers went (stale file, old-only art, a file where a folder now "
           "is, a whole old folder, a folder where a file now is%s)" % (want_removed, ", the link" if made_link else ""),
           "removed %r" % p.get("removed"))
    chk.ok(snap(fs, skip=DEST_REL) == before,
           "place: nothing outside the pack was created, changed or removed (games, settings, the other "
           "launchers, switch-ui-old, other apps)", snap_diff(before, snap(fs, skip=DEST_REL)))
    chk.ok(snap(os.path.join(fs, "data", "prosperoeden", "games")) == games and games,
           "place: the folder the old pack's link pointed at is untouched", "")
    chk.ok(not os.path.exists(os.path.join(fs, *DEST_REL.split("/"), ".pms-pack-new")),
           "place: no staging folder is left", "")
    chk.ok(j and j["prog"][0] >= 1 and j["prog"][1] == len(files) and j["prog"][2] == len(files),
           "place: progress counts the pack's files to the end", (j or {}).get("prog"))
    _rc, jv, raw = hx(harness, "version", wsl(fs), DEST)
    chk.ok(jv and jv["ok"] == 1 and jv["version"] == "1.005.000",
           "version: manifest.json's version is the pack's (1.005.000)", raw[:200])

    # 2. THE SAME PACK AGAIN: nothing to remove, the same tree.
    before2 = snap(fs, skip=DEST_REL)
    _rc, j, raw = place(fs, z["pack"])
    chk.ok(j and j["rc"] == 0 and j["pack"]["removed"] == 0, "place: the same pack again removes nothing", raw[:300])
    exact(fs, "place: ...and leaves the same tree")
    chk.ok(snap(fs, skip=DEST_REL) == before2, "place: ...and nothing outside it", "")

    # 3. A FIRST INSTALL: no pack, no launchers folder yet.
    fs3, _ = console_fs(work, "first", old_pack=False)
    shutil.rmtree(os.path.join(fs3, "data", "prosperoeden", "launchers"))
    before3 = snap(fs3)
    _rc, j, raw = place(fs3, z["pack"])
    chk.ok(j and j["rc"] == 0 and j["pack"]["removed"] == 0, "place: a first install places the pack", raw[:300])
    exact(fs3, "place: ...exactly its tree")
    after3 = snap(fs3, skip=DEST_REL)
    added = sorted(set(after3) - set(before3))
    chk.ok(added == ["data/prosperoeden/launchers"] and
           all(after3.get(k) == v for k, v in before3.items()),
           "place: ...and outside it only the missing launchers folder was made", added)

    # 4. REFUSALS - each leaves the whole pretend console exactly as it was.
    def refused(label, fs, zp, code, spec=SPEC, protect=""):
        b = snap(fs)
        _rc, j, raw = place(fs, zp, spec, protect)
        p = (j or {}).get("pack") or {}
        chk.ok(j and j["rc"] != 0 and p.get("code") == code and p.get("ok") == 0 and p.get("why"),
               "place: %s is refused (%s)" % (label, code), raw[:400])
        chk.ok(snap(fs) == b, "place: ...and nothing at all was written (%s)" % label, snap_diff(b, snap(fs)))

    fs4, _ = console_fs(work, "refusals")
    refused("a mapping to /data/prosperoeden", fs4, z["pack"], "shallow", TOP + ":/data/prosperoeden")
    refused("the prosperoeden pack mapped to /data/prosperoeden", fs4, z["top-prosperoeden"], "shallow",
            "prosperoeden:/data/prosperoeden")
    refused("a 3-component mapping", fs4, z["pack"], "shallow", TOP + ":/data/prosperoeden/switch-ui")
    refused("a mapping not ending in the top folder name", fs4, z["pack"], "not-key",
            TOP + ":/data/prosperoeden/launchers/other-ui")
    refused("a mapping with '..'", fs4, z["pack"], "dotdot", TOP + ":/data/prosperoeden/launchers/../switch-ui")
    refused("a pack with a '..' name", fs4, z["dotdot"], "unsafe")
    refused("an archive with two top folders", fs4, z["two-tops"], "not-pack")
    refused("an archive with an app inside", fs4, z["app"], "not-pack")
    refused("a pack that ships the staging folder's name", fs4, z["stage-name"], "not-pack")
    refused("a protected destination", fs4, z["pack"], "protected", SPEC, "/data/x," + DEST)
    refused("a pack inside an app folder", fs4, z["top-assets"], "protected",
            "assets:/data/homebrew/PPSA99008/assets")
    refused("an archive that is not there", fs4, os.path.join(work, "_packs", "missing.zip"), "read")
    fs5, _ = console_fs(work, "no-app", app=False)
    refused("a pack whose app is not installed", fs5, z["pack"], "no-app")
    chk.ok(not os.path.exists(os.path.join(fs5, "data", "prosperoeden")),
           "place: ...and its data root was not made", "")
    fs6, _ = console_fs(work, "app-there", old_pack=False)
    put(fs6, DEST_REL + "/eboot.bin", b"\x7fELF")
    refused("a destination holding an app", fs6, z["pack"], "protected")
    fs6b, _ = console_fs(work, "app-param", old_pack=False)
    put(fs6b, DEST_REL + "/sce_sys/param.json", b'{"titleId": "PPSA99009"}')
    refused("a destination with only an app's param.json", fs6b, z["pack"], "protected")
    fs7, _ = console_fs(work, "not-dir", old_pack=False)
    os.makedirs(os.path.join(fs7, "data", "prosperoeden", "launchers"), exist_ok=True)
    put(fs7, DEST_REL, b"a file where the pack's folder goes")
    refused("a destination that is a file", fs7, z["pack"], "not-dir")
    fs8, _ = console_fs(work, "dest-link", old_pack=False)
    os.makedirs(os.path.join(fs8, "data", "prosperoeden", "launchers"), exist_ok=True)
    if make_link(fs8, DEST_REL, "../games"):
        refused("a destination that is a link to the games", fs8, z["pack"], "not-dir")
    # THE SAME ONE FOLDER UP: a file there, and a link to a folder that has a switch-ui of its own, which
    # following it would replace - a folder nobody named.
    fs8b, _ = console_fs(work, "up-file", old_pack=False)
    shutil.rmtree(os.path.join(fs8b, "data", "prosperoeden", "launchers"))
    put(fs8b, "data/prosperoeden/launchers", b"a file where the launchers folder goes")
    refused("a pack whose parent folder is a file", fs8b, z["pack"], "not-dir")
    fs8c, _ = console_fs(work, "up-link", old_pack=False)
    shutil.rmtree(os.path.join(fs8c, "data", "prosperoeden", "launchers"))
    put(fs8c, "data/other/switch-ui/mine.txt", b"not the pack's")
    if make_link(fs8c, "data/prosperoeden/launchers", "../other"):
        refused("a pack whose parent folder is a link to another one", fs8c, z["pack"], "not-dir")
    # ...BUT THE APP'S OWN FOLDER, /data/<x>, MAY BE ONE: the emulator kept on another drive.
    fs8d, _ = console_fs(work, "app-link", link=False)
    os.makedirs(os.path.join(fs8d, "usb0"))
    os.rename(os.path.join(fs8d, "data", "prosperoeden"), os.path.join(fs8d, "usb0", "prosperoeden"))
    if make_link(fs8d, "data/prosperoeden", "../usb0/prosperoeden"):
        there = "usb0/prosperoeden/launchers/" + TOP
        b = snap(fs8d, skip=there)
        _rc, j, raw = place(fs8d, z["pack"])
        chk.ok(j and j["rc"] == 0, "place: the app's folder is a link to another drive: the pack is placed", raw[:300])
        tree_is(chk, os.path.join(fs8d, *there.split("/")), files, dirs, "place: ...exactly its tree, over there")
        chk.ok(snap(fs8d, skip=there) == b, "place: ...and nothing else there was touched",
               snap_diff(b, snap(fs8d, skip=there)))

    # 4b. A NAME THAT WOULD END BADLY ONLY LATER: refused, with the old pack as it was.
    fs8e, _ = console_fs(work, "names", link=False)
    refused("a pack with the staging folder's name behind a './'", fs8e, z["dot-name"], "not-pack")
    refused("a pack 49 folders deep", fs8e, z["deep-49"], "not-pack")
    refused("a pack that ships main.lua.part before main.lua", fs8e, z["part-first"], "not-pack")
    refused("a pack with a file and a folder of one name", fs8e, z["file-and-folder"], "write")
    _rc, j, raw = place(fs8e, z["part-after"])
    pf, pd = zip_tree(z["part-after"], TOP)
    chk.ok(j and j["rc"] == 0, "place: main.lua.part after main.lua is a file like any other", raw[:300])
    tree_is(chk, os.path.join(fs8e, *DEST_REL.split("/")), pf, pd, "place: ...and both are there")
    _rc, j, raw = place(fs8e, z["deep-48"])
    at = wsl(os.path.join(fs8e, *DEST_REL.split("/"))) + "/" + "d/" * 48 + "f"      # past what Windows opens
    got = sh(["bash", "-lc", "cat '%s'" % at]).stdout
    chk.ok(j and j["rc"] == 0 and got == "deep down", "place: a pack 48 folders deep is placed", (raw[:300], got))
    _rc, j, raw = place(fs8e, z["pack"])
    chk.ok(j and j["rc"] == 0, "place: ...and updated again", raw[:300])
    exact(fs8e, "place: ...to exactly the new pack's tree")

    # 5. A DAMAGED ARCHIVE: the old pack is kept exactly as it was, and no staging is left.
    fs9, _ = console_fs(work, "damaged", link=False)
    b = snap(fs9)
    _rc, j, raw = place(fs9, z["damaged"])
    p = (j or {}).get("pack") or {}
    chk.ok(j and p.get("code") == "write" and p.get("zrc") == -13,
           "place: a damaged pack is refused (write, the CRC)", raw[:400])
    chk.ok(snap(fs9) == b, "place: ...the old pack and everything else exactly as they were, no staging left",
           snap_diff(b, snap(fs9)))

    # 5b. ...AND ON A FIRST INSTALL, the folders the attempt made go with it: an empty switch-ui in
    # launchers/ would be a launcher with nothing in it.
    fs9b, _ = console_fs(work, "damaged-first", old_pack=False)
    shutil.rmtree(os.path.join(fs9b, "data", "prosperoeden", "launchers"))
    b = snap(fs9b)
    _rc, j, raw = place(fs9b, z["damaged"])
    chk.ok(j and (j.get("pack") or {}).get("code") == "write",
           "place: a damaged pack on a first install is refused (write)", raw[:300])
    chk.ok(snap(fs9b) == b, "place: ...and leaves no folder behind (no launchers, no switch-ui)",
           snap_diff(b, snap(fs9b)))
    _rc, j, raw = place(fs9b, z["stage-name"])
    chk.ok(j and (j.get("pack") or {}).get("code") == "not-pack" and snap(fs9b) == b,
           "place: a refused shape on a first install leaves no folder behind either", raw[:300])
    # 5c. A PATH TOO LONG for the console's buffers is refused before anything is written - the
    # destination stretched (under 400 bytes, as the rule allows) so <stage>/<name> passes 790.
    lr = [n for n in zipfile.ZipFile(z["long-names"]).namelist() if len(n) > 300][0][len(TOP) + 1:]
    need = 800 - len(wsl(os.path.join(work, "_fs", "too-long"))) - len("/.pms-pack-new/") - len(lr)
    fill = max(need - len("/data/prosperoeden/launchers/") - len("/" + TOP) - 1, 2)
    long_dest = "/data/prosperoeden/launchers/%s/%s/%s" % ("L" * (fill // 2), "M" * (fill - fill // 2), TOP)
    fs9c, _ = console_fs(work, "too-long", old_pack=False)
    b = snap(fs9c)
    _rc, j, raw = place(fs9c, z["long-names"], TOP + ":" + long_dest)
    chk.ok(len(long_dest) < 400 and j and (j.get("pack") or {}).get("code") == "too-long" and snap(fs9c) == b,
           "place: a path too long for the console is refused, nothing written (%d-byte destination)"
           % len(long_dest), raw[:300])

    # 6. A STAGING FOLDER AN INTERRUPTED RUN LEFT BEHIND is cleared, not shipped.
    fs10, _ = console_fs(work, "leftover", link=False)
    put(fs10, DEST_REL + "/.pms-pack-new/half-written.part", b"from a run that never finished")
    _rc, j, raw = place(fs10, z["pack"])
    chk.ok(j and j["rc"] == 0, "place: a staging folder left behind does not stop an update", raw[:300])
    exact(fs10, "place: ...it is gone, and the tree is exact")

    # 7. ONE AT A TIME: a second placement while one runs answers busy and changes nothing.
    fs11, _ = console_fs(work, "busy", link=False)
    _rc, j, raw = place(fs11, z["pack"], SPEC, "", "reenter")
    chk.ok(j and j["rc"] == 0 and j["reentered"] == "busy",
           "place: a second placement while one runs answers busy; the first completes", raw[:300])
    exact(fs11, "place: ...with exactly the pack's tree")

    # 8. THE VERSION READER refuses what it should.
    _rc, jv, raw = hx(harness, "version", wsl(fs5), DEST)
    chk.ok(jv and jv["ok"] == 0 and jv["version"] == "", "version: no manifest, no version", raw[:200])
    _rc, jv, raw = hx(harness, "version", wsl(fs), "/data/prosperoeden/launchers/../launchers/switch-ui")
    chk.ok(jv and jv["ok"] == 0, "version: a path with '..' is not read", raw[:200])

    # 9. A REAL RELEASE, when one is handed over (PMS_PACK_ZIP): the same promises on its bytes.
    real = os.environ.get("PMS_PACK_ZIP", "")
    if real and os.path.isfile(real):
        rf, rd = zip_tree(real, TOP)
        fs12, _ = console_fs(work, "real", link=False)
        b = snap(fs12, skip=DEST_REL)
        _rc, j, raw = place(fs12, real)
        t = disk_tree(os.path.join(fs12, *DEST_REL.split("/")))
        chk.ok(j and j["rc"] == 0 and t and t[0] == rf and t[1] == rd and snap(fs12, skip=DEST_REL) == b,
               "place: the real %s is placed exactly, nothing outside it touched" % os.path.basename(real),
               raw[:300])
    else:
        print("   (PMS_PACK_ZIP names no release archive: the real-release case is not part of this run)")


# Every fault on its own copy of one pretend console, and then the same pack once more; after each placement
# the whole console's tree and the version that is read. One WSL call on WSL's own file system: some sixty
# placements, each of which takes seconds in a busy Windows folder.
FAULT_SH = r"""
export LC_ALL=C
T=$(mktemp -d) || exit 9
trap 'rm -rf "$T"' EXIT
cp "$1" "$T/h" && cp "$2" "$T/pack.zip" && cp -a "$3" "$T/was" || exit 9
SPEC=$4; DEST=$5; shift 5
tree() { echo "@tree"; ( cd "$T/fs" && find . -type f -exec sha256sum {} + && find . -type f -printf 'at %T@ %p\n' &&
         find . ! -type f -printf 'is %y %p\n' ); }
place() { "$T/h" place "$T/pack.zip" "$T/fs" "$SPEC" "" "$1" > "$T/out" 2> /dev/null; echo "@place $?"; cat "$T/out"; }
for how in "$@"; do
  rm -rf "$T/fs"; cp -a "$T/was" "$T/fs"
  echo "@case $how"; tree
  place "$how"; tree; echo "@version"; "$T/h" version "$T/fs" "$DEST"
  place "";     tree; echo "@version"; "$T/h" version "$T/fs" "$DEST"
done
"""


def fault_runs(harness, work, zp, fs, hows):
    """FAULT_SH over `hows`: {how: {"before": tree, "rc", "said", "version", "tree": after the fault,
    "again": the second placement's answer, "version2", "tree2"}}; a tree is {path: ("file", sha256, time) or
    (kind,)}. And the script's output, for a case that is not there."""
    import json
    at = os.path.join(work, "faults.sh")
    io.open(at, "wb").write(FAULT_SH.replace("\r\n", "\n").encode("utf-8"))
    r = sh(["bash", wsl(at), wsl(harness), wsl(zp), wsl(fs), SPEC, DEST] + list(hows), timeout=900)
    cases, parts = {}, []
    for ln in (r.stdout or "").splitlines():
        if ln.startswith("@case "):
            parts = cases[ln[6:]] = []
        elif ln.startswith("@"):
            parts.append((ln[1:], []))
        elif parts:
            parts[-1][1].append(ln)

    def tree(lines):
        out, when = {}, {}
        for ln in lines:
            if ln.startswith("at "):
                _at, tm, p = ln.split(" ", 2)
                when[p] = tm
            elif ln.startswith("is "):
                out[ln[7:]] = (ln[3],)
            else:
                out[ln[68:]] = ("file", ln[:64])
        return dict((k, v + (when.get("./" + k),) if v[0] == "file" else v) for k, v in out.items() if k)

    def said(lines):
        return json.loads(lines[0]) if lines and lines[0].startswith("{") else {}
    runs = {}
    for how, ps in cases.items():
        if [p[0].split(" ")[0] for p in ps] != ["tree", "place", "tree", "version", "place", "tree", "version"]:
            continue
        runs[how] = {"before": tree(ps[0][1]), "rc": int(ps[1][0].split(" ")[1]), "said": said(ps[1][1]),
                     "tree": tree(ps[2][1]), "version": said(ps[3][1]).get("version"), "again": said(ps[4][1]),
                     "tree2": tree(ps[5][1]), "version2": said(ps[6][1]).get("version")}
    return runs, (r.stdout + r.stderr)[-400:]


def stage_pack_faults(chk, harness, work, z):
    """zp_pack_place when the file system fails half-way (tools/archive_harness.c, "THE FAULTS").

    The pack lane deletes, so what a half-done placement leaves has to be something an update finishes:
    the version is read from <pack>/manifest.json, and an update is offered only while that is not the new
    one. Every case here asks the same three things - what it answered, which version is read, and whether
    the same pack placed once more makes the exact tree."""
    print("== 5g. a placement the file system cuts short ==")
    files, dirs = zip_tree(z["pack"], TOP)
    old_v, new_v = "1.004.000", "1.005.000"
    pre = DEST_REL + "/"

    def outside(tree):
        return dict((k, v) for k, v in tree.items() if not (k + "/").startswith(pre))

    def exact(tree):
        """Empty when the pack's folder holds exactly the pack's tree, else what is not right about it."""
        f = dict((k[len(pre):], v[1]) for k, v in tree.items() if k.startswith(pre) and v[0] == "file")
        d = set(k[len(pre):] for k, v in tree.items() if k.startswith(pre) and v[0] == "d")
        odd = [k for k, v in tree.items() if k.startswith(pre) and v[0] not in ("file", "d")]
        if f == files and d == dirs and not odd:
            return ""
        return "files %s, folders %s, other %s" % (sorted(k for k in set(f) | set(files) if f.get(k) != files.get(k))[:5],
                                                   sorted(d ^ dirs)[:5], odd[:3])

    past = (("a rename onto an existing file is refused", "ren-exist"),
            ("a rename onto an existing file answers 0 and replaces nothing", "ren-lie"),
            ("a file moves only at the third try, its old copy gone", "ren-fail=/main.lua:2"))
    told = (("one file that will not move", "ren-fail=/main.lua", "commit", old_v),
            ("the manifest that will not move", "ren-fail=/manifest.json", "commit", ""),
            ("an old file that will not go", "unlink-fail=/stale.lua", "prune", old_v),
            ("a folder of the pack that cannot be made", "mkdir-fail=/%s/assets/empty" % TOP, "commit", old_v))
    # main.lua, the font and the manifest are in the old pack: two renames each when none replaces
    want = len(files) + 3
    kills = ["ren-exist,kill=%d" % n for n in range(1, want + 4)]
    fs, _ = console_fs(work, "fault", link=False)
    runs, out = fault_runs(harness, work, z["pack"], fs,
                           [x[1] for x in past + told] +
                           ["rmdir-fail=/.pms-pack-new", "enospc=60000", "mkdir-fail=/.pms-pack-new/assets/empty"] + kills)
    fs, _ = console_fs(work, "fault-first", old_pack=False)
    first, out1 = fault_runs(harness, work, z["pack"], fs, ["ren-fail=/main.lua"])
    fs, _ = console_fs(work, "fault-read", link=False)
    unread, out2 = fault_runs(harness, work, z["manifest-first"], fs, ["unread=/main.lua", "unread=/manifest.json"])
    none = {"before": {}, "rc": None, "said": {}, "tree": {}, "version": None, "again": {}, "tree2": {}, "version2": None}

    def again(r, what):
        chk.ok(r["again"].get("rc") == 0 and r["version2"] == new_v and not exact(r["tree2"]),
               "fault: ...and the same pack again makes its exact tree (%s)" % what,
               (r["again"], r["version2"], exact(r["tree2"])))

    # 1. WHAT THE PLACEMENT GETS PAST BY ITSELF.
    for what, how in past:
        r = runs.get(how, none)
        chk.ok(r["said"].get("rc") == 0 and r["said"].get("faults", 0) >= 1 and r["version"] == new_v,
               "fault: %s - placed" % what, (r["version"], r["said"] or out))
        chk.ok(not exact(r["tree"]) and outside(r["tree"]) == outside(r["before"]),
               "fault: ...its exact tree, and nothing outside it (%s)" % what,
               (exact(r["tree"]), snap_diff(outside(r["before"]), outside(r["tree"]))))

    # 2. WHAT IT DOES NOT: the answer says so, and the version read is still not the new one.
    for what, how, code, left in told:
        r = runs.get(how, none)
        p = r["said"].get("pack") or {}
        chk.ok(p.get("code") == code and p.get("ok") == 0 and "Update again" in p.get("why", "") and
               r["said"].get("faults", 0) >= 1, "fault: %s is said (%s)" % (what, code), r["said"] or out)
        chk.ok(r["version"] == left and outside(r["tree"]) == outside(r["before"]),
               "fault: ...%s is read, nothing outside the pack was touched (%s)"
               % ("the old version" if left else "no version", what),
               (r["version"], snap_diff(outside(r["before"]), outside(r["tree"]))))
        again(r, what)
    r = first.get("ren-fail=/main.lua", none)
    chk.ok((r["said"].get("pack") or {}).get("code") == "commit" and r["version"] == "",
           "fault: a first install with one file that will not move reads as no version", (r["version"], r["said"] or out1))
    again(r, "a first install")

    # 3. ONCE THE VERSION HAS MOVED THE PACK IS WHOLE: an emptied staging folder that will not go is not a
    # failure - an answer that says "update again" while the new version is read would never be acted on.
    r = runs.get("rmdir-fail=/.pms-pack-new", none)
    chk.ok(r["said"].get("rc") == 0 and r["said"].get("faults", 0) >= 1 and r["version"] == new_v,
           "fault: an emptied staging folder that stays does not fail a whole pack", (r["version"], r["said"] or out))
    again(r, "a staging folder that stayed")
    # ...nor is an archive that cannot be read any more: not once the manifest has moved, whatever its
    # directory still holds after that entry. The same before that (the control) is a pack partly replaced.
    r = unread.get("unread=/main.lua", none)
    chk.ok((r["said"].get("pack") or {}).get("code") == "commit" and r["said"].get("faults", 0) >= 1 and
           r["version"] == old_v, "fault: an archive that stops being readable part-way is said (commit), the old "
           "version is read", (r["version"], r["said"] or out2))
    again(r, "an archive that stopped being readable")
    r = unread.get("unread=/manifest.json", none)
    chk.ok(r["said"].get("rc") == 0 and r["version"] == new_v and not exact(r["tree"]),
           "fault: an archive that stops being readable once the manifest has moved does not fail a whole pack",
           (r["version"], r["said"] or out2, exact(r["tree"])))

    # 4. NO ROOM, for a file or for an empty folder: the old pack and everything else exactly as they were.
    for what, how in (("a full disk while unpacking", "enospc=60000"),
                      ("a folder that cannot be made while unpacking", "mkdir-fail=/.pms-pack-new/assets/empty")):
        r = runs.get(how, none)
        chk.ok((r["said"].get("pack") or {}).get("code") == "write" and r["said"].get("faults", 0) >= 1,
               "fault: %s is said (write)" % what, r["said"] or out)
        chk.ok(r["before"] and r["tree"] == r["before"], "fault: ...and the old pack is exactly as it was (%s)" % what,
               snap_diff(r["before"], r["tree"]))

    # 5. ENDED BEFORE ANY OF ITS RENAMES, on a console where a rename never replaces - so also between an
    # old file's removal and the new one's arrival. The last two renames are manifest.json's own.
    cut = [runs.get(k, none) for k in kills]
    rcs = [r["rc"] for r in cut]
    chk.ok(rcs == [77] * want + [0] * 3,
           "fault: the process ended before each of a placement's %d renames in turn (control)" % want, (rcs, out))
    cut = cut[:want]
    read = [r["version"] for r in cut]
    chk.ok(read == [old_v] * (want - 1) + [""],
           "fault: ...the old version is read each time, and none once only the manifest is left to move", read)
    wrong = [(i + 1, r["again"].get("rc"), r["version2"], exact(r["tree2"])) for i, r in enumerate(cut)
             if not (r["again"].get("rc") == 0 and r["version2"] == new_v and not exact(r["tree2"]) and
                     outside(r["tree2"]) == outside(r["before"]))]
    chk.ok(not wrong, "fault: ...and the same pack again makes the exact tree each time", wrong[:3])

    # 6. A LINK WHERE THE NEW PACK HAS A FOLDER, and the link will not go. Every file that belongs in that
    # folder would be moved through it, over the files of whoever the folder it points at belongs to.
    for what, at, to, up in (("a link where the pack has a folder", "assets", "data/other", "../../../other"),
                             ("the same one folder further down", "assets/sounds", "data/other/sounds",
                              "../../../../other/sounds")):
        fs, _ = console_fs(work, "fault-link-" + at.replace("/", "-"), link=False)
        was = os.path.join(fs, *(pre + at).split("/"))
        if os.path.isdir(was):
            shutil.rmtree(was)
        elif os.path.exists(was):
            os.remove(was)
        for rel in [f for f in files if f.startswith(at + "/")]:
            put(fs, to + rel[len(at):], b"not the pack's")
        if not make_link(fs, pre + at, up):
            break
        how = "unlink-fail=/%s/%s" % (TOP, at)
        got, out3 = fault_runs(harness, work, z["pack"], fs, [how])
        r = got.get(how, none)
        chk.ok((r["said"].get("pack") or {}).get("code") == "commit" and r["said"].get("faults", 0) >= 1 and
               r["version"] == old_v, "fault: %s, and will not go, is said (commit), the old version is read" % what,
               (r["version"], r["said"] or out3))
        chk.ok(r["tree"].get(pre + at) == ("l",) and sum(k.startswith(to + "/") for k in r["before"]) >= 2 and
               outside(r["tree"]) == outside(r["before"]),
               "fault: ...the folder it points at is untouched (%s)" % what,
               (r["tree"].get(pre + at), snap_diff(outside(r["before"]), outside(r["tree"]))))
        again(r, what)
        chk.ok(r["before"] and outside(r["tree2"]) == outside(r["before"]),
               "fault: ...and that touches nothing outside it either (%s)" % what,
               snap_diff(outside(r["before"]), outside(r["tree2"])))


def stage_run(chk, harness, work):
    """What this suite promises about itself. Each of these was once false while the last line said OK."""
    print("== 6. the run itself ==")
    a, b = work_folder(), work_folder()
    chk.ok(a != b and work not in (a, b) and os.path.isdir(a) and not os.listdir(a) and
           os.path.basename(work).startswith(WORK_PREFIX) and os.path.dirname(harness) == work and
           os.environ.get("PMS_CONFIG") == os.path.join(work, "config.json"),
           "run: every run has a folder of its own, its harness and its settings in it", (a, b, work))
    put(a, "some/file.txt", b"x")
    r = sh(["bash", "-lc", "cd '%s' && ln -s some link; echo x > some/ends. && ls some" % wsl(a)])
    gone = drop_folder(a) and drop_folder(b)
    chk.ok("ends." in r.stdout.split() and gone and not os.path.exists(a) and not os.path.exists(b),
           "run: ...and the folder goes at the end, with a link in it and a name Windows cannot remove",
           (a, b, r.stdout + r.stderr))
    chk.ok(not drop_folder(os.path.join(work, "_packs")) and os.path.isdir(os.path.join(work, "_packs")),
           "run: ...and only a folder a run made is ever removed that way", "")

    # THE PLANNER'S SCRATCH FILE: an app whose folder is not named after its title id has param.json read
    # out of the archive, through SHOP_DATA_DIR - one folder for every run until it was given the run's own.
    zp = zwrite(os.path.join(work, "by-name.zip"), [
        ("MyEmu/eboot.bin", b"\x7fELF", zipfile.ZIP_DEFLATED),
        ("MyEmu/sce_sys/param.json", b'{"titleId":"PPSA90004"}', zipfile.ZIP_DEFLATED)])
    shop = os.path.join(work, "_shop")
    shutil.rmtree(shop, ignore_errors=True)
    _rc, j, raw = hx(harness, "plan", wsl(zp))
    chk.ok(j and j["tid"] == "PPSA90004" and os.path.isdir(shop),
           "run: the planner's scratch file is in this run's folder", (raw[:200], os.path.isdir(shop)))

    # THE HISTORY, ASKED OF GIT: the same in a clone and in a worktree of it.
    if shutil.which("git"):
        repo, wt = os.path.join(work, "_repo"), os.path.join(work, "_repo_wt")
        os.makedirs(repo)
        g = ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
        for cmd in (["init", "-q"], ["commit", "-q", "--no-verify", "--allow-empty", "-m", "x"],
                    ["worktree", "add", "-q", "--detach", wt]):
            subprocess.run(g + cmd, capture_output=True)
        ref = subprocess.run(g + ["rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        got = (git_has(repo, ref), git_has(wt, ref), git_has(wt, "0" * 40), git_has(os.path.join(work, "_packs"), ref))
        chk.ok(len(ref) == 40 and os.path.isfile(os.path.join(wt, ".git")) and got == (True, True, False, False),
               "run: a worktree's history is asked as a clone's is", (ref, got))
    else:
        skipped("6's git case", "there is no git on this PC")

    # A STAGE THAT DID NOT RUN IS NAMED, AND A HARNESS THAT DOES NOT COMPILE IS A FAILURE, not a skip.
    was, keep, sys.stdout = list(SKIPPED), sys.stdout, io.StringIO()
    try:
        del SKIPPED[:]
        c1, c2 = Checks(), Checks()
        broken = build_old(os.path.join(work, "_broken"), {"tools/archive_harness.c": b"#error no\n"})
        stage_before_after(c1, harness, work, [], broken)
        s1 = list(SKIPPED)
        stage_before_after(c2, harness, work, [], (None, "no history", ""))
        line = last_line(0, "0 failure(s)", SKIPPED)
    finally:
        sys.stdout, SKIPPED[:] = keep, was
    chk.ok(c1.bad == 1 and not s1, "run: a 3.99.5 harness that does not compile is a failure", (broken, c1.bad, s1))
    chk.ok(c2.n == 0 and "NOT RUN: 5b" in line[:70] and line.startswith("test_archive: OK") and
           last_line(1, "", []).startswith("test_archive: FAILED (") and "NOT RUN" not in last_line(0, "", []),
           "run: a stage that did not run is named in what ready_check shows of the last line", line)


def stage_pack(src_root, harness, work, archives):
    chk = Checks()
    stage_frames(chk, src_root, work)
    print()
    z = pack_zips(work)
    stage_before_after(chk, harness, work, list(archives) + sorted(z.values()))
    print()
    stage_pack_rule(chk, harness)
    print()
    stage_pack_plan(chk, harness, z)
    print()
    stage_pack_place(chk, harness, work, z)
    print()
    import payloads as P
    stage_pack_agree(chk, harness, work, z, P)
    print()
    stage_pack_faults(chk, harness, work, z)
    print()
    stage_run(chk, harness, work)
    print("   %d check(s), %d failure(s)" % (chk.n, chk.bad))
    return chk.bad


def main():
    work = work_folder()
    os.environ["PMS_CONFIG"] = os.path.join(work, "config.json")
    try:
        rc, line = run(sys.argv[1:], work)
    finally:
        gone = drop_folder(work)
    if not gone:
        rc, line = 1, "test_archive: FAILED, its folder %s could not be removed. %s" % (work, line)
    if line:
        print(line)
    return rc


def run(args, work):
    """The stages `args` ask for, in this run's own folder: (exit code, the last line - "" when said already)."""
    pack_only = "--pack" in args
    src_root = ROOT
    if "--src" in args:
        src_root = os.path.abspath(args[args.index("--src") + 1])
    rest = [a for i, a in enumerate(args)
            if not a.startswith("--") and not (i > 0 and args[i - 1] == "--src")]
    harness = os.path.join(work, "archive_harness")
    build(harness, src_root)
    if "--perturb-agree" in args:
        return perturb_agree(harness, work), ""
    if "--agree" in args:
        import payloads as P
        chk = Checks()
        stage_pack_agree(chk, harness, work, pack_zips(work), P)
        return (1 if chk.bad else 0,
                last_line(chk.bad, "%d checks, the PC's half of the pack lane only" % chk.n, SKIPPED))

    bad, ran = (0, 0) if pack_only else stage_inflate(harness, work)

    src = rest[0] if rest else os.path.join(
        os.environ.get("PMS_SCRATCH") or tempfile.gettempdir(), "arch")
    archives = []
    if os.path.isdir(src):
        archives = sorted(os.path.join(src, f) for f in os.listdir(src)
                          if f.lower().endswith(".zip"))
    # NOTHING TO HAND MEANS BUILD SOME, rather than skip two stages and still print OK. A real
    # release archive is better and is used whenever one is given, but its absence used to leave
    # the container reader and both planners entirely unexercised by the suite that reports on them.
    made = []
    if not archives:
        made = made_archives(work)
        archives = made
        print("== no release archive to hand, so %d were built for stages 2 and 3 ==" % len(made))
        print("   Shapes a reader can get wrong on its own: stored members, nothing but file")
        print("   records, an empty member, sizes on the 32 KB window, a deep path, random bytes.")
        print("   A REAL archive passed on the command line is still read in preference to these.")
    print()
    if not pack_only:
        bad += stage_zip(harness, work, archives)
        print()
        bad += stage_plan(harness, archives)
        print()
        bad += stage_install(harness, work, archives)
        print()
    bad += stage_pack(src_root, harness, work, archives)

    print()
    return 1 if bad else 0, last_line(bad, "%d stream(s), %d archive(s)%s, %d failure(s)%s" % (
        ran, len(archives), " built here" if made else "", bad,
        ", the pack stage only" if pack_only else ""), SKIPPED)


if __name__ == "__main__":
    sys.exit(main())
