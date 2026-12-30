#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""shared/pms_ftype.h - what the consoles make of a file - held to the companion's answer.

WHY. Both consoles read packages, check images before a watch folder, gate ELF payloads and sniff
cheat files - four readers that used to disagree with the PC (a PS5 package read as a PS4 one by
its name, a 4 KiB zero .ffpfsc offered to the mounter, a param.json filed as a cheat). One spec now
says what each file is: tools/fixtures/filetype_cases.json. This runs its "c" lane: the header is
built into tools/ftype_harness.c exactly as the consoles include it, with the consoles' own
json_str_after (lifted out of ps5-app/onconsole/server.c and ps4-app/onconsole/cheat_core.h by
text), and every case goes through it.

  build     the harness with gcc -O0 -Wall -Wextra -Werror and the stack gate
            -Wframe-larger-than=4096 (an error; every static function emitted so every frame is
            measured), and a control: a function holding 8 KiB on its stack must fail that build.
            An AddressSanitizer + UndefinedBehaviorSanitizer build of the same harness.
  spec      the cases the C reader claims are EXACTLY the cases tagged "c"; every one of them gives
            its expect (with expect_c, where the console honestly reads less, laid over it) by the
            spec's own comparison (tools/test_filetypes.py compare); every verdict has the spec's
            shape. Controls: a wrong answer, an untagged claim and a tagged case left unclaimed are
            each red.
  agree     the C verdict equals companion/filetypes.py classify() - kind, platform, action, dest,
            why, confidence, warns, needs and every fact the C reader gives - on every input it
            claims, and it claims every input whose PC answer is one of its families (packages,
            split sets, mount images, ELF, cheat JSON, firmware). Inputs: the spec; every spec file
            renamed to a mount image (.ffpkg, .exfat, a proven .ffpfsc), to .txt, .bin and .json;
            the shared package builder (standard and malformed); param.json and param.sfo shapes
            (languages, duplicates, numbers, firmware forms, invalid JSON, BOM and NULs, values
            behind 400 spaces, long firmware texts, CPython's 4300-digit integer limit, the sign
            aside); cheat
            files around the 4096-byte and 4096-character windows and the white space around their
            "{" and keys; edges (a big-endian ELF, CNT and FIH fields that wrap 64 bits, file
            names of 700 bytes); and 150 mutated packages. The needs sentence names only a whole
            title id (a broken TITLE_ID or titleId names none) and a version holding no character
            up to U+0020, and a PFS image's pfs_version is reported only below 2^53 - as on the PC
            and the page.
  needs     pms_ft_pkg_needs itself over every probe of tools/test_filetypes.py's NEEDS_PROBES (the
            inputs filetypes._pkg_needs and the page's ftPkgNeeds are held to): the same sentence,
            or none, on every one. A NUL in a probe is what json_str_after does with \\u0000 - the
            value ends there and is marked cut (pms_ft_jnul).
  probes    pms_elf_kind, pms_is_cheat_json, the text sniff and pms_image_magic_ok (all four
            formats, and -1 for any other extension) against filetypes' own; .ffpfsc's one rule
            (pms_ft_pfsc_ok: a PFS superblock at 8 of any version, or PFSC at 0) over every head of
            tools/test_filetypes.py's PFSC_PROBES - as a file of exactly those bytes, and as a 128 KiB
            .ffpfsc judged under the console's own PMS_FT_MAGIC_PROVEN (refused unless its head is
            that magic); a mount image whose head cannot all be read (EIO part way, or at its first
            byte) gets NO verdict (-1, nothing filled) rather than a refusal for bytes nobody read -
            and the one it always got when every byte of it can be; pms_pkg_facts'
            header fields against pkg_meta.read_header and its facts against the classifier, and
            against pkg_meta.parse_pkg on the builder's well-formed packages.
  bounds    every place the header's comment says the console reads less or differently, pinned
            on purpose: an entry table row past 4096 and a param.json key past 64 KiB are not
            read, JSON nested past 512 levels is read field by field; each fact field keeps the
            PC's value cut where the header says (title id 63 bytes, content id 111 - its title id
            still found in the whole id - title 383, version 159, category 47, group 255) and
            everything else of the verdict equals the PC's; json_str_after's escapes, an ISO
            volume id's NUL bytes, a JSON float where a version belongs, ASCII case and digits, a
            JSON key compared as written. Each pin also proves the PC answers differently. Where an
            escape changes a title id or a version, the needs sentence is still the PC's own: a
            titleId or a version \\u0000 ended (in a param.json read whole or field by field, or an
            origin-param.json) names no base game and no version; \\t \\n leave a version out.
  stack     every input read again on a thread with 32 KiB of stack (a PS4 connection thread has
            256 KiB): the same answers, no crash.
  asan      the sanitizer build over every input: no error, no leak, the same answers.
  cheats    every file of the shipped cheat library: pms_is_cheat_json == filetypes.is_cheat_json,
            and every .json there is a cheat.
  consts    PMS_FT_MAGIC_PROVEN == filetypes.MAGIC_PROVEN (.ffpfsc, measured on a real PS5; a case
            that names no magic_proven runs under the header's own set, as a console's upload check
            does), the warn names == filetypes.WARNS, the
            4096-byte cheat window, PMS_FT_INT_DIGITS == this Python's int_max_str_digits.
  consoles  the header compiled with the PS5 and the PS4 toolchains (prospero-clang, orbis-clang;
            -Wall -Wextra -Werror -O0 and the stack gate, its 8 KiB control red) next to each
            console's own json_str_after, called the way a console would (facts and verdict on
            the caller's stack); and server.c / server_ps4.c themselves followed by this header
            through -fsyntax-only, so no name in it collides with either console (said and skipped
            when a generated bundle header is missing in a fresh clone).

Everything is synthetic (the spec, the builder, mutations) but the cheat library, which is the
repo's own. Files are made in WSL's /tmp (sparse - two cases are 5 and 6 GiB long) and in a
temporary folder on this PC; nothing else is written. Needs WSL with gcc; the console SDKs are optional.

    python tools/test_ftype_c.py              # everything
    python tools/test_ftype_c.py --perturb    # break the header once per PERTURBATIONS row; each
                                              # named check must go red (about 6 minutes)
