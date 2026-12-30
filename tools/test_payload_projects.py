# -*- coding: utf-8 -*-
"""Gate: the tables of CONTRACT D2 (projects) and E7.14 (what the 4.0.0 catalogue tells a console), as
tools/sync_payload_bins.py writes them into both consoles' payload_versions.h.

TWO PROJECTS, ONE STEM. kstuff-lite and Kstuff-NG both publish kstuff.elf, and a console that loads
one over the other changes what the jailbreak does. So every PAYLOAD_KNOWN row says which project
published those bytes (`from`), and PAYLOAD_PROJECTS lists, for each stem two catalogue projects
share on a console (a family), each project with the marker its bytes carry. A console names a copy
of a family stem by its sha's `from`, else by the ONE marker found in it, else not at all.

This gate holds the generator to that:

  H  the header text: PAYLOAD_KNOWN rows {stem, sha256, version, from}, PAYLOAD_PROJECTS and its
     count, and the files on disk are exactly what the generator writes
  F  which stems are families: two PROJECTS (repos, in any case), never one project's two entries,
     never a placed file, the same whatever the build folder holds, on its own console only
  K  where `from` comes from: known-versions.json's record, else (a bundle row it does not know) the
     repo of the one catalogue row with those bytes, always spelled the catalogue's way; and (4.0.3) every
     build of a payload loaded once per boot is rowed under that stem, a fork no entry publishes included
  R  families a console could not tell apart are refused: a member with no repo, no marker, two
     entries of one project, a marker inside another member's marker, a markerless offer
  E  the copy this build embeds of a family stem names one project, the same by sha and by marker
  T  a project another one took the place of (curated.json's `retired`): PAYLOAD_RETIRED names it, its rows and
     its family stay, and it is never embedded - not even called what its successor's copy is called
  C  both headers compile as C (-std=c99 -Wall -Wextra -Werror, in WSL), 3.99.5's KNOWN lookup still
     reads them, and a D2 lookup names lite by sha, NG-like bytes by marker, bytes carrying both
     markers or neither as unproven, a stem with no row as no family
  D  sync_headers(check) names a header that lost a PAYLOAD_PROJECTS row

and, since 4.0.0, the tables that are made from curated.json for the console code that reads each of
them behind its own #ifdef:

  W  PAYLOAD_POLICY's character is the one WORD the catalogue writes, mapped word by word - never its
     first letter, which makes an installer's run-once a RESTART - and the same whatever the build
     folder holds; a word this tool does not know, or one payloads.on_update_of() reads as another, is
     refused
  Q  PAYLOAD_PORTS says how each port is asked: Kraken Mount's 8097 only with "http", OmniPad's 8095 with
     a connect, ps5debug-NG's 1010 only with "udp" - and none of a debugger's TCP ports is ever in it; an
     unknown probe word is refused
  X  PAYLOAD_CONFLICTS: one row per pair of the top-level `conflicts`, never a game item's
  I  PAYLOAD_INSTALLERS and PAYLOAD_VERSION_FILES: BrowserPS5, and a path no console would open refused
  G  PAYLOAD_PACK_PROTECT: every entry's data_dirs, app_root and rom_homes - the generator's own list
  N  PAYLOAD_BINS (PS4): ps4debug-NG and nothing else; two .bin payloads a console would mix up are
     refused; --learn reads a .bin release and PAYLOAD_KNOWN names it for the PS4 only. And an .elf whose
     releases each name it differently (the PS5 Linux loader's `file_as`) is learned by its needle and
     named under the one name it lands as
  L  a local_only payload is never embedded or copied, by name or under another payload's name, and no
     payload with an HTTP-only port and no game item is embedded either - but the one the catalogue says
     this app carries (Leonida Menu), which must be, with what it reads beside itself at the catalogue's own
     paths; beside it the bundles hold exactly the payloads they held before 4.0.0, and nothing game-made
     starts by itself
  Y  the consoles' own functions, lifted as they stand from server.c and server_ps4.c, compile against
     the generated headers (-Wall -Wextra -Werror) and answer from them; pms_keep.h's pms_policy_word
     reads every character back as the word it was written for
  B  optional: the real Kstuff-NG kstuff.elf files named in PMS_NG_BINS (os.pathsep-separated) are
     named EchoStretch/kstuff-ng by the C lookup. Without PMS_NG_BINS it is SKIPPED, and the last
     line says so; the marker split itself is always proven on synthetic bytes (C).

Reads the repository only; writes into a temporary folder and WSL's /tmp, and removes both.

    python tools/test_payload_projects.py                  every check
    python tools/test_payload_projects.py --perturb        break the generator IN MEMORY in each
                                                           recorded way; each must turn its checks red
    python tools/test_payload_projects.py --perturb NAME   one of them (--all-perturbations = all)
"""
# PERTURBED: known_rows writes from="" for every record -> K1 every PAYLOAD_KNOWN from is known-versions.json's
# PERTURBED: known_rows' bundle-row fallback dropped (frm = "") -> K2 a bundle row known-versions.json does not know names its catalogue row's repo
# PERTURBED: _from_name stops using the catalogue spelling -> K3 a record whose repo differs only in case is written the catalogue's way
# PERTURBED: family_rows keeps single-project stems -> F1 the PS5 table is exactly the kstuff pair, R0 without Kstuff-NG kstuff is no family
# PERTURBED: family_rows' marker check removed -> R1 a member without a marker is refused
# PERTURBED: family_rows' marker-inside-marker refusal disabled (`if False and a is not b ...`) -> R2 a marker inside another member's marker is refused
# PERTURBED: family_rows' same-project check removed -> R3 two entries of one project in a family are refused
# PERTURBED: family_rows' repo check removed -> R4 a member without a repo is refused
# PERTURBED: _entry_key's repo fallback removed -> R5 a markerless offer sharing the stem is refused, not left out
# PERTURBED: family_rows' placed-file skip removed -> F4 a placed file sharing a stem makes no family
# PERTURBED: family_rows reads the shipped catalogue only -> F3 the table does not depend on the build folder
# PERTURBED: the retired entries give no rows of their own -> F3 the table does not depend on the build folder, T1 PAYLOAD_RETIRED names kstuff-lite alone
# PERTURBED: PAYLOAD_RETIRED left empty; or given every member of a family -> T1 PAYLOAD_RETIRED names kstuff-lite alone
# PERTURBED: a retired project's copy may be embedded; a copy need not carry its own entry's marker -> T2 a bundle that embeds a retired project's copy is refused
# PERTURBED: wanted() goes by the file's name again; a retired project's file is not asked for its marker -> T3 four kstuff files in one payloads folder
# PERTURBED: check_embedded_families returns at once -> E1 an embedded copy with two markers or none is refused, E2 sha and marker naming two projects is refused
# PERTURBED: check_embedded_families' one-marker check disabled (`len(hits) == 99`) -> E1 an embedded copy with two markers or none is refused
# PERTURBED: check_embedded_families' sha-versus-marker comparison removed -> E2 sha and marker naming two projects is refused
# PERTURBED: versions_header omits PAYLOAD_PROJECTS -> H2 the header carries PAYLOAD_PROJECTS and its count
# PERTURBED: KNOWN_DECL and the rows lose `from` -> H1 PAYLOAD_KNOWN rows are {stem, sha256, version, from}, C1 the PS5 header compiles and names each copy
# PERTURBED: the generated header's first line reworded -> H3 payload_versions.h on disk is what the generator writes
# PERTURBED: an empty PAYLOAD_PROJECTS table's placeholder names a stem -> F2 the PS4 table holds only the empty row, C2 the PS4 header makes no family
# PERTURBED: family_rows reads both consoles' rows -> F5 a synthetic PS4 family gets its rows on the PS4 only
# PERTURBED: family_rows counts projects case-sensitively -> R6 one project's entries (same repo, any case) make no family
# PERTURBED: check_embedded_families looks for the markers the copy does NOT carry -> E0 the real embedded kstuff.elf names one project by sha and by marker
# PERTURBED: PAYLOAD_PROJECTS markers written in upper case -> C1 the PS5 header names NG-like bytes by marker (and B2 with PMS_NG_BINS)
# PERTURBED: sync_headers' compare always equal -> D1 sync_headers(check) names a header that lost a PAYLOAD_PROJECTS row
# PERTURBED: policy_letter gives the word's FIRST LETTER (3.99.5's rule) -> W1 the PS5 and PS4 PAYLOAD_POLICY characters are the catalogue's words (webkit-autoloader-installer 'o'), Y1 pms_policy_word reads each back, Y2 the console's own pl_stem_run_once knows the installer
# PERTURBED: policy_letter's unknown-word refusal removed -> W3 a word no console knows is refused
# PERTURBED: policy_letter's "reads it as" refusal removed -> W4 a word payloads.on_update_of() reads as another is refused
# PERTURBED: POLICY_LETTERS gives self-update 's' -> W1 the characters are the catalogue's words (pldmgr 'u'), Y1 pms_policy_word reads each back
# PERTURBED: _curated_rows leaves the local_only payloads out -> W2 every payload entry a console is given has its PAYLOAD_POLICY row, the local_only one included
# PERTURBED: port_rows writes every row's probe as "" -> Q1 Kraken Mount's port is written with its http probe, Y2 the console's own pl_port_is_http says so
# PERTURBED: port_rows lets an unknown probe word through -> Q2 a probe word nobody knows is refused
# PERTURBED: port_rows leaves the udp rows out (3.99.5's rule) -> Q1 ps5debug-NG's 1010 is there, Q4, Y2 the console's own pl_port_probe says udp
# PERTURBED: port_rows takes any port of the jailbreak layer -> Q4 a jailbreak-layer payload's TCP port makes no row
# PERTURBED: 744, 755 and 3232 taken out of NEVER_PORTS -> Q4 a debugger's command, event and log ports make no row, however they are asked
# PERTURBED: one stem's two ways of asking one port let through (want[stem][0] != port) -> Q3 one port asked two ways is refused
# PERTURBED: conflict_rows reads game.conflicts too -> X1 PAYLOAD_CONFLICTS is exactly Kraken Mount and ShadowMountPlus
# PERTURBED: conflict_rows keeps one row per direction -> X2 two entries that name each other make one row
# PERTURBED: conflict_rows' unknown-entry refusal removed -> X3 a conflict with no entry of the catalogue is refused
# PERTURBED: conflict_rows' same-stem refusal removed -> X4 a conflict between two projects of one stem is refused
# PERTURBED: installer_rows reads version_file instead of installs -> I2 an entry with installs and no version_file is an installer, and the reverse is not
# PERTURBED: version_file_rows' path check removed -> I3 a version_file no console would open is refused
# PERTURBED: PAYLOAD_INSTALLERS left out of the header -> I1 the header carries the two tables, Y2 the console's own pl_place_max gives BrowserPS5 160 MiB
# PERTURBED: protected_folders' rom_homes left out (gen_payload_catalog, in this process) -> G1 the table is every data_dirs, app_root and rom_homes of curated.json
# PERTURBED: PAYLOAD_PACK_PROTECT written without its NAME: part -> G1 the table is every data_dirs (as NAME:/path) ...
# PERTURBED: bin_rows counts an app's .bin extra -> N1 PAYLOAD_BINS is exactly ps4debug-NG
# PERTURBED: bin_rows counts placed and local_only payloads -> N2 a placed and a local_only .bin make no row
# PERTURBED: bin_rows' needle-in-another's-name refusal removed -> N3 two .bin payloads a console would mix up are refused
# PERTURBED: bin_rows' file_as check removed -> N4 a file_as that is not one plain .bin name is refused
# PERTURBED: known_rows gives a .bin record to both consoles -> N5 a .bin build --learn recorded is named on the PS4 only
# PERTURBED: known_rows takes any .bin of the project (needle not asked) -> N5 ...and only the catalogued payload's file
# PERTURBED: learn_from_releases takes every .bin -> N6 --learn records a .bin payload's release file and no other .bin
# PERTURBED: learn_from_releases skips every .bin (3.99.5) -> N6 --learn records a .bin payload's release file
# PERTURBED: learn_targets asks an .elf with a file_as by its stem alone -> N7 --learn records every release of the PS5 Linux loader
# PERTURBED: known_rows gives an .elf with a file_as its asset's own stem -> N8 PAYLOAD_KNOWN names the PS5 Linux loader's builds under the stem they land as
# PERTURBED: _elf_file_as takes every entry with a needle -> N7 ...and an entry without a file_as by its stem alone
# PERTURBED: the PS5 Linux loader's two newest builds taken out of known-versions.json (the file itself, then put back) -> N9 known-versions.json names the newest release's file of every payload, H3 payload_versions.h on disk is what the generator writes
# PERTURBED: check_bundle returns at once -> L1 an embedded local_only payload is refused (by its entry and by its bytes), L2 an embedded game item and an embedded HTTP-only port are refused
# PERTURBED: check_bundle does not read the bytes -> L1 an embedded local_only payload is refused by its bytes under another payload's name
# PERTURBED: versions_header does not call check_bundle -> L3 no header is made from a bundle that embeds one
# PERTURBED: wanted() copies a local_only payload when no header can be read -> L4 a local_only payload in the folder is never copied
# PERTURBED: wanted() does not read the bytes -> L4 a local_only payload renamed after an embedded one is never copied
# PERTURBED: the PS5's bundle header gains a row for a 4.0.0 payload (a copy of it, in this process) -> L5 the bundles hold exactly the payloads they held before 4.0.0
# PERTURBED: check_bundle lets every game item in -> L2 an embedded game item is refused, L3 no header is made from a bundle that embeds one
# PERTURBED: check_bundle refuses every game item again -> L6 the one the catalogue says this app carries is embedded, and refused when its entry does not say so
# PERTURBED: check_bundle does not miss a carried payload the bundle leaves out -> L6 ...and a bundle without it is refused
# PERTURBED: check_bundle lets a payload the exe alone carries be embedded (4.0.3) -> L6 a bundle that embeds what the exe alone carries is refused
# PERTURBED: check_bundle does not hold PAYLOAD_BESIDE to the catalogue -> L7 a file or a folder the header puts elsewhere, leaves out or makes unasked is refused
# PERTURBED: known_rows gives a build of no project to both consoles -> K4 a build nobody publishes is named on its own console only
# PERTURBED: known_rows ignores a record's own file_as (4.0.3) -> K5 every build of a payload loaded once per boot is rowed under that stem on the PS5 (Kstuff-ng-p2k under kstuff)
# PERTURBED: hyperhen's `conflicts` taken out of curated.json, the header made again -> X1 PAYLOAD_CONFLICTS is exactly HyperHEN and OnionHEN, Kraken Mount and ShadowMountPlus (4.0.4: and OmniPad CE and OmniPad PS5)
# PERTURBED: (4.0.4) nexhen's `conflicts` taken out of a copy of curated.json, S.conflict_rows asked again -> its two rows gone, so X1 PAYLOAD_CONFLICTS is exactly ... nexHEN and each of the other two enablers
# PERTURBED: PAYLOAD_PORTS_PROBE not defined -> Q1 the header announces the probe field, Y2 the console's own pl_port_is_http says so
# PERTURBED: PAYLOAD_BINS' file_as and asset swapped -> N1 PAYLOAD_BINS is exactly ps4debug-NG, Y3 the PS4's own p4_file_as and p4_bin_catalogued answer from it
# PERTURBED: server.c's pl_conflict_scan without pl_loaded_once -> Y2 the two homebrew enablers by the record of their start
import copy
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOOL = os.path.join(HERE, "sync_payload_bins.py")
TOOL_REL = "tools/sync_payload_bins.py"
# companion code is imported by the tool this loads: in test mode, with a temporary config, before that
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(tempfile.gettempdir(), "pms-payproj-%d" % os.getpid(), "config.json")
for _k in ("PMS_PAYLOAD_SRC", "PMS_SYSTEM_DRIVE", "PMS_ALLOW_MIGRATION"):
    os.environ.pop(_k, None)

