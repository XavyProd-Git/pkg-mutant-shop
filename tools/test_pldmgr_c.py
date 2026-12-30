#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PERTURBED: (retired) the slot's verdict without pl_retired_for -> "retired: a Run puts Kstuff-NG v1.00 over kstuff-lite v1.10", "retired: ...and so does the stager", "retired: ...and its download is not refused"
# PERTURBED: (retired) the load guard ranks the two by their numbers again -> "retired: a Run puts Kstuff-NG v1.00 over kstuff-lite v1.10 and starts it"; a retired project takes its own place too -> "retired: ...two copies of kstuff-lite are ranked"
# PERTURBED: (retired) any member takes any other's place -> "retired: kstuff-lite never goes over Kstuff-NG" + "retired: ...and two projects that both stand"; the boot keeps a retired project's file -> "retired: the boot puts the Kstuff-NG it carries in place"
# PERTURBED: (retired) what ran written down from a slot no list names -> "what ran: a copy Payload Manager's list does not name"
# PERTURBED: (once per boot) no process asked, no record asked, a place that runs or the load route not asked - one at a time -> "once per boot: a kstuff that runs, or that this boot's record names"
# PERTURBED: (once per boot, by the bytes) pl_once_by_bytes: says no; its sha lookup, its marker read, its 4 MiB limit, its "recorded for anything else" gone - one at a time -> "by the bytes: a kstuff sent under any other name", "by the bytes: ...a HEN by its sha256", "by the bytes: a homebrew enabler that carries a whole kstuff", "by the bytes: ...and a payload recorded as another"
# PERTURBED: (once per boot, by the bytes) not asked in pl_load_guarded, in pl_load_slot -> "by the bytes: a Run of a Kstuff-NG that lies under another name", "by the bytes: ...nor the copy only Payload Manager has"
# PERTURBED: (once per boot) the 409 without `other`, the record's project not asked, its file not held to the record's sha -> "once per boot: the answer names whose copy was started"
# PERTURBED: every repository row says `auto`, or none does -> "state.pm_repo: the copy Payload Manager's autoload list names says `auto`"
# PERTURBED: the from comparison in the choke point removed (pb_slot_verdict's `if (...!pms_eq_ci(src_from, sfrom))` -> `if (0)`) -> every caller red: "D2 apply: kstuff-lite never goes over", "D2 place: refused", "D2 load: Run never puts kstuff-lite", "D2 Run lane: refused", "D2 fetch 0:", "D2 fetch: an address that names no project", "D2 boot keep: a slot that became another project"
# PERTURBED: the choke point never asks (pb_family_guard not called in pb_stage_keep_ran_locked) -> "D2 apply: kstuff-lite never goes over", "D2 place: refused", "D2 Run lane: refused", "D2 fetch: an address that names no project", "D2 boot keep: a slot that became another project"
# PERTURBED: the fetch job's question before downloading removed -> "D2 fetch 0: the slot is asked BEFORE downloading"
# PERTURBED: the marker read's cache lookup removed -> "D2: the marker read is remembered by the file's path, size, mtime and inode"
# PERTURBED: any marker found proves a project (hits >= 1) -> "D2: both markers: unproven too"
# PERTURBED: PAYLOAD_KNOWN's from not asked first in pl_project_of -> "D2: ...PAYLOAD_KNOWN first"
# PERTURBED: have[] rows written with an empty from -> "D2 rows: have[] names the project"
# PERTURBED: replace_other honoured on any request (pl_replace_other_asked returns 1) -> "D2 apply: replace_other=1 with no request mark is ignored (R14)", "D2 place: replace_other=1 on an unmarked POST is ignored (R14)"
# PERTURBED: pb_keep_row stops filling the project fields -> "D2 boot keep: Kstuff-NG in our folder beside the bundled kstuff-lite is KEPT"
# PERTURBED: pl_write_bundle writes a packed row as it is (no unpack) -> "carried: a packed row is unpacked into our folder"
# PERTURBED: pl_write_bundle does not read back what came out (the sha256_file compare dropped) -> "carried: a packed copy that does not come out as the file is never given its name"
# PERTURBED: pb_keep_row goes on without the table's sha256 for a packed row -> "carried: ...nor is one no table names the sha256 of"
# PERTURBED: the sweep asks a packed row's twin for a note alone, as every other row's (if (0) for `packed`) -> "by hand: a start takes no copy away that nobody else can give back - and does take one proven older"
# PERTURBED: pb_carried_twin keeps every twin (return 1) -> "by hand: a start takes no copy away that nobody else can give back - and does take one proven older", "by hand: ...an older one put there since is not started for it"
# PERTURBED: pb_carried_twin does not ask for this build's own bytes -> "by hand: a start takes no copy away that nobody else can give back - and does take one proven older, or this build's own twin"
# PERTURBED: pb_carried_twin takes a version it cannot rank for an older one (!= 1) -> "by hand: ...nor one of the same version that is another build"
# PERTURBED: pb_keep_row leaves only_copy 0; pms_keep_decide (pms_keep.h) does not read it -> "by hand: ...nor does it write its own over one under the payload's own name"
# PERTURBED: a note counts for whatever lies under its stem (`its` 1) -> "by hand: ...an older one put there since is not started for it", "by hand: ...and so it is for any payload: a note speaks for the bytes it names"
# PERTURBED: pb_twin_first leaves pb_carried_twin out (return 0) -> "by hand: a Run starts it, and claims no version for it"
# PERTURBED: pb_twin_first does not ask who wrote the note (return 1) -> "by hand: ...until a press puts another one there"
# PERTURBED: the load route looks at the first file of that stem only (k < 1) -> "by hand: ...whichever of two files of that name the folder lists first"
# PERTURBED: pl_beside called by payload_bootstrap's keep (in pb_keep_row) -> "carried: ...and a boot makes nothing beside it"
# PERTURBED: pl_beside writes over what is there (the stat dropped) -> "beside: ...what the user has filled in is never touched"
# PERTURBED: pl_beside does not ask for the file an earlier version read (`was`) -> "beside: ...and no empty file while one lies where an earlier version read it"
# PERTURBED: (4.0.1) pl_beside leaves an older build's empty file in the old place (its pl_was_stock line dropped) -> "beside: ...but the empty one an older build made where an earlier version read it goes before the start"
# PERTURBED: (4.0.1) pl_was_stock asks the size alone (the sha256 compare dropped); pl_beside removes it while the new place holds nothing, or an empty file (the stat or the st_size test dropped) - one at a time -> "beside: ...and nothing else there goes"
# PERTURBED: pl_beside left out of pl_load_guarded, pl_load_slot, apply and place, one at a time -> "beside: a Run makes the file and the folder", "...the Run of a copy only Payload Manager has", "a PC's delivery makes them", "...and so does a phone's Send"
# PERTURBED: pl_load_guarded calls pl_beside after Payload Manager has the load -> "beside: a Run makes the file and the folder BEFORE Payload Manager is asked to start it"
# PERTURBED: pl_beside does not ask whose row it is (the strcmp dropped) -> "beside: another payload's Run makes nothing of it"
# PERTURBED: (O1) pl_load_guarded's family refusal starts the slot's copy again (no PL_LOAD_REFUSED) -> "D2 load: Run never puts kstuff-lite over Kstuff-NG, and starts NOTHING", "D2 load: ...nor over a copy nobody can name, and that copy is not started either", "D2 load route: Run of kstuff-lite over Kstuff-NG answers 409"
# PERTURBED: (O1) the choke-point backstop in pl_load_guarded starts the slot's copy -> "D2 load: a slot that became another project after the guard looked"
# PERTURBED: (O1) each of the load route's three branches stops answering PL_LOAD_REFUSED (if (0)) -> "D2 load route: a downloaded kstuff-lite refused over Kstuff-NG ends the route" / "D2 load route: Run of kstuff-lite over Kstuff-NG answers 409" / "D2 load route: ...and a payload this build does not carry"
# PERTURBED: (O1) pl_load_refused always answers slot-other-project -> "D2 load route: ...and over a copy nobody can name, 409 slot-unproven"
# PERTURBED: (VC-3) pb_family_guard guards a slot whose file is gone or empty (pl_slot_has_copy dropped) -> "D2 Run lane: a slot whose meta.json names a file that is gone", "D2 Run lane: ...nor is an empty one", "D2 load: ...and Run puts our copy into such a slot", "D2 apply: ...and apply stages into it"
# PERTURBED: (VC-3) the fetch pre-check guards a slot whose file is gone -> "D2 fetch: a slot whose meta.json names a file that is gone is not refused before the download"
# PERTURBED: (VC-4) the 16 MiB cap removed -> "D2: a family file one byte over 16 MiB is not read"; the cap as >= -> "D2: ...one of exactly 16 MiB is read whole"
# PERTURBED: (VC-5) pl_url_project matched by prefix -> "D2 fetch: a fork's address (EchoStretch/kstuff-lite-fork) names no project", "D2 fetch: ...so a fork's release is not refused before it downloads"
# PERTURBED: (VC-5) the ran row's same-bytes guard -> if (1) -> "D2 rows: ...and a ran record whose file now holds other bytes names no project"
# PERTURBED: (VC-5) the fetch pre-check's "the slot already holds the release" pass removed -> "D2 fetch: a slot that already holds the release's own bytes is not refused before the download"
# PERTURBED: (V7) pb_family_guard's same-bytes pass removed -> "D2 apply: ...even bytes nobody can name, when the slot already holds exactly them"
# PERTURBED: (VC-9) replace_other read with atoi again -> "D2 apply: ...nor do 01 and 1x"; pl_bytes_have built outside #ifdef PAYLOAD_PROJECTS_COUNT -> "the family helpers against 3.99.5's header, no D2 tables (-Wall -Werror)"
# 4.0.0, the console half of one press (program 7), each undone once on a copy of server.c and watched red:
# PERTURBED: pl_smp_port_up no longer asks Kraken first -> "E7.7: Kraken Mount runs and answers 10101 too..." + "...a Restart of ShadowMountPlus reads not-running..." + "...and a new Kraken sent over the one that runs is placed..." + "S31: ...10101 was never connected to"
# PERTURBED: an open 10101 believed on a remembered silence of Kraken's (return 1) -> "E7.7: a remembered silence of Kraken's does not make an open 10101 ShadowMountPlus"
# PERTURBED: the panel asks 10101 itself (port_busy in pl_payloads_reply) -> "E7.7: ...the panel says Kraken runs and ShadowMountPlus does not"; pl_mounter does -> "E7.7: /api/helpers names one mounter, Kraken Mount"
# PERTURBED: pl_running_evidence reads the panel's 30 s memory (port_http_alive) -> "E7.7: started within 30 s of a panel that found nobody..." + "E7.7: stopped within 30 s of a panel that found it..."
# PERTURBED: a start forgets nothing (pl_port_started not called by pl_ran_write), or port_http_starting not asked -> "E7.7: pressed again before it listens, Kraken Mount is not started twice, nor ShadowMountPlus beside it"
# PERTURBED: "no answer" kept 30 s after a start as ever -> "E7.7: ...and the panel sees it come up..."
# 4.0.0 (running means it works), each broken once on a COPY of server.c:
# PERTURBED: pl_table_port_up asks a "udp" row with port_busy -> "a debugger inside the system's own process runs while its UDP port is taken..."
# PERTURBED: pl_running_evidence asks no table port -> the same + "the load and place guards read the same port..." + "...and place?run=1 starts no second OmniPad..."
# PERTURBED: pl_anon_pid not asked by the reply -> "the payload.elf that was not there before is the process of the start..." + "a shop started again in the same boot still knows both"
# PERTURBED: pl_anon_pid not asked by pl_running_evidence -> "...the load and place guards see it run..." + "...so a second press starts no second one"
# PERTURBED: pl_running_evidence counts that pid as pid_seen -> "...the load and place guards see it run - with nothing for a restart to stop"
# PERTURBED: the pids there before a start not kept (n 0) -> "the payload.elf that was not there before is the process of the start..."
# PERTURBED: the largest new pid taken -> "a PC's own start is known the same way - and it is the first process of the two..."
# PERTURBED: a process another start was given counts again -> "...and a process that is known to be one payload's is never given to the next"
# PERTURBED: a new start drops the process of the one before from the record (r.pid 0 in pl_ran_write) -> "...a second start that made no process takes nothing away..."
# PERTURBED: the pid not written into the record -> "a shop started again in the same boot still knows both"
# PERTURBED: a record of any boot read (pms_ran_now not asked) -> "...and after a restart of the console a pid of the last boot is nobody's..."
# PERTURBED: a pid that was gone believed again -> "...and a later process that was given the same number is not it"
# PERTURBED: the watch takes a process while another start's may still come (pl_start_open not asked) -> "two started while neither process was there..." + "...nor is the installer's process the one of a payload started before it"
# PERTURBED: no turn waited for (pl_start_turn out of the load route / out of a PC's apply / out of a place with run=1, one at a time; a turn that never waits) -> "two payloads pressed a second apart (Run / a PC's own start / a phone's place with run=1)..."
# PERTURBED: pm_get notes no start -> "a payload started right after this app's installer: never its process..."
# PERTURBED: a load Payload Manager refused stays noted as a start -> "a load that was refused is no start..."
# PERTURBED: a start whose process its watch has found still counts as on its way -> "...and a process that is known to be one payload's is never given to the next" + "two payloads pressed a second apart..."
# PERTURBED: a taken UDP port does not say that its payload came -> "a start whose process ended unseen but whose UDP port is taken holds nothing back"
# PERTURBED: the second process of a payload takes the first one's place at once -> "a second copy that ran for a moment and ended..." + "...and one that stays is the payload from the moment the first is gone..."
# PERTURBED: the second one forgotten, or not written into the record when it takes over -> "...and one that stays is the payload from the moment the first is gone, in the record as well"
# PERTURBED: the first one's record not put back -> "a second copy that ran for a moment and ended: the first one still runs, by its own process and its own bytes..."
# PERTURBED: a payload with no PAYLOAD_POLICY row held back by that pid too -> "a payload in no catalogue, with no process name: running on its tile, and started again when it is pressed" + "...and a PC that sends it again is told that a start of it is not held back"
# PERTURBED: a PC's record starts no watch -> "a PC's own start is known the same way..."
# PERTURBED: the list's own name of it not looked for -> "one that is listed under its own name is that name's..."
# PERTURBED: pl_stem_autoloaded reads no "repo/" line -> "E7.7: Kraken Mount loaded at boot from a Payload Manager repository is seen by the boot's guard"; pl_staged_how reads any copy -> "E7.7: ...while a copy staged into its own slot starts when its tile says so..."
# PERTURBED: the new copy not flushed (pl_copy_part sync 0), its flush's failure ignored, the folder not flushed, the record not flushed, the record written after the file has its name - one at a time -> "D4.1: Payload Manager's new copy reaches the disk in order..." and/or "D4.1: ...bytes the disk did not take are never given the name..." + "D4.2: ...and a placement whose record cannot be written is not made..."
# PERTURBED: pl_startup does not sweep PLDMGR_SELF_DIR -> "D4.1: the copy a power cut left half-way is swept at the next start..."
# PERTURBED: the record without `before` -> "D4.2: the rollback of a copy that never landed..." + "D4.2: the copy a cut-off placement was replacing is still known as this app's..." + "D4.2: the same bytes are there and were this app's..."; that record not put right -> the last one; the rollback drops the earlier placement's record -> the first
# PERTURBED: the rollback removes a copy beside a newer one (pldmgr_newer_there not asked), or goes by its name alone -> "D4.2: a newer build in that folder that the record does not name..."
# PERTURBED: pl_job_told writes nothing -> every "the download's row: ..." check; each of its callers silenced, one at a time (the run done, refused, waiting, already running; the restart done, failed, waiting, not running; the placement; a copy not newer, by the route and by the worker that takes it back out; not listed as waiting; the hand-over by its own press; the name taken) -> that one's own check, with AUTO 0 and 1; the one of a build that does not switch Payload Manager over -> its own, with 0 0
# PERTURBED: pl_job_told takes any bytes for the job's -> "the download's row: a press about another copy of the same payload writes nothing..."; any stem -> "...a start of another payload that holds the very same bytes..."; a job that still runs -> "...nor does a press into a download that still runs..."; looks at the current job only -> "...the last payloads download before the job that runs now is told as well"
# PERTURBED: pl_started_by_hand keeps the waiting row, or tells the download nothing -> "started by hand: ..."; its four callers back to pl_ran_write, one at a time (Run, Run of a slot's copy, a place that runs, the record route) -> that way's own check; another file's start ends the row too -> the record route's; a copy that could not be hashed keeps its row -> "...a copy whose bytes cannot be read at once..."; the waiting restart's step left as it was -> "...a payload stopped and started again while its restart waits..."; a row that says running overwritten -> "...one that reads as running stays so"
# PERTURBED: pl_defer_unacted says nothing -> every "gone without its act: ..."; each of its callers silenced (the tick's other copy, its six hours, the restart's act, the run's act, a row that gave way) -> that one's own check; a copy that is gone called another one -> "...no copy there at any more"; a restart with no room for its worker not told -> "...a restart with no room for its worker..."
# PERTURBED: pl_running_evidence reads the 1.5 s list -> "...one that somebody else started a moment ago is seen..."; a start not noted, or not asked for -> "E7.7: ShadowMountPlus started by this shop, its process not listed yet..." + "...nor kstuff, not listed yet"; a start that never ends -> "...a start nothing came of does not hold the next one back..."; one that was seen still on its way -> "...one that ran and ended is started again at once"; the boot's record taken for a start -> its own; a restart's middle not asked (pl_restarting) -> "...while this shop restarts it..." + "...and a press while it runs answers busy"
# PERTURBED: pl_startup does not put the placement record back -> "D4.2: the power going at the record's own rename..."; any text taken for a record -> "...a .part the power tore is no record..."; the rollback answers sha_changed over the placement before it -> "...rolled back at once..."; gives way over any bytes -> "...bytes that are neither the record's nor the placement's before it..."
# PERTURBED: "run" not a step kind -> "the download's row: /api/payloads/step takes the step kind \"run\""
# PERTURBED: an installer the table refused answered as the waiting one's -> "a full table: an installer the table has no room for is told so..."
# PERTURBED: pl_name_for_399 moves nothing -> "nv: Kstuff-NG in kstuff's place..." + "nv: a copy nobody can prove is kstuff-lite..."; unproven copies left in rv -> the latter; PL_PROJECT_399 without kstuff's row -> both + "nv: PL_PROJECT_399 needs a row for kstuff..."
# PERTURBED: (again=1) read on any request -> "again: a GET, a POST without the mark, and one that does not ask for it..."; taken for any payload -> "again: ...no other payload, and never past its conflict"; the game not asked about, or by the list alone, without the payload's own row -> "again: not while a game stands on what it does..."; a restart press that stops the listed process of one of the three -> "again: a restart press on one of the three is told that there is no process to stop..." + "again: a marked press with again=1 starts each of the three once more"
# PERTURBED: (once per boot) the record of a homebrew enabler whose process is known counted for the whole boot -> "once per boot: a homebrew enabler whose process the catalogue names..."; a list that says nothing taken for proof that it ended -> the same
# PERTURBED: (two enablers) the record of a start not asked by pl_conflict_scan -> "E7.7: one homebrew enabler is not started..."; place asking before it knows what the file is -> the same; the mounters' sentence for the two of them -> "E7.7: ...and its detail says to restart the console..."
# PERTURBED: pl_load_slot never called -> "load_slot: a marked Run of a payload only Payload Manager holds..."; started on any request -> "load_slot (R14): a GET, and a POST without the mark, start nothing..."; a shared stem, or this app itself, started -> "load_slot: a stem two projects share is not started..."; the cap not sent -> "S41: caps says what this build can do"
# PERTURBED: (no milliseconds any more) the route asks Payload Manager itself -> "D4.1: the route answered before the pending_version check..." + "D4.1 (F11): ...never asks Payload Manager on the accept loop"; the tick acts itself -> "D6 (F10/L2): ..."; the HTTP memory 0 s or 3000 s long -> "E1: the HTTP probe's answer is remembered (30 s)..."; a version file opened without O_NONBLOCK -> "E7.9 (L3): a FIFO at a version file's path..."
# 4.0.0 (program 7 - one press finishes an update, built with each value of PLDMGR_SELF_UPDATE/PLDMGR_HANDOVER_AUTO - and program 8, the marker reader), each broken once on a copy:
# PERTURBED: the choke point's Payload Manager refusal removed (if (0)) -> "AR24: the choke point never writes Payload Manager's slot, whoever asks"
# PERTURBED: apply's Payload Manager branch removed (if (0)) -> "D4.1: apply places Payload Manager and answers at once {placed, rid, handover}"
# PERTURBED: the placement deletes the other copies in the self-update folder, as Payload Manager's own updater does -> "D4.1: ...an older copy beside it (the owner's 0.6.3) is left in place, and our own folder keeps its copy"
# PERTURBED: the pending_version check run on the route instead of a worker -> "D4.1: the route answered before the pending_version check - a 1.6 s list did not delay it"
# PERTURBED: the placement starts the hand-over with PLDMGR_HANDOVER_AUTO 0 (a->handover = 1) -> "D4.4 (AUTO 0): no hand-over - the record ends \"starts at the next boot\", nothing sent to elfldr"
# PERTURBED: the hand-over skipped with AUTO 1 (handed = 0) -> "D4.4 (AUTO 1): the placement hands over at once - sent to elfldr, the new autoload aborted, 0.6.5 verified"
# PERTURBED: /api/payloads asks Payload Manager on every reply (pm_self_fetch for pm_self_get) -> "D4.3: /api/payloads carries pm_self from the 30 s memory - six replies, no new question to Payload Manager"
# PERTURBED: a Payload Manager that did not answer is not remembered (no at = now) -> "D4.3: a Payload Manager that does not answer is asked again only after 30 s - not on every reply"
# PERTURBED: the strict x.y.z rule dropped from the marker reader -> "D4.5: ...and so is one whose marker is not a strict x.y.z (0.6.5-beta)" + program 8 "the marker reader: a beta -> none"
# PERTURBED: the marker reader never finds one (rc = 1) -> "D4.1: apply places Payload Manager..." + program 8 "the marker reader: a plain marker -> 0.6.5"
# PERTURBED: each hand-over gate removed in turn -> "D4.4: the hand-over is refused while a game runs (game-running)" / "...a download job runs (busy)" + "...an upload arrives (busy)" / "...the console is not awake (suspend or resume) (not-awake)" / "...elfldr is silent (elfldr-silent)"
# PERTURBED: the abort never sent (stopped = 1 without the POST) -> "D4.4: ...the placed build sent to elfldr, a NEW pldmgr pid, its autoload aborted (polled without the header, the abort a POST with it), its version verified"
# PERTURBED: the rollback's sha check removed -> "D4.2: ...and refuses, touching nothing, once that file's bytes changed"
# PERTURBED: the explicit hand-over's "already runs" guard removed -> "D4.4: the build that already runs is not handed over to again (409 pldmgr-current)"
# PERTURBED: restarted?rid= without its steps -> "D4.4: /api/payloads/restarted?rid= reports the record's steps and what the hand-over came to"
# PERTURBED: the load route's Payload Manager refusal removed -> "D4.5: /api/payloads/load never starts (nor stages) Payload Manager itself"
# PERTURBED: the place route's Payload Manager refusal removed -> "AR24: a phone place of Payload Manager is refused before anything is copied"
# PERTURBED: the fetch job's PB_ERR_PLDMGR branch removed -> "AR24: the console's own download of Payload Manager is never staged into its slot (why pldmgr-self)"
# PERTURBED: the shop hand-over route's sha check removed -> "D5: a sha that is not the staged copy's is refused - nothing loaded"
# PERTURBED: the shop hand-over route held back by a game (gates 1, 0) -> "D5: idle (a game running does not count) - the hand-over starts on a worker"
# PERTURBED: a busy shop hand-over leaves no deferred row -> "D5: busy (an upload arrives) - 409 busy and a deferred hand-over row, nothing loaded"
# PERTURBED: pl_console_idle without move_active -> "D5: busy (a game is on its way to another drive) - the same, half a game is never left there"
# PERTURBED: run-once's policy check removed -> "D6: a jailbreak-layer stem never runs once, whatever its row says"
# PERTURBED: run-once not held back by a game (gates 0, 0) -> "D6: a game runs - 409 deferred and a run-once row, nothing started"
# PERTURBED: run-once's "already running" check removed -> "D6: ...and never a second copy while it is still running"
# PERTURBED: defer=1 honoured on any request -> "R14: defer=1 on a POST without X-PMS-Request changes nothing"
# PERTURBED: pl_defer_add_for ignores the policy row's jailbreak flag -> "D6: from its PAYLOAD_POLICY row - a jailbreak-layer stem never gets a row, a NEVER stem no restart row"
# PERTURBED: conflicts never found (if (0)) -> "E7.7: the console's own load route refuses ShadowMountPlus while Kraken Mount runs (409 conflict)"
# PERTURBED: PAYLOAD_CONFLICTS read one way only -> "E7.7: the console's own load route refuses ShadowMountPlus while Kraken Mount runs (409 conflict)"
# PERTURBED: place?run=1's conflict check removed -> "E7.7: a place that would RUN Kraken while ShadowMountPlus runs is refused whole - nothing copied"
# PERTURBED: the HTTP probe sends no GET (a bare connect-and-close) -> "S31: every connection to Kraken's port was one GET / HTTP/1.0 - never a bare connect-and-close"
# PERTURBED: the HTTP probe's 30 s memo removed -> "E1: the HTTP probe's answer is remembered (30 s) - five panels, no new connection"
# PERTURBED: 9045 and 9090 allowed to the probe -> "E1: 9045 and 9090 are never asked, whatever a table says"
# PERTURBED: the mounter never names Kraken Mount -> "E7.7: /api/helpers' mounter names Kraken Mount when its port answers"
# PERTURBED: pl_place_max ignores PAYLOAD_INSTALLERS -> "E7.8: an installer (PAYLOAD_INSTALLERS) is placed past 64 MiB - hashed whole, staged whole"
# PERTURBED: pl_vfile_list reads no table -> "E7.9: state.vfile carries each version file's first line (trimmed) - a missing one is left out"
# PERTURBED: the fetch job's image check short-circuited (0 &&) -> "B3 (F6): the fetch job asks the image check BEFORE the rename - refused: ..."
# PERTURBED: caps without own_copy -> the documents' "caps says what this build can do (S41)" + program 7 "S41: caps says what this build can do"
# PERTURBED: caps says defer 0 -> the documents' "caps says what this build can do (S41)" + program 7 "S41: caps says what this build can do"
# 4.0.0, each broken once on a copy:
# PERTURBED: (F1/H2) the tick starts every due act, not one per tick -> "D6 (F1/H2): two restart rows due in the same tick - one act per tick, the second row KEPT..."
# PERTURBED: (F1) an act the restart lane turned away drops its row (AGAIN settled as DONE) -> "D6 (F1): a row whose act finds the restart lane taken is KEPT, its minute kept..."
# PERTURBED: (M2) pl_defer_run's restart act never restarts -> "D6 (F1/H2): two restart rows due in the same tick..."; its run-once act never loads -> "D6 (M2): a run-once row, ticked..."; its hand-over act never starts -> "D6 (M2): a hand-over row, ticked..."
# PERTURBED: (F2) "disabled" final again -> "D4.4 (F2): a new Payload Manager whose its first answers are the start-up \"disabled\"..." + "D4.4: ...its autoload aborted (polled without the header...)"; with AUTO 1 -> "D4.4 (AUTO 1): the placement hands over at once..."
# PERTURBED: (F2) a missed abort recorded as "skipped" -> "D4.4 (F2): ...it never leaves \"disabled\" within the bound - the abort is an ERROR..." + "D4.4: an autoload that already ran is a missed abort..."
# PERTURBED: (F2) /get_config ignored (wanted = 1) -> "D4.4 (F2): ...its config says autoload is off..." + "...its list names only delays and Payload Manager itself..."; Payload Manager's own list entry counted -> the latter
# PERTURBED: (F3) a wake not a blocker -> "D6 (F3): right after a wake nothing acts..."; the facts never read the wake (f->woke = 0) -> the same
# PERTURBED: (F4) the placement's record takes the lane (pl_rs_begin) -> "D4.1 (F4): the placement's pending check holds no restart lane..."; pl_rs_end frees the lane for any record -> "D4.1 (F4): ...and a record that holds no lane, ending, leaves the lane..."; a lane-busy restart with defer=1 leaves no row -> "D6 (F4): a restart that finds the one lane taken, with defer=1..."; (AUTO 1) the hand-over never gets the lane -> "D4.4 (AUTO 1): the placement hands over at once..."
# PERTURBED: (F5) our hand-over's others-waiting gate removed -> "D6 (F5): our hand-over waits while another row waits..."
# PERTURBED: (F6) pm_self never expires (fresh = 1) -> "D4.3 (F6): its last answer is reported while it is younger than 60 s..."
# PERTURBED: (F7) the same build by its version only -> "D5 (F7): a rebuild that kept the version number..."; a stamp that never matches -> "D5: a slot that holds the running build is not loaded again (same-build)"
# PERTURBED: (F8) the one-refresher latch removed -> "D4.3 (F8): five readers of a stale memory while one refresh runs - ONE question..."; the /version fallback removed -> "D4.3 (F8): /list_payloads without `self`..."; "not newer" weakened to "not older" -> "D4.1: ...and so is a copy of the SAME version..."; pm_self not folded into sig/usig -> "D4.3 (F8): Payload Manager's pending version is folded into sig and usig..."; pldmgr_placed_read's folder check removed -> "D4.2 (F8): a record naming a file outside Payload Manager's self-update folder..."
# PERTURBED: (F9) the name-taken refusal removed -> "D4.5 (F9): a pldmgr_v0.6.6.elf of other bytes this app did not place..."; our own placed copy refused too -> "D4.5 (F9): ...while the copy this app placed there itself..."
# PERTURBED: (F10/L2) the act run inline on the tick -> "D6 (F10/L2): the watcher's tick only decides..."; (L2) the row's stored slot ignored -> "D6 (L2): the tick reads a row's copy by the slot found when it was made..."
# PERTURBED: (F11) the synchronous ask put back on the route -> "D4.1 (F11): with nothing remembered of what runs, the route answers at once..."; the take-back's unlink removed, and the record not put back -> "D4.1 (F11): ...the worker compares with Payload Manager's own answer..."
# PERTURBED: (H1) a row made for the PC's own transfer -> "D6 (H1): a restart held back by the PC's OWN transfer (pc_busy=1) leaves NO row..."
# PERTURBED: (L1) a run-once that ran leaves its row -> "D6 (L1): a run-once pressed while its row waits ends that row..."
# PERTURBED: (L3) a cut first line reported -> "E7.9 (L3): a first line longer than 64 bytes is no version..."; the FIFO opened blocking with no S_ISREG -> "E7.9 (L3): a FIFO at a version file's path is never opened to wait on..."
# PERTURBED: the listing clears the table -> "D6: ...and changes nothing..."
# PERTURBED: dl_worker's image check run only with a digest (if (want[0]) {) -> "B3 (F6): the fetch job asks the image check BEFORE the rename..." (job 72 carries no digest)
# PERTURBED: (gates F7) the stems put back in the conflict sentence -> "E7.7 (F7): its detail says what happened and what to do, and names no stem..."
# 4.0.0, each broken once on a copy:
# PERTURBED: pm_self expires on a quiet minute again (silent = now - ok_at > PM_SELF_STALE_MS, no failed try asked) -> "D4.3: a quiet minute is not silence..."
# PERTURBED: PM_SELF_STALE_MS as 20 x PM_SELF_TTL_MS -> "D4.3: a Payload Manager that stopped answering..."; as 1 x PM_SELF_TTL_MS -> the same check (its 58 s side); never silent (silent = 0) -> the same check
# PERTURBED: pl_defer_drop_stem removed from pl_restart_now's worker path -> "D6 (L1): an explicit restart pressed while its row waits ends that row..."; from its inside_job path -> "D6 (L1): ...and so does the console's own download that restarted it..."; from pl_shop_handover_start -> "D6 (L1): our hand-over pressed while its own row waits ends that row..."
# PERTURBED: an unanswered /get_config read as "nothing would start" (if (!d) return 0;) -> "D4.4 (F2): a new Payload Manager whose /get_config was never answered..."
# PERTURBED: pl_rs_take_lane takes the lane while a restart holds it (AUTO 1) -> "D4.4 (F4, AUTO 1): a restart that holds the lane holds the placement's hand-over back..."
# PERTURBED: the "doing" skip removed from pl_rs_begin_ex -> "D4.1 (F4): four records still doing - the next one ... is refused..."
# PERTURBED: pl_file_has keeps no overlap (keep = 0;) -> "D5 (F7): the running build whose \"built\" stamp straddles the 64 KiB piece boundary..."
# PERTURBED: the record's path not compared (strcmp(rp, dst) || removed) -> "D4.5 (F9): ...nor is one whose bytes the record's sha names while the record names another path..."
# 4.0.0, each broken once on a copy:
# PERTURBED: pl_file_has's memmem put back (pl_mem_has(b, have, needle, nl) -> memmem(b, have, needle, nl)) -> "the console libcs: the PS5 server.c calls memmem" (the gate's first check; the real link of that source: ld.lld "undefined symbol: memmem", rc 1); a memmem call added to server_ps4.c's main (PMS_PLDMGR_PS4_C) -> "the console libcs: the PS4 server_ps4.c calls memmem"; the control - memmem( only in a comment and a string - stays green
# PERTURBED: the clock shift: now_ms_local made to start 1 s before program 7 (a WSL VM that has just booted) with F1 asking `> 0` again -> "D6 (F1): a row whose act finds the restart lane taken is KEPT..." (113 checks, 1 failure before the fix; the same clock with `!= 0`: green, f1_clock.py red mode 117/0); under that clock, an AGAIN act that restarts the row's minute (clear_since = 0) -> the same check
# PERTURBED: the worker's compare back to `running[0] == 0` -> "D4.1: a remembered Payload Manager of any age is not what runs now..." + "D4.1: ...and a copy this apply did not write..." (1/0 and 1/1); the hand-over route's guard back to any age (`if (!run[0])`) -> "D4.4: a memory older than 30 s is asked again before the hand-over..."; the guard asking on every press (`if (1)`) -> "D4.4: ...one younger than 30 s is taken as it is..."; the not-newer sentence always "taken back out" (`if (1)`) -> "D4.1: ...and a copy this apply did not write..."
# 4.0.0: a reply that dropped (programs 5 and 5x), a file held to its catalogue's size on both consoles, resumed or
# whole already (5x), a stable release behind ten pre-releases (3), a repository copy's name (9) - each broken once
# on a copy of the console's own file:
# PERTURBED: a reply that dropped answers its status again (https_get_text_to's `if (!whole) {` -> `if (0) {`) -> program 5 on both consoles: "check, a failed read: says ..." (st < 0, an empty buffer), "...the next one drops after 20 bytes: no status, an empty buffer..." and "a reply that ends, politely, before the length it announced dropped too"; program 5x: "a release list that drops is never read: ..." and "pkg-zone's catalogue drops: it is asked again, up to four times..."
# PERTURBED: the announced length not compared (`if (total >= clen) break;` -> `break;`) -> "a reply that ends, politely, before the length it announced dropped too"; a short one compared too (`cl64 > 1024` -> `cl64 > 0`) -> "...but a length under a kilobyte is not held to..."
# PERTURBED: a list whose document does not close taken for the list (https_get_json's `json_whole(buf)` -> `1`) -> program 5x on both consoles: "a list sent in chunks that ends early is never read...", "...nor is a list of tags", "pkg-zone's catalogue ends early...", "...an answer with nothing in it...", "...a page where the catalogue should be..." and "...ends early once..."; program 3: "a plain key's list ends early..."
# PERTURBED: only the last byte asked, not the whole document (json_whole answers whether it is the first one's closing bracket) -> "a list sent in chunks that ends early is never read..." (a list of files, and the notes' own brackets, end in one too); json_whole blind to strings (`else if (*s == '"') instr = 1;` dropped) -> the same check, and "...and one whose notes open a bracket and never close it"
# PERTURBED: pkg-zone's catalogue read by the plain GET (`pz ? https_get_json(` -> `0 ? https_get_json(`) -> the four "catalogue" checks of 5x; every source read by the document's (`pz ?` -> `1 ?`) -> "...while a project's PAGE is no JSON and is read as before"; github_tags by the plain one -> "...nor is a list of tags"
# PERTURBED: a plain key asked for Latest too (`if (stable && ((st == 200 && !rel) || st == -2))` -> `if ((st == 200 && !rel) || st == -2)`) -> "a plain key whose project has no releases: two questions..." and "...while a plain key whose list is larger than this console reads says so, and never asks for Latest"
# PERTURBED: a PC's answer that does not close taken (up_ask_pc's json_obj_end line dropped) -> "...nor a PC's answer that ends early, whatever it says of its age"
# PERTURBED: the dropped reply's verdict on TLS taken after its status is withdrawn (the `if (!whole)` block moved above the tls_verdict(0) line) -> "...the next one drops after 20 bytes: ... and not a word about this console's TLS, which worked"
# PERTURBED: (5x) a 416 ends as the file whatever its size (`goto whole;` -> `ret = 0; goto done;`) -> "E7.5: a leftover LONGER than the listed size, answered 416..." and "...nor one shorter than it" on both consoles
# PERTURBED: (5x) a resume compared without what is already here (`have + clen != exact` -> `clen != exact`) -> "E7.5: a download that resumes is whole at the listed size..."; both size checks skipped when a part exists -> "...a resume whose whole would be another size is refused..." and the cases after it
# PERTURBED: (5x) server_ps4.c without its PMS_HAVE_DL_EXACT, or with it below the include -> "server_ps4.c + github_lane.h (PS4)": the announced-size, no-length, resume and 416 checks; github_lane.h without pms_dl_exact -> "pms_dl_exact is not in github_lane.h (PS4)"
# PERTURBED: (5x) a refused download kept again (`unlink(part) == 0` -> `upload_quarantine(part, q, sizeof(q))`) -> "B3: a refused download's part is REMOVED..."
# PERTURBED: ten pre-releases end the question (`if (stable && ((st == 200 && !rel) || st == -2))` -> `if (0)`) -> "stable_only: pre-releases only among the ten - the project is asked once more..." and "...and none the project marks Latest (404)..."; its 404 not read as "none" (`else if (st == 404) st = 200;` dropped) -> "stable_only: no stable release among the ten, and none the project marks Latest (404)..."
# PERTURBED: (4.0.4) ten larger than this console reads end the question again (`|| st == -2` dropped from that condition) -> "stable_only: ten larger than this console reads - the project is asked for the one it marks Latest..." and "...and none it marks Latest (404) is no stable release..."
# PERTURBED: a PC's tags-only answer taken for a stable: key (`(a.prerelease || a.tags_only)` -> `(a.prerelease)`) -> "stable_only: ...nor is a PC's bare TAG (tags_only)..."
# PERTURBED: (E7.3) a repository copy not named by its record (the `vf = "repo"` block -> if (0)) -> "E7.3: a repository copy whose record's checksum is these very bytes' is NAMED by that record..."; named whatever its checksum (pms_sha_eq dropped) -> "...one whose bytes are not the ones its record describes is not..."; named over what this app knows (`!rv[0] &&` dropped) -> "...and bytes this app knows by itself keep the name it knows them by"
# 4.0.0 (E7.2, E7.3, E7.5 console, stable_only, E7.12/D6 pack), each broken once on a COPY of server.c (57 of 57 red as named; programs 3, 5x and 9):
# PERTURBED: upstream_worker drops the catalogue's size (`r.a[0].size = dsize > 0 ? dsize : 0` -> `0`) -> "pkg-zone: the worker answers the catalogue's version..." + "...held to that size"
# PERTURBED: a "stable:" key read as a plain one (`int stable = !strncmp(repo, "stable:", 7)` -> `0`) -> "a stable: key reads the project's newest ten..."
# PERTURBED: no "no stable release" sentence (`if (!rel && stable)` -> `if (0)`) -> "no stable release among the ten, and none the project marks Latest (404) - said..."
# PERTURBED: release_linked handed the key, not the project (`ghrepo` -> `repo`) -> "...its notes' links read as the project's own"
# PERTURBED: up_ask_pc takes a PC's pre-release for a stable: key (the refusal line removed) -> "a PC's PRE-release for a stable: key is not taken..."
# PERTURBED: up_ask_pc's page built from the key (`gr = repo`) -> "...its page the project's own, not the key's"
# PERTURBED: pms_dl_exact answers GitHub slots too (the "direct:" test removed) -> "...a GitHub asset's is not"
# PERTURBED: (5x) https_download's Content-Length compare removed (`if (exact > 0 && clen > 0 && have + clen != exact)` -> `if (0)`) -> "a transfer that announces another size than the catalogue's is refused..."
# PERTURBED: (5x) the end-of-body compare removed (`if (exact > 0 && have != exact)` -> `if (0)`) -> "with no Content-Length, a body shorter than the catalogue's size is not kept" + "...nor is one longer than it"
# PERTURBED: (5x) pms_dl_exact never asked (`exact = pms_dl_exact(url)` -> `exact = 0`) -> "...refused before a byte is written"
# PERTURBED: (E7.2) PL_PM_MAX back to 48 -> "a Payload Manager with 90 slots - all 90 are listed..."
# PERTURBED: (E7.2) the truncated flag never set (`if (pm_more && !pm.truncated)` -> `if (0)`) -> "101 slots - the first 96 are listed whole..."
# PERTURBED: (E7.3) the repository copies listed among state.pm's rows again (pl_list_add(&pm, &e) for every row) -> "...and never in state.pm, where a 3.99.5 PC would take it for a slot this app writes", "101 slots and 3 repository copies..." and the readers' checks; marked kind "repo" again -> "a repository slot is listed in state.pm_repo..."; the list not written, or its walk removed -> the same check and "...the project's its record names"
# PERTURBED: (E7.3) one ceiling for both lists (pl_pm_repo_collect given PL_PM_MAX - npm) -> "101 slots and 3 repository copies - 96 of the first and all of the others..."; a cut pm_repo not said, or said as "pm" -> "101 repository copies - the first 96 are listed and "pm_repo" is named in `truncated`..."
# PERTURBED: (E7.3) pl_name_for_399 run on a repository copy -> "...and the copy's name is in `rv`"; `from` not filled out of the record's `source`, or read from `source_url` -> "a repository copy whose bytes this app's tables do not know is the project's its record names..." and "this version's PC/page must say the repository copies..."; filled whatever the bytes are -> "...never when the record is about other bytes..."; over what the bytes say -> "...nor over what the bytes say..."; any host, or any name -> "...an address that names no GitHub project names none"
# PERTURBED: (B3) the fetch job's message without its second sentence, or both sentences given to its step -> "B3 (F6): the fetch job asks the image check BEFORE the rename - ... the job says why and what to do..."
# PERTURBED: (E7.3) any checksum text kept (`pms_hex64_ok(cs) && strlen(cs) == 64` dropped) -> "a checksum that is no sha is none"; the no-meta fallback removed -> "a repository slot with no meta.json..."
# PERTURBED: (E7.3) pl_payloads_sig blind to repo (its walk -> NULL) -> "...moves when a repository slot's meta.json changes"; pm_slot_find made to search repo/ -> "the writers' slot finder never answers a repository slot"
# PERTURBED: (R14) pl_action_asked true on any request (`if (g_post_req && pms_request_marked(g_post_req))` -> `if (1)`) -> "R14: action=pack with no request header..." (and test_route_marks_c's)
# PERTURBED: (D6 pack) no-app refusal removed (`if (!apps)` -> `if (0)`) -> "ProsperoEden is not installed - refused at once..."; the map's rule ignored (`if (rc != ZP_PACK_OK) return rc` -> `if (0)`) -> "a map to /data/prosperoeden itself is refused (shallow)"
# PERTURBED: (D6 pack) apply ignores the running app (`pl_handover_gates(1, ...)` -> `(0, ...)`) -> "the app is running - the download waits as a pack row..."; the table lets a pack act while it runs (pack added to the not-ours test) -> "while the app runs nothing is placed"; pl_defer_slot_sha's pack branch removed -> the same check
# PERTURBED: (D6 pack) the tick's pending wait removed (`if (have_sha < 0) continue;`) -> "a zip still being hashed is waited for"
# PERTURBED: (D6 pack) the dropped row keeps its zip (pl_defer_drop_if's release removed) -> tools/test_boot_keep_c.py's "a pack row six hours old is dropped (said), its zip with it"; the replaced row's zip kept -> "a newer download replaces the waiting one..."; pl_defer_drop_stem's release removed -> "a waiting pack row done another way goes with its zip"
# PERTURBED: (D6 pack) pl_defer_pack_release ignores the job (`if (!busy)` dropped) -> "a zip the pack's job is placing is never released under it"; the lane test removed from pl_pack_job_start -> "the pack's job never starts beside an unpacking..."
# PERTURBED: (D6 pack) dl_worker's fp_put removed -> "the console's own download of a pack records the digest..."; pl_pack_zip_path's folder test removed -> "only a .zip in the shop's pack folder is ever removed"
# PERTURBED: (D6 pack) pl_startup's pl_pack_sweep() removed -> "pl_startup must clear the pack folder..."; the sweep removing everything -> "a start clears the pack folder's zips and half downloads, nothing else"
# PERTURBED: (D6 pack) the job's own sha re-check removed -> "a zip that is not the bytes asked for is never placed"; the job's version tag not set -> "...its version its tag"; the job's zip not forgotten -> "...the row and the zip go" + "...nothing outside touched, the zip gone"
# PERTURBED: (D6 pack) pl_route_apply's action=pack branch disabled -> "ProsperoEden is not installed..." + "pl_route_apply must hand a marked action=pack..."; apply's sha compare removed -> "an ask whose sha is not the downloaded zip's is refused"
# PERTURBED: (E7.12, the folders of ours and Payload Manager's) PL_PACK_PROTECT emptied -> "a map into /data/pkg-mutant-shop/payloads/packs is refused (protected)" (and the other three, and the job's); pl_pack_dest_ours not asked by pl_pack_spec_check, or answering for the folder itself only -> the same
# PERTURBED: (E7.12) the pack's job places without asking pl_pack_spec_check again -> "...and the pack's own job holds its map to that too"; any name that starts like one of the folders taken for it -> "a folder whose name only starts like one of them is not one of them (the control)"
# PERTURBED: (the job lane) the second look under the claiming lock removed, one at a time, from engine_fetch_local, /api/engine/fetch and /api/engine/install-url -> "the job lane taken by a pack between the look and the claim - <that one> answers..."; pl_phb_job_keep_locked keeping a job that still runs -> the fetch one
# PERTURBED: (E7.12, the job lane) pl_pack_job_end, pl_pack_progress, and the job's first step written without asking whose job the lane shows, one at a time -> "a pack's job writes nothing into another job's record..."
# PERTURBED: (shared/pms_inflate.h, on a copy) inf_run_x without inf_take() -> "a cover is made while a pack is put in place - every pack is in place and every cover is whole, each waiting its turn"
# PERTURBED: (D6 pack) pl_pack_forget takes whatever has the zip's name, or pl_defer_add_pack does not note the zip's sha -> "...and the new download under its name is left alone" + "an act that finds another zip under the row's name does nothing..."
# PERTURBED: (D6 pack) a pack the table refused answered as the waiting one's -> "sixteen rows wait - a pack that could not be kept says so (too_many_waiting)..."; its zip not released -> "...and its zip goes with the refusal"
# PERTURBED: (D6 pack) a pack row whose job lane was taken at the act treated as done -> "the lane taken as the pack was about to start..."; the job's end removing a zip another row names -> "the job's end never removes a zip another row still waits for"
# PERTURBED: (E7.12) the pack's job ended before its zip is let go -> "a pack's zip is gone before its job reads as ended..."
# PERTURBED: (E7.12) pl_apply_pack's name check cut to "not empty" -> "a name with a folder in it, a parent or a leading dot is refused (bad_name)..."; a pack row accepted for a jailbreak-layer stem (jb -> 0) -> "a jailbreak-layer stem gets no pack row" + "...refused as not kept"
# PERTURBED: (E7.12, the job lane) pl_pack_job_start's ending of a job that got no thread removed, given another job's id, or g_pack_busy left set -> "a pack whose job got no thread gives the lane back..."; pl_apply_pack's release of its zip removed -> "...and an ask that ends so leaves no zip behind"; that release moved into pl_pack_job_start -> "a waiting pack whose act got no thread is tried again..."
# PERTURBED: (program 4) pl_fetch_pm_pick takes any pm= -> "...and so does one whose asset says nothing of whose it is - helper.elf in its own slot"
# 4.0.4 (C1, the build's own table outranks a contradicting journal line or note; C3, the primary copy is the newest) - each
# undone once on a copy of server.c (PMS_PLDMGR_SERVER_C), programs 1 and 2 run over it, and watched red:
# PERTURBED: pl_claim_contradicted never contradicts -> "C1: a journal line and a note that call v0.8.4's bytes v0.9.1-pre-8736bec give way to PAYLOAD_KNOWN (vf known)" + "...known_version_of..." + "C1: the bundle's own row outranks a contradicting journal line too" + "...for known_version_of as well" + "...every copy of v0.8.4's bytes in it..." + "...the ran record..." + "C1: apply of v0.8.4's bytes under the release's tag records them as v0.8.4..." + "...a phone's place..." + "...a PC that teaches..." (9 red)
# PERTURBED: pb_version_of_ex's note step asks no table -> "C1: a journal line and a note that call v0.8.4's bytes v0.9.1-pre-8736bec give way to PAYLOAD_KNOWN (vf known)", "C1: ...and every copy of v0.8.4's bytes in it..."
# PERTURBED: known_version_of keeps a contradicted journal line -> "C1: ...and so does known_version_of, the boot keep's known_v and the twins' name", "C1: ...for known_version_of as well (the table's name, not the line's)"
# PERTURBED: pl_tag_for_bytes records the tag as it came -> "C1: apply of v0.8.4's bytes under the release's tag records them as v0.8.4 - the note, the journal line, the answer, the log", "C1: ...a phone's place of them under that tag records v0.8.4 too", "C1: ...and a PC that teaches the console that name is recorded the table's"
# PERTURBED: (4.0.4) pl_claim_contradicted counts "cannot tell" again (`return ver_cmp(claim, tv) != 0;`, on a copy of server.c) -> program 2 "C1: a table name with no number in it ("latest") contradicts no note - v1.11 stands (vf note)", "C1: ...nor a journal line (vf journal)", "C1: ...nor in known_version_of, the boot keep's known_v", "C1: ...and a press that names those bytes v1.11 is recorded v1.11, not "latest"" (4 red, 362 checks - the same 4 of 368 with the next line's checks; the control, the table's own word, stays green)
# PERTURBED: (4.0.4) pl_claim_contradicted symmetric again (`return c == 1 || c == -1;`, on a copy of server.c) -> program 2 "C1: a note "latest" over bytes the table calls v2.4.4 gives way to the table's name (vf known)", "...and so does a journal line "latest"", "...in known_version_of too...", "...and a press that names those bytes "latest" is recorded v2.4.4, said in the log", "C1: "nightly" over bytes the table calls nightly-2026-12-04..." (5 red of 368; the previous line's four checks and the v1.0-over-v1.2 control stay green)
# PERTURBED: pm_slot_find hands pm_slot_pick no mtimes (the rule before 4.0.4) -> program 1 "C3: ...and with neither, the newest copy...", "C3: ...and a slot whose payload file is not there is never the newest..."; program 2 "C3: the writers' slot is the one written last...", "C3: ...and a Run starts it..." (and three older Run checks, whose writers and readers then disagree)
# PERTURBED: /api/payloads (pl_pm_collect) hands pm_slot_pick no mtimes -> "C3: /api/payloads marks the same slot primary - the one written last"
# PERTURBED: pm_slot_pick takes the OLDEST copy -> program 1 "C3: ...and with neither, the newest copy...", "C3: ...a slot whose payload file is not there..."; program 2 "C3: the writers' slot is the one written last...", "C3: /api/payloads marks the same slot primary...", "C3: ...and a Run starts it..."
"""Gate: the PS5 payload talks to Payload Manager 0.5.x AND 0.6.0, writes where each one looks, and
reports what the console holds and runs by its BYTES.

WHAT CHANGED UNDER US. Payload Manager 0.6.0 (measured on the owner's PS5 the day it came out):
  * a GET of /loadpayload or /process_kill answers 405 - its own page sends both as a POST with
    "X-PLDMGR-Request: 1". Every load the payload made was that GET, which is how a console on
    0.6.0 could not start our installer (no installs at all) and FTP did not come back at boot;
  * every payload lives in /data/pldmgr/payloads/local/<slot>/ with a meta.json, .layout says "2",
    and the autoload list names slots - so a copy written to the old folder is read by nothing.

HOW THIS TESTS IT. The functions are LIFTED OUT OF ps5-app/onconsole/server.c BY TEXT and compiled in
WSL (the payload's socket and file code is POSIX, which a Windows compiler would only imitate).

Program 1 - the stager and its neighbours:
  * pm_send / pm_get against a Payload Manager forked off inside the test binary, answering as
    0.5.x (GET only) and as 0.6.0 (POST + header only);
  * pb_stage_named against a temporary /data, laid out as 0.5.x and as 0.6.0 - with every fixture
    a real ELF header, because since 3.99.5 a source that is not an ELF is refused (CONTRACT B4.7),
    a want_sha that does not match leaves the slot as it was, and every copy goes through a .part
    of its own (G5.4);
  * pm_slot_find's PRIMARY slot (A1.1): the one autoload.txt names, else the one named after the
    stem, else (4.0.4, C3) the newest copy - the slot whose payload was written last - and the first
    by name only between two of one second; never whichever readdir lists first;
  * pm_stem, the one stem rule, as a fixpoint (E8);
  * json_escape, which every reply goes through: well-formed UTF-8 passes whole, anything else is
    dropped;
  * pb_log_add, the boot log's only appender: bounded, and payload_bootstrap uses nothing else.

Program 2 - THE PAYLOAD FACTS (3.99.5, CONTRACT A1-A5, B2-B4, C3.3, C4, D2): the whole block from
"WHAT THIS CONSOLE HOLDS AND RUNS" to pl_startup, with a Payload Manager in a thread of the test that
lists, kills and starts fake processes:
  * the sha cache: a reader never hashes, the worker names the file, the cache is persisted and a
    stale entry is never used; our own ELF is named by the APP_VERSION inside it (A3 step 0);
  * the journal: the newest line wins, a line a power cut left unfinished is dropped, past 400
    lines the newest 300 are kept; ran records; a half-renamed file is recovered from its .part;
  * pb_version_of's order: journal, note, PAYLOAD_KNOWN, bundle, legacy note - and (4.0.4, C1) a journal
    line or a note that names bytes the build's own tables name as another release gives way to the
    tables (pb_version_of, known_version_of, every row of /api/payloads); apply, place and record write
    the tables' name over such a tag; and the primary of two slots with neither an autoload line nor
    the stem's name is the one written last (pm_slot_find, the /api/payloads flag and a Run agree);
  * the /api/payloads document (parsed as JSON by this script): every old key, the api:2 facts,
    primary slots, live / live_x / live_asked, apps deduped, apps_st, apps_fp, ?sig= unchanged;
  * the boot keep rule (pb_keep_row) on the cases B4 names;
  * what this build carries PACKED (4.0.0, Leonida Menu): unpacked into our folder only when the file that comes
    out is the one the table's sha256 names, and what it reads beside itself (PAYLOAD_BESIDE) made where it is
    put or started - never at boot, never over a file that is there, none while there is one where an earlier version
    read it, and the empty one an older build made there removed while the new place holds one; a copy of it the user put into our folder by
    hand, which nothing else can give back: the sweep, the boot and a Run;
  * apply, record, taken, step and restarted; the A5 inference before a running copy is replaced;
    a restart done on a worker and polled; the console's own refusals (game, jailbreak, no row);
  * the download job's queue row and its buttons; the /api/payloads/load guard;
  * the phone place (pl_route_place), the console's own download (dl_worker) and its archive step
    (job_archive_step), run for real with the network and the unpacker stubbed: what each one
    records, and that a copy that changed under it is never staged;
  * the A2 signature, the 15-minute job window, a second restart while one runs, restarts newest
    first, and that a reply the heap could not build whole is refused rather than sent with a hole;
  * the G4 trace's PS5 fixes (CONTRACT 0.6): a payload that names no process (OmniPad, listed as
    payload.elf) running by its own PAYLOAD_PORTS port - live with pid 0, refused a second start,
    and no other port ever tried, 9045 above all; A1's `job` reads "canceled" for a cancel, carries
    tag/outcome/staged_how/next, and goes when its row is dismissed on the console - once the job
    has stopped, and never because an older row was dismissed after it; a phone's "name (1).elf"
    lands in the payload's own slot; fetch's pm= is that payload's own copy only;
  * the last round's console fixes: a restart the console's own download was asked for and did not
    do says why IN WORDS on its step - the PC's sentence for a reason ("A game is running", "Another
    restart was running") or C3.3's for a failure - with the code kept in the job's `why`; a
    canceled job's outcome is "" (the PS4's word), never "failed"; and a step marked done in place,
    or given new words in place, moves A1's sig (never usig), so a ?sig= reader repaints its steps;
    a download that did not finish says so in the PS4's sentence ("The download did not finish
    (...)", "Canceled" on the step of a cancel), with the transport's raw codes and paths made plain
    words first (pms_plain_words), run for real through dl_worker;
  * ONE PROJECT PER SLOT (4.0.0, CONTRACT D2): kstuff-lite and Kstuff-NG share the stem kstuff (a
    family, from the PAYLOAD_PROJECTS fixture, with the real builds' markers) and a synthetic family
    famx the boot keep may stage. pl_project_of names a copy by PAYLOAD_KNOWN's `from`, else by the ONE
    marker in its bytes (a file of at most 16 MiB, read whole), else unproven, and remembers the read
    by path, size, mtime and inode; pb_version_of_ex returns `from`. EACH OF THE SIX WRITERS of a
    Payload Manager slot goes through pb_stage_keep_ran_locked and is refused over another project's or
    an unproven copy, the slot's bytes unchanged: apply and place (409 slot-other-project with `other`,
    or slot-unproven, said in words), the load guard (O1: nothing staged and NOTHING STARTED - its own
    check, and the choke point when the slot changes under it - and GET /api/payloads/load, handle()'s
    block lifted whole, answers 409 like apply on each of its three branches), the Run lane (rc != 0),
    the console's own download (asked BEFORE it downloads when the release address names a project -
    nothing downloaded, the job skipped; a fork's address names none - and refused at the choke point
    when it names none), and the boot keep (Kstuff-NG in our folder beside the bundled lite is kept; a
    slot that becomes another project between the keep rule's decision and the stage is refused by the
    choke point). A slot whose meta.json names a file that is gone, or empty, holds no copy: nothing to
    write over. The very same bytes - even unproven ones - are never a refusal. replace_other=1 replaces
    only on a marked POST (none, unmarked, X-PMS-Request: 0 and a value other than exactly "1" are
    ignored); a Kstuff-NG update over a lite folder copy and an NG slot passes, and our folder follows;
    the have, pm and ran rows of /api/payloads say `from` (a ran row only while its file still holds
    the bytes that ran).
Program 3 - THE PC FIRST (3.99.5, CONTRACT E7): the shared upstream worker and up_ask_pc, with a PC
and GitHub played by the test: a PC's whole, young, fetchable answer is taken (via the PC, its age
kept); an answer GitHub's browser links only, an old one, ok:false, an old PC's 404, no PC, a PC
that does not answer (then not asked for a minute) and a forced check all go to GitHub as before.
That is a console without the hook (no pms_companion_failed: one shared minute) - both consoles
define it today, so this shape is what the shared worker does for any console that does not.
Program 3b is the PS5's: the real pms_companion_first, pms_companion_failed and pc_register with two PCs - the one that does not
answer sits out its minute alone, the next project asks the next PC, an announcement does not end
the minute early, the library's own back-off is not touched, a PC back on another port is a new
program, and a full table's slot handed to another machine keeps nothing of the old PC's (its version
would rank the newcomer). And WHAT IS KEPT AS A PC (3.99.5): the PS4's 24 refused announcements and
both consoles' own ports never enter the table - through pc_register and through /api/register-pc's
own parse (pc_announce), whose whole decoded address and whole port must pass - so none is asked a
release question or offered to a window; an entry this console's own address moved onto is neither,
whether lan_ip_str names that address or an announcement arrived on it (g_self_heard, fd_local_ip -
lan_ip_str answers 127.0.0.1 for good on a network with no gateway); and /api/network, /api/pcs,
/api/companion and /api/sources (pc_network_json, pc_pcs_json, pc_companion_json, pc_sources_json,
parsed as JSON here) list every fresh PC whole: eight of them at the longest a row can be - 15-character
addresses, 63-byte names of quotes and backslashes, 15-quote versions, the widest count - and eight
with long quoted names, where a fixed buffer left out all past the fifth (the source bar: the third).
Program 4 - FETCH'S pm= UNDER THE REAL TABLES: pl_fetch_pm_pick compiled against the generated
ps5-app/onconsole/payload_versions.h (program 2's PAYLOAD_POLICY is a fixture), with the catalogue's
own helpers and payload files: XPSemu's helper.elf lands in its xpsemu-helper slot, and every PS5
payload's catalogue file stays its pm= when the page names it by its stem.
Program 5 - THE HTTPS LANE'S WORDS (3.99.5): https_get_text_to and https_download, lifted with the
TLS stack code and compiled against an SDK of stubs that fails whichever step it is told to - from
server.c, and from the PS4's synced github_lane.h with PMS_TLS_KEEP, as each console builds it. Every
step that can fail says its own sentence (https_fail_words), with no code in it; the step, its code
and the address go to the log; the resolver and certificate codes keep their own sentences, without
the code; a connection that dropped says how far it got; a file that could not be created says so in
PMS_PLAIN_NO_FILE's words; the far end's status (404 and 410 apart from the rest), a file that cannot
be written and a body that ended early each say what to do, with the number in the log. Every
sentence is held to tools/message_report.py's lint, and the two consoles must say the same ones.
The PS5's plain-http lane (http_download), which no program runs, is read: every error it writes is a
word of that table or a sentence that says what to do, and none of its old raw shapes is left.
Program 7 - ONE PRESS FINISHES AN UPDATE (4.0.0, CONTRACT D4-D6, E7.7-E7.9, B3 F6): program 2's code with a
driver of its own, built for PLDMGR_SELF_UPDATE/PLDMGR_HANDOVER_AUTO 1/0, 1/1 and 0/0, beside a fake elfldr
(an ELF sent whole "starts": a new pldmgr pid, its version, its autoload waiting) and an HTTP service for
Kraken Mount that counts every connection and every GET. Payload Manager's update is placed in its own
self-update folder - never its local/pldmgr slot, by any lane - with an older copy left in place, the
pldmgr-placed.json record, the route answering before the pending check (a slow list does not delay it),
and the hand-over only with AUTO 1 or by its explicit route; each gate (game, busy, upload, spawn, not
awake, elfldr silent) refuses; the abort is a POST with the header, the poll a GET without it; the
rollback removes exactly the recorded file while its sha holds; pm_self comes from a 30 s memory - kept
through a quiet minute, dropped once Payload Manager is silent (a failed try, its last answer over 60 s
old) - and caps says what the build can do. A memory of any age is not what runs now: the
placement's worker always compares with Payload Manager's own first answer (a copy not newer is taken back
out, and one this apply did not write is said to stay), and the explicit hand-over asks again once the
memory is older than 30 s. Our shop's hand-over (sha, busy -> 409 and a deferred row, a game does not
count, the same build is not loaded again), run-once (policy 'o', never a jailbreak row, deferred while a
game runs, never twice), apply's defer=1 only on a marked POST, the conflict refusals of the load route and
of a place that runs, Kraken by ONE HTTP read (remembered 30 s, never 9045/9090), the mounter, the
installer's 160 MiB ceiling, the version file's first line, and the fetch job asking the image check
before its rename. KRAKEN MOUNT AS IT REALLY RUNS: it answers ShadowMountPlus's API port too and has no
process name of its own, so it is asked first and 10101 proves nothing while it answers; what starts or
refuses a payload asks its port now, whatever a panel remembers, and a repository copy of it in Payload
Manager's autoload counts at boot. THE POWER GOING at each rename of a placement: what is flushed and in
which order, what the record names, what a rollback then removes. HOW A PRESS ENDED is in the row of the
download it belongs to (an installer's one run, a restart kept for later, a placement, a start by hand, a
row that went without its act). A START DECIDES ON WHAT RUNS NOW: not on a list from a second ago, with what
this shop has just started and what it is restarting counted in. A payload only
Payload Manager holds is started by a marked POST of the Run, and by nothing less. And Kstuff-NG's number
goes out in `nv`, where 3.99.5 does not read it as kstuff-lite's: 3.99.5's own readers, out of this
repository's history, read the documents this program wrote exactly as they read a 3.99.5 console's.
No check here measures time: what must not wait is told by which thread asked, and in which order.
Program 8 - THE MARKER READER beside Payload Manager's own repository_self_update_version_fd (lifted from its
source when it is on this machine) over edge cases and the real 0.6.5 binary (PMS_PLDMGR_SRC,
PMS_PLDMGR_REAL_065, else internal/refs; each said loudly when absent).
Program 6 - THE HEADER WITHOUT D2's TABLES (4.0.0): the family helpers that read PAYLOAD_KNOWN's `from`
and PAYLOAD_PROJECTS, lifted with their #ifdef PAYLOAD_PROJECTS_COUNT guards, compile clean under
-Wall -Werror against the 4.0.0 tables AND against 3.99.5's header shape (no from, no PAYLOAD_PROJECTS),
and answer as each shape should: a family and its projects with the tables, no family without them.
FIRST OF ALL, without WSL - THE CONSOLE LIBCS (4.0.0): every program here builds against glibc, so
none of them can see a call the console's own libc lacks. No console source (the PS5 server.c, the PS4
server_ps4.c, shared/*.h) may use a NOT_IN_CONSOLE_LIBC function (memmem) in its code - comments and
strings aside, with a positive control on both sides.
Skips (exit 0, and says so) where WSL or its compiler is not there.

    python tools/test_pldmgr_c.py
"""
import hashlib
import io
import json
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
# PMS_PLDMGR_SERVER_C points the test at an edited copy - for perturbation runs only.
SRC = os.environ.get("PMS_PLDMGR_SERVER_C") or os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
# PMS_PLDMGR_SHARED points the programs at an edited copy of shared/ - for perturbation runs only.
SHARED = os.environ.get("PMS_PLDMGR_SHARED") or os.path.join(ROOT, "shared")
# PMS_PLDMGR_PS4_C, likewise, for the console-libc check's PS4 source.
PS4_SRC = os.environ.get("PMS_PLDMGR_PS4_C") or os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")

from ps4_sync_cheat_core import defn, region                   # noqa: E402

# ======================= THE CONSOLE LIBCS (4.0.0) =======================
# Every program here compiles the lifted code against glibc, which HAS these functions - so a call to one
# of them passes every program and then fails the console's own link: `ld.lld: error: undefined symbol:
# memmem` (pl_file_has), an ELF that could not be built at all, with every gate green. The
# PS5 SDK's libc has no memmem (server.c carries pl_bytes_have / pl_mem_has instead). No console source -
# the PS5 server.c, the PS4 server_ps4.c, the shared headers both include - may name one outside a
# comment or a string. A function a console link names one day goes into this tuple.
NOT_IN_CONSOLE_LIBC = ("memmem",)


def c_code_only(text):
    """C source with every comment removed and every string or character literal emptied, so a word in
    a comment or a message is never read as code."""
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c == "/" and text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
            out.append(" ")
        elif c == "/" and text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif c in "\"'":
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            out.append(c + c)
            i = j + 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def libc_calls(text):
    """The NOT_IN_CONSOLE_LIBC names the C text's code (not its comments or strings) uses."""
    code = c_code_only(text)
    return [f for f in NOT_IN_CONSOLE_LIBC if re.search(r"\b%s\b" % re.escape(f), code)]


def console_libc_check():
    """(bad, files read): every console source against NOT_IN_CONSOLE_LIBC, with its positive controls -
    the reader finds a call in code and none in a comment or a string, and it read each console's real
    source to its end (main(), near the bottom of both, is code it sees - nothing swallowed on the way)."""
    bad = []
    ctl = ('/* memmem(a, b, c, d) */ int x; // memmem(\n const char *s = "memmem(a, b, c, d)";\n'
           "char q = '\"'; void *y = memmem(h, hn, \"/*\", 2); /* memmem */\n")
    if libc_calls(ctl) != ["memmem"] or libc_calls(ctl.replace("void *y = memmem(", "void *y = pl_mem_has(")):
        bad.append("the console-libc reader does not tell a call from a comment or a string (its positive control)")
    files = [SRC, PS4_SRC] + sorted(os.path.join(SHARED, f) for f in os.listdir(SHARED) if f.endswith(".h"))
    for f in files:
        try:
            t = io.open(f, encoding="utf-8", errors="replace").read()
        except OSError as e:
            bad.append("the console-libc check could not read %s: %s" % (f, e))
            continue
        name = ("the PS5 server.c" if f == SRC else "the PS4 server_ps4.c" if f == PS4_SRC
                else "shared/" + os.path.basename(f))
        hit = libc_calls(t)
        if hit:
            bad.append("%s calls %s, which the console's libc does not have - the ELF would not link; "
                       "search with our own helper (pl_mem_has) (%s)" % (name, ", ".join(hit), f))
        if f in (SRC, PS4_SRC) and not re.search(r"\bint main\s*\(", c_code_only(t)):
            bad.append("the console-libc check did not read %s's code to its end (main() not found - the positive "
                       "control) (%s)" % (name, f))
    return bad, len(files)

PRELUDE = r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdarg.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <dirent.h>
#include <errno.h>
#include <pthread.h>
#include <sched.h>
#include <utime.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <sys/time.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <signal.h>
#include "pms_keep.h"

static int g_pm_port;
#define PLDMGR_PORT g_pm_port
static long long g_inst_ms = 1234567;
/* the boot log with guard bytes behind it: a write past its end lands in `guard` */
static struct { char log[320]; char guard[64]; } g_pbl;
#define g_pb_log g_pbl.log
static char g_log[65536];
static pthread_mutex_t g_log_lock = PTHREAD_MUTEX_INITIALIZER;
/* a test may act on a log line - the download worker's "delivered" is the moment between naming
   a file and staging it */
static void (*g_ilog_hook)(const char *line);
static void ilog(const char *fmt, ...) {
    char b[900]; va_list ap; va_start(ap, fmt); vsnprintf(b, sizeof(b), fmt, ap); va_end(ap);
    pthread_mutex_lock(&g_log_lock);
    if (strlen(g_log) + strlen(b) + 2 < sizeof(g_log)) { strcat(g_log, b); strcat(g_log, "\n"); }
    pthread_mutex_unlock(&g_log_lock);
    if (g_ilog_hook) g_ilog_hook(b);
}
static void write_all(int fd, const char *buf, size_t len) {
    while (len) { ssize_t w = write(fd, buf, len); if (w <= 0) return; buf += w; len -= (size_t)w; }
}
/* 4.0.0: WHO ASKS - a connection made on one thread, the one that stands for the accept loop or for the
   watcher's tick, counted while a test watches it. "It answered at once" is this, not milliseconds. */
static pthread_t g_loop_tid;
static volatile int g_loop_on, g_loop_conns, g_loop_asks;
static int on_loop(void) { return g_loop_on && pthread_equal(pthread_self(), g_loop_tid); }
static void loop_watch(void) { g_loop_tid = pthread_self(); g_loop_conns = g_loop_asks = 0; g_loop_on = 1; }
static int connect_local(int port, int rcv_ms, int snd_ms) {
    (void)rcv_ms; (void)snd_ms;
    if (on_loop()) g_loop_conns++;
    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (s < 0) return -1;
    struct sockaddr_in a; memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET; a.sin_port = htons((unsigned short)port);
    a.sin_addr.s_addr = htonl(0x7f000001);
    if (connect(s, (struct sockaddr *)&a, sizeof(a)) != 0) { close(s); return -1; }
    return s;
}
'''

DRIVER = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }

/* A Payload Manager in a child process: answers `n` requests as `mode` ("0.5" or "0.6") and
   writes one line per request - "<METHOD> <has header>" - to the pipe. */
static int fake_pm(const char *mode, int n, int *pipe_rd) {
    int ls = socket(AF_INET, SOCK_STREAM, 0);
    int one = 1; setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    struct sockaddr_in a; memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001); a.sin_port = 0;
    bind(ls, (struct sockaddr *)&a, sizeof(a)); listen(ls, 8);
    socklen_t al = sizeof(a); getsockname(ls, (struct sockaddr *)&a, &al);
    int p[2]; if (pipe(p) != 0) return -1;
    pid_t pid = fork();
    if (pid == 0) {
        close(p[0]);
        for (int i = 0; i < n; i++) {
            int c = accept(ls, NULL, NULL);
            if (c < 0) break;
            char req[2048]; size_t got = 0;
            for (;;) {
                ssize_t r = read(c, req + got, sizeof(req) - 1 - got);
                if (r <= 0) break;
                got += (size_t)r; req[got] = 0;
                if (strstr(req, "\r\n\r\n")) break;
            }
            req[got] = 0;
            int post = !strncmp(req, "POST ", 5);
            int hdr = strstr(req, "\r\nX-PLDMGR-Request: 1\r\n") != NULL;
            char line[32]; snprintf(line, sizeof(line), "%s %d\n", post ? "POST" : "GET", hdr);
            write_all(p[1], line, strlen(line));
            const char *resp;
            if (!strcmp(mode, "0.6"))
                resp = !post ? "HTTP/1.0 405 Method Not Allowed\r\nContent-Length: 18\r\n\r\nMethod Not Allowed"
                     : !hdr ? "HTTP/1.0 403 Forbidden\r\nContent-Length: 9\r\n\r\nForbidden"
                     : "HTTP/1.0 200 OK\r\nContent-Length: 2\r\n\r\nOK";
            else
                resp = post ? "HTTP/1.0 405 Method Not Allowed\r\nContent-Length: 18\r\n\r\nMethod Not Allowed"
                     : "HTTP/1.0 200 OK\r\nContent-Length: 2\r\n\r\nOK";
            write_all(c, resp, strlen(resp));
            close(c);
        }
        close(p[1]);
        _exit(0);
    }
    close(ls); close(p[1]);
    *pipe_rd = p[0];
    return ntohs(a.sin_port);
}

static void slurp_fd(int fd, char *out, size_t sz) {
    size_t got = 0; ssize_t r;
    while (got + 1 < sz && (r = read(fd, out + got, sz - 1 - got)) > 0) got += (size_t)r;
    out[got] = 0;
}

static void put(const char *path, const char *body) {
    FILE *f = fopen(path, "wb"); fputs(body, f); fclose(f);
}
static long fsize(const char *path) { struct stat st; return stat(path, &st) ? -1 : (long)st.st_size; }
static int exists(const char *p) { struct stat st; return stat(p, &st) == 0; }
static void readf(const char *p, char *out, size_t sz) {
    out[0] = 0; FILE *f = fopen(p, "rb"); if (!f) return;
    size_t r = fread(out, 1, sz - 1, f); out[r] = 0; fclose(f);
}
/* "\x7f" "ELF" and then the body: every payload fixture is a real ELF header since 3.99.5 */
static void put_elf(const char *path, const char *body) {
    FILE *f = fopen(path, "wb"); fputs("\x7f" "ELF", f); fputs(body, f); fclose(f);
}
static int stray_part(const char *dir) {
    DIR *d = opendir(dir); if (!d) return 0;
    struct dirent *e; int n = 0;
    while ((e = readdir(d))) if (strstr(e->d_name, ".part")) n++;
    closedir(d);
    return n;
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    char seen[256];
    int rd;

    /* ---- 0.6.0: one POST with the header ---- */
    g_pm_port = fake_pm("0.6", 1, &rd);
    int rc = pm_get("/loadpayload:/data/pldmgr/payloads/pms-installer/pms-installer.elf");
    wait(NULL); slurp_fd(rd, seen, sizeof(seen)); close(rd);
    ok(rc == 0 && !strcmp(seen, "POST 1\n"), "0.6.0: a load is one POST carrying X-PLDMGR-Request");

    /* ---- 0.5.x: the POST is refused for its method, and the GET it always was follows ---- */
    g_pm_port = fake_pm("0.5", 2, &rd);
    rc = pm_get("/process_kill?pid=77");
    wait(NULL); slurp_fd(rd, seen, sizeof(seen)); close(rd);
    ok(rc == 0 && !strcmp(seen, "POST 1\nGET 0\n"), "0.5.x: the POST is refused, the old GET works");
    ok(strstr(g_log, "405") == NULL, "...and the refusal of the POST is not logged as a failure");

    /* ---- nobody there ---- */
    g_pm_port = 1;
    ok(pm_get("/loadpayload:/x.elf") != 0, "no Payload Manager is a failure, not a success");

    /* ---- the 0.5.x layout ---- */
    char src[512], out[700];
    snprintf(src, sizeof(src), "%s/src-ftpsrv.elf", ROOTDIR);
    put_elf(src, "ftpsrv-bytes-0123456789");
    rc = pb_stage_named(src, "ftpsrv-ps5.elf", NULL, out, sizeof(out));
    char want[700];
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/ftpsrv-ps5/ftpsrv-ps5.elf", ROOTDIR);
    ok(rc == 0 && !strcmp(out, want) && fsize(want) == 27, "0.5.x: a payload goes where it always went");

    /* ---- the 0.6.0 layout: .layout says 2 and the owner's slots exist ---- */
    char d[700];
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/.layout", ROOTDIR); put(d, "2\n");
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local", ROOTDIR); mkdir(d, 0777);
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local/ftpsrv", ROOTDIR); mkdir(d, 0777);
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local/ftpsrv/meta.json", ROOTDIR);
    put(d, "{\n  \"schema\": 2,\n  \"kind\": \"local\",\n  \"filename\": \"ftpsrv-ps5.elf\",\n  \"origin\": \"web_upload\"\n}\n");
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local/ftpsrv/ftpsrv-ps5.elf", ROOTDIR); put_elf(d, "old");
    rc = pb_stage_named(src, "ftpsrv.elf", NULL, out, sizeof(out));
    ok(rc == 0 && !strcmp(out, d) && fsize(d) == 27,
       "0.6.0: a payload with a slot is written INTO it, under the slot's own filename");
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ftpsrv/ftpsrv.elf", ROOTDIR);
    ok(!exists(want), "...and no second file appears beside it");
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ftpsrv/meta.json", ROOTDIR);
    ok(fsize(want) > 60, "...and the owner's meta.json is left as it was");
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ftpsrv", ROOTDIR);
    ok(stray_part(want) == 0, "...and the copy's own .part is gone once it has its name");

    /* a payload with no slot: a new one, with Payload Manager's meta.json */
    char src2[512];
    snprintf(src2, sizeof(src2), "%s/src-PS4Mount.elf", ROOTDIR);
    put_elf(src2, "ps4mount");
    rc = pb_stage_named(src2, "PS4Mount.elf", NULL, out, sizeof(out));
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ps4mount/PS4Mount.elf", ROOTDIR);
    ok(rc == 0 && !strcmp(out, want) && fsize(want) == 12, "0.6.0: a payload with no slot gets one");
    snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ps4mount/meta.json", ROOTDIR);
    char meta[600] = {0};
    FILE *mf = fopen(want, "rb"); if (mf) { size_t r = fread(meta, 1, sizeof(meta) - 1, mf); meta[r] = 0; fclose(mf); }
    ok(strstr(meta, "\"schema\": 2") && strstr(meta, "\"filename\": \"PS4Mount.elf\"")
       && strstr(meta, "\"kind\": \"local\""), "...with a meta.json in Payload Manager's own shape");

    /* the same bytes twice: nothing rewritten */
    struct stat a1, a2; stat(out, &a1);
    sleep(1);
    rc = pb_stage_named(src2, "PS4Mount.elf", NULL, out, sizeof(out));
    stat(out, &a2);
    ok(rc == 0 && a1.st_mtime == a2.st_mtime, "the same payload twice is not written twice");

    /* the same LENGTH but different bytes: a newer build is placed, not skipped (Payload Manager
       0.6.2 and 0.6.3 are exactly the same size, and "same size" used to mean "same file") */
    char src3[512], got3[32] = {0};
    snprintf(src3, sizeof(src3), "%s/src-PS4Mount-2.elf", ROOTDIR);
    put_elf(src3, "PS4MOUNT");
    rc = pb_stage_named(src3, "PS4Mount.elf", NULL, out, sizeof(out));
    FILE *gf = fopen(out, "rb");
    if (gf) { size_t r = fread(got3, 1, sizeof(got3) - 1, gf); got3[r] = 0; fclose(gf); }
    ok(rc == 0 && !strcmp(got3 + 4, "PS4MOUNT"),
       "a different build of the same length replaces the old one");

    /* names that are paths are refused, whichever layout */
    ok(pb_stage_named(src2, "../x.elf", NULL, out, sizeof(out)) != 0
       && pb_stage_named(src2, "a/b.elf", NULL, out, sizeof(out)) != 0
       && pb_stage_named(src2, "x.bin", NULL, out, sizeof(out)) != 0,
       "a name that is a path, or not an ELF, is never written");

    /* ---- 3.99.5: an ELF or nothing, the asked-for bytes or nothing (B4.7, G5.4) ---- */
    {
        char zip[512], slotf[700], before[64], after[64];
        snprintf(zip, sizeof(zip), "%s/y2jb_update.zip.elf", ROOTDIR);
        put(zip, "PK\x03\x04 this is an archive, not a payload");
        snprintf(slotf, sizeof(slotf), "%s/data/pldmgr/payloads/local/ps4mount/PS4Mount.elf", ROOTDIR);
        readf(slotf, before, sizeof(before));
        ok(pb_stage_named(zip, "PS4Mount.elf", NULL, out, sizeof(out)) != 0,
           "a source that does not start like an ELF is refused - an archive renamed .elf is not a payload");
        readf(slotf, after, sizeof(after));
        ok(!strcmp(before, after), "...and the slot is left exactly as it was");

        char src4[512];
        snprintf(src4, sizeof(src4), "%s/src-PS4Mount-3.elf", ROOTDIR);
        put_elf(src4, "ps4mount-three");
        char goodsha[72], badsha[72];
        sha256_file(src4, goodsha, sizeof(goodsha));
        snprintf(badsha, sizeof(badsha), "%064d", 7);
        ok(pb_stage_named(src4, "PS4Mount.elf", badsha, out, sizeof(out)) != 0,
           "a want_sha the copy does not match fails the stage");
        readf(slotf, after, sizeof(after));
        snprintf(want, sizeof(want), "%s/data/pldmgr/payloads/local/ps4mount", ROOTDIR);
        ok(!strcmp(before, after) && stray_part(want) == 0,
           "...leaving the old copy in place and no .part behind");
        ok(pb_stage_named(src4, "PS4Mount.elf", goodsha, out, sizeof(out)) == 0,
           "the right want_sha is staged");
        readf(slotf, after, sizeof(after));
        ok(!strcmp(after + 4, "ps4mount-three"), "...and the slot holds those bytes");
        ok(pb_stage_named(src4, "PS4Mount.elf", badsha, out, sizeof(out)) != 0,
           "the same bytes already there still fail a want_sha they are not - nothing vouches for them");
    }

    /* ---- every .part is this instance's and this write's own (G5.4) ---- */
    {
        char a[800], b2[800], w1[800];
        int ra = pms_part_name("/data/x/ftpsrv.elf", a, sizeof(a));
        int rb = pms_part_name("/data/x/ftpsrv.elf", b2, sizeof(b2));
        snprintf(w1, sizeof(w1), "/data/x/ftpsrv.elf.part-%lld-", g_inst_ms);
        ok(ra == 0 && rb == 0 && strcmp(a, b2) && !strncmp(a, w1, strlen(w1)) && !strncmp(b2, w1, strlen(w1)),
           "two writes of one file get two .part names, each <dest>.part-<instance ms>-<seq>");
    }

    /* ---- the PRIMARY slot of a stem (A1.1; 4.0.4, C3: the newest copy before the first by name) ---- */
    {
        char sd[700], al[700], dir[700], fn[300];
        static const char *SL[3] = { "smp-b", "smp-a", "shadowmountplus" };
        /* when each slot's payload was written: the one named after the stem the oldest, smp-b the newest */
        static const long long MT[3] = { 1797910790LL, 1796958585LL, 1790000000LL };
        for (int i = 0; i < 3; i++) {
            snprintf(sd, sizeof(sd), "%s/data/pldmgr/payloads/local/%s", ROOTDIR, SL[i]); mkdir(sd, 0777);
            char mp[760], body[200], ef[760];
            snprintf(body, sizeof(body), "{\"schema\": 2, \"kind\": \"local\", \"filename\": \"ShadowMountPlus-%d.elf\"}", i);
            snprintf(mp, sizeof(mp), "%s/meta.json", sd); put(mp, body);
            snprintf(ef, sizeof(ef), "%s/ShadowMountPlus-%d.elf", sd, i); put_elf(ef, "smp");
            struct utimbuf u; u.actime = u.modtime = (time_t)MT[i]; utime(ef, &u);
        }
        snprintf(al, sizeof(al), "%s/data/pldmgr/autoload.txt", ROOTDIR);
        unlink(al);
        ok(pm_slot_find("shadowmountplus.elf", dir, sizeof(dir), fn, sizeof(fn)) &&
           strstr(dir, "/local/shadowmountplus") && !strcmp(fn, "ShadowMountPlus-2.elf"),
           "with no autoload list, the slot named after the stem is the primary - older than the others as it is");
        put(al, "!5000\n\nlocal/nanodns\r\nlocal/smp-a\nlocal/pkg-mutant-shop\n");
        ok(pm_slot_find("shadowmountplus.elf", dir, sizeof(dir), fn, sizeof(fn)) &&
           strstr(dir, "/local/smp-a") && !strcmp(fn, "ShadowMountPlus-1.elf"),
           "the slot autoload.txt starts is the primary - delay lines, blank lines and CRs aside, and a newer copy beside it");
        put(al, "local/nanodns\n");
        snprintf(sd, sizeof(sd), "%s/data/pldmgr/payloads/local/shadowmountplus/meta.json", ROOTDIR);
        unlink(sd);
        ok(pm_slot_find("shadowmountplus.elf", dir, sizeof(dir), fn, sizeof(fn)) &&
           strstr(dir, "/local/smp-b") && !strcmp(fn, "ShadowMountPlus-0.elf"),
           "C3: ...and with neither, the newest copy - the slot whose payload was written last, never the first by name");
        {
            char ef[760];
            snprintf(ef, sizeof(ef), "%s/data/pldmgr/payloads/local/smp-b/ShadowMountPlus-0.elf", ROOTDIR);
            struct utimbuf u; u.actime = u.modtime = (time_t)MT[1]; utime(ef, &u);
        }
        ok(pm_slot_find("shadowmountplus.elf", dir, sizeof(dir), fn, sizeof(fn)) &&
           strstr(dir, "/local/smp-a"),
           "C3: ...two written in the same second, the first by name - never whichever readdir lists first");
        {
            /* a slot whose meta.json names a file that is not there is no newest copy */
            char ed[760], em[800];
            snprintf(ed, sizeof(ed), "%s/data/pldmgr/payloads/local/smp-0", ROOTDIR); mkdir(ed, 0777);
            snprintf(em, sizeof(em), "%s/meta.json", ed);
            put(em, "{\"schema\": 2, \"kind\": \"local\", \"filename\": \"ShadowMountPlus-9.elf\"}");
            ok(pm_slot_find("shadowmountplus.elf", dir, sizeof(dir), fn, sizeof(fn)) && strstr(dir, "/local/smp-a"),
               "C3: ...and a slot whose payload file is not there is never the newest, whatever its name");
            unlink(em); rmdir(ed);
        }
        char names[8][64];
        put(al, "!3000\nlocal/a\nlocal/b/b.elf\nnot-a-slot\nlocal/\n");
        int na = pm_autoload_read(names, 8);
        ok(na == 2 && !strcmp(names[0], "a") && !strcmp(names[1], "b"),
           "autoload.txt is read as its local/<slot> lines only");
        unlink(al);
    }

    /* ---- the one stem rule, a fixpoint (E8) ---- */
    {
        static const struct { const char *in, *out; } S[] = {
            { "ftpsrv-ps5.elf", "ftpsrv" }, { "pldmgr_v0.5.2.elf", "pldmgr" },
            { "x-1.7beta7.elf", "x" }, { "x_v0.6.1b.elf", "x" },
            { "OmniPad-PS5-1.0.4.elf", "omnipad" }, { "omnipad-ps5.elf", "omnipad" },
            { "OmniPad-PS5.elf", "omnipad" }, { "x-PS4-0.7.0.elf", "x" },
            { "ftpsrv-1.16-ng-stable.elf", "ftpsrv-1.16-ng-stable" },
            { "webkit-autoloader-installer_v0.6.1.elf", "webkit-autoloader-installer" },
            { "PKG-MUTANT-SHOP-PS4.elf", "pkg-mutant-shop" }, { "a-1b-2.elf", "a" },
            { "payload2.elf", "payload2" }, { "kstuff-lite_v1.10.elf", "kstuff-lite" },
        };
        int bad = 0;
        for (size_t i = 0; i < sizeof(S) / sizeof(S[0]); i++) {
            char o1[128], o2[128], again[160];
            pm_stem(S[i].in, o1, sizeof(o1));
            snprintf(again, sizeof(again), "%s.elf", o1);
            pm_stem(again, o2, sizeof(o2));
            if (strcmp(o1, S[i].out) || strcmp(o1, o2)) { printf("  stem %s -> %s (%s)\n", S[i].in, o1, o2); bad++; }
        }
        ok(!bad, "pm_stem is one fixpoint rule: OmniPad's three names are one stem, and stem(stem(x)+\".elf\") == stem(x)");
    }

    /* ---- json_escape: a tag reaches the replies whole, so only well-formed UTF-8 may ---- */
    {
        char o[64];
        static const struct { const char *in, *out, *what; } J[] = {
            { "v1.0-\xC3\xB1", "v1.0-\xC3\xB1", "a 2-byte character passes" },
            { "Bloodborne\xE2\x84\xA2", "Bloodborne\xE2\x84\xA2", "a 3-byte one (the TM sign) passes" },
            { "\xF0\x9F\x8E\xAE", "\xF0\x9F\x8E\xAE", "a 4-byte one passes" },
            { "\xF4\x8F\xBF\xBF", "\xF4\x8F\xBF\xBF", "U+10FFFF, the last code point, passes" },
            { "a\xF5\x80\x80\x80" "b", "ab", "a lead byte past F4 is dropped" },
            { "a\xE0\x80\xAF" "b", "ab", "an overlong 3-byte form is dropped" },
            { "a\xF0\x80\x80\xAF" "b", "ab", "an overlong 4-byte form is dropped" },
            { "a\xC0\xAF" "b", "ab", "C0, an overlong lead, is dropped" },
            { "a\xED\xA0\x80" "b", "ab", "a UTF-16 surrogate is dropped" },
            { "a\xF4\x90\x80\x80" "b", "ab", "a code point past U+10FFFF is dropped" },
            { "a\xC3", "a", "a character cut at the end is dropped" },
            { "a\xE2\x84", "a", "...a 3-byte one too" },
            { "say \"hi\"\\", "say \\\"hi\\\"\\\\", "quotes and backslashes are escaped" },
        };
        for (size_t i = 0; i < sizeof(J) / sizeof(J[0]); i++) {
            char what[120];
            json_escape(J[i].in, o, sizeof(o));
            snprintf(what, sizeof(what), "json_escape: %s", J[i].what);
            ok(!strcmp(o, J[i].out), what);
        }
    }

    /* ---- the boot log: bounded, and never the reason the loop stops ---- */
    {
        char longtag[200];
        memset(&g_pbl, 'Z', sizeof(g_pbl));
        g_pb_log[0] = 0;
        memset(longtag, 'v', 159); longtag[159] = 0;
        size_t n = 0;
        for (int i = 0; i < 6; i++) pb_log_add(&n, "ps4mount", "kept", longtag);
        pb_log_add(&n, "ftpsrv", "started", NULL);
        int guard_ok = 1;
        for (size_t i = 0; i < sizeof(g_pbl.guard); i++) if (g_pbl.guard[i] != 'Z') guard_ok = 0;
        ok(guard_ok && n < sizeof(g_pb_log) && strlen(g_pb_log) == n,
           "the boot log never writes past its end, however long the kept tags are");
        g_pb_log[0] = 0; n = 0;
        pb_log_add(&n, "pldmgr", "shipped", NULL);
        pb_log_add(&n, "ps4mount", "kept", "v0.7.0");
        pb_log_add(&n, "ftpsrv", "already-running", NULL);
        ok(!strcmp(g_pb_log, "pldmgr=shipped,ps4mount=kept(v0.7.0),ftpsrv=already-running"),
           "...and reads as it always did");
    }

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

FUNCS = ("json_escape", "path_ext_is", "pm_stem", "pm_layout2", "pm_slot_filename", "pm_autoload_lines",
         "pm_autoload_read",
         "pm_slot_pick", "pm_slot_find", "pm_slot_meta", "pms_part_name", "pms_sha256_init",
         "pms_sha256_block", "pms_sha256_update", "pms_sha256_final", "sha256_file",
         "pb_stage_named", "pm_send", "pm_get", "pb_log_add")

# ================================ program 2: the payload facts ===================================

# The bundle this test's "build" carries, and the other builds it knows. Bytes as hex, so nothing
# needs escaping in C; their shas are computed here.
BLOBS = {
    "B_SMP": b"\x7fELF" + b"smp-bundle-1.0" * 4,
    "B_FTP": b"\x7fELF" + b"ftp-bundle-2.0" * 4,
    "B_INST": b"\x7fELF" + b"installer-of-this-build",
    # the bundled kstuff is kstuff-lite, and carries its project's marker as the real build does
    "B_KST": b"\x7fELF" + b"kstuff-v1.11 Kstuff Lite",
    "B_P4M": b"\x7fELF" + b"ps4mount-v0.6.1",
    "OLD_SMP": b"\x7fELF" + b"smp-old-0.9",
    "NEW_SMP": b"\x7fELF" + b"smp-new-1.1",
    "NEW_FTP": b"\x7fELF" + b"ftp-new-2.1",
    "OLD_P4M": b"\x7fELF" + b"ps4mount-v0.5.1",
    "OLD_INST": b"\x7fELF" + b"installer-of-the-last-build",
    "X_UNK": b"\x7fELF" + b"a-build-nobody-named",
    "X_UNK2": b"\x7fELF" + b"another-build-nobody-named",
    # ONE PROJECT PER SLOT (4.0.0, CONTRACT D2): the kstuff family - kstuff-lite and Kstuff-NG share
    # the stem - with the markers the real builds carry, and a synthetic family `famx` that, unlike
    # kstuff (a NEVER stem), the boot keep may stage into a slot
    "KS_LITE110": b"\x7fELF" + b"kstuff lite 1.10 -- Kstuff Lite --",
    "KS_OLDLITE": b"\x7fELF" + b"kstuff 1.00, an early build with no banner",
    "KS_LITE112": b"\x7fELF" + b"Kstuff Lite build 1.12",
    "KS_NG100": b"\x7fELF" + b"Welcome To Kstuff NG v1.00",
    "KS_NG101": b"\x7fELF" + b"Welcome To Kstuff NG v1.01",
    "KS_UNP": b"\x7fELF" + b"a kstuff build with no banner at all",
    "KS_BOTH": b"\x7fELF" + b"Kstuff Lite / Welcome To Kstuff NG",
    "FX_A09": b"\x7fELF" + b"famx 0.9 FAMX-A-BANNER",
    "FX_A10": b"\x7fELF" + b"famx 1.0 FAMX-A-BANNER bundled",
    "FX_A20": b"\x7fELF" + b"famx 2.0 FAMX-A-BANNER delivered",
    "FX_B30": b"\x7fELF" + b"famx 3.0 FAMX-B-BANNER, another project",
}
# 4.0.0: every build that lifts payload_place_vet includes shared/pms_ftype.h now, so a phone place
# runs the ELF gate (B4) - a 64-bit x86-64 executable header (pms_elf_kind reads its first 0x14 bytes).
# The copies the place route takes are such ELFs: kstuff-lite 1.12 (D2's place), and the place tests'
# own builds. Every other blob keeps its 4-byte magic, which apply and the stager check.
ELF64 = b"\x7fELF\x02\x01\x01" + b"\x00" * 9 + b"\x02\x00\x3e\x00"
BLOBS["KS_LITE112"] = ELF64 + b"Kstuff Lite build 1.12"
# ...and what a kstuff or a HEN is told by when the file is called something else: a sha this build knows, with no marker
# in the bytes; a marker, with a sha nobody knows
BLOBS["KS_P103"] = ELF64 + b"a Kstuff-NG known by its sha256 alone"
BLOBS["KS_P104"] = ELF64 + b"Welcome To Kstuff NG build 1.04"
BLOBS["HEN_P"] = ELF64 + b"a homebrew enabler known by its sha256"
BLOBS["P4M_KS"] = ELF64 + b"a mounter that names Welcome To Kstuff NG"
BLOBS["P_NEW_FTP"] = ELF64 + b"ftp-new-2.1"
BLOBS["P_X_UNK"] = ELF64 + b"a-build-nobody-named"
# PAYLOAD MANAGER'S OWN BUILDS, carrying its marker as the real one does (PLDMGR_VER:<x.y.z> and a
# NUL); one without it, and one whose version is not a strict x.y.z
BLOBS["PM_065"] = b"\x7fELF" + b"payload manager 0.6.5 build\x00PLDMGR_VER:0.6.5\x00rest of it"
BLOBS["PM_062"] = b"\x7fELF" + b"payload manager 0.6.2 build\x00PLDMGR_VER:0.6.2\x00"
BLOBS["PM_NOMARK"] = b"\x7fELF" + b"payload manager with no marker at all"
# a 0.6.6 build, and the same version published again with other bytes
BLOBS["PM_066"] = b"\x7fELF" + b"payload manager 0.6.6 build\x00PLDMGR_VER:0.6.6\x00"
BLOBS["PM_066B"] = b"\x7fELF" + b"payload manager 0.6.6 republished\x00PLDMGR_VER:0.6.6\x00"
BLOBS["PM_LOOSE"] = b"\x7fELF" + b"payload manager\x00PLDMGR_VER:0.6.5-beta\x00"
# our own new build (its page's APP_VERSION inside), an installer, and the two mounters
BLOBS["OURS_NEW"] = b"\x7fELF" + b"pms build var APP_VERSION=\"4.0.1\";"
# the running build ("3.99.5", stamped SHOP_BUILD - /api/health's literal inside), and a
# rebuild that kept the version number: another stamp
BLOBS["OURS_SAME"] = (b"\x7fELF" + b"pms build var APP_VERSION=\"3.99.5\"; \"version\":\"3.99.5\",\"built\":\""
                      b"Dec  1 2026 21:00:00\",")
BLOBS["OURS_RESTAMP"] = (b"\x7fELF" + b"pms build var APP_VERSION=\"3.99.5\"; \"version\":\"3.99.5\",\"built\":\""
                         b"Dec  1 2026 23:59:59\",")
BLOBS["WK_A"] = ELF64 + b"webkit autoloader installer 0.8.4"
BLOBS["KRAKEN"] = ELF64 + b"kraken mount 0.4.3"
BLOBS["PM_ELF64"] = ELF64 + b"payload manager\x00PLDMGR_VER:0.6.5\x00"
BLOBS["CAR_OLD"] = ELF64 + b"carried 0.4"
BLOBS["CAR_SAME"] = ELF64 + b"carried 0.5, built again"
BLOBS["CAR_MINE"] = ELF64 + b"carried, a build nobody has named"
# 4.0.4 (C1, C3): the WebKit autoloader installer's two builds as PAYLOAD_KNOWN names them - v0.8.4 and the release
# v0.9.1-pre-8736bec; the 13.60 PS5 journaled and noted the first under the second's tag
BLOBS["WK_084"] = ELF64 + b"webkit autoloader installer /app/0.8.4/"
BLOBS["WK_091"] = ELF64 + b"webkit autoloader installer /app/0.9.1-pre-8736bec/"
# 4.0.4: a table name with no number - PAYLOAD_KNOWN calls ViceTuner's v1.11 file "latest", its project's tag
BLOBS["VT_111"] = ELF64 + b"vicetuner GTAVI.UnlockFPS_v1.11"
# 4.0.4, the other way round: bytes the table names WITH a number - v2.4.4, nightly-2026-12-04 - and a v1.2
BLOBS["VT_244"] = ELF64 + b"vicetuner GTAVI.UnlockFPS_v2.4.4"
BLOBS["N04"] = ELF64 + b"a nightly build of 2026-12-04"
BLOBS["RV_12"] = ELF64 + b"a payload's release v1.2"
SHA = {k: hashlib.sha256(v).hexdigest() for k, v in BLOBS.items()}
# WHAT A BUILD CARRIES PACKED (4.0.0): an ELF of 132 KB - past the inflate's 32 KB window four times - as raw deflate, and
# the file its user fills in
CAR_NEW = ELF64 + b"".join(b"carried 0.5 %02x " % (i % 251) for i in range(8800))
_DEFLATE = zlib.compressobj(9, zlib.DEFLATED, -15)
CAR_PACKED = _DEFLATE.compress(CAR_NEW) + _DEFLATE.flush()
CAR_WORDS = b'{\n  "God mode": ""\n}\n'
# (4.0.1) the empty one an older build of the shop made where an earlier version of the payload read it
CAR_STOCK = b'{\n  "_1": "put it where the menu reads it",\n  "God mode": ""\n}\n'


def prelude2():
    lines = ['static const char *HEX_CAR_PACKED = "%s";' % CAR_PACKED.hex(),
             '#define SHA_CAR "%s"' % hashlib.sha256(CAR_NEW).hexdigest(), "#define CAR_SIZE %d" % len(CAR_NEW),
             "static const unsigned char CAR_WORDS[] = {%s};" % ",".join(str(b) for b in CAR_WORDS),
             'static const char CAR_STOCK[] = "%s";' % "".join("\\%03o" % b for b in CAR_STOCK),
             '#define SHA_CAR_STOCK "%s"' % hashlib.sha256(CAR_STOCK).hexdigest(), "#define CAR_STOCK_SIZE %d" % len(CAR_STOCK)]
    for k, v in BLOBS.items():
        lines.append('static const char *HEX_%s = "%s";' % (k, v.hex()))
        lines.append('#define SHA_%s "%s"' % (k, SHA[k]))
    return "\n".join(lines) + r'''
/* 4.0.0: the shared reader every package reader and the ELF gate use - server.c includes it right
   after json_str_after's prototypes, and so does this program (the 3.99.5 fallbacks are gone) */
#include <poll.h>
static const char *json_str_after(const char *p, const char *key, char *out, size_t outsz);
static const char *json_str_after_lim(const char *p, const char *end, const char *key, char *out, size_t outsz);
#include "pms_ftype.h"
/* what pm_get notes of a load: defined with the payload facts, declared right before it in server.c */
static void pl_start_note(const char *stem);
static int  pl_starting(const char *stem, int seen);
/* the console's paths, inside this test's own folder */
#define SHOP_DATA_DIR ROOTDIR "/data/pkg-mutant-shop"
#define PB_DIR        ROOTDIR "/data/pkg-mutant-shop/payloads"
#define HB_DIR        ROOTDIR "/data/pkg-mutant-shop/homebrews"
#define TAKEN_DIR     ROOTDIR "/data/pkg-mutant-shop/taken"
#define HOMEBREW_DIR  ROOTDIR "/mnt/ext1/homebrew"
#define SHOP_VERSION  "3.99.5"
/* this "build"'s stamp - /api/health's "built", which the same-build check reads */
#define SHOP_BUILD    "Dec  1 2026 21:00:00"
#define PLACE_MAX_BYTES (64LL << 20)
/* when the rest watcher last saw a wake (now_ms_local; 0 never) */
static volatile long long g_last_resume_ms;
static volatile int g_tls_state;
static int g_ks_made;
static const char *console_id(void) { return "test-console"; }
static int g_ports_open[8];
/* every port a check tried, so a test can say which ports were never touched */
static int g_probed[256], g_nprobed;
static int port_busy(int port) {
    if (g_nprobed < 256) g_probed[g_nprobed++] = port;
    for (int i = 0; i < 8; i++) if (g_ports_open[i] == port) return 1;
    return 0;
}
/* ...and every UDP port asked about: the one that is taken */
static int g_udp[64], g_nudp, g_udp_taken;
static int udp_port_taken(int port) {
    if (g_nudp < 64) g_udp[g_nudp++] = port;
    return g_udp_taken && port == g_udp_taken;
}
static char g_fake_tid[16];
int sceSystemServiceGetAppIdOfRunningBigApp(void) { return g_fake_tid[0] ? 7 : -1; }
int sceSystemServiceGetAppTitleId(int app_id, char *title_id_out) {
    (void)app_id; strcpy(title_id_out, g_fake_tid); return 0;
}
/* the replies, captured */
static char g_status[64], *g_reply;
static void send_status(int fd, const char *status, const char *ctype, const char *body) {
    (void)fd; (void)ctype;
    snprintf(g_status, sizeof(g_status), "%s", status);
    free(g_reply); g_reply = strdup(body);
}
static void send_json(int fd, const char *body) { send_status(fd, "200 OK", "application/json", body); }
/* never a real signal from a test - and a restart can be held at its kill, so a second press is
   made while the first is certainly still running */
static int g_kills;
static volatile int g_kill_stall, g_kill_entered;
static int test_kill(pid_t p, int s) {
    (void)p; (void)s;
    g_kill_entered = 1;
    while (g_kill_stall) usleep(1000);
    g_kills++;
    return 0;
}
/* the heap, made to refuse exactly one growth of a reply buffer */
static int g_realloc_n, g_realloc_fail_at;
static void *test_realloc(void *p, size_t n) {
    if (g_realloc_fail_at && ++g_realloc_n == g_realloc_fail_at) return NULL;
    return realloc(p, n);
}
/* a journal whose torn tail cannot be cut off */
static int g_ftruncate_fail;
static int test_ftruncate(int fd, off_t len) { if (g_ftruncate_fail) { errno = EIO; return -1; } return ftruncate(fd, len); }
/* 4.0.0: a console with no room for another thread */
static int g_thread_fail;
/* ...and the watches that still run (pl_anon_thread): one asks for the process list twice a second, and a test
   that counts on who asks next waits for them (watches_end) */
static void *pl_anon_thread(void *arg);
static volatile int g_watches, g_watch_stop;
static void *test_watch(void *arg) { void *r = pl_anon_thread(arg); __sync_fetch_and_sub(&g_watches, 1); return r; }
static int test_pthread_create(pthread_t *t, const pthread_attr_t *a, void *(*fn)(void *), void *arg) {
    if (g_thread_fail) return EAGAIN;
    if (fn != pl_anon_thread) return pthread_create(t, a, fn, arg);
    __sync_fetch_and_add(&g_watches, 1);
    int rc = pthread_create(t, a, test_watch, arg);
    if (rc) __sync_fetch_and_sub(&g_watches, 1);
    return rc;
}
/* 4.0.0: WHAT REACHES THE DISK, IN ORDER - every flush ("sync <path>", the path its descriptor has) and
   every rename ("name <path it gave>"), noted while g_disk_on; a disk that cannot be flushed (g_fsync_fail:
   the one whose path holds these words); and THE POWER GOING AT ONE RENAME - the one whose target ends in
   g_cut_at: before it happens (g_cut 1) or right after it (2), and nothing after that line runs. */
#include <setjmp.h>
static char g_disk[24][760], g_fsync_fail[80], g_cut_at[80];
static int g_disk_on, g_ndisk, g_cut;
static jmp_buf g_cut_jb;
static void disk_note(const char *what, const char *path) {
    if (g_disk_on && g_ndisk < 24) snprintf(g_disk[g_ndisk++], sizeof(g_disk[0]), "%s %s", what, path);
}
static int ends_in(const char *s, const char *end) {
    size_t a = strlen(s), b = strlen(end);
    return b && a >= b && !strcmp(s + a - b, end);
}
static int test_fsync(int fd) {
    char l[64], p[700];
    snprintf(l, sizeof(l), "/proc/self/fd/%d", fd);
    ssize_t n = readlink(l, p, sizeof(p) - 1);
    p[n > 0 ? n : 0] = 0;
    if (g_fsync_fail[0] && strstr(p, g_fsync_fail)) { errno = EIO; return -1; }
    disk_note("sync", p);
    return 0;
}
static int test_rename(const char *a, const char *b) {
    int cut = g_cut && ends_in(b, g_cut_at) ? g_cut : 0;
    if (cut == 1) longjmp(g_cut_jb, 1);
    int rc = rename(a, b);
    if (rc == 0) disk_note("name", b);
    if (cut) longjmp(g_cut_jb, 1);
    return rc;
}
/* where in that order: the first note of `what` whose path holds `has` (and, `end`, ends there) */
static int disk_at(const char *what, const char *part, int end) {
    for (int i = 0; i < g_ndisk; i++)
        if (!strncmp(g_disk[i], what, strlen(what)) && (end ? ends_in(g_disk[i], part) : strstr(g_disk[i], part) != NULL))
            return i;
    return -1;
}

/* ---- what the phone place, the download worker and the archive step call that is not theirs ---- */
#define UPLOAD_INCOMING_DIR SHOP_DATA_DIR "/uploads/.incoming/"
static int fs_write_path_allowed(const char *p) { return p && !strncmp(p, ROOTDIR, strlen(ROOTDIR)); }
/* "the network": url "file:<path>" is copied to dest; "err:<words>" fails with those words, as a
   transport writes them; g_dl_cancel plays a cancel arriving */
static int g_dl_cancel;
/* D2: how many downloads were made - a refusal before downloading makes none - and the local file an
   https:// release address "downloads" when set */
static int g_dl_calls;
static char g_dl_redirect[900];
static int http_download(const char *url, const char *dest, char *err, size_t errsz) {
    g_dl_calls++;
    if (g_dl_cancel) { snprintf(err, errsz, "canceled"); return -2; }
    if (!strncmp(url, "err:", 4)) { snprintf(err, errsz, "%s", url + 4); return -1; }
    const char *from = !strncmp(url, "file:", 5) ? url + 5
                     : (g_dl_redirect[0] && !strncmp(url, "https://", 8)) ? g_dl_redirect : NULL;
    if (!from) { snprintf(err, errsz, "no network in a test"); return -1; }
    FILE *in = fopen(from, "rb"), *out = fopen(dest, "wb");
    if (!in || !out) { if (in) fclose(in); if (out) fclose(out); snprintf(err, errsz, "cannot copy"); return -1; }
    char b[4096]; size_t n;
    while ((n = fread(b, 1, sizeof(b), in)) > 0) fwrite(b, 1, n, out);
    fclose(in); fclose(out);
    return 0;
}
static void dl_drop_same_stem(const char *final_path) { (void)final_path; }
static void pb_sidecar_if_absent(const char *elf_path, const char *tag) { (void)elf_path; (void)tag; }
static void rewrite_for_install(const char *in, char *out, size_t outsz) { snprintf(out, outsz, "%s", in); }
static int install_full(const char *uri, int cred_pid, char *cid_out, size_t cid_sz, int *used_pid) {
    (void)uri; (void)cred_pid; (void)cid_out; (void)cid_sz; (void)used_pid; return -1;
}
#define MAX_TITLES 4
typedef struct { char tid[16]; } title_t;
static int read_console_titles(title_t *rows, int max) { (void)rows; (void)max; return 0; }
static void tree_bytes_forget(void) {}
static void mkparents(const char *path) {
    char b[900]; snprintf(b, sizeof(b), "%s", path);
    for (char *c = b + 1; *c; c++) if (*c == '/') { *c = 0; mkdir(b, 0777); *c = '/'; }
}
/* the unpacker: an app folder <root>/<tid> with an eboot.bin, as pms_install.h leaves one */
typedef struct { int ok; char kind[8]; char tid[20]; char placed[1200]; char pkg[1200]; char why[260];
                 long long files, bytes; } arinst_t;
static const char *g_ar_eboot = "eboot-of-v1.5.4";
static int archive_install(const char *zip, const char *root, const char *want_tid, const char *data,
                           arinst_t *out, void (*prog)(long long, long long)) {
    (void)zip; (void)data;
    memset(out, 0, sizeof(*out));
    snprintf(out->placed, sizeof(out->placed), "%s/%s", root, want_tid);
    mkdir(root, 0777); mkdir(out->placed, 0777);
    char e[1300]; snprintf(e, sizeof(e), "%s/eboot.bin", out->placed);
    FILE *f = fopen(e, "wb"); if (!f) return -1; fputs(g_ar_eboot, f); fclose(f);
    snprintf(out->tid, sizeof(out->tid), "%s", want_tid);
    out->ok = 1; out->files = 1; out->bytes = (long long)strlen(g_ar_eboot);
    if (prog) prog(1, 1);
    return 0;
}
/* an app that lives in one folder, and the copy it has elsewhere: tools/test_one_copy.py runs those */
typedef struct { int copies, removed, failed; long long freed; char kept[512]; } keep_one_t;
#define KEEP_ONE_RUNS (-1)
static int title_runs(const char *tid) { (void)tid; return 0; }
static int title_keep_only(const char *tid, const char *keep, int own, keep_one_t *r) { (void)tid; (void)keep; (void)own; memset(r, 0, sizeof(*r)); return 0; }
#define OWN_APP_ROOT "/data/homebrew"
static void (*g_ar_opening)(const char *into);
static void own_copy_opening(const char *home) { (void)home; }
/* the waits of a restart, a tenth as long */
static unsigned test_sleep(unsigned s) { usleep(s * 100000); return 0; }

/* what the boot and the sweep call that this test is not about */
static int g_autostart_off;
static int autostart_disabled(void) { return g_autostart_off; }
static void autostart_wait_until_ready(void) {}
static int tile_is_registered(void) { return 1; }
static int tile_install(int f, char *d, size_t n) { (void)f; (void)d; (void)n; return 0; }
static char g_tile_log[320];
static void notifyf(const char *fmt, ...) { (void)fmt; }
static int port_open(int p) { (void)p; return 0; }
static void payload_sweep_stale(void) {}
static void uploads_sweep(void) {}
#define SMP_API_PORT 10101
typedef struct { const char *name; const char *filename; int port; int autostart; int udp;
                 const unsigned char *data; const unsigned char *end; int packed; } pb_entry_t;
static unsigned char g_blob[5][128];
static pb_entry_t PAYLOAD_BUNDLE[5];
#define PAYLOAD_BUNDLE_COUNT 5
/* 4.0.0: what a payload reads beside itself - a file its user fills in, and a folder for their own files */
typedef struct { const char *stem; const char *dest; const unsigned char *data; const unsigned char *end;
                 const char *was; } pb_beside_t;
static const pb_beside_t PAYLOAD_BESIDE[] = {
  { "carried", ROOTDIR "/data/carried/words.json", CAR_WORDS, CAR_WORDS + sizeof(CAR_WORDS), ROOTDIR "/data/carried/old/words.json" },
  { "carried", ROOTDIR "/data/carried/songs",      0,         0 },
};
#define PAYLOAD_BESIDE_COUNT ((int)(sizeof(PAYLOAD_BESIDE)/sizeof(PAYLOAD_BESIDE[0])))
/* 4.0.1: what an older build made in that earlier place - its size and sha256 */
typedef struct { const char *was; long long size; const char *sha256; } pb_was_stock_t;
static const pb_was_stock_t PAYLOAD_WAS_STOCK[] = {
  { ROOTDIR "/data/carried/old/words.json", CAR_STOCK_SIZE, SHA_CAR_STOCK },
};
#define PAYLOAD_WAS_STOCK_COUNT ((int)(sizeof(PAYLOAD_WAS_STOCK)/sizeof(PAYLOAD_WAS_STOCK[0])))
/* (defined after the facts they ask: FUNCS2_AFTER) */
static int fp_sha_now(const char *path, char *out);
static void known_version_of(const char *sha, char *out, size_t osz);
static const char *bundle_sha_of(const char *filename);
static int pb_carried_twin(const char *name);
static const struct { const char *file; const char *version; const char *sha256; } PAYLOAD_VERSIONS[] = {
  { "shadowmountplus.elf", "1.0", SHA_B_SMP }, { "ftpsrv.elf", "2.0", SHA_B_FTP },
  { "kstuff.elf", "v1.11", SHA_B_KST }, { "ps4mount.elf", "v0.6.1", SHA_B_P4M },
  { "famx.elf", "1.0", SHA_FX_A10 }, { "carried.elf", "0.5", SHA_CAR },
};
#define PAYLOAD_VERSIONS_COUNT ((int)(sizeof(PAYLOAD_VERSIONS)/sizeof(PAYLOAD_VERSIONS[0])))
/* 4.0.0 (CONTRACT D2): every row names the project that published those bytes, as
   tools/sync_payload_bins.py writes them; and the families, one row per project of a shared stem */
#define D2_LITE "EchoStretch/kstuff-lite"
#define D2_NG   "EchoStretch/kstuff-ng"
#define D2_FXA  "proj/famx-a"
#define D2_FXB  "proj/famx-b"
static const struct { const char *stem; const char *sha256; const char *version; const char *from; } PAYLOAD_KNOWN[] = {
  { "shadowmountplus", SHA_OLD_SMP, "0.9", "x/shadowmountplus" }, { "shadowmountplus", SHA_NEW_SMP, "1.1", "x/shadowmountplus" },
  { "ps4mount", SHA_OLD_P4M, "v0.5.1", "" },
  { "kstuff", SHA_KS_LITE110, "v1.10", D2_LITE }, { "kstuff", SHA_KS_NG100, "v1.00", D2_NG },
  { "kstuff", SHA_KS_OLDLITE, "v1.00", D2_LITE }, { "kstuff", SHA_KS_P103, "v1.03", D2_NG },
  { "onionhen", SHA_HEN_P, "v0.9.0", "x/onionhen" }, { "ps4mount", SHA_P4M_KS, "v0.9", "x/ps4mount" },
  { "famx", SHA_FX_A09, "0.9", D2_FXA }, { "famx", SHA_FX_B30, "0.5", D2_FXB },
  /* 4.0.4 (C1): the installer's two builds, as known-versions.json names them */
  { "webkit-autoloader-installer", SHA_WK_084, "v0.8.4", "itsPLK/ps5-webkit-autoloader" },
  { "webkit-autoloader-installer", SHA_WK_091, "v0.9.1-pre-8736bec", "itsPLK/ps5-webkit-autoloader" },
  { "carried", SHA_CAR_OLD, "0.4", "" },
  /* 4.0.4: a name with no number in it, as the shipped table has for ViceTuner's v1.11 file */
  { "gtavi.unlockfps", SHA_VT_111, "latest", "HSgod/ViceTuner" },
  /* 4.0.4: names with a number, which a claim with none gives way to - as the shipped table names ViceTuner's
     v2.4.4 and OnionHEN's nightly of 2026-12-04 - and a v1.2 that an older claim gives way to as ever */
  { "gtavi.unlockfps", SHA_VT_244, "v2.4.4", "HSgod/ViceTuner" },
  { "nightlyx", SHA_N04, "nightly-2026-12-04", "x/nightlyx" },
  { "rvx", SHA_RV_12, "v1.2", "" },
};
#define PAYLOAD_KNOWN_COUNT ((int)(sizeof(PAYLOAD_KNOWN)/sizeof(PAYLOAD_KNOWN[0])))
static const struct { const char *stem; const char *from; const char *marker; } PAYLOAD_PROJECTS[] = {
  { "kstuff", D2_LITE, "Kstuff Lite" }, { "kstuff", D2_NG, "Welcome To Kstuff NG" },
  { "famx", D2_FXA, "FAMX-A-BANNER" }, { "famx", D2_FXB, "FAMX-B-BANNER" },
};
#define PAYLOAD_PROJECTS_COUNT ((int)(sizeof(PAYLOAD_PROJECTS)/sizeof(PAYLOAD_PROJECTS[0])))
/* the projects another one took the place of: none, until d2_retired names kstuff-lite - so every other check here is
   about two projects that stand beside each other */
static struct { const char *stem; const char *from; } PAYLOAD_RETIRED[] = { { "", "" } };
#define PAYLOAD_RETIRED_COUNT 1
/* the request header the accept loop hands handle_post (g_post_req): a GET never has one */
static const char *g_post_req;
#define REQ_MARKED   "POST /api/payloads/x HTTP/1.1\r\nHost: 127.0.0.1:8710\r\nX-PMS-Request: 1\r\n\r\n"
#define REQ_UNMARKED "POST /api/payloads/x HTTP/1.1\r\nHost: 127.0.0.1:8710\r\n\r\n"
#define REQ_MARK0    "POST /api/payloads/x HTTP/1.1\r\nHost: 127.0.0.1:8710\r\nX-PMS-Request: 0\r\n\r\n"
static const struct { const char *stem; const char *proc; unsigned char jailbreak, helper, game_guard; char on_update; } PAYLOAD_POLICY[] = {
  { "ftpsrv", "", 0, 0, 0, 'r' }, { "kstuff", "", 1, 0, 0, 's' }, { "ps4mount", "", 0, 0, 1, 'r' },
  { "shadowmountplus", "", 0, 0, 1, 'r' }, { "xpsemu-helper", "helper", 0, 1, 0, 's' },
  { "jbtest", "", 1, 0, 0, 'r' },
  /* 4.0.0 (D6): an installer that runs once, a jailbreak-layer row that says so (never honoured),
     Payload Manager's own word, and the mounter that conflicts with ShadowMountPlus */
  { "wkinst", "", 0, 0, 0, 'o' }, { "jbonce", "", 1, 0, 0, 'o' }, { "pldmgr", "", 0, 0, 0, 'u' },
  { "kraken-mount", "", 0, 0, 1, 'r' },
  /* ...and three whose programs name no process of their own (a fourth, owntest, is the user's own: no row) */
  { "leotest", "", 0, 0, 0, 's' }, { "lpztest", "", 0, 0, 0, 'm' }, { "dbgtest", "", 1, 0, 0, 's' },
  /* ...and a homebrew enabler whose process the catalogue names */
  { "byepervisor", "bye_daemon", 1, 0, 0, 's' },
  /* ...and PS Patch System, whose part that stays is another file's process */
  { "patch-bundle-loader-prospero", "patch-server", 1, 0, 1, 's' },
};
#define PAYLOAD_POLICY_COUNT ((int)(sizeof(PAYLOAD_POLICY)/sizeof(PAYLOAD_POLICY[0])))
/* the PS5's PAYLOAD_PORTS: OmniPad's dashboard, and a row naming 9045, which the console refuses -
   and (4.0.0, E1/E7.7) the probe each row is asked with: Kraken Mount's port proven by one HTTP read.
   Kraken's port is this test's own HTTP service, set when it starts (0 until then: no row). */
static struct { const char *stem; int port; const char *probe; } PAYLOAD_PORTS[] = {
  { "omnipad", 8095, "" }, { "injtest", 9045, "" }, { "kraken-mount", 0, "http" },
  /* 4.0.0: a debugger that lives inside a process of the system's, known by its UDP port alone */
  { "dbgtest", 1010, "udp" },
};
#define PAYLOAD_PORTS_COUNT ((int)(sizeof(PAYLOAD_PORTS)/sizeof(PAYLOAD_PORTS[0])))
#define PAYLOAD_PORTS_PROBE 1

/* ---- 4.0.0: the generated tables, in the shapes server.c reads ---- */
/* E7.8: an entry with `installs` may be placed up to 160 MiB */
static const struct { const char *stem; } PAYLOAD_INSTALLERS[] = { { "wkinst" } };
#define PAYLOAD_INSTALLERS_COUNT ((int)(sizeof(PAYLOAD_INSTALLERS)/sizeof(PAYLOAD_INSTALLERS[0])))
/* E7.7: two payloads that never run together (read both ways round) */
static const struct { const char *stem; const char *other; } PAYLOAD_CONFLICTS[] = {
  { "kraken-mount", "shadowmountplus" }, { "hyperhen", "onionhen" },
};
#define PAYLOAD_CONFLICTS_COUNT ((int)(sizeof(PAYLOAD_CONFLICTS)/sizeof(PAYLOAD_CONFLICTS[0])))
/* E7.9: a file whose first line is the installed version */
/* a FIFO cannot be made on the Windows drive this test's root lives on - its path is in
   WSL's own /tmp, named by the test when it makes it */
static char g_vfile_fifo[128] = "/tmp/pms-vfile-fifo-none";
static const struct { const char *stem; const char *path; } PAYLOAD_VERSION_FILES[] = {
  { "wkinst", ROOTDIR "/data/wkinst/version.txt" }, { "gone", ROOTDIR "/data/gone/version.txt" },
  /* a first line too long to be whole, one that ends the file at 64 bytes, a binary one,
     and a FIFO at the path */
  { "longv", ROOTDIR "/data/longv/version.txt" }, { "eofv", ROOTDIR "/data/eofv/version.txt" },
  { "binv", ROOTDIR "/data/binv/version.txt" }, { "fifov", g_vfile_fifo },
};
#define PAYLOAD_VERSION_FILES_COUNT ((int)(sizeof(PAYLOAD_VERSION_FILES)/sizeof(PAYLOAD_VERSION_FILES[0])))
/* the console's own facts a hand-over and a deferred action read, as a test sets them */
static int g_spawn_live, g_uploads, g_moving, g_power_working = 1;
static int move_active(void) { return g_moving; }
static int spawn_lane_live(void) { return g_spawn_live; }
static int uploads_in_flight(void) { return g_uploads; }
static int pl_power_working(void) { return g_power_working; }
/* elfldr: this test's own listener (a port of 1 refuses) */
static int g_elfldr_port = 1;
#define ELFLDR_PORT g_elfldr_port
/* B3 (F6): the download's image check - program 5x and tools/test_fs_write_c.py run the real one; here it is
   asked, recorded, and refuses when a test says so, removing the part as the real one does */
static int g_img_refuse, g_img_asked;
static char g_img_to[900], g_img_part[900];
static int dl_fetch_image_refused(const char *part, const char *to, char *fmt, size_t fsz, int *gone) {
    g_img_asked++;
    snprintf(g_img_to, sizeof(g_img_to), "%s", to ? to : "");
    snprintf(g_img_part, sizeof(g_img_part), "%s", part ? part : "");
    if (gone) *gone = 0;
    if (!g_img_refuse) return 0;
    snprintf(fmt, fsz, ".ffpfsc");
    int rm = unlink(part) == 0;
    if (gone) *gone = rm;
    return 1;
}
/* a plain loopback GET, as the console's http_get_ip_to makes one (the body, malloc'd) */
static char *http_get_ip_to(const char *ip, int port, const char *path, long *out_len, int rcv_s) {
    (void)ip; (void)rcv_s;
    if (on_loop()) g_loop_asks++;
    int s = connect_local(port, 2000, 2000);
    if (s < 0) return NULL;
    char rq[600];
    int n = snprintf(rq, sizeof(rq), "GET %s HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n", path);
    write_all(s, rq, (size_t)n);
    size_t cap = 1 << 16, len = 0;
    char *b = (char *)malloc(cap);
    ssize_t r;
    while (b && (r = read(s, b + len, cap - 1 - len)) > 0) { len += (size_t)r; if (len >= cap - 1) break; }
    close(s);
    if (!b) return NULL;
    b[len] = 0;
    char *body = strstr(b, "\r\n\r\n");
    if (!body) { free(b); return NULL; }
    body += 4;
    size_t bl = len - (size_t)(body - b);
    memmove(b, body, bl + 1);
    if (out_len) *out_len = (long)bl;
    return b;
}
/* 4.0.0 (E7.12): the data-pack lane places a pack through the console's own planner and zip reader -
   pms_zplan.h over pms_zip.h and pms_inflate.h, as server.c includes them - with "/" moved into this test's
   folder (ZP_FS_ROOT), as tools/archive_harness.c moves it. The rest of the archive lane stays stubbed. */
#define ZP_FS_ROOT ROOTDIR
#include "pms_inflate.h"
#include "pms_zip.h"
#include "pms_zplan.h"
'''


DRIVER2 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }

static size_t unhex(const char *h, unsigned char *out) {
    size_t n = 0;
    for (; h[0] && h[1]; h += 2) { unsigned v; sscanf(h, "%2x", &v); out[n++] = (unsigned char)v; }
    return n;
}
static void put_hex(const char *path, const char *hex) {
    unsigned char b[256]; size_t n = unhex(hex, b);
    FILE *f = fopen(path, "wb"); fwrite(b, 1, n, f); fclose(f);
}
static void put(const char *path, const char *body) {
    FILE *f = fopen(path, "wb"); if (!f) { printf("cannot write %s\n", path); return; }
    fputs(body, f); fclose(f);
}
static void readf(const char *p, char *out, size_t sz) {
    out[0] = 0; FILE *f = fopen(p, "rb"); if (!f) return;
    size_t r = fread(out, 1, sz - 1, f); out[r] = 0; fclose(f);
}
static int exists(const char *p) { struct stat st; return stat(p, &st) == 0; }
static void mkdirs(const char *p) {
    char b[900]; snprintf(b, sizeof(b), "%s", p);
    for (char *c = b + 1; *c; c++) if (*c == '/') { *c = 0; mkdir(b, 0777); *c = '/'; }
    mkdir(b, 0777);
}
static void rmtree(const char *p) {
    char cmd[1000]; snprintf(cmd, sizeof(cmd), "rm -rf '%s'", p); if (system(cmd)) {}
}
static void age(const char *p, long long when) { struct utimbuf u; u.actime = u.modtime = (time_t)when; utime(p, &u); }
static void dump(const char *name, const char *doc) {
    char p[900]; snprintf(p, sizeof(p), "%s/doc-%s.json", ROOTDIR, name);
    FILE *f = fopen(p, "wb"); if (f) { fputs(doc ? doc : "", f); fclose(f); }
}
static int wait_idle(int ms) {
    for (int i = 0; i < ms / 20; i++) { if (fp_pending() == 0) return 1; usleep(20000); }
    return fp_pending() == 0;
}
static void slot(const char *name, const char *file, const char *hex) {
    char d[900], m[900], f[900], body[300];
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local/%s", ROOTDIR, name); mkdirs(d);
    snprintf(body, sizeof(body), "{\"schema\": 2, \"kind\": \"local\", \"filename\": \"%s\"}", file);
    snprintf(m, sizeof(m), "%s/meta.json", d); put(m, body);
    snprintf(f, sizeof(f), "%s/%s", d, file); put_hex(f, hex);
}
static void slot_path(const char *name, const char *file, char *out, size_t osz) {
    snprintf(out, osz, "%s/data/pldmgr/payloads/local/%s/%s", ROOTDIR, name, file);
}
/* D2: the file holds exactly these bytes */
static int file_is(const char *path, const char *hex) {
    unsigned char b[256], f[300];
    size_t n = unhex(hex, b);
    FILE *fp = fopen(path, "rb");
    if (!fp) return 0;
    size_t r = fread(f, 1, sizeof(f), fp);
    fclose(fp);
    return r == n && !memcmp(b, f, n);
}

/* ---- a Payload Manager in a thread: lists, kills and starts fake processes ---- */
static pthread_mutex_t g_fk = PTHREAD_MUTEX_INITIALIZER;
static struct { char name[64]; int pid; } g_proc[96];
static int g_nproc, g_nextpid = 500, g_loads;
static char g_lastload[700];
/* D2: a slot that changes between the boot keep's decision and its stage - the next process list
   asked for (the stage asks one, before it takes the staging lock) puts these bytes in that file */
static char g_swap_path[900], g_swap_hex[300];
static volatile int g_swapped;
/* 4.0.0 (D4): what Payload Manager says of itself, and what a hand-over asked of it */
static char g_pm_running[24] = "0.6.3", g_pm_pending[24] = "", g_pm_auto_state[24] = "disabled";
static volatile int g_pm_lp_asks, g_pm_auto_asks, g_pm_auto_hdr, g_pm_aborts, g_pm_slow_ms;
/* a NEW instance's autoload, as Payload Manager starts it (main.c, src_autoload.c): it says
   "disabled" - its initial state - for this many /autoload_status answers (its HTTP service is up, its
   repository refresh runs), then g_pm_auto_next; its /get_config (the same config file the old instance
   read); a /list_payloads without `self` (a build before it), every request slowed, and /get_config asks */
static volatile int g_pm_disabled_for, g_pm_noself, g_pm_slow_all_ms, g_pm_cfg_asks;
/* a /get_config asked and never answered: the connection closed with no reply */
static volatile int g_pm_cfg_silent;
/* 4.0.0: /list_payloads answered only once the test lets go of it (or after 20 s, so a route that waits for
   it ends the test red and not never); and a load Payload Manager does not take - no answer, nothing started */
static volatile int g_pm_hold, g_pm_noload;
/* 4.0.0: ...and one it takes whose process is in no list yet: the real one answers when the loader has the
   bytes, and the process is made after that */
static volatile int g_pm_unlisted;
/* ...and one whose program gives its process no name of its own */
static volatile int g_pm_anon;
static char g_pm_auto_next[24] = "waiting";
static char g_pm_cfg[600] = "{\"AUTOLOAD_ENABLED\":true,\"AUTOLOAD_LIST\":\"!3000,local/nanodns,local/smp-copy,local/pldmgr\","
                            "\"LAST_REPOSITORY_UPDATE\":0,\"AUTO_BROWSER_OPEN\":false,\"AUTOLOAD_DELAY\":3}";
static void proc_add(const char *n, int pid) {
    pthread_mutex_lock(&g_fk);
    snprintf(g_proc[g_nproc].name, 64, "%s", n); g_proc[g_nproc++].pid = pid;
    pthread_mutex_unlock(&g_fk);
}
/* nothing runs, and nothing this shop has just started is on its way either */
static void starts_forget(void) {
    pthread_mutex_lock(&g_pl_starts_lock); memset(g_pl_starts, 0, sizeof(g_pl_starts)); pthread_mutex_unlock(&g_pl_starts_lock);
}
static void proc_clear(void) { pthread_mutex_lock(&g_fk); g_nproc = 0; pthread_mutex_unlock(&g_fk); starts_forget(); }
static void *pm_thread(void *arg) {
    int ls = *(int *)arg;
    for (;;) {
        int c = accept(ls, NULL, NULL);
        if (c < 0) continue;
        char req[4096]; size_t got = 0;
        for (;;) {
            ssize_t r = read(c, req + got, sizeof(req) - 1 - got);
            if (r <= 0) break;
            got += (size_t)r; req[got] = 0;
            if (strstr(req, "\r\n\r\n")) break;
        }
        req[got] = 0;
        char body[12288]; body[0] = 0;
        int drop = 0;
        char *sp = strchr(req, ' ');
        char path[1200] = {0};
        if (sp) { char *e = strchr(sp + 1, ' '); if (e) snprintf(path, sizeof(path), "%.*s", (int)(e - sp - 1), sp + 1); }
        if (!strncmp(path, "/list_payloads", 14) && g_pm_slow_ms) usleep((useconds_t)g_pm_slow_ms * 1000);
        for (int h = 0; g_pm_hold && !strncmp(path, "/list_payloads", 14) && h < 2000; h++) usleep(10000);
        if (g_pm_slow_all_ms) usleep((useconds_t)g_pm_slow_all_ms * 1000);
        if (!strncmp(path, "/processes_list", 15) && g_swap_path[0]) {
            put_hex(g_swap_path, g_swap_hex);
            g_swap_path[0] = 0;
            g_swapped++;
        }
        pthread_mutex_lock(&g_fk);
        if (!strncmp(path, "/processes_list", 15)) {
            size_t n = (size_t)snprintf(body, sizeof(body), "{\"processes\":[");
            for (int i = 0; i < g_nproc; i++)
                n += (size_t)snprintf(body + n, sizeof(body) - n, "%s{\"pid\":%d,\"name\":\"%s\"}",
                                      i ? "," : "", g_proc[i].pid, g_proc[i].name);
            snprintf(body + n, sizeof(body) - n, "]}");
        } else if (!strncmp(path, "/process_kill?pid=", 18)) {
            int pid = atoi(path + 18);
            for (int i = 0; i < g_nproc; i++)
                if (g_proc[i].pid == pid) { g_proc[i] = g_proc[--g_nproc]; break; }
            snprintf(body, sizeof(body), "{\"ok\":true,\"message\":\"Killed\"}");
        } else if (!strncmp(path, "/loadpayload:", 13) && g_pm_noload) {
            drop = 1;
        } else if (!strncmp(path, "/loadpayload:", 13)) {
            snprintf(g_lastload, sizeof(g_lastload), "%s", path + 13);
            g_loads++;
            const char *b = strrchr(path, '/');
            if (g_nproc < 32 && !g_pm_unlisted) { snprintf(g_proc[g_nproc].name, 64, "%s", g_pm_anon ? "payload.elf" : b ? b + 1 : path); g_proc[g_nproc++].pid = g_nextpid++; }
            snprintf(body, sizeof(body), "OK");
        } else if (!strncmp(path, "/list_payloads", 14)) {
            /* 4.0.0 (D4.3): its own `self` - which version runs, and which waits in its folder */
            g_pm_lp_asks++;
            if (g_pm_noself)
                snprintf(body, sizeof(body), "{\n  \"items\": [],\n  \"payloads\": []\n}");
            else
                snprintf(body, sizeof(body), "{\n  \"self\":{\"id\":\"pldmgr\",\"running_version\":\"%s\",\"pending_version\":\"%s\"},\n"
                                             "  \"items\": [],\n  \"payloads\": []\n}", g_pm_running, g_pm_pending);
        } else if (!strncmp(path, "/version", 8)) {
            snprintf(body, sizeof(body), "%s", g_pm_running);
        } else if (!strncmp(path, "/get_config", 11)) {
            g_pm_cfg_asks++;
            drop = g_pm_cfg_silent;
            snprintf(body, sizeof(body), "%s", g_pm_cfg);
        } else if (!strncmp(path, "/autoload_status", 16)) {
            /* D4.4: polled WITHOUT the request header (with it, Payload Manager skips its wait) */
            if (strstr(req, "X-PLDMGR-Request")) g_pm_auto_hdr++;
            g_pm_auto_asks++;
            if (g_pm_disabled_for > 0 && --g_pm_disabled_for == 0)
                snprintf(g_pm_auto_state, sizeof(g_pm_auto_state), "%s", g_pm_auto_next);
            snprintf(body, sizeof(body), "{\"remaining\":3,\"state\":\"%s\",\"list\":\"\"}",
                     g_pm_disabled_for > 0 ? "disabled" : g_pm_auto_state);
        } else if (!strncmp(path, "/abort", 6)) {
            if (!strncmp(req, "POST ", 5) && strstr(req, "\r\nX-PLDMGR-Request: 1\r\n")) {
                g_pm_aborts++;
                snprintf(g_pm_auto_state, sizeof(g_pm_auto_state), "aborted");
            }
            snprintf(body, sizeof(body), "{\"ok\":true}");
        } else {
            snprintf(body, sizeof(body), "OK");
        }
        pthread_mutex_unlock(&g_fk);
        if (drop) { close(c); continue; }
        char hdr[200];
        int hn = snprintf(hdr, sizeof(hdr), "HTTP/1.0 200 OK\r\nContent-Length: %zu\r\n\r\n", strlen(body));
        write_all(c, hdr, (size_t)hn);
        write_all(c, body, strlen(body));
        close(c);
    }
    return NULL;
}
static void pm_flush(void) { char *b = malloc(PM_LIST_MAX); pm_list_get_ex(b, PM_LIST_MAX, 1); free(b); }
static void proc_del(int pid) {
    pthread_mutex_lock(&g_fk);
    for (int i = 0; i < g_nproc; i++) if (g_proc[i].pid == pid) { g_proc[i] = g_proc[--g_nproc]; break; }
    pthread_mutex_unlock(&g_fk);
}
static int proc_there(int pid) {
    int hit = 0;
    pthread_mutex_lock(&g_fk);
    for (int i = 0; i < g_nproc; i++) if (g_proc[i].pid == pid) hit = 1;
    pthread_mutex_unlock(&g_fk);
    return hit;
}
/* a process with no name of its own that is listed `ms` from now, whatever this program is waiting for by then */
typedef struct { int pid, ms; } later_t;
static void *later_thread(void *arg) {
    later_t l = *(later_t *)arg;
    free(arg);
    usleep((useconds_t)l.ms * 1000);
    proc_add("payload.elf", l.pid);
    return NULL;
}
static pthread_t proc_later(int pid, int ms) {
    pthread_t th;
    later_t *l = (later_t *)malloc(sizeof(*l));
    l->pid = pid; l->ms = ms;
    pthread_create(&th, NULL, later_thread, l);
    return th;
}
/* no start is watched any more */
static void watches_end(void) {
    g_watch_stop = 1;
    for (int i = 0; i < 400 && g_watches > 0; i++) usleep(10000);
    g_watch_stop = 0;
}
/* a shop that has just started: it knows no process of any start but what the records say */
static void anon_forget(void) {
    watches_end();                                               /* (a shop that has just started watches nothing) */
    pthread_mutex_lock(&g_pl_anon_lock);
    memset(g_pl_anon, 0, sizeof(g_pl_anon)); memset(g_pl_before, 0, sizeof(g_pl_before)); g_pl_anon_read = 0;
    pthread_mutex_unlock(&g_pl_anon_lock);
}
/* the process this shop knows for a stem */
static int anon_of(const char *stem) {
    pthread_mutex_lock(&g_pl_anon_lock);
    int k = pl_anon_row_locked(stem), pid = k >= 0 ? g_pl_anon[k].pid : 0;
    pthread_mutex_unlock(&g_pl_anon_lock);
    return pid;
}
/* the process the watch found for a start, once its record says so too - within `ms` (0 none) */
static int anon_wait(const char *stem, int ms) {
    pms_ran r;
    for (int i = 0; i < ms / 20; i++) {
        int pid = anon_of(stem);
        if (pid && pl_ran_read(stem, &r) && r.pid == pid) return pid;
        usleep(20000);
    }
    return anon_of(stem);
}

static const char *route(void (*fn)(int, const char *), const char *raw) {
    g_status[0] = 0; free(g_reply); g_reply = NULL;
    fn(1, raw);
    return g_reply ? g_reply : "";
}
static int has(const char *hay, const char *needle) { return hay && needle && strstr(hay, needle) != NULL; }
/* is it running, by both lists of the reply: live (its file) and live_x (its stem and pid)? */
static int runs(const char *doc, const char *stem) {
    char f[96], x[96];
    const char *l = doc ? strstr(doc, "\"live\":[") : NULL, *e = l ? strchr(l, ']') : NULL, *h;
    snprintf(f, sizeof(f), "\"%s.elf\"", stem);
    snprintf(x, sizeof(x), "{\"n\":\"%s\",\"pid\":", stem);
    h = l ? strstr(l, f) : NULL;
    return h && e && h < e && has(doc, x);
}
/* one entry of a reply: from `key` to the end of its object, does it hold `needle`? */
static int entry_has(const char *doc, const char *key, const char *needle) {
    const char *a = doc ? strstr(doc, key) : NULL;
    if (!a) return 0;
    const char *e = strchr(a, '}');
    const char *n = strstr(a, needle);
    return n && e && n < e;
}
/* the download worker's moment between naming the file and staging it: the file is changed there */
static void corrupt_on_delivered(const char *line) {
    if (strncmp(line, "fetch: delivered ", 17)) return;
    FILE *f = fopen(line + 17, "wb");
    if (f) { fputs("\x7f" "ELF something else entirely", f); fclose(f); }
}
static int job_step_is(const char *k, const char *state) {
    int hit = 0;
    pthread_mutex_lock(&g_job_mtx);
    for (int i = 0; i < g_job.nsteps; i++)
        if (!strcmp(g_job.steps[i].k, k) && !strcmp(g_job.steps[i].state, state)) hit = 1;
    pthread_mutex_unlock(&g_job_mtx);
    return hit;
}
/* A REASON CODE IS NOT A SENTENCE: "game-running", "busy", "no-process" - lower case and dashes,
   one word. The page hides such a msg, so a step that carries one says nothing at all. */
static int bare_code(const char *s) {
    if (!s || !s[0]) return 0;
    for (const char *c = s; *c; c++)
        if (!((*c >= 'a' && *c <= 'z') || (*c >= '0' && *c <= '9') || *c == '-')) return 0;
    return 1;
}
/* A1's two signatures out of one reply ("" when the reply has none) */
static void sig_pair(const char *doc, char sig[20], char usig[20]) {
    const char *a = doc ? strstr(doc, "\"sig\":\"") : NULL, *b = doc ? strstr(doc, "\"usig\":\"") : NULL;
    sig[0] = usig[0] = 0;
    if (a) snprintf(sig, 20, "%.16s", a + 7);
    if (b && b[8] != '"') snprintf(usig, 20, "%.16s", b + 8);
}

/* ================= ONE PROJECT PER SLOT (4.0.0, CONTRACT D2) =================
   kstuff-lite and Kstuff-NG share the stem kstuff and Payload Manager's one kstuff slot. No writer
   of that slot - the console's own download, the Run lane, place, the load guard, the boot keep,
   apply - puts one project's bytes over the other's, or over bytes nobody can name; replace_other=1
   does it only on a POST carrying X-PMS-Request: 1. Our own folder follows what was delivered. */
static void d2_step(const char *k, char *state, char *msg) {
    state[0] = msg[0] = 0;
    pthread_mutex_lock(&g_job_mtx);
    for (int i = 0; i < g_job.nsteps; i++)
        if (!strcmp(g_job.steps[i].k, k)) { strcpy(state, g_job.steps[i].state); strcpy(msg, g_job.steps[i].msg); }
    pthread_mutex_unlock(&g_job_mtx);
}
static void d2_job(int id, const char *url, const char *tag) {
    pthread_mutex_lock(&g_job_mtx);
    memset(&g_job, 0, sizeof(g_job));
    g_job.id = id; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1;
    snprintf(g_job.url, sizeof(g_job.url), "%s", url);
    snprintf(g_job.path, sizeof(g_job.path), "%s/kstuff.elf.part", PB_DIR);
    snprintf(g_job.final, sizeof(g_job.final), "%s/kstuff.elf", PB_DIR);
    snprintf(g_job.tag, sizeof(g_job.tag), "%s", tag);
    snprintf(g_job.pm_file, sizeof(g_job.pm_file), "kstuff.elf");
    snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
    snprintf(g_job.item, sizeof(g_job.item), "kstuff");
    snprintf(g_job.name, sizeof(g_job.name), "kstuff.elf");
    pthread_mutex_unlock(&g_job_mtx);
}
#define D2_SAID_OTHER "kstuff-ng is in Payload Manager's kstuff slot - kstuff-lite was not put there."
#define D2_SAID_UNPROVEN "This console's kstuff slot holds a copy this app cannot name - send the one you want from its tile."
/* the log is bounded and full by now: emptied before a check reads it */
static void log_reset(void) { pthread_mutex_lock(&g_log_lock); g_log[0] = 0; pthread_mutex_unlock(&g_log_lock); }
/* a sparse family file of `size` bytes: an ELF's magic first and `marker` as its very last bytes */
static int mk_sparse(const char *path, long long size, const char *marker) {
    int fd = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) return 0;
    size_t ml = strlen(marker);
    int good = write(fd, "\x7f" "ELF", 4) == 4 &&
               pwrite(fd, marker, ml, (off_t)(size - (long long)ml)) == (ssize_t)ml;
    close(fd);
    struct stat st;
    return good && stat(path, &st) == 0 && (long long)st.st_size == size;
}
/* ================= A RETIRED PROJECT (4.0.0): kstuff-lite's place is Kstuff-NG's =================
   PAYLOAD_RETIRED names it for the time of this: the successor goes over its copy with nothing asked - by a Run, by
   the console's own download, at the boot for this app's own folder - never ranked by the numbers (v1.10 against v1.00)
   and never the other way round. And what is loaded once in one boot. */
static void d2_retired(void) {
    char p[900], sp[900], pb[900], al[900], ran[900], out[900], rq[1600], ps[72], word[24], tag[160], why2[40], msg[300];
    const char *why = "", *r;
    int staged = 0, rc;
    unsigned char ngb[256];
    pb_entry_t e;
    PAYLOAD_RETIRED[0].stem = "kstuff"; PAYLOAD_RETIRED[0].from = D2_LITE;
    snprintf(pb, sizeof(pb), "%s/kstuff.elf", PB_DIR);
    snprintf(al, sizeof(al), "%s/data/pldmgr/autoload.txt", ROOTDIR); unlink(al);
    slot_path("kstuff", "kstuff.elf", sp, sizeof(sp));
#define RAN_GONE() do { snprintf(p, sizeof(p), "%s/kstuff", PL_RAN_DIR); unlink(p); } while (0)
    RAN_GONE(); proc_clear(); pm_flush();

    /* a Run: staged over the older project's higher number, and started */
    slot("kstuff", "kstuff.elf", HEX_KS_LITE110);
    put_hex(pb, HEX_KS_NG100);
    g_lastload[0] = 0; staged = 0;
    rc = pl_load_guarded(pb, "kstuff.elf", ran, sizeof(ran), &staged, &why);
    ok(rc == 0 && staged && file_is(sp, HEX_KS_NG100) && strstr(g_lastload, "local/kstuff/kstuff.elf"),
       "retired: a Run puts Kstuff-NG v1.00 over kstuff-lite v1.10 and starts it - the numbers are never compared");
    /* ...while two copies of the retired one are ranked as any two of one project are */
    slot("kstuff", "kstuff.elf", HEX_KS_LITE110);
    put_hex(pb, HEX_KS_OLDLITE);
    RAN_GONE(); g_lastload[0] = 0; staged = 1;
    rc = pl_load_guarded(pb, "kstuff.elf", ran, sizeof(ran), &staged, &why);
    ok(rc == 0 && !staged && !strcmp(why, "slot-newer") && file_is(sp, HEX_KS_LITE110),
       "retired: ...two copies of kstuff-lite are ranked by their numbers as ever");
    RAN_GONE(); put_hex(pb, HEX_KS_NG100);
    /* the stager every other writer goes through, the same */
    slot("kstuff", "kstuff.elf", HEX_KS_LITE112);
    rc = pb_stage_for_pldmgr("kstuff.elf", out, sizeof(out));
    ok(rc == 0 && file_is(sp, HEX_KS_NG100), "retired: ...and so does the stager, with no replace_other");
    /* the console's own download: not refused before it starts */
    slot("kstuff", "kstuff.elf", HEX_KS_LITE110);
    d2_job(71, "https://github.com/EchoStretch/kstuff-ng/releases/download/v1.03/kstuff.elf", "v1.03");
    int ref = pl_fetch_family_refused(why2, sizeof(why2), msg, sizeof(msg));
    pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    ok(!ref, "retired: ...and its download is not refused before it starts");
    /* never the other way round, nor over a copy nobody can name */
    slot("kstuff", "kstuff.elf", HEX_KS_NG100);
    put_hex(pb, HEX_KS_LITE112);
    rc = pb_stage_for_pldmgr("kstuff.elf", out, sizeof(out));
    int back = rc == PB_ERR_OTHER_PROJECT && file_is(sp, HEX_KS_NG100);
    slot("kstuff", "kstuff.elf", HEX_KS_UNP);
    put_hex(pb, HEX_KS_NG100);
    rc = pb_stage_for_pldmgr("kstuff.elf", out, sizeof(out));
    ok(back && rc == PB_ERR_UNPROVEN && file_is(sp, HEX_KS_UNP),
       "retired: kstuff-lite never goes over Kstuff-NG, and neither over a copy nobody can name");
    slot("famx", "famx.elf", HEX_FX_B30);
    snprintf(p, sizeof(p), "%s/famx.elf", PB_DIR); put_hex(p, HEX_FX_A20);
    rc = pb_stage_for_pldmgr("famx.elf", out, sizeof(out));
    unlink(p);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/famx", ROOTDIR); rmtree(p);
    ok(rc == PB_ERR_OTHER_PROJECT, "retired: ...and two projects that both stand are two as ever");

    /* the boot: this build carries Kstuff-NG, and every 3.99.5 shop left kstuff-lite in the folder */
    memset(&e, 0, sizeof(e));
    e.name = "kstuff"; e.filename = "kstuff.elf"; e.data = ngb; e.end = ngb + unhex(HEX_KS_NG100, ngb);
    slot("kstuff", "kstuff.elf", HEX_KS_LITE110);
    put_hex(pb, HEX_KS_LITE112);
    snprintf(p, sizeof(p), "%s/.kstuff.ver", PB_DIR); put(p, "v1.12\n" SHA_KS_LITE112 "\nby=bundle");
    pb_keep_row(&e, 1, ps, word, sizeof(word), tag, sizeof(tag));
    int one = !strcmp(word, "shipped") && file_is(pb, HEX_KS_NG100) && file_is(sp, HEX_KS_LITE110);
    put_hex(pb, HEX_KS_LITE112); put(p, "v1.12\n" SHA_KS_LITE112 "\nby=pc");
    pb_keep_row(&e, 1, ps, word, sizeof(word), tag, sizeof(tag));
    ok(one && !strcmp(word, "shipped") && file_is(pb, HEX_KS_NG100) && file_is(sp, HEX_KS_LITE110),
       "retired: the boot puts the Kstuff-NG it carries in place of kstuff-lite in this app's own folder, whoever wrote that - and "
       "leaves Payload Manager's slot as it is");
    put_hex(pb, HEX_KS_NG101); put(p, "v2.00\n" SHA_KS_NG101 "\nby=pc");       /* (this table calls its own kstuff.elf v1.11) */
    slot("kstuff", "kstuff.elf", HEX_KS_LITE110);
    pb_keep_row(&e, 1, ps, word, sizeof(word), tag, sizeof(tag));
    ok(!strcmp(word, "kept") && file_is(pb, HEX_KS_NG101), "retired: ...a newer Kstuff-NG somebody delivered is kept beside a kstuff-lite slot");
    put_hex(pb, HEX_KS_UNP); unlink(p);
    pb_keep_row(&e, 1, ps, word, sizeof(word), tag, sizeof(tag));
    ok(!strcmp(word, "kept") && file_is(pb, HEX_KS_UNP), "retired: ...and so is a build nobody can name");
    snprintf(p, sizeof(p), "%s/.kstuff.ver", PB_DIR); unlink(p);

    /* what ran is written down before its copy is replaced - of a shared stem only when the autoload list names that copy */
    slot("kstuff", "kstuff.elf", HEX_KS_NG100); age(sp, tls_boot_mark() - 5000);
    put_hex(pb, HEX_KS_NG101);
    RAN_GONE(); proc_clear(); proc_add("kstuff.elf", 61); pm_flush();
    pms_ran rr;
    rc = pb_stage_for_pldmgr("kstuff.elf", out, sizeof(out));
    int none = rc == 0 && !pl_ran_read("kstuff", &rr);
    put(al, "kstuff\nlocal/kstuff\n");
    slot("kstuff", "kstuff.elf", HEX_KS_NG100); age(sp, tls_boot_mark() - 5000);
    rc = pb_stage_for_pldmgr("kstuff.elf", out, sizeof(out));
    ok(none && rc == 0 && pl_ran_read("kstuff", &rr) && !strcmp(rr.sha, SHA_KS_NG100) && !strcmp(rr.by, "autoload"),
       "what ran: a copy Payload Manager's list does not name is never written down as the kstuff that runs - one it names is");

    /* ONCE IN ONE BOOT: by the process, whoever's copy it is; and by the record alone */
    proc_clear(); proc_add("kstuff.elf", 61); pm_flush(); RAN_GONE();
    int l0 = g_loads;
    r = route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
    int live = !strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"once-per-boot\"") && has(r, "Restart the console to load another.");
    proc_clear(); pm_flush();
    pl_ran_write("kstuff", SHA_KS_LITE110, sp, "autoload");
    r = route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
    int rec = !strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"once-per-boot\"");
    char inc[900], src[900];
    snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
    /* (bytes a place takes for a PS5's; whose they are does not matter with no slot to go over) */
    snprintf(src, sizeof(src), "%s/ks7.elf", inc); put_hex(src, HEX_KRAKEN);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); rmtree(p);
    snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=kstuff.elf&run=1", src);
    r = route(pl_route_place, rq);
    ok(live && rec && has(r, "\"ok\":true") && has(r, "\"ran\":false") && file_is(sp, HEX_KRAKEN) && g_loads == l0,
       "once per boot: a kstuff that runs, or that this boot's record names, is not loaded again - by a Run, nor by a file sent with run=1");
    if (!has(r, "\"ran\":false")) printf("  (live %d, record %d, loads +%d, place: %s %s)\n", live, rec, g_loads - l0, g_status, r);
    RAN_GONE();
    r = route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
    ok(has(r, "\"ok\":true") && g_loads == l0 + 1, "once per boot: ...and with neither it is loaded");

    /* WHICH REPOSITORY COPY PAYLOAD MANAGER STARTS AT BOOT: the rows say it, and only of those its list names */
    for (int i = 0; i < 2; i++) {
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/repo/%s", ROOTDIR, i ? "kstuff-ng@0a0b0c0d" : "kstuff-lite@1a2b3c4d"); mkdirs(p);
        snprintf(out, sizeof(out), "%s/%s", p, i ? "kstuff-ng_v1.00.elf" : "kstuff-lite_v1.10.elf"); put_hex(out, i ? HEX_KS_NG100 : HEX_KS_LITE110);
    }
    put(al, "!5000\nrepo/kstuff-lite@1a2b3c4d\nlocal/ftpsrv\n");
    pl_gen_bump();
    char *d = pl_payloads_reply("/api/payloads");
    const char *a1 = d ? strstr(d, "\"slot\":\"repo/kstuff-lite@1a2b3c4d\"") : NULL, *a2 = d ? strstr(d, "\"slot\":\"repo/kstuff-ng@0a0b0c0d\"") : NULL;
    const char *e1 = a1 ? strchr(a1, '}') : NULL, *e2 = a2 ? strchr(a2, '}') : NULL, *f1 = a1 ? strstr(a1, "\"auto\":true") : NULL,
               *f2 = a2 ? strstr(a2, "\"auto\":true") : NULL;
    ok(e1 && f1 && f1 < e1 && e2 && (!f2 || f2 > e2),
       "state.pm_repo: the copy Payload Manager's autoload list names says `auto`, and no other does");
    free(d);
    for (int i = 0; i < 2; i++) {
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/repo/%s", ROOTDIR, i ? "kstuff-ng@0a0b0c0d" : "kstuff-lite@1a2b3c4d"); rmtree(p);
    }
    unlink(al); unlink(pb); RAN_GONE();
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); rmtree(p);
    snprintf(p, sizeof(p), "%s/.kstuff.ver", PB_DIR); unlink(p);
    proc_clear(); pm_flush();

    /* WHOSE COPY IS LOADED, IN THE ANSWER: by this app's record, only while its file holds those bytes, "" when nothing can
       name it - and not at all for a stem one project uses */
    snprintf(src, sizeof(src), "%s/ks8.elf", inc);
    char who[5][400];
    for (int i = 0; i < 5; i++) {
        proc_clear(); if (i == 0) proc_add("kstuff.elf", 61);
        pm_flush(); RAN_GONE();
        put_hex(src, i == 3 ? HEX_KS_P104 : HEX_KS_LITE112);
        if (i == 1) pl_ran_write("kstuff", SHA_KS_NG100, src, "autoload");
        if (i == 2 || i == 3) pl_ran_write("kstuff", SHA_KS_LITE112, src, "autoload");
        if (i == 4) pl_ran_write("onionhen", SHA_HEN_P, src, "run");
        snprintf(who[i], sizeof(who[i]), "%s", route(get_payloads_load, i == 4 ? "/api/payloads/load?name=OnionHEN.elf" : "/api/payloads/load?name=kstuff.elf"));
    }
    ok(has(who[0], "\"other\":\"\"") && has(who[1], "\"other\":\"" D2_NG "\"") && has(who[2], "\"other\":\"" D2_LITE "\"") && has(who[3], "\"other\":\"\"") &&
       has(who[4], "once-per-boot") && !has(who[4], "\"other\""),
       "once per boot: the answer names whose copy was started - by the record, while its file still holds those bytes - and \"\" when nothing says it");
    snprintf(p, sizeof(p), "%s/onionhen", PL_RAN_DIR); unlink(p);
    unlink(src); RAN_GONE();

    /* A KSTUFF OR A HEN IS WHAT ITS BYTES ARE, WHATEVER THE FILE IS CALLED. Sent from a phone under the name Payload Manager's
       repository gives it, or any other, while a kstuff runs: placed as kstuff.elf in the one kstuff slot, and not started. */
    const struct { const char *nm, *hex; } AS[4] = {
        { "kstuff-ng_v1.03.elf", HEX_KS_P103 }, { "Kstuff-NG.elf", HEX_KS_P104 }, { "kstuff-lite_v1.12.elf", HEX_KS_LITE112 }, { "renamed.elf", HEX_KS_P104 } };
    int good = 0, l2 = g_loads;
    for (int i = 0; i < 4; i++) {
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); rmtree(p);
        unlink(pb); proc_clear(); proc_add("kstuff.elf", 61); pm_flush(); RAN_GONE();
        snprintf(src, sizeof(src), "%s/by%d.elf", inc, i); put_hex(src, AS[i].hex);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=%s&run=1", src, AS[i].nm);
        r = route(pl_route_place, rq);
        int one2 = has(r, "\"ok\":true") && has(r, "\"ran\":false") && has(r, "\"already_running\":true") && g_loads == l2 &&
                   file_is(sp, AS[i].hex) && file_is(pb, AS[i].hex);
        if (!one2) printf("  (%s: %s %s)\n", AS[i].nm, g_status, r);
        good += one2;
    }
    int strays = 0;
    static const char *const STRAY[3] = { "kstuff-ng_v1-03", "kstuff-lite_v1-12", "renamed" };
    for (int i = 0; i < 3; i++) { snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/%s", ROOTDIR, STRAY[i]); strays += exists(p); }
    ok(good == 4 && !strays, "by the bytes: a kstuff sent under any other name goes into the one kstuff slot and is not started beside the one that runs");
    /* ...with nothing running it is started, once; and whose copy the slot holds is asked of it as of any kstuff */
    proc_clear(); pm_flush(); RAN_GONE();
    snprintf(src, sizeof(src), "%s/by5.elf", inc); put_hex(src, HEX_KS_P103);
    snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=kstuff-ng_v1.03.elf&run=1", src);
    r = route(pl_route_place, rq);
    int first2 = has(r, "\"ran\":true") && g_loads == l2 + 1 && strstr(g_lastload, "local/kstuff/kstuff.elf") && pl_ran_read("kstuff", &rr);
    proc_clear(); pm_flush(); RAN_GONE();
    snprintf(src, sizeof(src), "%s/by6.elf", inc); put_hex(src, HEX_KS_LITE112);
    snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=kstuff-lite_v1.12.elf&run=1", src);
    r = route(pl_route_place, rq);
    ok(first2 && !strcmp(g_status, "409 Conflict") && has(r, "slot-other-project") && has(r, "\"other\":\"" D2_NG "\"") && file_is(sp, HEX_KS_P103) &&
       g_loads == l2 + 1, "by the bytes: ...started when none runs, and a kstuff-lite under its own name is still refused over Kstuff-NG");
    unlink(src);
    /* a HEN, by its sha and this boot's record */
    pl_ran_write("onionhen", SHA_KS_OLDLITE, sp, "run");
    snprintf(src, sizeof(src), "%s/by7.elf", inc); put_hex(src, HEX_HEN_P);
    snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=toolbox.elf&run=1", src);
    int l3 = g_loads;
    r = route(pl_route_place, rq);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/onionhen/onionhen.elf", ROOTDIR);
    ok(has(r, "\"ok\":true") && has(r, "\"ran\":false") && g_loads == l3 && file_is(p, HEX_HEN_P), "by the bytes: ...a HEN by its sha256, the same");
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/onionhen", ROOTDIR); rmtree(p);
    snprintf(p, sizeof(p), "%s/onionhen", PL_RAN_DIR); unlink(p);
    snprintf(p, sizeof(p), "%s/onionhen.elf", PB_DIR); unlink(p);
    /* what only carries the words: a homebrew enabler with a whole kstuff inside, a payload recorded as another one */
    proc_clear(); proc_add("kstuff.elf", 61); pm_flush();
    snprintf(src, sizeof(src), "%s/by8.elf", inc); put_hex(src, HEX_KS_P104);
    int big = truncate(src, (4LL << 20) + 1) == 0;
    snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=somehen.elf&run=1", src);
    r = route(pl_route_place, rq);
    ok(big && has(r, "\"ran\":true") && strstr(g_lastload, "local/somehen/somehen.elf") && g_loads == l3 + 1,
       "by the bytes: a homebrew enabler that carries a whole kstuff is not one: placed and started under its own name");
    snprintf(src, sizeof(src), "%s/by9.elf", inc); put_hex(src, HEX_P4M_KS);
    snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=mounter.elf&run=1", src);
    r = route(pl_route_place, rq);
    ok(has(r, "\"ran\":true") && strstr(g_lastload, "local/mounter/mounter.elf") && g_loads == l3 + 2,
       "by the bytes: ...and a payload recorded as another is that one, whatever words are in it");
    for (int i = 0; i < 2; i++) {
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/%s", ROOTDIR, i ? "mounter" : "somehen"); rmtree(p);
        snprintf(p, sizeof(p), "%s/%s.elf", PB_DIR, i ? "mounter" : "somehen"); unlink(p);
        snprintf(p, sizeof(p), "%s/%s", PL_RAN_DIR, i ? "mounter" : "somehen"); unlink(p);
    }
    /* A COPY THAT LIES UNDER ANOTHER NAME ALREADY - an older PC put it there - and is asked for by that name */
    char ng2[900];
    snprintf(ng2, sizeof(ng2), "%s/kstuff-ng.elf", PB_DIR); put_hex(ng2, HEX_KS_P104);
    int l4 = g_loads, held;
    r = route(get_payloads_load, "/api/payloads/load?name=kstuff-ng_v1.04.elf");
    held = !strcmp(g_status, "409 Conflict") && has(r, "once-per-boot") && g_loads == l4;
    unlink(ng2);
    ok(held, "by the bytes: a Run of a Kstuff-NG that lies under another name is refused while a kstuff runs");
    slot("kstuff-ng_v1-04", "kstuff-ng_v1.04.elf", HEX_KS_P104);
    g_post_req = REQ_MARKED;
    r = route(get_payloads_load, "/api/payloads/load?name=kstuff-ng_v1.04.elf");
    held = !strcmp(g_status, "409 Conflict") && has(r, "once-per-boot") && g_loads == l4;
    proc_clear(); pm_flush(); RAN_GONE();
    r = route(get_payloads_load, "/api/payloads/load?name=kstuff-ng_v1.04.elf");
    ok(held && has(r, "\"ok\":true") && g_loads == l4 + 1, "by the bytes: ...nor the copy only Payload Manager has - and with none running it starts");
    g_post_req = NULL;
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kstuff-ng_v1-04", ROOTDIR); rmtree(p);
    snprintf(p, sizeof(p), "%s/kstuff-ng", PL_RAN_DIR); unlink(p);
    unlink(pb); RAN_GONE();
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); rmtree(p);
    snprintf(p, sizeof(p), "%s/.kstuff.ver", PB_DIR); unlink(p);
    proc_clear(); pm_flush();
    PAYLOAD_RETIRED[0].stem = ""; PAYLOAD_RETIRED[0].from = "";
}
static void d2_project_identity(void) {
    char p[900], q[900], sp[900], pb[900], from[200], v[160], ran[900], out[900], st[16], msg[200], rq[1600];
    const char *vf = "", *why = "", *r;
    int staged = 0, rc;
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); rmtree(p);
    snprintf(p, sizeof(p), "%s/data/pldmgr/autoload.txt", ROOTDIR); unlink(p);
    snprintf(pb, sizeof(pb), "%s/kstuff.elf", PB_DIR); unlink(pb);
    snprintf(p, sizeof(p), "%s/.kstuff.ver", PB_DIR); unlink(p);
    snprintf(p, sizeof(p), "%s/.kstuff.elf.ver", PB_DIR); unlink(p);
    proc_clear(); pm_flush(); g_ports_open[0] = 0; g_fake_tid[0] = 0;
    pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);

    /* ---- whose bytes: PAYLOAD_KNOWN's from, else the ONE marker, else unproven ---- */
    snprintf(q, sizeof(q), "/tmp/pms-pm-%d-proj.elf", (int)getpid());
    put_hex(q, HEX_KS_NG100);
    ok(pl_project_of(q, "kstuff", SHA_KS_NG100, from, sizeof(from)) == 1 && !strcmp(from, D2_NG),
       "D2: a family copy whose sha PAYLOAD_KNOWN names is that project");
    put_hex(q, HEX_KS_OLDLITE);
    ok(pl_project_of(q, "kstuff", SHA_KS_OLDLITE, from, sizeof(from)) == 1 && !strcmp(from, D2_LITE),
       "D2: ...PAYLOAD_KNOWN first: an early kstuff-lite that carries no banner is still kstuff-lite by its sha");
    put_hex(q, HEX_KS_NG101);
    ok(pl_project_of(q, "kstuff", "", from, sizeof(from)) == 1 && !strcmp(from, D2_NG),
       "D2: ...a build nobody named, by the one marker its bytes carry (Kstuff-NG's banner)");
    put_hex(q, HEX_KS_LITE112);
    ok(pl_project_of(q, "kstuff", SHA_KS_LITE112, from, sizeof(from)) == 1 && !strcmp(from, D2_LITE),
       "D2: ...and kstuff-lite's");
    put_hex(q, HEX_KS_UNP);
    ok(pl_project_of(q, "kstuff", NULL, from, sizeof(from)) == 1 && !from[0], "D2: neither marker: unproven");
    put_hex(q, HEX_KS_BOTH);
    ok(pl_project_of(q, "kstuff", NULL, from, sizeof(from)) == 1 && !from[0],
       "D2: both markers: unproven too - one file cannot be both projects");
    put_hex(q, HEX_OLD_SMP);
    ok(pl_project_of(q, "shadowmountplus", SHA_OLD_SMP, from, sizeof(from)) == 0 && !strcmp(from, "x/shadowmountplus"),
       "D2: a stem no PAYLOAD_PROJECTS row names is no family - it gets PAYLOAD_KNOWN's word for its sha, nothing else");
    put_hex(q, HEX_KS_NG101);
    ok(pl_project_of(q, "ftpsrv", "", from, sizeof(from)) == 0 && !from[0],
       "D2: ...and its bytes are never read for a family's marker");
    {
        /* the read is remembered by path, size, mtime and inode: the same file changed in place with
           its stamp put back is answered from memory; touched, it is read again */
        struct stat s0;
        stat(q, &s0);
        ok(pl_project_of(q, "kstuff", "", from, sizeof(from)) == 1 && !strcmp(from, D2_NG), "D2: (read once)");
        FILE *f = fopen(q, "r+b"); fseek(f, 4, SEEK_SET); fputs("XXXXXXX", f); fclose(f);    /* no banner left */
        struct timespec ts[2]; ts[0] = s0.st_atim; ts[1] = s0.st_mtim;
        utimensat(AT_FDCWD, q, ts, 0);
        ok(pl_project_of(q, "kstuff", "", from, sizeof(from)) == 1 && !strcmp(from, D2_NG),
           "D2: the marker read is remembered by the file's path, size, mtime and inode - a panel's poll reads it once (S18)");
        ts[1].tv_sec += 7;
        utimensat(AT_FDCWD, q, ts, 0);
        ok(pl_project_of(q, "kstuff", "", from, sizeof(from)) == 1 && !from[0],
           "D2: ...and read again once the file is another (its banner gone: unproven)");
        unlink(q);
    }
    {
        /* THE MARKER READ IS BOUNDED (D2: files up to 16 MiB): a family payload is a few MB, and a bigger
           file is not read at all - it would be malloc'd whole on the accept loop. Each file carries
           Kstuff-NG's banner as its very last bytes, so only a read of the WHOLE file finds it. */
        char big[900];
        snprintf(big, sizeof(big), "/tmp/pms-pm-%d-over.elf", (int)getpid());
        int made = mk_sparse(big, (16LL << 20) + 1, "Welcome To Kstuff NG");
        ok(made && pl_project_of(big, "kstuff", "", from, sizeof(from)) == 1 && !from[0],
           "D2: a family file one byte over 16 MiB is not read for its marker - unproven, though its banner is there");
        unlink(big);
        snprintf(big, sizeof(big), "/tmp/pms-pm-%d-cap.elf", (int)getpid());
        made = mk_sparse(big, 16LL << 20, "Welcome To Kstuff NG");
        ok(made && pl_project_of(big, "kstuff", "", from, sizeof(from)) == 1 && !strcmp(from, D2_NG),
           "D2: ...one of exactly 16 MiB is read whole - the banner at its last byte names Kstuff-NG");
        unlink(big);
    }
    pb_version_of_ex("kstuff", SHA_KS_NG100, 0, v, sizeof(v), &vf, from, sizeof(from));
    ok(!strcmp(v, "v1.00") && !strcmp(vf, "known") && !strcmp(from, D2_NG),
       "D2: pb_version_of_ex names the version AND the project PAYLOAD_KNOWN records for those bytes");
    pb_version_of_ex("kstuff", SHA_B_KST, 1, v, sizeof(v), &vf, from, sizeof(from));
    ok(v[0] && vf[0] && strcmp(vf, "known") && !from[0],
       "D2: ...and no project for bytes PAYLOAD_KNOWN does not record, whatever names their version (here the journal)");

    /* ---- caller 1 of 6: POST /api/payloads/apply ---- */
    slot("kstuff", "kstuff.elf", HEX_KS_NG100);
    slot_path("kstuff", "kstuff.elf", sp, sizeof(sp));
    put_hex(pb, HEX_KS_LITE112);
    g_post_req = REQ_MARKED;                     /* handle_post let it through; the route asks again */
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&tag=v1.12&by=pc&sha=" SHA_KS_LITE112);
    ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"slot-other-project\"") &&
       has(r, "\"other\":\"" D2_NG "\"") && file_is(sp, HEX_KS_NG100),
       "D2 apply: kstuff-lite never goes over Kstuff-NG in Payload Manager's slot - 409 slot-other-project, other names it");
    ok(has(r, D2_SAID_OTHER) && file_is(pb, HEX_KS_LITE112),
       "D2 apply: ...says so in the PC's words; our own folder keeps what was delivered");
    slot("kstuff", "kstuff.elf", HEX_KS_UNP);
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&tag=v1.12&by=pc&sha=" SHA_KS_LITE112);
    ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"slot-unproven\"") && has(r, D2_SAID_UNPROVEN) &&
       file_is(sp, HEX_KS_UNP), "D2 apply: ...nor over a copy nobody can name - 409 slot-unproven");
    slot("kstuff", "kstuff.elf", HEX_KS_NG100);
    g_post_req = NULL;                           /* what a GET-served route sees */
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&sha=" SHA_KS_LITE112 "&replace_other=1");
    ok(has(r, "slot-other-project") && file_is(sp, HEX_KS_NG100), "D2 apply: replace_other=1 with no request mark is ignored (R14)");
    g_post_req = REQ_UNMARKED;
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&sha=" SHA_KS_LITE112 "&replace_other=1");
    ok(has(r, "slot-other-project") && file_is(sp, HEX_KS_NG100), "D2 apply: ...and on a POST without X-PMS-Request");
    g_post_req = REQ_MARK0;
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&sha=" SHA_KS_LITE112 "&replace_other=1");
    ok(has(r, "slot-other-project") && file_is(sp, HEX_KS_NG100), "D2 apply: ...and with X-PMS-Request: 0");
    g_post_req = REQ_MARKED;
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&sha=" SHA_KS_LITE112 "&replace_other=2");
    ok(has(r, "slot-other-project") && file_is(sp, HEX_KS_NG100), "D2 apply: ...and replace_other other than 1 asks nothing");
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&sha=" SHA_KS_LITE112 "&replace_other=01");
    {
        const char *r2 = NULL;
        int k01 = has(r, "slot-other-project") && file_is(sp, HEX_KS_NG100);
        r2 = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&sha=" SHA_KS_LITE112 "&replace_other=1x");
        ok(k01 && has(r2, "slot-other-project") && file_is(sp, HEX_KS_NG100),
           "D2 apply: ...nor do 01 and 1x - exactly \"1\", as the PS4 reads it");
    }
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&sha=" SHA_KS_LITE112 "&replace_other=1");
    ok(!strcmp(g_status, "200 OK") && has(r, "\"ok\":true") && file_is(sp, HEX_KS_LITE112),
       "D2 apply: replace_other=1 on a marked POST - the tile's second press - replaces it");
    /* a Kstuff-NG update over a lite PB_DIR and an NG slot passes */
    slot("kstuff", "kstuff.elf", HEX_KS_NG100);
    put_hex(pb, HEX_KS_NG101);
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&tag=v1.01&by=pc&sha=" SHA_KS_NG101);
    ok(!strcmp(g_status, "200 OK") && file_is(sp, HEX_KS_NG101), "D2 apply: Kstuff-NG over Kstuff-NG goes in - one project");
    slot("kstuff", "kstuff.elf", HEX_KS_NG100);
    put_hex(pb, HEX_KS_NG100);
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&sha=" SHA_KS_NG100);
    ok(!strcmp(g_status, "200 OK") && has(r, "\"same\":true"), "D2 apply: the very same bytes are no refusal");
    /* ...and the pass is the BYTES, not the project: bytes nobody can name, applied over themselves */
    slot("kstuff", "kstuff.elf", HEX_KS_UNP);
    put_hex(pb, HEX_KS_UNP);
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&sha=" SHA_KS_UNP);
    ok(!strcmp(g_status, "200 OK") && has(r, "\"same\":true") && file_is(sp, HEX_KS_UNP),
       "D2 apply: ...even bytes nobody can name, when the slot already holds exactly them (same:true, no slot-unproven)");
    g_post_req = NULL;

    /* ---- caller 2 of 6: POST /api/payloads/place ---- */
    {
        char inc[900], src[900];
        snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
        slot("kstuff", "kstuff.elf", HEX_KS_NG100);
        put_hex(pb, HEX_X_UNK2);                 /* what our folder held before */
        snprintf(src, sizeof(src), "%s/d2-up.elf", inc); put_hex(src, HEX_KS_LITE112);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=kstuff.elf&tag=v1.12", src);
        g_post_req = REQ_UNMARKED;               /* a place is a plain POST */
        r = route(pl_route_place, rq);
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"slot-other-project\"") &&
           has(r, "\"other\":\"" D2_NG "\"") && file_is(sp, HEX_KS_NG100) && file_is(pb, HEX_X_UNK2) &&
           file_is(src, HEX_KS_LITE112),
           "D2 place: refused - the slot, our own copy and the upload as they were");
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=kstuff.elf&tag=v1.12&replace_other=1", src);
        r = route(pl_route_place, rq);
        ok(has(r, "slot-other-project") && file_is(sp, HEX_KS_NG100), "D2 place: replace_other=1 on an unmarked POST is ignored (R14)");
        g_post_req = NULL;
        r = route(pl_route_place, rq);
        ok(has(r, "slot-other-project") && file_is(sp, HEX_KS_NG100), "D2 place: ...and with no request header at all");
        g_post_req = REQ_MARKED;
        r = route(pl_route_place, rq);
        ok(!strcmp(g_status, "200 OK") && file_is(sp, HEX_KS_LITE112) && file_is(pb, HEX_KS_LITE112) && !exists(src),
           "D2 place: ...honoured on a marked POST: the slot replaced, our own copy follows, the upload gone");
        g_post_req = NULL;
    }

    /* ---- caller 3 of 6: the load guard (GET /api/payloads/load) ----
       REWRITTEN 4.0.0: a Run whose family check refuses starts NOTHING
       and answers the refusal. It used to keep the slot and START it as it was, so a Run of
       kstuff-lite with Kstuff-NG in the slot started Kstuff-NG: a jailbreak layer nobody pressed. */
    {
        int loads0;
        slot("kstuff", "kstuff.elf", HEX_KS_NG100);
        put_hex(pb, HEX_KS_LITE112);
        snprintf(p, sizeof(p), "%s/.kstuff.ver", PB_DIR); unlink(p);
        proc_clear(); pm_flush(); g_lastload[0] = 0; loads0 = g_loads;
        rc = pl_load_guarded(pb, "kstuff.elf", ran, sizeof(ran), &staged, &why);
        ok(rc == PL_LOAD_REFUSED && !staged && !strcmp(why, "slot-other-project") && !strcmp(ran, D2_NG) &&
           file_is(sp, HEX_KS_NG100) && !g_lastload[0] && g_loads == loads0,
           "D2 load: Run never puts kstuff-lite over Kstuff-NG, and starts NOTHING (O1) - refused, why slot-other-project, the slot's project named");
        slot("kstuff", "kstuff.elf", HEX_KS_UNP);
        proc_clear(); pm_flush(); g_lastload[0] = 0; loads0 = g_loads;
        rc = pl_load_guarded(pb, "kstuff.elf", ran, sizeof(ran), &staged, &why);
        ok(rc == PL_LOAD_REFUSED && !staged && !strcmp(why, "slot-unproven") && !ran[0] && file_is(sp, HEX_KS_UNP) &&
           !g_lastload[0] && g_loads == loads0,
           "D2 load: ...nor over a copy nobody can name, and that copy is not started either (slot-unproven, O1)");
        /* the backstop: the guard's own look passes (Kstuff-NG 1.01 over 1.00, one project, newer), and the slot
           becomes kstuff-lite between that look and the stage - the choke point refuses, nothing is started */
        slot("kstuff", "kstuff.elf", HEX_KS_NG100);
        put_hex(pb, HEX_KS_NG101);
        put(p, "v1.01\n" SHA_KS_NG101 "\nby=console");
        proc_clear(); pm_flush(); g_lastload[0] = 0;
        snprintf(g_swap_hex, sizeof(g_swap_hex), "%s", HEX_KS_LITE110);
        watches_end();
        usleep(1700000);                         /* the process-list memo (1.5 s) runs out */
        int sw0 = g_swapped;
        loads0 = g_loads;
        snprintf(g_swap_path, sizeof(g_swap_path), "%s", sp);
        rc = pl_load_guarded(pb, "kstuff.elf", ran, sizeof(ran), &staged, &why);
        g_swap_path[0] = 0;
        ok(g_swapped == sw0 + 1 && rc == PL_LOAD_REFUSED && !staged && !strcmp(why, "slot-other-project") &&
           !strcmp(ran, D2_LITE) && file_is(sp, HEX_KS_LITE110) && !g_lastload[0] && g_loads == loads0,
           "D2 load: a slot that became another project after the guard looked is refused by the choke point - nothing started (O1)");
        slot("kstuff", "kstuff.elf", HEX_KS_NG100);
        proc_clear(); pm_flush(); g_lastload[0] = 0;
        rc = pl_load_guarded(pb, "kstuff.elf", ran, sizeof(ran), &staged, &why);
        ok(rc == 0 && staged && file_is(sp, HEX_KS_NG101) && strstr(g_lastload, "local/kstuff/kstuff.elf"),
           "D2 load: one project is ranked as before - a newer Kstuff-NG goes over an older one, and is started");
        unlink(p);

        /* THE ROUTE (GET /api/payloads/load, handle()'s own block): the refusal is answered as apply answers
           it - 409, the word, `other`, the sentence - and Payload Manager is asked for nothing */
        /* (a kstuff this app started is loaded once in a boot - d2_retired: the record of it is taken away for these) */
        snprintf(p, sizeof(p), "%s/kstuff", PL_RAN_DIR); unlink(p);
        slot("kstuff", "kstuff.elf", HEX_KS_NG100);
        put_hex(pb, HEX_KS_LITE112);             /* the bundled name in our folder: the bundle branch */
        proc_clear(); pm_flush(); g_lastload[0] = 0; loads0 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"ok\":false") && has(r, "\"error\":\"slot-other-project\"") &&
           has(r, "\"other\":\"" D2_NG "\"") && has(r, D2_SAID_OTHER) && !g_lastload[0] && g_loads == loads0 &&
           file_is(sp, HEX_KS_NG100),
           "D2 load route: Run of kstuff-lite over Kstuff-NG answers 409 slot-other-project naming it, in the PC's words - nothing started (O1)");
        slot("kstuff", "kstuff.elf", HEX_KS_UNP);
        proc_clear(); pm_flush(); g_lastload[0] = 0; loads0 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"slot-unproven\"") && !has(r, "\"other\"") &&
           has(r, D2_SAID_UNPROVEN) && !g_lastload[0] && g_loads == loads0 && file_is(sp, HEX_KS_UNP),
           "D2 load route: ...and over a copy nobody can name, 409 slot-unproven - nothing started (O1)");
        /* a copy this lane downloaded is refused and the route ends there: it never falls through to the
           bundled copy, which here is Kstuff-NG like the slot and would be started in kstuff-lite's name */
        {
            char dl[900], dn[900];
            snprintf(dl, sizeof(dl), "%s/kstuff_v1.12.elf", PB_DIR); put_hex(dl, HEX_KS_LITE112);
            dl_take_note(PB_DIR, "kstuff_v1.12.elf", "v1.12");
            dl_note_path(PB_DIR, "kstuff_v1.12.elf", dn, sizeof(dn));
            slot("kstuff", "kstuff.elf", HEX_KS_NG100);
            put_hex(pb, HEX_KS_NG101);
            proc_clear(); pm_flush(); g_lastload[0] = 0; loads0 = g_loads;
            r = route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
            ok(exists(dn) && !strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"slot-other-project\"") &&
               has(r, "\"other\":\"" D2_NG "\"") && !g_lastload[0] && g_loads == loads0 && file_is(sp, HEX_KS_NG100),
               "D2 load route: a downloaded kstuff-lite refused over Kstuff-NG ends the route - the bundled copy is not started instead");
            unlink(dl); unlink(dn);
            /* the route's third branch - a payload this build does not carry, downloaded with no note: famx */
            char fpb2[900], fsp2[900];
            snprintf(fpb2, sizeof(fpb2), "%s/famx.elf", PB_DIR); put_hex(fpb2, HEX_FX_A20);
            slot("famx", "famx.elf", HEX_FX_B30);
            slot_path("famx", "famx.elf", fsp2, sizeof(fsp2));
            proc_clear(); pm_flush(); g_lastload[0] = 0; loads0 = g_loads;
            r = route(get_payloads_load, "/api/payloads/load?name=famx.elf");
            ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"slot-other-project\"") &&
               has(r, "\"other\":\"" D2_FXB "\"") && !g_lastload[0] && g_loads == loads0 && file_is(fsp2, HEX_FX_B30),
               "D2 load route: ...and a payload this build does not carry, downloaded, is refused the same way - nothing started");
            unlink(fpb2);
            snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/famx", ROOTDIR); rmtree(p);
        }
        proc_clear(); pm_flush();
    }

    /* ---- caller 4 of 6: the Run lane's stager (pb_stage_for_pldmgr) ---- */
    slot("kstuff", "kstuff.elf", HEX_KS_NG100);
    put_hex(pb, HEX_KS_LITE112);
    rc = pb_stage_for_pldmgr("kstuff.elf", out, sizeof(out));
    ok(rc == PB_ERR_OTHER_PROJECT && file_is(sp, HEX_KS_NG100), "D2 Run lane: refused (rc != 0), the slot as it was");
    slot("kstuff", "kstuff.elf", HEX_KS_UNP);
    rc = pb_stage_for_pldmgr("kstuff.elf", out, sizeof(out));
    ok(rc == PB_ERR_UNPROVEN && file_is(sp, HEX_KS_UNP), "D2 Run lane: ...and over a copy nobody can name");
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); rmtree(p);
    rc = pb_stage_for_pldmgr("kstuff.elf", out, sizeof(out));
    ok(rc == 0 && file_is(sp, HEX_KS_LITE112), "D2 Run lane: with no slot yet there is nothing to guard - it is made");
    /* A SLOT WHOSE FILE IS GONE HOLDS NO COPY: meta.json still names kstuff.elf, the ELF is not there (our own
       stager unlinks before its second rename; a power cut between the two leaves exactly this) - or it is
       empty. Nothing to write over, never "a copy nobody can name". */
    slot("kstuff", "kstuff.elf", HEX_KS_NG100); unlink(sp);
    rc = pb_stage_for_pldmgr("kstuff.elf", out, sizeof(out));
    ok(rc == 0 && file_is(sp, HEX_KS_LITE112),
       "D2 Run lane: a slot whose meta.json names a file that is gone is nothing to write over - the stage goes ahead");
    slot("kstuff", "kstuff.elf", HEX_KS_NG100); put(sp, "");
    rc = pb_stage_for_pldmgr("kstuff.elf", out, sizeof(out));
    ok(rc == 0 && file_is(sp, HEX_KS_LITE112), "D2 Run lane: ...nor is an empty one");
    slot("kstuff", "kstuff.elf", HEX_KS_NG100); unlink(sp);
    proc_clear(); pm_flush(); g_lastload[0] = 0;
    rc = pl_load_guarded(pb, "kstuff.elf", ran, sizeof(ran), &staged, &why);
    ok(rc == 0 && staged && file_is(sp, HEX_KS_LITE112) && strstr(g_lastload, "local/kstuff/kstuff.elf"),
       "D2 load: ...and Run puts our copy into such a slot and starts it - it never loads a file that is not there");
    slot("kstuff", "kstuff.elf", HEX_KS_NG100); unlink(sp);
    proc_clear(); pm_flush();
    g_post_req = REQ_MARKED;
    r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&tag=v1.12&by=pc&sha=" SHA_KS_LITE112);
    g_post_req = NULL;
    ok(!strcmp(g_status, "200 OK") && file_is(sp, HEX_KS_LITE112),
       "D2 apply: ...and apply stages into it (no 409 slot-unproven about a file that is not there)");
    proc_clear(); pm_flush();

    /* ---- caller 5 of 6: the console's own download (dl_worker) - asked BEFORE it downloads ---- */
    {
        static const char *const PRE[4] = {
            "https://github.com/EchoStretch/kstuff-lite/releases/download/v1.12/kstuff.elf",
            "https://GitHub.com/echostretch/KSTUFF-LITE/releases/download/v1.12/kstuff.elf",
            "https://api.github.com/repos/EchoStretch/kstuff-lite/releases/assets/123",
            "https://github.com/EchoStretch/kstuff-lite/releases/download/v1.12/kstuff.elf" };
        for (int k = 0; k < 4; k++) {
            slot("kstuff", "kstuff.elf", k == 3 ? HEX_KS_UNP : HEX_KS_NG100);
            put_hex(pb, HEX_X_UNK2);
            int calls0 = g_dl_calls;
            d2_job(60 + k, PRE[k], "v1.12");
            dl_worker(NULL);
            d2_step("stage", st, msg);
            pthread_mutex_lock(&g_job_mtx);
            int done = g_job.state == JOB_DONE && !strcmp(g_job.outcome, "skipped") &&
                       !strcmp(g_job.why, k == 3 ? "slot-unproven" : "slot-other-project");
            pthread_mutex_unlock(&g_job_mtx);
            char what[300];
            snprintf(what, sizeof(what), "D2 fetch %d: the slot is asked BEFORE downloading - nothing downloaded, our folder "
                     "and the slot untouched, the job skipped with why and the sentence on its stage step", k);
            ok(g_dl_calls == calls0 && done && !strcmp(st, "skipped") &&
               !strcmp(msg, k == 3 ? D2_SAID_UNPROVEN : D2_SAID_OTHER) && file_is(pb, HEX_X_UNK2) &&
               file_is(sp, k == 3 ? HEX_KS_UNP : HEX_KS_NG100), what);
        }
        /* the backstop: an address that names no project downloads, and the choke point refuses the stage */
        char rel[900];
        snprintf(rel, sizeof(rel), "%s/d2-rel-lite.elf", ROOTDIR); put_hex(rel, HEX_KS_LITE112);
        slot("kstuff", "kstuff.elf", HEX_KS_NG100);
        put_hex(pb, HEX_X_UNK2);
        snprintf(q, sizeof(q), "file:%s", rel);
        int calls1 = g_dl_calls;
        d2_job(64, q, "v1.12");
        dl_worker(NULL);
        d2_step("stage", st, msg);
        pthread_mutex_lock(&g_job_mtx);
        int bk = g_job.state == JOB_DONE && !strcmp(g_job.why, "slot-other-project") && strcmp(g_job.outcome, "staged");
        pthread_mutex_unlock(&g_job_mtx);
        ok(g_dl_calls == calls1 + 1 && bk && !strcmp(st, "skipped") && !strcmp(msg, D2_SAID_OTHER) &&
           file_is(sp, HEX_KS_NG100) && file_is(pb, HEX_KS_LITE112),
           "D2 fetch: an address that names no project - downloaded into our folder (it follows), the stage refused by the choke point, the slot kept");
        /* a Kstuff-NG update over a lite PB_DIR and an NG slot passes, from its own release */
        snprintf(g_dl_redirect, sizeof(g_dl_redirect), "%s/d2-rel-ng.elf", ROOTDIR);
        put_hex(g_dl_redirect, HEX_KS_NG101);
        slot("kstuff", "kstuff.elf", HEX_KS_NG100);
        put_hex(pb, HEX_KS_LITE112);
        int calls2 = g_dl_calls;
        d2_job(65, "https://github.com/EchoStretch/kstuff-ng/releases/download/v1.01/kstuff.elf", "v1.01");
        dl_worker(NULL);
        d2_step("stage", st, msg);
        pthread_mutex_lock(&g_job_mtx);
        int ngok = g_job.state == JOB_DONE && !strcmp(g_job.outcome, "staged");
        pthread_mutex_unlock(&g_job_mtx);
        ok(g_dl_calls == calls2 + 1 && ngok && !strcmp(st, "done") && file_is(sp, HEX_KS_NG101) && file_is(pb, HEX_KS_NG101),
           "D2 fetch: a Kstuff-NG update over a lite folder copy and an NG slot passes - the slot updated, our folder follows");
        /* A FORK NAMES NO PROJECT: the repository must be the row's own, whole - not one whose name begins
           with it. Asked of the address itself, then of a job: downloaded, and the bytes decide at the
           choke point (here kstuff-lite's, over Kstuff-NG: refused there, the slot kept) */
        {
            char fp[200];
            int fork = pl_url_project("https://github.com/EchoStretch/kstuff-lite-fork/releases/download/v1.12/kstuff.elf",
                                      "kstuff", fp, sizeof(fp));
            int own = pl_url_project("https://github.com/EchoStretch/kstuff-lite/releases/download/v1.12/kstuff.elf",
                                     "kstuff", fp, sizeof(fp));
            ok(!fork && own && !strcmp(fp, D2_LITE),
               "D2 fetch: a fork's address (EchoStretch/kstuff-lite-fork) names no project; the project's own names it");
        }
        put_hex(g_dl_redirect, HEX_KS_LITE112);
        slot("kstuff", "kstuff.elf", HEX_KS_NG100);
        put_hex(pb, HEX_X_UNK2);
        int calls3 = g_dl_calls;
        d2_job(66, "https://github.com/EchoStretch/kstuff-lite-fork/releases/download/v1.12/kstuff.elf", "v1.12");
        dl_worker(NULL);
        d2_step("stage", st, msg);
        pthread_mutex_lock(&g_job_mtx);
        int fk = g_job.state == JOB_DONE && !strcmp(g_job.why, "slot-other-project") && strcmp(g_job.outcome, "skipped");
        pthread_mutex_unlock(&g_job_mtx);
        ok(g_dl_calls == calls3 + 1 && fk && !strcmp(st, "skipped") && file_is(sp, HEX_KS_NG100),
           "D2 fetch: ...so a fork's release is not refused before it downloads - the choke point refuses its bytes, the slot kept");
        /* A SLOT WHOSE FILE IS GONE is nothing to write over - asked before the download too */
        slot("kstuff", "kstuff.elf", HEX_KS_NG100); unlink(sp);
        put_hex(pb, HEX_X_UNK2);
        int calls4 = g_dl_calls;
        d2_job(67, "https://github.com/EchoStretch/kstuff-lite/releases/download/v1.12/kstuff.elf", "v1.12");
        dl_worker(NULL);
        d2_step("stage", st, msg);
        pthread_mutex_lock(&g_job_mtx);
        int gone = g_job.state == JOB_DONE && !strcmp(g_job.outcome, "staged") && !g_job.why[0];
        pthread_mutex_unlock(&g_job_mtx);
        ok(g_dl_calls == calls4 + 1 && gone && !strcmp(st, "done") && file_is(sp, HEX_KS_LITE112),
           "D2 fetch: a slot whose meta.json names a file that is gone is not refused before the download - the release is staged into it");
        /* THE SLOT ALREADY HOLDS THE RELEASE: bytes nobody can name, which are exactly the release's own (its
           published sha256) - asking the slot's project would refuse the very bytes that are there */
        put_hex(g_dl_redirect, HEX_KS_UNP);
        slot("kstuff", "kstuff.elf", HEX_KS_UNP);
        put_hex(pb, HEX_X_UNK2);
        int calls5 = g_dl_calls;
        d2_job(68, "https://github.com/EchoStretch/kstuff-lite/releases/download/v1.12/kstuff.elf", "v1.12");
        pthread_mutex_lock(&g_job_mtx);
        snprintf(g_job.digest, sizeof(g_job.digest), "%s", SHA_KS_UNP);
        pthread_mutex_unlock(&g_job_mtx);
        dl_worker(NULL);
        pthread_mutex_lock(&g_job_mtx);
        int held = g_job.state == JOB_DONE && strcmp(g_job.outcome, "skipped") && strcmp(g_job.why, "slot-unproven");
        pthread_mutex_unlock(&g_job_mtx);
        ok(g_dl_calls == calls5 + 1 && held && file_is(sp, HEX_KS_UNP) && file_is(pb, HEX_KS_UNP),
           "D2 fetch: a slot that already holds the release's own bytes is not refused before the download, even when nobody can name them");
        g_dl_redirect[0] = 0;
        unlink(rel);
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ---- caller 6 of 6: the boot keep (pb_keep_row) ---- */
    {
        char ps[72], word[24], tag[160];
        const pb_entry_t *kst = &PAYLOAD_BUNDLE[3];
        /* S11: Kstuff-NG delivered into our folder is no longer turned back into the bundled lite */
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); rmtree(p);
        put_hex(pb, HEX_KS_NG100);
        snprintf(p, sizeof(p), "%s/.kstuff.ver", PB_DIR); put(p, "v1.00\n" SHA_KS_NG100 "\nby=console");
        log_reset();
        pb_keep_row(kst, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "kept") && !strcmp(tag, "v1.00") && file_is(pb, HEX_KS_NG100) && has(g_log, "(other-project)"),
           "D2 boot keep: Kstuff-NG in our folder beside the bundled kstuff-lite is KEPT (other-project) - never ranked against it (S11)");
        put_hex(pb, HEX_KS_UNP); unlink(p);
        pb_keep_row(kst, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "kept") && file_is(pb, HEX_KS_UNP), "D2 boot keep: a kstuff build nobody can name is kept, not replaced by the bundle");
        unlink(pb);
        snprintf(p, sizeof(p), "%s/.kstuff.ver", PB_DIR); unlink(p);

        /* the famx family, which the boot may stage: a delivered 2.0 of project A over an older A slot */
        static unsigned char fxb[128];
        pb_entry_t fx;
        size_t fn = unhex(HEX_FX_A10, fxb);
        memset(&fx, 0, sizeof(fx));
        fx.name = "famx"; fx.filename = "famx.elf"; fx.data = fxb; fx.end = fxb + fn;
        char fpb[900], fnote[900], fsp[900];
        snprintf(fpb, sizeof(fpb), "%s/famx.elf", PB_DIR);
        snprintf(fnote, sizeof(fnote), "%s/.famx.ver", PB_DIR);
        slot_path("famx", "famx.elf", fsp, sizeof(fsp));
        slot("famx", "famx.elf", HEX_FX_A09);
        put_hex(fpb, HEX_FX_A20); put(fnote, "2.0\n" SHA_FX_A20 "\nby=pc");
        proc_clear(); pm_flush();
        pb_keep_row(&fx, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "kept") && file_is(fsp, HEX_FX_A20),
           "D2 boot keep: delivered bytes go into an older slot of their own project (the stage path runs)");
        /* the slot is another project from the start: the keep rule itself stages nothing */
        slot("famx", "famx.elf", HEX_FX_B30);
        log_reset();
        pb_keep_row(&fx, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "kept") && file_is(fsp, HEX_FX_B30) && !has(g_log, "was not staged"),
           "D2 boot keep: an older slot of ANOTHER project is never staged into - the keep rule decides it, the choke point is not even asked");
        /* the slot turns into another project between the decision and the stage: the choke point holds */
        slot("famx", "famx.elf", HEX_FX_A09);
        snprintf(g_swap_hex, sizeof(g_swap_hex), "%s", HEX_FX_B30);
        watches_end();
        usleep(1700000);                         /* the process-list memo (1.5 s) runs out */
        int sw0 = g_swapped;
        snprintf(g_swap_path, sizeof(g_swap_path), "%s", fsp);
        log_reset();
        pb_keep_row(&fx, 1, ps, word, sizeof(word), tag, sizeof(tag));
        g_swap_path[0] = 0;
        ok(g_swapped == sw0 + 1 && file_is(fsp, HEX_FX_B30) && has(g_log, "was not staged into Payload Manager's slot - it holds " D2_FXB),
           "D2 boot keep: a slot that became another project after the decision is refused by the choke point - its bytes kept");
        unlink(fpb); unlink(fnote);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/famx", ROOTDIR); rmtree(p);
    }

    /* ---- the rows say whose bytes each copy is (have, pm, ran) ---- */
    {
        slot("kstuff", "kstuff.elf", HEX_KS_LITE110);
        slot_path("kstuff", "kstuff.elf", sp, sizeof(sp));
        put_hex(pb, HEX_KS_NG101);
        char sha[72];
        fp_sha_now(pb, sha);
        pl_ran_write("kstuff", SHA_KS_NG101, pb, "run");
        pl_gen_bump();
        char *d = pl_payloads_reply("/api/payloads");
        const char *hv = d ? strstr(d, "\"have\":[") : NULL, *pmv = d ? strstr(d, "\"pm\":[") : NULL;
        const char *rn = d ? strstr(d, "\"ran\":[") : NULL;
        ok(entry_has(hv, "\"n\":\"kstuff.elf\"", "\"from\":\"" D2_NG "\""),
           "D2 rows: have[] names the project of our folder's copy (Kstuff-NG by its banner)");
        ok(entry_has(pmv, "\"slot\":\"kstuff\"", "\"from\":\"" D2_LITE "\""),
           "D2 rows: pm[] names the project of Payload Manager's copy (kstuff-lite by its sha)");
        ok(entry_has(rn, "\"n\":\"kstuff\"", "\"from\":\"" D2_NG "\""),
           "D2 rows: ran[] names the project that was started");
        free(d);
        /* the file it ran from now holds OTHER family bytes (kstuff-lite's banner): those bytes are not what
           ran, so they are not read for its project - the record's sha names none, and the row says "" */
        put_hex(pb, HEX_KS_LITE112);
        fp_sha_now(pb, sha);
        pl_gen_bump();
        d = pl_payloads_reply("/api/payloads");
        rn = d ? strstr(d, "\"ran\":[") : NULL;
        ok(!strcmp(sha, SHA_KS_LITE112) && entry_has(rn, "\"n\":\"kstuff\"", "\"sha\":\"" SHA_KS_NG101 "\"") &&
           entry_has(rn, "\"n\":\"kstuff\"", "\"from\":\"\""),
           "D2 rows: ...and a ran record whose file now holds other bytes names no project (never the new bytes' banner)");
        free(d);
        put_hex(pb, HEX_KS_NG101);
        /* a stem that is no family: its row carries PAYLOAD_KNOWN's word for its sha */
        char ssp[900];
        slot("smpd2", "shadowmountplus.elf", HEX_OLD_SMP);
        slot_path("smpd2", "shadowmountplus.elf", ssp, sizeof(ssp));
        fp_sha_now(ssp, sha);
        pl_gen_bump();
        d = pl_payloads_reply("/api/payloads");
        pmv = d ? strstr(d, "\"pm\":[") : NULL;
        ok(entry_has(pmv, "\"slot\":\"smpd2\"", "\"from\":\"x/shadowmountplus\""),
           "D2 rows: a copy of a stem that is no family names what PAYLOAD_KNOWN records");
        free(d);
        unlink(pb);
        snprintf(p, sizeof(p), "%s/ran/kstuff", SHOP_DATA_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); rmtree(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/smpd2", ROOTDIR); rmtree(p);
    }
}

/* ================= WHAT THE BUILD CARRIES PACKED, AND WHAT IT NEEDS BESIDE IT (4.0.0) ================= */
static int car_is_new(const char *path) {
    char got[72] = {0};
    struct stat st;
    return stat(path, &st) == 0 && st.st_size == CAR_SIZE && sha256_file(path, got, sizeof(got)) == 0 && !strcmp(got, SHA_CAR);
}
static int car_parts(void) {                       /* what an unpacking that failed left behind */
    int n = 0;
    DIR *d = opendir(PB_DIR);
    for (struct dirent *e; d && (e = readdir(d)) != NULL; ) n += strstr(e->d_name, ".part") != NULL;
    if (d) closedir(d);
    return n;
}
/* both there - the file exactly as this build has it - or neither */
static int car_beside(void) {
    char w[900], s[900], got[200];
    snprintf(w, sizeof(w), "%s/data/carried/words.json", ROOTDIR);
    snprintf(s, sizeof(s), "%s/data/carried/songs", ROOTDIR);
    struct stat st;
    readf(w, got, sizeof(got));
    int f = exists(w) && strlen(got) == sizeof(CAR_WORDS) && !memcmp(got, CAR_WORDS, sizeof(CAR_WORDS));
    int d = stat(s, &st) == 0 && S_ISDIR(st.st_mode);
    return f && d ? 1 : !exists(w) && !d ? 0 : -1;
}
static void car_clear(void) { char d[900]; snprintf(d, sizeof(d), "%s/data/carried", ROOTDIR); rmtree(d); }
static void carried_payload(void) {
    char p[900], q[900], s[900], w[900], rq[1600], ps[72], word[24], tag[160], note[600], ran[900];
    static unsigned char z[65536];
    const char *why = "", *r;
    int staged = 0, rc;
    size_t zn = unhex(HEX_CAR_PACKED, z);
    pb_entry_t ca;
    memset(&ca, 0, sizeof(ca));
    ca.name = "carried"; ca.filename = "carried.elf"; ca.data = z; ca.end = z + zn; ca.packed = 1;
    snprintf(p, sizeof(p), "%s/carried.elf", PB_DIR);
    snprintf(q, sizeof(q), "%s/.carried.ver", PB_DIR);
    snprintf(w, sizeof(w), "%s/data/carried/words.json", ROOTDIR);
    slot_path("carried", "carried.elf", s, sizeof(s));
    car_clear();

    pb_keep_row(&ca, 1, ps, word, sizeof(word), tag, sizeof(tag));
    readf(q, note, sizeof(note));
    ok(!strcmp(word, "shipped") && !strcmp(ps, SHA_CAR) && car_is_new(p) && has(note, "0.5\n" SHA_CAR "\nby=bundle") && !car_parts(),
       "carried: a packed row is unpacked into our folder - the file its sha256 names, noted as this build's");
    ok(car_beside() == 0, "carried: ...and a boot makes nothing beside it - a console that never uses it gets no folder of its");
    struct stat a, b;
    stat(p, &a);
    age(p, (long long)time(NULL) - 5000); stat(p, &a);
    pb_keep_row(&ca, 1, ps, word, sizeof(word), tag, sizeof(tag));
    stat(p, &b);
    ok(a.st_ino == b.st_ino && a.st_mtime == b.st_mtime && car_is_new(p), "carried: the next boot finds it there and unpacks nothing");
    put_hex(p, HEX_CAR_OLD); put(q, "0.4\n" SHA_CAR_OLD "\nby=pc");
    pb_keep_row(&ca, 1, ps, word, sizeof(word), tag, sizeof(tag));
    ok(!strcmp(word, "shipped") && car_is_new(p), "carried: an older copy a PC once sent gets the newer one this build carries");
    put_hex(p, HEX_X_UNK); put(q, "0.6\n" SHA_X_UNK "\nby=pc");
    pb_keep_row(&ca, 1, ps, word, sizeof(word), tag, sizeof(tag));
    ok(!strcmp(word, "kept") && !strcmp(tag, "0.6") && file_is(p, HEX_X_UNK), "carried: a newer copy of the user's own is kept");

    /* bytes that are not the file: one wrong in the middle, the end missing, not deflate at all */
    int bad = 0;
    for (int k = 0; k < 3; k++) {
        static unsigned char z2[65536];
        memcpy(z2, z, zn);
        if (k == 0) z2[zn / 2] ^= 0x10;
        if (k == 2) memset(z2, 0xFF, zn);
        pb_entry_t cb = ca;
        cb.data = z2; cb.end = z2 + (k == 1 ? zn / 2 : zn);
        put_hex(p, HEX_CAR_OLD); put(q, "0.4\n" SHA_CAR_OLD "\nby=pc");
        pb_keep_row(&cb, 1, ps, word, sizeof(word), tag, sizeof(tag));
        bad += strcmp(word, "write-failed") || !file_is(p, HEX_CAR_OLD) || car_parts();
    }
    ok(!bad, "carried: a packed copy that does not come out as the file is never given its name - the old copy stays, nothing is left over");
    pb_entry_t cn = ca;
    cn.name = "carried-unknown"; cn.filename = "carried-unknown.elf";
    snprintf(rq, sizeof(rq), "%s/carried-unknown.elf", PB_DIR);
    pb_keep_row(&cn, 1, ps, word, sizeof(word), tag, sizeof(tag));
    ok(!strcmp(word, "unnamed") && !exists(rq) && !car_parts(), "carried: ...nor is one no table names the sha256 of");

    /* WHAT IT READS BESIDE ITSELF, on each way it is put there or started */
    unlink(p); unlink(q);
    pb_keep_row(&ca, 1, ps, word, sizeof(word), tag, sizeof(tag));
    proc_clear(); pm_flush();
    slot("carried", "carried.elf", HEX_CAR_OLD);
    g_pm_noload = 1;
    rc = pl_load_guarded(p, "carried.elf", ran, sizeof(ran), &staged, &why);
    ok(rc == -2 && car_beside() == 1, "beside: a Run makes the file and the folder BEFORE Payload Manager is asked to start it");
    g_pm_noload = 0;
    put(w, "{\"God mode\": \"Modo dios\"}");
    proc_clear(); pm_flush(); g_lastload[0] = 0;
    rc = pl_load_guarded(p, "carried.elf", ran, sizeof(ran), &staged, &why);
    readf(w, note, sizeof(note));
    ok(rc == 0 && strstr(g_lastload, "local/carried/carried.elf") && car_is_new(s) && !strcmp(note, "{\"God mode\": \"Modo dios\"}"),
       "beside: ...the slot's older copy gets the carried one, and what the user has filled in is never touched");
    car_clear(); proc_clear(); pm_flush();
    {   /* an earlier version's file, in its place: the payload takes it from there over whatever is in the new one */
        char o[900], g[200];
        snprintf(o, sizeof(o), "%s/data/carried/old", ROOTDIR); mkdirs(o);
        snprintf(o, sizeof(o), "%s/data/carried/old/words.json", ROOTDIR);
        put(o, "{\"God mode\": \"Modo dios\"}");
        rc = pl_load_guarded(p, "carried.elf", ran, sizeof(ran), &staged, &why);
        readf(o, g, sizeof(g));
        snprintf(rq, sizeof(rq), "%s/data/carried/songs", ROOTDIR);
        ok(rc == 0 && !exists(w) && exists(rq) && !strcmp(g, "{\"God mode\": \"Modo dios\"}"),
           "beside: ...and no empty file while one lies where an earlier version read it - the folders are made all the same");
    }
    car_clear(); proc_clear(); pm_flush();
    {   /* 4.0.1: THE EMPTY ONE AN OLDER BUILD MADE THERE goes before the start while the new place holds a file - the payload
           would move it over that one. Anything else stays: a file that differs in one byte, and that very one while the new
           place holds nothing (it is all there is) */
        char o[900], g[200], other[sizeof(CAR_STOCK)];
        int gone, stays = 0;
        snprintf(o, sizeof(o), "%s/data/carried/old", ROOTDIR); mkdirs(o);
        snprintf(o, sizeof(o), "%s/data/carried/old/words.json", ROOTDIR);
        put(o, CAR_STOCK); put(w, "{\"God mode\": \"Modo dios\"}");
        rc = pl_load_guarded(p, "carried.elf", ran, sizeof(ran), &staged, &why);
        readf(w, g, sizeof(g));
        gone = rc == 0 && !exists(o) && !strcmp(g, "{\"God mode\": \"Modo dios\"}");
        ok(gone, "beside: ...but the empty one an older build made where an earlier version read it goes before the start, "
                 "while the new place holds a file - and that file is not touched");
        memcpy(other, CAR_STOCK, sizeof(other));
        *strstr(other, "menu") = 'M';                /* the same length, other bytes */
        for (int k = 0; k < 3; k++) {
            proc_clear(); pm_flush();
            put(o, k == 0 ? other : CAR_STOCK);
            if (k == 1) unlink(w);
            else put(w, k == 2 ? "" : "{\"God mode\": \"Modo dios\"}");
            rc = pl_load_guarded(p, "carried.elf", ran, sizeof(ran), &staged, &why);
            readf(o, g, sizeof(g));
            stays += rc == 0 && !strcmp(g, k == 0 ? other : CAR_STOCK) && (k != 1 || !exists(w));
        }
        ok(stays == 3, "beside: ...and nothing else there goes: a file one byte other than it, nor that one while the new "
                       "place holds nothing, or an empty file");
    }
    car_clear(); proc_clear(); pm_flush();
    put_hex(p, HEX_CAR_OLD);
    g_post_req = REQ_MARKED;
    r = route(pl_route_apply, "/api/payloads/apply?name=carried.elf&tag=0.4&by=pc&sha=" SHA_CAR_OLD);
    ok(has(r, "\"ok\":true") && car_beside() == 1, "beside: a PC's delivery makes them, whether or not it is started");
    car_clear();
    char inc[900], src[900];
    snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
    snprintf(src, sizeof(src), "%s/car-up.elf", inc); put_hex(src, HEX_CAR_OLD);
    snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=carried.elf&tag=0.4", src);
    g_post_req = REQ_UNMARKED;
    r = route(pl_route_place, rq);
    ok(has(r, "\"ok\":true") && car_beside() == 1, "beside: ...and so does a phone's Send");
    car_clear(); unlink(p); unlink(q); proc_clear(); pm_flush(); g_lastload[0] = 0;
    g_post_req = REQ_MARKED;
    r = route(get_payloads_load, "/api/payloads/load?name=carried.elf");
    ok(has(r, "\"ok\":true") && strstr(g_lastload, "local/carried/carried.elf") && car_beside() == 1,
       "beside: ...and the Run of a copy only Payload Manager has");
    car_clear();
    g_post_req = NULL;
    put_hex(p, HEX_X_UNK);
    snprintf(rq, sizeof(rq), "%s/ftpsrv.elf", PB_DIR); put_hex(rq, HEX_NEW_FTP);
    proc_clear(); pm_flush();
    rc = pl_load_guarded(rq, "ftpsrv.elf", ran, sizeof(ran), &staged, &why);
    ok(rc == 0 && car_beside() == 0, "beside: another payload's Run makes nothing of it");
    unlink(p); unlink(rq);
    snprintf(rq, sizeof(rq), "%s/data/pldmgr/payloads/local/carried", ROOTDIR); rmtree(rq);
    snprintf(rq, sizeof(rq), "%s/data/pldmgr/payloads/local/ftpsrv", ROOTDIR); rmtree(rq);
    proc_clear(); pm_flush();
}

/* ---- A COPY THE USER PUT INTO OUR FOLDER BY HAND: of a payload nobody publishes, nothing else can give it back ---- */
static void carried_by_hand(void) {
    char p[900], t6[900], t4[900], tx[900], q[900], s[900], d[900], ps[72], word[24], tag[160], note[600];
    static unsigned char z[65536];
    const char *r;
    size_t zn = unhex(HEX_CAR_PACKED, z);
    pb_entry_t was = PAYLOAD_BUNDLE[4], *ca = &PAYLOAD_BUNDLE[4];
    memset(ca, 0, sizeof(*ca));
    ca->name = "carried"; ca->filename = "carried.elf"; ca->data = z; ca->end = z + zn; ca->packed = 1;
    snprintf(p, sizeof(p), "%s/carried.elf", PB_DIR);
    snprintf(q, sizeof(q), "%s/.carried.ver", PB_DIR);
    snprintf(t6, sizeof(t6), "%s/Carried_v0.6.elf", PB_DIR);
    snprintf(t4, sizeof(t4), "%s/Carried_v0.4.elf", PB_DIR);
    snprintf(tx, sizeof(tx), "%s/Carried_v0.5.elf", PB_DIR);
    slot_path("carried", "carried.elf", s, sizeof(s));
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local/carried", ROOTDIR);

    /* the first start of a shop that carries it: the sweep, then the keep rule - and the next start, with its note there */
    int bad = 0;
    for (int boot = 0; boot < 2; boot++) {
        put_hex(t6, HEX_CAR_MINE); put_hex(t4, HEX_CAR_OLD);
        bad += pl_write_bundle(tx, ca, SHA_CAR) != 0;
        sweep_leftovers();
        bad += !file_is(t6, HEX_CAR_MINE) || exists(t4) || exists(tx);
        pb_keep_row(ca, 1, ps, word, sizeof(word), tag, sizeof(tag));
        bad += !car_is_new(p);
    }
    ok(!bad, "by hand: a start takes no copy away that nobody else can give back - and does take one proven older, or this build's own twin");
    (void)pl_journal_add(SHA_CAR_SAME, "carried", "pc", "0.5");
    put_hex(tx, HEX_CAR_SAME);
    sweep_leftovers();
    ok(file_is(tx, HEX_CAR_SAME), "by hand: ...nor one of the same version that is another build");
    unlink(tx);
    put_hex(p, HEX_CAR_MINE); unlink(q); bad = 0;
    for (int boot = 0; boot < 2; boot++) {
        pb_keep_row(ca, 1, ps, word, sizeof(word), tag, sizeof(tag));
        bad += strcmp(word, "kept") || !file_is(p, HEX_CAR_MINE);
    }
    readf(q, note, sizeof(note));
    ok(!bad && has(note, "\n" SHA_CAR_MINE "\nby=boot"), "by hand: ...nor does it write its own over one under the payload's own name");

    /* a Run, with this build's own copy beside it */
    unlink(p); unlink(q); rmtree(d);
    pb_keep_row(ca, 1, ps, word, sizeof(word), tag, sizeof(tag));
    proc_clear(); pm_flush();
    g_post_req = REQ_MARKED;
    r = route(get_payloads_load, "/api/payloads/load?name=carried.elf");
    ok(has(r, "\"ran\":\"Carried_v0.6.elf\"") && !has(r, "\"version\"") && file_is(s, HEX_CAR_MINE),
       "by hand: a Run starts it, and claims no version for it");
    rmtree(d); proc_clear(); pm_flush();
    unlink(t6); put_hex(t4, HEX_CAR_OLD);
    r = route(get_payloads_load, "/api/payloads/load?name=carried.elf");
    ok(has(r, "\"ran\":\"carried.elf\"") && has(r, "\"bundled\":true") && car_is_new(s),
       "by hand: ...an older one put there since is not started for it, nor called by its version");
    bad = 0;
    for (int k = 0; k < 2; k++) {                  /* (a folder lists two files in an order of its own: each name once) */
        rmtree(d); proc_clear(); pm_flush();
        put_hex(k ? t6 : t4, HEX_CAR_OLD); put_hex(k ? t4 : t6, HEX_CAR_MINE);
        r = route(get_payloads_load, "/api/payloads/load?name=carried.elf");
        bad += !has(r, k ? "\"ran\":\"Carried_v0.4.elf\"" : "\"ran\":\"Carried_v0.6.elf\"") || !file_is(s, HEX_CAR_MINE);
    }
    ok(!bad, "by hand: ...whichever of two files of that name the folder lists first");
    rmtree(d); proc_clear(); pm_flush(); unlink(t4);
    put_hex(t6, HEX_CAR_MINE); put_hex(p, HEX_WK_A); put(q, "0.7\n" SHA_WK_A "\nby=pc");
    r = route(get_payloads_load, "/api/payloads/load?name=carried.elf");
    ok(has(r, "\"ran\":\"carried.elf\"") && file_is(s, HEX_WK_A), "by hand: ...until a press puts another one there");

    /* ...and a payload that has a project of its own: the note its boot writes was read for any file of that name */
    unlink(p); unlink(q); unlink(t6); rmtree(d);
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/local/ftpsrv", ROOTDIR); rmtree(d);
    snprintf(p, sizeof(p), "%s/ftpsrv.elf", PB_DIR); put_hex(p, HEX_B_FTP);
    snprintf(q, sizeof(q), "%s/.ftpsrv.ver", PB_DIR); put(q, "2.0\n" SHA_B_FTP "\nby=bundle");
    snprintf(t6, sizeof(t6), "%s/ftpsrv_v1.0.elf", PB_DIR); put_hex(t6, HEX_CAR_SAME);
    proc_clear(); pm_flush();
    r = route(get_payloads_load, "/api/payloads/load?name=ftpsrv.elf");
    int own = has(r, "\"ran\":\"ftpsrv.elf\"") && has(r, "\"bundled\":true");
    rmtree(d); proc_clear(); pm_flush();
    put(q, "2.1\n" SHA_CAR_SAME "\nby=console");       /* the console downloaded that one */
    r = route(get_payloads_load, "/api/payloads/load?name=ftpsrv.elf");
    ok(own && has(r, "\"ran\":\"ftpsrv_v1.0.elf\"") && has(r, "\"version\":\"2.1\""),
       "by hand: ...and so it is for any payload: a note speaks for the bytes it names");
    g_post_req = NULL;
    unlink(p); unlink(q); unlink(t6); rmtree(d);
    proc_clear(); pm_flush();
    *ca = was;
}

/* ================= 4.0.4: THE BUILD'S OWN TABLE OUTRANKS A CONTRADICTING CLAIM (C1), AND THE NEWEST COPY (C3) =================
   Measured on a 13.60 PS5 (2026-12-28): the WebKit autoloader installer's v0.8.4 bytes were journaled and noted as the release
   v0.9.1-pre-8736bec by an older PC's press, they sat in the slot "_v0-8-4", which sorted before the release's "_v0-9-1-pre"
   and so was the primary - and every reader saw the release's tag over other bytes ("republished") for ever. */
#define WK_PRE "v0.9.1-pre-8736bec"
static void c404_table_and_newest(void) {
    char p[900], q[900], note[600], v[160], dir[700], fn[300], s84[900], s91[900], al[900], rq[1600];
    const char *vf = "", *r;
    snprintf(al, sizeof(al), "%s/data/pldmgr/autoload.txt", ROOTDIR);
    snprintf(q, sizeof(q), "%s/.webkit-autoloader-installer.ver", PB_DIR);
    snprintf(p, sizeof(p), "%s/webkit-autoloader-installer.elf", PB_DIR);
    proc_clear(); pm_flush();
    /* ---- C1, reading: the mislabel as the console holds it - a journal line AND a note naming v0.8.4's bytes the release ---- */
    pl_journal_add(SHA_WK_084, "webkit-autoloader-installer", "pc", WK_PRE);
    put(q, WK_PRE "\n" SHA_WK_084 "\nby=pc;host=PC1");
    pb_version_of("webkit-autoloader-installer", SHA_WK_084, v, sizeof(v), &vf);
    ok(!strcmp(v, "v0.8.4") && !strcmp(vf, "known"),
       "C1: a journal line and a note that call v0.8.4's bytes " WK_PRE " give way to PAYLOAD_KNOWN (vf known)");
    known_version_of(SHA_WK_084, v, sizeof(v));
    ok(!strcmp(v, "v0.8.4"), "C1: ...and so does known_version_of, the boot keep's known_v and the twins' name");
    ok(pl_journal_name(SHA_WK_084, v, sizeof(v)) && !strcmp(v, WK_PRE), "C1: ...while the journal itself is read raw (pl_journal_name)");
    pl_journal_add(SHA_WK_091, "webkit-autoloader-installer", "pc", WK_PRE);
    pb_version_of("webkit-autoloader-installer", SHA_WK_091, v, sizeof(v), &vf);
    ok(!strcmp(v, WK_PRE) && !strcmp(vf, "journal"), "C1: a journal line the table agrees with still names first (control)");
    pl_journal_add(SHA_OLD_P4M, "ps4mount", "pc", "0.5.1");
    pb_version_of("ps4mount", SHA_OLD_P4M, v, sizeof(v), &vf);
    ok(!strcmp(v, "0.5.1") && !strcmp(vf, "journal"), "C1: ...and so does one that spells the table's release another way (0.5.1 for v0.5.1)");
    pl_journal_add(SHA_OLD_P4M, "ps4mount", "pc", "v0.5.1");
    pl_journal_add(SHA_B_SMP, "shadowmountplus", "pc", "1.7beta9");
    pb_version_of("shadowmountplus", SHA_B_SMP, v, sizeof(v), &vf);
    ok(!strcmp(v, "1.0") && !strcmp(vf, "bundle"), "C1: the bundle's own row outranks a contradicting journal line too");
    known_version_of(SHA_B_SMP, v, sizeof(v));
    ok(!strcmp(v, "1.0"), "C1: ...for known_version_of as well (the table's name, not the line's)");
    pl_journal_add(SHA_B_SMP, "shadowmountplus", "pc", "1.0");
    /* ---- C3: two slots, no autoload line names either, neither is named after the stem ---- */
    slot("webkit-autoloader-installer_v0-8-4", "webkit-autoloader-installer_v0.8.4.elf", HEX_WK_084);
    slot_path("webkit-autoloader-installer_v0-8-4", "webkit-autoloader-installer_v0.8.4.elf", s84, sizeof(s84));
    age(s84, 1796958585LL);
    slot("webkit-autoloader-installer_v0-9-1-pre", "webkit-autoloader-installer_v0.9.1-pre.elf", HEX_WK_091);
    slot_path("webkit-autoloader-installer_v0-9-1-pre", "webkit-autoloader-installer_v0.9.1-pre.elf", s91, sizeof(s91));
    age(s91, 1797910790LL);
    put(al, "!3000\nlocal/kstuff\n");
    ok(pm_slot_find("webkit-autoloader-installer.elf", dir, sizeof(dir), fn, sizeof(fn)) && strstr(dir, "_v0-9-1-pre") &&
       !strcmp(fn, "webkit-autoloader-installer_v0.9.1-pre.elf"),
       "C3: the writers' slot is the one written last - the release's, not the first by name (_v0-8-4)");
    put_hex(p, HEX_WK_084);
    pl_gen_bump();
    char *d = pl_payloads_reply("/api/payloads");
    free(d);
    wait_idle(5000);
    pl_gen_bump();
    d = pl_payloads_reply("/api/payloads");
    dump("c404", d);
    ok(entry_has(d, "\"slot\":\"webkit-autoloader-installer_v0-9-1-pre\"", "\"primary\":true") &&
       entry_has(d, "\"slot\":\"webkit-autoloader-installer_v0-8-4\"", "\"primary\":false"),
       "C3: /api/payloads marks the same slot primary - the one written last");
    ok(entry_has(d, "\"slot\":\"webkit-autoloader-installer_v0-8-4\"", "\"rv\":\"v0.8.4\",\"vf\":\"known\"") &&
       entry_has(d, "\"n\":\"webkit-autoloader-installer.elf\"", "\"rv\":\"v0.8.4\",\"vf\":\"known\"") &&
       entry_has(d, "\"slot\":\"webkit-autoloader-installer_v0-9-1-pre\"", "\"rv\":\"" WK_PRE "\",\"vf\":\"journal\""),
       "C1: ...and every copy of v0.8.4's bytes in it - our folder's file, its slot - is named v0.8.4 by the table, the release's by its line");
    free(d);
    /* a Run: our folder holds the release - the slot written last has it, and is what starts */
    put_hex(p, HEX_WK_091);
    unlink(q);
    g_lastload[0] = 0;
    int l0 = g_loads;
    r = route(get_payloads_load, "/api/payloads/load?name=webkit-autoloader-installer.elf");
    int c3run = g_loads == l0 + 1 && strstr(g_lastload, "/local/webkit-autoloader-installer_v0-9-1-pre/") &&
                file_is(s84, HEX_WK_084) && has(r, "\"ok\":true");
    ok(c3run, "C3: ...and a Run starts it - the older slot is left as it is, and nothing is staged over it");
    if (!c3run) printf("      loads %d -> %d, loaded %s, answered [%s] %s\n", l0, g_loads, g_lastload, g_status, r);
    proc_clear(); pm_flush(); anon_forget();
    /* the record of a start of v0.8.4's bytes names them so */
    pl_ran_write("webkit-autoloader-installer", SHA_WK_084, s84, "run");
    pl_gen_bump();
    d = pl_payloads_reply("/api/payloads");
    ok(entry_has(d, "\"n\":\"webkit-autoloader-installer\",\"sha\":\"" SHA_WK_084 "\"", "\"rv\":\"v0.8.4\""),
       "C1: ...and so is the ran record of a start of those bytes");
    free(d);
    snprintf(dir, sizeof(dir), "%s/webkit-autoloader-installer", PL_RAN_DIR); unlink(dir);
    proc_clear(); pm_flush(); anon_forget();
    /* ---- C1, writing: apply, place and record write the table's name over a tag that contradicts it ---- */
    put_hex(p, HEX_WK_084);
    log_reset();
    r = route(pl_route_apply, "/api/payloads/apply?name=webkit-autoloader-installer.elf&tag=" WK_PRE "&by=pc&host=PC1&sha=" SHA_WK_084);
    readf(q, note, sizeof(note));
    ok(has(r, "\"ok\":true") && has(r, "\"tag\":\"v0.8.4\"") && has(note, "v0.8.4\n" SHA_WK_084 "\nby=pc;host=PC1") &&
       pl_journal_name(SHA_WK_084, v, sizeof(v)) && !strcmp(v, "v0.8.4") && has(g_log, "came named " WK_PRE),
       "C1: apply of v0.8.4's bytes under the release's tag records them as v0.8.4 - the note, the journal line, the answer, the log");
    put_hex(p, HEX_WK_091);
    r = route(pl_route_apply, "/api/payloads/apply?name=webkit-autoloader-installer.elf&tag=" WK_PRE "&by=pc&sha=" SHA_WK_091);
    readf(q, note, sizeof(note));
    ok(has(r, "\"tag\":\"" WK_PRE "\"") && has(note, WK_PRE "\n" SHA_WK_091 "\nby=pc"),
       "C1: ...the release under its own tag is recorded as it came (control)");
    {
        char inc[900], src[900];
        snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
        snprintf(src, sizeof(src), "%s/wk84.elf", inc); put_hex(src, HEX_WK_084);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=webkit-autoloader-installer.elf&tag=" WK_PRE "&by=phone", src);
        r = route(pl_route_place, rq);
        readf(q, note, sizeof(note));
        ok(has(r, "\"ok\":true") && has(note, "v0.8.4\n" SHA_WK_084 "\nby=phone") &&
           pl_journal_name(SHA_WK_084, v, sizeof(v)) && !strcmp(v, "v0.8.4"),
           "C1: ...a phone's place of them under that tag records v0.8.4 too");
    }
    pl_journal_add(SHA_WK_084, "webkit-autoloader-installer", "pc", WK_PRE);
    r = route(pl_route_record, "/api/payloads/record?sha=" SHA_WK_084 "&tag=" WK_PRE "&name=webkit-autoloader-installer.elf&by=pc");
    ok(has(r, "\"ok\":true") && pl_journal_name(SHA_WK_084, v, sizeof(v)) && !strcmp(v, "v0.8.4"),
       "C1: ...and a PC that teaches the console that name is recorded the table's");
    r = route(pl_route_record, "/api/payloads/record?sha=" SHA_X_UNK2 "&tag=v-taught&name=x2.elf&by=pc");
    ok(has(r, "\"ok\":true") && pl_journal_name(SHA_X_UNK2, v, sizeof(v)) && !strcmp(v, "v-taught"),
       "C1: ...while bytes the table does not know are recorded as they are taught (control)");
    /* ---- C1 (4.0.4): ONLY A NAME THAT RANKS AGAINST THE CLAIM CONTRADICTS IT. PAYLOAD_KNOWN calls ViceTuner's
       v1.11 file "latest", its project's own tag; read as a contradiction, a console that journaled those bytes v1.11 said
       "latest", against which no newer release ranks, and its row offered v2.4.4 no more ---- */
    {
        char vq[900], tb[160];
        snprintf(vq, sizeof(vq), "%s/.gtavi.unlockfps.ver", PB_DIR);
        put(vq, "v1.11\n" SHA_VT_111 "\nby=pc;host=PC1");
        pb_version_of("gtavi.unlockfps", SHA_VT_111, v, sizeof(v), &vf);
        ok(!strcmp(v, "v1.11") && !strcmp(vf, "note"),
           "C1: a table name with no number in it (\"latest\") contradicts no note - v1.11 stands (vf note)");
        pl_journal_add(SHA_VT_111, "gtavi.unlockfps", "pc", "v1.11");
        pb_version_of("gtavi.unlockfps", SHA_VT_111, v, sizeof(v), &vf);
        ok(!strcmp(v, "v1.11") && !strcmp(vf, "journal"), "C1: ...nor a journal line (vf journal)");
        known_version_of(SHA_VT_111, v, sizeof(v));
        ok(!strcmp(v, "v1.11"), "C1: ...nor in known_version_of, the boot keep's known_v");
        log_reset();
        pl_tag_for_bytes(SHA_VT_111, "v1.11", tb, sizeof(tb), "test");
        r = route(pl_route_record, "/api/payloads/record?sha=" SHA_VT_111 "&tag=v1.11&name=gtavi.unlockfps.elf&by=pc");
        ok(!strcmp(tb, "v1.11") && has(r, "\"ok\":true") && pl_journal_name(SHA_VT_111, v, sizeof(v)) && !strcmp(v, "v1.11")
           && !has(g_log, "came named"),
           "C1: ...and a press that names those bytes v1.11 is recorded v1.11, not \"latest\"");
        pl_journal_add(SHA_VT_111, "gtavi.unlockfps", "pc", "latest");
        pb_version_of("gtavi.unlockfps", SHA_VT_111, v, sizeof(v), &vf);
        ok(!strcmp(v, "latest") && !strcmp(vf, "journal"), "C1: ...and the table's own word is believed as ever (control)");
        unlink(vq);
    }
    /* ---- C1 (4.0.4): ...BUT A CLAIM WITH NO NUMBER GIVES WAY TO A TABLE NAME WITH ONE - the other way round. A note or a
       journal line "latest" over bytes PAYLOAD_KNOWN calls v2.4.4 left the console saying a word nothing ranks against,
       where its own table had the version; "nightly" over nightly-2026-12-04 the same ---- */
    {
        char vq[900], tb[160];
        snprintf(vq, sizeof(vq), "%s/.gtavi.unlockfps.ver", PB_DIR);
        put(vq, "latest\n" SHA_VT_244 "\nby=pc;host=PC1");
        pb_version_of("gtavi.unlockfps", SHA_VT_244, v, sizeof(v), &vf);
        ok(!strcmp(v, "v2.4.4") && !strcmp(vf, "known"),
           "C1: a note \"latest\" over bytes the table calls v2.4.4 gives way to the table's name (vf known)");
        pl_journal_add(SHA_VT_244, "gtavi.unlockfps", "pc", "latest");
        pb_version_of("gtavi.unlockfps", SHA_VT_244, v, sizeof(v), &vf);
        ok(!strcmp(v, "v2.4.4") && !strcmp(vf, "known"), "C1: ...and so does a journal line \"latest\"");
        known_version_of(SHA_VT_244, v, sizeof(v));
        ok(!strcmp(v, "v2.4.4"), "C1: ...in known_version_of too, the boot keep's known_v");
        log_reset();
        pl_tag_for_bytes(SHA_VT_244, "latest", tb, sizeof(tb), "test");
        r = route(pl_route_record, "/api/payloads/record?sha=" SHA_VT_244 "&tag=latest&name=gtavi.unlockfps.elf&by=pc");
        ok(!strcmp(tb, "v2.4.4") && has(r, "\"ok\":true") && pl_journal_name(SHA_VT_244, v, sizeof(v)) && !strcmp(v, "v2.4.4")
           && has(g_log, "came named latest"),
           "C1: ...and a press that names those bytes \"latest\" is recorded v2.4.4, said in the log");
        pl_journal_add(SHA_N04, "nightlyx", "pc", "nightly");
        pb_version_of("nightlyx", SHA_N04, v, sizeof(v), &vf);
        pl_tag_for_bytes(SHA_N04, "nightly", tb, sizeof(tb), "test");
        ok(!strcmp(v, "nightly-2026-12-04") && !strcmp(vf, "known") && !strcmp(tb, "nightly-2026-12-04"),
           "C1: \"nightly\" over bytes the table calls nightly-2026-12-04 is the table's name, read and recorded");
        pl_journal_add(SHA_RV_12, "rvx", "pc", "v1.0");
        pb_version_of("rvx", SHA_RV_12, v, sizeof(v), &vf);
        pl_tag_for_bytes(SHA_RV_12, "v1.0", tb, sizeof(tb), "test");
        ok(!strcmp(v, "v1.2") && !strcmp(vf, "known") && !strcmp(tb, "v1.2"),
           "C1: ...while v1.0 over bytes the table calls v1.2 gives way as ever (control)");
        unlink(vq);
    }
    /* tidy: the copies and records of this block go */
    snprintf(dir, sizeof(dir), "%s/data/pldmgr/payloads/local/webkit-autoloader-installer_v0-8-4", ROOTDIR); rmtree(dir);
    snprintf(dir, sizeof(dir), "%s/data/pldmgr/payloads/local/webkit-autoloader-installer_v0-9-1-pre", ROOTDIR); rmtree(dir);
    snprintf(dir, sizeof(dir), "%s/data/pldmgr/payloads/local/webkit-autoloader-installer", ROOTDIR); rmtree(dir);
    snprintf(dir, sizeof(dir), "%s/webkit-autoloader-installer", PL_RAN_DIR); unlink(dir);
    unlink(p); unlink(q); unlink(al);
    pl_gen_bump();
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    /* the bundle */
    static const char *const *HX[5];
    const char *hx[5] = { HEX_B_SMP, HEX_B_FTP, HEX_B_INST, HEX_B_KST, HEX_B_P4M };
    (void)HX;
    static const char *NM[5] = { "shadowmount", "ftpsrv", "pms-installer", "kstuff", "ps4mount" };
    static const char *FN[5] = { "shadowmountplus.elf", "ftpsrv.elf", "pms-installer.elf", "kstuff.elf", "ps4mount.elf" };
    static const int PORT[5] = { 10101, 2121, 0, 0, 8770 }, AUTO[5] = { 1, 1, 0, 0, 0 };
    for (int i = 0; i < 5; i++) {
        size_t n = unhex(hx[i], g_blob[i]);
        PAYLOAD_BUNDLE[i].name = NM[i]; PAYLOAD_BUNDLE[i].filename = FN[i];
        PAYLOAD_BUNDLE[i].port = PORT[i]; PAYLOAD_BUNDLE[i].autostart = AUTO[i]; PAYLOAD_BUNDLE[i].udp = 0;
        PAYLOAD_BUNDLE[i].data = g_blob[i]; PAYLOAD_BUNDLE[i].end = g_blob[i] + n;
    }
    /* the folders */
    mkdirs(PB_DIR); mkdirs(HB_DIR); mkdirs(TAKEN_DIR); mkdirs(HOMEBREW_DIR);
    char p[900], q[900], buf[8192];
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local", ROOTDIR); mkdirs(p);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/.layout", ROOTDIR); put(p, "2\n");
    /* Payload Manager */
    {
        int ls = socket(AF_INET, SOCK_STREAM, 0), one = 1;
        setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
        struct sockaddr_in a; memset(&a, 0, sizeof(a));
        a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001);
        bind(ls, (struct sockaddr *)&a, sizeof(a)); listen(ls, 16);
        socklen_t al = sizeof(a); getsockname(ls, (struct sockaddr *)&a, &al);
        g_pm_port = ntohs(a.sin_port);
        static int lsv; lsv = ls;
        pthread_t t; pthread_create(&t, NULL, pm_thread, &lsv); pthread_detach(t);
    }

    /* ================= the sha cache (A4) ================= */
    fp_start();
    for (int i = 0; i < 100 && !fp_idle_once(); i++) usleep(10000);
    ok(fp_idle_once(), "the hashing worker starts and goes idle once");
    snprintf(p, sizeof(p), "%s/a.elf", PB_DIR); put_hex(p, HEX_NEW_FTP);
    char sha[72];
    ok(fp_sha_now(p, sha) && !strcmp(sha, SHA_NEW_FTP), "fp_sha_now hashes a miss at once - a decider never waits");
    snprintf(q, sizeof(q), "%s/b.elf", PB_DIR); put_hex(q, HEX_OLD_SMP);
    ok(!fp_sha(q, sha) && !sha[0], "fp_sha never hashes: a reader gets \"\" and the file is queued");
    ok(wait_idle(3000) && fp_sha(q, sha) && !strcmp(sha, SHA_OLD_SMP), "...and the worker names it soon after");
    snprintf(p, sizeof(p), "%s/.shacache", SHOP_DATA_DIR);
    for (int i = 0; i < 100 && !has((readf(p, buf, sizeof(buf)), buf), "/b.elf"); i++) usleep(20000);
    ok(has(buf, SHA_OLD_SMP " ") && has(buf, "/b.elf\n"), ".shacache keeps \"<sha> <size> <mtime> <path>\" lines");
    put_hex(q, HEX_X_UNK);
    ok(!fp_sha(q, sha), "a file that changed is never named by its old sha");
    wait_idle(3000);
    snprintf(q, sizeof(q), "%s/c.elf", PB_DIR); put_hex(q, HEX_B_KST);
    fp_put(q, SHA_NEW_SMP);   /* a lie, to prove the writer's word is what the cache keeps */
    ok(fp_sha(q, sha) && !strcmp(sha, SHA_NEW_SMP), "fp_put records a writer's sha, so the next read does not hash");
    unlink(q);
    /* two writes in one second, same size: the inode and nanoseconds tell them apart */
    /* replaced the way every writer here replaces a file - a .part renamed into place, a new inode -
       with the same size, in the same second (a Windows folder's timestamps cannot be trusted to
       the nanosecond, so the inode is what this proves) */
    snprintf(q, sizeof(q), "%s/d.elf", PB_DIR); put_hex(q, HEX_OLD_SMP);
    fp_sha_now(q, sha);
    {
        char tmpf[900]; snprintf(tmpf, sizeof(tmpf), "%s/d.elf.part-1-1", PB_DIR);
        put_hex(tmpf, HEX_NEW_SMP);           /* 15 bytes either way */
        struct stat o; stat(q, &o);
        unlink(q); rename(tmpf, q);
        age(q, (long long)o.st_mtime);        /* and the same second */
    }
    ok(fp_sha_now(q, sha) && !strcmp(sha, SHA_NEW_SMP), "a same-size replacement in the same second is never named by the old sha");
    unlink(q);
    /* a file that cannot be read is said once, not on every poll */
    if (geteuid() != 0) {
        /* on WSL's own filesystem: a Windows folder ignores the mode */
        snprintf(q, sizeof(q), "/tmp/pms-pm-%d-noread.elf", (int)getpid()); put_hex(q, HEX_X_UNK); chmod(q, 0);
        for (int i = 0; i < 3; i++) { fp_sha(q, sha); wait_idle(2000); }
        int said = 0;
        for (const char *z = g_log; (z = strstr(z, "noread.elf could not be hashed")); z++) said++;
        ok(said == 1, "a file that cannot be hashed is logged once");
        /* ...and a poll does not queue it again: the worker is kept busy on a 16 MB file first, so
           what the poll put in the queue is still there to be seen - deterministically, not by luck */
        {
            char big[900]; snprintf(big, sizeof(big), "/tmp/pms-pm-%d-big2.bin", (int)getpid());
            FILE *bf = fopen(big, "wb"); char *z = calloc(1, 1 << 20);
            for (int i = 0; i < 16; i++) fwrite(z, 1, 1 << 20, bf);
            fclose(bf); free(z);
            char bs[72]; fp_sha(big, bs);
            int busy = 0;
            for (int i = 0; i < 400 && !(busy = g_fp_working); i++) usleep(1000);
            fp_sha(q, sha);
            int queued = 0;
            pthread_mutex_lock(&g_fp_lock);
            for (int i = 0; i < g_fpq_n; i++) if (!strcmp(g_fpq[i], q)) queued = 1;
            pthread_mutex_unlock(&g_fp_lock);
            ok(busy && !queued, "...and a poll does not queue it again until it changes");
            wait_idle(15000);
            unlink(big);
        }
        chmod(q, 0644); unlink(q);
    }

    /* our own ELF, named by the version inside it (A3 step 0), across a 64 KB boundary */
    {
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/pkg-mutant-shop", ROOTDIR); mkdirs(p);
        snprintf(q, sizeof(q), "%s/PKG-MUTANT-SHOP.elf", p);
        FILE *f = fopen(q, "wb");
        char *junk = calloc(1, 140000);
        memcpy(junk, "\x7f" "ELF", 4);
        memcpy(junk + 1000, "var APP_VERSION=\"x\"", 19);              /* not a version */
        memcpy(junk + 65530, "var APP_VERSION=\"3.99.7\";", 25);        /* straddles 64 KB */
        memcpy(junk + 90000, "var APP_VERSION=\"9.9.9\";", 24);         /* a later one does not win */
        fwrite(junk, 1, 140000, f); fclose(f); free(junk);
        fp_sha(q, sha);
        wait_idle(5000);
        char v[64]; const char *vf = "";
        ok(fp_sha(q, sha), "our own ELF is hashed by the worker");
        pb_version_of("pkg-mutant-shop", sha, v, sizeof(v), &vf);
        ok(!strcmp(v, "3.99.7") && !strcmp(vf, "embedded"),
           "...and named by the first APP_VERSION it carries, found across a chunk boundary");
        snprintf(q, sizeof(q), "%s/data/pldmgr/payloads/local/pms2", ROOTDIR); mkdirs(q);
        snprintf(q, sizeof(q), "%s/data/pldmgr/payloads/local/pms2/PKG-MUTANT-SHOP.elf", ROOTDIR);
        put(q, "\x7f" "ELF a build with no version in it");
        fp_sha(q, sha); wait_idle(5000); fp_sha(q, sha);
        pb_version_of("pkg-mutant-shop", sha, v, sizeof(v), &vf);
        ok(!v[0] && !strcmp(vf, "embedded"), "a copy of ours with no version string reads embedded and unnamed");
        unlink(q);
    }

    /* ================= the journal (B3) ================= */
    {
        char v[160];
        ok(pl_journal_add(SHA_OLD_P4M, "ps4mount", "pc", "v0.5.1") == 0 &&
           pl_journal_name(SHA_OLD_P4M, v, sizeof(v)) && !strcmp(v, "v0.5.1"), "a journal line names a sha");
        pl_journal_add(SHA_OLD_P4M, "ps4mount", "pc", "v0.5.1-renamed");
        ok(pl_journal_name(SHA_OLD_P4M, v, sizeof(v)) && !strcmp(v, "v0.5.1-renamed"), "...and the newest line wins");
        ok(pl_journal_add(SHA_X_UNK, "x", "pc", "") != 0, "a line that names nothing is not written");
        /* a power cut in the middle of an append */
        snprintf(p, sizeof(p), "%s/.known", PB_DIR);
        FILE *f = fopen(p, "ab"); fprintf(f, "%s x pc 17 1.7be", SHA_X_UNK); fclose(f);
        ok(pl_journal_add(SHA_NEW_SMP, "shadowmountplus", "console", "1.1") == 0, "the next append works");
        ok(!pl_journal_name(SHA_X_UNK, v, sizeof(v)), "...and the line the power cut left unfinished names nothing");
        readf(p, buf, sizeof(buf));
        ok(!has(buf, "1.7be") && has(buf, SHA_NEW_SMP " shadowmountplus console "), "...it is gone from the file, and the new line is whole");
        /* ...and when it cannot be cut off, nothing is added: an LF after it would make it a record */
        f = fopen(p, "ab"); fprintf(f, "%s x pc 18 1.7be", SHA_X_UNK); fclose(f);
        g_ftruncate_fail = 1;
        ok(pl_journal_add(SHA_NEW_FTP, "ftpsrv", "pc", "2.2") != 0, "a torn line that cannot be cut off refuses the append");
        g_ftruncate_fail = 0;
        readf(p, buf, sizeof(buf));
        { size_t bl = strlen(buf);
          ok(bl > 5 && !strcmp(buf + bl - 5, "1.7be") && !has(buf, " ftpsrv pc ") && !pl_journal_name(SHA_X_UNK, v, sizeof(v)),
             "...the tail is left unfinished, never completed into a line that names those bytes"); }
        ok(pl_journal_add(SHA_NEW_FTP, "ftpsrv", "pc", "2.2") == 0 && pl_journal_name(SHA_NEW_FTP, v, sizeof(v)) &&
           !strcmp(v, "2.2") && !pl_journal_name(SHA_X_UNK, v, sizeof(v)), "...and once it can be cut, it is, and the append goes in");
        /* past 400 lines, the newest 300 */
        for (int i = 0; i < 405; i++) {
            char s2[72], tg[32];
            snprintf(s2, sizeof(s2), "%064x", i + 1);
            snprintf(tg, sizeof(tg), "t%d", i);
            pl_journal_add(s2, "bulk", "pc", tg);
        }
        int lines = 0;
        long len = 0;
        char *doc = slurp(p, &len);
        for (long i = 0; doc && i < len; i++) if (doc[i] == '\n') lines++;
        char s404[72]; snprintf(s404, sizeof(s404), "%064x", 405);
        char s1[72]; snprintf(s1, sizeof(s1), "%064x", 1);
        ok(lines <= 400 && lines >= 300 && pl_journal_name(s404, v, sizeof(v)) && !strcmp(v, "t404") &&
           !pl_journal_name(s1, v, sizeof(v)), "past 400 lines the newest 300 are kept");
        free(doc);
        unlink(p);
        pl_journal_add(SHA_OLD_P4M, "ps4mount", "pc", "v0.5.1");
    }

    /* ================= ran records (A5) and recovery (G5.5) ================= */
    {
        pms_ran r;
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/shadowmountplus/shadowmountplus.elf", ROOTDIR);
        ok(pl_ran_write("shadowmountplus", SHA_B_SMP, p, "boot") == 0 && pl_ran_read("shadowmountplus", &r) &&
           !strcmp(r.sha, SHA_B_SMP) && !strcmp(r.by, "boot") && pms_ran_now(&r, tls_boot_mark(), pl_uptime_s()),
           "a ran record is written whole and reads as this boot's");
        ok(pl_ran_write("../x", SHA_B_SMP, p, "boot") != 0 && pl_ran_write("y", SHA_B_SMP, p, "bad!") != 0,
           "...and a stem that is a path, or a starter A5 does not name, is not written");
        /* a power cut between the unlink and the rename */
        snprintf(p, sizeof(p), "%s/.known", PB_DIR);
        readf(p, buf, sizeof(buf));
        unlink(p);
        snprintf(q, sizeof(q), "%s/.known.part-5-1", PB_DIR); put(q, buf);
        snprintf(q, sizeof(q), "%s/.known.part-6-1", PB_DIR); put(q, "a line with no LF");
        pl_recover_dir(PB_DIR, ".known", 0);
        char v[160];
        ok(exists(p) && pl_journal_name(SHA_OLD_P4M, v, sizeof(v)), "a journal left as its .part is put back");
        snprintf(q, sizeof(q), "%s/.known.part-6-1", PB_DIR);
        ok(!exists(q), "...and a .part that is not whole is removed");
        snprintf(p, sizeof(p), "%s/ran/ftpsrv", SHOP_DATA_DIR);
        snprintf(q, sizeof(q), "%s/ran/ftpsrv.part-9-9", SHOP_DATA_DIR);
        put(q, "sha=" SHA_B_FTP "\npath=/data/x.elf\nboot=1\nup=1\nat=1\nby=boot\n");
        pl_recover_dir(SHOP_DATA_DIR "/ran", NULL, 2);
        ok(exists(p) && !exists(q), "a ran record left as its .part is put back too");
        unlink(p);
        snprintf(q, sizeof(q), "%s/x.elf.part-123-4", PB_DIR); put(q, "x");
        snprintf(p, sizeof(p), "%s/keep.part-abc", PB_DIR); put(p, "x");
        pl_sweep_parts(PB_DIR);
        ok(!exists(q) && exists(p), "a copy this app never finished is swept, and nothing else");
        unlink(p);
    }

    /* ================= naming by bytes (A3) ================= */
    {
        char v[160]; const char *vf = "";
        pb_version_of("ps4mount", SHA_OLD_P4M, v, sizeof(v), &vf);
        ok(!strcmp(v, "v0.5.1") && !strcmp(vf, "journal"), "the journal names first");
        snprintf(p, sizeof(p), "%s/.ftpsrv.ver", PB_DIR);
        put(p, "2.1\n" SHA_NEW_FTP "\nby=pc;host=PC1");
        pb_version_of("ftpsrv", SHA_NEW_FTP, v, sizeof(v), &vf);
        ok(!strcmp(v, "2.1") && !strcmp(vf, "note"), "...then a note whose sha line names those bytes");
        pb_version_of("shadowmountplus", SHA_OLD_SMP, v, sizeof(v), &vf);
        ok(!strcmp(v, "0.9") && !strcmp(vf, "known"), "...then PAYLOAD_KNOWN");
        pb_version_of("kstuff", SHA_B_KST, v, sizeof(v), &vf);
        ok(!strcmp(v, "v1.11") && !strcmp(vf, "bundle"), "...then the bundle's own sha");
        snprintf(p, sizeof(p), "%s/.kstuff.ver", PB_DIR); put(p, "v1.12");
        pb_version_of_ex("kstuff", SHA_X_UNK, 1, v, sizeof(v), &vf, NULL, 0);
        ok(!strcmp(v, "v1.12") && !strcmp(vf, "note1"), "...then a legacy note beside PB_DIR's own file");
        pb_version_of("kstuff", SHA_X_UNK, v, sizeof(v), &vf);
        ok(!v[0] && !vf[0], "...which speaks for no other copy");
        unlink(p);
        snprintf(p, sizeof(p), "%s/.ftpsrv.ver", PB_DIR); unlink(p);
    }

    /* ================= the boot keep rule (B4) ================= */
    {
        char ps[72], word[24], tag[160], note[600];
        const pb_entry_t *smp = &PAYLOAD_BUNDLE[0], *ins = &PAYLOAD_BUNDLE[2];
        snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); unlink(p);
        snprintf(q, sizeof(q), "%s/.shadowmountplus.ver", PB_DIR); unlink(q);
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        readf(q, note, sizeof(note));
        ok(!strcmp(word, "shipped") && !strcmp(ps, SHA_B_SMP) && has(note, "1.0\n" SHA_B_SMP "\nby=bundle"),
           "no file: the bundle is written, noted by=bundle");
        put_hex(p, HEX_NEW_SMP);
        put(q, "1.1\n" SHA_NEW_SMP "\nby=pc;host=PC1");
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        readf(q, note, sizeof(note));
        ok(!strcmp(word, "kept") && !strcmp(tag, "1.1") && !strcmp(ps, SHA_NEW_SMP) && has(note, "by=pc;host=PC1"),
           "a newer delivered file is KEPT, and the press's note survives the boot");
        put_hex(p, HEX_OLD_SMP);
        put(q, "0.9\n" SHA_OLD_SMP "\nby=pc");
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "shipped") && !strcmp(ps, SHA_B_SMP), "an older one gets the bundle");
        put_hex(p, HEX_X_UNK);
        put(q, "\n" SHA_X_UNK "\nby=phone");
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "kept") && !strcmp(ps, SHA_X_UNK), "a phone place with no tag is kept - an unknown version is never replaced by a guess");
        unlink(q);
        put_hex(p, HEX_X_UNK);
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "shipped") && !strcmp(ps, SHA_B_SMP), "an unknown file nobody delivered gets the bundle");
        /* the slot is newer: adopted */
        unlink(p); unlink(q);
        slot("shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP);
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        readf(q, note, sizeof(note));
        char got[64]; readf(p, got, sizeof(got));
        ok(!strcmp(word, "adopted") && !strcmp(ps, SHA_NEW_SMP) && has(note, "\nby=slot") && !memcmp(got + 4, "smp-new-1.1", 11),
           "a newer slot is ADOPTED into PB_DIR, noted by=slot");
        /* a delivered PB_DIR copy newer than the slot is staged into it - with the permission */
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        put_hex(p, HEX_NEW_SMP); put(q, "1.1\n" SHA_NEW_SMP "\nby=pc");
        char sp[900]; slot_path("shadowmountplus", "shadowmountplus.elf", sp, sizeof(sp));
        pb_keep_row(smp, 0, ps, word, sizeof(word), tag, sizeof(tag));
        readf(sp, got, sizeof(got));
        ok(!memcmp(got + 4, "smp-old-0.9", 11), "without the autostart permission no slot changes");
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        readf(sp, got, sizeof(got));
        ok(!memcmp(got + 4, "smp-new-1.1", 11), "with it, bytes a press delivered are staged into the older slot");
        /* a copy the boot wrote never changes a slot */
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        unlink(p); unlink(q);
        pb_keep_row(smp, 1, ps, word, sizeof(word), tag, sizeof(tag));
        readf(sp, got, sizeof(got));
        ok(!strcmp(word, "shipped") && !memcmp(got + 4, "smp-old-0.9", 11),
           "the bundle the boot wrote never upgrades the owner's slot (H31)");
        /* our own build's parts are always this build's */
        snprintf(p, sizeof(p), "%s/pms-installer.elf", PB_DIR); put_hex(p, HEX_OLD_INST);
        snprintf(q, sizeof(q), "%s/.pms-installer.ver", PB_DIR); put(q, "9.9\n" SHA_OLD_INST "\nby=pc");
        pb_keep_row(ins, 1, ps, word, sizeof(word), tag, sizeof(tag));
        ok(!strcmp(word, "shipped") && !strcmp(ps, SHA_B_INST), "an old pms-installer gets this build's, whatever its note says");
    }

    /* ================= the /api/payloads document (A1) ================= */
    {
        /* PB_DIR: the bundle's ftpsrv replaced by a delivered 2.1, a downloaded y.elf */
        snprintf(p, sizeof(p), "%s/ftpsrv.elf", PB_DIR); put_hex(p, HEX_NEW_FTP);
        snprintf(p, sizeof(p), "%s/.ftpsrv.ver", PB_DIR); put(p, "2.1\n" SHA_NEW_FTP "\nby=pc;host=PC1");
        snprintf(p, sizeof(p), "%s/y.elf", PB_DIR); put_hex(p, HEX_X_UNK);
        /* two slots of ShadowMountPlus, the autoloaded one the primary; a layout-1 pldmgr */
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        slot("smp-copy", "ShadowMountPlus-1.1.elf", HEX_NEW_SMP);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/pldmgr", ROOTDIR); mkdirs(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/pldmgr/pldmgr_v0.6.3.elf", ROOTDIR); put_hex(p, HEX_X_UNK);
        snprintf(p, sizeof(p), "%s/data/pldmgr/autoload.txt", ROOTDIR);
        put(p, "!5000\nlocal/nanodns\nlocal/smp-copy\nlocal/pkg-mutant-shop\n");
        /* a ran record, a TAKEN note, a kept package, installed titles (one twice), an app folder */
        slot_path("smp-copy", "ShadowMountPlus-1.1.elf", q, sizeof(q));
        pl_ran_write("shadowmountplus", SHA_NEW_SMP, q, "autoload");
        snprintf(p, sizeof(p), "%s/.ppsa99810.ver", TAKEN_DIR);
        put(p, "v0.9.8\n" SHA_OLD_P4M "\nby=console;eboot=" SHA_NEW_FTP);
        {
            /* a PS4-format package: \x7FCNT, one entry (param.sfo at 0xC0) whose APP_VER is 01.05 */
            /* (4.0.0) 0x430 bytes at least - a whole CNT header, which the shared reader
               (pms_pkg_facts) asks for before it reads an entry */
            unsigned char hdr[0x430]; memset(hdr, 0, sizeof(hdr));
            memcpy(hdr, "\x7F" "CNT", 4);
            hdr[0x13] = 1;                              /* one entry */
            hdr[0x1B] = 0x80;                           /* the entry table at 0x80 */
            memcpy(hdr + 0x40, "IV0000-BGEN00071_00-RARCHCOREINST000", 36);
            hdr[0x82] = 0x10;                           /* entry id 0x1000: param.sfo */
            hdr[0x80 + 19] = 0xC0;                      /* at 0xC0 */
            hdr[0x80 + 23] = 0x34;                      /* 0x34 bytes */
            unsigned char *sf = hdr + 0xC0;
            memcpy(sf, "\0PSF", 4); sf[4] = 1; sf[5] = 1;
            sf[8] = 0x24; sf[12] = 0x2C; sf[16] = 1;    /* key table, data table, one key */
            sf[0x14 + 2] = 0x04; sf[0x14 + 3] = 0x02;   /* utf-8 string */
            sf[0x14 + 4] = 6; sf[0x14 + 8] = 8;         /* length 6, room 8, data at 0 */
            memcpy(sf + 0x24, "APP_VER", 8);
            memcpy(sf + 0x2C, "01.05", 6);
            snprintf(p, sizeof(p), "%s/RArch.pkg", HB_DIR);
            FILE *f = fopen(p, "wb"); fwrite(hdr, 1, sizeof(hdr), f); fclose(f);
            snprintf(p, sizeof(p), "%s/.rarch.pkg.ver", HB_DIR); put(p, "rarch-v1.22.2-15\n" SHA_B_FTP);
        }
        static const char *AR[3] = { "/user/app/PPSA99810", "/mnt/ext1/user/app/PPSA99810", "/user/app/CUSA00001" };
        for (int i = 0; i < 3; i++) { snprintf(p, sizeof(p), "%s%s", ROOTDIR, AR[i]); mkdirs(p); }
        snprintf(p, sizeof(p), "%s/user/app/PPSA99810/app.pkg", ROOTDIR); put(p, "data");
        snprintf(p, sizeof(p), "%s/mnt/ext1/user/app/PPSA99810/app.pkg", ROOTDIR); put(p, "data");
        snprintf(p, sizeof(p), "%s/user/app/CUSA00001/mount.lnk", ROOTDIR); put(p, "");
        snprintf(p, sizeof(p), "%s/PPSA99810", HOMEBREW_DIR); mkdirs(p);
        snprintf(p, sizeof(p), "%s/PPSA99810/eboot.bin", HOMEBREW_DIR); put(p, "eboot-bytes");
        /* what runs */
        proc_clear();
        proc_add("shadowmountplus.elf", 104); proc_add("OmniPad-PS5.elf", 300); proc_add("payload.elf", (int)getpid());
        g_ports_open[0] = 2121;
        pm_flush();
        const char *ask = "/api/payloads?stems=omnipad,hyperhen,OmniPad-PS5-1.0.4&tids=PPSA99810,CUSA99999";
        /* THE WORKER IS KEPT BUSY first (a file with no end in sight, made of a hole, at its pace of a chunk a
           millisecond), so the answer below is built while names are still pending - deterministically, not by
           luck: it is cut to nothing once the answer has been looked at, however long that took. */
        char big1[900]; snprintf(big1, sizeof(big1), "/tmp/pms-pm-%d-big.bin", (int)getpid());
        {
            char bs[72];
            FILE *bf = fopen(big1, "wb");
            if (ftruncate(fileno(bf), (off_t)64 << 30)) {}
            fclose(bf);
            fp_sha(big1, bs);
            for (int i = 0; i < 1000 && !g_fp_working; i++) usleep(2000);
        }
        char *d1 = pl_payloads_reply(ask);
        dump("first", d1);
        ok(d1 && has(d1, "\"api\":2") && has(d1, "\"usig\":\"\""),
           "the first answer is api:2, and its usig is \"\" while files are still being named");
        ok(fp_pending() > 0, "...because the reply queued them rather than hashing on the accept loop");
        if (truncate(big1, 0)) {}
        unlink(big1);
        wait_idle(15000);
        char *d2 = pl_payloads_reply(ask);
        dump("second", d2);
        ok(d2 && !has(d2, "\"usig\":\"\"") && has(d2, "\"fp_pending\":0"), "once named, usig is set");
        /* ?sig= */
        char sg[40] = {0};
        const char *sgp = d2 ? strstr(d2, "\"sig\":\"") : NULL;
        if (sgp) snprintf(sg, sizeof(sg), "%.16s", sgp + 7);
        char ask2[400]; snprintf(ask2, sizeof(ask2), "%s&sig=%s", ask, sg);
        char *d3 = pl_payloads_reply(ask2);
        dump("unchanged", d3);
        ok(d3 && has(d3, "\"unchanged\":true") && strlen(d3) < 160, "?sig= with the same signature answers unchanged:true, nothing else");
        free(d1); free(d2); free(d3);
        /* a change moves sig and usig */
        snprintf(p, sizeof(p), "%s/.ppsa99810.ver", TAKEN_DIR); put(p, "v1.5.4\n" SHA_OLD_P4M "\nby=pc");
        pl_gen_bump();
        char *d4 = pl_payloads_reply(ask2);
        dump("changed", d4);
        ok(d4 && !has(d4, "\"unchanged\":true") && has(d4, "\"v\":\"v1.5.4\""), "a new TAKEN note moves the signature and is in the next answer");
        free(d4);
        /* a game on screen */
        snprintf(g_fake_tid, sizeof(g_fake_tid), "FAKE77031");
        char *d5 = pl_payloads_reply(ask);
        dump("game", d5);
        ok(d5 && has(d5, "\"game\":\"FAKE77031\""), "a folder app on screen is the console's game (any non-system big app)");
        free(d5);
        snprintf(g_fake_tid, sizeof(g_fake_tid), "NPXS40000");
        char *d6 = pl_payloads_reply(ask);
        ok(d6 && has(d6, "\"game\":\"\""), "...and a system app is not");
        free(d6);
        g_fake_tid[0] = 0;
    }

    /* ================= the A2 signature, and a file replaced in the same second ================= */
    {
        char s1[24], s2[24];
        pl_payloads_sig(s1, sizeof(s1));
        pl_payloads_sig(s2, sizeof(s2));
        ok(strlen(s1) == 16 && !strcmp(s1, s2), "payloads_sig: 16 hex, the same while nothing changed");
        pl_gen_bump();
        pl_payloads_sig(s2, sizeof(s2));
        ok(strcmp(s1, s2) != 0, "...and a writer's generation moves it at once");
        /* THE SAME SIZE, THE SAME SECOND, OTHER BYTES, put in place the way every writer replaces a
           file (a .part renamed over it). The memo must not keep the old sha for ever. */
        snprintf(p, sizeof(p), "%s/ps4mount.elf", PB_DIR); put_hex(p, HEX_OLD_P4M);
        fp_sha_now(p, sha); pl_gen_bump();
        char *a0 = pl_payloads_reply("/api/payloads");
        ok(entry_has(a0, "\"n\":\"ps4mount.elf\"", SHA_OLD_P4M), "ps4mount.elf is reported by its bytes");
        free(a0);
        {
            char tmpf[900]; snprintf(tmpf, sizeof(tmpf), "%s/ps4mount.elf.part-1-9", PB_DIR);
            put_hex(tmpf, HEX_B_P4M);                    /* 19 bytes either way */
            struct stat o; stat(p, &o);
            unlink(p); rename(tmpf, p);
            age(p, (long long)o.st_mtime);
        }
        usleep(3200000);                                /* the signature's own 3 s memo */
        char *a1 = pl_payloads_reply("/api/payloads");
        free(a1);
        wait_idle(5000);
        char *a2 = pl_payloads_reply("/api/payloads");
        ok(entry_has(a2, "\"n\":\"ps4mount.elf\"", SHA_B_P4M),
           "...and after a same-size rewrite in the same second, by its new bytes (A2 folds inode and nanoseconds)");
        free(a2);
        unlink(p);
        pl_gen_bump();
    }

    /* ================= busy, and how long a finished job is shown ================= */
    {
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 3; g_job.state = JOB_DOWNLOAD;
        pthread_mutex_unlock(&g_job_mtx);
        ok(pl_console_busy(0) == 1 && pl_console_busy(1) == 0,
           "busy counts a running download - and leaves it out when that job itself asks for a restart (C3.3)");
        dl_job_t jj; memset(&jj, 0, sizeof(jj));
        jj.state = JOB_DONE; jj.ended = (long long)time(NULL) - 60;
        int live1 = pl_phb_job_live(&jj);
        jj.ended = (long long)time(NULL) - 16 * 60;
        ok(live1 && !pl_phb_job_live(&jj), "a finished job is shown for 15 minutes, and not after");
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 4; g_job.state = JOB_DONE; g_job.ended = (long long)time(NULL) - 16 * 60;
        snprintf(g_job.item, sizeof(g_job.item), "old-item");
        pthread_mutex_unlock(&g_job_mtx);
        char *dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":null"), "...so /api/payloads stops reporting it as `job`");
        free(dj);
        pl_route_queue(1);
        ok(!has(g_reply, "console-dl-4"), "...and its queue row is gone");
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ================= Payload Manager unreadable: only what a port can check is asked ================= */
    {
        int keep = g_pm_port;
        g_pm_port = 1;
        pm_flush(); usleep(1700000);
        char *a = pl_payloads_reply("/api/payloads?stems=omnipad");
        dump("pmdown", a);
        free(a);
        g_pm_port = keep;
        pm_flush();
    }

    /* ================= a payload that names no process: running by its own port (0.5.3) ================= */
    {
        proc_clear(); proc_add("payload.elf", 777); pm_flush();      /* OmniPad, as Payload Manager lists it */
        int keep0 = g_ports_open[0];
        g_ports_open[0] = 8095; g_ports_open[1] = 9045;
        g_nprobed = 0;
        char *d = pl_payloads_reply("/api/payloads?stems=omnipad,injtest,hyperhen");
        dump("portonly", d);
        ok(d && has(d, "\"omnipad.elf\"") && has(d, "{\"n\":\"omnipad\",\"pid\":0}"),
           "OmniPad, which Payload Manager lists as payload.elf, runs by its own port: in live and live_x with pid 0");
        int stray = 0;
        for (int i = 0; i < g_nprobed; i++)
            if (g_probed[i] != 8095 && g_probed[i] != 10101 && g_probed[i] != 2121 && g_probed[i] != 8770) stray = 1;
        ok(g_nprobed > 0 && !stray && d && !has(d, "\"injtest.elf\"") && !has(d, "\"hyperhen.elf\""),
           "...and no port is tried but the bundle's and the table's own - never 9045, even where the table names it");
        free(d);
        int seen = 1;
        ok(pl_running_evidence("omnipad", "omnipad", &seen) == 1 && seen == 0,
           "the load and place guards read the same port: running, with no process to restart");
        g_nprobed = 0;
        ok(pl_running_evidence("injtest", "injtest", NULL) == 0 && g_nprobed == 0,
           "...and a 9045 in the table is never connected to, by the guards either");
        g_ports_open[0] = 0;
        char *d2 = pl_payloads_reply("/api/payloads?stems=omnipad");
        dump("portoff", d2);
        ok(d2 && !has(d2, "\"omnipad.elf\"") && pl_running_evidence("omnipad", "omnipad", NULL) == 0,
           "...with 8095 closed it is asked and stopped, for the tile and the guards alike");
        free(d2);
        g_ports_open[0] = keep0; g_ports_open[1] = 0;
        proc_clear(); pm_flush();
    }

    /* ================= a payload proven by a UDP port (4.0.0): taken, and nobody spoken to ================= */
    {
        proc_clear(); proc_add("payload.elf", 777); pm_flush();
        int keep0 = g_ports_open[0], seen = 1;
        g_ports_open[0] = 1010;                                  /* (a connect to it would be answered as well) */
        g_udp_taken = 1010;
        g_nprobed = g_nudp = 0;
        char *d = pl_payloads_reply("/api/payloads?stems=dbgtest,omnipad");
        dump("udpport", d);
        int said = d && has(d, "{\"n\":\"dbgtest\",\"pid\":0}") && has(d, "\"dbgtest.elf\"") && !has(d, "\"omnipad.elf\"");
        free(d);
        int ev = pl_running_evidence("dbgtest", "dbgtest", &seen);
        int tcp = 0, udp = 0;
        for (int i = 0; i < g_nprobed; i++) if (g_probed[i] == 1010) tcp++;
        for (int i = 0; i < g_nudp; i++) { if (g_udp[i] == 1010) udp++; else udp = -999; }
        ok(said && ev == 1 && seen == 0 && udp == 2 && tcp == 0,
           "a debugger inside the system's own process runs while its UDP port is taken - live with pid 0, never started twice, and "
           "no TCP port of it is ever connected to");
        g_udp_taken = 0;
        d = pl_payloads_reply("/api/payloads?stems=dbgtest");
        ok(d && has(d, "\"dbgtest\"") && !has(d, "\"dbgtest.elf\"") && !pl_running_evidence("dbgtest", "dbgtest", NULL),
           "...and is asked about and not running once the port is free");
        free(d);
        g_ports_open[0] = keep0;
        proc_clear(); pm_flush();
    }

    /* ================= A PAYLOAD THAT NAMES ITSELF NOTHING, BY THE PROCESS ITS START MADE (4.0.0) ================= */
    {
        char pb[900], pb2[900], sp[900], rq[1200];
        pms_ran rr;
        snprintf(pb, sizeof(pb), "%s/leotest.elf", PB_DIR); put_hex(pb, HEX_X_UNK);
        snprintf(pb2, sizeof(pb2), "%s/lpztest.elf", PB_DIR); put_hex(pb2, HEX_P_X_UNK);
        g_pm_anon = 1;
        anon_forget(); proc_clear(); pm_flush();
        proc_add("payload.elf", 90);                            /* another program of that name, there before - a shop, say */
        int l0 = g_loads, next0 = g_nextpid, own0;
        const char *r = route(get_payloads_load, "/api/payloads/load?name=leotest.elf");
        char *d0 = pl_payloads_reply("/api/payloads?stems=leotest");
        ok(has(r, "\"ok\":true") && g_loads == l0 + 1 && d0 && !runs(d0, "leotest"),
           "a start alone says nothing: until its process is known the payload is not called running");
        free(d0);
        int mine = anon_wait("leotest", 4000);
        char want[80];
        snprintf(want, sizeof(want), "{\"n\":\"leotest\",\"pid\":%d}", next0);
        char *d = pl_payloads_reply("/api/payloads?stems=leotest,lpztest");
        dump("anon", d);
        ok(mine == next0 && pl_ran_read("leotest", &rr) && rr.pid == next0 && !strcmp(rr.by, "run") && d && has(d, want) &&
           runs(d, "leotest") && !runs(d, "lpztest"),
           "the payload.elf that was not there before is the process of the start: live with its pid, and in the ran record");
        free(d);
        int seen = 1;
        ok(pl_running_evidence("leotest", "leotest", &seen) == 1 && seen == 0,
           "...the load and place guards see it run - with nothing for a restart to stop");
        r = route(get_payloads_load, "/api/payloads/load?name=leotest.elf");
        ok(has(r, "\"already_running\":true") && g_loads == l0 + 1, "...so a second press starts no second one");
        int kills0 = g_kills;
        r = route(pl_route_apply, "/api/payloads/apply?name=leotest&stage=0&restart=1&explicit=1");
        ok(!has(r, "\"restart\":\"started\"") && g_kills == kills0 && proc_there(next0) && proc_there(90),
           "...and nothing is ever stopped by that pid: payload.elf is everybody's name, this shop's too");
        /* another payload started a second later is another process - and each keeps its own */
        usleep(1100000);
        r = route(get_payloads_load, "/api/payloads/load?name=lpztest.elf");
        int other = anon_wait("lpztest", 4000);
        ok(has(r, "\"ok\":true") && other == next0 + 1 && anon_of("leotest") == next0 && pl_ran_read("leotest", &rr) && rr.pid == next0,
           "a second payload started after it has the next process, and the first keeps its own");
        /* the next shop of this boot reads it out of the records; one of another boot means nothing */
        anon_forget();
        d = pl_payloads_reply("/api/payloads?stems=leotest,lpztest");
        ok(d && has(d, want) && runs(d, "lpztest"), "a shop started again in the same boot still knows both");
        free(d);
        pl_ran_read("leotest", &rr); rr.boot -= 300; pl_ran_put("leotest", &rr);
        anon_forget();
        d = pl_payloads_reply("/api/payloads?stems=leotest,lpztest");
        ok(d && !runs(d, "leotest") && runs(d, "lpztest"),
           "...and after a restart of the console a pid of the last boot is nobody's, though a process has it");
        free(d);
        rr.boot += 300; pl_ran_put("leotest", &rr); anon_forget();
        /* it ends: gone from the list, and it stays gone when its pid is given out again */
        proc_del(next0); pm_flush();
        d = pl_payloads_reply("/api/payloads?stems=leotest");
        ok(d && has(d, "\"leotest\"") && !runs(d, "leotest") && !pl_running_evidence("leotest", "leotest", NULL),
           "its process ends (the game is closed): asked about and not running, whatever the record says");
        free(d);
        proc_add("payload.elf", next0); pm_flush();
        d = pl_payloads_reply("/api/payloads?stems=leotest");
        ok(d && !runs(d, "leotest") && anon_of("leotest") == 0,
           "...and a later process that was given the same number is not it");
        free(d);
        /* a PC starts it through Payload Manager itself: it asks this console to apply first, and says so after */
        proc_clear(); proc_add("payload.elf", 90); anon_forget(); pm_flush();
        snprintf(p, sizeof(p), "%s/ran/leotest", SHOP_DATA_DIR); unlink(p);
        r = route(pl_route_apply, "/api/payloads/apply?name=leotest.elf&by=pc&sha=" SHA_X_UNK);
        ok(has(r, "\"ok\":true"), "(a PC's delivery applied)");
        slot_path("leotest", "leotest.elf", sp, sizeof(sp));
        proc_add("payload.elf", 931);
        proc_add("payload.elf", 932);                            /* ...and the program has started one of its own */
        snprintf(rq, sizeof(rq), "/api/payloads/record?ran=1&path=%s&by=pc&sha=" SHA_X_UNK, sp);
        r = route(pl_route_record, rq);
        int theirs = anon_wait("leotest", 4000);
        ok(has(r, "\"ok\":true") && theirs == 931 && pl_ran_read("leotest", &rr) && rr.pid == 931 && !strcmp(rr.by, "pc"),
           "a PC's own start is known the same way - and it is the first process of the two, not one that program started");
        /* started again beside the one that runs, and the second copy ended at once, as these do */
        r = route(pl_route_record, rq);
        anon_forget();
        ok(has(r, "\"ok\":true") && anon_of("leotest") == 931,
           "...a second start that made no process takes nothing away: the next shop still knows the one that runs");
        /* ...AND ONE THAT LIVED FOR A MOMENT - long enough to be seen - takes nothing away either, and what it was started from
           is not what runs */
        usleep(3300000);                                         /* (the first one's watch is long over) */
        put_hex(pb, HEX_X_UNK2);
        r = route(pl_route_apply, "/api/payloads/apply?name=leotest.elf&by=pc&sha=" SHA_X_UNK2);
        proc_add("payload.elf", 940);
        snprintf(rq, sizeof(rq), "/api/payloads/record?ran=1&path=%s&by=pc&sha=" SHA_X_UNK2, sp);
        route(pl_route_record, rq);
        usleep(700000);
        proc_del(940);
        usleep(4600000);
        d = pl_payloads_reply("/api/payloads?stems=leotest");
        l0 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=leotest.elf");
        ok(d && runs(d, "leotest") && anon_of("leotest") == 931 && pl_ran_read("leotest", &rr) && rr.pid == 931 &&
           !strcmp(rr.sha, SHA_X_UNK) && has(r, "\"already_running\":true") && g_loads == l0,
           "a second copy that ran for a moment and ended: the first one still runs, by its own process and its own bytes, and no "
           "third is started");
        free(d);
        /* ...while one that stays takes over when the first is gone */
        route(pl_route_apply, "/api/payloads/apply?name=leotest.elf&by=pc&sha=" SHA_X_UNK2);
        proc_add("payload.elf", 940);
        route(pl_route_record, rq);
        usleep(1300000);
        int still = anon_of("leotest");
        proc_del(931); pm_flush();
        d = pl_payloads_reply("/api/payloads?stems=leotest");
        ok(still == 931 && d && runs(d, "leotest") && anon_of("leotest") == 940 && pl_ran_read("leotest", &rr) && rr.pid == 940 &&
           !strcmp(rr.sha, SHA_X_UNK2),
           "...and one that stays is the payload from the moment the first is gone, in the record as well");
        free(d);
        put_hex(pb, HEX_X_UNK);
        /* A PAYLOAD OF THE USER'S OWN, in no catalogue: its tile says that it runs, and a press starts it again - nothing
           here could stop it, and the next build of it has to come in some way */
        char pb4[900];
        snprintf(pb4, sizeof(pb4), "%s/owntest.elf", PB_DIR); put_hex(pb4, HEX_X_UNK);
        proc_clear(); anon_forget(); pm_flush();
        l0 = g_loads;
        own0 = g_nextpid;
        route(get_payloads_load, "/api/payloads/load?name=owntest.elf");
        r = route(get_payloads_load, "/api/payloads/load?name=owntest.elf");
        int once = g_loads == l0 + 1 && has(r, "\"already_running\":true");         /* (pressed twice within the second) */
        int ownpid = anon_wait("owntest", 4000);
        usleep(3100000);
        d = pl_payloads_reply("/api/payloads?stems=owntest");
        r = route(get_payloads_load, "/api/payloads/load?name=owntest.elf");
        ok(once && ownpid == own0 && d && runs(d, "owntest") && has(r, "\"ok\":true") && !has(r, "already_running") && g_loads == l0 + 2,
           "a payload in no catalogue, with no process name: running on its tile, and started again when it is pressed");
        free(d);
        usleep(3600000);
        r = route(pl_route_apply, "/api/payloads/apply?name=owntest.elf&by=pc&restart=1&sha=" SHA_X_UNK);
        ok(has(r, "\"ok\":true") && has(r, "\"running\":false") && has(r, "\"why\":\"not-running\"") && proc_there(own0),
           "...and a PC that sends it again is told that a start of it is not held back");
        unlink(pb4);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/owntest", ROOTDIR); rmtree(p);
        snprintf(p, sizeof(p), "%s/ran/owntest", SHOP_DATA_DIR); unlink(p);
        /* a process that came late: after the next one's question, and before its start */
        snprintf(p, sizeof(p), "%s/ran/leotest", SHOP_DATA_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/ran/lpztest", SHOP_DATA_DIR); unlink(p);
        proc_clear(); anon_forget(); pm_flush();
        g_pm_unlisted = 1;
        route(pl_route_apply, "/api/payloads/apply?name=lpztest.elf&by=pc&sha=" SHA_P_X_UNK);
        route(get_payloads_load, "/api/payloads/load?name=leotest.elf");
        usleep(1100000);
        int put2 = !pl_running_evidence("lpztest", "lpztest", NULL);          /* (what any question that may end in a start keeps) */
        g_pm_unlisted = 0;
        proc_add("payload.elf", 971);
        int late = anon_wait("leotest", 3000);
        proc_add("payload.elf", 975);
        slot_path("lpztest", "lpztest.elf", sp, sizeof(sp));
        snprintf(rq, sizeof(rq), "/api/payloads/record?ran=1&path=%s&by=pc&sha=" SHA_P_X_UNK, sp);
        route(pl_route_record, rq);
        int next = anon_wait("lpztest", 4000);
        ok(put2 && late == 971 && next == 975 && anon_of("leotest") == 971,
           "...and a process that is known to be one payload's is never given to the next");
        /* TWO PRESSES A SECOND APART, AND THE FIRST ONE'S PROCESS NOT THERE YET (a 10 MB file takes a while): the second
           waits for it, and each has its own - by Run, by a PC's own start, and by a phone's place with run=1 */
        pthread_t th;
        long long t0, took;
        for (int way = 0; way < 3; way++) {
            char src[900], m[260];
            proc_clear(); anon_forget(); pm_flush();
            snprintf(p, sizeof(p), "%s/ran/leotest", SHOP_DATA_DIR); unlink(p);
            snprintf(p, sizeof(p), "%s/ran/lpztest", SHOP_DATA_DIR); unlink(p);
            slot_path("lpztest", "lpztest.elf", sp, sizeof(sp));
            g_pm_unlisted = 1;
            route(get_payloads_load, "/api/payloads/load?name=leotest.elf");
            th = proc_later(941, 1700);
            usleep(1200000);
            int l1 = g_loads;
            t0 = now_ms_local();
            if (way == 0) r = route(get_payloads_load, "/api/payloads/load?name=lpztest.elf");
            else if (way == 1) r = route(pl_route_apply, "/api/payloads/apply?name=lpztest.elf&by=pc&sha=" SHA_P_X_UNK);
            else {
                snprintf(src, sizeof(src), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(src);
                snprintf(src, sizeof(src), "%s/uploads/.incoming/lpztest.elf", SHOP_DATA_DIR); put_hex(src, HEX_P_X_UNK);
                snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=lpztest.elf&run=1", src);
                t0 = now_ms_local();
                r = route(pl_route_place, rq);
            }
            took = now_ms_local() - t0;
            int took_it = has(r, "\"ok\":true") && g_loads == l1 + (way != 1);
            pthread_join(th, NULL);
            proc_add("payload.elf", 942);
            if (way == 1) {
                snprintf(rq, sizeof(rq), "/api/payloads/record?ran=1&path=%s&by=pc&sha=" SHA_P_X_UNK, sp);
                route(pl_route_record, rq);
            }
            int second = anon_wait("lpztest", 4000), first = anon_of("leotest");
            d = pl_payloads_reply("/api/payloads?stems=leotest,lpztest");
            int both = d && runs(d, "leotest") && runs(d, "lpztest");
            free(d);
            proc_del(941); pm_flush();
            d = pl_payloads_reply("/api/payloads?stems=leotest,lpztest");
            snprintf(m, sizeof(m), "two payloads pressed a second apart (%s): the second start waits until the first one's process is "
                                   "known, and neither is given the other's",
                     way == 0 ? "Run" : way == 1 ? "a PC's own start" : "a phone's place with run=1");
            ok(took_it && first == 941 && second == 942 && took >= 400 && took < 1900 && both && d && !runs(d, "leotest") &&
               runs(d, "lpztest"), m);
            free(d);
        }
        /* a start nobody saw the end of (an installer's process, which has no record and no name): the next one waits for
           it, for as long as a process may take and no longer */
        proc_clear(); anon_forget(); pm_flush();
        snprintf(p, sizeof(p), "%s/ran/leotest", SHOP_DATA_DIR); unlink(p);
        pm_get("/loadpayload:/data/pldmgr/payloads/pms-installer/pms-installer.elf");
        th = proc_later(951, 900);
        g_pm_unlisted = 0;
        own0 = g_nextpid;
        t0 = now_ms_local();
        r = route(get_payloads_load, "/api/payloads/load?name=leotest.elf");
        took = now_ms_local() - t0;
        pthread_join(th, NULL);
        ok(has(r, "\"ok\":true") && anon_wait("leotest", 4000) == own0 && took >= 2500 && took < 4200,
           "a payload started right after this app's installer: never its process, and the press waits three seconds at most");
        /* A START PAYLOAD MANAGER DID NOT TAKE IS NO START: pressed again at once it is started, and nothing waits for it */
        proc_clear(); anon_forget(); pm_flush();
        g_pm_noload = 1;
        r = route(get_payloads_load, "/api/payloads/load?name=leotest.elf");
        int refused = has(r, "\"ok\":false");
        g_pm_noload = 0;
        t0 = now_ms_local();
        r = route(get_payloads_load, "/api/payloads/load?name=lpztest.elf");
        took = now_ms_local() - t0;
        ok(refused && has(r, "\"ok\":true") && took < 900 && anon_wait("lpztest", 4000) &&
           (r = route(get_payloads_load, "/api/payloads/load?name=leotest.elf")) && has(r, "\"ok\":true") && !has(r, "already_running"),
           "a load that was refused is no start: the next payload is started at once, and so is this one when it is pressed again");
        /* ps5debug-NG's process is gone before any list shows it: its port says that it came, so what needs it is
           started and known at once */
        proc_clear(); anon_forget(); pm_flush();
        snprintf(p, sizeof(p), "%s/ran/leotest", SHOP_DATA_DIR); unlink(p);
        g_pm_unlisted = 1;
        char pb3[900];
        snprintf(pb3, sizeof(pb3), "%s/dbgtest.elf", PB_DIR); put_hex(pb3, HEX_X_UNK2);
        r = route(get_payloads_load, "/api/payloads/load?name=dbgtest.elf");
        int dbg = has(r, "\"ok\":true");
        g_udp_taken = 1010;
        g_pm_unlisted = 0;
        own0 = g_nextpid;
        t0 = now_ms_local();
        r = route(get_payloads_load, "/api/payloads/load?name=leotest.elf");
        took = now_ms_local() - t0;
        ok(dbg && has(r, "\"ok\":true") && took < 900 && anon_wait("leotest", 4000) == own0,
           "a start whose process ended unseen but whose UDP port is taken holds nothing back");
        g_udp_taken = 0;
        unlink(pb3);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/dbgtest", ROOTDIR); rmtree(p);
        snprintf(p, sizeof(p), "%s/ran/dbgtest", SHOP_DATA_DIR); unlink(p);
        /* ...and two that were started all the same while neither process was there - by a PC that asked before the first */
        proc_clear(); anon_forget(); pm_flush();
        snprintf(p, sizeof(p), "%s/ran/leotest", SHOP_DATA_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/ran/lpztest", SHOP_DATA_DIR); unlink(p);
        g_pm_unlisted = 1;
        route(get_payloads_load, "/api/payloads/load?name=leotest.elf");
        usleep(1200000);
        (void)pl_running_evidence("lpztest", "lpztest", NULL);
        proc_add("payload.elf", 941); proc_add("payload.elf", 942);
        slot_path("lpztest", "lpztest.elf", sp, sizeof(sp));
        snprintf(rq, sizeof(rq), "/api/payloads/record?ran=1&path=%s&by=pc&sha=" SHA_P_X_UNK, sp);
        route(pl_route_record, rq);
        usleep(3600000);
        ok(pl_ran_read("leotest", &rr) && rr.pid == 0 && pl_ran_read("lpztest", &rr) && rr.pid == 0 &&
           !anon_of("leotest") && !anon_of("lpztest"),
           "two started while neither process was there: nobody can say whose is whose, so neither is called running");
        /* another start while one is watched: the process that comes after it is not the first one's */
        proc_clear(); anon_forget(); pm_flush();
        route(get_payloads_load, "/api/payloads/load?name=leotest.elf");
        pm_get("/loadpayload:/data/pldmgr/payloads/pms-installer/pms-installer.elf");
        proc_add("payload.elf", 951);
        usleep(3600000);
        ok(pl_ran_read("leotest", &rr) && rr.pid == 0, "...nor is the installer's process the one of a payload started before it");
        g_pm_unlisted = 0;
        /* a program that names itself after all needs no pid: its name is the evidence, and a restart finds it */
        g_pm_anon = 0;
        proc_clear(); anon_forget(); pm_flush();
        route(get_payloads_load, "/api/payloads/load?name=leotest.elf");
        proc_add("payload.elf", 961);
        usleep(1200000);
        seen = 0;
        ok(pl_ran_read("leotest", &rr) && rr.pid == 0 && pl_running_evidence("leotest", "leotest", &seen) == 1 && seen == 1,
           "one that is listed under its own name is that name's, and no payload.elf beside it is");
        unlink(pb); unlink(pb2);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/leotest", ROOTDIR); rmtree(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/lpztest", ROOTDIR); rmtree(p);
        snprintf(p, sizeof(p), "%s/ran/leotest", SHOP_DATA_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/ran/lpztest", SHOP_DATA_DIR); unlink(p);
        proc_clear(); anon_forget(); pm_flush();
    }

    /* ================= fetch's pm= is that payload's own copy (C4, as apply checks it) ================= */
    {
        char pk[200];
        pl_fetch_pm_pick("OmniPad-PS5-1.0.4.elf", "omnipad.elf", pk, sizeof(pk));
        ok(!strcmp(pk, "OmniPad-PS5-1.0.4.elf"), "fetch's pm= is taken when it is that payload's own copy (one stem)");
        pl_fetch_pm_pick("shadowmountplus.elf", "omnipad.elf", pk, sizeof(pk));
        ok(!strcmp(pk, "omnipad.elf"), "...another payload's copy is not: the file lands in its own slot, by its own name");
        pl_fetch_pm_pick("helper.elf", "ps5sxhelper.elf", pk, sizeof(pk));
        ok(!strcmp(pk, "ps5sxhelper.elf"), "...a generic helper.elf is no other helper's slot (c5-helper-pm-contradicts-f2-stem)");
        pl_fetch_pm_pick("helper.elf", "xpsemu-helper.elf", pk, sizeof(pk));
        ok(!strcmp(pk, "helper.elf"), "...while a slot named by the stem's PAYLOAD_POLICY process name is its own, as apply allows");
        pl_fetch_pm_pick("ftpsrv.elf", "x.bin", pk, sizeof(pk));
        ok(!pk[0], "...and nothing is staged when the file itself is no .elf");
    }

    /* ================= a reply the heap cannot build whole is refused (G5.1) ================= */
    {
        int nulls = 0, holes = 0, last = 0;
        for (int k = 1; k <= 900; k++) {
            pl_gen_bump();
            g_realloc_n = 0; g_realloc_fail_at = k;
            char *d = pl_payloads_reply("/api/payloads?stems=omnipad&tids=PPSA99810");
            int hit = g_realloc_n >= k;
            g_realloc_fail_at = 0;
            if (!hit) { free(d); last = k; break; }
            if (!d) nulls++;
            else { holes++; char nm[32]; snprintf(nm, sizeof(nm), "oom-%d", k); dump(nm, d); free(d); }
        }
        ok(last > 1 && nulls == last - 1 && holes == 0,
           "every buffer that cannot grow makes the reply a 503 - never a document with a list missing");
        pl_gen_bump();
        char *d = pl_payloads_reply("/api/payloads?stems=omnipad&tids=PPSA99810");
        ok(d != NULL, "...and the next reply, with the heap back, is whole again");
        free(d);
    }

    /* ================= apply, record, taken (C4) ================= */
    {
        char sp[900], got[64], note[600];
        /* ShadowMountPlus runs from its primary slot, autoloaded this boot (no ran record) */
        snprintf(p, sizeof(p), "%s/ran/shadowmountplus", SHOP_DATA_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/smp-copy", ROOTDIR); rmtree(p);
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        slot_path("shadowmountplus", "shadowmountplus.elf", sp, sizeof(sp));
        age(sp, tls_boot_mark() - 100);
        snprintf(p, sizeof(p), "%s/data/pldmgr/autoload.txt", ROOTDIR); put(p, "local/shadowmountplus\n");
        snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); put_hex(p, HEX_NEW_SMP);
        proc_clear(); proc_add("shadowmountplus.elf", 104); pm_flush();
        const char *r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&host=PC1&sha=" SHA_NEW_SMP);
        readf(sp, got, sizeof(got));
        ok(!strcmp(g_status, "200 OK") && has(r, "\"ok\":true") && has(r, "\"same\":false") &&
           has(r, "local/shadowmountplus/shadowmountplus.elf") && !memcmp(got + 4, "smp-new-1.1", 11),
           "apply checks, records and stages into the primary slot");
        pms_ran rr;
        ok(pl_ran_read("shadowmountplus", &rr) && !strcmp(rr.sha, SHA_OLD_SMP) && !strcmp(rr.by, "autoload"),
           "...and FIRST records what was running - the slot copy autoloaded this boot (A5 inference)");
        snprintf(p, sizeof(p), "%s/.shadowmountplus.ver", PB_DIR); readf(p, note, sizeof(note));
        ok(has(note, "1.1\n" SHA_NEW_SMP "\nby=pc;host=PC1;at="), "...writes the note: tag, sha, by=pc, the PC, the time");
        char v[160];
        ok(pl_journal_name(SHA_NEW_SMP, v, sizeof(v)) && !strcmp(v, "1.1"), "...and the journal line");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&sha=" SHA_NEW_SMP);
        ok(has(r, "\"same\":true") && has(r, "\"k\":\"stage\",\"state\":\"skipped\""), "applying the same bytes again changes no slot");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&sha=" SHA_OLD_SMP);
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"sha_mismatch\""), "a sha that is not the file's: 409 sha_mismatch");
        r = route(pl_route_apply, "/api/payloads/apply?name=nothere.elf");
        ok(!strcmp(g_status, "404 Not Found") && has(r, "no_such_file"), "a file that is not there: 404 no_such_file");
        snprintf(p, sizeof(p), "%s/zip.elf", PB_DIR); put(p, "PK\x03\x04 archive");
        r = route(pl_route_apply, "/api/payloads/apply?name=zip.elf");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "not_elf"), "a file that is not an ELF: 409 not_elf");
        unlink(p);
        r = route(pl_route_apply, "/api/payloads/apply?name=../x.elf");
        ok(!strcmp(g_status, "400 Bad Request") && has(r, "bad_name"), "a name that is a path: 400 bad_name");

        /* restarts: decided again on the console */
        r = route(pl_route_apply, "/api/payloads/apply?name=ps4mount&stage=0&restart=1&explicit=1");
        ok(has(r, "\"restart\":\"skipped\"") && has(r, "\"why\":\"not-running\""), "a stem that is not running is not restarted");
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&explicit=1");
        ok(has(r, "\"restart\":\"skipped\"") && has(r, "\"why\":\"game-running\""), "ShadowMountPlus is not restarted under a running game");
        g_fake_tid[0] = 0;
        proc_add("kstuff.elf", 120); proc_add("unknownpl.elf", 121); proc_add("jbtest.elf", 122); pm_flush();
        r = route(pl_route_apply, "/api/payloads/apply?name=kstuff&stage=0&restart=1&explicit=1");
        ok(has(r, "\"why\":\"never\""), "kstuff is in the NEVER set and is never restarted, whatever restart= says");
        r = route(pl_route_apply, "/api/payloads/apply?name=jbtest&stage=0&restart=1&explicit=1");
        ok(has(r, "\"why\":\"jailbreak-layer\""), "...and a jailbreak-layer row is refused by the console's own policy");
        r = route(pl_route_apply, "/api/payloads/apply?name=unknownpl&stage=0&restart=1&explicit=1");
        ok(has(r, "\"why\":\"not-in-catalogue\""), "a stem with no PAYLOAD_POLICY row is never restarted");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&explicit=1&pc_busy=1");
        ok(has(r, "\"restart\":\"started\"") && has(r, "\"rid\":1"), "a restart that is allowed starts on a worker and answers at once");
        char ask[64]; int done = 0;
        for (int i = 0; i < 200 && !done; i++) {
            r = route(pl_route_restarted, "/api/payloads/restarted?id=1");
            done = has(r, "\"state\":\"done\"") || has(r, "\"state\":\"failed\"");
            if (!done) usleep(50000);
        }
        (void)ask;
        ok(has(r, "\"state\":\"done\"") && g_kills > 0 && strstr(g_lastload, "local/shadowmountplus/shadowmountplus.elf"),
           "...it stops the old pid and starts the primary slot's copy, and says done");
        ok(pl_ran_read("shadowmountplus", &rr) && !strcmp(rr.by, "apply") && !strcmp(rr.sha, SHA_NEW_SMP),
           "...and records what it started (by=apply)");
        r = route(pl_route_restarted, "/api/payloads/restarted?id=99");
        ok(!strcmp(g_status, "404 Not Found") && has(r, "no_such_restart"), "an id it never had: 404 no_such_restart");
        /* RUNNING BY ITS PORT ONLY (live_x pid 0): it runs, as /api/payloads says - and with no
           process to stop it is not restarted, and nothing is loaded beside it (C3.3 step 1) */
        proc_clear(); pm_flush();
        g_ports_open[0] = 2121;
        int loads0 = g_loads;
        r = route(pl_route_apply, "/api/payloads/apply?name=ftpsrv&stage=0&restart=1&explicit=1");
        ok(has(r, "\"restart\":\"failed\"") && has(r, "\"why\":\"no-process\"") && has(r, "\"running\":true") &&
           has(r, "not in Payload Manager's list") && has(r, "\"rid\":0") && g_loads == loads0,
           "ftpsrv seen only on its port: running, refused as no-process with its sentence, nothing started");
        g_ports_open[0] = 0;
        r = route(pl_route_apply, "/api/payloads/apply?name=ftpsrv&stage=0&restart=1");
        ok(has(r, "\"why\":\"not-running\"") && has(r, "\"running\":false"), "with no process and no port the restart is not even tried");
        /* A SECOND RESTART WHILE ONE RUNS answers busy: the first is held at its kill */
        proc_add("shadowmountplus.elf", 104); pm_flush();
        g_kill_stall = 1; g_kill_entered = 0;
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&explicit=1");
        ok(has(r, "\"restart\":\"started\"") && has(r, "\"rid\":2"), "a second restart starts as id 2");
        for (int i = 0; i < 300 && !g_kill_entered; i++) usleep(10000);
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&explicit=1");
        ok(g_kill_entered && has(r, "\"restart\":\"busy\""), "...and a press while it runs answers busy");
        g_kill_stall = 0;
        for (int i = 0; i < 200; i++) {
            r = route(pl_route_restarted, "/api/payloads/restarted?id=2");
            if (!has(r, "\"state\":\"doing\"")) break;
            usleep(50000);
        }
        ok(has(r, "\"state\":\"done\""), "...and the first one finishes");
        char *dr = pl_payloads_reply("/api/payloads");
        dump("restarts", dr);
        free(dr);
        proc_clear(); pm_flush();

        /* record */
        r = route(pl_route_record, "/api/payloads/record?sha=" SHA_X_UNK "&tag=Alpha-2&name=PPSA97358/eboot.bin&by=pc");
        ok(has(r, "\"ok\":true") && pl_journal_name(SHA_X_UNK, v, sizeof(v)) && !strcmp(v, "Alpha-2"), "record writes one journal line");
        snprintf(p, sizeof(p), "%s/.known", PB_DIR); readf(p, buf, sizeof(buf));
        ok(has(buf, SHA_X_UNK " ppsa97358 pc "), "...an eboot's stem is its lowercase title id");
        r = route(pl_route_record, "/api/payloads/record?sha=xyz&tag=a&name=a.elf");
        ok(!strcmp(g_status, "400 Bad Request") && has(r, "bad_sha"), "a sha that is not one: 400 bad_sha");
        char rq[900];
        snprintf(rq, sizeof(rq), "/api/payloads/record?ran=1&path=%s&by=pc", sp);
        r = route(pl_route_record, rq);
        ok(has(r, "\"ok\":true") && pl_ran_read("shadowmountplus", &rr) && !strcmp(rr.by, "pc"), "record ran=1 writes the PC's own load");
        /* taken */
        r = route(pl_route_taken, "/api/payloads/taken?tid=PPSA99810&tag=v1.5.4&sha=" SHA_B_FTP "&eboot=" SHA_B_KST "&by=console");
        snprintf(p, sizeof(p), "%s/.ppsa99810.ver", TAKEN_DIR); readf(p, note, sizeof(note));
        ok(has(r, "\"ok\":true") && has(note, "v1.5.4\n" SHA_B_FTP "\nby=console;at=") && has(note, ";eboot=" SHA_B_KST),
           "taken writes the TAKEN note with its sha and the eboot");
        ok(pl_journal_name(SHA_B_KST, v, sizeof(v)) && !strcmp(v, "v1.5.4"), "...and journals the eboot by its title");
        r = route(pl_route_taken, "/api/payloads/taken?tid=../x&tag=a");
        ok(!strcmp(g_status, "400 Bad Request"), "a title id that is not one is refused");
        /* a taken with nothing to record never empties the note a title has */
        snprintf(p, sizeof(p), "%s/.ppsa00002.ver", TAKEN_DIR); put(p, "v2.0\n" SHA_B_FTP "\nby=pc");
        r = route(pl_route_taken, "/api/payloads/taken?tid=PPSA00002");
        readf(p, note, sizeof(note));
        ok(!strcmp(g_status, "400 Bad Request") && has(r, "bad_tag") && !strcmp(note, "v2.0\n" SHA_B_FTP "\nby=pc"),
           "taken with neither tag nor sha: 400 bad_tag, and the title's note is left as it was");
        r = route(pl_route_taken, "/api/payloads/taken?tid=PPSA00002&tag=v2.1&by=slot");
        readf(p, note, sizeof(note));
        ok(has(note, "v2.1\n\nby=console;"), "...and a by that is not a press reads console");
        /* apply: only a press signs a delivery, and pm is this payload's own slot */
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=bundle&sha=" SHA_NEW_SMP);
        snprintf(p, sizeof(p), "%s/.shadowmountplus.ver", PB_DIR); readf(p, note, sizeof(note));
        ok(has(r, "\"ok\":true") && has(note, "1.1\n" SHA_NEW_SMP "\nby=console;"),
           "apply by=bundle writes a press's note (by=console) - the boot would overwrite a by=bundle one");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=slot&sha=" SHA_NEW_SMP);
        readf(p, note, sizeof(note));
        ok(has(note, "\nby=console;"), "...and by=slot does not pass the file off as adopted");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&pm=ftpsrv-ps5.elf");
        ok(!strcmp(g_status, "400 Bad Request") && has(r, "bad_name"),
           "apply with pm naming another payload's slot: 400 bad_name, nothing staged");
        snprintf(p, sizeof(p), "%s/xpsemu-helper.elf", PB_DIR); put_hex(p, HEX_X_UNK2);
        r = route(pl_route_apply, "/api/payloads/apply?name=xpsemu-helper.elf&pm=helper.elf");
        ok(!strcmp(g_status, "200 OK") && has(r, "local/helper/helper.elf"),
           "...while a slot named by the payload's process name (its PAYLOAD_POLICY proc) is its own");
        unlink(p);
        snprintf(p, sizeof(p), "%s/.xpsemu-helper.ver", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/helper", ROOTDIR); rmtree(p);
    }

    /* ================= the phone place (pl_route_place, B2) ================= */
    /* (4.0.0) every copy placed here is a 64-bit x86-64 ELF: the place runs the ELF gate */
    {
        char inc[900], src[900], rq[1600], note[600], got[64];
        snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
        proc_clear(); pm_flush(); g_ports_open[0] = 0;
        slot("ftpsrv", "ftpsrv-ps5.elf", HEX_B_FTP);
        snprintf(src, sizeof(src), "%s/up1.elf", inc); put_hex(src, HEX_P_NEW_FTP);
        int loads0 = g_loads;
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=ftpsrv.elf&tag=2.1-phone&by=slot", src);
        const char *r = route(pl_route_place, rq);
        snprintf(p, sizeof(p), "%s/.ftpsrv.ver", PB_DIR); readf(p, note, sizeof(note));
        char v[160];
        ok(has(r, "\"ok\":true") && has(note, "2.1-phone\n" SHA_P_NEW_FTP "\nby=phone;"),
           "a phone place writes its record - tag, sha, by=phone - and a by that is not a press reads phone");
        ok(pl_journal_name(SHA_P_NEW_FTP, v, sizeof(v)) && !strcmp(v, "2.1-phone"), "...and the journal line for a named one");
        slot_path("ftpsrv", "ftpsrv-ps5.elf", q, sizeof(q)); readf(q, got, sizeof(got));
        ok(!memcmp(got + 20, "ftp-new-2.1", 11) && !exists(src), "...into the primary slot, and the upload is gone");
        /* never a second instance: running by its process, or by its port alone */
        snprintf(src, sizeof(src), "%s/up2.elf", inc); put_hex(src, HEX_P_NEW_FTP);
        proc_add("ftpsrv-ps5.elf", 140); pm_flush();
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=ftpsrv.elf&run=1", src);
        r = route(pl_route_place, rq);
        ok(has(r, "\"already_running\":true") && has(r, "\"ran\":false") && g_loads == loads0,
           "place?run=1 never starts a second copy of a payload Payload Manager lists as running");
        proc_clear(); pm_flush(); g_ports_open[0] = 2121;
        snprintf(src, sizeof(src), "%s/up3.elf", inc); put_hex(src, HEX_P_NEW_FTP);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=ftpsrv.elf&run=1", src);
        r = route(pl_route_place, rq);
        ok(has(r, "\"already_running\":true") && g_loads == loads0, "...nor of one that holds its port");
        g_ports_open[0] = 0;
        snprintf(src, sizeof(src), "%s/up4.elf", inc); put_hex(src, HEX_P_NEW_FTP);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=ftpsrv.elf&run=1", src);
        r = route(pl_route_place, rq);
        pms_ran rr;
        ok(has(r, "\"ran\":true") && g_loads == loads0 + 1 && pl_ran_read("ftpsrv", &rr) && !strcmp(rr.by, "place"),
           "...and a payload that is not running is started once, and recorded (by=place)");
        /* a phone's second download of the file: "ftpsrv-ps5 (1).elf" is still ftpsrv */
        snprintf(src, sizeof(src), "%s/up5.elf", inc); put_hex(src, HEX_P_NEW_FTP);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=ftpsrv-ps5%%20(1).elf", src);
        r = route(pl_route_place, rq);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/ftpsrv-ps5--1-", ROOTDIR);
        snprintf(q, sizeof(q), "%s/ftpsrv-ps5--1-.elf", PB_DIR);
        ok(has(r, "\"ok\":true") && has(r, "local/ftpsrv/ftpsrv-ps5.elf\"") && has(r, "/ftpsrv.elf\"") &&
           !exists(p) && !exists(q),
           "a phone's \"name (1).elf\" lands in that payload's own slot - no second Payload Manager entry, no second copy");
        /* a payload that names no process, running by its own port: place?run=1 starts no second one */
        g_ports_open[0] = 8095;
        snprintf(src, sizeof(src), "%s/up6.elf", inc); put_hex(src, HEX_P_X_UNK);
        int loads1 = g_loads;
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=OmniPad-PS5.elf&run=1", src);
        r = route(pl_route_place, rq);
        ok(has(r, "\"already_running\":true") && has(r, "\"ran\":false") && g_loads == loads1,
           "...and place?run=1 starts no second OmniPad while its own port says it runs");
        g_ports_open[0] = 0;
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/omnipad", ROOTDIR); rmtree(p);
        snprintf(p, sizeof(p), "%s/omnipad.elf", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.omnipad.ver", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.omnipad.elf.ver", PB_DIR); unlink(p);
        proc_clear(); pm_flush();
    }

    /* ================= the job's row and its buttons (D2) ================= */
    {
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 7; g_job.state = JOB_DOWNLOAD; g_job.total = 100; g_job.done = 42;
        snprintf(g_job.item, sizeof(g_job.item), "psbox-cloud-gaming");
        snprintf(g_job.platform, sizeof(g_job.platform), "PS5");
        snprintf(g_job.title, sizeof(g_job.title), "PSBox Cloud Gaming");
        snprintf(g_job.tag, sizeof(g_job.tag), "v1.5.4");
        snprintf(g_job.name, sizeof(g_job.name), "PPSA99810.zip");
        snprintf(g_job.msg, sizeof(g_job.msg), "Downloading");
        pthread_mutex_unlock(&g_job_mtx);
        pl_job_step("download", "", "doing", "");
        const char *r = route(pl_route_step, "/api/payloads/step?job=7&k=install&state=done&msg=Installed%20on%20the%20PS5");
        ok(has(r, "\"ok\":true"), "a step the page ran is added to the job");
        r = route(pl_route_step, "/api/payloads/step?job=8&k=install&state=done");
        ok(!strcmp(g_status, "404 Not Found") && has(r, "no_such_job"), "...and refused for a job that is not this one");
        r = route(pl_route_step, "/api/payloads/step?job=7&k=bogus&state=done");
        ok(!strcmp(g_status, "400 Bad Request"), "...and refused for a step this console does not record");
        pl_route_queue(1);
        dump("queue", g_reply);
        ok(has(g_reply, "\"id\":\"console-dl-7\",\"lane\":\"console-fetch\"") && !has(g_reply, "title_id") &&
           has(g_reply, "\"state\":\"transferring\",\"pct\":42") && has(g_reply, "\"k\":\"install\",\"state\":\"done\""),
           "/api/queue carries the download as a console-fetch row with its steps and no title_id");
        pl_route_job(1);
        dump("jobroute", g_reply);
        ok(has(g_reply, "\"job_id\":7") && has(g_reply, "\"steps\":[") && has(g_reply, "\"item\":\"psbox-cloud-gaming\""),
           "/api/engine/job carries the job's steps and its item");
        char *dj = pl_payloads_reply("/api/payloads");
        dump("job", dj);
        ok(dj && has(dj, "\"job\":{\"id\":7,\"state\":\"downloading\",\"item\":\"psbox-cloud-gaming\""), "...and /api/payloads reports it as `job`");
        free(dj);
        pl_queue_dl_verb(1, "cancel", 6);
        ok(!strcmp(g_status, "409 Conflict") && has(g_reply, "not_current_job"), "a cancel for another job is refused");
        pl_queue_dl_verb(1, "retry", 7);
        ok(has(g_reply, "started again from its tile"), "a retry is refused with its sentence");
        pl_queue_dl_verb(1, "cancel", 7);
        ok(has(g_reply, "\"ok\":true") && g_job.cancel, "the cancel for this job reaches this job");
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_ERROR; pthread_mutex_unlock(&g_job_mtx);
        pl_route_queue(1);
        ok(has(g_reply, "\"state\":\"canceled\""), "...and the row then reads canceled, not error");
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":{\"id\":7,\"state\":\"canceled\""),
           "...and A1's `job` reads canceled too, never error - the word every PC's mirror of the row takes (D1.1)");
        ok(dj && has(dj, "\"n\":\"PPSA99810.zip\",\"err\":\"\"}"),
           "...a canceled job carries the file it lands under (`n`) and no error sentence (`err` \"\")");
        {
            /* A CANCEL COMES TO NOTHING, said as the PS4 says it: "" - the state says canceled */
            int a1 = has(dj ? strstr(dj, "\"job\":{") : NULL, "\"outcome\":\"\",\"staged_how\"");
            pl_route_queue(1);
            int d2 = has(g_reply ? strstr(g_reply, "\"id\":\"console-dl-7\"") : NULL, "\"outcome\":\"\",\"staged_how\"");
            pl_route_job(1);
            int ej = has(g_reply, "\"outcome\":\"\",\"restart\"");
            ok(a1 && d2 && ej,
               "...and its outcome is \"\" - the PS4's word - in A1, in its queue row and in /api/engine/job, never \"failed\"");
        }
        free(dj);
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_DONE; pthread_mutex_unlock(&g_job_mtx);
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":{\"id\":7,\"state\":\"done\""),
           "...while a job that had finished before a late cancel reached it stays done");
        free(dj);
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_ERROR; g_job.cancel = g_job.canceled = 0;
        snprintf(g_job.msg, sizeof(g_job.msg), "The download stopped before it finished - press Update to try again");
        pthread_mutex_unlock(&g_job_mtx);
        dj = pl_payloads_reply("/api/payloads");
        pl_route_queue(1);
        ok(dj && has(dj, "\"job\":{\"id\":7,\"state\":\"error\"") && has(g_reply, "\"state\":\"error\""),
           "...and a download that failed by itself reads error, in A1 and in the row");
        ok(dj && has(dj, "\"n\":\"PPSA99810.zip\",\"err\":\"The download stopped before it finished - press Update to try again\"}") &&
           has(g_reply, "\"msg\":\"The download stopped before it finished - press Update to try again\""),
           "...and A1's failed job carries the console's own sentence as `err` - the words its queue row shows (CONTRACT 0.7.1)");
        ok(has(dj ? strstr(dj, "\"job\":{") : NULL, "\"outcome\":\"failed\","),
           "...and its outcome stays \"failed\": only a cancel comes to nothing");
        free(dj);
        pthread_mutex_lock(&g_job_mtx); snprintf(g_job.msg, sizeof(g_job.msg), "Downloading"); pthread_mutex_unlock(&g_job_mtx);
        /* the dock posts its dismiss 1.4 s after its cancel, which can find the job in a step that
           never looks at a cancel (stage, restart) */
        pthread_mutex_lock(&g_job_mtx); g_job.cancel = g_job.canceled = 1; g_job.state = JOB_INSTALL; pthread_mutex_unlock(&g_job_mtx);
        pl_queue_dl_verb(1, "dismiss", 7);
        ok(has(g_reply, "{\"ok\":true,\"dismissed\":true}"), "a dismiss is answered as C4 says");
        pl_route_queue(1);
        dj = pl_payloads_reply("/api/payloads");
        ok(has(g_reply, "\"id\":\"console-dl-7\"") && dj && has(dj, "\"job\":{\"id\":7,\"state\":\"installing\""),
           "a dismiss that reaches a job still running hides nothing until it stops - in D2 and A1 alike, so no window loses work the console is still doing");
        free(dj);
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_ERROR; pthread_mutex_unlock(&g_job_mtx);
        pl_route_queue(1);
        ok(!has(g_reply, "console-dl-7"), "...and once it has stopped, the dismissed row is not shown again");
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":null"),
           "...and A1 stops reporting it as `job`, so a dismiss on the console reaches every PC's mirror (D1.1)");
        free(dj);
        /* a row a page had not repolled yet: an older job's dismiss, after the newer one's */
        pl_queue_dl_verb(1, "dismiss", 6);
        ok(has(g_reply, "{\"ok\":true,\"dismissed\":true}"), "an older row's dismiss is answered as done - that row is gone already");
        pl_route_queue(1);
        dj = pl_payloads_reply("/api/payloads");
        ok(!has(g_reply, "console-dl-7") && dj && has(dj, "\"job\":null"),
           "...and never brings back the newer row that was dismissed, in D2 or A1");
        free(dj);
        /* a finished payloads job keeps its row - until the next job takes the slot, a game pull included */
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 10; g_job.state = JOB_DONE; g_job.total = g_job.done = 100;
        snprintf(g_job.item, sizeof(g_job.item), "psbox-cloud-gaming");
        snprintf(g_job.platform, sizeof(g_job.platform), "PS5");
        pthread_mutex_unlock(&g_job_mtx);
        pl_route_queue(1);
        ok(has(g_reply, "\"id\":\"console-dl-10\""), "a finished download keeps its row");
        pthread_mutex_lock(&g_job_mtx);
        pl_phb_job_keep_locked();
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 11; g_job.state = JOB_DOWNLOAD;          /* a game pull: no item */
        pthread_mutex_unlock(&g_job_mtx);
        pl_route_queue(1);
        ok(!has(g_reply, "console-dl-10") && !has(g_reply, "console-dl-11"),
           "...until the next job starts: a game pull ends the row and is not a download row itself");
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":{\"id\":10,"), "A1 still reports the last payloads job across a game pull");
        free(dj);
        pl_queue_dl_verb(1, "dismiss", 10);
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":null"), "...until it is dismissed on the console");
        free(dj);
        pl_queue_dl_verb(1, "dismiss", 11);
        pl_queue_dl_verb(1, "dismiss", 7);
        dj = pl_payloads_reply("/api/payloads");
        ok(dj && has(dj, "\"job\":null"),
           "...and stays dismissed when a dismiss for another row follows - the game pull's own id, or an older row's");
        free(dj);
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
        /* the console a step ran on, as the page names it, and the twelve-step limit said */
        pthread_mutex_lock(&g_job_mtx);
        g_job.id = 12; g_job.state = JOB_DOWNLOAD;
        snprintf(g_job.item, sizeof(g_job.item), "psbox-cloud-gaming");
        pthread_mutex_unlock(&g_job_mtx);
        r = route(pl_route_step, "/api/payloads/step?job=12&k=install&state=done&console=25301f11020487ef");
        ok(has(r, "\"ok\":true"), "a step names its console by a console_id (16 hex)");
        r = route(pl_route_step, "/api/payloads/step?job=12&k=install&state=done&console=PS5");
        ok(has(r, "\"ok\":true") && !strcmp(g_job.steps[1].console, "ps5"), "...or as PS5, read in lower case");
        static const char *K12[] = { "download", "unpack", "extras", "deliver", "install", "restart",
                                     "note", "helpers", "lines", "data", "partners", "stage", NULL };
        for (int i = 0; K12[i]; i++) {
            char u[200]; snprintf(u, sizeof(u), "/api/payloads/step?job=12&k=%s&state=done&console=ps4", K12[i]);
            r = route(pl_route_step, u);
        }
        ok(!strcmp(g_status, "409 Conflict") && has(r, "too_many_steps") && g_job.nsteps == 12,
           "a step past the twelfth is not kept, and the answer says so - never a plain ok");
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ================= the load guard (B4) ================= */
    {
        char sp[900], ran[900]; int staged = 0; const char *why = "";
        slot("ps4mount", "ps4mount.elf", HEX_B_P4M);                     /* v0.6.1 in the slot */
        snprintf(p, sizeof(p), "%s/ps4mount.elf", PB_DIR); put_hex(p, HEX_OLD_P4M);   /* v0.5.1 here */
        int rc = pl_load_guarded(p, "ps4mount.elf", ran, sizeof(ran), &staged, &why);
        slot_path("ps4mount", "ps4mount.elf", sp, sizeof(sp));
        char got[64]; readf(sp, got, sizeof(got));
        ok(rc == 0 && !staged && !strcmp(why, "slot-newer") && !memcmp(got + 4, "ps4mount-v0.6.1", 15) &&
           strstr(g_lastload, "local/ps4mount/ps4mount.elf"),
           "Run never puts an older PB_DIR copy over a newer slot - the slot's own is started");
        slot("ps4mount", "ps4mount.elf", HEX_X_UNK2);
        rc = pl_load_guarded(p, "ps4mount.elf", ran, sizeof(ran), &staged, &why);
        ok(rc == 0 && !staged && !strcmp(why, "slot-unknown"), "...nor over a slot nobody can name");
        slot("ps4mount", "ps4mount.elf", HEX_OLD_P4M);
        put_hex(p, HEX_B_P4M);
        rc = pl_load_guarded(p, "ps4mount.elf", ran, sizeof(ran), &staged, &why);
        readf(sp, got, sizeof(got));
        ok(rc == 0 && staged && !memcmp(got + 4, "ps4mount-v0.6.1", 15), "a newer named PB_DIR copy is staged and started");
        pms_ran rr;
        ok(pl_ran_read("ps4mount", &rr) && !strcmp(rr.by, "run"), "...and recorded (by=run)");
    }

    /* ================= the console's own download (dl_worker, B2) ================= */
    {
        char rel[900], note[600], got[64], v[160], sp[900], upper[72];
        snprintf(rel, sizeof(rel), "%s/rel-omnipad.elf", ROOTDIR); put_hex(rel, HEX_X_UNK2);
        slot("omnipad", "OmniPad-PS5.elf", HEX_X_UNK);
        slot_path("omnipad", "OmniPad-PS5.elf", sp, sizeof(sp));
        snprintf(upper, sizeof(upper), "%s", SHA_X_UNK2);
        for (char *c = upper; *c; c++) if (*c >= 'a' && *c <= 'f') *c = (char)(*c - 32);
        proc_clear(); pm_flush();
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 30; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1;
        snprintf(g_job.url, sizeof(g_job.url), "file:%s", rel);
        snprintf(g_job.path, sizeof(g_job.path), "%s/omnipad.elf.part", PB_DIR);
        snprintf(g_job.final, sizeof(g_job.final), "%s/omnipad.elf", PB_DIR);
        snprintf(g_job.digest, sizeof(g_job.digest), "%s", upper);
        snprintf(g_job.tag, sizeof(g_job.tag), "v1.0.4-hotfix1");
        snprintf(g_job.pm_file, sizeof(g_job.pm_file), "OmniPad-PS5.elf");
        snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
        snprintf(g_job.item, sizeof(g_job.item), "omnipad");
        snprintf(g_job.name, sizeof(g_job.name), "omnipad.elf");       /* what the fetch route sets */
        pthread_mutex_unlock(&g_job_mtx);
        dl_worker(NULL);
        snprintf(p, sizeof(p), "%s/.omnipad.elf.ver", PB_DIR);
        if (!exists(p)) snprintf(p, sizeof(p), "%s/.omnipad.ver", PB_DIR);
        readf(p, note, sizeof(note));
        readf(sp, got, sizeof(got));
        ok(g_job.state == JOB_DONE && !strcmp(g_job.outcome, "staged") && !strcmp(g_job.sha, SHA_X_UNK2) &&
           !strcmp(g_job.staged, sp), "a console download of a payload ends staged, with its sha and its slot");
        ok(has(note, "v1.0.4-hotfix1\n" SHA_X_UNK2 "\nby=console;at="),
           "...its note names the release's digest in lower case, by=console (dl_note_text)");
        ok(pl_journal_name(SHA_X_UNK2, v, sizeof(v)) && !strcmp(v, "v1.0.4-hotfix1"), "...the journal names those bytes");
        ok(!memcmp(got + 4, "another-build-nobody-named", 26) && job_step_is("download", "done") &&
           job_step_is("note", "done") && job_step_is("stage", "done"), "...and Payload Manager's slot holds them, each step said");
        {
            char *dw = pl_payloads_reply("/api/payloads");
            dump("jobdone", dw);
            ok(dw && has(dw, "\"tag\":\"v1.0.4-hotfix1\",\"outcome\":\"staged\",\"staged_how\":\"idle\",\"next\":\"\","),
               "A1's `job` says what the job came to - tag, outcome, staged_how, next - so a PC's mirror says it too (D1.1)");
            ok(dw && has(dw, "\"next\":\"\",\"n\":\"omnipad.elf\",\"err\":\"\"}"),
               "...then the file it landed under (n) and, for a job that did not fail, no error sentence (err) - CONTRACT 0.7.1");
            free(dw);
            pl_route_queue(1);
            ok(has(g_reply, "\"tag\":\"v1.0.4-hotfix1\"") &&
               has(g_reply, "\"outcome\":\"staged\",\"staged_how\":\"idle\",\"next\":\"\"}"),
               "...in the same words as the console's own queue row");
        }
        /* the file changes between being named and being staged: the slot is left as it was */
        slot("omnipad", "OmniPad-PS5.elf", HEX_X_UNK);
        pthread_mutex_lock(&g_job_mtx);
        g_job.id = 31; g_job.state = JOB_DOWNLOAD; g_job.nsteps = 0; g_job.staged[0] = 0; g_job.outcome[0] = 0;
        snprintf(g_job.path, sizeof(g_job.path), "%s/omnipad.elf.part", PB_DIR);   /* a finished job's path is its file */
        pthread_mutex_unlock(&g_job_mtx);
        g_ilog_hook = corrupt_on_delivered;
        dl_worker(NULL);
        g_ilog_hook = NULL;
        readf(sp, got, sizeof(got));
        ok(!memcmp(got + 4, "a-build-nobody-named", 20) && job_step_is("stage", "error") && !g_job.staged[0],
           "a copy that changed after it was named is never staged under the name - the stage is checked against the sha");
        snprintf(p, sizeof(p), "%s/omnipad.elf", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.omnipad.ver", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/omnipad", ROOTDIR); rmtree(p);
        unlink(rel);
    }

    /* ================= the archive step: a folder app, named by its eboot (B2) ================= */
    {
        char zip[900], note[600], v[160], ez[72], ee[72];
        snprintf(zip, sizeof(zip), "%s/rel-psbox.zip", ROOTDIR); put(zip, "PK\x03\x04 a release archive");
        sha256_file(zip, ez, sizeof(ez));
        {
            char ep[900]; snprintf(ep, sizeof(ep), "%s/eb.bin", ROOTDIR); put(ep, g_ar_eboot);
            sha256_file(ep, ee, sizeof(ee)); unlink(ep);
        }
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 32; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.archive = 1;
        snprintf(g_job.url, sizeof(g_job.url), "file:%s", zip);
        snprintf(g_job.path, sizeof(g_job.path), "%s/psbox.zip.part", HB_DIR);
        snprintf(g_job.final, sizeof(g_job.final), "%s/psbox.zip", HB_DIR);
        snprintf(g_job.tag, sizeof(g_job.tag), "v1.5.4");
        snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
        snprintf(g_job.ar_root, sizeof(g_job.ar_root), "%s", HOMEBREW_DIR);
        snprintf(g_job.ar_tid, sizeof(g_job.ar_tid), "PPSA97777");
        snprintf(g_job.item, sizeof(g_job.item), "psbox-cloud-gaming");
        pthread_mutex_unlock(&g_job_mtx);
        dl_worker(NULL);
        snprintf(p, sizeof(p), "%s/.ppsa97777.ver", TAKEN_DIR); readf(p, note, sizeof(note));
        char want[300]; snprintf(want, sizeof(want), "v1.5.4\n%s\nby=console;at=", ez);
        char wante[120]; snprintf(wante, sizeof(wante), ";eboot=%s", ee);
        ok(g_job.state == JOB_DONE && !strcmp(g_job.outcome, "installed") && job_step_is("unpack", "done") &&
           job_step_is("note", "done"), "a console download of a folder app ends installed, its unpack and note said");
        ok(has(note, want) && has(note, wante), "...the TAKEN note: the tag, the archive's sha, by=console and the eboot's sha");
        snprintf(p, sizeof(p), "%s/.known", PB_DIR); readf(p, buf, sizeof(buf));
        char jl[120]; snprintf(jl, sizeof(jl), "%s ppsa97777 console ", ee);
        ok(has(buf, jl) && pl_journal_name(ee, v, sizeof(v)) && !strcmp(v, "v1.5.4"),
           "...the journal names the eboot by its lowercase title id");
        snprintf(p, sizeof(p), "%s/psbox.zip", HB_DIR);
        ok(!exists(p), "...and the archive is gone once it is unpacked");
        snprintf(p, sizeof(p), "%s/PPSA97777", HOMEBREW_DIR); rmtree(p);
        snprintf(p, sizeof(p), "%s/.ppsa97777.ver", TAKEN_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.psbox.zip.ver", HB_DIR); unlink(p);
        unlink(zip);
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ================= dl_note_text on its own (B1) ================= */
    {
        char o[400], upper[72];
        snprintf(upper, sizeof(upper), "%s", SHA_NEW_SMP);
        for (char *c = upper; *c; c++) if (*c >= 'a' && *c <= 'f') *c = (char)(*c - 32);
        dl_note_text(o, sizeof(o), "1.1", upper, NULL, "console", NULL);
        ok(!strncmp(o, "1.1\n" SHA_NEW_SMP "\nby=console;at=", strlen("1.1\n" SHA_NEW_SMP "\nby=console;at=")),
           "dl_note_text: tag, the digest in lower case, by and the time");
        snprintf(p, sizeof(p), "%s/n.elf", ROOTDIR); put_hex(p, HEX_OLD_SMP);
        dl_note_text(o, sizeof(o), "0.9", "not-a-digest", p, "console", SHA_B_KST);
        ok(has(o, "0.9\n" SHA_OLD_SMP "\nby=console;") && has(o, ";eboot=" SHA_B_KST),
           "...with no digest the file is hashed, and an eboot sha is kept");
        unlink(p);
        dl_note_text(o, sizeof(o), "", SHA_NEW_SMP, NULL, "console", NULL);
        ok(!o[0], "...and a note with no tag is not written at all");
    }

    /* ================= what is still on its way in is not a payload ================= */
    {
        char nm[300]; long long sz = 0;
        snprintf(p, sizeof(p), "%s/x.party.elf", PB_DIR); put_hex(p, HEX_X_UNK);
        snprintf(q, sizeof(q), "%s/y.elf.part", PB_DIR); put_hex(q, HEX_X_UNK);
        char r3[900]; snprintf(r3, sizeof(r3), "%s/z.elf.part-12-3", PB_DIR); put_hex(r3, HEX_X_UNK);
        int party = 0, part = 0;
        for (int k = 0; k < 64 && pb_downloaded_find(NULL, nm, sizeof(nm), &sz, k); k++) {
            if (!strcmp(nm, "x.party.elf")) party = 1;
            if (strstr(nm, "y.elf.part") || strstr(nm, "z.elf.part")) part = 1;
        }
        ok(party && !part, "an upload's .part and our own .part-<n>-<n> are skipped; x.party.elf is a payload");
        unlink(p); unlink(q); unlink(r3);
    }

    /* ================= the queue verb's row (C4) ================= */
    {
        long long n = 0;
        ok(queue_row_of("/api/queue/console-local/cancel", &n) == 0, "console-local is the install slot");
        ok(queue_row_of("/api/queue/console-dl-7/dismiss", &n) == 1 && n == 7, "console-dl-7 is download job 7");
        ok(queue_row_of("/api/queue/job-12/cancel", &n) == -1 && queue_row_of("/api/queue/console-dl-/cancel", &n) == -1 &&
           queue_row_of("/api/queue/console-localx/retry", &n) == -1 && queue_row_of("/api/queue/console-dl-0/cancel", &n) == -1,
           "any other id is no row of this console's - never the install slot");
    }

    /* ================= the sweep: a .elf that is not an ELF (B4.7) ================= */
    {
        snprintf(p, sizeof(p), "%s/y2jb_update.zip.elf", PB_DIR); put(p, "PK\x03\x04 an archive");
        snprintf(q, sizeof(q), "%s/.y2jb_update.zip.ver", PB_DIR); put(q, "v1.0.2-254c85f");
        char r2[900]; snprintf(r2, sizeof(r2), "%s/real.elf", PB_DIR); put_hex(r2, HEX_X_UNK);
        sweep_leftovers();
        ok(!exists(p) && !exists(q), "a PB_DIR .elf that does not start like an ELF goes, and its note with it");
        ok(exists(r2), "...and a real one stays");
        unlink(r2);
    }

    /* ================= the boot: keep, then launch what is not up (B4.4, B4.5) ================= */
    {
        char sp[900];
        snprintf(p, sizeof(p), "%s/ftpsrv.elf", PB_DIR); put_hex(p, HEX_B_FTP);
        snprintf(q, sizeof(q), "%s/.ftpsrv.ver", PB_DIR); put(q, "2.0\n" SHA_B_FTP "\nby=bundle");
        slot("ftpsrv", "ftpsrv-ps5.elf", HEX_B_FTP);
        slot_path("ftpsrv", "ftpsrv-ps5.elf", sp, sizeof(sp));
        snprintf(p, sizeof(p), "%s/ran/ftpsrv", SHOP_DATA_DIR); unlink(p);
        proc_clear(); proc_add("shadowmountplus.elf", 104); pm_flush();
        g_ports_open[0] = 0;
        g_autostart_off = 0;
        g_lastload[0] = 0;
        g_pb_log[0] = 0;
        payload_bootstrap(NULL);
        pms_ran rr;
        ok(strstr(g_lastload, "local/ftpsrv/ftpsrv-ps5.elf") != NULL,
           "a row that is not up is launched from Payload Manager's slot when the slot holds PB_DIR's bytes");
        ok(pl_ran_read("ftpsrv", &rr) && !strcmp(rr.by, "boot") && !strcmp(rr.sha, SHA_B_FTP),
           "...and the boot records what it started (by=boot)");
        ok(strstr(g_pb_log, "shadowmount=already-running") != NULL,
           "a payload Payload Manager lists as running is not started again, port or no port");
        int rows = 0;
        for (const char *z = g_pb_log; *z; z++) if (*z == '=') rows++;
        ok(rows == 5 && strstr(g_pb_log, "pms-installer=shipped") && strstr(g_pb_log, "kstuff=") &&
           strstr(g_pb_log, "ps4mount=kept(v0.6.1)"),
           "every row is in the boot log, each once, a kept one with its version");
        /* autostart off: our folder is still settled, nothing is started */
        snprintf(p, sizeof(p), "%s/kstuff.elf", PB_DIR); unlink(p);
        g_autostart_off = 1;
        g_loads = 0;
        payload_bootstrap(NULL);
        ok(exists(p) && g_loads == 0, "with autostart off the keep rule still runs (our folder only) and nothing starts");
        ok(has(g_pb_log, "autostart=off") && has(g_pb_log, "shadowmount=") && has(g_pb_log, "ftpsrv=") &&
           has(g_pb_log, "kstuff=shipped") && !has(g_pb_log, "disabled by the user"),
           "...and the boot log still says what the keep rule did to every row, then that autostart is off");
        g_autostart_off = 0;
    }

    /* ================= a download that did not finish, and one that was canceled (D2) ================= */
    {
        for (int k = 0; k < 2; k++) {
            pthread_mutex_lock(&g_job_mtx);
            memset(&g_job, 0, sizeof(g_job));
            g_job.id = 38 + k; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1;
            g_job.cancel = k;                         /* the dock's cancel, as pl_queue_dl_verb sets it */
            snprintf(g_job.url, sizeof(g_job.url), "%s", "https://example.invalid/x.elf");
            snprintf(g_job.path, sizeof(g_job.path), "%s/x.elf.part", PB_DIR);
            snprintf(g_job.final, sizeof(g_job.final), "%s/x.elf", PB_DIR);
            snprintf(g_job.item, sizeof(g_job.item), "omnipad");
            snprintf(g_job.name, sizeof(g_job.name), "x.elf");
            pthread_mutex_unlock(&g_job_mtx);
            g_dl_cancel = k;
            dl_worker(NULL);
            g_dl_cancel = 0;
            char smsg[200] = {0}, jmsg[300];
            pthread_mutex_lock(&g_job_mtx);
            for (int i = 0; i < g_job.nsteps; i++)
                if (!strcmp(g_job.steps[i].k, "download")) snprintf(smsg, sizeof(smsg), "%s", g_job.steps[i].msg);
            snprintf(jmsg, sizeof(jmsg), "%s", g_job.msg);
            int err_state = g_job.state == JOB_ERROR;
            pthread_mutex_unlock(&g_job_mtx);
            err_state = err_state && job_step_is("download", "error");     /* it takes g_job_mtx itself */
            char *dj = pl_payloads_reply("/api/payloads");
            const char *jb = dj ? strstr(dj, "\"job\":{") : NULL;
            if (k == 0) {
                ok(err_state && !strcmp(smsg, "The download did not finish (no network in a test).") &&
                   !strcmp(jmsg, smsg),
                   "a download that did not finish says so in a sentence, the transport's words in brackets - on its step and as the job's msg (the PS4's words)");
                ok(has(jb, "\"state\":\"error\"") && has(jb, "\"outcome\":\"failed\",") &&
                   has(jb, "\"err\":\"The download did not finish (no network in a test).\"}"),
                   "...and A1's job: error, failed, and that sentence as `err`, which a PC's mirror shows");
            } else {
                ok(err_state && !strcmp(smsg, "Canceled") && !bare_code(smsg) &&
                   !strcmp(jmsg, "The download did not finish (canceled)."),
                   "a canceled download's step says Canceled, as the PS4's does, and never the bare word the transport gave");
                ok(has(jb, "\"state\":\"canceled\"") && has(jb, "\"outcome\":\"\",") && has(jb, "\"err\":\"\"}"),
                   "...and A1's job, run for real through dl_worker: canceled, outcome \"\", no error sentence");
            }
            free(dj);
        }
        /* THE TRANSPORT'S RAW WORDS ARE MADE PLAIN before they go in the brackets: the https lane
           writes "<step>=0x<code>" and "(0x<code>)", the plain one "cannot write <path>", and the
           sentence is what every PC's mirror row and the mount lane's error row show */
        static const char *const RAW[4][2] = {
            { "the connection dropped at 12 bytes (0x80431234)", "The download did not finish (the connection dropped at 12 bytes)." },
            { "connect=0x80431234", "The download did not finish (this console's connection to that site failed)." },
            { "cannot write /mnt/usb0/homebrew/x.elf.part", "The download did not finish (the file could not be created on that drive)." },
            { "this console refused the site's security certificate (0x8095f006)",
              "The download did not finish (this console refused the site's security certificate)." } };
        int plain_ok = 1, plain_a1 = 1;
        char plain_bad[400] = "";
        for (int k = 0; k < 4; k++) {
            pthread_mutex_lock(&g_job_mtx);
            memset(&g_job, 0, sizeof(g_job));
            g_job.id = 50 + k; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1;
            snprintf(g_job.url, sizeof(g_job.url), "err:%s", RAW[k][0]);
            snprintf(g_job.path, sizeof(g_job.path), "%s/x.elf.part", PB_DIR);
            snprintf(g_job.final, sizeof(g_job.final), "%s/x.elf", PB_DIR);
            snprintf(g_job.item, sizeof(g_job.item), "omnipad");
            snprintf(g_job.name, sizeof(g_job.name), "x.elf");
            pthread_mutex_unlock(&g_job_mtx);
            dl_worker(NULL);
            char smsg[200] = {0}, jmsg[300];
            pthread_mutex_lock(&g_job_mtx);
            for (int i = 0; i < g_job.nsteps; i++)
                if (!strcmp(g_job.steps[i].k, "download")) snprintf(smsg, sizeof(smsg), "%s", g_job.steps[i].msg);
            snprintf(jmsg, sizeof(jmsg), "%s", g_job.msg);
            pthread_mutex_unlock(&g_job_mtx);
            if (strcmp(smsg, RAW[k][1]) || strcmp(jmsg, RAW[k][1])) {
                plain_ok = 0;
                snprintf(plain_bad, sizeof(plain_bad), "%s -> step '%s', msg '%s'", RAW[k][0], smsg, jmsg);
            }
            char *dj = pl_payloads_reply("/api/payloads");
            const char *jb = dj ? strstr(dj, "\"job\":{") : NULL;
            char want[260];
            snprintf(want, sizeof(want), "\"err\":\"%s\"}", RAW[k][1]);
            /* within the job object only: it ends at that `err` */
            const char *we = jb ? strstr(jb, want) : NULL;
            if (!we) plain_a1 = 0;
            for (const char *p = jb; we && p < we + strlen(want); p++)
                if (!strncmp(p, "0x8", 3) || !strncmp(p, "/mnt/", 5)) plain_a1 = 0;
            free(dj);
        }
        if (!plain_ok) printf("  the first one that was not: %s\n", plain_bad);
        ok(plain_ok, "a download's sentence carries the transport's words made plain - no raw code, no path - on its step and as the job's msg");
        ok(plain_a1, "...and A1's job `err`, which every PC's mirror row shows, holds that same plain sentence and no code or path");
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ================= a step done in place moves sig, never usig (A1) ================= */
    {
        wait_idle(5000);
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 40; g_job.state = JOB_DOWNLOAD; g_job.total = 100; g_job.done = 50;
        snprintf(g_job.item, sizeof(g_job.item), "psbox-cloud-gaming");
        snprintf(g_job.platform, sizeof(g_job.platform), "PS5");
        pl_job_step_locked("download", "", "doing", "");
        pl_job_step_locked("unpack", "", "todo", "");
        pthread_mutex_unlock(&g_job_mtx);
        char s1[20], u1[20], s2[20], u2[20], s3[20], u3[20];
        char *a = pl_payloads_reply("/api/payloads");
        sig_pair(a, s1, u1);
        /* the download finishes IN PLACE: the same two steps, the same pct and state, and no writer
           moves g_pl_gen - only the step's own state changed */
        pthread_mutex_lock(&g_job_mtx);
        pl_job_step_locked("download", "", "done", "");
        int two = g_job.nsteps == 2;
        pthread_mutex_unlock(&g_job_mtx);
        char *b = pl_payloads_reply("/api/payloads");
        sig_pair(b, s2, u2);
        char *c = pl_payloads_reply("/api/payloads");
        sig_pair(c, s3, u3);
        ok(two && s1[0] && s2[0] && strcmp(s1, s2) != 0,
           "a step marked done in place (no new step, the same pct and state) moves A1's sig, so a ?sig= reader repaints the steps");
        ok(u1[0] && !strcmp(u1, u2),
           "...and leaves usig alone: a step's progress is no reason for an update check");
        ok(!strcmp(s2, s3) && !strcmp(u2, u3), "...and a reply with nothing changed moves neither");
        /* NEW WORDS IN PLACE: the same k and state, another sentence - the page posts a second
           partners step, or a step's words move on */
        char s4[20], u4[20];
        pthread_mutex_lock(&g_job_mtx);
        pl_job_step_locked("unpack", "", "todo", "Waiting for the download");
        int still_two = g_job.nsteps == 2;
        pthread_mutex_unlock(&g_job_mtx);
        char *d = pl_payloads_reply("/api/payloads");
        sig_pair(d, s4, u4);
        ok(still_two && s4[0] && strcmp(s3, s4) != 0 && !strcmp(u3, u4),
           "a step given new words in place (the same k and state) moves sig too, never usig - a PC's mirror shows the new words");
        free(d);
        free(a); free(b); free(c);
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ================= the console's own download asked to restart: what its step says (C3.3, D2) ================= */
    {
        /* 0: a game is running - decided against; 1: running by its port only, with no process to
           stop - tried and failed; 2: another restart is running - busy */
        static const char *const SAY[3] = {
            "A game is running",
            "It is not in Payload Manager's list, so it was not restarted - start it from its tile",
            "Another restart was running" };
        static const char *const STATE[3] = { "skipped", "error", "skipped" };
        static const char *const WHY[3] = { "game-running", "no-process", "busy" };
        static const char *const RWORD[3] = { "skipped", "failed", "busy" };
        char rel[900], sp[900];
        snprintf(rel, sizeof(rel), "%s/rel-smp.elf", ROOTDIR);
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        slot_path("shadowmountplus", "shadowmountplus.elf", sp, sizeof(sp));
        for (int k = 0; k < 3; k++) {
            put_hex(rel, k == 1 ? HEX_OLD_SMP : HEX_NEW_SMP);    /* other bytes than the slot's, each time */
            proc_clear();
            if (k != 1) proc_add("shadowmountplus.elf", 104);
            pm_flush();
            g_ports_open[0] = k == 1 ? 10101 : 0;
            snprintf(g_fake_tid, sizeof(g_fake_tid), "%s", k == 0 ? "PPSA01234" : "");
            if (k == 2) { pthread_mutex_lock(&g_rs_lock); g_rs_busy = 1; pthread_mutex_unlock(&g_rs_lock); }
            pthread_mutex_lock(&g_job_mtx);
            memset(&g_job, 0, sizeof(g_job));
            g_job.id = 41 + k; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1;
            g_job.want_restart = 1;
            snprintf(g_job.url, sizeof(g_job.url), "file:%s", rel);
            snprintf(g_job.path, sizeof(g_job.path), "%s/shadowmountplus.elf.part", PB_DIR);
            snprintf(g_job.final, sizeof(g_job.final), "%s/shadowmountplus.elf", PB_DIR);
            snprintf(g_job.tag, sizeof(g_job.tag), "%s", k == 1 ? "0.9" : "1.1");
            snprintf(g_job.pm_file, sizeof(g_job.pm_file), "shadowmountplus.elf");
            snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
            snprintf(g_job.item, sizeof(g_job.item), "shadowmountplus");
            snprintf(g_job.name, sizeof(g_job.name), "shadowmountplus.elf");
            pthread_mutex_unlock(&g_job_mtx);
            dl_worker(NULL);
            if (k == 2) { pthread_mutex_lock(&g_rs_lock); g_rs_busy = 0; pthread_mutex_unlock(&g_rs_lock); }
            char rmsg[200] = {0}, rstate[16] = {0}, jwhy[48], jrw[16], step[400];
            pthread_mutex_lock(&g_job_mtx);
            for (int i = 0; i < g_job.nsteps; i++)
                if (!strcmp(g_job.steps[i].k, "restart")) {
                    snprintf(rmsg, sizeof(rmsg), "%s", g_job.steps[i].msg);
                    snprintf(rstate, sizeof(rstate), "%s", g_job.steps[i].state);
                }
            snprintf(jwhy, sizeof(jwhy), "%s", g_job.why);
            snprintf(jrw, sizeof(jrw), "%s", g_job.restart);
            int staged = g_job.state == JOB_DONE && !strcmp(g_job.outcome, "staged");
            pthread_mutex_unlock(&g_job_mtx);
            char what[300];
            snprintf(what, sizeof(what), "case %d: the restart step is %s and says \"%s\" (got %s \"%s\"), the job staged", k,
                     STATE[k], SAY[k], rstate, rmsg);
            ok(staged && !strcmp(rstate, STATE[k]) && !strcmp(rmsg, SAY[k]) && !bare_code(rmsg), what);
            snprintf(what, sizeof(what), "case %d: ...and the reason code stays in the job's why (%s, got %s/%s)", k,
                     WHY[k], jwhy, jrw);
            ok(!strcmp(jwhy, WHY[k]) && !strcmp(jrw, RWORD[k]), what);
            pl_route_job(1);
            char ewhy[80]; snprintf(ewhy, sizeof(ewhy), "\"why\":\"%s\"}", WHY[k]);
            int ej = has(g_reply, ewhy);
            pl_route_queue(1);
            snprintf(step, sizeof(step), "\"k\":\"restart\",\"state\":\"%s\",\"msg\":\"%s\"}", STATE[k], SAY[k]);
            snprintf(what, sizeof(what), "case %d: ...the same words on the console's own queue row, the code in /api/engine/job's why", k);
            ok(ej && has(g_reply, step), what);
            char *dj = pl_payloads_reply("/api/payloads");
            snprintf(what, sizeof(what), "case %d: ...and in A1's job, which every PC mirrors (D1.1)", k);
            ok(has(dj ? strstr(dj, "\"job\":{") : NULL, step), what);
            free(dj);
        }
        unlink(rel);
        snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.shadowmountplus.ver", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.shadowmountplus.elf.ver", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/shadowmountplus", ROOTDIR); rmtree(p);
        proc_clear(); pm_flush();
        g_ports_open[0] = 0; g_fake_tid[0] = 0;
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    carried_payload();
    carried_by_hand();
    d2_project_identity();
    d2_retired();
    /* 4.0.4: the build's own table outranks a contradicting claim (C1), and the primary is the newest copy (C3) */
    c404_table_and_newest();

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

FUNCS2 = ("hexval", "qparam_raw", "qparam", "qparam_fit", "json_escape", "ver_trim", "path_ext_is",
          "pm_stem", "ver_cmp", "tls_boot_mark", "now_ms_local", "write_all_checked", "slurp",
          "json_str_after_lim", "pkg_content_id", "pms_file_stem", "pms_name_is_bundled",
          "pb_name_is_bundled", "dl_note_path", "dl_take_note", "dl_taken_version", "dl_taken_note",
          "pms_sha256_init", "pms_sha256_block", "pms_sha256_update", "pms_sha256_final",
          "sha256_file", "pm_layout2", "pm_slot_filename", "pm_autoload_lines", "pm_autoload_read", "pm_slot_pick",
          "pm_slot_find", "pm_slot_meta", "pms_part_name", "pb_stage_named", "pm_send", "pm_get",
          "pm_list_get_ex", "pm_list_get", "pm_running_ex", "pm_running", "title_has_data", "app_ids_json",
          "pb_downloaded_find", "bundle_version_of", "queue_row_of", "sweep_unlink", "sweep_leftovers",
          "pb_log_add", "is_incoming_upload", "pl_stem_installs", "pl_place_max", "payload_place_vet", "job_set",
          # D2: replace_other is honoured only on a POST carrying the page's own mark (R14)
          "req_header_value", "pms_request_marked",
          # 4.0.0: the shared reader's json_str_after, and the one-HTTP-read probe (E1/E7.7)
          "json_str_after", "connect_deadline", "http_probe_port_ok", "http_memo_row_locked", "port_http_ask",
          "port_http_alive", "port_http_forget", "port_http_starting")

# Lifted after the payload facts block, because they call into it: the console's own download, how
# it ends, its note, and the archive step that follows it; and (D2) the Run lane's stager, the sixth
# writer of a Payload Manager slot.
FUNCS2_AFTER = ("dl_note_text", "dl_job_end_locked", "dl_job_end", "ar_progress", "job_archive_step",
                # 4.0.4 (Wi-Fi): the download picks a dropped pull up in place
                "dl_part_bytes", "dl_job_msg", "dl_fetch_resuming", "dl_worker",
                "pb_stage_for_pldmgr", "pb_carried_twin", "pb_twin_first")
# ...which an older server.c does not have (program2 leaves them out of one whose dl_worker calls neither)
FUNCS2_SINCE_404 = ("dl_part_bytes", "dl_job_msg", "dl_fetch_resuming")

REGIONS2 = (
    ("static const char PM_HDR_TAIL[]", "'C','o','n'"),
    ("/* ---------------- SHA-256 ---", "#define PMS_ROR"),
    ("#define PATH_TOO_LONG_JSON", "#define QFIT_REFUSAL"),
    ("#define PM_LIST_MAX", "#define PM_LIST_MAX"),
    ("#define PM_LIST_TTL_MS", "#define PM_LIST_TTL_MS"),
    ("enum { JOB_IDLE = 0", "int       ar_keep;"),
    ("/* ---- 3.99.5: A PAYLOADS & HOMEBREWS JOB", "struct { char k[12];"),
    ("} dl_job_t;", "static pthread_mutex_t g_job_mtx"),
    ("/* A local (USB / already-on-console) install in flight.", "static pthread_mutex_t g_linst_lock"),
    ("static const char *APP_DATA_ROOTS[] = {", "\"/mnt/ext1/user/app\", \"/mnt/ext2/user/app\", NULL };"),
    ("static const char *HB_ROOTS[] = {", "};"),
    ("/* ---- PAYLOAD FACTS: the locks", "const char *by, const char *host, const char *eboot);"),
    ("#define NOTE_HASH_MAX", "#define NOTE_HASH_MAX"),
    # 4.0.0 (E7.8): the installer's ceiling; (E1/E7.7) the HTTP probe's memo
    ("#define PLACE_INSTALLER_MAX_BYTES", "#define PLACE_INSTALLER_MAX_BYTES"),
    ("#define HTTP_PROBE_TTL_MS", "static pthread_mutex_t g_http_lock"),
)


# ======================= program 7: one press finishes an update (4.0.0) =======================
# The payload-facts program again (program 2's body and helpers), with a driver of its own, compiled once
# for each value of the two switches that matter (CONTRACT D Tests 6): PLDMGR_SELF_UPDATE 1 with
# PLDMGR_HANDOVER_AUTO 0 (the source), 1 with 1 (after H9), and 0 with 0 (a failed H9). Beside the fake
# Payload Manager it runs an elfldr that "starts" the ELF it is sent (a new pldmgr pid, its version, its
# autoload waiting) and an HTTP service standing for Kraken Mount, which counts every connection and
# every GET line - a connection with no GET line is a bare connect-and-close (S31).
HELPERS_END7 = "/* ================= ONE PROJECT PER SLOT"
DRIVER7 = r'''
/* ---- program 7's own services ---- */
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
/* elfldr: an ELF sent whole "starts" - the old pldmgr.elf goes (killed by name), a new one comes with the
   version its marker says, and its autoload - "disabled" for its first g_elf_disabled answers, as the real
   one starts (F2: its HTTP service and a repository refresh come before its autoload), then
   g_elf_auto; a connection that sends nothing is a probe */
static volatile int g_elf_conns, g_elf_sends, g_elf_starts = 1, g_elf_disabled = 3;
static char g_elf_auto[24] = "waiting";
static void *elfldr_thread(void *arg) {
    int ls = *(int *)arg;
    for (;;) {
        int c = accept(ls, NULL, NULL);
        if (c < 0) continue;
        static char all[1 << 16];
        size_t al = 0; ssize_t r;
        while ((r = read(c, all + al, sizeof(all) - 1 - al)) > 0) { al += (size_t)r; if (al >= sizeof(all) - 1) break; }
        close(c);
        g_elf_conns++;
        if (al < 4 || memcmp(all, "\x7f" "ELF", 4)) continue;
        g_elf_sends++;
        if (!g_elf_starts) continue;
        const char *m = memmem(all, al, "PLDMGR_VER:", 11);
        pthread_mutex_lock(&g_fk);
        for (int i = 0; i < g_nproc; i++)
            if (!strcmp(g_proc[i].name, "pldmgr.elf")) { g_proc[i] = g_proc[--g_nproc]; i--; }
        if (g_nproc < 32) { snprintf(g_proc[g_nproc].name, 64, "pldmgr.elf"); g_proc[g_nproc++].pid = g_nextpid++; }
        if (m) snprintf(g_pm_running, sizeof(g_pm_running), "%s", m + 11);
        g_pm_pending[0] = 0;
        snprintf(g_pm_auto_state, sizeof(g_pm_auto_state), "%s", g_elf_disabled > 0 ? "disabled" : g_elf_auto);
        snprintf(g_pm_auto_next, sizeof(g_pm_auto_next), "%s", g_elf_auto);
        g_pm_disabled_for = g_elf_disabled;
        pthread_mutex_unlock(&g_fk);
    }
    return NULL;
}
/* Kraken Mount's HTTP service: every connection counted, and every one that asked "GET / HTTP/1.0" */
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
        while ((r = read(c, req + got, sizeof(req) - 1 - got)) > 0) {
            got += (size_t)r; req[got] = 0;
            if (strstr(req, "\r\n\r\n")) break;
        }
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
static const char *g_body7;
static void ho_route(int fd, const char *raw) { pl_route_handover(fd, raw, g_body7); }
static void ro_route(int fd, const char *raw) { pl_route_run_once(fd, raw, g_body7); }
static void pmho_route(int fd, const char *raw) { pl_route_pldmgr_handover(fd, raw); }
static void pmrb_route(int fd, const char *raw) { pl_route_pldmgr_rollback(fd, raw); }
static void dfr_route(int fd, const char *raw) { (void)raw; pl_route_deferred(fd); }
static void restarted_route(int fd, const char *raw) { pl_route_restarted(fd, raw); }
/* a record's state and hand-over once it has ended (or "" after `ms`) */
static void rid_wait(int id, char *state, char *ho, int ms) {
    state[0] = ho[0] = 0;
    for (int i = 0; i < ms / 20; i++) {
        pthread_mutex_lock(&g_rs_lock);
        pl_rs_t *e = pl_rs_find_locked(id);
        if (e) { snprintf(state, 8, "%s", e->state); snprintf(ho, 12, "%s", e->ho); }
        int busy = g_rs_busy;
        pthread_mutex_unlock(&g_rs_lock);
        if (state[0] && strcmp(state, "doing") && !busy) return;
        usleep(20000);
    }
}
static int rid_step(int id, const char *k, const char *st) {
    int hit = 0;
    pthread_mutex_lock(&g_rs_lock);
    pl_rs_t *e = pl_rs_find_locked(id);
    for (int i = 0; e && i < e->nst; i++) if (!strcmp(e->steps[i].k, k) && !strcmp(e->steps[i].st, st)) hit = 1;
    pthread_mutex_unlock(&g_rs_lock);
    return hit;
}
static int rid_of(const char *r) { const char *p = r ? strstr(r, "\"rid\":") : NULL; return p ? atoi(p + 6) : 0; }
static int deferred_has(const char *stem, const char *action) {
    int hit = 0;
    pthread_mutex_lock(&g_defer_lock);
    for (int i = 0; i < g_defer_n; i++) if (!strcmp(g_defer[i].stem, stem) && !strcmp(g_defer[i].action, action)) hit = 1;
    pthread_mutex_unlock(&g_defer_lock);
    return hit;
}
static void deferred_clear(void) { pthread_mutex_lock(&g_defer_lock); g_defer_n = 0; pthread_mutex_unlock(&g_defer_lock); }
/* the REAL table ticked: its rows, a minute of clear made to have passed, and the acts let end */
static int defer_rows7(void) { pthread_mutex_lock(&g_defer_lock); int n = g_defer_n; pthread_mutex_unlock(&g_defer_lock); return n; }
static void defer_due(void) {
    /* a minute ago - below zero in the first minute after the machine booted, which the
       table reads as set like any other value; only exactly 0 means "not set", so that one is stepped over */
    long long v = now_ms_local() - 61000;
    if (!v) v = -1;
    pthread_mutex_lock(&g_defer_lock);
    for (int i = 0; i < g_defer_n; i++) g_defer[i].clear_since = v;
    pthread_mutex_unlock(&g_defer_lock);
}
static long long defer_clear_of(const char *stem) {
    long long v = -1;
    pthread_mutex_lock(&g_defer_lock);
    for (int i = 0; i < g_defer_n; i++) if (!strcmp(g_defer[i].stem, stem)) v = g_defer[i].clear_since;
    pthread_mutex_unlock(&g_defer_lock);
    return v;
}
static void defer_settle7(void) {                     /* no row's act running, and the restart lane free */
    for (int i = 0; i < 1500; i++) {
        int acting = 0;
        pthread_mutex_lock(&g_defer_lock);
        for (int k = 0; k < g_defer_n; k++) if (g_defer[k].acting) acting = 1;
        pthread_mutex_unlock(&g_defer_lock);
        pthread_mutex_lock(&g_rs_lock); int b = g_rs_busy; pthread_mutex_unlock(&g_rs_lock);
        if (!acting && !b) { usleep(50000); return; }
        usleep(20000);
    }
}
static long fsz7(const char *p) { struct stat st; return stat(p, &st) ? -1 : (long)st.st_size; }
/* a file of `size` bytes whose first bytes are `hex` (the rest a hole): a big payload, cheaply */
static int mk_big(const char *path, const char *hex, long long size) {
    unsigned char b[256]; size_t n = unhex(hex, b);
    int fd = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) return 0;
    int good = write(fd, b, n) == (ssize_t)n && ftruncate(fd, (off_t)size) == 0;
    close(fd);
    return good;
}
static void pm_state(const char *run, const char *pend, const char *autos) {
    pthread_mutex_lock(&g_fk);
    snprintf(g_pm_running, sizeof(g_pm_running), "%s", run);
    snprintf(g_pm_pending, sizeof(g_pm_pending), "%s", pend);
    snprintf(g_pm_auto_state, sizeof(g_pm_auto_state), "%s", autos);
    pthread_mutex_unlock(&g_fk);
}
/* the remembered pm_self forgotten, so the next reader asks */
static void pm_self_forget(void) {
    for (int k = 0; k < 2; k++) {
        pthread_mutex_lock(&g_pm_self_lock);
        g_pm_self.running[0] = g_pm_self.pending[0] = 0; g_pm_self.at = g_pm_self.ok_at = 0;
        pthread_mutex_unlock(&g_pm_self_lock);
        for (int i = 0; i < 400; i++) {           /* a refresher still running ends first - then forgotten again */
            pthread_mutex_lock(&g_pm_self_lock); int r = g_pm_self.refreshing; pthread_mutex_unlock(&g_pm_self_lock);
            if (!r) break;
            usleep(10000);
        }
    }
}
/* the refresh a reader kicked has ended */
static void pm_self_wait(void) {
    for (int i = 0; i < 500; i++) {
        pthread_mutex_lock(&g_pm_self_lock); int r = g_pm_self.refreshing; pthread_mutex_unlock(&g_pm_self_lock);
        if (!r) return;
        usleep(10000);
    }
}
/* move what Payload Manager last said, and when it was last asked, `ms` into the past */
static void pm_self_age(long long ok_ms, long long at_ms) {
    pthread_mutex_lock(&g_pm_self_lock);
    g_pm_self.ok_at -= ok_ms; g_pm_self.at -= at_ms;
    pthread_mutex_unlock(&g_pm_self_lock);
}
static int file_has(const char *path, const char *needle) {
    char b[4096]; readf(path, b, sizeof(b)); return strstr(b, needle) != NULL;
}
/* the writer of a FIFO: there is none until the reply has been made - and when the reply has not
   been made for 20 s, because it waits for one (g_fifo_waited), it opens and writes, so the test ends red and
   not never. (REWRITTEN 4.0.0: the order, not milliseconds.) */
static volatile int g_fifo_go, g_fifo_waited;
static void *fifo_writer(void *arg) {
    char *path = (char *)arg;
    for (int i = 0; !g_fifo_go && i < 2000; i++) usleep(10000);
    if (!g_fifo_go) {
        g_fifo_waited = 1;
        int f = open(path, O_WRONLY);
        if (f >= 0) { if (write(f, "6.6.6\n", 6) < 0) {} close(f); }
    }
    free(path);
    return NULL;
}
/* 4.0.0: the HTTP probe's memory as a test wants it - one port, its answer, how old that is (below zero: from
   later than now, so it stays young however long a machine takes), and for how much longer "no answer" is
   only a start that has not finished; 0 forgets everything */
static void http_memo_set(int port, int up, long long age_ms, long long soon_ms) {
    long long now = now_ms_local();
    pthread_mutex_lock(&g_http_lock);
    memset(g_http_memo, 0, sizeof(g_http_memo));
    if (port) {
        g_http_memo[0].port = port;
        g_http_memo[0].up = up;
        g_http_memo[0].at = now - age_ms ? now - age_ms : 1;
        g_http_memo[0].soon = soon_ms ? now + soon_ms : 0;
    }
    pthread_mutex_unlock(&g_http_lock);
}
static int probed7(int port) { for (int i = 0; i < g_nprobed; i++) if (g_probed[i] == port) return 1; return 0; }
/* is `stem` in the reply's live_x? */
static int live_x_has(const char *d, const char *stem) {
    char n[100];
    const char *x = d ? strstr(d, "\"live_x\":[") : NULL, *e = x ? strchr(x, ']') : NULL;
    snprintf(n, sizeof(n), "{\"n\":\"%s\",", stem);
    const char *h = x ? strstr(x, n) : NULL;
    return h && h < e;
}
/* the console's own download of one payload, run whole */
static void dl7(int id, const char *item, const char *file, const char *hex, const char *tag, int restart) {
    char rel[900];
    snprintf(rel, sizeof(rel), "%s/rel7-%s", ROOTDIR, file); put_hex(rel, hex);
    pthread_mutex_lock(&g_job_mtx);
    pl_phb_job_keep_locked();
    memset(&g_job, 0, sizeof(g_job));
    g_job.id = id; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1; g_job.want_restart = restart;
    snprintf(g_job.url, sizeof(g_job.url), "file:%s", rel);
    snprintf(g_job.path, sizeof(g_job.path), "%s/%s.part", PB_DIR, file);
    snprintf(g_job.final, sizeof(g_job.final), "%s/%s", PB_DIR, file);
    snprintf(g_job.tag, sizeof(g_job.tag), "%s", tag);
    snprintf(g_job.pm_file, sizeof(g_job.pm_file), "%s", file);
    snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
    snprintf(g_job.item, sizeof(g_job.item), "%s", item);
    snprintf(g_job.name, sizeof(g_job.name), "%s", file);
    pthread_mutex_unlock(&g_job_mtx);
    dl_worker(NULL);
    unlink(rel);
}
/* the job's row as this console's Queue and every PC's mirror of it read it: its end, and one step. What a
   worker writes there comes when the worker ends, after its row of the deferred table went: waited for, 15 s
   at most. */
static void q_route7(int fd, const char *raw) { (void)raw; pl_route_queue(fd); }
static int row7(const char *outcome, const char *how, const char *next, const char *k, const char *state, const char *msg) {
    char tail[200], step[260], got[4096];
    int good = 0;
    snprintf(tail, sizeof(tail), "\"outcome\":\"%s\",\"staged_how\":\"%s\",\"next\":\"%s\"", outcome, how, next);
    if (msg && msg[0]) snprintf(step, sizeof(step), "{\"k\":\"%s\",\"state\":\"%s\",\"msg\":\"%s", k, state, msg);
    else snprintf(step, sizeof(step), "{\"k\":\"%s\",\"state\":\"%s\"}", k, state);
    for (int i = 0; !good && i < 750; i++) {
        if (i) usleep(20000);
        snprintf(got, sizeof(got), "%s", route(q_route7, "/api/queue"));
        good = has(got, tail) && (!k[0] || has(got, step));
    }
    if (!good) printf("  (the row: %s)\n", got);
    return good;
}
static void step_route7(int fd, const char *raw) { pl_route_step(fd, raw); }
/* Payload Manager's placement, with the power going at one rename (-99) */
static int place7(const char *src, const char *sha, const char *ver, int *same, int cut, const char *at) {
    static char dst[760];
    volatile int rc = 0;
    g_cut = cut;
    snprintf(g_cut_at, sizeof(g_cut_at), "%s", at ? at : "");
    *same = 0;
    pthread_mutex_lock(&g_stage_lock);
    if (setjmp(g_cut_jb)) rc = -99;
    else rc = pl_stage_pldmgr_self(src, sha, ver, "", dst, sizeof(dst), same);
    pthread_mutex_unlock(&g_stage_lock);
    g_cut = 0;
    return rc;
}
/* which file the placement record names (its base name, "" none) */
static const char *rec7(void) {
    static char p[760];
    char s[80], v[40];
    if (!pldmgr_placed_read(p, sizeof(p), s, sizeof(s), v, sizeof(v))) return "";
    return pl_base(p);
}
static int parts_in(const char *dir) {
    int n = 0;
    DIR *d = opendir(dir);
    struct dirent *de;
    while (d && (de = readdir(d)) != NULL) if (strstr(de->d_name, ".part-")) n++;
    if (d) closedir(d);
    return n;
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    char p[900], q[900], sp[900], self_dir[900], rq[1600], st7[16], ho7[16];
    const char *r;
    /* the bundle, as program 2's */
    {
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
    }
    mkdirs(PB_DIR); mkdirs(TAKEN_DIR);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local", ROOTDIR); mkdirs(p);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/.layout", ROOTDIR); put(p, "2\n");
    snprintf(self_dir, sizeof(self_dir), "%s/data/pldmgr/payloads/pldmgr", ROOTDIR);
    static int lpm, lelf, lhttp;
    int hport = 0;
    lpm = listen_any(&g_pm_port);
    lelf = listen_any(&g_elfldr_port);
    lhttp = listen_any(&hport);
    { pthread_t t; pthread_create(&t, NULL, pm_thread, &lpm); pthread_detach(t); }
    { pthread_t t; pthread_create(&t, NULL, elfldr_thread, &lelf); pthread_detach(t); }
    { pthread_t t; pthread_create(&t, NULL, http_thread, &lhttp); pthread_detach(t); }
    int elf_port = g_elfldr_port;
    proc_clear(); proc_add("pldmgr.elf", 85); pm_flush();

    /* ================= D4.1: Payload Manager's own update ================= */
    {
        char pb[900], dst[900], old[900], placed[900], m[2048];
        snprintf(pb, sizeof(pb), "%s/pldmgr_v0.6.5.elf", PB_DIR); put_hex(pb, HEX_PM_065);
        slot("pldmgr", "pldmgr_v0.6.0.elf", HEX_PM_062);                    /* the dead slot, as measured */
        slot_path("pldmgr", "pldmgr_v0.6.0.elf", sp, sizeof(sp));
        mkdirs(self_dir);
        snprintf(old, sizeof(old), "%s/pldmgr_v0.6.3.elf", self_dir); put_hex(old, HEX_PM_062);  /* the owner's */
        snprintf(dst, sizeof(dst), "%s/pldmgr_v0.6.5.elf", self_dir);
        snprintf(placed, sizeof(placed), "%s/pldmgr-placed.json", SHOP_DATA_DIR);
        pm_state("0.6.3", "", "disabled");
        pm_self_forget();
        char rr[32], pp[32];
        ok(pm_self_fetch(rr, sizeof(rr), pp, sizeof(pp)) && !strcmp(rr, "0.6.3") && !pp[0],
           "D4.3: Payload Manager's own /list_payloads names the version that runs (self.running_version)");
        /* the route answers before the pending check: Payload Manager's list is held until it has (REWRITTEN
           4.0.0: the order, not milliseconds - a loaded machine was red here with the code unchanged) */
        int sends0 = g_elf_sends, loads0 = g_loads;
        g_post_req = REQ_MARKED;
        g_pm_hold = 1;
        loop_watch();
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.5.elf&tag=0.6.5&by=pc&sha=" SHA_PM_065);
        int asked_here = g_loop_asks;
        g_loop_on = 0;
        int rid = rid_of(r);
#if PLDMGR_SELF_UPDATE
        ok(!strcmp(g_status, "200 OK") && has(r, "\"placed\":true") && has(r, "\"pldmgr_ver\":\"0.6.5\"") &&
           has(r, PLDMGR_HANDOVER_AUTO ? "\"handover\":\"pending\"" : "\"handover\":\"next-boot\"") && rid > 0,
           "D4.1: apply places Payload Manager and answers at once {placed, rid, handover}");
        ok(file_is(dst, HEX_PM_065) && file_is(sp, HEX_PM_062),
           "D4.1: ...into its self-update folder as pldmgr_v0.6.5.elf - its local/pldmgr slot is never written (AR24)");
        ok(file_is(old, HEX_PM_062) && file_is(pb, HEX_PM_065),
           "D4.1: ...an older copy beside it (the owner's 0.6.3) is left in place, and our own folder keeps its copy");
        readf(placed, m, sizeof(m));
        ok(has(m, "\"sha\":\"" SHA_PM_065 "\"") && has(m, "\"ver\":\"0.6.5\"") && has(m, "pldmgr_v0.6.5.elf") &&
           has(m, "\"prev_pending\":\"\""), "D4.2: pldmgr-placed.json names what this app placed");
        ok(asked_here == 0, "D4.1: the route answered before the pending_version check - with Payload Manager's list held until it had (the check runs on a worker)");
        {
            /* the pending check only reads: it holds no restart lane, so a restart pressed
               while it runs is not answered "busy" */
            pthread_mutex_lock(&g_rs_lock); int lb = g_rs_busy; pthread_mutex_unlock(&g_rs_lock);
            int other = pl_rs_begin("ftpsrv");
            ok(rid > 0 && !lb && other > 0,
               "D4.1 (F4): the placement's pending check holds no restart lane - a restart started meanwhile is not busy");
            /* ...and a record that holds no lane, ending, never frees the lane a restart holds */
            int watch = pl_rs_begin_ex("pldmgr-watch", 0);
            if (watch > 0) pl_rs_end(watch, 1, "", "");
            pthread_mutex_lock(&g_rs_lock); int still = g_rs_busy && g_rs_lane_id == other; pthread_mutex_unlock(&g_rs_lock);
            ok(watch > 0 && still,
               "D4.1 (F4): ...and a record that holds no lane, ending, leaves the lane to the restart that holds it");
            if (other > 0) pl_rs_end(other, 1, "", "");
        }
        pm_state("0.6.3", "0.6.5", PLDMGR_HANDOVER_AUTO ? "disabled" : "disabled");
        g_pm_hold = 0;                          /* ...and what it answers then has the new copy waiting */
        g_elf_auto[0] = 0; snprintf(g_elf_auto, sizeof(g_elf_auto), "waiting");
        rid_wait(rid, st7, ho7, 15000);
        ok(rid_step(rid, "place", "done") && rid_step(rid, "pending", "done"),
           "D4.1: ...the worker saw Payload Manager list 0.6.5 as pending (self.pending_version)");
#if PLDMGR_HANDOVER_AUTO
        ok(!strcmp(st7, "done") && !strcmp(ho7, "done") && g_elf_sends == sends0 + 1 && g_pm_aborts >= 1 &&
           rid_step(rid, "abort", "done") && rid_step(rid, "verify", "done") && !strcmp(g_pm_running, "0.6.5"),
           "D4.4 (AUTO 1): the placement hands over at once - sent to elfldr, the new autoload aborted, 0.6.5 verified");
        ok(g_pm_auto_hdr == 0, "D4.4: autoload_status is polled WITHOUT Payload Manager's request header");
#else
        ok(!strcmp(st7, "done") && !strcmp(ho7, "next-boot") && g_elf_sends == sends0 && g_loads == loads0,
           "D4.4 (AUTO 0): no hand-over - the record ends \"starts at the next boot\", nothing sent to elfldr");
#endif
        /* Payload Manager's own /api/payloads facts: remembered, never one call per reply */
        pm_self_forget();
        char rr2[32], pp2[32];
        pm_self_fetch(rr2, sizeof(rr2), pp2, sizeof(pp2));
        int asks0 = g_pm_lp_asks;
        for (int i = 0; i < 5; i++) { char *d = pl_payloads_reply("/api/payloads"); free(d); }
        char *d = pl_payloads_reply("/api/payloads");
        char want_pm[120];
        snprintf(want_pm, sizeof(want_pm), "\"pm_self\":{\"running\":\"%s\",\"pending\":\"%s\"}", rr2, pp2);
        ok(d && has(d, want_pm) && g_pm_lp_asks == asks0,
           "D4.3: /api/payloads carries pm_self from the 30 s memory - six replies, no new question to Payload Manager");
        ok(d && has(d, PLDMGR_HANDOVER_AUTO ? "\"caps\":{\"pldmgr_self\":1,\"pldmgr_handover\":1,"
                                            : "\"caps\":{\"pldmgr_self\":1,\"pldmgr_handover\":0,") &&
           has(d, "\"handover\":1,\"run_once\":1,\"defer\":1,\"project\":1,\"load_slot\":1,\"own_copy\":1}"),
           "S41: caps says what this build can do");
        free(d);
        /* D4.2: the rollback removes exactly the file the record names, while its bytes are those */
        g_post_req = REQ_MARKED;
        r = route(pmrb_route, "/api/payloads/pldmgr-rollback");
        ok(!strcmp(g_status, "200 OK") && has(r, "\"removed\":true") && !exists(dst) && !exists(placed) &&
           file_is(old, HEX_PM_062) && file_is(sp, HEX_PM_062) && file_is(pb, HEX_PM_065),
           "D4.2: the rollback removes exactly the placed file and its record - the owner's 0.6.3, the slot and our folder untouched");
        pm_state("0.6.3", "", "disabled"); pm_self_forget();
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.5.elf&tag=0.6.5&by=pc&sha=" SHA_PM_065);
        rid_wait(rid_of(r), st7, ho7, 15000);
        put_hex(dst, HEX_X_UNK);                                                /* changed since */
        r = route(pmrb_route, "/api/payloads/pldmgr-rollback");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "sha_changed") && file_is(dst, HEX_X_UNK),
           "D4.2: ...and refuses, touching nothing, once that file's bytes changed");
        put_hex(dst, HEX_PM_065);
        /* not newer than what runs: refused, nothing written (what runs remembered - D4.3's memory) */
        pm_state("0.6.5", "", "disabled"); pm_self_forget();
        (void)pm_self_fetch(rr, sizeof(rr), pp, sizeof(pp));
        snprintf(q, sizeof(q), "%s/pldmgr_v0.6.2.elf", PB_DIR); put_hex(q, HEX_PM_062);
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.2.elf&tag=0.6.2&by=pc");
        snprintf(q, sizeof(q), "%s/pldmgr_v0.6.2.elf", self_dir);
        ok(!strcmp(g_status, "409 Conflict") && has(r, "pldmgr-not-newer") && has(r, "\"running\":\"0.6.5\"") && !exists(q),
           "D4.1: a copy not newer than the running Payload Manager is refused (it would never be handed off to)");
        /* ...and so is one of the SAME version: Payload Manager hands off only to a newer one */
        put_hex(dst, HEX_PM_062);                                 /* other bytes at the name: refused before */
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.5.elf&tag=0.6.5&by=pc&sha=" SHA_PM_065);
        ok(!strcmp(g_status, "409 Conflict") && has(r, "pldmgr-not-newer") && file_is(dst, HEX_PM_062),
           "D4.1: ...and so is a copy of the SAME version as the one that runs (not newer), nothing written");
        put_hex(dst, HEX_PM_065);
        /* NOTHING REMEMBERED: the route never asks Payload Manager on the accept loop - it
           places at once (a 1.6 s list does not delay it), and the worker compares with Payload Manager's
           own answer: not newer, so the copy this apply wrote is taken back out and the record put back */
        {
            char placed_before[2048], placed_after[2048], why7[48] = {0};
            readf(placed, placed_before, sizeof(placed_before));
            pm_self_forget();
            g_pm_hold = 1;
            loop_watch();
            r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.2.elf&tag=0.6.2&by=pc");
            int asked1 = g_loop_asks;
            g_loop_on = 0;
            int rid1 = rid_of(r), was_placed = exists(q);
            g_pm_hold = 0;
            rid_wait(rid1, st7, ho7, 20000);
            pthread_mutex_lock(&g_rs_lock);
            pl_rs_t *e1 = pl_rs_find_locked(rid1);
            if (e1) snprintf(why7, sizeof(why7), "%s", e1->why);
            pthread_mutex_unlock(&g_rs_lock);
            readf(placed, placed_after, sizeof(placed_after));
            ok(asked1 == 0 && !strcmp(g_status, "200 OK") && has(r, "\"placed\":true") && rid1 > 0 && was_placed,
               "D4.1 (F11): with nothing remembered of what runs, the route answers at once - placed - and never asks "
               "Payload Manager on the accept loop");
            ok(!strcmp(st7, "failed") && !strcmp(why7, "pldmgr-not-newer") && !exists(q) &&
               !strcmp(placed_before, placed_after) && rid_step(rid1, "place", "error"),
               "D4.1 (F11): ...the worker compares with Payload Manager's own answer: not newer - the copy this apply "
               "wrote is taken back out, the record put back as it was, the rid ends pldmgr-not-newer");
        }
        /* A MEMORY OF ANY AGE IS NOT WHAT RUNS NOW: quiet is not silence, so what the
           route remembers may be minutes old - the worker ALWAYS compares with Payload Manager's own first
           answer. The memory says 0.6.1 (answered 61 s ago, nobody asked since), 0.6.5 runs now, 0.6.2 is
           applied: the route places it (newer than what it remembers), the worker hears 0.6.5 - the copy this
           apply wrote is taken back out, the record put back, the rid ends pldmgr-not-newer (with compare
           off it ended not-pending and left 0.6.2 in the folder) */
        {
            char placed_before[2048], placed_after[2048], why7[48] = {0}, msg7[220] = {0};
            readf(placed, placed_before, sizeof(placed_before));
            pm_state("0.6.1", "", "disabled"); pm_self_forget();
            (void)pm_self_fetch(rr, sizeof(rr), pp, sizeof(pp));
            pm_state("0.6.5", "", "disabled");
            pm_self_age(61000, 61000);                            /* answered 61 s ago, nobody asked since */
            r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.2.elf&tag=0.6.2&by=pc");
            int rid1 = rid_of(r), was_placed = exists(q);
            rid_wait(rid1, st7, ho7, 20000);
            pthread_mutex_lock(&g_rs_lock);
            pl_rs_t *e1 = pl_rs_find_locked(rid1);
            if (e1) { snprintf(why7, sizeof(why7), "%s", e1->why); snprintf(msg7, sizeof(msg7), "%s", e1->msg); }
            pthread_mutex_unlock(&g_rs_lock);
            readf(placed, placed_after, sizeof(placed_after));
            ok(!strcmp(g_status, "200 OK") && has(r, "\"placed\":true") && has(r, "\"running_was\":\"0.6.1\"") &&
               rid1 > 0 && was_placed && !strcmp(st7, "failed") && !strcmp(why7, "pldmgr-not-newer") && !exists(q) &&
               !strcmp(placed_before, placed_after) && rid_step(rid1, "place", "error") && has(msg7, "taken back out"),
               "D4.1: a remembered Payload Manager of any age is not what runs now - 0.6.1 remembered from 61 s "
               "ago, 0.6.5 runs: 0.6.2 is placed, the worker's own first answer finds it not newer, the copy taken "
               "back out, the record put back, the rid ends pldmgr-not-newer");
            if (strcmp(why7, "pldmgr-not-newer") || exists(q))
                printf("  (status %s, placed %d, rid %d %s/%s, file left %d, said '%s')\n", g_status, was_placed, rid1,
                       st7, why7, exists(q), msg7);
            /* ...and a copy this apply did not write - the very same bytes were there already - is said as it is:
               it stays, nothing was taken back out, and Payload Manager will not start it */
            put_hex(q, HEX_PM_062);
            msg7[0] = why7[0] = 0;
            pm_state("0.6.1", "", "disabled"); pm_self_forget();
            (void)pm_self_fetch(rr, sizeof(rr), pp, sizeof(pp));
            pm_state("0.6.5", "", "disabled");
            pm_self_age(61000, 61000);
            r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.2.elf&tag=0.6.2&by=pc");
            rid1 = rid_of(r);
            rid_wait(rid1, st7, ho7, 20000);
            pthread_mutex_lock(&g_rs_lock);
            e1 = pl_rs_find_locked(rid1);
            if (e1) { snprintf(why7, sizeof(why7), "%s", e1->why); snprintf(msg7, sizeof(msg7), "%s", e1->msg); }
            pthread_mutex_unlock(&g_rs_lock);
            readf(placed, placed_after, sizeof(placed_after));
            ok(!strcmp(g_status, "200 OK") && has(r, "\"same\":true") && rid1 > 0 && !strcmp(st7, "failed") &&
               !strcmp(why7, "pldmgr-not-newer") && file_is(q, HEX_PM_062) && !strcmp(placed_before, placed_after) &&
               has(msg7, "Payload Manager 0.6.5 already runs") && has(msg7, "will not start it") &&
               !has(msg7, "taken back out"),
               "D4.1: ...and a copy this apply did not write (the same bytes were there) stays, and the rid says "
               "so - never \"taken back out\"");
            unlink(q);
            pm_state("0.6.5", "", "disabled"); pm_self_forget();
        }
#else
        ok(!strcmp(g_status, "200 OK") && has(r, "\"pldmgr\":\"kept\"") && has(r, "\"why\":\"pldmgr-kept\"") &&
           has(r, "this build does not switch Payload Manager over") && !exists(dst) && file_is(sp, HEX_PM_062) &&
           file_is(pb, HEX_PM_065) && !exists(placed) && g_elf_sends == sends0,
           "D4.1 (PLDMGR_SELF_UPDATE 0): download and our own folder only - never the dead slot, and the row says so");
        dl7(88, "pldmgr", "pldmgr_v0.6.6.elf", HEX_PM_066, "0.6.6", 0);
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.6.elf&tag=0.6.6&by=console&sha=" SHA_PM_066);
        ok(has(r, "\"pldmgr\":\"kept\"") &&
           row7("downloaded", "", "", "stage", "skipped", "Payload Manager 0.6.6 is on the console; this build does not switch Payload Manager over"),
           "the download's row: a build that does not switch Payload Manager over says that in the download's own row");
        snprintf(q, sizeof(q), "%s/pldmgr_v0.6.6.elf", PB_DIR); unlink(q);
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); memset(&g_prev_phb, 0, sizeof(g_prev_phb)); pthread_mutex_unlock(&g_job_mtx);
        g_pm_hold = 0;
        (void)asked_here; (void)rid; (void)loads0;
#endif
        /* a Payload Manager that does not answer: one refresher finds nobody, and the next reader does not
           start another for 30 s (never a question per /api/payloads, which is polled every 3 s) */
        {
            int keep_port = g_pm_port;
            char r0[32], p0[32];
            pm_self_forget();
            g_pm_port = 1;
            pm_self_get(r0, sizeof(r0), p0, sizeof(p0));
            for (int i = 0; i < 300; i++) {
                pthread_mutex_lock(&g_pm_self_lock); int rf = g_pm_self.refreshing; pthread_mutex_unlock(&g_pm_self_lock);
                if (!rf) break;
                usleep(10000);
            }
            pm_self_get(r0, sizeof(r0), p0, sizeof(p0));
            pthread_mutex_lock(&g_pm_self_lock);
            long long at1 = g_pm_self.at; int rf2 = g_pm_self.refreshing;
            pthread_mutex_unlock(&g_pm_self_lock);
            ok(at1 > 1 && !rf2 && !r0[0],
               "D4.3: a Payload Manager that does not answer is asked again only after 30 s - not on every reply");
            g_pm_port = keep_port;
            pm_self_forget();
        }
        /* WHAT IT SAID LAST EXPIRES: a Payload Manager that answered, then went silent (a
           hand-over whose new instance never came back), is not reported running for ever - its last answer
           is kept for PM_SELF_STALE_MS (2 x 30 s), then pm_self says nothing */
        {
            int keep_port = g_pm_port;
            char r0[32], p0[32];
            pm_state("0.6.3", "0.6.5", "disabled"); pm_self_forget();
            (void)pm_self_fetch(r0, sizeof(r0), p0, sizeof(p0));
            g_pm_port = 1;                                        /* silent from now on */
            pm_self_get(r0, sizeof(r0), p0, sizeof(p0));
            int fresh_ok = !strcmp(r0, "0.6.3") && !strcmp(p0, "0.6.5");
            pthread_mutex_lock(&g_pm_self_lock);
            g_pm_self.ok_at -= PM_SELF_STALE_MS + 1000; g_pm_self.at -= PM_SELF_TTL_MS + 1000;
            pthread_mutex_unlock(&g_pm_self_lock);
            pm_self_get(r0, sizeof(r0), p0, sizeof(p0));
            for (int i = 0; i < 300; i++) {
                pthread_mutex_lock(&g_pm_self_lock); int rf = g_pm_self.refreshing; pthread_mutex_unlock(&g_pm_self_lock);
                if (!rf) break;
                usleep(10000);
            }
            char *d = pl_payloads_reply("/api/payloads");
            ok(fresh_ok && !r0[0] && !p0[0] && d && has(d, "\"pm_self\":{\"running\":\"\",\"pending\":\"\"}"),
               "D4.3 (F6): its last answer is reported while it is younger than 60 s - then, still silent, pm_self "
               "says nothing runs (never the last reply for ever)");
            free(d);
            g_pm_port = keep_port;
            pm_self_forget();
        }
        /* QUIET IS NOT SILENCE - pinned by literal times either side of 60000 ms (58000 and
           61000), never by the define: nothing
           polls Payload Manager but a reader, and the PC reads a console a minute or more apart when no
           window is open, so a minute in which nobody read says nothing about Payload Manager */
        {
            int keep_port = g_pm_port;
            char r0[32], p0[32], r1[32], p1[32];
            /* (a) a quiet minute, Payload Manager healthy throughout: the first reader after it keeps what it
               said, and the refresh that reader kicked asks once and answers the same */
            pm_state("0.6.3", "0.6.5", "disabled"); pm_self_forget();
            (void)pm_self_fetch(r0, sizeof(r0), p0, sizeof(p0));
            int a0 = g_pm_lp_asks;
            pm_self_age(61000, 61000);                            /* answered 61 s ago, nobody asked since */
            pm_self_get(r0, sizeof(r0), p0, sizeof(p0));
            pm_self_wait();
            pm_self_get(r1, sizeof(r1), p1, sizeof(p1));
            ok(!strcmp(r0, "0.6.3") && !strcmp(p0, "0.6.5") && !strcmp(r1, "0.6.3") && !strcmp(p1, "0.6.5") &&
               g_pm_lp_asks == a0 + 1,
               "D4.3: a quiet minute is not silence - the first read 61 s after Payload Manager last answered, "
               "nobody having asked since, keeps 0.6.3 / pending 0.6.5 (its refresh asks once)");
            if (strcmp(r0, "0.6.3") || g_pm_lp_asks != a0 + 1)
                printf("  (first read '%s'/'%s', then '%s'/'%s', asks %d)\n", r0, p0, r1, p1, g_pm_lp_asks - a0);
            /* (b) Payload Manager stopped answering: a failed try 58 s after its last answer keeps that answer;
               once the answer is more than 60 s old, with a failed try since, pm_self says nothing runs */
            pm_self_forget();
            (void)pm_self_fetch(r0, sizeof(r0), p0, sizeof(p0));
            g_pm_port = 1;                                        /* silent from now on */
            pm_self_age(58000, 58000);
            pm_self_get(r0, sizeof(r0), p0, sizeof(p0));          /* kicks a refresh - which finds nobody */
            pm_self_wait();
            pthread_mutex_lock(&g_pm_self_lock);
            int failed_since = g_pm_self.at > g_pm_self.ok_at;
            g_pm_self.ok_at = now_ms_local() - 58000;             /* still 58 s, however long the machine took */
            pthread_mutex_unlock(&g_pm_self_lock);
            pm_self_get(r1, sizeof(r1), p1, sizeof(p1));
            int kept58 = failed_since && !strcmp(r0, "0.6.3") && !strcmp(r1, "0.6.3") && !strcmp(p1, "0.6.5");
            pm_self_age(3000, 0);                                 /* that answer is now 61 s old */
            pm_self_get(r1, sizeof(r1), p1, sizeof(p1));
            char *d = pl_payloads_reply("/api/payloads");
            ok(kept58 && !r1[0] && !p1[0] && d && has(d, "\"pm_self\":{\"running\":\"\",\"pending\":\"\"}"),
               "D4.3: a Payload Manager that stopped answering - a failed try 58 s after its last answer keeps "
               "0.6.3 / 0.6.5; once that answer is over 60 s old with a failed try since, pm_self says nothing runs");
            if (!kept58) printf("  (failed since %d, at 58 s '%s' then '%s'/'%s')\n", failed_since, r0, r1, p1);
            free(d);
            g_pm_port = keep_port;
            pm_self_forget();
        }
        /* ONE REFRESHER: readers that find the memory stale while a refresh still runs start
           no second one */
        {
            char r0[32], p0[32];
            pm_state("0.6.3", "", "disabled"); pm_self_forget();
            int a0 = g_pm_lp_asks;
            g_pm_slow_ms = 600;
            for (int i = 0; i < 5; i++) pm_self_get(r0, sizeof(r0), p0, sizeof(p0));
            for (int i = 0; i < 300; i++) {
                pthread_mutex_lock(&g_pm_self_lock); int rf = g_pm_self.refreshing; pthread_mutex_unlock(&g_pm_self_lock);
                if (!rf) break;
                usleep(10000);
            }
            /* the fake answers one question at a time: any other refresher's question is still queued -
               wait until no new one has been answered for longer than one answer takes */
            for (int i = 0; i < 10; i++) {
                int a1 = g_pm_lp_asks;
                usleep(900000);
                if (g_pm_lp_asks == a1) break;
            }
            g_pm_slow_ms = 0;
            ok(g_pm_lp_asks - a0 == 1,
               "D4.3 (F8): five readers of a stale memory while one refresh runs - ONE question to Payload Manager");
            pm_self_forget();
        }
        /* a Payload Manager whose /list_payloads has no `self` (a build before it) is asked
           /version: the running version from there, nothing known to be pending */
        {
            char r0[32], p0[32];
            pm_state("0.6.4", "0.6.9", "disabled"); pm_self_forget();
            g_pm_noself = 1;
            int got = pm_self_fetch(r0, sizeof(r0), p0, sizeof(p0));
            g_pm_noself = 0;
            ok(got && !strcmp(r0, "0.6.4") && !p0[0],
               "D4.3 (F8): /list_payloads without `self` - the running version from /version, nothing pending");
            pm_self_forget();
        }
        /* a change of what is pending is a change of the panel: sig and usig move with it */
        {
            char r0[32], p0[32], s1[24] = {0}, s1b[24] = {0}, s2[24] = {0}, u1[24] = {0}, u1b[24] = {0}, u2[24] = {0};
            fp_start();                           /* the naming worker: usig is given once nothing waits to be named */
            ok(wait_idle(20000), "(the sha cache's worker has named every file it was given)");
            pthread_mutex_lock(&g_fp_lock); g_fp_idle_once = 1; pthread_mutex_unlock(&g_fp_lock);
            pm_state("0.6.3", "", "disabled"); pm_self_forget();
            (void)pm_self_fetch(r0, sizeof(r0), p0, sizeof(p0));
            char *d1 = pl_payloads_reply("/api/payloads");
            char *d1b = pl_payloads_reply("/api/payloads");
            pm_state("0.6.3", "0.6.5", "disabled");
            (void)pm_self_fetch(r0, sizeof(r0), p0, sizeof(p0));
            char *d2 = pl_payloads_reply("/api/payloads");
            if (d1) { json_str_after(d1, "sig", s1, sizeof(s1)); json_str_after(d1, "usig", u1, sizeof(u1)); }
            if (d1b) { json_str_after(d1b, "sig", s1b, sizeof(s1b)); json_str_after(d1b, "usig", u1b, sizeof(u1b)); }
            if (d2) { json_str_after(d2, "sig", s2, sizeof(s2)); json_str_after(d2, "usig", u2, sizeof(u2)); }
            ok(s1[0] && u1[0] && !strcmp(s1, s1b) && !strcmp(u1, u1b) && strcmp(s1, s2) && strcmp(u1, u2),
               "D4.3 (F8): Payload Manager's pending version is folded into sig and usig - the same answer twice "
               "keeps both, a new pending one moves both");
            if (strcmp(s1, s2) == 0 || strcmp(u1, u2) == 0)
                printf("  (sig %s/%s -> %s, usig %s/%s -> %s)\n", s1, s1b, s2, u1, u1b, u2);
            free(d1); free(d1b); free(d2);
            pm_self_forget();
        }
        /* no marker, or a version that is not a strict x.y.z: never placed, whichever switch */
        snprintf(q, sizeof(q), "%s/pldmgr_v0.7.0.elf", PB_DIR); put_hex(q, HEX_PM_NOMARK);
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.7.0.elf&tag=0.7.0&by=pc");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "pldmgr-no-marker"),
           "D4.5: a Payload Manager file without its PLDMGR_VER marker is refused");
        snprintf(q, sizeof(q), "%s/pldmgr_v0.7.1.elf", PB_DIR); put_hex(q, HEX_PM_LOOSE);
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.7.1.elf&tag=0.7.1&by=pc");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "pldmgr-no-marker"),
           "D4.5: ...and so is one whose marker is not a strict x.y.z (0.6.5-beta), as Payload Manager reads it");
        /* every other lane: never the slot */
        char out[900], other[200];
        snprintf(q, sizeof(q), "%s/pldmgr_v0.6.5.elf", PB_DIR);
        ok(pb_stage_keep_ran(q, "pldmgr_v0.6.5.elf", NULL, out, sizeof(out), other, sizeof(other)) == PB_ERR_PLDMGR &&
           file_is(sp, HEX_PM_062), "AR24: the choke point never writes Payload Manager's slot, whoever asks");
        snprintf(q, sizeof(q), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(q);
        snprintf(q, sizeof(q), "%s/uploads/.incoming/pm.elf", SHOP_DATA_DIR); put_hex(q, HEX_PM_ELF64);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=pldmgr_v0.6.5.elf", q);
        r = route(pl_route_place, rq);
        ok(!strcmp(g_status, "409 Conflict") && has(r, "pldmgr-self") && file_is(sp, HEX_PM_062),
           "AR24: a phone place of Payload Manager is refused before anything is copied");
        r = route(get_payloads_load, "/api/payloads/load?name=pldmgr.elf");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "pldmgr-self") && file_is(sp, HEX_PM_062),
           "D4.5: /api/payloads/load never starts (nor stages) Payload Manager itself");
        /* the console's own download of Payload Manager: delivered to our folder, never put in the slot */
        snprintf(q, sizeof(q), "%s/src-pm.elf", ROOTDIR); put_hex(q, HEX_PM_065);
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 71; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1;
        snprintf(g_job.url, sizeof(g_job.url), "file:%s", q);
        snprintf(g_job.path, sizeof(g_job.path), "%s/pldmgr_v0.6.5.elf.part", PB_DIR);
        snprintf(g_job.final, sizeof(g_job.final), "%s/pldmgr_v0.6.5.elf", PB_DIR);
        snprintf(g_job.tag, sizeof(g_job.tag), "0.6.5");
        snprintf(g_job.pm_file, sizeof(g_job.pm_file), "pldmgr_v0.6.5.elf");
        snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
        snprintf(g_job.item, sizeof(g_job.item), "pldmgr");
        snprintf(g_job.name, sizeof(g_job.name), "pldmgr_v0.6.5.elf");
        pthread_mutex_unlock(&g_job_mtx);
        dl_worker(NULL);
        ok(job_step_is("stage", "skipped") && !strcmp(g_job.why, "pldmgr-self") && file_is(sp, HEX_PM_062),
           "AR24: the console's own download of Payload Manager is never staged into its slot (why pldmgr-self)");
    }

#if PLDMGR_SELF_UPDATE
    /* ================= D4.1, D4.2: on the disk in order, and the power going in between ================= */
    {
        char s65[900], s66[900], s6b[900], f65[900], f66[900], junk[900], mine[900];
        int same = 0, rc;
        snprintf(s65, sizeof(s65), "%s/v65.elf", PB_DIR); put_hex(s65, HEX_PM_065);
        snprintf(s66, sizeof(s66), "%s/v66.elf", PB_DIR); put_hex(s66, HEX_PM_066);
        snprintf(s6b, sizeof(s6b), "%s/v66b.elf", PB_DIR); put_hex(s6b, HEX_PM_066B);
        snprintf(f65, sizeof(f65), "%s/pldmgr_v0.6.5.elf", self_dir); unlink(f65);
        snprintf(f66, sizeof(f66), "%s/pldmgr_v0.6.6.elf", self_dir); unlink(f66);
        pldmgr_placed_put(NULL);
        g_post_req = REQ_MARKED;

        g_ndisk = 0; g_disk_on = 1;
        rc = place7(s65, SHA_PM_065, "0.6.5", &same, 0, NULL);
        g_disk_on = 0;
        int bytes = disk_at("sync", "/pldmgr_v0.6.5.elf.part-", 0), rec = disk_at("sync", "/pldmgr-placed.json.part-", 0),
            rnm = disk_at("name", "/pldmgr-placed.json", 1), nm = disk_at("name", "/pldmgr_v0.6.5.elf", 1),
            fold = disk_at("sync", "/pldmgr/payloads/pldmgr", 1);
        ok(rc == 0 && file_is(f65, HEX_PM_065) && bytes >= 0 && bytes < rec && rec < rnm && rnm < nm && nm < fold,
           "D4.1: Payload Manager's new copy reaches the disk in order - its bytes, the record that names it, its "
           "name, the folder that holds the name (it hands off at boot with no checksum and no second try)");
        if (!(bytes >= 0 && bytes < rec && rec < rnm && rnm < nm && nm < fold))
            for (int i = 0; i < g_ndisk; i++) printf("  (%d %s)\n", i, g_disk[i]);
        snprintf(g_fsync_fail, sizeof(g_fsync_fail), "/pldmgr_v0.6.6.elf.part-");
        rc = place7(s66, SHA_PM_066, "0.6.6", &same, 0, NULL);
        ok(rc == -1 && !exists(f66) && parts_in(self_dir) == 0 && !strcmp(rec7(), "pldmgr_v0.6.5.elf"),
           "D4.1: ...bytes the disk did not take are never given the name - nothing placed, the record as it was");
        snprintf(g_fsync_fail, sizeof(g_fsync_fail), "/pldmgr-placed.json.part-");
        rc = place7(s66, SHA_PM_066, "0.6.6", &same, 0, NULL);
        g_fsync_fail[0] = 0;
        ok(rc == -1 && !exists(f66) && parts_in(self_dir) == 0 && !strcmp(rec7(), "pldmgr_v0.6.5.elf"),
           "D4.2: ...and a placement whose record cannot be written is not made - a rollback could not name it");

        /* THE POWER GOES BETWEEN THE RECORD AND THE FILE: the record names a copy that never landed */
        rc = place7(s66, SHA_PM_066, "0.6.6", &same, 1, "/pldmgr_v0.6.6.elf");
        int named = !strcmp(rec7(), "pldmgr_v0.6.6.elf") && !exists(f66) && parts_in(self_dir) == 1;
        snprintf(junk, sizeof(junk), "%s/notes.part", self_dir); put(junk, "somebody's own");
        snprintf(mine, sizeof(mine), "%s/pldmgr_v0.6.3.elf", self_dir); put_hex(mine, HEX_PM_062);
        pl_startup();                                            /* the next start */
        ok(rc == -99 && named && parts_in(self_dir) == 0 && exists(junk) && exists(mine) && exists(f65),
           "D4.1: the copy a power cut left half-way is swept at the next start - and nothing else there is");
        unlink(junk);
        r = route(pmrb_route, "/api/payloads/pldmgr-rollback");
        ok(!strcmp(g_status, "200 OK") && has(r, "\"removed\":false") && file_is(f65, HEX_PM_065) &&
           !strcmp(rec7(), "pldmgr_v0.6.5.elf"),
           "D4.2: the rollback of a copy that never landed removes nothing - 0.6.5, placed before it, stays and is "
           "the record again");
        /* ...BETWEEN THE FILE AND WHAT CAME AFTER IT: the record names it already */
        rc = place7(s66, SHA_PM_066, "0.6.6", &same, 2, "/pldmgr_v0.6.6.elf");
        int after = exists(f66) && !strcmp(rec7(), "pldmgr_v0.6.6.elf");
        int again = place7(s66, SHA_PM_066, "0.6.6", &same, 0, NULL);
        r = route(pmrb_route, "/api/payloads/pldmgr-rollback");
        ok(rc == -99 && after && again == 0 && same == 1 && has(r, "\"removed\":true") && !exists(f66) &&
           file_is(f65, HEX_PM_065),
           "D4.2: the power going right after the file has its name - pressed again (the same bytes), then rolled "
           "back: 0.6.6 is what goes, 0.6.5 stays");
        /* THE SAME VERSION PUBLISHED AGAIN, the power going once its record is written: the copy there is still ours */
        unlink(f65); pldmgr_placed_put(NULL);
        int a0 = place7(s66, SHA_PM_066, "0.6.6", &same, 0, NULL);
        rc = place7(s6b, SHA_PM_066B, "0.6.6", &same, 2, "/pldmgr-placed.json");
        int still = file_is(f66, HEX_PM_066);
        int b1 = place7(s6b, SHA_PM_066B, "0.6.6", &same, 0, NULL);
        ok(a0 == 0 && rc == -99 && still && b1 == 0 && file_is(f66, HEX_PM_066B),
           "D4.2: the copy a cut-off placement was replacing is still known as this app's - pressed again it is "
           "replaced, never \"a copy this app did not put there\"");
        if (b1 != 0) printf("  (cut %d, pressed again %d)\n", rc, b1);
        /* ...AND AT THE RECORD'S OWN RENAME: its old text is gone, the new one only a .part - the next start puts it back */
        for (int way = 0; way < 2; way++) {
            unlink(f66); pldmgr_placed_put(NULL);
            a0 = place7(s66, SHA_PM_066, "0.6.6", &same, 0, NULL);
            rc = place7(s6b, SHA_PM_066B, "0.6.6", &same, 1, "/pldmgr-placed.json");
            int lost = !rec7()[0] && parts_in(SHOP_DATA_DIR) == 1 && file_is(f66, HEX_PM_066);
            pl_startup();
            int back = !strcmp(rec7(), "pldmgr_v0.6.6.elf") && parts_in(SHOP_DATA_DIR) == 0;
            if (way == 0) {
                b1 = place7(s6b, SHA_PM_066B, "0.6.6", &same, 0, NULL);
                r = route(pmrb_route, "/api/payloads/pldmgr-rollback");
                ok(a0 == 0 && rc == -99 && lost && back && b1 == 0 && has(r, "\"removed\":true") && !exists(f66),
                   "D4.2: the power going at the record's own rename - the next start has the record again: pressed again "
                   "the copy is replaced, and rolled back it goes");
                if (!(lost && back && b1 == 0)) printf("  (lost %d, back %d, pressed again %d, %s)\n", lost, back, b1, r);
            } else {
                r = route(pmrb_route, "/api/payloads/pldmgr-rollback");
                int first = !strcmp(g_status, "200 OK") && has(r, "\"removed\":false") && file_is(f66, HEX_PM_066) &&
                            !strcmp(rec7(), "pldmgr_v0.6.6.elf");
                r = route(pmrb_route, "/api/payloads/pldmgr-rollback");
                ok(lost && back && first && has(r, "\"removed\":true") && !exists(f66) && !rec7()[0],
                   "D4.2: ...rolled back at once: the new 0.6.6 never landed, so nothing is removed and the record is the "
                   "0.6.6 that is there - the next rollback takes that one");
                if (!first) printf("  (the first rollback: %s)\n", r);
            }
        }
        /* a torn .part is no record: it is removed, and what is there is not said to be ours */
        snprintf(junk, sizeof(junk), "%s/pldmgr-placed.json.part-1-1", SHOP_DATA_DIR);
        put(junk, "{\"path\":\"" ROOTDIR "/data/pldmgr/payloads/pldmgr/pldmgr_v0.6.6.elf\",\"sha\":\"" SHA_PM_066 "\",\"ver\":\"0.6.6\",\"at\":1");
        pl_startup();
        ok(!rec7()[0] && !exists(junk), "D4.2: ...a .part the power tore is no record - removed at the start");
        /* a copy somebody else put under the record's name stays refused, with a placement before it or without */
        (void)place7(s66, SHA_PM_066, "0.6.6", &same, 0, NULL);
        (void)place7(s6b, SHA_PM_066B, "0.6.6", &same, 2, "/pldmgr-placed.json");
        put_hex(f66, HEX_PM_NOMARK);
        r = route(pmrb_route, "/api/payloads/pldmgr-rollback");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "sha_changed") && file_is(f66, HEX_PM_NOMARK),
           "D4.2: ...while bytes that are neither the record's nor the placement's before it are never touched");
        /* AN UPDATE TO THE PLACEMENT THAT IS THERE, its record naming one that never landed: the record is put right */
        unlink(f66); pldmgr_placed_put(NULL);
        (void)place7(s65, SHA_PM_065, "0.6.5", &same, 0, NULL);
        rc = place7(s66, SHA_PM_066, "0.6.6", &same, 2, "/pldmgr-placed.json");
        int wrong = !strcmp(rec7(), "pldmgr_v0.6.6.elf") && !exists(f66);
        int s5 = place7(s65, SHA_PM_065, "0.6.5", &same, 0, NULL);
        ok(rc == -99 && wrong && s5 == 0 && same == 1 && !strcmp(rec7(), "pldmgr_v0.6.5.elf"),
           "D4.2: the same bytes are there and were this app's - a record that names another copy is put right");
        /* A NEWER BUILD THIS APP HAS NO RECORD OF: taking ours out would undo nothing */
        put_hex(f66, HEX_PM_066);
        r = route(pmrb_route, "/api/payloads/pldmgr-rollback");
        int held_back = !strcmp(g_status, "409 Conflict") && has(r, "not-the-newest") && exists(f65) && exists(f66);
        put_hex(f66, HEX_PM_NOMARK);                              /* a file Payload Manager would never start */
        r = route(pmrb_route, "/api/payloads/pldmgr-rollback");
        ok(held_back && !strcmp(g_status, "200 OK") && has(r, "\"removed\":true") && !exists(f65) && exists(f66),
           "D4.2: a newer build in that folder that the record does not name - nothing is removed, the way back "
           "least of all; a file there with no marker is no newer build");

        /* ---- how it ended, in the row of the console's own download ---- */
        unlink(f65); unlink(f66); unlink(s65); unlink(s66); unlink(s6b); pldmgr_placed_put(NULL);
        pm_state("0.6.3", "0.6.6", "disabled"); pm_self_forget();
        snprintf(g_elf_auto, sizeof(g_elf_auto), "waiting");
        proc_clear(); proc_add("pldmgr.elf", 85); pm_flush();
        dl7(87, "pldmgr", "pldmgr_v0.6.6.elf", HEX_PM_066, "0.6.6", 0);
        int before_row = row7("downloaded", "", "", "stage", "skipped", "Payload Manager takes its update");
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.6.elf&tag=0.6.6&by=console&sha=" SHA_PM_066);
        rid_wait(rid_of(r), st7, ho7, 20000);
#if PLDMGR_HANDOVER_AUTO
        ok(before_row && !strcmp(ho7, "done") && row7("running", "", "", "stage", "done", "Payload Manager 0.6.6 is running"),
           "the download's row: Payload Manager placed and handed over - the download's own row says it runs");
#else
        ok(before_row && !strcmp(ho7, "next-boot") &&
           row7("staged", "boot", "", "stage", "done", "Payload Manager 0.6.6 starts at the next boot"),
           "the download's row: Payload Manager placed - the download's own row says it starts at the next boot, not that it takes its "
           "update from its own folder");
#endif
        pm_state("0.6.7", "", "disabled"); pm_self_forget();
        { char a1[32], b2[32]; (void)pm_self_fetch(a1, sizeof(a1), b2, sizeof(b2)); }
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.6.elf&tag=0.6.6&by=console&sha=" SHA_PM_066);
        ok(has(r, "pldmgr-not-newer") && has(route(q_route7, "/api/queue"), "{\"k\":\"stage\",\"state\":\"skipped\",\"msg\":"
                                                                         "\"Payload Manager 0.6.7 already runs"),
           "the download's row: ...and a copy that is not newer than the one that runs says that in its row");
        /* the explicit hand-over of a placed copy */
        dl7(88, "pldmgr", "pldmgr_v0.6.6.elf", HEX_PM_066, "0.6.6", 0);
        pm_state("0.6.3", "0.6.6", "disabled"); pm_self_forget();
        snprintf(g_elf_auto, sizeof(g_elf_auto), "waiting");
        proc_clear(); proc_add("pldmgr.elf", 85); pm_flush();
        before_row = row7("downloaded", "", "", "stage", "skipped", "Payload Manager takes its update");
        r = route(pmho_route, "/api/payloads/pldmgr-handover");
        rid_wait(rid_of(r), st7, ho7, 20000);
        ok(before_row && !strcmp(ho7, "done") && row7("running", "", "", "stage", "done", "Payload Manager 0.6.6 is running"),
           "the download's row: ...one handed over by its own press says it runs");
        /* placed, and Payload Manager does not list it as waiting */
        dl7(89, "pldmgr", "pldmgr_v0.6.6.elf", HEX_PM_066, "0.6.6", 0);
        pm_state("0.6.3", "", "disabled"); pm_self_forget();
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.6.elf&tag=0.6.6&by=console&sha=" SHA_PM_066);
        rid_wait(rid_of(r), st7, ho7, 20000);
        ok(!strcmp(st7, "failed") && row7("downloaded", "", "", "stage", "skipped", "Payload Manager 0.6.6 is in its own folder - "
                                                                                   "it is checked again at the next boot"),
           "the download's row: ...one Payload Manager does not list as waiting says that, not that it starts at the next boot");
        /* nothing remembered of what runs: the worker finds it not newer and takes it back out */
        dl7(90, "pldmgr", "pldmgr_v0.6.6.elf", HEX_PM_066, "0.6.6", 0);
        unlink(f66); pldmgr_placed_put(NULL);
        pm_state("0.6.7", "", "disabled"); pm_self_forget();
        g_pm_hold = 1;
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.6.elf&tag=0.6.6&by=console&sha=" SHA_PM_066);
        g_pm_hold = 0;
        rid_wait(rid_of(r), st7, ho7, 20000);
        ok(!strcmp(st7, "failed") && !exists(f66) &&
           row7("downloaded", "", "", "stage", "skipped", "Payload Manager 0.6.7 already runs - this copy is not newer, so it was taken back out."),
           "the download's row: ...one the worker took back out says so");
        /* the name is taken by a copy this app did not put there */
        dl7(93, "pldmgr", "pldmgr_v0.6.6.elf", HEX_PM_066, "0.6.6", 0);
        put_hex(f66, HEX_PM_066B);
        pm_state("0.6.3", "", "disabled"); pm_self_forget();
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.6.elf&tag=0.6.6&by=console&sha=" SHA_PM_066);
        ok(has(r, "pldmgr-name-taken") && file_is(f66, HEX_PM_066B) &&
           row7("downloaded", "", "", "stage", "skipped", "Payload Manager's own folder has a different 0.6.6 already, so nothing was changed"),
           "the download's row: ...and one whose name another copy has says that");
        unlink(f66); snprintf(q, sizeof(q), "%s/pldmgr_v0.6.6.elf", PB_DIR); unlink(q);
        pldmgr_placed_put(NULL);
        pm_state("0.6.3", "", "disabled"); pm_self_forget();
        proc_clear(); pm_flush();
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); memset(&g_prev_phb, 0, sizeof(g_prev_phb)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ================= D4.4: the explicit hand-over and its gates ================= */
    {
        char dst[900];
        snprintf(dst, sizeof(dst), "%s/pldmgr_v0.6.5.elf", self_dir);
        snprintf(p, sizeof(p), "%s/pldmgr-placed.json", SHOP_DATA_DIR); unlink(p);
        unlink(dst);                      /* bytes already there are not placed again, nor recorded */
        pm_state("0.6.3", "", "disabled"); pm_self_forget();
        proc_clear(); proc_add("pldmgr.elf", 85); pm_flush();
        g_post_req = REQ_MARKED;
        r = route(pmho_route, "/api/payloads/pldmgr-handover");
        ok(!strcmp(g_status, "404 Not Found") && has(r, "nothing_placed"), "D4.4: nothing placed - nothing to hand over to");
        r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.5.elf&tag=0.6.5&by=pc&sha=" SHA_PM_065);
        pm_state("0.6.3", "0.6.5", "disabled");
        rid_wait(rid_of(r), st7, ho7, 15000);
        /* (AUTO 1 handed over already: Payload Manager is 0.6.3 again for the explicit route's own cases) */
        pm_state("0.6.3", "0.6.5", "disabled"); pm_self_forget();
        proc_clear(); proc_add("pldmgr.elf", 85); pm_flush();
        struct { const char *what; int game, busy, upl, spawn, awake, elf; const char *why; } G[] = {
            { "a game runs", 1, 0, 0, 0, 1, 1, "game-running" },
            { "a download job runs", 0, 1, 0, 0, 1, 1, "busy" },
            { "an upload arrives", 0, 0, 1, 0, 1, 1, "busy" },
            { "an installer is being handed over", 0, 0, 0, 1, 1, 1, "busy" },
            { "the console is not awake (suspend or resume)", 0, 0, 0, 0, 0, 1, "not-awake" },
            { "elfldr is silent", 0, 0, 0, 0, 1, 0, "elfldr-silent" },
        };
        for (size_t i = 0; i < sizeof(G) / sizeof(G[0]); i++) {
            int s0 = g_elf_sends;
            snprintf(g_fake_tid, sizeof(g_fake_tid), "%s", G[i].game ? "PPSA01234" : "");
            pthread_mutex_lock(&g_job_mtx); g_job.state = G[i].busy ? JOB_DOWNLOAD : JOB_DONE; pthread_mutex_unlock(&g_job_mtx);
            g_uploads = G[i].upl; g_spawn_live = G[i].spawn; g_power_working = G[i].awake;
            g_elfldr_port = G[i].elf ? elf_port : 1;
            r = route(pmho_route, "/api/payloads/pldmgr-handover");
            char what[200], wanted[60];
            snprintf(wanted, sizeof(wanted), "\"error\":\"%s\"", G[i].why);
            snprintf(what, sizeof(what), "D4.4: the hand-over is refused while %s (%s), nothing sent", G[i].what, G[i].why);
            ok(!strcmp(g_status, "409 Conflict") && has(r, wanted) && has(r, "\"handover\":\"next-boot\"") &&
               g_elf_sends == s0, what);
        }
        g_fake_tid[0] = 0; g_uploads = 0; g_spawn_live = 0; g_power_working = 1; g_elfldr_port = elf_port;
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_DONE; pthread_mutex_unlock(&g_job_mtx);
        /* all gates hold: sent, a new pid, the autoload aborted, the version verified */
        snprintf(g_elf_auto, sizeof(g_elf_auto), "countdown");
        int s1 = g_elf_sends, a1 = g_pm_aborts, h1 = g_pm_auto_hdr;
        r = route(pmho_route, "/api/payloads/pldmgr-handover");
        int rid = rid_of(r);
        ok(!strcmp(g_status, "200 OK") && rid > 0 && has(r, "\"handover\":\"pending\""),
           "D4.4: with every gate holding the explicit route starts the hand-over on a worker");
        rid_wait(rid, st7, ho7, 20000);
        ok(!strcmp(st7, "done") && !strcmp(ho7, "done") && g_elf_sends == s1 + 1 && g_pm_aborts == a1 + 1 &&
           g_pm_auto_hdr == h1 && rid_step(rid, "send", "done") && rid_step(rid, "start", "done") &&
           rid_step(rid, "abort", "done") && rid_step(rid, "verify", "done"),
           "D4.4: ...the placed build sent to elfldr, a NEW pldmgr pid, its autoload aborted (polled without the "
           "header, the abort a POST with it), its version verified");
        r = route(restarted_route, "/api/payloads/restarted?rid=0");
        snprintf(rq, sizeof(rq), "/api/payloads/restarted?rid=%d", rid);
        r = route(restarted_route, rq);
        ok(has(r, "\"handover\":\"done\"") && has(r, "\"steps\":[") && has(r, "{\"k\":\"verify\",\"state\":\"done\"}"),
           "D4.4: /api/payloads/restarted?rid= reports the record's steps and what the hand-over came to");
        /* a second press: the placed version already runs - Payload Manager is not restarted for nothing */
        int s2 = g_elf_sends;
        r = route(pmho_route, "/api/payloads/pldmgr-handover");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "pldmgr-current") && has(r, "Payload Manager 0.6.5 already runs") &&
           g_elf_sends == s2, "D4.4: the build that already runs is not handed over to again (409 pldmgr-current)");
        /* ...ASKED AGAIN WHEN THE MEMORY IS OLDER THAN 30 s - literal times either side of it,
           never the define: what the route remembers says 0.6.3 while 0.6.5 runs now (another hand-over, or a
           boot, switched it since). Remembered 31 s ago: the route asks Payload Manager before it restarts it
           for nothing - 409 pldmgr-current, nothing sent. Remembered 29 s ago: the memory is taken as it is (no
           question on every press) and the route goes on to its gates - elfldr silent here, so 409
           elfldr-silent and nothing sent either */
        {
            char r0[32], p0[32];
            pm_state("0.6.3", "0.6.5", "disabled"); pm_self_forget();
            (void)pm_self_fetch(r0, sizeof(r0), p0, sizeof(p0));
            pm_state("0.6.5", "", "disabled");
            pm_self_age(31000, 31000);
            int s3 = g_elf_sends;
            r = route(pmho_route, "/api/payloads/pldmgr-handover");
            int stale_ok = !strcmp(g_status, "409 Conflict") && has(r, "pldmgr-current") &&
                           has(r, "Payload Manager 0.6.5 already runs") && g_elf_sends == s3;
            if (rid_of(r) > 0) rid_wait(rid_of(r), st7, ho7, 25000);   /* a hand-over it should not have started, ended */
            ok(stale_ok, "D4.4: a memory older than 30 s is asked again before the hand-over - 0.6.3 remembered "
                         "from 31 s ago while 0.6.5 runs: 409 pldmgr-current, nothing sent");
            if (!stale_ok) printf("  (31 s: %s %.160s, sent %d)\n", g_status, r ? r : "", g_elf_sends - s3);
            pm_state("0.6.3", "0.6.5", "disabled"); pm_self_forget();
            (void)pm_self_fetch(r0, sizeof(r0), p0, sizeof(p0));
            pm_state("0.6.5", "", "disabled");
            pm_self_age(29000, 29000);
            g_elfldr_port = 1;
            int s4 = g_elf_sends;
            r = route(pmho_route, "/api/payloads/pldmgr-handover");
            g_elfldr_port = elf_port;
            ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"elfldr-silent\"") && g_elf_sends == s4,
               "D4.4: ...one younger than 30 s is taken as it is (29 s: no question on every press) - the route "
               "goes on to its gates (elfldr silent here: 409 elfldr-silent, nothing sent)");
            pm_state("0.6.5", "", "disabled"); pm_self_forget();
        }
        /* a missed abort: the autoload already ran - said, and the version still checked */
        pm_state("0.6.3", "0.6.5", "disabled"); pm_self_forget();
        proc_clear(); proc_add("pldmgr.elf", 85); pm_flush();
        snprintf(g_elf_auto, sizeof(g_elf_auto), "executing");
        r = route(pmho_route, "/api/payloads/pldmgr-handover");
        rid = rid_of(r);
        rid_wait(rid, st7, ho7, 25000);
        ok(!strcmp(st7, "done") && rid_step(rid, "abort", "error") && rid_step(rid, "verify", "done"),
           "D4.4: an autoload that already ran is a missed abort - recorded, and the new version still verified");
        /* elfldr takes it but nothing starts: no new pid - next boot */
        pm_state("0.6.3", "0.6.5", "disabled"); pm_self_forget();
        proc_clear(); proc_add("pldmgr.elf", 85); pm_flush();
        g_elf_starts = 0;
        r = route(pmho_route, "/api/payloads/pldmgr-handover");
        rid = rid_of(r);
        rid_wait(rid, st7, ho7, 30000);
        ok(!strcmp(st7, "failed") && !strcmp(ho7, "next-boot") && rid_step(rid, "start", "error"),
           "D4.4: no new Payload Manager came up - the record says it starts at the next boot");
        g_elf_starts = 1;
        snprintf(g_elf_auto, sizeof(g_elf_auto), "waiting");

        /* ---- "disabled" IS WHAT A NEW PAYLOAD MANAGER SAYS BEFORE ITS AUTOLOAD STARTS ---- */
        {
            static const char CFG_ON[] = "{\"AUTOLOAD_ENABLED\":true,\"AUTOLOAD_LIST\":\"!3000,local/nanodns,local/smp-copy,local/pldmgr\","
                                         "\"AUTOLOAD_DELAY\":3}";
            static const char CFG_OFF[] = "{\"AUTOLOAD_ENABLED\":false,\"AUTOLOAD_LIST\":\"!3000,local/nanodns\",\"AUTOLOAD_DELAY\":3}";
            static const char CFG_SELF[] = "{\"AUTOLOAD_ENABLED\": true,\"AUTOLOAD_LIST\":\"!2000,local/pldmgr,!500\",\"AUTOLOAD_DELAY\":3}";
            struct { const char *what, *cfg; int disabled; const char *next, *abort_st; int aborts, cfg_silent; } A[] = {
                { "its first answers are the start-up \"disabled\" (8 of them, while its repository refreshes), its "
                  "config says the list runs - polled on until it counts down, then aborted", CFG_ON, 8, "countdown", "done", 1 },
                { "its config says autoload is off - \"disabled\" is final: nothing to abort (skipped), nothing sent",
                  CFG_OFF, 1000, "disabled", "skipped", 0 },
                { "its list names only delays and Payload Manager itself (its autoload skips itself) - nothing to abort",
                  CFG_SELF, 1000, "disabled", "skipped", 0 },
                { "its config says the list runs but it never leaves \"disabled\" within the bound - the abort is an ERROR, "
                  "never \"skipped\"", CFG_ON, 100000, "disabled", "error", 0 },
                /* an UNANSWERED /get_config is no "nothing would start" */
                { "/get_config was never answered (the connection closed) and its first 3 answers are the start-up "
                  "\"disabled\" - the list is assumed to run: polled on until it waits, then aborted",
                  CFG_ON, 3, "waiting", "done", 1, 1 },
            };
            for (size_t i = 0; i < sizeof(A) / sizeof(A[0]); i++) {
                char what[400];
                pm_state("0.6.3", "0.6.5", "disabled"); pm_self_forget();
                proc_clear(); proc_add("pldmgr.elf", 85); pm_flush();
                pthread_mutex_lock(&g_fk); snprintf(g_pm_cfg, sizeof(g_pm_cfg), "%s", A[i].cfg); pthread_mutex_unlock(&g_fk);
                g_elf_disabled = A[i].disabled;
                snprintf(g_elf_auto, sizeof(g_elf_auto), "%s", A[i].next);
                int a0 = g_pm_aborts, c0 = g_pm_cfg_asks;
                g_pm_cfg_silent = A[i].cfg_silent;
                r = route(pmho_route, "/api/payloads/pldmgr-handover");
                rid = rid_of(r);
                rid_wait(rid, st7, ho7, 60000);
                g_pm_cfg_silent = 0;
                snprintf(what, sizeof(what), "D4.4 (F2): a new Payload Manager whose %s", A[i].what);
                ok(rid > 0 && rid_step(rid, "abort", A[i].abort_st) && g_pm_aborts - a0 == A[i].aborts &&
                   g_pm_cfg_asks > c0 && rid_step(rid, "verify", "done"), what);
            }
            pthread_mutex_lock(&g_fk); snprintf(g_pm_cfg, sizeof(g_pm_cfg), "%s", CFG_ON); pthread_mutex_unlock(&g_fk);
            g_elf_disabled = 3;
            snprintf(g_elf_auto, sizeof(g_elf_auto), "waiting");
        }

        /* ---- the record names a file in Payload Manager's own folder, or nothing ---- */
        {
            char pbf[900], rec[1600], keep[2048];
            snprintf(pbf, sizeof(pbf), "%s/pldmgr_v0.6.5.elf", PB_DIR);
            snprintf(p, sizeof(p), "%s/pldmgr-placed.json", SHOP_DATA_DIR);
            readf(p, keep, sizeof(keep));
            snprintf(rec, sizeof(rec), "{\"path\":\"%s\",\"sha\":\"%s\",\"ver\":\"0.6.5\",\"at\":1,\"prev_pending\":\"\"}\n",
                     pbf, SHA_PM_065);
            put(p, rec);
            r = route(pmrb_route, "/api/payloads/pldmgr-rollback");
            int rb404 = !strcmp(g_status, "404 Not Found") && has(r, "nothing_placed") && file_is(pbf, HEX_PM_065);
            r = route(pmho_route, "/api/payloads/pldmgr-handover");
            ok(rb404 && !strcmp(g_status, "404 Not Found") && file_is(pbf, HEX_PM_065),
               "D4.2 (F8): a record naming a file outside Payload Manager's self-update folder is no record - the "
               "rollback removes nothing (404), the hand-over starts nothing");
            put(p, keep);
        }

        /* ---- a copy this app did not place is never replaced ---- */
        {
            char nm[900], pbn[900], m2[2048], m3[2048];
            snprintf(nm, sizeof(nm), "%s/pldmgr_v0.6.6.elf", self_dir);
            snprintf(pbn, sizeof(pbn), "%s/pldmgr_v0.6.6.elf", PB_DIR);
            snprintf(p, sizeof(p), "%s/pldmgr-placed.json", SHOP_DATA_DIR);
            pm_state("0.6.3", "", "disabled"); pm_self_forget();
            { char r0[32], p0[32]; (void)pm_self_fetch(r0, sizeof(r0), p0, sizeof(p0)); }
            put_hex(nm, HEX_X_UNK);                               /* Payload Manager's own, or the owner's */
            put_hex(pbn, HEX_PM_066);
            readf(p, m2, sizeof(m2));
            r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.6.elf&tag=0.6.6&by=pc&sha=" SHA_PM_066);
            readf(p, m3, sizeof(m3));
            ok(!strcmp(g_status, "409 Conflict") && has(r, "pldmgr-name-taken") && file_is(nm, HEX_X_UNK) &&
               !strcmp(m2, m3),
               "D4.5 (F9): a pldmgr_v0.6.6.elf of other bytes this app did not place is never replaced (409 "
               "pldmgr-name-taken) - and never recorded, so no rollback removes it");
            /* the record must name THIS path: one naming another file of the folder with
               the very sha the name now holds does not make that file this app's */
            {
                char rec[1600], m4[2048];
                snprintf(rec, sizeof(rec), "{\"path\":\"%s/pldmgr_v0.6.7.elf\",\"sha\":\"%s\",\"ver\":\"0.6.7\",\"at\":1,"
                         "\"prev_pending\":\"\"}\n", self_dir, SHA_X_UNK);
                put(p, rec);
                r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.6.elf&tag=0.6.6&by=pc&sha=" SHA_PM_066);
                readf(p, m4, sizeof(m4));
                ok(!strcmp(g_status, "409 Conflict") && has(r, "pldmgr-name-taken") && file_is(nm, HEX_X_UNK) &&
                   !strcmp(m4, rec),
                   "D4.5 (F9): ...nor is one whose bytes the record's sha names while the record names another path "
                   "(pldmgr_v0.6.7.elf) - 409 pldmgr-name-taken, the file and the record untouched");
                put(p, m2);
            }
            unlink(nm);
            r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.6.elf&tag=0.6.6&by=pc&sha=" SHA_PM_066);
            rid_wait(rid_of(r), st7, ho7, 15000);
            put_hex(pbn, HEX_PM_066B);                            /* the same version, published again */
            r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.6.elf&tag=0.6.6&by=pc&sha=" SHA_PM_066B);
            rid_wait(rid_of(r), st7, ho7, 15000);
            readf(p, m3, sizeof(m3));
            ok(!strcmp(g_status, "200 OK") && has(r, "\"placed\":true") && file_is(nm, HEX_PM_066B) &&
               has(m3, SHA_PM_066B),
               "D4.5 (F9): ...while the copy this app placed there itself (its record names those bytes) is "
               "replaced by a re-published build of that version");
            unlink(nm); unlink(pbn);
            put(p, m2);
        }
#if PLDMGR_HANDOVER_AUTO
        /* ---- A RESTART THAT HOLDS THE LANE HOLDS THE HAND-OVER BACK: the placement's
           hand-over is a restart of Payload Manager itself - it waits for the lane, nothing is sent to
           elfldr while another restart holds it, and it hands over once that restart has ended ---- */
        {
            char r0[32], p0[32];
            pm_state("0.6.3", "0.6.5", "disabled"); pm_self_forget();
            (void)pm_self_fetch(r0, sizeof(r0), p0, sizeof(p0));
            proc_clear(); proc_add("pldmgr.elf", 85); pm_flush();
            snprintf(g_elf_auto, sizeof(g_elf_auto), "waiting");
            int hold = pl_rs_begin("shadowmountplus");             /* a restart holds the one lane */
            int s0 = g_elf_sends;
            r = route(pl_route_apply, "/api/payloads/apply?name=pldmgr_v0.6.5.elf&tag=0.6.5&by=pc&sha=" SHA_PM_065);
            int rid = rid_of(r);
            int pend_seen = 0;
            for (int i = 0; i < 300 && !pend_seen; i++) { pend_seen = rid_step(rid, "pending", "done"); usleep(20000); }
            usleep(1500000);                                       /* its lane waits (a tenth of a second each here) */
            pthread_mutex_lock(&g_rs_lock);
            pl_rs_t *e = pl_rs_find_locked(rid);
            int waiting = e && !strcmp(e->state, "doing") && !strcmp(e->ho, "pending");
            int lane_kept = g_rs_busy && g_rs_lane_id == hold;
            pthread_mutex_unlock(&g_rs_lock);
            int none_sent = g_elf_sends == s0;
            pl_rs_end(hold, 1, "", "");
            rid_wait(rid, st7, ho7, 20000);
            ok(hold > 0 && rid > 0 && pend_seen && waiting && lane_kept && none_sent && !strcmp(st7, "done") &&
               !strcmp(ho7, "done") && g_elf_sends == s0 + 1 && rid_step(rid, "verify", "done"),
               "D4.4 (F4, AUTO 1): a restart that holds the lane holds the placement's hand-over back - nothing sent "
               "to elfldr while it runs, the lane left to it; once it ends, handed over and verified");
            if (!(waiting && lane_kept && none_sent))
                printf("  (pending seen %d, waiting %d, lane kept %d, sends while held %d)\n", pend_seen, waiting,
                       lane_kept, g_elf_sends - s0);
        }
#endif
        (void)dst;
    }
#endif

    /* ================= D5: our own shop hands over to its new build ================= */
    {
        char slot_p[900];
        g_power_working = 1; g_fake_tid[0] = 0; g_spawn_live = 0; g_uploads = 0;
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_DONE; pthread_mutex_unlock(&g_job_mtx);
        slot("pkg-mutant-shop", "PKG-MUTANT-SHOP.elf", HEX_OURS_NEW);
        slot_path("pkg-mutant-shop", "PKG-MUTANT-SHOP.elf", slot_p, sizeof(slot_p));
        deferred_clear();
        int loads0 = g_loads;
        g_post_req = REQ_MARKED;
        g_body7 = "{\"name\": \"PKG-MUTANT-SHOP.elf\", \"sha\": \"" SHA_X_UNK "\"}";
        r = route(ho_route, "/api/payloads/handover");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "sha_mismatch") && g_loads == loads0,
           "D5: a sha that is not the staged copy's is refused - nothing loaded");
        g_body7 = "{\"name\": \"other.elf\", \"sha\": \"" SHA_OURS_NEW "\"}";
        r = route(ho_route, "/api/payloads/handover");
        ok(!strcmp(g_status, "400 Bad Request") && has(r, "bad_name"), "D5: only our own build is handed over to");
        /* busy: 409 busy and a deferred row */
        g_body7 = "{\"name\": \"PKG-MUTANT-SHOP.elf\", \"sha\": \"" SHA_OURS_NEW "\"}";
        g_uploads = 1;
        r = route(ho_route, "/api/payloads/handover");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"busy\"") && has(r, "\"deferred\":true") &&
           deferred_has("pkg-mutant-shop", "handover") && g_loads == loads0,
           "D5: busy (an upload arrives) - 409 busy and a deferred hand-over row, nothing loaded");
        g_uploads = 0; g_moving = 1; deferred_clear();
        r = route(ho_route, "/api/payloads/handover");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"busy\"") && has(r, "\"deferred\":true") &&
           deferred_has("pkg-mutant-shop", "handover") && g_loads == loads0,
           "D5: busy (a game is on its way to another drive) - the same, half a game is never left there");
        g_moving = 0;
        int n_before = defer_rows7();
        r = route(dfr_route, "/api/payloads/deferred");
        ok(has(r, "\"until_reboot\":true") && has(r, "\"stem\":\"pkg-mutant-shop\"") && has(r, "\"action\":\"handover\"") &&
           has(r, "\"sha\":\"" SHA_OURS_NEW "\""), "D6: GET /api/payloads/deferred lists the row (read-only)");
        r = route(dfr_route, "/api/payloads/deferred");
        ok(n_before == 1 && defer_rows7() == n_before && deferred_has("pkg-mutant-shop", "handover") &&
           has(r, "\"stem\":\"pkg-mutant-shop\""),
           "D6: ...and changes nothing - after two looks the row is still there, the table the same size");
        g_uploads = 0; deferred_clear();
        /* a game does not hold it back; idle: loaded through Payload Manager on a worker */
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
        r = route(ho_route, "/api/payloads/handover");
        int rid = rid_of(r);
        ok(!strcmp(g_status, "200 OK") && rid > 0 && has(r, "\"handover\":\"pending\""),
           "D5: idle (a game running does not count) - the hand-over starts on a worker");
        rid_wait(rid, st7, ho7, 15000);
        ok(!strcmp(st7, "done") && !strcmp(ho7, "done") && g_loads == loads0 + 1 && !strcmp(g_lastload, slot_p),
           "D5: ...the staged slot copy loaded through Payload Manager, as the PC lane does");
        g_fake_tid[0] = 0;
        /* the same build that answers here: nothing to hand over to */
        slot("pkg-mutant-shop", "PKG-MUTANT-SHOP.elf", HEX_OURS_SAME);
        g_body7 = "{\"name\": \"PKG-MUTANT-SHOP.elf\", \"sha\": \"" SHA_OURS_SAME "\"}";
        int loads1 = g_loads;
        r = route(ho_route, "/api/payloads/handover");
        rid_wait(rid_of(r), st7, ho7, 15000);
        ok(!strcmp(st7, "failed") && g_loads == loads1, "D5: a slot that holds the running build is not loaded again (same-build)");
        /* the same version number, another build stamp: another build - handed over to */
        slot("pkg-mutant-shop", "PKG-MUTANT-SHOP.elf", HEX_OURS_RESTAMP);
        g_body7 = "{\"name\": \"PKG-MUTANT-SHOP.elf\", \"sha\": \"" SHA_OURS_RESTAMP "\"}";
        r = route(ho_route, "/api/payloads/handover");
        rid_wait(rid_of(r), st7, ho7, 15000);
        ok(!strcmp(st7, "done") && g_loads == loads1 + 1 && !strcmp(g_lastload, slot_p),
           "D5 (F7): a rebuild that kept the version number (another \"built\" stamp) is another build - handed over to");
        loads1 = g_loads;
        /* the running build whose stamp STRADDLES the 64 KiB pieces pl_file_has reads in
           (it starts 10 bytes before offset 65536): still the same build - the pieces overlap */
        {
            static const char HEAD[] = "\x7f" "ELFpms build var APP_VERSION=\"3.99.5\"; \"version\":\"3.99.5\",";
            static const char STAMP[] = "\"built\":\"" SHOP_BUILD "\",";
            static char body_st[200];
            char cur[72] = {0};
            int fd = open(slot_p, O_WRONLY | O_CREAT | O_TRUNC, 0644);
            int made = fd >= 0 && write(fd, HEAD, sizeof(HEAD) - 1) == (ssize_t)(sizeof(HEAD) - 1) &&
                       lseek(fd, 65536 - 10, SEEK_SET) == 65536 - 10 &&
                       write(fd, STAMP, sizeof(STAMP) - 1) == (ssize_t)(sizeof(STAMP) - 1);
            if (fd >= 0) close(fd);
            made = made && fp_sha_now(slot_p, cur);
            snprintf(body_st, sizeof(body_st), "{\"name\": \"PKG-MUTANT-SHOP.elf\", \"sha\": \"%s\"}", cur);
            g_body7 = body_st;
            r = route(ho_route, "/api/payloads/handover");
            int rid_st = rid_of(r);
            rid_wait(rid_st, st7, ho7, 15000);
            char why_st[40] = {0};
            pthread_mutex_lock(&g_rs_lock);
            pl_rs_t *e_st = pl_rs_find_locked(rid_st);
            if (e_st) snprintf(why_st, sizeof(why_st), "%s", e_st->why);
            pthread_mutex_unlock(&g_rs_lock);
            ok(made && rid_st > 0 && !strcmp(st7, "failed") && !strcmp(why_st, "same-build") && g_loads == loads1,
               "D5 (F7): the running build whose \"built\" stamp straddles the 64 KiB piece boundary is still the same "
               "build (same-build) - not loaded again");
            if (strcmp(why_st, "same-build")) printf("  (made %d, rid %d, state %s, why %s)\n", made, rid_st, st7, why_st);
            loads1 = g_loads;
        }
        /* the route is the page's own: query parameters work as the body does */
        slot("pkg-mutant-shop", "PKG-MUTANT-SHOP.elf", HEX_OURS_NEW);
        g_body7 = NULL;
        r = route(ho_route, "/api/payloads/handover?name=PKG-MUTANT-SHOP.elf&sha=" SHA_OURS_NEW);
        rid_wait(rid_of(r), st7, ho7, 15000);
        ok(!strcmp(st7, "done") && g_loads == loads1 + 1, "D5: ...name and sha by query, as by a JSON body");
    }

    /* ================= D6: an installer runs once; a held restart waits ================= */
    {
        char wk[900];
        g_power_working = 1; g_fake_tid[0] = 0; g_spawn_live = 0; g_uploads = 0;
        slot("wkinst", "wkinst.elf", HEX_WK_A);
        slot_path("wkinst", "wkinst.elf", wk, sizeof(wk));
        proc_clear(); pm_flush(); deferred_clear();
        int loads0 = g_loads;
        g_post_req = REQ_MARKED;
        g_body7 = "{\"stem\": \"jbonce\", \"sha\": \"" SHA_WK_A "\"}";
        r = route(ro_route, "/api/payloads/run-once");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "not-run-once") && g_loads == loads0,
           "D6: a jailbreak-layer stem never runs once, whatever its row says");
        g_body7 = "{\"stem\": \"ftpsrv\", \"sha\": \"" SHA_WK_A "\"}";
        r = route(ro_route, "/api/payloads/run-once");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "not-run-once"), "D6: ...nor does a stem whose policy is not run-once");
        g_body7 = "{\"stem\": \"wkinst\", \"sha\": \"" SHA_X_UNK "\"}";
        r = route(ro_route, "/api/payloads/run-once");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "sha_mismatch") && g_loads == loads0,
           "D6: the slot copy must be the staged sha");
        g_body7 = "{\"stem\": \"wkinst\", \"sha\": \"" SHA_WK_A "\"}";
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
        r = route(ro_route, "/api/payloads/run-once");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"deferred\"") && has(r, "\"deferred\":true") &&
           deferred_has("wkinst", "run-once") && g_loads == loads0,
           "D6: a game runs - 409 deferred and a run-once row, nothing started");
        ok(pl_defer_add_for("kstuff", "restart", SHA_WK_A, "", 0) == -1 &&
           pl_defer_add_for("jbonce", "run-once", SHA_WK_A, "", 0) == -1 &&
           pl_defer_add_for("pldmgr", "restart", SHA_WK_A, "", 0) == -1 && !deferred_has("kstuff", "restart"),
           "D6: from its PAYLOAD_POLICY row - a jailbreak-layer stem never gets a row, a NEVER stem no restart row");
        g_fake_tid[0] = 0; deferred_clear();
        r = route(ro_route, "/api/payloads/run-once");
        pms_ran rr;
        ok(!strcmp(g_status, "200 OK") && has(r, "\"ran\":true") && g_loads == loads0 + 1 && !strcmp(g_lastload, wk) &&
           pl_ran_read("wkinst", &rr) && !strcmp(rr.sha, SHA_WK_A),
           "D6: idle and awake - the slot copy loaded ONCE, and recorded");
        pm_flush();
        r = route(ro_route, "/api/payloads/run-once");
        ok(has(r, "\"already_running\":true") && g_loads == loads0 + 1,
           "D6: ...and never a second copy while it is still running");
        proc_clear(); pm_flush();
        /* a restart held back by a game: defer=1 on a marked apply leaves a row; unmarked, nothing */
        snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); put_hex(p, HEX_NEW_SMP);
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        proc_add("shadowmountplus.elf", 104); pm_flush();
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
        g_post_req = REQ_MARKED;
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&restart=1&defer=1");
        ok(!strcmp(g_status, "200 OK") && has(r, "\"restart\":\"deferred\"") && has(r, "\"deferred\":true") &&
           has(r, "\"why\":\"game-running\"") && deferred_has("shadowmountplus", "restart"),
           "D6: a restart a game holds back, with defer=1 on a marked POST - a deferred restart row");
        deferred_clear();
        g_post_req = REQ_UNMARKED;
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&restart=1&defer=1");
        ok(!has(r, "\"deferred\":true") && !deferred_has("shadowmountplus", "restart"),
           "R14: defer=1 on a POST without X-PMS-Request changes nothing");
        g_post_req = NULL;
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&restart=1&defer=1");
        ok(!deferred_has("shadowmountplus", "restart"), "R14: ...nor on a request with no header (what a GET sees)");
        g_post_req = REQ_MARKED;
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&restart=1&action=run-once");
        ok(!deferred_has("shadowmountplus", "restart") && !deferred_has("shadowmountplus", "run-once"),
           "R14: action= on apply is no parameter of this build - it changes nothing");
        g_fake_tid[0] = 0;
        proc_clear(); pm_flush(); deferred_clear();
    }

    /* ================= D6: the deferred table's REAL glue, ticked ================= */
    /* pl_defer_tick with the real facts (pl_defer_read_facts), the real slot bytes (pl_defer_slot_sha), the
       real worker (pl_defer_start) and the real acts (pl_defer_run: pl_restart_now, pl_run_once_now,
       pl_shop_handover_start) against the fake Payload Manager - each act on a worker, one at a time */
    {
        char a1[900], a2[900], s1[72] = {0}, s2[72] = {0}, wk[900], ours[900];
        g_power_working = 1; g_fake_tid[0] = 0; g_spawn_live = 0; g_uploads = 0; g_last_resume_ms = 0;
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_DONE; pthread_mutex_unlock(&g_job_mtx);
        slot("shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP);
        slot("ftpsrv", "ftpsrv.elf", HEX_P_NEW_FTP);
        slot("wkinst", "wkinst.elf", HEX_WK_A);
        slot("pkg-mutant-shop", "PKG-MUTANT-SHOP.elf", HEX_OURS_NEW);
        slot_path("shadowmountplus", "shadowmountplus.elf", a1, sizeof(a1));
        slot_path("ftpsrv", "ftpsrv.elf", a2, sizeof(a2));
        slot_path("wkinst", "wkinst.elf", wk, sizeof(wk));
        slot_path("pkg-mutant-shop", "PKG-MUTANT-SHOP.elf", ours, sizeof(ours));
        fp_sha_now(a1, s1); fp_sha_now(a2, s2);
        g_post_req = REQ_MARKED;

        /* (F1/H2) TWO ROWS DUE IN THE SAME TICK: one act per tick, and the second row kept - both restarted */
        proc_clear(); proc_add("shadowmountplus.elf", 104); proc_add("ftpsrv.elf", 105); pm_flush();
        deferred_clear();
        int r1 = pl_defer_add_for("shadowmountplus", "restart", s1, "", 0);
        int r2 = pl_defer_add_for("ftpsrv", "restart", s2, "", 0);
        defer_due();
        int seq0 = g_rs_seq, k0 = g_kills, l0 = g_loads;
        int acted1 = pl_defer_tick();
        defer_settle7();
        int left1 = defer_rows7();
        int acted2 = pl_defer_tick();
        defer_settle7();
        ok(r1 == 0 && r2 == 0 && acted1 == 1 && left1 == 1 && acted2 == 1 && g_rs_seq - seq0 == 2 &&
           g_kills - k0 == 2 && g_loads - l0 == 2 && defer_rows7() == 0,
           "D6 (F1/H2): two restart rows due in the same tick - one act per tick, the second row KEPT and restarted on "
           "the next (never lost to the one restart lane)");
        if (!(acted1 == 1 && left1 == 1 && g_rs_seq - seq0 == 2))
            printf("  (acted %d then %d, rows after the first %d, records %d, kills %d, loads %d, rows %d)\n",
                   acted1, acted2, left1, g_rs_seq - seq0, g_kills - k0, g_loads - l0, defer_rows7());

        /* (F1) THE LANE TAKEN when its act comes: the row stays, its minute kept, and acts once the lane is free */
        proc_clear(); proc_add("ftpsrv.elf", 105); pm_flush();
        deferred_clear();
        pl_defer_add_for("ftpsrv", "restart", s2, "", 0);
        defer_due();
        int hold = pl_rs_begin("shadowmountplus");             /* another restart holds the lane */
        k0 = g_kills; l0 = g_loads;
        pl_defer_tick();
        for (int i = 0; i < 200; i++) {                         /* its worker has settled the row */
            pthread_mutex_lock(&g_defer_lock); int ac = g_defer_n && g_defer[0].acting; pthread_mutex_unlock(&g_defer_lock);
            if (!ac) break;
            usleep(10000);
        }
        /* "its minute kept" is clear_since still SET - the code's own "not set" is 0, never
           a sign: defer_due() makes it now - 61 s, and now_ms_local counts from the (WSL) machine's boot, so
           in its first minute that is below zero and `> 0` failed for a row that was kept */
        int kept = defer_rows7() == 1 && defer_clear_of("ftpsrv") != 0 && g_kills == k0;
        pl_rs_end(hold, 1, "", "");
        pl_defer_tick();
        defer_settle7();
        ok(hold > 0 && kept && g_kills == k0 + 1 && g_loads == l0 + 1 && defer_rows7() == 0,
           "D6 (F1): a row whose act finds the restart lane taken is KEPT, its minute kept - and restarts once the "
           "lane is free");
        if (!(hold > 0 && kept && g_kills == k0 + 1 && g_loads == l0 + 1 && defer_rows7() == 0))   /* (fix 2) say why */
            printf("  (hold %d, kept %d, kills %d, loads %d, rows %d, clear_since %lld)\n", hold, kept, g_kills - k0,
                   g_loads - l0, defer_rows7(), defer_clear_of("ftpsrv"));

        /* (H1) THE PC'S OWN TRANSFER: no row - the console cannot see when it ends; the answer says so */
        snprintf(p, sizeof(p), "%s/ftpsrv.elf", PB_DIR); put_hex(p, HEX_P_NEW_FTP);
        proc_clear(); proc_add("ftpsrv.elf", 105); pm_flush();
        deferred_clear();
        r = route(pl_route_apply, "/api/payloads/apply?name=ftpsrv.elf&tag=9.9&by=pc&restart=1&defer=1&pc_busy=1");
        ok(!strcmp(g_status, "200 OK") && has(r, "\"why\":\"transfer-running\"") && has(r, "\"deferred\":false") &&
           has(r, "\"defer_why\":\"pc-busy\"") && defer_rows7() == 0,
           "D6 (H1): a restart held back by the PC's OWN transfer (pc_busy=1) leaves NO row, defer=1 or not - the "
           "answer says deferred:false, defer_why pc-busy (the PC keeps that action)");
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_DOWNLOAD; pthread_mutex_unlock(&g_job_mtx);
        r = route(pl_route_apply, "/api/payloads/apply?name=ftpsrv.elf&tag=9.9&by=pc&restart=1&defer=1");
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_DONE; pthread_mutex_unlock(&g_job_mtx);
        ok(has(r, "\"restart\":\"deferred\"") && has(r, "\"why\":\"transfer-running\"") && deferred_has("ftpsrv", "restart"),
           "D6 (H1): ...while one held back by the console's OWN transfer (its download job) does get a row - its "
           "facts see that one end");
        deferred_clear();
        hold = pl_rs_begin("shadowmountplus");
        r = route(pl_route_apply, "/api/payloads/apply?name=ftpsrv.elf&tag=9.9&by=pc&restart=1&defer=1");
        pl_rs_end(hold, 1, "", "");
        ok(has(r, "\"restart\":\"deferred\"") && has(r, "\"why\":\"busy\"") && deferred_has("ftpsrv", "restart"),
           "D6 (F4): a restart that finds the one lane taken, with defer=1, is left to the console as a row - no "
           "second press");
        deferred_clear();

        /* (M2) A RUN-ONCE ROW, ticked: the installer loaded ONCE, by the real act, and the row gone */
        proc_clear(); pm_flush(); deferred_clear();
        pl_defer_add_for("wkinst", "run-once", SHA_WK_A, "", 0);
        defer_due();
        l0 = g_loads;
        pl_defer_tick();
        defer_settle7();
        proc_clear(); pm_flush();                                /* the installer exits */
        defer_due();
        pl_defer_tick();
        defer_settle7();
        ok(g_loads == l0 + 1 && !strcmp(g_lastload, wk) && defer_rows7() == 0,
           "D6 (M2): a run-once row, ticked - the slot copy loaded ONCE by the real act, and the row gone");

        /* (L1) DONE ANOTHER WAY: a run-once pressed while its row waits ends the row - it never runs twice */
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
        g_body7 = "{\"stem\": \"wkinst\", \"sha\": \"" SHA_WK_A "\"}";
        r = route(ro_route, "/api/payloads/run-once");
        int row_made = deferred_has("wkinst", "run-once");
        g_fake_tid[0] = 0;
        l0 = g_loads;
        r = route(ro_route, "/api/payloads/run-once");
        int ran = has(r, "\"ran\":true");
        proc_clear(); pm_flush();                                /* the installer exits */
        defer_due();
        pl_defer_tick();
        defer_settle7();
        ok(row_made && ran && g_loads == l0 + 1 && defer_rows7() == 0,
           "D6 (L1): a run-once pressed while its row waits ends that row - the installer runs once, never twice");

        /* L1 AT ITS OTHER CALLERS. An explicit restart pressed while the stem's restart row
           waits (a game held it; the game ended, inside the row's minute): the press ends the row - ONE
           restart, never a second one by the row a minute later (pl_restart_now on its worker) */
        {
            snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); put_hex(p, HEX_NEW_SMP);
            slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
            proc_clear(); proc_add("shadowmountplus.elf", 104); pm_flush();
            deferred_clear();
            snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
            r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&restart=1&defer=1");
            int row_r = deferred_has("shadowmountplus", "restart");
            g_fake_tid[0] = 0;
            k0 = g_kills; l0 = g_loads;
            r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&restart=1");
            int started = has(r, "\"restart\":\"started\"");
            int gone_r = !deferred_has("shadowmountplus", "restart");
            defer_settle7();
            defer_due();
            pl_defer_tick();
            defer_settle7();
            ok(row_r && started && gone_r && g_kills == k0 + 1 && g_loads == l0 + 1 && defer_rows7() == 0,
               "D6 (L1): an explicit restart pressed while its row waits ends that row - restarted ONCE, and the "
               "row's minute brings no second restart");
            if (!(row_r && started && gone_r && g_kills == k0 + 1))
                printf("  (row %d, started %d, row gone %d, kills %d, loads %d, rows %d)\n", row_r, started, gone_r,
                       g_kills - k0, g_loads - l0, defer_rows7());
        }
        /* ...the console's own download asked to restart (the job's own worker - pl_restart_now's inside_job
           path) while the stem's row waits: the job's restart ends the row */
        {
            char rel[900];
            snprintf(rel, sizeof(rel), "%s/rel-smp-l1.elf", ROOTDIR); put_hex(rel, HEX_NEW_SMP);
            slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
            proc_clear(); proc_add("shadowmountplus.elf", 104); pm_flush();
            deferred_clear();
            snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
            r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&restart=1&defer=1");
            int row_j = deferred_has("shadowmountplus", "restart");
            g_fake_tid[0] = 0;
            k0 = g_kills; l0 = g_loads;
            pthread_mutex_lock(&g_job_mtx);
            memset(&g_job, 0, sizeof(g_job));
            g_job.id = 74; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1; g_job.want_restart = 1;
            snprintf(g_job.url, sizeof(g_job.url), "file:%s", rel);
            snprintf(g_job.path, sizeof(g_job.path), "%s/shadowmountplus.elf.part", PB_DIR);
            snprintf(g_job.final, sizeof(g_job.final), "%s/shadowmountplus.elf", PB_DIR);
            snprintf(g_job.tag, sizeof(g_job.tag), "1.1");
            snprintf(g_job.pm_file, sizeof(g_job.pm_file), "shadowmountplus.elf");
            snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
            snprintf(g_job.item, sizeof(g_job.item), "shadowmountplus");
            snprintf(g_job.name, sizeof(g_job.name), "shadowmountplus.elf");
            pthread_mutex_unlock(&g_job_mtx);
            dl_worker(NULL);
            char jrw[16];
            pthread_mutex_lock(&g_job_mtx); snprintf(jrw, sizeof(jrw), "%s", g_job.restart); pthread_mutex_unlock(&g_job_mtx);
            int gone_j = !deferred_has("shadowmountplus", "restart");
            defer_due();
            pl_defer_tick();
            defer_settle7();
            ok(row_j && !strcmp(jrw, "done") && gone_j && g_kills == k0 + 1 && g_loads == l0 + 1 && defer_rows7() == 0,
               "D6 (L1): ...and so does the console's own download that restarted it on its job's worker - ONE restart");
            if (!(row_j && gone_j && g_kills == k0 + 1))
                printf("  (row %d, job restart %s, row gone %d, kills %d, loads %d, rows %d)\n", row_j, jrw, gone_j,
                       g_kills - k0, g_loads - l0, defer_rows7());
            pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_DONE; pthread_mutex_unlock(&g_job_mtx);
            unlink(rel);
        }
        /* ...and our hand-over pressed while its own row waits (an upload held the first press): the route's
           press ends the row - our build loaded ONCE */
        {
            proc_clear(); pm_flush(); deferred_clear();
            slot("pkg-mutant-shop", "PKG-MUTANT-SHOP.elf", HEX_OURS_NEW);
            g_body7 = "{\"name\": \"PKG-MUTANT-SHOP.elf\", \"sha\": \"" SHA_OURS_NEW "\"}";
            g_uploads = 1;
            r = route(ho_route, "/api/payloads/handover");
            int row_h = deferred_has("pkg-mutant-shop", "handover") && has(r, "\"deferred\":true");
            g_uploads = 0;                                       /* idle again, inside the row's minute */
            l0 = g_loads;
            r = route(ho_route, "/api/payloads/handover");
            int rid_h = rid_of(r);
            int gone_h = !deferred_has("pkg-mutant-shop", "handover");
            rid_wait(rid_h, st7, ho7, 15000);
            defer_due();
            pl_defer_tick();
            defer_settle7();
            ok(row_h && rid_h > 0 && gone_h && !strcmp(st7, "done") && g_loads == l0 + 1 && !strcmp(g_lastload, ours) &&
               defer_rows7() == 0,
               "D6 (L1): our hand-over pressed while its own row waits ends that row - our build loaded ONCE");
            if (!(row_h && gone_h && g_loads == l0 + 1))
                printf("  (row %d, rid %d, row gone %d, state %s, loads %d, rows %d)\n", row_h, rid_h, gone_h, st7,
                       g_loads - l0, defer_rows7());
            proc_clear(); pm_flush(); deferred_clear();
        }
        /* the slots as this block's later cases expect them */
        slot("shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP);
        proc_clear(); pm_flush(); deferred_clear();

        /* (F10) THE ACT IS ON A WORKER: the watcher's tick returns at once although Payload Manager is slow */
        pl_defer_add_for("wkinst", "run-once", SHA_WK_A, "", 0);
        defer_due();
        l0 = g_loads;
        loop_watch();
        int acted = pl_defer_tick();
        int conns_here = g_loop_conns;
        g_loop_on = 0;
        defer_settle7();
        proc_clear(); pm_flush();
        /* (REWRITTEN 4.0.0: who asked, not how long it took) */
        ok(acted == 1 && conns_here == 0 && g_loads == l0 + 1 && defer_rows7() == 0,
           "D6 (F10/L2): the watcher's tick only decides - the act runs on a worker, and the tick asked Payload Manager "
           "nothing");
        if (conns_here) printf("  (the tick made %d connection(s))\n", conns_here);

        /* (M2) OUR HAND-OVER ROW, found by its stem, ticked: our build's slot loaded through Payload Manager */
        deferred_clear();
        pl_defer_add_for("pkg-mutant-shop", "handover", SHA_OURS_NEW, "", 0);
        defer_due();
        l0 = g_loads;
        pl_defer_tick();
        defer_settle7();
        ok(g_loads == l0 + 1 && !strcmp(g_lastload, ours) && defer_rows7() == 0,
           "D6 (M2): a hand-over row, ticked - the slot of our own build (found by its stem) loaded, the row gone");

        /* (L2) THE TICK LOOKS AT THE COPY BY THE SLOT FOUND WHEN THE ROW WAS MADE - no walk of Payload Manager's
           folders every tick: a slot whose meta.json is away for a moment is not looked up, its row stays */
        deferred_clear();
        pl_defer_add_for("wkinst", "run-once", SHA_WK_A, "", 0);
        {
            char meta[900], metab[600];
            snprintf(meta, sizeof(meta), "%s/data/pldmgr/payloads/local/wkinst/meta.json", ROOTDIR);
            readf(meta, metab, sizeof(metab));
            unlink(meta);
            pl_defer_tick();
            int kept_slot = defer_rows7() == 1 && defer_clear_of("wkinst") > 0;
            put(meta, metab);
            ok(kept_slot, "D6 (L2): the tick reads a row's copy by the slot found when it was made - no slot walk each "
                          "tick (its meta.json away for a moment, the row stays)");
        }
        deferred_clear();

        /* (F5) OUR HAND-OVER GOES LAST: while another row waits, neither its row nor the route hands over */
        proc_clear(); proc_add("ftpsrv.elf", 105); pm_flush();
        deferred_clear();
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");   /* a game holds ftpsrv's restart */
        pl_defer_add_for("ftpsrv", "restart", s2, "", 0);
        g_body7 = "{\"name\": \"PKG-MUTANT-SHOP.elf\", \"sha\": \"" SHA_OURS_NEW "\"}";
        l0 = g_loads;
        r = route(ho_route, "/api/payloads/handover");
        int route_held = !strcmp(g_status, "409 Conflict") && has(r, "\"why\":\"others-waiting\"") &&
                         has(r, "\"deferred\":true") && deferred_has("pkg-mutant-shop", "handover");
        defer_due();
        pl_defer_tick();
        defer_settle7();
        int none_yet = g_loads == l0 && defer_rows7() == 2;
        g_fake_tid[0] = 0;                                       /* the game ends */
        defer_due();
        pl_defer_tick();                                         /* ftpsrv first */
        defer_settle7();
        int ftp_first = g_loads == l0 + 1 && !deferred_has("ftpsrv", "restart") && deferred_has("pkg-mutant-shop", "handover");
        pl_defer_tick();                                         /* our row is the last: its minute starts now */
        defer_due();
        pl_defer_tick();
        defer_settle7();
        ok(route_held && none_yet && ftp_first && g_loads == l0 + 2 && !strcmp(g_lastload, ours) && defer_rows7() == 0,
           "D6 (F5): our hand-over waits while another row waits (409 busy, why others-waiting, and its row) - the "
           "restart goes first, our hand-over last, nothing lost to the new process's empty table");
        if (!(route_held && none_yet && ftp_first))
            printf("  (route held %d, none yet %d, ftpsrv first %d, loads %d, rows %d)\n", route_held, none_yet,
                   ftp_first, g_loads - l0, defer_rows7());

        /* (F3) A WAKE HOLDS EVERY ROW BACK A MINUTE: the clock stops in suspend, so a minute counted before a
           rest is no minute - nothing acts right after a wake, and the minute starts again */
        proc_clear(); proc_add("ftpsrv.elf", 105); pm_flush();
        deferred_clear();
        pl_defer_add_for("ftpsrv", "restart", s2, "", 0);
        defer_due();
        g_last_resume_ms = now_ms_local();                       /* the rest watcher has just seen a wake */
        k0 = g_kills;
        pl_defer_tick();
        defer_settle7();
        int held_wake = g_kills == k0 && defer_rows7() == 1 && defer_clear_of("ftpsrv") == 0;
        g_last_resume_ms = now_ms_local() - 61000;               /* a minute after the wake */
        pl_defer_tick();
        int restarted_minute = defer_clear_of("ftpsrv") > 0 && g_kills == k0;
        defer_due();
        pl_defer_tick();
        defer_settle7();
        g_last_resume_ms = 0;
        ok(held_wake && restarted_minute && g_kills == k0 + 1 && defer_rows7() == 0,
           "D6 (F3): right after a wake nothing acts (its minute starts again) - a minute after it, the row's own "
           "minute, then the act");
        proc_clear(); pm_flush(); deferred_clear();
        g_body7 = NULL;
    }

    /* ================= 4.0.0: how the press ended, in the row of the download it belongs to ================= */
    {
        static const char RUN_ONCE[] = "{\"stem\": \"wkinst\", \"sha\": \"" SHA_WK_A "\"}";
        g_power_working = 1; g_fake_tid[0] = 0; g_spawn_live = 0; g_uploads = 0; g_last_resume_ms = 0;
        proc_clear(); pm_flush(); deferred_clear();
        g_post_req = REQ_MARKED;
        /* an installer, its one run held back by a game, then done by the console */
        dl7(81, "wkinst", "wkinst.elf", HEX_WK_A, "0.8.4", 0);
        int staged1 = row7("staged", "idle", "", "stage", "done", "");
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
        g_body7 = RUN_ONCE;
        r = route(ro_route, "/api/payloads/run-once");
        int waits1 = has(r, "\"deferred\":true") &&
                     row7("delivered", "", "", "run", "queued", "It runs once when no game is running and the console is idle.");
        g_fake_tid[0] = 0;
        defer_due(); pl_defer_tick(); defer_settle7();
        ok(staged1 && waits1 && row7("delivered", "", "", "run", "done", "Ran once to finish the update."),
           "the download's row: an installer's row after its one run - delivered, its run step done - and while it waited, waiting; never "
           "again \"run it once, then restart the console\"");
        r = route(step_route7, "/api/payloads/step?job=81&k=run&state=done");
        ok(has(r, "\"ok\":true"), "the download's row: /api/payloads/step takes the step kind \"run\"");
        proc_clear(); pm_flush();
        /* Payload Manager did not take it: the tile is what is left, and the row says so */
        dl7(82, "wkinst", "wkinst.elf", HEX_WK_A, "0.8.4", 0);
        g_pm_noload = 1;
        r = route(ro_route, "/api/payloads/run-once");
        g_pm_noload = 0;
        ok(has(r, "load_refused") &&
           row7("staged", "idle", "", "run", "error", "Payload Manager did not start it - start it from its tile."),
           "the download's row: ...one Payload Manager did not start says that, and stays what it was");
        /* sixteen others wait: nothing will run it later, and the answer does not say it will */
        for (int i = 0; i < PL_DEFER_MAX; i++) {
            char fs[32]; snprintf(fs, sizeof(fs), "fill%d", i);
            (void)pl_defer_add(fs, "restart", SHA_X_UNK, "", "", 0, now_ms_local(), 0, 0);
        }
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
        r = route(ro_route, "/api/payloads/run-once");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"too_many_waiting\"") && !has(r, "deferred") &&
           has(r, "Too many updates already wait on this console") && has(r, "Start it from its tile.") &&
           !has(r, "It runs once when") && defer_rows7() == PL_DEFER_MAX &&
           row7("staged", "idle", "", "run", "error", "Too many updates already wait on this console"),
           "a full table: an installer the table has no room for is told so, and that its tile starts it - never \"It runs once when "
           "no game is running\"");
        g_fake_tid[0] = 0; deferred_clear();

        /* a restart a game held back: waiting, then running the new copy */
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        proc_clear(); proc_add("shadowmountplus.elf", 104); pm_flush();
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
        dl7(83, "shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP, "1.1", 1);
        int held3 = row7("staged", "idle", "after-game", "restart", "skipped", "A game is running");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&defer=1");
        int waits3 = has(r, "\"deferred\":true") &&
                     row7("delivered", "", "", "restart", "queued", "It restarts when no game is running and the console is idle.");
        g_fake_tid[0] = 0;
        defer_due(); pl_defer_tick(); defer_settle7();
        ok(held3 && waits3 && row7("running", "", "", "restart", "done", ""),
           "the download's row: a restart the console kept for later - its row waits, then runs the new copy; never again \"close the game, "
           "then restart it from its tile\"");
        /* ...one that stopped by itself meanwhile: its next start takes the new copy */
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
        dl7(84, "shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP, "1.1", 0);
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&defer=1");
        proc_clear(); pm_flush();
        g_fake_tid[0] = 0;
        defer_due(); pl_defer_tick(); defer_settle7();
        ok(row7("staged", "idle", "", "restart", "skipped", "It is not running"),
           "the download's row: ...one that had stopped by the time says so, and starts from its tile");
        /* ...one that did not come back */
        proc_add("shadowmountplus.elf", 105); pm_flush();
        g_pm_noload = 1;
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1");
        defer_settle7();
        for (int i = 0; i < 300 && g_rs_busy; i++) usleep(20000);
        g_pm_noload = 0;
        ok(has(r, "\"restart\":\"started\"") &&
           row7("staged", "idle", "", "restart", "error", "It did not come back - start it from its tile"),
           "the download's row: ...and one that did not come back says that, and is not called running");
        /* a press about OTHER bytes is another download's: the row is left as it is */
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        proc_clear(); proc_add("shadowmountplus.elf", 106); pm_flush();
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1");
        defer_settle7();
        ok(has(r, "\"restart\":\"started\"") &&
           row7("staged", "idle", "", "restart", "error", "It did not come back - start it from its tile"),
           "the download's row: a press about another copy of the same payload writes nothing into this download's row");
        /* the download before the job that runs now: A1 still shows it, so it is told too */
        proc_clear(); pm_flush();
        dl7(85, "wkinst", "wkinst.elf", HEX_WK_A, "0.8.4", 0);
        pthread_mutex_lock(&g_job_mtx);
        pl_phb_job_keep_locked();
        memset(&g_job, 0, sizeof(g_job)); g_job.id = 86; g_job.state = JOB_DONE;       /* a PC's game pull: no item */
        pthread_mutex_unlock(&g_job_mtx);
        r = route(ro_route, "/api/payloads/run-once");
        char *d = pl_payloads_reply("/api/payloads");
        ok(has(r, "\"ran\":true") && has(d, "\"id\":85,") && has(d, "\"outcome\":\"delivered\""),
           "the download's row: ...and the last payloads download before the job that runs now is told as well (A1's `job`)");
        free(d);
        /* one that runs already, started by somebody else: said, and not started again */
        proc_clear(); proc_add("wkinst.elf", 640); pm_flush();
        dl7(94, "wkinst", "wkinst.elf", HEX_WK_A, "0.8.4", 0);
        r = route(ro_route, "/api/payloads/run-once");
        ok(has(r, "\"already_running\":true") &&
           row7("delivered", "", "", "run", "skipped", "It is already running, so it was not started again."),
           "the download's row: ...an installer that was running already says that");
        /* another payload whose bytes are the same is not this download's */
        proc_clear(); pm_flush();
        dl7(95, "wkinst", "wkinst.elf", HEX_WK_A, "0.8.4", 0);
        slot("leoload", "leoload.elf", HEX_WK_A);
        int l5 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=leoload.elf");
        ok(has(r, "\"ok\":true") && g_loads == l5 + 1 && row7("staged", "idle", "", "stage", "done", "") &&
           !has(route(q_route7, "/api/queue"), "\"k\":\"run\""),
           "the download's row: a start of another payload that holds the very same bytes writes nothing into this one's row");
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/leoload", ROOTDIR); rmtree(p);
        /* a job that still runs writes its own row: a press about the same bytes leaves it alone */
        proc_clear(); pm_flush(); deferred_clear();
        pthread_mutex_lock(&g_job_mtx);
        g_job.state = JOB_DOWNLOAD; g_job.nsteps = 0; g_job.outcome[0] = g_job.staged_how[0] = 0;
        pthread_mutex_unlock(&g_job_mtx);
        r = route(ro_route, "/api/payloads/run-once");
        pthread_mutex_lock(&g_job_mtx);
        int untouched = g_job.nsteps == 0 && !g_job.outcome[0];
        g_job.state = JOB_DONE;
        pthread_mutex_unlock(&g_job_mtx);
        ok(has(r, "\"deferred\":true") && untouched,
           "the download's row: ...nor does a press into a download that still runs - its worker says how that ended");
        deferred_clear();

        /* ---- STARTED BY HAND WHILE ITS ROW WAITS: the row ends with it, whichever way it was started ---- */
        {
            static const char *const LANE[4] = { "Run on its tile", "Run of a copy only Payload Manager holds (a marked POST)",
                                                 "a phone's place with run=1", "a PC's own load (the record route)" };
            char wkp[900], pbp[900], inc[900], src[900], what[400];
            slot_path("wkinst", "wkinst.elf", wkp, sizeof(wkp));
            snprintf(pbp, sizeof(pbp), "%s/wkinst.elf", PB_DIR);
            snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
            for (int lane = 0; lane < 4; lane++) {
                proc_clear(); pm_flush(); deferred_clear();
                dl7(100 + lane, "wkinst", "wkinst.elf", HEX_WK_A, "0.8.4", 0);
                snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
                r = route(ro_route, "/api/payloads/run-once");
                int waits = has(r, "\"deferred\":true") && defer_rows7() == 1;
                int l0 = g_loads, want = 1;
                if (lane == 1) unlink(pbp);
                g_post_req = lane == 0 ? NULL : REQ_MARKED;
                if (lane < 2) {
                    r = route(get_payloads_load, "/api/payloads/load?name=wkinst.elf");
                } else if (lane == 2) {
                    snprintf(src, sizeof(src), "%s/wk-by-phone.elf", inc); put_hex(src, HEX_WK_A);
                    snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=wkinst.elf&run=1", src);
                    r = route(pl_route_place, rq);
                } else {
                    /* another file's start, recorded first, leaves the row: what it waits for has not happened */
                    snprintf(src, sizeof(src), "%s/wk-other.elf", inc); put_hex(src, HEX_X_UNK);
                    snprintf(rq, sizeof(rq), "/api/payloads/record?ran=1&path=%s&sha=%s&name=wkinst.elf&by=pc", src, SHA_X_UNK);
                    r = route(pl_route_record, rq);
                    waits = waits && has(r, "\"ok\":true") && defer_rows7() == 1;
                    unlink(src);
                    snprintf(rq, sizeof(rq), "/api/payloads/record?ran=1&path=%s&sha=%s&name=wkinst.elf&by=pc", wkp, SHA_WK_A);
                    r = route(pl_route_record, rq);
                    want = 0;                                    /* (the PC's load went to Payload Manager itself) */
                }
                g_post_req = REQ_MARKED;
                int started = g_loads - l0, left = defer_rows7();
                g_fake_tid[0] = 0;
                proc_clear(); pm_flush();                        /* it ran, and left nothing running */
                defer_due(); pl_defer_tick(); defer_settle7();
                snprintf(what, sizeof(what), "started by hand: %s ends the row that waited to run the same installer - it runs "
                                             "once for one update, and the download's row says it ran", LANE[lane]);
                int good = waits && started == want && left == 0 && g_loads == l0 + want &&
                           row7("delivered", "", "", "run", "done", "Ran once to finish the update.");
                ok(good, what);
                if (!good) printf("  (waits %d, loads +%d, rows left %d, a minute later +%d: %s)\n", waits, started, left, g_loads - l0, r);
            }
            /* a copy too big to be hashed at once: no record, but its row ends all the same */
            proc_clear(); pm_flush(); deferred_clear();
            pl_defer_add_for("wkinst", "run-once", SHA_WK_A, "", 0);
            int no_rec = pl_started_by_hand("wkinst", "", wkp, "run");
            ok(no_rec == -1 && defer_rows7() == 0 && pl_running_evidence("wkinst", "wkinst", NULL),
               "started by hand: ...a copy whose bytes cannot be read at once ends its row too, and is not started twice");
            /* a restart that waits: the payload stopped and started again by hand is not restarted once more */
            proc_clear(); pm_flush(); deferred_clear();
            slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
            proc_add("shadowmountplus.elf", 104); pm_flush();
            snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
            dl7(104, "shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP, "1.1", 0);
            r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&defer=1");
            int waits_r = has(r, "\"deferred\":true") && defer_rows7() == 1;
            proc_clear(); pm_flush();                            /* stopped by hand... */
            int l1 = g_loads, k1 = g_kills;
            r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
            int left_r = defer_rows7();
            g_fake_tid[0] = 0;
            defer_due(); pl_defer_tick(); defer_settle7();
            ok(waits_r && left_r == 0 && g_loads == l1 + 1 && g_kills == k1 &&
               row7("delivered", "", "", "restart", "done", "Started by hand."),
               "started by hand: ...a payload stopped and started again while its restart waits is not restarted once more, and "
               "its download's row no longer waits");
            /* no row waited: "start it from its tile" was done too - and a row that says it runs is left alone */
            proc_clear(); pm_flush();
            dl7(105, "shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP, "1.1", 0);
            int idle_r = row7("staged", "idle", "", "stage", "done", "");
            r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
            int run_r = row7("delivered", "", "", "run", "done", "Started by hand.");
            pthread_mutex_lock(&g_job_mtx); snprintf(g_job.outcome, sizeof(g_job.outcome), "running"); pthread_mutex_unlock(&g_job_mtx);
            proc_clear(); pm_flush();
            r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
            ok(idle_r && run_r && has(r, "\"ok\":true") && row7("running", "", "", "run", "done", "Started by hand."),
               "started by hand: ...a copy that was only staged reads as started, and one that reads as running stays so");
        }

        /* ---- A ROW THAT GOES WITHOUT ITS ACT: the download stops saying that it waits ---- */
        {
            pl_defer_t row;
            #define WAITING_WK(id) do { proc_clear(); pm_flush(); deferred_clear(); \
                dl7(id, "wkinst", "wkinst.elf", HEX_WK_A, "0.8.4", 0); \
                snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234"); g_body7 = RUN_ONCE; \
                r = route(ro_route, "/api/payloads/run-once"); g_fake_tid[0] = 0; row = g_defer[0]; } while (0)
            int l0 = g_loads;
            WAITING_WK(110);
            slot("wkinst", "wkinst.elf", HEX_X_UNK);             /* another PC delivered meanwhile */
            pl_defer_tick();
            ok(defer_rows7() == 0 && g_loads == l0 &&
               row7("downloaded", "", "", "run", "skipped", "Another copy took its place, so this one was not started."),
               "gone without its act: another copy in the slot - the row goes, and the download says what happened to it");
            WAITING_WK(111);
            snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/wkinst", ROOTDIR); rmtree(p);
            pl_defer_tick();
            ok(defer_rows7() == 0 &&
               row7("downloaded", "", "", "run", "skipped", "Payload Manager has no copy of it any more, so it was not started."),
               "gone without its act: ...no copy there at any more - said as that");
            WAITING_WK(112);
            slot("wkinst", "wkinst.elf", HEX_X_UNK);             /* ...between the tick's look and the act's */
            int rc1 = pl_defer_run(&row);
            ok(rc1 == PL_DEFER_GONE && g_loads == l0 &&
               row7("downloaded", "", "", "run", "skipped", "Another copy took its place, so this one was not started."),
               "gone without its act: ...seen only by the act itself - the same");
            WAITING_WK(113);
            slot("wkinst", "wkinst.elf", HEX_X_UNK);
            g_body7 = "{\"stem\": \"wkinst\", \"sha\": \"" SHA_X_UNK "\"}";
            r = route(ro_route, "/api/payloads/run-once");       /* the other PC's own run, of its own copy */
            ok(has(r, "\"ran\":true") && defer_rows7() == 0 &&
               row7("downloaded", "", "", "run", "skipped", "Another copy took its place, so this one was not started."),
               "gone without its act: ...and ended by the run of that other copy - this download is not said to have run");
            WAITING_WK(114);
            pthread_mutex_lock(&g_defer_lock); g_defer[0].at -= PL_DEFER_MAX_AGE_MS; pthread_mutex_unlock(&g_defer_lock);
            pl_defer_tick();
            ok(defer_rows7() == 0 &&
               row7("staged", "idle", "", "run", "skipped", "It waited six hours for the console to be idle - start it from its tile."),
               "gone without its act: six hours of waiting - its tile is what is left, and the row says so");
            /* a restart's */
            proc_clear(); pm_flush(); deferred_clear();
            slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
            proc_add("shadowmountplus.elf", 104); pm_flush();
            snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
            dl7(115, "shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP, "1.1", 0);
            r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&defer=1");
            g_fake_tid[0] = 0;
            row = g_defer[0];
            int held = defer_rows7() == 1 && row7("delivered", "", "", "restart", "queued", "It restarts when");
            slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
            int k0 = g_kills;
            rc1 = pl_defer_run(&row);
            ok(held && rc1 == PL_DEFER_GONE && g_kills == k0 &&
               row7("downloaded", "", "", "restart", "skipped", "Another copy took its place, so this one was not started."),
               "gone without its act: ...a restart whose copy was replaced the same");
            /* a restart whose worker could not be made: tried again by the table, and said each time */
            slot("shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP);
            pthread_mutex_lock(&g_job_mtx); g_job.nsteps = 0; g_job.outcome[0] = 0; pthread_mutex_unlock(&g_job_mtx);
            g_thread_fail = 1;
            rc1 = pl_defer_run(&row);
            g_thread_fail = 0;
            ok(rc1 == PL_DEFER_FAIL && g_kills == k0 &&
               row7("staged", "idle", "", "restart", "error", "It was not restarted"),
               "gone without its act: a restart with no room for its worker is one that did not start, and the row says so");
            #undef WAITING_WK
        }
        proc_clear(); pm_flush(); deferred_clear();
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); memset(&g_prev_phb, 0, sizeof(g_prev_phb)); pthread_mutex_unlock(&g_job_mtx);
        g_body7 = NULL;
    }

    /* ================= A RECORD STILL "doing" IS NEVER WRITTEN OVER ================= */
    /* the four records, every one still running (lane-0 records - Payload Manager's placements - run beside
       restarts now): the next record, with a lane or without, is refused (0), and each running record keeps
       its id - a rid the PC follows never vanishes under it */
    {
        int ids[4], all = 1, kept = 1;
        for (int i = 0; i < 300; i++) {                          /* nothing of the cases before still runs */
            int doing = 0;
            pthread_mutex_lock(&g_rs_lock);
            for (int k = 0; k < 4; k++) if (!strcmp(g_rs[k].state, "doing") && g_rs[k].id > 0) doing++;
            int b = g_rs_busy;
            pthread_mutex_unlock(&g_rs_lock);
            if (!doing && !b) break;
            usleep(20000);
        }
        for (int i = 0; i < 4; i++) { ids[i] = pl_rs_begin_ex("pldmgr-watch", 0); if (ids[i] <= 0) all = 0; }
        int fifth = pl_rs_begin_ex("ftpsrv", 0);
        int lane5 = pl_rs_begin("ftpsrv");
        pthread_mutex_lock(&g_rs_lock);
        for (int i = 0; i < 4; i++) {
            pl_rs_t *e = pl_rs_find_locked(ids[i]);
            if (!e || strcmp(e->state, "doing") || strcmp(e->n, "pldmgr-watch")) kept = 0;
        }
        pthread_mutex_unlock(&g_rs_lock);
        ok(all && fifth == 0 && lane5 == 0 && kept,
           "D4.1 (F4): four records still doing - the next one (with the lane or without) is refused, and no running "
           "record is written over");
        if (!(all && fifth == 0 && lane5 == 0 && kept))
            printf("  (four made %d, fifth %d, with the lane %d, kept %d)\n", all, fifth, lane5, kept);
        for (int i = 0; i < 4; i++) if (ids[i] > 0) pl_rs_end(ids[i], 1, "", "");
        if (fifth > 0) pl_rs_end(fifth, 1, "", "");
        if (lane5 > 0) pl_rs_end(lane5, 1, "", "");
    }

    /* ================= E7.7: two mounters never together; Kraken by one HTTP read ================= */
    {
        char smp_p[900], inc[900], src[900], m[40];
        g_post_req = REQ_MARKED;
        snprintf(smp_p, sizeof(smp_p), "%s/shadowmountplus.elf", PB_DIR); put_hex(smp_p, HEX_NEW_SMP);
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        proc_clear(); proc_add("kraken-mount.elf", 610); pm_flush();
        int loads0 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
        char cdet[300] = {0};
        json_str_after(r, "detail", cdet, sizeof(cdet));
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"conflict\"") && has(r, "\"other\":\"kraken-mount\"") &&
           g_loads == loads0, "E7.7: the console's own load route refuses ShadowMountPlus while Kraken Mount runs (409 conflict)");
        /* the sentence a TV shows names no stem - the page words it from `other` */
        ok(!strcmp(cdet, "Another payload that cannot run beside this one is running - stop it from its own page first, "
                         "then start this one.") && !strstr(cdet, "kraken") && !strstr(cdet, "shadowmount"),
           "E7.7 (F7): its detail says what happened and what to do, and names no stem (\"kraken-mount\" is no name for a TV)");
        proc_clear(); proc_add("shadowmountplus.elf", 104); pm_flush();
        r = route(get_payloads_load, "/api/payloads/load?name=kraken-mount.elf");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"other\":\"shadowmountplus\""),
           "E7.7: ...and Kraken Mount while ShadowMountPlus runs (the table read both ways round)");
        snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
        snprintf(src, sizeof(src), "%s/kr.elf", inc); put_hex(src, HEX_KRAKEN);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=kraken-mount.elf&run=1", src);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kraken-mount", ROOTDIR);
        r = route(pl_route_place, rq);
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"conflict\"") && !exists(p) && exists(src),
           "E7.7: a place that would RUN Kraken while ShadowMountPlus runs is refused whole - nothing copied");
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=kraken-mount.elf", src);
        r = route(pl_route_place, rq);
        ok(has(r, "\"ok\":true") && exists(p), "E7.7: ...while a place that only stages it is not refused");
        /* Kraken running by its port alone: proven by ONE HTTP read, never a bare connect */
        proc_clear(); pm_flush();
        PAYLOAD_PORTS[2].port = hport;
        int c0 = g_http_conns, gt0 = g_http_gets;
        r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"other\":\"kraken-mount\"") && g_http_conns > c0,
           "E7.7: Kraken Mount answering on its own port is running - the load is refused");
        int c1 = g_http_conns, c30 = 0;
        for (int i = 0; i < 5; i++) {
            /* (REWRITTEN 4.0.0: the memory's age is set - 20 s each time - not left to how long five replies take) */
            http_memo_set(hport, 1, 20000, 0);
            char *d = pl_payloads_reply("/api/payloads?stems=kraken-mount"); free(d);
        }
        c30 = g_http_conns;
        http_memo_set(hport, 1, 31000, 0);
        { char *d = pl_payloads_reply("/api/payloads?stems=kraken-mount"); free(d); }
        ok(c30 == c1 && g_http_conns == c1 + 1,
           "E1: the HTTP probe's answer is remembered (30 s) - five panels, no new connection; after that, one");
        ok(g_http_conns - c0 == g_http_gets - gt0 && g_http_gets > gt0,
           "S31: every connection to Kraken's port was one GET / HTTP/1.0 - never a bare connect-and-close");
        int c2 = g_http_conns;
        ok(!port_http_alive(9045) && !port_http_alive(9090) && g_http_conns == c2 && !http_probe_port_ok(9045) &&
           !http_probe_port_ok(9090) && !http_probe_port_ok(0) && http_probe_port_ok(8097),
           "E1: 9045 and 9090 are never asked, whatever a table says");
        pl_mounter(m, sizeof(m), NULL, NULL);
        ok(!strcmp(m, "kraken-mount"), "E7.7: /api/helpers' mounter names Kraken Mount when its port answers");
        PAYLOAD_PORTS[2].port = 0;
        g_ports_open[0] = SMP_API_PORT;
        pl_mounter(m, sizeof(m), NULL, NULL);
        ok(!strcmp(m, "shadowmountplus"), "E7.7: ...and ShadowMountPlus when only its API port answers");
        g_ports_open[0] = 0;
        pl_mounter(m, sizeof(m), NULL, NULL);
        ok(!m[0], "E7.7: ...and nothing when neither runs");
        proc_clear(); pm_flush();
    }

    /* ================= E7.7: KRAKEN MOUNT ANSWERS SHADOWMOUNTPLUS'S API PORT AS WELL ================= */
    {
        char why[40], msg[200], m[40], inc[900], src[900];
        int rid = 0, smp = 0, kr = 0, rc;
        g_post_req = REQ_MARKED;
        proc_clear(); pm_flush();                                /* no process of either name */
        PAYLOAD_PORTS[2].port = hport; g_ports_open[0] = SMP_API_PORT;
        http_memo_set(0, 0, 0, 0);
        g_nprobed = 0;
        int loads0 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"other\":\"kraken-mount\"") && g_loads == loads0,
           "E7.7: Kraken Mount runs and answers 10101 too - a Run of ShadowMountPlus is the conflict it is, never "
           "\"already running\"");
        char *d = pl_payloads_reply("/api/payloads?stems=kraken-mount,shadowmountplus");
        ok(live_x_has(d, "kraken-mount") && !live_x_has(d, "shadowmountplus") && has(d, "\"live_asked\":[\"shadowmountplus\""),
           "E7.7: ...the panel says Kraken runs and ShadowMountPlus does not");
        free(d);
        rc = pl_restart_now("shadowmountplus", 1, 0, 0, why, sizeof(why), msg, sizeof(msg), &rid);
        ok(rc == 0 && !strcmp(why, "not-running") && !msg[0],
           "E7.7: ...a Restart of ShadowMountPlus reads not-running, never \"it is not in Payload Manager's list\"");
        snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
        snprintf(src, sizeof(src), "%s/kr2.elf", inc); put_hex(src, HEX_KRAKEN);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=kraken-mount.elf&run=1", src);
        r = route(pl_route_place, rq);
        ok(!strcmp(g_status, "200 OK") && has(r, "\"already_running\":true") && !has(r, "conflict") && g_loads == loads0,
           "E7.7: ...and a new Kraken sent over the one that runs is placed, not refused in ShadowMountPlus's name");
        pl_mounter(m, sizeof(m), &smp, &kr);
        ok(!strcmp(m, "kraken-mount") && !smp && kr, "E7.7: /api/helpers names one mounter, Kraken Mount");
        ok(!probed7(SMP_API_PORT), "S31: ...and in all of that 10101 was never connected to - Kraken reads every "
                                   "connection as a request");
        proc_add("shadowmountplus.elf", 104); pm_flush();
        d = pl_payloads_reply("/api/payloads?stems=kraken-mount");
        ok(live_x_has(d, "shadowmountplus"), "E7.7: a LISTED ShadowMountPlus is running all the same");
        free(d);
        proc_clear(); pm_flush();
        http_memo_set(hport, 0, 5000, 0);                        /* the last panel found no Kraken; it has started since */
        d = pl_payloads_reply("/api/payloads?stems=kraken-mount");
        ok(!live_x_has(d, "shadowmountplus"),
           "E7.7: a remembered silence of Kraken's does not make an open 10101 ShadowMountPlus - Kraken is asked again");
        free(d);
        PAYLOAD_PORTS[2].port = 0; http_memo_set(0, 0, 0, 0);
        d = pl_payloads_reply("/api/payloads");
        r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
        ok(live_x_has(d, "shadowmountplus") && has(r, "\"already_running\":true"),
           "E7.7: with Kraken silent, 10101 is ShadowMountPlus's, as it always was (the control)");
        free(d);
        g_ports_open[0] = 0;
    }

    /* ================= E7.7: WHAT STARTS A PAYLOAD ASKS NOW, WHATEVER A PANEL REMEMBERS ================= */
    {
        int kp = 0, kp2 = 0, ls = listen_any(&kp), l2 = listen_any(&kp2), one = 1;
        close(ls); close(l2);                                    /* two ports nobody listens on */
        g_post_req = REQ_MARKED;
        proc_clear(); pm_flush(); http_memo_set(0, 0, 0, 0);
        PAYLOAD_PORTS[2].port = kp;
        char *d = pl_payloads_reply("/api/payloads?stems=kraken-mount");
        int down = d && !live_x_has(d, "kraken-mount");
        free(d);
        int loads0 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=kraken-mount.elf");
        int ran1 = g_loads == loads0 + 1;
        proc_clear(); pm_flush();                                /* Payload Manager lists it as payload.elf: nobody's name */
        r = route(get_payloads_load, "/api/payloads/load?name=kraken-mount.elf");
        int twice = has(r, "\"already_running\":true");
        r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
        ok(down && ran1 && twice && !strcmp(g_status, "409 Conflict") && has(r, "\"other\":\"kraken-mount\"") &&
           g_loads == loads0 + 1,
           "E7.7: pressed again before it listens, Kraken Mount is not started twice, nor ShadowMountPlus beside it");
        /* it answers now - and the last panel, 5 s ago, found nobody */
        static int ks;
        ks = socket(AF_INET, SOCK_STREAM, 0);
        setsockopt(ks, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
        struct sockaddr_in a; memset(&a, 0, sizeof(a));
        a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001); a.sin_port = htons((unsigned short)kp);
        ok(bind(ks, (struct sockaddr *)&a, sizeof(a)) == 0 && listen(ks, 16) == 0, "(Kraken Mount's port opened)");
        { pthread_t t; pthread_create(&t, NULL, http_thread, &ks); pthread_detach(t); }
        http_memo_set(kp, 0, 5000, 0);
        r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
        int refused = !strcmp(g_status, "409 Conflict") && has(r, "\"other\":\"kraken-mount\"");
        http_memo_set(kp, 0, 5000, 0);
        r = route(get_payloads_load, "/api/payloads/load?name=kraken-mount.elf");
        ok(refused && has(r, "\"already_running\":true") && g_loads == loads0 + 1,
           "E7.7: started within 30 s of a panel that found nobody - a Run of ShadowMountPlus is refused, a second "
           "Run of Kraken starts nothing");
        http_memo_set(kp, 0, 2500, 20000);
        d = pl_payloads_reply("/api/payloads?stems=kraken-mount");
        int seen = live_x_has(d, "kraken-mount");
        free(d);
        int c0 = g_http_conns;
        http_memo_set(kp, 0, -10000, 20000);
        d = pl_payloads_reply("/api/payloads?stems=kraken-mount");
        ok(seen && !live_x_has(d, "kraken-mount") && g_http_conns == c0,
           "E7.7: ...and the panel sees it come up - after this shop started it, \"no answer\" is asked again every 2 s, "
           "not every 30");
        free(d);
        /* the other way: it was stopped, and the last panel found it running */
        PAYLOAD_PORTS[2].port = kp2;
        http_memo_set(kp2, 1, 5000, 0);
        d = pl_payloads_reply("/api/payloads?stems=kraken-mount");
        int remembered = live_x_has(d, "kraken-mount");
        free(d);
        http_memo_set(kp2, 1, 5000, 0);
        r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
        ok(remembered && !strcmp(g_status, "200 OK") && !has(r, "already_running") && g_loads == loads0 + 2,
           "E7.7: stopped within 30 s of a panel that found it - ShadowMountPlus starts, the panel's memory its own");
        PAYLOAD_PORTS[2].port = 0; http_memo_set(0, 0, 0, 0);
        proc_clear(); pm_flush();
    }

    /* ================= ...AND WHATEVER THE PROCESS LIST WAS A SECOND AGO: nothing here is flushed between two presses ================= */
    {
        char inc[900], src[900], kb[900];
        g_post_req = REQ_MARKED;
        snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
        snprintf(kb, sizeof(kb), "%s/kstuff.elf", PB_DIR); put_hex(kb, HEX_B_KST);
        for (int late = 0; late < 2; late++) {
            /* `late`: Payload Manager has taken it, and its process is in no list yet */
            char what[300];
            proc_clear(); pm_flush();
            g_pm_unlisted = late;
            int l0 = g_loads;
            r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
            int first = has(r, "\"ok\":true") && g_loads == l0 + 1;
            r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
            int again = has(r, "\"already_running\":true");
            snprintf(src, sizeof(src), "%s/kr3.elf", inc); put_hex(src, HEX_KRAKEN);
            snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=kraken-mount.elf&run=1", src);
            r = route(pl_route_place, rq);
            int placed = !strcmp(g_status, "409 Conflict") && has(r, "\"other\":\"shadowmountplus\"");
            r = route(get_payloads_load, "/api/payloads/load?name=kraken-mount.elf");
            snprintf(what, sizeof(what), "E7.7: ShadowMountPlus started by this shop%s - pressed again at once it is not started twice, "
                                         "and Kraken Mount, sent or run at once, not beside it",
                     late ? ", its process not listed yet" : "");
            ok(first && again && placed && !strcmp(g_status, "409 Conflict") && has(r, "\"other\":\"shadowmountplus\"") && g_loads == l0 + 1, what);
            if (g_loads != l0 + 1) printf("  (first %d, again %d, placed refused %d, loads +%d)\n", first, again, placed, g_loads - l0);
            proc_clear(); pm_flush();
            l0 = g_loads;
            /* REWRITTEN 4.0.0: a kstuff is loaded once in a boot, so its second press is told that, for the whole of it */
            { char rf[900]; snprintf(rf, sizeof(rf), "%s/kstuff", PL_RAN_DIR); unlink(rf); }
            for (int i = 0; i < 2; i++) r = route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
            ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"once-per-boot\"") && g_loads == l0 + 1,
               late ? "...nor kstuff, not listed yet" : "a jailbreak layer pressed twice at once is started once");
            /* ...and any other payload that names no port: by the start itself, until its process is listed */
            snprintf(kb, sizeof(kb), "%s/somepad.elf", PB_DIR); put_hex(kb, HEX_X_UNK);
            proc_clear(); pm_flush();
            l0 = g_loads;
            for (int i = 0; i < 2; i++) r = route(get_payloads_load, "/api/payloads/load?name=somepad.elf");
            ok(has(r, "\"already_running\":true") && g_loads == l0 + 1,
               late ? "...nor any other, not listed yet" : "any other payload pressed twice at once is started once");
        }
        /* it never came up: after 3 s (the literal, never the define) the list is all there is again */
        int l1 = g_loads;
        pthread_mutex_lock(&g_pl_starts_lock);
        for (int i = 0; i < PL_STARTS; i++) g_pl_starts[i].at -= 3000;
        pthread_mutex_unlock(&g_pl_starts_lock);
        r = route(get_payloads_load, "/api/payloads/load?name=somepad.elf");
        ok(has(r, "\"ok\":true") && !has(r, "already_running") && g_loads == l1 + 1,
           "...a start nothing came of does not hold the next one back for longer than a process takes to appear");
        g_pm_unlisted = 0;
        /* seen running, then ended: the list is the evidence from then on, not the start a second ago */
        proc_clear(); pm_flush();
        l1 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=somepad.elf");
        int seen = pl_running_evidence("somepad", "somepad", NULL);
        pthread_mutex_lock(&g_fk); g_nproc = 0; pthread_mutex_unlock(&g_fk);
        int ended = !pl_running_evidence("somepad", "somepad", NULL);
        r = route(get_payloads_load, "/api/payloads/load?name=somepad.elf");
        ok(seen && ended && has(r, "\"ok\":true") && !has(r, "already_running") && g_loads == l1 + 2,
           "...and one that ran and ended is started again at once");
        unlink(kb);
        /* started by somebody else since the list was last read - Payload Manager's own page, a PC */
        proc_clear(); pm_flush();
        proc_add("shadowmountplus.elf", 104);
        l1 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
        int theirs = has(r, "\"already_running\":true");
        proc_clear(); pm_flush();
        proc_add("shadowmountplus.elf", 104);
        r = route(get_payloads_load, "/api/payloads/load?name=kraken-mount.elf");
        ok(theirs && !strcmp(g_status, "409 Conflict") && has(r, "\"other\":\"shadowmountplus\"") && g_loads == l1,
           "...and one that somebody else started a moment ago is seen - the list is asked now, not remembered");
        /* what has run since the boot, recorded before its copy is replaced, is no start */
        proc_clear(); pm_flush();
        pl_ran_write("kstuff", SHA_B_KST, "/data/x", "autoload");
        ok(!pl_running_evidence("kstuff", "kstuff", NULL), "...nor is a record of what the boot started a start made now");
        /* THE MIDDLE OF A RESTART: the old process is gone, the new one is not started yet */
        slot("shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP);
        proc_clear(); proc_add("shadowmountplus.elf", 104); pm_flush();
        g_kill_stall = 1; g_kill_entered = 0;
        l1 = g_loads;
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus&stage=0&restart=1&explicit=1");
        int rs_started = has(r, "\"restart\":\"started\"");
        for (int i = 0; i < 1500 && !g_kill_entered; i++) usleep(10000);
        r = route(get_payloads_load, "/api/payloads/load?name=shadowmountplus.elf");
        int gap_run = has(r, "\"already_running\":true");
        r = route(get_payloads_load, "/api/payloads/load?name=kraken-mount.elf");
        int gap_other = !strcmp(g_status, "409 Conflict") && has(r, "\"other\":\"shadowmountplus\""), gap_loads = g_loads - l1;
        g_kill_stall = 0;
        defer_settle7();
        ok(rs_started && g_kill_entered && gap_run && gap_other && gap_loads == 0 && g_loads == l1 + 1,
           "...and while this shop restarts it, its old process gone and the new one not there yet, a Run starts no second one, nor "
           "its conflict beside it");
        unlink(kb);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); rmtree(p);
        proc_clear(); pm_flush();
    }

    /* ================= E7.7: KRAKEN MOUNT IN PAYLOAD MANAGER'S AUTOLOAD, AS A REPOSITORY COPY ================= */
    {
        char rd[900], rf[900], al[900], o2[64], how[16], names[4][64];
        snprintf(rd, sizeof(rd), "%s/data/pldmgr/payloads/repo/kraken-mount@1a2b3c4d", ROOTDIR); mkdirs(rd);
        snprintf(rf, sizeof(rf), "%s/kraken-mount.elf", rd); put_hex(rf, HEX_KRAKEN);
        snprintf(rf, sizeof(rf), "%s/meta.json", rd);
        put(rf, "{\"schema\": 2, \"kind\": \"repo\", \"filename\": \"kraken-mount.elf\", \"version\": \"v0.4.4\"}");
        snprintf(al, sizeof(al), "%s/data/pldmgr/autoload.txt", ROOTDIR);
        slot("kraken-mount", "kraken-mount.elf", HEX_KRAKEN);
        put(al, "!3000\nrepo/kraken-mount@1a2b3c4d\n");
        pl_staged_how("kraken-mount", how, sizeof(how));
        ok(pl_stem_autoloaded("kraken-mount") && pl_conflict_at_boot("shadowmountplus", o2, sizeof(o2)) &&
           !strcmp(o2, "kraken-mount") && !pl_conflict_running("shadowmountplus", o2, sizeof(o2)),
           "E7.7: Kraken Mount loaded at boot from a Payload Manager repository is seen by the boot's guard");
        ok(!strcmp(how, "idle") && pm_autoload_read(names, 4) == 0,
           "E7.7: ...while a copy staged into its own slot starts when its tile says so - that line does not start it, "
           "and the slots' list has no repository copy in it");
        put(al, "!3000\nrepo/gone@99999999\nrepo/kraken-mount2@1a2b3c4d\n");
        ok(!pl_stem_autoloaded("kraken-mount") && !pl_conflict_at_boot("shadowmountplus", o2, sizeof(o2)),
           "E7.7: a line whose copy is gone, or another payload's, is nobody's");
        put(al, "!3000\nlocal/kraken-mount\n");
        pl_staged_how("kraken-mount", how, sizeof(how));
        ok(pl_stem_autoloaded("kraken-mount") && pl_conflict_at_boot("shadowmountplus", o2, sizeof(o2)) && !strcmp(how, "boot"),
           "E7.7: its own slot in the list is read as before (the control)");
        unlink(al); rmtree(rd);
    }

    /* ================= load_slot: A PAYLOAD ONLY PAYLOAD MANAGER HOLDS ================= */
    {
        char lp[900], kpth[900];
        pms_ran rr;
        static const char *const RQ3[3] = { NULL, REQ_UNMARKED, REQ_MARK0 };
        int quiet = 1;
        proc_clear(); pm_flush(); PAYLOAD_PORTS[2].port = 0; g_ports_open[0] = 0;
        slot("leoload", "leoload_v0.4a.elf", HEX_X_UNK);
        slot_path("leoload", "leoload_v0.4a.elf", lp, sizeof(lp));
        int loads0 = g_loads;
        for (int k = 0; k < 3; k++) {
            g_post_req = RQ3[k];
            r = route(get_payloads_load, "/api/payloads/load?name=leoload_v0.4a.elf");
            if (!has(r, "\"ok\":false") || !has(r, "This console does not have that one.") || g_loads != loads0) quiet = 0;
        }
        ok(quiet, "load_slot (R14): a GET, and a POST without the mark, start nothing a GET did not start before");
        g_post_req = REQ_MARKED;
        r = route(get_payloads_load, "/api/payloads/load?name=leoload_v0.4a.elf");
        ok(has(r, "\"ok\":true") && has(r, "\"ran\":\"leoload_v0.4a.elf\"") && has(r, "\"staged\":false") &&
           g_loads == loads0 + 1 && !strcmp(g_lastload, lp) && file_is(lp, HEX_X_UNK) &&
           pl_ran_read("leoload", &rr) && !strcmp(rr.sha, SHA_X_UNK),
           "load_slot: a marked Run of a payload only Payload Manager holds starts its own copy there, and records it");
        r = route(get_payloads_load, "/api/payloads/load?name=leoload_v0.4a.elf");
        ok(has(r, "\"already_running\":true") && g_loads == loads0 + 1, "load_slot: ...never a second one");
        slot("kraken-mount", "kraken-mount.elf", HEX_KRAKEN);
        slot_path("kraken-mount", "kraken-mount.elf", kpth, sizeof(kpth));
        snprintf(p, sizeof(p), "%s/kraken-mount.elf", PB_DIR); unlink(p);
        proc_clear(); proc_add("shadowmountplus.elf", 104); pm_flush();
        r = route(get_payloads_load, "/api/payloads/load?name=kraken-mount.elf");
        int conf = !strcmp(g_status, "409 Conflict") && has(r, "\"other\":\"shadowmountplus\"") && g_loads == loads0 + 1;
        proc_clear(); pm_flush();
        r = route(get_payloads_load, "/api/payloads/load?name=kraken-mount.elf");
        ok(conf && has(r, "\"ok\":true") && g_loads == loads0 + 2 && !strcmp(g_lastload, kpth),
           "load_slot: ...its conflict refuses it as any Run, and without one it starts");
        proc_clear(); pm_flush(); http_memo_set(0, 0, 0, 0);
        slot("famx", "famx.elf", HEX_FX_A20);
        slot("pkg-mutant-shop", "PKG-MUTANT-SHOP.elf", HEX_OURS_NEW);
        r = route(get_payloads_load, "/api/payloads/load?name=famx.elf");
        int fam = has(r, "This console does not have that one.");
        r = route(get_payloads_load, "/api/payloads/load?name=PKG-MUTANT-SHOP.elf");
        ok(fam && has(r, "This console does not have that one.") && g_loads == loads0 + 2,
           "load_slot: a stem two projects share is not started from a slot the press did not name, and this app hands over instead");
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/famx", ROOTDIR); rmtree(p);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/leoload", ROOTDIR); rmtree(p);
        proc_clear(); pm_flush();
    }

    /* ================= again=1: ONE THAT TAKES ITS OWN RUNNING COPY'S PLACE ================= */
    {
        static const char *const RQ3[3] = { NULL, REQ_UNMARKED, REQ_MARKED };
        static const struct { const char *name, *file, *proc; } SR[3] = {
            { "omnipad", "OmniPad-PS5.elf", "OmniPad-PS5.elf" }, { "kraken-mount", "kraken-mount.elf", "kraken-mount.elf" },
            { "patch-bundle-loader-prospero", "patch-bundle-loader-prospero.elf", "patch-server.elf" } };
        int same = 1, anew = 1, nop = 1;
        char said[300] = "";
        for (int k = 0; k < 3; k++) {
            slot(SR[k].name, SR[k].file, HEX_X_UNK);
            snprintf(p, sizeof(p), "%s/%s.elf", PB_DIR, SR[k].name); unlink(p);
            proc_clear(); proc_add(SR[k].proc, 700 + k); pm_flush();
            int l0 = g_loads;
            for (int q = 0; q < 3; q++) {                    /* a GET, a POST without the mark, a marked one that does not ask for it */
                g_post_req = RQ3[q];
                snprintf(rq, sizeof(rq), "/api/payloads/load?name=%s%s", SR[k].file, q < 2 ? "&again=1" : "&again=0");
                r = route(get_payloads_load, rq);
                if (!has(r, "\"already_running\":true") || g_loads != l0) same = 0;
            }
            g_post_req = REQ_MARKED;
            snprintf(rq, sizeof(rq), "/api/payloads/apply?name=%s&stage=0&restart=1&explicit=1", SR[k].name);
            r = route(pl_route_apply, rq);
            pl_proc_t now[8];
            if (!has(r, "\"why\":\"no-process\"") || !has(r, "\"restart\":\"failed\"") || g_loads != l0 ||
                pl_proc_pid(now, pl_procs(now, 8, 1), k == 2 ? "patch-server" : SR[k].name) != 700 + k)
                { nop = 0; snprintf(said, sizeof(said), "%s", r); }
            snprintf(rq, sizeof(rq), "/api/payloads/load?name=%s&again=1", SR[k].file);
            r = route(get_payloads_load, rq);
            if (!has(r, "\"ok\":true") || has(r, "already_running") || g_loads != l0 + 1)
                { anew = 0; snprintf(said, sizeof(said), "%s", r); }
        }
        ok(same, "again: a GET, a POST without the mark, and one that does not ask for it start none of the three beside itself (R14)");
        ok(nop, "again: a restart press on one of the three is told that there is no process to stop, and stops nothing");
        ok(anew, "again: a marked press with again=1 starts each of the three once more");
        if (!(nop && anew)) printf("  (%s)\n", said);
        /* NOTHING ELSE, AND NOTHING THAT IS ASKED BESIDES IS LEFT OUT */
        slot("leoload", "leoload.elf", HEX_X_UNK);
        proc_clear(); proc_add("leoload.elf", 720); pm_flush();
        int l1 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=leoload.elf&again=1");
        int other = has(r, "\"already_running\":true") && g_loads == l1;
        proc_clear(); proc_add("shadowmountplus.elf", 104); proc_add("kraken-mount.elf", 701); pm_flush();
        r = route(get_payloads_load, "/api/payloads/load?name=kraken-mount.elf&again=1");
        int conf = !strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"conflict\"") && g_loads == l1;
        ok(other && conf, "again: ...no other payload, and never past its conflict");
        proc_clear(); proc_add("kraken-mount.elf", 701); proc_add("OmniPad-PS5.elf", 700); pm_flush();
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
        r = route(get_payloads_load, "/api/payloads/load?name=kraken-mount.elf&again=1");
        int game = !strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"game-running\"") && g_loads == l1;
        r = route(pl_route_apply, "/api/payloads/apply?name=kraken-mount&stage=0&restart=1&explicit=1");
        game = game && has(r, "\"why\":\"game-running\"");
        proc_add("patch-server.elf", 702); pm_flush();
        r = route(get_payloads_load, "/api/payloads/load?name=patch-bundle-loader-prospero.elf&again=1");
        game = game && !strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"game-running\"") && g_loads == l1;
        r = route(get_payloads_load, "/api/payloads/load?name=OmniPad-PS5.elf&again=1");
        ok(game && has(r, "\"ok\":true") && g_loads == l1 + 1,
           "again: not while a game stands on what it does - by the list, or by its own row - and one no game needs is started all the same");
        g_fake_tid[0] = 0;
        for (int k = 0; k < 3; k++) { snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/%s", ROOTDIR, SR[k].name); rmtree(p); }
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/leoload", ROOTDIR); rmtree(p);
        proc_clear(); pm_flush();
    }

    /* ================= ONCE PER BOOT, OF ONE WHOSE PROCESS THE CATALOGUE NAMES ================= */
    {
        char bp[900], rf[900];
        slot("byepervisor", "byepervisor.elf", HEX_X_UNK);
        slot_path("byepervisor", "byepervisor.elf", bp, sizeof(bp));
        snprintf(rf, sizeof(rf), "%s/byepervisor", PL_RAN_DIR);
        g_post_req = REQ_MARKED;
        int l0 = g_loads;
        proc_clear(); proc_add("bye_daemon.elf", 730); pm_flush(); unlink(rf);
        r = route(get_payloads_load, "/api/payloads/load?name=byepervisor.elf");
        int live = has(r, "\"error\":\"once-per-boot\"") && g_loads == l0;
        /* its process is gone: the record of its start says nothing any more - once the list was read */
        proc_clear(); proc_add("ftpsrv.elf", 731); pm_flush();
        pl_ran_write("byepervisor", SHA_X_UNK, bp, "run");
        starts_forget();
        g_pm_unlisted = 1;
        r = route(get_payloads_load, "/api/payloads/load?name=byepervisor.elf");
        int gone = has(r, "\"ok\":true") && g_loads == l0 + 1;
        /* ...and the start of a moment ago counts until its process had time to come */
        r = route(get_payloads_load, "/api/payloads/load?name=byepervisor.elf");
        int soon = has(r, "\"error\":\"once-per-boot\"") && g_loads == l0 + 1;
        g_pm_unlisted = 0;
        /* a list that cannot be read (none of its processes) proves nothing: the record stands */
        proc_clear(); pm_flush();
        r = route(get_payloads_load, "/api/payloads/load?name=byepervisor.elf");
        int unread = has(r, "\"error\":\"once-per-boot\"") && g_loads == l0 + 1;
        ok(live && gone && soon && unread,
           "once per boot: a homebrew enabler whose process the catalogue names is loaded while that one is listed, or was started a moment "
           "ago - and by its record only when the list says nothing");
        if (!(live && gone && soon && unread)) printf("  (listed %d, gone %d, a moment ago %d, no list %d: %s)\n", live, gone, soon, unread, r);
        unlink(rf);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/byepervisor", ROOTDIR); rmtree(p);
        proc_clear(); pm_flush();
    }

    /* ================= E7.7: TWO HOMEBREW ENABLERS, BY THE RECORD OF ONE'S START ================= */
    {
        static const char *const HN[2] = { "onionhen", "hyperhen" };
        char inc[900], src[900], rec[900], hp[900], m[80], det[300] = "";
        int each = 1, said = 1;
        g_post_req = REQ_MARKED;
        snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
        slot("onionhen", "onionhen.elf", HEX_HEN_P); slot("hyperhen", "hyperhen.elf", HEX_X_UNK);
        for (int k = 0; k < 2; k++) {                        /* (none of the two has a process: the list says that it was read) */
            proc_clear(); proc_add("ftpsrv.elf", 740); pm_flush();
            slot_path(HN[k], k ? "hyperhen.elf" : "onionhen.elf", hp, sizeof(hp));
            pl_ran_write(HN[k], k ? SHA_X_UNK : SHA_HEN_P, hp, "run");
            starts_forget();                                 /* (not the start of a moment ago: its record alone) */
            int l0 = g_loads;
            snprintf(rq, sizeof(rq), "/api/payloads/load?name=%s.elf", HN[!k]);
            r = route(get_payloads_load, rq);
            snprintf(m, sizeof(m), "\"other\":\"%s\"", HN[k]);
            if (strcmp(g_status, "409 Conflict") || !has(r, "\"error\":\"conflict\"") || !has(r, m) || g_loads != l0) each = 0;
            json_str_after(r, "detail", det, sizeof(det));
            if (strcmp(det, "Another homebrew enabler is already loaded - restart the console to load this one instead.")) said = 0;
            if (k) {                                         /* a place that would start the other one, sent under a name of its own */
                snprintf(hp, sizeof(hp), "%s/data/pldmgr/payloads/local/onionhen", ROOTDIR); rmtree(hp);
                snprintf(src, sizeof(src), "%s/hn.elf", inc); put_hex(src, HEX_HEN_P);
                snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=toolbox.elf&run=1", src);
                r = route(pl_route_place, rq);
                if (strcmp(g_status, "409 Conflict") || !has(r, m) || exists(hp) || !exists(src) || g_loads != l0) each = 0;
                unlink(src);
            }
            snprintf(rec, sizeof(rec), "%s/%s", PL_RAN_DIR, HN[k]); unlink(rec);
        }
        ok(each, "E7.7: one homebrew enabler is not started while the other was loaded in this boot - by its record, by what the file is");
        ok(said, "E7.7: ...and its detail says to restart the console: neither has a page it could be stopped from");
        if (!each || !said) printf("  (%s)\n", r);
        for (int k = 0; k < 2; k++) { snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/%s", ROOTDIR, HN[k]); rmtree(p); }
        proc_clear(); pm_flush();
    }

    /* ================= nv: A NAME AN OLDER READER WOULD TAKE FOR ANOTHER PROJECT'S ================= */
    {
        char ks[900], pb[900], h1[72];
        static const struct { const char *doc, *hex, *sha, *rv, *nv; } K[3] = {
            { "nv-ng", NULL, SHA_KS_NG100, "\"rv\":\"\"", "\"nv\":\"v1.00\"" },
            { "nv-lite", NULL, SHA_KS_LITE110, "\"rv\":\"v1.10\"", "" },
            { "nv-unproven", NULL, SHA_KS_UNP, "\"rv\":\"\"", "\"nv\":\"v0.9-mine\"" },
        };
        const char *hex[3] = { HEX_KS_NG100, HEX_KS_LITE110, HEX_KS_UNP };
        pl_journal_add(SHA_KS_UNP, "kstuff", "phone", "v0.9-mine");
        snprintf(pb, sizeof(pb), "%s/kstuff.elf", PB_DIR);
        proc_clear(); proc_add("kstuff.elf", 61); pm_flush();
        for (int k = 0; k < 3; k++) {
            slot("kstuff", "kstuff.elf", hex[k]);
            slot_path("kstuff", "kstuff.elf", ks, sizeof(ks));
            put_hex(pb, hex[k]);
            fp_sha_now(ks, h1); fp_sha_now(pb, h1);
            pl_ran_write("kstuff", K[k].sha, ks, "run");
            char *d = pl_payloads_reply("/api/payloads");
            const char *hv = d ? strstr(d, "\"have\":[") : NULL, *pm = d ? strstr(d, "\"pm\":[") : NULL, *rn = d ? strstr(d, "\"ran\":[") : NULL;
            char what[300];
            int good = entry_has(hv, "\"n\":\"kstuff.elf\"", K[k].rv) && entry_has(pm, "\"n\":\"kstuff\"", K[k].rv) &&
                       entry_has(rn, "\"n\":\"kstuff\"", K[k].rv);
            if (K[k].nv[0]) good = good && entry_has(hv, "\"n\":\"kstuff.elf\"", K[k].nv) &&
                                   entry_has(pm, "\"n\":\"kstuff\"", K[k].nv) && entry_has(rn, "\"n\":\"kstuff\"", K[k].nv);
            else good = good && !entry_has(hv, "\"n\":\"kstuff.elf\"", "\"nv\"") && !entry_has(pm, "\"n\":\"kstuff\"", "\"nv\"") &&
                        !entry_has(rn, "\"n\":\"kstuff\"", "\"nv\"");
            snprintf(what, sizeof(what), "nv: %s - rv %s in the have, pm and ran rows",
                     k == 0 ? "Kstuff-NG in kstuff's place: its version is in nv" : k == 1 ? "kstuff-lite, the project 3.99.5 knows there: named as ever"
                            : "a copy nobody can prove is kstuff-lite: its name is in nv as well", k == 1 ? "says it, and no nv" : "is empty");
            ok(good, what);
            dump(K[k].doc, d);
            free(d);
        }
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); rmtree(p);
        unlink(pb); proc_clear(); pm_flush();
    }

    /* ================= E7.8: an installer may be bigger ================= */
    {
        char inc[900], src[900];
        snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
        snprintf(src, sizeof(src), "%s/big-wk.elf", inc);
        ok(mk_big(src, HEX_WK_A, 65LL << 20), "(a 65 MiB installer, made sparse)");
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=wkinst.elf", src);
        r = route(pl_route_place, rq);
        slot_path("wkinst", "wkinst.elf", q, sizeof(q));
        ok(has(r, "\"ok\":true") && fsz7(q) == (65L << 20),
           "E7.8: an installer (PAYLOAD_INSTALLERS) is placed past 64 MiB - hashed whole, staged whole");
        snprintf(src, sizeof(src), "%s/big-x.elf", inc);
        mk_big(src, HEX_P_X_UNK, 65LL << 20);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=bigthing.elf", src);
        r = route(pl_route_place, rq);
        ok(!strcmp(g_status, "413 Payload Too Large") && has(r, "too_big"), "E7.8: ...any other payload is refused over 64 MiB");
        snprintf(src, sizeof(src), "%s/huge-wk.elf", inc);
        mk_big(src, HEX_WK_A, (160LL << 20) + 1);
        snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=wkinst.elf", src);
        r = route(pl_route_place, rq);
        ok(!strcmp(g_status, "413 Payload Too Large"), "E7.8: ...and nothing over 160 MiB, an installer neither");
        unlink(src);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local/wkinst", ROOTDIR); rmtree(p);
        snprintf(p, sizeof(p), "%s/wkinst.elf", PB_DIR); unlink(p);
    }

    /* ================= E7.9: a version file's first line ================= */
    {
        snprintf(p, sizeof(p), "%s/data/wkinst", ROOTDIR); mkdirs(p);
        snprintf(p, sizeof(p), "%s/data/wkinst/version.txt", ROOTDIR); put(p, "  0.8.4 \r\nbuilt yesterday\n");
        char *d = pl_payloads_reply("/api/payloads");
        ok(d && has(d, "\"vfile\":[{\"n\":\"wkinst\",\"v\":\"0.8.4\"}]"),
           "E7.9: state.vfile carries each version file's first line (trimmed) - a missing one is left out");
        free(d);
        /* A LINE WHOLE OR NOT AT ALL, and never a wait on the accept loop */
        static const char LONG100[] = "0.8.4-this-line-is-much-longer-than-sixty-four-bytes-and-is-not-a-version-at-all-"
                                      "no-it-is-not\n";
        static const char EOF64[] = "1.2.3-exactly-sixty-four-bytes-ending-the-file-with-no-line-brea";
        snprintf(p, sizeof(p), "%s/data/longv", ROOTDIR); mkdirs(p);
        snprintf(p, sizeof(p), "%s/data/longv/version.txt", ROOTDIR); put(p, LONG100);
        snprintf(p, sizeof(p), "%s/data/eofv", ROOTDIR); mkdirs(p);
        snprintf(p, sizeof(p), "%s/data/eofv/version.txt", ROOTDIR); put(p, EOF64);
        snprintf(p, sizeof(p), "%s/data/binv", ROOTDIR); mkdirs(p);
        snprintf(p, sizeof(p), "%s/data/binv/version.txt", ROOTDIR); put(p, "2.0\001\002garbage\n");
        snprintf(g_vfile_fifo, sizeof(g_vfile_fifo), "/tmp/pms-vfile-fifo-%d", (int)getpid());
        snprintf(p, sizeof(p), "%s", g_vfile_fifo);
        unlink(p);
        int fifo_ok = mkfifo(p, 0644) == 0;
        if (fifo_ok) {                                   /* a writer that comes only once the reply is made */
            pthread_t ft; pthread_create(&ft, NULL, fifo_writer, strdup(p)); pthread_detach(ft);
        }
        d = pl_payloads_reply("/api/payloads");
        int waited = g_fifo_waited;
        g_fifo_go = 1;
        char want64[120];
        snprintf(want64, sizeof(want64), "{\"n\":\"eofv\",\"v\":\"%s\"}", EOF64);
        ok(sizeof(EOF64) - 1 == 64 && d && !has(d, "\"n\":\"longv\"") && !has(d, "this-line-is-much-longer") &&
           has(d, want64) && !has(d, "\"n\":\"binv\""),
           "E7.9 (L3): a first line longer than 64 bytes is no version (never a cut one), a 64-byte file with no line "
           "break is, and a line holding a control byte is not");
        ok(fifo_ok && d && !has(d, "\"n\":\"fifov\"") && !has(d, "6.6.6") && !waited,
           "E7.9 (L3): a FIFO at a version file's path is never opened to wait on - only a regular file is read, and "
           "the reply did not wait for its writer");
        free(d);
        unlink(p);
    }

    /* ================= B3 (F6): a download into a watch folder is judged before its rename ================= */
#define IMG_WHAT "This file is not a .ffpfsc image, so it was not put where the mounter would try it."
#define IMG_DO   "It may be incomplete or have the wrong ending - copy or make it again."
    {
        char dest[900], to[900], srcf[900], partf[920];
        snprintf(dest, sizeof(dest), "%s/mnt/ext1/homebrew", ROOTDIR); mkdirs(dest);
        snprintf(to, sizeof(to), "%s/G.ffpfsc", dest); put(to, "THE COPY THAT WAS THERE");
        snprintf(srcf, sizeof(srcf), "%s/src-img.bin", ROOTDIR); put(srcf, "not an image at all");
        snprintf(partf, sizeof(partf), "%s.part", to);
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 72; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1;
        snprintf(g_job.url, sizeof(g_job.url), "file:%s", srcf);
        snprintf(g_job.path, sizeof(g_job.path), "%s.part", to);
        snprintf(g_job.final, sizeof(g_job.final), "%s", to);
        snprintf(g_job.purpose, sizeof(g_job.purpose), "backup");
        snprintf(g_job.name, sizeof(g_job.name), "G.ffpfsc");
        snprintf(g_job.item, sizeof(g_job.item), "g");          /* (a job with no item records no steps) */
        pthread_mutex_unlock(&g_job_mtx);
        g_img_refuse = 1; g_img_asked = 0;
        dl_worker(NULL);
        char tb[64]; readf(to, tb, sizeof(tb));
        /* # REWRITTEN 4.0.0: a refused DOWNLOAD is removed, not moved into the quarantine folder - it is a copy of
           a file its source still has, and each Retry left another whole one there. (An upload's part is still
           moved aside: tools/test_fs_write_c.py.) */
        ok(g_img_asked == 1 && !strcmp(g_img_to, to) && !strcmp(g_img_part, partf) && g_job.state == JOB_ERROR &&
           !strcmp(g_job.msg, IMG_WHAT " " IMG_DO) && g_job.nsteps == 1 && !strcmp(g_job.steps[0].msg, IMG_WHAT) &&
           !strcmp(g_job.why, "image_bad_magic") && !strcmp(tb, "THE COPY THAT WAS THERE") && !exists(partf) &&
           has(g_log, "its part was removed"),
           "B3 (F6): the fetch job asks the image check BEFORE the rename - refused: the .part removed, the "
           "file already at the name untouched, the job says why and what to do (its step, which holds 120 bytes, "
           "what happened)");
        g_img_refuse = 0; g_img_asked = 0;
        pthread_mutex_lock(&g_job_mtx);
        g_job.state = JOB_DOWNLOAD; g_job.ended = 0; g_job.nsteps = 0; g_job.msg[0] = 0; g_job.why[0] = 0;
        pthread_mutex_unlock(&g_job_mtx);
        dl_worker(NULL);
        readf(to, tb, sizeof(tb));
        ok(g_img_asked == 1 && g_job.state == JOB_DONE && !strcmp(tb, "not an image at all"),
           "B3 (F6): ...and one the check passes is renamed into place as before");
    }

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

# The real Payload Manager 0.6.5 (from the research download; never committed) and its own source, when
# they are on this machine - the marker reader is held to Payload Manager's own over them. Found by
# PMS_PLDMGR_REAL_065 / PMS_PLDMGR_SRC, else in internal/refs; said loudly when absent.
def real_pm065():
    p = os.environ.get("PMS_PLDMGR_REAL_065") or os.path.join(ROOT, "internal", "refs", "pldmgr_v0.6.5.elf")
    return p if p and os.path.isfile(p) else None


def pm_source_dir():
    p = os.environ.get("PMS_PLDMGR_SRC") or os.path.join(ROOT, "internal", "refs", "pldmgr_src")
    return p if p and os.path.isfile(os.path.join(p, "src_repository.c")) else None


# PROGRAM 8: the marker reader beside Payload Manager's own (repository_self_update_version_fd, lifted
# from its source when present), over a corpus of edge cases and the real 0.6.5 binary when present.
PROGRAM8 = r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <stdint.h>
#include <errno.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>
#define PLDMGR_SELF_MAX (512LL << 20)
#define PLDMGR_PAYLOAD_DOWNLOAD_LIMIT ((size_t)512 * 1024 * 1024)
@@OURS@@
@@THEIRS@@
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }
static void put_bytes(const char *p, const char *b, size_t n) { FILE *f = fopen(p, "wb"); fwrite(b, 1, n, f); fclose(f); }
int main(void) {
    static struct { const char *what; size_t n; const char *b; const char *want; } C[] = {
        { "a plain marker", 0, "\x7f" "ELF....PLDMGR_VER:0.6.5\0tail", "0.6.5" },
        { "no NUL within 64 bytes", 0, "\x7f" "ELF....PLDMGR_VER:0.6.5aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "" },
        { "a v before the digits", 0, "\x7f" "ELF....PLDMGR_VER:v0.6.5\0", "" },
        { "two parts", 0, "\x7f" "ELF....PLDMGR_VER:0.6\0", "" },
        { "a beta", 0, "\x7f" "ELF....PLDMGR_VER:0.6.5-beta\0", "" },
        { "ten digits", 0, "\x7f" "ELF....PLDMGR_VER:0.6.1234567890\0", "" },
        { "the first good one after a bad one", 35, "\x7f" "ELF.PLDMGR_VER:x\0PLDMGR_VER:1.2.3\0", "1.2.3" },
        { "not an ELF", 0, "PK\x03\x04PLDMGR_VER:0.6.5\0", "" },
    };
    char p[300];
    snprintf(p, sizeof(p), "/tmp/pms-pm8-%d.bin", (int)getpid());
    for (size_t i = 0; i < sizeof(C) / sizeof(C[0]); i++) {
        size_t n = C[i].n ? C[i].n : strlen(C[i].b) + 1 + (strstr(C[i].b, "tail") ? 5 : 0);
        put_bytes(p, C[i].b, n);
        char a[64], b[64] = {0}, what[200];
        int ra = pldmgr_marker_version(p, a, sizeof(a));
        snprintf(what, sizeof(what), "the marker reader: %s -> %s", C[i].what, C[i].want[0] ? C[i].want : "none");
        ok((ra == 0 ? a : "")[0] == C[i].want[0] && !strcmp(ra == 0 ? a : "", C[i].want), what);
#ifdef HAVE_THEIRS
        int fd = open(p, O_RDONLY);
        int rb = repository_self_update_version_fd(fd, b, sizeof(b));
        close(fd);
        snprintf(what, sizeof(what), "...and Payload Manager's own reader agrees: %s", C[i].what);
        ok(!strcmp(ra == 0 ? a : "", rb == 0 ? b : ""), what);
#else
        (void)b;
#endif
    }
    /* a marker across the 8 KiB piece boundary */
    {
        static char big[20000];
        memset(big, 'x', sizeof(big)); memcpy(big, "\x7f" "ELF", 4);
        memcpy(big + 8190, "PLDMGR_VER:3.4.5", 16); big[8190 + 16] = 0;
        put_bytes(p, big, sizeof(big));
        char a[64];
        ok(pldmgr_marker_version(p, a, sizeof(a)) == 0 && !strcmp(a, "3.4.5"),
           "the marker reader: a marker across the 8 KiB piece boundary is found");
#ifdef HAVE_THEIRS
        char b[64]; int fd = open(p, O_RDONLY);
        ok(repository_self_update_version_fd(fd, b, sizeof(b)) == 0 && !strcmp(a, b), "...as Payload Manager finds it");
        close(fd);
#endif
    }
    unlink(p);
#ifdef REAL_PM065
    {
        char a[64];
        ok(pldmgr_marker_version(REAL_PM065, a, sizeof(a)) == 0 && !strcmp(a, "0.6.5"),
           "the marker reader names the real Payload Manager 0.6.5 binary 0.6.5");
#ifdef HAVE_THEIRS
        char b[64]; int fd = open(REAL_PM065, O_RDONLY);
        ok(repository_self_update_version_fd(fd, b, sizeof(b)) == 0 && !strcmp(a, b),
           "...exactly as Payload Manager's own reader does");
        close(fd);
#endif
    }
#endif
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


def program8(lines):
    ours = []
    for fn in ("pldmgr_ver_strict", "pldmgr_marker_version"):
        t = defn(lines, fn)
        if t is None:
            return None, None, "%s not found in server.c" % fn
        ours.append(t)
    theirs, extra = "", ""
    src = pm_source_dir()
    if src:
        rl = io.open(os.path.join(src, "src_repository.c"), encoding="utf-8", errors="replace").read().split("\n")
        a, b = defn(rl, "self_version_valid"), defn(rl, "repository_self_update_version_fd")
        if a and b:
            theirs = "#define HAVE_THEIRS 1\n" + a + "\n" + b
    real = real_pm065()
    if real:
        extra = "-DREAL_PM065='\"%s\"'" % wsl_path(real)
    return PROGRAM8.replace("@@OURS@@", "\n".join(ours)).replace("@@THEIRS@@", theirs), extra, \
        ("theirs" if theirs else "no-source") + "+" + ("real" if real else "no-real")


# ================================ program 3: the PC first (E7) ===================================

# A console without the hook: pms_companion_first and no pms_companion_failed (one shared minute).
# Both consoles define the hook now; this is what the shared worker does for one that does not.
PRELUDE3_PC = r'''
#define PMS_HAVE_COMPANION_FIRST 1
#define PMS_COMPANION_PLATFORM "PS5"
static char g_pc_base[96];
static int pms_companion_first(char *url, size_t usz) {
    snprintf(url, usz, "%s", g_pc_base);
    return g_pc_base[0] != 0;
}
'''

# The PC and GitHub, played here, for both shapes.
PRELUDE3_NET = r'''
/* the PC and GitHub, played here: what each answers, and how often each was asked */
static const char *g_pc_doc = "";
static int g_pc_status = 200, g_pc_asks, g_gh_asks, g_pc_timeout;
static char g_pc_last[900];
static char g_gh_doc[4096];
/* a PC that is switched off, by the address it was asked at: "http://<ip>:<port>/" */
static char g_pc_dead[2][96];
/* 4.0.0: the last address GitHub was asked, what a list of TEN answers (a "stable:" key - "" for
   the usual document), and pkg-zone's catalogue */
static char g_gh_last[400], g_gh_stable_doc[4096];
static const char *g_pz_doc = "";
/* ...and what /releases/latest answers: a status of its own, and the ONE release object it carries */
static int g_gh_latest_status;
static char g_gh_latest_doc[2048];
/* ...and (4.0.4) a list of TEN larger than the console reads, when a case has one (PS5Upload's ten: 674,357 bytes) */
static const char *g_gh_stable_big;
/* ...a plain key's list of three, and a project's tags, when a case has its own ("" for the usual document) */
static const char *g_gh_plain_doc = "", *g_gh_tags_doc = "";
static int https_get_text_to(const char *url, char *out, size_t outsz, long long *got,
                             char *err, size_t errsz, int timeout_s) {
    const char *doc = "";
    int st = -1;
    if (err && errsz) err[0] = 0;
    if (!strcmp(url, "https://pkg-zone.com/api/v1/catalog") && g_pz_doc[0]) {
        doc = g_pz_doc;
        st = 200;
    } else if (!strncmp(url, "http://", 7)) {
        g_pc_asks++;
        g_pc_timeout = timeout_s;
        snprintf(g_pc_last, sizeof(g_pc_last), "%s", url);
        st = g_pc_status;
        for (int d = 0; d < 2; d++)
            if (g_pc_dead[d][0] && !strncmp(url, g_pc_dead[d], strlen(g_pc_dead[d]))) st = -1;
        doc = st < 0 ? "" : g_pc_doc;
    } else if (!strncmp(url, "https://api.github.com/repos/", 29) && strstr(url, "/releases/latest") && g_gh_latest_status) {
        g_gh_asks++;
        snprintf(g_gh_last, sizeof(g_gh_last), "%s", url);
        st = g_gh_latest_status;
        doc = st == 200 ? g_gh_latest_doc : "{\"message\": \"Not Found\"}";
    } else if (!strncmp(url, "https://api.github.com/repos/", 29) && strstr(url, "per_page=10") &&
               (g_gh_stable_doc[0] || g_gh_stable_big)) {
        g_gh_asks++;
        snprintf(g_gh_last, sizeof(g_gh_last), "%s", url);
        doc = g_gh_stable_big ? g_gh_stable_big : g_gh_stable_doc;
        st = 200;
    } else if (!strncmp(url, "https://api.github.com/repos/", 29) && g_gh_plain_doc[0] &&
               (strstr(url, "/tags?") || strstr(url, "/releases?per_page=3"))) {
        g_gh_asks++;
        snprintf(g_gh_last, sizeof(g_gh_last), "%s", url);
        doc = strstr(url, "/tags?") ? g_gh_tags_doc : g_gh_plain_doc;
        st = 200;
    } else if (!strncmp(url, "https://api.github.com/repos/", 29)) {
        g_gh_asks++;
        snprintf(g_gh_last, sizeof(g_gh_last), "%s", url);
        char repo[200]; const char *a = url + 29, *b = strstr(a, "/releases");
        snprintf(repo, sizeof(repo), "%.*s", b ? (int)(b - a) : 0, a);
        snprintf(g_gh_doc, sizeof(g_gh_doc),
                 "[{\"tag_name\": \"gh-1.0\", \"html_url\": \"https://github.com/%s/releases/tag/gh-1.0\", "
                 "\"published_at\": \"2026-10-01T00:00:00Z\", \"draft\": false, \"prerelease\": false, "
                 "\"assets\": [{\"url\": \"https://api.github.com/repos/%s/releases/assets/9\", \"name\": \"x.zip\", "
                 "\"size\": 55, \"digest\": \"\", \"browser_download_url\": \"https://github.com/%s/releases/download/gh-1.0/x.zip\"}], "
                 "\"body\": null}]", repo, repo, repo);
        doc = g_gh_doc;
        st = 200;
    }
    size_t n = strlen(doc);
    if (out && outsz) { size_t c = n < outsz ? n : outsz - 1; memcpy(out, doc, c); out[c] = 0; }
    if (got) *got = (long long)n;
    return st;
}
'''

PRELUDE3 = PRELUDE3_PC + PRELUDE3_NET

DRIVER3 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }

/* one repo through the worker, as up_enqueue would hand it over */
static upstream_t ask(const char *repo) {
    pthread_mutex_lock(&g_up_lock);
    snprintf(g_up_q[0], sizeof(g_up_q[0]), "%s", repo);
    g_up_qn = 1;
    g_up_busy = 1;
    pthread_mutex_unlock(&g_up_lock);
    upstream_worker(NULL);
    upstream_t r;
    memset(&r, 0, sizeof(r));
    pthread_mutex_lock(&g_up_lock);
    upstream_t *e = up_find(repo);
    if (e) r = *e;
    pthread_mutex_unlock(&g_up_lock);
    return r;
}

int main(void) {
    long long now;
    upstream_t r;
    snprintf(g_pc_base, sizeof(g_pc_base), "http://10.0.0.5:8710");

    /* a PC's whole answer: one file by its api_url, its digest in lower case, its age kept */
    g_pc_doc = "{\"ok\": true, \"tag\": \"1.7beta7\", \"assets\": ["
               "{\"name\": \"shadowmountplus.elf\", \"size\": 2517224, \"digest\": \"sha256:"
               "EC87AD20EC87AD20EC87AD20EC87AD20EC87AD20EC87AD20EC87AD20EC87AD20\", "
               "\"url\": \"https://github.com/drakmor/ShadowMountPlus/releases/download/1.7beta7/shadowmountplus.elf\", "
               "\"api_url\": \"https://api.github.com/repos/drakmor/ShadowMountPlus/releases/assets/123\"}, "
               "{\"name\": \"SHA256SUMS.txt\", \"size\": 100, \"digest\": \"\", \"url\": \"https://github.com/x/y/z.txt\"}], "
               "\"published\": \"2026-10-20T10:00:00Z\", \"prerelease\": true, \"stable_tag\": \"1.7beta6-fix2\", "
               "\"tags_only\": false, \"lane\": \"release\", \"age_s\": 600, \"via\": \"pc\", "
               "\"older\": [{\"tag\": \"1.7beta6\", \"assets\": [{\"name\": \"old.elf\", \"size\": 1, \"digest\": \"\", \"url\": \"https://github.com/o\"}]}]}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("drakmor/ShadowMountPlus");
    now = (long long)time(NULL);
    ok(g_pc_asks == 1 && g_gh_asks == 0 && r.via_pc && !strcmp(r.tag, "1.7beta7"),
       "a PC's whole, young answer is taken - GitHub is not asked");
    ok(g_pc_timeout == 3 && strstr(g_pc_last, "/api/payloads/release?key=drakmor%2FShadowMountPlus&platform=PS5"),
       "...asked with a 3 s limit, the key percent-encoded");
    ok(r.na == 1 && !strcmp(r.a[0].name, "shadowmountplus.elf") &&
       !strcmp(r.a[0].url, "https://api.github.com/repos/drakmor/ShadowMountPlus/releases/assets/123") &&
       !strcmp(r.a[0].digest, "ec87ad20ec87ad20ec87ad20ec87ad20ec87ad20ec87ad20ec87ad20ec87ad20") &&
       r.a[0].size == 2517224, "...its file by the api_url this console can fetch, the digest in lower case, a checksum file left out");
    ok(r.prerelease && !strcmp(r.stable_tag, "1.7beta6-fix2") && !strcmp(r.published, "2026-10-20") &&
       !strcmp(r.page, "https://github.com/drakmor/ShadowMountPlus/releases/tag/1.7beta7") && !r.error[0],
       "...with its pre-release flag, stable tag, date and the project's page");
    ok(now - r.at >= 599 && now - r.at <= 603, "...and as old as the PC's own read, not new");

    /* GitHub's browser links only: nothing this console can fetch - GitHub as before */
    g_pc_doc = "{\"ok\": true, \"tag\": \"v1.5.4\", \"assets\": [{\"name\": \"psbox.zip\", \"size\": 5, \"digest\": \"\", "
               "\"url\": \"https://github.com/o/psbox/releases/download/v1.5.4/psbox.zip\"}], \"published\": \"\", "
               "\"prerelease\": false, \"stable_tag\": \"\", \"tags_only\": false, \"lane\": \"release\", \"age_s\": 10, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/psbox");
    ok(g_pc_asks == 1 && g_gh_asks == 1 && !r.via_pc && !strcmp(r.tag, "gh-1.0") &&
       !strcmp(r.a[0].url, "https://api.github.com/repos/o/psbox/releases/assets/9"),
       "an answer whose file is only on github.com (unreachable here) is left - GitHub is asked, as before");

    /* too old to keep: six hours less five minutes, and an hour for a tags-only one */
    g_pc_doc = "{\"ok\": true, \"tag\": \"v2\", \"assets\": [], \"tags_only\": false, \"age_s\": 21400, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/old");
    ok(g_gh_asks == 1 && !r.via_pc, "an answer that would expire on arrival is not taken");
    g_pc_doc = "{\"ok\": true, \"tag\": \"v01.19\", \"assets\": [], \"tags_only\": true, \"age_s\": 3400, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/tags-old");
    ok(g_gh_asks == 1 && !r.via_pc, "...nor a tags-only one past its hour");
    /* "age_s": 21400, as far as it came */
    g_pc_doc = "{\"ok\": true, \"tag\": \"v2\", \"assets\": [], \"prerelease\": false, \"tags_only\": false, \"age_s\": 21";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/pc-cut");
    ok(g_pc_asks == 1 && g_gh_asks == 1 && !r.via_pc, "...nor a PC's answer that ends early, whatever it says of its age");
    g_pc_doc = "{\"ok\": true, \"tag\": \"stable-v02.07\", \"assets\": [], \"published\": \"\", \"prerelease\": false, "
               "\"stable_tag\": \"\", \"tags_only\": true, \"lane\": \"tags\", \"age_s\": 120, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/crema");
    now = (long long)time(NULL);
    ok(g_gh_asks == 0 && r.via_pc && r.tags_only && !strcmp(r.tag, "stable-v02.07") && r.na == 0 &&
       now - r.at >= (UP_TTL_S - 3600) + 119 && now - r.at <= (UP_TTL_S - 3600) + 123,
       "a young tags-only answer is taken, kept for the rest of its hour");

    /* ok:false, an old PC's 404: GitHub */
    g_pc_doc = "{\"ok\": false, \"cached\": false}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/notcached");
    ok(g_pc_asks == 1 && g_gh_asks == 1 && !r.via_pc, "a PC that has not read it (ok:false): GitHub");
    g_pc_status = 404; g_pc_doc = "<html>not found</html>";
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/oldpc");
    ok(g_pc_asks == 1 && g_gh_asks == 1 && !r.via_pc, "a 3.99.4 PC's 404: GitHub");

    /* a direct source: the page is its index, its file on a host this console reaches */
    g_pc_status = 200;
    g_pc_doc = "{\"ok\": true, \"tag\": \"2.1.6\", \"assets\": [{\"name\": \"PS5_ITEM00001_v2.1.6.pkg\", \"size\": 0, "
               "\"digest\": \"\", \"url\": \"https://pkg-zone.com/download/ps5/ITEM00001/2.1.6\"}], \"tags_only\": false, "
               "\"lane\": \"direct\", \"age_s\": 30, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("direct:https://pkg-zone.com/details/ITEM00001|/download/ps5/ITEM00001/");
    ok(r.via_pc && !strcmp(r.page, "https://pkg-zone.com/details/ITEM00001") && r.na == 1 &&
       strstr(g_pc_last, "key=direct%3Ahttps%3A%2F%2Fpkg-zone.com%2Fdetails%2FITEM00001%7C%2Fdownload%2Fps5%2FITEM00001%2F&"),
       "a direct source's answer is taken whole, its page the index - the key sent percent-encoded whole");

    /* 4.0.0 (E1 stable_only): a PC's answer to a "stable:" key - a stable release is taken, its page the
       project's own; a pre-release is not (that PC did not read what the key asks for), and GitHub is asked */
    g_pc_doc = "{\"ok\": true, \"tag\": \"v3.2.2\", \"assets\": [{\"name\": \"bz.elf\", \"size\": 4, \"digest\": \"\", "
               "\"url\": \"https://github.com/o/pcbz/x\", \"api_url\": \"https://api.github.com/repos/o/pcbz/releases/assets/5\"}], "
               "\"prerelease\": false, \"tags_only\": false, \"age_s\": 30, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("stable:o/pcbz");
    ok(r.via_pc && g_gh_asks == 0 && !strcmp(r.tag, "v3.2.2") && !strcmp(r.page, "https://github.com/o/pcbz/releases/tag/v3.2.2"),
       "stable_only: a PC's stable answer to a stable: key is taken - its page the project's own, not the key's");
    g_pc_doc = "{\"ok\": true, \"tag\": \"v3.4.2\", \"assets\": [{\"name\": \"bz.elf\", \"size\": 4, \"digest\": \"\", "
               "\"url\": \"https://github.com/o/pcbz2/x\", \"api_url\": \"https://api.github.com/repos/o/pcbz2/releases/assets/6\"}], "
               "\"prerelease\": true, \"tags_only\": false, \"age_s\": 30, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("stable:o/pcbz2");
    ok(!r.via_pc && g_pc_asks == 1 && g_gh_asks == 1 && strcmp(r.tag, "v3.4.2"),
       "stable_only: ...a PC's PRE-release for a stable: key is not taken - GitHub is asked");
    g_pc_doc = "{\"ok\": true, \"tag\": \"v9.9\", \"assets\": [], \"prerelease\": false, \"tags_only\": true, \"age_s\": 30, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("stable:o/pctag");
    ok(!r.via_pc && g_pc_asks == 1 && g_gh_asks == 1 && strcmp(r.tag, "v9.9") && !r.tags_only,
       "stable_only: ...nor is a PC's bare TAG (tags_only) - it says nothing about being stable, and GitHub is asked");

    /* a forced check: GitHub, not a cache */
    pthread_mutex_lock(&g_up_lock);
    { upstream_t *e = up_find("drakmor/ShadowMountPlus"); if (e) e->at = 0; }
    pthread_mutex_unlock(&g_up_lock);
    g_pc_doc = "{\"ok\": true, \"tag\": \"1.7beta7\", \"assets\": [], \"tags_only\": false, \"age_s\": 5, \"older\": []}";
    g_pc_asks = g_gh_asks = 0;
    r = ask("drakmor/ShadowMountPlus");
    ok(g_pc_asks == 0 && g_gh_asks == 1 && !r.via_pc, "a forced check asks GitHub, not the PC's cache");

    /* no PC at all */
    g_pc_base[0] = 0;
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/nopc");
    ok(g_pc_asks == 0 && g_gh_asks == 1, "with no PC registered: GitHub, as before");

    /* a PC that does not answer: GitHub, and that PC is not asked again for a minute */
    snprintf(g_pc_base, sizeof(g_pc_base), "http://10.0.0.6:8710");
    g_pc_status = -1;
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/off1");
    upstream_t r2 = ask("o/off2");
    ok(g_pc_asks == 1 && g_gh_asks == 2 && !r.via_pc && !r2.via_pc,
       "a PC that does not answer costs one ask, then is left alone for a minute - GitHub meanwhile");

    /* ---- 4.0.0 (E1 stable_only): a "stable:" key - the project's newest ten, its newest stable release ---- */
    snprintf(g_gh_stable_doc, sizeof(g_gh_stable_doc),
             "[{\"tag_name\": \"v3.4.2\", \"html_url\": \"https://github.com/o/bz/releases/tag/v3.4.2\", \"draft\": false, "
             "\"prerelease\": true, \"published_at\": \"2026-12-01T10:00:00Z\", \"assets\": [{\"url\": "
             "\"https://api.github.com/repos/o/bz/releases/assets/42\", \"name\": \"bazzite-bootc-loader-v3.4.2.elf\", "
             "\"size\": 402920, \"digest\": \"\", \"browser_download_url\": \"https://github.com/o/bz/x\"}], \"body\": null}, "
             "{\"tag_name\": \"v3.2.2\", \"html_url\": \"https://github.com/o/bz/releases/tag/v3.2.2\", \"draft\": false, "
             "\"prerelease\": false, \"published_at\": \"2026-11-29T12:00:00Z\", \"assets\": [{\"url\": "
             "\"https://api.github.com/repos/o/bz/releases/assets/22\", \"name\": \"bazzite-bootc-loader-v3.2.2.elf\", "
             "\"size\": 404320, \"digest\": \"\", \"browser_download_url\": \"https://github.com/o/bz/y\"}], "
             "\"body\": \"image at https://github.com/o/bz/raw/releases/bz-v3.2.2.img.7z\"}]");
    g_gh_asks = 0;
    r = ask("stable:o/bz");
    ok(g_gh_asks == 1 && strstr(g_gh_last, "/repos/o/bz/releases?per_page=10") && !strcmp(r.tag, "v3.2.2") &&
       !r.prerelease && r.na == 1 && !strcmp(r.a[0].name, "bazzite-bootc-loader-v3.2.2.elf") &&
       !strcmp(r.page, "https://github.com/o/bz/releases/tag/v3.2.2") && !r.error[0],
       "stable_only: a stable: key reads the project's newest ten and answers its newest STABLE release, that release's files");
    ok(r.nl == 1 && strstr(r.l[0].url, "https://raw.githubusercontent.com/o/bz/releases/"),
       "stable_only: ...its notes' links read as the project's own, not the key's");
    r = ask("o/bz-plain");
    ok(strstr(g_gh_last, "/repos/o/bz-plain/releases?per_page=3") != NULL, "stable_only: ...and a plain key still reads three");
    snprintf(g_gh_stable_doc, sizeof(g_gh_stable_doc),
             "[{\"tag_name\": \"b9\", \"draft\": false, \"prerelease\": true, \"published_at\": \"2026-12-01T00:00:00Z\", "
             "\"assets\": [], \"body\": null}]");
    /* # REWRITTEN 4.0.0: "no stable release" is said only when the project itself has none (a 404 from
       /releases/latest) - ten newer pre-releases said it too, about a project whose page marks one Latest */
    g_gh_latest_status = 404;
    g_gh_asks = 0;
    r = ask("stable:o/allpre");
    ok(!strcmp(r.error, "no stable release") && g_gh_asks == 2 && strstr(g_gh_last, "/repos/o/allpre/releases/latest") &&
       !r.tags_only && !r.tag[0],
       "stable_only: no stable release among the ten, and none the project marks Latest (404) - said, and its tags are not read as one");
    g_gh_latest_status = 403;
    r = ask("stable:o/limited");
    ok(!strcmp(r.error, "rate-limited") && !r.tag[0],
       "stable_only: ...a second question GitHub would not answer is that, never \"no stable release\"");
    g_gh_latest_status = 200;
    snprintf(g_gh_latest_doc, sizeof(g_gh_latest_doc),
             "{\"tag_name\": \"v1.3.1\", \"html_url\": \"https://github.com/o/pre10/releases/tag/v1.3.1\", \"draft\": false, "
             "\"prerelease\": false, \"published_at\": \"2026-11-02T00:00:00Z\", \"assets\": [{\"url\": "
             "\"https://api.github.com/repos/o/pre10/releases/assets/131\", \"name\": \"pswloader.elf\", \"size\": 4242, "
             "\"digest\": \"\", \"browser_download_url\": \"https://github.com/o/pre10/x\"}], \"body\": null}");
    g_gh_asks = 0;
    r = ask("stable:o/pre10");
    ok(g_gh_asks == 2 && strstr(g_gh_last, "/repos/o/pre10/releases/latest") && !strcmp(r.tag, "v1.3.1") && !r.prerelease &&
       !r.error[0] && r.na == 1 && !strcmp(r.a[0].name, "pswloader.elf") && r.a[0].size == 4242 &&
       !strcmp(r.page, "https://github.com/o/pre10/releases/tag/v1.3.1") && !strcmp(r.published, "2026-11-02"),
       "stable_only: pre-releases only among the ten - the project is asked once more, for the one it marks Latest, and that is the answer");
    /* 4.0.4: TEN LARGER THAN THIS CONSOLE READS (github_releases' -2). PS5Upload's ten were 674,357 bytes on 2026-12-30, 37 files
       and long notes in each release, and the console's own read failed on every period: the project is asked for the one
       release it marks Latest (66,892 bytes), as when the ten hold no stable one - and a plain key never is. */
    {
        size_t bn = (size_t)GH_BUF_BYTES + 4096;
        char *big = (char *)malloc(bn + 1);
        const char *head = "[{\"tag_name\": \"v14.0.17\", \"draft\": false, \"prerelease\": false, "
                           "\"published_at\": \"2026-12-29T10:00:00Z\", \"assets\": [], \"body\": \"";
        memset(big, 'x', bn);
        memcpy(big, head, strlen(head));
        big[bn] = 0;
        g_gh_stable_big = big;
        snprintf(g_gh_latest_doc, sizeof(g_gh_latest_doc),
                 "{\"tag_name\": \"v14.0.18\", \"html_url\": \"https://github.com/o/big10/releases/tag/v14.0.18\", "
                 "\"draft\": false, \"prerelease\": false, \"published_at\": \"2026-12-29T18:00:00Z\", \"assets\": "
                 "[{\"url\": \"https://api.github.com/repos/o/big10/releases/assets/1418\", \"name\": \"ps5upload-14.0.18.elf\", "
                 "\"size\": 12921400, \"digest\": \"\", \"browser_download_url\": \"https://github.com/o/big10/x\"}], "
                 "\"body\": null}");
        g_gh_latest_status = 200;
        g_gh_asks = 0;
        r = ask("stable:o/big10");
        ok(g_gh_asks == 2 && strstr(g_gh_last, "/repos/o/big10/releases/latest") && !strcmp(r.tag, "v14.0.18") &&
           !r.prerelease && !r.error[0] && r.na == 1 && !strcmp(r.a[0].name, "ps5upload-14.0.18.elf") &&
           r.a[0].size == 12921400 && !strcmp(r.page, "https://github.com/o/big10/releases/tag/v14.0.18"),
           "stable_only: ten larger than this console reads - the project is asked for the one it marks Latest, and that is the answer");
        g_gh_latest_status = 404;
        g_gh_asks = 0;
        r = ask("stable:o/big10none");
        ok(g_gh_asks == 2 && !strcmp(r.error, "no stable release") && !r.tag[0] && !r.tags_only,
           "stable_only: ...and none it marks Latest (404) is no stable release, not a page too large to read");
        g_gh_stable_big = NULL;
        g_gh_plain_doc = big;
        g_gh_asks = 0;
        r = ask("o/big3");
        ok(g_gh_asks == 1 && strstr(r.error, "larger than this console reads") && !r.tag[0],
           "stable_only: ...while a plain key whose list is larger than this console reads says so, and never asks for Latest");
        g_gh_plain_doc = "";
        g_gh_latest_status = 200;
        free(big);
    }
    g_gh_stable_doc[0] = 0;

    /* ---- a plain key: no releases at all, and a list that stopped coming (Latest would answer, were it asked) ---- */
    g_gh_plain_doc = "[]";
    g_gh_tags_doc = "[{\"name\": \"v1.2\"}, {\"name\": \"v1.10\"}]";
    g_gh_asks = 0;
    r = ask("o/tagged");
    ok(g_gh_asks == 2 && strstr(g_gh_last, "/repos/o/tagged/tags?per_page=30") && r.tags_only && !strcmp(r.tag, "v1.10") && !r.error[0],
       "a plain key whose project has no releases: two questions - its list, then its tags - and never one for Latest, which only a stable: key asks");
    g_gh_plain_doc = "[{\"tag_name\": \"1.7beta5\", \"draft\": false, \"prerelease\": false, \"published_at\": \"2026-10-10T16:12:16Z\", "
                     "\"assets\": [], \"body\": null}, {\"tag_name\": \"1.7beta5-fix1\", \"draft\": false, \"prerelease\": false, "
                     "\"published_at\": \"2026-10-10T18:36:33Z\", \"assets\": [";
    g_gh_asks = 0;
    r = ask("o/cut");
    now = (long long)time(NULL);
    ok(g_gh_asks == 1 && !r.tag[0] && !strcmp(r.error, https_fail_words("read")) &&
       now - r.at >= UP_TTL_S - 300 && now - r.at <= UP_TTL_S - 296,
       "a plain key's list ends early, after its first release: no release is its newest - the row says the connection dropped, for five minutes, not six hours");
    g_gh_plain_doc = g_gh_tags_doc = "";
    g_gh_latest_status = 0;

    /* ---- 4.0.0 (E7.5): pkg-zone's catalogue through the worker, and the size its download is held to ---- */
    g_pz_doc = PZ_CATALOG;
    r = ask("direct:https://pkg-zone.com/api/v1/catalog|/download/ps5/ITEM00001/");
    ok(!r.error[0] && !strcmp(r.tag, "1.14") && r.na == 1 && !strcmp(r.a[0].name, "PS5_ITEM00001_v1.14.pkg") &&
       !strcmp(r.a[0].url, "https://pkg-zone.com/download/ps5/ITEM00001/1.14") && r.a[0].size == 62849024 &&
       !strcmp(r.page, "https://pkg-zone.com/api/v1/catalog"),
       "pkg-zone: the worker answers the catalogue's version for this console, the file's name, its address and its size");
    ok(pms_dl_exact("https://pkg-zone.com/download/ps5/ITEM00001/1.14") == 62849024 &&
       pms_dl_exact("https://api.github.com/repos/o/bz/releases/assets/22") == 0 &&
       pms_dl_exact("https://pkg-zone.com/download/ps5/ITEM00001/2.1.6") == 0 && pms_dl_exact("") == 0,
       "pkg-zone: ...and a download of that address is held to that size (pms_dl_exact) - a GitHub asset's is not, nor a page's file");
    g_pz_doc = "";

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

FUNCS3 = ("ver_trim", "ver_cmp", "json_str_after_lim", "json_num_after", "json_obj_end", "json_own",
          "host_unreachable_here", "https_fail_words", "https_get_text", "json_whole", "https_get_json",
          "direct_version_newer", "direct_latest",
          "direct_key_split", "release_choose", "github_releases", "release_assets", "release_linked",
          "tag_number_part", "github_tags", "tags_newest", "up_find", "up_slot", "up_asset_pickable",
          "up_ask_pc", "upstream_worker",
          # 4.0.0 (E7.5): the size a direct source's catalogue listed, which the PS5's download is held to
          "pms_dl_exact")
PZ_FIXTURE = os.path.join(HERE, "fixtures", "pkgzone_catalog_c.json")


def c_literal(s):
    """Any text as one C string literal, split into lines of a sane length."""
    return "\n  ".join(json.dumps(s[i:i + 200]) for i in range(0, len(s), 200)) or '""'


def driver3():
    """DRIVER3 with pkg-zone's trimmed catalogue (tools/fixtures/pkgzone_catalog_c.json) in front of it."""
    return ("static const char *PZ_CATALOG =\n  %s;\n" % c_literal(io.open(PZ_FIXTURE, encoding="utf-8").read())
            + DRIVER3)
REGIONS3 = (
    ("#define GH_BUF_BYTES", "#define GH_BUF_BYTES"),
    ("/* One file attached to a release", "#define UP_ASSETS"),
    ("/* ---------------- what projects have released", "static pthread_mutex_t g_up_lock"),
)


def program3(lines):
    parts = []
    for first, last in REGIONS3:
        t3 = region(lines, first, last)
        if t3 is None:
            return None, "region %r not found in server.c" % first
        parts.append(t3)
    for fn in FUNCS3:
        t3 = defn(lines, fn)
        if t3 is None:
            return None, "%s not found in server.c" % fn
        parts.append(t3)
    return "\n\n".join(parts), ""


# ===================== program 3b: the PC first on the PS5's own PC table (E7) =====================

# The PS5 defines both switches (check_console_net pins them in server.c); here they are stated for
# the lifted functions, which the extractor takes without the #define lines between them.
PRELUDE3B = r'''
#define PMS_HAVE_COMPANION_FIRST 1
#define PMS_COMPANION_PLATFORM "PS5"
#define PMS_HAVE_COMPANION_FAILED 1
/* this console's own address, as pc_addr_ok asks for it - a test can move it */
static const char *g_self = "10.0.0.123";
static const char *lan_ip_str(void) { return g_self; }
/* what /api/register-pc and the Devices reply read beside the table */
static char g_pc_url[128];
static volatile int g_local_title_count = 7;
#define PORT 8710
#define SHOP_VERSION "3.99.5-test"
/* what /api/sources prints beside the PCs */
#define SMP_API_PORT 10101
#define HOMEBREW_DIR "/mnt/ext1/homebrew"
'''

REGIONS3B = (
    ("#define PC_MAX 8", "static pthread_mutex_t g_pcs_lock"),
    ("#define PC_STALE_MS", "#define PEER_MERGE_BUDGET_MS"),
)
# (4.0.4, Wi-Fi: pc_reach_word is what /api/network and /api/pcs say of whether this console gets through to a PC -
# tools/test_wifi_diag.py runs it)
FUNCS3B = ("now_ms_local", "pc_ver_cmp", "pc_ip_order", "pc_addr_ok", "pc_self_heard", "pc_table_fresh",
           "pms_companion_first", "pms_companion_failed", "pc_id_ok", "pc_adopt_ok", "pc_row_wait", "pc_reach_word",
           "pc_register", "pc_set_version",
           "pc_set_identity",
           "hexval", "qparam_raw", "qparam", "qparam_fit", "json_escape", "fd_local_ip",
           "pc_announce", "pc_network_json", "pc_pcs_json", "pc_companion_json", "pc_sources_json",
           "pc_fresh_count")

DRIVER3B = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }

static upstream_t ask(const char *repo) {
    pthread_mutex_lock(&g_up_lock);
    snprintf(g_up_q[0], sizeof(g_up_q[0]), "%s", repo);
    g_up_qn = 1;
    g_up_busy = 1;
    pthread_mutex_unlock(&g_up_lock);
    upstream_worker(NULL);
    upstream_t r;
    memset(&r, 0, sizeof(r));
    pthread_mutex_lock(&g_up_lock);
    upstream_t *e = up_find(repo);
    if (e) r = *e;
    pthread_mutex_unlock(&g_up_lock);
    return r;
}
static int peer(const char *ip, int port) {
    for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].port == port && !strcmp(g_pcs[i].ip, ip)) return i;
    return -1;
}
static int asked_at(const char *base) { return !strncmp(g_pc_last, base, strlen(base)); }
static int kept_n(void) { int n = 0; for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].ip[0]) n++; return n; }
static int log_count(const char *needle) {
    int n = 0;
    pthread_mutex_lock(&g_log_lock);
    for (const char *p = g_log; (p = strstr(p, needle)) != NULL; p += strlen(needle)) n++;
    pthread_mutex_unlock(&g_log_lock);
    return n;
}
/* one reply, written for the script to parse as JSON */
static void put_doc(const char *name, char *body) {
    char p[700];
    snprintf(p, sizeof(p), "%s/doc-pcs-%s.json", ROOTDIR, name);
    FILE *f = fopen(p, "wb");
    if (f) { fputs(body ? body : "the builder answered NULL", f); fclose(f); }
    free(body);
}
static void put_docs(const char *when) {
    char n[64];
    snprintf(n, sizeof(n), "%s-network", when);   put_doc(n, pc_network_json(PC_STALE_MS));
    snprintf(n, sizeof(n), "%s-pcs", when);       put_doc(n, pc_pcs_json(PC_STALE_MS));
    snprintf(n, sizeof(n), "%s-companion", when); put_doc(n, pc_companion_json(PC_STALE_MS));
    snprintf(n, sizeof(n), "%s-sources", when);   put_doc(n, pc_sources_json(PC_STALE_MS, 1, 0, 2121));
}

int main(void) {
    upstream_t r;
    pc_register("10.0.0.70", 8710, NULL); pc_set_version("10.0.0.70", 8710, "3.99.5");
    pc_register("10.0.0.5", 8710, NULL);  pc_set_version("10.0.0.5", 8710, "3.99.5");
    g_pc_status = 200;
    g_pc_doc = "{\"ok\": true, \"tag\": \"v9\", \"assets\": [], \"tags_only\": false, \"age_s\": 10, \"older\": []}";

    g_pc_asks = g_gh_asks = 0;
    r = ask("o/both");
    ok(g_pc_asks == 1 && g_gh_asks == 0 && r.via_pc && asked_at("http://10.0.0.5:8710/"),
       "two PCs of one version: the lower address is asked first, as /api/companion orders them");

    /* the best-ranked PC stops answering */
    snprintf(g_pc_dead[0], sizeof(g_pc_dead[0]), "http://10.0.0.5:8710/");
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/a1");
    ok(g_pc_asks == 1 && g_gh_asks == 1 && !r.via_pc && asked_at("http://10.0.0.5:8710/"),
       "the best-ranked PC does not answer: this project is asked of GitHub");
    int a = peer("10.0.0.5", 8710), b = peer("10.0.0.70", 8710);
    ok(a >= 0 && b >= 0 && g_pcs[a].up_fail_ms > 0 && g_pcs[b].up_fail_ms == 0 && g_pcs[a].fail_ms == 0,
       "...only that PC is marked, and not in the library's own back-off - its games stay listed");
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/a2");
    ok(g_pc_asks == 1 && g_gh_asks == 0 && r.via_pc && asked_at("http://10.0.0.70:8710/"),
       "...and the next project asks the next PC in line, not GitHub");

    /* it keeps announcing itself every 8 s: that does not end its minute */
    pc_register("10.0.0.5", 8710, NULL);
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/a3");
    ok(g_pc_asks == 1 && r.via_pc && asked_at("http://10.0.0.70:8710/"),
       "a PC that announces itself again still sits out its minute");

    /* its minute is over and it answers again: asked first again */
    g_pc_dead[0][0] = 0;
    g_pcs[a].up_fail_ms -= PC_FAIL_BACKOFF_MS + 1000;
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/a4");
    ok(g_pc_asks == 1 && r.via_pc && asked_at("http://10.0.0.5:8710/"),
       "after its minute the best-ranked PC is asked first again");

    /* every PC silent: one ask each, then GitHub alone */
    snprintf(g_pc_dead[0], sizeof(g_pc_dead[0]), "http://10.0.0.5:8710/");
    snprintf(g_pc_dead[1], sizeof(g_pc_dead[1]), "http://10.0.0.70:8710/");
    g_pc_asks = g_gh_asks = 0;
    ask("o/d1"); ask("o/d2");
    r = ask("o/d3");
    ok(g_pc_asks == 2 && g_gh_asks == 3 && !r.via_pc,
       "with every PC silent: one ask each, then GitHub alone until a minute is over");

    /* back on another port: another program, asked at once */
    pc_register("10.0.0.5", 8799, NULL);
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/moved");
    ok(g_pc_asks == 1 && r.via_pc && asked_at("http://10.0.0.5:8799/"),
       "a PC that comes back on another port is a new program, and is asked at once");

    /* a url it did not hand out marks nothing */
    long long before[PC_MAX];
    for (int i = 0; i < PC_MAX; i++) before[i] = g_pcs[i].up_fail_ms;
    pms_companion_failed(NULL); pms_companion_failed(""); pms_companion_failed("http://");
    pms_companion_failed("http://10.0.0.5"); pms_companion_failed("http://:8799");
    pms_companion_failed("http://10.0.0.9:8799"); pms_companion_failed("https://10.0.0.5:8799");
    pms_companion_failed("http://10.0.0.5:0");
    pms_companion_failed("http://10.0.0.5:8710");   /* its address, but the port it has left */
    int same = 1;
    for (int i = 0; i < PC_MAX; i++) if (g_pcs[i].up_fail_ms != before[i]) same = 0;
    ok(same, "a url that names no registered PC marks nothing");

    /* a full table: the least recently seen slot goes to a PC learned without a version */
    g_pc_dead[0][0] = g_pc_dead[1][0] = 0;
    char ipb[24];
    for (int i = 1; i <= 6; i++) {
        snprintf(ipb, sizeof(ipb), "10.0.1.%d", i);
        pc_register(ipb, 8710, NULL); pc_set_version(ipb, 8710, "3.99.5");
    }
    b = peer("10.0.0.70", 8710);
    pc_set_version("10.0.0.70", 8710, "9.9.9");
    snprintf(g_pcs[b].name, sizeof(g_pcs[b].name), "OLD-PC");
    g_pcs[b].last_ms -= 100000;                     /* the least recently seen */
    pc_register("10.0.2.1", 8710, NULL);                  /* from a federation document: no version */
    int nw = peer("10.0.2.1", 8710);
    ok(nw == b && !g_pcs[nw].ver[0] && !g_pcs[nw].name[0] && !g_pcs[nw].up_fail_ms && !g_pcs[nw].fail_ms,
       "a slot handed to another machine keeps nothing of the old PC's - no version, no name, no back-off");
    g_pc_asks = g_gh_asks = 0;
    r = ask("o/full");
    ok(g_pc_asks == 1 && r.via_pc && asked_at("http://10.0.0.5:8799/"),
       "...so a newcomer with no version is not ranked by the old PC's - the newest build at the lowest address is asked");

    /* WHAT IS KEPT AS A PC (3.99.5): another machine only, at four dotted numbers, on a port that is
       not one of either console's own stack. /api/register-pc is a GET anything on the network can
       send, and what it leaves here is dialled - by the release question (E7), the library merge and
       every window's adoption. The PS4's 24 refused announcements (test_ps4_send_guards), then the
       PS5's own stack and this console on another port of its own. */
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
            { "10.0.0.50", 9020 }, { "10.0.0.50", 9021 }, { "10.0.0.50", 3232 }, { "10.0.0.50", 8084 },
            { "10.0.0.50", 9028 }, { "10.0.0.50", 9045 }, { "10.0.0.50", 9081 }, { "10.0.0.50", 10101 },
            { "10.0.0.50", 12800 }, { "10.0.0.123", 8799 },
            { "10.0.0.50", 8095 }, { "10.0.0.50", 8770 }, { "10.0.0.50", 53 },
        };
        char url[96];
        int n_ref = (int)(sizeof(REFUSED) / sizeof(REFUSED[0])), took = 0;
        memset(g_pcs, 0, sizeof(g_pcs));
        for (int i = 0; i < n_ref; i++) took += pc_register(REFUSED[i].ip, REFUSED[i].port, NULL);
        took += pc_register(NULL, 8710, NULL);
        ok(n_ref == 37 && took == 0 && kept_n() == 0,
           "an announcement that names this console, a loopback address, a port of either console's own stack "
           "(9021 and 9090 above all) or anything but four dotted numbers is not kept");
        ok(!pms_companion_first(url, sizeof(url)) && !url[0], "...so none of them is ever asked a release question");

        /* THROUGH THE ROUTE, as anything on the network can send it: its whole decoded address */
        static const char *const ANN[] = {
            "/api/register-pc?ip=127.0.0.1&port=8710&ver=9.9.9",
            "/api/register-pc?ip=10.0.0.123&port=8710&ver=9.9.9",
            "/api/register-pc?ip=10.0.0.50&port=9021&ver=9.9.9",
            "/api/register-pc?ip=10.0.0.50&port=9045",
            "/api/register-pc?ip=10.0.0.5%22&port=8710",
            "/api/register-pc?ip=10.0.0.5abc&port=8710",
            "/api/register-pc?ip=10.0.0.5%00&port=8710",
            "/api/register-pc?ip=10.0.0.5+&port=8710",
            "/api/register-pc?ip=10.0.0.5&port=",
            "/api/register-pc?ip=10.0.0.5",
            "/api/register-pc?port=8710",
            "/api/register-pc?xip=10.0.0.5&port=8710",
            "/api/register-pc?ip=10.0.0.5555555555555555555555&port=8710",
            /* THE PORT IS ONE TO FIVE DIGITS, the whole value: atoi read the first three as 8710 and
               the next as 7710 (2^32 + 7710) */
            "/api/register-pc?ip=10.0.0.5&port=8710abc",
            "/api/register-pc?ip=10.0.0.5&port=+8710",
            "/api/register-pc?ip=10.0.0.5&port=8710%00",
            "/api/register-pc?ip=10.0.0.5&port=4294975006",
            "/api/register-pc?ip=10.0.0.5&port=%2B8710",
            "/api/register-pc?ip=10.0.0.5&port=-8710",
            "/api/register-pc?ip=10.0.0.5&port=%208710",
            "/api/register-pc?ip=10.0.0.5&port=087100",
            "/api/register-pc?ip=10.0.0.50&port=8095",
            "/api/register-pc?ip=10.0.0.50&port=8770",
        };
        int n_ann = (int)(sizeof(ANN) / sizeof(ANN[0])), ann = 0;
        pthread_mutex_lock(&g_log_lock); g_log[0] = 0; pthread_mutex_unlock(&g_log_lock);
        for (int i = 0; i < n_ann; i++) ann += pc_announce(ANN[i], "10.0.0.123");
        ok(ann == 0 && kept_n() == 0 && !g_pc_url[0] && n_ann == 23,
           "...nor through /api/register-pc, whose whole decoded address and whole port must pass - "
           "\"10.0.0.5abc\" and \"10.0.0.5%22\" were kept as 10.0.0.5, port=8710abc as 8710");
        ok(log_count("pcs: an announcement of 127.0.0.1:8710 was not kept") == 1 && log_count("was not kept") == 1,
           "...and the log says so, at most once a minute");
        put_docs("refused");

        /* kept: another machine on a port of its own, with the version it states */
        int a1 = pc_announce("/api/register-pc?ip=10.0.0.50&port=8710&ver=3.99.5", "10.0.0.123");
        int k1 = peer("10.0.0.50", 8710);
        ok(a1 == 1 && k1 >= 0 && !strcmp(g_pcs[k1].ver, "3.99.5") && !strcmp(g_pc_url, "http://10.0.0.50:8710"),
           "a PC at four dotted numbers on a port of its own is kept through the route, with its version");
        ok(pc_register("192.168.1.200", 65535, NULL) == 1 && kept_n() == 2, "...and through pc_register, on its highest port");
        ok(pc_announce("/api/register-pc?ip=10.0.0.51&port=08710", "10.0.0.123") == 1 && peer("10.0.0.51", 8710) >= 0,
           "...and a port of five digits with a leading zero is still that port");
        { int z = peer("10.0.0.51", 8710); if (z >= 0) memset(&g_pcs[z], 0, sizeof(g_pcs[z])); }
        ok(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.50:8710"), "...and asked");

        /* THIS CONSOLE'S ADDRESS MOVES ONTO AN ENTRY that was another machine's when it was made */
        g_self = "10.0.0.50";
        ok(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://192.168.1.200:65535"),
           "an entry that now names this console is never asked - the next PC is");
        put_docs("moved");
        g_self = "10.0.0.123";

        /* THIS CONSOLE'S ADDRESS AS A PC REACHES IT, with lan_ip_str on its 127.0.0.1 fallback (a
           network with no gateway): the address an announcement arrived on is this console's own */
        memset(g_pcs, 0, sizeof(g_pcs));
        pthread_mutex_lock(&g_self_lock); g_self_heard[0] = 0; pthread_mutex_unlock(&g_self_lock);
        g_self = "127.0.0.1";
        ok(pc_register("10.0.0.7", 8710, NULL) == 1,
           "with lan_ip_str on its fallback and nothing heard yet, 10.0.0.7 is another machine's");
        int h1 = pc_announce("/api/register-pc?ip=10.0.0.123&port=8710&ver=9.9.9", "10.0.0.123");
        int h2 = pc_register("10.0.0.123", 8799, NULL);            /* as a federation document would name it */
        ok(!h1 && !h2 && peer("10.0.0.123", 8710) < 0 && peer("10.0.0.123", 8799) < 0,
           "an announcement of the address it arrived on is not kept, through the route or from a federation "
           "document, while lan_ip_str says 127.0.0.1");
        ok(pc_announce("/api/register-pc?ip=10.0.0.50&port=8710", "10.0.0.123") == 1,
           "...while another machine arriving on that address is");
        ok(pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.7:8710"),
           "...and 10.0.0.7, the lower address, is asked first");
        /* a new lease: this console is 10.0.0.7 now, and the next announcement arrives there */
        ok(pc_announce("/api/register-pc?ip=10.0.0.50&port=8710", "10.0.0.7") == 1 &&
           pms_companion_first(url, sizeof(url)) && !strcmp(url, "http://10.0.0.50:8710"),
           "an entry the address this console is now reached on moved onto is never asked - the next PC is");
        put_docs("heard");
        pc_self_heard("");
        ok(pc_register("10.0.0.7", 8711, NULL) == 0, "...and an arrival that names no address leaves the heard one as it was");
        /* THE LOCAL END OF A REAL CONNECTION: loopback names no address, nor a socket that is not one */
        {
            char here[24] = "x";
            int ls = socket(AF_INET, SOCK_STREAM, 0), cs = socket(AF_INET, SOCK_STREAM, 0), as = -1;
            struct sockaddr_in sa;
            socklen_t sl = sizeof(sa);
            memset(&sa, 0, sizeof(sa));
            sa.sin_family = AF_INET;
            sa.sin_addr.s_addr = htonl(0x7F000001);
            if (ls >= 0 && cs >= 0 && bind(ls, (struct sockaddr *)&sa, sizeof(sa)) == 0 && listen(ls, 1) == 0 &&
                getsockname(ls, (struct sockaddr *)&sa, &sl) == 0 &&
                connect(cs, (struct sockaddr *)&sa, sizeof(sa)) == 0)
                as = accept(ls, NULL, NULL);
            fd_local_ip(as, here, sizeof(here));
            int loop_empty = (as >= 0 && here[0] == 0);
            snprintf(here, sizeof(here), "x");
            fd_local_ip(-1, here, sizeof(here));
            ok(loop_empty && here[0] == 0,
               "fd_local_ip: a connection on loopback, and a socket that is not one, name no address");
            if (as >= 0) close(as);
            if (cs >= 0) close(cs);
            if (ls >= 0) close(ls);
        }
        pthread_mutex_lock(&g_self_lock); g_self_heard[0] = 0; pthread_mutex_unlock(&g_self_lock);
        g_self = "10.0.0.123";

        /* EVERY FRESH PC, WHOLE, AT THE LONGEST A ROW CAN BE: eight PCs at 15-character addresses on
           five-digit ports, 63-byte names of quotes and backslashes (126 bytes escaped), a version of
           15 quotes (30 escaped) and the widest count there is; one gone quiet. A reply sized for
           less than its PC_MAX rows leaves some of them out here. */
        memset(g_pcs, 0, sizeof(g_pcs));
        for (int i = 1; i <= PC_MAX; i++) {
            char ipb[24];
            snprintf(ipb, sizeof(ipb), "192.168.100.%d", 100 + i);
            pc_register(ipb, 65535, NULL);
            int k = peer(ipb, 65535);
            if (k < 0) continue;
            for (int c = 0; c < 63; c++) g_pcs[k].name[c] = (c & 1) ? '\\' : '"';
            g_pcs[k].name[63] = 0;
            memset(g_pcs[k].ver, '"', 15);
            g_pcs[k].ver[15] = 0;
            g_pcs[k].count = -2147483647 - 1;
        }
        { int q = peer("192.168.100.108", 65535); if (q >= 0) g_pcs[q].last_ms -= 11 * 60 * 1000LL; }
        ok(kept_n() == PC_MAX, "eight PCs at the longest a row can be fill the table");
        put_docs("full");

        /* EVERY FRESH PC, WHOLE: eight of them with long quoted names, one gone quiet */
        memset(g_pcs, 0, sizeof(g_pcs));
        for (int i = 1; i <= PC_MAX; i++) {
            char ipb[24];
            snprintf(ipb, sizeof(ipb), "10.0.3.%d", i);
            pc_register(ipb, 8710, NULL);
            pc_set_version(ipb, 8710, "3.99.5");
            int k = peer(ipb, 8710);
            if (k < 0) continue;
            snprintf(g_pcs[k].name, sizeof(g_pcs[k].name), "PC-%d \"q\" \\ %s", i,
                     "a name long enough to fill a whole row of the old reply");
            g_pcs[k].count = 100 + i;
        }
        { int q = peer("10.0.3.8", 8710); if (q >= 0) g_pcs[q].last_ms -= 11 * 60 * 1000LL; }
        ok(kept_n() == PC_MAX, "eight PCs fill the table");
        put_docs("named");
    }

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


def check_docs3b(root):
    """The PC replies program 3b wrote, parsed as JSON: nothing refused is offered to a window, nor an
    entry this console's address moved onto - the one lan_ip_str names or the one an announcement
    arrived on - and every fresh PC of a full table is listed whole, at the longest a row can be."""
    bad = []
    docs = {}
    for when in ("refused", "moved", "heard", "full", "named"):
        for what in ("network", "pcs", "companion", "sources"):
            p = os.path.join(root, "doc-pcs-%s-%s.json" % (when, what))
            if not os.path.exists(p):
                bad.append("program 3b did not write %s-%s" % (when, what))
                continue
            try:
                docs[when, what] = json.loads(io.open(p, encoding="utf-8").read())
            except Exception as e:                                  # noqa: BLE001 - said, not swallowed
                bad.append("the %s-%s reply is not valid JSON: %s" % (when, what, e))

    def want(cond, what):
        if not cond:
            bad.append(what)
    net_keys = ["this_pc", "peers", "console", "scanning"]
    peer_keys = ["id", "name", "lan_ip", "url", "online", "count", "counts"]
    src_keys = ["sources", "best", "local_paths", "helpers", "on_console"]
    src_row_keys = ["name", "ok", "kind", "titles"]
    src_local = {"name": "this PS5", "ok": True, "latency_ms": 0, "kind": "local"}
    src_helpers = {"shadowmount": True, "shadowmount_port": 10101, "install_host": False,
                   "install_host_port": 12800, "ftp": True, "ftp_port": 2121}

    def src_peers(d):
        """The PC rows of an /api/sources reply - None when the reply's shape is not the old one."""
        s = d.get("sources") or []
        if (list(d) != src_keys or not s or s[0] != src_local or d.get("best") != "on-console" or
                d.get("local_paths") != ["/mnt/ext1/homebrew", "/mnt/usb0..usb7"] or
                d.get("helpers") != src_helpers or list(d.get("helpers") or {}) != list(src_helpers) or
                d.get("on_console") is not True):
            return None
        rows = s[1:]
        if not all(list(x) == src_row_keys and x.get("ok") is True and x.get("kind") == "peer" for x in rows):
            return None
        return rows

    def names_of(d, when):
        """Which PCs one reply set lists: (network ids, pcs ips, companion urls, sources names)."""
        n = docs.get((when, "network")) or {}
        p = docs.get((when, "pcs")) or {}
        c = docs.get((when, "companion")) or {}
        s = docs.get((when, "sources"))
        sp = src_peers(s) if s is not None else None
        return ([x.get("id") for x in n.get("peers", [])], [x.get("ip") for x in p.get("pcs", [])],
                c.get("urls"), None if sp is None else [x.get("name") for x in sp])

    d = docs.get(("refused", "network"))
    if d is not None:
        want(list(d) == net_keys and d["peers"] == [] and d["this_pc"].get("lan_ip") == "10.0.0.123" and
             d["console"] is None and d["scanning"] is False,
             "/api/network after only refused announcements: no peer, the same keys in the same order (%r)" % (d,))
    d = docs.get(("refused", "pcs"))
    if d is not None:
        want(d == {"pcs": []}, "/api/pcs after only refused announcements lists none (%r)" % (d,))
    d = docs.get(("refused", "companion"))
    if d is not None:
        want(d == {"urls": [], "url": None, "pcs": []},
             "/api/companion after only refused announcements offers none (%r)" % (d,))
    d = docs.get(("refused", "sources"))
    if d is not None:
        want(src_peers(d) == [],
             "/api/sources after only refused announcements: this console alone, the same keys in the same "
             "order (%r)" % (d,))
    d = docs.get(("moved", "network"))
    if d is not None:
        want([x.get("id") for x in d.get("peers", [])] == ["192.168.1.200"],
             "/api/network leaves out an entry that now names this console (%r)" % (d.get("peers"),))
    d = docs.get(("moved", "pcs"))
    if d is not None:
        want([x.get("ip") for x in d.get("pcs", [])] == ["192.168.1.200"],
             "/api/pcs leaves it out too (%r)" % (d,))
    d = docs.get(("moved", "companion"))
    if d is not None:
        want(d.get("urls") == ["http://192.168.1.200:65535"] and d.get("url") == "http://192.168.1.200:65535",
             "/api/companion never offers it (%r)" % (d,))
    d = docs.get(("moved", "sources"))
    if d is not None:
        sp = src_peers(d)
        want(sp is not None and [x.get("name") for x in sp] == ["192.168.1.200"],
             "/api/sources does not list it as a source with a green light (%r)" % (d,))
    got = names_of(docs, "heard") if all(("heard", w) in docs for w in ("network", "pcs", "companion", "sources")) else None
    if got is not None:
        want(got == (["10.0.0.50"], ["10.0.0.50"], ["http://10.0.0.50:8710"], ["10.0.0.50"]),
             "with lan_ip_str on 127.0.0.1, no reply lists the entry this console is now reached on - "
             "/api/network, /api/pcs, /api/companion, /api/sources (%r)" % (got,))

    # the longest rows there are
    fresh = ["192.168.100.%d" % (100 + i) for i in range(1, 8)]
    wname = "".join("\\" if c & 1 else '"' for c in range(63))
    wver = '"' * 15
    wcount = -2147483648
    d = docs.get(("full", "network"))
    if d is not None:
        peers = d.get("peers", [])
        want([x.get("id") for x in peers] == fresh and [x.get("name") for x in peers] == [wname] * 7 and
             all(list(x) == peer_keys and x.get("online") is True and x.get("url") == "http://%s:65535" % x.get("id")
                 and x.get("count") == wcount and x.get("counts") == {"total": wcount} for x in peers),
             "/api/network lists every fresh PC whole at the longest a row can be, the one gone quiet left "
             "out (%r)" % ([x.get("id") for x in peers],))
    d = docs.get(("full", "pcs"))
    if d is not None:
        pcs = d.get("pcs", [])
        want([x.get("ip") for x in pcs] == fresh and [x.get("name") for x in pcs] == [wname] * 7 and
             all(x.get("version") == wver and x.get("port") == 65535 for x in pcs),
             "/api/pcs lists every fresh PC whole at the longest a row can be (%r)" % ([x.get("ip") for x in pcs],))
    d = docs.get(("full", "companion"))
    if d is not None:
        want(d.get("urls") == ["http://%s:65535" % ip for ip in fresh] and d.get("url") == "http://192.168.100.101:65535"
             and [x.get("name") for x in d.get("pcs", [])] == [wname] * 7 and
             [x.get("ver") for x in d.get("pcs", [])] == [wver] * 7 and
             [x.get("url") for x in d.get("pcs", [])] == ["http://%s:65535" % ip for ip in fresh],
             "/api/companion offers every fresh PC whole at the longest a row can be, the lowest address "
             "first (%r)" % (d.get("urls"),))
    d = docs.get(("full", "sources"))
    if d is not None:
        sp = src_peers(d)
        want(sp is not None and [x.get("name") for x in sp] == [wname] * 7 and
             all(x.get("titles") == wcount for x in sp),
             "/api/sources lists every fresh PC whole at the longest a row can be - 420 bytes of rows "
             "listed three (%r)" % (None if sp is None else len(sp),))

    # the named table
    fresh = ["10.0.3.%d" % i for i in range(1, 8)]
    names = [("PC-%d \"q\" \\ %s" % (i, "a name long enough to fill a whole row of the old reply"))[:63]
             for i in range(1, 8)]
    d = docs.get(("named", "network"))
    if d is not None:
        peers = d.get("peers", [])
        want([x.get("id") for x in peers] == fresh and [x.get("name") for x in peers] == names and
             all(list(x) == peer_keys and x.get("online") is True and x.get("url") == "http://%s:8710" % x.get("id")
                 for x in peers) and [x.get("count") for x in peers] == [100 + i for i in range(1, 8)],
             "/api/network lists every fresh PC of a full table whole, names escaped, the one gone quiet "
             "left out - a fixed 1200 bytes left out all past the fifth (%r)" % ([x.get("id") for x in peers],))
    d = docs.get(("named", "pcs"))
    if d is not None:
        want([x.get("ip") for x in d.get("pcs", [])] == fresh and [x.get("name") for x in d.get("pcs", [])] == names
             and all(x.get("version") == "3.99.5" and x.get("port") == 8710 for x in d.get("pcs", [])),
             "/api/pcs lists every fresh PC whole (%r)" % ([x.get("ip") for x in d.get("pcs", [])],))
    d = docs.get(("named", "companion"))
    if d is not None:
        want(d.get("urls") == ["http://%s:8710" % ip for ip in fresh] and d.get("url") == "http://10.0.3.1:8710" and
             [x.get("name") for x in d.get("pcs", [])] == names,
             "/api/companion offers every fresh PC, the lowest address first (%r)" % (d.get("urls"),))
    d = docs.get(("named", "sources"))
    if d is not None:
        sp = src_peers(d)
        want(sp is not None and [x.get("name") for x in sp] == names and
             [x.get("titles") for x in sp] == [100 + i for i in range(1, 8)],
             "/api/sources lists every fresh PC of a full table as a source (%r)" % (None if sp is None else len(sp),))
    return bad


def program3b(lines):
    """FUNCS3's first two (ver_trim, ver_cmp) first, because pc_ver_cmp calls ver_cmp; then the PS5's
    PC table and its helpers; then the rest of FUNCS3, whose up_ask_pc calls them."""
    parts = []
    for first, last in REGIONS3 + REGIONS3B:
        t3 = region(lines, first, last)
        if t3 is None:
            return None, "region %r not found in server.c" % first
        parts.append(t3)
    for fn in FUNCS3[:2] + FUNCS3B + FUNCS3[2:]:
        t3 = defn(lines, fn)
        if t3 is None:
            return None, "%s not found in server.c" % fn
        parts.append(t3)
    return "\n\n".join(parts), ""


# ============================ program 4: fetch's pm= under the real tables ============================

# PMS_PLDMGR_VERSIONS_H points program 4 at an edited copy of the generated header - for perturbation
# runs only.
VERSIONS_H = (os.environ.get("PMS_PLDMGR_VERSIONS_H") or
              os.path.join(ROOT, "ps5-app", "onconsole", "payload_versions.h"))
CATALOG = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")
FUNCS4 = ("path_ext_is", "pm_stem", "pl_run_stem", "pl_fetch_pm_pick")

# REWRITTEN 4.0.0: the check wanted two helpers from the catalogue; XPSemu's releases carry none any more, so its
# entry lost its `extras` (one is left, PS5SX2's) and the second helper is a synthetic one - the shape that check
# was written for, which no catalogue change can take away.
DRIVER4 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }

int main(void) {
    char pk[300], nm[300], ps[160], st[160];
    int bad = 0;
    /* a helper row (C5): name=<the extra's slot stem>.elf and pm=<its asset> - the copy has to land
       in that slot whatever the asset is called (F2 `stem`) */
    for (int i = 0; i < NHELP; i++) {
        if (HELP[i].stem[0]) snprintf(st, sizeof(st), "%s", HELP[i].stem);
        else pm_stem(HELP[i].asset, st, sizeof(st));
        snprintf(nm, sizeof(nm), "%s.elf", st);
        pl_fetch_pm_pick(HELP[i].asset, nm, pk, sizeof(pk));
        pm_stem(pk, ps, sizeof(ps));
        if (strcmp(ps, st)) { bad++; printf("  %s (pm=%s) would land in slot \"%s\"\n", nm, HELP[i].asset, ps); }
    }
    ok(NHELP >= 1 && !bad,
       "under the generated PAYLOAD_POLICY a catalogue helper lands in its own slot (PS5SX2's in ps5sxhelper)");
    /* the second helper, as no entry has one now: an asset named for nobody, a slot stem of its own and no
       row in PAYLOAD_POLICY - what XPSemu's helper.elf was while its releases carried one */
    pl_fetch_pm_pick("helper.elf", "some-emulator-helper.elf", pk, sizeof(pk));
    ok(!strcmp(pk, "some-emulator-helper.elf"),
       "...and so does one whose asset says nothing of whose it is - helper.elf in its own slot, never a \"helper\" one");
    /* a payload: name=<its stem>.elf (the page's landas) and pm=<the catalogue's file> */
    bad = 0;
    for (int i = 0; i < NFILE; i++) {
        pm_stem(FILES[i], st, sizeof(st));
        snprintf(nm, sizeof(nm), "%s.elf", st);
        pl_fetch_pm_pick(FILES[i], nm, pk, sizeof(pk));
        if (strcmp(pk, FILES[i])) { bad++; printf("  %s, named %s, became %s\n", FILES[i], nm, pk); }
    }
    ok(NFILE >= 8 && !bad,
       "...and every PS5 payload's catalogue file stays its pm= when the page names it by its stem - its entry is replaced, never joined");
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


def program4(lines):
    try:
        cat = json.loads(io.open(CATALOG, encoding="utf-8").read())
    except Exception as e:
        return None, "the catalogue could not be read: %s" % e
    helpers, files = [], []
    for it in cat.get("items") or []:
        if str(it.get("platform") or "") != "PS5":
            continue
        f = str(it.get("file") or "")
        if it.get("kind") == "payload" and f.lower().endswith(".elf"):
            files.append(f)
        for e in it.get("extras") or []:
            if not isinstance(e, dict) or str(e.get("ext") or "").lower() != ".elf":
                continue
            a = str(e.get("asset") or "")
            if not a:
                continue
            helpers.append((a if a.lower().endswith(".elf") else a + ".elf", str(e.get("stem") or "")))
    if not os.path.exists(VERSIONS_H):
        return None, "the generated header is not there: %s" % VERSIONS_H
    parts = ['#include "%s"' % wsl_path(VERSIONS_H)]
    for fn in FUNCS4:
        t4 = defn(lines, fn)
        if t4 is None:
            return None, "%s not found in server.c" % fn
        parts.append(t4)
    parts.append("static const struct { const char *asset, *stem; } HELP[] = {\n%s\n};\n"
                 "#define NHELP ((int)(sizeof(HELP)/sizeof(HELP[0])))"
                 % ",\n".join("  { %s, %s }" % (json.dumps(a), json.dumps(s)) for a, s in helpers))
    parts.append("static const char *FILES[] = {\n%s\n};\n#define NFILE ((int)(sizeof(FILES)/sizeof(FILES[0])))"
                 % ",\n".join("  %s" % json.dumps(f) for f in files))
    return "\n\n".join(parts), ""


# ======================== program 5: the HTTPS lane's words (3.99.5, item 2) ========================

# PMS_PLDMGR_GITHUB_LANE points program 5's PS4 half at an edited copy - for perturbation runs only.
GITHUB_LANE = (os.environ.get("PMS_PLDMGR_GITHUB_LANE") or
               os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h"))

# An SDK of stubs, defined after the lane's own declarations of it: every call answers, except the
# step a case tells to fail, which answers F_code.
STUBS5 = r'''
enum { S_NONE = 0, S_NETPOOL, S_SSLINIT, S_HTTPINIT, S_TEMPLATE, S_CONNECT, S_REQUEST, S_SEND, S_STATUS, S_READ };
static int F_fail_step;
static unsigned F_code;
static long F_read_ok = -1;              /* bytes a read gives before it fails; -1: it fails at once */
static int F_status;                     /* the status the far end answers; 0 is 200 */
static unsigned long long F_clen_extra;  /* bytes the far end promises past the body it sends */
static size_t F_off;
#define F_BODY "{\"tag_name\": \"v1\", \"note\": \"a body from the stubbed SDK\"}"
#define F_RET(step, good) (F_fail_step == (step) ? (int)F_code : (good))
int sceNetPoolCreate(const char *name, int size, int flags) { (void)name; (void)size; (void)flags; return F_RET(S_NETPOOL, 3000); }
int sceNetPoolDestroy(int memid) { (void)memid; return 0; }
int sceSslInit(unsigned long poolSize) { (void)poolSize; return F_RET(S_SSLINIT, 1); }
int sceSslTerm(int sslCtxId) { (void)sslCtxId; return 0; }
int sceHttpInit(int netMemId, int sslCtxId, unsigned long poolSize) { (void)netMemId; (void)sslCtxId; (void)poolSize; return F_RET(S_HTTPINIT, 257); }
int sceHttpTerm(int httpCtxId) { (void)httpCtxId; return 0; }
int sceHttpCreateTemplate(int httpCtxId, const char *userAgent, int httpVer, int autoProxyConf) {
    (void)httpCtxId; (void)userAgent; (void)httpVer; (void)autoProxyConf; return F_RET(S_TEMPLATE, 9000); }
int sceHttpDeleteTemplate(int tmplId) { (void)tmplId; return 0; }
int sceHttpCreateConnectionWithURL(int tmplId, const char *url, int enableKeepalive) {
    (void)tmplId; (void)url; (void)enableKeepalive; return F_RET(S_CONNECT, 11); }
int sceHttpDeleteConnection(int connId) { (void)connId; return 0; }
int sceHttpCreateRequestWithURL(int connId, int method, const char *url, unsigned long long len) {
    (void)connId; (void)method; (void)url; (void)len; return F_RET(S_REQUEST, 12); }
int sceHttpDeleteRequest(int reqId) { (void)reqId; return 0; }
int sceHttpSendRequest(int reqId, const void *postData, unsigned long size) {
    (void)reqId; (void)postData; (void)size; F_off = 0; return F_RET(S_SEND, 0); }
int sceHttpGetStatusCode(int reqId, int *statusCode) {
    (void)reqId; if (F_fail_step == S_STATUS) return (int)F_code; *statusCode = F_status ? F_status : 200; return 0; }
int sceHttpReadData(int reqId, void *data, unsigned long size) {
    (void)reqId;
    size_t n = strlen(F_BODY), left;
    if (F_fail_step == S_READ && (F_read_ok < 0 || F_off >= (size_t)F_read_ok)) return (int)F_code;
    left = n - F_off;
    if (F_fail_step == S_READ && F_off + left > (size_t)F_read_ok) left = (size_t)F_read_ok - F_off;
    if (left > size) left = size;
    memcpy(data, F_BODY + F_off, left);
    F_off += left;
    return (int)left;
}
int sceHttpSetAutoRedirect(int id, int enable) { (void)id; (void)enable; return 0; }
int sceHttpSetConnectTimeOut(int id, unsigned int usec) { (void)id; (void)usec; return 0; }
int sceHttpSetRecvTimeOut(int id, unsigned int usec) { (void)id; (void)usec; return 0; }
int sceHttpsDisableOption(int tmplId, unsigned int flags) { (void)tmplId; (void)flags; return (int)0x8043506b; }
int sceHttpsLoadCert(int httpCtxId, int caCertNum, const void *caList, const void *cert, const void *privKey) {
    (void)httpCtxId; (void)caCertNum; (void)caList; (void)cert; (void)privKey; return 0; }
int sceHttpsSetMinSslVersion(int id, int version) { (void)id; (void)version; return 0; }
int sceHttpsSetSslVersion(int id, int version) { (void)id; (void)version; return 0; }
int sceHttpsSetSslCallback(int id, void *cbfunc, void *userArg) { (void)id; (void)cbfunc; (void)userArg; return 0; }
int sceHttpAddRequestHeader(int reqId, const char *name, const char *value, unsigned int mode) {
    (void)reqId; (void)name; (void)value; (void)mode; return 0; }
int sceHttpGetResponseContentLength(int reqId, int *result, unsigned long long *contentLength) {
    (void)reqId; *result = 0; *contentLength = strlen(F_BODY) + F_clen_extra; return 0; }
int sceHttpSetSendTimeOut(int id, unsigned int usec) { (void)id; (void)usec; return 0; }
int sceHttpSetResponseHeaderMaxSize(int id, unsigned int size) { (void)id; (void)size; return 0; }
/* what the host does with a download's progress: kept here */
static long long F_done, F_total;
static void pms_dl_progress(long long done, long long total) { F_done = done; if (total >= 0) F_total = total; }
static int pms_dl_cancelled(void) { return 0; }
static long long pms_dl_expected(void) { return F_total; }
static void mkparents(const char *path) { (void)path; }
'''

DRIVER5 = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }
static const struct { const char *what; int step; } STEPS[] = {
    { "netpool", S_NETPOOL }, { "sslinit", S_SSLINIT }, { "httpinit", S_HTTPINIT },
    { "template", S_TEMPLATE }, { "connect", S_CONNECT }, { "request", S_REQUEST },
    { "send", S_SEND }, { "status", S_STATUS }, { "read", S_READ },
};
#define NSTEPS ((int)(sizeof(STEPS) / sizeof(STEPS[0])))
/* a new load of the app: no stack kept, an empty log, nothing told to fail */
static void fresh(void) {
    g_ks_net = g_ks_ssl = g_ks_http = g_ks_loaded = -1;
    g_ks_made = 0; g_ks_adopted = 0;
    remove(PMS_TLS_NOTE);
    pthread_mutex_lock(&g_log_lock); g_log[0] = 0; pthread_mutex_unlock(&g_log_lock);
    F_fail_step = 0; F_code = 0; F_read_ok = -1; F_total = 0; F_done = 0; F_status = 0; F_clen_extra = 0;
}
static int logged(const char *a, const char *b) {
    pthread_mutex_lock(&g_log_lock);
    int r = strstr(g_log, a) != NULL && (!b || strstr(g_log, b) != NULL);
    pthread_mutex_unlock(&g_log_lock);
    return r;
}
static int has_code(const char *s) {
    for (; *s; s++)
        if (s[0] == '0' && (s[1] == 'x' || s[1] == 'X') &&
            ((s[2] >= '0' && s[2] <= '9') || (s[2] >= 'a' && s[2] <= 'f') || (s[2] >= 'A' && s[2] <= 'F'))) return 1;
    return 0;
}
static int plain_already(const char *s) {   /* pms_plain_words has nothing left to take out */
    char p[260];
    pms_plain_words(s, p, sizeof(p));
    return !strcmp(p, s);
}
static void said(const char *lane, const char *what, const char *err) { printf("SAID\t%s\t%s\t%s\n", lane, what, err); }
static long fsize5(const char *p) { struct stat st; return stat(p, &st) ? -1 : (long)st.st_size; }

int main(void) {
    char out[256], err[200], line[300], dest[700];
    long long got = 0;
    int st, rc;
    const char *URL = "https://api.example.test/repos/o/r/releases";

    /* THE STUBS ANSWER: a GET reads its body and a download writes its file, so a failure below is
       the step that was told to fail and nothing else */
    fresh();
    st = https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
    ok(st == 200 && !strcmp(out, F_BODY) && !err[0], "the stubbed SDK answers: a GET reads its body");
    snprintf(dest, sizeof(dest), "%s/dl.part", ROOTDIR);
    remove(dest);
    fresh();
    rc = https_download(URL, dest, err, sizeof(err));
    ok(rc == 0 && fsize5(dest) == (long)strlen(F_BODY) && !err[0], "...and a download writes its file");

    /* EACH STEP SAYS ITS OWN SENTENCE, with no code in it; the step, the code and the address are in
       the log - the check's lane, then the download's */
    for (int lane = 0; lane < 2; lane++) {
        for (int i = 0; i < NSTEPS; i++) {
            fresh();
            F_fail_step = STEPS[i].step;
            F_code = 0x80431234u;
            if (STEPS[i].step == S_READ) F_read_ok = 12;
            remove(dest);
            memset(out, 'Z', sizeof(out));
            got = 99;
            if (!lane) st = https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
            else       rc = https_download(URL, dest, err, sizeof(err));
            const char *want = (lane && STEPS[i].step == S_READ) ? "the connection dropped at 12 bytes - try again"
                                                                 : https_fail_words(STEPS[i].what);
            char lg[160];
            if (lane && STEPS[i].step == S_READ)
                snprintf(lg, sizeof(lg), "https(download): read answered 0x80431234 at 12 bytes");
            else
                snprintf(lg, sizeof(lg), "https(%s): %s answered 0x80431234", lane ? "download" : "get", STEPS[i].what);
            snprintf(line, sizeof(line), "%s, a failed %s: says %s, the code and the address in the log",
                     lane ? "download" : "check", STEPS[i].what, want);
            /* # REWRITTEN 4.0.0: a failed READ is a failed GET like every other step - this took any status for it,
               and the lane answered 200 with twelve bytes and no terminator behind them */
            ok(!strcmp(err, want) && !has_code(err) && logged(lg, "api.example.test") &&
               (lane ? rc == -1 : st < 0 && !out[0] && got == 0), line);
            said(lane ? "download" : "get", STEPS[i].what, err);
        }
    }
    {
        int distinct = 1;
        for (int i = 0; i < NSTEPS; i++)
            for (int j = i + 1; j < NSTEPS; j++)
                if (!strcmp(https_fail_words(STEPS[i].what), https_fail_words(STEPS[j].what))) distinct = 0;
        ok(distinct, "every step has a sentence of its own");
    }
    /* A REPLY THAT DROPPED IS NO ANSWER, whatever its status line said (4.0.0). The buffer is the worker's, and
       it still holds the reply before this one: nothing of either may be left to read. */
    fresh();
    st = https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
    ok(st == 200 && !strcmp(out, F_BODY), "a first reply, whole, in the worker's buffer");
    fresh();
    F_fail_step = S_READ; F_code = 0x80431068u; F_read_ok = 20;
    st = https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
    ok(st < 0 && !out[0] && got == 0 && !strcmp(err, https_fail_words("read")) && g_tls_state == 1,
       "...the next one drops after 20 bytes: no status, an empty buffer - never its head over the first one's tail - "
       "and not a word about this console's TLS, which worked");
    fresh();
    F_clen_extra = 4000;
    st = https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
    ok(st < 0 && !out[0] && got == 0 && !strcmp(err, https_fail_words("read")) && logged("https(get): the answer ended at", "api.example.test"),
       "a reply that ends, politely, before the length it announced dropped too");
    fresh();
    F_clen_extra = 100;
    st = https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
    ok(st == 200 && !strcmp(out, F_BODY), "...but a length under a kilobyte is not held to: it may be a packed reply's");

    /* THE FILE A DOWNLOAD IS WRITTEN TO: PMS_PLAIN_NO_FILE's words, the errno in the log */
    fresh();
    snprintf(line, sizeof(line), "%s/no-such-folder/x.part", ROOTDIR);
    rc = https_download(URL, line, err, sizeof(err));
    ok(rc == -1 && !strcmp(err, PMS_PLAIN_NO_FILE) && !strcmp(https_fail_words("open"), PMS_PLAIN_NO_FILE) &&
       logged("https(download): open answered 0x2", NULL),
       "a download whose file cannot be created says so in PMS_PLAIN_NO_FILE's words, its errno in the log");
    said("download", "open", err);

    /* WHAT THE FAR END OR THIS CONSOLE DID AFTER THE REQUEST WENT OUT: words that say what to do, the
       number in the log. A 404 or 410 is an asset that moved; a rate limit or a bad minute is not. */
    {
        static const struct { int status; const char *word; } ANSWERED[] = {
            { 404, "gone" }, { 410, "gone" }, { 403, "answer" }, { 429, "answer" }, { 500, "answer" },
        };
        for (size_t i = 0; i < sizeof(ANSWERED) / sizeof(ANSWERED[0]); i++) {
            char lg[96];
            fresh();
            F_status = ANSWERED[i].status;
            remove(dest);
            rc = https_download(URL, dest, err, sizeof(err));
            snprintf(lg, sizeof(lg), "https(download): the server answered HTTP %d", ANSWERED[i].status);
            snprintf(line, sizeof(line), "a download answered HTTP %d: says %s, the status in the log",
                     ANSWERED[i].status, https_fail_words(ANSWERED[i].word));
            ok(rc == -1 && !strcmp(err, https_fail_words(ANSWERED[i].word)) && !strstr(err, "HTTP") &&
               logged(lg, "api.example.test"), line);
            said("download", ANSWERED[i].word, err);
        }
    }
    /* a file that takes no bytes: /dev/full answers every write with ENOSPC */
    fresh();
    rc = https_download(URL, "/dev/full", err, sizeof(err));
    ok(rc == -1 && !strcmp(err, https_fail_words("write")) &&
       logged("https(download): could not write /dev/full at 0 bytes (errno 28)", NULL),
       "a download that cannot be written says to free some space, the bytes and the errno in the log");
    said("download", "write", err);
    /* a body that ends before the length the far end promised */
    {
        char lg[120];
        fresh();
        F_clen_extra = 100;
        remove(dest);
        rc = https_download(URL, dest, err, sizeof(err));
        snprintf(lg, sizeof(lg), "https(download): the download ended at %ld of %ld bytes",
                 (long)strlen(F_BODY), (long)strlen(F_BODY) + 100);
        ok(rc == -1 && !strcmp(err, https_fail_words("short")) && logged(lg, "api.example.test"),
           "a download that ended early says to try again, its counts in the log");
        said("download", "short", err);
    }

    /* THE TWO CODES THAT MEAN MORE THAN THEIR STEP keep their sentences - without the code */
    for (int lane = 0; lane < 2; lane++) {
        fresh();
        F_fail_step = S_SEND; F_code = 0x804101e2u;
        if (!lane) https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
        else       https_download(URL, dest, err, sizeof(err));
        ok(!strcmp(err, "this console could not look up the address - load the shop again") &&
           logged("answered 0x804101e2", NULL), lane ? "download: the resolver's own sentence, its code in the log"
                                                     : "check: the resolver's own sentence, its code in the log");
        said(lane ? "download" : "get", "resolver", err);
        fresh();
        F_fail_step = S_SEND; F_code = 0x8095f006u;
        if (!lane) https_get_text_to(URL, out, sizeof(out), &got, err, sizeof(err), 0);
        else       https_download(URL, dest, err, sizeof(err));
        ok(strstr(err, "security certificate") && strstr(err, "restart the console") && !has_code(err) &&
           logged("answered 0x8095f006", NULL), lane ? "download: a refused certificate in words, its code in the log"
                                                     : "check: a refused certificate in words, its code in the log");
        said(lane ? "download" : "get", "certificate", err);
    }

    /* A STEP NOBODY WROTE WORDS FOR reads as PMS_PLAIN_NO_LINK's, never as itself */
    ok(!strcmp(https_fail_words("bogus"), PMS_PLAIN_NO_LINK) && !strcmp(https_fail_words(NULL), PMS_PLAIN_NO_LINK) &&
       !strcmp(https_fail_words(""), PMS_PLAIN_NO_LINK), "a step this table does not know reads as PMS_PLAIN_NO_LINK");

    /* AND EVERY SENTENCE IS ALREADY PLAIN: the consoles' Queues pass it through pms_plain_words
       whole, it fits the smallest buffer a caller hands over, and it carries no code */
    {
        int fine = 1;
        for (int i = 0; i < NSTEPS; i++) {
            const char *w = https_fail_words(STEPS[i].what);
            if (!plain_already(w) || has_code(w) || strlen(w) >= 200) fine = 0;
        }
        ok(fine && plain_already(https_fail_words("open")), "every sentence passes pms_plain_words unchanged and fits");
    }
    /* EVERY WORD OF THE TABLE, the steps and what came after them: its own sentence, already plain,
       no code, and never the unknown word's */
    {
        static const char *const WORDS[] = { "netpool", "sslinit", "httpinit", "template", "connect", "request",
                                             "send", "status", "read", "open", "gone", "answer", "write",
                                             "short", "memory" };
        int nw = (int)(sizeof(WORDS) / sizeof(WORDS[0])), fine = 1, distinct = 1;
        for (int i = 0; i < nw; i++) {
            const char *w = https_fail_words(WORDS[i]);
            if (!plain_already(w) || has_code(w) || strlen(w) >= 200 || !strcmp(w, PMS_PLAIN_NO_LINK)) fine = 0;
            for (int j = i + 1; j < nw; j++) if (!strcmp(w, https_fail_words(WORDS[j]))) distinct = 0;
        }
        ok(fine && distinct, "every word of the table has a sentence of its own, already plain, with no code, that fits");
        said("table", "memory", https_fail_words("memory"));
    }

    /* a host this console's TLS cannot reach keeps its sentence */
    fresh();
    https_get_text_to("https://github.com/o/r", out, sizeof(out), &got, err, sizeof(err), 0);
    ok(!strcmp(err, "this console cannot reach that host"), "a host this console cannot reach keeps its sentence");

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''

REGIONS5 = (
    ("int sceNetPoolCreate(", "int sceHttpSetResponseHeaderMaxSize("),
    ("#define DL_BUF", "#define DL_BUF"),
    ("/* ONE TLS STACK IN THIS PROCESS AT A TIME.", "static int g_ks_adopted"),
    ("/* DOES TLS WORK IN THIS PROCESS?", "static volatile int g_tls_state"),
)
FUNCS5 = ("pms_ssl_accept_cb", "tls_boot_mark", "tls_note_write", "tls_note_adopt", "tls_relax", "tls_verdict",
          "tls_stack_open", "tls_stack_close", "write_all_checked", "host_unreachable_here", "https_fail_words",
          "https_get_text_to", "https_get_text", "https_download")


def program5(lines, label):
    # The SDK's declarations, then the stubs, then the TLS statics and the lane, from one source.
    parts = []
    for n, (first, last) in enumerate(REGIONS5):
        t5 = region(lines, first, last)
        if t5 is None:
            return None, "region %r not found in %s" % (first, label)
        parts.append(t5)
        if n == 0:
            parts.append(STUBS5)
    for fn in FUNCS5:
        t5 = defn(lines, fn)
        if t5 is None:
            return None, "%s not found in %s" % (fn, label)
        parts.append(t5)
    body = "\n\n".join(parts)
    note = '#define PMS_TLS_NOTE "/data/pkg-mutant-shop/tls-stack"'
    if body.count(note) != 1:
        return None, "the kept stack's note is not where this test expects it in %s" % label
    return body.replace(note, '#define PMS_TLS_NOTE ROOTDIR "/tls-stack"'), ""


# ---- program 5x (4.0.0, E7.5): each console's lane over a far end that resumes, announces no length, and drops ----
# The lane as each console BUILDS it: server.c for the PS5, github_lane.h for the PS4 - with PMS_HAVE_DL_EXACT only
# where that console's own file defines it before the lane, and the lane's own pms_dl_exact reading the release cache
# (a slot a test fills as upstream_worker does). Program 5's SDK of stubs is the far end, with four lines changed:
#   * it honours a Range - 206 from that byte, 416 past its end - as the hosts these downloads come from do;
#   * it can announce no length (F_noclen), so the check at the end of a transfer is reached as well as the one before;
#   * its document is any text (F_doc), and a connection that drops can work again at a later try (F_drop_asks),
#     a document that was cut be whole there (F_doc2) - cut and with no length, it is a chunked reply that ended early;
#   * every request is counted (F_asks).
# Over it: a file is held to the size its catalogue lists - from nothing, resumed, or "already whole" (416) - and the
# two readers of the worker's one buffer (a project's releases, pkg-zone's catalogue) are run over replies that drop.
# The PS5's program also runs dl_fetch_image_refused: what it refuses is removed (its verdict is
# tools/test_fs_write_c.py's).
PRELUDE5X = r'''
static int F_noclen, F_asks, F_drop_asks;
static const char *F_doc2;
static size_t F_from;
static unsigned test_sleep5x(unsigned s) { (void)s; return 0; }      /* no waits between tries here */
#define sleep test_sleep5x
static long long pms_dl_exact(const char *url);
'''
# (program 5's stub, what it is here), each of them once
FAR5X = (
    ('#define F_BODY "{\\"tag_name\\": \\"v1\\", \\"note\\": \\"a body from the stubbed SDK\\"}"',
     'static const char F_whole[] = "{\\"tag_name\\": \\"v1\\", \\"note\\": \\"a body from the stubbed SDK\\"}";\n'
     'static const char *F_doc = F_whole;\n#define F_BODY F_doc'),
    ("(void)connId; (void)method; (void)url; (void)len; return F_RET(S_REQUEST, 12); }",
     "F_from = 0; F_asks++; if (F_drop_asks && F_asks > F_drop_asks) { F_fail_step = 0; if (F_doc2) F_doc = F_doc2; } "
     "return F_RET(S_REQUEST, 12); }"),
    ("(void)reqId; (void)name; (void)value; (void)mode; return 0; }",
     'if (!strcmp(name, "Range")) F_from = (size_t)strtoul(value + 6, NULL, 10); return 0; }'),
    ("F_off = 0; return F_RET(S_SEND, 0); }", "F_off = F_from; return F_RET(S_SEND, 0); }"),
    ("*statusCode = F_status ? F_status : 200; return 0; }",
     "*statusCode = F_status ? F_status : !F_from ? 200 : F_from < strlen(F_BODY) ? 206 : 416; return 0; }"),
    ("*result = 0; *contentLength = strlen(F_BODY) + F_clen_extra; return 0; }",
     "*result = 0; *contentLength = F_noclen ? 0 : strlen(F_BODY) - F_off + F_clen_extra; return 0; }"),
)
# the definition the PS5's switch has to stand in front of (its forward declaration is far above it)
LANE5X = "static int https_download(const char *url, const char *dest, char *err, size_t errsz) {"
REGIONS5X = (
    ("#define GH_BUF_BYTES", "#define GH_BUF_BYTES"),
    ("/* One file attached to a release", "#define UP_ASSETS"),
    ("/* ---------------- what projects have released", "static pthread_mutex_t g_up_lock"),
)
FUNCS5X = ("json_str_after_lim", "json_num_after", "json_obj_end", "json_whole", "https_get_json", "json_own", "ver_cmp",
           "direct_version_newer", "direct_latest", "release_choose", "github_releases", "github_tags", "release_assets",
           "pms_dl_exact")
DRIVER5X = r'''
static int fails, checks;
static void ok(int c, const char *what) { checks++; if (!c) { fails++; printf("FAIL: %s\n", what); } }
static void fresh(void) {
    g_ks_net = g_ks_ssl = g_ks_http = g_ks_loaded = -1;
    g_ks_made = 0; g_ks_adopted = 0;
    remove(PMS_TLS_NOTE);
    pthread_mutex_lock(&g_log_lock); g_log[0] = 0; pthread_mutex_unlock(&g_log_lock);
    F_fail_step = 0; F_code = 0; F_read_ok = -1; F_total = 0; F_done = 0; F_status = 0; F_clen_extra = 0;
    F_noclen = 0; F_asks = 0; F_drop_asks = 0; F_doc = F_whole; F_doc2 = NULL;
    memset(g_up, 0, sizeof(g_up));
}
static long fsize5x(const char *p) { struct stat st; return stat(p, &st) ? -1 : (long)st.st_size; }
static int logged5x(const char *a) {
    pthread_mutex_lock(&g_log_lock); int r = strstr(g_log, a) != NULL; pthread_mutex_unlock(&g_log_lock); return r;
}
#define URL5X "https://pkg-zone.example.test/download/ps5/ITEM00001/1.14"
/* what the source's catalogue lists for URL5X, as upstream_worker keeps it */
static void listed(long long size) {
    snprintf(g_up[0].repo, sizeof(g_up[0].repo), "direct:https://pkg-zone.example.test/api/v1/catalog|/download/ps5/ITEM00001/");
    snprintf(g_up[0].a[0].url, sizeof(g_up[0].a[0].url), "%s", URL5X);
    g_up[0].a[0].size = size; g_up[0].na = 1; g_up[0].at = 1;
}
/* what an earlier, unfinished download left: the far end's own first `n` bytes - or `n` bytes of something older */
static void left(const char *p, size_t n, int older) {
    FILE *f = fopen(p, "wb");
    for (size_t i = 0; f && i < n; i++) fputc(older || i >= strlen(F_whole) ? 'o' : F_whole[i], f);
    if (f) fclose(f);
}
static int holds(const char *p, const char *want) {
    char b[400]; FILE *f = fopen(p, "rb"); size_t n = f ? fread(b, 1, sizeof(b) - 1, f) : 0;
    if (f) fclose(f);
    b[n] = 0;
    return f && !strcmp(b, want);
}
/* a release document shaped the way api.github.com sends it: eight files, each with its uploader, and notes */
static void doc_of(char *o, size_t cap, const char *proj, const char *tag, const char *stem) {
    size_t k = (size_t)snprintf(o, cap, "[{\"url\":\"https://api.github.com/repos/%s/releases/1\",\"tag_name\":\"%s\",\"draft\":false,"
                                "\"prerelease\":false,\"published_at\":\"2026-12-01T00:00:00Z\",\"assets\":[", proj, tag);
    for (int i = 0; i < 8; i++)
        k += (size_t)snprintf(o + k, cap - k, "%s{\"url\":\"https://api.github.com/repos/%s/releases/assets/%d\",\"name\":\"%s-%d.elf\","
                              "\"uploader\":{\"login\":\"u\",\"id\":7},\"size\":%d,\"digest\":\"sha256:%064d\","
                              "\"browser_download_url\":\"https://github.com/%s/x\"}", i ? "," : "", proj, 10 + i, stem, i, 1000 + i, i, proj);
    snprintf(o + k, cap - k, "],\"body\":\"%*s\"}]", 3000, "");
}
/* two releases, the second listed the newer, each with notes that hold every bracket the document is made of */
#define RL5X(tag, when) "{\"tag_name\":\"" tag "\",\"draft\":false,\"prerelease\":false,\"published_at\":\"" when "\",\"assets\":[{" \
    "\"url\":\"https://api.github.com/a\",\"name\":\"" tag ".elf\",\"size\":1,\"digest\":\"\",\"browser_download_url\":\"x\"}]," \
    "\"body\":\"a \\\"quote\\\", then }]}] and [{[{ and a backslash \\\\\"}"
static const char TWO5X[] = "[" RL5X("1.7beta5", "2026-10-10T16:12:16Z") "," RL5X("1.7beta5-fix1", "2026-10-10T18:36:33Z") "]\n";
#ifdef HAVE_IMAGE_REFUSED
/* the fetch job's image check: the verdict is the upload's, made here by the test */
static int g_watch5x = 1, g_bad5x = 1, g_aside5x;
static int fs_watch_image_path(const char *to) { (void)to; return g_watch5x; }
static int upload_image_refused(const char *path, const char *part, long long total, char *fmt, size_t fsz) {
    (void)path; (void)part; (void)total;
    if (!g_bad5x) return 0;
    snprintf(fmt, fsz, ".ffpfsc");
    return 1;
}
static int __attribute__((unused)) upload_quarantine(const char *part, char *dst, size_t dsz) {
    g_aside5x++;
    snprintf(dst, dsz, "%s/aside.part", ROOTDIR);
    return rename(part, dst) == 0;
}
@@IMAGE@@
#endif

int main(void) {
    char err[200], dest[700];
    long n = (long)strlen(F_whole);
    int rc;
    snprintf(dest, sizeof(dest), "%s/dl-exact.part", ROOTDIR);

    /* ---- a whole transfer ---- */
    fresh(); listed(n); remove(dest);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == 0 && fsize5x(dest) == n && !err[0], "E7.5: a download whose Content-Length is the size its catalogue lists is kept");
    fresh(); listed(n + 7); remove(dest);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == -1 && !strcmp(err, https_fail_words("answer")) && fsize5x(dest) < 0 &&
       logged5x("where its catalogue lists"),
       "E7.5: a transfer that announces another size than the catalogue's is refused before a byte is written - in words, the sizes in the log");
    fresh(); F_noclen = 1; listed(n + 7); remove(dest);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == -1 && !strcmp(err, https_fail_words("short")) && fsize5x(dest) < 0,
       "E7.5: with no Content-Length, a body shorter than the catalogue's size is not kept - the file goes");
    fresh(); F_noclen = 1; listed(n - 3); remove(dest);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == -1 && !strcmp(err, https_fail_words("answer")) && fsize5x(dest) < 0,
       "E7.5: ...and nor is one longer than it");
    fresh(); F_noclen = 1; listed(n); remove(dest);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == 0 && fsize5x(dest) == n, "E7.5: ...one of exactly its size is kept");
    fresh(); F_noclen = 1; remove(dest);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == 0 && fsize5x(dest) == n, "E7.5: no catalogue size (a GitHub asset, a page's file): the transfer as before");

    /* ---- one that carries on from what an earlier try left (206) ---- */
    fresh(); listed(n); left(dest, 12, 0);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == 0 && F_from == 12 && holds(dest, F_whole) && !err[0],
       "E7.5: a download that resumes is whole at the listed size - what was here and what arrived, together - and is kept");
    fresh(); listed(n + 9); left(dest, 12, 0);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == -1 && !strcmp(err, https_fail_words("answer")) && fsize5x(dest) == 12 && logged5x("where its catalogue lists"),
       "E7.5: ...a resume whose whole would be another size is refused, nothing added to what was here");
    fresh(); F_noclen = 1; listed(n + 9); left(dest, 12, 0);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == -1 && !strcmp(err, https_fail_words("short")) && fsize5x(dest) < 0,
       "E7.5: ...and one that announces nothing and ends at another size is not kept");

    /* ---- "you have it all already" (416), which says nothing about WHOSE all ---- */
    fresh(); listed(n); left(dest, (size_t)n + 5, 1);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == -1 && !strcmp(err, https_fail_words("answer")) && fsize5x(dest) < 0 && logged5x("where its catalogue lists"),
       "E7.5: a leftover LONGER than the listed size, answered 416, is not the file - it goes, and the next try starts clean");
    fresh(); listed(n + 9); left(dest, (size_t)n, 0);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == -1 && !strcmp(err, https_fail_words("short")) && fsize5x(dest) < 0, "E7.5: ...nor one shorter than it");
    fresh(); listed(n); left(dest, (size_t)n, 0);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == 0 && holds(dest, F_whole) && F_done == n, "E7.5: ...one of exactly the listed size is the file, as before");
    fresh(); left(dest, (size_t)n, 0);
    rc = https_download(URL5X, dest, err, sizeof(err));
    ok(rc == 0 && holds(dest, F_whole), "E7.5: ...and with no catalogue size a 416 is the whole file, as before");
    remove(dest);

    /* ---- the worker's one buffer, and a reply that drops over the one before it ---- */
    {
        static char theirs[20000], ours[20000], json[GH_BUF_BYTES];
        int read_ = 0, cuts = 0, mixed = 0;
        doc_of(theirs, sizeof(theirs), "other/proj", "v9", "theirs");
        doc_of(ours, sizeof(ours), "our/proj", "v2", "ours");
        for (size_t cut = 1; cut < strlen(ours); cut += 37, cuts++) {
            fresh(); F_doc = theirs;
            int st = github_releases("other/proj", json, sizeof(json), err, sizeof(err), 0);
            if (st != 200) read_++;
            fresh(); F_doc = ours; F_fail_step = S_READ; F_code = 0x80431068u; F_read_ok = (long)cut;
            st = github_releases("our/proj", json, sizeof(json), err, sizeof(err), 0);
            if (st >= 0 || json[0] || strcmp(err, https_fail_words("read"))) read_++;
            /* ...and what a reader that asked only for a 200 would have made of it */
            const char *end = NULL, *rel = st == 200 ? release_choose(json, &end, 0) : NULL;
            up_asset_t a[UP_ASSETS];
            int tr = 0, na = rel ? release_assets(rel, end, a, UP_ASSETS, &tr) : 0;
            for (int i = 0; i < na; i++) if (strstr(a[i].url, "/other/proj/")) { mixed++; break; }
        }
        char line[300];
        snprintf(line, sizeof(line), "a release list that drops is never read: %d cut points, each the dropped connection's own "
                 "sentence and an empty buffer (%d were not, %d of them with another project's files)", cuts, read_, mixed);
        ok(cuts > 100 && read_ == 0 && mixed == 0, line);

        char tag[120], url[320];
        long long sz = 0;
        fresh(); F_doc = PZ_CATALOG; F_fail_step = S_READ; F_code = 0x80431068u; F_read_ok = 1000;
        rc = direct_latest("https://pkg-zone.com/api/v1/catalog", "/download/ps5/ITEM00001/", tag, sizeof(tag), url, sizeof(url),
                           &sz, json, sizeof(json), err, sizeof(err));
        ok(rc == -1 && F_asks == 4 && !strcmp(err, https_fail_words("read")) && !tag[0],
           "pkg-zone's catalogue drops: it is asked again, up to four times, and the row says the connection dropped - "
           "never that the catalogue does not list the download");
        fresh(); F_doc = PZ_CATALOG; F_fail_step = S_READ; F_code = 0x80431068u; F_read_ok = 1000; F_drop_asks = 1;
        rc = direct_latest("https://pkg-zone.com/api/v1/catalog", "/download/ps5/ITEM00001/", tag, sizeof(tag), url, sizeof(url),
                           &sz, json, sizeof(json), err, sizeof(err));
        ok(rc == 200 && F_asks == 2 && !strcmp(tag, "1.14") && sz == 62849024 && !err[0],
           "...and one that arrives whole at the second try is the answer");

        /* ---- THE SAME REPLY SENT IN CHUNKS: no length was announced, so its early end looks like its end (4.0.0) ---- */
        static char cut5x[200000];
        const char *end = NULL, *rel;
        size_t whole = strlen(TWO5X) - 1;               /* all but the newline behind it */
        int taken = 0;
        fresh(); F_noclen = 1; F_doc = cut5x;
        for (size_t cut = 0; cut < whole; cut++) {
            F_asks = 0;
            memcpy(cut5x, TWO5X, cut); cut5x[cut] = 0;
            memset(json, 'Z', 64);
            rc = github_releases("our/proj", json, sizeof(json), err, sizeof(err), 0);
            if (rc != -1 || json[0] || F_asks != 1 || strcmp(err, https_fail_words("read"))) taken++;
        }
        snprintf(line, sizeof(line), "a list sent in chunks that ends early is never read: cut at each of its %d bytes it is the "
                 "dropped connection's own sentence and an empty buffer, asked for once (%d were not)", (int)whole, taken);
        ok(whole > 400 && taken == 0, line);
        fresh(); F_noclen = 1; F_doc = TWO5X;
        rc = github_releases("our/proj", json, sizeof(json), err, sizeof(err), 0);
        rel = rc == 200 ? release_choose(json, &end, 0) : NULL;
        tag[0] = 0;
        if (rel) json_str_after_lim(rel, end, "tag_name", tag, sizeof(tag));
        ok(rc == 200 && !strcmp(tag, "1.7beta5-fix1") && !err[0], "...and whole it is the list, the newer of the two its newest");
        fresh(); F_noclen = 1; F_doc = "[]";
        rc = github_releases("our/proj", json, sizeof(json), err, sizeof(err), 0);
        ok(rc == 200 && !strcmp(json, "[]"), "...as is the list of a project with no releases");
        fresh(); F_noclen = 1; F_doc = "[{\"tag_name\":\"v3\",\"body\":\"see [ and {{\"}]";
        rc = github_releases("our/proj", json, sizeof(json), err, sizeof(err), 0);
        ok(rc == 200 && !strcmp(json, F_doc), "...and one whose notes open a bracket and never close it");
        taken = 0;
        fresh(); F_noclen = 1; F_doc = cut5x;
        for (size_t cut = 0; cut < 29; cut++) {
            static const char TAGS[] = "[{\"name\":\"v1\"},{\"name\":\"v2\"}]";
            memcpy(cut5x, TAGS, cut); cut5x[cut] = 0;
            rc = github_tags("our/proj", json, sizeof(json), err, sizeof(err));
            if (rc != -1 || json[0] || strcmp(err, https_fail_words("read"))) taken++;
        }
        ok(taken == 0, "...nor is a list of tags");

#define PZ5X(index, pattern) direct_latest(index, pattern, tag, sizeof(tag), url, sizeof(url), &sz, json, sizeof(json), err, sizeof(err))
        size_t pzn = strlen(PZ_CATALOG);
        while (pzn && PZ_CATALOG[pzn - 1] == 0x0A) pzn--;
        ok(pzn < sizeof(cut5x), "(the catalogue fits the buffer it is cut in)");
        memcpy(cut5x, PZ_CATALOG, pzn); cut5x[pzn - 5] = 0;
        fresh(); F_noclen = 1; F_doc = cut5x;
        rc = PZ5X("https://pkg-zone.com/api/v1/catalog", "/download/ps5/ITEM00001/");
        ok(rc == -1 && F_asks == 4 && !tag[0] && !strcmp(err, https_fail_words("read")),
           "pkg-zone's catalogue ends early, no length announced: asked again up to four times, and the row says the connection "
           "dropped - never that the catalogue does not list the download");
        fresh(); F_noclen = 1; F_doc = cut5x; F_drop_asks = 1; F_doc2 = PZ_CATALOG;
        rc = PZ5X("https://pkg-zone.com/api/v1/catalog", "/download/ps5/ITEM00001/");
        ok(rc == 200 && F_asks == 2 && !strcmp(tag, "1.14") && sz == 62849024 && !err[0],
           "...a catalogue that ends early once, and arrives whole at the second try, is the answer");
        fresh(); F_noclen = 1; F_doc = "";
        rc = PZ5X("https://pkg-zone.com/api/v1/catalog", "/download/ps5/ITEM00001/");
        ok(rc == -1 && F_asks == 4 && !strcmp(err, https_fail_words("read")), "...an answer with nothing in it is no catalogue either");
        fresh(); F_noclen = 1; F_doc = "<html><a href=\"/download/ps5/ITEM00001/1.13\">down for maintenance</a></html>";
        rc = PZ5X("https://pkg-zone.com/api/v1/catalog", "/download/ps5/ITEM00001/");
        ok(rc == -1 && F_asks == 4 && !tag[0] && !strcmp(err, https_fail_words("status")) && logged5x("are no JSON"),
           "...and a page where the catalogue should be is an answer that could not be read, said as that");
        F_asks = 0;
        rc = PZ5X("https://pkg-zone.com/details/ITEM00001", "/download/ps5/ITEM00001/");
        ok(rc == 200 && F_asks == 1 && !strcmp(tag, "1.13") && sz == 0, "...while a project's PAGE is no JSON and is read as before");
    }
#ifdef HAVE_IMAGE_REFUSED
    {
        char to[700], part[720], fmt[16], aside[700];
        int gone = -1;
        snprintf(to, sizeof(to), "%s/G.ffpfsc", ROOTDIR);
        snprintf(part, sizeof(part), "%s.part", to);
        snprintf(aside, sizeof(aside), "%s/aside.part", ROOTDIR);
        FILE *f = fopen(to, "wb"); fputs("THE COPY THAT WAS THERE", f); fclose(f);
        f = fopen(part, "wb"); fputs("not an image at all", f); fclose(f);
        rc = dl_fetch_image_refused(part, to, fmt, sizeof(fmt), &gone);
        ok(rc == 1 && gone == 1 && !strcmp(fmt, ".ffpfsc") && fsize5x(part) < 0 && fsize5x(aside) < 0 && !g_aside5x &&
           holds(to, "THE COPY THAT WAS THERE"),
           "B3: a refused download's part is REMOVED - its source still has the file, and a copy kept per try filled the "
           "drive - and the file already at the name is not touched");
        g_bad5x = 0; gone = -1;
        f = fopen(part, "wb"); fputs("a good one", f); fclose(f);
        rc = dl_fetch_image_refused(part, to, fmt, sizeof(fmt), &gone);
        ok(rc == 0 && gone == 0 && holds(part, "a good one"), "B3: ...one the check passes is left for its rename");
        g_bad5x = 1; g_watch5x = 0;
        rc = dl_fetch_image_refused(part, to, fmt, sizeof(fmt), &gone);
        ok(rc == 0 && gone == 0 && holds(part, "a good one"), "B3: ...and outside the watch folders nothing is looked at, or removed");
        remove(part); remove(to);
    }
#endif
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


def code_before(text, mark):
    """The code (no comments) of a C source in front of the line that starts with `mark`; "" when none does."""
    i = text.find("\n" + mark)
    return c_code_only(text[:i + 1]) if i >= 0 else ""


def program5x(lane_lines, ps5_lines, label, before):
    """The lane of `lane_lines` with that console's own switch. (source, "") or (None, why)."""
    body, why = program5(lane_lines, label)
    if body is None:
        return None, why
    for a, b in FAR5X:
        if body.count(a) != 1:
            return None, "program 5's far end is not where program 5x expects it: %r" % a[:60]
        body = body.replace(a, b)
    parts = []
    for first, last in REGIONS5X:
        t = region(lane_lines, first, last)
        if t is None:
            return None, "region %r not found in %s" % (first, label)
        parts.append(t)
    have = set(re.findall(r"^(?:static\s+)(?:const\s+)?[\w ]+?\**(\w+)\(", body, flags=re.M))
    for fn in FUNCS5X:
        if fn in have and fn != "pms_dl_exact":
            continue
        t = defn(lane_lines, fn)
        if t is None and fn in ("json_str_after_lim", "json_num_after"):
            t = defn(ps5_lines, fn)                 # the PS4 takes these two from cheat_core.h, which is server.c's
        if t is None:
            return None, "%s is not in %s" % (fn, label)
        parts.append(t)
    image = defn(lane_lines, "dl_fetch_image_refused")
    switch = "#define PMS_HAVE_DL_EXACT 1\n" if re.search(r"^#define PMS_HAVE_DL_EXACT 1\s*$", before, flags=re.M) else ""
    return (PRELUDE + "\n" + switch + PRELUDE5X + ("#define HAVE_IMAGE_REFUSED 1\n" if image else "") +
            body + "\n\n" + "\n\n".join(parts) +
            "\nstatic const char *PZ_CATALOG =\n  %s;\n" % c_literal(io.open(PZ_FIXTURE, encoding="utf-8").read()) +
            DRIVER5X.replace("@@IMAGE@@", image or "")), ""


def run_program5x(work, ps5_lines):
    """Program 5x on both consoles' files: [(label, good, output)]."""
    out = []
    try:
        gl = io.open(GITHUB_LANE, encoding="utf-8", errors="replace").read().split("\n")
        ps4 = io.open(PS4_SRC, encoding="utf-8", errors="replace").read()
    except OSError as e:
        return [("program 5x", False, "a console's source could not be read: %s" % e)]
    for label, lane, before, extra, cname in (
            ("server.c (PS5)", ps5_lines, code_before("\n".join(ps5_lines), LANE5X), "", "t5x.c"),
            ("server_ps4.c + github_lane.h (PS4)", gl, code_before(ps4, '#include "github_lane.h"'), "-DPMS_TLS_KEEP=1",
             "t5xg.c")):
        text, why = program5x(lane, ps5_lines, label, before)
        if text is None:
            out.append((label, False, why))
            continue
        root = os.path.join(work, "root-" + cname[:-2])
        os.makedirs(os.path.join(root, "data"))
        rc, o = run_c(work, cname, text, root, extra)
        out.append((label, rc == 0 and "0 failure(s)" in (o.splitlines() or [""])[-1], o))
    return out


def words5(out):
    # The SAID lines program 5 printed: [(lane, step, sentence)].
    got = []
    for ln in out.splitlines():
        if ln.startswith("SAID\t"):
            f = ln.split("\t", 3)
            if len(f) == 4:
                got.append((f[1], f[2], f[3]))
    return got


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def run_c(work, name, text, root, extra=""):
    io.open(os.path.join(work, name), "w", encoding="utf-8", newline="\n").write(text)
    wroot, wc = wsl_path(root), wsl_path(os.path.join(work, name))
    exe = "/tmp/pms-pm-%s-%d" % (name.replace(".", "-"), os.getpid())
    cmd = ('cc -O1 -w -pthread -I "%s" -DROOTDIR=\'"%s"\' %s -o %s "%s" && %s; rc=$?; rm -f %s; exit $rc'
           % (wsl_path(SHARED), wroot, extra, exe, wc, exe, exe))
    r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True, timeout=600)
    return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()


def program1(lines):
    parts = ["static void pl_start_note(const char *stem) { (void)stem; }\n"
             "static int pl_starting(const char *stem, int seen) { (void)stem; return seen; }"]
    t = region(lines, "static const char PM_HDR_TAIL[]", "'C','o','n'")
    if t is None:
        return None, "PM_HDR_TAIL not found in server.c"
    parts.append(t)
    t = region(lines, "/* ---------------- SHA-256 ---", "#define PMS_ROR")
    if t is None:
        return None, "the sha256 region was not found in server.c"
    parts.append(t)
    for fn in FUNCS:
        t = defn(lines, fn)
        if t is None:
            return None, "%s not found in server.c" % fn
        parts.append(t)
        if fn == "pms_sha256_final":
            parts.append("#undef PMS_ROR")
    body = "\n\n".join(parts)
    n = body.count('"/data/pldmgr')
    if n < 6:
        return None, "the payload's Payload Manager paths are not where this test expects them (%d)" % n
    return body.replace('"/data/pldmgr', 'ROOTDIR "/data/pldmgr'), ""


def program2(text, lines):
    parts = []
    for first, last in REGIONS2:
        t = region(lines, first, last)
        if t is None:
            return None, "region %r not found in server.c" % first
        parts.append(t)
    for fn in FUNCS2:
        t = defn(lines, fn)
        if t is None:
            return None, "%s not found in server.c" % fn
        parts.append(t)
        if fn == "pms_sha256_final":
            parts.append("#undef PMS_ROR")
    a = text.find(" * WHAT THIS CONSOLE HOLDS AND RUNS, NAMED BY ITS BYTES")
    a = text.rfind("/* ====", 0, a)
    b = text.find("static void pl_startup(void) {", a)
    b = text.find("\n}\n", b) if b > 0 else -1
    if a < 0 or b < 0:
        return None, "the payload facts block was not found in server.c"
    core = text[a:b + 3]
    # the game memo off (4.0.0: running_bigapp_get, whose `fresh` read skips it too - that rule is
    # tools/test_boot_keep_c.py's, on the function lifted alone)
    if "if (fresh || !at || now - at > 3000) {" not in core:
        return None, "running_bigapp_get's memo is not where this test expects it"
    core = core.replace("if (fresh || !at || now - at > 3000) {", "if (1) {")
    # the heap and the journal's truncate, each made able to fail on purpose - and a watch that can be told to end
    for old, new in (("w < PL_START_MS / 500; w++", "w < PL_START_MS / 500 && !g_watch_stop; w++"),
                     ("realloc(j->b, cap)", "test_realloc(j->b, cap)"),
                     ("ftruncate(f, keep)", "test_ftruncate(f, keep)")):
        if core.count(old) != 1:
            return None, "%s is not where this test expects it" % old
        core = core.replace(old, new)
    # 4.0.0: what is flushed, what is renamed and in which order - and the power going in between; and a thread
    # that cannot be made
    for fn, least in (("fsync", 1), ("rename", 8), ("pthread_create", 3)):
        core, n = re.subn(r"\b%s\(" % fn, "test_%s(" % fn, core)
        if n < least:
            return None, "the payload facts block calls %s %d time(s) - the test lost its place" % (fn, n)
    parts.append(core)
    for fn in FUNCS2_AFTER:
        t2 = defn(lines, fn)
        if t2 is None:
            # an older server.c (tools/test_fw_console_c.py builds this program from 4.0.1's) has a dl_worker that
            # calls neither of 4.0.4's Wi-Fi helpers - they are left out there, and only there
            if fn in FUNCS2_SINCE_404 and "dl_fetch_resuming(" not in text:
                continue
            return None, "%s not found in server.c" % fn
        parts.append(t2)
    boot = defn(lines, "payload_bootstrap")
    if boot is None:
        return None, "payload_bootstrap not found in server.c"
    parts.append(boot)
    body = "\n\n".join(parts)
    # a restart's and the boot's waits a tenth as long, their signals never real
    body = body.replace("kill((pid_t)", "test_kill((pid_t)").replace("sleep(1);", "test_sleep(1);")
    for prefix in ('"/data/', '"/mnt/', '"/user/'):
        body = body.replace(prefix, 'ROOTDIR ' + prefix)
    return body, ""


# GET /api/payloads/load is answered inside handle(), the console's GET handler. Its block is lifted
# whole into a function of its own (4.0.0, O1: a Run the family check refuses answers 409 and starts
# nothing - the route's own answer, not only pl_load_guarded's code, is what the page reads).
LOAD_HEAD = 'if (!strcmp(path, "/api/payloads/load")) {'
LOAD_WRAP = r'''
/* GET /api/payloads/load: handle()'s own block, lifted whole */
static void get_payloads_load(int fd, const char *rawpath) {
    char path[1024];
    snprintf(path, sizeof(path), "%s", rawpath);
    char *qs = strchr(path, '?');
    if (qs) *qs = 0;
@@BLOCK@@
    send_json(fd, "{\"ok\":false,\"error\":\"not the load route\"}");
}
'''


def load_route(text):
    """handle()'s /api/payloads/load block - from its `if` to the brace that closes it at the same
    indent - as get_payloads_load(fd, rawpath)."""
    hg = text.split("static void handle(int fd, const char *rawpath, const char *req) {", 1)
    if len(hg) != 2:
        return None, "handle() was not found in server.c"
    hl = hg[1].split("\n")
    first = [i for i, ln in enumerate(hl) if ln.strip() == LOAD_HEAD]
    if len(first) != 1:
        return None, "handle()'s /api/payloads/load block was not found (or found twice) - %d" % len(first)
    head = hl[first[0]]
    ind = head[:len(head) - len(head.lstrip())]
    end = next((j for j in range(first[0] + 1, len(hl)) if hl[j].rstrip() == ind + "}"), None)
    if end is None or "pl_load_guarded(" not in "\n".join(hl[first[0]:end]):
        return None, "handle()'s /api/payloads/load block does not end the way this test reads it"
    block = "\n".join(hl[first[0]:end + 1])
    for prefix in ('"/data/', '"/mnt/', '"/user/'):
        block = block.replace(prefix, 'ROOTDIR ' + prefix)
    return LOAD_WRAP.replace("@@BLOCK@@", block), ""


# ======================= program 6: the header without D2's tables (3.99.5's shape) =====================
# The family helpers that read the generated PAYLOAD_KNOWN.from and PAYLOAD_PROJECTS - lifted as they stand,
# their #ifdef PAYLOAD_PROJECTS_COUNT guards included - compiled with -Wall -Werror against a header WITH
# the 4.0.0 tables and against one WITHOUT them. A helper only the marker read calls must sit inside the
# guard, or a console built from a 3.99.5-shaped payload_versions.h gains an unused-function warning (VC-9).
HELPERS6_FIRST = "/* The project PAYLOAD_KNOWN records for these bytes"
HELPERS6_LAST = "/* The marker read, remembered like a hash"
TABLES6_400 = r'''
static const struct { const char *stem; const char *sha256; const char *version; const char *from; } PAYLOAD_KNOWN[] = {
  { "kstuff", "1111111111111111111111111111111111111111111111111111111111111111", "v1.00", "EchoStretch/kstuff-ng" },
};
#define PAYLOAD_KNOWN_COUNT ((int)(sizeof(PAYLOAD_KNOWN)/sizeof(PAYLOAD_KNOWN[0])))
static const struct { const char *stem; const char *from; const char *marker; } PAYLOAD_PROJECTS[] = {
  { "kstuff", "EchoStretch/kstuff-lite", "Kstuff Lite" }, { "kstuff", "EchoStretch/kstuff-ng", "Welcome To Kstuff NG" },
};
#define PAYLOAD_PROJECTS_COUNT ((int)(sizeof(PAYLOAD_PROJECTS)/sizeof(PAYLOAD_PROJECTS[0])))
'''
TABLES6_3995 = r'''
static const struct { const char *stem; const char *sha256; const char *version; } PAYLOAD_KNOWN[] = {
  { "kstuff", "1111111111111111111111111111111111111111111111111111111111111111", "v1.00" },
};
#define PAYLOAD_KNOWN_COUNT ((int)(sizeof(PAYLOAD_KNOWN)/sizeof(PAYLOAD_KNOWN[0])))
'''
PROGRAM6 = r'''
#define _GNU_SOURCE
#include <stdio.h>
#include <string.h>
#include <strings.h>
#include "pms_keep.h"
#define PL_FROM_MAX 160
@@TABLES@@
@@HELPERS@@
int main(void) {
    char o1[PL_FROM_MAX], o2[PL_FROM_MAX], o3[PL_FROM_MAX];
    static const unsigned char b[] = "an ELF -- Kstuff Lite --";
    int fam = pl_family_stem("kstuff");
    int kn = pl_known_from("1111111111111111111111111111111111111111111111111111111111111111", o1, sizeof(o1));
    pl_project_by_marker(b, sizeof(b) - 1, "kstuff", o2, sizeof(o2));
    int u = pl_url_project("https://github.com/EchoStretch/kstuff-lite/releases/download/v1.12/kstuff.elf",
                           "kstuff", o3, sizeof(o3));
    (void)PAYLOAD_KNOWN;
    printf("P6 fam=%d known=%d:%s marker=%s url=%d:%s\n", fam, kn, o1, o2, u, o3);
    return 0;
}
'''


def program6(text, lines):
    a = text.find(HELPERS6_FIRST)
    b = text.find(HELPERS6_LAST, a)
    if a < 0 or b < 0:
        return None, "the family helpers (pl_known_from .. pl_project_by_marker) were not found in server.c"
    url = defn(lines, "pl_url_project")
    if url is None:
        return None, "pl_url_project not found in server.c"
    return text[a:b] + "\n" + url, ""


def run_program6(work, helpers):
    """Each header shape compiled with -Wall -Werror and run: (label, rc, output) per shape."""
    res = []
    for label, tables, want in (("4.0.0 tables", TABLES6_400,
                                 "P6 fam=1 known=1:EchoStretch/kstuff-ng marker=EchoStretch/kstuff-lite "
                                 "url=1:EchoStretch/kstuff-lite"),
                                ("3.99.5's header, no D2 tables", TABLES6_3995,
                                 "P6 fam=0 known=0: marker= url=0:")):
        name = "t6-%d.c" % len(res)
        io.open(os.path.join(work, name), "w", encoding="utf-8", newline="\n").write(
            PROGRAM6.replace("@@TABLES@@", tables).replace("@@HELPERS@@", helpers))
        exe = "/tmp/pms-pm-t6-%d-%d" % (len(res), os.getpid())
        cmd = ('cc -std=gnu99 -O1 -Wall -Werror -I "%s" -o %s "%s" && %s; rc=$?; rm -f %s; exit $rc'
               % (wsl_path(SHARED), exe, wsl_path(os.path.join(work, name)), exe, exe))
        r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True, timeout=300)
        out = ((r.stdout or "") + (r.stderr or "")).strip()
        res.append((label, r.returncode == 0 and out.splitlines()[-1:] == [want], out))
    return res


def _doc(root, name, bad):
    p = os.path.join(root, "doc-%s.json" % name)
    if not os.path.exists(p):
        bad.append("program 2 did not write %s" % name)
        return None
    try:
        return json.loads(io.open(p, encoding="utf-8").read())
    except Exception as e:
        bad.append("the %s document is not valid JSON: %s" % (name, e))
        return None


def check_docs(root):
    """The documents program 2 wrote, parsed as JSON - a reply that is not valid JSON blanks the
    panel on every page and every companion, old ones included."""
    bad = []
    docs = {}
    for name in ("first", "second", "unchanged", "changed", "game", "queue", "job", "jobroute"):
        p = os.path.join(root, "doc-%s.json" % name)
        if not os.path.exists(p):
            bad.append("program 2 did not write %s" % name)
            continue
        try:
            docs[name] = json.loads(io.open(p, encoding="utf-8").read())
        except Exception as e:
            bad.append("the %s document is not valid JSON: %s" % (name, e))
    d = docs.get("second")
    if not d:
        return bad
    def want(cond, what):
        if not cond:
            bad.append(what)
    for k in ("ok", "on_console", "platform", "console", "shop_version", "source_here", "items",
              "hb_dir", "hb_root", "tls", "tls_stacks", "bundled", "status", "state"):
        want(k in d, "every 3.99.4 key is still there: %s" % k)
    for k in ("api", "sig", "usig", "boot", "up", "fp_pending", "game", "busy", "job", "restarts"):
        want(k in d, "the api:2 top-level key %s is there" % k)
    # 4.0.0: Payload Manager's own facts (D4.3) and what this build can do (S41), program 2 being
    # built with the source's values of the two switches (both 1 - REWRITTEN after H9, CONTRACT H.5)
    want(isinstance(d.get("pm_self"), dict) and sorted(d["pm_self"]) == ["pending", "running"],
         "pm_self {running, pending} is there (D4.3): %r" % (d.get("pm_self"),))
    want(d.get("caps") == {"pldmgr_self": 1, "pldmgr_handover": 1, "handover": 1, "run_once": 1, "defer": 1,
                           "project": 1, "load_slot": 1, "own_copy": 1},
         "caps says what this build can do (S41): %r" % (d.get("caps"),))
    want(isinstance(d.get("state", {}).get("vfile"), list), "state.vfile is a list (E7.9)")
    want(d.get("api") == 2 and re.match(r"^[0-9a-f]{16}$", d.get("sig", "")) and
         re.match(r"^[0-9a-f]{16}$", d.get("usig", "")), "api 2 with a 16-hex sig and usig")
    want(list(d)[-1] == "state", "`state` is still the reply's last field")
    s = d["state"]
    for k in ("live", "kept", "apps", "have", "taken", "pm", "autoload", "ran", "live_x", "live_asked",
              "apps_st", "apps_fp"):
        want(isinstance(s.get(k), list), "state.%s is a list" % k)
    want("shadowmountplus.elf" in s.get("live", []) and "ftpsrv.elf" in s.get("live", []) and
         "omnipad.elf" in s.get("live", []), "live: the bundle's running files and a ?stems= hit")
    lx = {e["n"]: e["pid"] for e in s.get("live_x", [])}
    want(lx.get("shadowmountplus") == 104 and lx.get("ftpsrv") == 0 and lx.get("omnipad") == 300 and
         "hyperhen" not in lx, "live_x: pids from the process list, 0 for a port-only stem")
    la = s.get("live_asked", [])
    want(la[:5] == ["shadowmountplus", "ftpsrv", "pms-installer", "kstuff", "ps4mount"] and
         "hyperhen" in la and la.count("omnipad") == 1, "live_asked: the bundle stems, then ?stems=, once each")
    pm = {(e["slot"], e["f"]): e for e in s.get("pm", [])}
    smp_a = pm.get(("smp-copy", "ShadowMountPlus-1.1.elf"), {})
    smp_b = pm.get(("shadowmountplus", "shadowmountplus.elf"), {})
    l1 = pm.get(("pldmgr", "pldmgr_v0.6.3.elf"), {})
    want(smp_a.get("primary") is True and smp_b.get("primary") is False and smp_a.get("layout") == 2,
         "pm: the autoloaded slot of ShadowMountPlus is its primary, the other is not")
    want(smp_a.get("rv") == "1.1" and smp_a.get("vf") == "known" and smp_b.get("rv") == "0.9" and
         smp_b.get("vf") == "known", "pm: each copy named by its bytes")
    want(l1.get("layout") == 1 and l1.get("primary") is False, "pm: a layout-1 copy is listed and never primary")
    hv = {e["n"]: e for e in s.get("have", [])}
    f = hv.get("ftpsrv.elf", {})
    want(f.get("v") == "2.1" and f.get("rv") == "2.1" and f.get("vf") == "note" and f.get("by") == "pc" and
         f.get("ns") == SHA["NEW_FTP"] and f.get("sha") == SHA["NEW_FTP"], "have: v, sha, rv/vf, ns and by")
    want("y.elf" in hv, "have: a file the console downloaded itself is listed")
    want(s.get("autoload") == ["nanodns", "smp-copy", "pkg-mutant-shop"], "autoload: the slots it starts, in order")
    rn = {e["n"]: e for e in s.get("ran", [])}
    want(rn.get("shadowmountplus", {}).get("now") is True and rn["shadowmountplus"].get("rv") == "1.1",
         "ran: this boot's record, named")
    kp = s.get("kept", [])
    want(kp and kp[0].get("t") == "BGEN00071" and kp[0].get("ns") == SHA["B_FTP"] and
         kp[0].get("v") == "rarch-v1.22.2-15", "kept: the title id from the package header, and the note's sha")
    want(kp and kp[0].get("pv") == "01.05", "kept: pv is the package's own APP_VER, out of its param.sfo")
    tk = {e["t"]: e for e in s.get("taken", [])}
    t0 = tk.get("ppsa99810", {})
    want(t0.get("v") == "v0.9.8" and t0.get("ns") == SHA["OLD_P4M"] and t0.get("by") == "console" and
         t0.get("eboot") == SHA["NEW_FTP"] and t0.get("m", 0) > 0, "taken: v, ns, by, eboot and m")
    want(s.get("apps", []).count("PPSA99810") == 1 and "CUSA00001" in s.get("apps", []),
         "apps: each title once (it was listed twice)")
    st = s.get("apps_st", [])
    want(len(st) == 1 and st[0].get("t") == "PPSA99810" and st[0].get("k") == "pkg",
         "apps_st: the asked title the console has, by the stat that proves it")
    af = s.get("apps_fp", [])
    want(len(af) == 1 and af[0].get("t") == "PPSA99810" and af[0].get("sha") == hashlib.sha256(b"eboot-bytes").hexdigest() and
         af[0].get("root", "").endswith("/mnt/ext1/homebrew"),
         "apps_fp: the app folder's eboot, by its bytes")
    first = docs.get("first", {})
    want(first.get("usig") == "", "the first answer's usig is \"\" while the worker is still naming files")
    want(docs.get("unchanged", {}) .get("unchanged") is True and set(docs["unchanged"]) == {"ok", "api", "sig", "usig", "unchanged"},
         "?sig= unchanged: the short answer and nothing else")
    pmd = _doc(root, "pmdown", bad)
    if pmd is not None:
        la = pmd.get("state", {}).get("live_asked")
        want(la == ["shadowmountplus", "ftpsrv", "ps4mount", "omnipad"],
             "Payload Manager unreadable: live_asked holds only what a port can check - the bundle's, and a "
             "stem's own PAYLOAD_PORTS port (%r)" % (la,))
    po = _doc(root, "portonly", bad)
    if po is not None:
        ps = po.get("state", {})
        lx = {e.get("n"): e.get("pid") for e in ps.get("live_x", [])}
        want(lx.get("omnipad") == 0 and "omnipad.elf" in ps.get("live", []) and "injtest" not in lx and
             all(s in ps.get("live_asked", []) for s in ("omnipad", "injtest", "hyperhen")),
             "a payload that names no process: running by its port with pid 0, asked like any stem (%r)" % (lx,))
    pf = _doc(root, "portoff", bad)
    if pf is not None:
        ps = pf.get("state", {})
        want("omnipad" in ps.get("live_asked", []) and "omnipad.elf" not in ps.get("live", []),
             "...and with its port closed: asked, not running")
    jd = _doc(root, "jobdone", bad)
    if jd is not None:
        jb = jd.get("job") or {}
        want(jb.get("tag") == "v1.0.4-hotfix1" and jb.get("outcome") == "staged" and
             jb.get("staged_how") == "idle" and jb.get("next") == "",
             "A1's finished job carries tag, outcome, staged_how and next (%r)" % (jb,))
    rsd = _doc(root, "restarts", bad)
    if rsd is not None:
        ids = [x.get("id") for x in rsd.get("restarts", [])]
        want(len(ids) >= 2 and ids == sorted(ids, reverse=True), "restarts[] newest first (%r)" % (ids,))
    for fn in sorted(os.listdir(root)):
        if fn.startswith("doc-oom-"):
            bad.append("a reply built with a buffer that could not grow was sent anyway: %s" % fn)
    jr = (docs.get("job") or {}).get("job") or {}
    want(jr.get("state") == "downloading" and jr.get("tag") == "v1.5.4" and jr.get("outcome") == "" and
         "staged_how" in jr and "next" in jr,
         "A1's running job: its tag, and no outcome yet (%r)" % (jr,))
    # CONTRACT 0.7.1's whole shape: `n` and `err` come after every key a 3.99.5 reader already knows
    want(jr.get("n") == "PPSA99810.zip" and jr.get("err") == "" and list(jr)[-2:] == ["n", "err"] and
         list(jr)[:3] == ["id", "state", "item"],
         "A1's running job: the file it lands under (n), no error sentence while it runs (err), both last (%r)" % (jr,))
    q = docs.get("queue", {})
    rows = {t["id"]: t for t in q.get("tasks", [])}
    r7 = rows.get("console-dl-7", {})
    want(r7.get("lane") == "console-fetch" and "title_id" not in r7 and r7.get("name") == "PSBox Cloud Gaming" and
         r7.get("phb", {}).get("tag") == "v1.5.4", "the queue row: console-fetch, its name, its tag, no title_id")
    return bad


# ======================= program 9: the console lanes (4.0.0, CONTRACT E7.2, E7.3, E7.12 + D6) =================
# Program 2's code again, with a driver of its own and a pretend console whose "/" is this test's folder:
#   * E7.2 - a Payload Manager with 90 slots is listed whole; with 101 the first 96 are, and "pm" is named in the
#     reply's `truncated` - reported, never cut quietly (the documents are parsed as JSON below);
#   * E7.3 - repository slots (payloads/repo/<id>@<hash>/<file>) are read into a list of their own, state.pm_repo,
#     with the version and checksum their meta.json records and the project its `source` names where the bytes name
#     none, under a ceiling of its own; state.pm is the very text it is without them; and no writer ever writes one
#     (the slot finder, the stager, the slot a Run would use); the A2 signature moves when one changes. The answer is
#     then read by this version's own readers, companion and page, and by 3.99.5's;
#   * E7.12 + D6 - a data pack (SwitchLauncher's switch-ui, three real zips made here) through the marked
#     apply?action=pack: no ProsperoEden -> no-app at once and the zip goes; a map the destination rule refuses ->
#     400 with the rule's word; an unmarked action changes nothing (R14); a running app -> a deferred `pack` row
#     holding the zip, done a minute after the app closed, through pms_zplan.h, as a job of its own, the row and
#     the zip gone after; idle -> placed now; the old pack's leftovers removed and nothing outside touched; a zip
#     whose bytes changed -> its row dropped, and the new download under its name left for its own apply; the newest
#     row wins and the older zip goes; a zip still being hashed is waited for, never read as changed; the console's
#     own download records the zip's verified digest; a download job holding the lane defers it; a shape that is not
#     the pack ends the job with the planner's sentence; a start clears the pack folder; a map into a folder of this
#     app's or Payload Manager's own is refused by the ask and by the job; a table with no room says so, and keeps no
#     zip; a pack's job writes into its own record only;
#   * the job lane - its three older claimers look again under the lock that takes it: a pack's job that took the
#     lane after their first look keeps it, and they answer "already running";
#   * the one inflate both consoles have - a cover made while a pack is unpacked waits for it, and the pack for the
#     cover: three packs placed beside a cover thread, every file and every cover whole.
PACK_SPEC = "switch-ui:/data/prosperoeden/launchers/switch-ui"


def pack_zips():
    """{name: zip bytes}: two releases of a switch-ui pack, and an archive of two top folders."""
    import zipfile
    files_a = {"switch-ui/manifest.json": b'{"name": "switch-ui", "version": "1.005.000"}',
               "switch-ui/index.html": b"<html>1.005</html>", "switch-ui/art/a.png": b"\x89PNG-a",
               "switch-ui/art/old-only.png": b"\x89PNG-old", "switch-ui/js/app.js": b"var v = 5;"}
    files_b = {"switch-ui/manifest.json": b'{"name": "switch-ui", "version": "1.006.000"}',
               "switch-ui/index.html": b"<html>1.006</html>", "switch-ui/art/a.png": b"\x89PNG-a",
               "switch-ui/js/app.js": b"var v = 6;", "switch-ui/js/new.js": b"var n = 1;"}
    files_two = {"switch-ui/manifest.json": b'{"version": "9.9"}', "other/x.txt": b"x"}
    # a pack of a folder Payload Manager has: what a map into its own payloads would be given
    files_local = {"local/readme.txt": b"x"}
    # a pack big enough to be unpacked for a while: what a cover is made beside
    rnd = random.Random(4)
    files_race = {"switch-ui/manifest.json": b'{"name": "switch-ui", "version": "1.007.000"}'}
    for k in range(6):
        files_race["switch-ui/art/%d.bin" % k] = bytes(rnd.getrandbits(8) & 0x3F for _ in range(160 * 1024))
    out = {}
    for name, files, dirs in (("pack-a.zip", files_a, ("switch-ui/", "switch-ui/empty/")),
                              ("pack-b.zip", files_b, ("switch-ui/",)), ("pack-two.zip", files_two, ()),
                              ("local.zip", files_local, ()), ("race.zip", files_race, ("switch-ui/",))):
        bio = io.BytesIO()
        with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as z:
            for d in dirs:
                z.writestr(zipfile.ZipInfo(d), b"")
            for n, b in sorted(files.items()):
                z.writestr(n, b)
        out[name] = bio.getvalue()
    return out


def cover_png():
    """A title's icon0.png as a console has them: 512 x 512, RGBA, 8 bit - noise, so its inflate takes a while."""
    rnd = random.Random(7)
    rows = b"".join(b"\x00" + bytes(rnd.getrandbits(8) & 0x7F for _ in range(512 * 4)) for _ in range(512))

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 512, 512, 8, 6, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(rows, 6)) + chunk(b"IEND", b""))


# THE THREE OLDER CLAIMERS OF THE JOB LANE, with a moment of this test's between their two looks at it: the
# archive that is already here (engine_fetch_local, lifted whole) and handle()'s own blocks for
# /api/engine/fetch and /api/engine/install-url. What they ask of the console that is not about the lane is
# this test's, and the place each one makes its folder - or asks its drive's room - is where the lane is taken.
CLAIM_PRELUDE = r'''
/* ---- the job lane's older claimers ---- */
#include <sys/statvfs.h>
#define DL_DIR_DEFAULT "/tmp"
static int g_take9;                              /* between the two looks, a pack's job takes the lane */
static int g_took9;
static void take_lane9(void) {
    if (!g_take9) return;
    pthread_mutex_lock(&g_job_mtx);
    memset(&g_job, 0, sizeof(g_job));
    g_took9 = g_job.id = ++g_job_seq;
    g_job.state = JOB_INSTALL;
    g_job.fetch_only = 1;
    snprintf(g_job.item, sizeof(g_job.item), "switchlauncher");
    snprintf(g_job.msg, sizeof(g_job.msg), "Putting the pack in place");
    pthread_mutex_unlock(&g_job_mtx);
}
static int diagnostics_allowed(void) { return 1; }
static int fs_mutable_path_allowed(const char *p) { (void)p; return 1; }
static int mnt_drive_state(const char *p) { (void)p; return 1; }
static const char *archive_root_refusal(const char *r, const char *t, char *b, size_t n) { (void)r; (void)t; (void)b; (void)n; return NULL; }
static long long fs_free_bytes_for(const char *p) { (void)p; take_lane9(); return 1LL << 40; }
static void mkparents9(const char *p) { mkparents(p); take_lane9(); }
'''
CLAIM_FUNCS = ("fetch_target_fits", "fetch_name_from_url", "fetch_room_need", "q_number", "ar_local_worker",
               "engine_fetch_local")
CLAIM_ROUTES = (("/api/engine/fetch", "fetch9"), ("/api/engine/install-url", "install_url9"))


def claimers(text, lines):
    """The C of the job lane's three older claimers, the two blocks of handle() as functions."""
    parts = [CLAIM_PRELUDE]
    for first, last in (("#define Q_NUMBER_DIGITS", "#define Q_NUMBER_DIGITS"),
                        ("#define FS_WRITE_MAX_LEN", "#define FS_WRITE_MAX_LEN"),
                        ("#define FS_BAD_SIZE_JSON", "\"the file's size in bytes, so it could not check")):
        t = region(lines, first, last)
        if t is None:
            return None, "region %r not found in server.c" % first
        parts.append(t)
    for fn in CLAIM_FUNCS:
        t = defn(lines, fn)
        if t is None:
            return None, "%s not found in server.c" % fn
        parts.append(t)
    hg = text.split("static void handle(int fd, const char *rawpath, const char *req) {", 1)
    hl = hg[1].split("\n") if len(hg) == 2 else []
    for route, name in CLAIM_ROUTES:
        at = [i for i, ln in enumerate(hl) if ln.rstrip() == '    if (!strcmp(path, "%s")) {' % route]
        end = next((j for j in range(at[0] + 1, len(hl)) if hl[j].rstrip() == "    }"), None) if len(at) == 1 else None
        block = "\n".join(hl[at[0] + 1:end]) if end else ""
        if block.count("mkparents(dest);") != 1:
            return None, "handle()'s %s block is not where this test reads it" % route
        parts.append("static void %s(int fd, const char *rawpath) {\n%s\n}"
                     % (name, block.replace("mkparents(dest);", "mkparents9(dest);")))
    return "\n\n".join(parts), ""


DRIVER9 = r'''
/* ---- program 9's own helpers ---- */
#include <stdint.h>
#include "pms_thumb.h"
static int listen_any9(int *port) {
    int ls = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    struct sockaddr_in a; memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001);
    bind(ls, (struct sockaddr *)&a, sizeof(a)); listen(ls, 16);
    socklen_t al = sizeof(a); getsockname(ls, (struct sockaddr *)&a, &al);
    *port = ntohs(a.sin_port);
    return ls;
}
static int count_in(const char *hay, const char *needle) {
    int n = 0;
    for (const char *p = hay; p && (p = strstr(p, needle)) != NULL; p += strlen(needle)) n++;
    return n;
}
static void cp9(const char *from, const char *to) {
    FILE *i = fopen(from, "rb"), *o = fopen(to, "wb");
    char b[8192]; size_t n;
    while (i && o && (n = fread(b, 1, sizeof(b), i)) > 0) fwrite(b, 1, n, o);
    if (i) fclose(i);
    if (o) fclose(o);
}
static int rows9(void) { pthread_mutex_lock(&g_defer_lock); int n = g_defer_n; pthread_mutex_unlock(&g_defer_lock); return n; }
static void clear9(void) { pthread_mutex_lock(&g_defer_lock); g_defer_n = 0; pthread_mutex_unlock(&g_defer_lock); }
static int row_is9(const char *stem, const char *action, const char *path) {
    int hit = 0;
    pthread_mutex_lock(&g_defer_lock);
    for (int i = 0; i < g_defer_n; i++)
        if (!strcmp(g_defer[i].stem, stem) && !strcmp(g_defer[i].action, action) && (!path || !strcmp(g_defer[i].path, path)))
            hit = 1;
    pthread_mutex_unlock(&g_defer_lock);
    return hit;
}
static long long clear_of9(const char *stem) {
    long long v = -1;
    pthread_mutex_lock(&g_defer_lock);
    for (int i = 0; i < g_defer_n; i++) if (!strcmp(g_defer[i].stem, stem)) v = g_defer[i].clear_since;
    pthread_mutex_unlock(&g_defer_lock);
    return v;
}
static void due9(void) {                          /* a minute of clear made to have passed */
    long long v = now_ms_local() - 61000;
    if (!v) v = -1;
    pthread_mutex_lock(&g_defer_lock);
    for (int i = 0; i < g_defer_n; i++) g_defer[i].clear_since = v;
    pthread_mutex_unlock(&g_defer_lock);
}
static void settle9(void) {                       /* no row's act running, no job running */
    for (int i = 0; i < 1500; i++) {
        int busy = 0;
        pthread_mutex_lock(&g_defer_lock);
        for (int k = 0; k < g_defer_n; k++) if (g_defer[k].acting) busy = 1;
        pthread_mutex_unlock(&g_defer_lock);
        pthread_mutex_lock(&g_job_mtx);
        if (g_job.state == JOB_DOWNLOAD || g_job.state == JOB_INSTALL) busy = 1;
        pthread_mutex_unlock(&g_job_mtx);
        if (!busy) { usleep(30000); return; }
        usleep(20000);
    }
}
static int job_is9(int state, const char *outcome) {
    pthread_mutex_lock(&g_job_mtx);
    int r = g_job.state == state && (!outcome || !strcmp(g_job.outcome, outcome));
    pthread_mutex_unlock(&g_job_mtx);
    return r;
}
static int file_says9(const char *path, const char *text) {
    char b[400]; readf(path, b, sizeof(b)); return exists(path) && !strcmp(b, text);
}
/* a file of `size` bytes whose first bytes are `hex` (the rest a hole) */
static int mk_big9(const char *path, const char *hex, long long size) {
    unsigned char b[256]; size_t n = unhex(hex, b);
    int fd = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0) return 0;
    int good = write(fd, b, n) == (ssize_t)n && ftruncate(fd, (off_t)size) == 0;
    close(fd);
    return good;
}
static void repo_slot9(const char *dir, const char *file, const char *hex, const char *meta) {
    char d[900], f[900], m[900];
    snprintf(d, sizeof(d), "%s/data/pldmgr/payloads/repo/%s", ROOTDIR, dir); mkdirs(d);
    snprintf(f, sizeof(f), "%s/%s", d, file); put_hex(f, hex);
    if (meta) { snprintf(m, sizeof(m), "%s/meta.json", d); put(m, meta); }
}
/* a list of the reply's state, as it is written: "[...]" (none of their rows holds a "]") */
static char *list9(const char *doc, const char *name) {
    char key[40]; snprintf(key, sizeof(key), "\"%s\":[", name);
    const char *a = doc ? strstr(doc, key) : NULL, *e = a ? strchr(a, ']') : NULL;
    return a && e ? strndup(a + strlen(key) - 1, (size_t)(e + 1 - (a + strlen(key) - 1))) : strdup("");
}
static int only_truncated9(const char *doc, const char *name) {   /* `truncated` names this list and no other */
    char want[60]; snprintf(want, sizeof(want), "\"truncated\":[\"%s\"]", name);
    return has(doc, want);
}
static long fsz9(const char *p) { struct stat st; return stat(p, &st) ? -1 : (long)st.st_size; }
static int same_file9(const char *a, const char *b) {
    FILE *f = fopen(a, "rb"), *g = fopen(b, "rb");
    int same = f && g, c = 0, d = 0;
    while (same && (c = fgetc(f)) == (d = fgetc(g)) && c != EOF) {}
    if (c != d) same = 0;
    if (f) fclose(f);
    if (g) fclose(g);
    return same;
}
static void ended9(void) {                        /* the very moment the job lane reads free */
    for (long long t0 = now_ms_local(); now_ms_local() - t0 < 120000; ) {
        pthread_mutex_lock(&g_job_mtx);
        int st = g_job.state;
        pthread_mutex_unlock(&g_job_mtx);
        if (st != JOB_DOWNLOAD && st != JOB_INSTALL) return;
        usleep(100);
    }
}
static volatile int g_cov_stop, g_cov_n, g_cov_bad;
static char g_cov_png[200], g_cov_ref[200], g_cov_jpg[200];
static void *cover9(void *arg) {
    (void)arg;
    while (!g_cov_stop) {
        if (thumb_make(g_cov_png, g_cov_jpg, THUMB_PX, THUMB_QUALITY) != THUMB_OK || !same_file9(g_cov_jpg, g_cov_ref)) g_cov_bad++;
        g_cov_n++;
    }
    return NULL;
}
#define SPEC9 "switch-ui:/data/prosperoeden/launchers/switch-ui"
#define PACKQ9(name, sha) "/api/payloads/apply?action=pack&name=" name "&sha=" sha "&pack=" SPEC9 "&item=switchlauncher"
#define SUM_ELFLDR "66968bae6159d8fb06125fcd43fb99cf64d6bfdf730c70f37a6f5d056ff63458"

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    char p[900], q[900], dir[700], fn[300], out[900];
    const char *r;
    {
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
    }
    mkdirs(PB_DIR); mkdirs(TAKEN_DIR);
    char local[900];
    snprintf(local, sizeof(local), "%s/data/pldmgr/payloads/local", ROOTDIR); mkdirs(local);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/.layout", ROOTDIR); put(p, "2\n");
    static int lpm;
    lpm = listen_any9(&g_pm_port);
    { pthread_t t; pthread_create(&t, NULL, pm_thread, &lpm); pthread_detach(t); }
    proc_clear(); pm_flush();

    /* ================= E7.2: Payload Manager's list - 96 copies, and more said, never cut ================= */
    {
        char sl[64], fl[64];
        for (int i = 0; i < 90; i++) {
            snprintf(sl, sizeof(sl), "w3c-s%03d", i); snprintf(fl, sizeof(fl), "w3cpay%03d.elf", i);
            slot(sl, fl, HEX_X_UNK);
        }
        pl_gen_bump();
        char *d = pl_payloads_reply("/api/payloads");
        dump("w3c-pm90", d);
        ok(d && count_in(d, "\"slot\":\"w3c-s") == 90 && !has(d, "\"truncated\""),
           "E7.2: a Payload Manager with 90 slots - all 90 are listed, and nothing is said cut");
        free(d);
        for (int i = 90; i < 101; i++) {
            snprintf(sl, sizeof(sl), "w3c-s%03d", i); snprintf(fl, sizeof(fl), "w3cpay%03d.elf", i);
            slot(sl, fl, HEX_X_UNK);
        }
        pl_gen_bump();
        d = pl_payloads_reply("/api/payloads");
        dump("w3c-pm101", d);
        const char *tr = d ? strstr(d, "\"truncated\":[") : NULL;
        const char *te = tr ? strchr(tr, ']') : NULL;
        const char *tp = tr ? strstr(tr, "\"pm\"") : NULL;
        ok(d && count_in(d, "\"slot\":\"w3c-s") == 96 && tp && te && tp < te && has(g_log, "holds more than 96 copies"),
           "E7.2: 101 slots - the first 96 are listed whole and \"pm\" is named in `truncated`: reported, never cut quietly");
        free(d);
        /* the repository copies beside them: a list of their own, under a ceiling of its own */
        for (int i = 0; i < 3; i++) {
            snprintf(sl, sizeof(sl), "w3c-r%03d@e8cce5d1", i); snprintf(fl, sizeof(fl), "w3crep%03d.elf", i);
            repo_slot9(sl, fl, HEX_X_UNK, NULL);
        }
        pl_gen_bump();
        d = pl_payloads_reply("/api/payloads");
        char *lp = list9(d, "pm"), *lr = list9(d, "pm_repo");
        ok(count_in(lp, "\"slot\":\"w3c-s") == 96 && count_in(lp, "\"slot\":") == 96 && count_in(lr, "\"slot\":\"repo/w3c-r") == 3 &&
           only_truncated9(d, "pm"),
           "E7.2: 101 slots and 3 repository copies - 96 of the first and all of the others, and only \"pm\" is said cut");
        free(lp); free(lr); free(d);
        rmtree(local); mkdirs(local);
        slot("w3c-s000", "w3cpay000.elf", HEX_X_UNK);
        for (int i = 3; i < 101; i++) {
            snprintf(sl, sizeof(sl), "w3c-r%03d@e8cce5d1", i); snprintf(fl, sizeof(fl), "w3crep%03d.elf", i);
            repo_slot9(sl, fl, HEX_X_UNK, NULL);
        }
        pl_gen_bump();
        d = pl_payloads_reply("/api/payloads");
        dump("w3c-repo101", d);
        lp = list9(d, "pm"); lr = list9(d, "pm_repo");
        ok(count_in(lp, "\"slot\":") == 1 && has(lp, "\"slot\":\"w3c-s000\"") && count_in(lr, "\"slot\":\"repo/w3c-r") == 96 &&
           only_truncated9(d, "pm_repo") && has(g_log, "holds more than 96 repository copies"),
           "E7.3: 101 repository copies - the first 96 are listed and \"pm_repo\" is named in `truncated`; the slot beside them is there, and \"pm\" is not said cut");
        free(lp); free(lr); free(d);
        snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/repo", ROOTDIR); rmtree(p);
        rmtree(local); mkdirs(local);
    }

    /* ================= E7.3: repository slots - read into state.pm_repo, never written ================= */
    /* REWRITTEN 4.0.0: they were rows of state.pm marked kind "repo", a word a 3.99.5 PC does not know - to it each
       was one of the slots this app writes */
    {
        repo_slot9("elfldr@e8cce5d1", "elfldr_v0.28.elf", HEX_X_UNK2,
                   "{\n  \"schema\": 2,\n  \"kind\": \"repo\",\n  \"filename\": \"elfldr_v0.28.elf\",\n"
                   "  \"installed_at\": \"2026-11-19T00:00:00+0000\",\n  \"id\": \"elfldr\",\n"
                   "  \"source_url\": \"https://itsplk.github.io/ps5-payloads-mirror/payloads_v2.json\",\n"
                   "  \"source_name\": \"Official Repository\",\n  \"name\": \"elfldr\",\n  \"version\": \"v0.28\",\n"
                   "  \"checksum\": \"" SUM_ELFLDR "\",\n  \"source\": \"https://github.com/ps5-payload-dev/elfldr/releases\",\n"
                   "  \"description\": \"An ELF loader\"\n}\n");
        repo_slot9("kstuff@e8cce5d1", "kstuff.elf", HEX_KS_NG100,
                   "{\"schema\": 2, \"kind\": \"repo\", \"filename\": \"kstuff.elf\", \"id\": \"kstuff\", "
                   "\"version\": \"1.2\", \"checksum\": \"not-a-sha\", \"source\": \"https://github.com/EchoStretch/kstuff-lite/releases\"}");
        repo_slot9("etahen@e8cce5d1", "etaHEN_2.5B.bin", HEX_X_UNK, NULL);
        /* a copy whose record names these very bytes, and their project by the address it came from */
        repo_slot9("onionhen@e8cce5d1", "onionHEN.elf", HEX_P_X_UNK,
                   "{\"schema\": 2, \"kind\": \"repo\", \"filename\": \"onionHEN.elf\", \"id\": \"onionhen\", "
                   "\"version\": \"v0.9.0\", \"checksum\": \"" SHA_P_X_UNK "\", \"source\": \"https://github.com/aydencharles/onionHEN/releases\"}");
        /* ...with no version or bytes this app knows, as Payload Manager's own catalogue ships nanoDNS */
        repo_slot9("nanodns@e8cce5d1", "nanoDNS_0.4.elf", HEX_X_UNK,
                   "{\"schema\": 2, \"kind\": \"repo\", \"filename\": \"nanoDNS_0.4.elf\", \"id\": \"nanodns\", \"source_url\": "
                   "\"https://github.com/itsPLK/not-this-one\", \"version\": \"0.4\", \"checksum\": \"" SHA_X_UNK "\", "
                   "\"source\": \"https://github.com/drakmor/nanoDNS/releases\"}");
        /* ...and three whose address names no GitHub project */
        repo_slot9("garlic@e8cce5d1", "garlic.elf", HEX_X_UNK, "{\"filename\": \"garlic.elf\", \"version\": \"v2\", "
                   "\"source\": \"https://git.example.org/someone/garlic/releases\"}");
        repo_slot9("owner@e8cce5d1", "owner.elf", HEX_X_UNK, "{\"filename\": \"owner.elf\", \"version\": \"v2\", "
                   "\"source\": \"https://github.com/someone/\"}");
        repo_slot9("odd@e8cce5d1", "odd.elf", HEX_X_UNK, "{\"filename\": \"odd.elf\", \"version\": \"v2\", "
                   "\"source\": \"https://github.com/some one/odd name\"}");
        /* ...one the app's own table names, whose record says another version of the same bytes */
        repo_slot9("ftpsrv@e8cce5d1", "ftpsrv_v9.9.elf", HEX_B_FTP,
                   "{\"schema\": 2, \"kind\": \"repo\", \"filename\": \"ftpsrv_v9.9.elf\", \"id\": \"ftpsrv\", "
                   "\"version\": \"v9.9\", \"checksum\": \"" SHA_B_FTP "\"}");
        slot("kstuff", "kstuff.elf", HEX_KS_LITE112);
        pl_gen_bump();
        char *d = pl_payloads_reply("/api/payloads");
        dump("w3c-repo", d);
        char *lr = list9(d, "pm_repo"), *lp = list9(d, "pm");
        ok(count_in(lr, "\"slot\":\"repo/") == 9 && count_in(lr, "\"slot\":") == 9 && !has(d, "\"kind\"") &&
           entry_has(lr, "\"slot\":\"repo/elfldr@e8cce5d1\"", "\"version\":\"v0.28\"") &&
           entry_has(lr, "\"slot\":\"repo/elfldr@e8cce5d1\"", "\"checksum\":\"" SUM_ELFLDR "\"") &&
           entry_has(lr, "\"slot\":\"repo/elfldr@e8cce5d1\"", "\"f\":\"elfldr_v0.28.elf\""),
           "E7.3: a repository slot is listed in state.pm_repo, with the version and checksum its meta.json records");
        ok(count_in(lp, "\"slot\":") == 1 && has(lp, "\"slot\":\"kstuff\""),
           "E7.3: ...and never in state.pm, where a 3.99.5 PC would take it for a slot this app writes");
        ok(entry_has(d, "\"slot\":\"kstuff\"", "\"primary\":true") &&
           entry_has(d, "\"slot\":\"repo/kstuff@e8cce5d1\"", "\"primary\":false") &&
           entry_has(d, "\"slot\":\"repo/kstuff@e8cce5d1\"", "\"checksum\":\"\""),
           "E7.3: ...never a stem's primary copy - the local slot of the same stem is - and a checksum that is no sha is none");
        ok(entry_has(d, "\"slot\":\"repo/etahen@e8cce5d1\"", "\"f\":\"etaHEN_2.5B.bin\"") &&
           entry_has(d, "\"slot\":\"repo/etahen@e8cce5d1\"", "\"version\":\"\""),
           "E7.3: a repository slot with no meta.json - its payload found as Payload Manager finds it, no version claimed");
        ok(!entry_has(d, "\"slot\":\"kstuff\"", "\"checksum\""), "E7.3: a local copy's row is what it always was - no record's fields");
        ok(entry_has(lr, "\"slot\":\"repo/elfldr@e8cce5d1\"", "\"from\":\"ps5-payload-dev/elfldr\""),
           "E7.3: whose copy it is, by the `source` its record names, while its bytes are not hashed yet");
        free(lr); free(lp);
        /* ...and once these copies' bytes are known (hashed here: this program runs no naming worker) */
        free(d);
        {
            static const char *RP[6] = { "repo/onionhen@e8cce5d1/onionHEN.elf", "repo/elfldr@e8cce5d1/elfldr_v0.28.elf",
                                         "repo/ftpsrv@e8cce5d1/ftpsrv_v9.9.elf", "repo/nanodns@e8cce5d1/nanoDNS_0.4.elf",
                                         "repo/kstuff@e8cce5d1/kstuff.elf", "local/kstuff/kstuff.elf" };
            for (int i = 0; i < 6; i++) {
                char rp[900], rs[72];
                snprintf(rp, sizeof(rp), "%s/data/pldmgr/payloads/%s", ROOTDIR, RP[i]);
                fp_sha_now(rp, rs);
            }
            pl_gen_bump();
        }
        d = pl_payloads_reply("/api/payloads");
        dump("w3c-repo-named", d);
        lr = list9(d, "pm_repo"); lp = list9(d, "pm");
        ok(entry_has(lr, "\"slot\":\"repo/nanodns@e8cce5d1\"", "\"sha\":\"" SHA_X_UNK "\"") &&
           entry_has(lr, "\"slot\":\"repo/nanodns@e8cce5d1\"", "\"from\":\"drakmor/nanoDNS\"") &&
           entry_has(lr, "\"slot\":\"repo/nanodns@e8cce5d1\"", "\"rv\":\"0.4\"") &&
           entry_has(lr, "\"slot\":\"repo/onionhen@e8cce5d1\"", "\"from\":\"aydencharles/onionHEN\""),
           "E7.3: a repository copy whose bytes this app's tables do not know is the project's its record names (the "
           "`source`, never the list's own `source_url`), so a window can say it");
        ok(entry_has(lr, "\"slot\":\"repo/elfldr@e8cce5d1\"", "\"from\":\"\""),
           "E7.3: ...never when the record is about other bytes than the ones hashed there");
        ok(entry_has(lr, "\"slot\":\"repo/kstuff@e8cce5d1\"", "\"from\":\"" D2_NG "\"") &&
           entry_has(lr, "\"slot\":\"repo/kstuff@e8cce5d1\"", "\"rv\":\"v1.00\"") && !has(lr, "\"nv\""),
           "E7.3: ...nor over what the bytes say (a record of kstuff-lite's beside Kstuff-NG's bytes), and the copy's name "
           "is in `rv`: no reader that needs `nv` reads this list");
        ok(entry_has(lr, "\"slot\":\"repo/garlic@e8cce5d1\"", "\"from\":\"\"") &&
           entry_has(lr, "\"slot\":\"repo/owner@e8cce5d1\"", "\"from\":\"\"") &&
           entry_has(lr, "\"slot\":\"repo/odd@e8cce5d1\"", "\"from\":\"\""),
           "E7.3: ...and an address that names no GitHub project names none");
        {   /* what state.pm says is what it says with no repository slot on the console at all */
            char a9[900], b9[900];
            snprintf(a9, sizeof(a9), "%s/data/pldmgr/payloads/repo", ROOTDIR); snprintf(b9, sizeof(b9), "%s/repo-aside", ROOTDIR);
            int moved = rename(a9, b9) == 0;
            pl_gen_bump();
            char *d0 = pl_payloads_reply("/api/payloads"), *p0 = list9(d0, "pm"), *r0 = list9(d0, "pm_repo");
            ok(moved && !strcmp(lp, p0) && !strcmp(r0, "[]") && has(lp, "\"slot\":\"kstuff\""),
               "E7.3: state.pm is, letter for letter, what it is on a console with no repository copy");
            free(p0); free(r0); free(d0);
            ok(rename(b9, a9) == 0, "(the repository folder is back)");
            pl_gen_bump();
        }
        free(lr); free(lp);
        ok(entry_has(d, "\"slot\":\"repo/onionhen@e8cce5d1\"", "\"sha\":\"" SHA_P_X_UNK "\"") &&
           entry_has(d, "\"slot\":\"repo/onionhen@e8cce5d1\"", "\"rv\":\"v0.9.0\"") &&
           entry_has(d, "\"slot\":\"repo/onionhen@e8cce5d1\"", "\"vf\":\"repo\"") &&
           entry_has(d, "\"slot\":\"repo/onionhen@e8cce5d1\"", "\"version\":\"v0.9.0\""),
           "E7.3: a repository copy whose record's checksum is these very bytes' is NAMED by that record, in `rv` - the "
           "field every reader names a copy from - so no tile calls it a build this app cannot name");
        ok(entry_has(d, "\"slot\":\"repo/elfldr@e8cce5d1\"", "\"sha\":\"" SHA_X_UNK2 "\"") &&
           entry_has(d, "\"slot\":\"repo/elfldr@e8cce5d1\"", "\"rv\":\"\"") &&
           entry_has(d, "\"slot\":\"repo/elfldr@e8cce5d1\"", "\"vf\":\"\""),
           "E7.3: ...one whose bytes are not the ones its record describes is not (its version stays the record's own word)");
        ok(entry_has(d, "\"slot\":\"repo/ftpsrv@e8cce5d1\"", "\"rv\":\"2.0\"") &&
           entry_has(d, "\"slot\":\"repo/ftpsrv@e8cce5d1\"", "\"vf\":\"bundle\""),
           "E7.3: ...and bytes this app knows by itself keep the name it knows them by");
        free(d);
        char repo_f[900], src[900], staged[700] = {0};
        snprintf(repo_f, sizeof(repo_f), "%s/data/pldmgr/payloads/repo/elfldr@e8cce5d1/elfldr_v0.28.elf", ROOTDIR);
        ok(!pm_slot_find("elfldr_v0.28.elf", dir, sizeof(dir), fn, sizeof(fn)) && !pl_slot_of("elfldr", out, sizeof(out), NULL, 0),
           "E7.3: the writers' slot finder never answers a repository slot (local/ only) - nor does the slot a Run uses");
        snprintf(src, sizeof(src), "%s/elfldr_v0.28.elf", PB_DIR); put_hex(src, HEX_X_UNK);
        int st = pb_stage_named(src, "elfldr_v0.28.elf", SHA_X_UNK, staged, sizeof(staged));
        ok(st == 0 && strstr(staged, "/data/pldmgr/payloads/local/") && file_is(staged, HEX_X_UNK) && file_is(repo_f, HEX_X_UNK2),
           "E7.3: a stage of the same payload goes into a local slot of its own - the repository copy is never written");
        ok(pl_slot_of("kstuff", out, sizeof(out), NULL, 0) && strstr(out, "/payloads/local/kstuff/"),
           "E7.3: ...and kstuff's slot is the local one, beside its repository copy");
        /* the A2 signature: the same at the same generation, and moved by a repository slot's meta.json */
        char s1[24], s2[24], s3[24], mp[900];
        pl_gen_bump();                                /* a fresh signature, not the 3 s memo of the reply above */
        pl_payloads_sig(s1, sizeof(s1));
        usleep(3100000);
        pl_payloads_sig(s2, sizeof(s2));
        snprintf(mp, sizeof(mp), "%s/data/pldmgr/payloads/repo/elfldr@e8cce5d1/meta.json", ROOTDIR);
        put(mp, "{\"schema\": 2, \"kind\": \"repo\", \"filename\": \"elfldr_v0.28.elf\", \"version\": \"v0.29\"}");
        age(mp, (long long)time(NULL) - 100);
        usleep(3100000);
        pl_payloads_sig(s3, sizeof(s3));
        ok(!strcmp(s1, s2) && strcmp(s2, s3),
           "E7.3: the A2 signature holds still, and moves when a repository slot's meta.json changes (its version is reported)");
        if (!(!strcmp(s1, s2) && strcmp(s2, s3))) printf("  (signatures: %s %s %s)\n", s1, s2, s3);
        char rd[900]; snprintf(rd, sizeof(rd), "%s/data/pldmgr/payloads/repo", ROOTDIR); rmtree(rd);
        rmtree(local); mkdirs(local);
    }

    /* ================= E7.12 + D6: a data pack, on the console's own lane ================= */
    char pk[900], za[900], zb[900], sa[900], sb[900], stwo[900], dest[900], save[900], keep[900], mf[900];
    snprintf(pk, sizeof(pk), "%s", PL_PACK_DIR); mkdirs(pk);
    snprintf(sa, sizeof(sa), "%s/src/pack-a.zip", ROOTDIR);
    snprintf(sb, sizeof(sb), "%s/src/pack-b.zip", ROOTDIR);
    snprintf(stwo, sizeof(stwo), "%s/src/pack-two.zip", ROOTDIR);
    snprintf(za, sizeof(za), "%s/SwitchLauncher-1.005.000.zip", pk);
    snprintf(zb, sizeof(zb), "%s/SwitchLauncher-1.006.000.zip", pk);
    snprintf(dest, sizeof(dest), "%s/data/prosperoeden/launchers/switch-ui", ROOTDIR);
    snprintf(mf, sizeof(mf), "%s/manifest.json", dest);
    snprintf(save, sizeof(save), "%s/data/prosperoeden/games/save.dat", ROOTDIR);
    snprintf(keep, sizeof(keep), "%s/data/prosperoeden/launchers/other/keep.txt", ROOTDIR);

    /* no ProsperoEden: refused at once, nothing waits, the download goes */
    cp9(sa, za);
    g_post_req = REQ_MARKED;
    int jid0 = g_job.id;
    r = route(pl_route_apply, PACKQ9("SwitchLauncher-1.005.000.zip", SHA_PACK_A));
    ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"no-app\"") && has(r, "is not installed") &&
       !exists(za) && rows9() == 0 && g_job.id == jid0,
       "E7.12: ProsperoEden is not installed - refused at once (no-app: the page says phb_pack_no_app), nothing waits, the download goes");

    /* ProsperoEden installed: its games, another launcher */
    snprintf(p, sizeof(p), "%s/data/prosperoeden/games", ROOTDIR); mkdirs(p); put(save, "SAVE");
    snprintf(p, sizeof(p), "%s/data/prosperoeden/launchers/other", ROOTDIR); mkdirs(p); put(keep, "KEEP");

    /* maps the destination rule refuses: 400 with its word, nothing written */
    cp9(sa, za);
    r = route(pl_route_apply, "/api/payloads/apply?action=pack&name=SwitchLauncher-1.005.000.zip&sha=" SHA_PACK_A
                              "&pack=switch-ui:/data/prosperoeden&item=switchlauncher");
    ok(!strcmp(g_status, "400 Bad Request") && has(r, "\"why\":\"shallow\"") && exists(za) && !exists(dest) &&
       file_says9(save, "SAVE") && rows9() == 0,
       "E7.12: a map to /data/prosperoeden itself is refused (shallow) - its games and settings are never what a pack replaces");
    r = route(pl_route_apply, "/api/payloads/apply?action=pack&name=SwitchLauncher-1.005.000.zip&sha=" SHA_PACK_A
                              "&pack=switch-ui:/data/prosperoeden/launchers/other&item=switchlauncher");
    ok(!strcmp(g_status, "400 Bad Request") && has(r, "\"why\":\"not-key\"") && file_says9(keep, "KEEP"),
       "E7.12: ...and so is one that does not end in the pack's own folder (not-key)");

    /* the three folders this app and Payload Manager own: nothing in them is a pack's to replace - asked, and by
       the job itself */
    {
        static const char *const OURS[4] = { "packs:/data/pkg-mutant-shop/payloads/packs", "roms:/data/homebrew/roms/roms",
                                             "local:/data/pldmgr/payloads/local", "pldmgr:/data/pldmgr/payloads/pldmgr" };
        char kf[900], zl[900], why[40] = {0}, what[300];
        snprintf(kf, sizeof(kf), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); mkdirs(kf);
        snprintf(kf, sizeof(kf), "%s/data/pldmgr/payloads/local/kstuff/kstuff.elf", ROOTDIR); put(kf, "KSTUFF");
        snprintf(zl, sizeof(zl), "%s/local.zip", pk);
        snprintf(q, sizeof(q), "%s/src/local.zip", ROOTDIR);
        cp9(q, zl);
        for (int k = 0; k < 4; k++) {
            int j0 = g_job.id;
            snprintf(out, sizeof(out), "/api/payloads/apply?action=pack&name=local.zip&sha=" SHA_LOCAL "&pack=%s&item=x", OURS[k]);
            r = route(pl_route_apply, out);
            settle9();
            snprintf(what, sizeof(what), "E7.12: a map into %s is refused (protected) - nothing started, what is there kept", strchr(OURS[k], ':') + 1);
            ok(!strcmp(g_status, "400 Bad Request") && has(r, "\"why\":\"protected\"") && g_job.id == j0 && rows9() == 0 &&
               file_says9(kf, "KSTUFF"), what);
        }
        cp9(q, zl);
        int id = pl_pack_job_start("x", zl, SHA_LOCAL, OURS[2], why, sizeof(why));
        settle9();
        ok(id > 0 && job_is9(JOB_ERROR, "failed") && !strcmp(g_job.why, "protected") && file_says9(kf, "KSTUFF"),
           "E7.12: ...and the pack's own job holds its map to that too - Payload Manager's own slots untouched");
        /* the same names one letter longer are other folders: refused for what they are - not there */
        cp9(q, zl);
        r = route(pl_route_apply, "/api/payloads/apply?action=pack&name=local.zip&sha=" SHA_LOCAL "&pack=local:/data/pldmgrx/payloads/local&item=x");
        ok(has(r, "\"error\":\"no-app\"") && !has(r, "protected"), "E7.12: ...a folder whose name only starts like one of them is not one of them (the control)");
        unlink(zl);
        snprintf(kf, sizeof(kf), "%s/data/pldmgr/payloads/local/kstuff", ROOTDIR); rmtree(kf);
        jid0 = g_job.id;
    }

    /* a name that is no plain .zip name, on files that are really there: 400, whatever it points at */
    {
        static const char *const BAD[5] = { "../../x.zip", "a/b.zip", "..%2F..%2Fx.zip", ".hid.zip", "a%5Cb.zip" };
        char xf[900], ab[900], hid[900];
        int bad9 = 0;
        snprintf(xf, sizeof(xf), "%s/data/pkg-mutant-shop/x.zip", ROOTDIR); cp9(sa, xf);
        snprintf(ab, sizeof(ab), "%s/a", pk); mkdirs(ab);
        snprintf(ab, sizeof(ab), "%s/a/b.zip", pk); cp9(sa, ab);
        snprintf(hid, sizeof(hid), "%s/.hid.zip", pk); cp9(sa, hid);
        for (int k = 0; k < 5; k++) {
            snprintf(out, sizeof(out), "/api/payloads/apply?action=pack&name=%s&sha=" SHA_PACK_A "&pack=" SPEC9 "&item=switchlauncher", BAD[k]);
            r = route(pl_route_apply, out);
            if (strcmp(g_status, "400 Bad Request") || !has(r, "\"error\":\"bad_name\"")) { bad9++; printf("  (%s: %s %s)\n", BAD[k], g_status, r); }
        }
        ok(!bad9 && exists(xf) && exists(ab) && exists(hid) && rows9() == 0 && g_job.id == jid0 && !exists(dest),
           "E7.12: a name with a folder in it, a parent or a leading dot is refused (bad_name) - the files it points at stay, nothing starts");
        unlink(xf); unlink(hid);
        snprintf(ab, sizeof(ab), "%s/a", pk); rmtree(ab);
    }

    /* a sha that is not the download's: refused, nothing waits, nothing placed */
    r = route(pl_route_apply, PACKQ9("SwitchLauncher-1.005.000.zip", SHA_PACK_B));
    ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"sha_mismatch\"") && rows9() == 0 && g_job.id == jid0 &&
       !exists(dest), "E7.12: an ask whose sha is not the downloaded zip's is refused (sha_mismatch) - nothing waits, nothing placed");

    /* R14: the action only on a marked POST */
    {
        static const char *const UREQ[3] = { NULL, REQ_UNMARKED, REQ_MARK0 };
        static const char *const UN[3] = { "with no request header (a GET)", "on a POST without X-PMS-Request",
                                           "on a POST with X-PMS-Request: 0" };
        for (int k = 0; k < 3; k++) {
            char what[300];
            g_post_req = UREQ[k];
            r = route(pl_route_apply, PACKQ9("SwitchLauncher-1.005.000.zip", SHA_PACK_A));
            snprintf(what, sizeof(what), "R14: action=pack %s changes nothing - no pack, no row, no job", UN[k]);
            ok(!exists(dest) && rows9() == 0 && g_job.id == jid0 && exists(za) && !has(r, "\"started\""), what);
        }
        g_post_req = REQ_MARKED;
    }

    /* the app runs: the download waits as a pack row; a minute after it closed, the pack is put in place */
    snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
    r = route(pl_route_apply, PACKQ9("SwitchLauncher-1.005.000.zip", SHA_PACK_A));
    ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"deferred\"") && has(r, "\"deferred\":true") &&
       has(r, "\"why\":\"game-running\"") && row_is9("switchlauncher", "pack", za) && exists(za) && !exists(dest),
       "D6: the app is running - the download waits as a pack row (its zip, its sha), nothing unpacked");
    {
        g_status[0] = 0; free(g_reply); g_reply = NULL;
        pl_route_deferred(1);
        ok(g_reply && has(g_reply, "\"stem\":\"switchlauncher\"") && has(g_reply, "\"action\":\"pack\""),
           "D6: GET /api/payloads/deferred lists the pack row");
    }
    pl_defer_tick(); due9(); pl_defer_tick(); settle9();
    ok(!exists(dest) && rows9() == 1 && exists(za), "D6: ...while the app runs nothing is placed, however long it runs");
    g_fake_tid[0] = 0;
    pl_defer_tick();
    ok(!exists(dest) && clear_of9("switchlauncher") > 0, "D6: the app closed - its minute starts, nothing yet");
    due9(); pl_defer_tick(); settle9();
    ok(file_says9(mf, "{\"name\": \"switch-ui\", \"version\": \"1.005.000\"}") && exists(dest) &&
       job_is9(JOB_DONE, "installed") && has(g_job.msg, "1.005.000") && !strcmp(g_job.tag, "1.005.000") &&
       !strcmp(g_job.item, "switchlauncher") && rows9() == 0 && !exists(za),
       "D6: a minute after it closed the pack is put in place through pms_zplan.h, as a job of its own (its version its tag) - the row and the zip go");
    snprintf(p, sizeof(p), "%s/art/old-only.png", dest);
    snprintf(q, sizeof(q), "%s/empty", dest);
    ok(exists(p) && exists(q) && file_says9(save, "SAVE") && file_says9(keep, "KEEP"),
       "E7.12: ...exactly the pack's tree, and nothing outside its folder touched");

    /* idle: placed now - the old pack's leftovers go */
    cp9(sb, zb);
    r = route(pl_route_apply, PACKQ9("SwitchLauncher-1.006.000.zip", SHA_PACK_B));
    ok(!strcmp(g_status, "200 OK") && has(r, "\"started\":true") && has(r, "\"job_id\":"),
       "E7.12: no app running, the console idle - the pack is put in place now, as a job (job_id)");
    settle9();
    snprintf(q, sizeof(q), "%s/js/new.js", dest);
    ok(file_says9(mf, "{\"name\": \"switch-ui\", \"version\": \"1.006.000\"}") && !exists(p) && file_says9(q, "var n = 1;") &&
       job_is9(JOB_DONE, "installed") && !exists(zb) && file_says9(save, "SAVE") && file_says9(keep, "KEEP"),
       "E7.12: ...the new tree in place, the old pack's file it no longer ships removed, nothing outside touched, the zip gone");

    /* the zip's bytes changed while it waited: the release was published again under its name and downloaded
       again. The row is dropped - and the new download is left for its own apply, which is on its way */
    snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
    cp9(sa, za);
    r = route(pl_route_apply, PACKQ9("SwitchLauncher-1.005.000.zip", SHA_PACK_A));
    int waited = row_is9("switchlauncher", "pack", za);
    unlink(za); cp9(sb, za); fp_put(za, SHA_PACK_B);              /* as dl_worker puts one in place */
    pthread_mutex_lock(&g_log_lock); g_log[0] = 0; pthread_mutex_unlock(&g_log_lock);
    pl_defer_tick();
    ok(waited && rows9() == 0 && exists(za) && has(g_log, "is not the one it was made for"),
       "D6: the zip's bytes changed while it waited - the row is dropped (said), and the new download under its name is left alone");
    r = route(pl_route_apply, PACKQ9("SwitchLauncher-1.005.000.zip", SHA_PACK_B));
    ok(has(r, "\"error\":\"deferred\"") && has(r, "\"deferred\":true") && row_is9("switchlauncher", "pack", za) && exists(za),
       "D6: ...so the apply that comes for it finds it, and it waits as a row of its own");
    pl_defer_drop_stem("switchlauncher");
    ok(!exists(za), "D6: ...whose zip - the one that row was made for - goes with it as always");
    /* found changed by the act, not by the tick, and by the pack's own job: left alone there too */
    {
        pl_defer_t row9;
        cp9(sa, za);
        pl_defer_add_pack("switchlauncher", SHA_PACK_A, za, SPEC9);
        pthread_mutex_lock(&g_defer_lock); row9 = g_defer[0]; pthread_mutex_unlock(&g_defer_lock);
        unlink(za); cp9(sb, za); fp_put(za, SHA_PACK_B);
        g_fake_tid[0] = 0;
        int rca = pl_defer_act(&row9);
        ok(rca == PL_DEFER_GONE && rows9() == 0 && exists(za),
           "D6: an act that finds another zip under the row's name does nothing, and leaves that zip where it is");
        pl_pack_sweep();
        ok(!exists(za), "E7.12: ...and one nobody asks for goes at the next start");
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");
    }

    /* the job lane was taken between the act's look and its start: the row and its zip are kept for a later tick */
    {
        pl_defer_t row9;
        cp9(sa, za);
        pl_defer_add_pack("switchlauncher", SHA_PACK_A, za, SPEC9);
        pthread_mutex_lock(&g_defer_lock); row9 = g_defer[0]; pthread_mutex_unlock(&g_defer_lock);
        pthread_mutex_lock(&g_job_mtx); int was9 = g_job.state; g_job.state = JOB_INSTALL; pthread_mutex_unlock(&g_job_mtx);
        int rcb = pl_defer_run(&row9);
        pl_defer_settle(row9.stem, row9.at, rcb);
        pl_defer_pack_release(row9.path);
        pthread_mutex_lock(&g_job_mtx); g_job.state = was9; pthread_mutex_unlock(&g_job_mtx);
        ok(rcb == PL_DEFER_AGAIN && rows9() == 1 && row_is9("switchlauncher", "pack", za) && exists(za),
           "D6: the lane taken as the pack was about to start - its row and its zip wait for a later tick, never done and gone");
        pl_defer_drop_stem("switchlauncher");
    }

    /* no room for a seventeenth row: said as it is - it will not happen by itself - and its zip goes */
    {
        char zf[900], zo[900], st9[40];
        snprintf(zf, sizeof(zf), "%s/full.zip", pk); cp9(sa, zf);
        for (int i = 0; i < PL_DEFER_MAX; i++) { snprintf(st9, sizeof(st9), "row%d", i); pl_defer_add_pack(st9, SHA_PACK_A, zf, SPEC9); }
        snprintf(zo, sizeof(zo), "%s/other17.zip", pk); cp9(sa, zo);
        r = route(pl_route_apply, PACKQ9("other17.zip", SHA_PACK_A));
        ok(rows9() == PL_DEFER_MAX && !row_is9("switchlauncher", "pack", NULL) && !strcmp(g_status, "409 Conflict") &&
           has(r, "\"error\":\"too_many_waiting\"") && has(r, "Too many updates already wait") && has(r, "again later") &&
           !has(r, "it is put in place once"),
           "D6: sixteen rows wait - a pack that could not be kept says so (too_many_waiting), never that it will be put in place");
        ok(!exists(zo) && exists(zf), "D6: ...and its zip goes with the refusal - the waiting ones' stays");
        clear9(); unlink(zf);
        /* a jailbreak-layer stem never waits: the same, in its own words */
        cp9(sa, zo);
        ok(pl_defer_add_pack("jbtest", SHA_PACK_A, zo, SPEC9) == -1 && rows9() == 0, "D6: a jailbreak-layer stem gets no pack row");
        r = route(pl_route_apply, "/api/payloads/apply?action=pack&name=other17.zip&sha=" SHA_PACK_A "&pack=" SPEC9 "&item=jbtest");
        ok(!strcmp(g_status, "409 Conflict") && has(r, "\"error\":\"not_kept\"") && !has(r, "it is put in place once") && rows9() == 0 && !exists(zo),
           "D6: ...and its apply while an app runs is refused as not kept, its zip gone");
    }

    /* the newest wins, and the older zip goes */
    char z1[900], z2[900];
    snprintf(z1, sizeof(z1), "%s/a1.zip", pk); snprintf(z2, sizeof(z2), "%s/a2.zip", pk);
    cp9(sa, z1); cp9(sa, z2);
    route(pl_route_apply, "/api/payloads/apply?action=pack&name=a1.zip&sha=" SHA_PACK_A "&pack=" SPEC9 "&item=switchlauncher");
    route(pl_route_apply, "/api/payloads/apply?action=pack&name=a2.zip&sha=" SHA_PACK_A "&pack=" SPEC9 "&item=switchlauncher");
    ok(rows9() == 1 && row_is9("switchlauncher", "pack", z2) && !exists(z1) && exists(z2),
       "D6: one row per item - a newer download replaces the waiting one, and the older zip goes");
    g_fake_tid[0] = 0;
    pl_defer_tick(); due9(); pl_defer_tick(); settle9();
    ok(file_says9(mf, "{\"name\": \"switch-ui\", \"version\": \"1.005.000\"}") && !exists(z2) && rows9() == 0,
       "D6: ...and the newest is what is put in place");

    /* a zip still being hashed (past PL_HASH_NOW_MAX, the sha worker not run here) waits - never "changed" */
    char zbig[900];
    snprintf(zbig, sizeof(zbig), "%s/big.zip", pk);
    ok(mk_big9(zbig, "504b0304", (long long)PL_HASH_NOW_MAX + 4096), "(a 64 MiB + 4 KiB sparse zip)");
    ok(pl_defer_add_pack("bigpack", SHA_PACK_A, zbig, SPEC9) == 0, "D6: a pack row is accepted with its zip and its map");
    pl_defer_tick();
    ok(rows9() == 1 && clear_of9("bigpack") == 0 && exists(zbig),
       "D6: a zip still being hashed is waited for - its row kept, never read as changed");
    r = route(pl_route_apply, "/api/payloads/apply?action=pack&name=big.zip&sha=" SHA_PACK_A "&pack=" SPEC9 "&item=bigpack");
    ok(!strcmp(g_status, "409 Conflict") && has(r, "\"why\":\"checking\"") && row_is9("bigpack", "pack", zbig),
       "E7.12: ...and an apply of it waits as a row too (why checking), never placed unchecked");
    clear9(); unlink(zbig);

    /* the console's own download of a pack records the digest it verified */
    {
        char fin[900], part[900], other[900], o[72] = {0}, o2[72] = {0}, upper[72];
        snprintf(fin, sizeof(fin), "%s/fetched.zip", pk);
        snprintf(part, sizeof(part), "%s/fetched.zip.part", pk);
        snprintf(upper, sizeof(upper), "%s", SHA_PACK_A);
        for (char *c = upper; *c; c++) if (*c >= 'a' && *c <= 'f') *c = (char)(*c - 32);
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 900; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1;
        snprintf(g_job.url, sizeof(g_job.url), "file:%s", sa);
        snprintf(g_job.path, sizeof(g_job.path), "%s", part);
        snprintf(g_job.final, sizeof(g_job.final), "%s", fin);
        snprintf(g_job.digest, sizeof(g_job.digest), "%s", upper);
        snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
        snprintf(g_job.item, sizeof(g_job.item), "switchlauncher");
        snprintf(g_job.name, sizeof(g_job.name), "fetched.zip");
        snprintf(g_job.tag, sizeof(g_job.tag), "1.005.000");
        pthread_mutex_unlock(&g_job_mtx);
        dl_worker(NULL);
        snprintf(other, sizeof(other), "%s/other.zip", pk); cp9(sb, other);
        ok(job_is9(JOB_DONE, NULL) && fp_sha(fin, o) && !strcmp(o, SHA_PACK_A) && !fp_sha(other, o2),
           "E7.12: the console's own download of a pack records the digest it verified (lower case) - never hashed again");
        unlink(fin); unlink(other);
    }

    /* a download job holds the lane: the pack waits (busy) - never placed beside an unpacking */
    cp9(sa, za);
    pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_DOWNLOAD; pthread_mutex_unlock(&g_job_mtx);
    r = route(pl_route_apply, PACKQ9("SwitchLauncher-1.005.000.zip", SHA_PACK_A));
    ok(!strcmp(g_status, "409 Conflict") && has(r, "\"why\":\"busy\"") && row_is9("switchlauncher", "pack", za),
       "E7.12: a download or an unpacking holds the job lane - the pack waits as a row (busy)");
    pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_DONE; pthread_mutex_unlock(&g_job_mtx);
    pl_defer_drop_stem("switchlauncher");
    ok(rows9() == 0 && !exists(za), "D6: a waiting pack row done another way goes with its zip");

    /* a download that is not this item's pack: the job ends with the planner's sentence, nothing changed */
    {
        char zt[900];
        snprintf(zt, sizeof(zt), "%s/two.zip", pk); cp9(stwo, zt);
        r = route(pl_route_apply, "/api/payloads/apply?action=pack&name=two.zip&sha=" SHA_PACK_TWO "&pack=" SPEC9 "&item=switchlauncher");
        settle9();
        ok(has(r, "\"started\":true") && job_is9(JOB_ERROR, "failed") && !strcmp(g_job.why, "not-pack") &&
           has(g_job.msg, "not shaped like this item's pack") &&
           file_says9(mf, "{\"name\": \"switch-ui\", \"version\": \"1.005.000\"}") && !exists(zt),
           "E7.12: an archive that is not this item's pack ends its job with the planner's sentence (not-pack) - the pack in place kept, the zip gone");
    }

    /* the zip the pack's own job is placing is never released under it; and nothing outside the pack folder is ever
       removed, whatever a row names */
    {
        char zj[900], outside[900], near[900];
        snprintf(zj, sizeof(zj), "%s/injob.zip", pk); cp9(sa, zj);
        pthread_mutex_lock(&g_pack_lock); snprintf(g_pack_busy, sizeof(g_pack_busy), "%s", zj); pthread_mutex_unlock(&g_pack_lock);
        pl_defer_pack_release(zj);
        int spared = exists(zj);
        pthread_mutex_lock(&g_pack_lock); g_pack_busy[0] = 0; pthread_mutex_unlock(&g_pack_lock);
        pl_defer_pack_release(zj);
        ok(spared && !exists(zj), "E7.12: a zip the pack's job is placing is never released under it - once the job let it go, it is");
        snprintf(outside, sizeof(outside), "%s/not-a-pack.zip", PB_DIR); cp9(sa, outside);
        snprintf(near, sizeof(near), "%s/data/prosperoeden/launchers/x.zip", ROOTDIR); cp9(sa, near);
        pl_defer_pack_release(outside);
        pl_defer_pack_release(near);
        ok(exists(outside) && exists(near), "E7.12: only a .zip in the shop's pack folder is ever removed - never one anywhere else");
        unlink(outside); unlink(near);
    }
    /* the pack's job takes the job lane or nothing: an unpacking holding it answers busy, nothing started */
    {
        char why[40] = {0};
        cp9(sa, za);
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_INSTALL; int jidb = g_job.id; pthread_mutex_unlock(&g_job_mtx);
        int id = pl_pack_job_start("switchlauncher", za, SHA_PACK_A, SPEC9, why, sizeof(why));
        ok(id < 0 && !strcmp(why, "busy") && g_job.id == jidb && exists(za),
           "E7.12: the pack's job never starts beside an unpacking - the job lane taken answers busy, nothing started");
        pthread_mutex_lock(&g_job_mtx); g_job.state = JOB_DONE; pthread_mutex_unlock(&g_job_mtx);
        /* the zip is not the bytes asked for (it changed after the ask): nothing is placed */
        id = pl_pack_job_start("switchlauncher", za, SHA_PACK_B, SPEC9, why, sizeof(why));
        settle9();
        /* REWRITTEN 4.0.0: that zip was removed with the job - it is not the one the job was given, so it is left
           for whoever put it there */
        ok(id > 0 && job_is9(JOB_ERROR, "failed") && has(g_job.msg, "changed after it was checked") &&
           file_says9(mf, "{\"name\": \"switch-ui\", \"version\": \"1.005.000\"}") && exists(za),
           "E7.12: a zip that is not the bytes asked for is never placed - the job says so, the pack in place kept, that zip left alone");
        unlink(za);
    }
    /* a zip another row still waits for outlives the job that has just placed it */
    {
        char why[40] = {0}, zs[900];
        snprintf(zs, sizeof(zs), "%s/shared.zip", pk); cp9(sa, zs);
        ok(pl_defer_add_pack("otheritem", SHA_PACK_A, zs, SPEC9) == 0, "(another item's row of the same zip)");
        int id = pl_pack_job_start("switchlauncher", zs, SHA_PACK_A, SPEC9, why, sizeof(why));
        settle9();
        ok(id > 0 && job_is9(JOB_DONE, "installed") && exists(zs) && row_is9("otheritem", "pack", zs),
           "E7.12: the job's end never removes a zip another row still waits for");
        pl_defer_drop_stem("otheritem");
        ok(!exists(zs), "E7.12: ...it goes with that row");
    }
    /* a pack's job that is not the one the lane shows says nothing there: not its step, its progress, its reason or
       its end - with a pack that is put in place, and with one that is not */
    for (int k = 0; k < 2; k++) {
        char zv[900];
        snprintf(zv, sizeof(zv), "%s/voice.zip", pk); cp9(k ? stwo : sa, zv);
        pl_pack_arg_t *a = (pl_pack_arg_t *)calloc(1, sizeof(*a));
        snprintf(a->stem, sizeof(a->stem), "switchlauncher");
        snprintf(a->zip, sizeof(a->zip), "%s", zv);
        snprintf(a->sha, sizeof(a->sha), "%s", k ? SHA_PACK_TWO : SHA_PACK_A);
        snprintf(a->spec, sizeof(a->spec), "%s", SPEC9);
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        a->id = ++g_job_seq;
        g_job.id = ++g_job_seq; g_job.state = JOB_DOWNLOAD; g_job.done = 7; g_job.total = 70;
        snprintf(g_job.item, sizeof(g_job.item), "ftpsrv");
        snprintf(g_job.tag, sizeof(g_job.tag), "0.18");
        snprintf(g_job.msg, sizeof(g_job.msg), "Downloading");
        dl_job_t was = g_job;
        pthread_mutex_unlock(&g_job_mtx);
        pl_pack_job_thread(a);
        pthread_mutex_lock(&g_job_mtx);
        int same = !memcmp(&was, &g_job, sizeof(was));
        g_job.state = JOB_DONE;
        pthread_mutex_unlock(&g_job_mtx);
        ok(same && file_says9(mf, "{\"name\": \"switch-ui\", \"version\": \"1.005.000\"}"),
           k ? "E7.12: ...nor does one that ends in an error"
             : "E7.12: a pack's job writes nothing into another job's record - that download goes on as it was, not \"installed\"");
    }

    /* ---- THE JOB LANE IS LOOKED AT AGAIN UNDER THE LOCK THAT TAKES IT: the pack's job starts on a worker of its own,
       so it can take the lane between a route's look and its claim ---- */
    {
        char fd9[200], lz9[900], lr9[900], rq9[2000], lroot[900];
        snprintf(fd9, sizeof(fd9), "/tmp/pms-pm-%d-fetch", (int)getpid()); mkdirs(fd9);
        snprintf(g_dl_redirect, sizeof(g_dl_redirect), "%s", sa);
        snprintf(lz9, sizeof(lz9), "%s/uploads", ROOTDIR); mkdirs(lz9);
        snprintf(lz9, sizeof(lz9), "%s/uploads/app.zip", ROOTDIR); cp9(sa, lz9);
        snprintf(lroot, sizeof(lroot), "%s/hbroot", ROOTDIR);
        snprintf(lr9, sizeof(lr9), "%s/PPSA99203", lroot);
        static const char *const NAME[3] = { "a download (/api/engine/fetch)", "an archive that is already here (fetch?local=)",
                                             "install-url" };
        void (*fn9[3])(int, const char *) = { fetch9, fetch9, install_url9 };
        for (int k = 0; k < 3; k++) {
            char what[300], end9[900];
            if (k == 1) snprintf(rq9, sizeof(rq9), "/api/engine/fetch?archive=1&local=%s&root=%s&tid=PPSA99203", lz9, lroot);
            else snprintf(rq9, sizeof(rq9), "/api/engine/%s?url=%s://example.org/d%d.zip&name=d%d.zip&dest=%s",
                          k == 2 ? "install-url" : "fetch", k == 2 ? "http" : "https", k, k, fd9);
            snprintf(end9, sizeof(end9), "%s/d%d.zip", fd9, k);
            pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
            int dl0 = g_dl_calls;
            g_take9 = 1; g_took9 = 0;
            r = route(fn9[k], rq9);
            g_take9 = 0;
            usleep(100000);
            pthread_mutex_lock(&g_job_mtx);
            int kept = g_took9 && g_job.id == g_took9 && g_job.state == JOB_INSTALL && !strcmp(g_job.item, "switchlauncher") &&
                       !strcmp(g_job.msg, "Putting the pack in place") && !g_job.nsteps && !g_job.ended && g_prev_phb.id != g_took9;
            g_job.state = JOB_DONE;
            pthread_mutex_unlock(&g_job_mtx);
            snprintf(what, sizeof(what), "the job lane taken by a pack between the look and the claim - %s answers \"already running\", and that pack's job is as it was", NAME[k]);
            ok(kept && has(r, "already running") && !has(r, "\"started\"") && g_dl_calls == dl0 && !exists(end9) && !exists(lr9), what);
            /* the control: nobody takes it - the same request starts, and names its own job */
            r = route(fn9[k], rq9);
            char idw[40];
            pthread_mutex_lock(&g_job_mtx); snprintf(idw, sizeof(idw), "\"job_id\":%d,", g_job.id); pthread_mutex_unlock(&g_job_mtx);
            settle9();
            snprintf(what, sizeof(what), "...and with the lane free it starts (%s)", NAME[k]);
            ok(has(r, "\"started\":true") && has(r, idw) && (k == 1 ? exists(lr9) : g_dl_calls == dl0 + 1), what);
            rmtree(lroot);
        }
        /* A PACK'S JOB THAT GOT NO THREAD took the lane and has to give it back: nothing else would end it, and every
           download, archive, install-url and pack would answer "already running" until the next start */
        {
            char why[40] = {0};
            pl_defer_t row9;
            cp9(sa, za);
            int seq0 = g_job_seq;
            g_no_thread9 = 1;
            int id = pl_pack_job_start("switchlauncher", za, SHA_PACK_A, SPEC9, why, sizeof(why));
            pthread_mutex_lock(&g_pack_lock); int let = !g_pack_busy[0]; pthread_mutex_unlock(&g_pack_lock);
            int said = job_is9(JOB_ERROR, "failed") && g_job.id == seq0 + 1 && !strcmp(g_job.item, "switchlauncher") && g_job.ended &&
                       has(g_job.msg, "could not be started") && g_job.nsteps == 1 && !strcmp(g_job.steps[0].state, "error");
            g_no_thread9 = 0;
            snprintf(rq9, sizeof(rq9), "/api/engine/fetch?url=https://example.org/next.zip&name=next.zip&dest=%s", fd9);
            r = route(fetch9, rq9);
            int next9 = has(r, "\"started\":true");
            settle9();
            ok(id == -1 && !strcmp(why, "no-thread") && said && let && next9,
               "E7.12: a pack whose job got no thread gives the lane back - the job ended in an error, in words, its zip let go of, and the next download starts");
            /* asked by the page: the answer says so, and the zip goes as with any pack's job */
            g_no_thread9 = 1;
            r = route(pl_route_apply, PACKQ9("SwitchLauncher-1.005.000.zip", SHA_PACK_A));
            ok(!strcmp(g_status, "500 Internal Server Error") && has(r, "\"error\":\"no-thread\"") && has(r, "update again") && rows9() == 0 && !exists(za),
               "E7.12: ...and an ask that ends so leaves no zip behind");
            /* a row's act: the row and its zip wait for another minute */
            cp9(sa, za);
            pl_defer_add_pack("switchlauncher", SHA_PACK_A, za, SPEC9);
            pthread_mutex_lock(&g_defer_lock); row9 = g_defer[0]; pthread_mutex_unlock(&g_defer_lock);
            int rcn = pl_defer_act(&row9);
            g_no_thread9 = 0;
            ok(rcn == PL_DEFER_FAIL && rows9() == 1 && row_is9("switchlauncher", "pack", za) && exists(za) && job_is9(JOB_ERROR, "failed"),
               "D6: ...while a waiting pack whose act got no thread is tried again - its row and its zip kept");
            pl_defer_drop_stem("switchlauncher");
        }
        g_dl_redirect[0] = 0;
        rmtree(fd9);
        pthread_mutex_lock(&g_job_mtx); memset(&g_job, 0, sizeof(g_job)); pthread_mutex_unlock(&g_job_mtx);
    }

    /* ---- A COVER MADE WHILE A PACK IS UNPACKED: one inflate, two threads (shared/pms_inflate.h's static window) ----
       the shipped cover maker (pms_thumb.h's thumb_make, a 512 x 512 icon) over and over on its own thread, as
       thumb_worker runs it, while three packs are put in place by their own jobs */
    {
        char why[40] = {0}, zr[900], sr[900], bf[900];
        snprintf(sr, sizeof(sr), "%s/src/race.zip", ROOTDIR);
        snprintf(zr, sizeof(zr), "%s/race.zip", pk);
        snprintf(g_cov_png, sizeof(g_cov_png), "/tmp/pms-pm-%d-icon0.png", (int)getpid());
        snprintf(g_cov_ref, sizeof(g_cov_ref), "/tmp/pms-pm-%d-ref.jpg", (int)getpid());
        snprintf(g_cov_jpg, sizeof(g_cov_jpg), "/tmp/pms-pm-%d-cov.jpg", (int)getpid());
        snprintf(q, sizeof(q), "%s/src/icon0.png", ROOTDIR); cp9(q, g_cov_png);
        ok(thumb_make(g_cov_png, g_cov_ref, THUMB_PX, THUMB_QUALITY) == THUMB_OK && !same_file9(g_cov_ref, g_cov_png),
           "(the cover made alone: what every one of them has to be)");
        pthread_t tc;
        pthread_create(&tc, NULL, cover9, NULL);
        while (!g_cov_n) usleep(1000);
        int placed = 0, left = 0, c0 = g_cov_n;
        for (int i = 0; i < 3; i++) {              /* one after the other, the same name each time, with no pause */
            cp9(sr, zr);
            int id = pl_pack_job_start("switchlauncher", zr, SHA_RACE, SPEC9, why, sizeof(why));
            ended9();
            left += exists(zr);
            if (id > 0 && job_is9(JOB_DONE, "installed")) placed++;
            else printf("  (placement %d: %s - %s)\n", i, g_job.why, g_job.msg);
        }
        int during = g_cov_n - c0;
        g_cov_stop = 1;
        pthread_join(tc, NULL);
        snprintf(bf, sizeof(bf), "%s/art/5.bin", dest);
        ok(placed == 3 && during > 0 && !g_cov_bad && fsz9(bf) == 160 * 1024,
           "E7.12: a cover is made while a pack is put in place - every pack is in place and every cover is whole, each waiting its turn");
        if (placed != 3 || g_cov_bad || !during) printf("  (%d of 3 packs, %d covers meanwhile, %d of %d bad)\n", placed, during, g_cov_bad, g_cov_n);
        ok(!left, "E7.12: a pack's zip is gone before its job reads as ended - the next job's zip of the same name is never taken for it");
        unlink(g_cov_png); unlink(g_cov_ref); unlink(g_cov_jpg);
    }

    /* a start clears the pack folder: no row can name a zip yet */
    {
        char lz[900], lp[900], lt[900];
        snprintf(lz, sizeof(lz), "%s/left.zip", pk); cp9(sa, lz);
        snprintf(lp, sizeof(lp), "%s/half.zip.part", pk); put(lp, "half");
        snprintf(lt, sizeof(lt), "%s/readme.txt", pk); put(lt, "keep me");
        pl_pack_sweep();
        ok(!exists(lz) && !exists(lp) && exists(lt), "E7.12: a start clears the pack folder's zips and half downloads, nothing else");
    }
    g_post_req = NULL;
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


# ---- 3.99.5 READING A 4.0.0 PS5: its own payloads.py, out of this repository's history, over the answers
# program 7 wrote. Only its readers are run - parse_console_doc, console_facts, console_have - in a process of their
# own, on a temporary folder and a temporary configuration.
OLD_3995 = os.environ.get("PMS_OLD_3995") or "8401f8a"
OLD_READER = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import payloads as P
it = {"id": "kstuff", "kind": "payload", "platform": "PS5", "file": "kstuff.elf", "asset": "kstuff", "size": 1737080,
      "version": "1.11", "version_from": "file", "shape": "elf", "ours": False, "port": 0, "layer": "jailbreak",
      "have": True, "sha256": "ab" * 32, "repo": "EchoStretch/kstuff-lite", "title": "kstuff"}
out = []
for p in sys.argv[2:]:
    cst = P.parse_console_doc(json.load(open(p, encoding="utf-8")))
    h = P.console_have(it, "PS5", cst, [])
    c = P.console_facts(it, cst, [])
    out.append({"have": h.get("have"), "held": h.get("held"), "newer": bool(h.get("have") and P.newer_than("v1.11", h["have"])),
                "con": dict((k, c[k]) for k in ("version", "version_from", "running", "run_version", "run_sha", "pending",
                                                "copies_differ", "other"))})
print(json.dumps(out))
"""


def old_reads(root, work):
    """What 3.99.5 makes of program 7's documents: (problems, what was done)."""
    git = shutil.which("git")
    ls = subprocess.run([git, "-C", ROOT, "ls-tree", "--name-only", OLD_3995, "companion/"], capture_output=True, text=True) \
        if git else None
    names = [x for x in (ls.stdout if ls else "").split("\n") if x.endswith(".py")]
    if not ls or ls.returncode != 0 or "companion/payloads.py" not in names:
        return [], "SKIP (loud): 3.99.5's own sources (%s) are not in this copy's history" % OLD_3995
    od = os.path.join(work, "old3995")
    os.makedirs(od, exist_ok=True)
    for x in names:
        b = subprocess.run([git, "-C", ROOT, "show", "%s:%s" % (OLD_3995, x)], capture_output=True).stdout
        io.open(os.path.join(od, os.path.basename(x)), "wb").write(b)
    bad, docs = [], []

    def put(name, doc):
        p = os.path.join(od, name + ".json")
        io.open(p, "w", encoding="utf-8").write(json.dumps(doc))
        docs.append((name, p))
    for name in ("nv-ng", "nv-unproven", "nv-lite"):
        d = _doc(root, name, bad)
        if d is None:
            return bad, ""
        put(name, d)
        plain, told = json.loads(json.dumps(d)), json.loads(json.dumps(d))
        for k in ("have", "pm", "ran"):
            for e in plain["state"][k]:                 # as a 3.99.5 PS5 answered: no project, no name of its own
                e.pop("from", None)
                e.pop("nv", None)
            for e in told["state"][k]:                  # as a 4.0.0 PS5 did before the name moved to `nv`
                e["rv"] = e.pop("nv", "") or e["rv"]
        put(name + "/3.99.5's".replace("/", "-").replace("'", ""), plain)
        put(name + "-told", told)
    env = dict(os.environ, PMS_TEST_MODE="1", PMS_CONFIG=os.path.join(od, "config.json"))
    r = subprocess.run([sys.executable, "-I", "-c", OLD_READER, od] + [p for _n, p in docs], capture_output=True, text=True,
                       cwd=od, env=env, timeout=120)
    try:
        got = dict(zip([n for n, _p in docs], json.loads(r.stdout)))
    except ValueError:
        return bad + ["nv: 3.99.5's readers did not run: %s" % (r.stderr or r.stdout)[-600:]], ""
    for name in ("nv-ng", "nv-unproven"):
        g, asit = got[name], got[name + "-3.99.5s"]
        if g["have"] or g["newer"] or g["con"]["version"] or g != asit:
            bad.append("nv: 3.99.5 must read a copy that is not kstuff-lite's as it always did - unnamed, no Update row: "
                       "%s reads %r, a 3.99.5 PS5's own answer %r" % (name, g, asit))
        if not got[name + "-told"]["newer"]:
            bad.append("nv: this check cannot fail - told the number in rv, 3.99.5 offers nothing either (%s)" % name)
    if got["nv-lite"]["have"] != "v1.10" or not got["nv-lite"]["newer"]:
        bad.append("nv: kstuff-lite's own number must reach 3.99.5 as before: %r" % got["nv-lite"])
    return bad, "3.99.5's own readers (%s) over %d answers" % (OLD_3995, len(docs))


def project_tables(text):
    """PL_PROJECT_399 (server.c) has a row for every stem two projects share in the generated header, and each
    names one of that stem's own projects."""
    t = re.search(r"PL_PROJECT_399\[\] = \{(.*?)\n\};", text, re.S)
    rows = dict(re.findall(r'\{\s*"([^"]+)",\s*"([^"]+)"\s*\}', t.group(1))) if t else {}
    hdr = io.open(VERSIONS_H, encoding="utf-8", errors="replace").read()
    p = re.search(r"PAYLOAD_PROJECTS\[\][^=]*= \{(.*?)\n\};", hdr, re.S)
    fam = {}
    for stem, frm in re.findall(r'\{\s*"([^"]*)",\s*"([^"]*)"', p.group(1) if p else ""):
        if stem:
            fam.setdefault(stem, []).append(frm)
    bad = []
    if not fam or not rows:
        bad.append("nv: the two project tables were not found (%d shared stem(s), %d row(s))" % (len(fam), len(rows)))
    for stem, froms in sorted(fam.items()):
        if rows.get(stem) not in froms:
            bad.append("nv: PL_PROJECT_399 needs a row for %s, the project 3.99.5 knows under that stem (one of %s)"
                       % (stem, ", ".join(froms)))
    return bad


def program9_text(body2, load2, helpers, root):
    """Program 9's source, with the zips it uses written into `root`/src and their sha256 defined."""
    os.makedirs(os.path.join(root, "src"), exist_ok=True)
    defs = []
    text = io.open(SRC, encoding="utf-8", errors="replace").read()
    claim, how = claimers(text, text.split("\n"))
    if claim is None:
        return '#error "%s"\n' % how.replace('"', "'")
    # a worker's thread that the console refuses, when a check asks for that
    spawn = "    int rc = test_pthread_create(&th, &at, fn, arg);\n"
    if body2.count(spawn) != 1:
        return '#error "pl_spawn is not where this test reads it"\n'
    body2 = body2.replace(spawn, "    int rc = g_no_thread9 ? EAGAIN : test_pthread_create(&th, &at, fn, arg);\n")
    # a pack's map names its folders as the console does - "/" is moved by ZP_FS_ROOT, not in the rule's text -
    # so the list of our own folders it is held to is left as the console has it too
    body2 = body2.replace('#define PL_PACK_PROTECT  ROOTDIR "', '#define PL_PACK_PROTECT  "')
    io.open(os.path.join(root, "src", "icon0.png"), "wb").write(cover_png())
    for name, data in pack_zips().items():
        io.open(os.path.join(root, "src", name), "wb").write(data)
        key = name[:-4].replace("-", "_").upper()                      # PACK_A, PACK_B, PACK_TWO
        defs.append('#define SHA_%s "%s"' % (key, hashlib.sha256(data).hexdigest()))
    return (PRELUDE + prelude2() + "\nstatic int g_no_thread9;\n" + body2 + "\n" + load2 + "\n" + claim + "\n" +
            helpers + "\n" + "\n".join(defs) +
            "\n" + DRIVER9)


def source_checks9(lines):
    """What program 9 cannot run: the start clears the pack folder (pl_startup), and apply hands a marked
    action=pack to the pack lane before anything else it does."""
    bad = []
    st = re.sub(r"/\*.*?\*/", "", defn(lines, "pl_startup") or "", flags=re.S)
    if "pl_pack_sweep();" not in st:
        bad.append("E7.12: pl_startup must clear the pack folder (pl_pack_sweep) - a pack's zip waits only in this "
                   "process's deferred table, which a start empties")
    ap = re.sub(r"/\*.*?\*/", "", defn(lines, "pl_route_apply") or "", flags=re.S)
    if not re.search(r"\)\s*\{\s*if \(pl_action_asked\(rawpath, \"pack\"\)\) \{\s*pl_apply_pack\(fd, rawpath\);\s*return;", ap):
        bad.append("E7.12: pl_route_apply must hand a marked action=pack to pl_apply_pack before anything else it does")
    return bad


def check_docs9(root):
    """The E7.2 / E7.3 documents program 9 wrote, parsed as JSON."""
    bad = []
    d90 = _doc(root, "w3c-pm90", bad)
    d101 = _doc(root, "w3c-pm101", bad)
    drp = _doc(root, "w3c-repo", bad)
    r101 = _doc(root, "w3c-repo101", bad)
    if d90 is not None:
        pm = [e for e in d90["state"]["pm"] if str(e.get("slot", "")).startswith("w3c-s")]
        if len(pm) != 90 or "truncated" in d90:
            bad.append("E7.2: 90 slots - %d listed, truncated %r" % (len(pm), d90.get("truncated")))
    if d101 is not None:
        pm = [e for e in d101["state"]["pm"] if str(e.get("slot", "")).startswith("w3c-s")]
        if len(pm) != 96 or "pm" not in (d101.get("truncated") or []):
            bad.append("E7.2: 101 slots - %d listed, truncated %r (96 and \"pm\" wanted)" % (len(pm), d101.get("truncated")))
    if r101 is not None and (len(r101["state"]["pm_repo"]), r101.get("truncated")) != (96, ["pm_repo"]):
        bad.append("E7.3: 101 repository copies - %d listed, truncated %r (96 and \"pm_repo\" wanted)"
                   % (len(r101["state"]["pm_repo"]), r101.get("truncated")))
    if drp is not None:
        rows = {e.get("slot"): e for e in drp["state"]["pm_repo"]}
        el = rows.get("repo/elfldr@e8cce5d1", {})
        # the fields of a state.pm row, then the record's two - and no `kind`, which no reader of this list needs
        want = ["n", "slot", "f", "layout", "primary", "s", "m", "sha", "rv", "vf", "from", "version", "checksum"]
        if not (list(el) == want and el.get("version") == "v0.28" and el.get("primary") is False and
                el.get("checksum") == "66968bae6159d8fb06125fcd43fb99cf64d6bfdf730c70f37a6f5d056ff63458" and
                el.get("n") == "elfldr" and el.get("layout") == 2):
            bad.append("E7.3: the elfldr repository row is %r" % (el,))
        pm = drp["state"]["pm"]
        if not ([e.get("slot") for e in pm] == ["kstuff"] and pm[0].get("primary") is True and
                rows.get("repo/kstuff@e8cce5d1", {}).get("primary") is False):
            bad.append("E7.3: state.pm must hold kstuff's local slot alone, primary, its repository row elsewhere and not "
                       "primary: %r / %r" % (pm, rows.get("repo/kstuff@e8cce5d1")))
    return bad


# ---- THE REPOSITORY COPIES, READ (E7.3): the answer program 9 wrote, through the PC's reader and the page's - this
# version's, and 3.99.5's out of this repository's history. Two answers are compared with it: `bare`, the same one
# without the new list - all that a 3.99.5 console would have said of them - and `mixed`, with those rows among
# state.pm's marked kind "repo", as a 4.0.0 console sent them before they had a list of their own.
REPO_ITEMS = [
    {"id": "onionhen", "kind": "payload", "platform": "PS5", "file": "OnionHEN.elf", "asset": "onionhen", "size": 4675888,
     "version": "v0.9.0-beta2", "version_from": "release", "shape": "elf", "ours": False, "port": 0, "layer": "jailbreak",
     "have": True, "sha256": "ab" * 32, "repo": "aydencharles/onionHEN", "title": "OnionHEN"},
    {"id": "nanodns", "kind": "payload", "platform": "PS5", "file": "nanodns.elf", "asset": "nanodns", "size": 132352,
     "version": "0.4", "version_from": "release", "shape": "elf", "ours": False, "port": 53, "have": True,
     "sha256": "cd" * 32, "repo": "drakmor/nanoDNS", "title": "nanodns"},
    {"id": "kstuff", "kind": "payload", "platform": "PS5", "file": "kstuff.elf", "asset": "kstuff", "size": 1737080,
     "version": "1.11", "version_from": "file", "shape": "elf", "ours": False, "port": 0, "layer": "jailbreak",
     "have": True, "sha256": "ef" * 32, "repo": "EchoStretch/kstuff-lite", "title": "kstuff"}]
REPO_CON = ("version", "version_from", "held", "running", "run_version", "pending", "copies_differ", "other", "pb", "pm",
            "pm_repo")
REPO_PY = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import payloads as P
feed = json.load(open(sys.argv[2], encoding="utf-8"))
out = {}
for name, doc in feed["docs"]:
    cst = P.parse_console_doc(doc)
    out[name] = {}
    for it in feed["items"]:
        c = P.console_facts(it, cst, [])
        t = P._write_target(cst["pm"].get(P.item_stem(it)) or [])
        out[name][it["id"]] = {"have": P.console_have(it, "PS5", cst, []).get("have"), "deliver": (t or {}).get("f") or "",
                               "con": dict((k, c.get(k)) for k in feed["con"])}
print(json.dumps(out))
"""
REPO_JS = r"""
var out={};
F.docs.forEach(function(d){
  out[d[0]]={};
  F.items.forEach(function(it){
    var c=phbConsoleFacts(it,JSON.parse(JSON.stringify(d[1])),[],false), r={};
    F.con.forEach(function(k){ r[k]=(c[k]===undefined)?null:c[k]; });
    out[d[0]][it.id]={con:r};
  });
});
console.log(JSON.stringify(out));
"""


def repo_reads(root, work):
    """Both readers, of this version and of 3.99.5, over the repository copies' answer: (problems, what was done)."""
    bad = []
    new = _doc(root, "w3c-repo-named", bad)
    if new is None:
        return bad, ""
    bare, mixed = json.loads(json.dumps(new)), json.loads(json.dumps(new))
    bare["state"].pop("pm_repo", None)
    mixed["state"]["pm"] += [dict(e, kind="repo") for e in mixed["state"].pop("pm_repo", [])]
    feed = {"docs": [["new", new], ["bare", bare], ["mixed", mixed]], "items": REPO_ITEMS, "con": REPO_CON}
    rd = os.path.join(work, "repo-reads")
    os.makedirs(rd, exist_ok=True)
    fj = os.path.join(rd, "feed.json")
    io.open(fj, "w", encoding="utf-8").write(json.dumps(feed))
    env = dict(os.environ, PMS_TEST_MODE="1", PMS_CONFIG=os.path.join(rd, "config.json"))

    def run(cmd, what):
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=rd, env=env, timeout=120)
        try:
            return json.loads(r.stdout)
        except ValueError:
            bad.append("E7.3: %s did not read the answer: %s" % (what, (r.stderr or r.stdout)[-600:]))

    def read_all(companion, page, what):
        """(the PC's reader, the page's) over the three answers; the page's is None with no node on this PC."""
        py = run([sys.executable, "-I", "-B", "-c", REPO_PY, companion, fj], what + " PC's reader")
        if not shutil.which("node"):
            return py, None
        import test_console_facts as F                              # its lifter and the page's surroundings
        # every function of the page the con block can reach, the ones an older page does not have left out
        js = [F.jsfn(page, f) for f in F.NODE_FUNCS] + re.findall(r"\bvar\s+(?:%s)\s*=\s*\[[^\]]*\]\s*;"
                                                                 % "|".join(F.PAGE_LISTS), page)
        jp = os.path.join(rd, "page.js")
        io.open(jp, "w", encoding="utf-8").write(F.NODE_PRELUDE + "\n".join(x for x in js if x) + "\nvar F=" +
                                                 json.dumps(feed) + ";" + REPO_JS)
        return py, run(["node", jp], what + " page's reader")

    got = read_all(os.path.join(ROOT, "companion"), io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read(),
                   "4.0.0: this")
    said = ["this version's PC" + (" and page" if got[1] else "")]
    if not got[1]:
        said.append("SKIP (loud): no node on this PC - the page's readers were not run")
    for lane, g in zip(("PC", "page"), got):
        if not g:
            continue
        o, n, k = (g["new"][x]["con"] for x in ("onionhen", "nanodns", "kstuff"))
        if not (o["pm"] is None and (o["pm_repo"] or {}).get("v") == "v0.9.0" and n["pm"] is None and not n["version"] and
                (n["pm_repo"] or {}).get("v") == "0.4"):
            bad.append("E7.3: this version's %s must say the repository copies of OnionHEN (v0.9.0) and nanodns (0.4), and "
                       "take neither for a slot: %r / %r" % (lane, o, n))
        if not ((k["pm"] or {}).get("primary") is True and k["pm_repo"] is None):
            bad.append("E7.3: ...and kstuff's slot alone, the repository copy being Kstuff-NG's (%s): %r" % (lane, k))
    # 3.99.5
    git = shutil.which("git")

    def show(path):
        r = subprocess.run([git, "-C", ROOT, "show", "%s:%s" % (OLD_3995, path)], capture_output=True)
        return r.stdout if r.returncode == 0 else b""
    ls = subprocess.run([git, "-C", ROOT, "ls-tree", "--name-only", OLD_3995, "companion/"], capture_output=True,
                        text=True).stdout.split("\n") if git else []
    names = [x for x in ls if x.endswith(".py")]
    if "companion/payloads.py" not in names:
        return bad, "; ".join(said + ["SKIP (loud): 3.99.5's own sources (%s) are not in this copy's history" % OLD_3995])
    od = os.path.join(rd, "old3995")
    os.makedirs(od, exist_ok=True)
    for x in names:
        io.open(os.path.join(od, os.path.basename(x)), "wb").write(show(x))
    old = read_all(od, show("web/index.html").decode("utf-8"), "3.99.5's")
    for lane, g in zip(("PC", "page"), old):
        if not g:
            continue
        if g["new"] != g["bare"]:
            bad.append("E7.3: 3.99.5's %s must see what a 3.99.5 console would have said: %r, not %r" % (lane, g["new"], g["bare"]))
        if g["mixed"]["onionhen"] == g["bare"]["onionhen"]:
            bad.append("E7.3: this check cannot fail - with the repository copies among state.pm's rows 3.99.5's %s reads the "
                       "same" % lane)
    if old[0] and (old[0]["new"]["onionhen"]["deliver"] or old[0]["mixed"]["onionhen"]["deliver"] != "onionHEN.elf"):
        bad.append("E7.3: 3.99.5's PC must take no repository copy for the file a delivery is named after: %r, and %r with "
                   "them among the slots" % (old[0]["new"]["onionhen"], old[0]["mixed"]["onionhen"]))
    return bad, "; ".join(said + ["3.99.5's (%s) PC%s" % (OLD_3995, " and page" if old[1] else "")])


def main():
    # FIRST, AND WITHOUT WSL: a console source that calls what the console's libc lacks builds no ELF at all
    # - nothing below compiles against that libc, so nothing below would notice
    libc_bad, libc_n = console_libc_check()
    if libc_bad:
        print("test_pldmgr_c: FAIL")
        for b in libc_bad:
            print("  the console libcs: " + b)
        return 1
    print("  the console libcs: no %s in the code of %d console source(s)" % (", ".join(NOT_IN_CONSOLE_LIBC), libc_n))
    if not shutil.which("wsl"):
        print("SKIP: no WSL here - this gate compiles the payload's POSIX code there")
        return 0
    text = io.open(SRC, encoding="utf-8", errors="replace").read()
    lines = text.split("\n")
    # THE BOOT WRITES ITS LOG THROUGH pb_log_add ONLY: a raw append is how one long tag ran past
    # g_pb_log, and a "log nearly full, break" is how payloads after it were never deployed.
    boot = defn(lines, "payload_bootstrap")
    if boot is None:
        print("FAIL: payload_bootstrap not found in server.c")
        return 1
    if ("g_pb_log + n" in boot or "sizeof(g_pb_log) - " in boot or
            re.search(r"\b(snprintf|sprintf|strcpy|strcat|strncpy|memcpy|memset)\s*\(\s*g_pb_log\b", boot) or
            re.search(r"\bg_pb_log\s*\[[^\]]*\]\s*=", boot)):
        print("FAIL: payload_bootstrap writes g_pb_log by hand - use pb_log_add, which is bounded, "
              "never ends the loop and never overwrites what the keep rule logged")
        return 1
    body1, err = program1(lines)
    if body1 is None:
        print("FAIL: " + err)
        return 1
    body2, err = program2(text, lines)
    if body2 is None:
        print("FAIL: " + err)
        return 1
    load2, err = load_route(text)
    if load2 is None:
        print("FAIL: " + err)
        return 1
    helpers6, err = program6(text, lines)
    if helpers6 is None:
        print("FAIL: " + err)
        return 1
    work = tempfile.mkdtemp(prefix="pms-pm-")
    # PMS_PLDMGR_ONLY=7 runs program 7 (one value pair, PMS_PLDMGR_ONLY_FLAGS="1 0") and program 8 alone - for
    # a perturbation run of the 4.0.0 checks; the gate itself always runs everything
    only = os.environ.get("PMS_PLDMGR_ONLY", "")
    if only == "7":
        try:
            pair = [int(x) for x in os.environ.get("PMS_PLDMGR_ONLY_FLAGS", "1 0").split()]
            helpers7 = DRIVER2.split(HELPERS_END7)
            root7 = os.path.join(work, "root7")
            os.makedirs(os.path.join(root7, "data"))
            rc7, out7 = run_c(work, "t7.c", PRELUDE + prelude2() + "\n" + body2 + "\n" + load2 + "\n" + helpers7[0] +
                              DRIVER7, root7, "-DPLDMGR_SELF_UPDATE=%d -DPLDMGR_HANDOVER_AUTO=%d" % tuple(pair))
            body8, extra8, how8 = program8(lines)
            rc8, out8 = (1, "program 8: " + how8) if body8 is None else run_c(work, "t8.c", body8, work, extra8)
            print(out7[-6000:])
            print(out8[-3000:])
            oldbad, oldsaid = old_reads(root7, work) if rc7 == 0 else ([], "")
            oldbad += project_tables(text)
            print("\n".join([oldsaid] + oldbad))
            good = rc7 == 0 and rc8 == 0 and "0 failure(s)" in out7.splitlines()[-1] and \
                "0 failure(s)" in out8.splitlines()[-1] and not oldbad
            print("test_pldmgr_c (program 7 + 8 only): %s" % ("OK" if good else "FAIL"))
            return 0 if good else 1
        finally:
            shutil.rmtree(work, ignore_errors=True)
    # PMS_PLDMGR_ONLY=9 runs program 9 alone, and PMS_PLDMGR_ONLY=3 program 3 and 5x - for a
    # perturbation run; the gate itself always runs everything
    if only in ("9", "3"):
        try:
            if only == "9":
                helpers9 = DRIVER2.split(HELPERS_END7)
                root9 = os.path.join(work, "root9")
                os.makedirs(os.path.join(root9, "data"))
                rc9, out9 = run_c(work, "t9.c", program9_text(body2, load2, helpers9[0], root9), root9)
                bad9 = check_docs9(root9) + source_checks9(lines)
                reads9, how9 = repo_reads(root9, work)
                bad9 += reads9
                print(out9[-6000:] + "\n  repository copies read by " + how9)
                for b in bad9:
                    print("  " + b)
                good = rc9 == 0 and "0 failure(s)" in (out9.splitlines() or [""])[-1] and not bad9
            else:
                body3, err3 = program3(lines)
                rc3, out3 = (1, err3) if body3 is None else run_c(work, "t3.c", PRELUDE + PRELUDE3 + "\n" + body3 + "\n" + driver3(),
                                                                  work)
                print(out3[-4000:])
                good = rc3 == 0 and "0 failure(s)" in out3.splitlines()[-1]
                for label5, good5, out5x in run_program5x(work, lines):
                    print("%s:\n%s" % (label5, out5x[-3000:]))
                    good = good and good5
            print("test_pldmgr_c (program %s only): %s" % (only, "OK" if good else "FAIL"))
            return 0 if good else 1
        finally:
            shutil.rmtree(work, ignore_errors=True)
    try:
        root1 = os.path.join(work, "root1")
        os.makedirs(os.path.join(root1, "data"))
        rc1, out1 = run_c(work, "t1.c", PRELUDE + "\n" + body1 + "\n" + DRIVER, root1)
        if "command not found" in out1 and "cc" in out1:
            print("SKIP: WSL has no C compiler")
            return 0
        last1 = out1.splitlines()[-1] if out1 else ""
        root2 = os.path.join(work, "root2")
        os.makedirs(os.path.join(root2, "data"))
        rc2, out2 = run_c(work, "t2.c", PRELUDE + prelude2() + "\n" + body2 + "\n" + load2 + "\n" + DRIVER2, root2)
        last2 = out2.splitlines()[-1] if out2 else ""
        bad = []
        if rc1 != 0 or "0 failure(s)" not in last1:
            bad.append("the stager:\n  " + out1[-3000:].replace("\n", "\n  "))
        if rc2 != 0 or "0 failure(s)" not in last2:
            bad.append("the payload facts:\n  " + out2[-4000:].replace("\n", "\n  "))
        docs_bad = check_docs(root2) if rc2 == 0 or os.path.exists(os.path.join(root2, "doc-second.json")) else []
        if docs_bad:
            bad.append("the /api/payloads documents:\n  " + "\n  ".join(docs_bad))
        # PROGRAM 7 (4.0.0): one press finishes an update - under each value of the two switches
        helpers7 = DRIVER2.split(HELPERS_END7)
        last7 = []
        if len(helpers7) != 2:
            bad.append("program 7: DRIVER2 no longer has the helpers it reuses")
        else:
            for su, ha in ((1, 0), (1, 1), (0, 0)):
                tag7 = "%d%d" % (su, ha)
                root7 = os.path.join(work, "root7-" + tag7)
                os.makedirs(os.path.join(root7, "data"))
                rc7, out7 = run_c(work, "t7-%s.c" % tag7,
                                  PRELUDE + prelude2() + "\n" + body2 + "\n" + load2 + "\n" + helpers7[0] + DRIVER7,
                                  root7, "-DPLDMGR_SELF_UPDATE=%d -DPLDMGR_HANDOVER_AUTO=%d" % (su, ha))
                l7 = out7.splitlines()[-1] if out7 else ""
                last7.append("SELF_UPDATE %d / HANDOVER_AUTO %d: %s" % (su, ha, l7))
                if rc7 != 0 or "0 failure(s)" not in l7:
                    bad.append("one press finishes an update (PLDMGR_SELF_UPDATE %d, PLDMGR_HANDOVER_AUTO %d):\n  %s"
                               % (su, ha, out7[-4000:].replace("\n", "\n  ")))
                elif (su, ha) == (1, 0):
                    oldbad, oldsaid = old_reads(root7, work)      # 3.99.5 reading what this console answers
                    last7.append(oldsaid)
                    oldbad += project_tables(text)
                    if oldbad:
                        bad.append("a 3.99.5 PC reading this console:\n  " + "\n  ".join(oldbad))
                    if oldsaid.startswith("SKIP"):
                        print("  " + oldsaid)
        # PROGRAM 9 (4.0.0): Payload Manager's list (96, repository slots) and a data pack on the console's lane
        last9 = ""
        if len(helpers7) == 2:
            root9 = os.path.join(work, "root9")
            os.makedirs(os.path.join(root9, "data"))
            rc9, out9 = run_c(work, "t9.c", program9_text(body2, load2, helpers7[0], root9), root9)
            last9 = out9.splitlines()[-1] if out9 else ""
            if rc9 != 0 or "0 failure(s)" not in last9:
                bad.append("the console lanes (E7.2, E7.3, E7.12 + D6):\n  %s" % out9[-4000:].replace("\n", "\n  "))
            reads9, how9 = repo_reads(root9, work)
            last9 += ", the repository copies read by " + how9
            docs9_bad = check_docs9(root9) + source_checks9(lines) + reads9
            if docs9_bad:
                bad.append("the pack documents:\n  " + "\n  ".join(docs9_bad))
        # PROGRAM 8: the marker reader beside Payload Manager's own
        body8, extra8, how8 = program8(lines)
        if body8 is None:
            bad.append("the marker reader: " + how8)
            last8 = ""
        else:
            root8 = os.path.join(work, "root8")
            os.makedirs(root8)
            rc8, out8 = run_c(work, "t8.c", body8, root8, extra8)
            last8 = (out8.splitlines()[-1] if out8 else "") + " [" + how8 + "]"
            if rc8 != 0 or "0 failure(s)" not in last8:
                bad.append("the marker reader:\n  " + out8[-3000:].replace("\n", "\n  "))
            if "no-real" in how8:
                print("  SKIP (loud): the real Payload Manager 0.6.5 binary is not on this machine "
                      "(PMS_PLDMGR_REAL_065) - its marker was read from the synthetic blobs only")
            if "no-source" in how8:
                print("  SKIP (loud): Payload Manager's own source is not on this machine (PMS_PLDMGR_SRC) - "
                      "the marker reader was not compared with repository_self_update_version_fd")
        body3, err3 = program3(lines)
        if body3 is None:
            bad.append("the PC first: " + err3)
            last3 = ""
        else:
            root3 = os.path.join(work, "root3")
            os.makedirs(os.path.join(root3, "data"))
            rc3, out3 = run_c(work, "t3.c", PRELUDE + PRELUDE3 + "\n" + body3 + "\n" + driver3(), root3)
            last3 = out3.splitlines()[-1] if out3 else ""
            if rc3 != 0 or "0 failure(s)" not in last3:
                bad.append("the PC first (E7):\n  " + out3[-3000:].replace("\n", "\n  "))
        body3b, err3b = program3b(lines)
        if body3b is None:
            bad.append("the PC first, on the PS5's own PC table: " + err3b)
            last3b = ""
        else:
            root3b = os.path.join(work, "root3b")
            os.makedirs(os.path.join(root3b, "data"))
            rc3b, out3b = run_c(work, "t3b.c", PRELUDE + PRELUDE3B + PRELUDE3_NET + "\n" + body3b + "\n" + DRIVER3B,
                                root3b)
            last3b = out3b.splitlines()[-1] if out3b else ""
            if rc3b != 0 or "0 failure(s)" not in last3b:
                bad.append("the PC first, on the PS5's own PC table (E7):\n  " + out3b[-3000:].replace("\n", "\n  "))
            docs3b_bad = check_docs3b(root3b)
            if docs3b_bad:
                bad.append("the PC replies (/api/network, /api/pcs, /api/companion, /api/sources):\n  " +
                           "\n  ".join(docs3b_bad))
        body4, err4 = program4(lines)
        if body4 is None:
            bad.append("fetch's pm= under the real tables: " + err4)
            last4 = ""
        else:
            root4 = os.path.join(work, "root4")
            os.makedirs(os.path.join(root4, "data"))
            rc4, out4 = run_c(work, "t4.c", PRELUDE + "\n" + body4 + "\n" + DRIVER4, root4)
            last4 = out4.splitlines()[-1] if out4 else ""
            if rc4 != 0 or "0 failure(s)" not in last4:
                bad.append("fetch's pm= under the real tables:\n  " + out4[-3000:].replace("\n", "\n  "))
        # PROGRAM 5: the HTTPS lane's words, as each console builds its copy
        last5, said5 = {}, {}
        try:
            gl_lines = io.open(GITHUB_LANE, encoding="utf-8", errors="replace").read().split("\n")
        except OSError as e:
            gl_lines = None
            bad.append("the HTTPS lane's words: github_lane.h could not be read: %s" % e)
        for label, src_lines, extra, cname in (("server.c (PS5)", lines, "", "t5.c"),
                                               ("github_lane.h (PS4)", gl_lines, "-DPMS_TLS_KEEP=1", "t5g.c")):
            if src_lines is None:
                continue
            body5, err5 = program5(src_lines, label)
            if body5 is None:
                bad.append("the HTTPS lane's words: " + err5)
                continue
            root5 = os.path.join(work, "root5-" + cname[:-2])
            os.makedirs(os.path.join(root5, "data"))
            rc5, out5 = run_c(work, cname, PRELUDE + "\n" + body5 + "\n" + DRIVER5, root5, extra)
            tail = [x for x in out5.splitlines() if not x.startswith("SAID\t")]
            last5[label] = tail[-1] if tail else ""
            said5[label] = words5(out5)
            if rc5 != 0 or "0 failure(s)" not in last5[label]:
                bad.append("the HTTPS lane's words, %s:\n  " % label + "\n  ".join(tail)[-3000:])
        # PROGRAM 5x (4.0.0, E7.5): each console's download held to the size a direct source's catalogue lists, and
        # what its readers make of a reply that dropped
        last5x = []
        for label5, good5, out5x in run_program5x(work, lines):
            last5x.append("%s %s" % (label5, out5x.splitlines()[-1] if out5x else ""))
            if not good5:
                bad.append("the lane over a far end that resumes and drops, %s:\n  %s"
                           % (label5, out5x[-3000:].replace("\n", "\n  ")))
        # every sentence on the house style, by tools/message_report.py's own rules, and the two
        # consoles saying the same ones
        try:
            import message_report as MR                              # noqa: E402
            rows = [{"text": s, "who": "shop ELF", "file": lb, "line": 0, "where": "%s %s" % (ln_, st_)}
                    for lb, ws in said5.items() for ln_, st_, s in ws]
            for r_, why in MR.lint(rows):
                bad.append("the HTTPS lane's words: %s, %s says %r - %s" % (r_["file"], r_["where"], r_["text"], why))
            for lb, ws in said5.items():
                for ln_, st_, s in ws:
                    if re.search(r"0x[0-9A-Fa-f]", s) or not s:
                        bad.append("the HTTPS lane's words: %s, %s %s says %r" % (lb, ln_, st_, s))
        except Exception as e:                                          # noqa: BLE001 - said, not swallowed
            bad.append("the HTTPS lane's words could not be linted: %r" % e)
        if len(said5) == 2:
            a5, b5 = list(said5.values())
            if a5 != b5 or not a5:
                bad.append("the HTTPS lane's words: the two consoles say different things:\n  %r\n  %r" % (a5, b5))
        n5 = len(next(iter(said5.values()))) if said5 else 0
        # PROGRAM 6: the family helpers under both header shapes, -Wall -Werror
        res6 = run_program6(work, helpers6)
        for label6, good6, out6 in res6:
            if not good6:
                bad.append("the family helpers against %s (-Wall -Werror):\n  %s"
                           % (label6, out6[-2000:].replace("\n", "\n  ")))
        last6 = "%d header shape(s) clean" % sum(1 for _, g6, _ in res6 if g6)
        # THE PLAIN-HTTP LANE'S WORDS (the PS5's http_download, which no program here runs): every error
        # it writes is a word of the TLS lane's table or a sentence that says what to do, on the house
        # style, and none of the raw shapes it wrote before 3.99.5 is left
        hd = defn(lines, "http_download") or ""
        hd = re.sub(r"/\*.*?\*/", "", hd, flags=re.S)
        writes = re.findall(r"snprintf\(err, errsz,(.*?)\);", hd, flags=re.S)
        # what reaches `err`, not what the log says beside it
        old_shapes = [s for s in ("server returned HTTP", "short transfer", "disk full", "out of memory",
                                  "no HTTP response headers", "cannot reach %s:%d", "cannot write %s")
                      if any(s in w for w in writes)]
        own = []
        for w in writes:
            w = w.strip()
            if re.match(r'^"%s",\s*https_fail_words\(', w):
                continue
            lits = re.findall(r'"((?:[^"\\]|\\.)*)"', w)
            s = "".join(lits).replace("%.64s", "10.0.0.5").replace("%lld", "1234")
            own.append(s)
        if not hd or old_shapes or len(writes) < 8:
            bad.append("the plain-http lane's words: http_download %s" %
                       ("was not found" if not hd else "still writes %r" % old_shapes if old_shapes
                        else "writes only %d error(s) - the reader lost its place" % len(writes)))
        try:
            import message_report as MR2                             # noqa: E402
            rows2 = [{"text": s, "who": "shop ELF", "file": "server.c", "line": 0, "where": "http_download"}
                     for s in own]
            for r_, why in MR2.lint(rows2):
                bad.append("the plain-http lane's words: %r - %s" % (r_["text"], why))
        except Exception as e:                                          # noqa: BLE001 - said, not swallowed
            bad.append("the plain-http lane's words could not be linted: %r" % e)
        for s in own:
            if s in ("only http:// and https:// URLs are supported", "canceled"):
                continue
            if " - " not in s or re.search(r"0x[0-9A-Fa-f]|%[a-z]", s):
                bad.append("the plain-http lane's words: %r does not say what to do in plain words" % s)
        if bad:
            print("test_pldmgr_c: FAIL")
            for b in bad:
                print("  " + b)
            return 1
        print("test_pldmgr_c: OK (stager: %s; payload facts: %s; documents: parsed and checked; the PC first: %s; "
              "the PC first on the PS5's table: %s, its replies parsed and checked; fetch's pm= under the real "
              "tables: %s; the HTTPS lane's words: PS5 %s, PS4 %s, %d sentence(s) each, linted and the same; "
              "the family helpers with and without D2's tables: %s; one press finishes an update: %s; the "
              "marker reader: %s; the console lanes: %s; the catalogue size check: %s)"
              % (last1, last2, last3, last3b, last4, last5.get("server.c (PS5)", ""),
                 last5.get("github_lane.h (PS4)", ""), n5, last6, "; ".join(last7), last8, last9, "; ".join(last5x)))
        return 0
    finally:
        # PMS_PLDMGR_KEEP=1 leaves the folder and the documents for a person to read
        if os.environ.get("PMS_PLDMGR_KEEP"):
            print("kept: " + work)
        else:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
