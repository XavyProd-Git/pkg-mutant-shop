#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 4.0.0, CONTRACT D2 (project identity) - each perturbed once on a copy of server_ps4.c (--src):
# PERTURBED: p4_identity_check's project comparison removed (a proven slot always passes) -> api2 "apply of lite over GoldHEN's NG copy", "a lite release over GoldHEN's NG copy", "Run of lite 1.11 beside NG 1.00", "a phone's lite over NG's copy", "p4_publish_keep_ran (the download job, Run, the boot) refuses", "a url that names no project"
# PERTURBED: the choke point's family block in p4_publish_keep_ran_locked skipped -> api2 "apply of lite over GoldHEN's NG copy", "a GoldHEN copy nobody can name: 409 slot-unproven", "a phone's lite over NG's copy", "p4_publish_keep_ran ... refuses", "a url that names no project"
# PERTURBED: the download job's check before downloading (p4_dlj_refused_before) skipped -> api2 "a lite release over GoldHEN's NG copy: the job ends skipped", "...over a copy nobody can name: skipped (slot-unproven)"
# PERTURBED: Run's project check before ranking skipped (O1) -> api2 "...nor beside an NG copy no version names", "...a GoldHEN copy nobody can name: nothing started either"
# PERTURBED: payloads_place honours replace_other on an unmarked POST -> upload "...the same parameter on an UNMARKED POST is ignored"
# PERTURBED: p4_apply_route honours replace_other without the mark -> api2 "replace_other=1 on a request that is not marked: ignored, still 409 (R14)"
# PERTURBED: post_dispatch hands place a mark it did not read (1) -> route check "post_dispatch does not hand POST /api/payloads/place its X-PMS-Request"
# PERTURBED: the overlap between two reads of the marker scan removed -> api2 "a marker cut by the first 64 KB read is still found"
# PERTURBED: the 16 MiB cap of the marker scan removed -> api2 "...one past 16 MiB is unproven by its bytes"
# PERTURBED: PAYLOAD_KNOWN's `from` not asked first -> api2 "a family copy is named by its sha's PAYLOAD_KNOWN `from` first", "a stem that is no family: PAYLOAD_KNOWN's `from`, nothing read"
# PERTURBED: "exactly one marker" made "the first marker found" -> api2 "BOTH projects' markers: unproven", "a copy carrying both markers is one nobody can name"
# PERTURBED: have[]'s `from` key renamed -> JSON "every have[], gh[] and ran[] entry carries `from`", "a family stem: our copy names lite"
# PERTURBED: pb_keep_one stops filling file_from/bundle_from/slot_from -> api2 "boot: NG in our folder beside the lite bundle is kept (other-project)", "...even named OLDER than the bundle", "a family file whose project cannot be proven is kept"
# PERTURBED: the download job's refusal at the choke point read as a failure -> api2 "a url that names no project: ... the job ends `downloaded`", "...its stage step skipped, in words", "...and over a copy nobody can name: `downloaded`"
# PERTURBED: p4_publish_keep_ran passes P4_PUB_REPLACE_OTHER through -> api2 "p4_publish_keep_ran (the download job, Run, the boot) refuses another project's copy even when a caller passes P4_PUB_REPLACE_OTHER"
# PERTURBED: p4_url_project matches a repo by its prefix -> api2 "...a repo whose name only starts like one names none"
# PERTURBED: the #ifdef PAYLOAD_PROJECTS_COUNT guard around PAYLOAD_KNOWN's `from` removed -> "the api:2 program does not compile against a 3.99.5 payload_versions.h"
# PERTURBED: a GET route (engine/fetch) mentions replace_other (positive control of the text gate) -> route check "a GET route reads replace_other"
# PERTURBED: p4_send_kept's 409 key "other" renamed -> upload "another project's copy: 409 slot-other-project naming it"; api2 "apply of lite over GoldHEN's NG copy: 409 slot-other-project naming NG", "bytes nobody can name over lite's known copy"
# PERTURBED: apply's refusal answered as a 500 stage_failed -> api2 "apply of lite over GoldHEN's NG copy: 409 slot-other-project", "a GoldHEN copy nobody can name: 409 slot-unproven"
# PERTURBED: place's refusal answered as a 500 stage_failed -> upload "another project's copy: 409 slot-other-project naming it", "a copy nobody can name: 409 slot-unproven"
# 4.0.0 - each on a copy (--src, or --ps5 for the PS5's server.c):
# PERTURBED: a refused Run sends GoldHEN's copy as it is again (the "kept and sent") -> api2 "Run of lite 1.11 beside NG 1.00 ... NOTHING is started", "...nor beside an NG copy no version names", "...a GoldHEN copy nobody can name: nothing started either", "...but when GoldHEN's copy becomes NG's between the check and the stage"
# PERTURBED: Run ignores the choke point's refusal of its own stage (the race sends PB_DIR's copy) -> api2 "...but when GoldHEN's copy becomes NG's between the check and the stage"
# PERTURBED: Run's refusal answered as a bare {"ok":false} -> api2 "Run of lite 1.11 beside NG 1.00 ... NOTHING is started", "...nor beside an NG copy", "...a GoldHEN copy nobody can name: nothing started either", "...but when GoldHEN's copy becomes NG's"
# PERTURBED: the marker scan's overlap one byte short (ov = maxl - 2) -> api2 "...even when only its last byte is in the second read"
# PERTURBED: p4_identity_check's same-bytes pass removed -> api2 "the very bytes already there, even unproven ones"
# PERTURBED: the pre-check before downloading limited to pm= (apply=1 with no pm= unchecked) -> api2 "...so a lite release with apply=1 and no pm= over GoldHEN's NG copy is refused before a byte is fetched"
# PERTURBED: the pre-check widened to any .elf with no pm=, apply or not -> api2 "...while apply=0 with no pm= (a file the job never stages) is not refused"
# PERTURBED: the job no longer names GoldHEN's copy after the file on apply=1 with no pm= -> api2 "apply=1 with no pm=: the job stages its .elf into GoldHEN's copy of its own name"
# PERTURBED: the download backstop ends `skipped` again -> api2 "a url that names no project: ... the job ends `downloaded`", "...and over a copy nobody can name: `downloaded`, why slot-unproven"
# PERTURBED: the download backstop's word not put in `why` (a restart asked for says ps4-cannot-stop) -> api2 "a url that names no project: ... the job ends `downloaded`", "...and over a copy nobody can name: `downloaded`, why slot-unproven"
# PERTURBED: the PS5's backstop job starts from outcome "skipped" (--ps5) -> "the PS5's backstop job does not start from outcome \"downloaded\""
# PERTURBED: the PS5's backstop sets outcome "skipped" beside its why (--ps5) -> "the PS5's backstop does not put the refusal's word in `why`"
# PERTURBED: p4_publish_keep_ran(_held) passes P4_PUB_REPLACE_OTHER through (re-run: the mask moved into _held) -> api2 "p4_publish_keep_ran (the download job, Run, the boot) refuses another project's copy even when a caller passes P4_PUB_REPLACE_OTHER"
# 4.0.0 - each on a copy (--src):
# PERTURBED: p4_mem_has back outside #ifdef PAYLOAD_PROJECTS_COUNT (`#if 1`) -> "against a 3.99.5 payload_versions.h the api:2 program gives warning(s) the 4.0.0 shape does not ... 'p4_mem_has' defined but not used"
# PERTURBED: p4_send_kept's out-of-memory body always slot-unproven (the code) -> upload "out of memory, a phone's place over another project's copy still answers 409 slot-other-project", "...apply's 409 with its steps, out of memory: slot-other-project"
# PERTURBED: p4_send_kept's out-of-memory body always slot-other-project -> upload "...and a copy nobody can name, out of memory: slot-unproven"
# 4.0.0 (CONTRACT A9, B4, B6, E5) - each perturbed once on a copy (--src, or --cheat for cheat_core.h); 36 of 36 went red:
# PERTURBED: p4_stem no longer strips .bin -> guards "onefamily.bin -> onefamily" (and the other .bin stems and fixpoints)
# PERTURBED: payloads_place's ELF gate removed -> upload "e_type 0xFE18 (an SCE module): 400 elf_not_payload, the plugin sentence's key, nothing placed"
# PERTURBED: payloads_place starts a raw .bin without the known-sha rule -> upload "a raw .bin nothing can name, run=1: placed, NOT started - 409 unknown-raw-payload, the loader never reached"
# PERTURBED: payloads_place asks the known-sha rule of an ELF under .bin too -> upload "an ELF payload under a .bin name, run=1: the ELF gate passed it and the raw rule is not asked"
# PERTURBED: p4_raw_bin_known ignores PAYLOAD_KNOWN -> api2 "Run: a raw .bin whose sha PAYLOAD_KNOWN names is handed to the loader"
# PERTURBED: p4_raw_bin_known takes a note by anyone -> api2 "...but a note by=phone is no catalogued delivery: refused"
# PERTURBED: p4_raw_bin_known takes a note naming other bytes -> api2 "...nor a note that names other bytes: refused"
# PERTURBED: p4_raw_bin_known takes a note with no tag -> api2 "...nor a note with no release tag: refused"
# PERTURBED: p4_run_vet runs any raw .bin under 8 MiB -> api2 "Run: a raw .bin nothing can name - 409 unknown-raw-payload, nothing sent, nothing published"
# PERTURBED: p4_run_vet drops the 8 MiB rule -> api2 "Run: a raw .bin of 9 MiB is no payload - 409 not_an_elf, nothing sent"
# PERTURBED: p4_run_vet lets a plugin through -> api2 "Run: an SCE module (e_type 0xFE18) - 409 elf_not_payload with the plugin sentence, nothing sent"
# PERTURBED: p4_load_send's vet of PB_DIR's copy removed -> api2 "Run: an ELF for another machine (e_machine 0xB7) - 409 elf_wrong_arch, nothing sent"
# PERTURBED: p4_load_send sends GoldHEN's copy unvetted -> api2 "Run: when GoldHEN's copy is no payload, PB_DIR's vetted copy is what starts - never the plugin"
# PERTURBED: p4_pb_listed back to .elf only -> api2 "Run: an ELF payload named .bin in our folder is found by its stem and handed to the loader"
# PERTURBED: the A2 signature's PB_DIR set back to .elf only -> api2 "a changed .bin in our folder moves the A2 signature"
# PERTURBED: have[] back to .elf only -> api2 "have[] lists a .bin in our folder (what Run would start)"
# PERTURBED: p4_publish_payload takes raw bytes under an .elf name -> api2 "...never under an .elf name: raw bytes the menu would call an ELF"
# PERTURBED: p4_publish_payload's gate back to the \x7fELF magic alone -> api2 "...a plugin is never published"
# PERTURBED: gh_slot_name puts a .bin on the .elf primary -> api2 "...and a .bin keeps its own name even when an .elf of its stem is there"
# PERTURBED: Run's last PB_DIR scan back to .elf only -> route check "/api/payloads/load's two PB_DIR scans do not both take a .bin (E5, p4_pb_listed)"
# PERTURBED: the USB facts memo never answers -> usb "...and reads no package header again - facts are memoised per (path, size, mtime)"
# PERTURBED: the USB facts memo ignores the mtime -> usb "a package whose mtime moved is read again - and only that one"
# PERTURBED: the lister's pms_pkg_facts branch removed (PS5 packages skipped again) -> usb "every package on the sticks is listed, nothing else"
# PERTURBED: the library builder's PS5 row branch removed (a PS5 package as a PS4 card) -> usb "DIGGING_GAME.pkg: never offered for Install on a PS4 - installable:false, no install_key anywhere"
# PERTURBED: a PS5 package's kind not from its header -> usb "ps5_dlc.pkg: platform PS5, PPSA30552, dlc - from its header"
# PERTURBED: a PS5 package's title id from its name even when the header reads -> usb "DIGGING_GAME.pkg: platform PS5, PPSA30553, base - from its header"
# PERTURBED: a PS4 row given one more key -> usb "every PS4 row is exactly 3.99.5's - key for key, value for value"
# PERTURBED: p4_fs_name keeps a name that is not a plain lower-case word -> devices "a name that is not a plain lower-case word is no name"
# PERTURBED: send_devices drops "fs" from a slot with nothing mounted -> devices "every device carries \"fs\""
# PERTURBED: the rescan does not start the count afresh before its intake (the steps are p4_cheat_rescan's) -> cheats "eight are not cheat files and are counted ... never ... what an earlier intake saw"
# PERTURBED: the rescan reads the count before its intake (p4_cheat_rescan) -> cheats "eight are not cheat files and are counted"
# PERTURBED: the rescan answers without not_cheat -> route check "/api/cheat/rescan does not answer not_cheat - the intake's count started before this intake and read after it (B4)"
# PERTURBED: pms_ftype.h included after cheat_core.h -> route check "shared/pms_ftype.h is not included before cheat_core.h"
# PERTURBED: (cheat_core.h copy) the sniff's JSON branch asks a stricter rule -> cheats "...and what the sniff does not file today is never JSON"
# PERTURBED: (cheat_core.h copy) the sniff takes every brace for a cheat again -> cheats "a param.json, a meta.json and a GAMES.json are left where they were - never filed as cheats"
# PERTURBED: (cheat_core.h copy) the intake counts no declined file -> cheats "eight are not cheat files and are counted"
# 4.0.0 - each perturbed once on a copy (--src); 27 of 27 went red:
# PERTURBED: F4 - a PS5 package's header title id taken as written (usb_tid_ok not asked) -> usb "NUMID-PPSA30571.pkg: platform PS5, PPSA30571, base - from its file name ..."
# PERTURBED: O5 - a PS5 package with no id in its header or its name listed again -> usb "every package on the sticks is listed, nothing else"
# PERTURBED: a PS4 package found when the list is full no longer takes a PS5 row's place -> usb "205 PS5 packages on the first stick never cost the PS4 package on the second its row"
# PERTURBED: the PS5 rows not brought down behind the PS4 ones -> usb "every package on the sticks is listed, nothing else"
# PERTURBED: the PS5 row's own char et[40] back in build_library_json_locked -> "build_library_json_locked's frame grew from 3.99.5's 5392 to 5440 bytes at -O0" (gcc with -fstack-reuse=none; with gcc's slot sharing it stayed green, so the gate turns it off)
# PERTURBED: apply's step 1 back to the \x7fELF magic alone -> api2 "apply of a plugin (e_type 0xFE18): 400 elf_not_payload ... BEFORE anything is written"
# PERTURBED: the job's note says by=console for any raw .bin again -> api2 "an unknown raw .bin the job fetched from a url no catalogue row names: placed and noted ... nobody's word"
# PERTURBED: p4_bin_catalogued takes any url for a catalogued name -> api2 "...the same bytes from another repo, a repo that only starts like it, or its repo through /../, %2e or an @"
# PERTURBED: p4_url_repo without its guard against "/.", "%", a backslash and "@" -> the same api2 check
# PERTURBED: WITHOUT the table, p4_bin_catalogued answers yes (J order 8) -> guards "p4_bin_catalogued: never - not even for a url of a repo the catalogue names"
# PERTURBED: payloads_place no longer lands a catalogued .bin under its file_as -> upload "a phone's rawcat_v2.0_release_2026-11-05.bin is placed as rawcat.bin"
# PERTURBED: p4_file_as never maps a name -> api2 "rawcat_v2.0_release_2026-11-05.bin lands as rawcat.bin (its row's file_as)"
# PERTURBED: engine/fetch's name= no longer through p4_file_as -> route check "engine/fetch does not land its name and its GoldHEN copy under the catalogue's file_as"
# PERTURBED: Run sends its copy by name again, unchecked at the send (gh_send_payload(post)) -> api2 "Run: a payload checked, then replaced by a plugin before the send ... refused"
# PERTURBED: the place's start sends a file it did not check (gh_send_payload_fd(open(dst))) -> upload "an .elf placed, then replaced by a plugin before it is started ... refused (placed:true)"
# PERTURBED: the boot's intake outside g_cheat_intake_lock -> cheats "a boot intake started while a rescan's intake runs waits for it: the rescan counts its own eight files"
# PERTURBED: the rescan outside g_cheat_intake_lock -> the same cheats check
# PERTURBED: the boot calls cheat_intake_all itself again -> route check "an intake runs outside g_cheat_intake_lock ... (3 calls)"
# PERTURBED: the download job's check before a .bin download asks the .elf slot (gh_primary_name) -> api2 "a lite kfam.bin beside NG's kfam.elf: checked against its own slot (kfam.bin) before the download, not refused"
# PERTURBED: the download job's staged report names the .elf slot (gh_primary_name) -> the same api2 check ("...staged as kfam.bin and reported so")
# PERTURBED: Run's 8 MiB rule takes 8 MiB itself (>) -> api2 "Run: a raw .bin of exactly 8 MiB is not under 8 MiB - 409 not_an_elf"
# PERTURBED: the publish's 8 MiB rule takes 8 MiB itself (<=) -> api2 "the publish: a raw .bin of exactly 8 MiB is never published, one byte less is"
# PERTURBED: the place's 8 MiB rule takes 8 MiB itself (<=) -> upload "a raw .bin of exactly 8 MiB is not under 8 MiB: not_an_elf, nothing placed"
# PERTURBED: the USB facts memo ignores the size -> usb "a package whose size changed and whose mtime did not is read again - and only that one"
# PERTURBED: a place that started a known raw .bin writes no ran record -> upload "a known raw .bin a place started: its ran record (by=place) names the sha of the very bytes that went"
# PERTURBED: Run of a file that is gone answers 200 -> api2 "Run of a bundled payload whose file is not in our folder: 404 no_such_file, nothing sent"
# PERTURBED: Run's first PB_DIR scan skips a .bin (the route text it is counted by kept) -> api2 "Run: a downloaded .bin with its note beats the bundled .elf of its stem"
# 4.0.0, the download lane - perturbed once on a copy (--src):
# PERTURBED: /api/engine/fetch's second look under the claiming lock removed (`if (g_dlj.active) {` after the write probe -> `if (0) {`) -> api2 "the download lane taken by another connection between the look and the claim ..."
# 4.0.0 - each perturbed once on a copy (--src); 10 of 10 went red:
# PERTURBED: p4_send_checked closes the checked fd and sends the path opened again -> upload "an .elf placed, then replaced by a plugin while its start holds it open ...", "...a raw .bin replaced the same way ..."; on api2 alone -> "Run: its copy replaced by a plugin while the send holds it open ...", "...a known raw .bin replaced by raw bytes nobody names while the send holds it ..."
# PERTURBED: p4_send_checked vets a second open of the name and sends the first -> api2 "Run: its copy replaced by a plugin while the send holds it open ...", "...a known raw .bin replaced by raw bytes nobody names ..."
# PERTURBED: the memo's table puts out its oldest row when full (the ring of 1c7a021) -> usb (memo of 250) "...and reads again only the packages the memo had no room for ...", "...and a third listing the same ..."
# PERTURBED: USB_FACTS_MAX back to the ring's 256 rows -> usb (300 packages) "...and reads again only the packages the memo had no room for ...", "the memo holds the packages the scan visited, up to USB_FACTS_MAX"
# PERTURBED: a PS5 package met with the list full is read whole (no PS4-reader-only path) -> usb "the first listing reads each package once - and a PS5 package met when no PS5 package can take a row any more is only asked whether it is a PS4 one ..."
# PERTURBED: a file the PS4 reader said no to is never read by the PS5 reader later -> usb "ten listed PS5 packages deleted: ten others take their rows ..."
# PERTURBED: that later read asks the PS4 reader again -> usb "...each of the ten read once, by the PS5 reader alone ..."
# PERTURBED: the scan's end does not sweep the memo -> usb "...and the memo lets go of the ten deleted files", "every stick taken out: no row, and the memo keeps nothing"
# PERTURBED: a memo hit is not marked as this scan's (the sweep drops it) -> usb "a package whose mtime moved is read again - and only that one"
# 4.0.0 (a ran record names the bytes the loader took) - each perturbed once on a copy (--src); 8 of 8 went red:
# PERTURBED: p4_load_send's ran record back to the early sha (ran_write(stem, early, ...)) -> api2 "Run: its copy replaced by ANOTHER PAYLOAD after Run first named it and before the send opened it ...", "...so the updates drawer (ran[] ...) names 2.0, the build that runs - never 1.0", "Run of GoldHEN's copy (slot-newer), replaced by another payload after Run first named it ...", "...the drawer and the answer both name 3.0"
# PERTURBED: p4_send_checked hands the streamed sha to nobody (gh_send_payload_fd(..., NULL)) -> api2 "Run: its copy replaced by ANOTHER PAYLOAD ..." (and "...and the ran record names what was really started", "Run: its copy replaced by a plugin while the send holds it open ..."); upload "an .elf placed, then replaced by ANOTHER PAYLOAD before its start opens it ...", "...and the place's answer names the same sha"
# PERTURBED: Run's answer keeps the version read for the earlier bytes (pb_version_of of the sent sha removed) -> api2 "...and Run's answer names 2.0 too", "...the drawer and the answer both name 3.0"
# PERTURBED: gh_send_payload_fd hashes its first chunk only -> loader "a payload sent whole: the sha handed back is the sha256 of exactly the bytes the loader took ...", "...which is the file's own sha256 (hashlib's)"
# PERTURBED: gh_send_payload_fd hands a sha back before it knows the send was whole -> loader "a send that is cut part-way hands back no sha ...", "...nor one whose file ends before its size", "...nor one the loader stopped taking"
# PERTURBED: payloads_place's start of an .elf keeps the place's sha (p4_send_checked handed NULL for an ELF) -> upload "an .elf placed, then replaced by ANOTHER PAYLOAD before its start opens it ...", "...and the place's answer names the same sha"
# PERTURBED: gh_send_payload_fd takes its sha by reading the file a second time after the send -> loader "...taken from the chunks as they were sent - no second read of the file"
# 4.0.0 - each perturbed once on a copy (--src); 10 of 10 went red:
# PERTURBED: p4_load_send records a send that did not go (`if (rc == 0 && rsha[0])` -> `if (rsha[0])`) -> api2 "Run of a known raw .bin when the loader is not listening: ok:false in the loader's words, and NO ran record ..."
# PERTURBED: the self-swap closes the file it checked and sends by name again, recording the sha it named (gh_send_payload(full), hex) -> api2 "C6: our newer ELF named 3.99.9, then an OLDER whole build (3.99.1) put at its name by rename ...", "...and its ran record (by=self) names the sha of the bytes the loader took", "...a write into it while the loader takes it ...", "...and the log says the file changed while it was handed over"
# PERTURBED: c6_thread's whole body by name ( p4_file_is_elf, stat, fp_hash_scan, gh_send_payload, ran_write of hex) -> api2 "C6: the version is read from the one file the swap opened ...", "C6: a plugin (an SCE module) under our name ...", "C6: our newer ELF named 3.99.9, then an OLDER whole build ...", "...and its ran record (by=self) ...", "...and when the file it holds is WRITTEN INTO while it waits ...", "...a write into it while the loader takes it ...", "...and the log says ..."
# PERTURBED: the swap's ran record names the sha it named before the wait (ran_write(..., hex, ...)) -> api2 "...a write into it while the loader takes it: the ran record names the sha of the bytes that went ..."
# PERTURBED: no check before the send that the bytes are still the ones checked (the fstat comparison made `if (0 && ...)`) -> api2 "...and when the file it holds is WRITTEN INTO while it waits, nothing is handed over this boot ..."
# PERTURBED: the version read by the NAME (fp_hash_scan(full, ...)) while the descriptor is sent -> api2 "C6: the version is read from the one file the swap opened - an older build (3.99.1) opened, and a newer one put at its name right then ..."
# PERTURBED: the swap's cache entry stamped with the name's stat (stat(full)) instead of the descriptor's fstat -> api2 "...and the sha cache it fills names the file it read, not the one at the name since ..."
# PERTURBED: no ELF gate on the descriptor (p4_vet_fd dropped from c6_thread) -> api2 "C6: a plugin (an SCE module) under our name, carrying a newer version, is never handed to the loader ..."
# PERTURBED: fp_hash_scan hands fp_hash_scan_fd give_way 0 -> worker check "fp_hash_scan no longer hands its give_way to fp_hash_scan_fd, the loop that gives way (A4)"
# PERTURBED: fp_hash_scan_fd's `if (give_way) usleep(1000);` removed -> worker check "fp_hash_scan_fd no longer gives way for 1 ms after a chunk (A4)"
# 4.0.2 (the firmware this PS4 says) - each perturbed once on a copy (--src, --only api2); 6 of 6 went red:
# PERTURBED: `#define P4_FW_SAID 1` removed from server_ps4.c -> route check "server_ps4.c does not include pms_fw.h and define P4_FW_SAID right after it, outside any #if and before p4_payloads_route"
# PERTURBED: /api/payloads without its "fw" (p4b_kv(&o, "fw", fwv) and its comma dropped) -> api2 "/api/payloads says the firmware this PS4 is on: fw \"13.52\""
# PERTURBED: /api/payloads without caps ({"fw":1} not written) -> api2 "...and caps is {\"fw\": 1} - nothing else"
# PERTURBED: /api/health without "fw" (the field and its value dropped) -> route check "/api/health says the firmware this PS4 is on (\"fw\", 4.0.2)"
# PERTURBED: /api/health's "unknown" dropped (pms_fw_str's "" said as it is) -> route check "...\"unknown\" when the kernel will not say, as the PS5 says it"
# PERTURBED: p4_fw() no longer reads the kernel's word (fw = 1352) -> route check "p4_fw() does not read the kernel's firmware word once through pms_fw_from_bcd"
# 4.0.4 (C1 and C2, the build's own table outranks a contradicting claim) - each perturbed once on a copy (--src, --only api2); 4 of 4 went red:
# PERTURBED: p4_claim_contradicted never contradicts -> api2 "C1: a journal line and a note that call PAYLOAD_KNOWN's 1.16-ng-stable bytes 1.16.2-ng give way to it", "...known_version_of...", "...the bundle's own row outranks one too", "C1: apply of...", "C1: ...and a PC that teaches...", "C1: a phone's place of..."
# PERTURBED: known_version_of keeps a contradicted journal line -> api2 "C1: ...and so does known_version_of, the boot keep's known_v"
# PERTURBED: p4_tag_for_bytes records the tag as it came -> api2 "C1: apply of 1.16-ng-stable's bytes under the tag 1.16.2-ng...", "C1: ...and a PC that teaches that name...", "C1: a phone's place of..."
# PERTURBED: pb_keep_one hands the shared rule no table_v -> api2 "C2: a note that calls the bundle's own bytes a newer release names nothing - rewritten by=boot as the table names them"
# 4.0.4 (only a name that ranks against the claim contradicts it) - on a copy (--src, --only api2), 4 red:
# PERTURBED: p4_claim_contradicted counts "cannot tell" again (`return ver_cmp(claim, tv) != 0;`) -> api2 "C1: a table name with no number in it ("latest") contradicts no note - v1.11 stands (vf note)", "C1: ...nor a journal line (vf journal)", "C1: ...nor in known_version_of, the boot keep's known_v", "C1: ...and a press that names those bytes v1.11 is recorded v1.11, not "latest"" (the control, the table's own word, stays green)
# 4.0.4 (a claim with no number gives way to a table name with one) - on a copy (--src, --only api2), 5 red:
# PERTURBED: p4_claim_contradicted symmetric again (`return c == 1 || c == -1;`, the previous rule) -> api2 "C1: a note "latest" over bytes the table calls v2.4.4 gives way...", "...and so does a journal line...", "...in known_version_of too...", "...and a press that names those bytes "latest" is recorded v2.4.4", "C1: "nightly" over bytes the table calls nightly-2026-12-04..." (the four checks quoted above and the v1.0-over-v1.2 control stay green)
"""Run the PS4 payload's Send guards - lifted out of server_ps4.c - on a PC.

WHAT IS UNDER TEST, and why each piece is worth a gate of its own:

  * fs_write_path_allowed() - where POST /api/fs/write may write. Until 3.99.4 it took ANY absolute
    path, and a phone can call it now: a typo in a folder box could replace /system_data files or
    the owner's plugin list without a word. A guard nobody runs is a guard that has quietly let one
    more root through, so the allowed AND the refused paths are both pinned here.
  * fs_drive_root() / fs_write_need() / fs_parse_len() - which drive a path is on (an empty /mnt/usbN
    is a folder on the system partition, so it must be asked whether it is mounted), how much room a
    write must leave - without ever wrapping negative - and a Content-Length read as a number or not
    at all.
  * p4_ports_parse() - the list /api/payloads?ports= turns into loopback probes. 9090 must never
    survive it, whatever the page sends: a bare connect there stops GoldHEN's loader listening.
  * ver_cmp() - the one version rule, from github_lane.h, which every PS4 comparison now uses (the
    ELF's own second copy, p4_vcmp, is gone): the 39 real (have, tag) pairs from the 3.99.4 notes,
    the contract's cases and the tile versions the ELF compares. The expected answers are the
    reference implementation's (vercmp.js), copied here so this test needs nothing but a compiler.
  * accepts_gzip(), hdr_find(), p4_note_text() - the small parsers the gzip lane, the upload
    header (a header name counts only at the start of a line) and the two-line taken notes need.
  * extract_web() + serve_static() (second program) - an unchanged file keeps its mtime and so its
    ETag, gzip goes only to a client that takes it and only from a copy at least as new as the page,
    a page rewritten under an unchanged gzip row takes its gzip copy along, a page KEPT whose copy
    fell behind it (or lost it) gets the copy back while the page itself is not touched, a gzip copy
    that fails half way down is removed rather than served, its ETag is the plain one plus "-gz",
    Vary is sent, config.js is never served compressed, and a rebuilt page loses a gzip copy the new
    build does not carry.
  * fs_recv_write() + fs_send_check() + fs_send_stat() (third program) - the upload itself, through
    stand-in sockets and a temporary folder standing in for the console's /: every refusal before
    anything is made, in THE PS5'S ORDER and with the PS5's codes (a bad length before the path, a
    missing one after it, the offset - digits, at most 1 PiB, and for a check at most the size -
    before the disk), the query's byte counts read as the PS5 reads them, the Content-Length clamp,
    offset absent / empty / 0 starting a new .part, offset/resume, at least 256 KB per write, a write
    whose .part cannot be created or renamed still letting go of the file (no later try is told
    busy), /api/fs/check answering exactly what fs/write would refuse while creating nothing, and THE
    RESUME RACE - two connections writing the same file on real threads, the stale one holding bytes
    it flushes late - with the one-writer list on (it is ended first, and the newer try learns the
    true size; or it will not go and the newer try is told busy) and off (positioned writes alone
    keep the file whole: once with no rename, so Windows runs it too, and once across the rename),
    and on POSIX the same race on REAL socketpairs with the kernel's own shutdown(), which is the
    property the whole fix rests on. Then payloads_place's 64 MiB cap and pb_deploy_all's keep rule
    (keep a taken payload only when ver_cmp says it is NEWER).
  * the ROUTES in front of those (third program, 3.99.4), lifted too, so a check is asked the way
    the console is asked: fs_route (/api/fs/check before the ?path= test, so its own order holds;
    400 path_too_long for a path too long to read whole, never a shorter one), fs_check_route (a
    check from a script may end a stale try; one a browser loaded as an <img>, a script or a page,
    or one with no request text at all, only answers - busy while the file is written, at once, and
    the upload is left alone), fs_write_route (a header that never ends is 431 header_incomplete,
    the PS5's answer), the one-writer list's TICKETS (of two tries waiting for one file the newest
    goes ahead and the older is told busy at once), qparam_fit and fs_q_number read as the PS5 reads
    them (a value that does not fit, is not all digits or has more than 16 significant digits is
    refused, never cut - offset=<forty zeros>7 resumes at 7), a .part that cannot be continued (a
    failed lseek) still letting go of the file, one error code for a broken write, and the names
    payloads_place gives (A-Z a-z 0-9 . _ - only, never a second .elf, never a .bin that was not
    sent as one, the bytes checked before the name). And the PS5's own rules: a value
    holding a NUL (%00) is refused as 400 bad_path, never read as the part before it; a check never
    displaces a write that is waiting for the file, and cuts off only the try that was there when
    it came; an older waiting write is told it was superseded. In the web program: a kept page whose
    copy shares its mtime is left alone, and one dated ahead of the clock settles after one rewrite.
  * request_origin_ok() (first program): an opaque origin (Origin: null - a sandboxed frame on any
    site) is a page, not a tool, and passes only when Sec-Fetch-Site says it is our own page, an
    address typed in, or a same-site page on a private address; no Sec-Fetch-Site is an older
    browser and passes as before. A page's address is judged by host_is_local, the Host line's own
    test: no sign, no blank, no four-digit or wrapping octet, and 169.254 is private.
  * the WHOLE REQUEST (3.99.4). In the gate program conn_serve ITSELF is lifted and run request by
    request: HEAD is the package stream's only (405 elsewhere - it ran the GET handler, deletes
    included), the one gate stands in front of /pkgfile/ too, a check whose header never ended is 431
    and runs nothing, a NUL in a header is 431 on every route (the Host gate never saw the lines after
    one), and the header is read inside ONE 10 s deadline enforced on every read. CORS: Vary: Origin
    on every answer, a slot per socket, the PS5's 80-byte cap. In the upload program: fs_route's exact
    operation names and 404 "unknown fs op", mkdir's boundary (the PS5's), mkdir and delete sharing the
    PS5's refusal and codes, resume= read whole (400 bad_resume, in the PS5's order), a NUL in an
    upload's header, and one sentence per refusal code.

  * the api:2 BOOKKEEPING (3.99.5, fifth program): the sha cache and its worker (a reader never
    hashes, a decider does, .shacache is read back and a torn line is not), the journal (newest line
    wins, an LF before an append after a torn line, the trim to 300), naming a copy by its bytes in
    A3's order, the one primary GoldHEN copy per stem, the publish by sha (never a non-ELF, never a
    copy that is not the sha asked for) with the A5 inference before it, ran records and the live rule
    (GoldHEN's 2121 alone is never "running"), the boot keep rule with pb_mirror and step 3 (a press's
    bytes reach GoldHEN's folder, the boot's own never do), the power-cut recovery (only a whole .part
    older than this boot), C6, and the routes - /api/payloads (read back as JSON: every 3.99.4 key, the
    api:2 fields, ?ports= never asking 9090 or GoldHEN's ports, ?sig=, a list that stops at a whole
    entry), the A2 signature, the download job's steps, queue row and status, the queue verbs by row
    id, apply / record / taken / step and their refusals, Run's guard against a second instance and a
    downgrade, the phone's place and the PCs' order. And CONTRACT 0.7's console rules: A1's `job`
    carries the queue row's tag, outcome, staged_how and next, then `n` and `err` (a failed job's own
    sentence), key for key and in the order the PS5's server.c writes them - read out of that file
    (--ps5), never copied here - a canceled job reads "canceled", its ending moves the repaint
    signal, and a dismiss is taken only for the row shown and hides a job only once it has stopped -
    in D2 and A1 alike - and "Clear finished" clears a finished download's row. A download the
    transport gave up on says why in plain words in A1's `err`, its step and its queue row (the raw
    words go to the log; a canceled one's step says "Canceled"), and a step given new words, or a
    new state alone, in place moves the repaint signal - all as the PS5 does them. E7 on this
    console's own PC table: a PC that leaves a release question unanswered sits out its minute alone
    while the next one in line is asked, its own announcements do not end that minute, and a slot
    handed to another PC starts empty; what is kept as a PC at all is the PS5's rule
    (pms_pc_addr_ok): another machine, never on a port of either console's own stack - and an entry
    this console's own address moved onto is neither asked nor offered by any reader
    (pc_table_fresh). The upload program pins the phone's "name (1).elf" rule, and a source check
    pins A4 as amended for the PS4: the sha worker sets no thread priority and gives way between
    chunks.

  * PROJECT IDENTITY (4.0.0, CONTRACT D2), in the api:2 program with a two-project family of its own
    (kfam: Org/kfam-lite and Org/kfam-ng - no PS4 stem is a family in 4.0.0): a copy is named by its
    sha's PAYLOAD_KNOWN `from`, else by exactly one project marker (a marker split across two reads,
    up to 16 MiB, never both markers); the ONE choke point in front of GoldHEN's copy
    (p4_publish_keep_ran_locked) keeps another project's copy - or one nobody can name - on every lane
    that writes it: apply (409 slot-other-project with `other` / slot-unproven, our own copy following
    the delivery), the phone's place, the download job (before a byte is fetched when the release url
    names the other project, at the choke point when it names none - then the job ends `downloaded`
    with why slot-*, the PS5's words, which are read out of its server.c too), Run's guard (never ranks
    across projects, and a Run it refuses STARTS NOTHING and answers the 409, a
    race between its check and its stage included) and the boot keep (pms_keep_decide handed each
    copy's project); replace_other replaces
    it only on a marked POST (R14 - the upload program drives the real post_dispatch, marked and not);
    the rows (have[], gh[], ran[]) report `from`. The same program is compiled against the 3.99.5
    shape of payload_versions.h too, so the D2 code stays behind #ifdef PAYLOAD_PROJECTS_COUNT - and
    must give no warning there the 4.0.0 shape does not (a family-only helper left outside the #ifdef
    is an unused function). Out of memory, the one 409 of place, apply and Run (p4_send_kept) loses
    its detail, never its word: slot-other-project stays slot-other-project (the upload program's
    realloc hook).

  * 4.0.0 (CONTRACT A9, B4, B6, E5). THE ELF GATE (shared/pms_ftype.h's pms_elf_kind): the phone's
    place refuses a plugin (e_type 0xFE18/0xFE10) and a program for another machine (e_machine 0xB7, a
    32-bit ELF) before a byte is written, with the PS5's codes (elf_not_payload / elf_wrong_arch) and
    the page's sentence keys; Run refuses them and never opens :9090; the publish into GoldHEN's folder
    takes a payload only. The fake payloads of the api:2 program start with a real payload header (P4E)
    for that reason. RAW .bin (E5): p4_stem strips .bin as .elf; Run starts a .bin from our folder - an
    ELF under that name, or a raw one under 8 MiB only when its sha is PAYLOAD_KNOWN's or a catalogued
    delivery's note (a release tag, by=console or by=pc) names exactly its bytes, else 409
    unknown-raw-payload; the place puts a raw .bin in the menu and starts it only on that rule; a .bin is
    published under its own name, never on an .elf; have[] and the A2 signature count a .bin in our
    folder. Run's route is handle_get's own block, lifted verbatim into a function (load_route_fn). THE
    USB LISTER (A9, its own program over the shared builder's synthetic packages): a PS5 package (FIH or
    LIH) is listed for what its header says - platform PS5, title id, title, kind - and never offered for
    Install (installable:false, no install_key anywhere); the facts are memoised per (path, size, mtime);
    every PS4 row is exactly 3.99.5's (the same harness built from git show 8401f8a). /api/devices (B6,
    its own program): "fs" on every device, the PS5's plain-word rule. THE RESCAN (B4, its own program):
    with the cheat engine cheat_core.h carries (the PS5's, copied) and shared/pms_ftype.h ahead of it,
    a param.json, a meta.json or a GAMES.json is left where it is and counted as not_cheat by the
    rescan's own three lines; no file of the shipped cheat library is lost to the new rule.

  * 4.0.0. Apply refuses a plugin or a foreign ELF with the
    place's codes before anything is written. A raw .bin the console downloads itself is noted
    by=console - "a catalogued delivery", which Run takes - only when the url is its catalogue row's repo
    (the generated PAYLOAD_BINS; the api:2 and upload programs carry one row), never through "/.", "%",
    a backslash or "@"; a catalogued .bin lands under its file_as on the place and in the download
    job. Run and the place check and send ONE open file, so a file replaced between the check and
    the send is refused, never handed over unchecked (a hook replaces it right there). The rescan
    and the boot's intake hold one lock - a boot intake started inside a rescan's waits for it. The
    USB lister takes a PS5 package's title id from its header only when it has a title id's shape, else
    from its name, and lists none with neither (F4, O5); PS4 packages get their rows before PS5 ones (205
    PS5 packages beside one PS4); build_library_json_locked's -O0 frame is no larger than 3.99.5's.
    And: a .bin's own slot before and after a download,
    8 MiB exactly, the facts memo's size key, the place's ran record, Run's 404, Run's first scan taking
    a .bin.

  * 4.0.0. What Run and the place hand the loader is the very file
    they checked: a delivery lands while the send holds the file open - the next open of the name
    is held, and other bytes are put at that name by rename (HELD_SWAP; on Windows that open allows the
    move) - and the loader's stand-in must read the checked bytes from the descriptor it is handed, with
    the ran record naming their sha; a send that opened the name again would hand over the new ones. The
    USB facts memo holds what a scan visits: 300 PS5 packages beside one PS4 one are read once and
    never again (a ring of 256 rows missed on every one of them); a PS5 package met with the list full is
    only asked whether it is a PS4 one, and read by the PS5 reader - once - when a later scan has a row
    for it; with a memo of 250 rows the first 250 stay held and only the other 51 are read again; what a
    scan no longer visits is dropped.

  * 4.0.0. A RAN RECORD NAMES THE BYTES THE LOADER TOOK. The hand-over
    (gh_send_payload_fd, now below #include "github_lane.h") hashes every chunk as it writes it and hands
    that sha back only when the whole file went - no second read (the loader program compares it with
    the bytes its "socket" took and with hashlib's). p4_send_checked returns it for every kind, and Run
    and the place record it: a hold armed BEFORE Run lets Run's first look read 1.0 while ANOTHER PAYLOAD
    (2.0) lands at the name, which the vet and the send then open - the record names 2.0's sha, so the
    updates drawer (ran[]) names 2.0, and Run's answer reads its version again for those bytes - and the
    same when GoldHEN's copy is the one sent (slot-newer: 1.5 read first, 3.0 sent); a payload put over a
    placed .elf right at the "placed" line is what the place's record and answer name. The
    loader stand-ins of the upload and api:2 programs hand back the sha of what they read, as the real one
    does.

  * 4.0.0. Run writes no ran record for a send that did
    not go: a known raw .bin (whose vetted sha p4_send_checked hands back either way) against a loader
    that is not listening answers ok:false and records nothing. THE SELF-SWAP (c6_thread) opens our
    ELF in GoldHEN's folder ONCE, reads its version from that descriptor, asks the ELF gate of it and hands
    that descriptor to the loader: an older whole build put at the name by rename while the swap
    waits (HELD_SWAP, its landing deferred to the wait's lock) is never handed over - the 3.99.9 that was
    checked goes, and the ran record names the sha of what the loader took; a newer build put there right
    as the swap opens the older one is the next boot's (the version is the descriptor's, so it is never
    3.99.9's name over 3.99.1's bytes); a write INTO the file while it waits stops the swap for this boot;
    a write into it while the loader takes it (the stand-in's mid-read hook) is what the record names; a
    plugin under our name never goes; and the sha cache the swap fills names the file it read, not the one
    at the name since. The console's by-name gh_send_payload is gone with that - the loader program's own
    send_named opens a file for the checks that go by name - and the hashing loop is fp_hash_scan_fd's
    (fp_hash_scan opens the path for the worker), which the worker check reads.

  * 4.0.0, THE DOWNLOAD LANE IS TAKEN UNDER THE LOCK IT IS LOOKED AT WITH. Every connection has a thread
    of its own on this console, so two presses in the same moment both passed /api/engine/fetch's look at
    the lane and both took it. The route's own block runs here with another connection's download taking
    the lane right after that look (a hook on the lock's next unlock): it answers "already running", starts
    no second worker, and the running job's record is as it was, byte for byte.

HOW: the same way tools/test_gh_ini.py does it. The functions are LIFTED OUT OF server_ps4.c BY TEXT,
never reimplemented, because a reimplementation tests this file's idea of the code instead of the
code. server_ps4.c cannot compile on a PC as a whole, so a short prelude supplies what the lifted
pieces need. Nothing is ever sent to a console and nothing outside a temporary folder is written.

    python tools/test_ps4_send_guards.py [--src server_ps4.c] [--lane github_lane.h] [--ps5 server.c]
                                         [--cheat cheat_core.h]
                                         [--only guards|web|gate|upload|api2|loader|e7|usb|devices|cheats]
Needs a C compiler on PATH (gcc, cc or clang); skips with a notice if there is none. --src/--lane/--ps5
run it against other copies (how each check is shown to bite without touching the real file).
"""
import collections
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
ONC = os.path.join(ROOT, "ps4-app", "onconsole")
SRC = os.path.join(ONC, "server_ps4.c")
LANE = os.path.join(ONC, "github_lane.h")
CHEAT = os.path.join(ONC, "cheat_core.h")
SHARED = os.path.join(ROOT, "shared")
PS5_SRC = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")


def fail(msg):
    print("FAIL: %s" % msg)
    sys.exit(1)


def extract(src, start_marker, end_func_name):
    """src from start_marker through the closing brace of end_func_name's body."""
    i = src.find(start_marker)
    if i < 0:
        fail("could not find %r in the source - has it been renamed?" % start_marker)
    j = src.find(end_func_name + "(", i)
    if j < 0:
        fail("could not find %r after %r" % (end_func_name, start_marker))
    k = src.find("{", j)
    if k < 0:
        fail("no body for %s" % end_func_name)
    # A BRACE IN A STRING IS NOT A BRACE: the api:2 builders write JSON a piece at a time - ",{" and
    # "}" in separate calls - so string and character literals and comments are stepped over.
    depth = 0
    while k < len(src):
        c = src[k]
        if c == '"' or c == "'":
            k += 1
            while k < len(src) and src[k] != c:
                k += 2 if src[k] == "\\" else 1
        elif src.startswith("//", k):
            k = src.find("\n", k)
            if k < 0:
                break
        elif src.startswith("/*", k):
            k = src.find("*/", k + 2)
            if k < 0:
                break
            k += 1
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return src[i:k + 1]
        k += 1
    fail("unbalanced braces after %s" % end_func_name)


PRELUDE = r"""
/* GENERATED by tools/test_ps4_send_guards.py - do not edit. Everything after this prelude is lifted
   verbatim from ps4-app/onconsole/server_ps4.c (and ver_cmp from github_lane.h). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <limits.h>
/* p4_note_text writes through the one note format both consoles share (3.99.5, B1) */
#include "pms_note.h"
static const char *strcasestr_local(const char *hay, const char *needle) {
    size_t n = strlen(needle);
    for (; *hay; hay++) if (!strncasecmp(hay, needle, n)) return hay;
    return NULL;
}
"""

# shared/pms_ftype.h reads a file with pread(), which MinGW's C library does not have. On such a
# platform the programs that include the header get this stand-in (a seek and a read - the header
# never shares an fd between threads); everywhere else the real one.
PREAD_SHIM = r"""
#if defined(_WIN32) || defined(__MINGW32__)
#include <io.h>
#include <sys/types.h>
static ssize_t pms_pread(int fd, void *buf, size_t n, long long off) {
    if (_lseeki64(fd, off, SEEK_SET) < 0) return -1;
    return (ssize_t)_read(fd, buf, (unsigned)n);
}
#define pread(fd, b, n, off) pms_pread(fd, b, n, (long long)(off))
#endif
"""

# A DELIVERY THAT REPLACES A FILE WHILE A SEND HOLDS IT OPEN - the upload and
# the api:2 programs put this before their pms_open (@HELD_SWAP@), which hands it the next open of the
# armed path. It uses the C library's own open, write and rename (the programs' macros come after it).
HELD_SWAP = r"""
/* A DELIVERY WHILE A FILE IS HELD OPEN. Armed with a console path and the
   bytes that replace it: the next time the lifted code opens that path to read it, it is opened, and
   right then other bytes are put at that name by rename - the way every writer on the console puts a
   new file in place (the old one moved aside, never written into). A descriptor opened before keeps
   the old bytes; an open after gets the new ones. So the loader's stand-in reads the bytes the check
   read only when it is handed the descriptor the check read - never when the name is opened again.
   Windows moves a file aside while it is open only when that open allows it, so the held path is
   opened with FILE_SHARE_DELETE there (CreateFileA, declared here: windows.h is not included). */
#if defined(_WIN32) || defined(__MINGW32__)
#include <io.h>
#include <stdint.h>
struct _SECURITY_ATTRIBUTES;
__declspec(dllimport) void *__stdcall CreateFileA(const char *, unsigned long, unsigned long,
                                                  struct _SECURITY_ATTRIBUTES *, unsigned long, unsigned long,
                                                  void *);
static int held_open_ro(const char *real) {
    void *h = CreateFileA(real, 0x80000000UL /* GENERIC_READ */, 7UL /* share read, write and delete */,
                          NULL, 3UL /* OPEN_EXISTING */, 0x80UL /* FILE_ATTRIBUTE_NORMAL */, NULL);
    if (h == (void *)(intptr_t)-1) return -1;
    return _open_osfhandle((intptr_t)h, O_RDONLY);
}
#else
static int held_open_ro(const char *real) { return open(real, O_RDONLY); }
#endif
static const char *g_held_watch;          /* the console path whose next open to read is held */
static const void *g_held_new;            /* the bytes the delivery puts at that name */
static size_t g_held_n;
static int g_held_landed, g_held_seq;     /* landed: they are at the name, the held open has the old */
/* With g_held_defer the held open only opens (so Windows lets the file be moved
   aside later), and the delivery lands when a check's hook calls held_land_now() - the self-swap's
   wait, between its check and its send */
static int g_held_defer;
static char g_held_real[1400];
static void held_land(const char *real) {
    char away[1400], tmp[1400];
    g_held_seq++;
    snprintf(away, sizeof(away), "%s/held-away-%d", PMS_ROOT, g_held_seq);
    snprintf(tmp, sizeof(tmp), "%s/held-new-%d", PMS_ROOT, g_held_seq);
    int t = open(tmp, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    int wrote = t >= 0 && write(t, g_held_new, g_held_n) == (ssize_t)g_held_n;
    if (t >= 0) close(t);
    g_held_landed = wrote && rename(real, away) == 0 && rename(tmp, real) == 0;
}
static int held_open(const char *real) {
    int f = held_open_ro(real);
    g_held_watch = NULL;
    if (f < 0) return f;
    if (g_held_defer) { snprintf(g_held_real, sizeof(g_held_real), "%s", real); return f; }
    held_land(real);
    return f;
}
__attribute__((unused)) static void held_land_now(void) {     /* the upload program has no use for it */
    if (g_held_real[0]) held_land(g_held_real);
    g_held_real[0] = 0;
    g_held_defer = 0;
}
/* armed from a hook (the lifted code's own moment: a log line, a folder opened): the path and bytes
   a check put here */
static const char *g_arm_path;
static const void *g_arm_bytes;
static size_t g_arm_n;
static void arm_held_now(void) {
    g_held_new = g_arm_bytes;
    g_held_n = g_arm_n;
    g_held_landed = 0;
    g_held_watch = g_arm_path;
}
"""

# A PAYLOAD'S FIRST 20 BYTES (4.0.0, CONTRACT B4) - the api:2 program's fake payloads start with these
# so the ELF gate takes them: \x7fELF, 64-bit, little-endian, ET_EXEC, x86-64. The C twin is P4E.
P4E_PY = b"\x7fELF\x02\x01\x01" + b"\x00" * 9 + b"\x02\x00\x3e\x00"

# (have, tag, vcmp(tag, have)) - the 39 live pairs of the 3.99.4 notes, answered by vercmp.js.
# None means "cannot tell".
PAIRS = [
    ("04.16", "v04.17", 1), ("v3.0", "v4.0", 1), ("v0.6.0", "v1.0.0", 1), ("v1.3.2", "v1.4.0", 1),
    ("1.7beta6-fix2", "1.7beta7", 1), ("1.7-beta5fix1", "1.7beta7", 1), ("v0.9.0-beta2", "v0.9.0", 1),
    ("01.08", "1.08", 0), ("1.14", "1.14", 0), ("v1.11", "v1.11", 0), ("0.4", "0.4", 0),
    ("v0.6.3", "v0.6.3", 0), ("3.99.3", "v3.99.3", 0), ("v1.005.000", "v1.005.000", 0),
    ("v1.003.000", "v1.005.000", 1), ("02.08", "2.07", -1), ("v0.6.1", "v0.6.1", 0),
    ("v0.5.1", "v0.6.1", 1), ("v5.0.0", "v5.0.1", 1), ("vk-285-171", "vk-285-177", 1),
    ("vk-285-177", "vk-285-177", 0), ("rarch-v1.22.2-15", "rarch-v1.22.2-15", 0),
    ("v2.0.0-beta-2", "v4.0.0-beta-4", 1), ("v4.0.0-beta-4", "v4.0.0-beta-4", 0),
    ("v0.39", "v0.39", 0), ("00.39", "v0.39", 0), ("Alpha-2.1", "Alpha-2.1", 0),
    ("v1.0.2-254c85f", "v1.0.3-185cdf8", 1), ("v1.0.3-185cdf8", "v1.0.3-185cdf8", 0),
    ("v0.9.8", "v1.4.0", 1), ("alpha", "alpha", 0), ("01.00", "01.00", 0), ("01.39", "v01.41", 1),
    ("01.002.064", "v1.3.0", 1), ("1.16-ng-stable", "1.16-ng-stable", 0),
    ("v1.0.0-dev-fb17d16", "v1.0.0-fb17d16", 1), ("v0.4.16-beta", "v0.4.17-beta", 1),
    ("v0.4.17-beta", "v0.4.17", 1), ("1.7beta5", "1.7-beta5fix1", 1),
]
# (a, b, vcmp(a, b)) - the contract's named cases, and the tile versions the ELF compares.
EXTRA = [
    ("1.7beta6-fix2", "1.7beta7", -1), ("1.7-beta5fix1", "1.7beta6", -1),
    ("v0.9.0-beta2", "v0.9.0", -1), ("alpha", "alpha", 0), ("alpha", "beta", None),
    ("02.08", "2.07", 1), ("Alpha-2.1", "Alpha-2.1", 0), ("v1.0.0-dev-fb17d16", "v1.0.0-fb17d16", -1),
    ("01.04", "1.4", 0), ("01.03", "01.04", -1), ("01.05", "01.04", 1), ("", "01.04", None),
    ("1.00", "01.00", 0), ("v1.2", "1.2.0", 0), ("12345678901234567890", "12345678901234567891", -1),
    # The commit-hash rule, which none of the live pairs can tell apart from "keep every digit":
    # a hash is dropped only when it has a hex LETTER, so a 7-digit build number still counts.
    ("v1.0.0-abc1234", "v1.0.0", 0), ("v1.0-9f8e7d6", "v1.0-1a2b3c4", 0), ("v2.0-1234567", "v2.0", 1),
    ("1.0.0-RC1", "1.0.0", -1), ("1.0.0rc2", "1.0.0-rc1", 1), ("V1.2", "v1.2", 0), ("Beta", "beta", 0),
    ("1.0-test", "1.0.0", -1),
]

PATHS_OK = [
    "/data/pkg-mutant-shop/uploads/game.pkg", "/data/payloads/ps4mount-ps4.elf", "/data/x",
    "/data/pkg-mutant-shop/uploads/.incoming/tmp-1.elf", "/mnt/usb0/homebrews/x.pkg",
    "/mnt/usb7/a", "/mnt/usb12/deep/folder/file.bin", "/user/download/CUSA00001/download0.dat",
]
PATHS_REFUSED = [
    "", "relative/x", "/", "/data", "/data/", "/data/a/", "/data//x", "/datax/a",
    "/data/../system_data/priv/mms/app.db", "/data/a..b", "/mnt/usb0/../../system/x",
    "/system_data/priv/mms/app.db", "/user/app/CUSA00001/app.pkg", "/mnt/usb0", "/mnt/usb0/",
    "/mnt/usb/a", "/mnt/usbx/a", "/mnt/usb0123/a", "/mnt/ext0/homebrew/x.ffpkg", "/user/download/",
    "/user/download", "/data/a\nb", "/data/tab\tname",
]

PORTS = [
    ("8770,1234", [8770, 1234]),
    ("9090", []),
    ("9090,9090,9090", []),
    ("8770,9090,8770, 2121 ,abc,0,65536,70000,-1,1e3,123456,53", [8770, 2121, 53]),
    ("", []),
    (",,,", []),
    ("  8770", [8770]),
    (",".join(str(p) for p in range(8000, 8020)), list(range(8000, 8016))),
    (",".join(["9090"] * 20 + ["8770"]), [8770]),
]

GZIP = [
    ("GET / HTTP/1.1\r\nAccept-Encoding: gzip, deflate\r\n\r\n", 1, "the ordinary browser"),
    ("GET / HTTP/1.1\r\naccept-encoding: GZIP\r\n\r\n", 1, "header and value in any case"),
    ("GET / HTTP/1.1\r\nAccept-Encoding: br\r\n\r\n", 0, "a client that does not take gzip"),
    ("GET / HTTP/1.1\r\nAccept-Encoding: gzip;q=0\r\n\r\n", 0, "gzip refused with q=0"),
    ("GET / HTTP/1.1\r\nAccept-Encoding: gzip; q=0.000\r\n\r\n", 0, "q=0.000 is still a refusal"),
    ("GET / HTTP/1.1\r\nAccept-Encoding: gzip;q=0.5\r\n\r\n", 1, "a low but real preference"),
    ("GET / HTTP/1.1\r\nAccept-Encoding: deflate\r\nX-Other: gzip\r\n\r\n", 0,
     "gzip in a DIFFERENT header does not count"),
    ("GET / HTTP/1.1\r\nHost: x\r\n\r\n", 0, "no header at all"),
]

# (request, request_origin_ok's answer, why) - who may ask at all.
ORIGINS = [
    ("GET / HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n\r\n", 1, "no Origin and no Referer: curl, the companion, our tools"),
    ("GET / HTTP/1.1\r\nOrigin: http://10.0.0.5:8710\r\n\r\n", 1, "a page from a private address"),
    ("GET / HTTP/1.1\r\nOrigin: https://evil.example\r\n\r\n", 0, "a page with a public name"),
    ("GET / HTTP/1.1\r\nReferer: https://evil.example/x\r\n\r\n", 0, "...named by its Referer"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\n\r\n", 1,
     "Origin: null from an older browser that sends no Sec-Fetch-Site: as before"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\nSec-Fetch-Site: cross-site\r\nSec-Fetch-Mode: cors\r\n\r\n", 0,
     "OPAQUE ORIGIN: a sandboxed frame on another site is refused"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\nsec-fetch-site: CROSS-SITE\r\n\r\n", 0, "...in any case"),
    ("GET / HTTP/1.1\r\nReferer: null\r\nSec-Fetch-Site: cross-site\r\n\r\n", 0,
     "...and so is Referer: null from another site"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\nSec-Fetch-Site: same-origin\r\n\r\n", 1,
     "Origin: null and same-origin: our own page"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\nSec-Fetch-Site: none\r\n\r\n", 1, "...none: an address typed in"),
    ("GET / HTTP/1.1\r\nHost: 10.0.0.86:8710\r\nOrigin: null\r\nSec-Fetch-Site: same-site\r\n\r\n", 1,
     "...same-site, asking a private address"),
    ("GET / HTTP/1.1\r\nHost: shop.example.com\r\nOrigin: null\r\nSec-Fetch-Site: same-site\r\n\r\n", 0,
     "...same-site, but asking this console by a public name"),
    ("GET / HTTP/1.1\r\nOrigin: null\r\nSec-Fetch-Site: same-sitex\r\n\r\n", 0, "...a value it does not know"),
    ("POST / HTTP/1.1\r\nOrigin: null\r\n\r\nx\nsec-fetch-site: cross-site", 1,
     "a Sec-Fetch-Site in the BODY never answers for the header (an older browser still passes)"),
    # ONE TEST FOR AN ADDRESS (3.99.4): the old helper read the octets with sscanf, which took these.
    ("GET / HTTP/1.1\r\nOrigin: http://+192.168.1.5\r\n\r\n", 0, "a sign before the address is not an address"),
    ("GET / HTTP/1.1\r\nOrigin: http:// 10.0.0.1\r\n\r\n", 0, "...nor a blank"),
    ("GET / HTTP/1.1\r\nOrigin: http://0010.0.0.1\r\n\r\n", 0, "...nor an octet of four digits"),
    ("GET / HTTP/1.1\r\nOrigin: http://4294967306.0.0.1\r\n\r\n", 0, "...nor one that wraps round to 10"),
    ("GET / HTTP/1.1\r\nOrigin: http://10.0.0.5:abc\r\n\r\n", 0, "...nor a port that is not a number"),
    ("GET / HTTP/1.1\r\nReferer: http://10.0.0.5:8710/index.html?x=1#y\r\n\r\n", 1,
     "a Referer with a path, a query and a fragment, on a private address"),
    ("GET / HTTP/1.1\r\nReferer: http://10.0.0.5:8710?x=1\r\n\r\n", 1, "...a query straight after the port"),
    ("GET / HTTP/1.1\r\nOrigin: http://ps5.local:8710\r\n\r\n", 1, "an mDNS page"),
    ("GET / HTTP/1.1\r\nOrigin: http://169.254.3.9\r\n\r\n", 1, "a link-local page"),
    ("GET / HTTP/1.1\r\nHost: 169.254.3.4\r\nOrigin: null\r\nSec-Fetch-Site: same-site\r\n\r\n", 1,
     "same-site, asking a link-local address: served, as on the PS5 (the old helper knew no 169.254)"),
]

# (text, fs_parse_len's answer, the number) - how a stated size is read.
LENS = [
    ("17", 0, 17), (" 17 \r\nHost: c", 0, 17), ("00017\r\n", 0, 17), ("0", 0, 0),
    ("1125899906842624", 0, 1125899906842624),            # exactly 1 PiB is still a size
    ("1125899906842625", -2, 0), ("9223372036854775807", -2, 0),
    ("99999999999999999999999999999999", -2, 0),
    ("", -1, 0), ("\r\n", -1, 0), ("abc", -1, 0), ("-5", -1, 0), ("+5", -1, 0), ("17abc", -1, 0),
    ("17 18", -1, 0), ("0x10", -1, 0),
]

MAIN = r"""

static int g_fail, g_n;
static void ck(int cond, const char *what) {
    g_n++;
    if (!cond) { printf("  FAIL %s\n", what); g_fail++; }
}
static const char *vname(int r) {
    return r == 1 ? "newer" : r == -1 ? "older" : r == 0 ? "same" : r == -2 ? "cannot tell" : "?";
}

struct vcase { const char *a, *b; int want; };
static const struct vcase VC[] = {
@VC@
  { 0, 0, 0 }
};
static const char *P_OK[] = { @POK@ 0 };
static const char *P_NO[] = { @PNO@ 0 };
struct pcase { const char *list; int n; int want[20]; };
static const struct pcase PC[] = {
@PC@
  { 0, 0, {0} }
};
struct gcase { const char *req; int want; const char *why; };
static const struct gcase GC[] = {
@GC@
  { 0, 0, 0 }
};
struct lcase { const char *s; int rc; long long v; };
static const struct lcase LC[] = {
@LC@
  { 0, 0, 0 }
};
struct ocase { const char *req; int want; const char *why; };
static const struct ocase OC[] = {
@OC@
  { 0, 0, 0 }
};

/* hdr_find's answer for one request, as the number after the colon or -1 for none */
static long long hdr_val(const char *req) {
    const char *e = strstr(req, "\r\n\r\n");
    int hl = e ? (int)(e - req) + 4 : (int)strlen(req);
    const char *h = hdr_find(req, hl, "content-length:");
    return h ? atoll(h + 15) : -1;
}

int main(void) {
    char msg[600];
    printf("== fs_write_path_allowed: where a Send may write ==\n");
    for (int i = 0; P_OK[i]; i++) {
        snprintf(msg, sizeof(msg), "allowed: %s", P_OK[i]);
        ck(fs_write_path_allowed(P_OK[i]) == 1, msg);
    }
    for (int i = 0; P_NO[i]; i++) {
        snprintf(msg, sizeof(msg), "refused: %s", P_NO[i]);
        ck(fs_write_path_allowed(P_NO[i]) == 0, msg);
    }
    ck(fs_write_path_allowed(NULL) == 0, "refused: NULL");

    printf("== fs_drive_root: which drive must be asked whether it is plugged in ==\n");
    {
        char d[64];
        ck(fs_drive_root("/mnt/usb0/homebrews/x.pkg", d, sizeof(d)) == 1 && !strcmp(d, "/mnt/usb0"),
           "a file on usb0 is asked about /mnt/usb0");
        ck(fs_drive_root("/mnt/usb1", d, sizeof(d)) == 1 && !strcmp(d, "/mnt/usb1"),
           "the drive root itself");
        ck(fs_drive_root("/data/payloads/x.elf", d, sizeof(d)) == 0, "/data is not a drive");
        ck(fs_drive_root("/mnt/", d, sizeof(d)) == 0, "/mnt/ alone names no drive");
        ck(fs_drive_root("/mnt/usb0/x", d, 6) == 0, "a drive name that does not fit is refused, not cut");
    }

    printf("== fs_write_need: the room a write must leave, never wrapping ==\n");
    {
        long long MB = 1LL << 20;
        ck(fs_write_need(0) == 16 * MB, "an empty file still needs the small slack");
        ck(fs_write_need(64 * MB - 1) == 64 * MB - 1 + 16 * MB, "under 64 MB: +16 MB");
        ck(fs_write_need(64 * MB) == 64 * MB + 256 * MB, "64 MB and up: +256 MB");
        ck(fs_write_need(-5) == 16 * MB, "a negative length is treated as nothing");
        ck(fs_write_need(1LL << 50) == (1LL << 50) + 256 * MB, "1 PiB: +256 MB, exactly");
        ck(fs_write_need(LLONG_MAX) == LLONG_MAX, "the largest length saturates instead of wrapping negative");
        ck(fs_write_need(LLONG_MAX - 256 * MB + 1) == LLONG_MAX, "...and so does one just under the slack");
        ck(fs_write_need(LLONG_MAX - 256 * MB) == LLONG_MAX, "...and one exactly at it");
    }

    printf("== fs_parse_len: a stated size is a plain number or nothing ==\n");
    for (int i = 0; LC[i].s; i++) {
        long long v = -7;
        int rc = fs_parse_len(LC[i].s, &v);
        snprintf(msg, sizeof(msg), "\"%s\" -> %s", LC[i].s,
                 LC[i].rc == 0 ? "a size" : LC[i].rc == -2 ? "too large" : "not a number");
        ck(rc == LC[i].rc && (rc != 0 || v == LC[i].v), msg);
    }
    {
        long long v = 5;
        ck(fs_parse_len(NULL, &v) == -1 && v == 0, "no text at all: not a number");
    }

    printf("== p4_ports_parse: what /api/payloads?ports= may probe ==\n");
    for (int i = 0; PC[i].list; i++) {
        int out[P4_PORTS_MAX + 4];
        for (int k = 0; k < P4_PORTS_MAX + 4; k++) out[k] = -7;
        int n = p4_ports_parse(PC[i].list, out, P4_PORTS_MAX);
        int same = (n == PC[i].n);
        for (int k = 0; same && k < n; k++) same = (out[k] == PC[i].want[k]);
        int no9090 = 1;
        for (int k = 0; k < n; k++) if (out[k] == 9090) no9090 = 0;
        snprintf(msg, sizeof(msg), "\"%.60s%s\" -> %d port(s)", PC[i].list,
                 strlen(PC[i].list) > 60 ? "..." : "", PC[i].n);
        ck(same, msg);
        ck(no9090, "...and 9090 never survives");
        ck(n <= P4_PORTS_MAX, "...and never more than 16");
        ck(out[P4_PORTS_MAX] == -7, "...and nothing is written past the 16th slot");
    }

    printf("== ver_cmp: the one version rule the PS4 compares with (39 live pairs + its own cases) ==\n");
    for (int i = 0; VC[i].a; i++) {
        int got = ver_cmp(VC[i].a, VC[i].b);
        snprintf(msg, sizeof(msg), "%-22s vs %-20s want %-11s got %s", VC[i].a, VC[i].b,
                 vname(VC[i].want), vname(got));
        ck(got == VC[i].want, msg);
        /* and it is antisymmetric: swapping the sides flips the answer */
        int back = ver_cmp(VC[i].b, VC[i].a);
        int flip = VC[i].want == -2 ? -2 : -VC[i].want;
        snprintf(msg, sizeof(msg), "%s vs %s swapped gives the opposite", VC[i].b, VC[i].a);
        ck(back == flip, msg);
    }

    printf("== accepts_gzip: who gets the compressed page ==\n");
    for (int i = 0; GC[i].req; i++) ck(accepts_gzip(GC[i].req) == GC[i].want, GC[i].why);
    ck(accepts_gzip(NULL) == 0, "a caller with no request gets the plain file");

    printf("== hdr_find: a header is looked for only in the header, and only where a line starts ==\n");
    {
        const char *r1 = "POST /api/fs/write?path=/data/x HTTP/1.1\r\nContent-Length: 17\r\n\r\n"
                         "content-length: 9";
        int hl1 = (int)(strstr(r1, "\r\n\r\n") - r1) + 4;
        const char *h = hdr_find(r1, hl1, "content-length:");
        ck(h && atoll(h + 15) == 17, "the real header is found");
        const char *r2 = "POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: c\r\n\r\ncontent-length: 9";
        int hl2 = (int)(strstr(r2, "\r\n\r\n") - r2) + 4;
        ck(hdr_find(r2, hl2, "content-length:") == NULL,
           "a body that CONTAINS the header name cannot answer for a header that was never sent");
        ck(hdr_val("POST / HTTP/1.1\r\nX-Content-Length: 5\r\nContent-Length: 17\r\n\r\n") == 17,
           "X-Content-Length: earlier in the header is not Content-Length");
        ck(hdr_val("POST / HTTP/1.1\r\nOriginal-Content-Length: 99\r\nHost: c\r\n\r\n") == -1,
           "...and Original-Content-Length: alone is no Content-Length at all");
        ck(hdr_val("POST /api/fs/write?note=content-length:9 HTTP/1.1\r\nContent-Length: 17\r\n\r\n") == 17,
           "the name inside the request target does not count");
        ck(hdr_val("Content-Length: 3\r\nHost: c\r\n\r\n") == -1,
           "the request line is never a header, so the very first byte never matches");
        ck(hdr_val("POST / HTTP/1.1\nHost: c\ncontent-LENGTH: 21\n\n") == 21,
           "LF-only line ends and any case still count");
    }

    printf("== host_is_local: the names the API answers to (N1) ==\n");
    {
        struct { const char *h; int want; } H[] = {
            { "10.0.0.86", 1 }, { "192.168.1.20", 1 }, { "172.16.0.1", 1 }, { "172.31.255.254", 1 },
            { "172.32.0.1", 0 }, { "169.254.1.1", 1 }, { "127.0.0.1", 1 }, { "localhost", 1 },
            { "ps5.local", 1 }, { "LOCALHOST", 1 }, { "10.0.0.86:8710", 1 }, { "shop.example.com", 0 },
            { "10.0.0.1.evil.example", 0 }, { "10.0.0", 0 }, { "10.0.0.256", 0 }, { "", 0 },
            { "evil.local.example", 0 }, { "a..b.local", 0 }, { "8.8.8.8", 0 }, { "::1", 0 },
            { 0, 0 } };
        for (int i = 0; H[i].h; i++) {
            char m[120];
            snprintf(m, sizeof(m), "%s -> %s", H[i].h, H[i].want ? "ours" : "not ours");
            ck(host_is_local(H[i].h, strlen(H[i].h)) == H[i].want, m);
        }
        ck(host_is_local("10.0.0.86:8710x", 15) == 0, "junk after the port is not ours");
        ck(host_is_local("10.0.0.86:", 10) == 0, "an empty port is not an address");
    }

    printf("== request_origin_ok: who may ask at all, an opaque origin included ==\n");
    for (int i = 0; OC[i].req; i++) ck(request_origin_ok(OC[i].req) == OC[i].want, OC[i].why);

    printf("== p4_stem: the stem rule is a FIXPOINT, agreeing with the page and the companion ==\n");
    {
        /* CONTRACT E8: one pass left OmniPad's OmniPad-PS5-1.0.4.elf as "omnipad-ps5" while its
           offer and the console lane's copy were "omnipad", so the lanes never matched one payload.
           The rule strips [-_](ps4|ps5) then [-_]v?<digits...> until a round changes nothing, and
           stem(stem(x) + ".elf") == stem(x) for every name. */
        struct { const char *in; const char *want; } S[] = {
            { "OmniPad-PS5-1.0.4.elf", "omnipad" }, { "omnipad-ps5.elf", "omnipad" },
            { "OmniPad-PS5.elf", "omnipad" }, { "x-PS4-0.7.0.elf", "x" },
            { "x-1.7beta7.elf", "x" }, { "x_v0.6.1b.elf", "x" },
            { "ftpsrv-ps5.elf", "ftpsrv" }, { "ftpsrv.elf", "ftpsrv" },
            { "pldmgr_v0.5.2.elf", "pldmgr" },
            { "webkit-autoloader-installer_v0.6.1.elf", "webkit-autoloader-installer" },
            { "PKG-MUTANT-SHOP-PS4.elf", "pkg-mutant-shop" },
            /* 4.0.0 (CONTRACT E5): a trailing .bin is stripped exactly as .elf - one extension, the
               last - so a raw PS4 payload is one payload under one stem, the stem E5's own names
               give (proc_stem and phbStem follow in) */
            { "onefamily.bin", "onefamily" }, { "ps4debug-ng.bin", "ps4debug-ng" },
            { "ps4debug-ng_v1.3.4_release_2026-11-05.bin", "ps4debug-ng_v1.3.4_release" },
            { "OneFamily-PS4.BIN", "onefamily" }, { "x.bin.elf", "x.bin" }, { "x.elf.bin", "x.elf" },
            { "loader-1.2.bin", "loader" }, { "eboot.bin", "eboot" }, { 0, 0 }
        };
        for (int i = 0; S[i].in; i++) {
            char o[256], o2[256], in2[300];
            p4_stem(S[i].in, o, sizeof(o));
            char m[200];
            snprintf(m, sizeof(m), "%s -> %s", S[i].in, S[i].want);
            ck(!strcmp(o, S[i].want), m);
            snprintf(in2, sizeof(in2), "%s.elf", o);
            p4_stem(in2, o2, sizeof(o2));
            snprintf(m, sizeof(m), "%s is a fixpoint", S[i].in);
            ck(!strcmp(o2, o), m);
            /* ...and stem(stem(x) + ".bin") == stem(x) too: .bin is the same rule */
            snprintf(in2, sizeof(in2), "%s.bin", o);
            p4_stem(in2, o2, sizeof(o2));
            snprintf(m, sizeof(m), "%s is a fixpoint through .bin too", S[i].in);
            ck(!strcmp(o2, o), m);
        }
    }

    printf("== p4_note_text: the two-line taken note ==\n");
    {
        char o[200];
        const char *up = "0123456789ABCDEF0123456789abcdef0123456789ABCDEF0123456789abcdef";
        p4_note_text(o, sizeof(o), "v1.2.3", up);
        ck(!strcmp(o, "v1.2.3\n0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"),
           "tag, newline, the checksum in lower case");
        p4_note_text(o, sizeof(o), "v1.2.3", "");
        ck(!strcmp(o, "v1.2.3"), "no checksum: one line, exactly as before");
        p4_note_text(o, sizeof(o), "v1.2.3", "not-a-sha");
        ck(!strcmp(o, "v1.2.3"), "a malformed checksum is not written down");
        p4_note_text(o, sizeof(o), "", up);
        ck(o[0] == 0, "no tag: no note at all");
    }

    printf("== the catalogue's .bin rows WITHOUT the generated table ==\n");
    {
        /* a payload_versions.h generated before PAYLOAD_BINS - today's: every name lands as it was given,
           and no download of a raw .bin is a catalogued one, so a raw .bin runs on PAYLOAD_KNOWN alone */
        char o[256];
        p4_file_as("ps4debug-ng_v1.3.4_release_2026-11-05.bin", o, sizeof(o));
        ck(!strcmp(o, "ps4debug-ng_v1.3.4_release_2026-11-05.bin"), "p4_file_as: a name lands as it was given");
        ck(!p4_bin_catalogued("https://github.com/Pharaoh2k/ps4debug-NG/releases/download/v1.3.4/"
                              "ps4debug-ng_v1.3.4_release_2026-11-05.bin", "ps4debug-ng.bin"),
           "p4_bin_catalogued: never - not even for a url of a repo the catalogue names");
    }

    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


# ---- the second program: the web files on disk and how they are served -----------------------------
# extract_web() and serve_static() run against a temporary folder standing in for /data, with a
# small WEB_FILES table that the checks swap between "builds". Nothing may be created outside that
# folder: extract_web makes "/data" and the shop folder by literal name, so mkdir is routed through
# a guard that refuses any path outside the temporary root - on a PC "/data" would be C:\data.
WEB_PRELUDE = r"""
/* GENERATED by tools/test_ps4_send_guards.py - do not edit. Lifted verbatim from server_ps4.c below. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <sys/time.h>
#if defined(_WIN32) || defined(__MINGW32__)
#include <direct.h>
#include <sys/utime.h>
/* stdlib.h declares _fmode on this platform; setting it makes open() binary, as on the console */
__attribute__((constructor)) static void pms_force_binary(void) { _fmode = O_BINARY; }
static int pms_os_mkdir(const char *p) { return _mkdir(p); }
/* the console's utimes(), from what this platform has: whole seconds are all the checks compare */
static int pms_utimes(const char *p, const struct timeval *tv) {
    struct utimbuf u;
    u.actime = (time_t)tv[0].tv_sec;
    u.modtime = (time_t)tv[1].tv_sec;
    return utime(p, &u);
}
#define utimes(p, tv) pms_utimes(p, tv)
#else
#include <utime.h>
static int pms_os_mkdir(const char *p) { return mkdir(p, 0777); }
#endif
#define PMS_ROOT "@ROOT@"
static int pms_guard_mkdir(const char *p) {
    if (strncmp(p, PMS_ROOT, strlen(PMS_ROOT))) return -1;   /* never outside the test folder */
    return pms_os_mkdir(p);
}
#define mkdir(p, m) pms_guard_mkdir(p)
/* A drive that fills up half way through a gzip copy: while g_fail_gz is set, a write to a file
   whose name ends in .gz puts half its bytes down and then fails, as a full disk does. */
static int g_fail_gz;
static signed char g_fd_gz[256];
static int g_gz_writes;                 /* writes to .gz files: how "nothing was written" is seen */
static int pms_web_open(const char *p, int fl, ...) {
    int mode = 0;
    if (fl & O_CREAT) { va_list ap; va_start(ap, fl); mode = va_arg(ap, int); va_end(ap); }
    int fd = open(p, fl, mode);
    size_t n = strlen(p);
    if (fd >= 0 && fd < 256) g_fd_gz[fd] = (signed char)(n >= 3 && !strcmp(p + n - 3, ".gz"));
    return fd;
}
static ssize_t pms_web_write(int fd, const void *b, size_t n) {
    if (fd >= 0 && fd < 256 && g_fd_gz[fd]) g_gz_writes++;
    if (g_fail_gz && fd >= 0 && fd < 256 && g_fd_gz[fd]) {
        if (g_fd_gz[fd] == 2 || n < 2) return -1;
        g_fd_gz[fd] = 2;
        return (ssize_t)write(fd, b, n / 2);
    }
    return (ssize_t)write(fd, b, n);
}
#define open(...)      pms_web_open(__VA_ARGS__)
#define write(f, b, n) pms_web_write(f, b, n)
#define SHOP_DATA_DIR PMS_ROOT
#define WEB_ROOT      PMS_ROOT "/web"
static void ilog(const char *fmt, ...) { (void)fmt; }
static const char *strcasestr_local(const char *hay, const char *needle) {
    size_t n = strlen(needle);
    for (; *hay; hay++) if (!strncasecmp(hay, needle, n)) return hay;
    return NULL;
}
#define CORS_LINE_MAX 264
static void cors_line(int fd, char *out, size_t osz) { (void)fd; (void)osz; out[0] = 0; }
typedef struct { const char *path; const unsigned char *data; unsigned int len; } web_file_t;
static web_file_t WEB_FILES[8];
static int WEB_FILES_COUNT;
"""

WEB_MAIN = r"""

static int g_fail, g_n;
static void ck(int cond, const char *what) {
    g_n++;
    if (!cond) { printf("  FAIL %s\n", what); g_fail++; }
    else       printf("  ok   %s\n", what);
}
static char g_resp[8192];
/* serve_static into a file, then read back what went on the wire */
static const char *serve(const char *path, const char *req) {
    char f[600];
    snprintf(f, sizeof(f), "%s/resp.txt", PMS_ROOT);
    int fd = open(f, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    serve_static(fd, path, req);
    close(fd);
    int r = open(f, O_RDONLY);
    int n = (int)read(r, g_resp, sizeof(g_resp) - 1);
    close(r);
    g_resp[n > 0 ? n : 0] = 0;
    return g_resp;
}
static const char *body_of(const char *resp) {
    const char *b = strstr(resp, "\r\n\r\n");
    return b ? b + 4 : "";
}
static long long mtime_of(const char *rel) {
    char p[600]; struct stat st;
    snprintf(p, sizeof(p), "%s/%s", WEB_ROOT, rel);
    return stat(p, &st) == 0 ? (long long)st.st_mtime : -1;
}
static long long size_of(const char *rel) {
    char p[600]; struct stat st;
    snprintf(p, sizeof(p), "%s/%s", WEB_ROOT, rel);
    return stat(p, &st) == 0 ? (long long)st.st_size : -1;
}
static void set_mtime(const char *rel, long long t) {
    char p[600];
    snprintf(p, sizeof(p), "%s/%s", WEB_ROOT, rel);
    struct utimbuf u; u.actime = (time_t)t; u.modtime = (time_t)t;
    utime(p, &u);
}
static void put(int i, const char *path, const char *text) {
    WEB_FILES[i].path = path;
    WEB_FILES[i].data = (const unsigned char *)text;
    WEB_FILES[i].len = (unsigned int)strlen(text);
}

int main(void) {
    char msg[300], etag[80];
    pms_os_mkdir(PMS_ROOT);
    printf("== extract_web lays the bundle down ==\n");
    put(0, "config.js", "window.PMS_CONFIG={};");
    put(1, "config.js.gz", "NOT-A-REAL-GZIP");
    put(2, "index.html", "<html>build one</html>");
    put(3, "index.html.gz", "GZIP-OF-BUILD-ONE");
    put(4, "lang/ru.js", "(window.PMS_I18N=window.PMS_I18N||{}).ru={};");
    WEB_FILES_COUNT = 5;
    extract_web();
    ck(size_of("index.html") == 22 && size_of("index.html.gz") == 17, "the page and its gzip copy");
    ck(size_of("lang/ru.js") > 0, "a language pack one folder down, folder made on the way");
    ck(size_of("config.js") > 0, "config.js the first time");
    ck(size_of("config.js.gz") < 0, "but NEVER a gzip copy of config.js");

    printf("== an unchanged file keeps its mtime, so its ETag survives a reload of the ELF ==\n");
    long long now = (long long)time(NULL);
    set_mtime("index.html", now - 100);
    set_mtime("index.html.gz", now - 50);
    set_mtime("lang/ru.js", now - 100);
    extract_web();
    ck(mtime_of("index.html") == now - 100, "index.html was not rewritten");
    ck(mtime_of("index.html.gz") == now - 50, "nor was its gzip copy");
    ck(mtime_of("lang/ru.js") == now - 100, "nor the language pack");

    printf("== serve_static: gzip to a client that takes it ==\n");
    snprintf(etag, sizeof(etag), "\"%llx-%llx-gz\"", 22ULL, (unsigned long long)(now - 100));
    const char *r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip, deflate\r\n\r\n");
    ck(strstr(r, "200 OK") != NULL, "200");
    ck(strstr(r, "Content-Encoding: gzip\r\n") != NULL, "Content-Encoding: gzip");
    ck(strstr(r, "Vary: Accept-Encoding\r\n") != NULL, "Vary: Accept-Encoding");
    ck(strstr(r, "Content-Type: text/html; charset=utf-8\r\n") != NULL, "still typed as the page");
    snprintf(msg, sizeof(msg), "ETag is the PLAIN file's tag plus -gz: %s", etag);
    ck(strstr(r, etag) != NULL, msg);
    ck(!strcmp(body_of(r), "GZIP-OF-BUILD-ONE"), "the body is the gzip copy");
    {
        char req[300];
        snprintf(req, sizeof(req), "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\nIf-None-Match: %s\r\n\r\n", etag);
        r = serve("/", req);
        ck(strstr(r, "304 Not Modified") != NULL, "a reload with that tag is a 304");
        ck(strstr(r, "Vary: Accept-Encoding\r\n") != NULL, "...which says it varies too");
        ck(body_of(r)[0] == 0, "...with no body");
    }

    printf("== serve_static: the plain file to a client that does not ==\n");
    r = serve("/index.html", "GET /index.html HTTP/1.1\r\nHost: x\r\n\r\n");
    ck(strstr(r, "Content-Encoding") == NULL, "no Content-Encoding");
    ck(strstr(r, "Vary: Accept-Encoding\r\n") != NULL, "but Vary, because a gzip copy exists");
    snprintf(etag, sizeof(etag), "\"%llx-%llx\"", 22ULL, (unsigned long long)(now - 100));
    ck(strstr(r, etag) != NULL, "and the plain tag");
    ck(!strcmp(body_of(r), "<html>build one</html>"), "and the plain body");
    r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip;q=0\r\n\r\n");
    ck(strstr(r, "Content-Encoding") == NULL, "gzip;q=0 gets the plain file");

    printf("== .js is typed UTF-8, and a file with no gzip copy says nothing about varying ==\n");
    r = serve("/lang/ru.js", "GET /lang/ru.js HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
    ck(strstr(r, "Content-Type: application/javascript; charset=utf-8\r\n") != NULL,
       "application/javascript; charset=utf-8");
    ck(strstr(r, "Vary:") == NULL && strstr(r, "Content-Encoding") == NULL, "no Vary, no encoding");

    printf("== config.js is never served compressed, whatever is on disk ==\n");
    {
        char p[600];
        snprintf(p, sizeof(p), "%s/config.js.gz", WEB_ROOT);
        int fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        (void)!write(fd, "STALE", 5);
        close(fd);
        r = serve("/config.js", "GET /config.js HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding") == NULL && !strcmp(body_of(r), "window.PMS_CONFIG={};"),
           "the deployed config.js, uncompressed");
        unlink(p);
    }

    printf("== a gzip copy OLDER than its page is never served for it ==\n");
    set_mtime("index.html.gz", now - 200);
    r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
    ck(strstr(r, "Content-Encoding") == NULL && !strcmp(body_of(r), "<html>build one</html>"),
       "the plain page instead");

    printf("== a page rewritten under an UNCHANGED gzip row takes its gzip copy along ==\n");
    {
        /* an index.html pushed by hand (or a switch to another build and back): the plain file
           differs from the bundle, the gzip copy on disk is byte-identical to the bundle's row
           and older than the page */
        char p[600];
        snprintf(p, sizeof(p), "%s/index.html", WEB_ROOT);
        int fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        (void)!write(fd, "<html>pushed by hand</html>", 27);
        close(fd);
        set_mtime("index.html", now - 300);
        set_mtime("index.html.gz", now - 500);
        extract_web();
        ck(size_of("index.html") == 22, "the page is put back to the bundle's");
        ck(size_of("index.html.gz") == 17 && mtime_of("index.html.gz") >= mtime_of("index.html"),
           "...and its gzip copy, the same bytes, is at least as new as the page again");
        r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding: gzip\r\n") != NULL && !strcmp(body_of(r), "GZIP-OF-BUILD-ONE"),
           "...so a gzip client gets the compressed page, not the whole one");
        ck(size_of("config.js.gz") < 0, "...and config.js still has no gzip copy");
    }

    printf("== a page KEPT as it is, whose gzip copy fell behind it, gets its copy back ==\n");
    {
        /* the bundle's own bytes, written over the page by something other than extract_web after
           its gzip copy was laid down: the page is kept, so only its copy can be brought up */
        char p[600];
        snprintf(p, sizeof(p), "%s/index.html", WEB_ROOT);
        int fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        (void)!write(fd, "<html>build one</html>", 22);
        close(fd);
        set_mtime("index.html", now - 300);
        set_mtime("index.html.gz", now - 500);
        extract_web();
        ck(mtime_of("index.html") == now - 300, "the page is not rewritten - its ETag survives");
        ck(size_of("index.html.gz") == 17 && mtime_of("index.html.gz") >= mtime_of("index.html"),
           "...but its gzip copy is laid down again, at least as new as the page");
        r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding: gzip\r\n") != NULL && !strcmp(body_of(r), "GZIP-OF-BUILD-ONE"),
           "...so a gzip client gets the compressed page again");
        set_mtime("index.html.gz", now - 200);
        extract_web();
        ck(mtime_of("index.html.gz") == now - 200, "a copy already as new as its page is not touched");
        snprintf(p, sizeof(p), "%s/index.html.gz", WEB_ROOT);
        unlink(p);
        extract_web();
        ck(size_of("index.html.gz") == 17 && mtime_of("index.html.gz") >= mtime_of("index.html"),
           "a missing copy is laid down again");
        ck(mtime_of("index.html") == now - 300, "...and still the page itself is not touched");
    }

    printf("== a kept page whose copy is dated the SAME second is left alone ==\n");
    {
        /* extract_web writes a page and its copy in the same second, so equal mtimes are the
           ordinary state - a copy rewritten then would be rewritten on every load */
        set_mtime("index.html", now - 300);
        set_mtime("index.html.gz", now - 300);
        g_gz_writes = 0;
        extract_web();
        ck(g_gz_writes == 0 && mtime_of("index.html.gz") == now - 300,
           "a copy exactly as new as its page is not written again, and keeps its mtime");
        r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding: gzip\r\n") != NULL, "...and it is the one a gzip client gets");
    }

    printf("== a kept page dated AHEAD of the clock: its copy is laid down once, then settles ==\n");
    {
        /* the page was written while the console's clock ran ahead: a copy dated "now" is still
           older than it - never served, and rewritten on every load */
        set_mtime("index.html", now + 100000);
        set_mtime("index.html.gz", now - 300);
        g_gz_writes = 0;
        extract_web();
        ck(g_gz_writes > 0 && mtime_of("index.html.gz") >= now + 100000,
           "the copy is laid down again and dated no earlier than its page");
        ck(mtime_of("index.html") == now + 100000, "...the page itself is not touched - its ETag stands");
        r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding: gzip\r\n") != NULL && !strcmp(body_of(r), "GZIP-OF-BUILD-ONE"),
           "...so a gzip client gets the compressed page");
        g_gz_writes = 0;
        extract_web();
        ck(g_gz_writes == 0, "...and the next load writes nothing: it has settled");
        set_mtime("index.html", now - 300);
        set_mtime("index.html.gz", now - 200);
    }

    printf("== a gzip copy that does not go down whole is removed, never left to be served ==\n");
    {
        char p[600];
        snprintf(p, sizeof(p), "%s/index.html", WEB_ROOT);
        /* the gzip row itself fails half way (this bundle has the page first, its copy after it) */
        int fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        (void)!write(fd, "<html>pushed by hand</html>", 27);
        close(fd);
        g_fail_gz = 1;
        extract_web();
        g_fail_gz = 0;
        ck(size_of("index.html") == 22, "the page goes down");
        ck(size_of("index.html.gz") < 0, "...its gzip copy fails half way and is removed, not left half written");
        r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
        ck(strstr(r, "Content-Encoding") == NULL && !strcmp(body_of(r), "<html>build one</html>"),
           "...so a gzip client gets the whole page, not a broken one");
        extract_web();
        ck(size_of("index.html.gz") == 17, "the next load lays the copy down");
        /* the copy written WITH its page fails: here the gzip row comes first and is kept, so
           nothing after it in the bundle would ever clean up */
        web_file_t sw = WEB_FILES[2]; WEB_FILES[2] = WEB_FILES[3]; WEB_FILES[3] = sw;
        fd = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
        (void)!write(fd, "<html>pushed by hand</html>", 27);
        close(fd);
        g_fail_gz = 1;
        extract_web();
        g_fail_gz = 0;
        ck(size_of("index.html") == 22 && size_of("index.html.gz") < 0,
           "a copy rewritten along with its page that fails half way is removed too");
        sw = WEB_FILES[2]; WEB_FILES[2] = WEB_FILES[3]; WEB_FILES[3] = sw;
        extract_web();
        ck(size_of("index.html.gz") == 17 && mtime_of("index.html.gz") >= mtime_of("index.html"),
           "...and is back, current, on the next load");
    }

    printf("== a new build: the changed page is rewritten and a gzip copy it no longer carries goes ==\n");
    put(2, "index.html", "<html>build two!</html>");
    WEB_FILES[3] = WEB_FILES[4];          /* drop index.html.gz from the bundle */
    WEB_FILES_COUNT = 4;
    extract_web();
    ck(size_of("index.html") == 23, "index.html is the new build");
    ck(size_of("index.html.gz") < 0, "and the old build's gzip copy is gone");
    r = serve("/", "GET / HTTP/1.1\r\nAccept-Encoding: gzip\r\n\r\n");
    ck(strstr(r, "Content-Encoding") == NULL && !strcmp(body_of(r), "<html>build two!</html>"),
       "so a gzip client gets the new page, not the old compressed one");

    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


# ---- the third program: the upload itself -------------------------------------------------------
# fs_recv_write(), fs_send_check() and fs_send_stat() run unchanged against stand-ins:
#   * SOCK is a "socket" whose reads come from a buffer the check fills (and can cut short, which is
#     a dropped phone) and whose writes are captured - for the checks that need one connection;
#   * PS_BASE.. are pipe sockets for the race: a read BLOCKS until the client sends more, closes, or
#     the server shuts the socket down - which is what a stalled phone looks like to the thread
#     serving it - so two connections run on real threads against one file;
#   * every absolute console path is moved under the temporary folder, so "/data/x" here is
#     <tmp>/console/data/x and nothing on this PC outside that folder is touched;
#   * statvfs answers a free-space figure the checks choose, which is how "no room" is reached
#     without filling a disk; every write() to a file is measured, which is how "at least 256 KB per
#     write" is checked rather than trusted;
#   * usleep sleeps for real, except while a check waits out a writer it has made deaf on purpose
#     (the busy case), where the ten seconds pass as fast as the threads can yield;
#   * gh_send_payload_fd, the one function that would reach GoldHEN's loader, is a stub that counts
#     its calls and reads what it is handed. Nothing here opens a network connection.
UP_PRELUDE = r"""
/* GENERATED by tools/test_ps4_send_guards.py - do not edit. Lifted verbatim from server_ps4.c below. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <limits.h>
#include <errno.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <pthread.h>
#include <sched.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <sys/time.h>
#if defined(_WIN32) || defined(__MINGW32__)
#include <direct.h>
/* stdlib.h declares _fmode on this platform; setting it makes open() binary, as on the console */
__attribute__((constructor)) static void pms_force_binary(void) { _fmode = O_BINARY; }
static int pms_os_mkdir(const char *p) { return _mkdir(p); }
#else
#include <signal.h>
#include <sys/socket.h>
#include <sys/ioctl.h>
static int pms_os_mkdir(const char *p) { return mkdir(p, 0777); }
#endif
#ifndef SHUT_RD
#define SHUT_RD 0
#endif
#ifndef SHUT_WR
#define SHUT_WR 1
#endif
#ifndef SHUT_RDWR
#define SHUT_RDWR 2
#endif
#ifndef SOL_SOCKET
#define SOL_SOCKET 0xffff
#endif
#ifndef SO_RCVTIMEO
#define SO_RCVTIMEO 0x1006
#endif
#define PMS_ROOT "@ROOT@"
#define SOCK 1000
#define SHOP_DATA_DIR  "/data/pkg-mutant-shop"
#define PB_DIR         "/data/pkg-mutant-shop/payloads"
#define HB_DIR         "/data/pkg-mutant-shop/homebrews"
#define GH_PAYLOAD_DIR "/data/payloads"
/* 4.0.0 (CONTRACT B4): payloads_place asks shared/pms_ftype.h's ELF gate. The header needs pread,
   which this platform's C library may not have, and json_str_after, lifted from cheat_core.h below. */
@PREAD_SHIM@
#include "pms_ftype.h"
/* A PAYLOAD'S FIRST 20 BYTES: a 64-bit little-endian ELF, ET_EXEC, x86-64 - what the ELF gate takes */
#define P4E "\x7f" "ELF" "\x02" "\x01" "\x01" "\0\0\0\0\0\0\0\0\0" "\x02" "\0" "\x3e" "\0"
#define P4E_LEN 20

/* A HOOK ON THE LOG (4.0.0): run once, the next time the lifted code logs - payloads_place logs
   "placed" between putting a file in the payload menu and starting it, which is where a delivery that
   replaces the file would land; a check sets it to make that happen there */
static void (*g_ilog_hook)(void);
static void ilog(const char *fmt, ...) {
    (void)fmt;
    void (*h)(void) = g_ilog_hook;
    g_ilog_hook = NULL;
    if (h) h();
}
static long long now_ms(void) { static long long t = 0; return t += 1; }
/* the socket's options have no meaning for a buffer */
static int pms_noop(int fd, ...) { (void)fd; return 0; }
/* A HEAP THAT SAYS NO (4.0.0, VC-9): while g_fail_heap is set every realloc fails - a growing reply
   (p4b_t) then marks itself bad, as on a console out of memory */
static int g_fail_heap;
static void *pms_realloc(void *p, size_t n) { return g_fail_heap ? NULL : realloc(p, n); }
#define realloc(p, n) pms_realloc(p, n)

/* SOCK: reads from g_in (at most g_in_cut bytes in all), writes into g_out */
static const char *g_in; static long long g_in_len, g_in_pos, g_in_cut;
static char g_out[8192]; static size_t g_out_len;
static long long g_wsz[4096]; static int g_wn;          /* sizes of writes to files */
static int g_fail_fwrite;                               /* a drive that refuses every write */
static pthread_mutex_t g_wlock = PTHREAD_MUTEX_INITIALIZER;

/* PIPE SOCKETS: what the client has sent so far is data[0..avail); a read blocks for more */
#define PS_BASE 2000
#define PS_N 16
typedef struct {
    pthread_mutex_t m; pthread_cond_t c;
    const char *data; long long avail, pos;
    int eof;        /* the client closed */
    int shut;       /* shutdown(SHUT_RD or SHUT_RDWR): reads end, as on the console's FreeBSD */
    int wshut;      /* no more writes */
    int deaf;       /* a writer that does not wake when shut down - the busy case */
    int waiting;    /* a reader is blocked right now */
    char out[4096]; size_t outn;
} psock_t;
static psock_t g_ps[PS_N];
static int ps_is(int fd) { return fd >= PS_BASE && fd < PS_BASE + PS_N; }
static ssize_t ps_read(int fd, void *b, size_t n) {
    psock_t *s = &g_ps[fd - PS_BASE];
    pthread_mutex_lock(&s->m);
    for (;;) {
        if (s->shut && !s->deaf) { pthread_mutex_unlock(&s->m); return 0; }
        if (s->pos < s->avail) break;
        if (s->eof) { pthread_mutex_unlock(&s->m); return 0; }
        s->waiting = 1;
        pthread_cond_wait(&s->c, &s->m);
        s->waiting = 0;
    }
    long long left = s->avail - s->pos;
    if ((long long)n > left) n = (size_t)left;
    if (n > 70000) n = 70000;                            /* a network hands over pieces */
    memcpy(b, s->data + s->pos, n);
    s->pos += (long long)n;
    pthread_mutex_unlock(&s->m);
    return (ssize_t)n;
}
static ssize_t ps_write(int fd, const void *b, size_t n) {
    psock_t *s = &g_ps[fd - PS_BASE];
    pthread_mutex_lock(&s->m);
    if (s->shut || s->wshut) { pthread_mutex_unlock(&s->m); return -1; }
    size_t room = sizeof(s->out) - 1 - s->outn;
    if (n > room) n = room;
    memcpy(s->out + s->outn, b, n);
    s->outn += n;
    s->out[s->outn] = 0;
    pthread_mutex_unlock(&s->m);
    return (ssize_t)n;
}
static int pms_shutdown(int fd, int how) {
    if (!ps_is(fd)) {
#if !defined(_WIN32)
        /* a REAL socket (the real-socket race): the kernel's own shutdown() */
        if (fd >= 0 && fd != SOCK) return shutdown(fd, how);
#endif
        return 0;
    }
    psock_t *s = &g_ps[fd - PS_BASE];
    pthread_mutex_lock(&s->m);
    if (how == SHUT_WR) s->wshut = 1;
    else { s->shut = 1; if (how == SHUT_RDWR) s->wshut = 1; }
    pthread_cond_broadcast(&s->c);
    pthread_mutex_unlock(&s->m);
    return 0;
}

static ssize_t pms_read(int fd, void *b, size_t n) {
    if (ps_is(fd)) return ps_read(fd, b, n);
    if (fd != SOCK) return read(fd, b, n);
    long long end = g_in_cut < g_in_len ? g_in_cut : g_in_len;
    long long left = end - g_in_pos;
    if (left <= 0) return 0;
    if ((long long)n > left) n = (size_t)left;
    if (n > 70000) n = 70000;                            /* a network hands over pieces */
    memcpy(b, g_in + g_in_pos, n);
    g_in_pos += (long long)n;
    return (ssize_t)n;
}
static ssize_t pms_write(int fd, const void *b, size_t n) {
    if (ps_is(fd)) return ps_write(fd, b, n);
    if (fd != SOCK) {
        if (g_fail_fwrite) { errno = ENOSPC; return -1; }
        pthread_mutex_lock(&g_wlock);
        if (g_wn < 4096) g_wsz[g_wn++] = (long long)n;
        pthread_mutex_unlock(&g_wlock);
        return write(fd, b, n);
    }
    size_t room = sizeof(g_out) - 1 - g_out_len;
    if (n > room) n = room;
    memcpy(g_out + g_out_len, b, n);
    g_out_len += n;
    g_out[g_out_len] = 0;
    return (ssize_t)n;
}
/* every absolute console path lives under the test folder */
static const char *rp(const char *p, char *buf, size_t sz) {
    if (p && p[0] == '/') { snprintf(buf, sz, "%s%s", PMS_ROOT, p); return buf; }
    return p;
}
@HELD_SWAP@
static int pms_open(const char *p, int fl, ...) {
    char b[1400]; int mode = 0;
    if (fl & O_CREAT) { va_list ap; va_start(ap, fl); mode = va_arg(ap, int); va_end(ap); }
    if (g_held_watch && p && !strcmp(p, g_held_watch) && !(fl & (O_WRONLY | O_RDWR | O_CREAT)))
        return held_open(rp(p, b, sizeof(b)));          /* the held open (HELD_SWAP) */
    return open(rp(p, b, sizeof(b)), fl, mode);
}
static int pms_stat(const char *p, struct stat *st) { char b[1400]; return stat(rp(p, b, sizeof(b)), st); }
static int pms_unlink(const char *p) { char b[1400]; return unlink(rp(p, b, sizeof(b))); }
static int pms_rename(const char *a, const char *z) {
    char b1[1400], b2[1400];
    return rename(rp(a, b1, sizeof(b1)), rp(z, b2, sizeof(b2)));
}
static int pms_mkdir(const char *p) { char b[1400]; return pms_os_mkdir(rp(p, b, sizeof(b))); }
static int pms_rmdir(const char *p) { char b[1400]; return rmdir(rp(p, b, sizeof(b))); }
/* A part that cannot be continued: while g_fail_lseek is set, a seek on a file fails. */
static int g_fail_lseek;
static off_t pms_lseek(int f, off_t o, int w) {
    if (g_fail_lseek && f != SOCK && !ps_is(f)) { errno = EIO; return (off_t)-1; }
    return lseek(f, o, w);
}
struct statvfs { unsigned long long f_bavail, f_frsize, f_blocks; };
static long long g_free = 1LL << 40;
static int pms_statvfs(const char *p, struct statvfs *v) {
    (void)p; v->f_frsize = 4096; v->f_bavail = (unsigned long long)(g_free / 4096); v->f_blocks = 1;
    return 0;
}
/* A wait the check KNOWS will run out (a writer made deaf on purpose) passes as fast as the
   threads can yield; every other wait is real, so the other thread gets the time it needs. */
static int g_fast_wait;
static volatile int g_sleeps;           /* every wait, counted: how "it did not wait" is seen */
/* The one-writer list's own polls (20 ms; this program's helpers poll every 2 ms), counted. A
   clock cannot say "before the list's wait ran out": on Windows a 2 ms sleep takes about 15, so a
   3 s helper wait outlasts the list's 500 polls. A count can. */
static volatile int g_fly_polls;
static int pms_usleep(unsigned us) {
    __sync_fetch_and_add(&g_sleeps, 1);
    if (us >= 10000) __sync_fetch_and_add(&g_fly_polls, 1);
    if (g_fast_wait) { sched_yield(); return 0; }
    return usleep(us);
}
/* the one function that would reach GoldHEN's loader: counted, never run. 4.0.0: it is handed
   the OPEN file the place checked, and reads back what that file holds - the bytes that would have
   gone to the loader; g_gh_ok makes it answer "sent" (nothing is sent either way). Like
   the real one (the loader program runs that) it hands back the sha256 of every byte it read, only
   when it answers "sent" - the sha the place's ran record must name. Defined in UP_MAIN, after the
   lifted sha256; declared here, before the lifted p4_send_checked that calls it. */
static int g_gh_calls, g_gh_ok;
static char g_gh_bytes[64];
static long g_gh_nbytes;
static int gh_send_payload_fd(int in, const char *path, char *why, size_t wsz, char *sent_sha);
/* pb_deploy_all's world: one bundled payload whose release the generated header knows */
#define TB_A "BUNDLED BYTES OF A"
typedef struct { const char *name; const char *filename; int port; int autostart; int udp;
                 const unsigned char *data; const unsigned char *end; } p4pb_entry_t;
static const unsigned char tb_a[] = TB_A;
static const p4pb_entry_t PS4_PAYLOAD_BUNDLE[] = {
  { "a", "a.elf", 0, 0, 0, tb_a, tb_a + sizeof(tb_a) - 1 },
};
#define PS4_PAYLOAD_BUNDLE_COUNT 1
static const struct { const char *file; const char *version; } PAYLOAD_VERSIONS[] = {
  { "a.elf", "v1.2.0" },
};
#define PAYLOAD_VERSIONS_COUNT 1
#define read(f, b, n)            pms_read(f, b, n)
#define write(f, b, n)           pms_write(f, b, n)
#define open(...)                pms_open(__VA_ARGS__)
#define stat(p, s)               pms_stat(p, s)
#define unlink(p)                pms_unlink(p)
#define rename(a, b)             pms_rename(a, b)
#define mkdir(p, m)              pms_mkdir(p)
#define statvfs(p, v)            pms_statvfs(p, v)
#define shutdown(a, b)           pms_shutdown(a, b)
#define setsockopt(a, b, c, d, e) pms_noop(a, b, c, d, e)
#define usleep(us)               pms_usleep(us)
#define lseek(f, o, w)           pms_lseek(f, o, w)
#define rmdir(p)                 pms_rmdir(p)
/* send_status names the asking origin on the real console (cors_line); this program does not test
   that - the gate program does - so a stub keeps it to the plain answer. */
#define CORS_LINE_MAX 264
static void cors_line(int fd, char *out, size_t osz) { (void)fd; (void)osz; out[0] = 0; }
"""

# Inserted right after the lifted one-writer list: the check of positioned writes ALONE switches the
# list off, which is the only way to show they keep a file whole without it.
FLY_SWITCH = r"""
static int g_no_fly;
static int pms_fly_enter(const char *p, int fd, int k) { return g_no_fly ? 1 : fs_fly_enter(p, fd, k); }
static void pms_fly_leave(int fd) { if (!g_no_fly) fs_fly_leave(fd); }
#define fs_fly_enter(p, fd, k) pms_fly_enter(p, fd, k)
#define fs_fly_leave(fd)       pms_fly_leave(fd)
"""

# fs_route's other operations, which this program does not run: each only says it was reached.
FS_STUBS = r"""
static void fs_send_list(int fd, const char *p) { (void)p; send_json(fd, "{\"stub\":\"list\"}"); }
static void fs_send_read_ranged(int fd, const char *p, const char *req) {
    (void)p; (void)req;
    send_json(fd, "{\"stub\":\"read\"}");
}
static void handle_post(int fd, const char *p, const char *b) {
    (void)p; (void)b; send_json(fd, "{\"stub\":\"post\"}");
}
/* 3.99.5: post_dispatch now routes the api:2 write verbs (apply/record/taken/step), each of which
   lives in the full server and needs the api:2 infrastructure. This program lifts post_dispatch to
   prove it still answers POST /api/fs/check itself, so those routes are stubbed (the api:2 program
   runs the real ones). */
#define MISSING_MARK_JSON "{\"ok\":false,\"error\":\"missing_request_header\"}"
static int g_apply_marked = -1;                  /* what post_dispatch handed the apply route (4.0.0 D2) */
static void p4_apply_route(int fd, const char *r, int marked) {
    (void)r; g_apply_marked = marked; send_json(fd, "{\"stub\":\"apply\"}");
}
static void p4_record_route(int fd, const char *r) { (void)r; send_json(fd, "{\"stub\":\"record\"}"); }
static void p4_taken_route(int fd, const char *r)  { (void)r; send_json(fd, "{\"stub\":\"taken\"}"); }
static void p4_step_route(int fd, const char *r)   { (void)r; send_json(fd, "{\"stub\":\"step\"}"); }
/* 4.0.0 (D2, R14): post_dispatch answers POST /api/payloads/place itself, with the request's mark -
   the real payloads_place is lifted further down, after what it needs */
static void payloads_place(int fd, const char *rawpath, int marked);
"""

# payloads_place hands an .elf to p4_place_elf (GoldHEN's primary copy, our copy, the record) - all
# of it the api:2 program runs for real. Here it stands in as "put it in /data/payloads under the
# name it was given", so this program goes on checking what it always checked: the bytes first, the
# names, the cap, the refusals.
PLACE_STUBS = r"""
#define PMS_NOTE_TAG_MAX 119
static pthread_mutex_t g_stage_lock = PTHREAD_MUTEX_INITIALIZER;
static int pms_by_press(const char *by) {
    return by && (!strcmp(by, "pc") || !strcmp(by, "console") || !strcmp(by, "phone"));
}
static int p4_stem_running(const char *stem) { (void)stem; return -1; }
/* the ran record a place writes after a start (A5): written down, so a check can read it */
static int g_ran_calls;
static char g_ran_stem[128], g_ran_sha[72], g_ran_by[16];
static int ran_write(const char *a, const char *b, const char *c, const char *d) {
    (void)c;
    g_ran_calls++;
    snprintf(g_ran_stem, sizeof(g_ran_stem), "%s", a ? a : "");
    snprintf(g_ran_sha, sizeof(g_ran_sha), "%s", b ? b : "");
    snprintf(g_ran_by, sizeof(g_ran_by), "%s", d ? d : "");
    return 0;
}
/* 4.0.0 (E5): the generated table of the catalogue's PS4 .bin payloads - one row, a
   payload whose releases name its file rawcat_v<version>_release_<date>.bin and whose file_as is
   rawcat.bin (the api:2 program carries the same row) */
static const struct { const char *from; const char *asset; const char *file_as; } PAYLOAD_BINS[] = {
  { "Org/rawcat", "rawcat", "rawcat.bin" },
};
#define PAYLOAD_BINS_COUNT 1
/* 4.0.0 (D2): the stand-in writes down the flags it was handed (P4_PUB_REPLACE_OTHER only for a marked
   POST that asked) and gives the choke point's refusal when a check sets one - the real choke point
   runs in the api:2 program */
static int g_place_flags = -1, g_place_refuse;
static int g_place_oom;                  /* the heap says no from the refusal on (VC-9) */
/* the sha the real p4_place_elf hands back - the placed bytes' - when a check sets one */
static char g_place_sha[72];
static int p4_place_elf(const char *src, const char *name, const char *stem, const char *tag,
                        const char *by, int running, int flags, char *dst, size_t dsz, char sha[65],
                        char *mirror, size_t msz, char *other, size_t osz) {
    (void)stem; (void)tag; (void)by; (void)running;
    g_place_flags = flags;
    snprintf(sha, 65, "%s", g_place_sha);
    if (msz) mirror[0] = 0;
    if (other && osz) other[0] = 0;
    if (g_place_refuse) {
        if (g_place_refuse == P4_ERR_OTHER_PROJECT && other && osz) snprintf(other, osz, "Org/kfam-ng");
        if (g_place_oom) g_fail_heap = 1;
        return g_place_refuse;
    }
    snprintf(dst, dsz, "%s/%s", GH_PAYLOAD_DIR, name);
    return strcmp(src, dst) ? p4_copy_replace(src, dst) : 0;
}
/* 4.0.0 (CONTRACT E5): the answer of the known-sha rule, as a check sets it - the real
   p4_raw_bin_known (PAYLOAD_KNOWN, the PB_DIR note) runs in the api:2 program. The stand-in writes
   down what it was asked about: the file and the sha (the sha of the open file's own
   bytes, p4_vet_fd's). */
static int g_known, g_known_calls;
static char g_known_path[800], g_known_sha[72];
static int p4_raw_bin_known(const char *path, const char *sha) {
    g_known_calls++;
    snprintf(g_known_path, sizeof(g_known_path), "%s", path);
    snprintf(g_known_sha, sizeof(g_known_sha), "%s", sha ? sha : "");
    return g_known;
}
"""

UP_MAIN = r"""

/* the loader's stand-in (declared in the prelude): the first bytes kept for the checks, every byte
   hashed with the lifted sha256, the sha handed back only when it answers "sent" */
static int gh_send_payload_fd(int in, const char *path, char *why, size_t wsz, char *sent_sha) {
    (void)path; g_gh_calls++;
    memset(g_gh_bytes, 0, sizeof(g_gh_bytes));
    g_gh_nbytes = in >= 0 ? (long)read(in, g_gh_bytes, sizeof(g_gh_bytes) - 1) : -1;
    pms_sha256_t c;
    pms_sha256_init(&c);
    if (g_gh_nbytes > 0) pms_sha256_update(&c, g_gh_bytes, (size_t)g_gh_nbytes);
    if (in >= 0) {
        char b[4096];
        ssize_t r;
        while ((r = read(in, b, sizeof(b))) > 0) pms_sha256_update(&c, b, (size_t)r);
        close(in);
    }
    snprintf(why, wsz, "%s", g_gh_ok ? "sent it to the payload loader" : "this test does not run payloads");
    if (g_gh_ok && sent_sha) {
        char hex[72];
        pms_sha256_final(&c, hex, sizeof(hex));
        memcpy(sent_sha, hex, 65);
    }
    return g_gh_ok ? 0 : -1;
}

static int g_fail, g_n;
static void ck(int cond, const char *what) {
    g_n++;
    if (!cond) { printf("  FAIL %s\n    reply: %.300s\n", what, g_out); g_fail++; }
    else       printf("  ok   %s\n", what);
}
static void ckr(int cond, const char *what, const char *reply) {
    g_n++;
    if (!cond) { printf("  FAIL %s\n    reply: %.300s\n", what, reply); g_fail++; }
    else       printf("  ok   %s\n", what);
}
static char *g_body;
/* One request: `hdrs` (each line ending \r\n) after the request line, `pre` body bytes arriving
   with the header, the rest through the socket, and the socket going quiet after `cut` body bytes
   in all (-1: never). */
static void post_h(const char *rawpath, const char *hdrs, long long body_off, long long send, int pre,
                   long long cut) {
    static char req[8192];
    int hl = snprintf(req, sizeof(req), "POST %s HTTP/1.1\r\nHost: c\r\n%s\r\n", rawpath, hdrs);
    if (pre > send) pre = (int)send;
    memcpy(req + hl, g_body + body_off, (size_t)pre);
    g_in = g_body + body_off + pre;
    g_in_len = send - pre;
    g_in_pos = 0;
    g_in_cut = cut < 0 ? (1LL << 60) : (cut - pre);
    g_out_len = 0; g_out[0] = 0; g_wn = 0;
    fs_write_route(SOCK, rawpath, req, hl + pre);
}
static void post(const char *rawpath, long long clen, long long body_off, long long send, int pre,
                 long long cut, int with_len) {
    char h[80];
    if (with_len) snprintf(h, sizeof(h), "Content-Length: %lld\r\n", clen);
    else h[0] = 0;
    post_h(rawpath, h, body_off, send, pre, cut);
}
/* A GET through fs_route, the way handle_get hands one over: `hdrs` are the request's header lines
   (each ending \r\n), and NULL means the caller has no request text at all. */
static void check_h(const char *rawpath, const char *hdrs) {
    static char path[4096], req[8192];
    snprintf(path, sizeof(path), "%s", rawpath);
    char *q = strchr(path, '?');
    if (q) *q = 0;
    snprintf(req, sizeof(req), "GET %s HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n%s\r\n",
             rawpath, hdrs ? hdrs : "");
    g_out_len = 0; g_out[0] = 0;
    fs_route(SOCK, path, rawpath, hdrs ? req : NULL);
}
/* the companion's check: no Sec-Fetch headers at all, which may end a stale try */
static void check(const char *rawpath) { check_h(rawpath, ""); }
static long long fsize(const char *p) {
    struct stat st;
    return stat(p, &st) == 0 ? (long long)st.st_size : -1;
}
static int same_as(const char *p, const char *base, long long n) {
    char b[1400];
    FILE *f = fopen(rp(p, b, sizeof(b)), "rb");
    if (!f) return 0;
    char *d = (char *)malloc((size_t)n + 1);
    size_t got = fread(d, 1, (size_t)n + 1, f);
    fclose(f);
    int ok = (long long)got == n && !memcmp(d, base, (size_t)n);
    free(d);
    return ok;
}
static int same_bytes(const char *p, long long off, long long n) { return same_as(p, g_body + off, n); }
/* The size a fresh handle sees. stat() on Windows can still report the size a file had before
   another handle, still open, wrote to it. */
static long long open_size(const char *p) {
    int f = open(p, O_RDONLY);
    if (f < 0) return -1;
    long long n = (long long)lseek(f, 0, SEEK_END);
    close(f);
    return n;
}
static void make_file(const char *p, const char *text) {
    int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    (void)!write(f, text, strlen(text));
    close(f);
}
static void make_from(const char *p, const char *base, long long n) {
    int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    while (n > 0) {
        long long k = n > (1 << 20) ? (1 << 20) : n;
        (void)!write(f, base, (size_t)k);
        base += k; n -= k;
    }
    close(f);
}
/* an ELF-looking file of exactly `size` bytes, without writing them all - since 4.0.0 a real
   payload's header (P4E: 64-bit, x86-64, ET_EXEC), because the place route asks the ELF gate */
static void make_sized(const char *p, long long size) {
    int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    (void)!write(f, P4E, P4E_LEN);
    lseek(f, (off_t)(size - 1), SEEK_SET);
    (void)!write(f, "!", 1);
    close(f);
}
/* `n` bytes: `head` (hn bytes) and then zeros - an ELF header of a given shape, a raw payload */
static void make_head(const char *p, const void *head, size_t hn, long long size) {
    int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    (void)!write(f, head, hn);
    if (size > (long long)hn) { lseek(f, (off_t)(size - 1), SEEK_SET); (void)!write(f, "", 1); }
    close(f);
}
/* 4.0.0: a delivery that replaces a placed file between the place and its start - with a
   plugin (an SCE module header), or with other raw bytes */
static void swap_place_to_plugin(void) {
    unsigned char h[64];
    memset(h, 0, sizeof(h));
    memcpy(h, "\x7f" "ELF", 4);
    h[4] = 2; h[5] = 1; h[6] = 1;
    h[16] = 0x18; h[17] = 0xFE; h[18] = 0x3E;
    make_head("/data/payloads/swapp.elf", h, sizeof(h), 4096);
}
static void swap_place_to_other_raw(void) { make_head("/data/payloads/swapr.bin", "\xEB\x3E OTHER RAW", 12, 4096); }
/* ...or with ANOTHER PAYLOAD - an ELF the gate passes, other bytes, another size */
#define HELDQ_OTHER P4E " HELDQ ANOTHER PAYLOAD"
static void swap_place_to_other_payload(void) {
    make_head("/data/payloads/heldq.elf", HELDQ_OTHER, P4E_LEN + 22, 2048);
}
static int file_is(const char *p, const char *text) {
    char b[1400], d[256];
    FILE *f = fopen(rp(p, b, sizeof(b)), "rb");
    if (!f) return 0;
    size_t n = fread(d, 1, sizeof(d), f);
    fclose(f);
    return n == strlen(text) && !memcmp(d, text, n);
}
/* the reply's body, from the first '{' */
static const char *json_of(const char *resp) {
    const char *b = strchr(resp, '{');
    return b ? b : "";
}

/* ---- the race: pipe sockets and the connections on them ---- */
static void ps_open(int i, const char *data, long long avail, int eof) {
    psock_t *s = &g_ps[i];
    pthread_mutex_lock(&s->m);
    s->data = data; s->avail = avail; s->pos = 0; s->eof = eof;
    s->shut = s->wshut = s->deaf = s->waiting = 0;
    s->outn = 0; s->out[0] = 0;
    pthread_mutex_unlock(&s->m);
}
static void ps_feed(int i, long long avail, int eof) {
    psock_t *s = &g_ps[i];
    pthread_mutex_lock(&s->m);
    s->avail = avail; s->eof = eof;
    pthread_cond_broadcast(&s->c);
    pthread_mutex_unlock(&s->m);
}
static void ps_hear(int i) {
    psock_t *s = &g_ps[i];
    pthread_mutex_lock(&s->m);
    s->deaf = 0;
    pthread_cond_broadcast(&s->c);
    pthread_mutex_unlock(&s->m);
}
/* until the connection on socket i has read `want` bytes and is blocked waiting for more */
static int ps_wait_blocked(int i, long long want) {
    for (int t = 0; t < 3000; t++) {
        pthread_mutex_lock(&g_ps[i].m);
        int ok = g_ps[i].waiting && g_ps[i].pos == want;
        pthread_mutex_unlock(&g_ps[i].m);
        if (ok) return 1;
        usleep(2000);
    }
    return 0;
}
typedef struct { int fd; char raw[400]; char req[700]; int hl; pthread_t t; } job_t;
static void job_make(job_t *j, int sock, const char *path, long long off, long long cl) {
    j->fd = PS_BASE + sock;
    snprintf(j->raw, sizeof(j->raw), "/api/fs/write?path=%s&offset=%lld&resume=1", path, off);
    /* THE PAGE'S OWN WRITE: a private Host and the mark, so it may end a stale try (N4). */
    j->hl = snprintf(j->req, sizeof(j->req),
                     "POST %s HTTP/1.1\r\nHost: 10.0.0.86:8710\r\nX-PMS-Request: 1\r\n"
                     "Content-Length: %lld\r\n\r\n", j->raw, cl);
}
static void *job_run(void *a) {
    job_t *j = (job_t *)a;
    fs_recv_write(j->fd, j->raw, j->req, j->hl, 0, request_may_kick(j->req));
    return NULL;
}
static void job_start(job_t *j, int sock, const char *path, long long off, long long cl) {
    job_make(j, sock, path, off, cl);
    pthread_create(&j->t, NULL, job_run, j);
}
static void job_now(job_t *j, int sock, const char *path, long long off, long long cl) {
    job_make(j, sock, path, off, cl);
    job_run(j);
}
static char *g_rb;
#define RN 3000000LL                 /* the whole file */
#define RK 300000LL                  /* what the .part held when the stalled piece started */
#define RHELD 100000LL               /* what that piece received and never wrote */
static void race_part(const char *path) {
    char part[400];
    snprintf(part, sizeof(part), "%s.part", path);
    unlink(path);
    make_from(part, g_rb, RK);
}
static void part_of(const char *path, char *out, size_t sz) { snprintf(out, sz, "%s.part", path); }
#if !defined(_WIN32)
static long long wall_ms(void) {
    struct timeval tv;
    gettimeofday(&tv, NULL);
    return (long long)tv.tv_sec * 1000 + tv.tv_usec / 1000;
}
/* until nothing is left unread on a real socket: its reader holds every byte sent */
static int sock_drained(int fd) {
    for (int t = 0; t < 3000; t++) {
        int n = -1;
        if (ioctl(fd, FIONREAD, &n) == 0 && n == 0) return 1;
        usleep(2000);
    }
    return 0;
}
static void sock_reply(int fd, char *out, size_t sz) {
    size_t o = 0;
    while (o + 1 < sz) {
        ssize_t r = read(fd, out + o, sz - 1 - o);
        if (r <= 0) break;
        o += (size_t)r;
    }
    out[o] = 0;
}
#endif

/* how many entries the one-writer list holds for `path` right now, and a wait for that number */
static int fly_count(const char *path) {
    int n = 0;
    pthread_mutex_lock(&g_fs_fly_lock);
    for (int i = 0; i < FS_FLY_MAX; i++)
        if (g_fs_fly[i].state && !strcmp(g_fs_fly[i].path, path)) n++;
    pthread_mutex_unlock(&g_fs_fly_lock);
    return n;
}
static int fly_wait(const char *path, int n) {
    for (int t = 0; t < 1500; t++) {
        if (fly_count(path) == n) return 1;
        usleep(2000);
    }
    return 0;
}
/* until the connection on socket i has answered with `needle` in its reply (3 s at most) */
static int ps_wait_out(int i, const char *needle) {
    for (int t = 0; t < 1500; t++) {
        pthread_mutex_lock(&g_ps[i].m);
        int ok = strstr(g_ps[i].out, needle) != NULL;
        pthread_mutex_unlock(&g_ps[i].m);
        if (ok) return 1;
        usleep(2000);
    }
    return 0;
}
static int ps_was_shut(int i) {
    pthread_mutex_lock(&g_ps[i].m);
    int v = g_ps[i].shut;
    pthread_mutex_unlock(&g_ps[i].m);
    return v;
}
/* a check on a thread of its own, for the cases where it must wait beside a write */
static char g_ck_raw[600];
static const char *g_ck_hdrs;
static void *check_run(void *a) { (void)a; check_h(g_ck_raw, g_ck_hdrs); return NULL; }
/* percent-encode everything outside A-Z a-z 0-9 . _ - (and /, so a src stays readable) */
static void pct(const char *in, char *out, size_t sz, int keep_slash) {
    static const char HX[] = "0123456789ABCDEF";
    size_t j = 0;
    for (; *in && j + 4 < sz; in++) {
        unsigned char c = (unsigned char)*in;
        if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '.' ||
            c == '_' || c == '-' || (keep_slash && c == '/'))
            out[j++] = (char)c;
        else { out[j++] = '%'; out[j++] = HX[c >> 4]; out[j++] = HX[c & 15]; }
    }
    out[j] = 0;
}

int main(void) {
    const long long BIG = 2621440 + 123;        /* 2.5 MB and a bit: several fills of any buffer */
    char raw[600], first[8192], pp[400];
    g_body = (char *)malloc((size_t)BIG);
    for (long long i = 0; i < BIG; i++) g_body[i] = (char)((i * 7 + i / 251) & 0xff);
    g_rb = (char *)malloc((size_t)RN);
    for (long long i = 0; i < RN; i++) g_rb[i] = (char)((i * 13 + i / 509) & 0xff);
    for (int i = 0; i < PS_N; i++) { pthread_mutex_init(&g_ps[i].m, NULL); pthread_cond_init(&g_ps[i].c, NULL); }
    pms_os_mkdir(PMS_ROOT);
    mkdir("/data", 0777); mkdir("/mnt", 0777); mkdir("/mnt/usb0", 0777);
#if !defined(_WIN32)
    signal(SIGPIPE, SIG_IGN);       /* a reply to a connection that was shut down is not a crash */
#endif

    printf("== qparam_fit: a value that does not fit is refused, never cut ==\n");
    {
        char b8[8];
        static char big[1400], ob[1100];
        ck(qparam_fit("/x?k=1234567&z=1", "k", b8, sizeof(b8)) == 1 && !strcmp(b8, "1234567"),
           "a value that fits exactly is all there (1)");
        ck(qparam_fit("/x?k=12345678", "k", b8, sizeof(b8)) == -1, "...one byte more does not fit (-1)");
        ck(qparam_fit("/x?k=%41%42%43%44%45%46%47", "k", b8, sizeof(b8)) == 1 && !strcmp(b8, "ABCDEFG"),
           "%XX counts as the one byte it decodes to");
        ck(qparam_fit("/x?k=%4", "k", b8, sizeof(b8)) == 1 && !strcmp(b8, "%4"),
           "a broken escape is the bytes url_decode keeps");
        ck(qparam_fit("/x?j=1", "k", b8, sizeof(b8)) == 0, "absent: 0");
        ck(qparam_fit("/x?k=", "k", b8, sizeof(b8)) == 1 && !b8[0], "empty: there, and empty");
        ck(qparam_fit("/x?kk=1&k=2", "k", b8, sizeof(b8)) == 1 && !strcmp(b8, "2"),
           "the same parameter qparam reads, not one whose name merely starts with it");
        ck(qparam_fit("/x?k=a%00b", "k", b8, sizeof(b8)) == -2, "a NUL (%00) inside it: -2, however short");
        ck(qparam_fit("/x?k=%00", "k", b8, sizeof(b8)) == -2, "...or as the whole of it");
        int k = snprintf(big, sizeof(big), "/x?k=");
        for (int i = 0; i < 400; i++) k += snprintf(big + k, sizeof(big) - (size_t)k, "%%41");
        ck(qparam_fit(big, "k", ob, sizeof(ob)) == -1,
           "a value longer than qparam copies (1200 encoded bytes) is refused, though it would decode to 400");
    }

    printf("== fs_q_number: a byte count in the query is read exactly as the PS5 reads one ==\n");
    {
        /* forty zeros then 7; 62 zeros then 7 (63 characters, the most it reads); 63 zeros then 7 */
        static char z40[120], z62[120], z63[120];
        snprintf(z40, sizeof(z40), "/x?size=%040d7", 0);
        snprintf(z62, sizeof(z62), "/x?size=%062d7", 0);
        snprintf(z63, sizeof(z63), "/x?size=%063d7", 0);
        struct { const char *raw; int rc; long long v; } Q[] = {
            { "/x?size=17", 1, 17 }, { "/x?a=1&size=00017&b=2", 1, 17 }, { "/x?size=0", 1, 0 },
            { "/x?size=0000", 1, 0 },
            { "/x?size=1125899906842624", 1, 1125899906842624LL },
            { "/x?size=1125899906842625", -2, 0 },
            { "/x?size=9999999999999999", -2, 0 },           /* 16 digits, past 1 PiB: too large */
            { "/x?size=99999999999999999", -1, 0 },          /* 17 significant digits: not a byte count */
            { "/x?size=99999999999999999999x", -1, 0 },      /* not all digits, however large */
            { "/x?size=1234567890123456x", -1, 0 },
            { "/x?size=00000000000000000000001", 1, 1 },     /* leading zeros are still a number */
            { z40, 1, 7 }, { z62, 1, 7 },
            { z63, -1, 0 },                                  /* longer than it reads: refused, not cut */
            { "/x?size=%00", -1, 0 },                        /* a NUL is not "no size": not a number */
            { "/x?size=7%00junk", -1, 0 },                   /* ...nor the 7 before it */
            { "/x?size=17x", -1, 0 }, { "/x?size=-5", -1, 0 }, { "/x?size=%2017", -1, 0 },
            { "/x?size=17%20", -1, 0 }, { "/x?size=1e3", -1, 0 },
            { "/x?size=", 0, 0 }, { "/x", 0, 0 }, { "/x?sizes=5", 0, 0 },
            { 0, 0, 0 } };
        for (int i = 0; Q[i].raw; i++) {
            long long v = -7;
            int rc = fs_q_number(Q[i].raw, "size", &v);
            char m[200];
            snprintf(m, sizeof(m), "%.80s -> %s", Q[i].raw, Q[i].rc == 1 ? "a number" : Q[i].rc == 0 ?
                     "absent" : Q[i].rc == -2 ? "past 1 PiB" : "not a byte count");
            ck(rc == Q[i].rc && v == (rc == 1 ? Q[i].v : 0), m);
        }
    }

    printf("== a whole upload ==\n");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/game.pkg", BIG, 0, BIG, 3000, -1, 1);
    ck(strstr(g_out, "200 OK") && strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":2621563"),
       "200 ok, with the final size");
    ck(same_bytes("/data/pkg-mutant-shop/uploads/game.pkg", 0, BIG),
       "every byte is in place, the ones that came with the header first");
    ck(fsize("/data/pkg-mutant-shop/uploads/game.pkg.part") < 0, "no .part left behind");
    {
        int small = 0;
        for (int i = 0; i + 1 < g_wn; i++) if (g_wsz[i] < 262144) small++;
        char m[160];
        snprintf(m, sizeof(m), "every write but the last is at least 256 KB (%d writes)", g_wn);
        ck(g_wn >= 2 && small == 0, m);
    }

    printf("== a file that is already there is replaced ==\n");
    make_file("/data/pkg-mutant-shop/uploads/small.txt", "the old contents, longer than the new");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/small.txt", 1000, 5, 1000, 1000, -1, 1);
    ck(strstr(g_out, "\"ok\":true") != NULL && same_bytes("/data/pkg-mutant-shop/uploads/small.txt", 5, 1000),
       "the new bytes, and only them");

    printf("== refusals, each before anything is created ==\n");
    post("/api/fs/write?path=/system_data/priv/mms/app.db", 10, 0, 10, 10, -1, 1);
    ck(strstr(g_out, "403") && strstr(g_out, "\"error\":\"path_not_allowed\"") && strstr(g_out, "\"detail\":"),
       "outside the allowed roots: 403 path_not_allowed with a sentence");
    ck(fsize("/system_data/priv/mms/app.db.part") < 0, "...and nothing was written");
    post("/api/fs/write?path=/mnt/usb0/homebrews/x.pkg", 10, 0, 10, 10, -1, 1);
    ck(strstr(g_out, "409") && strstr(g_out, "\"error\":\"drive_not_mounted\""),
       "an empty /mnt/usb0: 409 drive_not_mounted");
    ck(fsize("/mnt/usb0/homebrews") < 0, "...and no folder was made on the system partition");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/x.bin", 10, 0, 10, 10, -1, 0);
    ck(strstr(g_out, "411") != NULL, "no Content-Length: 411");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/x.bin&offset=abc", 10, 0, 10, 10, -1, 1);
    ck(strstr(g_out, "400") && strstr(g_out, "\"error\":\"bad_offset\""), "offset=abc: 400 bad_offset");
    g_free = 10LL << 20;
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/big.pkg", 1LL << 20, 0, 0, 0, -1, 1);
    ck(strstr(g_out, "507") && strstr(g_out, "\"error\":\"no_space\"") &&
       strstr(g_out, "\"need\":17825792") && strstr(g_out, "\"free\":10485760"),
       "1 MB into 10 MB free: 507 no_space, need = 1 MB + 16 MB, free = 10 MB");
    ck(fsize("/data/pkg-mutant-shop/uploads/big.pkg.part") < 0, "...before a byte was written");
    g_free = 1LL << 40;

    printf("== the Content-Length clamp: a size is a plain number up to 1 PiB, or 413 ==\n");
    {
        static const char *BAD[] = {
            "Content-Length: 9223372036854775807\r\n", "Content-Length: -5\r\n",
            "Content-Length: abc\r\n", "Content-Length: 1125899906842625\r\n",
            "Content-Length:\r\n", "Content-Length: 12x\r\n", 0 };
        for (int i = 0; BAD[i]; i++) {
            post_h("/api/fs/write?path=/data/pkg-mutant-shop/uploads/huge.pkg", BAD[i], 0, 10, 10, -1);
            char m[200];
            snprintf(m, sizeof(m), "\"%.*s\": 413 too_large with a sentence", (int)strlen(BAD[i]) - 2, BAD[i]);
            ck(strstr(g_out, "413 Payload Too Large") && strstr(g_out, "\"error\":\"too_large\"") &&
               strstr(g_out, "\"detail\":"), m);
            ck(fsize("/data/pkg-mutant-shop/uploads/huge.pkg.part") < 0, "...and nothing was created");
        }
        post_h("/api/fs/write?path=/data/pkg-mutant-shop/uploads/huge.pkg",
               "Content-Length: 1125899906842624\r\n", 0, 10, 10, -1);
        ck(strstr(g_out, "507") && strstr(g_out, "\"need\":1125900175278080"),
           "exactly 1 PiB is a size, and the room check answers it (507, need = 1 PiB + 256 MB)");
    }

    printf("== a header name counts only at the start of a line ==\n");
    post_h("/api/fs/write?path=/data/pkg-mutant-shop/uploads/h1.bin",
           "X-Content-Length: 5\r\nContent-Length: 1000\r\n", 0, 1000, 1000, -1);
    ck(strstr(g_out, "\"size\":1000") && same_bytes("/data/pkg-mutant-shop/uploads/h1.bin", 0, 1000),
       "X-Content-Length: 5 before the real header: all 1000 bytes are written");
    post_h("/api/fs/write?path=/data/pkg-mutant-shop/uploads/h2.bin&note=content-length:9",
           "Content-Length: 1000\r\n", 0, 1000, 1000, -1);
    ck(strstr(g_out, "\"size\":1000") && same_bytes("/data/pkg-mutant-shop/uploads/h2.bin", 0, 1000),
       "content-length:9 inside the request target: all 1000 bytes are written");

    printf("== the PS5's order: a bad length before the path, a missing one after it, the offset before "
           "the disk ==\n");
    {
        struct { int write; const char *raw; const char *hdr; const char *status; const char *err;
                 const char *what; } O[] = {
            { 1, "/api/fs/write?path=/system_data/priv/mms/app.db", "Content-Length: abc\r\n",
              "413 Payload Too Large", "too_large",
              "fs/write to a path it may not write, with a length that is not a number: 413, not 403" },
            { 1, "/api/fs/write?path=/system_data/priv/mms/app.db", "Content-Length: 1125899906842625\r\n",
              "413 Payload Too Large", "too_large", "...and with a length past 1 PiB: 413" },
            { 1, "/api/fs/write", "Content-Length: -5\r\n", "413 Payload Too Large", "too_large",
              "...and with no path at all: 413 still comes first" },
            { 1, "/api/fs/write?path=/system_data/priv/mms/app.db", "", "403 Forbidden", "path_not_allowed",
              "no Content-Length at all: the path is refused first (403)" },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/o.bin&offset=abc", "",
              "411 Length Required", "content-length required",
              "...and on an allowed path 411, before the offset is looked at" },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/o.bin&offset=1125899906842625",
              "Content-Length: 10\r\n", "400 Bad Request", "bad_offset",
              "an offset past 1 PiB: 400 bad_offset, not 409 offset_mismatch" },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/o.bin&offset=00000000000000000001",
              "Content-Length: 10\r\n", "409 Conflict", "offset_mismatch",
              "an offset of twenty digits reading 1 is offset 1 (no .part: 409), as on the PS5" },
            { 0, "/api/fs/check?path=/system_data/priv/mms/app.db&size=abc", 0, "400 Bad Request", "bad_size",
              "fs/check of a path it may not write, with a size that is not a number: 400 bad_size, not 403" },
            { 0, "/api/fs/check?path=/system_data/priv/mms/app.db&size=1125899906842625", 0,
              "413 Payload Too Large", "too_large", "...and with a size past 1 PiB: 413" },
            { 0, "/api/fs/check?path=/system_data/priv/mms/app.db", 0, "400 Bad Request", "bad_size",
              "...and with no size at all: 400 bad_size" },
            { 0, "/api/fs/check", 0, "400 Bad Request", "bad_size",
              "no path and no size: the size is asked about first" },
            { 0, "/api/fs/check?path=/system_data/priv/mms/app.db&size=10&offset=abc", 0, "403 Forbidden",
              "path_not_allowed", "a usable size: then the path (403), before the offset" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=100&offset=101", 0,
              "400 Bad Request", "bad_offset", "an offset past the size: 400 bad_offset, as on the PS5" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=100&offset=1125899906842625", 0,
              "400 Bad Request", "bad_offset", "an offset past 1 PiB: 400 bad_offset" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=100&offset=100", 0,
              "409 Conflict", "offset_mismatch",
              "an offset AT the size is inside the file: on to the disk checks (no .part: 409)" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=0&offset=5", 0,
              "400 Bad Request", "bad_offset", "an offset past a size of 0: 400 bad_offset" },
            { 0, "/api/fs/check?size=abc", 0, "400 Bad Request", "bad_size",
              "THE ROUTE: no path and a size that is not a number - bad_size, before the path is asked for" },
            { 0, "/api/fs/check?path=rel/x&size=2000000000000000", 0, "413 Payload Too Large", "too_large",
              "THE ROUTE: a relative path with a size past 1 PiB - 413, before the path" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=99999999999999999", 0,
              "400 Bad Request", "bad_size", "a size of 17 significant digits: 400 bad_size, as on the PS5" },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/o.bin&size=1234567890123456x", 0,
              "400 Bad Request", "bad_size", "...and 16 digits with junk after them: 400 bad_size, not 413" },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/o.bin&offset=99999999999999999",
              "Content-Length: 10\r\n", "400 Bad Request", "bad_offset",
              "an offset of 17 significant digits: 400 bad_offset" },
            { 0, 0, 0, 0, 0, 0 } };
        for (int i = 0; O[i].raw; i++) {
            if (O[i].write) post_h(O[i].raw, O[i].hdr, 0, 10, 10, -1);
            else check(O[i].raw);
            char e[80];
            snprintf(e, sizeof(e), "\"error\":\"%s\"", O[i].err);
            ck(!strncmp(g_out, "HTTP/1.1 ", 9) && !strncmp(g_out + 9, O[i].status, strlen(O[i].status)) &&
               strstr(g_out, e) != NULL, O[i].what);
        }
        ck(fsize("/data/pkg-mutant-shop/uploads/o.bin.part") < 0 && fsize("/system_data") < 0,
           "...and none of it created anything");
    }

    printf("== offset=<forty zeros>7 is offset 7: the part is continued, never started again ==\n");
    {
        char want[16];
        memcpy(want, g_rb, 7);
        memcpy(want + 7, g_body, 3);
        make_from("/data/pkg-mutant-shop/uploads/z.pkg.part", g_rb, 7);
        snprintf(raw, sizeof(raw), "/api/fs/write?path=/data/pkg-mutant-shop/uploads/z.pkg&offset=%040d7"
                 "&resume=1", 0);
        post(raw, 3, 0, 3, 3, -1, 1);
        ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":10"),
           "the 3 bytes go on after the 7 already there: 200, size 10");
        ck(same_as("/data/pkg-mutant-shop/uploads/z.pkg", want, 10), "...and the part was not truncated first");
    }

    printf("== a value holding a NUL is refused - never read as the part before it ==\n");
    {
        make_from("/data/pkg-mutant-shop/uploads/n0.pkg.part", g_rb, 5000);
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/n0.pkg&offset=%00&resume=1", 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_offset\""),
           "offset=%00: 400 bad_offset, not \"no offset\" (which starts a NEW part)");
        ck(fsize("/data/pkg-mutant-shop/uploads/n0.pkg.part") == 5000, "...and the part being resumed is untouched");
        unlink("/data/pkg-mutant-shop/uploads/n0.pkg.part");
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/n1.elf%00.bin", 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_path\"") &&
           strstr(g_out, "That file name has a character the console cannot use. Rename it and send it again."),
           "path=...n1.elf%00.bin: 400 bad_path with the sentence");
        ck(fsize("/data/pkg-mutant-shop/uploads/n1.elf") < 0 && fsize("/data/pkg-mutant-shop/uploads/n1.elf.part") < 0,
           "...and nothing was written under the name before the NUL");
        check("/api/fs/stat?path=/data/pkg-mutant-shop/uploads/r.pkg%00x");
        ck(strstr(g_out, "\"error\":\"bad_path\"") != NULL, "fs/stat of such a path: bad_path, not the file before it");
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/x%00y&size=10");
        ck(strstr(g_out, "\"error\":\"bad_path\"") != NULL, "fs/check of one: bad_path");
    }

    printf("== a path too long to read whole is refused, never cut to another file ==\n");
    {
        static char lp[1300], lr[1500];
        int k = snprintf(lp, sizeof(lp), "/data/pkg-mutant-shop/uploads/");
        while (k < 1100) lp[k++] = 'a';
        memcpy(lp + k, ".bin", 5);
        static const struct { const char *fmt, *what; } R[] = {
            { "/api/fs/stat?path=%s", "fs/stat" }, { "/api/fs/list?path=%s", "fs/list" },
            { "/api/fs/read?path=%s", "fs/read" }, { "/api/fs/check?path=%s&size=10", "fs/check" },
            { 0, 0 } };
        for (int i = 0; R[i].fmt; i++) {
            snprintf(lr, sizeof(lr), R[i].fmt, lp);
            check(lr);
            char m[200];
            snprintf(m, sizeof(m), "%s of an 1104-byte path: 400 path_too_long with the sentence", R[i].what);
            ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"path_too_long\"") &&
               strstr(g_out, "That file name is too long for the console. Shorten it and send it again."), m);
        }
        snprintf(lr, sizeof(lr), "/api/fs/write?path=%s", lp);
        post(lr, 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"path_too_long\""),
           "fs/write of it: 400 path_too_long, not the 403 its first 1023 bytes would get");
        lp[1023] = 0;                                    /* the most the buffer holds, whole */
        snprintf(lr, sizeof(lr), "/api/fs/stat?path=%s", lp);
        check(lr);
        ck(strstr(g_out, "200 OK") && !strstr(g_out, "path_too_long"), "a 1023-byte path still fits: 200");
        lp[1023] = 'a'; lp[1024] = 0;
        snprintf(lr, sizeof(lr), "/api/fs/stat?path=%s", lp);
        check(lr);
        ck(strstr(g_out, "path_too_long") != NULL, "...and one byte more does not");
    }

    printf("== an upload whose header never ends: 431 header_incomplete, the PS5's answer ==\n");
    {
        static const char HI[] = "POST /api/fs/write?path=/data/pkg-mutant-shop/uploads/hi.bin HTTP/1.1\r\n"
                                 "Host: c\r\nContent-Length: 5\r\nX-Pad: aaaaaaaa";
        g_out_len = 0; g_out[0] = 0;
        g_in = ""; g_in_len = 0; g_in_pos = 0; g_in_cut = 0;
        fs_write_route(SOCK, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/hi.bin", HI, (int)strlen(HI));
        ck(!strncmp(g_out, "HTTP/1.1 431 Request Header Fields Too Large", 44) &&
           strstr(g_out, "\"error\":\"header_incomplete\"") &&
           strstr(g_out, "The upload's request header did not arrive in full, so nothing was written."),
           "431 header_incomplete with the sentence");
        ck(fsize("/data/pkg-mutant-shop/uploads/hi.bin.part") < 0 && fsize("/data/pkg-mutant-shop/uploads/hi.bin") < 0,
           "...and nothing was written");
    }

    printf("== a drive that refuses a write: \"short write\", the PS5's code, with a sentence that says why ==\n");
    g_fail_fwrite = 1;
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/wf.bin&resume=1", 1000, 0, 1000, 1000, -1, 1);
    g_fail_fwrite = 0;
    ck(strstr(g_out, "500 Internal Server Error") && strstr(g_out, "\"error\":\"short write\"") &&
       strstr(g_out, "the drive may be full or read-only") && !strstr(g_out, "write_failed"),
       "500 short write, and the sentence names the drive");
    unlink("/data/pkg-mutant-shop/uploads/wf.bin.part");

    printf("== resume: a dropped connection keeps what arrived, and the rest goes on after it ==\n");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/r.pkg&resume=1", 1000000, 0, 1000000, 500,
         600000, 1);
    ck(strstr(g_out, "500") && strstr(g_out, "\"kept\":true") && strstr(g_out, "\"have\":600000"),
       "a short read: kept, and it says how much is there");
    ck(fsize("/data/pkg-mutant-shop/uploads/r.pkg.part") == 600000 &&
       same_bytes("/data/pkg-mutant-shop/uploads/r.pkg.part", 0, 600000),
       "...and the .part holds exactly the bytes that arrived");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/r.pkg&offset=500000&resume=1", 10, 0, 10, 10,
         -1, 1);
    ck(strstr(g_out, "409") && strstr(g_out, "\"error\":\"offset_mismatch\"") && strstr(g_out, "\"have\":600000"),
       "the wrong offset: 409 offset_mismatch, with what is really there");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/r.pkg&offset=600000&resume=1", 400000, 600000,
         400000, 200, -1, 1);
    ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":1000000"),
       "the right offset: the rest goes on after it and the file is whole");
    ck(same_bytes("/data/pkg-mutant-shop/uploads/r.pkg", 0, 1000000), "...byte for byte");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/none.pkg&offset=10", 10, 0, 10, 10, -1, 1);
    ck(strstr(g_out, "409") && strstr(g_out, "\"have\":-1"), "an offset with no .part at all: have -1");
    ck(fsize("/data/pkg-mutant-shop/uploads/none.pkg.part") < 0, "...and none is made");

    printf("== offset absent, empty or 0: a NEW .part, whatever is already there ==\n");
    {
        static const char *Q[] = { "", "&offset=", "&offset=0", "&offset=000", 0 };
        for (int i = 0; Q[i]; i++) {
            make_from("/data/pkg-mutant-shop/uploads/f.pkg.part", g_rb, 5000);   /* an older, longer one */
            snprintf(raw, sizeof(raw), "/api/fs/write?path=/data/pkg-mutant-shop/uploads/f.pkg%s&resume=1", Q[i]);
            post(raw, 1000, 7, 1000, 300, -1, 1);
            char m[200];
            snprintf(m, sizeof(m), "\"%s\": 200, and the file is exactly the 1000 bytes sent", Q[i]);
            ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":1000") &&
               same_bytes("/data/pkg-mutant-shop/uploads/f.pkg", 7, 1000), m);
        }
        unlink("/data/pkg-mutant-shop/uploads/f.pkg.part");
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/g.pkg&offset=0", 1000, 0, 1000, 100, -1, 1);
        ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":1000"),
           "offset=0 with no .part at all starts one, as on the PS5");
    }

    printf("== resume=1 is any value but \"\" and \"0\" ==\n");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/d.pkg", 1000000, 0, 1000000, 100, 300000, 1);
    ck(strstr(g_out, "500") && strstr(g_out, "\"kept\":false") &&
       fsize("/data/pkg-mutant-shop/uploads/d.pkg.part") < 0,
       "no resume: the .part is deleted, as it always was");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/d.pkg&resume=0", 1000000, 0, 1000000, 100, 300000, 1);
    ck(strstr(g_out, "\"kept\":false") && fsize("/data/pkg-mutant-shop/uploads/d.pkg.part") < 0,
       "resume=0: likewise");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/d.pkg&resume=", 1000000, 0, 1000000, 100, 300000, 1);
    ck(strstr(g_out, "\"kept\":false") && fsize("/data/pkg-mutant-shop/uploads/d.pkg.part") < 0,
       "resume= (empty): likewise");
    post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/d.pkg&resume=yes", 1000000, 0, 1000000, 100, 300000, 1);
    ck(strstr(g_out, "\"kept\":true") && fsize("/data/pkg-mutant-shop/uploads/d.pkg.part") == 300000,
       "resume=yes: kept");
    unlink("/data/pkg-mutant-shop/uploads/d.pkg.part");

    printf("== a write that fails after taking the file still lets go of it ==\n");
    {
        /* open() fails: the folder the .part would go in is a regular file */
        const char *PO = "/api/fs/write?path=/data/pkg-mutant-shop/uploads/plain.txt/x.pkg";
        make_file("/data/pkg-mutant-shop/uploads/plain.txt", "a file, not a folder");
        post(PO, 1000, 0, 1000, 100, -1, 1);
        ck(strstr(g_out, "500 Internal Server Error") && strstr(g_out, "\"error\":\"cannot create file\"") &&
           strstr(g_out, "\"detail\":"), "a .part that cannot be created: 500 cannot create file, with a sentence");
        /* A writer left in the list makes every later try of that file wait out FS_FLY_WAIT_MS and
           then be told busy; the wait is instant here, so a leak costs nothing but the verdict. */
        g_fast_wait = 1;
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/plain.txt/x.pkg&size=1000");
        ck(strstr(g_out, "200 OK") && !strstr(g_out, "busy"),
           "...and it let go of the file: a check of it is not told busy");
        post(PO, 1000, 0, 1000, 100, -1, 1);
        ck(strstr(g_out, "cannot create file") && !strstr(g_out, "busy"), "...nor is the next try at it");
        g_fast_wait = 0;
        unlink("/data/pkg-mutant-shop/uploads/plain.txt");

        /* rename() fails: a folder with something in it stands where the file would go */
        const char *PR = "/api/fs/write?path=/data/pkg-mutant-shop/uploads/taken";
        mkdir("/data/pkg-mutant-shop/uploads/taken", 0777);
        make_file("/data/pkg-mutant-shop/uploads/taken/inside.txt", "keeps the folder from being empty");
        post(PR, 1000, 0, 1000, 100, -1, 1);
        ck(strstr(g_out, "500 Internal Server Error") && strstr(g_out, "\"error\":\"rename failed\""),
           "a whole file that cannot be renamed into place: 500 rename failed");
        ck(fsize("/data/pkg-mutant-shop/uploads/taken.part") < 0 &&
           file_is("/data/pkg-mutant-shop/uploads/taken/inside.txt", "keeps the folder from being empty"),
           "...its .part is removed (no resume) and the folder is left as it was");
        g_fast_wait = 1;
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/taken&size=1000");
        ck(strstr(g_out, "200 OK") && !strstr(g_out, "busy"),
           "...and it let go of the file: a check of it is not told busy");
        post(PR, 1000, 0, 1000, 100, -1, 1);
        ck(strstr(g_out, "rename failed") && !strstr(g_out, "busy"), "...nor is the next try at it");
        g_fast_wait = 0;
        unlink("/data/pkg-mutant-shop/uploads/taken/inside.txt");

        /* lseek() fails: the part is there but cannot be continued */
        const char *PL = "/api/fs/write?path=/data/pkg-mutant-shop/uploads/seek.pkg&offset=1000&resume=1";
        make_from("/data/pkg-mutant-shop/uploads/seek.pkg.part", g_rb, 1000);
        g_fail_lseek = 1;
        post(PL, 500, 0, 500, 100, -1, 1);
        g_fail_lseek = 0;
        ck(strstr(g_out, "500 Internal Server Error") && strstr(g_out, "\"error\":\"cannot continue the part\"") &&
           strstr(g_out, "\"have\":1000") &&
           strstr(g_out, "\"detail\":\"The console could not continue the part already there - send the "
                         "file again from the start.\""),
           "a part that cannot be continued: 500 cannot continue the part, with have and the PS5's sentence");
        ck(fsize("/data/pkg-mutant-shop/uploads/seek.pkg.part") == 1000 &&
           same_as("/data/pkg-mutant-shop/uploads/seek.pkg.part", g_rb, 1000), "...and the part is as it was");
        g_fast_wait = 1;
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/seek.pkg&size=1500&offset=1000");
        ck(strstr(g_out, "200 OK") && !strstr(g_out, "busy"),
           "...and it let go of the file: a check of it is not told busy");
        post(PL, 500, 0, 500, 500, -1, 1);
        ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":1500") && !strstr(g_out, "busy"),
           "...nor is the next try, which continues the part");
        g_fast_wait = 0;
    }

    printf("== /api/fs/check answers exactly what fs/write would refuse ==\n");
    {
        struct { const char *w; const char *wh; const char *c; const char *what; } P[] = {
            { "/api/fs/write?path=/system_data/priv/mms/app.db", "Content-Length: 10\r\n",
              "/api/fs/check?path=/system_data/priv/mms/app.db&size=10", "403 path_not_allowed" },
            { "/api/fs/write", "Content-Length: 10\r\n", "/api/fs/check?size=10", "400 no path" },
            { "/api/fs/write?path=/mnt/usb0/homebrews/x.pkg", "Content-Length: 10\r\n",
              "/api/fs/check?path=/mnt/usb0/homebrews/x.pkg&size=10", "409 drive_not_mounted" },
            { "/api/fs/write?path=/data/pkg-mutant-shop/uploads/c.pkg&offset=abc", "Content-Length: 10\r\n",
              "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=10&offset=abc", "400 bad_offset" },
            { "/api/fs/write?path=/data/pkg-mutant-shop/uploads/c.pkg&offset=500000", "Content-Length: 10\r\n",
              "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=500010&offset=500000",
              "409 offset_mismatch, with the .part's real size" },
            { "/api/fs/write?path=/data/pkg-mutant-shop/uploads/c.pkg&offset=600000", "Content-Length: 1048576\r\n",
              "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=1648576&offset=600000",
              "507 no_space, asked about size - offset (with 10 MB free)" },
            { "/api/fs/write?path=/data/pkg-mutant-shop/uploads/c.pkg", "Content-Length: 1125899906842625\r\n",
              "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=1125899906842625", "413 too_large" },
            { "/api/fs/write?path=/system_data/priv/mms/app.db", "Content-Length: 1125899906842625\r\n",
              "/api/fs/check?path=/system_data/priv/mms/app.db&size=1125899906842625",
              "413 too_large before 403 path_not_allowed, on both" },
            { "/api/fs/write?path=/data/pkg-mutant-shop/uploads/c.pkg&offset=1125899906842625",
              "Content-Length: 10\r\n",
              "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=1125899906842624&offset=1125899906842625",
              "400 bad_offset past 1 PiB, on both" },
            { 0, 0, 0, 0 } };
        make_from("/data/pkg-mutant-shop/uploads/c.pkg.part", g_rb, 600000);
        for (int i = 0; P[i].w; i++) {
            if (strstr(P[i].what, "507")) g_free = 10LL << 20;
            post_h(P[i].w, P[i].wh, 0, 10, 10, -1);
            snprintf(first, sizeof(first), "%s", g_out);
            check(P[i].c);
            g_free = 1LL << 40;
            ckr(first[0] && !strcmp(first, g_out), P[i].what, g_out);
        }
        ck(fsize("/data/pkg-mutant-shop/uploads/c.pkg.part") == 600000, "...and none of it touched the .part");
        ck(fsize("/mnt/usb0/homebrews") < 0, "...or made a folder on an unplugged drive");

        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/new/deeper/f.bin&size=1000");
        ck(strstr(g_out, "200 OK") && !strcmp(json_of(g_out),
           "{\"ok\":true,\"path\":\"/data/pkg-mutant-shop/uploads/new/deeper/f.bin\",\"free\":1099511627776,"
           "\"need\":16778216,\"have\":-1}"),
           "a send that would be taken: 200 with free, need (size + 16 MB) and have -1");
        ck(fsize("/data/pkg-mutant-shop/uploads/new") < 0 &&
           fsize("/data/pkg-mutant-shop/uploads/new/deeper/f.bin.part") < 0,
           "...and asking made nothing - no .part, no folder");
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=1000000&offset=600000");
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"have\":600000") && strstr(g_out, "\"need\":17177216"),
           "a resume that would be taken: have is the .part, need is for the 400000 still to come");
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=1000000");
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"have\":600000") && strstr(g_out, "\"need\":17777216"),
           "no offset: a new file of the whole size, and have still says what is there");
        static const char *BS[] = {
            "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg",
            "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=",
            "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=abc",
            "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=-5",
            "/api/fs/check?path=/data/pkg-mutant-shop/uploads/c.pkg&size=%2017", 0 };
        for (int i = 0; BS[i]; i++) {
            check(BS[i]);
            char m[300];
            snprintf(m, sizeof(m), "%s: 400 bad_size with a sentence", BS[i] + 14);
            ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_size\"") &&
               strstr(g_out, "\"detail\":"), m);
        }
        unlink("/data/pkg-mutant-shop/uploads/c.pkg.part");
    }

    printf("== the resume race: a newer try ENDS the stalled one first, then measures ==\n");
    {
        const char *P1 = "/data/pkg-mutant-shop/uploads/race1.pkg";
        job_t A, B, C;
        race_part(P1);
        part_of(P1, pp, sizeof(pp));
        ps_open(0, g_rb + RK, RHELD, 0);           /* 100 KB arrive, then the phone's Wi-Fi drops */
        job_start(&A, 0, P1, RK, RN - RK);
        ck(ps_wait_blocked(0, RHELD), "the stalled piece has 100 KB in hand and waits for more");
        ck(fsize(pp) == RK, "...none of it written, so the page is told the .part is 300000");
        ps_open(1, g_rb + RK, RN - RK, 1);         /* the page's retry from what it was told */
        job_now(&B, 1, P1, RK, RN - RK);
        ps_feed(0, RHELD, 1);                      /* its client finally closes (a no-op if it ended) */
        pthread_join(A.t, NULL);
        ckr(strstr(g_ps[1].out, "409") && strstr(g_ps[1].out, "\"error\":\"offset_mismatch\"") &&
            strstr(g_ps[1].out, "\"have\":400000"),
            "the retry ended the stalled piece and was told the TRUE size: 409 offset_mismatch, have 400000",
            g_ps[1].out);
        ck(fsize(pp) == RK + RHELD && same_as(pp, g_rb, RK + RHELD),
           "...because the stalled piece wrote its 100 KB, where they belong, before the retry looked");
        ps_open(2, g_rb + RK + RHELD, RN - RK - RHELD, 1);
        job_now(&C, 2, P1, RK + RHELD, RN - RK - RHELD);
        ckr(strstr(g_ps[2].out, "\"ok\":true") && strstr(g_ps[2].out, "\"size\":3000000"),
            "the page's next try, from 400000, finishes the file", g_ps[2].out);
        ck(fsize(P1) == RN && same_as(P1, g_rb, RN), "...and it is whole and byte for byte right");
    }

    printf("== ...and /api/fs/check does the same before anything is sent ==\n");
    {
        const char *P2 = "/data/pkg-mutant-shop/uploads/race2.pkg";
        job_t A, C;
        race_part(P2);
        part_of(P2, pp, sizeof(pp));
        ps_open(3, g_rb + RK, RHELD, 0);
        job_start(&A, 3, P2, RK, RN - RK);
        ck(ps_wait_blocked(3, RHELD), "a stalled piece holding 100 KB");
        snprintf(raw, sizeof(raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P2, RN, RK);
        check_h(raw, "X-PMS-Request: 1\r\n");           /* the page's check: marked, so it may kick */
        snprintf(first, sizeof(first), "%s", g_out);
        ps_feed(3, RHELD, 1);
        pthread_join(A.t, NULL);
        ckr(strstr(first, "409") && strstr(first, "\"error\":\"offset_mismatch\"") && strstr(first, "\"have\":400000"),
           "the check ended it and reports the true size: 409 offset_mismatch, have 400000", first);
        snprintf(raw, sizeof(raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P2, RN, RK + RHELD);
        check(raw);
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"have\":400000"), "asked again from 400000: 200");
        ps_open(4, g_rb + RK + RHELD, RN - RK - RHELD, 1);
        job_now(&C, 4, P2, RK + RHELD, RN - RK - RHELD);
        ck(fsize(P2) == RN && same_as(P2, g_rb, RN), "...and the send from there makes the whole file");
    }

    printf("== a stalled writer that will NOT go: busy, and nothing is touched ==\n");
    {
        const char *P3 = "/data/pkg-mutant-shop/uploads/race3.pkg";
        job_t A, B;
        race_part(P3);
        part_of(P3, pp, sizeof(pp));
        ps_open(5, g_rb + RK, RHELD, 0);
        g_ps[5].deaf = 1;
        job_start(&A, 5, P3, RK, RN - RK);
        ck(ps_wait_blocked(5, RHELD), "a stalled piece that does not wake when its socket is shut down");
        g_fast_wait = 1;
        ps_open(6, g_rb + RK, RN - RK, 1);
        job_now(&B, 6, P3, RK, RN - RK);
        snprintf(raw, sizeof(raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P3, RN, RK);
        check(raw);
        g_fast_wait = 0;
        ckr(strstr(g_ps[6].out, "409 Conflict") && strstr(g_ps[6].out, "\"error\":\"busy\"") &&
            strstr(g_ps[6].out, "\"have\":300000") &&
            strstr(g_ps[6].out, "That file is still arriving from an earlier try. Wait a moment and send it again."),
            "after the wait: 409 busy, with the .part's size and the sentence", g_ps[6].out);
        ckr(!strcmp(g_ps[6].out, g_out), "/api/fs/check gives the very same answer", g_out);
        ck(fsize(pp) == RK && same_as(pp, g_rb, RK), "...and neither touched the .part");
        ps_hear(5);
        ps_feed(5, RHELD, 1);
        pthread_join(A.t, NULL);
        ck(fsize(pp) == RK + RHELD && same_as(pp, g_rb, RK + RHELD),
           "once the stalled piece does end, what it held is written where it belongs");
    }

    printf("== a check loaded as an image, or with no request text, never cuts an upload off ==\n");
    {
        const char *P8 = "/data/pkg-mutant-shop/uploads/race8.pkg";
        job_t A;
        race_part(P8);
        part_of(P8, pp, sizeof(pp));
        ps_open(11, g_rb + RK, RHELD, 0);
        job_start(&A, 11, P8, RK, RN - RK);
        ck(ps_wait_blocked(11, RHELD), "an upload running, 100 KB in hand");
        snprintf(raw, sizeof(raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P8, RN, RK);
        static const struct { const char *hdrs, *what; } NO[] = {
            { "Sec-Fetch-Mode: no-cors\r\nSec-Fetch-Dest: image\r\n", "an <img> on another page" },
            { "Sec-Fetch-Dest: image\r\n", "Sec-Fetch-Dest: image alone" },
            { "Sec-Fetch-Mode: no-cors\r\nSec-Fetch-Dest: script\r\n", "a <script src>" },
            { "Sec-Fetch-Mode: navigate\r\nSec-Fetch-Dest: document\r\n", "a link or a redirect" },
            { "Sec-Fetch-Mode: no-cors\r\nSec-Fetch-Dest: empty\r\n", "a no-cors fetch() from another page" },
            { 0, 0 } };
        for (int i = 0; NO[i].hdrs; i++) {
            int before = g_sleeps;
            check_h(raw, NO[i].hdrs);
            char m[200];
            snprintf(m, sizeof(m), "%s: 409 busy at once, with the .part's size, and the upload not shut down",
                     NO[i].what);
            ck(strstr(g_out, "409 Conflict") && strstr(g_out, "\"error\":\"busy\"") &&
               strstr(g_out, "\"have\":300000") && g_sleeps == before && !ps_was_shut(11), m);
        }
        int before = g_sleeps;
        check_h(raw, NULL);
        ck(strstr(g_out, "\"error\":\"busy\"") && g_sleeps == before && !ps_was_shut(11),
           "no request text at all (a hand-over with none): busy at once, nothing shut down");
        ck(fsize(pp) == RK, "...and none of them touched the .part");
        check_h(raw, "X-PMS-Request: 1\r\nSec-Fetch-Site: same-origin\r\nSec-Fetch-Mode: cors\r\n");
        ck(strstr(g_out, "409") && strstr(g_out, "\"error\":\"offset_mismatch\"") && strstr(g_out, "\"have\":400000"),
           "the page's own marked check may: the stale try is ended and the TRUE size comes back (have 400000)");
        ps_feed(11, RHELD, 1);
        pthread_join(A.t, NULL);
        ck(fsize(pp) == RK + RHELD && same_as(pp, g_rb, RK + RHELD), "...its bytes written where they belong");
        unlink(pp);
    }

    printf("== two tries waiting for one file: the NEWEST goes ahead, the older is told busy at once ==\n");
    {
        const char *P9 = "/data/pkg-mutant-shop/uploads/race9.pkg";
        job_t A, B, C;
        race_part(P9);
        part_of(P9, pp, sizeof(pp));
        ps_open(12, g_rb + RK, 0, 0);
        g_ps[12].deaf = 1;                         /* a stale try that does not wake when ended */
        job_start(&A, 12, P9, RK, 1000);
        ck(ps_wait_blocked(12, 0), "a stale try holds the file");
        int polls0 = g_fly_polls;
        ps_open(13, g_rb + RK, 0, 0);
        job_start(&B, 13, P9, RK, 1000);
        ck(fly_wait(P9, 2), "an older retry waits for it");
        ps_open(14, g_rb + RK, 0, 0);
        job_start(&C, 14, P9, RK, 1000);
        int b_busy = ps_wait_out(13, "409");
        int polls = g_fly_polls - polls0;
        /* B alone needs FS_FLY_WAIT_MS / FS_FLY_STEP_MS polls to be told busy by the timeout */
        char m9[200];
        snprintf(m9, sizeof(m9), "the OLDER retry answers busy as soon as a newer one arrives - not when "
                 "its wait runs out (%d of the list's polls, it would take %d)", polls,
                 FS_FLY_WAIT_MS / FS_FLY_STEP_MS);
        ckr(b_busy && strstr(g_ps[13].out, "\"error\":\"busy\"") && polls < FS_FLY_WAIT_MS / FS_FLY_STEP_MS / 2,
            m9, g_ps[13].out);
        ckr(strstr(g_ps[13].out, "\"superseded\":true") && strstr(g_ps[13].out, "A newer send of this same file"),
            "...and is told a NEWER send took over, not that an earlier one is still arriving", g_ps[13].out);
        ck(fly_wait(P9, 2), "...claiming nothing: the stale try and the newest are all the list holds");
        ps_hear(12);
        ps_feed(12, 0, 1);                         /* the stale try finally goes */
        pthread_join(A.t, NULL);
        ps_feed(14, 1000, 1);                      /* the newest try's bytes */
        pthread_join(C.t, NULL);
        ps_feed(13, 0, 1);                         /* and the older client hangs up */
        pthread_join(B.t, NULL);
        ckr(strstr(g_ps[14].out, "\"ok\":true") && strstr(g_ps[14].out, "\"size\":301000"),
            "the NEWEST try takes the file and finishes it", g_ps[14].out);
        ck(fsize(P9) == RK + 1000 && same_as(P9, g_rb, RK + 1000), "...byte for byte");
        ck(fly_count(P9) == 0, "...and the list is empty again");
        unlink(P9);
    }

    printf("== a check that comes after a waiting write never displaces it ==\n");
    {
        const char *P10 = "/data/pkg-mutant-shop/uploads/race10.pkg";
        job_t A, W;
        pthread_t ct;
        race_part(P10);
        ps_open(12, g_rb + RK, 0, 0);
        g_ps[12].deaf = 1;                         /* a stale try that does not wake when ended */
        job_start(&A, 12, P10, RK, 1000);
        ck(ps_wait_blocked(12, 0), "a stale try holds the file");
        ps_open(13, g_rb + RK, 0, 0);
        job_start(&W, 13, P10, RK, 1000);
        ck(fly_wait(P10, 2), "a write waits for it");
        snprintf(g_ck_raw, sizeof(g_ck_raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P10, RK + 1000, RK);
        g_ck_hdrs = "X-PMS-Request: 1\r\n";              /* a marked check: listed, so it can wait */
        pthread_create(&ct, NULL, check_run, NULL);
        ck(fly_wait(P10, 3), "a check comes after it and waits too");
        int p0 = g_fly_polls;
        for (int t = 0; t < 3000 && g_fly_polls - p0 < 20; t++) usleep(2000);
        pthread_mutex_lock(&g_ps[13].m);
        size_t wout = g_ps[13].outn;
        pthread_mutex_unlock(&g_ps[13].m);
        ck(g_fly_polls - p0 >= 20 && wout == 0 && fly_count(P10) == 3,
           "the write is NOT told busy by the newer check: twenty polls on, it has no answer and is still waiting");
        ps_hear(12);
        ps_feed(12, 0, 1);                         /* the stale try goes */
        pthread_join(A.t, NULL);
        ps_feed(13, 1000, 1);
        pthread_join(W.t, NULL);
        pthread_join(ct, NULL);
        ckr(strstr(g_ps[13].out, "\"ok\":true") && strstr(g_ps[13].out, "\"size\":301000"),
            "the write takes the file and finishes it", g_ps[13].out);
        ck(!ps_was_shut(13), "...and the check never cut it off");
        ck(fly_count(P10) == 0, "...and the list is empty again");
        unlink(P10);
    }

    printf("== a check cuts off only the try it came about, never a write that took the file after ==\n");
    {
        /* By hand, so the order is exact: a stale holder and a write waiting behind it, listed on
           sockets nobody reads; then a check, which ends the stale try and waits - and then the
           waiting write (OLDER than the check) takes the file while the check still waits. */
        const char *P11 = "/data/pkg-mutant-shop/uploads/race11.pkg";
        pthread_t ct;
        int hs = -1, ws = -1;
        race_part(P11);
        ps_open(15, g_rb, 0, 0);
        ps_open(14, g_rb, 0, 0);
        pthread_mutex_lock(&g_fs_fly_lock);
        for (int i = 0; i < FS_FLY_MAX && (hs < 0 || ws < 0); i++) {
            if (g_fs_fly[i].state) continue;
            if (hs < 0) hs = i; else ws = i;
        }
        g_fs_fly[hs].state = FS_FLY_HOLDS;
        g_fs_fly[hs].fd = PS_BASE + 15;
        g_fs_fly[hs].gen = ++g_fs_fly_gen;
        snprintf(g_fs_fly[hs].path, sizeof(g_fs_fly[hs].path), "%s", P11);
        g_fs_fly[ws].state = FS_FLY_WAITS;
        g_fs_fly[ws].fd = PS_BASE + 14;
        g_fs_fly[ws].gen = ++g_fs_fly_gen;
        snprintf(g_fs_fly[ws].path, sizeof(g_fs_fly[ws].path), "%s", P11);
        pthread_mutex_unlock(&g_fs_fly_lock);
        snprintf(g_ck_raw, sizeof(g_ck_raw), "/api/fs/check?path=%s&size=%lld", P11, RN);
        g_ck_hdrs = "X-PMS-Request: 1\r\n";              /* a marked check: it may end the stale try */
        pthread_create(&ct, NULL, check_run, NULL);
        ck(fly_wait(P11, 3) && ps_was_shut(15) && !ps_was_shut(14),
           "the check ends the stale try that was there when it came, and waits");
        pthread_mutex_lock(&g_fs_fly_lock);
        g_fs_fly[hs].state = 0;                    /* the stale try leaves... */
        g_fs_fly[hs].fd = -1;
        g_fs_fly[hs].path[0] = 0;
        g_fs_fly[ws].state = FS_FLY_HOLDS;         /* ...and the older waiter takes the file */
        pthread_mutex_unlock(&g_fs_fly_lock);
        pthread_join(ct, NULL);
        ck(strstr(g_out, "409 Conflict") && strstr(g_out, "\"error\":\"busy\"") && !strstr(g_out, "superseded"),
           "...a write that took the file while it waited is busy to it");
        ck(!ps_was_shut(14), "...and is never shut down");
        fs_fly_leave(PS_BASE + 14);
        ck(fly_count(P11) == 0, "...and the list is empty again");
        unlink("/data/pkg-mutant-shop/uploads/race11.pkg.part");
    }

    printf("== a check without the page's mark is busy at once and cuts nothing off (N4) ==\n");
    {
        const char *P12 = "/data/pkg-mutant-shop/uploads/race12.pkg";
        job_t A;
        race_part(P12);
        part_of(P12, pp, sizeof(pp));
        ps_open(11, g_rb + RK, RHELD, 0);
        job_start(&A, 11, P12, RK, RN - RK);
        ck(ps_wait_blocked(11, RHELD), "an upload running, 100 KB in hand");
        snprintf(raw, sizeof(raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P12, RN, RK);
        int before = g_sleeps;
        check_h(raw, "");                                 /* a check with no mark, nothing else wrong */
        ck(strstr(g_out, "409 Conflict") && strstr(g_out, "\"error\":\"busy\"") &&
           strstr(g_out, "\"have\":300000") && g_sleeps == before && !ps_was_shut(11),
           "no X-PMS-Request: 409 busy at once, with the .part's size, and the upload not shut down");
        check_h(raw, "X-PMS-Request: 1\r\n");            /* the same check, now marked: it may kick */
        ck(strstr(g_out, "409") && strstr(g_out, "\"error\":\"offset_mismatch\"") &&
           strstr(g_out, "\"have\":400000"),
           "...and with the mark it ends the stale try and learns the true size (have 400000)");
        ps_feed(11, RHELD, 1);
        pthread_join(A.t, NULL);
        unlink(pp);
    }

    printf("== a marked check waiting behind a stale try gives way to a newer write (N4 superseded) ==\n");
    {
        /* A check that is ORDERED (it carries the mark) must be superseded by
           a newer write, exactly as a write is - or `newer && claim` in place of `newer && ordered`
           would leave it waiting while a newer write took the file under it. Built like the two-write
           race, with the OLDER waiter a check. */
        const char *P13 = "/data/pkg-mutant-shop/uploads/race13.pkg";
        job_t A, C;
        pthread_t ct;
        race_part(P13);
        ps_open(12, g_rb + RK, 0, 0);
        g_ps[12].deaf = 1;                                /* a stale try that will not wake */
        job_start(&A, 12, P13, RK, 1000);
        ck(ps_wait_blocked(12, 0), "a stale try holds the file");
        snprintf(g_ck_raw, sizeof(g_ck_raw), "/api/fs/check?path=%s&size=%lld&offset=%lld", P13, RK + 1000, RK);
        g_ck_hdrs = "X-PMS-Request: 1\r\n";              /* a marked check: ordered, so superseding applies */
        int p0 = g_fly_polls;
        pthread_create(&ct, NULL, check_run, NULL);
        ck(fly_wait(P13, 2) && ps_was_shut(12),
           "the marked check waits and has ended the stale try that was there");
        ps_open(14, g_rb + RK, 0, 0);
        job_start(&C, 14, P13, RK, 1000);                 /* a NEWER write arrives */
        pthread_join(ct, NULL);                           /* the check sees it and gives way at once */
        int polls = g_fly_polls - p0;
        char m13[200];
        snprintf(m13, sizeof(m13), "the marked check answers 409 superseded as soon as the newer write "
                 "arrives, not when its wait runs out (%d polls, it would take %d)",
                 polls, FS_FLY_WAIT_MS / FS_FLY_STEP_MS);
        ckr(strstr(g_out, "409 Conflict") && strstr(g_out, "\"superseded\":true") &&
            strstr(g_out, "A newer send of this same file") && polls < FS_FLY_WAIT_MS / FS_FLY_STEP_MS / 2,
            m13, g_out);
        ck(!ps_was_shut(14), "...and it never shut the newer write down");
        ps_hear(12);
        ps_feed(12, 0, 1);                                /* the stale try finally goes */
        pthread_join(A.t, NULL);
        ps_feed(14, 1000, 1);                             /* the newer write's bytes */
        pthread_join(C.t, NULL);
        ckr(strstr(g_ps[14].out, "\"ok\":true") && strstr(g_ps[14].out, "\"size\":301000"),
            "the newer write takes the file and finishes it", g_ps[14].out);
        ck(fly_count(P13) == 0, "...and the list is empty again");
        unlink(P13);
    }

    printf("== the POST /api/fs/check hand-off goes to the check, not to handle_post (N4 runtime) ==\n");
    {
        /* Changing the hand-off condition to `if (0)` once passed the whole suite,
           because nothing RAN it. post_dispatch is the real helper and is lifted here. `path` is the
           whole target, as conn_serve hands it over - query and all. */
        g_out_len = 0; g_out[0] = 0;
        post_dispatch(SOCK, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/hoff.bin&size=1000",
                      "POST /api/fs/check?path=/data/pkg-mutant-shop/uploads/hoff.bin&size=1000 HTTP/1.1\r\n"
                      "Host: 10.0.0.86:8710\r\nX-PMS-Request: 1\r\n\r\n", "");
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"have\":-1") && !strstr(g_out, "\"stub\":\"post\""),
           "a POST /api/fs/check is answered by the check (200, have -1), never by handle_post");
        g_out_len = 0; g_out[0] = 0;
        post_dispatch(SOCK, "/api/other", "POST /api/other HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n\r\n", "{}");
        ck(strstr(g_out, "\"stub\":\"post\"") != NULL,
           "...while any other POST goes to handle_post, so the two are really told apart");
        g_out_len = 0; g_out[0] = 0;
        post_dispatch(SOCK, "/api/fs/checkX",
                      "POST /api/fs/checkX HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n\r\n", "{}");
        ck(strstr(g_out, "\"stub\":\"post\"") != NULL,
           "...and /api/fs/checkX is not the check route either");
    }

    printf("== the payload-name cap is 255, the PS5's (was 200) - p4_payload_name_ok ==\n");
    {
        /* A name of 201..255 bytes is a legal file name the PS5 places, and
           was refused here as bad_name. Checked on the real predicate rather than by placing a file,
           so a long temp path on Windows (MAX_PATH) cannot stand in for a short console path. */
        char nm[300];
        memset(nm, 'n', 229); memcpy(nm + 229, ".elf", 5);          /* 233 */
        ck(p4_payload_name_ok(nm) == 1, "a 233-byte .elf name is accepted");
        memset(nm, 'n', 251); memcpy(nm + 251, ".elf", 5);          /* 255, the cap */
        ck(p4_payload_name_ok(nm) == 1, "...255, the cap itself, is accepted");
        memset(nm, 'n', 252); memcpy(nm + 252, ".elf", 5);          /* 256 */
        ck(p4_payload_name_ok(nm) == 0, "...256, one past the cap, is refused");
        memset(nm, 'n', 196); memcpy(nm + 196, ".elf", 5);          /* 200, the OLD cap */
        ck(p4_payload_name_ok(nm) == 1, "a 200-byte name - once the cap - is accepted now");
    }

    printf("== fs_route: exact operation names, and an unknown one is 404 unknown fs op (the PS5's) ==\n");
    {
        static const char *U[] = {
            "/api/fs/statx?path=/data/x", "/api/fs/readme?path=/data/x", "/api/fs/listing?path=/data",
            "/api/fs/foo?path=/data/x", "/api/fs/write?path=/data/x", "/api/fs/checkx?path=/data/x&size=1",
            "/api/fs/?path=/data/x", "/api/fs/mkdirs?path=/data/pkg-mutant-shop/zz",
            "/api/fs/deletex?path=/data/pkg-mutant-shop/zz", 0 };
        for (int i = 0; U[i]; i++) {
            check(U[i]);
            char m[200];
            snprintf(m, sizeof(m), "%s: 404 unknown fs op", U[i]);
            ck(!strncmp(g_out, "HTTP/1.1 404 Not Found", 22) &&
               !strcmp(json_of(g_out), "{\"ok\":false,\"error\":\"unknown fs op\"}"), m);
        }
        ck(fsize("/data/pkg-mutant-shop/zz") < 0, "...and /api/fs/mkdirs made nothing");
        check("/api/fs/stat?path=/data");
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"exists\":true"), "the real names still answer: stat");
        check("/api/fs/list?path=/data");
        ck(strstr(g_out, "\"stub\":\"list\"") != NULL, "...list");
        check("/api/fs/read?path=/data/x");
        ck(strstr(g_out, "\"stub\":\"read\"") != NULL, "...read");
    }

    printf("== fs/mkdir: the PS5's boundary - /data/, /user/data/, a USB drive - and never .. ==\n");
    {
        static const struct { const char *p, *made; } NO[] = {
            { "/system_x/made", "/system_x" }, { "/newtop", "/newtop" }, { "/data/../escaped", "/escaped" },
            { "/mnt/ext0/homebrew", "/mnt/ext0" }, { "/user/app/CUSA00001", "/user/app" },
            { "/mnt/usbx/a", "/mnt/usbx" }, { "/mnt/usb1234/a", "/mnt/usb1234" }, { "/datax/a", "/datax" },
            { "/mnt/a", "/mnt/a" }, { 0, 0 } };
        for (int i = 0; NO[i].p; i++) {
            snprintf(raw, sizeof(raw), "/api/fs/mkdir?path=%s", NO[i].p);
            check(raw);
            char m[200];
            snprintf(m, sizeof(m), "mkdir %s: 403 with the PS5's sentence, and nothing made", NO[i].p);
            ck(!strncmp(g_out, "HTTP/1.1 403 Forbidden", 22) &&
               !strcmp(json_of(g_out),
                       "{\"ok\":false,\"error\":\"that path is outside the folders the shop may change\"}") &&
               fsize(NO[i].made) < 0, m);
        }
        static const char *YES[] = { "/data/pkg-mutant-shop/mk/deeper", "/user/data/pms-mk", "/mnt/usb0/pms-mk",
                                     "/mnt/usb0", 0 };
        for (int i = 0; YES[i]; i++) {
            snprintf(raw, sizeof(raw), "/api/fs/mkdir?path=%s", YES[i]);
            check(raw);
            struct stat st;
            char m[200];
            snprintf(m, sizeof(m), "mkdir %s: made, 200 ok", YES[i]);
            ck(strstr(g_out, "200 OK") && !strcmp(json_of(g_out), "{\"ok\":true}") &&
               stat(YES[i], &st) == 0 && S_ISDIR(st.st_mode), m);
        }
        make_file("/data/pkg-mutant-shop/mkfile", "a file where the folder would go");
        check("/api/fs/mkdir?path=/data/pkg-mutant-shop/mkfile");
        ck(!strcmp(json_of(g_out), "{\"ok\":false,\"error\":\"mkdir failed\"}"),
           "a folder that cannot be made: mkdir failed, the PS5's code");
        unlink("/data/pkg-mutant-shop/mkfile");
    }

    printf("== fs/delete: only inside the shop's own folder, refused in the PS5's words ==\n");
    {
        mkdir("/data/p", 0777);
        make_file("/data/p/del.txt", "the owner's");
        check("/api/fs/delete?path=/data/p/del.txt");
        ck(!strncmp(g_out, "HTTP/1.1 403 Forbidden", 22) &&
           !strcmp(json_of(g_out), "{\"ok\":false,\"error\":\"that path is outside the folders the shop may change\"}") &&
           file_is("/data/p/del.txt", "the owner's"),
           "outside the shop's folder: 403 with the PS5's sentence (mkdir's too), and the file stays");
        check("/api/fs/delete?path=/data/pkg-mutant-shop");
        ck(strstr(g_out, "403 Forbidden") != NULL, "...the shop's folder itself: 403");
        check("/api/fs/delete?path=/data/pkg-mutant-shop/../p/del.txt");
        ck(strstr(g_out, "403 Forbidden") && file_is("/data/p/del.txt", "the owner's"), "...a .. out of it: 403");
        make_file("/data/pkg-mutant-shop/del.txt", "a probe");
        check("/api/fs/delete?path=/data/pkg-mutant-shop/del.txt");
        ck(strstr(g_out, "200 OK") && !strcmp(json_of(g_out), "{\"ok\":true}") &&
           fsize("/data/pkg-mutant-shop/del.txt") < 0, "inside it: removed, 200 ok");
        check("/api/fs/delete?path=/data/pkg-mutant-shop/del.txt");
        ck(!strcmp(json_of(g_out), "{\"ok\":false,\"error\":\"delete failed\"}"),
           "...once more: delete failed, the PS5's code");
        unlink("/data/p/del.txt");
    }

    printf("== resume= is read whole: one the console cannot read is 400 bad_resume, before the disk ==\n");
    {
        const char *RS = "/data/pkg-mutant-shop/uploads/rs.pkg.part";
        static const char BR[] = "That send asked to keep a broken part in a way the console cannot read, so "
                                 "nothing was written. Send the file again.";
        make_from(RS, g_rb, 5000);
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/rs.pkg&offset=5000&resume=%00", 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_resume\"") && strstr(g_out, BR),
           "resume=%00: 400 bad_resume with the sentence - not \"no resume\", which deletes the part on a break");
        ck(fsize(RS) == 5000, "...and the part being resumed is untouched");
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/rs.pkg&offset=5000&resume=12345678", 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_resume\""),
           "resume=12345678 (8 bytes): 400 bad_resume - not cut to 1234567 and read as yes");
        post("/api/fs/write?path=/mnt/usb5/x.pkg&resume=%00", 10, 0, 10, 10, -1, 1);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_resume\""),
           "the PS5's order: bad_resume before the drive is asked (not 409 drive_not_mounted)");
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/rs.pkg&size=5010&offset=5000&resume=%00");
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_resume\""),
           "fs/check asks it in the write's order: 400 bad_resume");
        check("/api/fs/check?path=/mnt/usb5/x.pkg&size=10&resume=12345678");
        ck(strstr(g_out, "\"error\":\"bad_resume\"") != NULL, "...before the drive there too");
        check("/api/fs/check?path=/data/pkg-mutant-shop/uploads/rs.pkg&size=5010&offset=5000&resume=1");
        ck(strstr(g_out, "200 OK") && strstr(g_out, "\"have\":5000"), "a resume=1 it can read: on to the disk, 200");
        unlink(RS);
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/rs2.pkg&resume=1234567", 1000000, 0, 1000000, 100,
             300000, 1);
        ck(strstr(g_out, "\"kept\":true") && fsize("/data/pkg-mutant-shop/uploads/rs2.pkg.part") == 300000,
           "resume=1234567 (7 bytes, it fits): read whole, a yes - the part is kept");
        unlink("/data/pkg-mutant-shop/uploads/rs2.pkg.part");
    }

    printf("== an upload whose header holds a NUL: 431, and nothing written ==\n");
    {
        static const char HN[] = "POST /api/fs/write?path=/data/pkg-mutant-shop/uploads/hn.bin HTTP/1.1\r\n"
                                 "Host: c\r\nX-A: \0b\r\nContent-Length: 5\r\n\r\nhello";
        g_out_len = 0; g_out[0] = 0;
        g_in = ""; g_in_len = 0; g_in_pos = 0; g_in_cut = 0;
        fs_write_route(SOCK, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/hn.bin", HN, (int)sizeof(HN) - 1);
        ck(!strncmp(g_out, "HTTP/1.1 431 Request Header Fields Too Large", 44) &&
           strstr(g_out, "\"error\":\"header_incomplete\"") &&
           strstr(g_out, "The upload's request header did not arrive in full, so nothing was written."),
           "431 header_incomplete, the upload's own sentence - its lines after the NUL were never read");
        ck(fsize("/data/pkg-mutant-shop/uploads/hn.bin") < 0 && fsize("/data/pkg-mutant-shop/uploads/hn.bin.part") < 0,
           "...and nothing was written");
        static const char HB[] = "POST /api/fs/write?path=/data/pkg-mutant-shop/uploads/hb.bin HTTP/1.1\r\n"
                                 "Host: c\r\nContent-Length: 5\r\n\r\nh\0l\0o";
        g_out_len = 0; g_out[0] = 0;
        fs_write_route(SOCK, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/hb.bin", HB, (int)sizeof(HB) - 1);
        ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "\"size\":5") &&
           same_as("/data/pkg-mutant-shop/uploads/hb.bin", "h\0l\0o", 5),
           "a NUL in the BODY is only bytes: all 5 written");
        unlink("/data/pkg-mutant-shop/uploads/hb.bin");
    }

    printf("== one sentence per refusal code: the PS5's (bad_size this console's), on both ==\n");
    {
        make_from("/data/pkg-mutant-shop/uploads/sn.pkg.part", g_rb, 1000);
        static const char TL[] = "The upload did not give a size this console can take, so nothing was written. "
                                 "Send the file again.";
        struct { int write; const char *raw, *hdr, *err, *detail; } S[] = {
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/sn.pkg", "Content-Length: abc\r\n", "too_large", TL },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/sn.pkg&size=1125899906842625", 0, "too_large", TL },
            { 0, "/api/fs/check?path=/data/pkg-mutant-shop/uploads/sn.pkg", 0, "bad_size",
              "The console was not told the file's size in bytes, so it could not check for room. Send the file "
              "again." },
            { 1, "/api/fs/write?path=/system_data/x", "Content-Length: 1\r\n", "path_not_allowed",
              "Files can be sent to /data, /user/download or a USB drive, and on a PS5 to an extended drive too "
              "- not to that folder." },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/sn.pkg&offset=abc", "Content-Length: 1\r\n",
              "bad_offset", "That offset is not a byte count inside this file - send it again from the start." },
            { 1, "/api/fs/write?path=/mnt/usb0/sn.pkg", "Content-Length: 1\r\n", "drive_not_mounted",
              "That drive is not connected. Plug it in, or choose another drive." },
            { 1, "/api/fs/write?path=/data/pkg-mutant-shop/uploads/sn.pkg&offset=7", "Content-Length: 1\r\n",
              "offset_mismatch", "The part already on the console does not end where this piece starts - continue "
              "from the size it reports." },
            { 0, 0, 0, 0, 0 } };
        for (int i = 0; S[i].raw; i++) {
            if (S[i].write) post_h(S[i].raw, S[i].hdr, 0, 1, 1, -1);
            else check(S[i].raw);
            char e[80], m[300];
            snprintf(e, sizeof(e), "\"error\":\"%s\"", S[i].err);
            snprintf(m, sizeof(m), "%s: \"%.70s...\"", S[i].err, S[i].detail);
            ck(strstr(g_out, e) && strstr(g_out, S[i].detail), m);
        }
        g_free = 10LL << 20;
        post("/api/fs/write?path=/data/pkg-mutant-shop/uploads/sn2.pkg", 1LL << 20, 0, 0, 0, -1, 1);
        g_free = 1LL << 40;
        ck(strstr(g_out, "\"error\":\"no_space\"") &&
           strstr(g_out, "Not enough room on that drive - this needs 17 MB and it has 10 MB free."),
           "no_space: \"Not enough room on that drive - this needs 17 MB and it has 10 MB free.\"");
        unlink("/data/pkg-mutant-shop/uploads/sn.pkg.part");
    }

    printf("== positioned writes ALONE, on any system: a late flush lands where it belongs ==\n");
    {
        /* The one-writer list off, so nothing stops the stale piece, and no rename, so Windows runs
           this too. The newer try has written PAST where the stalled piece stopped, and is itself
           still sending when that piece finally flushes: positioned, the late 100 KB rewrite bytes
           already there; appended (O_APPEND, or no seek), they would land after the newer try's
           bytes, and its own last piece after those. */
        const char *P6 = "/data/pkg-mutant-shop/uploads/race6.pkg";
        const long long BSENT = 1200000;
        job_t A, B;
        g_no_fly = 1;
        race_part(P6);
        part_of(P6, pp, sizeof(pp));
        ps_open(8, g_rb + RK, RHELD, 0);
        job_start(&A, 8, P6, RK, RN - RK);
        ck(ps_wait_blocked(8, RHELD), "a stalled piece holding 100 KB, nothing to stop it");
        ps_open(9, g_rb + RK, BSENT, 0);
        job_start(&B, 9, P6, RK, RN - RK);
        ck(ps_wait_blocked(9, BSENT), "a newer try from the same offset, 1.2 MB in and waiting for more");
        ck(open_size(pp) > RK + RHELD, "...which has already written past where the stalled piece's bytes go");
        ps_feed(8, RHELD, 1);                      /* the stalled piece's connection ends: it flushes */
        pthread_join(A.t, NULL);
        ps_feed(9, BSENT, 1);                      /* and the newer try's, before the file is whole */
        pthread_join(B.t, NULL);
        g_no_fly = 0;
        ckr(strstr(g_ps[9].out, "\"kept\":true") != NULL, "both broke off with resume=1 and the .part is kept",
            g_ps[9].out);
        ck(fsize(pp) == RK + BSENT && same_as(pp, g_rb, RK + BSENT),
           "...holding every byte once, in order: the late flush rewrote its own bytes in place");
        unlink(pp);
    }

#if !defined(_WIN32)
    printf("== the resume race on REAL sockets: the kernel's shutdown() wakes the stalled read() ==\n");
    {
        /* Everything above models a socket, and the fix rests on what a real one does. Here the
           stalled piece blocks in a real read() on a socketpair holding 100 KB, and the newer try
           ends it with the real shutdown() before it measures the .part. */
        const char *P5 = "/data/pkg-mutant-shop/uploads/race5.pkg";
        int sa[2] = { -1, -1 }, sb[2] = { -1, -1 };
        job_t A, B, C;
        char rbuf[4096];
        race_part(P5);
        part_of(P5, pp, sizeof(pp));
        ck(socketpair(AF_UNIX, SOCK_STREAM, 0, sa) == 0 && socketpair(AF_UNIX, SOCK_STREAM, 0, sb) == 0,
           "two real socketpairs");
        job_make(&A, 0, P5, RK, RN - RK);
        A.fd = sa[1];
        pthread_create(&A.t, NULL, job_run, &A);
        for (long long o = 0; o < RHELD;) {
            ssize_t w = write(sa[0], g_rb + RK + o, (size_t)(RHELD - o));
            if (w <= 0) break;
            o += (long long)w;
        }
        ck(sock_drained(sa[1]), "the stalled piece has taken its 100 KB off a real socket and waits for more");
        ck(fsize(pp) == RK, "...none of it written yet");
        shutdown(sb[0], SHUT_WR);                  /* the retry only asks: no body follows */
        job_make(&B, 0, P5, RK, RN - RK);
        B.fd = sb[1];
        long long t0 = wall_ms();
        job_run(&B);
        long long dt = wall_ms() - t0;
        close(sb[1]);
        sock_reply(sb[0], rbuf, sizeof(rbuf));
        close(sa[0]);                              /* the stalled client goes too: no join can hang */
        pthread_join(A.t, NULL);
        close(sa[1]);
        close(sb[0]);
        ckr(strstr(rbuf, "409") && strstr(rbuf, "\"error\":\"offset_mismatch\"") && strstr(rbuf, "\"have\":400000"),
            "the retry's shutdown() woke it: 409 offset_mismatch with the true size, have 400000", rbuf);
        char m[160];
        snprintf(m, sizeof(m), "...at once, not after the 10 s wait for a writer that will not go (%lld ms)", dt);
        ck(dt < 5000, m);
        ck(fsize(pp) == RK + RHELD && same_as(pp, g_rb, RK + RHELD),
           "...because its 100 KB were written where they belong before the retry looked");
        ps_open(10, g_rb + RK + RHELD, RN - RK - RHELD, 1);
        job_now(&C, 10, P5, RK + RHELD, RN - RK - RHELD);
        ck(fsize(P5) == RN && same_as(P5, g_rb, RN), "...and the send from 400000 makes the whole file");
    }

    printf("== positioned writes ALONE: the one-writer list off, the old interleaving forced ==\n");
    {
        const char *P4 = "/data/pkg-mutant-shop/uploads/race4.pkg";
        job_t A, B;
        g_no_fly = 1;
        race_part(P4);
        ps_open(6, g_rb + RK, RHELD, 0);
        job_start(&A, 6, P4, RK, RN - RK);
        ck(ps_wait_blocked(6, RHELD), "a stalled piece holding 100 KB, nothing to stop it");
        ps_open(7, g_rb + RK, RN - RK, 1);
        job_now(&B, 7, P4, RK, RN - RK);
        ckr(strstr(g_ps[7].out, "\"ok\":true") && strstr(g_ps[7].out, "\"size\":3000000"),
            "the retry goes ahead, finishes the file and renames it", g_ps[7].out);
        ps_feed(6, RHELD, 1);                      /* the old connection finally ends */
        pthread_join(A.t, NULL);
        ck(fsize(P4) == RN && same_as(P4, g_rb, RN),
           "the stalled piece's late flush rewrites the same bytes in place: the file stays whole");
        g_no_fly = 0;
    }
#else
    printf("== positioned writes ALONE across the rename: skipped here - Windows will not rename a file "
           "another handle has open, which is the very interleaving this needs; the WSL build runs it "
           "(the no-rename case above runs here) ==\n");
    printf("== the resume race on REAL sockets: skipped here - no socketpair() on Windows; the WSL "
           "build runs it ==\n");
#endif

    printf("== /api/fs/stat ==\n");
    g_out_len = 0; g_out[0] = 0;
    fs_send_stat(SOCK, "/data/pkg-mutant-shop/uploads/nothing-here.bin");
    ck(strstr(g_out, "200 OK") && strstr(g_out, "\"ok\":true") && strstr(g_out, "\"exists\":false") &&
       strstr(g_out, "\"mounted\":true"), "a missing file is an answer: ok, exists:false");
    ck(strstr(g_out, "\"size\"") == NULL,
       "...with no size at all, which the page's data-file lane reads as 'not there'");
    g_out_len = 0; g_out[0] = 0;
    fs_send_stat(SOCK, "/data/pkg-mutant-shop/uploads/r.pkg");
    ck(strstr(g_out, "\"exists\":true") && strstr(g_out, "\"size\":1000000") && strstr(g_out, "\"dir\":false"),
       "a file: exists, its size, not a folder");
    g_out_len = 0; g_out[0] = 0;
    fs_send_stat(SOCK, "/mnt/usb0/homebrews/x.pkg");
    ck(strstr(g_out, "\"mounted\":false") != NULL, "a path on an empty /mnt/usb0: mounted:false");

    printf("== /api/payloads/place: a payload is small ==\n");
    {
        const char *HUGE = "/data/pkg-mutant-shop/uploads/.incoming/huge.elf";
        mkdir("/data/pkg-mutant-shop/uploads/.incoming", 0777);
        make_sized(HUGE, (64LL << 20) + 1);
        g_out_len = 0; g_out[0] = 0; g_gh_calls = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/huge.elf"
                             "&name=huge.elf&run=1", 0);
        ck(strstr(g_out, "413 Payload Too Large") && strstr(g_out, "\"error\":\"too_big\"") &&
           strstr(g_out, "That file is too big to be a payload, so it was not placed."),
           "64 MiB and one byte: 413 too_big (the PS5's status), with the sentence");
        ck(g_gh_calls == 0, "...nothing was handed to the loader");
        ck(fsize("/data/payloads/huge.elf") < 0, "...nothing was placed");
        ck(fsize(HUGE) == (64LL << 20) + 1, "...and the upload is where it was");
        unlink(HUGE);
        const char *EDGE = "/data/pkg-mutant-shop/uploads/.incoming/edge.elf";
        make_sized(EDGE, 64LL << 20);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/edge.elf"
                             "&name=edge.elf&run=0", 0);
        ck(strstr(g_out, "\"ok\":true") && fsize("/data/payloads/edge.elf") == (64LL << 20),
           "exactly 64 MiB is still a payload, and it is placed");
        unlink("/data/payloads/edge.elf");
        make_sized("/data/pkg-mutant-shop/uploads/.incoming/small.elf", 4096);
        g_out_len = 0; g_out[0] = 0; g_gh_calls = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/small.elf"
                             "&name=small.elf&run=1", 0);
        ck(strstr(g_out, "\"ok\":true") && g_gh_calls == 1 && fsize("/data/payloads/small.elf") == 4096,
           "a small ELF with run=1: placed, and handed to the loader (a stub here) once");
    }

    printf("== /api/payloads/place: the name a payload is placed under, and the bytes first ==\n");
    {
        struct { const char *file; const char *name; int elf; const char *want; const char *err;
                 const char *what; } N[] = {
            { "n1.elf", "My Payload.elf", 1, "/data/payloads/My-Payload.elf", 0,
              "a space becomes -: no space ever reaches the payload folder" },
            { "n2.elf", "a b&c'd.ELF", 1, "/data/payloads/a-b-c-d.ELF", 0,
              "...nor &, ' or anything outside A-Z a-z 0-9 . _ -, and an upper-case .ELF is kept as it is" },
            { "n3.elf", "x", 1, "/data/payloads/x.elf", 0, "an ELF with no extension gets .elf" },
            { "n4.elf", "x.zip", 1, "/data/payloads/x.elf", 0, "an ELF sent as x.zip: the bytes decide, x.elf" },
            { "n5.elf", "w.elf.zip", 1, "/data/payloads/w.elf", 0, "w.elf.zip is w.elf - never w.elf.elf" },
            { "n6.bin", "small.bin", 0, "/data/payloads/small.bin", 0,
              "a small .bin keeps its name: this console's loader takes .bin payloads" },
            { "n7.zip", "y.bin.zip", 0, 0, "not_an_elf",
              "a .bin is never MADE from another name: y.bin.zip that is no ELF is not a payload" },
            { "n8.zip", "z.zip", 0, 0, "not_an_elf", "a renamed archive: not_an_elf, not bad_name" },
            { "n9.zip", "../z.zip", 0, 0, "not_an_elf", "...even under a bad name: the bytes are asked first" },
            { "n10.elf", "../evil.elf", 1, 0, "bad_name", "an ELF under a name that could be a path: bad_name" },
            { "n11.elf", ".hidden.elf", 1, 0, "bad_name", "...or one that starts with a dot" },
            { "n12.elf", "", 1, "/data/payloads/n12.elf", 0, "no name: the uploaded file's own" },
            { "n13.elf", "PKG-MUTANT-SHOP.elf", 1, 0, "wrong_console",
              "the PS5's build of the shop is never placed on a PS4 (it would land on our boot copy)" },
            { "n14.elf", "pkg-mutant-shop-ps5.elf", 1, 0, "wrong_console", "...under any of its names" },
            { "n15.elf", "PKG-MUTANT-SHOP-PS4.elf", 1, "/data/payloads/PKG-MUTANT-SHOP-PS4.elf", 0,
              "...and the PS4's is" },
            /* A PHONE'S SECOND DOWNLOAD (CONTRACT 0.7): a browser names it "name (1).elf", and
               "name--1-.elf" was a stem of its own - a second GoldHEN entry beside the payload's */
            { "n16.elf", "ftpsrv-ps4 (1).elf", 1, "/data/payloads/ftpsrv-ps4.elf", 0,
              "a browser's \"name (1).elf\" is that payload's own name - the marker goes before the stem is taken" },
            { "n17.elf", "ftpsrv(12).elf", 1, "/data/payloads/ftpsrv.elf", 0,
              "...with no space before it too, and two digits" },
            { "n18.bin", "loader  (3).bin", 0, "/data/payloads/loader.bin", 0,
              "...before a .bin, every space with it, and the .bin kept" },
            { "n19.elf", "kstuff (2)", 1, "/data/payloads/kstuff.elf", 0, "...and at the end of a name with none" },
            { "n20.elf", "Tool (2024).elf", 1, "/data/payloads/Tool--2024-.elf", 0,
              "...but four digits are a name's own, not a browser's count" },
            { "n21.elf", "My Payload (v2).elf", 1, "/data/payloads/My-Payload--v2-.elf", 0,
              "...and so is anything but digits in the brackets" },
            { "n22.elf", "(1).elf", 1, "/data/payloads/-1-.elf", 0,
              "...and a name that is nothing but the marker keeps it" },
            { 0, 0, 0, 0, 0, 0 } };
        for (int i = 0; N[i].file; i++) {
            char srcp[300], es[400], en[400], q[1000], pe[300];
            snprintf(srcp, sizeof(srcp), "/data/pkg-mutant-shop/uploads/.incoming/%s", N[i].file);
            if (N[i].elf) make_sized(srcp, 4096); else make_file(srcp, "PK\x03\x04 not a payload at all");
            pct(srcp, es, sizeof(es), 1);
            pct(N[i].name, en, sizeof(en), 0);
            snprintf(q, sizeof(q), "/api/payloads/place?src=%s&name=%s&run=0", es, en);
            g_out_len = 0; g_out[0] = 0;
            payloads_place(SOCK, q, 0);
            if (N[i].want) {
                snprintf(pe, sizeof(pe), "\"path\":\"%s\"", N[i].want);
                ck(strstr(g_out, "\"ok\":true") && strstr(g_out, pe) && fsize(N[i].want) > 0, N[i].what);
                unlink(N[i].want);
            } else {
                snprintf(pe, sizeof(pe), "\"error\":\"%s\"", N[i].err);
                ck(strstr(g_out, pe) != NULL, N[i].what);
            }
            unlink(srcp);
        }
        {
            char nm[256] = "ftpsrv-ps4 (1).elf", st[128];
            p4_payload_name_fix(nm, sizeof(nm));
            p4_stem(nm, st, sizeof(st));
            ck(!strcmp(nm, "ftpsrv-ps4.elf") && !strcmp(st, "ftpsrv"),
               "...so its stem is the payload's own, ftpsrv - never ftpsrv-ps4--1-");
        }
        static char lsrc[1300], lq[3000];
        int k = snprintf(lsrc, sizeof(lsrc), "/data/pkg-mutant-shop/uploads/.incoming/");
        while (k < 1100) lsrc[k++] = 'a';
        memcpy(lsrc + k, ".elf", 5);
        snprintf(lq, sizeof(lq), "/api/payloads/place?src=%s&name=x.elf&run=0", lsrc);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, lq, 0);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"path_too_long\""),
           "a src too long to read whole: 400 path_too_long, never a shorter path");
        char ln[400];
        memset(ln, 'n', 300); memcpy(ln + 300, ".elf", 5);
        snprintf(lq, sizeof(lq), "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/s.elf&name=%s&run=0", ln);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, lq, 0);
        ck(strstr(g_out, "\"error\":\"path_too_long\"") != NULL, "...and so is a name too long to read whole");
        make_sized("/data/pkg-mutant-shop/uploads/.incoming/z0.elf", 4096);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/z0.elf%00.zip&name=z.elf", 0);
        ck(strstr(g_out, "400 Bad Request") && strstr(g_out, "\"error\":\"bad_path\""),
           "a src holding a NUL: 400 bad_path, not the file before it");
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/z0.elf&name=a.elf%00b", 0);
        ck(strstr(g_out, "\"error\":\"bad_path\"") && fsize("/data/payloads/a.elf") < 0,
           "...and a name holding one: bad_path, nothing placed as a.elf");
        unlink("/data/pkg-mutant-shop/uploads/.incoming/z0.elf");
    }

    printf("== /api/payloads/place: the ELF gate (4.0.0 B4) and a raw .bin's run (E5) ==\n");
    {
        /* a 64-byte ELF header of a given class, type and machine (little-endian) */
        static unsigned char h[64];
        struct { int cls, typ, mach; const char *name; const char *err; const char *said; const char *what; } G[] = {
            { 2, 3, 0x3E, "dyn.elf", 0, 0, "ET_DYN x86-64: a payload - placed" },
            { 2, 2, 0x3E, "exec.elf", 0, 0, "ET_EXEC x86-64: a payload - placed" },
            { 2, 0xFE18, 0x3E, "plug.elf", "elf_not_payload", "\"why\":\"send_elf_not_payload\"",
              "e_type 0xFE18 (an SCE module): 400 elf_not_payload, the plugin sentence's key, nothing placed" },
            { 2, 0xFE10, 0x3E, "plug2.elf", "elf_not_payload", "This is a plugin, not a payload, so it was not put in the payload menu.",
              "...and e_type 0xFE10 the same" },
            { 2, 2, 0xB7, "arm.elf", "elf_wrong_arch", "\"why\":\"send_elf_wrong_arch\"",
              "e_machine 0xB7 (AArch64): 400 elf_wrong_arch, its sentence's key, nothing placed" },
            { 1, 2, 0x3E, "e32.elf", "elf_wrong_arch", "This program is not built for a PlayStation", "...and a 32-bit ELF" },
            { 2, 3, 0x3E, "dynbin.bin", 0, 0, "an ELF payload under a .bin name: placed under that name" },
            { 2, 0xFE18, 0x3E, "plug.bin", "elf_not_payload", "This is a plugin",
              "...but a plugin under a .bin name is still a plugin - not a raw payload" },
            { 0, 0, 0, 0, 0, 0, 0 } };
        for (int i = 0; G[i].name; i++) {
            char srcp[300], q[700], dstp[300], e[80];
            memset(h, 0, sizeof(h));
            memcpy(h, "\x7f" "ELF", 4);
            h[4] = (unsigned char)G[i].cls; h[5] = 1; h[6] = 1;
            h[16] = (unsigned char)(G[i].typ & 0xFF); h[17] = (unsigned char)(G[i].typ >> 8);
            h[18] = (unsigned char)(G[i].mach & 0xFF); h[19] = (unsigned char)(G[i].mach >> 8);
            snprintf(srcp, sizeof(srcp), "/data/pkg-mutant-shop/uploads/.incoming/g-%s", G[i].name);
            snprintf(dstp, sizeof(dstp), GH_PAYLOAD_DIR "/%s", G[i].name);
            make_head(srcp, h, sizeof(h), 4096);
            snprintf(q, sizeof(q), "/api/payloads/place?src=%s&name=%s&run=0", srcp, G[i].name);
            g_out_len = 0; g_out[0] = 0; g_gh_calls = 0;
            payloads_place(SOCK, q, 0);
            if (!G[i].err) {
                ck(strstr(g_out, "\"ok\":true") && fsize(dstp) == 4096, G[i].what);
            } else {
                snprintf(e, sizeof(e), "\"error\":\"%s\"", G[i].err);
                ck(strstr(g_out, "400 Bad Request") && strstr(g_out, e) && strstr(g_out, G[i].said) &&
                   fsize(dstp) < 0 && fsize(srcp) == 4096 && g_gh_calls == 0, G[i].what);
            }
            unlink(dstp);
            unlink(srcp);
        }
        /* A RAW .bin: a place puts it in the menu; a run starts it only when it is known */
        const char *RAW = "/data/pkg-mutant-shop/uploads/.incoming/raw.bin";
        const char *GH1 = GH_PAYLOAD_DIR "/onefamily.bin";
        make_head(RAW, "\xEB\x3E raw payload", 14, 4096);
        g_known = 0; g_known_calls = 0; g_gh_calls = 0; g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/raw.bin"
                             "&name=onefamily.bin&run=1", 0);
        ck(strstr(g_out, "409 Conflict") && strstr(g_out, "\"error\":\"unknown-raw-payload\"") &&
           strstr(g_out, "\"placed\":true") && strstr(g_out, "\"why\":\"phb_not_runnable\"") &&
           strstr(g_out, "\"message\":\"It is in the payload menu, but it was not started") &&
           fsize(GH1) == 4096 && g_gh_calls == 0 && g_known_calls == 1 && !strcmp(g_known_path, GH1),
           "a raw .bin nothing can name, run=1: placed, NOT started - 409 unknown-raw-payload, the loader never reached");
        unlink(GH1);
        make_head(RAW, "\xEB\x3E raw payload", 14, 4096);
        g_known = 1; g_known_calls = 0; g_gh_calls = 0; g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/raw.bin"
                             "&name=onefamily.bin&run=1", 0);
        ck(g_gh_calls == 1 && g_known_calls == 1 && !strstr(g_out, "unknown-raw-payload") && fsize(GH1) == 4096,
           "...a known one (the catalogue's sha, or a delivery's note naming it): handed to the loader");
        unlink(GH1);
        make_head(RAW, "\xEB\x3E raw payload", 14, 4096);
        g_known = 0; g_known_calls = 0; g_gh_calls = 0; g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/raw.bin"
                             "&name=onefamily.bin&run=0", 0);
        ck(strstr(g_out, "\"ok\":true") && g_known_calls == 0 && g_gh_calls == 0 && fsize(GH1) == 4096,
           "...run=0: placed, and nothing asked - a place is not a run");
        unlink(GH1);
        make_sized("/data/pkg-mutant-shop/uploads/.incoming/elfbin.bin", 4096);
        g_known = 0; g_known_calls = 0; g_gh_calls = 0; g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/elfbin.bin"
                             "&name=elfbin.bin&run=1", 0);
        ck(g_gh_calls == 1 && g_known_calls == 0 && fsize(GH_PAYLOAD_DIR "/elfbin.bin") == 4096,
           "an ELF payload under a .bin name, run=1: the ELF gate passed it and the raw rule is not asked");
        unlink(GH_PAYLOAD_DIR "/elfbin.bin");
        make_head("/data/pkg-mutant-shop/uploads/.incoming/big.bin", "\xEB\x3E", 2, 9LL << 20);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/big.bin"
                             "&name=big.bin&run=1", 0);
        ck(strstr(g_out, "\"error\":\"not_an_elf\"") && fsize(GH_PAYLOAD_DIR "/big.bin") < 0,
           "a raw .bin of 9 MiB is no payload: not_an_elf, nothing placed (the 8 MiB rule)");
        unlink("/data/pkg-mutant-shop/uploads/.incoming/big.bin");

                /* "under 8 MiB" (E5) at 8 MiB exactly */
        make_head("/data/pkg-mutant-shop/uploads/.incoming/b8.bin", "\xEB\x3E", 2, 8LL << 20);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/b8.bin&name=b8.bin&run=0", 0);
        ck(strstr(g_out, "\"error\":\"not_an_elf\"") && fsize(GH_PAYLOAD_DIR "/b8.bin") < 0,
           "a raw .bin of exactly 8 MiB is not under 8 MiB: not_an_elf, nothing placed");
        make_head("/data/pkg-mutant-shop/uploads/.incoming/b8m.bin", "\xEB\x3E", 2, (8LL << 20) - 1);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/b8m.bin&name=b8m.bin&run=0", 0);
        ck(strstr(g_out, "\"ok\":true") && fsize(GH_PAYLOAD_DIR "/b8m.bin") == (8LL << 20) - 1,
           "...one byte less is placed");
        unlink("/data/pkg-mutant-shop/uploads/.incoming/b8.bin");
        unlink(GH_PAYLOAD_DIR "/b8m.bin");
        /* a known raw .bin a place started leaves its ran record, naming the bytes that went */
        make_head(RAW, "\xEB\x3E raw payload", 14, 4096);
        g_known = 1; g_gh_ok = 1; g_known_calls = 0; g_gh_calls = 0; g_ran_calls = 0; g_ran_stem[0] = 0;
        g_known_sha[0] = 0; g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/raw.bin"
                             "&name=onefamily.bin&run=1", 0);
        {
            char want[72] = {0};
            int f = open(GH1, O_RDONLY);
            if (f >= 0) { p4_fd_sha(f, want); close(f); }
            ck(g_gh_calls == 1 && strstr(g_out, "\"ran\":true") && g_ran_calls == 1 && !strcmp(g_ran_stem, "onefamily") &&
               !strcmp(g_ran_by, "place") && want[0] && !strcmp(g_ran_sha, want) && !strcmp(g_known_sha, want),
               "a known raw .bin a place started: its ran record (by=place) names the sha of the very bytes that went - "
               "the sha the known-sha rule was asked about");
        }
        g_gh_ok = 0;
        unlink(GH1);
        /* a catalogued .bin lands under its file_as, whatever its release named it */
        make_head(RAW, "\xEB\x3E raw payload", 14, 4096);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/raw.bin"
                             "&name=rawcat_v2.0_release_2026-11-05.bin&run=0", 0);
        ck(strstr(g_out, "\"ok\":true") && strstr(g_out, "/data/payloads/rawcat.bin\"") &&
           fsize(GH_PAYLOAD_DIR "/rawcat.bin") == 4096 && fsize(GH_PAYLOAD_DIR "/rawcat_v2.0_release_2026-11-05.bin") < 0,
           "a phone's rawcat_v2.0_release_2026-11-05.bin is placed as rawcat.bin, its catalogue row's file_as - one "
           "entry in GoldHEN's menu for every release");
        unlink(GH_PAYLOAD_DIR "/rawcat.bin");
        make_head(RAW, "\xEB\x3E raw payload", 14, 4096);
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/raw.bin"
                             "&name=someone_else_v1.bin&run=0", 0);
        ck(strstr(g_out, "\"ok\":true") && fsize(GH_PAYLOAD_DIR "/someone_else_v1.bin") == 4096,
           "...a .bin no catalogue row names keeps the name it was sent with");
        unlink(GH_PAYLOAD_DIR "/someone_else_v1.bin");
        /* what a place starts is the file it checks as it starts it */
        make_sized("/data/pkg-mutant-shop/uploads/.incoming/swapp.elf", 4096);
        g_ilog_hook = swap_place_to_plugin; g_gh_calls = 0; g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/swapp.elf"
                             "&name=swapp.elf&run=1", 0);
        ck(g_gh_calls == 0 && strstr(g_out, "\"error\":\"elf_not_payload\"") && strstr(g_out, "\"placed\":true"),
           "an .elf placed, then replaced by a plugin before it is started: the start checks the file it opens and "
           "sends - refused (placed:true), nothing handed to the loader");
        g_ilog_hook = NULL;
        unlink(GH_PAYLOAD_DIR "/swapp.elf");
        make_head("/data/pkg-mutant-shop/uploads/.incoming/swapr.bin", "\xEB\x3E raw payload", 14, 4096);
        g_ilog_hook = swap_place_to_other_raw; g_known = 1; g_gh_calls = 0; g_known_sha[0] = 0;
        g_out_len = 0; g_out[0] = 0;
        payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/swapr.bin"
                             "&name=swapr.bin&run=1", 0);
        {
            char want[72] = {0};
            int f = open(GH_PAYLOAD_DIR "/swapr.bin", O_RDONLY);
            if (f >= 0) { p4_fd_sha(f, want); close(f); }
            ck(g_gh_calls == 1 && g_gh_nbytes > 0 && !memcmp(g_gh_bytes, "\xEB\x3E OTHER RAW", 12) && want[0] &&
               !strcmp(g_known_sha, want),
               "...a raw .bin replaced before its start: the known-sha rule is asked about the bytes that go, read "
               "from the one open file that sends them");
        }
        g_ilog_hook = NULL; g_known = 0;
        unlink(GH_PAYLOAD_DIR "/swapr.bin");
        /* 4.0.0: THE DELIVERY LANDS WHILE THE START HOLDS THE FILE - the moment it opens it,
           before it reads a byte of it (the "placed" line arms the hold; HELD_SWAP). The start's own
           descriptor still holds the bytes it checks; the name holds others from then on, so a start
           that sent the name opened again would hand over bytes nobody checked. */
        {
            static unsigned char plug[64];
            memset(plug, 0, sizeof(plug));
            memcpy(plug, "\x7f" "ELF", 4);
            plug[4] = 2; plug[5] = 1; plug[6] = 1;
            plug[16] = 0x18; plug[17] = 0xFE; plug[18] = 0x3E;
            make_sized("/data/pkg-mutant-shop/uploads/.incoming/heldp.elf", 4096);
            g_arm_path = GH_PAYLOAD_DIR "/heldp.elf"; g_arm_bytes = plug; g_arm_n = sizeof(plug);
            g_ilog_hook = arm_held_now; g_gh_ok = 1; g_gh_calls = 0; g_out_len = 0; g_out[0] = 0;
            payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/heldp.elf"
                                 "&name=heldp.elf&run=1", 0);
            ck(g_held_landed && fsize(GH_PAYLOAD_DIR "/heldp.elf") == (long long)sizeof(plug) && g_gh_calls == 1 &&
               g_gh_nbytes > 0 && !memcmp(g_gh_bytes, P4E, P4E_LEN) && strstr(g_out, "\"ran\":true"),
               "an .elf placed, then replaced by a plugin while its start holds it open: the loader is handed the "
               "payload the start checked, from that one open file - not the plugin the name holds now");
            char want[72] = {0};
            make_head("/data/pkg-mutant-shop/uploads/.incoming/heldr.bin", "\xEB\x3E raw payload", 14, 4096);
            {
                int f = open("/data/pkg-mutant-shop/uploads/.incoming/heldr.bin", O_RDONLY);
                if (f >= 0) { p4_fd_sha(f, want); close(f); }
            }
            g_arm_path = GH_PAYLOAD_DIR "/heldr.bin"; g_arm_bytes = "\xEB\x3E OTHER RAW"; g_arm_n = 12;
            g_ilog_hook = arm_held_now; g_known = 1; g_gh_calls = 0; g_known_sha[0] = 0;
            g_ran_calls = 0; g_ran_sha[0] = 0; g_out_len = 0; g_out[0] = 0;
            payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/heldr.bin"
                                 "&name=heldr.bin&run=1", 0);
            ck(g_held_landed && file_is(GH_PAYLOAD_DIR "/heldr.bin", "\xEB\x3E OTHER RAW") && g_gh_calls == 1 &&
               g_gh_nbytes > 0 && !memcmp(g_gh_bytes, "\xEB\x3E raw payload", 14) && want[0] &&
               !strcmp(g_known_sha, want) && g_ran_calls == 1 && !strcmp(g_ran_sha, want),
               "...a raw .bin replaced the same way: the bytes that go are the ones the known-sha rule was asked "
               "about, and the ran record names their sha");
            g_ilog_hook = NULL; g_known = 0; g_gh_ok = 0; g_held_watch = NULL;
            unlink(GH_PAYLOAD_DIR "/heldp.elf"); unlink(GH_PAYLOAD_DIR "/heldr.bin");
        }
        /* THE PLACE'S RAN RECORD NAMES THE BYTES THE LOADER TOOK. An .elf is placed (the
           place's sha is the placed bytes', as the real p4_place_elf gives it), and right at the "placed"
           line - before its start opens the file - a delivery puts ANOTHER PAYLOAD there. The start opens
           and vets that one (a payload: it goes), so the ran record (by=place) and the answer's "sha" must
           name those bytes, never the place's sha of the ones that were replaced. */
        {
            const char *SRCQ = "/data/pkg-mutant-shop/uploads/.incoming/heldq.elf";
            char placed[72] = {0}, went[72] = {0};
            make_sized(SRCQ, 4096);
            {
                int f = open(SRCQ, O_RDONLY);
                if (f >= 0) { p4_fd_sha(f, placed); close(f); }
            }
            snprintf(g_place_sha, sizeof(g_place_sha), "%s", placed);
            g_ilog_hook = swap_place_to_other_payload; g_gh_ok = 1; g_gh_calls = 0;
            g_ran_calls = 0; g_ran_sha[0] = 0; g_ran_by[0] = 0; g_out_len = 0; g_out[0] = 0;
            payloads_place(SOCK, "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/heldq.elf"
                                 "&name=heldq.elf&run=1", 0);
            {
                int f = open(GH_PAYLOAD_DIR "/heldq.elf", O_RDONLY);
                if (f >= 0) { p4_fd_sha(f, went); close(f); }
            }
            ck(g_gh_calls == 1 && g_gh_nbytes > 0 && !memcmp(g_gh_bytes, HELDQ_OTHER, P4E_LEN + 22) &&
               strstr(g_out, "\"ran\":true") && placed[0] && went[0] && strcmp(placed, went) &&
               g_ran_calls == 1 && !strcmp(g_ran_by, "place") && !strcmp(g_ran_stem, "heldq") &&
               !strcmp(g_ran_sha, went),
               "an .elf placed, then replaced by ANOTHER PAYLOAD before its start opens it: that payload goes, and "
               "the ran record (by=place) names the sha of the bytes the loader took - not the place's sha of the "
               "bytes that were replaced");
            {
                char want[90];
                snprintf(want, sizeof(want), "\"sha\":\"%s\"", went);
                ck(went[0] && strstr(g_out, want) != NULL,
                   "...and the place's answer names the same sha: the bytes that went");
            }
            g_place_sha[0] = 0; g_ilog_hook = NULL; g_gh_ok = 0;
            unlink(GH_PAYLOAD_DIR "/heldq.elf");
        }
    }

    printf("== /api/payloads/place and apply: replace_other only on a marked POST (4.0.0 D2, R14) ==\n");
    {
        /* post_dispatch is the real one: it reads the request's X-PMS-Request and hands it on. The
           place itself is the real payloads_place; p4_place_elf is the stand-in that writes down the
           flags it got (the real choke point runs in the api:2 program). */
        const char *UPK = "/data/pkg-mutant-shop/uploads/.incoming/kfam.elf";
        const char *QR = "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/kfam.elf"
                         "&name=kfam.elf&run=0&replace_other=1";
        const char *QN = "/api/payloads/place?src=/data/pkg-mutant-shop/uploads/.incoming/kfam.elf"
                         "&name=kfam.elf&run=0";
        static char req[1400];
        make_sized(UPK, 4096);
        snprintf(req, sizeof(req), "POST %s HTTP/1.1\r\nHost: 10.0.0.86:8710\r\nX-PMS-Request: 1\r\n\r\n", QR);
        g_out_len = 0; g_out[0] = 0; g_place_flags = -1;
        post_dispatch(SOCK, QR, req, "");
        ck(strstr(g_out, "\"ok\":true") && g_place_flags == P4_PUB_REPLACE_OTHER &&
           !strstr(g_out, "\"stub\":\"post\""),
           "a MARKED POST place with replace_other=1 hands P4_PUB_REPLACE_OTHER on (post_dispatch answers it)");
        unlink("/data/payloads/kfam.elf");
        make_sized(UPK, 4096);
        snprintf(req, sizeof(req), "POST %s HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n\r\n", QR);
        g_out_len = 0; g_out[0] = 0; g_place_flags = -1;
        post_dispatch(SOCK, QR, req, "");
        ck(strstr(g_out, "\"ok\":true") && g_place_flags == 0,
           "...the same parameter on an UNMARKED POST is ignored - the place is 3.99.4's, replacing no project");
        unlink("/data/payloads/kfam.elf");
        make_sized(UPK, 4096);
        snprintf(req, sizeof(req), "POST %s HTTP/1.1\r\nHost: 10.0.0.86:8710\r\nX-PMS-Request: 1\r\n\r\n", QN);
        g_out_len = 0; g_out[0] = 0; g_place_flags = -1;
        post_dispatch(SOCK, QN, req, "");
        ck(strstr(g_out, "\"ok\":true") && g_place_flags == 0, "...and a marked POST that does not ask replaces nothing");
        unlink("/data/payloads/kfam.elf");
        make_sized(UPK, 4096);
        g_place_refuse = P4_ERR_OTHER_PROJECT;
        g_out_len = 0; g_out[0] = 0;
        post_dispatch(SOCK, QN, req, "");
        ck(strstr(g_out, "409 Conflict") && strstr(g_out, "\"ok\":false,\"error\":\"slot-other-project\"") &&
           strstr(g_out, "\"other\":\"Org/kfam-ng\"") &&
           strstr(g_out, "The payload menu holds another project's kfam, so it was kept.") &&
           fsize(UPK) == 4096 && fsize("/data/payloads/kfam.elf") < 0,
           "another project's copy: 409 slot-other-project naming it, said in words, and the upload kept "
           "for the second press");
        g_place_refuse = P4_ERR_UNPROVEN;
        g_out_len = 0; g_out[0] = 0;
        post_dispatch(SOCK, QN, req, "");
        ck(strstr(g_out, "409 Conflict") && strstr(g_out, "\"error\":\"slot-unproven\"") && !strstr(g_out, "\"other\"") &&
           strstr(g_out, "could not be named, so it was kept") && fsize(UPK) == 4096,
           "a copy nobody can name: 409 slot-unproven, said in words, the upload kept");
        /* VC-9: A HEAP THAT SAYS NO STILL ANSWERS THE REFUSAL'S OWN WORD. p4_send_kept is the one 409
           of place, apply and Run (O1); out of memory it loses its detail, never its word - the PS5's
           pl_send_family_refusal chooses its bare body by rc the same way. Each body must be exactly
           the bare one, so a hook that did not bite (the whole body) cannot pass. */
        {
            static const char BARE_OTHER[] = "{\"ok\":false,\"error\":\"slot-other-project\"}";
            static const char BARE_UNP[] = "{\"ok\":false,\"error\":\"slot-unproven\"}";
            const char *body;
            g_place_refuse = P4_ERR_OTHER_PROJECT; g_place_oom = 1;
            g_out_len = 0; g_out[0] = 0;
            post_dispatch(SOCK, QN, req, "");
            g_fail_heap = 0; g_place_oom = 0;
            body = strstr(g_out, "\r\n\r\n");
            ck(strstr(g_out, "409 Conflict") && body && !strcmp(body + 4, BARE_OTHER) && fsize(UPK) == 4096,
               "out of memory, a phone's place over another project's copy still answers 409 "
               "slot-other-project (never slot-unproven), the upload kept");
            g_out_len = 0; g_out[0] = 0;
            g_fail_heap = 1;
            p4_send_kept(SOCK, P4_ERR_OTHER_PROJECT, "kfam", "Org/kfam-ng", "{\"k\":\"note\",\"state\":\"done\"}");
            g_fail_heap = 0;
            body = strstr(g_out, "\r\n\r\n");
            ck(strstr(g_out, "409 Conflict") && body && !strcmp(body + 4, BARE_OTHER),
               "...apply's 409 with its steps, out of memory: slot-other-project");
            g_out_len = 0; g_out[0] = 0;
            g_fail_heap = 1;
            p4_send_kept(SOCK, P4_ERR_UNPROVEN, "kfam", "", NULL);
            g_fail_heap = 0;
            body = strstr(g_out, "\r\n\r\n");
            ck(strstr(g_out, "409 Conflict") && body && !strcmp(body + 4, BARE_UNP),
               "...and a copy nobody can name, out of memory: slot-unproven");
            g_out_len = 0; g_out[0] = 0;
            p4_send_kept(SOCK, P4_ERR_OTHER_PROJECT, "kfam", "Org/kfam-ng", NULL);
            ck(strstr(g_out, "\"other\":\"Org/kfam-ng\"") && strstr(g_out, "\"detail\":\"The payload menu holds"),
               "...and with the heap back, the whole answer again (other and detail)");
        }
        g_place_refuse = 0;
        unlink(UPK);
        /* apply: an unmarked POST never reaches the route; a marked one is handed its mark */
        const char *QA = "/api/payloads/apply?name=kfam.elf&replace_other=1";
        snprintf(req, sizeof(req), "POST %s HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n\r\n", QA);
        g_out_len = 0; g_out[0] = 0; g_apply_marked = -1;
        post_dispatch(SOCK, QA, req, "");
        ck(strstr(g_out, "403 Forbidden") && strstr(g_out, "missing_request_header") && g_apply_marked == -1,
           "an UNMARKED POST /api/payloads/apply is refused before the route runs, replace_other and all");
        snprintf(req, sizeof(req), "POST %s HTTP/1.1\r\nHost: 10.0.0.86:8710\r\nX-PMS-Request: 1\r\n\r\n", QA);
        g_out_len = 0; g_out[0] = 0; g_apply_marked = -1;
        post_dispatch(SOCK, QA, req, "");
        ck(strstr(g_out, "\"stub\":\"apply\"") && g_apply_marked == 1, "...and a marked one is handed its mark");
    }

    /* 3.99.5: the boot keep rule moved into shared/pms_keep.h and is driven by test_boot_keep_c.py
       (G2.2). pb_deploy_all now pulls in the whole api:2 infrastructure and is no longer lifted as
       a small standalone program, so its keep test lives there now, against pms_keep_decide. */

    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


GATE_PRELUDE = r"""
/* GENERATED by tools/test_ps4_send_guards.py - do not edit. Lifted verbatim from server_ps4.c. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <pthread.h>
#include <sys/types.h>
#include <sys/time.h>
#define SOCK 1000
#define POST_BODY_MAX (256 * 1024)
#ifndef SHUT_WR
#define SHUT_WR 1
#endif
#ifndef SOL_SOCKET
#define SOL_SOCKET 0xffff
#endif
#ifndef SO_RCVTIMEO
#define SO_RCVTIMEO 0x1006
#endif
/* THE CLOCK: a tick per look, plus what each read is made to cost (g_read_cost) - so a client that
   trickles its header can be played out in fake time. */
static long long g_clock, g_read_cost;
static long long now_ms(void) { return ++g_clock; }
static int pms_shutdown(int fd, int how) { (void)fd; (void)how; return 0; }
/* THE CLIENT: g_feed is what it sends, at most g_feed_step bytes a read (0: whatever is asked). */
static const char *g_feed;
static size_t g_feed_len, g_feed_pos, g_feed_step;
static int g_reads;
static ssize_t pms_read(int fd, void *b, size_t n) {
    (void)fd;
    g_reads++;
    g_clock += g_read_cost;
    if (!g_feed || g_feed_pos >= g_feed_len) return 0;
    size_t k = g_feed_len - g_feed_pos;
    if (g_feed_step && k > g_feed_step) k = g_feed_step;
    if (k > n) k = n;
    memcpy(b, g_feed + g_feed_pos, k);
    g_feed_pos += k;
    return (ssize_t)k;
}
/* SO_RCVTIMEO as each call gave it, in ms - how "every read gets what is left" is seen */
static long long g_rcvto[64];
static int g_rcvto_n;
static int pms_setsockopt(int fd, int lvl, int opt, const void *v, size_t len) {
    (void)fd; (void)lvl; (void)len;
    if (opt == SO_RCVTIMEO && g_rcvto_n < 64) {
        const struct timeval *tv = (const struct timeval *)v;
        g_rcvto[g_rcvto_n++] = (long long)tv->tv_sec * 1000 + (long long)tv->tv_usec / 1000;
    }
    return 0;
}
#define shutdown(a, b)            pms_shutdown(a, b)
#define setsockopt(a, b, c, d, e) pms_setsockopt(a, b, c, d, e)
#define read(f, b, n)             pms_read(f, b, n)
/* THE ANSWER CAPTURED: write() into g_out, so the gate's 403/414 and the CORS header can be read. */
static char g_out[8192];
static size_t g_out_len;
static int write_all(int fd, const char *buf, size_t len) {
    (void)fd;
    if (g_out_len + len >= sizeof(g_out)) len = sizeof(g_out) - 1 - g_out_len;
    memcpy(g_out + g_out_len, buf, len);
    g_out_len += len;
    g_out[g_out_len] = 0;
    return 0;
}
static const char *strcasestr_local(const char *hay, const char *needle) {
    size_t n = strlen(needle);
    for (; *hay; hay++) if (!strncasecmp(hay, needle, n)) return hay;
    return NULL;
}
/* PATH_TOO_LONG_JSON is the console's; its text is pinned against the source in main() below. */
#define PATH_TOO_LONG_JSON "{\"ok\":false,\"error\":\"path_too_long\",\"detail\":\"" \
    "That file name is too long for the console. Shorten it and send it again.\"}"
static ssize_t write_all_checked(int fd, const char *buf, size_t len) {
    write_all(fd, buf, len);
    return (ssize_t)len;
}
/* THE ROUTES conn_serve hands a request to: each only says it was reached, and with what. */
static char g_route[400];
static void handle_get(int fd, const char *rawpath, const char *req) {
    (void)fd; (void)req;
    snprintf(g_route, sizeof(g_route), "get %.300s", rawpath);
}
static void serve_pkgfile(int fd, const char *path, const char *req, int head_only) {
    (void)fd; (void)req;
    snprintf(g_route, sizeof(g_route), "pkgfile %.300s head=%d", path, head_only);
}
static void fs_write_route(int fd, const char *path, const char *buf, int n) {
    (void)fd; (void)buf; (void)n;
    snprintf(g_route, sizeof(g_route), "write %.300s", path);
}
static void post_dispatch(int fd, const char *path, const char *req, const char *body) {
    (void)fd; (void)req;
    snprintf(g_route, sizeof(g_route), "post %.300s body=%.60s", path, body);
}
"""

GATE_MAIN = r"""

static int g_fail, g_n;
static void ck(int cond, const char *what) {
    g_n++;
    if (!cond) { printf("  FAIL %s\n    reply: %.200s\n", what, g_out); g_fail++; }
    else       printf("  ok   %s\n", what);
}
/* req_target + request_refused the way conn_serve runs them: 2 = target too long (414), 1 =
   refused (403), 0 = allowed. The asking origin is noted first, so the CORS line can be read. */
static int gate(const char *req) {
    g_out_len = 0; g_out[0] = 0;
    g_feed = NULL;
    cors_forget(SOCK);
    size_t ol = 0;
    const char *ov = req_header_value(req, "origin:", &ol);
    cors_remember(SOCK, ov, ol);
    int is_post = !strncmp(req, "POST ", 5);
    int is_options = !strncmp(req, "OPTIONS ", 8);
    char path[1024] = "/";
    int tr = req_target(req, path, sizeof(path));
    if (tr < 0) {
        if (is_post) fs_refuse_as(SOCK, "414 URI Too Long", "application/json", PATH_TOO_LONG_JSON);
        else         send_status(SOCK, "414 URI Too Long", "application/json", PATH_TOO_LONG_JSON);
        return 2;
    }
    return request_refused(SOCK, req, path, is_post, is_options) ? 1 : 0;
}
/* ONE WHOLE REQUEST THROUGH conn_serve, the lifted original: the client sends `len` bytes of `req`,
   and g_route says which route - if any - was run. */
static void serve_n(const char *req, size_t len) {
    g_out_len = 0; g_out[0] = 0; g_route[0] = 0;
    g_feed = req; g_feed_len = len; g_feed_pos = 0;
    g_reads = 0; g_rcvto_n = 0;
    conn_serve(SOCK);
    cors_forget(SOCK);
    g_feed = NULL;
}
static void serve(const char *req) { serve_n(req, strlen(req)); }
/* The answer an ALLOWED request gets, so its CORS line can be read (gate() writes only a refusal). */
static void answer_for(const char *req) {
    g_out_len = 0; g_out[0] = 0;
    cors_forget(SOCK);
    size_t ol = 0;
    const char *ov = req_header_value(req, "origin:", &ol);
    cors_remember(SOCK, ov, ol);
    send_status(SOCK, "200 OK", "application/json", "{}");
}

int main(void) {
    char longreq[1300];
#define UA "User-Agent: Mozilla/5.0 (Windows NT 10.0) HeadlessChrome/155\r\n"

    printf("== N1 HOST: every /api/ route and OPTIONS must name one of our addresses ==\n");
    /* The DNS-rebinding shape the contract names: Host a public name, no Origin, no Referer, the
       mark set - it must be refused, and cut nothing off. */
    ck(gate("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: evil.example:8710\r\n"
            "X-PMS-Request: 1\r\n\r\n") == 1 && strstr(g_out, "\"error\":\"host_not_allowed\"") &&
       strstr(g_out, "Open the shop by the console's address"),
       "a rebinding GET of fs/check (public Host, mark, no Origin): 403 host_not_allowed with the sentence");
    ck(gate("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: evil.example\r\nX-PMS-Request: 1\r\n"
            "Content-Length: 1\r\n\r\nx") == 1 && strstr(g_out, "host_not_allowed"),
       "...and a rebinding POST of fs/write");
    ck(gate("GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: attacker.test\r\n\r\n") == 1 &&
       strstr(g_out, "host_not_allowed"), "...and any other /api/ route");
    ck(gate("OPTIONS /api/fs/write?path=/data/x HTTP/1.1\r\nHost: evil.example\r\n"
            "Access-Control-Request-Method: POST\r\n\r\n") == 1 && strstr(g_out, "host_not_allowed"),
       "...and every OPTIONS");
    ck(gate("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n\r\n") == 0,
       "a private IPv4 Host passes");
    ck(gate("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: ps5.local\r\n\r\n") == 0,
       "...an mDNS .local name passes (not reachable for rebinding)");
    ck(gate("GET /api/fs/read?path=/data/x HTTP/1.1\r\n\r\n") == 0,
       "no Host at all keeps today's behaviour (an HTTP/1.0 tool)");
    ck(gate("GET /index.html HTTP/1.1\r\nHost: evil.example\r\n\r\n") == 0,
       "a static file is not an /api/ route: today's rules (the page itself)");

    printf("== N2 OPAQUE ORIGIN: Origin/Referer null is refused on every /api/ route and OPTIONS ==\n");
    /* A sandboxed frame on any website reads a private http address as Origin: null with no
       Sec-Fetch header at all (Chrome 155). The read must be refused too. */
    ck(gate("GET /api/fs/read?path=/system_data/priv/mms/app.db HTTP/1.1\r\nHost: 10.0.0.86\r\n" UA
            "Origin: null\r\n\r\n") == 1 && strstr(g_out, "\"error\":\"opaque_origin\"") &&
       strstr(g_out, "That request came from a page with no address of its own"),
       "a sandboxed frame's GET of fs/read (Origin: null, no Sec-Fetch): 403 opaque_origin, on a READ");
    ck(gate("GET /api/fs/list?path=/ HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: null\r\n\r\n") == 1 &&
       strstr(g_out, "opaque_origin"), "...and fs/list");
    ck(gate("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: null\r\n"
            "Content-Length: 1\r\n\r\nx") == 1 && strstr(g_out, "opaque_origin"), "...and fs/write");
    ck(gate("GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nReferer: null\r\n\r\n") == 1 &&
       strstr(g_out, "opaque_origin"), "...Referer: null too");
    ck(gate("GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: NULL\r\n\r\n") == 1 &&
       strstr(g_out, "opaque_origin"), "...'NULL' in capitals too");
    ck(gate("OPTIONS /api/fs/check?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: null\r\n"
            "Access-Control-Request-Headers: x-pms-request\r\n\r\n") == 1 && strstr(g_out, "opaque_origin"),
       "...and the pre-check, so X-PMS-Request is never approved for an opaque origin");
    ck(gate("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\n"
            "Origin: http://10.0.0.20:8710\r\nContent-Length: 30\r\n\r\nOrigin: null\r\nReferer: null\r\n") == 0,
       "a body that holds 'Origin: null' is not an opaque origin: only the header block is read");

    printf("== N3 CORS ANSWER: the asking private origin is echoed, never '*' ==\n");
    ck(gate("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n"
            "Origin: http://10.0.0.20:8710\r\n\r\n") == 0,
       "a phone's page on 10.x reading passes the gate");
    answer_for("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n"
               "Origin: http://10.0.0.20:8710\r\n\r\n");
    ck(strstr(g_out, "Access-Control-Allow-Origin: http://10.0.0.20:8710\r\n") &&
       strstr(g_out, "Vary: Origin\r\n"),
       "...and its answer echoes the origin, with Vary: Origin");
    ck(!strstr(g_out, "Access-Control-Allow-Origin: *"), "...never '*'");
    answer_for("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(!strstr(g_out, "Access-Control-Allow-Origin"),
       "a same-origin request (no Origin) gets no Access-Control-Allow-Origin at all");
    answer_for("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\n"
               "Origin: http://evil.example\r\n\r\n");
    ck(!strstr(g_out, "Access-Control-Allow-Origin"),
       "a public origin is never echoed (same-origin needs no header)");
    ck(cors_origin_ok("http://10.0.0.20:8710", 21) && cors_origin_ok("http://ps5.local", 16) &&
       !cors_origin_ok("https://10.0.0.20", 17) && !cors_origin_ok("http://evil.example", 19),
       "cors_origin_ok: http:// to a private or .local host, and nothing else");

    printf("== N3: Vary on every answer, one slot per socket, the PS5's 80-byte cap ==\n");
    answer_for("GET /api/fs/read?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(strstr(g_out, "Vary: Origin\r\n") && !strstr(g_out, "Access-Control-Allow-Origin"),
       "an answer that names nobody still says Vary: Origin (the PS5's rule: a cache must not mix the two)");
    {
        char o79[100], o80[100], q[300], want[200];
        int k = snprintf(o79, sizeof(o79), "http://");
        while (k < 79 - 6) o79[k++] = 'a';
        memcpy(o79 + k, ".local", 7);
        k = snprintf(o80, sizeof(o80), "http://");
        while (k < 80 - 6) o80[k++] = 'a';
        memcpy(o80 + k, ".local", 7);
        snprintf(q, sizeof(q), "GET /api/health HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: %s\r\n\r\n", o79);
        answer_for(q);
        snprintf(want, sizeof(want), "Access-Control-Allow-Origin: %s\r\n", o79);
        ck(strlen(o79) == 79 && strstr(g_out, want) != NULL, "a 79-byte private .local origin is echoed");
        snprintf(q, sizeof(q), "GET /api/health HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: %s\r\n\r\n", o80);
        answer_for(q);
        ck(strlen(o80) == 80 && !strstr(g_out, "Access-Control-Allow-Origin") && strstr(g_out, "Vary: Origin"),
           "...an 80-byte one is not (the PS5's cap; it was 200 here)");
        ck(cors_origin_ok(o79, 79) && !cors_origin_ok(o80, 80), "...and cors_origin_ok holds the cap itself");
    }
    {
        char l[300];
        cors_remember(5, "http://10.0.0.5", 15);
        cors_remember(6, "http://10.0.0.6:8710", 20);
        cors_line(5, l, sizeof(l));
        int a = strstr(l, "Access-Control-Allow-Origin: http://10.0.0.5\r\nVary: Origin\r\n") != NULL;
        cors_line(6, l, sizeof(l));
        int b = strstr(l, "Access-Control-Allow-Origin: http://10.0.0.6:8710\r\n") != NULL;
        ck(a && b, "two sockets, two origins: each answer names its own");
        cors_forget(5);
        cors_line(5, l, sizeof(l));
        a = !strstr(l, "Access-Control") && strstr(l, "Vary: Origin\r\n");
        cors_line(6, l, sizeof(l));
        ck(a && strstr(l, "http://10.0.0.6:8710"), "forgetting one socket's origin leaves the other's alone");
        cors_remember(6, "http://evil.example", 19);
        cors_line(6, l, sizeof(l));
        ck(!strstr(l, "Access-Control") && strstr(l, "Vary: Origin"),
           "noting a new request clears what the socket held first");
        int all = 1;
        for (int fd = 100; fd < 300; fd++) cors_remember(fd, "http://10.0.0.9", 15);
        for (int fd = 100; fd < 300; fd++) {
            cors_line(fd, l, sizeof(l));
            if (!strstr(l, "Access-Control-Allow-Origin: http://10.0.0.9\r\n")) all = 0;
        }
        for (int fd = 100; fd < 300; fd++) cors_forget(fd);
        ck(all, "two hundred cross-origin requests at once each keep their line (the old table held 64)");
        cors_remember(CORS_FD_MAX, "http://10.0.0.9", 15);
        cors_line(CORS_FD_MAX, l, sizeof(l));
        ck(!strstr(l, "Access-Control") && strstr(l, "Vary: Origin"),
           "a descriptor past the table: no echo, and still Vary");
        cors_forget(6);
    }

    printf("== N4 THE KICK PROOF: only a marked, private, real request may cut an upload off ==\n");
    ck(request_may_kick("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\n"
                        "X-PMS-Request: 1\r\n\r\n"),
       "a private-Host check with X-PMS-Request: 1 may kick");
    ck(!request_may_kick("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: evil.example\r\n"
                         "X-PMS-Request: 1\r\n\r\n"),
       "...but a REBINDING page (public Host) with the mark may NOT (the DNS-rebinding read of the mark)");
    ck(!request_may_kick("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n"),
       "...nor one without the mark");
    ck(!request_may_kick("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\n"
                         "X-PMS-Request: 1\r\nSec-Fetch-Dest: image\r\n\r\n"),
       "...nor one a browser loaded as an image");
    ck(!request_may_kick("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\n"
                         "X-PMS-Request: 1\r\nOrigin: null\r\n\r\n"),
       "...nor one from an opaque origin");
    ck(pms_request_marked("GET /x HTTP/1.1\r\nHost: c\r\nx-pms-request:1\r\n\r\n") &&
       !pms_request_marked("GET /x HTTP/1.1\r\nHost: c\r\nX-PMS-Request: 11\r\n\r\n") &&
       !pms_request_marked("POST /x HTTP/1.1\r\nHost: c\r\nContent-Length: 18\r\n\r\nX-PMS-Request: 1\r\n"),
       "the mark is exactly 1, in the header block, in any case - not in the body");
    ck(gate("OPTIONS /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86:8710\r\n"
            "Origin: http://10.0.0.20:8710\r\nAccess-Control-Request-Headers: x-pms-request\r\n\r\n") == 0,
       "a phone's pre-check on a private address passes the gate (conn_serve then approves the mark)");
    ck(gate("GET /api/fs/delete?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nSec-Fetch-Mode: navigate\r\n"
            "Sec-Fetch-Dest: document\r\n\r\n") == 1 && strstr(g_out, "403 Forbidden") &&
       strstr(g_out, "\r\n\r\nthis route is not a page or an image"),
       "a state-changing route loaded as a page: 403 in the PS5's words, \"this route is not a page or an image\"");

    printf("== N5 PARSING: a request target of 1024+ characters is refused, never served as / ==\n");
    {
        int k = snprintf(longreq, sizeof(longreq), "GET /api/fs/write?path=/data/");
        while (k < 1200) longreq[k++] = 'a';
        static const char TAIL[] = " HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n";
        memcpy(longreq + k, TAIL, sizeof(TAIL));
        char path[1024];
        ck(req_target(longreq, path, sizeof(path)) < 0,
           "a target longer than the 1024-byte buffer: req_target refuses it (-1), never cuts it to /");
    }
    ck(req_target("GET /api/health HTTP/1.1\r\nHost: x\r\n\r\n", (char[1024]){0}, 1024) == 1,
       "a normal target fits");
    ck(req_target("garbage-with-no-space\r\n", (char[1024]){0}, 1024) == 0,
       "a request line with no space after the method: no target");
    ck(gate(longreq) == 2 && strstr(g_out, "414 URI Too Long") && strstr(g_out, "\"error\":\"path_too_long\""),
       "the gate answers a 1024+ target 414 path_too_long, not a 403 for /");
    /* post_body_read: a bare \n\n header is accepted; a header that never ends is 431; a body cut
       short is 408 - the request never reaches a handler. */
    {
        char *heap = NULL;
        char b1[8192];
        int n1 = snprintf(b1, sizeof(b1), "POST /api/install HTTP/1.1\nHost: 10.0.0.86\nContent-Length: 2\n\nhi");
        g_out_len = 0; g_out[0] = 0;
        const char *body = post_body_read(SOCK, b1, n1, (int)sizeof(b1), &heap);
        ck(body && !strcmp(body, "hi"), "a bare \\n\\n header is a header: the body is read whole");
        free(heap);
        char b2[8192];
        int n2 = snprintf(b2, sizeof(b2), "POST /api/install HTTP/1.1\r\nHost: 10.0.0.86\r\nX-Pad: aaaa");
        g_out_len = 0; g_out[0] = 0; heap = NULL;
        body = post_body_read(SOCK, b2, n2, (int)sizeof(b2), &heap);
        ck(!body && strstr(g_out, "431") && strstr(g_out, "\"error\":\"header_incomplete\""),
           "a header that never ends: 431 header_incomplete, never handed on");
        free(heap);
        char b3[8192];
        int n3 = snprintf(b3, sizeof(b3), "POST /api/install HTTP/1.1\r\nHost: 10.0.0.86\r\nContent-Length: 50\r\n\r\nonly-a-bit");
        g_out_len = 0; g_out[0] = 0; heap = NULL;
        body = post_body_read(SOCK, b3, n3, (int)sizeof(b3), &heap);
        ck(!body && strstr(g_out, "408") && strstr(g_out, "\"error\":\"body_incomplete\""),
           "a body cut short by the deadline: 408 body_incomplete, never handed on");
        free(heap);
    }

    printf("== conn_serve, the real dispatch: HEAD, /pkgfile/, a check's header, a NUL, every method ==\n");
    serve("HEAD /api/fs/delete?path=/data/pkg-mutant-shop/x HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(strstr(g_out, "405 Method Not Allowed") && !g_route[0],
       "HEAD /api/fs/delete: 405, and no route is run (it used to delete)");
    serve("HEAD /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\nX-PMS-Request: 1\r\n\r\n");
    ck(strstr(g_out, "405 Method Not Allowed") && !g_route[0],
       "...a marked HEAD /api/fs/check: 405 (it used to cut an upload off)");
    serve("HEAD /index.html HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(strstr(g_out, "405") && !g_route[0], "...and HEAD on a static file: 405, as on the PS5");
    serve("HEAD /pkgfile/12 HTTP/1.1\r\nHost: 127.0.0.1:8710\r\n\r\n");
    ck(!strcmp(g_route, "pkgfile /pkgfile/12 head=1"), "HEAD /pkgfile/ is the package stream's, and served");
    serve("GET /pkgfile/12 HTTP/1.1\r\nHost: 127.0.0.1:8710\r\n\r\n");
    ck(!strcmp(g_route, "pkgfile /pkgfile/12 head=0"),
       "the console's download service (no Origin, no Referer) is served");
    serve("GET /pkgfile/12 HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: http://evil.example\r\n\r\n");
    ck(strstr(g_out, "403 Forbidden") && !g_route[0],
       "a page with a public name: 403 for /pkgfile/ - the gate stands in front of it now, as on the PS5");
    serve("GET /pkgfile/12 HTTP/1.1\r\nHost: 10.0.0.86\r\nOrigin: null\r\nSec-Fetch-Site: cross-site\r\n\r\n");
    ck(strstr(g_out, "403 Forbidden") && !g_route[0], "...and a sandboxed frame that says it is cross-site");
    serve("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\nX-PMS-Request: 1\r\n");
    ck(strstr(g_out, "431 Request Header Fields Too Large") && strstr(g_out, "\"error\":\"header_incomplete\"") &&
       !g_route[0], "a check whose header never ended: 431 header_incomplete, and the check is never run");
    serve("GET /api/fs/check?path=/data/x&size=1 HTTP/1.1\r\nHost: 10.0.0.86\r\nX-PMS-Request: 1\r\n\r\n");
    ck(!strcmp(g_route, "get /api/fs/check?path=/data/x&size=1"), "...the same check, whole: run");
    serve("GET /api/health HTTP/1.1\r\nHost: 10.0.0.86\r\nX-Pad: a");
    ck(!strcmp(g_route, "get /api/health"),
       "any other GET whose header never ended is still served, as before (and as on the PS5)");
    {
        static const char N1[] = "GET /api/fs/read?path=/data/x HTTP/1.1\r\nX-A: b\0\r\nHost: evil.example\r\n\r\n";
        serve_n(N1, sizeof(N1) - 1);
        ck(strstr(g_out, "431") && strstr(g_out, "\"error\":\"header_incomplete\"") && !g_route[0],
           "a NUL in the header with a public Host after it: 431 - the Host gate never saw that line");
        static const char N2[] = "GET /index.html HTTP/1.1\r\nHost: 10.0.0.86\r\nX-A: \0\r\n\r\n";
        serve_n(N2, sizeof(N2) - 1);
        ck(strstr(g_out, "431") && !g_route[0], "...on a static file too");
        static const char N3[] = "POST /api/install HTTP/1.1\r\nHost: 10.0.0.86\r\nX-A: \0\r\nContent-Length: 2\r\n\r\nhi";
        serve_n(N3, sizeof(N3) - 1);
        ck(strstr(g_out, "431") && strstr(g_out, "\"error\":\"header_incomplete\"") && !g_route[0],
           "...and on a POST, whose body never reaches a handler");
        static const char N4[] = "POST /api/install HTTP/1.1\r\nHost: 10.0.0.86\r\nContent-Length: 3\r\n\r\na\0b";
        serve_n(N4, sizeof(N4) - 1);
        ck(!strncmp(g_route, "post /api/install", 17), "a NUL in a BODY is only bytes: the POST is handed on");
    }
    serve("POST /api/install HTTP/1.1\r\nHost: 10.0.0.86\r\nContent-Length: 2\r\n\r\nhi");
    ck(!strcmp(g_route, "post /api/install body=hi"), "a whole POST reaches its handler with its body");
    serve("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\nContent-Length: 1\r\n\r\nx");
    ck(!strcmp(g_route, "write /api/fs/write?path=/data/x"), "the upload is handed to fs_write_route, after the gate");
    serve("POST /api/fs/write?path=/data/x HTTP/1.1\r\nHost: evil.example\r\nContent-Length: 1\r\n\r\nx");
    ck(strstr(g_out, "host_not_allowed") && !g_route[0], "...and never before it");
    serve("OPTIONS /api/fs/write?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86:8710\r\nOrigin: http://10.0.0.20:8710\r\n"
          "Access-Control-Request-Method: POST\r\nAccess-Control-Request-Headers: content-type, x-pms-request\r\n\r\n");
    ck(strstr(g_out, "204 No Content") &&
       strstr(g_out, "Access-Control-Allow-Origin: http://10.0.0.20:8710\r\nVary: Origin\r\n") &&
       strstr(g_out, "Access-Control-Allow-Headers: Content-Type, X-PMS-Request\r\n"),
       "a phone's pre-check: 204, its origin echoed with Vary, and the page's mark approved");
    serve("PUT /api/fs/stat?path=/data/x HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(strstr(g_out, "405 Method Not Allowed") && !g_route[0], "PUT: 405");
    serve("PUT /api/fs/stat?path=/data/x HTTP/1.1\r\nHost: evil.example\r\n\r\n");
    ck(strstr(g_out, "host_not_allowed") != NULL, "...and a PUT with a public Host meets the gate first (N1, any method)");

    printf("== the header read: ONE 10 s deadline, enforced on every read (the PS5's read_request_head) ==\n");
    g_feed_step = 1; g_read_cost = 3000;
    serve("GET /api/health HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    g_feed_step = 0; g_read_cost = 0;
    {
        char m[200];
        snprintf(m, sizeof(m), "a client trickling a byte every 3 s is read 4 times, not for 30 s (%d reads)",
                 g_reads);
        ck(g_reads == 4, m);
        int down = g_rcvto_n == 5;
        for (int i = 1; down && i < 4; i++) down = g_rcvto[i] < g_rcvto[i - 1];
        ck(down && g_rcvto[0] <= 10000 && g_rcvto[3] < 1000,
           "each read is given only what is left of the 10 s - the first one included");
        ck(g_rcvto_n == 5 && g_rcvto[4] == REQ_READ_TIMEOUT_S * 1000,
           "...and the connection's own 30 s is put back after");
    }
    serve("GET /api/health HTTP/1.1\r\nHost: 10.0.0.86\r\n\r\n");
    ck(g_reads == 1 && !strcmp(g_route, "get /api/health"), "a header that arrives whole is read once and served");

    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


def cstr(v):
    out = []
    for ch in v:
        if ch == "\r":
            out.append("\\r")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ch in ('"', "\\"):
            out.append("\\" + ch)
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def route_checks(src):
    """The lines that hand a request to the routes the upload and gate programs lift and run
    (fs_route, fs_check_route, fs_write_route, request_refused, req_target, post_dispatch) -
    handle_get and handle_post themselves cannot be lifted (conn_serve is, since 3.99.4, and runs in
    the gate program; these lines are kept as a second, cheaper witness)."""
    bad = []
    hg = src.split("static void handle_get(int fd, const char *rawpath, const char *req) {", 1)
    hgb = hg[1].split("\n}\n", 1)[0] if len(hg) == 2 else ""
    if 'if (!strncmp(path, "/api/fs/", 8)) { fs_route(fd, path, rawpath, req); return; }' not in hgb:
        bad.append("handle_get does not hand /api/fs/ to fs_route with its request text")
    ct = src.split("static void conn_serve(int fd) {", 1)
    ctb = ct[1].split("\nstatic void *conn_thread(", 1)[0] if len(ct) == 2 else ""
    if "if (request_refused(fd, buf, path, is_post, is_options)) return;" not in ctb:
        bad.append("conn_serve does not put the one gate (request_refused) in front of every route")
    if "if (req_target(buf, path, sizeof(path)) < 0) {" not in ctb:
        bad.append("conn_serve does not refuse a request target that does not fit (it would serve it as /)")
    gate_before_write = ctb.split("if (request_refused(", 1)
    if len(gate_before_write) != 2 or "fs_write_route(fd, path, buf, n);" not in gate_before_write[1]:
        bad.append("conn_serve does not gate BEFORE handing the upload to fs_write_route")
    if "fs_write_route(fd, path, buf, n);" not in ctb:
        bad.append("conn_serve does not hand POST /api/fs/write to fs_write_route")
    if len(gate_before_write) != 2 or "serve_pkgfile(fd, path, buf, is_head);" not in gate_before_write[1]:
        bad.append("conn_serve does not gate BEFORE serving /pkgfile/")
    hp = src.split("static void handle_post(int fd, const char *rawpath, const char *body) {", 1)
    hpb = hp[1].split("\n}\n", 1)[0] if len(hp) == 2 else ""
    hand = hpb.split('    if (!strncmp(path, "/api/fs/", 8)) {', 1)
    if len(hand) != 2 or "handle_get(fd, rawpath, NULL);" not in hand[1][:700]:
        bad.append("handle_post does not hand EVERY other /api/fs/ name to fs_route (POST /api/fs/writeX was 200 {})")
    if 'strncmp(path, "/api/fs/write", 13)' in hpb:
        bad.append("handle_post still lets /api/fs/write<anything> past its /api/fs/ hand-off")
    pd = src.split("static void post_dispatch(int fd, const char *path, const char *req, const char *body) {", 1)
    pdb = pd[1].split("\n}\n", 1)[0] if len(pd) == 2 else ""
    if ('if (!strncmp(path, "/api/fs/check", 13) && (path[13] == 0 || path[13] == \'?\'))' not in pdb
            or "fs_check_route(fd, path, req);" not in pdb or "handle_post(fd, path, body);" not in pdb):
        bad.append("post_dispatch does not answer a POST /api/fs/check itself, with its own request text")
    # /api/register-pc: the PS5's rules - the whole decoded address or nothing, a port of one to
    # five digits, and this console's own address learned from the connection first
    rp = hgb.split('    if (!strcmp(path, "/api/register-pc")) {', 1)
    rpb = rp[1].split("\n    }\n", 1)[0] if len(rp) == 2 else ""
    for needle, what in (
            ('fd_local_ip(fd, here, sizeof(here));', "learns this console's address from the connection"),
            ('pc_self_heard(here);', "remembers it before the rule is asked"),
            ('qparam_fit(rawpath, "port", port, sizeof(port));', "reads the port whole"),
            ('size_t pd = strspn(port, "0123456789");', "takes a port of digits only"),
            ('pn = (pd >= 1 && pd <= 5 && !port[pd]) ? atoi(port) : 0;', "takes one to five digits and nothing else"),
            # (4.0.4: a block now - the announcement's id is read once the PC is kept, test_moved_pc.py)
            ('if (qparam_fit(rawpath, "ip", ip, sizeof(ip)) == 1 && pn > 0) {\n            pc_register(ip, pn, name, ver);',
             "keeps only a whole address on a port it read")):
        if needle not in rpb:
            bad.append("/api/register-pc no longer %s (%s)" % (what, needle))
    if "qparam(rawpath, \"ip\"" in rpb or "atoi(port) : 8710" in rpb:
        bad.append("/api/register-pc reads the address or the port the old way (cut at 23 bytes, atoi)")
    # engine/fetch and the install routes live inside handle_get: their values are read whole
    for needle, n, what in (
            ('int dest_fit = qparam_fit(rawpath, "dest", dest, sizeof(dest));', 1, "engine/fetch dest="),
            ('int name_fit = qparam_fit(rawpath, "name", name, sizeof(name));', 1, "engine/fetch name="),
            ('int root_fit = qparam_fit(rawpath, "root", aroot, sizeof(aroot));', 1, "engine/fetch root="),
            ('int data_fit = qparam_fit(rawpath, "data", adata, sizeof(adata));', 1, "engine/fetch data="),
            ('int lp_fit = qparam_fit(rawpath, "path", lp, sizeof(lp));', 2, "install-direct/install-local path=")):
        if hgb.count(needle) != n:
            bad.append("handle_get reads %s without qparam_fit - a value cut short is another file" % what)
    # 3.99.5: the api:2 routes inside handle_get / handle_post / post_dispatch, which the api:2
    # program runs as functions of their own
    for needle, what in (
            ('if (!strcmp(path, "/api/payloads")) { p4_payloads_route(fd, rawpath); return; }',
             "handle_get hands /api/payloads to p4_payloads_route"),
            ('if (!strcmp(path, "/api/download/status")) { p4_dlstatus_route(fd); return; }',
             "handle_get hands /api/download/status to p4_dlstatus_route"),
            ('p4_queue_route(fd);', "handle_get hands /api/queue to p4_queue_route"),
            ('p4_companion_route(fd, PC_STALE_MS);', "handle_get hands /api/companion to p4_companion_route"),
            ('"\\"payload_api\\":2,\\"payloads_sig\\":\\"%s\\",\\"receiving\\":%d,"', "/api/health says payload_api:2, its payloads_sig and how many files are arriving"),
            ('p4_payloads_sig(psig);', "...computed by p4_payloads_sig"),
            # 4.0.2: the firmware, as the PS5's /api/health says it - "13.52", or "unknown" when the kernel will not say
            ('"\\"console_id\\":\\"%s\\",\\"fw\\":\\"%s\\","', "/api/health says the firmware this PS4 is on (\"fw\", 4.0.2)"),
            ('if (!pms_fw_str(p4_fw(), fwh, sizeof(fwh))[0]) snprintf(fwh, sizeof(fwh), "unknown");',
             "...\"unknown\" when the kernel will not say, as the PS5 says it"),
            ('rt_now, console_id(), fwh, csig, psig,', "...its value handed to the format right after the console id"),
            ('int named = asked && pms_num_parse(jb, strlen(jb), &wantj) && wantj > 0;',
             "/api/download/cancel reads ?job= as a number or names no job"),
            ('int match = !asked || (named && wantj == cur);',
             "...and cancels only the current job when one is named"),
            ('p4_load_send(fd, full, wstem, pick, ptag);', "Run of a downloaded copy goes through the B4 guard"),
            ('p4_load_send(fd, full, wstem, e->filename, NULL);', "Run of a bundled copy goes through the B4 guard"),
            ('send_json(fd, "{\\"ok\\":true,\\"already_running\\":true,\\"ran\\":\\"\\"}");',
             "Run answers already_running for a running payload"),
            ('if (p4_load_running(wstem, qport)) {',
             "...decided by p4_load_running, which the api:2 program runs"),
            ('p4_dismiss_ended_job();',
             "Clear finished clears a finished download's row too (p4_dismiss_ended_job, which the api:2 program runs)"),
            ):
        if hgb.count(needle) != 1:
            bad.append("%s (missing from handle_get)" % what)
    # 4.0.2: THE FIRMWARE'S OWN SOURCE, which the api:2 program cannot lift (it defines both itself): pms_fw.h included,
    # P4_FW_SAID defined right after it - not under any #if, so /api/payloads carries fw and caps in the shipped build -
    # and p4_fw() reading the payload SDK's kernel_get_fw_version once, through pms_fw_from_bcd
    i_fw = src.find('#include "../../shared/pms_fw.h"\n#define P4_FW_SAID 1\n')
    i_route = src.find("static void p4_payloads_route(")
    i_if = src.rfind("\n#if", 0, i_fw) if i_fw >= 0 else -1
    i_end = src.rfind("\n#endif", 0, i_fw) if i_fw >= 0 else -1
    if i_fw < 0 or i_route < 0 or i_fw > i_route or i_if > i_end:
        bad.append("server_ps4.c does not include pms_fw.h and define P4_FW_SAID right after it, outside any #if and "
                   "before p4_payloads_route (4.0.2: its answers would say no firmware)")
    p4f = src.split("static int p4_fw(void) {", 1)
    p4fb = p4f[1].split("\n}\n", 1)[0] if len(p4f) == 2 else ""
    if "if (fw == -2) fw = pms_fw_from_bcd(kernel_get_fw_version());" not in p4fb:
        bad.append("p4_fw() does not read the kernel's firmware word once through pms_fw_from_bcd (4.0.2)")
    # 4.0.0 (CONTRACT E5): Run's two PB_DIR scans take what p4_pb_listed takes - an .elf or a .bin. The
    # block itself is lifted verbatim into the api:2 program (load_route_fn), which runs it.
    lr = hgb.split('    if (!strcmp(path, "/api/payloads/load")) {', 1)
    lrb = lr[1].split('    if (!strcmp(path, "/api/tile/status")) {', 1)[0] if len(lr) == 2 else ""
    if lrb.count('if (!p4_pb_listed(pe->d_name)) continue;') != 2:
        bad.append("/api/payloads/load's two PB_DIR scans do not both take a .bin (E5, p4_pb_listed)")
    # 4.0.0 (CONTRACT A9/B4): shared/pms_ftype.h is included BEFORE cheat_core.h - that file is the PS5's
    # cheat_sniff copied verbatim, and once the PS5's asks pms_is_cheat_json the copy asks it too
    inc_ft = src.find('#include "../../shared/pms_ftype.h"')
    inc_cc = src.find('#include "cheat_core.h"')
    if inc_ft < 0 or inc_cc < 0 or inc_ft > inc_cc:
        bad.append("shared/pms_ftype.h is not included before cheat_core.h (its cheat_sniff will ask "
                   "pms_is_cheat_json)")
    # ...and the rescan answer says how many files were left because they are not cheat files (B4): the
    # shared intake's own count, started afresh right before this press's intake and read right after
    # it - the PS5's sequence (the cheats program below runs that sequence over the lifted intake)
    # 4.0.0: the three steps live in p4_cheat_rescan, under g_cheat_intake_lock - the cheats
    # program runs that function itself, a boot intake racing it included - and the route answers its count
    rs = hgb.split('if (!strcmp(path, "/api/cheat/rescan") || !strcmp(path, "/api/cheats/rescan")) {', 1)
    rsb = rs[1].split("\n    }\n", 1)[0] if len(rs) == 2 else ""
    seq = ("        int not_cheat = 0;\n"
           "        int filed = p4_cheat_rescan(&not_cheat);\n")
    if seq not in rsb or '\\"not_cheat\\":%d' not in rsb or "filed, not_cheat, CHEAT_INBOX_DIR);" not in rsb:
        bad.append("/api/cheat/rescan does not answer not_cheat - the intake's count started before this "
                   "intake and read after it (B4)")
    # ...AND NO INTAKE OUTSIDE THE LOCK: the boot's goes through p4_cheat_intake_boot, and cheat_intake_all
    # is called by those two functions alone (a third caller would count into a rescan's answer again)
    sus = src.split("static void *startup_extras(", 1)
    sub = sus[1].split("\n}\n", 1)[0] if len(sus) == 2 else ""
    callers = re.findall(r"\bcheat_intake_all\(\)", src)
    if "int filed = p4_cheat_intake_boot();" not in sub or len(callers) != 2:
        bad.append("an intake runs outside g_cheat_intake_lock - the boot's is not p4_cheat_intake_boot, or "
                   "cheat_intake_all has another caller (%d calls)" % len(callers))
    # E5 (4.0.0): the download job's name and its GoldHEN copy land through p4_file_as, the
    # catalogue's file_as (the api:2 program runs p4_file_as and the job with the names it gives)
    fr = hgb.split('    if (!strcmp(path, "/api/engine/fetch")) {', 1)
    frb = fr[1].split('    if (!strcmp(path, "/api/payloads/load")) {', 1)[0] if len(fr) == 2 else ""
    if ("        p4_file_as(name, name, sizeof(name));\n" not in frb or
            "p4_file_as(pmq, g_dlj.pm_file, sizeof(g_dlj.pm_file));" not in frb or
            frb.find("p4_file_as(name, name, sizeof(name));") > frb.find("snprintf(g_dlj.name, sizeof(g_dlj.name), \"%s\", name);")):
        bad.append("engine/fetch does not land its name and its GoldHEN copy under the catalogue's file_as "
                   "(p4_file_as) before the job is given them (E5)")
    if ("                if (!((*c >= 'a' && *c <= 'z') || (*c >= 'A' && *c <= 'Z') || (*c >= '0' && *c <= '9') ||\n"
            "                      *c == '.' || *c == '_' || *c == '-')) { ok_item = 0; break; }") not in hgb:
        bad.append("engine/fetch takes a catalogue id in any case (a homebrew's id is its title id)")
    pr = src.split("static void p4_persist_recover(void) {", 1)
    prb = pr[1].split("\n}\n", 1)[0] if len(pr) == 2 else ""
    held = prb.split("pthread_mutex_lock(&g_persist_lock);", 1)[-1].split("pthread_mutex_unlock(&g_persist_lock);", 1)[0]
    rd = src.split("static int p4_recover_dir(", 1)
    rdb = rd[1].split("\n}\n", 1)[0] if len(rd) == 2 else "ilog("
    if not prb or "ilog(" in held or "ilog(" in rdb:
        bad.append("p4_persist_recover logs nothing while it holds g_persist_lock (G5.6)")
    qv = hpb.split('if (!strncmp(path, "/api/queue/", 11) && strstr(path, "/cancel")) {', 1)
    if "int kind = p4_queue_row_of(path, &dln);" not in qv[0] or "if (kind < 0) {" not in qv[0]:
        bad.append("handle_post does not name a queue verb's row (p4_queue_row_of) before the install slot's bodies")
    if (pdb.count("if (!pms_request_marked(req)) {") != 1 or
            "p4_apply_route(fd, path, pms_request_marked(req))" not in pdb):
        bad.append("post_dispatch does not hold the api:2 write routes to X-PMS-Request")
    # 4.0.0 (CONTRACT D2, R14): replace_other is honoured only on a marked POST - so POST
    # /api/payloads/place is answered where the request's header is, and no GET route reads the parameter
    if "payloads_place(fd, path, pms_request_marked(req));" not in pdb:
        bad.append("post_dispatch does not hand POST /api/payloads/place its X-PMS-Request (replace_other, R14)")
    if "payloads_place(" in hpb or "payloads_place(" in hgb:
        bad.append("handle_post or handle_get still reaches payloads_place without the request's mark")
    if "replace_other" in hgb:
        bad.append("a GET route reads replace_other - it is a marked POST's parameter only (R14)")
    rcs = src.split("static int route_changes_state(", 1)
    if len(rcs) != 2 or "/api/fs/check" in rcs[1].split("\n}\n", 1)[0]:
        bad.append("/api/fs/check is read-only and must not be in route_changes_state")
    rcb = rcs[1].split("\n}\n", 1)[0] if len(rcs) == 2 else ""
    for r in ("/api/download/cancel", "/api/payloads/apply", "/api/payloads/record", "/api/payloads/taken",
              "/api/payloads/step"):
        if '"%s"' % r not in rcb:
            bad.append("%s is not in route_changes_state" % r)
    return bad


# REWRITTEN 4.0.0: the hashing loop moved into fp_hash_scan_fd; the check reads fp_hash_scan_fd and also requires fp_hash_scan to hand on give_way - the rule unchanged and stricter (CONTRACT J row)
def worker_checks(src):
    """CONTRACT A4 as amended for the PS4 (2026-10-25): the sha worker sets no thread priority - which way
    this kernel's priority numbers run is unmeasured, and a guess the wrong way round would put the
    hashing above every connection thread - and gives way for 1 ms after every 64 KB chunk instead. Its
    own 256 KB stack stays (G5.3). The bodies are read from the source; the worker itself runs in the
    api:2 program."""
    def body(sig):
        p = src.split(sig, 1)
        return p[1].split("\n}\n", 1)[0] if len(p) == 2 else ""
    fsw = body("static void fp_start_worker(void) {")
    fw = body("static void *fp_worker(void *arg) {")
    # The hashing loop is fp_hash_scan_fd's - the self-swap scans the file it
    # holds open - and fp_hash_scan opens the path and hands it on, give_way and all. The 1 ms is read
    # where the loop is; that the worker's call reaches it with give_way is read from both bodies.
    fh = body("static int fp_hash_scan_fd(")
    fo = body("static int fp_hash_scan(")
    if not (fsw and fw and fh and fo):
        return ["cannot find fp_start_worker, fp_worker, fp_hash_scan_fd or fp_hash_scan in server_ps4.c - renamed?"]
    bad = []
    if "fp_hash_scan_fd(fd, win, scan, give_way, hex, ver, vsz, found)" not in fo:
        bad.append("fp_hash_scan no longer hands its give_way to fp_hash_scan_fd, the loop that gives way (A4)")
    for name, b in (("fp_start_worker", fsw), ("fp_worker", fw), ("fp_hash_scan_fd", fh), ("fp_hash_scan", fo)):
        hit = [w for w in ("schedparam", "sched_get_priority", "setpriority", "setprio", "inheritsched")
               if w in b.lower()]
        if hit:
            bad.append("the sha worker sets a thread priority (%s in %s) - A4 as amended for the PS4 says it "
                       "sets none" % (", ".join(hit), name))
    if "pthread_attr_setstacksize(&a, 256 * 1024);" not in fsw:
        bad.append("the sha worker no longer starts on a 256 KB stack of its own (G5.3)")
    if "fp_hash_scan(path, win, ours, 1, hex, ver, sizeof(ver), &found)" not in fw:
        bad.append("the sha worker no longer gives way between chunks (fp_hash_scan's give_way, A4)")
    if "if (give_way) usleep(1000);" not in fh:
        bad.append("fp_hash_scan_fd no longer gives way for 1 ms after a chunk (A4)")
    return bad


def ps5_job_keys(ps5):
    """The keys of the PS5's A1 `job`, in the order its server.c writes them. The PS4 must send the same
    object, so the list is read out of that file and never copied here: a hard-coded copy went on
    agreeing with the PS4 after the PS5 had added `n` and `err` (3.99.5's last gate). None when the
    emitter cannot be found."""
    start = 'pl_putf(&o, "{\\"id\\":%d,", job->id);'
    if ps5.count(start) != 1:
        return None
    i = ps5.find(start)
    j = ps5.find('pl_put(&o, "}");', i)
    if j < 0:
        return None
    block = re.sub(r"/\*.*?\*/", "", ps5[i:j], flags=re.S)
    return [a or b for a, b in re.findall(r'\\"(\w+)\\":|pl_kv_str\(&o,\s*"(\w+)"', block)]


def ps5_backstop_checks(ps5):
    """THE OTHER HALF OF ONE WORD (4.0.0, D2 backstop, F8/VC-8). When the choke point refuses AFTER the
    download, the PS4 job ends `downloaded` with why slot-other-project / slot-unproven - the api2 program
    pins that by running it. This pins the PS5's dl_worker to the same words, read out of its server.c:
    its outcome starts as "downloaded", only a stage that landed changes it, and the family refusal's word
    goes into `why`. A list of what is wrong; empty when both consoles say one thing."""
    a = ps5.find("char fam_why[")
    b = ps5.find("g_job.ended = (long long)time(NULL);", a + 1) if a >= 0 else -1
    if a < 0 or b < 0:
        return ["cannot find the PS5's download backstop (fam_why .. g_job.ended) in server.c - moved? Both "
                "consoles must end it `downloaded` with why slot-*"]
    blk = re.sub(r"/\*.*?\*/", "", ps5[a:b], flags=re.S)
    bad = []
    if not re.search(r'snprintf\(fam_why,[^;]*"slot-unproven"\s*:\s*"slot-other-project"\)', blk):
        bad.append("the PS5's backstop no longer names its refusal slot-unproven / slot-other-project")
    if not re.search(r'char outcome\[\d+\] = "downloaded"', blk):
        bad.append('the PS5\'s backstop job does not start from outcome "downloaded"')
    if not re.search(r'if \(fam_why\[0\]\)\s*snprintf\(why, sizeof\(why\), "%s", fam_why\);', blk):
        bad.append("the PS5's backstop does not put the refusal's word in `why`")
    for m in re.finditer(r'snprintf\(outcome, sizeof\(outcome\), "(\w*)"\)', blk):
        if m.group(1) not in ("staged", "running"):
            bad.append('the PS5\'s job outcome becomes "%s" there - the backstop ends "downloaded"' % m.group(1))
    if 'snprintf(g_job.outcome, sizeof(g_job.outcome), "%s", outcome);' not in blk or \
            'snprintf(g_job.why, sizeof(g_job.why), "%s", why);' not in blk:
        bad.append("the PS5's job no longer takes its outcome and why from the backstop's words")
    return bad


API2_PRELUDE = r"""/* GENERATED by tools/test_ps4_send_guards.py - the api:2 program. Everything after this prelude is
   lifted verbatim from ps4-app/onconsole/server_ps4.c, github_lane.h and cheat_core.h; the console's
   file system is a temporary folder (every absolute path is moved under PMS_ROOT), its ports, its
   loader and its clock are stand-ins the checks below set. Nothing is sent anywhere. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <errno.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <pthread.h>
#include <sched.h>
#include <dirent.h>
#include <utime.h>
#include <sys/types.h>
#include <sys/stat.h>
#if defined(_WIN32) || defined(__MINGW32__)
#include <direct.h>
__attribute__((constructor)) static void pms_force_binary(void) { _fmode = O_BINARY; }
static int pms_os_mkdir(const char *p) { return _mkdir(p); }
#else
static int pms_os_mkdir(const char *p) { return mkdir(p, 0777); }
#endif
#include "pms_keep.h"
/* 4.0.2: THE FIRMWARE THIS PS4 SAYS. server_ps4.c's own P4_FW_SAID and p4_fw() sit beside its includes, which are
   not lifted - route_checks reads them there; here the answers that carry it are run, on a PS4 that is on 13.52. */
#include "pms_fw.h"
#define P4_FW_SAID 1
static int g_p4_fw = 1352;
static __attribute__((unused)) int p4_fw(void) { return g_p4_fw; }
/* 4.0.0 (CONTRACT B4/E5): the ELF gate (pms_elf_kind) the publish and Run now ask. The header needs
   pread (a stand-in where the C library has none) and json_str_after (lifted from cheat_core.h). */
@PREAD_SHIM@
#include "pms_ftype.h"
/* A PAYLOAD'S FIRST 20 BYTES: 64-bit, little-endian, ET_EXEC, x86-64 - every fake payload below starts
   with them, so the gate takes it (tools/test_ps4_send_guards.py's P4E_PY is the same bytes). */
#define P4E "\x7f" "ELF" "\x02" "\x01" "\x01" "\0\0\0\0\0\0\0\0\0" "\x02" "\0" "\x3e" "\0"
#define P4E_LEN 20

#define PMS_ROOT "@ROOT@"
#define PMS_OUT  "@OUT@"
#define SOCK 1000
#define P4_ST_MNS(st) 0LL            /* a PC's struct stat may have no st_mtim */
#define SHOP_DATA_DIR  "/data/pkg-mutant-shop"
#define TAKEN_DIR      "/data/pkg-mutant-shop/taken"
#define PB_DIR         "/data/pkg-mutant-shop/payloads"
#define HB_DIR         "/data/pkg-mutant-shop/homebrews"
#define GH_PAYLOAD_DIR "/data/payloads"
#define SHOP_VERSION   "3.99.5"
#define P4_PAYLOAD_MAX (64LL << 20)
#define PKG_MAGIC_PS4 0x7F434E54u
#define PKG_ENTRY_PARAM_SFO 0x1000u
#ifndef CLOCK_MONOTONIC
#define CLOCK_MONOTONIC 1
#endif

static volatile int g_quit;
static char g_log[1 << 18];
static size_t g_log_n;
static pthread_mutex_t g_log_lock = PTHREAD_MUTEX_INITIALIZER;
static void ilog(const char *fmt, ...) {
    va_list ap;
    pthread_mutex_lock(&g_log_lock);
    va_start(ap, fmt);
    if (g_log_n < sizeof(g_log) - 512) {
        int k = vsnprintf(g_log + g_log_n, sizeof(g_log) - g_log_n - 2, fmt, ap);
        if (k > 0) { g_log_n += (size_t)k; g_log[g_log_n++] = '\n'; g_log[g_log_n] = 0; }
    }
    va_end(ap);
    pthread_mutex_unlock(&g_log_lock);
}
static void notifyf(const char *fmt, ...) { (void)fmt; }

/* THE CLOCKS: the console's monotonic ms and uptime, and the boot mark, all set by the checks. */
static long long g_ms = 1000000;
static long long now_ms(void) { return g_ms; }
static long long g_up = 5000;
static long long g_boot;
static long long tls_boot_mark(void) { return g_boot; }
static int pms_clock(struct timespec *ts) { ts->tv_sec = (time_t)g_up; ts->tv_nsec = 0; return 0; }
#define clock_gettime(c, ts) pms_clock(ts)

/* SOCK: every answer a route writes lands in g_out */
static char  *g_out;
static size_t g_out_n, g_out_cap;
static ssize_t pms_write(int fd, const void *b, size_t n) {
    if (fd != SOCK) return write(fd, b, n);
    if (g_out_n + n + 1 > g_out_cap) {
        size_t c = g_out_cap ? g_out_cap : 65536;
        while (c < g_out_n + n + 1) c *= 2;
        char *p = (char *)realloc(g_out, c);
        if (!p) return -1;
        g_out = p;
        g_out_cap = c;
    }
    memcpy(g_out + g_out_n, b, n);
    g_out_n += n;
    g_out[g_out_n] = 0;
    return (ssize_t)n;
}
/* every absolute console path lives under the test folder */
static const char *rp(const char *p, char *buf, size_t sz) {
    if (p && p[0] == '/') { snprintf(buf, sz, "%s%s", PMS_ROOT, p); return buf; }
    return p;
}
@HELD_SWAP@
static int pms_open(const char *p, int fl, ...) {
    char b[1400]; int mode = 0;
    if (fl & O_CREAT) { va_list ap; va_start(ap, fl); mode = va_arg(ap, int); va_end(ap); }
    if (g_held_watch && p && !strcmp(p, g_held_watch) && !(fl & (O_WRONLY | O_RDWR | O_CREAT)))
        return held_open(rp(p, b, sizeof(b)));          /* the held open (HELD_SWAP) */
    return open(rp(p, b, sizeof(b)), fl, mode);
}
static int pms_stat(const char *p, struct stat *st) { char b[1400]; return stat(rp(p, b, sizeof(b)), st); }
static int pms_unlink(const char *p) { char b[1400]; return unlink(rp(p, b, sizeof(b))); }
static int pms_rename(const char *a, const char *z) {
    char b1[1400], b2[1400];
    return rename(rp(a, b1, sizeof(b1)), rp(z, b2, sizeof(b2)));
}
static int pms_mkdir(const char *p) { char b[1400]; return pms_os_mkdir(rp(p, b, sizeof(b))); }
/* A HOOK ON ONE FOLDER (4.0.0), run once the next time the lifted code opens the folder a check
   names: Run checks its copy, then looks for GoldHEN's (gh_primary_name opens /data/payloads), then
   sends - so a delivery that replaces the copy between the check and the send lands there */
static const char *g_opendir_watch;
static void (*g_opendir_hook)(void);
static DIR *pms_opendir(const char *p) {
    char b[1400];
    if (g_opendir_watch && p && !strcmp(p, g_opendir_watch)) {
        void (*h)(void) = g_opendir_hook;
        g_opendir_hook = NULL;
        g_opendir_watch = NULL;
        if (h) h();
    }
    return opendir(rp(p, b, sizeof(b)));
}
#define write(f, b, n)  pms_write(f, b, n)
#define open(...)       pms_open(__VA_ARGS__)
#define stat(p, s)      pms_stat(p, s)
#define unlink(p)       pms_unlink(p)
#define rename(a, b)    pms_rename(a, b)
#define mkdir(p, m)     pms_mkdir(p)
#define opendir(p)      pms_opendir(p)
#define CORS_LINE_MAX 264
static void cors_line(int fd, char *out, size_t osz) { (void)fd; (void)osz; out[0] = 0; }

/* THE CONSOLE'S PORTS AND ITS LOADER, as the checks set them. 9090 must never be dialled. */
static int g_open[16], g_nopen, g_udp[16], g_nudp, g_9090, g_dials;
static int p4_port_open(int port) {
    g_dials++;
    if (port == 9090) { g_9090++; return 0; }
    for (int i = 0; i < g_nopen; i++) if (g_open[i] == port) return 1;
    return 0;
}
static int udp_port_taken(int port) {
    for (int i = 0; i < g_nudp; i++) if (g_udp[i] == port) return 1;
    return 0;
}
static int g_gh_calls, g_gh_fail;
static char g_gh_last[800];
/* 4.0.0: Run hands the loader the file it OPENED and checked (p4_send_checked), not a name -
   the stand-in reads back what that open file holds: the bytes that would have gone to the loader.
   like the real one (the loader program runs that) it hands back the sha256 of every byte
   it read, only when it answers "sent" - the sha Run's ran record must name. Defined in API2_MAIN,
   after the lifted sha256; declared here, before the lifted p4_send_checked that calls it.
   g_gh_sha is the sha of every byte it read, whatever it answers or was asked
   for - what the loader took, for the checks to compare a ran record with; g_gh_mid_hook runs once
   after its first read, while the rest of the file is still to be read (a write INTO the file then). */
static char g_gh_bytes[256];
static long g_gh_nbytes;
static char g_gh_sha[72];
static void (*g_gh_mid_hook)(void);
static int gh_send_payload_fd(int in, const char *path, char *why, size_t wsz, char *sent_sha);
/* BY NAME, as the self-swap once sent: the name opened at the send and that
   handed over - whatever is at the name THEN. The console has no such send any more; this is here so
   a copy of server_ps4.c that sends by name again (a perturbation) runs, and is caught. */
__attribute__((unused)) static int gh_send_payload(const char *path, char *why, size_t wsz) {
    return gh_send_payload_fd(open(path, O_RDONLY), path, why, wsz, NULL);
}
/* 1 when the bytes the loader was handed hold `s` (they start with a binary header) */
static int gh_sent_has(const char *s) {
    size_t n = strlen(s);
    for (long i = 0; i + (long)n <= g_gh_nbytes; i++) if (!memcmp(g_gh_bytes + i, s, n)) return 1;
    return 0;
}
static char g_title[16];
static void running_title_id(char *out, size_t n) { snprintf(out, n, "%s", g_title); }
static void job_refresh(void) {}
static pthread_mutex_t g_job_lock = PTHREAD_MUTEX_INITIALIZER;
static struct { int held, active; char state[24], name[160], tid[16], msg[300]; long long done, total; } g_job;
static int job_running(void) {
    return g_job.active && strcmp(g_job.state, "installed") && strcmp(g_job.state, "error");
}
static const char *console_id(void) { return "0123456789abcdef"; }
static volatile int g_tls_state;
static int g_ks_made;
static const char *APP_ROOTS[] = { "/user/app", "/mnt/usb1/user/app", NULL };
static const char *HB_ROOTS[] = { HB_DIR, "/mnt/usb0", NULL };
static void dl_drop_same_stem(const char *p) { (void)p; }
/* /api/engine/fetch asks its folder's drive for room (no check here names a size, so it never does) */
struct pms_statvfs { unsigned long long f_bavail, f_frsize; };
__attribute__((unused)) static int pms_statvfs(const char *p, struct pms_statvfs *v) { (void)p; (void)v; return -1; }
#define statvfs pms_statvfs
/* THE CONSOLE'S OWN ADDRESS, ITS TITLE COUNT AND ITS FTP, as /api/network and /api/sources read them */
static char g_lan_ip[24] = "10.0.0.123";
static const char *lan_ip_str(void) { return g_lan_ip; }
static int g_ntitles = 3;
static int installed_title_count(void) { return g_ntitles; }
static int ftp_live_port(void) { return 2121; }
#ifndef PORT
#define PORT 8710
#endif
/* A HOOK THE CHECKS SET, run once while a download or an unpack is still under way: A1 is read in
   the middle of a job, not only at its end */
static void (*g_dl_hook)(void), (*g_ar_hook)(void);
static void run_hook(void (**h)(void)) { void (*f)(void) = *h; *h = NULL; if (f) f(); }
/* A HOOK ON ONE LOCK (4.0.0, O1), run once the next time the lock a check names is let go: Run's
   project check lets go of g_stage_lock before the stage takes it again, and a check changes
   GoldHEN's copy in between - the race, single-threaded. Every lifted unlock comes through here. */
static pthread_mutex_t *g_unlock_watch;
static void (*g_unlock_hook)(void);
static int pms_mutex_unlock(pthread_mutex_t *m) {
    int r = pthread_mutex_unlock(m);
    if (m && m == g_unlock_watch) run_hook(&g_unlock_hook);
    return r;
}
#define pthread_mutex_unlock(m) pms_mutex_unlock(m)

/* THE DOWNLOAD: test:<console path> is copied, nothing else is fetched. 4.0.0: a
   release url as a catalogue names one (https://github.com/...) is "downloaded" from the console path
   a check puts in g_dl_as, once - so the job's own reading of that url is what is tested */
static const char *g_dl_as;
static int https_download(const char *url, const char *dest, char *err, size_t errsz) {
    /* cancel: - the owner's X arrived while it ran (github_lane.h answers -2 for a cancel) */
    if (!strncmp(url, "cancel:", 7)) { (void)dest; snprintf(err, errsz, "canceled"); return -2; }
    /* fail:<words> - the transport gave up and said <words> */
    if (!strncmp(url, "fail:", 5)) { snprintf(err, errsz, "%s", url + 5); return -1; }
    const char *from = url + 5;
    if (strncmp(url, "test:", 5)) {
        if (!g_dl_as) { snprintf(err, errsz, "not a test url"); return -1; }
        from = g_dl_as;
        g_dl_as = NULL;
    }
    run_hook(&g_dl_hook);
    int in = open(from, O_RDONLY);
    if (in < 0) { snprintf(err, errsz, "no such test file"); return -1; }
    int of = open(dest, O_WRONLY | O_CREAT | O_TRUNC, 0666);
    if (of < 0) { close(in); snprintf(err, errsz, "cannot write"); return -1; }
    char b[4096];
    ssize_t r;
    while ((r = read(in, b, sizeof(b))) > 0) write(of, b, (size_t)r);
    close(in);
    close(of);
    return 0;
}
/* AN ARCHIVE THAT HOLDS ONE PACKAGE: "extracted" as <its folder>/inner.pkg */
typedef struct { int ok; char kind[8]; char tid[20]; char placed[1200]; char pkg[1200]; char why[260];
                 long long files, bytes; } arinst_t;
static int archive_install(const char *zip, const char *root, const char *want_tid, const char *data,
                           arinst_t *out, void (*prog)(long long, long long)) {
    (void)root; (void)want_tid; (void)data; (void)prog;
    run_hook(&g_ar_hook);
    memset(out, 0, sizeof(*out));
    char dir[700];
    snprintf(dir, sizeof(dir), "%s", zip);
    char *sl = strrchr(dir, '/');
    if (sl) *sl = 0;
    snprintf(out->pkg, sizeof(out->pkg), "%s/inner.pkg", dir);
    int f = open(out->pkg, O_WRONLY | O_CREAT | O_TRUNC, 0666);
    if (f < 0) return -1;
    write(f, "PKG", 3);
    close(f);
    out->ok = 1;
    out->files = 1;
    snprintf(out->kind, sizeof(out->kind), "pkg");
    return 0;
}

/* THE BUNDLE THIS "BUILD" CARRIES, and its generated tables (the shas are the bytes' own, put in by
   the test script). */
typedef struct { const char *name; const char *filename; int port; int autostart; int udp;
                 const unsigned char *data; const unsigned char *end; } p4pb_entry_t;
static const unsigned char tb_ftp[] = P4E " FTPSRV BUNDLED BUILD 1.16";
static const unsigned char tb_dns[] = P4E " NANODNS BUNDLED BUILD 0.4";
static const p4pb_entry_t PS4_PAYLOAD_BUNDLE[] = {
  { "ftpsrv",  "ftpsrv.elf",  2121, 0, 0, tb_ftp, tb_ftp + sizeof(tb_ftp) - 1 },
  { "nanodns", "nanodns.elf",   53, 0, 1, tb_dns, tb_dns + sizeof(tb_dns) - 1 },
};
#define PS4_PAYLOAD_BUNDLE_COUNT 2
/* 4.0.0 (D2): a bundled kfam (the test's own family, KNOWN_TABLES_400) for the boot keep - kept OUT of
   PS4_PAYLOAD_BUNDLE, so every other check still sees the two rows it was written for; the checks hand
   it to pb_keep_one themselves. Its bytes are KF_LITE, lite 1.11 by its sha. */
static const unsigned char tb_kf[] = P4E " kfam lite 1.11, known by its sha";
static const p4pb_entry_t KF_BUNDLE_ROW = { "kfam", "kfam.elf", 0, 0, 0, tb_kf, tb_kf + sizeof(tb_kf) - 1 };
static const struct { const char *file; const char *version; const char *sha256; } PAYLOAD_VERSIONS[] = {
  { "ftpsrv.elf", "1.16-ng-stable", "@SHA_FTP@" },
  { "nanodns.elf", "0.4", "@SHA_DNS@" },
  { "kfam.elf", "1.11", "@SHA_KF_LITE@" },
};
#define PAYLOAD_VERSIONS_COUNT 3
@KNOWN_TABLES@
static const struct { const char *stem; const char *proc; unsigned char jailbreak, helper, game_guard; char on_update; } PAYLOAD_POLICY[] = {
  { "ftpsrv", "", 0, 0, 0, 'r' }, { "nanodns", "", 0, 0, 1, 'r' },
  { "pkg-mutant-shop", "", 0, 0, 0, 's' }, { "ps4mount", "", 0, 0, 1, 'r' },
};
#define PAYLOAD_POLICY_COUNT 4
static void dl_taken_version(const char *dir, const char *name, char *out, size_t outsz);
static void p4_note_digest(const char *dir, const char *name, char *out, size_t outsz);
static void pkg_kept_facts(const char *path, const struct stat *st, char *tid, size_t tsz,
                           char *pv, size_t psz);
static int path_ext_is(const char *path, const char *ext);
"""

# THE GENERATED TABLES THE api:2 PROGRAM IS BUILT WITH (4.0.0, CONTRACT D2): tools/sync_payload_bins.py
# writes PAYLOAD_KNOWN with each sha's `from` and PAYLOAD_PROJECTS beside it. No PS4 stem is a family in
# 4.0.0, so the program brings a family of its own - kfam, published by Org/kfam-lite (marker
# "KFAM LITE") and by Org/kfam-ng (marker "Welcome To KFAM NG") - and two known kfam builds that carry
# no marker at all, so only their sha can name them. KNOWN_TABLES_3995 is the header shape before D2
# (no `from`, no PAYLOAD_PROJECTS): the same program must still compile against it, with no family.
KNOWN_TABLES_400 = r"""static const struct { const char *stem; const char *sha256; const char *version; const char *from; } PAYLOAD_KNOWN[] = {
  { "ftpsrv", "@SHA_FTP_OLD@", "1.15-ng-stable", "EchoStretch/ftpsrv" },
  { "ftpsrv", "@SHA_FTP@", "1.16-ng-stable", "EchoStretch/ftpsrv" },
  { "kfam", "@SHA_KF_LITE@", "1.11", "Org/kfam-lite" },
  { "kfam", "@SHA_KF_NG0@", "1.00", "Org/kfam-ng" },
  /* 4.0.0 (E5): a RAW PS4 payload the catalogue knows by its sha (RAW_KNOWN) - Run may start it */
  { "rawkn", "@SHA_RAW_KNOWN@", "1.0", "Org/rawkn" },
  /* 4.0.4: a name with no number in it - the shipped table calls ViceTuner's v1.11 file "latest" */
  { "vtune", "@SHA_VT@", "latest", "Org/vtune" },
  /* 4.0.4: names with a number, which a claim with none gives way to (the shipped table's v2.4.4 and
     nightly-2026-12-04), and a v1.2 an older claim gives way to as ever */
  { "vtune", "@SHA_VT244@", "v2.4.4", "Org/vtune" },
  { "nightlyx", "@SHA_N04@", "nightly-2026-12-04", "Org/nightlyx" },
  { "rvx", "@SHA_RV12@", "v1.2", "Org/rvx" },
};
#define PAYLOAD_KNOWN_COUNT 9
static const struct { const char *stem; const char *from; const char *marker; } PAYLOAD_PROJECTS[] = {
  { "kfam", "Org/kfam-lite", "KFAM LITE" },
  { "kfam", "Org/kfam-ng", "Welcome To KFAM NG" },
};
#define PAYLOAD_PROJECTS_COUNT ((int)(sizeof(PAYLOAD_PROJECTS)/sizeof(PAYLOAD_PROJECTS[0])))
/* 4.0.0 (E5): the catalogue's PS4 .bin payloads - rawcat (published by
   Org/rawcat, its releases named rawcat_v<version>_release_<date>.bin, landing as rawcat.bin) */
static const struct { const char *from; const char *asset; const char *file_as; } PAYLOAD_BINS[] = {
  { "Org/rawcat", "rawcat", "rawcat.bin" },
};
#define PAYLOAD_BINS_COUNT ((int)(sizeof(PAYLOAD_BINS)/sizeof(PAYLOAD_BINS[0])))"""
KNOWN_TABLES_3995 = r"""static const struct { const char *stem; const char *sha256; const char *version; } PAYLOAD_KNOWN[] = {
  { "ftpsrv", "@SHA_FTP_OLD@", "1.15-ng-stable" },
  { "ftpsrv", "@SHA_FTP@", "1.16-ng-stable" },
  { "rawkn", "@SHA_RAW_KNOWN@", "1.0" },
};
#define PAYLOAD_KNOWN_COUNT 3"""
# The kfam builds, byte for byte as API2_MAIN writes them (P4E "..." in C).
KF_BYTES = {"lite": P4E_PY + b" kfam lite 1.11, known by its sha",
            "ng0": P4E_PY + b" kfam ng 1.00, known by its sha"}
# 4.0.0 (E5): a raw PS4 payload (no ELF in it) whose sha PAYLOAD_KNOWN names - RAW_KNOWN in C.
RAW_KNOWN_PY = b"\xeb\x3e RAW KNOWN PAYLOAD 1.0"
# 4.0.4: the bytes PAYLOAD_KNOWN names "latest" (KNOWN_TABLES_400's vtune row) - only their sha256 is used.
VT_PY = P4E_PY + b" VTUNE v1.11, named latest by its project"
# 4.0.4: the bytes it names v2.4.4, nightly-2026-12-04 and v1.2 (the vtune, nightlyx and rvx rows) - sha256 only.
VT244_PY = P4E_PY + b" VTUNE v2.4.4"
N04_PY = P4E_PY + b" A NIGHTLY BUILD OF 2026-12-04"
RV12_PY = P4E_PY + b" A PAYLOAD'S RELEASE v1.2"

API2_MAIN = r"""
/* the loader's stand-in (declared in the prelude): the first bytes kept for the checks, every byte
   hashed with the lifted sha256, the sha handed back only when it answers "sent" */
static int gh_send_payload_fd(int in, const char *path, char *why, size_t wsz, char *sent_sha) {
    g_gh_calls++;
    snprintf(g_gh_last, sizeof(g_gh_last), "%s", path);
    memset(g_gh_bytes, 0, sizeof(g_gh_bytes));
    g_gh_sha[0] = 0;
    g_gh_nbytes = in >= 0 ? (long)read(in, g_gh_bytes, sizeof(g_gh_bytes) - 1) : -1;
    pms_sha256_t c;
    pms_sha256_init(&c);
    if (g_gh_nbytes > 0) pms_sha256_update(&c, g_gh_bytes, (size_t)g_gh_nbytes);
    if (in >= 0) {
        char b[4096];
        ssize_t r;
        run_hook(&g_gh_mid_hook);                        /* a write into the file now */
        while ((r = read(in, b, sizeof(b))) > 0) pms_sha256_update(&c, b, (size_t)r);
        close(in);
    }
    char hex[72];
    pms_sha256_final(&c, hex, sizeof(hex));
    if (in >= 0) memcpy(g_gh_sha, hex, 65);
    snprintf(why, wsz, "%s", g_gh_fail ? "the payload loader is not listening" : "sent it to the payload loader");
    if (!g_gh_fail && sent_sha) memcpy(sent_sha, hex, 65);
    return g_gh_fail ? -1 : 0;
}

/* ================================ the checks ================================================ */
static int g_n, g_fail;
static void ck(int c, const char *what) {
    g_n++;
    if (!c) g_fail++;
    printf("  %s %s\n", c ? "ok  " : "FAIL", what);
}
/* the value of "<key>":"..." in the last answer (sig or usig), "" when it has none */
static void out_str(const char *key, char *dst, size_t dsz) {
    char k[40];
    snprintf(k, sizeof(k), "\"%s\":\"", key);
    const char *p = g_out ? strstr(g_out, k) : NULL;
    size_t i = 0;
    if (p) for (p += strlen(k); i + 1 < dsz && p[i] && p[i] != '"'; i++) dst[i] = p[i];
    dst[i] = 0;
}
static void put(const char *p, const void *bytes, size_t n) {
    mkparents(p);
    int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0666);
    if (f < 0) { printf("  (could not write %s)\n", p); return; }
    if (n) write(f, bytes, n);
    close(f);
}
static void puts_(const char *p, const char *s) { put(p, s, strlen(s)); }
static long long fsz(const char *p) { struct stat st; return stat(p, &st) == 0 ? (long long)st.st_size : -1; }
static long long fmt_(const char *p) { struct stat st; return stat(p, &st) == 0 ? (long long)st.st_mtime : -1; }
static int has(const char *p, const char *needle) {
    long n = 0;
    char *d = slurp(p, &n);
    size_t nl = strlen(needle);
    int r = 0;
    /* over the whole file, NULs and all: a payload starts with P4E, whose header has them */
    for (long i = 0; d && !r && nl && i + (long)nl <= n; i++) r = !memcmp(d + i, needle, nl);
    free(d);
    return r;
}
static int same_text(const char *p, const char *want) {
    long n = 0;
    char *d = slurp(p, &n);
    int r = d && (size_t)n == strlen(want) && !memcmp(d, want, (size_t)n);
    if (!d && !want[0]) r = 1;
    free(d);
    return r;
}
static void set_mtime(const char *p, long long t) {
    char b[1400];
    struct utimbuf u;
    u.actime = (time_t)t;
    u.modtime = (time_t)t;
    utime(rp(p, b, sizeof(b)), &u);
}
static void wipe(const char *dir) {
    DIR *d = opendir(dir);
    struct dirent *e;
    char names[600][260];
    int n = 0;
    while (d && (e = readdir(d)) && n < 600) {
        if (!strcmp(e->d_name, ".") || !strcmp(e->d_name, "..")) continue;
        snprintf(names[n++], 260, "%s", e->d_name);
    }
    if (d) closedir(d);
    for (int i = 0; i < n; i++) {
        char p[900];
        snprintf(p, sizeof(p), "%s/%s", dir, names[i]);
        unlink(p);
    }
}
static void out_reset(void) { g_out_n = 0; if (g_out) g_out[0] = 0; }
static const char *out_body(void) {
    const char *b = g_out ? strstr(g_out, "\r\n\r\n") : NULL;
    return b ? b + 4 : "";
}
static void dump(const char *name) {
    char p[900];
    snprintf(p, sizeof(p), "%s/%s.json", PMS_OUT, name);
    FILE *f = fopen(p, "wb");
    if (!f) { printf("  (could not dump %s)\n", name); return; }
    fwrite(g_out ? g_out : "", 1, g_out_n, f);
    fclose(f);
}
static void wait_worker(void) {
    for (int i = 0; i < 3000 && fp_pending() > 0; i++) usleep(2000);
    for (int i = 0; i < 300; i++) {           /* and until it has let go of its thread */
        pthread_mutex_lock(&g_fp_lock);
        int running = g_fp_running;
        pthread_mutex_unlock(&g_fp_lock);
        if (!running) break;
        usleep(2000);
    }
}
static void sha_of(const char *p, char out[72]) { if (sha256_file(p, out, 72) != 0) out[0] = 0; }
static void cache_forget(void) {
    pthread_mutex_lock(&g_fp_lock);
    g_fp_n = 0;
    pthread_mutex_unlock(&g_fp_lock);
}

#define FTP_NEW P4E " FTPSRV 1.17 FROM A PRESS"
#define FTP_OLD P4E " FTPSRV OLD 1.15"
#define FTP_UNK P4E " FTPSRV SOMEBODY'S OWN BUILD"
#define FTP_NEW2 P4E " FTPSRV 1.18 FROM A PRESS"     /* the same length as FTP_NEW */
#define PB_FTP PB_DIR "/ftpsrv.elf"
#define GH_FTP GH_PAYLOAD_DIR "/ftpsrv.elf"

/* WHAT A1 SAYS IN THE MIDDLE OF A JOB: set as a hook just before p4_dlj_thread runs */
static const char *g_mid_doc;
static void mid_dump(void) { out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump(g_mid_doc); }

/* THE TEST'S OWN FAMILY (4.0.0, CONTRACT D2 - see KNOWN_TABLES_400): kfam, by Org/kfam-lite and by
   Org/kfam-ng. KF_LITE and KF_NG0 are the known builds (their shas are in PAYLOAD_KNOWN; no marker in
   them), KF_LITE2 and KF_NG1 carry their project's marker and an unknown sha, KF_NONE carries
   neither marker and KF_BOTH both. */
#define KF_LITE  P4E " kfam lite 1.11, known by its sha"
#define KF_LITE2 P4E " kfam KFAM LITE 1.12"
#define KF_NG0   P4E " kfam ng 1.00, known by its sha"
#define KF_NG1   P4E " kfam Welcome To KFAM NG 1.01"
#define KF_NONE  P4E " kfam somebody's own build"
#define KF_BOTH  P4E " kfam KFAM LITE and Welcome To KFAM NG"
#define KSRC     SHOP_DATA_DIR "/src/kf"
#define PB_KF    PB_DIR "/kfam.elf"
#define GH_KF    GH_PAYLOAD_DIR "/kfam.elf"
/* a fake payload (P4E, NULs in its header) is its 20 bytes and the text after them */
static void put_s(const char *p, const char *s) {
    size_t n = !strncmp(s, "\x7f" "ELF", 4) && (unsigned char)s[4] == 2 ? P4E_LEN + strlen(s + P4E_LEN)
                                                                        : strlen(s);
    put(p, s, n);
}
/* `size` zero bytes with `mark` written at `at` */
static void put_big(const char *p, long long size, const char *mark, long long at) {
    static char z[65536];
    mkparents(p);
    int f = open(p, O_WRONLY | O_CREAT | O_TRUNC, 0666);
    if (f < 0) { printf("  (could not write %s)\n", p); return; }
    for (long long left = size; left > 0;) {
        size_t n = left > (long long)sizeof(z) ? sizeof(z) : (size_t)left;
        if (write(f, z, n) != (ssize_t)n) break;
        left -= (long long)n;
    }
    if (mark && lseek(f, (off_t)at, SEEK_SET) == (off_t)at) write(f, mark, strlen(mark));
    close(f);
}
static void ckw(int c, const char *what, const char *got) {
    ck(c, what);
    if (!c) printf("       (got: %s)\n", got ? got : "");
}
/* WRITES INTO OUR OWN ELF IN GOLDHEN'S FOLDER - the same file, never a new one
   put in its place (an FTP upload writes in place): one that grows it (run while the self-swap waits),
   and one that changes bytes past the loader stand-in's first read and keeps its size (run while the
   loader takes it) */
#define C6_GH GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf"
static void c6_write_into(void) {
    int f = open(C6_GH, O_WRONLY);
    if (f < 0) return;
    if (lseek(f, 0, SEEK_END) > 0) (void)!write(f, " WRITTEN INTO IT", 16);
    close(f);
}
static void c6_write_mid(void) {
    int f = open(C6_GH, O_WRONLY);
    if (f < 0) return;
    if (lseek(f, 400, SEEK_SET) == 400) (void)!write(f, "MIDSTREAM WRITE", 15);
    close(f);
}
/* a console-lane download of kfam into `final`, GoldHEN's copy named `pm` ("" = none named), `apply` */
static void dl_job_as(int id, const char *url, const char *final, const char *pm, int apply) {
    pthread_mutex_lock(&g_dlj_lock);
    memset(&g_dlj, 0, sizeof(g_dlj));
    g_dlj.id = id;
    g_dlj.active = 1;
    snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
    snprintf(g_dlj.item, sizeof(g_dlj.item), "kfam");
    snprintf(g_dlj.platform, sizeof(g_dlj.platform), "PS4");
    snprintf(g_dlj.title, sizeof(g_dlj.title), "kfam");
    snprintf(g_dlj.name, sizeof(g_dlj.name), "kfam.elf");
    snprintf(g_dlj.path, sizeof(g_dlj.path), "%s", url);
    snprintf(g_dlj.final, sizeof(g_dlj.final), "%s", final);
    snprintf(g_dlj.tag, sizeof(g_dlj.tag), "v1.12");
    snprintf(g_dlj.pm_file, sizeof(g_dlj.pm_file), "%s", pm);
    g_dlj.apply = apply;
    p4_job_step_in(&g_dlj, "download", "", "doing", "");
    pthread_mutex_unlock(&g_dlj_lock);
}
/* ...GoldHEN's copy named `pm`, apply=1 */
static void dl_job(int id, const char *url, const char *final, const char *pm) { dl_job_as(id, url, final, pm, 1); }
/* ANOTHER CONNECTION'S DOWNLOAD takes the lane: run when /api/engine/fetch lets go of it after its look */
static p4_dlj_t g_lane_took;
static void lane_take(void) {
    dl_job_as(++g_dlj_seq, "https://example.org/one.zip", HB_DIR "/lane/one.zip", "", 0);
    memcpy(&g_lane_took, &g_dlj, sizeof(g_dlj));
}
#define LANE_FETCH "/api/engine/fetch?url=https://example.org/two.zip&name=two.zip&dest=" HB_DIR "/lane&item=two&platform=PS4"
/* the race of Run's check and its stage: GoldHEN's kfam becomes NG's while nobody holds the lock */
static void swap_gh_to_ng(void) { put_s(GH_KF, KF_NG1); }
/* 4.0.0: a delivery that replaces Run's copy after Run checked it and before it is sent -
   with a plugin (an SCE module header), or a known raw .bin with raw bytes nobody can name */
#define RAW_EVIL "\xEB\x3E EVIL RAW BYTES NOBODY NAMES"
static void swap_pb_to_plugin(void) {
    unsigned char h[96];
    memset(h, 0, sizeof(h));
    memcpy(h, "\x7f" "ELF", 4);
    h[4] = 2; h[5] = 1; h[6] = 1;
    h[16] = 0x18; h[17] = 0xFE; h[18] = 0x3E;
    put(PB_DIR "/swapx.elf", h, sizeof(h));
}
static void swap_pb_to_raw(void) { put(PB_DIR "/rawkn2.bin", RAW_EVIL, sizeof(RAW_EVIL) - 1); }
/* 1 when a stage step of the last job reads `state` */
static int dlj_stage_is(const char *state) {
    for (int i = 0; i < g_dlj.nsteps; i++)
        if (!strcmp(g_dlj.steps[i].k, "stage")) return !strcmp(g_dlj.steps[i].state, state);
    return 0;
}

int main(void) {
    g_boot = (long long)time(NULL) - g_up;
    mkdir("/data", 0777);
    mkdir(SHOP_DATA_DIR, 0777);
    mkdir(PB_DIR, 0777);
    mkdir(GH_PAYLOAD_DIR, 0777);
    mkdir(TAKEN_DIR, 0777);
    mkdir(HB_DIR, 0777);
    mkdir(RAN_DIR, 0777);
    char sha_new[72], sha_old[72], sha_unk[72], s[72], v[160];
    const char *vf = "";
    put(SHOP_DATA_DIR "/src/new.elf", FTP_NEW, sizeof(FTP_NEW) - 1);
    put(SHOP_DATA_DIR "/src/old.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
    put(SHOP_DATA_DIR "/src/unk.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
    put(SHOP_DATA_DIR "/src/junk.elf", "PK\x03\x04 not an elf", 18);
    put(SHOP_DATA_DIR "/src/new2.elf", FTP_NEW2, sizeof(FTP_NEW2) - 1);
    sha_of(SHOP_DATA_DIR "/src/new.elf", sha_new);
    sha_of(SHOP_DATA_DIR "/src/old.elf", sha_old);
    sha_of(SHOP_DATA_DIR "/src/unk.elf", sha_unk);
    ck(!strcmp(sha_old, "@SHA_FTP_OLD@"), "the old build's sha is the one the test tables name");

    printf("== json_escape: well-formed UTF-8 only (RFC 3629), so a strict parser reads every reply ==\n");
    {
        char o[64];
        json_escape("v1.0-\xc3\xa9", o, sizeof(o));
        ck(!strcmp(o, "v1.0-\xc3\xa9"), "a two-byte character is kept");
        json_escape("a\xe0\x80\x80" "b", o, sizeof(o));
        ck(!strcmp(o, "ab"), "an overlong form is dropped");
        json_escape("a\xed\xa0\x80" "b", o, sizeof(o));
        ck(!strcmp(o, "ab"), "a surrogate is dropped");
        json_escape("a\xf4\x90\x80\x80" "b", o, sizeof(o));
        ck(!strcmp(o, "ab"), "a code point above U+10FFFF is dropped");
        json_escape("a\xf5\x80\x80\x80" "b", o, sizeof(o));
        ck(!strcmp(o, "ab"), "a lead byte F5 is dropped");
        json_escape("a\xf0\x9f\x98\x80" "b", o, sizeof(o));
        ck(!strcmp(o, "a\xf0\x9f\x98\x80" "b"), "a four-byte character is kept");
    }

    printf("== the sha256 cache (A4): readers never hash, deciders do, and both remember ==\n");
    {
        put(PB_DIR "/a.elf", P4E " A", sizeof(P4E " A") - 1);
        char want[72];
        sha_of(PB_DIR "/a.elf", want);
        fp_sha(PB_DIR "/a.elf", s);
        ck(s[0] == 0, "a reader's first look is \"\" - nothing is hashed on the request thread");
        wait_worker();
        fp_sha(PB_DIR "/a.elf", s);
        ck(!strcmp(s, want), "...and the worker names it a moment later");
        ck(fp_pending() == 0 && fp_idle_once(), "...after which nothing is pending and the worker has been idle");
        ck(fp_sha_now(SHOP_DATA_DIR "/src/new.elf", s) == 0 && !strcmp(s, sha_new),
           "a decider hashes a miss at once");
        fp_persist();
        ck(has(SHACACHE_PATH, want) && has(SHACACHE_PATH, " " PB_DIR "/a.elf\n"),
           ".shacache holds <sha> <size> <mtime> <path> a line");
        cache_forget();
        fp_cache_load();
        fp_sha(PB_DIR "/a.elf", s);
        ck(!strcmp(s, want) && fp_pending() == 0, "read back at start, a file is named with no hashing");
        {
            long n = 0;
            char *d = slurp(SHACACHE_PATH, &n);
            char torn[2000];
            snprintf(torn, sizeof(torn), "%s%s 5 1 " PB_DIR "/torn.elf", d ? d : "", want);
            free(d);
            puts_(SHACACHE_PATH, torn);
            cache_forget();
            fp_cache_load();
            pthread_mutex_lock(&g_fp_lock);
            int found = fp_find_locked(PB_DIR "/torn.elf") != NULL;
            pthread_mutex_unlock(&g_fp_lock);
            ck(!found, "a last line a power cut tore off is not read as a record");
        }
        put(PB_DIR "/a.elf", P4E " A CHANGED", sizeof(P4E " A CHANGED") - 1);
        fp_sha(PB_DIR "/a.elf", s);
        ck(s[0] == 0, "a file that changed size is a miss, never its old sha");
        wait_worker();
        unlink(PB_DIR "/a.elf");
    }

    printf("== the journal (B3): newest line wins, a torn line is not a record, the file is trimmed ==\n");
    {
        unlink(JOURNAL_PATH);
        ck(journal_add(sha_new, "ftpsrv", "pc", 100, "v1.0") == 0 &&
           journal_add(sha_new, "ftpsrv", "pc", 200, "v1.1") == 0, "two lines are written");
        ck(journal_name(sha_new, v, sizeof(v)) && !strcmp(v, "v1.1"), "the newer line names the bytes");
        {
            long n = 0;
            char *d = slurp(JOURNAL_PATH, &n);
            char t2[4000];
            snprintf(t2, sizeof(t2), "%s%s ftpsrv pc 300 v9.9-tor", d ? d : "", sha_new);
            free(d);
            puts_(JOURNAL_PATH, t2);
        }
        ck(journal_name(sha_new, v, sizeof(v)) && !strcmp(v, "v1.1"),
           "a line with no LF at its end (a power cut mid-append) names nothing");
        ck(journal_add(sha_old, "ftpsrv", "console", 400, "1.15-ng-stable") == 0, "the next append goes in");
        ck(!has(JOURNAL_PATH, "v9.9-tor") && journal_name(sha_old, v, sizeof(v)) &&
           !strcmp(v, "1.15-ng-stable"),
           "...after the torn line is CUT OFF: an LF after it would finish it into a record (PS5's rule)");
        ck(journal_name(sha_new, v, sizeof(v)) && !strcmp(v, "v1.1"),
           "...so those bytes are still named by their last whole line, not by the torn newest one");
        {
            long n2 = 0;
            char *d = slurp(JOURNAL_PATH, &n2);
            int lf = 0;
            for (long i = 0; d && i < n2; i++) if (d[i] == '\n') lf++;
            ck(d && n2 > 0 && d[n2 - 1] == '\n' && lf == 3 && !has(JOURNAL_PATH, ".part-"),
               "...the file is its three whole lines, rewritten through a .part");
            free(d);
        }
        {
            char tl[200], want[300];
            snprintf(tl, sizeof(tl), "%s ftpsrv pc 600 v-only-torn", sha_unk);
            puts_(JOURNAL_PATH, tl);
            ck(journal_add(sha_old, "ftpsrv", "console", 700, "1.15b") == 0, "a journal that is one torn line...");
            snprintf(want, sizeof(want), "%s ftpsrv console 700 1.15b\n", sha_old);
            ck(same_text(JOURNAL_PATH, want) && !journal_name(sha_unk, v, sizeof(v)),
               "...is replaced by the new line alone, and the torn one names nothing");
        }
        ck(journal_add(sha_old, "ftpsrv", "Not A Word", 500, "x") != 0, "a `by` that is not a word is refused");
        for (int i = 0; i < 420; i++) {
            char sh[72];
            snprintf(sh, sizeof(sh), "%064d", i);
            journal_add(sh, "bulk", "pc", 1000 + i, "b");
        }
        long n = 0;
        char *d = slurp(JOURNAL_PATH, &n);
        int lines = 0;
        for (long i = 0; d && i < n; i++) if (d[i] == '\n') lines++;
        free(d);
        char last[72], first[72];
        snprintf(last, sizeof(last), "%064d", 419);
        snprintf(first, sizeof(first), "%064d", 0);
        ck(lines <= 400 && lines >= 300 && journal_name(last, v, sizeof(v)) && !journal_name(first, v, sizeof(v)),
           "past 400 lines it is rewritten with the newest 300: the oldest gone, the newest kept");
        ck(!has(JOURNAL_PATH, ".part-"), "...through a .part that is gone afterwards");
        unlink(JOURNAL_PATH);
    }

    printf("== naming a copy by its bytes (A3): journal, note, known, bundle, legacy note ==\n");
    {
        unlink(JOURNAL_PATH);
        unlink(PB_DIR "/.ftpsrv.ver");
        pb_version_of("ftpsrv", "@SHA_FTP@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "1.16-ng-stable") && !strcmp(vf, "known"), "the bundle's bytes, by PAYLOAD_KNOWN first");
        pb_version_of("nanodns", "@SHA_DNS@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "0.4") && !strcmp(vf, "bundle"), "...and by the bundle row when KNOWN has none");
        char nt[400];
        pms_note_format(nt, sizeof(nt), "1.17", sha_new, "pc", 1, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        pb_version_of("ftpsrv", sha_new, 0, v, sizeof(v), &vf);
        ck(!strcmp(v, "1.17") && !strcmp(vf, "note"), "PB_DIR's note names the bytes its sha line names");
        journal_add(sha_new, "ftpsrv", "pc", 50, "1.17-journal");
        pb_version_of("ftpsrv", sha_new, 0, v, sizeof(v), &vf);
        ck(!strcmp(v, "1.17-journal") && !strcmp(vf, "journal"), "the journal answers before the note");
        unlink(JOURNAL_PATH);
        dl_take_note(PB_DIR, "ftpsrv.elf", "v7-legacy");
        pb_version_of("ftpsrv", sha_unk, 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "v7-legacy") && !strcmp(vf, "note1"), "a legacy note speaks for PB_DIR's own file");
        pb_version_of("ftpsrv", sha_unk, 0, v, sizeof(v), &vf);
        ck(!v[0] && !vf[0], "...and for no other copy while PB_DIR holds none of those bytes");
        put(PB_FTP, FTP_UNK, sizeof(FTP_UNK) - 1);
        ck(fp_sha_now(PB_FTP, s) == 0 && !strcmp(s, sha_unk), "(PB_DIR now holds them, and the cache knows it)");
        pb_version_of("ftpsrv", sha_unk, 0, v, sizeof(v), &vf);
        ck(!strcmp(v, "v7-legacy") && !strcmp(vf, "note1"),
           "...then GoldHEN's copy of the same bytes reads the same version (A3: one sha, one version)");
        pb_version_of("ftpsrv", "@SHA_DNS@", 0, v, sizeof(v), &vf);
        ck(!v[0] && !vf[0], "...and a copy of other bytes reads none from that note");
        unlink(PB_FTP);
        pb_version_of("ftpsrv", "@SHA_FTP@", 1, v, sizeof(v), &vf);
        ck(!strcmp(vf, "known"), "...and never over the bundle's own bytes");
        unlink(PB_DIR "/.ftpsrv.ver");
    }

    printf("== 4.0.4 (C1): the build's own table outranks a journal line or a note that names its bytes otherwise ==\n");
    {
        char nt[400];
        unlink(JOURNAL_PATH);
        journal_add("@SHA_FTP@", "ftpsrv", "pc", 60, "1.16.2-ng");
        pms_note_format(nt, sizeof(nt), "1.16.2-ng", "@SHA_FTP@", "pc", 1, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        pb_version_of("ftpsrv", "@SHA_FTP@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "1.16-ng-stable") && !strcmp(vf, "known"),
           "C1: a journal line and a note that call PAYLOAD_KNOWN's 1.16-ng-stable bytes 1.16.2-ng give way to it");
        known_version_of("@SHA_FTP@", v, sizeof(v));
        ck(!strcmp(v, "1.16-ng-stable"), "C1: ...and so does known_version_of, the boot keep's known_v");
        ck(journal_name("@SHA_FTP@", v, sizeof(v)) && !strcmp(v, "1.16.2-ng"), "C1: ...while the journal itself is read raw");
        journal_add("@SHA_DNS@", "nanodns", "pc", 70, "0.5");
        pb_version_of("nanodns", "@SHA_DNS@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "0.4") && !strcmp(vf, "bundle"), "C1: ...and the bundle's own row outranks one too");
        journal_add("@SHA_DNS@", "nanodns", "pc", 80, "v0.4");
        pb_version_of("nanodns", "@SHA_DNS@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "v0.4") && !strcmp(vf, "journal"),
           "C1: a line that spells the table's release another way still names first (control)");
        unlink(JOURNAL_PATH);
        unlink(PB_DIR "/.ftpsrv.ver");
        /* (4.0.4) ONLY A NAME THAT RANKS AGAINST THE CLAIM CONTRADICTS IT: the table calls these bytes
           "latest" (as the shipped one calls ViceTuner's v1.11 file), and a note, a journal line and a press that call
           them v1.11 stand - read as a contradiction, no newer release ranked against "latest" */
        char tb[PMS_NOTE_TAG_MAX + 1];
        pms_note_format(nt, sizeof(nt), "v1.11", "@SHA_VT@", "pc", 1, NULL, NULL);
        dl_take_note(PB_DIR, "vtune.elf", nt);
        pb_version_of("vtune", "@SHA_VT@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "v1.11") && !strcmp(vf, "note"),
           "C1: a table name with no number in it (\"latest\") contradicts no note - v1.11 stands (vf note)");
        journal_add("@SHA_VT@", "vtune", "pc", 90, "v1.11");
        pb_version_of("vtune", "@SHA_VT@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "v1.11") && !strcmp(vf, "journal"), "C1: ...nor a journal line (vf journal)");
        known_version_of("@SHA_VT@", v, sizeof(v));
        ck(!strcmp(v, "v1.11"), "C1: ...nor in known_version_of, the boot keep's known_v");
        p4_tag_for_bytes("@SHA_VT@", "v1.11", tb, sizeof(tb), "test");
        ck(!strcmp(tb, "v1.11"), "C1: ...and a press that names those bytes v1.11 is recorded v1.11, not \"latest\"");
        journal_add("@SHA_VT@", "vtune", "pc", 95, "latest");
        pb_version_of("vtune", "@SHA_VT@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "latest") && !strcmp(vf, "journal"), "C1: ...and the table's own word is believed as ever (control)");
        unlink(JOURNAL_PATH);
        unlink(PB_DIR "/.vtune.ver");
        /* (4.0.4) ...BUT A CLAIM WITH NO NUMBER GIVES WAY TO A TABLE NAME WITH ONE - the mirror of that: "latest" over
           bytes the table calls v2.4.4, "nightly" over nightly-2026-12-04 - else the console said a word nothing ranks
           against, where its own table had the version */
        pms_note_format(nt, sizeof(nt), "latest", "@SHA_VT244@", "pc", 1, NULL, NULL);
        dl_take_note(PB_DIR, "vtune.elf", nt);
        pb_version_of("vtune", "@SHA_VT244@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "v2.4.4") && !strcmp(vf, "known"),
           "C1: a note \"latest\" over bytes the table calls v2.4.4 gives way to the table's name (vf known)");
        journal_add("@SHA_VT244@", "vtune", "pc", 100, "latest");
        pb_version_of("vtune", "@SHA_VT244@", 1, v, sizeof(v), &vf);
        ck(!strcmp(v, "v2.4.4") && !strcmp(vf, "known"), "C1: ...and so does a journal line \"latest\"");
        known_version_of("@SHA_VT244@", v, sizeof(v));
        ck(!strcmp(v, "v2.4.4"), "C1: ...in known_version_of too, the boot keep's known_v");
        p4_tag_for_bytes("@SHA_VT244@", "latest", tb, sizeof(tb), "test");
        ck(!strcmp(tb, "v2.4.4"), "C1: ...and a press that names those bytes \"latest\" is recorded v2.4.4");
        journal_add("@SHA_N04@", "nightlyx", "pc", 105, "nightly");
        pb_version_of("nightlyx", "@SHA_N04@", 1, v, sizeof(v), &vf);
        p4_tag_for_bytes("@SHA_N04@", "nightly", tb, sizeof(tb), "test");
        ck(!strcmp(v, "nightly-2026-12-04") && !strcmp(vf, "known") && !strcmp(tb, "nightly-2026-12-04"),
           "C1: \"nightly\" over bytes the table calls nightly-2026-12-04 is the table's name, read and recorded");
        journal_add("@SHA_RV12@", "rvx", "pc", 110, "v1.0");
        pb_version_of("rvx", "@SHA_RV12@", 1, v, sizeof(v), &vf);
        p4_tag_for_bytes("@SHA_RV12@", "v1.0", tb, sizeof(tb), "test");
        ck(!strcmp(v, "v1.2") && !strcmp(vf, "known") && !strcmp(tb, "v1.2"),
           "C1: ...while v1.0 over bytes the table calls v1.2 gives way as ever (control)");
        unlink(JOURNAL_PATH);
        unlink(PB_DIR "/.vtune.ver");
    }

    printf("== one primary GoldHEN copy per stem (A1.1) ==\n");
    {
        char prim[256];
        wipe(GH_PAYLOAD_DIR);
        put(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        gh_primary_name("ftpsrv", "fallback.elf", prim, sizeof(prim));
        ck(!strcmp(prim, "ftpsrv-ps4.elf"), "the one copy there is the primary");
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        set_mtime(GH_FTP, 1500000100LL);
        gh_primary_name("ftpsrv", "fallback.elf", prim, sizeof(prim));
        ck(!strcmp(prim, "ftpsrv.elf"), "of two, the bundle's own name wins, however old");
        put(GH_PAYLOAD_DIR "/omnipad-ps5.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        put(GH_PAYLOAD_DIR "/OmniPad-PS5-1.0.4.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        set_mtime(GH_PAYLOAD_DIR "/omnipad-ps5.elf", 1500000200LL);
        set_mtime(GH_PAYLOAD_DIR "/OmniPad-PS5-1.0.4.elf", 1500000300LL);
        put(GH_PAYLOAD_DIR "/.omnipad.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        put(GH_PAYLOAD_DIR "/omnipad.elf.part-1-2", FTP_OLD, sizeof(FTP_OLD) - 1);
        put(GH_PAYLOAD_DIR "/omnipad.bin", FTP_OLD, sizeof(FTP_OLD) - 1);
        gh_primary_name("omnipad", "", prim, sizeof(prim));
        ck(!strcmp(prim, "OmniPad-PS5-1.0.4.elf"), "...else the newest, whatever the folder lists first");
        set_mtime(GH_PAYLOAD_DIR "/omnipad-ps5.elf", 1500000300LL);
        gh_primary_name("omnipad", "", prim, sizeof(prim));
        ck(!strcmp(prim, "OmniPad-PS5-1.0.4.elf"), "...and a tie goes to the first by name");
        gh_primary_name("nothing-here", "x.elf", prim, sizeof(prim));
        ck(!strcmp(prim, "x.elf"), "with none, the caller's name");
        wipe(GH_PAYLOAD_DIR);
        put(GH_PAYLOAD_DIR "/odd.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        set_mtime(GH_PAYLOAD_DIR "/odd.elf", 100);           /* a PC reads this mtime back as -1 */
        gh_primary_name("odd", "", prim, sizeof(prim));
        ck(!strcmp(prim, "odd.elf"), "a copy whose mtime reads oddly is still the primary - never none");
        wipe(GH_PAYLOAD_DIR);
        static const char SHOP[] = P4E " shop var APP_VERSION=\"3.99.9\";";
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf", SHOP, sizeof(SHOP) - 1);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS5.elf", SHOP, sizeof(SHOP) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf", 1500000900LL);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS5.elf", 1500000950LL);
        gh_primary_name("pkg-mutant-shop", "", prim, sizeof(prim));
        ck(!prim[0], "the PS5's builds of the shop share our stem, and are never our primary (C6)");
        put(GH_PAYLOAD_DIR "/pkg-mutant-shop-ps4-3.99.6.elf", SHOP, sizeof(SHOP) - 1);
        set_mtime(GH_PAYLOAD_DIR "/pkg-mutant-shop-ps4-3.99.6.elf", 1500000990LL);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", SHOP, sizeof(SHOP) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", 1500000100LL);
        gh_primary_name("pkg-mutant-shop", "", prim, sizeof(prim));
        ck(!strcmp(prim, "PKG-MUTANT-SHOP-PS4.elf"),
           "of our PS4 builds, the name GoldHEN's payloads.ini starts at boot, however old");
        unlink(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf");
        gh_primary_name("pkg-mutant-shop", "", prim, sizeof(prim));
        ck(!strcmp(prim, "pkg-mutant-shop-ps4-3.99.6.elf"), "...else the newest PS4 build");
        ck(p4_ours_ps4_name("PKG-MUTANT-SHOP-PS4.elf") && p4_ours_ps4_name("pkg-mutant-shop_ps4.elf") &&
           p4_ours_ps4_name("PKG-MUTANT-SHOP-PS4-3.99.6.elf") && !p4_ours_ps4_name("PKG-MUTANT-SHOP.elf") &&
           !p4_ours_ps4_name("PKG-MUTANT-SHOP-PS5.elf") && !p4_ours_ps4_name("pkg-mutant-shop-ps4x.elf") &&
           !p4_ours_ps4_name("PKG-MUTANT-SHOP-PS4-PS5.elf") && !p4_ours_ps4_name(""),
           "our PS4 build by its name: a [-_]ps4 word in any case, and no ps5 word");
        wipe(GH_PAYLOAD_DIR);
    }

    printf("== publishing into GoldHEN's folder (B4, G5.4) and the A5 inference ==\n");
    {
        int same = 0;
        pthread_mutex_lock(&g_stage_lock);
        ck(p4_publish_payload(SHOP_DATA_DIR "/src/junk.elf", "zz.elf", NULL, &same) != 0 &&
           fsz(GH_PAYLOAD_DIR "/zz.elf") < 0, "a source that is not an ELF is never published as one");
        ck(p4_publish_payload(SHOP_DATA_DIR "/src/new.elf", "zz.elf", NULL, &same) == 0 && !same &&
           fsz(GH_PAYLOAD_DIR "/zz.elf") == (long long)(sizeof(FTP_NEW) - 1), "an ELF is copied in");
        set_mtime(GH_PAYLOAD_DIR "/zz.elf", 1500012345LL);
        cache_forget();
        ck(p4_publish_payload(SHOP_DATA_DIR "/src/new.elf", "zz.elf", NULL, &same) == 0 && same &&
           fmt_(GH_PAYLOAD_DIR "/zz.elf") == 1500012345LL, "the same bytes, by sha: nothing is written");
        ck(p4_publish_payload(SHOP_DATA_DIR "/src/old.elf", "zz.elf", sha_unk, &same) != 0 &&
           has(GH_PAYLOAD_DIR "/zz.elf", "1.17 FROM A PRESS"),
           "bytes that are not the sha asked for: refused, and the old copy stays whole");
        ck(sizeof(FTP_NEW2) == sizeof(FTP_NEW) && fsz(GH_PAYLOAD_DIR "/zz.elf") == (long long)(sizeof(FTP_NEW2) - 1),
           "(the next build is the same length as the copy there)");
        set_mtime(GH_PAYLOAD_DIR "/zz.elf", 1500012345LL);
        ck(p4_publish_payload(SHOP_DATA_DIR "/src/new2.elf", "zz.elf", NULL, &same) == 0 && !same &&
           has(GH_PAYLOAD_DIR "/zz.elf", "1.18 FROM A PRESS"),
           "a new build of the SAME LENGTH replaces the old one: the sha decides, never the size (B4)");
        pthread_mutex_unlock(&g_stage_lock);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        ck(p4_publish_keep_ran(SHOP_DATA_DIR "/src/new.elf", "PKG-MUTANT-SHOP.elf", NULL, "pkg-mutant-shop",
                               P4_PUB_NO_INFER) != 0 &&
           has(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", "OLD 1.15") && fsz(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf") < 0,
           "the PS5's build of the shop is never published over the copy GoldHEN starts at boot");
        ck(p4_publish_keep_ran(SHOP_DATA_DIR "/src/new.elf", "PKG-MUTANT-SHOP-PS4.elf", NULL, "pkg-mutant-shop",
                               P4_PUB_NO_INFER) == 0 && has(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", "1.17"),
           "...the PS4's build is");
        unlink(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf");
        {
            DIR *d = opendir(GH_PAYLOAD_DIR);
            struct dirent *e;
            int parts = 0;
            while (d && (e = readdir(d))) if (strstr(e->d_name, ".part")) parts++;
            if (d) closedir(d);
            ck(parts == 0, "...and no .part is left behind");
        }
        /* nanodns runs (its UDP port is taken), GoldHEN's copy predates this boot, no ran record */
        wipe(RAN_DIR);
        g_nudp = 1; g_udp[0] = 53;
        put(GH_PAYLOAD_DIR "/nanodns.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        set_mtime(GH_PAYLOAD_DIR "/nanodns.elf", g_boot - 600);
        ck(p4_publish_keep_ran(SHOP_DATA_DIR "/src/new.elf", "nanodns-ps4.elf", NULL, "nanodns", 0) == 0,
           "a running payload's copy is replaced");
        pms_ran r;
        ck(ran_read("nanodns", &r) && !strcmp(r.sha, sha_old) && !strcmp(r.by, "autoload"),
           "...after a ran record for the copy it RAN (by=autoload), so A7.2 still names it");
        ck(has(GH_PAYLOAD_DIR "/nanodns.elf", "1.17") && fsz(GH_PAYLOAD_DIR "/nanodns-ps4.elf") < 0,
           "...into its primary copy - the page's name makes no second file");
        put(GH_PAYLOAD_DIR "/nanodns.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
        set_mtime(GH_PAYLOAD_DIR "/nanodns.elf", g_boot - 600);
        p4_publish_keep_ran(SHOP_DATA_DIR "/src/old.elf", "nanodns.elf", NULL, "nanodns", 0);
        ck(ran_read("nanodns", &r) && !strcmp(r.sha, sha_old),
           "a ran record of this boot is not overwritten by a guess");
        wipe(RAN_DIR);
        put(GH_PAYLOAD_DIR "/nanodns.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
        set_mtime(GH_PAYLOAD_DIR "/nanodns.elf", g_boot - 600);
        p4_publish_keep_ran(SHOP_DATA_DIR "/src/old.elf", "nanodns.elf", NULL, "nanodns", P4_PUB_NO_INFER);
        ck(!ran_read("nanodns", &r), "P4_PUB_NO_INFER writes no record");
        put(GH_PAYLOAD_DIR "/nanodns.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
        p4_publish_keep_ran(SHOP_DATA_DIR "/src/old.elf", "nanodns.elf", NULL, "nanodns", 0);
        ck(!ran_read("nanodns", &r), "...nor does a copy written during this boot (it is not what ran)");
        g_nudp = 0;
        wipe(GH_PAYLOAD_DIR);
        wipe(RAN_DIR);
    }

    printf("== ran records (A5) and the PS4's live rule (A1) ==\n");
    {
        pms_ran r;
        ck(ran_write("ftpsrv", sha_new, PB_FTP, "run") == 0 && ran_read("ftpsrv", &r) &&
           !strcmp(r.by, "run") && r.boot == g_boot, "a ran record is written and read whole");
        ck(ran_write("ftpsrv", sha_new, PB_FTP, "robot") != 0, "a `by` A5 does not know is refused");
        ck(ran_write("../x", sha_new, PB_FTP, "run") != 0 && ran_write(".x", sha_new, PB_FTP, "run") != 0,
           "a stem that could be a path is refused");
        puts_(RAN_DIR "/torn", "sha=0000\npath=/data/x\n");
        ck(!ran_read("torn", &r), "a torn record is not a record");
        ck(p4_stem_running("ftpsrv") == 1, "ftpsrv, port 2121, with a ran record of this boot: running");
        char rec[800];
        snprintf(rec, sizeof(rec), "sha=%s\npath=/data/x.elf\nboot=%lld\nup=10\nat=1\nby=run\n", sha_new,
                 g_boot - 500);
        puts_(RAN_DIR "/ftpsrv", rec);
        ck(p4_stem_running("ftpsrv") == 0,
           "...a record from another boot: not running - GoldHEN's FTP answering 2121 proves nothing");
        g_nopen = 1; g_open[0] = 2121;
        ck(p4_stem_running("ftpsrv") == 0, "...however loudly the port answers");
        g_nopen = 0;
        snprintf(rec, sizeof(rec), "sha=%s\npath=/data/x.elf\nboot=%lld\nup=10\nat=1\nby=run\n", sha_new,
                 g_boot + 100);
        puts_(RAN_DIR "/ftpsrv", rec);
        ck(p4_stem_running("ftpsrv") == 1, "a boot mark 100 s off is this boot (the clock moved)");
        ck(p4_stem_running("nanodns") == 0, "nanodns with its UDP port free: not running");
        g_nudp = 1; g_udp[0] = 53;
        ck(p4_stem_running("nanodns") == 1, "...and with it taken: running");
        g_nudp = 0;
        ck(p4_stem_running("ps4mount") == -1, "a stem this build does not carry: unknown, never \"stopped\"");
        wipe(RAN_DIR);
    }

    printf("== the boot keep rule (B4), pb_mirror and step 3 ==\n");
    {
        char nt[400];
        wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); unlink(JOURNAL_PATH);
        pb_deploy_all();
        ck(has(PB_FTP, "BUNDLED BUILD 1.16") && has(PB_DIR "/.ftpsrv.ver", "1.16-ng-stable\n@SHA_FTP@\nby=bundle"),
           "no file: the bundle, noted by=bundle with its sha");
        ck(has(GH_FTP, "BUNDLED BUILD 1.16"), "pb_mirror fills an empty GoldHEN folder");
        /* a press delivered a newer build: kept, note untouched */
        put(PB_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        pms_note_format(nt, sizeof(nt), "1.17", sha_new, "pc", 7, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        pb_deploy_all();
        ck(has(PB_FTP, "1.17 FROM A PRESS") && same_text(PB_DIR "/.ftpsrv.ver", nt),
           "a newer build a press delivered survives the boot, its note untouched");
        ck(has(GH_FTP, "1.17 FROM A PRESS"),
           "...and the older GoldHEN copy is brought up to it (step 3, bytes a press delivered)");
        /* a press delivered something older than the bundle: the bundle comes back */
        put(PB_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        pms_note_format(nt, sizeof(nt), "1.15-ng-stable", sha_old, "pc", 7, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        wipe(GH_PAYLOAD_DIR);
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        pb_deploy_all();
        ck(has(PB_FTP, "BUNDLED BUILD 1.16") && has(PB_DIR "/.ftpsrv.ver", "by=bundle"),
           "an older named file gets the bundle");
        ck(has(GH_FTP, "OLD 1.15"),
           "...and a copy the boot wrote never changes GoldHEN's (H31: no upgrade nobody pressed for)");
        /* GoldHEN holds a newer named build and PB_DIR has nothing: adopted */
        wipe(PB_DIR);
        put(GH_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        journal_add(sha_new, "ftpsrv", "pc", 9, "1.17");
        pb_deploy_all();
        ck(has(PB_FTP, "1.17 FROM A PRESS") && has(PB_DIR "/.ftpsrv.ver", "by=slot"),
           "no file and a newer named GoldHEN copy: adopted, noted by=slot");
        /* a GoldHEN copy that is no ELF is never adopted, even named newer: the bundle instead */
        wipe(PB_DIR);
        unlink(JOURNAL_PATH);
        put(GH_FTP, "PK\x03\x04 junk", 9);
        {
            char js[72];
            sha_of(GH_FTP, js);
            journal_add(js, "ftpsrv", "pc", 9, "9.9");
        }
        pb_deploy_all();
        ck(has(PB_FTP, "BUNDLED BUILD 1.16") && has(PB_DIR "/.ftpsrv.ver", "by=bundle"),
           "a GoldHEN copy that is not an ELF is never adopted, however it is named - the bundle instead");
        unlink(JOURNAL_PATH);
        /* pb_mirror is create-only by stem */
        wipe(GH_PAYLOAD_DIR);
        put(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
        pb_deploy_all();
        ck(fsz(GH_FTP) < 0 && has(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", "SOMEBODY"),
           "pb_mirror makes no second file beside the owner's own copy, and leaves it alone");
        /* a hand-copied file nobody delivered gets the bundle */
        put(PB_FTP, FTP_UNK, sizeof(FTP_UNK) - 1);
        unlink(PB_DIR "/.ftpsrv.ver");
        wipe(GH_PAYLOAD_DIR);
        pb_deploy_all();
        ck(has(PB_FTP, "BUNDLED BUILD 1.16"), "an unknown file nobody delivered gets the bundle");
        /* the same unknown bytes delivered by a phone (empty tag): kept */
        put(PB_FTP, FTP_UNK, sizeof(FTP_UNK) - 1);
        pms_note_format(nt, sizeof(nt), "", sha_unk, "phone", 7, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        pb_deploy_all();
        ck(has(PB_FTP, "SOMEBODY") && same_text(PB_DIR "/.ftpsrv.ver", nt),
           "...and kept when a phone's note names them, tag or no tag");
        /* 4.0.4 (C2): the bundle's own bytes noted as a NEWER release by a press are no such release - kept as what the
           table says they are, the note rewritten by=boot with that name, and the next boot writes nothing */
        wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); unlink(JOURNAL_PATH);
        put(PB_FTP, (const char *)tb_ftp, sizeof(tb_ftp) - 1);
        pms_note_format(nt, sizeof(nt), "1.16.2-ng", "@SHA_FTP@", "pc", 7, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        pb_deploy_all();
        ck(has(PB_FTP, "BUNDLED BUILD 1.16") && has(PB_DIR "/.ftpsrv.ver", "1.16-ng-stable\n@SHA_FTP@\nby=boot") &&
           !has(PB_DIR "/.ftpsrv.ver", "1.16.2-ng"),
           "C2: a note that calls the bundle's own bytes a newer release names nothing - rewritten by=boot as the table names them");
        {
            char again[400] = {0};
            long n2 = 0;
            char *d = slurp(PB_DIR "/.ftpsrv.ver", &n2);
            if (d) snprintf(again, sizeof(again), "%s", d);
            free(d);
            pb_deploy_all();
            ck(same_text(PB_DIR "/.ftpsrv.ver", again), "C2: ...and the next boot leaves that note as it is");
        }
        wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); unlink(JOURNAL_PATH);
    }

    printf("== what a power cut left (G5.5) ==\n");
    {
        char line[200];
        snprintf(line, sizeof(line), "%s ftpsrv pc 5 v-recovered\n", sha_new);
        unlink(JOURNAL_PATH);
        puts_(PB_DIR "/.known.part-11-1", line);
        set_mtime(PB_DIR "/.known.part-11-1", g_boot - 1000);
        puts_(PB_DIR "/.known.part-11-2", "torn");
        set_mtime(PB_DIR "/.known.part-11-2", g_boot - 900);
        puts_(PB_DIR "/ftpsrv.elf.part-11-3", "half a copy");
        set_mtime(PB_DIR "/ftpsrv.elf.part-11-3", g_boot - 1000);
        puts_(PB_DIR "/ftpsrv.elf.part-99-4", "a copy being written right now");
        char rec[800];
        snprintf(rec, sizeof(rec), "sha=%s\npath=/data/x.elf\nboot=1\nup=1\nat=1\nby=run\n", sha_new);
        puts_(RAN_DIR "/ftpsrv.part-11-5", rec);
        set_mtime(RAN_DIR "/ftpsrv.part-11-5", g_boot - 1000);
        puts_(RAN_DIR "/nanodns.part-11-6", "sha=12\n");
        set_mtime(RAN_DIR "/nanodns.part-11-6", g_boot - 1000);
        puts_(GH_PAYLOAD_DIR "/x.elf.part-11-7", "half");
        set_mtime(GH_PAYLOAD_DIR "/x.elf.part-11-7", g_boot - 1000);
        p4_persist_recover();
        ck(same_text(JOURNAL_PATH, line), "a missing journal is put back from its newest WHOLE .part");
        ck(fsz(PB_DIR "/.known.part-11-1") < 0 && fsz(PB_DIR "/.known.part-11-2") < 0,
           "...and the other .part files of it are removed");
        ck(fsz(PB_DIR "/ftpsrv.elf.part-11-3") < 0 && fsz(GH_PAYLOAD_DIR "/x.elf.part-11-7") < 0,
           "a copy a cut left in PB_DIR or GoldHEN's folder is removed");
        ck(fsz(PB_DIR "/ftpsrv.elf.part-99-4") > 0,
           "...but never one from this boot - the instance being replaced may still be writing it");
        pms_ran r;
        ck(ran_read("ftpsrv", &r) && fsz(RAN_DIR "/ftpsrv.part-11-5") < 0, "a whole ran record is put back");
        ck(fsz(RAN_DIR "/nanodns") < 0 && fsz(RAN_DIR "/nanodns.part-11-6") < 0,
           "...a torn one is not, and is removed");
        wipe(PB_DIR); wipe(RAN_DIR); wipe(GH_PAYLOAD_DIR); unlink(JOURNAL_PATH);
    }

    printf("== /api/payloads (A1): the document, its signatures and ?sig= ==\n");
    {
        wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); wipe(TAKEN_DIR); wipe(HB_DIR);
        cache_forget();
        put(PB_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        char nt[400];
        pms_note_format(nt, sizeof(nt), "1.17", sha_new, "pc", 7, NULL, NULL);
        dl_take_note(PB_DIR, "ftpsrv.elf", nt);
        put(PB_DIR "/nanodns.elf", tb_dns, sizeof(tb_dns) - 1);
        put(PB_DIR "/ps4mount.elf", FTP_UNK, sizeof(FTP_UNK) - 1);
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        put(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", FTP_NEW, sizeof(FTP_NEW) - 1);
        static const char OURS[] = P4E " ... var APP_VERSION=\"3.99.9\"; ...";
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", OURS, sizeof(OURS) - 1);
        put(GH_PAYLOAD_DIR "/thing.bin", "BIN", 3);
        ran_write("ftpsrv", sha_new, PB_FTP, "run");
        /* a package with its title id in the header, and its note */
        unsigned char pk[0x100];
        memset(pk, 0, sizeof(pk));
        pk[0] = 0x7F; pk[1] = 'C'; pk[2] = 'N'; pk[3] = 'T';
        memcpy(pk + 0x40, "UP0001-CUSA12345_00-ABCDEFGHIJKLMNOP", 36);
        put(HB_DIR "/app.pkg", pk, sizeof(pk));
        pms_note_format(nt, sizeof(nt), "v2.0", sha_old, "console", 7, NULL, NULL);
        dl_take_note(HB_DIR, "app.pkg", nt);
        pms_note_format(nt, sizeof(nt), "v2.0", sha_old, "pc", 7, NULL, NULL);
        dl_take_note(TAKEN_DIR, "cusa12345", nt);
        put("/user/app/CUSA12345/app.pkg", "APPBYTES", 8);
        put("/user/app/CUSA99999/app.pkg", "APPBYTES", 8);
        put("/mnt/usb1/user/app/CUSA12345/app.pkg", "APPBYTES", 8);   /* the same title, twice */
        g_nopen = 1; g_open[0] = 8770;
        out_reset();
        p4_payloads_route(SOCK, "/api/payloads?ports=8770,9090,2121,abc,8770,1337&tids=cusa12345,BAD");
        dump("payloads1");
        wait_worker();
        out_reset();
        p4_payloads_route(SOCK, "/api/payloads?ports=8770,9090,2121,abc,8770,1337&tids=cusa12345,BAD");
        dump("payloads2");
        const char *sg = strstr(out_body(), "\"sig\":\"");
        char want[80] = {0};
        if (sg) snprintf(want, sizeof(want), "%.16s", sg + 7);
        char q[200];
        snprintf(q, sizeof(q), "/api/payloads?ports=8770,9090,2121,abc,8770,1337&tids=cusa12345,BAD&sig=%s", want);
        out_reset();
        p4_payloads_route(SOCK, q);
        dump("payloads3");
        ck(g_9090 == 0, "9090 was never dialled");
        /* six hundred packages: the list stops at a whole entry and says so */
        mkdir("/mnt", 0777);
        mkdir("/mnt/usb0", 0777);
        for (int i = 0; i < 600; i++) {
            char p[200];
            snprintf(p, sizeof(p), "/mnt/usb0/a-package-with-a-long-name-for-the-list-%04d.pkg", i);
            put(p, pk, sizeof(pk));
        }
        out_reset();
        p4_payloads_route(SOCK, "/api/payloads");
        ck(!strstr(out_body(), "a-package-with-a-long-name"),
           "within the A2 signature's 3 s memo a new drive's packages are not read yet (stats once per 3 s)");
        g_ms += 3500;
        out_reset();
        p4_payloads_route(SOCK, "/api/payloads");
        dump("payloads_big");
        wipe("/mnt/usb0");
        g_nopen = 0;
    }

    printf("== gh[] with more copies than the list holds (A1, G5.1): its last whole entry, primaries first ==\n");
    {
        wipe(GH_PAYLOAD_DIR);
        char p[300], prim[256];
        for (int i = 0; i < 60; i++) {
            snprintf(p, sizeof(p), GH_PAYLOAD_DIR "/a%02d.elf", i);
            put(p, FTP_OLD, sizeof(FTP_OLD) - 1);
            set_mtime(p, 1500000500LL);
        }
        for (int i = 0; i < 2; i++) {                    /* two older second copies */
            snprintf(p, sizeof(p), GH_PAYLOAD_DIR "/a%02d_1.0.elf", i);
            put(p, FTP_OLD, sizeof(FTP_OLD) - 1);
            set_mtime(p, 1500000000LL);
        }
        put(GH_PAYLOAD_DIR "/zeta.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        set_mtime(GH_PAYLOAD_DIR "/zeta.elf", 1500000100LL);
        put(GH_PAYLOAD_DIR "/zeta_9.elf", FTP_NEW, sizeof(FTP_NEW) - 1);
        set_mtime(GH_PAYLOAD_DIR "/zeta_9.elf", 1500000900LL);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf", FTP_OLD, sizeof(FTP_OLD) - 1);   /* the PS5's build */
        wait_worker();
        g_log_n = 0;
        g_log[0] = 0;
        pl_gen_bump();
        g_ms += 3500;
        out_reset();
        p4_payloads_route(SOCK, "/api/payloads");
        dump("payloads_gh65");
        int said = 0;
        for (const char *q = g_log; (q = strstr(q, "reply list gh truncated")) != NULL; q++) said++;
        ck(said == 1, "65 copies: one log line says the list was cut (G5.1)");
        gh_primary_name("zeta", "", prim, sizeof(prim));
        ck(!strcmp(prim, "zeta_9.elf"), "(the writers' primary for zeta is its newest copy)");
        /* THE WORKER IS STILL NAMING THOSE 65 COPIES. Each sha it records bumps g_pl_gen, which is
           exactly what the next section's "the memo answers" must not see. */
        wait_worker();
        wipe(GH_PAYLOAD_DIR);
        pl_gen_bump();
        g_ms += 3500;
    }

    printf("== the A2 signature: stats only, memoised 3 s, a write moves it at once ==\n");
    {
        wait_worker();                  /* no writer may bump the generation while the memo is asked */
        char a[20], b[20], c[20];
        p4_payloads_sig(a);
        put(PB_DIR "/ps4mount.elf", FTP_NEW, sizeof(FTP_NEW) - 1);
        p4_payloads_sig(b);
        ck(!strcmp(a, b), "within 3 s and with no writer, the memo answers");
        g_ms += 3500;
        p4_payloads_sig(c);
        ck(strcmp(b, c) != 0, "...after 3 s a changed payload moves it");
        p4_payloads_sig(a);
        pl_gen_bump();
        p4_payloads_sig(b);
        ck(strcmp(a, b) != 0, "a writer's bump moves it without waiting");
        g_ms += 3500;
        p4_payloads_sig(a);
        put(HB_DIR "/growing.pkg", "ab", 2);
        g_ms += 3500;
        p4_payloads_sig(b);
        put(HB_DIR "/growing.pkg", "abcdef", 6);
        g_ms += 3500;
        p4_payloads_sig(c);
        ck(strcmp(a, b) != 0 && !strcmp(b, c),
           "a package still being written moves it once when it appears, not as it grows");
        set_mtime(HB_DIR "/growing.pkg", (long long)time(NULL) - 60);
        g_ms += 3500;
        p4_payloads_sig(a);
        ck(strcmp(a, c) != 0, "...and once more when it has settled");
        unlink(HB_DIR "/growing.pkg");
    }

    printf("== the download lane: taken under the lock it is looked at with ==\n");
    {
        static p4_dlj_t was, was_prev;
        int was_seq = g_dlj_seq;
        char idw[40];
        memcpy(&was, &g_dlj, sizeof(was));
        memcpy(&was_prev, &g_dlj_prev, sizeof(was_prev));
        memset(&g_dlj, 0, sizeof(g_dlj));
        memset(&g_dlj_prev, 0, sizeof(g_dlj_prev));
        g_unlock_watch = &g_dlj_lock;
        g_unlock_hook = lane_take;
        out_reset(); p4_fetch_route(SOCK, LANE_FETCH);
        g_unlock_watch = NULL;
        ckw(!g_unlock_hook && g_lane_took.id > 0 && strstr(out_body(), "\"ok\":false") &&
            strstr(out_body(), "a download is already running") && !strstr(out_body(), "\"started\"") &&
            g_fetch_started == 0 && !memcmp(&g_dlj, &g_lane_took, sizeof(g_dlj)) && g_dlj_seq == g_lane_took.id &&
            g_dlj_prev.id == 0,
            "the download lane taken by another connection between the look and the claim - fetch answers "
            "\"already running\", starts no second worker, and that job's record is as it was", out_body());
        out_reset(); p4_fetch_route(SOCK, LANE_FETCH);
        ckw(strstr(out_body(), "a download is already running") && g_fetch_started == 0 &&
            !memcmp(&g_dlj, &g_lane_took, sizeof(g_dlj)), "...and the same while it runs", out_body());
        g_dlj.active = 0;
        out_reset(); p4_fetch_route(SOCK, LANE_FETCH);
        snprintf(idw, sizeof(idw), "\"job_id\":%d,", g_lane_took.id + 1);
        ckw(strstr(out_body(), "\"started\":true") && strstr(out_body(), idw) && g_fetch_started == 1 && g_dlj.active == 1 &&
            g_dlj.id == g_lane_took.id + 1 && !strcmp(g_dlj.item, "two") && g_dlj_prev.id == g_lane_took.id,
            "...and with the lane free the same request starts, the job before it kept for its row", out_body());
        memcpy(&g_dlj, &was, sizeof(was));
        memcpy(&g_dlj_prev, &was_prev, sizeof(was_prev));
        g_dlj_seq = was_seq;
        pl_gen_bump();
    }

    printf("== a console-lane download (D2, B2): steps, note, journal, GoldHEN's one copy ==\n");
    {
        wipe(GH_PAYLOAD_DIR);
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        ran_write("ftpsrv", sha_new, PB_FTP, "run");                 /* it runs */
        unlink(PB_DIR "/ftpsrv.elf");
        pthread_mutex_lock(&g_dlj_lock);
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 7;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        snprintf(g_dlj.platform, sizeof(g_dlj.platform), "PS4");
        snprintf(g_dlj.title, sizeof(g_dlj.title), "FTP server");
        snprintf(g_dlj.name, sizeof(g_dlj.name), "ftpsrv.elf");
        snprintf(g_dlj.path, sizeof(g_dlj.path), "test:%s", SHOP_DATA_DIR "/src/new.elf");
        snprintf(g_dlj.final, sizeof(g_dlj.final), "%s", PB_FTP);
        snprintf(g_dlj.digest, sizeof(g_dlj.digest), "%s", sha_new);
        snprintf(g_dlj.tag, sizeof(g_dlj.tag), "1.17");
        snprintf(g_dlj.pm_file, sizeof(g_dlj.pm_file), "ftpsrv-ps4.elf");
        g_dlj.apply = 1;
        g_dlj.want_restart = 1;
        p4_job_step_in(&g_dlj, "download", "", "doing", "");
        pthread_mutex_unlock(&g_dlj_lock);
        p4_dlj_thread(NULL);
        ck(has(PB_DIR "/.ftpsrv.ver", "1.17\n") && has(PB_DIR "/.ftpsrv.ver", sha_new) &&
           has(PB_DIR "/.ftpsrv.ver", "by=console"), "the note beside it: tag, sha, by=console");
        ck(journal_name(sha_new, v, sizeof(v)) && !strcmp(v, "1.17"), "...and the journal names the bytes");
        ck(has(GH_FTP, "1.17 FROM A PRESS") && fsz(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf") < 0,
           "GoldHEN's primary copy is replaced - no ftpsrv-ps4.elf beside ftpsrv.elf");
        ck(!strcmp(g_dlj.outcome, "staged") && !strcmp(g_dlj.restart, "unsupported") &&
           !strcmp(g_dlj.next, "restart-console") && !strcmp(g_dlj.staged_how, "idle"),
           "staged, the restart this console cannot do said so, and the restart that switches it named");
        out_reset(); p4_queue_route(SOCK); dump("queue1");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump("payloads_job");
        out_reset(); p4_dlstatus_route(SOCK); dump("dlstatus1");
        long long n = 0;
        ck(p4_queue_row_of("/api/queue/console-dl-7/cancel", &n) == 1 && n == 7, "console-dl-7 names the job");
        ck(p4_queue_row_of("/api/queue/console-local/cancel", &n) == 0, "console-local names the install slot");
        ck(p4_queue_row_of("/api/queue//cancel", &n) < 0 && p4_queue_row_of("/api/queue/cancel", &n) < 0 &&
           p4_queue_row_of("/api/queue/console-dl-x/cancel", &n) < 0 &&
           p4_queue_row_of("/api/queue/console-dl-0/cancel", &n) < 0,
           "an empty, odd or zero id names no row - never the install slot");
        out_reset(); p4_queue_dl_verb(SOCK, "cancel", 8);
        ck(strstr(g_out, "409") && strstr(g_out, "not_current_job"), "a X on another job's row cancels nothing");
        out_reset(); p4_queue_dl_verb(SOCK, "retry", 7);
        ck(strstr(g_out, "A download is started again from its tile") != NULL, "Retry is refused in words");
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 7);
        ck(strstr(g_out, "\"dismissed\":true") != NULL, "Dismiss hides the row");
        out_reset(); p4_queue_route(SOCK); dump("queue2");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump("payloads_dismissed");
        g_dlj_dismissed = 0;
        /* an archive holding a package: the release note beside what it held */
        put(HB_DIR "/rel.zip", "PK", 2);
        char zsha[72];
        sha_of(HB_DIR "/rel.zip", zsha);
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj_prev = g_dlj;
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 8;
        g_dlj.active = 1;
        snprintf(g_dlj.item, sizeof(g_dlj.item), "rarch");
        snprintf(g_dlj.path, sizeof(g_dlj.path), "test:%s", HB_DIR "/rel.zip");
        snprintf(g_dlj.final, sizeof(g_dlj.final), "%s", HB_DIR "/dl.zip");
        snprintf(g_dlj.digest, sizeof(g_dlj.digest), "%s", zsha);
        snprintf(g_dlj.tag, sizeof(g_dlj.tag), "rarch-v1.22.2-15");
        g_dlj.archive = 1;
        pthread_mutex_unlock(&g_dlj_lock);
        g_mid_doc = "payloads_unpacking";             /* A1 while it is still unpacking */
        g_ar_hook = mid_dump;
        p4_dlj_thread(NULL);
        {
            char tg[160];
            dl_taken_version(HB_DIR, "inner.pkg", tg, sizeof(tg));
            ck(!strcmp(tg, "rarch-v1.22.2-15") && has(HB_DIR "/.inner.pkg.ver", zsha),
               "an archive's package carries the release note beside IT (B2), with the archive's sha");
        }
        ck(fsz(HB_DIR "/dl.zip") < 0 && fsz(HB_DIR "/.dl.zip.ver") < 0 &&
           !strcmp(g_dlj.path + strlen(g_dlj.path) - 9, "inner.pkg") && !strcmp(g_dlj.outcome, "downloaded"),
           "...the archive is gone, no note was left for it, and the job's path is the package");
        unlink(HB_DIR "/rel.zip");
        unlink(HB_DIR "/inner.pkg");
        unlink(HB_DIR "/.inner.pkg.ver");
    }

    printf("== the console-dl row's word, its ending and its dismiss (CONTRACT 0.7) ==\n");
    {
        static p4_dlj_t keep_cur, keep_prev;
        char s1[20], s2[20], s3[20], s4[20], u2[20], u3[20];
        pthread_mutex_lock(&g_dlj_lock);
        keep_cur = g_dlj;
        keep_prev = g_dlj_prev;
        int keep_dis = g_dlj_dismissed;
        /* a download the owner canceled: it ends "idle" here, and A1 says the PS5's word */
        memset(&g_dlj_prev, 0, sizeof(g_dlj_prev));
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj_dismissed = 0;
        g_dlj.id = 20;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        snprintf(g_dlj.tag, sizeof(g_dlj.tag), "1.18");
        snprintf(g_dlj.path, sizeof(g_dlj.path), "cancel:");
        snprintf(g_dlj.final, sizeof(g_dlj.final), "%s", PB_DIR "/canceled.elf");
        snprintf(g_dlj.pm_file, sizeof(g_dlj.pm_file), "ftpsrv-ps4.elf");
        g_dlj.apply = 1;
        p4_job_step_in(&g_dlj, "download", "", "doing", "");
        pthread_mutex_unlock(&g_dlj_lock);
        p4_dlj_thread(NULL);
        ck(!strcmp(g_dlj.state, "idle") && !g_dlj.active && g_dlj.ended > 0 && fsz(PB_DIR "/canceled.elf") < 0,
           "(a canceled download ends idle on this console and leaves nothing behind)");
        {
            /* ITS STEP SAYS "Canceled", as the PS5's dl_worker says it, never the failure sentence:
               the owner's own X is not a download that did not finish */
            int k = -1;
            for (int i = 0; i < g_dlj.nsteps; i++) if (!strcmp(g_dlj.steps[i].k, "download")) k = i;
            ck(k >= 0 && !strcmp(g_dlj.steps[k].state, "error") && !strcmp(g_dlj.steps[k].msg, "Canceled") &&
               !g_dlj.outcome[0],
               "...its download step says Canceled, as the PS5's does, and the job has no outcome");
        }
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump("payloads_cancel");
        out_reset(); p4_queue_route(SOCK); dump("queue_cancel");
        out_reset(); p4_dlstatus_route(SOCK);
        ck(strstr(g_out, "\"state\":\"idle\"") != NULL,
           "...and /api/download/status keeps that word, which the page's job watch reads");

        /* A DOWNLOAD THAT FAILED: A1's `err` is this console's own sentence and `n` the file it was
           landing under, as the PS5 sends them (CONTRACT 0.7.1) - here bytes that are not the
           release's (a digest of zeros) */
        pthread_mutex_lock(&g_dlj_lock);
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 19;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        snprintf(g_dlj.name, sizeof(g_dlj.name), "ftpsrv-bad.elf");
        snprintf(g_dlj.tag, sizeof(g_dlj.tag), "1.19");
        snprintf(g_dlj.path, sizeof(g_dlj.path), "test:%s", SHOP_DATA_DIR "/src/new.elf");
        snprintf(g_dlj.final, sizeof(g_dlj.final), "%s", PB_DIR "/ftpsrv-bad.elf");
        memset(g_dlj.digest, '0', 64);
        snprintf(g_dlj.pm_file, sizeof(g_dlj.pm_file), "ftpsrv-ps4.elf");
        g_dlj.apply = 1;
        p4_job_step_in(&g_dlj, "download", "", "doing", "");
        pthread_mutex_unlock(&g_dlj_lock);
        g_mid_doc = "payloads_running";               /* A1 while the same job is still downloading */
        g_dl_hook = mid_dump;
        p4_dlj_thread(NULL);
        ck(!strcmp(g_dlj.state, "error") && !g_dlj.active && g_dlj.ended > 0 && fsz(PB_DIR "/ftpsrv-bad.elf") < 0,
           "(a download that is not the release's bytes ends in error on this console and is not kept)");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump("payloads_error");

        /* A DOWNLOAD THE TRANSPORT GAVE UP ON reads plain in every Queue, as the PS5's (dl_worker): its
           raw words go to the log, whole, and the brackets of its sentence get them made plain. The
           first three are worded as github_lane.h's https_download worded them before 3.99.5, the
           fourth as the PS5's transport does, and the last as the lane words a failed step now - a
           sentence, which is kept whole. */
        {
            static const char *const RAW[5][2] = {
                { "send=0x8095f006", "payloads_fail_code" },
                { "the connection dropped at 1234 bytes (0x80431234)", "payloads_fail_drop" },
                { "open=0x2", "payloads_fail_open" },
                { "cannot write /mnt/usb0/homebrews/ftpsrv-fail.elf.part", "payloads_fail_path" },
                { "this console could not open a connection to that site - try again in a moment",
                  "payloads_fail_words" },
            };
            for (int f = 0; f < 5; f++) {
                pthread_mutex_lock(&g_dlj_lock);
                memset(&g_dlj, 0, sizeof(g_dlj));
                g_dlj.id = 30 + f;
                g_dlj.active = 1;
                snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
                snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
                snprintf(g_dlj.title, sizeof(g_dlj.title), "FTP server");
                snprintf(g_dlj.name, sizeof(g_dlj.name), "ftpsrv-fail.elf");
                snprintf(g_dlj.tag, sizeof(g_dlj.tag), "1.19");
                snprintf(g_dlj.path, sizeof(g_dlj.path), "fail:%s", RAW[f][0]);
                snprintf(g_dlj.final, sizeof(g_dlj.final), "%s", PB_DIR "/ftpsrv-fail.elf");
                snprintf(g_dlj.pm_file, sizeof(g_dlj.pm_file), "ftpsrv-ps4.elf");
                g_dlj.apply = 1;
                p4_job_step_in(&g_dlj, "download", "", "doing", "");
                pthread_mutex_unlock(&g_dlj_lock);
                pthread_mutex_lock(&g_log_lock);
                g_log_n = 0;
                g_log[0] = 0;
                pthread_mutex_unlock(&g_log_lock);
                p4_dlj_thread(NULL);
                char said[200];
                snprintf(said, sizeof(said), "fetch: the download did not finish: %s\n", RAW[f][0]);
                pthread_mutex_lock(&g_log_lock);
                int logged = strstr(g_log, said) != NULL;
                pthread_mutex_unlock(&g_log_lock);
                ck(!strcmp(g_dlj.state, "error") && !g_dlj.active && fsz(PB_DIR "/ftpsrv-fail.elf") < 0 && logged,
                   f == 0 ? "a download the transport gave up on ends in error, keeps nothing, and logs the "
                            "transport's raw words whole"
                          : "...and so does each other way the transport words a failure");
                out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump(RAW[f][1]);
                if (f == 0) { out_reset(); p4_queue_route(SOCK); dump("queue_fail_code"); }
            }
        }

        /* HOW IT ENDED MOVES THE REPAINT SIGNAL. Each change below alone: a step's state in place
           (its words stay "", or the words, which sig also folds, would move it with the state left
           out of the fold - a plain dlj_step("download", "done", "") changes the state only), the
           thread letting go (a cancel's word and outcome are the same before and after, and an
           install running beside it keeps `busy` at 1), the outcome and `next` of a job whose word
           is already "done". The worker settles first, so nothing else moves between two answers. */
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        wait_worker();
        pthread_mutex_lock(&g_job_lock);
        g_job.active = 1;
        snprintf(g_job.state, sizeof(g_job.state), "downloading");
        pthread_mutex_unlock(&g_job_lock);
        pthread_mutex_lock(&g_dlj_lock);
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 21;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "idle");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        g_dlj.done = g_dlj.total = 10;
        p4_job_step_in(&g_dlj, "download", "", "doing", "");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s1, sizeof(s1));
        pthread_mutex_lock(&g_dlj_lock);
        int nst0 = g_dlj.nsteps;
        p4_job_step_in(&g_dlj, "download", "", "error", "");
        int same0 = nst0 == 1 && g_dlj.nsteps == 1 && !strcmp(g_dlj.steps[0].k, "download") &&
                    !strcmp(g_dlj.steps[0].state, "error") && !g_dlj.steps[0].msg[0];
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s2, sizeof(s2));
        ck(same0 && s1[0] && s2[0] && strcmp(s1, s2),
           "a step's state changed in place - no step added, no word changed - moves the repaint signal");
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj.active = 0;
        g_dlj.ended = (long long)time(NULL);
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s3, sizeof(s3));
        ck(s3[0] && strcmp(s2, s3) && strstr(g_out, "\"busy\":1,"),
           "...and so does the thread letting go, with the word, the outcome and `busy` unchanged");
        pthread_mutex_lock(&g_job_lock);
        memset(&g_job, 0, sizeof(g_job));
        pthread_mutex_unlock(&g_job_lock);
        pthread_mutex_lock(&g_dlj_lock);
        snprintf(g_dlj.state, sizeof(g_dlj.state), "done");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s4, sizeof(s4));
        out_str("usig", u2, sizeof(u2));
        pthread_mutex_lock(&g_dlj_lock);
        snprintf(g_dlj.outcome, sizeof(g_dlj.outcome), "staged");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s1, sizeof(s1));
        ck(s1[0] && strcmp(s4, s1), "...and the outcome a job was given as it ended");
        pthread_mutex_lock(&g_dlj_lock);
        snprintf(g_dlj.next, sizeof(g_dlj.next), "restart-console");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s2, sizeof(s2));
        out_str("usig", u3, sizeof(u3));
        ck(s2[0] && strcmp(s1, s2), "...and what is left to do (`next`)");
        ck(!strcmp(u2, u3), "...none of which is the update check's (usig stays)");
        /* A STEP GIVEN NEW WORDS IN PLACE - the same step, the same state, no step added - as a second
           partner posted through POST /api/payloads/step gives it: every ?sig= reader, every PC
           mirroring the job, must see the new words. The PS5 folds them too. */
        pthread_mutex_lock(&g_dlj_lock);
        p4_job_step_in(&g_dlj, "partners", "PS5", "done", "RetroArch cores 1.22.0 are on the PS5");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s3, sizeof(s3));
        out_str("usig", u2, sizeof(u2));
        pthread_mutex_lock(&g_dlj_lock);
        int nst = g_dlj.nsteps;
        p4_job_step_in(&g_dlj, "partners", "PS5", "done", "RetroArch cores 1.22.2 are on the PS5");
        int same = g_dlj.nsteps == nst;
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); out_str("sig", s4, sizeof(s4));
        out_str("usig", u3, sizeof(u3));
        ck(same && s3[0] && s4[0] && strcmp(s3, s4),
           "a step given new words in place - the same step and state, no step added - moves the repaint signal");
        ck(same && u2[0] && !strcmp(u2, u3), "...and leaves the update check's (usig) as it was");

        /* A RUNNING JOB'S DISMISS IS KEPT, and its row and A1's job stay until it stops */
        pthread_mutex_lock(&g_dlj_lock);
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 22;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 22);
        ck(strstr(g_out, "\"dismissed\":true") && g_dlj_dismissed == 22, "a dismiss of a running download is answered and kept");
        out_reset(); p4_queue_route(SOCK);
        ck(strstr(g_out, "\"id\":\"console-dl-22\"") != NULL,
           "...but its row stays while it runs - no window loses a download that is still going");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        ck(strstr(g_out, "\"job\":{\"id\":22,") != NULL, "...and so does A1's job, so every PC goes on mirroring it");
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj.active = 0;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "done");
        g_dlj.ended = (long long)time(NULL);
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_queue_route(SOCK);
        ck(!strstr(g_out, "console-dl-22"), "once it has stopped, the dismissed row is gone");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        ck(strstr(g_out, "\"job\":null") != NULL,
           "...and A1 says job:null, so a dismiss on the console reaches every PC's mirror");

        /* A STALE ROW'S DISMISS: the next job, 23, ended and was dismissed; then a dismiss of 22
           arrives from a row a PC had not repolled */
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj_prev = g_dlj;
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 23;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "done");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "nanodns");
        g_dlj.ended = (long long)time(NULL);
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 23);
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 22);
        ck(strstr(g_out, "\"dismissed\":true") && g_dlj_dismissed == 23,
           "a stale row's dismiss is answered as done and changes nothing");
        out_reset(); p4_queue_route(SOCK);
        ck(!strstr(g_out, "console-dl-23"), "...so the row dismissed after it does not come back");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        ck(strstr(g_out, "\"job\":null") != NULL, "...in A1 either");

        /* ACROSS A PLAIN FETCH (no item) A1 reports the last payloads job, and that is the row shown */
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj_dismissed = 0;
        g_dlj_prev = g_dlj;
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 24;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        pthread_mutex_unlock(&g_dlj_lock);
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        ck(strstr(g_out, "\"job\":{\"id\":23,") != NULL, "(across a plain fetch A1 still reports the last payloads job)");
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 24);
        ck(strstr(g_out, "\"dismissed\":true") && g_dlj_dismissed == 0,
           "a dismiss naming a job no row shows (a plain fetch) records nothing");
        out_reset(); p4_queue_dl_verb(SOCK, "dismiss", 23);
        ck(g_dlj_dismissed == 23, "...and the last payloads job's own dismiss is taken");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        ck(strstr(g_out, "\"job\":null") != NULL, "...so A1 drops it");

        /* CLEAR FINISHED: a finished download's row goes, a running one stays */
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj_dismissed = 0;
        memset(&g_dlj, 0, sizeof(g_dlj));
        g_dlj.id = 25;
        g_dlj.active = 1;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "downloading");
        snprintf(g_dlj.item, sizeof(g_dlj.item), "ftpsrv-ps4");
        pthread_mutex_unlock(&g_dlj_lock);
        ck(p4_dismiss_ended_job() == 0 && g_dlj_dismissed == 0, "Clear finished leaves a running download's row alone");
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj.active = 0;
        snprintf(g_dlj.state, sizeof(g_dlj.state), "done");
        g_dlj.ended = (long long)time(NULL);
        pthread_mutex_unlock(&g_dlj_lock);
        ck(p4_dismiss_ended_job() == 1 && g_dlj_dismissed == 25, "...and clears a finished one's");
        out_reset(); p4_queue_route(SOCK);
        ck(!strstr(g_out, "console-dl-25"), "...whose row is then gone");

        pthread_mutex_lock(&g_dlj_lock);
        g_dlj = keep_cur;
        g_dlj_prev = keep_prev;
        g_dlj_dismissed = keep_dis;
        pthread_mutex_unlock(&g_dlj_lock);
    }

    printf("== the write routes (C4): apply, record, taken, step ==\n");
    {
        char q[700];
        wipe(GH_PAYLOAD_DIR);
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        put(PB_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        unlink(JOURNAL_PATH);
        snprintf(q, sizeof(q), "/api/payloads/apply?name=ftpsrv.elf&tag=1.18&sha=%s&by=bundle&host=PC1", sha_new);
        out_reset(); p4_apply_route(SOCK, q, 1); dump("apply1");
        ck(has(PB_DIR "/.ftpsrv.ver", "by=console") && !has(PB_DIR "/.ftpsrv.ver", "by=bundle"),
           "apply's by=bundle is read as console: only a press signs a delivery");
        ck(journal_name(sha_new, v, sizeof(v)) && !strcmp(v, "1.18") && has(GH_FTP, "1.17 FROM A PRESS"),
           "...the journal names it and GoldHEN's copy is replaced");
        /* 4.0.4 (C1): the bundle's bytes sent under another release's tag are recorded under the table's name */
        {
            put(PB_FTP, (const char *)tb_ftp, sizeof(tb_ftp) - 1);
            snprintf(q, sizeof(q), "/api/payloads/apply?name=ftpsrv.elf&tag=1.16.2-ng&sha=@SHA_FTP@&by=pc");
            out_reset(); p4_apply_route(SOCK, q, 1); dump("apply404");
            ck(has(PB_DIR "/.ftpsrv.ver", "1.16-ng-stable\n@SHA_FTP@\nby=pc") && !has(PB_DIR "/.ftpsrv.ver", "1.16.2-ng") &&
               journal_name("@SHA_FTP@", v, sizeof(v)) && !strcmp(v, "1.16-ng-stable"),
               "C1: apply of 1.16-ng-stable's bytes under the tag 1.16.2-ng records them as 1.16-ng-stable - the note and the journal");
            snprintf(q, sizeof(q), "/api/payloads/record?sha=@SHA_FTP@&tag=1.16.2-ng&name=ftpsrv.elf&by=pc");
            out_reset(); p4_record_route(SOCK, q);
            ck(strstr(g_out, "\"ok\":true") && journal_name("@SHA_FTP@", v, sizeof(v)) && !strcmp(v, "1.16-ng-stable"),
               "C1: ...and a PC that teaches that name is recorded the table's");
            put(PB_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
            snprintf(q, sizeof(q), "/api/payloads/apply?name=ftpsrv.elf&tag=1.18&sha=%s&by=pc&host=PC1", sha_new);
            out_reset(); p4_apply_route(SOCK, q, 1);
        }
        snprintf(q, sizeof(q), "/api/payloads/apply?name=ftpsrv.elf&restart=1&explicit=1");
        out_reset(); p4_apply_route(SOCK, q, 1); dump("apply2");
        snprintf(q, sizeof(q), "/api/payloads/apply?name=ftpsrv.elf&pm=nanodns.elf");
        out_reset(); p4_apply_route(SOCK, q, 1);
        ck(strstr(g_out, "400") && strstr(g_out, "bad_name"), "pm naming another payload's copy: 400 bad_name");
        snprintf(q, sizeof(q), "/api/payloads/apply?name=ftpsrv.elf&sha=%s", sha_old);
        char before[400] = {0};
        { long n2 = 0; char *d = slurp(PB_DIR "/.ftpsrv.ver", &n2); if (d) snprintf(before, sizeof(before), "%s", d); free(d); }
        out_reset(); p4_apply_route(SOCK, q, 1);
        ck(strstr(g_out, "409") && strstr(g_out, "sha_mismatch") && same_text(PB_DIR "/.ftpsrv.ver", before),
           "a sha that is not the file's: 409 sha_mismatch and nothing written");
        put(PB_DIR "/junk.elf", "PK\x03\x04", 4);
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=junk.elf", 1);
        ck(strstr(g_out, "409") && strstr(g_out, "not_elf"), "a file that is not an ELF: 409 not_elf");
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=missing.elf", 1);
        ck(strstr(g_out, "404") && strstr(g_out, "no_such_file"), "a file that is not there: 404 no_such_file");
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=../x.elf", 1);
        ck(strstr(g_out, "400") && strstr(g_out, "bad_name"), "a name that could be a path: 400 bad_name");
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=ftpsrv&stage=0&restart=1&explicit=1", 1);
        dump("apply3");
        ck(same_text(PB_DIR "/.ftpsrv.ver", before), "stage=0 (a Restart press) writes no note");
        /* record */
        out_reset(); p4_record_route(SOCK, "/api/payloads/record?sha=abc&tag=x");
        ck(strstr(g_out, "400") && strstr(g_out, "bad_sha"), "record: a sha that is not one is refused");
        snprintf(q, sizeof(q), "/api/payloads/record?sha=%s&name=ftpsrv.elf", sha_unk);
        out_reset(); p4_record_route(SOCK, q);
        ck(strstr(g_out, "bad_tag") != NULL, "record: no tag, no line");
        snprintf(q, sizeof(q), "/api/payloads/record?sha=%s&tag=v-pc&name=ftpsrv-ps4.elf&by=pc&host=X", sha_unk);
        out_reset(); p4_record_route(SOCK, q);
        ck(strstr(g_out, "\"ok\":true") && journal_name(sha_unk, v, sizeof(v)) && !strcmp(v, "v-pc"),
           "record: the PC teaches a name (A9)");
        snprintf(q, sizeof(q), "/api/payloads/record?sha=%s&tag=Alpha-2&name=CUSA12345/eboot.bin", sha_old);
        out_reset(); p4_record_route(SOCK, q);
        ck(has(JOURNAL_PATH, " cusa12345 pc "), "record: an eboot's stem is its lowercase title id");
        snprintf(q, sizeof(q), "/api/payloads/record?ran=1&path=%s&name=ftpsrv.elf", PB_FTP);
        out_reset(); p4_record_route(SOCK, q);
        pms_ran r;
        ck(strstr(g_out, "\"ok\":true") && ran_read("ftpsrv", &r) && !strcmp(r.by, "pc") && !strcmp(r.sha, sha_new),
           "record ran=1: a ran record by=pc for the file's own bytes");
        out_reset(); p4_record_route(SOCK, "/api/payloads/record?ran=1&path=/data/nothing.elf");
        ck(strstr(g_out, "bad_path") != NULL, "record ran=1 of a file that is not there: bad_path");
        snprintf(q, sizeof(q), "/api/payloads/record?ran=1&path=%s&name=.x.elf", PB_FTP);
        out_reset(); p4_record_route(SOCK, q);
        ck(strstr(g_out, "400") && strstr(g_out, "bad_name") && strstr(g_out, "send it again"),
           "record ran=1 under a name no record can have: bad_name, and what to do");
        /* taken */
        out_reset(); p4_taken_route(SOCK, "/api/payloads/taken?tid=CUSA12345");
        ck(strstr(g_out, "400") && strstr(g_out, "bad_tag"), "taken with neither a tag nor a sha writes nothing");
        out_reset(); p4_taken_route(SOCK, "/api/payloads/taken?tid=../../x&tag=v1");
        ck(strstr(g_out, "bad_tid") != NULL, "taken: a title id or nothing");
        out_reset(); p4_taken_route(SOCK, "/api/payloads/taken?tid=CUSA54321&tag=v3.0&by=slot");
        ck(strstr(g_out, "\"ok\":true") && has(TAKEN_DIR "/.cusa54321.ver", "v3.0\n\nby=console"),
           "taken: written lowercase, by=slot read as console");
        /* step */
        pthread_mutex_lock(&g_dlj_lock);
        int jid = g_dlj.id;
        int had = g_dlj.nsteps;
        pthread_mutex_unlock(&g_dlj_lock);
        snprintf(q, sizeof(q), "/api/payloads/step?job=%d&k=install&state=done&console=PS4&msg=Installed", jid);
        out_reset(); p4_step_route(SOCK, q);
        pthread_mutex_lock(&g_dlj_lock);
        int got = g_dlj.nsteps == had + 1 && !strcmp(g_dlj.steps[had].console, "ps4");
        pthread_mutex_unlock(&g_dlj_lock);
        ck(strstr(g_out, "\"ok\":true") && got, "step: added, its console lowercased");
        out_reset(); p4_step_route(SOCK, q);
        pthread_mutex_lock(&g_dlj_lock);
        got = g_dlj.nsteps == had + 1;
        pthread_mutex_unlock(&g_dlj_lock);
        ck(got, "...and the same step on the same console replaces itself");
        snprintf(q, sizeof(q), "/api/payloads/step?job=%d&k=bogus&state=done", jid);
        out_reset(); p4_step_route(SOCK, q);
        ck(strstr(g_out, "bad_step") != NULL, "a step word this console does not record: refused");
        out_reset(); p4_step_route(SOCK, "/api/payloads/step?job=999&k=install&state=done");
        ck(strstr(g_out, "404") && strstr(g_out, "no_such_job"), "a job that is not this console's: 404");
        snprintf(q, sizeof(q), "/api/payloads/step?job=7&k=data&state=done");
        out_reset(); p4_step_route(SOCK, q);
        ck(strstr(g_out, "\"ok\":true") != NULL, "the PHB job before the current one still takes its steps");
        const char *ks[] = { "lines", "data", "partners", "helpers", "extras", "deliver", "note", "stage",
                             "restart", "unpack", "download", "install", NULL };
        int refused = 0;
        for (int i = 0; ks[i]; i++) {
            snprintf(q, sizeof(q), "/api/payloads/step?job=%d&k=%s&state=done&console=c%d", jid, ks[i], i);
            out_reset(); p4_step_route(SOCK, q);
            if (strstr(g_out, "too_many_steps")) refused = 1;
        }
        ck(refused, "a step past the twelfth answers 409 too_many_steps, never ok");
    }

    printf("== Run (B4 guard): never a second instance, never a downgrade of GoldHEN's copy ==\n");
    {
        unlink(JOURNAL_PATH);
        wipe(GH_PAYLOAD_DIR);
        wipe(RAN_DIR);
        put(PB_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        put(GH_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        journal_add(sha_new, "ftpsrv", "pc", 5, "1.17");
        g_gh_calls = 0;
        out_reset(); p4_load_send(SOCK, PB_FTP, "ftpsrv", "ftpsrv.elf", NULL);
        dump("load1");
        ck(g_gh_calls == 1 && !strcmp(g_gh_last, GH_FTP) && has(PB_FTP, "OLD 1.15"),
           "GoldHEN holds a newer build: it is sent as it is, and PB_DIR's older one is not staged");
        pms_ran r;
        ck(ran_read("ftpsrv", &r) && !strcmp(r.sha, sha_new) && !strcmp(r.by, "run"),
           "...and the ran record names what was really started");
        put(PB_FTP, FTP_NEW, sizeof(FTP_NEW) - 1);
        put(GH_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        out_reset(); p4_load_send(SOCK, PB_FTP, "ftpsrv", "ftpsrv.elf", NULL);
        dump("load2");
        ck(!strcmp(g_gh_last, PB_FTP) && has(GH_FTP, "1.17 FROM A PRESS"),
           "PB_DIR holds the newer: GoldHEN's copy is brought up to it, and it is sent");
        put(GH_FTP, FTP_UNK, sizeof(FTP_UNK) - 1);
        out_reset(); p4_load_send(SOCK, PB_FTP, "ftpsrv", "ftpsrv.elf", NULL);
        dump("load3");
        ck(!strcmp(g_gh_last, GH_FTP) && has(GH_FTP, "SOMEBODY"),
           "a GoldHEN copy nobody can name is sent as it is (slot-unknown)");
        unlink(JOURNAL_PATH);
        /* NO SECOND INSTANCE (B4/C4): what Run asks before it loads anything */
        wipe(RAN_DIR);
        g_dials = 0;
        g_9090 = 0;
        ck(!p4_load_running("ftpsrv", 0),
           "ftpsrv with no ran record of this boot is not running (GoldHEN's FTP proves nothing): Run loads it");
        ran_write("ftpsrv", sha_new, PB_FTP, "run");
        ck(p4_load_running("ftpsrv", 0), "...with one, Run loads nothing and answers already_running");
        ck(p4_load_running("ftpsrv", 9090) && g_9090 == 0, "...and a port= changes nothing for a bundled stem");
        g_nudp = 1; g_udp[0] = 53;
        ck(p4_load_running("nanodns", 0), "nanodns by its UDP port being taken");
        g_nudp = 0;
        g_nopen = 1; g_open[0] = 8770;
        ck(p4_load_running("ps4mount", 8770), "a stem this build does not carry, its named port answering: running");
        ck(!p4_load_running("ps4mount", 0), "...with no port named: unknown, so it loads as it always has");
        int d0 = g_dials;
        ck(!p4_load_running("ps4mount", 9090) && !p4_load_running("ps4mount", 2121) &&
           !p4_load_running("ps4mount", 1337) && !p4_load_running("ps4mount", 70000) && g_dials == d0 &&
           g_9090 == 0, "port=9090, GoldHEN's 2121 and 1337, or no port at all: never dialled, never proof");
        g_nopen = 0;
        wipe(RAN_DIR);
    }

    printf("== 4.0.0 B4/E5: Run and the publish take a payload only - the ELF gate, a .bin, the known-sha rule ==\n");
    {
        /* an ELF header of a given class, type and machine, then `tail` */
        static unsigned char eh[96];
        #define PUT_ELF(path, cls, typ, mach, tail) do { \
            memset(eh, 0, sizeof(eh)); memcpy(eh, "\x7f" "ELF", 4); \
            eh[4] = (unsigned char)(cls); eh[5] = 1; eh[6] = 1; \
            eh[16] = (unsigned char)((typ) & 0xFF); eh[17] = (unsigned char)((typ) >> 8); \
            eh[18] = (unsigned char)((mach) & 0xFF); eh[19] = (unsigned char)((mach) >> 8); \
            memcpy(eh + 64, tail, strlen(tail) < 32 ? strlen(tail) : 32); \
            put(path, eh, sizeof(eh)); } while (0)
        #define RAW_KNOWN "\xEB\x3E RAW KNOWN PAYLOAD 1.0"
        #define RAW_UNK   "\xEB\x3E SOMEBODY'S RAW BYTES"
        char nt[PMS_NOTE_MAX + 1], rsha[72];
        wipe(GH_PAYLOAD_DIR);
        wipe(RAN_DIR);
        g_9090 = 0;

        /* Run: an ELF named .bin, by its stem or by its name */
        put(PB_DIR "/elfbin.bin", P4E " ELF UNDER A BIN NAME", sizeof(P4E " ELF UNDER A BIN NAME") - 1);
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=elfbin.bin");
        ckw(g_gh_calls == 1 && !strcmp(g_gh_last, PB_DIR "/elfbin.bin") && strstr(out_body(), "\"ok\":true"),
            "Run: an ELF payload named .bin in our folder is found by its stem and handed to the loader", out_body());
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=elfbin");
        ck(g_gh_calls == 1 && !strcmp(g_gh_last, PB_DIR "/elfbin.bin"), "...asked for as elfbin too: one stem");

        /* Run: a raw .bin the catalogue knows by its sha */
        put(PB_DIR "/rawkn.bin", RAW_KNOWN, sizeof(RAW_KNOWN) - 1);
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawkn.bin");
        ckw(g_gh_calls == 1 && !strcmp(g_gh_last, PB_DIR "/rawkn.bin") && strstr(out_body(), "\"ok\":true"),
            "Run: a raw .bin whose sha PAYLOAD_KNOWN names is handed to the loader", out_body());

        /* Run: a raw .bin nothing can name */
        put(PB_DIR "/rawunk.bin", RAW_UNK, sizeof(RAW_UNK) - 1);
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawunk.bin");
        ckw(g_gh_calls == 0 && strstr(g_out, "409 Conflict") && strstr(out_body(), "\"error\":\"unknown-raw-payload\"") &&
            strstr(out_body(), "\"message\":\"This raw payload is not one this app recognises, so it was not started.") &&
            fsz(GH_PAYLOAD_DIR "/rawunk.bin") < 0 && g_9090 == 0,
            "Run: a raw .bin nothing can name - 409 unknown-raw-payload, nothing sent, nothing published", out_body());
        pms_ran rr;
        ck(!ran_read("rawunk", &rr), "...and no ran record says it was started");

        /* Run: a raw .bin a catalogued delivery's note names - by the console's own job, or the PC's */
        put(PB_DIR "/rawnote.bin", RAW_UNK " (delivered)", sizeof(RAW_UNK " (delivered)") - 1);
        sha_of(PB_DIR "/rawnote.bin", rsha);
        pms_note_format(nt, sizeof(nt), "v1.0", rsha, "console", 7, NULL, NULL);
        dl_take_note(PB_DIR, "rawnote.bin", nt);
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawnote.bin");
        ckw(g_gh_calls == 1 && !strcmp(g_gh_last, PB_DIR "/rawnote.bin"),
            "Run: a raw .bin whose PB_DIR note (a tag, by=console) names exactly its sha is handed to the loader", out_body());
        pms_note_format(nt, sizeof(nt), "v1.0", rsha, "pc", 7, NULL, NULL);
        dl_take_note(PB_DIR, "rawnote.bin", nt);
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawnote.bin");
        ck(g_gh_calls == 1, "...and the PC's apply note (by=pc) the same");
        pms_note_format(nt, sizeof(nt), "v1.0", rsha, "phone", 7, NULL, NULL);
        dl_take_note(PB_DIR, "rawnote.bin", nt);
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawnote.bin");
        ck(g_gh_calls == 0 && strstr(out_body(), "unknown-raw-payload"),
           "...but a note by=phone is no catalogued delivery: refused");
        pms_note_format(nt, sizeof(nt), "v1.0", sha_new, "console", 7, NULL, NULL);
        dl_take_note(PB_DIR, "rawnote.bin", nt);
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawnote.bin");
        ck(g_gh_calls == 0 && strstr(out_body(), "unknown-raw-payload"),
           "...nor a note that names other bytes: refused");
        pms_note_format(nt, sizeof(nt), "", rsha, "console", 7, NULL, NULL);
        dl_take_note(PB_DIR, "rawnote.bin", nt);
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawnote.bin");
        ck(g_gh_calls == 0 && strstr(out_body(), "unknown-raw-payload"),
           "...nor a note with no release tag: refused");
        {
            char np[800];
            dl_note_path(PB_DIR, "rawnote.bin", np, sizeof(np));
            unlink(np);
        }

        /* Run: the size rule and the ELF gate */
        put_big(PB_DIR "/bigraw.bin", 9LL << 20, "\xEB\x3E big", 0);
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=bigraw.bin");
        ckw(g_gh_calls == 0 && strstr(g_out, "409 Conflict") && strstr(out_body(), "\"error\":\"not_an_elf\""),
            "Run: a raw .bin of 9 MiB is no payload - 409 not_an_elf, nothing sent", out_body());
        unlink(PB_DIR "/bigraw.bin");
        PUT_ELF(PB_DIR "/plugx.elf", 2, 0xFE18, 0x3E, "a plugin");
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=plugx.elf");
        ckw(g_gh_calls == 0 && strstr(out_body(), "\"error\":\"elf_not_payload\"") &&
            strstr(out_body(), "This is a plugin, not a payload, so it was not started."),
            "Run: an SCE module (e_type 0xFE18) - 409 elf_not_payload with the plugin sentence, nothing sent", out_body());
        PUT_ELF(PB_DIR "/armx.elf", 2, 2, 0xB7, "an arm64 program");
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=armx.elf");
        ckw(g_gh_calls == 0 && strstr(out_body(), "\"error\":\"elf_wrong_arch\"") &&
            strstr(out_body(), "This program is not built for a PlayStation"),
            "Run: an ELF for another machine (e_machine 0xB7) - 409 elf_wrong_arch, nothing sent", out_body());
        PUT_ELF(PB_DIR "/dynx.elf", 2, 3, 0x3E, "a PIE payload");
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=dynx.elf");
        ck(g_gh_calls == 1 && !strcmp(g_gh_last, PB_DIR "/dynx.elf"), "Run: ET_DYN x86-64 is a payload - sent");
        put(PB_DIR "/junkx.elf", "PK\x03\x04 not an elf", 18);
        g_gh_calls = 0;
        out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=junkx.elf");
        ck(g_gh_calls == 0 && strstr(out_body(), "\"error\":\"not_an_elf\""),
           "Run: no ELF under an .elf name is no payload - 409 not_an_elf");
        ck(g_9090 == 0, "...and through all of it :9090 was never dialled - the POST (a stub here) is the only contact");

        /* Run: GoldHEN's copy is a plugin, PB_DIR's a payload no newer by number - PB_DIR's goes */
        wipe(RAN_DIR);
        put(PB_FTP, FTP_OLD, sizeof(FTP_OLD) - 1);
        PUT_ELF(GH_FTP, 2, 0xFE18, 0x3E, "FTPSRV PLUGIN");
        g_gh_calls = 0;
        out_reset(); p4_load_send(SOCK, PB_FTP, "ftpsrv", "ftpsrv.elf", NULL);
        ckw(g_gh_calls == 1 && !strcmp(g_gh_last, PB_FTP) && !strstr(out_body(), "slot-unknown"),
            "Run: when GoldHEN's copy is no payload, PB_DIR's vetted copy is what starts - never the plugin", out_body());
        wipe(RAN_DIR);

        /* the publish: a raw .bin under its own .bin name; never raw bytes under .elf, never a plugin */
        wipe(GH_PAYLOAD_DIR);
        put(SHOP_DATA_DIR "/src/raw.bin", RAW_UNK, sizeof(RAW_UNK) - 1);
        ck(p4_publish_keep_ran(SHOP_DATA_DIR "/src/raw.bin", "rawpub.bin", NULL, "rawpub", P4_PUB_NO_INFER) == 0 &&
           has(GH_PAYLOAD_DIR "/rawpub.bin", "SOMEBODY'S RAW BYTES"),
           "the publish: a raw .bin under 8 MiB goes into GoldHEN's folder under its own .bin name");
        ck(p4_publish_keep_ran(SHOP_DATA_DIR "/src/raw.bin", "rawpub.elf", NULL, "rawpub", P4_PUB_NO_INFER) != 0 &&
           fsz(GH_PAYLOAD_DIR "/rawpub.elf") < 0,
           "...never under an .elf name: raw bytes the menu would call an ELF");
        PUT_ELF(SHOP_DATA_DIR "/src/plug.elf", 2, 0xFE18, 0x3E, "a plugin");
        ck(p4_publish_keep_ran(SHOP_DATA_DIR "/src/plug.elf", "plugpub.elf", NULL, "plugpub", P4_PUB_NO_INFER) != 0 &&
           fsz(GH_PAYLOAD_DIR "/plugpub.elf") < 0, "...a plugin is never published");
        PUT_ELF(SHOP_DATA_DIR "/src/arm.elf", 2, 2, 0xB7, "arm");
        ck(p4_publish_keep_ran(SHOP_DATA_DIR "/src/arm.elf", "armpub.elf", NULL, "armpub", P4_PUB_NO_INFER) != 0 &&
           fsz(GH_PAYLOAD_DIR "/armpub.elf") < 0, "...nor a program for another machine");
        put_big(SHOP_DATA_DIR "/src/big.bin", 9LL << 20, "\xEB\x3E big", 0);
        ck(p4_publish_keep_ran(SHOP_DATA_DIR "/src/big.bin", "bigpub.bin", NULL, "bigpub", P4_PUB_NO_INFER) != 0 &&
           fsz(GH_PAYLOAD_DIR "/bigpub.bin") < 0, "...nor a raw .bin of 9 MiB");
        unlink(SHOP_DATA_DIR "/src/big.bin");
        put(GH_PAYLOAD_DIR "/elfbin.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        ck(p4_publish_keep_ran(PB_DIR "/elfbin.bin", "elfbin.bin", NULL, "elfbin", P4_PUB_NO_INFER) == 0 &&
           has(GH_PAYLOAD_DIR "/elfbin.bin", "ELF UNDER A BIN NAME") && has(GH_PAYLOAD_DIR "/elfbin.elf", "OLD 1.15"),
           "...and a .bin keeps its own name even when an .elf of its stem is there (the .elf primary rule is the .elf copies')");
        char sn[256];
        gh_slot_name("elfbin", "elfbin.bin", sn, sizeof(sn));
        ck(!strcmp(sn, "elfbin.bin"), "gh_slot_name: a .bin's slot is its own name");
        gh_slot_name("elfbin", "elfbin-1.2.elf", sn, sizeof(sn));
        ck(!strcmp(sn, "elfbin.elf"), "...an .elf's is its stem's primary copy, as before");

        /* have[] and the A2 signature: a .bin in our folder is what Run would start, so it is listed
           and moves the signature */
        wait_worker();
        char sa[20], sb[20];
        g_ms += 3500;
        p4_payloads_sig(sa);
        put(PB_DIR "/rawkn.bin", RAW_KNOWN " ", sizeof(RAW_KNOWN " ") - 1);
        g_ms += 3500;
        p4_payloads_sig(sb);
        ck(strcmp(sa, sb) != 0, "a changed .bin in our folder moves the A2 signature");
        g_ms += 3500;
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        ckw(strstr(out_body(), "{\"n\":\"rawkn.bin\"") && strstr(out_body(), "{\"n\":\"elfbin.bin\""),
            "have[] lists a .bin in our folder (what Run would start)", out_body());
        unlink(PB_DIR "/elfbin.bin"); unlink(PB_DIR "/rawkn.bin"); unlink(PB_DIR "/rawunk.bin");
        unlink(PB_DIR "/rawnote.bin"); unlink(PB_DIR "/plugx.elf"); unlink(PB_DIR "/armx.elf");
        unlink(PB_DIR "/dynx.elf"); unlink(PB_DIR "/junkx.elf");
        wipe(GH_PAYLOAD_DIR);
        wipe(RAN_DIR);
        pl_gen_bump();
        g_ms += 3500;

        /* ---- 4.0.0 ---------------------------------- */
        printf("== apply's ELF gate ==\n");
        {
            unlink(JOURNAL_PATH);
            PUT_ELF(PB_DIR "/plugap.elf", 2, 0xFE18, 0x3E, "a plugin");
            sha_of(PB_DIR "/plugap.elf", rsha);
            out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=plugap.elf&tag=v9", 1);
            ckw(strstr(g_out, "400 Bad Request") && strstr(out_body(), "\"error\":\"elf_not_payload\"") &&
                strstr(out_body(), "\"why\":\"send_elf_not_payload\"") &&
                strstr(out_body(), "This is a plugin, not a payload, so it was not put in the payload menu.") &&
                fsz(PB_DIR "/.plugap.ver") < 0 && !journal_name(rsha, v, sizeof(v)) &&
                fsz(GH_PAYLOAD_DIR "/plugap.elf") < 0,
                "apply of a plugin (e_type 0xFE18): 400 elf_not_payload with the place's sentence, BEFORE anything is "
                "written - no note, no journal line, nothing in GoldHEN's folder (never a 500 about free space)",
                g_out);
            PUT_ELF(PB_DIR "/armap.elf", 2, 2, 0xB7, "arm");
            out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=armap.elf&tag=v9", 1);
            ckw(strstr(g_out, "400 Bad Request") && strstr(out_body(), "\"error\":\"elf_wrong_arch\"") &&
                strstr(out_body(), "\"why\":\"send_elf_wrong_arch\"") && fsz(PB_DIR "/.armap.ver") < 0 &&
                fsz(GH_PAYLOAD_DIR "/armap.elf") < 0,
                "...and of an ELF for another machine (e_machine 0xB7): 400 elf_wrong_arch, nothing written", g_out);
            unlink(PB_DIR "/plugap.elf"); unlink(PB_DIR "/armap.elf");
        }

        printf("== a raw .bin the console downloads is vouched for only by its catalogue's repo ==\n");
        {
            put(SHOP_DATA_DIR "/src/evil.bin", RAW_EVIL, sizeof(RAW_EVIL) - 1);
            sha_of(SHOP_DATA_DIR "/src/evil.bin", rsha);
            /* a probe: GET engine/fetch of raw bytes from a url no catalogue row names,
               with a tag and pm=, then GET load - two GETs any page could send */
            dl_job_as(90, "test:" SHOP_DATA_DIR "/src/evil.bin", PB_DIR "/evil.bin", "evil.bin", 0);
            p4_dlj_thread(NULL);
            ckw(!strcmp(g_dlj.outcome, "staged") && has(PB_DIR "/.evil.ver", "v1.12") && has(PB_DIR "/.evil.ver", rsha) &&
                !has(PB_DIR "/.evil.ver", "by=") && has(GH_PAYLOAD_DIR "/evil.bin", "EVIL RAW"),
                "an unknown raw .bin the job fetched from a url no catalogue row names: placed and noted with its tag "
                "and sha - and nobody's word (no by=console: that word says \"a catalogued delivery\")",
                g_dlj.outcome);
            g_gh_calls = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=evil");
            ckw(g_gh_calls == 0 && strstr(g_out, "409 Conflict") && strstr(out_body(), "\"error\":\"unknown-raw-payload\""),
                "...so Run (a second GET) refuses it - 409 unknown-raw-payload, nothing handed to the loader", out_body());
            /* the catalogue's own .bin, from its own repo: a catalogued delivery */
            put(SHOP_DATA_DIR "/src/rawcat.bin", "\xEB\x3E CATALOGUED RAW 2.0", 21);
            g_dl_as = SHOP_DATA_DIR "/src/rawcat.bin";
            dl_job_as(91, "https://github.com/Org/rawcat/releases/download/v2.0/rawcat_v2.0_release_2026-11-05.bin",
                      PB_DIR "/rawcat.bin", "rawcat.bin", 0);
            p4_dlj_thread(NULL);
            ckw(!strcmp(g_dlj.outcome, "staged") && has(PB_DIR "/.rawcat.ver", "by=console"),
                "a raw .bin from its catalogue row's repo (PAYLOAD_BINS): noted by=console - a catalogued delivery",
                g_dlj.outcome);
            g_gh_calls = 0; g_gh_last[0] = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawcat");
            ckw(g_gh_calls == 1 && !strcmp(g_gh_last, PB_DIR "/rawcat.bin") && gh_sent_has("CATALOGUED RAW 2.0"),
                "...and Run hands exactly those bytes to the loader (E5)", out_body());
            /* the same bytes from a url that names another repo, or the repo through a path a server
               could read as another one */
            static const char *const NOT_CAT[] = {
                "https://github.com/Evil/rawcat/releases/download/v2.0/rawcat.bin",
                "https://github.com/Org/rawcat-fork/releases/download/v2.0/rawcat.bin",
                "https://github.com/Org/rawcat/../../Evil/rawcat/releases/download/v2.0/rawcat.bin",
                "https://github.com/Org/rawcat/%2e%2e/%2e%2e/Evil/rawcat/releases/download/v2.0/rawcat.bin",
                "https://github.com@evil.example/Org/rawcat/releases/download/v2.0/rawcat.bin",
                "https://evil.example/github.com/Org/rawcat/releases/download/v2.0/rawcat.bin",
                NULL };
            int all_refused = 1;
            for (int i = 0; NOT_CAT[i]; i++) {
                g_dl_as = SHOP_DATA_DIR "/src/rawcat.bin";
                dl_job_as(92 + i, NOT_CAT[i], PB_DIR "/rawcat.bin", "rawcat.bin", 0);
                p4_dlj_thread(NULL);
                g_gh_calls = 0;
                out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawcat");
                if (!(!strcmp(g_dlj.outcome, "staged") && !has(PB_DIR "/.rawcat.ver", "by=") && g_gh_calls == 0 &&
                      strstr(out_body(), "unknown-raw-payload"))) {
                    all_refused = 0;
                    printf("    (not refused: %s -> %s)\n", NOT_CAT[i], out_body());
                }
            }
            ck(all_refused, "...the same bytes from another repo, a repo that only starts like it, or its repo through "
                            "/../, %2e or an @: noted with nobody's word, and Run refuses them");
            ck(p4_bin_catalogued("https://api.github.com/repos/org/RAWCAT/releases/assets/77", "RAWCAT.BIN") &&
               !p4_bin_catalogued("https://github.com/Org/rawcat/releases/download/v1/other.bin", "other.bin") &&
               !p4_bin_catalogued("test:" SHOP_DATA_DIR "/src/rawcat.bin", "rawcat.bin"),
               "p4_bin_catalogued: the repo's API url in any case is it; a name no row is, or a url that names no "
               "repo, is not");
            /* an ELF under a .bin name is no raw payload: its note keeps the job's word, as for any ELF */
            put(SHOP_DATA_DIR "/src/elfx.bin", P4E " ELF UNDER BIN FROM ANYWHERE", P4E_LEN + 28);
            dl_job_as(99, "test:" SHOP_DATA_DIR "/src/elfx.bin", PB_DIR "/elfx.bin", "elfx.bin", 0);
            p4_dlj_thread(NULL);
            ckw(!strcmp(g_dlj.outcome, "staged") && has(PB_DIR "/.elfx.ver", "by=console"),
                "an ELF under a .bin name from any url: noted by=console as before (the ELF gate decides an ELF)",
                g_dlj.outcome);
            unlink(PB_DIR "/evil.bin"); unlink(PB_DIR "/.evil.ver"); unlink(PB_DIR "/rawcat.bin");
            unlink(PB_DIR "/.rawcat.ver"); unlink(PB_DIR "/elfx.bin"); unlink(PB_DIR "/.elfx.ver");
            wipe(GH_PAYLOAD_DIR);
            wipe(RAN_DIR);
        }

        printf("== a catalogued .bin lands under its file_as ==\n");
        {
            char fa[256];
            p4_file_as("rawcat_v2.0_release_2026-11-05.bin", fa, sizeof(fa));
            ck(!strcmp(fa, "rawcat.bin"), "rawcat_v2.0_release_2026-11-05.bin lands as rawcat.bin (its row's file_as)");
            p4_file_as("RAWCAT-1.0.BIN", fa, sizeof(fa));
            ck(!strcmp(fa, "rawcat.bin"), "...the asset needle in any case, as the PC's pick_asset reads it");
            snprintf(fa, sizeof(fa), "%s", "rawcat_v3.bin");
            p4_file_as(fa, fa, sizeof(fa));
            ck(!strcmp(fa, "rawcat.bin"), "...in place too (the fetch route maps its own name= and pm=)");
            p4_file_as("rawcat.elf", fa, sizeof(fa));
            ck(!strcmp(fa, "rawcat.elf"), "an .elf of the same name is not that .bin: as given");
            p4_file_as("other_v1.bin", fa, sizeof(fa));
            ck(!strcmp(fa, "other_v1.bin"), "a .bin no catalogue row names: as given");
            /* the job given the mapped pm= stages ONE GoldHEN file for every release */
            p4_file_as("rawcat_v2.0_release_2026-11-05.bin", fa, sizeof(fa));
            g_dl_as = SHOP_DATA_DIR "/src/rawcat.bin";
            dl_job_as(100, "https://github.com/Org/rawcat/releases/download/v2.0/rawcat_v2.0_release_2026-11-05.bin",
                      PB_DIR "/rawcat.bin", fa, 0);
            p4_dlj_thread(NULL);
            ckw(!strcmp(g_dlj.outcome, "staged") && !strcmp(g_dlj.staged, GH_PAYLOAD_DIR "/rawcat.bin") &&
                has(GH_PAYLOAD_DIR "/rawcat.bin", "CATALOGUED RAW"),
                "...and the download job with that name stages GoldHEN's copy as rawcat.bin - one menu entry",
                g_dlj.staged);
            unlink(PB_DIR "/rawcat.bin"); unlink(PB_DIR "/.rawcat.ver");
            wipe(GH_PAYLOAD_DIR);
            wipe(RAN_DIR);
        }

        printf("== Run checks and sends ONE open file ==\n");
        {
            pms_ran rr;
            put(PB_DIR "/swapx.elf", P4E " SWAPX PAYLOAD 1.0", P4E_LEN + 18);
            g_opendir_watch = GH_PAYLOAD_DIR;
            g_opendir_hook = swap_pb_to_plugin;
            g_gh_calls = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=swapx");
            ckw(g_gh_calls == 0 && strstr(out_body(), "\"error\":\"elf_not_payload\"") && !ran_read("swapx", &rr),
                "Run: a payload checked, then replaced by a plugin before the send - what is sent is what is checked "
                "as it is sent: refused, nothing handed to the loader", out_body());
            put(PB_DIR "/rawkn2.bin", RAW_KNOWN, sizeof(RAW_KNOWN) - 1);
            g_opendir_watch = GH_PAYLOAD_DIR;
            g_opendir_hook = swap_pb_to_raw;
            g_gh_calls = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawkn2");
            ckw(g_gh_calls == 0 && strstr(out_body(), "\"error\":\"unknown-raw-payload\"") && !ran_read("rawkn2", &rr),
                "...a known raw .bin replaced by raw bytes nobody can name: refused, nothing handed over", out_body());
            put(PB_DIR "/rawkn2.bin", RAW_KNOWN, sizeof(RAW_KNOWN) - 1);
            sha_of(PB_DIR "/rawkn2.bin", rsha);
            g_gh_calls = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawkn2");
            ckw(g_gh_calls == 1 && gh_sent_has("RAW KNOWN PAYLOAD 1.0") && ran_read("rawkn2", &rr) &&
                pms_sha_eq(rr.sha, rsha),
                "...left alone, the known raw .bin goes - its very bytes, and the ran record names their sha", out_body());
            g_opendir_watch = NULL;
            g_opendir_hook = NULL;
            unlink(PB_DIR "/swapx.elf"); unlink(PB_DIR "/rawkn2.bin");
            wipe(RAN_DIR);
        }

        printf("== Run hands over the very file it checked ==\n");
        {
            /* THE DELIVERY LANDS WHILE THE SEND HOLDS THE FILE: GoldHEN's folder opened (every check by
               name done) arms the hold, and the next open of Run's copy - the send's own - is held
               (HELD_SWAP): a payload becomes a plugin, a known raw .bin raw bytes nobody names, at the
               name, before the send reads a byte. The send's descriptor still holds the checked bytes;
               a send that opened the name again would hand over the new ones. */
            static unsigned char plug[96];
            memset(plug, 0, sizeof(plug));
            memcpy(plug, "\x7f" "ELF", 4);
            plug[4] = 2; plug[5] = 1; plug[6] = 1;
            plug[16] = 0x18; plug[17] = 0xFE; plug[18] = 0x3E;
            pms_ran rr;
            char osha[72];
            put(PB_DIR "/heldx.elf", P4E " HELDX PAYLOAD 1.0", P4E_LEN + 18);
            sha_of(PB_DIR "/heldx.elf", osha);
            g_arm_path = PB_DIR "/heldx.elf"; g_arm_bytes = plug; g_arm_n = sizeof(plug);
            g_opendir_watch = GH_PAYLOAD_DIR;
            g_opendir_hook = arm_held_now;
            g_gh_calls = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=heldx");
            ckw(g_held_landed && fsz(PB_DIR "/heldx.elf") == (long long)sizeof(plug) && g_gh_calls == 1 &&
                gh_sent_has("HELDX PAYLOAD 1.0") && strstr(out_body(), "\"ok\":true") && ran_read("heldx", &rr) &&
                osha[0] && pms_sha_eq(rr.sha, osha),
                "Run: its copy replaced by a plugin while the send holds it open - the loader is handed the payload "
                "that was checked, from that one open file, and the ran record names its sha (the name holds the "
                "plugin now)", out_body());
            put(PB_DIR "/heldr.bin", RAW_KNOWN, sizeof(RAW_KNOWN) - 1);
            sha_of(PB_DIR "/heldr.bin", osha);
            g_arm_path = PB_DIR "/heldr.bin"; g_arm_bytes = RAW_EVIL; g_arm_n = sizeof(RAW_EVIL) - 1;
            g_opendir_watch = GH_PAYLOAD_DIR;
            g_opendir_hook = arm_held_now;
            g_gh_calls = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=heldr");
            ckw(g_held_landed && has(PB_DIR "/heldr.bin", "EVIL RAW BYTES") && g_gh_calls == 1 &&
                gh_sent_has("RAW KNOWN PAYLOAD 1.0") && !gh_sent_has("EVIL") && ran_read("heldr", &rr) &&
                osha[0] && pms_sha_eq(rr.sha, osha),
                "...a known raw .bin replaced by raw bytes nobody names while the send holds it: the known bytes "
                "go - the ones the known-sha rule was asked about - and the ran record names their sha", out_body());
            g_opendir_watch = NULL; g_opendir_hook = NULL; g_held_watch = NULL;
            unlink(PB_DIR "/heldx.elf"); unlink(PB_DIR "/heldr.bin");
            wipe(RAN_DIR);
        }

        printf("== Run's ran record names the bytes the loader took ==\n");
        {
            /* A DELIVERY LANDS BETWEEN RUN'S FIRST LOOK AT ITS COPY AND THE SEND'S OPEN. The hold is armed
               BEFORE Run, so the first open of the copy - the sha p4_load_send takes of the name before
               anything else - reads the 1.0 bytes, and right then ANOTHER PAYLOAD (2.0, which the journal
               names) is put at the name (HELD_SWAP). Every open after that - the vet, the send - gets 2.0:
               it is a payload, so it goes. The ran record must name 2.0's bytes, or the updates drawer
               (ran[], which names a record's version by its sha) says 1.0 runs; and the answer names 2.0.
               The note says 1.0 of the 1.0 bytes alone. */
            static const char NEWB[] = P4E " HELDY PAYLOAD 2.0, ANOTHER BUILD";
            pms_ran rr;
            char osha[72], nsha[72], nnote[400], rv[PMS_NOTE_TAG_MAX + 1];
            const char *vf = "";
            put(PB_DIR "/heldy.elf", P4E " HELDY PAYLOAD 1.0", P4E_LEN + 18);
            sha_of(PB_DIR "/heldy.elf", osha);
            pms_note_format(nnote, sizeof(nnote), "1.0", osha, "console", 7, NULL, NULL);
            dl_take_note(PB_DIR, "heldy.elf", nnote);
            put(SHOP_DATA_DIR "/src/heldy-2.0.elf", NEWB, sizeof(NEWB) - 1);
            sha_of(SHOP_DATA_DIR "/src/heldy-2.0.elf", nsha);
            ck(osha[0] && nsha[0] && journal_add(nsha, "heldy", "console", 900, "2.0") == 0,
               "(set-up: two builds of heldy, 1.0 noted in our folder and 2.0 in the journal)");
            g_arm_path = PB_DIR "/heldy.elf"; g_arm_bytes = NEWB; g_arm_n = sizeof(NEWB) - 1;
            arm_held_now();
            g_gh_calls = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=heldy");
            int got = ran_read("heldy", &rr);
            ckw(g_held_landed && has(PB_DIR "/heldy.elf", "HELDY PAYLOAD 2.0") && g_gh_calls == 1 &&
                gh_sent_has("HELDY PAYLOAD 2.0") && !gh_sent_has("HELDY PAYLOAD 1.0") &&
                strstr(out_body(), "\"ok\":true") && got && pms_sha_eq(rr.sha, nsha) && !pms_sha_eq(rr.sha, osha) &&
                !strcmp(rr.by, "run"),
                "Run: its copy replaced by ANOTHER PAYLOAD after Run first named it and before the send opened it - "
                "that payload goes, and the ran record names the sha of the bytes the loader took, not the sha Run "
                "took of the name first", out_body());
            pb_version_of("heldy", got ? rr.sha : "", 0, rv, sizeof(rv), &vf);
            ckw(!strcmp(rv, "2.0"),
                "...so the updates drawer (ran[]: the record's version by its sha) names 2.0, the build that runs - "
                "never 1.0", rv);
            ckw(strstr(out_body(), "\"version\":\"2.0\"") && !strstr(out_body(), "\"version\":\"1.0\""),
                "...and Run's answer names 2.0 too: the version it had read for the earlier bytes is read again for "
                "the bytes that went", out_body());
            g_held_watch = NULL;
            unlink(PB_DIR "/heldy.elf"); unlink(PB_DIR "/.heldy.ver"); unlink(SHOP_DATA_DIR "/src/heldy-2.0.elf");
            wipe(RAN_DIR);

            /* ...AND WHEN IT IS GOLDHEN'S COPY THAT GOES ("slot-newer": our folder's copy is no newer by
               version), its sha s2 is the one Run takes first. The hold is armed on GoldHEN's copy: Run
               reads 1.5 there, then 3.0 (another payload) lands, the vet and the send open 3.0 - and the
               record names 3.0's bytes at GoldHEN's path, the drawer and the answer 3.0. */
            static const char GH30[] = P4E " HELDG GH 3.0, ANOTHER BUILD";
            char g15[72], g30[72];
            put(PB_DIR "/heldg.elf", P4E " HELDG PB 1.0", P4E_LEN + 13);
            put(GH_PAYLOAD_DIR "/heldg.elf", P4E " HELDG GH 1.5", P4E_LEN + 13);
            sha_of(GH_PAYLOAD_DIR "/heldg.elf", g15);
            put(SHOP_DATA_DIR "/src/heldg-3.0.elf", GH30, sizeof(GH30) - 1);
            sha_of(SHOP_DATA_DIR "/src/heldg-3.0.elf", g30);
            ck(g15[0] && g30[0] && journal_add(g15, "heldg", "console", 901, "1.5") == 0 &&
               journal_add(g30, "heldg", "console", 902, "3.0") == 0,
               "(set-up: GoldHEN's copy of heldg is 1.5 by the journal, and 3.0 is another build the journal names)");
            g_arm_path = GH_PAYLOAD_DIR "/heldg.elf"; g_arm_bytes = GH30; g_arm_n = sizeof(GH30) - 1;
            arm_held_now();
            g_gh_calls = 0; g_gh_last[0] = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=heldg");
            got = ran_read("heldg", &rr);
            ckw(g_held_landed && g_gh_calls == 1 && !strcmp(g_gh_last, GH_PAYLOAD_DIR "/heldg.elf") &&
                gh_sent_has("HELDG GH 3.0") && strstr(out_body(), "\"why\":\"slot-newer\"") && got &&
                pms_sha_eq(rr.sha, g30) && !strcmp(rr.path, GH_PAYLOAD_DIR "/heldg.elf"),
                "Run of GoldHEN's copy (slot-newer), replaced by another payload after Run first named it: the ran "
                "record names the bytes that went at GoldHEN's path, not the sha Run took of it first", out_body());
            pb_version_of("heldg", got ? rr.sha : "", 0, rv, sizeof(rv), &vf);
            ckw(!strcmp(rv, "3.0") && strstr(out_body(), "\"version\":\"3.0\"") &&
                !strstr(out_body(), "\"version\":\"1.5\""),
                "...the drawer and the answer both name 3.0, never the 1.5 that was read first", out_body());
            g_held_watch = NULL;
            unlink(PB_DIR "/heldg.elf"); unlink(GH_PAYLOAD_DIR "/heldg.elf"); unlink(SHOP_DATA_DIR "/src/heldg-3.0.elf");
            wipe(RAN_DIR);

            /* A SEND THAT DID NOT GO WRITES NO RECORD. p4_send_checked hands back
               a raw .bin's VETTED sha even when the loader did not take it - its own words - so Run may
               record only a send that went (rc == 0). A known raw .bin whose vet passes (the stand-in is
               reached, so that sha is in hand) against a loader that is not listening: ok:false with the
               loader's words, and no ran record says it runs - the drawer would name it as running. */
            put(PB_DIR "/rawkn3.bin", RAW_KNOWN, sizeof(RAW_KNOWN) - 1);
            g_gh_fail = 1; g_gh_calls = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=rawkn3");
            ckw(g_gh_calls == 1 && g_gh_sha[0] && strstr(out_body(), "\"ok\":false") &&
                strstr(out_body(), "not listening") && !strstr(out_body(), "\"ok\":true") && !ran_read("rawkn3", &rr),
                "Run of a known raw .bin when the loader is not listening: ok:false in the loader's words, and NO ran "
                "record - the vetted sha p4_send_checked hands back is no proof anything ran", out_body());
            g_gh_fail = 0;
            unlink(PB_DIR "/rawkn3.bin");
            wipe(RAN_DIR);
        }

        printf("== the behaviours nothing pinned ==\n");
        {
            /* the 8 MiB rule, at 8 MiB exactly: "under 8 MiB" (E5) */
            put_big(PB_DIR "/b8.bin", 8LL << 20, "\xEB\x3E eight", 0);
            put_big(PB_DIR "/b8m.bin", (8LL << 20) - 1, "\xEB\x3E eight less one", 0);
            g_gh_calls = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=b8.bin");
            ckw(g_gh_calls == 0 && strstr(out_body(), "\"error\":\"not_an_elf\""),
                "Run: a raw .bin of exactly 8 MiB is not under 8 MiB - 409 not_an_elf", out_body());
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=b8m.bin");
            ckw(g_gh_calls == 0 && strstr(out_body(), "\"error\":\"unknown-raw-payload\""),
                "...one byte less passes the size rule and meets the known-sha rule (409 unknown-raw-payload)", out_body());
            ck(p4_publish_keep_ran(PB_DIR "/b8.bin", "b8pub.bin", NULL, "b8pub", P4_PUB_NO_INFER) != 0 &&
               fsz(GH_PAYLOAD_DIR "/b8pub.bin") < 0 &&
               p4_publish_keep_ran(PB_DIR "/b8m.bin", "b8mpub.bin", NULL, "b8mpub", P4_PUB_NO_INFER) == 0 &&
               fsz(GH_PAYLOAD_DIR "/b8mpub.bin") == (8LL << 20) - 1,
               "the publish: a raw .bin of exactly 8 MiB is never published, one byte less is");
            unlink(PB_DIR "/b8.bin"); unlink(PB_DIR "/b8m.bin");
            wipe(GH_PAYLOAD_DIR);

            /* Run of a payload whose file is gone: 404, as the PS5 answers it */
            g_nudp = 0;
            unlink(PB_DIR "/nanodns.elf"); unlink(PB_DIR "/nanodns.bin"); unlink(PB_DIR "/.nanodns.ver");
            g_gh_calls = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=nanodns");
            ckw(g_gh_calls == 0 && strstr(g_out, "404 Not Found") && strstr(out_body(), "\"error\":\"no_such_file\""),
                "Run of a bundled payload whose file is not in our folder: 404 no_such_file, nothing sent", g_out);

            /* Run's FIRST scan takes a .bin: a downloaded one with its note beats the bundled .elf of its stem */
            put(PB_DIR "/nanodns.elf", tb_dns, sizeof(tb_dns) - 1);
            put(PB_DIR "/nanodns.bin", P4E " NANODNS 0.5 DOWNLOADED", P4E_LEN + 23);
            sha_of(PB_DIR "/nanodns.bin", rsha);
            pms_note_format(nt, sizeof(nt), "0.5", rsha, "console", 7, NULL, NULL);
            dl_take_note(PB_DIR, "nanodns.bin", nt);
            g_gh_calls = 0; g_gh_last[0] = 0;
            out_reset(); p4_load_route(SOCK, "/api/payloads/load?name=nanodns");
            ckw(g_gh_calls == 1 && !strcmp(g_gh_last, PB_DIR "/nanodns.bin") && gh_sent_has("NANODNS 0.5 DOWNLOADED"),
                "Run: a downloaded .bin with its note beats the bundled .elf of its stem (the first scan takes a .bin)",
                out_body());
            unlink(PB_DIR "/nanodns.bin"); unlink(PB_DIR "/.nanodns.ver");
            wipe(RAN_DIR);

            /* the .bin's own slot, before and after a download of a family stem (D2 x E5): GoldHEN holds
               NG's kfam.elf; a lite release's kfam.bin is checked against kfam.bin - its own slot, which is
               not there - so it is downloaded, and staged as kfam.bin, NG's .elf untouched */
            put_s(GH_KF, KF_NG1);
            put(SHOP_DATA_DIR "/src/kflite.bin", KF_LITE2, sizeof(KF_LITE2) - 1);
            g_dl_as = SHOP_DATA_DIR "/src/kflite.bin";
            dl_job_as(101, "https://github.com/Org/kfam-lite/releases/download/v1.12/kfam.bin", PB_DIR "/kfam.bin",
                      "kfam.bin", 0);
            p4_dlj_thread(NULL);
            ckw(!strcmp(g_dlj.outcome, "staged") && !g_dlj.why[0] &&
                !strcmp(g_dlj.staged, GH_PAYLOAD_DIR "/kfam.bin") && has(GH_PAYLOAD_DIR "/kfam.bin", "KFAM LITE 1.12") &&
                has(GH_KF, "KFAM NG 1.01"),
                "a lite kfam.bin beside NG's kfam.elf: checked against its own slot (kfam.bin) before the download, not "
                "refused; staged as kfam.bin and reported so - NG's .elf untouched", g_dlj.staged);
            g_dl_as = NULL;
            unlink(PB_DIR "/kfam.bin"); unlink(PB_DIR "/.kfam.ver");
            wipe(GH_PAYLOAD_DIR);
            wipe(RAN_DIR);
            pl_gen_bump();
            g_ms += 3500;
        }
        #undef PUT_ELF
    }

    printf("== the phone's place (A1.1, B2): one copy, our copy, the record ==\n");
    {
        wipe(GH_PAYLOAD_DIR);
        wipe(PB_DIR);
        put(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", FTP_OLD, sizeof(FTP_OLD) - 1);
        char dst[700], fs[65], mir[700];
        ck(p4_place_elf(SHOP_DATA_DIR "/src/new.elf", "ftpsrv.elf", "ftpsrv", "", "phone", 0, 0, dst, sizeof(dst),
                        fs, mir, sizeof(mir), NULL, 0) == 0, "a phone's .elf is placed");
        ck(!strcmp(dst, GH_PAYLOAD_DIR "/ftpsrv-ps4.elf") && fsz(GH_FTP) < 0 &&
           has(GH_PAYLOAD_DIR "/ftpsrv-ps4.elf", "1.17"), "...over the stem's primary copy, not beside it");
        ck(!strcmp(mir, PB_FTP) && has(PB_FTP, "1.17") && has(PB_DIR "/.ftpsrv.ver", "\n") &&
           has(PB_DIR "/.ftpsrv.ver", sha_new) && has(PB_DIR "/.ftpsrv.ver", "by=phone"),
           "...into PB_DIR too, noted by=phone with its sha even with no tag");
        ck(!journal_name(sha_new, v, sizeof(v)), "...and no journal line without a tag");
        /* 4.0.4 (C1): the bundle's bytes placed under another release's tag are recorded under the table's name */
        put(SHOP_DATA_DIR "/src/bund.elf", (const char *)tb_ftp, sizeof(tb_ftp) - 1);
        ck(p4_place_elf(SHOP_DATA_DIR "/src/bund.elf", "ftpsrv.elf", "ftpsrv", "1.16.2-ng", "phone", 0, 0, dst, sizeof(dst),
                        fs, mir, sizeof(mir), NULL, 0) == 0 &&
           has(PB_DIR "/.ftpsrv.ver", "1.16-ng-stable\n@SHA_FTP@\nby=phone") &&
           journal_name("@SHA_FTP@", v, sizeof(v)) && !strcmp(v, "1.16-ng-stable"),
           "C1: a phone's place of 1.16-ng-stable's bytes under the tag 1.16.2-ng records them as 1.16-ng-stable");
        unlink(JOURNAL_PATH);
    }

    printf("== C6: our own newer ELF in GoldHEN's folder is handed to the loader, once a boot ==\n");
    {
        wipe(GH_PAYLOAD_DIR);
        wipe(RAN_DIR);
        unlink(SELFSWAP_PATH);
        static const char NEWER[] = P4E " shop var APP_VERSION=\"3.99.9\"; tail";
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", NEWER, sizeof(NEWER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", g_boot + 10);
        g_gh_calls = 0;
        c6_thread(NULL);
        pms_ran r;
        ck(g_gh_calls == 1 && has(SELFSWAP_PATH, "\n") && ran_read("pkg-mutant-shop", &r) &&
           !strcmp(r.by, "self"), "a newer build is sent, the boot is marked, a ran record by=self");
        c6_thread(NULL);
        ck(g_gh_calls == 1, "...and not a second time in the same boot");
        unlink(SELFSWAP_PATH);
        static const char OLDER[] = P4E " shop var APP_VERSION=\"3.99.1\"; tail";
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", OLDER, sizeof(OLDER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", g_boot + 20);
        c6_thread(NULL);
        ck(g_gh_calls == 1, "an older build is left where it is");
        static const char NONE[] = P4E " shop with no version in it";
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", NONE, sizeof(NONE) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", g_boot + 30);
        c6_thread(NULL);
        ck(g_gh_calls == 1, "...and so is one that carries no version (older than any build)");
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", NEWER, sizeof(NEWER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", g_boot + 40);
        g_job.active = 1;
        snprintf(g_job.state, sizeof(g_job.state), "downloading");
        g_quit = 1;
        c6_thread(NULL);
        ck(g_gh_calls == 1, "while an install runs it waits, and a hand-over ends the wait with nothing sent");
        g_job.active = 0;
        c6_thread(NULL);
        ck(g_gh_calls == 1, "...and so does a hand-over with nothing running (the next instance decides)");
        g_quit = 0;
        wipe(GH_PAYLOAD_DIR);
        unlink(SELFSWAP_PATH);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf", NEWER, sizeof(NEWER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP.elf", g_boot + 50);
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS5.elf", NEWER, sizeof(NEWER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS5.elf", g_boot + 60);
        c6_thread(NULL);
        ck(g_gh_calls == 1, "the PS5's builds of the shop, however new, are never handed to this console's loader");
        put(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", OLDER, sizeof(OLDER) - 1);
        set_mtime(GH_PAYLOAD_DIR "/PKG-MUTANT-SHOP-PS4.elf", g_boot + 5);
        c6_thread(NULL);
        ck(g_gh_calls == 1, "...not even beside an older PS4 build: ours is the PS4's own copy");

        /* THE SELF-SWAP HANDS OVER THE VERY FILE IT CHECKED. Its copy is opened
           once - held (HELD_SWAP, the landing deferred) - and named 3.99.9 from that descriptor; while the
           swap waits for nothing to be running (c6_idle: the hook on g_job_lock's unlock) an OLDER whole
           build of the shop (3.99.1) is put at the name by rename. The loader must be handed the 3.99.9
           bytes that were checked, from that descriptor - never the 3.99.1 at the name, a downgrade C6
           forbids - and the ran record must name the sha of what the loader took. A swap that opened the
           name again at the send (gh_send_payload by name, as it did before 4.0.0) hands over 3.99.1
           and records 3.99.9's sha. */
        {
            static const char OLDB[] = P4E " shop var APP_VERSION=\"3.99.1\"; an older whole build";
            char nsha[72], osha[72], cs[72];
            /* THE VERSION IS THE DESCRIPTOR'S. An older build (3.99.1) is what the swap opens, and right
               then (HELD_SWAP, landing at the open) a newer one (3.99.9) is put at the name: the swap
               names what it holds - 3.99.1, not newer - and hands nothing over; the newer one is the next
               boot's. A swap that read the version by the NAME would name 3.99.9 and then hand the 3.99.1
               it holds to the loader: a downgrade. And the sha cache the swap fills names the file it
               read, never the one at the name since - GoldHEN's copy stays named by its own bytes. */
            put(SHOP_DATA_DIR "/src/shop-newer.elf", NEWER, sizeof(NEWER) - 1);
            sha_of(SHOP_DATA_DIR "/src/shop-newer.elf", nsha);
            wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); unlink(SELFSWAP_PATH);
            put(C6_GH, OLDB, sizeof(OLDB) - 1);
            set_mtime(C6_GH, g_boot + 65);
            g_arm_path = C6_GH; g_arm_bytes = NEWER; g_arm_n = sizeof(NEWER) - 1;
            g_held_defer = 0;
            arm_held_now();
            g_gh_calls = 0;
            c6_thread(NULL);
            ckw(g_held_landed && has(C6_GH, "APP_VERSION=\"3.99.9\"") && g_gh_calls == 0 &&
                !ran_read("pkg-mutant-shop", &r),
                "C6: the version is read from the one file the swap opened - an older build (3.99.1) opened, and a "
                "newer one put at its name right then: 3.99.1 is named and nothing is handed over (a version read by "
                "the name would hand the 3.99.1 it holds to the loader, a downgrade)", g_gh_bytes + P4E_LEN);
            ckw(fp_sha_now(C6_GH, cs) == 0 && nsha[0] && pms_sha_eq(cs, nsha),
                "...and the sha cache it fills names the file it read, not the one at the name since: GoldHEN's copy "
                "is still named by its own bytes", cs);
            g_held_watch = NULL;
            unlink(SHOP_DATA_DIR "/src/shop-newer.elf");

            /* ONLY A PAYLOAD GOES (B4's ELF gate, asked of that descriptor): an SCE module (a plugin, e_type
               0xFE18) under our name, carrying a newer version, is never handed to the loader - the 3.99.5
               swap asked only for the \x7fELF magic */
            static unsigned char plugv[160];
            memset(plugv, 0, sizeof(plugv));
            memcpy(plugv, "\x7f" "ELF", 4);
            plugv[4] = 2; plugv[5] = 1; plugv[6] = 1;
            plugv[16] = 0x18; plugv[17] = 0xFE; plugv[18] = 0x3E;
            memcpy(plugv + 64, "var APP_VERSION=\"3.99.9\"; a plugin", 34);
            wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); unlink(SELFSWAP_PATH);
            put(C6_GH, plugv, sizeof(plugv));
            set_mtime(C6_GH, g_boot + 67);
            g_gh_calls = 0;
            c6_thread(NULL);
            ck(g_gh_calls == 0 && !ran_read("pkg-mutant-shop", &r),
               "C6: a plugin (an SCE module) under our name, carrying a newer version, is never handed to the loader - "
               "the ELF gate is asked of the file the swap holds (B4)");

            wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); unlink(SELFSWAP_PATH);
            put(C6_GH, NEWER, sizeof(NEWER) - 1);
            set_mtime(C6_GH, g_boot + 70);
            sha_of(C6_GH, nsha);
            put(SHOP_DATA_DIR "/src/shop-older.elf", OLDB, sizeof(OLDB) - 1);
            sha_of(SHOP_DATA_DIR "/src/shop-older.elf", osha);
            g_arm_path = C6_GH; g_arm_bytes = OLDB; g_arm_n = sizeof(OLDB) - 1;
            g_held_defer = 1;
            arm_held_now();
            g_unlock_watch = &g_job_lock; g_unlock_hook = held_land_now;
            g_gh_calls = 0; g_gh_sha[0] = 0;
            c6_thread(NULL);
            int got = ran_read("pkg-mutant-shop", &r);
            ckw(g_held_landed && has(C6_GH, "an older whole build") && g_gh_calls == 1 &&
                gh_sent_has("APP_VERSION=\"3.99.9\"") && !gh_sent_has("3.99.1") && nsha[0] && pms_sha_eq(g_gh_sha, nsha),
                "C6: our newer ELF named 3.99.9, then an OLDER whole build (3.99.1) put at its name by rename while "
                "the swap waits for nothing to be running - the loader is handed the 3.99.9 that was checked, from the "
                "one file the swap opened, never the 3.99.1 now at the name", g_gh_bytes + P4E_LEN);
            ckw(got && pms_sha_eq(r.sha, g_gh_sha) && pms_sha_eq(r.sha, nsha) && !pms_sha_eq(r.sha, osha) &&
                !strcmp(r.by, "self") && !strcmp(r.path, C6_GH),
                "...and its ran record (by=self) names the sha of the bytes the loader took", got ? r.sha : "(no record)");
            g_unlock_watch = NULL; g_unlock_hook = NULL; g_held_watch = NULL; g_held_defer = 0; g_held_real[0] = 0;
            unlink(SHOP_DATA_DIR "/src/shop-older.elf");

            /* ...A WRITE INTO THE FILE while the swap waits (an FTP upload writes in place, and a
               descriptor sees it): the bytes are no longer the ones named, so nothing goes this boot and
               no ran record says it did. The hold is armed (deferred, never landed) only so that Windows
               lets the write into a file the swap holds open. */
            size_t lg0;
            wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); unlink(SELFSWAP_PATH);
            put(C6_GH, NEWER, sizeof(NEWER) - 1);
            set_mtime(C6_GH, g_boot + 80);
            g_arm_path = C6_GH; g_arm_bytes = OLDB; g_arm_n = sizeof(OLDB) - 1;
            g_held_defer = 1;
            arm_held_now();
            g_unlock_watch = &g_job_lock; g_unlock_hook = c6_write_into;
            g_gh_calls = 0;
            g_log_n = 0; g_log[0] = 0; lg0 = 0;     /* this check's lines alone */
            c6_thread(NULL);
            ckw(has(C6_GH, "WRITTEN INTO IT") && g_gh_calls == 0 && !ran_read("pkg-mutant-shop", &r) &&
                strstr(g_log + lg0, "was written to after it was checked - not swapped this boot"),
                "...and when the file it holds is WRITTEN INTO while it waits, nothing is handed over this boot and "
                "no ran record says it was: what was named is not what would go", g_log + lg0);
            g_unlock_watch = NULL; g_unlock_hook = NULL; g_held_watch = NULL; g_held_defer = 0; g_held_real[0] = 0;

            /* ...AND A WRITE INTO IT WHILE THE LOADER TAKES IT (past the first read, the size kept): the
               ran record names the sha of the bytes that went, hashed as they were streamed - never the
               sha the swap named before the wait - and the log says it changed while it was handed over */
            static char BIG[600];
            char bsha[72];
            memset(BIG, 'p', sizeof(BIG));
            memcpy(BIG, NEWER, sizeof(NEWER) - 1);
            wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); unlink(SELFSWAP_PATH);
            put(C6_GH, BIG, sizeof(BIG));
            set_mtime(C6_GH, g_boot + 90);
            sha_of(C6_GH, bsha);
            g_arm_path = C6_GH; g_arm_bytes = OLDB; g_arm_n = sizeof(OLDB) - 1;
            g_held_defer = 1;
            arm_held_now();
            g_gh_mid_hook = c6_write_mid;
            g_gh_calls = 0; g_gh_sha[0] = 0;
            g_log_n = 0; g_log[0] = 0; lg0 = 0;     /* this check's lines alone */
            c6_thread(NULL);
            got = ran_read("pkg-mutant-shop", &r);
            ckw(has(C6_GH, "MIDSTREAM WRITE") && fsz(C6_GH) == (long long)sizeof(BIG) && g_gh_calls == 1 &&
                g_gh_sha[0] && bsha[0] && !pms_sha_eq(g_gh_sha, bsha) && got && pms_sha_eq(r.sha, g_gh_sha) &&
                !strcmp(r.by, "self"),
                "...a write into it while the loader takes it: the ran record names the sha of the bytes that went, "
                "hashed as they were streamed - not the sha the swap named before the wait",
                got ? r.sha : "(no record)");
            ckw(strstr(g_log + lg0, "changed while it was handed over - the ran record names the bytes that went") != NULL,
                "...and the log says the file changed while it was handed over", g_log + lg0);
            g_gh_mid_hook = NULL; g_held_watch = NULL; g_held_defer = 0; g_held_real[0] = 0;
        }
        wipe(GH_PAYLOAD_DIR);
        wipe(RAN_DIR);
        unlink(SELFSWAP_PATH);
    }

    printf("== the PCs: one order for every window (E6) and the one asked first (E7) ==\n");
    {
        memset(g_pcs, 0, sizeof(g_pcs));
        pc_register("10.0.0.70", 8710, "CASITA", "3.99.4");
        pc_register("10.0.0.9", 8710, "B-PC", "3.99.5");
        pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");
        pc_register("10.0.0.200", 8710, "GONE", "3.99.9");
        for (int i = 0; i < PC_MAX; i++)
            if (!strcmp(g_pcs[i].ip, "10.0.0.200")) g_pcs[i].last_ms = g_ms - 11 * 60 * 1000LL;
        out_reset(); p4_companion_route(SOCK, PC_STALE_MS); dump("companion");
        char url[96];
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.5:8710"),
           "the PC asked first is the one every window adopts");
        for (int i = 0; i < PC_MAX; i++) g_pcs[i].last_ms = g_ms - 60 * 1000LL;
        ck(!pms_companion_first(url, sizeof(url)) && !url[0], "...and none that has been quiet for 45 s");

        /* E7: A PC THAT LEAVES A RELEASE QUESTION UNANSWERED SITS OUT ITS MINUTE ALONE. One shared
           minute sent every project to GitHub while another PC would have answered, then asked the
           failing one first again. github_lane.h's up_ask_pc hands it to pms_companion_failed. */
        memset(g_pcs, 0, sizeof(g_pcs));
        pc_register("10.0.0.70", 8710, "CASITA", "3.99.4");
        pc_register("10.0.0.9", 8710, "B-PC", "3.99.5");
        pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.5:8710"),
           "(three PCs: the newest build at the lowest address is asked first)");
        pms_companion_failed(url);
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.9:8710"),
           "a PC that left a release question unanswered sits out its minute, and the next PC in line is asked");
        {
            int marked = 0, others = 0;
            for (int i = 0; i < PC_MAX; i++) {
                if (!strcmp(g_pcs[i].ip, "10.0.0.5")) marked = g_pcs[i].up_fail_ms > 0;
                else if (g_pcs[i].up_fail_ms) others++;
            }
            ck(marked && !others, "...only that PC is marked");
        }
        out_reset(); p4_companion_route(SOCK, PC_STALE_MS);
        ck(strstr(g_out, "],\"url\":\"http://10.0.0.5:8710\"") != NULL,
           "...and the order every window adopts a PC by (/api/companion, E6) is not changed by it");
        pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.9:8710"),
           "...its next announcement, 8 s later, does not end that minute");
        g_ms += PC_FAIL_BACKOFF_MS + 1000;
        pc_register("10.0.0.70", 8710, "CASITA", "3.99.4");
        pc_register("10.0.0.9", 8710, "B-PC", "3.99.5");
        pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.5:8710"),
           "...and once the minute is over it is asked first again");
        pms_companion_failed("http://10.0.0.5:8710");
        pms_companion_failed("http://10.0.0.9:8710");
        pms_companion_failed("http://10.0.0.70:8710");
        ck(!pms_companion_first(url, sizeof(url)) && !url[0],
           "with every PC silent none is asked until its minute is over - GitHub alone, as before");
        pc_register("10.0.0.5", 8799, "", "");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.5:8799"),
           "a PC that comes back on another port is another program, and is asked at once");
        {
            int k = -1;
            for (int i = 0; i < PC_MAX; i++) if (!strcmp(g_pcs[i].ip, "10.0.0.5")) k = i;
            ck(k >= 0 && !strcmp(g_pcs[k].name, "ASUS-LAP") && !strcmp(g_pcs[k].ver, "3.99.5"),
               "...and keeps its name and version when that announcement carries neither - the same machine");
        }
        {
            long long before[PC_MAX];
            for (int i = 0; i < PC_MAX; i++) before[i] = g_pcs[i].up_fail_ms;
            pms_companion_failed(NULL); pms_companion_failed(""); pms_companion_failed("http://");
            pms_companion_failed("http://10.0.0.5"); pms_companion_failed("http://:8799");
            pms_companion_failed("https://10.0.0.5:8799"); pms_companion_failed("http://10.0.0.5:0");
            pms_companion_failed("http://10.0.0.99:8799");
            pms_companion_failed("http://10.0.0.5:8710");      /* its address, but the port it has left */
            int same = 1;
            for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].up_fail_ms != before[i]) same = 0;
            ck(same, "a url that names no registered PC marks nothing");
        }

        /* A FULL TABLE: the least recently seen slot goes to a PC whose announcement carried no name
           and no version. It must not inherit the old PC's, or it shows the old name in the Devices
           panel and ranks by the old version (E6, E7). */
        memset(g_pcs, 0, sizeof(g_pcs));
        for (int i = 1; i <= PC_MAX; i++) {
            char ipb[24], nmb[16];
            snprintf(ipb, sizeof(ipb), "10.0.1.%d", i);
            snprintf(nmb, sizeof(nmb), "PC-%d", i);
            pc_register(ipb, 8710, nmb, "3.99.5");
        }
        int oldp = -1, nwp = -1;
        for (int i = 0; i < PC_MAX; i++) if (!strcmp(g_pcs[i].ip, "10.0.1.3")) oldp = i;
        ck(oldp >= 0, "(eight PCs fill the table)");
        if (oldp >= 0) {
            snprintf(g_pcs[oldp].name, sizeof(g_pcs[oldp].name), "OLD-PC");
            snprintf(g_pcs[oldp].ver, sizeof(g_pcs[oldp].ver), "9.9.9");
            g_pcs[oldp].last_ms = g_ms - 100000;       /* the least recently seen */
        }
        pc_register("10.0.2.1", 8710, "", "");
        for (int i = 0; i < PC_MAX; i++) if (!strcmp(g_pcs[i].ip, "10.0.2.1")) nwp = i;
        ck(nwp >= 0 && nwp == oldp && !g_pcs[nwp].name[0] && !g_pcs[nwp].ver[0] && g_pcs[nwp].port == 8710,
           "a slot handed to another PC keeps nothing of the old one's - no name, no version");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.1.1:8710"),
           "...so a newcomer that said no version is not asked first on the old PC's");
        out_reset(); p4_companion_route(SOCK, PC_STALE_MS);
        ck(strstr(g_out, "],\"url\":\"http://10.0.1.1:8710\"") != NULL && strstr(g_out, "OLD-PC") == NULL,
           "...nor put first in every window's order, and the old PC's name is shown nowhere");
        /* ...and no release back-off either: the old PC had just failed, the newcomer is the newest
           build, and it is asked at once */
        if (nwp >= 0) {
            g_pcs[nwp].up_fail_ms = g_ms;
            g_pcs[nwp].last_ms = g_ms - 100000;
        }
        pc_register("10.0.2.2", 8710, "NEW-PC", "3.99.6");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.2.2:8710"),
           "...nor the old PC's release back-off: a newcomer on the newest build is asked at once");
        pc_register("10.0.1.1", 8710, "", "");
        ck(!strcmp(g_pcs[0].ip, "10.0.1.1") && !strcmp(g_pcs[0].name, "PC-1") && !strcmp(g_pcs[0].ver, "3.99.5"),
           "an announcement with no name or version keeps the ones that same PC gave before");

        /* WHAT IS KEPT AS A PC (3.99.5): another machine only, at four dotted numbers, on a port that
           is not GoldHEN's. /api/register-pc is a GET anything on the network can send, and what it
           leaves here is dialled - by the release question (E7) and by every window's adoption. A
           bare connection to GoldHEN's loader on 9090 stops it listening for the rest of the boot. */
        memset(g_pcs, 0, sizeof(g_pcs));
        {
            static const struct { const char *ip; int port; } REFUSED[] = {
                { "127.0.0.1", 8710 }, { "127.9.9.9", 8710 }, { "10.0.0.123", 8710 },
                { "10.0.0.50", 9090 }, { "10.0.0.50", 2121 }, { "10.0.0.50", 1337 },
                { "10.0.0.50", 0 }, { "10.0.0.50", -1 }, { "10.0.0.50", 65536 },
                { "", 8710 }, { "0.0.0.0", 8710 }, { "255.255.255.255", 8710 }, { "10.0.0", 8710 },
                { "10.0.0.256", 8710 }, { "10.0.0.5.6", 8710 }, { "010.0.0.5", 8710 },
                { "10.0.0.5 ", 8710 }, { " 10.0.0.5", 8710 }, { "10.0.0.5\"", 8710 },
                { "pc.local", 8710 }, { "::1", 8710 }, { "1e1.0.0.5", 8710 }, { "10..0.5", 8710 },
                { "1000.0.0.5", 8710 },
            };
            for (size_t i = 0; i < sizeof(REFUSED) / sizeof(REFUSED[0]); i++)
                pc_register(REFUSED[i].ip, REFUSED[i].port, "EVIL", "9.9.9");
            pc_register(NULL, 8710, "EVIL", "9.9.9");
            int kept = 0;
            for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].ip[0]) kept++;
            ck(kept == 0, "an announcement that names this console, a loopback address, one of GoldHEN's "
                          "ports (9090 above all) or anything but four dotted numbers is not kept");
            ck(!pms_companion_first(url, sizeof(url)) && !url[0],
               "...so none of them is ever asked a release question");
            out_reset(); p4_companion_route(SOCK, PC_STALE_MS);
            ck(!strstr(g_out, "EVIL") && !strstr(g_out, ":9090") && !strstr(g_out, "127."),
               "...nor offered to any window");
            /* THE OTHER CONSOLE IS AN ADDRESS TOO: a port of either console's own stack is refused on
               any address - the PS5's ELF loaders read an HTTP request as a payload. The PS5's rule
               (pms_pc_addr_ok), so both consoles keep the same PCs. */
            static const int STACK[] = { 9020, 9021, 8084, 9045, 10101, 3232, 9081, 9028, 12800 };
            for (size_t i = 0; i < sizeof(STACK) / sizeof(STACK[0]); i++)
                pc_register("10.0.0.60", STACK[i], "PS5-STACK", "9.9.9");
            kept = 0;
            for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].ip[0]) kept++;
            ck(kept == 0, "an announcement on a port of either console's own stack - the PS5's ELF loaders, "
                          "Payload Manager, OmniPad's injector - is not kept on any address (the PS5's rule)");
            pc_register("10.0.0.50", 8710, "REAL-PC", "3.99.5");
            pc_register("192.168.1.200", 65535, "EDGE-PC", "3.99.4");
            kept = 0;
            for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].ip[0]) kept++;
            ck(kept == 2 && pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.50:8710"),
               "a PC at four dotted numbers on a port of its own is kept, and asked");
        }

        /* AN ENTRY THIS CONSOLE'S OWN ADDRESS MOVED ONTO (the PS5's rule): kept while it was another
           machine's, then this console took that address (a new lease). It stayed dialled by the
           release question and offered to every window until it went quiet, so every reader asks
           the rule again (pc_table_fresh), as the PS5's do. The entry itself is left as it was. */
        memset(g_pcs, 0, sizeof(g_pcs));
        pc_register("10.0.0.77", 8710, "MOVED-PC", "3.99.9");
        pc_register("10.0.0.50", 8710, "REAL-PC", "3.99.5");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.77:8710"),
           "(two PCs: the newest build is asked first while it is another machine)");
        snprintf(g_lan_ip, sizeof(g_lan_ip), "10.0.0.77");
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.50:8710"),
           "an entry this console's own address moved onto is never asked a release question - the next PC is");
        out_reset(); p4_companion_route(SOCK, PC_STALE_MS);
        ck(strstr(g_out, "REAL-PC") && !strstr(g_out, "MOVED-PC") && !strstr(g_out, "10.0.0.77"),
           "...nor offered to any window (/api/companion, /api/pcs)");
        out_reset(); p4_network_route(SOCK, PC_STALE_MS);
        ck(strstr(g_out, "\"name\":\"REAL-PC\"") && !strstr(g_out, "MOVED-PC") &&
           !strstr(g_out, "\"id\":\"10.0.0.77\""),
           "...nor listed as a PC on the Devices card (/api/network)");
        out_reset(); p4_sources_route(SOCK, PC_STALE_MS);
        ck(strstr(g_out, "REAL-PC") && !strstr(g_out, "MOVED-PC"),
           "...nor in the header's source bar (/api/sources)");
        snprintf(g_lan_ip, sizeof(g_lan_ip), "10.0.0.123");
        out_reset(); p4_companion_route(SOCK, PC_STALE_MS);
        ck(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.77:8710") &&
           strstr(g_out, "MOVED-PC") != NULL,
           "...and with this console's address moved off it again it is that PC's, asked and offered again");

        /* THIS CONSOLE AS A PC REACHED IT (g_self_heard, the PS5's rule): lan_ip_str stays at its
           127.0.0.1 fallback on a network with no default route, so the address an announcement
           ARRIVED on is what tells this console's own address apart */
        memset(g_pcs, 0, sizeof(g_pcs));
        snprintf(g_lan_ip, sizeof(g_lan_ip), "127.0.0.1");
        pc_self_heard("10.0.0.86");
        pc_register("10.0.0.86", 8710, "SELF", "3.99.9");
        pc_register("10.0.0.51", 8710, "OTHER-PC", "3.99.5");
        {
            int k2 = 0, self_kept = 0;
            for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].ip[0]) {
                k2++;
                if (!strcmp(g_pcs[i].ip, "10.0.0.86")) self_kept = 1;
            }
            ck(k2 == 1 && !self_kept,
               "this console's own address, learned from the connection an announcement came on, is never "
               "kept as a PC - even where lan_ip_str cannot name it");
        }
        pc_self_heard("");
        ck(!pc_addr_ok("10.0.0.86", 8710), "...an arrival that cannot say its address leaves the last one in place");
        pc_self_heard("10.0.0.99");
        ck(pc_addr_ok("10.0.0.86", 8710),
           "...and a new one replaces it, so an address this console has left is another machine's again");
        memset(g_self_heard, 0, sizeof(g_self_heard));
        snprintf(g_lan_ip, sizeof(g_lan_ip), "10.0.0.123");

        /* A PC'S NAME IS ITS OWN TEXT: the Devices card (/api/network) and the header's source bar
           (/api/sources) print it escaped, and list every PC heard from - the fixed buffers they had
           dropped a PC past the fifth or so without a word */
        memset(g_pcs, 0, sizeof(g_pcs));
        for (int i = 1; i <= PC_MAX; i++) {
            char ipb[24], nmb[64];
            snprintf(ipb, sizeof(ipb), "10.0.3.%d", i);
            snprintf(nmb, sizeof(nmb), "PC-%d, a name long enough to fill the old reply", i);
            pc_register(ipb, 8710, nmb, "3.99.5");
        }
        for (int i = 0; i < PC_MAX; i++) {
            if (!strcmp(g_pcs[i].ip, "10.0.3.2"))
                snprintf(g_pcs[i].name, sizeof(g_pcs[i].name), "%s", "Xavy's \"PC\" \\ one\x01\xff");
            if (!strcmp(g_pcs[i].ip, "10.0.3.8")) g_pcs[i].last_ms = g_ms - 11 * 60 * 1000LL;
        }
        pc_register("10.0.3.1", 8710, "ASUS-LAP", "3.99.5");
        out_reset(); p4_network_route(SOCK, PC_STALE_MS); dump("network");
        ck(strstr(out_body(), "{\"ok\":true,\"this_pc\":{\"id\":\"console\",\"name\":\"This PS4\","
                              "\"lan_ip\":\"10.0.0.123\",\"port\":8710,\"url\":\"http://10.0.0.123:8710\","
                              "\"os\":\"PS4\",\"version\":\"" SHOP_VERSION "\",\"local\":true,\"count\":3,"
                              "\"counts\":{\"total\":3,\"ps4\":3,\"ps5\":0}},\"console\":{\"ip\":\"10.0.0.123\","
                              "\"name\":\"PS4\",\"online\":true,\"platform\":\"ps4\"},\"peers\":["
                              "{\"id\":\"10.0.3.1\",\"name\":\"ASUS-LAP\",\"lan_ip\":\"10.0.3.1\","
                              "\"url\":\"http://10.0.3.1:8710\",\"online\":true,\"os\":\"PC\"},") == out_body(),
           "the Devices card's answer for a plain name is the 3.99.4 one, byte for byte");
        out_reset(); p4_sources_route(SOCK, PC_STALE_MS); dump("sources");
        ck(strstr(out_body(), "{\"sources\":[{\"name\":\"this PS4\",\"ok\":true,\"latency_ms\":0,"
                              "\"kind\":\"local\"},{\"name\":\"ASUS-LAP\",\"ok\":true,\"kind\":\"peer\"},")
           == out_body() &&
           strstr(out_body(), "],\"best\":\"on-console\",\"local_paths\":[\"/user/app\",\"/mnt/usb0..usb7\"],"
                              "\"helpers\":{\"shadowmount\":false,\"shadowmount_port\":0,\"ftp\":true,"
                              "\"ftp_port\":2121},\"on_console\":true,\"platform\":\"ps4\"}") != NULL,
           "...and so is the header's source bar's");
    }

    printf("== project identity for a stem two projects share (4.0.0, CONTRACT D2) ==\n");
    {
        /* kfam is a family of the test's own (KNOWN_TABLES_400): Org/kfam-lite and Org/kfam-ng.
           KF_LITE and KF_NG0 are known by sha alone (no marker in them); KF_LITE2 and KF_NG1 by their
           marker alone; KF_NONE carries neither marker, KF_BOTH both. */
        char fr[P4_FROM_MAX], other[P4_FROM_MAX], q[900];
        char sl[72], sl2[72], sn0[72], sn1[72], sx[72], sb[72];
        static p4_dlj_t keep_job;
        pthread_mutex_lock(&g_dlj_lock);
        keep_job = g_dlj;
        pthread_mutex_unlock(&g_dlj_lock);
        wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); unlink(JOURNAL_PATH);
        cache_forget();
        put_s(KSRC "/lite.elf", KF_LITE);
        put_s(KSRC "/lite2.elf", KF_LITE2);
        put_s(KSRC "/ng0.elf", KF_NG0);
        put_s(KSRC "/ng1.elf", KF_NG1);
        put_s(KSRC "/none.elf", KF_NONE);
        put_s(KSRC "/both.elf", KF_BOTH);
        sha_of(KSRC "/lite.elf", sl);
        sha_of(KSRC "/lite2.elf", sl2);
        sha_of(KSRC "/ng0.elf", sn0);
        sha_of(KSRC "/ng1.elf", sn1);
        sha_of(KSRC "/none.elf", sx);
        sha_of(KSRC "/both.elf", sb);
        ck(!strcmp(sl, "@SHA_KF_LITE@") && !strcmp(sn0, "@SHA_KF_NG0@"),
           "(the known kfam builds' shas are the ones the test tables name)");

        /* 1. naming a copy by its project */
        ck(p4_family_stem("kfam") && !p4_family_stem("ftpsrv") && !p4_family_stem("") && !p4_family_stem(NULL),
           "kfam is a family stem (PAYLOAD_PROJECTS names two projects for it); ftpsrv is none");
        p4_project_of(KSRC "/lite.elf", "kfam", sl, fr, sizeof(fr));
        ck(!strcmp(fr, "Org/kfam-lite"), "a family copy is named by its sha's PAYLOAD_KNOWN `from` first - this one "
                                         "carries no marker at all");
        p4_project_of(KSRC "/ng1.elf", "kfam", sn1, fr, sizeof(fr));
        ck(!strcmp(fr, "Org/kfam-ng"), "...else by the one project marker its bytes carry");
        p4_project_of(KSRC "/lite2.elf", "kfam", "", fr, sizeof(fr));
        ck(!strcmp(fr, "Org/kfam-lite"), "...with no sha handed in too (the pass hashes what it reads)");
        p4_project_of(KSRC "/none.elf", "kfam", sx, fr, sizeof(fr));
        ck(!fr[0], "no known sha and no marker: unproven (\"\")");
        p4_project_of(KSRC "/both.elf", "kfam", sb, fr, sizeof(fr));
        ck(!fr[0], "BOTH projects' markers: unproven - never the first one found");
        p4_project_of(KSRC "/ng1.elf", "kfam", sha_unk, fr, sizeof(fr));
        ck(!fr[0], "a file that no longer holds the bytes the caller named (and nothing remembers them): "
                   "unproven - it moved under the caller");
        p4_project_of(KSRC "/ng1.elf", "kfam", sl2, fr, sizeof(fr));
        ck(!strcmp(fr, "Org/kfam-lite"), "...while bytes read once are remembered by their sha, wherever they are "
                                         "named from (one pass per build, not per request)");
        p4_project_of(SHOP_DATA_DIR "/src/old.elf", "ftpsrv", sha_old, fr, sizeof(fr));
        ck(!strcmp(fr, "EchoStretch/ftpsrv"), "a stem that is no family: PAYLOAD_KNOWN's `from`, nothing read");
        p4_project_of(KSRC "/ng1.elf", "ftpsrv", sn1, fr, sizeof(fr));
        ck(!fr[0], "...and no project marker counts for it");
        p4_row_from("kfam", KSRC "/ng1.elf", "", fr, sizeof(fr));
        ck(!fr[0], "a row with no sha yet reports `from` \"\" and reads nothing");
        put_big(KSRC "/edge.elf", 200000, "Welcome To KFAM NG", 65536 - 7);
        p4_project_of(KSRC "/edge.elf", "kfam", "", fr, sizeof(fr));
        ck(!strcmp(fr, "Org/kfam-ng"), "a marker cut by the first 64 KB read is still found (the reads overlap)");
        /* the tightest cut: the longest marker (18 bytes) with all but its last byte - 17 = the overlap
           (maxl - 1) - before the first read's end. One byte less of overlap loses it. */
        put_big(KSRC "/edge17.elf", 200000, "Welcome To KFAM NG", 65536 - 17);
        p4_project_of(KSRC "/edge17.elf", "kfam", "", fr, sizeof(fr));
        ck(!strcmp(fr, "Org/kfam-ng"), "...even when only its last byte is in the second read (the overlap is the "
                                       "longest marker less one byte, never less)");
        unlink(KSRC "/edge17.elf");
        put_big(KSRC "/big.elf", (16LL << 20) - 64, "Welcome To KFAM NG", (16LL << 20) - 40);
        p4_project_of(KSRC "/big.elf", "kfam", "", fr, sizeof(fr));
        ck(!strcmp(fr, "Org/kfam-ng"), "a copy of up to 16 MiB is read whole");
        put_big(KSRC "/huge.elf", (16LL << 20) + 4096, "Welcome To KFAM NG", (16LL << 20) + 100);
        p4_project_of(KSRC "/huge.elf", "kfam", "", fr, sizeof(fr));
        ck(!fr[0], "...one past 16 MiB is unproven by its bytes, never named from half of them");
        unlink(KSRC "/edge.elf"); unlink(KSRC "/big.elf"); unlink(KSRC "/huge.elf");
        p4_url_project("https://github.com/Org/kfam-lite/releases/download/v1.12/kfam.elf", "kfam", fr, sizeof(fr));
        ck(!strcmp(fr, "Org/kfam-lite"), "a release url names its project (github.com/<owner>/<repo>/...)");
        p4_url_project("https://API.github.com/repos/org/KFAM-NG/releases/assets/7", "kfam", fr, sizeof(fr));
        ck(!strcmp(fr, "Org/kfam-ng"), "...and the API's asset url, in any case, as the table spells it");
        p4_url_project("https://github.com/Org/kfam-lite-fork/releases/download/v1/kfam.elf", "kfam", fr, sizeof(fr));
        ck(!fr[0], "...a repo whose name only starts like one names none");
        p4_url_project("http://10.0.0.5:8710/api/payloads/file?name=kfam.elf", "kfam", fr, sizeof(fr));
        ck(!fr[0], "...nor does a PC's address (the bytes decide after the download)");
        p4_url_project("https://github.com/Org/kfam-lite/releases/download/v1/kfam.elf", "ftpsrv", fr, sizeof(fr));
        ck(!fr[0], "...nor a url for a stem that is no family");

        /* 2. the choke point, through apply (a marked POST) */
        put_s(GH_KF, KF_NG1);
        put_s(PB_KF, KF_LITE2);
        snprintf(q, sizeof(q), "/api/payloads/apply?name=kfam.elf&tag=1.12");
        out_reset(); p4_apply_route(SOCK, q, 1);
        ck(strstr(g_out, "409 Conflict") && strstr(out_body(), "\"ok\":false,\"error\":\"slot-other-project\"") &&
           strstr(out_body(), "\"other\":\"Org/kfam-ng\"") && has(GH_KF, "Welcome To KFAM NG 1.01"),
           "apply of lite over GoldHEN's NG copy: 409 slot-other-project naming NG, GoldHEN's copy untouched");
        ck(strstr(out_body(), "The payload menu holds another project's kfam, so it was kept.") &&
           has(PB_DIR "/.kfam.ver", "1.12\n") && has(PB_KF, "KFAM LITE 1.12"),
           "...said in words, while our own copy and its note follow the delivery (never a reason to refuse)");
        snprintf(q, sizeof(q), "/api/payloads/apply?name=kfam.elf&tag=1.12&replace_other=1");
        out_reset(); p4_apply_route(SOCK, q, 0);
        ck(strstr(g_out, "409 Conflict") && has(GH_KF, "Welcome To KFAM NG 1.01"),
           "replace_other=1 on a request that is not marked: ignored, still 409 (R14)");
        out_reset(); p4_apply_route(SOCK, q, 1);
        ck(strstr(g_out, "\"ok\":true") && has(GH_KF, "KFAM LITE 1.12"),
           "...on a marked POST (a tile's second press): GoldHEN's copy is replaced");
        put_s(GH_KF, KF_NONE);
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=kfam.elf", 1);
        ck(strstr(g_out, "409 Conflict") && strstr(out_body(), "\"error\":\"slot-unproven\"") &&
           !strstr(out_body(), "\"other\"") && strstr(out_body(), "could not be named, so it was kept") &&
           has(GH_KF, "somebody's own build"),
           "a GoldHEN copy nobody can name: 409 slot-unproven, kept, said in words");
        put_s(GH_KF, KF_LITE);
        put_s(PB_KF, KF_NONE);
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=kfam.elf", 1);
        ck(strstr(out_body(), "\"error\":\"slot-other-project\"") && strstr(out_body(), "\"other\":\"Org/kfam-lite\"") &&
           has(GH_KF, "lite 1.11"),
           "bytes nobody can name over lite's known copy: kept - they cannot be shown to be lite's");
        put_s(GH_KF, KF_NG0);
        put_s(PB_KF, KF_NG1);
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=kfam.elf&tag=1.01", 1);
        ck(strstr(g_out, "\"ok\":true") && has(GH_KF, "Welcome To KFAM NG 1.01"),
           "NG's update over NG's copy passes - one project, named by sha there and by marker here");
        wipe(GH_PAYLOAD_DIR);
        put_s(PB_KF, KF_LITE2);
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=kfam.elf", 1);
        ck(strstr(g_out, "\"ok\":true") && has(GH_KF, "KFAM LITE 1.12"), "with no copy there, nothing is kept: placed");
        put_s(GH_KF, KF_BOTH);
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=kfam.elf", 1);
        ck(strstr(out_body(), "\"error\":\"slot-unproven\"") && has(GH_KF, "and Welcome"),
           "a copy carrying both markers is one nobody can name: kept");
        put_s(GH_KF, KF_LITE2);
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=kfam.elf", 1);
        ck(strstr(g_out, "\"ok\":true") && strstr(out_body(), "\"same\":true"),
           "the very bytes already there: nothing refused and nothing written");
        /* ...and bytes NOBODY can name, applied over themselves: no project is crossed, so the sha alone
           passes them (KF_NONE carries no marker and no known sha - only the same-bytes rule lets it by) */
        put_s(GH_KF, KF_NONE);
        put_s(PB_KF, KF_NONE);
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=kfam.elf", 1);
        ckw(strstr(g_out, "\"ok\":true") && strstr(out_body(), "\"same\":true") && has(GH_KF, "somebody's own build"),
            "the very bytes already there, even unproven ones: nothing refused (same:true) - never 409 "
            "slot-unproven over themselves", out_body());
        put_s(PB_KF, KF_NG1);
        put_s(GH_PAYLOAD_DIR "/ftpsrv.elf", KF_NG1);
        put_s(PB_DIR "/ftpsrv.elf", FTP_NEW);
        out_reset(); p4_apply_route(SOCK, "/api/payloads/apply?name=ftpsrv.elf", 1);
        ck(strstr(g_out, "\"ok\":true") && has(GH_PAYLOAD_DIR "/ftpsrv.elf", "1.17 FROM A PRESS"),
           "a stem that is no family is staged as before, whatever bytes were there");
        unlink(GH_PAYLOAD_DIR "/ftpsrv.elf"); unlink(PB_DIR "/ftpsrv.elf"); unlink(PB_DIR "/.ftpsrv.ver");

        /* 3. the download job, Run and the boot never replace another project */
        put_s(GH_KF, KF_NG1);
        put_s(PB_KF, KF_LITE2);
        ck(p4_publish_keep_ran(PB_KF, "kfam.elf", NULL, "kfam", P4_PUB_REPLACE_OTHER | P4_PUB_NO_INFER) ==
               P4_ERR_OTHER_PROJECT && has(GH_KF, "KFAM NG 1.01"),
           "p4_publish_keep_ran (the download job, Run, the boot) refuses another project's copy even when a "
           "caller passes P4_PUB_REPLACE_OTHER");

        /* 4. a download job of the OTHER project is refused before a byte is fetched */
        wipe(PB_DIR);
        dl_job(41, "https://github.com/Org/kfam-lite/releases/download/v1.12/kfam.elf", PB_KF, "kfam.elf");
        p4_dlj_thread(NULL);
        ckw(!strcmp(g_dlj.outcome, "skipped") && !strcmp(g_dlj.why, "slot-other-project") && !strcmp(g_dlj.state, "done") &&
           fsz(PB_KF) < 0 && fsz(PB_KF ".part") < 0 && has(GH_KF, "KFAM NG 1.01"),
           "a lite release over GoldHEN's NG copy: the job ends skipped (slot-other-project) and NOTHING is "
           "downloaded - our own folder untouched", g_dlj.outcome);
        ckw(g_dlj.nsteps == 2 && !strcmp(g_dlj.steps[0].k, "download") && !strcmp(g_dlj.steps[0].state, "skipped") &&
           !strcmp(g_dlj.steps[1].k, "stage") && !strcmp(g_dlj.steps[1].state, "skipped") &&
           strstr(g_dlj.steps[1].msg, "another project's kfam") && strstr(g_dlj.msg, "another project's kfam"),
           "...its steps and its message say so in words", g_dlj.msg);
        put_s(GH_KF, KF_NONE);
        dl_job(42, "https://github.com/Org/kfam-ng/releases/download/v1.01/kfam.elf", PB_KF, "kfam.elf");
        p4_dlj_thread(NULL);
        ckw(!strcmp(g_dlj.outcome, "skipped") && !strcmp(g_dlj.why, "slot-unproven") && fsz(PB_KF) < 0,
           "...over a copy nobody can name: skipped (slot-unproven), nothing downloaded", g_dlj.why);
        put_s(GH_KF, KF_NG0);
        dl_job(43, "https://github.com/Org/kfam-ng/releases/download/v1.01/kfam.elf", PB_KF, "kfam.elf");
        p4_dlj_thread(NULL);
        ckw(!strcmp(g_dlj.outcome, "failed") && !g_dlj.why[0],
           "a release of the project GoldHEN's copy holds is not refused before the download (here the "
           "stand-in transport then fails it)", g_dlj.outcome);
        /* the bytes decide when the url names no project - after the download, at the choke point */
        /* # REWRITTEN 4.0.0: F8/VC-8 - this backstop ended `skipped`; the PS5 ends the same event
           `downloaded` with why slot-*, and the bytes did land in our folder: one word for both consoles */
        put_s(GH_KF, KF_NG1);
        dl_job(44, "test:" KSRC "/lite2.elf", PB_KF, "kfam.elf");
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj.want_restart = 1;                  /* asked for, and never said: nothing was staged */
        pthread_mutex_unlock(&g_dlj_lock);
        p4_dlj_thread(NULL);
        ckw(!strcmp(g_dlj.state, "done") && !strcmp(g_dlj.outcome, "downloaded") &&
           !strcmp(p4_job_outcome(&g_dlj), "downloaded") && !strcmp(g_dlj.why, "slot-other-project") &&
           !strcmp(g_dlj.msg, "Downloaded") && !g_dlj.restart[0] && !g_dlj.next[0] && !g_dlj.staged_how[0] &&
           has(PB_KF, "KFAM LITE 1.12") && has(GH_KF, "KFAM NG 1.01") && !g_dlj.staged[0],
           "a url that names no project: downloaded into our own folder (it follows), GoldHEN's NG copy kept - "
           "the job ends `downloaded` with why slot-other-project, the PS5's words for the same event (no "
           "restart said: nothing was staged)", g_dlj.outcome);
        ckw(g_dlj.nsteps >= 2 && !strcmp(g_dlj.steps[g_dlj.nsteps - 1].k, "stage") &&
           !strcmp(g_dlj.steps[g_dlj.nsteps - 1].state, "skipped") &&
           strstr(g_dlj.steps[g_dlj.nsteps - 1].msg, "another project's kfam"),
           "...its stage step skipped, in words", g_dlj.msg);
        put_s(GH_KF, KF_NONE);
        dl_job(48, "test:" KSRC "/lite2.elf", PB_KF, "kfam.elf");
        p4_dlj_thread(NULL);
        ckw(!strcmp(g_dlj.outcome, "downloaded") && !strcmp(g_dlj.why, "slot-unproven") && dlj_stage_is("skipped") &&
            has(GH_KF, "somebody's own build"),
            "...and over a copy nobody can name: `downloaded`, why slot-unproven", g_dlj.outcome);
        /* THE JOB'S OWN TEST, apply=1 with no pm= (VC-7): the job names GoldHEN's copy after the file
           and stages into it, so the check before the download refuses that case too - and only it */
        put_s(GH_KF, KF_LITE);
        dl_job_as(49, "test:" KSRC "/lite2.elf", PB_KF, "", 1);
        p4_dlj_thread(NULL);
        ckw(!strcmp(g_dlj.outcome, "staged") && dlj_stage_is("done") && has(GH_KF, "KFAM LITE 1.12"),
            "apply=1 with no pm=: the job stages its .elf into GoldHEN's copy of its own name (lite over lite)",
            g_dlj.outcome);
        put_s(GH_KF, KF_NG1);
        wipe(PB_DIR);
        dl_job_as(46, "https://github.com/Org/kfam-lite/releases/download/v1.12/kfam.elf", PB_KF, "", 1);
        p4_dlj_thread(NULL);
        ckw(!strcmp(g_dlj.outcome, "skipped") && !strcmp(g_dlj.why, "slot-other-project") && fsz(PB_KF) < 0 &&
            has(GH_KF, "KFAM NG 1.01"),
            "...so a lite release with apply=1 and no pm= over GoldHEN's NG copy is refused before a byte is "
            "fetched, as with pm=", g_dlj.outcome);
        dl_job_as(47, "https://github.com/Org/kfam-lite/releases/download/v1.12/kfam.elf", PB_KF, "", 0);
        p4_dlj_thread(NULL);
        ckw(!strcmp(g_dlj.outcome, "failed") && !g_dlj.why[0] && has(GH_KF, "KFAM NG 1.01"),
            "...while apply=0 with no pm= (a file the job never stages) is not refused: it goes to the download "
            "(here the stand-in transport fails it)", g_dlj.outcome);
        put_s(PB_KF, KF_LITE);
        put_s(GH_KF, KF_NG0);
        dl_job(45, "test:" KSRC "/ng1.elf", PB_KF, "kfam.elf");
        p4_dlj_thread(NULL);
        ckw(!strcmp(g_dlj.outcome, "staged") && has(GH_KF, "KFAM NG 1.01") && has(PB_KF, "KFAM NG 1.01"),
           "an NG update over a lite copy in our folder and NG's in GoldHEN's PASSES - our folder follows the "
           "delivery and is never a reason to refuse", g_dlj.outcome);

        /* 5. Run (a GET) never ranks a version of one project against the other's, and a Run the family
              check refuses STARTS NOTHING on this console: neither GoldHEN's copy - a
              project the press did not choose - nor ours. It answers the refusal as apply does. */
        /* # REWRITTEN 4.0.0: O1 - these checks pinned "GoldHEN's copy is kept and sent as it is"
           (g_gh_calls == 1); a refused Run now sends nothing (g_gh_calls == 0) and answers 409 */
        {
            pms_ran rr;
            wipe(RAN_DIR); unlink(JOURNAL_PATH); unlink(PB_DIR "/.kfam.ver");
            put_s(PB_KF, KF_LITE);                    /* known: lite 1.11 */
            put_s(GH_KF, KF_NG0);                     /* known: NG 1.00 - "older" by number */
            g_gh_calls = 0; g_gh_last[0] = 0;
            out_reset(); p4_load_send(SOCK, PB_KF, "kfam", "kfam.elf", NULL);
            ckw(g_gh_calls == 0 && strstr(g_out, "409 Conflict") &&
                strstr(out_body(), "\"ok\":false,\"error\":\"slot-other-project\"") &&
                strstr(out_body(), "\"other\":\"Org/kfam-ng\"") &&
                strstr(out_body(), "another project's kfam, so it was kept") &&
                has(GH_KF, "ng 1.00") && has(PB_KF, "lite 1.11") && !ran_read("kfam", &rr),
                "Run of lite 1.11 beside NG 1.00 in GoldHEN's folder: no version is ranked across projects and "
                "NOTHING is started - 409 slot-other-project naming NG, both copies untouched, no ran record",
                out_body());
            put_s(GH_KF, KF_NG1);                     /* NG by its marker, no version: never "older" */
            g_gh_calls = 0;
            out_reset(); p4_load_send(SOCK, PB_KF, "kfam", "kfam.elf", NULL);
            ckw(g_gh_calls == 0 && strstr(out_body(), "\"error\":\"slot-other-project\"") &&
                strstr(out_body(), "\"other\":\"Org/kfam-ng\"") && has(GH_KF, "KFAM NG 1.01"),
                "...nor beside an NG copy no version names, which 3.99.5's rule would have sent as it is "
                "(slot-unknown): nothing started", out_body());
            put_s(GH_KF, KF_NONE);
            g_gh_calls = 0;
            out_reset(); p4_load_send(SOCK, PB_KF, "kfam", "kfam.elf", NULL);
            ckw(g_gh_calls == 0 && strstr(g_out, "409 Conflict") && strstr(out_body(), "\"error\":\"slot-unproven\"") &&
                !strstr(out_body(), "\"other\"") && strstr(out_body(), "could not be named, so it was kept") &&
                has(GH_KF, "somebody") && !ran_read("kfam", &rr),
                "...a GoldHEN copy nobody can name: nothing started either - 409 slot-unproven, in words",
                out_body());
            put_s(GH_KF, KF_LITE2);
            g_gh_calls = 0;
            out_reset(); p4_load_send(SOCK, PB_KF, "kfam", "kfam.elf", NULL);
            ckw(g_gh_calls == 1 && !strcmp(g_gh_last, GH_KF) && strstr(out_body(), "\"why\":\"slot-unknown\"") &&
                has(GH_KF, "KFAM LITE 1.12"),
                "...while the same project's copy is ranked as before (slot-unknown: no version names it) and sent",
                out_body());
            /* the same project, ours newer by its note: staged and started, as 3.99.5 did */
            char nt[400];
            put_s(PB_KF, KF_LITE2);
            pms_note_format(nt, sizeof(nt), "1.12", sl2, "console", 7, NULL, NULL);
            dl_take_note(PB_DIR, "kfam.elf", nt);
            put_s(GH_KF, KF_LITE);                    /* known: lite 1.11 */
            g_gh_calls = 0;
            out_reset(); p4_load_send(SOCK, PB_KF, "kfam", "kfam.elf", NULL);
            ckw(g_gh_calls == 1 && !strcmp(g_gh_last, PB_KF) && strstr(out_body(), "\"ok\":true") &&
                strstr(out_body(), "\"staged\":true") && has(GH_KF, "KFAM LITE 1.12"),
                "lite 1.12 beside GoldHEN's lite 1.11: one project, ours newer - staged into GoldHEN's copy and "
                "started", out_body());
            /* THE RACE: the check passes (lite beside lite), and GoldHEN's copy becomes NG's before the
               stage takes the lock - the choke point refuses, and nothing at all is sent */
            put_s(GH_KF, KF_LITE);
            wipe(RAN_DIR);
            g_gh_calls = 0;
            g_unlock_watch = &g_stage_lock;
            g_unlock_hook = swap_gh_to_ng;
            out_reset(); p4_load_send(SOCK, PB_KF, "kfam", "kfam.elf", NULL);
            int hooked = g_unlock_hook == NULL;
            g_unlock_hook = NULL;
            g_unlock_watch = NULL;
            ckw(hooked && g_gh_calls == 0 && strstr(g_out, "409 Conflict") &&
                strstr(out_body(), "\"error\":\"slot-other-project\"") && strstr(out_body(), "\"other\":\"Org/kfam-ng\"") &&
                has(GH_KF, "KFAM NG 1.01") && has(PB_KF, "KFAM LITE 1.12") && !ran_read("kfam", &rr),
                "...but when GoldHEN's copy becomes NG's between the check and the stage, the choke point keeps it "
                "and NOTHING is sent - not our lite, whose project the choke point just refused (409 naming NG)",
                out_body());
            wipe(RAN_DIR); unlink(PB_DIR "/.kfam.ver");
        }

        /* 6. the phone's place: p4_place_elf goes through the same choke point */
        put_s(GH_KF, KF_NG1);
        wipe(PB_DIR);
        {
            char dst[700], fs[65], mir[700];
            int prc = p4_place_elf(KSRC "/lite2.elf", "kfam.elf", "kfam", "", "phone", 0, 0, dst, sizeof(dst), fs,
                                   mir, sizeof(mir), other, sizeof(other));
            ck(prc == P4_ERR_OTHER_PROJECT && !strcmp(other, "Org/kfam-ng") && has(GH_KF, "KFAM NG 1.01") &&
               fsz(PB_KF) < 0 && !mir[0],
               "a phone's lite over NG's copy: P4_ERR_OTHER_PROJECT naming NG - nothing written, our copy included");
            prc = p4_place_elf(KSRC "/lite2.elf", "kfam.elf", "kfam", "", "phone", 0, P4_PUB_REPLACE_OTHER, dst,
                               sizeof(dst), fs, mir, sizeof(mir), other, sizeof(other));
            ck(prc == 0 && has(GH_KF, "KFAM LITE 1.12") && has(PB_KF, "KFAM LITE 1.12"),
               "...with P4_PUB_REPLACE_OTHER (a marked POST's second press): placed, and our copy too");
        }

        /* 7. the boot keep (pb_keep_one) names each copy's project for pms_keep_decide */
        {
            char nt[400];
            size_t mark;
            wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); unlink(JOURNAL_PATH);
            /* NG 2.00 delivered by a press beside a lite bundle (1.11) and lite in GoldHEN's folder:
               3.99.5 kept the file as newer AND staged it over GoldHEN's lite copy */
            put_s(PB_KF, KF_NG1);
            pms_note_format(nt, sizeof(nt), "2.00", sn1, "pc", 7, NULL, NULL);
            dl_take_note(PB_DIR, "kfam.elf", nt);
            put_s(GH_KF, KF_LITE);
            mark = g_log_n;
            pb_keep_one(&KF_BUNDLE_ROW);
            ck(has(PB_KF, "KFAM NG 1.01") && strstr(g_log + mark, "kfam.elf kept (other-project)") &&
               has(GH_KF, "lite 1.11"),
               "boot: NG in our folder beside the lite bundle is kept (other-project), and GoldHEN's lite copy is "
               "never given NG");
            /* NG 1.01 named older than the bundle (1.11): 3.99.5 put the bundle back over it */
            pms_note_format(nt, sizeof(nt), "1.01", sn1, "pc", 7, NULL, NULL);
            dl_take_note(PB_DIR, "kfam.elf", nt);
            wipe(GH_PAYLOAD_DIR);
            mark = g_log_n;
            pb_keep_one(&KF_BUNDLE_ROW);
            ck(has(PB_KF, "KFAM NG 1.01") && strstr(g_log + mark, "kfam.elf kept (other-project)"),
               "...even named OLDER than the bundle: no version is ranked across projects (3.99.5 wrote lite back)");
            /* a family file nobody can name, under a note that calls it older */
            put_s(PB_KF, KF_NONE);
            pms_note_format(nt, sizeof(nt), "0.1", sx, "pc", 7, NULL, NULL);
            dl_take_note(PB_DIR, "kfam.elf", nt);
            mark = g_log_n;
            pb_keep_one(&KF_BUNDLE_ROW);
            ck(has(PB_KF, "somebody's own build") && strstr(g_log + mark, "kfam.elf kept (unproven)"),
               "a family file whose project cannot be proven is kept (unproven), never replaced by the bundle");
            /* the same project still goes through every step: lite 1.12 delivered, GoldHEN's lite 1.11 */
            put_s(PB_KF, KF_LITE2);
            pms_note_format(nt, sizeof(nt), "1.12", sl2, "pc", 7, NULL, NULL);
            dl_take_note(PB_DIR, "kfam.elf", nt);
            put_s(GH_KF, KF_LITE);
            pb_keep_one(&KF_BUNDLE_ROW);
            ck(has(PB_KF, "KFAM LITE 1.12") && has(GH_KF, "KFAM LITE 1.12"),
               "...while lite 1.12 delivered beside GoldHEN's lite 1.11 is kept and staged into it (step 3, one project)");
            wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); unlink(JOURNAL_PATH);
        }

        /* 8. the rows report `from` */
        wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); unlink(JOURNAL_PATH);
        cache_forget();
        put_s(PB_KF, KF_LITE2);
        put_s(GH_KF, KF_NG1);
        ck(ran_write("kfam", sn1, GH_KF, "run") == 0, "(a ran record for NG's copy)");
        out_reset(); p4_payloads_route(SOCK, "/api/payloads");
        wait_worker();
        out_reset(); p4_payloads_route(SOCK, "/api/payloads"); dump("payloads_family");
        wipe(PB_DIR); wipe(GH_PAYLOAD_DIR); wipe(RAN_DIR); unlink(JOURNAL_PATH);
        pthread_mutex_lock(&g_dlj_lock);
        g_dlj = keep_job;
        pthread_mutex_unlock(&g_dlj_lock);
    }

    wait_worker();
    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


# ---- THE LOADER PROGRAM (3.99.5, C6/G0) ---------------------------------------------------------
# gh_send_payload_fd and the heap ladder, lifted verbatim, with the socket calls, the heap and read()
# stood in for (the console's by-name gh_send_payload is gone - send_named, in
# the program, opens a file for the checks that go by name). GoldHEN's loader stops listening when :9090 is opened and closed with nothing sent,
# so the hand-over must have its buffer and its first bytes before it connects, and a file that
# stops part-way must never be handed over as if it were whole.
LOADER_PRE = r"""/* GENERATED by tools/test_ps4_send_guards.py - the loader program. Nothing is sent anywhere: the
   "socket" only counts what it was given. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/stat.h>
#if defined(_WIN32) || defined(__MINGW32__)
__attribute__((constructor)) static void pms_force_binary(void) { _fmode = O_BINARY; }
struct timeval { long tv_sec, tv_usec; };
#else
#include <sys/time.h>
#endif
#define SOCKFD 1077
struct sockaddr { int x; };
struct in_addr { unsigned s_addr; };
struct sockaddr_in { int sin_family; unsigned short sin_port; struct in_addr sin_addr; };
struct linger { int l_onoff, l_linger; };
#define AF_INET 2
#define SOCK_STREAM 1
#define SOL_SOCKET 0xffff
#define SO_RCVTIMEO 0x1006
#define SO_SNDTIMEO 0x1005
#define SO_LINGER 0x0080
static int g_socks, g_conn, g_conn_fail, g_closed, g_linger0, g_linger_at_close, g_write_fail;
static long long g_sent;
static int g_heap_ok = 1;
static size_t g_heap_max;
static int g_reads, g_read_fail_at, g_read_eof_at;
static int socket(int a, int b, int c) { (void)a; (void)b; (void)c; g_socks++; return SOCKFD; }
static int setsockopt(int s, int l, int o, const void *v, size_t n) {
    (void)l; (void)n;
    if (s == SOCKFD && o == SO_LINGER) {
        const struct linger *lg = (const struct linger *)v;
        if (lg->l_onoff == 1 && lg->l_linger == 0) g_linger0 = 1;
    }
    return 0;
}
static unsigned short htons(unsigned short p) { return p; }
static unsigned inet_addr(const char *s) { (void)s; return 0x0100007fu; }
static int connect(int s, const struct sockaddr *a, size_t n) {
    (void)s; (void)a; (void)n;
    g_conn++;
    return g_conn_fail ? -1 : 0;
}
/* what the "socket" took, in order - the first 256 KiB of it - so the sha the hand-over
   hands back can be compared with the bytes the loader really got */
static unsigned char g_cap[1 << 18];
static long long g_cap_n;
static int write_all(int fd, const char *b, size_t n) {
    if (fd != SOCKFD || g_write_fail) return -1;
    size_t k = n;
    if (g_cap_n + (long long)k > (long long)sizeof(g_cap)) k = (size_t)((long long)sizeof(g_cap) - g_cap_n);
    memcpy(g_cap + g_cap_n, b, k);
    g_cap_n += (long long)k;
    g_sent += (long long)n;
    return 0;
}
static int pms_close(int fd) {
    if (fd == SOCKFD) { g_closed++; g_linger_at_close = g_linger0; return 0; }
    return close(fd);
}
#define close(fd) pms_close(fd)
static void *pms_malloc(size_t n) {
    if (n > g_heap_max) g_heap_max = n;
    return g_heap_ok ? malloc(n) : NULL;
}
#define malloc(n) pms_malloc(n)
static ssize_t pms_read(int fd, void *b, size_t n) {
    g_reads++;
    if (g_read_fail_at && g_reads == g_read_fail_at) { errno = EIO; return -1; }
    if (g_read_eof_at && g_reads == g_read_eof_at) return 0;
    return read(fd, b, n);
}
#define read(fd, b, n) pms_read(fd, b, n)
"""

LOADER_MAIN = r"""
static int g_n, g_fail;
static void ck(int c, const char *what) {
    g_n++;
    if (!c) g_fail++;
    printf("  %s %s\n", c ? "ok  " : "FAIL", what);
}
static void reset(void) {
    g_socks = g_conn = g_conn_fail = g_closed = g_linger0 = g_linger_at_close = g_write_fail = 0;
    g_sent = 0;
    g_cap_n = 0;
    g_heap_ok = 1;
    g_heap_max = 0;
    g_reads = g_read_fail_at = g_read_eof_at = 0;
}
/* the sha256 of what the "socket" took, with the lane's own sha256 */
static void cap_sha(char out[72]) {
    pms_sha256_t c;
    pms_sha256_init(&c);
    pms_sha256_update(&c, g_cap, (size_t)g_cap_n);
    pms_sha256_final(&c, out, 72);
}
/* A FILE BY ITS NAME, opened here and handed to the lifted hand-over - what the console's
   gh_send_payload did until its one caller, the self-swap, moved to the
   file it opened and checked; the checks of the hand-over itself still go through a name */
static int send_named(const char *path, char *why, size_t wsz) {
    return gh_send_payload_fd(open(path, O_RDONLY), path, why, wsz, NULL);
}
static void make(const char *p, long n) {
    FILE *f = fopen(p, "wb");
    for (long i = 0; f && i < n; i++) fputc(i ? (int)(i & 0x7f) : 0x7f, f);
    if (f) fclose(f);
}
int main(void) {
    char why[200];
    int rc;
    make("loader-big.elf", 200000);
    make("loader-small.elf", 1000);
    make("loader-empty.elf", 0);
    remove("loader-none.elf");
    printf("== gh_send_payload_fd: :9090 is opened only with an ELF to send, and never told a cut one is whole ==\n");
    reset();
    rc = send_named("loader-big.elf", why, sizeof(why));
    ck(rc == 0 && g_conn == 1 && g_sent == 200000 && g_closed == 1 && !g_linger0,
       "a payload is sent whole, once, and the socket closed cleanly");
    ck(g_heap_max > 0 && g_heap_max <= 65536, "...in chunks of at most 64 KB of the heap, never a megabyte of GoldHEN's");
    reset(); g_heap_ok = 0;
    rc = send_named("loader-small.elf", why, sizeof(why));
    ck(rc != 0 && g_socks == 0 && g_conn == 0 && strstr(why, "short of memory") != NULL,
       "the heap refuses: said in words, and :9090 is never opened (a bare connect stops the loader)");
    reset(); g_read_fail_at = 1;
    rc = send_named("loader-small.elf", why, sizeof(why));
    ck(rc != 0 && g_socks == 0 && g_conn == 0 && strstr(why, "could not be read") != NULL,
       "the file cannot be read: :9090 is never opened");
    reset();
    rc = send_named("loader-empty.elf", why, sizeof(why));
    ck(rc != 0 && g_conn == 0 && strstr(why, "not on this console") != NULL, "an empty file: never opened");
    reset();
    rc = send_named("loader-none.elf", why, sizeof(why));
    ck(rc != 0 && g_conn == 0, "a missing file: never opened");
    reset(); g_read_fail_at = 2;
    rc = send_named("loader-big.elf", why, sizeof(why));
    ck(rc != 0 && g_conn == 1 && g_sent == 65536 && g_closed == 1 && g_linger_at_close &&
       strstr(why, "could not be read whole") != NULL,
       "a read that fails part-way: the loader gets a reset, never a clean end after a cut ELF");
    reset(); g_read_eof_at = 2;
    rc = send_named("loader-big.elf", why, sizeof(why));
    ck(rc != 0 && g_linger_at_close, "...and so does a file that ends before its size");
    reset(); g_write_fail = 1;
    rc = send_named("loader-big.elf", why, sizeof(why));
    ck(rc != 0 && g_conn == 1 && g_closed == 1 && !g_linger0 && strstr(why, "did not take all of it") != NULL,
       "the loader stops taking it: said so, and the socket closed as it is");
    reset(); g_conn_fail = 1;
    rc = send_named("loader-small.elf", why, sizeof(why));
    ck(rc != 0 && g_closed == 1 && strstr(why, "not listening") != NULL,
       "the loader is not listening: said so, and the socket closed");

    printf("== the hand-over says which bytes went - the sha of what it streamed ==\n");
    {
        char ssha[72], csha[72];
        reset(); snprintf(ssha, sizeof(ssha), "untouched");
        rc = gh_send_payload_fd(open("loader-big.elf", O_RDONLY), "loader-big.elf", why, sizeof(why), ssha);
        cap_sha(csha);
        ck(rc == 0 && g_sent == 200000 && g_cap_n == 200000 && strlen(ssha) == 64 && !strcmp(ssha, csha),
           "a payload sent whole: the sha handed back is the sha256 of exactly the bytes the loader took, "
           "every chunk of them (200000 bytes in 64 KB chunks)");
        ck(!strcmp(ssha, "@SHA_LOADER_BIG@"), "...which is the file's own sha256 (hashlib's)");
        ck(g_heap_max > 0 && g_reads == (int)((200000 + (long long)g_heap_max - 1) / (long long)g_heap_max) + 1,
           "...taken from the chunks as they were sent - no second read of the file (a 51 MB ELF is read once)");
        reset(); snprintf(ssha, sizeof(ssha), "untouched"); g_read_fail_at = 2;
        rc = gh_send_payload_fd(open("loader-big.elf", O_RDONLY), "loader-big.elf", why, sizeof(why), ssha);
        ck(rc != 0 && !strcmp(ssha, "untouched"),
           "a send that is cut part-way hands back no sha: nothing whole went, so nothing is named");
        reset(); snprintf(ssha, sizeof(ssha), "untouched"); g_read_eof_at = 3;
        rc = gh_send_payload_fd(open("loader-big.elf", O_RDONLY), "loader-big.elf", why, sizeof(why), ssha);
        ck(rc != 0 && !strcmp(ssha, "untouched"), "...nor one whose file ends before its size");
        reset(); snprintf(ssha, sizeof(ssha), "untouched"); g_write_fail = 1;
        rc = gh_send_payload_fd(open("loader-big.elf", O_RDONLY), "loader-big.elf", why, sizeof(why), ssha);
        ck(rc != 0 && !strcmp(ssha, "untouched"), "...nor one the loader stopped taking");
        reset(); snprintf(ssha, sizeof(ssha), "untouched"); g_conn_fail = 1;
        rc = gh_send_payload_fd(open("loader-small.elf", O_RDONLY), "loader-small.elf", why, sizeof(why), ssha);
        ck(rc != 0 && !strcmp(ssha, "untouched"), "...nor one the loader was not listening for");
        reset();
        rc = gh_send_payload_fd(open("loader-small.elf", O_RDONLY), "loader-small.elf", why, sizeof(why), NULL);
        ck(rc == 0 && g_sent == 1000, "a caller that asks for no sha is sent to as before");
    }
    remove("loader-big.elf");
    remove("loader-small.elf");
    remove("loader-empty.elf");
    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    printf("%s\n", g_fail ? "SOME CHECKS FAILED" : "all checks passed");
    return g_fail ? 1 : 0;
}
"""


# ---- THE api:2 PROGRAM (3.99.5) ------------------------------------------------------------------
# The PS4's whole payload bookkeeping - the sha cache and its worker, the journal, the ran records,
# naming a copy by its bytes, the one primary GoldHEN copy, the publish with the A5 inference, the
# boot keep rule, the power-cut recovery, C6 - and the routes built on it (/api/payloads, the queue
# row, /api/download/status, apply, record, taken, step, the Run guard, the phone's place, the PC
# order), lifted out of server_ps4.c by its block markers and driven against a temporary folder.
# The documents the routes answer are written to files and read back below as JSON, which is how a
# 3.99.4 page or companion would read them: a cut document is a failure here as it is there.

E7_HEAD = "/* THE PC THIS CONSOLE ASKS ABOUT A RELEASE BEFORE IT ASKS GITHUB"
E7_INCLUDE = '#include "github_lane.h"'


# ---- THE USB LISTER PROGRAM (4.0.0, CONTRACT A9) ---------------------------------------------------
# usb_scan / usb_pkg_facts / build_library_json_locked lifted verbatim, over a temporary folder that
# stands in for /mnt/usb0..7, holding the shared builder's SYNTHETIC packages (tools/fixtures/
# pkg_builder.py - no commercial bytes). It dumps the library document it builds; the script reads it
# as JSON. The same harness is built a second time from the 3.99.5 source (git show 8401f8a, when the
# repository is there), so the PS4 rows can be held equal to what they were before A9.
USB_PRE = r"""/* GENERATED by tools/test_ps4_send_guards.py - the USB lister program (4.0.0, CONTRACT A9). Every
   absolute path is moved under PMS_ROOT; nothing is sent anywhere. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <errno.h>
#include <unistd.h>
#include <fcntl.h>
#include <time.h>
#include <pthread.h>
#include <dirent.h>
#include <utime.h>
#include <sys/types.h>
#include <sys/stat.h>
#if defined(_WIN32) || defined(__MINGW32__)
__attribute__((constructor)) static void pms_force_binary(void) { _fmode = O_BINARY; }
#endif
@PREAD_SHIM@
#include "pms_ftype.h"
#define PMS_ROOT "@ROOT@"
#define PMS_OUT  "@OUT@"
static void ilog(const char *fmt, ...) { (void)fmt; }
static long long g_ms = 1000000;
static long long now_ms(void) { return g_ms; }
/* every absolute console path lives under the test folder; every open of a .pkg is counted */
static int g_pkg_opens;
static const char *rp(const char *p, char *buf, size_t sz) {
    if (p && p[0] == '/') { snprintf(buf, sz, "%s%s", PMS_ROOT, p); return buf; }
    return p;
}
static int pms_open(const char *p, int fl, ...) {
    char b[1400];
    size_t l = p ? strlen(p) : 0;
    if (l > 4 && !strcasecmp(p + l - 4, ".pkg")) g_pkg_opens++;
    return open(rp(p, b, sizeof(b)), fl);
}
static int pms_stat(const char *p, struct stat *st) { char b[1400]; return stat(rp(p, b, sizeof(b)), st); }
static DIR *pms_opendir(const char *p) { char b[1400]; return opendir(rp(p, b, sizeof(b))); }
#define open(...)  pms_open(__VA_ARGS__)
#define stat(p, s) pms_stat(p, s)
#define opendir(p) pms_opendir(p)
/* the installed half of the library, which this program does not test: no titles */
static int console_titles_cached(void *rows, int max) { (void)rows; (void)max; return 0; }
static long long installed_app_pkg(const char *tid) { (void)tid; return 0; }
static int icon_path_for(const char *tid, char *out, size_t n) { (void)tid; (void)out; (void)n; return 0; }
"""

USB_MAIN = r"""
static int g_n, g_fail;
static void ck(int c, const char *what) {
    g_n++;
    if (!c) g_fail++;
    printf("  %s %s\n", c ? "ok  " : "FAIL", what);
}
static void dump(const char *name, const char *doc) {
    char p[900];
    snprintf(p, sizeof(p), "%s/%s.json", PMS_OUT, name);
    FILE *f = fopen(p, "wb");
    if (!f) { printf("  (could not dump %s)\n", name); return; }
    fputs(doc ? doc : "", f);
    fclose(f);
}
int main(void) {
    printf("== the USB lister (4.0.0 A9): every package on a stick, a PS5 one for what its header says ==\n");
    char *d1 = build_library_json_locked();
    ck(d1 != NULL, "the library document is built");
    dump(@DUMP@, d1);
#if !defined(PMS_BASELINE) && !defined(PMS_ONE_LISTING)
    long r1 = g_usb_facts_reads;
    int o1 = g_pkg_opens;
    printf("    (first listing: %ld header reads, %d package opens)\n", r1, o1);
    g_ms += 30000;                                    /* the 20 s scan memo has run out */
    char *d2 = build_library_json_locked();
    ck(d1 && d2 && !strcmp(d1, d2), "a second listing (the scan memo expired) answers the same document");
    ck(r1 > 0 && g_usb_facts_reads == r1 && g_pkg_opens == o1,
       "...and reads no package header again - facts are memoised per (path, size, mtime)");
    {
        char b[1400];
        struct stat st;
        struct utimbuf u;
        stat("/mnt/usb0/PS5/ps5_base.pkg", &st);
        u.actime = st.st_mtime + 10;
        u.modtime = st.st_mtime + 10;
        utime(rp("/mnt/usb0/PS5/ps5_base.pkg", b, sizeof(b)), &u);
    }
    g_ms += 30000;
    char *d3 = build_library_json_locked();
    ck(d3 && g_usb_facts_reads == r1 + 1, "a package whose mtime moved is read again - and only that one");
    {
        /* 4.0.0: the memo is keyed on the SIZE too - a file rewritten to another length
           within one second (its mtime as it was) is read again. A PS5 package: the PS4 rows are compared
           with 3.99.5's lister over this same folder afterwards. */
        char b[1400];
        struct stat st;
        struct utimbuf u;
        stat("/mnt/usb0/PS5/ps5_dlc.pkg", &st);
        FILE *f = fopen(rp("/mnt/usb0/PS5/ps5_dlc.pkg", b, sizeof(b)), "ab");
        if (f) { fputs("0123456789abcdef", f); fclose(f); }
        u.actime = st.st_mtime;
        u.modtime = st.st_mtime;
        utime(b, &u);
        long r3 = g_usb_facts_reads;
        g_ms += 30000;
        char *d4 = build_library_json_locked();
        ck(d4 && g_usb_facts_reads == r3 + 1,
           "a package whose size changed and whose mtime did not is read again - and only that one");
        free(d4);
    }
    free(d2);
    free(d3);
#endif
#ifdef PMS_CAP
    /* MORE PACKAGES THAN THE LIST HAS ROWS, LISTED AGAIN AND AGAIN. The walk
       goes on until the list is all PS4 rows, so it visits PMS_CAP_FILES packages; a memo that
       cannot hold that many must still keep what it holds (PMS_CAP_KEPT of them) instead of missing
       on every file, and one that can must read nothing twice. */
    {
        long r1 = g_usb_facts_reads;
        int o1 = g_pkg_opens;
        printf("    (first listing: %ld header reads, %d package opens; the memo keeps %d)\n", r1, o1,
               PMS_CAP_KEPT);
        ck(r1 == PMS_CAP_FILES && o1 == PMS_CAP_OPENS,
           "the first listing reads each package once - and a PS5 package met when no PS5 package can take a "
           "row any more is only asked whether it is a PS4 one (one open, not the PS5 header's two)");
        g_ms += 30000;                                /* the 20 s scan memo has run out */
        char *d2 = build_library_json_locked();
        long r2 = g_usb_facts_reads;
        int o2 = g_pkg_opens;
        ck(d1 && d2 && !strcmp(d1, d2), "a second listing answers the same document");
        ck(r2 - r1 == PMS_CAP_FILES - PMS_CAP_KEPT && o2 - o1 == PMS_CAP_FILES - PMS_CAP_KEPT,
           "...and reads again only the packages the memo had no room for (none when it holds them all) - "
           "never every one of them, the way a ring smaller than the scan did");
        g_ms += 30000;
        char *d3 = build_library_json_locked();
        ck(d3 && !strcmp(d1, d3) && g_usb_facts_reads - r2 == PMS_CAP_FILES - PMS_CAP_KEPT &&
           g_pkg_opens - o2 == PMS_CAP_FILES - PMS_CAP_KEPT,
           "...and a third listing the same: what the memo holds stays held - nothing is put out of it for a "
           "file it has no room for");
        ck(g_usb_facts_n == PMS_CAP_KEPT, "the memo holds the packages the scan visited, up to USB_FACTS_MAX");
#if PMS_CAP_KEPT == PMS_CAP_FILES
        {
            /* TEN LISTED PS5 PACKAGES DELETED: ten that met a full list before (the PS4 reader said no
               to them, the PS5 one was not asked) take their rows - each read once, by the PS5 reader */
            char gone[10][256];
            int ng = 0;
            for (int i = 0; i < g_usb_n && ng < 10; i++) {
                if (strcmp(g_usb[i].plat, "PS5")) continue;
                char b[1400];
                snprintf(gone[ng], sizeof(gone[ng]), "%s", g_usb[i].file);
                unlink(rp(g_usb[i].path, b, sizeof(b)));
                ng++;
            }
            long r3 = g_usb_facts_reads;
            int o3 = g_pkg_opens;
            g_ms += 30000;
            char *d4 = build_library_json_locked();
            int n4 = 0, n5 = 0, back = 0;
            for (int i = 0; i < g_usb_n; i++) {
                if (!strcmp(g_usb[i].plat, "PS4")) n4++;
                if (!strcmp(g_usb[i].plat, "PS5")) n5++;
                for (int k = 0; k < ng; k++) if (!strcmp(g_usb[i].file, gone[k])) back++;
            }
            ck(ng == 10 && d4 && g_usb_n == 200 && n4 == 1 && n5 == 199 && !back,
               "ten listed PS5 packages deleted: ten others take their rows - 200 rows again, the PS4 package "
               "first, none of the deleted ones");
            ck(g_usb_facts_reads - r3 == 10 && g_pkg_opens - o3 == 10,
               "...each of the ten read once, by the PS5 reader alone (the PS4 reader had said no to those very "
               "bytes) - nothing else read");
            ck(g_usb_facts_n == PMS_CAP_FILES - 10, "...and the memo lets go of the ten deleted files");
            long r4 = g_usb_facts_reads;
            int o4 = g_pkg_opens;
            g_ms += 30000;
            char *d5 = build_library_json_locked();
            ck(d4 && d5 && !strcmp(d4, d5) && g_usb_facts_reads == r4 && g_pkg_opens == o4,
               "...and the listing after that reads nothing");
            /* EVERY STICK TAKEN OUT: nothing left to remember, nothing kept */
            char m1[1400], m2[1400];
            snprintf(m1, sizeof(m1), "%s/mnt", PMS_ROOT);
            snprintf(m2, sizeof(m2), "%s/mnt.out", PMS_ROOT);
            int moved = rename(m1, m2) == 0;
            g_ms += 30000;
            char *d6 = build_library_json_locked();
            ck(moved && d6 && g_usb_n == 0 && g_usb_facts_n == 0 && g_usb_facts == NULL,
               "every stick taken out: no row, and the memo keeps nothing");
            if (moved) rename(m2, m1);
            free(d4);
            free(d5);
            free(d6);
        }
#endif
        free(d2);
        free(d3);
    }
#endif
    free(d1);
    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    return g_fail ? 1 : 0;
}
"""


def usb_parts(src, cheat):
    """The lister and the library builder, lifted from `src` (today's or 3.99.5's server_ps4.c), and the
    json_str_after the package header reader (shared/pms_ftype.h) needs, from cheat_core.h."""
    return [
        extract(cheat, "static const char *json_str_after_lim(", "json_str_after_lim"),
        extract(cheat, "static const char *json_str_after(", "json_str_after"),
        extract(src, "static int p4_utf8_need(", "p4_utf8_need"),
        extract(src, "static void json_escape(", "json_escape"),
        span_text(src, "#define MAX_TITLES 512", "typedef struct {\n    ps4_title_t *rows;"),
        span_text(src, "#define PKG_MAGIC_PS4 0x7F434E54u", "/* One key out of a param.sfo."),
        extract(src, "static void sfo_find(", "sfo_find"),
        extract(src, "static int pkg_file_facts(", "pkg_file_facts"),
        extract(src, "static const char *kind_for_category(", "kind_for_category"),
        extract(src, "#define USBPKG_MAX 200", "usb_scan"),
        extract(src, "/* Title id out of a content id (EP0786-CUSA02365_00-", "tid_from_cid"),
        extract(src, "static usbpkg_t g_usb[USBPKG_MAX];", "build_library_json_locked"),
    ]


def usb_tree(root):
    """The sticks: PS5 packages (FIH, LIH, one with no id in its name, one whose header cannot be read),
    PS4 packages, a file named .pkg that is none, a dot file, a folder too deep. {file name: facts}."""
    sys.path.insert(0, os.path.join(HERE, "fixtures"))
    import pkg_builder as PB
    std = PB.standard()
    want = {}

    def put(rel, data, facts=None):
        p = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        PB.write(p, data, age_s=7200)
        if facts is not None:
            want[rel.rsplit("/", 1)[-1]] = (rel, facts)

    for k in ("ps5_base.pkg", "ps5_dlc.pkg", "ps5_patch_flag.pkg", "ps5_update.pkg"):
        put("mnt/usb0/PS5/" + k, std[k], dict(std[k].facts))
    dig = PB.fih(title_id="PPSA30553", title="Digging Game")
    put("mnt/usb0/PS5/DIGGING_GAME.pkg", dig, dict(dig.facts))
    put("mnt/usb0/PS5/SYNTH-PPSA90001.pkg", PB.malformed()["fih_format_0"],
        {"title_id": "PPSA90001", "kind": "base", "platform": "PS5", "unreadable": True})
    put("mnt/usb1/a/b/c/ps5_app.pkg", std["ps5_app.pkg"], dict(std["ps5_app.pkg"].facts))
    put("mnt/usb1/a/b/c/d/too_deep.pkg", std["ps5_retail.pkg"])
    put("mnt/usb1/ps5_retail.pkg", std["ps5_retail.pkg"], dict(std["ps5_retail.pkg"].facts))
    for k in ("ps4_base.pkg", "ps4_update.pkg", "ps4_dlc.pkg"):
        put("mnt/usb2/PS4/" + k, std[k], dict(std[k].facts))
    put("mnt/usb2/junk.pkg", PB.malformed()["random_4k"])
    put("mnt/usb2/.hidden.pkg", std["ps4_base.pkg"])
    # 4.0.0 (F4, O5): THE PS5'S OWN LISTER'S RULE for a title id - the header's only when it has a
    # title id's shape ([A-Z]{4}[0-9]{5}), else the file name's - and NO ROW when neither has one. The
    # header reader hands a param.json's titleId over as written ("titleId":12345 reads "12345"). The
    # names carry an id other than the content id's, so the row shows which one was taken.
    num = PB.fih(title_id="PPSA30561", pjson=PB.param_json(title_id=12345, cid=PB.content_id("PPSA30561"),
                                                           titles={"en-US": "Number Id"}))
    bad = PB.fih(title_id="PPSA30562", pjson=PB.param_json(title_id="CUSA90{01", cid=PB.content_id("PPSA30562"),
                                                           titles={"en-US": "Bad Id"}))
    put("mnt/usb0/PS5/NUMID-PPSA30571.pkg", num,
        {"title_id": "PPSA30571", "kind": "base", "platform": "PS5", "unreadable": True,
         "tid_from": "file name - its header's titleId is the number 12345"})
    put("mnt/usb0/PS5/BADID_PPSA30572.pkg", bad,
        {"title_id": "PPSA30572", "kind": "base", "platform": "PS5", "unreadable": True,
         "tid_from": "file name - its header's titleId CUSA90{01 is no title id"})
    put("mnt/usb0/PS5/JUNKID.pkg", bad)                            # an id that is none, none in the name
    put("mnt/usb0/PS5/NOID.pkg", PB.malformed()["fih_format_0"])   # no header to read, no id in the name
    return want


def frame_of(cc, tmp, prog, fn, tag):
    """`fn`'s stack frame in `prog` at -O0, as this compiler reports it with
    -Wframe-larger-than (gcc: "In function 'fn'" then "the frame size of N bytes"; clang: "stack frame
    size (N) ... in 'fn'" or "stack frame size of N bytes in function 'fn'"). None when it says nothing.
    gcc shares one stack slot between locals of different blocks even at -O0, which hides a new local
    in a branch; -fstack-reuse=none gives every local its own, as clang -O0 (and so orbis-clang) does."""
    cfile = os.path.join(tmp, "frame_%s.c" % tag)
    io.open(cfile, "w", encoding="utf-8", newline="\n").write(prog)
    ver = subprocess.run([cc, "--version"], capture_output=True, text=True).stdout.lower()
    reuse = [] if "clang" in ver else ["-fstack-reuse=none"]
    # the C locale: in a UTF-8 one gcc quotes a name with typographic quotes
    env = dict(os.environ, LC_ALL="C", LANG="C")
    r = subprocess.run([cc, "-O0", "-c", "-Wframe-larger-than=1", "-pthread", "-I" + SHARED] + reuse +
                       ["-o", os.path.join(tmp, "frame_%s.o" % tag), cfile], capture_output=True, text=True,
                       env=env, errors="replace")
    cur = None
    for line in r.stderr.splitlines():
        m = re.search(r"In function \W*([A-Za-z_][A-Za-z_0-9]*)", line)
        if m:
            cur = m.group(1)
            continue
        m = re.search(r"frame size of (\d+) bytes is larger", line)
        if m and cur == fn:
            return int(m.group(1))
        m = re.search(r"stack frame size \(?(?:of )?(\d+)\)?.*?in (?:function )?\W*([A-Za-z_][A-Za-z_0-9]*)", line)
        if m and m.group(2) == fn:
            return int(m.group(1))
    if r.returncode != 0:
        print(r.stderr[-1500:])
    return None


def usb_cap_tree(root, n5=205):
    """A stick of `n5` PS5 packages - more than the list's 200 rows - scanned before a
    second stick holding one PS4 package. {file name: facts} of the PS4 one."""
    sys.path.insert(0, os.path.join(HERE, "fixtures"))
    import pkg_builder as PB
    tiny = PB.malformed()["fih_magic_only"]          # a FIH wrapper and nothing to read: the name's id
    for i in range(n5):
        p = os.path.join(root, "mnt", "usb0", "CAP", "CAP_PPSA4%04d.pkg" % i)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        PB.write(p, tiny, age_s=7200)
    std = PB.standard()
    p = os.path.join(root, "mnt", "usb1", "ps4_base.pkg")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    PB.write(p, std["ps4_base.pkg"], age_s=7200)
    return {"ps4_base.pkg": dict(std["ps4_base.pkg"].facts)}


def usb_cap_checks(doc_text, n5, want):
    bad = []

    def ok(c, what, why=""):
        print("  %s %s%s" % ("ok  " if c else "FAIL", what, "" if c else "  (%s)" % why if why else ""))
        if not c:
            bad.append(what)

    print("== the USB lister with more PS5 packages than it has rows ==")
    try:
        doc = json.loads(doc_text)
    except Exception as e:
        ok(False, "the library document is one whole JSON document", str(e))
        return bad
    rows = doc.get("games") or []
    ps4 = [g for g in rows if g.get("platform") == "PS4"]
    ps5 = [g for g in rows if g.get("platform") == "PS5"]
    f = want["ps4_base.pkg"]
    ok(len(ps4) == 1 and ps4[0].get("file") == "ps4_base.pkg" and ps4[0].get("title_id") == f["title_id"] and
       len(ps4[0].get("base") or []) == 1 and (ps4[0]["base"][0].get("install_key") or "").startswith("local:/"),
       "%d PS5 packages on the first stick never cost the PS4 package on the second its row: listed and offered "
       "for Install, as 3.99.5 listed it" % n5, json.dumps(ps4)[:300])
    ok(len(rows) == 200 and len(ps5) == 199 and len(set(g.get("file") for g in ps5)) == 199 and
       all(re.match(r"^CAP_PPSA4\d{4}\.pkg$", g.get("file") or "") for g in ps5),
       "...the PS5 packages fill the rest of the 200 rows, each once", "%d rows, %d PS5" % (len(rows), len(ps5)))
    ok(bool(rows) and rows[0].get("platform") == "PS4" and
       all(g.get("platform") == "PS5" for g in rows[1:]),
       "...the PS4 packages first, then the PS5 ones", repr([g.get("platform") for g in rows[:3]]))
    return bad


def usb_checks(new_doc, old_doc, want):
    """The lister's documents, read as JSON the way the companion reads them."""
    bad = []

    def ok(c, what, why=""):
        print("  %s %s%s" % ("ok  " if c else "FAIL", what, "" if c else "  (%s)" % why if why else ""))
        if not c:
            bad.append(what)

    print("== the USB lister's documents, as JSON (4.0.0 A9) ==")
    try:
        doc = json.loads(new_doc)
    except Exception as e:
        ok(False, "the library document is one whole JSON document", str(e))
        return bad
    rows = {g.get("file"): g for g in doc.get("games") or []}
    ok(set(rows) == set(want), "every package on the sticks is listed, nothing else (a file named .pkg that is "
       "none, a dot file and one four folders down are not)", repr(sorted(rows)))
    for name, (rel, f) in sorted(want.items()):
        g = rows.get(name) or {}
        if f.get("platform") == "PS5":
            ok(g.get("platform") == "PS5" and g.get("title_id") == f["title_id"] and g.get("kind") == f["kind"],
               "%s: platform PS5, %s, %s - from its %s" % (name, f["title_id"], f["kind"], f.get("tid_from", "header")),
               repr({k: g.get(k) for k in ("platform", "title_id", "kind")}))
            ok(g.get("installable") is False and g.get("why") == "snd_err_ps5_on_ps4" and
               g.get("base") == [] and g.get("updates") == [] and g.get("dlc") == [] and
               "install_key" not in json.dumps(g) and g.get("lane") != "install",
               "%s: never offered for Install on a PS4 - installable:false, no install_key anywhere" % name,
               json.dumps(g)[:300])
            if not f.get("unreadable"):
                ok(g.get("name") == f["title"] and g.get("content_id") == f["content_id"],
                   "%s: its title and content id are the header's" % name, repr((g.get("name"), g.get("content_id"))))
            ok(g.get("local_path") == "/" + rel and g.get("source") == "usb" + rel.split("/")[1][3:],
               "%s: where it is, on which stick" % name, repr((g.get("local_path"), g.get("source"))))
        else:
            arr = {"base": "base", "update": "updates", "dlc": "dlc"}[f["kind"]]
            items = g.get(arr) or []
            ok(g.get("platform") == "PS4" and g.get("title_id") == f["title_id"] and g.get("kind") == f["kind"] and
               len(items) == 1 and items[0].get("install_key") == "local:/" + rel and g.get("lane") == "install",
               "%s: a PS4 package is offered as before - in %s, install_key local:<path>" % (name, arr),
               json.dumps(g)[:300])
    if old_doc is None:
        print("SKIP the 3.99.5 comparison: git show 8401f8a is not available here")
        return bad
    try:
        old = json.loads(old_doc)
    except Exception as e:
        ok(False, "the 3.99.5 lister's document is JSON", str(e))
        return bad
    orows = {g.get("file"): g for g in old.get("games") or []}
    ps4 = [n for n, (_r, f) in want.items() if f.get("platform") == "PS4"]
    ok(sorted(orows) == sorted(ps4), "3.99.5 listed the PS4 packages alone (a PS5 one was no row at all)",
       repr(sorted(orows)))
    ok(all(rows.get(n) == orows.get(n) for n in ps4),
       "every PS4 row is exactly 3.99.5's - key for key, value for value",
       repr([n for n in ps4 if rows.get(n) != orows.get(n)]))
    return bad


# ---- THE DEVICES PROGRAM (4.0.0, CONTRACT B6) -------------------------------------------------------
# send_devices and p4_fs_name lifted verbatim; statvfs, statfs and stat are stand-ins that describe an
# internal ufs drive, an exFAT stick, a FAT32 stick, a slot whose folder sits on /mnt itself (nothing
# mounted) and slots with no folder. The reply is dumped and read as JSON by the script.
DEV_PRE = r"""/* GENERATED by tools/test_ps4_send_guards.py - the /api/devices program (4.0.0, CONTRACT B6). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <sys/stat.h>
#define PMS_OUT "@OUT@"
struct statvfs { unsigned long long f_bavail, f_frsize, f_blocks; };
struct statfs { char f_mntonname[88]; char f_fstypename[16]; };
/* the drives: path, its st_dev, statvfs's blocks, statfs's name ("" = statfs refuses) */
static const struct { const char *path; int dev; unsigned long long blocks; const char *fs; } DRV[] = {
    { "/mnt", 1, 1, "ufs" }, { "/user", 2, 1000, "ufs" },
    { "/mnt/usb0", 3, 500, "exfatfs" }, { "/mnt/usb1", 4, 400, "msdosfs" },
    { "/mnt/usb2", 1, 1, "ufs" },                       /* a folder on /mnt: nothing is mounted there */
    { "/mnt/usb3", 5, 300, "" },                        /* mounted, and statfs will not say what */
    { "/mnt/usb4", 6, 200, "fuse.exfat" },              /* not a plain word: a dot */
    { "/mnt/usb5", 7, 100, "MSDOSFS" },                 /* not a plain word: upper case */
    { 0, 0, 0, 0 } };
static int drv(const char *p) { for (int i = 0; DRV[i].path; i++) if (!strcmp(DRV[i].path, p)) return i; return -1; }
static int pms_statvfs(const char *p, struct statvfs *v) {
    int i = drv(p);
    if (i < 0) return -1;
    v->f_bavail = DRV[i].blocks / 2; v->f_frsize = 4096; v->f_blocks = DRV[i].blocks;
    return 0;
}
static int g_statfs_calls;
static int pms_statfs(const char *p, struct statfs *s) {
    int i = drv(p);
    g_statfs_calls++;
    if (i < 0 || !DRV[i].fs[0]) return -1;
    memset(s, 0, sizeof(*s));
    snprintf(s->f_fstypename, sizeof(s->f_fstypename), "%s", DRV[i].fs);
    return 0;
}
static int pms_stat(const char *p, struct stat *st) {
    int i = drv(p);
    if (i < 0) return -1;
    memset(st, 0, sizeof(*st));
    st->st_mode = S_IFDIR | 0755;
    st->st_dev = (dev_t)DRV[i].dev;
    return 0;
}
#define statvfs(p, v) pms_statvfs(p, v)
#define statfs(p, s)  pms_statfs(p, s)
#define stat(p, s)    pms_stat(p, s)
static char g_reply[4096];
static void send_json(int fd, const char *body) { (void)fd; snprintf(g_reply, sizeof(g_reply), "%s", body); }
"""

DEV_MAIN = r"""
int main(void) {
    send_devices(1);
    char p[900];
    snprintf(p, sizeof(p), "%s/devices.json", PMS_OUT);
    FILE *f = fopen(p, "wb");
    if (!f) { printf("FAIL could not dump the reply\n"); return 1; }
    fputs(g_reply, f);
    fclose(f);
    printf("  (statfs asked %d times)\n", g_statfs_calls);
    return 0;
}
"""


def dev_checks(doc_text):
    bad = []

    def ok(c, what, why=""):
        print("  %s %s%s" % ("ok  " if c else "FAIL", what, "" if c else "  (%s)" % why if why else ""))
        if not c:
            bad.append(what)

    print("== /api/devices says what file system each drive is (4.0.0 B6) ==")
    try:
        doc = json.loads(doc_text)
    except Exception as e:
        ok(False, "the reply is one whole JSON document", "%s: %s" % (e, doc_text[:200]))
        return bad
    devs = {d.get("id"): d for d in doc.get("ps5") or []}
    ok(sorted(devs) == ["internal"] + ["usb%d" % i for i in range(7)], "the internal drive and usb0..usb6, as before",
       repr(sorted(devs)))
    ok(all("fs" in d for d in devs.values()), "every device carries \"fs\"", repr([k for k, d in devs.items() if "fs" not in d]))
    ok((devs.get("internal") or {}).get("fs") == "ufs", "the internal drive: its statfs name (ufs)",
       repr(devs.get("internal")))
    ok((devs.get("usb0") or {}).get("fs") == "exfatfs" and (devs.get("usb0") or {}).get("detected") is True,
       "an exFAT stick: exfatfs", repr(devs.get("usb0")))
    ok((devs.get("usb1") or {}).get("fs") == "msdosfs", "a FAT32 stick: msdosfs - what the page refuses a 4 GB file to",
       repr(devs.get("usb1")))
    ok((devs.get("usb2") or {}).get("detected") is False and (devs.get("usb2") or {}).get("fs") == "",
       "a slot whose folder sits on /mnt (nothing mounted): detected false, fs \"\" - never /mnt's own ufs",
       repr(devs.get("usb2")))
    ok((devs.get("usb3") or {}).get("detected") is True and (devs.get("usb3") or {}).get("fs") == "",
       "a drive statfs will not name: fs \"\"", repr(devs.get("usb3")))
    ok((devs.get("usb4") or {}).get("fs") == "" and (devs.get("usb5") or {}).get("fs") == "",
       "a name that is not a plain lower-case word is no name: \"\" - the PS5's rule, so it goes into the reply as it is",
       repr((devs.get("usb4"), devs.get("usb5"))))
    ok((devs.get("usb6") or {}).get("detected") is False and (devs.get("usb6") or {}).get("fs") == "",
       "an empty slot: detected false, fs \"\"", repr(devs.get("usb6")))
    return bad


# ---- THE CHEATS PROGRAM (4.0.0, CONTRACT B4) --------------------------------------------------------
# cheat_core.h's cheat_sniff (the PS5's, copied - and the PS4's twin once that copy asks
# pms_is_cheat_json) and p4_cheat_not_cheat lifted verbatim, over a temporary console and over the
# shipped cheat library itself (read only).
CH_PRE = r"""/* GENERATED by tools/test_ps4_send_guards.py - the cheat intake count program (4.0.0, CONTRACT B4). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdint.h>
#include <stdarg.h>
#include <errno.h>
#include <unistd.h>
#include <fcntl.h>
#include <pthread.h>
#include <dirent.h>
#include <sys/types.h>
#include <sys/stat.h>
#if defined(_WIN32) || defined(__MINGW32__)
__attribute__((constructor)) static void pms_force_binary(void) { _fmode = O_BINARY; }
#endif
@PREAD_SHIM@
/* AHEAD OF THE ENGINE, as server_ps4.c includes it: the sniff's JSON branch asks pms_is_cheat_json
   only when the header is in (route_checks pins server_ps4.c's own order) */
#include "pms_ftype.h"
#define PMS_ROOT "@ROOT@"
#define CHEAT_ROOT      "/data/pkg-mutant-shop/cheats"
#define CHEAT_JSON_DIR  CHEAT_ROOT "/json"
#define CHEAT_SHN_DIR   CHEAT_ROOT "/shn"
#define CHEAT_MC4_DIR   CHEAT_ROOT "/mc4"
#define CHEAT_PATCH_DIR CHEAT_ROOT "/patches"
#define CHEAT_INBOX_DIR CHEAT_ROOT "/incoming"
static void ilog(const char *fmt, ...) { (void)fmt; }
static void notifyf(const char *fmt, ...) { (void)fmt; }
/* every CONSOLE path (/data/..., /mnt/usbN/...) lives under the test folder; any other path - the
   shipped library, read where it is, which under WSL is /mnt/c/... - is used as it is */
static const char *rp(const char *p, char *buf, size_t sz) {
    if (p && (!strncmp(p, "/data/", 6) || !strncmp(p, "/mnt/usb", 8))) {
        snprintf(buf, sz, "%s%s", PMS_ROOT, p);
        return buf;
    }
    return p;
}
static int pms_open(const char *p, int fl, ...) {
    char b[1400];
    int mode = 0;
    if (fl & O_CREAT) { va_list ap; va_start(ap, fl); mode = va_arg(ap, int); va_end(ap); }
    return open(rp(p, b, sizeof(b)), fl, mode);
}
static int pms_stat(const char *p, struct stat *st) { char b[1400]; return stat(rp(p, b, sizeof(b)), st); }
/* A HOOK ON THE NEXT FOLDER AN INTAKE OPENS (4.0.0), run once: a rescan's intake is then
   under way, which is when a check starts the boot's intake beside it */
static void (*g_opendir_hook)(void);
static DIR *pms_opendir(const char *p) {
    char b[1400];
    if (!p) { errno = EFAULT; return NULL; }
    void (*h)(void) = g_opendir_hook;
    g_opendir_hook = NULL;
    if (h) h();
    return opendir(rp(p, b, sizeof(b)));
}
static int pms_unlink(const char *p) { char b[1400]; return unlink(rp(p, b, sizeof(b))); }
static int pms_rename(const char *a, const char *z) {
    char b1[1400], b2[1400];
    return rename(rp(a, b1, sizeof(b1)), rp(z, b2, sizeof(b2)));
}
#define open(...)    pms_open(__VA_ARGS__)
#define stat(p, s)   pms_stat(p, s)
#define opendir(p)   pms_opendir(p)
#define unlink(p)    pms_unlink(p)
#define rename(a, b) pms_rename(a, b)
"""

CH_MAIN = r"""
static int g_n, g_fail;
static void ck(int c, const char *what) {
    g_n++;
    if (!c) g_fail++;
    printf("  %s %s\n", c ? "ok  " : "FAIL", what);
}
static void put(const char *p, const char *s) {
    char b[1400];
    FILE *f = fopen(rp(p, b, sizeof(b)), "wb");
    if (!f) { printf("  (could not write %s)\n", p); return; }
    fputs(s, f);
    fclose(f);
}
static int there(const char *p) { struct stat st; return stat(p, &st) == 0; }
/* 4.0.0: the boot's intake on a thread of its own, as startup_extras runs it after the
   listener is up; started from inside a rescan's intake, and given every chance to run right then */
static volatile int g_boot_done;
static pthread_t g_boot_t;
static void *boot_thread(void *a) { (void)a; (void)p4_cheat_intake_boot(); g_boot_done = 1; return NULL; }
static void start_boot_and_wait(void) {
    g_boot_done = 0;
    if (pthread_create(&g_boot_t, NULL, boot_thread, NULL) != 0) { printf("  (no thread)\n"); return; }
    for (int i = 0; i < 150 && !g_boot_done; i++) usleep(10000);     /* it takes milliseconds when free to run */
}
int main(int argc, char **argv) {
    printf("== the rescan (4.0.0 B4): a param.json is no cheat - left where it is, and counted as not_cheat ==\n");
    static const char CHEAT[] = "{\"name\":\"Test\",\"id\":\"CUSA00001\",\"mods\":[{\"name\":\"Inf HP\",\"type\":\"checkbox\"}]}";
    put(CHEAT_INBOX_DIR "/CUSA00001_01.00.json", CHEAT);
    put(CHEAT_INBOX_DIR "/param.json", "{\"titleId\":\"PPSA30552\",\"contentVersion\":\"01.000.000\","
                                       "\"localizedParameters\":{\"defaultLanguage\":\"en-US\"}}");
    put(CHEAT_INBOX_DIR "/meta.json", "{\"name\":\"ftpsrv\",\"version\":\"1.16\",\"author\":\"someone\"}");
    put(CHEAT_INBOX_DIR "/GAMES.json", "{\"games\":[{\"name\":\"A Game\",\"url\":\"http://x/a.pkg\"}]}");
    put(CHEAT_INBOX_DIR "/readme.txt", "This folder is where cheat files go. Hello!");
    put(CHEAT_INBOX_DIR "/blob.bin", "\x01\x02\x03\x04 binary, not a cheat");
    put(CHEAT_INBOX_DIR "/.hidden", "a dot file is never counted");
    put(CHEAT_INBOX_DIR "/json/notes.txt", "one level down, in a library-shaped folder: asked");
    put(CHEAT_INBOX_DIR "/json/CUSA00002_01.00.json", CHEAT);
    put(CHEAT_INBOX_DIR "/other/deeper.txt", "a folder with another name is never walked");
    put(CHEAT_INBOX_DIR "/json/deeper/too_deep.txt", "two levels down is never walked");
    put("/data/cheats/log.txt", "the legacy drop folder is asked too");
    put("/mnt/usb3/cheats/info.txt", "a stick's cheats folder is asked too");
    put("/mnt/usb3/cheats/CUSA00003_01.00.json", CHEAT);
    /* what an earlier intake (the boot's, the watcher's) left counted is not this press's */
    (void)cheat_intake_dir("/data/cheats", 0, 0);
    /* THE RESCAN ITSELF, p4_cheat_rescan as server_ps4.c runs it (route_checks pins the route's call) */
    int not_cheat = 0;
    int filed = p4_cheat_rescan(&not_cheat);
    printf("    (filed %d, not_cheat %d)\n", filed, not_cheat);
    ck(filed == 3, "the three cheat files are filed (the inbox, its json/ folder, a stick)");
    ck(not_cheat == 8, "eight are not cheat files and are counted: param.json, meta.json and GAMES.json, a "
                       "readme and a blob in the inbox, one in its json/ folder, one in /data/cheats, one on a stick - "
                       "never a dot file, a deeper folder, or what an earlier intake saw");
    ck(there(CHEAT_INBOX_DIR "/param.json") && !there(CHEAT_JSON_DIR "/param.json") &&
       there(CHEAT_INBOX_DIR "/meta.json") && !there(CHEAT_JSON_DIR "/meta.json") &&
       there(CHEAT_INBOX_DIR "/GAMES.json") && !there(CHEAT_JSON_DIR "/GAMES.json"),
       "a param.json, a meta.json and a GAMES.json are left where they were - never filed as cheats");
    ck(there(CHEAT_JSON_DIR "/CUSA00001_01.00.json") && !there(CHEAT_INBOX_DIR "/CUSA00001_01.00.json"),
       "...while a real cheat file is filed into the library");
    ck(cheat_intake_dir(NULL, 0, 0) == 0, "asked again, the count has started over");

    /* 4.0.0: ONE INTAKE AT A TIME. The boot's intake starts on its own thread while a rescan
       is inside its own intake (the hook: the rescan's first folder) and is given 1.5 s to run. It must
       wait for the rescan: the rescan's not_cheat is then the eight files it left, never the boot's
       eight as well - and the boot's intake runs once the rescan has its answer. */
    g_opendir_hook = start_boot_and_wait;
    int nc2 = -1;
    (void)p4_cheat_rescan(&nc2);
    pthread_join(g_boot_t, NULL);
    printf("    (the rescan beside a boot intake: not_cheat %d)\n", nc2);
    ck(nc2 == 8 && g_boot_done, "a boot intake started while a rescan's intake runs waits for it: the rescan counts "
                                "its own eight files, never the boot's too");
    ck(cheat_intake_dir(NULL, 0, 0) == 8, "...and the boot's intake ran after the rescan had its answer (its own "
                                          "eight are what the next rescan starts over from)");

    /* THE SHIPPED LIBRARY STILL READS AS CHEATS (B4): every file under assets/cheats (argv[1]) through
       the PS4's cheat_sniff - the PS5's, copied - and every JSON one through pms_is_cheat_json, the test
       that sniff's JSON branch asks once the PS5's follows B4. What B4 changes is that branch alone, so
       the measure is: no file the sniff files today is lost to the new rule. The files it does not file
       today (245 of 7,019 when this was written: .mc4 files that do not decode to whole AES blocks and a
       few .shn) are the shared engine's own matter, untouched by 4.0.0 - and none of them is JSON. */
    if (argc > 1) {
        FILE *lf = fopen(argv[1], "rb");
        char line[1200];
        long files = 0, sniffed = 0, jsons = 0, jcheat = 0, lost = 0, unsniffed = 0, unsniffed_mc4 = 0,
             unsniffed_json = 0;
        while (lf && fgets(line, sizeof(line), lf)) {
            size_t l = strlen(line);
            while (l && (line[l - 1] == '\n' || line[l - 1] == '\r')) line[--l] = 0;
            if (!l) continue;
            files++;
            const char *k = cheat_sniff(line);
            FILE *jf = fopen(line, "rb");
            static char head[4096];
            size_t hn = jf ? fread(head, 1, sizeof(head), jf) : 0;
            if (jf) fclose(jf);
            size_t i = 0;
            if (hn >= 3 && (unsigned char)head[0] == 0xEF) i = 3;
            while (i < hn && (head[i] == ' ' || head[i] == '\t' || head[i] == '\r' || head[i] == '\n')) i++;
            int js = i < hn && head[i] == '{', jc = js && pms_is_cheat_json(head, hn);
            if (js) { jsons++; if (jc) jcheat++; }
            if (k) {
                sniffed++;
                if (!strcmp(k, "json") && !jc && lost++ < 5) printf("    LOST to B4's rule: %s\n", line);
            } else {
                unsniffed++;
                if (path_ext_is(line, ".mc4")) unsniffed_mc4++;
                if (js && unsniffed_json++ < 5) printf("    a JSON file the sniff does not file: %s\n", line);
            }
        }
        if (lf) fclose(lf);
        printf("    (%ld library files: %ld filed by the PS4's sniff, %ld not (%ld of them .mc4); %ld JSON, %ld "
               "cheats by pms_is_cheat_json)\n", files, sniffed, unsniffed, unsniffed_mc4, jsons, jcheat);
        ck(files > 6000 && sniffed > 6000 && lost == 0,
           "no file of the shipped cheat library the PS4's sniff files today is lost to B4's rule");
        ck(jsons > 1000 && jcheat == jsons, "...every JSON one is a cheat to pms_is_cheat_json");
        ck(unsniffed_json == 0, "...and what the sniff does not file today is never JSON (B4 changes the JSON branch alone)");
    }
    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    return g_fail ? 1 : 0;
}
"""


def cheat_parts(src, cheat):
    """cheat_core.h from its start through cheat_intake_all - the formats, AES for .mc4, the sniff and
    the intake with its not-cheat count: byte and file logic only - and the PS4's slurp and hexval."""
    return [
        extract(src, "static char *slurp(", "slurp"),
        extract(src, "static int hexval(", "hexval"),
        extract(cheat, "static const char *json_str_after_lim(", "json_str_after_lim"),
        extract(cheat, "static const char *json_str_after(", "json_str_after"),
        span_text(cheat, "#define LEGACY_CHEAT_ROOT", "static void notify_cheats_filed("),
        # 4.0.0: the rescan and the boot's intake, each under g_cheat_intake_lock
        span_text(src, "/* ONE CHEAT INTAKE AT A TIME", "/* ---------------- bringing this console's network"),
    ]


def e7_block(src):
    """server_ps4.c from the E7 headline to the line before #include "github_lane.h", verbatim - what the
    shared lane has seen of this console's E7 switches and helpers by the time it is compiled. None when
    either end cannot be found, or the include is not there exactly once."""
    i = src.find(E7_HEAD)
    incs = [m.start() for m in re.finditer(r"^" + re.escape(E7_INCLUDE) + r"\s*$", src, re.M)]
    if i < 0 or len(incs) != 1 or incs[0] < i:
        return None
    return src[i:incs[0]]


def e7_order_checks(src):
    """E7's two switches, its platform and both helpers sit in the E7 block, ABOVE the include: a switch
    defined after it reaches the lane too late, and the shared worker goes back to one minute for every
    PC without a word (in 3.99.5, PMS_HAVE_COMPANION_FAILED moved below the include left every other gate
    green). The e7 program below proves the same thing by running the lane."""
    block = e7_block(src)
    if block is None:
        return ['cannot find the E7 block above #include "github_lane.h" in server_ps4.c - renamed or moved?']
    bad = []
    for piece in ("#define PMS_HAVE_COMPANION_FIRST 1", "#define PMS_HAVE_COMPANION_FAILED 1",
                  '#define PMS_COMPANION_PLATFORM "PS4"', "static int pms_companion_first(char *url, size_t usz) {",
                  "static void pms_companion_failed(const char *url) {"):
        if src.count(piece) != 1 or piece not in block:
            bad.append("%s is not once in the E7 block above the include" % piece)
    for name in ("PMS_HAVE_COMPANION_FIRST", "PMS_HAVE_COMPANION_FAILED", "PMS_COMPANION_PLATFORM"):
        if re.search(r"#\s*undef\s+" + name + r"\b", src):
            bad.append("%s is #undef'd somewhere in server_ps4.c" % name)
    return bad


def span_text(text, a, b):
    """text from a up to (not including) the first b after it."""
    i = text.find(a)
    j = text.find(b, i + 1) if i >= 0 else -1
    if i < 0 or j < 0:
        fail("could not find %r .. %r in the source - has it been renamed?" % (a[:40], b[:40]))
    return text[i:j]


# ---- THE E7 WIRING PROGRAM (3.99.5) -------------------------------------------------------------
# github_lane.h's real up_ask_pc, compiled AFTER this console's E7 block as the build compiles it: the
# block is lifted from its headline to the line before #include "github_lane.h", so a switch that
# moves below the include reaches the lane too late here exactly as it would on the console. The PCs'
# answers are stood in for; nothing is sent anywhere.
E7_PRE = r"""/* GENERATED by tools/test_ps4_send_guards.py - the E7 wiring program. Everything after this prelude
   is lifted verbatim from server_ps4.c, github_lane.h and cheat_core.h, in the order the build sees it;
   https_get_text_to only writes down what it was asked. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <time.h>
#include <pthread.h>
/* THE SHARED RULES, where server_ps4.c includes them: near its top, before all that is lifted below
   (pc_addr_ok is the PS5's pms_pc_addr_ok) */
#include "pms_keep.h"
static long long g_ms = 1000000;
static long long now_ms(void) { return g_ms; }
static const char *lan_ip_str(void) { return "10.0.0.123"; }
"""

E7_FAKE = r"""
/* THE PCs, AS THE CHECKS NEED THEM: 10.0.0.5 never answers, 10.0.0.9 answers a whole release, any
   other is an old PC that does not know the route (404) */
static char g_asked[16][240];
static int g_nasked;
static const char PC_ANSWER[] =
    "{\"ok\":true,\"tag\":\"v1.2\",\"assets\":[{\"name\":\"thing.elf\",\"size\":10,"
    "\"digest\":\"sha256:@HEX64@\","
    "\"url\":\"https://github.com/o/b/releases/download/v1.2/thing.elf\","
    "\"api_url\":\"https://api.github.com/repos/o/b/releases/assets/1\"}],"
    "\"published\":\"2026-10-20T00:00:00Z\",\"prerelease\":false,\"stable_tag\":\"v1.2\","
    "\"tags_only\":false,\"lane\":\"releases\",\"age_s\":60,\"via\":\"pc\",\"older\":[]}";
static int https_get_text_to(const char *url, char *out, size_t outsz, long long *got,
                             char *err, size_t errsz, int timeout_s) {
    (void)timeout_s;
    if (g_nasked < 16) snprintf(g_asked[g_nasked], sizeof(g_asked[0]), "%s", url);
    g_nasked++;
    *got = 0;
    if (err && errsz) err[0] = 0;
    if (strstr(url, "//10.0.0.5:")) { if (err && errsz) snprintf(err, errsz, "connect=0x80410101"); return -1; }
    if (strstr(url, "//10.0.0.9:")) { *got = (long long)snprintf(out, outsz, "%s", PC_ANSWER); return 200; }
    return 404;
}
"""

E7_MAIN = r"""
/* ================================ the checks ================================================ */
static int g_n, g_fail;
static void ck(int c, const char *what) {
    g_n++;
    if (!c) g_fail++;
    printf("  %s %s\n", c ? "ok  " : "FAIL", what);
}
static int asked_is(int i, const char *part) { return i < g_nasked && i < 16 && strstr(g_asked[i], part) != NULL; }
static long long fail_ms_of(const char *ip) {
    for (int i = 0; i < PC_MAX; i++) if (!strcmp(g_pcs[i].ip, ip)) return g_pcs[i].up_fail_ms;
    return -1;
}

int main(void) {
    static char buf[8192];
    static upstream_t r;
    long long age = 0;
    printf("== E7 as this console builds it: github_lane.h's up_ask_pc after the E7 block ==\n");
    pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");     /* asked first; it does not answer */
    pc_register("10.0.0.9", 8710, "B-PC", "3.99.5");         /* the next in line; it answers */
    int a = up_ask_pc("owner/a", &r, &age, buf, sizeof(buf));
    ck(!a && asked_is(0, "http://10.0.0.5:8710/api/payloads/release?key=owner%2Fa&platform=PS4"),
       "the release question goes first to the PC every window adopts, as this console (platform=PS4)");
    memset(&r, 0, sizeof(r));
    int b = up_ask_pc("owner/b", &r, &age, buf, sizeof(buf));
    int c = up_ask_pc("owner/c", &r, &age, buf, sizeof(buf));
    ck(g_nasked == 3 && asked_is(1, "//10.0.0.9:8710/") && asked_is(2, "//10.0.0.9:8710/"),
       "a PC that left it unanswered sits out its minute ALONE: the next projects ask the next PC in line, "
       "not GitHub alone - the switch reached the lane");
    ck(b && c && r.via_pc && !strcmp(r.tag, "v1.2") && r.na == 1 && age == 60 && fail_ms_of("10.0.0.9") == 0,
       "...whose whole answer is taken, and which sits out nothing for answering");
    ck(fail_ms_of("10.0.0.5") > 0, "...the one that did not answer is the one marked");
    g_ms += 61 * 1000;
    pc_register("10.0.0.5", 8710, "ASUS-LAP", "3.99.5");
    pc_register("10.0.0.9", 8710, "B-PC", "3.99.5");
    up_ask_pc("owner/d", &r, &age, buf, sizeof(buf));
    ck(g_nasked == 4 && asked_is(3, "//10.0.0.5:8710/"), "once its minute is over it is asked first again");
    pc_register("10.0.0.7", 8710, "OLD-COMPANION", "3.99.6");    /* the newest build, too old for the route */
    up_ask_pc("owner/e", &r, &age, buf, sizeof(buf));
    up_ask_pc("owner/f", &r, &age, buf, sizeof(buf));
    ck(g_nasked == 6 && asked_is(4, "//10.0.0.7:8710/") && asked_is(5, "//10.0.0.7:8710/") &&
       fail_ms_of("10.0.0.7") == 0,
       "a PC that answers 404 (too old to know the route) did answer: it sits out nothing");
    printf("\n%d check(s), %d failure(s)\n", g_n, g_fail);
    return g_fail ? 1 : 0;
}
"""


def e7_parts(src, lane, cheat):
    block = e7_block(src)
    if block is None:
        fail('cannot find the E7 block above #include "github_lane.h" in server_ps4.c - renamed or moved?')
    # no P4_GOLDHEN_PORTS: pc_addr_ok holds the shared rule (pms_keep.h), which carries GoldHEN's ports
    return [
        extract(src, "#define PC_MAX 8", "pc_better"),
        block,
        extract(lane, "static int ver_cmp(", "ver_cmp"),
        span_text(lane, "/* One file attached to a release, as this console needs it.",
                  "static upstream_t      g_up[UP_MAX];"),
        extract(cheat, "static const char *json_str_after_lim(", "json_str_after_lim"),
        extract(cheat, "static long json_num_after(", "json_num_after"),
        extract(lane, "static int host_unreachable_here(", "host_unreachable_here"),
        extract(lane, "static int direct_key_split(", "direct_key_split"),
        extract(lane, "static const char *json_obj_end(", "json_obj_end"),
        extract(lane, "static int up_asset_pickable(", "up_asset_pickable"),
        E7_FAKE.replace("@HEX64@", "ab" * 32),
        extract(lane, "static int up_ask_pc(", "up_ask_pc"),
    ]


def api2_parts(src, lane, cheat):
    def between(text, a, b):
        i = text.find(a)
        j = text.find(b, i + 1) if i >= 0 else -1
        if i < 0 or j < 0:
            fail("could not find %r .. %r in the source - has it been renamed?" % (a[:40], b[:40]))
        return text[i:j]
    return [
        extract(src, "static const int P4_GOLDHEN_PORTS[]", "p4_goldhen_port"),
        extract(src, "static int write_all(", "write_all"),
        extract(src, "static char *p4_heap_buf(", "p4_heap_buf"),
        extract(src, "static int p4_utf8_need(", "p4_utf8_need"),
        extract(src, "static void json_escape(", "json_escape"),
        extract(src, "typedef struct { char *b; size_t n, cap; int bad; } p4b_t;", "p4l_add"),
        extract(src, "static void ver_trim(", "ver_trim"),
        extract(src, "static int hexval(", "hexval"),
        extract(src, "static void url_decode(", "url_decode"),
        extract(src, "static const char *qparam_raw(", "qparam_fit"),
        extract(src, "static char *slurp(", "slurp"),
        extract(src, "static void mkparents(", "mkparents"),
        extract(src, "static void send_status(", "send_status"),
        extract(src, "static void send_json(", "send_json"),
        extract(cheat, "static int path_ext_is(", "path_ext_is"),
        # 4.0.0 (B4/E5): shared/pms_ftype.h (in the prelude, for the ELF gate) names json_str_after
        extract(cheat, "static const char *json_str_after_lim(", "json_str_after_lim"),
        extract(cheat, "static const char *json_str_after(", "json_str_after"),
        extract(src, "static void p4_stem(", "p4_stem"),
        # 4.0.0: the catalogue's .bin rows are matched by their asset needle in any case. In
        # this program only p4_bin_row's PAYLOAD_BINS branch calls it (the console's other callers are not
        # lifted), so against the 3.99.5 header shape it is marked unused in this program, never in the console
        "__attribute__((unused)) " +
        extract(src, "static const char *strcasestr_local(const char *hay, const char *needle) {",
                "strcasestr_local"),
        between(src, "#define PATH_TOO_LONG_JSON", "/* ?path=, percent-decoded once"),
        extract(src, "#define P4_PORTS_MAX", "p4_ports_parse"),
        extract(src, "static long long installed_app_pkg(", "installed_app_pkg"),
        extract(src, "static int app_pkg_facts(", "app_pkg_facts"),
        extract(src, "static int app_ids_json(", "app_ids_json"),
        extract(src, "#define PC_MAX 8", "pc_better"),
        between(lane, "typedef struct {\n    unsigned int       h[8];", "#define GH_BUF_BYTES"),
        extract(lane, "static ssize_t write_all_checked(", "write_all_checked"),
        extract(lane, "static int ver_cmp(", "ver_cmp"),
        extract(lane, "static void pms_sha256_init(", "sha256_file"),
        extract(src, "/* ONE STEP OF A DOWNLOAD JOB", "pms_name_is_bundled"),
        extract(lane, "static void dl_note_path(", "dl_taken_note"),
        extract(src, "static const char *p4_bundled_version(", "p4_bundled_version"),
        extract(src, "static void p4_note_digest(const char *dir, const char *name, char *out, size_t outsz) {",
                "p4_note_digest"),
        extract(src, "static unsigned be32(", "le16"),
        extract(src, "static void sfo_find(", "sfo_find"),
        extract(src, "#define KEPT_MEMO 64", "pkg_kept_facts"),
        extract(src, "static int hb_list_json(p4l_t *l) {", "hb_list_json"),
        extract(src, "/* THE PC THIS CONSOLE ASKS ABOUT A RELEASE BEFORE IT ASKS GITHUB", "pms_companion_failed"),
        # 4.0.4 (Wi-Fi): a failed download's part stays or goes by the lane's own words (p4_dl_part_keeps)
        extract(lane, "static const char *https_fail_words(", "https_fail_words"),
        extract(src, "/* ============================ PAYLOAD BOOKKEEPING", "p4_dlj_thread"),
        extract(src, "/* ============================ /api/payloads, SCHEMA api:2", "p4_companion_route"),
        extract(src, "/* GET /api/network, THE DEVICES CARD, AND GET /api/sources", "p4_sources_route"),
        extract(src, "/* ============================ THE api:2 WRITE ROUTES", "p4_path_is"),
        extract(src, "/* WHICH ROW A QUEUE VERB NAMES (3.99.5", "p4_queue_dl_verb"),
        load_route_fn(src),
        fetch_route_fn(src),
    ]


def load_route_fn(src):
    """handle_get's /api/payloads/load block, VERBATIM, as a function the api:2 program can call (4.0.0,
    CONTRACT E5): `path` is what handle_get had when it reached the block. handle_get itself cannot be
    lifted; its block can, and it is the route's whole body."""
    block = extract(src, '    if (!strcmp(path, "/api/payloads/load")) {', "strcmp")
    return ("static void p4_load_route(int fd, const char *rawpath) {\n"
            "    const char *path = \"/api/payloads/load\";      /* what handle_get compared */\n"
            + block + "\n}\n")


def fetch_route_fn(src):
    """handle_get's /api/engine/fetch block, VERBATIM, as a function (load_route_fn's way). The worker it
    starts is counted and not run: a check runs p4_dlj_thread itself when it wants the job done."""
    block = extract(src, '    if (!strcmp(path, "/api/engine/fetch")) {', "strcmp")
    return ("static int g_fetch_started;\n"
            "static int pms_fetch_spawn(pthread_t *t, void *(*worker)(void *)) {\n"
            "    memset(t, 0, sizeof(*t));\n"
            "    if (worker == p4_dlj_thread) g_fetch_started++;\n"
            "    return 0;\n"
            "}\n"
            "#define pthread_create(t, a, fn, arg) pms_fetch_spawn((t), (fn))\n"
            "#define pthread_detach(t) ((void)(t))\n"
            "static void p4_fetch_route(int fd, const char *rawpath) {\n"
            "    const char *path = \"/api/engine/fetch\";       /* what handle_get compared */\n"
            + block + "\n}\n"
            "#undef pthread_create\n"
            "#undef pthread_detach\n")


def api2_doc(outdir, name):
    data = io.open(os.path.join(outdir, name + ".json"), "rb").read()
    try:
        raw = data.decode("utf-8")
    except UnicodeDecodeError as e:              # a strict reader - the companion's - refuses it whole
        return "", None, "not UTF-8: %s" % e
    head, sep, body = raw.partition("\r\n\r\n")
    if not sep:
        return head, None, "no HTTP answer at all"
    try:
        return head, json.loads(body), ""
    except Exception as e:                       # a cut or invalid document
        return head, None, "%s: %s" % (e, body[:200])


def api2_checks(outdir, shas, ps5_keys):
    bad = []
    n = [0]

    def ok(c, what, why=""):
        n[0] += 1
        print("  %s %s%s" % ("ok  " if c else "FAIL", what, "" if c else ("  (%s)" % why if why else "")))
        if not c:
            bad.append(what)

    print("== the documents, read as JSON the way a page or a companion reads them ==")
    docs = {}
    for name in ("payloads1", "payloads2", "payloads3", "payloads_big", "payloads_gh65", "queue1", "queue2",
                 "dlstatus1", "apply1", "apply2", "apply3", "load1", "load2", "load3", "companion",
                 "payloads_job", "payloads_dismissed", "payloads_cancel", "queue_cancel", "payloads_error",
                 "payloads_running", "payloads_unpacking", "network", "sources", "payloads_fail_code",
                 "payloads_fail_drop", "payloads_fail_open", "payloads_fail_path", "payloads_fail_words",
                 "queue_fail_code", "payloads_family"):
        head, doc, err = api2_doc(outdir, name)
        ok(doc is not None, "%s is one whole JSON document" % name, err)
        docs[name] = (head, doc)
    p1, p2 = docs["payloads1"][1] or {}, docs["payloads2"][1] or {}
    ok("Cache-Control: no-store" in docs["payloads2"][0], "a JSON answer is never cached (E6)")
    old_keys = ("ok", "on_console", "platform", "console", "shop_version", "source_here", "items",
                "hb_dir", "hb_root", "tls", "tls_stacks", "bundled", "status", "state")
    ok(all(k in p2 for k in old_keys), "every 3.99.4 key is still there",
       repr([k for k in old_keys if k not in p2]))
    # 4.0.2: the firmware this PS4 is on, in THIS answer, and the cap that says it says it (console_fw, PHB.fw)
    ok(p2.get("fw") == "13.52" and p1.get("fw") == "13.52",
       "/api/payloads says the firmware this PS4 is on: fw \"13.52\" (4.0.2)", repr((p1.get("fw"), p2.get("fw"))))
    ok(p2.get("caps") == {"fw": 1}, "...and caps is {\"fw\": 1} - nothing else: a PS4 has none of the PS5's update routes",
       repr(p2.get("caps")))
    ok(all(k in (p2.get("state") or {}) for k in ("live", "kept", "apps", "have", "taken")),
       "...and every 3.99.4 state list")
    ok(p2.get("api") == 2 and re.match(r"^[0-9a-f]{16}$", str(p2.get("sig") or "")) and
       re.match(r"^[0-9a-f]{16}$", str(p2.get("usig") or "")), "api:2 with a sig and a usig")
    ok(isinstance(p2.get("boot"), int) and isinstance(p2.get("up"), int) and p2.get("busy") == 0 and
       p2.get("job") is None and p2.get("game") == "", "boot, up, busy, game and no job")
    ok(p1.get("fp_pending", 0) > 0 and p1.get("usig") == "" and p2.get("fp_pending") == 0,
       "while files are still being named fp_pending says so and usig waits; then it is set")
    ok(p2.get("live_ports") == [8770] and p2.get("live_ports_asked") == [8770],
       "?ports=: 9090, GoldHEN's 2121 and 1337, a word and a repeat are never asked",
       repr((p2.get("live_ports"), p2.get("live_ports_asked"))))
    st = p2.get("state") or {}
    ok(st.get("live") == ["ftpsrv.elf"] and st.get("live_asked") == ["ftpsrv", "nanodns"],
       "live by the A1 rule (ftpsrv by its ran record), live_asked the bundle's stems",
       repr((st.get("live"), st.get("live_asked"))))
    have = {e.get("n"): e for e in st.get("have") or []}
    ok([e.get("n") for e in st.get("have") or []][:2] == ["ftpsrv.elf", "nanodns.elf"] and "ps4mount.elf" in have,
       "have[]: the bundled names first, then the rest")
    hf = have.get("ftpsrv.elf") or {}
    ok(hf.get("sha") == shas["new"] and hf.get("rv") == "1.17" and hf.get("vf") == "note" and
       hf.get("v") == "1.17" and hf.get("ns") == shas["new"] and hf.get("by") == "pc" and
       isinstance(hf.get("m"), int), "a have[] entry: its sha, the version of its bytes, its note's words",
       repr(hf))
    hd = have.get("nanodns.elf") or {}
    ok(hd.get("rv") == "0.4" and hd.get("vf") == "bundle", "the bundle's own bytes are named by the bundle row")
    ok((have.get("ps4mount.elf") or {}).get("rv") == "" and (have.get("ps4mount.elf") or {}).get("sha") == shas["unk"],
       "bytes nobody can name: a sha and no version")
    gh = {e.get("f"): e for e in st.get("gh") or []}
    ok(set(gh) == {"ftpsrv.elf", "ftpsrv-ps4.elf", "PKG-MUTANT-SHOP-PS4.elf"},
       "gh[]: every .elf in GoldHEN's folder, never a .bin", repr(sorted(gh)))
    g1, g2, g3 = gh.get("ftpsrv.elf") or {}, gh.get("ftpsrv-ps4.elf") or {}, gh.get("PKG-MUTANT-SHOP-PS4.elf") or {}
    ok(g1.get("n") == "ftpsrv" and g1.get("primary") is True and g2.get("primary") is False,
       "one primary per stem - the bundle's own name over another")
    ok(g1.get("rv") == "1.15-ng-stable" and g1.get("vf") == "known" and g2.get("rv") == "1.17",
       "each copy named by its own bytes, so two copies of one stem read two versions")
    ok(g3.get("n") == "pkg-mutant-shop" and g3.get("rv") == "3.99.9" and g3.get("vf") == "embedded",
       "our own ELF is named by the version string inside it (A3 step 0)", repr(g3))
    g3a = {e.get("f"): e for e in (p1.get("state") or {}).get("gh") or []}.get("PKG-MUTANT-SHOP-PS4.elf") or {}
    ok(g3a.get("sha") == "" and g3a.get("rv") == "", "...but not on the request that first saw it (no hashing there)")
    kept = st.get("kept") or []
    ok(len(kept) == 1 and kept[0].get("t") == "CUSA12345" and kept[0].get("ns") == shas["old"] and
       kept[0].get("v") == "v2.0" and "pv" in kept[0] and kept[0].get("s") == 256,
       "kept[]: the package's own title id from its header, its note's sha", repr(kept))
    tk = st.get("taken") or []
    ok(len(tk) == 1 and tk[0].get("t") == "cusa12345" and tk[0].get("ns") == shas["old"] and
       tk[0].get("by") == "pc" and isinstance(tk[0].get("m"), int), "taken[]: the note's sha, by and mtime")
    rn = st.get("ran") or []
    ok(len(rn) == 1 and rn[0].get("n") == "ftpsrv" and rn[0].get("now") is True and rn[0].get("rv") == "1.17",
       "ran[]: what this app started, named by its bytes, `now` this boot", repr(rn))
    ok(sorted(st.get("apps") or []) == ["CUSA12345", "CUSA99999"], "apps: the titles with their app.pkg")
    ast = st.get("apps_st") or []
    ok(len(ast) == 1 and ast[0].get("t") == "CUSA12345" and ast[0].get("k") == "pkg" and ast[0].get("s") == 8,
       "apps_st: only the asked titles that are installed, by the stat of their app.pkg", repr(ast))
    p3 = docs["payloads3"][1] or {}
    ok(p3.get("unchanged") is True and p3.get("sig") == p2.get("sig") and "state" not in p3,
       "?sig= with nothing moved: the short answer, never the document", repr(p3)[:200])
    big = docs["payloads_big"][1] or {}
    bk = (big.get("state") or {}).get("kept") or []
    ok("kept" in (big.get("truncated") or []) and 0 < len(bk) <= 512 and all("t" in e for e in bk),
       "600 packages: the list stops at a whole entry and says so in `truncated`",
       repr((big.get("truncated"), len(bk))))

    g69 = docs["payloads_gh65"][1] or {}
    gl = (g69.get("state") or {}).get("gh") or []
    ok("gh" in (g69.get("truncated") or []) and len(gl) == 64 and all(e.get("f") and e.get("n") for e in gl),
       "gh[] past its 64 entries: 64 whole ones and `truncated`, never an empty list",
       repr((g69.get("truncated"), len(gl))))
    flags = [e.get("primary") is True for e in gl]
    ok(flags == sorted(flags, reverse=True), "...every primary before any other copy")
    want = set(["a%02d.elf" % i for i in range(60)] + ["zeta_9.elf"])
    ok(set(e.get("f") for e in gl if e.get("primary") is True) == want,
       "...each stem's primary decided over the WHOLE folder: zeta's newest, read past the 64th file",
       repr(sorted(set(e.get("f") for e in gl if e.get("primary") is True) ^ want)[:6]))
    ok(not [e for e in gl if e.get("primary") is not True and e.get("f") in want] and
       not [e for e in gl if e.get("f") == "PKG-MUTANT-SHOP.elf" and e.get("primary") is not False],
       "...and every other copy, the PS5's build of the shop included, is primary:false")

    print("== the rows report `from` (4.0.0, CONTRACT D2) ==")
    rows2 = (st.get("have") or []) + (st.get("gh") or []) + (st.get("ran") or [])
    ok(rows2 and all(isinstance(e.get("from"), str) for e in rows2),
       "every have[], gh[] and ran[] entry carries `from`", repr([e for e in rows2 if "from" not in e])[:300])
    ok(g1.get("from") == "EchoStretch/ftpsrv" and g2.get("from") == "" and hf.get("from") == "",
       "a stem that is no family: PAYLOAD_KNOWN's `from` for known bytes, \"\" for bytes it does not record",
       repr((g1.get("from"), g2.get("from"), hf.get("from"))))
    fam = (docs["payloads_family"][1] or {}).get("state") or {}
    fh = {e.get("n"): e for e in fam.get("have") or []}.get("kfam.elf") or {}
    fg = {e.get("f"): e for e in fam.get("gh") or []}.get("kfam.elf") or {}
    fr = {e.get("n"): e for e in fam.get("ran") or []}.get("kfam") or {}
    ok(fh.get("from") == "Org/kfam-lite" and fg.get("from") == "Org/kfam-ng" and fr.get("from") == "Org/kfam-ng",
       "a family stem: our copy names lite and GoldHEN's copy NG, each by its marker, and the ran record the "
       "project of the bytes it started", repr((fh, fg, fr))[:500])

    print("== the download job: its queue row, its status ==")
    q1 = docs["queue1"][1] or {}
    rows = [t for t in q1.get("tasks") or [] if t.get("lane") == "console-fetch"]
    ok(len(rows) == 1, "a PHB download is a queue row of its own", repr(q1)[:300])
    if rows:
        r0 = rows[0]
        ph = r0.get("phb") or {}
        ok(r0.get("id") == "console-dl-7" and "title_id" not in r0 and r0.get("state") == "playable" and
           r0.get("name") == "FTP server" and r0.get("item") == "ftpsrv-ps4",
           "console-dl-<n>, no title_id (no page takes it for a game's), its title")
        ks = [(s.get("k"), s.get("state")) for s in ph.get("steps") or []]
        ok(ks == [("download", "done"), ("note", "done"), ("stage", "done"), ("restart", "skipped")],
           "its steps: downloaded, noted, staged, and the restart this console cannot do", repr(ks))
        ok(ph.get("outcome") == "staged" and ph.get("next") == "restart-console" and ph.get("staged_how") == "idle"
           and ph.get("tag") == "1.17", "staged, and what is left to do: restart the console", repr(ph)[:300])
    q2 = docs["queue2"][1] or {}
    ok(not [t for t in q2.get("tasks") or [] if t.get("lane") == "console-fetch"], "a dismissed row is gone")
    pj = (docs["payloads_job"][1] or {}).get("job") or {}
    ok(pj.get("id") == 7 and pj.get("state") == "done" and pj.get("tag") == "1.17" and
       pj.get("outcome") == "staged" and pj.get("staged_how") == "idle" and pj.get("next") == "restart-console",
       "A1's job says what its queue row says: the tag, staged, how, and what is left (0.7.1)", repr(pj)[:400])
    ok(list(pj) == ps5_keys,
       "...in the PS5's shape, key for key and in its order - read out of the PS5's server.c, not copied here",
       repr((list(pj), ps5_keys)))
    ok(pj.get("n") == "ftpsrv.elf" and pj.get("err") == "",
       "...`n` the file it landed under, and no `err` for a job that did not fail", repr(pj)[:400])
    pd = docs["payloads_dismissed"][1] or {}
    ok("job" in pd and pd.get("job") is None,
       "a job dismissed on the console, once it has stopped, is job:null in A1 - every PC's mirror drops it",
       repr(pd.get("job"))[:200])
    pcj = (docs["payloads_cancel"][1] or {}).get("job") or {}
    ok(pcj.get("id") == 20 and pcj.get("state") == "canceled" and pcj.get("outcome") == "" and
       [(s.get("k"), s.get("state")) for s in pcj.get("steps") or []] == [("download", "error")],
       "a canceled download reads canceled in A1 - the PS5's word, never idle", repr(pcj)[:300])
    ok(pcj.get("err") == "" and "err" in pcj,
       "...with no `err`: a cancel is not a failure, though its sentence says it did not finish", repr(pcj)[:300])
    pe = (docs["payloads_error"][1] or {}).get("job") or {}
    ok(pe.get("id") == 19 and pe.get("state") == "error" and pe.get("outcome") == "failed" and
       pe.get("n") == "ftpsrv-bad.elf" and
       pe.get("err") == "The download does not match what the project published - it was not kept.",
       "a failed download's `err` is this console's own sentence and `n` the file it was landing under - "
       "what the PS5 sends, so a PC's mirror can say why it failed (0.7.1)", repr(pe)[:400])
    ok(list(pe) == ps5_keys, "...in the same shape", repr(list(pe)))
    # THE SAME JOB WHILE IT RAN: `err` is a failed job's sentence and "" otherwise - "Downloading" and
    # "Unpacking" are what a job is doing, not why it failed (0.7.1)
    prn = (docs["payloads_running"][1] or {}).get("job") or {}
    ok(prn.get("id") == 19 and prn.get("state") == "downloading" and prn.get("n") == "ftpsrv-bad.elf" and
       prn.get("err") == "" and prn.get("outcome") == "",
       "A1's job while it is still downloading: `n` already the file it lands under, and no `err` - what "
       "it is doing is not a failure (0.7.1)", repr(prn)[:400])
    ok(list(prn) == ps5_keys, "...in the PS5's shape while it runs", repr(list(prn)))
    pun = (docs["payloads_unpacking"][1] or {}).get("job") or {}
    ok(pun.get("id") == 8 and pun.get("state") == "installing" and pun.get("err") == "" and "n" in pun,
       "...nor while it unpacks an archive", repr(pun)[:400])
    # A DOWNLOAD THE TRANSPORT GAVE UP ON: `err`, its step and its queue row say why in the words
    # pms_plain_words gives the PS5's dl_worker - never a code or a path (the raw words are in the log,
    # checked in the program)
    FAILS = (("payloads_fail_code", 30, "this console's connection to that site failed"),
             ("payloads_fail_drop", 31, "the connection dropped at 1234 bytes"),
             ("payloads_fail_open", 32, "the file could not be created on that drive"),
             ("payloads_fail_path", 33, "the file could not be created on that drive"),
             ("payloads_fail_words", 34, "this console could not open a connection to that site - try again "
                                         "in a moment"))
    for name, jid, words in FAILS:
        fj = (docs[name][1] or {}).get("job") or {}
        want = "The download did not finish (%s)." % words
        fsteps = fj.get("steps") or []
        ok(fj.get("id") == jid and fj.get("state") == "error" and fj.get("outcome") == "failed" and
           fj.get("err") == want and [(s.get("k"), s.get("state"), s.get("msg")) for s in fsteps] ==
           [("download", "error", want)],
           "a failed download's `err` and its step say %r - plain words, the PS5's sentence (%s)" % (want, name),
           repr(fj)[:400])
        words_said = [fj.get("err") or ""] + [s.get("msg") or "" for s in fsteps]
        ok(not [w for w in words_said if re.search(r"0x[0-9a-fA-F]", w) or "/mnt/" in w or "/data/" in w],
           "...no code and no path in any of its words (%s)" % name, repr(words_said))
    qf = [t for t in (docs["queue_fail_code"][1] or {}).get("tasks") or [] if t.get("lane") == "console-fetch"]
    ok(len(qf) == 1 and qf[0].get("state") == "error" and
       qf[0].get("msg") == "The download did not finish (this console's connection to that site failed)." and
       [s.get("msg") for s in (qf[0].get("phb") or {}).get("steps") or []] ==
       ["The download did not finish (this console's connection to that site failed)."],
       "...and this console's own Queue row says the same plain sentence", repr(qf)[:400])
    qc = [t for t in (docs["queue_cancel"][1] or {}).get("tasks") or [] if t.get("lane") == "console-fetch"]
    ok(len(qc) == 1 and qc[0].get("state") == "canceled" and qc[0].get("id") == "console-dl-20",
       "...and its queue row says canceled, as it always did", repr(qc)[:300])
    ds = docs["dlstatus1"][1] or {}
    ok(ds.get("job_id") == 7 and ds.get("state") == "done" and ds.get("outcome") == "staged" and
       ds.get("restart") == "unsupported" and ds.get("why") == "ps4-cannot-stop" and
       ds.get("staged") == "/data/payloads/ftpsrv.elf" and ds.get("sha") == shas["new"] and
       str(ds.get("path") or "").endswith("/ftpsrv.elf") and len(ds.get("steps") or []) == 4,
       "/api/download/status: the 3.99.4 keys, the steps, what it staged and why it did not restart",
       repr(ds)[:400])

    print("== the write routes' answers ==")
    a1, a2, a3 = docs["apply1"][1] or {}, docs["apply2"][1] or {}, docs["apply3"][1] or {}
    ok(a1.get("ok") is True and a1.get("restart") == "skipped" and a1.get("staged") == "/data/payloads/ftpsrv.elf"
       and a1.get("sha") == shas["new"] and a1.get("tag") == "1.18" and a1.get("running") is True and
       [s.get("k") for s in a1.get("steps") or []] == ["note", "stage"], "apply: noted and staged", repr(a1))
    ok(a2.get("restart") == "unsupported" and a2.get("why") == "ps4-cannot-stop" and a2.get("message") and
       "restart" in [s.get("k") for s in a2.get("steps") or []], "apply restart=1: unsupported, said in words")
    ok(a3.get("ok") is True and a3.get("restart") == "unsupported" and a3.get("sha") == "" and
       a3.get("steps") == [{"k": "restart", "state": "skipped"}], "apply stage=0: nothing vetted or noted",
       repr(a3))

    print("== Run's answers ==")
    l1, l2, l3 = docs["load1"][1] or {}, docs["load2"][1] or {}, docs["load3"][1] or {}
    ok(l1.get("ok") is True and l1.get("staged") is False and l1.get("why") == "slot-newer" and
       l1.get("ran") == "ftpsrv.elf" and l1.get("version") == "1.17", "GoldHEN's newer copy was the one sent",
       repr(l1))
    ok(l2.get("staged") is True and "why" not in l2, "PB_DIR's newer copy went into GoldHEN's folder")
    ok(l3.get("why") == "slot-unknown", "a copy nobody can name: slot-unknown")

    print("== the PCs, in one order ==")
    co = docs["companion"][1] or {}
    ok(co.get("urls") == ["http://10.0.0.5:8710", "http://10.0.0.9:8710", "http://10.0.0.70:8710"] and
       co.get("url") == "http://10.0.0.5:8710", "the newest build first, then the lowest address; a quiet one gone",
       repr(co.get("urls")))
    ok([(p.get("name"), p.get("ver")) for p in co.get("pcs") or []] ==
       [("ASUS-LAP", "3.99.5"), ("B-PC", "3.99.5"), ("CASITA", "3.99.4")], "pcs: each one's name and version")

    print("== the Devices card and the header's source bar: every PC, each under its own name ==")
    odd = 'Xavy\'s "PC" \\ one'
    nw = docs["network"][1] or {}
    peers = nw.get("peers") or []
    ok([p.get("id") for p in peers] == ["10.0.3.%d" % i for i in range(1, 8)],
       "/api/network lists every PC heard from in ten minutes - none dropped for room, the quiet one gone",
       repr([p.get("id") for p in peers]))
    two = [p for p in peers if p.get("id") == "10.0.3.2"]
    ok(bool(two) and two[0].get("name") == odd and two[0].get("url") == "http://10.0.3.2:8710",
       "...a PC's own name whole - its quote and backslash escaped, a control byte and a broken one dropped",
       repr(two))
    so = docs["sources"][1] or {}
    names = [s.get("name") for s in so.get("sources") or []]
    ok(names[:2] == ["this PS4", "ASUS-LAP"] and len(names) == 8 and odd in names and
       all(s.get("ok") is True for s in so.get("sources") or []),
       "/api/sources: this console, then every PC heard from, each under its own name", repr(names))
    print("\n%d JSON check(s), %d failure(s)" % (n[0], len(bad)))
    return bad


def main(argv):
    src_path, lane_path, ps5_path, cheat_path = SRC, LANE, PS5_SRC, CHEAT
    only = None
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--src" and args:
            src_path = args.pop(0)
        elif a == "--lane" and args:
            lane_path = args.pop(0)
        elif a == "--ps5" and args:
            ps5_path = args.pop(0)
        elif a == "--cheat" and args:            # 4.0.0: a copy of cheat_core.h, to show the library check bites
            cheat_path = args.pop(0)
        elif a == "--only" and args:
            only = args.pop(0)
        else:
            fail("unknown argument %r" % a)
    src = io.open(src_path, encoding="utf-8").read()
    lane = io.open(lane_path, encoding="utf-8").read()
    cheat = io.open(cheat_path, encoding="utf-8").read()

    for b in route_checks(src):
        fail(b)
    for b in worker_checks(src):
        fail(b)
    print("ok   the sha worker sets no thread priority and gives way between chunks (A4 as amended for "
          "the PS4)")
    # E7's switches where the lane sees them: reported now, failed at the end, so the e7 program below
    # still shows what the lane does with them
    e7_bad = e7_order_checks(src)
    for b in e7_bad:
        print("FAIL: %s" % b)
    if not e7_bad:
        print("ok   E7's switches, its platform and both helpers sit in the E7 block above "
              "#include \"github_lane.h\", where the shared lane sees them")
    ps5_text = io.open(ps5_path, encoding="utf-8").read() if os.path.exists(ps5_path) else ""
    ps5_keys = ps5_job_keys(ps5_text)
    if (not ps5_keys or ps5_keys[0] != "id" or not {"state", "item", "steps"} <= set(ps5_keys) or
            len(set(ps5_keys)) != len(ps5_keys)):
        fail("could not read A1's job keys out of the PS5's server.c (%s) - has its emitter changed?" % ps5_path)
    for b in ps5_backstop_checks(ps5_text):
        fail(b)
    print('ok   the PS5 ends a download whose stage the choke point refused `downloaded` with why slot-*, '
          'the words the PS4 job is run against below (D2 backstop, one word for both consoles)')
    if "p4_vcmp" in src or "P4_VCMP_UNKNOWN" in src:
        fail("server_ps4.c carries its own version rule again - every comparison uses ver_cmp")

    ver = extract(lane, "static int ver_cmp(", "ver_cmp")
    parts = [
        extract(src, "#define P4_PORTS_MAX", "p4_ports_parse"),
        extract(src, "static int fs_write_path_allowed(", "fs_write_path_allowed"),
        extract(src, "static int fs_drive_root(", "fs_drive_root"),
        extract(src, "static long long fs_write_need(", "fs_write_need"),
        extract(src, "#define FS_LEN_MAX", "fs_parse_len"),
        extract(src, "static const char *hdr_find(", "hdr_find"),
        extract(src, "static int accepts_gzip(", "accepts_gzip"),
        extract(src, "static void p4_note_text(", "p4_note_text"),
        extract(src, "static void p4_stem(", "p4_stem"),
        # 4.0.0: the catalogue's .bin rows, compiled with NO PAYLOAD_BINS - the shape
        # of today's generated header (which leaves out everything that reads a row)
        extract(src, "static int p4_bin_row(", "p4_bin_catalogued"),
        extract(src, "static int host_is_local(", "host_is_local"),
        extract(src, "static const char *req_header_value(", "request_origin_ok"),
        ver,
    ]

    vc = []
    for have, tag, want in PAIRS:
        vc.append("  { %s, %s, %s }," % (cstr(tag), cstr(have), "-2" if want is None else str(want)))
    for a, b, want in EXTRA:
        vc.append("  { %s, %s, %s }," % (cstr(a), cstr(b), "-2" if want is None else str(want)))
    pc = []
    for lst, want in PORTS:
        pc.append("  { %s, %d, {%s} }," % (cstr(lst), len(want), ",".join(str(w) for w in want) or "0"))
    gc = ["  { %s, %d, %s }," % (cstr(r), w, cstr(why)) for r, w, why in GZIP]
    lc = ["  { %s, %d, %dLL }," % (cstr(t), rc, v) for t, rc, v in LENS]
    oc = ["  { %s, %d, %s }," % (cstr(r), w, cstr(why)) for r, w, why in ORIGINS]
    main_c = (MAIN.replace("@VC@", "\n".join(vc))
                  .replace("@POK@", " ".join(cstr(p) + "," for p in PATHS_OK))
                  .replace("@PNO@", " ".join(cstr(p) + "," for p in PATHS_REFUSED))
                  .replace("@PC@", "\n".join(pc))
                  .replace("@GC@", "\n".join(gc))
                  .replace("@LC@", "\n".join(lc))
                  .replace("@OC@", "\n".join(oc)))
    code = PRELUDE + "\n\n".join(parts) + main_c

    web_parts = [
        extract(src, "static int write_all(", "write_all"),
        extract(src, "static void send_status(", "send_status"),
        extract(src, "static const char *ctype_for(", "ctype_for"),
        extract(src, "static int etag_matches(", "etag_matches"),
        extract(src, "#define BULK_BUF_BYTES", "bulk_buf_get"),
        extract(src, "static void bulk_buf_free(", "bulk_buf_free"),
        extract(src, "static void mkparents(", "mkparents"),
        extract(src, "static int send_file_ex(", "send_file_req"),
        extract(src, "static int accepts_gzip(", "accepts_gzip"),
        extract(src, "static void serve_static(", "serve_static"),
        extract(src, "static int web_file_same(", "web_file_same"),
        extract(src, "static int web_bundle_index(", "web_bundle_index"),
        extract(src, "static int web_put_file(", "web_put_file"),
        extract(src, "static void web_gz_follow(", "web_gz_follow"),
        extract(src, "static void extract_web(", "extract_web"),
    ]

    gate_parts = [
        extract(src, "/* ---- WHO A REQUEST NAMED", "send_status"),
        extract(src, "static void fs_refuse_as(", "fs_refuse"),
        extract(src, "static const char *req_header_value(", "req_header_value"),
        extract(src, "static int opaque_origin_ok(", "opaque_origin_ok"),
        extract(src, "static int origin_is_opaque(", "origin_is_opaque"),
        extract(src, "static int request_origin_ok(", "request_origin_ok"),
        extract(src, "static int sec_fetch_ok(const char *req) {", "sec_fetch_ok"),
        extract(src, "static int host_header_ok(", "host_header_ok"),
        extract(src, "static int pms_request_marked(", "pms_request_marked"),
        extract(src, "static int request_may_kick(const char *req) {", "request_may_kick"),
        extract(src, "static int route_changes_state(", "route_changes_state"),
        extract(src, "#define HOST_NOT_ALLOWED_JSON", "request_refused"),
        extract(src, "static const char *hdr_find(", "hdr_find"),
        extract(src, "static int header_end(", "header_whole"),
        extract(src, "#define HEADER_INCOMPLETE_JSON", "post_body_read"),
        extract(src, "static int req_target(", "req_target"),
        # conn_serve itself, with the routes it hands a request to stubbed in GATE_PRELUDE
        extract(src, "#define REQ_HEAD_DEADLINE_MS", "read_request_head"),
        extract(src, "static void conn_serve(int fd) {", "conn_serve"),
    ]

    up_parts = [
        extract(src, "static int hexval(", "hexval"),
        extract(src, "static void url_decode(", "url_decode"),
        extract(src, "static const char *qparam_raw(", "qparam_fit"),
        extract(src, "static const char *strcasestr_local(const char *hay, const char *needle) {",
                "strcasestr_local"),
        extract(src, "static int p4_utf8_need(", "p4_utf8_need"),
        extract(src, "static void json_escape(", "json_escape"),
        extract(src, "typedef struct { char *b; size_t n, cap; int bad; } p4b_t;", "p4l_add"),
        extract(src, "static int write_all(", "write_all"),
        extract(src, "static void send_status(", "send_status"),
        extract(src, "static void send_json(", "send_json"),
        extract(src, "#define BULK_BUF_BYTES", "bulk_buf_get"),
        extract(src, "static void bulk_buf_free(", "bulk_buf_free"),
        extract(src, "static char *slurp(", "slurp"),
        extract(src, "static void mkparents(", "mkparents"),
        extract(src, "#define PATH_TOO_LONG_JSON", "fs_param_path"),
        extract(src, "static int fs_deletable_path(", "fs_mkdir_path_allowed"),
        extract(src, "static int fs_write_path_allowed(", "fs_write_path_allowed"),
        extract(src, "static int fs_drive_root(", "fs_drive_root"),
        extract(src, "static int fs_drive_mounted(", "fs_drive_mounted"),
        extract(src, "static long long fs_write_need(", "fs_write_need"),
        extract(src, "#define FS_LEN_MAX", "fs_parse_len"),
        extract(src, "static long long fs_free_for(", "fs_free_for"),
        extract(src, "static void fs_send_stat(", "fs_send_stat"),
        extract(src, "static void fs_refuse_as(", "fs_refuse"),
        extract(src, "static const char *hdr_find(", "hdr_find"),
        extract(src, "static int header_end(", "header_whole"),
        # the gate chain, so a check and a write may cut a stale try off only with the page's mark
        extract(src, "static const char *req_header_value(", "req_header_value"),
        extract(src, "static int host_is_local(", "host_is_local"),
        extract(src, "static int opaque_origin_ok(", "opaque_origin_ok"),
        extract(src, "static int origin_is_opaque(", "origin_is_opaque"),
        extract(src, "static int request_origin_ok(", "request_origin_ok"),
        extract(src, "static int sec_fetch_ok(const char *req) {", "sec_fetch_ok"),
        extract(src, "static int host_header_ok(", "host_header_ok"),
        extract(src, "static int pms_request_marked(", "pms_request_marked"),
        extract(src, "static int request_may_kick(const char *req) {", "request_may_kick"),
        extract(src, "#define FS_FLY_MAX", "fs_fly_enter"),
        extract(src, "static void fs_fly_leave(", "fs_fly_leave"),
        FLY_SWITCH,
        extract(src, "typedef struct { const char *status; char body[", "fs_no"),
        extract(src, "#define FS_TOO_LARGE", "fs_guard_path"),
        extract(src, "#define FS_Q_DIGITS", "fs_q_number"),
        extract(src, "static int fs_guard_offset(", "fs_guard_offset"),
        extract(src, "#define FS_BAD_RESUME_JSON", "fs_guard_resume"),
        extract(src, "static int fs_guard_disk(", "fs_guard_disk"),
        extract(src, "static void fs_send_check(", "fs_send_check"),
        extract(src, "static void fs_check_route(", "fs_check_route"),
        extract(src, "static int fs_recv_write(", "fs_recv_write"),
        extract(src, "static void fs_write_route(", "fs_write_route"),
        FS_STUBS,
        extract(src, "static void fs_route(", "fs_route"),
        extract(src, "static int p4_path_is(", "p4_path_is"),
        extract(src, "static void post_dispatch(", "post_dispatch"),
        # payloads_place and what it needs
        extract(cheat, "static int path_ext_is(", "path_ext_is"),
        extract(src, "#define P4_UPLOAD_TEMP", "p4_payload_name_fix"),
        extract(src, "static int p4_copy_replace(", "p4_copy_replace"),
        extract(src, "static void p4_stem(", "p4_stem"),
        extract(src, "#define P4_OURS_STEM", "p4_ours_ps4_name"),
        # 4.0.0 (D2): the refusal codes, the flag, the words and sentences a refusal is said with, and
        # the 409 place and apply both answer
        span_text(src, "#define P4_FROM_MAX", "/* 1 when the generated table names projects"),
        span_text(src, "#define P4_PUB_NO_INFER", "/* THE ONE CHOKE POINT"),
        extract(src, "static const char *p4_identity_word(", "p4_send_kept"),
        PLACE_STUBS,
        # 4.0.0 (B4, E5): the ELF gate, the raw .bin size rule and the refusals payloads_place answers
        # with - lifted, so the place checks below run the console's own words
        extract(cheat, "static const char *json_str_after_lim(", "json_str_after_lim"),
        extract(cheat, "static const char *json_str_after(", "json_str_after"),
        # 4.0.0: the place's run is checked and sent from ONE open file - the ELF gate and
        # the sha of that descriptor (p4_fd_elf_kind, p4_fd_sha over the lane's sha256), p4_vet_fd and
        # p4_send_checked, all lifted; the loader itself is the counting stand-in above
        extract(src, "static char *p4_heap_buf(", "p4_heap_buf"),
        span_text(lane, "typedef struct {\n    unsigned int       h[8];", "#define GH_BUF_BYTES"),
        extract(lane, "static void pms_sha256_init(", "pms_sha256_final"),
        extract(src, "static int p4_fd_elf_kind(", "p4_fd_sha"),
        span_text(src, "/* A RAW PS4 PAYLOAD IS SMALL", "/* A bare .bin file name"),
        span_text(src, "/* p4_run_vet's answers", "/* A RAW .bin IS RUN ONLY WHEN IT IS KNOWN"),
        extract(src, "static int p4_vet_fd(", "p4_send_checked"),
        # ...and the catalogue's file_as: the name a placed .bin lands under
        extract(src, "static int p4_bin_row(", "p4_file_as"),
        span_text(src, "/* Where a refusal is said (p4_send_run_refused)", "/* ---- the boot (B4)"),
        extract(src, "static void payloads_place(", "payloads_place"),
        # 3.99.5: the boot keep rule moved out of pb_deploy_all into shared/pms_keep.h, which
        # tools/test_boot_keep_c.py drives directly (G2.2). pb_deploy_all now depends on the whole
        # api:2 infrastructure (the sha cache, the journal, pms_keep_decide) and can no longer be
        # lifted as a small standalone program, so its keep test lives in test_boot_keep_c now.
    ]

    # PATH_TOO_LONG_JSON is defined in GATE_PRELUDE; it must match the console's.
    if ("That file name is too long for the console. Shorten it and send it again."
            not in src):
        fail("server_ps4.c no longer carries the path_too_long sentence the gate program pins")

    cc = shutil.which("gcc") or shutil.which("cc") or shutil.which("clang")
    if not cc:
        if e7_bad:
            fail("E7's switches are not where the shared lane sees them: %s" % "; ".join(e7_bad))
        print("SKIP: no C compiler on PATH (gcc/cc/clang) - cannot run this gate here")
        return 0
    if len(PAIRS) != 39:
        fail("the live pair table has %d rows, the contract has 39" % len(PAIRS))
    tmp = tempfile.mkdtemp(prefix="pms-send-guards-")
    try:
        root = os.path.join(tmp, "data").replace("\\", "/")
        web_code = (WEB_PRELUDE.replace("@ROOT@", root) + "\n\n".join(web_parts) + WEB_MAIN)
        up_root = os.path.join(tmp, "console").replace("\\", "/")
        up_code = (UP_PRELUDE.replace("@ROOT@", up_root).replace("@PREAD_SHIM@", PREAD_SHIM)
                   .replace("@HELD_SWAP@", HELD_SWAP)
                   + "\n\n".join(up_parts) + UP_MAIN)
        gate_code = (GATE_PRELUDE + "\n\n".join(gate_parts) + GATE_MAIN)
        a2_root = os.path.join(tmp, "api2root").replace("\\", "/")
        a2_out = os.path.join(tmp, "api2out").replace("\\", "/")
        os.makedirs(a2_root)
        os.makedirs(a2_out)
        shas = {"ftp": hashlib.sha256(P4E_PY + b" FTPSRV BUNDLED BUILD 1.16").hexdigest(),
                "dns": hashlib.sha256(P4E_PY + b" NANODNS BUNDLED BUILD 0.4").hexdigest(),
                "old": hashlib.sha256(P4E_PY + b" FTPSRV OLD 1.15").hexdigest(),
                "new": hashlib.sha256(P4E_PY + b" FTPSRV 1.17 FROM A PRESS").hexdigest(),
                "unk": hashlib.sha256(P4E_PY + b" FTPSRV SOMEBODY'S OWN BUILD").hexdigest()}
        a2_body = (API2_PRELUDE.replace("@ROOT@", a2_root).replace("@OUT@", a2_out)
                   .replace("@PREAD_SHIM@", PREAD_SHIM).replace("@HELD_SWAP@", HELD_SWAP)
                   + "\n\n".join(api2_parts(src, lane, cheat)) + API2_MAIN)

        def a2_fill(code, tables):
            return (code.replace("@KNOWN_TABLES@", tables)
                    .replace("@SHA_FTP_OLD@", shas["old"]).replace("@SHA_FTP@", shas["ftp"])
                    .replace("@SHA_DNS@", shas["dns"])
                    .replace("@SHA_KF_LITE@", hashlib.sha256(KF_BYTES["lite"]).hexdigest())
                    .replace("@SHA_KF_NG0@", hashlib.sha256(KF_BYTES["ng0"]).hexdigest())
                    .replace("@SHA_RAW_KNOWN@", hashlib.sha256(RAW_KNOWN_PY).hexdigest())
                    .replace("@SHA_VT@", hashlib.sha256(VT_PY).hexdigest())
                    .replace("@SHA_VT244@", hashlib.sha256(VT244_PY).hexdigest())
                    .replace("@SHA_N04@", hashlib.sha256(N04_PY).hexdigest())
                    .replace("@SHA_RV12@", hashlib.sha256(RV12_PY).hexdigest()))
        a2_code = a2_fill(a2_body, KNOWN_TABLES_400)
        # THE SAME PROGRAM AGAINST THE 3.99.5 HEADER SHAPE (no `from`, no PAYLOAD_PROJECTS): the D2 code
        # sits behind #ifdef PAYLOAD_PROJECTS_COUNT, so a header generated before D2 still builds - with
        # no family at all. Compiled only (its family checks cannot pass without a family).
        a2_old = a2_fill(a2_body, KNOWN_TABLES_3995)
        if not only or only == "api2":
            # ...AND WITH NOT ONE WARNING MORE (VC-9): both shapes compiled alike (-O1 -Wall, as the
            # program itself is), and every warning the 3.99.5 shape gives must be one the 4.0.0 shape
            # gives too - a D2 helper only the family code calls (p4_mem_has) left outside the #ifdef
            # is an unused function there, one more warning in every build against such a header.
            warned = {}
            for tag, prog in (("3995", a2_old), ("400", a2_code)):
                ofile = os.path.join(tmp, "api2_%s.c" % tag)
                io.open(ofile, "w", encoding="utf-8", newline="\n").write(prog)
                r = subprocess.run([cc, "-c", "-O1", "-Wall", "-pthread", "-I" + SHARED, "-D__USE_MINGW_ANSI_STDIO=1",
                                    "-o", os.path.join(tmp, "api2_%s.o" % tag), ofile],
                                   capture_output=True, text=True)
                if r.returncode != 0:
                    print(r.stdout)
                    print(r.stderr)
                    if tag == "3995":
                        fail("the api:2 program does not compile against a 3.99.5 payload_versions.h (no "
                             "PAYLOAD_PROJECTS) - the D2 code is not behind #ifdef PAYLOAD_PROJECTS_COUNT")
                    fail("the lifted api:2 payload bookkeeping did not compile")
                warned[tag] = collections.Counter(re.findall(r"warning: (.*)", r.stderr))
            print("ok   the api:2 program compiles against a 3.99.5 payload_versions.h too (D2 behind "
                  "#ifdef PAYLOAD_PROJECTS_COUNT)")
            more = sorted((warned["3995"] - warned["400"]).elements())
            if more:
                fail("against a 3.99.5 payload_versions.h the api:2 program gives warning(s) the 4.0.0 shape "
                     "does not - D2 code outside #ifdef PAYLOAD_PROJECTS_COUNT: %s" % "; ".join(more))
            print("ok   ...and with no warning the 4.0.0 shape does not give (%d alike) - nothing of D2 is "
                  "left unused outside the #ifdef" % sum(warned["3995"].values()))
        # 4.0.0: the hand-over sends from a file already open (gh_send_payload_fd), lifted;
        # Nothing on the console sends by name any more, so the program's own
        # send_named opens a file for the checks that go by name.
        # it hashes what it streams with the lane's sha256, lifted ahead of it as the console
        # has it (the hand-over sits below #include "github_lane.h"); the file's sha comes from hashlib.
        loader_big = bytes([0x7F] + [i & 0x7F for i in range(1, 200000)])
        loader_code = (LOADER_PRE + extract(src, "static char *p4_heap_buf(", "p4_heap_buf") + "\n\n" +
                       span_text(lane, "typedef struct {\n    unsigned int       h[8];", "#define GH_BUF_BYTES") +
                       extract(lane, "static void pms_sha256_init(", "pms_sha256_final") + "\n\n" +
                       extract(src, "static int gh_send_payload_fd(", "gh_send_payload_fd") +
                       LOADER_MAIN.replace("@SHA_LOADER_BIG@", hashlib.sha256(loader_big).hexdigest()))
        e7_code = E7_PRE + "\n\n".join(e7_parts(src, lane, cheat)) + E7_MAIN
        for name, prog, what, extra in (("guards", code, "the lifted Send guards", ["-I" + SHARED]),
                                        ("web", web_code, "the lifted web-file lane", []),
                                        ("gate", gate_code, "the lifted N1-N5 gate", ["-pthread"]),
                                        ("upload", up_code, "the lifted upload lane", ["-pthread", "-I" + SHARED]),
                                        ("api2", a2_code, "the lifted api:2 payload bookkeeping",
                                         ["-pthread", "-I" + SHARED, "-D__USE_MINGW_ANSI_STDIO=1"]),
                                        ("loader", loader_code, "the lifted loader hand-over", []),
                                        ("e7", e7_code, "the lifted E7 ask, in this console's file order",
                                         ["-pthread", "-I" + SHARED])):
            if only and name != only:
                continue
            cfile = os.path.join(tmp, name + ".c")
            io.open(cfile, "w", encoding="utf-8", newline="\n").write(prog)
            exe = os.path.join(tmp, name + ".exe")
            r = subprocess.run([cc, "-O1", "-Wall"] + extra + ["-o", exe, cfile],
                               capture_output=True, text=True)
            if r.returncode != 0:
                print(r.stdout)
                print(r.stderr)
                fail("%s did not compile" % what)
            if r.stderr.strip():
                print(r.stderr.strip())
            try:
                r = subprocess.run([exe], capture_output=True, text=True, cwd=tmp, timeout=300)
            except subprocess.TimeoutExpired:
                fail("%s did not finish in 5 minutes - a writer that never left?" % what)
            print(r.stdout)
            if r.stderr.strip():
                print(r.stderr.strip())
            if r.returncode != 0:
                fail("%s misbehaves" % what)
        bad = api2_checks(a2_out, shas, ps5_keys) if (not only or only == "api2") else []
        if bad:
            fail("the api:2 documents are not what the contract says: %s" % "; ".join(bad[:6]))

        # ---- 4.0.0: the USB lister (A9), /api/devices (B6), the rescan's not_cheat (B4) ----
        def run_prog(name, prog, what, extra, args=()):
            cfile = os.path.join(tmp, name + ".c")
            io.open(cfile, "w", encoding="utf-8", newline="\n").write(prog)
            exe = os.path.join(tmp, name + ".exe")
            r = subprocess.run([cc, "-O1", "-Wall"] + extra + ["-o", exe, cfile], capture_output=True, text=True)
            if r.returncode != 0:
                print(r.stdout)
                print(r.stderr)
                fail("%s did not compile" % what)
            try:
                r = subprocess.run([exe] + list(args), capture_output=True, text=True, cwd=tmp, timeout=300)
            except subprocess.TimeoutExpired:
                fail("%s did not finish in 5 minutes" % what)
            print(r.stdout)
            if r.stderr.strip():
                print(r.stderr.strip())
            if r.returncode != 0:
                fail("%s misbehaves" % what)

        if not only or only == "usb":
            usb_root = os.path.join(tmp, "usbfs")
            usb_out = os.path.join(tmp, "usbout")
            os.makedirs(usb_out)
            want = usb_tree(usb_root)

            def usb_prog(source, dump, baseline, root=None, one=False, cap=None):
                parts = usb_parts(source, cheat)
                if cap and cap.get("max"):
                    # the same lister with a smaller memo: what it does past USB_FACTS_MAX
                    mx = re.compile(r"^#define USB_FACTS_MAX \d+$", re.M)
                    at = [i for i, p in enumerate(parts) if mx.search(p)]
                    if len(at) != 1 or len(mx.findall(parts[at[0]])) != 1:
                        fail("server_ps4.c has no one `#define USB_FACTS_MAX <rows>` in the lifted lister")
                    parts[at[0]] = mx.sub("#define USB_FACTS_MAX %d" % cap["max"], parts[at[0]])
                return (("#define PMS_BASELINE 1\n" if baseline else "") +
                        ("#define PMS_ONE_LISTING 1\n" if one else "") +
                        ("#define PMS_CAP 1\n#define PMS_CAP_FILES %d\n#define PMS_CAP_OPENS %d\n"
                         "#define PMS_CAP_KEPT %d\n" % (cap["files"], cap["opens"], cap["kept"]) if cap else "") +
                        USB_PRE.replace("@ROOT@", (root or usb_root).replace("\\", "/"))
                               .replace("@OUT@", usb_out.replace("\\", "/")).replace("@PREAD_SHIM@", PREAD_SHIM) +
                        "\n\n".join(parts) + USB_MAIN.replace("@DUMP@", cstr(dump)))
            run_prog("usb", usb_prog(src, "usb_new", False), "the lifted USB lister", ["-pthread", "-I" + SHARED])
            # 4.0.0: more PS5 packages than the list has rows, beside one PS4 package.
            # 300 of them - more than the 256 rows the memo once had - listed again and
            # again: 301 packages visited, 200 PS5 ones read whole (two opens each: the PS4 reader, then
            # the PS5 one), the 100 met with the list full asked only by the PS4 reader (one open), and
            # the PS4 package (one open). First with a memo of 250 rows (it keeps the first 250 it met,
            # and re-reads only the other 51), then as shipped (it keeps all 301 and reads nothing twice;
            # this one also deletes ten listed packages and takes the sticks out, so it runs last).
            cap_root = os.path.join(tmp, "usbcap")
            n5cap = 300
            cap_want = usb_cap_tree(cap_root, n5cap)
            cap_files, cap_opens = n5cap + 1, 2 * 200 + (n5cap - 200) + 1
            run_prog("usbcapsmall", usb_prog(src, "usb_cap_small", False, cap_root, True,
                                             {"files": cap_files, "opens": cap_opens, "kept": 250, "max": 250}),
                     "the lifted USB lister over %d PS5 packages, with a memo of 250 rows" % n5cap,
                     ["-pthread", "-I" + SHARED])
            run_prog("usbcap", usb_prog(src, "usb_cap", False, cap_root, True,
                                        {"files": cap_files, "opens": cap_opens, "kept": cap_files}),
                     "the lifted USB lister over a stick of %d PS5 packages" % n5cap, ["-pthread", "-I" + SHARED])
            cap_doc = io.open(os.path.join(usb_out, "usb_cap.json"), encoding="utf-8").read()
            cb = usb_cap_checks(cap_doc, n5cap, cap_want)
            if io.open(os.path.join(usb_out, "usb_cap_small.json"), encoding="utf-8").read() != cap_doc:
                cb.append("the lister with a memo of 250 rows answers another document than with 2048")
            else:
                print("  ok   ...with a memo of 250 rows the document is the same")
            if cb:
                fail("the USB lister is not what A9 says: %s" % "; ".join(cb[:6]))
            # 3.99.5's lister in the same harness: the PS4 rows A9 must leave exactly as they were
            old_src = None
            try:
                g = subprocess.run(["git", "-C", ROOT, "show", "8401f8a:ps4-app/onconsole/server_ps4.c"],
                                   capture_output=True, timeout=60)
                if g.returncode == 0:
                    old_src = g.stdout.decode("utf-8")
            except Exception:
                old_src = None
            if old_src is not None:
                run_prog("usb3995", usb_prog(old_src, "usb_old", True), "3.99.5's USB lister",
                         ["-pthread", "-I" + SHARED])
            new_doc = io.open(os.path.join(usb_out, "usb_new.json"), encoding="utf-8").read()
            old_doc = (io.open(os.path.join(usb_out, "usb_old.json"), encoding="utf-8").read()
                       if old_src is not None else None)
            ub = usb_checks(new_doc, old_doc, want)
            if ub:
                fail("the USB lister is not what A9 says: %s" % "; ".join(ub[:6]))
            # 4.0.0: build_library_json_locked was already past 4 KiB at -O0 on the console in
            # 3.99.5 (5,688 bytes, orbis-clang); the PS5 row A9 adds must not grow it. The same harness built
            # from both sources at -O0, the frame read from this compiler's own -Wframe-larger-than report.
            if old_src is not None:
                fr_new = frame_of(cc, tmp, usb_prog(src, "usb_fnew", False), "build_library_json_locked", "new")
                fr_old = frame_of(cc, tmp, usb_prog(old_src, "usb_fold", True), "build_library_json_locked", "old")
                if fr_new is None or fr_old is None:
                    fail("could not read build_library_json_locked's frame from %s at -O0 (%r, %r)" %
                         (os.path.basename(cc), fr_new, fr_old))
                if fr_new > fr_old:
                    fail("build_library_json_locked's frame grew from 3.99.5's %d to %d bytes at -O0 - the PS5 row "
                         "belongs in a function of its own (usb_ps5_row)" % (fr_old, fr_new))
                print("ok   build_library_json_locked's frame at -O0 is %d bytes, 3.99.5's %d - the PS5 row adds "
                      "nothing to it" % (fr_new, fr_old))

        if not only or only == "devices":
            dev_out = os.path.join(tmp, "devout")
            os.makedirs(dev_out)
            dev_code = (DEV_PRE.replace("@OUT@", dev_out.replace("\\", "/")) +
                        extract(src, "static void p4_fs_name(", "p4_fs_name") + "\n\n" +
                        extract(src, "static void send_devices(", "send_devices") + DEV_MAIN)
            run_prog("devices", dev_code, "the lifted /api/devices", [])
            db = dev_checks(io.open(os.path.join(dev_out, "devices.json"), encoding="utf-8").read())
            if db:
                fail("/api/devices is not what B6 says: %s" % "; ".join(db[:6]))

        if not only or only == "cheats":
            ch_root = os.path.join(tmp, "chfs")
            for d in ("data/pkg-mutant-shop/cheats/incoming/json/deeper", "data/pkg-mutant-shop/cheats/incoming/other",
                      "data/pkg-mutant-shop/cheats/json", "data/pkg-mutant-shop/cheats/shn",
                      "data/pkg-mutant-shop/cheats/mc4", "data/pkg-mutant-shop/cheats/patches",
                      "data/cheats", "mnt/usb3/cheats"):
                os.makedirs(os.path.join(ch_root, *d.split("/")))
            # THE SHIPPED LIBRARY, read only: every file but the patch library's build.txt markers ("Patch
            # database version: ..."), which are no cheat file and which the intake never files either
            lib = []
            for dp, _dn, fns in os.walk(os.path.join(ROOT, "assets", "cheats")):
                for fn in fns:
                    if fn != "build.txt":
                        lib.append(os.path.join(dp, fn).replace("\\", "/"))
            lst = os.path.join(tmp, "cheat_library.txt")
            io.open(lst, "w", encoding="utf-8", newline="\n").write("\n".join(sorted(lib)) + "\n")
            ch_code = (CH_PRE.replace("@ROOT@", ch_root.replace("\\", "/")).replace("@PREAD_SHIM@", PREAD_SHIM) +
                       "\n\n".join(cheat_parts(src, cheat)) + CH_MAIN)
            run_prog("cheats", ch_code, "the lifted cheat intake count", ["-pthread", "-I" + SHARED], args=[lst])

        if e7_bad:
            fail("E7's switches are not where the shared lane sees them: %s" % "; ".join(e7_bad))
        print("PASS: the PS4 payload's own Send guards, web-file lane, upload lane, api:2 "
              "bookkeeping, loader hand-over, E7 ask, USB lister, /api/devices and cheat intake count behave")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
