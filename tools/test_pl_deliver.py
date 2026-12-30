# -*- coding: utf-8 -*-
"""The update pipeline on the PC lane, driven offline with stand-in consoles (CONTRACT G2.8).

    python tools/test_pl_deliver.py

WHAT IT HOLDS:
  * E1/C1 - a delivery that names the PS4 by its console's own id reaches _install with the PS4's
    FLEET id, while the PS5 is the console that is awake (the fallback would have picked it);
  * C2 step 3 - two windows pressing Update together make ONE download row (Queue.add_or_join),
    and the second press for another console joins it; `then` None / a 3.99.4 dict / a join are
    normalised as C2 says, and a row that has started its last delivery takes no more;
  * a Cancel between two targets skips the rest, by name; a Retry replays only the consoles whose
    delivery did not finish;
  * C2 step 0 - with deliver:1 neither Get nor Update calls _place_ours or _pl_partner_fetches;
  * B2 - the facts recorded when an install is queued are what _finished_installing writes as the
    console's TAKEN note, even after this PC's copy changed;
  * CONTRACT 0.4 item 1 - a package delivery sends `reinstall` only when the console's copy is
    PROVEN another build at the same APP_VER (the update_rows_cases.json expect_deliver rows), and
    _install's reinstall skips the "already installed" refusal and nothing else;
  * and, from the second pass, one named check for each behaviour a perturbation could otherwise
    change unseen: the download row's own steps (unpack, extras with sizes), a restart left out
    and why, the record step at the install's verdict, the jailbreak and downgrade questions,
    Run of a running payload, Send with its record on every console, the Restart press, E3, A9,
    E6, ?sig=, a console that never answered, the Updates row's pending, a silent console's old
    keys, ours' staged_how, E1 on a press, a helper's own tag, partial rows' Retry;
  * and, from the third pass (CONTRACT 0.6, the G4 trace): the drawer's pending row on both legs,
    a failed restart's own sentence on all three paths, the download step's own sentence, a
    second press joining the install under way (never force), the real space check of a folder
    copy and the console's own root, one Data files step, a renamed offer's copy, partners judged
    against the release, the needs sentence in the row, the verdict's refresh and the taken
    route, two copies of one title, and the mirror's refresh, outcome, dismiss and stale ✕;
  * and, from that run's own check: the cores still judged when the front end is refused (or
    left, saying why, when it was not taken), a restart the console declined saying wait on the
    delivery path too, the pending row with no digest, a folder copy charged its whole size, the
    carried browser's delivering Get, an early verdict read by every row that joined it, a missed
    read that keeps the mirror row, and what is never joined (the other console, a row that puts
    nothing on the console, two deliveries at once);
  * and, from the integration review: C6 judges only our PS4 build, by its name (the PS5's build
    in GoldHEN's folder never stops this PC leaving its PS4 ELF there), GoldHEN's primary rule on
    the PC side is the PS4's own, and E7's answer carries each asset's api_url.

  * and, from 4.0.0 (CONTRACT D1, D2, C0.2): an Update never asks a second time - the
    jailbreak layer is queued at once and only staged, a console that runs a newer build is skipped
    saying so while the next console is delivered, a package at the same APP_VER is installed once
    more with the narrow reinstall; project identity on the PC lane (a stem two catalogue projects
    share: refused at the press before any download, at the delivery before anything is written,
    the console's own 409 read as the second side, and the Updates row of the other project offers
    nothing); and test mode - the companion's own files beside the test's config, the library
    root computed from the system drive with no default folder, nothing adopted, every folder
    writer asking guard_write first, no console changed by a test companion, and the boot line H13
    reads.

  * and, for a 3.99.5 console beside a 4.0.0 PC: it is never told which release the bytes of a stem two
    projects share are - not by teaching, not by a delivery's tag or record - because it would rank
    them across projects; its kstuff rows read the record their press reads; it is asked the rest of
    the stems it did not read; and a Restart is left to a console only where that console will do it,
    a game's payload restarted by its own tile alone. No tile's Run or Send starts a payload whose stem
    two projects share while anything runs under that name.

  * and, as a review found them:
    a TILE's Send/Run of a family payload is refused on its first press before anything is
    written, applied or started (3.99.5, 4.0.0 and older consoles; a console that does not answer
    gets nothing), its second press (replace_other=1) goes through the console's marked apply with
    replace_other and never over the file API, the console's own 409 comes back in the page's
    shape, and a console copy that is not proven this project's is never started; the tile's
    jailbreak ask; a test-mode companion sweeps no network, opens no window and starts no tray
    (a child under a recording audit hook); a copy from another PC never lands in a real folder in
    test mode; the exe's own update refused in test mode by every route; and the R6 voice ratchet.

  * and, as a second review found them: the server's D2 slot
    refusal is payload_engine.slot_refusal's on every D2 case, with no copy of the rule of its own;
    and a family Run whose console load is refused (the consoles' O1 409 - a stale con block) comes
    back in the shape the page asks its question on, on the PS5 and on the PS4's load after an
    apply, while a stem one project uses still asks console_load as before.

  * and, from 4.0.0 (CONTRACT D3-D7, E5, E7.6, E7.7, E7.11, E7.12, F2, F6, H24): one press
    finishes an Update - a restart a game or a transfer holds back is the console's own to do (one
    marked apply with defer=1, never with pc_busy), and one this PC's own transfer holds back is a
    pending action here; an installer is run once by the console; Payload Manager goes through the
    console's apply and is never loaded through itself; our own build hands over when the console is
    idle (switched off in the source until the gates set it); the pending actions are sixteen at most,
    the newest per console and item, off in test mode and never waited for inside the queue's worker; a
    data pack goes to the console's pack folder and its marked apply; a conflicting payload and a refused
    load say so in words; a re-published tag and a tag with no number in the Updates rows; a payload's
    own data files are sent before it starts; the RArch cores' "failed (0 bytes)" reproduced with its
    cause; the log lines; the sentences of restart_cases.json; the request origin's own names; the add
    route's refusals; the one name order; an older copy of an item is no tile; the jailbreak question's
    own sentence; and the marker that files LeonidaLoader by itself.
    Every console answer there is the 4.0.0 one of CONTRACT G1 (caps, pm_self, rid, deferred).

  * and, from 4.0.2 (t_fw_*): the PC's own lanes follow the console's firmware - its own answer's, or a 4.0.1 shop's
    /api/health read in this boot, never config.json's (and /api/consoles says which, fw_fresh); the PC's send,
    delivery, Get and tile send Kstuff-NG's build made for that firmware, refuse a build for another one in the
    page's four sentences, and send nothing of the jailbreak layer to a console that has not said its firmware; a
    variant's tag is taught to a console on that firmware alone. A tile's Run judges the copy that will start (t_fw_tile_run),
    and a console's own refusal of its copy is said. AT 13.60 AND BELOW nothing 4.0.1 sent is refused - only a build made
    for newer firmware only (payloads.FW_401). Every console these suites make says 13.60 (or a PS4's 13.52) -
    api2_answer - so every older check here is also the proof that 13.60 and below is 4.0.1's.

  * and, from 4.0.4 (t_p1_*): a delivery never sends a tag with other bytes - a press for one release's sha256 sends the
    live row that IS those bytes (of this item's project), or this PC's copy under its own name, never under the press's
    tag; and deploy_payload, whoever calls it, sends the release known-versions proves the bytes to be (P1's backstop).
    The press is checked with the body the queue's fetch lane really makes; only a name that ranks against the tag
    contradicts it; and the row a press's sha256 turns a delivery into is judged by the firmware gate like any other
    (t_fw_press_bytes_first).

    python tools/test_pl_deliver.py t_run_once t_pack_lane      runs only the tests named.

No console is contacted: every bridge is a stand-in, every console answer comes from this file,
console_record / the release lanes are replaced, and the queue has no workers. The two child
processes of t_c02_children import the companion (no main(), no server) on a temporary config and a
temporary fake drive; the child of t_o3_test_mode_alone imports it under an audit hook that refuses
every packet to anything but loopback (the documentation addresses it is given included), every
browser window and the tray; nothing in this file writes outside the temporary folder.
"""
# Each check below was perturbed once in companion/server.py (the
# replacement asserted to match exactly once, the suite run, the file restored byte for byte):
# 4.0.4 (P1, a tag never goes with other bytes) - in companion/server.py and companion/payloads.py, the same way:
# (t_p1_tag_goes_with_its_bytes REWRITTEN to the body the fetch lane makes - _run_fetch over the real _payloads_update,
#  the folder changed by the console's turn - and the three lines below run again on it, in memory, each red)
# PERTURBED: _pl_press_bytes never asked -> t_p1_tag_goes_with_its_bytes "P1: a press for the release's bytes delivers the live row that IS those bytes..." + "P1: with no copy of those bytes here, v0.8.4's file goes named as this PC names it..." (the 4.0.1 mislabel: tag=v0.9.1-pre-8736bec with v0.8.4's sha) + the log checks + "P1: ...nor is another project's row..."
# PERTURBED: _pl_press_bytes takes another project's row of the same bytes -> "P1: ...nor is another project's row of the same bytes delivered in its place"
# PERTURBED: _pl_press_bytes keeps the press's tag when no row is those bytes -> "P1: with no copy of those bytes here, v0.8.4's file goes named as this PC names it (v0.8.4)..." + "P1: ...nor is another project's row..."
# PERTURBED: deploy_payload never asks proven_tag -> t_p1_deploy_backstop "P1 backstop: v0.8.4's bytes sent under the release's tag go as v0.8.4..."
# PERTURBED: proven_tag ignores whose project recorded the bytes -> "P1 backstop: ...another project's record of those bytes names nothing here"
# 4.0.4 - each run on a module edited in memory (the text asserted to match once), the named tests run, watched red:
# PERTURBED: (D2) proven_tag contradicts on "cannot tell" again (`same_version(t, kv)` for the rule) -> t_p1_deploy_backstop "P1 backstop: ...a name with no number in it (known-versions' "latest") contradicts no numbered tag..." + "P1 backstop: ...while a name with no number replaces no tag at all..."
# PERTURBED: (D4) _pl_press_bytes asked after the firmware gate again (4.0.4's order; 5 red) -> t_fw_press_bytes_first "fw (D4): a press naming kstuff.elf's bytes for the 14.xx row, to a PS5 on 14.42..." (the 13.60 build went) + "fw (D4): ...and where the row it names is a build made for 1.00-13.60 alone..." + "fw (D4): ...while on 13.60 that very build is what goes..." + the two log checks below
# 4.0.4 - the same way, in memory:
# PERTURBED: (U1) proven_tag symmetric again (`version_cmp(t, kv) not in (1, -1)`) -> t_p1_deploy_backstop "P1 backstop: ...while a tag with no number in it ("latest") gives way to a numbered name..." + "P1 backstop: ...and "nightly" over bytes known-versions calls nightly-2026-12-04..." (D2's check, the v1.0-over-v1.2 control and "latest" over "nightly" stay green)
# PERTURBED: (U2) _pl_press_bytes's old line ("that is kstuff.elf here, and it is what goes") -> t_fw_press_bytes_first "fw (D4): a press naming kstuff.elf's bytes for the 14.xx row..." + "fw: ...and the log says kstuff-14xx.elf goes instead..." + "fw: ...the other way round too..."; t_p1_tag_goes_with_its_bytes "P1: ...and the log says which file went, and why"
# PERTURBED: (U2) no line for fw_copy's switch (4.0.4's code) -> t_fw_press_bytes_first "fw: ...and the log says kstuff-14xx.elf goes instead..." + "fw: ...the other way round too..."
# PERTURBED: (E7c, payloads) LIVE_STEMS_BYTES 400 (the helper left out of the question) -> t_rest_of_the_question "E7.1: the question names every PS5 payload and helper of the catalogue..." (4.0.4's count, worked out of the first question, stayed green on it)
# PERTURBED: (E7c, payloads) LIVE_STEMS_MAX 20 -> "E7.1: the question names every PS5 payload and helper..." + "...and every tile reads running or not running..."
# PERTURBED: (E7c, payloads) live_query_rest asks forty-eight a question -> "E7.1: a 3.99.5 PS5 is asked the rest of the stems, sixteen at a time"
# PERTURBED: the row over a retired project's copy is no update -> t_retired_press "retired: Kstuff-NG's Updates row over kstuff-lite's slot is an ordinary update"
# 4.0.3 - each run on a copy of the module with that one edit, in a process of its own, and watched red:
# PERTURBED: _payloads_list without console_fw_seen and fw_known -> t_fw403_list "fw403: a console that says 14.42 - its tab is drawn for 14.42..."
# PERTURBED: pl_fw_seen without the last good answer's firmware -> t_fw403_list "fw403: ...and one that stops answering keeps the shape of its tab"
# PERTURBED: pl_fw_seen without config.json's -> t_fw403_list "fw403: ...one that says none now: no firmware for a press, its tab drawn for..."
# PERTURBED: the signature without |seen= and |fwk= -> t_fw403_list "fw403: ...and the signature moves when either does"
# PERTURBED: (payloads) fw_upto never read; lifting the system layer's range; lifting it at its own release -> t_fw403_upto, each its own check
# PERTURBED: _pl_remember_download without pl_learner; release_said_for for any item; pl_remember losing the version to a stand-in with no
#   fw_range -> t_fw403_learn "fw403: a download writes down the range its release states of those bytes..."
# 4.0.3 - the same way:
# PERTURBED: the answer sends an empty table as one again -> t_fw403_list "fw403: ...and a table that holds no range is left out"
# PERTURBED: pl_learner writes ranges in a source checkout too -> t_fw403_learn "fw403: ...and a source checkout writes the
#   version alone"
# PERTURBED: pl_said_range writes the statement as it is; ...writes what adds nothing -> t_fw403_learn "fw403: ...the
#   statement ADDED TO the entry's range"
# PERTURBED: (payloads) the statement replaces the entry's range again -> t_fw403_learn "fw403: ftpsrv
#   1.16.3-ng, whose notes say ... sent to the 13.60 PS5 and to 14.50 alike"
# PERTURBED: a missed answer keeps no fw-now row -> t_fw403_now_kept "fw403: a fw-now row stays through an answer that says
#   no firmware"
# PERTURBED: kept rows ignore the firmware they were found on; ...what the list has a row for; ...a held copy -> t_fw403_now_kept
#   "fw403: ...only while the tab is drawn for the firmware it was found on", each
# PERTURBED: a fresh answer never replaces what was kept -> t_fw403_now_kept "fw403: ...and a fresh answer is the word again"
# PERTURBED: (payloads) an item with an age of its own forced by a forced sweep -> t_fw403_sweep_ages "fw403: a forced sweep
#   forces what it holds and asks a hidden item by its own six hours"
# PERTURBED: a forced Check hands the hidden items no age -> t_fw403_sweep_ages "fw403: ...and a forced Check hands the hidden
#   OmniPad its six hours"
# (and the 4.0.3 lines above, run again against this code: red - the answer's console_fw_seen/fw_known line re-aimed at its
#   new text)
# PERTURBED: an apply without replace_other (_pl_over_retired 0) -> t_retired_press "retired: ...with nothing running a Run puts it there and starts it"; t_retired_update "retired: ...and delivered to start at the next boot"
# PERTURBED: a Run over a retired copy ends at what runs; such a press goes the sending way -> t_retired_press "retired: run of Kstuff-NG over a running kstuff-lite"
# PERTURBED: the console's own newer copy not taken; loaded without its apply -> t_retired_press "retired: the console's own newer Kstuff-NG is put in the slot"; "retired: ...and started by the console when none runs"
# PERTURBED: a HEN's Run not asked whether it is loaded; its Send loads it; the console's once-per-boot not read -> t_once_per_boot, each its own check
# PERTURBED: a retired project's file is stored -> t_add_retired "add: a retired project's file is refused, by name"
# PERTURBED: a Run sends this PC's whatever the console has -> t_retired_press "retired: a Run starts the console's own newer Kstuff-NG", t_o2_tile_family "O2: ...and a run of it at the same version starts the console's own copy", "...with none running, Run starts it"
# PERTURBED: the console's own newer one left where it is (_pl_own_up) -> t_retired_press "retired: a Run starts the console's own newer Kstuff-NG ... (over its own older one)"
# PERTURBED: _pl_start_there loads where it should restart -> t_run_and_send "C1: Run of a running payload restarts it", on both consoles
# PERTURBED: item_stem off the file's own name -> t_one_name "one name: a kstuff that runs is the kstuff that runs"; _pl_console_load asks for the file's own name -> "...and the console is asked for the one name"
# PERTURBED: _pl_family_runs says "already loaded" of whatever the record names; loaded_other without its record -> t_whose_is_loaded "whose is loaded: the record of this boot"; the console's `other` not read -> "whose is loaded: the console's own refusal"
# PERTURBED: slot_guard passes an item with no project -> t_unnamed_kstuff "a kstuff nobody can name is asked about before it goes over Kstuff-NG"
# PERTURBED: teach_pairs without may_name -> "D2: a 3.99.5 PS5 is taught what it cannot name, but never the Kstuff-NG in its kstuff slot"
# PERTURBED: may_name looks at the release's file name alone -> "...by the checksum of a release read since, either"
# PERTURBED: may_name looks at where the copies lie alone -> "...nor a copy of a release published as kstuff.elf that lies under another name"
# PERTURBED: may_name without the 4.0.0 pass -> "...a 4.0.0 console, which knows projects, is taught both"
# PERTURBED: _pl_teach hands over no catalogue -> "...by the checksum of a release read since, either"
# PERTURBED: may_name, with no catalogue, allows everything -> "...and with no catalogue to ask"
# PERTURBED: tag_for_console keeps every tag, and each of its four callers sends the tag as it is -> "D2: Kstuff-NG to a 3.99.5 PS5 is delivered by its checksum alone", "D2: Kstuff-NG already there", "D2: a tile's Send of Kstuff-NG", "D2: the press that replaces kstuff-lite"
# PERTURBED: tag_for_console drops kstuff-lite's too -> "D2: kstuff-lite to a 3.99.5 PS5 is delivered with its release"
# PERTURBED: family_named names nothing; gives no version; _console_have_v2 without it -> "D2: a 3.99.5 PS5 with no name for those bytes", "...and Kstuff-NG's is its own, at the version this PC knows"
# PERTURBED: other_project_of asks for an empty `from` -> "D2: a slot copy nobody can name makes both rows slot-unproven, with no button (a 3.99.5 console)"
# PERTURBED: _pl_cst asks once -> "E7.1: a 3.99.5 PS5 is asked the rest of the stems, sixteen at a time"
# PERTURBED: family_named leaves the ran record alone -> "D2: Run of kstuff on a 3.99.5 PS5 - kstuff's own slot, Kstuff-NG running - starts, writes and downloads nothing"
# PERTURBED: _pl_family_runs asks nothing, or asks con.running -> the same for a Run, "D2: Send of kstuff on a 3.99.5 PS5 ... puts it there and starts nothing"
# PERTURBED: _pl_send_deployed starts what it sent all the same -> "D2: Send of kstuff on a 3.99.5 PS5 ... puts it there and starts nothing"
# PERTURBED: a Run is answered after the bytes are there only -> "D2: Run of kstuff ... starts, writes and downloads nothing"
# PERTURBED: stem_runs without the port -> "...a PS4's is its process list and its own port"
# PERTURBED: _pl_run_later leaves to the console what its Update rule would never do -> "D6: a Restart of Kraken Mount under a game waits here"
# PERTURBED: one that takes its own copy's place is stopped as any other -> t_restart_press "C3.2: OmniPad, which takes its own copy's place", t_restart_of_a_staged_one "...with no game its tile starts it again now"
# PERTURBED: _payloads_restart restarts a game's payload for anybody; refuses its tile too -> "D3: a game's payload is not restarted but by its own tile", "...and its tile's own two presses still do it"
# PERTURBED: the jailbreak ask put back at the press -> t_jailbreak_press "queues its download at once - nothing is asked"
# PERTURBED: the queued then body without mode/from -> t_jailbreak_press "each delivery it queues carries the press's mode and from"
# PERTURBED: jailbreak=False in _pl_deliver_payload's update decision -> t_jailbreak_delivery_never_starts (3.99.5 PS5: restart=1 and the worker followed)
# PERTURBED: a delivery does not ask what is newer there -> t_downgrade_guards "D1: a delivery (...) of a tag older than the console's" and t_update_downgrade_row "an Update row skips the console that is newer"
# PERTURBED: a tile's press does not read the pack's own version -> t_pack_lane "E7.12: ...and not over a newer one, which only its folder names"
# PERTURBED: a press on an app does not either -> t_downgrade_guards "T-A1: install of DolphinPS4", "T-A1: seed of DolphinPS4"
# PERTURBED: _run_fetch arms "press again" for an Update row (`_ask = True`) -> t_update_downgrade_row "a question from the delivery of a update row is a refusal"
# PERTURBED: _run_fetch's ebody.setdefault("mode", ...) removed -> t_update_downgrade_row "a delivery that names no mode of its own carries its row's"
# PERTURBED: the same-APP_VER retry skipped -> t_same_appver_retry "is installed once more with reinstall"
# PERTURBED: no identity check at the press (`slot = None`) -> t_project_identity_press "is refused before any download" (the delivery's own check stays green)
# PERTURBED: no identity check at the delivery (the PC's side) -> t_project_identity_deliver "the PC refuses kstuff-lite into an NG slot before writing anything" (the console's side stays green)
# PERTURBED: the console's 409 not read (the console's side) -> t_project_identity_deliver "the console's own refusal of its apply is the second side" (the PC's side stays green)
# PERTURBED: the 409's sentence names no project -> t_project_identity_deliver "the console's own refusal of its apply is the second side"
# PERTURBED: no other-project row in the Updates list (`d2_why = ""`) -> t_updates_other_project "the kstuff row over a Kstuff-NG slot is not an update"
# PERTURBED: the Updates list's console_have not given the family -> t_updates_other_project "a slot copy the console cannot name makes both rows slot-unproven"
# PERTURBED: the tile list's console_facts not given the family -> t_updates_other_project "the tile list's con blocks are given the family"
# PERTURBED: a slot holding these very bytes refused -> t_project_identity_deliver "a slot that already holds these very bytes"
# PERTURBED: OWN_DIR = HERE in test mode -> t_c02_own_files "the log, caches and installed list live beside the test's config"
# PERTURBED: LIBRARY_ROOT the letter literal again -> t_c02_children "a test-mode companion on a fake drive looks there"
# PERTURBED: a default library folder in test mode -> t_c02_own_files "the default config names no library folder"
# PERTURBED: the test-mode gate of _adopt_library_root removed -> t_c02_children (adopted fakeC\Mutant Games and created it)
#   (4.0.0: that gate is gone - _adopt_library_root is pcfolders.ensure_main_tree now (C6); retargeted to
#   pcfolders.main_root without its test-mode branch -> t_c02_children "adopts and creates nothing" RED)
# PERTURBED: load_config without set_guard_config -> t_c02_own_files "load_config hands the guard the config it loaded"
# PERTURBED: save_config without set_guard_config -> t_c02_own_files "every save hands it over again"
# PERTURBED: ensure_library_tree without its guard_write -> t_c02_guard_writers "ensure_library_tree asks first"
# PERTURBED: normalise_pkg_names without its guard_write -> t_c02_guard_writers "the renamer asks first"
# PERTURBED: ensure_all_folders silent about a refused folder -> t_c02_guard_writers "ensure_all_folders logs the refused folder"
# PERTURBED: start_console_autostart ungated -> t_c02_console_alone "in test mode autostart, cheat sync and the self-update start nothing"
# PERTURBED: start_cheat_sync_thread ungated -> t_c02_console_alone (the same check)
# PERTURBED: start_self_update_watch ungated -> t_c02_console_alone (the same check)
# PERTURBED: seed_console_thumbs ungated -> t_c02_console_alone "in test mode no cover is pushed to a console"
# PERTURBED: ps4_start_shop leaves its GoldHEN copy in test mode -> t_c02_console_alone "a hand-over leaves no copy in GoldHEN's folder"
# PERTURBED: the boot line keeps the drive's separator -> t_c02_boot_lines "H13: the installed app's boot line"
# PERTURBED: main() writes no boot line -> t_c02_boot_lines "main() writes the line right after opening the log"
# PERTURBED: no D2 pre-check at the tile (`if not _rep:` -> `if False:`) -> t_o2_tile_family "is refused on the first press"
# PERTURBED: a console that is not answering is not refused for a family -> t_o2_tile_family "to a console that is not answering sends nothing"
# PERTURBED: deploy_payload names Payload Manager's copy by the folder's file first -> t_one_pm_name, is delivered as ps5-linux-loader.elf
# PERTURBED: ps5_payload_dest / ps5_payload_dest_for the same -> t_one_pm_name, an older console's slot is that name's too
# PERTURBED: _pl_replace_other the same -> t_one_pm_name, the second press (replace_other) names the slot's file the same way
# PERTURBED: _pl_replace_other asks nothing of the file -> t_replace_asks_the_file, the second send / run of kstuff ... writes nothing and asks the console nothing
# PERTURBED: payloads.file_refusal does not ask whose file it is [companion/payloads.py] -> t_replace_asks_the_file, ...another project's bytes; "...in the words of every other delivery (another project's bytes)"
# PERTURBED: pl_shown hides nothing, or every archive beside its app; left out of the tiles -> t_archive_being_opened "an archive a download is opening is no second item"
# PERTURBED: an older archive's question answered as a refusal again (400) -> t_older_archive_asks "S3: install of an archive older than the app here asks"; "S3: unpack of ..."
# PERTURBED: ...without the word that arms the button (downgrade) -> t_older_archive_asks (the same checks)
# PERTURBED: a delivery asked as a press is -> t_older_archive_asks "S3: an Update is never asked"
# PERTURBED: a yes to the older copy on the console asked again -> t_older_archive_asks "...a yes to the older one on the console is the same yes"
# PERTURBED: any press within ten minutes of the question taken for its yes [companion/payloads.py] -> t_older_archive_asks "...and only a press that says so is a yes"
# PERTURBED: pl_row_step leaves the row's state -> t_row_state_follows "S7: a pack the console could not put in place later makes its row an error"; "S7: ...with a Retry that sends it again"
# PERTURBED: pl_row_step only ever makes an error of it -> t_row_state_follows "S7: one that is done after all is no error any more"
# PERTURBED: pl_row_step ends a row whatever it is doing -> t_row_state_follows "S7: ...and a row queued again is not ended"; "S7: a row that is promoting / canceled keeps its own state"
# PERTURBED: _payloads_get ranks a day as a version -> t_day_named_build, a Get of v0.10.0 over the folder's nightly fetches it
# PERTURBED: _payloads_deliver ranks a day as a version -> t_day_named_build, ...and an Update keeps the console's
# PERTURBED: version_comparable ranks a day -> t_day_named_build, this PC's numbered copy is neither older nor newer
# PERTURBED: _phb_way_over hands every sentence back -> t_row_says_what_became_of_it, a row whose install is over says it is there
# PERTURBED: ours_source asks the folder first -> t_ours_release, which is the one sent at one version
# PERTURBED: ours_release answers the project's release always -> t_ours_release, a console on 3.99.5 is offered the 4.0.0 this PC carries
# PERTURBED: _pl_pc_block keeps the folder's copy for ours -> t_ours_release, its tile says this PC's copy is the one a Send takes
# PERTURBED: _payloads_update does not ask ours_release -> t_ours_release, the Update press takes the carried build
# PERTURBED: _pl_family_send ignores replace_other -> t_o2_tile_family "the second send (replace_other=1) ... goes through the console's apply with replace_other=1"
# PERTURBED: the replace's console_apply with replace_other=0 -> t_o2_tile_family (the same check)
# PERTURBED: the replace allowed on a console older than 3.99.5 -> t_o2_tile_family "a console older than 3.99.5 (no apply) is refused even then"
# PERTURBED: replace_other read with bool() -> t_o2_tile_family "replace_other \"0\" is no yes"
# PERTURBED: the family lane bypassed (send_ps5 / console_load reachable) -> t_o2_tile_family "goes through the console's apply with replace_other=1"
# PERTURBED: the console's 409 not passed through in _pl_send_deployed -> t_o2_tile_family "a console's own 409 comes back as {error_code, other, message}"
# PERTURBED: _pl_other_repo names no family member -> t_o2_tile_family "(the family's other project when it names none)"
# PERTURBED: _pl_pb_mine always True -> t_o2_tile_family "Run of kstuff-lite whose console copy is Kstuff-NG's starts nothing"
# PERTURBED: _lacking without _rep -> t_o2_tile_family "a second press whose bytes are not on this PC fetches them first"
# PERTURBED: _needs_bytes without _rep -> t_o2_tile_family "or the PC that holds them is asked, with replace_other passed on"
# PERTURBED: the tile's console_facts without fam -> t_o2_tile_family "is not asked as a downgrade"
# PERTURBED: the tile's jailbreak ask removed -> t_tile_jailbreak_ask "asks first - nothing written or started"
# PERTURBED: the jailbreak ask before a download removed -> t_tile_jailbreak_ask "that is not here asks before anything is downloaded"
# PERTURBED: discover_ps5 ungated -> t_o3_test_mode_alone "in test mode discover_ps5 sweeps nothing" (and the tracker check)
# PERTURBED: discover_peers ungated -> t_o3_test_mode_alone "the peer registry's scan, scan_async and keepalive sweep nothing"
# PERTURBED: open_ui ungated -> t_o3_test_mode_alone "in test mode no browser window is opened"
# PERTURBED: run_tray ungated -> t_o3_test_mode_alone "in test mode no tray icon is started"
# PERTURBED: main() opens the browser itself again -> t_o3_test_mode_alone "main() and the tray open a window only through open_ui"
# PERTURBED: /api/discover says nothing about test mode -> t_o3_test_mode_alone "/api/discover says why a test run found nothing"
# PERTURBED: update_own_exe ungated -> t_c02_console_alone "S6: in test mode the app's Update press and the panel's lane ... replace nothing"
# PERTURBED: self_update_once asks GitHub in test mode -> t_c02_console_alone (the same check)
# PERTURBED: the panel's lane calls update_self itself -> t_c02_console_alone "update_own_exe is the only caller of update_self"
# PERTURBED: copy_root keeps a real root in test mode -> t_c02_copy_root "never lands in the real games folder"
#   (4.0.0: retargeted - pcfolders.copy_dest without its test-mode branch -> the same check RED)
# PERTURBED: _run_pc_copy without guard_write -> t_c02_copy_root "Queue._run_pc_copy asks guard_write first"
# PERTURBED: one lane back to `... or LIBRARY_ROOT` -> t_c02_copy_root "all choose their destination by pcfolders.copy_dest"
#   (4.0.0: retargeted - one pcfolders.copy_dest( call site back to LIBRARY_ROOT -> the same check RED)
# PERTURBED: three new "the owner's" in a comment -> t_r6_voice "server.py adds no 'the owner' voice beyond 3.99.5's"
# PERTURBED: _pl_slot_refusal back to its own copy of the rule -> t_d2_one_rule "is payload_engine.slot_refusal's on every D2 case", "however the sha is spelled" and "holds no copy of the rule"
# PERTURBED: the delegation drops src_sha -> t_d2_one_rule "on every D2 case" and t_project_identity_deliver "a slot that already holds these very bytes"
# PERTURBED: a family's load asked through console_load (a bare bool) -> t_o1_family_load_refused "answers {error_code, other, message}" and "asked once, by its GET load"
# PERTURBED: _pl_family_send ignores the load's refusal (`if refused:` -> `if False:`) -> t_o1_family_load_refused "answers {error_code, other, message}" (all three refusals)
# PERTURBED: the PS4 load after a family's apply not given the family -> t_o1_family_load_refused "the PS4's load after a family's apply reads the console's 409"
# PERTURBED: a load's slot-unproven 409 not read -> t_o1_family_load_refused "(cannot name the copy)"
# PERTURBED: _pl_d2_answer names no family member when the console names none -> t_o1_family_load_refused "(names none ...)" and t_o2_tile_family "a console's own 409 comes back"
# PERTURBED: the family load sent as a POST -> t_o1_family_load_refused "asked once, by its GET load, with no replace_other"
# PERTURBED: pcfolders.copy_dest ignores test mode (a real C: path) -> t_c02_copy_root "never lands in the real games folder"
# PERTURBED: one pcfolders.copy_dest call site back to LIBRARY_ROOT -> t_c02_copy_root "all choose their destination by pcfolders.copy_dest"
# PERTURBED: DEFAULT_CONFIG names LIBRARY_ROOT again -> t_c02_children "names no default folder (C6)"
# PERTURBED: ensure_all_folders silent about a refused main tree -> t_c02_guard_writers "ensure_all_folders logs the refused folder"
# PERTURBED: /api/library/prepare honours a body root again -> t_c02_guard_writers "POST /api/library/prepare creates through the guarded pcfolders.ensure_main_tree"
# PERTURBED: the extras folder forgotten (_gdir empty in _pl_fetch_extras) -> t_download_steps_and_extras "a helper already here by its digest is not fetched"
# PERTURBED: the extras folder taken as the payload root (write_folder -> source_root) -> t_download_steps_and_extras "a helper already here by its digest is not fetched"
# PERTURBED: pcfolders.main_root without its test-mode branch -> t_c02_children "adopts and creates nothing"
# 4.0.0 (on a copy of the tree: the replacement matches exactly once in companion/server.py, or in the other file
# it names, and every named check is among the FAILs):
# PERTURBED: no restart handed to a console that can wait (hand = False) -> t_defer_restart "D6: on an Update's own delivery a game hands the restart to the console"; "D6: on the restart-only step a game hands the restart to the console"
# PERTURBED: defer=1 asked of a console without caps.defer -> t_defer_restart "while a console without caps.defer is asked for nothing it cannot do"
# PERTURBED: a hold of this PC's own transfer left to the console (H1) -> t_defer_restart "H1: ftpsrv held by this PC's own transfer is never left to the console"
# PERTURBED: the PC's transfer named on every restart (pc_busy=1 beside defer) -> t_defer_restart "while a game holding ShadowMountPlus is handed over even during this PC's own transfer"
# PERTURBED: a deferred restart read as left out (its answer not recognised) -> t_defer_restart "the row's step says it waits for the game and then restarts it"; "and this PC follows the console's own row"
# PERTURBED: the restart-only step without the hand-over (stage=0) -> t_defer_restart "D6: on the restart-only step a game hands the restart to the console"
# PERTURBED: the row keeps a next word beside a restart that waits -> t_defer_restart "the row's step says it waits for the game and then restarts it"
# PERTURBED: the Restart press refused under a game as before -> t_press_waits_too "D6: a Restart press under a game is left to the console", t_restart_press "C3.2: a Restart press under a game, on a console that cannot wait itself"
# PERTURBED: a tile's Send under a game not handed over -> t_press_waits_too "D6: a tile's Send of a running payload under a game restarts it when the game closes"
# PERTURBED: an installer's Update only staged (no run) -> t_run_once "D6: an Update of an installer stages it, then runs it once"
# PERTURBED: a Get runs an installer too -> t_run_once "AR20: a Get of an installer only puts it there"
# PERTURBED: run-once asked of a console without caps.run_once -> t_run_once "D6: a console without caps.run_once is not asked"
# PERTURBED: a deferred run said as an error -> t_run_once "D6: held back by a game it is the console's to run later"
# PERTURBED: a run the console could not do read as done -> t_run_once "and one the console could not run says so in its own words"
# PERTURBED: Payload Manager delivered like any payload -> t_pldmgr_update "D4: placed, its rid followed, and the row says it starts at the next boot"
# PERTURBED: Payload Manager's rid not followed -> t_pldmgr_update "D4: placed, its rid followed"; "D4.4: handed over"; "and 'not newer' said through the rid is the same answer"
# PERTURBED: a refused placement read as a failure -> t_pldmgr_update "D4.1: pldmgr-not-newer is the console's final answer"; "D4.1: pldmgr-name-taken is the console's final answer"
# PERTURBED: a placed Payload Manager hands back a restart press -> t_pldmgr_update "D4: placed, its rid followed"
# PERTURBED: Run of Payload Manager goes the ordinary way (loaded through itself) -> t_pldmgr_update "D4.5: Run of Payload Manager starts nothing"
# PERTURBED: the hand-over switch off in the source -> t_ours_handover "H.5: the switches this file holds are at their source values"
# PERTURBED: the hand-over done whatever the switch says -> t_ours_handover "D5: with the switch off the new build waits for its tile's Restart"
# PERTURBED: a Get of our build hands over -> t_ours_handover "AR20: a Get of our build never hands over"
# PERTURBED: handed over while the console is busy -> t_ours_handover "D5: the console is busy - staged at once"
# PERTURBED: the console's own job not looked at -> t_ours_handover "D5: its own job runs - staged at once"
# PERTURBED: an ended job counted as work -> t_ours_handover "S14: a job of its own that has ended does not hold the hand-over back"
# PERTURBED: this PC's transfer not looked at -> t_ours_handover "D5: this PC is moving something to it - staged at once"
# PERTURBED: a queued job counted as a transfer (S14) -> t_ours_handover / t_pc_busy "S14: a job queued here does not hold the hand-over back"; "an install RUNNING to that console is"
# PERTURBED: the console's waiting rows lost by the hand-over -> t_ours_handover "D5: it still has updates of its own to finish - staged at once"
# PERTURBED: running said without the new build answering -> t_ours_handover "D5: idle - the slot's copy is loaded once and the row is running when it answers"
# PERTURBED: a pending hand-over done although another build answers -> t_ours_handover "D5: another PC handed over meanwhile"
# PERTURBED: a pending action done while the console is busy -> t_ours_handover "D5: still busy at the look - it goes on waiting"
# PERTURBED: a pending action done again at the next look -> t_ours_handover / t_pending_table "D5: idle later - it hands over once"
# PERTURBED: the pending actions looked at on every tick -> t_ours_handover "looked at every 30 s, not at every tick of the watch thread"
# PERTURBED: pending actions done in test mode -> t_ours_handover "C0.2: in test mode no pending action does anything"
# PERTURBED: a pending hand-over given up after thirty minutes again -> t_ours_handover "D5: three days later it is still handed over"
# PERTURBED: the queue's worker waits for the console to be idle -> t_ours_handover "S14: nothing waits inside the queue's worker"
# PERTURBED: more than sixteen watched ones, or the oldest of all dropped -> t_pending_table "D5: at most sixteen watched ones"
# PERTURBED: the row of an action left waiting when a newer press takes its place; ended by its own next look; "start it from its tile" on it -> t_pending_restart_and_watch "D5: the row of a ... that a newer press takes the place of"
# PERTURBED: the older press for one item kept beside the newer -> t_pending_table "the newest press for one console and item wins"
# PERTURBED: an ended action takes out the newer one -> t_pending_table "and ending an action never takes out the newer one that replaced it"
# PERTURBED: our own build not left for last -> t_pending_table "its actions in order and our own build last"
# PERTURBED: the watch thread never looks at the pending actions -> t_pending_table "D5: every tick of the library watch thread looks at the pending actions"
# PERTURBED: the PC's held restart done while its transfer runs -> t_pending_restart_and_watch "H1: this PC still pushes to that console"
# PERTURBED: a console's row dropped at the first look -> t_pending_restart_and_watch "D6: a row still waiting on the console is only read"
# PERTURBED: a row that went without its restart said as done -> t_pending_restart_and_watch "and the old copy still runs: said, never 'waits' for ever"
# PERTURBED: a pack delivered through the app-folder lane -> t_pack_lane "its job is followed to the end"
# PERTURBED: the pack put among the payloads, not in the pack folder -> t_pack_lane "E7.12: the zip goes into the console's pack folder"
# PERTURBED: a pack sent to a console that does not know the lane -> t_pack_lane "E7.12: a console older than 4.0.0 is sent nothing"
# PERTURBED: the pack's app not looked for first -> t_pack_lane "E7.12: the app it belongs to is not installed - nothing is sent"
# PERTURBED: a pack that did not arrive whole not sent again -> t_pack_lane "D1: an upload that did not arrive whole is sent once more by itself"
# PERTURBED: a deferred pack read as refused -> t_pack_lane "E7.12: 409 deferred - it waits on the console"
# PERTURBED: "too_many_waiting" read as refused (_PL_PACK_LATER emptied) -> t_pack_lane "D3: a pack the console had no room for is not handed back as a press"
# PERTURBED: that pack asked for again without being sent (_pl_pack_ask for _pl_pack_send in _pl_pack_again) -> t_pack_lane "...with room for it the zip is sent again, then asked for again"
# PERTURBED: the console's list not read first (`rows is None or (` ... -> `False`) -> t_pack_lane "...nothing is sent while sixteen others still wait there"
# PERTURBED: the item's own row there not looked for -> t_pack_lane "...or the console keeps it by then (in its item's own row, for one)"
# PERTURBED: no pause between two sends, no end to them, or "not_kept" read as refused -> t_pack_lane "...sent again after pauses that grow, eight times at most"
# PERTURBED: a pack given up after thirty minutes again -> t_pack_lane "and three days after the press it still goes there by itself"
# PERTURBED: the version there not looked at, or the zip's sha not -> t_pack_lane "...another PC put that release there meanwhile" / "...another release is on this PC by then"
# PERTURBED: PL_CONSOLE_ROWS 15 -> t_pack_lane "the answer and the number of rows are the console's own [ps5-app/onconsole/server.c]"; server.c's sentence reworded -> the same
# PERTURBED: the pack's job not followed -> t_pack_lane "its job is followed to the end"
# PERTURBED: Install on a pack's tile unpacks it on this PC -> t_pack_lane "E7.12: Install on its tile puts the pack in place too"
# PERTURBED: a downloaded pack opened on this PC (Get) -> t_pack_lane "E7.12: a pack's zip is never unpacked on this PC"
# PERTURBED: a downloaded pack opened on this PC (Update) -> t_pack_lane "E7.12: a pack's zip is never unpacked on this PC"
# PERTURBED: no conflict asked about before a Run or Send -> t_conflicts "E7.7: run of kraken-mount while shadowmountplus runs is refused"; "E7.7: send of shadowmountplus while kraken-mount runs is refused"
# PERTURBED: a copy that already runs refused as a conflict too -> t_conflicts "while a copy that already runs may still be replaced"
# PERTURBED: the console's refusal body thrown away (a LoadRefusal is false) -> t_conflicts / t_load_refusals "E7.7: the console's own refusal of a load says the same (shadowmountplus)"; "B4/E5: Run (not on this PC) of a file the console refuses as unknown-raw-payload"; "E5: a PS4 .bin is started by its one name there, and a refusal of it is said"
# PERTURBED: a refused load followed by the bytes to GoldHEN's loader -> t_load_refusals "B4/E5: Run (the copy there is these bytes) of a file the console refuses as elf_not_payload"
# PERTURBED: a Run from the console's own copy that was refused reads 'does not have it' -> t_load_refusals "B4/E5: Run (not on this PC) of a file the console refuses as elf_wrong_arch"
# PERTURBED: a PS4 .bin asked for by an .elf name -> t_load_refusals "E5: a PS4 .bin is started by its one name there, and reads as sent"
# PERTURBED: a re-published tag read as current -> t_update_rows_400 "E7.6: republished-nanodns-ps4-pc"; "E7.6: republished-ftpsrv-ps4-pc"; "E7.6: republished-nanodns-ps4-console"
# PERTURBED: a re-publish claimed without a digest -> t_update_rows_400 "E7.6: republished-needs-a-digest"
# PERTURBED: a version read out of the file taken for a release -> t_update_rows_400 "E7.6: a version read out of the file itself proves no release"
# PERTURBED: an app folder's re-publish judged by nothing it came out of -> t_update_rows_400 "E7.6: an app folder opened from another archive of the same tag is offered the new one"
# PERTURBED: a tag with no number ranked against a numbered copy -> t_update_rows_400 "E7.6: gtavi-latest-tag-never-over-v130-pc"; "E7.6: gtavi-latest-tag-never-over-v130-console"
# PERTURBED: a local-only item and an older copy given rows -> t_update_rows_400 "C5/F6: an older copy of the same item is not a row of its own"
# PERTURBED: a note that names the tag but other bytes read as current -> t_republished_is_delivered "E7.6: the note names the tag and other bytes - it is installed over"
# PERTURBED: ...and again after the installer's answer -> t_republished_is_delivered "E7.6: the note names the tag and other bytes - it is installed over"
# PERTURBED: a payload's data files not delivered -> t_data_files_of_a_payload "E7.11: a payload's delivery sends its data file as a step of its own"
# PERTURBED: a Send starts the payload without its data files -> t_data_files_of_a_payload "and a Send sends it BEFORE the payload is started"
# PERTURBED: the cores' own row not installed again at the same APP_VER -> t_rarch_cores "D7: the cores RArch is delivered with are installed over the ones that say the same number"
# PERTURBED: a partner this PC holds not installed again at the same APP_VER -> t_rarch_cores "D7: cores this PC holds are installed once more the same way"
# PERTURBED: an Update's partner row without the press's words -> t_rarch_cores "D1: a partner an Update has to download first is still that Update's"
# PERTURBED: a failed delivery logged without its reason -> t_log_lines / t_rarch_cores "D7: a failed delivery is logged with its reason"; "D7: the line of 2026-10-25, reproduced - and it says why now"
# PERTURBED: a package logged with a byte count -> t_log_lines "while what went well stays one short line, and a package names its install job"
# PERTURBED: _PL_SKIP_SAID's run-once in words of its own -> t_restart_sentences "D6: _PL_SKIP_SAID says run-once and self-update in restart_cases.json's words"
# PERTURBED: _PL_REFUSE without self-update -> t_restart_sentences "and _PL_REFUSE in the table's"
# PERTURBED: an action key printed instead of its words -> t_restart_sentences "G3: an argument that is a key travels as the key and is filled with its words"
# PERTURBED: a stopped payload not told how it starts next -> t_ready_words "D3: an ordinary payload that does not run"; "D3: the jailbreak layer in the autoload"; "D3: a game item sent before its game"; "D3: a stopped PS4 payload"
# PERTURBED: a running game item left with a restart to press -> t_ready_words "a game item is never started, restarted or deferred, and leaves nothing to press (a game item sent while it runs)"
# PERTURBED: a row whose every console was skipped read "downloaded" -> t_press_to_page t_run_fetch_cancel_and_retry "a console that stopped answering before its turn is skipped, never failed"; "the row: the shop there is older - the row and its final answer say skipped"
# PERTURBED: a console that was off at the press not counted as skipped -> t_press_to_page "the row: the console was off at the press - the row and its final answer say skipped"; "skipped: the console was off at the press - the Queue row's first line is why, never 'Already on this PC'"
# PERTURBED: the job's result left as the download's own answer -> t_press_to_page "the row: the shop there is older - the row and its final answer say skipped"; "last words: the shop there is older - the final sentence is the console's own"
# PERTURBED: the row's last words from the old table of outcomes -> t_press_to_page "last words: the shop there is older - the final sentence is the console's own"; "last words: the shop there is older - the press says it, once"
# PERTURBED: "Already on this PC" left as the first skipped step of a row nothing was changed by -> t_press_to_page "skipped: the shop there is older - the Queue row's first line is why, never 'Already on this PC'"; "skipped: Payload Manager runs a newer one - the Queue row's first line is why, never 'Already on this PC'"
# PERTURBED: a console that went off left without words on its step -> t_press_to_page "skipped: the console went off before its turn - the Queue row's first line is why, never 'Already on this PC'"; "skipped: the console was off at the press - the Queue row's first line is why, never 'Already on this PC'"
# PERTURBED: a delivery's word for why it failed not handed on -> t_press_to_page "the row: a copy the console could not store - the row and its final answer say failed"
# PERTURBED: a staged copy said to be there and nothing more -> t_press_to_page "last words: placed, for the next boot - the final sentence is the console's own"; "last words: placed, for the next boot - the press says it, once"
# PERTURBED: a copy Payload Manager does not list yet said to start at the next boot -> t_press_to_page "the row: placed, and not listed as waiting yet - the row and its final answer say delivered"; "Payload Manager: a copy Payload Manager does not list yet is never said to start at the next boot"
# PERTURBED: the console that was left out not named first -> t_two_consoles_said "skipped: the console that was left out comes first, by name"
# PERTURBED: a row's final answer not following what a pending action did -> t_two_consoles_said "last words: the final answer keeps the download's own facts, says when this app itself switches, and follows what a pe"
# PERTURBED: this app's own restart not said by a row that also delivers -> t_two_consoles_said t_restart_never_cuts "last words: the final answer keeps the download's own facts, says when this app itself switches, and follows what a pe"; "...and the press says that it will"
# PERTURBED: a queued download not said to wait -> t_waiting_row "waiting: /api/download/status says which row only waits its turn"
# PERTURBED: an Update that joins a Get left a Get -> t_update_joins_get "joined: before its turn"; "joined: pressed during the first console's delivery, the second one is the Update's and the first stays what it was"
# PERTURBED: a delivery under way turned into an Update's too -> t_update_joins_get "joined: while its delivery runs"; "joined: pressed during the first console's delivery, the second one is the Update's and the first stays what it was"
# PERTURBED: the worker not saying which delivery it is at -> t_update_joins_get "joined: pressed during the first console's delivery, the second one is the Update's and the first stays what it was"
# PERTURBED: an armed restart that looks at nothing that is running -> t_restart_never_cuts "restart: our own ELF's copy and a hand-over left for later both finish first; then it restarts, once, after a quiet mo"
# PERTURBED: a queue row not counted -> t_restart_never_cuts "restart: a queued row holds it"; "restart: a claimed row holds it"
# PERTURBED: a row that only waits its turn not counted -> t_restart_never_cuts "restart: a queued row holds it"
# PERTURBED: what an Update left for this PC to finish not counted -> t_restart_never_cuts "restart: a waiting handover holds it"; "restart: a waiting restart holds it"
# PERTURBED: what only waits holds the app's restart, or what is being done does not -> t_restart_never_cuts "restart: a waiting handover does not hold it, one that is being done does"
# PERTURBED: a file being read from this PC not counted -> t_restart_never_cuts "restart: and neither does it cut off a file a console is reading from here"
# PERTURBED: the Update's own restart armed without its server -> t_restart_never_cuts "restart: our own ELF's copy and a hand-over left for later both finish first; then it restarts, once, after a quiet mo"
# PERTURBED: defer_relaunch shortens a longer wait -> t_restart_never_cuts "restart: defer_relaunch never shortens a longer delay"
# PERTURBED: an Update installs on a console that never had the item -> t_update_puts_nothing_new "not held: nothing is installed on a PS4 that never had it; this PC's copy is updated and the row says so"
# PERTURBED: ...and Get installs nothing either -> t_update_puts_nothing_new "...while Get installs it"
# PERTURBED: a payload that runs from bytes that are gone taken for absent -> t_update_puts_nothing_new "not held: absent is only what that console's own answer proves - not what it does not list, or was not asked"
# PERTURBED: a console that sends no app list taken for one without the app -> t_update_puts_nothing_new "not held: absent is only what that console's own answer proves - not what it does not list, or was not asked"
# PERTURBED: a data pack taken for absent without a look -> t_update_puts_nothing_new "not held: absent is only what that console's own answer proves - not what it does not list, or was not asked"
# PERTURBED: a folder app not registered yet taken for absent -> t_update_absent_proven "not held: a folder app that is on the PS5 and not registered there yet is delivered"
# PERTURBED: what is missing from a list that was cut short taken for absent (a payload) -> t_update_absent_proven "not held: nothing is taken for absent from a list the console says it cut"
# PERTURBED: what is missing from a list that was cut short taken for absent (an app) -> t_update_absent_proven "not held: nothing is taken for absent from a list the console says it cut"
# PERTURBED: an app without a title id taken for absent -> t_update_absent_proven "not held: ...nor an app without a title id, which no list can name"
# PERTURBED: a data pack sent to a console without its app -> t_update_absent_proven "not held: a data pack is nothing for a PS5 that does not have its app - and no failed row"; "not held: ...proven by a whole listing of /data without that app, and by nothing less - a console that is off is not a"
# PERTURBED: half a listing of /data taken for the whole -> t_update_absent_proven "not held: ...proven by a whole listing of /data without that app, and by nothing less - a console that is off is not a"
# PERTURBED: a console that is off asked for its folders -> t_update_absent_proven "not held: ...proven by a whole listing of /data without that app, and by nothing less - a console that is off is not a"
# PERTURBED: a console that does not have it ends the press for the next one -> t_update_absent_proven "not held: another PS5 the press adds ([('also', ['ps5b'])]) gets it"
# PERTURBED: (4.0.3) a press put on every console of the platform that holds the item (4.0.2's rule) -> t_update_absent_proven "not held: a press for one PS5 puts nothing on another that has it"
# PERTURBED: (4.0.3) the press answer's targets as bare fleet ids again -> every check that reads tids(d) still passes (shape-blind); tools/test_two_consoles_pc.py "T5" holds the {id, name, fw} shape
# PERTURBED: ...and one that was refused -> t_update_absent_proven "not held: ...nor when the press is refused and nothing is downloaded at all"
# PERTURBED: the not-held step left beside the delivery of a press that joined -> t_update_absent_proven "not held: a Get for ps5 that joins the row corrects its step"; "not held: a Get for ps5b that joins the row corrects its step"
# PERTURBED: the download's own ok left as the answer of a press that did not answer -> t_final_answer_always "final answer: a replayed Run that did not answer is no 'already on this PC'"; "...and the press says that"
# PERTURBED: a crashed download row left with the download's own ok -> t_final_answer_always "final answer: a worker that stopped during a Run"; "final answer: a worker that stopped during a delivery"
# PERTURBED: a replayed press's answer without the words a final answer has -> t_final_answer_always "final answer: ...and one that was refused has that press's own words"; "final answer: ...and one that ran says so in the same words as the row"
# PERTURBED: ...nor how it ended -> t_final_answer_always "final answer: ...and one that ran says so in the same words as the row"
# PERTURBED: a press carried out inside its own request not counted -> t_restart_waits_for_requests "restart: a tile's Send is finished before the app restarts"; "restart: a file being added is here whole before the app restarts"
# PERTURBED: a request that ended counted for ever -> t_restart_waits_for_requests "restart: a tile's Send is finished before the app restarts"; "restart: a file being added is here whole before the app restarts"
# PERTURBED: _pl_own_again always says no -> t_own_payload_again "own: send of a tool that runs without a name of its own...", "own: run of ..."; always yes -> "own: send of one the console lists by its name...", "own: run of ..."
# PERTURBED: a tool of the user's own left to the console, which has no row to restart it by -> t_own_payload_again "own: send of one the console lists by its name..."
# PERTURBED: a homebrew enabler restarted like any other (explicit_restart_decision) -> t_own_payload_again "own: ...while one of the catalogue's is started by no such answer"
# PERTURBED: a HEN loaded this boot told to be started from its tile (stays_on not asked, on the PC or on the page), or its row without what switches it -> t_ready_running_hen "ready: ...nor is one that was loaded this boot and leaves no process, on either"
# PERTURBED: a running HEN told to be started from its tile -> t_ready_running_hen "ready: a HEN that runs is not told 'start it from its tile'"; "...and the page's own lane says the same"
# PERTURBED: a deferred row judged while its act is under way -> t_watch_waits_for_the_act "followed: the old copy is stopped and the new one not up yet - still being done, not 'it is not running'"; "followed: a pack at 40 % is still being put in place"
# PERTURBED: the console's own ending of a restart not read -> t_watch_waits_for_the_act "followed: ...and one that failed ends in the console's own words"; "followed: ...or failed, in that job's words"
# PERTURBED: an earlier restart taken for the deferred one -> t_watch_waits_for_the_act "followed: an earlier restart of it, or another payload's, is not this one's"
# PERTURBED: two readings of one boot taken for two starts (seen.get("boot") == cst.get("boot")) -> t_watch_waits_for_the_act "followed: ...also when the console's boot mark reads a second off"
# PERTURBED: every two boots taken for one (other_boot always False) -> t_watch_waits_for_the_act "followed: ...also when the console's boot mark reads a second off - and after another start of it, every row is new"
# PERTURBED: the ports this PC asks taken off the row whatever its probe (int(it["port"])) -> t_never_answered_is_cached "a console that does not answer is never dialled on a port whose row says udp"
# PERTURBED: a pack's job not read -> t_watch_waits_for_the_act "followed: a pack at 40 % is still being put in place"; "followed: ...and in place when its own job says so - the same number again too"
# PERTURBED: the job of before taken for the pack's -> t_watch_waits_for_the_act "followed: the job it had before is not this one's"
# PERTURBED: a row left to the console without what came before it -> t_watch_waits_for_the_act "followed: ...which is kept when the row is left to it"
# PERTURBED: what waits for a console or an item that is gone kept -> t_pending_of_what_is_gone "pending: a console taken out of this PC - dropped, and nothing asked"; "pending: an item no longer there - dropped, and nothing asked"
# PERTURBED: Update all started again while it runs [web/index.html] -> t_page_one_at_a_time "the page: Update all pressed again while it runs - each row is taken once"
# PERTURBED: a partner asked for while the one before it installs [web/index.html] -> t_page_one_at_a_time "the page: the second partner waits until the first has been installed"
# PERTURBED: an entry's note asked about for the jailbreak layer only -> t_note_asks_first "note: run asks first, with the entry's own sentence"; "note: send asks first, with the entry's own sentence"
# PERTURBED: another PC asked before the question -> t_note_asks_first "note: ...and before another PC sends it, which may not know the note"
# PERTURBED: Run of one that runs asked about -> t_note_asks_first "note: Run of one that runs asks nothing and starts it again"
# PERTURBED: the archive just downloaded taken as its row says -> t_archive_beside_older "archive: the new archive is opened (the older one has the lower sha256)"
# PERTURBED: a PS4 payload's .bin name given an .elf -> t_add_bin_name "add: the name an added file is stored under"; "add: ...and the panel lists it under that name"
# PERTURBED: the add route not saying which console it is for -> t_add_bin_name "add: ...and the panel lists it under that name"
# PERTURBED: the families worked out for every payload again -> t_families_once "families: each shared stem is asked about once, whatever the panel lists and however often it looks"
# PERTURBED: the families of one catalogue kept for the next -> t_families_once "families: ...and another catalogue is read anew"
# PERTURBED: the sieve without the curated entries' own files -> t_families_once "families: ...and another catalogue is read anew"
# PERTURBED: only .local counted as this PC's home name -> t_home_names "names: the names of this PC in a home network, and nothing else"
# PERTURBED: any name under a home suffix taken for this PC -> t_home_names "names: the names of this PC in a home network, and nothing else"; "t_home_names ran"
# PERTURBED: the refusal without the address to open it by -> t_home_names "names: the refusal says what to do - and a foreign site's page is told nothing new"
# PERTURBED: the panel's answer without can_add -> t_list_a6 "...and that this PC takes a file sent to it, so the page offers it only then"
# PERTURBED: any name in the Host header taken for this PC -> t_origin_names "a name this PC does not have is never its own page"; "the mark is offered to no such page either"; "every POST asks first"
# PERTURBED: a foreign Host refused only with an Origin -> t_origin_names "a name this PC does not have is never its own page"
# PERTURBED: only localhost counted as this PC's name -> t_origin_names "its own names, any address, a console's page and a tool with no headers still are"
# PERTURBED: Origin null taken for no header -> t_origin_names "Origin null is refused"
# PERTURBED: a PS4 payload sent for a PS5 refused as no payload -> t_add_sentences "a PS4 payload sent for a PS5 is told what it is"
# PERTURBED: the refusal's {fmt} not filled -> t_add_sentences "H32: a broken image's refusal names its format"
# PERTURBED: the renamer's fold without the two-letter ones -> t_name_order "F2: _ASCII_FOLD folds U+00C0-U+017F exactly as the name key does"
# PERTURBED: the Updates rows sorted by lower() -> t_name_order "F2: the Updates rows are in the one name order"
# PERTURBED: the library sorted by a lower() of its own -> t_name_order "F2: no list of games or items here is sorted by a lower() of its own"
# PERTURBED: a press finds an older copy on another drive -> t_press_means_the_tile "F6: a press finds the tile's copy"; "and an older copy on its own is no tile"
# PERTURBED: the Update's own look-up takes the first copy listed -> t_press_means_the_tile "F6: a press finds the tile's copy"
# PERTURBED: the jailbreak question without the entry's own sentence -> t_jailbreak_note "E1: the question carries the entry's own sentence (here)"; "E1: the question carries the entry's own sentence (before its download)"
# PERTURBED: a game item's marker filed under Payloads -> t_h24_leonida "H24: it goes to Game Mods/PS5/GTA 6 by its marker alone"
# PERTURBED: a stable: key answered with the project's newest -> t_release_route_stable "E1: /api/payloads/release answers a stable: key with the full release"
# PERTURBED: the add route's identity back to "exactly one marker" -> t_add_two_markers "E2: a file with two markers added from a device is filed under the project the scan names"
# PERTURBED: the add route's identity takes any marker it found -> t_add_two_markers "E2: a file with two markers added from a device is filed under the project the scan names"; "and two markers no rule tells apart name nobody"
# PERTURBED: a step's "restarts the payload" back to "restarts it" -> t_defer_restart "the row's step says it waits for the game and then restarts it"; t_press_waits_too "D6: a tile's Send of a running payload under a game restarts it when the game closes"
# PERTURBED: a step's "runs the installer once" back to "runs it once" -> t_run_once "D6: held back by a game it is the console's to run later"; t_restart_sentences "G3: an argument that is a key travels as the key and is filled with its words"
# PERTURBED: a download row counted as a transfer to the console -> t_pc_busy "A6: a download row is not a transfer to a console"
# PERTURBED: a restart the console could not keep read as kept -> t_defer_restart "and one the console could not keep says close the game first"
# PERTURBED: a restart started at once not followed -> t_defer_restart "D3: with nothing in the way the same one request restarts it now"
# PERTURBED: a stopped payload's restart asked for too -> t_defer_restart "D3: a stopped payload is never started, now or later"
# PERTURBED: a jailbreak-layer payload's restart handed over -> t_defer_restart "and a jailbreak-layer payload never gets a deferred restart"
# PERTURBED: the Restart press handed over on a console without caps.defer -> t_press_waits_too "...and for an older console this PC waits, with nothing sent before the game has closed"
# PERTURBED: an installer staged and run again although the console has these bytes -> t_run_once "and an Update that finds these bytes there already does not run them again"
# PERTURBED: payloads.is_pldmgr false (Payload Manager goes into a slot like any payload) [companion/payloads.py] -> t_pldmgr_update "D4.1: the PC writes this app's own copy"
# PERTURBED: a held restart the console keeps by then not followed (its answer not recognised) -> t_pending_restart_and_watch "and one the console itself holds by then becomes the console's row"
# PERTURBED: a restart the console did later never read as done -> t_pending_restart_and_watch "gone and the new copy runs: the row ends as running"
# PERTURBED: a run the console did later never read as done -> t_pending_restart_and_watch "and an installer the console ran later reads as one that ran"
# PERTURBED: payloads.raw_bin_refusal refuses nothing [companion/payloads.py] -> t_load_refusals "E5: ...and one nothing recognises is never sent"
# PERTURBED: a release that waits under the console's own name for it not recognised -> t_update_rows_400 "D4.3: Payload Manager's row says what it runs and that the release waits for the next boot"
# PERTURBED: a row of the shared table gone [tools/fixtures/update_rows_cases.json] -> t_update_rows_400 "the shared table still has the rows this file answers"
# PERTURBED: the page's own lane fetching a user's file [web/index.html] -> t_data_files_of_a_payload "E7.11: the console's own lane never fetches a user's file"
# PERTURBED: the cores installed again although the note names this release -> t_rarch_cores "and never a second time: the console's own note says they are this release"
# PERTURBED: a step's key without its English -> t_restart_sentences "G3: every key a step is said with has its English"
# PERTURBED: a public site's Origin let through -> t_origin_names "and a public site's own Origin is refused as before"
# PERTURBED: a PS4 payload refused for a PS4 too -> t_add_sentences "and goes on for a PS4"
# PERTURBED: the catalogue's entry gone [web/assets/payloads-catalog.json] -> t_h24_leonida "H24: the shipped catalogue has the entry"
# PERTURBED: the download row without ready and waits -> t_row_carries_ready_and_waits "D3/D6: phb.per says per console"
# PERTURBED: the tile list's pending without this PC's transfer -> t_updates_pending_uses_pc_busy "A7.0: the tile and the Updates row say the same pending"
# PERTURBED: the Updates row's pending without this PC's transfer -> t_updates_pending_uses_pc_busy "A7.0: the tile and the Updates row say the same pending"
# PERTURBED: a package number ranked against a tag that only adds a build count [companion/payloads.py] -> t_pc_ahead_behind_shape "RArch's APP_VER 1.22.2 is not ranked against rarch-v1.22.2-14"
# PERTURBED: _install sends a folder app to this PC's folder for the drive, never to the folder named -> t_folder_space_real "C2: a copy in a root no drive of this PC's settings leads to is queued, into /data/homebrew"
# PERTURBED: the delivery's step without the refusal's word -> t_folder_space_real "C2: a copy over the console's own that does not fit is refused by the space check, saying so"
# PERTURBED: (4.0.2) _pl_cst folds no health firmware -> t_fw_older_shop "fw: a 4.0.1 shop on 13.60 - its health's firmware is folded into its state", t_fw_health_seen "fw: the tracker's look (console_probe) hears", t_fw_unchanged
# PERTURBED: (4.0.2) a health answer folded over the console's own firmware -> t_fw_older_shop "fw: ...a 4.0.2 shop's own answer wins over anything its health said"
# PERTURBED: (4.0.2) health_fw takes a health answer from an earlier boot -> t_fw_older_shop "fw: ...one read longer ago than the console has been up is from an earlier boot", t_fw_unchanged "...a health answer read before that boot began proves nothing"
# PERTURBED: (4.0.2) health_fw holds a health answer against the replayed uptime again -> t_fw_unchanged "fw: an \"unchanged\" answer 40 s later"
# PERTURBED: (4.0.2) the parse keeps no boot moment (an unchanged answer replays a stale uptime) [companion/payloads.py] -> t_fw_unchanged "fw: an \"unchanged\" answer 40 s later"
# PERTURBED: (4.0.2) health_fw takes another console's health -> t_fw_older_shop "fw: ...nor one from a console that names another id"
# PERTURBED: (4.0.2) console_probe notes no health firmware (the tracker's look) -> t_fw_health_seen "fw: the tracker's look (console_probe) hears"
# PERTURBED: (4.0.2) Ps5Bridge._shop notes no health firmware (the bridge) -> t_fw_health_seen "fw: ...and so does the bridge (Ps5Bridge._shop's /api/health)"
# PERTURBED: (4.0.2) /api/consoles calls the config's firmware fresh; a health answer read before the look counts as fresh -> t_fw_older_shop "fw: /api/consoles - the firmware its health said in this look (fw_fresh), else the config's, never fresh"
# PERTURBED: (4.0.2) a firmware sentence of payloads drifts from SENTENCE_EN [companion/payloads.py] -> t_fw_older_shop "fw: the firmware sentences of payloads are SENTENCE_EN's, word for word"
# PERTURBED: (4.0.2) an unidentified copy of a variants entry taken as any build [companion/payloads.py] -> t_fw_older_shop "fw: a copy of Kstuff-NG nothing names is its default build"
# PERTURBED: (4.0.2) 13.60 and below refuse below a range's low end [companion/payloads.py] -> t_fw_deliver "fw: 13.60 and below - OmniPad (7.00-13.60) goes to 6.50 as in 4.0.1", t_fw_send "fw: 13.60 AND BELOW ARE 4.0.1's - a PS4 build made for 1.00-11.00 goes"
# PERTURBED: (4.0.2) a build made for newer firmware only goes to 13.60 and below [companion/payloads.py] -> t_fw_deliver "...kstuff-14xx.elf, made for 14.00-14.42 alone, never goes to 13.60", t_fw_send "...refuses a build made for newer firmware only", t_fw_tile_run "...this PC's NEWER kstuff-14xx.elf never goes to 13.60"
# PERTURBED: (4.0.2) 13.60 and below take another build than 4.0.1's (fw_takes) [companion/payloads.py] -> t_fw_older_shop "fw: 13.60 and below - the default build goes to 3.20 as in 4.0.1"
# PERTURBED: (4.0.2) send_ps5 asks no firmware [companion/payloads.py] -> t_fw_send "fw: send of Kstuff-NG to a PS5 on 15.00 is refused before anything moves", "...on 14.42 uploads kstuff-14xx.elf"
# PERTURBED: (4.0.2) send_ps5 reading the console itself folds no older-shop firmware [companion/payloads.py]; server.py hands payloads no fold -> t_fw_send "fw: a send with no answer in hand reads the console"
# PERTURBED: (4.0.2) fw_copy never picks the variant's copy [companion/payloads.py] -> t_fw_send "...on 14.42 uploads kstuff-14xx.elf", t_fw_deliver "fw: a delivery of Kstuff-NG to a PS5 on 14.42 sends kstuff-14xx.elf", t_fw_tile "...the 14.xx build is the one that goes", t_fw_tile_run "...a Run puts this PC's kstuff-14xx.elf in its place"
# PERTURBED: (4.0.2) fw_refusal lets everything through while the firmware is not known [companion/payloads.py] -> t_fw_send "...on a firmware not known is refused", t_fw_deliver "fw: the jailbreak layer is never staged on a console that has not said its firmware", "...an owed delivery (an automatic lane) waits for the firmware"
# PERTURBED: (4.0.2) the console's own refusal of its copy not said (send_ps5) [companion/payloads.py] -> t_fw_send "fw: with only the 13.60 build here the console is asked for its own copy, and its refusal is said"
# PERTURBED: (4.0.2) send_ps4 asks no firmware [companion/payloads.py] -> t_fw_send "fw: the PS4's send refuses a build made for newer firmware only before its loader is touched", "...and the jailbreak layer to a PS4 that has not said its firmware"
# PERTURBED: (4.0.2) the tile's Send and Run ask no firmware -> t_fw_tile "fw: a tile's Send of Kstuff-NG to 14.42 with only the 13.60 build here is refused, nothing written", "fw: ...a Run while the console has not said its firmware too"
# PERTURBED: (4.0.2) the tile sends the item's own file whatever the console's firmware -> t_fw_tile "fw: ...with both here, the 14.xx build is the one that goes"
# PERTURBED: (4.0.2) a Run refused for this PC's file although the console's own copy starts -> t_fw_tile_run "fw: 13.60, its own kstuff.elf there, only kstuff-14xx.elf on this PC", "fw: 14.42, its own kstuff-14xx.elf there, only kstuff.elf on this PC"
# PERTURBED: (4.0.2) a Run starts the console's own copy made for other firmware -> t_fw_tile_run "fw: 14.42, only kstuff.elf there (made for 1.00-13.60) - a Run puts this PC's kstuff-14xx.elf in its place", "...and with no build for 14.42 on this PC either, the Run is refused"
# PERTURBED: (4.0.2) this PC's copy made for other firmware goes when it is the newer one; _pl_send_deployed ignores the console's own copy the gate chose -> t_fw_tile_run "fw: ...and this PC's NEWER kstuff-14xx.elf never goes to 13.60"
# PERTURBED: (4.0.2) _pl_send_deployed never puts this PC's copy over copies made for other firmware -> t_fw_tile_run "fw: 14.42, only kstuff.elf there (made for 1.00-13.60) - a Run puts this PC's kstuff-14xx.elf in its place"
# PERTURBED: (4.0.2) the tile lane's load refusal by firmware not said; a console's refusal read without the key it puts in `why`, or with its own "It" for the name [companion/payloads.py] -> t_fw_tile_run "fw: a console that will not start its own copy for its firmware says why - the page's sentence, this PC's name"
# PERTURBED: (4.0.2) a delivery checks no firmware -> t_fw_deliver "fw: with only the 13.60 build here nothing goes to 14.42", "fw: the jailbreak layer is never staged ...", "fw: OmniPad (7.00-13.60) is not delivered to 14.42"
# PERTURBED: (4.0.2) an owed delivery taken for a press; a delivery marked auto by a press gets the manual-press rule -> t_fw_deliver "fw: ...an owed delivery (an automatic lane) waits for the firmware", "fw: ...and so does one a press marked `auto`"
# PERTURBED: (4.0.2) _pl_deliver_press drops `auto` -> t_fw_deliver "fw: a press marked `auto` hands it to each of its deliveries, a person's press does not"
# PERTURBED: (4.0.2) a Get brings no build for another firmware -> t_fw_get "fw: a Get into this PC's folder brings the build for 14.xx the folder does not hold yet", "fw: a Get that delivers to a PS5 on 14.42 brings its build"
# PERTURBED: (4.0.2) a Get that delivers brings every build, whatever the console's firmware -> t_fw_get "fw: ...and to one on 13.60 nothing more than 4.0.1 brought", "...and not kstuff.elf, which no console it goes to takes"
# PERTURBED: (4.0.2) a Get counts Kstuff-NG in the folder with one build -> t_fw_get "fw: a Get into this PC's folder brings the build for 14.xx the folder does not hold yet"
# PERTURBED: (4.0.2) a Get for the build this PC lacks replaces the build it holds -> t_fw_get "fw: ...with an OLDER kstuff.elf here, only kstuff-14xx.elf comes down - the held build is the Update's to replace"
# PERTURBED: (4.0.2) a Get that delivers fetches the main build no console it goes to takes -> t_fw_get "fw: ...and not kstuff.elf, which no console it goes to takes", "fw: a queued Get takes the consoles its own deliveries go to"
# PERTURBED: (4.0.2) a Get downloads a build this PC holds proven -> t_fw_get "fw: ...nor kstuff-14xx.elf again when this PC's copy proves the release by its checksum"
# PERTURBED: (4.0.2) a queued Get's consoles not read from its own deliveries -> t_fw_get "fw: a queued Get takes the consoles its own deliveries go to (14.42 here) - not every console of the house"
# PERTURBED: (4.0.2) a Get's answer calls the build for another firmware a file it needs -> t_fw_get "fw: a first Get brings both builds, and says the second is the build for firmware 14.00-14.42"
# PERTURBED: (4.0.2) an Update that delivers brings no build for another firmware (no _pl_variant_plan in _payloads_update) -> t_fw_update "fw: an Update that delivers to a PS5 on 14.42 brings kstuff-14xx.elf - this PC's kstuff.elf v1.06 proves the release"
# PERTURBED: (4.0.2) an Update that delivers fetches the main build no console it goes to takes -> t_fw_update "fw: ...and not kstuff.elf, which no console it goes to takes - an older one here stays as it is"
# PERTURBED: (4.0.2) download_asset lands every build under the entry's one name; a download replaces the other build's file [companion/payloads.py] -> t_fw_get "fw: the 14.xx build is downloaded beside kstuff.elf under its own name - the 13.60 build is not replaced"
# PERTURBED: (4.0.2) teach_pairs names a variant to any console [companion/payloads.py] -> t_fw_teach "fw: kstuff-14xx.elf's v1.06 is taught to a PS5 on 14.42 only"
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
_CFG_DIR = tempfile.mkdtemp(prefix="pms-deliver-cfg-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
sys.path.insert(0, os.path.join(ROOT, "companion"))
import server as S                                                  # noqa: E402
P = S.payload_engine

fails = []
n = [0]


# NOTHING IN THIS SUITE REACHES THE NETWORK. A request no stand-in caught fails at once, by name,
# instead of waiting on an address that belongs to nobody (a perturbed lane that reaches past its
# stand-ins must not go looking for a console). A test that wants a stand-in HTTP layer stubs this.
def _no_network(url, *a, **k):
    raise OSError("test_pl_deliver: no network (%s)" % (getattr(url, "full_url", url),))


P.urllib.request.urlopen = _no_network


def ok(cond, what, why=""):
    n[0] += 1
    if not cond:
        fails.append(what)
        print("  FAIL: %s%s" % (what, (" - " + str(why)[:500]) if why else ""))


def tids(d):
    """The fleet ids of a press answer's `targets` - {id, name, fw} each since 4.0.3 (CONTRACT 1.3)."""
    return [t.get("id") if isinstance(t, dict) else t for t in ((d or {}).get("targets") or [])]


# ---- stand-ins ---------------------------------------------------------------------------------
class FakeBridge(object):
    def __init__(self, c, plat, apps=None):
        self.c, self.ip, self.name, self._plat = c, c["ip"], c["name"], plat
        self._apps = apps or []
        self.writes = []
        self.loaded = []
        self.invalidated = 0

    def is_ps4(self):
        return self._plat == "PS4"

    def platform_id(self):
        return self._plat.lower()

    def console_apps(self, force=False):
        return list(self._apps)

    def invalidate_apps(self):
        self.invalidated += 1

    def fs_write(self, path, data, timeout=0, size=None):
        self.writes.append((path, data if isinstance(data, bytes) else b"<stream>"))
        return True

    def fs_list(self, path, timeout=0):
        return []

    def console_icon(self, tid, fresh=False):
        return False

    def spawn_status(self):
        return {"ok": True, "busy": False}

    def already_installed(self, kind, tid, version="", content_id="", pkg_bytes=0):
        return getattr(self, "_already", "")

    @property
    def pldmgr(self):
        return None


class NoWorkQueue(S.Queue):
    """The real Queue - its lock, add, add_or_join, retry, cancel - with no worker threads."""
    def _grow_workers(self, n):
        self._workers = n


CFG = {"queue": {"max_parallel": 1}, "companion": {"port": 8710}, "ftp": {"port": 2121},
       "consoles": [{"id": "ps5", "name": "PS5", "ip": "10.250.0.5", "platform": "ps5",
                     "console_id": "cid5"},
                    {"id": "ps4", "name": "PS4", "ip": "10.250.0.4", "platform": "ps4",
                     "console_id": "cid4"}],
       "device": {"id": "test", "name": "TEST-PC"}}


def make_server(apps4=None, apps5=None):
    fleet = S.Fleet(CFG)
    fleet.bridges = {"ps5": FakeBridge(fleet.consoles[0], "PS5", apps5),
                     "ps4": FakeBridge(fleet.consoles[1], "PS4", apps4)}
    q = NoWorkQueue(fleet, {}, CFG)
    lib = S.__dict__.get("Library")
    srv = type("Srv", (), {})()
    srv.cfg, srv.fleet, srv.queue = CFG, fleet, q
    srv.library = type("Lib", (), {"file_registry": {}, "file_sizes": {}, "games": [], "gen": 0})()
    # The install lane's mirror lookup: this PC serves every homebrew itself (SERVE_PREFIX keys).
    srv.engine = type("Eng", (), {"sources": [], "resolve": lambda self, fn: (None, None, None)})()
    srv.pl_gen = 0
    srv._pl_child_facts = S.collections.OrderedDict()
    q.server = srv
    fleet.server = srv
    del lib
    return srv


def api2_answer(plat, cid, state, **top):
    # EVERY CONSOLE OF THESE SUITES IS ON 13.60 OR BELOW (4.0.2): it says its firmware as a 4.0.2 shop does, so every
    # check here - the shipped catalogue's kstuff, HENs and loaders with their firmware ranges included - is a check
    # that such a console behaves exactly as with 4.0.1. fw="" makes one that does not say (t_fw_* do).
    doc = {"ok": True, "on_console": True, "platform": plat, "console": cid,
           "shop_version": "3.99.5", "api": 2, "sig": "s-%s" % cid, "usig": "u-%s" % cid,
           "fw": "13.60" if str(plat).upper() == "PS5" else "13.52",
           "boot": 1792888611, "up": 6000, "fp_pending": 0, "game": "", "busy": 0, "job": None,
           "restarts": [], "state": dict({"live": [], "live_asked": [], "have": [], "kept": [],
                                          "taken": [], "apps": []}, **state)}
    doc.update(top)
    return doc


ANSWERS = {}


def fake_console_state(ip, timeout=6.0, **kw):
    a = ANSWERS.get(ip)
    return P.parse_console_doc(json.loads(json.dumps(a))) if a else None


# WHO ANSWERS /api/health IS WHO ANSWERS AT ALL: what this PC does later asks that once per console and look.
_REAL_CONSOLE_PROBE = S.console_probe            # (4.0.2: t_fw_health_seen drives the real one, with no network)
S.console_probe = lambda ip, timeout=1.5: ({"on_console": True, "console_id": ANSWERS[ip].get("console") or ""}
                                           if ANSWERS.get(ip) else None)


SAVED = {}


def stub(obj, name, value):
    SAVED.setdefault((obj, name), getattr(obj, name))
    setattr(obj, name, value)


def unstub():
    for (obj, name), v in SAVED.items():
        setattr(obj, name, v)
    SAVED.clear()


# ---- the catalogue rows the cases use -----------------------------------------------------------
_TMP = tempfile.mkdtemp(prefix="pms-deliver-")
_PKG = os.path.join(_TMP, "IV0000-BGEN00070_00-RARCH00000000000.pkg")
with io.open(_PKG, "wb") as f:
    f.write(b"\x7fCNT" + b"\x00" * 4092)
_PKG_SHA = P.sha256(_PKG)
RARCH = {"id": "BGEN00070", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00070",
         "file": os.path.basename(_PKG), "asset": "BGEN00070", "size": 4096,
         "version": "1.22.2", "version_from": "", "shape": "pkg", "ext": ".pkg", "port": 0,
         "app_version": "1.22.2", "have": True, "sha256": _PKG_SHA, "repo": "gen04177/rarch-ps4",
         "title": "RArch", "path": "Homebrews/PS4/RArch/" + os.path.basename(_PKG)}


def catalogue(items):
    return lambda cfg, web: ({"items": [dict(i) for i in items]}, "sig")


# =================================================================================================
def t_resolve_and_install_target():
    """E1/C1: the PS4 named by its console id reaches _install as "ps4" while the PS5 is awake."""
    srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.1", "install_status": 0}])
    ok(srv.fleet.resolve("cid4") == "ps4" and srv.fleet.resolve("ps5") == "ps5"
       and srv.fleet.resolve("nobody") is None and srv.fleet.resolve("all") is None,
       "Fleet.resolve maps a console id to its fleet id, and guesses nothing with two consoles")
    one = S.Fleet({"consoles": [CFG["consoles"][0]], "ftp": {"port": 2121}})
    ok(one.resolve("whatever") == "ps5", "...and keeps the single-console fallback")
    ok(all(c.get("console_id") for c in S.consoles_from_cfg(CFG)),
       "consoles_from_cfg carries console_id")
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"],
                                                        "live_asked": ["ftpsrv", "nanodns"]})
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {})
    seen = []
    h = S._DetachedHandler(srv)
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([RARCH]))
    stub(P, "local_path", lambda cfg, it: _PKG if it.get("id") == "BGEN00070" else None)
    stub(P, "known_versions", lambda root=None: {})
    try:
        h._install = lambda body: (seen.append(dict(body)) or
                                   {"ok": True, "ids": ["job-77"], "consoles": [body["console"]]})
        # THE PS5 IS THE AWAKE ONE: the old fallback (_console_for_request) would pick it.
        srv.fleet.status = lambda: [{"id": "ps5", "online": True}, {"id": "ps4", "online": False}]
        r = h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "cid4",
                                 "tag": "rarch-v1.22.2-15", "sha": _PKG_SHA})
        doc = r[0] if isinstance(r, tuple) else r
        ok(seen and seen[0].get("console") == "ps4",
           "a delivery naming the PS4 by its console id reaches _install with the PS4's fleet id",
           repr([s.get("console") for s in seen]))
        ok(doc.get("console") == "ps4" and doc.get("console_id") == "cid4",
           "...and the answer names the console both ways", repr(doc)[:300])
        steps = doc.get("steps") or []
        ok(any(s.get("k") == "install" and s.get("child") == "job-77" for s in steps),
           "...and its install step points at the install row it queued", repr(steps))
        f = srv._pl_child_facts.get("job-77") or {}
        ok(f.get("sha") == _PKG_SHA and f.get("tag") == "rarch-v1.22.2-15"
           and f.get("console") == "ps4",
           "B2: the facts of the handed-over bytes are recorded for that install", repr(f))
    finally:
        unstub()


def t_child_facts_written():
    """B2: _finished_installing writes the recorded facts, even after this PC's copy changed."""
    srv = make_server()
    q = srv.queue
    srv._pl_child_facts["job-5"] = {"tid": "BGEN00070", "plat": "PS4", "console": "ps4",
                                    "tag": "rarch-v1.22.2-15", "sha": "ab" * 32, "eboot": "",
                                    "by": "pc"}
    wrote = []
    stub(P, "note_taken_on_console", lambda b, it, tag, **kw: wrote.append((it, tag, kw)) or True)
    stub(P, "live_catalog", catalogue([RARCH]))
    try:
        q._finished_installing({"id": "job-5", "console": "ps4", "title_id": "BGEN00070",
                                "taken_tag": "something-else"})
        for _ in range(50):
            if wrote:
                break
            time.sleep(0.02)
        ok(wrote and wrote[0][1] == "rarch-v1.22.2-15" and wrote[0][2].get("sha") == "ab" * 32
           and wrote[0][2].get("by") == "pc" and wrote[0][2].get("host") == "TEST-PC",
           "the TAKEN note carries the recorded tag, sha, by=pc and this PC's name",
           repr(wrote))
        # A GAME (no catalogue row) WITH NO FACTS GETS NOTHING.
        del wrote[:]
        q._finished_installing({"id": "job-6", "console": "ps4", "title_id": "CUSA00001"})
        time.sleep(0.2)
        ok(not wrote, "...and a game installed from anywhere else gets no note", repr(wrote))
    finally:
        unstub()


def t_add_or_join():
    """C2 step 3: one row for two presses, the join, the normalisation, then_done."""
    srv = make_server()
    it = {"id": "smp", "platform": "PS5", "title": "SMP"}
    t1 = [{"what": "deliver", "body": {"console": "ps5"}}]
    t2 = [{"what": "deliver", "body": {"console": "ps4"}}]
    # TWO WINDOWS AT ONCE: the find-add-join must be one critical section.
    real_match = []
    out = []
    barrier = threading.Barrier(2)

    def press(thn):
        barrier.wait()
        out.append(S.queue_fetch(srv, it, "update", {"deliver": 1}, then=thn))
    ths = [threading.Thread(target=press, args=(x,)) for x in (t1, t2)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    rows = [r for r in srv.queue.snapshot() if r.get("lane") == "fetch"]
    ok(len(rows) == 1, "two presses together make ONE download row", len(rows))
    joined = [o for o in out if o.get("already_running")]
    ok(len(joined) == 1 and joined[0].get("joined") in (["ps4"], ["ps5"]),
       "...and the second press joins it with its own console", repr(out))
    thn = rows[0]["fetch"]["then"]
    ok(sorted((e["body"]["console"] for e in thn)) == ["ps4", "ps5"],
       "...so both consoles are delivered to", repr(thn))
    # A ROW THAT HAS STARTED ITS LAST DELIVERY TAKES NO MORE.
    # REWRITTEN 4.0.0: a press that met such a row was answered "already downloading" and forgotten. One the row already
    # carries out still joins it; any other gets a row of its own.
    srv.queue.tasks[rows[0]["id"]]["fetch"]["then_done"] = True
    r3 = S.queue_fetch(srv, it, "update", {"deliver": 1}, then=t1)
    r4 = S.queue_fetch(srv, it, "update", {"deliver": 1},
                       then=[{"what": "deliver", "body": {"console": "ps9"}}])
    ok(r3.get("already_running") and r3.get("job_id") == rows[0]["id"] and r3.get("joined") == []
       and not r4.get("already_running") and r4.get("job_id") != rows[0]["id"],
       "...and a row that has begun its last delivery takes no other press: that one has a row of its own", repr((r3, r4)))
    # THE SHAPES (C2): None is [], the 3.99.4 dict is [that dict].
    ok(S._norm_then(None) == [] and S._norm_then({"what": "send", "body": {}}) ==
       [{"what": "send", "body": {}}] and S._norm_then([{"what": "deliver"}, {}, 3]) ==
       [{"what": "deliver"}], "then=None, a dict then and a list are normalised", "")
    srv2 = make_server()
    S.queue_fetch(srv2, it, "get", {}, then=None)
    S.queue_fetch(srv2, {"id": "x", "platform": "PS5"}, "get", {},
                  then={"what": "install", "body": {"id": "x"}})
    _rows = {r["fetch"]["id"]: r for r in srv2.queue.snapshot()}
    ok(_rows["smp"]["fetch"]["then"] == [] and _rows["x"]["fetch"]["then"] ==
       [{"what": "install", "body": {"id": "x"}}],
       "...as queue_fetch stores them", repr({k: v["fetch"]["then"] for k, v in _rows.items()}))
    ok("phb" not in _rows["smp"], "a plain download row is the 3.99.4 row until it ends")
    del real_match
    # PERTURBED: the two-step find-then-add that this replaced makes two rows under the same race.
    srv3 = make_server()
    real = srv3.queue.add_or_join

    def racy(match, task, join=None):
        for i in list(srv3.queue.order):
            t = srv3.queue.tasks[i]
            if t.get("state") not in S.Queue.TERMINAL and match(t):
                return i, (join(t) if join else []), True
        time.sleep(0.05)                                     # the window two presses fall into
        return srv3.queue.add(task), None, False
    srv3.queue.add_or_join = racy
    out3 = []
    b3 = threading.Barrier(2)

    def press3(thn):
        b3.wait()
        out3.append(S.queue_fetch(srv3, it, "update", {"deliver": 1}, then=thn))
    ths = [threading.Thread(target=press3, args=(x,)) for x in (t1, t2)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    srv3.queue.add_or_join = real
    ok(len([r for r in srv3.queue.snapshot() if r.get("lane") == "fetch"]) == 2,
       "(perturbed: without one critical section the same race makes two rows)")


def t_run_fetch_cancel_and_retry():
    """C2: the then-list walked by index; a Cancel between targets; a Retry of what failed."""
    srv = make_server()
    q = srv.queue
    it = {"id": "smp", "platform": "PS5", "title": "ShadowMountPlus"}
    S.queue_fetch(srv, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "smp", "console": "ps5"}},
                        {"what": "deliver", "body": {"id": "smp", "console": "ps4"}}],
                  targets=["ps5", "ps4"])
    t = q.tasks[q.order[-1]]
    asked = []

    def fake_update(self, body):
        return {"ok": True, "tag": "1.7beta7", "sha256": "cd" * 32, "message": "Updated.",
                "skipped": False, "proven": True}

    def fake_peer(peer, action, body, timeout=900):
        asked.append((action, body.get("console"), body.get("tag"), body.get("sha"),
                      body.get("_job")))
        t["cancel"] = True                                   # Cancel pressed during target 1
        return {"ok": True, "outcome": "staged", "staged_how": "idle", "next": "",
                "steps": [{"k": "deliver", "state": "done"}, {"k": "note", "state": "done"}]}
    stub(S._DetachedHandler, "_payloads_update", fake_update)
    stub(P, "ask_peer", fake_peer)
    try:
        q._run_fetch(t)
    finally:
        unstub()
    ok(len(asked) == 1 and asked[0][:4] == ("deliver", "ps5", "1.7beta7", "cd" * 32)
       and asked[0][4] == t["id"],
       "the first target is delivered with the release and the sha the download proved",
       repr(asked))
    st = t["phb"]["steps"]
    ok(any(s.get("k") == "deliver" and s.get("console") == "ps4" and s.get("state") == "skipped"
           and s.get("why") == "canceled" for s in st),
       "a Cancel between targets skips the rest, saying why", repr(st))
    ok(t["fetch"].get("then_done") is True, "...and the row takes no more joins", "")
    # B2: A DOWNLOAD THAT PROVED NOTHING (no checksum) DELIVERS NO TAG.
    srv_u = make_server()
    S.queue_fetch(srv_u, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "smp", "console": "ps5"}}])
    tu = srv_u.queue.tasks[srv_u.queue.order[-1]]
    asked_u = []
    stub(S._DetachedHandler, "_payloads_update",
         lambda self, body: {"ok": True, "tag": "1.7beta7", "sha256": "cd" * 32,
                             "message": "Updated.", "proven": False})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: (
        asked_u.append(body.get("tag")) or {"ok": True, "outcome": "staged", "steps": []}))
    try:
        srv_u.queue._run_fetch(tu)
    finally:
        unstub()
    ok(asked_u == [None], "B2: a download with no checksum to prove it delivers no tag", asked_u)
    # A CONSOLE THAT WENT QUIET BEFORE ITS TURN: not sent to, not failed - and owed (tools/test_owed.py).
    # REWRITTEN 4.0.0: the row's outcome was "downloaded", then "skipped" with "press Update again when it is on". It
    # goes there by itself, so the row waits.
    srv_q = make_server()
    S.queue_fetch(srv_q, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "smp", "console": "ps5"}}])
    tq = srv_q.queue.tasks[srv_q.queue.order[-1]]
    stub(S._DetachedHandler, "_payloads_update", fake_update)
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: {
        "ok": False, "error_code": "console-not-answering", "message": "not answering"})
    try:
        srv_q.queue._run_fetch(tq)
    finally:
        unstub()
    ok(any(s.get("state") == "skipped" and s.get("why") == "console-not-answering"
           for s in tq["phb"]["steps"]) and tq["phb"]["next"] == "console-off"
       and tq["phb"]["outcome"] == "waits" and tq["state"] == "playable"
       and [e["why"] for e in S.pl_owed(srv_q).values()] == ["console-off"],
       "a console that stopped answering before its turn is never failed: the row waits, and it is owed",
       repr(tq.get("phb"))[:300])
    # RETRY: only the console whose delivery did not finish is sent to again.
    t["state"] = "error"
    t["phb"]["steps"] = [{"k": "download", "state": "done"},
                         {"k": "deliver", "console": "ps5", "state": "done"},
                         {"k": "deliver", "console": "ps4", "state": "error"}]
    q.retry(t["id"])
    ok([e["body"]["console"] for e in t["fetch"]["then"]] == ["ps4"]
       and t["fetch"]["then_done"] is False and t["state"] == "queued",
       "a Retry replays only the targets whose delivery did not finish",
       repr(t["fetch"]["then"]))
    # OUTCOMES (D1).
    ok(S._phb_outcome({"per": {"ps5": {"outcome": "current"}, "ps4": {"outcome": "current"}},
                       "steps": []})[0] == "current"
       and S._phb_outcome({"per": {"a": {"outcome": "failed"}, "b": {"outcome": "staged"}},
                           "steps": []})[0] == "partial"
       and S._phb_outcome({"per": {"a": {"outcome": "failed"}}, "steps": []})[0] == "failed"
       and S._phb_outcome({"per": {}, "steps": [{"k": "deliver", "next": "console-off"}]}) ==
       ("downloaded", "console-off", "", "")
       and S._phb_outcome({"per": {"a": {"outcome": "staged", "next": "start-helper",
                                         "helper": "x.elf"},
                                   "b": {"outcome": "staged", "next": "after-game"}},
                           "steps": []})[1] == "after-game",
       "the row's outcome and the first `next` by D1's order")


def t_step0_no_place_no_partners():
    """C2 step 0: with deliver:1, Get and Update call neither _place_ours nor
    _pl_partner_fetches - at the press or in the job."""
    srv = make_server()
    ANSWERS.clear()
    calls = []
    ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True,
            "file": "PKG-MUTANT-SHOP.elf", "repo": "XavyProd-Git/pkg-mutant-shop",
            "title": "PKG MUTANT SHOP", "have": True, "version": "3.99.4", "shape": "elf",
            "path": "Payloads/PS5/x/PKG-MUTANT-SHOP.elf"}
    h = S._DetachedHandler(srv)
    stub(P, "live_catalog", catalogue([ours]))
    stub(P, "console_state", fake_console_state)
    stub(S._DetachedHandler, "_place_ours", lambda self, it, **kw: calls.append("place") or "")
    stub(S._DetachedHandler, "_pl_partner_fetches",
         lambda self, it, mode, body: calls.append("partners") or "")
    rel = {"tag": "v3.99.5", "assets": [{"name": "PKG-MUTANT-SHOP.elf", "size": 9,
                                         "digest": "sha256:" + "ee" * 32, "url": "u"}]}
    stub(P, "upstream_lanes", lambda it, **kw: (dict(rel), []))
    stub(P, "download_asset", lambda cfg, it, a, **kw: (True, "Updated.", "3.99.5"))
    stub(P, "running_exe", lambda: "")
    stub(P, "local_path", lambda cfg, it: None)
    try:
        for fn in (h._payloads_update, h._payloads_get):
            r = fn({"id": "pkg-mutant-shop", "platform": "PS5", "async": 1, "deliver": 1,
                    "console": "ps5", "force": 1})
            r = fn({"id": "pkg-mutant-shop", "platform": "PS5", "_job": 1, "deliver": 1,
                    "force": 1})
            doc = r[0] if isinstance(r, tuple) else r
            ok(doc.get("ok"), "%s with deliver:1 runs" % fn.__name__, repr(doc)[:300])
        ok(not calls, "with deliver:1, Get and Update call neither _place_ours nor "
                      "_pl_partner_fetches", repr(calls))
        r = h._payloads_update({"id": "pkg-mutant-shop", "platform": "PS5", "_job": 1})
        ok("place" in calls, "(...while an Update without deliver still places ours, as before)",
           repr(calls))
    finally:
        unstub()


def t_reinstall_rows():
    """CONTRACT 0.4 item 1 and the expect_deliver rows of update_rows_cases.json."""
    doc = json.load(io.open(os.path.join(HERE, "fixtures", "update_rows_cases.json"),
                            encoding="utf-8"))
    rows = [c for c in doc.get("cases_3995") or [] if c.get("expect_deliver")]
    ok(len(rows) >= 2, "update_rows_cases.json has its expect_deliver rows", len(rows))
    for c in rows:
        e = c["expect_deliver"]
        srv = make_server(apps4=c.get("apps") or [])
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = json.loads(json.dumps(c["answer"]))
        ANSWERS["10.250.0.4"]["console"] = "cid4"
        sent = []
        it = dict(c["item"], title=c["item"].get("title") or "RArch", path=RARCH["path"])
        h = S._DetachedHandler(srv)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([it]))
        stub(P, "local_path", lambda cfg, x: _PKG)
        stub(P, "known_versions", lambda root=None: {})
        dig = c["release"]["assets"][0]["digest"].split(":", 1)[1]
        answer = e.get("installer_answers")

        def fake_install(body, _a=answer):
            sent.append(dict(body))
            if _a == "already_installed" and not body.get("reinstall"):
                return {"ok": True, "skipped": True, "ids": [], "reason": "already_installed",
                        "message": "RArch is already installed on PS4"}
            return {"ok": True, "ids": ["job-31"], "consoles": [body.get("console")]}
        h._install = fake_install
        try:
            r = h._payloads_deliver({"id": it["id"], "platform": "PS4", "console": "ps4",
                                     "tag": c["release"]["tag"], "sha": dig})
        finally:
            unstub()
        d = r[0] if isinstance(r, tuple) else r
        got_re = int((sent[0] if sent else {}).get("reinstall") or 0)
        got_force = int(bool((sent[0] if sent else {}).get("force")))
        ok(got_re == int(e.get("install_reinstall") or 0),
           "%s: reinstall %s" % (c["id"], e.get("install_reinstall")), repr(sent))
        if "install_force" in e:
            ok(got_force == int(e["install_force"]), "%s: force %s" % (c["id"], e["install_force"]))
        if e.get("next"):
            ok(d.get("next") == e["next"], "%s: next %s" % (c["id"], e["next"]), repr(d)[:400])
        if e.get("next_is_not"):
            ok(d.get("next") != e["next_is_not"], "%s: next is not %s" % (c["id"],
                                                                         e["next_is_not"]))
        if e.get("outcome_is_not"):
            ok(d.get("outcome") != e["outcome_is_not"],
               "%s: outcome is not %s" % (c["id"], e["outcome_is_not"]), d.get("outcome"))
        if e.get("step"):
            st = [s for s in d.get("steps") or [] if s.get("k") == "install"]
            ok(st and st[-1].get("state") == e["step"] and (not e.get("why")
                                                             or st[-1].get("why") == e["why"]),
               "%s: the install step is %s (%s)" % (c["id"], e["step"], e.get("why")), repr(st))


def t_install_reinstall_is_narrow():
    """_install: reinstall skips the already-installed refusal and keeps the space check."""
    srv = make_server()
    key = "PMS-HOMEBREW/PS4-BGEN00070.pkg"
    srv.library.file_registry[key] = _PKG
    srv.library.file_sizes[key] = 4096
    b4 = srv.fleet.bridges["ps4"]
    b4._already = "RArch is already installed on PS4"
    h = S._DetachedHandler(srv)
    body = {"install_key": key, "name": "RArch", "title_id": "BGEN00070", "kind": "base",
            "version": "1.22.2", "size": 4096, "console": "ps4", "mode": "queued"}
    r = h._install(dict(body))
    d = r[0] if isinstance(r, tuple) else r
    ok(d.get("skipped") and d.get("reason") == "already_installed",
       "without reinstall, _install still refuses the same version", repr(d)[:200])
    space = []
    h._space_refusal = lambda body, targets: space.append(1) or "no room"
    r = h._install(dict(body, reinstall=1))
    d = r[0] if isinstance(r, tuple) else r
    ok(not d.get("skipped") and d.get("error") == "no_space" and space,
       "reinstall passes that refusal and nothing else: the space check still answers",
       repr(d)[:200])
    del space[:]
    h._space_refusal = lambda body, targets: None
    r = h._install(dict(body, reinstall=1))
    d = r[0] if isinstance(r, tuple) else r
    tasks = [t for t in srv.queue.snapshot() if t.get("lane") == "install"]
    ok(d.get("ok") and tasks and tasks[-1].get("force") is False,
       "...and the queued task carries no force, so the live-install guard stays on",
       repr(tasks[-1:]))


SMP = {"id": "shadowmountplus", "kind": "payload", "platform": "PS5", "file": "shadowmountplus.elf",
       "asset": "shadowmount", "size": 2517224, "version": "1.7beta6-fix2",
       "version_from": "release", "shape": "elf", "port": 10101, "on_update": "restart",
       "game_guard": True, "same_size": True, "have": True, "title": "ShadowMountPlus",
       "repo": "drakmor/ShadowMountPlus", "sha256": "ec" * 32}


def t_list_a6():
    """A6: the PC's /api/payloads carries pc and con per row, the doc keys, ?sig= and E4."""
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
        "live": ["shadowmountplus.elf"], "live_x": [{"n": "shadowmountplus", "pid": 104}],
        "live_asked": ["shadowmountplus"],
        "pm": [{"n": "shadowmountplus", "slot": "shadowmountplus", "f": "shadowmountplus.elf",
                "layout": 2, "primary": True, "s": 2517224, "m": 1792107604, "sha": "ec" * 32,
                "rv": "1.7beta6-fix2", "vf": "known"}]})
    h = S._DetachedHandler(srv)
    h.path = "/api/payloads?console=ps5"
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([SMP]))
    stub(P, "local_path", lambda cfg, it: None)
    stub(P, "live_ports", lambda ip, ports, timeout=0.9: (_ for _ in ()).throw(
        AssertionError("an api:2 console is not port-swept")))
    try:
        r = h._payloads_list({})
        d = r[0] if isinstance(r, tuple) else r
        row = (d.get("items") or [{}])[0]
        con = row.get("con") or {}
        ok(d.get("api") == 2 and d.get("console") == "ps5" and d.get("console_id") == "cid5"
           and d.get("console_api") == 2 and d.get("console_answered") is True
           and d.get("pc_name") == "TEST-PC" and d.get("fsig") and d.get("csig"),
           "A6: the doc says which console, what it answered and through which PC",
           repr({k: d.get(k) for k in ("api", "console", "console_id", "console_api",
                                       "console_answered", "pc_name")}))
        ok(d.get("can_add") is True, "...and that this PC takes a file sent to it, so the page offers it only then")
        ok(con.get("running") is True and con.get("version") == "1.7beta6-fix2"
           and con.get("version_from") == "running" and con.get("console") == "ps5"
           and row.get("live") is True and row.get("pc") == {"held": False},
           "...each row carries the console's facts and this PC's copy; `live` is the console's",
           repr({k: con.get(k) for k in ("running", "version", "version_from", "console")}))
        r2 = h._payloads_list({"sig": [d.get("sig")]})
        d2 = r2[0] if isinstance(r2, tuple) else r2
        ok(d2.get("unchanged") is True and d2.get("api") == 2 and "items" not in d2,
           "?sig= with nothing moved answers unchanged and sends no document", repr(d2)[:200])
        # E4: THE CONSOLE GOES SILENT - its last good answer, labelled, and the signature moves.
        ANSWERS.clear()
        srv._pl_state_cache.clear()
        srv._pl_probe_cache.clear()
        r3 = h._payloads_list({"sig": [d.get("sig")]})
        d3 = r3[0] if isinstance(r3, tuple) else r3
        c3 = ((d3.get("items") or [{}])[0]).get("con") or {}
        ok(not d3.get("unchanged") and d3.get("console_answered") is False
           and c3.get("answered") is False and c3.get("version") == "1.7beta6-fix2"
           and isinstance(d3.get("console_age_s"), int),
           "E4: a silent console is its last good answer, marked so - and ?sig= notices",
           repr({k: d3.get(k) for k in ("unchanged", "console_answered", "console_age_s")}))
    finally:
        unstub()


def t_queue_mirror():
    """D1.1: a console's own download job is a read-only row here; its buttons reach the job."""
    srv = make_server()
    cst = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job={
        "id": 7, "state": "downloading", "item": "PPSA99810", "platform": "PS5", "pct": 42,
        "done": 10, "total": 20, "ended": 0, "steps": [{"k": "download", "state": "doing"}]}))
    cst["answered"] = True
    srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, cst)}
    h = S._DetachedHandler(srv)
    stub(P, "live_catalog", catalogue([{"id": "PPSA99810", "platform": "PS5",
                                        "title": "PSBox", "kind": "homebrew"}]))
    calls = []
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (calls.append((ip, path)) or
                                                                      (200, {"ok": True})))
    try:
        rows = h._pl_console_rows()
        ok(len(rows) == 1 and rows[0]["id"] == "ps5-dl-7" and rows[0]["lane"] == "console-fetch"
           and "title_id" not in rows[0] and rows[0]["state"] == "transferring"
           and rows[0]["name"] == "PSBox" and rows[0]["phb"]["steps"],
           "the console's job is mirrored as one row, with its steps and no title id",
           repr(rows)[:300])
        r = h._pl_console_row_verb("ps5", 7, "cancel")
        ok(calls == [("10.250.0.5", "/api/download/cancel?job=7")],
           "its cancel asks that console to cancel THAT job only", repr(calls))
        r = h._pl_console_row_verb("ps5", 7, "retry")
        d = r[0] if isinstance(r, tuple) else r
        ok(d.get("ok") is False and "tile" in str(d.get("error")), "...retry is refused", repr(d))
        h._pl_console_row_verb("ps5", 7, "dismiss")
        ok(not h._pl_console_rows(), "...dismiss hides it on this PC")
        cst["job"]["id"] = 8
        ok(len(h._pl_console_rows()) == 1, "...until the console's next job")
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 40, None, None, None, cst)}
        ok(not h._pl_console_rows(), "...and nothing older than 30 s is mirrored")
        # A JOB THAT NAMES NO ITEM IS THIS PC'S OWN MOUNT-LANE PULL, already its own row (D1.1).
        cst["job"] = {"id": 9, "state": "downloading", "item": "", "pct": 5, "done": 1,
                      "total": 2, "ended": 0, "steps": []}
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, cst)}
        ok(not h._pl_console_rows(), "...and a console job that names no item is never mirrored")
    finally:
        unstub()


def t_release_route():
    """E7: what this PC knows a project released, from its cache alone."""
    srv = make_server()
    h = S._DetachedHandler(srv)
    saved = dict(P._rel_cache)
    try:
        P._rel_cache["owner/proj"] = {"at": time.time() - 10, "tag": "v2", "lane": "api",
                                      "assets": [{"name": "a.elf", "size": 5,
                                                  "digest": "sha256:" + "ab" * 32, "url": "u"}],
                                      "older": [{"tag": "v1", "assets": []}]}
        P._rel_cache["owner/proj"]["assets"][0]["api_url"] = \
            "https://api.github.com/repos/owner/proj/releases/assets/7"
        P._rel_cache["owner/proj"]["older"][0]["assets"] = [
            {"name": "a.elf", "size": 4, "digest": "", "url": "u1",
             "api_url": "https://api.github.com/repos/owner/proj/releases/assets/6"}]
        d = h._pl_release_cached({"key": ["owner/proj"]})
        ok(d.get("ok") and d.get("tag") == "v2" and d.get("via") == "pc"
           and d.get("assets")[0]["digest"].endswith("ab" * 32) and d.get("older")[0]["tag"] == "v1",
           "E7: a cached release is answered from the cache, via the PC", repr(d)[:200])
        # A CONSOLE TAKES THE ANSWER ONLY WHEN IT CAN FETCH EVERY FILE IN IT: GitHub's
        # browser_download_url is on github.com, which neither console's TLS reaches, so each asset
        # carries its API link too - and the console reads the top-level assets before `older`.
        ok(d["assets"][0].get("api_url") == "https://api.github.com/repos/owner/proj/releases/assets/7"
           and d["older"][0]["assets"][0].get("api_url", "").endswith("/assets/6"),
           "E7: every asset carries its api_url, the link a console can fetch", repr(d)[:300])
        _txt = json.dumps(d)
        ok(list(d)[:3] == ["ok", "tag", "assets"] and _txt.find('"assets"') < _txt.find('"older"'),
           "...and the answer reads ok, tag, assets, before any older release", list(d))
        ok(h._pl_release_cached({"key": ["nobody/asked"]}) == {"ok": False, "cached": False},
           "...and one this PC never asked about says so")
    finally:
        P._rel_cache.clear()
        P._rel_cache.update(saved)


def t_walk_back_and_marker():
    """F3: the newest release with no file for an item walks back; a marker refusal names itself."""
    it = {"id": "XCLD00003", "asset": "-publico", "ext": ".pkg", "platform": "PS4",
          "kind": "homebrew", "repo": "asp11edgr/XCloud4"}
    rel = {"tag": "v1.2.0-lab", "lane": "api", "assets": [{"name": "XCloud4-v1.2.0-lab.pkg"}],
           "older": [{"tag": "v1.1.0-beta", "assets": [{"name": "XCloud4-v1.1.0-beta-publico.pkg",
                                                        "url": "u"}]}]}
    back = P.walk_back(rel, it)
    ok(back and back["tag"] == "v1.1.0-beta" and back["walked_from"] == "v1.2.0-lab",
       "the newest release that has the item's file is used, saying it walked back", repr(back))
    stub(P, "github_latest", lambda repo, **kw: dict(rel))
    try:
        got, tried = P.upstream_lanes(it)
        ok(got.get("tag") == "v1.1.0-beta" and P.pick_asset(got, it),
           "...through upstream_lanes, the lane every press uses", repr(got)[:200])
    finally:
        unstub()
    # THE MARKER REFUSAL: logged by name, the transfer counted whole, a fresh folder not left.
    wd = tempfile.mkdtemp(prefix="pms-marker-")
    cfg = {"payloads": {"source": wd}}
    item = {"id": "ps5-linux-loader", "title": "PS5 Linux loader", "kind": "payload",
            "platform": "PS5", "marker": "SCK>B1-patch_hv-done",
            "dest_dir": "Payloads/PS5/PS5 Linux loader"}
    said = []

    def fake_fetch(url, part, **kw):
        with io.open(part, "wb") as f:
            f.write(b"\x7fELF" + b"\x00" * 64 + b"Welcome to ps5-linux-loader")
        return True, 72, {"lane": "py"}
    stub(P, "fetch_file", fake_fetch)
    stub(P, "source_root", lambda cfg: wd)
    try:
        info = {}
        okd, msg, _v = P.download_asset(cfg, item, {"name": "ps5-linux-loader.elf", "url": "u"},
                                        log=said.append, info=info)
    finally:
        unstub()
    ok(not okd and info.get("code") == "not-the-project" and info.get("got_all") is True,
       "a download without the project's marker is refused, and reads as finished", repr(info))
    ok(any("does not carry the marker SCK>B1-patch_hv-done" in s and "catalogue entry needs "
           "updating" in s for s in said), "...the log names the asset and the marker", repr(said))
    ok(not os.path.isdir(os.path.join(wd, "Payloads", "PS5", "PS5 Linux loader")),
       "...and the folder it made for nothing is gone")


def t_ps4_own_copy_c6():
    """C6: after a power cycle the PC leaves its PS4 ELF in GoldHEN's folder only when the
    console's own copy is not newer - and leaves a copy it cannot name yet alone."""
    srv = make_server()
    b4 = srv.fleet.bridges["ps4"]
    wrote = []
    stub(P, "install_ours", lambda b, cfg, it, log=None, src=None: (wrote.append(it["file"])
                                                                    or (True, "/data/payloads/x")))
    stub(P, "ours_version", lambda path: "3.99.5")
    stub(S, "PS4_PAYLOAD_ELF", os.path.join(_TMP, "PKG-MUTANT-SHOP-PS4.elf"))

    def answer(rv, vf, pending=0):
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"gh": [{
            "n": "pkg-mutant-shop", "f": "PKG-MUTANT-SHOP-PS4.elf", "primary": True, "s": 1,
            "m": 1, "sha": "77" * 32, "rv": rv, "vf": vf}]}, fp_pending=pending)
    stub(P, "console_state", fake_console_state)
    try:
        said = []
        answer("3.99.6", "embedded")
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "newer-kept" and not wrote, "a newer copy of ours on the PS4 is left as it is",
           repr((r, wrote, said)))
        answer("3.99.4", "embedded")
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "written" and wrote == ["PKG-MUTANT-SHOP-PS4.elf"],
           "...an older one is replaced by this build", repr((r, wrote)))
        del wrote[:]
        answer("", "embedded")
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "written", "...a copy scanned with no version string counts as older", r)
        del wrote[:]
        answer("", "", pending=3)
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "unnamed-kept" and not wrote
           and any("not named yet - left as it is" in x for x in said),
           "...and one not named yet is waited for, then left, saying so", repr((r, said)))
        ANSWERS.clear()
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "written", "...while a console that reports nothing (older than 3.99.5) gets it, "
                           "as before", r)
        # THIS EXE'S OWN BUILD CANNOT BE READ: a copy the console names is not proven older.
        del wrote[:]
        stub(P, "ours_version", lambda path: "")
        answer("3.99.9", "embedded")
        r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
        ok(r == "unknown-kept" and not wrote,
           "...and a named copy is left alone when this build's own version cannot be read",
           repr((r, wrote)))
    finally:
        unstub()


def t_ours_ps4_by_name():
    """C6 / A1.1: OUR COPY ON A PS4 IS OUR PS4 BUILD, BY ITS NAME. The PS5's build of the shop
    (PKG-MUTANT-SHOP.elf) shares our stem; taken for "the console's own copy", a newer PS5 build
    left GoldHEN's folder with no PS4 build at all for the next power cycle."""
    srv = make_server()
    b4 = srv.fleet.bridges["ps4"]
    wrote = []
    stub(P, "install_ours", lambda b, cfg, it, log=None, src=None: (wrote.append(it["file"])
                                                                    or (True, "/data/payloads/x")))
    stub(P, "ours_version", lambda path: "3.99.5")
    stub(S, "PS4_PAYLOAD_ELF", os.path.join(_TMP, "PKG-MUTANT-SHOP-PS4.elf"))
    ps5 = {"n": "pkg-mutant-shop", "f": "PKG-MUTANT-SHOP.elf", "primary": False, "s": 9, "m": 9,
           "sha": "a" * 64, "rv": "3.99.9", "vf": "embedded"}
    ps4 = {"n": "pkg-mutant-shop", "f": "PKG-MUTANT-SHOP-PS4.elf", "primary": True, "s": 1, "m": 1,
           "sha": "b" * 64, "rv": "3.99.4", "vf": "embedded"}

    def answer(rows):
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"gh": rows})
    stub(P, "console_state", fake_console_state)
    try:
        for label, rows, want in (
                ("only the PS5's build, newer, not primary", [ps5], "written"),
                # a console that marked it primary all the same (it is the only copy of the stem)
                ("only the PS5's build, newer, even marked primary", [dict(ps5, primary=True)],
                 "written"),
                ("the PS5's build newer, our PS4 build older", [ps5, ps4], "written"),
                ("our PS4 build newer, the PS5's older",
                 [dict(ps5, rv="3.99.1"), dict(ps4, rv="3.99.8")], "newer-kept"),
                ("another PS4-named build of ours, newer, the PS5's newer still",
                 [dict(ps5, rv="4.0.0"), dict(ps4, f="pkg-mutant-shop-ps4-3.99.7.elf",
                                              primary=False, rv="3.99.7")], "newer-kept")):
            del wrote[:]
            answer(rows)
            said = []
            r = S._ps4_leave_our_copy("10.250.0.4", b4, CFG, said.append, wait=0.2, every=0.05)
            ok(r == want and ((wrote == ["PKG-MUTANT-SHOP-PS4.elf"]) == (want == "written")),
               "C6, %s: %s" % (label, want), repr((r, wrote, said)))
    finally:
        unstub()
    # THE PC'S COPY OF GOLDHEN'S PRIMARY RULE IS THE PS4'S OWN (server_ps4.c gh_primary_name and
    # p4_ours_ps4_name, pinned by test_ps4_send_guards): the same names give the same answer.
    g = P.gh_primary_name
    ok(g([("PKG-MUTANT-SHOP.elf", 900), ("PKG-MUTANT-SHOP-PS5.elf", 950)], "pkg-mutant-shop", "")
       == "", "the PS5's builds share our stem and are never our primary", "")
    ok(g([("PKG-MUTANT-SHOP.elf", 900), ("pkg-mutant-shop-ps4-3.99.6.elf", 990),
          ("PKG-MUTANT-SHOP-PS4.elf", 100)], "pkg-mutant-shop", "") == "PKG-MUTANT-SHOP-PS4.elf",
       "...of our PS4 builds, the name GoldHEN starts, however old")
    ok(g([("PKG-MUTANT-SHOP.elf", 999), ("pkg-mutant-shop-ps4-3.99.6.elf", 990)],
         "pkg-mutant-shop", "") == "pkg-mutant-shop-ps4-3.99.6.elf",
       "...else the newest PS4 build, never the newer PS5 one")
    ok(g([("omnipad-ps5.elf", 300), ("OmniPad-PS5-1.0.4.elf", 300)], "omnipad", "")
       == "OmniPad-PS5-1.0.4.elf", "a tie goes to the first by name, whatever the folder lists first")
    ok(g([("ftpsrv-ps4.elf", 5)], "ftpsrv", "x.elf") == "ftpsrv-ps4.elf"
       and g([], "nothing", "x.elf") == "x.elf", "...the one copy, or the caller's name with none")
    names = {"PKG-MUTANT-SHOP-PS4.elf": True, "pkg-mutant-shop_ps4.elf": True,
             "PKG-MUTANT-SHOP-PS4-3.99.6.elf": True, "PKG-MUTANT-SHOP.elf": False,
             "PKG-MUTANT-SHOP-PS5.elf": False, "pkg-mutant-shop-ps4x.elf": False,
             "PKG-MUTANT-SHOP-PS4-PS5.elf": False, "": False}
    bad = [k for k, v in names.items() if P.ours_ps4_name(k) is not v]
    ok(not bad, "our PS4 build by its name: a [-_]ps4 word in any case, and no ps5 word", bad)
    # ...and the api:2 lane names the same copy: the PS5's build is never gh_copy's answer for ours.
    it4 = {"id": "pkg-mutant-shop-ps4", "ours": True, "platform": "PS4", "kind": "payload",
           "file": "PKG-MUTANT-SHOP-PS4.elf"}
    cst = P.parse_console_doc(api2_answer("PS4", "cid4", {"gh": [dict(ps5, primary=True)]}))
    ok(P.gh_copy(None, cst, it4) == "PKG-MUTANT-SHOP-PS4.elf",
       "gh_copy of ours on a 3.99.5 PS4 never answers the PS5's build", P.gh_copy(None, cst, it4))


# WHAT A PAYLOAD BEGINS WITH (64-bit x86-64, no segments): nothing else is sent to a console (payloads.elf_fault).
ELF_HEAD = b"\x7fELF\x02\x01\x01" + b"\x00" * 9 + b"\x03\x00\x3e\x00" + b"\x00" * 44


def t_deliver_payload_apply():
    """C2's payload row against a stand-in 3.99.5 PS5: PB_DIR over the file API, then apply with
    the sha, the record and the slot; restart=1 only when it runs and C3.1 says so; the console's
    restart worker followed to the end."""
    elf = os.path.join(_TMP, "shadowmountplus.elf")
    with io.open(elf, "wb") as f:
        f.write(ELF_HEAD + b"\x01" * 1940)
    esha = P.sha256(elf)
    smp = dict(SMP, sha256=esha, path="Payloads/PS5/ShadowMountPlus/shadowmountplus.elf")

    def answer(running):
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", dict({
            "live_asked": ["shadowmountplus"],
            "have": [{"n": "shadowmountplus.elf", "s": 9, "v": "1.7beta6-fix2", "m": 1,
                      "sha": "ec" * 32, "rv": "1.7beta6-fix2", "vf": "bundle", "ns": "ec" * 32,
                      "by": "boot"}],
            "pm": [{"n": "shadowmountplus", "slot": "shadowmountplus", "f": "shadowmountplus.elf",
                    "layout": 2, "primary": True, "s": 9, "m": 1, "sha": "ec" * 32,
                    "rv": "1.7beta6-fix2", "vf": "known"}]},
            **({"live": ["shadowmountplus.elf"], "live_x": [{"n": "shadowmountplus",
                                                             "pid": 104}]} if running else {})))
    for running in (False, True):
        srv = make_server()
        answer(running)
        calls = []

        def fake_json(ip, path, post=False, timeout=8, _r=running):
            calls.append((path, post))
            if path.startswith("/api/payloads/apply"):
                return 200, {"ok": True, "staged": "/data/pldmgr/payloads/local/shadowmountplus/"
                                                  "shadowmountplus.elf",
                             "restart": "started" if "restart=1" in path else "skipped",
                             "rid": 3 if "restart=1" in path else None, "running": _r,
                             "steps": [{"k": "note", "state": "done"},
                                       {"k": "stage", "state": "done"}]}
            if path.startswith("/api/payloads/restarted"):
                return 200, {"ok": True, "id": 3, "state": "done", "why": "", "msg": ""}
            return 404, None
        h = S._DetachedHandler(srv)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", fake_json)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([smp]))
        stub(P, "local_path", lambda cfg, it: elf)
        stub(P, "known_versions", lambda root=None: {})
        try:
            r = h._payloads_deliver({"id": "shadowmountplus", "platform": "PS5", "console": "ps5",
                                     "tag": "1.7beta7", "sha": esha})
        finally:
            unstub()
        d = r[0] if isinstance(r, tuple) else r
        b5 = srv.fleet.bridges["ps5"]
        ap = [c for c in calls if c[0].startswith("/api/payloads/apply")]
        q = ap[0][0] if ap else ""
        ok(b5.writes and b5.writes[0][0] == "/data/pkg-mutant-shop/payloads/shadowmountplus.elf"
           and len(b5.writes) == 1,
           "%s: the PC writes PB_DIR only, and lets the console stage its slot (B2)"
           % ("running" if running else "stopped"), repr([w[0] for w in b5.writes]))
        ok(ap and ap[0][1] is True and "name=shadowmountplus.elf" in q
           and "pm=shadowmountplus.elf" in q and ("sha=" + esha) in q and "by=pc" in q
           and "stage=1" in q and "tag=1.7beta7" in q and "host=TEST-PC" in q,
           "...then POSTs apply with the sha, the tag, by=pc and the slot's own name", q)
        if running:
            ok("restart=1" in q and any(c[0].startswith("/api/payloads/restarted?id=3")
                                        for c in calls)
               and d.get("outcome") == "running"
               and any(s.get("k") == "restart" and s.get("state") == "done"
                       for s in d.get("steps") or []),
               "...running and allowed: restart=1, the console's worker followed to 'running'",
               repr(d)[:400])
        else:
            ok("restart=0" in q and d.get("outcome") == "staged" and d.get("staged_how") == "idle"
               and not any(c[0].startswith("/api/payloads/restarted") for c in calls),
               "...stopped: staged, never restarted, 'start it from its tile'", repr(d)[:300])


# =================================================================================================
# PASS 2: every fix below and every behaviour the first pass left unpinned has a check of its own,
# each perturbed once to prove it fails.
# =================================================================================================
class FakePM(object):
    """Payload Manager as the bridge exposes it: what was loaded, nothing running."""
    def __init__(self):
        self.loaded = []

    def load(self, path):
        self.loaded.append(path)
        return True

    def layout(self):
        return 1

    def processes(self):
        return []


class FakeBridge2(FakeBridge):
    """A bridge with a Payload Manager, file sizes it can list and the PC-side restart."""
    def __init__(self, c, plat, apps=None, sizes=None):
        FakeBridge.__init__(self, c, plat, apps)
        self.pm = FakePM()
        self.sizes = dict(sizes or {})
        self.restarts = []

    @property
    def pldmgr(self):
        return self.pm

    def fs_list(self, path, timeout=0):
        out = []
        for p, s in self.sizes.items():
            parent, _, name = p.rpartition("/")
            if parent == path:
                out.append({"name": name, "size": s})
        return out

    def restart_payload(self, stem, path):
        self.restarts.append((stem, path))
        return {"state": "done", "why": "", "msg": ""}


def _elf(name, body=b"\x01" * 300):
    p = os.path.join(_TMP, name)
    with io.open(p, "wb") as f:
        f.write(ELF_HEAD + body[60:])                     # (as long as the magic and the body were)
    return p


def _doc(r):
    return r[0] if isinstance(r, tuple) else r


def over_http(src, path, body):
    """One press as a page makes it, over a connection of its own to the real Handler, with everything the stand-in server `src`
    has: (how many answers came back, the first one's status, what it says). The presses of these suites go through
    _DetachedHandler, whose _json hands its answer back; over a connection it writes it, and hands back None."""
    import socket
    from http.server import ThreadingHTTPServer
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    for k, v in vars(src).items():
        if k not in vars(srv):
            setattr(srv, k, v)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        data = json.dumps(body).encode("utf-8")
        with socket.create_connection(srv.server_address, 60) as c:
            c.sendall(("POST %s HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/json\r\nConnection: close\r\n"
                       "Content-Length: %d\r\n\r\n" % (path, len(data))).encode("ascii") + data)
            got = b"".join(iter(lambda: c.recv(65536), b""))
    finally:
        srv.shutdown()
        srv.server_close()
        for k, v in vars(srv).items():                   # (what a first use makes there is the house's own from now on)
            if k not in vars(src) and k in ("owed", "pending_actions", "_pl_turns", "_pl_install_gates", "_pl_state_cache"):
                setattr(src, k, v)
    heads = re.findall(rb"HTTP/1\.[01] (\d{3}) ", got)
    first = re.split(rb"HTTP/1\.[01] \d{3} ", got.split(b"\r\n\r\n", 1)[-1])[0] if heads else b"{}"
    return len(heads), int(heads[0]) if heads else 0, json.loads(first.decode("utf-8") or "{}")


FTP5 = {"id": "ftpsrv", "kind": "payload", "platform": "PS5", "file": "ftpsrv-ps5.elf",
        "asset": "ftpsrv", "size": 304, "version": "1.16", "version_from": "release",
        "shape": "elf", "port": 2121, "on_update": "restart", "have": True, "title": "ftpsrv",
        "repo": "a/ftpsrv"}


def t_download_steps_and_extras():
    """D1/C2 step 2: an Update that delivers fetches the item's extras even when its own file was
    already here, says what came down as the row's own steps (sizes included), and downloads
    nothing this PC already proves; without deliver it stays 3.99.4's Update."""
    srv = make_server()
    root = tempfile.mkdtemp(prefix="pms-sx2-")
    # NESTED, as a real catalogue path is (Homebrews/PS5/<folder>/<item>): the item's write_folder
    # (root\Homebrews\PS5\SX) is then neither the payload root nor anything a stub hands back, so
    # the folder the extras are looked for in is pinned by the item's own path.
    sx = os.path.join(root, "Homebrews", "PS5", "SX")
    app = os.path.join(sx, "PPSA99203")
    os.makedirs(app)
    with io.open(os.path.join(app, "eboot.bin"), "wb") as f:
        f.write(b"EBOOT")
    helper = os.path.join(sx, "PS5SXHelper.elf")
    with io.open(helper, "wb") as f:
        f.write(b"\x7fELF" + b"\x01" * 100)                 # the OLD helper (vk-285-171's)
    new = b"\x7fELF" + b"\x02" * 2996                      # 3,000 bytes, vk-285-177's
    hdig = hashlib.sha256(new).hexdigest()
    it = {"id": "PPSA99203", "kind": "homebrew", "platform": "PS5", "title": "PS5SX2",
          "title_id": "PPSA99203", "shape": "folder", "repo": "x/ps5sx2", "version": "vk-285-177",
          "version_from": "release", "have": True, "asset": "PS5SX2", "ext": ".zip",
          "extras": [{"asset": "PS5SXHelper", "ext": ".elf"}],
          # REWRITTEN 4.0.0: a held item carries its catalogue path, as every item live_catalog
          # lists from the PC does. CONTRACT C5: the extras' folder is payloads.write_folder(cfg, it)
          # (<source_root>\<dirname of path>), no longer the folder of a stubbed local_path - so
          # the folder the helper is looked for in is pinned by the item's own (nested) path.
          "path": "Homebrews/PS5/SX/PPSA99203"}
    rel = {"tag": "vk-285-177", "lane": "api", "assets": [
        {"name": "PS5SX2-vk-285-177.zip", "size": 9, "digest": "sha256:" + "ab" * 32, "url": "a"},
        {"name": "PS5SXHelper.elf", "size": 3000, "digest": "sha256:" + hdig, "url": "b"}]}
    got, kept = [], []

    def fake_dl(cfg, item, a, **kw):
        got.append(a["name"])
        if a["name"] == "PS5SXHelper.elf":
            with io.open(helper, "wb") as f:
                f.write(new)
        return True, "%s downloaded." % a["name"], ""
    stub(P, "live_catalog", catalogue([it]))
    stub(P, "upstream_lanes", lambda item, **kw: (json.loads(json.dumps(rel)), []))
    stub(P, "pick_asset", lambda r, x: next(
        (a for a in r.get("assets") or [] if a["name"].lower().startswith(str(x.get("asset")).lower())
         and a["name"].lower().endswith(str(x.get("ext") or "").lower())), None))
    stub(P, "download_asset", fake_dl)
    stub(P, "local_path", lambda cfg, x: app if x.get("id") == "PPSA99203" else None)
    stub(P, "source_root", lambda cfg: root)
    stub(P, "read_release_note", lambda path: "vk-285-177" if path == app else "")
    stub(P, "remember_version", lambda item, tag, repo, name, root=None: (
        kept.append(((item or {}).get("sha256"), tag, name)) or True))
    h = S._DetachedHandler(srv)
    try:
        d = _doc(h._payloads_update({"id": "PPSA99203", "platform": "PS5", "_job": 1,
                                     "deliver": 1}))
        ex = [s for s in d.get("steps") or [] if s.get("k") == "extras"]
        ok(d.get("skipped") is True and "PS5SX2-vk-285-177.zip" not in got,
           "C2 step 2: a PC copy that proves the release is not downloaded again", repr(got))
        ok(got == ["PS5SXHelper.elf"],
           "C2: an Update that delivers fetches the extras even when the main file was here",
           repr(got))
        ok(ex and ex[0].get("state") == "done" and ex[0].get("msg") == "PS5SXHelper.elf 3,000 B",
           "D1: the row's extras step names each file that came down with its size", repr(ex))
        ok((hdig, "vk-285-177", "PS5SXHelper.elf") in kept,
           "B2: a helper fetched by its release's digest is remembered under that release",
           repr(kept))
        del got[:], kept[:]
        d = _doc(h._payloads_update({"id": "PPSA99203", "platform": "PS5", "_job": 1,
                                     "deliver": 1}))
        ex = [s for s in d.get("steps") or [] if s.get("k") == "extras"]
        ok(not got and ex and ex[0].get("state") == "skipped"
           and (hdig, "vk-285-177", "PS5SXHelper.elf") in kept,
           "...a helper already here by its digest is not fetched, and still names its release",
           repr((got, ex, kept)))
        del got[:]
        stub(S._DetachedHandler, "_open_archive",
             lambda self, ident, plat, **kw: (True, "Opened the app folder", {}))
        d = _doc(h._payloads_update({"id": "PPSA99203", "platform": "PS5", "_job": 1}))
        un = [s for s in d.get("steps") or [] if s.get("k") == "unpack"]
        ok(got == ["PS5SX2-vk-285-177.zip"] and un and un[0].get("state") == "done"
           and not [s for s in d.get("steps") or [] if s.get("k") == "extras"],
           "...without deliver: downloaded and opened (an unpack step), extras left as 3.99.4 did",
           repr((got, d.get("steps"))))
    finally:
        unstub()


def t_jailbreak_press():
    """D1 (4.0.0): an Update of the jailbreak layer never asks a second time. The press - the
    drawer's (confirm:1, from:"updates") or an older page's (neither) - queues ONE download row at
    once, and every delivery in it carries the press's mode and from."""
    # REWRITTEN 4.0.0: this pinned C1's second press ("a jailbreak-layer Update asks first and
    # queues nothing"). CONTRACT D1 removes it: the press is the decision, a delivery only stages
    # the jailbreak layer (t_jailbreak_delivery_never_starts), and Update all no longer leaves
    # armed rows behind. The tile's own Run and Send keep their question (not this lane).
    kst = {"id": "kstuff", "kind": "payload", "platform": "PS5", "file": "kstuff.elf",
           "asset": "kstuff", "layer": "jailbreak", "title": "kstuff", "repo": "a/kstuff",
           "have": True, "shape": "elf", "version": "v1.10", "version_from": "known"}
    for auto in (True, False):
        for extra in ({"confirm": 1, "from": "updates"}, {}):
            srv = make_server()
            ANSWERS.clear()
            ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
                "autoload": ["kstuff"] if auto else [],
                "pm": [{"n": "kstuff", "slot": "kstuff", "f": "kstuff.elf", "layout": 2,
                        "primary": True, "s": 1, "m": 1, "sha": "55" * 32, "rv": "v1.10",
                        "vf": "known"}]})
            stub(P, "console_state", fake_console_state)
            stub(P, "console_record", lambda *a, **k: True)
            stub(P, "live_catalog", catalogue([kst]))
            try:
                d = _doc(S._DetachedHandler(srv)._payloads_update(dict(
                    {"id": "kstuff", "platform": "PS5", "async": 1, "deliver": 1,
                     "console": "ps5"}, **extra)))
            finally:
                unstub()
            rows = [r for r in srv.queue.snapshot() if r.get("lane") == "fetch"]
            how = "the drawer's press" if extra else "an older page's press"
            ok(d.get("ok") and not d.get("needs_confirm") and len(rows) == 1
               and tids(d) == ["ps5"],
               "D1: a jailbreak-layer Update (autoload %s, %s) queues its download at once - "
               "nothing is asked" % (auto, how), repr(d)[:300])
            thn = (rows[0].get("fetch") or {}).get("then") if rows else None
            ok(thn and all((e.get("body") or {}).get("mode") == "update"
                           and (e.get("body") or {}).get("from") == extra.get("from", "")
                           for e in thn),
               "...and each delivery it queues carries the press's mode and from (%s)" % how,
               repr(thn))


def t_jailbreak_delivery_never_starts():
    """D1 invariant: a delivery STAGES a jailbreak-layer payload and never starts or restarts it -
    on a 3.99.5 PS5 (apply with restart=0, no restart followed) and on an older one (nothing loaded
    or restarted from this PC) - even while it runs and its policy word says restart."""
    elf = _elf("jbx.elf")
    esha = P.sha256(elf)
    jbx = {"id": "jbx", "kind": "payload", "platform": "PS5", "file": "jbx.elf", "asset": "jbx",
           "layer": "jailbreak", "on_update": "restart", "have": True, "shape": "elf",
           "repo": "a/jbx", "title": "JBX", "version": "1.0", "version_from": "release",
           "port": 0, "size": os.path.getsize(elf)}
    for legacy in (False, True):
        srv = make_server()
        b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
        ANSWERS.clear()
        if legacy:
            ANSWERS["10.250.0.5"] = {"ok": True, "on_console": True, "platform": "PS5",
                                     "console": "cid5", "shop_version": "3.99.4",
                                     "state": {"live": ["jbx.elf"],
                                               "have": [{"n": "jbx.elf", "s": 9, "v": ""}]}}
        else:
            ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
                "live": ["jbx.elf"], "live_x": [{"n": "jbx", "pid": 9}], "live_asked": ["jbx"],
                "pm": [{"n": "jbx", "slot": "jbx", "f": "jbx.elf", "layout": 2, "primary": True,
                        "s": 1, "m": 1, "sha": "11" * 32, "rv": "0.9", "vf": "known"}]})
        calls = []

        def fake_json(ip, path, post=False, timeout=8):
            calls.append(path)
            if path.startswith("/api/payloads/apply"):
                return 200, {"ok": True, "staged": "/data/pldmgr/payloads/local/jbx/jbx.elf",
                             "restart": "started" if "restart=1" in path else "skipped",
                             "rid": 4 if "restart=1" in path else None, "running": True,
                             "steps": [{"k": "stage", "state": "done"}]}
            if path.startswith("/api/payloads/restarted"):
                return 200, {"ok": True, "id": 4, "state": "done", "why": "", "msg": ""}
            return 404, None
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", fake_json)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([jbx]))
        stub(P, "local_path", lambda cfg, it: elf)
        stub(P, "known_versions", lambda root=None: {})
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_deliver(
                {"id": "jbx", "platform": "PS5", "console": "ps5", "mode": "update",
                 "from": "updates", "tag": "1.0", "sha": esha}))
        finally:
            unstub()
        ap = [c for c in calls if c.startswith("/api/payloads/apply")]
        if legacy:
            ok(d.get("ok") and not b5.restarts and not b5.pm.loaded and not d.get("needs_confirm"),
               "D1: a jailbreak-layer delivery to an older PS5 stages it and starts nothing, "
               "though it runs", repr((d, b5.restarts, b5.pm.loaded))[:400])
        else:
            ok(d.get("ok") and ap and "restart=0" in ap[0] and not d.get("needs_confirm")
               and not any(c.startswith("/api/payloads/restarted") for c in calls)
               and not b5.restarts and not b5.pm.loaded and d.get("outcome") == "staged",
               "D1: a jailbreak-layer delivery to a 3.99.5 PS5 stages it (restart=0) and follows "
               "no restart, though it runs", repr((d.get("outcome"), ap, calls))[:400])


def t_row_states_and_retry():
    """D1: a row every console failed reads error; C2: a row done on one console and failed on
    another (partial, playable) is retried for the console that failed only."""
    it = {"id": "smp", "platform": "PS5", "title": "SMP"}
    srv = make_server()
    q = srv.queue
    S.queue_fetch(srv, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "smp", "console": "ps5"}}],
                  targets=["ps5"])
    t = q.tasks[q.order[-1]]
    stub(S._DetachedHandler, "_payloads_update",
         lambda self, body: {"ok": True, "tag": "1.7beta7", "sha256": "cd" * 32, "proven": True})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: {
        "ok": False, "outcome": "failed", "message": "no",
        "steps": [{"k": "deliver", "state": "error"}]})
    try:
        q._run_fetch(t)
    finally:
        unstub()
    ok(t["phb"]["outcome"] == "failed" and t["state"] == "error",
       "D1: a row that every console refused reads failed, in the error state",
       repr((t["phb"].get("outcome"), t.get("state"))))
    srv = make_server()
    q = srv.queue
    S.queue_fetch(srv, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "smp", "console": "ps5"}},
                        {"what": "deliver", "body": {"id": "smp", "console": "ps4"}}],
                  targets=["ps5", "ps4"])
    t = q.tasks[q.order[-1]]

    def peer(p, action, body, timeout=900):
        if body.get("console") == "ps5":
            return {"ok": True, "outcome": "staged", "staged_how": "idle",
                    "steps": [{"k": "deliver", "state": "done"}, {"k": "note", "state": "done"}]}
        return {"ok": False, "outcome": "failed", "message": "no",
                "steps": [{"k": "deliver", "state": "error"}]}
    stub(S._DetachedHandler, "_payloads_update",
         lambda self, body: {"ok": True, "tag": "1.7beta7", "sha256": "cd" * 32, "proven": True})
    stub(P, "ask_peer", peer)
    try:
        q._run_fetch(t)
    finally:
        unstub()
    ok((t["phb"]["outcome"], t["state"]) == ("partial", "playable"),
       "D1: done on one console and not the other is partial, in the playable state",
       repr((t["phb"].get("outcome"), t.get("state"))))
    ok(q.retry(t["id"]) and t["state"] == "queued"
       and [e["body"]["console"] for e in t["fetch"]["then"]] == ["ps4"],
       "C2: a partial row is retried, for the console that failed only",
       repr((t.get("state"), t["fetch"].get("then"))))
    ok(any(s.get("console") == "ps5" and s.get("k") == "deliver" and s.get("state") == "done"
           for s in t["phb"]["steps"]) and "ps5" in (t["phb"].get("per") or {})
       and not any(s.get("console") == "ps4" for s in t["phb"]["steps"]),
       "...keeping what the console that was reached did, and starting the other afresh",
       repr(t["phb"]))


def t_helper_delivery():
    """C2 helper row and B2: a helper not running leaves "start it from Payload Manager", and its
    bytes are recorded under the release THEY came from - never the app's new tag."""
    gdir = tempfile.mkdtemp(prefix="pms-helper-")
    app = os.path.join(gdir, "PPSA99203")
    os.makedirs(app)
    with io.open(os.path.join(app, "eboot.bin"), "wb") as f:
        f.write(b"EBOOT")
    hp = os.path.join(gdir, "PS5SXHelper.elf")
    with io.open(hp, "wb") as f:
        f.write(ELF_HEAD + b"\x02" * 40)
    hsha = P.sha256(hp)
    P.note_helpers(gdir, ["PS5SXHelper.elf"], "vk-285-171")
    it = {"id": "PPSA99203", "kind": "homebrew", "platform": "PS5", "title": "PS5SX2",
          "title_id": "PPSA99203", "shape": "folder", "extras": [{"asset": "PS5SXHelper",
                                                                  "ext": ".elf"}]}
    for known, want in (({}, None), ({hsha: {"version": "vk-285-171"}}, "vk-285-171")):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"live_asked": ["ps5sxhelper"]})
        applies = []
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
            applies.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped",
                                           "steps": []})))
        stub(P, "local_path", lambda cfg, x: app)
        stub(P, "known_versions", lambda root=None, _k=known: dict(_k))
        try:
            h = S._DetachedHandler(srv)
            cst = P.parse_console_doc(ANSWERS["10.250.0.5"])
            res = {"steps": [], "outcome": "", "next": "", "staged_how": "", "helper": "",
                   "ids": [], "bytes": 0, "message": ""}
            h._pl_deliver_extras(srv.fleet.bridges["ps5"], it, cst, "ps5", "vk-285-177", "PC",
                                 {}, res)
        finally:
            unstub()
        ap = [a for a in applies if a.startswith("/api/payloads/apply")]
        q = ap[0] if ap else ""
        ok(ap and "tag=vk-285-177" not in q and ((("tag=" + want) in q) if want
                                                 else "tag=" not in q),
           "B2: a helper's bytes carry %s, never the app's release tag" % (
               "the release they came from" if want else "no tag when nothing proves one"), q)
        ok(res.get("next") == "start-helper" and res.get("helper") == "PS5SXHelper.elf"
           and any(s.get("k") == "helpers" for s in res["steps"]),
           "...a helper that is not running leaves next start-helper with its file name",
           repr(res)[:300])


def t_pc_busy():
    """A6 pc_busy: a transfer this PC has queued to that console counts, a download row never."""
    srv = make_server()
    h = S._DetachedHandler(srv)
    srv.queue.add({"name": "d", "kind": "fetch", "lane": "fetch", "console": "ps5"})
    srv.queue.add({"name": "c", "kind": "fetch", "lane": "console-fetch", "console": "ps5"})
    for j_ in ("job-1", "job-2"):                                # (4.0.0: running, or its state alone answers)
        srv.queue.tasks[j_]["state"] = "transferring"
    ok(h._pl_pc_busy("ps5") is False, "A6: a download row is not a transfer to a console")
    srv.queue.add({"name": "game", "kind": "base", "lane": "install", "console": "ps5"})
    # REWRITTEN 4.0.0: (CONTRACT D5, Tests D 1) only what MOVES counts - a job that waits its
    # turn, or is held until Start, used to hold every ftpsrv restart and our own hand-over back.
    got = []
    for st in ("queued", "held", "claimed", "verifying", "submitting", "transferring", "promoting", "reloading",
               "playable", "error", "canceled"):
        srv.queue.tasks["job-3"]["state"] = st
        got.append((st, h._pl_pc_busy("ps5"), h._pl_pc_busy("ps4")))
    ok([g[0] for g in got if g[1]] == ["claimed", "verifying", "submitting", "transferring", "promoting", "reloading"]
       and not any(g[2] for g in got),
       "...an install RUNNING to that console is, and only for that console; a queued or held one is not", got)


def t_csig_held_while_naming():
    """A6 csig: while the console is still naming its files at boot (fp_pending) the update
    signal is held, so a boot does not set off one check per file."""
    srv = make_server()
    h = S._DetachedHandler(srv)
    h.path = "/api/payloads?console=ps5"

    def answer(rv, pending):
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
            "live_asked": ["shadowmountplus"],
            "pm": [{"n": "shadowmountplus", "slot": "shadowmountplus", "f": "shadowmountplus.elf",
                    "layout": 2, "primary": True, "s": 1, "m": 1, "sha": "ec" * 32, "rv": rv,
                    "vf": "known" if rv else ""}]}, fp_pending=pending)
        srv.__dict__.get("_pl_state_cache", {}).clear()
        srv.__dict__.get("_pl_probe_cache", {}).clear()
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([SMP]))
    stub(P, "local_path", lambda cfg, it: None)
    try:
        answer("", 3)
        c1 = _doc(h._payloads_list({})).get("csig")
        answer("1.7beta6-fix2", 2)
        c2 = _doc(h._payloads_list({})).get("csig")
        answer("1.7beta6-fix2", 0)
        c3 = _doc(h._payloads_list({})).get("csig")
    finally:
        unstub()
    ok(c1 and c1 == c2, "A6: csig is held while the console still names its files", (c1, c2))
    ok(c3 and c3 != c1, "...and moves once it has named them", (c1, c3))


def t_downgrade_guards():
    """C1 / G4 T-A1: an older copy never goes over a newer one - not by a tile's verb, not by a delivery - and nobody is
    asked about it: what is there stays, and that is said. downgrade:1, an old page's second press, is still honoured."""
    pkg = os.path.join(_TMP, "IV0000-DOLP00001_00-DOLPHINPS4000000.pkg")
    with io.open(pkg, "wb") as f:
        f.write(b"\x7fCNT" + b"\x01" * 4092)
    dol = {"id": "DOLP00001", "kind": "homebrew", "platform": "PS4", "title_id": "DOLP00001",
           "file": os.path.basename(pkg), "asset": "DolphinPS4", "size": 4096, "version": "04.16",
           "version_from": "", "shape": "pkg", "ext": ".pkg", "port": 0, "app_version": "04.16",
           "have": True, "sha256": P.sha256(pkg), "repo": "x/dolphin", "title": "DolphinPS4",
           "path": "Homebrews/PS4/DolphinPS4/" + os.path.basename(pkg)}
    srv = make_server(apps4=[{"title_id": "DOLP00001", "app_ver": "04.17", "install_status": 0}])
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {
        "apps": ["DOLP00001"], "taken": [{"t": "dolp00001", "v": "v04.17", "ns": "", "by": "pc",
                                          "eboot": "", "m": 1}]})
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([dol]))
    stub(P, "local_path", lambda cfg, it: pkg)
    stub(P, "known_versions", lambda root=None: {})
    seen = []
    try:
        h = S._DetachedHandler(srv)
        h._install = lambda body: seen.append(body) or {"ok": True, "ids": ["job-1"]}
        # REWRITTEN 4.0.0: this pinned the question "Press again to put the older one on it". A press is for the newest
        # there is, so it asks nothing: the newer copy stays and the answer says so.
        for what in ("install", "seed"):
            d = _doc(h._payloads_act(what, {"id": "DOLP00001", "platform": "PS4", "console": "ps4",
                                            "force": 1}))
            ok(d.get("ok") is True and d.get("outcome") == "current" and not d.get("needs_confirm") and not seen
               and d.get("say") == "phb_newer_there" and d.get("args") == {"console": "PS4", "ver": "v04.17"}
               and d.get("message") == "The PS4 already has the newer v04.17, so nothing was sent.",
               "T-A1: %s of DolphinPS4 04.16 over v04.17 sends nothing, asks nothing and says which one stays" % what,
               repr(d)[:300])
        d = _doc(h._payloads_act("install", {"id": "DOLP00001", "platform": "PS4",
                                             "console": "ps4", "force": 1, "downgrade": 1}))
        ok(seen and d.get("ok"), "...and downgrade:1 installs it", repr(d)[:300])
        del seen[:]
        # REWRITTEN 4.0.0: this pinned "a delivery of a tag older than the console's asks first".
        # CONTRACT D1: no delivery asks, an Update's as little as a Get's - that console is skipped
        # with why console-newer and the sentence, nothing is installed, and the row goes on to the
        # next console (t_update_downgrade_row).
        for extra in ({"mode": "update"}, {"from": "updates"}, {"mode": "get"}):
            d = _doc(h._payloads_deliver(dict({"id": "DOLP00001", "platform": "PS4",
                                               "console": "ps4", "tag": "v04.16"}, **extra)))
            st = [s for s in d.get("steps") or [] if s.get("k") == "deliver"]
            ok(d.get("ok") and not d.get("needs_confirm") and d.get("outcome") == "skipped"
               and d.get("why") == "console-newer" and st and st[0].get("state") == "skipped"
               and st[0].get("why") == "console-newer"
               and st[0].get("msg") == "The PS4 has v04.17, newer than this release - it was kept."
               and not seen,
               "D1: a delivery (%s) of a tag older than the console's skips that "
               "console, saying its newer copy was kept, and installs nothing"
               % ", ".join("%s=%s" % x for x in sorted(extra.items())), repr(d)[:400])
    finally:
        unstub()


def t_run_and_send():
    """C1 / B2 / C7: Run of a running payload starts it once more, never beside itself; Send and Run on an older
    console, and on a 3.99.5 one for a stem nobody checked, deliver the bytes WITH their record and start
    them through Payload Manager or the console's own copy - never 3.99.4's unrecorded send and
    never GoldHEN's loader for a third-party payload."""
    elf = _elf("ftpsrv-ps5.elf")
    ftp = dict(FTP5, size=os.path.getsize(elf))
    called, applies = [], []
    slot = P.ps5_payload_dest(ftp)
    # REWRITTEN 4.0.0: this pinned "Run of a running payload starts nothing". A Run is a Run: the one that runs is stopped
    # and started again - by the console's own worker, or from this PC on a console that has none. Where this app's folder
    # holds its only copy that one is put where it is started from first: what is stopped has to have something to come back as.
    for legacy in (False, True):
        srv = make_server()
        b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
        ANSWERS.clear()
        st = {"live": ["ftpsrv.elf"], "have": [{"n": "ftpsrv.elf", "s": 9, "v": ""}]}
        if legacy:
            ANSWERS["10.250.0.5"] = {"ok": True, "on_console": True, "platform": "PS5",
                                     "console": "cid5", "shop_version": "3.99.4", "state": st}
        else:
            ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", dict(
                st, live_x=[{"n": "ftpsrv", "pid": 7}], live_asked=["ftpsrv"]))
        stub(P, "console_state", fake_console_state)
        stub(P, "live_catalog", catalogue([ftp]))
        stub(P, "local_path", lambda cfg, it: elf)
        stub(P, "send_ps5", lambda *a, **k: called.append("send_ps5") or (True, "x"))
        stub(P, "console_apply", lambda ip, name, **k: applies.append((name, k.get("stage"), k.get("restart"), k.get("explicit")))
             or (200, {"ok": True, "restart": "started", "rid": 3}))
        stub(P, "poll_restarted", lambda ip, rid, **k: {"state": "done", "why": "", "msg": ""})
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_act(
                "run", {"id": "ftpsrv", "platform": "PS5", "console": "ps5"}))
        finally:
            unstub()
        ok(d.get("ok") is True and d.get("restarted") is True and d.get("outcome") == "running" and "already_running" not in d
           and not (called or b5.pm.loaded) and (
               (b5.restarts == [("ftpsrv", slot)] and not applies and slot in [w[0] for w in b5.writes]) if legacy else
               (applies == [("ftpsrv.elf", 1, 0, None), ("ftpsrv", 0, 1, 1)] and not b5.restarts and not b5.writes)),
           "C1: Run of a running payload restarts it (%s console)" % (
               "3.99.4" if legacy else "3.99.5"), repr((d, applies, b5.restarts, b5.writes))[:400])
        del applies[:]
    # AN OLDER PS5, STOPPED: the slot, PB_DIR and the note, then Payload Manager.
    srv = make_server()
    b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = {"ok": True, "on_console": True, "platform": "PS5", "console": "cid5",
                             "shop_version": "3.99.4",
                             "state": {"live": [], "have": [{"n": "ftpsrv.elf", "s": 9, "v": ""}]}}
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([ftp]))
    stub(P, "local_path", lambda cfg, it: elf)
    stub(P, "send_ps5", lambda *a, **k: called.append("send_ps5") or (True, "x"))
    stub(P, "send_ps4", lambda *a, **k: called.append("send_ps4") or (True, "x"))
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act(
            "send", {"id": "ftpsrv", "platform": "PS5", "console": "ps5"}))
    finally:
        unstub()
    w = [x[0] for x in b5.writes]
    ok(d.get("ok") and slot in w and "/data/pkg-mutant-shop/payloads/ftpsrv.elf" in w
       and "/data/pkg-mutant-shop/payloads/.ftpsrv.ver" in w and b5.pm.loaded == [slot]
       and not called,
       "B2/C7: Send to an older PS5 writes the slot, PB_DIR and the note, then Payload Manager "
       "loads the slot", repr((d, w, b5.pm.loaded, called))[:400])
    # ...RUN OF A COPY IT HOLDS AT A LENGTH THAT VOUCHES FOR IT: nothing written, still started.
    srv = make_server()
    sz = os.path.getsize(elf)
    b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5", sizes={
        slot: sz, "/data/pkg-mutant-shop/payloads/ftpsrv.elf": sz})
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([ftp]))
    stub(P, "local_path", lambda cfg, it: elf)
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act(
            "run", {"id": "ftpsrv", "platform": "PS5", "console": "ps5"}))
    finally:
        unstub()
    ok(d.get("ok") and not b5.writes and b5.pm.loaded == [slot],
       "...a Run of the copy it already holds writes nothing and starts it",
       repr((d, b5.writes, b5.pm.loaded))[:300])
    # ...RUNNING, AND THE UPDATE DECISION SAYS RESTART: this PC restarts it (C3.3, C7).
    srv = make_server()
    b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
    ANSWERS["10.250.0.5"] = {"ok": True, "on_console": True, "platform": "PS5", "console": "cid5",
                             "shop_version": "3.99.4",
                             "state": {"live": ["ftpsrv.elf"],
                                       "have": [{"n": "ftpsrv.elf", "s": 9, "v": ""}]}}
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([ftp]))
    stub(P, "local_path", lambda cfg, it: elf)
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act(
            "send", {"id": "ftpsrv", "platform": "PS5", "console": "ps5"}))
    finally:
        unstub()
    ok(d.get("restarted") and b5.restarts == [("ftpsrv", slot)] and not b5.pm.loaded,
       "...a Send to a running payload on an older PS5 restarts it from this PC, never a second "
       "instance", repr((d, b5.restarts, b5.pm.loaded))[:300])
    # AN OLDER PS4: GoldHEN's copy, PB_DIR and the note, then the console starts its own copy.
    p4 = _elf("ps4mount-ps4.elf")
    pm4 = {"id": "ps4mount-ps4", "kind": "payload", "platform": "PS4", "file": "ps4mount-ps4.elf",
           "asset": "ps4mount", "size": os.path.getsize(p4), "version": "v0.6.1",
           "version_from": "release", "shape": "elf", "port": 8770, "on_update": "restart",
           "have": True, "title": "PS4Mount", "repo": "a/ps4mount"}
    srv = make_server()
    b4 = srv.fleet.bridges["ps4"]
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = {"ok": True, "on_console": True, "platform": "PS4", "console": "cid4",
                             "shop_version": "3.99.4", "state": {"live": [], "have": []}}
    loads = []
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([pm4]))
    stub(P, "local_path", lambda cfg, it: p4)
    stub(P, "console_load", lambda b, item, timeout=60: loads.append(item.get("file")) or True)
    stub(P, "send_ps4", lambda *a, **k: called.append("send_ps4") or (True, "x"))
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act(
            "send", {"id": "ps4mount-ps4", "platform": "PS4", "console": "ps4"}))
    finally:
        unstub()
    w = [x[0] for x in b4.writes]
    ok(d.get("ok") and "/data/payloads/ps4mount-ps4.elf" in w
       and "/data/pkg-mutant-shop/payloads/ps4mount.elf" in w
       and "/data/pkg-mutant-shop/payloads/.ps4mount.ver" in w and loads == ["ps4mount.elf"]
       and not called,
       "B2: Send to an older PS4 writes GoldHEN's copy, PB_DIR and the note, and the console "
       "starts its own copy - nothing goes to :9090", repr((d, w, loads, called))[:400])
    # A 3.99.5 PS5 THAT DID NOT CHECK THE STEM (running unknown): deployed through apply, started.
    srv = make_server()
    b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"live_asked": []})
    applies = []
    stub(P, "console_state", fake_console_state)
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
        applies.append(path) or (200, {"ok": True, "staged": "/data/pldmgr/payloads/local/ftpsrv/"
                                                            "ftpsrv-ps5.elf",
                                       "restart": "skipped", "steps": []})))
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([ftp]))
    stub(P, "local_path", lambda cfg, it: elf)
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act(
            "send", {"id": "ftpsrv", "platform": "PS5", "console": "ps5"}))
    finally:
        unstub()
    ok(d.get("ok") and any(a.startswith("/api/payloads/apply") for a in applies)
       and b5.pm.loaded == ["/data/pldmgr/payloads/local/ftpsrv/ftpsrv-ps5.elf"] and not called,
       "...and a 3.99.5 PS5 that never checked the stem is deployed through apply and started "
       "from what it staged", repr((d, applies, b5.pm.loaded, called))[:400])


def t_restart_press():
    """C3.2: the Restart press is refused, saying why and contacting nothing, for a PS4, a
    homebrew enabler and a stopped payload; under a running game it waits; OmniPad, which takes its own copy's
    place, is started again; ours' hand-over posts the copy ours_source chose and never an older build
    than the one answering."""
    calls = []
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: calls.append(path) or (200, {}))
    stub(P, "console_record", lambda *a, **k: True)
    try:
        for plat, item, live, game, why in (
                ("PS4", dict(SMP, id="ps4mount-ps4", platform="PS4", file="ps4mount-ps4.elf",
                             port=8770, game_guard=True, same_size=False), True, "",
                 "ps4-cannot-stop"),
                # REWRITTEN 4.0.0: "a running game" and OmniPad were refused here as well. The first is done when the game
                # has closed (below), the second ends its own running copy when it is started again.
                ("PS5", dict(SMP, id="hyperhen", file="hyperhen.elf", on_update="restart", layer="jailbreak",
                             game_guard=False), True, "", "never"),
                ("PS5", dict(SMP), True, "PPSA01234", "game-running"),
                ("PS5", dict(SMP, id="omnipad-ps5", title="OmniPad", file="OmniPad-PS5.elf", on_update="manual",
                             game_guard=False, port=8095), True, "", "again"),
                ("PS5", dict(SMP), False, "", "not-running")):
            srv = make_server()
            cid, ip = ("cid4", "10.250.0.4") if plat == "PS4" else ("cid5", "10.250.0.5")
            stem = P.item_stem(item)
            st = {"live_asked": [stem]}
            top = {}
            if plat == "PS4":
                top = {"live_ports": [8770] if live else [], "live_ports_asked": [8770]}
            elif live:
                st.update(live=[stem + ".elf"], live_x=[{"n": stem, "pid": 5}])
            ANSWERS.clear()
            ANSWERS[ip] = api2_answer(plat, cid, st, game=game, **top)
            stub(P, "console_state", fake_console_state)
            stub(P, "live_catalog", catalogue([item]))
            del calls[:]
            stub(P, "console_load", lambda b, x, **k: calls.append(("load", x.get("file"))) or P.LoadAnswer({"ok": True}))
            d = _doc(S._DetachedHandler(srv)._payloads_restart(
                {"id": item["id"], "platform": plat, "console": plat.lower(), "confirm": 1}))
            if why == "again":
                ok(d.get("ok") is True and d.get("message") == "OmniPad was restarted."
                   and calls == [("load", "OmniPad-PS5.elf")],
                   "C3.2: OmniPad, which takes its own copy's place, is started again by one load", repr((d, calls))[:300])
                continue
            if why == "game-running":
                ok(d.get("ok") is True and d.get("waits") == why and d.get("deferred") is True and not calls
                   and [(a["kind"], a.get("again"), a.get("why")) for a in pend(srv)] == [("restart", 1, why)]
                   and d.get("message") == "ShadowMountPlus: Waits for the game to close, then restarts the payload.",
                   "C3.2: a Restart press under a game, on a console that cannot wait itself, is done here when the game "
                   "has closed - nothing is sent now", repr((d, calls, pend(srv)))[:400])
                continue
            ok(d.get("ok") is False and d.get("why") == why and not calls and d.get("message"),
               "C3.2: the Restart press is refused for %s (%s), and nothing is sent"
               % (item["id"], why), repr(d)[:300] + " calls=%r" % calls)
    finally:
        unstub()
    newer, older = _elf("bundled-PKG-MUTANT-SHOP-PS4.elf"), _elf("folder-PKG-MUTANT-SHOP-PS4.elf")
    ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS4", "ours": True,
            "file": "PKG-MUTANT-SHOP-PS4.elf", "title": "PKG MUTANT SHOP", "have": True}
    for src, v, want in ((newer, "3.99.6", "posted"), (older, "3.99.4", "refused")):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {}, shop_version="3.99.5")
        posted = []
        stub(P, "console_state", fake_console_state)
        stub(P, "live_catalog", catalogue([ours]))
        stub(P, "ours_source", lambda cfg, it, _s=src, _v=v: (_s, _v))
        stub(P, "local_path", lambda cfg, it: older)
        stub(P, "send_ps4", lambda ip, cfg, it, log=None, **kw: (
            posted.append(kw.get("src") or P.local_path(cfg, it)) or (True, "ok")))
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_restart(
                {"id": "pkg-mutant-shop", "platform": "PS4", "console": "ps4", "confirm": 1}))
        finally:
            unstub()
        if want == "posted":
            ok(posted == [newer] and d.get("ok"),
               "X1: ours' hand-over on a PS4 posts the copy ours_source chose", repr(posted))
        else:
            ok(not posted and d.get("ok") is False and d.get("why") == "older-than-console",
               "...and never an older build than the one answering", repr((d, posted))[:300])


def t_signals_e3():
    """E3: only a moved payloads_sig drops THAT console's cached answer and bumps pl_gen - and the
    game library's signal is never touched."""
    srv = make_server()
    srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, {"x": 1}),
                           "PS4|10.250.0.4": (time.time(), None, None, None, {"y": 1})}
    con = {"console_id": "cid5", "ip": "10.250.0.5", "name": "PS5"}
    g0 = srv.pl_gen
    a = S.note_payloads_change(srv.fleet, {"payloads_sig": "aaaa"}, con)
    b = S.note_payloads_change(srv.fleet, {"payloads_sig": "aaaa"}, con)
    c = S.note_payloads_change(srv.fleet, {"payloads_sig": "bbbb"}, con)
    ok(not a and not b and c and "PS5|10.250.0.5" not in srv._pl_state_cache
       and "PS4|10.250.0.4" in srv._pl_state_cache and srv.pl_gen == g0 + 1
       and srv.library.gen == 0,
       "E3: a moved payloads_sig drops that console's answer and bumps pl_gen, nothing else",
       repr((a, b, c, list(srv._pl_state_cache), srv.pl_gen)))


def t_teach():
    """A9: the names this PC knows for bytes a console reported unnamed - slots and a folder
    app's eboot.bin - are posted in the background; one the console did not take is posted again
    after the back-off, and one it took never again."""
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
        "pm": [{"n": "ps4mount", "slot": "ps4mount", "f": "ps4mount.elf", "layout": 2,
                "primary": True, "s": 1, "m": 1, "sha": "23" * 32, "rv": "", "vf": ""}],
        "apps": ["PPSA99203"],
        "apps_fp": [{"t": "PPSA99203", "s": 5, "m": 1, "sha": "e1" * 32, "rv": "",
                     "root": "/mnt/ext1/homebrew"}]})
    known = {"23" * 32: {"version": "v0.5.1"}, "e1" * 32: {"version": "vk-285-171"}}
    cst = P.parse_console_doc(ANSWERS["10.250.0.5"])
    stub(P, "known_versions", lambda root=None: dict(known))
    try:
        pairs = sorted(P.teach_pairs(cst, {"items": []}))
    finally:
        unstub()
    ok(("e1" * 32, "vk-285-171", "PPSA99203/eboot.bin") in pairs
       and ("23" * 32, "v0.5.1", "ps4mount.elf") in pairs,
       "A9: teach_pairs names an unnamed slot and an unnamed folder app's eboot.bin", repr(pairs))
    posts, answers = [], [False, False]
    stub(P, "console_state", fake_console_state)
    stub(P, "known_versions", lambda root=None: dict(known))
    stub(P, "live_catalog", catalogue([]))
    stub(P, "console_record", lambda ip, **kw: posts.append(kw.get("name")) or (
        answers.pop(0) if answers else True))
    h = S._DetachedHandler(srv)
    b = srv.fleet.bridges["ps5"]

    def read(n):
        h._pl_cst(b, force=True, plat="PS5")
        end = time.time() + 3
        while len(posts) < n and time.time() < end:
            time.sleep(0.02)
        time.sleep(0.1)
    try:
        h._PL_TEACH_RETRY_S = 3600.0
        read(2)
        ok(len(posts) == 2 and "PPSA99203/eboot.bin" in posts,
           "...each one is posted to the console", repr(posts))
        read(2)
        ok(len(posts) == 2, "...a refusal is not posted again on every read", repr(posts))
        h._PL_TEACH_RETRY_S = 0.0
        read(4)
        ok(len(posts) == 4, "...it is posted again once the back-off has passed", repr(posts))
        read(4)
        ok(len(posts) == 4, "...and a name the console took is never posted again", repr(posts))
    finally:
        unstub()


def _taught(answer, known=None, rels=None, cat=None):
    """The (sha, tag, name) this PC posts to the PS5 for one read of it, sorted."""
    srv, posts = make_server(), []
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = answer
    stub(P, "console_state", fake_console_state)
    stub(P, "known_versions", lambda root=None: dict(known or {}))
    stub(P, "live_catalog", cat or catalogue_k([KLITE, KNG, FTP5]))
    stub(P, "console_record", lambda ip, **kw: posts.append((kw.get("sha"), kw.get("tag"), kw.get("name"))) or True)
    for k, v in (rels or {}).items():
        P._rel_cache[k] = v
    try:
        S._DetachedHandler(srv)._pl_cst(srv.fleet.bridges["ps5"], force=True, plat="PS5")
        end = time.time() + 3
        while time.time() < end and getattr(srv, "_pl_teach_busy", None):
            time.sleep(0.02)
        time.sleep(0.05)
    finally:
        unstub()
        for k in (rels or {}):
            P._rel_cache.pop(k, None)
    return sorted(posts)


def t_teach_shared_stem():
    """D2, 2026-12-02: a 3.99.5 PS5 (no caps.project) whose kstuff slot holds Kstuff-NG is never told those bytes
    are "v1.00". It ranks every named kstuff copy as one program, so with the name in its journal - which
    keeps it for good - its next Run put its embedded kstuff-lite v1.11 over Kstuff-NG. Everything else
    it cannot name is taught as before, and a 4.0.0 console is taught this too."""
    mount = {"n": "ps4mount", "slot": "ps4mount", "f": "ps4mount.elf", "layout": 2, "primary": True, "s": 1, "m": 1,
             "sha": "23" * 32, "rv": "", "vf": ""}
    known = dict((k, dict(v, asset="kstuff.elf")) for k, v in KNOWN_K.items())
    known["23" * 32] = {"version": "v0.5.1", "from": "a/ps4mount", "asset": "ps4mount.elf"}
    ng, m1 = (NG_SHA, "v1.00", "kstuff.elf"), ("23" * 32, "v0.5.1", "ps4mount.elf")

    def slot(sha=NG_SHA, rows=(), have=(), **top):
        a = _kslot(sha)
        a["state"]["pm"] += [dict(mount)] + list(rows)
        a["state"]["have"] += list(have)
        a.update(top)
        return a
    ok(_taught(slot(), known) == [m1],
       "D2: a 3.99.5 PS5 is taught what it cannot name, but never the Kstuff-NG in its kstuff slot", _taught(slot(), known))
    ok(_taught(slot(caps=dict(CAPS), shop_version="4.0.0"), known) == sorted([ng, m1]),
       "...a 4.0.0 console, which knows projects, is taught both")
    ran = slot()
    ran["state"]["pm"] = [dict(mount)]
    ran["state"]["ran"] = [{"n": "kstuff", "sha": NG_SHA, "rv": "", "now": True, "boot": 1, "path": "/x", "by": "run"}]
    ok(_taught(ran, known) == [m1], "...nor through the record of what runs")
    # A JOURNAL LINE NAMES A SHA WHEREVER IT LIES: a second copy of those bytes under another name is the same line.
    two = slot(have=[{"n": "my-kernel.elf", "s": 1, "m": 1, "sha": NG_SHA, "rv": "", "vf": "", "ns": "", "by": ""}])
    ok(_taught(two, known) == [m1], "...nor through another copy of the same bytes")
    alone = slot(LITE_SHA, have=[{"n": "my-kernel.elf", "s": 1, "m": 1, "sha": NG_SHA, "rv": "", "vf": "", "ns": "", "by": ""}])
    alone["state"]["pm"][0]["rv"] = "v1.11"
    ok(_taught(alone, known) == [m1], "...nor a copy of a release published as kstuff.elf that lies under another name")
    # ...AND THE SAME WHEN ONLY A RELEASE ANSWER NAMES THEM (the version this PC has not proven yet).
    rel = {"a/shared": {"tag": "v1.03", "assets": [{"name": "kstuff-next.elf", "digest": "sha256:" + ODD_SHA},
                                                   {"name": "ps4mount.elf", "digest": "sha256:" + "23" * 32}]}}
    ok(_taught(slot(ODD_SHA), {}, rel) == [("23" * 32, "v1.03", "ps4mount.elf")],
       "...by the checksum of a release read since, either")

    def broken(cfg, web):
        raise IOError("no catalogue")
    ok(_taught(slot(), known, cat=broken) == [m1],
       "...and with no catalogue to ask, what two projects have published under one name is not named either")


def t_family_tag():
    """D2: a delivery names its bytes to the console too - the same journal line. Kstuff-NG goes to a console that
    does not know projects without its release (with it, that console's next start put kstuff-lite back in
    its own folder and the next Run put it in the slot); kstuff-lite, which such a console's tables are
    about, and every 4.0.0 console keep theirs."""
    elf = _elf("kstuff-ng-tag.elf", b"\x02" * 100 + b"Welcome To Kstuff NG")
    esha = P.sha256(elf)
    ng = dict(KNG, have=True, file="kstuff.elf", sha256=esha, version="v1.02", version_from="known")
    lite_elf = _elf("kstuff-lite-tag.elf", b"\x02" * 100 + b"Kstuff Lite")
    lite = dict(KLITE, sha256=P.sha256(lite_elf), version="v1.12")

    def deliver(it, src, answer, body=None, known=KNOWN_K):
        says, recs = Ps5Says(), []
        d, _srv, _s = on_ps5(answer, says, [it, KLITE if it["id"] != "kstuff" else KNG], src, "_payloads_deliver",
                             dict({"id": it["id"], "platform": "PS5", "console": "ps5", "mode": "update", "from": "updates",
                                   "tag": it["version"], "sha": it["sha256"]}, **(body or {})),
                             extra={"live_catalog": catalogue_k([it, KLITE if it["id"] != "kstuff" else KNG]),
                                    "known_versions": lambda root=None: dict(known),
                                    "console_record": lambda ip, **kw: recs.append(kw.get("tag")) or True})
        return d, [a[0] for a in says.asked("/api/payloads/apply")], recs
    new = dict(caps=dict(CAPS), shop_version="4.0.0")
    for label, it, src, sha, top, want in (
            ("Kstuff-NG to a 3.99.5 PS5", ng, elf, NG_SHA, {}, None),
            ("Kstuff-NG to a 4.0.0 PS5", ng, elf, NG_SHA, new, "v1.02"),
            ("kstuff-lite to a 3.99.5 PS5", lite, lite_elf, LITE_SHA, {}, "v1.12")):
        d, ap, _r = deliver(it, src, dict(_kslot(sha), **top))
        ok(len(ap) == 1 and ap[0].get("tag") == want and ap[0].get("sha") == it["sha256"] and d.get("ok") is True,
           "D2: %s is delivered %s" % (label, "with its release" if want else "by its checksum alone"), repr((d, ap))[:400])
    # THE BYTES ARE THERE ALREADY, with a note about others: only the record is left to write.
    for label, top, want in (("a 3.99.5 PS5 is not told what they are", {}, False), ("a 4.0.0 one is", new, True)):
        a = dict(_kslot(esha), **top)
        a["state"]["have"][0].update(sha=esha, ns="", rv="", v="")
        d, ap, recs = deliver(ng, elf, a, known=dict(KNOWN_K, **{esha: {"version": "v1.02", "from": "EchoStretch/kstuff-ng"}}))
        ok(("v1.02" in recs) is want and bool(recs) is want and not ap and d.get("outcome") == "current", "D2: Kstuff-NG already there: %s" % label, repr((d, recs))[:400])
    # ...AND A TILE'S OWN PRESSES: Send over its own slot, and the second press that puts it over kstuff-lite.
    mine = dict(KNOWN_K, **{esha: {"version": "v1.02", "from": "EchoStretch/kstuff-ng"}})
    for label, sha, extra in (("a tile's Send", NG_SHA, None), ("the press that replaces kstuff-lite", LITE_SHA, {"replace_other": 1})):
        for top, want in (({}, ""), (new, "v1.02")):
            d, _s, _b, applies, _l = _tile_press(dict(_kslot(sha), **top), "send", extra, item=ng, elf=elf, known=mine)
            ok(d.get("ok") and len(applies) == 1 and applies[0].get("tag") == want,
               "D2: %s of Kstuff-NG names it to a %s console%s" % (label, "4.0.0" if top else "3.99.5", "" if want else " - not"),
               repr((d, applies))[:300])


def t_rest_of_the_question():
    """E7.1: a 3.99.5 PS5 reads the first sixteen of the stems it is asked about, so this PC asks it the rest - and
    PS5 Linux loader, asked about as the twentieth, reads "not running" there, not "no way to tell". A 4.0.0
    console is asked once."""
    cat = json.load(io.open(os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8"))
    runs = ("shadowmountplus", "ps5debug-ng")
    # (REWRITTEN 4.0.4) WHAT THE CONSOLE IS ASKED ABOUT, FROM THE CATALOGUE: every PS5 payload's name (the
    # rows that are not ours or a placed file) and the .elf helpers its homebrew rows bring - the list live_query gives,
    # each name once. The number of questions follows from it, never from the first question this PC was seen to ask
    # (4.0.4's builder worked it out of that, which made the count whatever the code did).
    names = [s for s in P.live_query(cat["items"], "PS5").split(",") if s]
    ps5 = [i for i in cat["items"] if i.get("platform") == "PS5"]
    own = set(P.run_stem(i) for i in ps5 if i.get("kind") == "payload"
              and not (i.get("ours") or i.get("place") or str(i.get("shape") or "") == "file"))
    own |= set(P.proc_stem(str(x["proc"])) if x.get("proc") else P.proc_stem(str(x.get("stem") or x.get("asset") or "") + ".elf")
               for i in ps5 if i.get("kind") == "homebrew" for x in (i.get("extras") or [])
               if isinstance(x, dict) and not x.get("place") and str(x.get("ext") or "").lower() == ".elf")
    ok(len(own) > 16 and set(names) == own and len(names) == len(own) and len(names) <= P.LIVE_STEMS_MAX,
       "E7.1: the question names every PS5 payload and helper of the catalogue (%d), each once" % len(own),
       (sorted(own - set(names)), sorted(set(names) - own)))

    def answer_for(read, caps, asked):
        def state(ip, timeout=6.0, stems=None, ports=None, **kw):
            asked.append(str(stems or ""))
            got = [s for s in str(stems or "").split(",") if s][:read]
            return P.parse_console_doc(api2_answer("PS5", "cid5", {
                "live": [s + ".elf" for s in got if s in runs], "live_x": [{"n": s, "pid": 7} for s in got if s in runs],
                "live_asked": got}, **caps))
        return state
    # A 3.99.5 PS5 READS THE FIRST SIXTEEN OF A QUESTION: the rest are asked sixteen at a time - one question more for every
    # sixteen names after the first sixteen (34 names today: three questions). A 4.0.0 PS5 reads them all, in one.
    for label, read, caps, n_asked in (("a 3.99.5 PS5", 16, {}, 1 + (max(0, len(names) - 16) + 15) // 16),
                                       ("a 4.0.0 PS5", 48, {"caps": dict(CAPS), "shop_version": "4.0.0"}, 1)):
        srv, asked = make_server(), []
        stub(P, "console_state", answer_for(read, caps, asked))
        stub(P, "live_catalog", lambda cfg, web: (cat, "sig"))
        stub(P, "known_versions", lambda root=None: {})
        try:
            cst = S._DetachedHandler(srv)._pl_cst(srv.fleet.bridges["ps5"], force=True, plat="PS5")
            con = dict((i["id"], P.console_facts(i, cst, [])["running"]) for i in cat["items"]
                       if i["platform"] == "PS5" and i["kind"] == "payload")
            kept = P.console_facts(next(i for i in cat["items"] if i["id"] == "ps5debug-ng"),
                                   S._pl_last_good(srv, "cid5"), [])["running"]
        finally:
            unstub()
        # (REWRITTEN 4.0.4: n_asked comes from the catalogue above; and every name is asked once, the first
        #  question naming them all - the console's limit says what it reads of it, not what is asked)
        every = [s for a in asked for s in a.split(",")[:read] if s]
        ok(len(asked) == n_asked and len(set(asked)) == n_asked and n_asked >= (2 if read == 16 else 1)
           and asked and asked[0].split(",") == names and sorted(every) == sorted(names)
           and all(len(a.split(",")) <= 16 for a in asked[1:]),
           "E7.1: %s is asked %s" % (label, "the rest of the stems, sixteen at a time" if read == 16 else "once"), repr(asked)[:400])
        ok(con.get("ps5-linux-loader") is False and con.get("ps5debug-ng") is True and con.get("shadowmountplus") is True
           and kept is True,
           "...and every tile reads running or not running, in the answer that is kept as well (%s)" % label,
           repr(dict((k, v) for k, v in con.items() if v is None)))


def t_sweep_max_age():
    """E6: the Updates sweep reads release answers an hour old at most with a token, two without,
    and a forced Check forces."""
    got = []
    srv = make_server()
    stub(P, "live_catalog", catalogue([SMP]))
    stub(P, "sweep_upstreams", lambda its, **kw: got.append(dict(kw)) or [{"error": "x"}
                                                                            for _ in its])
    try:
        h = S._DetachedHandler(srv)
        for tok in ("tok", ""):
            stub(P, "gh_token", lambda cfg, _t=tok: _t)
            h._payloads_updates({})
        h._payloads_updates({"force": ["1"]})
    finally:
        unstub()
    ok([g.get("max_age") for g in got] == [3600, 7200, None] and got[2].get("force") is True,
       "E6: max_age 3600 with a token, 7200 without, none on a forced Check",
       repr([(g.get("max_age"), g.get("force")) for g in got]))


def t_note_carries_eboot():
    """B1/B2: the TAKEN note a verdict writes names the archive's sha AND the folder app's eboot."""
    b = FakeBridge({"ip": "10.250.0.5", "name": "PS5", "id": "ps5"}, "PS5")
    okn = P.note_taken_on_console(b, {"title_id": "PPSA99203"}, "vk-285-177", log=lambda m: None,
                                  sha="ab" * 32, by="pc", host="TEST-PC", eboot="cd" * 32)
    text = b.writes[-1][1].decode("utf-8") if b.writes else ""
    n = P.parse_note(text)
    ok(okn and n.get("tag") == "vk-285-177" and n.get("sha") == "ab" * 32
       and n.get("eboot") == "cd" * 32 and n.get("by") == "pc",
       "B2: a folder app's TAKEN note carries its eboot.bin's sha", repr(text))


def t_deploy_skips_named_bytes():
    """C2 / B2: the PB_DIR copy is not written again when the console already names those very
    bytes there - apply alone records and stages them."""
    elf = _elf("shadowmountplus-x.elf", b"\x07" * 400)
    fsha = P.sha256(elf)
    srv = make_server()
    b5 = srv.fleet.bridges["ps5"]
    cst = P.parse_console_doc(api2_answer("PS5", "cid5", {
        "have": [{"n": "shadowmountplus.elf", "s": 404, "v": "1.7beta7", "m": 1, "sha": fsha,
                  "rv": "1.7beta7", "vf": "journal", "ns": fsha, "by": "pc"}]}))
    calls = []
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
        calls.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped",
                                     "steps": [{"k": "note", "state": "done"}]})))
    try:
        r = P.deploy_payload(b5, CFG, dict(SMP), cst, tag="1.7beta7", host="TEST-PC", src=elf,
                             stem="shadowmountplus")
    finally:
        unstub()
    ok(r.get("ok") and not b5.writes and r.get("bytes") == 0
       and any(c.startswith("/api/payloads/apply") and ("sha=" + fsha) in c for c in calls),
       "C2: bytes the console already names in PB_DIR are not sent again; apply still records "
       "them", repr((r, b5.writes, calls))[:300])


class _Resp(object):
    def __init__(self, body):
        self.b = body.encode("utf-8")

    def read(self):
        return self.b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def t_console_state_sig():
    """E5: console_state asks again with ?sig= and an unchanged answer is the earlier parse; a
    different question, and a 3.99.4 console, are never answered from that memo."""
    urls = []
    doc = api2_answer("PS5", "cidX", {"live": ["shadowmountplus.elf"],
                                      "live_x": [{"n": "shadowmountplus", "pid": 9}],
                                      "live_asked": ["shadowmountplus"]})
    st = {"unchanged": False}

    def fake_open(url, timeout=0):
        u = url if isinstance(url, str) else url.full_url
        urls.append(u)
        if st["unchanged"]:
            return _Resp(json.dumps({"ok": True, "api": 2, "sig": doc["sig"], "usig": "u",
                                     "unchanged": True}))
        return _Resp(json.dumps(doc))
    stub(P.urllib.request, "urlopen", fake_open)
    try:
        ip = "10.250.9.%d" % (int(time.time() * 1000) % 200 + 20)
        a = P.console_state(ip, stems="shadowmountplus,ftpsrv")
        ok(a and "sig=" not in urls[-1] and "stems=shadowmountplus,ftpsrv" in urls[-1],
           "E5: the first ask carries ?stems= and no ?sig=", urls[-1:])
        st["unchanged"] = True
        b = P.console_state(ip, stems="shadowmountplus,ftpsrv")
        ok(("sig=" + doc["sig"]) in urls[-1] and b and b.get("live_x") == a.get("live_x"),
           "...the next sends ?sig= and an unchanged answer is the earlier parse", urls[-1:])
        P.console_state(ip, stems="other")
        ok("sig=" not in urls[-1], "...another question is never answered from that memo",
           urls[-1:])
        old = dict(doc)
        old.pop("api")
        old.pop("sig")
        st["unchanged"] = False
        stub(P.urllib.request, "urlopen", lambda url, timeout=0: (
            urls.append(url if isinstance(url, str) else url.full_url) or _Resp(json.dumps(old))))
        P.console_state(ip + "1")
        P.console_state(ip + "1")
        ok("sig=" not in urls[-1], "...and a 3.99.4 console is never sent ?sig=", urls[-1:])
    finally:
        unstub()


def t_never_answered_is_cached():
    """A6/E4: a console that never answered is asked once per four seconds, not on every read -
    and its rows claim nothing."""
    srv = make_server()
    asked, dialled = [], []
    stub(P, "console_state", lambda ip, timeout=6.0, **kw: asked.append(ip) or None)
    # (a debugger and a DNS server, each known to its console by a UDP port)
    udp = [dict(SMP, id="ps5debug-ng", file="ps5debug-NG.elf", port=1010, probe="udp", layer="jailbreak"),
           dict(SMP, id="nanodns", file="nanodns.elf", port=53, probe="udp")]
    stub(P, "live_catalog", catalogue([SMP] + udp))
    stub(P, "local_path", lambda cfg, it: None)
    stub(P, "live_ports", lambda ip, ports, timeout=0.9: dialled.append(sorted(ports)) or set(ports))   # (nothing is probed here)
    try:
        h = S._DetachedHandler(srv)
        b = srv.fleet.bridges["ps5"]
        for _ in range(3):
            h._pl_cst(b, plat="PS5")
        ok(len(asked) == 1, "A6: a console that never answered is not asked again within 4 s",
           "asked %d times" % len(asked))
        del asked[:]
        srv._pl_state_cache.clear()
        h.path = "/api/payloads?console=ps5"
        h._payloads_list({})
        d = _doc(h._payloads_list({}))
        con = (d.get("items") or [{}])[0].get("con") or {}
        ok(len(asked) == 1 and d.get("console_answered") is False and con.get("answered") is False
           and con.get("held") is None,
           "...two panel reads ask it once, and its con block claims nothing (E4)",
           repr((len(asked), {k: con.get(k) for k in ("answered", "held")})))
        live = dict((i["id"], i.get("live")) for i in d.get("items") or [])
        ok(dialled and all(x == [10101] for x in dialled) and live == {"shadowmountplus": True, "ps5debug-ng": None, "nanodns": None},
           "a console that does not answer is never dialled on a port whose row says udp - and nothing is said to run by one",
           repr((dialled, live)))
    finally:
        unstub()


def t_updates_pending_uses_pc_busy():
    """A7.0: the Updates row's pending is computed with this PC's own pc_busy, as the tile's is."""
    srv = make_server()
    ftp = dict(FTP5, sha256="11" * 32)
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
        "live": ["ftpsrv.elf"], "live_x": [{"n": "ftpsrv", "pid": 7}], "live_asked": ["ftpsrv"],
        "pm": [{"n": "ftpsrv", "slot": "ftpsrv", "f": "ftpsrv.elf", "layout": 2, "primary": True,
                "s": 1, "m": 1, "sha": "22" * 32, "rv": "1.17", "vf": "journal"}],
        "ran": [{"n": "ftpsrv", "sha": "33" * 32, "rv": "1.16", "path": "/x", "at": 1,
                 "boot": 1792888611, "up": 1, "now": True, "by": "autoload"}]})
    srv.queue.add({"name": "game", "kind": "base", "lane": "install", "console": "ps5"})
    srv.queue.tasks["job-1"]["state"] = "transferring"           # (4.0.0: only a running transfer counts - D5)
    rel = {"tag": "1.17", "lane": "api", "assets": [{"name": "ftpsrv.elf", "size": 1,
                                                     "digest": "sha256:" + "22" * 32}]}
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([ftp]))
    stub(P, "local_path", lambda cfg, it: None)
    stub(P, "sweep_upstreams", lambda its, **kw: [dict(rel) for _ in its])
    stub(P, "gh_token", lambda cfg: "")
    try:
        h = S._DetachedHandler(srv)
        h.path = "/api/payloads?console=ps5"
        lp = ((_doc(h._payloads_list({})).get("items") or [{}])[0].get("con") or {}).get("pending")
        up = ((_doc(h._payloads_updates({"console": ["ps5"]})).get("items") or [{}])[0]
              ).get("pending")
    finally:
        unstub()
    ok((lp or {}).get("why") == "transfer-running" and (up or {}).get("why") == "transfer-running",
       "A7.0: the tile and the Updates row say the same pending while this PC pushes to it",
       repr((lp, up)))


def t_silent_console_old_keys():
    """A6/C7: a console that went silent - the 3.99.4 keys `live` and `installed` say unknown, its
    last good answer stays in `con` for 3.99.5 pages."""
    srv = make_server()
    pkg = dict(RARCH, platform="PS5", title_id="PPSA00001", id="PPSA00001")
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
        "live": ["shadowmountplus.elf"], "live_x": [{"n": "shadowmountplus", "pid": 104}],
        "live_asked": ["shadowmountplus"], "apps": ["PPSA00001"]})
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([SMP, pkg]))
    stub(P, "local_path", lambda cfg, it: None)
    try:
        h = S._DetachedHandler(srv)
        h.path = "/api/payloads?console=ps5"
        d1 = _doc(h._payloads_list({}))
        ANSWERS.clear()
        srv._pl_state_cache.clear()
        srv._pl_probe_cache.clear()
        d2 = _doc(h._payloads_list({}))
    finally:
        unstub()
    r1 = dict((r["id"], r) for r in d1.get("items") or [])
    r2 = dict((r["id"], r) for r in d2.get("items") or [])
    ok(r1["shadowmountplus"].get("live") is True and r1["PPSA00001"].get("installed") is True,
       "(the console answering: live and installed are its own)", repr(r1)[:200])
    ok(d2.get("console_answered") is False and r2["shadowmountplus"].get("live") is None
       and r2["PPSA00001"].get("installed") is None
       and (r2["shadowmountplus"].get("con") or {}).get("running") is True,
       "C7: a silent console's old keys say unknown; its last good answer stays in con",
       repr({k: (r2[k].get("live"), r2[k].get("installed")) for k in r2}))


def t_ours_release():
    """Our own program's newest release is the newer of its project's and the one this PC carries: the
    Updates row, the tile and the Update press say and do the same (measured on the first 4.0.0 test: an
    exe newer than the project's newest release left both consoles "current")."""
    root = tempfile.mkdtemp(prefix="pms-ours-")
    rel_dir = "Payloads/PS5/pkg mutant shop"
    here = os.path.join(root, *rel_dir.split("/"))
    os.makedirs(here)

    def build(path, v):
        with io.open(path, "wb") as f:
            f.write(ELF_HEAD + b'PKG MUTANT SHOP var APP_VERSION="' + v + b'"' + b"\x01" * 400)
        return path
    held = build(os.path.join(here, "PKG-MUTANT-SHOP.elf"), b"3.99.3")
    carried = build(os.path.join(root, "carried-PKG-MUTANT-SHOP.elf"), b"4.0.0")
    os.makedirs(os.path.join(root, "exe"))
    carried = shutil.move(carried, os.path.join(root, "exe", "PKG-MUTANT-SHOP.elf"))
    ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True, "shape": "elf",
            "file": "PKG-MUTANT-SHOP.elf", "asset": "pkg-mutant-shop", "title": "PKG MUTANT SHOP",
            "have": True, "version": "3.99.3", "version_from": "file", "repo": "x/shop",
            "marker": "PKG MUTANT SHOP", "path": rel_dir + "/PKG-MUTANT-SHOP.elf",
            "size": os.path.getsize(held), "sha256": P.sha256(held)}
    gh = {"tag": "v3.99.5", "lane": "api", "published": "2026-10-25", "assets": [
        {"name": "PKG-MUTANT-SHOP.elf", "size": 5, "digest": "sha256:" + "ab" * 32, "url": "https://x/y"}]}
    answer, fetched = [gh], []
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
        "live": ["pkg-mutant-shop.elf"], "live_asked": ["pkg-mutant-shop"],
        "pm": [{"n": "pkg-mutant-shop", "slot": "pkg-mutant-shop", "f": "PKG-MUTANT-SHOP.elf", "layout": 2,
                "primary": True, "s": 1, "m": 1, "sha": "44" * 32, "rv": "3.99.5", "vf": "embedded"}]})
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([ours]))
    stub(P, "source_root", lambda cfg: root)
    stub(P, "bundled_ours", lambda it: carried if carried and (it or {}).get("ours") else None)
    stub(P, "sweep_upstreams", lambda its, **kw: [json.loads(json.dumps(answer[0])) for _ in its])
    stub(P, "upstream_lanes", lambda item, **kw: (json.loads(json.dumps(answer[0])), []))
    stub(P, "gh_token", lambda cfg: "")

    def no_net(url, part, **kw):
        fetched.append(url)
        return False, 0, {"code": "unreachable", "sentence": "no network in this test", "host": ""}
    stub(P, "fetch_file", no_net)
    h = S._DetachedHandler(srv)
    h.path = "/api/payloads?console=ps5"

    def row():
        return (_doc(h._payloads_updates({"console": ["ps5"]})).get("items") or [{}])[0]
    try:
        r = row()
        ok(r.get("tag") == "v4.0.0" and r.get("newer") is True and r.get("have") == "3.99.5",
           "ours: a console on 3.99.5 is offered the 4.0.0 this PC carries while the project's newest is v3.99.5",
           repr({k: r.get(k) for k in ("tag", "newer", "have", "why")}))
        it = (_doc(h._payloads_list({})).get("items") or [{}])[0]
        ok((it.get("pc") or {}).get("version") == "4.0.0" and (it.get("con") or {}).get("pc_ahead") is True
           and not (it.get("con") or {}).get("pc_behind"),
           "...and its tile says this PC's copy is the one a Send takes, not the older one in the folder",
           repr((it.get("pc"), {k: (it.get("con") or {}).get(k) for k in ("pc_ahead", "pc_behind")})))
        answer[0] = {"error": "unreachable", "error_code": "unreachable"}
        r = row()
        ok(r.get("tag") == "v4.0.0" and r.get("newer") is True and not r.get("error"),
           "...and when the project cannot be asked at all", repr({k: r.get(k) for k in ("tag", "newer", "error")}))
        answer[0] = dict(gh, tag="v4.0.1")
        r = row()
        ok(r.get("tag") == "v4.0.1" and r.get("newer") is True,
           "...a release newer than the carried build is the one offered", repr(r.get("tag")))
        answer[0] = dict(gh, tag="v4.0.0")
        rr = P.ours_release(srv.cfg, ours, answer[0])
        ok(rr is answer[0] and P.ours_release(srv.cfg, dict(ours, ours=False), gh) is gh,
           "...and the project's own answer stays when it is the same version, and for every other item",
           repr(rr)[:200])
        answer[0] = gh
        d = _doc(h._payloads_update({"id": "pkg-mutant-shop", "platform": "PS5", "_job": 1, "deliver": 1}))
        ok(d.get("ok") is True and d.get("tag") == "v4.0.0" and not fetched
           and P.sha256(held) == P.sha256(carried) and not os.path.exists(held + ".part"),
           "ours: the Update press takes the carried build into the folder and fetches nothing",
           repr((fetched, {k: d.get(k) for k in ("ok", "tag", "message")})))
        ok(os.path.isfile(carried) and P.ours_version(carried) == "4.0.0",
           "...and the copy the app carries is left where it is")
        with io.open(held, "ab") as f:
            f.write(b"another build of 4.0.0")
        P._ours_ver_memo.clear()
        ok(P.ours_source(srv.cfg, ours) == (carried, "4.0.0"),
           "...which is the one sent at one version: the folder's can be another build of it", repr(P.ours_source(srv.cfg, ours)))
        d = _doc(h._payloads_update({"id": "pkg-mutant-shop", "platform": "PS5", "_job": 1, "deliver": 1}))
        ok(d.get("ok") is True and not fetched, "...a second press fetches nothing either", repr(d)[:200])
    finally:
        unstub()
        shutil.rmtree(root, ignore_errors=True)


def t_row_says_what_became_of_it():
    """A download row whose copy or install is a row of its own says what became of it, not "on its way" for ever
    (measured: PSBox Cloud Gaming, installed for an hour; PC5, whose copy had failed)."""
    def row(said="App is on its way to the PS5. It needs kstuff."):
        return {"id": "d1", "lane": "fetch", "state": "playable", "msg": said, "result": {"ok": True, "message": said},
                "phb": {"title": "App", "outcome": "delivered", "per": {"ps5": {"outcome": "delivered", "message": said}},
                        "steps": [{"k": "download", "state": "done"},
                                  {"k": "deliver", "state": "queued", "child": "c1", "console": "ps5"},
                                  {"k": "note", "state": "todo", "console": "ps5"}]}}
    q = S.Queue.__new__(S.Queue)
    q.lock = threading.RLock()
    r = row()
    q.tasks, q.order = {"d1": r}, ["d1"]
    q._phb_note_step("c1", "done")
    ok(r["phb"]["outcome"] == "installed" and r["msg"] == "App is on the PS5. It needs kstuff."
       and r["phb"]["per"]["ps5"]["message"] == r["msg"] == r["result"]["message"],
       "a row whose install is over says it is there", repr((r["msg"], r["phb"]["per"])))
    r = row()
    c = {"id": "c1", "lane": "mount", "state": "error", "msg": "No room on that drive"}
    out = S._phb_settle_notes([dict(r), c])[0]
    ok(out["msg"].startswith("App did not get onto the PS5. No room on that drive.") and out["msg"].endswith("It needs kstuff.")
       and out["phb"]["per"]["ps5"]["outcome"] == "failed" and "on its way" not in json.dumps(out["phb"]),
       "...and one whose install failed says that, in the install's own words", repr((out["msg"], out["phb"]["per"])))
    ok(r["msg"].startswith("App is on its way"), "...(the snapshot only: the stored row is not written)", r["msg"])
    ok(S._phb_way_over("Something else.", "done") == "Something else." and S._phb_way_over("", "error", "x") == "",
       "...any other sentence is left as it is")


def t_ours_staged_how():
    """D1: ours delivered into a slot that is in Payload Manager's autoload starts at the next boot;
    otherwise its tile's Restart starts it."""
    elf = _elf("PKG-MUTANT-SHOP.elf")
    ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True,
            "file": "PKG-MUTANT-SHOP.elf", "title": "PKG MUTANT SHOP", "have": True,
            "version": "3.99.6", "version_from": "file"}
    for auto, want in ((True, "boot"), (False, "idle")):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
            "autoload": ["pkg-mutant-shop"] if auto else [],
            "pm": [{"n": "pkg-mutant-shop", "slot": "pkg-mutant-shop", "f": "PKG-MUTANT-SHOP.elf",
                    "layout": 2, "primary": True, "s": 1, "m": 1, "sha": "44" * 32,
                    "rv": "3.99.5", "vf": "embedded"}]})
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([ours]))
        stub(P, "ours_source", lambda cfg, it: (elf, "3.99.6"))
        stub(P, "ours_version", lambda p: "3.99.6")
        stub(S._DetachedHandler, "_place_ours",
             lambda self, it, **kw: " Put on ps5 where the payload manager will find it.")
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_deliver(
                {"id": "pkg-mutant-shop", "platform": "PS5", "console": "ps5"}))
        finally:
            unstub()
        ok(d.get("outcome") == "staged" and d.get("staged_how") == want
           and d.get("next") == "restart",
           "D1: ours staged %s autoload reads staged_how %s" % ("into" if auto else "outside",
                                                                want), repr(d)[:300])


def t_press_ids():
    """E1: an Update or Get press answers which console it was for, both ways."""
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {})
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([SMP]))
    stub(P, "local_path", lambda cfg, it: None)
    try:
        h = S._DetachedHandler(srv)
        for fn in (h._payloads_update, h._payloads_get):
            d = _doc(fn({"id": "shadowmountplus", "platform": "PS5", "async": 1, "deliver": 1,
                         "console": "cid5"}))
            ok(d.get("console") == "ps5" and d.get("console_id") == "cid5",
               "E1: %s's press answer names the console both ways" % fn.__name__, repr(d)[:300])
        d = _doc(h._payloads_update({"id": "shadowmountplus", "platform": "PS5", "async": 1,
                                     "console": "all"}))
        ok(d.get("console") == "all", "...and a press for every console says so", repr(d)[:200])
    finally:
        unstub()


def t_pc_ahead_behind_shape():
    """A7.4: a package number does not rank against a tag that only adds a build count to it
    (RArch); every other number still ranks, so the downgrade guard still asks."""
    it4 = {"kind": "homebrew", "platform": "PS4", "title_id": "X"}
    pc = lambda v: {"held": True, "version": v, "version_from": ""}        # noqa: E731
    con = lambda v: {"version": v, "version_from": "taken"}                 # noqa: E731
    r0 = P.pc_ahead_behind(it4, con("rarch-v1.22.2-14"), pc("1.22.2"))
    ok((r0.get("pc_ahead"), r0.get("pc_behind")) == (False, False),
       "RArch's APP_VER 1.22.2 is not ranked against rarch-v1.22.2-14")
    ok(P.pc_ahead_behind(it4, con("v1.12.1"), pc("01.12"))["pc_behind"] is True,
       "...but 01.12 against v1.12.1 is this PC behind, so the downgrade guard asks")
    ok(P.pc_ahead_behind(it4, con("v04.17"), pc("04.16"))["pc_behind"] is True,
       "...and DolphinPS4's 04.16 against v04.17 is behind (T-A1)")


def t_restart_left_out_is_a_step():
    """D1 / G4 T-C1: a running payload that is only staged has a restart step that says why it
    was left - a game running here - and the row says what is left to do."""
    elf = _elf("shadowmountplus.elf", b"\x01" * 2000)
    esha = P.sha256(elf)
    smp = dict(SMP, sha256=esha)
    run = {"live": ["shadowmountplus.elf"], "live_x": [{"n": "shadowmountplus", "pid": 104}],
           "live_asked": ["shadowmountplus"]}
    for current in (False, True):
        srv = make_server()
        ANSWERS.clear()
        sha = esha if current else "ec" * 32
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", dict(run, **{
            "have": [{"n": "shadowmountplus.elf", "s": 9, "m": 1, "sha": sha, "rv": "",
                      "vf": "", "ns": sha, "by": "pc"}],
            "pm": [{"n": "shadowmountplus", "slot": "shadowmountplus", "f": "shadowmountplus.elf",
                    "layout": 2, "primary": True, "s": 9, "m": 1, "sha": sha, "rv": "",
                    "vf": ""}],
            "ran": [{"n": "shadowmountplus", "sha": "bb" * 32, "rv": "1.7beta6-fix2", "path": "/x",
                     "at": 1, "boot": 1792888611, "up": 1, "now": True, "by": "autoload"}]}),
            game="PPSA01234")
        calls = []
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
            calls.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped",
                                         "steps": [{"k": "note", "state": "done"}]})))
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([smp]))
        stub(P, "local_path", lambda cfg, it: elf)
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_deliver(
                {"id": "shadowmountplus", "platform": "PS5", "console": "ps5", "tag": "1.7beta7",
                 "sha": esha}))
        finally:
            unstub()
        rs = [s for s in d.get("steps") or [] if s.get("k") == "restart"]
        ok(rs and rs[0].get("state") == "skipped" and rs[0].get("why") == "game-running"
           and d.get("next") == "after-game" and d.get("outcome") == "staged"
           and not any("restart=1" in c for c in calls),
           "T-C1: %s, a game running: the restart step is skipped, saying why, and the row says "
           "close the game first" % ("already holding the release" if current else "delivered"),
           repr(d)[:400])


def t_record_step_at_the_verdict():
    """D1: a folder app's delivery is a copy step handed to the mount lane, its "Record the
    version" step waits for the install's verdict, then reads done - or skipped when that install
    did not finish; the item's needs are said; the lane's start and verdict are logged."""
    root = tempfile.mkdtemp(prefix="pms-folder-")
    app = os.path.join(root, "FAKE77031")
    os.makedirs(app)
    with io.open(os.path.join(app, "eboot.bin"), "wb") as f:
        f.write(b"EBOOT")
    it = {"id": "FAKE77031", "kind": "homebrew", "platform": "PS5", "title": "Playden",
          "title_id": "FAKE77031", "shape": "folder", "version": "v0.7.0",
          "version_from": "release", "have": True, "size": 5,
          "needs": "needs kstuff, ShadowMountPlus and the ELF loader running",
          "console_lines": [{"file": "/data/x.txt", "line": "FAKE77031"}]}
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {})
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([it]))
    stub(P, "local_path", lambda cfg, x: app)
    stub(P, "ensure_console_lines", lambda b, x, log=None, **kw: (True, "Added its line.", 1))
    h = S._DetachedHandler(srv)
    h._payloads_act = lambda what, body: ({"ok": True, "ids": ["job-9"]}, 200)
    h._space_refusal = lambda body, targets: None
    out = io.StringIO()
    _so = sys.stdout
    try:
        sys.stdout = out
        d = _doc(h._payloads_deliver({"id": "FAKE77031", "platform": "PS5", "console": "ps5",
                                      "tag": "v0.7.0"}))
    finally:
        sys.stdout = _so
        unstub()
    st = d.get("steps") or []
    ok(st and st[0].get("k") == "deliver" and st[0].get("child") == "job-9"
       and any(s.get("k") == "lines" for s in st)
       and st[-1].get("k") == "note" and st[-1].get("state") == "todo",
       "D1: a folder app's delivery is a copy handed to the mount lane; what goes with it next; "
       "the record last, waiting", repr(st))
    ok("It needs kstuff, ShadowMountPlus and the ELF loader running." in str(d.get("message")),
       "...and the delivery says what has to be running for it to work", d.get("message"))
    ok(d.get("needs") == "It needs kstuff, ShadowMountPlus and the ELF loader running.",
       "...and hands that sentence on by itself, for the download row's own words (D1)",
       d.get("needs"))
    ok("Playden v0.7.0 -> PS5: handed to the mount lane (job-9)" in out.getvalue(),
       "C2: the mount lane's start is logged", out.getvalue()[-300:])
    # THE ROW, THE VERDICT AND THE NOTE.
    q = srv.queue
    S.queue_fetch(srv, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "FAKE77031", "console": "ps5"}}],
                  targets=["ps5"])
    t = q.tasks[q.order[-1]]
    stub(S._DetachedHandler, "_payloads_update",
         lambda self, body: {"ok": True, "tag": "v0.7.0", "sha256": "ab" * 32, "proven": True})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: dict(d, ids=["job-9"]))
    try:
        q._run_fetch(t)
    finally:
        unstub()
    srv._pl_child_facts["job-9"] = {"tid": "FAKE77031", "plat": "PS5", "console": "ps5",
                                    "tag": "v0.7.0", "sha": "ab" * 32, "eboot": "cd" * 32,
                                    "by": "pc", "title": "Playden"}
    stub(P, "note_taken_on_console", lambda b, x, tag, **kw: True)
    stub(P, "live_catalog", catalogue([it]))
    out = io.StringIO()
    try:
        sys.stdout = out
        q._finished_installing({"id": "job-9", "console": "ps5", "title_id": "FAKE77031"})
        end = time.time() + 3
        while time.time() < end and not any(
                s.get("k") == "note" and s.get("state") == "done" for s in t["phb"]["steps"]):
            time.sleep(0.02)
    finally:
        sys.stdout = _so
        unstub()
    notes = [s for s in t["phb"]["steps"] if s.get("k") == "note"]
    ok(notes and notes[0].get("state") == "done",
       "D1: the record step reads done once the install's verdict wrote the note", repr(notes))
    _cp = [s for s in t["phb"]["steps"] if s.get("child") == "job-9"]
    ok(_cp and _cp[0].get("state") == "done" and t["phb"].get("outcome") == "installed"
       and (t["phb"].get("per") or {}).get("ps5", {}).get("outcome") in ("installed", None),
       "D1: ...and the copy step itself reads done and the row says installed, in the data - not "
       "only on a page that can still see the install row (found live: PSFlyCast stayed 'queued')",
       repr((_cp, t["phb"].get("outcome"), t["phb"].get("per"))))
    ok("Playden v0.7.0 -> PS5: installed (job-9)" in out.getvalue(),
       "C2: ...and the lane's verdict is logged", out.getvalue()[-300:])
    # AN INSTALL THAT ENDED WITHOUT INSTALLING: the record step reads skipped on /api/queue.
    for s in t["phb"]["steps"]:
        if s.get("k") == "note":
            s["state"] = "todo"
    q.add({"name": "Playden", "kind": "backup", "lane": "mount", "console": "ps5"})
    child = q.tasks[q.order[-1]]
    child["state"] = "error"
    for s in t["phb"]["steps"]:
        if s.get("child"):
            s["child"] = child["id"]
    rows = S._phb_settle_notes(q.snapshot())
    row = next(r for r in rows if r.get("id") == t["id"])
    ok([s.get("state") for s in row["phb"]["steps"] if s.get("k") == "note"] == ["skipped"]
       and [s.get("state") for s in t["phb"]["steps"] if s.get("k") == "note"] == ["todo"],
       "...one whose install ended without installing reads skipped (on what /api/queue shows)",
       repr(row["phb"]["steps"]))
    # ...and a copy step still waiting on that install row reads how it ended: error, or skipped
    # for a canceled one (snapshot only, as the note)
    for _cs, _want in (("error", "error"), ("canceled", "skipped")):
        child["state"] = _cs
        for s in t["phb"]["steps"]:
            if s.get("child"):
                s["state"] = "queued"
        rows = S._phb_settle_notes(q.snapshot())
        row = next(r for r in rows if r.get("id") == t["id"])
        ok([s.get("state") for s in row["phb"]["steps"] if s.get("child")] == [_want]
           and [s.get("state") for s in t["phb"]["steps"] if s.get("child")] == ["queued"],
           "...a copy step whose install row ended %s reads %s on what /api/queue shows" % (_cs, _want),
           repr(row["phb"]["steps"]))
    child["state"] = "error"
    # A VERDICT BEFORE THE ROW HAS ITS STEPS is kept and applied when they land.
    srv2 = make_server()
    srv2.queue._phb_note_step("job-44", "done")
    S.queue_fetch(srv2, it, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "FAKE77031", "console": "ps5"}}],
                  targets=["ps5"])
    t2 = srv2.queue.tasks[srv2.queue.order[-1]]
    stub(S._DetachedHandler, "_payloads_update",
         lambda self, body: {"ok": True, "tag": "v0.7.0", "sha256": "ab" * 32, "proven": True})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: {
        "ok": True, "outcome": "delivered", "ids": ["job-44"],
        "steps": [{"k": "deliver", "state": "queued", "child": "job-44"},
                  {"k": "note", "state": "todo"}]})
    try:
        srv2.queue._run_fetch(t2)
    finally:
        unstub()
    ok([s.get("state") for s in t2["phb"]["steps"] if s.get("k") == "note"] == ["done"],
       "...and a verdict that came before the row had its steps is applied when they land",
       repr(t2["phb"]["steps"]))


# =================================================================================================
# PASS 3 (CONTRACT 0.6, the G4 trace): one named check per finding fixed in this pass, each
# perturbed once to prove it fails.
# =================================================================================================
def t_pending_row_kept():
    """A8 / G4 T-C1: a payload whose release is staged while the old copy still runs stays a
    drawer row that names what runs and says it only waits - when this PC already holds the
    release's bytes (what its own Update leaves), and for a payload that is not same_size, whose
    console copy is the release's exact length."""
    doc = json.load(io.open(os.path.join(HERE, "fixtures", "update_rows_cases.json"),
                            encoding="utf-8"))
    rows = dict((c["id"], c) for c in doc.get("cases_3995") or [])
    # ...AND ONE WHOSE RUNNING COPY NOBODY HAS NAMED YET: still a row, with nothing to name it by.
    un = json.loads(json.dumps(rows.get("pending-is-release-pc-holds-new") or {}))
    if un:
        un["id"] = "pending-is-release-running-unnamed"
        for r in un["answer"]["state"].get("ran") or []:
            r["rv"] = ""
        un["expect"] = dict(un["expect"], have="")
        rows[un["id"]] = un
    # ...AND ONE WHOSE STAGED COPY THE CONSOLE CANNOT NAME YET: only its sha says it is the release.
    sn = json.loads(json.dumps(rows.get("pending-is-release-pc-holds-new") or {}))
    if sn:
        sn["id"] = "pending-is-release-staged-unnamed"
        for r in (sn["answer"]["state"].get("pm") or []) + (sn["answer"]["state"].get("have")
                                                            or []):
            r.update(rv="", vf="")
            if "v" in r:
                r["v"] = ""
        rows[sn["id"]] = sn
    for cid, nodig in (("pending-is-release-pc-holds-new", False),
                       ("pending-not-same-size-ftpsrv", False),
                       ("pending-is-release-running-unnamed", False),
                       ("pending-is-release-staged-unnamed", False),
                       # ...AND A RELEASE THAT STATES NO sha256 (a direct source, an older asset):
                       # the console's own name for the staged copy says it is the release.
                       ("pending-is-release-pc-holds-new", True),
                       ("pending-not-same-size-ftpsrv", True)):
        c = rows.get(cid)
        ok(c is not None, "update_rows_cases.json has %s" % cid)
        if c is None:
            continue
        srv = make_server()
        ANSWERS.clear()
        ans = json.loads(json.dumps(c["answer"]))
        ans["console"] = "cid5"
        ANSWERS["10.250.0.5"] = ans
        it = dict(c["item"])
        rel = json.loads(json.dumps(dict(c["release"], url="u", published="x")))
        if nodig:
            for a in rel.get("assets") or []:
                a.pop("digest", None)
            cid += " (no digest)"
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([it]))
        stub(P, "local_path", lambda cfg, x: None)
        stub(P, "sweep_upstreams", lambda its, **kw: [dict(rel) for _ in its])
        stub(P, "gh_token", lambda cfg: "")
        stub(P, "remember_version", lambda *a, **k: True)
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_updates({"console": ["ps5"]}))
        finally:
            unstub()
        row = (d.get("items") or [{}])[0]
        ok(row.get("newer") is True and row.get("pending_release") is True
           and row.get("have") == c["expect"]["have"] and not row.get("why")
           and (row.get("pending") or {}).get("why") == "restart",
           "A8: %s - the row stays in the drawer, names what runs, and says the release only "
           "waits for a restart" % cid,
           repr(dict((k, row.get(k)) for k in ("newer", "have", "have_from", "why",
                                               "pending_release", "pending"))))


def t_restart_failure_says_why():
    """C3.3 / D1: a restart the console tried and could not do is an error step with the console's
    own sentence, and `next` is one of D1's words or nothing - never "restart it from its tile"
    beside a press the console would refuse the same way. On the Restart press, on an Update's
    own delivery and on the restart-only step. One held back (another restart running) stays
    skipped and says restart it."""
    said = "It is not in Payload Manager's list, so it was not restarted - start it from its tile"
    elf = _elf("shadowmountplus-r.elf", b"\x05" * 900)
    esha = P.sha256(elf)
    smp = dict(SMP, sha256=esha)

    def answer(slot_sha):
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {
            "live": ["shadowmountplus.elf"], "live_x": [{"n": "shadowmountplus", "pid": 104}],
            "live_asked": ["shadowmountplus"],
            "have": [{"n": "shadowmountplus.elf", "s": 9, "m": 1, "sha": slot_sha, "rv": "",
                      "vf": "", "ns": slot_sha, "by": "pc"}],
            "pm": [{"n": "shadowmountplus", "slot": "shadowmountplus", "f": "shadowmountplus.elf",
                    "layout": 2, "primary": True, "s": 9, "m": 1, "sha": slot_sha, "rv": "",
                    "vf": ""}],
            "ran": [{"n": "shadowmountplus", "sha": "bb" * 32, "rv": "1.7beta6-fix2", "path": "/x",
                     "at": 1, "boot": 1792888611, "up": 1, "now": True, "by": "autoload"}]})

    def apply_says(rword, why, msg, calls, poll=None):
        def fj(ip, path, post=False, timeout=8):
            calls.append(path)
            if path.startswith("/api/payloads/apply"):
                asked = "restart=1" in path
                j = {"ok": True, "staged": "/x", "restart": rword if asked else "skipped",
                     "rid": 3 if (asked and rword == "started") else 0,
                     "why": why if asked else "", "running": True,
                     "steps": [{"k": "note", "state": "done"}, {"k": "stage", "state": "done"}]
                     + ([{"k": "restart", "state": "error" if rword == "failed" else
                          "doing" if rword == "started" else "skipped"}] if asked else [])}
                if msg and asked:
                    j["message"] = msg
                return 200, j
            if path.startswith("/api/payloads/restarted") and poll:
                return 200, dict(poll, ok=True, id=3)
            return 404, None
        return fj

    def run(fn, body, slot_sha, rword, why, msg, poll=None):
        srv = make_server()
        answer(slot_sha)
        calls = []
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", apply_says(rword, why, msg, calls, poll))
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([smp]))
        stub(P, "local_path", lambda cfg, it: elf)
        stub(P, "known_versions", lambda root=None: {})
        try:
            return _doc(getattr(S._DetachedHandler(srv), fn)(dict(body))), calls
        finally:
            unstub()
    press = {"id": "shadowmountplus", "platform": "PS5", "console": "ps5", "confirm": 1}
    d, calls = run("_payloads_restart", press, esha, "failed", "no-process", said)
    ok(d.get("ok") is False and d.get("why") == "no-process" and d.get("message") == said + "."
       and d.get("next") == "" and any("restart=1" in c for c in calls),
       "C3.3: the Restart press answers with the console's own sentence and no stray `next`",
       repr(d)[:300])
    up = {"id": "shadowmountplus", "platform": "PS5", "console": "ps5", "tag": "1.7beta7",
          "sha": esha}
    for label, slot in (("an Update's own delivery", "ec" * 32),
                        ("the restart-only step", esha)):
        d, calls = run("_payloads_deliver", up, slot, "failed", "no-process", said)
        rs = [s for s in d.get("steps") or [] if s.get("k") == "restart"]
        ok(len(rs) == 1 and rs[0].get("state") == "error" and rs[0].get("msg") == said + "."
           and rs[0].get("why") == "no-process" and d.get("next") in ("",) + P.D1_NEXT
           and d.get("next") != "restart" and any("restart=1" in c for c in calls),
           "D1: on %s a failed restart is an error step carrying the console's sentence, and the "
           "row does not say restart it" % label, repr(d)[:500])
    for label, slot in (("an Update's own delivery", "ec" * 32),
                        ("the restart-only step", esha)):
        d, calls = run("_payloads_deliver", up, slot, "busy", "busy", "")
        rs = [s for s in d.get("steps") or [] if s.get("k") == "restart"]
        ok(len(rs) == 1 and rs[0].get("state") == "skipped" and rs[0].get("why") == "busy"
           and d.get("next") == "restart",
           "...while on %s one held back by another restart is skipped and says restart it"
           % label, repr(d)[:400])
    d, calls = run("_payloads_restart", press, esha, "busy", "busy", "")
    ok(d.get("ok") is False and d.get("next") == "restart"
       and d.get("message") == "ShadowMountPlus is already being restarted.",
       "...and the press says it is already being restarted, and to restart it", repr(d)[:300])
    # THE CONSOLE'S OWN GUARD SAID NO (it saw a game or a transfer this PC had not): on every path
    # the row says to wait for it - never "restart it from its tile", which it would refuse again.
    for why, want in (("game-running", "after-game"), ("transfer-running", "after-transfer")):
        for label, slot in (("an Update's own delivery", "ec" * 32),
                            ("the restart-only step", esha)):
            d, calls = run("_payloads_deliver", up, slot, "skipped", why, "")
            rs = [s for s in d.get("steps") or [] if s.get("k") == "restart"]
            ok(len(rs) == 1 and rs[0].get("state") == "skipped" and rs[0].get("why") == why
               and d.get("next") == want and any("restart=1" in c for c in calls),
               "C3.1: on %s a restart the console declined (%s) says %s" % (label, why, want),
               repr((rs, d.get("next")))[:400])
    # THE CONSOLE'S WORKER STARTED IT AND IT DID NOT COME BACK: the worker's own sentence, no
    # "restart it" beside it - on the press and on a delivery.
    back = "It did not come back - start it from its tile"
    poll = {"state": "failed", "why": "did-not-come-back", "msg": back}
    d, calls = run("_payloads_restart", press, esha, "started", "", "", poll)
    ok(d.get("ok") is False and d.get("message") == back + "." and d.get("next") == ""
       and any(c.startswith("/api/payloads/restarted?id=3") for c in calls),
       "C3.3: a restart the worker could not bring back answers with its sentence and no `next`",
       repr(d)[:300])
    d, calls = run("_payloads_deliver", up, "ec" * 32, "started", "", "", poll)
    rs = [s for s in d.get("steps") or [] if s.get("k") == "restart"]
    ok(len(rs) == 1 and rs[0].get("state") == "error" and rs[0].get("msg") == back + "."
       and d.get("next") == "",
       "...and on a delivery the restart step carries it, with no 'restart it' beside it",
       repr(d)[:400])
    # THE PC'S OWN RESTART OF AN OLDER CONSOLE SAYS WHAT TO DO WHEN THE OLD COPY WILL NOT STOP.
    class _PM(object):
        def processes(self):
            return [{"pid": 5, "name": "shadowmountplus.elf"}]

        def kill(self, pid):
            return True

        def load(self, path):
            return True
    br = S.Ps5Bridge.__new__(S.Ps5Bridge)
    br._pldmgr = _PM()
    rr = br.restart_payload("shadowmountplus", "/data/pldmgr/payloads/local/smp/smp.elf",
                            kill_wait=0)
    ok(rr.get("why") == "did-not-stop" and "restart the console" in str(rr.get("msg")),
       "C3.3: the PC's restart says restart the console when the old copy will not stop",
       repr(rr))
    ok(P.restart_next("no-process") == "" and P.restart_next("game-running") == "after-game"
       and P.restart_next("did-not-stop") == "restart-console"
       and P.restart_next("never", autoload=True) == "next-boot"
       and all(P.restart_next(w) in ("",) + P.D1_NEXT for w in (
           "no-process", "no-slot", "load-refused", "did-not-come-back", "timeout", "busy",
           "no-thread", "no-memory", "manual", "never", "helper", "not-running",
           "not-in-catalogue", "stage-only", "transfer-running", "ps4-cannot-stop")),
       "restart_next answers in D1's words only")


def t_download_step_sentence():
    """D1 / C1: the download step says what came down and nothing else - never "send it from its
    tile" on a row that delivers it (an ELF and an archive alike), never the unpack step's
    sentence a second time - while a download that only fetches keeps its 3.99.4 sentence."""
    elfp = _elf("ps5-linux-loader.elf", b"\x09" * 5000)
    loader = {"id": "ps5-linux-loader", "kind": "payload", "platform": "PS5",
              "file": "ps5-linux-loader.elf", "asset": "ps5-linux-loader", "ext": ".elf",
              "shape": "elf", "title": "PS5 Linux loader", "repo": "a/loader", "have": False}
    zipped = {"id": "playden", "kind": "homebrew", "platform": "PS5", "asset": "playden-ps5",
              "ext": ".zip", "shape": "zip", "title": "Playden", "repo": "a/playden",
              "have": False}
    rel = {"tag": "v1", "lane": "api", "assets": [
        {"name": "ps5-linux-loader.elf", "size": 313088, "digest": "sha256:" + "2e" * 32,
         "url": "u"},
        {"name": "playden-ps5-0.7.0.zip", "size": 0, "digest": "sha256:" + "3e" * 32,
         "url": "u"}]}

    def fake_dl(cfg, item, a, **kw):
        info = kw.get("info")
        if info is not None:
            info.update(bytes=313088 if a["name"].endswith(".elf") else 2097152, name=a["name"])
        return True, "Downloaded %s." % a["name"], ""
    srv = make_server()
    stub(P, "live_catalog", catalogue([loader, zipped]))
    stub(P, "upstream_lanes", lambda it, **kw: (json.loads(json.dumps(rel)), []))
    stub(P, "download_asset", fake_dl)
    stub(P, "local_path", lambda cfg, it: elfp if it.get("kind") == "payload" else None)
    stub(P, "remember_version", lambda *a, **k: True)
    h = S._DetachedHandler(srv)
    try:
        dl = _doc(h._payloads_get({"id": "ps5-linux-loader", "platform": "PS5", "_job": 1,
                                   "deliver": 1, "force": 1}))
        plain = _doc(h._payloads_get({"id": "ps5-linux-loader", "platform": "PS5", "_job": 1,
                                      "force": 1}))
        stub(S._DetachedHandler, "_open_archive",
             lambda self, ident, plat, **kw: (True, "Opened the app folder.", {}))
        zd = _doc(h._payloads_get({"id": "playden", "platform": "PS5", "_job": 1, "deliver": 1,
                                   "force": 1}))
        zu = _doc(h._payloads_update({"id": "playden", "platform": "PS5", "_job": 1,
                                      "deliver": 1, "force": 1}))
    finally:
        unstub()
    ok(dl.get("download_msg") == "Downloaded ps5-linux-loader.elf (306 KB)"
       and "from its tile" not in str(dl.get("message"))
       and "from its tile" not in str(dl.get("download_msg")),
       "C1: a Get that delivers says what came down, never 'send it from its tile'", repr(dl)[:300])
    ok(str(plain.get("message")).endswith("Send it to a console from its tile.")
       and plain.get("download_msg") == "Downloaded ps5-linux-loader.elf (306 KB)",
       "...while a Get that only fetches keeps that sentence (3.99.4)", repr(plain)[:300])
    ok("ready to send from its tile" not in str(zd.get("message"))
       and "Opened" not in str(zd.get("download_msg"))
       and zd.get("download_msg") == "Downloaded playden-ps5-0.7.0.zip (2.00 MB)"
       and any(s.get("k") == "unpack" and s.get("msg") == "Opened the app folder."
               for s in zd.get("steps") or []),
       "...an archive's Get that delivers neither says so nor repeats the unpack sentence",
       repr(zd)[:400])
    ok("Opened" not in str(zu.get("download_msg"))
       and str(zu.get("download_msg")).startswith("Downloaded playden-ps5-0.7.0.zip")
       and any(s.get("k") == "unpack" for s in zu.get("steps") or []),
       "D1: an Update's download step does not repeat the unpack step's sentence",
       repr(zu)[:400])


def t_get_own_numbers_not_kept():
    """A Get of a build numbered apart from its tags is never refused as "yours is newer": RArch's
    cores say 2.22 in a release tagged rarch-v1.22.2-15 (found in the owner's test of 3.99.5). A
    copy that really is newer by one numbering is still kept."""
    pkgp = _elf("IV0000-BGEN00071_00-RARCHCOREINST000.pkg", b"\x7fCNT" + b"\x00" * 4000)
    cores = {"id": "BGEN00071", "kind": "homebrew", "platform": "PS4", "title": "RArch cores",
             "title_id": "BGEN00071", "file": "IV0000-BGEN00071_00-RARCHCOREINST000.pkg",
             "asset": "BGEN00071", "ext": ".pkg", "shape": "pkg", "repo": "gen04177/rarch-ps4",
             "have": True, "version": "2.22", "app_version": "2.22", "own_numbers": True}
    xpl = {"id": "PS4XPLR", "kind": "homebrew", "platform": "PS4", "title": "PS4-Xplorer",
           "title_id": "PS4XPLR00", "file": "PS4-Xplorer.pkg", "asset": "PS4-Xplorer",
           "ext": ".pkg", "shape": "pkg", "repo": "a/xplorer", "have": True, "version": "2.08"}
    rels = {"gen04177/rarch-ps4": {"tag": "rarch-v1.22.2-15", "lane": "api", "assets": [
                {"name": "IV0000-BGEN00071_00-RARCHCOREINST000.pkg", "size": 4005,
                 "digest": "sha256:" + "4c" * 32, "url": "u"}]},
            "a/xplorer": {"tag": "2.07", "lane": "api", "assets": [
                {"name": "PS4-Xplorer.pkg", "size": 10, "digest": "sha256:" + "5d" * 32,
                 "url": "u"}]}}
    fetched = []

    def fake_dl(cfg, item, a, **kw):
        fetched.append(a["name"])
        return True, "Downloaded %s." % a["name"], ""
    srv = make_server()
    stub(P, "live_catalog", catalogue([cores, xpl]))
    stub(P, "upstream_lanes", lambda it, **kw: (json.loads(json.dumps(rels[it["repo"]])), []))
    stub(P, "download_asset", fake_dl)
    stub(P, "local_path", lambda cfg, it: pkgp)
    stub(P, "remember_version", lambda *a, **k: True)
    h = S._DetachedHandler(srv)
    try:
        c = _doc(h._payloads_get({"id": "BGEN00071", "platform": "PS4", "_job": 1}))
        x = _doc(h._payloads_get({"id": "PS4XPLR", "platform": "PS4", "_job": 1}))
    finally:
        unstub()
    ok(c.get("ok") and not c.get("kept") and c.get("error_code") != "older"
       and "IV0000-BGEN00071_00-RARCHCOREINST000.pkg" in fetched,
       "a Get of an own-numbered build (cores 2.22, tag rarch-v1.22.2-15) is not refused as "
       "'yours is newer' - it fetches the release", repr(c)[:300])
    ok(x.get("kept") and x.get("error_code") == "older" and "PS4-Xplorer.pkg" not in fetched,
       "...while a copy that really is newer by one numbering (2.08 over 2.07) is still kept",
       repr(x)[:300])


class FakeBridgeDev(FakeBridge):
    """A bridge whose console reports its drives (the real _space_refusal reads /api/devices)."""
    def __init__(self, c, plat, apps=None, free=0):
        FakeBridge.__init__(self, c, plat, apps)
        self.free = free
        # The console's own answer for a folder app it already has (Ps5Bridge.already_installed).
        self._already = "RetroArch is already mounted on PS5"

    def _shop(self, path, timeout=0):
        if path == "/api/devices":
            return {"ps5": [{"id": "ext1", "detected": True, "free": self.free, "label": "M.2"}]}
        return {}

    def title_is_mounted(self, tid):
        return True


RA = {"id": "PPSA99169", "kind": "homebrew", "platform": "PS5", "title_id": "PPSA99169",
      "title": "RetroArch", "shape": "folder", "version": "v4.0.0-beta-4",
      "version_from": "release", "have": True, "size": 2472706579, "app_version": "01.00"}


def _ra_folder():
    root = tempfile.mkdtemp(prefix="pms-ra-")
    app = os.path.join(root, "PPSA99169")
    os.makedirs(app)
    with io.open(os.path.join(app, "eboot.bin"), "wb") as f:
        f.write(b"EBOOT2")
    return app


def _ra_answer(root):
    st = {"apps": ["PPSA99169"] if root else [],
          "taken": [{"t": "ppsa99169", "v": "v2.0.0-beta-2", "ns": "", "by": "pc",
                     "eboot": "c3" * 32, "m": 1}] if root else [],
          "apps_fp": [{"t": "PPSA99169", "root": root, "s": 5, "m": 2, "sha": "d4" * 32,
                       "rv": ""}] if root else []}
    return api2_answer("PS5", "cid5", st, hb_root="/mnt/ext1/homebrew")


def t_second_press_joins():
    """C2 / 0.6: a second Update while the first one's copy or install is still under way joins
    it - an app folder and a package alike - instead of queueing a second 2.47 GB copy or a second
    install; and a delivery never sends force (0.4: reinstall only)."""
    app = _ra_folder()
    for joined in (True, False):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = _ra_answer("/mnt/ext1/homebrew")
        if joined:
            srv.queue.add({"name": "RetroArch", "title_id": "PPSA99169", "kind": "backup",
                           "lane": "mount", "console": "ps5"})
        acts = []
        h = S._DetachedHandler(srv)
        h._payloads_act = lambda what, body: (acts.append(dict(body))
                                              or ({"ok": True, "ids": ["job-77"]}, 200))
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([RA]))
        stub(P, "local_path", lambda cfg, x: app)
        try:
            d = _doc(h._payloads_deliver({"id": "PPSA99169", "platform": "PS5", "console": "ps5",
                                          "tag": "v4.0.0-beta-4"}))
        finally:
            unstub()
        st = [s for s in d.get("steps") or [] if s.get("k") == "deliver"]
        if joined:
            mine = [t["id"] for t in srv.queue.snapshot() if t.get("lane") == "mount"]
            ok(not acts and len(mine) == 1 and st and st[0].get("child") == mine[0]
               and st[0].get("state") == "queued" and st[0].get("why") == "joined"
               and d.get("outcome") == "delivered",
               "C2: a second Update joins the app folder's copy already under way - no second copy",
               repr((acts, mine, d))[:400])
        else:
            ok(acts and not acts[0].get("force") and acts[0].get("reinstall") == 1
               and acts[0].get("drive") == "ext1",
               "0.4/0.6: an app folder's delivery sends reinstall into the console's own root, "
               "never force", repr(acts)[:300])
    srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0}])
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"], "taken": [
        {"t": "bgen00070", "v": "rarch-v1.22.2-14", "ns": "4c" * 32, "by": "pc", "eboot": "",
         "m": 1}]})
    srv.queue.add({"name": "RArch", "title_id": "BGEN00070", "kind": "base", "lane": "install",
                   "console": "ps4"})
    acts = []
    h = S._DetachedHandler(srv)
    h._payloads_act = lambda what, body: (acts.append(dict(body))
                                          or ({"ok": True, "ids": ["job-78"]}, 200))
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([RARCH]))
    stub(P, "local_path", lambda cfg, x: _PKG)
    stub(P, "known_versions", lambda root=None: {})
    try:
        d = _doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4",
                                      "tag": "rarch-v1.22.2-15", "sha": _PKG_SHA}))
    finally:
        unstub()
    st = [s for s in d.get("steps") or [] if s.get("k") == "install"]
    ok(not acts and st and st[0].get("why") == "joined" and st[0].get("state") == "queued",
       "...and a package's delivery joins its install already in the queue", repr((acts, d))[:400])

    # WHAT IS NOT JOINED: the same title going to the OTHER console, and a row of the same title
    # and console that puts nothing on it (a copy to this PC, a download).
    def deliver_with(rows):
        srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2",
                                  "install_status": 0}])
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"]})
        for r in rows:
            srv.queue.add(dict({"name": "RArch", "title_id": "BGEN00070", "kind": "base"}, **r))
        acts = []
        h = S._DetachedHandler(srv)
        h._payloads_act = lambda what, body: (acts.append(dict(body))
                                              or ({"ok": True, "ids": ["job-79"]}, 200))
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([RARCH]))
        stub(P, "local_path", lambda cfg, x: _PKG)
        stub(P, "known_versions", lambda root=None: {})
        try:
            d = _doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4",
                                          "tag": "rarch-v1.22.2-15", "sha": _PKG_SHA}))
        finally:
            unstub()
        return acts, [s for s in d.get("steps") or [] if s.get("k") == "install"]
    acts, st = deliver_with([{"lane": "install", "console": "ps5"}])
    ok(len(acts) == 1 and st and st[0].get("why") != "joined",
       "C2: an install of the same title on the other console is not joined", repr((acts, st)))
    acts, st = deliver_with([{"lane": "pc-copy", "console": "ps4"},
                             {"lane": "fetch", "console": "ps4"}])
    ok(len(acts) == 1 and st and st[0].get("why") != "joined",
       "...nor a row that puts nothing on that console (a copy to this PC, a download)",
       repr((acts, st)))

    # TWO DELIVERIES AT ONCE (two windows, ThreadingHTTPServer): one install, and the other joins.
    srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0}])
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"]})
    acts, outs = [], []

    def slow_act(what, body):
        acts.append(dict(body))
        time.sleep(0.4)                     # the console's checks before anything is queued
        jid = srv.queue.add({"name": "RArch", "title_id": "BGEN00070", "kind": "base",
                             "lane": "install", "console": "ps4"})
        return {"ok": True, "ids": [jid]}, 200

    def press():
        h = S._DetachedHandler(srv)
        h._payloads_act = slow_act
        outs.append(_doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4",
                                               "console": "ps4", "tag": "rarch-v1.22.2-15",
                                               "sha": _PKG_SHA})))
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([RARCH]))
    stub(P, "local_path", lambda cfg, x: _PKG)
    stub(P, "known_versions", lambda root=None: {})
    try:
        ths = [threading.Thread(target=press) for _ in range(2)]
        for th in ths:
            th.start()
        for th in ths:
            th.join(20)
    finally:
        unstub()
    whys = sorted(str(s.get("why") or "") for d in outs for s in d.get("steps") or []
                  if s.get("k") == "install")
    ok(len(acts) == 1 and len(outs) == 2 and whys == ["", "joined"],
       "C2: two deliveries of one title to one console at once make one install; the other joins",
       repr((len(acts), whys)))


def t_folder_space_real():
    """C2 folder row through the REAL _payloads_act, _install and _space_refusal: an app folder's
    copy is charged its whole size - a first copy and a copy over the folder the console already
    has alike (C2: a copy that stops half way leaves a folder that is neither build); the copy goes
    into the root the console's copy is in, whatever this PC's drive settings send there."""
    app = _ra_folder()
    key = P.serve_key(RA)
    for label, root, free, cfg, want in (
            ("a copy over the console's own in ext1", "/mnt/ext1/homebrew", 8 << 30, None,
             ("queued", "ext1", "/mnt/ext1/homebrew")),
            ("a copy over the console's own in /data/homebrew", "/data/homebrew", 8 << 30, None,
             ("queued", "internal", "/data/homebrew")),
            ("a copy over the console's own that does not fit", "/mnt/ext1/homebrew", 1 << 30,
             None, ("space",)),
            ("a first copy that does not fit", "", 1 << 30, None, ("space",)),
            ("a first copy that fits", "", 8 << 30, None, ("queued", "ext1", "/mnt/ext1/homebrew")),
            # REWRITTEN 4.0.0: it was refused ("a copy in a root this PC sends nothing to is refused, never made
            # twice"), so the app stayed on the PC. The folder the copy is in is the place, whatever this
            # PC's drive settings say - one copy either way.
            ("a copy in a root no drive of this PC's settings leads to", "/data/homebrew", 8 << 30,
             {"shadowmount": {"scan_path": "/data/elsewhere"}}, ("queued", "internal", "/data/homebrew"))):
        srv = make_server()
        if cfg:
            srv.cfg = dict(CFG, **cfg)
        srv.fleet.bridges["ps5"] = FakeBridgeDev(srv.fleet.consoles[0], "PS5", free=free)
        srv.library.file_registry[key] = app
        srv.library.file_sizes[key] = RA["size"]
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = _ra_answer(root)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([RA]))
        stub(P, "local_path", lambda cfg_, x: app)
        stub(P, "register_local", lambda reg, sizes, cfg_, it: True)
        stub(P, "send_extras", lambda *a, **k: (True, "", 0))
        stub(P, "known_versions", lambda root_=None: {})
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_deliver(
                {"id": "PPSA99169", "platform": "PS5", "console": "ps5", "tag": "v4.0.0-beta-4"}))
        finally:
            unstub()
        mounts = [t for t in srv.queue.snapshot() if t.get("lane") == "mount"]
        st = [s for s in d.get("steps") or [] if s.get("k") == "deliver"]
        if want[0] == "queued":
            ok(len(mounts) == 1 and mounts[0].get("drive") == want[1]
               and mounts[0].get("dest") == want[2] and st and st[0].get("state") == "queued",
               "C2: %s is queued, into %s" % (label, want[2]),
               repr((mounts, d.get("steps"), d.get("message")))[:500])
        else:
            ok(not mounts and st and st[0].get("state") == "error" and d.get("outcome") == "failed"
               and st[0].get("why") == "no-room" and "free some space there" in str(st[0].get("msg")),
               "C2: %s is refused by the space check, saying so" % label, repr(d)[:400])


def t_data_files_step():
    """D1 / G4 T-C3: the data tree a folder app takes along is one "Data files" step that reads
    done only when it wrote something - never a second "Extra files" step that always read done."""
    app = _ra_folder()
    for n_written, want in ((0, "skipped"), (5, "done")):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = _ra_answer("")
        h = S._DetachedHandler(srv)
        h._payloads_act = lambda what, body, _n=n_written: ({
            "ok": True, "ids": ["job-3"],
            "extras": ("Put 5 PCSX2 file(s) in /data/PCSX2." if _n
                       else "Its PCSX2 files were already on the console."),
            "extras_n": _n}, 200)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([RA]))
        stub(P, "local_path", lambda cfg, x: app)
        try:
            d = _doc(h._payloads_deliver({"id": "PPSA99169", "platform": "PS5", "console": "ps5",
                                          "tag": "v4.0.0-beta-4"}))
        finally:
            unstub()
        ks = [s.get("k") for s in d.get("steps") or []]
        ok([s.get("state") for s in d.get("steps") or [] if s.get("k") == "data"] == [want]
           and "extras" not in ks,
           "D1: the data tree is one Data files step, %s when %d file(s) went" % (want, n_written),
           repr(d.get("steps")))
    # ...AND THE INSTALL BRANCH SAYS HOW MANY WENT.
    srv = make_server()
    key = P.serve_key(RA)
    srv.library.file_registry[key] = app
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = _ra_answer("")
    h = S._DetachedHandler(srv)
    h._install = lambda a: ({"ok": True, "ids": ["job-4"]}, 200)
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([RA]))
    stub(P, "local_path", lambda cfg, x: app)
    stub(P, "register_local", lambda reg, sizes, cfg, it: True)
    stub(P, "send_extras", lambda *a, **k: (True, "Put 5 PCSX2 file(s) in /data/PCSX2.", 5))
    try:
        o = _doc(h._payloads_act("install", {"id": "PPSA99169", "platform": "PS5",
                                             "console": "ps5", "_deliver": 1}))
    finally:
        unstub()
    ok(o.get("extras_n") == 5, "...and the install branch says how many files went", repr(o))


def t_copy_answer_rename():
    """C2 step 2: a download's answer names this PC's copy even when the offer that was pressed
    lands under another id (psflycast opens as PPSA99247)."""
    srv = make_server()
    root = tempfile.mkdtemp(prefix="pms-fly-")
    app = os.path.join(root, "PPSA99247")
    os.makedirs(app)
    row = {"id": "PPSA99247", "curated_key": "psflycast", "platform": "PS5", "kind": "homebrew",
           "shape": "folder", "title": "PSFlyCast", "have": True}
    stub(P, "live_catalog", catalogue([row]))
    stub(P, "local_path", lambda cfg, x: app if x.get("id") == "PPSA99247" else None)
    stub(P, "read_release_doc", lambda path: {"sha256": "ab" * 32} if path == app else {})
    stub(P, "source_root", lambda cfg: root)
    try:
        a = S._DetachedHandler(srv)._pl_copy_answer(
            {"id": "psflycast", "platform": "PS5"}, {"tag": "v1.3.2"},
            {"name": "PSFlyCast-v1.3.2.zip", "digest": "sha256:" + "ab" * 32})
    finally:
        unstub()
    ok(a.get("sha256") == "ab" * 32 and a.get("path") == "PPSA99247",
       "C2: the answer names the row the offer turned into - its sha and its path", repr(a))


CORES = {"id": "rarch-cores", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00071",
         "asset": "BGEN00071", "ext": ".pkg", "shape": "pkg", "title": "RArch cores",
         "repo": "gen04177/rarch-ps4", "own_numbers": True, "app_version": "2.22",
         "needs": "needs opening once from the home screen after it installs"}


def t_partners_on_deliver():
    """C2 partners row / 0.6: an RArch delivery judges its cores against THAT release - left when
    already the newest there; installed from this PC's copy only when it is the release's file;
    otherwise downloaded first by a row of its own that installs it next - never the older copy
    this PC holds, and never by a length. The install branch leaves partners to the delivery."""
    cores_pkg = os.path.join(_TMP, "IV0000-BGEN00071_00-RARCHCOREINST000.pkg")
    with io.open(cores_pkg, "wb") as f:
        f.write(b"\x7fCNT" + b"\x02" * 4092)
    csha = P.sha256(cores_pkg)
    rel = {"tag": "rarch-v1.22.2-16", "lane": "api", "assets": [
        {"name": "IV0000-BGEN00070_00-RARCH00000000000.pkg", "size": 4096,
         "digest": "sha256:" + _PKG_SHA},
        {"name": "IV0000-BGEN00071_00-RARCHCOREINST000.pkg", "size": 4096,
         "digest": "sha256:" + csha}]}
    rarch = dict(RARCH, **{"with": ["BGEN00071"]})
    held = dict(CORES, have=True, file=os.path.basename(cores_pkg), size=4096)
    for label, row, note, want in (
            ("no copy on this PC", dict(CORES, have=False, offer=True), None, "fetch-get"),
            ("an older copy on this PC", dict(held, sha256="0d" * 32), None, "fetch-update"),
            ("this release's copy on this PC", dict(held, sha256=csha), None, "install"),
            ("already the newest on the console", dict(CORES, have=False, offer=True),
             {"t": "bgen00071", "v": "rarch-v1.22.2-16", "ns": csha, "by": "pc", "eboot": "",
              "m": 1}, "skipped")):
        srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0},
                                 {"title_id": "BGEN00071", "app_ver": "2.22", "install_status": 0}])
        ANSWERS.clear()
        taken = [{"t": "bgen00070", "v": "rarch-v1.22.2-15", "ns": "4c" * 32, "by": "pc",
                  "eboot": "", "m": 1}] + ([note] if note else [])
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070", "BGEN00071"],
                                                            "taken": taken,
                                                            "live_asked": ["ftpsrv"]})
        acts = []
        h = S._DetachedHandler(srv)
        h._payloads_act = lambda what, body: (acts.append(dict(body)) or (
            {"ok": True, "ids": ["job-%d" % (40 + len(acts))]}, 200))
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([rarch, row]))
        stub(P, "local_path", lambda cfg, x: _PKG if x.get("id") == "BGEN00070"
             else (cores_pkg if x.get("have") else None))
        stub(P, "upstream_lanes", lambda it, **kw: (json.loads(json.dumps(rel)), []))
        stub(P, "known_versions", lambda root=None: {})
        try:
            d = _doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4",
                                          "tag": "rarch-v1.22.2-16", "sha": _PKG_SHA}))
        finally:
            unstub()
        ps = [s for s in d.get("steps") or [] if s.get("k") == "partners"]
        fetch = [t for t in srv.queue.snapshot() if t.get("lane") == "fetch"
                 and (t.get("fetch") or {}).get("id") == "rarch-cores"]
        part = [a for a in acts if a.get("id") == "rarch-cores"]
        main = [a for a in acts if a.get("id") == "BGEN00070"]
        good = bool(main) and main[0].get("_deliver") == 1 and not main[0].get("force")
        if want.startswith("fetch"):
            f = (fetch[0].get("fetch") or {}) if fetch else {}
            thn = f.get("then") or [{}]
            good = good and (len(ps) == 1 and ps[0].get("state") == "queued" and not part
                             and ps[0].get("child") == fetch[0]["id"]
                             and f.get("mode") == want.split("-")[1]
                             and [e.get("body", {}).get("console") for e in thn] == ["ps4"]
                             and thn[0].get("body", {}).get("partner_of") == "BGEN00070")
        elif want == "install":
            good = good and (len(ps) == 1 and ps[0].get("state") == "queued" and part
                             and part[0].get("taken_tag") == "rarch-v1.22.2-16"
                             and part[0].get("_partner") and not part[0].get("force")
                             and ps[0].get("child") and not fetch)
        else:
            good = good and (len(ps) == 1 and ps[0].get("state") == "skipped" and not part
                             and not fetch)
        ok(good, "C2: RArch's cores with %s - %s" % (label, {
            "fetch-get": "downloaded first, by a row of its own that installs them next",
            "fetch-update": "this release's file fetched; the older copy never installed",
            "install": "installed from this PC's copy, recording the release",
            "skipped": "left as they are, saying so"}[want]),
           repr((ps, [(t.get("fetch") or {}).get("mode") for t in fetch], acts))[:600])
    # THE FRONT END NOT INSTALLED (G4 T-C11 as measured: no note for either package, so the
    # installer refuses RArch as the same APP_VER; or a refusal for space): the cores still get
    # their own step - judged against the release when the front end is merely the same version,
    # left as they are, saying why, when it was not taken at all.
    same = ({"ok": True, "skipped": True, "ids": [], "reason": "already_installed",
             "message": "RArch is already installed on PS4"}, 200)
    nospace = ({"ok": False, "error": "no_space",
                "message": "RArch needs 4 KB and no drive on the PS4 has that much free."}, 409)
    for label, main_says, row, cores_say, want in (
            ("refused as the same version, this release's cores here", same,
             dict(held, sha256=csha), ({"ok": True, "ids": ["job-c"]}, 200), "install"),
            ("refused as the same version, no cores here", same,
             dict(CORES, have=False, offer=True), None, "fetch"),
            ("refused as the same version, the cores refused too", same,
             dict(held, sha256=csha),
             ({"ok": True, "skipped": True, "ids": [], "reason": "already_installed",
               "message": "RArch cores is already installed on PS4"}, 200), "refused"),
            ("refused for space", nospace, dict(held, sha256=csha), None, "left"),
            ("refused as the same version, the cores refused with only a code", same,
             dict(held, sha256=csha), ({"ok": False, "error": "busy"}, 409), "code")):
        srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0},
                                 {"title_id": "BGEN00071", "app_ver": "2.22", "install_status": 0}])
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070", "BGEN00071"],
                                                            "live_asked": ["ftpsrv"]})
        acts = []
        h = S._DetachedHandler(srv)

        def act(what, body, _m=main_says, _c=cores_say):
            acts.append(dict(body))
            return _m if body.get("id") == "BGEN00070" else (_c or ({"ok": True, "ids": ["x"]}, 200))
        h._payloads_act = act
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([rarch, row]))
        stub(P, "local_path", lambda cfg, x: _PKG if x.get("id") == "BGEN00070"
             else (cores_pkg if x.get("have") else None))
        stub(P, "upstream_lanes", lambda it, **kw: (json.loads(json.dumps(rel)), []))
        stub(P, "known_versions", lambda root=None: {})
        try:
            d = _doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4",
                                          "tag": "rarch-v1.22.2-16", "sha": _PKG_SHA}))
        finally:
            unstub()
        ps = [s for s in d.get("steps") or [] if s.get("k") == "partners"]
        part = [a for a in acts if a.get("id") == "rarch-cores"]
        fetch = [t for t in srv.queue.snapshot() if t.get("lane") == "fetch"
                 and (t.get("fetch") or {}).get("id") == "rarch-cores"]
        main = [s for s in d.get("steps") or [] if s.get("k") == "install"]
        good = len(ps) == 1 and bool(main) and main[0].get("state") == "error"
        if want == "install":
            good = good and ps[0].get("state") == "queued" and len(part) == 1 and not fetch \
                and d.get("next") == "send-again"
        elif want == "fetch":
            good = good and ps[0].get("state") == "queued" and not part and len(fetch) == 1
        elif want == "refused":
            good = good and ps[0].get("state") == "error" and ps[0].get("why") == "same-app-version" \
                and ps[0].get("msg") == "RArch cores is already installed on PS4." \
                and d.get("next") == "send-again"
        elif want == "code":
            good = good and ps[0].get("state") == "error" and ps[0].get("msg") == (
                "RArch cores could not be installed with it: the console did not take it.")
        else:
            good = good and ps[0].get("state") == "skipped" and not part and not fetch \
                and ps[0].get("why") == "not-installed" \
                and ps[0].get("msg") == ("RArch cores was left as it is, because RArch was not "
                                         "installed.")
        ok(good, "C2: RArch %s - the cores still have their own step (%s)" % (label, want),
           repr((ps, main, d.get("next"), [a.get("id") for a in acts], len(fetch)))[:600])
    # THE INSTALL BRANCH LEAVES THE PARTNERS TO THE DELIVERY; the tile's own press keeps its rule.
    srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0}])
    srv.library.file_registry[P.serve_key(rarch)] = _PKG
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"]})
    calls = []
    h = S._DetachedHandler(srv)
    h._pl_partners = lambda b, it, body: calls.append(body.get("_deliver")) or []
    h._pl_after_install = lambda *a, **k: []
    h._install = lambda a: ({"ok": True, "ids": ["job-1"]}, 200)
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([rarch]))
    stub(P, "local_path", lambda cfg, x: _PKG)
    stub(P, "register_local", lambda reg, sizes, cfg, it: True)
    stub(P, "known_versions", lambda root=None: {})
    try:
        h._payloads_act("install", {"id": "BGEN00070", "platform": "PS4", "console": "ps4",
                                    "_deliver": 1, "taken_tag": "rarch-v1.22.2-16"})
        h._payloads_act("install", {"id": "BGEN00070", "platform": "PS4", "console": "ps4"})
    finally:
        unstub()
    ok(calls == [None], "...and the install branch installs partners only for the tile's own "
                        "press, never inside a delivery", repr(calls))


def t_needs_in_row():
    """D1 / G4 T-C13: what has to be in place for an item to work reaches the download row's own
    words - HENkaku needs the Vita's system files put in by hand."""
    srv = make_server()
    q = srv.queue
    it = {"id": "VITA00003", "platform": "PS4", "title": "HENkaku"}
    S.queue_fetch(srv, it, "get", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "VITA00003", "console": "ps4"}}],
                  targets=["ps4"])
    t = q.tasks[q.order[-1]]
    stub(S._DetachedHandler, "_payloads_get", lambda self, body: {
        "ok": True, "tag": "v1.12", "sha256": "ab" * 32, "proven": True,
        "download_msg": "Downloaded HENkaku-v01.12.pkg (35.00 MB)"})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: {
        "ok": True, "outcome": "delivered", "ids": ["job-5"],
        "needs": "It needs the PS Vita system files.",
        "steps": [{"k": "install", "state": "queued", "child": "job-5"},
                  {"k": "note", "state": "todo"}]})
    try:
        q._run_fetch(t)
    finally:
        unstub()
    ok(t.get("msg") == "Downloaded and delivered. It needs the PS Vita system files."
       and t["phb"]["steps"][0].get("msg") == "Downloaded HENkaku-v01.12.pkg (35.00 MB)",
       "D1: the row says what the item needs, and its download step what came down",
       repr((t.get("msg"), t["phb"]["steps"][:1])))


def t_verdict_refreshes():
    """C2 / owner point 6: an install's verdict drops that console's cached answers and moves every
    window's signal at once; on a 3.99.5 console the TAKEN note goes through its own route (which
    moves the console's own signal too) - over the file API only when that route is not there."""
    for route_ok in (True, False):
        srv = make_server()
        cst = P.parse_console_doc(api2_answer("PS4", "cid4", {}))
        srv._pl_state_cache = {"PS4|10.250.0.4": (time.time(), None, None, None, cst, False)}
        srv._pl_probe_cache = {"PS4|10.250.0.4": (time.time(), set(), None, [], False)}
        srv._pl_child_facts["job-8"] = {"tid": "BGEN00070", "plat": "PS4", "console": "ps4",
                                        "tag": "rarch-v1.22.2-16", "sha": "ab" * 32, "eboot": "",
                                        "by": "pc", "title": "RArch"}
        g0 = srv.pl_gen
        posts, files = [], []

        def slow_route(ip, path, post=False, timeout=8, _ok=route_ok):
            time.sleep(0.3)                       # the note is written AFTER the verdict's refresh
            posts.append((path, post))
            return 200, ({"ok": True} if _ok else {})
        stub(P, "console_json", slow_route)
        stub(P, "note_taken_on_console", lambda b, it, tag, **kw: files.append(tag) or True)
        stub(P, "live_catalog", catalogue([RARCH]))
        try:
            srv.queue._finished_installing({"id": "job-8", "console": "ps4",
                                            "title_id": "BGEN00070"})
            gone = ("PS4|10.250.0.4" not in srv._pl_state_cache
                    and "PS4|10.250.0.4" not in srv._pl_probe_cache and srv.pl_gen == g0 + 1)
            end = time.time() + 4
            while time.time() < end and srv.pl_gen < g0 + 2:
                time.sleep(0.02)
            time.sleep(0.05)
        finally:
            unstub()
        twice = srv.pl_gen == g0 + 2
        if route_ok:
            ok(gone and twice and posts and posts[0][1] is True
               and posts[0][0].startswith("/api/payloads/taken?") and "tid=BGEN00070" in posts[0][0]
               and "tag=rarch-v1.22.2-16" in posts[0][0] and ("sha=" + "ab" * 32) in posts[0][0]
               and "by=pc" in posts[0][0] and not files,
               "C2: the verdict refreshes every window at once and again once the note is in, and "
               "a 3.99.5 console records the release through its own route",
               repr((gone, srv.pl_gen - g0, posts, files))[:400])
        else:
            ok(gone and twice and files == ["rarch-v1.22.2-16"],
               "...and a console whose route does not answer gets the note over the file API",
               repr((gone, srv.pl_gen - g0, posts, files))[:300])


def t_two_roots_parse():
    """A7.4 / A9: one title in two roots - the copy in the console's homebrew root is the one the
    parse names, whatever the order; every copy is kept, and every unnamed one taught."""
    for order in (("real", "stray"), ("stray", "real")):
        e = {"real": {"t": "PPSA99203", "root": "/mnt/ext1/homebrew", "s": 5, "m": 2,
                      "sha": "77" * 32, "rv": ""},
             "stray": {"t": "PPSA99203", "root": "/data/homebrew", "s": 4, "m": 1,
                       "sha": "39" * 32, "rv": ""}}
        cst = P.parse_console_doc(api2_answer("PS5", "cid5", {
            "apps": ["PPSA99203"], "apps_fp": [e[k] for k in order]},
            hb_root="/mnt/ext1/homebrew"))
        ok(cst["apps_fp"]["PPSA99203"]["root"] == "/mnt/ext1/homebrew"
           and len(cst["apps_fp_all"]["PPSA99203"]) == 2,
           "A7.4: listed %s first, the copy in the homebrew root is the one named" % order[0],
           repr(cst.get("apps_fp")))
    stub(P, "known_versions", lambda root=None: {"77" * 32: {"version": "vk-285-177"},
                                                 "39" * 32: {"version": "vk-285-139"}})
    try:
        pairs = sorted(P.teach_pairs(cst, {"items": []}))
    finally:
        unstub()
    ok(("39" * 32, "vk-285-139", "PPSA99203/eboot.bin") in pairs
       and ("77" * 32, "vk-285-177", "PPSA99203/eboot.bin") in pairs,
       "A9: both copies' bytes are taught, so the tile can name the other one", repr(pairs))


def t_record_steps_per_item():
    """D1: the "Record the version" step belongs to the item's own copy or install - a partner's
    install finishing first, or failing, never marks it - and every row that joined one install
    reads that install's verdict."""
    def row(child_main, child_partner):
        return {"steps": [{"k": "install", "console": "ps4", "state": "queued",
                           "child": child_main},
                          {"k": "partners", "console": "ps4", "state": "queued",
                           "child": child_partner},
                          {"k": "note", "console": "ps4", "state": "todo"}]}
    phb = row("job-A", "job-B")
    S._phb_set_note(phb, "job-B", "done")
    first = [s["state"] for s in phb["steps"] if s["k"] == "note"]
    S._phb_set_note(phb, "job-A", "done")
    ok(first == ["todo"] and [s["state"] for s in phb["steps"] if s["k"] == "note"] == ["done"],
       "D1: a partner's verdict leaves the item's record step alone; the item's own sets it",
       repr((first, phb["steps"])))
    rows = [dict(id="f1", lane="fetch", phb=row("job-A", "job-B")),
            {"id": "job-A", "lane": "install", "state": "queued"},
            {"id": "job-B", "lane": "install", "state": "error"}]
    out = S._phb_settle_notes(rows)
    ok([s["state"] for s in out[0]["phb"]["steps"] if s["k"] == "note"] == ["todo"],
       "...a partner's install that failed does not settle it either", repr(out[0]["phb"]))
    srv = make_server()
    q = srv.queue
    for _ in range(2):
        q.add({"name": "RArch", "kind": "fetch", "lane": "fetch", "console": "",
               "phb": row("job-J", "job-K")})
    q._phb_note_step("job-J", "done")
    ok(all([s["state"] for s in t["phb"]["steps"] if s["k"] == "note"] == ["done"]
           for t in q.tasks.values() if t.get("lane") == "fetch"),
       "...and both rows that joined one install read its verdict",
       repr([t.get("phb") for t in q.tasks.values()])[:300])
    # A JOINED INSTALL THE GAMES GRID STARTED has no facts recorded; its verdict still reaches the
    # row that joined it.
    srv = make_server()
    q = srv.queue
    q.add({"name": "RArch", "kind": "fetch", "lane": "fetch", "console": "",
           "phb": row("job-G", "job-H")})
    stub(P, "live_catalog", catalogue([RARCH]))
    stub(P, "local_path", lambda cfg, x: _PKG)
    stub(P, "known_versions", lambda root=None: {_PKG_SHA: {"version": "rarch-v1.22.2-15"}})
    stub(P, "note_taken_on_console", lambda b, it, tag, **kw: True)
    stub(P, "console_json", lambda *a, **k: (0, None))
    try:
        q._finished_installing({"id": "job-G", "console": "ps4", "title_id": "BGEN00070"})
        t = next(x for x in q.tasks.values() if x.get("lane") == "fetch")
        end = time.time() + 3
        while time.time() < end and [s["state"] for s in t["phb"]["steps"]
                                     if s["k"] == "note"] != ["done"]:
            time.sleep(0.02)
    finally:
        unstub()
    ok([s["state"] for s in t["phb"]["steps"] if s["k"] == "note"] == ["done"],
       "...including one that joined an install nobody recorded facts for", repr(t["phb"]))


def t_download_counts_bytes():
    """D1: a download says how many bytes came down and under which name, for its step's own
    sentence - the size a release read off GitHub's own page cannot state."""
    wd = tempfile.mkdtemp(prefix="pms-count-")
    cfg = {"payloads": {"source": wd}}
    item = {"id": "omnipad-ps5", "title": "OmniPad PS5", "kind": "payload", "platform": "PS5",
            "dest_dir": "Payloads/PS5/OmniPad"}

    def fake_fetch(url, part, **kw):
        with io.open(part, "wb") as f:
            f.write(b"\x7fELF" + b"\x00" * 1996)
        return True, 2000, {"lane": "py"}
    stub(P, "fetch_file", fake_fetch)
    stub(P, "source_root", lambda c: wd)
    try:
        info = {}
        okd, msg, _v = P.download_asset(cfg, item, {"name": "OmniPad-PS5-1.0.4.elf", "url": "u"},
                                        log=lambda m: None, info=info)
    finally:
        unstub()
    ok(okd and info.get("bytes") == 2000 and info.get("name") == "OmniPad-PS5-1.0.4.elf",
       "D1: a download records its byte count and its name for the step's sentence", repr(info))


def t_mirror_refresh_and_outcome():
    """D1.1 (amended by 0.6) and D2: while a console's own job runs, this PC reads that console
    again at most every 3 s, in the background, so the dock moves with no panel open; the mirror
    carries the job's tag, outcome, staged_how and next as the console's own row does; a stale ✕
    is answered in words; a job dismissed on the console is gone here too."""
    srv = make_server()
    job = {"id": 7, "state": "downloading", "item": "ps4mount", "platform": "PS5", "pct": 42,
           "done": 10, "total": 20, "ended": 0, "steps": [{"k": "download", "state": "doing"}]}
    cst = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=job))
    cst["answered"] = True
    srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 5, None, None, None, cst, False)}
    asked = []
    after = dict(job, pct=60, done=12)
    stub(P, "console_state", lambda ip, timeout=6.0, **kw: (
        asked.append(ip) or P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=after))))
    stub(P, "live_catalog", catalogue([{"id": "ps4mount", "platform": "PS5", "title": "PS4Mount",
                                        "kind": "payload"}]))
    stub(P, "console_record", lambda *a, **k: True)
    h = S._DetachedHandler(srv)
    try:
        rows = h._pl_console_rows()
        end = time.time() + 3
        while time.time() < end and not asked:
            time.sleep(0.02)
        time.sleep(0.2)
        n1 = len(asked)
        rows2 = h._pl_console_rows()
        time.sleep(0.2)
        n2 = len(asked)
        ok(rows and n1 == 1 and n2 == 1 and rows2 and rows2[0].get("pct") == 60,
           "D1.1: a running console job is read again in the background, at most every 3 s",
           repr((n1, n2, [r.get("pct") for r in rows2])))
        done = dict(job, state="done", pct=100, ended=int(time.time()), tag="v0.7.0",
                    outcome="staged", staged_how="idle", next="restart")
        c2 = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=done))
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 5, None, None, None, c2, False)}
        del asked[:]
        rows = h._pl_console_rows()
        time.sleep(0.2)
        phb = (rows[0] if rows else {}).get("phb") or {}
        ok((phb.get("tag"), phb.get("outcome"), phb.get("staged_how"), phb.get("next")) ==
           ("v0.7.0", "staged", "idle", "restart") and not asked,
           "D2: the mirror says how the console's job ended, as the console's own row does, and "
           "an ended job is not read again", repr((phb, asked)))
        c3 = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=dict(job, outcome="staged")))
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, c3, False)}
        rows = h._pl_console_rows()
        ok(rows and rows[0]["phb"].get("outcome") == "",
           "...a job still running has no outcome yet", repr(rows[:1]))
        c4 = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=dict(done, dismissed=True)))
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, c4, False)}
        ok(not h._pl_console_rows(), "...and a job dismissed on the console is gone here too")
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
            409, {"ok": False, "error": "not_current_job"}))
        d = _doc(h._pl_console_row_verb("ps5", 7, "cancel"))
        ok(d.get("ok") is False and d.get("message") == ("That download had already finished on "
                                                         "the console, so nothing was stopped."),
           "D1.1: a cancel on a row the console has moved past is answered in words, not a code",
           repr(d))
    finally:
        unstub()


def t_mirror_miss_and_single_flight():
    """D1.1: one missed read keeps the running console job on the dock (it is still an answer at
    most 30 s old) - one older than that is gone - and a read still in flight is never doubled."""
    job = {"id": 9, "state": "downloading", "item": "ps4mount", "platform": "PS5", "pct": 30,
           "done": 3, "total": 10, "ended": 0, "steps": []}
    stub(P, "live_catalog", catalogue([{"id": "ps4mount", "platform": "PS5", "title": "PS4Mount",
                                        "kind": "payload"}]))
    try:
        for age, shown in ((5, True), (40, False)):
            srv = make_server()
            cst = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=job))
            cst.update(answered=False, age_s=age)
            srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 1, None, None, None, cst,
                                                      False)}
            srv._pl_job_refreshing = {"ps5": time.time()}     # no read from here
            rows = S._DetachedHandler(srv)._pl_console_rows()
            ok(bool(rows) == shown,
               "D1.1: a missed read %d s after the last good one %s the job's row" % (
                   age, "keeps" if shown else "drops"), repr(rows)[:200])
        # TWO ANSWERS HELD FOR ONE ADDRESS (one read before the platform was known): the newer one
        # is the row's, whichever was stored first.
        srv = make_server()
        new = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=dict(job, pct=70)))
        old = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=dict(job, pct=20)))
        new["answered"] = old["answered"] = True
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 1, None, None, None, new, False),
                               "|10.250.0.5": (time.time() - 20, None, None, None, old, False)}
        srv._pl_job_refreshing = {"ps5": time.time()}
        rows = S._DetachedHandler(srv)._pl_console_rows()
        ok(rows and rows[0].get("pct") == 70,
           "D1.1: of two answers held for one console the newer is the row's", repr(rows)[:200])
        srv = make_server()
        cst = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=job))
        cst["answered"] = True
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time() - 5, None, None, None, cst, False)}
        asked = []

        def slow(ip, timeout=6.0, **kw):
            asked.append(ip)
            time.sleep(0.6)
            return None
        stub(P, "console_state", slow)
        h = S._DetachedHandler(srv)
        h._pl_console_rows()
        time.sleep(0.15)
        h._pl_console_rows()
        h._pl_console_rows()
        time.sleep(0.15)
        n_during = len(asked)
        end = time.time() + 3
        while time.time() < end and (getattr(srv, "_pl_job_refreshing", None) or {}).get("ps5"):
            time.sleep(0.02)
        ok(n_during == 1, "D1.1: while one read of a console is in flight no second one starts",
           repr(asked))
    finally:
        unstub()


def t_bundled_get_delivers():
    """C1/C2: a Get that delivers the one item this app carries (the Internet Browser) is one
    download row that copies it into the folder and then delivers it - and that row's step says
    what came in, never "send it from its tile"; a Get that only fetches answers as in 3.99.4."""
    br = {"id": "MOUU12023", "kind": "homebrew", "platform": "PS5", "title_id": "MOUU12023",
          "title": "Internet Browser", "shape": "pkg", "ext": ".pkg", "bundled": "seed/x.pkg",
          "repo": None, "have": False}
    srv = make_server()
    seeded = []
    stub(P, "live_catalog", catalogue([br]))
    stub(P, "seed_bundled", lambda cfg, it, log=None: (seeded.append(it.get("id"))
                                                       or (True, "Internet Browser is in your "
                                                                 "folder.")))
    stub(P, "console_state", fake_console_state)
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {})
    h = S._DetachedHandler(srv)
    h._pl_reregister = lambda: None
    try:
        q = _doc(h._payloads_get({"id": "MOUU12023", "platform": "PS5", "async": 1, "deliver": 1,
                                  "console": "ps5"}))
        rows = [t for t in srv.queue.snapshot() if t.get("lane") == "fetch"]
        seeded_at_press = list(seeded)
        j = _doc(h._payloads_get({"id": "MOUU12023", "platform": "PS5", "_job": 1, "deliver": 1}))
        plain = _doc(h._payloads_get({"id": "MOUU12023", "platform": "PS5"}))
    finally:
        unstub()
    thn = ((rows[0].get("fetch") or {}).get("then") or []) if rows else []
    ok(q.get("ok") and q.get("job_id") and len(rows) == 1 and not seeded_at_press
       and [e.get("what") for e in thn] == ["deliver"]
       and (thn[0].get("body") or {}).get("console") == "ps5",
       "C2: a delivering Get of the carried browser is one row that delivers it to the console",
       repr((q, thn, seeded_at_press))[:400])
    ok(j.get("ok") and j.get("download_msg") == "Internet Browser is in your folder."
       and "from its tile" not in str(j.get("message")),
       "...whose step says it is in the folder, never 'send it from its tile'", repr(j))
    ok(str(plain.get("message")).endswith("Send it to a console from its tile."),
       "...while a Get that only fetches keeps that sentence (3.99.4)", repr(plain))


def t_joined_row_reads_an_early_verdict():
    """D1: a second row that joined an install reads its verdict even when the verdict landed
    before that row's own steps were written (its delivery answered after the install ended)."""
    srv = make_server()
    q = srv.queue
    q.add({"name": "RArch", "kind": "fetch", "lane": "fetch", "console": "",
           "phb": {"steps": [{"k": "install", "console": "ps4", "state": "queued",
                              "child": "job-E"}, {"k": "note", "console": "ps4",
                                                  "state": "todo"}]}})
    q._phb_note_step("job-E", "done")
    late = []
    for ident in ("BGEN00070", "rarch-again"):
        # (two rows, so the verdict must be read by each, not taken by the first)
        S.queue_fetch(srv, {"id": ident, "platform": "PS4", "title": "RArch"}, "update",
                      {"deliver": 1}, then=[{"what": "deliver", "body": {"id": ident,
                                                                         "console": "ps4"}}],
                      targets=["ps4"])
        late.append(q.tasks[q.order[-1]])
    stub(S._DetachedHandler, "_payloads_update", lambda self, body: {
        "ok": True, "tag": "rarch-v1.22.2-16", "sha256": "ab" * 32, "proven": True,
        "skipped": True})
    stub(P, "ask_peer", lambda peer, action, body, timeout=900: {
        "ok": True, "outcome": "delivered",
        "steps": [{"k": "install", "state": "queued", "child": "job-E", "why": "joined"},
                  {"k": "note", "state": "todo"}]})
    try:
        for t in late:
            q._run_fetch(t)
    finally:
        unstub()
    ok(all([s.get("state") for s in t["phb"]["steps"] if s.get("k") == "note"] == ["done"]
           for t in late),
       "D1: rows that joined an install read its verdict even when it came first",
       repr([t["phb"]["steps"] for t in late])[:400])


def t_mirror_says_the_consoles_error():
    """CONTRACT 0.7.1: the A1 job carries `n` (the file it lands under) and `err` (a failed job's own
    sentence). A mirrored console row that failed says that sentence instead of the fixed "The
    console's download did not finish"; a console that sends none, or only a reason's code, keeps
    the fixed sentence; a job that has not failed says what it is doing whatever err holds."""
    srv = make_server()
    stub(P, "live_catalog", catalogue([{"id": "PPSA99810", "platform": "PS5", "title": "PSBox",
                                        "kind": "homebrew"}]))
    h = S._DetachedHandler(srv)
    said = "There is not enough free space on the console for it"
    base = {"id": 7, "state": "error", "item": "PPSA99810", "platform": "PS5", "pct": 30,
            "done": 3, "total": 9, "ended": int(time.time()) - 30,
            "steps": [{"k": "download", "state": "error"}], "outcome": "failed",
            "n": "PPSA99810.zip", "err": said}

    def row(job):
        cst = P.parse_console_doc(api2_answer("PS5", "cid5", {}, job=job))
        cst["answered"] = True
        srv._pl_state_cache = {"PS5|10.250.0.5": (time.time(), None, None, None, cst, False)}
        rows = h._pl_console_rows()
        return cst, (rows[0] if rows else {})

    try:
        cst, r = row(base)
        ok((cst.get("job") or {}).get("n") == "PPSA99810.zip"
           and (cst.get("job") or {}).get("err") == said,
           "console_state parses the A1 job's n and err (CONTRACT 0.7.1)", repr(cst.get("job")))
        ok(r.get("state") == "error" and r.get("msg") == said,
           "a mirrored console row that failed says the console's own sentence", repr(r)[:300])
        for label, err in (("no err", ""), ("only a reason's code", "no-space"),
                           ("only spaces", "   ")):
            _c, r = row(dict(base, err=err))
            ok(r.get("msg") == "The console's download did not finish",
               "...and with %s, the sentence it always had" % label, repr(r.get("msg")))
        _c, r = row(dict(base, err=None))
        ok(r.get("msg") == "The console's download did not finish",
           "...an older console that sends no err at all keeps it too", repr(r.get("msg")))
        _c, r = row(dict(base, state="downloading", ended=0, outcome=""))
        ok(r.get("msg") == "Downloading on the console",
           "...and a job that has not failed says what it is doing, whatever err holds",
           repr(r.get("msg")))
    finally:
        unstub()


def t_reason_code_is_never_a_sentence():
    """A console's reason code ("did-not-come-back") is never printed as words on the PC lane: the
    one test (payloads.is_reason_code) is the page's qStepsTip test, character for character, and
    every funnel a console's words reach a step or a toast through drops it for its own sentence."""
    html = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    at = html.find("function qStepsTip(")
    body = html[at:html.find("\n}\n", at)] if at >= 0 else ""
    import re as _re
    m = _re.search(r"!/(\^[^/]*\$)/\.test\(String\(s\.msg\)\)", body)
    ok(bool(m) and m.group(1) == P._REASON_CODE_RE.pattern,
       "payloads' reason-code test is the page's qStepsTip test, character for character",
       repr((m.group(1) if m else None, P._REASON_CODE_RE.pattern)))
    at = html.find("function phbSaid(")
    body = html[at:html.find("\n}\n", at)] if at >= 0 else ""
    m = _re.search(r"/(\^[^/]*\$)/\.test\(s\)", body)
    ok(bool(m) and m.group(1) == P._REASON_CODE_RE.pattern,
       "...and so is phbSaid's, the guard of every console-lane toast on the page",
       repr((m.group(1) if m else None, P._REASON_CODE_RE.pattern)))
    for text, code in (("game-running", True), ("did-not-come-back", True), ("busy", True),
                       ("not-installed", True), ("2121", True), ("A game is running", False),
                       ("Game-running", False), ("game running", False), ("game--running", False),
                       ("-x", False), ("", False), ("game-running.", False)):
        ok(P.is_reason_code(text) is code, "%r is %sa reason's code" % (text, "" if code else "not "))
    ok(P.console_sentence("did-not-come-back", "It was not restarted.") == "It was not restarted."
       and P.console_sentence("  It did not come back  ", "x") == "It did not come back"
       and P.console_sentence(None, "y") == "y" and P.console_sentence(" busy ") == "",
       "console_sentence keeps the console's words and drops a code or nothing for the fallback")
    ok(S._pl_sentence("did-not-come-back") == "" and
       S._pl_sentence("It did not come back") == "It did not come back.",
       "a step's console sentence is never a code with a full stop added",
       repr((S._pl_sentence("did-not-come-back"), S._pl_sentence("It did not come back"))))
    res = {"steps": [], "next": ""}
    S._DetachedHandler(make_server())._pl_restart_left(
        res, {"restart": "failed", "why": "did-not-come-back", "message": "did-not-come-back"}, False)
    st = (res["steps"] or [{}])[-1]
    ok(st.get("state") == "error" and st.get("msg") == "It was not restarted - start it from its tile.",
       "a failed restart whose console sent only a code says this PC's own sentence",
       repr(res["steps"]))


def t_send_restart_code_is_not_said():
    """A Send to a running payload whose restart did not come back says the console's own sentence,
    or - when the console answered with a bare code - this PC's ("It did not come back - start it
    from its tile"), on both paths: the 3.99.5 PS5's own worker and an older PS5 restarted from
    here. "Sent ftpsrv. did-not-come-back." is never the toast."""
    srv = make_server()
    it = {"id": "ftpsrv-ps5", "kind": "payload", "platform": "PS5", "file": "ftpsrv-ps5.elf",
          "title": "ftpsrv", "on_update": "restart", "port": 2121, "version": "1.16"}
    b = srv.fleet.bridge("ps5")
    h = S._DetachedHandler(srv)
    # (REWRITTEN 4.0.0: the copy is put there first and the restart is the console's answer to its own request.)
    stub(P, "deploy_payload", lambda *a, **k: {"ok": True, "bytes": 10, "staged": "/data/x/ftpsrv-ps5.elf"})
    stub(P, "console_apply", lambda ip, name, **k: (200, {"ok": True, "restart": "started", "rid": 3}))
    stub(P, "local_path", lambda cfg, x: _elf("ftpsrv-ps5.elf"))
    try:
        for api2, said in ((2, "did-not-come-back"), (0, "did-not-come-back"),
                           (2, "It is not in Payload Manager's list")):
            rr = {"state": "failed", "why": "did-not-come-back", "msg": said}
            stub(P, "poll_restarted", lambda ip, rid, **k: dict(rr))
            b.restart_payload = lambda stem, path: dict(rr)
            d = _doc(h._pl_send_deployed(b, it, {"api": api2, "game": "", "busy": 0},
                                         {"running": True, "autoload": False}, "send", {}))
            want = ("Sent ftpsrv. It did not come back - start it from its tile."
                    if said == "did-not-come-back" else "Sent ftpsrv. %s." % said)
            ok(d.get("message") == want,
               "a Send's failed restart says %s (%s console)" % (
                   "this PC's sentence for a bare code" if said == "did-not-come-back"
                   else "the console's own sentence", "3.99.5" if api2 else "older"),
               repr(d.get("message")))
    finally:
        try:
            del b.restart_payload
        except AttributeError:
            pass
        unstub()


def t_writers_name_an_unmarked_copy():
    """A7.1 for WRITERS: where the console marks no copy of a stem primary (a layout-1 slot Payload
    Manager's autoload does not name), the con block has none - but a writer still needs a file
    name. deploy_payload's pm=, gh_copy and ours' hand-over name the first copy the console listed
    (payloads._write_target): the console's own staging decides the slot. The helper writer is
    strict, as the page's phbConsoleHelpers is: the slot the console marks, else the helper's own
    name - never an old copy nobody starts."""
    # deploy_payload: pm= is the unmarked copy's own file name
    elf = _elf("ps4mount.elf", b"\x05" * 400)
    pm_rows = [{"n": "ps4mount", "slot": "ps4mount", "f": "ps4mount-old.elf", "layout": 1,
                "primary": False, "s": 9, "m": 1, "sha": "ab" * 32, "rv": "v0.4.0", "vf": "known"}]
    cst5 = P.parse_console_doc(api2_answer("PS5", "cid5", {"pm": pm_rows}))
    calls = []
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
        calls.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped", "steps": []})))
    try:
        it = {"id": "ps4mount", "kind": "payload", "platform": "PS5", "file": "ps4mount.elf",
              "title": "PS4Mount"}
        r = P.deploy_payload(FakeBridge(CFG["consoles"][0], "PS5"), CFG, it, cst5, src=elf)
    finally:
        unstub()
    ap = [c for c in calls if c.startswith("/api/payloads/apply")]
    ok(r.get("ok") and ap and "pm=ps4mount-old.elf" in ap[0],
       "A7.1 writers: deploy_payload names the copy the console listed when none is marked primary",
       repr((r.get("message"), ap))[:300])
    # gh_copy: the first GoldHEN copy listed, not the item's own file name
    gh_rows = [{"n": "ftpsrv", "f": "ftpsrv-old.elf", "primary": False, "s": 9, "m": 1,
                "sha": "cd" * 32, "rv": "", "vf": ""},
               {"n": "ftpsrv", "f": "ftpsrv.elf", "primary": False, "s": 9, "m": 2,
                "sha": "ce" * 32, "rv": "", "vf": ""}]
    cst4 = P.parse_console_doc(api2_answer("PS4", "cid4", {"gh": gh_rows}))
    got = P.gh_copy(None, cst4, {"id": "ftpsrv", "platform": "PS4", "file": "ftpsrv-ps4.elf"})
    ok(got == "ftpsrv-old.elf",
       "...gh_copy names the first GoldHEN copy listed when none is marked primary", repr(got))
    # ours' hand-over on a PS5: the unmarked copy's own path is loaded
    ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True,
            "file": "PKG-MUTANT-SHOP.elf", "title": "PKG MUTANT SHOP", "have": True}
    srv = make_server()
    b5 = FakeBridge2(srv.fleet.consoles[0], "PS5")
    srv.fleet.bridges["ps5"] = b5
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"pm": [
        {"n": "pkg-mutant-shop", "slot": "shop-old", "f": "PKG-MUTANT-SHOP.elf", "layout": 1,
         "primary": False, "s": 9, "m": 1, "sha": "ef" * 32, "rv": "3.99.6", "vf": "embedded"}]},
        shop_version="3.99.5")
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([ours]))
    stub(P, "ours_source", lambda cfg, it: (None, ""))
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_restart(
            {"id": "pkg-mutant-shop", "platform": "PS5", "console": "ps5", "confirm": 1}))
    finally:
        unstub()
    want = "%s/shop-old/PKG-MUTANT-SHOP.elf" % P.PLDMGR_DIR
    ok(d.get("ok") and b5.pm.loaded == [want],
       "...ours' hand-over loads the copy the console listed when none is marked primary",
       repr((d, b5.pm.loaded))[:300])
    # the helper writer: never under an old copy nobody starts
    gdir = tempfile.mkdtemp(prefix="pms-helper-strict-")
    app = os.path.join(gdir, "PPSA99203")
    os.makedirs(app)
    with io.open(os.path.join(app, "eboot.bin"), "wb") as f:
        f.write(b"EBOOT")
    with io.open(os.path.join(gdir, "PS5SXHelper.elf"), "wb") as f:
        f.write(ELF_HEAD + b"\x03" * 40)
    hit = {"id": "PPSA99203", "kind": "homebrew", "platform": "PS5", "title": "PS5SX2",
           "title_id": "PPSA99203", "shape": "folder", "extras": [{"asset": "PS5SXHelper",
                                                                   "ext": ".elf"}]}
    srv = make_server()
    applies = []
    cst = P.parse_console_doc(api2_answer("PS5", "cid5", {"live_asked": ["ps5sxhelper"], "pm": [
        {"n": "ps5sxhelper", "slot": "helper", "f": "helper.elf", "layout": 1, "primary": False,
         "s": 9, "m": 1, "sha": "77" * 32, "rv": "", "vf": ""}]}))
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
        applies.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped",
                                       "steps": []})))
    stub(P, "local_path", lambda cfg, x: app)
    stub(P, "known_versions", lambda root=None: {})
    try:
        res = {"steps": [], "outcome": "", "next": "", "staged_how": "", "helper": "",
               "ids": [], "bytes": 0, "message": ""}
        S._DetachedHandler(srv)._pl_deliver_extras(srv.fleet.bridges["ps5"], hit, cst, "ps5",
                                                   "vk-285-177", "PC", {}, res)
    finally:
        unstub()
    hs = [s for s in res["steps"] if s.get("k") == "helpers"]
    ap = [a for a in applies if a.startswith("/api/payloads/apply")]
    ok(hs and hs[0].get("msg") == "PS5SXHelper.elf" and res.get("helper") == "PS5SXHelper.elf"
       and ap and "pm=PS5SXHelper.elf" in ap[0],
       "...and a helper lands under its own name, never under an old copy nobody marked",
       repr((hs, res.get("helper"), ap))[:400])


# =================================================================================================
# 4.0.0 (CONTRACT D1, D2, C0.2): one press finishes an update; project identity on the PC
# lane; a test or a source run never changes the owner's folders or a real console.
# =================================================================================================
DOL = {"id": "DOLP00001", "kind": "homebrew", "platform": "PS4", "title_id": "DOLP00001",
       "asset": "DolphinPS4", "size": 4096, "version": "04.16", "version_from": "", "shape": "pkg",
       "ext": ".pkg", "port": 0, "app_version": "04.16", "have": True, "repo": "x/dolphin",
       "title": "DolphinPS4"}


def t_update_downgrade_row():
    """D1: an Update row whose console runs a newer build skips THAT console and delivers the next
    one - nothing asked, no `next: confirm` anywhere in the row; and a question a delivery of an
    Update row still sends is a refusal said as one, never an armed "press again"."""
    pkg = os.path.join(_TMP, "IV0000-DOLP00001_00-DOLPHINPS4000000.pkg")
    with io.open(pkg, "wb") as f:
        f.write(b"\x7fCNT" + b"\x01" * 4092)
    dol = dict(DOL, file=os.path.basename(pkg), sha256=P.sha256(pkg),
               path="Homebrews/PS4/DolphinPS4/" + os.path.basename(pkg))
    srv = make_server(apps4=[{"title_id": "DOLP00001", "app_ver": "04.17", "install_status": 0}])
    q = srv.queue
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {
        "apps": ["DOLP00001"], "taken": [{"t": "dolp00001", "v": "v04.17", "ns": "", "by": "pc",
                                          "eboot": "", "m": 1}]})
    S.queue_fetch(srv, dol, "update", {"deliver": 1},
                  then=[{"what": "deliver", "body": {"id": "DOLP00001", "platform": "PS4",
                                                     "console": "ps4", "mode": "update"}},
                        {"what": "deliver", "body": {"id": "DOLP00001", "platform": "PS4",
                                                     "console": "ps5", "mode": "update"}}],
                  targets=["ps4", "ps5"])
    t = q.tasks[q.order[-1]]
    h = S._DetachedHandler(srv)
    installs = []
    h._install = lambda body: installs.append(body) or {"ok": True, "ids": ["job-1"]}

    def peer(p, action, body, timeout=900):
        if body.get("console") == "ps4":
            return _doc(h._payloads_deliver(body))           # the real delivery, newer console
        return {"ok": True, "outcome": "staged", "staged_how": "idle",
                "steps": [{"k": "deliver", "state": "done"}, {"k": "note", "state": "done"}]}
    stub(S._DetachedHandler, "_payloads_update",
         lambda self, body: {"ok": True, "tag": "v04.16", "sha256": dol["sha256"], "proven": True})
    stub(P, "ask_peer", peer)
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([dol]))
    stub(P, "local_path", lambda cfg, it: pkg)
    stub(P, "known_versions", lambda root=None: {})
    try:
        q._run_fetch(t)
    finally:
        unstub()
    phb = t.get("phb") or {}
    st = phb.get("steps") or []
    ok(any(s.get("console") == "ps4" and s.get("state") == "skipped"
           and s.get("why") == "console-newer" for s in st)
       and any(s.get("console") == "ps5" and s.get("k") == "deliver" and s.get("state") == "done"
               for s in st)
       and not installs and phb.get("outcome") == "staged"
       and not any(s.get("next") == "confirm" for s in st) and phb.get("next") != "confirm"
       and not any(p.get("next") == "confirm" for p in (phb.get("per") or {}).values()),
       "D1: an Update row skips the console that is newer, saying so, and delivers the next one - "
       "nothing asked", repr(phb)[:500])
    # A QUESTION FROM A DELIVERY OF AN UPDATE ROW IS A REFUSAL, NEVER "press again" (D1); a Get's
    # row keeps the tile's confirm flow.
    for mode, want in (("update", ""), ("get", "confirm")):
        srv2 = make_server()
        S.queue_fetch(srv2, dol, mode, {"deliver": 1},
                      then=[{"what": "deliver", "body": {"id": "DOLP00001", "platform": "PS4",
                                                         "console": "ps4"}}], targets=["ps4"])
        t2 = srv2.queue.tasks[srv2.queue.order[-1]]
        stub(S._DetachedHandler, "_payloads_update",
             lambda self, body: {"ok": True, "tag": "v04.16", "proven": True})
        stub(S._DetachedHandler, "_payloads_get",
             lambda self, body: {"ok": True, "tag": "v04.16", "proven": True})
        modes = []
        stub(P, "ask_peer", lambda p, a, body, timeout=900: modes.append(body.get("mode")) or {
            "ok": False, "needs_confirm": True, "downgrade": True, "message": "Press again."})
        try:
            srv2.queue._run_fetch(t2)
        finally:
            unstub()
        p2 = t2.get("phb") or {}
        dst = [s for s in p2.get("steps") or [] if s.get("k") == "deliver"]
        ok(dst and dst[0].get("next") == want and (p2.get("per") or {}).get("ps4", {}).get("next")
           == want,
           "D1: a question from the delivery of a %s row %s" % (
               mode, "is a refusal with no 'press again'" if mode == "update"
               else "keeps the tile's confirm flow"), repr(p2)[:300])
        ok(modes == [mode],
           "D1: a delivery that names no mode of its own carries its row's (%s)" % mode, modes)


def t_same_appver_retry():
    """D1: a package an Update delivers that the installer skips as "already installed" while the
    console records no such release is installed ONCE more with the narrow reinstall (never force)
    - no "send it again"; only when that retry is skipped too is "send-again" left. A delivery that
    is not an Update's keeps 3.99.5's answer."""
    for extra, retry in (({"mode": "update"}, True), ({"from": "updates"}, True), ({}, False),
                         ({"mode": "get"}, False)):
        srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2",
                                  "install_status": 0}])
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"]})
        sent = []

        def fake_install(body):
            sent.append(dict(body))
            if not body.get("reinstall"):
                return {"ok": True, "skipped": True, "ids": [], "reason": "already_installed",
                        "message": "RArch is already installed on PS4"}
            return {"ok": True, "ids": ["job-51"], "consoles": [body.get("console")]}
        h = S._DetachedHandler(srv)
        h._install = fake_install
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([RARCH]))
        stub(P, "local_path", lambda cfg, x: _PKG)
        stub(P, "known_versions", lambda root=None: {})
        try:
            d = _doc(h._payloads_deliver(dict({"id": "BGEN00070", "platform": "PS4",
                                               "console": "ps4", "tag": "rarch-v1.22.2-16",
                                               "sha": _PKG_SHA}, **extra)))
        finally:
            unstub()
        inst = [s for s in d.get("steps") or [] if s.get("k") == "install"]
        if retry:
            ok(len(sent) == 2 and not sent[0].get("reinstall") and sent[1].get("reinstall") == 1
               and not any(s.get("force") for s in sent) and d.get("next") != "send-again"
               and d.get("outcome") == "delivered" and inst and inst[-1].get("state") == "queued"
               and inst[-1].get("child") == "job-51",
               "D1: an Update's package at the same APP_VER is installed once more with reinstall "
               "(%s), never force - no 'send it again'" % sorted(extra),
               repr((sent, d.get("next"), d.get("outcome"), inst))[:400])
        else:
            ok(len(sent) == 1 and d.get("next") == "send-again",
               "...while a delivery that is not an Update's (%s) keeps 'send it again'"
               % (sorted(extra) or "no mode"), repr((sent, d.get("next")))[:300])
    # THE RETRY IS SKIPPED TOO: one retry, then "send it again".
    srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0}])
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070"]})
    sent = []
    h = S._DetachedHandler(srv)
    h._install = lambda body: (sent.append(dict(body)) or {
        "ok": True, "skipped": True, "ids": [], "reason": "already_installed",
        "message": "RArch is already installed on PS4"})
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([RARCH]))
    stub(P, "local_path", lambda cfg, x: _PKG)
    stub(P, "known_versions", lambda root=None: {})
    try:
        d = _doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4",
                                      "tag": "rarch-v1.22.2-16", "sha": _PKG_SHA,
                                      "mode": "update"}))
    finally:
        unstub()
    ok(len(sent) == 2 and d.get("next") == "send-again" and d.get("outcome") == "failed",
       "...and when the retry is skipped as well, exactly one retry and then 'send it again'",
       repr((len(sent), d.get("next"), d.get("outcome"))))


# Two catalogue projects that share one stem and one slot (CONTRACT D2, E3): kstuff-lite and
# Kstuff-NG, as the curated entries spell them. The shas stand for builds of each.
KLITE = {"id": "kstuff", "kind": "payload", "platform": "PS5", "file": "kstuff.elf",
         "asset": "kstuff", "layer": "jailbreak", "title": "kstuff",
         "repo": "EchoStretch/kstuff-lite", "have": True, "shape": "elf", "version": "v1.11",
         "version_from": "known", "marker": "Kstuff Lite", "port": 0}
KNG = {"id": "kstuff-ng", "kind": "payload", "platform": "PS5", "file": "", "asset": "kstuff",
       "layer": "jailbreak", "title": "Kstuff-NG", "repo": "EchoStretch/kstuff-ng",
       "have": False, "offer": True, "shape": "elf", "version": "", "marker":
       "Welcome To Kstuff NG", "port": 0}
LITE_SHA, NG_SHA, ODD_SHA = "a1" * 32, "b2" * 32, "c3" * 32
KNOWN_K = {LITE_SHA: {"version": "v1.11", "from": "EchoStretch/kstuff-lite"},
           NG_SHA: {"version": "v1.00", "from": "EchoStretch/kstuff-ng"}}
# The curated table the live catalogue carries (payload_engine.family_for reads the family off it).
CURATED_K = {"payloads": {
    "kstuff": {"repo": "EchoStretch/kstuff-lite", "asset": "kstuff", "title": "kstuff",
               "marker": "Kstuff Lite", "platform": "PS5", "layer": "jailbreak"},
    "kstuff-ng": {"repo": "EchoStretch/kstuff-ng", "asset": "kstuff", "title": "Kstuff-NG",
                  "marker": "Welcome To Kstuff NG", "platform": "PS5", "layer": "jailbreak"},
    "ftpsrv": {"repo": "a/ftpsrv", "asset": "ftpsrv", "title": "ftpsrv"}}}


def catalogue_k(items):
    """A live catalogue with its curated table, as payload_engine.live_catalog returns one."""
    return lambda cfg, web: ({"items": [dict(i) for i in items],
                              "curated": json.loads(json.dumps(CURATED_K))}, "sig")


def _kslot(sha, frm=None):
    """A 3.99.5+ PS5 whose Payload Manager kstuff slot holds `sha` - and, from a 4.0.0 console,
    the project it names (`frm`: a repo, or "" for a copy it cannot name; None leaves `from` out,
    as a 3.99.5 console does); PB_DIR holds the embedded kstuff-lite."""
    row = {"n": "kstuff", "slot": "kstuff", "f": "kstuff.elf", "layout": 2, "primary": True,
           "s": 1, "m": 1, "sha": sha, "rv": "", "vf": ""}
    if frm is not None:
        row["from"] = frm
    return api2_answer("PS5", "cid5", {
        "autoload": ["kstuff"], "pm": [row],
        "have": [{"n": "kstuff.elf", "s": 9, "v": "v1.11", "m": 1, "sha": LITE_SHA,
                  "rv": "v1.11", "vf": "bundle", "ns": LITE_SHA, "by": "boot"}]})


def t_project_identity_press():
    """D2 on the PC lane, at the press: an Update of kstuff-lite to a PS5 whose kstuff slot holds
    Kstuff-NG (named by its sha, or by the console's own word with an unknown sha) or a copy nothing
    names is refused BEFORE anything is downloaded - no download row, nothing written - with the
    sentence; a Kstuff-NG Update over that NG slot (PB_DIR holding lite) goes ahead; a stem only one
    project uses is untouched."""
    cases = (("NG by its sha", NG_SHA, None, KLITE, "slot-other-project"),
             ("NG by the console's word, unknown sha", ODD_SHA, "EchoStretch/kstuff-ng", KLITE,
              "slot-other-project"),
             ("a 3.99.5 console's copy nothing names", ODD_SHA, None, KLITE, "slot-unproven"),
             ("a copy the console itself cannot name", ODD_SHA, "", KLITE, "slot-unproven"),
             ("Kstuff-NG over its own slot", NG_SHA, None, KNG, ""),
             ("Kstuff-NG over its own slot, named by the console", ODD_SHA,
              "EchoStretch/kstuff-ng", KNG, ""),
             ("kstuff-lite over its own slot", LITE_SHA, None, KLITE, ""))
    for label, sha, frm, it, want in cases:
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = _kslot(sha, frm)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue_k([KLITE, KNG]))
        stub(P, "known_versions", lambda root=None: dict(KNOWN_K))
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_update(
                {"id": it["id"], "platform": "PS5", "async": 1, "deliver": 1, "console": "ps5",
                 "confirm": 1, "from": "updates"}))
        finally:
            unstub()
        rows = [r for r in srv.queue.snapshot() if r.get("lane") == "fetch"]
        b5 = srv.fleet.bridges["ps5"]
        if want:
            wants = want if isinstance(want, tuple) else (want,)
            ok(d.get("ok") is False and d.get("error_code") in wants and not rows
               and not b5.writes and not d.get("needs_confirm"),
               "D2: an Update of %s with %s in the slot is refused before any download (%s)"
               % (it["title"], label, "/".join(wants)), repr(d)[:400])
            if wants == ("slot-other-project",):
                ok(d.get("message") == "Kstuff-NG is in Payload Manager's kstuff slot - kstuff "
                                       "was not put there." and d.get("other") ==
                   "EchoStretch/kstuff-ng",
                   "...with the sentence that names the project in the slot", repr(d)[:300])
            if wants == ("slot-unproven",):
                ok(d.get("message") == "This console's kstuff slot holds a copy this app cannot "
                                       "name - send the one you want from its tile.",
                   "...with the sentence for a copy nothing names", repr(d)[:300])
        else:
            ok(d.get("ok") and len(rows) == 1 and tids(d) == ["ps5"],
               "D2: %s goes ahead (PB_DIR follows the delivered project)" % label, repr(d)[:300])
    # A STEM ONE PROJECT USES IS NOT TOUCHED BY ANY OF THIS: an unknown slot copy of ftpsrv.
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"pm": [
        {"n": "ftpsrv", "slot": "ftpsrv", "f": "ftpsrv.elf", "layout": 2, "primary": True,
         "s": 1, "m": 1, "sha": ODD_SHA, "rv": "", "vf": "", "from": ""}]})
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue_k([FTP5, KLITE, KNG]))
    stub(P, "known_versions", lambda root=None: dict(KNOWN_K))
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_update(
            {"id": "ftpsrv", "platform": "PS5", "async": 1, "deliver": 1, "console": "ps5"}))
    finally:
        unstub()
    ok(d.get("ok") and tids(d) == ["ps5"],
       "D2: a stem only one project uses is delivered as before, whatever its slot holds",
       repr(d)[:300])


def t_project_identity_deliver():
    """D2 on the PC lane, at the delivery: the PC's own check refuses a kstuff-lite delivery into an
    NG slot (or one nothing names) with NOTHING written and NO apply - its step skipped, saying why;
    and the console's own refusal (its apply answers 409 slot-other-project) is the second side,
    read as the same skipped step. Each side is proven separately."""
    elf = _elf("kstuff.elf", b"\x01" * 100 + b"Kstuff Lite" + b"\x00" * 40)
    esha = P.sha256(elf)
    for label, sha, why in (("an NG slot", NG_SHA, "slot-other-project"),
                            ("a slot nothing names", ODD_SHA, "slot-unproven")):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = _kslot(sha)
        calls = []
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
            calls.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped",
                                         "steps": []})))
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue_k([KLITE, KNG]))
        stub(P, "local_path", lambda cfg, it: elf)
        stub(P, "known_versions", lambda root=None: dict(KNOWN_K))
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_deliver(
                {"id": "kstuff", "platform": "PS5", "console": "ps5", "mode": "update",
                 "from": "updates", "tag": "v1.12", "sha": esha}))
        finally:
            unstub()
        st = [s for s in d.get("steps") or [] if s.get("k") == "deliver"]
        ok(d.get("outcome") == "skipped" and d.get("why") == why and st
           and st[0].get("state") == "skipped" and st[0].get("why") == why
           and not srv.fleet.bridges["ps5"].writes
           and not any(c.startswith("/api/payloads/apply") for c in calls),
           "D2: the PC refuses kstuff-lite into %s before writing anything - no PB_DIR copy, no "
           "apply" % label, repr((d.get("outcome"), d.get("why"), calls))[:400])
    # THESE VERY BYTES IN THE SLOT ARE NO REASON TO REFUSE, even where nothing names them.
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = _kslot(esha)
    stub(P, "console_state", fake_console_state)
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
        200, {"ok": True, "staged": "/x", "restart": "skipped", "steps": []}))
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue_k([KLITE, KNG]))
    stub(P, "local_path", lambda cfg, it: elf)
    stub(P, "known_versions", lambda root=None: dict(KNOWN_K))
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_deliver(
            {"id": "kstuff", "platform": "PS5", "console": "ps5", "mode": "update",
             "tag": "v1.12", "sha": esha}))
    finally:
        unstub()
    ok(d.get("ok") and d.get("why") not in ("slot-unproven", "slot-other-project")
       and d.get("outcome") != "skipped",
       "...while a slot that already holds these very bytes, named or not, is delivered to as "
       "before", repr((d.get("outcome"), d.get("why")))[:300])
    # THE CONSOLE'S SIDE: this PC sees a lite slot and goes ahead; the console's marker scan says
    # NG and its apply refuses - the step reads skipped with the reason, nothing failed.
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = _kslot(LITE_SHA)
    calls = []

    def refusing(ip, path, post=False, timeout=8):
        calls.append(path)
        if path.startswith("/api/payloads/apply"):
            return 409, {"ok": False, "error": "slot-other-project",
                         "other": "EchoStretch/kstuff-ng"}
        return 404, None
    stub(P, "console_state", fake_console_state)
    stub(P, "console_json", refusing)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue_k([KLITE, KNG]))
    stub(P, "local_path", lambda cfg, it: elf)
    stub(P, "known_versions", lambda root=None: dict(KNOWN_K))
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_deliver(
            {"id": "kstuff", "platform": "PS5", "console": "ps5", "mode": "update",
             "tag": "v1.12", "sha": esha}))
    finally:
        unstub()
    st = [s for s in d.get("steps") or [] if s.get("k") == "deliver"]
    ok(any(c.startswith("/api/payloads/apply") for c in calls) and d.get("outcome") == "skipped"
       and st and st[-1].get("state") == "skipped" and st[-1].get("why") == "slot-other-project"
       and st[-1].get("msg") == "Kstuff-NG is in Payload Manager's kstuff slot - kstuff was not "
                                "put there.",
       "D2: the console's own refusal of its apply is the second side - a skipped step with the "
       "sentence", repr((d.get("outcome"), st))[:400])


def _updates_rows(answer):
    """One console's Updates list ({id: row}) over the kstuff family, with a newer release each."""
    rel = {"tag": "v1.12", "lane": "api", "assets": [{"name": "kstuff.elf", "size": 1,
                                                       "digest": "sha256:" + "44" * 32}]}
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = answer
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "remember_version", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue_k([KLITE, KNG]))
    stub(P, "local_path", lambda cfg, it: None)
    stub(P, "sweep_upstreams", lambda its, **kw: [dict(rel) for _ in its])
    stub(P, "gh_token", lambda cfg: "")
    stub(P, "known_versions", lambda root=None: dict(KNOWN_K))
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_updates({"console": ["ps5"]}))
    finally:
        unstub()
    return dict((r.get("id"), r) for r in d.get("items") or [])


def t_updates_other_project():
    """D2: in one console's Updates list, a row whose slot holds the OTHER project's copy (as the
    console names it) is not an update - newer false, why other-project, the project named, no
    button in any bucket - both ways round; a copy the console cannot name is slot-unproven, the
    same way; the row of the project that is in the slot is not touched. The same rows the page's
    phbRowsFor draws (test_phb_lanes judge_family)."""
    for slot_sha, frm, other_row, kept_row, want_op in (
            (NG_SHA, "EchoStretch/kstuff-ng", "kstuff", "kstuff-ng",
             {"from": "EchoStretch/kstuff-ng", "title": "Kstuff-NG"}),
            (LITE_SHA, "EchoStretch/kstuff-lite", "kstuff-ng", "kstuff",
             {"from": "EchoStretch/kstuff-lite", "title": "kstuff"})):
        by = _updates_rows(_kslot(slot_sha, frm))
        o = by.get(other_row) or {}
        k = by.get(kept_row) or {}
        ok(o.get("newer") is False and o.get("why") == "other-project"
           and o.get("pending_release") is False and o.get("other_project") == want_op,
           "D2: the %s row over a %s slot is not an update: other-project, no button"
           % (other_row, want_op["title"] if slot_sha == NG_SHA else "kstuff-lite"), repr(o)[:400])
        ok(k and k.get("why") not in ("other-project", "slot-unproven")
           and k.get("other_project") is None,
           "...and the %s row, whose project is in the slot, is read as before" % kept_row,
           repr(k)[:300])
    # A 3.99.5 PS5 NAMES NO PROJECT AT ALL, and the row and its press read the same record of this PC's: "Update
    # to v1.12" over a Kstuff-NG slot was a button with one answer, and once the console had been taught
    # "v1.00" it counted as an update for ever.
    for label, rv in (("with no name for those bytes", ""), ("that was taught their version", "v1.00")):
        a = _kslot(NG_SHA)
        a["state"]["pm"][0].update(rv=rv, vf="journal" if rv else "")
        by = _updates_rows(a)
        o, k = by.get("kstuff") or {}, by.get("kstuff-ng") or {}
        ok(o.get("newer") is False and o.get("why") == "other-project" and o.get("have") == ""
           and o.get("other_project") == {"from": "EchoStretch/kstuff-ng", "title": "Kstuff-NG"},
           "D2: a 3.99.5 PS5 %s: the kstuff row is another project's, as its press says" % label, repr(o)[:400])
        ok(k.get("newer") is True and k.get("have") == "v1.00" and k.get("have_from") == "bytes"
           and k.get("other_project") is None,
           "...and Kstuff-NG's is its own, at the version this PC knows", repr(k)[:400])
    for frm in ("", None):
        by = _updates_rows(_kslot(ODD_SHA, frm))
        ok(all((by.get(i) or {}).get("newer") is False and (by.get(i) or {}).get("why") == "slot-unproven"
               and (by.get(i) or {}).get("other_project") == {"from": "", "title": ""}
               for i in ("kstuff", "kstuff-ng")),
           "D2: a slot copy nobody can name makes both rows slot-unproven, with no button (%s)"
           % ("a 4.0.0 console" if frm == "" else "a 3.99.5 console"),
           repr([(i, (by.get(i) or {}).get("why"), (by.get(i) or {}).get("newer")) for i in by]))
    # THE TILES' OWN LIST READS THE SAME FAMILY (the console lane's phbLoad hands phbConsoleFacts
    # the family off its catalogue): a copy the console cannot name is unproven on both tiles - which
    # only a con block that was given the family can say.
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = _kslot(ODD_SHA, "")
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue_k([KLITE, KNG]))
    stub(P, "local_path", lambda cfg, it: None)
    stub(P, "known_versions", lambda root=None: dict(KNOWN_K))
    try:
        h = S._DetachedHandler(srv)
        h.path = "/api/payloads?console=ps5"
        d = _doc(h._payloads_list({}))
    finally:
        unstub()
    cons = dict((r.get("id"), (r.get("con") or {}).get("other_project")) for r in d.get("items") or [])
    ok(cons.get("kstuff") == {"from": "", "title": ""}
       and cons.get("kstuff-ng") == {"from": "", "title": ""},
       "D2: the tile list's con blocks are given the family - an unnamed slot copy is unproven on "
       "both tiles", repr(cons))


# ---- O2: a tile's Send / Run of a family payload on the PC lane (CONTRACT D2) -------------------
_KELF = _elf("kstuff-tile.elf", b"\x01" * 120 + b"Kstuff Lite" + b"\x00" * 30)
_PB_PATH = "/data/pkg-mutant-shop/payloads/kstuff.elf"
_STAGED = "/data/pldmgr/payloads/local/kstuff/kstuff.elf"
# A PS5 running a build older than 3.99.5 (no api): it names no slot copy at all.
_OLD5_K = {"ok": True, "on_console": True, "platform": "PS5", "console": "cid5",
           "shop_version": "3.99.4", "state": {"live": [], "have": [{"n": "kstuff.elf", "s": 9,
                                                                    "v": ""}]}}
_SAY_NG = "Kstuff-NG is in Payload Manager's kstuff slot - kstuff was not put there."
_SAY_UNNAMED = ("This console's kstuff slot holds a copy this app cannot name - send the one you "
                "want from its tile.")


def _pb_only(sha):
    """A 3.99.5 PS5 with no kstuff slot at all, whose own folder (PB_DIR) holds `sha`."""
    return api2_answer("PS5", "cid5", {"have": [{"n": "kstuff.elf", "s": 9, "v": "", "sha": sha}]})


def _load_recorder(loads, load_answer=None, calls=None):
    """A stand-in for payload_engine.console_json that answers the console's GET
    /api/payloads/load (the name it asks for goes into `loads`, as console_load's stand-in records
    it; every request into `calls` as (path, post)) with `load_answer`, else a start; any other
    route is a console that did not answer, as the network this file refuses would make it."""
    def rec_json(ip, path, post=False, timeout=8.0):
        if calls is not None:
            calls.append((path, post))
        if path.startswith("/api/payloads/load?"):
            q = S.parse_qs(path.split("?", 1)[1])
            loads.append((q.get("name") or [""])[0])
            return load_answer or (200, {"ok": True, "ran": _STAGED})
        return 0, None
    return rec_json


def _tile_press(answer, what, extra=None, local=True, apply_answer=None, item=None, elf=None,
                known=None, peers=None, load_answer=None, calls=None):
    """One tile press (POST /api/payloads/<what>) at the PS5 through _payloads_act, with every
    console call recorded and none made: (answer, srv, bridge, console_apply calls with their
    keywords, console_load calls - the console's own load, asked through console_load or, for a
    family, console_json: `load_answer` is what the console answers that, `calls` every
    console_json request). `answer` None is a console that does not answer; `peers` stands in for
    the peer registry. A press that raises answers {"_raised": ...}, so each check still fails by
    its own name."""
    item = item or KLITE
    elf = elf or _KELF
    srv = make_server()
    if peers is not None:
        srv.peers = type("Reg", (), {"known": lambda self: list(peers)})()
    b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
    ANSWERS.clear()
    if answer is not None:
        ANSWERS["10.250.0.5"] = answer
    applies, loads = [], []

    def rec_apply(ip, name, pm="", tag="", sha="", by="pc", host="", stage=1, restart=0,
                  explicit=0, pc_busy=False, timeout=60.0, **kw):
        applies.append(dict(kw, name=name, stage=stage, restart=restart, tag=tag))
        return apply_answer or (200, {"ok": True, "staged": _STAGED, "restart": "skipped",
                                      "steps": []})
    stub(P, "console_state", fake_console_state)
    stub(P, "console_apply", rec_apply)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "console_load", lambda b, it, timeout=60: loads.append(it.get("file")) or True)
    stub(P, "console_json", _load_recorder(loads, load_answer, calls))
    rows = [item if r["id"] == item["id"] else r for r in (KLITE, KNG, FTP5)]
    if item["id"] not in [r["id"] for r in rows]:
        rows.append(item)
    stub(P, "live_catalog", catalogue_k(rows))
    stub(P, "known_versions", lambda root=None: dict(known or KNOWN_K))
    stub(P, "local_path", lambda cfg, it: elf if (local and it.get("id") == item["id"]) else None)
    body = dict({"id": item["id"], "platform": "PS5", "console": "ps5", "confirm": 1},
                **(extra or {}))
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act(what, body))
    except Exception as e:
        d = {"_raised": repr(e)}
    finally:
        unstub()
    return d, srv, b5, applies, loads


def _slot_writes(b):
    return [w[0] for w in b.writes if w[0].startswith("/data/pldmgr/")]


def t_o2_tile_family():
    """O2 / D2 on the PC lane's TILE: a Send or Run of kstuff-lite while Kstuff-NG (or a copy
    nothing names) is in Payload Manager's kstuff slot is refused on the first press - before any
    write, any apply and any start, on a 3.99.5 console (no choke point there), a 4.0.0 one and an
    older one alike - in the shape the page arms its question on; only the second press
    (replace_other=1) puts the bytes there, through the console's marked apply with replace_other
    and never over the file API, and it starts nothing. The console's own 409 comes back in that
    same shape. A stem one project uses, and the project's own slot, are untouched."""
    for what in ("send", "run"):
        for label, answer, want, other, said in (
                ("a 3.99.5 console, NG named by its sha", _kslot(NG_SHA), "slot-other-project",
                 "EchoStretch/kstuff-ng", _SAY_NG),
                ("a 4.0.0 console naming NG", _kslot(ODD_SHA, "EchoStretch/kstuff-ng"),
                 "slot-other-project", "EchoStretch/kstuff-ng", _SAY_NG),
                ("a 3.99.5 console's copy nothing names", _kslot(ODD_SHA), "slot-unproven", "",
                 _SAY_UNNAMED),
                ("a console older than 3.99.5", _OLD5_K, "slot-unproven", "", _SAY_UNNAMED)):
            d, srv, b5, applies, loads = _tile_press(answer, what)
            ok(d.get("ok") is False and d.get("error_code") == want and d.get("other") == other
               and d.get("message") == said and not b5.writes and not applies and not loads
               and not b5.pm.loaded and not d.get("needs_confirm"),
               "O2: a tile %s of kstuff-lite on %s is refused on the first press - nothing "
               "written, applied or started, {error_code, other, message} for the page's "
               "question"
               % (what, label), repr((d, b5.writes, applies, loads))[:500])
        d, srv, b5, applies, loads = _tile_press(None, what)
        ok(d.get("ok") is False and d.get("error_code") == "console-not-answering"
           and not b5.writes and not applies and not loads,
           "O2: a tile %s of a family payload to a console that is not answering sends nothing - "
           "nobody can say whose copy is in the slot" % what, repr((d, b5.writes))[:300])
        # THE SECOND PRESS: replace_other=1, the console's own marked apply, nothing started.
        for label, answer in (("a 3.99.5 console", _kslot(NG_SHA)),
                              ("a 4.0.0 console", _kslot(ODD_SHA, "EchoStretch/kstuff-ng"))):
            d, srv, b5, applies, loads = _tile_press(answer, what, {"replace_other": 1})
            ok(d.get("ok") and d.get("outcome") == "staged" and len(applies) == 1
               and applies[0].get("replace_other") == 1 and applies[0]["stage"] == 1
               and applies[0]["restart"] == 0 and applies[0]["name"] == "kstuff.elf"
               and [w[0] for w in b5.writes] == [_PB_PATH] and not loads and not b5.pm.loaded
               and d.get("message") == "kstuff is in Payload Manager's kstuff slot now - it starts "
                                       "at the next boot.",
               "O2: the second %s (replace_other=1) on %s goes through the console's apply with "
               "replace_other=1 - PB_DIR written, never the slot over the file API, nothing "
               "started" % (what, label), repr((d, b5.writes, applies, loads))[:500])
        d, srv, b5, applies, loads = _tile_press(_OLD5_K, what, {"replace_other": 1})
        ok(d.get("ok") is False and d.get("error_code") == "console-too-old" and not b5.writes
           and not applies and not loads,
           "O2: ...and a console older than 3.99.5 (no apply) is refused even then - its slot is "
           "never written over the file API", repr((d, b5.writes))[:300])
        d, srv, b5, applies, loads = _tile_press(_kslot(NG_SHA), what, {"replace_other": "0"})
        ok(d.get("error_code") == "slot-other-project" and not b5.writes and not applies,
           "O2: replace_other \"0\" is no yes (the one reading of the flag)", repr(d)[:300])
    # THE PROJECT'S OWN SLOT: delivered as before - and the console never sees replace_other. REWRITTEN 4.0.0: a Run only
    # when this PC's copy is the newer one; at the same version the console's own is started and nothing travels.
    newer = {"known": dict(KNOWN_K, **{P.sha256(_KELF): {"version": "v1.12", "from": "EchoStretch/kstuff-lite"}}),
             "item": dict(KLITE, version="v1.12")}
    for what, kw in (("send", {}), ("run", newer)):
        d, srv, b5, applies, loads = _tile_press(_kslot(LITE_SHA), what, **kw)
        ok(d.get("ok") and len(applies) == 1 and not applies[0].get("replace_other")
           and b5.pm.loaded == [_STAGED] and not _slot_writes(b5),
           "O2: a tile %s of kstuff-lite over its own slot is deployed through apply and started, "
           "with no replace_other sent (it travels only when asked)" % what,
           repr((d, applies, b5.pm.loaded))[:400])
    d, srv, b5, applies, loads = _tile_press(_kslot(LITE_SHA), "run")
    ok(d.get("ok") and loads == ["kstuff.elf"] and not (applies or b5.writes or b5.pm.loaded),
       "O2: ...and a run of it at the same version starts the console's own copy", repr((d, applies, loads))[:300])
    # THE CONSOLE'S OWN 409 (its choke point found NG's marker, say), in the page's shape.
    for console_other in ("EchoStretch/kstuff-ng", None):
        ans = {"ok": False, "error": "slot-other-project",
               "detail": "Kstuff-NG is in this console's kstuff slot."}
        if console_other:
            ans["other"] = console_other
        d, srv, b5, applies, loads = _tile_press(_kslot(LITE_SHA), "send",
                                                 apply_answer=(409, ans))
        ok(d.get("ok") is False and d.get("error_code") == "slot-other-project"
           and d.get("other") == "EchoStretch/kstuff-ng" and d.get("message") == _SAY_NG
           and not b5.pm.loaded and not _slot_writes(b5),
           "O2: a console's own 409 comes back as {error_code, other, message} - never 'The "
           "console did not take it.' (%s)" % ("it names the project" if console_other else
                                              "the family's other project when it names none"),
           repr(d)[:400])
    # A STEM ONE PROJECT USES IGNORES replace_other: deployed as before, nothing passed on.
    ftp_elf = _elf("ftpsrv-ps5.elf")
    d, srv, b5, applies, loads = _tile_press(
        api2_answer("PS5", "cid5", {"live_asked": []}), "send", {"replace_other": 1},
        item=dict(FTP5, size=os.path.getsize(ftp_elf)), elf=ftp_elf)
    ok(d.get("ok") and len(applies) == 1 and not applies[0].get("replace_other")
       and not d.get("replaced"),
       "O2: replace_other means nothing for a stem one project uses - deployed as before",
       repr((d, applies))[:300])
    # RUN WITHOUT THE BYTES HERE: the console's own copy is started only when it is proven this
    # project's - a 3.99.5 console's load ranks it against the slot by version, across projects.
    d, srv, b5, applies, loads = _tile_press(_pb_only(NG_SHA), "run", local=False)
    ok(d.get("ok") is False and not loads and not b5.writes and not applies,
       "O2: Run of kstuff-lite whose console copy is Kstuff-NG's starts nothing (not on this PC)",
       repr((d, loads))[:300])
    d, srv, b5, applies, loads = _tile_press(_pb_only(NG_SHA), "run", {"async": 1}, local=False)
    rows = [r for r in srv.queue.snapshot() if r.get("lane") == "fetch"]
    ok(d.get("ok") and len(rows) == 1 and not loads and not b5.writes,
       "O2: ...and with async the release is fetched first, the console's copy left alone",
       repr((d, loads))[:300])
    d, srv, b5, applies, loads = _tile_press(_pb_only(LITE_SHA), "run", local=False)
    ok(d.get("ok") and loads == ["kstuff.elf"] and not b5.writes,
       "O2: ...while a console copy proven kstuff-lite's is started as before (the check is not "
       "a refusal of everything)", repr((d, loads))[:300])
    # THE SECOND PRESS WITHOUT THE BYTES HERE: fetched first, and the replay carries the yes - a
    # Run too, though the console holds a kstuff-lite of its own (a replace puts THESE bytes there).
    d, srv, b5, applies, loads = _tile_press(_kslot(NG_SHA), "run",
                                             {"replace_other": 1, "async": 1}, local=False)
    rows = [r for r in srv.queue.snapshot() if r.get("lane") == "fetch"]
    thn = ((rows[0].get("fetch") or {}).get("then") or [{}]) if rows else [{}]
    ok(d.get("ok") and len(rows) == 1 and (thn[0].get("body") or {}).get("replace_other") == 1
       and not applies and not b5.writes and not loads,
       "O2: a second press whose bytes are not on this PC fetches them first, and the press it "
       "replays still carries replace_other", repr((d, thn))[:400])
    # ...OR ASKS THE PC THAT HOLDS THEM, with the same yes.
    asked = []
    peer = {"name": "OTHER-PC", "url": "http://127.0.0.1:9", "online": True}
    stub(P, "peer_with", lambda peers, it: peers[0] if peers else None)
    stub(P, "ask_peer", lambda p, what, body: asked.append((what, dict(body))) or
         {"ok": True, "message": "done there"})
    try:
        d, srv, b5, applies, loads = _tile_press(_kslot(NG_SHA), "run", {"replace_other": 1},
                                                 local=False, peers=[peer])
    finally:
        unstub()
    ok(d.get("message") == "done there" and len(asked) == 1 and asked[0][0] == "run"
       and asked[0][1].get("replace_other") == 1 and not loads and not b5.writes,
       "O2: ...or the PC that holds them is asked, with replace_other passed on",
       repr((d, asked))[:300])
    # VERSIONS ARE NEVER RANKED ACROSS PROJECTS: the second Send over a slot copy nobody can name,
    # whose note says v9.00, is not asked about as a downgrade of this PC's kstuff-lite v1.11 -
    # only a con block that was given the family knows that copy is not kstuff-lite's.
    known_hi = dict(KNOWN_K, **{P.sha256(_KELF): {"version": "v1.11",
                                                  "from": "EchoStretch/kstuff-lite"}})
    hi = _kslot(ODD_SHA, "")
    hi["state"]["pm"][0].update(rv="v9.00", vf="release")
    d, srv, b5, applies, loads = _tile_press(hi, "send", {"replace_other": 1}, known=known_hi)
    ok(d.get("ok") and not d.get("needs_confirm") and len(applies) == 1
       and applies[0].get("replace_other") == 1,
       "O2: a replace over an unnamed slot copy with a higher number is not asked as a downgrade "
       "(the con block is given the family)", repr((d, applies))[:300])


def _kruns(slot_sha, ran_sha, new=False, **state):
    """A PS5 on which a kstuff.elf runs: `slot_sha` in Payload Manager's kstuff slot (None: no slot), put there this
    boot, `ran_sha` by the console's record of what it started (None: no record). `new`: a 4.0.0 console,
    which names the project of each."""
    boot = 1792888611
    pm = [{"n": "kstuff", "slot": "kstuff", "f": "kstuff.elf", "layout": 2, "primary": True, "s": 1, "m": boot + 900,
           "sha": slot_sha, "rv": "", "vf": ""}] if slot_sha else []
    ran = [{"n": "kstuff", "sha": ran_sha, "rv": "", "path": _STAGED, "at": boot + 40, "boot": boot, "up": 39, "now": True,
            "by": "autoload"}] if ran_sha else []
    if new:
        for r in pm + ran:
            r["from"] = (KNOWN_K.get(r["sha"]) or {}).get("from") or ""
    return api2_answer("PS5", "cid5", dict({"autoload": ["kstuff"] if slot_sha else [], "pm": pm, "ran": ran, "live": ["kstuff.elf"],
                                            "live_x": [{"n": "kstuff", "pid": 61}], "live_asked": ["kstuff"], "have": []}, **state),
                       **(dict(caps=dict(CAPS), shop_version="4.0.0") if new else {}))


def t_never_beside_what_runs():
    """D2: a second kstuff in one boot is how a console is lost, so a tile's Run or Send of a payload whose stem two
    projects share starts nothing while ANYTHING runs under that name - the other project's copy, or one
    nobody can name - with the slot this project's, or empty. After kstuff's two presses over a running
    Kstuff-NG its con block says running false, and the next Run had Payload Manager load kstuff-lite
    beside it."""
    mine = dict(KNOWN_K, **{P.sha256(_KELF): {"version": "v1.11", "from": "EchoStretch/kstuff-lite"}})
    boots = "Kstuff-NG is running - kstuff starts at the next boot."
    stays = "Kstuff-NG is running, so kstuff was not started."
    for label, new in (("a 3.99.5 PS5", False), ("a 4.0.0 PS5", True)):
        for state, answer, said, nxt in (
                ("kstuff's own slot, Kstuff-NG running", _kruns(LITE_SHA, NG_SHA, new), boots, "next-boot"),
                ("no slot, Kstuff-NG running", _kruns(None, NG_SHA, new), stays, "")):
            for extra in ({}, {"async": 1}):
                for local in (True, False):
                    d, srv, b5, applies, loads = _tile_press(answer, "run", extra, local=local, known=mine)
                    rows = [r for r in srv.queue.snapshot() if r.get("lane") == "fetch"]
                    ok(d.get("ok") is False and d.get("error_code") == "other-running" and d.get("message") == said
                       and d.get("other") == "EchoStretch/kstuff-ng" and not (b5.pm.loaded or loads or applies or b5.writes or rows),
                       "D2: Run of kstuff on %s - %s - starts, writes and downloads nothing (%s%s)"
                       % (label, state, "the file here" if local else "not here", ", async" if extra else ""),
                       repr((d, b5.pm.loaded, loads, applies, b5.writes, rows))[:400])
            d, srv, b5, applies, loads = _tile_press(answer, "send", known=mine)
            ok(d.get("ok") is True and d.get("outcome") == "staged" and d.get("message") == "Sent kstuff. " + said and d.get("next") == nxt
               and [(a["stage"], a["restart"]) for a in applies] == [(1, 0)] and not (b5.pm.loaded or loads or b5.restarts),
               "D2: Send of kstuff on %s - %s - puts it there and starts nothing" % (label, state),
               repr((d, b5.pm.loaded, loads, applies))[:400])
        # ...THE OTHER PROJECT'S OWN TILE, WHICH IS THE ONE THAT RUNS: never a second one of it either.
        d, srv, b5, applies, loads = _tile_press(_kruns(NG_SHA, NG_SHA, new), "run", item=dict(KNG, have=True, file="kstuff.elf"),
                                                 elf=_elf("kstuff-ng-run.elf", b"\x02" * 90 + b"Welcome To Kstuff NG"))
        # REWRITTEN 4.0.0: "already running" was no answer to a press of Run - it says what loads it again: there is one per boot.
        ok(d.get("ok") is False and d.get("error_code") == "once-per-boot" and d.get("why") == "phb_once_per_boot"
           and d.get("args") == {"name": "Kstuff-NG"}
           and d.get("message") == "Kstuff-NG was already loaded in this boot - restart the console to load it again."
           and not (b5.pm.loaded or loads or applies), "...and Run of the one that runs says so (%s)" % label, repr(d)[:300])
        # THE SAME BYTES IN THE SLOT, WHICH NOTHING CAN NAME: let past the slot check, and still not started beside what runs.
        same = P.sha256(_KELF)
        d, srv, b5, applies, loads = _tile_press(_kruns(same, None, new), "run")
        ok(d.get("ok") is False and d.get("error_code") == "other-running" and d.get("other") == ""
           and d.get("message") == "A build this app cannot name is running - kstuff starts at the next boot."
           and not (b5.pm.loaded or loads), "...nor beside one that nobody can name (%s)" % label, repr((d, b5.pm.loaded))[:300])
        # ...AND WITH NOTHING OF THAT NAME RUNNING IT IS STARTED, as ever.
        # (REWRITTEN 4.0.0: the console's own copy where this PC's is no newer; the one here only when it is.)
        idle = _kruns(LITE_SHA, None, new, live=[], live_x=[])
        d, srv, b5, applies, loads = _tile_press(idle, "run", known=mine)
        ok(d.get("ok") is True and loads == ["kstuff.elf"] and not (b5.pm.loaded or applies or b5.writes),
           "...with none running, Run starts it (%s)" % label, repr((d, b5.pm.loaded, loads, applies))[:300])
        d, srv, b5, applies, loads = _tile_press(idle, "run", known=dict(mine, **{
            P.sha256(_KELF): {"version": "v1.12", "from": "EchoStretch/kstuff-lite"}}), item=dict(KLITE, version="v1.12"))
        ok(d.get("ok") is True and b5.pm.loaded == [_STAGED] and len(applies) == 1 and not loads,
           "...and this PC's where that one is newer (%s)" % label, repr((d, b5.pm.loaded, loads, applies))[:300])
    # WHAT RUNS, BY THE PROCESS LIST - and on a PS4 by the port that program answers on, never GoldHEN's.
    ps4 = {"kind": "payload", "platform": "PS4", "file": "xload.elf", "port": 9999}

    def cst(live=(), **top):
        return P.parse_console_doc(api2_answer("PS4", "cid4", {"live": list(live), "live_asked": ["xload"]}, **top))
    ok([P.stem_runs(ps4, cst()), P.stem_runs(ps4, cst(live=["xload.elf"])), P.stem_runs(ps4, cst(live_ports=[9999], live_ports_asked=[9999])),
        P.stem_runs(dict(ps4, port=9090), cst(live_ports=[9090], live_ports_asked=[9090])), P.stem_runs(ps4, None)]
       == [False, True, True, False, False], "...a PS4's is its process list and its own port")


def t_d2_one_rule():
    """the D2 slot rule lives in ONE place. The server's _pl_slot_refusal (the Update's press
    and delivery, the tile's first press) answers exactly what payload_engine.slot_refusal answers
    - the function deploy_payload asks and test_payloads holds to slot_guard - on every D2 case
    this file uses: both projects of the kstuff family and a stem one project uses, over every slot
    a console can report (named by its sha, by the console's word, by nobody, an older console, no
    slot, not answering), with the family, none, an empty one and a one-member one, and with no
    bytes, each project's bytes and these very bytes spelled with a capital and a line end (where
    the two copies used to part: one stripped the sha, one did not). And the server holds no copy
    of the rule of its own."""
    cat = catalogue_k([KLITE, KNG, FTP5])(None, None)[0]
    answers = (("NG by its sha", _kslot(NG_SHA)),
               ("NG named by the console", _kslot(ODD_SHA, "EchoStretch/kstuff-ng")),
               ("a 3.99.5 copy nothing names", _kslot(ODD_SHA)),
               ("a copy the console cannot name", _kslot(ODD_SHA, "")),
               ("lite by its sha", _kslot(LITE_SHA)),
               ("lite named by the console", _kslot(ODD_SHA, "EchoStretch/kstuff-lite")),
               ("a console older than 3.99.5", _OLD5_K),
               ("no slot, PB_DIR holds NG", _pb_only(NG_SHA)),
               ("a console that is not answering", None))
    padded_ng = " %s\n" % NG_SHA.upper()
    shas = ("", LITE_SHA, NG_SHA, ODD_SHA, padded_ng, " %s\n" % ODD_SHA.upper())
    srv = make_server()
    h = S._DetachedHandler(srv)
    seen, diffs = {}, []
    stub(P, "known_versions", lambda root=None: dict(KNOWN_K))
    try:
        one = (P.family_for(KLITE, cat) or [])[:1]
        for it in (KLITE, KNG, FTP5):
            fams = (("its family", h._pl_fam(it, cat)), ("no family", None), ("an empty one", []),
                    ("a one-member one", one))
            for alabel, ans in answers:
                cst = P.parse_console_doc(json.loads(json.dumps(ans))) if ans else None
                for flabel, fam in fams:
                    for sha in shas:
                        got = h._pl_slot_refusal(it, cst, fam, src_sha=sha)
                        g = P.slot_refusal(it, cst, fam, src_sha=sha)
                        want = (None if not g else
                                {"why": g["why"], "other": g["other"], "msg": g["msg"]})
                        seen[(it["id"], alabel, flabel, sha)] = got
                        if got != want:
                            diffs.append((it["id"], alabel, flabel, sha.strip()[:6], got, want))
    finally:
        unstub()
    ok(seen and not diffs,
       "the server's slot refusal is payload_engine.slot_refusal's on every D2 case "
       "(%d cases)" % len(seen), repr(diffs[:3])[:500])
    refused = [k for k, v in seen.items() if v]
    ok(refused and len(refused) < len(seen),
       "...and the cases hold refusals and passes alike (the comparison can fail)",
       "%d of %d refused" % (len(refused), len(seen)))
    ok(seen.get(("kstuff", "NG by its sha", "its family", "")) ==
       {"why": "slot-other-project", "other": "EchoStretch/kstuff-ng", "msg": _SAY_NG}
       and seen.get(("kstuff", "a 3.99.5 copy nothing names", "its family", "")) ==
       {"why": "slot-unproven", "other": "", "msg": _SAY_UNNAMED},
       "...kstuff-lite over Kstuff-NG is another project's slot, over a copy nothing names "
       "unproven, each with its sentence",
       repr((seen.get(("kstuff", "NG by its sha", "its family", "")),
             seen.get(("kstuff", "a 3.99.5 copy nothing names", "its family", "")))))
    ok(seen.get(("kstuff", "NG by its sha", "its family", padded_ng)) is None
       and seen.get(("kstuff", "NG by its sha", "its family", NG_SHA)) is None,
       "...these very bytes in the slot are no reason to refuse, however the sha is spelled",
       repr(seen.get(("kstuff", "NG by its sha", "its family", padded_ng))))
    ok(not any(v for k, v in seen.items() if k[0] == "ftpsrv" or k[2] != "its family"),
       "...and a stem one project uses, or a press with no family of two, is never refused",
       repr([k for k, v in seen.items() if v and (k[0] == "ftpsrv" or k[2] != "its family")][:3]))
    with io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8") as f:
        src = f.read()
    body = src.split("    def _pl_slot_refusal(", 1)[1].split("\n    def ", 1)[0]
    code = body.split('"""', 2)[2] if body.count('"""') >= 2 else body
    ok("payload_engine.slot_refusal(" in code and "slot_guard(" not in code
       and "_primary(" not in code and "project_refusal(" not in code,
       "_pl_slot_refusal asks payload_engine.slot_refusal and holds no copy of the rule "
       "(no slot_guard, no primary copy read, no sentence of its own)", code[:400])


def t_o1_family_load_refused():
    """The console's load guard is the second side of a family Run. When the PC's
    con block said the slot is this project's (a stale answer) and the console's GET
    /api/payloads/load answers 409 {error, other, detail} - another project's copy, or one nothing
    names, and nothing started - the press answers {ok: false, error_code, other, message}, the
    shape the page arms its question on, never "The console did not start kstuff.": with the repo
    the console named, the family's other project when it named none, "" for unproven. Nothing is
    written, applied or started by the PC; the load is one GET that carries no replace_other. A
    load the console declined for another reason, or did not answer, still says it did not start.
    The PS4's load after a family Send (_pl_send_deployed) reads its 409 the same way; a stem one
    project uses still asks console_load, as before."""
    ng409 = {"ok": False, "error": "slot-other-project", "other": "EchoStretch/kstuff-ng",
             "detail": "Kstuff-NG is in Payload Manager's kstuff slot, so it was kept."}
    for label, answer, want, other, said in (
            ("names the project in the slot", (409, ng409), "slot-other-project",
             "EchoStretch/kstuff-ng", _SAY_NG),
            ("names none (the family's other project)",
             (409, dict((k, v) for k, v in ng409.items() if k != "other")), "slot-other-project",
             "EchoStretch/kstuff-ng", _SAY_NG),
            ("cannot name the copy", (409, {"ok": False, "error": "slot-unproven",
                                            "detail": "The slot's copy could not be named."}),
             "slot-unproven", "", _SAY_UNNAMED)):
        calls = []
        d, srv, b5, applies, loads = _tile_press(_kslot(LITE_SHA), "run", local=False,
                                                 load_answer=answer, calls=calls)
        lq = [c for c in calls if c[0].startswith("/api/payloads/load?")]
        ok(d.get("ok") is False and d.get("error_code") == want and d.get("other") == other
           and d.get("message") == said and loads == ["kstuff.elf"] and not b5.writes
           and not applies and not b5.pm.loaded and not d.get("needs_confirm"),
           "a family Run whose console load is refused (%s) answers {error_code, other, "
           "message} for the page's question - nothing written, applied or started here"
           % label, repr((d, loads, b5.writes, applies))[:500])
        ok(len(lq) == 1 and lq[0][1] is False and "replace_other" not in lq[0][0],
           "...the console was asked once, by its GET load, with no replace_other (%s)" % label,
           repr(calls))
    for label, answer in (("declined it for another reason",
                           (200, {"ok": False, "message": "That one is not on this console yet."})),
                          ("did not answer", (0, None))):
        d, srv, b5, applies, loads = _tile_press(_kslot(LITE_SHA), "run", local=False,
                                                 load_answer=answer)
        ok(d.get("ok") is False and not d.get("error_code") and loads == ["kstuff.elf"]
           and d.get("message") == "The console did not start kstuff.",
           "...while a load the console %s still says it did not start" % label,
           repr((d, loads))[:300])
    # THE PS4: a family's bytes applied, then the console's own load - refused, it says so.
    p4elf = _elf("p4fam.elf")
    p4 = {"id": "p4fam", "kind": "payload", "platform": "PS4", "file": "p4fam.elf",
          "asset": "p4fam", "title": "P4Fam", "repo": "a/p4fam", "shape": "elf", "port": 0,
          "version": "v1.0", "version_from": "known", "have": True}
    fam4 = [{"repo": "a/p4fam", "title": "P4Fam", "key": "p4fam", "marker": ""},
            {"repo": "b/p4fam-ng", "title": "P4Fam-NG", "key": "p4fam-ng", "marker": ""}]
    for fam, ans, want in (
            (fam4, (409, {"ok": False, "error": "slot-other-project", "other": "b/p4fam-ng"}),
             {"ok": False, "error_code": "slot-other-project", "other": "b/p4fam-ng",
              "message": "P4Fam-NG is in this console's p4fam slot - P4Fam was not put there."}),
            # (REWRITTEN 4.0.0: the answer of a press that started something says that it runs.)
            (fam4, (200, {"ok": True}), {"ok": True, "outcome": "running", "message": "Sent P4Fam to the PS4."}),
            (None, None, {"ok": True, "outcome": "running", "message": "Sent P4Fam to the PS4."})):
        srv = make_server()
        b4 = srv.fleet.bridges["ps4"]
        loads, calls = [], []
        stub(P, "deploy_payload", lambda *a, **k: {"ok": True, "bytes": 10, "staged": ""})
        stub(P, "local_path", lambda cfg, it: p4elf)
        stub(P, "console_load", lambda b, it, timeout=60: loads.append(it.get("file")) or True)
        stub(P, "console_json", _load_recorder(loads, ans, calls))
        try:
            d = _doc(S._DetachedHandler(srv)._pl_send_deployed(
                b4, p4, {"api": 2, "game": "", "busy": 0}, {"running": False}, "run", {},
                fam=fam))
        except Exception as e:
            d = {"_raised": repr(e)}
        finally:
            unstub()
        ok(d == want and loads == ["p4fam.elf"]
           and (bool(calls) if fam else not calls),
           "the PS4's load after %s" % (
               "a family's apply reads the console's 409 as the refusal it is"
               if fam and ans[0] == 409 else
               "a family's apply starts it when the console says so" if fam else
               "a stem one project uses is console_load, as before"),
           repr((d, loads, calls))[:400])


def t_tile_jailbreak_ask():
    """D1's "do not touch": Run and Send of a jailbreak-layer payload from a tile still ask - the
    first press sends, writes and starts nothing (needs_confirm), the confirmed one delivers; the
    same on the branch that would download it first (nothing is fetched to be asked about)."""
    jb_elf = _elf("henx.elf")
    henx = {"id": "henx", "kind": "payload", "platform": "PS5", "file": "henx.elf",
            "asset": "henx", "layer": "jailbreak", "title": "HenX", "repo": "a/henx",
            "have": True, "shape": "elf", "version": "1.0", "version_from": "release", "port": 0,
            "size": os.path.getsize(jb_elf)}
    ans = api2_answer("PS5", "cid5", {"live_asked": []})
    for what in ("run", "send"):
        d, srv, b5, applies, loads = _tile_press(ans, what, {"confirm": 0}, item=henx, elf=jb_elf)
        ok(d.get("needs_confirm") and d.get("ok") is False and not b5.writes and not applies
           and not b5.pm.loaded and not loads,
           "D1: a tile %s of a jailbreak-layer payload asks first - nothing written or started"
           % what, repr((d, b5.writes, applies))[:300])
        d, srv, b5, applies, loads = _tile_press(ans, what, {"confirm": 1}, item=henx, elf=jb_elf)
        ok(d.get("ok") and not d.get("needs_confirm") and len(applies) == 1
           and b5.pm.loaded == [_STAGED],
           "D1: ...and the confirmed %s delivers it and starts it" % what,
           repr((d, applies, b5.pm.loaded))[:300])
        d, srv, b5, applies, loads = _tile_press(ans, what, {"confirm": 0, "async": 1},
                                                 item=henx, elf=jb_elf, local=False)
        rows = [r for r in srv.queue.snapshot() if r.get("lane") == "fetch"]
        ok(d.get("needs_confirm") and not rows and not loads,
           "D1: a tile %s of a jailbreak-layer payload that is not here asks before anything is "
           "downloaded" % what, repr((d, rows))[:300])
        d, srv, b5, applies, loads = _tile_press(ans, what, {"confirm": 1, "async": 1},
                                                 item=henx, elf=jb_elf, local=False)
        rows = [r for r in srv.queue.snapshot() if r.get("lane") == "fetch"]
        ok(d.get("ok") and not d.get("needs_confirm") and len(rows) == 1,
           "D1: ...and the confirmed one downloads it first", repr((d, rows))[:300])


# ---- C0.2: test mode keeps to its own files, its own folders and away from real consoles ---------
def t_c02_own_files():
    """C0.2: in test mode the log, the caches and the installed list live beside the config - never
    the repo's companion/.cache, pms.log or installed.json - and the library root is computed from
    the system drive, with no default library folder at all."""
    own = os.path.dirname(os.path.abspath(S.CONFIG_PATH))
    paths = {"LOG_PATH": S.LOG_PATH, "CACHE_DIR": S.CACHE_DIR, "ICON_DIR": S.ICON_DIR,
             "THUMB_DIR": S.THUMB_DIR, "HASH_CACHE_PATH": S.HASH_CACHE_PATH,
             "INSTALLED_PATH": S.INSTALLED_PATH}
    here = os.path.normcase(os.path.abspath(S.HERE)) + os.sep
    bad = dict((k, v) for k, v in paths.items()
               if not os.path.normcase(os.path.abspath(v)).startswith(os.path.normcase(own) + os.sep)
               or os.path.normcase(os.path.abspath(v)).startswith(here))
    ok(S.PMS_TEST_MODE is True and os.path.normcase(S.OWN_DIR) == os.path.normcase(own)
       and os.path.normcase(own) == os.path.normcase(_CFG_DIR) and not bad,
       "C0.2: in test mode the log, caches and installed list live beside the test's config",
       repr(bad or (S.OWN_DIR, own)))
    ok(S.LIBRARY_ROOT == S.pcfolders.system_drive() + "Mutant Games",
       "C0.2: LIBRARY_ROOT is the system drive's Mutant Games, computed", S.LIBRARY_ROOT)
    ok(S.DEFAULT_CONFIG["library"]["local_paths"] == [],
       "C0.2: in test mode the default config names no library folder",
       S.DEFAULT_CONFIG["library"]["local_paths"])
    # THE GUARD READS THE CONFIG THE PROCESS RUNS ON (C0.1): set by load_config and by every save.
    try:
        cfg = S.load_config()
        ok(S.pcfolders._STATE.get("cfg") is cfg,
           "C0.1: load_config hands the guard the config it loaded")
        S.pcfolders.set_guard_config(None)
        cfg["queue"]["max_parallel"] = 1
        S.save_config(cfg)
        ok(S.pcfolders._STATE.get("cfg") is cfg, "...and every save hands it over again")
    finally:
        S.pcfolders.set_guard_config(None)


_CHILD = r'''
import json, os, sys
sys.path.insert(0, sys.argv[1])
import server as S
out = {"test": S.PMS_TEST_MODE, "root": S.LIBRARY_ROOT, "own": S.OWN_DIR, "here": S.HERE,
       "default": S.DEFAULT_CONFIG["library"]["local_paths"],
       "sysdrive": S.pcfolders._true_system_drive()}
if S.PMS_TEST_MODE:
    cfg = S.load_config()
    out["loaded"] = cfg["library"]["local_paths"]
    out["adopted"] = S._adopt_library_root(cfg)["library"]["local_paths"]
print("CHILD:" + json.dumps(out))
'''


def _child(env):
    import subprocess
    cp = subprocess.run([sys.executable, "-B", "-c", _CHILD, os.path.join(ROOT, "companion")],
                        env=env, cwd=tempfile.gettempdir(), capture_output=True, text=True,
                        encoding="utf-8", errors="replace", timeout=120)
    for ln in (cp.stdout or "").splitlines():
        if ln.startswith("CHILD:"):
            return json.loads(ln[6:])
    return {"_err": (cp.stderr or cp.stdout or "")[-600:]}


def t_c02_children():
    """C0.2 in fresh processes: a test-mode companion with a FAKE system drive looks there - and
    adopts nothing, creates nothing, even with the dangerous "library": {} shape; a process that is
    not a test ignores PMS_SYSTEM_DRIVE and keeps its own files beside the code, as before."""
    base = tempfile.mkdtemp(prefix="pms-c02-")
    fake = os.path.join(base, "fakeC")
    os.makedirs(fake)
    clean = dict((k, v) for k, v in os.environ.items() if not k.upper().startswith("PMS_"))
    env = dict(clean, PMS_TEST_MODE="1", PMS_SYSTEM_DRIVE=fake,
               PMS_CONFIG=os.path.join(base, "cfg", "config.json"))
    os.makedirs(os.path.join(base, "cfg"))
    with io.open(os.path.join(base, "cfg", "config.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps({"library": {}}))
    d = _child(env)
    want_root = os.path.join(fake, "Mutant Games")
    ok(d.get("test") is True and os.path.normcase(d.get("root") or "") == os.path.normcase(want_root)
       and d.get("default") == [] and d.get("loaded") == [] and d.get("adopted") == []
       and os.listdir(fake) == [],
       "C0.2: a test-mode companion on a fake drive looks there, and adopts and creates nothing",
       repr((d, os.listdir(fake)))[:500])
    ok(os.path.normcase(d.get("own") or "") == os.path.normcase(os.path.join(base, "cfg")),
       "...and keeps its own files beside its config", repr(d.get("own")))
    # NOT A TEST: PMS_SYSTEM_DRIVE IS IGNORED, the files stay beside the code (no config is read).
    d1 = _child(dict(clean, PMS_SYSTEM_DRIVE=fake))
    # REWRITTEN 4.0.0: CONTRACT C6 - the default config names no folder (3.99.5's was
    # [LIBRARY_ROOT]); the library finds its main root through pcfolders. The rest holds as before.
    ok(d1.get("test") is False and d1.get("root") == (d1.get("sysdrive") or "?") + "Mutant Games"
       and d1.get("default") == []
       and os.path.normcase(d1.get("own") or "") == os.path.normcase(d1.get("here") or "?")
       and os.listdir(fake) == [],
       "C0.2: a process that is not a test ignores PMS_SYSTEM_DRIVE, names no default folder (C6) "
       "and keeps its own files beside the code",
       repr(d1)[:400])
    try:
        import shutil
        shutil.rmtree(base, ignore_errors=True)
    except Exception:
        pass


def _refusing(root):
    """A guard_write stand-in that refuses everything under `root` (a temporary folder standing for
    a real one), so each writer's own call is proven without going near a real folder."""
    key = os.path.normcase(os.path.abspath(root))

    def guard(path, cfg=None, what="write"):
        p = os.path.normcase(os.path.abspath(path))
        if p == key or p.startswith(key + os.sep):
            raise S.pcfolders.RealRootRefused(what, path, root)
    return guard


def t_c02_guard_writers():
    """C0.2: every folder writer in the companion asks guard_write first and skips with one line:
    ensure_library_tree (and through it _adopt_library_root and /api/library/prepare),
    ensure_all_folders (per folder, the next one still made) and normalise_pkg_names (per rename,
    one line for the pass). Proven on temporary folders the stand-in guard treats as real."""
    base = tempfile.mkdtemp(prefix="pms-guardw-")
    real = os.path.join(base, "RealLib")
    said = []
    stub(S, "_real_print", lambda *a, **k: said.append(" ".join(str(x) for x in a)))
    stub(S.pcfolders, "guard_write", _refusing(real))
    try:
        r = S.ensure_library_tree(real)
        ok(r.get("refused") and not r.get("ok") and not os.path.exists(real),
           "C0.2: ensure_library_tree asks first - a refused folder is not created", repr(r))
        # REWRITTEN 4.0.0: CONTRACT C6 - ensure_all_folders makes the MAIN tree and the payload
        # layout only; a folder library.local_paths names is scanned, never created. So the refused
        # folder is the main root, the custom folder stays unmade, and the payload layout is still
        # made after the refusal.
        other = os.path.join(base, "TempLib")
        proot = os.path.join(base, "Pay")
        made = S.ensure_all_folders({"library": {"main_root": real, "local_paths": [other]},
                                     "payloads": {"root": proot}})
        ok(not os.path.exists(real) and not os.path.exists(other)
           and any(x.startswith("[folders] Refused to create") for x in said)
           and os.path.join(proot, "Payloads", "PS5") in made
           and os.path.isdir(os.path.join(proot, "Payloads", "PS5")),
           "C0.2: ensure_all_folders logs the refused folder and still makes the next one",
           repr((made, said))[:400])
    finally:
        unstub()
    # THE RENAMER: one unsafe name in a folder the stand-in treats as real, one in a temporary
    # folder - made with the stand-in out of the way.
    lib_real = os.path.join(base, "RenReal")
    lib_tmp = os.path.join(base, "RenTemp")
    for d_ in (lib_real, lib_tmp):
        os.makedirs(d_)
        p = os.path.join(d_, "Bad Name (CUSA00001).pkg")
        # REWRITTEN 4.0.0: a READABLE package (A5 rule 1 never renames a header it cannot read, so the
        # 64 zero bytes 3.99.5 wrote here would prove nothing about the guard).
        sys.path.insert(0, os.path.join(ROOT, "tools", "fixtures"))
        import pkg_builder                                          # noqa: E402
        with io.open(p, "wb") as f:
            f.write(bytes(pkg_builder.ps4_package("Bad Name", "CUSA00001")))
        old = time.time() - 7200
        os.utime(p, (old, old))
    del said[:]
    stub(S, "_real_print", lambda *a, **k: said.append(" ".join(str(x) for x in a)))
    stub(S.pcfolders, "guard_write", _refusing(lib_real))
    try:
        lib = S.Library({"library": {"local_paths": [lib_real, lib_tmp]}})
        ren = lib.normalise_pkg_names()
    finally:
        unstub()
    ok(os.listdir(lib_real) == ["Bad Name (CUSA00001).pkg"]
       and sum(1 for x in said if "never renames in" in x) == 1,
       "C0.2: the renamer asks first - a refused rename is left, said in one line",
       repr((os.listdir(lib_real), said))[:400])
    ok(os.listdir(lib_tmp) == ["Bad-Name-CUSA00001.pkg"] and len(ren) == 1,
       "...while a folder the guard allows is renamed as before (the check is not vacuous)",
       repr((os.listdir(lib_tmp), ren)))
    # THE ROUTE PASSES THE CONFIG THROUGH THE SAME GUARDED WRITER (pattern, with its control).
    src = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    marker = 'if path == "/api/library/prepare":'
    blk = src.split(marker, 1)[-1].split("if path == ", 1)[0] if marker in src else ""
    # REWRITTEN 4.0.0: CONTRACT C6 - the route makes the MAIN tree and ignores a body root, through
    # pcfolders.ensure_main_tree, which asks guard_write for each folder (its own source is read too).
    pf = io.open(os.path.join(ROOT, "companion", "pcfolders.py"), encoding="utf-8").read()
    emt = pf.split("def ensure_main_tree(", 1)[-1].split("\ndef ", 1)[0] if "def ensure_main_tree(" in pf else ""
    # POSITIVE CONTROL: the block found is the route's own (it names the tree it prepares).
    ok(src.count(marker) == 1 and "main tree" in blk.lower() and len(blk) < 2000,
       "(the route's own block is the one read)", blk[:200])
    ok("pcfolders.ensure_main_tree(srv.cfg" in blk and 'body.get("root")' not in blk
       and "f.mkdir(p)" in emt and "except RealRootRefused" in emt
       and "guard_write(" in pf.split("class RealFs(object)", 1)[-1].split("\nclass ", 1)[0],
       "C0.2: POST /api/library/prepare creates through the guarded pcfolders.ensure_main_tree, never a "
       "body root",
       blk[:200])
    try:
        import shutil
        shutil.rmtree(base, ignore_errors=True)
    except Exception:
        pass


class _RecThread(object):
    """threading.Thread as a recorder: what would have been started, and nothing started."""
    started = []

    def __init__(self, target=None, daemon=None, **kw):
        self.target = target

    def start(self):
        _RecThread.started.append(getattr(self.target, "__name__", "?"))


def t_c02_console_alone():
    """C0.2: a test-mode companion leaves real consoles alone - no autostart, no cheat sync, no
    self-update, no cover push and no copy left in GoldHEN's folder - and each gate is shown to be
    the thing that stops it (the same call with test mode off does it, with nothing real reached)."""
    httpd = type("H", (), {})()
    httpd.cfg = {"consoles": [], "updates": {"self_update": True, "check_every_hours": 6},
                 "companion": {"port": 8710}}
    httpd.fleet = None
    starters = (("start_console_autostart", S.start_console_autostart),
                ("start_cheat_sync_thread", S.start_cheat_sync_thread),
                ("start_self_update_watch", S.start_self_update_watch))
    for test_mode in (True, False):
        del _RecThread.started[:]
        stub(S.threading, "Thread", _RecThread)
        stub(S, "PMS_TEST_MODE", test_mode)
        stub(P, "running_exe", lambda: "C:\\nowhere\\PKG-MUTANT-SHOP.exe")
        try:
            got = dict((name, fn(httpd)) for name, fn in starters)
        finally:
            unstub()
        if test_mode:
            ok(all(v is False for v in got.values()) and not _RecThread.started,
               "C0.2: in test mode autostart, cheat sync and the self-update start nothing",
               repr((got, _RecThread.started)))
        else:
            ok(all(v is True for v in got.values()) and len(_RecThread.started) == 3,
               "...and outside test mode each would start (the gate is what stops it)",
               repr((got, _RecThread.started)))
    # THE COVER PUSH.
    jpeg = b"\xff\xd8\xff" + b"\x00" * 50

    class _Resp(object):
        headers = {"Content-Type": "image/jpeg"}

        def read(self, *a):
            return jpeg

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    class _CovBridge(FakeBridge):
        def installed_titles(self):
            return ["PPSA00001"]

        def fs_mkdir(self, path):
            return True
    for test_mode in (True, False):
        srv = make_server()
        cb = srv.fleet.bridges["ps5"] = _CovBridge(srv.fleet.consoles[0], "PS5")
        srv.fleet.bridges.pop("ps4", None)
        stub(S.urllib.request, "urlopen", lambda *a, **k: _Resp())
        stub(S, "PMS_TEST_MODE", test_mode)
        try:
            n_ = S.seed_console_thumbs(srv, CFG)
        finally:
            unstub()
            P.urllib.request.urlopen = _no_network
        if test_mode:
            ok(n_ == 0 and not cb.writes, "C0.2: in test mode no cover is pushed to a console",
               repr((n_, cb.writes)))
        else:
            ok(n_ >= 1 and cb.writes, "...and outside test mode it would be (the gate stops it)",
               repr((n_, [w[0] for w in cb.writes])))
    # THE COPY IN GOLDHEN'S FOLDER after a hand-over.
    elf = _elf("PKG-MUTANT-SHOP-PS4.elf")
    for test_mode in (True, False):
        left = []
        stub(S, "PS4_PAYLOAD_ELF", elf)
        stub(S.urllib.request, "urlopen", lambda *a, **k: _Resp())
        stub(S, "console_probe", lambda ip, timeout=1.5: {"version": "4.0.0"})
        stub(S, "_ps4_leave_our_copy", lambda *a, **k: left.append(a[0]) or "written")
        stub(S, "PMS_TEST_MODE", test_mode)
        try:
            msg = S.ps4_start_shop("10.250.0.4", bridge=object(), cfg=CFG)
        finally:
            unstub()
            P.urllib.request.urlopen = _no_network
        if test_mode:
            ok(msg and not left, "C0.2: in test mode a hand-over leaves no copy in GoldHEN's folder",
               repr((msg, left)))
        else:
            ok(left == ["10.250.0.4"], "...and outside test mode it would (the gate stops it)",
               repr(left))
    # THE EXE'S OWN UPDATE, BY EVERY ROUTE (v-safety S6): the app's Update press
    # (self_update_once, force) and the Payloads & Homebrews lane (update_own_exe) - not only the
    # background watch - download nothing and replace nothing in test mode, even in a packaged
    # build.
    for test_mode in (True, False):
        calls = []
        kept = dict(S._update_ready)
        stub(S, "PMS_TEST_MODE", test_mode)
        stub(P, "running_exe", lambda: "C:\\nowhere\\PKG-MUTANT-SHOP.exe")
        stub(P, "github_latest", lambda repo, force=False, token=None:
             calls.append("github") or {"tag": "v99.0.0"})
        stub(P, "gh_token", lambda cfg: "")
        stub(P, "update_self", lambda cfg, rel, log=None: calls.append("update_self")
             or (True, "replaced"))
        stub(S, "our_repo", lambda cfg: "a/pkg-mutant-shop")
        stub(S, "schedule_relaunch", lambda *a, **k: calls.append("relaunch") or True)
        try:
            r1 = S.self_update_once({"companion": {"port": 8710}}, force=True, log=lambda m: None)
            r2 = S.update_own_exe({}, {"tag": "v99.0.0"}, log=lambda m: None)
        finally:
            unstub()
            S._update_ready.clear()
            S._update_ready.update(kept)
        if test_mode:
            ok(r1 == (False, S.TEST_NO_SELF_UPDATE) and r2 == (False, S.TEST_NO_SELF_UPDATE)
               and not calls,
               "S6: in test mode the app's Update press and the panel's lane download and replace "
               "nothing, even in a packaged build", repr((r1, r2, calls)))
        else:
            ok(r1[0] is True and r2 == (True, "replaced")
               and calls.count("update_self") == 2 and "github" in calls,
               "...and outside test mode both would (the gate is what stops them)",
               repr((r1, r2, calls)))
    import inspect
    src = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    ok(src.count("payload_engine.update_self(") == 1
       and "payload_engine.update_self(" in inspect.getsource(S.update_own_exe)
       and "update_own_exe(srv.cfg, rel" in src,
       "S6: update_own_exe is the only caller of update_self, and the panel's lane goes through "
       "it", src.count("payload_engine.update_self("))


# ---- O3: a test-mode companion leaves the network, the desktop and unnamed consoles alone ---
_O3_NAMED = "198.51.100.7"      # TEST-NET-2: the console the child's config names; nobody answers
_O3_CHILD = r'''
import json, os, socket, sys, threading, time
seen = {"connect": [], "browser": 0, "tray": 0, "start": 0}
lock = threading.Lock()


def _host(addr):
    try:
        return str(addr[0])
    except Exception:
        return str(addr)


def hook(event, args):
    # RECORD AND REFUSE: every TCP connect is recorded; anything but loopback is refused before a
    # packet leaves - the console the config names included - so even a broken gate reaches nothing.
    if event == "socket.connect":
        if getattr(args[0], "type", None) == socket.SOCK_DGRAM:
            return                      # a UDP connect() sends nothing (lan_ip() learns a route so)
        h = _host(args[1])
        with lock:
            seen["connect"].append(h)
        if h.startswith("127.") or h == "::1":
            return
        raise OSError("o3: refused %s" % h)
    if event == "socket.sendto":
        h = _host(args[1] if len(args) > 1 else "")
        if not (h.startswith("127.") or h == "::1"):
            raise OSError("o3: refused a datagram to %s" % h)
    if event == "webbrowser.open":
        seen["browser"] += 1
        raise OSError("o3: no browser")
    if event in ("subprocess.Popen", "os.startfile", "os.system", "os.spawn", "os.exec"):
        seen["start"] += 1
        raise OSError("o3: no program")


class NoTray(object):
    def find_spec(self, name, path=None, target=None):
        if name == "pystray" or name.startswith("pystray."):
            seen["tray"] += 1
            raise ImportError("o3: no tray")
        return None


sys.addaudithook(hook)
sys.meta_path.insert(0, NoTray())
sys.path.insert(0, sys.argv[1])
import server as S
# THE SAME ADDRESSES ON EVERY PC: a sweep would look through TEST-NET-1, which nobody owns.
S.sweep_bases = lambda: ["192.0.2"]
S.lan_ip = lambda: "192.0.2.50"
S.local_ips = lambda: ["192.0.2.50"]
cfg = S.load_config()
out = {"test": S.PMS_TEST_MODE}


def step(label, fn, settle=0.0):
    with lock:
        del seen["connect"][:]
    b0, t0 = seen["browser"], seen["tray"]
    try:
        r = fn()
    except Exception as e:
        r = "raised %r" % (e,)
    if settle:
        time.sleep(settle)
    with lock:
        c = list(seen["connect"])
    out[label] = {"ret": r if isinstance(r, (bool, list, str, int, type(None))) else repr(r),
                  "connects": sorted(set(c)), "n": len(c),
                  "browser": seen["browser"] - b0, "tray": seen["tray"] - t0}


def peers():
    reg = S.PeerRegistry(cfg)
    reg.scan()
    reg.scan_async(0)
    reg.keepalive()
    time.sleep(1.0)
    return [p.get("url") for p in reg.known()]


def loopback():
    ls = socket.socket()
    ls.bind(("127.0.0.1", 0))
    ls.listen(1)
    c = socket.create_connection(ls.getsockname(), timeout=2)
    c.close()
    ls.close()
    return True


step("discover", lambda: S.discover_ps5(cfg))
step("peers", peers)
step("tracker", lambda: S.track_consoles(cfg, None, scan=True))
step("ui", lambda: S.open_ui("http://127.0.0.1:9/"))
step("tray", lambda: S.run_tray(9))
step("loopback", loopback)
# THE GATE IS WHAT STOPS IT: the same calls with test mode off (every packet still refused above).
S.PMS_TEST_MODE = False
step("discover_off", lambda: S.discover_ps5(cfg))
step("peers_off", lambda: S.discover_peers(cfg))
step("ui_off", lambda: S.open_ui("http://127.0.0.1:9/"))
step("tray_off", lambda: S.run_tray(9))
S.PMS_TEST_MODE = True
print("O3:" + json.dumps(out))
sys.stdout.flush()
os._exit(0)
'''


def t_o3_test_mode_alone():
    """A companion in test mode sweeps no network - no console sweep
    (discover_ps5: at start, in the tracker, /api/discover), no peer sweep (PeerRegistry's scan,
    scan_async, keepalive) - while the console its own config names is still asked and loopback
    still works; and it opens no browser window and starts no tray icon. Proven in a child process
    under a recording audit hook that refuses every non-loopback packet (so a broken gate reaches
    nothing), with the same calls outside test mode as the control that the gates are what stop
    them. main()'s wiring and the route's words are read from the source."""
    import subprocess
    import inspect
    base = tempfile.mkdtemp(prefix="pms-o3-")
    cfgp = os.path.join(base, "config.json")
    with io.open(cfgp, "w", encoding="utf-8") as f:
        # (ps5_ip too: reconcile_consoles keeps a PS5 entry only when the address field agrees)
        f.write(json.dumps({"consoles": [{"id": "ps5", "name": "PS5", "ip": _O3_NAMED,
                                          "platform": "ps5"}], "ps5_ip": _O3_NAMED,
                            "library": {"local_paths": []}, "companion": {"port": 8710}}))
    env = dict((k, v) for k, v in os.environ.items()
               if not k.upper().startswith("PMS_") and not k.lower().endswith("_proxy"))
    # no_proxy=* : urllib connects to the address itself, never to a proxy this PC may name.
    env.update(PMS_TEST_MODE="1", PMS_CONFIG=cfgp, no_proxy="*")
    cp = subprocess.run([sys.executable, "-B", "-c", _O3_CHILD, os.path.join(ROOT, "companion")],
                        env=env, cwd=base, capture_output=True, text=True, encoding="utf-8",
                        errors="replace", timeout=300)
    d = {}
    for ln in (cp.stdout or "").splitlines():
        if ln.startswith("O3:"):
            d = json.loads(ln[3:])
    ok(d.get("test") is True, "O3: the child is a test-mode companion",
       (cp.stderr or cp.stdout or "")[-600:])
    g = lambda k: d.get(k) or {}                                                # noqa: E731
    ok(g("discover").get("ret") == [] and g("discover").get("n") == 0,
       "O3: in test mode discover_ps5 sweeps nothing and finds nothing", g("discover"))
    ok(g("peers").get("ret") == [] and g("peers").get("n") == 0,
       "O3: in test mode the peer registry's scan, scan_async and keepalive sweep nothing",
       g("peers"))
    ok(g("tracker").get("connects") == [_O3_NAMED],
       "O3: the console tracker asks the console its config names - and no other address",
       g("tracker"))
    ok(g("ui").get("ret") is False and g("ui").get("browser") == 0,
       "O3: in test mode no browser window is opened", g("ui"))
    ok(g("tray").get("ret") is False and g("tray").get("tray") == 0,
       "O3: in test mode no tray icon is started (pystray is not even imported)", g("tray"))
    ok(g("loopback").get("ret") is True and g("loopback").get("connects") == ["127.0.0.1"],
       "O3: loopback stays reachable, and the hook sees every connect (control)", g("loopback"))
    ok(g("discover_off").get("n", 0) > 200 and g("peers_off").get("n", 0) > 200
       and all(str(h).startswith("192.0.2.") for h in g("discover_off").get("connects") or ["?"])
       and g("ui_off").get("browser") == 1 and g("tray_off").get("tray") == 1,
       "O3: ...and outside test mode the same calls sweep, open a window and import the tray "
       "(the gates are what stop them; every packet was refused)",
       dict((k, {"n": g(k).get("n"), "b": g(k).get("browser"), "t": g(k).get("tray")})
            for k in ("discover_off", "peers_off", "ui_off", "tray_off")))
    # main()'S WIRING: the window and the tray go through the gated functions only.
    src = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    m = inspect.getsource(S.main)
    ok("webbrowser" not in m and m.count("open_ui(") == 2 and "run_tray(port)" in m
       and src.count("webbrowser.open(") == 1
       and "webbrowser.open(url)" in inspect.getsource(S.open_ui)
       and "open_ui(" in inspect.getsource(S.run_tray),
       "O3: main() and the tray open a window only through open_ui, the one webbrowser.open",
       (m.count("open_ui("), src.count("webbrowser.open(")))
    marker = 'if path == "/api/discover":'
    blk = src.split(marker, 1)[-1].split("if path == ", 1)[0] if marker in src else ""
    ok(src.count(marker) == 1 and "discover_ps5(srv.cfg)" in blk and "PMS_TEST_MODE" in blk
       and '"test_mode": True' in blk and len(blk) < 1500,
       "O3: /api/discover says why a test run found nothing", blk[:200])
    try:
        import shutil
        shutil.rmtree(base, ignore_errors=True)
    except Exception:
        pass


def t_c02_copy_root():
    """C0 level 2 (v-safety S4): a game copied from another PC lands in library.root, else
    LIBRARY_ROOT - and in test mode never in a real folder the test's config does not name (its own
    temporary folder instead); Queue._run_pc_copy asks guard_write before it makes a folder, and the
    three lanes that choose the destination all ask copy_root."""
    base = tempfile.mkdtemp(prefix="pms-copyroot-")
    # A STRING ONLY: copy_root opens and creates nothing, and LIBRARY_ROOT is what it would be on a
    # PC that runs a test without a fake drive.
    # REWRITTEN 4.0.0: CONTRACT C6 - copy_root is gone; every lane asks pcfolders.copy_dest, which
    # lands in <games root>\\PS4|PS5 of the main root (a temporary folder in a test, unless the
    # config names library.main_root). Outside a test the main root is the main drive's Mutant Shop
    # - pinned by test_pc_folders; here the test-mode gate and the call sites.
    r_test = S.pcfolders.copy_dest({}, "PS4")
    r_named = S.pcfolders.copy_dest({"library": {"main_root": base}}, "ps5")
    tdir = os.path.normcase(os.path.abspath(S.pcfolders._test_dir())) + os.sep
    ok(S.pcfolders.real_root_of(r_test) == ""
       and os.path.normcase(os.path.abspath(r_test)).startswith(tdir)
       and r_test.endswith(os.path.join("Games", "PS4")),
       "S4: in test mode a copy from another PC never lands in the real games folder - the test's "
       "own temporary folder instead", r_test)
    ok(r_named == os.path.join(base, "Games", "PS5"),
       "S4: ...a library.main_root the config names is kept (<it>\\Games\\PS5)", r_named)
    src = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    ok(src.count("pcfolders.copy_dest(") == 4 and "copy_root(" not in src
       and 'get("root") or LIBRARY_ROOT' not in src,
       "S4: the pc-copy, peer-mount and transfer lanes all choose their destination by "
       "pcfolders.copy_dest (no copy_root left)",
       (src.count("pcfolders.copy_dest("), src.count("copy_root(")))
    # THE COPY ITSELF ASKS FIRST: a destination the stand-in guard treats as real is not made.
    real = os.path.join(base, "RealLib")
    other = os.path.join(base, "TempLib")
    srv = make_server()
    q = srv.queue
    t1 = {"id": "c1", "url": "http://127.0.0.1:9/library/x.pkg", "dest": os.path.join(real, "PS4"),
          "file": "x.pkg", "cancel": False, "state": "claimed", "console": ""}
    t2 = dict(t1, id="c2", dest=os.path.join(other, "PS4"))
    stub(S.pcfolders, "guard_write", _refusing(real))
    stub(S, "_real_print", lambda *a, **k: None)
    try:
        q._run_pc_copy(t1)
        q._run_pc_copy(t2)
    finally:
        unstub()
    ok(t1.get("state") == "error" and "Nothing was copied" in str(t1.get("msg"))
       and not os.path.exists(real) and "Mutant" not in str(t1.get("msg")),
       "S4: Queue._run_pc_copy asks guard_write first - a refused destination is not made, and "
       "the row says so without a path", repr(t1)[:300])
    ok(os.path.isdir(os.path.join(other, "PS4")) and t2.get("state") == "error"
       and "Nothing was copied" not in str(t2.get("msg")),
       "...while a folder the guard allows is made as before (the network stand-in then stops "
       "the copy)", repr(t2)[:300])
    try:
        import shutil
        shutil.rmtree(base, ignore_errors=True)
    except Exception:
        pass


def t_r6_voice():
    """R6 (v-gates V13): server.py's comments speak in the public voice - no more "the owner" /
    "owner's" than 3.99.5 had (100; 4.0.0's own comments add none; 4.0.4's rewording left 92). A ratchet: it may
    only fall."""
    import re
    src = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    n_ = len(re.findall(r"\bthe owner\b|\bowner's\b", src, re.I))
    ok(n_ <= 92, "R6: server.py adds no 'the owner' voice beyond 3.99.5's", n_)


def t_c02_boot_lines():
    """C0.1/H13: the boot log says what kind of process this is - "test mode: off", "real writes:
    allowed", "system drive: C:" for the installed app - and that a leftover PMS_SYSTEM_DRIVE is
    ignored outside test mode; main() says it first."""
    ok(S.boot_mode_lines(False, True, "C:\\", "") ==
       ["[boot] test mode: off | real writes: allowed | system drive: C:"],
       "H13: the installed app's boot line", S.boot_mode_lines(False, True, "C:\\", ""))
    ok(S.boot_mode_lines(True, False, "C:\\Temp\\fakeC\\", "C:\\Temp\\fakeC") ==
       ["[boot] test mode: on | real writes: refused | system drive: C:\\Temp\\fakeC"],
       "...a test's, on its fake drive, with nothing ignored",
       S.boot_mode_lines(True, False, "C:\\Temp\\fakeC\\", "C:\\Temp\\fakeC"))
    two = S.boot_mode_lines(False, True, "C:\\", "D:\\x")
    ok(len(two) == 2 and "PMS_SYSTEM_DRIVE is set and ignored" in two[1],
       "...and outside test mode a PMS_SYSTEM_DRIVE is said to be ignored", two)
    import inspect
    m = inspect.getsource(S.main)
    i_log, i_line, i_cfg = (m.find("_log_open()"), m.find("boot_mode_lines(pcfolders.test_mode()"),
                            m.find("load_config()"))
    ok(0 <= i_log < i_line < i_cfg and "pcfolders.real_writes_allowed()" in m
       and "pcfolders.system_drive()" in m,
       "H13: main() writes the line right after opening the log, before anything else",
       (i_log, i_line, i_cfg))


# =================================================================================================
# 4.0.0 (CONTRACT D3-D7, E7.6, E7.7, E7.11, E7.12, F2, F6, H.5): one press finishes an Update on the PC lane.
# =================================================================================================
CAPS = {"pldmgr_self": 1, "pldmgr_handover": 0, "handover": 1, "run_once": 1, "defer": 1, "project": 1}


class Ps5Says(object):
    """A 4.0.0 PS5's routes, answered from this file: every request is recorded as (path, post). `apply` is
    the answer to a restart asked of its apply, `once` to run-once, `rows` its deferred table, `health` the
    build that answers; a pack's answers are `pack`, one after the other."""

    def __init__(self, apply=None, once=None, rows=None, health=None, pack=None, rid=None, place=None, load=None):
        self.calls, self.apply, self.once, self.load = [], apply, once, load
        self.rows, self.health = rows if rows is not None else [], health or {"version": "4.0.0", "built": "b0"}
        self.pack, self.rid, self.place = list(pack or []), rid, place

    def asked(self, start, **q):
        """The requests to `start`, each with the query values named in q."""
        out = []
        for p, post in self.calls:
            if not p.startswith(start):
                continue
            qs = dict(x.split("=", 1) for x in p.partition("?")[2].split("&") if "=" in x)
            if all(qs.get(k) == v for k, v in q.items()):
                out.append((qs, post))
        return out

    def __call__(self, ip, path, post=False, timeout=8):
        self.calls.append((path, post))
        if path.startswith("/api/payloads/apply") and "action=pack" in path:
            return 200, (self.pack.pop(0) if self.pack else None)
        if path.startswith("/api/payloads/apply") and self.place is not None:
            return (200 if self.place.get("ok") else 409), dict(self.place)
        if path.startswith("/api/payloads/apply"):
            j = {"ok": True, "staged": "/data/pldmgr/payloads/local/x/x.elf", "restart": "skipped", "rid": 0,
                 "why": "", "running": True, "steps": [{"k": "note", "state": "done"},
                                                       {"k": "stage", "state": "done"}]}
            if "restart=1" in path and self.apply:
                j.update(self.apply)
            return 200, j
        if path.startswith("/api/payloads/run-once"):
            return (200 if (self.once or {}).get("ok") else 409), self.once
        if path.startswith("/api/payloads/load") and self.load is not None:
            return (200 if self.load.get("ok") else 409), dict(self.load)
        if path.startswith("/api/payloads/deferred"):
            return 200, {"ok": True, "rows": [dict(r) for r in self.rows]}
        if path.startswith("/api/payloads/restarted"):
            return 200, dict(self.rid or {"state": "done", "why": "", "msg": ""}, ok=True, id=3)
        if path.startswith("/api/health"):
            return 200, dict(self.health)
        if path.startswith("/api/move/status") and getattr(self, "move", None) is not None:
            return 200, dict(self.move)
        return 404, None


DEFERRED = {"restart": "deferred", "deferred": True, "why": "game-running"}


def ps5_runs(stem, sha, game="", caps=CAPS, busy=0, ran="bb" * 32, boot=1792888611, live=True, **top):
    """A PS5 that holds and (with `live`) runs `stem` from its slot: the slot's bytes are `sha`, the running
    ones `ran` - so a new slot copy is pending."""
    st = {"live_asked": [stem],
          "have": [{"n": stem + ".elf", "s": 9, "m": 1, "sha": sha, "rv": "", "vf": "", "ns": sha, "by": "pc"}],
          "pm": [{"n": stem, "slot": stem, "f": stem + ".elf", "layout": 2, "primary": True, "s": 9, "m": 1,
                  "sha": sha, "rv": "", "vf": ""}]}
    if live:
        st.update(live=[stem + ".elf"], live_x=[{"n": stem, "pid": 104}],
                  ran=[{"n": stem, "sha": ran, "rv": "old", "path": "/x", "at": 1, "boot": boot, "up": 1,
                        "now": True, "by": "autoload"}])
    a = api2_answer("PS5", "cid5", st, game=game, busy=busy, boot=boot, **top)
    if caps is not None:
        a.update(caps=dict(caps), shop_version="4.0.0")
    return a


def on_ps5(answer, says, items, src, fn, body, srv=None, extra=None, bridge=None):
    """One request of the PC's, against a stand-in PS5: (answer, server, stand-in)."""
    srv = srv or make_server()
    if bridge is not None:
        srv.fleet.bridges["ps5"] = bridge(srv.fleet.consoles[0], "PS5")
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = answer
    stub(P, "console_state", fake_console_state)
    stub(P, "console_json", says)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue(items))
    stub(P, "local_path", lambda cfg, it: src if not isinstance(src, dict) else src.get(it.get("id")))
    stub(P, "known_versions", lambda root=None: {})
    stub(P.time, "sleep", lambda s: None)
    for k, v in (extra or {}).items():
        stub(P, k, v)
    try:
        d = getattr(S._DetachedHandler(srv), fn)(*(body if isinstance(body, tuple) else (dict(body),)))
        return (d[0] if isinstance(d, tuple) else d), srv, says
    finally:
        unstub()


def pend(srv):
    return list(S.pl_pending(srv).values())


def step_of(d, k):
    return next((s for s in (d.get("steps") or []) if s.get("k") == k), {})


def t_defer_restart():
    """D3/D6: a running payload that a game, the console's own work or another restart holds back is left to
    the CONSOLE (one marked apply with restart=1&defer=1, never with pc_busy) and the row says it waits -
    nothing handed back as a press; held by THIS PC's own transfer it stays here as a pending action and the
    console is never asked to wait for it. A console without caps.defer keeps 3.99.5's
    sentence."""
    elf = _elf("shadowmountplus-d.elf", b"\x15" * 900)
    esha = P.sha256(elf)
    smp = dict(SMP, sha256=esha)
    up = {"id": "shadowmountplus", "platform": "PS5", "console": "ps5", "tag": "1.7beta7", "sha": esha,
          "mode": "update", "from": "updates"}
    wait_game = ("Waits for the game to close, then restarts the payload (if the console restarts first, "
                 "this is forgotten)")
    for label, slot, stage in (("an Update's own delivery", "ec" * 32, "1"), ("the restart-only step", esha, "0")):
        d, srv, says = on_ps5(ps5_runs("shadowmountplus", slot, game="PPSA01234"), Ps5Says(apply=DEFERRED),
                              [smp], elf, "_payloads_deliver", up)
        ap = says.asked("/api/payloads/apply")
        rs, act = step_of(d, "restart"), pend(srv)
        ok(len(ap) == 1 and ap[0][1] is True and ap[0][0].get("restart") == "1" and ap[0][0].get("defer") == "1"
           and ap[0][0].get("stage") == stage and "pc_busy" not in ap[0][0],
           "D6: on %s a game hands the restart to the console in one marked apply (defer=1, no pc_busy)" % label,
           repr(says.calls))
        ok(rs.get("state") == "queued" and rs.get("why") == "game-running" and rs.get("msg") == wait_game
           and rs.get("say") == "phb_upd_waits_game" and (rs.get("args") or {}).get("action_key")
           == "phb_act_restarts" and d.get("next") == "" and d.get("outcome") == "delivered"
           and d.get("waits") == "game-running" and d.get("ok") is True,
           "...the row's step says it waits for the game and then restarts it - nothing left to press (%s)"
           % label, repr(d)[:500])
        ok([(a["kind"], a.get("act"), a["stem"]) for a in act] == [("watch", "restart", "shadowmountplus")],
           "...and this PC follows the console's own row (%s)" % label, repr(act))
    # NOT A 4.0.0 CONSOLE: 3.99.5's sentence, no defer, nothing kept here.
    d, srv, says = on_ps5(ps5_runs("shadowmountplus", "ec" * 32, game="PPSA01234", caps=None), Ps5Says(),
                          [smp], elf, "_payloads_deliver", up)
    ok(not says.asked("/api/payloads/apply", defer="1") and not says.asked("/api/payloads/apply", restart="1")
       and step_of(d, "restart").get("msg") == "A game is running" and d.get("next") == "after-game"
       and not pend(srv), "...while a console without caps.defer is asked for nothing it cannot do",
       repr((says.calls, d.get("next")))[:500])
    # ANOTHER RESTART HOLDS THE LANE, or a console too full to keep a row.
    d, srv, says = on_ps5(ps5_runs("shadowmountplus", "ec" * 32), Ps5Says(apply=dict(DEFERRED, why="busy")),
                          [smp], elf, "_payloads_deliver", up)
    ok(step_of(d, "restart").get("msg", "").startswith("Waits for another restart to finish, then restarts the payload")
       and step_of(d, "restart").get("state") == "queued" and d.get("next") == "",
       "D6: a restart that meets another one waits for it too - defer=1 goes on every Update's restart",
       repr(step_of(d, "restart")))
    d, srv, says = on_ps5(ps5_runs("shadowmountplus", "ec" * 32, game="PPSA01234"),
                          Ps5Says(apply={"restart": "skipped", "deferred": False, "why": "game-running"}),
                          [smp], elf, "_payloads_deliver", up)
    ok(step_of(d, "restart").get("state") == "skipped" and d.get("next") == "after-game" and not pend(srv),
       "...and one the console could not keep says close the game first, as before", repr(d)[:300])
    # STARTED AT ONCE: one request, its worker followed.
    d, srv, says = on_ps5(ps5_runs("shadowmountplus", "ec" * 32),
                          Ps5Says(apply={"restart": "started", "rid": 3}), [smp], elf, "_payloads_deliver", up)
    ok(len(says.asked("/api/payloads/apply")) == 1 and d.get("outcome") == "running" and not pend(srv)
       and step_of(d, "restart").get("state") == "done",
       "D3: with nothing in the way the same one request restarts it now", repr(d)[:300])
    # THIS PC'S OWN TRANSFER HOLDS ftpsrv (H1): never handed over, never with defer.
    ftp_elf = _elf("ftpsrv-d.elf", b"\x16" * 700)
    ftp = dict(FTP5, sha256=P.sha256(ftp_elf))
    upf = {"id": "ftpsrv", "platform": "PS5", "console": "ps5", "tag": "1.17", "sha": P.sha256(ftp_elf),
           "mode": "update"}
    for label, slot in (("an Update's own delivery", "ec" * 32), ("the restart-only step", P.sha256(ftp_elf))):
        srv = make_server()
        srv.queue.add({"name": "game", "kind": "base", "lane": "install", "console": "ps5"})
        srv.queue.tasks["job-1"]["state"] = "transferring"
        d, srv, says = on_ps5(ps5_runs("ftpsrv", slot), Ps5Says(apply=DEFERRED), [ftp], ftp_elf,
                              "_payloads_deliver", upf, srv=srv)
        ok(not says.asked("/api/payloads/apply", defer="1") and not says.asked("/api/payloads/apply", restart="1")
           and [a["kind"] for a in pend(srv)] == ["restart"] and step_of(d, "restart").get("state") == "queued"
           and step_of(d, "restart").get("why") == "pc-busy" and d.get("next") == ""
           and step_of(d, "restart").get("msg") == "Waits for the transfer to finish, then restarts the payload",
           "H1: ftpsrv held by this PC's own transfer is never left to the console - this PC restarts it "
           "when that has finished (%s)" % label, repr((says.calls, d.get("steps"), pend(srv)))[:600])
    # ...but a game that holds ShadowMountPlus while this PC pushes to that console is the console's to wait for:
    # no transfer holds anything but ftpsrv, so the request names none.
    srv = make_server()
    srv.queue.add({"name": "game", "kind": "base", "lane": "install", "console": "ps5"})
    srv.queue.tasks["job-1"]["state"] = "transferring"
    d, srv, says = on_ps5(ps5_runs("shadowmountplus", "ec" * 32, game="PPSA01234"), Ps5Says(apply=DEFERRED),
                          [smp], elf, "_payloads_deliver", up, srv=srv)
    ok(len(says.asked("/api/payloads/apply", defer="1")) == 1 and not says.asked("/api/payloads/apply", pc_busy="1")
       and step_of(d, "restart").get("state") == "queued",
       "...while a game holding ShadowMountPlus is handed over even during this PC's own transfer",
       repr(says.calls))
    # THE CONSOLE'S OWN DOWNLOAD holds ftpsrv: that one it can see the end of.
    d, srv, says = on_ps5(ps5_runs("ftpsrv", "ec" * 32, busy=1),
                          Ps5Says(apply=dict(DEFERRED, why="transfer-running")), [ftp], ftp_elf,
                          "_payloads_deliver", upf)
    ok(len(says.asked("/api/payloads/apply", defer="1")) == 1
       and step_of(d, "restart").get("msg", "").startswith(
           "Waits for the transfer to finish, then restarts the payload"),
       "...and the console's own transfer is the console's to wait for", repr(d.get("steps")))
    # A PAYLOAD THAT DOES NOT RUN, AND THE JAILBREAK LAYER, NEVER GET ONE.
    d, srv, says = on_ps5(ps5_runs("shadowmountplus", "ec" * 32, live=False), Ps5Says(apply=DEFERRED), [smp], elf,
                          "_payloads_deliver", up)
    ok(not says.asked("/api/payloads/apply", restart="1") and not pend(srv) and d.get("outcome") == "staged",
       "D3: a stopped payload is never started, now or later", repr(says.calls))
    hen = dict(SMP, id="onionhen", file="onionhen.elf", title="OnionHEN", layer="jailbreak", game_guard=False)
    d, srv, says = on_ps5(ps5_runs("onionhen", "ec" * 32, game="PPSA01234"), Ps5Says(apply=DEFERRED), [hen], elf,
                          "_payloads_deliver", dict(up, id="onionhen"))
    ok(not says.asked("/api/payloads/apply", restart="1") and not says.asked("/api/payloads/apply", defer="1")
       and not pend(srv), "...and a jailbreak-layer payload never gets a deferred restart", repr(says.calls))


def t_press_waits_too():
    """D3/D6: the drawer's and the tile's Restart press under a game, and a tile's Send of a running payload, end
    in the same one press - the console waits for the game."""
    elf = _elf("shadowmountplus-p.elf", b"\x17" * 800)
    esha = P.sha256(elf)
    smp = dict(SMP, sha256=esha)
    press = {"id": "shadowmountplus", "platform": "PS5", "console": "ps5", "confirm": 1}
    d, srv, says = on_ps5(ps5_runs("shadowmountplus", esha, game="PPSA01234"), Ps5Says(apply=DEFERRED), [smp], elf,
                          "_payloads_restart", press)
    ap = says.asked("/api/payloads/apply")
    ok(d.get("ok") is True and d.get("deferred") is True and len(ap) == 1 and ap[0][0].get("explicit") == "1"
       and ap[0][0].get("defer") == "1" and ap[0][0].get("stage") == "0"
       and d.get("message", "").startswith("ShadowMountPlus: Waits for the game to close, then restarts the payload")
       and [a["kind"] for a in pend(srv)] == ["watch"],
       "D6: a Restart press under a game is left to the console - not 'close the game, then press it again'",
       repr((d, says.calls))[:500])
    # REWRITTEN 4.0.0: an older console, which waits for nothing itself, was refused. This PC waits for it.
    d, srv, says = on_ps5(ps5_runs("shadowmountplus", esha, game="PPSA01234", caps=None), Ps5Says(), [smp], elf,
                          "_payloads_restart", press)
    ok(d.get("ok") is True and d.get("waits") == "game-running" and not says.calls
       and [(a["kind"], a.get("again"), a.get("explicit")) for a in pend(srv)] == [("restart", 1, 1)],
       "...and for an older console this PC waits, with nothing sent before the game has closed",
       repr((d, says.calls, pend(srv)))[:300])
    d, srv, says = on_ps5(ps5_runs("shadowmountplus", "ec" * 32, game="PPSA01234"), Ps5Says(apply=DEFERRED), [smp],
                          elf, "_payloads_act", ("send", dict(press)))
    ok(d.get("ok") is True and len(says.asked("/api/payloads/apply", stage="1", restart="0")) == 1
       and len(says.asked("/api/payloads/apply", stage="0", restart="1", defer="1")) == 1
       and d.get("message", "").startswith(
           "Sent ShadowMountPlus. Waits for the game to close, then restarts the payload"),
       "D6: a tile's Send of a running payload under a game restarts it when the game closes",
       repr((d, says.calls))[:600])


KRAKEN = {"id": "kraken-mount", "kind": "payload", "platform": "PS5", "file": "kraken-mount.elf", "asset": "kraken-mount",
          "title": "Kraken Mount", "have": True, "shape": "elf", "version": "v0.4.4", "version_from": "release",
          "on_update": "stage", "game_guard": True, "port": 8097, "repo": "a/kraken"}
VIP = dict(KRAKEN, id="vi-patch", file="vi-patch.elf", asset="vi-patch", title="VI-Patch", port=0, repo="a/vi",
           game={"name": "Grand Theft Auto VI", "title_ids": ["PPSA38500"], "when": "before", "does": ["fps"]})


def t_restart_of_a_staged_one():
    """D3, D6: the Restart press of a payload an Update only stages. Held back by a game it waits HERE: the console's own
    waiting row acts by the Update rule, which never restarts it, so one left to it would never be done. And a
    game's payload is restarted by its own tile alone - the drawer's press, or any other, is told when to send it
    and nothing is sent."""
    elf = _elf("kraken-mount.elf", b"\x18" * 800)
    sha = P.sha256(elf)

    def press(it, stem, game, **body):
        says = Ps5Says(apply=DEFERRED if game else {"restart": "started", "rid": 3}, load={"ok": True})
        d, srv, _s = on_ps5(ps5_runs(stem, sha, game=game), says, [dict(it, sha256=sha)], elf, "_payloads_restart",
                            dict({"id": it["id"], "platform": "PS5", "console": "ps5", "confirm": 1}, **body))
        return d, says, srv
    d, says, srv = press(KRAKEN, "kraken-mount", "PPSA01234", **{"from": "tile"})
    # REWRITTEN 4.0.0: this was refused ("close it, then restart Kraken Mount from its tile"). One press is enough: it is
    # this PC that does it when the game has closed - never the console, which would not.
    ok(d.get("ok") is True and d.get("waits") == "game-running" and d.get("next") == "" and not says.calls
       and [(a["kind"], a.get("again"), a.get("item")) for a in pend(srv)] == [("restart", 1, "kraken-mount")]
       and d.get("message") == "Kraken Mount: Waits for the game to close, then restarts the payload.",
       "D6: a Restart of Kraken Mount under a game waits here - the console would never do it later", repr((d, says.calls))[:500])
    # REWRITTEN 4.0.0: ...and with none it is started again and ends its own running copy: no restart finds its process.
    d, says, srv = press(KRAKEN, "kraken-mount", "", **{"from": "tile"})
    ok(d.get("ok") is True and not says.asked("/api/payloads/apply") and len(says.asked("/api/payloads/load", name="kraken-mount.elf")) == 1,
       "...with no game its tile starts it again now, by one load", repr((d, says.calls))[:400])
    for game in ("", "PPSA38500"):
        for body in ({}, {"from": "updates"}):
            d, says, srv = press(VIP, "vi-patch", game, **body)
            ok(d.get("ok") is False and d.get("why") == "game-item" and not says.calls and not pend(srv) and d.get("next") == ""
               and d.get("message") == "VI-Patch: Ready - send it before you start the game."
               and d.get("say") == "phb_upd_game_before",
               "D3: a game's payload is not restarted but by its own tile (%s, %s)" % (game or "no game", body or "an older page"),
               repr((d, says.calls))[:400])
    d, says, srv = press(VIP, "vi-patch", "", **{"from": "tile"})
    ok(d.get("ok") is True and len(says.asked("/api/payloads/apply", restart="1", explicit="1")) == 1,
       "...and its tile's own two presses still do it", repr((d, says.calls))[:400])


WKI = {"id": "webkit-autoloader-installer", "kind": "payload", "platform": "PS5",
       "file": "webkit-autoloader-installer_v0.8.4.elf", "asset": "webkit-autoloader-installer",
       "title": "WebKit autoloader installer", "have": True, "shape": "elf", "version": "0.8.4",
       "version_from": "content", "on_update": "run-once", "port": 0, "repo": "a/wk"}


def t_run_once():
    """D6/AR21: an Update of an installer stages it and runs it ONCE through the console's own marked route with
    the staged sha; a Get only stages; a console that cannot is not asked; held back, the console does it
    later; a copy already there is never run again."""
    elf = _elf("wk.elf", b"\x18" * 600)
    esha = P.sha256(elf)
    wk = dict(WKI, sha256=esha)
    stem = "webkit-autoloader-installer"
    up = {"id": stem, "platform": "PS5", "console": "ps5", "tag": "v0.8.4", "sha": esha, "mode": "update"}
    d, srv, says = on_ps5(ps5_runs(stem, "ec" * 32, live=False), Ps5Says(once={"ok": True, "ran": True}), [wk], elf,
                          "_payloads_deliver", up)
    o = says.asked("/api/payloads/run-once")
    names = [c[0].partition("?")[0] for c in says.calls]
    ok(o == [({"stem": stem, "sha": esha}, True)] and names.index("/api/payloads/apply")
       < names.index("/api/payloads/run-once") and not says.asked("/api/payloads/apply", restart="1"),
       "D6: an Update of an installer stages it, then runs it once (POST run-once with its stem and sha)",
       repr(says.calls))
    ok(step_of(d, "run").get("state") == "done" and step_of(d, "run").get("msg") == "Ran once to finish the update"
       and step_of(d, "run").get("say") == "phb_upd_ran_once" and d.get("outcome") == "delivered"
       and d.get("next") == "" and d.get("ok"), "...and the row says it ran once - not that it is running",
       repr(d)[:400])
    # A GET, AND A COPY THAT IS ALREADY THERE: nothing is run.
    d, srv, says = on_ps5(ps5_runs(stem, "ec" * 32, live=False), Ps5Says(once={"ok": True, "ran": True}), [wk], elf,
                          "_payloads_deliver", dict(up, mode="get"))
    ok(not says.asked("/api/payloads/run-once") and d.get("outcome") == "staged",
       "AR20: a Get of an installer only puts it there", repr(says.calls))
    d, srv, says = on_ps5(ps5_runs(stem, esha, live=False), Ps5Says(once={"ok": True, "ran": True}), [wk], elf,
                          "_payloads_deliver", up)
    ok(not says.asked("/api/payloads/run-once") and d.get("outcome") == "current",
       "...and an Update that finds these bytes there already does not run them again", repr(says.calls))
    # A CONSOLE WHOSE SHOP CANNOT: its tile starts it, said, and nothing is asked.
    d, srv, says = on_ps5(ps5_runs(stem, "ec" * 32, live=False, caps=dict(CAPS, run_once=0)), Ps5Says(), [wk], elf,
                          "_payloads_deliver", up)
    ok(not says.asked("/api/payloads/run-once") and step_of(d, "run").get("say") == "phb_upd_ready_tile"
       and d.get("outcome") == "staged" and (d.get("ready") or {}).get("say") == "phb_upd_ready_tile",
       "D6: a console without caps.run_once is not asked - 'Ready - start it from its tile when you want it'",
       repr(d)[:400])
    # A GAME RUNS: the console runs it later, and this PC follows it.
    d, srv, says = on_ps5(ps5_runs(stem, "ec" * 32, live=False, game="PPSA01234"),
                          Ps5Says(once={"ok": False, "error": "deferred", "deferred": True, "why": "game-running",
                                        "detail": "It runs once when no game is running."}), [wk], elf,
                          "_payloads_deliver", up)
    ok(step_of(d, "run").get("state") == "queued" and step_of(d, "run").get("msg") ==
       "Waits for the game to close, then runs the installer once (if the console restarts first, this is "
       "forgotten)"
       and d.get("next") == "" and [(a["kind"], a["act"], a["sha"]) for a in pend(srv)]
       == [("watch", "run-once", esha)],
       "D6: held back by a game it is the console's to run later", repr((d.get("steps"), pend(srv)))[:400])
    # IT COULD NOT: an error step with the console's own words, and the row does not read "ran".
    d, srv, says = on_ps5(ps5_runs(stem, "ec" * 32, live=False),
                          Ps5Says(once={"ok": False, "error": "load_refused",
                                        "detail": "Payload Manager did not start it - start it from its tile."}),
                          [wk], elf, "_payloads_deliver", up)
    ok(step_of(d, "run").get("state") == "error" and step_of(d, "run").get("msg")
       == "Payload Manager did not start it - start it from its tile." and d.get("outcome") == "staged",
       "...and one the console could not run says so in its own words", repr(d.get("steps")))


PLD = {"id": "pldmgr", "kind": "payload", "platform": "PS5", "file": "pldmgr_v0.6.5.elf", "asset": "pldmgr",
       "title": "Payload Manager", "have": True, "shape": "elf", "version": "0.6.5", "version_from": "file",
       "on_update": "self-update", "port": 8084, "same_size": True, "repo": "itsPLK/ps5-payload-manager"}


def t_pldmgr_update():
    """D4: Payload Manager's update goes into this app's own folder and through the console's apply - never into a
    slot, never loaded through itself - and what came of it is read through the rid; a console that cannot
    place it gets nothing at all; its refusals are final answers, said."""
    elf = _elf("pldmgr_v0.6.5.elf", b"\x19" * 900)
    esha = P.sha256(elf)
    it = dict(PLD, sha256=esha)
    up = {"id": "pldmgr", "platform": "PS5", "console": "ps5", "tag": "v0.6.5", "sha": esha, "mode": "update",
          "from": "updates"}
    ans = ps5_runs("pldmgr", "ec" * 32, pm_self={"running": "0.6.3", "pending": ""})
    placed = {"ok": True, "staged": "/data/pldmgr/payloads/pldmgr/pldmgr_v0.6.5.elf", "placed": True, "same": False,
              "rid": 9, "handover": "pending", "pldmgr_ver": "0.6.5", "restart": "skipped", "why": "",
              "steps": [{"k": "note", "state": "done"}, {"k": "stage", "state": "done"}]}
    boot = {"state": "done", "why": "", "handover": "next-boot", "msg": "Payload Manager 0.6.5 starts at the next boot"}
    d, srv, says = on_ps5(ans, Ps5Says(place=placed, rid=boot), [it], elf, "_payloads_deliver", up,
                          bridge=FakeBridge2)
    b = srv.fleet.bridges["ps5"]
    ap = says.asked("/api/payloads/apply")
    ok([w[0] for w in b.writes] == ["/data/pkg-mutant-shop/payloads/pldmgr.elf"] and len(ap) == 1
       and ap[0][1] is True and ap[0][0].get("name") == "pldmgr.elf" and "pm" not in ap[0][0]
       and ap[0][0].get("sha") == esha and ap[0][0].get("restart") == "0" and not b.pm.loaded,
       "D4.1: the PC writes this app's own copy, and the console's apply places it - no slot, no load",
       repr((b.writes, says.calls)))
    ok(d.get("outcome") == "staged" and d.get("staged_how") == "boot" and d.get("next") == ""
       and step_of(d, "restart").get("say") == "phb_upd_next_boot"
       and step_of(d, "restart").get("msg") == "Payload Manager v0.6.5 starts at the next boot"
       and says.asked("/api/payloads/restarted", id="9"),
       "D4: placed, its rid followed, and the row says it starts at the next boot - no press left", repr(d)[:500])
    d, srv, says = on_ps5(ans, Ps5Says(place=placed, rid={"state": "done", "why": "", "handover": "done",
                                                          "msg": "Payload Manager 0.6.5 is running"}),
                          [it], elf, "_payloads_deliver", up, bridge=FakeBridge2)
    ok(d.get("outcome") == "running" and step_of(d, "restart").get("state") == "done",
       "D4.4: handed over (its switch on) - the row says it is running", repr(d)[:300])
    # ITS LAST WORDS ARE FINAL: nothing failed, nothing is asked again.
    for err, extra, want in (
            ("pldmgr-not-newer", {"running": "0.6.5", "detail": "Payload Manager 0.6.5 already runs - this copy "
                                  "is not newer, so nothing was changed."}, "skipped"),
            ("pldmgr-name-taken", {"detail": "Payload Manager's own folder already has a different copy of 0.6.5 "
                                   "that this app did not put there, so it was left as it is and nothing was "
                                   "changed."}, "skipped")):
        d, srv, says = on_ps5(ans, Ps5Says(place=dict(extra, ok=False, error=err)), [it], elf, "_payloads_deliver",
                              up, bridge=FakeBridge2)
        ok(d.get("ok") is True and d.get("outcome") == want and step_of(d, "deliver").get("why") == err
           and step_of(d, "deliver").get("msg") == extra["detail"] and len(says.asked("/api/payloads/apply")) == 1,
           "D4.1: %s is the console's final answer, in its own words, asked once" % err, repr(d)[:400])
    d, srv, says = on_ps5(ans, Ps5Says(place=placed, rid={"state": "failed", "why": "pldmgr-not-newer",
                                                          "msg": "Payload Manager 0.6.5 already runs - this copy is "
                                                                 "not newer, so it was taken back out."}),
                          [it], elf, "_payloads_deliver", up, bridge=FakeBridge2)
    ok(d.get("outcome") == "skipped" and step_of(d, "deliver").get("state") == "skipped"
       and "taken back out" in step_of(d, "deliver").get("msg", "") and not step_of(d, "restart"),
       "...and 'not newer' said through the rid is the same answer", repr(d)[:400])
    # A CONSOLE THAT CANNOT PLACE IT: 3.99.5, or a build with the switch at 0.
    for label, caps in (("3.99.5", None), ("a build that does not place it", dict(CAPS, pldmgr_self=0))):
        d, srv, says = on_ps5(ps5_runs("pldmgr", "ec" * 32, caps=caps), Ps5Says(place=placed), [it], elf,
                              "_payloads_deliver", up, bridge=FakeBridge2)
        ok(not srv.fleet.bridges["ps5"].writes and not says.asked("/api/payloads/apply")
           and not srv.fleet.bridges["ps5"].pm.loaded and d.get("outcome") == "skipped"
           and step_of(d, "deliver").get("why") == "need-shop-update" and step_of(d, "deliver").get("say")
           == "phb_upd_need_shop_update" and d.get("message", "").startswith("Update PKG MUTANT SHOP on the PS5 first"),
           "D4.1: on %s nothing is written - the step says which update comes first" % label, repr(d)[:400])
    # ITS TILE: Run never loads it through itself; Send places it as an Update does.
    d, srv, says = on_ps5(ps5_runs("pldmgr", "ec" * 32, live=False), Ps5Says(place=placed, rid=boot), [it], elf,
                          "_payloads_act", ("run", {"id": "pldmgr", "platform": "PS5", "console": "ps5",
                                                    "confirm": 1}), bridge=FakeBridge2)
    ok(d.get("ok") is False and not srv.fleet.bridges["ps5"].pm.loaded and not says.asked("/api/payloads/apply")
       and d.get("message") == P.PLDMGR_NOT_RUN, "D4.5: Run of Payload Manager starts nothing", repr(d)[:300])
    d, srv, says = on_ps5(ps5_runs("pldmgr", "ec" * 32, live=False), Ps5Says(place=placed, rid=boot), [it], elf,
                          "_payloads_act", ("send", {"id": "pldmgr", "platform": "PS5", "console": "ps5",
                                                     "confirm": 1}), bridge=FakeBridge2)
    ok(d.get("ok") is True and not srv.fleet.bridges["ps5"].pm.loaded and len(says.asked("/api/payloads/apply")) == 1
       and d.get("message") == "Payload Manager 0.6.5 starts at the next boot.",
       "...and its Send places it where it updates itself from", repr(d)[:300])


OURS5 = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True, "file": "PKG-MUTANT-SHOP.elf",
         "title": "PKG MUTANT SHOP", "have": True, "version": "4.0.1", "version_from": "file"}


def ours_ps5(busy=0, job=None, caps=CAPS):
    a = ps5_runs("pkg-mutant-shop", "44" * 32, caps=caps, busy=busy, live=False)
    a["state"]["pm"][0].update(rv="4.0.1", f="PKG-MUTANT-SHOP.elf")
    a.update(shop_version="4.0.0", job=job)
    return a


def ours_extra(elf):
    return {"ours_source": lambda cfg, it: (elf, "4.0.1"), "ours_version": lambda p: "4.0.1",
            "install_ours": lambda b, cfg, it, log=None, src=None: (True, "/data/pldmgr/x")}


def t_ours_send_is_the_tiles():
    """The final review, UPD-1: Send and Run of our own tile send the copy the tile speaks of (ours_source) - with
    3.99.5 in the folder and 4.0.0 in the exe both sent 3.99.5, and a console on 4.0.0 went back to it."""
    def build(name, v):
        return _elf(name, b"\x00" * 400 + b"PKG MUTANT SHOP " + v.encode() + b"\x00" + b"\x07" * (900 + len(name)))
    for plat, ident in (("PS5", "PKG-MUTANT-SHOP.elf"), ("PS4", "PKG-MUTANT-SHOP-PS4.elf")):
        old, mine = build("ours-folder-" + ident, "3.99.5"), build("ours-exe-" + ident, "4.0.0")
        ours = {"id": "pkg-mutant-shop" + ("-ps4" if plat == "PS4" else ""), "kind": "payload", "platform": plat, "ours": True,
                "file": ident, "title": "PKG MUTANT SHOP", "have": True, "version": "3.99.5", "version_from": "file"}
        for what in ("send", "run"):
            srv = make_server()
            cid = plat.lower()
            br = FakeBridge2(next(c for c in srv.fleet.consoles if c["id"] == cid), plat)
            srv.fleet.bridges[cid] = br
            wrote, posted, placed = [], [], []

            def write(path, data, timeout=0, size=None, wrote=wrote):
                wrote.append((path, data if isinstance(data, bytes) else data.read()))
                return True
            br.fs_write = write
            ANSWERS.clear()
            stub(P, "console_state", fake_console_state)
            stub(P, "console_json", lambda ip, path, post=False, timeout=8: (404, None))
            stub(P, "console_record", lambda *a, **k: True)
            stub(P, "live_catalog", catalogue([ours]))
            stub(P, "local_path", lambda cfg, it, old=old: old)
            stub(P, "bundled_ours", lambda it, mine=mine: mine)
            stub(P, "ours_version", lambda p, mine=mine: "4.0.0" if p == mine else "3.99.5")
            stub(P, "known_versions", lambda root=None: {})
            stub(P, "console_copy_is_current", lambda b, cfg, it, src=None: posted.append(("asked", src)) or False)
            stub(P.time, "sleep", lambda s: None)
            stub(P, "install_ours", lambda b, cfg, it, log=None, src=None: placed.append(src) or (True, "/data/x"))
            real_ps4 = P.send_ps4
            stub(P, "send_ps4", lambda ip, cfg, it, log=None, timeout=120, bridge=None, src=None:
                 posted.append(("sent", src)) or (True, "Sent"))
            try:
                d = _doc(S._DetachedHandler(srv)._payloads_act(what, {"id": ours["id"], "platform": plat, "console": cid,
                                                                      "confirm": 1}))
            finally:
                unstub()
            assert real_ps4
            if plat == "PS5":
                want = io.open(mine, "rb").read()
                ok(wrote and all(b == want for p, b in wrote if p.endswith(".elf")),
                   "UPD-1: %s of our tile puts the build the tile names on the PS5, not the folder's older one" % what,
                   repr(([(p, len(b)) for p, b in wrote], d))[:400])
            else:
                ok(("sent", mine) in posted and all(s == mine for _w, s in posted),
                   "UPD-1: %s of our tile posts the build the tile names to the PS4, not the folder's older one" % what,
                   repr((posted, d))[:400])


def t_ours_handover():
    """D5/H.5: our own shop's Update ends with the hand-over only when the switch is on - now while the console is
    idle (its own work, a job, this PC's RUNNING transfer and its waiting rows all count; a queued job does
    not), verified by the build that answers; else the queue is free at once and a pending action does it
    later, once, unless another build answers by then - however long that takes. Off in test mode."""
    elf = _elf("PKG-MUTANT-SHOP-40.elf", b"\x20" * 500)
    up = {"id": "pkg-mutant-shop", "platform": "PS5", "console": "ps5", "mode": "update", "from": "updates"}
    # REWRITTEN 4.0.0 (CONTRACT H.5): H10 and H4 were measured on the hardware on 2026-12-03, so both are on.
    ok(S.OURS_HANDOVER_AFTER_UPDATE is True and S.PS5_LIH_INSTALLABLE is True and S.RENAME_ADD_TITLE is True,
       "H.5: the switches this file holds are at their source values",
       (S.OURS_HANDOVER_AFTER_UPDATE, S.PS5_LIH_INSTALLABLE, S.RENAME_ADD_TITLE))

    def go(answer, says, switch=True, srv=None, body=up, sim=None):
        srv = srv or make_server()
        br = FakeBridge2(srv.fleet.consoles[0], "PS5")
        srv.fleet.bridges["ps5"] = br
        real = br.pm.load

        def load(path):
            real(path)
            if sim:
                says.health = dict(sim)              # the new build answers from here on
            return True
        br.pm.load = load
        S.OURS_HANDOVER_AFTER_UPDATE = switch
        try:
            d, srv, says = on_ps5(answer, says, [OURS5], elf, "_payloads_deliver", body, srv=srv,
                                  extra=ours_extra(elf))
        finally:
            S.OURS_HANDOVER_AFTER_UPDATE = True
        return d, srv, says, br
    new = {"version": "4.0.1", "built": "b1"}
    d, srv, says, br = go(ours_ps5(), Ps5Says(), switch=False, sim=new)
    ok(d.get("outcome") == "staged" and d.get("next") == "restart" and not br.pm.loaded and not pend(srv),
       "D5: with the switch off the new build waits for its tile's Restart, as 3.99.5 does", repr(d)[:300])
    d, srv, says, br = go(ours_ps5(), Ps5Says(), sim=new)
    ok(br.pm.loaded == ["/data/pldmgr/payloads/local/pkg-mutant-shop/PKG-MUTANT-SHOP.elf"]
       and d.get("outcome") == "running" and d.get("next") == "" and step_of(d, "restart").get("state") == "done"
       and not pend(srv), "D5: idle - the slot's copy is loaded once and the row is running when it answers",
       repr((br.pm.loaded, d))[:400])
    d, srv, says, br = go(ours_ps5(), Ps5Says(), sim=new, body=dict(up, mode="get", **{"from": ""}))
    ok(not br.pm.loaded and not pend(srv) and d.get("outcome") == "staged",
       "AR20: a Get of our build never hands over", repr(d)[:200])
    # WHAT COUNTS AS BUSY.
    run = {"id": 7, "state": "downloading", "item": "x", "platform": "PS5", "pct": 4, "ended": 0}
    for label, answer, rows, task, why in (
            ("the console is busy", ours_ps5(busy=1), [], "", "busy"),
            ("its own job runs", ours_ps5(job=run), [], "", "busy"),
            ("this PC is moving something to it", ours_ps5(), [], "transferring", "pc-busy"),
            ("it still has updates of its own to finish", ours_ps5(),
             [{"stem": "shadowmountplus", "action": "restart"}], "", "others-waiting")):
        srv = make_server()
        if task:
            srv.queue.add({"name": "g", "kind": "base", "lane": "install", "console": "ps5"})
            srv.queue.tasks["job-1"]["state"] = task
        d, srv, says, br = go(answer, Ps5Says(rows=rows), srv=srv, sim=new)
        rs = step_of(d, "restart")
        ok(not br.pm.loaded and d.get("outcome") == "staged" and d.get("next") == "" and rs.get("state") == "queued"
           and rs.get("why") == why and rs.get("msg") ==
           "The new build is ready - it takes over when the console is idle"
           and [a["kind"] for a in pend(srv)] == ["handover"],
           "D5: %s - staged at once, the hand-over left to a pending action" % label, repr((d, pend(srv)))[:400])
    # A FILE ARRIVING FROM ANOTHER DEVICE, OR A GAME ON ITS WAY BETWEEN TWO DRIVES: `busy` counts neither, and the
    # running shop the hand-over ends does both (the final review, UPD-3).
    b0 = {"version": "4.0.0", "built": "b0"}
    for label, health, move, held in (
            ("another device is sending it a file", dict(b0, receiving=1, moving=False), None, True),
            ("a game is on its way to another of its drives", dict(b0, receiving=0, moving=True), None, True),
            ("...the same on a console from before it said so", b0, {"active": True}, True),
            ("nothing arrives and nothing moves", dict(b0, receiving=0, moving=False), {"active": True}, False),
            ("an older console moves nothing", b0, {"active": False}, False)):
        says = Ps5Says(health=health)
        says.move = move
        d, srv, says, br = go(ours_ps5(), says, sim=new)
        if held:
            ok(not br.pm.loaded and d.get("outcome") == "staged" and step_of(d, "restart").get("why") == "busy"
               and [a["kind"] for a in pend(srv)] == ["handover"], "UPD-3: %s - the hand-over waits" % label, repr(d)[:300])
        else:
            ok(len(br.pm.loaded) == 1 and d.get("outcome") == "running", "UPD-3: %s - handed over now" % label, repr(d)[:300])
    for p in ("ps5-app/onconsole/server.c", "ps4-app/onconsole/server_ps4.c"):
        c = io.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *p.split("/")),
                    encoding="utf-8").read()
        ok('\\"receiving\\":%d' in c.split('strcmp(path, "/api/health")', 1)[1][:6000]
           and ('\\"moving\\":%s' in c or "server_ps4" in p), "UPD-3: %s says it in /api/health" % p.split("/")[-1])
    for label, answer, state in (("a job of its own that has ended", ours_ps5(job=dict(run, state="done", ended=5)), ""),
                                 ("a job queued here", ours_ps5(), "queued"), ("a held one", ours_ps5(), "held")):
        srv = make_server()
        if state:
            srv.queue.add({"name": "g", "kind": "base", "lane": "install", "console": "ps5"})
            srv.queue.tasks["job-1"]["state"] = state
        d, srv, says, br = go(answer, Ps5Says(), srv=srv, sim=new)
        ok(len(br.pm.loaded) == 1 and d.get("outcome") == "running",
           "S14: %s does not hold the hand-over back" % label, repr(d)[:300])
    # THE PENDING ACTION, on the library watch thread's look.
    def waiting(**a):
        srv = make_server()
        srv.queue.add({"name": "PKG MUTANT SHOP", "kind": "fetch", "lane": "fetch", "console": "",
                       "phb": {"item": "pkg-mutant-shop", "platform": "PS5", "targets": ["ps5"], "steps": [
                           {"k": "download", "state": "done"}, {"k": "deliver", "state": "done", "console": "ps5"},
                           {"k": "restart", "state": "queued", "console": "ps5", "why": "busy", "msg": "w"}],
                           "per": {"ps5": {"outcome": "staged", "next": "", "staged_how": "idle", "helper": ""}},
                           "outcome": "staged", "next": "", "staged_how": "idle", "helper": ""}})
        S.pl_pending_add(srv, dict({"kind": "handover", "fid": "ps5", "cid": "cid5", "item": "pkg-mutant-shop",
                                    "platform": "PS5", "title": "PKG MUTANT SHOP", "job": "job-1", "sv": "4.0.1",
                                    "found": {"version": "4.0.0", "built": "b0"}}, **a))
        br = FakeBridge2(srv.fleet.consoles[0], "PS5")
        srv.fleet.bridges["ps5"] = br
        return srv, br

    def look(srv, answer, says, now=None, test_mode=False, sim=None):
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = answer
        br = srv.fleet.bridges["ps5"]
        real = FakePM.load

        def load(path):
            real(br.pm, path)
            if sim:
                says.health = dict(sim)
            return True
        br.pm.load = load
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", says)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([OURS5]))
        stub(P, "local_path", lambda cfg, it: elf)
        for k, v in ours_extra(elf).items():
            stub(P, k, v)
        stub(S.pcfolders, "test_mode", lambda: test_mode)
        stub(P.time, "sleep", lambda s: None)
        try:
            return S.pl_pending_tick(srv, now=now, start=lambda fn: fn())
        finally:
            unstub()
    srv, br = waiting()
    t0 = time.time()
    n1 = look(srv, ours_ps5(busy=1), Ps5Says(), now=t0 + 31)
    ok(n1 == 1 and not br.pm.loaded and len(pend(srv)) == 1, "D5: still busy at the look - it goes on waiting",
       (n1, br.pm.loaded))
    n2 = look(srv, ours_ps5(), Ps5Says(), now=t0 + 40, sim=new)
    ok(n2 == 0 and not br.pm.loaded, "...looked at every 30 s, not at every tick of the watch thread", (n2,))
    n3 = look(srv, ours_ps5(), Ps5Says(), now=t0 + 62, sim=new)
    phb = srv.queue.tasks["job-1"]["phb"]
    n4 = look(srv, ours_ps5(), Ps5Says(), now=t0 + 95, sim=new)
    ok(n3 == 1 and len(br.pm.loaded) == 1 and not pend(srv) and n4 == 0
       and step_of(phb, "restart").get("state") == "done" and phb.get("outcome") == "running"
       and [s["k"] for s in phb["steps"]] == ["download", "deliver", "restart"],
       "D5: idle later - it hands over once, and the Queue row's own step says so", repr((n3, n4, phb))[:500])
    srv, br = waiting()
    look(srv, ours_ps5(), Ps5Says(health={"version": "4.0.1", "built": "b7"}), now=time.time() + 31, sim=new)
    ok(not br.pm.loaded and not pend(srv) and step_of(srv.queue.tasks["job-1"]["phb"], "restart").get("state") == "done",
       "D5: another PC handed over meanwhile (another build answers) - nothing is done twice",
       repr(srv.queue.tasks["job-1"]["phb"])[:300])
    srv, br = waiting()
    look(srv, ours_ps5(), Ps5Says(), now=time.time() + 29 * 60, sim=None, test_mode=True)
    ok(not br.pm.loaded and len(pend(srv)) == 1, "C0.2: in test mode no pending action does anything", pend(srv))
    # REWRITTEN 4.0.0: after thirty minutes it was given up ("runs the next time the shop starts"). One press ends on the
    # console: it waits until that is idle.
    n5 = look(srv, ours_ps5(busy=1), Ps5Says(), now=time.time() + 3 * 86400)
    n6 = look(srv, ours_ps5(), Ps5Says(), now=time.time() + 3 * 86400 + 31, sim=new)
    phb = srv.queue.tasks["job-1"]["phb"]
    ok(n5 == 1 and n6 == 1 and len(br.pm.loaded) == 1 and not pend(srv)
       and step_of(phb, "restart").get("state") == "done" and phb.get("outcome") == "running",
       "D5: three days later it is still handed over, the moment that console is idle", repr((n5, n6, phb))[:400])
    # THE QUEUE WORKER IS FREE AT ONCE: the fetch row that delivered to a busy console ends in the same breath.
    srv = make_server()
    S.queue_fetch(srv, OURS5, "update", {"deliver": 1}, then=[{"what": "deliver", "body": {
        "id": "pkg-mutant-shop", "platform": "PS5", "console": "ps5", "mode": "update"}}], targets=["ps5"])
    t = srv.queue.tasks["job-1"]
    slept = []
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = ours_ps5(busy=1)
    h = S._DetachedHandler(srv)
    stub(S._DetachedHandler, "_payloads_update", lambda self, body: {"ok": True, "tag": "v4.0.1", "proven": True})
    stub(P, "ask_peer", lambda p, a, body, timeout=900: _doc(h._payloads_deliver(body)))
    stub(P, "console_state", fake_console_state)
    stub(P, "console_json", Ps5Says())
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([OURS5]))
    for k, v in ours_extra(elf).items():
        stub(P, k, v)
    stub(S.time, "sleep", lambda s: slept.append(s))
    S.OURS_HANDOVER_AFTER_UPDATE = True
    try:
        srv.queue._run_fetch(t)
    finally:
        S.OURS_HANDOVER_AFTER_UPDATE = True
        unstub()
    ok(t.get("state") == "playable" and not slept and [a["job"] for a in pend(srv)] == ["job-1"]
       and t["phb"].get("outcome") == "staged" and step_of(t["phb"], "restart").get("say") == "phb_upd_ours_idle",
       "S14: nothing waits inside the queue's worker - the row ends, its action stays", repr((slept, t))[:500])


def t_row_carries_ready_and_waits():
    """D3/D6: the download row keeps, per console, how the new copy starts next and what it waits for."""
    srv = make_server()
    S.queue_fetch(srv, dict(FTP5), "update", {"deliver": 1}, then=[
        {"what": "deliver", "body": {"id": "ftpsrv", "platform": "PS5", "console": c, "mode": "update"}}
        for c in ("ps4", "ps5")], targets=["ps4", "ps5"])
    t = srv.queue.tasks["job-1"]
    rdy = S.pl_say("phb_upd_ready_tile")
    stub(S._DetachedHandler, "_payloads_update", lambda self, body: {"ok": True, "tag": "1.17", "proven": True})
    stub(P, "ask_peer", lambda p, a, body, timeout=900: dict(
        {"ok": True, "steps": [{"k": "deliver", "state": "done"}]},
        **({"outcome": "delivered", "waits": "game-running"} if body["console"] == "ps5"
           else {"outcome": "staged", "staged_how": "idle", "ready": rdy})))
    try:
        srv.queue._run_fetch(t)
    finally:
        unstub()
    per = (t.get("phb") or {}).get("per") or {}
    ok((per.get("ps4") or {}).get("ready") == rdy and "waits" not in (per.get("ps4") or {})
       and (per.get("ps5") or {}).get("waits") == "game-running" and "ready" not in (per.get("ps5") or {}),
       "D3/D6: phb.per says per console how the new copy starts next, and what its restart waits for", repr(per))


# ---- one press, from the button to what the page says about it -----------------------------------------------------
def pressed(it, tag, answer, says, src, con="ps5", srv=None, bridge=None, items=None, before=None, extra=None, mode="update",
            install=None, cat=None, more=None):
    """The whole PC lane for one press, with stand-in consoles: the real route queues the row, the real worker
    runs it and its deliveries go through the real deliver route. (answer, row, /api/download/status, server).
    `before(srv, body)` runs when a console's turn comes."""
    srv = srv or make_server()
    if bridge is not None:
        srv.fleet.bridges[con] = bridge(srv.fleet.consoles[0 if con == "ps5" else 1], it["platform"])
    ANSWERS.clear()
    if answer is not None:
        ANSWERS["10.250.0.5" if con == "ps5" else "10.250.0.4"] = answer
    stub(P, "console_state", fake_console_state)
    stub(P, "console_json", says)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", cat or catalogue(items or [it]))
    stub(P, "local_path", lambda cfg, i: src)
    stub(P, "known_versions", lambda root=None: dict(KNOWN_K))
    stub(P.time, "sleep", lambda s: None)
    stub(P, "upstream_lanes", lambda i, force=False, token="", max_age=0: (
        {"tag": tag, "assets": [{"name": os.path.basename(src or "x"), "size": 5, "digest": ""}], "url": ""}, []))
    stub(P, "pick_asset", lambda rel, i: rel["assets"][0])
    stub(S._DetachedHandler, "_pl_proves_here", lambda self, i, rel, a: True)
    stub(S._DetachedHandler, "_pl_reregister", lambda self: None)
    if install is not None:
        stub(S._DetachedHandler, "_install", lambda self, body: install.append(dict(body)) or {"ok": True,
                                                                                               "ids": ["job-9"]})
    for k, v in (extra or {}).items():
        stub(P, k, v)

    def peer(p, action, body, timeout=900):
        if before:
            before(srv, body)
        return _doc(S._DetachedHandler(srv)._payloads_deliver(body))
    stub(P, "ask_peer", peer)
    try:
        d = _doc(getattr(S._DetachedHandler(srv), "_payloads_" + mode)(dict(
            {"id": it["id"], "platform": it["platform"], "async": 1, "deliver": 1, "console": con, "confirm": 1,
             "from": "updates" if mode == "update" else ""}, **(more or {}))))
        row = st = None
        if d.get("job_id"):
            srv.queue._run_fetch(srv.queue.tasks[d["job_id"]])
            row = json.loads(json.dumps(next(r for r in srv.queue.snapshot() if r["id"] == d["job_id"]), default=str))
            st = json.loads(json.dumps(S.download_status(srv, d["job_id"]), default=str))
        return d, row, st, srv
    finally:
        unstub()


_LANES = {}


def page_says(cases):
    """What the page in web/index.html makes of each {it, d, row, st}: the press's toasts and whether it counts as
    taken, and the Queue row's two lines. Run in node by test_phb_lanes' own harness, with the page's real
    errText."""
    if not _LANES:
        sys.path.insert(0, HERE)
        import test_phb_lanes as L
        for nm in ("errText", "phbUpOne"):
            if nm not in L.EXTRA_FNS:
                L.EXTRA_FNS.append(nm)
        for nm in ("ERR_KEY", "ERR_CODE_KEY"):
            if nm not in L.VARS:
                L.VARS.append(nm)
        _LANES.update(L=L, page=L.Page(io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()))
    out = []
    body = r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2; PHB.upsFor="ps5";
state.consoleById={ps5:{id:"ps5",name:"PS5",platform:"ps5"},ps4:{id:"ps4",name:"PS4",platform:"ps4"}};
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
var CASES=%s; OUT.rows=[];
for(var i=0;i<CASES.length;i++){
  var C=CASES[i]; TOASTS=[]; PHB.hold={}; PHB.platform=C.it.platform; PHB.items=[C.it]; state.serverTasks=C.row?[C.row]:[];
  NET=function(url,o){ var p=pathOf(url);
    if(p.indexOf("/api/payloads/update")===0 && o.method==="POST") return C.d;
    if(p.indexOf("/api/download/status")===0) return C.st||{ok:true,job_id:0,state:"idle"};
    if(p.indexOf("/api/queue")===0) return {ok:true,tasks:C.row?[C.row]:[]};
    return {ok:true,items:[]}; };
  var res="pending", u={id:C.it.id,platform:C.it.platform,title:C.it.title,have:"1",tag:"2",newer:true,asset:"a"};
  phbUpOne(u).then(function(v){ res=v; }); await advance(60000);
  OUT.rows.push({taken:res,toasts:TOASTS,label:C.row?qOutcomeLabel(C.row):"",next:C.row?qNextLine(C.row):""}); }
""" % json.dumps(cases)
    o = _LANES["L"].case(_LANES["page"], body)
    ok(not o.get("__error") and len(o.get("rows") or []) == len(cases), "the page reads every row", repr(o)[:600])
    out = (o.get("rows") or []) + [{}] * len(cases)
    return out[:len(cases)]


def _case(it, got):
    d, row, st, _srv = got
    return {"it": dict(it, con=None), "d": d, "row": row, "st": st}


def _gone(srv, body):
    ANSWERS.clear()
    srv._pl_state_cache = {}


def t_press_to_page():
    """THE ROW THE WORKER WRITES IS THE ROW THE PAGE READS. Every end of an Update, pressed once on the PC with the
    real route, worker, delivery and page: what was left out, failed, waits, starts later or runs. No end is
    said to be another one, and each says what is left to do."""
    old = "ec" * 32
    pel = _elf("pldmgr_v0.6.5p.elf", b"\x19" * 900)
    pld = dict(PLD, sha256=P.sha256(pel))
    runs = ps5_runs("pldmgr", old, pm_self={"running": "0.6.3", "pending": ""})
    placed = {"ok": True, "staged": "/data/pldmgr/payloads/pldmgr/pldmgr_v0.6.5.elf", "placed": True, "same": False,
              "rid": 9, "handover": "pending", "pldmgr_ver": "0.6.5", "restart": "skipped", "why": "",
              "steps": [{"k": "note", "state": "done"}, {"k": "stage", "state": "done"}]}
    sel = _elf("shadowmountplus-p.elf", b"\x15" * 900)
    smp = dict(SMP, sha256=P.sha256(sel))
    kel = _elf("kstuff-p.elf", b"\x01" * 100 + b"Kstuff Lite" + b"\x00" * 40)
    kst = dict(KLITE, sha256=P.sha256(kel))
    zp = os.path.join(_TMP, "SwitchLauncher-1.005.000.zip")
    with io.open(zp, "wb") as f:
        f.write(b"PK\x03\x04" + b"\x22" * 900)
    pack = dict(PACKIT, sha256=P.sha256(zp))
    notnewer = "Payload Manager 0.6.6 already runs - this copy is not newer, so nothing was changed."
    taken = ("Payload Manager's own folder already has a different copy of 0.6.5 that this app did not put there, so it "
             "was left as it is and nothing was changed.")
    unlisted = ("Payload Manager 0.6.5 is in its own folder, but Payload Manager does not list it as waiting yet - it is "
                "checked again at the next boot")
    full = "The payload could not be copied. Check the console has free space and send it again."

    def ng_now(srv, body):                                # another project's copy got into the slot meanwhile
        ANSWERS["10.250.0.5"] = _kslot(NG_SHA)
        srv._pl_state_cache = {}

    class NoEden(FakeBridge2):
        def fs_list(self, path, timeout=0):
            return [{"name": "pkg-mutant-shop", "dir": True}] if path == "/data" else []

        def fs_read(self, path, timeout=0):
            return None

        def fs_mkdir(self, p):
            return True
    B2 = FakeBridge2
    rows = [
        # (what happened, the outcome, its error_code, words the press must say, the item, its press)
        ("the shop there is older", "skipped", "need-shop-update", "Update PKG MUTANT SHOP on the PS5 first", pld,
         pressed(pld, "v0.6.5", ps5_runs("pldmgr", old, caps=None), Ps5Says(place=placed), pel, bridge=B2)),
        ("Payload Manager runs a newer one", "skipped", "pldmgr-not-newer", notnewer, pld,
         pressed(pld, "v0.6.5", runs, Ps5Says(place={"ok": False, "error": "pldmgr-not-newer", "detail": notnewer}), pel,
                 bridge=B2)),
        ("Payload Manager's folder has another file of that name", "skipped", "pldmgr-name-taken", taken, pld,
         pressed(pld, "v0.6.5", runs, Ps5Says(place={"ok": False, "error": "pldmgr-name-taken", "detail": taken}), pel,
                 bridge=B2)),
        ("the console runs a newer build", "skipped", "console-newer", "newer than this release - it was kept", smp,
         pressed(smp, "1.6", ps5_runs("shadowmountplus", old, ran=old), Ps5Says(), sel, bridge=B2, extra={
             "version_comparable": lambda *a, **k: True, "version_cmp": lambda a, b: 1})),
        ("another project's copy came into the slot", "skipped", "slot-other-project", "Kstuff-NG is in Payload Manager's "
         "kstuff slot - kstuff was not put there", kst,
         pressed(kst, "v1.12", _kslot(LITE_SHA), Ps5Says(), kel, bridge=B2, before=ng_now,
                 cat=catalogue_k([kst, KNG]))),
        # REWRITTEN 4.0.0: both were "skipped", with "press Update again when it is on". Nobody presses again.
        ("the console went off before its turn", "waits", "", "ShadowMountPlus goes to the PS5 by itself when it is on.", smp,
         pressed(smp, "1.7beta7", ps5_runs("shadowmountplus", old), Ps5Says(), sel, bridge=B2, before=_gone)),
        ("the console was off at the press", "waits", "", "ShadowMountPlus goes to the PS5 by itself when it is on.", smp,
         pressed(smp, "1.7beta7", None, Ps5Says(), sel, bridge=B2)),
        ("a copy the console could not store", "failed", "write-failed", full, smp,
         pressed(smp, "1.7beta7", ps5_runs("shadowmountplus", old), Ps5Says(), sel, bridge=B2, extra={
             "deploy_payload": lambda *a, **k: {"ok": False, "bytes": 0, "message": full, "error_code": "write-failed",
                                                "steps": [{"k": "deliver", "state": "error", "msg": full}]}})),
        ("a pack whose app is not there", "failed", "no-app", "ProsperoEden is not installed on this PS5.", pack,
         pressed(pack, "v1.005.000", ps5_runs("x", old, live=False), Ps5Says(), zp, bridge=NoEden, mode="get",
                 items=[pack, EDEN])),
        ("a game holds its restart back", "delivered", "", "ShadowMountPlus is on the PS5. Waits for the game to close, then ",
         smp, pressed(smp, "1.7beta7", ps5_runs("shadowmountplus", old, game="PPSA01234"), Ps5Says(apply=DEFERRED), sel,
                      bridge=B2)),
        ("placed, for the next boot", "staged", "", "Payload Manager is on the PS5. Payload Manager v0.6.5 starts at the next "
         "boot.", pld, pressed(pld, "v0.6.5", runs, Ps5Says(place=placed, rid={"state": "done", "why": "",
                                                                              "handover": "next-boot", "msg": "x"}), pel,
                               bridge=B2)),
        ("placed, and not listed as waiting yet", "delivered", "", unlisted, pld,
         pressed(pld, "v0.6.5", runs, Ps5Says(place=placed, rid={"state": "failed", "why": "not-pending",
                                                                 "msg": unlisted}), pel, bridge=B2)),
        ("put there for its next start", "staged", "", "ShadowMountPlus is on the PS5. Ready - it starts the next time it is "
         "started.", smp, pressed(smp, "1.7beta7", ps5_runs("shadowmountplus", old, live=False), Ps5Says(), sel, bridge=B2)),
        ("restarted", "running", "", "ShadowMountPlus is running the new copy on the PS5.", smp,
         pressed(smp, "1.7beta7", ps5_runs("shadowmountplus", old), Ps5Says(apply={"restart": "started", "rid": 3}), sel,
                 bridge=B2))]
    says = page_says([_case(r[4], r[5]) for r in rows])
    # THE CONTRACT'S OWN EXAMPLE of a press that changed nothing: the page must treat the PC's row as it treats this.
    said = [{"it": dict(r[4], con=None), "d": {"ok": True, "job_id": "job-1", "lane": "fetch"}, "row": None,
             "st": {"ok": True, "job_id": "job-1", "state": "done", "pct": 100, "msg": "m", "waiting": False,
                    "result": {"ok": True, "outcome": "skipped", "message": "m", "error_code": "x", "per": {}}}}
            for r in rows if r[1] == "skipped"]
    like = page_says(said)
    k = 0
    for (label, outcome, code, words, it, got), p in zip(rows, says):
        d, row, st, _srv = got
        phb, res, per = (row or {}).get("phb") or {}, (st or {}).get("result") or {}, ((row or {}).get("phb") or {}).get(
            "per") or {}
        ok(phb.get("outcome") == outcome and res.get("outcome") == outcome and res.get("error_code") == code
           and res.get("ok") is (outcome != "failed") and res.get("per") == per
           and (st or {}).get("state") == ("error" if outcome == "failed" else "done"),
           "the row: %s - the row and its final answer say %s" % (label, outcome), repr((phb, res))[:700])
        ok(words in str(res.get("message") or "") and res.get("message") == (st or {}).get("msg")
           and "delivered." not in str(res.get("message") or "").replace("not delivered", ""),
           "last words: %s - the final sentence is the console's own" % label, repr(res.get("message")))
        tt = p.get("toasts") or []
        ok(len(tt) == 1 and (words in tt[0][0] or outcome == "skipped" and "Update PKG MUTANT SHOP" in words
                             and words in tt[0][0]) and (tt[0][1] == "err") is (outcome == "failed"),
           "last words: %s - the press says it, once" % label, repr(p)[:500])
        if outcome == "skipped":
            ok((p.get("taken"), tt[0][1] if tt else "") == (like[k].get("taken"), like[k]["toasts"][0][1]),
               "skipped: %s - and it counts as what the page counts a skipped one" % label, repr((p, like[k]))[:500])
            k += 1
            step = next((s for s in phb.get("steps") or [] if s.get("k") == "deliver"), {})
            ok(p.get("label") in (step.get("msg"), S.SENTENCE_EN["phb_upd_need_shop_update"].replace("{console}", "PS5"))
               and (p.get("next") or "") == "",
               "skipped: %s - the Queue row's first line is why, never 'Already on this PC'" % label, repr(p)[:500])
        elif outcome == "waits":
            ok(p.get("taken") is True and p.get("label") == "Downloaded to the PC"
               and p.get("next") == "It goes to the PS5 by itself when it is on",
               "waits: %s - the press was taken, and the row says that it goes on by itself" % label, repr(p)[:500])
        else:
            ok(p.get("label") and (outcome == "failed" or p["label"].startswith(("On the PS5", "Running on the PS5"))),
               "last words: %s - and the Queue row says where it is" % label, repr(p)[:300])
    waits = [p for r, p in zip(rows, says) if r[0] == "a game holds its restart back"][0]
    ok(waits.get("next", "").startswith("Waits for the game to close, then "),
       "last words: ...and what waits is on its next line", repr(waits))
    boot, unl = [(r[5], p) for r, p in zip(rows, says) if r[0].startswith("placed")]
    ok(boot[1].get("next") == "Payload Manager v0.6.5 starts at the next boot"
       and (unl[0][1]["phb"]["per"]["ps5"].get("ready") or {}).get("msg") == unlisted + "."
       and "starts at the next boot" not in (unl[1].get("label", "") + unl[1].get("next", ""))
       and step_of(unl[0][1]["phb"], "restart").get("state") == "error",
       "Payload Manager: a copy Payload Manager does not list yet is never said to start at the next boot", repr(unl)[:700])


def t_two_consoles_said():
    """A row for two PS5s - the one that was left out is named in the last sentence, beside what the other did;
    and all of them already current are said in one."""
    phb = {"mode": "update", "title": "X", "steps": [], "per": {
        "ps5": {"outcome": "running", "message": "X is running the new copy on the PS5."},
        "ps5b": {"outcome": "skipped", "message": "Update PKG MUTANT SHOP first."}}}
    name = {"ps5": "PS5", "ps5b": "Living room"}.get
    ok(S._phb_said(phb, "running", name) == "Living room: Update PKG MUTANT SHOP first. X is running the new copy on the "
       "PS5." and S._phb_outcome(phb)[0] == "running",
       "skipped: the console that was left out comes first, by name", S._phb_said(phb, "running", name))
    cur = {"per": dict((c, {"outcome": "current", "message": "X is already the newest on the %s." % c})
                       for c in ("ps5", "ps5b")), "steps": []}
    ok(S._phb_said(cur, "current", name) == "Already the newest on every console.", "...and one sentence for two that had it",
       S._phb_said(cur, "current", name))
    # THE ROW'S WORDS FOLLOW WHAT WAS LEFT TO DO LATER.
    srv = make_server()
    S.queue_fetch(srv, dict(FTP5), "update", {"deliver": 1}, then=[{"what": "deliver", "body": {"console": "ps5"}}],
                  targets=["ps5"])
    stub(S._DetachedHandler, "_payloads_update", lambda self, body: {"ok": True, "tag": "1.17", "proven": True,
                                                                     "message": "Downloaded.", "relaunched": True,
                                                                     "app_said": "The app restarts itself."})
    stub(P, "ask_peer", lambda *a, **k: {"ok": True, "outcome": "delivered", "waits": "pc-busy", "message": "ftpsrv is on "
                                         "the PS5. Waits for the transfer to finish, then restarts it.",
                                         "steps": [{"k": "restart", "state": "queued", "why": "pc-busy", "msg": "w"}]})
    try:
        srv.queue._run_fetch(srv.queue.tasks["job-1"])
        first = S.download_status(srv, "job-1")
        S.pl_row_step(srv, "job-1", "ps5", {"k": "restart", "state": "done", "msg": "It runs the new copy."},
                      outcome="running", nxt="")
        then = S.download_status(srv, "job-1")
    finally:
        unstub()
    ok(first["result"]["message"].startswith("ftpsrv is on the PS5. Waits for") and first["result"].get("relaunched") is True
       and first["result"]["message"].endswith(" The app restarts itself.")
       and then["result"]["message"] == then["msg"] == "It runs the new copy."
       and then["result"]["outcome"] == then["result"]["per"]["ps5"]["outcome"] == "running",
       "last words: the final answer keeps the download's own facts, says when this app itself switches, and follows what a "
       "pending action did later", repr((first, then))[:700])


def t_waiting_row():
    """A download behind two running installs waits for its turn and says so; the moment it runs it does not."""
    srv = make_server()
    q = srv.queue
    q.max_parallel = 2
    for c in ("ps5", "ps4"):
        q.add({"name": c, "kind": "base", "lane": "install", "console": c})
        q.tasks[q.order[-1]]["state"] = "transferring"
        q.active.add(c)
    d = S.queue_fetch(srv, dict(FTP5), "update", {"deliver": 1}, then=[{"what": "deliver", "body": {"console": "ps5"}}],
                      targets=["ps5"])
    first = S.download_status(srv, d["job_id"])
    none = q._claim()
    q.tasks["job-1"]["state"] = "playable"
    q.active.discard("ps5")
    got = q._claim()
    second = S.download_status(srv, d["job_id"])
    q.tasks[d["job_id"]]["state"] = "playable"
    ok(none is None and first.get("waiting") is True and first.get("state") == "downloading"
       and (got or {}).get("id") == d["job_id"] and second.get("waiting") is False
       and S.download_status(srv, d["job_id"]).get("waiting") is False,
       "waiting: /api/download/status says which row only waits its turn", repr((none, first, second))[:500])


def t_update_joins_get():
    """An Update pressed while a Get of the same item runs makes that console's delivery an Update's - one
    that has not started; one under way or of another console stays what it was, and a Get that joins an
    Update changes nothing."""
    up = {"id": "x", "platform": "PS5", "console": "ps5", "mode": "update", "from": "updates", "confirm": 1}
    get = dict(up, mode="get", confirm=0)
    get["from"] = ""
    for label, at, first, second, want in (
            ("before its turn", 0, get, up, ("update", "updates", 1)),
            ("while its delivery runs", 1, get, up, ("get", "", 0)),
            ("a Get that joins an Update", 0, up, get, ("update", "updates", 1))):
        srv = make_server()
        it = {"id": "x", "platform": "PS5", "title": "X"}
        S.queue_fetch(srv, it, "get", {"deliver": 1}, then=[{"what": "deliver", "body": dict(first)},
                                                            {"what": "deliver", "body": dict(get, console="ps5b")}])
        t = srv.queue.tasks["job-1"]
        t["fetch"]["then_at"] = at
        r = S.queue_fetch(srv, it, "update", {"deliver": 1}, then=[{"what": "deliver", "body": dict(second)}])
        b = [e["body"] for e in t["fetch"]["then"]]
        ok(r.get("already_running") and len(b) == 2 and (b[0]["mode"], b[0]["from"], b[0]["confirm"]) == want
           and (b[1]["mode"], b[1]["from"]) == ("get", ""), "joined: %s" % label, repr(b))
    # ...AND THE WORKER SAYS WHICH ONE IT IS AT.
    srv = make_server()
    S.queue_fetch(srv, it, "get", {"deliver": 1}, then=[{"what": "deliver", "body": dict(get, console=c)}
                                                        for c in ("ps5", "ps4")])
    t, seen = srv.queue.tasks["job-1"], []

    def peer(p, a, body, timeout=900):
        if not seen:                                      # pressed during the first console's delivery
            S.queue_fetch(srv, it, "update", {"deliver": 1}, then=[{"what": "deliver", "body": dict(up, console=c)}
                                                                   for c in ("ps5", "ps4")])
        seen.append((body["console"], body["mode"]))
        return {"ok": True, "outcome": "delivered", "steps": []}
    stub(S._DetachedHandler, "_payloads_get", lambda self, body: {"ok": True, "tag": "1", "proven": True})
    stub(P, "ask_peer", peer)
    try:
        srv.queue._run_fetch(t)
    finally:
        unstub()
    ok(seen == [("ps5", "get"), ("ps4", "update")] and [e["body"]["mode"] for e in t["fetch"]["then"]] == ["get", "update"],
       "joined: pressed during the first console's delivery, the second one is the Update's and the first stays what it was",
       repr((seen, t["fetch"]["then"])))


def t_restart_never_cuts():
    """With updates.auto_restart on, the app does not restart into its new build while anything of its own is being
    done - the copy of our ELF, the next row's download, a folder copy, a hand-over under way - and defer_relaunch
    never shortens a wait. What only waits is written down, and holds nothing."""
    srv = make_server()
    ok(S.relaunch_held(None) == "" and S.relaunch_held(srv) == "", "restart: nothing under way holds nothing")
    stub(S.SERVED, "busy", lambda s: set())
    try:
        for st, held in (("queued", True), ("claimed", True), ("transferring", True), ("promoting", True), ("held", False),
                         ("playable", False), ("error", False), ("canceled", False)):
            srv = make_server()
            srv.queue.add({"name": "RetroArch", "kind": "base", "lane": "mount", "console": "ps5"})
            srv.queue.tasks["job-1"]["state"] = st
            ok(bool(S.relaunch_held(srv)) is held, "restart: a %s row %s" % (st, "holds it" if held else "does not"),
               S.relaunch_held(srv))
        # REWRITTEN 4.0.0: a waiting hand-over, restart or pack held it for as long as the table kept them. They are kept
        # on disk now and have no end, so a console that stays off would have kept the app on its old build.
        for kind in ("handover", "restart", "pack", "watch"):
            srv = make_server()
            S.pl_pending_add(srv, {"kind": kind, "fid": "ps5", "cid": "cid5", "item": "x", "title": "X"})
            waits = S.relaunch_held(srv)
            srv._pl_pending_busy = set(["ps5"])
            ok(waits == "" and "ps5" in S.relaunch_held(srv),
               "restart: a waiting %s does not hold it, one that is being done does" % kind, (waits, S.relaunch_held(srv)))
    finally:
        unstub()
    stub(S.SERVED, "busy", lambda s: {"c:\\x.pkg"})
    try:
        ok(S.relaunch_held(make_server()) != "", "restart: and neither does it cut off a file a console is reading from here")
    finally:
        unstub()
    # THE ARMED RESTART ITSELF, on a clock of its own: armed by our own row's Update, through the real worker.
    elf = _elf("PKG-MUTANT-SHOP-r.elf", b"\x20" * 500)
    fired, t0 = [], [0.0]
    real = S.schedule_relaunch
    srv = make_server()
    srv.cfg = dict(CFG, updates={"auto_restart": True})
    srv.queue.cfg = srv.cfg
    state = {"copying": False}

    def install_ours(b, cfg, it, log=None, src=None):
        state["copying"] = True
        time.sleep(0.5)
        state["copying"] = False
        srv._pl_pending_busy = set(["ps5"])                   # a look at that console is at something
        return True, "/data/pldmgr/x"
    ours = dict(OURS5, repo="x/shop")
    S._relaunching, S._relaunch_timer = False, None
    stub(S, "RELAUNCH_LOOK_S", 0.02)
    stub(S, "relaunch_self", lambda port, log=None: fired.append((time.monotonic() - t0[0], state["copying"],
                                                                  srv.queue.tasks["job-1"]["state"],
                                                                  sorted(srv._pl_pending_busy))))
    stub(S, "schedule_relaunch", lambda port, log=None, delay=8.0, srv=None: real(port, log=log, delay=0.15, srv=srv))
    stub(S, "update_own_exe", lambda cfg, rel, log=None: (True, "The app was updated."))
    stub(S, "VERSION", "4.0.0")
    stub(S.SERVED, "busy", lambda s: set())
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = ours_ps5()
    for k, v in dict(ours_extra(elf), console_state=fake_console_state, console_json=Ps5Says(), live_catalog=catalogue([ours]),
                     local_path=lambda c, i: elf, install_ours=install_ours, running_exe=lambda: "C:\\x\\a.exe",
                     console_record=lambda *a, **k: True, known_versions=lambda root=None: {},
                     upstream_lanes=lambda i, force=False, token="", max_age=0: (
                         {"tag": "v4.0.1", "assets": [{"name": "PKG-MUTANT-SHOP.elf", "size": 5, "digest": ""}]}, []),
                     pick_asset=lambda rel, i: rel["assets"][0],
                     ask_peer=lambda p, a, body, timeout=900: _doc(S._DetachedHandler(srv)._payloads_deliver(body))).items():
        stub(P, k, v)
    stub(S._DetachedHandler, "_pl_proves_here", lambda self, i, rel, a: True)
    stub(S._DetachedHandler, "_pl_reregister", lambda self: None)
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_update({"id": ours["id"], "platform": "PS5", "async": 1, "deliver": 1,
                                                           "console": "ps5", "from": "updates"}))
        t0[0] = time.monotonic()
        srv.queue._run_fetch(srv.queue.tasks[d["job_id"]])
        done_at = time.monotonic() - t0[0]
        time.sleep(0.4)
        waited = list(fired)
        srv._pl_pending_busy.clear()
        freed = time.monotonic() - t0[0]
        for _ in range(100):
            if fired:
                break
            time.sleep(0.02)
        msg = S.download_status(srv, "job-1")["result"]
        ok(not waited and len(fired) == 1 and fired[0][1:] == (False, "playable", []) and done_at >= 0.5
           and fired[0][0] >= freed + 0.1,
           "restart: our own ELF's copy and what is being done on a console both finish first; then it restarts, once, "
           "after a quiet moment", repr((waited, fired, done_at, freed)))
        ok(msg.get("relaunched") is True and "restarts itself when its work is done" in msg.get("message", ""),
           "...and the press says that it will", repr(msg)[:400])
        # A LONGER WAIT IS NEVER CUT SHORT.
        S._relaunching, S._relaunch_timer = False, None
        del fired[:]
        real(8710, delay=0.4)
        S.defer_relaunch(1.2)
        S.defer_relaunch(0.05)
        time.sleep(0.6)
        early = list(fired)
        for _ in range(200):
            if fired:
                break
            time.sleep(0.02)
        ok(not early and len(fired) == 1, "restart: defer_relaunch never shortens a longer delay", repr((early, fired)))
    finally:
        try:
            S._relaunch_timer.cancel()
        except AttributeError:
            pass
        S._relaunching, S._relaunch_timer = False, None
        S._relaunch["srv"] = None
        unstub()


def t_update_puts_nothing_new():
    """An Update of an item only this PC has brings this PC's copy up and installs nothing on the console that never had
    it, and says so; a console that has it, one that cannot be asked, one that cannot tell, and Get are as
    before."""
    pkg = os.path.join(_TMP, "IV0000-DOLP00001_00-DOLPHINPS4000000.pkg")
    with io.open(pkg, "wb") as f:
        f.write(b"\x7fCNT" + b"\x01" * 4092)
    dol = {"id": "DOLP00001", "kind": "homebrew", "platform": "PS4", "title_id": "DOLP00001", "file": os.path.basename(pkg),
           "asset": "DOLP00001", "size": 4096, "version": "04.16", "version_from": "", "shape": "pkg", "ext": ".pkg",
           "port": 0, "app_version": "04.16", "have": True, "sha256": P.sha256(pkg), "repo": "a/dolphin",
           "title": "DolphinPS4"}
    none = api2_answer("PS4", "cid4", {"apps": []})
    got = []
    d, row, st, srv = pressed(dol, "v04.99", none, Ps5Says(), pkg, con="ps4", install=got)
    p = page_says([_case(dol, (d, row, st, srv))])[0]
    ok(not got and tids(d) == [] and row["phb"]["outcome"] == "downloaded" and row["state"] == "playable"
       # (REWRITTEN 4.0.0: the sentence ended "- only this PC's copy is updated": whose folder took it is no console's news.)
       and st["result"]["message"] == "DolphinPS4 v04.99 is already on this PC. The PS4 does not have it, so nothing was "
       "put on it." and p.get("toasts") == [[st["result"]["message"], "ok"]] and p.get("taken") is True,
       "not held: nothing is installed on a PS4 that never had it; this PC's copy is updated and the row says so",
       repr((got, d, st, p))[:700])
    for mode in ("get", "update"):
        del got[:]
        ans = none if mode == "get" else api2_answer("PS4", "cid4", {"apps": ["DOLP00001"]})
        srv = make_server(apps4=[] if mode == "get" else [{"title_id": "DOLP00001", "app_ver": "04.16", "install_status": 0}])
        d, row, st, srv = pressed(dol, "v04.99", ans, Ps5Says(), pkg, con="ps4", install=got, srv=srv, mode=mode)
        ok(len(got) == 1 and tids(d) == ["ps4"] and st["result"]["outcome"] == "delivered",
           "...while %s installs it" % ("Get" if mode == "get" else "an Update of one it has"), repr((got, d))[:400])
    # WHAT "DOES NOT HAVE IT" NEEDS TO BE KNOWN FROM.
    b = FakeBridge2({"ip": "10.250.0.5", "name": "PS5"}, "PS5")
    h = S._DetachedHandler(make_server())

    def absent(it, ans, bridge=b):
        cst = P.parse_console_doc(json.loads(json.dumps(ans)))
        return h._pl_known_absent(bridge, it, cst, P.console_facts(it, cst, []))
    empty, has = api2_answer("PS5", "cid5", {}), ps5_runs("ftpsrv", "ec" * 32)
    noapps = api2_answer("PS5", "cid5", {})
    noapps["state"].pop("apps")
    old = dict(empty, api=1)
    runs_only = api2_answer("PS5", "cid5", {"live": ["ftpsrv.elf"], "live_x": [{"n": "ftpsrv", "pid": 3}],
                                            "live_asked": ["ftpsrv"]})

    class Dirs(FakeBridge2):
        def __init__(self, names):
            FakeBridge2.__init__(self, {"ip": "x", "name": "PS5"}, "PS5")
            self.names = names

        def fs_list(self, path, timeout=0):
            return [{"name": x, "dir": True} for x in self.names] if path == "/data/prosperoeden/launchers" else []
    seen = [absent(FTP5, empty), absent(FTP5, has), absent(FTP5, runs_only), absent(FTP5, old),
            absent(dict(dol, platform="PS5"), empty), absent(dict(dol, platform="PS5"), noapps),
            absent(dict(FTP5, place="/data/x.zip"), empty), absent(dict(FTP5, ours=True), empty), absent(PLD, empty),
            absent(PACKIT, empty, Dirs(["other"])), absent(PACKIT, empty, Dirs(["switch-ui"])), absent(PACKIT, empty, Dirs([]))]
    ok(seen == [True, False, False, False, True, False, False, False, False, True, False, False],
       "not held: absent is only what that console's own answer proves - not what it does not list, or was not asked", seen)


PORP = {"id": "PPSA99764", "kind": "homebrew", "platform": "PS5", "title_id": "PPSA99764", "file": "PPSA99764", "asset": "PPSA99764",
        "size": 900, "version": "5.0", "version_from": "release", "shape": "folder", "ext": "", "port": 0,
        "app_version": "05.000.000", "have": True, "repo": "a/porpoise", "title": "Porpoise"}


def t_update_absent_proven():
    """What an Update needs before it passes a console over: a folder app that is there and not registered, a list the
    console cut short and an app without an id are not "it does not have it" - a data pack whose app is not
    there is. And what the press says when another console of the platform gets it."""
    zp = os.path.join(_TMP, "Porpoise-6.0.zip")
    with io.open(zp, "wb") as f:
        f.write(b"PK\x03\x04" + b"\x01" * 900)
    there = api2_answer("PS5", "cid5", {"apps_fp": [{"t": "PPSA99764", "root": "/data/homebrew", "s": 5, "m": 1, "sha": "ab" * 32,
                                                     "rv": "v5.0"}]})
    got = []
    d, row, st, _srv = pressed(PORP, "v6.0", there, Ps5Says(), zp, bridge=FakeBridge2, install=got)
    ok(tids(d) == ["ps5"] and len(got) == 1 and st["result"]["outcome"] == "delivered",
       "not held: a folder app that is on the PS5 and not registered there yet is delivered", repr((d, got, st))[:600])
    h = S._DetachedHandler(make_server())

    def absent(it, bridge=None, **top):
        cst = P.parse_console_doc(json.loads(json.dumps(api2_answer("PS5", "cid5", {}, **top))))
        return h._pl_known_absent(bridge or FakeBridge2({"ip": "x", "name": "PS5"}, "PS5"), it, cst, P.console_facts(it, cst, []))
    cut = [(it["id"], k) for it, lists in ((PORP, ("apps", "apps_fp", "kept")), (FTP5, ("have", "pm", "gh", "live", "live_x")))
           for k in lists if absent(it, truncated=[k])]
    ok(not cut and absent(PORP) and absent(FTP5) and absent(PORP, truncated=["vfile", "pm"]) and absent(FTP5, truncated=["kept"]),
       "not held: nothing is taken for absent from a list the console says it cut", cut)
    ok(absent(dict(PORP, title_id="")) is False, "not held: ...nor an app without a title id, which no list can name")
    # A DATA PACK ON A PS5 THAT DOES NOT HAVE ITS APP.
    zp = os.path.join(_TMP, "SwitchLauncher-1.005.000.zip")
    with io.open(zp, "wb") as f:
        f.write(b"PK\x03\x04" + b"\x22" * 900)
    pack = dict(PACKIT, sha256=P.sha256(zp))

    class Data(FakeBridge2):
        """/data holds `names`; the app's own folder holds an empty launchers folder."""
        names, cut = ["pkg-mutant-shop"], False

        def fs_list(self, path, timeout=0):
            rows = S._FsListing([{"name": x, "dir": True} for x in self.names] if path == "/data" else [])
            rows.truncated = self.cut
            return rows

        def fs_read(self, path, timeout=0):
            return None

        def fs_mkdir(self, p):
            return True

    class Eden(Data):
        names = ["pkg-mutant-shop", "prosperoeden"]

    class Cut(Data):
        cut = True

    class Dead(Data):
        def fs_list(self, path, timeout=0):
            raise OSError("no answer")
    ans = ps5_runs("x", "ec" * 32, live=False)
    d, row, st, srv = pressed(pack, "v1.005.000", ans, Ps5Says(), zp, bridge=Data, items=[pack, EDEN])
    p = page_says([_case(pack, (d, row, st, srv))])[0]
    ok(tids(d) == [] and row["phb"]["outcome"] == "downloaded" and row["state"] == "playable"
       and st["result"]["message"].endswith(" The PS5 does not have it, so nothing was put on it.")
       and [x[1] for x in p.get("toasts") or []] == ["ok"],
       "not held: a data pack is nothing for a PS5 that does not have its app - and no failed row", repr((d, row, st, p))[:700])
    stub(P, "live_catalog", catalogue([pack, EDEN]))
    try:
        seen = [absent(pack, B({"ip": "x", "name": "PS5"}, "PS5")) for B in (Data, Eden, Cut, Dead)]
        off = Data({"ip": "x", "name": "PS5"}, "PS5")
        off.fs_list = lambda path, timeout=0: seen.append(path)
        cst = dict(P.parse_console_doc(json.loads(json.dumps(api2_answer("PS5", "cid5", {})))), answered=False)
        seen.append(h._pl_known_absent(off, pack, cst, P.console_facts(pack, cst, [])))
    finally:
        unstub()
    ok(seen == [True, False, False, False, False],
       "not held: ...proven by a whole listing of /data without that app, and by nothing less - a console that is off is not "
       "asked for one", seen)
    # ANOTHER PS5 OF THE SAME PRESS.
    sel = _elf("shadowmountplus-n.elf", b"\x15" * 900)
    smp = dict(SMP, sha256=P.sha256(sel))

    def two(it, src, tag, second, cat=None, more=None):
        srv = make_server()
        srv.fleet.consoles = list(srv.fleet.consoles) + [{"id": "ps5b", "name": "Living room", "ip": "10.250.0.6", "platform": "ps5",
                                                          "console_id": "cid6"}]
        srv.fleet.bridges["ps5b"] = FakeBridge2(srv.fleet.consoles[-1], "PS5")
        docs = {"10.250.0.5": api2_answer("PS5", "cid5", {}), "10.250.0.6": dict(second, console="cid6")}
        return pressed(it, tag, docs["10.250.0.5"], Ps5Says(apply={"restart": "started", "rid": 3}), src, srv=srv, bridge=FakeBridge2,
                       cat=cat, more=more, extra={"console_state": lambda ip, timeout=6.0, **kw: P.parse_console_doc(
                           json.loads(json.dumps(docs[ip]))) if ip in docs else None})
    for more, said in (({"also": ["ps5b"]}, " The PS5 does not have it, so nothing was put on it."),
                       ({"also": ["cid6"]}, " The PS5 does not have it, so nothing was put on it."),
                       ({"console": "all"}, "")):     # ("all" names no console whose absence is said - as in 4.0.2)
        d, row, st, _srv = two(smp, sel, "1.7beta7", ps5_runs("shadowmountplus", "ec" * 32), more=more)
        ok(tids(d) == ["ps5b"] and st["result"]["message"] == "ShadowMountPlus is running the new copy on the Living room."
           + said, "not held: another PS5 the press adds (%s) gets it" % sorted(more.items()), repr((d, st["result"]))[:600])
    # ...and one the press does not add gets nothing (4.0.3: it was every PS5 that holds it - the Update pressed on one
    # console's tab went to the other one as well).
    d, row, st, _srv = two(smp, sel, "1.7beta7", ps5_runs("shadowmountplus", "ec" * 32))
    ok(tids(d) == [] and st["result"]["message"] == "ShadowMountPlus 1.7beta7 is already on this PC. The PS5 does not have "
       "it, so nothing was put on it." and not any(s.get("console") == "ps5b" for s in row["phb"]["steps"]),
       "not held: a press for one PS5 puts nothing on another that has it", repr((d, st["result"]))[:600])
    kel = _elf("kstuff-n.elf", b"\x01" * 100 + b"Kstuff Lite" + b"\x00" * 40)
    kst = dict(KLITE, sha256=P.sha256(kel))
    d = two(kst, kel, "v1.12", _kslot(NG_SHA), cat=catalogue_k([kst, KNG]), more={"also": ["ps5b"]})[0]
    ok(not d.get("ok") and not d.get("job_id") and d.get("error_code") == "slot-other-project"
       and [s.get("msg") for s in d.get("steps") or [] if s.get("why") == "not-held"]
       == ["The PS5 does not have it, so nothing was put on it"],
       "not held: ...nor when the press is refused and nothing is downloaded at all", repr(d)[:600])
    # A LATER PRESS THAT JOINS THE ROW: a Get for the console it was not put on, or one for another.
    for con, want in (("ps5", []), ("ps5b", ["The PS5 does not have it, so nothing was put on it"])):
        srv = make_server()
        S.queue_fetch(srv, smp, "update", {"deliver": 1}, then=[], steps=[
            {"k": "deliver", "console": "ps5", "state": "skipped", "why": "not-held", "msg": "The PS5" + S._PHB_NOT_HELD}])
        S.queue_fetch(srv, smp, "get", {"deliver": 1}, then=[{"what": "deliver", "body": {"console": con}}], targets=[con])
        phb = srv.queue.tasks["job-1"]["phb"]
        ok([s.get("msg") for s in phb["steps"]] == want and phb["targets"] == [con],
           "not held: a Get for %s that joins the row corrects its step" % con, repr(phb)[:400])


def t_final_answer_always():
    """The row's final answer is never the download's own "ok" when what came after it did not end: the replayed press
    that did not answer, one that was refused, and a worker that stopped."""
    it = {"id": "smp", "platform": "PS5", "title": "ShadowMountPlus", "kind": "payload"}
    here = {"ok": True, "tag": "1.7", "sha256": "cd" * 32, "message": "ShadowMountPlus 1.7 is already on this PC.", "skipped": True,
            "proven": True}

    def run(then, answer, dl=here):
        """One press's row through the queue's own worker loop: /api/download/status and the row."""
        srv = make_server()
        S.queue_fetch(srv, it, "get", {}, then=then)
        q, jobs = srv.queue, [srv.queue.tasks["job-1"]]

        class Stop(Exception):
            pass

        def claim():
            if not jobs:
                raise Stop()
            return jobs.pop()

        def peer(p, a, body, timeout=900):
            if isinstance(answer, Exception):
                raise answer
            return answer
        stub(S._DetachedHandler, "_payloads_get", lambda self, body: dl)
        stub(P, "ask_peer", peer)
        q._claim, q._note_unplugged = claim, lambda job: None
        try:
            q._worker()
        except Stop:
            pass
        finally:
            unstub()
        return json.loads(json.dumps(S.download_status(srv, "job-1"), default=str)), srv.queue.tasks["job-1"]

    def shape(r):
        return [(r or {}).get(k) for k in ("ok", "outcome", "message", "error_code", "per")]
    press = [{"what": "run", "body": {"id": "smp", "console": "ps5"}}]
    st, t = run(press, None)
    lost = "Downloaded, but the next step did not answer - press the tile again"
    ok(st["state"] == "error" and st["msg"] == lost and shape(st["result"]) == [False, "failed", lost, "no-answer", {}]
       and st["result"].get("tag") == "1.7",
       "final answer: a replayed Run that did not answer is no 'already on this PC'", repr(st)[:500])
    p = page_says([{"it": dict(it, con=None), "d": {"ok": True, "job_id": "job-1", "lane": "fetch"}, "row": None, "st": st}])[0]
    ok(p.get("toasts") == [[lost, "err"]], "...and the press says that", repr(p))
    st, t = run(press, {"ok": False, "message": "The PS5 is not answering."})
    ok(st["state"] == "error" and shape(st["result"]) == [False, "failed", "The PS5 is not answering.", "", {}],
       "final answer: ...and one that was refused has that press's own words", repr(st)[:500])
    st, t = run(press, {"ok": True, "ran": True, "message": "ShadowMountPlus was started."})
    ok(st["state"] == "done" and shape(st["result"]) == [True, "running", "Downloaded. ShadowMountPlus was started.", "", {}]
       and st["result"].get("ran") is True, "final answer: ...and one that ran says so in the same words as the row", repr(st)[:500])
    stopped = "This one stopped unexpectedly \u2014 press retry to try it again"
    for label, then, dl in (("during a Run", press, here), ("during a delivery", [{"what": "deliver", "body": {"console": "ps5"}}], here)):
        st, t = run(then, RuntimeError("boom"), dl)
        ok(st["state"] == "error" and st["msg"] == stopped and shape(st["result"]) == [False, "failed", stopped, "crashed", {}]
           and "boom" in t.get("detail", "") and (t.get("phb") or {}).get("outcome") == "failed",
           "final answer: a worker that stopped %s" % label, repr((st, t.get("phb")))[:500])
    st, t = run([], None, dl="nothing")
    ok(st["state"] == "error" and shape(st["result"])[:2] == [False, "failed"] and st["result"]["message"] == st["msg"],
       "final answer: a download that did not say what happened", repr(st)[:300])


def t_restart_waits_for_requests():
    """An armed restart waits for what is done inside its own request and is no queue row: a tile's Send, and a file being
    added from a phone. Over HTTP, with the real clock."""
    import http.client
    import socket as _socket
    from http.server import ThreadingHTTPServer
    root = tempfile.mkdtemp(prefix="pms-posts-", dir=_TMP)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    srv.cfg = dict(CFG, payloads={"root": root}, library={"main_root": root, "local_paths": [root]})
    srv.queue = make_server().queue
    srv.handle_error = lambda *a: None                        # (the phone that goes away, below)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    fired, gate = [], threading.Event()

    def until(fn, secs=10.0):
        end = time.monotonic() + secs
        while not fn() and time.monotonic() < end:
            time.sleep(0.01)
        return fn()

    def arm():
        S._relaunching, S._relaunch_timer = False, None
        del fired[:]
        S.schedule_relaunch(8710, delay=0.15, srv=srv)
    stub(S, "RELAUNCH_LOOK_S", 0.02)
    stub(S, "relaunch_self", lambda port, log=None: fired.append(S.relaunch_held(srv)))
    stub(S.SERVED, "busy", lambda s: set())
    stub(S.Handler, "_payloads_act", lambda self, what, body: (gate.wait(20), self._json({"ok": True, "what": what}))[1])
    stub(S, "_bridge_for", lambda *a, **k: None)
    try:
        said = []

        def press():
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
            c.request("POST", "/api/payloads/send", body=b'{"id":"ftpsrv"}', headers={"Content-Type": "application/json"})
            said.append(json.loads(c.getresponse().read().decode("utf-8")))
            c.close()
        th = threading.Thread(target=press, daemon=True)
        th.start()
        held = until(lambda: S.relaunch_held(srv))
        arm()
        time.sleep(0.6)
        early = list(fired)
        gate.set()
        th.join(20)
        until(lambda: fired)
        ok(not early and fired == [""] and said == [{"ok": True, "what": "send"}] and "/api/payloads/send" in str(held),
           "restart: a tile's Send is finished before the app restarts", repr((early, fired, said, held)))
        # A PHONE ON A SLOW LINE: half of its file is here.
        body = b"\x7fELF\x02\x01\x01\x09" + b"\0" * 8 + b"\x03\0\x3e\0" + b"\x31" * 200000

        def phone(part):
            c = _socket.create_connection(("127.0.0.1", port), timeout=30)
            c.sendall(("POST /api/payloads/add?name=phone.elf&platform=PS5 HTTP/1.1\r\nHost: 127.0.0.1:%d\r\nX-PMS-Request: 1\r\n"
                       "Content-Type: application/octet-stream\r\nContent-Length: %d\r\n\r\n" % (port, len(body))).encode("ascii"))
            c.sendall(body[:part])
            return c
        c = phone(120000)
        held = until(lambda: S.relaunch_held(srv))
        arm()
        time.sleep(0.6)
        early = list(fired)
        c.sendall(body[120000:])
        ans = b""
        while True:
            b = c.recv(65536)
            if not b:
                break
            ans += b
        c.close()
        until(lambda: fired)
        ok(not early and fired == [""] and b" 200 " in ans.split(b"\r\n", 1)[0] and "/api/payloads/add" in str(held)
           and os.path.isfile(os.path.join(root, "Payloads", "PS5", "phone", "phone.elf")),
           "restart: a file being added is here whole before the app restarts", repr((early, fired, held, ans[-300:])))
        c = phone(120000)
        until(lambda: S.relaunch_held(srv))
        c.close()
        ok(until(lambda: not S.relaunch_held(srv)), "restart: ...and a phone that went away holds nothing", S.relaunch_held(srv))
    finally:
        gate.set()
        with S._relaunch_lock:
            if S._relaunch_timer is not None:
                S._relaunch_timer.cancel()
            S._relaunching, S._relaunch_timer = False, None
            S._relaunch["srv"] = None
        unstub()
        srv.shutdown()
        srv.server_close()
        P._live["sig"] = None


def t_own_payload_again():
    """A PAYLOAD OF THE USER'S OWN, IN NO CATALOGUE, THAT RUNS (4.0.0). Its console has no row to restart it by. One
    whose program gives its process no name is started again there - its apply says that it holds no start
    back - so Send again and Run start this PC's build; one that is listed by its name is stopped by exactly that
    name, from here, and its new build started. Nothing else is started because an apply says that it does not
    run."""
    elf = _elf("mytool.elf", b"\x44" * 300)
    mine = {"id": "mytool", "kind": "payload", "platform": "PS5", "file": "mytool.elf", "title": "mytool", "version": "",
            "version_from": "", "shape": "elf", "port": 0, "have": True, "curated": False, "curated_key": "", "repo": None,
            "size": os.path.getsize(elf), "sha256": P.sha256(elf)}
    slot = "/data/pldmgr/payloads/local/mytool/mytool.elf"
    says = {"unnamed": {"ok": True, "staged": slot, "restart": "skipped", "rid": 0, "why": "not-running", "running": False,
                        "steps": [{"k": "note", "state": "done"}, {"k": "stage", "state": "done"}]}}
    says["named"] = dict(says["unnamed"], why="not-in-catalogue", running=True)
    out = {}
    for how in ("unnamed", "named"):
        for what in ("send", "run"):
            ran = []
            d, srv, c = on_ps5(ps5_runs("mytool", "ee" * 32), Ps5Says(place=says[how]), [mine], elf, "_payloads_act",
                               (what, {"id": "mytool", "platform": "PS5", "console": "ps5", "confirm": 1}), bridge=FakeBridge2,
                               extra={"console_record": lambda ip, **k: ran.append((k.get("ran"), k.get("sha"), k.get("path"))) or True})
            b5 = srv.fleet.bridges["ps5"]
            out[how, what] = (d, list(b5.pm.loaded), [w[0] for w in b5.writes], [r for r in ran if r[0]], list(b5.restarts))
    for what in ("send", "run"):
        d, loaded, writes, ran, restarts = out["unnamed", what]
        ok(d.get("ok") and d.get("message") == "Sent mytool to the PS5." and loaded == [slot] and writes
           and ran == [(True, P.sha256(elf), slot)] and not restarts,
           "own: %s of a tool that runs without a name of its own puts this PC's build there and starts it" % what,
           repr(out["unnamed", what])[:500])
    # REWRITTEN 4.0.0: one listed by its name was sent and not started ("the new one starts after the console restarts"), and
    # its Run did nothing. Its process has a name of its own, so it is stopped by that and the new build started.
    for what in ("send", "run"):
        d, loaded, writes, ran, restarts = out["named", what]
        ok(d.get("ok") and d.get("restarted") is True and d.get("message") == "Sent mytool and restarted it." and not loaded
           and restarts == [("mytool", slot)] and writes and ran == [(True, P.sha256(elf), slot)],
           "own: %s of one the console lists by its name puts this PC's build there and restarts exactly it" % what,
           repr(out["named", what])[:500])
    # ...AND THAT ANSWER STARTS NOTHING ELSE: a HEN is never loaded twice because one list could not be read
    hen = dict(mine, id="hen-x", title="HEN X", curated=True, curated_key="hen-x", layer="jailbreak")
    d, srv, c = on_ps5(ps5_runs("mytool", "ee" * 32), Ps5Says(place=says["unnamed"]), [hen], elf, "_payloads_act",
                       ("send", {"id": "hen-x", "platform": "PS5", "console": "ps5", "confirm": 1}), bridge=FakeBridge2)
    ok(d.get("ok") and not srv.fleet.bridges["ps5"].pm.loaded, "own: ...while one of the catalogue's is started by no such answer",
       repr(d)[:400])


def t_ready_running_hen():
    """A jailbreak-layer payload that runs - or was loaded this boot and leaves no process (`stays`) - and is not in the
    autoload is never told to be started again - on the PC as on the page - and the row's sentence says what
    switches it."""
    elf = _elf("onionhen-r.elf", b"\x33" * 300)
    hen = dict(SMP, id="onionhen", file="onionhen.elf", title="OnionHEN", layer="jailbreak", game_guard=False, port=0,
               sha256=P.sha256(elf))
    up = {"id": "onionhen", "platform": "PS5", "console": "ps5", "tag": "v2", "sha": P.sha256(elf), "mode": "update"}
    out = {}
    for label, live, auto in (("runs", True, False), ("autoload", True, True), ("stopped", False, False)):
        ans = ps5_runs("onionhen", "ec" * 32, live=live)
        if auto:
            ans["state"]["autoload"] = ["onionhen"]
        out[label] = on_ps5(ans, Ps5Says(), [hen], elf, "_payloads_deliver", up)[0]
    said = dict((k, (v.get("ready") or {}).get("say", "")) for k, v in out.items())
    ok(said == {"runs": "", "autoload": "phb_upd_next_boot", "stopped": "phb_upd_ready_tile"}
       and "from its tile" not in out["runs"]["message"] and out["runs"]["next"] == "restart-console"
       and out["runs"]["message"] == "OnionHEN is on the PS5. It is still running the old copy - the new one starts after the "
       "console restarts.", "ready: a HEN that runs is not told 'start it from its tile'", repr((said, out["runs"]))[:600])
    L = _LANES.get("L") or (page_says([]) and None) or _LANES["L"]
    o = L.case(_LANES["page"], "OUT.r=[true,false].map(function(run){ return phbReadySaid(%s,{running:run},'idle','v2'); });"
               % json.dumps(hen))
    pc = [(out[k].get("ready") or {}).get("msg", "") for k in ("runs", "stopped")]
    ok(o.get("r") == pc, "...and the page's own lane says the same", repr((o, pc)))
    stays = dict(hen, id="hyperhen", file="hyperhen.elf", title="HyperHEN", stays="boot")
    got = []
    for since in (0, 90000):                             # loaded this boot, and before the last start of the console
        ans = ps5_runs("hyperhen", "ec" * 32, live=False)
        ans["state"]["ran"] = [{"n": "hyperhen", "sha": "bb" * 32, "rv": "old", "path": "/x", "at": 1, "up": 1, "by": "run",
                                "boot": ans["boot"] - since, "now": not since}]
        d = on_ps5(ans, Ps5Says(), [stays], elf, "_payloads_deliver", dict(up, id="hyperhen"))[0]
        got.append([(d.get("ready") or {}).get("say", ""), d.get("next"), "from its tile" in d["message"]])
    o = L.case(_LANES["page"], "OUT.r=[true,false].map(function(on){ return phbReadySaid(%s,{running:false,ran_boot:on},'idle','v2'); });"
               % json.dumps(stays))
    ok(got == [["", "restart-console", False], ["phb_upd_ready_tile", "", True]] and o.get("r") == pc,
       "ready: ...nor is one that was loaded this boot and leaves no process, on either", repr((got, o))[:600])


def t_watch_waits_for_the_act():
    """A row the console keeps goes when its act STARTS. While the console restarts that payload or unpacks that pack, the
    Queue row says it is being done - and it ends with the act's own ending, done or failed with the
    console's words."""
    elf = _elf("ftpsrv-v.elf", b"\x21" * 500)
    esha = P.sha256(elf)
    ftp = dict(FTP5, sha256=esha)
    base = {"cid": "cid5", "fid": "ps5", "kind": "watch", "platform": "PS5", "job": "job-1"}

    def look(act, answer, says, item, ver="1.004.000"):
        srv = make_server()
        k = "restart" if act["act"] == "restart" else "unpack"
        srv.queue.add({"name": "x", "kind": "fetch", "lane": "fetch", "console": "", "phb": {
            "item": item["id"], "platform": "PS5", "targets": ["ps5"], "steps": [
                {"k": k, "state": "queued", "console": "ps5", "why": "game-running", "msg": "w"}],
            "per": {"ps5": {"outcome": "delivered", "next": "", "staged_how": "", "helper": "", "waits": "x"}},
            "outcome": "delivered", "next": "", "staged_how": "", "helper": ""}})
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = answer
        S.pl_pending_add(srv, dict(base, item=item["id"], title=item["title"], **act))
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", says)
        stub(P, "live_catalog", catalogue([item]))
        stub(P, "local_path", lambda cfg, it: elf)
        stub(S.pcfolders, "test_mode", lambda: False)
        stub(S._DetachedHandler, "_pl_pack_version", lambda self, b, it: ver)
        stub(P.time, "sleep", lambda s: None)
        try:
            S.pl_pending_tick(srv, start=lambda fn: fn())
        finally:
            unstub()
        phb = srv.queue.tasks["job-1"]["phb"]
        return bool(pend(srv)), step_of(phb, k), phb
    act = {"act": "restart", "stem": "ftpsrv", "seen": {"boot": 1792888611, "rid": 6, "job": None}}

    def ps5(live, *rs):
        return ps5_runs("ftpsrv", esha, live=live, restarts=[dict(zip(("id", "n", "state", "why", "at"), r)) for r in rs])
    left, st, phb = look(act, ps5(False, (7, "ftpsrv", "doing", "", 1)), Ps5Says(), ftp)
    ok(left and st.get("state") == "doing" and phb["per"]["ps5"]["outcome"] == "delivered",
       "followed: the old copy is stopped and the new one not up yet - still being done, not 'it is not running'",
       repr((left, phb))[:400])
    left, st, phb = look(act, ps5(True, (7, "ftpsrv", "done", "", 1)), Ps5Says(), ftp)
    ok(not left and st.get("state") == "done" and phb["outcome"] == "running", "followed: ...done when the console says done",
       repr(phb)[:400])
    said = Ps5Says(rid={"state": "failed", "why": "did-not-come-back", "msg": "It was stopped and did not start again"})
    left, st, phb = look(act, ps5(False, (7, "ftpsrv", "failed", "did-not-come-back", 1)), said, ftp)
    ok(not left and st == {"k": "restart", "state": "error", "why": "did-not-come-back", "console": "ps5",
                           "msg": "It was stopped and did not start again."} and said.asked("/api/payloads/restarted", id="7"),
       "followed: ...and one that failed ends in the console's own words", repr((left, st, said.calls))[:400])
    left, st, phb = look(act, ps5(False, (5, "ftpsrv", "failed", "x", 1), (9, "other", "doing", "", 1)), Ps5Says(), ftp)
    ok(not left and st.get("state") == "skipped" and "not running" in st.get("msg", ""),
       "followed: an earlier restart of it, or another payload's, is not this one's", repr((left, st)))
    # ...AND THE SAME START OF THE CONSOLE READS A SECOND OFF FROM ONE ANSWER TO THE NEXT: its restarts still count from
    # where they were. After another start they begin at 1 again, and every one is new.
    got = []
    for off in (-1, 1, 5000):
        ans = ps5(False, (5, "ftpsrv", "failed", "x", 1))
        ans["boot"] += off
        left, st, phb = look(act, ans, Ps5Says(), ftp)
        got.append((left, st.get("state"), st.get("why")))
    ok([g[1] for g in got] == ["skipped", "skipped", "error"],
       "followed: ...also when the console's boot mark reads a second off - and after another start of it, every row is new", repr(got))
    pack = dict(PACKIT)
    pact = {"act": "pack", "stem": "switchlauncher", "was": "1.004.000", "seen": {"boot": 1792888611, "rid": 0, "job": 8}}

    def job(jid, state, ended=0, err=""):
        return ps5_runs("x", esha, live=False, job={"id": jid, "state": state, "item": "switchlauncher", "platform": "PS5",
                                                    "pct": 40, "ended": ended, "err": err})
    left, st, phb = look(pact, job(9, "installing"), Ps5Says(), pack)
    ok(left and st.get("state") == "doing", "followed: a pack at 40 % is still being put in place", repr((left, st)))
    left, st, phb = look(pact, job(9, "done", 5), Ps5Says(), pack, ver="1.004.000")
    ok(not left and st.get("state") == "done", "followed: ...and in place when its own job says so - the same number again too",
       repr((left, st)))
    left, st, phb = look(pact, job(9, "error", 5, "The pack does not fit on the console."), Ps5Says(), pack)
    ok(not left and st.get("state") == "error" and st.get("msg") == "The pack does not fit on the console."
       and phb["outcome"] == "failed", "followed: ...or failed, in that job's words", repr((left, phb))[:400])
    left, st, phb = look(pact, job(8, "done", 5), Ps5Says(), pack)
    ok(not left and st.get("state") == "skipped", "followed: the job it had before is not this one's", repr((left, st)))
    # ...AND A ROW LEFT TO THE CONSOLE REMEMBERS WHAT CAME BEFORE IT.
    smp_elf = _elf("shadowmountplus-v.elf", b"\x15" * 900)
    ans = ps5_runs("shadowmountplus", "ec" * 32, game="PPSA01234", restarts=[{"id": 4, "n": "ftpsrv", "state": "done"}])
    d, srv, says = on_ps5(ans, Ps5Says(apply=DEFERRED), [dict(SMP, sha256=P.sha256(smp_elf))], smp_elf, "_payloads_deliver",
                          {"id": "shadowmountplus", "platform": "PS5", "console": "ps5", "tag": "2", "mode": "update"})
    ok([a.get("seen") for a in pend(srv)] == [{"boot": 1792888611, "rid": 4, "job": None}],
       "followed: ...which is kept when the row is left to it", repr(pend(srv)))


def t_row_state_follows():
    """A row that has ended and is written to later reads what became of it: a pack the console put in place by itself
    and could not is an error with its Retry, as it is when the row's own end says so - not a finished one whose
    words say failed. One still at work, queued again or stopped keeps its own state."""
    def left(*cons):
        srv = make_server()
        S.queue_fetch(srv, dict(PACKIT), "update", {"deliver": 1}, targets=list(cons),
                      then=[{"what": "deliver", "body": {"console": c}} for c in cons])
        stub(S._DetachedHandler, "_payloads_update", lambda self, body: {"ok": True, "tag": "v1", "proven": True,
                                                                         "message": "Downloaded."})
        stub(P, "ask_peer", lambda *a, **k: {"ok": True, "outcome": "delivered", "waits": "game-running", "message": "w",
                                             "steps": [{"k": "deliver", "state": "done"},
                                                       {"k": "unpack", "state": "queued", "why": "game-running", "msg": "w"}]})
        try:
            srv.queue._run_fetch(srv.queue.tasks["job-1"])
        finally:
            unstub()
        return srv, srv.queue.tasks["job-1"]
    bad = {"k": "unpack", "state": "error", "why": "pack", "msg": "The pack does not fit on the console."}
    good = {"k": "unpack", "state": "done", "msg": "The new pack is in place."}
    srv, t = left("ps5")
    was = t["state"]
    S.pl_row_step(srv, "job-1", "ps5", dict(bad), outcome="failed", nxt="")
    st = S.download_status(srv, "job-1")
    ok(was == "playable" and t["phb"]["outcome"] == "failed" and t["state"] == "error" and st["state"] == "error"
       and st["result"]["ok"] is False and t["msg"] == "The pack does not fit on the console.",
       "S7: a pack the console could not put in place later makes its row an error", repr((was, t["state"], st))[:500])
    again = srv.queue.retry("job-1")
    ok(again and t["state"] == "queued" and [(e.get("body") or {}).get("console") for e in t["fetch"]["then"]] == ["ps5"],
       "S7: ...with a Retry that sends it again", repr((again, t["state"], t["fetch"]))[:400])
    S.pl_row_step(srv, "job-1", "ps5", dict(bad), outcome="failed", nxt="")
    ok(t["state"] == "queued", "S7: ...and a row queued again is not ended by what its first run left behind", t["state"])
    srv, t = left("ps5")
    S.pl_row_step(srv, "job-1", "ps5", dict(bad), outcome="failed", nxt="")
    S.pl_row_step(srv, "job-1", "ps5", dict(good), outcome="delivered", nxt="")
    ok(t["state"] == "playable" and t["phb"]["outcome"] == "delivered", "S7: one that is done after all is no error any more",
       repr((t["state"], t["phb"]["outcome"])))
    srv, t = left("ps5", "ps5b")
    S.pl_row_step(srv, "job-1", "ps5", dict(bad), outcome="failed", nxt="")
    ok(t["state"] == "playable" and t["phb"]["outcome"] == "partial",
       "S7: ...and done on one console of two is what it is at the row's own end", repr((t["state"], t["phb"]["outcome"])))
    for state in ("promoting", "canceled"):
        srv, t = left("ps5")
        t["state"] = state
        S.pl_row_step(srv, "job-1", "ps5", dict(bad), outcome="failed", nxt="")
        ok(t["state"] == state, "S7: a row that is %s keeps its own state" % state, t["state"])


def t_pending_of_what_is_gone():
    """What waits for a console this PC no longer has, or an item that has left its catalogue, is dropped at the
    next look - never asked of anybody, never kept for hours."""
    elf = _elf("ftpsrv-g.elf", b"\x21" * 500)
    ftp = dict(FTP5, sha256=P.sha256(elf))
    for label, fid, items in (("a console taken out of this PC", "ps5-old", [ftp]), ("an item no longer there", "ps5", [])):
        srv, says = make_server(), Ps5Says()
        for kind in ("restart", "handover", "pack", "watch"):
            S.pl_pending_add(srv, {"kind": kind, "act": "restart", "fid": fid, "cid": "", "item": "ftpsrv-" + kind,
                                   "platform": "PS5", "title": "ftpsrv", "stem": "ftpsrv", "sv": "4"})
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = ps5_runs("ftpsrv", "ec" * 32)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", says)
        stub(P, "live_catalog", catalogue(items))
        stub(S.pcfolders, "test_mode", lambda: False)
        try:
            S.pl_pending_tick(srv, start=lambda fn: fn())
        finally:
            unstub()
        ok(not pend(srv) and not says.calls, "pending: %s - dropped, and nothing asked" % label,
           repr((pend(srv), says.calls))[:400])


def t_page_one_at_a_time():
    """On the page itself: a second Update all while one runs starts nothing; and of two partners the second is
    never asked for while the first still installs."""
    page_says([])
    L, page = _LANES["L"], _LANES["page"]
    o = L.case(page, r"""
API=PC; PHB.base=PC; PHB.onConsole=false; state.onConsole=false; PHB.console="ps5"; PHB.pcApi=2; PHB.platform="PS5"; PHB.upsFor="ps5";
DOM["#phbUps"]=new FakeEl("div",""); DOM["#phbUpdrop"]=new FakeEl("div",""); DOM["#phbUpN"]=new FakeEl("span","");
PHB.items=["c","d"].map(function(i){ return {id:i,kind:"payload",platform:"PS5",file:i+".elf",title:i,_k:i+"|x",
  con:{api:2,answered:true,held:true,running:true,version:"1",version_from:"running",pending:null}}; });
PHB.ups=["c","d"].map(function(i){ return {id:i,platform:"PS5",title:i,have:"1",tag:"2",newer:true}; });
var POSTS=[], FIRST=deferred();
NET=function(u,o){ var p=pathOf(u);
  if(p.indexOf("/api/payloads/update")===0 && o.method==="POST"){ POSTS.push(JSON.parse(o.body).id);
    return POSTS.length===1?FIRST.p:{ok:true,message:"x"}; }
  return {ok:true,items:PHB.items,platform:"PS5",console:"ps5",sig:"s",api:2}; };
phbUpsPaint();
var all=DOM["#phbUps"].parts["#phbUpAll"]; OUT.has=!!(all&&all.onclick);
all.onclick(); await advance(2000); all.onclick(); await advance(2000); OUT.during=POSTS.slice();
FIRST.res({ok:true,message:"x"}); await advance(60000); OUT.posts=POSTS;
""")
    ok(o.get("has") is True and o.get("during") == ["c"] and o.get("posts") == ["c", "d"],
       "the page: Update all pressed again while it runs - each row is taken once", repr(o)[:400])
    o = L.case(page, r"""
state.onConsole=true; PHB.onConsole=true; PHB.base=""; API=""; PHB.platform="PS4"; PHB.tls="ok"; PHB.open=true; PHB.hbDir="/mnt/usb0/pms";
function core(i){ return {id:i,kind:"homebrew",platform:"PS4",title_id:i,repo:"x/"+i,ext:".pkg",offer:true,installed:false,title:i,_k:i+"|"}; }
var UNTIL=0, n=0; OUT.asked=[]; OUT.refused=0;
NET=function(u,o){
  if(u.indexOf("/api/payloads/upstream")===0) return {ok:true,tag:"v2",assets:[{name:"a.pkg",url:"http://gh/a",size:100,digest:"ab"}]};
  if(u.indexOf("/api/engine/fetch")===0){ n++; return {ok:true,job_id:n}; }
  if(u.indexOf("/api/download/status")===0) return {ok:true,job_id:n,state:"done",msg:"Downloaded"};
  if(u.indexOf("/api/install/status")===0) return {ok:true,active:NOW<UNTIL};
  if(u.indexOf("/api/install")===0 && o.method==="POST"){
    if(NOW<UNTIL){ OUT.refused++; return {ok:false,error:"An install is already running on this PS4"}; }
    OUT.asked.push(NOW); UNTIL=NOW+600000; return {ok:true,message:"queued"}; }
  return {ok:true}; };
phbConsoleWith([core("CORE00001"),core("CORE00002")],"",{api:2},0).then(function(){ OUT.over=true; });
await advance(2400000);
""")
    a = o.get("asked") or []
    ok(len(a) == 2 and a[1] - a[0] >= 600000 and o.get("refused") == 0,
       "the page: the second partner waits until the first has been installed", repr(o)[:400])


def t_note_asks_first():
    """An entry with a confirm_note asks once before its first Run or Send whatever its layer - here, before its
    download and before another PC is asked for it - and then goes ahead; a Run of one that runs is not asked about
    and starts it again, one without a note is not, and an Update never is."""
    elf = _elf("ps4mount-q.elf", b"\x27" * 100)
    note = "Never put the PS5 in rest mode while it runs: that can erase everything on the console."
    it = dict(SMP, id="ps4mount", file="ps4mount.elf", title="PS4Mount", game_guard=False, port=0, on_update="stage",
              confirm_note=note, sha256=P.sha256(elf))
    want = "PS4Mount: %s Press it again to send it anyway." % note
    body = {"id": "ps4mount", "platform": "PS5", "console": "ps5", "async": 1}
    stopped, running = ps5_runs("ps4mount", "ec" * 32, live=False), ps5_runs("ps4mount", "ec" * 32)
    for what in ("run", "send"):
        d, srv, says = on_ps5(stopped, Ps5Says(), [it], elf, "_payloads_act", (what, body), bridge=FakeBridge2)
        ok(d.get("needs_confirm") is True and d.get("message") == want and not says.asked("/api/payloads/apply")
           and not srv.fleet.bridges["ps5"].pm.loaded and not srv.fleet.bridges["ps5"].writes,
           "note: %s asks first, with the entry's own sentence" % what, repr(d)[:300])
        d, srv, says = on_ps5(stopped, Ps5Says(load={"ok": True}), [it], elf, "_payloads_act", (what, dict(body, confirm=1)),
                              bridge=FakeBridge2)
        # (A Run starts the copy that is there, a Send the one it has put there.)
        ok(d.get("ok") is True and len(srv.fleet.bridges["ps5"].pm.loaded) + len(says.asked("/api/payloads/load")) == 1,
           "...and once: the second press goes ahead (%s)" % what, repr(d)[:300])
    # REWRITTEN 4.0.0: "already running, nothing to do" was no answer to a Run. The question is for what a press starts.
    d, srv, says = on_ps5(running, Ps5Says(apply={"restart": "started", "rid": 3}), [it], elf, "_payloads_act", ("run", body),
                          bridge=FakeBridge2)
    ok(d.get("ok") is True and d.get("restarted") is True and not d.get("needs_confirm"),
       "note: Run of one that runs asks nothing and starts it again", repr(d)[:300])
    d, srv, says = on_ps5(stopped, Ps5Says(load={"ok": True}), [dict(it, confirm_note="")], elf, "_payloads_act", ("run", body),
                          bridge=FakeBridge2)
    ok(d.get("ok") is True and not d.get("needs_confirm"), "...and one without a note goes ahead at once", repr(d)[:300])
    empty = api2_answer("PS5", "cid5", {"live_asked": ["ps4mount"]})
    offer = dict(it, have=False, offer=True, file="")
    d, srv, says = on_ps5(empty, Ps5Says(), [offer], None, "_payloads_act", ("run", body))
    ok(d.get("needs_confirm") is True and d.get("message") == want and not srv.queue.snapshot(),
       "note: asked before it is downloaded", repr(d)[:300])
    asked = []
    d, srv, says = on_ps5(empty, Ps5Says(), [offer], None, "_payloads_act", ("run", body), extra={
        "peer_with": lambda peers, i: {"url": "http://10.250.0.9:8710", "name": "Old"},
        "ask_peer": lambda p, a, b, timeout=900: asked.append(dict(b)) or {"ok": True, "message": "sent"}})
    d2, srv, says = on_ps5(empty, Ps5Says(), [offer], None, "_payloads_act", ("run", dict(body, confirm=1)), extra={
        "peer_with": lambda peers, i: {"url": "http://10.250.0.9:8710", "name": "Old"},
        "ask_peer": lambda p, a, b, timeout=900: asked.append(dict(b)) or {"ok": True, "message": "sent"}})
    ok(d.get("needs_confirm") is True and d2.get("ok") is True and len(asked) == 1 and asked[0].get("confirm") == 1,
       "note: ...and before another PC sends it, which may not know the note", repr((d, d2, asked))[:400])
    d, srv, says = on_ps5(stopped, Ps5Says(), [it], elf, "_payloads_deliver",
                          dict(body, tag="2", sha=P.sha256(elf), mode="update"), bridge=FakeBridge2)
    ok(d.get("ok") is True and not d.get("needs_confirm") and not srv.fleet.bridges["ps5"].pm.loaded,
       "note: an Update puts it there without a question, and starts nothing", repr(d)[:300])


def t_archive_beside_older():
    """An Update of an app folder opens the archive it has just downloaded, whatever older archive lies beside it and
    whichever of the two has the lower sha256."""
    import zipfile

    def mkzip(p, ver, extra=b""):
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("PPSA99764/eboot.bin", b"\x7fELF" + ver + extra)
            z.writestr("PPSA99764/sce_sys/param.json", json.dumps({"titleId": "PPSA99764", "contentVersion": ver.decode()}))
        return p
    for low in (True, False):
        root = tempfile.mkdtemp(prefix="pms-arch-", dir=_TMP)
        d = os.path.join(root, "Homebrews", "PS5", "Porpoise")
        os.makedirs(os.path.join(d, "PPSA99764", "sce_sys"))
        with io.open(os.path.join(d, "PPSA99764", "eboot.bin"), "wb") as f:
            f.write(b"\x7fELF04")
        with io.open(os.path.join(d, "PPSA99764", "sce_sys", "param.json"), "w", encoding="utf-8") as f:
            json.dump({"titleId": "PPSA99764", "contentVersion": "04.000.000"}, f)
        old, k = P.sha256(mkzip(os.path.join(d, "Porpoise-5.0.zip"), b"05.000.000")), 0
        while True:
            new = P.sha256(mkzip(os.path.join(d, "Porpoise-6.0.zip"), b"06.000.000", b"%d" % k))
            k += 1
            if (old < new) is low:
                break
        h = S._DetachedHandler(make_server())
        h.server.cfg = dict(CFG, payloads={"root": root}, library={"main_root": root, "local_paths": [root]})
        P._live["sig"] = None
        stub(P, "remember_version", lambda *a, **k: True)
        try:
            r = h._open_archive("PPSA99764", "PS5", log=lambda m: None, tag="v6.0", repo="a/porpoise", fname="Porpoise-6.0.zip",
                                sha=new)
        finally:
            unstub()
            P._live["sig"] = None
        with io.open(os.path.join(d, "PPSA99764", "eboot.bin"), "rb") as f:
            got = f.read()
        ok(r is not None and r[0] is True and got.startswith(b"\x7fELF06"), "archive: the new archive is opened (the older one has "
           "the %s sha256)" % ("lower" if low else "higher"), repr((r, got[:14]))[:400])


def t_archive_being_opened():
    """An app's new archive lies beside it while the download opens it: one tile, one Updates row - and two again when
    nothing is opening it (a file the user put there)."""
    import zipfile
    for zname, group in (("PPSA99001.zip", "Emu Test"), ("emu-2.0.zip", "PS5SX2")):
        root = tempfile.mkdtemp(prefix="pms-opening-", dir=_TMP)
        d = os.path.join(root, "Homebrews", "PS5", group)
        tid = "PPSA99001" if group == "Emu Test" else "PPSA50011"
        os.makedirs(os.path.join(d, tid, "sce_sys"))
        pj = json.dumps({"titleId": tid, "contentVersion": "01.000.000", "localizedParameters": {"en-US": {"titleName": group}}})
        with io.open(os.path.join(d, tid, "sce_sys", "param.json"), "w") as f:
            f.write(pj)
        with io.open(os.path.join(d, tid, "eboot.bin"), "wb") as f:
            f.write(b"boot")
        srv = make_server()
        srv.cfg = dict(CFG, payloads={"root": root}, library={"main_root": root, "local_paths": [root]})
        h, got = S._DetachedHandler(srv), {}
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"live_asked": []})
        stub(P, "console_state", fake_console_state)
        stub(P, "sweep_upstreams", lambda items, **k: [(it, None, None) for it in items] and [P.upstream_lanes(i)[0] for i in items])

        def look(tag):
            P._live["sig"] = None
            mine = lambda r: sorted(i.get("shape") or "" for i in r if i.get("have") and i.get("group") == group)   # noqa: E731
            got[tag] = (mine(D_(h._payloads_list({"console": ["ps5"]}))["items"]),
                        mine(S.pl_shown(srv, P.live_catalog(srv.cfg, S.WEB_DIR)[0]["items"])))
        D_ = _doc
        try:
            look("before")
            with zipfile.ZipFile(os.path.join(d, zname), "w") as z:
                z.writestr(tid + "/eboot.bin", "boot 2")
                z.writestr(tid + "/sce_sys/param.json", pj.replace("01.000", "02.000"))
            look("put there")
            t = {"name": group, "kind": "fetch", "lane": "fetch", "state": "promoting", "pct": 97, "msg": "Opening it",
                 "fetch": {"id": tid, "platform": "PS5", "mode": "update"}}
            srv.queue.tasks["job-77"] = dict(t, id="job-77")
            srv.queue.order.append("job-77")
            look("opening")
            srv.queue.tasks["job-77"]["state"] = "error"
            look("over")
        finally:
            unstub()
            P._live["sig"] = None
        ok(got["before"] == (["folder"],) * 2 and got["opening"] == (["folder"],) * 2
           and got["put there"] == (["folder", "zip"],) * 2 and got["over"] == (["folder", "zip"],) * 2,
           "an archive a download is opening is no second item (%s)" % zname, got)


def t_older_archive_asks():
    """An archive older than the app it would replace is asked about on every route that opens one: the question
    reaches the page as one (needs_confirm, and downgrade, which arms the button), not as a refusal. The press that
    says yes opens it; so does one that has already said yes to the older copy on the console; a delivery - an
    Update's - is never asked."""
    import zipfile

    def mk(p, ver):
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("PPSA99001/eboot.bin", "boot " + ver)
            z.writestr("PPSA99001/sce_sys/param.json", json.dumps({"titleId": "PPSA99001", "contentVersion": ver,
                                                                   "localizedParameters": {"en-US": {"titleName": "Emu Test"}}}))

    def go(steps):
        """[(answer, status, the app the folder holds then, what was installed)] - one app 01.006 and one archive
        01.005 of it in the folder at the start."""
        root = tempfile.mkdtemp(prefix="pms-older-", dir=_TMP)
        d = os.path.join(root, "Homebrews", "PS5", "Emu Test")
        os.makedirs(d)
        mk(os.path.join(d, "Emu-a.zip"), "01.006.000")
        srv = make_server()
        srv.cfg = dict(CFG, payloads={"root": root}, library={"main_root": root, "local_paths": [root]})
        h, out, inst = S._DetachedHandler(srv), [], []
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"live_asked": []})
        P._live["sig"] = None
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "remember_version", lambda *a, **k: True)
        h._install = lambda body: inst.append(body.get("install_key")) or {"ok": True, "ids": ["job-9"],
                                                                           "consoles": [body.get("console")]}
        try:
            first = P.unpack_zip(srv.cfg, next(i for i in h._pl_items() if i.get("shape") == "zip" and i.get("have")
                                               and i.get("file") == "Emu-a.zip"))
            assert first[0], first
            mk(os.path.join(d, "Emu-b.zip"), "01.005.000")
            P._live["sig"] = None
            zid = next(i["id"] for i in h._pl_items() if i.get("file") == "Emu-b.zip" and not i.get("superseded"))
            for what, extra in steps:
                del inst[:]
                h._json_muted = True
                r = h._payloads_act(what, dict({"id": zid, "platform": "PS5", "console": "ps5", "confirm": 1}, **extra))
                r = r if isinstance(r, tuple) else (r, 200)
                with io.open(os.path.join(d, "PPSA99001", "eboot.bin"), "rb") as f:
                    out.append((r[0], r[1], f.read().decode()[5:11], list(inst)))
        finally:
            unstub()
            P._live["sig"] = None
        return out
    asks = lambda r: (r[0].get("ok") is False and r[0].get("needs_confirm") is True and r[0].get("downgrade") is True   # noqa: E731
                      and r[1] == 200 and r[2] == "01.006" and not r[3]
                      and r[0].get("message") == "Emu-b.zip is 01.005.000 and the app here is 01.006.000. Press again to put "
                                                 "the older one in its place.")
    for what in ("install", "unpack"):
        a, b = go([(what, {}), (what, {"downgrade": 1})])
        ok(asks(a) and b[0].get("ok") is True and b[2] == "01.005" and len(b[3]) == (what == "install"),
           "S3: %s of an archive older than the app here asks, as every question about an older copy does, and the "
           "second press does it" % what, repr((a, b))[:600])
        a, b, c = go([(what, {}), (what, {"downgrade": 0}), (what, {})])
        ok(asks(a) and asks(b) and asks(c), "...and only a press that says so is a yes: another window's, or one made after "
           "the button has gone back to what it was, is asked again (%s)" % what, repr((a, b, c))[:600])
    one = go([("install", {"downgrade": 1})])[0]
    ok(one[0].get("ok") is True and one[2] == "01.005" and len(one[3]) == 1,
       "...a yes to the older one on the console is the same yes: never two questions for one press", repr(one)[:400])
    one = go([("deliver", {"mode": "update", "from": "updates", "tag": "v1.5"})])[0]
    ok(one[0].get("ok") is True and one[0].get("outcome") == "delivered" and one[2] == "01.005" and len(one[3]) == 1
       and "Press again" not in json.dumps(one[0]), "S3: an Update is never asked - it brings the release it names",
       repr(one)[:600])


def t_add_bin_name():
    """An ELF sent for a PS4 under a .bin name keeps it, in a folder named without it; every other name gets the ending
    its kind needs, as before. Through the route."""
    import http.client
    from http.server import ThreadingHTTPServer
    ok([S.add_stored_name(a, k, p) for a, k, p in (("onefamily.bin", "elf_payload", "PS4"), ("x.BIN", "elf_payload", "PS4"),
                                                  ("onefamily.bin", "elf_payload", "PS5"), ("tool", "elf_payload", "PS4"),
                                                  ("tool.elf", "elf_payload", "PS4"), ("raw", "bin_payload", "PS4"),
                                                  ("app.bin", "pkg_ps4", "PS4"))]
       == ["onefamily.bin", "x.BIN", "onefamily.bin.elf", "tool.elf", "tool.elf", "raw.bin", "app.bin.pkg"],
       "add: the name an added file is stored under")
    root = tempfile.mkdtemp(prefix="pms-addbin-", dir=_TMP)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    srv.cfg = dict(CFG, payloads={"root": root}, library={"main_root": root, "local_paths": [root]})
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    body = b"\x7fELF\x02\x01\x01\x09" + b"\0" * 8 + b"\x03\0\x3e\0" + b"\x31" * 600
    try:
        c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=30)
        c.request("POST", "/api/payloads/add?name=myhelper.bin&platform=PS4", body=body,
                  headers={"X-PMS-Request": "1", "Content-Type": "application/octet-stream"})
        r = c.getresponse()
        d = json.loads(r.read().decode("utf-8"))
        c.close()
        P._live["sig"] = None
        listed = [i for i in P.live_catalog(srv.cfg, S.WEB_DIR)[0]["items"] if i.get("file") == "myhelper.bin"]
    finally:
        srv.shutdown()
        srv.server_close()
        P._live["sig"] = None
    ok(r.status == 200 and d.get("name") == "myhelper.bin" and d.get("folder") == "Payloads/PS4/myhelper"
       and os.path.isfile(os.path.join(root, "Payloads", "PS4", "myhelper", "myhelper.bin")) and len(listed) == 1,
       "add: ...and the panel lists it under that name", repr((r.status, d, listed))[:500])


def t_families_once():
    """The panel works out which stems two projects share once per catalogue, not once per payload and look - with the
    same answer payload_engine.family_for gives for every payload of the shipped catalogue."""
    srv = make_server()
    h = S._DetachedHandler(srv)
    cat = P.catalog(S.WEB_DIR)
    pays = [i for i in cat["items"] if i.get("kind") == "payload"]
    asked, real = [], P.family_for
    stub(P, "family_for", lambda it, c: asked.append(it.get("id")) or real(it, c))
    try:
        got = [h._pl_fam(it, cat) for it in pays]
        first = len(asked)
        for it in pays:
            h._pl_fam(it, cat)
        again = len(asked)
        cat2 = {"items": [dict(KLITE)], "curated": json.loads(json.dumps(CURATED_K))}
        other = h._pl_fam(KLITE, cat2)                    # (its other project is only in the curated table)
        alone = json.loads(json.dumps(cat2))
        alone["curated"]["payloads"].pop("kstuff-ng")
        back = h._pl_fam(KLITE, alone)
    finally:
        unstub()
    fams = [it["id"] for it, f in zip(pays, got) if f]
    # (REWRITTEN 4.0.0: kstuff-lite is in no row of the shipped catalogue - Kstuff-NG's stem is shared all the same)
    ok(len(pays) > 30 and got == [real(it, cat) for it in pays] and fams == ["kstuff-ng"] and 0 < first < len(pays) / 2
       and again == first, "families: each shared stem is asked about once, whatever the panel lists and however often it looks",
       repr((len(pays), first, again, fams)))
    ok([m["repo"] for m in other or []] == ["EchoStretch/kstuff-lite", "EchoStretch/kstuff-ng"] and back is None,
       "families: ...and another catalogue is read anew", repr((other, back))[:300])


# ---- A RETIRED PROJECT (4.0.0): kstuff-lite's place is Kstuff-NG's ------------------------------------------------------------
_NGELF = _elf("kstuff-ng-ret.elf", b"\x02" * 90 + b"Welcome To Kstuff NG 1.03" + b"\x00" * 40)
_NGHERE = dict(KNG, have=True, offer=False, file="kstuff.elf", version="v1.03", version_from="known")
NG3_SHA = "d4" * 32


def _retired_table():
    """CURATED_K with kstuff-lite retired for the time of one check."""
    CURATED_K["payloads"]["kstuff"]["retired"] = "kstuff-ng"


def _standing_table():
    CURATED_K["payloads"]["kstuff"].pop("retired", None)


def t_retired_press():
    """Kstuff-NG over kstuff-lite's copy, on the PC lane: ONE press, no question. While a kstuff runs the copy is put in the
    slot for the next boot and nothing is started; with none running a Run starts it. The console's apply carries
    replace_other, for a console whose own rule knows no direction yet; a 3.99.5 one is told no version. The copy the
    console's own shop keeps is taken when this PC has none, or an older one. And never the other way round."""
    known = dict(KNOWN_K, **{P.sha256(_NGELF): {"version": "v1.03", "from": "EchoStretch/kstuff-ng"},
                             NG3_SHA: {"version": "v1.04", "from": "EchoStretch/kstuff-ng"}})
    boots = "Kstuff-NG is in Payload Manager's kstuff slot now - it starts at the next boot."
    pb = lambda sha: {"have": [dict({"n": "kstuff.elf", "s": 9, "v": "", "sha": sha, "rv": "v1.04", "vf": "bundle"},    # noqa: E731
                                    **({"from": "EchoStretch/kstuff-ng"}))]}
    _retired_table()
    try:
        for label, new, tag in (("a 3.99.5 PS5", False, ""), ("a 4.0.0 PS5", True, "v1.03")):
            runs = _kruns(LITE_SHA, LITE_SHA, new)
            for what in ("run", "send"):
                for extra in ({}, {"async": 1}):
                    d, srv, b5, applies, loads = _tile_press(runs, what, extra, item=_NGHERE, elf=_NGELF, known=known)
                    ok(d.get("ok") is True and d.get("replaced") is True and d.get("message") == boots
                       and [(a["stage"], a["restart"], a.get("replace_other"), a["tag"]) for a in applies] == [(1, 0, 1, tag)]
                       and [w[0] for w in b5.writes] == [_PB_PATH] and not (b5.pm.loaded or loads or b5.restarts),
                       "retired: %s of Kstuff-NG over a running kstuff-lite on %s puts it there for the next boot and starts nothing%s"
                       % (what, label, ", async" if extra else ""), repr((d, applies, b5.pm.loaded, loads))[:500])
            idle = _kruns(LITE_SHA, None, new, live=[], live_x=[])
            d, srv, b5, applies, loads = _tile_press(idle, "run", item=_NGHERE, elf=_NGELF, known=known)
            ok(d.get("ok") is True and [(a["stage"], a["restart"], a.get("replace_other"), a["tag"]) for a in applies] == [(1, 0, 1, tag)]
               and b5.pm.loaded == [_STAGED] and not d.get("needs_confirm"),
               "retired: ...with nothing running a Run puts it there and starts it, in one press (%s)" % label,
               repr((d, applies, b5.pm.loaded))[:500])
            d, srv, b5, applies, loads = _tile_press(_kruns(LITE_SHA, LITE_SHA, new, live=[], live_x=[]), "run", item=_NGHERE, elf=_NGELF,
                                                     known=known)
            ok(d.get("replaced") is True and len(applies) == 1 and not (b5.pm.loaded or loads),
               "retired: ...and where one was loaded in this boot and no process shows it, nothing is started (%s)" % label,
               repr((d, applies, b5.pm.loaded))[:400])
            # THE PC'S UPDATE: not refused before the download, and its delivery the same one apply
            by = _updates_rows(runs)
            u = by.get("kstuff-ng") or {}
            ok(u.get("newer") is True and u.get("why") == "" and u.get("have") == "" and u.get("have_from") == "replaces"
               and u.get("other_project") == {"from": "EchoStretch/kstuff-lite", "title": "kstuff", "old": True, "v": "v1.11" if not new else ""},
               "retired: Kstuff-NG's Updates row over kstuff-lite's slot is an ordinary update that names what it goes over (%s)" % label,
               repr(u)[:500])
        # THE COPY THE CONSOLE'S OWN SHOP KEEPS
        runs = _kruns(LITE_SHA, LITE_SHA, True, **pb(NG3_SHA))
        for name, kw in (("this PC has none", dict(local=False)), ("this PC's is the older one", {})):
            d, srv, b5, applies, loads = _tile_press(runs, "run", item=_NGHERE, elf=_NGELF, known=known, **kw)
            ok(d.get("replaced") is True and d.get("message") == boots and not b5.writes and not (b5.pm.loaded or loads)
               and [(a["name"], a["stage"], a["restart"], a.get("replace_other"), a["tag"]) for a in applies] ==
               [("kstuff.elf", 1, 0, 1, "v1.04")],
               "retired: the console's own newer Kstuff-NG is put in the slot when %s - nothing is sent" % name,
               repr((d, applies, [w[0] for w in b5.writes]))[:500])
        idle = _kruns(LITE_SHA, None, True, live=[], live_x=[], **pb(NG3_SHA))
        d, srv, b5, applies, loads = _tile_press(idle, "run", item=_NGHERE, local=False, known=known)
        ok(d.get("ok") is True and len(applies) == 1 and applies[0].get("replace_other") == 1 and loads == ["kstuff.elf"] and not b5.writes,
           "retired: ...and started by the console when none runs", repr((d, applies, loads))[:400])
        # ...AND A RUN TAKES THE NEWER OF THE TWO COPIES AS A SEND DOES: this PC's older one was put over it and started.
        def own(slot_sha, slot_v, folder_sha, folder_v):
            a = _kruns(slot_sha, None, True, live=[], live_x=[], have=[
                {"n": "kstuff.elf", "s": 9, "v": "", "sha": folder_sha, "rv": folder_v, "vf": "bundle", "from": "EchoStretch/kstuff-ng"}])
            a["state"]["pm"][0].update(rv=slot_v, vf="known")
            return a
        old_sha = "e5" * 32
        for name, ans, want in (
                ("over kstuff-lite's copy", own(LITE_SHA, "v1.11", NG3_SHA, "v1.04"), [("v1.04", 1)]),
                # REWRITTEN 4.0.0: this PC asks for that apply as well, whether or not the console could name both.
                ("over its own older one", own(NG_SHA, "v1.00", NG3_SHA, "v1.04"), [("v1.04", 0)]),
                ("where the slot itself holds it", own(NG3_SHA, "v1.04", NG_SHA, "v1.00"), [])):
            ans["state"]["pm"][0]["from"] = (known.get(ans["state"]["pm"][0]["sha"]) or {}).get("from")
            d, srv, b5, applies, loads = _tile_press(ans, "run", item=_NGHERE, elf=_NGELF, known=known)
            ok(d.get("ok") is True and [(a["tag"], a.get("replace_other")) for a in applies] == want and loads == ["kstuff.elf"]
               and not (b5.writes or b5.pm.loaded), "retired: a Run starts the console's own newer Kstuff-NG - this PC's older one is not "
               "sent (%s)" % name, repr((d, applies, loads, [w[0] for w in b5.writes], b5.pm.loaded))[:500])
        d, srv, b5, applies, loads = _tile_press(own(LITE_SHA, "v1.11", old_sha, "v1.02"), "run", item=_NGHERE, elf=_NGELF, known=known)
        ok(d.get("ok") is True and [w[0] for w in b5.writes] == [_PB_PATH] and b5.pm.loaded == [_STAGED] and not loads,
           "retired: ...and this PC's when that is the newer one (control)", repr((d, applies, loads))[:400])
        # WHAT IS ASKED AS EVER, AND NEVER THE OTHER WAY ROUND
        for name, ans, it, elf, why in (
                ("a copy nobody can name", _kslot(ODD_SHA, ""), _NGHERE, _NGELF, "slot-unproven"),
                ("kstuff-lite over Kstuff-NG", _kslot(NG_SHA, "EchoStretch/kstuff-ng"), KLITE, _KELF, "slot-other-project")):
            for what in ("run", "send"):
                d, srv, b5, applies, loads = _tile_press(ans, what, item=it, elf=elf, known=known)
                ok(d.get("ok") is False and d.get("error_code") == why and not (applies or loads or b5.writes or b5.pm.loaded),
                   "retired: %s is still %s (%s)" % (name, "asked about" if why == "slot-unproven" else "refused", what), repr(d)[:300])
    finally:
        _standing_table()
    # ...AND TWO PROJECTS THAT BOTH STAND ASK AS THEY DID
    d, srv, b5, applies, loads = _tile_press(_kslot(LITE_SHA, "EchoStretch/kstuff-lite"), "run", item=_NGHERE, elf=_NGELF, known=known)
    ok(d.get("error_code") == "slot-other-project" and not applies, "retired: (control: with neither retired, the press asks)", repr(d)[:300])


def t_retired_update():
    """The whole Update of Kstuff-NG over kstuff-lite's slot: nothing is refused before the download, and the delivery is one
    marked apply that stages and starts nothing."""
    _retired_table()
    known = dict(KNOWN_K, **{P.sha256(_NGELF): {"version": "v1.03", "from": "EchoStretch/kstuff-ng"}})
    try:
        for label, new in (("a 3.99.5 PS5", False), ("a 4.0.0 PS5", True)):
            srv = make_server()
            b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
            ANSWERS.clear()
            ANSWERS["10.250.0.5"] = _kruns(LITE_SHA, LITE_SHA, new)
            applies = []
            stub(P, "console_state", fake_console_state)
            stub(P, "console_record", lambda *a, **k: True)
            stub(P, "console_apply", lambda ip, name, **kw: applies.append(dict(kw, name=name)) or (
                200, {"ok": True, "staged": _STAGED, "restart": "skipped", "steps": []}))
            stub(P, "live_catalog", catalogue_k([_NGHERE]))
            stub(P, "known_versions", lambda root=None: dict(known))
            stub(P, "local_path", lambda cfg, it: _NGELF)
            try:
                d = _doc(S._DetachedHandler(srv)._payloads_update(
                    {"id": "kstuff-ng", "platform": "PS5", "async": 1, "deliver": 1, "console": "ps5", "confirm": 1, "from": "updates"}))
                r = _doc(S._DetachedHandler(srv)._payloads_deliver(
                    {"id": "kstuff-ng", "platform": "PS5", "console": "ps5", "confirm": 1, "restart": "auto", "mode": "update",
                     "from": "updates", "tag": "v1.03", "sha": P.sha256(_NGELF)}))
            finally:
                unstub()
            ok(d.get("ok") and tids(d) == ["ps5"], "retired: an Update over kstuff-lite's slot is taken (%s)" % label, repr(d)[:300])
            ok(r.get("ok") is True and r.get("outcome") == "staged" and r.get("staged_how") == "boot"
               and [(a.get("replace_other"), a.get("restart")) for a in applies] == [(1, 0)] and not b5.pm.loaded,
               "retired: ...and delivered to start at the next boot, with nothing started (%s)" % label, repr((r, applies))[:500])
    finally:
        _standing_table()


def t_one_name():
    """A Kstuff-NG the scan read under Payload Manager's repository name (kstuff-ng_v1.03.elf) is a kstuff like any other: its entry
    says the one name it lands under (file_as). By the file's own stem it was not - it got a slot of its own, nothing was asked,
    and it was started beside the kstuff that runs."""
    known = dict(KNOWN_K, **{P.sha256(_NGELF): {"version": "v1.03", "from": "EchoStretch/kstuff-ng"}})
    named = dict(_NGHERE, file="kstuff-ng_v1.03.elf", file_as="kstuff.elf")
    _retired_table()
    try:
        for label, new in (("a 3.99.5 PS5", False), ("a 4.0.0 PS5", True)):
            for what in ("run", "send"):
                d, srv, b5, applies, loads = _tile_press(_kruns(LITE_SHA, LITE_SHA, new), what, {"async": 1}, item=named, elf=_NGELF, known=known)
                ok(d.get("ok") is True and d.get("replaced") is True and [(a["name"], a["stage"], a["restart"]) for a in applies] == [("kstuff.elf", 1, 0)]
                   and [w[0] for w in b5.writes] == [_PB_PATH] and not (b5.pm.loaded or loads or b5.restarts),
                   "one name: a kstuff that runs is the kstuff that runs - %s of kstuff-ng_v1.03.elf over kstuff-lite starts nothing (%s)"
                   % (what, label), repr((d, applies, b5.pm.loaded, loads))[:500])
            d, srv, b5, applies, loads = _tile_press(_kruns(NG_SHA, NG_SHA, new), "run", {"async": 1}, item=named, elf=_NGELF, known=known)
            # REWRITTEN 4.0.0: a Run brings the newest copy too - an older Kstuff-NG runs, so v1.03 is put there for the next start
            ok(d.get("ok") is True and d.get("outcome") == "staged" and [(a["name"], a["stage"], a["restart"]) for a in applies] == [("kstuff.elf", 1, 0)]
               and not (b5.pm.loaded or loads or b5.restarts),
               "one name: ...nor a Run of it over a running Kstuff-NG (%s)" % label, repr((d, applies, b5.pm.loaded))[:400])
            d, srv, b5, applies, loads = _tile_press(_kruns(NG_SHA, NG_SHA, new), "run", {"async": 1}, item=dict(named, version="v1.00"), elf=_NGELF,
                                                     known=dict(known, **{P.sha256(_NGELF): {"version": "v1.00", "from": "EchoStretch/kstuff-ng"}}))
            ok(d.get("error_code") == "once-per-boot" and not (b5.pm.loaded or loads or applies or b5.writes or b5.restarts),
               "one name: ...and where this PC's is no newer nothing is sent either (%s)" % label, repr((d, applies, b5.pm.loaded))[:400])
            d, srv, b5, applies, loads = _tile_press(_kruns(NG_SHA, NG_SHA, new), "send", item=named, elf=_NGELF, known=known)
            ok(d.get("ok") is True and [a["name"] for a in applies] == ["kstuff.elf"] and not (b5.pm.loaded or loads or b5.restarts),
               "one name: ...and a Send of it puts the new copy there (%s)" % label, repr((d, applies, b5.pm.loaded))[:400])
        asked = []
        idle = _kruns(NG_SHA, None, True, live=[], live_x=[], have=[
            {"n": "kstuff.elf", "s": 9, "v": "", "sha": NG_SHA, "rv": "v1.00", "vf": "bundle", "from": "EchoStretch/kstuff-ng"}])
        for it in (named, dict(named, file="", have=False)):
            d, srv, b5, applies, loads = _tile_press(idle, "run", local=False, item=it, known=known)
            asked.append((d.get("ok"), loads))
        ok(asked == [(True, ["kstuff.elf"])] * 2, "one name: ...and the console is asked for the one name", repr(asked))
    finally:
        _standing_table()


def t_whose_is_loaded():
    """A kstuff is loaded, and a Run of Kstuff-NG says whose: "Kstuff-NG is already loaded - restart the console" only of Kstuff-NG.
    Of kstuff-lite, or of one nobody can name, it sent the reader to restart a console that comes back the same."""
    known = dict(KNOWN_K, **{P.sha256(_NGELF): {"version": "v1.03", "from": "EchoStretch/kstuff-ng"}})
    once = "Kstuff-NG was already loaded in this boot - restart the console to load it again."
    _retired_table()
    try:
        for label, new in (("a 3.99.5 PS5", False), ("a 4.0.0 PS5", True)):
            for lists, kw in (("the process list cannot be read", {"live": [], "live_x": [], "live_asked": []}),
                              ("no process shows it", {"live": [], "live_x": []})):
                got = []
                for sha in (LITE_SHA, NG_SHA, ODD_SHA):
                    d, srv, b5, applies, loads = _tile_press(_kruns(NG_SHA, sha, new, **kw), "run", item=_NGHERE, elf=_NGELF, known=known)
                    got.append((d.get("error_code"), d.get("other"), d.get("message"), [a["name"] for a in applies],
                                bool(b5.pm.loaded or loads or b5.restarts)))
                # REWRITTEN 4.0.0: a Run brings the newest copy too - beside its own older one this PC's v1.03 is put there
                ok(got == [("other-running", "EchoStretch/kstuff-lite", "kstuff is running - Kstuff-NG starts at the next boot.", [], False),
                           (None, None, "Sent Kstuff-NG. " + once, ["kstuff.elf"], False),
                           ("other-running", "", "A build this app cannot name is running - Kstuff-NG starts at the next boot.", [], False)],
                   "whose is loaded: the record of this boot names it - %s (%s)" % (lists, label), repr(got))
        # THE CONSOLE'S OWN REFUSAL of a load this PC thought it could ask for: it says whose copy it started
        idle = _kruns(NG_SHA, None, True, live=[], live_x=[], have=[
            {"n": "kstuff.elf", "s": 9, "v": "", "sha": NG_SHA, "rv": "v1.00", "vf": "bundle", "from": "EchoStretch/kstuff-ng"}])
        got = []
        for other in ({"other": "EchoStretch/kstuff-lite"}, {"other": "echostretch/Kstuff-NG"}, {"other": ""}, {}):
            d, srv, b5, applies, loads = _tile_press(idle, "run", local=False, item=dict(_NGHERE, have=False), known=known, load_answer=(
                409, dict({"ok": False, "error": "once-per-boot", "detail": "One is already loaded in this boot."}, **other)))
            got.append((d.get("ok"), d.get("message")))
        ok(got == [(False, "kstuff is running, so Kstuff-NG was not started."), (False, once),
                   (False, "A build this app cannot name is running, so Kstuff-NG was not started."), (False, once)],
           "whose is loaded: the console's own refusal is said as what it names", repr(got))
    finally:
        _standing_table()


def t_unnamed_kstuff():
    """A kstuff.elf of the user's own, which no entry names, has the shared stem: its first press asks before it goes over a project's
    copy in the boot chain - on a 3.99.5 console nothing else does - and its second puts it there."""
    odd = _elf("kstuff-own.elf", b"\x05" * 90 + b"my own build")
    it = {"id": "kstuff-kstuff", "kind": "payload", "platform": "PS5", "file": "kstuff.elf", "title": "kstuff", "repo": None, "have": True,
          "shape": "elf", "version": "", "version_from": "", "port": 0}
    _retired_table()
    try:
        for label, frm in (("a 3.99.5 PS5", None), ("a 4.0.0 PS5", "EchoStretch/kstuff-ng")):
            for what in ("run", "send"):
                ans = _kslot(NG_SHA, frm)
                d, srv, b5, applies, loads = _tile_press(ans, what, item=it, elf=odd)
                d2, srv, b2, ap2, lo2 = _tile_press(ans, what, {"replace_other": 1}, item=it, elf=odd)
                ok(d.get("ok") is False and d.get("error_code") == "slot-other-project" and d.get("other") == "EchoStretch/kstuff-ng"
                   and not (applies or loads or b5.writes or b5.pm.loaded) and d2.get("replaced") is True and len(ap2) == 1
                   and ap2[0].get("replace_other") == 1 and not (lo2 or b2.pm.loaded),
                   "a kstuff nobody can name is asked about before it goes over Kstuff-NG, and goes there on the second press (%s, %s)"
                   % (what, label), repr((d, d2, applies, ap2))[:500])
            d, srv, b5, applies, loads = _tile_press(_kruns(NG_SHA, NG_SHA, frm is not None), "run", {"replace_other": 1}, item=it, elf=odd)
            ok(d.get("replaced") is True and not (loads or b5.pm.loaded), "...and is started beside nothing (%s)" % label, repr(d)[:300])
            d, srv, b5, applies, loads = _tile_press(_kruns(None, NG_SHA, frm is not None), "run", item=it, elf=odd)
            ok(d.get("error_code") == "other-running" and d.get("message") == "Kstuff-NG is running, so kstuff was not started."
               and not (applies or loads or b5.writes or b5.pm.loaded), "...said as what runs (%s)" % label, repr(d)[:300])
    finally:
        _standing_table()


def t_once_per_boot():
    """A homebrew enabler keeps no process of its file's name. The console's own record that it was started in this boot is
    enough: a Run is refused before anything is downloaded, a Send puts the new copy there and starts nothing."""
    hen = {"id": "onionhen", "kind": "payload", "platform": "PS5", "file": "OnionHEN.elf", "asset": "onionhen", "layer": "jailbreak",
           "title": "OnionHEN", "repo": "a/onion", "have": True, "shape": "elf", "version": "v1.0", "version_from": "known", "port": 0}
    elf = _elf("onion-once.elf")

    def ans(now, live=False):
        boot = 1792888611
        return api2_answer("PS5", "cid5", {
            "live": ["onionhen.elf"] if live else [], "live_asked": ["onionhen"],
            "ran": [{"n": "onionhen", "sha": ODD_SHA, "rv": "v0.9", "path": "/x", "at": boot + 9, "boot": boot if now else boot - 90000,
                     "up": 9, "now": now, "by": "run"}]})
    said = "OnionHEN was already loaded in this boot - restart the console to load it again."
    for label, a in (("by the record of this boot", ans(True)), ("by its process", ans(False, True))):
        for local in (True, False):
            d, srv, b5, applies, loads = _tile_press(a, "run", {"async": 1}, local=local, item=hen, elf=elf)
            ok(d.get("ok") is False and d.get("error_code") == "once-per-boot" and d.get("message") == said
               and not (applies or loads or b5.writes or b5.pm.loaded) and not srv.queue.snapshot(),
               "once per boot: Run of a HEN that is loaded %s starts, writes and downloads nothing (%s)"
               % (label, "here" if local else "not here"), repr((d, applies, loads, b5.pm.loaded))[:400])
    d, srv, b5, applies, loads = _tile_press(ans(True), "send", item=hen, elf=elf)
    ok(d.get("ok") is True and d.get("outcome") == "staged" and said in d.get("message", "") and len(applies) == 1
       and not (b5.pm.loaded or loads), "once per boot: ...and a Send puts the new copy there and loads nothing", repr((d, applies, b5.pm.loaded))[:400])
    d, srv, b5, applies, loads = _tile_press(ans(False), "run", item=hen, elf=elf)
    ok(d.get("ok") is True and len(b5.pm.loaded) == 1, "once per boot: a record of an earlier boot holds nothing back", repr((d, b5.pm.loaded))[:300])
    h = S._DetachedHandler(srv)
    no = h._pl_load_said({"ok": False, "error": "once-per-boot", "detail": "It is already loaded."})
    ok(bool(no) and h._pl_load_refused(b5, hen, None, no).get("message") == said,
       "once per boot: the console's own refusal is said in the same words", repr(no))


def t_add_retired():
    """Add a file from this device: a retired project's file is refused with its successor named - stored, it would be in no list."""
    cur = {"payloads": json.loads(json.dumps(CURATED_K["payloads"]))}
    cur["payloads"]["kstuff"].update(retired="kstuff-ng", title="kstuff-lite")
    r = S.payload_add_home(cur, _KELF, "anything.elf", "PS5", "elf_payload", det="kstuff", sha=P.sha256(_KELF), seen=("", ""))
    code, d = r.get("refuse") or (0, {})
    ok(code == 422 and d.get("error") == "retired" and d.get("why") == "phb_add_retired" and d.get("args") == {"old": "kstuff-lite", "name": "Kstuff-NG"}
       and d.get("message") == "This is kstuff-lite. Kstuff-NG took its place, so it was not added.", "add: a retired project's file is refused, by name",
       repr(r)[:300])
    r = S.payload_add_home(cur, _NGELF, "anything.elf", "PS5", "elf_payload", det="kstuff-ng", sha=P.sha256(_NGELF), seen=("", ""))
    ok(r.get("rel") == "Payloads/PS5/Kstuff-NG", "add: ...and its successor's is stored as ever", repr(r)[:300])
    # ONE NO MARKER NAMES: by its sha256 - and a file nobody can name at all is stored, and the panel lists what is stored
    bare = _elf("kstuff-bare.elf", b"\x06" * 90)
    stub(P, "known_versions", lambda root=None: {P.sha256(bare): {"version": "v1.00", "from": "EchoStretch/kstuff-lite"}})
    try:
        r = S.payload_add_home(cur, bare, "kstuff.elf", "PS5", "elf_payload", det=None, sha=P.sha256(bare), seen=("", ""))
    finally:
        unstub()
    ok((r.get("refuse") or (0, {}))[1].get("error") == "retired", "add: a retired project's file no marker names is refused by its sha256", repr(r)[:300])
    r = S.payload_add_home(cur, bare, "kstuff.elf", "PS5", "elf_payload", det=None, sha=P.sha256(bare), seen=("", ""))
    root = tempfile.mkdtemp(prefix="pms-addodd-")
    try:
        d = os.path.join(root, *str(r.get("rel") or "x").split("/"))
        os.makedirs(d)
        shutil.copy(bare, os.path.join(d, "kstuff.elf"))
        rows = [i for i in P.build(root, cur, {})["items"] if i.get("path")]
    finally:
        shutil.rmtree(root, True)
    ok(r.get("rel") == "Payloads/PS5/kstuff" and [(i["title"], i["curated_key"]) for i in rows] == [("kstuff", "")],
       "add: ...and what is stored is listed, a kstuff.elf nobody can name too", repr((r, rows))[:400])


def t_home_names():
    """This PC's own name under what a home router puts behind it is its name - a bookmark of asus-lap.lan keeps its buttons -
    and no other name is; and a page opened by one it does not know is told by which address to open it."""
    def h(host):
        x = S.Handler.__new__(S.Handler)
        x.headers = {"Host": host, "Origin": "http://" + host}
        x.command, x.path = "POST", "/api/rescan"
        return x
    stub(S.socket, "gethostname", lambda: "Asus-Lap")
    stub(S.socket, "getfqdn", lambda *a: "Asus-Lap")
    stub(S, "lan_ip", lambda: "10.250.0.76")
    S.Handler._own_fqdn_memo[:] = [0.0, ""]
    try:
        good = ["asus-lap.%s:8710" % s for s in ("local", "lan", "home", "internal", "localdomain", "home.arpa", "fritz.box")]
        bad = ["evil.example.com:8710", "shop.lan:8710", "asus-lap.evil.com:8710", "asus-lap.lan.evil.com:8710",
               "lan:8710", "x.asus-lap.lan:8710", "asus-lap.box:8710"]
        ok(all(h(x)._origin_ok() for x in good) and not any(h(x)._origin_ok() for x in bad),
           "names: the names of this PC in a home network, and nothing else", repr([(x, h(x)._origin_ok()) for x in good + bad]))
        said = []
        for host in ("shop.lan:8710", "10.250.0.76:8710"):
            x = h(host)
            x.headers["Origin"] = "http://" + host if host[0] == "s" else "https://evil.example"
            x.server = make_server()
            x._body = lambda: {}
            x._json = lambda o, c=200: said.append((c, o.get("error"), o.get("message")))
            x._do_POST()
        ok(said[0][:2] == (403, "forbidden_origin") and said[0][2].endswith("Open it by the PC's address: "
                                                                           "http://10.250.0.76:8710")
           and said[1] == (403, "forbidden_origin", "Cross-site request refused."),
           "names: the refusal says what to do - and a foreign site's page is told nothing new", repr(said))
    finally:
        unstub()
        S.Handler._own_fqdn_memo[:] = [0.0, ""]


def t_pending_table():
    """D5: the pending actions themselves - at most sixteen that are only followed, one per console and item with the
    newest winning, one thread per console and our own build last there, dropped only as the very action that
    was tried - and the library watch thread is what looks at them."""
    # REWRITTEN 4.0.0: the sixteen were the whole table, and an Update all of twenty rows pushed this PC's own work out of
    # it. What this PC has to do itself is never dropped for what it only watches.
    srv = make_server()
    for i in range(20):
        S.pl_pending_add(srv, {"kind": "watch" if i else "pack", "fid": "ps5", "cid": "cid5", "item": "it%d" % i, "n": i})
    S.pl_pending_add(srv, {"kind": "watch", "fid": "ps5", "cid": "cid5", "item": "it19", "n": 99})
    S.pl_pending_add(srv, {"kind": "watch", "fid": "ps4", "cid": "cid4", "item": "it19", "n": 100})
    rows = pend(srv)
    ok(len(rows) == 17 and [r["n"] for r in rows][-3:] == [18, 99, 100] and [r["n"] for r in rows][:2] == [0, 5],
       "D5: at most sixteen watched ones, the oldest of them goes, this PC's own stay; the newest press for one console "
       "and item wins", [r["n"] for r in rows])
    old = rows[-1]
    S.pl_pending_add(srv, {"kind": "restart", "fid": "ps4", "cid": "cid4", "item": "it19", "n": 101})
    S.pl_pending_drop(srv, old)
    ok(pend(srv)[-1]["n"] == 101, "...and ending an action never takes out the newer one that replaced it",
       [r["n"] for r in pend(srv)][-2:])
    srv = make_server()
    order = []
    for kind, fid, item in (("handover", "ps5", "ours"), ("restart", "ps5", "a"), ("restart", "ps4", "b"),
                            ("watch", "ps5", "c")):
        S.pl_pending_add(srv, {"kind": kind, "fid": fid, "cid": fid, "item": item})
    ANSWERS.clear()
    ANSWERS.update({"10.250.0.5": {"console": "cid5"}, "10.250.0.4": {"console": "cid4"}})
    threads = []
    stub(S._DetachedHandler, "_pl_pending_do", lambda self, a: order.append(a["item"]) or True)
    stub(S.pcfolders, "test_mode", lambda: False)
    try:
        n_ = S.pl_pending_tick(srv, now=time.time() + 1, start=threads.append)
        again = S.pl_pending_tick(srv, now=time.time() + 40, start=threads.append)
        for fn in threads:
            fn()
    finally:
        unstub()
    ok(n_ == 4 and again == 0 and len(threads) == 2 and order == ["a", "c", "ours", "b"] and not pend(srv),
       "D5: one thread per console, its actions in order and our own build last; a console still being "
       "looked at is left alone", repr((n_, again, len(threads), order)))
    # THE WATCH THREAD LOOKS (and a failure there never stops it).
    seen = []

    class Lib(object):
        gen, _held = 1, None

        def scan(self):
            pass
    httpd = type("H", (), {})()
    httpd.cfg, httpd.library = {"maintenance": {"auto_rescan": False}}, Lib()
    stub(S, "pl_pending_tick", lambda h: seen.append(h) or (_ for _ in ()).throw(RuntimeError("x")))
    stub(S, "refresh_library_roots", lambda cfg: ([], False))
    stub(S, "migrate_other_drives", lambda h: [])
    stub(S.pcfolders.DRIVES, "tick", lambda force=False: False)
    try:
        did = S.library_watch_tick(httpd, {"tick": 0})
    finally:
        unstub()
    ok(seen == [httpd] and did.get("rescanned") is False,
       "D5: every tick of the library watch thread looks at the pending actions", repr((seen, did))[:200])


def t_pending_restart_and_watch():
    """D6/H1: the restart only this PC's own transfer held back is asked for again when that has finished; and a row
    the console keeps itself is followed, read only, until the Queue row can say how it ended."""
    elf = _elf("ftpsrv-w.elf", b"\x21" * 500)
    esha = P.sha256(elf)
    ftp = dict(FTP5, sha256=esha)

    def row(k="restart"):
        return {"name": "ftpsrv", "kind": "fetch", "lane": "fetch", "console": "", "phb": {
            "item": "ftpsrv", "platform": "PS5", "targets": ["ps5"],
            "steps": [{"k": "deliver", "state": "done", "console": "ps5"},
                      {"k": k, "state": "queued", "console": "ps5", "why": "pc-busy", "msg": "w"}],
            "per": {"ps5": {"outcome": "delivered", "next": "", "staged_how": "", "helper": "", "waits": "x"}},
            "outcome": "delivered", "next": "", "staged_how": "", "helper": ""}}

    def look(srv, answer, says, act, items=None):
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = answer
        if not pend(srv):
            S.pl_pending_add(srv, dict({"fid": "ps5", "cid": "cid5", "item": "ftpsrv", "platform": "PS5",
                                        "title": "ftpsrv", "job": "job-1", "stem": "ftpsrv"}, **act))
        srv.__dict__.pop("_pl_pending_at", None)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", says)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue(items or [ftp]))
        stub(P, "local_path", lambda cfg, it: elf)
        stub(S.pcfolders, "test_mode", lambda: False)
        stub(P.time, "sleep", lambda s: None)
        try:
            S.pl_pending_tick(srv, start=lambda fn: fn())
        finally:
            unstub()
    srv = make_server()
    srv.queue.add(row())
    srv.queue.add({"name": "game", "kind": "base", "lane": "install", "console": "ps5"})
    srv.queue.tasks["job-2"]["state"] = "transferring"
    says = Ps5Says(apply={"restart": "started", "rid": 3})
    act = {"kind": "restart"}
    look(srv, ps5_runs("ftpsrv", esha), says, act)
    ok(not says.calls and len(pend(srv)) == 1, "H1: this PC still pushes to that console - nothing is asked of it",
       repr(says.calls))
    srv.queue.tasks["job-2"]["state"] = "playable"
    look(srv, ps5_runs("ftpsrv", esha), says, act)
    phb = srv.queue.tasks["job-1"]["phb"]
    ok(len(says.asked("/api/payloads/apply", stage="0", restart="1", defer="1")) == 1 and not pend(srv)
       and not says.asked("/api/payloads/apply", pc_busy="1") and step_of(phb, "restart").get("state") == "done"
       and phb.get("outcome") == "running",
       "H1: the transfer has finished - it is restarted, and the Queue row says so", repr((says.calls, phb))[:500])
    # A NEWER ONE TAKES ITS PLACE - an Update waits for the game, and Run is pressed as well: nobody writes that row's last word
    # any more, and it said that it waits for good, on the item's tile as well.
    for k, was, out in (("restart", {"kind": "watch", "act": "restart"}, "delivered"), ("restart", {"kind": "restart"}, "delivered"),
                        ("run", {"kind": "watch", "act": "run-once"}, "delivered"), ("unpack", {"kind": "pack"}, "delivered"),
                        ("restart", {"kind": "handover"}, "staged")):
        srv = make_server()
        srv.queue.add(row(k))
        phb = srv.queue.tasks["job-1"]["phb"]
        phb["per"]["ps5"]["outcome"] = phb["outcome"] = out
        base = {"fid": "ps5", "cid": "cid5", "item": "ftpsrv", "platform": "PS5", "title": "ftpsrv"}
        for _ in range(2):
            S.pl_pending_add(srv, dict(base, job="job-1", **was))
        mine = step_of(phb, k).get("state")
        S.pl_pending_add(srv, dict(base, job="", kind="restart", again=1))
        ok(mine == "queued" and (step_of(phb, k).get("state"), step_of(phb, k).get("why")) == ("skipped", "own-row")
           and (phb["outcome"], phb["next"]) == ("delivered", "") and "waits" not in phb["per"]["ps5"] and len(pend(srv)) == 1,
           "D5: the row of a %s that a newer press takes the place of says where the copy is, and waits no longer - its own row's "
           "next look leaves it as it is" % (was.get("act") or was["kind"]), repr((mine, phb))[:400])
    # HELD BY SOMETHING ELSE BY THEN: the console's row, followed from here.
    srv = make_server()
    srv.queue.add(row())
    look(srv, ps5_runs("ftpsrv", esha, busy=1), Ps5Says(apply=dict(DEFERRED, why="transfer-running")), act)
    ok([a["kind"] for a in pend(srv)] == ["watch"] and step_of(srv.queue.tasks["job-1"]["phb"], "restart").get("state")
       == "queued", "...and one the console itself holds by then becomes the console's row", repr(pend(srv)))
    # FOLLOWED: there, acting, gone.
    mine = {"stem": "ftpsrv", "action": "restart", "acting": False}
    says = Ps5Says(rows=[mine])
    look(srv, ps5_runs("ftpsrv", esha), says, act)
    ok(len(pend(srv)) == 1 and not says.asked("/api/payloads/apply") and [c[1] for c in says.calls] == [False],
       "D6: a row still waiting on the console is only read", repr(says.calls))
    look(srv, ps5_runs("ftpsrv", esha), Ps5Says(rows=[dict(mine, acting=True)]), act)
    ok(step_of(srv.queue.tasks["job-1"]["phb"], "restart").get("state") == "doing", "...doing it: the step says so",
       repr(srv.queue.tasks["job-1"]["phb"]["steps"]))
    look(srv, ps5_runs("ftpsrv", esha, ran=esha), Ps5Says(rows=[]), act)
    phb = srv.queue.tasks["job-1"]["phb"]
    ok(not pend(srv) and step_of(phb, "restart").get("state") == "done" and phb.get("outcome") == "running",
       "...gone and the new copy runs: the row ends as running", repr(phb)[:300])
    srv = make_server()
    srv.queue.add(row())
    look(srv, ps5_runs("ftpsrv", esha), Ps5Says(rows=[]), {"kind": "watch", "act": "restart"})
    phb = srv.queue.tasks["job-1"]["phb"]
    ok(not pend(srv) and step_of(phb, "restart").get("state") == "skipped" and phb.get("next") == "restart",
       "...gone (the console restarted, or gave it up) and the old copy still runs: said, never 'waits' for ever",
       repr(phb)[:300])
    srv = make_server()
    srv.queue.add(row("run"))
    wk = dict(WKI, sha256=esha)
    a2 = {"kind": "watch", "act": "run-once", "item": "webkit-autoloader-installer", "stem":
          "webkit-autoloader-installer", "sha": esha}
    ans = ps5_runs("webkit-autoloader-installer", esha, live=False)
    ans["state"]["ran"] = [{"n": "webkit-autoloader-installer", "sha": esha, "rv": "", "path": "/x", "at": 1,
                            "boot": 1, "up": 1, "now": False, "by": "run"}]
    look(srv, ans, Ps5Says(rows=[]), a2, items=[wk])
    ok(step_of(srv.queue.tasks["job-1"]["phb"], "run").get("msg") == "Ran once to finish the update"
       and not pend(srv), "...and an installer the console ran later reads as one that ran",
       repr(srv.queue.tasks["job-1"]["phb"])[:300])


PACKIT = {"id": "switchlauncher", "kind": "homebrew", "platform": "PS5", "title": "SwitchLauncher", "have": True,
          "shape": "zip", "ext": ".zip", "file": "SwitchLauncher-1.005.000.zip", "asset": "SwitchLauncher-1",
          "version": "1.005.000", "version_from": "release", "repo": "kasobos67/SwitchLauncher",
          "pack_dir": {"switch-ui": "/data/prosperoeden/launchers/switch-ui"}}
EDEN = {"id": "prosperoeden", "kind": "homebrew", "platform": "PS5", "title": "ProsperoEden", "have": False}


def t_pack_lane():
    """E7.12/D3: a data pack goes to the console's pack folder as it is, with its sha, and the console's marked
    apply?action=pack puts it in place; each of its answers is a state of the row and none of them a second
    press; nothing is sent to a console that does not know the lane, or whose app is not there."""
    z = os.path.join(_TMP, "SwitchLauncher-1.005.000.zip")
    with io.open(z, "wb") as f:
        f.write(b"PK\x03\x04" + b"\x22" * 900)
    zsha = P.sha256(z)
    it = dict(PACKIT, sha256=zsha)
    spec = "switch-ui:/data/prosperoeden/launchers/switch-ui"
    up = {"id": "switchlauncher", "platform": "PS5", "console": "ps5", "tag": "v1.005.000", "sha": zsha,
          "mode": "update", "from": "updates"}

    class B(FakeBridge2):
        data, on, jobs = ("prosperoeden", "pkg-mutant-shop"), b"", None

        def fs_list(self, path, timeout=0):
            return [{"name": n_, "dir": True} for n_ in self.data] if path == "/data" else []

        def fs_mkdir(self, path):
            return True

        def fs_read(self, path, timeout=0):
            return self.on if path == "/data/prosperoeden/launchers/switch-ui/manifest.json" else None

        def engine_job(self):
            return self.jobs.pop(0) if self.jobs else {}

    def go(says, caps=CAPS, data=None, on=b"", jobs=None, fn="_payloads_deliver", body=up):
        cls = type("B2", (B,), {"data": data if data is not None else B.data, "on": on, "jobs": list(jobs or [])})
        return on_ps5(ps5_runs("x", "ec" * 32, caps=caps, live=False), says, [it, EDEN], z, fn, body, bridge=cls)
    start = {"ok": True, "started": True, "job_id": 12, "pack": "queued"}
    d, srv, says = go(Ps5Says(pack=[start]), jobs=[{"job_id": 12, "state": "installing"},
                                                   {"job_id": 12, "state": "done",
                                                    "msg": "The new pack (1.005.000) is in place."}])
    w = srv.fleet.bridges["ps5"].writes
    ap = says.asked("/api/payloads/apply")
    q = ap[0][0] if ap else {}
    ok([x[0] for x in w] == ["/data/pkg-mutant-shop/payloads/packs/SwitchLauncher-1.005.000.zip"] and len(ap) == 1
       and ap[0][1] is True and q.get("action") == "pack" and q.get("sha") == zsha
       and P.urllib.parse.unquote(q.get("pack", "")) == spec and q.get("item") == "switchlauncher",
       "E7.12: the zip goes into the console's pack folder, then one marked apply with action=pack, its sha, "
       "the map and the item", repr((w, says.calls)))
    ok(d.get("outcome") == "delivered" and step_of(d, "unpack").get("state") == "done"
       and step_of(d, "unpack").get("msg") == "The new pack (1.005.000) is in place." and not srv.queue.order,
       "...its job is followed to the end; no package is installed and no folder is copied", repr(d)[:400])
    # A GAME OR APP RUNS: the console does it later; this PC follows it.
    d, srv, says = go(Ps5Says(pack=[{"ok": False, "error": "deferred", "deferred": True, "why": "game-running"}]))
    ok(d.get("ok") and step_of(d, "unpack").get("state") == "queued" and d.get("next") == ""
       and step_of(d, "unpack").get("msg", "").startswith("Waits for the game or app to close, then the new pack is")
       and [(a["kind"], a["act"]) for a in pend(srv)] == [("watch", "pack")],
       "E7.12: 409 deferred - it waits on the console, with nothing to press", repr((d, pend(srv)))[:400])
    # NO ROOM FOR ITS ROW: sixteen other updates wait on that console. It keeps nothing and lets the zip go, so this PC
    # sends it again by itself once there is room.
    # REWRITTEN 4.0.0: this fed the PC {"error": "deferred", "deferred": false}, an answer no console gives any more -
    # the console says too_many_waiting, and its zip is gone, so asking again alone could only be answered 404.
    full = {"ok": False, "error": "too_many_waiting", "detail": "Too many updates already wait on this console, so this "
                                                                "pack was not kept. Update it again later."}
    with io.open(os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), encoding="utf-8", errors="replace") as f:
        src_c = f.read()
    said_c = re.sub(r'"\s*\n\s*"', "", src_c[src_c.index("static void pl_apply_pack(int fd"):][:9000])
    ok('"%s" : "not_kept"' % full["error"] in said_c and '"%s"' % full["detail"] in said_c
       and '\\"deferred\\":%s' not in said_c
       and re.search(r"^#define PL_DEFER_MAX\s+(\d+)\s*$", src_c, re.M).group(1) == str(S.PL_CONSOLE_ROWS),
       "the answer and the number of rows are the console's own [ps5-app/onconsole/server.c]")
    sixteen = [{"stem": "other%d" % i, "action": "restart", "acting": False} for i in range(S.PL_CONSOLE_ROWS)]

    def refused():
        """A pack the console had no room for, pressed from a Queue row: (answer, server, its one pending action)."""
        s = make_server()
        s.queue.add({"name": "SwitchLauncher", "kind": "fetch", "lane": "fetch", "console": "", "phb": {
            "item": "switchlauncher", "platform": "PS5", "targets": ["ps5"],
            "steps": [{"k": "deliver", "state": "done", "console": "ps5"},
                      {"k": "unpack", "state": "queued", "console": "ps5", "why": "others-waiting", "msg": "w"}],
            "per": {"ps5": {"outcome": "delivered", "next": "", "staged_how": "", "helper": "", "waits": "x"}},
            "outcome": "delivered", "next": "", "staged_how": "", "helper": ""}})
        placed = {"job_id": 12, "state": "done", "msg": "The new pack (1.005.000) is in place."}
        cls = type("B2", (B,), {"on": b"", "jobs": [placed]})
        d_, s, says_ = on_ps5(ps5_runs("x", "ec" * 32, caps=CAPS, live=False), Ps5Says(pack=[dict(full)]), [it, EDEN], z,
                              "_payloads_deliver", dict(up, _job="job-1"), srv=s, bridge=cls)
        return d_, s, (pend(s) or [{}])[0]

    def again(srv_, says_, now=None):
        """The next look at what this PC left for later."""
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = ps5_runs("x", "ec" * 32, caps=CAPS, live=False)
        srv_.__dict__.pop("_pl_pending_at", None)
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", says_)
        stub(P, "live_catalog", catalogue([it, EDEN]))
        stub(S.pcfolders, "test_mode", lambda: False)
        stub(P.time, "sleep", lambda s_: None)
        try:
            S.pl_pending_tick(srv_, now=now, start=lambda fn_: fn_())
        finally:
            unstub()
        phb_ = srv_.queue.tasks["job-1"]["phb"]
        return len(srv_.fleet.bridges["ps5"].writes), step_of(phb_, "unpack"), phb_
    d, srv, act = refused()
    ok(d.get("ok") and d.get("outcome") == "delivered" and step_of(d, "unpack").get("state") == "queued"
       and step_of(d, "unpack").get("msg") == "Waits for the console's other waiting updates, then the new pack is put in place"
       and d.get("waits") == "others-waiting" and len(pend(srv)) == 1 and act.get("kind") == "pack"
       and (act.get("ask") or {}).get("sha") == zsha,
       "D3: a pack the console had no room for is not handed back as a press - it waits on this PC", repr((d, act))[:500])
    n1, st, _p = again(srv, Ps5Says(rows=sixteen))
    n2, _st, _p = again(srv, lambda ip, path, post=False, timeout=8: (0, None))
    ok((n1, n2) == (1, 1) and pend(srv) == [act] and st.get("state") == "queued",
       "D3: ...nothing is sent while sixteen others still wait there, nor while its list is not answered",
       repr((n1, n2, pend(srv)))[:300])
    says = Ps5Says(rows=sixteen[1:], pack=[start])
    n3, st, phb = again(srv, says)
    ap = says.asked("/api/payloads/apply", action="pack")
    ok(n3 == 2 and srv.fleet.bridges["ps5"].writes[1][0] == srv.fleet.bridges["ps5"].writes[0][0] and len(ap) == 1
       and ap[0][1] is True and ap[0][0].get("sha") == zsha and not pend(srv) and st.get("state") == "done"
       and st.get("msg") == "The new pack (1.005.000) is in place." and phb.get("outcome") == "delivered",
       "D3: ...with room for it the zip is sent again, then asked for again - and the Queue row says it is in place",
       repr((n3, says.calls, phb))[:500])
    d, srv, act = refused()
    again(srv, Ps5Says(rows=sixteen[1:] + [{"stem": "switchlauncher", "action": "pack", "acting": False}],
                       pack=[{"ok": False, "error": "deferred", "deferred": True, "why": "game-running"}]))
    ok([(a["kind"], a.get("act")) for a in pend(srv)] == [("watch", "pack")]
       and step_of(srv.queue.tasks["job-1"]["phb"], "unpack").get("why") == "game-running",
       "D3: ...or the console keeps it by then (in its item's own row, for one), and this PC only follows that",
       repr(pend(srv))[:300])
    # REWRITTEN 4.0.0: it was sent three times within thirty minutes, and then "goes on the console with the next Update".
    # The pauses grow instead; days later it still goes there by itself, and only eight refusals end it.
    d, srv, act = refused()
    says = Ps5Says(rows=[], pack=[dict(full), {"ok": False, "error": "not_kept"}] + [dict(full)] * 6)
    seen, gaps = [], []
    for _ in range(S.PL_OWED_TRIES):
        seen.append(again(srv, says)[0])
        gaps.append(round((act.get("next_try") or 0) - time.time(), -1))
        seen.append(again(srv, says)[0])                      # at once: not before its pause is over
        act["next_try"] = 0
    st = step_of(srv.queue.tasks["job-1"]["phb"], "unpack")
    ok(seen == [2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9] and gaps[:5] == [30, 120, 600, 3600, 21600] and not pend(srv)
       and st.get("state") == "skipped" and st.get("why") == "gave-up" and "press Update to try again" in st.get("msg", ""),
       "D3: ...sent again after pauses that grow, eight times at most, then the row says so", repr((seen, gaps, st)))
    d, srv, act = refused()
    again(srv, Ps5Says(rows=[], pack=[dict(full)]))
    kept = pend(srv) == [act]
    act["next_try"] = 0
    act["at"] -= 3 * 86400
    n4, st, _p = again(srv, Ps5Says(rows=[], pack=[start]))
    ok(kept and n4 == 3 and not pend(srv) and st.get("state") == "done",
       "D3: ...and three days after the press it still goes there by itself", repr((kept, n4, st)))
    d, srv, act = refused()
    srv.fleet.bridges["ps5"].on = b'{"name": "x", "version": "1.005.000"}'
    n5, st, _p = again(srv, Ps5Says(rows=[], pack=[start]))
    ok(n5 == 1 and not pend(srv) and st.get("state") == "done",
       "D3: ...another PC put that release there meanwhile: nothing is sent twice", repr((n5, st)))
    # REWRITTEN 4.0.0: "that one goes with its own Update" left it to a press. It is delivered by a row of its own.
    d, srv, act = refused()
    act["ask"]["sha"] = "ab" * 32
    n6, st, _p = again(srv, Ps5Says(rows=[], pack=[start]))
    new = [t for t in srv.queue.tasks.values() if t["id"] != "job-1"]
    ok(n6 == 1 and not pend(srv) and st.get("state") == "skipped" and len(new) == 1
       and new[0]["fetch"]["mode"] == "update" and [e["body"]["console"] for e in new[0]["fetch"]["then"]] == ["ps5"],
       "D3: ...another release is on this PC by then: that one goes, by a row of its own", repr((n6, st, new))[:400])
    # IT DID NOT ARRIVE WHOLE: sent once more by itself.
    d, srv, says = go(Ps5Says(pack=[{"ok": False, "error": "sha_mismatch"}, start]),
                      jobs=[{"job_id": 12, "state": "done", "msg": ""}])
    ok(len(srv.fleet.bridges["ps5"].writes) == 2 and len(says.asked("/api/payloads/apply")) == 2
       and d.get("outcome") == "delivered", "D1: an upload that did not arrive whole is sent once more by itself",
       repr(d)[:300])
    d, srv, says = go(Ps5Says(pack=[{"ok": False, "error": "sha_mismatch"}] * 3))
    ok(len(srv.fleet.bridges["ps5"].writes) == 2 and d.get("outcome") == "failed"
       and step_of(d, "unpack").get("why") == "sha_mismatch", "...once, and then the row says what happened",
       repr(d)[:300])
    # ITS APP IS NOT THERE: said before a byte is sent, or by the console.
    d, srv, says = go(Ps5Says(pack=[start]), data=("pkg-mutant-shop",))
    ok(not srv.fleet.bridges["ps5"].writes and not says.asked("/api/payloads/apply") and d.get("outcome") == "failed"
       and d.get("message") == "ProsperoEden is not installed on this PS5."
       and step_of(d, "deliver").get("say") == "phb_pack_no_app",
       "E7.12: the app it belongs to is not installed - nothing is sent, and the row names it", repr(d)[:300])
    d, srv, says = go(Ps5Says(pack=[{"ok": False, "error": "no-app"}]), data=())
    ok(d.get("outcome") == "failed" and step_of(d, "unpack").get("msg") == "ProsperoEden is not installed on this PS5.",
       "...and the console's own 409 no-app is the same answer", repr(d)[:300])
    for err, det in (("bad_pack", "That place belongs to an app."), ("bad_name", ""), ("bad_sha", ""), ("bad_item", "")):
        d, srv, says = go(Ps5Says(pack=[{"ok": False, "error": err, "detail": det}]))
        ok(d.get("outcome") == "failed" and step_of(d, "unpack").get("msg") == (det or "The PS5 did not take the pack.")
           and not pend(srv), "E7.12: %s is said, never retried" % err, repr(d)[:200])
    # A CONSOLE THAT DOES NOT KNOW THE LANE, AND THE VERSION THAT IS THERE ALREADY.
    d, srv, says = go(Ps5Says(pack=[start]), caps=None)
    ok(not srv.fleet.bridges["ps5"].writes and not says.calls and d.get("outcome") == "skipped"
       and step_of(d, "deliver").get("say") == "phb_upd_need_shop_update",
       "E7.12: a console older than 4.0.0 is sent nothing - its shop has to be updated first", repr(d)[:300])
    d, srv, says = go(Ps5Says(pack=[start]), on=b'{"name": "x", "version": "1.005.000"}')
    ok(not srv.fleet.bridges["ps5"].writes and d.get("outcome") == "current",
       "...and the version its folder already holds is not sent again", repr(d)[:300])
    # ITS TILE'S INSTALL IS THE SAME LANE - never the app-folder one, which would unpack it on this PC.
    d, srv, says = go(Ps5Says(pack=[start]), jobs=[{"job_id": 12, "state": "done", "msg": ""}], fn="_payloads_act",
                      body=("install", {"id": "switchlauncher", "platform": "PS5", "console": "ps5"}))
    ok(d.get("ok") and len(says.asked("/api/payloads/apply", action="pack")) == 1 and not srv.queue.order
       and d.get("message") == "The new pack is in place.", "E7.12: Install on its tile puts the pack in place too",
       repr(d)[:300])
    d, srv, says = go(Ps5Says(pack=[start]), fn="_payloads_act", on=b'{"name": "x", "version": "1.006.000"}',
                      body=("install", {"id": "switchlauncher", "platform": "PS5", "console": "ps5", "force": 1}),
                      jobs=[{"job_id": 12, "state": "done", "msg": "The new pack is in place."}])
    ok(d.get("outcome") == "current" and d.get("say") == "phb_newer_there" and not srv.fleet.bridges["ps5"].writes and not says.calls,
       "E7.12: ...and not over a newer one, which only its folder names", repr((d, says.calls))[:300])
    # AND ITS DOWNLOAD IS NEVER OPENED ON THIS PC.
    opened = []
    srv = make_server()
    rel = {"tag": "v1.006.000", "lane": "api", "assets": [{"name": "SwitchLauncher-1.006.000.zip", "size": 9,
                                                           "digest": "sha256:" + zsha, "url": "u"}]}
    stub(P, "live_catalog", catalogue([it]))
    stub(P, "upstream_lanes", lambda i, **kw: (json.loads(json.dumps(rel)), []))
    stub(P, "download_asset", lambda cfg, item, a, **kw: (True, "Downloaded.", ""))
    stub(P, "local_path", lambda cfg, i: z)
    stub(P, "remember_version", lambda *a, **k: True)
    stub(P, "proves_release", lambda *a, **k: False)
    h = S._DetachedHandler(srv)
    h._open_archive = lambda *a, **k: opened.append(a) or (True, "Opened.", {})
    try:
        u = _doc(h._payloads_update({"id": "switchlauncher", "platform": "PS5", "_job": 1, "deliver": 1}))
        g = _doc(h._payloads_get({"id": "switchlauncher", "platform": "PS5", "_job": 1, "deliver": 1}))
    finally:
        unstub()
    ok(u.get("ok") and g.get("ok") and not opened, "E7.12: a pack's zip is never unpacked on this PC", repr((u, opened)))


KRAKEN = {"id": "kraken-mount", "kind": "payload", "platform": "PS5", "file": "kraken-mount.elf", "asset": "kraken-mount",
          "title": "Kraken Mount", "have": True, "shape": "elf", "version": "0.4.4", "version_from": "content",
          "on_update": "stage", "game_guard": True, "port": 8097, "probe": "http", "conflicts": ["shadowmountplus"]}


def t_conflicts():
    """E7.7: Run of Kraken Mount while ShadowMountPlus runs - or the other way round, or a Send that would start it -
    is refused (409 conflict, both named) before a byte is written or anything started; a copy that already
    runs is only replaced; and the console's own 409 reads the same."""
    elf = _elf("conflict.elf", b"\x23" * 400)
    items = [dict(SMP, sha256=P.sha256(elf)), dict(KRAKEN, sha256=P.sha256(elf))]
    for pressed, runs, names in (("kraken-mount", "shadowmountplus", ("ShadowMountPlus", "Kraken Mount")),
                                 ("shadowmountplus", "kraken-mount", ("Kraken Mount", "ShadowMountPlus"))):
        for what in ("run", "send"):
            ans = ps5_runs(runs, "ec" * 32)
            ans["state"]["live_asked"] = ["shadowmountplus", "kraken-mount"]
            srv = make_server()
            srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
            h = S._DetachedHandler(srv)
            codes = []
            real = h._json
            h._json = lambda o, c=200: codes.append(c) or real(o, c)
            says = Ps5Says()
            ANSWERS.clear()
            ANSWERS["10.250.0.5"] = ans
            stub(P, "console_state", fake_console_state)
            stub(P, "console_json", says)
            stub(P, "live_catalog", catalogue(items))
            stub(P, "local_path", lambda cfg, it: elf)
            stub(P, "known_versions", lambda root=None: {})
            try:
                d = _doc(h._payloads_act(what, {"id": pressed, "platform": "PS5", "console": "ps5", "confirm": 1}))
            finally:
                unstub()
            b = srv.fleet.bridges["ps5"]
            ok(d.get("ok") is False and d.get("error") == "conflict" and codes == [409] and d.get("other") == runs
               and d.get("why") == "phb_conflict_running" and d.get("message") ==
               "%s is running - stop it from its own page before starting %s." % names
               and not b.writes and not b.pm.loaded and not says.calls,
               "E7.7: %s of %s while %s runs is refused before anything is written" % (what, pressed, runs),
               repr((d, codes, b.writes, says.calls))[:500])
    ans = ps5_runs("shadowmountplus", "ec" * 32)
    ans["state"]["live_asked"] = ["shadowmountplus", "kraken-mount"]
    ans["state"]["live"].append("kraken-mount.elf")
    d, srv, says = on_ps5(ans, Ps5Says(apply={"restart": "started", "rid": 3}), items, elf, "_payloads_act",
                          ("send", {"id": "shadowmountplus", "platform": "PS5", "console": "ps5", "confirm": 1}))
    ok(d.get("ok") is True and d.get("restarted"), "...while a copy that already runs may still be replaced", repr(d))
    # THE CONSOLE'S OWN 409: worded with both names when the catalogue knows them, never with a stem.
    gone = dict(KRAKEN, have=False)
    for other, want in (("shadowmountplus", "ShadowMountPlus is running - stop it from its own page before starting "
                                            "Kraken Mount."),
                        ("somebody-else", "Another payload that cannot run beside this one is running - stop it.")):
        ans = ps5_runs("kraken-mount", "ec" * 32, live=False)
        d, srv, says = on_ps5(ans, Ps5Says(), [items[0], gone], {"shadowmountplus": elf}, "_payloads_act",
                              ("run", {"id": "kraken-mount", "platform": "PS5", "console": "ps5", "confirm": 1}),
                              extra={"console_load": lambda b_, it, _o=other, **k: P.LoadRefusal(
                                  {"ok": False, "error": "conflict", "other": _o, "detail": "Another payload that "
                                   "cannot run beside this one is running - stop it"}, 409)})
        ok(d.get("ok") is False and d.get("error_code") == "conflict" and d.get("message") == want
           and d.get("other") == other, "E7.7: the console's own refusal of a load says the same (%s)" % other,
           repr(d)[:300])


def t_load_refusals():
    """B4/E5: a console that refuses a payload's own load (a raw payload it cannot name, a plugin, a program for
    another machine) is said in its words at every Run site - never "did not start", and never followed by
    the bytes to GoldHEN's loader."""
    raw = os.path.join(_TMP, "tool-ps4.bin")
    with io.open(raw, "wb") as f:
        f.write(b"\x90" * 500)
    it4 = {"id": "tool-ps4", "kind": "payload", "platform": "PS4", "file": "tool-ps4.bin", "title": "Tool", "have": True,
           "shape": "bin", "version": "1.0", "version_from": "content", "port": 0, "runnable": True,
           "file_as": "tool.bin", "sha256": P.sha256(raw)}
    for err, key, said in (("unknown-raw-payload", "phb_not_runnable",
                            "Not recognised - this app does not run unknown raw payloads"),
                           ("elf_not_payload", "send_elf_not_payload", "This is a plugin, not a payload."),
                           ("elf_wrong_arch", "send_elf_wrong_arch", "This program is not built for a PlayStation.")):
        for label, here, current in (("the copy there is these bytes", raw, True), ("not on this PC", None, False)):
            srv = make_server()
            posted, loads = [], []
            # (REWRITTEN 4.0.0: the console answers. One that does not is sent nothing, so nothing is started there either.)
            ANSWERS.clear()
            ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"live_asked": ["tool"], "have": [
                {"n": "tool.bin", "s": 500, "m": 1, "sha": P.sha256(raw) if current else "ab" * 32, "rv": "", "vf": ""}]})
            stub(P, "console_state", fake_console_state)
            stub(P, "live_catalog", catalogue([dict(it4, have=bool(here))]))
            stub(P, "local_path", lambda cfg, x, _h=here: _h)
            stub(P, "console_copy_is_current", lambda b, cfg, x, _c=current: _c)
            stub(P, "console_load", lambda b, x, **k: loads.append(x.get("file")) or P.LoadRefusal(
                {"ok": False, "error": err}, 409))
            stub(P, "send_ps4", lambda *a, **k: posted.append(a) or (True, "Sent"))
            try:
                d = _doc(S._DetachedHandler(srv)._payloads_act("run", {
                    "id": "tool-ps4", "platform": "PS4", "console": "ps4", "confirm": 1, "via_peer": 1}))
            finally:
                unstub()
            ok(len(loads) == 1 and not posted and d.get("ok") is False and d.get("error_code") == err
               and d.get("why") == key and d.get("message") == said,
               "B4/E5: Run (%s) of a file the console refuses as %s says so, and posts it nowhere" % (label, err),
               repr((d, posted, loads))[:300])
    # ...AND THE SEND THAT STARTS IT ON A CONSOLE THAT ANSWERS: under its one .bin name (E5).
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"live_asked": ["tool"]})
    for refused in (True, False):
        srv = make_server()
        loads = []
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"live_asked": ["tool"]})
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([it4]))
        stub(P, "local_path", lambda cfg, x: raw)
        stub(P, "known_versions", lambda root=None: {})
        stub(P, "deploy_payload", lambda *a, **k: {"ok": True, "bytes": 500, "staged": "/data/payloads/tool.bin",
                                                   "steps": [], "restart": "", "sha": it4["sha256"]})
        stub(P, "console_load", lambda b, x, **k: loads.append(x.get("file")) or (
            P.LoadRefusal({"ok": False, "error": "unknown-raw-payload"}, 409) if refused else True))
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_act("send", {"id": "tool-ps4", "platform": "PS4",
                                                                    "console": "ps4", "confirm": 1}))
        finally:
            unstub()
        ok(loads == ["tool.bin"] and d.get("ok") is (not refused)
           and (d.get("why") == "phb_not_runnable" if refused else d.get("message") == "Sent Tool to the PS4."),
           "E5: a PS4 .bin is started by its one name there, %s" % ("and a refusal of it is said" if refused
                                                                    else "and reads as sent"), repr((loads, d))[:300])
    # A RAW FILE THE FOLDER DOES NOT RECOGNISE is not sent at all (payloads.raw_bin_refusal): said, with its key.
    srv = make_server()
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([dict(it4, runnable=False)]))
    stub(P, "local_path", lambda cfg, x: raw)
    stub(P, "known_versions", lambda root=None: {})
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act("run", {"id": "tool-ps4", "platform": "PS4", "console": "ps4",
                                                               "confirm": 1}))
    finally:
        unstub()
    ok(d.get("ok") is False and d.get("error_code") == "not-runnable" and d.get("why") == "phb_not_runnable"
       and not srv.fleet.bridges["ps4"].writes, "E5: ...and one nothing recognises is never sent", repr(d)[:300])


def t_update_rows_400():
    """E7.6/F6: the Updates rows this file computes, over the 4.0.0 cases of update_rows_cases.json that are its own:
    a tag re-published with other bytes (folder copy, console copy, and the two controls), a tag with no
    number, a local-only item; an older copy of an item has no row."""
    doc = json.load(io.open(os.path.join(HERE, "fixtures", "update_rows_cases.json"), encoding="utf-8"))
    want = ["republished-nanodns-ps4-pc", "republished-nanodns-ps4-console", "republished-ftpsrv-ps4-pc",
            "republished-needs-a-digest", "republished-already-taken", "gtavi-latest-tag-never-over-v130-pc",
            "gtavi-latest-tag-never-over-v130-console", "gtavi-v131-over-v130", "local-only-no-row"]
    cases = dict((c["id"], c) for c in doc["cases"] if c["id"] in want)
    ok(sorted(cases) == sorted(want), "the shared table still has the rows this file answers", sorted(cases))

    def rows_of(items, rel, cst=None, apps=None, plat="PS4"):
        srv = make_server()
        fid = "ps4" if plat == "PS4" else "ps5"
        srv.fleet.bridges[fid]._apps = apps if apps is not None else []
        stub(P, "console_state", lambda ip, timeout=6.0, **kw: cst)
        stub(P, "console_record", lambda *a, **k: False)
        stub(P, "remember_version", lambda *a, **k: True)
        stub(P, "live_catalog", lambda cfg, web: ({"items": items}, "sig"))
        stub(P, "sweep_upstreams", lambda its, **kw: [json.loads(json.dumps(rel)) for _ in its])
        stub(P, "gh_token", lambda cfg: "")
        try:
            return _doc(S._DetachedHandler(srv)._payloads_updates({"console": [fid]} if cst is not None else {}
                                                                  ))["items"]
        finally:
            unstub()
    for cid in want:
        c = cases.get(cid)
        if not c:
            continue
        it, f, cst = dict(c["item"]), c.get("console"), None
        if f is not None:
            cst = {"live": set(), "have": {}, "have_v": {}, "taken": {}, "kept": {}, "version": ""}
            if f.get("payload"):
                cst["have"][f["payload"]["stem"]] = f["payload"]["size"]
                if f.get("note"):
                    cst["have_v"][f["payload"]["stem"]] = f["note"]
        got = rows_of([it], dict(c["release"], url="u", published="x"), cst, plat=it["platform"])
        e = dict(c["expect"], **(c.get("expect_400") or {}))
        row = got[0] if got else None
        if e.get("row") is False:
            ok(row is None, "F6: %s - %s" % (cid, c["what"][:90]), repr(row)[:300])
            continue
        good = (row is not None and bool(row["newer"]) == (e["bucket"] == "rows") and row["have"] == e["have"]
                and (e["bucket"] == "rows" or not row["why"]) and ("why" not in e or row["why"] == e["why"])
                and ("have_from" not in e or row["have_from"] == e["have_from"]))
        ok(good, "E7.6: %s - %s" % (cid, c["what"][:100]),
           repr(row and dict((k, row[k]) for k in ("have", "tag", "newer", "why", "have_from")))[:300])
    nano = cases["republished-nanodns-ps4-pc"]
    older = dict(nano["item"], superseded=True, version="0.3", sha256="00" * 32)
    got = rows_of([dict(nano["item"]), older], dict(nano["release"], url="u", published="x"))
    ok(len(got) == 1 and got[0]["have"] == "0.4", "C5/F6: an older copy of the same item is not a row of its own",
       repr([r["have"] for r in got]))
    # ONLY WHAT THIS PC'S OWN RECORD SAYS IS THAT RELEASE: a copy dated by its own bytes is not "re-published".
    got = rows_of([dict(nano["item"], version_from="content")], dict(nano["release"], url="u", published="x"))
    ok(got and got[0]["newer"] is False and got[0]["why"] != "republished",
       "E7.6: a version read out of the file itself proves no release", repr(got)[:200])
    # AN APP FOLDER IS KNOWN BY THE ARCHIVE IT CAME OUT OF (the note beside it), never by its eboot.
    app = tempfile.mkdtemp(prefix="pms-rep-")
    tid_dir = os.path.join(app, "PPSA77777")
    os.makedirs(tid_dir)
    fold = {"id": "PPSA77777", "kind": "homebrew", "platform": "PS5", "title_id": "PPSA77777", "title": "Emu",
            "shape": "folder", "ext": ".zip", "asset": "Emu", "repo": "a/emu", "have": True, "version": "alpha-2",
            "version_from": "release", "size": 5, "sha256": "", "eboot_sha": "99" * 32}
    rel = {"tag": "alpha-2", "lane": "github", "assets": [{"name": "Emu.zip", "size": 9,
                                                           "digest": "sha256:" + "aa" * 32}]}
    for note_sha, want_new in (("bb" * 32, True), ("aa" * 32, False), ("", False)):
        stub(P, "local_path", lambda cfg, x: tid_dir)
        stub(P, "read_release_doc", lambda folder, _s=note_sha: {"tag": "alpha-2", "sha256": _s})
        got = rows_of([dict(fold)], rel)
        ok(got and got[0]["newer"] is want_new and (got[0]["why"] == "republished") is want_new,
           "E7.6: an app folder opened from %s" % ({"bb" * 32: "another archive of the same tag is offered the new one",
                                                    "aa" * 32: "this very archive is current"}.get(
               note_sha, "an archive nobody recorded claims nothing")), repr(got)[:300])
    # PAYLOAD MANAGER'S OWN WORDS (D4.3), through the console's answer as it is: 0.6.3 runs, 0.6.5 waits for the boot.
    c = next(x for x in doc["cases_3995"] if x["id"] == "d43-pldmgr-pm-self-pending")
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = c["answer"]
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([dict(c["item"])]))
    stub(P, "local_path", lambda cfg, x: None)
    stub(P, "remember_version", lambda *a, **k: True)
    stub(P, "sweep_upstreams", lambda its, **kw: [dict(c["release"], url="u", published="x") for _ in its])
    stub(P, "gh_token", lambda cfg: "")
    try:
        got = _doc(S._DetachedHandler(srv)._payloads_updates({"console": ["ps5"]}))["items"]
    finally:
        unstub()
    r = got[0] if got else {}
    ok(r.get("have") == "0.6.3" and r.get("have_from") == "pm-self" and r.get("pending_release") is True
       and (r.get("pending") or {}).get("v") == "0.6.5" and (r.get("pending") or {}).get("why") == "next-boot",
       "D4.3: Payload Manager's row says what it runs and that the release waits for the next boot", repr(r)[:400])


def t_republished_is_delivered():
    """E7.6: an Update of a tag re-published with other bytes is not "already the newest" because the note says the
    tag: the package is installed, once more at the same APP_VER; the same bytes are left alone."""
    for ns, want in (("4c" * 32, 2), (_PKG_SHA, 0)):
        srv = make_server(apps4=[{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0}])
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {
            "apps": ["BGEN00070"], "taken": [{"t": "bgen00070", "v": "rarch-v1.22.2-16", "ns": ns, "by": "pc",
                                              "eboot": "", "m": 1}]})
        sent = []

        def inst(body):
            sent.append(dict(body))
            if not body.get("reinstall") and len(sent) == 1:
                return {"ok": True, "skipped": True, "ids": [], "reason": "already_installed",
                        "message": "RArch is already installed on PS4"}
            return {"ok": True, "ids": ["job-9"]}
        h = S._DetachedHandler(srv)
        h._install = inst
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        # (no APP_VER on the row: the retry, not the delivery's own proof, is what is asked about here)
        stub(P, "live_catalog", catalogue([dict(RARCH, app_version="")]))
        stub(P, "local_path", lambda cfg, x: _PKG)
        stub(P, "known_versions", lambda root=None: {})
        try:
            d = _doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4", "mode": "update",
                                          "tag": "rarch-v1.22.2-16", "sha": _PKG_SHA}))
        finally:
            unstub()
        ok(len(sent) == want and d.get("outcome") == ("delivered" if want else "current"),
           "E7.6: the note names the tag and %s - %s" % (("other bytes", "it is installed over") if want else
                                                         ("these bytes", "nothing is sent")),
           repr((len(sent), d.get("outcome"), d.get("steps")))[:300])


def t_data_files_of_a_payload():
    """E7.11 (Tests E 12): the user's own file a payload reads beside itself goes from this PC with the payload - its
    delivery, and a Send before it is started - and the console's own lane never fetches one."""
    elf = _elf("auto-mvfg120.elf", b"\x24" * 300)
    esha = P.sha256(elf)
    mv = {"id": "ps5-mvfg", "kind": "payload", "platform": "PS5", "file": "auto-mvfg120.elf", "asset": "auto-mvfg120",
          "title": "PS5 MVFG", "have": True, "shape": "elf", "version": "0.8", "version_from": "content",
          "on_update": "stage", "game_guard": True, "port": 0, "section": "games", "sha256": esha,
          "game": {"name": "Grand Theft Auto VI", "when": "before", "title_ids": ["PPSA38500"]},
          "data_files": {"Lossless.dll": {"dest": "/data/ps5-lsfg/Lossless.dll"}}}
    order = []

    class PM(FakePM):
        def load(self, path):
            order.append("load")
            return FakePM.load(self, path)

    class B(FakeBridge2):
        def __init__(self, c, plat, apps=None, sizes=None):
            FakeBridge2.__init__(self, c, plat, apps, sizes)
            self.pm = PM()

    def data(b, cfg, it, log=None, dry_run=False, force=False, **_k):
        order.append(("data", it.get("id"), bool(force)))
        return True, "Your Lossless.dll is on the console.", 1
    d, srv, says = on_ps5(ps5_runs("auto-mvfg120", "ec" * 32, live=False), Ps5Says(), [mv], elf, "_payloads_deliver",
                          {"id": "ps5-mvfg", "platform": "PS5", "console": "ps5", "tag": "v0.8", "sha": esha,
                           "mode": "update"}, extra={"send_data_files": data}, bridge=B)
    ok(order == [("data", "ps5-mvfg", False)] and step_of(d, "data").get("state") == "done"
       and step_of(d, "data").get("msg") == "Your Lossless.dll is on the console."
       and (d.get("ready") or {}).get("say") == "phb_upd_game_before" and d.get("next") == "",
       "E7.11: a payload's delivery sends its data file as a step of its own, and starts nothing",
       repr((order, d))[:500])
    del order[:]
    d, srv, says = on_ps5(ps5_runs("auto-mvfg120", "ec" * 32, live=False), Ps5Says(), [mv], elf, "_payloads_act",
                          ("send", {"id": "ps5-mvfg", "platform": "PS5", "console": "ps5", "confirm": 1}),
                          extra={"send_data_files": data}, bridge=B)
    ok(order == [("data", "ps5-mvfg", False), "load"] and d.get("ok")
       and d.get("message") == "Sent PS5 MVFG to the PS5. Your Lossless.dll is on the console.",
       "...and a Send sends it BEFORE the payload is started", repr((order, d))[:300])
    # THE CONSOLE LANE: the page's own function, run as it is, asks for nothing when the entry makes no file.
    import subprocess
    ui = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    at = ui.index("function phbDataFiles(")
    depth, end = 0, 0
    for k in range(ui.index("{", at), len(ui)):
        depth += {"{": 1, "}": -1}.get(ui[k], 0)
        if depth == 0:
            end = k + 1
            break
    js = ("var PHB={onConsole:true,base:''}, calls=[];\nfunction apiAt(b,p,o,t){ calls.push(p); "
          "return Promise.resolve({ok:false}); }\n" + ui[at:end] + "\nvar S=%s;\n"
          "phbDataFiles({data_files:S.a}).then(function(n){ var m=calls.length;\n"
          "  return phbDataFiles({data_files:S.b}).then(function(){ console.log(JSON.stringify([n,m,calls])); }); });"
          % json.dumps({"a": mv["data_files"], "b": {"x.json": {"dest": "/data/x/x.json", "create": "{}"}}}))
    p = os.path.join(_TMP, "df.js")
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(js)
    r = subprocess.run(["node", p], capture_output=True, text=True, timeout=60)
    try:
        n_, m, calls = json.loads(r.stdout)
    except ValueError:
        n_, m, calls = None, None, [r.stderr[:300]]
    ok(n_ == 0 and m == 0 and len(calls) == 2 and not any("engine/fetch" in c or "http" in c for c in calls),
       "E7.11: the console's own lane never fetches a user's file (and the control: it does make the empty one an "
       "entry asks for)", repr((n_, m, calls)))


def t_rarch_cores():
    """D7: "RArch cores rarch-v1.22.2-15 -> ps4: failed (0 bytes)" (2026-10-25, twice). REPRODUCED: the cores say
    APP_VER 2.22 in every rarch-v1.22.2-N release and the console had them with no note of ours, so the
    installer answered "already installed" - and the cores' own row is a Get's (they were not on this PC), which
    had no retry. What something is installed with is now installed once more, narrowly, whichever row asks. On
    the real _install, the real already_installed, and a 535 MB file made here - sparse, never a user's."""
    import subprocess
    size = 535625728
    sys.path.insert(0, os.path.join(HERE, "fixtures"))
    import pkg_builder as PB
    d_ = tempfile.mkdtemp(prefix="pms-cores-")
    pkg = os.path.join(d_, "IV0000-BGEN00071_00-RARCHCOREINST000.pkg")
    head = bytes(PB.cnt(title="RArch cores", title_id="BGEN00071", category="gd"))
    with io.open(pkg, "wb") as f:
        f.write(head)
    if os.name == "nt":
        subprocess.run(["fsutil", "sparse", "setflag", pkg], capture_output=True)
    with io.open(pkg, "r+b") as f:
        f.truncate(size)
    csha = P.sha256_cached(pkg)
    cores = dict(CORES, id="BGEN00071", have=True, file=os.path.basename(pkg), size=size, sha256=csha, version="2.22",
                 version_from="")

    class B(FakeBridge):
        already_installed = S.Ps5Bridge.already_installed

        def installed_titles(self):
            return [a["title_id"] for a in self._apps]

        def installed_app_pkg(self, tid):
            return size

        def _name_of(self, tid):
            return "RArch cores"

        def _shop(self, path, timeout=0):
            return {"ps4": [{"id": "internal", "detected": True, "free": 400 << 30, "label": "Internal"}]}

    def deliver(body, note=""):
        srv = make_server()
        srv.fleet.bridges["ps4"] = B(srv.fleet.consoles[1], "PS4",
                                     [{"title_id": "BGEN00071", "app_ver": "2.22", "install_status": 0}])
        ANSWERS.clear()
        ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00071"], "taken": (
            [{"t": "bgen00071", "v": note, "ns": csha, "by": "pc", "eboot": "", "m": 1}] if note else [])})
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([cores]))
        stub(P, "local_path", lambda cfg, x: pkg)
        stub(P, "known_versions", lambda root=None: {})
        out = io.StringIO()
        old, sys.stdout = sys.stdout, out
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_deliver(dict({
                "id": "BGEN00071", "platform": "PS4", "console": "ps4", "tag": "rarch-v1.22.2-15", "sha": csha,
                "confirm": 0, "force": 0, "downgrade": 0, "restart": "auto"}, **body)))
        finally:
            sys.stdout = old
            unstub()
        return d, srv, out.getvalue()
    try:
        d, srv, log = deliver({"mode": "get"})
        ok(d.get("outcome") == "failed" and d.get("next") == "send-again"
           and "RArch cores rarch-v1.22.2-15 -> PS4: failed (0 bytes) - same-app-version: RArch cores is already "
               "installed on PS4" in log,
           "D7: the line of 2026-10-25, reproduced - and it says why now", log[-400:])
        d, srv, log = deliver({"mode": "get", "partner_of": "BGEN00070"})
        t = [x for x in srv.queue.snapshot() if x.get("lane") == "install"]
        ok(d.get("outcome") == "delivered" and len(t) == 1 and t[0].get("force") is False
           and t[0].get("taken_tag") == "rarch-v1.22.2-15" and d.get("next") == ""
           and "RArch cores rarch-v1.22.2-15 -> PS4: handed to the install lane (%s)" % t[0]["id"] in log
           and "0 bytes" not in log,
           "D7: the cores RArch is delivered with are installed over the ones that say the same number - once, "
           "without force, whatever row asked", repr((d.get("steps"), log[-400:]))[:900])
        d, srv, log = deliver({"mode": "get", "partner_of": "BGEN00070"}, note="rarch-v1.22.2-15")
        ok(d.get("outcome") == "current" and not srv.queue.order,
           "...and never a second time: the console's own note says they are this release", repr(d)[:300])
    finally:
        try:
            os.remove(pkg)
            os.rmdir(d_)
        except OSError:
            pass
    # THE SAME FOR A PARTNER THIS PC ALREADY HOLDS, installed by the front end's own delivery.
    small = _elf("cores-small.pkg", b"\x25" * 300)
    ssha = P.sha256(small)
    rel = {"tag": "rarch-v1.22.2-16", "lane": "api", "assets": [
        {"name": "IV0000-BGEN00070_00-RARCH00000000000.pkg", "size": 4096, "digest": "sha256:" + _PKG_SHA},
        {"name": "BGEN00071.pkg", "size": 304, "digest": "sha256:" + ssha}]}
    rarch = dict(RARCH, **{"with": ["BGEN00071"]})
    held = dict(CORES, have=True, file="BGEN00071.pkg", size=304, sha256=ssha, ext=".pkg")
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070", "BGEN00071"]})
    acts = []

    def act(what, body):
        acts.append(dict(body))
        if body.get("id") == "rarch-cores" and not body.get("reinstall"):
            return {"ok": True, "skipped": True, "ids": [], "reason": "already_installed",
                    "message": "RArch cores is already installed on PS4"}, 200
        return {"ok": True, "ids": ["job-%d" % (60 + len(acts))]}, 200
    h = S._DetachedHandler(srv)
    h._payloads_act = act
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([rarch, held]))
    stub(P, "local_path", lambda cfg, x: _PKG if x.get("id") == "BGEN00070" else small)
    stub(P, "upstream_lanes", lambda it, **kw: (json.loads(json.dumps(rel)), []))
    stub(P, "known_versions", lambda root=None: {})
    try:
        d = _doc(h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4", "mode": "update",
                                      "from": "updates", "tag": "rarch-v1.22.2-16", "sha": _PKG_SHA}))
    finally:
        unstub()
    part = [a for a in acts if a.get("id") == "rarch-cores"]
    ok([a.get("reinstall") for a in part] == [None, 1] and not any(a.get("force") for a in part)
       and step_of(d, "partners").get("state") == "queued" and d.get("next") == "",
       "D7: cores this PC holds are installed once more the same way, by the front end's own delivery",
       repr((part, d.get("steps"), d.get("next")))[:500])
    # AN UPDATE'S PARTNER IS AN UPDATE: the row that fetches it carries the press's own words.
    srv = make_server()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"apps": ["BGEN00070", "BGEN00071"]})
    h = S._DetachedHandler(srv)
    h._payloads_act = lambda what, body: ({"ok": True, "ids": ["job-70"]}, 200)
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([rarch, dict(CORES, have=False, offer=True)]))
    stub(P, "local_path", lambda cfg, x: _PKG if x.get("id") == "BGEN00070" else None)
    stub(P, "upstream_lanes", lambda it, **kw: (json.loads(json.dumps(rel)), []))
    stub(P, "known_versions", lambda root=None: {})
    try:
        h._payloads_deliver({"id": "BGEN00070", "platform": "PS4", "console": "ps4", "mode": "update",
                             "from": "updates", "tag": "rarch-v1.22.2-16", "sha": _PKG_SHA})
    finally:
        unstub()
    f = next((x["fetch"] for x in srv.queue.snapshot() if x.get("lane") == "fetch"), {})
    b = ((f.get("then") or [{}])[0]).get("body") or {}
    ok(f.get("mode") == "get" and b.get("mode") == "update" and b.get("from") == "updates"
       and b.get("partner_of") == "BGEN00070",
       "D1: a partner an Update has to download first is still that Update's - it never asks either", repr(f)[:400])


def t_log_lines():
    """D7: pms.log says why for every delivery that did not end well, and never "(0 bytes)" for a package whose bytes
    travel in its install job."""
    srv = make_server()
    h = S._DetachedHandler(srv)
    b = srv.fleet.bridges["ps5"]

    def line(*a, **k):
        out = io.StringIO()
        old, sys.stdout = sys.stdout, out
        try:
            h._pl_after_delivery(b, "PS5", "ftpsrv", "1.17", "ps5", *a, **k)
        finally:
            sys.stdout = old
        return out.getvalue().strip()
    err = [{"k": "note", "state": "done"}, {"k": "deliver", "state": "skipped", "why": "x", "msg": "y"},
           {"k": "deliver", "state": "error", "why": "write-failed", "msg": "The console did not take the file."}]
    ok(line("failed", 0, steps=err) == "[payloads] ftpsrv 1.17 -> PS5: failed (0 bytes) - write-failed: The console did "
       "not take the file.", "D7: a failed delivery is logged with its reason and the sentence the row shows",
       line("failed", 0, steps=err))
    ok(line("skipped", 0, steps=err[:2]) == "[payloads] ftpsrv 1.17 -> PS5: skipped (0 bytes) - x: y"
       and line("failed", 0, message="Nobody answered.").endswith("failed (0 bytes) - no reason given: Nobody answered."),
       "...a skipped one too, and one with no step says its own message", line("skipped", 0, steps=err[:2]))
    ok(line("staged", 304, steps=err) == "[payloads] ftpsrv 1.17 -> PS5: staged (304 bytes)"
       and line("delivered", 0, lane="install", ids=["job-4"]) ==
       "[payloads] ftpsrv 1.17 -> PS5: handed to the install lane (job-4)",
       "...while what went well stays one short line, and a package names its install job instead of a byte count",
       line("delivered", 0, lane="install", ids=["job-4"]))


def t_restart_sentences():
    """D6: the two new reasons' words are restart_cases.json's, once - _PL_SKIP_SAID (a step's tip, also
    shared/pms_keep.h's) and _PL_REFUSE (the Restart press); and every key pl_say is called with has its
    English, whose placeholders are all filled."""
    doc = json.load(io.open(os.path.join(HERE, "fixtures", "restart_cases.json"), encoding="utf-8"))
    H = S.Handler
    ok(sorted(doc["_said"]) == ["run-once", "self-update"]
       and all(H._PL_SKIP_SAID.get(k) == v for k, v in doc["_said"].items()),
       "D6: _PL_SKIP_SAID says run-once and self-update in restart_cases.json's words",
       repr(dict((k, H._PL_SKIP_SAID.get(k)) for k in doc["_said"])))
    ok(sorted(doc["_refuse"]) == ["run-once", "self-update"]
       and all(H._PL_REFUSE.get(k) == v and v.count("%s") == 1 for k, v in doc["_refuse"].items()),
       "D6: ...and _PL_REFUSE in the table's", repr(dict((k, H._PL_REFUSE.get(k)) for k in doc["_refuse"])))
    for stem, policy, why in (("an-installer", "run-once", "run-once"), ("a-self-updater", "self-update", "self-update")):
        it = dict(SMP, id=stem, file=stem + ".elf", title="X", on_update=policy, game_guard=False, port=0)
        d, srv, says = on_ps5(ps5_runs(stem, "ec" * 32), Ps5Says(), [it], None, "_payloads_restart",
                              {"id": stem, "platform": "PS5", "console": "ps5", "confirm": 1})
        ok(d.get("ok") is False and d.get("why") == why and d.get("message") == doc["_refuse"][why] % "X"
           and not says.calls, "...and the Restart press says them (%s)" % policy, repr(d)[:300])
    import re
    src = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    used = set(re.findall(r'pl_say\("([a-z0-9_]+)"', src)) | set(re.findall(r'"(phb_act_[a-z_]+)"', src)) | set(
        re.findall(r'"(phb_upd_game_[a-z]+)"', src))
    ok(len(used) >= 12 and all(S.SENTENCE_EN.get(k) for k in used), "G3: every key a step is said with has its English",
       sorted(k for k in used if not S.SENTENCE_EN.get(k)))
    s = S.pl_say("phb_upd_waits_game", action="phb_act_runs_once")
    ok(s == {"say": "phb_upd_waits_game", "args": {"action_key": "phb_act_runs_once",
                                                "action": "runs the installer once"},
             "msg": "Waits for the game to close, then runs the installer once"}
       and S.pl_say("phb_upd_next_boot", name="kstuff", ver="v1.12")["msg"] == "kstuff v1.12 starts at the next boot"
       and S.pl_say("phb_upd_next_boot", name="kstuff", ver="")["msg"] == "kstuff starts at the next boot",
       "G3: an argument that is a key travels as the key and is filled with its words", repr(s))


def t_ready_words():
    """D3's table, one row per class that is not restarted: what the Queue row says about how it starts next."""
    base = dict(SMP, id="x", file="x.elf", title="X", game_guard=False, port=0)
    elf = _elf("ready.elf", b"\x26" * 200)
    esha = P.sha256(elf)
    for label, item, live, auto, want, words in (
            ("an ordinary payload that does not run", {"on_update": "restart"}, False, False,
             "phb_upd_ready_next_start", "Ready - it starts the next time it is started"),
            ("a manual one", {"on_update": "manual"}, True, False, "phb_upd_switch_next_start",
             "Ready - it switches the next time it is started"),
            ("the jailbreak layer in the autoload", {"layer": "jailbreak"}, True, True, "phb_upd_next_boot",
             "X v2 starts at the next boot"),
            ("the jailbreak layer outside it", {"layer": "jailbreak"}, False, False, "phb_upd_ready_tile",
             "Ready - start it from its tile when you want it"),
            ("a game item sent before its game", {"on_update": "stage", "game": {"when": "before"}}, False, False,
             "phb_upd_game_before", "Ready - send it before you start the game"),
            ("a game item sent while it runs", {"on_update": "stage", "game": {"when": "running"}}, True, False,
             "phb_upd_game_running", "Ready - send it while the game runs"),
            ("an ordinary payload that runs and is restarted", {"on_update": "restart"}, True, False, None, "")):
        it = dict(base, sha256=esha, **item)
        ans = ps5_runs("x", "ec" * 32, live=live, game="PPSA01234" if "game" in item and live else "")
        if auto:
            ans["state"]["autoload"] = ["x"]
        d, srv, says = on_ps5(ans, Ps5Says(apply={"restart": "started", "rid": 3}), [it], elf, "_payloads_deliver",
                              {"id": "x", "platform": "PS5", "console": "ps5", "tag": "v2", "sha": esha,
                               "mode": "update"})
        rdy = d.get("ready") or {}
        ok(rdy.get("say") == want and (not want or (rdy.get("msg") == words
                                                    and step_of(d, "deliver").get("msg") == words)),
           "D3: %s - %s" % (label, words or "said by its restart step"), repr((rdy, d.get("steps")))[:400])
        if "game" in item:
            ok(not says.asked("/api/payloads/apply", restart="1") and d.get("next") == "" and not pend(srv),
               "...a game item is never started, restarted or deferred, and leaves nothing to press (%s)" % label,
               repr((says.calls, d.get("next"))))
    ANSWERS.clear()
    ANSWERS["10.250.0.4"] = api2_answer("PS4", "cid4", {"live_asked": ["x"]})
    srv = make_server()
    stub(P, "console_state", fake_console_state)
    stub(P, "console_json", Ps5Says())
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([dict(base, platform="PS4", sha256=esha)]))
    stub(P, "local_path", lambda cfg, it: elf)
    stub(P, "known_versions", lambda root=None: {})
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_deliver({"id": "x", "platform": "PS4", "console": "ps4", "tag": "v2",
                                                            "sha": esha, "mode": "update"}))
    finally:
        unstub()
    ok((d.get("ready") or {}).get("say") == "phb_upd_ready_run", "D3: a stopped PS4 payload - it starts when you run it",
       repr(d)[:300])


def t_origin_names():
    """a page on a public site whose name is re-pointed at this PC (DNS rebinding) is not this app's own page -
    Host and Origin alike, the mark with it, or no Origin at all; this PC's own names and any address are; and
    Origin null is refused on every state-changing POST."""
    def h(**hd):
        x = S.Handler.__new__(S.Handler)
        x.headers = dict((k.replace("_", "-"), v) for k, v in hd.items())
        x.command, x.path = "POST", "/api/install"
        return x
    stub(S.socket, "gethostname", lambda: "Asus-Lap")
    stub(S.socket, "getfqdn", lambda *a: "asus-lap.home.example")
    S.Handler._own_fqdn_memo[:] = [0.0, ""]
    try:
        bad = [h(Host="evil.example:8710", Origin="http://evil.example:8710"),
               h(Host="evil.example:8710", Origin="http://evil.example:8710", X_PMS_Request="1"),
               h(Host="evil.example:8710"), h(Host="EVIL.example"), h(Host="evil.example:8710", Origin="http://10.0.0.5"),
               h(Host="asus-lap.evil.example:8710", Origin="http://asus-lap.evil.example:8710")]
        ok(not any(x._origin_ok() for x in bad), "a name this PC does not have is never its own page",
           [x._origin_ok() for x in bad])
        good = [h(Host="asus-lap:8710", Origin="http://asus-lap:8710"), h(Host="ASUS-LAP", Origin="http://Asus-Lap"),
                h(Host="asus-lap.home.example:8710", Origin="http://asus-lap.home.example:8710"),
                h(Host="asus-lap.local:8710", Origin="http://asus-lap.local:8710"),
                h(Host="localhost:8710", Origin="http://localhost:8710"),
                h(Host="10.0.0.76:8710", Origin="http://10.0.0.76:8710"), h(Host="10.0.0.76:8710"),
                h(Host="10.0.0.76:8710", Origin="http://10.0.0.99:8710"), h(Host="203.0.113.7:8710",
                                                                           Origin="http://203.0.113.7:8710"),
                h(Host="[fd00::5]:8710", Origin="http://[fd00::5]:8710"), h()]
        ok(all(x._origin_ok() for x in good), "its own names, any address, a console's page and a tool with no "
           "headers still are", [x._origin_ok() for x in good])
        ok(not h(Host="10.0.0.76:8710", Origin="https://evil.example")._origin_ok(),
           "...and a public site's own Origin is refused as before")
        ok(not h(Host="10.0.0.76:8710", Origin="null")._origin_ok()
           and not h(Host="10.0.0.76:8710", Origin="null", Referer="http://10.0.0.99/")._origin_ok(),
           "Origin null is refused, whatever else the request says")
        ok(h(Host="10.0.0.76:8710", Origin="http://evil.example")._page_origin_trusted("http://evil.example") is False
           and h(Host="evil.example:8710")._page_origin_trusted("http://evil.example:8710") is False
           and h(Host="asus-lap:8710")._page_origin_trusted("http://asus-lap:8710") is True,
           "the mark is offered to no such page either (its pre-check)")
        # THROUGH THE ROUTE: the press is refused before its body is read.
        x = h(Host="evil.example:8710", Origin="http://evil.example:8710")
        said, read = [], []
        x.server = make_server()
        x._body = lambda: read.append(1) or {}
        x._json = lambda o, c=200: said.append((c, o.get("error")))
        x._do_POST()
        ok(said == [(403, "forbidden_origin")] and not read, "every POST asks first", repr((said, read)))
    finally:
        unstub()
        S.Handler._own_fqdn_memo[:] = [0.0, ""]


def t_add_sentences():
    """The add route's refusals - a PS4 raw payload sent for a PS5 is said as one, and a broken image's
    sentence names its format."""
    code, a = S.add_refusal_for({"kind": "bin_payload"}, "PS5")
    ok(code == 422 and a["why"] == "phb_add_ps4_payload" and a["message"] ==
       "This is a PS4 payload - a PS5 cannot run it." and a["ok"] is False,
       "a PS4 payload sent for a PS5 is told what it is", repr(a))
    ok(S.add_refusal_for({"kind": "bin_payload"}, "PS4") is None, "...and goes on for a PS4")
    got = []
    for name, body in (("Game.ffpfsc", b"\x11" * 0x10560), ("Small.ffpfsc", b"\x00" * 4096)):
        v = S.filetypes.classify(name, len(body), lambda off, n_, _b=body: _b[off:off + n_])
        got.append((S.add_refusal_for(v, "PS5") or (0, {}))[1])
    ok(all(g.get("why") == "send_image_bad_magic" and "{" not in g.get("message", "{")
           and g["message"].startswith("This file is not a .ffpfsc image") and g["args"] == {"fmt": ".ffpfsc"}
           for g in got), "H32: a broken image's refusal names its format, never '{fmt}'", repr(got)[:400])


def t_name_order():
    """F2: one name key on the PC - the library's grid and the Updates rows sort by payloads.name_sort_key (names with
    no letter last), and the renamer's fold is the same table over F2's range but for a capital's case."""
    doc = json.load(io.open(os.path.join(HERE, "fixtures", "sections_cases.json"), encoding="utf-8"))
    fold = doc["fold"]
    diff = [c for c in fold if S._ASCII_FOLD.get(c, "").lower() != fold[c]]
    extra = [c for c in S._ASCII_FOLD if 0xC0 <= ord(c) <= 0x17F and c not in fold]
    ok(len(fold) == 190 and not diff and not extra
       and all(P.NAME_FOLD.get(c) == fold[c] for c in fold),
       "F2: _ASCII_FOLD folds U+00C0-U+017F exactly as the name key does", repr((diff, extra))[:200])
    names = [u"Мир", u"Éclair", "Zed", "apple", u"★Banana", "10 Yard", "eagle"]
    want = ["10 Yard", "apple", u"★Banana", "eagle", u"Éclair", "Zed", u"Мир"]
    items = [dict(FTP5, id="i%d" % i, title=t_, repo="a/r%d" % i, sha256="") for i, t_ in enumerate(names)]
    rel = {"tag": "1.16", "lane": "api", "assets": []}
    srv = make_server()
    stub(P, "live_catalog", catalogue(items))
    stub(P, "sweep_upstreams", lambda its, **kw: [dict(rel) for _ in its])
    stub(P, "gh_token", lambda cfg: "")
    try:
        rows = _doc(S._DetachedHandler(srv)._payloads_updates({}))["items"]
    finally:
        unstub()
    ok([r["title"] for r in rows] == want, "F2: the Updates rows are in the one name order", [r["title"] for r in rows])
    import re
    src = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    left = re.findall(r"(?:games|self\.games)[^\n]*(?:sort|sorted)\([^\n]*\.lower\(\)", src)
    ok(not left and src.count("payload_engine.name_sort_key(") >= 4,
       "F2: no list of games or items here is sorted by a lower() of its own", left)


def t_press_means_the_tile():
    """C5/F6: two files of one item have one id - a press means the newest (the tile), never an older copy on another
    drive, whichever the catalogue lists first."""
    old = dict(FTP5, version="1.0", superseded=True, path="old")
    new = dict(FTP5, version="1.16", path="new")
    srv = make_server()
    h = S._DetachedHandler(srv)
    seen = []
    stub(P, "live_catalog", catalogue([old, new]))
    stub(P, "upstream_lanes", lambda it, **kw: seen.append(it.get("version")) or ({"error": "off"}, []))
    stub(P, "gh_token", lambda cfg: "")
    try:
        one = h._pl_find("ftpsrv", "PS5")
        by_title = h._pl_find(P.slug("ftpsrv"), "PS5")
        h._payloads_update({"id": "ftpsrv", "platform": "PS5", "_job": 1})
        h._payloads_get({"id": "ftpsrv", "platform": "PS5", "_job": 1, "force": 1})
    finally:
        unstub()
    ok((one or {}).get("path") == "new" and (by_title or {}).get("path") == "new" and seen == ["1.16", "1.16"],
       "F6: a press finds the tile's copy - also the Update's and the Get's own look-up", repr((one, seen))[:300])
    stub(P, "live_catalog", catalogue([old]))
    try:
        gone = h._pl_find("ftpsrv", "PS5")
    finally:
        unstub()
    ok(gone is None, "...and an older copy on its own is no tile", repr(gone)[:200])


def t_jailbreak_note():
    """E1 confirm_note: the one sentence an entry adds to its Run/Send question is in the question this PC asks."""
    elf = _elf("noupdate.elf", b"\x27" * 100)
    it = dict(SMP, id="noupdate", file="noupdate.elf", title="NoUpdate", layer="jailbreak", game_guard=False, port=0,
              confirm_note="Every run also sets this PS5's DNS.", sha256=P.sha256(elf))
    for here in (elf, None):
        row = dict(it) if here else dict(it, have=False, offer=True, file="")
        d, srv, says = on_ps5(ps5_runs("noupdate", "ec" * 32, live=False) if here else
                              api2_answer("PS5", "cid5", {"live_asked": ["noupdate"]}), Ps5Says(), [row], here,
                              "_payloads_act", ("run", {"id": "noupdate", "platform": "PS5", "console": "ps5",
                                                        "async": 1}))
        ok(d.get("needs_confirm") is True and d.get("message") == "NoUpdate changes the jailbreak layer. Every run also "
           "sets this PS5's DNS. Press it again to send it anyway." and not says.asked("/api/payloads/apply"),
           "E1: the question carries the entry's own sentence (%s)" % ("here" if here else "before its download"),
           repr(d)[:300])


def t_h24_leonida():
    """H24: a file with Leonida Menu's marker, given to the add route with no game= at all, is filed by the shipped
    catalogue's own entry - Game Mods/PS5/GTA 6 - and an unmarked ELF is not."""
    cur = (P.catalog(S.WEB_DIR) or {}).get("curated") or {}
    ent = (cur.get("payloads") or {}).get("leonidaloader") or {}
    # REWRITTEN 4.0.0: it comes with the app (tools/test_carried.py); a copy of one's own is filed as before.
    ok("carried/PS5/" in str((ent.get("bundled") or {}).get("PS5")) and not ent.get("local_only") and ent.get("marker")
       and (ent.get("game") or {}).get("folder") == "GTA 6", "H24: the shipped catalogue has the entry", repr(ent)[:200])
    part = _elf("LeonidaLoader_v0.4b.elf", b"\x28" * 5000 + str(ent.get("marker") or "x").encode("utf-8") + b"v0.4b" +
                b"\x28" * 5000)
    home = S.payload_add_home(cur, part, "LeonidaLoader_v0.4b.elf", "PS5", "elf_payload")
    other = S.payload_add_home(cur, _elf("plain.elf", b"\x29" * 900), "plain.elf", "PS5", "elf_payload")
    ident = S._AddIdentity(cur.get("payloads"), "PS5")
    with io.open(part, "rb") as f:
        while True:
            chunk = f.read(4096)
            if not chunk:
                break
            ident.feed(chunk)
    ok(home.get("rel") == "Game Mods/PS5/GTA 6" and home.get("id") == "leonidaloader" and ident.result() == "leonidaloader"
       and other.get("rel") == "Payloads/PS5/plain", "H24: it goes to Game Mods/PS5/GTA 6 by its marker alone",
       repr((home, other, ident.result())))


def t_add_two_markers():
    """E2: a project built from another one carries both markers (PSWloader and PS5 Bazzite Deck hold the PS5
    Linux loader's). Added from a device it is the entry the next scan names - payloads.marker_winner, one rule - never
    filed as nobody's; two markers no rule tells apart are still nobody's, as in the scan."""
    cur = (P.catalog(S.WEB_DIR) or {}).get("curated") or {}
    pays = cur.get("payloads") or {}

    def streamed(path, table):
        ident = S._AddIdentity(table, "PS5")
        with io.open(path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                ident.feed(chunk)
        return ident.result()
    got = []
    for pid in ("pswloader", "ps5-bazzite-deck"):
        for first, second in ((pid, "ps5-linux-loader"), ("ps5-linux-loader", pid)):
            marks = [str((pays.get(k) or {}).get("marker") or "").encode("utf-8") for k in (first, second)]
            part = _elf("two-%s-%d.elf" % (pid, len(got)), b"\x2a" * 5000 + marks[0] + b"\x2a" * 4000 + marks[1] +
                        b"\x2a" * 900)
            who = streamed(part, pays)
            home = S.payload_add_home(cur, part, os.path.basename(part), "PS5", "elf_payload", det=who)
            got.append((pid, who, P.identify_elf(part, pays, "PS5")[0], home.get("id"), home.get("rel"),
                        "Payloads/PS5/%s" % S.add_folder_name((pays.get(pid) or {}).get("title")), all(marks)))
    ok(len(got) == 4 and all(g[6] and g[0] == g[1] == g[2] == g[3] and g[4] == g[5] for g in got),
       "E2: a file with two markers added from a device is filed under the project the scan names", repr(got)[:700])
    tie = {"one": {"title": "One", "marker": "AAAA-1111"}, "two": {"title": "Two", "marker": "BBBB-2222"}}
    part = _elf("tie.elf", b"\x2b" * 300 + b"AAAA-1111" + b"\x2b" * 300 + b"BBBB-2222")
    ok(streamed(part, tie) is None and P.identify_elf(part, tie, "PS5")[0] is None
       and streamed(_elf("one.elf", b"\x2b" * 300 + b"AAAA-1111"), tie) == "one",
       "E2: ...and two markers no rule tells apart name nobody, in the scan and here")


def t_release_route_stable():
    """E1 stable_only: a console that asks this PC for "stable:<owner>/<name>" gets the full release this PC holds
    under that key, and nothing of the test builds'."""
    h = S._DetachedHandler(make_server())
    with P._rel_lock:
        P._rel_cache["a/w4srv"] = {"tag": "v1.3.2-beta", "prerelease": True, "assets": [], "at": time.time()}
        P._rel_cache["stable:a/w4srv"] = {"tag": "v1.3.1", "prerelease": False, "assets": [
            {"name": "x.elf", "size": 4, "digest": "", "url": "u", "api_url": "a"}], "at": time.time()}
    try:
        st, raw, none = (h._pl_release_cached({"key": [k]}) for k in ("stable:a/w4srv", "a/w4srv", "stable:a/none"))
        ok(st.get("tag") == "v1.3.1" and st.get("prerelease") is False and raw.get("tag") == "v1.3.2-beta"
           and none.get("ok") is False, "E1: /api/payloads/release answers a stable: key with the full release",
           repr((st, raw, none))[:300])
    finally:
        with P._rel_lock:
            for k in ("a/w4srv", "stable:a/w4srv"):
                P._rel_cache.pop(k, None)


def t_replace_asks_the_file():
    """The second press over another project's copy (replace_other) writes the file itself, so it asks the file what
    every other delivery asks: another project's bytes and a file no console starts go nowhere - not a byte, not the
    console's apply - and the answer is the one deploy_payload gives for the same file."""
    ng_elf = _elf("kstuff-ng-own.elf", b"\x01" * 120 + b"Welcome To Kstuff NG" + b"\x00" * 30)
    prx = os.path.join(_TMP, "kstuff-plugin.elf")
    with io.open(prx, "wb") as f:
        f.write(ELF_HEAD[:16] + b"\x18\xfe" + ELF_HEAD[18:] + b"Kstuff Lite" + b"\x00" * 90)
    fam = P.family_for(KLITE, {"items": [dict(KLITE), dict(KNG)], "curated": json.loads(json.dumps(CURATED_K))})
    for label, item, elf, code, said in (
            ("another project's bytes", KLITE, ng_elf, "not-the-project",
             "The file on this PC is Kstuff-NG, not kstuff, so it was not sent."),
            ("a plugin under a payload's name", KLITE, prx, "not-a-payload", "This is a plugin, not a payload.")):
        for what in ("send", "run"):
            d, _srv, b5, applies, loads = _tile_press(_kslot(NG_SHA), what, {"replace_other": 1}, item=item, elf=elf)
            ok(d.get("ok") is False and (d.get("error_code"), d.get("message")) == (code, said)
               and not b5.writes and not applies and not loads and not b5.pm.loaded,
               "D2/B4: the second %s of kstuff, whose file here is %s, writes nothing and asks the console nothing"
               % (what, label), repr((d, b5.writes, applies, loads))[:500])
        stub(P, "known_versions", lambda root=None: dict(KNOWN_K))
        b = make_server().fleet.bridges["ps5"]
        try:
            r = P.deploy_payload(b, CFG, dict(item), P.parse_console_doc(_kslot(NG_SHA)), src=elf, fam=fam, replace_other=1)
        finally:
            unstub()
        ok((r["ok"], r["error_code"], r["message"]) == (False, code, said) and not b.writes,
           "...in the words of every other delivery (%s)" % label, repr(r)[:400])
    d, _srv, b5, applies, _l = _tile_press(_kslot(LITE_SHA), "send", {"replace_other": 1}, item=dict(KNG, have=True, offer=False),
                                           elf=ng_elf)
    ok(d.get("ok") and d.get("replaced") and len(applies) == 1 and [w[0] for w in b5.writes] == [_PB_PATH],
       "...while the project's own file goes there as before", repr((d, b5.writes, applies))[:400])


def t_one_pm_name():
    """E5, one name per payload: a payload whose releases name their file differently (`file_as`), found in the
    folder under its release's own name, is given to Payload Manager under the entry's one name. The
    console holds the two names to one stem and refuses the delivery otherwise (pl_route_apply's
    bad_name), with advice nobody can follow."""
    lin = {"id": "ps5-linux-loader", "kind": "payload", "platform": "PS5", "title": "PS5 Linux loader", "have": True,
           "file_as": "ps5-linux-loader.elf", "asset": "ps5-linux-loader", "shape": "elf", "layer": "jailbreak",
           "repo": "soniciso1/ps5-linux-loader-standalone", "version": "", "version_from": "", "port": 0}
    slot = {"n": "ps5-linux-loader", "slot": "ps5-linux-loader", "f": "PS5-Linux-Loader.elf", "layout": 2, "primary": True,
            "s": 9, "m": 1, "sha": "ec" * 32, "rv": "", "vf": ""}
    named = []
    head = b"\x02\x01\x01" + b"\0" * 9 + b"\x03\0\x3e\0" + b"\0" * 344          # x86-64, a shared object
    stub(P, "console_apply", lambda ip, name, pm="", **k: named.append((name, pm)) or (
        200, {"ok": True, "staged": "x", "restart": "skipped", "steps": []}))
    stub(P, "known_versions", lambda root=None: {})
    try:
        for fname in ("ps5-linux-loader-all10-13-20261103-pro.elf", "ps5-linux-loader-all10-13-20261102.elf",
                      "ps5-linux-loader.elf"):
            elf = _elf(fname, head)
            for rows, want in (([], "ps5-linux-loader.elf"), ([slot], "PS5-Linux-Loader.elf")):
                del named[:]
                cst = P.parse_console_doc(api2_answer("PS5", "cid5", {"live_asked": ["ps5-linux-loader"], "pm": rows}))
                r = P.deploy_payload(make_server().fleet.bridges["ps5"], CFG, dict(lin, file=fname), cst, src=elf)
                ok(r.get("ok") and named == [("ps5-linux-loader.elf", want)],
                   "E5: %s in the folder is delivered as ps5-linux-loader.elf, %s" % (fname, "into the slot it has there"
                   if rows else "and a new slot gets that name"), repr((named, r))[:300])
    finally:
        unstub()
    # ...AND ON A CONSOLE OLDER THAN 3.99.5, whose slot this PC finds and writes itself.
    here = {"path": P.PLDMGR_LOCAL + "/ps5-linux-loader/ps5-linux-loader.elf", "filename": "ps5-linux-loader.elf"}
    odd = dict(lin, file="ps5-linux-loader-all10-13-20261103-pro.elf")
    for layout, listing, want in ((2, [here], (here["path"], "")),
                                  (2, [], (here["path"], P.PLDMGR_LOCAL + "/ps5-linux-loader")),
                                  (1, [], (P.PLDMGR_DIR + "/ps5-linux-loader/ps5-linux-loader.elf", ""))):
        pm = type("PM", (), {"layout": lambda self, _l=layout: _l, "listing": lambda self, _i=listing: {"items": _i}})()
        got = P.ps5_payload_dest_for(type("B", (), {"pldmgr": pm})(), odd)
        ok(got == want, "E5: ...and an older console's slot is that name's too (layout %d, %d slots)" % (layout, len(listing)),
           repr(got))
    # ...AND THE SECOND PRESS that puts one project's bytes over another's.
    del named[:]
    ng = dict(KNG, file="kstuff-ng_v1.2_20261101.elf", file_as="kstuff.elf")
    ng_elf = _elf("kstuff-ng_v1.2_20261101.elf", b"\x01" * 120 + b"Welcome To Kstuff NG" + b"\x00" * 30)
    srv = make_server()
    b5 = srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"live_asked": ["kstuff"]})
    stub(P, "console_state", fake_console_state)
    stub(P, "console_apply", lambda ip, name, pm="", **k: named.append((name, pm)) or (
        200, {"ok": True, "staged": _STAGED, "restart": "skipped", "steps": []}))
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue_k([KLITE, ng]))
    stub(P, "known_versions", lambda root=None: dict(KNOWN_K))
    stub(P, "local_path", lambda cfg, it: ng_elf)
    try:
        d = _doc(S._DetachedHandler(srv)._payloads_act("send", {"id": ng["id"], "platform": "PS5", "console": "ps5",
                                                                "confirm": 1, "replace_other": 1}))
    finally:
        unstub()
    ok(d.get("ok") and named == [("kstuff.elf", "kstuff.elf")] and [w[0] for w in b5.writes] == [_PB_PATH],
       "E5: the second press (replace_other) names the slot's file the same way", repr((d, named))[:300])


def t_day_named_build():
    """A test build whose name is its day (nightly-2026-12-02) is older than a release of a later day and newer than one
    of an earlier day - for the folder's copy (a Get) and for a console's (an Update's delivery). Read as
    a version that day was above every release: the next one was refused as "older" twice over."""
    elf = _elf("OnionHEN.elf", b"\x02\x01\x01" + b"\0" * 9 + b"\x03\0\x3e\0" + b"\0" * 344)
    oni = {"id": "onionhen", "kind": "payload", "platform": "PS5", "title": "OnionHEN", "file": "OnionHEN.elf", "asset": "onionhen",
           "shape": "elf", "layer": "jailbreak", "repo": "aydencharles/onionHEN", "stable_only": True, "have": True, "port": 0,
           "version": "nightly-2026-12-02", "version_from": "release", "sha256": P.sha256(elf)}
    for tag, pub, later in (("v0.10.0", "2026-12-20", True), ("v0.9.0", "2026-10-15", False)):
        rel = {"tag": tag, "lane": "api", "published": pub, "prerelease": False, "pre": {"nightly-2026-12-02": "2026-12-02"},
               "assets": [{"name": "OnionHEN.elf", "size": 10, "digest": "sha256:" + "4c" * 32, "url": "u"}]}
        srv = make_server()
        fetched, applied = [], []
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"live_asked": ["onionhen"], "pm": [
            {"n": "onionhen", "slot": "onionhen", "f": "OnionHEN.elf", "layout": 2, "primary": True, "s": 9, "m": 1,
             "sha": "ec" * 32, "rv": "nightly-2026-12-02", "vf": "journal"}]})
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "console_apply", lambda ip, name, pm="", **k: applied.append(k.get("tag")) or (
            200, {"ok": True, "staged": "x", "restart": "skipped", "steps": []}))
        stub(P, "live_catalog", catalogue([oni]))
        stub(P, "upstream_lanes", lambda it, _r=rel, **kw: (json.loads(json.dumps(_r)), []))
        stub(P, "download_asset", lambda cfg, item, a, **kw: fetched.append(a["name"]) or (True, "Downloaded.", ""))
        stub(P, "local_path", lambda cfg, it: elf)
        stub(P, "remember_version", lambda *a, **k: True)
        stub(P, "known_versions", lambda root=None: {})
        h = S._DetachedHandler(srv)
        try:
            g = _doc(h._payloads_get({"id": "onionhen", "platform": "PS5", "_job": 1}))
            d = _doc(h._payloads_deliver({"id": "onionhen", "platform": "PS5", "console": "ps5", "tag": tag, "mode": "update"}))
        finally:
            unstub()
        if later:
            ok(g.get("ok") and fetched == ["OnionHEN.elf"], "a Get of %s over the folder's nightly of an earlier day fetches it"
               % tag, repr(g)[:300])
            ok(d.get("ok") and applied == [tag] and d.get("why") != "console-newer",
               "...and an Update delivers it to a console that has that nightly", repr((d, applied))[:400])
        else:
            ok(g.get("kept") and g.get("error_code") == "older" and not fetched,
               "a Get of %s, published before the folder's nightly, keeps the nightly" % tag, repr(g)[:300])
            ok(d.get("outcome") == "skipped" and d.get("why") == "console-newer" and not applied,
               "...and an Update keeps the console's", repr((d, applied))[:400])
    # ...AND WITH NO RELEASE IN HAND NOTHING IS CLAIMED: a tile's Send said "Press again to put the older one on it" of v0.10.0.
    pc = {"held": True, "version": "v0.10.0", "version_from": "release"}
    con = {"held": True, "version": "nightly-2026-12-02", "version_from": "payload-manager"}
    got = [P.pc_ahead_behind(oni, dict(con, version=v), pc) for v in ("nightly-2026-12-02", "v0.11.0")]
    ok([(g["pc_ahead"], g["pc_behind"]) for g in got] == [(False, False), (False, True)],
       "...and this PC's numbered copy is neither older nor newer than it, while two versions still rank", repr(got)[:300])


# ---- 4.0.2: the PC's own lanes follow the console's firmware ----------------------------------------------------
_FW_DIR = tempfile.mkdtemp(prefix="pms-deliver-fw-")
_FW_VARIANTS = [{"fw_range": "1.00-13.60", "asset_name": "kstuff.elf", "file_as": "kstuff.elf", "default": True},
                {"fw_range": "14.00-14.42", "asset_name": "kstuff-14xx.elf", "file_as": "kstuff-14xx.elf"}]


def _fw_file(sub, name, body):
    d = os.path.join(_FW_DIR, sub)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    with io.open(p, "wb") as f:
        f.write(ELF_HEAD + body)
    return p


_K13 = _fw_file("k13", "kstuff.elf", b"\x01" * 200 + b"Welcome To Kstuff NG 1.06 (13)" + b"\x00" * 40)
_K14 = _fw_file("k14", "kstuff-14xx.elf", b"\x02" * 220 + b"Welcome To Kstuff NG 1.06 (14)" + b"\x00" * 40)
_K13_SHA, _K14_SHA = P.sha256(_K13), P.sha256(_K14)
_OMNI = _fw_file("omni", "omnipad.elf", b"\x03" * 150 + b"OmniPad" + b"\x00" * 30)
_PLAIN = _fw_file("plain", "plain.elf", b"\x04" * 150 + b"Plain" + b"\x00" * 30)
FW_KV = {_K13_SHA: {"version": "v1.06", "from": "EchoStretch/kstuff-ng", "asset": "kstuff.elf", "fw_range": "1.00-13.60"},
         _K14_SHA: {"version": "v1.06", "from": "EchoStretch/kstuff-ng", "asset": "kstuff-14xx.elf",
                    "fw_range": "14.00-14.42"}}
# Kstuff-NG as the shipped catalogue has it (two builds, one version, fw_layer) - the PC holding both builds: two rows.
KNG_V = {"id": "kstuff-ng", "kind": "payload", "platform": "PS5", "file": "kstuff.elf", "file_as": "kstuff.elf",
         "asset": "kstuff", "layer": "jailbreak", "title": "Kstuff-NG", "repo": "EchoStretch/kstuff-ng", "have": True,
         "shape": "elf", "version": "v1.06", "version_from": "known", "marker": "Welcome To Kstuff NG", "port": 0,
         "curated_key": "kstuff-ng", "fw_layer": True, "variants": _FW_VARIANTS, "identified_by": "content",
         "path": "Payloads/PS5/Kstuff-NG/kstuff.elf", "sha256": _K13_SHA, "size": os.path.getsize(_K13)}
KNG_14 = dict(KNG_V, id="kstuff-ng-kstuff-14xx", title="Kstuff-NG - kstuff-14xx", file="kstuff-14xx.elf",
              path="Payloads/PS5/Kstuff-NG/kstuff-14xx.elf", sha256=_K14_SHA, size=os.path.getsize(_K14))
# One with a range of its own and no fw_layer (OmniPad's 7.00-13.60), and one the rule says nothing about.
OMNI = {"id": "omnipad-ps5", "kind": "payload", "platform": "PS5", "file": "omnipad.elf", "asset": "OmniPad-PS5",
        "title": "OmniPad", "repo": "diegobarbosaa/OmniPad-PS5", "have": True, "shape": "elf", "version": "1.0",
        "version_from": "known", "port": 0, "curated_key": "omnipad-ps5", "fw_range": "7.00-13.60",
        "path": "Payloads/PS5/OmniPad/omnipad.elf", "sha256": P.sha256(_OMNI)}
PLAIN = {"id": "plain", "kind": "payload", "platform": "PS5", "file": "plain.elf", "asset": "plain", "title": "Plain",
         "repo": "a/plain", "have": True, "shape": "elf", "version": "1.0", "version_from": "known", "port": 0,
         "path": "Payloads/PS5/Plain/plain.elf", "sha256": P.sha256(_PLAIN)}
_FW_FILES = {"kstuff-ng": _K13, "kstuff-ng-kstuff-14xx": _K14, "omnipad-ps5": _OMNI, "plain": _PLAIN}


def _fw_local(cfg, it):
    return _FW_FILES.get((it or {}).get("id")) if (it or {}).get("path") else None


def _fw_cst(fw, **more):
    return dict({"answered": True, "fw": fw, "up": 6000, "api": 2, "platform": "PS5"}, **more)


def t_fw_older_shop():
    """4.0.2: A CONSOLE'S FIRMWARE ON THE PC. Its own answer's, else - a shop older than 4.0.2 says it in /api/health
    alone - its health's IN THIS BOOT, folded in where the state is made (_pl_cst), so console_fw(cst) answers every
    lane; never the firmware config.json keeps; /api/consoles says which (fw_fresh)."""
    S._HEALTH_FW.clear()
    ip = "10.250.0.5"
    S.note_health_fw(ip, {"on_console": True, "fw": "13.60", "console_id": "cid5"})
    c = {"answered": True, "up": 6000, "console_id": "cid5"}
    ok(S.health_fw(ip, c) == "13.60", "fw: a health answer read in this boot gives the firmware", S._HEALTH_FW)
    with S._HEALTH_FW_LOCK:
        S._HEALTH_FW[ip] = (time.monotonic() - 7000, "13.60", "cid5")
    ok(S.health_fw(ip, c) == "", "fw: ...one read longer ago than the console has been up is from an earlier boot - none")
    S.note_health_fw(ip, {"on_console": True, "fw": "13.60", "console_id": "another"})
    ok(S.health_fw(ip, c) == "", "fw: ...nor one from a console that names another id")
    S.note_health_fw(ip, {"on_console": True, "fw": "13.60", "console_id": "cid5"})
    ok(S.health_fw(ip, dict(c, up=0)) == "" and S.health_fw(ip, dict(c, answered=False)) == "",
       "fw: ...and an answer that names no uptime, or a last good answer, proves nothing")
    # _pl_cst folds it in: a 4.0.1 PS5 says no fw in /api/payloads
    srv = make_server()
    ANSWERS.clear()
    ANSWERS[ip] = api2_answer("PS5", "cid5", {}, fw="", shop_version="4.0.1")
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([PLAIN]))
    try:
        cst = S._DetachedHandler(srv)._pl_cst(srv.fleet.bridges["ps5"], force=True, plat="PS5")
        ok(P.console_fw(cst) == "13.60" and cst.get("fw_from") == "health",
           "fw: a 4.0.1 shop on 13.60 - its health's firmware is folded into its state (console_fw 13.60)",
           (cst or {}).get("fw"))
        S.note_health_fw(ip, {"on_console": True, "fw": "13.60", "console_id": "cid5"})
        ANSWERS[ip] = api2_answer("PS5", "cid5", {}, fw="14.42", shop_version="4.0.2")
        cst = S._DetachedHandler(srv)._pl_cst(srv.fleet.bridges["ps5"], force=True, plat="PS5")
        ok(P.console_fw(cst) == "14.42" and cst.get("fw_from") == "payloads",
           "fw: ...a 4.0.2 shop's own answer wins over anything its health said", (cst or {}).get("fw"))
        S._HEALTH_FW.clear()
        srv.cfg = dict(CFG, consoles=[dict(CFG["consoles"][0], fw="13.60"), CFG["consoles"][1]])
        ANSWERS[ip] = api2_answer("PS5", "cid5", {}, fw="", shop_version="4.0.1")
        cst = S._DetachedHandler(srv)._pl_cst(srv.fleet.bridges["ps5"], force=True, plat="PS5")
        ok(P.console_fw(cst) == "", "fw: the firmware config.json remembers is never the console's - not known",
           (cst or {}).get("fw"))
        # 13.60 by its health is 4.0.1's: Kstuff-NG's default build goes, and with no firmware known nothing of it does
        ok(P.fw_refusal(KNG_V, _fw_cst("13.60"), "PS5", path=_K13, kv=FW_KV) is None
           and (P.fw_refusal(KNG_V, _fw_cst(""), "PS5", path=_K13, kv=FW_KV) or {}).get("say") == "phb_fw_unknown",
           "fw: on 13.60 Kstuff-NG's kstuff.elf goes as in 4.0.1; with the firmware not known it waits")
        ok(P.fw_refusal(KNG_V, _fw_cst("13.60"), "PS5", path=_PLAIN, kv={}) is None
           and (P.fw_refusal(KNG_V, _fw_cst("14.42"), "PS5", path=_PLAIN, kv={}) or {}).get("args", {}).get("range")
           == "1.00-13.60",
           "fw: a copy of Kstuff-NG nothing names is its default build - it goes to 13.60 as in 4.0.1, never to 14.42")
        # 13.60 AND BELOW TAKE THE BUILD 4.0.1 TAKES: an entry whose default build names 4.00-13.60 still sends it to a
        # console on 3.20 - never "there is no build for 3.20" (payloads.fw_takes, FW_401)
        low = dict(KNG_V, variants=[dict(_FW_VARIANTS[0], fw_range="4.00-13.60"), _FW_VARIANTS[1]])
        ok(P.fw_refusal(low, _fw_cst("3.20"), "PS5", path=_K13, kv={}) is None
           and (P.fw_refusal(low, _fw_cst("15.00"), "PS5", path=_K13, kv={}) or {}).get("say") == "phb_fw_none",
           "fw: 13.60 and below - the default build goes to 3.20 as in 4.0.1; above it, no build for 15.00 is said",
           (P.fw_refusal(low, _fw_cst("3.20"), "PS5", path=_K13, kv={}),))
    finally:
        unstub()
    # /api/consoles: fw and fw_fresh

    class _Up(object):
        def __init__(self, ip_, fw):
            self.ip, self.fw = ip_, fw

        def engine_available(self):
            if self.fw is None:
                return False
            S.note_health_fw(self.ip, {"on_console": True, "fw": self.fw, "console_id": "x"})
            return True
    class _Quiet(_Up):
        def engine_available(self):
            return True                              # (it answered; its health said nothing this PC read now)
    fl = S.Fleet({"consoles": [{"id": "a", "ip": "10.250.0.11", "platform": "ps5", "fw": "13.60"},
                               {"id": "b", "ip": "10.250.0.12", "platform": "ps5", "fw": "13.60"},
                               {"id": "c", "ip": "10.250.0.13", "platform": "ps4", "fw": "11.00"},
                               {"id": "d", "ip": "10.250.0.14", "platform": "ps5", "fw": "13.60"}],
                  "ftp": {"port": 2121}})
    fl.bridges = {"a": _Up("10.250.0.11", "14.42"), "b": _Up("10.250.0.12", None), "c": _Up("10.250.0.13", ""),
                  "d": _Quiet("10.250.0.14", "")}
    with S._HEALTH_FW_LOCK:
        S._HEALTH_FW["10.250.0.12"] = (time.monotonic(), "14.42", "x")      # (read before this look)
        S._HEALTH_FW["10.250.0.14"] = (time.monotonic() - 5, "14.42", "x")
    st = dict((r["id"], r) for r in fl.status())
    ok((st["a"]["fw"], st["a"]["fw_fresh"]) == ("14.42", True)
       and (st["b"]["fw"], st["b"]["fw_fresh"]) == ("13.60", False)
       and (st["c"]["fw"], st["c"]["fw_fresh"]) == ("11.00", False)
       and (st["d"]["fw"], st["d"]["fw_fresh"]) == ("13.60", False),
       "fw: /api/consoles - the firmware its health said in this look (fw_fresh), else the config's, never fresh",
       [(k, v.get("fw"), v.get("fw_fresh")) for k, v in sorted(st.items())])
    S._HEALTH_FW.clear()
    ok(all(P.FW_SENTENCES[k] == S.SENTENCE_EN[k] for k in P.FW_SENTENCES),
       "fw: the firmware sentences of payloads are SENTENCE_EN's, word for word",
       [k for k in P.FW_SENTENCES if P.FW_SENTENCES[k] != S.SENTENCE_EN.get(k)])


class _Said(object):
    """An HTTP answer of a stand-in console: its JSON body."""
    def __init__(self, body):
        self.b = json.dumps(body).encode("utf-8")

    def read(self, *a):
        return self.b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def t_fw_health_seen():
    """4.0.2: THE TWO PLACES A CONSOLE'S /api/health PASSES THROUGH THIS PC - the tracker's look (console_probe) and the
    bridge (Ps5Bridge._shop: /api/health, /api/consoles, the panel's polls) - are where the older shop's firmware comes from:
    each, driven for real with a stand-in network, leaves what it said for _pl_cst to fold in; and /api/consoles calls a
    firmware fresh only when that look heard it."""
    ip = "10.250.0.5"
    health = {"ok": True, "on_console": True, "fw": "13.60", "console_id": "cid5", "version": "4.0.1"}
    srv = make_server()
    ANSWERS.clear()
    ANSWERS[ip] = api2_answer("PS5", "cid5", {}, fw="", shop_version="4.0.1")
    S._HEALTH_FW.clear()
    stub(P.urllib.request, "urlopen", lambda url, timeout=0: _Said(health))
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([PLAIN]))
    try:
        seen = _REAL_CONSOLE_PROBE(ip)
        cst = S._DetachedHandler(srv)._pl_cst(srv.fleet.bridges["ps5"], force=True, plat="PS5")
        ok(seen and P.console_fw(cst) == "13.60" and cst.get("fw_from") == "health",
           "fw: the tracker's look (console_probe) hears a 4.0.1 shop's firmware - its state reads 13.60", (seen, cst.get("fw")))
        S._HEALTH_FW.clear()
        fl = S.Fleet({"consoles": [{"id": "a", "ip": "10.250.0.21", "platform": "ps5", "fw": "12.00"}],
                      "ftp": {"port": 2121}})
        stub(S.Ps5Bridge, "up", lambda self, *a, **k: True)
        st = fl.status()[0]
        ok(st.get("online") and (st.get("fw"), st.get("fw_fresh")) == ("13.60", True)
           and S.health_fw("10.250.0.21", {"answered": True, "up": 100, "console_id": "cid5"}) == "13.60",
           "fw: ...and so does the bridge (Ps5Bridge._shop's /api/health): /api/consoles says 13.60, fresh - never the "
           "config's 12.00", st)
    finally:
        unstub()
        S._HEALTH_FW.clear()


def t_fw_unchanged():
    """4.0.2: A 4.0.1 SHOP ON 13.60 WHOSE /api/payloads ANSWERS "unchanged" stays 13.60: the parse it replays keeps the moment
    its boot began (boot_at), so a health answer read since is still this boot's - although the `up` it replays is as old as
    the last full answer. One read before that boot began is not."""
    ip = "10.250.0.5"
    doc = api2_answer("PS5", "cid5", {}, fw="", shop_version="4.0.1", up=30)
    state = {"unchanged": False}

    def answer(url, timeout=0):
        if state["unchanged"]:
            return _Said({"ok": True, "api": 2, "sig": doc["sig"], "usig": doc["usig"], "unchanged": True})
        return _Said(doc)
    srv = make_server()
    S._HEALTH_FW.clear()
    P._CST_MEMO.clear()
    stub(P.urllib.request, "urlopen", answer)
    stub(P, "live_catalog", catalogue([KNG_V]))
    stub(P, "known_versions", lambda root=None: dict(FW_KV))
    b, h = srv.fleet.bridges["ps5"], S._DetachedHandler(srv)
    try:
        S.note_health_fw(ip, {"on_console": True, "fw": "13.60", "console_id": "cid5"})
        c1 = h._pl_cst(b, force=True, plat="PS5")
        # FORTY SECONDS PASS: the full answer and the health read are both 40 s old (the console has been up 70 s), and
        # nothing changed there, so /api/payloads answers "unchanged"
        with P._CST_MEMO_LOCK:
            for k, v in list(P._CST_MEMO.items()):
                if k[0] == ip and isinstance(v[1], dict) and isinstance(v[1].get("boot_at"), (int, float)):
                    v[1]["boot_at"] -= 40
        with S._HEALTH_FW_LOCK:
            at, fw, cid = S._HEALTH_FW[ip]
            S._HEALTH_FW[ip] = (at - 40, fw, cid)
        state["unchanged"] = True
        c2 = h._pl_cst(b, force=True, plat="PS5")
        ok(P.console_fw(c1) == "13.60" and P.console_fw(c2) == "13.60" and c2.get("up") == 30
           and P.fw_refusal(KNG_V, c2, "PS5", path=_K13, kv=FW_KV) is None,
           "fw: an \"unchanged\" answer 40 s later (its replayed up still 30) - a health read in this boot still gives 13.60, "
           "and Kstuff-NG goes as in 4.0.1", (P.console_fw(c1), P.console_fw(c2), c2.get("up"), c2.get("boot_at")))
        with S._HEALTH_FW_LOCK:
            S._HEALTH_FW[ip] = (c2["boot_at"] - 5, fw, cid)
        c3 = h._pl_cst(b, force=True, plat="PS5")
        ok(P.console_fw(c3) == "", "fw: ...while a health answer read before that boot began proves nothing",
           P.console_fw(c3))
    finally:
        unstub()
        S._HEALTH_FW.clear()
        P._CST_MEMO.clear()


def t_fw_send():
    """4.0.2: THE PC'S SEND (payloads.send_ps5, send_ps4) asks the console's firmware before anything is uploaded or loaded:
    a build for other firmware is refused, Kstuff-NG sends the build made for that console's, nothing of it goes while the
    firmware is not known, and a console that will not start its own copy says why."""
    srv = make_server()

    class _Reads(FakeBridge2):
        def fs_write(self, path, data, timeout=0, size=None):
            self.writes.append((path, data if isinstance(data, bytes) else data.read()))
            return True
    b = _Reads(srv.fleet.consoles[0], "PS5")
    stub(P, "local_path", _fw_local)
    stub(P, "known_versions", lambda root=None: dict(FW_KV))
    stub(P, "_live", dict(P._live, cat={"items": [dict(KNG_V), dict(KNG_14), dict(OMNI), dict(PLAIN)]}))
    loads = []
    stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
        loads.append(path) or (409, {"ok": False, "error": "other-firmware", "range": "1.00-13.60", "fw": "14.42"})))
    try:
        for fw, want in (("14.42", _K14), ("13.60", _K13)):
            b.writes, b.pm.loaded = [], []
            okd, said = P.send_ps5(b, srv.cfg, dict(KNG_V), cst=_fw_cst(fw))
            got = [d for p, d in b.writes if p.endswith("/kstuff.elf")]
            ok(okd and got and got[0] == io.open(want, "rb").read() and b.pm.loaded,
               "fw: send of Kstuff-NG to a PS5 on %s uploads %s under the slot's one name" % (fw, os.path.basename(want)),
               (okd, said, [p for p, _d in b.writes]))
        for fw, key in (("15.00", "phb_fw_none"), ("", "phb_fw_unknown")):
            b.writes, b.pm.loaded, loads[:] = [], [], []
            okd, said = P.send_ps5(b, srv.cfg, dict(KNG_V), cst=_fw_cst(fw))
            ok(not okd and said == P.fw_said(key, name="Kstuff-NG", fw=fw, console="PS5")["msg"]
               and not b.writes and not b.pm.loaded and not loads,
               "fw: send of Kstuff-NG to a PS5 on %s is refused before anything moves (%s)" % (fw or "a firmware not known", key),
               (okd, said, b.writes, loads))
        stub(P, "_live", dict(P._live, cat={"items": [dict(KNG_V)]}))
        b.writes, b.pm.loaded, loads[:] = [], [], []
        okd, said = P.send_ps5(b, srv.cfg, dict(KNG_V), cst=_fw_cst("14.42"))
        ok(not okd and not b.writes and loads and loads[0].startswith("/api/payloads/load")
           and said == "Kstuff-NG is made for firmware 1.00-13.60 - this PS5 is on 14.42",
           "fw: with only the 13.60 build here the console is asked for its own copy, and its refusal is said",
           (okd, said, loads, b.writes))
        b.writes = []
        okd, said = P.send_ps5(b, srv.cfg, dict(OMNI), cst=_fw_cst("14.42"))
        ok(not okd and not b.writes and said == "OmniPad is made for firmware 7.00-13.60 - this PS5 is on 14.42",
           "fw: a payload made for 7.00-13.60 is not sent to 14.42", (okd, said))
        okd, said = P.send_ps5(b, srv.cfg, dict(OMNI), cst=_fw_cst(""))
        ok(okd and b.writes, "fw: ...while to a PS5 that has not said its firmware a press sends it, as 4.0.1", (okd, said))
        b.writes = []
        okd, said = P.send_ps5(b, srv.cfg, dict(PLAIN), cst=_fw_cst(""))
        ok(okd and b.writes, "fw: what the firmware rule says nothing about is sent as in 4.0.1", (okd, said))
        posts = []
        stub(P.urllib.request, "urlopen", lambda *a, **k: posts.append(a) or (_ for _ in ()).throw(OSError("no")))
        p4 = dict(PLAIN, id="p4x", platform="PS4", fw_range={"PS4": "14.00-"}, title="P4X")
        okd, said = P.send_ps4("10.250.0.4", srv.cfg, p4, src=_PLAIN, cst=dict(_fw_cst("12.00"), platform="PS4"))
        ok(not okd and not posts and said == "P4X is made for firmware 14.00- - this PS4 is on 12.00",
           "fw: the PS4's send refuses a build made for newer firmware only before its loader is touched",
           (okd, said, posts))
        okd, said = P.send_ps4("10.250.0.4", srv.cfg, dict(p4, fw_range=None, fw_layer=True), src=_PLAIN,
                               cst=dict(_fw_cst(""), platform="PS4"))
        ok(not okd and not posts and said == P.fw_said("phb_fw_unknown", name="P4X", console="PS4")["msg"],
           "fw: ...and the jailbreak layer to a PS4 that has not said its firmware", (okd, said, posts))
        okd, said = P.send_ps4("10.250.0.4", srv.cfg, dict(p4, fw_range={"PS4": "1.00-11.00"}), src=_PLAIN,
                               cst=dict(_fw_cst("12.00"), platform="PS4"))
        ok(posts and "made for firmware" not in str(said),
           "fw: 13.60 AND BELOW ARE 4.0.1's - a PS4 build made for 1.00-11.00 goes to one on 12.00 as it went",
           (okd, said, posts))
    finally:
        unstub()
    # THE OLDER SHOP'S FIRMWARE ON THIS LANE TOO (payloads.CST_FOLD): send_ps5 asked with no answer in hand reads the console
    # itself, and a 4.0.1 shop on 13.60 - fw in its /api/health only - is 13.60 there, as on every other lane: Kstuff-NG's
    # kstuff.elf goes as in 4.0.1, never "waits until it says which firmware".
    S._HEALTH_FW.clear()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {}, fw="", shop_version="4.0.1")
    S.note_health_fw("10.250.0.5", {"on_console": True, "fw": "13.60", "console_id": "cid5"})
    b = _Reads(srv.fleet.consoles[0], "PS5")
    stub(P, "console_state", fake_console_state)
    stub(P, "local_path", _fw_local)
    stub(P, "known_versions", lambda root=None: dict(FW_KV))
    stub(P, "_live", dict(P._live, cat={"items": [dict(KNG_V), dict(KNG_14)]}))
    try:
        okd, said = P.send_ps5(b, srv.cfg, dict(KNG_V))
        got = [d for p, d in b.writes if p.endswith("/kstuff.elf")]
        ok(okd and got and got[0] == io.open(_K13, "rb").read(),
           "fw: a send with no answer in hand reads the console - a 4.0.1 shop on 13.60 by its health - kstuff.elf goes",
           (okd, said))
    finally:
        unstub()
        S._HEALTH_FW.clear()


def t_fw_deliver():
    """4.0.2: A DELIVERY checks the console's firmware beside its platform: the build made for it (fw_copy), a refusal said
    as a skipped step, the jailbreak layer never staged on a console that has not said its firmware, and an owed delivery
    (an automatic lane) of an item with a range waiting for it too."""
    def deliver(fw, items, body=None):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {}, fw=fw, caps=dict(CAPS), shop_version="4.0.2")
        seen = []
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: (200, {"ok": True, "staged": "/x",
                                                                                "restart": "skipped", "steps": []}))
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue(items))
        stub(P, "local_path", _fw_local)
        stub(P, "known_versions", lambda root=None: dict(FW_KV))
        stub(S.Handler, "_pl_deliver_payload", lambda self, b, it, con, cst, src, fid, tag, sha, *a: (
            seen.append((it.get("id"), src, sha)) or a[-1].update(outcome="staged")))
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_deliver(dict({"id": items[0]["id"], "platform": "PS5",
                                                                      "console": "ps5", "mode": "update", "tag": "v1.06",
                                                                      "sha": items[0].get("sha256")}, **(body or {}))))
        finally:
            unstub()
        return d, seen, srv.fleet.bridges["ps5"].writes
    d, seen, w = deliver("14.42", [KNG_V, KNG_14])
    ok(seen and seen[0][1] == _K14 and seen[0][2] == _K14_SHA and d.get("outcome") != "skipped",
       "fw: a delivery of Kstuff-NG to a PS5 on 14.42 sends kstuff-14xx.elf - this PC holds both builds", (seen, d.get("why")))
    d, seen, w = deliver("13.60", [KNG_V, KNG_14])
    ok(seen and seen[0][1] == _K13, "fw: ...and kstuff.elf to one on 13.60, as 4.0.1", seen)
    d, seen, w = deliver("14.42", [KNG_V])
    st = [s for s in d.get("steps") or [] if s.get("k") == "deliver"]
    ok(not seen and not w and d.get("outcome") == "skipped" and d.get("why") == "fw-other" and d.get("say") == "phb_fw_other"
       and st and st[0].get("say") == "phb_fw_other" and st[0].get("args", {}).get("range") == "1.00-13.60",
       "fw: with only the 13.60 build here nothing goes to 14.42 - the step says it is made for 1.00-13.60",
       (d.get("outcome"), d.get("why"), st))
    d, seen, w = deliver("", [KNG_V, KNG_14])
    ok(not seen and not w and d.get("why") == "fw-unknown" and d.get("say") == "phb_fw_unknown",
       "fw: the jailbreak layer is never staged on a console that has not said its firmware", (d.get("why"), seen))
    d, seen, w = deliver("14.42", [OMNI])
    ok(not seen and d.get("why") == "fw-other", "fw: OmniPad (7.00-13.60) is not delivered to 14.42", d.get("why"))
    d, seen, w = deliver("", [OMNI])
    ok(seen and d.get("outcome") != "skipped", "fw: ...to a console that has not said its firmware a press delivers it",
       (d.get("why"), seen))
    d, seen, w = deliver("", [OMNI], {"owed": 1})
    ok(not seen and d.get("why") == "fw-unknown", "fw: ...an owed delivery (an automatic lane) waits for the firmware",
       (d.get("why"), seen))
    d, seen, w = deliver("", [OMNI], {"auto": 1})
    ok(not seen and d.get("why") == "fw-unknown",
       "fw: ...and so does one a press marked `auto` (Update all, the Updates folder)", (d.get("why"), seen))
    d, seen, w = deliver("", [PLAIN])
    ok(seen and d.get("outcome") != "skipped", "fw: what the rule says nothing about is delivered as in 4.0.1", d.get("why"))
    # 13.60 AND BELOW ARE 4.0.1's: OmniPad (7.00-13.60) is delivered to a PS5 on 6.50 as 4.0.1 delivered it - not below a
    # range's low end either; the one build refused there is one made for newer firmware only.
    d, seen, w = deliver("6.50", [OMNI])
    ok(seen and d.get("outcome") != "skipped", "fw: 13.60 and below - OmniPad (7.00-13.60) goes to 6.50 as in 4.0.1",
       (d.get("why"), seen))
    d, seen, w = deliver("13.60", [KNG_14])
    ok(not seen and d.get("why") == "fw-other" and d.get("args", {}).get("range") == "14.00-14.42",
       "fw: ...while kstuff-14xx.elf, made for 14.00-14.42 alone, never goes to 13.60", (d.get("why"), seen))
    # THE PRESS MARKS ITS DELIVERIES `auto` WHEN IT IS NO PERSON'S (_pl_deliver_press): each one's body carries it
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {}, fw="13.60", caps=dict(CAPS), shop_version="4.0.2")
    thens = []
    stub(P, "console_state", fake_console_state)
    stub(P, "live_catalog", catalogue([OMNI]))
    stub(S, "queue_fetch", lambda srv_, it, mode, body, then=None, **k: (thens.append(then) or {"ok": True}))
    try:
        for auto in (1, 0):
            S._DetachedHandler(srv)._pl_deliver_press(dict(OMNI), dict({"id": "omnipad-ps5", "platform": "PS5",
                                                                         "console": "ps5", "deliver": 1},
                                                                        **({"auto": 1} if auto else {})), "get")
    finally:
        unstub()
    ok(len(thens) == 2 and thens[0] and thens[0][0]["body"].get("auto") == 1 and thens[1]
       and "auto" not in thens[1][0]["body"],
       "fw: a press marked `auto` hands it to each of its deliveries, a person's press does not", thens)


_P13 = _fw_file("p13", "plain-13.elf", b"\x05" * 150 + b"Plain for 1.00-13.60" + b"\x00" * 30)
_P14 = _fw_file("p14", "plain-14.elf", b"\x06" * 150 + b"Plain for 14.00-14.42" + b"\x00" * 30)


def t_fw_press_bytes_first():
    """4.0.4: THE ROW A PRESS'S SHA256 TURNS A DELIVERY INTO IS JUDGED BY THE FIRMWARE GATE LIKE ANY OTHER -
    _pl_press_bytes is asked before fw_copy and fw_refusal, never after them (whatever made the press: defence in depth).
    A press that names the 13.60 build's sha256 for Kstuff-NG's 14.xx row, to a PS5 on 14.42, sends kstuff-14xx.elf -
    never the 13.60 build it named, which 4.0.4 swapped in after the gate had let the 14.xx row through; and where the
    row it names is a build made for other firmware alone, nothing goes. AND THE LOG NAMES THE FILE THAT GOES:
    the press's row is "that row's copy", never "what goes", and the gate's switch is a line of its own."""
    s13, s14 = P.sha256(_P13), P.sha256(_P14)
    kv = dict(FW_KV, **{s13: {"version": "1.0", "from": "a/plain", "asset": "plain.elf", "fw_range": "1.00-13.60"},
                        s14: {"version": "2.0", "from": "a/plain", "asset": "plain.elf", "fw_range": "14.00-14.42"}})
    files = {_K13_SHA: _K13, _K14_SHA: _K14, s13: _P13, s14: _P14}
    p14 = dict(PLAIN, version="2.0", path="Payloads/PS5/Plain/plain-14.elf", sha256=s14)
    p13 = dict(PLAIN, id="plain-13", version="1.0", path="Payloads/PS5/Plain/plain-13.elf", sha256=s13)

    def deliver(fw, items, body):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {}, fw=fw, caps=dict(CAPS), shop_version="4.0.2")
        seen = []
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue(items))
        stub(P, "local_path", lambda cfg, it: files.get(str((it or {}).get("sha256") or "")) if (it or {}).get("path") else None)
        stub(P, "known_versions", lambda root=None: dict(kv))
        stub(S.Handler, "_pl_deliver_payload", lambda self, b, it, con, cst, src, fid, tag, sha, *a: (
            seen.append((it.get("id"), src, tag)) or a[-1].update(outcome="staged")))
        out = io.StringIO()
        saved = sys.stdout
        try:
            sys.stdout = out
            d = _doc(S._DetachedHandler(srv)._payloads_deliver(dict({"platform": "PS5", "console": "ps5", "mode": "update",
                                                                     "tag": "v1.06"}, **body)))
        finally:
            sys.stdout = saved
            unstub()
        return d, seen, out.getvalue()
    d, seen, log = deliver("14.42", [KNG_14, KNG_V], {"id": "kstuff-ng-kstuff-14xx", "sha": _K13_SHA})
    ok(len(seen) == 1 and seen[0][1] == _K14 and d.get("outcome") != "skipped"
       and "the press is for that row's copy - v1.06 (%s), kstuff.elf here" % _K13_SHA[:12] in log,
       "fw (D4): a press naming kstuff.elf's bytes for the 14.xx row, to a PS5 on 14.42 - the row it names is judged by the "
       "firmware gate too, and kstuff-14xx.elf goes, never the 13.60 build", (seen, d.get("why"), log[-300:]))
    # THE LOG NAMES THE FILE THAT GOES: the press's row was kstuff.elf here, the gate sent kstuff-14xx.elf - and
    # no line may say the 13.60 build "is what goes"
    ok("the build for this console's firmware is kstuff-14xx.elf" in log and "is what goes" not in log
       and log.find("kstuff.elf here") < log.find("firmware is kstuff-14xx.elf"),
       "fw: ...and the log says kstuff-14xx.elf goes instead, after the press's row - never that kstuff.elf is what goes",
       log[-400:])
    d, seen, log = deliver("13.60", [KNG_V, KNG_14], {"id": "kstuff-ng", "sha": _K14_SHA})
    ok(len(seen) == 1 and seen[0][1] == _K13 and "the build for this console's firmware is kstuff.elf" in log
       and "is what goes" not in log,
       "fw: ...the other way round too - a press naming kstuff-14xx.elf's bytes, to a PS5 on 13.60: kstuff.elf goes, and "
       "the log says so", (seen, log[-400:]))
    d, seen, log = deliver("14.42", [KNG_14, KNG_V], {"id": "kstuff-ng-kstuff-14xx", "sha": _K14_SHA})
    ok(len(seen) == 1 and seen[0][1] == _K14 and "the build for this console's firmware is" not in log,
       "fw: ...while a press whose row is already the build for that firmware says no switch (control)", (seen, log[-400:]))
    d, seen, log = deliver("14.42", [p14, p13], {"id": "plain", "sha": s13, "tag": "1.0"})
    st = [s for s in d.get("steps") or [] if s.get("k") == "deliver"]
    ok(not seen and d.get("outcome") == "skipped" and d.get("why") == "fw-other" and st
       and st[0].get("args", {}).get("range") == "1.00-13.60",
       "fw (D4): ...and where the row it names is a build made for 1.00-13.60 alone, nothing goes to 14.42 - the step says "
       "so", (seen, d.get("why"), st, log[-300:]))
    d, seen, log = deliver("13.60", [p14, p13], {"id": "plain", "sha": s13, "tag": "1.0"})
    ok(len(seen) == 1 and seen[0][1] == _P13 and seen[0][2] == "1.0",
       "fw (D4): ...while on 13.60 that very build is what goes, under the press's tag (control)", (seen, d.get("why")))


def t_fw_get():
    """4.0.2: GET MORE ON THE PC brings every build for a firmware into this PC's folder (a PC serves several consoles), a Get
    that delivers the one made for the console it goes to - and a download never puts one build over the other's file."""
    rel = {"tag": "v1.06", "url": "", "assets": [
        {"name": "kstuff.elf", "size": os.path.getsize(_K13), "digest": "sha256:" + _K13_SHA, "url": "u13"},
        {"name": "kstuff-14xx.elf", "size": os.path.getsize(_K14), "digest": "sha256:" + _K14_SHA, "url": "u14"}]}

    def get(fw, body, items=(KNG_V,), proves=("kstuff.elf",), more=None):
        """`more`: a second PS5 (fleet id ps5b) and the firmware it says; a body with `_job` runs as that queued Get, whose
        deliveries go to ps5 alone."""
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {}, fw=fw, caps=dict(CAPS), shop_version="4.0.2")
        if more is not None:
            c2 = {"id": "ps5b", "name": "PS5 2", "ip": "10.250.0.6", "platform": "ps5", "console_id": "cid6"}
            srv.fleet.consoles.append(c2)
            srv.fleet.bridges["ps5b"] = FakeBridge(c2, "PS5")
            ANSWERS["10.250.0.6"] = api2_answer("PS5", "cid6", {}, fw=more, caps=dict(CAPS), shop_version="4.0.2")
        if body.get("_job"):
            srv.queue.tasks[body["_job"]] = {"id": body["_job"], "fetch": {"then": [
                {"what": "deliver", "body": {"id": "kstuff-ng", "platform": "PS5", "console": "ps5"}}]}}
        dl = []
        stub(P, "console_state", fake_console_state)
        stub(P, "live_catalog", catalogue(list(items)))
        stub(P, "local_path", _fw_local)
        stub(P, "known_versions", lambda root=None: dict(FW_KV))
        stub(P, "upstream_lanes", lambda it, force=False, token="", max_age=0: (dict(rel), []))
        stub(P, "download_asset", lambda cfg, it, a, **k: (dl.append(a.get("name")) or (True, "Downloaded.", "v1.06")))
        stub(P, "remember_version", lambda *a, **k: True)
        stub(S.Handler, "_pl_reregister", lambda self: None)
        stub(S.Handler, "_pl_proves_here", lambda self, it, r, a: str((a or {}).get("name")) in proves)
        stub(S.Handler, "_open_archive", lambda self, *a, **k: None)
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_get(dict({"id": "kstuff-ng", "platform": "PS5"}, **body)))
        finally:
            unstub()
        return d, dl
    d, dl = get("13.60", {})
    ok(d.get("ok") and not d.get("already") and dl == ["kstuff-14xx.elf"],
       "fw: a Get into this PC's folder brings the build for 14.xx the folder does not hold yet", (d.get("message"), dl))
    # THE BUILD THIS PC HOLDS IS NEVER REPLACED BY SUCH A GET, whatever its version: an older kstuff.elf (v1.04, the one
    # 4.0.1 carries, which does not prove release v1.06) stays - only the build for the other firmware comes down, and the
    # answer calls it that, never "a file it needs".
    old = dict(KNG_V, version="v1.04", sha256="04" * 32)
    d, dl = get("13.60", {}, items=(old,), proves=())
    ok(d.get("ok") and dl == ["kstuff-14xx.elf"]
       and d.get("message") == "Kstuff-NG v1.06 for firmware 14.00-14.42 downloaded. Send it to a console from its tile.",
       "fw: ...with an OLDER kstuff.elf here, only kstuff-14xx.elf comes down - the held build is the Update's to replace",
       (d.get("message"), dl))
    d, dl = get("13.60", {}, items=(dict(KNG_V, have=False, path=None, sha256=None),), proves=())
    ok(d.get("ok") and dl == ["kstuff.elf", "kstuff-14xx.elf"]
       and d.get("message") == "Kstuff-NG v1.06 downloaded, with its build for firmware 14.00-14.42. Send it to a console "
                               "from its tile.",
       "fw: a first Get brings both builds, and says the second is the build for firmware 14.00-14.42",
       (d.get("message"), dl))
    d, dl = get("14.42", {"deliver": 1, "console": "ps5"})
    ok(d.get("ok") and dl == ["kstuff-14xx.elf"], "fw: a Get that delivers to a PS5 on 14.42 brings its build", (d, dl))
    d, dl = get("14.42", {"deliver": 1, "console": "ps5"}, items=(old,), proves=())
    ok(d.get("ok") and dl == ["kstuff-14xx.elf"],
       "fw: ...and not kstuff.elf, which no console it goes to takes - an older one here stays as it is",
       (d.get("message"), dl))
    d, dl = get("14.42", {"deliver": 1, "console": "ps5"}, items=(KNG_V, KNG_14), proves=())
    ok(d.get("ok") and dl == [],
       "fw: ...nor kstuff-14xx.elf again when this PC's copy proves the release by its checksum",
       (d.get("message"), dl))
    d, dl = get("13.60", {"deliver": 1, "console": "ps5"})
    ok(d.get("ok") and dl == [], "fw: ...and to one on 13.60 nothing more than 4.0.1 brought", (d.get("message"), dl))
    d, dl = get("14.42", {"deliver": 1, "_job": "jfw1"}, items=(old,), proves=(), more="13.60")
    ok(d.get("ok") and dl == ["kstuff-14xx.elf"],
       "fw: a queued Get takes the consoles its own deliveries go to (14.42 here) - not every console of the house",
       (d.get("message"), dl))
    # download_asset: each build under its own name, never one over the other
    root = tempfile.mkdtemp(prefix="pms-deliver-fw-root-")
    cfg = {"payloads": {"root": root}}
    folder = os.path.join(root, "Payloads", "PS5", "Kstuff-NG")
    os.makedirs(folder)
    # (a 13.60 build known-versions does not name: its marker alone would make it "this item's older copy")
    unnamed = _fw_file("k13u", "kstuff.elf", b"\x05" * 210 + b"Welcome To Kstuff NG 1.03" + b"\x00" * 40)
    shutil.copyfile(unnamed, os.path.join(folder, "kstuff.elf"))
    stub(P, "known_versions", lambda root=None: dict(FW_KV))
    try:
        okd, said, _v = P.download_asset(cfg, dict(KNG_V, sha256=P.sha256(unnamed)),
                                         {"name": "kstuff-14xx.elf", "here": _K14, "here_sha": _K14_SHA})
    finally:
        unstub()
    held = sorted(os.listdir(folder))
    ok(okd and held == ["kstuff-14xx.elf", "kstuff.elf"]
       and P.sha256(os.path.join(folder, "kstuff.elf")) == P.sha256(unnamed)
       and P.sha256(os.path.join(folder, "kstuff-14xx.elf")) == _K14_SHA,
       "fw: the 14.xx build is downloaded beside kstuff.elf under its own name - the 13.60 build is not replaced",
       (okd, said, held))


def t_fw_update():
    """4.0.2: AN UPDATE THAT DELIVERS brings the build each console it goes to takes, as a Get that delivers does - the row of a
    PS5 on 14.42 offers kstuff-14xx.elf, and the press brought kstuff.elf alone (nothing at all when this PC held v1.06's
    kstuff.elf), whose delivery the firmware rule then refused. An Update into this PC's folder alone is 4.0.1's."""
    rel = {"tag": "v1.06", "url": "", "assets": [
        {"name": "kstuff.elf", "size": os.path.getsize(_K13), "digest": "sha256:" + _K13_SHA, "url": "u13"},
        {"name": "kstuff-14xx.elf", "size": os.path.getsize(_K14), "digest": "sha256:" + _K14_SHA, "url": "u14"}]}

    def update(fw, body, items=(KNG_V,), proves=("kstuff.elf",)):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {}, fw=fw, caps=dict(CAPS), shop_version="4.0.2")
        dl = []
        stub(P, "console_state", fake_console_state)
        stub(P, "live_catalog", catalogue(list(items)))
        stub(P, "local_path", _fw_local)
        stub(P, "known_versions", lambda root=None: dict(FW_KV))
        stub(P, "upstream_lanes", lambda it, force=False, token="", max_age=0: (dict(rel), []))
        stub(P, "download_asset", lambda cfg, it, a, **k: (dl.append(a.get("name")) or (True, "Downloaded.", "v1.06")))
        stub(P, "remember_version", lambda *a, **k: True)
        stub(P, "write_release_note", lambda *a, **k: True)
        stub(S.Handler, "_pl_reregister", lambda self: None)
        stub(S.Handler, "_pl_proves_here", lambda self, it, r, a: str((a or {}).get("name")) in proves)
        stub(S.Handler, "_pl_newer_here", lambda self, it, r, proven=False: False)
        stub(S.Handler, "_open_archive", lambda self, *a, **k: None)
        stub(S.Handler, "_place_ours", lambda self, it, **k: "")
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_update(dict({"id": "kstuff-ng", "platform": "PS5"}, **body)))
        finally:
            unstub()
        return d, dl
    d, dl = update("14.42", {"deliver": 1, "console": "ps5"})
    ok(d.get("ok") and dl == ["kstuff-14xx.elf"] and not d.get("skipped"),
       "fw: an Update that delivers to a PS5 on 14.42 brings kstuff-14xx.elf - this PC's kstuff.elf v1.06 proves the release",
       (d.get("message"), d.get("download_msg"), dl))
    d, dl = update("14.42", {"deliver": 1, "console": "ps5"}, items=(dict(KNG_V, version="v1.04", sha256="04" * 32),),
                   proves=())
    ok(d.get("ok") and dl == ["kstuff-14xx.elf"],
       "fw: ...and not kstuff.elf, which no console it goes to takes - an older one here stays as it is",
       (d.get("message"), dl))
    d, dl = update("14.42", {"deliver": 1, "console": "ps5"}, items=(KNG_V, KNG_14), proves=("kstuff.elf", "kstuff-14xx.elf"))
    ok(d.get("ok") and dl == [] and d.get("skipped"),
       "fw: ...nor kstuff-14xx.elf again when this PC's copy proves the release by its checksum", (d.get("message"), dl))
    d, dl = update("13.60", {"deliver": 1, "console": "ps5"}, items=(dict(KNG_V, version="v1.04", sha256="04" * 32),),
                   proves=())
    ok(d.get("ok") and dl == ["kstuff.elf"],
       "fw: an Update that delivers to 13.60 over an older copy brings what 4.0.1 brought - kstuff.elf alone",
       (d.get("message"), dl))
    d, dl = update("13.60", {"deliver": 1, "console": "ps5"})
    ok(d.get("ok") and dl == [] and d.get("skipped"),
       "fw: ...and nothing when this PC's kstuff.elf proves the release, as 4.0.1", (d.get("message"), dl))
    d, dl = update("14.42", {}, proves=())
    ok(d.get("ok") and dl == ["kstuff.elf"],
       "fw: an Update into this PC's folder alone is 4.0.1's - the main file, whatever a console's firmware",
       (d.get("message"), dl))


def t_fw_teach():
    """4.0.2: A BUILD FOR ONE FIRMWARE IS NAMED (teach_pairs) ONLY TO A CONSOLE ON THAT FIRMWARE - never to one whose
    firmware nobody knows; any other bytes as before."""
    other = "dd" * 32
    known = dict(FW_KV, **{other: {"version": "1.0", "from": "a/plain", "asset": "plain.elf"}})
    cat = {"items": [dict(KNG_V)], "curated": {"payloads": {"kstuff-ng": {"repo": "EchoStretch/kstuff-ng",
                                                                         "variants": _FW_VARIANTS}}}}

    def taught(fw):
        a = api2_answer("PS5", "cid5", {"have": [
            {"n": "kstuff.elf", "s": 9, "m": 1, "sha": _K14_SHA, "rv": "", "vf": "", "ns": "", "by": ""},
            {"n": "plain.elf", "s": 9, "m": 1, "sha": other, "rv": "", "vf": "", "ns": "", "by": ""}]},
            fw=fw, caps=dict(CAPS))
        cst = P.parse_console_doc(a)
        return sorted(s for s, _t, _n in P.teach_pairs(cst, cat))
    stub(P, "known_versions", lambda root=None: dict(known))
    try:
        ok(taught("") == [other] and taught("13.60") == [other] and taught("14.42") == sorted([_K14_SHA, other]),
           "fw: kstuff-14xx.elf's v1.06 is taught to a PS5 on 14.42 only - not to 13.60, not to one that has not said",
           (taught(""), taught("13.60"), taught("14.42")))
    finally:
        unstub()


def t_fw_tile():
    """4.0.2: THE PC'S OWN SEND AND RUN (the tile) ask the console's firmware before anything is written or started."""
    def act(fw, items, what="send"):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {}, fw=fw, caps=dict(CAPS), shop_version="4.0.2")
        went = []
        stub(P, "console_state", fake_console_state)
        stub(P, "live_catalog", catalogue(items))
        stub(P, "local_path", _fw_local)
        stub(P, "known_versions", lambda root=None: dict(FW_KV))
        stub(S.Handler, "_pl_send_deployed", lambda self, b, it, cst, con, w, body, fam=None: (
            went.append((it.get("id"), P.local_path(None, it))) or self._json({"ok": True, "outcome": "running"})))
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_act(what, {"id": "kstuff-ng", "platform": "PS5",
                                                                    "console": "ps5", "confirm": 1}))
        finally:
            unstub()
        return d, went, srv.fleet.bridges["ps5"].writes
    d, went, w = act("14.42", [KNG_V])
    ok(not went and not w and d.get("ok") is False and d.get("say") == "phb_fw_other",
       "fw: a tile's Send of Kstuff-NG to 14.42 with only the 13.60 build here is refused, nothing written", (d, went))
    d, went, w = act("", [KNG_V, KNG_14], "run")
    ok(not went and d.get("say") == "phb_fw_unknown", "fw: ...a Run while the console has not said its firmware too", d)
    d, went, w = act("14.42", [KNG_V, KNG_14])
    ok(went == [("kstuff-ng-kstuff-14xx", _K14)], "fw: ...with both here, the 14.xx build is the one that goes", went)
    d, went, w = act("13.60", [KNG_V, KNG_14])
    ok(went == [("kstuff-ng", _K13)], "fw: ...and on 13.60 kstuff.elf, as 4.0.1", went)


# A Kstuff-NG kstuff-14xx.elf this PC holds that is NEWER than the console's (v1.07 by known-versions): a Run would put it
# there (payloads.pc_goes) - were it made for that console's firmware.
_K14N = _fw_file("k14n", "kstuff-14xx.elf", b"\x06" * 230 + b"Welcome To Kstuff NG 1.07 (14)" + b"\x00" * 40)
_K14N_SHA = P.sha256(_K14N)


def t_fw_tile_run():
    """4.0.2: A TILE'S RUN JUDGES THE COPY THAT WILL START - on the real lane (_payloads_act, _pl_send_deployed, the console's
    load). The console's own copy starts where this PC's would not go, whatever this PC holds (13.60 is 4.0.1's, and so is
    "not running = one press runs"); this PC's copy made for other firmware never goes, the console's own starting instead;
    every copy there made for other firmware is replaced by this PC's fitting one, or the Run is refused; and a console that
    will not start its own copy for its firmware says why, in the page's sentence."""
    kv = dict(FW_KV, **{_K14N_SHA: {"version": "v1.07", "from": "EchoStretch/kstuff-ng", "asset": "kstuff-14xx.elf",
                                    "fw_range": "14.00-14.42"}})
    files = {_K13_SHA: _K13, _K14_SHA: _K14, _K14N_SHA: _K14N}

    def row(sha, rid="kstuff-ng"):
        p = files[sha]
        return dict(KNG_V, id=rid, file=os.path.basename(p), version=kv[sha]["version"], sha256=sha,
                    size=os.path.getsize(p), path="Payloads/PS5/Kstuff-NG/%s" % os.path.basename(p))

    def run(fw, pc, slot, refusal=None):
        """`pc`: this PC's rows (their sha); `slot`: the sha in the console's Payload Manager slot and folder (None: it
        holds no copy that can be named - an unknown one). Returns (answer, what was asked of the console)."""
        srv = make_server()
        srv.fleet.bridges["ps5"] = FakeBridge2(srv.fleet.consoles[0], "PS5")
        ANSWERS.clear()
        sha = slot or "ab" * 32
        size = os.path.getsize(files[slot]) if slot else 2000000
        state = {"have": [{"n": "kstuff.elf", "s": size, "m": 1, "sha": sha, "rv": "", "vf": "", "ns": "", "by": ""}]}
        if slot:
            state["pm"] = [{"n": "kstuff", "f": "kstuff.elf", "slot": "kstuff", "sha": sha, "rv": "", "primary": True,
                            "layout": 2, "s": size, "m": 1}]
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", state, fw=fw, caps=dict(CAPS), shop_version="4.0.2")
        items = [row(s, rid) for s, rid in pc]
        by_id = dict((r["id"], files[r["sha256"]]) for r in items)
        asked = []
        stub(P, "console_state", fake_console_state)
        stub(P, "live_catalog", catalogue(items or [dict(KNG_V, have=False, path=None, sha256=None)]))
        stub(P, "local_path", lambda cfg, it: by_id.get((it or {}).get("id")) if (it or {}).get("path") else None)
        stub(P, "known_versions", lambda root=None: dict(kv))
        stub(P, "deploy_payload", lambda b, cfg, it, cst, **k: (
            asked.append(("deploy", os.path.basename(str(k.get("src") or "")), P.sha256(k["src"]) if k.get("src") else ""))
            or {"ok": True, "bytes": 1, "sha": P.sha256(k["src"]) if k.get("src") else "", "staged": "/x", "steps": []}))
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
            asked.append(("load", path)) or ((409, dict(refusal)) if refusal else (200, {"ok": True, "version": "v1.06"}))))
        stub(P, "console_apply", lambda *a, **k: (asked.append(("apply",)) or (200, {"ok": True})))
        stub(P, "console_record", lambda *a, **k: True)
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_act("run", {"id": items[0]["id"] if items else "kstuff-ng",
                                                                   "platform": "PS5", "console": "ps5", "confirm": 1}))
        finally:
            unstub()
        return d, asked
    d, asked = run("13.60", [(_K14_SHA, "kstuff-ng")], _K13_SHA)
    ok(d.get("ok") and not [a for a in asked if a[0] == "deploy"] and [a for a in asked if a[0] == "load"],
       "fw: 13.60, its own kstuff.elf there, only kstuff-14xx.elf on this PC - a Run starts the console's own copy, as 4.0.1",
       (d.get("message"), asked))
    d, asked = run("14.42", [(_K13_SHA, "kstuff-ng")], _K14_SHA)
    ok(d.get("ok") and not [a for a in asked if a[0] == "deploy"] and [a for a in asked if a[0] == "load"],
       "fw: 14.42, its own kstuff-14xx.elf there, only kstuff.elf on this PC - a Run starts the console's own copy",
       (d.get("message"), asked))
    d, asked = run("13.60", [(_K14N_SHA, "kstuff-ng")], _K13_SHA)
    ok(d.get("ok") and not [a for a in asked if a[0] == "deploy"] and [a for a in asked if a[0] == "load"],
       "fw: ...and this PC's NEWER kstuff-14xx.elf never goes to 13.60 - the console's own kstuff.elf starts instead",
       (d.get("message"), asked))
    d, asked = run("14.42", [(_K13_SHA, "kstuff-ng"), (_K14_SHA, "kstuff-ng-kstuff-14xx")], _K13_SHA)
    ok(d.get("ok") and [a for a in asked if a[0] == "deploy"] == [("deploy", "kstuff-14xx.elf", _K14_SHA)],
       "fw: 14.42, only kstuff.elf there (made for 1.00-13.60) - a Run puts this PC's kstuff-14xx.elf in its place",
       (d.get("message"), asked))
    d, asked = run("14.42", [(_K13_SHA, "kstuff-ng")], _K13_SHA)
    ok(d.get("ok") is False and d.get("say") == "phb_fw_other" and d.get("args", {}).get("range") == "1.00-13.60"
       and not asked,
       "fw: ...and with no build for 14.42 on this PC either, the Run is refused - nothing asked, nothing written",
       (d, asked))
    said = {"ok": False, "error": "other-firmware", "stem": "kstuff", "fw": "14.42", "range": "1.00-13.60",
            "why": "phb_fw_other", "args": {"range": "1.00-13.60", "console": "PS5", "fw": "14.42"},
            "detail": "It is made for firmware 1.00-13.60 - this PS5 is on 14.42"}
    d, asked = run("14.42", [], None, refusal=said)
    ok(d.get("ok") is False and d.get("say") == "phb_fw_other" and d.get("why") == "fw-other"
       and d.get("message") == "Kstuff-NG is made for firmware 1.00-13.60 - this PS5 is on 14.42."
       and d.get("args", {}).get("name") == "Kstuff-NG" and [a for a in asked if a[0] == "load"],
       "fw: a console that will not start its own copy for its firmware says why - the page's sentence, this PC's name",
       (d, asked))


def _asked(fns):
    """Every test, or only those named on the command line (python tools/test_pl_deliver.py t_run_once)."""
    want = [a for a in sys.argv[1:] if a.startswith("t_")]
    assert all(any(f.__name__ == w for f in fns) for w in want), "no such test: %r" % want
    return [f for f in fns if not want or f.__name__ in want]


# =================================================================================================
# 4.0.3 (CONTRACT 2): which firmware a tab is drawn for, the PC's own table of build ranges, a range that stops at the
# release it was read from, and the range a release states written down for the bytes it published
# =================================================================================================
def _fw403_list(ans_fw, cfg_fw="", kv=None, silent=False):
    """The panel's answer for the PS5 (10.250.0.5) answering with firmware `ans_fw` ("" = says none), config.json keeping
    `cfg_fw` for it, known-versions `kv` - and, `silent`, the next one after the console stops answering."""
    srv = make_server()
    srv.cfg = json.loads(json.dumps(CFG))
    if cfg_fw:
        srv.cfg["consoles"][0]["fw"] = cfg_fw
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {}, fw=ans_fw, caps={"fw": 1} if ans_fw else {}, shop_version="4.0.2")
    h = S._DetachedHandler(srv)
    h.path = "/api/payloads?console=ps5"
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([OMNI, PLAIN]))
    stub(P, "local_path", _fw_local)
    stub(P, "known_versions", lambda root=None: dict(FW_KV if kv is None else kv))
    try:
        d1 = _doc(h._payloads_list({}))
        d2 = None
        if silent:
            ANSWERS.clear()
            srv.__dict__.get("_pl_state_cache", {}).clear()
            srv.__dict__.get("_pl_probe_cache", {}).clear()
            d2 = _doc(h._payloads_list({}))
    finally:
        unstub()
    return d1, d2


def t_fw403_list():
    """4.0.3: THE PANEL'S ANSWER SAYS WHICH FIRMWARE ITS TAB IS DRAWN FOR (console_fw_seen: the console's word now, else the last it
    said - its last good answer, then config.json - display only) apart from the one every press reads (console_fw), and carries
    the range of every build this PC knows one of (fw_known, payloads.fw_known_live); both move its signature."""
    d, _ = _fw403_list("14.42")
    want_k = dict((h, {"fw_range": r["fw_range"]}) for h, r in FW_KV.items())
    ok(d.get("console_fw") == "14.42" and d.get("console_fw_seen") == "14.42" and d.get("fw_known") == want_k,
       "fw403: a console that says 14.42 - its tab is drawn for 14.42, and the answer carries this PC's table of build ranges",
       {k: d.get(k) for k in ("console_fw", "console_fw_seen")})
    d, _ = _fw403_list("", cfg_fw="14.42")
    ok(d.get("console_fw") == "" and d.get("console_fw_seen") == "14.42",
       "fw403: ...one that says none now: no firmware for a press, its tab drawn for the one config.json keeps for it",
       {k: d.get(k) for k in ("console_fw", "console_fw_seen")})
    d1, d2 = _fw403_list("14.42", silent=True)
    ok(d2 is not None and d2.get("console_answered") is False and d2.get("console_fw") == ""
       and d2.get("console_fw_seen") == "14.42",
       "fw403: ...and one that stops answering keeps the shape of its tab - the firmware of its last good answer",
       {k: (d2 or {}).get(k) for k in ("console_answered", "console_fw", "console_fw_seen")})
    a, _ = _fw403_list("", cfg_fw="14.42")
    b, _ = _fw403_list("", cfg_fw="13.60")
    kv2 = dict(FW_KV)
    kv2["ab" * 32] = {"version": "1.0", "from": "x/y", "asset": "y.elf", "fw_range": "1.00-14.42"}
    c, _ = _fw403_list("", cfg_fw="14.42", kv=kv2)
    ok(a.get("sig") and a.get("sig") != b.get("sig") and a.get("sig") != c.get("sig"),
       "fw403: ...and the signature moves when either does, so every window draws it again",
       (a.get("sig"), b.get("sig"), c.get("sig")))
    # A TABLE WITH NO RANGE IN IT IS SENT AS NONE: the page lays the PC's records over the catalogue's own table, and an
    # empty one that took its place judged every carried build unknown
    e, _ = _fw403_list("14.42", kv={"ab" * 32: {"version": "1.0", "from": "x/y", "asset": "y.elf"}})
    ok("fw_known" not in e and e.get("console_fw_seen") == "14.42",
       "fw403: ...and a table that holds no range is left out of the answer, never sent as an empty one",
       {k: e.get(k) for k in ("fw_known", "console_fw_seen")})


def t_fw403_upto():
    """4.0.3: A RANGE IS ABOUT THE RELEASES IT WAS READ FROM (fw_upto): a copy newer than that release is unknown, and a delivery to
    14.42 goes as in 4.0.1 - but for the system layer, whose last proven range holds; and one no newer is refused as in 4.0.2."""
    def deliver(item):
        srv = make_server()
        ANSWERS.clear()
        ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {}, fw="14.42", caps=dict(CAPS), shop_version="4.0.2")
        seen = []
        stub(P, "console_state", fake_console_state)
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: (200, {"ok": True, "staged": "/x",
                                                                                "restart": "skipped", "steps": []}))
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([item]))
        stub(P, "local_path", _fw_local)
        stub(P, "known_versions", lambda root=None: dict(FW_KV))
        stub(S.Handler, "_pl_deliver_payload", lambda self, b, it, con, cst, src, fid, tag, sha, *a: (
            seen.append((it.get("id"), src, sha)) or a[-1].update(outcome="staged")))
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_deliver({"id": item["id"], "platform": "PS5", "console": "ps5",
                                                                 "mode": "update", "tag": item.get("version"),
                                                                 "sha": item.get("sha256")}))
        finally:
            unstub()
        return d, seen
    d, seen = deliver(dict(OMNI, fw_upto="0.9"))
    ok(seen and d.get("outcome") != "skipped",
       "fw403: OmniPad 1.0, its range read from 0.9: unknown on 14.42 - delivered as in 4.0.1", (d.get("why"), seen))
    d, seen = deliver(dict(OMNI, fw_upto="1.0"))
    ok(not seen and d.get("why") == "fw-other", "fw403: ...its range read from 1.0 itself: refused, as in 4.0.2", (d.get("why"), seen))
    d, seen = deliver(dict(OMNI, fw_upto="0.9", fw_layer=True))
    ok(not seen and d.get("why") == "fw-other",
       "fw403: ...and of the system layer the last proven range holds, whatever release it was read from", (d.get("why"), seen))


def t_fw403_learn():
    """4.0.3: A DOWNLOAD WHOSE RELEASE STATES ITS FIRMWARE (fw_said) writes down for the very bytes (remember_version's fw_range) the
    range they were judged by with it - a payload's, of a PS5, never the system layer's; and a stand-in that takes no range still
    records the version. That range is the statement ADDED TO the entry's own (fw_range_for step 3), written only where
    it moved it, and only by a PC that keeps a table of its own (a packaged app's - pl_learns_ranges): a source checkout's is the
    repository's, the next build's data, which takes the version alone."""
    srv = make_server()
    got = []
    dg = "cd" * 32
    asset = {"name": "OmniPad-PS5-1.0.5.elf", "digest": "sha256:" + dg}
    rel = {"tag": "1.0.5", "fw_said": "7.00-14.42"}

    def remember(item, tag, repo, name, root=None, fw_range=None):
        got.append((item.get("sha256"), tag, fw_range))
        return True
    stub(P, "remember_version", remember)
    stub(S, "pl_learns_ranges", lambda: True)
    try:
        h = S._DetachedHandler(srv)
        h._pl_remember_download(dict(OMNI), dict(rel), dict(asset))
        h._pl_remember_download(dict(OMNI, fw_layer=True), dict(rel), dict(asset))
        h._pl_remember_download(dict(OMNI, kind="homebrew"), dict(rel), dict(asset))
        h._pl_remember_download(dict(OMNI), {"tag": "1.0.5"}, dict(asset))
        h._pl_remember_download(dict(OMNI), {"tag": "1.0.5", "fw_said": "14.00-14.42"}, dict(asset))
        h._pl_remember_download(dict(OMNI), {"tag": "1.0.5", "fw_said": "8.00-12.00"}, dict(asset))
        stub(S, "pl_learns_ranges", lambda: False)
        h._pl_remember_download(dict(OMNI), dict(rel), dict(asset))
        stub(S, "pl_learns_ranges", lambda: True)
        stub(P, "remember_version", lambda item, tag, repo, name, root=None: got.append((item.get("sha256"), tag, "old")) or True)
        h._pl_remember_download(dict(OMNI), dict(rel), dict(asset))
    finally:
        unstub()
    ok(got[:4] + got[7:] == [(dg, "1.0.5", "7.00-14.42"), (dg, "1.0.5", None), (dg, "1.0.5", None), (dg, "1.0.5", None),
                             (dg, "1.0.5", "old")],
       "fw403: a download writes down the range its release states of those bytes - a payload's alone, never the system layer's - "
       "and a remember_version that takes no range still records the version", got)
    ok(got[4:6] == [(dg, "1.0.5", "7.00-13.60,14.00-14.42"), (dg, "1.0.5", None)],
       "fw403: ...the statement ADDED TO the entry's range - \"Support PS5 FW 14.00-14.42\" over OmniPad's 7.00-13.60 is "
       "both - and nothing written where it adds nothing", got[4:6])
    ok(got[6:7] == [(dg, "1.0.5", None)],
       "fw403: ...and a source checkout writes the version alone: its table is the next build's data", got[6:7])
    # ...and the stated range is what every lane then judges those bytes by: on 13.60 they go, as they did in 4.0.2
    ft = {"id": "ftpsrv", "kind": "payload", "platform": "PS5", "repo": "drakmor/ftpsrv", "version": "1.16.3-ng",
          "fw_since": {"1.16.1-ng": {"PS5": "1.00-14.23"}, "1.16.2-ng": {"PS5": "1.00-14.42"}}}
    rng = S.pl_said_range(ft, "PS5", "1.16.3-ng", "14.00-14.50")
    kv = {"5a" * 32: {"version": "1.16.3-ng", "fw_range": rng}} if rng else {}
    no13 = P.fw_refusal(ft, {"fw": "13.60"}, "PS5", sha="5a" * 32, kv=kv)
    no50 = P.fw_refusal(ft, {"fw": "14.50"}, "PS5", sha="5a" * 32, kv=kv)
    ok(rng == "1.00-14.50" and no13 is None and no50 is None,
       "fw403: ftpsrv 1.16.3-ng, whose notes say \"Support PS5 FW 14.00-14.50\": written down as 1.00-14.50 - sent to the "
       "13.60 PS5 and to 14.50 alike, never \"made for firmware 14.00-14.50\"", (rng, no13, no50))


def t_fw403_now_kept():
    """4.0.3: A FW-NOW ROW STAYS THROUGH AN ANSWER THAT SAYS NO FIRMWARE. A console that missed one answer took every such
    row with it, and the item it had brought back to Get more went again for that check; now the list keeps the rows the last
    answer that said its firmware gave, while the firmware the tab is drawn for is that one - and a fresh answer is the word again
    (on 13.60 OmniPad hides nothing: no row, and none kept)."""
    rel = {"tag": "1.0.5", "url": "u", "published": "x", "fw_said": "7.00-14.42",
           "assets": [{"name": "OmniPad-PS5-1.0.5.elf", "size": 9, "digest": "", "url": "u5"}]}

    def look(srv, fw, silent=False, said="7.00-14.42"):
        rel["fw_said"] = said
        ANSWERS.clear()
        srv.__dict__.get("_pl_state_cache", {}).clear()
        srv.__dict__.get("_pl_probe_cache", {}).clear()
        if not silent:
            ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {}, fw=fw, caps={"fw": 1}, shop_version="4.0.2")
        stub(P, "console_state", fake_console_state)
        stub(P, "console_record", lambda *a, **k: True)
        stub(P, "live_catalog", catalogue([dict(OMNI)]))
        stub(P, "local_path", _fw_local)
        stub(P, "known_versions", lambda root=None: dict(FW_KV))
        stub(P, "remember_version", lambda *a, **k: True)
        stub(P, "gh_token", lambda cfg: "")
        stub(P, "sweep_upstreams", lambda its, **kw: [dict(rel) for _ in its])
        try:
            d = _doc(S._DetachedHandler(srv)._payloads_updates({"console": ["ps5"]}))
        finally:
            unstub()
        return [(r.get("id"), r.get("tag"), r.get("fw_range")) for r in d.get("items") or [] if r.get("fw_now")], d
    srv = make_server()
    now, _d = look(srv, "14.42")
    kept, d2 = look(srv, "", silent=True)
    ok(now == [("omnipad-ps5", "1.0.5", "7.00-14.42")] and kept == now and d2.get("console_answered") is False,
       "fw403: a fw-now row stays through an answer that says no firmware - the console that missed one answer keeps "
       "what its last one brought back", (now, kept, d2.get("console_answered")))
    h = S._DetachedHandler(srv)
    items = [dict(OMNI)]
    ok(h._pl_fw_now_kept("ps5", "14.42", [], {}, items) and not h._pl_fw_now_kept("ps5", "13.60", [], {}, items)
       and not h._pl_fw_now_kept("ps5", "14.42", [{"id": "omnipad-ps5", "platform": "PS5"}], {}, items)
       and not h._pl_fw_now_kept("ps5", "14.42", [], {id(items[0]): {"held": True}}, items)
       and not h._pl_fw_now_kept("ps5-1", "14.42", [], {}, items),
       "fw403: ...only while the tab is drawn for the firmware it was found on, for an item not held there with no row "
       "of its own, and for that console alone")
    srv = make_server()
    look(srv, "14.42")
    low, _d = look(srv, "13.60")
    gone, _d = look(srv, "", silent=True)
    srv = make_server()
    look(srv, "14.42")
    other, _d = look(srv, "14.42", said="7.00-13.60")
    after, _d = look(srv, "", silent=True)
    ok(low == [] and gone == [] and other == [] and after == [],
       "fw403: ...and a fresh answer is the word again: on 13.60 nothing is hidden and nothing is kept, and on 14.42 a "
       "release that no longer fits leaves no row to keep", (low, gone, other, after))


def t_fw403_sweep_ages():
    """4.0.3: WHAT IS ASKED ONLY SO A RELEASE MADE FOR THE FIRMWARE IS NOTICED IS NEVER FORCED - a forced Check re-asked about
    ten hidden projects on a 14.42 tab, ten more of GitHub's sixty-an-hour anonymous allowance per press, shared with the consoles'
    own lanes. sweep_upstreams asks an item given an age of its own by that age, forced sweep or not; the Updates list hands the
    hidden items PL_FW_NOW_AGE on a forced Check too."""
    asked = []
    stub(P, "upstream_lanes", lambda it, force=False, token="", max_age=None: (asked.append((it["id"], force, max_age)) or
                                                                                ({"tag": "1", "assets": []}, [])))
    try:
        P.sweep_upstreams([{"id": "held"}, {"id": "hidden"}], force=True, deadline=5, ages=[None, 21600])
    finally:
        unstub()
    ok(sorted(asked) == [("held", True, None), ("hidden", False, 21600)],
       "fw403: a forced sweep forces what it holds and asks a hidden item by its own six hours", asked)
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {}, fw="14.42", caps={"fw": 1}, shop_version="4.0.2")
    seen = []
    stub(P, "console_state", fake_console_state)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue([dict(OMNI)]))
    stub(P, "local_path", _fw_local)
    stub(P, "known_versions", lambda root=None: dict(FW_KV))
    stub(P, "remember_version", lambda *a, **k: True)
    stub(P, "gh_token", lambda cfg: "")
    stub(P, "sweep_upstreams", lambda its, **kw: (seen.append((len(its), kw.get("force"), kw.get("ages"))) or
                                                  [{"error": "timeout"} for _ in its]))
    try:
        S._DetachedHandler(srv)._payloads_updates({"console": ["ps5"], "force": ["1"]})
    finally:
        unstub()
    ok(seen and seen[0][1] is True and seen[0][2] == [None] * (seen[0][0] - 1) + [S.Handler.PL_FW_NOW_AGE],
       "fw403: ...and a forced Check hands the hidden OmniPad its six hours, so it is never forced", seen)


# =================================================================================================
# 4.0.4 (P1): A DELIVERY NEVER SENDS A TAG WITH OTHER BYTES. Measured on a 13.60 PS5: an older PC delivered the WebKit
# autoloader installer's v0.8.4 file under the tag of the release v0.9.1-pre-8736bec - its press named the release's bytes
# (the download's sha256), and the item it found was still the v0.8.4 copy - and the console noted and journaled those bytes
# under that tag, which every reader then read as "re-published" for ever.
def _p1_files():
    old = os.path.join(_TMP, "webkit-autoloader-installer_v0.8.4.elf")
    rel = os.path.join(_TMP, "webkit-autoloader-installer_v0.9.1-pre-8736bec.elf")
    with io.open(old, "wb") as f:
        f.write(ELF_HEAD + b"\x08" * 330)
    with io.open(rel, "wb") as f:
        f.write(ELF_HEAD + b"\x09" * 310)
    base = {"kind": "payload", "platform": "PS5", "asset": "installer", "shape": "elf", "ours": False, "port": 0,
            "have": True, "repo": "itsPLK/ps5-webkit-autoloader", "title": "WebKit autoloader installer",
            "identified_by": "content", "curated_key": "webkit-autoloader-installer"}
    wk_old = dict(base, id="webkit-autoloader-installer", file=os.path.basename(old), size=os.path.getsize(old),
                  version="v0.8.4", version_from="file", sha256=P.sha256(old),
                  path="Payloads/PS5/webkit autoloader installer/" + os.path.basename(old))
    wk_rel = dict(base, id="webkit-autoloader-installer-8736bec", file=os.path.basename(rel), size=os.path.getsize(rel),
                  version="v0.9.1-pre-8736bec", version_from="file", sha256=P.sha256(rel),
                  path="Payloads/PS5/webkit autoloader installer/" + os.path.basename(rel))
    return old, rel, wk_old, wk_rel


def _p1_fetch_lane(item, then_items, now_items, paths, kv=None):
    """THE BODY THE FETCH LANE REALLY MAKES (REWRITTEN 4.0.4): an Update row queued with the delivery a pressing
    _pl_deliver_press queues (its `then` body), run by the queue's own _run_fetch. The real _payloads_update answers it from
    the folder as it was (`then_items`): this PC holds the release, so nothing comes down, and the answer names it - its
    tag, proven, and the sha256 of the copy it found (_pl_copy_answer) - which _run_fetch puts into the delivery. That
    delivery goes through the real deliver route against the folder as it is by that console's turn (`now_items`).
    (the delivery's body, the apply's query, the delivery's answer, the log). The checks before this called the deliver
    route with a tag and a sha256 of their own choosing, a body this lane never makes: the download's sha256 and the
    delivery's copy come from the same lookup, so they differ only where the folder changed between the two."""
    srv = make_server()
    ANSWERS.clear()
    ANSWERS["10.250.0.5"] = api2_answer("PS5", "cid5", {"live_asked": ["webkit-autoloader-installer"]})
    calls, sent, answers = [], [], []

    def fake_json(ip, path, post=False, timeout=8):
        calls.append(path)
        if path.startswith("/api/payloads/apply"):
            return 200, {"ok": True, "staged": "/data/pldmgr/payloads/local/webkit-autoloader-installer/x.elf",
                         "restart": "skipped", "running": False,
                         "steps": [{"k": "note", "state": "done"}, {"k": "stage", "state": "done"}]}
        return 404, None

    def peer(p, action, body, timeout=900):
        sent.append(dict(body))
        stub(P, "live_catalog", catalogue(now_items))          # (the folder by that console's turn)
        answers.append(_doc(S._DetachedHandler(srv)._payloads_deliver(dict(body))))
        return answers[-1]
    S.queue_fetch(srv, dict(item), "update", {"deliver": 1, "console": "ps5"}, targets=["ps5"], then=[
        {"what": "deliver", "body": {"id": item["id"], "platform": "PS5", "console": "ps5", "confirm": 1, "force": 0,
                                     "downgrade": 0, "restart": "auto", "mode": "update", "from": "updates", "had": True}}])
    t = srv.queue.tasks["job-1"]
    rel = {"tag": item["version"], "lane": "github", "url": "", "assets": [
        {"name": item["file"], "size": item["size"], "digest": "sha256:" + item["sha256"], "url": ""}]}
    stub(P, "console_state", fake_console_state)
    stub(P, "console_json", fake_json)
    stub(P, "console_record", lambda *a, **k: True)
    stub(P, "live_catalog", catalogue(then_items))
    stub(P, "local_path", lambda cfg, it: paths.get(str(it.get("sha256") or "")))
    stub(P, "known_versions", lambda root=None: dict(kv or {}))
    stub(P, "upstream_lanes", lambda i, force=False, token="", max_age=0: (dict(rel), []))
    stub(P, "pick_asset", lambda r, i, **k: r["assets"][0])
    stub(P, "fetch_file", lambda *a, **k: (False, 0, {"code": "unreachable", "sentence": "no network here"}))
    stub(P, "ask_peer", peer)
    stub(S._DetachedHandler, "_pl_reregister", lambda self: None)
    out = io.StringIO()
    saved = sys.stdout
    try:
        sys.stdout = out
        srv.queue._run_fetch(t)
    finally:
        sys.stdout = saved
        unstub()
    ap = [c for c in calls if c.startswith("/api/payloads/apply")]
    return (sent[0] if sent else {}), (ap[0] if ap else ""), (answers[0] if answers else {}), out.getvalue()


def t_p1_tag_goes_with_its_bytes():
    old, rel, wk_old, wk_rel = _p1_files()
    osha, rsha = wk_old["sha256"], wk_rel["sha256"]
    paths = {osha: old, rsha: rel}
    tag = "v0.9.1-pre-8736bec"
    # THE UPDATE WAS FOR THE RELEASE, which this PC held under the item's id when the row's download step ran
    item = dict(wk_rel, id="webkit-autoloader-installer")
    body, q, d, log = _p1_fetch_lane(item, [item], [item], paths)
    ok(body.get("tag") == tag and body.get("sha") == rsha and ("sha=" + rsha) in q and ("tag=" + tag) in q
       and "the press is" not in log,
       "P1: a press whose bytes are the file's goes as it came (control) - the fetch lane's delivery carries the "
       "download's tag and sha256", (body, q, log[-300:]))
    # ...BY THAT CONSOLE'S TURN THE FOLDER CHANGED: the release is a row of its own (as in 4.0.1), and the item's id finds
    # the v0.8.4 copy
    body, q, d, log = _p1_fetch_lane(item, [item], [wk_old, wk_rel], paths)
    ok(body.get("sha") == rsha and ("sha=" + rsha) in q and ("tag=" + tag) in q and ("sha=" + osha) not in q,
       "P1: a press for the release's bytes delivers the live row that IS those bytes, under its tag - never the "
       "v0.8.4 file it found by id", (body, q, log[-300:]))
    ok(d.get("ok") is True and "the press is for that row's copy - %s (%s), %s here" % (tag, rsha[:12], os.path.basename(rel))
       in log and "the build for this console's firmware is" not in log,
       "P1: ...and the log says which file went, and why", log[-300:])
    # ...and nothing this PC holds by then is the release: the press's tag and sha256 do not go with the v0.8.4 bytes
    body, q, d, log = _p1_fetch_lane(item, [item], [wk_old], paths)
    ok(body.get("sha") == rsha and ("sha=" + osha) in q and ("tag=" + tag) not in q and "tag=v0.8.4" in q
       and d.get("ok") is True,
       "P1: with no copy of those bytes here, v0.8.4's file goes named as this PC names it (v0.8.4) - never under the "
       "release's tag", (body, q, log[-300:]))
    ok("the press is for other bytes" in log and rsha[:12] in log and osha[:12] in log,
       "P1: ...and the log names both shas", log[-400:])
    # another project's row with those very bytes is never what a press for this one sends
    other = dict(wk_rel, id="somebody-else", repo="other/project", curated_key="other")
    body, q, d, log = _p1_fetch_lane(item, [item], [wk_old, other], paths)
    ok(body.get("sha") == rsha and ("sha=" + osha) in q and ("tag=" + tag) not in q,
       "P1: ...nor is another project's row of the same bytes delivered in its place", (body, q))


def t_p1_deploy_backstop():
    """deploy_payload, whoever calls it: a tag that names another release than the one known-versions proves these very bytes
    to be (of the item's own project) is replaced by the proven one, and the log says so."""
    old, rel, wk_old, wk_rel = _p1_files()
    osha = wk_old["sha256"]
    srv = make_server()
    b5 = srv.fleet.bridges["ps5"]
    cst = P.parse_console_doc(api2_answer("PS5", "cid5", {}))
    kv = {osha: {"version": "v0.8.4", "from": "itsPLK/ps5-webkit-autoloader",
                 "asset": "webkit-autoloader-installer_v0.8.4.elf"}}

    def run(item, tag, table):
        calls, logs = [], []
        stub(P, "console_json", lambda ip, path, post=False, timeout=8: (
            calls.append(path) or (200, {"ok": True, "staged": "/x", "restart": "skipped",
                                         "steps": [{"k": "note", "state": "done"}]})))
        stub(P, "known_versions", lambda root=None: dict(table))
        try:
            r = P.deploy_payload(b5, CFG, dict(item), cst, tag=tag, host="TEST-PC", src=old,
                                 stem="webkit-autoloader-installer", log=logs.append)
        finally:
            unstub()
        ap = [c for c in calls if c.startswith("/api/payloads/apply")]
        return r, (ap[0] if ap else ""), "\n".join(logs)
    r, q, log = run(wk_old, "v0.9.1-pre-8736bec", kv)
    ok(r.get("ok") and "tag=v0.8.4" in q and "tag=v0.9.1-pre" not in q and "is v0.8.4 by its sha256" in log,
       "P1 backstop: v0.8.4's bytes sent under the release's tag go as v0.8.4 - known-versions names them", (q, log))
    r, q, log = run(wk_old, "0.8.4", kv)
    ok("tag=0.8.4" in q and "by its sha256" not in log,
       "P1 backstop: ...a tag that spells that release another way goes as it came", (q, log))
    r, q, log = run(dict(wk_old, repo="other/project"), "v0.9.1-pre-8736bec", kv)
    ok("tag=v0.9.1-pre-8736bec" in q, "P1 backstop: ...another project's record of those bytes names nothing here", q)
    r, q, log = run(wk_old, "v0.9.1-pre-8736bec", {})
    ok("tag=v0.9.1-pre-8736bec" in q, "P1 backstop: ...nor do bytes nobody has proven (control)", q)
    r, q, log = run(wk_old, "", kv)
    ok(r.get("ok") and "tag=" not in q,
       "P1 backstop: ...and no tag stays no tag (a family's copy goes unnamed on purpose)", q)
    # ONLY A NAME THAT RANKS AGAINST THE TAG CONTRADICTS IT (4.0.4), as both consoles' C1 has it: known-versions
    # names ViceTuner's v1.11 file "latest" - its project's own tag for those bytes - and a press that calls them v1.11 is right
    r, q, log = run(wk_old, "v1.11", {osha: dict(kv[osha], version="latest")})
    ok(r.get("ok") and "tag=v1.11&" in q + "&" and "by its sha256" not in log,
       "P1 backstop: ...a name with no number in it (known-versions' \"latest\") contradicts no numbered tag - v1.11 goes "
       "as it came", (q, log))
    # ...BUT A TAG WITH NO NUMBER GIVES WAY TO A NAME WITH ONE (4.0.4, the other way round): "latest" or "nightly"
    # sent as it came is a word nothing ranks against, where known-versions has the version of those very bytes
    r, q, log = run(wk_old, "latest", {osha: dict(kv[osha], version="v2.4.4")})
    ok(r.get("ok") and "tag=v2.4.4&" in q + "&" and "tag=latest" not in q and "is v2.4.4 by its sha256, not latest" in log,
       "P1 backstop: ...while a tag with no number in it (\"latest\") gives way to a numbered name - those bytes go as "
       "v2.4.4", (q, log))
    r, q, log = run(wk_old, "nightly", {osha: dict(kv[osha], version="nightly-2026-12-04")})
    ok(r.get("ok") and "tag=nightly-2026-12-04&" in q + "&" and "is nightly-2026-12-04 by its sha256, not nightly" in log,
       "P1 backstop: ...and \"nightly\" over bytes known-versions calls nightly-2026-12-04 goes as nightly-2026-12-04",
       (q, log))
    r, q, log = run(wk_old, "v1.0", {osha: dict(kv[osha], version="v1.2")})
    ok(r.get("ok") and "tag=v1.2&" in q + "&" and "is v1.2 by its sha256, not v1.0" in log,
       "P1 backstop: ...and a numbered tag another numbered name ranks against gives way as ever - v1.0 over v1.2's "
       "bytes goes as v1.2 (control)", (q, log))
    r, q, log = run(wk_old, "latest", {osha: dict(kv[osha], version="nightly")})
    ok(r.get("ok") and "tag=latest&" in q + "&" and "by its sha256" not in log,
       "P1 backstop: ...while a name with no number replaces no tag at all - \"latest\" over bytes known-versions calls "
       "\"nightly\" goes as it came (two words the version rule cannot rank)", (q, log))


def main():
    for fn in _asked((t_p1_tag_goes_with_its_bytes, t_p1_deploy_backstop, t_row_says_what_became_of_it, t_ours_release, t_one_pm_name, t_replace_asks_the_file, t_archive_being_opened, t_older_archive_asks, t_row_state_follows, t_day_named_build, t_deliver_payload_apply, t_ps4_own_copy_c6, t_ours_ps4_by_name,
               t_resolve_and_install_target,
               t_child_facts_written,
               t_add_or_join,
               t_run_fetch_cancel_and_retry, t_step0_no_place_no_partners, t_reinstall_rows,
               t_install_reinstall_is_narrow, t_list_a6, t_queue_mirror, t_release_route,
               t_walk_back_and_marker,
               t_download_steps_and_extras, t_jailbreak_press, t_jailbreak_delivery_never_starts,
               t_row_states_and_retry,
               t_helper_delivery, t_pc_busy, t_csig_held_while_naming, t_downgrade_guards,
               t_run_and_send, t_restart_press, t_signals_e3, t_teach, t_teach_shared_stem, t_family_tag,
               t_rest_of_the_question, t_restart_of_a_staged_one, t_never_beside_what_runs, t_sweep_max_age,
               t_note_carries_eboot, t_deploy_skips_named_bytes, t_console_state_sig,
               t_never_answered_is_cached, t_updates_pending_uses_pc_busy,
               t_silent_console_old_keys, t_ours_staged_how, t_press_ids,
               t_pc_ahead_behind_shape, t_restart_left_out_is_a_step,
               t_record_step_at_the_verdict,
               t_pending_row_kept, t_restart_failure_says_why, t_download_step_sentence,
               t_get_own_numbers_not_kept,
               t_second_press_joins, t_folder_space_real, t_data_files_step,
               t_copy_answer_rename, t_partners_on_deliver, t_needs_in_row,
               t_verdict_refreshes, t_two_roots_parse, t_record_steps_per_item,
               t_download_counts_bytes, t_mirror_refresh_and_outcome,
               t_mirror_miss_and_single_flight, t_bundled_get_delivers,
               t_joined_row_reads_an_early_verdict, t_mirror_says_the_consoles_error,
               t_reason_code_is_never_a_sentence, t_send_restart_code_is_not_said,
               t_writers_name_an_unmarked_copy,
               t_update_downgrade_row, t_same_appver_retry, t_project_identity_press,
               t_project_identity_deliver, t_updates_other_project,
               t_retired_press, t_retired_update, t_one_name, t_whose_is_loaded, t_unnamed_kstuff,
               t_once_per_boot, t_add_retired,
               t_o2_tile_family, t_d2_one_rule, t_o1_family_load_refused, t_tile_jailbreak_ask,
               t_c02_own_files, t_c02_children, t_c02_guard_writers, t_c02_console_alone,
               t_c02_copy_root, t_o3_test_mode_alone, t_r6_voice, t_c02_boot_lines,
               t_defer_restart, t_press_waits_too, t_run_once, t_pldmgr_update, t_ours_send_is_the_tiles, t_ours_handover,
               t_row_carries_ready_and_waits, t_pending_table, t_pending_restart_and_watch,
               t_press_to_page, t_two_consoles_said, t_waiting_row, t_update_joins_get, t_restart_never_cuts,
               t_update_puts_nothing_new, t_update_absent_proven, t_final_answer_always,
               t_restart_waits_for_requests, t_own_payload_again, t_ready_running_hen, t_watch_waits_for_the_act, t_pending_of_what_is_gone,
               t_page_one_at_a_time, t_note_asks_first, t_archive_beside_older, t_add_bin_name, t_families_once,
               t_home_names,
               t_pack_lane, t_conflicts,
               t_load_refusals, t_update_rows_400, t_republished_is_delivered,
               t_data_files_of_a_payload, t_rarch_cores, t_log_lines, t_restart_sentences,
               t_ready_words, t_origin_names, t_add_sentences, t_name_order, t_press_means_the_tile,
               t_jailbreak_note, t_h24_leonida, t_add_two_markers,
               t_release_route_stable,
               t_fw_older_shop, t_fw_send, t_fw_deliver, t_fw_press_bytes_first, t_fw_get, t_fw_update, t_fw_teach, t_fw_tile,
               t_fw_health_seen, t_fw_unchanged, t_fw_tile_run,
               t_fw403_list, t_fw403_upto, t_fw403_learn, t_fw403_now_kept, t_fw403_sweep_ages)):
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            ok(False, "%s ran" % fn.__name__, repr(e))
        finally:
            unstub()
    print("test_pl_deliver: %s (%d checks)" % ("FAIL" if fails else "OK", n[0]))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
