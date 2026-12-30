"""One command that answers "is everything actually working?" - PC first, then the console.

Written after a session where the same facts were re-established five times by hand. Everything it
checks was a real bug at some point; each check names the thing it is guarding against.

    python tools/ready_check.py                 # wait for the console, then check everything
    python tools/ready_check.py --offline       # only what can be checked with no PS5
    python tools/ready_check.py --wait 600      # how long to wait for the console (default 180s)
    python tools/ready_check.py --route         # ALSO run the transfer test (copies a real
                                                # package to the drive you pick; off by default)
    python tools/ready_check.py --test-delete   # ALSO prove our file API writes and deletes for
                                                # real, in the shop's own folder - never in a
                                                # ShadowMount watch folder

It never installs a PKG and never deletes one of your games: the delete lane is exercised with
a title id no console can carry (PMSX99999) and must answer "nothing to delete". Nothing it
writes goes into a ShadowMount watch folder (/data/homebrew, /mnt/*/homebrew) under a final name.

The console address comes from --ip, else from the config the exe actually uses (Desktop, then
companion/dist, then companion/config.json - see tools/verify_console.py). It never defaults to
a guessed address, and the console is never handed 127.0.0.1 as a source.

THE TESTS NEVER REACH THE REAL FOLDERS OR A CONSOLE BY THEMSELVES. tools/test_real_roots.py runs
first, and when it is red nothing else runs: it is the proof that no test can change
<drive>:\\Mutant Shop, Mutant Games, Mutant Payloads & HomeBrews or the Desktop. Every test is started
with PMS_TEST_MODE=1 and none of the test settings of whoever started this (PMS_CONFIG and the rest),
so each one gets its own temporary config. A test whose first line is "# LIVE" talks to real consoles
and is never started from here, in either mode.
"""
# PERTURBED: i18n_report's --allow-pending stops subtracting the pending keys -> gates: i18n --check --allow-pending passes with the missing key pending
# PERTURBED: i18n_report reads the pending file without --allow-pending -> gates: i18n --check alone still fails with the key pending
# PERTURBED: i18n_report accepts a pending key the English dictionary does not have -> gates: i18n a pending key English does not define fails
# PERTURBED: release.py's pending check removed -> gates: release.py refuses while i18n_pending.txt exists (before running anything)
# PERTURBED: release.py's pending check moved after check_tree -> gates: release.py refuses while i18n_pending.txt exists (before running anything)
# PERTURBED: release.py --dry-run tags anyway -> gates: release.py --dry-run packs the zip and tags, pushes and uploads nothing
# PERTURBED: push_consoles --expect-version optional -> gates: push_consoles refuses to run without --expect-version
# PERTURBED: push_consoles' artifact check removed -> gates: push_consoles refuses an artifact built as another version
# PERTURBED: push_consoles ignores the server's own version string -> gates: push_consoles refuses an artifact whose server says another version
# PERTURBED: push_consoles skips the source check -> gates: push_consoles refuses when the source says another version
# PERTURBED: test_route_marks_c.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_route_marks_c.py)
# PERTURBED: unregistered_tests ignores the first-line # LIVE mark -> gates: the rule names a test nobody runs, and only that (control) (and the real folder check names test_fleet_two_consoles.py)
# PERTURBED: _TEST_FILE_RE matches test_*.py only -> gates: the rule names a test nobody runs, and only that (control) (check_zz_new.py not named)
# PERTURBED: unregistered_tests answers [] -> gates: the rule names a test nobody runs, and only that (control)
# PERTURBED: NOT_OFFLINE excuses test_payloads.py, which runs here -> gates: NOT_OFFLINE names only real tests that are not run here and not # LIVE, each with a reason
# PERTURBED: NOT_OFFLINE names a file that does not exist -> gates: NOT_OFFLINE names only real tests that are not run here and not # LIVE, each with a reason
# PERTURBED: a NOT_OFFLINE entry with an empty reason -> gates: NOT_OFFLINE names only real tests that are not run here and not # LIVE, each with a reason
# PERTURBED: test_thumb.py taken out of NOT_OFFLINE -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_thumb.py)
# PERTURBED: NOT_OFFLINE excuses test_job_claim.py, whose first line is # LIVE -> gates: NOT_OFFLINE names only real tests that are not run here and not # LIVE, each with a reason (names test_job_claim.py); with the # LIVE condition also removed the same check is green, so the condition is the cause
# PERTURBED: test_payload_projects.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_payload_projects.py)
# PERTURBED: i18n_report accepts a key listed twice in the pending file (`elif False:`) -> gates: i18n a key listed twice in the pending file fails
# PERTURBED: i18n_report lets a key be written twice (repeated = []) -> gates: i18n a key written twice in a language file fails, ... in the English dictionary fails
# PERTURBED: release.py's --dry-run help says "Touches nothing." again -> gates: release.py --dry-run says what it writes (release/, the zip) and that nothing is tagged, pushed or uploaded - in its help and its own output
# PERTURBED: release.py's dry run ends "nothing was changed." again -> gates: release.py --dry-run says what it writes (release/, the zip) and that nothing is tagged, pushed or uploaded - in its help and its own output
# PERTURBED: test_pc_folders.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_pc_folders.py)
# PERTURBED: test_pkg_ps5.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_pkg_ps5.py)
# PERTURBED: test_filetypes.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_filetypes.py)
# PERTURBED: test_library_scan.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_library_scan.py)
# PERTURBED: test_ps5_pkg_verdict.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_ps5_pkg_verdict.py)
# PERTURBED: test_send_analyze.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_send_analyze.py)
# PERTURBED: test_payload_tools.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_payload_tools.py)
# PERTURBED: test_ftype_c.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_ftype_c.py)
# PERTURBED: test_pc_folders_server.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_pc_folders_server.py)
# PERTURBED: test_migration_e2e.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_migration_e2e.py)
# PERTURBED: test_settings_drives.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_settings_drives.py)
# PERTURBED: test_smp_config.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_smp_config.py)
# PERTURBED: test_one_copy.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_one_copy.py)
# PERTURBED: test_mount_lane.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_mount_lane.py)
# PERTURBED: is_backup_item takes kind "backup" on its own as proof again -> guard: is_backup_item(): a DLC under a ffpfsc game is not a backup (the x.iso row); REWRITTEN 4.0.0
# PERTURBED: test_job_claim.py without its PMS_LIVE refusal -> gates: every # LIVE test refuses to start without PMS_LIVE=1 (names test_job_claim.py)
# PERTURBED: test_fleet_two_consoles.py's refusal moved after its first urlopen -> the same check (names test_fleet_two_consoles.py)
# PERTURBED: the refusal without its sys.exit -> the same check
# PERTURBED: test_mount_lists.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_mount_lists.py)
# PERTURBED: test_archive.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_archive.py)
# PERTURBED: test_archive.py back in NOT_OFFLINE while it runs here -> gates: NOT_OFFLINE names only real tests that are not run here and not # LIVE, each with a reason (names test_archive.py)
# PERTURBED: test_release_assets_c.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_release_assets_c.py)
# PERTURBED: test_pldmgr_c.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_pldmgr_c.py)
# PERTURBED: test_boot_keep_c.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_boot_keep_c.py)
# PERTURBED: test_fs_write_c.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_fs_write_c.py)
# PERTURBED: test_ps4_send_guards.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_ps4_send_guards.py)
# PERTURBED: memmem put back in pl_file_has in a temp copy of server.c -> link: the PS5 payload links (its build's own compile + link line, into WSL /tmp) ("undefined: memmem (server.c:22013)")
# PERTURBED: a memmem call added to main in a temp copy of server_ps4.c -> link: the PS4 payload links (its build's own compile + link line, into WSL /tmp) ("undefined: memmem (server_ps4.c:16568)")
# PERTURBED: -lSceHttp dropped from the link line of a temp copy of ps5-app/onconsole/build-wsl.sh -> link: the PS5 payload links (... "undefined: sceHttpInit (server.c:6600), ...") - the gate runs the script's own line
# PERTURBED: -lSceHttp dropped from the link line of a temp copy of ps4-app/onconsole/build-wsl.sh -> link: the PS4 payload links (... "undefined: sceHttpCreateTemplate (github_lane.h:691), ...")
# PERTURBED: the PS5 build's bundle step before its syntax pass removed (3.99.5's order) in a temp copy of build-wsl.sh -> link: the PS5 build makes its bundles before its syntax pass, so a fresh checkout builds ("'web_bundle.h' file not found"; the PS5 link: "not linked - its first part stopped")
# PERTURBED: that bundle step makes web_bundle.h only (cheat_bundle.h's half `if false`) -> the same check ("'cheat_bundle.h' file not found")
# PERTURBED: $EXTRA_LIBS put on the link line of a temp copy of each build-wsl.sh, set beside it on the PS4 and not at all on the PS5 -> link: that payload links ("the PS4 link uses $EXTRA_LIBS, which this gate does not read from the build") - it read as nothing before
# PERTURBED: control - the four inputs as unchanged copies -> the three link checks stay green
# PERTURBED: test_version_major.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_version_major.py)
# PERTURBED: test_marker_matrix.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_marker_matrix.py)
# PERTURBED: test_phb_sections.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_phb_sections.py)
# PERTURBED: test_release_notes.py dropped from OFFLINE_TOOLS -> gates: every test in tools/ runs here, is # LIVE, or says why not (names test_release_notes.py)
# PERTURBED: `asset` and `file_as` swapped in the declaration of a copy of the PS4's payload_versions.h -> gates: PAYLOAD_BINS has one shape
# PERTURBED: the same two swapped in server_ps4.c's own words for the table (a copy) -> gates: PAYLOAD_BINS has one shape
# PERTURBED: server_ps4.c reads a field the table has not (.file_as -> .land_as, a copy) -> gates: PAYLOAD_BINS has one shape
# PERTURBED: one of test_ps4_send_guards.py's stand-in tables with another field order (a copy) -> gates: PAYLOAD_BINS has one shape
# PERTURBED: PAYLOAD_BINS_COUNT gone from the header (every reader in server_ps4.c compiled out) -> gates: PAYLOAD_BINS has one shape
# PERTURBED: ps4debug-NG's row gone from the header, its file_as changed there, or a second .bin payload in the catalogue and not in the header -> gates: PAYLOAD_BINS holds the catalogue's PS4 .bin payloads
# PERTURBED: the table in the PS5's header as well -> gates: PAYLOAD_BINS holds the catalogue's PS4 .bin payloads
# PERTURBED: the two rules answer "agree" for anything -> gates: the PAYLOAD_BINS rules refuse a header with swapped fields and one without its row (control)
import argparse
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
# One resolver for "which console, and what address is this PC on from there" - the same one
# verify_console.py uses, so the two tools can never measure different machines again.
from verify_console import _route_ip, config_candidates, console_ip_from_config  # noqa: E402

G, Y, R, B, X = "\033[92m", "\033[93m", "\033[91m", "\033[94m", "\033[0m"

# A title id no console can carry: the prefix is not one Sony issues. The old probe used
# CUSA00099 - a plausible retail id - and the delete lane REALLY removes containers, so a
# matching backup would have been deleted by a readiness check. The assertion is that the
# console answers "nothing to delete".
IMPOSSIBLE_TID = "PMSX99999"
# Outside every ShadowMount watch folder and every drive root: the shop's own data folder.
PROBE_DIR = "/data/pkg-mutant-shop/probe"

FAILED, CHECKS, NOTES = [], [0], []


def rec(group, label, ok, detail=""):
    CHECKS[0] += 1
    if not ok:
        FAILED.append("%s: %s  %s" % (group, label, detail))
    print("  [%s%s%s] %-52s %s" % (G if ok else R, "PASS" if ok else "FAIL", X, label, detail))
    return ok


def head(t):
    print("\n%s== %s ==%s" % (B, t, X))