"""
# PERTURBED: pms_pkg_facts reads a LIH's CNT pointer from 0x58 -> spec c: lih-update; spec c: lih-update-installable; agree
# PERTURBED: 0x21 dropped from the add-on content types -> spec c: fih-dlc; agree
# PERTURBED: the FIH format word is not checked -> spec c: fih-format-word-0; agree
# PERTURBED: the entry table read 256 rows at a time onto the stack (8 KiB) -> build: the harness compiles
# PERTURBED: the param buffer is never freed -> asan: no memory error and no leak
# PERTURBED: the cheat window is 4095 bytes -> spec c: cheat-json-bom-key-at-4k; consts
# PERTURBED: the cheat window is 4097 bytes -> spec: the C reader claims exactly the cases tagged c
# PERTURBED: UFS2's magic read 4 bytes too far -> spec c: ufs2; probes: pms_image_magic_ok
# PERTURBED: pms_elf_kind ignores e_machine -> spec c: elf-arm64; probes: pms_elf_kind
# PERTURBED: the format-free image check is gone -> spec c: zero-4k-ffpfsc-unproven; spec c: zero-1m-exfat; spec c: small-ffpkg (REWRITTEN 4.0.0: H32 measured 43/43 PFS superblocks - zero-4k-ffpfsc is refused by .ffpfsc's proven magic too)
# PERTURBED: a mount-image name over plainly other bytes is not refused -> spec c: ffpkg-is-a-zip
# PERTURBED: a character cut at the end of the window is not text -> spec c: html-cut-char-as-ffpkg; probes: the text sniff
# PERTURBED: the JSON check accepts trailing data -> agree
# PERTURBED: the first of two equal JSON keys wins -> agree
# PERTURBED: an int32 param.sfo field read as text -> agree
# PERTURBED: a firmware number read as hex whatever its form -> agree
# PERTURBED: _cut_short's FIH rule forgets the CNT header's own length -> spec c: fih-cut-in-cnt
# PERTURBED: a split part claimed without its _sc beside it -> spec c: split-no-sc
# PERTURBED: no cap on the entry table rows -> bounds: an entry table row past 4096 is not read
# PERTURBED: a 128 KiB param buffer -> bounds: a param.json key past 64 KiB is not read
# PERTURBED: no fat32_4gb warning -> spec c: fih-over-4gb
# PERTURBED: the cheat's title id searched in bytes, not characters -> agree
# PERTURBED: an update's origin-param.json read only beside a param.json -> agree; probes: pms_pkg_facts' facts
# PERTURBED: JSON nested 1024 levels deep still read as JSON -> bounds: JSON nested deeper than 512 levels is read field by field
# PERTURBED: a 40 KiB buffer on the stack of the verdict's caller path (frame gate off) -> stack: every input is read on a 32 KiB thread
# PERTURBED: pms_elf_kind ignores EI_DATA -> probes: pms_elf_kind; agree: edges
# PERTURBED: a form feed before a cheat's { is skipped -> probes: pms_is_cheat_json; agree: cheats
# PERTURBED: a vertical tab or form feed before a cheat key's colon is no white space -> probes: pms_is_cheat_json; agree: cheats
# PERTURBED: a CNT's truncation summed in 64 bits, which wraps -> agree: edges
# PERTURBED: a cut CNT's truncation summed in 64 bits, which wraps -> agree: edges
# PERTURBED: the FIH layout check without its wrap guard -> probes: pms_pkg_facts' header; agree: edges
# PERTURBED: no underscore taken after a firmware's 0x -> agree: json
# PERTURBED: a firmware text read from its first 95 bytes -> agree: json
# PERTURBED: a JSON integer firmware read from its first 95 digits -> agree: json
# PERTURBED: a decimal firmware of any number of digits -> agree: json
# PERTURBED: a JSON integer of any number of digits is JSON -> agree: json
# PERTURBED: CPython's digit limit taken as 4301 -> consts: PMS_FT_INT_DIGITS; agree: json
# PERTURBED: a JSON integer's minus sign counted as one of its digits -> agree: json
# PERTURBED: a JSON string cut to 383 bytes before it is stripped -> agree: json
# PERTURBED: defaultLanguage read from its first 63 bytes -> agree: json
# PERTURBED: a param.json content id's title id looked for in the kept 111 bytes -> bounds: a content id fact
# PERTURBED: a param.sfo CONTENT_ID's title id looked for in the kept 383 bytes -> bounds: a content id fact
# PERTURBED: a file name cut to 511 bytes -> agree: edges
# PERTURBED: a split set's group compared only when it is under 511 bytes -> bounds: a group fact
# PERTURBED: an archive's group compared by its first 255 bytes -> bounds: a group fact
# PERTURBED: a title id fact kept to 79 bytes -> bounds: a title id fact
# PERTURBED: a content id fact kept to 127 bytes -> bounds: a content id fact
# PERTURBED: a title fact kept to 399 bytes -> bounds: a title fact
# PERTURBED: a version fact kept to 175 bytes -> bounds: a version fact
# PERTURBED: a category fact kept to 63 bytes -> bounds: a category fact
# PERTURBED: a group fact kept to 299 bytes -> bounds: a group fact
# PERTURBED: a JSON string with an escape kept as written -> bounds: json_str_after's escapes
# PERTURBED: an ISO volume id's NUL bytes read as U+FFFD -> bounds: an ISO volume id's NUL bytes
# PERTURBED: a JSON float version kept as its literal -> bounds: a JSON float
# PERTURBED: a title id never upper-cased -> bounds: ASCII case and digits
# PERTURBED: a JSON key's \u00XX escapes decoded before it is compared -> bounds: a JSON key
# PERTURBED: a malformed title id named as the base game -> spec c: cnt-update-bad-tid; spec c: fih-dlc-bad-tid-byte; agree; needs: pms_ft_pkg_needs says what filetypes._pkg_needs says
# PERTURBED: a whole title id checked by its first nine characters only -> spec c: cnt-update-tid-too-long; agree; needs: pms_ft_pkg_needs says what filetypes._pkg_needs says
# PERTURBED: a title id's four letters taken up to z -> spec c: cnt-update-tid-underscore; agree; needs: pms_ft_pkg_needs says what filetypes._pkg_needs says
# PERTURBED: a needs version with a space in it kept -> spec c: lih-origin-spaced; agree; needs: pms_ft_pkg_needs says what filetypes._pkg_needs says
# PERTURBED: a needs version with a tab or a line end in it kept -> spec c: lih-origin-tab-raw; spec c: lih-origin-newline-raw; agree; needs: pms_ft_pkg_needs says what filetypes._pkg_needs says
# PERTURBED: a title id json_str_after ended at \u0000 named as the base game -> bounds: the needs sentence over json_str_after's escapes; needs: pms_ft_pkg_needs says what filetypes._pkg_needs says
# PERTURBED: a version json_str_after ended at \u0000 kept in the needs sentence -> bounds: the needs sentence over json_str_after's escapes; needs: pms_ft_pkg_needs says what filetypes._pkg_needs says
# PERTURBED: a titleId read field by field and ended at \u0000 not marked -> bounds: the needs sentence over json_str_after's escapes
# PERTURBED: a titleId read as JSON and ended at \u0000 not marked -> bounds: the needs sentence over json_str_after's escapes
# PERTURBED: an originContentVersion read as JSON and ended at \u0000 not marked -> bounds: the needs sentence over json_str_after's escapes
# PERTURBED: an origin-param.json version ended at \u0000 not marked -> bounds: the needs sentence over json_str_after's escapes
# PERTURBED: pms_ft_jnul reads an escaped backslash before u0000 as a NUL -> spec c: lih-origin-escaped-backslash; agree
# PERTURBED: pfs_version reported past 2^53 -> spec c: pfs-version-2-53; spec c: pfs-version-past-2-53; agree
# PERTURBED: pfs_version left out from 2^53 - 1 on -> spec c: pfs-version-exact-max; agree
# PERTURBED: PMS_FT_MAGIC_PROVEN names a format filetypes.MAGIC_PROVEN does not -> consts: PMS_FT_MAGIC_PROVEN == filetypes.MAGIC_PROVEN
# PERTURBED: PMS_FT_MAGIC_PROVEN without .ffpfsc (the PC's and the page's sets name it) -> consts: PMS_FT_MAGIC_PROVEN == filetypes.MAGIC_PROVEN; spec c: ffpfsc-magic-at-9; spec c: ffpfsc-holds-ufs2; probes: under the console's own PMS_FT_MAGIC_PROVEN
# PERTURBED: the .ffpfsc rule reads the PFS magic at 0, not 8 -> spec c: measured-ffpfsc-1; spec c: measured-ffpfsc-2; spec c: measured-ffpfsc-3; probes: pms_ft_pfsc_ok; probes: under the console's own PMS_FT_MAGIC_PROVEN
# PERTURBED: PFSC at 0 no longer accepted for .ffpfsc -> spec c: pfsc; spec c: ffpfsc-pfsc-at-0; probes: pms_ft_pfsc_ok
# PERTURBED: the .ffpfsc rule requires PFS version 2 -> spec c: ffpfsc-pfs-version-1; probes: pms_ft_pfsc_ok
# PERTURBED: the verdict's .ffpfsc check takes PFSC alone again (the upload's first-chunk check) -> spec c: measured-ffpfsc-1; spec c: ffpfsc-pfs-version-1; probes: under the console's own PMS_FT_MAGIC_PROVEN
# PERTURBED: pms_image_magic_ok reads 4 bytes of a .ffpfsc again (the USB lister's format) -> probes: pms_ft_pfsc_ok; probes: pms_image_magic_ok
# PERTURBED: an image that could not be read is judged by what was (its missing bytes taken for zeros) -> probes: a mount image whose first min(size, 0x10560) bytes cannot all be read gets no verdict
# PERTURBED: no verdict only when not one byte could be read -> probes: a mount image whose first min(size, 0x10560) bytes cannot all be read gets no verdict
# PERTURBED: a file shorter than 0x10560 bytes never gets a verdict -> probes: a mount image whose first min(size, 0x10560) bytes cannot all be read gets no verdict; agree
# PERTURBED: a file of any name that could not be read gets no verdict -> probes: a mount image whose first min(size, 0x10560) bytes cannot all be read gets no verdict
import io
import json
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "companion"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "fixtures"))

import filetypes  # noqa: E402
import pkg_meta  # noqa: E402
import test_filetypes as TF  # noqa: E402 - the spec's own loader and comparison
import pkg_builder as PB  # noqa: E402

SHARED = os.path.join(ROOT, "shared")
HEADER_NAME = "pms_ftype.h"
HARNESS = os.path.join(HERE, "ftype_harness.c")
PS5_SRC = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
PS4_SRC = os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")
PS4_CORE = os.path.join(ROOT, "ps4-app", "onconsole", "cheat_core.h")
CHEATS = os.path.join(ROOT, "assets", "cheats")

GCC_FLAGS = ["-std=gnu99", "-O0", "-g", "-Wall", "-Wextra", "-Werror", "-pthread",
             "-fkeep-inline-functions", "-fkeep-static-functions"]
# gcc 13 wants the limit in the -Werror form too (a bare "-Werror=frame-larger-than=" is refused);
# clang wants it without.
GCC_FRAME = ["-Wframe-larger-than=4096", "-Werror=frame-larger-than=4096"]
CLANG_FRAME = ["-Wframe-larger-than=4096", "-Werror=frame-larger-than"]
ASAN_FLAGS = ["-std=gnu99", "-O1", "-g", "-Wall", "-Wextra", "-Werror", "-pthread", "-fsanitize=address,undefined",
              "-fno-omit-frame-pointer", "-fno-sanitize-recover=all"]
SDK_ENV = 'export LD_LIBRARY_PATH="$HOME/clang18/usr/lib/llvm-18/lib:$HOME/clang18/usr/lib/x86_64-linux-gnu"'
PS5_CC = "$HOME/sdk/ps5-payload-sdk/bin/prospero-clang"
PS4_CC = "$HOME/sdk/ps4-payload-sdk/bin/orbis-clang"

FMT_BITS = {".ffpfsc": 1, ".ffpfs": 2, ".ffpkg": 4, ".exfat": 8}
# Every input is read again on a thread with this much stack - the harness's own frames and printf
# included. A PS4 connection thread has 256 KiB.
STACK_BYTES = 32 * 1024
# The verdict facts the C reader can give.
C_FACT_KEYS = {"format", "wrapper", "title_id", "content_id", "title", "version", "category", "pkg_kind",
               "content_type", "content_flags", "install_size", "required_fw", "origin_version", "fake",
               "group", "part", "parts", "volume", "system", "disc_id", "boot", "pfs_version", "elf_type",
               "machine", "elf_class"}
FAMILY_KINDS = {"pkg_ps4", "pkg_ps5", "pkg_ps5_patch", "pkg_ps3", "pkg_split_part", "image_pfsc", "image_pfs",
                "image_ufs2", "image_exfat", "elf_payload", "cheat_json", "firmware"}

# Check names the needs rows and the unreadable-image rows of PERTURBATIONS want red.
NEEDS_CHECK = "needs: pms_ft_pkg_needs says what filetypes._pkg_needs says on every twins probe"
UNREAD_CHECK = "probes: a mount image whose first min(size, 0x10560) bytes cannot all be read gets no verdict (-1)"
BOUND_NEEDS = "bounds: the needs sentence over json_str_after's escapes is the PC's own"

PERTURBATIONS = [
    # (name, file, old, new, checks that must go red, stages it needs)
    ("pms_pkg_facts reads a LIH's CNT pointer from 0x58", "header",
     "base = pms_ft_le64(head + 0x30);", "base = pms_ft_le64(head + 0x58);",
     ["spec c: lih-update", "spec c: lih-update-installable", "agree"], ()),
    ("0x21 dropped from the add-on content types", "header",
     "out->content_type == 0x1C || out->content_type == 0x21)", "out->content_type == 0x1C || out->content_type == 0x99)",
     ["spec c: fih-dlc", "agree"], ()),
    ("the FIH format word is not checked", "header",
     "if (is_fih && fmt == 3 && nh >= 0x60) {", "if (is_fih && nh >= 0x60) {",
     ["spec c: fih-format-word-0", "agree"], ()),
    ("the entry table read 256 rows at a time onto the stack (8 KiB)", "header",
     "            unsigned char row[32];\n", "            unsigned char row[32 * 256];\n",
     ["build: the harness compiles"], ()),
    ("the param buffer is never freed", "header",
     "    free(p);\n    pms_ft_cpy(out->content_id", "    pms_ft_cpy(out->content_id",
     ["asan: no memory error and no leak"], ("asan",)),
    ("the cheat window is 4095 bytes", "header",
     "#define PMS_FT_CHEAT_WINDOW  4096", "#define PMS_FT_CHEAT_WINDOW  4095",
     ["spec c: cheat-json-bom-key-at-4k", "consts"], ()),
    ("the cheat window is 4097 bytes", "header",
     "#define PMS_FT_CHEAT_WINDOW  4096", "#define PMS_FT_CHEAT_WINDOW  4097",
     ["spec: the C reader claims exactly the cases tagged c"], ()),
    ("UFS2's magic read 4 bytes too far", "header",
     "#define PMS_FT_UFS2_AT          0x1055C", "#define PMS_FT_UFS2_AT          0x10560",
     ["spec c: ufs2", "probes: pms_image_magic_ok"], ()),
    ("pms_elf_kind ignores e_machine", "header",
     "if (head[4] == 2 && head[5] == 1 && pms_ft_le16(head + 0x12) == 0x3E && (t == 2 || t == 3))",
     "if (head[4] == 2 && head[5] == 1 && (t == 2 || t == 3))",
     ["spec c: elf-arm64", "probes: pms_elf_kind"], ()),
    # REWRITTEN 4.0.0: H32 measured 43/43 PFS superblocks - .ffpfsc is proven, so its zero head is refused by
    # its missing magic too; the format-free rule is pinned for .ffpfsc by the unproven twin case.
    ("the format-free image check is gone", "header",
     "if (c->size < PMS_FT_IMAGE_MIN || zero) {", "if (0 && (c->size < PMS_FT_IMAGE_MIN || zero)) {",
     ["spec c: zero-4k-ffpfsc-unproven", "spec c: zero-1m-exfat", "spec c: small-ffpkg"], ()),
    ("a mount-image name over plainly other bytes is not refused", "header",
     "    if (by != PMS_FT_BY_NONE) {\n        /* plainly something else",
     "    if (by != PMS_FT_BY_NONE && by != PMS_FT_BY_OTHER) {\n        /* plainly something else",
     ["spec c: ffpkg-is-a-zip"], ()),
    ("a character cut at the end of the window is not text", "header",
     "        if (err == 2) break;\n        if ((cp < 0x20", "        if (err == 2) return 0;\n        if ((cp < 0x20",
     ["spec c: html-cut-char-as-ffpkg", "probes: the text sniff"], ()),
    ("the JSON check accepts trailing data", "header",
     "    if (!depth) return p == e;", "    if (!depth) return 1;",
     ["agree"], ()),
    ("the first of two equal JSON keys wins", "header",
     "if (pms_ft_jkey_is(p, ke, key, kl)) {",
     "if (!found && pms_ft_jkey_is(p, ke, key, kl)) {",
     ["agree"], ()),
    ("an int32 param.sfo field read as text", "header",
     "        if (fmt == 0x0404) {", "        if (fmt == 0x0405) {",
     ["agree"], ()),
    ("a firmware number read as hex whatever its form", "header",
     "hex = (len >= 2 && s[0] == '0' && (s[1] == 'x' || s[1] == 'X'));", "hex = 1;",
     ["agree"], ()),
    ("_cut_short's FIH rule forgets the CNT header's own length", "header",
     "base > (unsigned long long)size - PMS_FT_CNT_LEN);", "base > (unsigned long long)size);",
     ["spec c: fih-cut-in-cnt"], ()),
    ("a split part claimed without its _sc beside it", "header",
     "            ok = strlen(s) == gl + 7 && pms_ft_eq_ci_n(s, c->name, gl) && pms_ft_eq_ci_n(s + gl, \"_sc.pkg\", 7);\n        }\n        if (!ok) return 0;",
     "            ok = strlen(s) == gl + 7 && pms_ft_eq_ci_n(s, c->name, gl) && pms_ft_eq_ci_n(s + gl, \"_sc.pkg\", 7);\n        }\n        (void)ok;",
     ["spec c: split-no-sc"], ()),
    ("no cap on the entry table rows", "header",
     "unsigned rows = out->entry_count < PMS_FT_TABLE_ROWS ? out->entry_count : PMS_FT_TABLE_ROWS;",
     "unsigned rows = out->entry_count;",
     ["bounds: an entry table row past 4096 is not read"], ()),
    ("a 128 KiB param buffer", "header",
     "#define PMS_FT_PARAM_CAP     (64 * 1024)", "#define PMS_FT_PARAM_CAP     (128 * 1024)",
     ["bounds: a param.json key past 64 KiB is not read"], ()),
    ("no fat32_4gb warning", "header",
     "    if (r == 1 && c.size > PMS_FT_FAT32_MAX) v->warns |= PMS_FT_W_FAT32_4GB;\n", "",
     ["spec c: fih-over-4gb"], ()),
    ("the cheat's title id searched in bytes, not characters", "header",
     "        while (i < n && ncp < PMS_FT_CHEAT_WINDOW) {\n            int err;\n            i += pms_ft_u8(b + i, b + n, &cp[ncp], &err);",
     "        while (i < n && ncp < PMS_FT_CHEAT_WINDOW) {\n            int err;\n            (void)err;\n            cp[ncp] = b[i++];",
     ["agree"], ()),
    ("an update's origin-param.json read only beside a param.json", "header",
     "if (!is_fih && p && !out->origin_version[0] && have[2]) {",
     "if (!is_fih && p && have[1] && !out->origin_version[0] && have[2]) {",
     ["agree", "probes: pms_pkg_facts' facts"], ()),
    ("JSON nested 1024 levels deep still read as JSON", "header",
     "#define PMS_FT_JSON_DEPTH    512", "#define PMS_FT_JSON_DEPTH    1024",
     ["bounds: JSON nested deeper than 512 levels is read field by field"], ()),
    ("a 40 KiB buffer on the stack of the verdict's caller path (frame gate off)", "header",
     "    pms_ft_opts_t none;\n    pms_ft_ctx_t c;\n",
     "    pms_ft_opts_t none;\n    pms_ft_ctx_t c;\n    volatile char pms_ft_big[40 * 1024];\n    pms_ft_big[0] = 1;\n"
     "    pms_ft_big[sizeof(pms_ft_big) - 1] = pms_ft_big[0];\n",
     ["stack: every input is read on a 32 KiB thread"], ("stack", "noframe")),
    # ---- the six branches no check saw ----
    ("pms_elf_kind ignores EI_DATA", "header",
     "if (head[4] == 2 && head[5] == 1 && pms_ft_le16(head + 0x12) == 0x3E",
     "if (head[4] == 2 && pms_ft_le16(head + 0x12) == 0x3E",
     ["probes: pms_elf_kind", "agree: edges"], ()),
    ("a form feed before a cheat's { is skipped", "header",
     "while (p < e && (*p == ' ' || *p == '\\t' || *p == '\\r' || *p == '\\n')) p++;\n    if (p >= e || *p != '{') return 0;",
     "while (p < e && (*p == ' ' || *p == '\\t' || *p == '\\r' || *p == '\\n' || *p == '\\f')) p++;\n"
     "    if (p >= e || *p != '{') return 0;",
     ["probes: pms_is_cheat_json", "agree: cheats"], ()),
    ("a vertical tab or form feed before a cheat key's colon is no white space", "header",
     "*q == '\\r' || *q == '\\f' || *q == '\\v')) q++;", "*q == '\\r')) q++;",
     ["probes: pms_is_cheat_json", "agree: cheats"], ()),
    ("a CNT's truncation summed in 64 bits, which wraps", "header",
     "            out->truncated = po > 0 && ps > 0 &&\n"
     "                             (ps > (unsigned long long)size || po > (unsigned long long)size - ps);\n"
     "        }\n    } else {",
     "            out->truncated = po > 0 && ps > 0 && po + ps > (unsigned long long)size;\n        }\n    } else {",
     ["agree: edges"], ()),
    ("a cut CNT's truncation summed in 64 bits, which wraps", "header",
     "                out->truncated = po > 0 && ps > 0 &&\n"
     "                                 (ps > (unsigned long long)size || po > (unsigned long long)size - ps);\n"
     "            }",
     "                out->truncated = po > 0 && ps > 0 && po + ps > (unsigned long long)size;\n            }",
     ["agree: edges"], ()),
    ("the FIH layout check without its wrap guard", "header",
     "out->layout_ok = (a + b >= a) && base == a + b;", "out->layout_ok = base == a + b;",
     ["probes: pms_pkg_facts' header", "agree: edges"], ()),
    ("no underscore taken after a firmware's 0x", "header",
     "        p += 2;\n        if (p < e && *p == '_') p++;", "        p += 2;",
     ["agree: json"], ()),
    # ---- every value read whole ----
    ("a firmware text read from its first 95 bytes", "header",
     "    if (t) pms_ft_fw(t, strlen(t), out, osz);", "    if (t) pms_ft_fw(t, strlen(t) < 95 ? strlen(t) : 95, out, osz);",
     ["agree: json"], ()),
    ("a JSON integer firmware read from its first 95 digits", "header",
     "pms_ft_fw(vp, (size_t)(q - vp), pj->fw, sizeof(pj->fw));",
     "pms_ft_fw(vp, (size_t)(q - vp) < 95 ? (size_t)(q - vp) : 95, pj->fw, sizeof(pj->fw));",
     ["agree: json"], ()),
    ("a decimal firmware of any number of digits", "header",
     "(neg && nonzero) || (!hex && digits > PMS_FT_INT_DIGITS)) return;", "(neg && nonzero)) return;",
     ["agree: json"], ()),
    ("a JSON integer of any number of digits is JSON", "header",
     "    p = pms_ft_jscalar_py(p, e);", "    p = pms_ft_jscalar(p, e);",
     ["agree: json"], ()),
    ("CPython's digit limit taken as 4301", "header",
     "#define PMS_FT_INT_DIGITS    4300", "#define PMS_FT_INT_DIGITS    4301",
     ["consts: PMS_FT_INT_DIGITS", "agree: json"], ()),
    ("a JSON integer's minus sign counted as one of its digits", "header",
     "        (size_t)(q - p) - (*p == '-') > PMS_FT_INT_DIGITS)", "        (size_t)(q - p) > PMS_FT_INT_DIGITS)",
     ["agree: json"], ()),
    ("a JSON string cut to 383 bytes before it is stripped", "header",
     "    pms_ft_jdecode(vs, ve, d, n + 8);", "    pms_ft_jdecode(vs, ve, d, n + 8 < 384 ? n + 8 : 384);",
     ["agree: json"], ()),
    ("defaultLanguage read from its first 63 bytes", "header",
     "if (dl && dl[0]) pms_ft_pj_lang_title(lp, e, dl, strlen(dl), pj);",
     "if (dl && dl[0]) pms_ft_pj_lang_title(lp, e, dl, strlen(dl) < 63 ? strlen(dl) : 63, pj);",
     ["agree: json"], ()),
    ("a param.json content id's title id looked for in the kept 111 bytes", "header",
     "    if (cid_tid) pms_ft_tid_in_cid(t, cid_tid, 16);", "    if (cid_tid) pms_ft_tid_in_cid(out, cid_tid, 16);",
     ["bounds: a content id fact"], ()),
    ("a param.sfo CONTENT_ID's title id looked for in the kept 383 bytes", "header",
     "pms_ft_tid_in_cid(w, sf->cid_tid, sizeof(sf->cid_tid));",
     "pms_ft_tid_in_cid(v->s, sf->cid_tid, sizeof(sf->cid_tid));",
     ["bounds: a content id fact"], ()),
    ("a file name cut to 511 bytes", "header",
     "    for (size_t i = 0; i <= n; i++) c.low[i] = pms_ft_lc(c.name[i]);",
     "    for (size_t i = 0; i <= n; i++) c.low[i] = i < 511 ? pms_ft_lc(c.name[i]) : 0;",
     ["agree: edges"], ()),
    ("a split set's group compared only when it is under 511 bytes", "header",
     "ok = strlen(s) == gl + 7 && pms_ft_eq_ci_n(s, c->name, gl) &&",
     "ok = gl < 511 && strlen(s) == gl + 7 && pms_ft_eq_ci_n(s, c->name, gl) &&",
     ["bounds: a group fact"], ()),
    ("an archive's group compared by its first 255 bytes", "header",
     "    size_t gl = strlen(group);                 /* the group whole, compared without case */",
     "    size_t gl = strlen(group) < 255 ? strlen(group) : 255;",
     ["bounds: a group fact"], ()),
    # ---- every documented cap and difference, pinned ----
    ("a title id fact kept to 79 bytes", "header",
     "#define PMS_FT_TID_MAX       64", "#define PMS_FT_TID_MAX       80",
     ["bounds: a title id fact"], ()),
    ("a content id fact kept to 127 bytes", "header",
     "#define PMS_FT_CID_MAX       112", "#define PMS_FT_CID_MAX       128",
     ["bounds: a content id fact"], ()),
    ("a title fact kept to 399 bytes", "header",
     "#define PMS_FT_TITLE_MAX     384", "#define PMS_FT_TITLE_MAX     400",
     ["bounds: a title fact"], ()),
    ("a version fact kept to 175 bytes", "header",
     "#define PMS_FT_VER_MAX       160", "#define PMS_FT_VER_MAX       176",
     ["bounds: a version fact"], ()),
    ("a category fact kept to 63 bytes", "header",
     "#define PMS_FT_CAT_MAX       48", "#define PMS_FT_CAT_MAX       64",
     ["bounds: a category fact"], ()),
    ("a group fact kept to 299 bytes", "header",
     "#define PMS_FT_GROUP_MAX     256", "#define PMS_FT_GROUP_MAX     300",
     ["bounds: a group fact"], ()),
    ("a JSON string with an escape kept as written", "header",
     "    if (pms_ft_jstr(t + 4, t + n + 6) == t + n + 6) {",
     "    if (pms_ft_jstr(t + 4, t + n + 6) == t + n + 6 && !memchr(vs, 0x5C, n)) {",
     ["bounds: json_str_after's escapes"], ()),
    ("an ISO volume id's NUL bytes read as U+FFFD", "header",
     "pms_ft_put(raw, &o, sizeof(raw), pvd[i] < 0x80 ? pvd[i] : 0xFFFD);",
     "pms_ft_put(raw, &o, sizeof(raw), pvd[i] && pvd[i] < 0x80 ? pvd[i] : 0xFFFD);",
     ["bounds: an ISO volume id's NUL bytes"], ()),
    ("a JSON float version kept as its literal", "header",
     "    if (!q || !is_int) return;                     /* a float: the PC prints Python's float */",
     "    if (!q) return;",
     ["bounds: a JSON float"], ()),
    ("a title id never upper-cased", "header",
     "    for (char *q = tid; *q; q++) if (pms_ft_lower((unsigned char)*q)) *q = (char)(*q - 32);\n", "",
     ["bounds: ASCII case and digits"], ()),
    ("a JSON key's \\u00XX escapes decoded before it is compared", "header",
     "    return (size_t)(ke - ks) == kl + 2 && !memcmp(ks + 1, key, kl);\n}",
     "    size_t i = 0;\n"
     "    for (ks++, ke--; ks < ke; i++) {\n"
     "        int ch = (unsigned char)*ks;\n"
     "        if (ch == 0x5C && ke - ks >= 6 && ks[1] == 'u' && ks[2] == '0' && ks[3] == '0') {\n"
     "            ch = pms_ft_hexv((unsigned char)ks[4]) * 16 + pms_ft_hexv((unsigned char)ks[5]);\n"
     "            ks += 6;\n"
     "        } else {\n"
     "            ks++;\n"
     "        }\n"
     "        if (i >= kl || ch != (unsigned char)key[i]) return 0;\n"
     "    }\n"
     "    return i == kl;\n}",
     ["bounds: a JSON key"], ()),
    # ---- the needs sentence names only a whole title id and a plain version; pfs_version only
    #      below 2^53; MAGIC_PROVEN the same in the three homes ----
    ("a malformed title id named as the base game", "header",
     "!pms_ft_tid_exact(tid)) return;", "!tid[0]) return;",
     ["spec c: cnt-update-bad-tid", "spec c: fih-dlc-bad-tid-byte", "agree", NEEDS_CHECK], ()),
    ("a whole title id checked by its first nine characters only", "header",
     "    return t[9] == 0;\n}", "    return 1;\n}",
     ["spec c: cnt-update-tid-too-long", "agree", NEEDS_CHECK], ()),
    ("a title id's four letters taken up to z", "header",
     "if (i < 4 ? !(t[i] >= 'A' && t[i] <= 'Z')", "if (i < 4 ? !(t[i] >= 'A' && t[i] <= 'z')",
     ["spec c: cnt-update-tid-underscore", "agree", NEEDS_CHECK], ()),
    ("a needs version with a space in it kept", "header",
     "        if ((unsigned char)*s <= 0x20) return 0;", "        if ((unsigned char)*s < 0x20) return 0;",
     ["spec c: lih-origin-spaced", "agree", NEEDS_CHECK], ()),
    ("a needs version with a tab or a line end in it kept", "header",
     "        if ((unsigned char)*s <= 0x20) return 0;", "        if (*s == ' ') return 0;",
     ["spec c: lih-origin-tab-raw", "spec c: lih-origin-newline-raw", "agree", NEEDS_CHECK], ()),
    ("a title id json_str_after ended at \\u0000 named as the base game", "header",
     " || (cut & PMS_FT_CUT_TID) ||\n", " ||\n",
     [BOUND_NEEDS, NEEDS_CHECK], ()),
    ("a version json_str_after ended at \\u0000 kept in the needs sentence", "header",
     "!(cut & PMS_FT_CUT_ORIGIN) && ", "",
     [BOUND_NEEDS, NEEDS_CHECK], ()),
    ("a titleId read field by field and ended at \\u0000 not marked", "header",
     "        if (nul) pj->cut |= PMS_FT_CUT_TID;\n", "",
     [BOUND_NEEDS], ()),
    ("a titleId read as JSON and ended at \\u0000 not marked", "header",
     "            if (pms_ft_jnul_at(vp, e)) pj->cut |= PMS_FT_CUT_TID;\n", "",
     [BOUND_NEEDS], ()),
    ("an originContentVersion read as JSON and ended at \\u0000 not marked", "header",
     "            if (pms_ft_jnul_at(vp, e)) pj->cut |= PMS_FT_CUT_ORIGIN;\n", "",
     [BOUND_NEEDS], ()),
    ("an origin-param.json version ended at \\u0000 not marked", "header",
     "            if (p->origin.cut & PMS_FT_CUT_CV) out->cut |= PMS_FT_CUT_ORIGIN;\n", "",
     [BOUND_NEEDS], ()),
    ("pms_ft_jnul reads an escaped backslash before u0000 as a NUL", "header",
     "        p += p[1] == 'u' ? 5 : 1;", "        p += p[1] == 'u' ? 5 : 0;",
     ["spec c: lih-origin-escaped-backslash", "agree"], ()),
    ("pfs_version reported past 2^53", "header",
     "if (!v->pfs_short && v->pfs_version <= PMS_FT_EXACT_MAX) v->has |= PMS_FT_F_PFS_VERSION;",
     "v->has |= PMS_FT_F_PFS_VERSION;",
     ["spec c: pfs-version-2-53", "spec c: pfs-version-past-2-53", "agree"], ()),
    ("pfs_version left out from 2^53 - 1 on", "header",
     "v->pfs_version <= PMS_FT_EXACT_MAX)", "v->pfs_version < PMS_FT_EXACT_MAX)",
     ["spec c: pfs-version-exact-max", "agree"], ()),
    ("PMS_FT_MAGIC_PROVEN names a format filetypes.MAGIC_PROVEN does not", "header",
     "#define PMS_FT_MAGIC_PROVEN PMS_FT_FMT_FFPFSC", "#define PMS_FT_MAGIC_PROVEN (PMS_FT_FMT_FFPFSC | PMS_FT_FMT_FFPKG)",
     ["consts: PMS_FT_MAGIC_PROVEN == filetypes.MAGIC_PROVEN"], ()),
    # ---- .ffpfsc's one rule, measured on a real PS5: a PFS superblock (the magic at 8, any version) or
    #      PFSC at 0; .ffpfsc in PMS_FT_MAGIC_PROVEN as in the other two homes ----
    ("PMS_FT_MAGIC_PROVEN without .ffpfsc (the PC's and the page's sets name it)", "header",
     "#define PMS_FT_MAGIC_PROVEN PMS_FT_FMT_FFPFSC", "#define PMS_FT_MAGIC_PROVEN 0u",
     ["consts: PMS_FT_MAGIC_PROVEN == filetypes.MAGIC_PROVEN", "spec c: ffpfsc-magic-at-9", "spec c: ffpfsc-holds-ufs2",
      "probes: under the console's own PMS_FT_MAGIC_PROVEN"], ()),
    ("the .ffpfsc rule reads the PFS magic at 0, not 8", "header",
     "(n >= 16 && pms_ft_le64(b + 8) == PMS_FT_PFS_MAGIC)", "(n >= 16 && pms_ft_le64(b) == PMS_FT_PFS_MAGIC)",
     ["spec c: measured-ffpfsc-1", "spec c: measured-ffpfsc-2", "spec c: measured-ffpfsc-3", "probes: pms_ft_pfsc_ok",
      "probes: under the console's own PMS_FT_MAGIC_PROVEN"], ()),
    ("PFSC at 0 no longer accepted for .ffpfsc", "header",
     "return (n >= 4 && !memcmp(b, \"PFSC\", 4)) || (n >= 16", "return (n >= 16",
     ["spec c: pfsc", "spec c: ffpfsc-pfsc-at-0", "probes: pms_ft_pfsc_ok"], ()),
    ("the .ffpfsc rule requires PFS version 2", "header",
     "(n >= 16 && pms_ft_le64(b + 8) == PMS_FT_PFS_MAGIC)",
     "(n >= 16 && pms_ft_le64(b + 8) == PMS_FT_PFS_MAGIC && pms_ft_le64(b) == 2)",
     ["spec c: ffpfsc-pfs-version-1", "probes: pms_ft_pfsc_ok"], ()),
    ("the verdict's .ffpfsc check takes PFSC alone again (the upload's first-chunk check)", "header",
     "if (!strcmp(c->ext, \"ffpfsc\")) ok = pms_ft_pfsc_ok(c->pre, c->nhead);",
     "if (!strcmp(c->ext, \"ffpfsc\")) ok = c->nhead >= 4 && !memcmp(c->pre, \"PFSC\", 4);",
     ["spec c: measured-ffpfsc-1", "spec c: ffpfsc-pfs-version-1", "probes: under the console's own PMS_FT_MAGIC_PROVEN"],
     ()),
    ("pms_image_magic_ok reads 4 bytes of a .ffpfsc again (the USB lister's format)", "header",
     "ssize_t n = pread(fd, b, sizeof(b), 0);", "ssize_t n = pread(fd, b, 4, 0);",
     ["probes: pms_ft_pfsc_ok", "probes: pms_image_magic_ok"], ()),
    # ---- a drive's read error is no proof about the file ----
    ("an image that could not be read is judged by what was (its missing bytes taken for zeros)", "header",
     "int r = unread && pms_ft_is_mount_ext(c.ext) ? -1 : pms_ft_classify(&c, v);", "int r = pms_ft_classify(&c, v); (void)unread;",
     [UNREAD_CHECK], ()),
    ("no verdict only when not one byte could be read", "header",
     "int unread = (long long)c.npre < (c.size < PMS_FT_PREFIX ? c.size : PMS_FT_PREFIX);", "int unread = c.size > 0 && c.npre == 0;",
     [UNREAD_CHECK], ()),
    ("a file shorter than 0x10560 bytes never gets a verdict", "header",
     "int unread = (long long)c.npre < (c.size < PMS_FT_PREFIX ? c.size : PMS_FT_PREFIX);", "int unread = c.npre < PMS_FT_PREFIX;",
     [UNREAD_CHECK, "agree"], ()),
    ("a file of any name that could not be read gets no verdict", "header",
     "int r = unread && pms_ft_is_mount_ext(c.ext) ? -1 : pms_ft_classify(&c, v);", "int r = unread ? -1 : pms_ft_classify(&c, v);",
     [UNREAD_CHECK], ()),
]


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def wsl(script, timeout=900):
    return subprocess.run(["wsl", "-e", "bash", "-lc", script], capture_output=True, timeout=timeout)


def q(s):
    return "'" + s.replace("'", "'\\''") + "'"


def dec(b):
    return (b or b"").decode("utf-8", "replace")


# --------------------------------------------------------------------------------------------- #
# json_str_after, lifted out of the consoles by text                                             #
# --------------------------------------------------------------------------------------------- #
def lift(text, sig):
    """The definition (not a prototype) whose first line starts with `sig`, braces matched over C
    tokens (comments, strings and character literals skipped). None when it is not there."""
    start = 0
    while True:
        i = text.find(sig, start)
        if i < 0:
            return None
        j = i + len(sig)
        while j < len(text) and text[j] not in ";{":
            j += 1
        if j >= len(text):
            return None
        if text[j] == ";":
            start = j
            continue
        depth, k = 0, j
        while k < len(text):
            if text.startswith("/*", k):
                k = text.index("*/", k) + 2
                continue
            if text.startswith("//", k):
                k = text.index("\n", k)
                continue
            ch = text[k]
            if ch in "\"'":
                k += 1
                while text[k] != ch:
                    k += 2 if text[k] == "\\" else 1
                k += 1
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[i:k + 1]
            k += 1
        return None


SIG_LIM = "static const char *json_str_after_lim(const char *p, const char *end, const char *key,"
SIG_STR = "static const char *json_str_after(const char *p, const char *key, char *out, size_t outsz)"


def host_text(path):
    text = io.open(path, encoding="utf-8", errors="surrogateescape").read()
    a, b = lift(text, SIG_LIM), lift(text, SIG_STR)
    if not a or not b:
        return None
    return "#include <stdio.h>\n#include <string.h>\n\n" + a + "\n\n" + b + "\n"


# --------------------------------------------------------------------------------------------- #
# Inputs                                                                                          #
# --------------------------------------------------------------------------------------------- #
class Item(object):
    """One input: a name, a size, its bytes (runs over zeros, or a real file), siblings, opts."""

    def __init__(self, iid, name, size, runs=None, data=None, siblings=(), opts=None, group="", case=None):
        self.id, self.name, self.size = iid, name, int(size)
        self.runs = sorted((int(o), bytes.fromhex(h) if isinstance(h, str) else bytes(h))
                           for o, h in (runs or []))
        self.data = data
        self.siblings = list(siblings or [])
        self.opts = dict(opts or {})
        self.group = group
        self.case = case
        self.path = None
        self.read_end = None            # the harness fails every read past this offset (unread_items)

    def read(self, off, n):
        if self.data is not None:
            if off < 0 or n <= 0:
                return b""
            return bytes(self.data[off:off + n])
        if off < 0 or n <= 0 or off >= self.size:
            return b""
        n = min(n, self.size - off)
        buf = bytearray(n)
        for ro, rb in self.runs:
            a, b = max(off, ro), min(off + n, ro + len(rb))
            if a < b:
                buf[a - off:b - off] = rb[a - ro:b - ro]
        return bytes(buf)

    def proven_bits(self):
        """The case's own magic_proven as PMS_FT_FMT_* bits - or "-" when it names none: the harness
        then uses the header's PMS_FT_MAGIC_PROVEN, as a console does (g_image_proven) and as the PC
        uses its MAGIC_PROVEN."""
        if "magic_proven" not in self.opts or self.opts.get("magic_proven") is None:
            return "-"
        bits = 0
        for e in self.opts.get("magic_proven") or ():
            e = str(e).lower()
            bits |= FMT_BITS.get(e if e.startswith(".") else "." + e, 0)
        return bits

    def line(self):
        name = self.name.encode("utf-8").hex()
        sibs = ",".join(s.encode("utf-8").hex() for s in self.siblings)
        common = [str(self.proven_bits()), "1" if self.opts.get("lih_installable") else "0", sibs]
        if self.path:
            return "\t".join(["P", self.id, name, wsl_path(self.path)] + common)
        runs = ",".join("%d:%s" % (o, b.hex()) for o, b in self.runs)
        return "\t".join(["R", self.id, name, str(self.size)] + common + [runs]
                         + ([] if self.read_end is None else [str(self.read_end)]))

    def py(self):
        return filetypes.classify(self.name, self.size, self.read, self.siblings, **self.opts)


def spec_items(doc):
    out = []
    for c in doc["cases"]:
        if "folder" in c:
            continue
        out.append(Item(c["id"], c["name"], c["size"], runs=c.get("runs"), siblings=c.get("siblings"),
                        opts=c.get("opts"), group="spec", case=c))
    return out


def renamed_items(spec):
    """Every spec file under other names: the mount-image check meets every kind of bytes, and the
    cheat and .bin paths meet them too."""
    out = []
    for i, it in enumerate(spec):
        for ext, opts in ((".ffpkg" if i % 2 else ".exfat", None), (".txt", None), (".bin", None),
                          (".json", None)):
            out.append(Item("%s~%s" % (it.id, ext[1:]), "Renamed_%d%s" % (i, ext), it.size,
                            runs=[[o, b] for o, b in it.runs], opts=opts, group="renamed"))
        if i % 5 == 0:
            out.append(Item("%s~proven" % it.id, "Renamed_%d.ffpfsc" % i, it.size,
                            runs=[[o, b] for o, b in it.runs], opts={"magic_proven": [".ffpfsc"]},
                            group="renamed"))
    return out


def pj_variants():
    """param.json shapes, each inside a PS5 package from the shared builder."""
    cid = PB.content_id("PPSA90101", "PMSJSON")
    base = {"contentId": cid, "contentVersion": "01.000.000", "titleId": "PPSA90101",
            "requiredSystemSoftwareVersion": "0x1240000000000000"}

    def js(d):
        return json.dumps(d, ensure_ascii=False).encode("utf-8")

    def lp(d):
        return dict(base, localizedParameters=d)

    v = {
        "pj_default_fr": js(lp({"defaultLanguage": "fr-FR", "en-US": {"titleName": "English"},
                                "fr-FR": {"titleName": "Francais"}})),
        "pj_no_default": js(lp({"de-DE": {"titleName": "Deutsch"}, "en-US": {"titleName": "English"}})),
        "pj_first_language": js(lp({"ja-JP": {"titleName": "Nihongo"}, "ko-KR": {"titleName": "Hangugeo"}})),
        "pj_default_without_title": js(lp({"defaultLanguage": "de-DE", "de-DE": {"x": 1},
                                           "en-US": {"titleName": "English"}})),
        "pj_unicode_title": js(lp({"defaultLanguage": "en-US",
                                   "en-US": {"titleName": "Élan 世界 \U0001f600 　 end"}})),
        "pj_spaced_title": js(lp({"en-US": {"titleName": "  Spaced \n\n Title  "}})),
        "pj_quoted_title": js(lp({"en-US": {"titleName": "A \"quoted\" \\ B"}})),
        "pj_master_only": js({"contentId": cid, "masterVersion": "02.00", "titleId": "PPSA90101"}),
        "pj_version_int": js(dict(base, contentVersion=7)),
        "pj_titleid_int": js(dict(base, titleId=12345)),
        "pj_titleid_lower": js(dict(base, titleId="ppsa90102")),
        "pj_fw_int": js(dict(base, requiredSystemSoftwareVersion=0x1260000000000000)),
        "pj_fw_decimal": js(dict(base, requiredSystemSoftwareVersion=str(0x0950000000000000))),
        "pj_fw_underscores": js(dict(base, requiredSystemSoftwareVersion="0x12_40_0000_0000_0000")),
        "pj_fw_negative": js(dict(base, requiredSystemSoftwareVersion="-5")),
        "pj_fw_garbage": js(dict(base, requiredSystemSoftwareVersion="twelve")),
        "pj_fw_float": js(dict(base, requiredSystemSoftwareVersion=1.5)),
        "pj_fw_zero": js(dict(base, requiredSystemSoftwareVersion="0x0")),
        "pj_fw_huge": js(dict(base, requiredSystemSoftwareVersion="0x1" + "0" * 30)),
        "pj_nested_titleid_first": b'{"x":{"titleId":"PPSA90199"},"titleId":"PPSA90104","contentId":"' +
                                   cid.encode() + b'"}',
        "pj_dup_titleid": b'{"titleId":"PPSA90102","contentId":"' + cid.encode() + b'","titleId":"PPSA90103"}',
        "pj_dup_language": b'{"titleId":"PPSA90101","localizedParameters":{"en-US":{"titleName":"First"},'
                           b'"en-US":{"titleName":"Second"}}}',
        "pj_dup_language_order": b'{"titleId":"PPSA90101","localizedParameters":{"aa-AA":{"x":1},'
                                 b'"bb-BB":{"titleName":"Bee"},"aa-AA":{"titleName":"Ay"}}}',
        "pj_invalid_with_lp": js(lp({"defaultLanguage": "fr-FR", "en-US": {"titleName": "English"},
                                     "fr-FR": {"titleName": "Francais"}})) + b",",
        "pj_key_as_value": b'{"note":"titleId","titleId":"PPSA90105"}',
        "pj_key_as_value_invalid": b'{"note":"titleId" "titleId":"PPSA90106"',
        "pj_nan": b'{"titleId":"PPSA90107","x":NaN,"y":-Infinity,"z":[1e5,-0.5e-3,0]}',
        "pj_control_char": b'{"titleId":"PPSA90108","titleName":"Bad\x01Char"}',
        "pj_bad_escape": b'{"titleId":"PPSA90109","titleName":"Bad\\qEscape"}',
        "pj_array": b"[1, 2, 3]",
        "pj_empty_object": b"{}",
        "pj_bom_nuls": b"\xef\xbb\xbf" + b"\x00".join(js(lp({"en-US": {"titleName": "Nul Spread"}})).split(b",")),
        "pj_two_boms": b"\xef\xbb\xbf\xef\xbb\xbf" + js(base),
        "pj_invalid_utf8": js(lp({"en-US": {"titleName": "Plain"}})).replace(b"Plain", b"Pl\xffain"),
        "pj_deep_valid": b'{"x":' + b"[" * 300 + b"]" * 300 + b',"titleId":"PPSA90110"}',
        "pj_too_deep": b'{"x":' + b"[" * 600 + b"]" * 600 + b',"titleId":"PPSA90111"}',
        "pj_trailing_comma": b'{"titleId":"PPSA90112",}',
        "pj_leading_zero": b'{"titleId":"PPSA90113","n":01}',
        "pj_long_title": js(lp({"en-US": {"titleName": "T" * 300}})),
        "pj_title_not_string": js(lp({"en-US": {"titleName": 5}, "fr-FR": {"titleName": "Francais"}})),
        "pj_lp_not_object": js(dict(base, localizedParameters=["x"], titleName="Top Level")),
        "pj_origin_in_fih": js(dict(base, originContentVersion="01.000.000")),
    }
    # Every value is read whole: firmware texts of any length - Python's int() takes
    # a hex text of any length and a decimal one of at most 4300 digits, underscores aside - and a
    # JSON integer of more than 4300 digits makes the whole document no JSON to Python.
    raw = b'{"titleId":"PPSA90101","contentId":"' + cid.encode() + b'","requiredSystemSoftwareVersion":'
    lang = b'"localizedParameters":{"en-US":{"titleName":"English"},"defaultLanguage":"fr-FR",' \
           b'"fr-FR":{"titleName":"Francais"}}'
    v.update({
        "pj_fw_0x_underscore": js(dict(base, requiredSystemSoftwareVersion="0x_1240000000000000")),
        "pj_fw_hex_long_zeros": js(dict(base, requiredSystemSoftwareVersion="0x" + "0" * 78 + "1240000000000000")),
        "pj_fw_hex_long_lead": js(dict(base, requiredSystemSoftwareVersion="0x" + "1" * 84 + "1240000000000000")),
        "pj_fw_hex_5000": js(dict(base, requiredSystemSoftwareVersion="0x" + "1" * 5000)),
        "pj_fw_spaced_400": js(dict(base, requiredSystemSoftwareVersion=" " * 400 + "0x1240000000000000")),
        "pj_fw_int_96": raw + (b"1234567890" * 10)[:96] + b"}",
        "pj_fw_int_100": raw + b"1234567890" * 10 + b"}",
        "pj_fw_int_4300": raw + b"7" * 4300 + b"}",
        "pj_fw_int_4301": raw + b"7" * 4301 + b"}",
        "pj_fw_dec_text_4300": js(dict(base, requiredSystemSoftwareVersion="7" * 4300)),
        "pj_fw_dec_text_4301": js(dict(base, requiredSystemSoftwareVersion="7" * 4301)),
        "pj_fw_dec_text_zeros_4301": js(dict(base, requiredSystemSoftwareVersion="0" * 4300 + "1")),
        "pj_fw_dec_text_us_4300": js(dict(base, requiredSystemSoftwareVersion="7_" * 4299 + "7")),
        "pj_fw_dec_text_us_4301": js(dict(base, requiredSystemSoftwareVersion="7_" * 4300 + "7")),
        "pj_bigint_4300": b'{"titleId":"PPSA90101","x":' + b"7" * 4300 + b"," + lang + b"}",
        "pj_bigint_4301": b'{"titleId":"PPSA90101","x":' + b"7" * 4301 + b"," + lang + b"}",
        # the sign is not a digit: Python takes a negative 4300-digit integer (4301 characters)
        "pj_bigint_neg_4300": b'{"titleId":"PPSA90101","x":-' + b"7" * 4300 + b"," + lang + b"}",
        "pj_bigint_neg_4301": b'{"titleId":"PPSA90101","x":-' + b"7" * 4301 + b"," + lang + b"}",
        "pj_bigint_float_4301": b'{"titleId":"PPSA90101","x":' + b"7" * 4301 + b".5," + lang + b"}",
        "pj_tid_spaced_400": js(dict(base, titleId=" " * 400 + "PPSA90121")),
        "pj_title_spaced_400": js(lp({"en-US": {"titleName": " " * 400 + "X"}, "fr-FR": {"titleName": "Second"}})),
        "pj_default_language_long": js(lp({"defaultLanguage": "q" * 70, "q" * 70: {"titleName": "Long Lang"},
                                           "en-US": {"titleName": "English"}})),
        "pj_regex_tid_spaced": b'{"titleId":"' + b" " * 400 + b'PPSA90122","titleName":"Field By Field",',
        "pj_regex_fw_long": b'{"titleId":"PPSA90123","requiredSystemSoftwareVersion":"0x' + b"0" * 78 +
                            b'1240000000000000",',
    })
    return v


def builder_items(tmp):
    """The shared package builder's files, written out for real (pkg_meta.parse_pkg reads them too)."""
    out = []
    d = os.path.join(tmp, "builder")
    os.makedirs(d, exist_ok=True)

    def add(iid, name, data, group, parse=False):
        p = os.path.join(d, iid + os.path.splitext(name)[1])
        with open(p, "wb") as f:
            f.write(bytes(data))
        it = Item(iid, name, len(data), data=bytes(data), group=group)
        it.path = p
        it.parse = parse
        out.append(it)

    for nm, b in sorted(PB.standard().items()):
        add("std_" + nm.replace(".", "_"), nm, b, "builder", parse=True)
    for nm, b in sorted(PB.malformed().items()):
        add("mal_" + nm, nm + ".pkg", b, "builder")
    for nm, pj in sorted(pj_variants().items()):
        add(nm, "Synthetic_%s.pkg" % nm, PB.fih(title_id="PPSA90101", pjson=pj), "json", parse=True)
    sfo_cases = {
        "sfo_title_int": [("TITLE", 0), ("TITLE_00", "Alternate Title"), ("TITLE_ID", "CUSA90201")],
        "sfo_title_empty": [("TITLE", ""), ("TITLE_00", "Alternate Title"), ("TITLE_ID", "CUSA90202")],
        "sfo_appver_empty": [("APP_VER", ""), ("VERSION", "02.50"), ("TITLE", "V"), ("TITLE_ID", "CUSA90203")],
        "sfo_category_upper": [("CATEGORY", "GP"), ("TITLE", "Upper"), ("TITLE_ID", "CUSA90204")],
        "sfo_category_ac": [("CATEGORY", "ac"), ("TITLE", "Addon"), ("TITLE_ID", "CUSA90205")],
        "sfo_category_int": [("CATEGORY", 7), ("TITLE", "Number"), ("TITLE_ID", "CUSA90206")],
        "sfo_titleid_int": [("TITLE_ID", 305419896), ("TITLE", "Numbered")],
        "sfo_no_titleid": [("TITLE", "No Id"), ("CONTENT_ID", "UP9000-CUSA90207_00-NOID000000000000")],
        "sfo_no_contentid": [("TITLE", "No Cid"), ("TITLE_ID", "cusa90208")],
        "sfo_spaced_cid": [("CONTENT_ID", "  UP9000-CUSA90209_00-SPACED0000000000  "), ("TITLE", "S")],
        "sfo_unicode_title": [("TITLE", "Ünïcödé ゲーム"), ("TITLE_ID", "CUSA90210")],
        "sfo_control_title": [("TITLE", "Tab\tNew\nLine\x01Ctl  end"), ("TITLE_ID", "CUSA90211")],
        "sfo_duplicate_title": [("TITLE", "First"), ("TITLE", "Second"), ("TITLE_ID", "CUSA90212")],
        "sfo_ppsa_cnt": [("TITLE", "PS5 in a CNT"), ("TITLE_ID", "PPSA90213"), ("CATEGORY", "gd")],
        "sfo_no_keys": [],
    }
    for nm, pairs in sorted(sfo_cases.items()):
        add(nm, "Synthetic_%s.pkg" % nm,
            PB.cnt(title_id="CUSA90200", sfo_bytes=PB.sfo(pairs), cid=PB.content_id("CUSA90200", "PMSSFO")),
            "sfo", parse=True)
    add("sfo_cut_record", "Synthetic_cut.pkg",
        PB.cnt(title_id="CUSA90214", sfo_bytes=PB.sfo([("TITLE", "Cut")])[:0x1C]), "sfo")
    add("sfo_bad_key_offsets", "Synthetic_badkeys.pkg",
        PB.cnt(title_id="CUSA90215", sfo_bytes=b"\0PSF" + struct.pack("<IIII", 0x101, 0xFFFF00, 0x40, 2)
               + b"\0" * 64), "sfo")
    # PS5 updates: the origin version from param.json, else from origin-param.json (0x2100)
    add("lih_origin_from_entry", "Synthetic_PS5_Patch.pkg",
        PB.lih(title_id="PPSA90301", origin_version=None, origin_pjson=True), "json", parse=True)
    add("lih_origin_in_pj", "Synthetic_PS5_Patch_b.pkg",
        PB.lih(title_id="PPSA90302", origin_version="01.050.000", origin_pjson=True), "json", parse=True)
    add("lih_no_origin", "Synthetic_PS5_Patch_c.pkg",
        PB.lih(title_id="PPSA90303", origin_version=None, origin_pjson=None), "json", parse=True)
    # no param.json row at all (its id renamed), origin-param.json still there: the origin is read
    lp = PB.lih(title_id="PPSA90307", origin_version=None, origin_pjson=True)
    add("lih_origin_no_param", "Synthetic_PS5_Patch_d.pkg",
        PB.with_bytes(lp, PB._table_row(lp, 0x2000), struct.pack(">I", 0x2F00)), "json", parse=True)
    add("fih_retail_app", "Synthetic_Media.pkg",
        PB.fih(title_id="MOUU90304", content_type=0x26, content_flags=0x46020000, fake=False), "json",
        parse=True)
    add("fih_dlc_1b", "Synthetic_Pack.pkg", PB.fih(title_id="PPSA90305", content_type=0x1B), "json", parse=True)
    add("fih_dlc_1c", "Synthetic_Pack_b.pkg", PB.fih(title_id="PPSA90306", content_type=0x1C), "json", parse=True)
    return out


