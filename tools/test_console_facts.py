# -*- coding: utf-8 -*-
"""The con block - what one console holds and runs - computed twice and held equal (CONTRACT A7).

    python tools/test_console_facts.py                  # both halves, the queries, the table
    python tools/test_console_facts.py --fixture-only   # only that the table itself is sound
    python tools/test_console_facts.py --py             # the companion's half alone
    python tools/test_console_facts.py --node           # the page's half alone
    python tools/test_console_facts.py --console        # the queries and the PS5's own half alone

WHY. The owner's first point was "different versions in each window". The PC lane names a
console's payloads with payloads.console_facts, a console-served page with phbConsoleFacts; given
the same console answer they must say the same thing, or two windows disagree by construction. So
every case of tools/fixtures/console_facts_cases.json goes through both on the SAME inputs, and:

  * the two `con` blocks are equal, every field but pc_ahead, pc_behind, answered, age_s and the
    caller's own `console` (the fleet id);
  * every field the case's `expect` names has exactly that value - written by hand from the
    contract, so this checks both halves against the contract, not only against each other;
  * the tile line (phbTileLine) reads what `tile` says, and on the PC lane what `tile_pc` says -
    there the con it reads is the PC LANE'S OWN (payloads.console_facts, through JSON, as the PC
    sends it), carrying pc_ahead / pc_behind (A6), and it.pc only gives the number of a newer copy (`tag`);
  * no tile of a console that answered says which machine holds a copy, in any window;
  * on EVERY case the tile line drawn from the PC lane's con is the console lane's, word for word
    (pc_ahead / pc_behind aside): "different versions in each window" is a tile that reads
    something the con block does not carry, which equal con blocks alone cannot see;
  * payloads.console_have().have equals con.version whenever that is not "" and not the folder's;
  * `same_boot`: a ran record is of this boot when the two marks are at most 120 s apart, on both lanes;
  * `started`: one that leaves nothing to look for shows the version that was started, not the slot's;
  * `works`: payloads.works and the page's phbWorks give one answer for every kind of evidence and for
    every con block of the table, and the word on the tile is that answer too;
  * the ?stems= / ?ports= queries are the same string from both lanes, on the rows each lane
    really has (the PC's live rows against the baked rows of the same fixture folder), the real
    catalogue's PS5 query holds every payload and helper run stem, and the PS4 query asks for TCP
    ports only - never a UDP service's, never ours;
  * THE THREE ENDS OF ?stems= (4.0.0, CONTRACT E7.1): `stems_query` of the table - the longest prefix of
    the ordered list within 48 stems and 800 bytes - is what the PC builds, what the page builds, and
    what the PS5 asks about. The console's end is server.c's OWN code: request_target with the accept
    loop's own buffer, then pl_payloads_reply whole, compiled in WSL on the same lifted code and stubs
    tools/test_pldmgr_c.py runs. Every stem the two lanes send comes back in live_asked; a 49th does not;
  * what a 4.0.0 console adds for these facts, on the same compiled code: an installed data pack's own
    version in state.vfile (E7.12), the list a pack may never replace (PAYLOAD_PACK_PROTECT), and the
    format the USB lister gives an image (B3, H32).

The legacy section of tools/fixtures/update_rows_cases.json (its cases_3995 rows with `expect_con`,
CONTRACT A7.L) runs through both halves too. The three literal lists are read out of the page,
never declared here.

A half that does not exist yet FAILS, by name: a check that passes because there was nothing to
check is how a broken lane ships. No console is contacted - the PC half is served the case's own
answer in place of the network.

PMS_FACTS_PAGE, PMS_FACTS_COMPANION, PMS_FACTS_SERVER_C and PMS_FACTS_CASES point this test at an edited
copy of the page, of the companion folder, of server.c and of the table - for perturbation runs only.
"""
# WHAT EACH 4.0.0 CHECK WAS WATCHED RED ON (2026-12-02), every edit made on a copy:
# PERTURBED: [page] the PC's newer copy has no number (con.pc_ahead not read), or not while one waits on the console -> "tile_pc smp-staged-pc-ahead: tag"; not read at all -> "...ps5sx2-note-pc-ahead: tag" + three more
# PERTURBED: [page] a payload that console does not have reads "Not running" -> "tile hyperhen-offer-not-held: word" + 20 more; one that Payload Manager's own repository has reads "Not on the PS5 yet" -> "tile e73-repo-only: word"
# PERTURBED: [page] the tile names the PC's newer copy as the PC's (phb_on_pc) -> "tile_pc ps5sx2-note-pc-ahead: sub" + "no tile of a console that answered says which machine holds a copy"
# PERTURBED: [payloads.py] takes_over says no; says yes both ways -> "PC lane with its family d2-ret-lite-slot-runs: other_project"; "...d2-ret-never-the-other-way: other_project" + "kstuff-lite retired: in every state of a shared slot"
# PERTURBED: [payloads.py], [page] a slot the autoload list does not name is what runs -> "...d2-ret-lite-slot-not-in-the-list: running" + "...d2-auto-slot-not-in-the-list: running"; repository copies not looked at -> "...d2-auto-repository-lite", "...d2-auto-repository-ng"
# PERTURBED: [payloads.py] a repository copy the list does not name taken for one that started -> "...d2-auto-repository-not-started"; the slot's copy said to wait behind one -> "...d2-auto-repository-lite: pending"
# PERTURBED: [server.c] PL_STEMS_MAX 16 (3.99.5's) -> "PS5: the PS5 asks about every stem of e71-real-4.0.0-ps5-stems" + "PS5: the PS5 asks about every stem of e71-count-cap-48" + "PS5: the PS5 takes the 48 longest stems there are" + "PS5: the PS5 takes the shipped catalogue's own question" + "PS5: ...and the last of them, which runs, is found running (q-e71-count-cap-48)"
# PERTURBED: [server.c] PL_STEMS_MAX 64 -> "PS5: the PS5 holds 48 stems and no more: the 49th of e71-count-cap-48" + "PS5: ...and nothing is called running that was not asked about (all-e71-count-cap-48)"
# PERTURBED: [server.c] live_x's room 1 KB, or live's -> "PS5: forty-eight asked payloads and the bundle all run..."
# PERTURBED: [server.c] PL_TIDS_MAX 15, or a list of fifteen apps_st rows -> "PS5: sixteen titles asked about, all installed..."
# PERTURBED: [payloads.py] a name in `nv` not read (_named_rows), [page] likewise -> "PC lane / console lane d2-ng-named-in-nv: version" + "run_version" + "version_from", "both lanes give d2-ng-named-in-nv the same con"
# PERTURBED: [server.c] a word over 63 characters cut instead of skipped -> "PS5: a longer one is skipped, never cut" + "PS5: ...and nothing is called running that was not asked about (w64)"
# PERTURBED: [server.c] the word's room 60 -> "PS5: a stem of 63 characters is asked about whole"
# PERTURBED: [server.c] the accept loop's target buffer 2048 -> "PS5: ...and one of 1024 is refused"
# PERTURBED: [server.c] the accept loop's target buffer 512 -> "PS5: a request target of 1023 bytes is answered" + "the page's longest question about the shipped catalogue fits" + "PS5: the PS5 asks about every stem of e71-byte-cap-800"
# PERTURBED: [server.c] live_asked holds 32 rows -> "PS5: the PS5 asks about every stem of e71-count-cap-48" + "PS5: the PS5 takes the 48 longest stems there are"
# PERTURBED: [server.c] only the first sixteen stems looked up -> "PS5: ...and the last of them, which runs, is found running (q-e71-count-cap-48)" + "PS5: ...and the last of them, which runs, is found running (lane-longest)"
# PERTURBED: [server.c] the question's reader renamed (the program does not build) -> "the PS5's own half compiles and runs"
# PERTURBED: [server.c] pl_pack_protect not where it is looked for -> "server.c's question reader, its reply and its pack lane are found"
# PERTURBED: [server.c] lib_image_format asks .ffpfsc before .ffpfs (the tree before this wave) -> "PS5: the USB lister: a .ffpkg whose bytes are a plain PFS image reads FFPFS" + "PS5: the USB lister: ...and so does a .exfat"
# PERTURBED: [server.c] the extension's own rule not asked first -> "PS5: the USB lister: a .ffpfsc is judged by its own rule first" + "PS5: the USB lister: ...its own extension's rule before any other" + "PS5: the USB lister: ...and the same bytes named .ffpfsc are FFPFSC"
# PERTURBED: [server.c] only the extension's own rule asked -> "PS5: the USB lister: only PFSC at its start" + "PS5: the USB lister: bytes beat a wrong name"
# PERTURBED: [server.c] the extension alone names the format -> "PS5: the USB lister: a file with no image magic reads no format"
# PERTURBED: [server.c] the other formats asked before the extension's own -> "PS5: the USB lister: a .ffpfsc is judged by its own rule first" + "PS5: the USB lister: ...and the same bytes named .ffpfs read FFPFS" + "PS5: the USB lister: ...its own extension's rule before any other"
# PERTURBED: [server.c] .ffpkg's rule never asked -> "PS5: the USB lister: a .ffpkg with its own magic is FFPKG"
# PERTURBED: [server.c] the reply does not read the packs -> "PS5: E7.12: once a pack is in place, state.vfile says its version"
# PERTURBED: [server.c] where a pack was put is not remembered -> "PS5: E7.12: once a pack is in place, state.vfile says its version"
# PERTURBED: [server.c] the version remembered from the first answer -> "PS5: E7.12: ...the folder as it is NOW" + "PS5: E7.12: ...and a pack whose folder was removed is not reported"
# PERTURBED: [server.c] a version of any length reported -> "PS5: E7.12: ...a version over 64 bytes is no version"
# PERTURBED: [server.c] a version with control bytes reported -> "PS5: E7.12: ...nor is one that is not printable text"
# PERTURBED: [server.c] a half-written record read -> "PS5: E7.12: a half-written record, a cut line and a folder no pack may go in"
# PERTURBED: [server.c] a record with no line end read -> "PS5: E7.12: a half-written record, a cut line and a folder no pack may go in"
# PERTURBED: [server.c] any folder a record names read -> "PS5: E7.12: a half-written record, a cut line and a folder no pack may go in"
# PERTURBED: [server.c] the start's sweep leaves a half-written record -> "PS5: E7.12: the start's sweep clears a half-written record"
# PERTURBED: [server.c] the start's sweep clears the records too -> "PS5: E7.12: the start's sweep clears a half-written record"
# PERTURBED: [server.c] a row invented when no pack was placed -> "PS5: E7.12: no pack was ever put in place"
# PERTURBED: [server.c] the ask is held to our own folders only -> "PS5: E7.12: a map onto a folder PAYLOAD_PACK_PROTECT names is refused" + "PS5: E7.12: ...and one that HOLDS such a folder"
# PERTURBED: [server.c] the pack's job is held to our own folders only -> "PS5: E7.12: the pack's own job is held to the whole list too"
# PERTURBED: [server.c] our own folders left out of the list -> "PS5: pl_pack_protect is ours and every row of PAYLOAD_PACK_PROTECT, whole - with an array of strings" + "with rows whose first field is the string"
# PERTURBED: [server.c] the table's last row left out -> "PS5: pl_pack_protect is ours and every row of PAYLOAD_PACK_PROTECT, whole - with an array of strings" + "PS5: E7.12: the pack's own job is held to the whole list too"
# PERTURBED: [server.c] no room for the list: our own folders alone answered -> "PS5: ...a heap with no room gives no list at all"
# PERTURBED: [server.c] a header with no table protects nothing -> "PS5: pl_pack_protect is ours and every row of PAYLOAD_PACK_PROTECT, whole - with no table"
# PERTURBED: [server.c] a pack inside a named folder refused -> "PS5: E7.12: ...and a pack INSIDE a named folder"
# PERTURBED: [page] a copy with no `from` at all is nobody's question (=== "") -> "family: both lanes give d2-old-console-no-from the same con" + "page with its family d2-old-console-no-from: other_project"
# PERTURBED: [payloads.py] other_project_of asks for an empty `from` -> "family: both lanes give d2-old-console-no-from the same con"
# PERTURBED: [payloads.py] family_named names nothing -> "PC lane with its family d2-3995-ng-slot-lite: other_project" + "PC lane with its family d2-3995-ng-slot-ng: version"
# PERTURBED: [payloads.py] family_named gives no version -> "PC lane with its family d2-3995-ng-slot-ng: version"
# PERTURBED: [payloads.py] family_named gives a 4.0.0 console its version too -> "a console that can be taught says its own version"
# PERTURBED: [payloads.py] family_named leaves the ran record alone -> "PC lane with its family d2-3995-swapped-lite: running" + "in every state of a shared slot ..."
# PERTURBED: [payloads.py] family_named leaves this app's folder copy alone -> "...and its tip names each copy with its project (d2-3995-updated-ng)"
# PERTURBED: [payloads.py], [page] the folder copy of a shared stem is whoever asks's -> "family: both lanes give d2-ng-lite-slot the same con" + "in every state of a shared slot ..."
# PERTURBED: [payloads.py], [page] what runs is a reason of the slot's again -> "PC lane d2-lite-staged-ng-runs: version", "console lane d2-lite-staged-ng-runs: version"
# PERTURBED: [payloads.py] this project's own record says nothing -> "PC lane d2-ng-lite-staged-ng-runs: running"
# PERTURBED: [payloads.py] another project's record says nothing -> "PC lane d2-lite-ng-slot-by-sha: running"
# PERTURBED: [payloads.py] nothing waits in the slot behind the one that runs -> "PC lane d2-lite-staged-ng-runs: pending"
# PERTURBED: [payloads.py], [page] a start of the other project this boot is this one's -> "both windows draw the same tile line for d2-lite-slot-ng-ran-and-ended"
# PERTURBED: [payloads.py], [page] nobody to say whose runs reads "not running" -> "PC lane d2-ng-lite-staged-nobody-says: running", "console lane d2-ng-lite-staged-nobody-says: running"
# PERTURBED: [page] the slot's version without its project's name -> "...and its tip names each copy with its project (d2-3995-ng-slot-lite)"
# PERTURBED: [page] "runs in this slot" of one that does not run -> "...and its tile says it (d2-lite-ng-slot-not-running)"
# PERTURBED: [payloads.py] live_query_rest asks nothing more -> "a 3.99.5 PS5 is asked the rest, sixteen at a time"
# PERTURBED: [payloads.py] live_query_rest asks a 4.0.0 console too -> "...and nothing more of one that reads them all"
# PERTURBED: [payloads.py] live_query_rest asks for all the rest at once -> "...forty-eight stems are three questions"
# PERTURBED: [payloads.py] live_merge leaves the kept document alone -> "...and so does the last good answer"
# PERTURBED: [payloads.py] payloads.live_query caps at sixteen (3.99.5's) -> "PC ?stems= e71-real-4.0.0-ps5-stems" + "PC ?stems= e71-count-cap-48" + "PC ?stems= e71-helpers-cut-after-payloads" + "...and on the shipped catalogue" + "the shipped PS5 query asks about every payload and helper run stem" + "the PC's ?stems= with the 48 longest stems"
# PERTURBED: [payloads.py] payloads.live_query has no byte cap -> "PC ?stems= e71-byte-cap-800" + "PC ?stems= e71-801-leaves-the-last-out" + "PC ?stems= e71-prefix-never-best-fit" + "the PC's ?stems= with the 48 longest stems"
# PERTURBED: [payloads.py] payloads.live_query skips a stem that does not fit and goes on -> "PC ?stems= e71-prefix-never-best-fit"
# PERTURBED: [payloads.py] an item with an upstream has no run stem -> "every PS5 payload of the shipped catalogue has a run stem to ask about"
# PERTURBED: [page] phbLiveQuery caps at sixteen (3.99.5's) -> "page ?stems= e71-real-4.0.0-ps5-stems" + "page ?stems= e71-count-cap-48" + "...and on the shipped catalogue" + "the page's ?stems= with the 48 longest stems"
# PERTURBED: [page] phbLiveQuery has no byte cap -> "page ?stems= e71-byte-cap-800" + "page ?stems= e71-801-leaves-the-last-out" + "page ?stems= e71-prefix-never-best-fit" + "the page's ?stems= with the 48 longest stems"
# PERTURBED: [page] phbLiveQuery skips a stem that does not fit and goes on -> "page ?stems= e71-prefix-never-best-fit"
# PERTURBED: [payloads.py] payloads.console_facts ignores the version file -> "PC lane e79-vfile-beats-slot: version" + "PC lane e79-vfile-beats-slot: version_from" + "both lanes give e79-vfile-beats-slot the same con"
# PERTURBED: [payloads.py] payloads.console_facts ignores `installs` -> "PC lane e710-installs-installed: installed" + "PC lane e710-installs-not-installed: installed"
# PERTURBED: [payloads.py] ran_boot from any ran record, its boot ignored -> "PC lane f4-ran-earlier-boot: ran_boot"
# PERTURBED: [payloads.py] one boot only when the two marks are equal -> "PC lane same-boot-one-second-later: ran_boot" + "PC lane same-boot-the-clock-was-set: ran_boot" + "both lanes give same-boot-one-second-earlier the same con"
# PERTURBED: [payloads.py] Payload Manager's own record compared with == -> "PC lane same-boot-pldmgr-one-second: ran_boot"
# PERTURBED: [payloads.py] a record's uptime not asked about -> "PC lane same-boot-uptime-not-reached: ran_boot"
# PERTURBED: [payloads.py] SAME_BOOT_S 600 -> "PC lane same-boot-another-boot: ran_boot"
# PERTURBED: [payloads.py] works() takes any record of this boot -> "PC: works record-of-a-menu" + "PC: works record-of-an-installer" + "PC: works game-closed"
# PERTURBED: [payloads.py] works() takes no record -> "PC: works boot" + "PC: works game"
# PERTURBED: [payloads.py] works() asks no silent console's answer its age -> "PC: works silent-ran"
# PERTURBED: [payloads.py] works() forgets the installer whose app is there -> "PC: works installer-there"
# PERTURBED: [payloads.py] stays_on not asked for the version -> "PC lane started-boot-slot-newer: version" + "PC lane started-game-slot-newer: version_from"
# PERTURBED: [payloads.py] ...nor for what waits (pending) -> "PC lane started-boot-slot-newer: pending" + "PC lane started-boot-slot-newer-autoload: pending"
# PERTURBED: [payloads.py] the running game read after the payload's facts -> "PC lane started-game-slot-newer: version"
# PERTURBED: [payloads.py] "restart it" said of a payload in no catalogue -> "PC lane started-own-slot-newer: pending"
# PERTURBED: [payloads.py] game_now is any game that runs -> "PC lane f4-game-now-other-game: game_now"
# PERTURBED: [payloads.py] payloads.console_facts does not read pm_self -> "PC lane d43-pldmgr-pm-self: run_version" + "PC lane d43-pldmgr-pm-self: version_from" + "PC lane d43-pldmgr-pm-self: pending"
# PERTURBED: [page] phbConsoleFacts ignores the version file -> "console lane e79-vfile-beats-slot: version" + "console lane e79-vfile-beats-slot: version_from"
# PERTURBED: [page] phbConsoleFacts ignores `installs` -> "console lane e710-installs-installed: installed" + "console lane e710-installs-not-installed: installed"
# PERTURBED: [page] ran_boot from any ran record on the page -> "console lane f4-ran-earlier-boot: ran_boot" + "both lanes give f4-ran-earlier-boot the same con"
# PERTURBED: [page] phbSameBoot compares with === -> "console lane same-boot-one-second-later: ran_boot" + "console lane same-boot-pldmgr-one-second: ran_boot"
# PERTURBED: [page] phbSameBoot asks no uptime -> "console lane same-boot-uptime-not-reached: ran_boot"
# PERTURBED: [page] phbWorks takes any record of this boot -> "page: works record-of-a-menu" + "page: works game-closed" + "both lanes agree whether d2-folder-lite-ran-kstuff is at work"
# PERTURBED: [page] phbWorks takes a silent console's last word -> "page: works silent-ran"
# PERTURBED: [page] phbStaysOn not asked for the version -> "console lane started-boot-slot-newer: version" + "tile line started-boot-slot-newer"
# PERTURBED: [page] ...nor for what waits (pending) -> "console lane started-boot-slot-newer: pending"
# PERTURBED: [page] "restart it" said of a payload in no catalogue -> "console lane started-own-slot-newer: pending"
# PERTURBED: [page] the tile's word is chosen by con.running alone again -> "...and the tile's word for boot" + "...and the tile's word for game"
# PERTURBED: [page] the tile's word by the record, whatever stays (3.99.5's layer rule) -> "...and the tile's word for record-of-an-installer"
# PERTURBED: [page] game_now is any game that runs on the page -> "console lane f4-game-now-other-game: game_now"
# PERTURBED: [page] phbAgainWhy says nothing of one that lives in its game -> "tile started-game-slot-newer: sub"
# PERTURBED: [page] phbConsoleFacts does not read pm_self -> "console lane d43-pldmgr-pm-self: run_version" + "console lane d43-pldmgr-pm-self: version_from" + "console lane d43-pldmgr-pm-self: pending"
# PERTURBED: [page] phbConsoleFacts does not read a data pack's row -> "console lane pack-in-place: installed" + "console lane pack-in-place: version" + "console lane pack-in-place: version_from"
# PERTURBED: [page] another item's version file taken for a pack's -> "console lane pack-not-there: installed" + "console lane pack-not-there: version"
# PERTURBED: [page] the page's con block has no game_now -> "the console lane's con block has every field"
# PERTURBED: [the table] no case with a running title -> "the table has ran_boot true and false, and game_now a title and none (F4)"
# PERTURBED: [the table] a stems_query row that states another length -> "stems_query e71-real-4.0.0-ps5-stems states the longest prefix within both caps"
# PERTURBED: [the table] the table's cap is another -> "the table has stems_query: 48 stems, 800 bytes"
# PERTURBED: [the table] no case where the version file beats the slot -> "the table has a version file that beats the version of the copy in Payload Manager's slot (E7.9)"
# PERTURBED: [the table] expect_400 states a field of `expect`'s -> "case f4-ran-boot-game-now: expect_400 states F4's two fields and nothing else"
# PERTURBED: [the table] no d43-pm-self case -> "the table covers every case CONTRACT G2.1 lists"
# PERTURBED: [the table] the version-file case renamed -> "the table's version-file case and the catalogue's data pack are there (E7.12)"
# PERTURBED: [this file] longest_rows gives the shortest stems -> "the 48 longest stems there are do not fit 800 bytes - this check can fail"
# PERTURBED: [payloads.py] a repository copy read as a slot this app writes -> "PC lane e73-repo-beside-the-shop-folder: version" + "PC lane e73-repo-beside-the-slot: copies_differ" + "PC lane e73-repo-only: held"
# PERTURBED: [page] a repository copy read as a slot this app writes -> "console lane e73-repo-beside-the-shop-folder: version" + "console lane e73-repo-beside-the-slot: copies_differ" + "tile e73-repo-beside-the-slot: sub"
# PERTURBED: [payloads.py] a record about other bytes is believed -> "PC lane e73-repo-record-of-other-bytes: pm_repo"
# PERTURBED: [page] a record about other bytes is believed -> "console lane e73-repo-record-of-other-bytes: pm_repo"
# PERTURBED: [payloads.py] whose repository copy it is, not asked -> "PC lane e73-repo-of-another-project: pm_repo" + "PC lane: a repository copy of a stem two projects share"
# PERTURBED: [page] whose repository copy it is, not asked -> "console lane e73-repo-of-another-project: pm_repo" + "console lane: a repository copy of a stem two projects share"
# PERTURBED: [payloads.py] a run of the repository copy's bytes has no name -> "PC lane e73-repo-runs: run_version" + "PC lane e73-repo-runs: version_from"
# PERTURBED: [page] a run of the repository copy's bytes has no name -> "console lane e73-repo-runs: run_version" + "console lane e73-repo-runs: version_from"
# PERTURBED: [page] the tile never says where Payload Manager's own copy is -> "tile e73-repo-only: sub"
# PERTURBED: [page] the tooltip leaves Payload Manager's own copy out -> "tooltip e73-repo-only" + "tooltip e73-repo-beside-the-slot"
# PERTURBED: [page] a pending version that already runs is still pending -> "console lane d43-pldmgr-pending-is-running: pending" + "both lanes give d43-pldmgr-pending-is-running the same con" + "tile d43-pldmgr-pending-is-running: sub"
# PERTURBED: [payloads.py] a pending version that already runs is still pending -> "PC lane d43-pldmgr-pending-is-running: pending"
# PERTURBED: [payloads.py] an app's number only when the console lists it -> "PC lane e710-number-without-the-list: inst_ver"
# PERTURBED: [page] an app's number only when the console lists it -> "console lane e710-number-without-the-list: inst_ver"
# PERTURBED: [page] no app list at all reads not installed -> "console lane e710-no-list-at-all: installed"
# PERTURBED: [page] Payload Manager's own ran record is not read -> "console lane d43-pldmgr-ran-this-boot: ran_boot"
# PERTURBED: [payloads.py] caps.defer is not read -> "PC lane d43-pldmgr-pm-self: defer"
# PERTURBED: [page] caps.defer is not read -> "console lane d43-pldmgr-pm-self: defer"
# PERTURBED: [page] every watched title asked about, whatever the question's length -> "the longest question the page can ask stays under 1000 bytes"
# PERTURBED: [payloads.py] the offer of a file only its user has names no file -> "the console is asked whether LeonidaLoader runs"
# PERTURBED: [payloads.py] the offer of one this app brings names no file -> "the console is asked whether LeonidaLoader runs"
# PERTURBED: [the catalogue] Leonida Menu's row without its file -> "every PS5 payload of the shipped catalogue has a run stem to ask about" + "the console is asked whether LeonidaLoader runs"
# PERTURBED: [page] a copy listed by its file name alone is nobody's -> "console lane copy-named-by-its-file-only: version" + "both lanes give copy-named-by-its-file-only the same con"
# PERTURBED: [payloads.py] folder_copy_of gives the folder copy of a shared stem to whoever asks -> "PC lane with its family d2-folder-lite-ng" + "PC lane with what it has proven d2-folder-3995-ng: held"
# PERTURBED: [payloads.py] ...or one nobody can name -> "PC lane with its family d2-folder-unnamed-kstuff" + "with its family, both lanes give d2-folder-unnamed-kstuff the same con"
# PERTURBED: [payloads.py] a console older than 4.0.0 is not looked up by the sha -> "PC lane with what it has proven d2-folder-3995-kstuff: held"
# PERTURBED: [payloads.py] a process of a shared stem runs for both projects -> "PC lane with its family d2-folder-lite-runs-ng"
# PERTURBED: [payloads.py] ...and any start of it this boot was this item's -> "PC lane with its family d2-folder-lite-ran-ng"
# PERTURBED: [payloads.py] console_have reads the folder copy as the console lists it -> "PC lane with its family d2-folder-lite-beside-the-slot: console_have holds it"
# PERTURBED: [payloads.py] a repository copy nobody names the project of is this payload's -> "PC lane e73-repo-ftpsrv-of-a-namesake: pm_repo" + "PC lane e73-repo-ftpsrv-of-a-namesake-runs: run_version" + "PC lane: a repository copy of a stem two projects share"
# PERTURBED: [payloads.py] the console's own list of repository copies (state.pm_repo) is not read -> "PC lane e73-repo-in-a-list-of-its-own: pm_repo"
# PERTURBED: [payloads.py] Payload Manager's ran record of any boot is this one's -> "PC lane d43-pldmgr-ran-earlier-boot: ran_boot" + "both lanes give d43-pldmgr-ran-earlier-boot the same con"
# PERTURBED: [page] the folder copy of a shared stem is whoever asks's -> "console lane with its family d2-folder-lite-ng" + "with its family, tile d2-folder-lite-ng"
# PERTURBED: [page] ...or one nobody can name -> "console lane with its family d2-folder-unnamed-kstuff"
# PERTURBED: [page] a process of a shared stem runs for both projects -> "console lane with its family d2-folder-lite-runs-ng"
# PERTURBED: [page] ...and any start of it this boot was this item's -> "console lane with its family d2-folder-lite-ran-ng"
# PERTURBED: [page] a repository copy nobody names the project of is this payload's -> "console lane e73-repo-ftpsrv-of-a-namesake: pm_repo" + "tile e73-repo-ftpsrv-of-a-namesake: sub"
# PERTURBED: [page] the console's own list of repository copies is not read -> "console lane e73-repo-in-a-list-of-its-own: pm_repo" + "tooltip e73-repo-in-a-list-of-its-own"
# PERTURBED: [page] Payload Manager's ran record of any boot is this one's -> "console lane d43-pldmgr-ran-earlier-boot: ran_boot"
# WATCHED RED: [payloads.py] _facts_homebrew reading no row of state.vfile for a data pack -> "PC lane pack-in-place: installed" + "PC lane pack-in-place: version" + "both lanes give pack-in-place the same con" + "both windows draw the same tile line for pack-in-place" (green on a copy that reads it)
import atexit
import hashlib
import io
import itertools
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# A COMPANION MODULE IS NEVER IMPORTED ON THE USER'S CONFIGURATION: test mode, and a config of this run's
# own, whatever the environment says (4.0.0, CONTRACT C0.2).
_CFG_DIR = tempfile.mkdtemp(prefix="pms-facts-cfg-")
atexit.register(shutil.rmtree, _CFG_DIR, True)
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
sys.path.insert(0, os.environ.get("PMS_FACTS_COMPANION") or os.path.join(ROOT, "companion"))
import payloads as P                                               # noqa: E402

