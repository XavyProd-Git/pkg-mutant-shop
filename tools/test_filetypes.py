#!/usr/bin/env python3
"""The file-type classifier, run - every case of its spec through every implementation it names.

WHY. Four package readers and five extension lists disagreed about what a file is, extensions were
trusted over bytes, and a PS5 package was read as a PS4 one by its name. One spec now says what each
file is: tools/fixtures/filetype_cases.json. Each case names the implementations that must give its
answer - "py" companion/filetypes.py, "js" the page's ftFromHead in web/index.html, "c"
shared/pms_ftype.h - and this file runs py and js (tools/test_ftype_c.py runs c).

  table     the spec itself: unique ids, every case names py, langs from the known three, the
            five verdict keys in every expect, kinds / actions / warns / whys from the closed sets
            (no place_data), every kind and action has a case, every file type the app handles
            has a case, runs inside the file; a lane named by a case but run by nothing is red;
            the spec's _vocabulary equals filetypes' closed sets; every format in MAGIC_PROVEN
            rests on a "measured" case (a real image's bytes its rule reads and its size, named
            Measured_<n>, never a real file's name) - .ffpfsc on three heads read on a real PS5.
  py        every case through filetypes.classify / classify_folder, plus the verdict's shape.
  js        every case tagged js through the page's real ftFromHead in node, handed the slices the
            page reads; with none tagged the lane says so loudly, and the runner proves itself on a
            fake page.
  c         the cases tagged c are counted; tools/test_ftype_c.py must exist to run them.
  probes    elf_kind, is_cheat_json, is_firmware, IMAGE_MAGIC_OK, image_check, pfsc_head_ok (.ffpfsc:
            a PFS superblock at 8 of any version, or PFSC at 0 - PFSC_PROBES), MOUNT_EXTS and
            MAGIC_PROVEN, classify never raising, a cue sheet of blank lines in linear time, and no
            read longer than 1 MiB.
  packages  the classifier and the companion's package reader agree: every package of the shared
            builder (tools/fixtures/pkg_builder.py) reads as the builder says, none of its malformed
            files makes the classifier fail, every package case of the spec, written out whole,
            gets the same facts from classify() as from pkg_meta.parse_pkg(), and the classifier
            never reads a FIH's origin-param.json (only a LIH has an origin version).
  cheats    every file of the shipped cheat library still classifies as a cheat or a patch.
  twins     the three homes of the shared lists hold the same values: filetypes.MAGIC_PROVEN, the
            page's FT.magicProven and shared/pms_ftype.h PMS_FT_MAGIC_PROVEN (.ffpfsc in 4.0.0, and
            only it); the page's ftPfscOk answers every PFSC_PROBES head as filetypes.pfsc_head_ok
            (one .ffpfsc rule); MOUNT_EXTS / PROBE_EXTS and the page's FT.mountExts / FT.probeExts;
            and the needs sentence: filetypes._pkg_needs and the page's ftPkgNeeds, on the same
            inputs (NEEDS_PROBES - tools/test_ftype_c.py holds pms_ft_pkg_needs to them too), name
            only a whole ASCII title id and a version holding no character up to U+0020.
  labels    no line of the file-type twins' files names a work wave or a review (R6): they go to
            GitHub, and a check name is printed.

Bytes are synthetic (the case table, the shared builder); the cheat library is the repo's own.
Nothing is written but temporary files and folders. Exit 0 when everything holds; 1 otherwise.

    python tools/test_filetypes.py
"""
# Each tried once - in memory (the source text patched in this process, never on disk; the
# pkg_meta lines patch the package reader the same way) - and each named check went red:
# PERTURBED: [pkg_meta] pkg_meta reads the LIH's CNT pointer from 0x58 -> py: lih-update; py: lih-update-installable; py: lih-truncated
# PERTURBED: [pkg_meta] pkg_meta.DLC_TYPES without 0x21 -> py: fih-dlc
# PERTURBED: [pkg_meta] pkg_meta drops the FIH format-word check -> py: fih-format-word-0
# PERTURBED: [pkg_meta (attribute removed)] pkg_meta has no read_header -> probes: the package stage reads through pkg_meta.read_header; py: fih-base
# PERTURBED: [filetypes] _mount_image refuses an unproven format's missing magic -> py: pfsc-no-magic-unproven; py: exfat-holds-ufs2-unproven
# PERTURBED: [filetypes] _mount_image without the format-free check -> py: zero-4k-ffpfsc-unproven; py: zero-1m-exfat; py: small-ffpkg; image_check refuses zeros (REWRITTEN 4.0.0: H32 measured 43/43 PFS superblocks - re-run: zero-4k-ffpfsc is refused by .ffpfsc's proven magic too, its unproven twin by this rule alone)
# PERTURBED: [filetypes] _mount_image lets a plainly-other file through as an image -> py: ffpkg-is-a-zip; py: exfat-is-a-package
# PERTURBED: [filetypes] image bytes under a non-mount name are offered to a watch folder -> py: img-holds-exfat; py: ffpfsx-holds-pfsc; py: dat-holds-ufs2
# PERTURBED: [filetypes] elf_kind ignores e_machine -> py: elf-arm64; probes: elf_kind refuses AArch64
# PERTURBED: [filetypes] elf_kind takes only ET_DYN -> py: elf-exec-ps5; probes: elf_kind takes ET_DYN and ET_EXEC
# PERTURBED: [filetypes] elf_kind forgets the SCE module types -> py: elf-prx-fe18; py: elf-fe10-sprx; probes: elf_kind calls 0xFE18 / 0xFE10 a plugin
# PERTURBED: [filetypes] elf_kind takes a 32-bit ELF -> py: elf-32bit; probes: elf_kind refuses 32-bit and a cut header
# PERTURBED: [filetypes] is_cheat_json takes any { -> py: param-json; py: pm-meta; probes: is_cheat_json leaves param.json
# PERTURBED: [filetypes] is_cheat_json keeps a BOM -> probes: is_cheat_json takes mods, name+process, a BOM
# PERTURBED: [filetypes] is_cheat_json reads the whole text -> probes: is_cheat_json leaves param.json, meta.json, GAMES.json, a bare name and a late key; probes: is_cheat_json reads the first 4096 BYTES
# PERTURBED: [filetypes] is_cheat_json looks for mods only, in the first 200 bytes -> cheats: every shipped .json cheat
# PERTURBED: [filetypes] is_firmware by name only -> py: pup-by-magic; probes: is_firmware by .PUP name and by SCEUF magic only
# PERTURBED: [filetypes] MOUNT_EXTS gains .iso -> probes: MOUNT_EXTS is the canonical four
# PERTURBED: [filetypes] MAGIC_PROVEN names a non-mount extension -> probes: MAGIC_PROVEN is a frozenset of mount extensions
# PERTURBED: [filetypes] IMAGE_MAGIC_OK reads UFS2's magic 4 bytes off -> probes: IMAGE_MAGIC_OK finds each format's magic; py: ufs2
# PERTURBED: [filetypes] IMAGE_MAGIC_OK says False for a non-mount extension -> probes: IMAGE_MAGIC_OK says False on a mismatch and None
# PERTURBED: [filetypes] image_check checks every file -> probes: image_check refuses zeros
# PERTURBED: [filetypes] _split_part without the _sc sibling -> py: split-no-sc
# PERTURBED: [filetypes] _parts_beside counts nothing -> py: rar4-head; py: rar5-part1; py: 7z-first-volume; py: zip-split
# PERTURBED: [filetypes] classify_folder decides by the folder's name first -> py: folder-app-ps4-name; py: folder-dump-ps4-ps5-name
# PERTURBED: [filetypes] _bin_rules ignores the 8 MiB rule -> py: bin-big-unknown
# PERTURBED: [filetypes] _set_member ignores the cue beside a .bin -> py: bin-track-with-cue
# PERTURBED: [filetypes] _Src reads past 1 MiB (both caps removed) -> probes: no read is longer than 1 MiB
# PERTURBED: [filetypes] _Src lets a read's exception through -> probes: a read that raises is a range that is not there
# PERTURBED: [filetypes] classify without its try/except (and _Src's) -> probes: classify never raises
# PERTURBED: [filetypes] _verdict drops dest -> py: the verdict's shape (every case)
# PERTURBED: [filetypes] the text sniff takes [section] for a JSON array -> py: smp-config-v2; py: ini-other
# PERTURBED: [filetypes] classify_path does not read the names beside a file -> probes: classify_path reads the names beside a file itself
# PERTURBED: [filetypes] classify_path classifies a folder as a file -> probes: classify_path hands a folder to classify_folder
# PERTURBED: [filetypes] classify_folder forgets the folder it cannot list -> probes: a folder that cannot be listed is unknown, nothing caught
# PERTURBED: [filetypes] ACTION_TABLE gives a sidecar another why -> the case table is well formed; py: the verdict's shape
# PERTURBED: [filetypes] ACTION_TABLE forgets a kind -> the case table is well formed; py: the verdict's shape
# PERTURBED: [filetypes] ACTION_TABLE allows a pair no case shows -> the case table is well formed
# PERTURBED: [filetypes] filetypes reports install_size 0 -> packages: ps5_base.pkg reads as the shared builder says; py: fih-base
# PERTURBED: [filetypes] filetypes takes VERSION before APP_VER for a PS4 package -> packages: cnt-update - the classifier and parse_pkg agree; py: cnt-update
# PERTURBED: [filetypes] _package reads a key the header does not have -> packages: no malformed file; py: the verdict's shape
# PERTURBED: [filetypes] _package_by_name forgets to say the header was not read -> packages: fih-format-word-0 - parse_pkg reads nothing; py: fih-format-word-0
# PERTURBED: [test_filetypes] the parse_pkg comparison takes only the small files -> package cases compared with parse_pkg
# PERTURBED: [test_filetypes] the js runner's comparison always passes -> js-runner: a wrong answer from the page is red (control)
# PERTURBED: [test_filetypes] the js runner hands ftFromHead no probe slice -> js-runner: the probe slice reaches ftFromHead
# PERTURBED: [test_filetypes] the js runner takes the whole page -> js-runner: takes ftFromHead and exactly what it reaches
# PERTURBED: [test_filetypes] the js runner skips a page without ftFromHead -> js-runner: a page without ftFromHead is red, not skipped
# PERTURBED: [test_filetypes] the js runner lays the runs one byte off -> js-runner: right answers pass
# PERTURBED: [test_filetypes] the js harness does not parse -> js-runner: node runs the fake page
# PERTURBED: [test_filetypes] the table gate accepts a case with no langs -> table: a case naming no implementation is red (control)
# PERTURBED: [test_filetypes] the file-type coverage gate ignores the table -> table: every file type the app handles has a case (control)
# PERTURBED: [test_filetypes] the c-lane gate never looks for tools/test_ftype_c.py -> table: a c case with no C runner is red (control)
# PERTURBED: [test_filetypes] the action gates (closed set and action table) accept any action -> table: an action outside the closed set is red (control)
# PERTURBED: [test_filetypes] the kind coverage gate ignores the table -> table: a kind with no case is red (control)
# PERTURBED: [test_filetypes] FILE_TYPES names a type the table lacks -> the case table is well formed and covers every kind, action and file type
# PERTURBED: [test_filetypes] the cheat library is looked for in the wrong place -> cheats: the whole library was read
# PERTURBED: [filetypes] filetypes reads no PS5 title (the facts comparison must see it) -> py: fih-base; py: fih-base-id-in-name; py: fih-param-json-huge-entry
# PERTURBED: [filetypes] a package read by its name claims a title (only facts_absent can see it) -> py: fih-format-word-0
# PERTURBED: [filetypes] _sfo lets parse_sfo's struct.error through (a cut param.sfo) -> py: cnt-sfo-cut; py: folder-dump-ps4-sfo-cut; packages: cnt-sfo-cut
# PERTURBED: [filetypes] _package_by_name never says a package was cut short -> py: fih-cut-before-cnt; py: fih-cut-in-cnt; py: lih-cut-before-cnt; py: cnt-cut-in-header
# PERTURBED: [filetypes] _cut_short's FIH rule forgets the CNT header's own length -> py: fih-cut-in-cnt
# PERTURBED: [filetypes] the cue regex's \s crosses line ends again (quadratic) -> probes: a cue sheet of 32 KiB of blank lines classifies in linear time
# PERTURBED: [filetypes] txt_other asks again (the generic lane) -> py: txt-other; py: txt-cfg; py: text-with-head-at-0x100
# PERTURBED: [filetypes] txt_other gives a .cfg the notes sentence -> py: txt-cfg
# PERTURBED: [filetypes] _mount_image skips a verdict of kind unknown (a wrong-arch ELF) again -> py: elf-arm64-as-ffpfsc; py: elf-32bit-as-ffpkg
# PERTURBED: [filetypes] _mount_image lets text under an image name through -> py: html-as-ffpkg; py: json-as-exfat
# PERTURBED: [filetypes] _bin_rules takes text for a payload again -> py: bin-html; py: bin-json-error; py: bin-cheat-json
# PERTURBED: [filetypes] filetypes' WARNS gains split_pkg (the spec's _vocabulary drifts) -> table: the spec's _vocabulary equals filetypes' closed sets
# PERTURBED: [filetypes] a needs string no NEEDS pattern allows -> py: the verdict's shape (every case)
# PERTURBED: [filetypes] a rom_home dest outside ROM_SYSTEMS -> py: the verdict's shape (every case)
# PERTURBED: [test_filetypes] the js runner hands the whole file as head -> js-runner: head is [0, 0x1000) and the probes [0x1000, 0x10560), never more
# PERTURBED: [test_filetypes] the js runner hands probes past 0x10560 -> js-runner: head is [0, 0x1000) and the probes [0x1000, 0x10560), never more
# PERTURBED: [test_filetypes] the js runner hands probes to every file -> js-runner: the probes go only to a mount-image candidate
# PERTURBED: [test_filetypes] the js runner never probes a file its head calls unknown -> js-runner: the probes go only to a mount-image candidate
# PERTURBED: [test_filetypes] the js runner drops siblings and opts -> js-runner: siblings and opts reach ftFromHead
# PERTURBED: [test_filetypes] the js runner decodes node's output with the code page -> js-runner: a non-ASCII answer arrives intact
# PERTURBED: [filetypes] PFS version 1 is called a PS5 image -> py: pfs-ps4
# PERTURBED: [filetypes] the backport rule forgets eboot.bin -> py: folder-tid-fakelib-eboot
# PERTURBED: [filetypes] a shared library (.so) is a payload again -> py: elf-so-core; py: elf-so-versioned
# PERTURBED: [filetypes] the 4F153D1D SELF is always PS4 -> py: self-ps4; py: self-ps4-magic-ps5-name
# PERTURBED: [filetypes] the 4F153D1D SELF named .prx loses its PS4 platform -> py: self-ps4-prx
# PERTURBED: [filetypes] .raw / .sub are disc tracks by name alone again -> py: raw-sound
# PERTURBED: [filetypes] the PKGi shape takes any JSON object holding package links -> py: json-with-pkg-links
# PERTURBED: [filetypes] a .gdi's trackNN files are not its tracks -> py: gdi-track-raw
# PERTURBED: [filetypes] the PKGi shape takes any list of links again -> py: components-json; py: pkgi-db-data
# PERTURBED: [filetypes] a spreadsheet is an archive to unpack again -> py: xlsx
# PERTURBED: [filetypes] the set and save names beat the bytes again -> py: elf-bin-beside-cue; py: elf-named-sdimg; py: elf-bin-beside-sdimg
# PERTURBED: [filetypes] a track whose bytes are an ISO leaves its set -> py: iso-track-beside-cue
# PERTURBED: [filetypes] the sheet-name prefix needs no boundary -> py: bin-not-a-track-prefix
# PERTURBED: [filetypes] is_cheat_json counts characters, not bytes -> probes: is_cheat_json reads the first 4096 BYTES
# PERTURBED: [filetypes] the old cheat sniff: 4096 characters of the whole stripped text -> py: cheat-json-key-past-4k; py: cheat-json-after-spaces; probes: is_cheat_json reads the first 4096 BYTES
# PERTURBED: [filetypes] _json sniffs the stripped text instead of the file's first bytes -> py: cheat-json-after-spaces; py: cheat-json-bom-key-past-4k
# PERTURBED: [filetypes] _Src hands a None read to bytes() -> probes: classify answers with no name, no size and a read that returns None
# PERTURBED: [filetypes] _base takes a None name as it is -> probes: classify answers with no name, no size and a read that returns None
# PERTURBED: [filetypes] the origin version is read for every PS5 wrapper again -> py: fih-update-origin-named; py: fih-dlc-origin-entry; packages: fih-update-origin-named - the classifier and parse_pkg agree; packages: fih-dlc-origin-entry - the classifier and parse_pkg agree; packages: fih-dlc-origin-entry - a FIH's origin-param.json (0x2100) is never read
# PERTURBED: [filetypes] a FIH's origin-param.json is read and its answer dropped -> packages: fih-dlc-origin-entry - a FIH's origin-param.json (0x2100) is never read
# PERTURBED: [filetypes] _looks_text calls a character cut at the window's end not text -> py: bin-text-cut-char; py: html-cut-char-as-ffpkg
# PERTURBED: [filetypes] _looks_text takes any bad byte for a cut character -> py: bin-high-bytes
# PERTURBED: [filetypes] _looks_text takes a bad byte in the window's last three for a cut -> py: bin-text-bad-continuation-at-end; py: bin-text-ff-at-end
# PERTURBED: [filetypes] _looks_text takes an invalid continuation byte for a cut -> py: bin-text-bad-continuation-at-end
# PERTURBED: [filetypes] is_cheat_json cuts the BOM off before taking its 4096 bytes -> py: cheat-json-bom-key-past-4k; probes: is_cheat_json counts a BOM toward the 4096 bytes
# PERTURBED: [filetypes] is_cheat_json reads one byte less -> py: cheat-json-bom-key-at-4k; probes: is_cheat_json counts a BOM toward the 4096 bytes; probes: is_cheat_json reads the first 4096 BYTES
# PERTURBED: [test_filetypes] the origin-param.json check looks at no case -> packages: 0 FIH cases carry an origin-param.json (0x2100)
# The needs sentence names only a whole title id and a plain version; pfs_version only below 2^53; the
# three homes' lists equal; no work label in the twins' files - filetypes and test_filetypes in memory,
# the page and the header as copies:
# PERTURBED: [filetypes] _pkg_needs names any title id again -> py: cnt-update-bad-tid; py: fih-dlc-bad-tid-byte; py: cnt-update-tid-too-long; py: cnt-update-tid-underscore; py: the verdict's shape; twins: filetypes._pkg_needs names only a whole ASCII title id
# PERTURBED: [filetypes] _TID_EXACT takes any digit (\d, a full-width one too) -> twins: filetypes._pkg_needs names only a whole ASCII title id; twins: the page's ftPkgNeeds says what filetypes._pkg_needs says
# PERTURBED: [filetypes] _pkg_needs keeps a version with a space in it -> py: lih-origin-spaced; py: the verdict's shape; twins: filetypes._pkg_needs names only a whole ASCII title id
# PERTURBED: [filetypes] pfs_version reported past 2^53 -> py: pfs-version-2-53; py: pfs-version-past-2-53
# PERTURBED: [filetypes] pfs_version left out from 2^53 - 1 on -> py: pfs-version-exact-max
# (the next two and "[page] FT.magicProven gains .ffpfsc" below were made while no format was proven; .ffpfsc
# is in all three sets now, so their mirror - ONE home without .ffpfsc - is re-perturbed further down)
# PERTURBED: [filetypes] MAGIC_PROVEN names .ffpfsc (the page and the header do not) -> twins: shared/pms_ftype.h's PMS_FT_MAGIC_PROVEN names filetypes.MAGIC_PROVEN; twins: the page's FT.magicProven / FT.mountExts / FT.probeExts equal filetypes'
# PERTURBED: [pms_ftype.h] PMS_FT_MAGIC_PROVEN names .ffpfsc -> twins: shared/pms_ftype.h's PMS_FT_MAGIC_PROVEN names filetypes.MAGIC_PROVEN
# PERTURBED: [test_filetypes] header_proven reads no bit (always the empty set) -> twins: the header's set is read from its bits (control)
# PERTURBED: [page] ftPkgNeeds names any title id again -> js: cnt-update-bad-tid; js: cnt-update-tid-too-long; twins: the page's ftPkgNeeds says what filetypes._pkg_needs says
# PERTURBED: [page] ftPkgNeeds's id rule without its end anchor -> js: cnt-update-tid-too-long; twins: the page's ftPkgNeeds says what filetypes._pkg_needs says
# PERTURBED: [page] ftPkgNeeds keeps a version with a space in it -> twins: the page's ftPkgNeeds says what filetypes._pkg_needs says
# PERTURBED: [page] ftImageV reports pfs_version past 2^53 -> js: pfs-version-2-53; js: pfs-version-past-2-53
# PERTURBED: [page] FT.magicProven gains .ffpfsc -> twins: the page's FT.magicProven / FT.mountExts / FT.probeExts equal filetypes'
# PERTURBED: [page] FT.probeExts loses .bin -> twins: the page's FT.magicProven / FT.mountExts / FT.probeExts equal filetypes'
# PERTURBED: [filetypes] _pkg_needs leaves out only a version with a space (a tab or a line end kept) -> py: lih-origin-tab-raw; py: lih-origin-newline-raw; twins: filetypes._pkg_needs names only a whole ASCII title id; twins: the page's ftPkgNeeds says what filetypes._pkg_needs says
# PERTURBED: [filetypes] _pkg_needs takes \s for the version rule (a no-break space left out, a NUL kept) -> twins: filetypes._pkg_needs names only a whole ASCII title id; twins: the page's ftPkgNeeds says what filetypes._pkg_needs says
# PERTURBED: [filetypes] _TID_EXACT takes [A-Za-z_] in a letter's place -> py: cnt-update-tid-underscore; twins: filetypes._pkg_needs names only a whole ASCII title id; twins: the page's ftPkgNeeds says what filetypes._pkg_needs says
# PERTURBED: [page] ftPkgNeeds leaves out only a version with a space (a tab or a line end kept) -> twins: the page's ftPkgNeeds says what filetypes._pkg_needs says
# PERTURBED: [page] ftPkgNeeds takes [A-Za-z_] in a letter's place -> js: cnt-update-tid-underscore; twins: the page's ftPkgNeeds says what filetypes._pkg_needs says
# PERTURBED: [test_send_analyze text] a check name names the review that asked for it again -> labels: no line of the file-type twins' files names a work wave or a review
# PERTURBED: [test_ftype_c text] a perturbation group comment names its wave again -> labels: no line of the file-type twins' files names a work wave or a review
# .ffpfsc is proven (43 of 43 measured on a real PS5 start with a PFS superblock): one rule and one set in
# the three homes, resting on the spec's measured cases - filetypes and test_filetypes in memory, the
# page and the header as copies:
# PERTURBED: [filetypes] the .ffpfsc rule reads the PFS magic at 0, not 8 -> py: measured-ffpfsc-1; py: measured-ffpfsc-2; py: measured-ffpfsc-3; py: ffpfsc-pfs-version-1; probes: pfsc_head_ok; twins: the page's ftPfscOk and filetypes.pfsc_head_ok give .ffpfsc ONE rule
# PERTURBED: [filetypes] PFSC at 0 no longer accepted for .ffpfsc -> py: pfsc; py: ffpfsc-pfsc-at-0; probes: pfsc_head_ok; twins: the page's ftPfscOk and filetypes.pfsc_head_ok give .ffpfsc ONE rule
# PERTURBED: [filetypes] the .ffpfsc rule requires PFS version 2 -> py: ffpfsc-pfs-version-1; probes: pfsc_head_ok; twins: the page's ftPfscOk and filetypes.pfsc_head_ok give .ffpfsc ONE rule
# PERTURBED: [filetypes] MAGIC_PROVEN without .ffpfsc (the page and the header name it) -> twins: shared/pms_ftype.h's PMS_FT_MAGIC_PROVEN names filetypes.MAGIC_PROVEN; twins: the page's FT.magicProven / FT.mountExts / FT.probeExts equal filetypes'; py: ffpfsc-magic-at-9; py: ffpfsc-holds-ufs2; probes: image_check refuses zeros ...
# PERTURBED: [filetypes] MAGIC_PROVEN gains .ffpkg, which no measured case proves -> table: every format in MAGIC_PROVEN rests on a measured case; twins: shared/pms_ftype.h's PMS_FT_MAGIC_PROVEN names filetypes.MAGIC_PROVEN; twins: the page's FT.magicProven / FT.mountExts / FT.probeExts equal filetypes'
# PERTURBED: [filetypes] IMAGE_MAGIC_OK reads 4 bytes of a .ffpfsc again (the old read) -> py: measured-ffpfsc-1; py: measured-ffpfsc-2; py: measured-ffpfsc-3; probes: IMAGE_MAGIC_OK finds each format's magic
# PERTURBED: [filetypes] pfsc_head_ok takes any head (the rewritten mismatch probe) -> probes: IMAGE_MAGIC_OK says False on a mismatch; probes: pfsc_head_ok; py: ffpfsc-magic-at-9; twins: the page's ftPfscOk and filetypes.pfsc_head_ok give .ffpfsc ONE rule
# PERTURBED: [filetypes] _mount_image refuses an unproven format's missing magic (the rewritten unproven case) -> py: pfsc-no-magic-unproven; py: ffpfsc-magic-at-9-unproven; probes: image_check refuses zeros ...
# PERTURBED: [pms_ftype.h] PMS_FT_MAGIC_PROVEN without .ffpfsc (filetypes and the page name it) -> twins: shared/pms_ftype.h's PMS_FT_MAGIC_PROVEN names filetypes.MAGIC_PROVEN
# PERTURBED: [page] FT.magicProven loses .ffpfsc (the page's set only) -> twins: the page's FT.magicProven / FT.mountExts / FT.probeExts equal filetypes'; js: ffpfsc-magic-at-9; js: ffpfsc-holds-ufs2
# PERTURBED: [page] ftPfscOk reads the PFS magic at 0, not 8 -> js: measured-ffpfsc-1; js: measured-ffpfsc-2; js: measured-ffpfsc-3; twins: the page's ftPfscOk and filetypes.pfsc_head_ok give .ffpfsc ONE rule
# PERTURBED: [page] ftPfscOk no longer takes PFSC at 0 -> js: pfsc; js: ffpfsc-pfsc-at-0; twins: the page's ftPfscOk and filetypes.pfsc_head_ok give .ffpfsc ONE rule
# PERTURBED: [test_filetypes] measured_problems never asks for a proven format's case -> table: a proven format with no measured case, a whole head and a real name are each red (control)
# PERTURBED: [test_filetypes] measured_problems takes any .ffpfsc head the rule accepts -> table: a measured .ffpfsc whose bytes are PFSC at 0 (control)
# PERTURBED: [filetype_cases] measured-ffpfsc-1's 16 bytes are PFSC and zeros -> table: every format in MAGIC_PROVEN rests on a measured case
# ...and in tools/test_mount_lane.py (its image checks, the real server.py), each on a copy of filetypes
# loaded before server.py imports it:
# PERTURBED: [filetypes -> test_mount_lane] MAGIC_PROVEN without .ffpfsc -> image: a .ffpfsc whose head is no PFS superblock is refused before anything is asked of the console; image: the .ffpfsc heads measured on a real PS5 go on unwarned under the shipped MAGIC_PROVEN
# PERTURBED: [filetypes -> test_mount_lane] the .ffpfsc rule reads the PFS magic at 0, not 8 -> image: the .ffpfsc heads measured on a real PS5 go on unwarned under the shipped MAGIC_PROVEN
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "companion"))

