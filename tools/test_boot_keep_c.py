#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PERTURBED: pms_keep_decide's project fields removed (int fam = 0) -> "D2: Kstuff-NG delivered into PB_DIR beside the lite bundle - kept, never ranked against it (S11)"
# PERTURBED: step 2b's same-project condition removed -> "D2: NG in PB_DIR and a newer LITE slot - never adopted across projects"
# PERTURBED: step 3's same-project condition removed -> "D2: step 3 never puts delivered lite bytes into an older NG slot"
# PERTURBED: step 2 (no file) adopts a slot of another project -> "D2: no file and a newer NG slot - the lite bundle is written, the slot never adopted"
# PERTURBED: every stem read as a family (int fam = 1) -> "keep: B4.2a an older note gets the bundle" (the non-family rule no longer 3.99.5's to the byte)
# PERTURBED: projects compared case-sensitively in pms_same_project -> "one-project family: ..." and "D2: a project named in another case of letters is the same project"
# 4.0.0 - the deferred table (D6), the policy chars, the wiring and autostart beside Kraken (E7.7), each broken once on a copy:
# PERTURBED: the slot-sha gate removed -> "D6: the slot's copy changed since - the row is dropped with a log line, nothing done"
# PERTURBED: the WORKING gate removed -> "D6: not WORKING (a suspend) - it waits, and the minute is lost"
# PERTURBED: the 60 s wait removed -> "D6: ...nothing at 59 s"
# PERTURBED: the re-read before acting removed -> "D6: the facts read AGAIN right before acting see the next game - it waits (and the minute starts again)"
# PERTURBED: jailbreak stems given rows -> "D6: a jailbreak-layer stem never gets a row of any kind"
# PERTURBED: NEVER stems given restart rows -> "D6: a stem that is never restarted never gets a restart row (NEVER_AUTO)"
# PERTURBED: a game holds back the hand-over too -> "D6/D5: a hand-over row acts while a game runs"
# PERTURBED: the six-hour limit removed -> "D6: a row six hours old is dropped, said in the log"
# PERTURBED: one row per stem dropped -> "D6: one row per stem - the newest wins"
# PERTURBED: rest_watchdog no longer ticks the table -> "D6: the existing watcher (rest_watchdog) must run pl_defer_tick() every 5 s"
# PERTURBED: /api/payloads/deferred answers {} -> "D6: GET /api/payloads/deferred must answer with pl_route_deferred"
# PERTURBED: /api/helpers without pl_mounter -> "E7.7: /api/helpers must say which mounter runs (pl_mounter) and keep shadowmount true for either"
# PERTURBED: pl_stem_autoloaded reads no "repo/" line -> "E7.7: ...nor while a repository copy of Kraken Mount is in it"
# PERTURBED: pl_mounter, or the health answer, connects to 10101 itself -> "E7.7: only pl_smp_port_up may connect to ShadowMountPlus's API port..." (pl_mounter also -> "E7.7/S31: ...10101 ... was not connected to by the whole boot")
# PERTURBED: autostart's conflict skip removed -> "E7.7: autostart does not start ShadowMountPlus while Kraken Mount answers its port - the boot log says kraken-mount-owns-mounting"
# PERTURBED: (pms_keep.h) pms_policy_word without 'o'/'u' -> "policy chars: 'o' is run-once and 'u' self-update; a char this build does not know is stage"
# PERTURBED: (pms_keep.h) pms_restart_decide's run-once branch removed -> "policy chars: an Update never RESTARTS a run-once payload (stage, why run-once)..."
# PERTURBED: (pms_keep.h) pms_explicit_restart_decide's run-once refusal removed -> "policy chars: ...nor does a press (refuse, run-once)"
# PERTURBED: (pms_keep.h) pms_pending_why's self-update mapping removed -> "policy chars: ...and pending until the next boot, autoloaded or not"
# 4.0.0, each broken once on a copy:
# PERTURBED: (F1/H2) every due act started in one tick -> "D6 (F1/H2): two rows due in the same tick..." + "D6 (F1): while one row's act still runs no other starts..."
# PERTURBED: (F1) AGAIN settled as DONE -> "D6 (F1): the restart lane taken when the act looks..." + "D6 (F1): an act the lane turned away (busy) keeps its row..."; the lane ignored at the act -> the former
# PERTURBED: (F1) a FAIL retried for ever -> "D6 (F1): an act that did not start (Payload Manager refused) tries again a minute later - three tries..."
# PERTURBED: (F3) a wake not a blocker -> "D6 (F3): a minute counted before a rest is no minute..." + "D6 (F3): a wake seen by the look right before the act..."; the tick put back before the wake check -> "D6: rest_watchdog must tick the deferred table AFTER it has looked for a wake (F3)"
# PERTURBED: (F5) others-waiting removed from the table's blockers -> "D6 (F5): our hand-over waits while another row waits..."
# PERTURBED: (F8) pl_power_working reads unknown flags as awake -> "D4.4/D6 (F8): the console is awake only when its flags were read and say WORKING..."
# PERTURBED: (M1) the act's look reads the memory (fresh 0) -> "D6 (M1): the tick reads the facts from memory, the look right before the act asks afresh"; pl_defer_read_facts passes 0 -> "D6: pl_defer_read_facts must ask the game with its `fresh`..."; running_bigapp_get ignores fresh -> "D6 (M1): a game started a second ago..."
# PERTURBED: (L1) pl_defer_drop_stem a no-op -> "D6 (L1): a run-once done another way ends ITS row..."
# PERTURBED: pl_defer_unacted not called for a replaced copy, six hours, or the third worker that could not be started, or called for every try -> "gone without its act: ..." of each; a row that gave way to other bytes not told (pl_defer_drop_stem, pl_defer_add_ex), or told although its own bytes are there -> "...never for an act that was done..."; asked for a pack or our hand-over -> "...are not a slot copy's"
# PERTURBED: payload_bootstrap reads the remembered process list before it starts one -> "B4.5: payload_bootstrap must ask Payload Manager's list NOW..."
# PERTURBED: pl_defer_json clears the table -> "D6: pl_defer_json must only read the table..."
# PERTURBED: (gates F3) PL_DEFER_MAX 17 -> "D6: at most 16 rows"
# PERTURBED: a row replacing an acting one made not acting -> "D6: a newer delivery replacing a row whose act still runs waits for that act..."
# PERTURBED: (re-run on the rebuilt table) the slot-sha gate, the WORKING gate, the 60 s wait, the re-read before acting, the game gate on our hand-over, the six-hour limit, one row per stem, the watcher's tick - each removed -> its check above (all red)
# 4.0.0 (D6's fourth action, 'pack'), each broken once on a COPY of server.c:
# PERTURBED: "pack" dropped from pl_defer_action_ok -> "D6: a pack row keeps its zip..."; the pack-needs-zip-and-map refusal removed -> "a pack with no map or no zip get no row"
# PERTURBED: a pack row may act while the app runs (pack added to pl_defer_not_ours's test) -> "a pack row waits while the app runs..."; the pending-hash wait removed from the tick -> "a zip still being hashed waits..."
# PERTURBED: the release of a dropped row's zip removed (pl_defer_drop_if) -> "the zip's bytes changed since..."; of a replaced row's zip -> "one row per item..."; of an acted row's zip (pl_defer_act) -> "...and its zip goes with the row" + "a newer row over a pack whose act still runs..."
# PERTURBED: the third failed start keeps its zip (the tick's release removed) -> "a pack act whose worker could not be started three times..."; pl_defer_drop_stem keeps it -> "a waiting pack row done another way goes..."
# 4.0.0 (the process of a start, pid= in the ran record), each broken once on a COPY of shared/pms_note.h:
# PERTURBED: pms_ran_format writes no pid -> "ran format: 'the process that start made...'" + "ran round trip: ... - pid"
# PERTURBED: pms_ran_format writes pid=0 when none is known -> "ran format: ... want" of every record without one
# PERTURBED: a pid that does not fit is left out, and the rest of the record written -> "ran format: 'no room for the pid: no record'"
# PERTURBED: pms_ran_parse does not read pid -> "ran parse: 'the pid read back, in any place' - pid"
# PERTURBED: pms_ran_parse takes a pid that is no number for a broken record (pid in RALL) -> "ran parse: 'a pid that is no number is none...' - ok"
# PERTURBED: 1010 out of pms_pc_port_refused -> "pms_pc_addr_ok('10.0.0.50', 1010, ...) says 1, want 0" + "pms_pc_port_refused(1010) says 0"
# 4.0.0 (E7.13's lists, D6's two sentences, Kraken Mount's port), each broken once on a COPY of shared/pms_keep.h:
# PERTURBED: noupdate, pswloader, browserps5, bazzite-bootc-loader, ps4debug-ng, ps5debug-ng, patch-bundle-loader-prospero taken out of PMS_NEVER_AUTO, one at a time -> "E7.13 NEVER_AUTO: <stem> is never restarted by any lane" + "...nor <stem> under that name in the process list"
# PERTURBED: kraken-mount taken out of PMS_GAME_GUARD -> "E7.13 GAME_GUARD: kraken-mount waits while a game runs" + restart_cases.json's "4.0.0 E7.13: Kraken Mount pressed while a game runs..."
# PERTURBED: pms_word_is accepts a name that only begins with a listed one -> "E7.13 control: noupdate-x is in neither list" + "...kraken-mount-x..."
# PERTURBED: the run-once sentence removed from pms_restart_said; the self-update one in other words -> "pms_restart_said('run-once' / 'self-update') says ..., restart_cases.json's _said is ..."
# PERTURBED: 8097 out of pms_pc_port_refused -> "pms_pc_addr_ok('10.0.0.50', 8097, ...) says 1, want 0" + "pms_pc_port_refused(8097) says 0"; 8096 refused as well -> "pms_pc_addr_ok('10.0.0.5', 8096, ...) says 0, want 1"
# PERTURBED: restart_cases.json (a copy) without _said["run-once"] -> "restart_cases.json's _said does not give run-once and self-update a sentence each"
# 4.0.4 (C2, the note the build's own table contradicts), each broken once on a COPY of shared/pms_keep.h (PMS_KEEP_SHARED):
# PERTURBED: pms_keep_decide never reads table_v (`int mislabel = 0;`) -> "keep: 4.0.4 C2 the 13.60 PS5: ..." (fv, why, delivered, pby, note), "keep: 4.0.4 C2 ...and with the release in the primary slot..." (KEEP_FILE, not adopted), "keep: 4.0.4 C2 a build that carries the release (re-pinned)..." (KEEP_FILE, file-same)
# PERTURBED: a mislabel's note left as it is (the KEEP_FILE branch's `&& !mislabel` dropped) -> "keep: 4.0.4 C2 the 13.60 PS5: ..." (pby 'pc', the note left)
# PERTURBED: a mislabel still counted as delivered (`&& !mislabel` dropped from out->delivered) -> the first three "keep: 4.0.4 C2" rows (delivered True)
# PERTURBED: the rule read both ways (`ver_cmp(note->tag, tv) != 0` for pms_newer) -> "keep: B4.2 the bundle's bytes with a by=bundle note that names an older catalogue version: the note follows the catalogue" - an older note is left to the bundle, as it was
# 4.0.4 (a press's note that calls the bytes OLDER than the table does; a name with no number), each broken once on a COPY of shared/ (PMS_KEEP_SHARED, --no-consoles), 4 of 4 red:
# PERTURBED: named_older never set (`int named_older = 0 && ...`) -> "keep: 4.0.4 named older: a press's note that calls the file's bytes OLDER than the tables do..." (WRITE_BUNDLE, v1.1 over v1.2), "keep: 4.0.4 named older ...and with an older slot (v1.0)..." and "...the primary slot holding those very bytes..." (fv v1.0)
# PERTURBED: the mislabel read both ways for every note again (`tv[0] && ver_cmp(note->tag, tv) != 0`), on this code -> "keep: B4.2 the bundle's bytes with a by=bundle note...", the three "4.0.4 named older" rows above (delivered, pby, the note rewritten) and "keep: 4.0.4 named older control: a table name with no number in it ("latest")..." (fv latest, the v1.10 bundle over v1.11)
# PERTURBED: named_older for the bundle's own bytes too (`!file_is_bundle` dropped) -> "keep: 4.0.4 named older control: a press's note that calls the bundle's own bytes older is read by its note, as B4.2 has it..." (KEEP_FILE file-same)
# PERTURBED: named_older not counted as delivered (`&& !named_older` in out->delivered) -> the three "4.0.4 named older" rows (delivered False)
# 4.0.4 (named_older for every note over bytes that are not the bundle's; port 8082 off the list), each broken once on a COPY of shared/ (PMS_KEEP_SHARED, --no-consoles), the test's own text edited in memory where it says so:
# PERTURBED: named_older for a press's note only again (`&& pms_by_press(note->by)`) -> "keep: 4.0.4 named older (any writer): a note the BOOT wrote...", "...one an adoption wrote (by=slot)..." and "...one an older build's bundle wrote (by=bundle)..." (WRITE_BUNDLE, v1.1 over v1.2; 17 red); the v1.3 control stays green
# PERTURBED: such a file's note rewritten by=boot with the table's name (`&& !named_older` in the KEEP_FILE branch) -> the three "4.0.4 named older" press rows and the three "named older (any writer)" rows (the note written, pby boot, the press's slot not staged; 12 red)
# PERTURBED: 8082 back in pms_pc_port_refused alone -> "pms_pc_port_refused's list and this test's PC_OWN_PORTS differ: only the header [8082]..."
# PERTURBED: 8082 back on both lists (the header and PC_OWN_PORTS, as they stood when Garlic SaveMgr's entry was held out) -> "refused as a console's own, but named by no catalogue entry and no part of either console's stack (STACK_PORTS): [8082]..."
# 4.0.4 day names (a day against a number is never ranked for a slot), each broken once on a COPY of shared/ (PMS_KEEP_SHARED, --no-consoles):
# PERTURBED: step 3 without pms_rankable -> "keep: 4.0.4 day names: a press's copy named by its day (nightly-2026-12-04) beside a writable slot..." (stage_slot True)
# PERTURBED: step 2b without pms_rankable -> "keep: 4.0.4 day names ...and a press's numbered copy (v1.0.1) beside a slot named by its day..." (ADOPT_SLOT, the day's build over v1.0.1) and that no-file row's second boot
# PERTURBED: step 2 (no file) without pms_rankable -> "keep: 4.0.4 day names ...and with no file, a slot named by its day is not adopted..." (ADOPT_SLOT, no-file-slot-newer)
# PERTURBED: pms_day_named never true -> the three "4.0.4 day names" rows above (9 red); pms_rankable never true -> "keep: 4.0.4 day names control: a press's copy of a later day..." (stage_slot False) among 37 red
"""Gate: the boot keep rule, the restart decisions and the version note, as BOTH consoles run them.

WHY THIS EXISTS. A power cycle used to bring old payload versions back: the boot compared a note's
TAG and a file's SIZE with the bundle, so a phone place with no tag, a 3.99.4 companion's send (no
note) and every update whose tag this build could not compare were overwritten at the next boot.
3.99.5 decides by sha256 in ONE pure function both consoles call - shared/pms_keep.h - and writes
and reads its notes through ONE parser - shared/pms_note.h (CONTRACT_3995 B1, B4, C3).

WHAT IT RUNS (tools/fixtures/boot_keep_cases.json):
  * keep     every B4 case; then each one BOOTED A SECOND TIME with the first answer applied
             (bytes, note, slot): the second boot must write nothing - a power cycle never undoes
             what the previous one settled; (4.0.4) each with table_v, what the build's own tables call the
             file's bytes (a case's `table`, else bver for the bundle's own bytes), so a note that calls them
             newer than that is no name (the WebKit autoloader installer's rows) - and a note over
             bytes other than the bundle's that calls them older is read as that name, whoever wrote it (a
             press, the boot, an adoption, an older build's bundle), so the boot never puts an older bundle
             over them; a name with no number in it ranks against no note;
  * D2       (4.0.0) ONE PROJECT PER COPY, the family cases kept in this file (FAMILY_KEEP_CASES)
             through the same checks and second boot: Kstuff-NG delivered beside the lite bundle is
             kept ("other-project"), a family file nobody can name is kept ("unproven"), a slot is
             adopted only of the winner's project and staged into only by the same project; and
             every fixture case again as a ONE-project family, whose every answer must equal the
             one with no project at all (the rule may only refuse to cross projects);
  * restart  every C3.1 and C3.2 row through pms_restart_decide / pms_explicit_restart_decide,
             pms_pending_why (A7.2) and pms_next_for_why (D1); and (4.0.0, E7.13) each stem this
             version adds to the NEVER set and the game-guard set, with catalogue facts that would
             let it restart - by its stem, by its file's name and by its process name - beside names
             that only begin with one of them;
  * console  the console's own guard from its PAYLOAD_POLICY row (C3.3 defence in depth): a stem
             with no row is never restarted, and restart=1 for a jailbreak, helper or manual stem
             is refused whatever the request claims - over hand-written rows, and over EVERY row
             of the generated PAYLOAD_POLICY tables of both consoles, found the way the consoles
             find them (PMS_POLICY_FIND: by stem, then by process name);
  * notes    parse and format cases; every formatted note is read back by the new parser and by
             the 3.99.4 readers - dl_taken_version LIFTED from server.c AND from github_lane.h,
             and payloads.note_tag - which must all see its tag;
  * journal  the .known line (B3) and the ran record with its "started in this boot" rule (A5),
             which both consoles read with pms_note.h's helpers;
  * said     pms_restart_said, the sentence a restart step that did not run carries instead of
             its reason code: word for word the PC's own (_PL_SKIP_SAID in companion/server.py,
             read as text, never imported) for every code the PC has words for, restart_cases.json's
             `_said` (4.0.0, D6: run-once and self-update, one text for both), and a sentence - never
             a bare code - for any other;
  * plain    pms_plain_words, the transport's words as a download's sentence carries them in its
             brackets: a raw code ("connect=0x80431234", "(0x8095f006)") or a path it could not
             write never reaches a screen, everything else is kept, and an answer is never cut
             inside a character;
  * style    every sentence those two give, held to tools/message_report.py's own house-style rules
             (lint) - that gate reads the consoles' .c files, not shared/;
  * pcs      pms_pc_addr_ok, what an address a device announced may leave in a console's PC table
             (E6, E7): the PS4's 24 refused announcements, both consoles' own ports on any address,
             the console's own address on any port, and the shapes that are kept.
Plus (4.0.0): the PS5's DEFERRED TABLE (D6) - its rule lifted out of server.c with this test's own facts,
clock and act: a row only for what may have one, the minute after the blocker clears, the slot's bytes, WORKING,
the re-read before acting, a hand-over a game does not hold back, six hours, nothing after a reboot - the two
new policy chars ('o' run-once, 'u' self-update) through pms_keep.h's decisions, the wiring (the watcher's
tick, the read-only route, /api/helpers' mounter), and the boot's autostart beside Kraken Mount (E7.7) on
tools/test_pldmgr_c.py's payload-facts program.
Plus, when they exist: tools/fixtures/restart_cases.json (the companion's and the page's shared
table, G2.3) - its `cases` through both C decisions and pms_pending_why, its `policy_cases`
through the console's guard - and payloads.parse_note on every parse case.

HOW. The version rule (ver_cmp) and the 3.99.4 note reader are lifted out of server.c and out of
github_lane.h by text, both copies into one program, so the PS4's copies are what run its half.
Built with the host gcc, or WSL's. Then both headers are compiled on their own with the PS5 and
the PS4 console toolchains (-Wall -Wextra -Werror, into /tmp) when WSL has them; say so when not.

    python tools/test_boot_keep_c.py               # everything
    python tools/test_boot_keep_c.py --no-consoles # skip the two console toolchains

PMS_KEEP_SHARED, PMS_KEEP_SERVER_C and PMS_KEEP_GITHUB_LANE point the test at edited copies of
shared/, server.c and github_lane.h - for perturbation runs only.
"""
import ast
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
# PERTURBATION RUNS point these at edited copies, so proving that a check bites never means
# editing the shipped files. Unset, they are the repository's own.
SHARED = os.environ.get("PMS_KEEP_SHARED") or os.path.join(ROOT, "shared")
CASES = os.path.join(HERE, "fixtures", "boot_keep_cases.json")
RESTART_CASES = os.path.join(HERE, "fixtures", "restart_cases.json")
SERVER_C = os.environ.get("PMS_KEEP_SERVER_C") or os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
GITHUB_LANE = (os.environ.get("PMS_KEEP_GITHUB_LANE")
               or os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h"))
# The generated tables (py's, from the catalogue): the console's guard is run over their rows.
POLICY_HEADERS = (("POL_PS5", "PS5", os.path.join(ROOT, "ps5-app", "onconsole", "payload_versions.h")),
                  ("POL_PS4", "PS4", os.path.join(ROOT, "ps4-app", "onconsole", "payload_versions.h")))

from ps4_sync_cheat_core import defn                           # noqa: E402

ACTIONS = {1: "KEEP_FILE", 2: "WRITE_BUNDLE", 3: "ADOPT_SLOT"}
# B1's seven writers: the only `by` a note carries (pms_note_by_ok).
NOTE_BY = ("pc", "console", "phone", "boot", "slot", "bundle", "self")
# D1: a pending reason as the queue row's `next`.
NEXT_FOR_WHY = {"game-running": "after-game", "transfer-running": "after-transfer"}
# The PC's words for why a restart was left out (S._PL_SKIP_SAID), which the consoles' restart step
# says too. PMS_KEEP_COMPANION points it at another copy, for perturbation runs only.
COMPANION_SERVER = (os.environ.get("PMS_KEEP_COMPANION")
                    or os.path.join(ROOT, "companion", "server.py"))
# A reason code, not a sentence: one lower-case word with dashes. The page hides such a msg.
BARE_CODE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# Codes the PC has no words for, which a console's step can still meet: each must read as a sentence.
SAID_EXTRA = {"not-running": "It is not running", "": "It was not restarted",
              "no-such-reason": "It was not restarted"}
# THE TRANSPORT'S WORDS MADE PLAIN (pms_plain_words, D2): what a download's sentence carries in its
# brackets. (raw, osz, want). The two sentences that stand in for a reply of codes or for a path:
PLAIN_LINK = "this console's connection to that site failed"
PLAIN_FILE = "the file could not be created on that drive"
PLAIN_CASES = [
    # the https lane's own shapes (PMS_HD_FAIL, https_download)
    ("connect=0x80431234", 220, PLAIN_LINK),
    ("netpool=0x80020001", 220, PLAIN_LINK),
    ("ssl=0x1 http=0x2", 220, PLAIN_LINK),
    ("open=0x2", 220, PLAIN_FILE),
    ("this console refused the site's security certificate (0x8095f006)", 220,
     "this console refused the site's security certificate"),
    ("the connection dropped at 1234 bytes (0x80431234)", 220, "the connection dropped at 1234 bytes"),
    ("(0x80020001)", 220, PLAIN_LINK),
    # the plain-http lane's (http_download): a path is not something to act on
    ("cannot write /mnt/usb0/homebrew/x.elf.part", 220, PLAIN_FILE),
    # a code in a shape neither lane writes today still never reaches the screen
    ("rc 0x80020002 while reading", 220, PLAIN_LINK),
    # words are kept as they are
    ("connection dropped at 1234 bytes", 220, "connection dropped at 1234 bytes"),
    ("server returned HTTP 404", 220, "server returned HTTP 404"),
    ("the server answered HTTP 403", 220, "the server answered HTTP 403"),
    ("canceled", 220, "canceled"),
    ("could not write to storage at 12 bytes (disk full?)", 220,
     "could not write to storage at 12 bytes (disk full?)"),
    ("this console could not look up the address - load the shop again", 220,
     "this console could not look up the address - load the shop again"),
    ("cannot reach 10.0.0.5:8710", 220, "cannot reach 10.0.0.5:8710"),
    ("short transfer: got 1 of 2 bytes", 220, "short transfer: got 1 of 2 bytes"),
    ("rate=fast", 220, "rate=fast"),
    ("got 0x", 220, "got 0x"),
    ("", 220, ""),
    # one line, and never half of a character
    ("dropped\nsecond line", 220, "dropped"),
    ("\u00e9" * 300, 21, "\u00e9" * 10),
    ("\u00e9" * 300, 600, "\u00e9" * 255),
]

# WHAT AN ANNOUNCEMENT MAY LEAVE IN A CONSOLE'S PC TABLE (pms_pc_addr_ok, E6/E7): (ip, port, self, kept).
# None is a NULL pointer. Every address in the table is dialled - by the release ask, the library
# merge and every window's adoption - and /api/register-pc is a GET anything on the network can send.
PC_SELF = "10.0.0.123"
PC_ADDR_CASES = [
    # the PS4's 24 refused announcements (test_ps4_send_guards, pc_addr_ok), word for word
    ("127.0.0.1", 8710, PC_SELF, 0), ("127.9.9.9", 8710, PC_SELF, 0), (PC_SELF, 8710, PC_SELF, 0),
    ("10.0.0.50", 9090, PC_SELF, 0), ("10.0.0.50", 2121, PC_SELF, 0), ("10.0.0.50", 1337, PC_SELF, 0),
    ("10.0.0.50", 0, PC_SELF, 0), ("10.0.0.50", -1, PC_SELF, 0), ("10.0.0.50", 65536, PC_SELF, 0),
    ("", 8710, PC_SELF, 0), ("0.0.0.0", 8710, PC_SELF, 0), ("255.255.255.255", 8710, PC_SELF, 0),
    ("10.0.0", 8710, PC_SELF, 0), ("10.0.0.256", 8710, PC_SELF, 0), ("10.0.0.5.6", 8710, PC_SELF, 0),
    ("010.0.0.5", 8710, PC_SELF, 0), ("10.0.0.5 ", 8710, PC_SELF, 0), (" 10.0.0.5", 8710, PC_SELF, 0),
    ("10.0.0.5\"", 8710, PC_SELF, 0), ("pc.local", 8710, PC_SELF, 0), ("::1", 8710, PC_SELF, 0),
    ("1e1.0.0.5", 8710, PC_SELF, 0), ("10..0.5", 8710, PC_SELF, 0), ("1000.0.0.5", 8710, PC_SELF, 0),
    (None, 8710, PC_SELF, 0),
    # the PS5's own stack, on another machine's address as on its own: an ELF loader reads an HTTP
    # request as a payload, and OmniPad's injector must never be touched
    ("10.0.0.50", 9020, PC_SELF, 0), ("10.0.0.50", 9021, PC_SELF, 0), ("10.0.0.50", 3232, PC_SELF, 0),
    ("10.0.0.50", 8084, PC_SELF, 0), ("10.0.0.50", 9028, PC_SELF, 0), ("10.0.0.50", 9045, PC_SELF, 0),
    ("10.0.0.50", 9081, PC_SELF, 0), ("10.0.0.50", 10101, PC_SELF, 0), ("10.0.0.50", 12800, PC_SELF, 0),
    # the ports the catalogue names for a console's own payloads: OmniPad's API, ps4mount's, nanodns, and
    # (4.0.0 E7.13) Kraken Mount's page
    ("10.0.0.50", 8095, PC_SELF, 0), ("10.0.0.50", 8770, PC_SELF, 0), ("10.0.0.50", 53, PC_SELF, 0),
    ("10.0.0.50", 8097, PC_SELF, 0), (PC_SELF, 8097, PC_SELF, 0),
    # ...and the debuggers': a request sent to the first is a command to a program that writes kernel memory
    ("10.0.0.50", 744, PC_SELF, 0), ("10.0.0.50", 755, PC_SELF, 0), ("10.0.0.50", 1010, PC_SELF, 0),
    # this console on any port of its own: 8710 above, and the rest
    (PC_SELF, 8799, PC_SELF, 0), (PC_SELF, 9021, PC_SELF, 0), (PC_SELF, 65535, PC_SELF, 0),
    # more shapes that are not four dotted numbers of another machine
    ("0.1.2.3", 8710, PC_SELF, 0), ("127.0.0.1", 8799, PC_SELF, 0), ("10.0.0.5\n", 8710, PC_SELF, 0),
    ("10.0.0.05", 8710, PC_SELF, 0), ("10.0.0.-1", 8710, PC_SELF, 0), ("10.0.0.5", 99999, PC_SELF, 0),
    ("4294967306.0.0.1", 8710, PC_SELF, 0), ("10.0.0.1/24", 8710, PC_SELF, 0),
    # kept: another machine, on a port of its own - private, public or link-local alike, as the PS4
    ("10.0.0.50", 8710, PC_SELF, 1), ("192.168.1.200", 65535, PC_SELF, 1), ("10.0.0.5", 8799, PC_SELF, 1),
    ("1.2.3.4", 1, PC_SELF, 1), ("172.16.0.9", 8710, PC_SELF, 1), ("169.254.1.1", 8710, PC_SELF, 1),
    ("255.255.255.254", 8710, PC_SELF, 1), ("10.0.0.0", 8710, PC_SELF, 1),
    ("10.0.0.5", 9019, PC_SELF, 1), ("10.0.0.5", 9022, PC_SELF, 1), ("10.0.0.5", 8085, PC_SELF, 1),
    ("10.0.0.5", 8094, PC_SELF, 1), ("10.0.0.5", 8771, PC_SELF, 1), ("10.0.0.5", 54, PC_SELF, 1),
    ("10.0.0.5", 8096, PC_SELF, 1), ("10.0.0.5", 8098, PC_SELF, 1),
    ("10.0.0.1", 8710, PC_SELF, 1), ("10.0.0.12", 8710, PC_SELF, 1), ("10.0.0.99", 8710, PC_SELF, 1),
    # with this console's own address not known yet, nothing can be refused for being it
    (PC_SELF, 8710, None, 1), (PC_SELF, 8710, "", 1),
]
# (4.0.4: and OmniPad CE's 8105, the port the catalogue names since - the proof that its payload runs, so it is never
# kept as a PC's)
PC_OWN_PORTS = (9020, 9021, 9090, 2121, 1337, 8084, 9045, 8095, 8105, 10101, 8097, 8770, 744, 755, 1010, 53, 3232, 9081,
                9028, 12800)
# THE OWN-STACK PORTS NO CATALOGUE ENTRY'S `port` NAMES (4.0.4), each refused for what listens there: the second
# ELF loader, GoldHEN's loader and its other listener, OmniPad's frame injector, the debuggers' command and event ports, the
# kernel log listeners, a HEN's control port and the old install daemon's. Every other port of PC_OWN_PORTS is one the
# catalogue names - so a port whose entry left the catalogue (Garlic SaveMgr's 8082, held out of 4.0.4) leaves the list too.
STACK_PORTS = (9021, 9090, 1337, 9045, 744, 755, 3232, 9081, 9028, 12800)
CATALOGUE = os.path.join(ROOT, "assets", "payloads", "curated.json")


# THE STEMS 4.0.0 ADDS TO THE TWO LITERAL LISTS (CONTRACT E7.13), written from the contract. Every row's
# catalogue facts are the WORST ones - on_update "restart", no jailbreak layer, no game_guard flag - so
# nothing but the list itself can answer: a table that lost its flags still never restarts them.
# tools/test_payloads.py holds the three homes of the lists equal; restart_cases.json's E7.13 rows hold
# the decisions with each entry's own catalogue facts.
E713_NEVER = (("noupdate", "PS5", "NoUpdate"), ("pswloader", "PS5", "PSWloader"),
              ("browserps5", "PS5", "BrowserPS5"), ("bazzite-bootc-loader", "PS5", "Bazzite-BootC-Loader"),
              ("ps4debug-ng", "PS4", "PS4Debug-NG"), ("ps5debug-ng", "PS5", "ps5debug-NG"),
              ("patch-bundle-loader-prospero", "PS5", "Patch-Bundle-Loader-Prospero"))
E713_GUARD = (("kraken-mount", "PS5", "Kraken-Mount"),)


def e713_cases():
    """E7.13's stems through both restart decisions, in boot_keep_cases.json's own `restart` shape."""
    def row(name, stem, plat, upd, exp, pend, nxt, proc="", game=False, autoload=False):
        return {"name": "E7.13 " + name,
                "in": {"stem": stem, "proc": proc, "plat": plat, "running": True, "ours": False,
                       "on_update": "restart", "jailbreak": False, "helper": False, "game_guard": False,
                       "game_running": game, "transfer_running": False, "autoload": autoload},
                "update": upd, "explicit": exp, "pending": pend, "next": nxt}
    never = (["stage", "never"], ["refuse", "never"])
    held = (["stage", "game-running"], ["refuse", "game-running"], "game-running", "after-game")
    goes = (["restart", ""], ["restart", ""], "restart", "restart")
    out = []
    for stem, plat, shown in E713_NEVER:
        out.append(row("NEVER_AUTO: %s is never restarted by any lane" % stem, stem, plat, *never,
                       pend="restart-console", nxt="restart-console"))
        out.append(row("NEVER_AUTO: ...nor %r, as its file is named, in autoload" % shown, shown, plat, *never,
                       pend="next-boot", nxt="next-boot", autoload=True))
        out.append(row("NEVER_AUTO: ...nor %s under that name in the process list" % stem, "some-payload", plat,
                       *never, pend="restart-console", nxt="restart-console", proc=stem))
    for stem, plat, shown in E713_GUARD:
        out.append(row("GAME_GUARD: %s waits while a game runs" % stem, stem, plat, *held, game=True))
        out.append(row("GAME_GUARD: ...and so does %r" % shown, shown, plat, *held, game=True))
        out.append(row("GAME_GUARD: ...and a process called %s" % stem, "some-payload", plat, *held, proc=stem,
                       game=True))
        out.append(row("GAME_GUARD: ...and %s restarts when no game runs" % stem, stem, plat, *goes))
    # THE CONTROL: the same facts on names that only BEGIN with one of them. The lists hold whole stems.
    for stem in ("noupdate-x", "kraken-mount-x"):
        out.append(row("control: %s is in neither list" % stem, stem, "PS5", *goes, game=True))
    return out


def catalogue_port_cases():
    """EVERY PORT THE CATALOGUE NAMES FOR A CONSOLE'S PAYLOAD, but our own 8710 (which is also a
    companion's), as an announcement that must not be kept: the shared list and the catalogue cannot
    drift apart. ([cases], why-not-read or "")."""
    try:
        doc = json.loads(io.open(CATALOGUE, encoding="utf-8").read())
    except (OSError, ValueError) as e:
        return [], "the catalogue could not be read: %s" % e
    ports = set()

    def walk(x):
        if isinstance(x, dict):
            p = x.get("port")
            if isinstance(p, int) and not isinstance(p, bool) and p > 0 and p != 8710:
                ports.add(p)
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(doc)
    if len(ports) < 5:
        return [], "the catalogue names only %d console port(s) - the reader lost its place" % len(ports)
    return [("10.0.0.50", p, PC_SELF, 0) for p in sorted(ports)], ""


def header_own_ports():
    """THE PORTS pms_pc_port_refused HOLDS (4.0.4): the numbers of its OWN[] list in this run's shared/pms_keep.h,
    comments left out - a set, or None when the list is not where this test expects it."""
    try:
        text = io.open(os.path.join(SHARED, "pms_keep.h"), encoding="utf-8").read()
    except OSError:
        return None
    body = text.split("static inline int pms_pc_port_refused(int port) {", 1)
    lst = body[1].split("OWN[] = {", 1) if len(body) == 2 else []
    if len(lst) != 2 or "};" not in lst[1]:
        return None
    nums = re.findall(r"\b\d+\b", re.sub(r"/\*.*?\*/", " ", lst[1].split("};", 1)[0], flags=re.S))
    return set(int(x) for x in nums) or None


def pc_addr_line(c):
    ip, port, self_ip, _ = c
    return "N %s %d %s" % ("~" if ip is None else hx(ip), port, "~" if self_ip is None else hx(self_ip))


# ---- case helpers ------------------------------------------------------------------------------

def sha_of(label):
    """A label's 64-hex digest; '!U' at the end asks for upper case; 64 hex is used as it is."""
    if label is None or label == "":
        return ""
    if re.fullmatch(r"[0-9a-fA-F]{64}", label):
        return label
    up = label.endswith("!U")
    base = label[:-2] if up else label
    h = hashlib.sha256(("pms-keep:" + base).encode("utf-8")).hexdigest()
    return h.upper() if up else h


def expand(text):
    text = re.sub(r"\{sha:([^}]*)\}", lambda m: sha_of(m.group(1)), text)
    return re.sub(r"\{rep:(.):(\d+)\}", lambda m: m.group(1) * int(m.group(2)), text)


def note_text(note):
    if note is None:
        return None
    if "text" in note:
        return expand(note["text"])
    if "legacy" in note:
        return note["legacy"]
    t = note.get("tag", "") + "\n" + sha_of(note.get("sha", ""))
    if note.get("by"):
        t += "\nby=" + note["by"]
    return t


def hx(s):
    return "-" if s in ("", None) else s.encode("utf-8").hex()


def flag(v):
    """A yes/no input; absent or null is no."""
    return "1" if v else "0"


def tri(v):
    """`running`: true, false, or null for "nobody knows" (-1, which the C reads as not running)."""
    if v is None:
        return "-1"
    return "1" if v else "0"


def keep_line(f):
    """f: {file, bundle, bver, note_text, known_v, slot, slot_v, slot_writable, may_stage, own_build,
    file_from, bundle_from, slot_from, table_v} - the three *_from (4.0.0, D2) are "" for a stem that is not a
    family, which is every case of boot_keep_cases.json; table_v (4.0.4) is what the build's own tables call the
    file's bytes (table_v_of)."""
    nt = f["note_text"]
    return " ".join(["K", hx(f["file"]), hx(f["bundle"]), hx(f["bver"]),
                     "0" if nt is None else "1", hx(nt or ""), hx(f["known_v"]), hx(f["slot"]),
                     hx(f["slot_v"]), flag(f["slot_writable"]), flag(f["may_stage"]),
                     flag(f["own_build"]), hx(f.get("file_from", "")), hx(f.get("bundle_from", "")),
                     hx(f.get("slot_from", "")), hx(f.get("table_v", ""))])


def table_v_of(i, file_sha):
    """WHAT THE BUILD'S OWN TABLES CALL THE FILE'S BYTES (4.0.4), as pb_keep_row and pb_keep_one fill pms_keep_in.table_v:
    PAYLOAD_KNOWN's name for them (a case's `table`, label -> version), else bver when they are the bundle's own -
    never the journal (`known`) and never a note. "" when there is no file."""
    if not file_sha:
        return ""
    v = (i.get("table") or {}).get(file_sha.lower(), "")
    if not v and file_sha.lower() == (i.get("bundle") or "").lower():
        v = i.get("bver", "")
    return v


def keep_inputs(c):
    i = c["in"]
    known = {sha_of(k).lower(): v for k, v in (i.get("known") or {}).items()}
    table = {sha_of(k).lower(): v for k, v in (i.get("table") or {}).items()}
    file_sha = sha_of(i.get("file", ""))
    out = {
        "file": file_sha, "bundle": sha_of(i.get("bundle", "")), "bver": i.get("bver", ""),
        "note_text": note_text(i.get("note")), "known_v": known.get(file_sha.lower(), ""),
        "known": known, "slot": sha_of(i.get("slot", "")), "slot_v": i.get("slot_v", ""),
        "slot_writable": i.get("slot_writable", 1), "may_stage": i.get("may_stage", 1),
        "own_build": i.get("own_build", 0),
        "file_from": i.get("file_from", ""), "bundle_from": i.get("bundle_from", ""),
        "slot_from": i.get("slot_from", ""), "table": table,
    }
    out["table_v"] = table_v_of(out, file_sha)
    return out


# ---- ONE PROJECT PER COPY (4.0.0, CONTRACT D2) -------------------------------------------------
# kstuff-lite and Kstuff-NG are both the stem `kstuff`: a FAMILY stem. The caller names each copy's
# project (*_from); the rule never ranks across projects, keeps another project's file and an
# unproven one, adopts only the winner's project and stages only into a slot of the same project.
# boot_keep_cases.json is not this test's file to extend, so the family cases live here, in its
# shape, and run through the same checks and the same second boot.
LITE = "EchoStretch/kstuff-lite"
NG = "EchoStretch/kstuff-ng"
FAMILY_KEEP_CASES = [
    {"name": "D2: Kstuff-NG delivered into PB_DIR beside the lite bundle - kept, never ranked against it (S11)",
     "in": {"file": "ng100", "note": {"tag": "v1.00", "sha": "ng100", "by": "console"},
            "bundle": "lite111", "bver": "v1.11", "file_from": NG, "bundle_from": LITE},
     "want": {"action": "KEEP_FILE", "why": "other-project", "write_bytes": 0, "note": None,
              "stage_slot": 0, "pby": "console", "pfrom": NG}},
    {"name": "D2: ...and the slot holds the same NG bytes - kept, nothing adopted",
     "in": {"file": "ng100", "note": {"tag": "v1.00", "sha": "ng100", "by": "console"},
            "bundle": "lite111", "bver": "v1.11", "slot": "ng100", "slot_v": "v1.00",
            "file_from": NG, "bundle_from": LITE, "slot_from": NG},
     "want": {"action": "KEEP_FILE", "why": "other-project", "write_bytes": 0, "note": None,
              "stage_slot": 0, "paired": 1}},
    {"name": "D2: NG in PB_DIR and a newer NG slot - adopted: the winner's own project",
     "in": {"file": "ng100", "note": {"tag": "v1.00", "sha": "ng100", "by": "console"},
            "bundle": "lite111", "bver": "v1.11", "slot": "ng101", "slot_v": "v1.01",
            "file_from": NG, "bundle_from": LITE, "slot_from": NG},
     "want": {"action": "ADOPT_SLOT", "why": "slot-newer", "write_bytes": 1,
              "note": ["v1.01", "ng101", "slot"], "stage_slot": 0, "pfrom": NG}},
    {"name": "D2: NG in PB_DIR and a newer LITE slot - never adopted across projects",
     "in": {"file": "ng100", "note": {"tag": "v1.00", "sha": "ng100", "by": "console"},
            "bundle": "lite111", "bver": "v1.11", "slot": "lite112", "slot_v": "v1.12",
            "file_from": NG, "bundle_from": LITE, "slot_from": LITE},
     "want": {"action": "KEEP_FILE", "why": "other-project", "write_bytes": 0, "note": None,
              "stage_slot": 0}},
    {"name": "D2: a kstuff build nobody can name and nobody delivered - kept as unproven, never the bundle",
     "in": {"file": "ksunk", "bundle": "lite111", "bver": "v1.11", "bundle_from": LITE},
     "want": {"action": "KEEP_FILE", "why": "unproven", "write_bytes": 0, "note": ["", "ksunk", "boot"],
              "stage_slot": 0, "pfrom": ""}},
    {"name": "D2: an unproven file and a newer slot of the bundle's project - kept, nothing adopted",
     "in": {"file": "ksunk", "note": {"tag": "v1.05", "sha": "ksunk", "by": "pc"},
            "bundle": "lite111", "bver": "v1.11", "slot": "lite112", "slot_v": "v1.12",
            "bundle_from": LITE, "slot_from": LITE},
     "want": {"action": "KEEP_FILE", "why": "unproven", "write_bytes": 0, "note": None, "stage_slot": 0}},
    {"name": "D2: no file and a newer NG slot - the lite bundle is written, the slot never adopted",
     "in": {"bundle": "lite111", "bver": "v1.11", "slot": "ng120", "slot_v": "v1.20",
            "bundle_from": LITE, "slot_from": NG},
     "want": {"action": "WRITE_BUNDLE", "why": "no-file", "write_bytes": 1,
              "note": ["v1.11", "lite111", "bundle"], "stage_slot": 0, "pfrom": LITE}},
    {"name": "D2: no file and a newer lite slot - adopted, as for any payload (one project)",
     "in": {"bundle": "lite111", "bver": "v1.11", "slot": "lite112", "slot_v": "v1.12",
            "bundle_from": LITE, "slot_from": LITE},
     "want": {"action": "ADOPT_SLOT", "why": "no-file-slot-newer", "write_bytes": 1,
              "note": ["v1.12", "lite112", "slot"], "stage_slot": 0}},
    {"name": "D2: an older lite file of the bundle's own project - ranked as for any payload",
     "in": {"file": "lite110", "note": {"tag": "v1.10", "sha": "lite110", "by": "pc"},
            "bundle": "lite111", "bver": "v1.11", "file_from": LITE, "bundle_from": LITE},
     "want": {"action": "WRITE_BUNDLE", "why": "bundle-newer", "write_bytes": 1,
              "note": ["v1.11", "lite111", "bundle"], "stage_slot": 0}},
    {"name": "D2: step 3 never puts delivered lite bytes into an older NG slot",
     "in": {"file": "lite112", "note": {"tag": "v1.12", "sha": "lite112", "by": "pc"},
            "bundle": "lite111", "bver": "v1.11", "slot": "ng100", "slot_v": "v1.00",
            "file_from": LITE, "bundle_from": LITE, "slot_from": NG},
     "want": {"action": "KEEP_FILE", "why": "file-newer", "write_bytes": 0, "note": None,
              "stage_slot": 0}},
    {"name": "D2: step 3 stages delivered lite bytes into an older lite slot",
     "in": {"file": "lite112", "note": {"tag": "v1.12", "sha": "lite112", "by": "pc"},
            "bundle": "lite111", "bver": "v1.11", "slot": "lite110", "slot_v": "v1.10",
            "file_from": LITE, "bundle_from": LITE, "slot_from": LITE},
     "want": {"action": "KEEP_FILE", "why": "file-newer", "write_bytes": 0, "note": None,
              "stage_slot": 1}},
    {"name": "D2: a slot nobody can name is never staged into, older or not",
     "in": {"file": "lite112", "note": {"tag": "v1.12", "sha": "lite112", "by": "pc"},
            "bundle": "lite111", "bver": "v1.11", "slot": "ksunk2", "slot_v": "v1.00",
            "file_from": LITE, "bundle_from": LITE},
     "want": {"action": "KEEP_FILE", "why": "file-newer", "write_bytes": 0, "note": None,
              "stage_slot": 0}},
    {"name": "D2: ...and never adopted, newer or not",
     "in": {"file": "lite112", "note": {"tag": "v1.12", "sha": "lite112", "by": "pc"},
            "bundle": "lite111", "bver": "v1.11", "slot": "ksunk2", "slot_v": "v1.20",
            "file_from": LITE, "bundle_from": LITE},
     "want": {"action": "KEEP_FILE", "why": "file-newer", "write_bytes": 0, "note": None,
              "stage_slot": 0}},
    {"name": "D2: NG delivered newer than an NG slot - staged within NG, the lite bundle left out of it",
     "in": {"file": "ng101", "note": {"tag": "v1.01", "sha": "ng101", "by": "console"},
            "bundle": "lite111", "bver": "v1.11", "slot": "ng100", "slot_v": "v1.00",
            "file_from": NG, "bundle_from": LITE, "slot_from": NG},
     "want": {"action": "KEEP_FILE", "why": "other-project", "write_bytes": 0, "note": None,
              "stage_slot": 1}},
    {"name": "D2: a project named in another case of letters is the same project",
     "in": {"file": "lite110", "note": {"tag": "v1.10", "sha": "lite110", "by": "pc"},
            "bundle": "lite111", "bver": "v1.11", "file_from": LITE.upper(), "bundle_from": LITE},
     "want": {"action": "WRITE_BUNDLE", "why": "bundle-newer", "write_bytes": 1,
              "note": ["v1.11", "lite111", "bundle"], "stage_slot": 0}},
]
# The answer's fields a one-project family must leave exactly as 3.99.5 gave them.
SAME_FIELDS = ("action", "why", "fv", "delivered", "paired", "write_bytes", "write_note", "note_tag",
               "note_sha", "note_by", "pv", "ps", "pby", "stage_slot")


def restart_line(i):
    return " ".join(["R", hx(i["stem"]), hx(i.get("proc") or ""), hx(i.get("plat", "")),
                     tri(i.get("running")), flag(i.get("ours")), hx(i.get("on_update") or ""),
                     flag(i.get("jailbreak")), flag(i.get("helper")), flag(i.get("game_guard")),
                     flag(i.get("game_running")), flag(i.get("transfer_running")),
                     flag(i.get("autoload"))])


def console_line(c):
    f, row = c["facts"], c.get("row")
    cl = f.get("claimed") or {}
    return " ".join(["C", hx(f["stem"]), hx(f.get("proc") or ""), hx(f["plat"]),
                     tri(f.get("running")), flag(f.get("ours")),
                     flag(f.get("game_running")), str(int(f.get("busy", 0))),
                     str(int(f.get("pc_busy", 0))), "0" if row is None else "1",
                     flag((row or {}).get("jailbreak")), flag((row or {}).get("helper")),
                     flag((row or {}).get("game_guard")), hx((row or {}).get("on_update") or ""),
                     hx((row or {}).get("stem") or ""),
                     flag(c.get("explicit")), flag(cl.get("jailbreak")), flag(cl.get("helper")),
                     flag(cl.get("game_guard")), hx(cl.get("on_update") or "")])


def format_sha_arg(v):
    """A format case's sha: a label, or "not-hex", which is handed over as it is."""
    return v if v in (None, "", "not-hex") else sha_of(v)


def journal_line(c):
    a = c["args"]
    return " ".join(["J", hx(format_sha_arg(a.get("sha", ""))), hx(a.get("stem", "")),
                     hx(a.get("by", "")), str(int(a.get("at", 0))), hx(a.get("tag", "")),
                     str(int(c.get("osz", 400)))])


def ran_line(c):
    tail = [str(int(c.get("cur_boot", 0))), str(int(c.get("cur_up", 0)))]
    if "rec" in c:
        r = c["rec"]
        return " ".join(["A", hx(format_sha_arg(r.get("sha", ""))), hx(r.get("path", "")),
                         str(int(r.get("boot", 0))), str(int(r.get("up", 0))), str(int(r.get("at", 0))),
                         hx(r.get("by", "")), str(int(r.get("pid", 0))), str(int(c.get("osz", 800)))] + tail)
    return " ".join(["a", hx(expand(c["text"]))] + tail)


def format_line(a, osz):
    return " ".join(["F", hx(expand(a.get("tag", ""))), hx(format_sha_arg(a.get("sha", ""))),
                     hx(a.get("by", "")), str(int(a.get("at", 0))), hx(a.get("host", "")),
                     hx(format_sha_arg(a.get("eboot", ""))), str(int(osz))])


# ---- the program -------------------------------------------------------------------------------

PRELUDE = r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <sys/types.h>
#include <sys/stat.h>
#ifdef _WIN32
#include <io.h>
#define strncasecmp _strnicmp
#define strcasecmp _stricmp
#undef O_RDONLY
#define O_RDONLY (_O_RDONLY | _O_BINARY)
#else
#include <unistd.h>
#include <strings.h>
#endif
#include "pms_keep.h"

/* What dl_note_path asks the console for: the comparable stem of a file name. The note file the
   driver writes is named the same way, so the old reader finds it. */
static void pms_file_stem(const char *name, char *out, size_t outsz) {
    size_t n = 0;
    while (name[n] && name[n] != '.' && n + 1 < outsz) { out[n] = name[n]; n++; }
    out[n] = 0;
}
'''

DRIVER = r'''
/* A hand-made table in the generated row type, with the clashes the real ones do not have yet: a
   row whose stem is another row's process name, and a NEVER stem behind a process name. */
static const struct { const char *stem; const char *proc; unsigned char jailbreak, helper, game_guard; char on_update; } POL_TEST[] = {
    { "helper", "", 0, 0, 0, 'r' },
    { "xpsemu-helper", "helper", 0, 1, 0, 's' },
    { "pldmgr", "payload_manager", 0, 0, 0, 's' },
    { "smp-loader", "shadowmountplus-run", 0, 0, 1, 'r' },
};
#define POL_TEST_COUNT ((int)(sizeof(POL_TEST) / sizeof(POL_TEST[0])))
static int hv(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    return -1;
}
/* A hex token back to its bytes; "-" is the empty string. */
static char *unhex(const char *t) {
    size_t n = strlen(t);
    char *o = (char *)malloc(n / 2 + 2);
    size_t k = 0;
    if (!o) exit(3);
    if (strcmp(t, "-") != 0)
        for (size_t i = 0; i + 1 < n; i += 2) o[k++] = (char)(hv(t[i]) * 16 + hv(t[i + 1]));
    o[k] = 0;
    return o;
}
static void js(const char *s) {
    putchar('"');
    for (const unsigned char *p = (const unsigned char *)(s ? s : ""); *p; p++) {
        if (*p == '"' || *p == '\\') { putchar('\\'); putchar(*p); }
        else if (*p < 0x20) printf("\\u%04x", *p);
        else putchar(*p);
    }
    putchar('"');
}
static void keep_json(const pms_keep_out *o) {
    printf("{\"action\":%d,\"why\":", o->action); js(o->why);
    printf(",\"fv\":"); js(o->fv);
    printf(",\"delivered\":%d,\"paired\":%d,\"write_bytes\":%d,\"write_note\":%d,\"note_tag\":",
           o->delivered, o->paired, o->write_bytes, o->write_note);
    js(o->note_tag); printf(",\"note_sha\":"); js(o->note_sha);
    printf(",\"note_by\":"); js(o->note_by); printf(",\"pv\":"); js(o->pv);
    printf(",\"ps\":"); js(o->ps); printf(",\"pby\":"); js(o->pby);
    printf(",\"stage_slot\":%d,\"pfrom\":", o->stage_slot); js(o->pfrom); printf("}");
}
static void note_json(const pms_note *n) {
    printf("{\"tag\":"); js(n->tag); printf(",\"sha\":"); js(n->sha); printf(",\"by\":"); js(n->by);
    printf(",\"at\":%lld,\"host\":", n->at); js(n->host); printf(",\"eboot\":"); js(n->eboot);
    printf(",\"lines\":%d,\"v2\":%d}", n->lines, pms_note_is_v2(n));
}
#define TOK() (tok = strtok(NULL, " \r\n"), tok ? tok : "-")
int main(int argc, char **argv) {
    static char line[1 << 16];
    if (argc < 3) return 2;
    FILE *in = fopen(argv[1], "rb");
    if (!in) return 2;
    while (fgets(line, sizeof(line), in)) {
        char *tok = strtok(line, " \r\n");
        if (!tok) continue;
        if (!strcmp(tok, "K")) {
            char *file = unhex(TOK()), *bundle = unhex(TOK()), *bver = unhex(TOK());
            int has_note = atoi(TOK());
            char *nt = unhex(TOK()), *known = unhex(TOK()), *slot = unhex(TOK()), *slot_v = unhex(TOK());
            int w = atoi(TOK()), ms = atoi(TOK()), own = atoi(TOK());
            /* D2: whose bytes each copy is - "" ("-") for a stem that is not a family */
            char *ffrom = unhex(TOK()), *bfrom = unhex(TOK()), *sfrom = unhex(TOK());
            /* (4.0.4) what the build's own tables call the file's bytes - "" when they do not name them */
            char *tabv = unhex(TOK());
            pms_note note;
            pms_note_parse(nt, &note);
            pms_keep_in ki;
            memset(&ki, 0, sizeof(ki));              /* (only_copy 0: the rule of every row but a packed one) */
            ki.file_sha = file; ki.bundle_sha = bundle; ki.bver = bver;
            ki.note = has_note ? &note : NULL; ki.known_v = known;
            ki.slot_sha = slot; ki.slot_v = slot_v;
            ki.slot_writable = w; ki.may_stage = ms; ki.own_build = own;
            ki.file_from = ffrom; ki.bundle_from = bfrom; ki.slot_from = sfrom;
            ki.table_v = tabv;
            pms_keep_out a, b;
            int ra = pms_keep_decide(&ki, &a, ver_cmp);
            int rb = pms_keep_decide(&ki, &b, ver_cmp_gl);
            printf("{\"c5\":"); keep_json(&a); printf(",\"gl\":"); keep_json(&b);
            printf(",\"ret\":[%d,%d]}\n", ra, rb);
        } else if (!strcmp(tok, "R")) {
            pms_restart_in ri;
            memset(&ri, 0, sizeof(ri));
            ri.stem = unhex(TOK()); ri.proc = unhex(TOK()); ri.plat = unhex(TOK());
            ri.running = atoi(TOK());
            ri.ours = atoi(TOK()); ri.on_update = unhex(TOK()); ri.jailbreak = atoi(TOK());
            ri.helper = atoi(TOK()); ri.game_guard = atoi(TOK()); ri.game_running = atoi(TOK());
            ri.transfer_running = atoi(TOK());
            int autoload = atoi(TOK());
            pms_restart_out u, x;
            pms_restart_decide(&ri, &u);
            pms_explicit_restart_decide(&ri, &x);
            const char *pw = pms_pending_why(&x, autoload > 0);
            printf("{\"update\":["); js(u.action); putchar(','); js(u.why);
            printf("],\"explicit\":["); js(x.action); putchar(','); js(x.why);
            printf("],\"pending\":"); js(pw); printf(",\"next\":"); js(pms_next_for_why(pw));
            printf("}\n");
        } else if (!strcmp(tok, "C")) {
            pms_restart_in f;
            memset(&f, 0, sizeof(f));
            f.stem = unhex(TOK()); f.proc = unhex(TOK()); f.plat = unhex(TOK());
            f.running = atoi(TOK());
            f.ours = atoi(TOK()); f.game_running = atoi(TOK());
            int busy = atoi(TOK()), pc_busy = atoi(TOK()), has_row = atoi(TOK());
            pms_policy row;
            memset(&row, 0, sizeof(row));
            row.jailbreak = atoi(TOK()) > 0; row.helper = atoi(TOK()) > 0;
            row.game_guard = atoi(TOK()) > 0;
            const char *ou = unhex(TOK());
            row.on_update = ou[0];
            const char *rs = unhex(TOK());
            row.stem = rs[0] ? rs : NULL;
            int ex = atoi(TOK()) > 0;
            /* what a request might claim about the stem: the guard must ignore all of it */
            f.jailbreak = atoi(TOK()) > 0; f.helper = atoi(TOK()) > 0; f.game_guard = atoi(TOK()) > 0;
            f.on_update = unhex(TOK());
            f.transfer_running = pms_transfer_running(busy, pc_busy);
            pms_restart_out o;
            pms_console_restart_decide(&f, has_row ? &row : NULL, ex, &o);
            printf("{\"action\":"); js(o.action); printf(",\"why\":"); js(o.why); printf("}\n");
        } else if (!strcmp(tok, "Q")) {
            /* the console's guard over the GENERATED PAYLOAD_POLICY table, looked up the way the
               consoles look it up (PMS_POLICY_FIND, then PMS_POLICY_ROW) */
            int tab = atoi(TOK()), ps4 = tab == 4;
            pms_restart_in f;
            memset(&f, 0, sizeof(f));
            f.stem = unhex(TOK()); f.proc = unhex(TOK());
            f.plat = ps4 ? "PS4" : "PS5";
            f.running = atoi(TOK()); f.ours = atoi(TOK()); f.game_running = atoi(TOK());
            int busy = atoi(TOK()), pc_busy = atoi(TOK()), ex = atoi(TOK()) > 0;
            f.transfer_running = pms_transfer_running(busy, pc_busy);
            int k = tab == 4 ? PMS_POLICY_FIND(POL_PS4, POL_PS4_COUNT, f.stem, f.proc)
                  : tab == 5 ? PMS_POLICY_FIND(POL_PS5, POL_PS5_COUNT, f.stem, f.proc)
                             : PMS_POLICY_FIND(POL_TEST, POL_TEST_COUNT, f.stem, f.proc);
            pms_policy row;
            memset(&row, 0, sizeof(row));
            if (k >= 0) {
                if (tab == 4)      PMS_POLICY_ROW(POL_PS4, k, &row);
                else if (tab == 5) PMS_POLICY_ROW(POL_PS5, k, &row);
                else               PMS_POLICY_ROW(POL_TEST, k, &row);
            }
            pms_restart_out o;
            pms_console_restart_decide(&f, k >= 0 ? &row : NULL, ex, &o);
            printf("{\"idx\":%d,\"row\":", k);
            js(k < 0 ? "" : tab == 4 ? POL_PS4[k].stem : tab == 5 ? POL_PS5[k].stem : POL_TEST[k].stem);
            printf(",\"action\":"); js(o.action); printf(",\"why\":"); js(o.why); printf("}\n");
        } else if (!strcmp(tok, "P")) {
            pms_note n;
            pms_note_parse(unhex(TOK()), &n);
            note_json(&n); putchar('\n');
        } else if (!strcmp(tok, "F")) {
            char *tag = unhex(TOK()), *sha = unhex(TOK()), *by = unhex(TOK());
            long long at = atoll(TOK());
            char *host = unhex(TOK()), *eboot = unhex(TOK());
            size_t osz = (size_t)atoi(TOK());
            char *out = (char *)malloc(osz ? osz : 1);
            if (!out) return 3;
            int rc = pms_note_format(out, osz, tag, sha, by, at, host, eboot);
            pms_note n;
            pms_note_parse(out, &n);
            printf("{\"rc\":%d,\"text\":", rc); js(out); printf(",\"parsed\":"); note_json(&n);
            printf("}\n");
            free(out);
        } else if (!strcmp(tok, "J") || !strcmp(tok, "j")) {
            /* J: format a journal line and read it back; j: read one as it is */
            int fmt = tok[0] == 'J';
            char *text = NULL, *own = NULL;
            int rc = 0;
            if (fmt) {
                char *sha = unhex(TOK()), *stem = unhex(TOK()), *by = unhex(TOK());
                long long at = atoll(TOK());
                char *tag = unhex(TOK());
                size_t osz = (size_t)atoi(TOK());
                own = (char *)malloc(osz ? osz : 1);
                if (!own) return 3;
                rc = pms_journal_format(own, osz, sha, stem, by, at, tag);
                text = own;
            } else {
                text = unhex(TOK());
            }
            pms_journal_line jl;
            int ok = pms_journal_parse(text, strlen(text), &jl);
            printf("{\"rc\":%d,\"text\":", rc); js(text);
            printf(",\"ok\":%d,\"sha\":", ok); js(jl.sha); printf(",\"stem\":"); js(jl.stem);
            printf(",\"by\":"); js(jl.by); printf(",\"at\":%lld,\"tag\":", jl.at); js(jl.tag);
            printf("}\n");
            free(own);
        } else if (!strcmp(tok, "A") || !strcmp(tok, "a")) {
            /* A: format a ran record and read it back; a: read one as it is */
            int fmt = tok[0] == 'A';
            char *text = NULL, *own = NULL;
            int rc = 0;
            if (fmt) {
                pms_ran r;
                memset(&r, 0, sizeof(r));
                snprintf(r.sha, sizeof(r.sha), "%s", unhex(TOK()));
                snprintf(r.path, sizeof(r.path), "%s", unhex(TOK()));
                r.boot = atoll(TOK()); r.up = atoll(TOK()); r.at = atoll(TOK());
                snprintf(r.by, sizeof(r.by), "%s", unhex(TOK()));
                r.pid = atoll(TOK());
                size_t osz = (size_t)atoi(TOK());
                own = (char *)malloc(osz ? osz : 1);
                if (!own) return 3;
                rc = pms_ran_format(own, osz, &r);
                text = own;
            } else {
                text = unhex(TOK());
            }
            long long cb = atoll(TOK()), cu = atoll(TOK());
            pms_ran pr;
            int ok = pms_ran_parse(text, &pr);
            printf("{\"rc\":%d,\"text\":", rc); js(text);
            printf(",\"ok\":%d,\"sha\":", ok); js(pr.sha); printf(",\"path\":"); js(pr.path);
            printf(",\"boot\":%lld,\"up\":%lld,\"at\":%lld,\"by\":", pr.boot, pr.up, pr.at); js(pr.by);
            printf(",\"pid\":%lld,\"now\":%d}\n", pr.pid, pms_ran_now(&pr, cb, cu));
            free(own);
        } else if (!strcmp(tok, "S")) {
            /* the sentence a restart step carries for a reason code */
            printf("{\"said\":"); js(pms_restart_said(unhex(TOK()))); printf("}\n");
        } else if (!strcmp(tok, "W")) {
            /* the transport's words, as a download's sentence carries them (D2) */
            char *raw = unhex(TOK());
            size_t osz = (size_t)atoi(TOK());
            char *out = (char *)malloc(osz ? osz : 1);
            if (!out) return 3;
            memset(out, 'Z', osz ? osz : 1);           /* an answer left unterminated shows */
            pms_plain_words(raw, out, osz);
            printf("{\"plain\":"); js(osz ? out : ""); printf("}\n");
            free(out);
        } else if (!strcmp(tok, "N")) {
            /* what an announcement may leave in a console's PC table (E6, E7); "~" is NULL */
            const char *ti = TOK();
            char *ip = strcmp(ti, "~") ? unhex(ti) : NULL;
            int port = atoi(TOK());
            const char *ts = TOK();
            char *self = strcmp(ts, "~") ? unhex(ts) : NULL;
            printf("{\"ok\":%d,\"own_port\":%d}\n", pms_pc_addr_ok(ip, port, self),
                   pms_pc_port_refused(port));
        } else if (!strcmp(tok, "O")) {
            char *text = unhex(TOK());
            char path[1200], a[160], b[160];
            snprintf(path, sizeof(path), "%s/.x.ver", argv[2]);
            FILE *f = fopen(path, "wb");
            if (!f) return 4;
            fwrite(text, 1, strlen(text), f);
            fclose(f);
            dl_taken_version(argv[2], "x.elf", a, sizeof(a));
            dl_taken_version_gl(argv[2], "x.elf", b, sizeof(b));
            printf("{\"c5\":"); js(a); printf(",\"gl\":"); js(b); printf("}\n");
        }
        fflush(stdout);
    }
    fclose(in);
    return 0;
}
'''

# Both headers on their own, every function used once - what the console builds will see. The
# first TU includes them and uses nothing, so a header that warns merely by being included fails.
TU_BARE = '#include <stdio.h>\n#include "pms_keep.h"\nint pms_keep_bare(void);\nint pms_keep_bare(void) { return 0; }\n'
TU_USE = r'''
#include <stdio.h>
#include <string.h>
#include "pms_keep.h"
/* the generated PAYLOAD_POLICY row type, as payload_versions.h declares it */
static const struct { const char *stem; const char *proc; unsigned char jailbreak, helper, game_guard; char on_update; } POL[] = {
    { "ftpsrv", "", 0, 0, 0, 'r' }, { "xpsemu-helper", "helper", 0, 1, 0, 's' },
};
#define POL_COUNT ((int)(sizeof(POL) / sizeof(POL[0])))
static int vc(const char *a, const char *b) { int c = strcmp(a, b); return c > 0 ? 1 : c < 0 ? -1 : 0; }
int pms_keep_use(void);
int pms_keep_use(void) {
    char buf[PMS_NOTE_MAX];
    pms_note n;
    int r = pms_note_format(buf, sizeof(buf), "v1", "", "pc", 1, "host", "");
    r += pms_note_parse(buf, &n) + pms_note_is_v2(&n) + pms_note_by_is(&n, "pc") + pms_hex64_ok(buf);
    pms_keep_in in;
    memset(&in, 0, sizeof(in));
    in.file_sha = ""; in.bundle_sha = ""; in.bver = ""; in.known_v = ""; in.slot_sha = ""; in.slot_v = "";
    in.note = &n;
    pms_keep_out o;
    r += pms_keep_decide(&in, &o, vc);
    in.file_from = "a/one"; in.bundle_from = "a/two"; in.slot_from = "";
    r += pms_keep_decide(&in, &o, vc) + (int)strlen(o.pfrom) + pms_same_project(1, "a/one", "A/ONE");
    pms_restart_in ri;
    memset(&ri, 0, sizeof(ri));
    ri.stem = "ftpsrv"; ri.plat = "PS5"; ri.running = 1;
    pms_restart_out ro;
    pms_restart_decide(&ri, &ro);
    pms_explicit_restart_decide(&ri, &ro);
    pms_policy pol;
    memset(&pol, 0, sizeof(pol));
    pol.on_update = 'r';
    int k = PMS_POLICY_FIND(POL, POL_COUNT, "helper", "");
    if (k >= 0) PMS_POLICY_ROW(POL, k, &pol);
    ri.proc = "ftpsrv-ps5";
    pms_console_restart_decide(&ri, k >= 0 ? &pol : NULL, 1, &ro);
    r += (int)strlen(pms_pending_why(&ro, 0)) + (int)strlen(pms_next_for_why(ro.why));
    r += (int)strlen(pms_restart_said(ro.why)) + (int)strlen(pms_restart_said(NULL));
    char pw[64];
    pms_plain_words("connect=0x80431234", pw, sizeof(pw));
    r += (int)strlen(pw);
    r += pms_transfer_running(0, 1) + pms_never_auto("kstuff") + pms_game_guard("nanodns");
    r += pms_pc_addr_ok("10.0.0.5", 8710, "10.0.0.123") + pms_pc_addr_ok(NULL, 1, NULL) + pms_pc_port_refused(9090);
    r += PMS_NEVER_AUTO_COUNT + PMS_GAME_GUARD_COUNT + pms_sha_eq(buf, buf);
    return r;
}
'''


def lift(path, suffix):
    lines = io.open(path, encoding="utf-8", errors="replace").read().split("\n")
    got = []
    for fn in ("ver_cmp", "dl_note_path", "dl_taken_version"):
        t = defn(lines, fn)
        if t is None:
            return None, "%s was not found in %s" % (fn, os.path.basename(path))
        got.append(t)
    text = "\n\n".join(got)
    if suffix:
        text = re.sub(r"\b(ver_cmp|dl_note_path|dl_taken_version)\b", r"\1" + suffix, text)
    return text, ""


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


class Runner:
    """Builds the driver once (host gcc, else WSL cc) and runs it over a case file."""

    def __init__(self, work):
        self.work, self.exe, self.how = work, None, ""

    def build(self, src):
        cfile = os.path.join(self.work, "t.c")
        io.open(cfile, "w", encoding="utf-8", newline="\n").write(src)
        gcc = shutil.which("gcc")
        if gcc:
            exe = os.path.join(self.work, "t.exe")
            # gnu99, not c99: MinGW hides open/read/close (the lifted 3.99.4 reader) under strict ANSI
            r = subprocess.run([gcc, "-std=gnu99", "-Wall", "-Werror", "-O1", "-I", SHARED, "-o", exe,
                                cfile], capture_output=True, text=True)
            if r.returncode != 0:
                return "gcc: " + (r.stderr or r.stdout)[:3000]
            self.exe, self.how = [exe], "host gcc"
            return ""
        if shutil.which("wsl"):
            exe = "/tmp/pms-keep-test-%d" % os.getpid()
            r = subprocess.run(["wsl", "-e", "bash", "-lc",
                                "cc -std=gnu99 -Wall -Werror -O1 -I '%s' -o %s '%s'"
                                % (wsl_path(SHARED), exe, wsl_path(cfile))],
                               capture_output=True, text=True, timeout=180)
            if r.returncode != 0:
                return "wsl cc: " + (r.stderr or r.stdout)[:3000]
            self.exe, self.how, self.wsl_exe = ["wsl", "-e", exe], "WSL cc", exe
            return ""
        return "skip"

    def run(self, lines):
        tag = "%d" % len(os.listdir(self.work))
        cases = os.path.join(self.work, "cases-%s.txt" % tag)
        io.open(cases, "w", encoding="ascii", newline="\n").write("\n".join(lines) + "\n")
        notes = os.path.join(self.work, "notes-%s" % tag)
        os.makedirs(notes)
        if self.exe[0] == "wsl":
            args = self.exe + [wsl_path(cases), wsl_path(notes)]
        else:
            args = self.exe + [cases, notes]
        r = subprocess.run(args, capture_output=True, timeout=120)
        out = r.stdout.decode("utf-8", "replace").splitlines()
        if r.returncode != 0 or len(out) != len(lines):
            raise RuntimeError("the driver stopped (rc %d) after %d of %d lines: %s"
                               % (r.returncode, len(out), len(lines),
                                  r.stderr.decode("utf-8", "replace")[:500]))
        return [json.loads(x) for x in out]

    def close(self):
        if getattr(self, "wsl_exe", None):
            subprocess.run(["wsl", "-e", "rm", "-f", self.wsl_exe], capture_output=True)


# ---- restart_cases.json (the companion's and the page's table) --------------------------------

def rc_inputs(c):
    holders = [c[k] for k in ("in", "input", "inputs", "facts", "args") if isinstance(c.get(k), dict)]
    for d in holders + [c]:
        if "stem" not in d:
            continue
        gr = d.get("game_running")
        if gr is None and "game" in d:
            gr = bool(d.get("game"))
        tr = d.get("transfer_running")
        if tr is None and ("busy" in d or "pc_busy" in d):
            tr = bool(d.get("busy")) or bool(d.get("pc_busy"))
        # autoload is an input of pending_why only; the table keeps it beside `in`
        al = d.get("autoload", c.get("autoload"))
        return {"stem": d.get("stem") or "", "proc": d.get("proc") or "",
                "plat": d.get("plat", d.get("platform", "")) or "",
                "running": d.get("running"), "ours": d.get("ours"),
                "on_update": d.get("on_update") or "", "jailbreak": d.get("jailbreak"),
                "helper": d.get("helper"), "game_guard": d.get("game_guard"),
                "game_running": gr, "transfer_running": tr, "autoload": al}
    return None


def rc_pair(v):
    if isinstance(v, dict) and "action" in v:
        return v["action"], v.get("why")
    if isinstance(v, (list, tuple)) and 1 <= len(v) <= 2 and isinstance(v[0], str):
        return v[0], (v[1] if len(v) > 1 else None)
    if isinstance(v, str):
        return v, None
    return None


def rc_expect(c, which, hint):
    names = {"update": ("update", "restart_decision", "auto"),
             "explicit": ("explicit", "explicit_restart_decision", "press")}[which]
    holders = [c] + [c[k] for k in ("want", "expect", "expected", "out", "result")
                     if isinstance(c.get(k), dict)]
    for h in holders:
        for n in names:
            if n in h and rc_pair(h[n]):
                return rc_pair(h[n])
    fn = str(c.get("fn") or c.get("decision") or c.get("kind") or c.get("which") or hint or "")
    is_explicit = "explicit" in fn or "press" in fn
    if fn and (is_explicit == (which == "explicit")):
        for k in ("want", "expect", "expected"):
            if k in c and rc_pair(c[k]):
                return rc_pair(c[k])
    return None


def restart_table():
    """({"cases": [(name, inputs, want_update, want_explicit, want_pending)],
         "policy": [console case in boot_keep_cases.json's own shape]}, "") or (None, why).

    The companion's file: `cases` go through both C3 decisions and pms_pending_why; `policy_cases`
    (the console's own guard, run by this C half only) through pms_console_restart_decide. A list
    this test does not know is a failure, never a silent skip."""
    if not os.path.exists(RESTART_CASES):
        return None, "absent"
    try:
        doc = json.load(io.open(RESTART_CASES, encoding="utf-8"))
    except ValueError as e:
        return None, "restart_cases.json does not parse: %s" % e
    groups, policy, unknown = [], [], []
    if isinstance(doc, list):
        groups.append(("", doc))
    elif isinstance(doc, dict):
        for k, v in doc.items():
            if k.startswith("_"):
                continue
            if k == "policy_cases" and isinstance(v, list):
                policy = v
            elif k == "cases" and isinstance(v, list):
                groups.append(("", v))
            elif isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
                groups.append((k, v))
            else:
                unknown.append(k)
    if unknown:
        return None, "restart_cases.json has key(s) this test does not read: %s" % ", ".join(unknown)
    rows, bad = [], []
    for hint, items in groups:
        for n, c in enumerate(items):
            name = str(c.get("name") or c.get("id") or "%s#%d" % (hint or "case", n))
            i = rc_inputs(c)
            u, x = rc_expect(c, "update", hint), rc_expect(c, "explicit", hint)
            if i is None or (u is None and x is None):
                bad.append(name)
                continue
            p = c.get("pending_why", c.get("pending"))
            if not isinstance(p, str):
                p = None
            elif i.get("autoload") is None:
                bad.append(name + " (pending_why without autoload)")
                continue
            rows.append((name, i, u, x, p))
    pol = []
    for n, c in enumerate(policy):
        name = str(c.get("name") or "policy#%d" % n)
        f, want = c.get("facts"), rc_pair(c.get("out") or c.get("want"))
        if not isinstance(f, dict) or "stem" not in f or want is None or "row" not in c:
            bad.append(name)
            continue
        f = dict(f)
        if "busy" not in f and "pc_busy" not in f:
            f["busy"] = 1 if f.get("transfer_running") else 0
        pol.append({"name": name, "facts": f, "row": c["row"], "explicit": c.get("explicit"),
                    "want": [want[0], want[1] if want[1] is not None else ""]})
    if bad:
        return None, ("%d case(s) of restart_cases.json have no inputs this test can find (a 'stem' "
                      "in the case or in its in/input/facts) or no expected answer (update / "
                      "restart_decision and explicit / explicit_restart_decision, as {action, why} "
                      "or [action, why]; policy_cases: facts, row, out): %s"
                      % (len(bad), ", ".join(bad[:8])))
    if not rows and not pol:
        return None, "restart_cases.json holds no cases"
    return {"cases": rows, "policy": pol}, ""


# ---- the generated PAYLOAD_POLICY tables (G2.3: the console's own guard) ---------------------

POLICY_RE = re.compile(r"static const struct \{ const char \*stem; const char \*proc;[^}]*\} "
                       r"PAYLOAD_POLICY\[\][^=]*=\s*\{(?P<rows>.*?)\n\};", re.S)
POLICY_ROW_RE = re.compile(r'\{\s*"([^"]*)",\s*"([^"]*)",\s*(\d+),\s*(\d+),\s*(\d+),\s*\'(.)\'\s*\}')


def policy_tables():
    """([(cname, plat, rows)], C text defining each table, "") or (None, None, why). The row text
    is the generated header's own, only renamed, so the console's struct is what is compiled."""
    out, text = [], []
    for cname, plat, path in POLICY_HEADERS:
        if not os.path.exists(path):
            return None, None, "%s is missing" % path
        m = POLICY_RE.search(io.open(path, encoding="utf-8").read())
        if not m:
            return None, None, ("%s has no PAYLOAD_POLICY table in the shape this test reads "
                                "(F4: stem, proc, jailbreak, helper, game_guard, on_update)" % path)
        rows = [(a, b, int(c), int(d), int(e), f) for a, b, c, d, e, f in POLICY_ROW_RE.findall(m.group("rows"))]
        if not rows or len(rows) != m.group("rows").count("{"):
            return None, None, "the PAYLOAD_POLICY rows of %s are not in the shape this test reads" % path
        text.append(m.group(0).replace("PAYLOAD_POLICY[]", cname + "[]"))
        text.append("#define %s_COUNT ((int)(sizeof(%s) / sizeof(%s[0])))" % (cname, cname, cname))
        out.append((cname, plat, rows))
    return out, "\n".join(text), ""


def pc_skip_said():
    """S._PL_SKIP_SAID out of companion/server.py, read as text (the module is never imported)."""
    try:
        tree = ast.parse(io.open(COMPANION_SERVER, encoding="utf-8").read())
    except (OSError, SyntaxError) as e:
        return None, "companion/server.py could not be read: %r" % e
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "_PL_SKIP_SAID"
                                                for t in node.targets):
            try:
                d = ast.literal_eval(node.value)
            except ValueError:
                return None, "_PL_SKIP_SAID in companion/server.py is not a literal dict"
            if isinstance(d, dict) and d and all(isinstance(k, str) and isinstance(v, str) for k, v in d.items()):
                return d, ""
            return None, "_PL_SKIP_SAID in companion/server.py is not a dict of sentences"
    return None, "companion/server.py has no _PL_SKIP_SAID"


def table_said():
    """restart_cases.json's `_said` (4.0.0, D6): THE ONE TEXT for the two new reasons, run-once and
    self-update - pms_restart_said's and the PC's alike. Required: a table without them is a failure,
    never a check that looked at nothing. (dict, "") or (None, why)."""
    try:
        d = json.loads(io.open(RESTART_CASES, encoding="utf-8").read()).get("_said")
    except (OSError, ValueError, AttributeError) as e:
        return None, "restart_cases.json could not be read for its _said sentences: %r" % e
    if not isinstance(d, dict) or not {"run-once", "self-update"} <= set(d) or \
            not all(isinstance(v, str) and v for v in d.values()):
        return None, "restart_cases.json's _said does not give run-once and self-update a sentence each"
    return d, ""


def literal_list(name):
    """A literal list out of shared/pms_keep.h, e.g. PMS_NEVER_AUTO."""
    src = io.open(os.path.join(SHARED, "pms_keep.h"), encoding="utf-8").read()
    m = re.search(r"%s\[\]\s*=\s*\{(.*?)\};" % name, src, re.S)
    return set(re.findall(r'"([^"]*)"', m.group(1))) if m else set()


def guard_expect(names, row, plat, explicit, game, busy, never, guard):
    """C3.1 / C3.2 as the console applies them with its own row (C3.3), written from the contract's
    tables. `names` are the payload's stem and process name; running is true."""
    no = "refuse" if explicit else "stage"
    names = {n.lower() for n in names if n}
    ours = "pkg-mutant-shop" in names
    if ours:
        return [no, "ours" if explicit else "never"]
    if names & never:
        return [no, "never"]
    jb, hp, gg, ou = (row[2], row[3], row[4], row[5]) if row else (0, 0, 0, "")
    if jb:
        return [no, "jailbreak-layer"]
    if hp:
        return [no, "helper"]
    if plat == "PS4":
        return [no, "ps4-cannot-stop"]
    # 4.0.2: 'o' run-once and 'u' self-update as pms_restart_decide / pms_explicit_restart_decide read them - a
    # generated row of either outside the NEVER set (the El Nino installer, a pre-release file of the WebKit
    # installer under a name of its own) is neither restarted by an Update nor by a press
    word = {"r": "restart", "m": "manual", "o": "run-once", "u": "self-update"}.get(ou, "stage") if row else "restart"
    if word in ("manual", "run-once", "self-update"):
        return [no, word]
    if not explicit and word != "restart":
        return [no, "stage-only"]
    if (gg or names & guard) and game:
        return [no, "game-running"]
    if "ftpsrv" in names and busy:
        return [no, "transfer-running"]
    return [no, "not-in-catalogue"] if row is None else ["restart", ""]


def policy_cases(tables):
    """Q lines and what each must answer: every generated row looked up by its stem (and by its
    process name, and by that name given as the stem, as the companion's table writes it), with
    and without a press, a game and a transfer; and a stem no row has."""
    never, guard = literal_list("PMS_NEVER_AUTO"), literal_list("PMS_GAME_GUARD")
    cases = []
    for cname, plat, rows in tables:
        tab = 4 if plat == "PS4" else 5
        lookups = []
        for k, r in enumerate(rows):
            lookups.append((r[0], "", k, "%s by its stem" % r[0]))
            if r[1]:
                lookups.append(("", r[1], k, "%s by its process name %s" % (r[0], r[1])))
                lookups.append((r[1], "", k, "%s by %s given as the stem" % (r[0], r[1])))
        lookups.append(("no-such-payload", "", -1, "a stem with no row"))
        for stem, proc, k, label in lookups:
            row = rows[k] if k >= 0 else None
            for ex in (0, 1):
                for game in (0, 1):
                    for busy in (0, 1):
                        names = (stem, proc, row[0] if row else "")
                        ours = int("pkg-mutant-shop" in {n.lower() for n in names if n})
                        line = " ".join(["Q", str(tab), hx(stem), hx(proc), "1", str(ours), str(game),
                                         str(busy), "0", str(ex)])
                        want = guard_expect(names, row, plat, ex, game, busy, never, guard)
                        cases.append({"line": line, "idx": k, "row": row[0] if row else "",
                                      "want": want, "flagged": bool(row and (row[2] or row[3] or row[5] == "m")),
                                      "name": "%s %s: %s%s%s" % (plat, label, "press" if ex else "update",
                                                                 ", a game" if game else "",
                                                                 ", a transfer" if busy else "")})
    # POL_TEST, the driver's hand-made table: which row wins a clash, and the row's own stem.
    for stem, proc, ex, game, k, row, want, label in (
            ("helper", "", 1, 0, 0, "helper", ["restart", ""],
             "a stem match beats another row's process-name match"),
            ("x", "helper", 1, 0, 0, "helper", ["restart", ""],
             "two process-name matches: the first row wins"),
            ("xpsemu-helper", "", 1, 0, 1, "xpsemu-helper", ["refuse", "helper"], "found by its stem"),
            ("xpsemu-helper", "helper", 1, 0, 1, "xpsemu-helper", ["refuse", "helper"],
             "its stem beats an earlier row that matches its process name"),
            ("", "payload_manager", 1, 0, 2, "pldmgr", ["refuse", "never"],
             "a NEVER stem found by its process name is still never restarted"),
            ("payload_manager", "", 0, 0, 2, "pldmgr", ["stage", "never"],
             "...nor when the process name came as the stem"),
            ("", "shadowmountplus-run", 0, 1, 3, "smp-loader", ["stage", "game-running"],
             "the row's game guard holds when found by its process name"),
            ("nothing", "", 1, 0, -1, "", ["refuse", "not-in-catalogue"], "no row")):
        cases.append({"line": " ".join(["Q", "9", hx(stem), hx(proc), "1", "0", str(game), "0", "0", str(ex)]),
                      "idx": k, "row": row, "want": want, "flagged": False,
                      "name": "hand-made table: %s" % label})
    return cases


# ---- the run -----------------------------------------------------------------------------------

def check_keep(name, i, o, want, fails):
    def bad(msg):
        fails.append("keep: %s - %s" % (name, msg))
    if o["c5"] != o["gl"]:
        bad("the PS4's ver_cmp copy answers differently: %r vs %r" % (o["c5"], o["gl"]))
    k = o["c5"]
    if o["ret"][0] != k["action"]:
        bad("the return value %r is not the action %r" % (o["ret"][0], k["action"]))
    act = ACTIONS.get(k["action"], "?%r" % k["action"])
    for req in ("action", "write_bytes", "note", "stage_slot"):
        if req not in want:
            bad("the case does not say %r" % req)
    if "action" in want and act != want["action"]:
        bad("action %s, want %s (why %s)" % (act, want["action"], k["why"]))
    for key in ("write_bytes", "stage_slot", "delivered", "paired"):
        if key in want and bool(k[key]) != bool(want[key]):
            bad("%s %r, want %r" % (key, bool(k[key]), want[key]))
    for key in ("fv", "why", "pby", "pfrom"):
        if key in want and k[key] != want[key]:
            bad("%s %r, want %r" % (key, k[key], want[key]))
    if "note" in want:
        wn = want["note"]
        if wn is None:
            if k["write_note"]:
                bad("writes the note %r/%s/%r, want it left as it is"
                    % (k["note_tag"], k["note_sha"][:8], k["note_by"]))
        else:
            got = [k["note_tag"], k["note_sha"].lower(), k["note_by"]]
            exp = [wn[0], sha_of(wn[1]).lower(), wn[2]]
            if not k["write_note"] or got != exp:
                bad("note %s, want %s" % (got if k["write_note"] else "left as it is", exp))


def second_boot(i, k):
    """The inputs of the next boot once the first answer has been carried out."""
    act = ACTIONS.get(k["action"])
    nxt = dict(i)
    nxt["file"] = {"KEEP_FILE": i["file"], "WRITE_BUNDLE": i["bundle"], "ADOPT_SLOT": i["slot"]}[act]
    # D2: the bytes PB_DIR now holds keep their project
    nxt["file_from"] = {"KEEP_FILE": i.get("file_from", ""), "WRITE_BUNDLE": i.get("bundle_from", ""),
                        "ADOPT_SLOT": i.get("slot_from", "")}[act]
    if k["write_note"]:
        nxt["note_text"] = "%s\n%s\nby=%s" % (k["note_tag"], k["note_sha"].lower(), k["note_by"])
    if k["stage_slot"]:
        # A3 NAMES THE STAGED SLOT JOURNAL-FIRST, not by the note step 1 read: the same bytes can
        # come back under another name, and the next boot must still leave them alone.
        nxt["slot"] = nxt["file"]
        nxt["slot_v"] = i["known"].get(nxt["file"].lower()) or k["pv"]
        nxt["slot_from"] = nxt["file_from"]
    nxt["known_v"] = i["known"].get(nxt["file"].lower(), "")
    # (4.0.4) the same build's tables, about the bytes PB_DIR now holds
    nxt["table_v"] = table_v_of(nxt, nxt["file"])
    return nxt


def main(argv):
    consoles = "--no-consoles" not in argv
    # A FAILURE MUST PRINT, NOT CRASH. A tag cut inside a UTF-8 character decodes to U+FFFD, which
    # a Windows console's code page cannot print - that turned a failed case into a traceback.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="backslashreplace")
        except (AttributeError, ValueError):
            pass
    print("test_boot_keep_c")
    for p in (CASES, SERVER_C, GITHUB_LANE, os.path.join(SHARED, "pms_keep.h"),
              os.path.join(SHARED, "pms_note.h")):
        if not os.path.exists(p):
            print("  FAIL: %s is missing" % p)
            return 1
    doc = json.load(io.open(CASES, encoding="utf-8"))
    c5, why = lift(SERVER_C, "")
    gl, why2 = lift(GITHUB_LANE, "_gl")
    if c5 is None or gl is None:
        print("  FAIL: %s" % (why or why2))
        return 1
    rtab, rwhy = restart_table()
    if rtab is None and rwhy != "absent":
        print("  FAIL: %s" % rwhy)
        return 1
    ptabs, ptext, pwhy = policy_tables()
    if ptabs is None:
        print("  FAIL: %s" % pwhy)
        return 1
    pcases = policy_cases(ptabs)
    pc_said, swhy = pc_skip_said()
    if pc_said is None:
        print("  FAIL: %s" % swhy)
        return 1
    spec_said, swhy = table_said()
    if spec_said is None:
        print("  FAIL: %s" % swhy)
        return 1
    said_codes = list(pc_said) + [c for c in list(spec_said) + list(SAID_EXTRA) if c not in pc_said]

    work = tempfile.mkdtemp(prefix="pms-keep-")
    runner = Runner(work)
    fails = []
    try:
        err = runner.build(PRELUDE + "\n" + c5 + "\n\n" + gl + "\n" + ptext + "\n" + DRIVER)
        if err == "skip":
            print("SKIP: no C compiler here (host gcc or WSL) - the rule was not run")
            return 0
        if err:
            print("  FAIL: the headers and the lifted rule do not build together:\n    "
                  + err.replace("\n", "\n    "))
            return 1

        keeps = [(c["name"], keep_inputs(c), c["want"]) for c in doc["keep"]]
        n_fixture = len(keeps)
        # D2: the family cases, through the same checks and the same second boot
        keeps += [(c["name"], keep_inputs(c), c["want"]) for c in FAMILY_KEEP_CASES]
        lines = [keep_line(i) for _, i, _ in keeps]
        e713 = e713_cases()
        lines += [restart_line(c["in"]) for c in doc["restart"] + e713]
        lines += [console_line(c) for c in doc["console"]]
        lines += ["P " + hx(expand(c["text"])) for c in doc["note_parse"]]
        lines += [format_line(c["args"], c.get("osz", 400)) for c in doc["note_format"]]
        lines += [journal_line(c) for c in doc["journal_format"]]
        lines += ["j " + hx(expand(c["text"])) for c in doc["journal_parse"]]
        lines += [ran_line(c) for c in doc["ran"]]
        if rtab:
            lines += [restart_line(i) for _, i, _, _, _ in rtab["cases"]]
            lines += [console_line(c) for c in rtab["policy"]]
        lines += [c["line"] for c in pcases]
        lines += ["S " + hx(c) for c in said_codes]
        lines += ["W %s %d" % (hx(raw), osz) for raw, osz, _ in PLAIN_CASES]
        cat_cases, cat_why = catalogue_port_cases()
        if cat_why:
            fails.append("the catalogue's console ports: " + cat_why)
        # ...AND THE LIST IS THOSE PORTS AND NO OTHER (4.0.4): the header's own list is PC_OWN_PORTS, changed
        # together, and every port on it is one the catalogue names or one of STACK_PORTS - a port whose entry left the
        # catalogue is not refused for nothing (Garlic SaveMgr's 8082 stayed on both lists when its entry was held out)
        hdr_ports = header_own_ports()
        if hdr_ports is None:
            fails.append("pms_pc_port_refused's OWN[] list is not where this test expects it in shared/pms_keep.h")
        elif hdr_ports != set(PC_OWN_PORTS):
            fails.append("pms_pc_port_refused's list and this test's PC_OWN_PORTS differ: only the header %r, only the "
                         "test %r - one list, changed together" % (sorted(hdr_ports - set(PC_OWN_PORTS)),
                                                                  sorted(set(PC_OWN_PORTS) - hdr_ports)))
        stray = sorted(set(PC_OWN_PORTS) - {c[1] for c in cat_cases} - set(STACK_PORTS)) if not cat_why else []
        if stray or not set(STACK_PORTS) <= set(PC_OWN_PORTS):
            fails.append("refused as a console's own, but named by no catalogue entry and no part of either console's "
                         "stack (STACK_PORTS): %r; stack ports not refused: %r - an entry that leaves the catalogue takes "
                         "its port off the list" % (stray, sorted(set(STACK_PORTS) - set(PC_OWN_PORTS))))
        pc_cases = PC_ADDR_CASES + cat_cases
        lines += [pc_addr_line(c) for c in pc_cases]
        res = runner.run(lines)
        at = 0

        first = []
        for name, i, want in keeps:
            check_keep(name, i, res[at], want, fails)
            first.append(res[at]["c5"])
            at += 1
        n_keep = len(keeps)

        for c in doc["restart"] + e713:
            o = res[at]
            at += 1
            for key in ("update", "explicit", "pending", "next"):
                if key not in c:
                    fails.append("restart: %s - the case does not say %r" % (c["name"], key))
                elif o[key] != c[key]:
                    fails.append("restart: %s - %s %r, want %r" % (c["name"], key, o[key], c[key]))
        n_restart = len(doc["restart"]) + len(e713)

        for c in doc["console"]:
            o = res[at]
            at += 1
            if [o["action"], o["why"]] != c["want"]:
                fails.append("console: %s - %r, want %r" % (c["name"], [o["action"], o["why"]], c["want"]))

        parsed = []
        for c in doc["note_parse"]:
            o = res[at]
            at += 1
            parsed.append(o)
            for key, v in c["want"].items():
                exp = v
                if key in ("sha", "eboot"):
                    exp = sha_of(v).lower()
                elif key in ("tag", "host"):
                    exp = expand(v)
                if o[key] != exp:
                    fails.append("note_parse: %r - %s %r, want %r" % (c["text"][:40], key, o[key], exp))

        formatted = []
        for c in doc["note_format"]:
            o = res[at]
            at += 1
            want_text = expand(c["want"])
            want_rc = c.get("want_rc", len(want_text.encode("utf-8")))
            if o["text"] != want_text or o["rc"] != want_rc:
                fails.append("note_format: %r - %r (rc %d), want %r (rc %d)"
                             % (c["args"], o["text"], o["rc"], want_text, want_rc))
            if o["rc"] >= 0:
                p = o["parsed"]
                a = c["args"]
                exp = {"tag": want_text.split("\n")[0],
                       "sha": (format_sha_arg(a.get("sha", "")) or "").lower()
                       if a.get("sha") != "not-hex" else "",
                       "by": a.get("by", "") if a.get("by", "") in NOTE_BY else "",
                       "at": int(a.get("at", 0)) if 0 < int(a.get("at", 0)) < 10 ** 18 else 0}
                for key, v in exp.items():
                    if p[key] != v:
                        fails.append("note round trip: %r - %s %r, want %r" % (a, key, p[key], v))
                if o["text"]:
                    formatted.append((c, o["text"], p["tag"]))

        for c in doc["journal_format"]:
            o = res[at]
            at += 1
            a, want_text = c["args"], expand(c["want"])
            want_rc = c.get("want_rc", len(want_text.encode("utf-8")))
            if o["rc"] != want_rc or (want_rc >= 0 and o["text"] != want_text):
                fails.append("journal_format: %r - %r (rc %d), want %r (rc %d)"
                             % (a, o["text"], o["rc"], want_text, want_rc))
            elif want_rc >= 0:
                fields = want_text.rstrip("\n").split(" ", 4)
                exp = {"ok": 1, "sha": fields[0], "stem": fields[1], "by": fields[2],
                       "at": int(fields[3]), "tag": fields[4]}
                for key, v in exp.items():
                    if o[key] != v:
                        fails.append("journal round trip: %r - %s %r, want %r" % (a, key, o[key], v))
        for c in doc["journal_parse"]:
            o = res[at]
            at += 1
            for key, v in c["want"].items():
                exp = sha_of(v).lower() if key == "sha" else v
                if o[key] != exp:
                    fails.append("journal_parse: %r - %s %r, want %r" % (c["text"][:50], key, o[key], exp))
        for c in doc["ran"]:
            o = res[at]
            at += 1
            label = c.get("why") or (c["rec"] if "rec" in c else c["text"][:40])
            if "rec" in c:
                # no want_text and no want_rc: the record only has to be written at all
                want_text = expand(c.get("want_text", ""))
                want_rc = c.get("want_rc", len(want_text.encode("utf-8")) if "want_text" in c else None)
                if (o["rc"] < 0 if want_rc is None else o["rc"] != want_rc) \
                        or ("want_text" in c and o["text"] != want_text):
                    fails.append("ran format: %r - %r (rc %d), want %r (rc %r)"
                                 % (label, o["text"], o["rc"], want_text, want_rc))
                if want_rc is None or want_rc >= 0:
                    r = c["rec"]

                    def clamp(v):
                        return v if 0 <= v < 10 ** 18 else 0
                    exp = {"ok": 1, "sha": sha_of(r["sha"]).lower(), "path": r["path"],
                           "boot": clamp(r["boot"]), "up": clamp(r["up"]), "at": clamp(r["at"]),
                           "by": r["by"], "pid": clamp(r.get("pid", 0))}
                    for key, v in exp.items():
                        if o[key] != v:
                            fails.append("ran round trip: %r - %s %r, want %r" % (label, key, o[key], v))
            else:
                for key, v in c["want"].items():
                    exp = sha_of(v).lower() if key == "sha" else v
                    if o[key] != exp:
                        fails.append("ran parse: %r - %s %r, want %r" % (label, key, o[key], exp))
            if "now" in c and o["now"] != c["now"]:
                fails.append("ran now: %r - %r, want %r" % (label, o["now"], c["now"]))

        n_rc = n_rc_why = n_rc_pending = n_rc_policy = 0
        if rtab:
            for name, i, u, x, pw in rtab["cases"]:
                o = res[at]
                at += 1
                n_rc += 1
                for key, w in (("update", u), ("explicit", x)):
                    if w is None:
                        continue
                    n_rc_why += w[1] is not None
                    if o[key][0] != w[0] or (w[1] is not None and o[key][1] != (w[1] or "")):
                        fails.append("restart_cases.json: %s - %s %r, want %r" % (name, key, o[key], list(w)))
                if pw is not None:
                    n_rc_pending += 1
                    if o["pending"] != pw:
                        fails.append("restart_cases.json: %s - pending %r, want %r" % (name, o["pending"], pw))
                    # D1: the queue row's `next` for that reason
                    nw = NEXT_FOR_WHY.get(pw, pw)
                    if o["next"] != nw:
                        fails.append("restart_cases.json: %s - next %r, want %r" % (name, o["next"], nw))
            for c in rtab["policy"]:
                o = res[at]
                at += 1
                n_rc_policy += 1
                if [o["action"], o["why"]] != c["want"]:
                    fails.append("restart_cases.json policy: %s - %r, want %r"
                                 % (c["name"], [o["action"], o["why"]], c["want"]))

        n_flagged = 0
        for c in pcases:
            o = res[at]
            at += 1
            if o["idx"] != c["idx"] or o["row"] != c["row"]:
                fails.append("PAYLOAD_POLICY lookup: %s - found row %d %r, want %d %r"
                             % (c["name"], o["idx"], o["row"], c["idx"], c["row"]))
            elif [o["action"], o["why"]] != c["want"]:
                fails.append("PAYLOAD_POLICY guard: %s - %r, want %r"
                             % (c["name"], [o["action"], o["why"]], c["want"]))
            if c["flagged"]:
                n_flagged += 1
                if o["action"] == "restart":
                    fails.append("PAYLOAD_POLICY guard: %s - a jailbreak, helper or manual row "
                                 "was restarted" % c["name"])

        # A RESTART STEP SAYS WHY IN WORDS, THE PC'S WORDS: the console's own Queue and every PC's
        # mirror of it print the step's msg, and the PC's own restart steps use _PL_SKIP_SAID.
        n_said = 0
        said_words = []
        for code in said_codes:
            o = res[at]
            at += 1
            n_said += 1
            got = o["said"]
            want = pc_said.get(code, spec_said.get(code, SAID_EXTRA.get(code)))
            if got != want:
                fails.append("pms_restart_said(%r) says %r, %s %r"
                             % (code, got, "the PC says" if code in pc_said else "want", want))
            # (4.0.0, D6) the table's one text, whether or not the PC carries the code yet
            if code in spec_said and got != spec_said[code]:
                fails.append("pms_restart_said(%r) says %r, restart_cases.json's _said is %r"
                             % (code, got, spec_said[code]))
            if not got or BARE_CODE.match(got):
                fails.append("pms_restart_said(%r) is %r - a code, not a sentence" % (code, got))
            said_words.append(("pms_restart_said(%r)" % code, got))

        # THE TRANSPORT'S WORDS MADE PLAIN: a download's brackets keep its words and drop its codes
        # and paths, which every PC's mirror row and the mount lane's error row would show.
        n_plain = 0
        for raw, osz, want in PLAIN_CASES:
            o = res[at]
            at += 1
            n_plain += 1
            got = o["plain"]
            if got != want:
                fails.append("pms_plain_words(%r, %d) says %r, want %r" % (raw[:60], osz, got, want))
            if (re.search(r"0x[0-9A-Fa-f]", got) or "/mnt/" in got or "\ufffd" in got
                    or len(got.encode("utf-8")) > max(osz - 1, 0)):
                fails.append("pms_plain_words(%r, %d) puts a code, a path, half a character or too "
                             "many bytes on a screen: %r" % (raw[:60], osz, got))
            if got:
                said_words.append(("pms_plain_words(%r)" % raw[:40], got))
        said_words += [("PMS_PLAIN_NO_LINK", PLAIN_LINK), ("PMS_PLAIN_NO_FILE", PLAIN_FILE)]

        # WHAT A CONSOLE KEEPS AS A PC (pms_pc_addr_ok): another machine at four dotted numbers, on a
        # port that is not one of either console's own stack - the PS4's 24 refusals and the PS5's
        n_pcs = n_pcs_refused = 0
        for c in pc_cases:
            o = res[at]
            at += 1
            n_pcs += 1
            n_pcs_refused += c[3] == 0
            if o["ok"] != c[3]:
                fails.append("pms_pc_addr_ok(%r, %d, self %r) says %d, want %d - %s"
                             % (c[0], c[1], c[2], o["ok"], c[3],
                                "it must be kept" if c[3] else
                                "it would be dialled" + (" (a port the catalogue names for a console's payload)"
                                                         if c in cat_cases else "")))
            if o["own_port"] != (1 if c[1] in PC_OWN_PORTS else 0):
                fails.append("pms_pc_port_refused(%d) says %d - the own-stack ports are %r"
                             % (c[1], o["own_port"], PC_OWN_PORTS))

        # The next boot, with the first answer applied: nothing may be written again.
        seconds = [second_boot(i, k) for (_, i, _), k in zip(keeps, first)]
        olines = [("O " + hx(t)) for c, t, _ in formatted if c.get("old_c_reader", True)]
        # THE THREE C READERS OF ONE LINE AGREE on hand-made notes too: spaces, CR, a tab, DEL,
        # UTF-8 (the two 3.99.4 readers read up to 159 bytes, so only tags the new parser does
        # not cut at 119 are compared)
        raw = [(expand(c["text"]), o["tag"]) for c, o in zip(doc["note_parse"], parsed)
               if c["text"] and len(re.split(r"[\x00-\x1f\x7f]", expand(c["text"]))[0].encode("utf-8")) <= 119]
        olines += [("O " + hx(t)) for t, _ in raw]
        res2 = runner.run([keep_line(s) for s in seconds] + olines)
        for (name, _, _), k1, o in zip(keeps, first, res2[:n_keep]):
            k = o["c5"]
            if o["c5"] != o["gl"]:
                fails.append("second boot: %s - the PS4's ver_cmp copy answers differently" % name)
            if k["write_bytes"] or k["write_note"] or k["stage_slot"]:
                fails.append("second boot: %s - writes again (%s, bytes %d, note %d %r/%r, slot %d)"
                             % (name, ACTIONS.get(k["action"]), k["write_bytes"], k["write_note"],
                                k["note_tag"], k["note_by"], k["stage_slot"]))
            if k["ps"].lower() != k1["ps"].lower():
                fails.append("second boot: %s - PB_DIR changes from %s to %s"
                             % (name, k1["ps"][:8], k["ps"][:8]))
        old = [(c, t, tag) for c, t, tag in formatted if c.get("old_c_reader", True)]
        for (c, t, tag), o in zip(old, res2[n_keep:]):
            if o["c5"] != tag or o["gl"] != tag:
                fails.append("3.99.4 reader: %r - server.c reads %r, github_lane.h %r, want %r"
                             % (t[:40], o["c5"], o["gl"], tag))
        for (t, tag), o in zip(raw, res2[n_keep + len(old):]):
            if o["c5"] != tag or o["gl"] != tag:
                fails.append("dl_taken_version vs pms_note_parse: %r - server.c reads %r, "
                             "github_lane.h %r, pms_note_parse %r" % (t[:40], o["c5"], o["gl"], tag))
        n_old = len(old) + len(raw)

        # D2: A FAMILY OF ONE PROJECT IS ANSWERED EXACTLY AS 3.99.5 ANSWERED IT. Every fixture case
        # again, each copy there named as one and the same project (in another case of letters on
        # the bundle): every field of every answer must equal the one with no project at all - the
        # project rule may only ever refuse to cross projects, never change anything else.
        ones = []
        for name, i, _ in keeps[:n_fixture]:
            j = dict(i)
            j["file_from"] = "One/Project" if j["file"] else ""
            j["bundle_from"] = "ONE/project"
            j["slot_from"] = "one/project" if j["slot"] else ""
            ones.append((name, j))
        res3 = runner.run([keep_line(j) for _, j in ones])
        for (name, _), k0, o in zip(ones, first[:n_fixture], res3):
            k = o["c5"]
            diff = [f for f in SAME_FIELDS if k[f] != k0[f]]
            if diff:
                fails.append("one-project family: %s - %s differ from the answer with no project (%s)"
                             % (name, ", ".join(diff), "; ".join("%s %r vs %r" % (f, k[f], k0[f]) for f in diff)))
        n_one = len(ones)
    except RuntimeError as e:
        print("  FAIL: %s" % e)
        return 1
    finally:
        runner.close()
        shutil.rmtree(work, ignore_errors=True)

    # The 3.99.4 companion's reader, and the 3.99.5 one when it exists.
    sys.path.insert(0, os.path.join(ROOT, "companion"))
    try:
        import payloads as P                                   # noqa: E402
    except Exception as e:                                      # noqa: BLE001
        print("  FAIL: companion/payloads.py does not import: %r" % e)
        return 1
    for c, t, tag in formatted:
        if P.note_tag(t) != tag:
            fails.append("payloads.note_tag: %r reads %r, want %r" % (t[:40], P.note_tag(t), tag))
    py_parse = getattr(P, "parse_note", None)
    n_py = 0
    if py_parse:
        for c, o in zip(doc["note_parse"], parsed):
            r = py_parse(expand(c["text"]))
            if not isinstance(r, dict):
                fails.append("payloads.parse_note returns %r, not a dict" % type(r).__name__)
                break
            for key in ("tag", "sha", "by", "at", "host", "eboot"):
                if key in r:
                    v = r[key]
                    v = (0 if key == "at" else "") if v is None else v
                    if v != o[key]:
                        fails.append("payloads.parse_note: %r - %s %r, the C parser %r"
                                     % (c["text"][:40], key, v, o[key]))
            n_py += 1

    # HELD TO THE HOUSE STYLE HERE, BY ITS OWN RULES. tools/message_report.py --check reads the
    # consoles' .c files, not shared/, so the sentences the shared headers give a console's Queue
    # (and every PC's mirror of it) would sit outside it; they are linted as a television's.
    n_style = 0
    try:
        import message_report as MR                           # noqa: E402
        rows = [{"text": s, "who": "shop ELF", "file": "shared/pms_keep.h", "line": 0, "where": w}
                for w, s in said_words]
        n_style = len(rows)
        for r, why in MR.lint(rows):
            fails.append("house style: %s says %r - %s" % (r["where"], r["text"], why))
    except Exception as e:                                      # noqa: BLE001 - said, not swallowed
        fails.append("house style: tools/message_report.py could not lint the shared sentences: %r" % e)

    for f in fails:
        print("  FAIL " + f)
    print("  %d keep case(s) and their second boots, %d restart, %d console guard, %d note parse, "
          "%d note format, %d old-reader check(s), %d journal, %d ran record - %s"
          % (n_keep, n_restart, len(doc["console"]), len(doc["note_parse"]),
             len(doc["note_format"]), n_old, len(doc["journal_format"]) + len(doc["journal_parse"]),
             len(doc["ran"]), runner.how))
    print("  D2: %d family keep case(s) of those (another project kept, unproven kept, no slot crossed), "
          "and %d fixture case(s) again as a one-project family - every answer the same as with no project"
          % (len(FAMILY_KEEP_CASES), n_one))
    if rtab:
        print("  restart_cases.json: %d case(s) through both C decisions (%d answers with their why, "
              "%d pending_why), %d policy case(s) through the console's guard"
              % (n_rc, n_rc_why, n_rc_pending, n_rc_policy))
    else:
        print("  restart_cases.json is not there yet - only this test's own restart table ran")
    n_hand = sum(1 for c in pcases if c["name"].startswith("hand-made"))
    print("  PAYLOAD_POLICY: %d lookup(s) over the generated tables (%s), %d of them on a jailbreak, "
          "helper or manual row, and %d over the test's own clashing rows"
          % (len(pcases) - n_hand, ", ".join("%s %d rows" % (p, len(r)) for _, p, r in ptabs),
             n_flagged, n_hand))
    print("  payloads.parse_note: %s" % ("%d case(s) compared with the C parser" % n_py if py_parse
                                         else "not there yet - the Python half was not compared"))
    print("  pms_restart_said: %d reason(s), the PC's %d word for word, restart_cases.json's %d (_said) too, "
          "none said as a code" % (n_said, len(pc_said), len(spec_said)))
    print("  E7.13: %d case(s) over the %d stem(s) 4.0.0 adds to NEVER_AUTO and the %d to GAME_GUARD, with no "
          "catalogue flag to help them" % (len(e713), len(E713_NEVER), len(E713_GUARD)))
    print("  pms_plain_words: %d case(s), no code, path or half a character on a screen; %d shared "
          "sentence(s) on the house style (message_report's lint)" % (n_plain, n_style))
    print("  pms_pc_addr_ok: %d announcement(s), %d of them refused (the PS4's 24, both consoles' own "
          "ports, this console's own address, and the %d port(s) the catalogue names for a console's "
          "payload)" % (n_pcs, n_pcs_refused, len(cat_cases)))
    print("  pms_pc_port_refused: %d port(s), this test's list - the catalogue's and %d of either console's stack, "
          "no other" % (len(hdr_ports or ()), len(STACK_PORTS)))

    # 4.0.0: the deferred table (D6) with its own facts and clock, the two new policy chars, and the
    # boot's autostart beside Kraken Mount (E7.7) - each run on the real code lifted out of server.c
    wfails, wsum = w3b_programs()
    fails += wfails
    for f in wfails:
        print("  FAIL " + f)
    for s in wsum:
        print("  " + s)

    if consoles:
        cfail = console_compile()
        fails += cfail
    if fails:
        print("test_boot_keep_c: FAIL (%d)" % len(fails))
        return 1
    print("test_boot_keep_c: OK")
    return 0


# ======================= 4.0.0: the deferred table, the policy chars, autostart =======================
# THE DEFERRED TABLE (CONTRACT D6): its region and its rule lifted out of server.c alone; the three things it
# asks of the console - the facts (power, game, busy, the clock), the slot's bytes, and the act - are this
# test's, so each gate can be held and the minute counted without waiting one. The two new policy chars
# ('o' run-once, 'u' self-update) through pms_keep.h's own decisions. And the boot's autostart beside
# Kraken Mount (E7.7): tools/test_pldmgr_c.py's payload-facts program with payload_bootstrap run three ways.
DEFER_FIRST = "#define PL_DEFER_MAX "              # (the region reader takes at most 60 lines)
DEFER_LAST = "static int  pl_defer_run(const pl_defer_t *r);"
DEFER_FUNCS = ("pl_defer_action_ok", "pl_defer_game_blocks", "pl_defer_gave_way", "pl_defer_add_ex", "pl_defer_add",
               "pl_defer_drop_if",
               "pl_defer_set_clear", "pl_defer_drop_stem", "pl_defer_names_path", "pl_defer_others",
               "pl_defer_blocked", "pl_defer_mark_acting", "pl_defer_settle", "pl_defer_act", "pl_defer_tick")
# lifted beside the table: the game read with its 3 s memory and its fresh look (M1), and the
# power-state decode the table and the hand-over gates read (F8)
POWER_DEFINES = ("PWR_ST_SHUTDOWN", "PWR_ST_SUSPEND", "PWR_ST_STANDBY", "PWR_ST_WORKING", "PWR_SHELLUI_SHUTDOWN")
DEFER_PROGRAM = r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <pthread.h>
#include "pms_keep.h"
static char g_log[16384];
static void ilog(const char *fmt, ...) {
    char b[600]; va_list ap; va_start(ap, fmt); vsnprintf(b, sizeof(b), fmt, ap); va_end(ap);
    if (strlen(g_log) + strlen(b) + 2 < sizeof(g_log)) { strcat(g_log, b); strcat(g_log, "\n"); }
}
static unsigned g_gen;
static void pl_gen_bump(void) { g_gen++; }
@@REGION@@
/* ---- what the table asks of the console: this test's ---- */
static pl_defer_facts_t g_f;
static int g_f_calls, g_game_from_call;     /* from that call on (in one tick), a game has started */
static int g_woke_from_call;                /* ...and from that one on, the watcher has seen a wake at g_woke_from */
static long long g_woke_from;
static int g_fresh[8];                      /* each read's `fresh`, in order */
static void pl_defer_read_facts(pl_defer_facts_t *f, int fresh) {
    if (g_f_calls < 8) g_fresh[g_f_calls] = fresh;
    g_f_calls++;
    *f = g_f;
    if (g_game_from_call && g_f_calls >= g_game_from_call) f->game = 1;
    if (g_woke_from_call && g_f_calls >= g_woke_from_call) f->woke = g_woke_from;
}
static char g_slot_sha[72];
static int g_slot_there = 1;
static int g_slot_pending;                  /* a pack's zip still being hashed: -1, "wait" */
static int pl_defer_slot_sha(const pl_defer_t *r, char *out) {
    (void)r;
    out[0] = 0;
    if (g_slot_pending) return -1;
    if (!g_slot_there) return 0;
    snprintf(out, 72, "%s", g_slot_sha);
    return 1;
}
/* the console's release of a pack row's zip: here it RECORDS the zip that would go - when no row,
   waiting or acting, names it any more (the real one also spares the zip the pack's own job is using) */
static int pl_defer_names_path(const char *path);
static char g_rel[8][64];
static int g_nrel;
static void pl_defer_pack_release(const char *path) {
    if (!path || !path[0] || pl_defer_names_path(path)) return;
    if (g_nrel < 8) snprintf(g_rel[g_nrel++], sizeof(g_rel[0]), "%s", path);
}
static int released(const char *path) {
    int n = 0;
    for (int i = 0; i < g_nrel; i++) if (!strcmp(g_rel[i], path)) n++;
    return n;
}
/* a row that went without its act, as the download it belongs to is told: which, why (PL_UNACTED_*), how often */
static int g_unacted, g_unacted_how;
static char g_unacted_row[160];
static void pl_defer_unacted(const pl_defer_t *r, int how) {
    g_unacted++;
    g_unacted_how = how;
    snprintf(g_unacted_row, sizeof(g_unacted_row), "%s:%s:%.8s", r->stem, r->action, r->sha);
}
/* the act's outcome, as each pl_defer_run is told (PL_DEFER_DONE when no more are queued) */
static int g_runs, g_rc[16], g_nrc, g_irc;
static char g_ran[64];
static int pl_defer_run(const pl_defer_t *r) {
    g_runs++;
    snprintf(g_ran, sizeof(g_ran), "%s:%s", r->stem, r->action);
    return g_irc < g_nrc ? g_rc[g_irc++] : PL_DEFER_DONE;
}
/* the worker: here the act runs at once, unless a test holds it "still running" (g_hold_act), or the
   thread could not be made (g_start_fail) */
static int pl_defer_act(const pl_defer_t *r);
static int g_starts, g_hold_act, g_start_fail;
static int pl_defer_start(const pl_defer_t *r) {
    g_starts++;
    if (g_start_fail) return -1;
    if (!g_hold_act) (void)pl_defer_act(r);
    return 0;
}
@@FUNCS@@
/* ---- the game, with its memory and its fresh look (running_bigapp_get, lifted) ---- */
static long long g_clock = 100000;
static long long now_ms_local(void) { return g_clock; }
static int g_sce_calls;
static char g_tid[16];
int sceSystemServiceGetAppIdOfRunningBigApp(void) { g_sce_calls++; return g_tid[0] ? 7 : -1; }
int sceSystemServiceGetAppTitleId(int app_id, char *out) { (void)app_id; strcpy(out, g_tid); return 0; }
@@BIGAPP@@
/* ---- the power-state decode (pl_power_working, lifted) over the watcher's values ---- */
@@PWRDEF@@
static int g_pwr_opened;
static unsigned long long g_pwr_val[4];
static int g_pwr_have[4];
@@POWER@@
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }
#define SHA_A "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
#define SHA_B "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
#define T0 1000000LL
static int g_lane;
static long long g_woke;
static void reset(void) { g_defer_n = 0; g_runs = 0; g_ran[0] = 0; g_log[0] = 0; g_game_from_call = 0;
                          g_slot_there = 1; snprintf(g_slot_sha, sizeof(g_slot_sha), "%s", SHA_A);
                          g_nrc = g_irc = 0; g_starts = 0; g_hold_act = 0; g_start_fail = 0; g_lane = 0; g_woke = 0;
                          g_woke_from_call = 0; g_woke_from = 0; g_slot_pending = 0; g_nrel = 0;
                          g_unacted = 0; g_unacted_how = -1; g_unacted_row[0] = 0; }
#define PACK_SPEC "switch-ui:/data/prosperoeden/launchers/switch-ui"
static const char *path_of(const char *stem) {
    for (int i = 0; i < g_defer_n; i++) if (!strcmp(g_defer[i].stem, stem)) return g_defer[i].path;
    return "";
}
static void facts(int working, int game, int busy, long long now) {
    g_f.working = working; g_f.game = game; g_f.busy = busy; g_f.now = now; g_f.lane = g_lane; g_f.woke = g_woke;
    g_f_calls = 0;
}
static void rcs(int a, int b, int c) { g_nrc = 0; g_irc = 0; g_rc[g_nrc++] = a; if (b >= 0) g_rc[g_nrc++] = b; if (c >= 0) g_rc[g_nrc++] = c; }
static int row_acting(const char *stem) {
    for (int i = 0; i < g_defer_n; i++) if (!strcmp(g_defer[i].stem, stem)) return g_defer[i].acting;
    return -1;
}
static long long at_of(const char *stem) {
    for (int i = 0; i < g_defer_n; i++) if (!strcmp(g_defer[i].stem, stem)) return g_defer[i].at;
    return -1;
}
static int tick_at(int working, int game, int busy, long long now) { facts(working, game, busy, now); return pl_defer_tick(); }
static int rows(void) { return g_defer_n; }
static long long clear_of(const char *stem) {
    for (int i = 0; i < g_defer_n; i++) if (!strcmp(g_defer[i].stem, stem)) return g_defer[i].clear_since;
    return -1;
}
int main(void) {
    /* ---- the policy chars (pms_keep.h, D6) ---- */
    ok(!strcmp(pms_policy_word('o'), "run-once") && !strcmp(pms_policy_word('u'), "self-update") &&
       !strcmp(pms_policy_word('r'), "restart") && !strcmp(pms_policy_word('x'), "stage"),
       "policy chars: 'o' is run-once and 'u' self-update; a char this build does not know is stage");
    {
        pms_restart_in in; pms_restart_out o; pms_policy row;
        memset(&in, 0, sizeof(in)); memset(&row, 0, sizeof(row));
        in.stem = "wkinst"; in.proc = ""; in.plat = "PS5"; in.running = 1;
        row.on_update = 'o'; row.stem = "wkinst";
        pms_console_restart_decide(&in, &row, 0, &o);
        ok(!strcmp(o.action, "stage") && !strcmp(o.why, "run-once"),
           "policy chars: an Update never RESTARTS a run-once payload (stage, why run-once) - it runs once by its own action");
        pms_console_restart_decide(&in, &row, 1, &o);
        ok(!strcmp(o.action, "refuse") && !strcmp(o.why, "run-once"), "policy chars: ...nor does a press (refuse, run-once)");
        ok(!strcmp(pms_pending_why(&o, 1), ""), "policy chars: ...and nothing of a run-once payload is left pending");
        row.on_update = 'u'; row.stem = "pldmgrx"; in.stem = "pldmgrx";
        pms_console_restart_decide(&in, &row, 0, &o);
        ok(!strcmp(o.action, "stage") && !strcmp(o.why, "self-update"),
           "policy chars: self-update is stage-only for a restart (why self-update)");
        ok(!strcmp(pms_pending_why(&o, 0), "next-boot"),
           "policy chars: ...and pending until the next boot, autoloaded or not (Payload Manager switches at its start)");
        pms_console_restart_decide(&in, &row, 1, &o);
        ok(!strcmp(o.action, "refuse") && !strcmp(o.why, "self-update"), "policy chars: ...refused to a press too");
        in.on_update = " RUN-ONCE ";
        ok(!strcmp(pms_on_update_eff(&in), "run-once"), "policy chars: the word is read trimmed and in any case");
        row.on_update = 'o'; row.jailbreak = 1; in.stem = "jbx"; row.stem = "jbx";
        pms_console_restart_decide(&in, &row, 0, &o);
        ok(!strcmp(o.why, "jailbreak-layer"), "policy chars: the jailbreak rule stays first");
    }

    /* ---- a row: who may have one ---- */
    reset();
    ok(pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0) == 0 && rows() == 1,
       "D6: a restart a game held back gets a row");
    ok(pl_defer_add("kstuff", "restart", SHA_A, "", "", 0, T0, 1, 1) == -1 &&
       pl_defer_add("kstuff", "run-once", SHA_A, "", "", 0, T0, 1, 0) == -1 &&
       pl_defer_add("kstuff", "handover", SHA_A, "", "", 0, T0, 1, 0) == -1 && rows() == 1,
       "D6: a jailbreak-layer stem never gets a row of any kind");
    ok(pl_defer_add("pldmgr", "restart", SHA_A, "", "", 0, T0, 0, 1) == -1,
       "D6: a stem that is never restarted never gets a restart row (NEVER_AUTO)");
    ok(pl_defer_add("pkg-mutant-shop", "handover", SHA_A, "", "", 0, T0, 0, 1) == 0 &&
       pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0, 0, 1) == 0 && rows() == 3,
       "D6: ...but our hand-over and a run-once installer do (their own explicit actions)");
    /* REWRITTEN 4.0.0: this check pinned `pack` as an action the table did not know; 4.0.0 adds it (CONTRACT
       D6) - a pack row needs its zip and its pack_dir map, an action nobody wrote still gets none */
    ok(pl_defer_add("x", "unpack", SHA_A, "/data/x.zip", "", 0, T0, 0, 0) == -1 && pl_defer_add("x", "restart", "nope", "", "", 0, T0, 0, 0) == -1 &&
       pl_defer_add("x", "pack", SHA_A, "/data/x.zip", "", 0, T0, 0, 0) == -1 &&
       pl_defer_add_ex("x", "pack", SHA_A, "", "", PACK_SPEC, 0, T0, 0, 0) == -1 && rows() == 3,
       "D6: an action this build does not know, bytes that are no sha, and a pack with no map or no zip get no row");
    ok(pl_defer_add("shadowmountplus", "restart", SHA_B, "", "", 0, T0 + 10, 0, 0) == 0 && rows() == 3 &&
       !strcmp(g_defer[0].sha, SHA_B), "D6: one row per stem - the newest wins");
    reset();
    /* the contract's number, not the define's: 16 rows go in, the 17th does not */
    int all = 1;
    for (int i = 0; i < 16; i++) { char s[16]; snprintf(s, sizeof(s), "s%d", i); all &= pl_defer_add(s, "restart", SHA_A, "", "", 0, T0, 0, 0) == 0; }
    ok(all && pl_defer_add("one-more", "restart", SHA_A, "", "", 0, T0, 0, 0) == -1 && rows() == 16,
       "D6: at most 16 rows");

    /* ---- the minute: nothing for 59 s after the game ends, the act at 60 s, once ---- */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 1, 0, T0 + 1000);
    ok(g_runs == 0 && clear_of("shadowmountplus") == 0, "D6: while the game runs nothing happens");
    tick_at(1, 0, 0, T0 + 2000);
    ok(g_runs == 0 && clear_of("shadowmountplus") == T0 + 2000, "D6: the game ended - the minute starts");
    tick_at(1, 0, 0, T0 + 2000 + 59000);
    ok(g_runs == 0, "D6: ...nothing at 59 s");
    tick_at(1, 0, 0, T0 + 2000 + 60000);
    ok(g_runs == 1 && !strcmp(g_ran, "shadowmountplus:restart") && rows() == 0, "D6: ...the restart at 60 s, and the row goes");
    tick_at(1, 0, 0, T0 + 2000 + 65000);
    ok(g_runs == 1, "D6: ...exactly once");

    /* ---- the slot's bytes changed meanwhile (another PC): dropped, nothing done ---- */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0,0);
    snprintf(g_slot_sha, sizeof(g_slot_sha), "%s", SHA_B);
    tick_at(1, 0, 0, T0 + 1000);
    ok(rows() == 0 && g_runs == 0 && strstr(g_log, "is not the one it was made for"),
       "D6: the slot's copy changed since - the row is dropped with a log line, nothing done");
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0,0);
    g_slot_there = 0;
    tick_at(1, 0, 0, T0 + 1000);
    ok(rows() == 0 && g_runs == 0, "D6: ...and so is a row whose copy is gone");

    /* ---- not awake (suspend, resume): it waits, and the minute starts again ---- */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0,0);
    tick_at(1, 0, 0, T0 + 1000);
    tick_at(0, 0, 0, T0 + 31000);
    ok(g_runs == 0 && clear_of("shadowmountplus") == 0, "D6: not WORKING (a suspend) - it waits, and the minute is lost");
    tick_at(0, 0, 0, T0 + 70000);
    ok(g_runs == 0, "D6: ...however long it is not awake");
    tick_at(1, 0, 0, T0 + 80000);
    tick_at(1, 0, 0, T0 + 80000 + 59000);
    ok(g_runs == 0, "D6: ...awake again, a whole minute from then");
    tick_at(1, 0, 0, T0 + 80000 + 60000);
    ok(g_runs == 1, "D6: ...and then it acts");

    /* ---- busy (a download, an install, an upload) holds it back too ---- */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0,0);
    tick_at(1, 0, 0, T0 + 1000);
    tick_at(1, 0, 1, T0 + 30000);
    tick_at(1, 0, 0, T0 + 62000);
    ok(g_runs == 0, "D6: busy for a moment in the minute - the minute starts again");

    /* ---- the re-read immediately before acting sees a new game: it waits ---- */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0,0);
    tick_at(1, 0, 0, T0 + 1000);
    g_game_from_call = 2;                         /* the tick's first read is clear, its second sees a game */
    tick_at(1, 0, 0, T0 + 61000);
    ok(g_runs == 0 && g_f_calls == 2 && clear_of("shadowmountplus") == 0 && rows() == 1,
       "D6: the facts read AGAIN right before acting see the next game - it waits (and the minute starts again)");
    g_game_from_call = 0;
    tick_at(1, 0, 0, T0 + 62000);
    tick_at(1, 0, 0, T0 + 122000);
    ok(g_runs == 1, "D6: ...and acts a minute after that game is gone");

    /* ---- our hand-over: a game does not hold it back, busy does ---- */
    reset();
    pl_defer_add("pkg-mutant-shop", "handover", SHA_A, "", "", 0, T0, 0,1);
    tick_at(1, 1, 0, T0 + 1000);
    tick_at(1, 1, 0, T0 + 61000);
    ok(g_runs == 1 && !strcmp(g_ran, "pkg-mutant-shop:handover"), "D6/D5: a hand-over row acts while a game runs");
    reset();
    pl_defer_add("pkg-mutant-shop", "handover", SHA_A, "", "", 0, T0, 0,1);
    tick_at(1, 0, 1, T0 + 1000);
    tick_at(1, 0, 1, T0 + 120000);
    ok(g_runs == 0, "D6/D5: ...but not while the console is busy");
    reset();
    pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0, 0,1);
    tick_at(1, 1, 0, T0 + 1000);
    tick_at(1, 1, 0, T0 + 120000);
    ok(g_runs == 0, "D6: a run-once row waits for the game like a restart");

    /* ---- six hours: dropped with a log line ---- */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0,0);
    tick_at(1, 1, 0, T0 + 6LL * 3600 * 1000);
    ok(rows() == 0 && g_runs == 0 && strstr(g_log, "waited six hours"), "D6: a row six hours old is dropped, said in the log");

    /* ---- a reboot: the table is this process's memory - a new one starts empty and runs nothing ---- */
    reset();
    tick_at(1, 0, 0, T0 + 120000);
    ok(g_runs == 0 && rows() == 0, "D6: after a reboot (an empty table) nothing runs");

    /* ================= 4.0.0 ================= */
    /* (d) THE LOOK BEFORE ACTING ASKS THE GAME AFRESH (M1): the tick's read may use the 3 s memory, the act's
       may not */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 0, 0, T0 + 1000);
    tick_at(1, 0, 0, T0 + 61000);
    ok(g_runs == 1 && g_f_calls == 2 && g_fresh[0] == 0 && g_fresh[1] == 1,
       "D6 (M1): the tick reads the facts from memory, the look right before the act asks afresh (fresh=1)");

    /* (F1/H2) TWO ROWS DUE IN ONE TICK: one act per tick - the second row waits for the next, never lost */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    pl_defer_add("nanodns", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 0, 0, T0 + 1000);
    int a1 = tick_at(1, 0, 0, T0 + 61000);
    int r1 = rows(), runs1 = g_runs;
    int a2 = tick_at(1, 0, 0, T0 + 66000);
    ok(a1 == 1 && r1 == 1 && runs1 == 1 && a2 == 1 && g_runs == 2 && rows() == 0,
       "D6 (F1/H2): two rows due in the same tick - one act, the other row kept, acted on the next tick");

    /* (F1) AN ACT STILL RUNNING holds every other act back: one at a time */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    pl_defer_add("nanodns", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 0, 0, T0 + 1000);
    g_hold_act = 1;                                   /* the first act's worker is still at it */
    tick_at(1, 0, 0, T0 + 61000);
    g_hold_act = 0;
    int s1 = g_starts;
    tick_at(1, 0, 0, T0 + 66000);
    int held_back = g_starts == s1 && row_acting("shadowmountplus") == 1;
    pl_defer_settle("shadowmountplus", at_of("shadowmountplus"), PL_DEFER_DONE);   /* it ends: started */
    tick_at(1, 0, 0, T0 + 71000);
    ok(held_back && g_starts == s1 + 1 && !strcmp(g_ran, "nanodns:restart") && rows() == 0,
       "D6 (F1): while one row's act still runs no other starts - the next acts once it has ended");

    /* (F1) THE RESTART LANE TAKEN when the act looks: the row stays, its minute kept */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 0, 0, T0 + 1000);
    g_lane = 1;
    tick_at(1, 0, 0, T0 + 61000);
    int lane_kept = rows() == 1 && g_runs == 0 && clear_of("shadowmountplus") == T0 + 1000 &&
                    row_acting("shadowmountplus") == 0;
    g_lane = 0;
    tick_at(1, 0, 0, T0 + 66000);
    ok(lane_kept && g_runs == 1 && rows() == 0,
       "D6 (F1): the restart lane taken when the act looks - the row is kept with its minute, and acts on the next tick");

    /* (F1) WHAT THE ACT CAME TO: lane taken (AGAIN), a blocker back (WAIT), not started (FAIL x3), not doable (GONE) */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 0, 0, T0 + 1000);
    rcs(PL_DEFER_AGAIN, -1, -1);
    tick_at(1, 0, 0, T0 + 61000);
    int again_kept = rows() == 1 && clear_of("shadowmountplus") == T0 + 1000;
    tick_at(1, 0, 0, T0 + 66000);
    ok(again_kept && g_runs == 2 && rows() == 0, "D6 (F1): an act the lane turned away (busy) keeps its row and minute - done next time");
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 0, 0, T0 + 1000);
    rcs(PL_DEFER_WAIT, -1, -1);
    tick_at(1, 0, 0, T0 + 61000);
    ok(rows() == 1 && clear_of("shadowmountplus") == 0, "D6 (F1): an act that found a game started (WAIT) keeps the row, its minute starts again");
    reset();
    pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0, 0, 1);
    rcs(PL_DEFER_FAIL, PL_DEFER_FAIL, PL_DEFER_FAIL);
    long long tt = T0 + 1000;
    int fail_rows[3];
    for (int k = 0; k < 3; k++) {
        tick_at(1, 0, 0, tt); tick_at(1, 0, 0, tt + 60000); tt += 61000;
        fail_rows[k] = rows();
    }
    ok(fail_rows[0] == 1 && fail_rows[1] == 1 && fail_rows[2] == 0 && g_runs == 3 && strstr(g_log, "did not start in 3 tries"),
       "D6 (F1): an act that did not start (Payload Manager refused) tries again a minute later - three tries, then dropped, said");
    reset();
    pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0, 0, 1);
    rcs(PL_DEFER_GONE, -1, -1);
    tick_at(1, 0, 0, T0 + 1000); tick_at(1, 0, 0, T0 + 61000);
    ok(rows() == 0 && strstr(g_log, "can no longer be done"), "D6 (F1): an act that can no longer be done drops its row, said");
    reset();
    pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0, 0, 1);
    g_start_fail = 1;
    tick_at(1, 0, 0, T0 + 1000); tick_at(1, 0, 0, T0 + 61000);
    g_start_fail = 0;
    ok(rows() == 1 && clear_of("wkinst") == 0 && g_runs == 0 && row_acting("wkinst") == 0,
       "D6 (F1): a worker that could not be started is a try that did not start - the row stays, another minute");

    /* (F3) A WAKE: the table's clock stops in suspend, so nothing acts in the minute after one */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 0, 0, T0 + 1000);                      /* its minute started before the rest */
    g_woke = T0 + 59000;                              /* the console slept and woke: the watcher saw it */
    tick_at(1, 0, 0, T0 + 61000);
    int woke_held = g_runs == 0 && clear_of("shadowmountplus") == 0;
    tick_at(1, 0, 0, T0 + 59000 + 59000);
    int still = g_runs == 0 && clear_of("shadowmountplus") == 0;
    tick_at(1, 0, 0, T0 + 59000 + 60000);             /* a minute after the wake: the row's own minute starts */
    tick_at(1, 0, 0, T0 + 59000 + 119000);
    int before = g_runs == 0;
    tick_at(1, 0, 0, T0 + 59000 + 120000);
    ok(woke_held && still && before && g_runs == 1,
       "D6 (F3): a minute counted before a rest is no minute - nothing acts within a minute of the wake, then the "
       "row's own minute, then the act");
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 0, 0, T0 + 1000);
    g_woke_from = T0 + 60500; g_woke_from_call = 2;   /* the wake is seen between the tick's look and the act's */
    tick_at(1, 0, 0, T0 + 61000);
    g_woke_from_call = 0;
    ok(g_runs == 0 && rows() == 1 && clear_of("shadowmountplus") == 0,
       "D6 (F3): a wake seen by the look right before the act holds it back too - the minute starts again");

    /* (F5) OUR HAND-OVER GOES LAST: while another row waits it does not act; once alone, after its minute */
    reset();
    pl_defer_add("pkg-mutant-shop", "handover", SHA_A, "", "", 0, T0, 0, 1);
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 1, 0, T0 + 1000);                      /* a game: the restart waits, and so does our hand-over */
    tick_at(1, 1, 0, T0 + 61000);
    tick_at(1, 1, 0, T0 + 121000);
    int ho_waits = g_runs == 0 && rows() == 2;
    tick_at(1, 0, 0, T0 + 122000);                    /* the game ends */
    tick_at(1, 0, 0, T0 + 182000);                    /* the restart */
    int restart_first = g_runs == 1 && !strcmp(g_ran, "shadowmountplus:restart") && rows() == 1;
    tick_at(1, 0, 0, T0 + 187000);                    /* alone now: its minute starts */
    tick_at(1, 0, 0, T0 + 246000);
    int not_yet = g_runs == 1;
    tick_at(1, 0, 0, T0 + 247000);
    ok(ho_waits && restart_first && not_yet && g_runs == 2 && !strcmp(g_ran, "pkg-mutant-shop:handover") && rows() == 0,
       "D6 (F5): our hand-over waits while another row waits (a game holds that one) - the restart first, our "
       "hand-over last, a minute after it is alone");

    /* (L1) DONE ANOTHER WAY: the stem's row goes, the others stay */
    reset();
    pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0, 0, 1);
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    pl_defer_drop_stem("wkinst");
    ok(rows() == 1 && clear_of("wkinst") == -1 && clear_of("shadowmountplus") == 0 && strstr(g_log, "done another way"),
       "D6 (L1): a run-once done another way ends ITS row (said), and only its row");

    /* GONE WITHOUT ITS ACT: whoever waits for the row is told, once - and never when the act was done */
    reset();
    pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0, 0, 1);
    snprintf(g_slot_sha, sizeof(g_slot_sha), "%s", SHA_B);
    tick_at(1, 1, 0, T0 + 1000); tick_at(1, 1, 0, T0 + 6000);
    ok(rows() == 0 && g_unacted == 1 && g_unacted_how == PL_UNACTED_COPY && !strcmp(g_unacted_row, "wkinst:run-once:aaaaaaaa"),
       "gone without its act: its copy replaced - told once, with the bytes the row was made for");
    reset();
    pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0, 0, 1);
    tick_at(1, 1, 0, T0 + 6LL * 3600 * 1000 - 1000);
    int not_yet_old = rows() == 1 && g_unacted == 0;
    tick_at(1, 1, 0, T0 + 6LL * 3600 * 1000);
    ok(not_yet_old && rows() == 0 && g_unacted == 1 && g_unacted_how == PL_UNACTED_AGE, "gone without its act: six hours - told once");
    reset();
    pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0, 0, 1);
    g_start_fail = 1;
    int told_at[3];
    for (int k = 0; k < 3; k++) {
        tick_at(1, 0, 0, T0 + 1000 + k * 61000LL); tick_at(1, 0, 0, T0 + 61000 + k * 61000LL);
        told_at[k] = g_unacted;
    }
    g_start_fail = 0;
    ok(rows() == 0 && told_at[0] == 0 && told_at[1] == 0 && told_at[2] == 1 && g_unacted_how == PL_UNACTED_START,
       "gone without its act: its worker could not be started three times - told once, with the last of them");
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 0, 0, T0 + 1000); tick_at(1, 0, 0, T0 + 61000);
    int done_quiet = g_runs == 1 && rows() == 0 && g_unacted == 0;
    pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0, 0, 1);
    pl_defer_drop_stem("wkinst");                     /* done another way, with these very bytes */
    int same_quiet = rows() == 0 && g_unacted == 0;
    pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0, 0, 1);
    pl_defer_add("wkinst", "run-once", SHA_A, "", "", 0, T0 + 10, 0, 1);      /* pressed again */
    int press_quiet = rows() == 1 && g_unacted == 0;
    snprintf(g_slot_sha, sizeof(g_slot_sha), "%s", SHA_B);
    pl_defer_add("wkinst", "run-once", SHA_B, "", "", 0, T0 + 20, 0, 1);      /* a newer delivery's own row */
    int newer_told = rows() == 1 && g_unacted == 1 && g_unacted_how == PL_UNACTED_COPY && !strcmp(g_unacted_row, "wkinst:run-once:aaaaaaaa");
    snprintf(g_slot_sha, sizeof(g_slot_sha), "%s", SHA_A);
    pl_defer_drop_stem("wkinst");                     /* ...and that one ended by a start of yet other bytes */
    ok(done_quiet && same_quiet && press_quiet && newer_told && g_unacted == 2 && !strcmp(g_unacted_row, "wkinst:run-once:bbbbbbbb"),
       "gone without its act: never for an act that was done, nor done another way with the same bytes - a row that gave way "
       "to other bytes is told");
    reset();
    pl_defer_add("pkg-mutant-shop", "handover", SHA_A, "", "", 0, T0, 0, 1);
    pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0, 0, 0);
    snprintf(g_slot_sha, sizeof(g_slot_sha), "%s", SHA_B);
    pl_defer_drop_stem("pkg-mutant-shop"); pl_defer_drop_stem("switchlauncher");
    ok(rows() == 0 && g_unacted == 0, "gone without its act: our hand-over's row and a pack's are not a slot copy's");

    /* a newer delivery replaces a row whose act still runs: the new row waits for that act and its own minute */
    reset();
    pl_defer_add("shadowmountplus", "restart", SHA_A, "", "", 0, T0, 0, 0);
    tick_at(1, 0, 0, T0 + 1000);
    g_hold_act = 1;
    tick_at(1, 0, 0, T0 + 61000);
    g_hold_act = 0;
    long long old_at = at_of("shadowmountplus");
    pl_defer_add("shadowmountplus", "restart", SHA_B, "", "", 0, T0 + 62000, 0, 0);
    snprintf(g_slot_sha, sizeof(g_slot_sha), "%s", SHA_B);
    int s0 = g_starts;
    tick_at(1, 0, 0, T0 + 63000);
    int waits_for_act = g_starts == s0 && row_acting("shadowmountplus") == 1;
    pl_defer_settle("shadowmountplus", old_at, PL_DEFER_DONE);   /* the old act ends */
    int kept_new = rows() == 1 && row_acting("shadowmountplus") == 0 && at_of("shadowmountplus") == T0 + 62000;
    tick_at(1, 0, 0, T0 + 64000);
    tick_at(1, 0, 0, T0 + 124000);
    ok(waits_for_act && kept_new && g_starts == s0 + 1,
       "D6: a newer delivery replacing a row whose act still runs waits for that act to end, then its own minute");

    /* ================= 4.0.0: the fourth action, `pack` (CONTRACT D6 + E7.12) ================= */
    /* a pack row: its zip, the zip's sha and the pack_dir map; a game holds it back like a restart */
    reset();
    ok(pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0, 0, 0) == 0 && rows() == 1 &&
       !strcmp(g_defer[0].spec, PACK_SPEC) && !strcmp(path_of("switchlauncher"), "/p/a.zip"),
       "D6: a pack row keeps its zip, the zip's sha and its pack_dir map");
    ok(pl_defer_add_ex("jbpack", "pack", SHA_A, "/p/j.zip", "", PACK_SPEC, 0, T0, 1, 0) == -1 && rows() == 1,
       "D6: ...and a jailbreak-layer stem gets no pack row either");
    tick_at(1, 1, 0, T0 + 1000);
    tick_at(1, 1, 0, T0 + 121000);
    int pack_waits = g_runs == 0 && rows() == 1 && g_nrel == 0;
    tick_at(1, 0, 0, T0 + 122000);
    tick_at(1, 0, 0, T0 + 122000 + 59000);
    int pack_not_yet = g_runs == 0;
    tick_at(1, 0, 0, T0 + 122000 + 60000);
    ok(pack_waits && pack_not_yet && g_runs == 1 && !strcmp(g_ran, "switchlauncher:pack") && rows() == 0 &&
       released("/p/a.zip") == 1,
       "D6: a pack row waits while the app runs, acts a minute after it closed, once - and its zip goes with the row");
    tick_at(1, 0, 0, T0 + 200000);
    ok(g_runs == 1 && released("/p/a.zip") == 1, "D6: ...exactly once");
    /* (a) for a pack is THE ZIP's bytes: changed -> dropped, its zip released */
    reset();
    pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0, 0, 0);
    snprintf(g_slot_sha, sizeof(g_slot_sha), "%s", SHA_B);
    tick_at(1, 0, 0, T0 + 1000);
    ok(rows() == 0 && g_runs == 0 && released("/p/a.zip") == 1 && strstr(g_log, "is not the one it was made for"),
       "D6: the zip's bytes changed since - the row is dropped (said), nothing done, the zip released");
    /* a zip still being hashed is "wait", never "changed" */
    reset();
    pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0, 0, 0);
    g_slot_pending = 1;
    tick_at(1, 0, 0, T0 + 1000);
    tick_at(1, 0, 0, T0 + 70000);
    int pend_kept = rows() == 1 && g_runs == 0 && g_nrel == 0 && clear_of("switchlauncher") == 0;
    g_slot_pending = 0;
    tick_at(1, 0, 0, T0 + 71000);
    tick_at(1, 0, 0, T0 + 131000);
    ok(pend_kept && g_runs == 1 && rows() == 0,
       "D6: a zip still being hashed waits - its row kept, never dropped - and acts once its sha is known");
    /* the newest wins: the older zip goes; the same zip again is kept */
    reset();
    pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0, 0, 0);
    pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0 + 5, 0, 0);
    int same_kept = g_nrel == 0;
    pl_defer_add_ex("switchlauncher", "pack", SHA_B, "/p/b.zip", "", PACK_SPEC, 0, T0 + 10, 0, 0);
    ok(same_kept && rows() == 1 && !strcmp(path_of("switchlauncher"), "/p/b.zip") && released("/p/a.zip") == 1 &&
       released("/p/b.zip") == 0,
       "D6: one row per item - a newer download's row replaces the waiting one, and the older zip goes (the same zip stays)");
    /* six hours */
    reset();
    pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0, 0, 0);
    tick_at(1, 1, 0, T0 + 6LL * 3600 * 1000);
    ok(rows() == 0 && released("/p/a.zip") == 1 && strstr(g_log, "waited six hours"),
       "D6: a pack row six hours old is dropped (said), its zip with it");
    /* done another way: a waiting row's zip goes; an acting one's stays with its act */
    reset();
    pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0, 0, 0);
    pl_defer_drop_stem("switchlauncher");
    ok(rows() == 0 && released("/p/a.zip") == 1, "D6: a waiting pack row done another way goes, its zip with it");
    /* three tries that did not start: dropped, released; the lane taken: kept, not released */
    reset();
    pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0, 0, 0);
    rcs(PL_DEFER_AGAIN, PL_DEFER_FAIL, PL_DEFER_FAIL);
    tick_at(1, 0, 0, T0 + 1000); tick_at(1, 0, 0, T0 + 61000);
    int again_keeps = rows() == 1 && g_nrel == 0;
    rcs(PL_DEFER_FAIL, PL_DEFER_FAIL, PL_DEFER_FAIL);
    long long tp = T0 + 62000;
    for (int k = 0; k < 3; k++) { tick_at(1, 0, 0, tp); tick_at(1, 0, 0, tp + 60000); tp += 61000; }
    ok(again_keeps && rows() == 0 && released("/p/a.zip") == 1 && strstr(g_log, "did not start in 3 tries"),
       "D6: the lane taken keeps the row and its zip; three tries that did not start drop the row, and release the zip");
    /* an act whose worker could not even be made, three times: the tick drops the row - and releases its zip */
    reset();
    pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0, 0, 0);
    g_start_fail = 1;
    long long ts = T0 + 1000;
    for (int k = 0; k < 3; k++) { tick_at(1, 0, 0, ts); tick_at(1, 0, 0, ts + 60000); ts += 61000; }
    g_start_fail = 0;
    ok(rows() == 0 && released("/p/a.zip") == 1 && g_runs == 0,
       "D6: a pack act whose worker could not be started three times drops its row (the tick) - and the zip with it");
    /* a newer row replacing an ACTING one: the older zip is not touched under its act - it goes when the act ends */
    reset();
    pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0, 0, 0);
    tick_at(1, 0, 0, T0 + 1000);
    g_hold_act = 1;
    tick_at(1, 0, 0, T0 + 61000);
    g_hold_act = 0;
    pl_defer_t old_row = g_defer[0];
    pl_defer_add_ex("switchlauncher", "pack", SHA_B, "/p/b.zip", "", PACK_SPEC, 0, T0 + 62000, 0, 0);
    int spared = g_nrel == 0;
    snprintf(g_slot_sha, sizeof(g_slot_sha), "%s", SHA_B);
    facts(1, 0, 0, T0 + 63000);
    rcs(PL_DEFER_DONE, -1, -1);
    (void)pl_defer_act(&old_row);                 /* the old act ends now */
    ok(spared && released("/p/a.zip") == 1 && released("/p/b.zip") == 0 && rows() == 1 &&
       !strcmp(path_of("switchlauncher"), "/p/b.zip"),
       "D6: a newer row over a pack whose act still runs leaves that zip to the act - released when it ends, the new one kept");
    /* our hand-over waits for a pack row too: the new process would start with an empty table */
    reset();
    pl_defer_add_ex("switchlauncher", "pack", SHA_A, "/p/a.zip", "", PACK_SPEC, 0, T0, 0, 0);
    pl_defer_add("pkg-mutant-shop", "handover", SHA_A, "", "", 0, T0, 0, 1);
    tick_at(1, 1, 0, T0 + 1000); tick_at(1, 1, 0, T0 + 61000);
    ok(g_runs == 0 && rows() == 2, "D6: our hand-over waits while a pack waits for its app to close");

    /* ---- the game read itself (running_bigapp_get, lifted): its 3 s memory, and the fresh look (M1) ---- */
    {
        char gm[24];
        g_tid[0] = 0; g_clock = 100000;
        running_bigapp_cached(gm, sizeof(gm));
        int c0 = g_sce_calls;
        snprintf(g_tid, sizeof(g_tid), "PPSA01234");      /* a game starts */
        g_clock = 101000;
        running_bigapp_cached(gm, sizeof(gm));
        int memo = !gm[0] && g_sce_calls == c0;
        running_bigapp_get(gm, sizeof(gm), 1);
        ok(memo && !strcmp(gm, "PPSA01234") && g_sce_calls == c0 + 1,
           "D6 (M1): a game started a second ago - the 3 s memory does not see it, the fresh look does");
        g_tid[0] = 0;
    }

    /* ---- the power-state decode (pl_power_working, lifted): only WORKING, read, with no shutdown (F8) ---- */
    {
        struct { int opened, have0, have1; unsigned long long v0, v1; int want; const char *what; } P[] = {
            { 0, 1, 1, PWR_ST_WORKING, 0, 0, "flags this console would not open" },
            { 1, 0, 0, 0, 0, 0, "flags not read yet" },
            { 1, 1, 1, PWR_ST_SUSPEND, 0, 0, "SUSPEND" },
            { 1, 1, 1, PWR_ST_STANDBY, 0, 0, "STANDBY" },
            { 1, 1, 1, PWR_ST_SHUTDOWN, 0, 0, "SHUTDOWN" },
            { 1, 1, 1, PWR_ST_WORKING, PWR_SHELLUI_SHUTDOWN, 0, "WORKING while ShellUI shuts down" },
            { 1, 1, 1, PWR_ST_WORKING | (3ULL << 32), 0, 1, "WORKING (a trigger in the high bits)" },
            { 1, 1, 0, PWR_ST_WORKING, PWR_SHELLUI_SHUTDOWN, 1, "WORKING, ShellUI's flag not read" },
        };
        int good = 1;
        for (size_t i = 0; i < sizeof(P) / sizeof(P[0]); i++) {
            g_pwr_opened = P[i].opened; g_pwr_have[0] = P[i].have0; g_pwr_have[1] = P[i].have1;
            g_pwr_val[0] = P[i].v0; g_pwr_val[1] = P[i].v1;
            if (pl_power_working() != P[i].want) { good = 0; printf("  (power: %s -> %d)\n", P[i].what, pl_power_working()); }
        }
        ok(good, "D4.4/D6 (F8): the console is awake only when its flags were read and say WORKING with no shutdown - "
                 "unknown, SUSPEND, STANDBY, SHUTDOWN and a ShellUI shutdown are not awake");
    }
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

AUTOSTART_DRIVER = r'''
static int listen_any(int *port) {
    int ls = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    struct sockaddr_in a; memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001);
    bind(ls, (struct sockaddr *)&a, sizeof(a)); listen(ls, 16);
    socklen_t al = sizeof(a); getsockname(ls, (struct sockaddr *)&a, &al);
    *port = ntohs(a.sin_port);
    return ls;
}
/* Kraken Mount's HTTP service, counting every connection and every GET line */
static volatile int g_http_conns, g_http_gets;
static void *http_thread(void *arg) {
    int ls = *(int *)arg;
    for (;;) {
        int c = accept(ls, NULL, NULL);
        if (c < 0) continue;
        g_http_conns++;
        char req[600]; size_t got = 0; ssize_t r;
        struct timeval tv = { 1, 0 };
        setsockopt(c, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
        while ((r = read(c, req + got, sizeof(req) - 1 - got)) > 0) { got += (size_t)r; req[got] = 0; if (strstr(req, "\r\n\r\n")) break; }
        req[got] = 0;
        if (!strncmp(req, "GET / HTTP/1.0\r\n", 16)) {
            g_http_gets++;
            static const char A[] = "HTTP/1.0 200 OK\r\nContent-Length: 6\r\n\r\nkraken";
            write_all(c, A, sizeof(A) - 1);
        }
        close(c);
    }
    return NULL;
}
int main(void) {
    signal(SIGPIPE, SIG_IGN);
    char p[900];
    const char *hx[5] = { HEX_B_SMP, HEX_B_FTP, HEX_B_INST, HEX_B_KST, HEX_B_P4M };
    static const char *NM[5] = { "shadowmount", "ftpsrv", "pms-installer", "kstuff", "ps4mount" };
    static const char *FN[5] = { "shadowmountplus.elf", "ftpsrv.elf", "pms-installer.elf", "kstuff.elf", "ps4mount.elf" };
    static const int PORT[5] = { 10101, 2121, 0, 0, 8770 }, AUTO[5] = { 1, 1, 0, 0, 0 };
    for (int i = 0; i < 5; i++) {
        size_t n = unhex(hx[i], g_blob[i]);
        PAYLOAD_BUNDLE[i].name = NM[i]; PAYLOAD_BUNDLE[i].filename = FN[i];
        PAYLOAD_BUNDLE[i].port = PORT[i]; PAYLOAD_BUNDLE[i].autostart = AUTO[i]; PAYLOAD_BUNDLE[i].udp = 0;
        PAYLOAD_BUNDLE[i].data = g_blob[i]; PAYLOAD_BUNDLE[i].end = g_blob[i] + n;
    }
    mkdirs(PB_DIR); mkdirs(TAKEN_DIR);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local", ROOTDIR); mkdirs(p);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/.layout", ROOTDIR); put(p, "2\n");
    static int lpm, lhttp;
    int hport = 0;
    lpm = listen_any(&g_pm_port);
    lhttp = listen_any(&hport);
    { pthread_t t; pthread_create(&t, NULL, pm_thread, &lpm); pthread_detach(t); }
    { pthread_t t; pthread_create(&t, NULL, http_thread, &lhttp); pthread_detach(t); }
    char al[900]; snprintf(al, sizeof(al), "%s/data/pldmgr/autoload.txt", ROOTDIR);

    /* (a) Kraken Mount answers on its port: ShadowMountPlus is not started */
    proc_clear(); pm_flush(); g_ports_open[0] = 0; g_autostart_off = 0;
    PAYLOAD_PORTS[2].port = hport;
    g_lastload[0] = 0; g_pb_log[0] = 0;
    g_ports_open[0] = SMP_API_PORT;                  /* ...and ShadowMountPlus's API port, as the real one does */
    g_nprobed = 0;
    int c0 = g_http_conns, gt0 = g_http_gets;
    payload_bootstrap(NULL);
    int touched = 0;
    for (int i = 0; i < g_nprobed; i++) if (g_probed[i] == SMP_API_PORT) touched = 1;
    g_ports_open[0] = 0;
    ok(!strstr(g_lastload, "shadowmountplus") && has(g_pb_log, "shadowmount=skipped(kraken-mount-owns-mounting)"),
       "E7.7: autostart does not start ShadowMountPlus while Kraken Mount answers its port - the boot log says kraken-mount-owns-mounting");
    ok(g_http_conns > c0 && g_http_conns - c0 == g_http_gets - gt0,
       "E7.7/S31: Kraken was asked with ONE HTTP read per connection - never a bare connect-and-close");
    ok(!touched, "E7.7/S31: ...and 10101, which Kraken answers as well, was not connected to by the whole boot");
    ok(has(g_pb_log, "ftpsrv="), "E7.7: ...the rest of the boot goes on");
    /* (b) Kraken Mount in Payload Manager's autoload: it starts in a moment, so ShadowMountPlus is not */
    PAYLOAD_PORTS[2].port = 0;
    proc_clear(); pm_flush();
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kraken-mount", ROOTDIR); mkdirs(p);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kraken-mount/meta.json", ROOTDIR);
    put(p, "{\"schema\": 2, \"kind\": \"local\", \"filename\": \"kraken-mount.elf\"}");
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kraken-mount/kraken-mount.elf", ROOTDIR); put_hex(p, HEX_KRAKEN);
    put(al, "!3000\nlocal/kraken-mount\n");
    g_lastload[0] = 0; g_pb_log[0] = 0;
    payload_bootstrap(NULL);
    ok(!strstr(g_lastload, "shadowmountplus") && has(g_pb_log, "shadowmount=skipped(kraken-mount-owns-mounting)"),
       "E7.7: ...nor while Kraken Mount is in Payload Manager's autoload");
    /* (b2) ...from a Payload Manager repository, the way its own instructions install it: the line is
       "repo/<id>@<hash>", and no slot of its own is in the list */
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/repo/kraken-mount@1a2b3c4d", ROOTDIR); mkdirs(p);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/repo/kraken-mount@1a2b3c4d/meta.json", ROOTDIR);
    put(p, "{\"schema\": 2, \"kind\": \"repo\", \"filename\": \"kraken-mount.elf\", \"version\": \"v0.4.4\"}");
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/repo/kraken-mount@1a2b3c4d/kraken-mount.elf", ROOTDIR); put_hex(p, HEX_KRAKEN);
    put(al, "!3000\nrepo/kraken-mount@1a2b3c4d\n");
    proc_clear(); pm_flush();
    g_lastload[0] = 0; g_pb_log[0] = 0;
    payload_bootstrap(NULL);
    ok(!strstr(g_lastload, "shadowmountplus") && has(g_pb_log, "shadowmount=skipped(kraken-mount-owns-mounting)"),
       "E7.7: ...nor while a repository copy of Kraken Mount is in it");
    /* (c) neither: ShadowMountPlus starts as it always did */
    put(al, "!3000\nlocal/nanodns\n");
    proc_clear(); pm_flush();
    int loads0 = g_loads;
    g_pb_log[0] = 0;
    payload_bootstrap(NULL);
    ok(g_loads > loads0 && !has(g_pb_log, "owns-mounting") && has(g_pb_log, "shadowmount=started"),
       "E7.7: with neither, ShadowMountPlus is started at boot as before");
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