def bound_items(tmp):
    """Where the console reads less or differently on purpose - every entry of the header's list:
    a param.json row past 4096 table rows, a key past 64 KiB, JSON past 512 levels; facts longer
    than their fields; json_str_after's escapes; a NUL in an ISO volume id; a float version; case
    and digits outside ASCII; an escaped JSON key. check_bounds pins each one (BOUND_PINS)."""
    out = []
    d = os.path.join(tmp, "bounds")
    os.makedirs(d, exist_ok=True)

    def add(iid, name, data=None, size=None, runs=None, siblings=()):
        if data is None:
            out.append(Item(iid, name, size, runs=runs, siblings=siblings, group="bounds"))
            return
        data = bytes(data)
        p = os.path.join(d, iid + ".bin")
        with open(p, "wb") as f:
            f.write(data)
        it = Item(iid, name, len(data), data=data, siblings=siblings, group="bounds")
        it.path = p
        out.append(it)

    def js(obj):
        return json.dumps(obj, ensure_ascii=False).encode("utf-8")

    def sfo_pkg(tid, pairs):
        return PB.cnt(title_id=tid, sfo_bytes=PB.sfo(pairs), cid=PB.content_id(tid, "PMSBOUND"))

    # ---- reads ----
    many = PB.fih(title_id="PPSA90401", extra_entries=[(0x3000 + (i % 0x500), b"x") for i in range(4200)])
    pad = b'{"contentId":"' + PB.content_id("PPSA90402", "PMSBIG").encode() + b'","pad":"' + \
        b"p" * (70 * 1024) + b'","titleId":"PPSA90499"}'
    big = PB.fih(title_id="PPSA90402", pjson=pad)
    deep = PB.fih(title_id="PPSA90601", pjson=b'{"x":' + b"[" * 600 + b'{"titleId":"PPSA90698"}' + b"]" * 600 +
                  b',"titleId":"PPSA90602"}')
    for iid, data in (("bound_table_rows", many), ("bound_param_64k", big), ("bound_json_depth", deep)):
        add(iid, iid + ".pkg", data)
    # ---- lengths: each value read whole, kept to its field ----
    add("bound_tid_sfo", "Bound_tid_sfo.pkg", sfo_pkg("CUSA90411", [("TITLE_ID", "CUSA90411" + "X" * 90),
                                                                     ("TITLE", "Long id")]))
    add("bound_tid_pj", "Bound_tid_pj.pkg", PB.fih(title_id="PPSA90412", pjson=js({"titleId": "PPSA90412" + "9" * 80})))
    add("bound_cid_sfo", "Bound_cid_sfo.pkg",                  # its title id past the 383 bytes s keeps
        sfo_pkg("CUSA90413", [("CONTENT_ID", "Y" * 400 + "-CUSA90414_00-LATE0000000000000"), ("TITLE", "Late")]))
    add("bound_cid_pj", "Bound_cid_pj.pkg",
        PB.fih(title_id="PPSA90415", pjson=js({"contentId": "X" * 150 + "-PPSA90416_00-LATE0000000000000"})))
    add("bound_cid_regex", "Bound_cid_regex.pkg",
        PB.fih(title_id="PPSA90417", pjson=b'{"contentId":"' + b"X" * 150 + b'-PPSA90418_00-LATE0000000000000",'))
    add("bound_title_sfo", "Bound_title_sfo.pkg", sfo_pkg("CUSA90419", [("TITLE", "Word " * 120),
                                                                         ("TITLE_ID", "CUSA90419")]))
    add("bound_title_pj", "Bound_title_pj.pkg",
        PB.fih(title_id="PPSA90420", pjson=js({"titleId": "PPSA90420", "localizedParameters": {
            "en-US": {"titleName": "T" * 200 + "é" * 100}}})))
    add("bound_ver_sfo", "Bound_ver_sfo.pkg", sfo_pkg("CUSA90421", [("APP_VER", "1." + "0" * 200),
                                                                     ("TITLE_ID", "CUSA90421")]))
    add("bound_ver_pj", "Bound_ver_pj.pkg",
        PB.fih(title_id="PPSA90422", pjson=js({"titleId": "PPSA90422", "contentVersion": "01." + "0" * 200})))
    add("bound_origin_lih", "Bound_origin_lih.pkg",
        PB.lih(title_id="PPSA90423", origin_version="01." + "0" * 200, origin_pjson=None))
    add("bound_cat_sfo", "Bound_cat_sfo.pkg", sfo_pkg("CUSA90424", [("CATEGORY", "ac" + "z" * 80),
                                                                     ("TITLE_ID", "CUSA90424")]))
    add("bound_group_split_300", "B" * 300 + "_1.pkg", size=0x1000, runs=[], siblings=["B" * 300 + "_sc.pkg"])
    add("bound_group_split_700", "C" * 700 + "_2.pkg", size=0x1000, runs=[], siblings=["C" * 700 + "_sc.pkg"])
    add("bound_group_archive_300", "A" * 300 + ".ffpkg", size=0x20000, runs=[[0, "504b0304"]],
        siblings=["A" * 300 + ".z01"])
    # ---- json_str_after's escapes ----
    for iid, title in (("cr", b"A\\rB"), ("tab", b"A\\tB"), ("b", b"A\\bB"), ("f", b"A\\fB"),
                       ("nul", b"A\\u0000B"), ("pair", b"A\\ud83d\\ude00B")):
        add("bound_esc_title_" + iid, "Bound_esc_%s.pkg" % iid,
            PB.fih(title_id="PPSA90425", pjson=b'{"titleId":"PPSA90425","localizedParameters":{"en-US":'
                                               b'{"titleName":"' + title + b'"}}}'))
    add("bound_esc_tid_cr", "Bound_esc_tid_cr.pkg", PB.fih(title_id="PPSA90426", pjson=b'{"titleId":"PPSA\\r90426"}'))
    add("bound_esc_tid_nl", "Bound_esc_tid_nl.pkg", PB.fih(title_id="PPSA90427", pjson=b'{"titleId":"PPSA\\n90427"}'))
    # ...and the needs sentence over them: an add-on whose titleId \u0000 ends (after the id, before
    # it - the content id's id taken instead - and in a param.json read field by field), an update
    # whose version \u0000 ends (in param.json, alone, in its origin-param.json), \t and \n in a
    # version (the text \\u0000, an escaped backslash, is no NUL: the spec's lih-origin-escaped-backslash)
    def addon(tid, pj):
        return PB.fih(title_id=tid, content_type=0x21, content_flags=0x02000000, pjson=pj)

    def cid_of(tid):
        return PB.content_id(tid, "PMSNUL").encode()

    add("bound_nul_tid_after", "Bound_nul_tid_after.pkg",
        addon("PPSA90608", b'{"titleId":"PPSA90608\\u0000junk","contentId":"' + cid_of("PPSA90608") + b'"}'))
    add("bound_nul_tid_before", "Bound_nul_tid_before.pkg",
        addon("PPSA90609", b'{"titleId":"\\u0000PPSA90609","contentId":"' + cid_of("PPSA90609") + b'"}'))
    add("bound_nul_tid_regex", "Bound_nul_tid_regex.pkg",
        addon("PPSA90610", b'{"titleId":"PPSA90610\\u0000x","contentId":"' + cid_of("PPSA90610") + b'",'))
    lih_pj = b'{"titleId":"%s","contentId":"%s","contentVersion":"01.000.001","originContentVersion":"%s"}'
    for iid, tid, ver, opj in (
            ("bound_nul_origin", "PPSA90611", b"01.000.000\\u0000 x", None),
            # nothing left of it on a console, which reads the origin-param.json's instead: the
            # PC's (a NUL) is a value, so the version is still left out
            ("bound_nul_origin_alone", "PPSA90612", b"\\u0000",
             b'{"titleId":"PPSA90612","contentVersion":"01.000.000"}'),
            ("bound_esc_origin_tab", "PPSA90613", b"01.000\\t000", None),
            ("bound_esc_origin_nl", "PPSA90614", b"01.000\\n000", None)):
        add(iid, "Bound_%s.pkg" % iid[6:], PB.lih(title_id=tid, origin_pjson=opj,
                                                  pjson=lih_pj % (tid.encode(), cid_of(tid), ver)))
    add("bound_nul_origin_param", "Bound_nul_origin_param.pkg",
        PB.lih(title_id="PPSA90615", origin_version=None,
               origin_pjson=b'{"titleId":"PPSA90615","contentVersion":"01.000.000\\u0000x"}'))
    # ---- a NUL in an ISO volume id; a float version; case and digits; an escaped key ----
    add("bound_iso_nul_volume", "Disc.ffpkg", size=0x20000, runs=[[0x8001, b"CD001".hex()]])
    add("bound_num_version", "Bound_float.pkg",
        PB.fih(title_id="PPSA90428", pjson=b'{"titleId":"PPSA90428","contentVersion":1.5}'))
    add("bound_case_sfo_tid", "Bound_case.pkg", sfo_pkg("CUSA90429", [("TITLE_ID", "cusa90429ß"),
                                                                       ("TITLE", "Sharp")]))
    cheat = '{"mods":[],"id":"CUSA9043０"}'.encode("utf-8")     # a full-width last digit
    add("bound_digit_cheat_tid", "digit.json", size=len(cheat), runs=[[0, cheat]])
    add("bound_key_escaped", "Bound_key.pkg", PB.fih(title_id="PPSA90431", pjson=b'{"title\\u0049d":"PPSA90432"}'))
    return out