import filetypes  # noqa: E402
import pkg_meta  # noqa: E402

CASES_PATH = os.path.join(ROOT, "tools", "fixtures", "filetype_cases.json")
PAGE_PATH = os.path.join(ROOT, "web", "index.html")
HEADER_PATH = os.path.join(ROOT, "shared", "pms_ftype.h")
C_RUNNER = os.path.join(ROOT, "tools", "test_ftype_c.py")
LANGS = ("py", "js", "c")
JS_ENTRY = "ftFromHead"
HEAD_LEN = 0x1000
PROBE_END = 0x10560
# Every file type the app handles, by the names users know them by.
FILE_TYPES = ("FPKG", "PKG", "Folder Dump", "exFAT Image", "FFPKG", "FFPFS", "FFPFSC", "LZ4", "ZSTD",
              "Retro Disc Images", "BIN", "ELF", "SELF", "FSELF", "PRX", "SPRX", "ISO", "LUA", "INI",
              "JSON", "TXT", "EXFAT", "FAT32", "UFS2", "PFS")
VERDICT_KEYS = ("kind", "platform", "action", "dest", "facts", "needs", "warns", "confidence", "why")
EXPECT_REQUIRED = ("kind", "platform", "action", "why", "confidence")
_MISSING = object()

_fails = []
_n = [0]