def get(url, timeout=20, body=None):
    """Returns (ok, parsed_or_text, err). A 4xx still carries the server's JSON - read it, the way
    the browser does. urlopen raises on non-2xx; fetch() in the UI does not."""
    try:
        if body is None:
            r = urllib.request.urlopen(url, timeout=timeout)
        else:
            r = urllib.request.urlopen(urllib.request.Request(
                url, data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json"}), timeout=timeout)
        raw = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        try:
            raw = e.read().decode("utf-8", "replace")
        except Exception:
            return False, None, "HTTP %s" % e.code
        try:
            return True, json.loads(raw), "HTTP %s" % e.code
        except ValueError:
            return False, raw, "HTTP %s" % e.code
    except Exception as e:
        return False, None, e.__class__.__name__
    try:
        return True, json.loads(raw), ""
    except ValueError:
        return True, raw, ""


def port_open(ip, port, t=2.0):
    s = socket.socket()
    s.settimeout(t)
    try:
        return s.connect_ex((ip, port)) == 0
    finally:
        s.close()


# ------------------------------------------------------------------------------------------------
# HOW EVERY TEST IS STARTED
# ------------------------------------------------------------------------------------------------
# Settings a test must never inherit from whoever started this. Each test that imports the companion
# gets a fresh temporary config of its own (companion/pcfolders.py makes one in test mode when
# PMS_CONFIG is unset); passing ours on would hand every test the same one - including this
# process's own, which importing the companion below creates - and a fake system drive or a
# migration switch meant for one test would reach all of them.
_SCRUB_ENV = ("PMS_CONFIG", "PMS_SYSTEM_DRIVE", "PMS_ALLOW_MIGRATION", "PMS_RENAME_START_S", "PMS_PAYLOAD_SRC", "PMS_RR_PERTURB")
# ...and EVERY other PMS_* setting too: the tests' source overrides (PMS_SERVER_C, PMS_PLDMGR_SERVER_C,
# PMS_KEEP_SHARED, ...) point a test at a perturbed copy, and PMS_PLDMGR_ONLY runs a part of
# test_pldmgr_c - left over in a shell from a perturbation run, either made a gate pass on something it
# never checked (4.0.0). Only these pass through: a GitHub token is the user's own, and
# PMS_TEST_MODE is set below anyway.
_PASS_ENV = ("PMS_GITHUB_TOKEN",)


def _child_env():
    """The environment of every test: this one, minus _SCRUB_ENV, plus PMS_TEST_MODE=1."""
    env = dict(os.environ)
    for k in _SCRUB_ENV:
        env.pop(k, None)
    for k in [k for k in env if k.upper().startswith("PMS_") and k.upper() not in _PASS_ENV]:
        env.pop(k, None)
    env["PMS_TEST_MODE"] = "1"
    return env


# A test that talks to real consoles says so on its FIRST line, and only there.
_LIVE_RE = re.compile(r"^\ufeff?# LIVE\b")


def _is_live(path):
    try:
        with io.open(path, encoding="utf-8", errors="replace") as f:
            return bool(_LIVE_RE.match(f.readline()))
    except OSError:
        return False


def run_tool(tool, args=()):
    """Run tools/<tool> as a test: (passed, last line). A # LIVE test is refused, never started."""
    path = os.path.join(HERE, tool)
    if _is_live(path):
        return False, "refused: a # LIVE test talks to real consoles and is never run here"
    p = subprocess.run([sys.executable, path] + list(args), capture_output=True, text=True,
                       env=_child_env())
    out = (p.stdout or p.stderr or "").strip()
    return p.returncode == 0, (out.splitlines()[-1][:70] if out else "")


# EVERY LOCAL TEST, IN THE ORDER THEY RUN. The first is the proof that no test can reach the real
# folders (tools/test_real_roots.py) and nothing after it runs while it is red. Each is started by
# run_tool(): PMS_TEST_MODE=1, a temporary config of its own, never a # LIVE test.
OFFLINE_TOOLS = (
    ("test_real_roots.py", []),
    ("check_web.py", []), ("message_report.py", ["--check"]),
    # A control byte in source hides itself: a terminal prints 0x08 by
    # moving the cursor back, so a broken regex renders as if it were
    # right and the check it belongs to passes whatever the code does.
    ("check_control_chars.py", []),
    # The public page and the release notes are part of what ships. The README's
    # badges went three releases and three firmwares stale before a person
    # noticed, and check_docs also runs stamp_version - a reworded stamp point
    # still has every value correct while ABORTING both console builds.
    ("check_docs.py", []),
    # A header child with no `order` does not stay where it was on a phone - it
    # jumps to the FRONT, and nothing else in the suite looks at the layout.
    ("check_mobile.py", []),
    # A console must never stop answering because a PC is switched off. One
    # unbounded connect() on the single accept loop took the whole PS5 shop down
    # whenever the owner's laptop was off - the page would not even load - and
    # nothing in this suite could see it, because every gate here talks to a
    # console that is working.
    ("check_console_net.py", []),
    # EVERY LOCAL SUITE, because "python tools/ready_check.py - that is every
    # gate" is what CONTRIBUTING.md promises and nine of them were not in this
    # list. They cost about seventeen seconds between them and each pins
    # something that has gone wrong here before. Left out on purpose: every test that
    # talks to real consoles - each carries "# LIVE" on its first line
    # (test_fleet_two_consoles.py needs both consoles awake; test_job_claim.py races the
    # PS4's install slot and clears its queue). run_tool() refuses a # LIVE test anyway.
    # Every test_*.py / check_*.py in tools/ is either here, marked # LIVE, or named in
    # NOT_OFFLINE with its reason - registration_checks() fails on any other.
    ("lint_python.py", []),
    ("test_panel_rules.py", []),
    ("test_etag.py", []),
    ("test_viewer_platform.py", []),
    ("test_reconcile_consoles.py", []),
    ("test_pkg_serving.py", []),
    # 4.0.0. A PS5 package is read from its own header the way a PS4 one is - title id, content
    # id, title, version, kind, platform, install size - and its name is only a fallback: a PS5
    # package used to be read as a PS4 one. Synthetic packages only, and every PS4 package still
    # gives 3.99.5's answer byte for byte.
    ("test_pkg_ps5.py", []),
    # 4.0.0. One classifier for every file the consoles take, by its bytes before its name. Every
    # case of tools/fixtures/filetype_cases.json goes through the PC's classifier and through the
    # page's, run in node.
    ("test_filetypes.py", []),
    # 4.0.0. One folder, <drive>\Mutant Shop, on every fixed or removable drive that holds it: the
    # roots, drive discovery (never a network drive or cloud storage), the move from the two older
    # folders (same-drive renames only, journaled, nothing done twice) and every game's key. Fake
    # drives and temporary folders only.
    ("test_pc_folders.py", []),
    # 4.0.0. The library lists one card per game whatever its file name, with the platform its header
    # gives (an installed PS5 package is the installed game's card), names files "title + id" behind
    # its guards (a file being served or installed, a fresh start, a real folder), and keeps the old
    # key working. Synthetic packages and temporary folders only.
    ("test_library_scan.py", []),
    # 4.0.0. A PS5 package install ends at 100 when the console says it is installed - never stuck at
    # 99 - and every other install runs 3.99.5's loop exactly. A fake console and a fake clock.
    ("test_ps5_pkg_verdict.py", []),
    # 4.0.0. Send from this device reads a file the way the PC does (the same verdict for every case
    # of tools/fixtures/filetype_cases.json, with the page's own reads of a package).
    ("test_send_analyze.py", []),
    # 4.0.0. The three payload tools read one payloads folder (the merged one or the older one), say
    # which, and never pass on a folder that is not there.
    ("test_payload_tools.py", []),
    # 4.0.0. The consoles read a file the way the PC does: shared/pms_ftype.h (packages, images, ELF,
    # cheat JSON) gives the companion's answer on every case of tools/fixtures/filetype_cases.json
    # tagged "c", no stack frame over 4 KiB, and both console toolchains compile it. Needs WSL gcc;
    # its --perturb run (about 8 min) stays out of here.
    ("test_ftype_c.py", []),
    # 4.0.0. ONE MOUNT LIST: every home of the list of images the mounters take (the companion's
    # MOUNT_EXTS and library fingerprint, the PS5's BACKUP_EXTS, the page's MOUNT_FMTS, SEND_BACKUP and
    # FT lists, shared/pms_ftype.h) is companion/filetypes.py MOUNT_EXTS - .ffpfsc, .ffpfs, .ffpkg,
    # .exfat - read from each file's own text; .iso, .img, .fpkg and .ffpfsx are in none of them and
    # never a mount image; MAGIC_PROVEN is one set in its three homes. Needs node.
    ("test_mount_lists.py", []),
    # 4.0.0. The companion's side of the one folder: the roots it scans (kept by the watch thread,
    # never worked out inside a request), a game on two drives is one card with its copies, every
    # copy from another PC lands in the main games folder, old links keep their file, and the
    # Settings routes (storage, drives, make a folder, finish moving, open folder). Temporary
    # folders and fake drives only; its --perturb run (about 4 min) stays out of here.
    ("test_pc_folders_server.py", []),
    # 4.0.0. The move from the two older folders, end to end: real companions started on a FAKE
    # system drive inside a temporary folder (PMS_ALLOW_MIGRATION is honoured only there) - the
    # config and the hash cache follow the files, a file held open waits, a restart changes
    # nothing, and every install key is 3.99.5's. (Old links - aliases.json - are pinned by
    # test_pc_folders_server.py above, not here.)
    ("test_migration_e2e.py", []),
    # 4.0.0. Settings > Your games on the page: the main folder, the move's one line, the drives line
    # and its chooser, and the install buttons a package that cannot be installed never shows. Node
    # over the page's own functions; the headless no-scroll audit (--audit, needs Chrome) stays out.
    ("test_settings_drives.py", []),
    # 4.0.0. ShadowMountPlus's config.ini: the line that makes it register a mounted game is added
    # once, byte for byte around it (CRLF, BOM, comments), a v2 file never gets a v1 key, a user's
    # install_all = 0 is left alone and said, and a failing write leaves the original bytes.
    # Synthetic bytes and a fake console only.
    ("test_smp_config.py", []),
    # 4.0.0. The PC's mount lane refuses a file that is not a disc image before it asks the console
    # anything, a console USB row the console cannot install stays that way, and every refusal a
    # console relays (an image, an ELF, a cheat) reads as its own sentence. Fake consoles only.
    ("test_mount_lane.py", []),
    # 4.0.0. One copy per app, also when it has to move (the catalogue's app_root): stopped at any file
    # of the copy, by a full drive, a broken link, Cancel, the app being opened or a console switched
    # off, there is one whole copy that runs. The real lanes against a console made of a folder, the
    # console's own functions under WSL's cc, the page's under node.
    ("test_one_copy.py", []),
    ("test_psn_blocker.py", []),
    # Every language carries every key the app uses. (While a version is being written, the keys still to be
    # translated are listed in tools/fixtures/i18n_pending.txt and this runs with --allow-pending; the
    # translation deletes both.)
    ("i18n_report.py", ["--check"]), ("test_storage_tiles.py", []),
    # The words of the 25 languages: misspelt words, words of the neighbouring variant, and messages
    # that tell the reader to press a button nothing is called.
    ("test_lang_words.py", []),
    ("test_mods_tabs.py", []),
    ("test_console_tracker.py", []),
    # 4.0.4 fix. The consoles of a house, the same on every PC of it: a PC adds a console another PC names only when that
    # console answers as itself, never one the person had it forget, and the PC that met them later takes the names and
    # order of the one that met them first. Stand-ins only, no network. Its --perturb run (20, about a minute) stays out.
    ("test_peer_consoles.py", []),
    # 4.0.4, Wi-Fi. One PC, one entry, wherever it moves: an announcement names its machine, both consoles keep one
    # entry per machine and retire the old address at once, the PS5 takes no dead or moved row from a peer's list, and a
    # PC finds a moved peer through the consoles' lists. The PC tables are the real C, lifted and built in WSL; the
    # Python runs on stand-ins. Its --perturb run (41, several minutes) stays out.
    ("test_moved_pc.py", []),
    # 4.0.4. The house's queue: every PC's /api/queue carries the other PCs' own rows (their ?own=1), from a cache no
    # request waits for - asked at most every 2 s while somebody looks (/api/queue, and the /api/health every page
    # asks), kept 15 s after a PC stops answering - and their X, Retry, dismiss and Start queue are handed to that PC;
    # a row that follows another PC's job finds that PC by its device id, whichever of its addresses the row names;
    # the page's part of it (one more look, health's mark, the drawer, the X, Start's words) in node. The companion's
    # own Handler on 127.0.0.1 only. Its --perturb run (54 of server.py, about ten minutes) stays out; the page's ten
    # perturbations run with it every time.
    ("test_house_queue.py", []),
    # 4.0.4, Wi-Fi. This PC's own addresses, on a cable, on Wi-Fi and on both: a console is given the cable before
    # Wi-Fi (never the first address in text order, never a VPN's route) and keeps that address until a better road has
    # held; this PC's addresses come from Windows' adapter table (adapters that are up, addresses in use, read without
    # growing memory); every address in a federation, library, network or health reply is this PC's best road on the
    # network the asker reached, with the same keys; the PSN blocker's DNS takes each new address of this PC beside the
    # others and lets one go only when this PC no longer has it, never on a VPN's network, and its own thread answers on
    # loopback; the connection check names a console whose DNS still points at an address this PC no longer has; a look
    # for consoles takes the saved consoles' networks first and goes past a console that answered only for a saved one
    # unaccounted for, never into a virtual switch's or a tunnel's network. Stand-ins only, made-up addresses, no
    # network. Its --perturb run (68, several minutes) stays out.
    ("test_wifi_addr.py", []),
    # 4.0.4, Wi-Fi. Other PCs on Wi-Fi: a queued row for a file another PC holds follows that PC to its new
    # address by its device id (the console's pull, the copy through this PC, the delegate's request and polls - also
    # while the old address answers nothing - the install hand-off, a held row after a restart, and the new pull or copy
    # a dropped link asks for by itself), a failed fetch is held against this PC only when the URL named it, one missed
    # answer is not "offline", the peer sweep looks through the default route's network and the saved consoles' with
    # the console look's patience, and a request whose answer was lost is followed on that PC - at its new address when
    # it moved - rather than copied here as well (nothing is copied while it answers nothing). Stand-ins and made-up
    # addresses only, every loop on a clock of its own with its asks counted (a loop that does not end fails at once).
    # Its --perturb run (53, about two minutes) stays out.
    ("test_wifi_peers.py", []),
    # 4.0.4, Wi-Fi. The consoles on a radio link: the PS5 merges a PC's library only from a whole document, dials
    # the answering and quick PCs first, lets PCs that do not fit one budget take turns, and keeps a build that left one
    # out for seconds, not a minute; a PS5 pull that dropped is picked up in place from its .part, the job saying so
    # while it waits; a fetch's room check counts what its .part holds, on both consoles; the PS4 keeps the part of a
    # download that broke on the road, for the same address only, in a note on disk, and counts the parts a job removes
    # as room; the PS5 asks for its own address again on a clock. The real C of both servers, lifted and built in WSL,
    # against a stand-in HTTP server on 127.0.0.1 inside the program - port 8710 is never used. Its --perturb run (80,
    # about fifteen minutes) stays out.
    ("test_wifi_con.py", []),
    # 4.0.4, Wi-Fi. What a person is told when the road from a console back to this PC is closed: the firewall of
    # the network each console is told to reach (its profile, a rule for the port, a firewall that is off, another
    # firewall program), the fix for each verdict, a PS5's own word on its tries to reach this PC, a row that could not
    # reach this PC, the warning before an install fails, a console on another network, two looks before "cannot
    # reach", and the console's Devices card. The companion's functions on stand-ins, the page's in node, the PS5's PC
    # table and its replies built in WSL; no console, no network, every address made up. Its --perturb run (89, about
    # fifteen minutes) stays out.
    ("test_wifi_diag.py", []),
    # 4.0.4, Wi-Fi. When a console counts as there, and what one missed look may decide: a stalled look is
    # believed two seconds, not eight; the PS4 autostart hands over a payload only on evidence a stall cannot fake, and
    # never while another PC of the house is at work with that console; a queue row looks again before it holds; a
    # console back at a new address is looked for where other PCs and its own requests say it is; /api/health follows
    # the liveness record, never waits for a console readout it has an earlier answer of (polls that overlap ask once)
    # and connects inline to no other console; the header says when a console could not come back to this PC for a
    # file; a console nothing answers at is "unreachable". On stand-ins and made-up addresses, the page's functions in
    # node. Its --perturb run (108, about fifteen minutes) stays out.
    ("test_wifi_live.py", []),
    # 4.0.4, Wi-Fi. Transfers over a link that drops, the PC's half: a hand-over that never left the PC is handed
    # over again after a fresh look or held as not reachable (never "load it again"); a push the link broke off goes on
    # from the console's part (resume=1) or again whole, and says the connection dropped, never "rejected"; a backup pull
    # keeps its bar through missed looks, is asked for again from the PC's address of now, and is said as a closed road
    # only once an ask-again reached nothing either; a copy from another PC, a GitHub download (one that ignores Range
    # ends) and a mirrored job outlast a gap; the page's download watch gives a silent server five minutes; a row a
    # dropped link ended carries its sentence's key, which the page has - and so does a row waiting to pick the link up
    # again and a cancel the console did not hear, and a pull that lost touch ends with its own reason. The console,
    # the other PC and the internet are stand-ins in the process, on a clock a sleep moves. Needs node. Its --perturb
    # run (77, a few minutes) stays out.
    ("test_wifi_xfer.py", []),
    # 4.0.2. Finding a console: discover_ps5 against stand-ins on 127.0.0.x (Payload Manager known by
    # its own answers, FTP servers by the names they give, Sony's own discovery for a PS5's firmware),
    # Start it there (POST /api/console/start-shop) against a stand-in Payload Manager, the tracker's
    # two-PS5 house (a PS4 keeps 4.0.1's rule), and the page's line for a PS5 found without our shop
    # (node). Nothing leaves loopback and port 8710 is never contacted. Its --perturb run (59, about
    # 10 min) and its headless no-scroll audit (--audit, needs Chrome: one and two found lines on 240
    # screens) stay out.
    ("test_discovery.py", []),
    # Which console the mods panel names on the wire. One line, invisible on a
    # single-console setup, and it once sent a PS4 game's toggles to the PS5.
    ("test_mods_console.py", []),
    # The game panel's facts must describe the CHOSEN console. An update
    # installed on the PS5 showed as "Installed" with the PS4 selected, so the
    # owner could not install it onto the PS4 at all.
    ("test_panel_console_state.py", []),
    # An INCOMPLETE exe sitting in the repo looks exactly as legitimate as the
    # real one in a folder listing, and copying it gives a PS4 that never works
    # with nothing on screen to explain why. That cost a round of debugging.
    ("check_stale_exe.py", []),
    # Compiles the in-game agent and the shop's client from the shipped sources
    # and runs them against each other. It is here and not merely available
    # because both faults it covers - a protocol mismatch that made every
    # memory read fail, and a SIGPIPE that killed the game - were invisible
    # from the panel and cost real time on a console to find.
    ("test_agent_protocol.py", []),
    # /data/GoldHEN/plugins.ini is the OWNER'S file - every other plugin they
    # run is listed in it, and it outlives a reboot and a re-jailbreak. This
    # lifts the real functions out of the payload and drives them against a
    # temporary copy; it found six defects at once, one of which failed every
    # toggle on the console because rename() there will not replace a file.
    ("test_gh_ini.py", []),
    # THE CHEAT ENGINE ITSELF, compiled here against a fake game. Both consoles
    # run one copy of this byte logic (ps4_sync_cheat_core keeps them equal), and
    # reading it missed a mod applied half-way (which crashed Dark Souls II) and a
    # master code that was never applied at all (which is why five of that game's
    # seven cheats could not be turned on). It reads the real shipped cheat file
    # and sweeps all 1,761 Trainer files through the converter.
    ("test_cheat_core.py", []),
    # Porting a cheat between builds is mostly a matter of REFUSING, and every
    # refusal here protects a game from a plausible-looking wrong address.
    ("test_cheat_port.py", []),
    # The signal that makes the Updates section react to an install, an update or
    # a delete made anywhere. Its failure modes are all "it fired when it should
    # not have", which would reload the library for ever.
    ("test_content_signal.py", []),
    # The cheat library the exe ships to a PS4. A stale or missing archive is
    # not a build error - PyInstaller fails on a missing data file, loudly -
    # but a STALE one ships an old library to every console that asks the PC
    # for cheats, silently, which is the failure worth a gate.
    ("pack_cheats.py", ["--check"]),
    # PAYLOADS & HOMEBREWS. The catalogue is generated from the owner's folder
    # and the payload ELFs are copied out of it into the two onconsole/payloads
    # directories the .incbin paths point at, so both can silently fall behind
    # the folder they came from - which is exactly the shape of staleness this
    # file already exists to catch for the exe and the cheat pack.
    ("gen_payload_catalog.py", ["--check"]),
    ("sync_payload_bins.py", ["--check"]),
    # 4.0.4. The release notes the page's panel shows ride in both console ELFs and the exe: written from
    # docs/release-notes by tools/gen_release_notes.py (both console builds write it again), so a tree whose
    # file is behind its notes would ship an exe that shows the last version's.
    # PERTURBED: web/assets/release-notes.json with one version renamed (3.99.2 as 3.99.1) -> gen_release_notes.py --check: FAIL
    ("gen_release_notes.py", ["--check"]),
    # Two projects that publish one stem (kstuff-lite and Kstuff-NG are both kstuff): every known
    # sha says which project published it, and each family stem lists its projects and their
    # markers. --check only compares the header with the generator; this holds the generator to
    # the rule - its refusals, its sources and its spelling - and compiles both headers in WSL.
    ("test_payload_projects.py", []),
    ("test_payloads.py", []),
    # 4.0.0. A payload is known by a string its project's builds carry, and projects are built out of
    # each other: one blob for each known build, with the strings that build really holds, has to be its
    # own entry with its own version, and none may need the length rule. It also asks the real files
    # when this PC's payloads folder is there (read only); the pass over a folder of downloads
    # (PMS_MARKER_BINARIES) is run by hand.
    ("test_marker_matrix.py", []),
    # 4.0.0. What nobody publishes comes with the app (Leonida Menu): which copy is the newest one, the file its
    # user fills in, the folder on this PC, and every lane that sends it - with no network. The PS5's own
    # half is in test_pldmgr_c.py, the two builds' in test_payload_tools.py.
    ("test_carried.py", []),
    # The one file this app carries because nothing publishes it. A stale copy
    # in the store is the same trap as a stale payload: correct in a listing,
    # wrong on the console.
    ("sync_seed.py", ["--check"]),
    # A PC THAT HAS NEVER HELD THE OWNER'S FOLDER. Everything above this line
    # passed while a first-time owner could not download, install or check one
    # thing, because every gate ran on the machine that already had every file.
    # This one runs the download lanes against a GitHub on 127.0.0.1 and the
    # delivery lanes against a console that is three methods - no network, no
    # hardware - and tools were run against it with the code broken in twenty-
    # four places to see each break turn it red.
    ("test_fresh_pc.py", []),
    # A PS4 gets eight secure-connection stacks per BOOT, across every load of
    # the app, and the ninth is refused - measured. This compiles the payload's
    # own stack code against a library with that limit and requires one stack
    # per boot however many requests and reloads there are.
    ("test_tls_keep.py", []),
    # Payload Manager 0.6.0 takes a load only as a POST with its own header,
    # and keeps payloads in slots. The PS5 payload's own code for both, compiled
    # in WSL against a fake 0.5.x, a fake 0.6.0 and both folder layouts.
    ("test_pldmgr_c.py", []),
    # Nothing a console changes is reachable without the page's own mark: every state-changing
    # route is a marked POST in route_changes_state on BOTH consoles, the GET handler answers none
    # of them, and a new parameter on an existing route (replace_other on apply and place - the one
    # way to put one project's payload over another's in a shared slot) is honoured only on a marked
    # POST. Browsers send no Sec-Fetch headers to a plain-http private address, so without the mark
    # another site's page could fire it. Built on test_pldmgr_c.py's program, compiled in WSL.
    ("test_route_marks_c.py", []),
    # The PS5 build's two generated bundles in every state a checkout can hold them: none, cut off by a
    # build that was stopped, older than their generator. Needs git and bash, no SDK.
    ("test_build_bundles.py", []),
    # 4.0.2. The PS5 SDK updater against a stand-in upstream - master's crt1.o
    # only when master knows more, the PMS-CRT.txt stamp --check reads, the old SDK kept, a failure
    # changing nothing, no build script running it. WSL with git/make/curl, no network, no real SDK.
    ("test_update_sdk.py", []),
    # 4.0.0 ranks above 3.99.5 for every comparator this project has, 3.99.5's own included: a machine
    # not yet updated has to be offered the update.
    ("test_version_major.py", []),
    # A release whose build is LINKED in its notes, not attached (PS5-ECAM).
    # The console's reader is lifted out of server.c and compiled, the page's
    # and the PC's are run, and all three must find the same files.
    ("test_release_linked.py", []),
    # The library's quick menu decides what the game panel decides, by the
    # panel's own functions run in node - and never aims at the previous
    # panel's console or drive.
    ("test_card_menu.py", []),
    # The phone shell (one bar, a scrolling page, a tab bar) and Send from this
    # device: its decisions run in node, and both consoles answer the browser's
    # OPTIONS pre-check that a cross-device upload needs.
    ("test_phone_shell.py", []),
    # A packaged exe keeps the versions it proves for payloads that name none,
    # beside its config - it used to write them into its own temporary
    # extraction, so a newer release of such a payload was never offered.
    ("test_known_versions.py", []),
    # 3.99.4. ONE VERSION RULE, three languages: the C comparator in both
    # consoles' GitHub lanes agrees with the page's on every live pair.
    ("test_ver_rule_c.py", []),
    # 4.0.2. ONE FIRMWARE RULE, three languages: which build fits which console's firmware (the
    # PC, the page and shared/pms_fw.h) and the name rule's firmware family (all four stem rules)
    # agree on every case of tools/fixtures/fw_cases.json; the shipped catalogue data picks
    # Kstuff-NG's two builds per firmware, and every check is watched go red on a broken copy.
    ("test_fw_rule.py", []),
    # 4.0.2. Each console decides by its own firmware: on 13.60 the PS5 boots exactly as 4.0.1's own server.c
    # does, on 14.xx it writes and starts only the rows made for it, and Run, place, apply and every slot writer
    # refuse a build made for another.
    ("test_fw_console_c.py", []),
    # A release's source archives never take an asset slot, and a release with
    # more pickable assets than the console keeps says so (truncated).
    ("test_release_assets_c.py", []),
    # The console's own archive reader (shared/pms_inflate.h, pms_zip.h, pms_zplan.h) against
    # Python's zlib and zipfile, both planners over the same archives, and (4.0.0, E7.12) the data
    # pack lane: no frame over 4 KiB, every other archive answered exactly as 3.99.5, the
    # destination rules and a placement on a pretend console. Builds a WSL harness and archives of
    # its own (about a minute and a half).
    ("test_archive.py", []),
    # 4.0.4. The faster lanes write what the slower ones wrote: a download's sha256 is worked out as it is written
    # and follows the file through its renames (nothing is read whole again), and several workers open an archive
    # of many files into exactly the tree the one-at-a-time loop makes - which still opens any archive whose names
    # could land two files on one path. A server on 127.0.0.1 and temporary folders only.
    ("test_fast_lanes.py", []),
    # What a phone sends a PS5: only into the console's own roots, onto a mounted
    # drive with room, and a broken transfer resumes instead of starting again.
    ("test_fs_write_c.py", []),
    # The same guards on the PS4, plus its payload placing, the ports it may
    # probe (never GoldHEN's loader) and the gzip copies of the page.
    ("test_ps4_send_guards.py", []),
    # The PS4 home-screen app's shop-start: the icon carries no shop, so it
    # fetches the ELF back from /data/payloads (direct, then GoldHEN FTP),
    # checks ELF magic and length before touching the loader, and resets a cut.
    ("test_ps4_tile_start.py", []),
    # Settings saves only the field that changed, an address is cleared only by
    # an explicit forget, and the parallel-installs number applies at once.
    ("test_settings_routes.py", []),
    # The console's own update rows: the newer of the note and the installed
    # number, two-number versions (PSFlyCast), and an app's own number never
    # ranked against a tag - so an update is offered, not its page.
    ("test_update_rows.py", []),
    # 4.0.1, the Updates folder and Add files: what lies in Mutant Shop\Updates
    # or is dropped on the panel is read by its bytes, offered as a release,
    # carried everywhere it belongs, and removed - never older, never the
    # person's own files.
    ("test_updates_folder.py", []),
    # 3.99.5, Payloads & Homebrews. What each tile says is installed, running
    # or waiting comes from one set of rules, written twice (the PC's and the
    # page's) and held to one table of cases, so two windows never disagree.
    ("test_console_facts.py", []),
    # An Update is carried all the way to each console - copied, installed or
    # unpacked, helpers placed, the version recorded on the console, a payload
    # restarted only where the rules allow - and the Queue shows each step.
    ("test_pl_deliver.py", []),
    # What a console keeps at boot is decided by the bytes, not the file's
    # length, and both consoles decide it with the same C as the PC's cases.
    ("test_boot_keep_c.py", []),
    # The page's Payloads & Homebrews lanes and its Queue rows, in node.
    ("test_phb_lanes.py", []),
    ("test_phb_queue.py", []),
    # 4.0.4. One row per item in the queue: a download and the copy it handed over are one unit, drawn as one row with one
    # segmented bar, its current step's word and where it goes in the middle; the pill, the phone's tab and the Mutant Hub
    # count the same units - in node, then measured in headless Chrome or Edge at PC, phone and TV sizes in every language
    # (that part says so and is skipped where neither is installed).
    ("test_queue_units.py", []),
    # 4.0.0. One press ends on the console: what could not be done there yet - it was off, the project could not be
    # reached, the app was closed - is written down and delivered later, and a package that was handed over and
    # never confirmed is not sent a second time.
    ("test_owed.py", []),
    # 4.0.0. A tile's Run and Send again on consoles made of files: the newest copy starts, what a game or a transfer
    # holds back is done later, what a payload needs is started first - and no press, delivery or download ever puts
    # an older copy over a newer one.
    ("test_press.py", []),
    # 4.0.0. The panel by section, the Games by game, a game's own payloads in its panel, and the one
    # sort: the page's functions in node against tools/fixtures/sections_cases.json and the PC's own
    # section_of / name_key. Its headless no-scroll audit (--audit, needs Chrome) stays out, like the
    # Settings one.
    ("test_phb_sections.py", []),
    # 4.0.3. Two consoles of one kind on the PC: liveness per console, a press for the console it names, no guessing,
    # a cancel that stops, Settings by id - the real server module with stubbed bridges, never a socket off loopback.
    ("test_two_consoles_pc.py", []),
    # 4.0.3. One current console per page: the header, the Payloads & Homebrews tab, the game panel, Send, Settings'
    # cards and every press's words follow it; a console's own page names itself by its console id.
    ("test_two_consoles_page.py", []),
    # 4.0.3. A tip never covers its anchor, an open tile or a verb shows none - the page's own placement code with
    # fake rectangles (the real-page run, --browser, stays out like the audits).
    ("test_tip_place.py", []),
    # 4.0.3. Mutant Hub: when it opens, what it shows, which favourites it draws, and its no-scroll layout at TV and
    # phone sizes (the layout part needs Chrome or Edge and says so without one).
    ("test_hub.py", []),
    # 4.0.4. The release notes and GitHub panel: the notes file each build carries (gen_release_notes --check, the cut at
    # Download, nothing older that names what message_report bans), the QR code (gen_github_qr --check, read back module
    # by module), the page's Markdown drawn escaped, a newer release from GitHub only (one read per six hours, none while
    # it refuses), the header's GitHub button in the Rescan and Stop-all buttons' place, and - with Chrome or Edge - the
    # panel on the PS5's and the PS4's browsers: the D-pad scrolls the notes, Circle and Escape close it.
    ("test_release_notes.py", []),
    # 4.0.3. The PS5 tile route: a forced reinstall is a marked POST, refused while anything runs, judged by what changed.
    ("test_tile_route_c.py", []),
)


def run_offline_tools(tools=None, run=None, record=None):
    """Run tests in order and record each. Returns False - and runs nothing after it - when
    tools/test_real_roots.py is red: until that gate passes, a test may be able to change the real
    folders, so none is started."""
    tools = OFFLINE_TOOLS if tools is None else tools
    run = run or run_tool
    record = record or rec
    for tool, args in tools:
        ok, tail = run(tool, args)
        record("safety" if tool == "test_real_roots.py" else "build", tool, ok, tail)
        if tool == "test_real_roots.py" and not ok:
            print("\n%sThe real folders are not proven safe from the tests, so no other test was "
                  "started. Fix what tools/test_real_roots.py reports first.%s" % (R, X))
            return False
    return True


# ------------------------------------------------------------------------------------------------
# EVERY TEST IN tools/ RUNS HERE, OR SAYS WHY IT DOES NOT
# ------------------------------------------------------------------------------------------------
# A test that is written and never added to OFFLINE_TOOLS can never fail: nothing starts it, and the
# suite reports "all passed" over a check that has not run once. Tests are often written in one step
# and listed here in another, so the list is held against the folder itself: every tools/test_*.py and
# tools/check_*.py is in OFFLINE_TOOLS, carries "# LIVE" on its first line, or is named below with the
# reason it is not run here. A # LIVE test is never named here: its first line already says why, and an
# entry beside it would outlive the mark (registration_checks() flags one).
NOT_OFFLINE = (
    ("test_marker_drift.py", "asks GitHub (GET only): it runs after the offline part, never with --offline"),
    ("test_thumb.py", "holds the consoles' PNG reader, resize and JPEG writer against Pillow's: it needs "
                      "Pillow and numpy, which the app itself does not - run by hand after a change there"),
)
_TEST_FILE_RE = re.compile(r"^(?:test|check)_\w+\.py$")


def unregistered_tests(names, here=None, tools=None, not_offline=None):
    """The test_*.py / check_*.py names among `names` (files in `here`, default tools/) that are not
    run here (OFFLINE_TOOLS), not marked "# LIVE" on their first line and not named in NOT_OFFLINE -
    sorted. Every other name in the folder is ignored."""
    here = HERE if here is None else here
    tools = OFFLINE_TOOLS if tools is None else tools
    not_offline = NOT_OFFLINE if not_offline is None else not_offline
    known = set(t for t, _ in tools) | set(n for n, _ in not_offline)
    return sorted(n for n in names
                  if _TEST_FILE_RE.match(n) and n not in known and not _is_live(os.path.join(here, n)))


def registration_checks(here=None, tools=None, not_offline=None):
    """[(label, ok, detail)]: every test in tools/ is run here or says why not - with its controls."""
    here = HERE if here is None else here
    tools = OFFLINE_TOOLS if tools is None else tools
    not_offline = NOT_OFFLINE if not_offline is None else not_offline
    res = []
    # The rule itself, on a folder made for it: a test nobody runs is named whether it is a test_ or a
    # check_ file, "# LIVE" counts only on the first line, and what is run, excused or not a test is not.
    tmp = tempfile.mkdtemp(prefix="pms-rc-reg-")
    try:
        bodies = {"test_zz_new.py": "print(1)\n", "check_zz_new.py": "print(1)\n",
                  "test_zz_live.py": "# LIVE - talks to real consoles\n", "test_zz_second.py": "# x\n# LIVE\n",
                  "test_zz_run.py": "print(1)\n", "test_zz_excused.py": "print(1)\n", "helper_zz.py": "print(1)\n"}
        for n, body in bodies.items():
            with io.open(os.path.join(tmp, n), "w", encoding="utf-8") as f:
                f.write(body)
        got = unregistered_tests(sorted(bodies), tmp, (("test_zz_run.py", []),),
                                 (("test_zz_excused.py", "a reason"),))
        want = ["check_zz_new.py", "test_zz_new.py", "test_zz_second.py"]
        res.append(("the rule names a test nobody runs, and only that (control)", got == want,
                    "named %s" % ", ".join(got)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    names = sorted(os.listdir(here))
    tests = [n for n in names if _TEST_FILE_RE.match(n)]
    missing = unregistered_tests(names, here, tools, not_offline)
    res.append(("every test in tools/ runs here, is # LIVE, or says why not", bool(tests) and not missing,
                ("not run and not explained: " + ", ".join(missing)) if missing
                else "%d test files, %d run here" % (len(tests), len([t for t in tests
                                                                      if t in set(x for x, _ in tools)]))))
    run_here = set(t for t, _ in tools)
    stale = [n for n, why in not_offline if n not in tests or n in run_here or not str(why).strip()
             or _is_live(os.path.join(here, n))]
    res.append(("NOT_OFFLINE names only real tests that are not run here and not # LIVE, each with a reason",
                not stale, ", ".join(stale) or "%d named" % len(not_offline)))
    # A # LIVE TEST REFUSES TO START BY ITSELF (4.0.0): the first-line mark keeps it out of this run, but
    # nothing stopped a person - or an agent - from starting it by hand, and one did: it reached a real
    # PS4 and cleared its install queue. So each # LIVE file must refuse unless PMS_LIVE=1, BEFORE its
    # first network use (read from the source - running it to see would be the very thing refused).
    live = [n for n in tests if _is_live(os.path.join(here, n))]
    unguarded = [n for n in live if not live_guard_ok(os.path.join(here, n))]
    res.append(("every # LIVE test refuses to start without PMS_LIVE=1, before it reaches the network",
                bool(live) and not unguarded,
                ("no refusal before the first network use: " + ", ".join(unguarded)) if unguarded
                else "%d # LIVE test(s): %s" % (len(live), ", ".join(live))))
    return res


_LIVE_GUARD = 'if os.environ.get("PMS_LIVE") != "1":'
_NET_RE = re.compile(r"\burlopen\(|\bsocket\.(?:socket|create_connection|gethostbyname)\(|\bhttp\.client\b|"
                     r"\bsubprocess\.|\brequests\.")


def live_guard_ok(path):
    """True when the file refuses to run without PMS_LIVE=1 (the guard, then sys.exit) before the
    first line that could reach the network or start another program."""
    try:
        with io.open(path, encoding="utf-8", errors="replace") as f:
            src = f.read()
    except OSError:
        return False
    g = src.find(_LIVE_GUARD)
    if g < 0 or "sys.exit(" not in src[g:g + 400]:
        return False
    m = _NET_RE.search(src)
    return m is None or g < m.start()


# ------------------------------------------------------------------------------------------------
# THE PS4'S TABLE OF .bin PAYLOADS HAS ONE SHAPE (4.0.0)
# ------------------------------------------------------------------------------------------------
# server_ps4.c was written before the generator made PAYLOAD_BINS, against a shape stated in a comment,
# and everything that reads a row is compiled out while the header has no PAYLOAD_BINS_COUNT. So four
# places have to say the same thing: the generated header, server_ps4.c's words for it, the fields its
# code reads, and the stand-in tables tools/test_ps4_send_guards.py compiles that code against. All
# three fields are `const char *`: two of them swapped still compile, and the console then takes a
# release's file for another payload, or lands it under the wrong name.
BINS_SHAPE_LABEL = "PAYLOAD_BINS has one shape: the generated header, server_ps4.c and its guards' tables"
BINS_ROWS_LABEL = "PAYLOAD_BINS holds the catalogue's PS4 .bin payloads, each in its entry's own words"
BINS_CONTROL_LABEL = "the PAYLOAD_BINS rules refuse a header with swapped fields and one without its row (control)"
_BINS_DECL_RE = re.compile(r"static const struct \{([^}]*)\} PAYLOAD_BINS\[\]([^;{\n]*)")


def _bins_shapes(text):
    """The fields of every PAYLOAD_BINS declaration in `text`, each as ("const char *from", ...)."""
    return [tuple(" ".join(f.split()) for f in m.group(1).split(";") if f.strip())
            for m in _BINS_DECL_RE.finditer(text)]


def _bins_shape_why(header, server_c, guards):
    """Why the four places do not say one shape, or ""."""
    mine = _bins_shapes(header)
    if len(mine) != 1:
        return "%d PAYLOAD_BINS tables in the PS4's payload_versions.h, not 1" % len(mine)
    if not re.search(r"^#define PAYLOAD_BINS_COUNT \S", header, re.M):
        return "no PAYLOAD_BINS_COUNT in the PS4's payload_versions.h: server_ps4.c compiles its readers out"
    said, stand = _bins_shapes(server_c), _bins_shapes(guards)
    if len(said) != 1:
        return "server_ps4.c says the table's shape %d times, not once" % len(said)
    if said[0] != mine[0]:
        return "server_ps4.c expects {%s}, the header has {%s}" % ("; ".join(said[0]), "; ".join(mine[0]))
    if not stand or [t for t in stand if t != mine[0]]:
        return "test_ps4_send_guards.py's %d stand-in table(s) are not the header's" % len(stand)
    names = [f.split("*")[-1].split()[-1] for f in mine[0]]
    read = sorted(set(re.findall(r"\bPAYLOAD_BINS\[[^\]]*\]\.(\w+)", server_c)))
    if read != sorted(names):
        return "server_ps4.c reads %s, the header has %s" % (", ".join(read) or "no field", ", ".join(names))
    return ""


def _bins_rows_why(header, header5, curated):
    """Why the header's rows are not the catalogue's PS4 .bin payloads, or ""."""
    want = []
    for key, c in (curated.get("payloads") or {}).items():
        plats = [str(p).upper() for p in (c.get("platforms") or [c.get("platform")]) if p] or ["PS4"]
        if str(c.get("ext") or "").lower() == ".bin" and "PS4" in plats and not c.get("place") and not c.get("local_only"):
            want.append((str(c.get("repo") or ""), str(c.get("asset") or ""), str(c.get("file_as") or "")))
    m = _BINS_DECL_RE.search(header)
    body = header[m.end():header.find("\n};", m.end())] if m else ""
    have = [r for r in re.findall(r'\{ "([^"]*)", "([^"]*)", "([^"]*)" \}', body) if any(r)]
    if not want:
        return "the catalogue names no PS4 .bin payload (ps4debug-NG is one)"
    if sorted(have) != sorted(want):
        return "the header has %r, the catalogue %r" % (sorted(have), sorted(want))
    return "the PS5's payload_versions.h has the table too" if "PAYLOAD_BINS" in header5 else ""


def payload_bins_checks(header=None, server_c=None, guards=None, curated=None, header5=None):
    """[(label, ok, detail)]. The arguments point at edited copies (perturbation runs only)."""
    def text(path, *rel):
        with io.open(path or os.path.join(ROOT, *rel), encoding="utf-8", errors="replace") as f:
            return f.read()
    try:
        h = text(header, "ps4-app", "onconsole", "payload_versions.h")
        h5 = text(header5, "ps5-app", "onconsole", "payload_versions.h")
        c = text(server_c, "ps4-app", "onconsole", "server_ps4.c")
        g = text(guards, "tools", "test_ps4_send_guards.py")
        cur = json.loads(text(curated, "assets", "payloads", "curated.json"))
    except (OSError, ValueError) as e:
        return [(l, False, "not read: %s" % e) for l in (BINS_SHAPE_LABEL, BINS_ROWS_LABEL, BINS_CONTROL_LABEL)]
    shape, rows = _bins_shape_why(h, c, g), _bins_rows_why(h, h5, cur)
    # The control: a header made here from the fields server_ps4.c states, with one thing wrong each.
    one = ("static const struct { %s } PAYLOAD_BINS[] __attribute__((unused)) = {\n%s};\n"
           "#define PAYLOAD_BINS_COUNT 1\n")
    f = ["const char *from;", "const char *asset;", "const char *file_as;"]
    src = " * static const struct { %s } PAYLOAD_BINS[];\n" % " ".join(f) + "".join(
        "PAYLOAD_BINS[i].%s " % x for x in ("from", "asset", "file_as"))
    row, entry = '  { "O/r", "r-ng", "r.bin" },\n', {"payloads": {"r": {
        "platform": "PS4", "ext": ".bin", "repo": "O/r", "asset": "r-ng", "file_as": "r.bin"}}}
    right, swapped = one % (" ".join(f), row), one % (" ".join([f[0], f[2], f[1]]), row)
    control = (not _bins_shape_why(right, src, right) and bool(_bins_shape_why(swapped, src, right))
               and not _bins_rows_why(right, "", entry) and bool(_bins_rows_why(one % (" ".join(f), ""), "", entry)))
    return [(BINS_SHAPE_LABEL, not shape, shape or "{ %s }" % "; ".join(_bins_shapes(h)[0])),
            (BINS_ROWS_LABEL, not rows, rows or "%d row(s)" % len(re.findall(
                r'\{ "[^"]+", "[^"]+", "[^"]*" \}', h[_BINS_DECL_RE.search(h).end():]))),
            (BINS_CONTROL_LABEL, control, "")]


# ------------------------------------------------------------------------------------------------
# BOTH CONSOLE PAYLOADS LINK (4.0.0)
# ------------------------------------------------------------------------------------------------
# The PS5 ELF once stopped linking - server.c called libc's memmem, which the PS5 SDK's libc does not
# carry - and no gate here saw it: the C harnesses compile lifted code against glibc, a fixer checked
# with -fsyntax-only, and this file never linked a console. So it links both, each with its build's
# OWN line read out of its script (ps5-app/onconsole/build-wsl.sh; ps4-app/onconsole/build-wsl.sh, the
# step ps4-app/build-all-wsl.sh runs last): the compile + link command with its flags and libraries
# word for word, only its output moved into a folder of WSL's /tmp. NOTHING IS WRITTEN INTO THE TREE:
# the sources and everything the link .incbin's are copied into that folder first (the cheat library's
# folders are linked, patches/ - the one its generator may add to - copied), and the bundles the
# in-tree build generates are generated there, never over the tree's. The tracked ELFs and the tile
# packages are only ever read.
#
# A FRESH CHECKOUT, TOO. The copy holds no web_bundle.h, cheat_bundle.h or cheats.pack - the state of a
# clone that was never built - and the PS5's link is preceded by its build's own first part, word for
# word up to and including its syntax pass. That pass reads both bundles, so they must be made before
# it; the build used to make them only later, and a fresh checkout stopped there.
LINK_SCRIPTS = (("PS5", "ps5-app/onconsole/build-wsl.sh", "server.c"),
                ("PS4", "ps4-app/onconsole/build-wsl.sh", "server_ps4.c"))
LINK_P2_LABEL = ("the PS5 build makes its bundles before its syntax pass, so a fresh checkout builds "
                 "(its own first part, run where no bundle exists)")
LINK_LABEL = "the %s payload links (its build's own compile + link line, into WSL /tmp)"
SHOP_ELF_MAX = 62 << 20                     # build-wsl.sh's ELF_MAX
_LINK_CMD_RE = re.compile(r'^\s*"\$SDK/bin/[\w.+-]*clang"\s')
_LINK_OUT_RE = re.compile(r'(\s-o\s+)("[^"]*"|\S+)')
# What the PS4 link needs from the lines before it: where it is, its toolchain, and its web bundle.
_PS4_VARS_RE = re.compile(r'^(?:export\s+)?(?:HERE|PORT|SDK|SDK_SRC|PS4_PAYLOAD_SDK|PATH|TOOLS|WEB|OUT)=')


def _logical_lines(text):
    """[(first line number, command)]: the script's lines with backslash continuations joined."""
    out, buf, first = [], [], 0
    for i, line in enumerate(text.splitlines(), 1):
        if not buf:
            first = i
        if line.endswith("\\"):
            buf.append(line[:-1])
            continue
        buf.append(line)
        out.append((first, " ".join(x.strip() for x in buf) if len(buf) > 1 else line))
        buf = []
    if buf:
        out.append((first, " ".join(x.strip() for x in buf)))
    return out


def link_line(text):
    """(command, why): the build's one compile + link command - "$SDK/bin/<x>-clang" with -o and
    without -fsyntax-only - with its output (and only that) moved to "$PMS_LINK_OUT"."""
    cands = [(n, l) for n, l in _logical_lines(text)
             if _LINK_CMD_RE.match(l) and _LINK_OUT_RE.search(l) and "-fsyntax-only" not in l]
    if len(cands) != 1:
        return None, "%d compile + link commands in the script, not 1" % len(cands)
    n, l = cands[0]
    if len(_LINK_OUT_RE.findall(l)) != 1:
        return None, "the command on line %d has more than one -o" % n
    return _LINK_OUT_RE.sub(lambda m: m.group(1) + '"$PMS_LINK_OUT"', l), ""


def ps5_first_part(text):
    """(text, why): the PS5 build's lines up to and including its syntax pass - the `done` closing the
    loop that runs -fsyntax-only."""
    lines = text.splitlines()
    syn = next((i for i, l in enumerate(lines) if "-fsyntax-only" in l and not l.lstrip().startswith("#")), None)
    if syn is None:
        return None, "no syntax pass (-fsyntax-only) in the script"
    end = next((i for i in range(syn, len(lines)) if lines[i].strip() == "done"), None)
    if end is None:
        return None, "the syntax pass on line %d is not closed by a `done`" % (syn + 1)
    return "\n".join(lines[:end + 1]) + "\n", ""


def ps4_link_part(text):
    """(text, why): from the PS4 build, what its link needs - its variables and exports, the line that
    makes its web bundle - and then that link."""
    ll = _logical_lines(text)
    keep = ["set -e"] + [l for _, l in ll if _PS4_VARS_RE.match(l) or re.match(r'^cd\s+"\$HERE"\s*$', l)]
    if not any(l.startswith("cd ") for l in keep):
        return None, 'the build does not cd "$HERE" (every .incbin path is relative to it)'
    gen = [l for _, l in ll if "gen_web_bundle.py" in l and l.lstrip().startswith("python3")]
    if len(gen) != 1:
        return None, "%d lines make the web bundle, not 1" % len(gen)
    return "\n".join(keep + gen) + "\n", ""


def link_unset(before, line):
    """The $NAMEs of the link line that `before` (the part of the build the gate runs ahead of it) does not
    assign: here they would read as nothing, and the gate would link another command than the build."""
    used = set(re.findall(r"\$\{?([A-Za-z_]\w*)", line)) - {"HOME", "PMS_LINK_OUT"}
    made = set(re.findall(r"(?m)^\s*(?:export\s+)?([A-Za-z_]\w*)\+?=", before))
    return sorted(used - made)


_LINK_DRIVER = r"""set -u
REPO=%(repo)s
GATES=%(gates)s
W=$(mktemp -d /tmp/pms-link-gate-XXXXXX) || { echo "@@FATAL could not make a folder in /tmp"; exit 3; }
trap 'rm -rf "$W"' EXIT
cpdir() {
  local s="$1" d="$2" f b x skip; shift 2
  mkdir -p "$d" || return 1
  for f in "$s"/* "$s"/.[!.]*; do
    [ -e "$f" ] || continue
    b=${f##*/}; skip=0
    for x in "$@"; do [ "$b" = "$x" ] && skip=1; done
    [ $skip = 1 ] || cp -r "$f" "$d/" || return 1
  done
}
cpdir "$REPO/shared" "$W/shared" \
  && cpdir "$REPO/web" "$W/web" \
  && cpdir "$REPO/ps5-app/onconsole" "$W/ps5-app/onconsole" PKG-MUTANT-SHOP.elf web_bundle.h cheat_bundle.h cheats.pack __pycache__ \
  && cpdir "$REPO/ps4-app/onconsole" "$W/ps4-app/onconsole" PKG-MUTANT-SHOP-PS4.elf web_bundle.h __pycache__ \
  && cpdir "$REPO/ps4-app/plugin/build" "$W/ps4-app/plugin/build" \
  && cpdir "$REPO/ps4-app/tile-pkg" "$W/ps4-app/tile-pkg" \
  || { echo "@@FATAL could not copy the sources into $W"; exit 3; }
mkdir -p "$W/assets/cheats"
for d in "$REPO/assets/cheats"/*; do
  b=${d##*/}
  if [ "$b" = patches ]; then cp -r "$d" "$W/assets/cheats/"; else ln -s "$d" "$W/assets/cheats/$b"; fi
done
[ -f "$GATES/server.c" ] && cp "$GATES/server.c" "$W/ps5-app/onconsole/server.c"
[ -f "$GATES/server_ps4.c" ] && cp "$GATES/server_ps4.c" "$W/ps4-app/onconsole/server_ps4.c"
cp "$GATES/ps5.sh" "$W/ps5-app/onconsole/.pms-link-gate.sh" && cp "$GATES/ps4.sh" "$W/ps4-app/onconsole/.pms-link-gate.sh" \
  || { echo "@@FATAL could not copy the gate scripts"; exit 3; }
( PMS_LINK_OUT="$W/ps5.elf" bash "$W/ps5-app/onconsole/.pms-link-gate.sh" > "$W/ps5.log" 2>&1; echo $? > "$W/ps5.rc" ) &
( PMS_LINK_OUT="$W/ps4.elf" bash "$W/ps4-app/onconsole/.pms-link-gate.sh" > "$W/ps4.log" 2>&1; echo $? > "$W/ps4.rc" ) &
wait
for c in ps5 ps4; do
  echo "@@BEGIN $c rc=$(cat "$W/$c.rc" 2>/dev/null || echo 99) size=$(stat -c %%s "$W/$c.elf" 2>/dev/null || echo 0)"
  cat "$W/$c.log"
  echo "@@END $c"
done
echo "@@MADE $(cd "$W/ps5-app/onconsole" && ls web_bundle.h cheat_bundle.h cheats.pack 2>/dev/null | tr '\n' ' ')"
"""


def _wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def _sh_q(s):
    return "'" + s.replace("'", "'\\''") + "'"


def _link_errors(log):
    """'undefined: memmem (server.c:21561), ...' - every undefined symbol the linker named, with where
    it was used - or the first error lines when it named none."""
    syms = []
    for m in re.finditer(r"undefined (?:symbol|reference to)[: ]+[`'\"]?([^\s`'\"]+)['\"]?(?:\s*\n>>> referenced by (\S+))?",
                         log):
        where = os.path.basename(m.group(2)) if m.group(2) else ""
        item = m.group(1) + (" (%s)" % where if where else "")
        if item not in syms:
            syms.append(item)
    if syms:
        return "undefined: " + ", ".join(syms)
    errs = [l.strip() for l in log.splitlines() if re.search(r"\berror\b|^ABORT|SDK not found", l)]
    return " | ".join(errs[:3]) or (log.strip().splitlines() or ["(no output)"])[-1]


def console_link_checks(ps5_server_c=None, ps4_server_c=None, ps5_build_sh=None, ps4_build_sh=None):
    """[(label, ok, detail)] - the fresh-checkout order of the PS5 build, then each console's link.
    The four arguments point at edited copies (perturbation runs only); None reads the tree."""
    labels = [LINK_P2_LABEL] + [LINK_LABEL % c for c, _, _ in LINK_SCRIPTS]
    if not shutil.which("wsl"):
        return [(l, False, "WSL is not installed here, and both console builds need it") for l in labels]
    texts, why = {}, {}
    for (c, rel, _), over in zip(LINK_SCRIPTS, (ps5_build_sh, ps4_build_sh)):
        try:
            with io.open(over or os.path.join(ROOT, *rel.split("/")), encoding="utf-8", errors="replace") as f:
                texts[c] = f.read()
        except OSError as e:
            why[c] = "cannot read %s: %s" % (rel, e)
    parts = {}
    if "PS5" in texts:
        first, w1 = ps5_first_part(texts["PS5"])
        line5, w2 = link_line(texts["PS5"])
        unset = link_unset(first, line5) if first and line5 else []
        if unset:
            why["PS5"] = "the PS5 link uses $%s, which nothing before it sets" % ", $".join(unset)
        elif first and line5:
            parts["PS5"] = first + 'echo "@@FIRST-PART-DONE"\n' + line5 + "\n"
        else:
            why["PS5"] = "the PS5 build is not read: " + (w1 or w2)
    if "PS4" in texts:
        before, w1 = ps4_link_part(texts["PS4"])
        line4, w2 = link_line(texts["PS4"])
        unset = link_unset(before, line4) if before and line4 else []
        if unset:
            why["PS4"] = "the PS4 link uses $%s, which this gate does not read from the build" % ", $".join(unset)
        elif before and line4:
            parts["PS4"] = before + line4 + "\n"
        else:
            why["PS4"] = "the PS4 build is not read: " + (w1 or w2)
    gates = tempfile.mkdtemp(prefix="pms-link-gate-")
    try:
        for c, name in (("PS5", "ps5.sh"), ("PS4", "ps4.sh")):
            with open(os.path.join(gates, name), "wb") as f:
                f.write(("#!/usr/bin/env bash\n" + parts.get(c, 'echo "the gate could not read this build"; exit 97\n'))
                        .encode("utf-8"))
        for src, name in ((ps5_server_c, "server.c"), (ps4_server_c, "server_ps4.c")):
            if src:
                shutil.copyfile(src, os.path.join(gates, name))
        driver = _LINK_DRIVER % {"repo": _sh_q(_wsl_path(ROOT)), "gates": _sh_q(_wsl_path(gates))}
        try:
            p = subprocess.run(["wsl", "-e", "bash", "-l", "-s"], input=driver.encode("utf-8"),
                               capture_output=True, timeout=1200)
            out = (p.stdout or b"").decode("utf-8", "replace") + (p.stderr or b"").decode("utf-8", "replace")
        except (OSError, subprocess.TimeoutExpired) as e:
            out = "@@FATAL WSL did not run the gate: %s" % e
    finally:
        shutil.rmtree(gates, ignore_errors=True)
    fatal = re.search(r"@@FATAL (.*)", out)
    if fatal:
        return [(l, False, fatal.group(1)[:200]) for l in labels]
    runs = {}
    for m in re.finditer(r"@@BEGIN (ps5|ps4) rc=(\d+) size=(\d+)\n(.*?)@@END \1", out, re.S):
        runs[m.group(1).upper()] = (int(m.group(2)), int(m.group(3)), m.group(4))
    m_made = re.search(r"@@MADE ([^\n]*)", out)
    made = m_made.group(1).split() if m_made else []
    res = []
    rc5, size5, log5 = runs.get("PS5", (99, 0, out[-2000:]))
    head5, _, link5 = log5.partition("@@FIRST-PART-DONE")
    first_ok = "PS5" not in why and "@@FIRST-PART-DONE" in log5 and {"web_bundle.h", "cheat_bundle.h"} <= set(made)
    res.append((LINK_P2_LABEL, first_ok,
                why.get("PS5") or ("from no bundle, its first part made %s and passed its syntax pass"
                                   % ", ".join(sorted(made)) if first_ok else _link_errors(head5))))
    for c, rc, size, log in (("PS5", rc5, size5, link5 if first_ok else log5),
                             ("PS4",) + runs.get("PS4", (99, 0, out[-2000:]))):
        ok = c not in why and rc == 0 and size > 0 and "undefined symbol" not in log
        # NO CONSOLE TAKES A PAYLOAD OF OVER 64 MiB (PLACE_MAX_BYTES), its shop included: the PS5's build stops at
        # 62, after a link of its own - this one says so first.
        if ok and size >= SHOP_ELF_MAX:
            ok, why = False, dict(why, **{c: "%d bytes, over %d - a console refuses a payload of over 64 MiB"
                                             % (size, SHOP_ELF_MAX)})
        if ok:
            detail = "%d bytes, %d warning(s)" % (size, len(re.findall(r"\bwarning:", log)))
        elif c == "PS5" and not first_ok and c not in why:
            detail = "not linked - its first part stopped: " + _link_errors(head5)
        else:
            detail = why.get(c) or _link_errors(log)
        res.append((LINK_LABEL % c, ok, detail[:240]))
    return res


# ------------------------------------------------------------------------------------------------
# OFFLINE - the things that do not need a PS5
# ------------------------------------------------------------------------------------------------
def offline():
    """Everything that needs no console. False when the real-roots gate is red - then nothing else
    was run, and nothing else may be."""
    head("first: no test can change the real folders (tools/test_real_roots.py)")
    if not run_offline_tools(OFFLINE_TOOLS[:1]):
        return False
    head("the build itself")
    ver = {}
    src = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    m = re.search(r'^VERSION = "([^"]+)"', src, re.M)
    ver["companion"] = m.group(1) if m else "?"
    c = io.open(os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), encoding="utf-8").read()
    m = re.search(r'#define SHOP_VERSION "([^"]+)"', c)
    ver["elf"] = m.group(1) if m else "?"
    h = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    m = re.search(r'var APP_VERSION="([^"]+)"', h)
    ver["ui"] = m.group(1) if m else "?"
    # The two artifacts shipping different numbers is how you lose an afternoon to "which build is
    # actually running". stamp_version.py stamps all three from companion/server.py.
    # "?" means the regex found nothing. Three unknowns are all equal to each other, so without
    # this the check goes green precisely when it has learned nothing.
    rec("build", "all three carry the same version",
        len(set(ver.values())) == 1 and "?" not in ver.values(),
        "companion=%(companion)s elf=%(elf)s ui=%(ui)s" % ver)

    # The ELF embeds the UI. A UI fix that is not re-bundled is invisible on the console.
    # A HASH, not a length: comparing byte counts let a same-size edit ship an ELF whose console
    # UI differed from web/index.html while this stayed green - and it is the one guard for the
    # "console ran the old UI" failure. gen_web_bundle.py now writes a sha256 comment per file;
    # a bundle from before that has none, so its bytes are decoded out of the octal literal.
    # EVERY FILE THE PAGE NEEDS, IN BOTH BUNDLES. Since 3.99.4 the page is index.html plus one
    # file per language (web/lang/<code>.js), and either console can serve it - so a stale language
    # in the PS4's bundle, or a page re-bundled for the PS5 only, ships a console UI that differs
    # from web/ while a check of one file in one bundle stays green.
    # (4.0.4: and the release notes and the QR code the page's own panel reads from beside it - a bundle without them is a
    # console whose panel shows only the GitHub links)
    _want = ["index.html", "assets/release-notes.json", "assets/github-qr.svg"]
    _ld = os.path.join(ROOT, "web", "lang")
    if os.path.isdir(_ld):
        _want += ["lang/" + f for f in sorted(os.listdir(_ld)) if f.endswith(".js")]
    for _side in ("ps5-app", "ps4-app"):
        _bp = os.path.join(ROOT, _side, "onconsole", "web_bundle.h")
        if not os.path.exists(_bp):
            rec("build", "%s web bundle exists" % _side, False, "no web_bundle.h")
            continue
        bundle = io.open(_bp, encoding="utf-8", errors="replace").read()
        _bad = []
        for _rel in _want:
            disk_sha = hashlib.sha256(open(os.path.join(ROOT, "web", *_rel.split("/")), "rb").read()).hexdigest()
            emb_sha, how = _embedded_sha(bundle, _rel)
            if not (emb_sha and emb_sha == disk_sha):
                _bad.append("%s (%s)" % (_rel, how if not emb_sha else "differs"))
        rec("build", "the %s web bundle matches web/ (%d files)" % (_side.split("-")[0].upper(), len(_want)),
            not _bad, ", ".join(_bad[:4]) or "every file identical")

    run_offline_tools(OFFLINE_TOOLS[1:])

    head("both console payloads link (each build's own lines, in WSL /tmp - about a minute)")
    for label, ok, detail in console_link_checks():
        rec("link", label, ok, detail)

    head("the tables the consoles are generated with have the shape their code reads")
    for label, ok, detail in payload_bins_checks():
        rec("gates", label, ok, detail)

    head("every test in tools/ runs here, or says why it does not")
    for label, ok, detail in registration_checks():
        rec("gates", label, ok, detail)

    head("guards for regressions that have come back before")
    # Each of these was fixed by hand once and is a one-line edit away from returning.
    # The dock rebuilt every 1.2 s with innerHTML destroyed buttons mid-press. renderQueue() must
    # update rows in place: compare-before-write on the cells, never the list from the tasks.
    rq = _js_function(h, "renderQueue")
    # the empty-state placeholder may be assigned wholesale; a list built from the tasks may not
    rebuilds = [l for l in rq.split("\n")
                if re.search(r'\bbody\.innerHTML\s*\+?=', l) and re.search(r'\.map\(|\.join\(|forEach\(', l)]
    rec("guard", "renderQueue() updates rows in place",
        bool(rq) and ".innerHTML!==" in rq and not rebuilds,
        "compare-before-write present" if ".innerHTML!==" in rq else "no in-place update found")
    # The icon form of the notification call returns 0 and draws NOTHING on 12.70 - it has
    # silenced every console message twice. notify() and notifyf() must pass a NULL icon.
    icon_calls = [a for a in re.findall(r'\bnotify_icon\(([^()]*)\)', c)
                  if a.strip() and not a.startswith("const char")]   # skip the definition and comments
    rec("guard", "console toasts use the plain (NULL icon) form",
        "static void notify(const char *msg) { notify_icon(msg, NULL); }" in c
        and icon_calls and all(re.search(r',\s*NULL\s*$', a) for a in icon_calls),
        "%d notify_icon call(s)" % len(icon_calls))
    # A blanket long max-age once cached index.html, so a new ELF left the console on the old UI
    # for a week. The app shell must revalidate every time.
    #
    # send_file_req, NOT send_file: the body moved when conditional GET was added and send_file is
    # now a one-line wrapper passing NULL for the request. This guard went on reading the wrapper
    # and failed on a payload whose cache policy was perfectly correct - which is the cheapest kind
    # of false alarm to leave lying around, and the kind that gets a whole suite ignored.
    # 3.99.4 moved the body again, into send_file_ex (the gzip copy and the plain file share it);
    # send_file_req is now the wrapper. Read wherever the policy lives.
    _sf = _c_function(c, "send_file_ex") or _c_function(c, "send_file_req")
    rec("guard", "send_file_req() serves the app shell no-cache",
        '"no-cache, must-revalidate"' in _sf)
    # And the 304 has to carry the SAME policy. A revalidation that answered without Cache-Control
    # would let a browser fall back to its own heuristics and keep a shell it had just been told to
    # re-check - the identical bug, arriving by the new route.
    rec("guard", "the 304 repeats the cache policy",
        "304 Not Modified" in _sf and _sf.count("Cache-Control") >= 2,
        "%d Cache-Control header(s) in send_file_req" % _sf.count("Cache-Control"))
    # An add-on is a PKG, never a container - inheriting the game's ffpfsc format once routed a
    # 1 MB DLC down the mount lane and reported a finished install as a bad dump.
    try:
        sys.path.insert(0, os.path.join(ROOT, "companion"))
        import server as _srv
        # REWRITTEN 4.0.0: "backup" ON ITS OWN IS NOT PROOF any more (CONTRACT B3 - a 3.99.5 peer filed
        # its .iso / .img / .fpkg / .ffpfsx under that kind and none of them is a mount format now), so
        # the control is an item that names itself (a container by its file name, or a folder), and a
        # disc image filed as "backup" must NOT count.
        rec("guard", "is_backup_item(): a DLC under a ffpfsc game is not a backup",
            _srv.is_backup_item({"kind": "dlc"}, {"format": "ffpfsc"}) is False
            and _srv.is_backup_item({"kind": "backup", "file": "x.ffpfsc"}) is True
            and _srv.is_backup_item({"kind": "backup", "format": "folder", "is_dir": True}) is True
            and _srv.is_backup_item({"kind": "backup", "file": "x.iso"}) is False
            and _srv.is_backup_item({"file": "x.ffpfsc"}) is True)
    except Exception as e:
        rec("guard", "is_backup_item(): a DLC under a ffpfsc game is not a backup", False, repr(e)[:60])

    head("the release and deploy gates refuse what they must")
    for label, ok, detail in deploy_gates():
        rec("gates", label, ok, detail)

    # The page's own assertions. See ui_checks(): these were unreachable.
    ui_checks(h)
    return True



# ------------------------------------------------------------------------------------------------
# THE RELEASE AND DEPLOY GATES - each refusal proven against synthetic inputs in a temporary folder.
#   i18n_report.py --allow-pending   tolerates EXACTLY the keys in tools/fixtures/i18n_pending.txt
#   release.py                       refuses while that file exists, before it runs anything; its
#                                    --dry-run packs the zip and tags, pushes and uploads nothing
#   push_consoles.py                 --expect-version is required, and an ELF that says another
#                                    version (in its page or in its server) is never sent
# The real tool's text is run - release.py and push_consoles.py in a driver process whose audit
# hook refuses every network connection and every program start, with the functions that would
# reach git, GitHub or a console replaced by recorders. No console, no remote, no real artifact is
# touched; the built ELFs are only READ, to prove the version reader on real bytes.
# ------------------------------------------------------------------------------------------------
_GATE_PAGE = """<html><body><script>
var LANGS=[["en","English","en",1],["es","Espanol","es",1]];window.PMS_LANGS=LANGS;
var I18N={
  en:{gt_alpha:"Alpha",gt_bravo:"Bravo {n}"}
};
function t(k){return k;}
var x=t("gt_alpha")+t("gt_bravo");
</script></body></html>
"""
_GATE_ES = '(window.PMS_I18N=window.PMS_I18N||{})["es"]=%s;\n'

_GATE_DRIVER = r'''# -*- coding: utf-8 -*-
import contextlib, hashlib, io, json, os, sys


def _no_way_out(event, args):
    if event in ("socket.connect", "socket.sendto", "socket.sendmsg", "subprocess.Popen",
                 "os.system", "os.startfile", "webbrowser.open"):
        raise OSError("blocked in ready_check's gate driver: %s" % event)


sys.addaudithook(_no_way_out)
kind, tool, work, repo = sys.argv[1:5]


def load():
    ns = {"__name__": "pms_gate_" + kind, "__file__": tool, "__builtins__": __builtins__}
    with io.open(tool, encoding="utf-8") as f:
        exec(compile(f.read(), tool, "exec"), ns)
    return ns


def call(ns, argv):
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            rc = ns["main"](argv)
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else 1
    return rc, buf.getvalue()


def write(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(data)


class Done(object):
    returncode, stdout, stderr = 0, "0123456789abcdef\n", ""


def release():
    out = {}
    pend = os.path.join(work, "fixtures", "i18n_pending.txt")
    write(pend, b"# a note\ngt_bravo\n")
    none = os.path.join(work, "no-such-pending.txt")
    ns = load()
    out["unit_present"] = bool(ns["pending_refusal"](pend))
    out["unit_absent"] = ns["pending_refusal"](none)
    calls = []
    ns["run"] = lambda args, **kw: (calls.append(list(args)), Done())[1]
    ns["PENDING_FILE"] = pend
    out["pending_rc"], text = call(ns, ["0.0.0", "--dry-run"])
    out["pending_calls"], out["pending_said"] = list(calls), "i18n_pending" in text
    # a dry run with nothing pending: every check that reads the repo replaced, the zip really packed
    ns, calls[:] = load(), []
    ns["run"] = lambda args, **kw: (calls.append(list(args)), Done())[1]
    ns["PENDING_FILE"] = none
    root = os.path.join(work, "root")
    write(os.path.join(root, "docs", "FEATURES.md"), b"# Features\n* one\n")
    write(os.path.join(root, "docs", "release-notes", "v0.0.0.md"), b"## Added\n* x\n")
    arts = []
    for n in ("PKG-MUTANT-SHOP.exe", "PKG-MUTANT-SHOP.elf", "PKG-MUTANT-SHOP-PS4.elf"):
        p = os.path.join(work, "art", n)
        write(p, b"x" * 16)
        arts.append((n, p, 16, hashlib.sha256(b"x" * 16).hexdigest()))
    ns["ROOT"] = root
    for k in ("check_tree", "check_version", "gates", "changelog_section"):
        ns[k] = lambda *a, **kw: None
    ns["check_artifacts"] = lambda want: arts
    ns["release_notes"] = lambda want: "notes"
    out["dry_rc"], out["dry_text"] = call(ns, ["0.0.0", "--dry-run"])
    out["dry_calls"] = list(calls)
    out["dry_zip"] = os.path.isfile(os.path.join(root, "release", "PKG-MUTANT-SHOP-0.0.0.zip"))
    out["help_rc"], out["help"] = call(load(), ["--help"])
    return out


def elf(page, alone):
    return (b"\x7fELF" + b"\0" * 60 + (b'var APP_VERSION="' + page.encode() + b'";' if page else b"")
            + b"\0" + alone.encode() + b"\0" + b"\0" * 32)


def push():
    out = {}
    n = [0]

    def fresh(src, ps5, ps4):
        n[0] += 1
        ns, calls = load(), []
        p5 = os.path.join(work, "elf%d" % n[0], "PKG-MUTANT-SHOP.elf")
        p4 = os.path.join(work, "elf%d" % n[0], "PKG-MUTANT-SHOP-PS4.elf")
        write(p5, elf(*ps5))
        write(p4, elf(*ps4))
        ns["PS5_ELF"], ns["PS4_ELF"] = p5, p4
        ns["want_version"] = lambda: src
        ns["consoles"] = lambda: (calls.append("consoles"), [
            {"id": "ps5", "name": "PS5", "ip": "192.0.2.10", "platform": "ps5"},
            {"id": "ps4", "name": "PS4", "ip": "192.0.2.11", "platform": "ps4"}])[1]
        ns["health"] = lambda ip: {"version": "0.0.1", "built": ""}
        ns["busy"] = lambda ip: None
        ns["is_current"] = lambda h, e: False
        ns["push_ps4"] = lambda ip, v, e: (calls.append("push_ps4 " + v), None)[1]
        ns["push_ps5"] = lambda ip, v, e, f: (calls.append("push_ps5 " + v), None)[1]
        return ns, calls

    new, old = ("4.0.0", "4.0.0"), ("3.99.5", "3.99.5")
    for name, src, ps5, ps4, argv in (
            ("no_flag", "4.0.0", new, new, []),
            ("old_artifact", "4.0.0", old, new, ["--expect-version", "4.0.0"]),
            ("server_differs", "4.0.0", new, ("4.0.0", "3.99.5"), ["--expect-version", "4.0.0"]),
            ("source_differs", "3.99.5", new, new, ["--expect-version", "4.0.0"]),
            ("match", "4.0.0", new, new, ["--expect-version", "4.0.0"]),
            ("only_ps5", "4.0.0", new, old, ["--expect-version", "4.0.0", "--only", "ps5"])):
        ns, calls = fresh(src, ps5, ps4)
        rc, text = call(ns, argv)
        out[name] = {"rc": rc, "calls": list(calls)}
    ns = load()
    real = {}
    for rel in ("ps5-app/onconsole/PKG-MUTANT-SHOP.elf", "ps4-app/onconsole/PKG-MUTANT-SHOP-PS4.elf"):
        p = os.path.join(repo, *rel.split("/"))
        if os.path.isfile(p):
            page, alone = ns["embedded_versions"](p)
            real[rel] = {"page": page, "alone": page in alone}
    out["real"] = real
    return out


print("@@GATE@@" + json.dumps(release() if kind == "release" else push()))
'''


def _read_tool(name):
    with io.open(os.path.join(HERE, name), encoding="utf-8") as f:
        return f.read()


def _gate_i18n(read, tmp, r):
    ns = {"__name__": "pms_gate_i18n_report", "__file__": os.path.join(HERE, "i18n_report.py")}
    exec(compile(read("i18n_report.py"), ns["__file__"], "exec"), ns)
    web = os.path.join(tmp, "web")
    os.makedirs(os.path.join(web, "lang"))
    with io.open(os.path.join(web, "index.html"), "w", encoding="utf-8") as f:
        f.write(_GATE_PAGE)
    ns["HTML"], ns["LANG_DIR"] = os.path.join(web, "index.html"), os.path.join(web, "lang")
    pend = os.path.join(tmp, "i18n_pending.txt")
    ns["PENDING"] = pend
    full = '{gt_alpha:"Alfa",gt_bravo:"Bravo {n}"}'
    short = '{gt_alpha:"Alfa"}'
    stale = '{gt_alpha:"Alfa",gt_bravo:"Bravo"}'

    def run(args, es, pending):
        with io.open(os.path.join(web, "lang", "es.js"), "w", encoding="utf-8") as f:
            f.write(_GATE_ES % es)
        if pending is None:
            if os.path.exists(pend):
                os.remove(pend)
        else:
            with io.open(pend, "w", encoding="utf-8") as f:
                f.write(pending)
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                return ns["main"](args)
        except SystemExit as e:
            return e.code
    both = ["--check", "--allow-pending"]
    r("i18n: a complete translation passes --check (control)", run(["--check"], full, None) == 0)
    r("i18n: a missing key fails --check", run(["--check"], short, None) == 1)
    r("i18n --check --allow-pending passes with the missing key pending",
      run(both, short, "# note\n\ngt_bravo\n") == 0)
    r("i18n --check alone still fails with the key pending", run(["--check"], short, "gt_bravo\n") == 1)
    r("i18n --allow-pending tolerates only the keys listed", run(both, short, "gt_alpha\n") == 1)
    r("i18n a pending key English does not define fails", run(both, short, "gt_bravo\ngt_zulu\n") == 1)
    r("i18n a line that is not a key fails", run(both, short, "gt bravo\n") == 1)
    r("i18n a key listed twice in the pending file fails", run(both, short, "gt_bravo\n# again\ngt_bravo\n") == 1)
    r("i18n with no pending file --allow-pending tolerates nothing", run(both, short, None) == 1)
    r("i18n a pending key's translation of its old English is tolerated", run(both, stale, "gt_bravo\n") == 0)
    r("i18n ... but only while it is pending", run(both, stale, None) == 1)
    r("i18n a key written twice in a language file fails",
      run(["--check"], full.replace("{gt_alpha", '{gt_alpha:"Otra",gt_alpha', 1), None) == 1)
    with io.open(ns["HTML"], "w", encoding="utf-8") as f:
        f.write(_GATE_PAGE.replace("en:{", 'en:{gt_alpha:"Old",', 1))
    r("i18n a key written twice in the English dictionary fails", run(["--check"], full, None) == 1)


def _gate_driver(read, tmp, r, kind):
    name = "release.py" if kind == "release" else "push_consoles.py"
    work = os.path.join(tmp, kind)
    os.makedirs(work)
    tool = os.path.join(work, name)
    with io.open(tool, "w", encoding="utf-8") as f:
        f.write(read(name))
    drv = os.path.join(work, "gate_driver.py")
    with io.open(drv, "w", encoding="utf-8") as f:
        f.write(_GATE_DRIVER)
    env = dict(_child_env(), PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-B", drv, kind, tool, work, ROOT], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env=env, timeout=300)
    line = [l for l in (p.stdout or "").splitlines() if l.startswith("@@GATE@@")]
    if not line:
        r("%s: the gate driver answered" % name, False, ((p.stdout or "") + (p.stderr or ""))[-200:])
        return
    d = json.loads(line[-1][len("@@GATE@@"):])
    if kind == "release":
        r("release.py names the pending file as the reason (unit)",
          d["unit_present"] is True and d["unit_absent"] == "", d)
        r("release.py refuses while i18n_pending.txt exists (before running anything)",
          d["pending_rc"] == 1 and d["pending_calls"] == [] and d["pending_said"],
          "rc=%s ran=%s" % (d["pending_rc"], d["pending_calls"][:2]))
        bad = [c for c in d["dry_calls"] if c[:2] != ["git", "rev-parse"]]
        r("release.py --dry-run packs the zip and tags, pushes and uploads nothing",
          d["dry_rc"] == 0 and d["dry_zip"] and not bad, "rc=%s zip=%s ran=%s"
          % (d["dry_rc"], d["dry_zip"], bad[:2]))
        # ... and says so: a dry run that calls itself "touches nothing" while it writes release/ and
        # packs the zip is a reason to run it somewhere it should not write.
        hlp, said = " ".join(str(d.get("help") or "").split()), " ".join(str(d.get("dry_text") or "").split())
        wrong = [p for p in ("Touches nothing", "nothing will be changed", "nothing was changed")
                 if p.lower() in (hlp + " " + said).lower()]
        r("release.py --dry-run says what it writes (release/, the zip) and that nothing is tagged, "
          "pushed or uploaded - in its help and its own output",
          d.get("help_rc") == 0 and "writes release/ and packs the zip" in hlp
          and "tags, pushes and uploads nothing" in hlp
          and "nothing was tagged, pushed or uploaded" in said and not wrong,
          "wrong: %s | help: %s" % (", ".join(wrong) or "-", hlp[-90:]))
        return
    sent = lambda k: [c for c in d[k]["calls"] if c != "consoles"]      # noqa: E731
    r("push_consoles refuses to run without --expect-version",
      d["no_flag"]["rc"] == 2 and not d["no_flag"]["calls"], d["no_flag"])
    r("push_consoles refuses an artifact built as another version",
      d["old_artifact"]["rc"] == 1 and not d["old_artifact"]["calls"], d["old_artifact"])
    r("push_consoles refuses an artifact whose server says another version",
      d["server_differs"]["rc"] == 1 and not d["server_differs"]["calls"], d["server_differs"])
    r("push_consoles refuses when the source says another version",
      d["source_differs"]["rc"] == 1 and not d["source_differs"]["calls"], d["source_differs"])
    r("push_consoles sends a matching build to both (control)",
      d["match"]["rc"] == 0 and sorted(sent("match")) == ["push_ps4 4.0.0", "push_ps5 4.0.0"], d["match"])
    r("push_consoles --only ps5 checks and sends the PS5's build only",
      d["only_ps5"]["rc"] == 0 and sent("only_ps5") == ["push_ps5 4.0.0"], d["only_ps5"])
    for rel, v in sorted(d["real"].items()):
        r("push_consoles reads both version strings of the built %s" % rel.split("/")[-1],
          bool(v["page"]) and v["alone"], v)


def deploy_gates(read=None):
    """[(label, ok, detail)] for the release and deploy gates. `read(name)` gives a tool's text (a
    perturbation run hands in a broken one)."""
    read = read or _read_tool
    res = []

    def r(label, ok, detail=""):
        res.append((label, bool(ok), str(detail)[:110]))
    tmp = tempfile.mkdtemp(prefix="pms-rc-gates-")
    try:
        for step in (lambda: _gate_i18n(read, tmp, r), lambda: _gate_driver(read, tmp, r, "release"),
                     lambda: _gate_driver(read, tmp, r, "push")):
            try:
                step()
            except Exception as e:
                r("a gate check could not run", False, repr(e))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return res


def ui_checks(h):
    """Every assertion about the SHIPPED page, given its text.

    THIS WHOLE BLOCK WAS UNREACHABLE. It sat after the `return` of _embedded_sha(), so Python
    parsed it, never ran it, and the fourteen names it reads out of `h` were simply undefined.
    None of these checks had fired since the day they were pasted here - including the one
    guarding the rule that `lane` may only be read inside isBackupTitle(), which is the exact
    regression this file was extended to catch.

    Same failure this tool has had before and in the same shape: a gate that reports nothing
    is indistinguishable from a gate that reports success. tools/lint_python.py now fails a
    build on an undefined name, which is what found it.
    """
    head("the UI's own logic, run against the shipped file")
    # These functions decide whether a game can be sent to a drive of your choosing. Gating them on
    # `lane` was what silently removed the destination picker: no live title carries lane "mount".
    for fn in ("isBackupTitle", "backupDriveOf", "ps5Destinations", "driveLabelOf"):
        rec("ui", "%s() is present" % fn, ("\nfunction %s(" % fn) in h)
    # `lane` is not a reliable backup test - no live title carries "mount" - so isBackupTitle() is
    # the ONLY place allowed to read it. Comments are stripped first, otherwise the note explaining
    # this very rule counts as a violation of it.
    code = re.sub(r"/\*.*?\*/", "", h, flags=re.S)
    code = re.sub(r"^\s*//.*$", "", code, flags=re.M)
    m = re.search(r"\nfunction isBackupTitle\(", code)
    inside = ""
    if m:
        i = code.index("{", m.end())
        depth, j = 0, i
        while j < len(code):
            if code[j] == "{":
                depth += 1
            elif code[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        inside = code[i:j + 1]
    # A GAME's lane, not a TASK's. The rule is about library entries: `lane` is absent on every
    # live title (measured: 0 of 112), so gating a game's behaviour on it silently removes the
    # control it guards. A QUEUE TASK is a different object with a different producer - the install
    # route sets "lane":"mount" on the row it creates - so tk.lane is both reliable and the right
    # thing to read, and renderQueue does exactly that.
    #
    # The first version of this counted every `lane==="mount"` in the file and so flagged the queue
    # row as a violation. It counts receivers now: anything whose object is not a task.
    hits = re.findall(r'(\w+)\.lane==="mount"', code)
    total = [r for r in hits if r not in ("tk", "t", "task")]
    inside_hits = re.findall(r'(\w+)\.lane==="mount"', inside)
    allowed = [r for r in inside_hits if r not in ("tk", "t", "task")]
    rec("ui", "only isBackupTitle() reads a GAME's lane===\"mount\"",
        len(total) > 0 and len(total) == len(allowed),
        "%d on a game (%s), %d of them inside isBackupTitle"
        % (len(total), ",".join(sorted(set(total))) or "-", len(allowed)))
    # SETTINGS IS TEN SECTIONS, ONE AT A TIME (3.99.4; the tenth, Mutant Hub, 4.0.4 CONTRACT A7): a list on a
    # wide screen and a TV, the list as the first page on a phone. Each section in the list must have its page
    # and the other way round - a list entry with no page is a dead press, a page with no entry can never be
    # reached.
    # PERTURBED (4.0.4): the Mutant Hub's list entry removed -> both lines; "hub" out of SET_SECS -> "the script knows
    #   the same ten sections"; its page renamed -> "every section in the list has its page"
    _navs = re.findall(r'class="snav" data-sec="([a-z]+)"', h)
    _secs = re.findall(r'<section class="setsec" id="sec-([a-z]+)" data-sec="\1"', h)
    rec("ui", "settings: every section in the list has its page", len(_navs) == 10 and _navs == _secs,
        "list=%s pages=%s" % (",".join(_navs), ",".join(_secs)))
    _js_secs = re.search(r'var SET_SECS=\[([^\]]*)\]', h)
    rec("ui", "settings: the script knows the same ten sections",
        bool(_js_secs) and re.findall(r'"([a-z]+)"', _js_secs.group(1)) == _navs)
    # Every setting saves itself. The old floppy-disk Save is gone and must stay gone: it applied six
    # controls while the rest applied at once, and nothing said which was which.
    rec("ui", "settings: no Save button - every control saves itself",
        'id="saveSettings"' not in h and "function setSave(" in h)
    # A SWITCH IS A SWITCH: each yes/no setting is role=switch, so a screen reader says on or off.
    for _id in ("swAutoScan", "swVerify", "swCardMenu", "swAutoStart"):
        _tag = re.search(r'<button[^>]*\bid="%s"[^>]*>' % _id, h)
        rec("ui", "settings: %s is a real switch" % _id,
            bool(_tag) and 'role="switch"' in _tag.group(0) and "aria-checked=" in _tag.group(0))
    rec("ui", "settings: the connection check is still there", 'id="diagCard"' in h and 'id="diagRun"' in h)
    # A save sends the field that changed, never the whole form - the whole form once deleted the
    # PS4 from a PC because a console's stub config had no PS4 address in it.
    rec("ui", "settings: an address is cleared only by an explicit forget",
        'patch.forget=p' in h and 'ps4_ip:(($("#setIp4")' not in h)
    rec("ui", "no title= tooltips left (the PS5 browser never shows them)",
        'title="' not in h, "%d found" % h.count('title="'))


def _js_function(h, name):
    """The body of `function name(` in the page, comments stripped. "" when absent."""
    code = re.sub(r"/\*.*?\*/", "", h, flags=re.S)
    code = re.sub(r"^\s*//.*$", "", code, flags=re.M)
    m = re.search(r"\nfunction %s\(" % re.escape(name), code)
    if not m:
        return ""
    i = code.index("{", m.end())
    depth, j = 0, i
    while j < len(code):
        if code[j] == "{":
            depth += 1
        elif code[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    return code[i:j + 1]


def _c_function(c, name):
    """The body of a C function defined at column 0. "" when absent."""
    m = re.search(r"^static\s+[\w \*]+?\b%s\s*\(" % re.escape(name), c, re.M)
    if not m:
        return ""
    i = c.index("{", m.end())
    depth, j = 0, i
    while j < len(c):
        if c[j] == "{":
            depth += 1
        elif c[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    return c[i:j + 1]


def _embedded_sha(bundle, rel):
    """(sha256, how) of one embedded file in web_bundle.h, or (None, why)."""
    m = re.search(r'/\* %s\s+\d+ bytes\s+sha256 ([0-9a-f]{64}) \*/' % re.escape(rel), bundle)
    if m:
        return m.group(1), "stamped"
    m = re.search(r'\{"%s", (\w+), (\d+)\}' % re.escape(rel), bundle)
    if not m:
        return None, "not in bundle"
    name = m.group(1)
    i = bundle.find("static const unsigned char %s[] =" % name)
    j = bundle.find("\n;", i) if i >= 0 else -1
    if i < 0 or j < 0:
        return None, "literal not found"
    data = bytes(int(o, 8) for o in re.findall(r'\\([0-7]{3})', bundle[i:j]))
    if len(data) != int(m.group(2)):
        return None, "decoded %d of %s bytes" % (len(data), m.group(2))
    return hashlib.sha256(data).hexdigest(), "decoded"

# ------------------------------------------------------------------------------------------------
# ONLINE
# ------------------------------------------------------------------------------------------------
def js_predicate_check(pc_lib, con_lib, devices):
    """Run the REAL functions out of index.html in node, against the REAL library."""
    h = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()

    def grab(name):
        m = re.search(r"\nfunction %s\(" % re.escape(name), h)
        if not m:
            return ""
        i = h.index("{", m.end())
        depth, j = 0, i
        while j < len(h):
            if h[j] == "{":
                depth += 1
            elif h[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        return h[m.start() + 1:j + 1]

    def grab_var(name):
        m = re.search(r"\nvar %s=" % re.escape(name), h)
        return h[m.start() + 1:h.index(";", m.end()) + 1] if m else ""

    js = "\n".join([
        grab_var("MOUNT_FMTS"), grab_var("PS5_DESTS"),
        grab("isBackupTitle"), grab("backupDriveOf"), grab("ps5Destinations"),
        "var state={devices:%s};" % json.dumps({"ps5": devices}),
        "var PC=%s, CON=%s;" % (json.dumps(pc_lib), json.dumps(con_lib)),
        """
var out={};
function scan(g){var b=0,miss=0,wrong=0;
  g.forEach(function(x){
    var is=isBackupTitle(x);
    if(is) b++;
    if(x.backup_path && !is) miss++;
    if(is && !x.backup_path && x.source!=="backup" && x.lane!=="mount" &&
       !(x.format&&MOUNT_FMTS[String(x.format).toLowerCase()]) &&
       !(x.base&&x.base[0]&&x.base[0].kind==="backup")) wrong++;
  });
  return {n:g.length,b:b,miss:miss,wrong:wrong};}
out.pc=scan(PC.games||[]); out.con=scan(CON.games||[]);
var all=ps5Destinations();
out.dest={known:all.length, seen:all.filter(function(d){return d.detected!==false;}).length,
          list:all.filter(function(d){return d.detected!==false;}).map(function(d){return d.id;})};
console.log(JSON.stringify(out));
""",
    ])
    f = os.path.join(ROOT, ".ready_check.js")
    io.open(f, "w", encoding="utf-8").write(js)
    try:
        p = subprocess.run(["node", f], capture_output=True, text=True, timeout=60)
        return json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 else None
    except Exception:
        return None
    finally:
        try:
            os.remove(f)
        except OSError:
            pass


def online(a):
    con = "http://%s:%d" % (a.ip, a.shop_port)
    pc = a.companion

    head("reachability")
    rec("net", "the PC companion answers", port_open("127.0.0.1", 8710), pc)
    ok, ph, _ = get(pc + "/api/health", 15)
    rec("net", "companion health", ok and isinstance(ph, dict) and ph.get("ok"),
        "v%s" % (ph or {}).get("version"))
    rec("net", "the console shop answers", port_open(a.ip, a.shop_port), con)
    ok, ch, _ = get(con + "/api/health", 15)
    rec("net", "console health", ok and isinstance(ch, dict) and ch.get("ok"),
        "v%s built %s" % ((ch or {}).get("version"), (ch or {}).get("built")))
    # None == None is true, so with neither side answering this passed while proving nothing.
    rec("net", "both sides are the same version",
        bool((ph or {}).get("version")) and (ph or {}).get("version") == (ch or {}).get("version"),
        "%s vs %s" % ((ph or {}).get("version"), (ch or {}).get("version")))
    # AND THE THIRD SIDE. This called two "both sides" while stamp_version.py stamps the PS4's own
    # SHOP_VERSION and /api/health reports it - so the one artifact nobody checked was the one this
    # project has twice caught running a build behind. Skipped, not failed, when no PS4 answers:
    # a console that is switched off is not a version mismatch.
    _, pdev, _ = get(pc + "/api/devices", 15)
    p4 = ""
    for c in ((pdev or {}).get("consoles") or []):
        if str(c.get("platform") or "").lower() == "ps4" and c.get("ip"):
            p4 = "http://%s:%d" % (c["ip"], int(c.get("shop_port") or 8710))
            break
    if p4:
        ok4, h4, _ = get(p4 + "/api/health", 10)
        _v4 = (h4 or {}).get("version")
        if not _v4:
            # A CONSOLE THAT DOES NOT ANSWER IS NOT A VERSION MISMATCH - which is what the comment
            # above already says, but the skip only covered a PS4 that was not CONFIGURED. A
            # configured one that is switched off, asleep, or holding its port open without serving
            # (an earlier instance whose accept loop has died does exactly that) was reported as
            # "None vs 3.97.0", a sentence about a version nobody read. Named for what it is, so a
            # release is not blocked by a console being off while a real mismatch still is.
            rec("net", "the PS4 payload is the same version too", True,
                "no answer from the PS4 - skipped (off, asleep, or its shop is not serving)")
        else:
            rec("net", "the PS4 payload is the same version too",
                _v4 == (ph or {}).get("version"),
                "%s vs %s" % (_v4, (ph or {}).get("version")))
    else:
        rec("net", "the PS4 payload is the same version too", True, "no PS4 answering - skipped")
    # Third-party install hosts must be absent - the whole point of our own engine.
    #
    # 9090 IS NOT ONE OF THEM AND MUST NEVER BE OPENED. That is GoldHEN's BinLoader: the jailbreak's
    # own payload loader, the only way a new build of our PS4 ELF gets loaded, and a port that stops
    # listening when something connects to it and closes again without POSTing an ELF. This check
    # used to include it, so every gate run killed the loader - and the next push failed with
    # "the loader did not take it", on a console whose config.ini still said Enabled = 1. The one
    # cure is the owner toggling it in GoldHEN's menu, which is a high price for a line of a report.
    # companion/payloads.py's module header has said "never TCP-probe a PS4's :9090" all along.
    # 1337 IS BACK, because dropping it was never explained and the other gate never stopped
    # probing it. It is etaHEN's FTP, it is harmless to connect to, and an open one is still the
    # evidence this check exists to look for. Only 9090 is special, and only because connecting to
    # it breaks something. tools/verify_console.py probes the same four.
    rec("net", "no third-party install host is listening",
        not any(port_open(a.ip, p, 1.5) for p in (12800, 9081, 1337, 9040)),
        "12800/9081/1337/9040 closed (9090 is GoldHEN's loader and is never probed)")
    dead = [k for k in (ch or {}) if k.startswith("dpi")] + \
           [k for k in (ch or {}) if k == "capabilities"]
    rec("net", "health carries no purged etaHEN/DPI fields", not dead, ", ".join(dead) or "clean")

    head("the library, and what it says about each game")
    ok, pl, _ = get(pc + "/api/library", 60)
    ok2, cl, _ = get(con + "/api/library", 60)
    rec("lib", "both servers return a library",
        ok and ok2 and isinstance(pl, dict) and isinstance(cl, dict),
        "PC=%d CON=%d titles" % (len((pl or {}).get("games", [])), len((cl or {}).get("games", []))))
    backs = [g for g in (pl or {}).get("games", []) if g.get("backup_path")]
    rec("lib", "backups carry movable + local_path (else Move is hidden)",
        bool(backs) and all(g.get("movable") and g.get("local_path") for g in backs),
        "%d of %d" % (sum(1 for g in backs if g.get("movable") and g.get("local_path")), len(backs)))

    ok, dv, _ = get(con + "/api/devices", 20)
    devices = (dv or {}).get("ps5", [])
    res = js_predicate_check(pl or {}, cl or {}, devices)
    if res is None:
        rec("lib", "UI predicate replayed over the live library", False, "node did not run")
    else:
        rec("lib", "every backup is recognised as one (PC)",
            res["pc"]["miss"] == 0, "%d backups, %d missed" % (res["pc"]["b"], res["pc"]["miss"]))
        rec("lib", "every backup is recognised as one (console)",
            res["con"]["miss"] == 0, "%d backups, %d missed" % (res["con"]["b"], res["con"]["miss"]))
        rec("lib", "no PS4 package is mistaken for a backup",
            res["pc"]["wrong"] == 0 and res["con"]["wrong"] == 0)
        rec("lib", "the drive picker offers only connected storage",
            0 < res["dest"]["seen"] < res["dest"]["known"],
            "%d of %d offered: %s" % (res["dest"]["seen"], res["dest"]["known"],
                                      ", ".join(res["dest"]["list"])))

    head("controls that must work from BOTH servers")
    for name, base in (("console", con), ("PC", pc)):
        # IMPOSSIBLE_TID, never a real-looking id: this route deletes for real.
        ok, r, _ = get(base + "/api/game/delete", 30, {"title_id": IMPOSSIBLE_TID})
        rec("both", "%s: delete answers 'nothing to delete' for %s" % (name, IMPOSSIBLE_TID),
            ok and isinstance(r, dict) and r.get("already_gone") is True
            and r.get("deleted") is not True)
        ok, r, _ = get(base + "/api/game/delete", 30, {})
        rec("both", "%s: delete refuses with a reason when no id is sent" % name,
            ok and isinstance(r, dict) and r.get("ok") is False and "title id" in str(r.get("error", "")))
        ok, r, _ = get(base + "/api/move/status", 20)
        rec("both", "%s: move status is served" % name,
            ok and isinstance(r, dict) and "active" in r)
    ok, r, _ = get(con + "/api/queue/console-local/dismiss", 20, {})
    rec("both", "console: the queue X is implemented",
        ok and isinstance(r, dict) and r.get("ok") is True)
    ok, r, _ = get(con + "/api/queue/console-local/retry", 20, {})
    rec("both", "console: the queue Retry is implemented",
        ok and isinstance(r, dict) and "not supported on console" not in json.dumps(r))

    head("the file API writes and deletes for real (never in a watch folder)")
    # THIS USED TO WRITE A 4 KB .ffpfsc INTO /mnt/ext1/homebrew. ShadowMount mounts whatever
    # appears in a watch folder the instant it appears, and a zero-filled file named like a
    # compressed PFS container is precisely the half-written container that has crashed this
    # console before; the .part-then-rename only narrowed the window, because once renamed it was
    # a complete-but-garbage container until the delete landed. So the probe now lives in the
    # shop's own folder, which no scanner reads, and goes through OUR file API - the same
    # /api/fs/write and /api/fs/delete every deploy and cleanup in this project relies on. What
    # this proves: a write lands with the right byte count, stat sees it, delete removes it. The
    # delete-by-title lane is covered above with an id no console can carry.
    if not a.test_delete:
        rec("delete", "file API round trip (skipped - pass --test-delete)", True,
            "writes 4 KB under %s and removes it" % PROBE_DIR)
        return _after_delete(a, con, pc, ph)
    probe = PROBE_DIR + "/ready-check.bin"
    try:
        url = con + "/api/fs/write?path=" + urllib.parse.quote(probe, safe="")
        req = urllib.request.Request(url, data=b"\0" * 4096, method="POST",
                                     headers={"Content-Type": "application/octet-stream",
                                              "Content-Length": "4096"})
        with urllib.request.urlopen(req, timeout=30) as r:
            wr = json.loads(r.read().decode("utf-8", "replace"))
        rec("delete", "our file API accepted a 4 KB write in %s" % PROBE_DIR,
            isinstance(wr, dict) and wr.get("ok") is True, json.dumps(wr)[:60])
        ok, st, _ = get(con + "/api/fs/stat?path=" + urllib.parse.quote(probe, safe=""), 20)
        rec("delete", "stat sees exactly what was written",
            ok and isinstance(st, dict) and st.get("size") == 4096, "size=%s" % (st or {}).get("size"))
        ok, d, _ = get(con + "/api/fs/delete?path=" + urllib.parse.quote(probe, safe=""), 30)
        rec("delete", "delete answers ok", ok and isinstance(d, dict) and d.get("ok") is True)
        ok2, gone, _ = get(con + "/api/fs/stat?path=" + urllib.parse.quote(probe, safe=""), 20)
        still = _still_there(gone)
        if still:
            # once more before calling it a failure - the first stat can race the unlink
            time.sleep(1)
            get(con + "/api/fs/delete?path=" + urllib.parse.quote(probe, safe=""), 30)
            ok2, gone, _ = get(con + "/api/fs/stat?path=" + urllib.parse.quote(probe, safe=""), 20)
            still = _still_there(gone)
        rec("delete", "the probe is really gone", not still)
    except Exception as e:
        rec("delete", "file API round trip", False, repr(e)[:60])

    return _after_delete(a, con, pc, ph)


def _after_delete(a, con, pc, ph):
    """Everything that follows the delete test. Split out so the skip path above can jump here
    without duplicating it."""
    head("the install lane")
    ok, ss, _ = get(con + "/api/engine/spawn-status", 15)
    rec("install", "no install is stuck in flight",
        ok and isinstance(ss, dict) and not ss.get("busy"),
        "busy_for=%ss" % (ss or {}).get("busy_for"))
    ok, fl, _ = get(con + "/api/fs/list?path=" + urllib.parse.quote("/data/pkg-mutant-shop", safe=""), 20)
    names = [e.get("name") for e in (fl or {}).get("entries", [])]
    # The auto-clean removes both handover files after every install. Either one still sitting
    # here means the last install did not finish cleanly.
    rec("install", "the handover files are cleaned up",
        "installer-req.txt" not in names and "installer-res.json" not in names,
        ", ".join(n for n in names if n.startswith("installer")) or "clean")
    ok, fl, _ = get(con + "/api/fs/list?path=" + urllib.parse.quote("/data/pkg-mutant-shop/payloads", safe=""), 20)
    inst = next((e for e in (fl or {}).get("entries", []) if e.get("name") == "pms-installer.elf"), None)
    rec("install", "our installer is on the console", bool(inst and inst.get("size")),
        "%s bytes" % (inst or {}).get("size"))

    if a.route:
        head("does a chosen drive really receive the file?")
        # The fetch lane, which is what puts a PS5 backup on the drive you picked. OPT-IN: it
        # copies a real package over the LAN into a homebrew folder on every run, and a 227 MB
        # probe was once left behind there. The SMALLEST .pkg in the library is used, under a
        # throwaway .bin name ShadowMount ignores, so no game is touched.
        ok, lib, _ = get(pc + "/api/library", 60)
        key, best = None, None
        for g in (lib or {}).get("games", []):
            b = (g.get("base") or [None])[0] or {}
            sz = b.get("size") or 0
            if b.get("install_key", "").lower().endswith(".pkg") and 0 < sz < 300e6 \
                    and (best is None or sz < best):
                key, best = b["install_key"], sz
        if not key:
            rec("route", "a small package to test with", False, "none found in the library")
        else:
            # The URL is fetched BY THE CONSOLE. Loopback is the console itself, and 0x80B22404
            # from there reads as a broken fetch lane when it is only a wrong address. Refuse it,
            # the way verify_console does, rather than "fall back" to it.
            lan = (ph or {}).get("lan_ip") or _route_ip(a.ip)
            if lan in ("127.0.0.1", "localhost", "::1", "0.0.0.0", ""):
                rec("route", "a source address the console can reach", False,
                    "only loopback is known for this PC - the console cannot fetch from that")
                return
            cport = urllib.parse.urlsplit(pc).port or 8710
            src = "http://%s:%d/library/%s" % (lan, cport, key)
            dest = "/mnt/%s/homebrew" % a.route_drive if a.route_drive != "internal" else "/data/homebrew"
            q = ("/api/engine/fetch?url=" + urllib.parse.quote(src, safe="") +
                 "&dest=" + urllib.parse.quote(dest, safe="") +
                 "&name=" + urllib.parse.quote("ZZ-ready-check.bin", safe=""))
            ok, r, _ = get(con + q, 120)
            started = ok and isinstance(r, dict) and r.get("ok")
            rec("route", "the console accepted a transfer to %s" % a.route_drive, started,
                (r or {}).get("path", "")[:52])
            if started:
                landed = False
                for _ in range(40):
                    time.sleep(3)
                    ok, j, _ = get(con + "/api/engine/job", 15)
                    if ok and isinstance(j, dict) and j.get("state") == "done":
                        landed = True
                        break
                    if ok and isinstance(j, dict) and j.get("error"):
                        break
                rec("route", "it finished", landed)
                # OUR OWN file API, not FTP. ftpsrv is a separate payload the user may simply not
                # have loaded - it was not, on this run - and then a passing transfer was reported
                # as a failure and its 227 MB probe was left behind because the cleanup needed FTP
                # too. The shop is by definition running, or none of this test could have got here.
                probe = dest + "/ZZ-ready-check.bin"
                ok, st, _ = get(con + "/api/fs/stat?path=" + urllib.parse.quote(probe, safe=""), 30)
                sz = (st or {}).get("size") if isinstance(st, dict) else None
                rec("route", "the file is on %s, not somewhere else" % a.route_drive,
                    bool(sz), "%s bytes in %s" % (sz, dest))
                get(con + "/api/fs/delete?path=" + urllib.parse.quote(probe, safe=""), 30)
                ok2, gone, _ = get(con + "/api/fs/stat?path=" + urllib.parse.quote(probe, safe=""), 20)
                if _still_there(gone):
                    # once more: hundreds of MB left in a homebrew folder is worth a second try
                    time.sleep(2)
                    get(con + "/api/fs/delete?path=" + urllib.parse.quote(probe, safe=""), 30)
                    ok2, gone, _ = get(con + "/api/fs/stat?path=" + urllib.parse.quote(probe, safe=""), 20)
                rec("route", "the probe cleaned itself up",
                    not _still_there(gone),
                    "" if not _still_there(gone)
                    else "STILL THERE: remove %s by hand" % probe)


def _still_there(st):
    """A /api/fs/stat answer that says the file is still there. 3.99.4 answers a missing file
    with 200 {"ok":true,"exists":false}; an older console answered ok:false. Reading only "ok"
    turned every successful delete into a red line on a 3.99.4 console."""
    return isinstance(st, dict) and bool(st.get("ok")) and st.get("exists", True) is not False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ip", default=None, help="PS5 address (default: from config.json)")
    ap.add_argument("--shop-port", type=int, default=8710)
    ap.add_argument("--ftp-port", type=int, default=2121)
    ap.add_argument("--companion", default="http://127.0.0.1:8710")
    ap.add_argument("--wait", type=int, default=180, help="seconds to wait for the console")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--route", action="store_true",
                    help="run the transfer test (copies the smallest library .pkg to "
                         "--route-drive under a throwaway name, then removes it). OFF by default.")
    ap.add_argument("--no-route", action="store_true", help=argparse.SUPPRESS)  # the old default; kept so old notes still parse
    ap.add_argument("--route-drive", default="usb0")
    ap.add_argument("--test-delete", action="store_true",
                    help="prove our file API writes and deletes for real: a 4 KB probe under "
                         "%s (the shop's own folder - never a ShadowMount watch folder)." % PROBE_DIR)
    a = ap.parse_args()

    if not a.ip and not a.offline:
        a.ip, src = console_ip_from_config()
        if a.ip:
            print("console address %s from %s" % (a.ip, src))
        else:
            # Never a guessed address. 10.0.0.99 used to be the silent default, so a PC with no
            # config would measure whatever answered there.
            raise SystemExit("no --ip, and no console address in any of:\n  "
                             + "\n  ".join(config_candidates()) + "\n(pass --offline for the PC-only checks)")

    print("%sPKG MUTANT SHOP - ready check%s   console %s   companion %s"
          % (B, X, a.ip or "(offline)", a.companion))
    safe = offline()

    if not a.offline and safe:
        # NETWORK, GET ONLY, SO NOT IN --offline: every catalogue marker is still in its project's
        # newest release, so a release is never refused as "not this project" again (the PS5
        # Linux loader and PS4Mount 0.7.0 were, in 3.99.4). It needs GitHub, not a console.
        head("the catalogue against today's releases (GitHub, GET only)")
        ok, tail = run_tool("test_marker_drift.py")
        rec("build", "test_marker_drift.py", ok, tail)

    if a.offline or not safe:
        pass
    else:
        if not port_open(a.ip, a.shop_port, 2.0):
            print("\n%swaiting up to %ds for the shop on %s:%d ...%s"
                  % (Y, a.wait, a.ip, a.shop_port, X))
            t0 = time.time()
            while time.time() - t0 < a.wait and not port_open(a.ip, a.shop_port, 2.0):
                time.sleep(5)
        if port_open(a.ip, a.shop_port, 2.0):
            online(a)
        else:
            print("\n%sThe console never answered. Load PKG-MUTANT-SHOP.elf from Payload Manager,"
                  "\nthen run this again. Everything above is the PC-side result.%s" % (Y, X))

    print("\n%s== result ==%s" % (B, X))
    if FAILED:
        print("  %d checks, %s%d failed%s" % (CHECKS[0], R, len(FAILED), X))
        for f in FAILED:
            print("   %s-%s %s" % (R, X, f))
    else:
        print("  %d checks, %sall passed%s" % (CHECKS[0], G, X))
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