CASES = os.environ.get("PMS_FACTS_CASES") or os.path.join(HERE, "fixtures", "console_facts_cases.json")
PAGE = os.environ.get("PMS_FACTS_PAGE") or os.path.join(ROOT, "web", "index.html")
SERVER_C = os.environ.get("PMS_FACTS_SERVER_C") or os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
CAT = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")
CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")
UPDATE_ROWS = os.path.join(HERE, "fixtures", "update_rows_cases.json")

# The con fields of CONTRACT A6/A7, and the ones the two lanes may legitimately differ in.
CON_FIELDS = ("console", "console_id", "api", "answered", "age_s", "held", "version",
              "version_from", "running", "run_version", "run_sha", "pending", "restart_needed",
              "installed", "inst_ver", "pb", "pm", "gh", "autoload", "taken", "kept", "fp",
              "copies_differ", "other", "note_stale", "cannot_compare", "job", "pc_ahead",
              "pc_behind",
              # 4.0.0 (CONTRACT D2): the other project's copy that runs under a shared stem's name
              "other_runs",
              # 4.0.0 (CONTRACT F4): started this boot, and the running title when it is one of the
              # item's own - the table states them in `expect_400`
              "ran_boot", "game_now",
              # ...the copy Payload Manager installed from its own repository (E7.3), and whether this
              # console keeps a restart that something holds back (D6)
              "pm_repo", "defer")
NOT_COMPARED = ("pc_ahead", "pc_behind", "answered", "age_s", "console")
# What the table must cover (CONTRACT G2.1's list), by the `covers` tags its cases carry.
MUST_COVER = ("ps4mount-copies", "same-size", "pc-ahead", "cannot-compare", "own-numbers",
              "note-stale-mtime", "param-is-tag-beats-stale", "pc-behind", "ps4-goldhen-port",
              "ps4-ran", "stems-running", "stems-null", "stems-false", "ports-running",
              "omnipad-names", "autoload-inferred", "running-unknown", "running-unnamed",
              "pending-restart", "pending-game", "pending-game-folder-app", "pending-transfer",
              "pending-next-boot", "pending-console", "no-pending-stopped", "never-answered",
              "stale-answer", "ours", "pc-behind-ours", "legacy", "legacy-goldhen-port",
              "offer-held", "phone-placed", "kept-not-installed", "placed", "run-unknown-subs",
              # CONTRACT 0.7 "py (small)" and the integration review: a port-only OmniPad (it names
              # no process, 0.5.2), a canceled job read as ended, the other copy named on both
              # windows, a payload that runs from bytes no longer on the console, a same_size
              # package a length must not find
              "omnipad-port-only", "job-canceled", "other-named", "other-pc-lane",
              "running-no-copy", "same-size-kept",
              # the final gate: OUR item on a PS4 counts only a PS4-named copy (the PS5's build alone,
              # both builds, our build alone); a stem with no copy marked primary has none (A7.1);
              # a shop_version that is not a string, and two TAKEN notes for one title (the fuzz)
              "ours-ps4-ps5-build-only", "ours-ps4-both-builds", "ours-ps4-ps4-build-only",
              "none-marked-primary", "shop-version-not-a-string", "two-taken-notes",
              # ...and A7.3 beside a copy nobody marked: never this app's folder copy's version
              "never-pb-beside-a-copy",
              # 4.0.0: a version file beats the slot's version (E7.9), an app a payload installs (E7.10),
              # started this boot and the game that runs now (F4), Payload Manager's own word (D4.3)
              "e79-vfile", "e710-installs", "f4-facts", "d43-pm-self",
              # ...Payload Manager's own repository copy (E7.3), a console that keeps a held-back restart
              # (D6), and the answers the two lanes gave apart: an app's number without the console's list,
              # no list at all, a pending version that already runs, Payload Manager's own ran record
              "e73-repo", "d6-defer", "e710-number-only", "e710-no-list", "d43-pending-is-running",
              "d43-ran-boot", "copy-by-file-name",
              # ...this app's own folder copy of a stem two projects share (D2), a repository copy that only
              # shares a stem, or is listed apart from the slots (E7.3), a ran record of an earlier boot (F4)
              "d2-folder", "e73-other-project", "e73-own-list", "d43-ran-earlier-boot",
              # ...a project another one took the place of, and what runs when nothing was recorded
              "d2-retired", "d2-boot-copy")
