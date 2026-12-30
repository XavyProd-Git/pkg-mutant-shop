# -*- coding: utf-8 -*-
"""Gate: the companion's side of the 4.0.0 folders and drives (CONTRACT C3-C6) - companion/server.py.

companion/pcfolders.py answers where things are (tools/test_pc_folders.py pins it); this gate pins how
the companion USES those answers, in-process and on temporary folders only (never the user's
folders, never a console):

  config    DEFAULT_CONFIG names no folder (library.local_paths [], main_root "", drives {}), payloads
            is a section of its own and coerce_config repairs it; a 3.99.5 config loads with no
            repair line; LIBRARY_ROOT follows the drive that holds 3.99.5's folder (main_drive), not
            %SystemDrive% (a child process where the two differ).
  roots     Library.scan walks pcfolders.library_roots over the cached drive list: main-drive keys
            are 3.99.5's, another drive's PMSDRV-<serial>-<name>; the same game on two drives is
            ONE item with `copies` (registered, servable), two copies on one drive stay two items;
            an item on another drive says which; a drive 3.99.5 never walked gets no old-name alias;
            a drive unplugged changes no remaining key and a copy elsewhere becomes the item.
  keys      against 3.99.5's own Library (git 8401f8a): a library over several drives whose config
            lists other drives' folders before and between main-drive ones - every 3.99.5 URL leads
            to the file 3.99.5 served (main-drive keys equal, other drives through their aliases);
            an alias already recorded is never re-pointed; a name the registry holds gets no alias;
            the fold keeps the C4.4 order whatever order the config lists the drives in. An unplug
            changes no remaining key's target: a listed folder not walked keeps its 3.99.5 names
            (keys-3995.json, also after a restart) and no old name is recorded after it while it is
            missing; a nested listed folder is not missing; a folder the migration moved while the
            config still names its old place keeps its names (the journal's move). A URL never changes
            its file while it can be in use: another drive's listed folder takes 3.99.5 names only for
            the files its record holds (also one that held nothing, also while it is unplugged, also
            the last listed one), so an add, a rename or a delete there never moves a main-drive key;
            a key a queue job holds (running, submitted, stalled) or that was served in the last 60 s
            keeps its file across a rescan - a game folder, another drive's key too - while an old
            name the registry now gives to another file, or a homebrew's serve key, is never held (the
            newcomer takes the next free name, and the watch thread rescans once a held key is idle);
            a main-drive folder gone during a walk keeps its record.
  walk      the renamer and the scan walk a Mutant Shop root as pcfolders.walk_root does: its
            Homebrews (a homebrew package rule 3 would rename) is never walked as games - nor a
            Mutant Shop or 3.99.5 payload folder met inside a library folder that is a drive root.
  serve     C4.8: a read that fails flags the root and returns (no exception escapes); a console
            closing its end (ConnectionAbortedError on the write) is never taken for an unplug;
            a failed job whose drive left the bitmask names it; a stream counts as running from its
            first byte to its last.
  identity  Queue._run: a key that now names another file fails the job before anything is served;
            case, a \\\\?\\ prefix, a renamed file (alias), a folder the migration moved and a drive
            back under another letter never fail a good one.
  routes    GET /api/pc/storage from the caches (no probe, no roots asked inline, no disk measured);
            POST /api/pc/drives (the main drive cannot be switched off; the cached view and the
            library follow at once, also with Watch this folder off), /api/pc/drives/folder (a
            listed fixed/removable drive only; the new folder is listed at once), /api/pc/organize
            (409 while a transfer holds a file under a folder it would move); /api/library/prepare
            ignores a body root; /api/open-folder opens one folder; /api/health, /api/devices (pc
            in its 3.99.5 shape from the drive cache, pc_drives, each console device's fs) and
            /api/sources carry the cached roots; federation and peer storage shapes; the banner.
  copy      every destination of a copy from another PC is pcfolders.copy_dest (the transfer route,
            the peer-mount fallback, the peer backup) and the pc-copy lane asks it when it runs -
            3.99.5's games folder while the main drive's move waits.
  folders   ensure_all_folders makes the main tree and the payload layout only - a configured
            custom folder is scanned, never created; _adopt_library_root adds nothing to the config.
  migrate   main()'s migration, on a fake system drive inside the temporary folder: the C3 order
            (migrate -> downgrade-safe config -> save -> hashes (and aliases) -> journal), a restart
            that changes nothing, nothing at all without may_migrate(); another drive's folders moved
            from the watch thread, never under a transfer (a job by path or by key, a serve in the
            last 60 s - the previous run's included - or one still running), never the main drive,
            again once switched back on; the app's own paths kept out; Finish moving moves the live
            hash cache and probes no drive; a start cut short is repaired; one mover at a time;
            main() calls it after the single-instance guard and before anything reads a folder.
  watch     one tick of the library watch thread: DRIVES.tick() every tick, a changed set of roots
            or a flagged root rescans at once, a removable root walked every third tick, a key the
            last scan held in use rescans once it is idle.
  payloads  C5: another drive's payload folder read through the drive cache - in the running server
            through its cached roots; while the payloads wait in their 3.99.5 folder the main Mutant
            Shop's Game Mods is read too - looked at on every look, so a mod just written is listed
            at once - and a game's mod is written there (never a Game Mods folder inside the 3.99.5
            folder), or refused with the Finish moving sentence while the main drive's move itself
            waits (nothing made under the new name); the panel's paths are relative to the item's
            own folder, its notes written in the main one.

    python tools/test_pc_folders_server.py              every group
    python tools/test_pc_folders_server.py --perturb    break each behaviour in an in-memory copy of
                                                        server.py (or pcfolders.py / payloads.py) and
                                                        require its checks to go red
    python tools/test_pc_folders_server.py --texts      only: does every perturbation text match once
"""
# PERTURBED: payloads is not a config section (coerce_config leaves a null one) -> config: a null payloads section is repaired by coerce_config
# PERTURBED: the default library names LIBRARY_ROOT again -> config: the default config names no folder (local_paths [], main_root "", drives {}) and has a payloads section
# PERTURBED: the default config has no payloads section -> config: a 3.99.5 config (no payloads) loads with a payloads section and no repair line, its folders kept
# PERTURBED: LIBRARY_ROOT follows %SystemDrive% (system_drive) -> config: LIBRARY_ROOT follows the drive that holds 3.99.5's folder (main_drive), not %SystemDrive%
# PERTURBED: main-drive keys lower-cased -> roots: the main drive's keys are 3.99.5's (quote(basename), .1 on a collision on one drive)
# PERTURBED: every root's keys plain (no drive namespace) -> roots: a file on another drive is keyed PMSDRV-<serial>-<name>
# PERTURBED: copies on two drives not folded -> roots: the same game on two drives is ONE item; the other drive's copy is in its copies, registered and servable
# PERTURBED: copies on one drive folded too -> roots: two copies on ONE drive stay two items, as 3.99.5 listed them
# PERTURBED: an item on another drive does not say which drive -> roots: an item on another drive says which (drive, drive_label); a main-drive item does not
# PERTURBED: every root shares 3.99.5's namespace (a drive it never walked too) -> roots: a drive 3.99.5 never walked (found by discovery, not in the config) gets no old-name alias; a main-drive name stays its key
# PERTURBED: the scan never caches its roots for the requests -> roots: the scan caches its roots for the requests (main, then each drive by type and letter)
# PERTURBED: the scan walks the roots it cached last time -> roots: a drive unplugged changes no remaining key's file, and a game's copy on another drive becomes the item
# PERTURBED: the plain key of another drive's file not aliased -> keys: every 3.99.5 URL of a library over several drives leads to the file 3.99.5 served (main-drive keys equal, other drives through their aliases)
# PERTURBED: the roots registered in the C4.4 order (3.99.5's order ignored) -> keys: every 3.99.5 URL of a library over several drives leads to the file 3.99.5 served (main-drive keys equal, other drives through their aliases)
# PERTURBED: main-drive keys numbered without 3.99.5's namespace -> keys: every 3.99.5 URL of a library over several drives leads to the file 3.99.5 served (main-drive keys equal, other drives through their aliases)
# PERTURBED: AliasStore.ensure re-points an alias already recorded -> keys: an alias already recorded (a renamed file's) survives a scan
# PERTURBED: an old name the registry holds aliased anyway -> keys: a name the registry holds (a homebrew's serve key) gets no alias
# PERTURBED: the fold takes 3.99.5's order -> keys: the same game in two drives' folders folds in the C4.4 order also when the config lists them the other way
# PERTURBED: a listed folder not walked now gives its names away (nothing replayed) -> keys: a drive unplugged changes no remaining key's target - its folder keeps its 3.99.5 names (also after a restart), its own old URL answers nothing, no alias is added; plugged back in, every URL is what it was
# PERTURBED: the scan remembers no file of a listed folder -> keys: a drive unplugged changes no remaining key's target (...)
# PERTURBED: what each listed folder held never recorded -> keys: a drive unplugged changes no remaining key's target (...)
# PERTURBED: the record of what each listed folder held never read back (a restart forgets it) -> keys: a drive unplugged changes no remaining key's target (...)
# PERTURBED: old names recorded while a listed folder before them is missing -> keys: a listed folder missing since before the first scan (nothing recorded of it) - no old name of a file listed after it is recorded
# PERTURBED: a listed folder inside a walked one taken for a missing one -> keys: a listed folder inside a walked one is no missing folder - the old names after it are recorded
# PERTURBED: the last listed folder recorded too -> keys: what the listed folders held is recorded only where a later one depends on it (none for the last one)
# PERTURBED: a folder pulled out during the walk recorded with what that walk saw -> keys: a main-drive listed folder gone during a scan keeps the record of its last whole walk, no old name is recorded from that scan (...) - RETARGETED 4.0.0: another drive's recorded folder keeps its names by its record now (a library URL never changes its file while it can be in use), so its own pulled-out check stays green here; a main-drive folder is the case this guards
# PERTURBED: old names recorded by a scan a listed folder left during -> keys: a main-drive listed folder gone during a scan keeps the record of its last whole walk (...) - RETARGETED 4.0.0, as above
# PERTURBED: a folder the migration moved ranked by the config's old path only -> keys: a folder the migration moved while the config still names its old place keeps its 3.99.5 names (ranked by the journal's move)
# PERTURBED: the renamer walks a Mutant Shop root's payload tree (prune_reserved False) -> walk: the renamer leaves a homebrew package under Mutant Shop\Homebrews alone
# PERTURBED: the renamer renames nothing -> walk: ...while it renames a game of the same root (rule 3, the control)
# PERTURBED: the scan walks a Mutant Shop root's payload tree (prune_reserved False) -> walk: the scan lists no homebrew package of a Mutant Shop root as a game
# PERTURBED: the fingerprint walks a Mutant Shop root's payload tree -> walk: the folder watcher's fingerprint skips it too
# PERTURBED: walk_root enters a Mutant Shop's payload side and a 3.99.5 payload folder below its root -> walk: a library folder that holds the Mutant Shop folder (a drive root) never walks its payload side nor a 3.99.5 payload folder - not the scan, the renamer or the fingerprint
# PERTURBED: a read error escapes the serve loop -> serve: a read that fails flags its root and nothing escapes
# PERTURBED: every OSError of the serve loop taken for an unplug -> serve: a console closing its end (ConnectionAbortedError on the write) flags nothing
# PERTURBED: a failed job never names the drive that left -> serve: a failed job whose drive left the bitmask says so, and what to do
# PERTURBED: a serve noted only, never counted as running -> serve: a stream counts as running from its first byte to its last (the served log)
# PERTURBED: the key-to-path check compares the raw strings -> identity: case and a \\?\ prefix never fail a good job
# PERTURBED: the key-to-path check removed -> identity: a key that now names another file fails the job before anything is served
# PERTURBED: a renamed file fails a good job -> identity: a file renamed since it was queued (an alias) is taken at its new name
# PERTURBED: an alias that names another file is taken while the queued file is still there -> identity: an alias that names another file while the queued one is still there fails the job
# PERTURBED: a folder the migration moved fails a good job -> identity: a job queued before Finish moving is taken at the moved file's new place
# PERTURBED: a drive back under another letter fails a good job -> identity: a drive plugged back in under another letter keeps its jobs (same serial in the key, same path below the drive)
# PERTURBED: a drive key taken at any path of another letter -> identity: ...but a drive key whose path below the drive differs still fails
# PERTURBED: /api/pc/storage asks pcfolders for the roots inline -> routes: no request asks pcfolders for the roots, probes a drive or measures a disk
# PERTURBED: the /api/devices pc list measures a disk again -> routes: no request asks pcfolders for the roots, probes a drive or measures a disk
# PERTURBED: cached_drives_view drops the titles per drive -> routes: GET /api/pc/storage says the folders and drives (C6), titles per drive
# PERTURBED: /api/devices drops a console device's fs -> routes: /api/devices passes each console device's fs through ("" when it names none)
# PERTURBED: /api/devices without pc_drives -> routes: /api/devices keeps pc in its 3.99.5 shape (from the drive cache) and adds pc_drives
# PERTURBED: /api/sources names the config's local_paths -> routes: /api/sources and /api/devices name the walked roots (strings, the 3.99.5 shape) and the Root objects
# PERTURBED: /api/health library_paths back to the config's local_paths -> routes: /api/health's library_paths come from the same cache (no folder statted)
# PERTURBED: the payload roots never read another drive (empty drive list) -> routes: /api/pc/storage's payload roots list another drive's payload folder (the scan's cache)
# PERTURBED: /api/pc/drives keeps the choice by letter -> routes: POST /api/pc/drives keeps the choice by volume serial in library.drives and wakes the watch thread
# PERTURBED: POST /api/pc/drives never wakes the watch thread -> routes: POST /api/pc/drives keeps the choice by volume serial in library.drives and wakes the watch thread
# PERTURBED: the main drive can be switched off -> routes: POST /api/pc/drives refuses switching the main drive off (400), the config unchanged
# PERTURBED: POST /api/pc/drives answers before the cached view follows -> routes: GET /api/pc/storage right after POST /api/pc/drives says the new choice (no watch tick between)
# PERTURBED: Watch this folder off stops every rescan -> routes: a drive switched off leaves the library at the next watch tick, also with Watch this folder off
# PERTURBED: POST /api/pc/drives asks no rescan -> routes: a drive switched off leaves the library at the next watch tick, also with Watch this folder off
# PERTURBED: /api/pc/drives/folder makes Mutant Shop without its Games folder -> routes: /api/pc/drives/folder makes <X:>\\Mutant Shop\\Games\\PS4|PS5 on a listed drive
# PERTURBED: /api/pc/drives/folder leaves the drive cache as it was -> routes: GET /api/pc/storage right after /api/pc/drives/folder lists the new folder (no probe between)
# PERTURBED: /api/pc/drives/folder makes a folder on a drive nobody listed -> routes: /api/pc/drives/folder refuses a drive discovery did not list, and a network drive
# PERTURBED: /api/library/prepare honours a body root -> routes: /api/library/prepare ignores a body root and makes the main tree
# PERTURBED: /api/open-folder opens the games folder for everything -> routes: /api/open-folder opens the main folder, or the games folder when asked
# PERTURBED: federation_self.storage without drives -> routes: federation_self.storage keeps free/total at the top (what 3.99.5 reads) and adds a drives list
# PERTURBED: build_storage trusts a peer's storage block -> routes: build_storage reads a 3.99.5 peer, a 4.0.0 peer and malformed ones (never a failed /api/storage)
# PERTURBED: the banner sends an empty library to local_paths again -> routes: the start-up banner tells an empty library where its games go
# PERTURBED: /api/transfer back to 3.99.5's LIBRARY_ROOT -> copy: /api/transfer queues the copy into copy_dest (<games root>\PS5)
# PERTURBED: the pc-copy lane copies where it was queued -> copy: the pc-copy lane asks copy_dest when it runs (a job queued before the folders moved lands in the new place)
# PERTURBED: the peer backup copies into LIBRARY_ROOT again -> copy: the transfer route, the peer-mount fallback, the peer backup and the pc-copy lane all ask pcfolders.copy_dest (and nothing builds a copy destination from LIBRARY_ROOT)
# PERTURBED: copy_dest makes the new folder while the move waits -> copy: while the main drive's move waits, a copy lands in 3.99.5's games folder and nothing is made under the new name
# PERTURBED: ensure_all_folders creates a configured custom folder -> folders: ensure_all_folders makes the main tree and the payload layout, never a configured custom folder
# PERTURBED: _adopt_library_root puts LIBRARY_ROOT into local_paths again -> folders: _adopt_library_root adds nothing to the config and makes the main tree
# PERTURBED: migrate_main_drive without its own may_migrate() gate (pcfolders' gate left in place) -> migrate: without may_migrate() nothing moves (a test that did not ask, a source run)
# PERTURBED: /api/library/prepare says nothing about a move that waits -> migrate: while the move waits, /api/library/prepare makes nothing under the new name and says what to do
# PERTURBED: the journal written before the config -> migrate: the main drive moves in the C3 order - migrate, then the downgrade-safe config, its save, the hashes, the journal
# PERTURBED: the config not saved after the move -> migrate: the config is downgrade-safe after the move and saved (local_paths, payloads.root, config_rev 2)
# PERTURBED: the hash cache does not follow the move -> migrate: hashes.json follows the moved files
# PERTURBED: aliases do not follow the move -> migrate: an alias that named a moved file names it at its new place
# PERTURBED: the journal written on every start -> migrate: a restart changes nothing - no save, no hash rewrite, no journal write, the drive as it was
# PERTURBED: another drive moved under a transfer -> migrate: another drive's folders wait while a job holds a file there, then move from the watch thread
# PERTURBED: another drive's move asked only when the drive list changes -> migrate: another drive's folders wait while a job holds a file there, then move from the watch thread
# PERTURBED: a job that names its file by key only is not seen -> migrate: a job that names its file only by library key holds another drive's move, and Finish moving answers 409
# PERTURBED: a serve in the last 60 s is not seen -> migrate: a serve in the last 60 s holds another drive's move and Finish moving (409) - also one the previous run recorded in served.json
# PERTURBED: served.json of the previous run never read -> migrate: a serve in the last 60 s holds another drive's move and Finish moving (409) - also one the previous run recorded in served.json
# PERTURBED: a stream still running is not seen -> migrate: a stream still running (started over a minute ago) holds Finish moving (409); ended, the move goes
# PERTURBED: Finish moving rewrites hashes.json only, not the live cache -> migrate: Finish moving moves the live hash cache with the files and saves it - no stale write-back, no re-hash
# PERTURBED: Finish moving probes the drives inside the request -> migrate: Finish moving leaves the drive probe to the watch thread (no probe inside the request)
# PERTURBED: the main drive migrated from the watch thread as another drive -> migrate: the main drive is never moved from the watch thread as another drive
# PERTURBED: the off switch not in another drive's retry signature -> migrate: a drive switched off and on again is moved at the next tick
# PERTURBED: migrate_main_drive keeps nothing out -> migrate: the main drive's move keeps the app's own folder and config out (HERE, CONFIG_PATH)
# PERTURBED: the steps a cut-short start left "already" feed no rewrite -> migrate: a start cut short between the rename and the rewrites is repaired - hashes and aliases follow, once
# PERTURBED: two processes move at once (no named mutex) -> migrate: two copies of the app started together move the folders one at a time
# PERTURBED: /api/pc/organize ignores a running transfer -> routes: /api/pc/organize refuses (409) while a job holds a file under a folder it would move
# PERTURBED: main() makes the main tree BEFORE it moves the folders -> migrate: main() moves the main drive right after the single-instance guard, before anything reads or makes a folder and before the HTTP server
# PERTURBED: the watch thread never ticks the drive list -> watch: DRIVES.tick() runs on every tick
# PERTURBED: a changed set of roots waits for the fingerprint -> watch: a drive plugged in (a changed set of roots) rescans at once, without the settle wait
# PERTURBED: removable roots walked on every tick -> watch: a root on a removable drive is walked every third tick
# PERTURBED: the watch tick ignores a flagged root -> watch: a root a serve found unreadable re-reads the drives and rescans at once
# PERTURBED: the main Mutant Shop's Game Mods not listed while the payloads wait -> payloads: while the payloads wait in their 3.99.5 folder, the main Mutant Shop's Game Mods is read
# PERTURBED: payload_roots leaves every other drive out -> payloads: another drive's payload folder is read through the drive cache (C5)
# PERTURBED: the payload panel asks pcfolders for the roots in the request -> payloads: in the running server the panel reads other drives' folders from its cached roots - no folder statted in the request
# PERTURBED: main() never hands the panel its cached roots -> payloads: in the running server the panel reads other drives' folders from its cached roots - no folder statted in the request
# PERTURBED: the payload panel's path relative to the main folder -> payloads: an item on another drive is named by its path in its own folder
# PERTURBED: the Update lane's note written beside the item (another drive's folder) -> payloads: its notes are written in the main folder (write_folder) at every note site, never beside a copy on another drive
# PERTURBED: a game's mod written into the 3.99.5 payload folder while the payloads wait -> payloads: while the payloads wait, a game's mod is written in the main Mutant Shop (Get, Update, notes) - never a Game Mods folder inside the 3.99.5 folder, whose move goes on
# PERTURBED: the main Mutant Shop taken for a read-only folder -> payloads: while the payloads wait, a game's mod is written in the main Mutant Shop (Get, Update, notes) - never a Game Mods folder inside the 3.99.5 folder, whose move goes on
# PERTURBED: a game's mod makes the main Mutant Shop while the main drive's move waits -> payloads: while the main drive's move waits, a game's mod is refused with the Finish moving sentence (Get, Update, a carried file, an archive) and nothing is made under the new name - the plan stays the two renames
# PERTURBED: main_move_waits never says the move waits -> payloads: while the main drive's move waits, a game's mod is refused (...)
# PERTURBED: download_asset goes on with nowhere to write -> payloads: while the main drive's move waits, a game's mod is refused (...)
# PERTURBED: seed_bundled goes on with nowhere to write -> payloads: while the main drive's move waits, a game's mod is refused (...)
# PERTURBED: unpack_zip says there is no place while the main move waits -> payloads: while the main drive's move waits, a game's mod is refused (...)
# PERTURBED: the panel takes the main Mutant Shop from the cache (listed only at the next watch tick) -> payloads: a game's mod written into a new Game Mods folder of the main Mutant Shop is in the catalogue at once (the main drive's folder looked at on every look, not only at the next watch tick)
# PERTURBED: a file copied onto another drive later takes a 3.99.5 name (another drive's record not kept to) -> keys: a file added on another drive's listed folder (before a main-drive one) never re-points a main-drive URL - during a serve of it and at rest - and gets its drive key only, no old name; keys: a rename or a delete on another drive moves no main-drive key
# PERTURBED: a key in use renumbered like any other (nothing put first) -> keys: a same-named file added earlier on the main drive during a serve - the served URLs keep their files, the newcomer takes the next free name; idle again, the 3.99.5 order; keys: a key a queue job holds keeps its file across a rescan
# PERTURBED: a served old name (an alias) not held -> keys: a same-named file added earlier on the main drive during a serve (...)
# PERTURBED: a queue job's key not held -> keys: a key a queue job holds keeps its file across a rescan; a finished job holds nothing
# PERTURBED: another drive's empty listed folder left unrecorded -> keys: another drive's listed folder that held nothing is recorded so - a game copied there later takes no main-drive file's name
# PERTURBED: another drive's record not kept to AND a folder pulled out during the walk recorded with what that walk saw -> keys: a drive pulled out during a scan leaves the record of what its folder held - the next scan gives every remaining key back (another drive's recorded folder is guarded twice since 4.0.0: both guards off)
# PERTURBED: another drive's record not kept to AND old names recorded by a scan a listed folder left during -> keys: a drive pulled out during a scan leaves the record of what its folder held - the next scan gives every remaining key back (the other of the two guards, both off)
# PERTURBED: a stale old name (an alias the registry now gives to another file) held for a served file -> keys: serving another drive's file whose old name a main-drive file now holds moves no main-drive URL
# PERTURBED: an empty record dropped while its folder is unplugged -> keys: another drive's listed folder that held nothing keeps that record while it is unplugged - a game copied there after takes no main-drive name
# PERTURBED: a submitted job holds no key -> keys: a job the console can still pull holds its key (submitted, stalled, unconfirmed); a canceled or plainly failed one does not
# PERTURBED: a job that ended stalled or unconfirmed holds no key -> keys: a job the console can still pull holds its key (submitted, stalled, unconfirmed); a canceled or plainly failed one does not
# PERTURBED: a game stored as a folder not held by its job -> keys: a game stored as a folder that a queue job holds keeps its key
# PERTURBED: another drive's key in use not put first in the registry -> keys: another drive's key in use keeps its file when a same-named file is added before it there
# PERTURBED: a served file outside the library (a homebrew) held as a library key -> keys: a served homebrew whose serve key is an old library name moves no key and records no old name
# PERTURBED: no rescan when a held key leaves its window -> watch: a key held while it was in use falls back at the next tick once it is not
# PERTURBED: the last listed folder on another drive never recorded -> keys: a file added later to the last listed folder on another drive gets its drive key only, no old name
import importlib.util
import inspect
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
WORK = tempfile.mkdtemp(prefix="pms-pcfs-")
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")
for _k in ("PMS_RENAME_START_S", "PMS_SYSTEM_DRIVE", "PMS_ALLOW_MIGRATION", "PMS_PAYLOAD_SRC"):
    os.environ.pop(_k, None)