def w3b_programs():
    """The deferred table and policy chars (one pure program) and the boot's autostart beside Kraken
    Mount (tools/test_pldmgr_c.py's payload-facts program). (fails, summary lines)."""
    import test_pldmgr_c as T                                   # noqa: E402
    fails, summary = [], []
    if not shutil.which("wsl"):
        return [], ["deferred table / autostart: SKIP - no WSL here"]
    text = io.open(SERVER_C, encoding="utf-8", errors="replace").read()
    lines = text.split("\n")
    region = T.region(lines, DEFER_FIRST, DEFER_LAST)
    if region is None:
        return ["the deferred table's region was not found in server.c"], []
    funcs = []
    for fn in DEFER_FUNCS:
        t = defn(lines, fn)
        if t is None:
            return ["%s was not found in server.c" % fn], []
        funcs.append(t)
    # the table lives in memory only - a reboot clears it: nothing of it opens or writes a file
    for fn, t in zip(DEFER_FUNCS, funcs):
        code = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
        if re.search(r"\b(open|fopen|write|rename|unlink|mkdir)\s*\(", code):
            fails.append("D6: %s touches a file - the deferred table is memory only, cleared by a reboot" % fn)
    # the listing only reads: GET /api/payloads/deferred never writes a row nor the count
    for fn in ("pl_defer_json", "pl_route_deferred"):
        code = re.sub(r"/\*.*?\*/", "", defn(lines, fn) or "", flags=re.S)
        if not code or re.search(r"g_defer_n\s*(=[^=]|\+\+|--|[-+]=)|(\+\+|--)\s*g_defer_n|g_defer\s*\[[^\]]*\]\s*(\.\w+\s*)?=[^=]|"
                                 r"\bpl_defer_(add|drop_if|drop_stem|settle|set_clear|mark_acting)\s*\(", code):
            fails.append("D6: %s must only read the table (GET /api/payloads/deferred changes nothing - R14)" % fn)
    # THE WIRING the programs below cannot see: the watcher's tick runs the table (every 5 s), the read-only
    # route lists it and stays out of route_changes_state, and /api/helpers says which mounter runs (E7.7)
    nc = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    rw = re.sub(r"/\*.*?\*/", "", defn(lines, "rest_watchdog") or "", flags=re.S)
    if not re.search(r"if \(prev_mono - defer_mono >= 5\) \{\s*defer_mono = prev_mono;\s*pl_defer_tick\(\);\s*\}", rw):
        fails.append("D6: the existing watcher (rest_watchdog) must run pl_defer_tick() every 5 s")
    # ...AFTER its wake check, so no tick runs on a wake the watcher has not seen yet
    i_wake, i_tick = rw.find("g_last_resume_ms = now_ms_local();"), rw.find("pl_defer_tick();")
    if not (0 <= i_wake < i_tick):
        fails.append("D6: rest_watchdog must tick the deferred table AFTER it has looked for a wake (F3)")
    # the facts' game read passes `fresh` through: the act's look is never the 3 s memory
    rf = re.sub(r"/\*.*?\*/", "", defn(lines, "pl_defer_read_facts") or "", flags=re.S)
    if "running_bigapp_get(game, sizeof(game), fresh);" not in rf or "f->woke = g_last_resume_ms;" not in rf or \
            "f->lane = g_rs_busy;" not in rf:
        fails.append("D6: pl_defer_read_facts must ask the game with its `fresh` (M1), and read the restart lane and "
                     "the last wake (F1, F3)")
    if not re.search(r'if \(!strcmp\(path, "/api/payloads/deferred"\)\) \{\s*pl_route_deferred\(fd\);\s*return;', nc):
        fails.append("D6: GET /api/payloads/deferred must answer with pl_route_deferred")
    rcs = re.sub(r"/\*.*?\*/", "", defn(lines, "route_changes_state") or "", flags=re.S)
    if '"/api/payloads/deferred"' in rcs or "/api/payloads/deferred" in rcs:
        fails.append("D6: /api/payloads/deferred is read-only - it is not in route_changes_state")
    hp = nc.split('if (!strcmp(path, "/api/helpers")) {', 1)
    hp = hp[1].split("return;", 1)[0] if len(hp) == 2 else ""
    if ("pl_mounter(mounter, sizeof(mounter), &smp_up, &kr_up);" not in hp or '\\"mounter\\":\\"%s\\"' not in hp or
            "(smp_up || kr_up) ? \"true\" : \"false\"" not in hp):
        fails.append("E7.7: /api/helpers must say which mounter runs (pl_mounter) and keep shadowmount true for either")
    # 4.0.0 Kraken Mount answers ShadowMountPlus's API port too, so ONE function connects there - the one that
    # asks Kraken first. The health answer, the source list, the panel and the boot all ask it, or pl_mounter.
    smp_asks = re.findall(r"\bport_(?:open|busy)\(\s*(?:SMP_API_PORT|10101)\s*\)", nc)
    sp = re.sub(r"/\*.*?\*/", "", defn(lines, "pl_smp_port_up") or "", flags=re.S)
    if len(smp_asks) != 1 or "port_busy(SMP_API_PORT)" not in sp:
        fails.append("E7.7: only pl_smp_port_up may connect to ShadowMountPlus's API port, after it has asked Kraken "
                     "Mount - %d place(s) in server.c do" % len(smp_asks))
    # 4.0.0 the boot's own start reads the process list now, not the panel's memo of it: Payload Manager's autoload
    # runs at the same time
    pbs = re.sub(r"/\*.*?\*/", "", defn(lines, "payload_bootstrap") or "", flags=re.S)
    if "int already = pm_running_ex(e->filename, 1) || port_busy(port);" not in pbs:
        fails.append("B4.5: payload_bootstrap must ask Payload Manager's list NOW before it starts a payload "
                     "(pm_running_ex(..., 1)) - a list from a second ago starts a second copy beside its autoload's")
    helpers = T.DRIVER2.split(T.HELPERS_END7)
    work = tempfile.mkdtemp(prefix="pms-keep-w3b-")
    try:
        # the headers of THIS run (PMS_KEEP_SHARED points a perturbation run at an edited copy): beside
        # the program, where #include "..." looks first
        for h in ("pms_keep.h", "pms_note.h"):
            shutil.copyfile(os.path.join(SHARED, h), os.path.join(work, h))
        # the game read (M1) and the power decode (F8) lifted beside the table
        bigapp = []
        for fn in ("running_bigapp_get", "running_bigapp_cached", "pl_power_working"):
            t = defn(lines, fn)
            if t is None:
                return fails + ["%s was not found in server.c" % fn], []
            bigapp.append(t)
        pwrdef = []
        for d in POWER_DEFINES:
            m = re.search(r"^#define %s\s+[^\n]+$" % d, text, flags=re.M)
            if not m:
                return fails + ["#define %s was not found in server.c" % d], []
            pwrdef.append(m.group(0))
        prog = (DEFER_PROGRAM.replace("@@REGION@@", region).replace("@@FUNCS@@", "\n\n".join(funcs))
                .replace("@@BIGAPP@@", bigapp[0] + "\n\n" + bigapp[1]).replace("@@PWRDEF@@", "\n".join(pwrdef))
                .replace("@@POWER@@", bigapp[2]))
        rc, out = T.run_c(work, "defer.c", prog, work)
        last = out.splitlines()[-1] if out else ""
        if rc != 0 or "0 failure(s)" not in last:
            fails.append("the deferred table and the policy chars:\n    " + out[-3000:].replace("\n", "\n    "))
        summary.append("D6 deferred table and the 'o'/'u' policy chars: " + last)
        # the payload-facts program for the autostart part - read after the table's own program has run, so a
        # source the facts program cannot lift still has its table rule tested
        body2, why = T.program2(text, lines)
        if body2 is None:
            return fails + ["the payload facts program: " + why], summary
        root = os.path.join(work, "root")
        os.makedirs(os.path.join(root, "data"))
        rc2, out2 = T.run_c(work, "auto.c", T.PRELUDE + T.prelude2() + "\n" + body2 + "\n" + helpers[0] +
                            AUTOSTART_DRIVER, root)
        last2 = out2.splitlines()[-1] if out2 else ""
        if rc2 != 0 or "0 failure(s)" not in last2:
            fails.append("the boot's autostart beside Kraken Mount (E7.7):\n    " + out2[-3000:].replace("\n", "\n    "))
        summary.append("E7.7 autostart beside Kraken Mount: " + last2)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return fails, summary