# The page's functions the node half lifts. page-2 extends this list with whatever its two
# functions call (CONTRACT G1: the node half is the page owner's).
NODE_FUNCS = ["phbConsoleFacts", "phbTileLine", "phbStem", "phbRunStem", "phbOursPs4Name",
              # the con block's two text rules, shared with the drawer (Python's strip, note_tag)
              "phbPyStrip", "phbNoteTag", "phbOtherRunsSaid", "phbNextBootSaid", "phbTakesOver",
              # which boot a record is of, and whether the payload is at work (payloads.same_boot, works)
              "phbSameBoot", "phbWorks", "phbWorksWord", "phbStaysOn",
              "phbVerSame", "phbNewer",
              "phbMajorMinor", "phbKeptFor", "phbAppFolder", "phbExplicitRestart",
              "phbRestartWanted", "phbRestartRule", "phbPendingWhy", "phbRestartIn",
              # what Run does with one that is at work, where that is not a restart (payloads.run_again)
              "phbAgainWhy", "phbRunAgain", "phbSameRules", "phbOursRun", "phbCap",
              # ...and what the PC's Queue says it waits for: nothing, in a case that is about one answer
              "phbWaitSaid", "allTasks",
              # what the tile line reads besides the facts: a press still at work on it, the
              # update rows, how long ago the console answered, and - for a tile with no facts
              # at all - whether this PC could fetch the item
              "phbBusyOf", "phbAka", "phbNow", "phbUpsMine", "phbUpFor", "phbAgeText",
              "phbCanFetchFor", "phbHasUpstream", "phbSourceKey",
              # ...and why a file that is never run is not
              "phbNotRun", "phbWhyText",
              # 4.0.2: which build fits the console's firmware - the tile line asks it (phbFwFit)
              "phbFwParse", "phbFwNum", "phbFwStr", "phbFwSpans", "phbFwIn", "phbFwPick", "phbFwVariants", "phbFwAssetIs",
              "phbFwRangeFor", "phbFwVariant", "phbFwOf", "phbFwRangeText", "phbFwBuild", "phbFwBuildName", "phbFw401",
              "phbFwAbove", "phbFwFit", "phbFwWantName", "phbPressConsole"]
# THE FOUR LITERAL LISTS ARE THE PAGE'S OWN (PHB_NEVER_AUTO, PHB_GAME_GUARD, PHB_GOLDHEN_PORTS, PHB_SELF_REPLACING),
# lifted out of web/index.html by _page_vars(). The harness declares none of them: a copy here would
# let the page lose or rename one and still pass on the harness's list.
PAGE_LISTS = ("PHB_NEVER_AUTO", "PHB_GAME_GUARD", "PHB_GOLDHEN_PORTS", "PHB_SELF_REPLACING")
NODE_PRELUDE = r"""
var PHB={console:"",cid:"",busy:{},busyAt:{},busyAka:{},items:[],ups:[],upsFor:"",pcApi:2,pcName:"",
         base:"",consoleVer:"",onConsole:false,conGame:"",conBusy:0,pcBusy:false};
var state={games:[],consoles:[],onConsole:false,serverTasks:[],queue:[]};
function t(k){return k;}
function tsub(k,o){return k;}
"""

fails = []
n = [0]


def ok(cond, what, why=""):
    n[0] += 1
    if not cond:
        fails.append(what)
        print("  FAIL: %s%s" % (what, (" - " + str(why)[:400]) if why else ""))


def jsfn(src, name):
    """One top-level `function name(...) {...}` out of the page, or ""."""
    at = src.find("function %s(" % name)
    if at < 0:
        return ""
    d, j = 0, src.index("{", at)
    for k in range(j, len(src)):
        c = src[k]
        if c == "{":
            d += 1
        elif c == "}":
            d -= 1
            if d == 0:
                return src[at:k + 1]
    return ""


def _page_vars(src):
    """The page's own declarations of the four literal lists. Each one it lacks FAILS by name."""
    out = []
    for name in PAGE_LISTS:
        m = re.search(r"\bvar\s+%s\s*=\s*\[[^\]]*\]\s*;" % name, src)
        ok(bool(m), "the page declares %s itself (CONTRACT \"Words\": one list, every home)" % name)
        if m:
            out.append(m.group(0))
    return "\n".join(out)


def update_rows_legacy(doc=None):
    """The legacy section of tools/fixtures/update_rows_cases.json, as console-facts cases.

    Its rows (cases_3995 with `expect_con`) pin what a 3.99.4 console's con block holds (CONTRACT
    A7.L); both con implementations run them here beside this table's own cases."""
    if doc is None:
        doc = json.load(io.open(UPDATE_ROWS, encoding="utf-8"))
    out = []
    for c in doc.get("cases_3995") or []:
        if not c.get("expect_con"):
            continue
        out.append({"id": "update-rows:%s" % c.get("id"), "what": c.get("what"),
                    "it": c.get("item"), "answer": c.get("answer"),
                    "answered": c.get("answered", c.get("answer") is not None), "age_s": None,
                    "apps": c.get("apps") or [], "pc_busy": False, "expect": c["expect_con"]})
    return out


def pack_cases(doc):
    """An item that is a DATA PACK (`pack_dir`, CONTRACT E7.12: SwitchLauncher's switch-ui folder), on the
    console the table's version-file case describes. It is no title and no payload: the console says it is
    there by the version it reads out of the folder's own manifest, a row of state.vfile under the item's
    id (server.c's pl_pack_vfiles - console_half runs it) - and both lanes read that row."""
    base = next((c for c in doc.get("cases") or [] if c.get("id") == "e79-vfile-beats-slot"), None)
    cur = json.load(io.open(CURATED, encoding="utf-8"))["homebrews"].get("switchlauncher")
    ok(bool(base) and bool((cur or {}).get("pack_dir")),
       "the table's version-file case and the catalogue's data pack are there (E7.12)")
    if not (base and (cur or {}).get("pack_dir")):
        return []
    it = {"id": "switchlauncher", "kind": "homebrew", "platform": "PS5", "title": cur["title"],
          "asset": cur["asset"], "ext": cur["ext"], "pack_dir": cur["pack_dir"], "repo": cur["repo"],
          "have": False}
    out = []
    for cid, rows, want in (
            ("pack-in-place", [{"n": "switchlauncher", "v": "1.005.000"}, {"n": "browserps5", "v": "1.0.0-rc17"}],
             {"installed": True, "version": "1.005.000", "version_from": "version-file"}),
            ("pack-not-there", [{"n": "browserps5", "v": "1.0.0-rc17"}],
             {"installed": False, "version": "", "version_from": ""})):
        a = json.loads(json.dumps(base["answer"]))
        a["state"]["vfile"] = rows
        out.append({"id": cid, "what": "E7.12: a data pack's facts", "it": dict(it), "answer": a, "answered": True,
                    "age_s": None, "apps": [], "pc_busy": False, "expect": want})
    return out


def boot_cases(doc):
    """The `same_boot` rows as cases of their own: one boot's mark is a second off between two answers as often as
    not, so both lanes read it as pms_ran_now does - never with ==."""
    by = dict((c["id"], c) for c in doc.get("cases") or [])
    out = []
    for r in doc.get("same_boot") or []:
        base = by.get(r.get("of"))
        recs = (((base or {}).get("answer") or {}).get("state") or {}).get("ran") or []
        ok(len(recs) == 1 and recs[0].get("boot") == base["answer"]["boot"] and recs[0].get("up") <= base["answer"]["up"],
           "same_boot %s moves the one record of a case whose record is of the answer's own boot" % r.get("id"))
        if len(recs) != 1:
            continue
        c = json.loads(json.dumps(base))
        rec = c["answer"]["state"]["ran"][0]
        if r["boot"] is None:
            del rec["boot"]
        else:
            rec["boot"] += r["boot"]
        rec["up"] = r.get("up", rec["up"])
        c.update(id="same-boot-%s" % r["id"], expect_400=dict(c["expect_400"], ran_boot=r["ran_boot"]))
        out.append(c)
    ok({r["ran_boot"] for r in doc.get("same_boot") or []} == {True, False} and len(out) >= 8,
       "the table moves a record's boot mark a second, two minutes and more, both ways", len(out))
    return out


def started_cases(doc):
    """The `started` rows as cases of their own: a payload that leaves nothing to look for says the version that was
    STARTED, and what waits in its slot waits - on both lanes, and on the tile drawn from either."""
    rows = doc.get("started") or []
    ok(len(rows) >= 9 and {r["it"].get("stays") for r in rows} == {"boot", "game", None},
       "the table says which copy is at work, for every way a start can count", len(rows))
    boot, out = 1792888611, []
    for r in rows:
        stem = P.item_stem(r["it"])
        st = {"live": [], "live_x": [], "live_asked": [stem], "have": [], "pm": [], "autoload": [], "ran": [],
              "kept": [], "taken": [], "apps": [], "apps_fp": []}
        sha, rv = r["ran"]
        st["ran"] = [{"n": stem, "sha": sha * 64, "rv": rv, "path": "/data/x/%s.elf" % stem, "at": boot + 400, "up": 400,
                      "boot": boot - (90000 if r.get("earlier") else 0), "now": not r.get("earlier"), "by": "pc"}]
        if r.get("live"):
            st["live"], st["live_x"] = [stem + ".elf"], [{"n": stem, "pid": 300}]
        if r.get("slot"):
            st["pm"] = [{"n": stem, "slot": stem, "f": stem + ".elf", "layout": 2, "primary": True, "s": 10, "m": boot + 900,
                         "sha": r["slot"][0] * 64, "rv": r["slot"][1], "vf": "known" if r["slot"][1] else ""}]
        if r.get("autoload"):
            st["autoload"] = [stem]
        want = dict(r["expect"])
        if want.get("pending"):
            want["pending"] = dict(zip(("sha", "v", "why"), [want["pending"][0] * 64] + want["pending"][1:]))
        c = {"id": "started-" + r["id"], "what": r["what"], "answered": True, "age_s": None, "apps": [], "pc_busy": False,
             "it": dict({"kind": "payload", "platform": "PS5", "ext": ".elf", "shape": "elf", "port": 0, "have": True}, **r["it"]),
             "answer": {"ok": True, "api": 2, "platform": "PS5", "console": "25301f11020487ef", "shop_version": "4.0.0",
                        "boot": boot, "up": 6123, "game": r.get("game", ""), "busy": 0, "state": st},
             "expect": want}
        if r.get("tile"):
            c["tile"] = dict(zip(("word", "ver", "sub"), r["tile"]))
        out.append(c)
    return out


def works_half(doc, pc):
    """IS IT AT WORK? payloads.works and the page's phbWorks over one table, and over every con block of the whole one -
    the PC's answer, the page's, and the word under the tile's name are one."""
    rows = doc.get("works") or []
    ok(len(rows) >= 15 and {r["works"] for r in rows} == {True, False}
       and {str(r["it"].get("stays") or "") for r in rows} >= {"", "boot", "game"},
       "the table says when a payload is at work, for every kind of evidence", len(rows))
    feed = []
    for r in rows:
        it = dict({"id": "x", "kind": "payload", "platform": "PS5", "title": "X", "asset": "x", "ext": ".elf", "here": True},
                  **r["it"])
        con = dict(dict(P.con_block_empty(), answered=True, api=2, held=True), **r["con"])
        feed.append({"id": r["id"], "it": it, "con": con, "py": P.works(it, con), "want": r["works"], "word": r["word"]})
    for cid, (con, _x) in sorted((pc or {}).items()):
        c = next(x for x in doc["_run"] if x["id"] == cid)
        feed.append({"id": cid, "it": dict(c["it"], here=True), "con": con, "py": P.works(c["it"], con)})
    ok(P.works(None, None) is False and P.works({"stays": "boot"}, None) is False, "...and nothing of a console nobody asked")
    src = io.open(PAGE, encoding="utf-8").read()
    js = (NODE_PRELUDE + _page_vars(src) + "\n" + "\n".join(x for x in (jsfn(src, f) for f in NODE_FUNCS) if x)
          + "\nvar C=" + json.dumps(feed) + r""";
console.log(JSON.stringify(C.map(function(c){ var it=c.it; it.con=c.con;
  return [phbWorks(it), phbTileLine(it).word, phbWorks({con:null,live:true}), phbWorks({con:null,live:false}), phbWorks(null)]; })));
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the page says what is at work, in node", (r.stderr or "")[:300])
    if r.returncode:
        return
    on = ("phb_running", "phb_ran_boot", "phb_installed")
    for c, (page, word, live, dead, none) in zip(feed, json.loads(r.stdout)):
        if "want" in c:
            ok(c["py"] is c["want"], "PC: works %s" % c["id"], "got %r want %r" % (c["py"], c["want"]))
            ok(page is c["want"], "page: works %s" % c["id"], "got %r want %r" % (page, c["want"]))
            ok(word == c["word"], "...and the tile's word for %s" % c["id"], "got %r want %r" % (word, c["word"]))
        elif c["it"]["kind"] == "payload":
            ok(page is c["py"], "both lanes agree whether %s is at work" % c["id"], "PC %r page %r" % (c["py"], page))
            busy = (c["con"].get("job") or {}).get("state") in ("downloading", "installing", "unpacking", "staging", "doing", "running")
            ok(busy or (word in on) == page, "...and its word says the same (%s)" % c["id"], (word, page))
        ok([live, dead, none] == [True, False, False], "...and a row with no facts at all has its own `live`")


def check_update_rows_legacy(rows):
    ok(len(rows) >= 5, "update_rows_cases.json has its A7.L legacy section (CONTRACT A7.L, G2.6)",
       len(rows))
    for c in rows:
        ok(isinstance(c.get("it"), dict) and isinstance(c.get("answer"), dict)
           and not c["answer"].get("api"),
           "%s is a 3.99.4 console's answer for a catalogue row" % c["id"])
        ok(all(k in CON_FIELDS for k in c["expect"])
           and ("running" in c["expect"] or c["it"].get("kind") == "homebrew"),
           "%s pins con fields only, `running` among them for a payload" % c["id"],
           sorted(c["expect"]))


def expected(c):
    """The con fields a case states: `expect`, and 4.0.0's `expect_400` (F4's two fields) with it."""
    return dict(c.get("expect") or {}, **(c.get("expect_400") or {}))


def _view(a, b):
    """The two con blocks as compared: every contract field and any other either one carries, a
    missing one read as null - so a field one lane lacks fails only the cases where it matters,
    and the console lane's "has every field" check says which field it is."""
    keys = sorted((set(CON_FIELDS) | set(a or {}) | set(b or {})) - set(NOT_COMPARED))
    return (dict((k, (a or {}).get(k)) for k in keys), dict((k, (b or {}).get(k)) for k in keys))


# A TIME THE TABLE CANNOT WRITE DOWN: "@now-<n>" in an answer is this run's clock minus n seconds,
# the same integer on both lanes - a job that ended a minute ago is shown, one twenty minutes ago
# is not (A7.1's 15-minute window), and neither depends on when the table was written.
_NOW_RE = re.compile(r"^@now-(\d+)$")


def resolve_now(o, now):
    if isinstance(o, dict):
        return dict((k, resolve_now(v, now)) for k, v in o.items())
    if isinstance(o, list):
        return [resolve_now(v, now) for v in o]
    if isinstance(o, str):
        m = _NOW_RE.match(o)
        if m:
            return int(now) - int(m.group(1))
    return o