sys.path.insert(0, COMPANION)
sys.path.insert(0, os.path.join(HERE, "fixtures"))
MODDIR = sys.argv[sys.argv.index("--moddir") + 1] if "--moddir" in sys.argv else ""
if MODDIR:
    sys.path.insert(0, MODDIR)                 # a perturbed pcfolders.py / payloads.py

SERVER_PATH = os.path.join(COMPANION, "server.py")
if "--server" in sys.argv:
    SERVER_PATH = sys.argv[sys.argv.index("--server") + 1]
REF_COMMIT = "8401f8a"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S = _load("server", SERVER_PATH)
PF = S.pcfolders
import pkg_builder as PB                                              # noqa: E402

RESULTS = []
SAID = []
S._real_print = lambda *a, **k: SAID.append(" ".join(str(x) for x in a))
S.ICON_DIR = os.path.join(WORK, "icons")
S.HASH_CACHE_PATH = os.path.join(WORK, "hashes.json")
S.ALIASES = S.AliasStore(os.path.join(WORK, "aliases.json"))
S.KEY_PLACES = S.KeyPlaces(os.path.join(WORK, "keys-3995.json"))
S.SERVED = S.ServedLog(os.path.join(WORK, "served.json"))
AGE = 7200
MS, LG, LP = "Mutant Shop", "Mutant Games", "Mutant Payloads & HomeBrews"
j = os.path.join


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    if not cond:
        print("FAIL %s\n      %s" % (name, str(detail)[:900]))


_N = [0]


def tmpdir(tag):
    _N[0] += 1
    d = j(WORK, "%02d-%s" % (_N[0], tag))
    os.makedirs(d)
    return d


def put(path, data, age=AGE):
    return PB.write(path, data, age)


def nc(p):
    return os.path.normcase(os.path.abspath(p or ""))


class Env(object):
    """Set (None: remove) environment variables and module attributes for one block; restore them."""

    def __init__(self, **env):
        self.env, self.saved, self.attrs = env, {}, []

    def attr(self, obj, name, value):
        self.attrs.append((obj, name, getattr(obj, name)))
        setattr(obj, name, value)
        return self

    def __enter__(self):
        for k, v in self.env.items():
            self.saved[k] = os.environ.get(k)
            if v is None:
                os.environ.pop(k, None)
            else:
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


class FakeDrives(object):
    """pcfolders.DRIVES as a test hands it: a fixed drive list (Drive dicts), no probe ever; tick()
    and every read are counted. note_folder as pcfolders.DriveCache's (tools/test_pc_folders.py)."""

    def __init__(self, drives=(), left_out=()):
        self.list, self.left, self.ticks, self.forced, self.reads = list(drives), list(left_out), 0, 0, 0
        self.changed_next = False

    def tick(self, force=False):
        self.ticks += 1
        self.forced += 1 if force else 0
        c, self.changed_next = self.changed_next, False
        return c

    def drives(self):
        self.reads += 1
        return [dict(d) for d in self.list]

    def left_out(self):
        return [dict(x) for x in self.left]

    def report(self):
        return {"drives": self.drives(), "left_out": self.left_out(), "mask": 0, "at": 0.0}

    def network_letters(self):
        return set(str(x.get("letter") or "").upper() for x in self.left if x.get("why") == "network")

    def note_folder(self, serial, folder, shop=""):
        for d in self.list:
            if str(d.get("serial") or "").upper() == str(serial or "").upper():
                d["folder"], d["legacy"] = folder, False
                if shop:
                    d["shop"] = shop
                return True
        return False


def drive(letter, root, serial, label="", typ="fixed", shop=True, legacy=False):
    """A Drive record of discovery for a folder standing in for a drive root."""
    d = {"letter": letter, "root": root, "serial": serial, "label": label, "fs": "NTFS", "type": typ,
         "total": 2000, "free": 1000, "folder": "", "legacy": False, "shop": "", "payload_folder": "",
         "legacy_games": "", "legacy_payloads": "", "state": "ok", "why": "", "titles": None}
    if shop:
        d["shop"] = j(root, MS)
        d["folder"] = j(root, MS, "Games")
        if os.path.isdir(j(root, MS, "Payloads")) or os.path.isdir(j(root, MS, "Game Mods")):
            d["payload_folder"] = j(root, MS)
    if legacy:
        d["legacy_games"] = j(root, LG) if os.path.isdir(j(root, LG)) else ""
        d["legacy_payloads"] = j(root, LP) if os.path.isdir(j(root, LP)) else ""
        if not d["folder"] and d["legacy_games"]:
            d["folder"], d["legacy"] = d["legacy_games"], True
    return d


def items_of(g):
    return (g.get("base") or []) + (g.get("updates") or []) + (g.get("dlc") or [])


def entry(games, tid):
    hits = [g for g in games if g.get("title_id") == tid]
    return hits[0] if len(hits) == 1 else None


def write_cfg(doc):
    """The test's own config.json (PMS_CONFIG), then load_config() - so save_config may write it."""
    with io.open(os.environ["PMS_CONFIG"], "w", encoding="utf-8") as f:
        json.dump(doc, f)
    return S.load_config()


def calm_watch():
    """The watch thread's flags as a fresh start has them (one group's POST leaves them set)."""
    S._WATCH_POKE.clear()
    S._WATCH_REPROBE[0] = False
    S._WATCH_RESCAN[0] = False


def drop_journal():
    jp = PF.journal_path(S.CONFIG_PATH)
    if os.path.exists(jp):
        os.remove(jp)
    S._MIGRATION["journal"] = None
    return jp


# ------------------------------------------------------------------------------------------------ #
# config                                                                                           #
# ------------------------------------------------------------------------------------------------ #
def t_config():
    lib = S.DEFAULT_CONFIG.get("library") or {}
    ok("config: the default config names no folder (local_paths [], main_root \"\", drives {}) and has "
       "a payloads section",
       lib.get("local_paths") == [] and lib.get("main_root") == "" and lib.get("drives") == {}
       and S.DEFAULT_CONFIG.get("payloads") == {"root": ""}, (lib, S.DEFAULT_CONFIG.get("payloads")))
    c = json.loads(json.dumps(S.DEFAULT_CONFIG))
    c["payloads"] = None
    del SAID[:]
    S.coerce_config(c)
    ok("config: a null payloads section is repaired by coerce_config",
       "payloads" in S._CONFIG_DICT_SECTIONS and isinstance(c.get("payloads"), dict), c.get("payloads"))
    del SAID[:]
    cfg = write_cfg({"library": {"local_paths": ["X:\\Old Games"]}, "device": {"id": "pcfs-config"}})
    ok("config: a 3.99.5 config (no payloads) loads with a payloads section and no repair line, its "
       "folders kept",
       cfg.get("payloads") == {"root": ""} and cfg["library"]["local_paths"] == ["X:\\Old Games"]
       and not [x for x in SAID if "section 'payloads'" in x], (cfg.get("payloads"), SAID[-3:]))
    # Where main_drive() and system_drive() DIFFER (test mode looks on the system drive, so here they
    # cannot): a second copy of server.py loaded (never started) while pcfolders says the 3.99.5
    # folder is on Q: and Windows on D:.
    got, err = None, None
    try:
        with Env().attr(PF, "main_drive", lambda cfg=None, fs=None: "Q:\\") \
                .attr(PF, "system_drive", lambda: "D:\\"):
            got = _load("server_libroot", SERVER_PATH).LIBRARY_ROOT
    except Exception as e:                                            # noqa: BLE001
        err = e
    finally:
        sys.modules.pop("server_libroot", None)
    ok("config: LIBRARY_ROOT follows the drive that holds 3.99.5's folder (main_drive), not %SystemDrive%",
       got == "Q:\\Mutant Games", (got, err))


# ------------------------------------------------------------------------------------------------ #
# roots: the scan over every drive                                                                 #
# ------------------------------------------------------------------------------------------------ #
def _roots_fixture():
    base = tmpdir("roots")
    main = j(base, "main")
    q, r = j(base, "Q") + os.sep, j(base, "R") + os.sep
    shared = PB.cnt(title="Shared Game", title_id="CUSA00005")
    put(j(main, "Games", "PS4", "Racer", "Test-Racer-CUSA00002.pkg"), PB.cnt(title="Test Racer", title_id="CUSA00002"))
    put(j(main, "Games", "PS4", "Shared-CUSA00005.pkg"), shared)
    dup = PB.cnt(title="Dup Game", title_id="CUSA00007")
    put(j(main, "Games", "PS4", "Two", "Dup-CUSA00007.pkg"), dup)
    put(j(main, "Games", "PS4", "Three", "Dup-CUSA00007.pkg"), dup)
    put(j(q, MS, "Games", "PS4", "Shared-CUSA00005.pkg"), shared)
    put(j(q, MS, "Games", "PS4", "Only-On-Q-CUSA00006.pkg"), PB.cnt(title="Only On Q", title_id="CUSA00006"))
    both = PB.cnt(title="Two Drives", title_id="CUSA00008")
    put(j(q, MS, "Games", "PS4", "Two-Drives-CUSA00008.pkg"), both)
    put(j(r, MS, "Games", "PS4", "Two-Drives-CUSA00008.pkg"), both)
    twin = PB.cnt(title="Twin On Q", title_id="CUSA00009")
    put(j(q, MS, "Games", "PS4", "One", "Twin-On-Q-CUSA00009.pkg"), twin)
    put(j(q, MS, "Games", "PS4", "Two", "Twin-On-Q-CUSA00009.pkg"), twin)
    put(j(q, MS, "Payloads", "PS5", "qgrp", "z.elf"), b"\x7fELF" + b"\x02" * 60)
    cfg = {"library": {"main_root": main, "local_paths": []}}
    dq = drive("Q:", q, "1111AAAA", "Seagate")
    dr = drive("R:", r, "2222BBBB", "STICK", typ="removable")
    return cfg, main, q, r, dq, dr


def t_roots():
    cfg, main, q, r, dq, dr = _roots_fixture()
    fd = FakeDrives([dq, dr])
    with Env().attr(PF, "DRIVES", fd):
        lib = S.Library(cfg)
        games = lib.scan()
        reg = dict(lib.file_registry)
        cached = S.cached_library_roots() or []
    ok("roots: the main drive's keys are 3.99.5's (quote(basename), .1 on a collision on one drive)",
       nc(reg.get("Test-Racer-CUSA00002.pkg")) == nc(j(main, "Games", "PS4", "Racer", "Test-Racer-CUSA00002.pkg"))
       and "Dup-CUSA00007.pkg" in reg and "Dup-CUSA00007.pkg.1" in reg
       and nc(reg.get("Shared-CUSA00005.pkg")) == nc(j(main, "Games", "PS4", "Shared-CUSA00005.pkg")),
       sorted(reg))
    oq = entry(games, "CUSA00006") or {}
    oqi = (oq.get("base") or [{}])[0]
    ok("roots: a file on another drive is keyed PMSDRV-<serial>-<name>",
       oqi.get("install_key") == "PMSDRV-1111AAAA-Only-On-Q-CUSA00006.pkg"
       and nc(reg.get(oqi.get("install_key"))) == nc(j(q, MS, "Games", "PS4", "Only-On-Q-CUSA00006.pkg")),
       oqi.get("install_key"))
    sh = entry(games, "CUSA00005") or {}
    shi = sh.get("base") or []
    cp = (shi[0].get("copies") if shi else None) or []
    ok("roots: the same game on two drives is ONE item; the other drive's copy is in its copies, "
       "registered and servable",
       len(shi) == 1 and shi[0].get("install_key") == "Shared-CUSA00005.pkg" and len(cp) == 1
       and cp[0].get("install_key") == "PMSDRV-1111AAAA-Shared-CUSA00005.pkg" and cp[0].get("drive") == "Q:"
       and cp[0].get("label") == "Seagate"
       and nc(reg.get(cp[0].get("install_key"))) == nc(j(q, MS, "Games", "PS4", "Shared-CUSA00005.pkg")),
       (shi, cp))
    du = entry(games, "CUSA00007") or {}
    tq = entry(games, "CUSA00009") or {}
    ok("roots: two copies on ONE drive stay two items, as 3.99.5 listed them",
       len(du.get("base") or []) == 2 and not any("copies" in i for i in du.get("base") or [])
       and len(tq.get("base") or []) == 2 and not any("copies" in i for i in tq.get("base") or [])
       and [i.get("drive") for i in tq.get("base") or []] == ["Q:", "Q:"],
       (du.get("base"), tq.get("base")))
    main_items = [i for g in games for i in items_of(g) if not str(i.get("install_key") or "").startswith("PMSDRV-")]
    ok("roots: an item on another drive says which (drive, drive_label); a main-drive item does not",
       oqi.get("drive") == "Q:" and oqi.get("drive_label") == "Seagate" and main_items
       and not any("drive" in i or "drive_label" in i or "_dk" in i for i in main_items)
       and not any("_dk" in i for g in games for i in items_of(g)), (oqi, main_items[:1]))
    # Q was found by discovery and is in no config: 3.99.5 never served a file of it, so no old name
    # of it is recorded (C4.5 "only for folders 3.99.5 walked").
    ok("roots: a drive 3.99.5 never walked (found by discovery, not in the config) gets no old-name "
       "alias; a main-drive name stays its key",
       S.ALIASES.path_of("Only-On-Q-CUSA00006.pkg") is None
       and S.registry_key(reg, "Only-On-Q-CUSA00006.pkg") is None
       and S.registry_key(reg, "Shared-CUSA00005.pkg") == "Shared-CUSA00005.pkg",
       (S.ALIASES.path_of("Only-On-Q-CUSA00006.pkg"), S.registry_key(reg, "Shared-CUSA00005.pkg")))
    ok("roots: the scan caches its roots for the requests (main, then each drive by type and letter)",
       [nc(x["path"]) for x in cached if x.get("state") == "ok"]
       == [nc(j(main, "Games")), nc(j(q, MS, "Games")), nc(j(r, MS, "Games"))],
       [x["path"] for x in cached])
    two = entry(games, "CUSA00008") or {}
    first = (two.get("base") or [{}])[0].get("install_key")
    # Q unplugged: the copy on R becomes the item; no main-drive key changes its file.
    fd.list = [dr]
    with Env().attr(PF, "DRIVES", fd):
        games2 = lib.scan()
        reg2 = dict(lib.file_registry)
    two2 = entry(games2, "CUSA00008") or {}
    kept = dict((k, v) for k, v in reg.items() if not k.startswith("PMSDRV-"))
    ok("roots: a drive unplugged changes no remaining key's file, and a game's copy on another drive "
       "becomes the item",
       first == "PMSDRV-1111AAAA-Two-Drives-CUSA00008.pkg"
       and (two2.get("base") or [{}])[0].get("install_key") == "PMSDRV-2222BBBB-Two-Drives-CUSA00008.pkg"
       and all(reg2.get(k) == v for k, v in kept.items())
       and not [k for k in reg2 if k.startswith("PMSDRV-1111AAAA-")]
       and entry(games2, "CUSA00006") is None, (first, two2.get("base"), sorted(reg2)))


# ------------------------------------------------------------------------------------------------ #
# keys: 3.99.5's own Library (git 8401f8a) over the same files                                     #
# ------------------------------------------------------------------------------------------------ #
_R3995 = []