class Cut(object):
    """A pin: the PC's value kept to n bytes, cut at a character boundary (pms_ft_cpy)."""

    def __init__(self, n):
        self.n = n


ABSENT = object()       # a pin: the fact is not in the console's verdict
PC_OWN = object()       # a pin of "needs": the PC's own sentence, not one made of the console's facts


def cut_utf8(s, n):
    b = s.encode("utf-8")
    if len(b) <= n:
        return s
    k = n
    while k and (b[k] & 0xC0) == 0x80:
        k -= 1
    return b[:k].decode("utf-8")


# Every entry of the header's "WHERE THE PC READS MORE OR DIFFERENTLY" (the reads are pinned in
# check_bounds by the probe): the console's verdict is the PC's with these keys as given - every
# other key equal - and the PC's own answer differs (the pin pins something).
BOUND_PINS = [
    ("bounds: a title id fact is kept to 63 bytes",
     [("bound_tid_sfo", {"facts.title_id": Cut(63)}), ("bound_tid_pj", {"facts.title_id": Cut(63)})]),
    ("bounds: a content id fact is kept to 111 bytes, its title id found in the whole id",
     [("bound_cid_sfo", {"facts.content_id": Cut(111)}), ("bound_cid_pj", {"facts.content_id": Cut(111)}),
      ("bound_cid_regex", {"facts.content_id": Cut(111)})]),
    ("bounds: a title fact is kept to 383 bytes",
     [("bound_title_sfo", {"facts.title": Cut(383)}), ("bound_title_pj", {"facts.title": Cut(383)})]),
    ("bounds: a version fact is kept to 159 bytes",
     [("bound_ver_sfo", {"facts.version": Cut(159)}), ("bound_ver_pj", {"facts.version": Cut(159)}),
      ("bound_origin_lih", {"facts.origin_version": Cut(159)})]),
    ("bounds: a category fact is kept to 47 bytes", [("bound_cat_sfo", {"facts.category": Cut(47)})]),
    ("bounds: a group fact is kept to 255 bytes, the name read whole",
     [("bound_group_split_300", {"facts.group": Cut(255)}), ("bound_group_split_700", {"facts.group": Cut(255)}),
      ("bound_group_archive_300", {"facts.group": Cut(255)})]),
    ("bounds: json_str_after's escapes (\\r \\n \\t a space, \\b \\f letters, \\u0000 ends, a pair undecodable)",
     [("bound_esc_title_cr", {"facts.title": "A B"}), ("bound_esc_title_tab", {"facts.title": "A B"}),
      ("bound_esc_title_b", {"facts.title": "AbB"}), ("bound_esc_title_f", {"facts.title": "AfB"}),
      ("bound_esc_title_nul", {"facts.title": "A"}), ("bound_esc_title_pair", {"facts.title": "AB"}),
      ("bound_esc_tid_cr", {"facts.title_id": "PPSA 90426"}),
      ("bound_esc_tid_nl", {"facts.title_id": "PPSA 90427"})]),
    (BOUND_NEEDS + " (a titleId or a version \\u0000 ended names no base game and no version; \\t \\n "
     "leave a version out)",
     [("bound_nul_tid_after", {"facts.title_id": "PPSA90608", "needs": PC_OWN}),
      ("bound_nul_tid_before", {"facts.title_id": "PPSA90609", "needs": PC_OWN}),
      ("bound_nul_tid_regex", {"facts.title_id": "PPSA90610", "needs": PC_OWN}),
      ("bound_nul_origin", {"facts.origin_version": "01.000.000", "needs": PC_OWN}),
      ("bound_nul_origin_alone", {"facts.origin_version": "01.000.000", "needs": PC_OWN}),
      ("bound_nul_origin_param", {"facts.origin_version": "01.000.000", "needs": PC_OWN}),
      ("bound_esc_origin_tab", {"facts.origin_version": "01.000 000", "needs": PC_OWN}),
      ("bound_esc_origin_nl", {"facts.origin_version": "01.000 000", "needs": PC_OWN})]),
    ("bounds: an ISO volume id's NUL bytes end the volume fact", [("bound_iso_nul_volume", {"facts.volume": ABSENT})]),
    ("bounds: a JSON float where a version belongs reads as nothing", [("bound_num_version", {"facts.version": ""})]),
    ("bounds: ASCII case and digits in ids",
     [("bound_case_sfo_tid", {"facts.title_id": "CUSA90429ß"}),
      ("bound_digit_cheat_tid", {"platform": "both", "facts.title_id": ABSENT})]),
    ("bounds: a JSON key is compared as written", [("bound_key_escaped", {"facts.title_id": "PPSA90431"})]),
]