# ---- the table itself ------------------------------------------------------------------------
def check_fixture(doc):
    cases = doc.get("cases") or []
    ids = [c.get("id") for c in cases]
    ok(len(cases) >= 70, "the table has at least 70 cases (CONTRACT G2.1)", len(cases))
    ok(len(set(ids)) == len(ids) and all(ids), "...each with its own id")
    for c in cases:
        ok(isinstance(c.get("it"), dict) and c["it"].get("platform") in ("PS4", "PS5")
           and c["it"].get("kind") in ("payload", "homebrew"),
           "case %s names a catalogue row with a platform and a kind" % c.get("id"))
        ok(c.get("answer") is None or isinstance(c["answer"], dict),
           "case %s: the answer is a console reply or null" % c.get("id"))
        ok(isinstance(c.get("expect"), dict) and c["expect"]
           and all(k in CON_FIELDS for k in c["expect"]),
           "case %s expects only con fields" % c.get("id"), sorted(c.get("expect") or {}))
        ok("expect_400" not in c or (c["expect_400"] and set(c["expect_400"]) <= {"ran_boot", "game_now"}),
           "case %s: expect_400 states F4's two fields and nothing else" % c.get("id"),
           sorted(c.get("expect_400") or {}))
        ok(("pc" in c) == ("expect_pc" in c),
           "case %s: a pc block comes with its hand-written pc_ahead/pc_behind" % c.get("id"))
        if c.get("answer") is None:
            ok(c.get("answered") is False, "case %s: no answer is never answered" % c.get("id"))
    tags = {t for c in cases for t in c.get("covers") or []}
    missing = [t for t in MUST_COVER if t not in tags]
    ok(not missing, "the table covers every case CONTRACT G2.1 lists", missing)
    # G2.1 names three non-bundled PS5 payloads found running through ?stems= (live_x): each one
    # has its own case, by its own stem, that expects it running.
    for stem in ("omnipad", "hyperhen", "ps5-linux-loader"):
        ok(any(c["it"].get("platform") == "PS5" and c["expect"].get("running") is True
               and stem in [x.get("n") for x in ((c.get("answer") or {}).get("state") or {})
                            .get("live_x") or []]
               and stem in (((c.get("answer") or {}).get("state") or {}).get("live_asked") or [])
               for c in cases),
           "the table has %s running through ?stems= (CONTRACT G2.1)" % stem)
    # ...AND OMNIPAD AS IT REALLY IS FOUND (0.5.2: it names no process): by its port alone, listed
    # in `live` and in live_x with pid 0, and still running.
    ok(any(c["it"].get("platform") == "PS5" and c["expect"].get("running") is True
           and {"n": "omnipad", "pid": 0} in (((c.get("answer") or {}).get("state") or {})
                                              .get("live_x") or [])
           and "omnipad.elf" in (((c.get("answer") or {}).get("state") or {}).get("live") or [])
           for c in cases),
       "the table has OmniPad running by its port alone, pid 0 (CONTRACT 0.5.2, 0.7)")
    # ...and a console job that was canceled: an ended job, reported for 15 minutes, never busy.
    ok(any(((c.get("answer") or {}).get("job") or {}).get("state") == "canceled"
           and (c["expect"].get("job") or {}).get("state") == "canceled"
           and (c.get("tile") or {}).get("word") not in ("phb_busy_on", "phb_busy_install_on")
           for c in cases),
       "the table has a canceled console job, read as ended (CONTRACT 0.7)")
    # ...and OUR item on a PS4 whose GoldHEN folder holds only the PS5's build: no gh, nothing
    # pending, no "Running the old copy" line (the final gate's two-sided defect).
    def _ours_ps5_only(c):
        gh = (((c.get("answer") or {}).get("state") or {}).get("gh") or [])
        return (c["it"].get("ours") and c["it"].get("platform") == "PS4" and gh
                and all(not P.ours_ps4_name(x.get("f")) for x in gh)
                and "gh" in c["expect"] and c["expect"]["gh"] is None
                and "pending" in c["expect"] and c["expect"]["pending"] is None
                and (c.get("tile") or {}).get("sub") is None)
    ok(any(_ours_ps5_only(c) for c in cases),
       "the table has OUR item on a PS4 holding only the PS5's build: no gh, nothing pending")
    # 4.0.0 (E7.9): the version file says another version than the slot's own bytes, and it is the one shown
    ok(any(c["expect"].get("version_from") == "version-file"
           and c["expect"].get("version") in [v.get("v") for v in c["answer"]["state"].get("vfile") or []]
           and c["expect"].get("version") not in [p.get("rv") for p in c["answer"]["state"].get("pm") or []
                                                  if p.get("primary")]
           for c in cases if c.get("answer")),
       "the table has a version file that beats the version of the copy in Payload Manager's slot (E7.9)")
    ok({(c.get("expect_400") or {}).get("ran_boot") for c in cases} >= {True, False}
       and {"", "PPSA38500"} <= {(c.get("expect_400") or {}).get("game_now") for c in cases},
       "the table has ran_boot true and false, and game_now a title and none (F4)")
    # 4.0.0 (E7.3): a repository row beside no copy, beside this app's folder, beside the slot, one whose
    # record is about other bytes, one another project's, and one that runs
    rep = [c for c in cases if "e73-repo" in (c.get("covers") or [])]
    ok(len(rep) >= 8 and {bool(c["expect"].get("pm_repo")) for c in rep} == {True, False}
       and all(c["answer"]["state"].get("pm_repo") or any(p.get("kind") == "repo" for p in c["answer"]["state"]["pm"])
               for c in rep),
       "the table has Payload Manager's repository copies, named and not (E7.3)", len(rep))
    ok({c["expect"].get("defer") for c in cases} >= {True, False},
       "the table has a console that keeps a held-back restart and one that does not (D6)")
    api2 = [c for c in cases if (c.get("answer") or {}).get("api") == 2]
    legacy = [c for c in cases if c.get("answer") and not c["answer"].get("api")]
    ok(len(api2) >= 50 and len(legacy) >= 8, "...api:2 consoles and 3.99.4 consoles both",
       (len(api2), len(legacy)))
    return cases