def lib3995():
    """3.99.5's server module (git 8401f8a, read with `git cat-file --batch`: reading a file out of
    git is not starting it), its renamer, icons, catalogue and sources kept away."""
    if not _R3995:
        r = subprocess.run(["git", "-C", ROOT, "cat-file", "--batch"],
                           input=(REF_COMMIT + ":companion/server.py\n").encode("utf-8"),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        head, _sep, rest = r.stdout.partition(b"\n")
        parts = head.split()
        if len(parts) != 3 or parts[1] != b"blob":
            raise RuntimeError("%s:companion/server.py is not in this repository's history" % REF_COMMIT)
        d = tmpdir("ref3995")
        p = j(d, "server3995.py")
        with open(p, "wb") as f:
            f.write(rest[:int(parts[2])])
        mod = _load("server3995_pcfs", p)
        mod._real_print = lambda *a, **k: None
        mod.ICON_DIR = j(d, "icons")
        real_pm = mod.pkg_meta                         # keys only: 3.99.5 writes no icon file here
        shim = types.ModuleType("pkg_meta_keys_only")
        shim.__dict__.update(real_pm.__dict__)
        shim.parse_pkg = lambda path, *a, **k: real_pm.parse_pkg(path)
        mod.pkg_meta = shim
        mod.Library.normalise_pkg_names = lambda self, *a, **k: []
        mod.payload_engine = type("P", (), {"live_catalog": staticmethod(lambda cfg, web: ({"items": []}, ""))})
        mod.load_sources = lambda cfg: []
        _R3995.append(mod)
    return _R3995[0]


def _keys_fixture():
    """A 3.99.5 PC with games on three drives: its config lists R's Mutant Games, a main-drive folder
    (C:\\Other) and Q's Mutant Games after the main one - each holding a base.pkg, and Q and R the same
    game (one file, byte for byte)."""
    base = tmpdir("keys")
    main = j(base, "main")
    q, r = j(base, "Q") + os.sep, j(base, "R") + os.sep
    other = j(base, "Other")
    put(j(main, "Games", "PS4", "Racer", "Racer-CUSA00002.pkg"), PB.cnt(title="Racer", title_id="CUSA00002"))
    put(j(r, LG, "PS4", "GameR", "base.pkg"), PB.cnt(title="Game R", title_id="CUSA00011"))
    put(j(other, "GameB", "base.pkg"), PB.cnt(title="Game B", title_id="CUSA00022"))
    put(j(q, LG, "PS4", "GameA", "base.pkg"), PB.cnt(title="Game A", title_id="CUSA00033"))
    same = PB.cnt(title="Same Game", title_id="CUSA00044")
    put(j(r, LG, "PS4", "Same", "Same-CUSA00044.pkg"), same)
    put(j(q, LG, "PS4", "Same", "Same-CUSA00044.pkg"), same)
    lp = [j(main, "Games"), j(r, LG), other, j(q, LG)]
    dq = drive("Q:", q, "1111AAAA", "Seagate", shop=False, legacy=True)
    dr = drive("R:", r, "2222BBBB", "WD", shop=False, legacy=True)
    return base, main, q, r, other, lp, [dq, dr]


def t_keys():
    base, main, q, r, other, lp, drives = _keys_fixture()
    R = lib3995()
    old = R.Library({"library": {"local_paths": list(lp), "sources_file": ""}})
    old.scan()
    oreg = dict((k, v) for k, v in old.file_registry.items() if nc(v).startswith(nc(base)))
    cfg = {"library": {"main_root": main, "local_paths": list(lp)}}
    store = S.AliasStore(j(base, "aliases-1.json"))
    with Env().attr(PF, "DRIVES", FakeDrives(drives)).attr(S, "ALIASES", store):
        lib = S.Library(cfg)
        games = lib.scan(rename=False)
        reg = dict(lib.file_registry)
        served = dict((k, reg.get(S.registry_key(reg, k) or "")) for k in oreg)
    wrong = [(k, oreg[k], served.get(k)) for k in sorted(oreg)
             if not served.get(k) or nc(served[k]) != nc(oreg[k])]
    mains = [k for k in oreg if not nc(oreg[k]).startswith((nc(q), nc(r)))]
    ok("keys: every 3.99.5 URL of a library over several drives leads to the file 3.99.5 served "
       "(main-drive keys equal, other drives through their aliases)",
       len(oreg) == 6 and not wrong and all(nc(reg.get(k) or "") == nc(oreg[k]) for k in mains)
       and oreg.get("base.pkg.1") and nc(oreg["base.pkg.1"]) == nc(j(other, "GameB", "base.pkg")),
       (wrong, sorted(oreg), sorted(reg)))
    same = entry(games, "CUSA00044") or {}
    si = (same.get("base") or [{}])
    ok("keys: the same game in two drives' folders folds in the C4.4 order also when the config lists "
       "them the other way",
       len(si) == 1 and si[0].get("install_key") == "PMSDRV-1111AAAA-Same-CUSA00044.pkg"
       and [c.get("install_key") for c in si[0].get("copies") or []] == ["PMSDRV-2222BBBB-Same-CUSA00044.pkg"],
       si)
    # A renamed file's alias recorded before (A5.10, "for ever") and a homebrew whose serve key is a
    # name another drive's file had in 3.99.5: neither is re-pointed at another drive's file.
    store2 = S.AliasStore(j(base, "aliases-2.json"))
    racer = j(main, "Games", "PS4", "Racer", "Racer-CUSA00002.pkg")
    store2.add(["base.pkg.2"], j(main, "Games", "PS4", "Racer", "base.pkg"), racer)
    hb = put(j(base, "hb", "Homebrew-App.pkg"), b"\x00" * 32)
    P = S.payload_engine
    with Env().attr(PF, "DRIVES", FakeDrives(drives)).attr(S, "ALIASES", store2) \
            .attr(P, "live_catalog", lambda cfg, web: ({"items": [{"kind": "homebrew", "id": "hbx",
                                                                   "size": 32}]}, "sig")) \
            .attr(P, "local_path", lambda cfg, it: hb) \
            .attr(P, "serve_key", lambda it: "Same-CUSA00044.pkg.1"):
        lib2 = S.Library(cfg)
        lib2.scan(rename=False)
        reg2 = dict(lib2.file_registry)
        a_kept = store2.path_of("base.pkg.2")
        a_hb = store2.path_of("Same-CUSA00044.pkg.1")
        a_ok = store2.path_of("base.pkg")
    ok("keys: an alias already recorded (a renamed file's) survives a scan",
       nc(a_kept) == nc(racer) and nc(a_ok) == nc(oreg.get("base.pkg")), (a_kept, a_ok))
    ok("keys: a name the registry holds (a homebrew's serve key) gets no alias",
       nc(reg2.get("Same-CUSA00044.pkg.1")) == nc(hb) and a_hb is None, (reg2.get("Same-CUSA00044.pkg.1"), a_hb))


_URLS = ("base.pkg", "base.pkg.1", "base.pkg.2", "Same-CUSA00044.pkg", "Same-CUSA00044.pkg.1")


def _keys_scan(cfg, drv, store, places, walk=None):
    """One scan of the keys fixture: (registry, {URL: the file it serves now, or None}, aliases.json
    as {key: path}). `walk` stands in for pcfolders.walk_root."""
    with Env().attr(PF, "DRIVES", FakeDrives(drv)).attr(S, "ALIASES", store).attr(S, "KEY_PLACES", places) \
            .attr(PF, "walk_root", walk or PF.walk_root):
        lib = S.Library(cfg)
        lib.scan(rename=False)
        reg = dict(lib.file_registry)
        at = dict((k, (lambda rk: nc(reg[rk]) if rk else None)(S.registry_key(reg, k))) for k in _URLS)
    al = dict((k, nc((v or {}).get("path"))) for k, v in S._read_own_json(store.path()).items())
    return reg, at, al


def _key_of(reg, path):
    return sorted(k for k, v in reg.items() if nc(v) == nc(path))


def t_keys_unplug():
    """CONTRACT Tests C "unplug changes no remaining key's target", where 3.99.5's one namespace makes
    it hard: the keys fixture lists R's folder BEFORE a main-drive folder (C:\\Other) and Q's after it."""
    base, main, q, r, other, lp, drives = _keys_fixture()
    dq, dr = drives
    cfg = {"library": {"main_root": main, "local_paths": list(lp)}}
    gb = j(other, "GameB", "base.pkg")
    rr = r.rstrip(os.sep)
    store, places = S.AliasStore(j(base, "aliases-u.json")), S.KeyPlaces(j(base, "keys-u.json"))
    reg1, at1, al1 = _keys_scan(cfg, [dq, dr], store, places)
    os.rename(rr, rr + "-unplugged")             # R pulled out (its folder gone, its drive not listed)
    places.forget_cache()                        # ...and the app started again: the record is read back
    try:
        reg2, at2, al2 = _keys_scan(cfg, [dq], store, places)
    finally:
        os.rename(rr + "-unplugged", rr)
    reg3, at3, al3 = _keys_scan(cfg, [dq, dr], store, places)
    ok("keys: a drive unplugged changes no remaining key's target - its folder keeps its 3.99.5 names (also "
       "after a restart), its own old URL answers nothing, no alias is added; plugged back in, every URL is "
       "what it was",
       _key_of(reg1, gb) == ["base.pkg.1"] and _key_of(reg2, gb) == ["base.pkg.1"] and at1["base.pkg.1"] == nc(gb)
       and at2["base.pkg.1"] == nc(gb) and at2["base.pkg"] is None and at1["base.pkg"]
       and at2["base.pkg.2"] == at1["base.pkg.2"] == nc(j(q, LG, "PS4", "GameA", "base.pkg"))
       and at2["Same-CUSA00044.pkg.1"] == at1["Same-CUSA00044.pkg.1"] and at2["Same-CUSA00044.pkg"] is None
       and al2 == al1 and at3 == at1 and al3 == al1,
       (at1, at2, at3, _key_of(reg2, gb), sorted(set(al2.items()) ^ set(al1.items()))))
    # R already gone at the first scan (no record of it): a name computed now would leave R's files
    # out - Q's file would be recorded as base.pkg.1, the URL that served C:\Other's file. Never.
    store_b, places_b = S.AliasStore(j(base, "aliases-b.json")), S.KeyPlaces(j(base, "keys-b.json"))
    os.rename(rr, rr + "-unplugged")
    try:
        _r, _a, alb = _keys_scan(cfg, [dq], store_b, places_b)
    finally:
        os.rename(rr + "-unplugged", rr)
    ok("keys: a listed folder missing since before the first scan (nothing recorded of it) - no old name of "
       "a file listed after it is recorded",
       alb == {}, alb)
    # R pulled out WHILE a scan walks it: that walk saw none of its files (the keys of that one scan
    # cannot be helped) - the record keeps what R held, so the next scan gives every key back.
    real_walk = PF.walk_root

    def pulled(root, *a, **k):
        for n_, item in enumerate(real_walk(root, *a, **k)):
            yield item
            if n_ == 0 and nc(root) == nc(j(r, LG)):
                os.rename(rr, rr + "-unplugged")
    try:
        _keys_scan(cfg, [dq, dr], store, places, walk=pulled)
        held = [os.path.basename(x) for x in places.load().get(nc(j(r, LG))) or []]
        reg4, at4, al4 = _keys_scan(cfg, [dq], store, places)
    finally:
        if os.path.isdir(rr + "-unplugged"):
            os.rename(rr + "-unplugged", rr)
    ok("keys: a drive pulled out during a scan leaves the record of what its folder held - the next scan "
       "gives every remaining key back",
       sorted(held) == ["Same-CUSA00044.pkg", "base.pkg"] and _key_of(reg4, gb) == ["base.pkg.1"]
       and at4 == at2 and al4 == al1, (held, _key_of(reg4, gb), at4))
    # A listed folder INSIDE a walked one (3.99.5 walked it twice, the same keys) is not missing.
    cfg_n = {"library": {"main_root": main, "local_paths": lp[:2] + [j(r, LG, "PS4")] + lp[2:]}}
    store_n, places_n = S.AliasStore(j(base, "aliases-n.json")), S.KeyPlaces(j(base, "keys-n.json"))
    _r, atn, aln = _keys_scan(cfg_n, [dq, dr], store_n, places_n)
    ok("keys: a listed folder inside a walked one is no missing folder - the old names after it are recorded",
       aln.get("base.pkg.2") == nc(j(q, LG, "PS4", "GameA", "base.pkg")) and atn == at1, (aln, atn))
    # One listed folder (the common config; the drives found by discovery): nobody's names depend on it.
    places_1 = S.KeyPlaces(j(base, "keys-1.json"))
    _keys_scan({"library": {"main_root": main, "local_paths": [j(main, "Games")]}}, [dq, dr],
               S.AliasStore(j(base, "aliases-1u.json")), places_1)
    # REWRITTEN 4.0.0: the last listed folder on ANOTHER drive (Q here) is recorded too - its record is
    # what keeps a file copied there later from a 3.99.5 name (a URL of the library never changes its
    # file while it can be in use); the last one on the main drive still is not (nothing after it).
    ok("keys: what the listed folders held is recorded only where a later one depends on it (none for the "
       "last one on the main drive), and on another drive (its record keeps its names)",
       not os.path.exists(places_1.path()) and sorted(places.load()) == sorted(nc(p) for p in lp)
       and [os.path.basename(x) for x in places.load().get(nc(other)) or []] == ["base.pkg"],
       (os.path.exists(places_1.path()), sorted(places.load())))
    # Finish moving moved R's folder while the config save failed: the config still names the old place,
    # the journal says where it went (_key_order ranks the root by the journal's move).
    os.makedirs(j(r, MS))
    os.rename(j(r, LG), j(r, MS, "Games"))
    jr = {"drives": {"2222BBBB": {"main": False, "steps": [
        {"id": "games", "from": j(r, LG), "to": j(r, MS, "Games"), "result": "moved", "why": ""}]}}}
    dr_moved = drive("R:", r, "2222BBBB", "WD")
    keepj = S._MIGRATION.get("journal")
    S._MIGRATION["journal"] = jr
    try:
        regm, atm, alm = _keys_scan(cfg, [dq, dr_moved], S.AliasStore(j(base, "aliases-m.json")),
                                    S.KeyPlaces(j(base, "keys-m.json")))
    finally:
        S._MIGRATION["journal"] = keepj
    ok("keys: a folder the migration moved while the config still names its old place keeps its 3.99.5 "
       "names (ranked by the journal's move)",
       _key_of(regm, gb) == ["base.pkg.1"] and atm["base.pkg"] == nc(j(r, MS, "Games", "PS4", "GameR", "base.pkg"))
       and atm["base.pkg.2"] == at1["base.pkg.2"] and alm.get("base.pkg") == atm["base.pkg"],
       (_key_of(regm, gb), atm, alm))


def _scan_with(lib, drv, store, places, served=None, walk=None):
    """One scan by the SAME Library (its registry is the one the last scan built - what the app keeps
    between scans): (registry, {URL: the file it serves now, or None}, aliases.json as {key: path}).
    `walk` stands in for pcfolders.walk_root."""
    with Env().attr(PF, "DRIVES", FakeDrives(drv)).attr(S, "ALIASES", store).attr(S, "KEY_PLACES", places) \
            .attr(S, "SERVED", served if served is not None else S.ServedLog(j(WORK, "served-none-%d.json" % _N[0]))) \
            .attr(PF, "walk_root", walk or PF.walk_root):
        lib.scan(rename=False)
        reg = dict(lib.file_registry)
        at = dict((k, (lambda rk: nc(reg[rk]) if rk else None)(S.registry_key(reg, k)))
                  for k in _URLS + ("base.pkg.3", "base.pkg.4"))
    al = dict((k, nc((v or {}).get("path"))) for k, v in S._read_own_json(store.path()).items())
    return reg, at, al


def t_keys_inuse():
    """A URL OF THE LIBRARY NEVER CHANGES ITS FILE WHILE IT CAN BE IN USE:
    (b) a file on ANOTHER drive takes a 3.99.5 name only when the record (keys-3995.json) already holds it
    - one copied there later never had a 3.99.5 URL - so main-drive keys move only for changes ON the
    main drive, as in 3.99.5; and a key a queue job holds, or one served in the last 60 s, keeps its file
    across a rescan even when a change on the main drive would renumber it - the newcomer takes the next
    free name, and once idle the 3.99.5 order comes back. The keys fixture lists R's folder BEFORE a
    main-drive folder (C:\\Other, whose GameB is base.pkg.1) and Q's after it."""
    base, main, q, r, other, lp, drives = _keys_fixture()
    dq, dr = drives
    cfg = {"library": {"main_root": main, "local_paths": list(lp)}}
    gb = j(other, "GameB", "base.pkg")
    ga = j(q, LG, "PS4", "GameA", "base.pkg")
    gr2 = j(r, LG, "PS4", "GameR2", "base.pkg")
    store, places = S.AliasStore(j(base, "aliases-i.json")), S.KeyPlaces(j(base, "keys-i.json"))
    lib = S.Library(cfg)
    reg1, at1, al1 = _scan_with(lib, [dq, dr], store, places)
    # (1) AN ADD ON R DURING A SERVE OF /library/base.pkg.1 (Other's file), then idle.
    busy = S.ServedLog(j(base, "served-1.json"))
    busy.begin(gb)
    put(gr2, PB.cnt(title="Game R2", title_id="CUSA00055"))
    reg2, at2, al2 = _scan_with(lib, [dq, dr], store, places, busy)
    busy.end(gb)
    reg3, at3, al3 = _scan_with(lib, [dq, dr], store, places)            # idle: no job, no serve
    ok("keys: a file added on another drive's listed folder (before a main-drive one) never re-points a "
       "main-drive URL - during a serve of it and at rest - and gets its drive key only, no old name",
       at1["base.pkg.1"] == nc(gb) and at2["base.pkg.1"] == nc(gb) and at3["base.pkg.1"] == nc(gb)
       and _key_of(reg3, gb) == ["base.pkg.1"] and _key_of(reg3, gr2) == ["PMSDRV-2222BBBB-base.1.pkg"]
       and al2 == al1 and al3 == al1 and at3["base.pkg.2"] == nc(ga) and at3["base.pkg.3"] is None,
       (at1, at2, at3, _key_of(reg3, gr2), sorted(set(al3.items()) ^ set(al1.items()))))
    # ...and a delete or a rename there moves nothing either: R's recorded file gone, its URL answers
    # nothing (never another file), every other URL as it was.
    os.rename(j(r, LG, "PS4", "GameR"), j(r, LG, "PS4", "GameR-renamed"))
    try:
        reg4, at4, al4 = _scan_with(lib, [dq, dr], store, places)
    finally:
        os.rename(j(r, LG, "PS4", "GameR-renamed"), j(r, LG, "PS4", "GameR"))
    ok("keys: a rename or a delete on another drive moves no main-drive key - its own old URL answers nothing, "
       "never another file",
       _key_of(reg4, gb) == ["base.pkg.1"] and at4["base.pkg"] is None and at4["base.pkg.2"] == nc(ga)
       and al4 == al1, (at4, _key_of(reg4, gb), sorted(set(al4.items()) ^ set(al1.items()))))
    os.remove(gr2)
    # (2) A SAME-NAMED FILE ADDED EARLIER IN SCAN ORDER ON THE MAIN DRIVE, DURING A SERVE: Other\AAA\base.pkg
    # is walked before GameB, so 3.99.5's order would give it base.pkg.1. While GameB (base.pkg.1) and Q's
    # GameA (its old URL base.pkg.2) are served, both keep their files and the newcomer takes base.pkg.3;
    # once idle, the order is 3.99.5's own (git 8401f8a over the same tree).
    store2, places2 = S.AliasStore(j(base, "aliases-m.json")), S.KeyPlaces(j(base, "keys-m.json"))
    lib2 = S.Library(cfg)
    _r0, at0, _a0 = _scan_with(lib2, [dq, dr], store2, places2)
    aaa = j(other, "AAA", "base.pkg")
    put(aaa, PB.cnt(title="Game AAA", title_id="CUSA00066"))
    busy2 = S.ServedLog(j(base, "served-2.json"))
    busy2.begin(gb)
    busy2.note(ga)
    regb, atb, _alb = _scan_with(lib2, [dq, dr], store2, places2, busy2)
    busy2.end(gb)
    regi, ati, _ali = _scan_with(lib2, [dq, dr], store2, places2)
    R = lib3995()
    old = R.Library({"library": {"local_paths": list(lp), "sources_file": ""}})
    old.scan()
    oreg = dict((k, nc(v)) for k, v in old.file_registry.items() if nc(v).startswith(nc(base)))
    mains = dict((k, v) for k, v in oreg.items() if not v.startswith((nc(q), nc(r))))
    ok("keys: a same-named file added earlier on the main drive during a serve - the served URLs keep their "
       "files, the newcomer takes the next free name; idle again, the 3.99.5 order",
       at0["base.pkg.1"] == nc(gb) and atb["base.pkg.1"] == nc(gb) and atb["base.pkg.2"] == nc(ga)
       and _key_of(regb, aaa) == ["base.pkg.3"]
       and ati["base.pkg.1"] == nc(aaa) and ati["base.pkg.2"] == nc(gb)
       and all(nc(regi.get(k) or "") == v for k, v in mains.items()) and len(mains) == 3,
       (at0, atb, _key_of(regb, aaa), ati, mains))
    # (3) A QUEUE JOB HOLDING THE KEY holds it the same way (no serve).
    os.remove(aaa)
    lib3 = S.Library(cfg)
    store3, places3 = S.AliasStore(j(base, "aliases-q.json")), S.KeyPlaces(j(base, "keys-q.json"))
    _scan_with(lib3, [dq, dr], store3, places3)
    put(aaa, PB.cnt(title="Game AAA", title_id="CUSA00066"))
    lib3.queue = types.SimpleNamespace(snapshot=lambda: [{"state": "transferring", "key": "base.pkg.1",
                                                          "lane": "install"}])
    regq, atq, _alq = _scan_with(lib3, [dq, dr], store3, places3)
    lib3.queue = types.SimpleNamespace(snapshot=lambda: [{"state": "playable", "key": "base.pkg.1"}])
    regd, atd, _ald = _scan_with(lib3, [dq, dr], store3, places3)
    os.remove(aaa)
    ok("keys: a key a queue job holds keeps its file across a rescan; a finished job holds nothing",
       atq["base.pkg.1"] == nc(gb) and _key_of(regq, aaa) == ["base.pkg.2"]
       and atd["base.pkg.1"] == nc(aaa) and atd["base.pkg.2"] == nc(gb), (atq, _key_of(regq, aaa), atd))
    # (4) ANOTHER DRIVE'S LISTED FOLDER THAT WAS EMPTY at the first scan: "held nothing" is its record, so
    # a game copied there later never takes a main-drive file's name (GameB is base.pkg then).
    rr = r.rstrip(os.sep)
    keep = j(base, "R-files")
    os.rename(j(rr, LG, "PS4"), keep)
    os.makedirs(j(rr, LG, "PS4"))
    try:
        lib4 = S.Library(cfg)
        store4, places4 = S.AliasStore(j(base, "aliases-e.json")), S.KeyPlaces(j(base, "keys-e.json"))
        _r1, ate1, ale1 = _scan_with(lib4, [dq, dr], store4, places4)
        put(gr2, PB.cnt(title="Game R2", title_id="CUSA00055"))
        rege2, ate2, ale2 = _scan_with(lib4, [dq, dr], store4, places4)
    finally:
        shutil.rmtree(j(rr, LG, "PS4"), ignore_errors=True)
        os.rename(keep, j(rr, LG, "PS4"))
    ok("keys: another drive's listed folder that held nothing is recorded so - a game copied there later "
       "takes no main-drive file's name",
       ate1["base.pkg"] == nc(gb) and ate2["base.pkg"] == nc(gb) and _key_of(rege2, gb) == ["base.pkg"]
       and ale2 == ale1 and nc(rr + os.sep + LG) in [nc(x) for x in places4.load()]
       and places4.load().get(nc(j(r, LG))) == [], (ate1, ate2, sorted(places4.load())))
    # (5) A MAIN-DRIVE LISTED FOLDER GONE DURING A WALK (C:\Other renamed away while the scan is in it). Another
    # drive's recorded folder keeps its names by its record (above); a main-drive folder keeps them by the
    # record of the last whole walk: that walk saw part of it, so its record is kept as it was and no old name
    # is recorded from it - the next scan, with the folder missing, gives every remaining URL its file.
    lib5 = S.Library(cfg)
    store5, places5 = S.AliasStore(j(base, "aliases-p.json")), S.KeyPlaces(j(base, "keys-p.json"))
    _r5, at51, al51 = _scan_with(lib5, [dq, dr], store5, places5)
    real_walk = PF.walk_root
    gone = other + "-gone"

    def pulled(root, *a, **k):
        for n_, item in enumerate(real_walk(root, *a, **k)):
            yield item
            if n_ == 0 and nc(root) == nc(other):
                os.rename(other, gone)
    try:
        _r52, _at52, al52 = _scan_with(lib5, [dq, dr], store5, places5, walk=pulled)
        held5 = [nc(x) for x in places5.load().get(nc(other)) or []]
        reg53, at53, al53 = _scan_with(lib5, [dq, dr], store5, places5)
    finally:
        if os.path.isdir(gone):
            os.rename(gone, other)
    ok("keys: a main-drive listed folder gone during a scan keeps the record of its last whole walk, no old name "
       "is recorded from that scan, and the next scan gives every remaining URL its file",
       at51["base.pkg.1"] == nc(gb) and held5 == [nc(gb)] and al52 == al51 and al53 == al51
       and at53["base.pkg.1"] is None and at53["base.pkg.2"] == nc(ga) and at53["base.pkg"] == at51["base.pkg"],
       (held5, sorted(set(al52.items()) ^ set(al51.items())), at53))


def _folder_game(p, tid="PPSA01234"):
    os.makedirs(j(p, "sce_sys"), exist_ok=True)
    put(j(p, "sce_sys", "param.json"), ('{"titleId": "%s", "titleName": "x"}' % tid).encode("ascii"))
    put(j(p, "eboot.bin"), b"\x7fELF" + b"\x00" * 60)
    return p


def t_keys_inuse_more():
    """What a key in use is, at its edges - on the keys fixture (R's folder listed BEFORE C:\\Other, whose
    GameB is base.pkg.1, and Q's after it)."""
    # (1) A STALE OLD NAME IS NEVER HELD. Q's GameA was base.pkg.1 at the first scan (GameB not there yet),
    # and that alias is kept for ever; once GameB is back, base.pkg.1 is GameB's URL. Serving GameA must
    # not hold that dead name, or GameB is pushed off its key and its URL leads to GameA.
    base, main, q, r, other, lp, drives = _keys_fixture()
    dq, dr = drives
    cfg = {"library": {"main_root": main, "local_paths": list(lp)}}
    gb = j(other, "GameB", "base.pkg")
    ga = j(q, LG, "PS4", "GameA", "base.pkg")
    aside = j(base, "GameB-aside.pkg")
    os.rename(gb, aside)
    store, places = S.AliasStore(j(base, "aliases-k1.json")), S.KeyPlaces(j(base, "keys-k1.json"))
    lib = S.Library(cfg)
    _r1, _at1, al1 = _scan_with(lib, [dq, dr], store, places)
    os.rename(aside, gb)
    reg2, at2, al2 = _scan_with(lib, [dq, dr], store, places)
    busy = S.ServedLog(j(base, "served-k1.json"))
    busy.begin(ga)
    reg3, at3, _al3 = _scan_with(lib, [dq, dr], store, places, busy)
    busy.end(ga)
    ok("keys: serving another drive's file whose old name a main-drive file now holds moves no main-drive URL",
       al1.get("base.pkg.1") == nc(ga) and al2.get("base.pkg.1") == nc(ga)
       and at2["base.pkg.1"] == nc(gb) and at3["base.pkg.1"] == nc(gb) and _key_of(reg3, gb) == ["base.pkg.1"],
       (al1.get("base.pkg.1"), at2["base.pkg.1"], at3["base.pkg.1"], _key_of(reg3, gb)))
    # (2) AN EMPTY RECORD OUTLIVES AN UNPLUG: R's listed folder held nothing at the first scan, is unplugged
    # for a scan, and comes back with a game in it - which takes no main-drive name (GameB keeps base.pkg).
    rr = r.rstrip(os.sep)
    keep = j(base, "R-files")
    os.rename(j(rr, LG, "PS4"), keep)
    os.makedirs(j(rr, LG, "PS4"))
    gr2 = j(r, LG, "PS4", "GameR2", "base.pkg")
    try:
        lib2 = S.Library(cfg)
        store2, places2 = S.AliasStore(j(base, "aliases-k2.json")), S.KeyPlaces(j(base, "keys-k2.json"))
        reg21, _a21, al21 = _scan_with(lib2, [dq, dr], store2, places2)
        os.rename(rr, rr + "-unplugged")
        try:
            _scan_with(lib2, [dq], store2, places2)
            rec_out = places2.load().get(nc(j(r, LG)))
        finally:
            os.rename(rr + "-unplugged", rr)
        put(gr2, PB.cnt(title="Game R2", title_id="CUSA00055"))
        reg23, at23, al23 = _scan_with(lib2, [dq, dr], store2, places2)
    finally:
        shutil.rmtree(j(rr, LG, "PS4"), ignore_errors=True)
        os.rename(keep, j(rr, LG, "PS4"))
    ok("keys: another drive's listed folder that held nothing keeps that record while it is unplugged - a game "
       "copied there after takes no main-drive name",
       rec_out == [] and _key_of(reg21, gb) == ["base.pkg"] and _key_of(reg23, gb) == ["base.pkg"]
       and at23["base.pkg"] == nc(gb) and al23 == al21 and _key_of(reg23, gr2) == ["PMSDRV-2222BBBB-base.pkg"],
       (rec_out, _key_of(reg23, gb), at23["base.pkg"], sorted(set(al23.items()) ^ set(al21.items()))))
    # (3) A JOB THE CONSOLE CAN STILL PULL HOLDS ITS KEY: one it accepted and has not pulled yet
    # (submitted), one whose download stalled or whose install is not confirmed - while a canceled or a
    # plainly failed job holds nothing (AAA, added before GameB, then takes base.pkg.1 as in 3.99.5).
    base, main, q, r, other, lp, drives = _keys_fixture()
    dq, dr = drives
    cfg = {"library": {"main_root": main, "local_paths": list(lp)}}
    gb = j(other, "GameB", "base.pkg")
    aaa = j(other, "AAA", "base.pkg")
    store3, places3 = S.AliasStore(j(base, "aliases-k3.json")), S.KeyPlaces(j(base, "keys-k3.json"))
    lib3 = S.Library(cfg)
    reg30, _a30, _l30 = _scan_with(lib3, [dq, dr], store3, places3)
    put(aaa, PB.cnt(title="Game AAA", title_id="CUSA00066"))
    held = {}
    for st, fr in (("submitted", None), ("error", "transfer_stalled"), ("error", "install_unconfirmed"),
                   ("error", "dpi_down"), ("canceled", None)):
        lib3.file_registry = dict(reg30)
        lib3.queue = types.SimpleNamespace(snapshot=lambda st=st, fr=fr: [
            {"state": st, "fail_reason": fr, "key": "base.pkg.1", "lane": "install"}])
        _rq, atq, _lq = _scan_with(lib3, [dq, dr], store3, places3)
        held["%s/%s" % (st, fr or "-")] = atq["base.pkg.1"] == nc(gb)
    os.remove(aaa)
    ok("keys: a job the console can still pull holds its key (submitted, stalled, unconfirmed); a canceled or "
       "plainly failed one does not",
       held == {"submitted/-": True, "error/transfer_stalled": True, "error/install_unconfirmed": True,
                "error/dpi_down": False, "canceled/-": False}, held)
    # (4) A GAME STORED AS A FOLDER that a mount job holds keeps its key when a same-named folder is
    # added earlier in the walk.
    fz = _folder_game(j(other, "ZZZ", "PPSA01234-app"))
    store4, places4 = S.AliasStore(j(base, "aliases-k4.json")), S.KeyPlaces(j(base, "keys-k4.json"))
    lib4 = S.Library(cfg)
    reg41, _a41, _l41 = _scan_with(lib4, [dq, dr], store4, places4)
    k41 = _key_of(reg41, fz)
    fa = _folder_game(j(other, "AAA", "PPSA01234-app"))
    lib4.queue = types.SimpleNamespace(snapshot=lambda: [{"state": "transferring", "key": (k41 or ["x"])[0],
                                                          "lane": "mount", "local_path": fz}])
    reg42, _a42, _l42 = _scan_with(lib4, [dq, dr], store4, places4)
    ok("keys: a game stored as a folder that a queue job holds keeps its key",
       k41 == ["PPSA01234-app"] and _key_of(reg42, fz) == k41 and _key_of(reg42, fa) == ["PPSA01234-app.1"],
       (k41, _key_of(reg42, fz), _key_of(reg42, fa)))
    shutil.rmtree(j(other, "ZZZ"), ignore_errors=True)
    shutil.rmtree(j(other, "AAA"), ignore_errors=True)
    # (5) ANOTHER DRIVE'S KEY IN USE (PMSDRV-..., never in the 3.99.5 namespace) keeps its file when a
    # same-named file is added before it on that drive - only the registry holds it.
    gr = j(r, LG, "PS4", "GameR", "base.pkg")
    store5, places5 = S.AliasStore(j(base, "aliases-k5.json")), S.KeyPlaces(j(base, "keys-k5.json"))
    lib5 = S.Library(cfg)
    reg51, _a51, _l51 = _scan_with(lib5, [dq, dr], store5, places5)
    raa = put(j(r, LG, "PS4", "AAA", "base.pkg"), PB.cnt(title="Game RAA", title_id="CUSA00077"))
    sv5 = S.ServedLog(j(base, "served-k5.json"))
    sv5.begin(gr)
    reg52, _a52, _l52 = _scan_with(lib5, [dq, dr], store5, places5, sv5)
    sv5.end(gr)
    os.remove(raa)
    dk = [k for k in _key_of(reg51, gr) if k.startswith("PMSDRV-")]
    ok("keys: another drive's key in use keeps its file when a same-named file is added before it there",
       dk == ["PMSDRV-2222BBBB-base.pkg"] and nc(reg52.get(dk[0]) or "") == nc(gr)
       and _key_of(reg52, raa) == ["PMSDRV-2222BBBB-base.1.pkg"], (dk, reg52.get(dk[0]) if dk else None,
                                                                    _key_of(reg52, raa)))
    # (6) A SERVED HOMEBREW whose serve key happens to be a library file's old name is no library key: its
    # serve holds nothing, so no library file is renumbered and no old name is recorded.
    hb = put(j(base, "hb", "Homebrew-App.pkg"), b"\x00" * 32)
    P = S.payload_engine
    store6, places6 = S.AliasStore(j(base, "aliases-k6.json")), S.KeyPlaces(j(base, "keys-k6.json"))
    with Env().attr(P, "live_catalog", lambda cfg, web: ({"items": [{"kind": "homebrew", "id": "hbx",
                                                                     "size": 32}]}, "sig")) \
            .attr(P, "local_path", lambda cfg, it: hb).attr(P, "serve_key", lambda it: "base.pkg.2"):
        lib6 = S.Library(cfg)
        reg61, _a61, al61 = _scan_with(lib6, [dq, dr], store6, places6)
        sv6 = S.ServedLog(j(base, "served-k6.json"))
        sv6.begin(hb)
        reg62, _a62, al62 = _scan_with(lib6, [dq, dr], store6, places6, sv6)
        sv6.end(hb)
    ok("keys: a served homebrew whose serve key is an old library name moves no key and records no old name",
       al62 == al61 and _key_of(reg62, gb) == _key_of(reg61, gb) == ["base.pkg.1"]
       and nc(reg62.get("base.pkg.2") or "") == nc(hb), (sorted(set(al62.items()) ^ set(al61.items())),
                                                         _key_of(reg62, gb)))
    # (7) THE LAST LISTED FOLDER ON ANOTHER DRIVE is recorded like the others: a game copied there later
    # gets its drive key only - no old name, no alias.
    store7, places7 = S.AliasStore(j(base, "aliases-k7.json")), S.KeyPlaces(j(base, "keys-k7.json"))
    lib7 = S.Library(cfg)
    _r71, _a71, al71 = _scan_with(lib7, [dq, dr], store7, places7)
    gq2 = put(j(q, LG, "PS4", "GameQ2", "base.pkg"), PB.cnt(title="Game Q2", title_id="CUSA00088"))
    reg72, _a72, al72 = _scan_with(lib7, [dq, dr], store7, places7)
    os.remove(gq2)
    ok("keys: a file added later to the last listed folder on another drive gets its drive key only, no old name",
       nc(j(q, LG)) in places7.load() and _key_of(reg72, gq2) == ["PMSDRV-1111AAAA-base.1.pkg"] and al72 == al71,
       (sorted(places7.load()), _key_of(reg72, gq2), sorted(set(al72.items()) ^ set(al71.items()))))
    # (8) THE ORDER COMES BACK WHEN THE KEY IS IDLE, AT THAT MOMENT: a scan that held a key because it was
    # served makes the watch thread rescan at the first tick after the serve's 60 s - not at some later,
    # unrelated change.
    calm_watch()
    store8, places8 = S.AliasStore(j(base, "aliases-k8.json")), S.KeyPlaces(j(base, "keys-k8.json"))
    with Env().attr(PF, "DRIVES", FakeDrives([dq, dr])).attr(S, "ALIASES", store8) \
            .attr(S, "KEY_PLACES", places8):
        lib8 = S.Library(cfg)
        sv8 = S.ServedLog(j(base, "served-k8.json"))
        with Env().attr(S, "SERVED", sv8):
            lib8.scan(rename=False)
            sv8.begin(gb)
            lib8.scan(rename=False)
            held8 = set(lib8._held)
            scans = []
            real_scan = lib8.scan
            lib8.scan = lambda *a, **k: (scans.append(1), real_scan(*a, **k))[1]
            httpd = types.SimpleNamespace(cfg=cfg, library=lib8, queue=None)
            st = {"tick": 0, "memo": {}}
            st["last"] = S.library_signature(cfg, roots=S.cached_library_roots(), memo=st["memo"])
            d_busy = S.library_watch_tick(httpd, st, settle=0)
            sv8.end(gb)
            sv8.at[S.ServedLog._k(gb)] = time.time() - 120          # its 60 s are over
            d_idle = S.library_watch_tick(httpd, st, settle=0)
            d_after = S.library_watch_tick(httpd, st, settle=0)
    calm_watch()
    ok("watch: a key held while it was in use falls back at the next tick once it is not",
       "base.pkg.1" in held8 and not d_busy["rescanned"] and d_idle.get("held_ended") and d_idle["rescanned"]
       and not d_after["rescanned"] and not lib8._held and len(scans) == 1,
       (sorted(held8), d_busy, d_idle, d_after, scans))


# ------------------------------------------------------------------------------------------------ #
# walk: a Mutant Shop root is walked as pcfolders.walk_root walks it (F13, C4.6)                   #
# ------------------------------------------------------------------------------------------------ #
def t_walk():
    base = tmpdir("walk")
    shop = j(base, MS)
    game = put(j(shop, "PS4", "Some-Game.pkg"), PB.cnt(title="Some Game", title_id="CUSA00011"))
    hb = put(j(shop, "Homebrews", "PS5", "Internet Browser PS5", "InternetBrowser-PS5M.pkg"),
             PB.fih(title_id="MOUU12023", title="Internet Browser", content_type=PB.CT_PS5_APP,
                    content_flags=0x06020000, cid="IV9999-MOUU12023_00-XXXXXXXXXXXXXXXX",
                    content_version="01.000.000", required_fw="0x0000000000000000"))
    cfg = {"library": {"main_root": j(base, "elsewhere"), "local_paths": [shop]}}
    with Env(PMS_RENAME_START_S="0").attr(PF, "DRIVES", FakeDrives()):
        lib = S.Library(cfg)
        sig = S.library_signature(cfg)
        renamed = lib.normalise_pkg_names()
        games = lib.scan(rename=False)
    ok("walk: the renamer leaves a homebrew package under Mutant Shop\\Homebrews alone",
       os.path.isfile(hb) and not [x for x in renamed if "InternetBrowser" in x[0]], renamed)
    ok("walk: ...while it renames a game of the same root (rule 3, the control)",
       not os.path.isfile(game) and os.path.isfile(j(shop, "PS4", "Some-Game-CUSA00011.pkg")), renamed)
    ok("walk: the scan lists no homebrew package of a Mutant Shop root as a game",
       entry(games, "MOUU12023") is None and entry(games, "CUSA00011") is not None,
       [g.get("title_id") for g in games])
    ok("walk: the folder watcher's fingerprint skips it too",
       not [x for x in sig if isinstance(x[0], str) and "Homebrews" in x[0]]
       and [x for x in sig if isinstance(x[0], str) and x[0].endswith("Some-Game.pkg")], sig)
    # A library folder that is a drive root holds the Mutant Shop folder (and a 3.99.5 payload
    # folder): their payload side is never games - the scan, the renamer, the fingerprint.
    d = j(base, "D")
    g2 = put(j(d, MS, "Games", "PS4", "Drive-Game-CUSA00012.pkg"), PB.cnt(title="Drive Game", title_id="CUSA00012"))
    homes = [put(j(d, MS, sub, "PS4", "Some App", "Some App (MOUU12024).pkg"),
                 PB.cnt(title="Some App", title_id="MOUU12024", category="gd"))
             for sub in ("Homebrews", "Payloads", "Game Mods")]
    homes.append(put(j(d, LP, "Homebrews", "PS4", "Old App", "Old App (MOUU12025).pkg"),
                     PB.cnt(title="Old App", title_id="MOUU12025", category="gd")))
    cfg2 = {"library": {"main_root": j(base, "elsewhere2"), "local_paths": [d]}}
    with Env(PMS_RENAME_START_S="0").attr(PF, "DRIVES", FakeDrives()):
        lib2 = S.Library(cfg2)
        sig2 = S.library_signature(cfg2)
        renamed2 = lib2.normalise_pkg_names()
        games2 = lib2.scan(rename=False)
        reg2 = dict(lib2.file_registry)
    walked = set(nc(v) for v in reg2.values())
    ok("walk: a library folder that holds the Mutant Shop folder (a drive root) never walks its payload "
       "side nor a 3.99.5 payload folder - not the scan, the renamer or the fingerprint",
       all(os.path.isfile(h) and nc(h) not in walked for h in homes)
       and not [x for x in renamed2 if "App" in x[0]]
       and not [x for x in sig2 if isinstance(x[0], str) and "MOUU1202" in x[0]]
       and entry(games2, "MOUU12024") is None and entry(games2, "MOUU12025") is None
       and entry(games2, "CUSA00012") is not None and nc(g2) in walked,
       (renamed2, sorted(walked)))


# ------------------------------------------------------------------------------------------------ #
# serve: C4.8                                                                                      #
# ------------------------------------------------------------------------------------------------ #
class _Conn(object):
    def settimeout(self, v):
        pass


class _W(object):
    def __init__(self, exc=None, after=0, on_write=None):
        self.exc, self.after, self.n, self.data, self.on_write = exc, after, 0, b"", on_write

    def write(self, b):
        self.n += 1
        if self.on_write is not None:
            self.on_write(self.n)
        if self.exc is not None and self.n > self.after:
            raise self.exc
        self.data += b


class _BadFile(object):
    """A file whose second read fails the way a pulled drive fails."""

    def __init__(self, real):
        self.f, self.reads = open(real, "rb"), 0

    def seek(self, n):
        self.f.seek(n)

    def read(self, n):
        self.reads += 1
        if self.reads > 1:
            raise OSError(5, "The device is not ready")
        return self.f.read(n)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.f.close()


def _handler(srv, wfile):
    h = S.Handler.__new__(S.Handler)
    h.server, h.headers, h.wfile, h.connection = srv, {}, wfile, _Conn()
    h.client_address = ("127.0.0.1", 50000)
    h.send_response = lambda *a, **k: None
    h.send_header = lambda *a, **k: None
    h.end_headers = lambda *a, **k: None
    return h


def t_serve():
    base = tmpdir("serve")
    f = put(j(base, "Q", MS, "Games", "PS4", "Big-CUSA00020.pkg"), b"\x00" * (3 << 20))
    root = j(base, "Q", MS, "Games")
    srv = types.SimpleNamespace(cfg={"performance": {"serve_chunk_bytes": 1048576}}, transfers={},
                                library=types.SimpleNamespace(file_registry={"k.pkg": f}))
    with S._ROOTS_LOCK:
        keep = S._ROOTS.get("roots")
        S._ROOTS["roots"] = [PF._root(root, "games", key_serial="1111AAAA")]
    S.take_flagged()
    real_open = open
    del SAID[:]
    try:
        S.open = lambda p, m="r", *a, **k: _BadFile(p) if (m == "rb" and nc(p) == nc(f)) else real_open(p, m, *a, **k)
        err = None
        try:
            _handler(srv, _W())._serve_library("k.pkg")
        except Exception as e:                                        # noqa: BLE001
            err = e
        flagged = S.take_flagged()
        ok("serve: a read that fails flags its root and nothing escapes",
           err is None and nc(next(iter(flagged), "")) == nc(root)
           and [x for x in SAID if "became unreadable at 1048576" in x and "unplugged" in x],
           (err, flagged, SAID[-2:]))
        del S.open
        err = None
        try:
            _handler(srv, _W(ConnectionAbortedError(10053, "aborted"), after=1))._serve_library("k.pkg")
        except ConnectionAbortedError as e:
            err = e
        ok("serve: a console closing its end (ConnectionAbortedError on the write) flags nothing",
           isinstance(err, ConnectionAbortedError) and not S.take_flagged(), err)
    finally:
        if hasattr(S, "open") and S.open is not open:
            try:
                del S.open
            except AttributeError:
                pass
        with S._ROOTS_LOCK:
            S._ROOTS["roots"] = keep
    # A stream is RUNNING from its first byte to its last: asked a day later (no "served in the last
    # minute" left), it is busy while it streams and not once it ended.
    log = S.ServedLog(j(base, "served-run.json"))
    later = time.time() + 86400
    during = []
    with Env().attr(S, "SERVED", log):
        _handler(srv, _W(on_write=lambda n: during.append(nc(f) in log.busy(60, now=later))))._serve_library("k.pkg")
        after = nc(f) in log.busy(60, now=later)
    ok("serve: a stream counts as running from its first byte to its last (the served log)",
       during and all(during) and not after and log.served_within(f, 60), (during[:3], after))
    # a failed job whose drive left the bitmask
    q = S.Queue.__new__(S.Queue)
    said = []
    q._set = lambda t, **kw: (said.append(kw), t.update(kw))
    q.library = types.SimpleNamespace(file_registry={})
    S._SEEN_DRIVES["1111AAAA"] = ("Q:", "Seagate")
    with Env().attr(S, "_logical_drive_mask", lambda: (1 << 2)):            # C: only
        t1 = {"state": "error", "local_path": "Q:\\Mutant Shop\\Games\\PS4\\x.pkg", "msg": "x"}
        t2 = {"state": "error", "key": "PMSDRV-1111AAAA-x.pkg", "msg": "x"}
        t3 = {"state": "error", "local_path": "C:\\x.pkg", "msg": "x"}
        r1, r2, r3 = q._note_unplugged(t1), q._note_unplugged(t2), q._note_unplugged(t3)
    ok("serve: a failed job whose drive left the bitmask says so, and what to do",
       r1 and r2 and not r3
       and t1["msg"] == "Drive Q: (Seagate) was unplugged during the transfer. Plug it back in, then press Retry."
       and t2["msg"] == t1["msg"] and t3["msg"] == "x", (t1, t2, t3))


# ------------------------------------------------------------------------------------------------ #
# identity: the key still names the file the job was queued with                                  #
# ------------------------------------------------------------------------------------------------ #
def _other_letter(p):
    d = os.path.splitdrive(p)[0].upper()
    return ("Q:" if d != "Q:" else "R:") + os.path.splitdrive(p)[1]


def t_identity():
    base = tmpdir("ident")
    a = put(j(base, "Games", "PS5", "A-PPSA00001.ffpfsc"), b"a" * 100)
    b = put(j(base, "Games", "PS5", "B-PPSA00002.ffpfsc"), b"b" * 100)
    new = put(j(base, "Games", "PS5", "Renamed-PPSA00003.ffpfsc"), b"c" * 100)
    reg = {"A-PPSA00001.ffpfsc": a, "B-PPSA00002.ffpfsc": b, "Renamed-PPSA00003.ffpfsc": new}
    q = S.Queue.__new__(S.Queue)
    sets = []
    q._set = lambda t, **kw: (sets.append(kw), t.update(kw))
    q.library = types.SimpleNamespace(file_registry=reg)
    good = {"key": "A-PPSA00001.ffpfsc", "local_path": a.upper(), "lane": "mount"}
    pref = {"key": "A-PPSA00001.ffpfsc", "local_path": "\\\\?\\" + a, "lane": "mount"}
    ok("identity: case and a \\\\?\\ prefix never fail a good job",
       q._key_path_changed(good) is False and q._key_path_changed(pref) is False, (good, pref))
    bad = {"key": "A-PPSA00001.ffpfsc", "local_path": b, "lane": "mount", "cancel": False}
    seen = []
    with Env().attr(q, "_run_mount", lambda t: seen.append("mount")):
        q._run(bad)
    ok("identity: a key that now names another file fails the job before anything is served",
       bad.get("state") == "error" and bad.get("msg") == "The file this job was queued with has changed - queue it again."
       and not seen, (bad, seen))
    S.ALIASES.add(["Old-Name.ffpfsc"], j(base, "Games", "PS5", "Old-Name.ffpfsc"), new)
    ren = {"key": "Old-Name.ffpfsc", "local_path": j(base, "Games", "PS5", "Old-Name.ffpfsc"), "lane": "mount",
           "cancel": False}
    seen2 = []
    with Env().attr(q, "_run_mount", lambda t: seen2.append(t.get("local_path"))):
        q._run(ren)
    ok("identity: a file renamed since it was queued (an alias) is taken at its new name",
       seen2 == [new] and ren.get("state") != "error", (seen2, ren))
    # An alias that now names ANOTHER file while the one the job was queued with is still there: that
    # is a different file under an old name, never "the same file renamed".
    S.ALIASES.add(["Shifted.ffpfsc"], j(base, "Games", "PS5", "Shifted.ffpfsc"), b)
    sh = {"key": "Shifted.ffpfsc", "local_path": a, "lane": "mount", "cancel": False}
    seen3 = []
    with Env().attr(q, "_run_mount", lambda t: seen3.append(t.get("local_path"))):
        q._run(sh)
    ok("identity: an alias that names another file while the queued one is still there fails the job",
       sh.get("state") == "error" and not seen3 and sh.get("local_path") == a, (sh, seen3))
    # Finish moving after the job was queued: its path is the 3.99.5 folder's, the file is in Mutant Shop.
    moved = put(j(base, MS, "Games", "PS5", "M-PPSA00004.ffpfsc"), b"m" * 100)
    elsewhere = put(j(base, MS, "Games", "PS5", "N-PPSA00005.ffpfsc"), b"n" * 100)
    jr = {"drives": {"98907206": {"main": True, "steps": [
        {"id": "games", "from": j(base, LG), "to": j(base, MS, "Games"), "result": "moved", "why": ""}]}}}
    q.library = types.SimpleNamespace(file_registry={"M-PPSA00004.ffpfsc": moved,
                                                     "N-PPSA00005.ffpfsc": elsewhere})
    mv = {"key": "M-PPSA00004.ffpfsc", "local_path": j(base, LG, "PS5", "M-PPSA00004.ffpfsc"), "lane": "mount",
          "cancel": False}
    mvbad = {"key": "N-PPSA00005.ffpfsc", "local_path": j(base, LG, "PS5", "Other-PPSA00006.ffpfsc"),
             "lane": "mount", "cancel": False}
    seen4 = []
    keepj = S._MIGRATION.get("journal")
    S._MIGRATION["journal"] = jr
    try:
        with Env().attr(q, "_run_mount", lambda t: seen4.append(t.get("local_path"))):
            q._run(mv)
            q._run(mvbad)
    finally:
        S._MIGRATION["journal"] = keepj
    ok("identity: a job queued before Finish moving is taken at the moved file's new place",
       seen4 == [moved] and mv.get("state") != "error" and nc(mv.get("local_path")) == nc(moved)
       and mvbad.get("state") == "error", (seen4, mv, mvbad.get("state")))
    # A drive plugged back in under another letter: same serial in the key, same path below the drive.
    big = put(j(base, "R", MS, "Games", "PS5", "Big-PPSA00020.ffpfsc"), b"g" * 100)
    k = "PMSDRV-1111AAAA-Big-PPSA00020.ffpfsc"
    q.library = types.SimpleNamespace(file_registry={k: big})
    rl = {"key": k, "local_path": _other_letter(big), "lane": "mount", "cancel": False}
    seen5 = []
    with Env().attr(q, "_run_mount", lambda t: seen5.append(t.get("local_path"))):
        q._run(rl)
    ok("identity: a drive plugged back in under another letter keeps its jobs (same serial in the key, "
       "same path below the drive)",
       seen5 == [big] and rl.get("state") != "error", (seen5, rl))
    rl2 = {"key": k, "local_path": _other_letter(j(base, "R", MS, "Games", "PS5", "Other-PPSA00021.ffpfsc")),
           "lane": "mount", "cancel": False}
    seen6 = []
    with Env().attr(q, "_run_mount", lambda t: seen6.append(t.get("local_path"))):
        q._run(rl2)
    ok("identity: ...but a drive key whose path below the drive differs still fails",
       rl2.get("state") == "error" and not seen6, (rl2, seen6))


# ------------------------------------------------------------------------------------------------ #
# routes                                                                                           #
# ------------------------------------------------------------------------------------------------ #
class _Bridge(object):
    def __init__(self, devs):
        self.devs, self.ip, self.name = devs, "10.255.0.5", "PS5"

    def _shop(self, path, timeout=None, **k):
        return {"ps5": self.devs} if path == "/api/devices" else {}

    def platform_id(self):
        return "ps5"

    def helper_status(self):
        return {}


def _server(cfg, lib, fleet=None, queue=None):
    from http.server import ThreadingHTTPServer
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    srv.cfg, srv.library = cfg, lib
    srv.fleet = fleet or types.SimpleNamespace(consoles=[], bridge=lambda cid: None, ids=lambda: [],
                                               bridges={})
    srv.queue = queue or types.SimpleNamespace(snapshot=lambda: [], add=lambda t: "job-1", allow_ppc=False)
    srv.peers = types.SimpleNamespace(known=lambda: [], scan_async=lambda: None, scanning=False)
    srv.transfers, srv.hashes, srv.pl_gen = {}, {}, 0
    srv.engine = types.SimpleNamespace(rank=lambda: [], sources=[])
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _call(srv, path, body=None):
    url = "http://127.0.0.1:%d%s" % (srv.server_address[1], path)
    if body is None:
        req = urllib.request.Request(url)
    else:
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), method="POST",
                                     headers={"Content-Type": "application/json"})
    try:
        with _OPENER.open(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8"))
        except ValueError:
            return e.code, {}


def _route_block(fn, route):
    """The source of one route's block inside a dispatcher: from its `if path == "<route>":` to the next
    route of the same level."""
    src = inspect.getsource(fn)
    head = 'if path == "%s":' % route
    if head not in src:
        return ""
    return src.split(head, 1)[1].split('\n        if path == "', 1)[0]


def t_routes():
    cfg0, main, q, r, dq, dr = _roots_fixture()
    net = {"letter": "N:", "why": "network"}
    fd = FakeDrives([dq, dr], left_out=[net])
    calls = {"library_roots": 0, "payload_roots": 0, "probe": 0, "disk_usage": 0}
    real_lr, real_pr = PF.library_roots, PF.payload_roots

    def lr(*a, **k):
        calls["library_roots"] += 1
        return real_lr(*a, **k)

    def pr(*a, **k):
        calls["payload_roots"] += 1
        return real_pr(*a, **k)

    def probe(*a, **k):
        calls["probe"] += 1
        return {"drives": [], "left_out": [], "mask": 0, "at": 0.0}

    def du(*a, **k):
        calls["disk_usage"] += 1
        return real_du(*a, **k)
    real_du = shutil.disk_usage
    cfg = write_cfg(dict(cfg0, device={"id": "pcfs-routes", "name": "pcfs"}))
    devs = [{"id": "usb0", "label": "USB0", "fs": "msdosfs", "free": 1, "total": 2},
            {"id": "ext1", "label": "Extended", "free": 3, "total": 4}]
    br = _Bridge(devs)
    fleet = types.SimpleNamespace(consoles=[{"id": "ps5", "ip": br.ip, "platform": "ps5", "name": "PS5"}],
                                  bridge=lambda cid: br, ids=lambda: ["ps5"], bridges={"ps5": br})
    calm_watch()
    with Env().attr(PF, "DRIVES", fd):
        lib = S.Library(cfg)
        lib.scan()
        srv = _server(cfg, lib, fleet=fleet)
        try:
            with Env().attr(PF, "library_roots", lr).attr(PF, "payload_roots", pr) \
                    .attr(PF, "probe_drives", probe).attr(PF, "list_drives", probe).attr(shutil, "disk_usage", du):
                fd.ticks = 0
                c1, st = _call(srv, "/api/pc/storage")
                c2, dv = _call(srv, "/api/devices")
                c3, so = _call(srv, "/api/sources")
            ok("routes: no request asks pcfolders for the roots, probes a drive or measures a disk",
               c1 == 200 and c2 == 200 and c3 == 200 and calls == {"library_roots": 0, "payload_roots": 0,
                                                                   "probe": 0, "disk_usage": 0}
               and fd.ticks == 0, (c1, c2, c3, calls, fd.ticks))
            want_keys = {"main_root", "games_root", "payload_root", "library_roots", "payload_roots", "drives",
                         "left_out", "skipped", "network", "migration"}
            dqv = [d for d in st.get("drives") or [] if d.get("serial") == "1111AAAA"]
            ok("routes: GET /api/pc/storage says the folders and drives (C6), titles per drive",
               want_keys <= set(st) and nc(st.get("main_root")) == nc(main)
               and nc(st.get("games_root")) == nc(j(main, "Games"))
               and [nc(x["path"]) for x in st["library_roots"] if x.get("state") == "ok"][:1] == [nc(j(main, "Games"))]
               and dqv and dqv[0].get("titles") == 4 and dqv[0].get("use") is True
               and st.get("left_out") == [net], sorted(st))
            qpay = [x for x in st.get("payload_roots") or [] if x.get("root_id") == "1111AAAA"]
            ok("routes: /api/pc/storage's payload roots list another drive's payload folder (the scan's cache)",
               len(qpay) == 1 and nc(qpay[0].get("path")) == nc(j(q, MS)) and qpay[0].get("read_only") is True,
               st.get("payload_roots"))
            pcs = dv.get("pc") or []
            ok("routes: /api/devices keeps pc in its 3.99.5 shape (from the drive cache) and adds pc_drives",
               isinstance(pcs, list) and all(set(x) == {"id", "label", "path", "kind", "free", "total"} for x in pcs)
               and [x.get("id") for x in pcs] == ["N:", "Q:", "R:"]
               and [(x.get("free"), x.get("total")) for x in pcs] == [(None, None), (1000, 2000), (1000, 2000)]
               and [d.get("serial") for d in dv.get("pc_drives") or []] == ["1111AAAA", "2222BBBB"],
               (pcs, dv.get("pc_drives")))
            cdev = ((dv.get("consoles") or [{}])[0].get("devices") or [])
            ok("routes: /api/devices passes each console device's fs through (\"\" when it names none)",
               [d.get("fs") for d in cdev] == ["msdosfs", ""] and [d.get("fs") for d in dv.get("ps5") or []]
               == ["msdosfs", ""], cdev)
            paths_ok = [nc(x) for x in (so.get("local_paths") or [])] == [nc(j(main, "Games")), nc(j(q, MS, "Games")),
                                                                         nc(j(r, MS, "Games"))]
            ok("routes: /api/sources and /api/devices name the walked roots (strings, the 3.99.5 shape) and the "
               "Root objects", paths_ok and so.get("library_roots") and dv.get("library_paths") == so.get("local_paths")
               and dv.get("library_roots"), (so.get("local_paths"), dv.get("library_paths")))
            hp = S.library_path_strings(cfg)
            hsrv = _server(cfg, lib)                    # no console: health answers from this PC alone
            try:
                with Env().attr(PF, "library_roots", lr).attr(PF, "payload_roots", pr):
                    n0 = dict(calls)
                    ch, he = _call(hsrv, "/api/health")
            finally:
                hsrv.shutdown()
                hsrv.server_close()
            ok("routes: /api/health's library_paths come from the same cache (no folder statted)",
               ch == 200 and [nc(x) for x in he.get("library_paths") or []] == [nc(x) for x in hp]
               and [nc(x) for x in hp] == [nc(x) for x in so.get("local_paths") or []]
               and [x.get("path") for x in he.get("library_roots") or []][:1] == [j(main, "Games")]
               and calls == n0
               and "library_path_strings(srv.cfg)" in _route_block(S.Handler._do_GET, "/api/health"),
               (ch, he.get("library_paths"), hp))
            # POST /api/pc/drives
            calm_watch()
            c, a = _call(srv, "/api/pc/drives", {"serial": "1111aaaa", "use": False})
            poked = S._WATCH_POKE.is_set()
            bad1 = _call(srv, "/api/pc/drives", {"serial": "zz", "use": False})
            bad2 = _call(srv, "/api/pc/drives", {"serial": "1111AAAA", "use": "no"})
            ok("routes: POST /api/pc/drives keeps the choice by volume serial in library.drives and wakes the "
               "watch thread", c == 200 and a.get("ok") is True and cfg["library"].get("drives", {}).get("1111AAAA")
               == {"use": False} and poked and bad1[0] == 400 and bad2[0] == 400,
               (c, a, cfg["library"].get("drives"), poked, bad1, bad2))
            # ...and Settings' next look says so at once (no watch tick in between)
            c4, st4 = _call(srv, "/api/pc/storage")
            qv = [d for d in st4.get("drives") or [] if d.get("serial") == "1111AAAA"]
            qroot = [x for x in st4.get("library_roots") or [] if nc(x.get("path")) == nc(j(q, MS, "Games"))]
            ok("routes: GET /api/pc/storage right after POST /api/pc/drives says the new choice (no watch tick "
               "between)", c4 == 200 and qv and qv[0].get("use") is False and qroot
               and qroot[0].get("state") == "off", (qv, qroot))
            # ...and the library follows at the next tick, also with "Watch this folder" off
            cfg["maintenance"] = {"auto_rescan": False}
            try:
                gen0 = lib.gen
                did = S.library_watch_tick(srv, {"tick": 0, "memo": {}}, settle=0)
            finally:
                cfg.pop("maintenance", None)
            ok("routes: a drive switched off leaves the library at the next watch tick, also with Watch this "
               "folder off",
               did.get("rescanned") and lib.gen == gen0 + 1 and entry(lib.games, "CUSA00006") is None
               and "PMSDRV-1111AAAA-Only-On-Q-CUSA00006.pkg" not in lib.file_registry
               and entry(lib.games, "CUSA00002") is not None, (did, lib.gen - gen0))
            # the main drive is always used
            ml = PF.main_drive(cfg)[:2].upper()
            fd.list.append(drive(ml, j(WORK, "maindrv") + os.sep, "ABCD0001", "Windows", shop=False))
            before = json.dumps(cfg["library"].get("drives"), sort_keys=True)
            cm, am = _call(srv, "/api/pc/drives", {"serial": "ABCD0001", "use": False})
            fd.list.pop()
            ok("routes: POST /api/pc/drives refuses switching the main drive off (400), the config unchanged",
               cm == 400 and am.get("error") == "main_drive"
               and json.dumps(cfg["library"].get("drives"), sort_keys=True) == before, (cm, am))
            calm_watch()
            # POST /api/pc/drives/folder
            fresh = j(WORK, "freshdrive") + os.sep
            os.makedirs(fresh)
            fd.list.append(drive("T:", fresh, "3333CCCC", "New", shop=False))
            c, a = _call(srv, "/api/pc/drives/folder", {"serial": "3333CCCC"})
            made = all(os.path.isdir(j(fresh, MS, "Games", p)) for p in ("PS4", "PS5"))
            ok("routes: /api/pc/drives/folder makes <X:>\\Mutant Shop\\Games\\PS4|PS5 on a listed drive",
               c == 200 and a.get("ok") and made and nc(a.get("path")) == nc(j(fresh, MS, "Games")), (c, a))
            c5, st5 = _call(srv, "/api/pc/storage")
            tv = [d for d in st5.get("drives") or [] if d.get("serial") == "3333CCCC"]
            troot = [x for x in st5.get("library_roots") or [] if nc(x.get("path")) == nc(j(fresh, MS, "Games"))]
            ok("routes: GET /api/pc/storage right after /api/pc/drives/folder lists the new folder (no probe "
               "between)",
               c5 == 200 and tv and nc(tv[0].get("folder")) == nc(j(fresh, MS, "Games")) and tv[0].get("use") is True
               and troot and troot[0].get("state") == "ok" and S._WATCH_RESCAN[0] and fd.forced == 0,
               (tv, troot, S._WATCH_RESCAN[0]))
            calm_watch()
            unl = j(WORK, "unlisted") + os.sep
            c1, a1 = _call(srv, "/api/pc/drives/folder", {"serial": "DEADBEEF", "root": unl})
            c2, a2 = _call(srv, "/api/pc/drives/folder", {"serial": "N:"})
            ok("routes: /api/pc/drives/folder refuses a drive discovery did not list, and a network drive",
               c1 == 400 and c2 == 400 and a1.get("ok") is False and not os.path.exists(unl), (c1, a1, c2, a2))
            # POST /api/library/prepare ignores a body root
            other = j(WORK, "prepare-elsewhere")
            c, a = _call(srv, "/api/library/prepare", {"root": other})
            ok("routes: /api/library/prepare ignores a body root and makes the main tree",
               c == 200 and not os.path.exists(other) and nc(a.get("root")) == nc(main)
               and all(os.path.isdir(j(main, d)) for d in PF.MAIN_TREE), (c, a))
            # POST /api/open-folder
            opened = []
            with Env().attr(S.os, "startfile", lambda p: opened.append(p)).attr(S.sys, "platform", "win32"):
                _call(srv, "/api/open-folder", {})
                _call(srv, "/api/open-folder", {"folder": "games"})
                _call(srv, "/api/open-folder", {"serial": "1111AAAA"})
            ok("routes: /api/open-folder opens the main folder, or the games folder when asked",
               [nc(x) for x in opened] == [nc(main), nc(j(main, "Games")), nc(j(q, MS))], opened)
            # federation_self: a 3.99.5 peer reads storage.free/total; a newer one its drives too
            keepfs = S.payload_engine.fleet_summary
            S.payload_engine.fleet_summary = lambda c, w: []
            try:
                fdoc = S.federation_self(types.SimpleNamespace(cfg=cfg, library=lib, peers=None,
                                                               fleet=types.SimpleNamespace(consoles=[])))
            finally:
                S.payload_engine.fleet_summary = keepfs
            fst = fdoc.get("storage") or {}
            ok("routes: federation_self.storage keeps free/total at the top (what 3.99.5 reads) and adds a "
               "drives list",
               "free" in fst and "total" in fst and isinstance(fst.get("drives"), list) and fst["drives"]
               and fst["drives"][0].get("main") is True, fst)
        finally:
            srv.shutdown()
            srv.server_close()
    # build_storage over three kinds of peer, and the start-up banner
    peers = [
        {"online": True, "id": "p-old", "name": "Old", "counts": {"total": 2, "bytes": 10},
         "storage": {"free": 5, "total": 9}},
        {"online": True, "id": "p-new", "name": "New", "counts": {"total": 2, "bytes": 10},
         "storage": {"free": 5, "total": 9, "drives": [{"letter": "C:", "main": True, "free": 5, "total": 9,
                                                         "titles": 2}]}},
        {"online": True, "id": "p-bad", "name": "Bad", "counts": {"total": 2, "bytes": 10}, "storage": {"drives": 5}},
        {"online": True, "id": "p-bad2", "name": "Bad2", "counts": {"total": 2, "bytes": 10}, "storage": [1, 2]},
    ]
    bsrv = types.SimpleNamespace(cfg={"companion": {"port": 8710}, "device": {"id": "pcfs-bs", "name": "t"},
                                      "library": {}},
                                 library=types.SimpleNamespace(games=[]), peers=types.SimpleNamespace(known=lambda: peers))
    try:
        bs = S.build_storage(bsrv, None, None, console_online=False)
        err = None
    except Exception as e:                                            # noqa: BLE001
        bs, err = {}, e
    tiles = dict((d.get("label"), d) for d in (bs.get("drives") or []) if d.get("kind") == "pc")
    ok("routes: build_storage reads a 3.99.5 peer, a 4.0.0 peer and malformed ones (never a failed "
       "/api/storage)",
       err is None and tiles.get("Old", {}).get("pc_drives") == [] and tiles.get("Old", {}).get("free") == 5
       and len(tiles.get("New", {}).get("pc_drives") or []) == 1 and tiles.get("Bad", {}).get("pc_drives") == []
       and tiles.get("Bad2", {}).get("pc_drives") == [] and tiles.get("Bad2", {}).get("free") is None,
       (err, tiles))
    bcfg = {"library": {"main_root": main, "local_paths": []}}
    empty = S.library_boot_line(types.SimpleNamespace(is_empty=True, games=[]), bcfg)
    full = S.library_boot_line(types.SimpleNamespace(is_empty=False, games=[1, 2]), bcfg)
    ok("routes: the start-up banner tells an empty library where its games go",
       j(main, "Games", "PS4") in empty and j(main, "Games", "PS5") in empty and "local_paths" not in empty
       and full == " Library:   2 title(s)" and "print(library_boot_line(library, cfg))" in inspect.getsource(S.main),
       (empty, full))


# ------------------------------------------------------------------------------------------------ #
# copy: every destination of a copy from another PC is pcfolders.copy_dest                         #
# ------------------------------------------------------------------------------------------------ #
def t_copy():
    base = tmpdir("copy")
    main = j(base, "main")
    cfg = write_cfg({"library": {"main_root": main, "local_paths": []}, "device": {"id": "pcfs-copy"}})
    added = []
    queue = types.SimpleNamespace(add=lambda t: (added.append(t), "job-%d" % len(added))[1],
                                  snapshot=lambda: [], allow_ppc=False)
    lib = types.SimpleNamespace(file_registry={}, file_sizes={}, games=[], gen=0, scan=lambda: None)
    srv = _server(cfg, lib, queue=queue)
    fed = {"games": [{"title_id": "PPSA00042", "name": "Far Game", "platform": "PS5", "source_pc": "Other",
                      "base": [{"install_key": "Far.pkg", "kind": "base", "file": "Far.pkg", "platform": "PS5",
                                "peer_url": "http://10.255.0.80:8710/library/Far.pkg", "size": 5}],
                      "updates": [], "dlc": []}]}
    try:
        with Env().attr(S, "build_federated_library", lambda s: fed):
            c, a = _call(srv, "/api/transfer", {"install_key": "Far.pkg"})
    finally:
        srv.shutdown()
        srv.server_close()
    ok("copy: /api/transfer queues the copy into copy_dest (<games root>\\PS5)",
       c == 200 and len(added) == 1 and nc(added[0].get("dest")) == nc(j(main, "Games", "PS5"))
       and added[0].get("plat") == "PS5", (c, a, added))
    # the lane asks copy_dest when it runs: a row queued with an old destination lands in the new place
    q = S.Queue.__new__(S.Queue)
    q.cfg = cfg
    q._set = lambda t, **kw: t.update(kw)
    old_dest = j(base, "Mutant Games-was", "PS5")
    t = {"id": "c1", "url": "http://127.0.0.1:9/library/x.pkg", "dest": old_dest, "plat": "PS5",
         "file": "x.pkg", "cancel": False, "state": "claimed", "console": ""}
    q._run_pc_copy(t)
    ok("copy: the pc-copy lane asks copy_dest when it runs (a job queued before the folders moved lands "
       "in the new place)", os.path.isdir(j(main, "Games", "PS5")) and not os.path.exists(old_dest), t)
    src = io.open(SERVER_PATH, encoding="utf-8").read()
    n_dest = src.count("pcfolders.copy_dest(")
    ok("copy: the transfer route, the peer-mount fallback, the peer backup and the pc-copy lane all ask "
       "pcfolders.copy_dest (and nothing builds a copy destination from LIBRARY_ROOT)",
       n_dest == 4 and "copy_root(" not in src and 'get("root") or LIBRARY_ROOT' not in src
       and "os.path.join(LIBRARY_ROOT" not in src, n_dest)
    # While the main drive's move waits (a file of the 3.99.5 folder in use at the start), nothing is
    # created under the new name: a copy lands in 3.99.5's games folder, which the move takes along.
    fake = j(base, "fakeT")
    put(j(fake, LG, "PS4", "Here-CUSA00090.pkg"), b"\x00" * 64)
    put(j(fake, LP, "Payloads", "PS5", "g", "x.elf"), b"\x7fELF")
    with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION="1"):
        wcfg = write_cfg({"library": {"local_paths": [j(fake, LG)]}, "device": {"id": "pcfs-copy2"}})
        dest = PF.copy_dest(wcfg, "PS5")
        q2 = S.Queue.__new__(S.Queue)
        q2.cfg = wcfg
        q2._set = lambda t, **kw: t.update(kw)
        t2 = {"id": "c2", "url": "http://127.0.0.1:9/library/y.pkg", "dest": j(fake, MS, "Games", "PS5"),
              "plat": "PS5", "file": "y.pkg", "cancel": False, "state": "claimed", "console": ""}
        q2._run_pc_copy(t2)
    ok("copy: while the main drive's move waits, a copy lands in 3.99.5's games folder and nothing is made "
       "under the new name",
       nc(dest) == nc(j(fake, LG, "PS5")) and os.path.isdir(j(fake, LG, "PS5"))
       and not os.path.exists(j(fake, MS)), (dest, os.listdir(fake)))