# --------------------------------------------------------------------------------------------- #
# The perturbations: (old text, new text) pairs in tools/sync_payload_bins.py, each of which must  #
# occur exactly once, and the checks each must turn red. Applied in memory; the file is never     #
# written.                                                                                        #
# --------------------------------------------------------------------------------------------- #
PERTURB = {
    "known-from-blank": [('out.append((stem, low_h, ver, _from_name(rec.get("from"), names)))',
                          'out.append((stem, low_h, ver, ""))')],
    "bundle-from-fallback": [('frm = next(iter(repos)) if len(repos) == 1 else ""', 'frm = ""')],
    "no-canonical-spelling": [("    r = names.get(r.lower(), r)\n", "")],
    "single-project-family": [("        if len(projects) < 2:\n            continue\n", "")],
    "no-marker-check": [("if not isinstance(mark, str) or not mark.strip() or _c_str(mark) is None:",
                         "if False:")],
    "no-substring-check": [("if a is not b and a[2] in b[2]:", "if False and a is not b and a[2] in b[2]:")],
    "no-same-project-check": [("if len(set(froms)) != len(froms):", "if False:")],
    "no-repo-check": [("            if not frm:\n                raise ValueError(\"%s: %r shares the stem",
                       "            if False:\n                raise ValueError(\"%s: %r shares the stem")],
    "no-repo-fallback": [("    repo = str(row.get(\"repo\") or \"\").strip().lower()\n"
                          "    if not repo or not row.get(\"curated\"):",
                          "    repo = \"\"\n    if not repo or not row.get(\"curated\"):")],
    "placed-counts": [("        if it.get(\"place\") or it.get(\"shape\") == \"file\":\n            continue\n"
                       "        stem = P.item_stem(it)\n        key = _entry_key(it, pays)\n",
                       "        stem = P.item_stem(it)\n        key = _entry_key(it, pays)\n")],
    "catalogue-only": [("    by_stem = {}\n    for it in _sources(plat, items, cur):",
                        "    by_stem = {}\n    for it in [i for i in (_catalog_items() if items is None "
                        "else items) if _plat_of(i) == plat]:")],
    "no-embedded-check": [("    fam = {}\n    for s, f, m in prows:", "    return\n    fam = {}\n    for s, f, m in prows:")],
    "one-marker-check-off": [("        if len(hits) != 1:\n", "        if len(hits) == 99:\n")],
    "no-sha-vs-marker": [("        if kf and kf != hits[0]:", "        if False:")],
    "no-projects-table": [("    lines += body or ['  { \"\", \"\", \"\" },']\n    lines += [\"};\", _count(\"PAYLOAD_PROJECTS\"),",
                           "    lines = lines[:-2]\n    lines += [")],
    "known-decl-3": [("\"const char *from; } PAYLOAD_KNOWN[] __attribute__((unused)) = {\")",
                      "\"} PAYLOAD_KNOWN[] __attribute__((unused)) = {\")"),
                     ("body.append('  { \"%s\", \"%s\", \"%s\", \"%s\" },' % (cs, h, cv, _c_str(frm) or \"\"))",
                      "body.append('  { \"%s\", \"%s\", \"%s\" },' % (cs, h, cv))")],
    "head-reworded": [('HEAD = "/* generated by tools/sync_payload_bins.py from the catalogue - do not edit */"',
                       'HEAD = "/* generated by tools/sync_payload_bins.py from the catalogue - DO NOT EDIT */"')],
    "empty-row-names-a-stem": [("    lines += body or ['  { \"\", \"\", \"\" },']\n    lines += [\"};\", _count(\"PAYLOAD_PROJECTS\"),",
                                "    lines += body or ['  { \"kstuff\", \"\", \"\" },']\n    lines += [\"};\", _count(\"PAYLOAD_PROJECTS\"),")],
    "family-mixes-consoles": [("    for it in _sources(plat, items, cur):\n        if it.get(\"kind\") != \"payload\" or _plat_of(it) != plat:\n",
                               "    for it in _sources(\"PS5\", items, cur) + _sources(\"PS4\", items, cur):\n"
                               "        if it.get(\"kind\") != \"payload\":\n")],
    "project-count-case-sensitive": [('projects = set(str(pays[k].get("repo") or "").strip().lower() or ("\\0" + k) for k in keys)',
                                      'projects = set(str(pays[k].get("repo") or "").strip() or ("\\0" + k) for k in keys)')],
    "marker-search-inverted": [('hits = [f for f, m in fam[st] if m.encode("ascii") in blob]',
                                'hits = [f for f, m in fam[st] if m.encode("ascii") not in blob]')],
    "markers-upper-case": [("body.append('  { \"%s\", \"%s\", \"%s\" },' % (_c_str(st), _c_str(frm), _c_str(mk)))",
                            "body.append('  { \"%s\", \"%s\", \"%s\" },' % (_c_str(st), _c_str(frm), _c_str(mk).upper()))")],
    "check-compare-always-equal": [("        if have == text:\n            continue\n",
                                    "        if True:\n            continue\n")],
    # ---- 4.0.0: the tables of E7.14
    "policy-first-letter": [("    return POLICY_LETTERS[word]\n", "    return word[0]\n")],
    "policy-unknown-word": [("    if said and said not in POLICY_LETTERS:\n", "    if False:\n")],
    "policy-read-as-another": [("    if said and word != said and ", "    if False and said and ")],
    "policy-self-update-s": [('"self-update": "u"}', '"self-update": "s"}')],
    "local-only-no-policy-row": [("    for key, c in sorted(local_only_entries(cur).items()):\n"
                                  "        if P.curated_serves(c, plat):\n            r = dict(",
                                  "    for key, c in []:\n        if P.curated_serves(c, plat):\n"
                                  "            r = dict(")],
    "ports-probe-blank": [("    return sorted((s, p, pr) for s, (p, pr) in want.items()",
                           "    return sorted((s, p, \"\") for s, (p, pr) in want.items()")],
    "ports-unknown-probe": [("        if probe not in PROBES:\n", "        if False:\n")],
    "ports-no-udp": [("                or (str(it.get(\"layer\") or \"\") == \"jailbreak\" and probe != \"udp\")\n",
                      "                or str(it.get(\"layer\") or \"\") == \"jailbreak\" or probe == \"udp\"\n")],
    "ports-any-jailbreak": [("                or (str(it.get(\"layer\") or \"\") == \"jailbreak\" and probe != \"udp\")\n", "")],
    "ports-debugger-tcp": [("NEVER_PORTS = (744, 755, 3232, ", "NEVER_PORTS = (")],
    "ports-two-ways": [("        if stem in want and want[stem] != (port, probe):\n",
                        "        if stem in want and want[stem][0] != port:\n")],
    "ports-no-define": [('                  "#define PAYLOAD_PORTS_PROBE 1"]\n', "                  ]\n")],
    "conflicts-of-games": [('        named = c.get("conflicts")\n',
                            '        named = (c.get("conflicts") or []) + ((c.get("game") or {}).get("conflicts") '
                            'or []) or None\n')],
    "conflicts-both-ways": [("            pairs.setdefault(frozenset((a, b)), (a, b))\n",
                             "            pairs[(a, b)] = (a, b)\n")],
    "conflicts-unknown-entry": [("            if o not in ids:\n", "            if False:\n")],
    "conflicts-same-stem": [("            if a == b:\n", "            if False:\n")],
    "installers-by-version-file": [('if c.get("installs") and k in stems', 'if c.get("version_file") and k in stems')],
    "version-file-any-path": [('        if not isinstance(path, str) or not path.startswith("/") or ".." in path '
                               'or _c_str(path) is None:\n', "        if False:\n")],
    "no-installers-table": [('        lines += _table("PAYLOAD_INSTALLERS", INSTALLERS_DECL,\n',
                             '        _ = _table("PAYLOAD_INSTALLERS", INSTALLERS_DECL,\n')],
    "protect-no-name": [("""        lines += ['  "%s",' % _c_str(x) for x in protect_rows(plat, cur)]""",
                         """        lines += ['  "%s",' % _c_str(x[x.index("/"):]) for x in protect_rows(plat, cur)]""")],
    "bins-from-extras": [("    for i, a in enumerate(out):\n        for j, b in enumerate(out):\n",
                          "    for c in (cur.get(\"homebrews\") or {}).values():\n"
                          "        for x in (c.get(\"extras\") or []):\n"
                          "            if x.get(\"ext\") == \".bin\":\n"
                          "                out.append((c[\"repo\"], x[\"asset\"], \"\"))\n"
                          "    for i, a in enumerate(out):\n        for j, b in enumerate(out):\n")],
    "bins-placed-and-local": [('.lower() != ".bin" or c.get("place") or c.get("local_only"):', '.lower() != ".bin":')],
    "bins-needle-in-another": [("            if i != j and (a[1].lower() in b[1].lower()",
                                "            if False and (a[1].lower() in b[1].lower()")],
    "bins-any-file-as": [('        if fa and (not fa.lower().endswith(".bin")', '        if False and (not fa.lower().endswith(".bin")')],
    "bins-swapped": [("        out.append((frm, needle, fa))\n", "        out.append((frm, fa or needle, needle))\n")],
    "known-bin-both": [("    bins = bin_rows(plat, cur)\n", '    bins = bin_rows("PS4", cur)\n')],
    "known-bin-any": [("if f.lower() == repo and a.lower() in low]", "if f.lower() == repo]")],
    "learn-every-bin": [('                if not any(n in low for n in want.get("bins") or ()):\n', "                if False:\n")],
    "learn-no-bin": [('                if not any(n in low for n in want.get("bins") or ()):\n', "                if True:\n")],
    "learn-file-as-by-stem": [('["needles"].add(fa[0])\n', '["needles"].update(())\n')],
    "known-file-as-own-stem": [("                helper_stem[(repo, fa[0])] = fa[1]\n", "                pass\n")],
    "file-as-everything": [('            or not fa.lower().endswith(".elf")):\n', "            or False):\n")],
    # (4.0.3: check_bundle reads built_in_names - what this console's own build embeds - since the exe alone carries Leonida)
    "bundle-check-off": [("    local, carried = local_only_entries(cur), built_in_names(plat, cur)\n",
                          "    return\n    local, carried = local_only_entries(cur), built_in_names(plat, cur)\n")],
    "bundle-check-names-only": [('(local_only_bytes(path, plat, local) if os.path.isfile(path) else "")', '""')],
    "bundle-check-not-called": [("    check_bundle(plat, cur)\n", "")],
    "wanted-copies-local": [("                if mine:\n", "                if False:\n")],
    "retired-no-rows": [("    for key, c in sorted(retired_entries(cur).items()):\n", "    for key, c in []:\n")],
    "retired-table-empty": [("    return [(st, frm) for st, frm, _m in prows if frm in gone]\n", "    return []\n")],
    "retired-everybody": [("    return [(st, frm) for st, frm, _m in prows if frm in gone]\n",
                           "    return [(st, frm) for st, frm, _m in prows]\n")],
    "wanted-by-name": [('            cat[(it["platform"], str(it["path"]).lower())] = it["id"]\n',
                        '            cat[(it["platform"], str(it["path"]).lower().rsplit("/", 1)[-1])] = it["id"]\n'),
                       ('ident = cat.get((plat, rel))', 'ident = cat.get((plat, f))')],
    "wanted-retired": [("                    mine = local_only_bytes(os.path.join(dp, f), plat, gone)\n", "                    pass\n")],
    "bundle-any-marker": [('        if c.get("marker") and os.path.isfile(path) and not', '        if False and not')],
    "bundle-retired": [('        if c.get("retired"):\n            raise', '        if False:\n            raise')],
    "wanted-names-only": [("ident if ident in local else local_only_bytes(os.path.join(dp, f), plat, local)",
                           "ident if ident in local else None")],
    "bundle-any-game": [('if isinstance(c.get("game"), dict) and key + ".elf" not in carried:', "if False:")],
    "bundle-no-game": [('if isinstance(c.get("game"), dict) and key + ".elf" not in carried:',
                        'if isinstance(c.get("game"), dict):')],
    "bundle-carried-left-out": [('        if "payloads/" + name not in held:\n', "        if False:\n")],
    "bundle-exe-only-embedded": [('        if name not in carried and "payloads/" + name in held:\n', "        if False:\n")],
    "beside-not-checked": [("    if there != want:\n", "    if False:\n")],
    "known-no-project-both": [("        if not repo and P.proc_stem(asset) not in own_stems:\n", "        if False:\n")],
    "known-file-as-ignored": [("        stem = stem or _record_stem(rec) or P.proc_stem(asset)\n",
                               "        stem = stem or P.proc_stem(asset)\n")],
    # ---- a copy of an input instead of the tool's text: see PERTURB_INPUT
    "protect-no-rom-homes": [],
    "bundle-gains-a-row": [],
}
EXPECT_RED = {
    "known-from-blank": ["K1"], "bundle-from-fallback": ["K2"], "no-canonical-spelling": ["K3"],
    "single-project-family": ["F1", "R0"], "no-marker-check": ["R1"], "no-substring-check": ["R2"],
    "no-same-project-check": ["R3"], "no-repo-check": ["R4"], "no-repo-fallback": ["R5"],
    "placed-counts": ["F4"], "catalogue-only": ["F3"], "no-embedded-check": ["E1", "E2"],
    "one-marker-check-off": ["E1"], "no-sha-vs-marker": ["E2"], "no-projects-table": ["H2"],
    "known-decl-3": ["H1", "C1"], "head-reworded": ["H3"], "empty-row-names-a-stem": ["F2", "C2"],
    "family-mixes-consoles": ["F5"], "project-count-case-sensitive": ["R6"],
    "marker-search-inverted": ["E0"], "markers-upper-case": ["C1"],
    "check-compare-always-equal": ["D1"],
    "policy-first-letter": ["W1", "Y1", "Y2"], "policy-unknown-word": ["W3"],
    "policy-read-as-another": ["W4"], "policy-self-update-s": ["W1", "Y1"],
    "local-only-no-policy-row": ["W2"],
    "ports-probe-blank": ["Q1", "Y2"], "ports-unknown-probe": ["Q2"], "ports-two-ways": ["Q3"],
    "ports-no-define": ["Q1", "Y2"], "ports-no-udp": ["Q1", "Q4", "Y2"], "ports-any-jailbreak": ["Q4"],
    "ports-debugger-tcp": ["Q4"],
    "conflicts-of-games": ["X1"], "conflicts-both-ways": ["X2"], "conflicts-unknown-entry": ["X3"],
    "conflicts-same-stem": ["X4"],
    "installers-by-version-file": ["I2"], "version-file-any-path": ["I3"], "no-installers-table": ["I1", "Y2"],
    "protect-no-name": ["G1"], "protect-no-rom-homes": ["G1"],
    "bins-from-extras": ["N1"], "bins-placed-and-local": ["N2"], "bins-needle-in-another": ["N3"],
    "bins-any-file-as": ["N4"], "bins-swapped": ["N1", "Y3"],
    "known-bin-both": ["N5"], "known-bin-any": ["N5"], "learn-every-bin": ["N6"], "learn-no-bin": ["N6"],
    "learn-file-as-by-stem": ["N7"], "known-file-as-own-stem": ["N8"], "file-as-everything": ["N7"],
    "retired-no-rows": ["F3", "T1"], "retired-table-empty": ["T1"], "retired-everybody": ["T1"],
    "wanted-by-name": ["T3"], "wanted-retired": ["T3"], "bundle-any-marker": ["T2"], "bundle-retired": ["T2"],
    "bundle-check-off": ["L1", "L2", "L3", "T2"], "bundle-check-names-only": ["L1"], "bundle-check-not-called": ["L3"],
    "wanted-copies-local": ["L4"], "wanted-names-only": ["L4"], "bundle-gains-a-row": ["L5"],
    "bundle-any-game": ["L2", "L3"], "bundle-no-game": ["L6"], "bundle-carried-left-out": ["L6"],
    "bundle-exe-only-embedded": ["L6"],
    "known-no-project-both": ["K4"], "beside-not-checked": ["L7"], "known-file-as-ignored": ["K5"],
}
# Checks that need WSL's C compiler, or the real Kstuff-NG files: a perturbation cannot turn a
# skipped check red, so the summary says which were skipped instead of calling them "not red".
C_CHECKS = ("C1", "C2", "B2", "Y1", "Y2", "Y3")