def ok(cond, what, why=""):
    _n[0] += 1
    if not cond:
        _fails.append(what)
        print("  FAIL: %s%s" % (what, (" - " + why) if why else ""))
    return bool(cond)


def section(name):
    print("== %s" % name)


# --------------------------------------------------------------------------------------------- #
# The table                                                                                       #
# --------------------------------------------------------------------------------------------- #
def load_doc(path=CASES_PATH):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


class Sparse(object):
    """A case's file: `size` zero bytes with its runs laid over them, read without building it."""

    def __init__(self, case):
        self.size = int(case.get("size") or 0)
        self.runs = sorted((int(o), bytes.fromhex(h)) for o, h in (case.get("runs") or []))
        self.reads = []

    def read(self, off, n):
        self.reads.append((off, n))
        if off < 0 or n <= 0 or off >= self.size:
            return b""
        n = min(n, self.size - off)
        buf = bytearray(n)
        for ro, rb in self.runs:
            a, b = max(off, ro), min(off + n, ro + len(rb))
            if a < b:
                buf[a - off:b - off] = rb[a - ro:b - ro]
        return bytes(buf)


def expect_for(case, lang):
    e = dict(case["expect"])
    e.update(case.get("expect_" + lang) or {})
    return e


def compare(v, e):
    """Mismatches between a verdict and an expectation (the _README's rules)."""
    bad = []
    if not isinstance(v, dict):
        return ["no verdict (%r)" % (v,)]
    for k in ("kind", "platform", "action", "why", "confidence", "dest"):
        if k in e and v.get(k, _MISSING) != e[k]:
            bad.append("%s %r, want %r" % (k, v.get(k), e[k]))
    for k in ("warns", "needs"):
        if k in e and sorted(v.get(k) or []) != sorted(e[k]):
            bad.append("%s %r, want %r" % (k, v.get(k), e[k]))
    facts = v.get("facts") if isinstance(v.get("facts"), dict) else {}
    for k, want in (e.get("facts") or {}).items():
        got = facts.get(k, _MISSING)
        if got is _MISSING or got != want:
            bad.append("facts.%s %r, want %r" % (k, None if got is _MISSING else got, want))
    for k in e.get("facts_absent") or ():
        if k in facts:
            bad.append("facts.%s is %r, must be absent" % (k, facts[k]))
    return bad


def table_problems(doc, c_runner_exists=None):
    """Everything wrong with the spec itself, as sentences (an empty list = a good table)."""
    probs = []
    cases = doc.get("cases") or []
    if not cases:
        return ["the table has no cases"]
    seen = set()
    kinds_seen, actions_seen, types_seen = set(), set(), set()
    pairs_seen = set()
    for c in cases:
        cid = c.get("id") or "?"
        if cid in seen:
            probs.append("%s: duplicate id" % cid)
        seen.add(cid)
        langs = c.get("langs") or []
        if not langs:
            probs.append("%s: names no implementation" % cid)
        for lg in langs:
            if lg not in LANGS:
                probs.append("%s: unknown lang %r" % (cid, lg))
        if langs and "py" not in langs:
            probs.append("%s: does not name py (the complete implementation)" % cid)
        e = c.get("expect") or {}
        for k in EXPECT_REQUIRED:
            if k not in e:
                probs.append("%s: expect has no %s" % (cid, k))
        for lg in LANGS:
            if ("expect_" + lg) in c and lg not in langs:
                probs.append("%s: expect_%s for a lane it does not name" % (cid, lg))
        for ex in [e] + [c.get("expect_" + lg) or {} for lg in LANGS]:
            if "kind" in ex and ex["kind"] not in filetypes.KINDS:
                probs.append("%s: kind %r is not in KINDS" % (cid, ex["kind"]))
            if "action" in ex and ex["action"] not in filetypes.ACTIONS:
                probs.append("%s: action %r is not in ACTIONS" % (cid, ex["action"]))
            if "platform" in ex and ex["platform"] not in filetypes.PLATFORMS:
                probs.append("%s: platform %r" % (cid, ex["platform"]))
            if "confidence" in ex and ex["confidence"] not in filetypes.CONFIDENCE:
                probs.append("%s: confidence %r" % (cid, ex["confidence"]))
            for w in ex.get("warns") or ():
                if w not in filetypes.WARNS:
                    probs.append("%s: warn %r is not in WARNS" % (cid, w))
            if "kind" in ex and "action" in ex and "why" in ex:
                if not filetypes.action_allowed(ex["kind"], ex["action"], ex["why"]):
                    probs.append("%s: %s / %s / %r is not in ACTION_TABLE"
                                 % (cid, ex["kind"], ex["action"], ex["why"]))
                pairs_seen.add((ex["kind"], ex["action"], ex["why"]))
            if "action" in ex and "why" in ex:
                if ex["action"] in filetypes.SAY_WHY and ex["why"] not in filetypes.WHY_KEYS:
                    probs.append("%s: %s needs a why from WHY_KEYS, has %r"
                                 % (cid, ex["action"], ex["why"]))
                if ex["action"] not in filetypes.SAY_WHY and ex["why"] != "":
                    probs.append("%s: %s carries why %r (only keep_on_pc / flash_on_pc / refuse do)"
                                 % (cid, ex["action"], ex["why"]))
        kinds_seen.add(e.get("kind"))
        actions_seen.add(e.get("action"))
        for t in c.get("types") or ():
            types_seen.add(t)
        if "folder" in c:
            if not isinstance(c["folder"], dict) or not c["folder"]:
                probs.append("%s: folder case with no files" % cid)
        else:
            size = c.get("size")
            if not isinstance(size, int) or size < 0:
                probs.append("%s: size %r" % (cid, size))
            for run in c.get("runs") or ():
                try:
                    off, hx = int(run[0]), bytes.fromhex(run[1])
                except (ValueError, TypeError, IndexError):
                    probs.append("%s: bad run %r" % (cid, run))
                    continue
                if off < 0 or off + len(hx) > (size or 0):
                    probs.append("%s: run at %d runs past the file" % (cid, off))
    for k in filetypes.KINDS:
        if k not in kinds_seen:
            probs.append("kind %s has no case" % k)
    for a in filetypes.ACTIONS:
        if a not in actions_seen:
            probs.append("action %s has no case" % a)
    for t in FILE_TYPES:
        if t not in types_seen:
            probs.append("the file type %r has no case" % t)
    if "place_data" in filetypes.ACTIONS:
        probs.append("place_data is in ACTIONS (removed: no type used it)")
    if set(filetypes.ACTION_TABLE) != set(filetypes.KINDS):
        probs.append("ACTION_TABLE and KINDS differ: %r"
                     % sorted(set(filetypes.ACTION_TABLE) ^ set(filetypes.KINDS)))
    for kind, pairs in sorted(filetypes.ACTION_TABLE.items()):
        for action, why in pairs:
            if action not in filetypes.ACTIONS or (why and why not in filetypes.WHY_KEYS) or \
                    (action in filetypes.SAY_WHY) != bool(why):
                probs.append("ACTION_TABLE %s: (%s, %r) breaks the why rule" % (kind, action, why))
            if (kind, action, why) not in pairs_seen:
                probs.append("ACTION_TABLE %s: (%s, %r) has no case" % (kind, action, why))
    n_c = sum(1 for c in cases if "c" in (c.get("langs") or ()))
    has_c = os.path.isfile(C_RUNNER) if c_runner_exists is None else c_runner_exists
    if n_c and not has_c:
        probs.append("%d cases name c but tools/test_ftype_c.py does not exist to run them" % n_c)
    return probs