# ------------------------------------------------------------------------------------------------ #
# folders                                                                                          #
# ------------------------------------------------------------------------------------------------ #
def t_folders():
    base = tmpdir("folders")
    main, pay, custom = j(base, "main"), j(base, "pay"), j(base, "custom-not-there")
    cfg = {"library": {"main_root": main, "local_paths": [custom]}, "payloads": {"root": pay}}
    made = S.ensure_all_folders(cfg)
    ok("folders: ensure_all_folders makes the main tree and the payload layout, never a configured custom "
       "folder",
       all(os.path.isdir(j(main, d)) for d in PF.MAIN_TREE)
       and os.path.isdir(j(pay, "Payloads", "PS5")) and not os.path.exists(custom) and made,
       (made, os.path.exists(custom)))
    main2 = j(base, "main2")
    c = {"library": {"main_root": main2, "local_paths": ["X:\\kept"]}}
    out = S._adopt_library_root(c)
    ok("folders: _adopt_library_root adds nothing to the config and makes the main tree",
       out["library"]["local_paths"] == ["X:\\kept"] and os.path.isdir(j(main2, "Games", "PS4")),
       out["library"])


# ------------------------------------------------------------------------------------------------ #
# migrate                                                                                          #
# ------------------------------------------------------------------------------------------------ #
def _listing(root):
    out = {}
    for dp, dn, fn in os.walk(root):
        for n in dn + fn:
            p = j(dp, n)
            st = os.lstat(p)
            out[os.path.relpath(p, root)] = (os.path.isdir(p), st.st_size, st.st_mtime_ns)
    return out