def cheat_items():
    """Cheat files at the edges of the 4096-byte and 4096-character windows and the stages before
    the text sniff (a set member, a sidecar, an encrypted trainer, a NUL)."""
    good = b'{\n  "name": "Synthetic",\n  "id": "CUSA90501",\n  "version": "01.00",\n  "process": "eboot.bin",\n' \
           b'  "mods": []\n}\n'
    out = []

    def add(iid, name, data, siblings=(), size=None):
        data = bytes(data)
        size = len(data) if size is None else size
        out.append(Item(iid, name, size, runs=[[0, data]] if data else [], siblings=siblings, group="cheats"))

    add("cheat_plain", "plain.json", good)
    add("cheat_sdimg", "sdimg_SYNTH01", good)
    add("cheat_bin_beside_sdimg", "SYNTH02.bin", good, siblings=["sdimg_SYNTH02"])
    add("cheat_bin_track", "Game (Track 1).bin", good, siblings=["Game.cue"])
    add("cheat_bin_not_track", "Gameplay.bin", good, siblings=["Game.cue"])
    add("cheat_sidecar", "cheat.sha256", good)
    add("cheat_sidecar_name", "SHA256SUMS", good)
    add("cheat_mc4", "CUSA90501_01.00.mc4", good)
    add("cheat_nul_inside", "nul.json", good[:40] + b"\x00" + good[41:])
    add("cheat_nul_padded", "padded.json", good, size=8192)
    add("cheat_tid_in_name", "PPSA90502_01.00.json", b'{"name":"x","process":"eboot.bin","mods":[]}')
    add("cheat_no_tid", "notid.json", b'{"name":"x","process":"eboot.bin","mods":[]}')
    add("cheat_nbsp", "nbsp.json", '{"mods":[],"id" :　"CUSA90503"}'.encode("utf-8"))
    add("cheat_version_33", "v33.json", b'{"mods":[],"version":"' + b"v" * 33 + b'","version":"short"}')
    add("cheat_version_32", "v32.json", b'{"mods":[],"version":"' + b"v" * 32 + b'"}')
    add("cheat_version_empty", "vempty.json", b'{"mods":[],"version":"","id":"CUSA90504"}')
    cjk = "あ" * 1500
    add("cheat_tid_after_cjk", "cjk.json", ('{"mods":[],"name":"%s","id":"CUSA90505"}' % cjk).encode("utf-8"))
    add("cheat_tid_past_4096_chars", "cjk_late.json",
        ('{"mods":[],"name":"%s","id":"CUSA90506"}' % ("あ" * 4100)).encode("utf-8"))
    add("cheat_tid_straddles", "edge.json",
        ('{"mods":[],"pad":"%s","id":"CUSA90507"}' % ("x" * (4096 - 30))).encode("utf-8"))
    add("cheat_bad_utf8_before_tid", "bad.json", b'{"mods":[],"n":"\xff\xfe\xe3\x81","id":"CUSA90508"}')
    add("cheat_big_file", "big.json", good + b" " * (1500 * 1024))
    add("cheat_big_tid_late", "big_late.json",
        b'{"mods":[],"pad":"' + b"y" * 5000 + b'","id":"CUSA90509"}' + b" " * (1100 * 1024))
    add("cheat_array", "array.json", b'[{"mods":[]}]')
    add("cheat_ff_byte", "ff.json", b'{"mods":[],"x":"\xff"}')
    add("cheat_bin_ctl", "ctl.bin", b'{"mods":[],"x":"\x01"}')
    add("cheat_ustar_257", "tarlike.json", b'{"mods":[],"p":"' + b"z" * 240 + b'ustar"}')
    add("cheat_efi_200", "efi.json", b'{"mods":[],"p":"' + b"z" * 494 + b'EFI PART"}')
    # the white space the rule takes: only " \t\r\n" before the "{", and \s - a
    # vertical tab and a form feed included - between a key and its colon
    add("cheat_form_feed_first", "ff_first.json", b'\x0c{"mods":[],"id":"CUSA90510"}')
    add("cheat_vt_before_colon", "vt_colon.json", b'{"mods"\x0b:[],"id":"CUSA90511"}')
    add("cheat_ff_before_colon", "ff_colon.json", b'{"name"\x0c:"x","process"\x0b:"eboot.bin"}')
    return out