# The bytes each format's magic rule reads: a "measured" case may record these and nothing else of a
# real image (offset, end).
MEASURED_WINDOW = {".ffpfsc": (0, 16), ".ffpfs": (0, 16), ".ffpkg": (0x1055C, 0x10560), ".exfat": (3, 11)}
_MEASURED_NAME = re.compile(r"Measured_\d+\.[a-z0-9]+")
# What every real .ffpfsc measured starts with, in this file's own words: a PFS superblock (LE u64 @8).
# .ffpfsc's rule takes "PFSC" @0 as well, which no real image has shown - so a head the rule accepts is
# not yet a measured one.
MEASURED_PFS_MAGIC = 20130315


def measured_problems(doc, proven=None):
    """Everything wrong with the proof behind MAGIC_PROVEN, as sentences: every proven format rests on
    at least one "measured" case of its extension (a real image's bytes, B3 proof (a)), run by all three
    lanes and going to a watch folder with no magic warning under the shipped set (no opts); and a
    measured case records only the bytes its format's rule reads, never a real file's name, and - for
    .ffpfsc - the PFS superblock the real images carry, never just any head the rule accepts."""
    proven = filetypes.MAGIC_PROVEN if proven is None else proven
    probs = []
    have = set()
    for c in doc.get("cases") or ():
        if not c.get("measured"):
            continue
        cid, name = c.get("id") or "?", c.get("name") or ""
        ext = os.path.splitext(name)[1].lower()
        e = c.get("expect") or {}
        if not _MEASURED_NAME.fullmatch(name):
            probs.append("%s: a measured case is named Measured_<n>.<ext>, never after a real file" % cid)
        win = MEASURED_WINDOW.get(ext)
        if win is None:
            probs.append("%s: %r is no mount-image format" % (cid, ext))
            continue
        for off, hx in c.get("runs") or ():
            if int(off) < win[0] or int(off) + len(hx) // 2 > win[1]:
                probs.append("%s: a run at %d of %d bytes lies outside what the %s rule reads [%d, %d)"
                             % (cid, int(off), len(hx) // 2, ext, win[0], win[1]))
        if sorted(c.get("langs") or ()) != ["c", "js", "py"]:
            probs.append("%s: a measured case is run by py, js and c" % cid)
        if c.get("opts"):
            probs.append("%s: a measured case runs under the shipped MAGIC_PROVEN (no opts)" % cid)
        if (e.get("kind") != filetypes.IMAGE_KIND_BY_EXT.get(ext) or e.get("action") != "mount_image"
                or not isinstance(e.get("warns"), list) or "image_magic_unverified" in e["warns"]):
            probs.append("%s: a measured image is its format, to a watch folder, unwarned" % cid)
            continue
        if ext == ".ffpfsc" and int.from_bytes(Sparse(c).read(8, 8), "little") != MEASURED_PFS_MAGIC:
            probs.append("%s: no real .ffpfsc measured starts so - each is a PFS superblock (LE u64 @8 == %d)"
                         % (cid, MEASURED_PFS_MAGIC))
            continue
        have.add(ext)
    for ext in sorted(proven):
        if ext not in have:
            probs.append("%s is in MAGIC_PROVEN with no measured case behind it" % ext)
    return probs


def vocabulary():
    """filetypes' closed sets, in the shape of the spec's _vocabulary."""
    return {
        "kinds": list(filetypes.KINDS), "actions": list(filetypes.ACTIONS),
        "say_why": list(filetypes.SAY_WHY), "platforms": list(filetypes.PLATFORMS),
        "confidence": list(filetypes.CONFIDENCE), "warns": list(filetypes.WARNS),
        "why_keys": list(filetypes.WHY_KEYS),
        "dests": list(filetypes.DESTS) + ["rom_home:<system>"],
        "rom_systems": list(filetypes.ROM_SYSTEMS), "needs": list(filetypes.NEEDS),
        "mount_exts": list(filetypes.MOUNT_EXTS), "probe_exts": list(filetypes.PROBE_EXTS),
        "mount_name_refusal": list(filetypes.MOUNT_NAME_REFUSAL),
        "action_table": dict((k, [list(p) for p in v]) for k, v in filetypes.ACTION_TABLE.items()),
    }


def vocabulary_problems(doc):
    """Where the spec's _vocabulary (what the page's and the consoles' twins read) and filetypes'
    constants differ."""
    have = doc.get("_vocabulary")
    if not isinstance(have, dict):
        return ["the spec has no _vocabulary"]
    want = vocabulary()
    probs = []
    for k in sorted(set(want) | set(have)):
        if k not in have:
            probs.append("_vocabulary has no %s" % k)
        elif k not in want:
            probs.append("_vocabulary.%s is not a closed set of filetypes" % k)
        elif have[k] != want[k]:
            probs.append("_vocabulary.%s differs from filetypes" % k)
    readme = " ".join(doc.get("_README") or ())
    for k in sorted(want):
        if k not in readme:
            probs.append("the _README does not explain _vocabulary.%s" % k)
    return probs


def check_table(doc):
    section("table")
    probs = table_problems(doc)
    for p in probs:
        print("    " + p)
    ok(not probs, "the case table is well formed and covers every kind, action and file type",
       "%d problems" % len(probs))
    probs = vocabulary_problems(doc)
    ok(not probs, "table: the spec's _vocabulary equals filetypes' closed sets", "; ".join(probs))
    bad = json.loads(json.dumps(doc))
    bad["_vocabulary"]["warns"] = bad["_vocabulary"]["warns"] + ["split_pkg"]
    ok(any("_vocabulary.warns differs" in p for p in vocabulary_problems(bad)),
       "table: a _vocabulary that drifts from filetypes is red (control)")
    # Controls: the gate can fail.
    base = json.loads(json.dumps(doc))
    bad = json.loads(json.dumps(base))
    bad["cases"][0]["langs"] = []
    ok(any("names no implementation" in p for p in table_problems(bad)),
       "table: a case naming no implementation is red (control)")
    bad = json.loads(json.dumps(base))
    for c in bad["cases"]:
        c["types"] = [t for t in (c.get("types") or ()) if t != "SPRX"]
    ok(any("'SPRX' has no case" in p for p in table_problems(bad)),
       "table: every file type the app handles has a case (control)")
    bad = json.loads(json.dumps(base))
    bad["cases"][0]["langs"] = ["py", "c"]
    ok(any("tools/test_ftype_c.py does not exist" in p
           for p in table_problems(bad, c_runner_exists=False)),
       "table: a c case with no C runner is red (control)")
    bad = json.loads(json.dumps(base))
    bad["cases"][0]["expect"] = dict(bad["cases"][0]["expect"], action="place_data")
    ok(any("place_data" in p for p in table_problems(bad)),
       "table: an action outside the closed set is red (control)")
    bad = json.loads(json.dumps(base))
    for c in bad["cases"]:
        if c["expect"]["kind"] == "pkgi_db":
            c["expect"]["kind"] = "unknown"
    ok(any("kind pkgi_db has no case" in p for p in table_problems(bad)),
       "table: a kind with no case is red (control)")
    # MAGIC_PROVEN rests on measured images (B3 proof (a)): .ffpfsc on three heads read on a real PS5.
    probs = measured_problems(doc)
    ok(not probs and sum(1 for c in doc["cases"] if c.get("measured")) >= 3,
       "table: every format in MAGIC_PROVEN rests on a measured case (its 16 bytes and size, no real name)",
       "; ".join(probs))
    bad = json.loads(json.dumps(base))
    for c in bad["cases"]:
        c.pop("measured", None)
    whole = json.loads(json.dumps(base))
    for c in whole["cases"]:
        if c.get("measured"):
            c["runs"] = [[0, c["runs"][0][1] + "00" * 0x100]]
            c["name"] = "Game (EUR) PPSA01234.ffpfsc"
    pfsc = json.loads(json.dumps(base))
    for c in pfsc["cases"]:
        if c.get("measured"):
            c["runs"] = [[0, b"PFSC".hex() + "00" * 12]]
    probs = measured_problems(pfsc)
    ok(sum("no real .ffpfsc measured starts so" in p for p in probs) == sum(
           1 for c in pfsc["cases"] if c.get("measured")) and
       any(".ffpfsc is in MAGIC_PROVEN with no measured case" in p for p in probs),
       "table: a measured .ffpfsc whose bytes are PFSC at 0 - accepted by the rule, seen on no real image - is red "
       "(control)", "; ".join(probs))
    ok(any(".ffpfsc is in MAGIC_PROVEN with no measured case" in p for p in measured_problems(bad)) and
       any(".ffpkg is in MAGIC_PROVEN" in p for p in measured_problems(base, frozenset([".ffpfsc", ".ffpkg"]))) and
       any("outside what the .ffpfsc rule reads" in p for p in measured_problems(whole)) and
       any("never after a real file" in p for p in measured_problems(whole)),
       "table: a proven format with no measured case, a whole head and a real name are each red (control)")


# --------------------------------------------------------------------------------------------- #
# py                                                                                              #
# --------------------------------------------------------------------------------------------- #
def need_rx(pattern):
    """One of filetypes.NEEDS as a regex: <TID>, <version>, <system>, [ ...] optional."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("<TID>", i):
            out, i = out + r"[A-Z]{4}\d{5}", i + 5
        elif pattern.startswith("<version>", i):
            out, i = out + r"[^ ]+", i + 9
        elif pattern.startswith("<system>", i):
            out, i = out + "(?:%s)" % "|".join(re.escape(s) for s in filetypes.ROM_SYSTEMS), i + 8
        elif pattern[i] == "[":
            out, i = out + "(?:", i + 1
        elif pattern[i] == "]":
            out, i = out + ")?", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile("^%s$" % out)


NEED_RXS = [need_rx(p) for p in filetypes.NEEDS]


def shape_problems(v):
    p = []
    if not isinstance(v, dict) or set(v) != set(VERDICT_KEYS):
        return ["keys %r" % (sorted(v) if isinstance(v, dict) else v,)]
    if v["kind"] not in filetypes.KINDS:
        p.append("kind %r" % v["kind"])
    if v["action"] not in filetypes.ACTIONS:
        p.append("action %r" % v["action"])
    if v["platform"] not in filetypes.PLATFORMS:
        p.append("platform %r" % v["platform"])
    if v["confidence"] not in filetypes.CONFIDENCE:
        p.append("confidence %r" % v["confidence"])
    dest = str(v["dest"])
    if not (dest in filetypes.DESTS or (dest.startswith("rom_home:") and
                                        dest[len("rom_home:"):] in filetypes.ROM_SYSTEMS)):
        p.append("dest %r" % v["dest"])
    if any(w not in filetypes.WARNS for w in v["warns"]) or v["warns"] != sorted(v["warns"]):
        p.append("warns %r" % v["warns"])
    if not isinstance(v["needs"], list) or not isinstance(v["facts"], dict):
        p.append("needs/facts types")
    else:
        for nd in v["needs"]:
            if not any(rx.match(str(nd)) for rx in NEED_RXS):
                p.append("needs %r is none of NEEDS" % nd)
    if "error" in v["facts"]:
        p.append("classify caught %s" % v["facts"]["error"])
    if v["action"] in filetypes.SAY_WHY:
        if v["why"] not in filetypes.WHY_KEYS:
            p.append("why %r for %s" % (v["why"], v["action"]))
    elif v["why"] != "":
        p.append("why %r for %s" % (v["why"], v["action"]))
    if not filetypes.action_allowed(v["kind"], v["action"], v["why"]):
        p.append("%s / %s / %r is not in ACTION_TABLE" % (v["kind"], v["action"], v["why"]))
    return p


def make_folder(root, files):
    for rel, hx in files.items():
        p = os.path.join(root, *rel.rstrip("/").split("/"))
        if rel.endswith("/") or hx is None:
            os.makedirs(p, exist_ok=True)
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(bytes.fromhex(hx))


def py_verdict(case, tmp):
    if "folder" in case:
        d = os.path.join(tmp, case["id"], case["name"])
        os.makedirs(d, exist_ok=True)
        make_folder(d, case["folder"])
        return filetypes.classify_folder(d), None
    s = Sparse(case)
    v = filetypes.classify(case["name"], case["size"], s.read, case.get("siblings") or [],
                           **(case.get("opts") or {}))
    return v, s


def check_py(doc):
    section("py")
    tmp = tempfile.mkdtemp(prefix="pms_ft_")
    longest = (0, "")
    shapes = []
    try:
        n = 0
        for c in doc["cases"]:
            if "py" not in (c.get("langs") or ()):
                continue
            n += 1
            v, s = py_verdict(c, tmp)
            bad = compare(v, expect_for(c, "py"))
            ok(not bad, "py: %s (%s) -> %s / %s" % (c["id"], c["name"], c["expect"]["kind"],
                                                      c["expect"]["action"]), "; ".join(bad))
            sp = shape_problems(v)
            if sp:
                shapes.append("%s: %s" % (c["id"], ", ".join(sp)))
            if s is not None:
                for off, ln in s.reads:
                    if ln > longest[0]:
                        longest = (ln, "%s @%d" % (c["id"], off))
        ok(not shapes, "py: the verdict's shape (every case)", "; ".join(shapes[:6]))
        ok(longest[0] <= (1 << 20), "probes: no read is longer than 1 MiB",
           "%d bytes by %s" % longest)
        print("    %d cases through filetypes.py; the longest read %d bytes (%s)"
              % (n, longest[0], longest[1]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# --------------------------------------------------------------------------------------------- #
# js                                                                                              #
# --------------------------------------------------------------------------------------------- #
def _match_close(src, j):
    d = 0
    for k in range(j, len(src)):
        ch = src[k]
        if ch in "{[":
            d += 1
        elif ch in "}]":
            d -= 1
            if d == 0:
                return k
    return -1


def page_defs(src):
    """{name: (position, text)} for every top-level `function name(` and `var name=` of the page."""
    defs = {}
    for m in re.finditer(r"(?m)^function\s+([A-Za-z_$][\w$]*)\s*\(", src):
        j = src.find("{", m.end())
        k = _match_close(src, j) if j >= 0 else -1
        if k > 0:
            defs.setdefault(m.group(1), (m.start(), src[m.start():k + 1]))
    for m in re.finditer(r"(?m)^var\s+([A-Za-z_$][\w$]*)\s*=\s*", src):
        j = m.end()
        if j < len(src) and src[j] in "{[":
            k = _match_close(src, j)
            if k > 0:
                end = src.find(";", k)
                text = src[m.start():(end + 1 if 0 <= end <= k + 2 else k + 1)]
                if not text.endswith(";"):
                    text += ";"
                defs.setdefault(m.group(1), (m.start(), text))
        else:
            end = src.find(";\n", j)
            if end > 0:
                defs.setdefault(m.group(1), (m.start(), src[m.start():end + 1]))
    return defs


def closure(src, entry, cap=120):
    """The page's definitions `entry` reaches, in page order - or (None, why)."""
    defs = page_defs(src)
    if entry not in defs:
        return None, "the page has no function %s" % entry
    want, todo = {entry}, [entry]
    while todo:
        name = todo.pop()
        for tok in set(re.findall(r"[A-Za-z_$][\w$]*", defs[name][1])):
            if tok in defs and tok not in want:
                want.add(tok)
                todo.append(tok)
        if len(want) > cap:
            return None, "%s reaches more than %d definitions of the page" % (entry, cap)
    return "\n".join(defs[n][1] for n in sorted(want, key=lambda n: defs[n][0])), ""


# The page's reads, as the spec's _README states them: head = [0, min(size, 0x1000)); the probes
# [0x1000, min(size, 0x10560)) only for a mount-image candidate - a file over 0x1000 bytes whose
# extension is in PROBE_EXTS, or whose head alone gives kind "unknown". So ftFromHead is called
# with probes null first, and once more with the probes only for such a file.
JS_HARNESS = r"""
function __ftSlice(runs, from, to){
  var n = Math.max(0, to - from), a = new Uint8Array(n), i, j;
  for (i = 0; i < runs.length; i++){
    var o = runs[i][0], h = runs[i][1], len = h.length / 2;
    for (j = 0; j < len; j++){
      var p = o + j - from;
      if (p >= 0 && p < n) a[p] = parseInt(h.substr(j * 2, 2), 16);
    }
  }
  return a;
}
var __PROBE_EXTS = __PROBE_EXTS_JSON__;
function __ftProbeExt(name){
  var low = String(name).toLowerCase(), i = low.lastIndexOf(".");
  return i > 0 && __PROBE_EXTS.indexOf(low.substr(i)) >= 0;
}
var __C = __CASES_JSON__;
var __out = __C.map(function(c){
  try {
    var head = __ftSlice(c.runs, 0, Math.min(c.size, __HEAD_LEN__));
    var v = __ENTRY__(c.name, c.size, head, null, c.siblings, c.opts);
    if (c.size > __HEAD_LEN__ && (__ftProbeExt(c.name) || !v || v.kind === "unknown")){
      var probes = __ftSlice(c.runs, __HEAD_LEN__, Math.min(c.size, __PROBE_END__));
      v = __ENTRY__(c.name, c.size, head, probes, c.siblings, c.opts);
    }
    return {ok: true, v: v};
  } catch (e) { return {ok: false, err: String((e && e.stack) || e).slice(0, 400)}; }
});
process.stdout.write(JSON.stringify(__out));
"""


def run_js(cases, page_src, entry=JS_ENTRY):
    """Each case through the page's `entry` in node: [(case, mismatches)] or (None, why)."""
    body, why = closure(page_src, entry)
    if body is None:
        return None, why
    feed = [{"name": c["name"], "size": c["size"], "runs": c.get("runs") or [],
             "siblings": c.get("siblings") or [], "opts": c.get("opts") or {}} for c in cases]
    js = body + "\n" + (JS_HARNESS.replace("__PROBE_EXTS_JSON__", json.dumps(list(filetypes.PROBE_EXTS)))
                        .replace("__CASES_JSON__", json.dumps(feed))
                        .replace("__HEAD_LEN__", str(HEAD_LEN))
                        .replace("__PROBE_END__", str(PROBE_END))
                        .replace("__ENTRY__", entry))
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    try:
        f.write(js)
        f.close()
        try:
            # node writes UTF-8 whatever this PC's code page is.
            r = subprocess.run(["node", f.name], capture_output=True, encoding="utf-8",
                               errors="replace", timeout=120)
        except (OSError, subprocess.SubprocessError, UnicodeError) as e:
            return None, "node did not run: %s" % e
    finally:
        os.unlink(f.name)
    if r.returncode != 0:
        return None, "node failed: %s" % (r.stderr or "")[:600]
    try:
        out = json.loads(r.stdout or "")
    except (ValueError, TypeError):
        return None, "node printed no answer: %s" % (r.stdout or "")[:300]
    res = []
    for c, g in zip(cases, out):
        if not g.get("ok"):
            res.append((c, ["threw: %s" % g.get("err")]))
            continue
        res.append((c, compare(g.get("v"), expect_for(c, "js"))))
    return res, ""


# A fake page: it answers zip / unknown, and reports in its facts what it was handed - so the
# runner's slices, the probe rule, siblings, opts and a non-ASCII answer are all pinned.
FAKE_PAGE = r"""<script>
var FT_ZIP_KIND="archive_zip";
function _ftIsZip(h){ return h.length>=4 && h[0]===0x50 && h[1]===0x4B && h[2]===3 && h[3]===4; }
function ftFromHead(name,size,head,probes,siblings,opts){
  var v={kind:"unknown",platform:"",action:"ask",dest:"",facts:{},needs:[],warns:[],confidence:"name",why:""};
  if(_ftIsZip(head)){ v.kind=FT_ZIP_KIND; v.platform="both"; v.action="unpack_archive"; v.confidence="bytes"; v.facts={format:"zip"}; }
  if(probes && probes.length>0x8005-0x1000 && probes[0x8001-0x1000]===0x43){ v.facts.probe_seen=true; }
  v.facts.head_len=head.length; v.facts.head_past=(head[0x1000]===undefined);
  v.facts.probes_len=probes ? probes.length : -1;
  v.facts.probes_past=probes ? (probes[0x10560-0x1000]===undefined) : true;
  v.facts.sib=(siblings||[]).join("|"); v.facts.lih=!!(opts && opts.lih_installable);
  if(name.indexOf("uni")===0){ v.facts.title="\u3041\u2605"; }
  return v;
}
function unrelatedPageCode(){ document.body.innerHTML="x"; }
</script>"""


def check_js_runner():
    """The js runner on a fake page: it extracts only what ftFromHead reaches, runs it in node,
    and a wrong answer is red."""
    section("js-runner (a fake page)")
    body, why = closure(FAKE_PAGE, JS_ENTRY)
    ok(body is not None and "_ftIsZip" in body and "FT_ZIP_KIND" in body and
       "unrelatedPageCode" not in body,
       "js-runner: takes ftFromHead and exactly what it reaches", why)
    zipc = {"id": "zip", "name": "a.zip", "size": 0x2000, "langs": ["py", "js"],
            "runs": [[0, "504b0304"]],
            "expect": {"kind": "archive_zip", "platform": "both", "action": "unpack_archive",
                       "why": "", "confidence": "bytes", "facts": {"format": "zip"}}}
    unk = {"id": "unk", "name": "a.dat", "size": 0x20, "langs": ["py", "js"], "runs": [[0, "01"]],
           "expect": {"kind": "unknown", "platform": "", "action": "ask", "why": "",
                      "confidence": "name"}}
    wrong = json.loads(json.dumps(zipc))
    wrong["id"] = "wrong"
    wrong["expect"]["kind"] = "archive_7z"
    iso = {"id": "probe", "name": "a.iso", "size": 0x9000, "langs": ["py", "js"],
           "runs": [[0x8001, "4344303031"]],
           "expect": {"kind": "unknown", "platform": "", "action": "ask", "why": "",
                      "confidence": "name", "facts": {"probe_seen": True}}}

    def seen(cid, name, size, facts, **kw):
        c = {"id": cid, "name": name, "size": size, "langs": ["py", "js"], "runs": [[0, "504b0304"]]
             if name.endswith(".zip") else [[0, "01"]],
             "expect": {"kind": "archive_zip" if name.endswith(".zip") else "unknown",
                        "platform": "both" if name.endswith(".zip") else "",
                        "action": "unpack_archive" if name.endswith(".zip") else "ask", "why": "",
                        "confidence": "bytes" if name.endswith(".zip") else "name", "facts": facts}}
        c.update(kw)
        return c
    big = 0x200000
    slices = [
        # A file larger than the probe range: head stops at 0x1000, the probes at 0x10560.
        seen("big-image", "big.ffpkg", big, {"head_len": HEAD_LEN, "head_past": True,
                                             "probes_len": PROBE_END - HEAD_LEN, "probes_past": True}),
        seen("big-unknown", "big.dat", big, {"probes_len": PROBE_END - HEAD_LEN}),
        # A known kind by its head (a zip) gets no probe read, even when large.
        seen("big-zip", "big.zip", big, {"head_len": HEAD_LEN, "probes_len": -1}),
        seen("mid-iso", "mid.iso", 0x9000, {"head_len": HEAD_LEN, "probes_len": 0x8000}),
        seen("small", "small.bin", 0x800, {"head_len": 0x800, "probes_len": -1}),
        seen("sib-opts", "s.dat", 0x20, {"sib": "a.cue|b.bin", "lih": True},
             siblings=["a.cue", "b.bin"], opts={"lih_installable": True}),
    ]
    res, why = run_js([zipc, unk, wrong, iso] + slices, FAKE_PAGE)
    if not ok(res is not None, "js-runner: node runs the fake page", why):
        return
    got = dict((c["id"], bad) for c, bad in res)
    ok(not got["zip"] and not got["unk"], "js-runner: right answers pass",
       "%r %r" % (got["zip"], got["unk"]))
    ok(bool(got["wrong"]), "js-runner: a wrong answer from the page is red (control)")
    ok(not got["probe"], "js-runner: the probe slice reaches ftFromHead", "%r" % got["probe"])
    ok(not got["big-image"] and not got["mid-iso"] and not got["small"],
       "js-runner: head is [0, 0x1000) and the probes [0x1000, 0x10560), never more",
       "%r %r %r" % (got["big-image"], got["mid-iso"], got["small"]))
    ok(not got["big-zip"] and not got["big-unknown"],
       "js-runner: the probes go only to a mount-image candidate (probe_exts, or unknown by its head)",
       "%r %r" % (got["big-zip"], got["big-unknown"]))
    ok(not got["sib-opts"], "js-runner: siblings and opts reach ftFromHead", "%r" % got["sib-opts"])
    res, why = run_js([seen("unicode", "uni.dat", 0x20, {"title": chr(0x3041) + chr(0x2605)})], FAKE_PAGE)
    ok(res is not None and not res[0][1],
       "js-runner: a non-ASCII answer arrives intact (node's output is UTF-8)",
       why or "%r" % (res[0][1],))
    res, why = run_js([zipc], "<script>function other(){}</script>")
    ok(res is None and "no function ftFromHead" in why,
       "js-runner: a page without ftFromHead is red, not skipped", why)


def check_js(doc):
    section("js")
    cases = [c for c in doc["cases"] if "js" in (c.get("langs") or ())]
    if not cases:
        print("  SKIP js lane: 0 of %d cases carry \"js\" - the page's %s is not checked until "
              "cases are tagged js" % (len(doc["cases"]), JS_ENTRY))
        return
    folders = [c["id"] for c in cases if "folder" in c]
    ok(not folders, "js: no folder case is tagged js (the page has no folder twin in this runner)",
       ", ".join(folders))
    cases = [c for c in cases if "folder" not in c]
    with io.open(PAGE_PATH, encoding="utf-8") as f:
        page = f.read()
    res, why = run_js(cases, page)
    if not ok(res is not None, "js: the page's %s runs in node" % JS_ENTRY, why):
        return
    for c, bad in res:
        ok(not bad, "js: %s (%s) -> %s / %s" % (c["id"], c["name"], expect_for(c, "js")["kind"],
                                                 expect_for(c, "js")["action"]), "; ".join(bad))
    print("    %d cases through the page's %s" % (len(res), JS_ENTRY))


def check_c(doc):
    section("c")
    n = sum(1 for c in doc["cases"] if "c" in (c.get("langs") or ()))
    if not n:
        print("  SKIP c lane: 0 of %d cases carry \"c\" - shared/pms_ftype.h is checked by "
              "tools/test_ftype_c.py once cases are tagged c" % len(doc["cases"]))
        return
    ok(os.path.isfile(C_RUNNER), "c: %d cases are run by tools/test_ftype_c.py" % n)


# --------------------------------------------------------------------------------------------- #
# probes                                                                                          #
# --------------------------------------------------------------------------------------------- #
def _elf(e_type, machine=0x3E, cls=2):
    h = bytearray(0x40)
    h[0:4] = b"\x7fELF"
    h[4], h[5] = cls, 1
    h[0x10:0x12] = e_type.to_bytes(2, "little")
    h[0x12:0x14] = machine.to_bytes(2, "little")
    return bytes(h)


def _reader(b):
    return lambda off, n: b[off:off + n]


def check_probes():
    section("probes")
    ok(filetypes.elf_kind(_elf(3)) == "payload" and filetypes.elf_kind(_elf(2)) == "payload",
       "probes: elf_kind takes ET_DYN and ET_EXEC x86-64 as payloads")
    ok(filetypes.elf_kind(_elf(0xFE18)) == "prx" and filetypes.elf_kind(_elf(0xFE10)) == "prx",
       "probes: elf_kind calls 0xFE18 / 0xFE10 a plugin")
    ok(filetypes.elf_kind(_elf(3, machine=0xB7)) == "wrong_arch",
       "probes: elf_kind refuses AArch64")
    ok(filetypes.elf_kind(_elf(3, cls=1)) == "wrong_arch" and filetypes.elf_kind(b"\x7fELF") ==
       "wrong_arch" and filetypes.elf_kind(b"MZ\x90\x00") == "",
       "probes: elf_kind refuses 32-bit and a cut header; a non-ELF is not an ELF")
    ok(filetypes.is_cheat_json('{"name":"a","id":"CUSA00001","process":"eboot.bin","mods":[]}') and
       filetypes.is_cheat_json(b'\xef\xbb\xbf  {"mods": []}') and
       filetypes.is_cheat_json('{"name": "x", "process": "eboot.bin"}'),
       "probes: is_cheat_json takes mods, name+process, a BOM and leading space")
    ok(not filetypes.is_cheat_json('{"titleId":"PPSA00001","contentId":"x","titleName":"y"}') and
       not filetypes.is_cheat_json('{"schema":1,"kind":"payload","filename":"a.elf"}') and
       not filetypes.is_cheat_json('[{"title":"a","url":"b"}]') and
       not filetypes.is_cheat_json('{"name": "x"}') and
       not filetypes.is_cheat_json('{' + ' ' * 5000 + '"mods": []}'),
       "probes: is_cheat_json leaves param.json, meta.json, GAMES.json, a bare name and a late key")
    # The window is the first 4096 BYTES of the file, whatever the characters in it: 1500
    # three-byte characters put "process" past byte 4096 although it is the 1512th character.
    cjk = u'{"name": "' + chr(0x3042) * 1500 + u'", "process": "eboot.bin"}'
    tail = b'", "process": "eboot.bin"}'
    edge = b'{"name": "' + b"x" * (4096 - 10 - len(b'", "process":')) + tail
    ok(filetypes.is_cheat_json(edge) and not filetypes.is_cheat_json(b" " + edge) and
       not filetypes.is_cheat_json(cjk) and not filetypes.is_cheat_json(cjk.encode("utf-8")) and
       not filetypes.is_cheat_json(b" " * 4090 + b'{"mods": []}') and
       filetypes.is_cheat_json(b"\xef\xbb\xbf" + b" " * 4000 + b'{"mods":[]}'),
       "probes: is_cheat_json reads the first 4096 BYTES (a key one byte past them is not seen)")
    # A byte order mark is three of those bytes: the key whose ":" is byte 4095 with the BOM is
    # seen, one byte later it is not - although it would fit if the BOM were cut off first.
    bom = b"\xef\xbb\xbf"
    bom_at = bom + b'{"name": "' + b"x" * (4096 - 3 - 10 - len(b'", "process":')) + tail
    bom_late = bom + b'{"name": "' + b"x" * (4096 - 3 - 10 - len(b'", "process":') + 1) + tail
    ok(bom_at.index(b'"process":') + 9 == 4095 and filetypes.is_cheat_json(bom_at) and
       not filetypes.is_cheat_json(bom_late),
       "probes: is_cheat_json counts a BOM toward the 4096 bytes (a key that fits only without it "
       "is not seen)")
    ok(filetypes.is_firmware("PS4UPDATE.PUP", b"") and filetypes.is_firmware("x.bin", b"SCEUF\x00") and
       not filetypes.is_firmware("pup.txt", b"hello"),
       "probes: is_firmware by .PUP name and by SCEUF magic only")
    ok(filetypes.MOUNT_EXTS == (".ffpfsc", ".ffpfs", ".ffpkg", ".exfat"),
       "probes: MOUNT_EXTS is the canonical four (no .iso/.img/.fpkg/.ffpfsx)", repr(filetypes.MOUNT_EXTS))
    ok(isinstance(filetypes.MAGIC_PROVEN, frozenset) and
       set(filetypes.MAGIC_PROVEN) <= set(filetypes.MOUNT_EXTS),
       "probes: MAGIC_PROVEN is a frozenset of mount extensions", repr(filetypes.MAGIC_PROVEN))
    pfsc = b"PFSC" + b"\x01" * 0x20000
    pfs = (2).to_bytes(8, "little") + (20130315).to_bytes(8, "little") + b"\x01" * 0x100
    ufs = bytearray(0x10600)
    ufs[0x1055C:0x10560] = (0x19540119).to_bytes(4, "little")
    exf = b"\xeb\x76\x90EXFAT   " + b"\x01" * 0x100
    ok(filetypes.IMAGE_MAGIC_OK(".ffpfsc", _reader(pfsc)) is True and
       filetypes.IMAGE_MAGIC_OK(".ffpfsc", _reader(pfs)) is True and
       filetypes.IMAGE_MAGIC_OK("ffpfs", _reader(pfs)) is True and
       filetypes.IMAGE_MAGIC_OK(".FFPKG", _reader(bytes(ufs))) is True and
       filetypes.IMAGE_MAGIC_OK(".exfat", _reader(exf)) is True,
       "probes: IMAGE_MAGIC_OK finds each format's magic (.ffpfsc: a PFS superblock, or PFSC)")
    # REWRITTEN 4.0.0: H32 measured 43/43 PFS superblocks - a PFS superblock IS .ffpfsc's magic now (it
    # was this check's mismatch); the mismatch for .ffpfsc is exFAT bytes.
    ok(filetypes.IMAGE_MAGIC_OK(".ffpfsc", _reader(exf)) is False and
       filetypes.IMAGE_MAGIC_OK(".ffpfs", _reader(pfsc)) is False and
       filetypes.IMAGE_MAGIC_OK(".exfat", _reader(pfsc)) is False and
       filetypes.IMAGE_MAGIC_OK(".iso", _reader(pfsc)) is None,
       "probes: IMAGE_MAGIC_OK says False on a mismatch and None for a non-mount extension")
    zero = bytes(4096)
    r1 = filetypes.image_check("x.ffpfsc", len(zero), _reader(zero))
    r2 = filetypes.image_check("x.ffpfsc", len(pfsc), _reader(pfsc))
    junk = b"\x01\x02" * 0x10000
    # REWRITTEN 4.0.0: H32 measured 43/43 PFS superblocks - .ffpfsc is proven by default now, so the
    # unproven direction names an empty set (r3) and the default refuses (r6).
    r3 = filetypes.image_check("x.ffpfsc", len(junk), _reader(junk), magic_proven=[])
    r4 = filetypes.image_check("x.ffpfsc", len(junk), _reader(junk), magic_proven=[".ffpfsc"])
    r5 = filetypes.image_check("eboot.bin", len(zero), _reader(zero))
    r6 = filetypes.image_check("x.ffpfsc", len(junk), _reader(junk))
    r7 = filetypes.image_check("x.ffpfs", len(junk), _reader(junk))
    # the format-free rule on its own: zeros refused with no format proven (.ffpfsc's magic cannot do it)
    r8 = filetypes.image_check("x.ffpfsc", len(zero), _reader(zero), magic_proven=[])
    ok(r1["verdict"] == "refuse" and r1["why"] == "send_image_bad_magic" and r8["verdict"] == "refuse" and
       r2["verdict"] == "ok" and
       r3["verdict"] == "warn" and r4["verdict"] == "refuse" and
       r5 == {"verdict": "ok", "format": "", "why": ""} and
       r6["verdict"] == "refuse" and r6["why"] == "send_image_bad_magic" and r7["verdict"] == "warn",
       "probes: image_check refuses zeros, passes a real magic, warns on an unproven mismatch, "
       "refuses a proven one (.ffpfsc by default, .ffpfs not), and never checks a file that is not a "
       "mount image", "%r %r %r %r %r %r %r %r" % (r1, r2, r3, r4, r5, r6, r7, r8))
    # .ffpfsc's ONE rule (pfsc_head_ok - the page's ftPfscOk and the consoles' pms_ft_pfsc_ok answer the
    # same PFSC_PROBES in the twins and in tools/test_ftype_c.py's spec): the magic at 8, not the version
    # at 0; PFSC at 0 too; nothing shorter than what it reads.
    bad = ["%s -> %r" % (h, filetypes.pfsc_head_ok(bytes.fromhex(h))) for h, w in PFSC_PROBES
           if filetypes.pfsc_head_ok(bytes.fromhex(h)) is not w]
    ok(not bad, "probes: pfsc_head_ok - a PFS superblock (LE u64 @8 == 20130315, any version) or PFSC @0 "
       "is .ffpfsc's magic, nothing else", "; ".join(bad))

    def boom(off, n):
        raise OSError("gone")
    try:
        v, raised = filetypes.classify("x.pkg", 1 << 20, boom, None), ""
    except Exception as e:      # noqa: BLE001
        v, raised = None, "%s: %s" % (type(e).__name__, e)
    ok(not raised, "probes: classify never raises (a read that raises)", raised)
    ok(isinstance(v, dict) and v.get("kind") in filetypes.KINDS and "error" not in v["facts"],
       "probes: a read that raises is a range that is not there (nothing was caught)", repr(v))
    # classify's own except would answer "unknown" too - so nothing may have been caught.
    v = filetypes.classify(None, None, lambda o, n: None)
    v2 = filetypes.classify(None, 4096, lambda o, n: None)
    ok(isinstance(v, dict) and v.get("kind") == "unknown" and not shape_problems(v) and
       isinstance(v2, dict) and v2.get("kind") == "unknown" and not shape_problems(v2),
       "probes: classify answers with no name, no size and a read that returns None (nothing caught)",
       "%r %r" % (v, v2))
    # A cue sheet of blank lines: linear time (a regex whose \s crossed line ends took 6.6 s for
    # 32 KiB, quadratic - about two hours for the 1 MiB the text sniff reads).
    blank = b"\r\n \t\n" * ((32 << 10) // 5)
    t0 = time.time()
    v = filetypes.classify("blank.cue", len(blank), _reader(blank))
    took = time.time() - t0
    ok(v["kind"] == "retro_set" and took < 1.0,
       "probes: a cue sheet of 32 KiB of blank lines classifies in linear time",
       "%s in %.2f s" % (v["kind"], took))
    tmp = tempfile.mkdtemp(prefix="pms_ftpath_")
    try:
        with open(os.path.join(tmp, "Disc.cue"), "wb") as f:
            f.write(b'FILE "Disc.bin" BINARY\n  TRACK 01 MODE2/2352\n')
        with open(os.path.join(tmp, "Disc.bin"), "wb") as f:
            f.write(b"\x01\x02\x03\x04" * 64)
        os.makedirs(os.path.join(tmp, "App", "sce_sys"))
        with open(os.path.join(tmp, "App", "sce_sys", "param.json"), "wb") as f:
            f.write(b'{"titleId": "PPSA90009", "contentId": "UP9000-PPSA90009_00-SYNTHETICPATHAPP"}')
        v1 = filetypes.classify_path(os.path.join(tmp, "Disc.bin"))
        v2 = filetypes.classify_path(os.path.join(tmp, "Disc.bin"), siblings=[])
        v3 = filetypes.classify_path(os.path.join(tmp, "App"))
        v4 = filetypes.classify_folder(os.path.join(tmp, "no such folder"))
        ok(v1["kind"] == "retro_track" and v2["kind"] == "bin_payload",
           "probes: classify_path reads the names beside a file itself (siblings=None)",
           "%s / %s" % (v1["kind"], v2["kind"]))
        ok(v3["kind"] == "folder_app" and v3["facts"].get("title_id") == "PPSA90009",
           "probes: classify_path hands a folder to classify_folder", repr(v3))
        ok(v4["kind"] == "unknown" and v4["action"] == "ask" and "error" not in v4["facts"],
           "probes: a folder that cannot be listed is unknown, nothing caught", repr(v4))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok(callable(getattr(pkg_meta, "read_header", None)),
       "probes: the package stage reads through pkg_meta.read_header")
    for name in ("param_json_from_bytes", "title_from_param_json", "firmware_from_param_json",
                 "ps5_kind", "parse_sfo", "kind_from_category"):
        ok(callable(getattr(pkg_meta, name, None)), "probes: pkg_meta.%s exists" % name)
    ok(isinstance(getattr(pkg_meta, "CATEGORY_BY_KIND", None), dict),
       "probes: pkg_meta.CATEGORY_BY_KIND exists")


# --------------------------------------------------------------------------------------------- #
# Packages: the classifier and the companion's package reader say the same thing                  #
# --------------------------------------------------------------------------------------------- #
PKG_KIND = {"cnt": "pkg_ps4", "fih": "pkg_ps5", "lih": "pkg_ps5_patch"}


def facts_vs_meta(v, meta, fake_too):
    """Mismatches between a package verdict and a parse_pkg-shaped dict of facts."""
    f = v.get("facts") or {}
    pairs = [("title_id", meta.get("title_id") or ""), ("content_id", meta.get("content_id")),
             ("title", meta.get("title")), ("version", meta.get("app_ver")),
             ("category", meta.get("category")), ("pkg_kind", meta.get("kind")),
             ("wrapper", meta.get("wrapper")), ("content_type", meta.get("content_type")),
             ("content_flags", meta.get("content_flags")),
             ("install_size", meta.get("install_size")), ("required_fw", meta.get("required_fw")),
             ("origin_version", meta.get("origin_version"))]
    if fake_too:
        pairs.append(("fake", meta.get("fake")))
    bad = ["facts.%s %r, the reader says %r" % (k, f.get(k), want) for k, want in pairs
           if f.get(k) != want]
    if v.get("platform") != str(meta.get("platform") or "").lower():
        bad.append("platform %r, the reader says %r" % (v.get("platform"), meta.get("platform")))
    if v.get("kind") != PKG_KIND.get(meta.get("wrapper")):
        bad.append("kind %r for a %s" % (v.get("kind"), meta.get("wrapper")))
    return bad


def check_packages(doc):
    section("packages (the classifier and pkg_meta agree)")
    sys.path.insert(0, os.path.join(ROOT, "tools", "fixtures"))
    try:
        import pkg_builder as PB
    except ImportError as e:
        ok(False, "packages: tools/fixtures/pkg_builder.py (the shared package builder) imports", str(e))
        return
    std = PB.standard()
    for name, data in sorted(std.items()):
        v = filetypes.classify(name, len(data), _reader(bytes(data)), [])
        bad = facts_vs_meta(v, data.facts, data.facts.get("wrapper") == "fih")
        ok(not bad and v["confidence"] == "structure",
           "packages: %s reads as the shared builder says" % name, "; ".join(bad))
    caught = []
    for name, data in sorted(PB.malformed().items()):
        fn = name + (".zip" if name == "zip" else ".pkg")
        try:
            v = filetypes.classify(fn, len(data), _reader(bytes(data)), [])
        except Exception as e:      # noqa: BLE001
            caught.append("%s raised %s" % (name, type(e).__name__))
            continue
        sp = shape_problems(v)
        if sp:
            caught.append("%s: %s" % (name, ", ".join(sp)))
    ok(not caught, "packages: no malformed file (%d) makes the classifier fail"
       % len(PB.malformed()), "; ".join(caught))
    # Every package case of the spec, written out whole, against parse_pkg on the same file.
    tmp = tempfile.mkdtemp(prefix="pms_ftpkg_")
    n = n_origin = 0
    try:
        for c in doc["cases"]:
            e = c["expect"]
            if e["kind"] not in PKG_KIND.values() or "folder" in c or c["size"] > (64 << 20):
                continue
            p = os.path.join(tmp, c["id"] + ".pkg")
            with open(p, "wb") as f:
                f.write(Sparse(c).read(0, c["size"]))
            meta = pkg_meta.parse_pkg(p)
            s = Sparse(c)
            v = filetypes.classify(c["name"], c["size"], s.read, c.get("siblings") or [],
                                   **(c.get("opts") or {}))
            if v["kind"] == "pkg_split_part":
                continue
            n += 1
            # Only a LIH has an origin version: a FIH's origin-param.json is never even read.
            hdr = pkg_meta.read_header(Sparse(c).read, c["size"]) or {}
            o = (hdr.get("entries") or {}).get(pkg_meta.ENTRY_ORIGIN_PARAM_JSON)
            if hdr.get("wrapper") == "fih" and o and o[0] >= PROBE_END:
                n_origin += 1
                touched = [r for r in s.reads if not (r[0] == 0 and r[1] <= PROBE_END) and
                           r[0] < o[0] + o[1] and o[0] < r[0] + r[1]]
                ok(not touched, "packages: %s - a FIH's origin-param.json (0x2100) is never read"
                   % c["id"], "reads %r of the entry at %r" % (touched, o))
            if meta is None:
                # Nothing read: either the header (facts from the name) or its param file.
                ok((v["confidence"] == "name" and "header_unreadable" in v["warns"]) or
                   (v["confidence"] == "structure" and "param_unreadable" in v["warns"]),
                   "packages: %s - parse_pkg reads nothing, the classifier says so" % c["id"],
                   "confidence %s, warns %r" % (v["confidence"], v["warns"]))
                continue
            bad = facts_vs_meta(v, meta, meta.get("wrapper") == "fih")
            ok(not bad, "packages: %s - the classifier and parse_pkg agree" % c["id"], "; ".join(bad))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok(n >= 15, "packages: %d package cases compared with parse_pkg" % n)
    ok(n_origin >= 2, "packages: %d FIH cases carry an origin-param.json (0x2100)" % n_origin)


# --------------------------------------------------------------------------------------------- #
# The shipped cheat library                                                                       #
# --------------------------------------------------------------------------------------------- #
def check_cheat_library():
    section("cheats (the shipped library)")
    base = os.path.join(ROOT, "assets", "cheats")
    # By the file's own extension (a folder may hold a stray file of another kind).
    # A .xml is a game patch (<Patch>) or a decrypted trainer (<Trainer>, the mc4 folder's .mc4.xml).
    want = {".json": ("cheat_json",), ".shn": ("cheat_xml",), ".mc4": ("cheat_xml",),
            ".xml": ("patch_xml", "cheat_xml")}
    got = dict((k, [0, []]) for k in want)
    others = []
    for dp, _dn, fn in os.walk(base):
        for n in sorted(fn):
            p = os.path.join(dp, n)
            ext = os.path.splitext(n)[1].lower()
            if ext not in want:
                others.append(os.path.relpath(p, base))
                continue
            v = filetypes.classify_path(p, siblings=[])
            got[ext][0] += 1
            if v["kind"] not in want[ext] or v["action"] != "cheat_inbox":
                got[ext][1].append("%s -> %s/%s" % (os.path.relpath(p, base), v["kind"], v["action"]))
            if ext == ".json":
                with open(p, "rb") as f:
                    if not filetypes.is_cheat_json(f.read(4096)):
                        got[ext][1].append("%s: is_cheat_json False" % n)
    for ext in sorted(want):
        n, wrong = got[ext]
        ok(n and not wrong, "cheats: every shipped %s cheat (%d) is %s" % (ext, n, " or ".join(want[ext])),
           "; ".join(wrong[:5]) + (" (+%d)" % (len(wrong) - 5) if len(wrong) > 5 else ""))
    total = sum(v[0] for v in got.values())
    ok(total > 5000, "cheats: the whole library was read (%d cheat files)" % total)
    print("    %d cheat files read; %d other files beside them (%s)"
          % (total, len(others), ", ".join(sorted(set(os.path.basename(o) for o in others))[:6])))


# --------------------------------------------------------------------------------------------- #
# Twins: the lists every home holds, and the needs sentence                                       #
# --------------------------------------------------------------------------------------------- #
# (pkg_kind, title id, origin) -> what the needs sentence must be, on the PC, the page and the consoles
# alike (tools/test_ftype_c.py runs these through pms_ft_pkg_needs; there a NUL ends the value and
# marks it cut, as json_str_after's \u0000 does).
NEEDS_PROBES = [
    (("update", "CUSA90{01", ""), []),                      # a param.sfo TITLE_ID that is not an id
    (("dlc", chr(0xFFFD) + "PSA90603", ""), []),            # a param.json titleId with a bad byte
    (("update", "CUSA9000" + chr(0xFF11), ""), []),         # a full-width digit is no ASCII digit
    (("update", "cusa90001", ""), []),                      # lower case
    (("update", "CUSA900011", ""), []),                     # ten characters
    (("update", "CUSA9000", ""), []),                       # eight
    (("dlc", " CUSA90001", ""), []),                        # a space before it
    (("update", "CUS_90001", ""), []),                      # a character between Z and a
    (("update", "CUS@90001", ""), []),                      # ...just before A
    (("update", "CUSA9000:", ""), []),                      # ...just past 9
    (("update", "CUSA9000/", ""), []),                      # ...just before 0
    (("dlc", "PPSA90603\x00JUNK", ""), []),                 # a titleId holding \u0000 (a console's ends there)
    (("dlc", "\x00PPSA90603", ""), []),
    (("update", "CUSA90001", "01.100 000"), ["base game CUSA90001"]),     # a version with a space
    (("update", "CUSA90001", "01.100\t000"), ["base game CUSA90001"]),    # ...a tab
    (("update", "CUSA90001", "01.100\n000"), ["base game CUSA90001"]),    # ...a line end
    (("update", "CUSA90001", "01.100\r000"), ["base game CUSA90001"]),
    (("update", "CUSA90001", "01.100\x01000"), ["base game CUSA90001"]),  # ...another control character
    (("update", "CUSA90001", "01.100.000\x00 x"), ["base game CUSA90001"]),   # ...\u0000 (a console's ends there)
    (("update", "CUSA90001", "01.100.000\x00"), ["base game CUSA90001"]),
    (("update", "CUSA90001", "01.100" + chr(0xA0) + "000"),                  # a no-break space is past U+0020
     ["base game CUSA90001 01.100" + chr(0xA0) + "000"]),
    (("update", "CUSA90001", "01.100.000" + chr(0x7F)), ["base game CUSA90001 01.100.000" + chr(0x7F)]),
    (("update", "CUSA90001", "01.100.000"), ["base game CUSA90001 01.100.000"]),
    (("dlc", "PPSA90001", ""), ["base game PPSA90001"]),
    (("base", "PPSA90001", "01.000"), []),                  # a base game needs nothing
    (("update", "", ""), []),
]

# (a file's first bytes, hex) -> is it .ffpfsc's magic? The one rule of filetypes.pfsc_head_ok, the
# page's ftPfscOk and the consoles' pms_ft_pfsc_ok (tools/test_ftype_c.py runs these through
# pms_image_magic_ok as files of exactly these bytes). The first is the head measured on a real PS5.
PFSC_PROBES = [
    ("02000000000000000b2a330100000000", True),         # measured: version 2, the magic at 8
    ("01000000000000000b2a330100000000", True),         # version 1 - the version is not the rule
    ("ffffffffffffffff0b2a330100000000", True),         # ...any version
    ("50465343", True),                                 # "PFSC" at 0, four bytes and nothing else
    ("5046534300000000000000000000000000", True),
    ("0b2a3301000000000000000000000000", False),        # the magic at 0, not 8
    ("0002000000000000000b2a3301000000", False),        # the measured head one byte late (magic at 9)
    ("02000000000000000b2a3301000000", False),          # cut at 15 bytes: the magic not whole
    ("02000000000000000b2a330100000001", False),        # its top byte not zero
    ("02000000000000000c2a330100000000", False),        # one bit off
    ("504653", False),                                  # "PFS" alone
    ("70667363000000000000000000000000", False),        # "pfsc", lower case
    ("00000000000000000000000000000000", False),
    ("", False),
]

TWIN_JS = r"""
var __IN = __NEEDS_IN__, __PF = __PFSC_IN__;
function __bytes(h){ var b=new Uint8Array(h.length/2), i; for(i=0;i<b.length;i++) b[i]=parseInt(h.substr(2*i,2),16); return b; }
process.stdout.write(JSON.stringify({
  lists: {magicProven: FT.magicProven, mountExts: FT.mountExts, probeExts: FT.probeExts},
  needs: __IN.map(function(a){ return ftPkgNeeds(a[0], a[1], a[2]); }),
  pfsc: __PF.map(function(h){ return ftPfscOk(__bytes(h)); })}));
"""


def node_run(js):
    """Run a script in node: (parsed JSON it printed, "") or (None, why)."""
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    try:
        f.write(js)
        f.close()
        try:
            r = subprocess.run(["node", f.name], capture_output=True, encoding="utf-8", errors="replace",
                               timeout=120)
        except (OSError, subprocess.SubprocessError, UnicodeError) as e:
            return None, "node did not run: %s" % e
    finally:
        os.unlink(f.name)
    if r.returncode != 0:
        return None, "node failed: %s" % (r.stderr or "")[:600]
    try:
        return json.loads(r.stdout or ""), ""
    except (ValueError, TypeError):
        return None, "node printed no answer: %s" % (r.stdout or "")[:300]


FMT_BITS = {".ffpfsc": "PMS_FT_FMT_FFPFSC", ".ffpfs": "PMS_FT_FMT_FFPFS", ".ffpkg": "PMS_FT_FMT_FFPKG",
            ".exfat": "PMS_FT_FMT_EXFAT"}


def header_proven(text):
    """The set of extensions shared/pms_ftype.h's PMS_FT_MAGIC_PROVEN names, read from its #defines
    (a bit-or of PMS_FT_FMT_* names and numbers) - or None when it cannot be read."""
    vals = {}
    for m in re.finditer(r"(?m)^#define\s+(PMS_FT_FMT_\w+)\s+(\d+)u?\s*$", text):
        vals[m.group(1)] = int(m.group(2))
    m = re.search(r"(?m)^#define\s+PMS_FT_MAGIC_PROVEN\s+(.+?)\s*$", text)
    if not m or set(vals) != set(FMT_BITS.values()):
        return None
    expr = m.group(1)
    for k, v in vals.items():
        expr = expr.replace(k, str(v))
    expr = re.sub(r"(\d+)u\b", r"\1", expr)
    if not re.fullmatch(r"[\d\s|()]+", expr):
        return None
    bits = eval(expr, {"__builtins__": {}}, {})       # digits, |, parentheses only (checked above)
    return set(e for e, name in FMT_BITS.items() if bits & vals[name])


def check_twins():
    section("twins")
    with io.open(PAGE_PATH, encoding="utf-8") as f:
        page = f.read()
    with io.open(HEADER_PATH, encoding="utf-8") as f:
        hdr = f.read()
    hp = header_proven(hdr)
    ok(hp is not None and hp == set(filetypes.MAGIC_PROVEN),
       "twins: shared/pms_ftype.h's PMS_FT_MAGIC_PROVEN names filetypes.MAGIC_PROVEN",
       "header %r, filetypes %r" % (sorted(hp) if hp is not None else None, sorted(filetypes.MAGIC_PROVEN)))
    two = re.sub(r"(?m)^#define\s+PMS_FT_MAGIC_PROVEN\s+.+$",
                 "#define PMS_FT_MAGIC_PROVEN (PMS_FT_FMT_FFPFSC | PMS_FT_FMT_EXFAT)", hdr)
    ok(two != hdr and header_proven(two) == {".ffpfsc", ".exfat"} and
       header_proven("#define PMS_FT_MAGIC_PROVEN 0u") is None,
       "twins: the header's set is read from its bits (control: two formats read as two; no bit table, "
       "no answer)")
    want_needs = [w for _a, w in NEEDS_PROBES]
    got_py = [filetypes._pkg_needs(*a) for a, _w in NEEDS_PROBES]
    ok(got_py == want_needs, "twins: filetypes._pkg_needs names only a whole ASCII title id, and a version "
       "holding no character up to U+0020", "; ".join("%r -> %r" % (a, g) for (a, w), g in zip(NEEDS_PROBES, got_py)
                                                      if g != w))
    b1, why1 = closure(page, "ftPkgNeeds")
    b2, why2 = closure(page, "FT")
    b3, why3 = closure(page, "ftPfscOk")
    if not ok(b1 is not None and b2 is not None and b3 is not None, "twins: the page has ftPkgNeeds, ftPfscOk and FT",
              why1 or why2 or why3):
        return
    js = (b2 + "\n" + b1 + "\n" + b3 + "\n" +
          TWIN_JS.replace("__NEEDS_IN__", json.dumps([list(a) for a, _w in NEEDS_PROBES]))
          .replace("__PFSC_IN__", json.dumps([h for h, _w in PFSC_PROBES])))
    out, why = node_run(js)
    if not ok(out is not None, "twins: the page's lists and ftPkgNeeds run in node", why):
        return
    lists = out.get("lists") or {}
    want = {"magicProven": sorted(filetypes.MAGIC_PROVEN), "mountExts": list(filetypes.MOUNT_EXTS),
            "probeExts": list(filetypes.PROBE_EXTS)}
    have = {"magicProven": sorted(lists.get("magicProven") or []), "mountExts": lists.get("mountExts"),
            "probeExts": lists.get("probeExts")}
    ok(have == want, "twins: the page's FT.magicProven / FT.mountExts / FT.probeExts equal filetypes' "
       "MAGIC_PROVEN / MOUNT_EXTS / PROBE_EXTS", "page %r, filetypes %r" % (have, want))
    gj = out.get("needs") or []
    ok(gj == want_needs and gj == got_py, "twins: the page's ftPkgNeeds says what filetypes._pkg_needs says",
       "; ".join("%r -> page %r, pc %r" % (a, g, p) for (a, _w), g, p in zip(NEEDS_PROBES, gj, got_py) if g != p
                 ) or repr(gj))
    # .ffpfsc's one rule: the page's ftPfscOk answers every probe as filetypes.pfsc_head_ok and the table
    want_pf = [w for _h, w in PFSC_PROBES]
    py_pf = [filetypes.pfsc_head_ok(bytes.fromhex(h)) for h, _w in PFSC_PROBES]
    gp = out.get("pfsc") or []
    ok(gp == want_pf and py_pf == want_pf,
       "twins: the page's ftPfscOk and filetypes.pfsc_head_ok give .ffpfsc ONE rule (a PFS superblock at 8, "
       "any version, or PFSC at 0)",
       "; ".join("%s -> page %r, pc %r, want %r" % (h, g, p, w)
                 for (h, w), g, p in zip(PFSC_PROBES, gp + [None] * len(PFSC_PROBES), py_pf) if g != w or p != w))


# --------------------------------------------------------------------------------------------- #
# Labels (R6): these files go to GitHub and their check names are printed - a line names the       #
# feature (A8, B3, the twins), never the wave of work or the review that asked for it               #
# --------------------------------------------------------------------------------------------- #
LABEL_FILES = ("companion/filetypes.py", "shared/pms_ftype.h", "tools/test_filetypes.py", "tools/test_ftype_c.py",
               "tools/test_send_analyze.py", "tools/ftype_harness.c", "tools/fixtures/filetype_cases.json")
# a work wave (a W, a digit, a letter), a review finding's id (two capitals, digits, a dash), a
# verifier's name with its finding, a fix round
_LABEL_RX = re.compile(r"\bW[1-9][a-z]?\b|\b[A-Z]{2}\d+-\d+[a-z]?\b|\bv-[a-z]+ F\d+\b|\bfix round \d+\b")


def labels_in(text):
    return [ln.strip() for ln in text.splitlines() if _LABEL_RX.search(ln)]


def check_labels(texts=None):
    """texts: {relative path: text} in place of the files (a perturbation hands a copy's text)."""
    section("labels")
    hits = []
    for rel in LABEL_FILES:
        if texts and rel in texts:
            text = texts[rel]
        else:
            with io.open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace") as f:
                text = f.read()
        hits += ["%s: %s" % (rel, ln[:100]) for ln in labels_in(text)]
    ok(not hits, "labels: no line of the file-type twins' files names a work wave or a review - the "
       "feature names it", "; ".join(hits[:4]))
    # control: each kind of label is seen (built from parts, so this file holds none)
    samples = ["# " + "W" + "2c-ft (the needs sentence)", '"' + "RV" + '1-7a: a payload placed"',
               "(" + "v-" + "reader F3)", "# ---- fix " + "round 1: every value read whole"]
    ok(all(labels_in(s) for s in samples) and not labels_in("A8: B3: UTF-8 0x1055C PPSA90001 01.100-000"),
       "labels: a wave, a review id, a verifier's finding and a fix round are each seen (control)")


def main():
    doc = load_doc()
    check_table(doc)
    check_py(doc)
    check_js_runner()
    check_js(doc)
    check_c(doc)
    check_probes()
    check_packages(doc)
    check_cheat_library()
    check_twins()
    check_labels()
    print()
    if _fails:
        print("test_filetypes: %d of %d checks FAILED" % (len(_fails), _n[0]))
        return 1
    print("test_filetypes: all %d checks pass" % _n[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