def _hash_key(p):
    st = os.stat(p)
    return "%s|%d|%d" % (p, st.st_size, int(st.st_mtime))


def t_migrate():
    calm_watch()
    base = tmpdir("migrate")
    fake = j(base, "fakeC")
    g1 = put(j(fake, LG, "PS4", "Racer", "Test-Racer-CUSA00002.pkg"), PB.cnt(title="Test Racer", title_id="CUSA00002"))
    put(j(fake, LP, "Payloads", "PS5", "grp", "x.elf"), b"\x7fELF")
    with io.open(S.HASH_CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump({_hash_key(g1): "ab" * 32}, f)
    S.ALIASES.forget_cache()
    S.ALIASES.add(["Old-Racer.pkg"], j(fake, LG, "PS4", "Racer", "Old-Racer.pkg"), g1)
    jp = drop_journal()
    cfg = write_cfg({"library": {"local_paths": [j(fake, LG)]}, "device": {"id": "pcfs-migrate"}})
    order = []

    def spy(name, fn):
        def f(*a, **k):
            order.append(name)
            return fn(*a, **k)
        return f
    with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION=None):
        nothing = S.migrate_main_drive(cfg)
        untouched = os.path.isdir(j(fake, LG)) and not os.path.exists(j(fake, MS))
    ok("migrate: without may_migrate() nothing moves (a test that did not ask, a source run)",
       nothing is None and untouched and not os.path.exists(jp), nothing)
    # While the move waits, "Create folders" makes nothing under the new name and says why.
    psrv = _server(cfg, types.SimpleNamespace(scan=lambda *a, **k: None))
    try:
        with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION="1"):
            cp, ap = _call(psrv, "/api/library/prepare", {})
    finally:
        psrv.shutdown()
        psrv.server_close()
    ok("migrate: while the move waits, /api/library/prepare makes nothing under the new name and says what "
       "to do", cp == 200 and ap.get("ok") is False and ap.get("deferred") is True
       and ap.get("message") == S.MOVE_WAITS_SENTENCE and not os.path.exists(j(fake, MS)), (cp, ap))
    kept_out = []
    real_migrate = PF.migrate

    def mig_spy(*a, **k):
        kept_out.append(list(k.get("keep_out") or ()))
        return real_migrate(*a, **k)
    with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION="1") \
            .attr(PF, "downgrade_safe_config", spy("config", PF.downgrade_safe_config)) \
            .attr(S, "save_config", spy("save", S.save_config)) \
            .attr(PF, "rewrite_hash_paths", spy("hashes", PF.rewrite_hash_paths)) \
            .attr(PF, "write_journal", spy("journal", PF.write_journal)) \
            .attr(PF, "migrate", mig_spy):
        res = S.migrate_main_drive(cfg)
        first = list(order)
        del order[:]
        before = _listing(fake)
        cfg_mt = os.stat(S.CONFIG_PATH).st_mtime_ns
        jr_mt = os.stat(jp).st_mtime_ns if os.path.exists(jp) else None
        S.migrate_main_drive(cfg)
        second = list(order)
        after = _listing(fake)
    run = (res or {}).get("run") or {}
    ok("migrate: the main drive moves in the C3 order - migrate, then the downgrade-safe config, its save, "
       "the hashes, the journal", first == ["config", "save", "hashes", "journal"]
       and run.get("state") == "done" and os.path.isfile(j(fake, MS, "Games", "PS4", "Racer", "Test-Racer-CUSA00002.pkg"))
       and os.path.isfile(j(fake, MS, "Payloads", "PS5", "grp", "x.elf")), (first, run.get("state")))
    ok("migrate: the main drive's move keeps the app's own folder and config out (HERE, CONFIG_PATH)",
       kept_out and all(nc(S.HERE) in [nc(x) for x in ko] and nc(S.CONFIG_PATH) in [nc(x) for x in ko]
                        for ko in kept_out), kept_out)
    disk = json.load(io.open(S.CONFIG_PATH, encoding="utf-8"))
    ok("migrate: the config is downgrade-safe after the move and saved (local_paths, payloads.root, "
       "config_rev 2)",
       [nc(x) for x in disk.get("library", {}).get("local_paths") or []] == [nc(j(fake, MS, "Games"))]
       and nc((disk.get("payloads") or {}).get("root")) == nc(j(fake, MS)) and disk.get("config_rev") == 2,
       disk.get("library"))
    hashes = json.load(io.open(S.HASH_CACHE_PATH, encoding="utf-8"))
    ok("migrate: hashes.json follows the moved files",
       list(hashes) and all(nc(k.rsplit("|", 2)[0]).startswith(nc(j(fake, MS, "Games"))) for k in hashes), hashes)
    S.ALIASES.forget_cache()
    ok("migrate: an alias that named a moved file names it at its new place",
       nc(S.ALIASES.path_of("Old-Racer.pkg")) == nc(j(fake, MS, "Games", "PS4", "Racer", "Test-Racer-CUSA00002.pkg")),
       S.ALIASES.path_of("Old-Racer.pkg"))
    ok("migrate: a restart changes nothing - no save, no hash rewrite, no journal write, the drive as it was",
       second == ["config"] and before == after and os.stat(S.CONFIG_PATH).st_mtime_ns == cfg_mt
       and jr_mt is not None and os.stat(jp).st_mtime_ns == jr_mt, (second,))
    # another drive, from the watch thread: never under a transfer
    qd = j(base, "Q") + os.sep
    qg = put(j(qd, LG, "PS5", "Far-PPSA00031.pkg"), b"\x00" * 64)
    dq = drive("Q:", qd, "1111AAAA", "Seagate", shop=False, legacy=True)
    holding = [{"state": "transferring", "local_path": qg}]
    httpd = types.SimpleNamespace(cfg=cfg, library=None, queue=types.SimpleNamespace(snapshot=lambda: holding))
    with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION="1").attr(PF, "DRIVES", FakeDrives([dq])):
        S._OTHER_DRIVES_TRIED.clear()
        w1 = S.migrate_other_drives(httpd)
        waited = os.path.isfile(qg)
        # ...and from the watch thread's own tick, with no change of the drive list in between: the
        # tick while the job runs moves nothing, the first tick after it does.
        S._OTHER_DRIVES_TRIED.clear()
        whttpd = types.SimpleNamespace(cfg=cfg, queue=httpd.queue,
                                       library=types.SimpleNamespace(scan=lambda *a, **k: None, gen=0,
                                                                     _busy_paths=lambda: set()))
        ticked = []
        wst = {"tick": 5, "memo": {}}
        ticked.append(S.library_watch_tick(whttpd, wst, settle=0)["migrated"])
        holding[0]["state"] = "playable"
        ticked.append(S.library_watch_tick(whttpd, wst, settle=0)["migrated"])
        w2 = [S.migration_journal()] if ticked[-1] else []
    ok("migrate: another drive's folders wait while a job holds a file there, then move from the watch "
       "thread", w1 == [] and waited and len(w2) == 1 and ticked == [0, 1]
       and os.path.isfile(j(qd, MS, "Games", "PS5", "Far-PPSA00031.pkg")) and not os.path.exists(j(qd, LG))
       and (S.migration_journal().get("drives") or {}).get("1111AAAA", {}).get("state") == "done",
       (w1, w2 and (w2[0].get("run") or {}).get("state")))
    _migrate_busy(base, fake, cfg)
    _migrate_main_and_switch(base, fake, cfg)
    _migrate_repair(base)
    _migrate_one_mover(base)
    # organize: refused while a job holds a file under a folder it would move
    fake2 = j(base, "fakeD")
    held = put(j(fake2, LG, "PS4", "Held-CUSA00040.pkg"), b"\x00" * 64)
    cfg2 = write_cfg({"library": {"local_paths": [j(fake2, LG)]}, "device": {"id": "pcfs-organize"}})
    tasks = [{"state": "transferring", "local_path": held}]
    srv = types.SimpleNamespace(cfg=cfg2, library=types.SimpleNamespace(_busy_paths=lambda: set(),
                                                                       scan=lambda: None),
                                queue=types.SimpleNamespace(snapshot=lambda: tasks))
    with Env(PMS_SYSTEM_DRIVE=fake2 + os.sep, PMS_ALLOW_MIGRATION="1").attr(PF, "DRIVES", FakeDrives()):
        c1 = S.pc_organize(srv)
        still = os.path.isfile(held)
        tasks[0]["state"] = "error"
        c2 = S.pc_organize(srv)
    with Env(PMS_SYSTEM_DRIVE=fake2 + os.sep, PMS_ALLOW_MIGRATION=None).attr(PF, "DRIVES", FakeDrives()):
        c3 = S.pc_organize(srv)
    ok("routes: /api/pc/organize refuses (409) while a job holds a file under a folder it would move",
       c1[1] == 409 and c1[0].get("message") == "A transfer is running - try again when it ends." and still
       and c2[1] == 200 and os.path.isfile(j(fake2, MS, "Games", "PS4", "Held-CUSA00040.pkg"))
       and c3[1] == 409 and c3[0].get("error") == "not_allowed", (c1, c2[1], c3))
    m = inspect.getsource(S.main)
    i_guard, i_mig, i_adopt, i_srv = (m.find("_already_running("), m.find("migrate_main_drive(cfg)"),
                                      m.find("_adopt_library_root(cfg)"), m.find("CompanionServer("))
    ok("migrate: main() moves the main drive right after the single-instance guard, before anything reads "
       "or makes a folder and before the HTTP server", 0 <= i_guard < i_mig < i_adopt < i_srv, (i_guard, i_mig, i_adopt))
    calm_watch()