def perturb_input(pert, S):
    """The two perturbations that change what the tool READS, in this process only."""
    if pert == "protect-no-rom-homes":
        real = S.G._entries
        S.G._entries = lambda cur: [(g, k, dict(c, rom_homes=None)) for g, k, c in real(cur)]
    if pert == "bundle-gains-a-row":
        real = S.bundle_rows
        S.bundle_rows = lambda plat: (real(plat) or []) + (
            [("vi-patch.elf", "payloads/vi-patch.elf")] if plat == "PS5" else [])


def load_tool(pert=""):
    """tools/sync_payload_bins.py as a fresh module - from its perturbed text when asked."""
    if pert and pert not in PERTURB:
        raise SystemExit("unknown perturbation %r (known: %s)" % (pert, ", ".join(sorted(PERTURB))))
    with io.open(TOOL, encoding="utf-8") as f:
        src = f.read()
    for old, new in PERTURB.get(pert, []):
        n = src.count(old)
        if n != 1:
            raise SystemExit("PERTURB-MISS %s: its text occurs %d times in %s, not once: %r"
                             % (pert, n, TOOL_REL, old[:80]))
        src = src.replace(old, new)
    mod = types.ModuleType("pms_test_spb_%s" % (pert or "real").replace("-", "_"))
    mod.__file__ = TOOL
    exec(compile(src, TOOL, "exec"), mod.__dict__)
    perturb_input(pert, mod)
    return mod


FAILS, PASSED, SKIPPED = [], [], []


def ok(tag, cond, what, detail=""):
    (PASSED if cond else FAILS).append(tag)
    print("%s  %-3s %s%s" % ("PASS" if cond else "FAIL", tag, what,
                             ("  [%s]" % str(detail)[:300]) if (detail and not cond) else ""))
    return bool(cond)


def skip(tag, why):
    SKIPPED.append(tag)
    print("SKIP  %-3s %s" % (tag, why))


def attempt(fn):
    """(value, "") when fn returns, (None, refusal text) when it raises ValueError, (None,
    "(not a refusal: ...)") on any other exception - a crash is never mistaken for a refusal."""
    try:
        return fn(), ""
    except ValueError as e:
        return None, str(e)
    except Exception as e:                 # noqa: BLE001
        return None, "(not a refusal: %r)" % (e,)


def refusal(fn):
    return attempt(fn)[1]


def hblock(txt, name):
    """The stripped row lines of one table in a header text, or None when it has no such table."""
    at = (txt or "").find(" %s[]" % name)
    if at < 0:
        return None
    body = txt[txt.index("{", txt.index("=", at)) + 1:]
    return [ln.strip() for ln in body[:body.index("\n};")].split("\n") if ln.strip()]


ROW4 = re.compile(r'^\{ "([^"]+)", "([0-9a-f]{64})", "([^"]+)", "([^"]*)" \},$')
ROW2 = re.compile(r'^\{ "([^"]*)", "([^"]*)" \},$')
ROW3P = re.compile(r'^\{ "([^"]*)", "([^"]*)", "((?:[^"\\]|\\.)*)" \},$')


def _write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "wb") as f:
        f.write(data)


def synthetic_bundle(folder, rows):
    """A bundle header of the shape tools/sync_payload_bins.py reads, in `folder`, with one
    (name, file, bytes) per row and each file written under payloads/. Returns the header's path."""
    lines = ["/* synthetic bundle written by tools/test_payload_projects.py */",
             "#define PB_INCBIN(sym, file) /* nothing */"]
    table = []
    for i, (name, fname, blob) in enumerate(rows):
        sym = "pb_t%d" % i
        _write(os.path.join(folder, "payloads", fname), blob)
        lines.append('PB_INCBIN(%s, "payloads/%s")' % (sym, fname))
        table.append('  { "%s", "%s", 0, 0, 0, %s, %s_end },' % (name, fname, sym, sym))
    lines += ["static const struct pb_row PB_ROWS[] = {"] + table + ["};"]
    path = os.path.join(folder, "payload_bundle.h")
    _write(path, ("\n".join(lines) + "\n").encode("ascii"))
    return path


# --------------------------------------------------------------------------------------------- #
# The C harness: the header as each console compiles it, 3.99.5's lookup and D2's.              #
# --------------------------------------------------------------------------------------------- #
C_HARNESS = r'''
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "%(header)s"

/* 3.99.5's lookup, as both servers read PAYLOAD_KNOWN: stem, sha256 and version, by name */
static const char *known_v(const char *sha) {
    for (int i = 0; i < PAYLOAD_KNOWN_COUNT; i++)
        if (PAYLOAD_KNOWN[i].sha256 && !strcmp(PAYLOAD_KNOWN[i].sha256, sha)) return PAYLOAD_KNOWN[i].version;
    return "";
}

#ifdef PAYLOAD_PROJECTS_COUNT
/* D2's naming of a copy of a family stem: its sha's known `from`, else the ONE marker found */
static int is_family(const char *stem) {
    for (int i = 0; i < PAYLOAD_PROJECTS_COUNT; i++)
        if (PAYLOAD_PROJECTS[i].stem[0] && !strcmp(PAYLOAD_PROJECTS[i].stem, stem)) return 1;
    return 0;
}
static int has(const unsigned char *b, size_t n, const char *m) {
    size_t l = strlen(m);
    if (!l || l > n) return 0;
    for (size_t i = 0; i + l <= n; i++) if (!memcmp(b + i, m, l)) return 1;
    return 0;
}
static const char *project_of(const char *stem, const char *sha, const unsigned char *b, size_t n) {
    if (!is_family(stem)) return "-";
    for (int i = 0; i < PAYLOAD_KNOWN_COUNT; i++)
        if (!strcmp(PAYLOAD_KNOWN[i].sha256, sha) && PAYLOAD_KNOWN[i].from[0]) return PAYLOAD_KNOWN[i].from;
    const char *hit = ""; int hits = 0;
    for (int i = 0; i < PAYLOAD_PROJECTS_COUNT; i++)
        if (!strcmp(PAYLOAD_PROJECTS[i].stem, stem) && has(b, n, PAYLOAD_PROJECTS[i].marker)) { hit = PAYLOAD_PROJECTS[i].from; hits++; }
    return hits == 1 ? hit : "";
}
#endif

int main(int argc, char **argv) {
#ifndef PAYLOAD_PROJECTS_COUNT
    (void)argc; (void)argv;
    printf("NO-PROJECTS\n");
    return 3;
#else
    int fam = 0;
    for (int i = 0; i < PAYLOAD_PROJECTS_COUNT; i++) if (PAYLOAD_PROJECTS[i].stem[0]) fam++;
    printf("projects=%%d\n", fam);
    printf("known_v=%%s\n", argc > 1 ? known_v(argv[1]) : "");
    for (int a = 2; a + 3 < argc; a += 4) {
        const char *label = argv[a], *stem = argv[a + 1], *sha = argv[a + 2], *path = argv[a + 3];
        FILE *f = fopen(path, "rb");
        unsigned char *buf = NULL; size_t n = 0;
        if (f) { fseek(f, 0, SEEK_END); n = (size_t)ftell(f); fseek(f, 0, SEEK_SET);
                 buf = malloc(n ? n : 1); if (buf && fread(buf, 1, n, f) != n) n = 0; fclose(f); }
        printf("case %%s -> [%%s]\n", label, project_of(stem, sha, buf ? buf : (unsigned char *)"", n));
        free(buf);
    }
    return 0;
#endif
}
'''


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def _sq(s):
    return "'" + str(s).replace("'", "'\\''") + "'"


_RUNS = [0]


def run_c(header_path, tmp, known_sha, cases):
    """Compile the harness against one header in WSL (cc -std=c99 -Wall -Wextra -Werror), run it with
    (label, stem, sha, file) cases, remove the program. Returns (compiled and ran, output)."""
    _RUNS[0] += 1
    c = os.path.join(tmp, "harness_%d.c" % _RUNS[0])
    with io.open(c, "w", encoding="utf-8", newline="\n") as f:
        f.write(C_HARNESS % {"header": wsl_path(header_path)})
    exe = "/tmp/pms-pp-%d-%d" % (os.getpid(), _RUNS[0])
    args = " ".join(_sq(a) for a in [known_sha] + [x for lb, st, sh, p in cases
                                                    for x in (lb, st, sh, wsl_path(p))])
    cmd = ("cc -std=c99 -Wall -Wextra -Werror -o %s %s && %s %s; rc=$?; rm -f %s; echo \"@@rc=$rc\""
           % (exe, _sq(wsl_path(c)), exe, args, exe))
    r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=300)
    out = (r.stdout or "") + (r.stderr or "")
    return "@@rc=0" in out, out


# --------------------------------------------------------------------------------------------- #
# The consoles' own readers of the 4.0.0 tables, lifted as they stand                             #
# --------------------------------------------------------------------------------------------- #
PS5_SERVER = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
PS4_SERVER = os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")
SHARED = os.path.join(ROOT, "shared")


def lift(text, start):
    """The source from the one line that starts with `start` to the end of that function ("\n}\n")."""
    at = [m.start() for m in re.finditer("^" + re.escape(start), text, re.M)]
    if len(at) != 1:
        raise ValueError("%r is there %d times" % (start, len(at)))
    end = text.index("\n}\n", at[0])
    return text[at[0]:end + 3]


def lift_span(text, start, last):
    """The source from the one line that starts with `start` to the end of the function `last`."""
    at = text.index(start)
    return text[at:text.index("\n}\n", text.index(last, at)) + 3]