def console_compile():
    """Both headers through the PS5 and the PS4 toolchains, into /tmp only."""
    if not shutil.which("wsl"):
        print("  consoles: SKIP - no WSL here, the console toolchains were not tried")
        return []
    work = tempfile.mkdtemp(prefix="pms-keep-tc-")
    try:
        io.open(os.path.join(work, "bare.c"), "w", encoding="utf-8", newline="\n").write(TU_BARE)
        io.open(os.path.join(work, "use.c"), "w", encoding="utf-8", newline="\n").write(TU_USE)
        script = r'''
export LD_LIBRARY_PATH="$HOME/clang18/usr/lib/llvm-18/lib:$HOME/clang18/usr/lib/x86_64-linux-gnu"
export PATH="$HOME/bin:$PATH"
for pair in "PS5:$HOME/sdk/ps5-payload-sdk/bin/prospero-clang" "PS4:$HOME/sdk/ps4-payload-sdk/bin/orbis-clang"; do
  name="${pair%%:*}"; cc="${pair#*:}"
  if [ ! -x "$cc" ]; then echo "$name: MISSING"; continue; fi
  ok=1
  for tu in bare use; do
    o="/tmp/pms-keep-$name-$tu-$$.o"
    if ! "$cc" -Wall -Wextra -Werror -I"SHARED" -c "WORK/$tu.c" -o "$o" > "/tmp/pms-keep-$$.log" 2>&1; then
      ok=0; echo "$name: FAIL $tu"; sed -n 1,30p "/tmp/pms-keep-$$.log"
    fi
    rm -f "$o"
  done
  rm -f "/tmp/pms-keep-$$.log"
  [ "$ok" = 1 ] && echo "$name: OK"
done
'''.replace("SHARED", wsl_path(SHARED)).replace("WORK", wsl_path(work))
        r = subprocess.run(["wsl", "-e", "bash", "-lc", script], capture_output=True, timeout=300)
        out = r.stdout.decode("utf-8", "replace").strip()
        fails = []
        for line in out.splitlines():
            if line.endswith(": OK"):
                print("  consoles: %s toolchain compiles both headers (-Wall -Wextra -Werror)" % line[:3])
            elif line.endswith(": MISSING"):
                print("  consoles: SKIP %s - its SDK is not in WSL" % line[:3])
            elif ": FAIL" in line:
                fails.append("console toolchain: " + line)
            else:
                print("    " + line)
        if not out:
            fails.append("console toolchain: no answer from WSL: %s"
                         % r.stderr.decode("utf-8", "replace")[:300])
        return fails
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