def _migrate_busy(base, fake, cfg):
    """C3: another drive's folders and Finish moving wait for a job that names its file by KEY only
    (the install lane), for a serve in the last 60 s (served.json of the previous run included) and
    for a stream still running; then Finish moving moves the live hash cache with the files."""
    kd = j(base, "K") + os.sep
    kf = put(j(kd, LG, "PS5", "Kf-PPSA00050.pkg"), b"\x00" * 64)
    dk = drive("K:", kd, "3333CCCC", "Ext", shop=False, legacy=True)
    fd = FakeDrives([dk])
    key_task = [{"state": "transferring", "key": "Kf-PPSA00050.pkg"}]
    kq = types.SimpleNamespace(snapshot=lambda: key_task)
    klib = S.Library(cfg)
    klib.file_registry = {"Kf-PPSA00050.pkg": kf}
    klib.queue = kq
    ksrv = types.SimpleNamespace(cfg=cfg, library=klib, queue=kq)
    with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION="1").attr(PF, "DRIVES", fd):
        S._OTHER_DRIVES_TRIED.clear()
        w = S.migrate_other_drives(ksrv)
        o = S.pc_organize(ksrv)
    ok("migrate: a job that names its file only by library key holds another drive's move, and Finish "
       "moving answers 409", w == [] and o[1] == 409 and os.path.isfile(kf), (w, o[1]))
    key_task[0]["state"] = "playable"
    plain = types.SimpleNamespace(cfg=cfg, library=None, queue=types.SimpleNamespace(snapshot=lambda: []))
    log1 = S.ServedLog(j(base, "served-now.json"))
    log1.note(kf)
    prev = j(base, "served-prev.json")
    with io.open(prev, "w", encoding="utf-8") as f:
        json.dump({nc(kf): time.time() - 5}, f)
    log2 = S.ServedLog(prev)                       # a new run: the file not read yet
    got = []
    for log in (log1, log2):
        with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION="1").attr(PF, "DRIVES", fd) \
                .attr(S, "SERVED", log):
            S._OTHER_DRIVES_TRIED.clear()
            got.append((S.migrate_other_drives(plain), S.pc_organize(plain)[1], os.path.isfile(kf)))
    ok("migrate: a serve in the last 60 s holds another drive's move and Finish moving (409) - also one "
       "the previous run recorded in served.json", got == [([], 409, True), ([], 409, True)], got)
    # A stream that started an hour ago and still runs; then it ends and Finish moving goes - with the
    # live hash cache of the server, which follows the moved file (and is saved).
    log3 = S.ServedLog(j(base, "served-run.json"))
    long_ago = time.time() - 3600
    log3.begin(kf, now=long_ago)
    live = {_hash_key(kf): "cd" * 32}
    with io.open(S.HASH_CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(live, f)
    lsrv = types.SimpleNamespace(cfg=cfg, hashes=live, library=types.SimpleNamespace(scan=lambda *a, **k: None),
                                 queue=types.SimpleNamespace(snapshot=lambda: []))
    calm_watch()
    with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION="1").attr(PF, "DRIVES", fd) \
            .attr(S, "SERVED", log3):
        S._OTHER_DRIVES_TRIED.clear()
        running = S.pc_organize(lsrv)
        log3.end(kf, now=long_ago)
        fd.forced = fd.ticks = 0
        done = S.pc_organize(lsrv)
        probed = (fd.ticks, fd.forced)
        reprobe = S._WATCH_REPROBE[0] and S._WATCH_POKE.is_set()
    moved = j(kd, MS, "Games", "PS5", "Kf-PPSA00050.pkg")
    ok("migrate: a stream still running (started over a minute ago) holds Finish moving (409); ended, the "
       "move goes", running[1] == 409 and done[1] == 200 and os.path.isfile(moved) and not os.path.exists(j(kd, LG)),
       (running[1], done[1]))
    ok("migrate: Finish moving leaves the drive probe to the watch thread (no probe inside the request)",
       done[1] == 200 and probed == (0, 0) and reprobe, (probed, reprobe))
    disk = json.load(io.open(S.HASH_CACHE_PATH, encoding="utf-8")) if os.path.isfile(moved) else {}
    nk = _hash_key(moved) if os.path.isfile(moved) else ""
    hashed = []
    real_sha = S.hashlib.sha256

    def counting_sha(*a, **k):
        hashed.append(1)
        return real_sha(*a, **k)
    sha = None
    if nk:
        with Env().attr(S.hashlib, "sha256", counting_sha):
            sha = S.sha256_of(moved, live)
    disk2 = json.load(io.open(S.HASH_CACHE_PATH, encoding="utf-8")) if nk else {}
    ok("migrate: Finish moving moves the live hash cache with the files and saves it - no stale write-back, "
       "no re-hash",
       nk and list(live) == [nk] and disk.get(nk) == "cd" * 32 and sha == "cd" * 32 and not hashed
       and list(disk2) == [nk], (sorted(live), sorted(disk), hashed))
    calm_watch()


def _migrate_main_and_switch(base, fake, cfg):
    """The main drive is never moved from the watch thread as another drive; a drive switched off and
    on again moves at the next tick."""
    fm = j(base, "fakeM")
    put(j(fm, LG, "PS4", "Main-CUSA00060.pkg"), b"\x00" * 64)
    put(j(fm, LP, "Payloads", "PS5", "g", "m.elf"), b"\x7fELF")
    plain = types.SimpleNamespace(cfg=cfg, library=None, queue=types.SimpleNamespace(snapshot=lambda: []))
    with Env(PMS_SYSTEM_DRIVE=fm + os.sep, PMS_ALLOW_MIGRATION="1"):
        ml = PF.main_drive(cfg)[:2].upper()
        dm = drive(ml, fm + os.sep, "ABCD0002", "Windows", shop=False, legacy=True)
        S._OTHER_DRIVES_TRIED.clear()
        out = S.migrate_other_drives(plain, drives=[dm])
    ok("migrate: the main drive is never moved from the watch thread as another drive",
       out == [] and os.path.isdir(j(fm, LG)) and os.path.isdir(j(fm, LP)) and not os.path.exists(j(fm, MS))
       and "ABCD0002" not in ((S.migration_journal() or {}).get("drives") or {}), (out, os.listdir(fm)))
    ld = j(base, "L") + os.sep
    lf = put(j(ld, LG, "PS5", "Lf-PPSA00070.pkg"), b"\x00" * 64)
    dl = drive("L:", ld, "4444DDDD", "Stick", shop=False, legacy=True)
    cfg.setdefault("library", {})["drives"] = {"4444DDDD": {"use": False}}
    with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION="1"):
        S._OTHER_DRIVES_TRIED.clear()
        off = S.migrate_other_drives(plain, drives=[dl])
        still = os.path.isfile(lf)
        cfg["library"]["drives"] = {"4444DDDD": {"use": True}}
        on = S.migrate_other_drives(plain, drives=[dl])
    cfg["library"].pop("drives", None)
    ok("migrate: a drive switched off and on again is moved at the next tick",
       len(off) == 1 and still and len(on) == 1 and os.path.isfile(j(ld, MS, "Games", "PS5", "Lf-PPSA00070.pkg"))
       and not os.path.exists(j(ld, LG)), (len(off), len(on)))


def _migrate_repair(base):
    """A start cut short between the rename and the rewrites: the next start journals the step
    "already" and the hash cache and aliases follow it - once."""
    fr = j(base, "fakeR")
    new = put(j(fr, MS, "Games", "PS4", "Racer", "R-CUSA00070.pkg"), PB.cnt(title="R", title_id="CUSA00070"))
    old = j(fr, LG, "PS4", "Racer", "R-CUSA00070.pkg")
    st = os.stat(new)
    with io.open(S.HASH_CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump({"%s|%d|%d" % (old, st.st_size, int(st.st_mtime)): "ef" * 32}, f)
    S.ALIASES.add(["Old-R.pkg"], j(fr, LG, "PS4", "Racer", "Old-R.pkg"), old)
    drop_journal()
    cfg = write_cfg({"library": {"local_paths": [j(fr, LG)]}, "device": {"id": "pcfs-repair"}})
    calls = []
    real = PF.rewrite_hash_paths
    with Env(PMS_SYSTEM_DRIVE=fr + os.sep, PMS_ALLOW_MIGRATION="1") \
            .attr(PF, "rewrite_hash_paths", lambda *a, **k: (calls.append(1), real(*a, **k))[1]):
        res = S.migrate_main_drive(cfg)
        first = len(calls)
        S.migrate_main_drive(cfg)
        again = len(calls) - first
    steps = [s for e in ((res or {}).get("drives") or {}).values() for s in (e.get("steps") or [])]
    hashes = json.load(io.open(S.HASH_CACHE_PATH, encoding="utf-8"))
    S.ALIASES.forget_cache()
    ok("migrate: a start cut short between the rename and the rewrites is repaired - hashes and aliases "
       "follow, once",
       [s.get("result") for s in steps if s.get("id") == "games"] == ["already"]
       and [nc(k.rsplit("|", 2)[0]) for k in hashes] == [nc(new)]
       and nc(S.ALIASES.path_of("Old-R.pkg")) == nc(new) and first == 1 and again == 0,
       (steps, sorted(hashes), S.ALIASES.path_of("Old-R.pkg"), first, again))
    drop_journal()


def _migrate_one_mover(base):
    """Two copies of the app started together: the second waits while the first holds the movers'
    mutex, then moves (here: finds the folders where the first left them)."""
    fx = j(base, "fakeX")
    put(j(fx, LG, "PS4", "X-CUSA00080.pkg"), b"\x00" * 64)
    put(j(fx, LP, "Payloads", "PS5", "g", "x.elf"), b"\x7fELF")
    cfg = write_cfg({"library": {"local_paths": [j(fx, LG)]}, "device": {"id": "pcfs-mover"}})
    jp = drop_journal()
    held, release, done = threading.Event(), threading.Event(), []

    def holder():
        with S._OneMover(jp, wait_s=30):
            held.set()
            release.wait(30)

    def mover():
        done.append(S.migrate_main_drive(cfg))
    with Env(PMS_SYSTEM_DRIVE=fx + os.sep, PMS_ALLOW_MIGRATION="1"):
        a = threading.Thread(target=holder, daemon=True)
        a.start()
        held.wait(10)
        b = threading.Thread(target=mover, daemon=True)
        b.start()
        time.sleep(1.0)
        waiting = os.path.isdir(j(fx, LG)) and not os.path.exists(j(fx, MS)) and not done
        release.set()
        b.join(60)
        a.join(10)
    ok("migrate: two copies of the app started together move the folders one at a time",
       waiting and done and ((done[0] or {}).get("run") or {}).get("state") == "done"
       and os.path.isfile(j(fx, MS, "Games", "PS4", "X-CUSA00080.pkg")), (waiting, done and (done[0] or {}).get("run")))
    drop_journal()


# ------------------------------------------------------------------------------------------------ #
# watch                                                                                            #
# ------------------------------------------------------------------------------------------------ #
def t_watch():
    calm_watch()
    cfg, main, q, r, dq, dr = _roots_fixture()
    fd = FakeDrives([dq])
    scans, sleeps, walked = [], [], []
    real_walk = PF.walk_root

    def walk(root, *a, **k):
        walked.append(nc(root))
        return real_walk(root, *a, **k)
    with Env().attr(PF, "DRIVES", fd):
        lib = S.Library(cfg)
        lib.scan()
        real_scan = lib.scan
        lib.scan = lambda *a, **k: (scans.append(1), real_scan(*a, **k))[1]
        httpd = types.SimpleNamespace(cfg=cfg, library=lib, queue=None)
        st = {"tick": 0, "memo": {}}
        st["last"] = S.library_signature(cfg, roots=S.cached_library_roots(), memo=st["memo"])
        d1 = S.library_watch_tick(httpd, st, settle=7, sleep=sleeps.append)
        ok("watch: DRIVES.tick() runs on every tick",
           fd.ticks == 1 and not d1["rescanned"], (fd.ticks, d1))
        fd.list = [dq, dr]                               # a stick plugged in
        fd.changed_next = True
        d2 = S.library_watch_tick(httpd, st, settle=7, sleep=sleeps.append)
        ok("watch: a drive plugged in (a changed set of roots) rescans at once, without the settle wait",
           d2["rescanned"] and d2["roots_changed"] and not sleeps and len(scans) == 1
           and entry(lib.games, "CUSA00008") is not None, (d2, sleeps, scans))
        with Env().attr(PF, "walk_root", walk):
            del walked[:]
            ticks = []
            for _i in range(3):
                S.library_watch_tick(httpd, st, settle=0)
                ticks.append([w for w in walked if w == nc(j(r, MS, "Games"))])
                del walked[:]
        ok("watch: a root on a removable drive is walked every third tick",
           [len(x) for x in ticks] == [0, 0, 1] or [len(x) for x in ticks].count(1) == 1, ticks)
        S.flag_unreadable(j(q, MS, "Games", "PS4", "Only-On-Q-CUSA00006.pkg"), 4096, "test")
        n_before, f_before = len(scans), fd.forced
        d4 = S.library_watch_tick(httpd, st, settle=7, sleep=sleeps.append)
        ok("watch: a root a serve found unreadable re-reads the drives and rescans at once",
           d4["flagged"] and d4["rescanned"] and fd.forced == f_before + 1 and len(scans) == n_before + 1
           and not sleeps, (d4, fd.forced))
    calm_watch()


# ------------------------------------------------------------------------------------------------ #
# payloads (C5)                                                                                    #
# ------------------------------------------------------------------------------------------------ #
def t_payloads():
    P = S.payload_engine
    base = tmpdir("payloads")
    fake = j(base, "fakeC")
    put(j(fake, LP, "Payloads", "PS5", "grp", "x.elf"), b"\x7fELF" + b"\x00" * 60)
    leo = put(j(fake, MS, "Game Mods", "PS5", "GTA 6", "LeonidaLoader_v0.4b.elf"), b"\x7fELF" + b"\x00" * 60)
    qd = j(base, "Q") + os.sep
    z = put(j(qd, MS, "Payloads", "PS5", "qgrp", "z.elf"), b"\x7fELF" + b"\x01" * 60)
    dq = drive("Q:", qd, "1111AAAA", "Seagate")
    web = os.path.join(ROOT, "web")
    with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION="1").attr(PF, "DRIVES", FakeDrives([dq])):
        cat, _sig = P.live_catalog({}, web)
        items = [i for i in (cat.get("items") or []) if i.get("path")]
        lo = [i for i in items if str(i.get("path") or "").endswith("LeonidaLoader_v0.4b.elf")]
        qz = [i for i in items if str(i.get("path") or "").endswith("qgrp/z.elf")]
        lop = P.local_path({}, lo[0]) if lo else None
        h = S._DetachedHandler(types.SimpleNamespace(cfg={}))
        blk = h._pl_pc_block(qz[0]) if qz else {}
        # A GAME'S MOD WHILE THE PAYLOADS WAIT: written where it is read from - the main Mutant Shop
        wf = P.write_folder({}, lo[0]) if lo else ""
        wnew = P.write_folder({}, {"id": "new-mod", "dest_dir": "Game Mods/PS5/New Game"})
        wpay = P.write_folder({}, {"id": "grp", "path": "Payloads/PS5/grp/x.elf"})
        ro = P.read_only_root_of(j(wf or base, "notes.json"))
        got = []

        def gw(path, cfg=None, what="write"):
            got.append((path, what))
            raise PF.RealRootRefused(what, path)
        with Env().attr(PF, "guard_write", gw):
            up = P.download_asset({}, dict(lo[0]) if lo else {}, {"name": "LeonidaLoader_v0.5.elf",
                                                                 "url": "http://127.0.0.1:9/x.elf"})
            get = P.download_asset({}, {"id": "new-mod", "title": "New Mod", "dest_dir": "Game Mods/PS5/GTA 6"},
                                   {"name": "mod.elf", "url": "http://127.0.0.1:9/mod.elf"})
        os.makedirs(wf or j(base, "none"), exist_ok=True)
        plan = PF.migrate({}, j(base, "plan-journal.json"), plan_only=True)
    ok("payloads: while the payloads wait in their 3.99.5 folder, the main Mutant Shop's Game Mods is read",
       lo and lo[0].get("root_id") == PF.MAIN_SHOP_ROOT_ID and nc(lop) == nc(leo),
       [(i.get("path"), i.get("root_id")) for i in items])
    ok("payloads: another drive's payload folder is read through the drive cache (C5)",
       qz and qz[0].get("root_id") == "1111AAAA" and nc(P.local_path({}, qz[0]) or "") == nc(z) if qz else False,
       [(i.get("path"), i.get("root_id")) for i in items])
    ok("payloads: an item on another drive is named by its path in its own folder",
       blk.get("held") is True and blk.get("path") == "Payloads/PS5/qgrp/z.elf", blk)
    want = j(fake, MS, "Game Mods", "PS5", "GTA 6")
    pstate = (plan.get("run") or {}).get("state")
    ok("payloads: while the payloads wait, a game's mod is written in the main Mutant Shop (Get, Update, "
       "notes) - never a Game Mods folder inside the 3.99.5 folder, whose move goes on",
       nc(wf) == nc(want) and nc(wnew) == nc(j(fake, MS, "Game Mods", "PS5", "New Game"))
       and nc(wpay) == nc(j(fake, LP, "Payloads", "PS5", "grp")) and ro == ""
       and [nc(p) for p, _w in got] == [nc(want), nc(want)] and up[0] is False and get[0] is False
       and not os.path.exists(j(fake, LP, "Game Mods")) and pstate != "deferred"
       and (plan.get("run") or {}).get("why") != "games_inside",
       (wf, wnew, wpay, ro, got, pstate, (plan.get("run") or {}).get("why")))
    # In the running server the panel reads other drives' folders from the server's cached roots.
    cfg, main, q, r, dq2, dr2 = _roots_fixture()
    asked = []
    real_pr = PF.payload_roots
    with Env().attr(PF, "DRIVES", FakeDrives([dq2])):
        lib = S.Library(cfg)
        lib.scan()
        P.set_roots_provider(S.cached_payload_roots)
        try:
            with Env().attr(PF, "payload_roots", lambda *a, **k: (asked.append(1), real_pr(*a, **k))[1]):
                cat2, _s2 = P.live_catalog(cfg, web)
        finally:
            P.set_roots_provider(None)
    q2 = [i for i in (cat2.get("items") or []) if str(i.get("path") or "").endswith("qgrp/z.elf")]
    msrc = inspect.getsource(S.main)
    ok("payloads: in the running server the panel reads other drives' folders from its cached roots - no "
       "folder statted in the request",
       q2 and q2[0].get("root_id") == "1111AAAA" and not asked
       and 0 <= msrc.find("payload_engine.set_roots_provider(cached_payload_roots)") < msrc.find("library.scan()"),
       (len(q2), asked))
    src = io.open(SERVER_PATH, encoding="utf-8").read()
    ok("payloads: its notes are written in the main folder (write_folder) at every note site, never "
       "beside a copy on another drive",
       src.count("payload_engine.write_folder(srv.cfg, it)") == 3
       and "os.path.dirname(payload_engine.local_path(srv.cfg, it) or \"\")\n                payload_engine.write_release_note" not in src,
       src.count("payload_engine.write_folder(srv.cfg, it)"))
    t_payloads_move_waits(P, web)
    t_payloads_new_mod(P, web)