def edge_items():
    """Edges no other group reaches: an ELF whose EI_DATA says big-endian, CNT and
    FIH fields whose sum wraps 64 bits, and file names longer than any buffer the reader once had."""
    out = []

    def add(iid, name, data=None, size=None, runs=None, siblings=()):
        if data is not None:
            data = bytes(data)
            runs, size = PB.to_runs(data), len(data)
        out.append(Item(iid, name, size, runs=runs, siblings=siblings, group="edges"))

    elf = bytearray(b"\x7fELF" + bytes([2, 2, 1]) + b"\0" * 9) + struct.pack("<HHI", 2, 0x3E, 1)
    add("edge_elf_big_endian_x86_64", "payload.elf", bytes(elf.ljust(0x40, b"\0")))
    cnt = bytes(PB.cnt(title_id="CUSA90512"))
    wrap = PB.with_bytes(cnt, 0x410, struct.pack(">QQ", 0xFFFFFFFFFFFFFFFF, 2))
    add("edge_cnt_pfs_wraps", "Synthetic_wrap.pkg", wrap)
    add("edge_cnt_pfs_wraps_cut", "Synthetic_wrap_cut.pkg", wrap[:0x420])
    fih = bytes(PB.fih(title_id="PPSA90513"))
    add("edge_fih_layout_wraps", "Synthetic_layout.pkg",
        PB.with_bytes(fih, 0x10, struct.pack("<QQ", 0xFFFFFFFFFFFFFFFF, 0x20001)))
    add("edge_fih_layout_wraps_cut", "Synthetic_layout_cut.pkg",
        PB.with_bytes(PB.with_bytes(fih, 0x58, struct.pack("<Q", 0x100000000)), 0x10,
                      struct.pack("<QQ", 0xFFFFFFFFFFFFFFFF, 0x100000001)))
    add("edge_long_name_pup", "P" * 700 + ".PUP", size=0x1000, runs=[])
    add("edge_long_name_ps5update", "ps5update_" + "x" * 700 + ".pup", size=0x1000, runs=[])
    add("edge_long_name_ffpkg", "Q" * 700 + ".ffpkg", size=0x1000, runs=[])
    add("edge_long_name_pfsc", "R" * 700 + ".ffpfsc", size=0x20000, runs=[[0, b"PFSC".hex()]])
    return out