# PS5: the installer cap, the port and how it is asked, the run-once rule, the conflict scan and the list
# a pack is kept away from. What they call beside the tables is stood in for: who runs is the test's word.
PS5_HEAD = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include "%(shared)s/pms_keep.h"
#include "%(header)s"
static const char *g_running = "", *g_autoload = "", *g_record = "";
static void pl_run_stem(const char *stem, char *out, size_t osz) { snprintf(out, osz, "%%s", stem); }
static int pl_running_evidence(const char *stem, const char *run, int *pid_seen) {
    (void)run; if (pid_seen) *pid_seen = 0; return !strcmp(stem, g_running);
}
static int pl_loaded_once(const char *stem) { return pms_once_per_boot(stem) && !strcmp(stem, g_record); }
static int pl_stem_autoloaded(const char *stem) { return !strcmp(stem, g_autoload); }
'''
PS5_MAIN = r'''
int main(void) {
    static const char *const WORDS[] = { "restart", "stage", "manual", "run-once", "self-update" };
    static const char CH[] = { %(chars)s };
    char o[64];
    for (int i = 0; i < 5; i++) printf("word %%s %%s\n", WORDS[i], pms_policy_word(CH[i]));
    printf("max %%lld %%lld\n", pl_place_max("browserps5") >> 20, pl_place_max("kstuff") >> 20);
    printf("port kraken %%d http %%d, omnipad %%d http %%d, ftpsrv %%d\n", pl_port_of_stem("kraken-mount"),
           pl_port_is_http("kraken-mount"), pl_port_of_stem("omnipad"), pl_port_is_http("omnipad"),
           pl_port_of_stem("ftpsrv"));
    printf("ps5debug-ng %%d by %%s, omnipad by '%%s', nobody by '%%s'\n", pl_port_of_stem("ps5debug-ng"),
           pl_port_probe("ps5debug-ng"), pl_port_probe("omnipad"), pl_port_probe(NULL));
    printf("runonce webkit %%d pldmgr %%d browserps5 %%d\n", pl_stem_run_once("webkit-autoloader-installer"),
           pl_stem_run_once("pldmgr"), pl_stem_run_once("browserps5"));
    g_running = "shadowmountplus";
    printf("conflict kraken beside smp %%d", pl_conflict_running("kraken-mount", o, sizeof(o)));
    printf(" (%%s)\n", o);
    g_running = "kraken-mount";
    printf("conflict smp beside kraken %%d", pl_conflict_running("shadowmountplus", o, sizeof(o)));
    printf(" (%%s)\n", o);
    printf("conflict vi-patch beside kraken %%d\n", pl_conflict_running("vi-patch", o, sizeof(o)));
    g_running = "gtavi.unlockfps";
    printf("conflict vi-patch beside gtavi %%d\n", pl_conflict_running("vi-patch", o, sizeof(o)));
    g_running = ""; g_autoload = "kraken-mount";
    printf("conflict smp at boot %%d, pressed %%d\n", pl_conflict_at_boot("shadowmountplus", o, sizeof(o)),
           pl_conflict_running("shadowmountplus", o, sizeof(o)));
    g_autoload = ""; g_record = "hyperhen";
    printf("conflict onionhen beside hyperhen's record %%d", pl_conflict_running("onionhen", o, sizeof(o)));
    printf(" (%%s)\n", o);
    g_record = "onionhen";
    printf("conflict hyperhen beside onionhen's record %%d", pl_conflict_running("hyperhen", o, sizeof(o)));
    printf(" (%%s)\n", o);
    g_record = "shadowmountplus";
    printf("conflict kraken beside smp's record %%d\n", pl_conflict_running("kraken-mount", o, sizeof(o)));
    for (int i = 0; i < PAYLOAD_VERSION_FILES_COUNT; i++)
        printf("vfile %%s %%s\n", PAYLOAD_VERSION_FILES[i].stem, PAYLOAD_VERSION_FILES[i].path);
    printf("protect %%s\n", pl_pack_protect());
    return 0;
}
'''
PS4_HEAD = r'''
#include <stdio.h>
#include <string.h>
#include <strings.h>
#include "%(header)s"
static int path_ext_is(const char *path, const char *ext) {
    size_t n = strlen(path), m = strlen(ext);
    return n >= m && !strcasecmp(path + n - m, ext);
}
'''
PS4_MAIN = r'''
static void one(const char *name) {
    char o[200];
    p4_file_as(name, o, sizeof(o));
    printf("as %%s -> %%s\n", name, o);
}
static void cat(const char *url, const char *name) { printf("cat %%d %%s\n", p4_bin_catalogued(url, name), url); }
int main(void) {
    one("ps4debug-ng_v1.3.4_release_2026-11-05.bin"); one("PS4DEBUG-NG.BIN"); one("onefamily.bin"); one("ps4debug-ng.elf");
    cat("https://github.com/Pharaoh2k/ps4debug-NG/releases/download/1.3.4/ps4debug-ng_v1.3.4_release_2026-11-05.bin", "ps4debug-ng.bin");
    cat("https://github.com/Evil/ps4debug-NG/releases/download/1/ps4debug-ng.bin", "ps4debug-ng.bin");
    cat("https://github.com/ChiricoG/OneFamily/releases/download/v1.2.3/onefamily.bin", "onefamily.bin");
    return 0;
}
'''


def build_c(text, tmp, tag):
    """Compile one program in WSL with every warning an error, run it, remove it: (ran, output)."""
    c = os.path.join(tmp, "lifted_%s.c" % tag)
    with io.open(c, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    exe = "/tmp/pms-ppl-%d-%s" % (os.getpid(), tag)
    cmd = ("cc -std=gnu11 -O1 -Wall -Wextra -Werror -Wno-unused-function -o %s %s -lpthread && %s; rc=$?; rm -f %s; "
           "echo \"@@rc=$rc\"" % (exe, _sq(wsl_path(c)), exe, exe))
    r = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=300)
    out = (r.stdout or "") + (r.stderr or "")
    return "@@rc=0" in out, out


def lifted_ps5(header, chars):
    with io.open(PS5_SERVER, encoding="utf-8") as f:
        t = f.read()
    parts = [lift_span(t, "#define PLACE_MAX_BYTES ", "static int pl_stem_installs("),
             lift(t, "static long long pl_place_max("), lift(t, "static int pl_port_of_stem("),
             lift(t, "static const char *pl_port_probe("), lift(t, "static int pl_port_is_http("),
             lift(t, "static int pl_stem_run_once("),
             lift(t, "static int pl_conflict_scan("), lift(t, "static int pl_conflict_running("),
             lift(t, "static int pl_conflict_at_boot("),
             re.search(r"^#define PL_PACK_PROTECT .*$", t, re.M).group(0),
             "static pthread_mutex_t g_pack_lock = PTHREAD_MUTEX_INITIALIZER;",
             lift(t, "static const char *pl_pack_protect(")]
    return (PS5_HEAD % {"shared": wsl_path(SHARED), "header": wsl_path(header)} + "\n".join(parts)
            + PS5_MAIN % {"chars": ", ".join("'%s'" % c for c in chars)})


def lifted_ps4(header):
    with io.open(PS4_SERVER, encoding="utf-8") as f:
        t = f.read()
    return (PS4_HEAD % {"header": wsl_path(header)} + lift(t, "static const char *strcasestr_local(const char *hay, "
                                                           "const char *needle) {") + "\n"
            + lift_span(t, "#ifdef PAYLOAD_BINS_COUNT\n/* The owner/repo a release url names",
                        "static int p4_bin_catalogued(") + PS4_MAIN % {})


def _ng_bins():
    """The real Kstuff-NG files PMS_NG_BINS names, or None when it is unset."""
    v = (os.environ.get("PMS_NG_BINS") or "").strip()
    if not v:
        return None
    return [p for p in (x.strip().strip('"') for x in v.split(os.pathsep)) if p]


# --------------------------------------------------------------------------------------------- #
# The checks                                                                                     #
# --------------------------------------------------------------------------------------------- #
def checks(S, tmp):
    with io.open(os.path.join(ROOT, "assets", "payloads", "known-versions.json"), encoding="utf-8") as f:
        kv = json.load(f)["versions"]
    with io.open(os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8") as f:
        cat = json.load(f)["items"]
    with io.open(os.path.join(ROOT, "assets", "payloads", "curated.json"), encoding="utf-8") as f:
        cur = json.load(f)
    pays = cur["payloads"]
    lite, ng = pays["kstuff"], pays["kstuff-ng"]
    pair = sorted([("kstuff", lite["repo"], lite["marker"]), ("kstuff", ng["repo"], ng["marker"])])
    # 4.0.2 (the firmware rule): ElKerninoStuff, a third project's kstuff for 14.xx, is named by its curated entry
    # alone (never offered or carried), and a console's table has it as the PC's family_of does.
    elk = pays["elkerninostuff"]
    trio = sorted(pair + [("kstuff", elk["repo"], elk["marker"])])

    # ---- H: the generated text, in the shape D2 names --------------------------------------------
    hdr = {}
    for plat in ("PS5", "PS4"):
        txt, err = attempt(lambda: S.versions_header(plat))
        hdr[plat] = txt or ""
        if err:
            print("  versions_header(%s) refused: %s" % (plat, err))
    rows4 = {}
    for plat in ("PS5", "PS4"):
        kb = hblock(hdr[plat], "PAYLOAD_KNOWN") or []
        m = [ROW4.match(x) for x in kb]
        rows4[plat] = [x.groups() for x in m if x]
        ok("H1", kb and all(m) and ("const char *version; const char *from; } PAYLOAD_KNOWN[]" in hdr[plat]),
           "%s: PAYLOAD_KNOWN rows are {stem, sha256, version, from}" % plat, kb[:2])
        ok("H2", hblock(hdr[plat], "PAYLOAD_PROJECTS") is not None
           and ("static const struct { const char *stem; const char *from; const char *marker; } "
                "PAYLOAD_PROJECTS[] __attribute__((unused)) = {") in hdr[plat]
           and "#define PAYLOAD_PROJECTS_COUNT ((int)(sizeof(PAYLOAD_PROJECTS)/sizeof(PAYLOAD_PROJECTS[0])))"
           in hdr[plat], "%s: the header carries PAYLOAD_PROJECTS {stem, from, marker} and its count" % plat)
        with io.open(S.VERSIONS_H[plat], encoding="utf-8", newline="") as f:
            disk = f.read()
        ok("H3", hdr[plat] and disk == hdr[plat],
           "%s: payload_versions.h on disk is what the generator writes" % plat)

    # ---- F: the family table ---------------------------------------------------------------------
    def prow(plat):
        return [ROW3P.match(x).groups() for x in (hblock(hdr[plat], "PAYLOAD_PROJECTS") or [])
                if ROW3P.match(x)]
    p5, p4 = prow("PS5"), prow("PS4")
    ok("F1", p5 == trio and lite["repo"].lower() != ng["repo"].lower(),
       "the PS5 table is exactly the kstuff family (kstuff-lite, Kstuff-NG and, 4.0.2, ElKerninoStuff): no other stem "
       "is a family", p5)
    ok("F2", p4 == [("", "", "")], "the PS4 table holds only the empty row (no PS4 family in 4.0.0)", p4)
    thin = [i for i in cat if not (i.get("kind") == "payload" and not i.get("offer"))]
    a, err = attempt(lambda: [(S.family_rows(p, thin), S.family_rows(p, cat)) for p in ("PS5", "PS4")])
    ok("F3", not err and all(x == y for x, y in a) and a[0][1],
       "the table does not depend on which payloads the build folder holds", err or a)

    # ---- K: PAYLOAD_KNOWN.from -------------------------------------------------------------------
    known = {}
    for plat in ("PS5", "PS4"):
        for s, h, v, f in rows4[plat]:
            known.setdefault(h, (s, v, f))
    # (case aside: K3 holds the spelling to the catalogue's)
    bad = [(h[:12], known[h][2], r.get("from")) for h, r in kv.items()
           if h in known and isinstance(r, dict)
           and known[h][2].lower() != str(r.get("from") or "").strip().lower()]
    named = [h for h in known if known[h][2]]
    ok("K1", known and named and not bad,
       "every PAYLOAD_KNOWN from is the from known-versions.json records for that sha", bad[:4])

    # A BUILD NOBODY PUBLISHES (4.0.0): its record names no project, and is the console's whose catalogue has the payload.
    # (...and the files published beside it are there for this app's PC half alone: no console hashes one.)
    nop = [h for h, r in kv.items() if isinstance(r, dict) and not r.get("from")]
    nob = sorted(h for h in nop if kv[h]["asset"].endswith(".elf"))
    ok("K4", len(nob) >= 3 and all([h in [r[1] for r in rows4["PS5"]], h in [r[1] for r in rows4["PS4"]]]
                                   == [h in nob, False] for h in nop) and len(nop) > len(nob)
       and all(known[h] == ("leonidaloader", kv[h]["version"], "") for h in nob if h in known),
       "a build nobody publishes is named on its own console only, under its payload's stem, with no project",
       [(h[:12], known.get(h)) for h in nop])

    # A bundle row known-versions.json does not know, on a synthetic bundle (nothing real moves it).
    k2 = os.path.join(tmp, "k2")
    blob = b"\x7fELF" + b"\0" * 60 + b"pms test payload projects K2 - bytes no release publishes\0"
    xh = hashlib.sha256(blob).hexdigest()
    saved = dict(S.BUNDLE)
    try:
        S.BUNDLE["PS5"] = synthetic_bundle(os.path.join(k2, "ps5"), [("PmsK2", "pmsk2.elf", blob)])
        S.BUNDLE["PS4"] = synthetic_bundle(os.path.join(k2, "ps4"), [])
        one = [{"kind": "payload", "platform": "PS5", "id": "pmsk2", "file": "pmsk2.elf",
                "sha256": xh, "version": "7.7.7", "repo": "PmsTest/K2-Thing"}]
        two = one + [dict(one[0], id="pmsk2b", repo="PmsTest/K2-Other")]
        r1, e1 = attempt(lambda: S.known_rows("PS5", one, kv))
        r2, e2 = attempt(lambda: S.known_rows("PS5", two, kv))
    finally:
        S.BUNDLE.clear()
        S.BUNDLE.update(saved)
    mine1 = [r for r in (r1 or []) if r[1] == xh]
    mine2 = [r for r in (r2 or []) if r[1] == xh]
    ok("K2", xh not in kv and mine1 == [("pmsk2", xh, "7.7.7", "PmsTest/K2-Thing")]
       and mine2 == [("pmsk2", xh, "7.7.7", "")],
       "a bundle row known-versions.json does not know names the repo of the ONE catalogue row with its "
       "bytes, and nothing when two rows name two projects", (e1 or mine1, e2 or mine2))
    fake_kv = {"11" * 32: {"version": "v9.9", "from": lite["repo"].swapcase(), "asset": "kstuff.elf"}}
    kr, err = attempt(lambda: S.known_rows("PS5", cat, fake_kv))
    ok("K3", not err and ("kstuff", "11" * 32, "v9.9", lite["repo"]) in kr,
       "a record whose repo differs only in case is written the catalogue's way (a C strcmp cannot miss)",
       err or [r for r in kr if r[1] == "11" * 32])

    # A BUILD OF A PAYLOAD LOADED ONCE PER BOOT IS ROWED UNDER THAT STEM ON THE PS5 (4.0.3). server.c's pl_once_by_bytes reads
    # PAYLOAD_KNOWN's stem first, and a sha recorded under any other stem is "not loaded once" there - its marker is never
    # looked at. Kstuff-ng-p2k, a fork no catalogue entry publishes, was rowed under its asset's stem (kstuff-ng-p2k), and a
    # copy would have been started beside the kstuff that runs. Every record of a project whose PS5 entry is loaded once per
    # boot, and every record whose own file_as names such a stem, sits under one.
    once = set(S.P.ONCE_PER_BOOT)
    once_repos = set(str(c.get("repo") or "").strip().lower() for c in pays.values()
                     if isinstance(c, dict) and c.get("repo") and S.P.curated_serves(c, "PS5") and S.P.item_stem(c) in once)
    p5stem = dict((h, s) for s, h, _v, _f in rows4["PS5"])
    want5 = sorted(h for h, r in kv.items() if isinstance(r, dict) and h in p5stem
                   and (str(r.get("from") or "").strip().lower() in once_repos
                        or S.P.proc_stem(str(r.get("file_as") or "")) in once))
    stray = [(h[:12], p5stem[h], kv[h].get("from")) for h in want5 if p5stem[h] not in once]
    p2k = "1f534836ca24a13cd904f239e2c197313e72277a782441e849c74e952f722b76"
    ok("K5", len(want5) >= 50 and not stray and p5stem.get(p2k) == "kstuff",
       "every build of a payload loaded once per boot is rowed under that stem on the PS5 - Kstuff-ng-p2k, a fork no entry "
       "publishes, under kstuff (4.0.3)", stray[:4] or (len(want5), p5stem.get(p2k)))

    # ---- R: families a console could not tell apart are refused ----------------------------------
    def fam(mut, plat="PS5", items=None):
        c2 = copy.deepcopy(cur)
        mut(c2["payloads"])
        saved_c = S._curated
        S._curated = lambda: c2
        try:
            return attempt(lambda: S.family_rows(plat, cat if items is None else items, c2))
        finally:
            S._curated = saved_c

    base, err0 = fam(lambda p: None)
    no_ng, err1 = fam(lambda p: (p.pop("kstuff-ng"), p.pop("elkerninostuff")))
    ok("R0", not err0 and base == trio and not err1 and no_ng == [],
       "control: the real catalogue passes, and without Kstuff-NG and ElKerninoStuff kstuff is no family",
       (err0, base, err1, no_ng))
    ok("R1", "no marker" in fam(lambda p: p["kstuff-ng"].pop("marker"))[1],
       "a member without a marker is refused (an empty marker is found in every file)")
    ok("R2", "inside the marker" in fam(lambda p: p["kstuff-ng"].__setitem__("marker", "Kstuff"))[1],
       "a member's marker inside another member's marker is refused")

    def three(p):
        p["kstuff-x"] = dict(p["kstuff-ng"], repo=ng["repo"], marker="Kstuff X build")
    ok("R3", "one project" in fam(three)[1], "two entries of one project inside a family are refused")
    ok("R4", "names no repo" in fam(lambda p: p["kstuff-ng"].__setitem__("repo", None))[1],
       "a member without a repo is refused")

    def markerless(p):
        # titled so its offer's id (the slug of the title) is NOT its key: only its repo finds it
        p["kstuff-fork"] = {"title": "Forked Build Of The Kernel Patches", "catalog": True,
                            "platform": "PS5", "port": 0, "repo": "someone/kstuff-fork", "asset": "kstuff"}
    ok("R5", "no marker" in fam(markerless)[1],
       "a markerless offer sharing the stem is refused, not left out of the family")
    same, err = fam(lambda p: (p["kstuff-ng"].__setitem__("repo", lite["repo"].swapcase()),
                               p.pop("elkerninostuff")))                 # (4.0.2: the third project out too)
    ok("R6", not err and same == [],
       "entries of one project (the same repo in any case) sharing a stem make no family", err or same)

    def ps4fam(p):
        p["fam-a"] = {"title": "A", "catalog": True, "platform": "PS4", "repo": "a/one", "asset": "famx",
                      "marker": "AAA one"}
        p["fam-b"] = {"title": "B", "catalog": True, "platform": "PS4", "repo": "b/two", "asset": "famx",
                      "marker": "BBB two"}
    f4, e4 = fam(ps4fam, "PS4")
    f5, e5 = fam(ps4fam, "PS5")
    ok("F5", not e4 and not e5 and f4 == [("famx", "a/one", "AAA one"), ("famx", "b/two", "BBB two")]
       and f5 == trio, "a synthetic PS4 family gets its rows on the PS4 only", (e4 or f4, e5 or f5))

    def placed(p):
        p["kstuff-place"] = {"title": "kstuff data", "catalog": True, "platform": "PS5", "repo": "x/placed",
                             "asset": "kstuff", "marker": "placed thing", "place": "/data/kstuff.elf"}
        p.pop("kstuff-ng")
        p.pop("elkerninostuff")                                          # (4.0.2: the third project out too)
    pl, err = fam(placed)
    ok("F4", not err and pl == [], "a placed file sharing a stem makes no family (it is never run from a slot)",
       err or pl)

    # ---- E: the copy this build embeds names one project, the same by sha and by marker -----------
    # REWRITTEN 4.0.0: the PS5 build carries Kstuff-NG in kstuff-lite's place (row kstuff, file kstuff.elf on the
    # console); the repo's copy is named after its entry, and it is that project's.
    emb = os.path.join(os.path.dirname(S.BUNDLE["PS5"]), "payloads", "kstuff-ng.elf")
    with io.open(emb, "rb") as f:
        eb = f.read()
    esha = hashlib.sha256(eb).hexdigest()
    emb_members = [frm for _s, frm, mk in trio if mk.encode("ascii") in eb]
    kr5, ek = attempt(lambda: S.known_rows("PS5", cat))
    pr5, ep = attempt(lambda: S.family_rows("PS5", cat))
    real_ok = refusal(lambda: S.check_embedded_families("PS5", pr5, kr5)) if not (ek or ep) else (ek or ep)
    lm, nm = "PMS TEST LITE MARK", "PMS TEST NG MARK"
    syn = [("kstuff", "pms/lite", lm), ("kstuff", "pms/ng", nm)]
    pad = b"\0" * 64
    blobs = {"lite": b"\x7fELF" + pad + lm.encode() + pad, "both": b"\x7fELF" + lm.encode() + pad + nm.encode(),
             "none": b"\x7fELF" + pad + b"another build" + pad}
    seen = {}
    saved = dict(S.BUNDLE)
    try:
        for name, b in sorted(blobs.items()):
            S.BUNDLE["PS5"] = synthetic_bundle(os.path.join(tmp, "e-" + name),
                                               [("kstuff", "kstuff.elf", b), ("ftpsrv", "ftpsrv.elf", pad)])
            h = hashlib.sha256(b).hexdigest()
            seen[name] = refusal(lambda: S.check_embedded_families("PS5", syn, []))
            seen[name + "+lite"] = refusal(lambda: S.check_embedded_families(
                "PS5", syn, [("kstuff", h, "1", "pms/lite")]))
            seen[name + "+ng"] = refusal(lambda: S.check_embedded_families(
                "PS5", syn, [("kstuff", h, "1", "pms/ng")]))
    finally:
        S.BUNDLE.clear()
        S.BUNDLE.update(saved)
    ok("E0", emb_members == [ng["repo"]] and real_ok == "" and seen["lite"] == "" and seen["lite+lite"] == "",
       "the embedded kstuff.elf is Kstuff-NG's by its marker and by its sha (real bytes, and a "
       "synthetic copy whose sha agrees)", (emb_members, real_ok, seen["lite"], seen["lite+lite"]))
    ok("E1", "exactly one" in seen["both"] and "exactly one" in seen["none"],
       "an embedded family copy carrying two members' markers, or none, is refused", (seen["both"], seen["none"]))
    ok("E2", "by its sha but" in seen["lite+ng"],
       "an embedded copy whose sha names one project and whose marker another is refused", seen["lite+ng"])

    # ---- C: the headers compile as C, and a D2 lookup reads them ---------------------------------
    ng_bins = _ng_bins()
    if not shutil.which("wsl"):
        for t in ("C1", "C2") + (("B2",) if ng_bins is not None else ()):
            skip(t, "no WSL here - these checks compile the headers there")
    else:
        hp = {}
        for plat in ("PS5", "PS4"):
            hp[plat] = os.path.join(tmp, "payload_versions_%s.h" % plat)
            with io.open(hp[plat], "w", encoding="utf-8", newline="\n") as f:
                f.write(hdr[plat] or "/* the generator refused */\n")
        files = {}
        for name, b in (("lite", b"\x7fELF" + pad + lite["marker"].encode() + pad),
                        ("ng", b"\x7fELF" + pad + b"build 9 " + ng["marker"].encode() + b" 9.99" + pad),
                        ("both", b"\x7fELF" + lite["marker"].encode() + pad + ng["marker"].encode() + pad),
                        ("none", b"\x7fELF" + pad + b"some other kstuff build" + pad)):
            files[name] = os.path.join(tmp, "c-%s.bin" % name)
            _write(files[name], b)
        unk = "00" * 32
        emb_from = (kv.get(esha) or {}).get("from") or (emb_members[0] if len(emb_members) == 1 else "")
        cases = [("embedded", "kstuff", esha, emb), ("lite-bytes", "kstuff", unk, files["lite"]),
                 ("ng-bytes", "kstuff", unk, files["ng"]), ("both", "kstuff", unk, files["both"]),
                 ("none", "kstuff", unk, files["none"]), ("ftpsrv", "ftpsrv", unk, files["none"])]
        real_ng = []
        for i, p in enumerate(ng_bins or []):
            if os.path.isfile(p):
                with io.open(p, "rb") as f:
                    h = hashlib.sha256(f.read()).hexdigest()
                # by its sha (when known-versions.json knows it), and by its marker alone: the real
                # bytes carry NG's marker and not lite's
                real_ng += [("realng%d-sha" % i, p), ("realng%d-marker" % i, p)]
                cases += [("realng%d-sha" % i, "kstuff", h, p), ("realng%d-marker" % i, "kstuff", unk, p)]
        built, out5 = run_c(hp["PS5"], tmp, esha, cases)
        if "command not found" in out5 and "cc" in out5:
            for t in ("C1", "C2") + (("B2",) if ng_bins is not None else ()):
                skip(t, "WSL has no C compiler")
        else:
            # (4.0.2: three projects - kstuff-lite, Kstuff-NG and ElKerninoStuff)
            want = ["projects=3", "known_v=%s" % (known.get(esha, ("", "", ""))[1]),
                    "case embedded -> [%s]" % emb_from, "case lite-bytes -> [%s]" % lite["repo"],
                    "case ng-bytes -> [%s]" % ng["repo"], "case both -> []", "case none -> []",
                    "case ftpsrv -> [-]"]
            ok("C1", built and emb_from and known.get(esha) and all(w in out5 for w in want),
               "the PS5 header compiles (-std=c99 -Wall -Wextra -Werror); 3.99.5's KNOWN lookup reads the "
               "embedded copy's version; D2 names it, lite bytes and NG bytes by marker, both or neither as "
               "unproven, ftpsrv as no family", [w for w in want if w not in out5] or out5[-500:])
            p4known = rows4["PS4"][0] if rows4["PS4"] else ("", "", "", "")
            built4, out4 = run_c(hp["PS4"], tmp, p4known[1] or unk, [("kstuff", "kstuff", unk, files["ng"])])
            ok("C2", built4 and p4known[1] and "projects=0" in out4 and "known_v=%s" % p4known[2] in out4
               and "case kstuff -> [-]" in out4,
               "the PS4 header compiles; 3.99.5's lookup reads it; its empty PAYLOAD_PROJECTS row makes no "
               "family", out4[-400:])
            if ng_bins is None:
                skip("B2", "PMS_NG_BINS is not set - the real Kstuff-NG kstuff.elf files are not proven here "
                           "(the marker split is, on synthetic bytes: C1)")
            else:
                missing = [p for p in ng_bins if not os.path.isfile(p)]
                named = [lb for lb, _p in real_ng if "case %s -> [%s]" % (lb, ng["repo"]) in out5]
                ok("B2", built and real_ng and not missing and len(named) == len(real_ng),
                   "every real Kstuff-NG file in PMS_NG_BINS (%d) is named %s by the C lookup, by its "
                   "sha and by its marker alone" % (len(real_ng) // 2, ng["repo"]), missing or out5[-400:])

    checks_400(S, tmp, hdr, cur, kv, cat)

    # ---- D: --check names a drifted family table -------------------------------------------------
    saved = dict(S.VERSIONS_H)
    clean, drift, cut = None, None, ""
    try:
        for plat in ("PS5", "PS4"):
            S.VERSIONS_H[plat] = os.path.join(tmp, "chk_%s.h" % plat)
            with io.open(S.VERSIONS_H[plat], "w", encoding="utf-8", newline="\n") as f:
                f.write(hdr[plat])
        clean, err = attempt(lambda: S.sync_headers(True))
        rows = hblock(hdr["PS5"], "PAYLOAD_PROJECTS") or []
        cut = ("  " + rows[-1] + "\n") if rows and rows[-1] != '{ "", "", "" },' else ""
        if cut and hdr["PS5"].count(cut) == 1:
            with io.open(S.VERSIONS_H["PS5"], "w", encoding="utf-8", newline="\n") as f:
                f.write(hdr["PS5"].replace(cut, ""))
            drift, err2 = attempt(lambda: S.sync_headers(True))
    finally:
        S.VERSIONS_H.clear()
        S.VERSIONS_H.update(saved)
    ok("D1", cut and clean == [] and drift == [os.path.relpath(os.path.join(tmp, "chk_PS5.h"), S.ROOT)],
       "sync_headers(check) passes a matching header and names one that lost a PAYLOAD_PROJECTS row",
       (clean, drift, cut.strip()))

    n = len(PASSED) + len(FAILS)
    note = ""
    if SKIPPED:
        note = "; SKIPPED %s" % ", ".join(SKIPPED)
        if "B2" in SKIPPED and ng_bins is None:
            note += " (set PMS_NG_BINS to Kstuff-NG kstuff.elf files to prove the real bytes)"
    print("\n%d checks, %d failed%s%s" % (n, len(FAILS),
                                         (": " + ",".join(sorted(set(FAILS)))) if FAILS else "", note))
    return 1 if FAILS else 0


# What each on_update word is written as, spelled here a second time and held to the console's own reader
# (Y1) - the one place the tool's table, this test and shared/pms_keep.h meet.
LETTERS = {"restart": "r", "stage": "s", "manual": "m", "run-once": "o", "self-update": "u"}
# The payloads each build embedded before 4.0.0. The catalogue grew by nineteen payloads and apps, and one of
# them is carried too (REWRITTEN 4.0.0: Leonida Menu, which nobody publishes): the others are each
# downloaded from their project.
# (4.0.3: no "leonidaloader.elf" - the exe alone carries the Leonida Menu, whose v0.7.1 does not fit the PS5 build)
_COMMENTS = re.compile(r"/\*.*?\*/", re.S)
BUNDLED = {"PS5": ["ftpsrv.elf", "kstuff.elf", "nanodns.elf", "onionhen.elf", "pldmgr.elf",
                   "pms-installer.elf",
                   "ps4mount.elf", "shadowmountplus.elf", "webkit-autoloader-installer.elf"],
           "PS4": ["ftpsrv.elf", "nanodns.elf"]}


def rows_of(txt, name):
    """[(cells)] of one table of strings, None when it is not there. An int and a char are read as text."""
    b = hblock(txt, name)
    if b is None:
        return None
    return [tuple(a if a or not n else n for a, n in
                  re.findall(r'"((?:[^"\\]|\\.)*)"|(\d+|\'.\')', ln)) for ln in b]


def checks_400(S, tmp, hdr, cur, kv, cat):
    P = S.P
    pays = cur["payloads"]

    def made(fn, mut):
        """fn(a copy of curated.json changed by mut), as (answer, refusal)."""
        c2 = copy.deepcopy(cur)
        mut(c2)
        return attempt(lambda: fn(c2))

    def with_curated(c2, fn):
        saved = S._curated
        S._curated = lambda: c2
        try:
            return attempt(fn)
        finally:
            S._curated = saved

    # ---- W: the policy character -----------------------------------------------------------------
    pol = dict((plat, dict((r[0], r) for r in (rows_of(hdr[plat], "PAYLOAD_POLICY") or []))) for plat in hdr)
    bad, missing = [], []
    for plat in ("PS5", "PS4"):
        for key, c in pays.items():
            if not P.curated_serves(c, plat) or c.get("place"):
                continue
            # the stem the console knows it by: the file name of a bundled one, else its asset's
            bundled = [f for f, rel in (S.bundle_rows(plat) or []) if rel == "payloads/%s.elf" % key]
            if not bundled and not c.get("platform") and not c.get("ours"):
                continue                    # an entry for either console that this one does not carry
            name = (bundled[0] if bundled else ("PKG-MUTANT-SHOP.elf" if c.get("ours")
                    else str(c.get("file_as") or c.get("asset") or key)))
            stem = P.proc_stem(re.sub(r"\.(elf|bin)$", "", name) + ".elf")
            word = ("stage" if c.get("layer") == "jailbreak" else
                    c.get("on_update") or ("stage" if c.get("ours") else "restart"))
            row = pol[plat].get(stem)
            if not row:
                missing.append("%s %s" % (plat, stem))
            elif row[-1] != "'%s'" % LETTERS[word]:
                bad.append((plat, stem, word, row[-1]))
    p5 = pol["PS5"]
    ok("W1", not bad and p5.get("pldmgr", ("",))[-1] == "'u'"
       and p5.get("webkit-autoloader-installer", ("",))[-1] == "'o'" and p5.get("omnipad", ("",))[-1] == "'m'"
       and p5.get("shadowmountplus", ("",))[-1] == "'r'" and p5.get("browserps5", ("",))[-1] == "'s'",
       "every PAYLOAD_POLICY character is the word its entry writes: Payload Manager 'u', the WebKit installer "
       "'o' (its word starts with an r), OmniPad 'm', ShadowMountPlus 'r', BrowserPS5 's'", bad or sorted(p5)[:40])
    thin = [i for i in cat if not (i.get("kind") == "payload" and not i.get("offer"))]
    a, err = attempt(lambda: [S.policy_rows(pl, thin) == S.policy_rows(pl, cat) for pl in ("PS5", "PS4")])
    c2 = copy.deepcopy(cur)
    c2["payloads"]["local-tool"] = {"title": "A Tool", "platform": "PS5", "local_only": True, "repo": None,
                                    "marker": "LOCAL TOOL marker", "on_update": "manual"}       # no `catalog`
    lt = with_curated(c2, lambda: [r for r in S.policy_rows("PS5", cat) if r[0] == "local-tool"])
    ok("W2", not missing and a == [True, True] and lt == ([("local-tool", "", 0, 0, 0, "m")], "")
       and p5.get("leonidaloader") == ("leonidaloader", "", "0", "0", "1", "'m'")
       and p5.get("onionhen", ("",) * 2)[1] == "onion_daemon" and p5.get("auto-mvfg120", ("",) * 2)[1] == "auto-ps5-mvfg"
       and p5.get("patch-bundle-loader-prospero", ("",) * 2)[1] == "patch-server",
       # REWRITTEN 4.0.0: Leonida Menu was 's'. It is seen running now, and one that names no process cannot be stopped.
       "every payload entry a console is given has its row, a local_only one included (Leonida Menu, and one the "
       "catalogue does not offer), whatever the build folder holds - and the three that run under a name of their "
       "own carry it", (missing, err or a, lt, p5.get("leonidaloader")))
    w3 = refusal(lambda: S.policy_letter({"on_update": "run-twice"}, who="PS5/x"))
    ok("W3", "run-twice" in w3 and "no word this app knows" in w3, "an on_update word no console knows is refused", w3)
    saved = P.on_update_of
    try:
        P.on_update_of = lambda it, helper=False: "restart"
        w4 = refusal(lambda: S.policy_letter({"on_update": "run-once"}, who="PS5/x"))
        w4c = attempt(lambda: S.policy_letter({"on_update": "restart"}, who="PS5/x"))
    finally:
        P.on_update_of = saved
    ok("W4", "reads it as" in w4 and w4c == ("r", "")
       and attempt(lambda: S.policy_letter({"on_update": "run-once", "layer": "jailbreak"})) == ("s", ""),
       "a word payloads.on_update_of() reads as another is refused - a word it was never taught is its default, "
       "restart - and a jailbreak entry's word stays stage", (w4, w4c))

    # ---- Q: how a port is asked ------------------------------------------------------------------
    q = rows_of(hdr["PS5"], "PAYLOAD_PORTS")
    # REWRITTEN 4.0.0: ps5debug-NG has a row - its UDP port, which the console looks at and never speaks to.
    # REWRITTEN 4.0.4: and OmniPad CE's 8105 by a connect - it names no process of its own (curated.json note_port),
    # so its dashboard is the proof that it runs. (Garlic SaveMgr's 8082 went with its entry, left out of 4.0.4.)
    ok("Q1", q == [("kraken-mount", "8097", "http"), ("omnipad", "8095", ""),
                   ("omnipad-ce", "8105", ""), ("ps5debug-ng", "1010", "udp")]
       and "#define PAYLOAD_PORTS_PROBE 1" in hdr["PS5"].split("\n")
       and ("static const struct { const char *stem; int port; const char *probe; } PAYLOAD_PORTS[] "
            "__attribute__((unused)) = {") in hdr["PS5"] and rows_of(hdr["PS4"], "PAYLOAD_PORTS") is None,
       "PAYLOAD_PORTS is Kraken Mount's 8097 asked over HTTP, OmniPad's 8095 and OmniPad CE's 8105 by a connect and "
       "ps5debug-NG's 1010 by whether it is taken, the field announced by PAYLOAD_PORTS_PROBE, on the PS5 only", q)

    def pr(*rows):
        saved_c = S._curated_rows
        S._curated_rows = lambda plat, cur=None: []
        try:
            return attempt(lambda: S.port_rows("PS5", [dict(kind="payload", platform="PS5", **r) for r in rows]))
        finally:
            S._curated_rows = saved_c
    q2 = pr({"id": "a", "asset": "apl", "port": 7001, "probe": "ping"})
    ok("Q2", "'ping'" in q2[1] and pr({"id": "a", "asset": "apl", "port": 7001, "probe": "http"})
       == ([("apl", 7001, "http")], ""), "a probe word nobody knows is refused (control: http is written)", q2)
    q3 = pr({"id": "a", "asset": "apl", "port": 7001, "probe": "http"}, {"id": "b", "asset": "apl", "port": 7001})
    ok("Q3", "two ports" in q3[1], "one stem whose port is asked in two ways is refused - the console would ask it "
       "one way and the catalogue say the other", q3)
    q4 = [pr({"id": "a", "asset": "udbg", "port": 7001, "probe": "udp", "layer": "jailbreak"},
             {"id": "b", "asset": "thef", "port": 7002, "layer": "jailbreak"}, {"id": "c", "asset": "uplain", "port": 7003, "probe": "udp"},
             *[{"id": "d%d" % port, "asset": "dbgt%d" % port, "port": port, "probe": w} for port in (744, 755, 3232)])
          for w in ("", "http", "udp")]
    ok("Q4", q4 == [([("udbg", 7001, "udp"), ("uplain", 7003, "udp")], "")] * 3,
       "a jailbreak-layer payload has a row for a UDP port alone, and a debugger's command, event and log ports "
       "(744, 755, 3232) make none, however they would be asked", q4)

    # ---- X: conflicts ----------------------------------------------------------------------------
    # REWRITTEN 4.0.0: one press starts a homebrew enabler, so the two of them are a pair the console refuses too.
    HENS = ("hyperhen", "onionhen")
    # REWRITTEN 4.0.4: and the two OmniPads - OmniPad CE is a fork of OmniPad PS5, both inject into SceShellUI and keep
    # their files in /data/anypad, so the console refuses one while the other runs.
    PADS = ("omnipad-ce", "omnipad")
    # REWRITTEN 4.0.4: and nexHEN, a third homebrew enabler, beside each of the other two - one enabler of a
    # boot, refused both ways round (its PS4 build names no conflict: PS4 has no table).
    NEX = [("nexhen", "hyperhen"), ("nexhen", "onionhen")]
    ok("X1", rows_of(hdr["PS5"], "PAYLOAD_CONFLICTS") == [HENS, ("kraken-mount", "shadowmountplus")] + NEX + [PADS]
       and ("static const struct { const char *stem; const char *other; } PAYLOAD_CONFLICTS[] "
            "__attribute__((unused)) = {") in hdr["PS5"]
       and "#define PAYLOAD_CONFLICTS_COUNT ((int)(sizeof(PAYLOAD_CONFLICTS)/sizeof(PAYLOAD_CONFLICTS[0])))" in hdr["PS5"]
       and rows_of(hdr["PS4"], "PAYLOAD_CONFLICTS") is None
       and any((c.get("game") or {}).get("conflicts") for c in pays.values()),
       "PAYLOAD_CONFLICTS is exactly HyperHEN and OnionHEN, Kraken Mount and ShadowMountPlus, nexHEN and each of the other two "
       "enablers, OmniPad CE and OmniPad PS5: a game item's conflicts ask before a Run and are never a console's refusal",
       rows_of(hdr["PS5"], "PAYLOAD_CONFLICTS"))
    conf = lambda c2: S.conflict_rows("PS5", c2)                                       # noqa: E731
    x2 = made(conf, lambda c: c["payloads"]["shadowmountplus"].__setitem__("conflicts", ["kraken-mount"]))
    ok("X2", x2 == ([HENS, ("kraken-mount", "shadowmountplus")] + NEX + [PADS], ""),
       "two entries that name each other make one row", x2)
    x3 = made(conf, lambda c: c["payloads"]["kraken-mount"].__setitem__("conflicts", ["shadowmount"]))
    x3b = made(conf, lambda c: c["payloads"]["kraken-mount"].__setitem__("conflicts", "shadowmountplus"))
    x3c = made(conf, lambda c: c["payloads"]["kraken-mount"].__setitem__("conflicts", ["ps4mount-ps4", "ps5x360"]))
    ok("X3", "no entry of the catalogue" in x3[1] and "not a list" in x3b[1] and x3c == ([HENS] + NEX + [PADS], ""),
       "a conflict with an id that is no entry is refused, and so is one that is no list; the other console's "
       "payload and an app make no row (controls)", (x3, x3b, x3c))
    x4 = made(conf, lambda c: c["payloads"]["kstuff-ng"].__setitem__("conflicts", ["kstuff"]))
    ok("X4", "refuse to start either" in x4[1], "a conflict between two projects of one stem is refused: the console "
       "would refuse to start either", x4)

    # ---- I: installers and version files ---------------------------------------------------------
    # 4.0.2: and the El Nino autoloader installer, which installs ELNA00001
    ok("I1", rows_of(hdr["PS5"], "PAYLOAD_INSTALLERS") == [("browserps5",), ("eymenhuda-elninoautoloader",)]
       and "static const struct { const char *stem; } PAYLOAD_INSTALLERS[] __attribute__((unused)) = {" in hdr["PS5"]
       and "#define PAYLOAD_INSTALLERS_COUNT ((int)(sizeof(PAYLOAD_INSTALLERS)/sizeof(PAYLOAD_INSTALLERS[0])))" in hdr["PS5"]
       and rows_of(hdr["PS5"], "PAYLOAD_VERSION_FILES") == [("browserps5", pays["browserps5"]["version_file"])]
       and ("static const struct { const char *stem; const char *path; } PAYLOAD_VERSION_FILES[] "
            "__attribute__((unused)) = {") in hdr["PS5"]
       and "#define PAYLOAD_VERSION_FILES_COUNT ((int)(sizeof(PAYLOAD_VERSION_FILES)/sizeof(PAYLOAD_VERSION_FILES[0])))"
       in hdr["PS5"] and "PAYLOAD_INSTALLERS" not in hdr["PS4"] and "PAYLOAD_VERSION_FILES" not in hdr["PS4"],
       "the PS5 header carries BrowserPS5 (and the El Nino installer) in PAYLOAD_INSTALLERS and BrowserPS5 in "
       "PAYLOAD_VERSION_FILES, in the shapes server.c reads",
       (rows_of(hdr["PS5"], "PAYLOAD_INSTALLERS"), rows_of(hdr["PS5"], "PAYLOAD_VERSION_FILES")))

    def swap(c):
        c["payloads"]["vi-patch"]["installs"] = "PPSA00001"
        c["payloads"]["browserps5"].pop("installs")
    i2 = made(lambda c2: (S.installer_rows("PS5", c2), [r[0] for r in S.version_file_rows("PS5", c2)]), swap)
    ok("I2", i2 == ((["eymenhuda-elninoautoloader", "vi-patch"], ["browserps5"]), ""),
       "an installer is an entry with `installs`, whatever else it "
       "says: a version_file alone is none", i2)
    i3 = [made(lambda c2: S.version_file_rows("PS5", c2),
               lambda c, v=v: c["payloads"]["browserps5"].__setitem__("version_file", v))[1]
          for v in ("user/x/release.txt", "/user/../etc/x", "/user/h\u00f6me/x", 7)]
    ok("I3", all("no console path" in x for x in i3), "a version_file no console would open is refused (not "
       "absolute, '..', not plain text, no text at all)", i3)

    # ---- G: what a data pack is kept away from ---------------------------------------------------
    want = set()
    for grp in ("payloads", "homebrews"):
        for c in cur[grp].values():
            if isinstance(c, dict):
                want |= set("%s:%s" % kv2 for kv2 in (c.get("data_dirs") or {}).items())
                want |= set((c.get("rom_homes") or {}).values()) | ({c["app_root"]} if c.get("app_root") else set())
    got = [ln.strip(',').strip('"') for ln in (hblock(hdr["PS5"], "PAYLOAD_PACK_PROTECT") or [])]
    ok("G1", got == sorted(want) and "PCSX2:/data/PCSX2" in got and "/data/homebrew" in got and "/data/xpsemu/games" in got
       and "static const char *const PAYLOAD_PACK_PROTECT[] __attribute__((unused)) = {" in hdr["PS5"]
       and "#define PAYLOAD_PACK_PROTECT_COUNT ((int)(sizeof(PAYLOAD_PACK_PROTECT)/sizeof(PAYLOAD_PACK_PROTECT[0])))"
       in hdr["PS5"] and "PAYLOAD_PACK_PROTECT" not in hdr["PS4"],
       "PAYLOAD_PACK_PROTECT is every data_dirs (NAME:/path), app_root and rom_homes of curated.json, sorted, on the "
       "PS5 only", sorted(set(got) ^ want))

    # ---- N: the PS4's .bin payloads --------------------------------------------------------------
    n = rows_of(hdr["PS4"], "PAYLOAD_BINS")
    dbg = pays["ps4debug-ng"]
    ok("N1", n == [(dbg["repo"], dbg["asset"], "ps4debug-ng.bin")]
       and ("static const struct { const char *from; const char *asset; const char *file_as; } PAYLOAD_BINS[] "
            "__attribute__((unused)) = {") in hdr["PS4"]
       and "#define PAYLOAD_BINS_COUNT ((int)(sizeof(PAYLOAD_BINS)/sizeof(PAYLOAD_BINS[0])))" in hdr["PS4"]
       and "PAYLOAD_BINS" not in hdr["PS5"]
       and any(x.get("ext") == ".bin" for x in cur["homebrews"]["XBOX00001"]["extras"]),
       "PAYLOAD_BINS is exactly ps4debug-NG, on the PS4 only - never OneFamily's onefamily.bin, which this app "
       "never starts", n)
    bins = lambda c2: S.bin_rows("PS4", c2)                                             # noqa: E731

    def two_more(c):
        c["payloads"]["placed-bin"] = {"platform": "PS4", "ext": ".bin", "repo": "a/placed", "asset": "placedbin",
                                       "place": "/data/x.bin"}
        c["payloads"]["local-bin"] = {"platform": "PS4", "ext": ".bin", "repo": None, "local_only": True,
                                      "asset": "localbin"}
    n2 = made(bins, two_more)
    ok("N2", n2 == ([(dbg["repo"], dbg["asset"], "ps4debug-ng.bin")], ""), "a placed .bin and a local_only one make "
       "no row", n2)

    def clash(c):
        c["payloads"]["ps4debug-ng-x"] = dict(dbg, repo="a/other", asset="ps4debug-ng-extra", file_as=None)
    n3 = made(bins, clash)
    n3b = made(bins, lambda c: c["payloads"]["ps4debug-ng"].__setitem__("asset", ""))
    ok("N3", "take one for the other" in n3[1] and "no asset a console can look for" in n3b[1],
       "two .bin payloads a console would mix up are refused (one's needle is in the other's name), and so is one "
       "with no needle", (n3, n3b))
    n4 = [made(bins, lambda c, v=v: c["payloads"]["ps4debug-ng"].__setitem__("file_as", v))[1]
          for v in ("ps4debug-ng.elf", "../ps4debug-ng.bin", "a/b.bin", ".x.bin")]
    ok("N4", all("not one plain .bin name" in x for x in n4), "a file_as that is not one plain .bin name is refused", n4)
    h1, h2, h3 = "a1" * 32, "b2" * 32, "c3" * 32
    fake = {h1: {"version": "1.3.4", "from": dbg["repo"].lower(), "asset": "ps4debug-ng_v1.3.4_release_2026-11-05.bin"},
            h2: {"version": "1.3.4", "from": dbg["repo"], "asset": "other-tool.bin"},
            h3: {"version": "v1.2.3", "from": "ChiricoG/OneFamily", "asset": "onefamily.bin"}}
    n5 = attempt(lambda: [[r for r in S.known_rows(pl, cat, fake) if r[1] in fake] for pl in ("PS4", "PS5")])
    ok("N5", n5 == ([[("ps4debug-ng", h1, "1.3.4", dbg["repo"])], []], ""),
       "a .bin build --learn recorded is named in PAYLOAD_KNOWN on the PS4 only, under the stem it lands as - and "
       "no other .bin of that project, or of any other", n5)
    tgt, err = attempt(lambda: S.learn_targets(cat))
    rels = [{"tag_name": "1.3.5", "assets": [
        {"name": "ps4debug-ng_v1.3.5_release_2026-12-01.bin", "digest": "sha256:" + h1},
        {"name": "other-tool.bin", "digest": "sha256:" + h2},
        {"name": "ps4debug-ng_v1.3.5.bin.txt", "digest": "sha256:" + h3}]}]
    t = (tgt or {}).get(dbg["repo"]) or {"stems": set(), "needles": set()}
    kv2 = {}
    n6 = attempt(lambda: S.learn_from_releases(dbg["repo"], rels, t, kv2))
    plain = attempt(lambda: S.learn_from_releases("x/y", rels, {"stems": {"other-tool"}, "needles": set()}, {}))
    ok("N6", not err and t.get("bins") == {"ps4debug-ng"} and [h for h, _r in n6[0] or []] == [h1]
       and kv2[h1]["version"] == "1.3.5" and plain == ([], ""),
       "--learn records a .bin payload's release file by its digest, no other .bin, and none of a project whose "
       "payload is an .elf", (err or t, n6, plain))

    # AN .elf EVERY RELEASE NAMES DIFFERENTLY. ps5-linux-loader-all10-13-20261103-pro.elf has a stem of its own, so
    # both of the loader's newest builds were skipped, and a console that held one could not name it.
    lin = pays["ps5-linux-loader"]
    h4, h5, h6 = "d4" * 32, "e5" * 32, "f6" * 32
    names = ("ps5-linux-loader-all10-13-20261103-pro.elf", "ps5-linux-loader-all10-13-20261102.elf")
    rels7 = [{"tag_name": "v2026.11.03-all10-13-pro", "assets": [{"name": names[0], "digest": "sha256:" + h4},
                                                                 {"name": "another-tool.elf", "digest": "sha256:" + h6}]},
             {"tag_name": "v2026.11.02-all10-13", "assets": [{"name": names[1], "digest": "sha256:" + h5}]}]
    t7 = (tgt or {}).get(lin["repo"]) or {"stems": set(), "needles": set()}
    kv7 = {}
    n7 = attempt(lambda: S.learn_from_releases(lin["repo"], rels7, t7, kv7))
    plain7 = (tgt or {}).get(pays["kraken-mount"]["repo"]) or {}
    ok("N7", [h for h, _r in n7[0] or []] == [h4, h5] and kv7[h5]["version"] == "v2026.11.02-all10-13"
       and plain7.get("stems") == {"kraken-mount"} and not plain7.get("needles"),
       "--learn records every release of the PS5 Linux loader by the entry's needle (no other .elf of that project), "
       "and an entry without a file_as by its stem alone", (t7, n7, plain7))
    n8 = attempt(lambda: [[r for r in S.known_rows(pl, cat, kv7) if r[1] in kv7] for pl in ("PS5", "PS4")])
    ok("N8", n8 == ([[("ps5-linux-loader", h4, "v2026.11.03-all10-13-pro", lin["repo"]),
                      ("ps5-linux-loader", h5, "v2026.11.02-all10-13", lin["repo"])], []], "")
       and lin["file_as"] == "ps5-linux-loader.elf",
       "PAYLOAD_KNOWN names the PS5 Linux loader's builds under the stem they land as (its file_as), on the PS5 only",
       n8)
    # THE SHIPPED TABLE KNOWS EVERY FILE AN UPDATE WOULD TAKE TODAY (--learn was run): the newest release of each
    # payload's project, as tools/fixtures/releases.json lists it, with the app's own pick.
    with io.open(os.path.join(HERE, "fixtures", "releases.json"), encoding="utf-8") as f:
        rels9 = json.load(f)
    kv9, seen9, miss9 = S._known(), [], []
    for pl in ("PS5", "PS4"):
        for r in S._curated_rows(pl):
            rel9 = rels9.get(str(r.get("repo") or ""))
            if r.get("kind") != "payload" or r.get("ours") or r.get("place") or not rel9:
                continue
            a9 = S.P.pick_asset(rel9, r)
            dg = str((a9 or {}).get("digest") or "").replace("sha256:", "")
            if dg:
                seen9.append(r["id"])
                if dg not in kv9:
                    miss9.append("%s %s" % (pl, a9["name"]))
    ok("N9", not miss9 and len(set(seen9)) >= 18 and "ps5-linux-loader" in seen9 and "ps4debug-ng" in seen9,
       "known-versions.json names the newest release's file of every payload", (miss9, sorted(set(seen9))))

    # ---- T: a project another one took the place of -----------------------------------------------
    lite, ng, elk = pays["kstuff"], pays["kstuff-ng"], pays["elkerninostuff"]
    pair = sorted([("kstuff", lite["repo"], lite["marker"]), ("kstuff", ng["repo"], ng["marker"]),
                   ("kstuff", elk["repo"], elk["marker"])])                 # (4.0.2: and ElKerninoStuff)

    def trow(plat):
        return [ROW2.match(x).groups() for x in (hblock(hdr[plat], "PAYLOAD_RETIRED") or []) if ROW2.match(x)]
    known = [m.groups() for m in (ROW4.match(x) for x in (hblock(hdr["PS5"], "PAYLOAD_KNOWN") or [])) if m]
    fam_t, e_t = attempt(lambda: S.family_rows("PS5", [], cur))         # (nothing in the folder, and no row lists it)
    ok("T1", lite.get("retired") == "kstuff-ng" and trow("PS5") == [("kstuff", lite["repo"])] and trow("PS4") == [("", "")]
       and not e_t and fam_t == pair and sum(1 for _s, _h, _v, f in known if f == lite["repo"]) >= 12
       and not [i for i in cat if i.get("id") == "kstuff" or i.get("repo") == lite["repo"]],
       "PAYLOAD_RETIRED names kstuff-lite alone; its releases and its family stay although no catalogue row is its",
       (trow("PS5"), trow("PS4"), e_t or fam_t))
    real_b, pad_t = dict(S.BUNDLE), b"\0" * 64
    lite_b = b"\x7fELF" + pad_t + lite["marker"].encode() + pad_t
    ng_b = b"\x7fELF" + pad_t + ng["marker"].encode() + pad_t
    seen_t = {}
    alone = copy.deepcopy(cur)                                # (a table in which this app carries nothing else: L6 reads the real one)
    for c in alone["payloads"].values():
        c.pop("bundled", None)
    try:
        for tag, key, blob in (("ng", "kstuff-ng", ng_b), ("lite in ng's file", "kstuff-ng", lite_b), ("lite", "kstuff", lite_b)):
            S.BUNDLE["PS5"] = synthetic_bundle(os.path.join(tmp, "t-" + tag.replace(" ", "-")), [("kstuff", key + ".elf", blob)])
            seen_t[tag] = refusal(lambda: S.check_bundle("PS5", alone))
    finally:
        S.BUNDLE.clear()
        S.BUNDLE.update(real_b)
    ok("T2", seen_t["ng"] == "" and "does not carry the marker of 'kstuff-ng'" in seen_t["lite in ng's file"]
       and "'kstuff' is retired" in seen_t["lite"],
       "a bundle that embeds a retired project's copy is refused, under its own name and under its successor's", seen_t)
    two = os.path.join(tmp, "t3")
    for rel, b in (("Payloads/PS5/Kstuff-NG/kstuff.elf", ng_b), ("Payloads/PS5/kstuff/kstuff.elf", lite_b),
                   ("Payloads/PS5/another/kstuff-ng.elf", lite_b), ("Payloads/PS5/mine/kstuff.elf", b"ELF" + pad_t + b"mine")):
        _write(os.path.join(two, *rel.split("/")), b)
    w3, e3 = attempt(lambda: S.wanted(two))
    ok("T3", not e3 and [(n, os.path.relpath(p, two).replace("\\", "/")) for _pl, n, p in w3[0]] ==
       [("kstuff-ng.elf", "Payloads/PS5/Kstuff-NG/kstuff.elf")] and w3[1] == ["PS5/kstuff.elf"] * 3,
       "four kstuff files in one payloads folder: Kstuff-NG's is the one copied, by its path - never one of the user's "
       "own, and never kstuff-lite's, whatever it is called", e3 or w3)

    # ---- L: what is never carried ----------------------------------------------------------------
    # (REWRITTEN 4.0.0: L1 and L4 on an invented local_only entry - the one there was comes with the app now. L1-L3 read a
    # table in which this app carries nothing, so each bundle is about its own row; L6 reads the real one.)
    mark = "LONELY TOOL 1 "
    cl = copy.deepcopy(cur)
    cl["payloads"]["lonely-tool"] = {"title": "A Lonely Tool", "platform": "PS5", "local_only": True, "repo": None,
                                     "marker": mark}
    for c in cl["payloads"].values():
        c.pop("bundled", None)
    leo = pays["leonidaloader"]["marker"]
    real = dict(S.BUNDLE)
    pad = b"\0" * 64
    ftp = pays["ftpsrv"]["marker"].encode()                   # (a copy carries its own entry's marker: T2)

    def bundle(tag, rows, beside=()):
        S.BUNDLE["PS5"] = synthetic_bundle(os.path.join(tmp, "l-" + tag), rows)
        with io.open(S.BUNDLE["PS5"], "a", encoding="utf-8") as f:
            f.write("".join(ln + "\n" for ln in beside))
        return S.BUNDLE["PS5"]
    lang = 'PB_INCBIN(pb_lang, "payloads/leonida/language.json")'
    song = ('  { "leonidaloader", "/data/leonida/lang", 0, 0 },\n  { "leonidaloader", "/data/leonida/player", 0, 0 },'
            '\n  { "leonidaloader", "/data/leonida/plugins/lua4u", 0, 0 },')    # (4.0.3: v0.7.1's Lua plugins)
    text = '  { "leonidaloader", "/data/leonida/lang/language.json", pb_lang, pb_lang_end,\n    "/data/leonida/language.json" },'
    beside = [lang, text, song]
    seen = {}
    try:
        for tag, rows in (("clean", [("ftpsrv", "ftpsrv.elf", b"ELF" + pad + ftp)]),
                          ("named", [("Lonely", "lonely-tool.elf", b"ELF" + pad)]),
                          ("renamed", [("ftpsrv", "ftpsrv.elf", b"ELF" + pad + ftp + mark.encode() + pad)]),
                          ("game", [("VI-Patch", "vi-patch.elf", b"\x7fELF" + pad)]),
                          ("http", [("Kraken", "kraken-mount.elf", b"\x7fELF" + pad)])):
            bundle(tag, rows)
            seen[tag] = refusal(lambda: S.check_bundle("PS5", cl))
        bundle("header", [("VI-Patch", "vi-patch.elf", b"\x7fELF" + pad)])
        l3 = with_curated(cl, lambda: S.versions_header("PS5"))[1]
        row = [("Leonida", "leonidaloader.elf", b"\x7fELF" + pad + leo.encode() + pad)]
        # REWRITTEN 4.0.3: the exe alone carries the Leonida Menu (curated `bundled_in`) - its row in the PS5 bundle is refused
        # now, and a bundle without it passes; the 4.0.0 rule stands for an entry that says the console's build carries it
        # (`in_build`, the same table without bundled_in): its row is taken, and a bundle that leaves it out is refused.
        in_build = copy.deepcopy(cur)
        in_build["payloads"]["leonidaloader"].pop("bundled_in", None)
        bundle("carried", row, beside)
        l6 = [refusal(lambda: S.check_bundle("PS5", cur))]
        bundle("carried alone", row)
        l6.append(refusal(lambda: S.check_bundle("PS5", cl)))
        bundle("carried, built in", row, beside)
        l6.append(refusal(lambda: S.check_bundle("PS5", in_build)))
        ftp_row = [("ftpsrv", "ftpsrv.elf", b"\x7fELF" + pad + ftp + pad)]
        l7 = []
        for k, said in enumerate((
                (beside[:1] + [text.replace("language", "words", 1)] + beside[2:], "/data/leonida/lang/words.json"),
                (beside[:1] + [text.replace(',\n    "/data/leonida/language.json"', "")] + beside[2:],
                 "it lacks ('leonidaloader', '/data/leonida/lang/language.json', 'payloads/leonida/language.json', '/data/leonida/language.json')"),
                (beside[:1] + [text.replace("/data/leonida/language", "/data/leonida/words")] + beside[2:], "'/data/leonida/words.json'"),
                (beside[:2] + [song.replace("player", "songs")], "/data/leonida/songs"),
                ([lang.replace("language.json", "CONFIG.md")] + beside[1:], "payloads/leonida/CONFIG.md"),
                (beside[:2] + [song.split("\n")[0]], "it lacks ('leonidaloader', '/data/leonida/player', '')"),
                (beside + [song.split("\n")[1].replace("player", "music")], "nothing asks for ('leonidaloader', '/data/leonida/music', '')"),
                ([], "it lacks"))):
            bundle("beside-%d" % k, ftp_row, said[0])          # (4.0.3: beside the menu the exe carries, no row of it)
            got = refusal(lambda: S.check_bundle("PS5", cur))
            l7.append("" if "PAYLOAD_BESIDE" in got and said[1] in got else "%d: %s" % (k, got))
        bundle("left out", ftp_row, beside)
        l6.append(refusal(lambda: S.check_bundle("PS5", cur)))
        l6.append(refusal(lambda: S.check_bundle("PS5", in_build)))
    finally:
        S.BUNDLE.clear()
        S.BUNDLE.update(real)
    ok("L1", seen["clean"] == "" and "'lonely-tool' - local_only" in seen["named"]
       and "'lonely-tool' - local_only" in seen["renamed"],
       "a bundle header that embeds a local_only payload is refused, by its entry and by its bytes under another "
       "payload's name (control: a clean one is not)", seen)
    ok("L2", "a game item" in seen["game"] and "only be asked over HTTP" in seen["http"],
       "a bundle header that embeds a game item, or a payload whose port is asked over HTTP only, is refused", seen)
    ok("L3", "a game item" in l3, "no header is made from a bundle that embeds one", l3)
    ok("L6", "the exe alone carries 'leonidaloader'" in l6[0] and "a game item" in l6[1] and l6[2] == "" and l6[3] == ""
       and "carries 'leonidaloader'" in l6[4] and "exe alone" not in l6[4],
       "the one game item the catalogue says this app carries may be embedded - only while its entry says so - and a "
       "bundle without it is refused (4.0.3: a bundle that embeds what the exe alone carries is refused, and one without "
       "it passes)", l6)
    # (the header that ships passes: versions_header asks the same, and every check above read what it made)
    ok("L7", not any(l7) and refusal(lambda: S.check_bundle("PS5", cur)) == "",
       "what a payload reads beside itself is the same on a console with no PC as from one: a file or a folder the "
       "header puts elsewhere, leaves out or makes unasked is refused", l7)
    folder = os.path.join(tmp, "l4")
    for rel, b in (("Payloads/PS5/ftpsrv/ftpsrv-ps5.elf", pays["ftpsrv"]["marker"].encode()),
                   ("Payloads/PS5/Lonely/lonely-tool.elf", b"a build whose marker changed"),
                   ("Payloads/PS5/Renamed/kstuff.elf", mark.encode()), ("Payloads/PS5/Mine/some-tool.elf", b"unknown")):
        _write(os.path.join(folder, *rel.split("/")), b"\x7fELF" + pad + b + pad)
    saved_e = S.embedded_names
    try:
        a = with_curated(cl, lambda: S.wanted(folder))
        S.embedded_names = lambda plat: None                # no header could be read: everything is copied
        b = with_curated(cl, lambda: S.wanted(folder))
    finally:
        S.embedded_names = saved_e
    names = [[(pl, nm) for pl, nm, _p in (x[0] or ([], []))[0]] for x in (a, b)]
    ok("L4", names[0] == [("PS5", "ftpsrv.elf")] and names[1] == [("PS5", "ftpsrv.elf"), ("PS5", "some-tool.elf")]
       and (a[0] or ([], []))[1] == ["PS5/lonely-tool.elf", "PS5/lonely-tool.elf", "PS5/some-tool.elf"],
       "a local_only payload in the folder is never copied into the repository - not under its own name, not "
       "renamed after an embedded one, not when no bundle header can be read", (a, b))
    # (4.0.2: the PS5 carries a second row of four of these names, for firmware 14.xx,
    # so the names are counted once)
    held = dict((plat, sorted(set(f for f, _r in (S.bundle_rows(plat) or [])))) for plat in BUNDLED)
    # REWRITTEN 4.0.3: no row of the Leonida Menu any more - the exe carries it - and what it reads beside itself stays: its
    # empty translation and the folders for it, the MP3s and the Lua plugins (PAYLOAD_BESIDE).
    with io.open(S.BUNDLE["PS5"], encoding="utf-8") as f:
        text5 = _COMMENTS.sub(" ", f.read())
    row5 = re.findall(r'\{\s*"leonidaloader"\s*,\s*"leonidaloader\.elf"[^}]*\}', text5)
    beside5 = re.findall(r'\{\s*"leonidaloader"\s*,\s*"(/data/[^"]+)"', text5)
    ok("L5", held == BUNDLED and row5 == [] and "pb_leonida," not in text5
       and beside5 == ["/data/leonida/lang/language.json", "/data/leonida/lang", "/data/leonida/player",
                       "/data/leonida/plugins/lua4u"],
       "the two bundles hold exactly the payloads they held before 4.0.0 (4.0.3: and no longer the one nobody publishes, "
       "which the exe carries - only what it reads beside itself)", (held, row5, beside5))

    # ---- Y: the consoles' own code reads these headers -------------------------------------------
    if not shutil.which("wsl"):
        for tag in ("Y1", "Y2", "Y3"):
            skip(tag, "no WSL here - these checks compile the consoles' own functions there")
        return
    hp = {}
    for plat in ("PS5", "PS4"):
        hp[plat] = os.path.join(tmp, "tables_%s.h" % plat)
        with io.open(hp[plat], "w", encoding="utf-8", newline="\n") as f:
            f.write(hdr[plat] or "/* the generator refused */\n")
    words = ("restart", "stage", "manual", "run-once", "self-update")
    chars = [(attempt(lambda w=w: S.policy_letter({"on_update": w}))[0] or "?") for w in words]
    src5, e5 = attempt(lambda: lifted_ps5(hp["PS5"], chars))
    src4, e4 = attempt(lambda: lifted_ps4(hp["PS4"]))
    ran5, out5 = build_c(src5, tmp, "ps5") if src5 else (False, e5)
    ran4, out4 = build_c(src4, tmp, "ps4") if src4 else (False, e4)
    if "command not found" in out5 and "cc" in out5:
        for tag in ("Y1", "Y2", "Y3"):
            skip(tag, "WSL has no C compiler")
        return
    ok("Y1", ran5 and all("word %s %s\n" % (w, w) in out5 for w in words),
       "shared/pms_keep.h's pms_policy_word reads every character back as the word it was written for",
       [ln for ln in out5.split("\n") if ln.startswith("word")] or out5[-700:])
    w5 = ["max 160 64", "port kraken 8097 http 1, omnipad 8095 http 0, ftpsrv 0",
          "ps5debug-ng 1010 by udp, omnipad by '', nobody by ''",
          "runonce webkit 1 pldmgr 0 browserps5 0",
          "conflict kraken beside smp 1 (shadowmountplus)", "conflict smp beside kraken 1 (kraken-mount)",
          "conflict vi-patch beside kraken 0", "conflict vi-patch beside gtavi 0",
          "conflict smp at boot 1, pressed 0",
          "conflict onionhen beside hyperhen's record 1 (hyperhen)", "conflict hyperhen beside onionhen's record 1 (onionhen)",
          "conflict kraken beside smp's record 0",
          "vfile browserps5 " + pays["browserps5"]["version_file"],
          ",".join(["/data/pldmgr"] + sorted(want))]
    ok("Y2", ran5 and all(w in out5 for w in w5),
       "server.c's own readers compile against the PS5 header and answer from it: the 160 MiB installer, the three "
       "ports and how each is asked, the run-once installer, the two mounters both ways round and no game item, "
       "the two homebrew enablers by the record of their start, the version file, the pack list",
       [w for w in w5 if w not in out5] + [out5[-700:]])
    w4 = ["as ps4debug-ng_v1.3.4_release_2026-11-05.bin -> ps4debug-ng.bin\n", "as PS4DEBUG-NG.BIN -> ps4debug-ng.bin\n",
          "as onefamily.bin -> onefamily.bin\n", "as ps4debug-ng.elf -> ps4debug-ng.elf\n",
          "cat 1 https://github.com/Pharaoh2k/", "cat 0 https://github.com/Evil/", "cat 0 https://github.com/ChiricoG/"]
    ok("Y3", ran4 and all(w in out4 for w in w4),
       "server_ps4.c's own p4_file_as and p4_bin_catalogued compile against the PS4 header and answer from it: "
       "every ps4debug-NG release is ps4debug-ng.bin, its project's download is a catalogued one, another "
       "project's and OneFamily's are not", [w for w in w4 if w not in out4] + [out4[-700:]])


def perturb_all(names):
    """Each perturbation in its own process; every check it names must go red."""
    report, bad = [], 0
    for p in names:
        r = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--one", p],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
        out = (r.stdout or "") + (r.stderr or "")
        red = sorted(set(re.findall(r"^FAIL  (\w+)", out, re.M)))
        skipped = sorted(set(re.findall(r"^SKIP  (\w+)", out, re.M)))
        want = EXPECT_RED[p]
        if "PERTURB-MISS" in out:
            verdict = "MISS"
        elif all(w in red for w in want):
            verdict = "RED"
        elif all(w in red or w in skipped for w in want):
            verdict = "SKIPPED"
        else:
            verdict = "NOT RED"
        bad += verdict not in ("RED", "SKIPPED")
        report.append((p, verdict, want, red))
        if verdict in ("MISS", "NOT RED"):
            print(out[-1200:])
    print("\n==== perturbation summary")
    for p, verdict, want, red in report:
        print("  %-8s %-30s want %-8s red: %s" % (verdict, p, ",".join(want), ",".join(red) or "(none)"))
    print("\n%d perturbation(s), %d not red" % (len(report), bad))
    return 1 if bad else 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--all-perturbations" in argv or "--perturb" in argv:
        rest = [a for a in argv if not a.startswith("--")]
        return perturb_all(rest or sorted(PERTURB, key=list(PERTURB).index))
    pert = argv[argv.index("--one") + 1] if "--one" in argv else ""
    S = load_tool(pert)
    tmp = tempfile.mkdtemp(prefix="pms-payproj-")
    try:
        return checks(S, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(os.path.dirname(os.environ["PMS_CONFIG"]), ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