def t_payloads_move_waits(P, web):
    """C3 "S1, P refused": the fake drive holds only 3.99.5's two folders - the main drive's move waits
    and nothing may be made under the new name. A game's mod (Get, Update, a carried file, an archive
    opened from another drive) is refused with the Finish moving sentence; a payload still goes to the
    3.99.5 folder; the next start's plan is still the two renames."""
    base = tmpdir("modwait")
    fake = j(base, "fakeC")
    put(j(fake, LG, "PS4", "Game-CUSA00001.pkg"), b"\x00" * 64)
    put(j(fake, LP, "Payloads", "PS5", "grp", "x.elf"), b"\x7fELF" + b"\x00" * 60)
    put(j(fake, LP, "My Stuff", "notes.txt"), b"x")
    seed = put(j(base, "seed", "mod.elf"), b"\x7fELF" + b"\x03" * 60)
    held_zip = put(j(base, "Q", MS, "Game Mods", "PS5", "GTA 6", "held.zip"), b"PK\x05\x06" + b"\x00" * 18)
    mod = {"id": "new-mod", "title": "New Mod", "dest_dir": "Game Mods/PS5/GTA 6", "bundled": "seed/PS5/mod.elf"}
    held = {"id": "held-mod", "title": "Held Mod", "path": "Game Mods/PS5/GTA 6/held.zip", "root_id": "1111AAAA"}
    got, info = [], {}

    def gw(path, cfg=None, what="write"):
        got.append(path)
        raise PF.RealRootRefused(what, path)
    with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION="1").attr(PF, "DRIVES", FakeDrives([])):
        with Env().attr(PF, "guard_write", gw).attr(P, "seed_source", lambda item: seed) \
                .attr(P, "local_path", lambda cfg, it: held_zip if it.get("id") == "held-mod" else None):
            waits = PF.main_move_waits({})
            wf = P.write_folder({}, mod)
            wpay = P.write_folder({}, {"id": "grp", "path": "Payloads/PS5/grp/x.elf"})
            dl = P.download_asset({}, mod, {"name": "mod.elf", "url": "http://127.0.0.1:9/mod.elf"}, info=info)
            sb = P.seed_bundled({}, mod)
            uz = P.unpack_zip({}, dict(held))
        plan = PF.migrate({}, j(base, "plan-journal.json"), plan_only=True)
    ops = [o.get("op") for o in ((plan.get("run") or {}).get("ops") or []) if o.get("op") != "mkdir"]
    ok("payloads: while the main drive's move waits, a game's mod is refused with the Finish moving sentence "
       "(Get, Update, a carried file, an archive) and nothing is made under the new name - the plan stays the "
       "two renames",
       waits is True and wf == "" and nc(wpay) == nc(j(fake, LP, "Payloads", "PS5", "grp"))
       and dl[:2] == (False, PF.MOVE_WAITS_SENTENCE) and info.get("code") == "move-waits"
       and sb == (False, PF.MOVE_WAITS_SENTENCE) and uz[:2] == (False, PF.MOVE_WAITS_SENTENCE)
       and S.MOVE_WAITS_SENTENCE == PF.MOVE_WAITS_SENTENCE and not got
       and not os.path.exists(j(fake, MS)) and ops == ["rename", "rename"],
       (waits, wf, wpay, dl[:2], info, sb, uz[:2], got, ops))


def t_payloads_new_mod(P, web):
    """C5 + C4.3: in the running server the panel reads other drives' folders from the cached roots,
    but the main drive's own Mutant Shop is looked at on every look - a mod a Get just wrote into a new
    Game Mods folder there (the payloads still in their 3.99.5 folder) is listed at once."""
    base = tmpdir("newmod")
    fake = j(base, "fakeC")
    put(j(fake, LP, "Payloads", "PS5", "grp", "x.elf"), b"\x7fELF" + b"\x00" * 60)
    os.makedirs(j(fake, MS, "Games", "PS4"))     # the main Mutant Shop is there, no Game Mods yet
    with Env(PMS_SYSTEM_DRIVE=fake + os.sep, PMS_ALLOW_MIGRATION="1").attr(PF, "DRIVES", FakeDrives([])):
        S.refresh_library_roots({})              # the last watch tick
        cached = [r.get("root_id") for r in S.cached_payload_roots() or []]
        P.set_roots_provider(S.cached_payload_roots)
        try:
            wf = P.write_folder({}, {"id": "new-mod", "dest_dir": "Game Mods/PS5/GTA 6"})
            put(j(wf or j(base, "none"), "LeonidaLoader_v0.4b.elf"), b"\x7fELF" + b"\x02" * 60)
            cat, _s = P.live_catalog({}, web)
        finally:
            P.set_roots_provider(None)
    # (4.0.0: the row of the one this app brings, which is not in the folder, is not what is asked about.)
    seen = [(i.get("path"), i.get("root_id")) for i in cat.get("items") or []
            if "Leonida" in str(i.get("path") or "") and i.get("have")]
    ok("payloads: a game's mod written into a new Game Mods folder of the main Mutant Shop is in the catalogue "
       "at once (the main drive's folder looked at on every look, not only at the next watch tick)",
       PF.MAIN_SHOP_ROOT_ID not in cached and nc(wf) == nc(j(fake, MS, "Game Mods", "PS5", "GTA 6"))
       and seen == [("Game Mods/PS5/GTA 6/LeonidaLoader_v0.4b.elf", PF.MAIN_SHOP_ROOT_ID)],
       (cached, wf, seen))