def pfsc_items():
    """.ffpfsc's ONE rule on the consoles (pms_ft_pfsc_ok): every head of tools/test_filetypes.py's
    PFSC_PROBES - the table filetypes.pfsc_head_ok and the page's ftPfscOk are held to - as a file of
    exactly those bytes (pms_image_magic_ok's own read, short files included) and as the head of a
    128 KiB .ffpfsc read under the console's own PMS_FT_MAGIC_PROVEN (no opts: the harness's "-") - the
    latter only for a head of 16 bytes or more (zeros after a shorter one would complete it: a head cut
    at 15 bytes is the whole magic once its 16th byte, zero, follows)."""
    out = []
    for i, (hx, want) in enumerate(TF.PFSC_PROBES):
        runs = [[0, hx]] if hx else []
        shapes = [("pfsc_probe_%d" % i, "Probe_%d.ffpfsc" % i, len(hx) // 2)]
        if len(hx) // 2 >= 16:
            shapes.append(("pfsc_image_%d" % i, "Image_%d.ffpfsc" % i, 0x20000))
        for iid, name, size in shapes:
            it = Item(iid, name, size, runs=runs, group="pfsc")
            it.want = want
            out.append(it)
    return out


MEASURED_HEAD = TF.PFSC_PROBES[0][0]                        # the head measured on a real PS5
UFS2_AT = 0x1055C


def unread_items():
    """Mount images whose drive stops reading at `end` (the harness fails a pread past it with EIO):
    (item, the answer the console must give: -1 no verdict, 1 a verdict, 0 not its business; the action
    of a verdict). An image's first min(size, 0x10560) bytes are what it is judged by, so one that could not be
    read whole is never judged - read as zeros, they refuse a good image."""
    big, ufs = 0x20000, [[UFS2_AT, "19015419"]]
    pfsc, exfat = [[0, MEASURED_HEAD], [0x3000, "a5" * 64]], [[3, b"EXFAT   ".hex()], [0x3000, "a5" * 64]]
    rows = [
        # a good image, nothing readable: its 0 bytes were taken for a head of zeros
        ("ffpfsc_none", "Unread.ffpfsc", big, pfsc, 0, -1, ""), ("ffpfs_none", "Unread.ffpfs", big, pfsc, 0, -1, ""),
        ("ffpkg_none", "Unread.ffpkg", big, ufs, 0, -1, ""), ("exfat_none", "Unread.exfat", big, exfat, 0, -1, ""),
        # a UFS2 image starts with zeros: a read that stops before its magic leaves nothing but them
        ("ffpkg_half", "Unread.ffpkg", big, ufs, 0x8000, -1, ""),
        ("ffpfsc_first_page", "Unread.ffpfsc", big, pfsc, 0x1000, -1, ""),
        ("ffpfsc_one_short", "Unread.ffpfsc", big, pfsc, 0x1055F, -1, ""),
        ("ffpkg_upper", "UNREAD.FFPKG", big, ufs, 0x1055F, -1, ""),
        # ...and every byte it is judged by readable, the rest not: judged as ever
        ("ffpfsc_head", "Unread.ffpfsc", big, pfsc, 0x10560, 1, "mount_image"),
        ("ffpkg_head", "Unread.ffpkg", big, ufs, 0x10560, 1, "mount_image"),
        ("zeros_head", "Unread.ffpkg", big, [], 0x10560, 1, "refuse"),
        # a file shorter than the head is judged by all of it
        ("short_whole", "Unread.ffpfsc", 0x10000, pfsc, 0x10000, 1, "mount_image"),
        ("short_one_short", "Unread.ffpfsc", 0x10000, pfsc, 0xFFFF, -1, ""),
        ("small_none", "Unread.ffpfsc", 4096, pfsc, 0, -1, ""),          # the caller's floor: under 64 KiB
        ("empty", "Unread.ffpfsc", 0, [], 0, 1, "refuse"),                # nothing to read, and no image is empty
        # no mount-image name: its lane decides, as before
        ("pkg_none", "Unread.pkg", big, [[0, "7f434e54"]], 0, 0, ""), ("iso_none", "Unread.iso", big, pfsc, 0, 0, ""),
    ]
    out = []
    for iid, name, size, runs, end, want, action in rows:
        it = Item("unread_" + iid, name, size, runs=runs, group="unread")
        it.read_end, it.want, it.action = end, want, action
        out.append(it)
    return out


def fuzz_items(spec, n=150, seed=20261202):
    """Packages with a few bytes changed where a reader looks: the wrapper, the CNT header, the
    entry table, param.json / param.sfo - and anywhere."""
    rnd = random.Random(seed)
    pool = [it for it in spec if it.size <= (4 << 20) and it.read(0, 4) in (b"\x7fCNT", b"\x7fFIH", b"\x7fLIH")]
    out = []
    for k in range(n):
        src = pool[k % len(pool)]
        runs = [[o, bytearray(b)] for o, b in src.runs]
        hot = [(0, 0x60)]
        head = src.read(0, 0x60)
        base = 0
        if head[:4] == b"\x7fFIH":
            base = struct.unpack_from("<Q", head, 0x58)[0]
        elif head[:4] == b"\x7fLIH":
            base = struct.unpack_from("<Q", head, 0x30)[0]
        if base < src.size:
            hot += [(base, 0x80), (base + 0x400, 0x30)]
            cnt = src.read(base, 0x430)
            if len(cnt) >= 0x20:
                tbl = base + struct.unpack_from(">I", cnt, 0x18)[0]
                hot.append((tbl, 0x100))
        for o, b in src.runs:
            hot.append((o, min(len(b), 0x200)))
        for _ in range(rnd.randint(1, 6)):
            a, ln = rnd.choice(hot) if rnd.random() < 0.85 else (0, src.size)
            off = a + rnd.randrange(max(1, ln))
            if off >= src.size:
                continue
            val = rnd.choice([0, 0xFF, 0x7F, 0x80, 0x20, 0x22, 0x7B, rnd.randrange(256)])
            for r in runs:
                if r[0] <= off < r[0] + len(r[1]):
                    r[1][off - r[0]] = val
                    break
            else:
                runs.append([off, bytearray([val])])
        runs = [[o, bytes(b)] for o, b in runs]
        out.append(Item("fuzz_%03d_%s" % (k, src.id), src.name, src.size, runs=runs, siblings=src.siblings,
                        opts=src.opts, group="fuzz"))
    return out


# --------------------------------------------------------------------------------------------- #
# The suite                                                                                       #
# --------------------------------------------------------------------------------------------- #
FRAME_CTL = r'''
#include <string.h>
int pms_frame_ctl(const char *s);
int pms_frame_ctl(const char *s) { char b[8192]; strncpy(b, s, sizeof(b)); return b[100]; }
'''

TU_USE = r'''
int pms_ftype_use(int fd, long long size, const char *name, const unsigned char *head, size_t n);
int pms_ftype_use(int fd, long long size, const char *name, const unsigned char *head, size_t n) {
    pms_pkg_facts_t f;
    pms_ft_verdict_t v;
    pms_ft_opts_t o;
    int r;
    memset(&o, 0, sizeof(o));
    o.proven = PMS_FT_MAGIC_PROVEN;
    r = pms_pkg_facts(fd, size, &f);
    r += pms_image_magic_ok(".ffpkg", fd);
    r += pms_elf_kind(head, n);
    r += pms_is_cheat_json((const char *)head, n);
    r += pms_ftype_verdict(name, fd, size, &o, &v);
    r += pms_ftype_verdict(name, fd, size, NULL, &v);
    return r + (int)strlen(pms_ft_warn_names[0]) + f.header_ok + v.nneeds;
}
'''

TU_INCLUDES = "#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n#include <unistd.h>\n" \
              "#include <fcntl.h>\n#include <sys/types.h>\n#include <sys/stat.h>\n"


class Suite(object):
    def __init__(self, header_dir=SHARED, harness=HARNESS, stages=None, quiet=False):
        self.header_dir = header_dir
        self.harness = harness
        self.stages = set(stages or ("build", "spec", "agree", "needs", "probes", "bounds", "stack", "asan",
                                     "cheats", "consts", "consoles"))
        self.quiet = quiet
        self.fails = []
        self.n = 0
        self.tag = "%d-%d" % (os.getpid(), random.randrange(1 << 30))
        self.bins = []

    def say(self, s):
        if not self.quiet:
            # a fact may hold any character; the console's code page must never stop the test
            enc = getattr(sys.stdout, "encoding", None) or "utf-8"
            print(str(s).encode(enc, "backslashreplace").decode(enc, "replace"))

    def ok(self, cond, what, why=""):
        self.n += 1
        if not cond:
            self.fails.append(what)
            self.say("  FAIL: %s%s" % (what, (" - " + why) if why else ""))
        return bool(cond)

    # ---- build ---------------------------------------------------------------------------------
    def gcc(self, out, src, flags, host, extra=()):
        cmd = ["gcc"] + flags + ["-I", wsl_path(self.header_dir), '-DFTYPE_HOST="%s"' % wsl_path(host)] + \
            list(extra) + ["-o", out, wsl_path(src)]
        r = wsl(" ".join(q(c) for c in cmd), timeout=300)
        return r.returncode, dec(r.stderr) + dec(r.stdout)

    def build(self, work):
        self.say("== build")
        if not shutil.which("wsl"):
            self.ok(False, "build: WSL is installed to build the harness")
            return None
        hosts = {}
        for name, path in (("PS5", PS5_SRC), ("PS4", PS4_CORE)):
            t = host_text(path)
            self.ok(t is not None, "build: the %s's json_str_after is found in %s" % (name, os.path.relpath(path, ROOT)))
            if t is None:
                return None
            hp = os.path.join(work, "host_%s.h" % name.lower())
            io.open(hp, "w", encoding="utf-8", newline="\n", errors="surrogateescape").write(t)
            hosts[name] = (t, hp)
        same = hosts["PS5"][0] == hosts["PS4"][0]
        self.say("    the PS4's json_str_after is %s" % ("the PS5's, word for word - one harness serves both"
                                                        if same else "NOT the PS5's - the harness is built with each"))
        builds = {}
        for name in (("PS5",) if same else ("PS5", "PS4")):
            out = "/tmp/pms-ftype-%s-%s" % (self.tag, name)
            rc, log = self.gcc(out, self.harness, GCC_FLAGS + ([] if "noframe" in self.stages else GCC_FRAME),
                               hosts[name][1])
            if not self.ok(rc == 0, "build: the harness compiles (gcc -O0 -Wall -Wextra -Werror, frames <= 4096 B)",
                           log.strip()[:1500]):
                return None
            self.bins.append(out)
            builds[name] = out
        ctl = os.path.join(work, "frame_ctl.c")
        io.open(ctl, "w", encoding="utf-8", newline="\n").write(FRAME_CTL)
        r = wsl("gcc %s -c -o /tmp/pms-ftype-%s-ctl.o %s; echo rc=$?; rm -f /tmp/pms-ftype-%s-ctl.o"
                % (" ".join(GCC_FLAGS + GCC_FRAME), self.tag, q(wsl_path(ctl)), self.tag))
        out = dec(r.stdout) + dec(r.stderr)
        self.ok("rc=0" not in out and "frame size" in out,
                "build: the stack gate fails a function holding 8 KiB (control)", out.strip()[:300])
        if "asan" in self.stages:
            out = "/tmp/pms-ftype-%s-asan" % self.tag
            rc, log = self.gcc(out, self.harness, ASAN_FLAGS, hosts["PS5"][1])
            if self.ok(rc == 0, "build: the sanitizer harness compiles", log.strip()[:1500]):
                self.bins.append(out)
                builds["asan"] = out
        builds["hosts"] = hosts
        return builds

    def run(self, exe, items, work, env="", stack=None):
        cases = os.path.join(work, "cases-%d.txt" % len(os.listdir(work)))
        with io.open(cases, "w", encoding="ascii", newline="\n") as f:
            for it in items:
                f.write(it.line() + "\n")
        wd = "/tmp/pms-ftype-%s-work" % self.tag
        r = wsl("%s mkdir -p %s && %s cases %s %s %s; rc=$?; rm -rf %s; exit $rc"
                % (env, wd, exe, q(wsl_path(cases)), wd, str(stack or ""), wd), timeout=1800)
        lines = [ln for ln in dec(r.stdout).splitlines() if ln.strip()]
        res = {}
        for it, ln in zip(items, lines):
            try:
                res[it.id] = json.loads(ln)
            except ValueError:
                res[it.id] = {"error": ln[:200]}
        return res, r.returncode, dec(r.stderr), len(lines)

    # ---- the spec --------------------------------------------------------------------------------
    @staticmethod
    def claim_problems(doc, res):
        ids = set(c["id"] for c in doc["cases"])
        tagged = set(c["id"] for c in doc["cases"] if "c" in (c.get("langs") or ()))
        claimed = set(k for k, v in res.items() if k in ids and v.get("claimed") == 1)
        return sorted(claimed - tagged), sorted(tagged - claimed)

    def check_spec(self, doc, res):
        self.say("== spec")
        extra, missing = self.claim_problems(doc, res)
        self.ok(not extra and not missing, "spec: the C reader claims exactly the cases tagged c",
                "claimed but not tagged: %s; tagged but not claimed: %s" % (extra, missing))
        n = 0
        for c in doc["cases"]:
            if "c" not in (c.get("langs") or ()):
                continue
            r = res.get(c["id"]) or {}
            e = TF.expect_for(c, "c")
            bad = TF.compare(r.get("verdict"), e)
            self.ok(not bad, "spec c: %s" % c["id"], "; ".join(bad))
            n += 1
        self.say("    %d cases through the C reader" % n)
        # controls: the gate and the comparison can fail
        fake = {k: dict(v) for k, v in res.items()}
        some = next((c for c in doc["cases"] if "c" in (c.get("langs") or ())), None)
        untag = next((c for c in doc["cases"] if "c" not in (c.get("langs") or ()) and "folder" not in c), None)
        if some and untag:
            fake[untag["id"]] = {"claimed": 1}
            ex, _ = self.claim_problems(doc, fake)
            self.ok(untag["id"] in ex, "spec: a claim of an untagged case is red (control)")
            fake = {k: dict(v) for k, v in res.items()}
            fake[some["id"]] = {"claimed": 0}
            _, mi = self.claim_problems(doc, fake)
            self.ok(some["id"] in mi, "spec: a tagged case the C reader leaves is red (control)")
            wrong = json.loads(json.dumps((res.get(some["id"]) or {}).get("verdict") or {}))
            wrong["kind"] = "unknown" if wrong.get("kind") != "unknown" else "pkg_ps4"
            self.ok(bool(TF.compare(wrong, TF.expect_for(some, "c"))), "spec: a wrong answer is red (control)")

    # ---- agreement with the companion ------------------------------------------------------------
    @staticmethod
    def py_family(v):
        k, conf, why = v.get("kind"), v.get("confidence"), v.get("why")
        return (k in FAMILY_KINDS or (k == "elf_prx" and conf == "bytes") or why == "send_image_bad_magic"
                or (why == "send_elf_wrong_arch" and conf == "bytes"))

    @staticmethod
    def disagreement(c, p):
        bad = []
        for k in ("kind", "platform", "action", "dest", "why", "confidence"):
            if c.get(k) != p.get(k):
                bad.append("%s C %r PC %r" % (k, c.get(k), p.get(k)))
        for k in ("warns", "needs"):
            if sorted(c.get(k) or []) != sorted(p.get(k) or []):
                bad.append("%s C %r PC %r" % (k, c.get(k), p.get(k)))
        pf = dict((k, v) for k, v in (p.get("facts") or {}).items() if k in C_FACT_KEYS)
        cf = c.get("facts") or {}
        for k in sorted(set(pf) | set(cf)):
            if pf.get(k, "<absent>") != cf.get(k, "<absent>"):
                bad.append("facts.%s C %r PC %r" % (k, cf.get(k, "<absent>"), pf.get(k, "<absent>")))
        return bad

    def check_agree(self, items, res):
        self.say("== agree")
        by_group = {}
        for it in items:
            if it.group in ("bounds", "unread"):
                continue                    # where the console reads less (on purpose, or not at all): check_*
            r = res.get(it.id) or {}
            if "error" in r or "verdict" not in r:
                self.ok(False, "agree: %s ran" % it.id, r.get("error", "no answer"))
                continue
            p = it.py()
            g = by_group.setdefault(it.group, [0, 0, []])
            g[0] += 1
            if r["claimed"] == 1:
                g[1] += 1
                bad = self.disagreement(r["verdict"], p)
                shape = TF.shape_problems(r["verdict"])
                if shape and not bad and TF.shape_problems(p) == shape:
                    shape = ["%s (the PC's own verdict breaks the spec's shape the same way)" % x for x in shape]
                if bad or shape:
                    g[2].append("%s (%s): %s" % (it.id, it.name, "; ".join(bad + shape)))
            elif self.py_family(p):
                g[2].append("%s (%s): the PC says %s/%s/%s and the C reader left it"
                            % (it.id, it.name, p["kind"], p["action"], p["why"]))
            elif r["claimed"] != 0:
                g[2].append("%s: answered %r" % (it.id, r["claimed"]))
        for name in sorted(by_group):
            total, claimed, bad = by_group[name]
            for b in bad[:12]:
                self.say("    " + b)
            self.ok(not bad, "agree: %s - every claim equals the companion's, every family input claimed" % name,
                    "%d of %d differ" % (len(bad), total))
            self.say("    %-8s %4d inputs, %4d claimed by the C reader" % (name, total, claimed))
        bad = self.disagreement({"kind": "pkg_ps5", "facts": {"title": "A"}}, {"kind": "pkg_ps5", "facts": {"title": "B"}})
        self.ok(bool(bad), "agree: a differing fact is red (control)")

    # ---- probes ----------------------------------------------------------------------------------
    def check_probes(self, items, res):
        self.say("== probes")
        bad = {"elf": [], "cheat": [], "text": [], "magic": [], "header": [], "facts": [], "parse": []}
        for it in items:
            r = res.get(it.id) or {}
            pr = r.get("probe")
            if not pr:
                continue
            head = it.read(0, 0x1000)
            pre = it.read(0, 0x10560)
            if pr["elf"] != filetypes.elf_kind(head):
                bad["elf"].append("%s: %r vs %r" % (it.id, pr["elf"], filetypes.elf_kind(head)))
            if bool(pr["cheat"]) != filetypes.is_cheat_json(pre):
                bad["cheat"].append(it.id)
            if bool(pr["text"]) != filetypes._looks_text(head):
                bad["text"].append(it.id)
            for ext in (".ffpfsc", ".ffpfs", ".ffpkg", ".exfat"):
                want = filetypes.IMAGE_MAGIC_OK(ext, it.read)
                if pr["magic_" + ext[1:]] != (1 if want else 0):
                    bad["magic"].append("%s %s" % (it.id, ext))
            if pr["magic_other"] != -1:
                bad["magic"].append("%s .iso answered %r" % (it.id, pr["magic_other"]))
            pk = pr["pkg"]
            hdr = pkg_meta.read_header(it.read, it.size)
            if head[:4] not in (b"\x7fCNT", b"\x7fFIH", b"\x7fLIH"):
                if pk["wrapper"] or pk["ok"]:
                    bad["header"].append("%s: not a package, read as %r" % (it.id, pk["wrapper"]))
                continue
            if (hdr is not None) != bool(pk["header_ok"]) or (hdr is not None) != bool(pk["ok"]):
                bad["header"].append("%s: read_header %s, C %s" % (it.id, hdr is not None, pk["header_ok"]))
                continue
            tri = lambda v: -1 if v is None else int(bool(v))  # noqa: E731
            if hdr is not None:
                for k, ck, conv in (("wrapper", "wrapper", str), ("cnt_base", "cnt_base", int),
                                    ("fake", "fake", tri), ("layout_ok", "layout_ok", tri),
                                    ("lih_len", "lih_len", int), ("entry_count", "entry_count", int),
                                    ("table_off", "table_off", int), ("content_type", "content_type", int),
                                    ("content_flags", "content_flags", int), ("body_end", "body_end", int),
                                    ("install_size", "install_size", int), ("content_id", "cnt_content_id", str)):
                    if conv(hdr[k]) != pk[ck]:
                        bad["header"].append("%s: %s C %r read_header %r" % (it.id, k, pk[ck], hdr[k]))
            if it.group == "bounds":
                continue                    # read less on purpose: check_bounds
            # the facts, against the classifier reading the same bytes as a .pkg
            v = filetypes.classify("probe.pkg", it.size, it.read, ())
            f = v.get("facts") or {}
            if hdr is not None:
                want = {"title_id": f.get("title_id", ""), "content_id": f.get("content_id", ""),
                        "title": f.get("title", ""), "version": f.get("version", ""),
                        "category": f.get("category", ""), "required_fw": f.get("required_fw", ""),
                        "origin_version": f.get("origin_version", ""),
                        "param_ok": 0 if "param_unreadable" in v["warns"] else 1,
                        "truncated": 1 if "truncated" in v["warns"] else 0}
                if pk["param_ok"] or pk["wrapper"] != "cnt":
                    want["kind"] = f.get("pkg_kind", "")
                want["platform"] = "PS5" if pk["wrapper"] != "cnt" or want["title_id"].startswith("PPSA") else "PS4"
                for k, w in want.items():
                    if pk[k] != w:
                        bad["facts"].append("%s: %s C %r PC %r" % (it.id, k, pk[k], w))
            elif int("truncated" in v["warns"]) != pk["truncated"]:
                bad["facts"].append("%s: truncated C %r PC %r" % (it.id, pk["truncated"], "truncated" in v["warns"]))
            # and against the companion's own package reader where both read a well-formed package
            if getattr(it, "parse", False) and it.path:
                m = pkg_meta.parse_pkg(it.path)
                if m is None:
                    if pk["param_ok"] and pk["wrapper"] != "cnt":
                        bad["parse"].append("%s: parse_pkg read nothing" % it.id)
                    continue
                # (a PS4 title id is upper-cased, as the classifier does; 3.99.5's reader keeps its case)
                want = {"title_id": str(m["title_id"] or "").upper(),
                        "content_id": m["content_id"], "title": m["title"], "version": m["app_ver"],
                        "category": m["category"], "kind": m["kind"], "platform": m["platform"],
                        "install_size": m["install_size"], "required_fw": m["required_fw"],
                        "origin_version": m["origin_version"], "content_type": m["content_type"],
                        "content_flags": m["content_flags"], "fake": tri(m["fake"])}
                if pk["wrapper"] == "cnt" and (not isinstance(m["sfo"].get("TITLE_ID"), str) or
                                               not isinstance(m["sfo"].get("CONTENT_ID"), str) or
                                               not isinstance(m["sfo"].get("CATEGORY"), str)):
                    # 3.99.5's PS4 reader has no fallback for these; the console follows the classifier
                    for k in ("title_id", "content_id", "category", "kind", "platform"):
                        want.pop(k)
                for k, w in want.items():
                    if pk[k] != w:
                        bad["parse"].append("%s: %s C %r parse_pkg %r" % (it.id, k, pk[k], w))
        names = {"elf": "probes: pms_elf_kind == filetypes.elf_kind",
                 "cheat": "probes: pms_is_cheat_json == filetypes.is_cheat_json",
                 "text": "probes: the text sniff == filetypes._looks_text",
                 "magic": "probes: pms_image_magic_ok == filetypes.IMAGE_MAGIC_OK (and -1 for .iso)",
                 "header": "probes: pms_pkg_facts' header == pkg_meta.read_header",
                 "facts": "probes: pms_pkg_facts' facts == the classifier's",
                 "parse": "probes: pms_pkg_facts == pkg_meta.parse_pkg on well-formed packages"}
        for k in ("elf", "cheat", "text", "magic", "header", "facts", "parse"):
            for b in bad[k][:8]:
                self.say("    " + str(b))
            self.ok(not bad[k], names[k], "%d differ" % len(bad[k]))
        self.say("    %d inputs probed" % len(items))
        # .ffpfsc's ONE rule (B3, measured on a real PS5): pms_image_magic_ok(".ffpfsc") answers every
        # PFSC_PROBES head as the table says (filetypes.pfsc_head_ok and the page's ftPfscOk are held to
        # the same table in tools/test_filetypes.py), and under the console's own PMS_FT_MAGIC_PROVEN a
        # 128 KiB .ffpfsc goes to the watch folder exactly when its head is that magic - else it is refused.
        pf = [it for it in items if it.group == "pfsc"]
        badp, badv = [], []
        for it in pf:
            r = res.get(it.id) or {}
            pr, v = r.get("probe") or {}, r.get("verdict") or {}
            if pr.get("magic_ffpfsc") != (1 if it.want else 0):
                badp.append("%s %s: C %r, want %r" % (it.id, it.runs[0][1].hex() if it.runs else "", pr.get("magic_ffpfsc"),
                                                      it.want))
            if it.id.startswith("pfsc_image_"):
                good = (r.get("claimed") == 1 and v.get("kind") == "image_pfsc" and v.get("action") == "mount_image"
                        and not v.get("warns"))
                refused = r.get("claimed") == 1 and v.get("action") == "refuse" and v.get("why") == "send_image_bad_magic"
                if not (good if it.want else refused):
                    badv.append("%s: %s/%s %r" % (it.id, v.get("kind"), v.get("action"), v.get("warns")))
        n_img = sum(1 for it in pf if it.id.startswith("pfsc_image_"))
        self.ok(len(pf) - n_img == len(TF.PFSC_PROBES) and n_img >= 8 and not badp,
                "probes: pms_ft_pfsc_ok - pms_image_magic_ok(\".ffpfsc\") gives every PFSC_PROBES head the PC's and the "
                "page's ONE rule (a PFS superblock at 8, any version, or PFSC at 0)", "; ".join(badp[:6]))
        self.ok(not badv, "probes: under the console's own PMS_FT_MAGIC_PROVEN a .ffpfsc goes to the watch folder "
                "exactly when its head is .ffpfsc's magic, unwarned - else it is refused", "; ".join(badv[:6]))
        # AN IMAGE WHOSE HEAD CANNOT BE READ IS NOT JUDGED - and the same files with a whole head are, as ever
        un, badu = [it for it in items if it.group == "unread"], []
        for it in un:
            r = res.get(it.id) or {}
            v = r.get("verdict") or {}
            if r.get("claimed") != it.want or (v.get("action") or "") != it.action or (
                    it.want != 1 and any(v.get(k) for k in ("kind", "why", "dest", "warns", "facts"))):
                badu.append("%s: %r %s/%s, want %d %s" % (it.id, r.get("claimed"), v.get("action"), v.get("why"),
                                                          it.want, it.action))
        self.ok(len(un) >= 15 and not badu, UNREAD_CHECK, "; ".join(badu[:8]))

    def check_bounds(self, items, res):
        self.say("== bounds")
        by_id = dict((it.id, it) for it in items)
        for label, rows in BOUND_PINS:
            bad = []
            for iid, want in rows:
                it, r = by_id.get(iid), res.get(iid) or {}
                if it is None or r.get("claimed") != 1:
                    bad.append("%s: not claimed by the C reader (%r)" % (iid, r.get("claimed")))
                    continue
                exp = json.loads(json.dumps(it.py()))
                real = False
                for key, w in sorted(want.items()):
                    if w is PC_OWN:
                        continue                # the PC's own value stays what the console must give
                    d, k = (exp["facts"], key[len("facts."):]) if key.startswith("facts.") else (exp, key)
                    pv = d.get(k, ABSENT)
                    if isinstance(w, Cut):
                        if not isinstance(pv, str) or len(pv.encode("utf-8")) <= w.n:
                            bad.append("%s: the PC's %s is not longer than %d bytes - nothing to cut" % (iid, k, w.n))
                            continue
                        w = cut_utf8(pv, w.n)
                    real = real or w is not pv and w != pv
                    if w is ABSENT:
                        d.pop(k, None)
                    else:
                        d[k] = w
                if exp["kind"] in ("pkg_ps4", "pkg_ps5", "pkg_ps5_patch") and want.get("needs") is not PC_OWN:
                    # the needs sentence names the title id and the origin as the console keeps them
                    f = exp["facts"]
                    exp["needs"] = filetypes._pkg_needs(f.get("pkg_kind"), f.get("title_id", ""),
                                                        f.get("origin_version", ""))
                if not real:
                    bad.append("%s: the PC already answers what the console answers - nothing pinned" % iid)
                diff = self.disagreement(r["verdict"], exp)
                if diff:
                    bad.append("%s (%s): %s" % (iid, it.name[:32], "; ".join(diff)[:600]))
            for b in bad[:6]:
                self.say("    " + b)
            self.ok(not bad, label, "%d problems over %d inputs" % (len(bad), len(rows)))
        a = (res.get("bound_table_rows") or {}).get("probe", {}).get("pkg", {})
        self.ok(a.get("header_ok") == 1 and a.get("param_found") == 0 and a.get("title") == "",
                "bounds: an entry table row past 4096 is not read", repr({k: a.get(k) for k in ("header_ok", "param_found", "title")}))
        b = (res.get("bound_param_64k") or {}).get("probe", {}).get("pkg", {})
        self.ok(b.get("param_found") == 1 and b.get("title_id") == "PPSA90402",
                "bounds: a param.json key past 64 KiB is not read",
                "title_id %r (the PC reads PPSA90499 there; the console takes the content id's)" % b.get("title_id"))
        d = (res.get("bound_json_depth") or {}).get("probe", {}).get("pkg", {})
        self.ok(d.get("param_ok") == 1 and d.get("title_id") == "PPSA90698",
                "bounds: JSON nested deeper than 512 levels is read field by field",
                "title_id %r (field by field the first titleId is PPSA90698; read as JSON, PPSA90602)"
                % d.get("title_id"))

    def check_needs(self, exe, work):
        """pms_ft_pkg_needs over the twins' probes (tools/test_filetypes.py NEEDS_PROBES): what
        filetypes._pkg_needs says, and what each probe says it must. A NUL in a probe's title id or
        origin is json_str_after's \\u0000 - the harness ends the value there and marks it cut."""
        self.say("== needs")
        probes = TF.NEEDS_PROBES
        path = os.path.join(work, "needs.txt")
        with io.open(path, "w", encoding="ascii", newline="\n") as f:
            for (kind, tid, origin), _w in probes:
                f.write("%s\t%s\t%s\n" % (kind, tid.encode("utf-8").hex(), origin.encode("utf-8").hex()))
        r = wsl("%s needs %s" % (exe, q(wsl_path(path))))
        got = []
        for ln in dec(r.stdout).splitlines():
            try:
                got.append(json.loads(ln))
            except ValueError:
                got.append({"error": ln[:120]})
        bad = []
        for (a, want), c in zip(probes, got):
            pc = filetypes._pkg_needs(*a)
            if c != want or c != pc:
                bad.append("%r -> C %r, PC %r, the probe %r" % (a, c, pc, want))
        self.ok(r.returncode == 0 and len(got) == len(probes) and not bad, NEEDS_CHECK,
                "rc %d, %d of %d answered; %s" % (r.returncode, len(got), len(probes), "; ".join(bad[:4])))
        self.say("    %d probes through pms_ft_pkg_needs" % len(got))

    def check_stack(self, exe, items, work, plain):
        self.say("== stack")
        res, rc, err, n = self.run(exe, items, work, stack=STACK_BYTES)
        diff = [k for k in plain if plain.get(k) != res.get(k)]
        self.ok(rc == 0 and n == len(items) and not diff,
                "stack: every input is read on a %d KiB thread, with the same answers" % (STACK_BYTES // 1024),
                "rc %d, %d of %d answered, %d differ %s" % (rc, n, len(items), len(diff), err[-300:]))

    def check_asan(self, exe, items, work, plain):
        self.say("== asan")
        env = "ASAN_OPTIONS=detect_leaks=1:halt_on_error=1:abort_on_error=0 " \
              "UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1"
        res, rc, err, n = self.run(exe, items, work, env="export %s;" % env)
        found = [ln for ln in err.splitlines() if "Sanitizer" in ln or "runtime error" in ln]
        self.ok(rc == 0 and not found and n == len(items), "asan: no memory error and no leak",
                "rc %d, %d of %d answered: %s" % (rc, n, len(items), " | ".join(found[:4]) or err[-400:]))
        diff = [k for k in plain if plain.get(k) != res.get(k)]
        self.ok(not diff, "asan: the sanitizer build answers exactly as the plain one", ", ".join(diff[:6]))

    def check_cheats(self, exe, work):
        self.say("== cheats")
        files = []
        for dp, _dn, fn in os.walk(CHEATS):
            for f in sorted(fn):
                files.append(os.path.join(dp, f))
        files.sort()
        blob = io.BytesIO()
        heads = []
        for p in files:
            with open(p, "rb") as f:
                h = f.read(filetypes.CHEAT_WINDOW + 64)
            heads.append(h)
            blob.write(struct.pack("<I", len(h)) + h)
        bp = os.path.join(work, "cheats.bin")
        with open(bp, "wb") as f:
            f.write(blob.getvalue())
        r = wsl("%s cheats %s" % (exe, q(wsl_path(bp))), timeout=600)
        got = [ln.strip() for ln in dec(r.stdout).splitlines()]
        self.ok(len(files) > 1000 and len(got) == len(files), "cheats: the whole library was read",
                "%d files, %d answers" % (len(files), len(got)))
        diff = [os.path.relpath(files[i], ROOT) for i in range(min(len(got), len(files)))
                if (got[i] == "1") != filetypes.is_cheat_json(heads[i])]
        self.ok(not diff, "cheats: pms_is_cheat_json == filetypes.is_cheat_json on every shipped file",
                ", ".join(diff[:5]))
        js = [i for i, p in enumerate(files) if p.lower().endswith(".json")]
        notc = [os.path.relpath(files[i], ROOT) for i in js if i < len(got) and got[i] != "1"]
        self.ok(js and not notc, "cheats: every shipped .json cheat is still a cheat on the consoles",
                "%d of %d: %s" % (len(notc), len(js), ", ".join(notc[:5])))
        self.say("    %d files, %d of them .json" % (len(files), len(js)))

    def check_consts(self, exe):
        self.say("== consts")
        r = wsl("%s consts" % exe)
        try:
            k = json.loads(dec(r.stdout))
        except ValueError:
            self.ok(False, "consts: the harness reports the header's constants", dec(r.stderr)[:300])
            return
        want = 0
        for e in filetypes.MAGIC_PROVEN:
            want |= FMT_BITS.get(e, 0)
        self.ok(k["magic_proven"] == want and all(e in FMT_BITS for e in filetypes.MAGIC_PROVEN),
                "consts: PMS_FT_MAGIC_PROVEN == filetypes.MAGIC_PROVEN",
                "C %r, PC %r" % (k["magic_proven"], sorted(filetypes.MAGIC_PROVEN)))
        self.ok(k["warns"] == list(filetypes.WARNS), "consts: the warn names == filetypes.WARNS", repr(k["warns"]))
        self.ok(k["cheat_window"] == filetypes.CHEAT_WINDOW, "consts: the cheat window == filetypes.CHEAT_WINDOW",
                repr(k["cheat_window"]))
        self.ok([k["fmt_ffpfsc"], k["fmt_ffpfs"], k["fmt_ffpkg"], k["fmt_exfat"]] ==
                [FMT_BITS[e] for e in filetypes.MOUNT_EXTS], "consts: one format bit per filetypes.MOUNT_EXTS entry")
        # the decimal digits Python's int() and json take: the PC's limit, which the console mirrors
        limit = getattr(sys, "get_int_max_str_digits", None)
        self.ok(limit is not None and k.get("int_digits") == limit(),
                "consts: PMS_FT_INT_DIGITS == this Python's int_max_str_digits",
                "C %r, Python %r" % (k.get("int_digits"), limit() if limit else "no limit"))

    # ---- the consoles' toolchains ------------------------------------------------------------------
    def check_consoles(self, work, hosts):
        self.say("== consoles")
        ps5_tu = (TU_INCLUDES + "static const char *json_str_after(const char *p, const char *key, char *out, "
                  "size_t outsz);\n#include \"pms_ftype.h\"\n" + TU_USE + "\n" +
                  hosts["PS5"][0].split("\n", 2)[2])
        ps4_tu = TU_INCLUDES + hosts["PS4"][0].split("\n", 2)[2] + "\n#include \"pms_ftype.h\"\n" + TU_USE
        for nm, src in (("ps5_tu.c", ps5_tu), ("ps4_tu.c", ps4_tu), ("frame_ctl.c", FRAME_CTL)):
            io.open(os.path.join(work, nm), "w", encoding="utf-8", newline="\n",
                    errors="surrogateescape").write(src)
        hd, w = wsl_path(self.header_dir), wsl_path(work)
        flags = "-Wall -Wextra -Werror -O0 %s -I %s" % (" ".join(CLANG_FRAME), q(hd))
        script = SDK_ENV + "\n" + r'''
for pair in "PS5:%(ps5)s:ps5_tu.c" "PS4:%(ps4)s:ps4_tu.c"; do
  name="${pair%%%%:*}"; rest="${pair#*:}"; cc="${rest%%%%:*}"; tu="${rest#*:}"
  if [ ! -x "$cc" ]; then echo "$name: MISSING"; continue; fi
  if "$cc" %(flags)s -c %(w)s/"$tu" -o /tmp/pms-ftype-%(tag)s-$name.o > /tmp/pms-ftype-%(tag)s.log 2>&1; then
    echo "$name: OK"; else echo "$name: FAIL"; sed -n 1,25p /tmp/pms-ftype-%(tag)s.log; fi
  if "$cc" %(flags)s -c %(w)s/frame_ctl.c -o /tmp/pms-ftype-%(tag)s-ctl.o > /tmp/pms-ftype-%(tag)s.log 2>&1; then
    echo "$name: CTL-PASSED"; else grep -q "frame size" /tmp/pms-ftype-%(tag)s.log && echo "$name: CTL-RED"; fi
  rm -f /tmp/pms-ftype-%(tag)s-$name.o /tmp/pms-ftype-%(tag)s-ctl.o /tmp/pms-ftype-%(tag)s.log
done
''' % {"ps5": PS5_CC, "ps4": PS4_CC, "flags": flags, "w": q(w), "tag": self.tag}
        r = wsl(script, timeout=600)
        out = dec(r.stdout)
        for name in ("PS5", "PS4"):
            if "%s: MISSING" % name in out:
                self.say("    SKIP %s: its SDK is not in WSL, its toolchain was not tried" % name)
                continue
            if self.ok("%s: OK" % name in out, "consoles: the %s toolchain compiles the header beside its own "
                       "json_str_after (-Wall -Wextra -Werror -O0, frames <= 4096 B)" % name,
                       out[out.find(name + ": FAIL"):][:1500] if name + ": FAIL" in out else out[:300]):
                self.say("    %s toolchain: the header compiles beside the console's own json_str_after, "
                         "-Wall -Wextra -Werror -O0, every frame <= 4096 B" % name)
            self.ok("%s: CTL-RED" % name in out, "consoles: the %s stack gate fails 8 KiB (control)" % name, out[:300])
        # each console's own source, then this header: nothing in it may collide with either
        for name, src, cc, gen in (("PS5", PS5_SRC, PS5_CC, ("web_bundle.h", "cheat_bundle.h", "payload_bundle.h",
                                                               "tile_bundle.h", "jb.h")),
                                   ("PS4", PS4_SRC, PS4_CC, ("web_bundle.h", "tile_bundle.h", "agent_bundle.h",
                                                               "payload_bundle_ps4.h"))):
            missing = [g for g in gen if not os.path.isfile(os.path.join(os.path.dirname(src), g))]
            if missing:
                self.say("    SKIP %s whole-source check: %s not generated on this PC (a console build makes them)"
                         % (name, ", ".join(missing)))
                continue
            tu = os.path.join(work, "whole_%s.c" % name.lower())
            io.open(tu, "w", encoding="utf-8", newline="\n").write(
                '#include "%s"\n#include "%s/%s"\n' % (wsl_path(src), wsl_path(self.header_dir), HEADER_NAME) +
                TU_USE.replace("pms_ftype_use", "pms_ftype_use_whole"))
            r = wsl(SDK_ENV + "\n" + 'cc=%s; [ -x "$cc" ] || { echo MISSING; exit 0; }; "$cc" -Wall -DPORT=8710 '
                    '-fsyntax-only -Werror=implicit-function-declaration %s 2>&1; echo "rc=$?"'
                    % (cc, q(wsl_path(tu))), timeout=900)
            o = dec(r.stdout)
            if o.strip().startswith("MISSING"):
                self.say("    SKIP %s whole-source check: no SDK" % name)
                continue
            ours = [ln for ln in o.splitlines() if HEADER_NAME in ln and ("error" in ln or "warning" in ln)]
            if self.ok("rc=0" in o and not ours, "consoles: %s followed by the header compiles - no name collides"
                       % os.path.basename(src), " | ".join(ours[:6]) or o[-800:]):
                self.say("    %s: %s and then this header, -fsyntax-only - no name collides"
                         % (name, os.path.basename(src)))

    # ---- everything ------------------------------------------------------------------------------
    def run_all(self):
        work = tempfile.mkdtemp(prefix="pms_ftc_")
        try:
            return self._run_all(work)
        finally:
            for b in self.bins:
                wsl("rm -f %s" % b)
            shutil.rmtree(work, ignore_errors=True)

    def _run_all(self, work):
        doc = TF.load_doc()
        builds = self.build(work)
        if not builds:
            return
        spec = spec_items(doc)
        items = spec + renamed_items(spec) + builder_items(work) + bound_items(work) + cheat_items() + \
            edge_items() + fuzz_items(spec) + pfsc_items() + unread_items()
        plain = {}
        for name, exe in builds.items():
            if name in ("asan", "hosts"):
                continue
            res, rc, err, n = self.run(exe, items, work)
            self.ok(n == len(items) and all("error" not in v for v in res.values()),
                    "build: the %s-hosted harness answered every input" % name,
                    "%d of %d (rc %d) %s" % (n, len(items), rc, err[-300:]))
            if not plain:
                plain = res
            elif res != plain:
                self.ok(False, "build: the PS4's json_str_after gives the PS5's answers")
        if "spec" in self.stages:
            self.check_spec(doc, plain)
        if "agree" in self.stages:
            self.check_agree(items, plain)
        first = next(v for k, v in builds.items() if k not in ("asan", "hosts"))
        if "needs" in self.stages:
            self.check_needs(first, work)
        if "probes" in self.stages:
            self.check_probes(items, plain)
        if "bounds" in self.stages:
            self.check_bounds(items, plain)
        if "stack" in self.stages:
            self.check_stack(first, items, work, plain)
        if "asan" in self.stages and "asan" in builds:
            self.check_asan(builds["asan"], items, work, plain)
        if "cheats" in self.stages:
            self.check_cheats(first, work)
        if "consts" in self.stages:
            self.check_consts(first)
        if "consoles" in self.stages:
            self.check_consoles(work, builds["hosts"])


# --------------------------------------------------------------------------------------------- #
# Perturbations                                                                                   #
# --------------------------------------------------------------------------------------------- #
def header_lines():
    with io.open(os.path.abspath(__file__), encoding="utf-8") as f:
        return [ln[len("# PERTURBED: "):].split(" -> ")[0].strip() for ln in f if ln.startswith("# PERTURBED: ")]


def perturb():
    names = header_lines()
    listed = [p[0] for p in PERTURBATIONS]
    print("self-check: %d '# PERTURBED:' lines, %d perturbations" % (len(names), len(listed)))
    bad = 0
    if names != listed:
        print("  FAIL: the '# PERTURBED:' lines and PERTURBATIONS differ: %r"
              % sorted(set(names) ^ set(listed)))
        bad += 1
    src = io.open(os.path.join(SHARED, HEADER_NAME), encoding="utf-8").read()
    for name, target, old, new, want, needs in PERTURBATIONS:
        tmp = tempfile.mkdtemp(prefix="pms_ftp_")
        try:
            if src.count(old) != 1:
                print("  UNMATCHED: %s (%d matches)" % (name, src.count(old)))
                bad += 1
                continue
            io.open(os.path.join(tmp, HEADER_NAME), "w", encoding="utf-8", newline="\n").write(
                src.replace(old, new))
            stages = {"build", "spec", "agree", "needs", "probes", "bounds", "consts"} | set(needs)
            if "noframe" in needs:
                stages -= {"spec", "agree", "needs", "probes", "bounds", "consts"}
            s = Suite(header_dir=tmp, stages=stages, quiet=True)
            s.run_all()
            red = [w for w in want if any(f == w or f.startswith(w) for f in s.fails)]
            ok = len(red) == len(want)
            print("  %-4s %s -> %s" % ("red" if ok else "MISS", name, "; ".join(want) if ok
                                       else "still green: %s (red: %s)" % (
                                           [w for w in want if w not in red], s.fails[:4])))
            bad += 0 if ok else 1
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    print("perturbations: %d, still green or unmatched: %d" % (len(PERTURBATIONS), bad))
    return 1 if bad else 0


def main(argv):
    if "--perturb" in argv:
        return perturb()
    names, listed = header_lines(), [p[0] for p in PERTURBATIONS]
    s = Suite()
    s.ok(names == listed, "self: the '# PERTURBED:' lines name exactly the PERTURBATIONS rows",
         repr(sorted(set(names) ^ set(listed))))
    s.run_all()
    if s.fails:
        print("test_ftype_c: FAIL (%d of %d checks)" % (len(s.fails), s.n))
        return 1
    print("test_ftype_c: OK (%d checks)" % s.n)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