# ---- the companion's half --------------------------------------------------------------------
class _Resp(object):
    def __init__(self, body):
        self._b = body

    def read(self, *a):
        return self._b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def py_half(cases):
    """{case id: (con, extras)} from payloads.console_facts, or None when it is not there yet."""
    if not callable(getattr(P, "console_facts", None)):
        ok(False, "payloads.console_facts exists (CONTRACT A7; py-2, wave 2)")
        return None
    served = {}

    def fake_urlopen(req, timeout=None, *a, **k):
        url = req if isinstance(req, str) else req.get_full_url()
        m = re.match(r"https?://([0-9.]+):8710/api/payloads", str(url))
        if not m or m.group(1) not in served:
            raise IOError("the harness serves only its own cases' consoles: %s" % url)
        return _Resp(json.dumps(served[m.group(1)]).encode("utf-8"))

    saved = P.urllib.request.urlopen
    P.urllib.request.urlopen = fake_urlopen
    out = {}
    try:
        for i, c in enumerate(cases):
            it, ans = c["it"], c.get("answer")
            ip = "10.254.%d.%d" % (i // 250, i % 250 + 1)
            cst = None
            if ans is not None:
                served[ip] = ans
                try:
                    cst = P.console_state(ip)
                except Exception as e:
                    ok(False, "PC lane %s: console_state parses the answer" % c["id"], repr(e))
                    continue
                ok(cst is not None, "PC lane %s: console_state parses the answer" % c["id"])
                if cst is None:
                    continue
                if not c.get("answered", True):
                    cst["answered"] = False
                    cst["age_s"] = c.get("age_s")
                if c.get("extra_live") is not None:
                    cst["extra_live"] = set(c["extra_live"])
            try:
                con = P.console_facts(it, cst, c.get("apps") or [], pc_busy=bool(c.get("pc_busy")))
            except Exception as e:
                ok(False, "PC lane %s: console_facts runs" % c["id"], repr(e))
                continue
            con = json.loads(json.dumps(con))
            extras = {}
            if c.get("pc") is not None:
                fn = getattr(P, "pc_ahead_behind", None)
                if not callable(fn):
                    ok(False, "payloads.pc_ahead_behind(it, con, pc) exists (CONTRACT A7.4)")
                else:
                    r = fn(it, con, c["pc"])
                    if isinstance(r, dict):
                        r = (r.get("pc_ahead"), r.get("pc_behind"))
                    extras["pc"] = (bool(r[0]), bool(r[1]))
            if cst is not None and con.get("version") not in ("", None):
                try:
                    ch = P.console_have(it, it.get("platform"), cst, c.get("apps") or [])
                    extras["have"] = (ch.get("have"), ch.get("from"))
                except Exception as e:
                    extras["have"] = ("<%r>" % e, "")
            out[c["id"]] = (con, extras)
    finally:
        P.urllib.request.urlopen = saved
    for c in cases:
        if c["id"] not in out:
            continue
        con, extras = out[c["id"]]
        for k, v in expected(c).items():
            ok(con.get(k) == v, "PC lane %s: %s" % (c["id"], k), "got %r want %r" % (con.get(k), v))
        missing = [k for k in CON_FIELDS if k not in con and k != "console"]
        ok(not missing, "PC lane %s: the con block has every field" % c["id"], missing)
        if "pc" in extras:
            want = (c["expect_pc"]["pc_ahead"], c["expect_pc"]["pc_behind"])
            ok(extras["pc"] == want, "PC lane %s: pc_ahead/pc_behind" % c["id"],
               "got %r want %r" % (extras["pc"], want))
        if "have" in extras and extras["have"][1] != "folder":
            # (A slot that is another project's, or nobody's, offers nothing: "" whatever runs - D2.)
            ok(extras["have"][0] == ("" if con.get("other_project") else con.get("version")),
               "PC lane %s: console_have().have is con.version" % c["id"],
               "%r against %r" % (extras["have"], con.get("version")))
    return out


# ---- the page's half -------------------------------------------------------------------------
def node_half(cases, pc=None):
    """{case id: {"con", "tile", "tile_pc", "tile_pclane"}} from the page, or None when it is not
    there yet. `pc` is py_half's answer: the tiles of the PC's window are drawn from the PC lane's
    own con block, exactly as /api/payloads sends it (through JSON)."""
    src = io.open(PAGE, encoding="utf-8").read()
    have = dict((f, jsfn(src, f)) for f in NODE_FUNCS)
    for f in ("phbConsoleFacts", "phbTileLine"):
        ok(bool(have.get(f)), "the page has %s() (CONTRACT A7/A8; page-2, wave 3)" % f)
    if not (have.get("phbConsoleFacts") and have.get("phbTileLine")):
        return None
    feed = []
    for c in cases:
        a = c.get("answer")
        if a is not None:
            a = json.loads(json.dumps(a))
            if not c.get("answered", True):
                a["answered"] = False
                a["age_s"] = c.get("age_s")
            if c.get("extra_live") is not None:
                a["extra_live"] = list(c["extra_live"])
        pcc = ((pc or {}).get(c["id"]) or (None,))[0]
        feed.append({"id": c["id"], "it": c["it"], "cst": a, "apps": c.get("apps") or [],
                     "pc_busy": bool(c.get("pc_busy")), "pc": c.get("pc"),
                     "pc_ab": c.get("expect_pc"), "pccon": pcc})
    lists = _page_vars(src)
    if lists.count("var ") != len(PAGE_LISTS):
        return None
    js = (NODE_PRELUDE + lists + "\n" + "\n".join(v for v in have.values() if v) +
          "\nvar C=" + json.dumps(feed) + ";\n" + r"""
var out={};
C.forEach(function(c){
  var r={};
  try{
    var con=phbConsoleFacts(c.it,c.cst,c.apps,c.pc_busy);
    r.con=con;
    var it=JSON.parse(JSON.stringify(c.it)); it.con=con;
    r.tile=phbTileLine(it);
    /* the tooltip again with what its lines say, for the cases that state them (`tips`) */
    var ts0=tsub; tsub=function(k,o){ return k+"="+String((o&&o.v)||""); };
    try{ r.tips=phbTileLine(it).tip; }finally{ tsub=ts0; }
    // THE PC LANE'S TILE READS THE PC'S COMPARISON FROM con, as the PC's /api/payloads sends it
    // (CONTRACT A6: pc_ahead/pc_behind are con fields there; the console lane has none, A7.0).
    // it.pc only gives the sub its {v}; the page never ranks the two versions itself. The con is
    // the PC LANE'S OWN when there is one - what /api/payloads really sends, through JSON.
    var pcon=c.pccon?c.pccon:con;
    if(c.pc){ var it2=JSON.parse(JSON.stringify(c.it)); it2.con=JSON.parse(JSON.stringify(pcon));
      it2.con.pc_ahead=!!(c.pc_ab&&c.pc_ab.pc_ahead); it2.con.pc_behind=!!(c.pc_ab&&c.pc_ab.pc_behind);
      it2.pc=c.pc; r.tile_pc=phbTileLine(it2); }
    // ...AND EVERY CASE'S TILE IN THE PC'S WINDOW, with no comparison of this PC's copy in it.
    if(c.pccon){ var it3=JSON.parse(JSON.stringify(c.it)); it3.con=JSON.parse(JSON.stringify(c.pccon));
      it3.con.pc_ahead=false; it3.con.pc_behind=false; r.tile_pclane=phbTileLine(it3); }
  }catch(e){ r.error=String(e&&e.stack||e); }
  out[c.id]=r;
});
console.log(JSON.stringify(out));
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        # node writes UTF-8 whatever this PC's code page is: decoded as the locale's, a version with
        # a non-ASCII character read as two different strings on the two lanes
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the page's half runs clean in node", (r.stderr or "")[:400])
    if r.returncode:
        return None
    got = json.loads(r.stdout)
    lacks, on_pc = {}, []
    for c in cases:
        g = got.get(c["id"]) or {}
        ok(not g.get("error"), "console lane %s runs" % c["id"], g.get("error"))
        con = g.get("con") or {}
        for k in CON_FIELDS:
            if k != "console" and g.get("con") is not None and k not in con:
                lacks.setdefault(k, []).append(c["id"])
        for k, v in expected(c).items():
            ok(con.get(k) == v, "console lane %s: %s" % (c["id"], k),
               "got %r want %r" % (con.get(k), v))
        if c.get("tips"):
            ok(g.get("tips") == c["tips"], "tooltip %s" % c["id"], "got %r want %r" % (g.get("tips"), c["tips"]))
        for key in ("tile", "tile_pc"):
            want = c.get(key)
            if not want:
                continue
            tl = g.get(key) or {}
            for f2 in ("word", "ver", "sub"):
                ok(tl.get(f2) == want.get(f2), "%s %s: %s" % (key, c["id"], f2),
                   "got %r want %r" % (tl.get(f2), want.get(f2)))
            if "sub_v" in want:
                ok(tl.get("sub_v") == want["sub_v"], "%s %s: sub_v" % (key, c["id"]),
                   "got %r want %r" % (tl.get("sub_v"), want["sub_v"]))
            # a newer copy that can be put there is the bold number, and an older one nothing at all
            ok((tl.get("tag") or "") == want.get("tag", ""), "%s %s: tag" % (key, c["id"]),
               "got %r want %r" % (tl.get("tag"), want.get("tag", "")))
        # NO TILE SAYS WHICH MACHINE HOLDS A COPY: the word, the line under it and the tooltip are the console's facts in both windows.
        # (the stand-in t() gives back the key: what is read here is the page's own English of it)
        for key in ("tile", "tile_pc", "tile_pclane"):
            tl = g.get(key) or {}
            for w in [tl.get("word"), tl.get("sub")] + list(tl.get("tip") or []):
                en = re.search(r'[,{\s]%s:\s*"((?:[^"\\]|\\.)*)"' % re.escape(w), src) if w and re.match(r"\w+$", w) else None
                if re.search(r"\bPC\b", en.group(1) if en else str(w or "")):
                    on_pc.append("%s %s: %s" % (key, c["id"], w))
        # ONE CONSOLE ANSWER, ONE TILE LINE, IN EVERY WINDOW (owner point 1).
        if g.get("tile") is not None and g.get("tile_pclane") is not None:
            a, b = g["tile"], g["tile_pclane"]
            diff = [f2 for f2 in ("word", "ver", "sub", "sub_v", "tip") if a.get(f2) != b.get(f2)]
            ok(not diff, "both windows draw the same tile line for %s" % c["id"],
               "; ".join("%s: console %r, PC %r" % (f2, a.get(f2), b.get(f2)) for f2 in diff))
    ok(not on_pc, "no tile of a console that answered says which machine holds a copy", "; ".join(on_pc))
    ok(not lacks, "the console lane's con block has every field (CONTRACT A6, A7)",
       "; ".join("%s missing in %d case(s), e.g. %s" % (k, len(v), v[0])
                 for k, v in sorted(lacks.items())))
    return got


# ---- every state of a shared slot ------------------------------------------------------------
def slot_states(ng, lite, curated, retired):
    """CONTRACT D2: slot x this app's folder x what ran x running x the console's age, for both projects - as two
    projects that stand beside each other, and (`retired`) with kstuff-lite's place taken by Kstuff-NG."""
    sha = dict(((r["from"].split("-")[-1], r["version"]), s) for s, r in (P.known_versions() or {}).items()
               if "kstuff" in str(r.get("from")))
    fam = P.family_of("kstuff", "PS5", curated)
    copies = {"lite": (sha["lite", "v1.11"], "EchoStretch/kstuff-lite", "v1.11"), "ng0": (sha["ng", "v1.00"], "EchoStretch/kstuff-ng", "v1.00"),
              "ng2": (sha["ng", "v1.02"], "EchoStretch/kstuff-ng", "v1.02"), "odd": ("ab" * 32, "", "")}
    bad, n = [], 0
    for new, slot, pb, ran, m, live in itertools.product((0, 1), (None, "lite", "ng0", "ng2", "odd"), (None, "lite", "ng2", "odd"),
                                                         (None, "lite", "ng0", "odd"), (100, 2000), (0, 1)):
        def row(k, **kw):
            s, f, v = copies[k]
            r = dict(kw, sha=s, s=10, m=m, rv=v if (new or k == "lite") else "", vf="")
            return dict(r, **({"from": f} if new else {}))
        a = {"ok": True, "api": 2, "platform": "PS5", "shop_version": "4.0.0" if new else "3.99.5", "boot": 1000, "game": "", "busy": 0,
             "job": None, "state": {"live": ["kstuff.elf"] if live else [], "live_x": [], "live_asked": ["kstuff"], "autoload": ["kstuff"],
                                    "pm": [row(slot, n="kstuff", slot="kstuff", f="kstuff.elf", layout=2, primary=True)] if slot else [],
                                    "have": [row(pb, n="kstuff.elf", v="", ns="", by="")] if pb else [],
                                    "ran": [row(ran, n="kstuff", path="", at=1000, boot=1000, up=1, now=bool(live), by="run")] if ran else []}}
        if new:
            a["caps"] = {"project": 1}
        cst, out = P.parse_console_doc(a), {}
        for it in (lite["it"], ng["it"]):
            con, have = P.console_facts(it, cst, [], fam=fam), P.console_have(it, "PS5", cst, [], fam=fam)
            out[it["id"]] = con
            n += 1
            if bool(P.other_project_why(have)) != bool(P.slot_refusal(it, cst, fam)):
                bad.append(("row and press", it["id"], new, slot, pb, ran, m, live))
            over = retired and it["id"] == "kstuff-ng" and slot == "lite"
            if (have["from"] == "replaces", P.slot_taken_over(it, cst, fam), bool((con["other_project"] or {}).get("old"))) != (over,) * 3:
                bad.append(("whose place it takes", it["id"], have["from"], new, slot, pb, ran, m, live))
            mine = [v for _s, f, v in copies.values() if f == it["repo"]]
            if con["version"] and con["version"] not in mine:
                bad.append(("another project's version", it["id"], con["version"], new, slot, pb, ran, m, live))
            if live and ran in ("lite", "ng0") and con["running"] is not (copies[ran][1] == it["repo"]):
                bad.append(("what the record says runs", it["id"], con["running"], new, slot, pb, ran, m, live))
            if live and not P.stem_runs(it, cst) or not live and (P.stem_runs(it, cst) or con["running"] is True):
                bad.append(("the process list", it["id"], new, slot, pb, ran, m, live))
        if out["kstuff"]["running"] is True and out["kstuff-ng"]["running"] is True:
            bad.append(("both run", new, slot, pb, ran, m, live))
    ok(n == 1280 and not bad, "%sin every state of a shared slot the row is another project's exactly when the press is refused, no tile "
       "has the other's version, and what the console's record says runs is the one that runs"
       % ("kstuff-lite retired: Kstuff-NG's row is an update over its copy and nothing else is - " if retired else ""), bad[:6])


def page_family(fam):
    """payloads.family_of()'s answer as the page's phbFamilyOf has it: {repo, title}, and `retired` on a member
    another one took the place of."""
    return [dict({"repo": m["repo"], "title": m["title"]}, **({"retired": True} if m.get("retired") else {}))
            for m in fam] if fam else None


# ---- the same table with the stem's family ----------------------------------------------------
def family_half(cases):
    """CONTRACT D2: the cases of a stem two projects share, through both halves WITH its family - which the
    harness above leaves out. Without this PC's known versions the two blocks are equal; with them the
    PC names a copy the console names no project of (`expect_fam`, expect_other_project_fam), and the
    page - which has no such table - says `expect_other_project_page` where the case states it."""
    run = [c for c in cases if c.get("curated") and "expect_other_project_fam" in c]
    ok(len(run) >= 13 and sum("expect_fam" in c for c in run) >= 4, "the table has its cases of a shared stem", len(run))
    real, pc, feed = P.known_versions, {}, []
    for c in run:
        fam = P.family_of(P.item_stem(c["it"]), c["it"].get("platform"), c["curated"])
        fam = page_family(fam)

        def con():
            return json.loads(json.dumps(P.console_facts(c["it"], P.parse_console_doc(json.loads(json.dumps(c["answer"]))),
                                                         c.get("apps") or [], fam=fam)))
        P.known_versions = lambda root=None: {}
        try:
            bare = con()
        finally:
            P.known_versions = real
        pc[c["id"]] = (bare, con())
        feed.append({"id": c["id"], "it": c["it"], "a": c["answer"], "apps": c.get("apps") or [], "fam": fam,
                     "pc": pc[c["id"]][1]})
    src = io.open(PAGE, encoding="utf-8").read()
    have = [jsfn(src, f) for f in NODE_FUNCS]
    js = (NODE_PRELUDE + _page_vars(src) + "\n" + "\n".join(x for x in have if x) + "\nvar C=" + json.dumps(feed) + r""";
var out={};
C.forEach(function(c){
  var it=JSON.parse(JSON.stringify(c.it)); it.con=c.pc;
  /* the catalogue's other project of this stem, which is what makes the tile name the one that runs */
  PHB.items=[it].concat((c.fam||[]).map(function(m,i){ return {id:"m"+i,kind:"payload",platform:it.platform,repo:m.repo,asset:it.asset}; }));
  out[c.id]={con:phbConsoleFacts(c.it,c.a,c.apps,false,c.fam), tile:phbTileLine(it)};
  /* ...and what its sentences are filled with: each as {k, ...} */
  var ts0=tsub; tsub=function(k,o){ var r={k:k}; for(var q in (o||{})) r[q]=o[q];
    /* (two sentences in one line read as their JSON, joined as the page joins them) */
    Object.defineProperty(r,"toString",{value:function(){ return JSON.stringify(r); }}); return r; };
  try{ out[c.id].said=phbTileLine(it); }finally{ tsub=ts0; }
});
console.log(JSON.stringify(out));
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the cases of a shared stem run in node", (r.stderr or "")[:300])
    if r.returncode:
        return
    page = json.loads(r.stdout)
    for c in run:
        (bare, named), g = pc[c["id"]], page[c["id"]]
        va, vb = _view(bare, g["con"])
        ok(va == vb, "family: both lanes give %s the same con" % c["id"], sorted(k for k in va if va[k] != vb[k]))
        want = c.get("expect_other_project_page", c["expect_other_project_fam"])
        ok(g["con"]["other_project"] == want, "page with its family %s: other_project" % c["id"],
           "got %r want %r" % (g["con"]["other_project"], want))
        ok(named["other_project"] == c["expect_other_project_fam"], "PC lane with its family %s: other_project" % c["id"],
           "got %r want %r" % (named["other_project"], c["expect_other_project_fam"]))
        for k, v in (c.get("expect_fam") or {}).items():
            ok(named[k] == v, "PC lane with its family %s: %s" % (c["id"], k), "got %r want %r" % (named[k], v))
        if "tile_fam" in c:
            t, w = g["said"], dict(c["tile_fam"])
            if isinstance(w["sub"], list):
                w["sub"] = " - ".join(json.dumps(x, separators=(",", ":"), ensure_ascii=False) for x in w["sub"])
            ok([t["word"], t["ver"], t["sub"]] == [w["word"], w["ver"], w["sub"]], "...and its tile says it (%s)" % c["id"],
               "got %r want %r" % ([t["word"], t["ver"], t["sub"]], [w["word"], w["ver"], w["sub"]]))
            if "tip" in w:
                tip = [[x["k"], x.get("v")] for x in t["tip"] if isinstance(x, dict) and x["k"] != "phb_tip_via"]
                ok(tip == w["tip"], "...and its tip names each copy with its project (%s)" % c["id"], "got %r want %r" % (tip, w["tip"]))
        elif "expect_fam" in c:
            t = g["tile"]
            say = (["phb_running", "v1.00", "phb_kstuff_runs"] if c["it"]["id"] == "kstuff-ng"
                   else ["phb_stopped", "", "phb_other_project"])
            ok([t["word"], t["ver"], t["sub"]] == say, "...and its tile says %s" % say[2], [t["word"], t["ver"], t["sub"]])
    # THE SAME TWO QUESTIONS WHATEVER THE STATE: the Updates row is another project's exactly when the press would be
    # refused, and never do both projects run.
    ng, lite = (next(x for x in run if x["id"] == i) for i in ("d2-3995-ng-slot-ng", "d2-lite-ng-slot-by-sha"))
    slot_states(ng, lite, ng["curated"], False)
    slot_states(ng, lite, next(x for x in run if x["id"] == "d2-ret-lite-slot-runs")["curated"], True)
    # THE VERSION IS THIS PC'S WORD ONLY WHERE THE CONSOLE CANNOT BE GIVEN IT: one that knows projects is taught
    # it and says it in every window, so here its copy stays unnamed until it does.
    c = next(x for x in run if x["id"] == "d2-3995-ng-slot-ng")
    fam = P.family_of("kstuff", "PS5", c["curated"])
    a = json.loads(json.dumps(c["answer"]))
    a["caps"] = {"project": 1}
    con = P.console_facts(c["it"], P.parse_console_doc(a), [], fam=fam)
    ok(con["version"] == "" and con["version_from"] == "running-unnamed" and con["other_project"] is None,
       "a console that can be taught says its own version, and its project is known meanwhile", con)


# ---- what a 3.99.5 PS5 did not read of the question ---------------------------------------------
def rest_questions():
    """E7.1: a 3.99.5 PS5 reads the first sixteen stems of ?stems= and answers as if it was asked no more."""
    real = json.load(io.open(CAT, encoding="utf-8"))["items"]
    q = P.live_query(real, "PS5")
    want = q.split(",")
    runs = {want[0], want[-1], want[17]}

    def answer(stems, caps=None, read=16):
        st = {"live": ["pldmgr.elf"], "live_asked": ["pldmgr"], "live_x": [{"n": "pldmgr", "pid": 4}], "have": [], "pm": []}
        for s in str(stems).split(",")[:read]:
            st["live_asked"].append(s)
            if s in runs:
                st["live"].append(s + ".elf")
                st["live_x"].append({"n": s, "pid": 9})
        doc = {"ok": True, "api": 2, "platform": "PS5", "console": "c", "state": st}
        if caps:
            doc["caps"] = caps
        return P.parse_console_doc(doc)
    cst = first = answer(q)
    asks = P.live_query_rest(q, cst)
    ok(len(want) > 16 and ",".join(asks).split(",") == want[16:] and all(len(x.split(",")) <= 16 for x in asks),
       "a 3.99.5 PS5 is asked the rest, sixteen at a time", asks)
    for x in asks:
        cst = P.live_merge(cst, answer(x))
    ok(set(want) <= cst["live_asked"] and runs <= cst["live"] and {want[17], want[-1]} <= set(cst["live_x"]),
       "...and every one of them reads running or not running", sorted(set(want) - cst["live_asked"]))
    again = P.parse_console_doc(json.loads(json.dumps(cst["_doc"])))
    ok(again["live_asked"] == cst["live_asked"] and again["live"] == cst["live"] and again["live_x"] == cst["live_x"],
       "...and so does the last good answer that is kept", sorted(cst["live_asked"] - again["live_asked"]))
    ok(want[17] not in first["live"] and want[17] not in first["live_asked"], "...while the first answer is left as it came")
    # A 4.0.0 console reads all of them, and one it leaves out it could not check - asking again would not help.
    ok(P.live_query_rest(q, answer(q, {"defer": 1}, 20)) == [] and P.live_query_rest(q, None) == []
       and P.live_query_rest(",".join(want[:16]), first) == [] and P.live_query_rest(q, {"live_asked": None}) == []
       and P.live_merge(first, None) is first,
       "...and nothing more of one that reads them all, or that did not answer, or that was asked sixteen")
    many = ["p%02d" % i for i in range(48)]
    ok(P.live_query_rest(",".join(many), {"live_asked": set(many[:16]) | {"p20"}}) ==
       [",".join([x for x in many[16:] if x != "p20"][i:i + 16]) for i in (0, 16)],
       "...forty-eight stems are three questions, none of more than it reads and none about what it has said")


# ---- our own PS4 build, by its name ---------------------------------------------------------
# Written by hand from C6 and the PS4's p4_ours_ps4_name: a [-_]ps4 word and no [-_]ps5 word, in any
# case; a word ends at the name's end or at - _ or a dot.
OURS_NAMES = (("PKG-MUTANT-SHOP-PS4.elf", True), ("pkg-mutant-shop-ps4.elf", True),
              ("PKG_MUTANT_SHOP_ps4.elf", True), ("PKG-MUTANT-SHOP-PS4", True),
              ("PKG-MUTANT-SHOP-PS4-3.99.5.elf", True), ("PKG-MUTANT-SHOP.elf", False),
              ("PKG-MUTANT-SHOP-PS5.elf", False), ("PKG-MUTANT-SHOP-PS4-PS5.elf", False),
              ("PKG-MUTANT-SHOP-PS5-PS4.elf", False), ("PKG-MUTANT-SHOP-PS4X.elf", False),
              ("PKG-MUTANT-SHOPPS4.elf", False), ("ps4.elf", False), ("-ps4", True), ("-ps", False),
              ("", False), ("PKG-MUTANT-SHOP-pS4.elf", True), ("PKG-MUTANT-SHOP-PS4 (1).elf", False),
              ("PKG-MUTANT-SHOP-PS44.elf", False), ("x_Ps4.bin", True))


def name_rule():
    """payloads.ours_ps4_name and the page's phbOursPs4Name give every name the same answer, and
    the answer C6 gives it."""
    src = io.open(PAGE, encoding="utf-8").read()
    fn = jsfn(src, "phbOursPs4Name")
    ok(bool(fn), "the page has phbOursPs4Name() (OUR item on a PS4: the final gate)")
    ok(callable(getattr(P, "ours_ps4_name", None)), "payloads has ours_ps4_name()")
    if not fn or not callable(getattr(P, "ours_ps4_name", None)):
        return
    names = [x[0] for x in OURS_NAMES]
    js = (fn + "\nconsole.log(JSON.stringify(" + json.dumps(names) +
          ".map(function(n){ return phbOursPs4Name(n); })));\n")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the page's name rule runs in node", (r.stderr or "")[:300])
    if r.returncode:
        return
    page = json.loads(r.stdout)
    for (name, want), got in zip(OURS_NAMES, page):
        py = P.ours_ps4_name(name)
        ok(py == want and got == want,
           "%r is %sour PS4 build on both lanes" % (name, "" if want else "not "),
           "PC %r, page %r" % (py, got))


# ---- one trim, both lanes -------------------------------------------------------------------
# Every character either language calls white space, and a few neither does (a byte-order mark, a
# zero-width space, NUL, DEL): each one around and inside a shop_version, a console id and a game,
# through both lanes. Python's str.strip() is the rule (payloads.console_state); the page's
# phbPyStrip must give the same string for every one.
STRIP_CHARS = sorted(set(c for c in range(0x3001) if chr(c).isspace())
                     | {0x0, 0x7f, 0x180e, 0x200b, 0x2060, 0xfeff, 0x1680, 0x85, 0xa0, 0x1c, 0x1f})


def strip_rule():
    src = io.open(PAGE, encoding="utf-8").read()
    have = dict((f, jsfn(src, f)) for f in NODE_FUNCS)
    lists = _page_vars(src)
    ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "ours": True,
            "file": "PKG-MUTANT-SHOP.elf"}
    feed = []
    for cp in STRIP_CHARS:
        ch = chr(cp)
        for shape in ("%s3.99.5%s", "%s%s3.99.5", "3.99.5%s%s", "3.99%s.5%s"):
            v = shape % (ch, ch)
            feed.append({"cp": cp, "v": v, "doc": {
                "ok": True, "on_console": True, "platform": "PS5", "api": 2, "shop_version": v,
                "console": v, "game": v, "state": {"live": [], "have": [], "pm": [], "kept": [],
                                                    "taken": [], "apps": []}}})
    js = (NODE_PRELUDE + lists + "\n" + "\n".join(v for v in have.values() if v) +
          "\nvar C=" + json.dumps(feed) + ";\n" + r"""
var out=C.map(function(c){
  try{ var con=phbConsoleFacts(%s,c.doc,[],false);
       return [con.version,con.console_id]; }catch(e){ return ["<"+String(e)+">",""]; }
});
console.log(JSON.stringify(out));
""" % json.dumps(ours))
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the page's trim runs in node", (r.stderr or "")[:300])
    if r.returncode:
        return
    page = json.loads(r.stdout)
    bad = []
    for c, (pv, pid) in zip(feed, page):
        cst = P.parse_console_doc(json.loads(json.dumps(c["doc"])))
        con = P.console_facts(ours, cst, [])
        want = c["v"].strip()
        if not (con["version"] == pv == want and con["console_id"] == pid == want):
            bad.append("U+%04X %r: PC %r/%r, page %r/%r, str.strip %r" % (
                c["cp"], c["v"], con["version"], con["console_id"], pv, pid, want))
    ok(not bad, "both lanes trim a console's fields exactly as Python's str.strip() does (%d "
                "characters, four places each)" % len(STRIP_CHARS), "; ".join(bad[:6]))


# ---- the queries -----------------------------------------------------------------------------
STEMS_MAX, STEMS_BYTES = 48, 800            # CONTRACT E7.1 - the table states them too (max_count, max_bytes)


def capped(stems):
    """E7.1's rule, written here by hand: the longest prefix of the ordered list within both caps."""
    out = []
    for x in stems[:STEMS_MAX]:
        if len(",".join(out + [x]).encode("utf-8")) > STEMS_BYTES:
            break
        out.append(x)
    return out


def longest_rows(items):
    """PS5 payload rows whose run stems are the longest there are: every payload and helper stem of the
    shipped catalogue, either console's, and each again with a word behind it - sixty-four of them, the
    longest first. The 48 that could ever be asked of a console are then 48 long ones."""
    st = set()
    for it in items:
        if it.get("kind") == "payload" and not it.get("ours"):
            st.add(P.run_stem(it))
        for x in it.get("extras") or []:
            if isinstance(x, dict) and str(x.get("ext") or "").lower() == ".elf":
                st.add(P.proc_stem(str(x.get("stem") or x.get("asset") or "") + ".elf"))
    st = {x for x in st if re.match(r"^[a-z0-9][a-z0-9._-]*$", x)}
    for x in sorted(st):
        st.add(x + "-companion")
        st.add(x + "-loader")
    st = {x for x in st if P.proc_stem(x + ".elf") == x}
    rows = [{"kind": "payload", "platform": "PS5", "file": x + ".elf"}
            for x in sorted(st, key=lambda v: (-len(v), v))[:64]]
    return rows


def queries(doc=None):
    """?stems= and ?ports= from both lanes, on the rows each lane really has. Answers the questions the
    console's own half is then asked (console_half)."""
    sq = (doc or {}).get("stems_query") or {}
    ok(sq.get("max_count") == STEMS_MAX and sq.get("max_bytes") == STEMS_BYTES and len(sq.get("cases") or []) >= 7,
       "the table has stems_query: 48 stems, 800 bytes, its seven cases (E7.1)",
       (sq.get("max_count"), sq.get("max_bytes"), len(sq.get("cases") or [])))
    for c in sq.get("cases") or []:
        ok(",".join(capped(c["stems"])) == c["want"] and len(c["want"].split(",")) == c["want_count"]
           and len(c["want"]) == c["want_bytes"],
           "stems_query %s states the longest prefix within both caps" % c["id"])
    src = io.open(PAGE, encoding="utf-8").read()
    fns = [jsfn(src, f) for f in ("phbStem", "phbRunStem", "phbLiveQuery", "phbLivePortsQuery")]
    ok(all(fns), "the page has phbLiveQuery and phbLivePortsQuery (CONTRACT A7.0)")
    ok(callable(getattr(P, "live_query", None)) and callable(getattr(P, "live_ports_query", None)),
       "payloads has live_query and live_ports_query (CONTRACT A7.0)")
    if not (all(fns) and callable(getattr(P, "live_query", None))):
        return
    cur = json.load(io.open(CURATED, encoding="utf-8"))
    wd = tempfile.mkdtemp(prefix="pms-facts-q-")
    try:
        def elf(rel, text):
            p = os.path.join(wd, *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with io.open(p, "wb") as fh:
                fh.write(b"\x7fELF\x02\x01\x01" + b"\x00" * 9 + text.encode() + b"\x00" * 64)
        elf("Payloads/PS5/ShadowMountPlus/shadowmountplus.elf", "ShadowMount+ v%s 1.7beta6")
        elf("Payloads/PS5/FTP/ftpsrv-ps5.elf", "220-Welcome to ftpsrv")
        elf("Payloads/PS5/OmniPad/OmniPad-PS5-1.0.4.elf", "OmniPad PS5 v%s-b%d Active!")
        elf("Payloads/PS5/kstuff/kstuff.elf", "Welcome To Kstuff Lite 1.11")
        elf("Payloads/PS4/FTP/ftpsrv-ps4.elf", "220-Welcome to ftpsrv")
        elf("Payloads/PS4/PS4Mount PS4/ps4mount-ps4.elf", "PS4Mount 0.4.17-beta <PS4 IP>:8770")
        # A UDP service, so a lane that asks for its port differs here too (ours is checked on the
        # shipped catalogue below).
        elf("Payloads/PS4/nanodns/nanodns-ps4.elf", "nanodns 0.4")
        live = P.apply_curated(P.scan(wd, cur), cur)
        live += P.available_items(cur, live)
        baked = P.build(wd, cur, known={})["items"]
    finally:
        shutil.rmtree(wd, ignore_errors=True)
    real = json.load(io.open(CAT, encoding="utf-8"))["items"]
    longest = longest_rows(real)
    lists = _page_vars(src)
    if "PHB_GOLDHEN_PORTS" not in lists:
        return
    # THE PAGE'S OWN CONSTANTS for the caps, when it names them outside the function
    caps = "\n".join(re.findall(r"^\s*var\s+PHB_[A-Z_]*(?:STEMS|LIVE)[A-Z_]*\s*=\s*\d+[^;]*;", src, re.M))
    js = (lists + "\n" + caps + "\n" + "\n".join(fns) +
          "\nvar R=" +
          json.dumps({"baked": baked, "real": real, "longest": longest,
                      "cases": [c["items"] for c in sq.get("cases") or []]}) + ";\n"
          "console.log(JSON.stringify({b5:phbLiveQuery(R.baked,'PS5'),b4:phbLivePortsQuery(R.baked),"
          "r5:phbLiveQuery(R.real,'PS5'),r4:phbLivePortsQuery(R.real),l5:phbLiveQuery(R.longest,'PS5'),"
          "cq:R.cases.map(function(it){ return phbLiveQuery(it,'PS5'); })}));\n")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the page's queries run in node", (r.stderr or "")[:300])
    if r.returncode:
        return
    g = json.loads(r.stdout)
    ok(P.live_query(live, "PS5") == g["b5"],
       "PS5 ?stems=: the PC's live rows give the page's string over the baked rows",
       "%r / %r" % (P.live_query(live, "PS5"), g["b5"]))
    ok(P.live_ports_query(live) == g["b4"],
       "PS4 ?ports=: the PC's live rows give the page's string over the baked rows",
       "%r / %r" % (P.live_ports_query(live), g["b4"]))
    ok(P.live_query(real, "PS5") == g["r5"] and P.live_ports_query(real) == g["r4"],
       "...and on the shipped catalogue", "%r / %r" % ((P.live_query(real, "PS5"),
                                                         P.live_ports_query(real)), g))
    # THE TABLE'S CASES, ON THE PC AND ON THE PAGE (E7.1)
    for c, page in zip(sq.get("cases") or [], g["cq"]):
        ok(P.live_query(c["items"], "PS5") == c["want"], "PC ?stems= %s" % c["id"],
           "%r want %r" % (P.live_query(c["items"], "PS5"), c["want"]))
        ok(page == c["want"], "page ?stems= %s" % c["id"], "%r want %r" % (page, c["want"]))
    # ...AND THE LONGEST THERE ARE: never over 800 bytes, and the two lanes equal
    lrows = [P.run_stem(it) for it in longest]
    lwant = ",".join(capped(lrows))
    ok(len(longest) == 64 and len(",".join(lrows[:STEMS_MAX])) > STEMS_BYTES,
       "the 48 longest stems there are do not fit 800 bytes - this check can fail", len(longest))
    for lane, q in (("PC", P.live_query(longest, "PS5")), ("page", g["l5"])):
        ok(q == lwant and len(q) <= STEMS_BYTES and len(q.split(",")) <= STEMS_MAX,
           "the %s's ?stems= with the 48 longest stems holds the first that fit 800 bytes, and no more" % lane,
           "%d bytes, %d stems, want %d and %d" % (len(q), len(q.split(",")), len(lwant), len(lwant.split(","))))
    asked = set(P.live_query(real, "PS5").split(","))
    want = set()
    for it in real:
        if it.get("platform") != "PS5":
            continue
        if (it.get("kind") == "payload" and not it.get("ours") and not it.get("place")
                and it.get("shape") != "file"):
            want.add(P.run_stem(it))
        for x in it.get("extras") or []:
            if str(x.get("ext") or "").lower() == ".elf" and not x.get("place"):
                want.add(P.proc_stem(str(x["proc"])) if x.get("proc")
                         else P.proc_stem(str(x.get("stem") or x.get("asset")) + ".elf"))
    # an item with no file, no asset and no process name has no run stem to ask about, and a console-served
    # page never learns whether it runs
    nostem = [i.get("id") for i in real if i.get("platform") == "PS5" and i.get("kind") == "payload"
              and not i.get("place") and i.get("shape") != "file" and not P.run_stem(i)]
    ok(not nostem, "every PS5 payload of the shipped catalogue has a run stem to ask about", nostem)
    # WHAT NOBODY PUBLISHES IS ASKED ABOUT TOO (REWRITTEN 4.0.0: Leonida Menu comes with the app now, and the rule for a file
    # only its user has is held to an invented one). LeonidaLoader_v0.4b.elf runs as "leonidaloader"; the row of a PC that
    # does not hold it says that name - the one it has inside the console's own build - and nothing about either
    # names a project to look up.
    lone = [i for i in real if P.is_carried(i)]
    live_ = [i for i in P.available_items(cur, []) if P.is_carried(i)]
    own_ = [i for i in P.available_items({"payloads": {"lonely-tool": {
        "title": "Lonely", "platform": "PS5", "catalog": True, "local_only": True, "repo": "x/never", "ext": ".elf",
        "marker": "LonelyTool "}}}, [])]
    ok([P.run_stem(i) for i in lone + live_] == ["leonidaloader"] * 2 and "leonidaloader" in asked
       and "leonidaloader" in g["r5"].split(",") and P.proc_stem("LeonidaLoader_v0.4b.elf") == "leonidaloader"
       and [P.run_stem(i) for i in own_] == ["lonely-tool"]
       and not any(i.get(k) for i in lone + live_ + own_ for k in ("repo", "asset", "source_index"))
       and [P.upstream_lanes(i)[0].get("error_code") for i in lone + live_ + own_] == ["no-upstream"] * 3,
       "the console is asked whether LeonidaLoader runs, and nothing looks it up anywhere",
       [(i.get("id"), P.run_stem(i), i.get("file_as")) for i in lone + live_ + own_])
    want.discard("")
    ok(want <= asked and len(want) >= 24,
       "the shipped PS5 query asks about every payload and helper run stem "
       "(48 stems and 800 bytes at most - a catalogue that outgrows either fails here)",
       (len(want), sorted(want - asked)))
    for lane, q in (("PC", P.live_ports_query(real)), ("page", g["r4"])):
        ports = [int(p) for p in q.split(",") if p]
        ok(9090 not in ports and not (set(ports) & set(P.P4_GOLDHEN_PORTS)),
           "...and the %s lane's PS4 query never names 9090 or GoldHEN's ports" % lane, ports)
        # TCP PORTS ONLY, AND NEVER OURS (A7.0, A7.1): a UDP service's port cannot answer a
        # connect, and a console that answered at all is running ours.
        bad = sorted({int(i.get("port") or 0) for i in real
                      if i.get("kind") == "payload" and str(i.get("platform")).upper() == "PS4"
                      and (i.get("ours") or str(i.get("probe") or "").lower() == "udp")}
                     & set(ports))
        ok(not bad and ports, "...and the %s lane's PS4 query asks for no UDP service's port and "
                              "not for ours" % lane, "%s asks %r" % (q, bad))
    return {"longest": P.live_query(longest, "PS5"), "real": P.live_query(real, "PS5")}


# ---- a repository copy of a stem two projects share ----------------------------------------------
def repo_family(cases):
    """E7.3 and D2: a repository copy names a version only when the console says it is this project's - on both
    lanes, whether the catalogue gives the stem to two projects or to one."""
    # REWRITTEN 4.0.0: a copy nobody names the project of was this payload's when the catalogue gives its stem to one.
    # Payload Manager's own repository holds other projects' files under such stems.
    base = next((c for c in cases if c["id"] == "e73-repo-of-another-project"), None)
    ok(bool(base), "the table has a repository copy of a stem two projects share")
    if not base:
        return
    fam = [{"repo": "EchoStretch/kstuff-lite", "title": "kstuff"}, {"repo": "EchoStretch/kstuff-ng", "title": "Kstuff-NG"}]
    feed, want = [], []
    for frm, f, v in (("EchoStretch/kstuff-lite", fam, "v1.02"), ("echostretch/KSTUFF-LITE", fam, "v1.02"),
                      ("", fam, None), (None, fam, None), ("EchoStretch/kstuff-ng", fam, None),
                      ("EchoStretch/kstuff-lite", None, "v1.02"), ("", None, None), (None, None, None),
                      ("EchoStretch/kstuff-ng", None, None)):
        a = json.loads(json.dumps(base["answer"]))
        row = next(p for p in a["state"]["pm"] if p.get("kind") == "repo")
        row.pop("from", None)
        if frm is not None:
            row["from"] = frm
        feed.append({"a": a, "fam": f})
        want.append(v)
    src = io.open(PAGE, encoding="utf-8").read()
    have = [jsfn(src, f) for f in NODE_FUNCS]
    js = (NODE_PRELUDE + _page_vars(src) + "\n" + "\n".join(x for x in have if x) + "\nvar IT=" + json.dumps(base["it"]) +
          ", C=" + json.dumps(feed) + ";\nconsole.log(JSON.stringify(C.map(function(c){ "
          "var r=phbConsoleFacts(IT,c.a,[],false,c.fam); return r.pm_repo?r.pm_repo.v:null; })));\n")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the repository copies of a shared stem run in node", (r.stderr or "")[:300])
    page = json.loads(r.stdout) if r.returncode == 0 else None
    mine = [(P.console_facts(base["it"], P.parse_console_doc(x["a"]), [], fam=x["fam"])["pm_repo"] or {}).get("v")
            for x in feed]
    ok(mine == want, "PC lane: a repository copy of a stem two projects share names a version only as this project's",
       "%r want %r" % (mine, want))
    ok(page == want, "console lane: a repository copy of a stem two projects share names a version only as this "
                     "project's", "%r want %r" % (page, want))


# ---- this app's own folder copy of a stem two projects share ---------------------------------------
def folder_family(cases):
    """D2: the d2-folder cases, through both halves WITH the stem's family. Equal without this PC's known
    versions, and what `expect_shared` says; with them the PC lane also names a copy of a console that names
    no project at all (`expect_shared_pc`); the tile drawn from either block reads `tile_shared`."""
    run = [c for c in cases if "expect_shared" in c]
    ok(len(run) >= 15 and {c["it"]["id"] for c in run} == {"kstuff", "kstuff-ng"}
       and {bool(c["here"]) for c in run} == {True, False} and sum("expect_shared_pc" in c for c in run) >= 2,
       "the table has the folder copy of a stem two projects share, read by both", len(run))
    real, pc, feed = P.known_versions, {}, []
    for c in run:
        fam = page_family(P.family_of(P.item_stem(c["it"]), c["it"]["platform"], c["curated"])) or []
        ok(len(fam) == 2, "%s: its stem is two projects'" % c["id"], fam)

        def con(what=P.console_facts):
            cst = P.parse_console_doc(json.loads(json.dumps(c["answer"])))
            if what is P.console_have:
                return what(c["it"], c["it"]["platform"], cst, [], fam=fam)
            return json.loads(json.dumps(what(c["it"], cst, [], fam=fam)))
        P.known_versions = lambda root=None: {}
        try:
            pc[c["id"]] = (con(), con(P.console_have))
        finally:
            P.known_versions = real
        for k, v in (c.get("expect_shared_pc") or {}).items():
            got = con()
            ok(got[k] == v, "PC lane with what it has proven %s: %s" % (c["id"], k), "got %r want %r" % (got[k], v))
        feed.append({"id": c["id"], "it": c["it"], "a": c["answer"], "fam": fam, "pc": pc[c["id"]][0]})
    src = io.open(PAGE, encoding="utf-8").read()
    have = [jsfn(src, f) for f in NODE_FUNCS]
    js = (NODE_PRELUDE + _page_vars(src) + "\n" + "\n".join(x for x in have if x) + "\nvar C=" + json.dumps(feed) + r""";
tsub=function(k,o){ return k+(o&&o.v?"="+o.v:""); };
var out={};
C.forEach(function(c){
  var con=phbConsoleFacts(c.it,c.a,[],false,c.fam), r={con:con};
  [["tile",con],["tile_pc",c.pc]].forEach(function(p){
    var it=JSON.parse(JSON.stringify(c.it)); it.con=p[1];
    PHB.items=[it].concat(c.fam.map(function(m,i){ return {id:"m"+i,kind:"payload",platform:it.platform,repo:m.repo,asset:it.asset}; }));
    var t=phbTileLine(it); r[p[0]]=[[t.word,t.ver,t.sub],t.tip];
  });
  out[c.id]=r;
});
console.log(JSON.stringify(out));
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the folder copies of a shared stem run in node", (r.stderr or "")[:300])
    if r.returncode:
        return
    page = json.loads(r.stdout)
    for c in run:
        (con, ch), g = pc[c["id"]], page[c["id"]]
        va, vb = _view(con, g["con"])
        ok(va == vb, "with its family, both lanes give %s the same con" % c["id"], sorted(k for k in va if va[k] != vb[k]))
        for lane, b in (("PC", con), ("console", g["con"])):
            bad = dict((k, (b.get(k), v)) for k, v in c["expect_shared"].items() if b.get(k) != v)
            ok(not bad, "%s lane with its family %s" % (lane, c["id"]), "got, want: %r" % bad)
        for k in ("tile", "tile_pc"):
            ok(g[k] == [c["tile_shared"], c["tips_shared"]], "with its family, %s %s" % (k, c["id"]),
               "got %r want %r" % (g[k], [c["tile_shared"], c["tips_shared"]]))
        # WHAT THE UPDATES LIST ASKS ABOUT is what console_have calls held: never by another project's file.
        # (a program that runs from a file since gone is held by the console's record of that start)
        want = bool(c["expect_shared"]["held"] or c["expect_shared"]["version_from"] == "running")
        ok(bool(ch["held"]) is want and (bool(c["expect_shared"]["pb"]) or not ch["note"])
           and (want or (ch["from"] in ("", "folder") and not (ch["size"] or ch["sha"]))),
           "PC lane with its family %s: console_have holds %s" % (c["id"], "it" if want else "nothing"),
           dict((k, ch[k]) for k in ("held", "have", "from", "size", "sha", "note")))


# ---- the longest question the page ever asks (4.0.0, CONTRACT E7.1) --------------------------------
def longest_question():
    """phbLoad, run: everything it can put in one GET /api/payloads of a console's own page at once - that
    console's id, the 48 longest stems there are, more watched titles than it takes, its signature - is
    under 1000 bytes, where the PS5 refuses a request target of 1024. Titles go first when it is full."""
    src = io.open(PAGE, encoding="utf-8").read()
    fns = [jsfn(src, f) for f in ("phbLoad", "phbStem", "phbRunStem", "phbLiveQuery", "phbLivePortsQuery")]
    ok(all(fns), "the page has phbLoad and what its question is made of")
    if not all(fns):
        return
    real = json.load(io.open(CAT, encoding="utf-8"))["items"]
    feed = {"longest": longest_rows(real), "real": real}
    js = (NODE_PRELUDE + _page_vars(src) + "\n" + "\n".join(fns) + "\nvar F=" + json.dumps(feed) + r""";
var URLS=[], PROFILE={platform:""};
function apiAt(b,u){ URLS.push(u); return Promise.resolve(null); }
function toast(){}
(async function(){
  var out={}, i;
  for(var k in F) for(var plat in {PS5:1,"":1}) for(var n in {0:1,40:1}){
    PHB.console="25301f11020487ef"; PHB.onConsole=true; PHB.cat={items:F[k]}; PHB.conApi=2; PHB.items=[1];
    PHB.sig="9f3c1a0b7d2e4f61"; PHB.watchTids={}; PROFILE.platform=plat; PHB.platform=plat; URLS=[];
    for(i=0;i<Number(n);i++) PHB.watchTids["PPSA"+String(90000+i)]=1;
    await phbLoad(true);
    out[k+"|"+plat+"|"+n]=URLS[0];
  }
  console.log(JSON.stringify(out));
})();
""")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the page's whole question runs in node", (r.stderr or "")[:400])
    if r.returncode:
        return
    g = json.loads(r.stdout)
    ok(all(u and u.startswith("/api/payloads?") for u in g.values()) and len(g) == 8, "...and is asked every time", g)
    over = dict((k, len(u)) for k, u in g.items() if len(u) >= 1000)
    ok(not over, "the longest question the page can ask stays under 1000 bytes", over)

    def part(k, name):
        m = re.search(r"[?&]%s=([^&]*)" % name, g[k])
        return m.group(1).split(",") if m else []
    ok(len(part("real|PS5|40", "tids")) == 16 and len(part("real|PS5|0", "stems")) >= 24
       and part("longest|PS5|40", "stems") == part("longest|PS5|0", "stems")
       and 0 < len(part("longest|PS5|40", "tids")) < 16
       and all("sig=" in u and "console=" in u for u in g.values()),
       "...with every stem, the signature and as many watched titles as fit, none cut short",
       dict((k, (len(u), len(part(k, "tids")))) for k, u in g.items()))


# ---- the PS5's own half (4.0.0, CONTRACT E7.1, E7.12) -------------------------------------------
# server.c, run: the code and the stubs tools/test_pldmgr_c.py lifts and compiles (its program 2 body, its
# pretend Payload Manager and its pretend "/"), with a driver of this file's own. What a console answers is
# decided by that code, not by a second copy of it here.
PACK_KEY = "switch-ui"
PACK_AT = "/data/prosperoeden/launchers/switch-ui"
# What tools/sync_payload_bins.py generates for a pack to keep its hands off: every entry's data folders and
# app roots, "/path" or "NAME:/path". ProsperoEden's own root is one - a pack INSIDE it is the whole point.
PROTECT_ROWS = ("PPSA01325:/data/prosperoeden", "/data/otherapp/launchers/switch-ui", "EMU1:/data/emu/a/b/saves",
                "/data/prosperoeden/themes/switch-ui")
PROTECT_STRINGS = ("static const char *const PAYLOAD_PACK_PROTECT[] = { %s };\n"
                   "#define PAYLOAD_PACK_PROTECT_COUNT "
                   "((int)(sizeof(PAYLOAD_PACK_PROTECT)/sizeof(PAYLOAD_PACK_PROTECT[0])))\n"
                   % ", ".join('"%s"' % r for r in PROTECT_ROWS))
PROTECT_STRUCTS = PROTECT_STRINGS.replace("static const char *const PAYLOAD_PACK_PROTECT[]",
                                          "static const struct { const char *path; } PAYLOAD_PACK_PROTECT[]") \
    .replace("{ %s }" % ", ".join('"%s"' % r for r in PROTECT_ROWS),
             "{ %s }" % ", ".join('{ "%s" }' % r for r in PROTECT_ROWS))

CONSOLE_DRIVER = r"""
/* ---- this file's own driver ---- */
static void settle_c(void) {
    for (int i = 0; i < 1500; i++) {
        pthread_mutex_lock(&g_job_mtx);
        int busy = g_job.state == JOB_DOWNLOAD || g_job.state == JOB_INSTALL;
        pthread_mutex_unlock(&g_job_mtx);
        if (!busy) { usleep(30000); return; }
        usleep(20000);
    }
}
static void cp_c(const char *from, const char *to) {
    FILE *i = fopen(from, "rb"), *o = fopen(to, "wb");
    char b[8192]; size_t n;
    while (i && o && (n = fread(b, 1, sizeof(b), i)) > 0) fwrite(b, 1, n, o);
    if (i) fclose(i);
    if (o) fclose(o);
}
/* one GET as the accept loop takes it: the target whole, or refused (N5) - then the route */
static void ask_c(const char *name, const char *target, const char *run) {
    char buf[4096], path[ACCEPT_PATH];
    proc_clear();
    if (run[0]) proc_add(run, 4321);
    pm_flush();
    snprintf(buf, sizeof(buf), "GET %s HTTP/1.1\r\nHost: 127.0.0.1:8710\r\n\r\n", target);
    if (request_target(buf, path, sizeof(path)) < 0) { dump(name, "{\"refused\":true}"); return; }
    char *d = pl_payloads_reply(path);
    dump(name, d ? d : "{\"none\":true}");
    free(d);
}
static char *vf_c(void) {                        /* state.vfile's text of one answer */
    static char out[4000];
    char *d = pl_payloads_reply("/api/payloads");
    const char *a = d ? strstr(d, "\"vfile\":[") : NULL, *e = a ? strchr(a, ']') : NULL;
    snprintf(out, sizeof(out), "%.*s", a && e ? (int)(e - a + 1) : 0, a ? a : "");
    free(d);
    return out;
}
#define ASKP(name, sha, map) "/api/payloads/apply?action=pack&name=" name "&sha=" sha "&pack=" map "&item=switchlauncher"

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    char p[900], q[900], zip[900], src[900];
    {
        const char *hx[5] = { HEX_B_SMP, HEX_B_FTP, HEX_B_INST, HEX_B_KST, HEX_B_P4M };
        static const char *NM[5] = { "shadowmount", "ftpsrv", "pms-installer", "kstuff", "ps4mount" };
        static const char *FN[5] = { "shadowmountplus.elf", "ftpsrv.elf", "pms-installer.elf", "kstuff.elf", "ps4mount.elf" };
        for (int i = 0; i < 5; i++) {
            size_t n = unhex(hx[i], g_blob[i]);
            PAYLOAD_BUNDLE[i].name = NM[i]; PAYLOAD_BUNDLE[i].filename = FN[i];
            PAYLOAD_BUNDLE[i].data = g_blob[i]; PAYLOAD_BUNDLE[i].end = g_blob[i] + n;
        }
    }
    mkdirs(PB_DIR); mkdirs(TAKEN_DIR);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local", ROOTDIR); mkdirs(p);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/.layout", ROOTDIR); put(p, "2\n");
    static int lpm;
    {
        int one = 1;
        lpm = socket(AF_INET, SOCK_STREAM, 0);
        setsockopt(lpm, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
        struct sockaddr_in a; memset(&a, 0, sizeof(a));
        a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001);
        bind(lpm, (struct sockaddr *)&a, sizeof(a)); listen(lpm, 16);
        socklen_t al = sizeof(a); getsockname(lpm, (struct sockaddr *)&a, &al);
        g_pm_port = ntohs(a.sin_port);
        pthread_t t; pthread_create(&t, NULL, pm_thread, &lpm); pthread_detach(t);
    }

    /* ---- E7.1: every question of the table and of the two lanes ---- */
    for (int i = 0; i < NASKS; i++) ask_c(ASKS[i].name, ASKS[i].target, ASKS[i].run);

    /* ---- E7.1: EVERY payload asked about runs, and the whole bundle beside them - each with a name as long as a
       question of forty-eight can carry - so a list with no room for them all is seen to leave one out ---- */
    {
        char tg[1200], buf[4096], path[ACCEPT_PATH];
        size_t l = (size_t)snprintf(tg, sizeof(tg), "/api/payloads?stems=");
        proc_clear();
        /* (process numbers no machine gives: this program's own is left out of every list, and it was one of 2000-2047 once) */
        for (int i = 0; i < PAYLOAD_BUNDLE_COUNT; i++) proc_add(PAYLOAD_BUNDLE[i].filename, 5000000 + i);
        for (int i = 0; i < 48; i++) {
            char nm[64];
            snprintf(nm, sizeof(nm), "a-longer-name-of-%c%c", 'a' + i / 26, 'a' + i % 26);
            l += (size_t)snprintf(tg + l, sizeof(tg) - l, "%s%s", i ? "," : "", nm);
            snprintf(nm, sizeof(nm), "a-longer-name-of-%c%c.elf", 'a' + i / 26, 'a' + i % 26);
            proc_add(nm, 5001000 + i);
        }
        pm_flush();
        snprintf(buf, sizeof(buf), "GET %s HTTP/1.1\r\nHost: 127.0.0.1:8710\r\n\r\n", tg);
        char *d = request_target(buf, path, sizeof(path)) < 0 ? NULL : pl_payloads_reply(path);
        dump("every-one-runs", d ? d : "{\"none\":true}");
        free(d);
        proc_clear(); pm_flush();
    }
    /* ---- sixteen titles asked about, every one installed: what the sixteenth is made of is said too ---- */
    {
        char tg[600];
        size_t l = (size_t)snprintf(tg, sizeof(tg), "/api/payloads?tids=");
        for (int i = 0; i < 17; i++) {                          /* the seventeenth is past what one question holds */
            char d16[900], pk[960];
            snprintf(d16, sizeof(d16), "%s/CUSA4%04d", APP_DATA_ROOTS[0], i); mkdirs(d16);
            snprintf(pk, sizeof(pk), "%s/app.pkg", d16); put(pk, "a package with bytes in it");
            l += (size_t)snprintf(tg + l, sizeof(tg) - l, "%sCUSA4%04d", i ? "," : "", i);
        }
        char *d = pl_payloads_reply(tg);
        dump("sixteen-titles", d ? d : "{\"none\":true}");
        free(d);
        for (int i = 0; i < 17; i++) { char d16[900]; snprintf(d16, sizeof(d16), "%s/CUSA4%04d", APP_DATA_ROOTS[0], i); rmtree(d16); }
    }

    /* ---- B3 / H32: the format the lister gives a file ---- */
    for (int i = 0; i < NIMGS; i++) {
        char fmt[12], what[400];
        snprintf(p, sizeof(p), "%s/imgs/%s", ROOTDIR, IMGS[i].file);
        int fd = open(p, O_RDONLY);
        lib_image_format(fd, p, fmt, sizeof(fmt));
        if (fd >= 0) close(fd);
        snprintf(what, sizeof(what), "the USB lister: %s", IMGS[i].what);
        ok(fd >= 0 && !strcmp(fmt, IMGS[i].want), what);
        if (strcmp(fmt, IMGS[i].want)) printf("  (%s reads \"%s\", want \"%s\")\n", IMGS[i].file, fmt, IMGS[i].want);
    }

    /* ---- E7.12: an installed data pack's version, where the version files are ---- */
    const char *r;
    snprintf(p, sizeof(p), "%s/data/prosperoeden/games", ROOTDIR); mkdirs(p);
    mkdirs(PL_PACK_DIR);
    snprintf(src, sizeof(src), "%s/src/pack.zip", ROOTDIR);
    snprintf(zip, sizeof(zip), "%s/SwitchLauncher-1.005.000.zip", PL_PACK_DIR);
    ok(!strstr(vf_c(), "switchlauncher"), "E7.12: no pack was ever put in place - state.vfile names none");
    g_post_req = REQ_MARKED;
    cp_c(src, zip);
    r = route(pl_route_apply, ASKP("SwitchLauncher-1.005.000.zip", SHA_PACK, SPEC_OK));
    settle_c();
    ok(has(r, "\"started\":true") && strstr(vf_c(), "{\"n\":\"switchlauncher\",\"v\":\"1.005.000\"}"),
       "E7.12: once a pack is in place, state.vfile says its version under the item's name - from its manifest.json");
    snprintf(q, sizeof(q), "%s" PACK_AT_S "/manifest.json", ROOTDIR);
    put(q, "{\"name\":\"switch-ui\",\"version\":\"1.006.000\"}");
    ok(strstr(vf_c(), "{\"n\":\"switchlauncher\",\"v\":\"1.006.000\"}") && !strstr(vf_c(), "1.005.000"),
       "E7.12: ...the folder as it is NOW: a pack that updated itself reads its new version");
    put(q, "{\"version\":\"12345678901234567890123456789012345678901234567890123456789012345\"}");
    ok(!strstr(vf_c(), "switchlauncher"), "E7.12: ...a version over 64 bytes is no version - never cut");
    put(q, "{\"version\":\"1.0\x01x\"}");
    ok(!strstr(vf_c(), "switchlauncher"), "E7.12: ...nor is one that is not printable text");
    put(q, "{\"version\":\"1.007.000\"}");
    /* a half-written record, one whose line did not arrive whole, and one that names a folder no pack goes in */
    snprintf(p, sizeof(p), "%s/.half.part-1-2", PL_PACK_DIR); put(p, PACK_AT_S "\n");
    snprintf(p, sizeof(p), "%s/.cut", PL_PACK_DIR); put(p, PACK_AT_S);
    snprintf(p, sizeof(p), "%s/.shallow", PL_PACK_DIR); put(p, "/data/prosperoeden\n");
    snprintf(q, sizeof(q), "%s/data/prosperoeden/manifest.json", ROOTDIR); put(q, "{\"version\":\"6.6.6\"}");
    r = vf_c();
    ok(strstr(r, "{\"n\":\"switchlauncher\",\"v\":\"1.007.000\"}") && !strstr(r, "half") && !strstr(r, "\"cut\"") &&
       !strstr(r, "6.6.6"),
       "E7.12: a half-written record, a cut line and a folder no pack may go in are never reported");
    /* a start: a half-written record goes, the records stay */
    pl_pack_sweep();
    snprintf(p, sizeof(p), "%s/.half.part-1-2", PL_PACK_DIR);
    ok(!exists(p) && strstr(vf_c(), "{\"n\":\"switchlauncher\",\"v\":\"1.007.000\"}"),
       "E7.12: the start's sweep clears a half-written record and keeps where each pack is");
    snprintf(p, sizeof(p), "%s" PACK_AT_S, ROOTDIR); rmtree(p);
    ok(!strstr(vf_c(), "switchlauncher"), "E7.12: ...and a pack whose folder was removed is not reported");

    /* ---- E7.12: a pack never is, and never holds, what the generated PAYLOAD_PACK_PROTECT names ---- */
    cp_c(src, zip);
    r = route(pl_route_apply, ASKP("SwitchLauncher-1.005.000.zip", SHA_PACK, "switch-ui:/data/otherapp/launchers/switch-ui"));
    ok(!strcmp(g_status, "400 Bad Request") && has(r, "\"why\":\"protected\""),
       "E7.12: a map onto a folder PAYLOAD_PACK_PROTECT names is refused (protected)");
    r = route(pl_route_apply, ASKP("SwitchLauncher-1.005.000.zip", SHA_PACK, "b:/data/emu/a/b"));
    ok(!strcmp(g_status, "400 Bad Request") && has(r, "\"why\":\"protected\""),
       "E7.12: ...and one that HOLDS such a folder (its NAME:/path shape)");
    snprintf(p, sizeof(p), "%s/data/prosperoeden/themes", ROOTDIR); mkdirs(p);
    {
        char why[40] = {0};
        int id = pl_pack_job_start("switchlauncher", zip, SHA_PACK, "switch-ui:/data/prosperoeden/themes/switch-ui", why, sizeof(why));
        settle_c();
        snprintf(p, sizeof(p), "%s/data/prosperoeden/themes/switch-ui", ROOTDIR);
        ok(id > 0 && !strcmp(g_job.why, "protected") && !exists(p),
           "E7.12: the pack's own job is held to the whole list too - nothing written there");
    }
    cp_c(src, zip);
    r = route(pl_route_apply, ASKP("SwitchLauncher-1.005.000.zip", SHA_PACK, SPEC_OK));
    settle_c();
    ok(has(r, "\"started\":true") && strstr(vf_c(), "{\"n\":\"switchlauncher\",\"v\":\"1.005.000\"}"),
       "E7.12: ...and a pack INSIDE a named folder (switch-ui in ProsperoEden's) is put in place as before");

    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
"""

# pl_pack_protect alone, under each shape of the generated table and without it, and with a heap that refuses
PROTECT_DRIVER = r"""
int main(void) {
    (void)t_malloc; (void)&g_pack_lock;             /* a build with no table uses neither */
    const char *a = pl_pack_protect(), *b = pl_pack_protect();
    printf("%s|%s|%s\n", a ? a : "(null)", b ? b : "(null)", a == b ? "same" : "other");
    return 0;
}
"""


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def cc_run(work, name, text, flags=""):
    """Compile `text` in WSL (warnings are errors when `flags` says so) and run it: (rc, output)."""
    io.open(os.path.join(work, name), "w", encoding="utf-8", newline="\n").write(text)
    exe = "/tmp/pms-facts-%s-%d" % (name.replace(".", "-"), os.getpid())
    cmd = ('cc -O1 %s -pthread -I "%s" -DROOTDIR=\'"%s"\' -o %s "%s" && %s; rc=$?; rm -f %s; exit $rc'
           % (flags or "-w", wsl_path(os.path.join(ROOT, "shared")), wsl_path(work), exe,
              wsl_path(os.path.join(work, name)), exe, exe))
    r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=600)
    return r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()


def c_str(x):
    return json.dumps(x, ensure_ascii=True)


def pack_zip():
    import zipfile
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(PACK_KEY + "/manifest.json", b'{"name": "switch-ui", "version": "1.005.000"}')
        z.writestr(PACK_KEY + "/index.html", b"<html>1.005</html>")
    return bio.getvalue()


def image_files(root):
    """The files the lister is shown: [(file, the format it must read, what that says)]."""
    pfs = struct.pack("<QQ", 2, 20130315)                       # as every real .ffpfsc starts (H32)
    ufs = [(0x1055C, struct.pack("<I", 0x19540119))]
    rows = [
        ("pfs.ffpkg", [(0, pfs)], "FFPFS",
         "a .ffpkg whose bytes are a plain PFS image reads FFPFS - not FFPFSC, whose rule a PFS superblock meets too"),
        ("pfs.exfat", [(0, pfs)], "FFPFS", "...and so does a .exfat"),
        ("pfs.ffpfsc", [(0, pfs)], "FFPFSC", "a .ffpfsc is judged by its own rule first: a PFS superblock there is FFPFSC"),
        ("pfs.ffpfs", [(0, pfs)], "FFPFS", "...and the same bytes named .ffpfs read FFPFS"),
        ("pfsc.ffpkg", [(0, b"PFSC")], "FFPFSC", "only PFSC at its start makes a file of another name FFPFSC"),
        ("ufs.ffpkg", ufs, "FFPKG", "a .ffpkg with its own magic is FFPKG"),
        ("both.ffpkg", [(0, pfs)] + ufs, "FFPKG",
         "...its own extension's rule before any other: a .ffpkg that meets both its own and .ffpfs's is FFPKG"),
        ("both.ffpfsc", [(0, pfs)] + ufs, "FFPFSC", "...and the same bytes named .ffpfsc are FFPFSC"),
        ("exfat.ffpfsc", [(3, b"EXFAT   ")], "EXFAT", "bytes beat a wrong name: a .ffpfsc that is an exFAT image reads EXFAT"),
        ("none.exfat", [(0, b"nothing")], "", "a file with no image magic reads no format"),
    ]
    d = os.path.join(root, "imgs")
    os.makedirs(d, exist_ok=True)
    for name, runs, _want, _what in rows:
        b = bytearray(b"\xa5" * 0x11000)
        for at, raw in runs:
            b[at:at + len(raw)] = raw
        with io.open(os.path.join(d, name), "wb") as fh:
            fh.write(bytes(b))
    return [(a, w, t) for a, _r, w, t in rows]


def console_asks(doc, asks):
    """Every question the PS5's code is asked: [(name, target, the program that runs, stems it must have
    asked about | None = refused, what that says)]."""
    sig = "&sig=0123456789abcdef"
    tids = "&tids=" + ",".join("PPSA%05d" % (30000 + i) for i in range(16))
    out = []
    for c in (doc.get("stems_query") or {}).get("cases") or []:
        w = c["want"].split(",")
        out.append(("q-" + c["id"], "/api/payloads?stems=" + c["want"], w[-1] + ".elf", w,
                    "the PS5 asks about every stem of %s" % c["id"]))
        if len(",".join(c["stems"])) < 900 and len(c["stems"]) > STEMS_MAX:
            out.append(("all-" + c["id"], "/api/payloads?stems=" + ",".join(c["stems"]), c["stems"][STEMS_MAX] + ".elf",
                        c["stems"][:STEMS_MAX],
                        "the PS5 holds 48 stems and no more: the 49th of %s is not asked about, though it runs" % c["id"]))
    for k, what in (("longest", "the 48 longest stems there are, as the two lanes ask them"),
                    ("real", "the shipped catalogue's own question")):
        if asks.get(k):
            w = asks[k].split(",")
            out.append(("lane-" + k, "/api/payloads?stems=" + asks[k] + tids + sig, w[-1] + ".elf", w,
                        "the PS5 takes %s, with sixteen titles and a signature beside them" % what))
    s63, s64 = "a" * 63, "b" * 64
    out.append(("w63", "/api/payloads?stems=%s,omnipad" % s63, s63 + ".elf", [s63, "omnipad"],
                "a stem of 63 characters is asked about whole"))
    out.append(("w64", "/api/payloads?stems=%s,omnipad" % s64, s64[:63] + ".elf", ["omnipad"],
                "a longer one is skipped, never cut to another payload's name - and the next is still asked about"))
    base = "/api/payloads?stems=omnipad&x="
    out.append(("t1023", base + "y" * (1023 - len(base)), "", ["omnipad"], "a request target of 1023 bytes is answered (N5)"))
    out.append(("t1024", base + "y" * (1024 - len(base)), "", None, "...and one of 1024 is refused - why the query stops at 800"))
    return out


def console_half(doc, asks):
    """E7.1 and E7.12 on the PS5's own code, compiled and run (see the top of this section)."""
    if not shutil.which("wsl"):
        print("  SKIP: no WSL here - the PS5's own half compiles server.c's code there")
        return
    sys.path.insert(0, HERE)
    import test_pldmgr_c as T                                      # noqa: E402 - the lifter and its stubs
    text = io.open(SERVER_C, encoding="utf-8", errors="replace").read()
    lines = text.split("\n")
    body, why = T.program2(text, lines)
    load, why2 = T.load_route(text)
    own = [T.defn(lines, f) for f in ("request_target", "lib_image_format")]
    prot = T.defn(lines, "pl_pack_protect")
    prot_list = T.region(lines, "#define PL_PACK_PROTECT", "#define PL_PACK_PROTECT")
    acc = re.findall(r'^\s*char path\[(\d+)\] = "/";', text, re.M)
    helpers = T.DRIVER2.split(T.HELPERS_END7)[0]
    ok(bool(body and load and all(own) and prot and prot_list) and len(acc) == 1,
       "server.c's question reader, its reply and its pack lane are found (nothing is checked without them)",
       (why, why2, [bool(x) for x in own], bool(prot), acc))
    if not (body and load and all(own) and prot and prot_list and len(acc) == 1):
        return
    root = tempfile.mkdtemp(prefix="pms-facts-c-")
    try:
        os.makedirs(os.path.join(root, "data"))
        os.makedirs(os.path.join(root, "src"))
        pz = pack_zip()
        with io.open(os.path.join(root, "src", "pack.zip"), "wb") as fh:
            fh.write(pz)
        imgs = image_files(root)
        qs = console_asks(doc, asks)
        defs = ["#define ACCEPT_PATH %s" % acc[0], '#define SHA_PACK "%s"' % hashlib.sha256(pz).hexdigest(),
                '#define PACK_AT_S "%s"' % PACK_AT, '#define SPEC_OK "%s:%s"' % (PACK_KEY, PACK_AT),
                "static const struct { const char *name, *target, *run; } ASKS[] = {\n%s\n};"
                % ",\n".join("  { %s, %s, %s }" % (c_str(n_), c_str(t), c_str(r)) for n_, t, r, _w, _s in qs),
                "#define NASKS ((int)(sizeof(ASKS)/sizeof(ASKS[0])))",
                "static const struct { const char *file, *want, *what; } IMGS[] = {\n%s\n};"
                % ",\n".join("  { %s, %s, %s }" % (c_str(f), c_str(w), c_str(t)) for f, w, t in imgs),
                "#define NIMGS ((int)(sizeof(IMGS)/sizeof(IMGS[0])))"]
        prog = "\n".join([T.PRELUDE, T.prelude2(), PROTECT_STRINGS, body, load, "\n".join(own), helpers, "\n".join(defs),
                          CONSOLE_DRIVER])
        rc, out = cc_run(root, "facts.c", prog)
        last = (out.splitlines() or [""])[-1]
        m = re.search(r"(\d+) check\(s\), (\d+) failure\(s\)$", last)
        ok(bool(m) and int(m.group(1)) >= 22 and (rc == 0) == (m.group(2) == "0"),
           "the PS5's own half compiles and runs, every check of it", out[-1500:])
        for ln in out.splitlines():
            if ln.startswith("FAIL: "):
                ok(False, "PS5: " + ln[6:])
        if m:
            n[0] += int(m.group(1)) - int(m.group(2))
        bundled = {"shadowmountplus", "ftpsrv", "pms-installer", "kstuff", "ps4mount"}
        for name, target, run, want, what in qs:
            p = os.path.join(root, "doc-%s.json" % name)
            try:
                d = json.load(io.open(p, encoding="utf-8"))
            except (OSError, ValueError) as e:
                ok(False, "PS5: " + what, repr(e))
                continue
            if want is None:
                ok(d == {"refused": True}, "PS5: " + what, sorted(d)[:4])
                continue
            st = d.get("state") or {}
            asked = [x for x in st.get("live_asked") or [] if x not in bundled]
            ok(asked == [x for x in want if x not in bundled] and not d.get("truncated")
               and len(st.get("live_asked") or []) == len(set(st.get("live_asked") or []) | set(want)),
               "PS5: " + what, "%d asked, want %d: %r" % (len(asked), len(want), [x for x in want if x not in
                                                                                  (st.get("live_asked") or [])][:6]))
            stem = P.proc_stem(run) if run else ""
            if stem and stem in want:
                ok({"n": stem, "pid": 4321} in (st.get("live_x") or []) or stem in bundled,
                   "PS5: ...and the last of them, which runs, is found running (%s)" % name, st.get("live_x"))
            elif run:
                ok(not [x for x in st.get("live_x") or [] if x.get("pid") == 4321],
                   "PS5: ...and nothing is called running that was not asked about (%s)" % name, st.get("live_x"))
        # the room behind the question: every asked payload and the whole bundle running, sixteen titles
        def doc_of(name):
            try:
                return json.load(io.open(os.path.join(root, "doc-%s.json" % name), encoding="utf-8"))
            except (OSError, ValueError) as e:
                return {"error": repr(e)}
        dr = doc_of("every-one-runs")
        sr = dr.get("state") or {}
        longs = ["a-longer-name-of-%s%s" % (chr(97 + i // 26), chr(97 + i % 26)) for i in range(STEMS_MAX)]
        every = sorted(list(bundled) + longs)
        ok(sorted(x.get("n") for x in sr.get("live_x") or []) == every
           and sorted(sr.get("live") or []) == sorted(s + ".elf" for s in every)
           and sorted(sr.get("live_asked") or []) == every and "truncated" not in dr,
           "PS5: forty-eight asked payloads and the bundle all run - live, live_x and live_asked name every one, "
           "nothing cut",
           "live %d, live_x %d, asked %d of %d, truncated %r %s" % (
               len(sr.get("live") or []), len(sr.get("live_x") or []), len(sr.get("live_asked") or []), len(every),
               dr.get("truncated"), dr.get("error") or ""))
        dt = doc_of("sixteen-titles")
        want16 = ["CUSA4%04d" % i for i in range(16)]
        got16 = [x.get("t") for x in (dt.get("state") or {}).get("apps_st") or []]
        ok(got16 == want16 and all(x.get("k") == "pkg" and x.get("s") for x in (dt.get("state") or {}).get("apps_st") or [])
           and len((dt.get("state") or {}).get("apps") or []) == 17 and "truncated" not in dt,
           "PS5: sixteen titles asked about, all installed - apps_st says what each is, the sixteenth too",
           "%d: %r %s" % (len(got16), got16[-2:], dt.get("error") or ""))
        # the page's whole question fits too: its console id, the stems, sixteen watched titles, its signature
        whole = len("/api/payloads?console=%s&stems=" % ("f" * 16)) + len(asks.get("real") or "") + \
            len("&tids=") + 16 * 10 - 1 + len("&sig=") + 16
        ok(bool(asks.get("real")) and whole < int(acc[0]),
           "the page's longest question about the shipped catalogue fits the PS5's request target", whole)
        # ---- the list a pack is held to, under every shape of the generated table ----
        head = ("#define _GNU_SOURCE\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n#include <pthread.h>\n"
                "static pthread_mutex_t g_pack_lock = PTHREAD_MUTEX_INITIALIZER;\n"
                "static int g_refuse;\nstatic void *t_malloc(size_t n) { if (g_refuse) { g_refuse--; return NULL; } "
                "return malloc(n); }\n")
        ours = re.search(r'#define PL_PACK_PROTECT\s+"([^"]*)"', prot_list).group(1)
        whole_list = ",".join([ours] + list(PROTECT_ROWS))
        lifted = prot_list + "\n" + prot.replace("malloc(", "t_malloc(")
        for label, table, want in (("an array of strings", PROTECT_STRINGS, whole_list),
                                   ("rows whose first field is the string", PROTECT_STRUCTS, whole_list),
                                   ("no table (a header generated before it)", "", ours)):
            rc, out = cc_run(root, "protect.c", head + table + lifted + PROTECT_DRIVER, "-Wall -Wextra -Werror")
            ok(rc == 0 and out == "%s|%s|same" % (want, want),
               "PS5: pl_pack_protect is ours and every row of PAYLOAD_PACK_PROTECT, whole - with %s" % label, out[-600:])
        rc, out = cc_run(root, "protect.c", head + PROTECT_STRINGS + lifted +
                         PROTECT_DRIVER.replace("int main(void) {", "int main(void) {\n    g_refuse = 1;"), "-Wall -Wextra -Werror")
        ok(rc == 0 and out == "(null)|%s|other" % whole_list,
           "PS5: ...a heap with no room gives no list at all - never a shorter one - and the next ask builds it", out[-600:])
    finally:
        shutil.rmtree(root, ignore_errors=True)


def main():
    args = set(sys.argv[1:])
    doc = json.load(io.open(CASES, encoding="utf-8"))
    cases = check_fixture(doc)
    legacy_rows = update_rows_legacy()
    check_update_rows_legacy(legacy_rows)
    import time
    _now = int(time.time())
    run = [dict(c, answer=resolve_now(c.get("answer"), _now))
           for c in cases + legacy_rows + pack_cases(doc) + boot_cases(doc) + started_cases(doc)]
    doc["_run"] = run
    if "--fixture-only" not in args:
        both = not ({"--py", "--node", "--console"} & args)
        pc = py_half(run) if (both or "--py" in args) else None
        page = node_half(run, pc) if (both or "--node" in args) else None
        if pc is not None and page is not None:
            for c in run:
                a = (pc.get(c["id"]) or (None,))[0]
                b = (page.get(c["id"]) or {}).get("con")
                if a is None or b is None:
                    continue
                va, vb = _view(a, b)
                ok(va == vb, "both lanes give %s the same con" % c["id"],
                   sorted(k for k in va if va[k] != vb[k]))
        if both or "--console" in args:
            asks = queries(doc)
            console_half(doc, asks or {})
        if both:
            works_half(doc, pc)
            family_half(cases)
            rest_questions()
            name_rule()
            strip_rule()
            repo_family(cases)
            folder_family(cases)
            longest_question()
    print("test_console_facts: %s (%d checks, %d cases)" % ("FAIL" if fails else "OK", n[0],
                                                           len(cases)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