# ------------------------------------------------------------------------------------------------ #
# perturbations                                                                                    #
# ------------------------------------------------------------------------------------------------ #
SRV = "companion/server.py"
PCF = "companion/pcfolders.py"
PAY = "companion/payloads.py"
PERTURBATIONS = [
    ("payloads is not a config section (coerce_config leaves a null one)",
     [('                         "federation", "device", "payloads")\n',
       '                         "federation", "device")\n')],
     ["config: a null payloads section is repaired by coerce_config"]),
    ("the default library names LIBRARY_ROOT again",
     [('"library": {"local_paths": [], "main_root": "", "drives": {}, ',
       '"library": {"local_paths": [LIBRARY_ROOT], "main_root": "", "drives": {}, ')],
     ["config: the default config names no folder (local_paths [], main_root \"\", drives {}) and has a "
      "payloads section"]),
    ("the default config has no payloads section",
     [('    "payloads": {"root": ""},\n', "")],
     ["config: a 3.99.5 config (no payloads) loads with a payloads section and no repair line, its folders kept"]),
    ("LIBRARY_ROOT follows %SystemDrive% (system_drive)",
     [("LIBRARY_ROOT = pcfolders.main_drive() + pcfolders.LEGACY_GAMES",
       "LIBRARY_ROOT = pcfolders.system_drive() + pcfolders.LEGACY_GAMES")],
     ["config: LIBRARY_ROOT follows the drive that holds 3.99.5's folder (main_drive), not %SystemDrive%"]),
    ("main-drive keys lower-cased",
     [("                k395 = pcfolders.register_key(sh, quote(os.path.basename(abspath)), abspath, False)\n",
       "                k395 = pcfolders.register_key(sh, quote(os.path.basename(abspath)).lower(), abspath, False)\n")],
     ["roots: the main drive's keys are 3.99.5's (quote(basename), .1 on a collision on one drive)"]),
    ("every root's keys plain (no drive namespace)",
     [("            return pcfolders.register_key(reg, pcfolders.base_key(root, abspath), abspath,\n",
       "            return pcfolders.register_key(reg, quote(os.path.basename(abspath)), abspath,\n")],
     ["roots: a file on another drive is keyed PMSDRV-<serial>-<name>"]),
    ("copies on two drives not folded",
     [("        for _tid in list(by_title):\n            by_title[_tid] = fold_drive_copies(by_title[_tid])\n", "")],
     ["roots: the same game on two drives is ONE item; the other drive's copy is in its copies, registered "
      "and servable"]),
    ("copies on one drive folded too",
     [("        return (base, n)\n", "        return base\n")],
     ["roots: two copies on ONE drive stay two items, as 3.99.5 listed them"]),
    ("an item on another drive does not say which drive",
     [('    return {"drive": letter, "drive_label": label or str(r.get("label") or ""), "_dk": ks}\n',
       '    return {"_dk": ks}\n')],
     ["roots: an item on another drive says which (drive, drive_label); a main-drive item does not"]),
    ("every root shares 3.99.5's namespace (a drive it never walked too)",
     [('            if rank is None and r.get("source") in ("main", "legacy"):\n',
       "            if rank is None:\n")],
     ["roots: a drive 3.99.5 never walked (found by discovery, not in the config) gets no old-name alias; a "
      "main-drive name stays its key"]),
    ("the scan never caches its roots for the requests",
     [("        roots, _rchg = refresh_library_roots(self.cfg)\n        self._scan_roots = roots\n",
       "        roots = compute_library_roots(self.cfg)\n        self._scan_roots = roots\n")],
     ["roots: the scan caches its roots for the requests"]),
    ("the scan walks the roots it cached last time",
     [("        roots, _rchg = refresh_library_roots(self.cfg)\n        self._scan_roots = roots\n",
       "        roots = cached_library_roots() or refresh_library_roots(self.cfg)[0]\n        self._scan_roots = roots\n")],
     ["roots: a drive unplugged changes no remaining key's file, and a game's copy on another drive becomes "
      "the item"]),
    ("the plain key of another drive's file not aliased",
     [("    if want:\n        ALIASES.ensure(want)\n", "    if False:\n        ALIASES.ensure(want)\n")],
     ["keys: every 3.99.5 URL of a library over several drives leads to the file 3.99.5 served"]),
    ("the roots registered in the C4.4 order (3.99.5's order ignored)",
     [('        return ranked + [c for c in out if "_rank" not in c], old\n', "        return out, old\n")],
     ["keys: every 3.99.5 URL of a library over several drives leads to the file 3.99.5 served"]),
    ("main-drive keys numbered without 3.99.5's namespace",
     [('                if not root.get("key_serial"):\n                    if reg.get(k395, abspath) == abspath:\n',
       '                if False:\n                    if reg.get(k395, abspath) == abspath:\n')],
     ["keys: every 3.99.5 URL of a library over several drives leads to the file 3.99.5 served"]),
    ("AliasStore.ensure re-points an alias already recorded",
     [("            new = dict((k, p) for k, p in (mapping or {}).items() if k and p and k not in m)\n",
       "            new = dict((k, p) for k, p in (mapping or {}).items() if k and p\n"
       "                       and not pcfolders.real_paths_equal((m.get(k) or {}).get(\"path\"), p))\n")],
     ["keys: an alias already recorded (a renamed file's) survives a scan"]),
    ("an old name the registry holds aliased anyway",
     [("    want = dict((k, p) for k, p in (old or {}).items() if k not in reg)\n",
       "    want = dict((k, p) for k, p in (old or {}).items())\n")],
     ["keys: a name the registry holds (a homebrew's serve key) gets no alias"]),
    ("the fold takes 3.99.5's order",
     [('        if [r["_ord"] for r in walk] != sorted(r["_ord"] for r in walk):\n', "        if False:\n")],
     ["keys: the same game in two drives' folders folds in the C4.4 order also when the config lists them "
      "the other way"]),
    ("a listed folder not walked now gives its names away (nothing replayed)",
     [('                for _hp in r["_files"]:\n'
       '                    pcfolders.register_key(r["_k395"], quote(os.path.basename(_hp)), _hp, False)\n',
       "                pass\n")],
     ["keys: a drive unplugged changes no remaining key's target"]),
    ("the scan remembers no file of a listed folder",
     [('                    root["_files"].append(abspath)       # what KEY_PLACES remembers (_key_order)\n',
       "                    pass\n")],
     ["keys: a drive unplugged changes no remaining key's target"]),
    ("what each listed folder held never recorded",
     [("            KEY_PLACES.save(self._key_places_after(plan))\n", "            pass\n")],
     ["keys: a drive unplugged changes no remaining key's target"]),
    ("the record of what each listed folder held never read back (a restart forgets it)",
     [('            raw = _read_own_json(self.path()).get("folders")\n', "            raw = {}\n")],
     ["keys: a drive unplugged changes no remaining key's target"]),
    ("old names recorded while a listed folder before them is missing",
     [('            if c.get("_hole"):\n                gone = True\n', '            if False:\n                gone = True\n')],
     ["keys: a listed folder missing since before the first scan"]),
    ("a listed folder inside a walked one taken for a missing one",
     [("            if any(c.get(\"_rank\") == n for c in out) or any(pcfolders.root_of_path(x, out) for x in (p, q) if x):\n",
       "            if any(c.get(\"_rank\") == n for c in out):\n")],
     ["keys: a listed folder inside a walked one is no missing folder"]),
    ("the last listed folder recorded too",
     [('            if i == len(ranked) - 1 and not c.get("key_serial") and not (c.get("_hole") and c.get("_had")):\n',
       "            if False:\n")],
     ["keys: what the listed folders held is recorded only where a later one depends on it"]),
    ("a folder pulled out during the walk recorded with what that walk saw",
     [('            if c.get("_had") and c.get("_left"):\n', "            if False:\n")],
     ["keys: a main-drive listed folder gone during a scan keeps the record of its last whole walk"]),
    ("old names recorded by a scan a listed folder left during",
     [("            if not _left:\n                _alias_old_drive_keys(k395_old, reg)\n",
       "            if True:\n                _alias_old_drive_keys(k395_old, reg)\n")],
     ["keys: a main-drive listed folder gone during a scan keeps the record of its last whole walk"]),
    ("a folder the migration moved ranked by the config's old path only",
     [("        named = [(p, _rewrite_moved_path(p, pairs) if pairs else None) for p in lp]\n",
       "        named = [(p, None) for p in lp]\n")],
     ["keys: a folder the migration moved while the config still names its old place"]),
    ("the renamer walks a Mutant Shop root's payload tree (prune_reserved False)",
     [('            for dirpath, _dirs, files in pcfolders.walk_root(root, None, prune_reserved=r.get("shop"),\n',
       '            for dirpath, _dirs, files in pcfolders.walk_root(root, None, prune_reserved=False,\n')],
     ["walk: the renamer leaves a homebrew package under Mutant Shop\\Homebrews alone"]),
    ("the renamer renames nothing",
     [("                        os.rename(ap, target)\n", "                        pass\n")],
     ["walk: ...while it renames a game of the same root (rule 3, the control)"]),
    ("the scan walks a Mutant Shop root's payload tree (prune_reserved False)",
     [('            for dirpath, _dirs, files in pcfolders.walk_root(root, skipped, prune_reserved=r.get("shop"),\n',
       '            for dirpath, _dirs, files in pcfolders.walk_root(root, skipped, prune_reserved=False,\n')],
     ["walk: the scan lists no homebrew package of a Mutant Shop root as a game"]),
    ("the fingerprint walks a Mutant Shop root's payload tree",
     [('        own, n0, b0 = [], arch_n, arch_b\n'
       '        for dirpath, _dirs, files in pcfolders.walk_root(root, None, prune_reserved=r.get("shop"),\n',
       '        own, n0, b0 = [], arch_n, arch_b\n'
       '        for dirpath, _dirs, files in pcfolders.walk_root(root, None, prune_reserved=False,\n')],
     ["walk: the folder watcher's fingerprint skips it too"]),
    ("walk_root enters a Mutant Shop's payload side and a 3.99.5 payload folder below its root",
     [(PCF, "    elif depth > 0 and is_shop_folder(top):\n        dirs[:] = [d for d in dirs if d.lower() not in "
            "_PAYLOAD_SIDE_LOWER]\n    dirs[:] = [d for d in dirs if d.lower() != _LEGACY_PAYLOADS_LOWER]\n", "")],
     ["walk: a library folder that holds the Mutant Shop folder (a drive root) never walks its payload side nor "
      "a 3.99.5 payload folder - not the scan, the renamer or the fingerprint"]),
    ("a read error escapes the serve loop",
     [("                    try:\n                        buf = f.read(min(chunk, remaining))\n"
       "                    except OSError as _re:\n                        flag_unreadable(path, pos, _re)\n"
       "                        return\n",
       "                    buf = f.read(min(chunk, remaining))\n")],
     ["serve: a read that fails flags its root and nothing escapes"]),
    ("every OSError of the serve loop taken for an unplug",
     [("                    except (BrokenPipeError, ConnectionResetError):\n                        return\n"
       "                    pos += len(buf)\n",
       "                    except OSError as _we:\n                        flag_unreadable(path, pos, _we)\n"
       "                        return\n                    pos += len(buf)\n")],
     ["serve: a console closing its end (ConnectionAbortedError on the write) flags nothing"]),
    ("a failed job never names the drive that left",
     [('        s = unplugged_sentence(path, t.get("key") or "")\n', '        s = ""\n')],
     ["serve: a failed job whose drive left the bitmask says so, and what to do"]),
    ("a serve noted only, never counted as running",
     [("        SERVED.begin(path)\n", "        SERVED.note(path)\n")],
     ["serve: a stream counts as running from its first byte to its last (the served log)"]),
    ("the key-to-path check compares the raw strings",
     [("        if not p or pcfolders.real_paths_equal(p, lp):\n", "        if not p or p == lp:\n")],
     ["identity: case and a \\\\?\\ prefix never fail a good job"]),
    ("the key-to-path check removed",
     [("        if self._key_path_changed(t):\n", "        if False:\n")],
     ["identity: a key that now names another file fails the job before anything is served"]),
    ("a renamed file fails a good job",
     [("        if not os.path.exists(lp) and (rk not in (key, quote(str(key)))\n",
       "        if not os.path.exists(lp) and (False\n")],
     ["identity: a file renamed since it was queued (an alias) is taken at its new name"]),
    ("an alias that names another file is taken while the queued file is still there",
     [("        if not os.path.exists(lp) and (rk not in (key, quote(str(key)))\n",
       "        if True and (rk not in (key, quote(str(key)))\n")],
     ["identity: an alias that names another file while the queued one is still there fails the job"]),
    ("a folder the migration moved fails a good job",
     [("        if moved and pcfolders.real_paths_equal(moved, new_path):\n            return True\n", "")],
     ["identity: a job queued before Finish moving is taken at the moved file's new place"]),
    ("a drive back under another letter fails a good job",
     [('        if re.match(r"^%s[0-9A-Fa-f]{8}-" % re.escape(pcfolders.DRIVE_KEY_PREFIX), str(key or "")):\n',
       "        if False:\n")],
     ["identity: a drive plugged back in under another letter keeps its jobs (same serial in the key, same "
      "path below the drive)"]),
    ("a drive key taken at any path of another letter",
     [("                    and bool(rest1) and os.path.normcase(rest1) == os.path.normcase(rest2))\n",
       "                    and bool(rest1))\n")],
     ["identity: ...but a drive key whose path below the drive differs still fails"]),
    ("/api/pc/storage asks pcfolders for the roots inline",
     [("    if not have:\n        refresh_library_roots(cfg)\n", "    if True:\n        refresh_library_roots(cfg)\n")],
     ["routes: no request asks pcfolders for the roots, probes a drive or measures a disk"]),
    ("the /api/devices pc list measures a disk again",
     [('    if sys.platform == "win32":\n        rows = {}\n',
       '    if sys.platform == "win32":\n        [shutil.disk_usage(L + ":\\\\") for L in "C" if os.path.isdir(L + ":\\\\")]\n'
       '        rows = {}\n')],
     ["routes: no request asks pcfolders for the roots, probes a drive or measures a disk"]),
    ("cached_drives_view drops the titles per drive",
     [('        if n is not None:\n            d["titles"] = n\n', '        if n is not None:\n            pass\n')],
     ["routes: GET /api/pc/storage says the folders and drives (C6), titles per drive"]),
    ("/api/devices drops a console device's fs",
     [('                devs = [dict(dv, fs=str(dv.get("fs") or "")) if isinstance(dv, dict) else dv\n',
       '                devs = [dict((k, v) for k, v in dv.items() if k != "fs") if isinstance(dv, dict) else dv\n')],
     ["routes: /api/devices passes each console device's fs through (\"\" when it names none)"]),
    ("/api/devices without pc_drives",
     [('                               "pc_drives": cached_drives_view(),\n', "")],
     ["routes: /api/devices keeps pc in its 3.99.5 shape (from the drive cache) and adds pc_drives"]),
    ("/api/sources names the config's local_paths",
     [('            doc = {"local_paths": library_path_strings(srv.cfg),\n',
       '            doc = {"local_paths": srv.cfg["library"]["local_paths"],\n')],
     ["routes: /api/sources and /api/devices name the walked roots"]),
    ("/api/health library_paths back to the config's local_paths",
     [('                               "library_paths": library_path_strings(srv.cfg),\n'
       '                               "library_roots": cached_library_roots() or [],\n'
       '                               "companion_port"',
       '                               "library_paths": srv.cfg.get("library", {}).get("local_paths", []),\n'
       '                               "library_roots": cached_library_roots() or [],\n'
       '                               "companion_port"')],
     ["routes: /api/health's library_paths come from the same cache"]),
    ("the payload roots never read another drive (empty drive list)",
     [("        proots = pcfolders.payload_roots(cfg, drives=drives)\n",
       "        proots = pcfolders.payload_roots(cfg, drives=[])\n")],
     ["routes: /api/pc/storage's payload roots list another drive's payload folder (the scan's cache)"]),
    ("/api/pc/drives keeps the choice by letter",
     [('    drives[serial] = {"use": use}\n', '    drives[(d or {}).get("letter") or serial] = {"use": use}\n')],
     ["routes: POST /api/pc/drives keeps the choice by volume serial"]),
    ("POST /api/pc/drives never wakes the watch thread",
     [("    _WATCH_POKE.set()                            # the watch thread rescans with the new choice\n", "")],
     ["routes: POST /api/pc/drives keeps the choice by volume serial"]),
    ("the main drive can be switched off",
     [('    if d is not None and str(d.get("letter") or "").upper() == ml and not use:\n', "    if False:\n")],
     ["routes: POST /api/pc/drives refuses switching the main drive off (400), the config unchanged"]),
    ("POST /api/pc/drives answers before the cached view follows",
     [("    try:\n        refresh_library_roots(srv.cfg)\n"
       "    except Exception as e:                       # noqa: BLE001 - the tick refreshes it anyway\n",
       "    try:\n        pass\n"
       "    except Exception as e:                       # noqa: BLE001 - the tick refreshes it anyway\n")],
     ["routes: GET /api/pc/storage right after POST /api/pc/drives says the new choice (no watch tick between)"]),
    ("Watch this folder off stops every rescan",
     [('    if not now_all and not cfg.get("maintenance", {}).get("auto_rescan", True):\n',
       '    if not cfg.get("maintenance", {}).get("auto_rescan", True):\n')],
     ["routes: a drive switched off leaves the library at the next watch tick, also with Watch this folder off"]),
    ("POST /api/pc/drives asks no rescan",
     [("    _WATCH_RESCAN[0] = True\n    _WATCH_POKE.set()                            # the watch thread rescans "
       "with the new choice\n",
       "    _WATCH_POKE.set()                            # the watch thread rescans with the new choice\n")],
     ["routes: a drive switched off leaves the library at the next watch tick, also with Watch this folder off"]),
    ("/api/pc/drives/folder makes Mutant Shop without its Games folder",
     [("        res = ensure_library_tree(os.path.join(root, pcfolders.MAIN_NAME, pcfolders.GAMES_DIR),\n",
       "        res = ensure_library_tree(os.path.join(root, pcfolders.MAIN_NAME),\n")],
     ["routes: /api/pc/drives/folder makes <X:>"]),
    ("/api/pc/drives/folder leaves the drive cache as it was",
     [('                pcfolders.DRIVES.note_folder(serial, res.get("path") or "",\n',
       '                (serial, res.get("path") or "",\n')],
     ["routes: GET /api/pc/storage right after /api/pc/drives/folder lists the new folder (no probe between)"]),
    ("/api/pc/drives/folder makes a folder on a drive nobody listed",
     [("    d = _listed_drive(serial) if serial else None\n",
       '    d = (_listed_drive(serial) or {"type": "fixed", "state": "ok", "letter": "Z:", '
       '"root": str(body.get("root") or "")}) if serial else None\n')],
     ["routes: /api/pc/drives/folder refuses a drive discovery did not list, and a network drive"]),
    ("/api/library/prepare honours a body root",
     [("            res = pcfolders.ensure_main_tree(srv.cfg, keep_out=_app_paths())\n",
       "            res = (ensure_library_tree(body.get(\"root\"), cfg=srv.cfg) if body.get(\"root\") else\n"
       "                   pcfolders.ensure_main_tree(srv.cfg, keep_out=_app_paths()))\n")],
     ["routes: /api/library/prepare ignores a body root and makes the main tree"]),
    ("/api/open-folder opens the games folder for everything",
     [('    want = gr if str(body.get("folder") or "").lower() == "games" else mr\n', "    want = gr\n")],
     ["routes: /api/open-folder opens the main folder, or the games folder when asked"]),
    ("federation_self.storage without drives",
     [('            "storage": dict(_library_capacity(srv), drives=_library_drives(srv)),\n',
       '            "storage": dict(_library_capacity(srv)),\n')],
     ["routes: federation_self.storage keeps free/total at the top (what 3.99.5 reads) and adds a drives list"]),
    ("build_storage trusts a peer's storage block",
     [('        _st = p.get("storage") if isinstance(p.get("storage"), dict) else {}\n'
       '        _pd = _st.get("drives") if isinstance(_st.get("drives"), list) else []\n',
       '        _st = p.get("storage") or {}\n        _pd = _st.get("drives") or []\n')],
     ["routes: build_storage reads a 3.99.5 peer, a 4.0.0 peer and malformed ones (never a failed /api/storage)"]),
    ("the banner sends an empty library to local_paths again",
     [('    return " Library:   %d title(s)%s" % (len(library.games), where)\n',
       '    return " Library:   %d title(s)%s" % (len(library.games), " [empty - set library.local_paths]")\n')],
     ["routes: the start-up banner tells an empty library where its games go"]),
    ("/api/transfer back to 3.99.5's LIBRARY_ROOT",
     [("            dest = pcfolders.copy_dest(srv.cfg, plat)\n",
       "            dest = os.path.join(LIBRARY_ROOT, plat)\n")],
     ["copy: /api/transfer queues the copy into copy_dest (<games root>\\PS5)"]),
    ("the pc-copy lane copies where it was queued",
     [('        dest_dir = pcfolders.copy_dest(self.cfg, t["plat"]) if t.get("plat") else t.get("dest")\n',
       '        dest_dir = t.get("dest")\n')],
     ["copy: the pc-copy lane asks copy_dest when it runs (a job queued before the folders moved lands in the "
      "new place)"]),
    ("the peer backup copies into LIBRARY_ROOT again",
     [("                dest_dir = pcfolders.copy_dest(srv.cfg, plat)\n",
       "                dest_dir = os.path.join(LIBRARY_ROOT, plat)\n")],
     ["copy: the transfer route, the peer-mount fallback, the peer backup and the pc-copy lane all ask"]),
    ("copy_dest makes the new folder while the move waits",
     [(PCF, "    waiting = _games_while_move_waits(cfg, fs)\n", '    waiting = ""\n')],
     ["copy: while the main drive's move waits, a copy lands in 3.99.5's games folder and nothing is made "
      "under the new name"]),
    ("ensure_all_folders creates a configured custom folder",
     [("    try:\n        r = payload_engine.ensure_source_tree(cfg)\n",
       "    for _cp in (cfg.get(\"library\", {}).get(\"local_paths\") or []):\n"
       "        made.extend(ensure_library_tree(_cp, cfg=cfg).get(\"created\") or [])\n"
       "    try:\n        r = payload_engine.ensure_source_tree(cfg)\n")],
     ["folders: ensure_all_folders makes the main tree and the payload layout, never a configured custom "
      "folder"]),
    ("_adopt_library_root puts LIBRARY_ROOT into local_paths again",
     [('    cfg.setdefault("library", {})\n    if sys.platform != "win32" and not PMS_TEST_MODE:\n',
       '    cfg.setdefault("library", {}).setdefault("local_paths", []).insert(0, LIBRARY_ROOT)\n'
       '    if sys.platform != "win32" and not PMS_TEST_MODE:\n')],
     ["folders: _adopt_library_root adds nothing to the config and makes the main tree"]),
    ("migrate_main_drive without its own may_migrate() gate (pcfolders' gate left in place)",
     [("    if not pcfolders.may_migrate():\n        return None\n    jp = pcfolders.journal_path(CONFIG_PATH)\n",
       "    jp = pcfolders.journal_path(CONFIG_PATH)\n")],
     ["migrate: without may_migrate() nothing moves"]),
    ("/api/library/prepare says nothing about a move that waits",
     [("            if res.get(\"deferred\"):\n                res = dict(res, message=MOVE_WAITS_SENTENCE)\n", "")],
     ["migrate: while the move waits, /api/library/prepare makes nothing under the new name and says what to do"]),
    ("the journal written before the config",
     [("    try:\n        new, changed = pcfolders.downgrade_safe_config(cfg, res, pcfolders.main_root(cfg))\n",
       "    pcfolders.write_journal(jp, dict((k, v) for k, v in res.items() if k != \"run\"))\n"
       "    try:\n        new, changed = pcfolders.downgrade_safe_config(cfg, res, pcfolders.main_root(cfg))\n")],
     ["migrate: the main drive moves in the C3 order"]),
    ("the config not saved after the move",
     [("        if save_config(cfg, why=why):\n", "        if False:\n")],
     ["migrate: the config is downgrade-safe after the move and saved (local_paths, payloads.root, "
      "config_rev 2)"]),
    ("the hash cache does not follow the move",
     [("                n = pcfolders.rewrite_hash_paths(HASH_CACHE_PATH, moved, lock=_state_lock)\n",
       "                n = 0\n")],
     ["migrate: hashes.json follows the moved files"]),
    ("aliases do not follow the move",
     [("            ALIASES.rewrite_paths(pairs)\n", "")],
     ["migrate: an alias that named a moved file names it at its new place"]),
    ("the journal written on every start",
     [("    if json.dumps(j, sort_keys=True) != json.dumps(before or {}, sort_keys=True):\n", "    if True:\n")],
     ["migrate: a restart changes nothing - no save, no hash rewrite, no journal write, the drive as it was"]),
    ("another drive moved under a transfer",
     [("            if any(_busy_on(httpd, p) for p in (d.get(\"legacy_games\"), d.get(\"legacy_payloads\")) if p):\n"
       "                continue                         # a transfer uses it: a later tick\n", "")],
     ["migrate: another drive's folders wait while a job holds a file there, then move from the watch thread"]),
    ("another drive's move asked only when the drive list changes",
     [("    try:\n        did[\"migrated\"] = len(migrate_other_drives(httpd))\n",
       "    try:\n        did[\"migrated\"] = (len(migrate_other_drives(httpd))\n"
       "                          if (did[\"drives_changed\"] or st[\"tick\"] == 1) else 0)\n")],
     ["migrate: another drive's folders wait while a job holds a file there, then move from the watch thread"]),
    ("a job that names its file by key only is not seen",
     [("        busy = lib._busy_paths() if lib is not None else set()\n", "        busy = set()\n")],
     ["migrate: a job that names its file only by library key holds another drive's move, and Finish moving "
      "answers 409"]),
    ("a serve in the last 60 s is not seen",
     [("    for p in SERVED.busy(60):\n        if pcfolders.root_of_path(p, [root]) is not None:\n"
       "            return True\n", "")],
     ["migrate: a serve in the last 60 s holds another drive's move and Finish moving (409)"]),
    ("served.json of the previous run never read",
     [("    for p in SERVED.busy(60):\n",
       "    for p in [k for k, t in list(SERVED.at.items()) if time.time() - float(t or 0) < 60]:\n")],
     ["migrate: a serve in the last 60 s holds another drive's move and Finish moving (409)"]),
    ("a stream still running is not seen",
     [("            out.update(k for k, n in self.open.items() if n > 0)\n", "")],
     ["migrate: a stream still running (started over a minute ago) holds Finish moving (409); ended, the move "
      "goes"]),
    ("Finish moving rewrites hashes.json only, not the live cache",
     [("            if isinstance(hashes, dict):\n                n = _rewrite_live_hashes(hashes, moved)\n",
       "            if False:\n                n = _rewrite_live_hashes(hashes, moved)\n")],
     ["migrate: Finish moving moves the live hash cache with the files and saves it - no stale write-back, no "
      "re-hash"]),
    ("Finish moving probes the drives inside the request",
     [("    _WATCH_REPROBE[0] = True\n    _WATCH_POKE.set()\n    try:\n        srv.library.scan()\n",
       "    pcfolders.DRIVES.tick(force=True)\n    _WATCH_REPROBE[0] = True\n    _WATCH_POKE.set()\n"
       "    try:\n        srv.library.scan()\n")],
     ["migrate: Finish moving leaves the drive probe to the watch thread (no probe inside the request)"]),
    ("the main drive migrated from the watch thread as another drive",
     [('        if (not letter or letter == ml or not serial or d.get("state") != "ok"\n',
       '        if (not letter or not serial or d.get("state") != "ok"\n')],
     ["migrate: the main drive is never moved from the watch thread as another drive"]),
    ("the off switch not in another drive's retry signature",
     [('               d.get("shop") or "", pcfolders.drive_use(cfg, serial))\n', '               d.get("shop") or "")\n')],
     ["migrate: a drive switched off and on again is moved at the next tick"]),
    ("migrate_main_drive keeps nothing out",
     [("        res = pcfolders.migrate(cfg, jp, keep_out=_app_paths(), write=False,\n",
       "        res = pcfolders.migrate(cfg, jp, keep_out=(), write=False,\n")],
     ["migrate: the main drive's move keeps the app's own folder and config out (HERE, CONFIG_PATH)"]),
    ("the steps a cut-short start left \"already\" feed no rewrite",
     [("        moved.setdefault(_old, _new)\n", "        pass\n")],
     ["migrate: a start cut short between the rename and the rewrites is repaired - hashes and aliases follow, "
      "once"]),
    ("two processes move at once (no named mutex)",
     [("            self.h = k.CreateMutexW(None, 0, self.name)\n", "            self.h = None\n")],
     ["migrate: two copies of the app started together move the folders one at a time"]),
    ("/api/pc/organize ignores a running transfer",
     [("        if any(_busy_on(srv, p) for p in cand if p and os.path.isdir(p)):\n", "        if False:\n")],
     ["routes: /api/pc/organize refuses (409) while a job holds a file under a folder it would move"]),
    ("main() makes the main tree BEFORE it moves the folders",
     [("    try:\n        migrate_main_drive(cfg)\n    except Exception as e:                       # noqa: BLE001 - a folder move never stops a start\n"
       "        print(\"[folders] the folders were not moved this start: %r\" % (e,))\n"
       "    os.makedirs(ICON_DIR, exist_ok=True)\n    cfg = _adopt_library_root(cfg)\n",
       "    os.makedirs(ICON_DIR, exist_ok=True)\n    cfg = _adopt_library_root(cfg)\n"
       "    try:\n        migrate_main_drive(cfg)\n    except Exception as e:                       # noqa: BLE001 - a folder move never stops a start\n"
       "        print(\"[folders] the folders were not moved this start: %r\" % (e,))\n")],
     ["migrate: main() moves the main drive right after the single-instance guard"]),
    ("the watch thread never ticks the drive list",
     [('        did["drives_changed"] = bool(pcfolders.DRIVES.tick(force=force))\n',
       '        did["drives_changed"] = False\n')],
     ["watch: DRIVES.tick() runs on every tick"]),
    ("a changed set of roots waits for the fingerprint",
     [('    now_all = bool(did["roots_changed"] or flagged or did["drives_changed"] or did["migrated"] or wanted)\n',
       "    now_all = False\n")],
     ["watch: a drive plugged in (a changed set of roots) rescans at once, without the settle wait"]),
    ("removable roots walked on every tick",
     [('    walk_removable = now_all or st["tick"] % 3 == 0\n', "    walk_removable = True\n")],
     ["watch: a root on a removable drive is walked every third tick"]),
    ("the watch tick ignores a flagged root",
     [("    flagged = take_flagged()\n    did[\"flagged\"] = sorted(flagged)\n",
       "    flagged = {}\n    did[\"flagged\"] = sorted(flagged)\n")],
     ["watch: a root a serve found unreadable re-reads the drives and rescans at once"]),
    ("the main Mutant Shop's Game Mods not listed while the payloads wait",
     [(PCF, "        if not real_paths_equal(pr, mr) and _calm(f.isdir, os.path.join(mr, GAME_MODS_DIR)):\n",
       "        if False:\n")],
     ["payloads: while the payloads wait in their 3.99.5 folder, the main Mutant Shop's Game Mods is read"]),
    ("payload_roots leaves every other drive out",
     [(PCF, '        for path in (d.get("payload_folder") or "", d.get("legacy_payloads") or ""):\n',
       "        for path in ():\n")],
     ["payloads: another drive's payload folder is read through the drive cache (C5)"]),
    ("the payload panel asks pcfolders for the roots in the request",
     [(PAY, "        roots = _payload_roots(cfg)\n", "        roots = pcfolders.payload_roots(cfg)\n")],
     ["payloads: in the running server the panel reads other drives' folders from its cached roots"]),
    ("main() never hands the panel its cached roots",
     [("    payload_engine.set_roots_provider(cached_payload_roots)\n", "")],
     ["payloads: in the running server the panel reads other drives' folders from its cached roots"]),
    ("the payload panel's path relative to the main folder",
     [("payload_engine.item_root(srv.cfg, it)).replace(os.sep, \"/\")\n",
       "payload_engine.source_root(srv.cfg)).replace(os.sep, \"/\")\n")],
     ["payloads: an item on another drive is named by its path in its own folder"]),
    ("the Update lane's note written beside the item (another drive's folder)",
     [("                _pd = payload_engine.write_folder(srv.cfg, it)\n",
       "                _pd = os.path.dirname(payload_engine.local_path(srv.cfg, it) or \"\")\n")],
     ["payloads: its notes are written in the main folder (write_folder) at every note site"]),
    ("a game's mod written into the 3.99.5 payload folder while the payloads wait",
     [(PAY, "    if rid == pcfolders.MAIN_SHOP_ROOT_ID or head == GAME_MODS.lower():\n        if pcfolders.main_move_waits(cfg):\n",
       "    if False:\n        if pcfolders.main_move_waits(cfg):\n")],
     ["payloads: while the payloads wait, a game's mod is written in the main Mutant Shop"]),
    ("the main Mutant Shop taken for a read-only folder",
     [(PAY, "        roots = [p_ for rid_, p_ in _ro_roots.items() if rid_ != pcfolders.MAIN_SHOP_ROOT_ID]\n",
       "        roots = list(_ro_roots.values())\n")],
     ["payloads: while the payloads wait, a game's mod is written in the main Mutant Shop"]),
    ("a game's mod makes the main Mutant Shop while the main drive's move waits",
     [(PAY, '        if pcfolders.main_move_waits(cfg):\n'
            '            return ""                            # nothing under the new name while its move waits\n',
       '        if False:\n            return ""\n')],
     ["payloads: while the main drive's move waits, a game's mod is refused"]),
    ("main_move_waits never says the move waits",
     [(PCF, "    return bool(_games_while_move_waits(cfg, fs))\n", "    return False\n")],
     ["payloads: while the main drive's move waits, a game's mod is refused"]),
    ("download_asset goes on with nowhere to write",
     [(PAY, '    if not wr:\n        info["code"] = "move-waits"\n        return False, pcfolders.MOVE_WAITS_SENTENCE, ""\n', "")],
     ["payloads: while the main drive's move waits, a game's mod is refused"]),
    ("seed_bundled goes on with nowhere to write",
     [(PAY, "    if not wr:\n        return False, pcfolders.MOVE_WAITS_SENTENCE      # a game's mod while the main move waits\n",
       "")],
     ["payloads: while the main drive's move waits, a game's mod is refused"]),
    ("unpack_zip says there is no place while the main move waits",
     [(PAY, "            return False, (pcfolders.MOVE_WAITS_SENTENCE if pcfolders.main_move_waits(cfg)\n"
            "                           else \"There is no recorded place for that file.\"), {}\n",
       "            return False, \"There is no recorded place for that file.\", {}\n")],
     ["payloads: while the main drive's move waits, a game's mod is refused"]),
    ("the panel takes the main Mutant Shop from the cache (listed only at the next watch tick)",
     [(PAY, "            ms = pcfolders.main_shop_root(cfg)\n            if ms is not None:\n"
            "                out.insert(1 if out else 0, ms)\n            return out\n",
       "            return roots\n")],
     ["payloads: a game's mod written into a new Game Mods folder of the main Mutant Shop is in the catalogue "
      "at once"]),
    ("a file copied onto another drive later takes a 3.99.5 name (another drive's record not kept to)",
     [('                if c.get("key_serial") and rank >= 0 and c["_entry"] in places:\n', "                if False:\n")],
     ["keys: a file added on another drive's listed folder (before a main-drive one) never re-points a main-drive URL",
      "keys: a rename or a delete on another drive moves no main-drive key"]),
    ("a key in use renumbered like any other (nothing put first)",
     [("        _held = self._keys_in_use(roots)\n", "        _held = {}\n")],
     ["keys: a same-named file added earlier on the main drive during a serve",
      "keys: a key a queue job holds keeps its file across a rescan"]),
    ("a served old name (an alias) not held",
     [("        for k, p in ALIASES.keys_naming(busy).items():\n", "        for k, p in {}.items():\n")],
     ["keys: a same-named file added earlier on the main drive during a serve"]),
    ("a queue job's key not held",
     [('            k = t.get("key")\n            if not k:\n                continue\n',
       '            k = None\n            if not k:\n                continue\n')],
     ["keys: a key a queue job holds keeps its file across a rescan"]),
    ("another drive's empty listed folder left unrecorded",
     [('            if files or not c.get("_hole") or c.get("_had"):\n', "            if files:\n")],
     ["keys: another drive's listed folder that held nothing is recorded so"]),
    ("another drive's record not kept to AND a folder pulled out during the walk recorded with what that walk saw",
     [('                if c.get("key_serial") and rank >= 0 and c["_entry"] in places:\n', "                if False:\n"),
      ('            if c.get("_had") and c.get("_left"):\n', "            if False:\n")],
     ["keys: a drive pulled out during a scan leaves the record of what its folder held"]),
    ("another drive's record not kept to AND old names recorded by a scan a listed folder left during",
     [('                if c.get("key_serial") and rank >= 0 and c["_entry"] in places:\n', "                if False:\n"),
      ("            if not _left:\n                _alias_old_drive_keys(k395_old, reg)\n",
       "            if True:\n                _alias_old_drive_keys(k395_old, reg)\n")],
     ["keys: a drive pulled out during a scan leaves the record of what its folder held"]),
    ("a stale old name (an alias the registry now gives to another file) held for a served file",
     [("            if not reg_names(k) and lib_file(p):\n                out.setdefault(k, (p, False))\n",
       "            if lib_file(p):\n                out.setdefault(k, (p, False))\n")],
     ["keys: serving another drive's file whose old name a main-drive file now holds moves no main-drive URL"]),
    ("an empty record dropped while its folder is unplugged",
     [('            if files or not c.get("_hole") or c.get("_had"):\n', '            if files or not c.get("_hole"):\n')],
     ["keys: another drive's listed folder that held nothing keeps that record while it is unplugged"]),
    ("a submitted job holds no key",
     [("        if st not in _PKG_TERMINAL_STATES or st == \"submitted\":\n",
       "        if st not in _PKG_TERMINAL_STATES:\n")],
     ["keys: a job the console can still pull holds its key"]),
    ("a job that ended stalled or unconfirmed holds no key",
     [("        return st == \"error\" and t.get(\"fail_reason\") in cls._KEY_HELD_ERRORS\n", "        return False\n")],
     ["keys: a job the console can still pull holds its key"]),
    ("a game stored as a folder not held by its job",
     [("            return (bool(p) and (os.path.isfile(p) or os.path.isdir(p))\n",
       "            return (bool(p) and os.path.isfile(p)\n")],
     ["keys: a game stored as a folder that a queue job holds keeps its key"]),
    ("another drive's key in use not put first in the registry",
     [("            if _preg:\n                reg[_pk] = _pp\n", "            if False:\n                reg[_pk] = _pp\n")],
     ["keys: another drive's key in use keeps its file when a same-named file is added before it there"]),
    ("a served file outside the library (a homebrew) held as a library key",
     [("            return (bool(p) and (os.path.isfile(p) or os.path.isdir(p))\n"
       "                    and pcfolders.root_of_path(p, live) is not None)\n",
       "            return bool(p)\n")],
     ["keys: a served homebrew whose serve key is an old library name moves no key and records no old name"]),
    ("no rescan when a held key leaves its window",
     [("            if set(_lib._held) - set(_lib._keys_in_use(roots)):\n", "            if False:\n")],
     ["watch: a key held while it was in use falls back at the next tick once it is not"]),
    ("the last listed folder on another drive never recorded",
     [('            if i == len(ranked) - 1 and not c.get("key_serial") and not (c.get("_hole") and c.get("_had")):\n',
       "            if i == len(ranked) - 1:\n")],
     ["keys: a file added later to the last listed folder on another drive gets its drive key only"]),
]


def _patches(reps):
    """[(file, old, new)] - a two-element replacement is server.py's."""
    return [(SRV,) + tuple(r) if len(r) == 2 else tuple(r) for r in reps]


def perturb():
    texts = dict((f, io.open(os.path.join(ROOT, *f.split("/")), encoding="utf-8").read()) for f in (SRV, PCF, PAY))
    bad = []
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    dry = "--texts" in sys.argv
    for label, reps, reds in PERTURBATIONS:
        if only and only not in label:
            continue
        t = dict(texts)
        miss = False
        for f, old, new in _patches(reps):
            n = t[f].count(old)
            if n != 1:
                bad.append("%s: its replacement in %s matched %d times" % (label, f, n))
                miss = True
                break
            t[f] = t[f].replace(old, new)
        if miss:
            print("%-90s %s" % (label[:90], "UNMATCHED"))
            continue
        if dry:
            continue
        d = tempfile.mkdtemp(prefix="pms-pcfs-p-")
        p = os.path.join(d, "companion_under_test.py")
        io.open(p, "w", encoding="utf-8").write(t[SRV])
        for f in (PCF, PAY):
            if t[f] != texts[f]:
                io.open(os.path.join(d, f.split("/")[-1]), "w", encoding="utf-8").write(t[f])
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--server", p, "--moddir", d, "--json"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
        out = r.stdout.decode("utf-8", "replace")
        line = [x for x in out.splitlines() if x.startswith("RESULTS ")]
        res = json.JSONDecoder().raw_decode(line[-1][8:])[0] if line else {}   # (a thread's print can follow it on the line)
        hit = dict((n, [k for k in res if k.startswith(n)]) for n in reds)
        still = [n for n in reds if not hit[n] or any(res.get(k) is not False for k in hit[n])]
        print("%-90s %s" % (label[:90], "red" if not still else "STILL GREEN: %s" % still))
        if still:
            bad.append(label)
        shutil.rmtree(d, ignore_errors=True)
    recorded = [x[len("# PERTURBED: "):].split(" -> ")[0].strip()
                for x in io.open(os.path.abspath(__file__), encoding="utf-8").read().splitlines()
                if x.startswith("# PERTURBED: ")]
    if recorded != [p[0] for p in PERTURBATIONS]:
        bad.append("the # PERTURBED: header lines are not the PERTURBATIONS list")
    print("perturbations: %d, still green or unmatched: %d" % (len(PERTURBATIONS), len(bad)))
    for b in bad:
        print("  " + b)
    return 1 if bad else 0


def _drop_work():
    """The temporary folder, gone - also when a handle a stopped test server held lets go of its
    folder a moment late (an empty folder was left behind under a busy --perturb run)."""
    import gc
    for _i in range(5):
        shutil.rmtree(WORK, ignore_errors=True)
        if not os.path.exists(WORK):
            return
        gc.collect()
        time.sleep(0.4)
    import atexit
    atexit.register(shutil.rmtree, WORK, True)


def main():
    if "--perturb" in sys.argv or "--texts" in sys.argv:
        rc = perturb()
        _drop_work()
        return rc
    for fn in (t_config, t_roots, t_keys, t_keys_unplug, t_keys_inuse, t_keys_inuse_more, t_walk, t_serve,
               t_identity, t_routes,
               t_copy, t_folders, t_migrate, t_watch, t_payloads):
        try:
            fn()
        except Exception:                                             # noqa: BLE001
            import traceback
            ok("(no group crashes: %s)" % fn.__name__, False, traceback.format_exc()[-1500:])
    failed = [n for n, good, _d in RESULTS if not good]
    names = [n for n, _g, _d in RESULTS]
    if len(set(names)) != len(names):
        failed.append("(check names are unique)")
        print("FAIL check names are not unique: %s" % sorted(set(n for n in names if names.count(n) > 1)))
    if "--json" in sys.argv:
        print("RESULTS " + json.dumps(dict((n, good) for n, good, _d in RESULTS)))
    _drop_work()
    if failed:
        print("test_pc_folders_server: %d of %d checks FAILED" % (len(failed), len(RESULTS)))
        return 1
    print("test_pc_folders_server: OK (%d checks)" % len(RESULTS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
