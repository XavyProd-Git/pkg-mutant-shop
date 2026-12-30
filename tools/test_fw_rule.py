#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Every perturbation below is applied to a COPY of the code (in memory, or a temporary file) on every run - nothing in
# the tree is changed - and the check it names has to go red; --quick leaves them out. Watched red, 4.0.2:
# PERTURBED: (PC) fw_parse drops the BCD minor byte -> parse: "0x14420001" gives 1400, want 1442
# PERTURBED: (PC) fw_parse no longer reads the console's word as text -> parse: "0x14420001" gives None
# PERTURBED: (PC) fw_in takes an absent range for every firmware -> in: (null, "14.42") gives True, want None
# PERTURBED: (PC) an open low end is no end -> in: ("-13.60", "9.00") gives None, want True
# PERTURBED: (PC) fw_range_for never asks known-versions -> range_for: Kstuff-NG by the 14xx build's sha256 gives None
# PERTURBED: (PC) fw_since takes the smallest version at or below -> range_for: ftpsrv 1.16.2-ng gives 1.00-14.23
# PERTURBED: (PC) fw_since calls 0.4 and 0.4a one version -> range_for: nanoDNS 0.4 gives 1.00-14.42, want None
# PERTURBED: (PC) fw_range_for asks fw_since before the variant the file's name gives -> range_for: z.elf 2.1 gives 1.00-14.42
# PERTURBED: (PC) fw_range_for gives an entry with variants its default's range when no fact names a build -> range_for:
#            Kstuff-NG with nothing known gives 1.00-13.60, want None (and verdict: "other" on 14.42, want unknown)
# PERTURBED: (PC) fw_variant reads a PS4 entry's ranges as the PS5's when no console is named -> variant: ps4v on 9.00 gives None
# PERTURBED: (PC) fw_variant takes the first that fits, default or not -> variant: two builds for 13.00 - the non-default one
# PERTURBED: (PC) fw_verdict calls unknown fits -> verdict: Kstuff-NG "v1.06" on 14.42, and an entry with no range, give fits
# PERTURBED: (PC) pick_asset ignores the firmware -> pick: v1.06 on 14.42 gives kstuff.elf, want kstuff-14xx.elf
# PERTURBED: (PC) pick_asset takes a drop of the other build -> pick: the Updates folder's kstuff.elf on 14.42
# PERTURBED: (PC) proc_stem keeps a firmware family -> stem: kstuff14.xx.elf gives kstuff14.xx, shadowmountplus-14.xx.elf its own
# PERTURBED: (PC) proc_stem keeps a pre-release tag -> stem: webkit-autoloader-installer_v0.9.1-pre-8736bec.elf gives
#            webkit-autoloader-installer_v0.9.1-pre, x-1.0-pre.elf x-1.0-pre
# PERTURBED: (PC) proc_stem takes a hex tail of any length after -pre -> stem: x-1.0-pre-abc.elf gives x, want x-1.0-pre-abc
# PERTURBED: (PC) proc_stem takes any letters after -pre, hex or not -> stem: x-1.0-pre-ghijklm.elf gives x
# PERTURBED: (PC) proc_stem takes a -pre with no version before it -> stem: x-pre.elf gives x, want x-pre
# PERTURBED: (PC) proc_stem takes 6 hex characters after -pre -> stem: x-1.0-pre-abcdef.elf gives x, want x-1.0-pre-abcdef
#            (each of the six proc_stem perturbations also turns the proof over every shipped and fixture name red:
#            "the pre-release tag moves exactly the N of M names ...")
# PERTURBED: (D2) _builds folds a variant into the entry's file_as -> "D2: _builds calls kstuff.elf and kstuff-14xx.elf two builds" and "D2: kstuff-14xx.elf v1.06 is no newer kstuff.elf"
# PERTURBED: (D2) _best_copy ranks two builds of one version by sha256 -> "D2: two copies of one version with other bytes nothing names are both kept"
# PERTURBED: (pre) _builds keeps a pre-release's hash -> "pre: PLK's v0.9.1-pre-8736bec and its v0.8.4 are one program" and
#            "pre: the folder scan makes them one program, the pre-release the item"
# PERTURBED: (pre) _builds rewrites every name, the tag or not (a second copy suffix off too) -> "control: 'pldmgr (1)
#            (2).elf' is still a build of its own beside pldmgr.elf, as in 4.0.1" and "control: the folder scan keeps
#            pldmgr.elf and 'pldmgr (1) (2).elf' two tiles"
# PERTURBED: (pre) _builds looks for the tag behind a copy suffix -> "pre: a browser's copy of the pre-release ... is the
#            same program"
# PERTURBED: (pre) _builds takes 6 hex characters after -pre -> "pre: the folder scan's tag is proc_stem's: 6 hex characters"
# PERTURBED: (pre) _builds takes 41 hex characters after -pre -> "pre: the folder scan's tag is proc_stem's: 41 hex characters"
# PERTURBED: (pre) _builds reads the tag in small letters only -> "pre: the folder scan's tag is proc_stem's: the tag in capitals"
# PERTURBED: (page) phbFwParse drops the BCD minor byte -> parse, as the PC's
# PERTURBED: (page) phbFwSpans: an open low end is no end -> in, as the PC's
# PERTURBED: (page) phbFwIn takes an absent range for every firmware -> in, as the PC's
# PERTURBED: (page) phbFwRangeFor never asks its kv -> range_for, as the PC's
# PERTURBED: (page) phbFwRangeFor's fw_since takes the smallest version -> range_for, as the PC's
# PERTURBED: (page) phbFwRangeFor calls 0.4 and 0.4a one version -> range_for, as the PC's
# PERTURBED: (page) phbFwRangeFor asks fw_since before the variant -> range_for, as the PC's
# PERTURBED: (page) phbFwRangeFor gives an entry with variants its default's range -> range_for, as the PC's
# PERTURBED: (page) phbFwVariant reads no console as the PS5, whatever the item's -> variant, as the PC's
# PERTURBED: (page) phbFwVariant without the default's turn -> variant, as the PC's
# PERTURBED: (page) phbFwVerdict calls unknown fits -> verdict, as the PC's
# PERTURBED: (page) phbPickAsset ignores the firmware -> pick, as the PC's
# PERTURBED: (page) phbStem keeps a firmware family -> stem, as the PC's
# PERTURBED: (page) phbStem keeps a pre-release tag -> stem, as the PC's
# PERTURBED: (page) phbStem takes a hex tail of any length after -pre -> stem, as the PC's
# PERTURBED: (page) phbStem takes any letters after -pre -> stem, as the PC's
# PERTURBED: (page) phbStem takes a -pre with no version before it -> stem, as the PC's
# PERTURBED: (page) phbStem takes 6 hex characters after -pre -> stem, as the PC's
# PERTURBED: (console) pms_fw_from_bcd drops the minor byte -> parse: 0x14420001 gives 1400
# PERTURBED: (console) pms_fw_parse no longer reads the console's word as text -> parse: "0x14420001" gives -1
# PERTURBED: (console) pms_fw_in takes NULL for every firmware -> in: (NULL, 1442) gives 1, want -1
# PERTURBED: (console) pms_fw_in: an open low end is no end -> in: ("-13.60", 900) gives -1, want 1
# PERTURBED: (console) pms_fw_in stops at the first span that takes the firmware -> in: ("1.00-13.60,junk", 1300) gives 1, want -1
# PERTURBED: (console) pm_stem keeps a firmware family -> stem(PS5): kstuff14.xx.elf gives kstuff14.xx
# PERTURBED: (console) p4_stem keeps a firmware family -> stem(PS4): kstuff14.xx.elf gives kstuff14.xx
# PERTURBED: (console) pm_stem keeps a pre-release tag -> stem(PS5): webkit-autoloader-installer_v0.9.1-pre-8736bec.elf gives
#            webkit-autoloader-installer_v0.9.1-pre
# PERTURBED: (console) pm_stem takes a hex tail of any length after -pre -> stem(PS5): x-1.0-pre-abc.elf gives x
# PERTURBED: (console) pm_stem takes any letters after -pre -> stem(PS5): x-1.0-pre-ghijklm.elf gives x
# PERTURBED: (console) pm_stem takes 6 hex characters after -pre -> stem(PS5): x-1.0-pre-abcdef.elf gives x
# PERTURBED: (console) p4_stem keeps a pre-release tag / takes any length / takes any letters / takes 6 hex characters ->
#            stem(PS4), as the PS5's
# PERTURBED: (gen) the default variants not counted -> "gen refuses two default variants"
# PERTURBED: (gen) asset_name not held to the fixture releases -> "gen refuses an asset_name no fixture release has a file for"
# PERTURBED: (gen) two variants let take one firmware -> "gen refuses two variants for one firmware"
# PERTURBED: (gen) a default that is not 4.0.1's pick let through -> "gen refuses a default that is not the file 4.0.1 picked"
# PERTURBED: (gen) an unreadable entry range let through -> "gen refuses an entry range that cannot be read", "...a range keyed by no console"
# PERTURBED: (gen) an unreadable fw_since range let through -> "gen refuses a fw_since range that cannot be read"
# PERTURBED: (gen) two fw_since versions that are one let through -> "gen refuses two fw_since versions that are one"
# PERTURBED: (gen) fw_layer may be anything -> "gen refuses fw_layer that is not true"
# PERTURBED: (gen) a variant's file_as may be a path -> "gen refuses a variant file_as that is a path, not one file's name"
# PERTURBED: (gen) a variant's regex is not read -> "gen refuses a variant asset_name that is no regex the rule can read"
# PERTURBED: (gen) a variant's default may be anything -> "gen refuses a variant default that is neither true nor left out"
# PERTURBED: (gen) a fw_since version may have no number -> "gen refuses a fw_since version with no number in it"
# PERTURBED: (gen) fw_since may be no table -> "gen refuses a fw_since that is no {version: range}"
# PERTURBED: (gen) one variant alone let through -> "gen refuses one variant alone"
# PERTURBED: (gen) a variant's range not read -> "gen refuses a variant range that cannot be read"
# PERTURBED: (gen) a variant may name no file -> "gen refuses a variant with no asset_name"
# PERTURBED: (gen) variants held to no release -> "gen refuses variants whose project has no release in tools/fixtures"
# PERTURBED: (gen) the superseded copies shipped too -> "gen ships no superseded copy - one row per program"
# PERTURBED: (gen) an entry for both consoles may give a bare range -> "gen refuses a bare range on an entry for both
#            consoles", "...a bare fw_since range on an entry for both consoles"
# PERTURBED: (gen) an unreadable known-versions range let through -> "gen refuses a known-versions.json range that cannot be read"
# PERTURBED: (gen) no fw_known table written -> "gen's fw_known table is every proven build's range"
# PERTURBED: (gen) the field check forgets the 4.0.2 fields -> "gen's field check names a row that lacks fw_range and fw_layer"
# PERTURBED: (data, a copy of curated.json) elnino-autoloader without its overrides -> "El Nino installer 1.0.4 is named elnino-autoloader 1.0.4 (by overrides)"
# PERTURBED: (data) Kstuff-NG's variants reversed and widened -> "Kstuff-NG ships two variants ..."
# PERTURBED: (data) OnionHEN without its range -> "shipped: OnionHEN on 14.42 is other", "...on 13.60 is fits"
# PERTURBED: (data) Byepervisor without fw_layer -> "fw_layer is on exactly the kstuff family (kstuff-lite too), ..."
# PERTURBED: (data) the WebKit installer's 3.00-13.60 said of every build again -> "...0.8.0 on 5.00, which its own notes
#            leave out - never fits", "...a copy no version names"
# PERTURBED: (data) Kstuff-NG's two ranges swapped -> "13.60 and below is 4.0.1: every shipped payload entry picks 4.0.1's
#            file ... (the PC)" and "...and the same files on the page"
# PERTURBED: (data, 4.0.4) OGBox's range of 1.1.8 said of every build -> "shipped: OGBox 1.1.7 on 14.42 - only 1.1.8 says 14.xx is unknown"
# PERTURBED: (data, 4.0.4) OmniPad CE without 1.7.7's 14.42 -> "shipped: OmniPad CE 1.7.7 on 14.42 is fits"
# PERTURBED: (data, 4.0.4) nexHEN's range of 1.50 said of every build -> "shipped: nexHEN 1.10 on 14.42 - only 1.50
#            says 14.xx is unknown"
# PERTURBED: (data, 4.0.4) PS5Upload without 14.0.0's 14.42 -> "shipped: PS5Upload 14.0.18 on 14.42 is fits"
# PERTURBED: (data, 4.0.4) RecompStore's range of 4.0.1 said of every build -> "shipped: RecompStore 4.0.0 on 14.42 -
#            only 4.0.1 says 14.xx is unknown"
# PERTURBED: (data, 4.0.4) PS5Upload without 13.1.56's 14.23 -> "shipped: PS5Upload 13.1.57 on 14.23 (14.23 from
#            13.1.56) is fits"
# PERTURBED: (data, 4.0.4) PS5Upload's oldest range the entry's own fw_range again -> "shipped: a PS5Upload whose
#            version nobody recorded (an offer) on 14.42 ... is unknown" on the PC and the page
# PERTURBED: (page, 4.0.4) phbFwRangeFor never reads fw_since, asked of the 4.0.4 entries -> "shipped (page): OGBox
#            1.1.8 on 14.42 is fits" (and the PC's half of those cases stays green)
# PERTURBED: (data) the WebKit installer's version pattern without the pre-release tag -> "PLK's WebKit installer
#            0.9.1-pre-8736bec is named webkit-autoloader-installer 0.9.1-pre-8736bec (by one)"
# 4.0.3, each watched red - a range is about the releases it was read from (fw_upto), a release may say its own
# (stated / fw_said), the notes reader both ways, and what remember_version writes down:
# PERTURBED: (PC) fw_upto is never read -> range_for: omni v1.0.5 gives 7.00-13.60, want None (and both_upto, dbg_upto 1.3.6)
# PERTURBED: (PC) fw_upto caps the system layer too -> range_for: omni_layer v1.0.5 gives None (and verdict: unknown, want other)
# PERTURBED: (PC) fw_upto caps a known-versions record too -> range_for: omni v1.0.5 by its bytes' record gives None
# PERTURBED: (PC) a version that cannot be compared is past fw_upto -> range_for: omni "nightly" gives None, want 7.00-13.60
# PERTURBED: (PC) what a release states is never read -> range_for: omni v1.0.5 stated 7.00-14.42 gives None
# PERTURBED: (PC) ...read for the system layer -> range_for: omni_layer stated 1.00-14.42 gives 1.00-14.42
# PERTURBED: (PC) ...read for a build per firmware -> range_for: split_then_one 1.9 stated gives 1.00-14.42, want None
# PERTURBED: (PC) a release's range string is every console's -> range_for: both_upto on the PS4 gives 5.05-12.02, want -11.00
# PERTURBED: (page) the same eight on phbFwRangeFor -> range_for, as the PC's (each its own line of PAGE_EDITS)
# PERTURBED: (notes) a sentence that doubts it still states a range -> "Does not support firmware 14.00-14.42" gives 14.00-14.42
# PERTURBED: (notes) two different ranges give the first -> the 14xx-build note and the changelog of two releases give one
# PERTURBED: (notes) a PS4's range is taken for the PS5's -> "Support PS4 FW 5.05-12.02" gives 5.05-12.02
# PERTURBED: (notes) the list phrasing takes the PS4's range too -> "FW PS5 1.00-14.42, PS4 1.00-14.04" gives ""
# PERTURBED: (notes) the same firmwares said twice are two ranges -> "1.00-14.42" with "up to 14.42" gives ""
# PERTURBED: (kv) remember_version replaces a record whole again (B9) -> "kv: remember_version proving another version of
#            known bytes keeps the record's own range and the rest of it (B9)"
# PERTURBED: (kv) remember_version writes no range down -> "kv: ...writes down the range a release states of bytes it never knew"
# PERTURBED: (kv) ...writes a range over one that is there -> "kv: ...but never over a range that is there"
# PERTURBED: (kv) ...leaves a known version with no range as it is -> "kv: ...and of bytes known by the same version whose record names none"
# PERTURBED: (kv) ...writes a range it cannot read -> "kv: ...nor one that cannot be read (the version is)"
# 4.0.3, too - what a release states is ADDED TO the entry's range, and the notes reader reads lists whole,
# reads no test report as a limit, gives the PS4 its own and trusts no range the notes name a firmware outside of; watched red:
# PERTURBED: (PC) a release's words taken in place of the entry's range (the earlier rule) -> range_for: ftng 1.16.3-ng
#            stated 14.00-14.50 gives 14.00-14.50 (the 13.60 PS5 refused), want 1.00-14.50; both_upto's dict gives 5.05-12.02
# PERTURBED: (PC) a statement above 13.60 alone is the range of a build its entry says nothing of -> range_for: plain stated
#            14.00-14.42 gives 14.00-14.42, want None
# PERTURBED: (PC) the union fills the entry's gaps -> range_for: omni + 14.00-14.42 gives 7.00-14.42; gap gives 3.00-14.42
# PERTURBED: (PC) spans that touch stay two -> range_for: omni + 13.61-14.00 gives 7.00-13.60,13.61-14.00, want 7.00-14.00
# PERTURBED: (page) the same four on phbFwRangeFor -> range_for, as the PC's (each its own line of PAGE_EDITS)
# PERTURBED: (notes) a list cut to its first span -> "Supports Firmware 1.00-13.60, 14.00-14.42" gives "", want both spans
# PERTURBED: (notes) a console's list stops at a span that names no console -> "FW PS5 1.00-13.60, 14.00-14.42" gives ""
# PERTURBED: (notes) a test report beside "up to" read as a limit -> "Tested on firmware up to 13.60" gives -13.60
# PERTURBED: (notes) ...beside a console's list -> "Tested FW: PS5 1.00-13.60" gives 1.00-13.60
# PERTURBED: (notes) a range said of a PS4 after it is the PS5's -> "Firmware up to 12.02 (PS4)" gives -12.02
# PERTURBED: (notes) a firmware named outside the range let through -> "...1.00-13.60. Also works on 14.00-14.42" gives 1.00-13.60
# PERTURBED: (notes) a PS4's firmwares stand against the PS5's range -> "Supports FW 14.00-14.42 (PS4: 9.00-12.02)" gives ""
# PERTURBED: (notes) the list phrasing takes the PS4's range too (re-aimed at the new list reader) -> "Firmware: PS4 5.05-12.02 /
#            PS5 14.00-14.42" gives 5.05-12.02,14.00-14.42; the said-twice case now pairs two phrases that state one range
"""Gate: ONE FIRMWARE RULE, three implementations, one case table (4.0.2).

WHY THIS EXISTS. A PS5 on 14.42 runs builds made for 14.xx, and a build made for 13.60 and below does nothing there -
or, for kstuff, worse: Kstuff-NG v1.06 publishes kstuff.elf (13.60 and below) and kstuff-14xx.elf (14.00 to 14.42),
one marker and one version, and "neither one checks that it's on the right firmware". Every lane - the PC, the page
on any console, both consoles by themselves - has to give the same answer to "which build is this console's?", so the
rule is written three times and held to ONE table, tools/fixtures/fw_cases.json:

  * the PC     companion/payloads.py: fw_parse, fw_num, fw_str, fw_in, fw_range_for, fw_variant, fw_verdict, the
               firmware half of pick_asset, and the name rule in proc_stem;
  * the page   web/index.html: phbFwParse ... phbFwVerdict, phbPickAsset and phbStem, lifted out and run in node;
  * consoles   shared/pms_fw.h (pms_fw_parse, pms_fw_from_bcd, pms_fw_in, pms_fw_str) and the two stem rules -
               pm_stem in ps5-app/onconsole/server.c and p4_stem in ps4-app/onconsole/server_ps4.c - lifted out,
               compiled in WSL (else with this PC's gcc) and run; and the header through both console toolchains
               (-Wall -Wextra -Werror, into /tmp) when WSL has them.

AND THE DATA THAT SHIPS: curated.json's fw_range / variants / fw_since / fw_layer and known-versions.json's per-build
fw_range are read by the real rule - Kstuff-NG's two builds picked per firmware on both lanes, Payload Manager as its
project publishes it never fitting 14.40/14.42, the El Nino installer named as itself and not as PLK's WebKit
installer, and the two v1.06 builds kept as two builds on this PC (_builds, _best_copy). gen_payload_catalog's new
refusals, its fw_known table and its field check are run over broken copies of the table. And the name rule moves
no name that ends in no firmware family and no pre-release tag: every payload name the shipped tables (curated.json,
known-versions.json, the catalogue) and tools/fixtures hold keeps the stem 4.0.1 gave it, and against the rule before
the pre-release tag exactly the names whose stem ends in "<version>-pre" (and 7 to 40 hex characters) move - PLK's
webkit-autoloader-installer_v0.9.1-pre-8736bec among them, which the folder scan now makes one program with its
v0.8.4 (_builds).

    python tools/test_fw_rule.py                 # everything, the perturbations included
    python tools/test_fw_rule.py --quick         # without the perturbations
    python tools/test_fw_rule.py --no-consoles   # without the two console toolchains
"""
import argparse
import copy
import importlib.util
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
os.environ["PMS_TEST_MODE"] = "1"
_CFG = tempfile.mkdtemp(prefix="pms-fwrule-cfg-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG, "config.json")
sys.path.insert(0, os.path.join(ROOT, "companion"))
sys.path.insert(0, HERE)
import check_web                                                                        # noqa: E402
import payloads as P                                                                    # noqa: E402

CASES_PATH = os.path.join(HERE, "fixtures", "fw_cases.json")
RELEASES_PATH = os.path.join(HERE, "fixtures", "releases.json")
PAYLOADS_PY = os.path.join(ROOT, "companion", "payloads.py")
GEN_PY = os.path.join(HERE, "gen_payload_catalog.py")
WEB = os.path.join(ROOT, "web", "index.html")
FW_H = os.path.join(ROOT, "shared", "pms_fw.h")
PS5_C = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
PS4_C = os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")
CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")
CATALOG = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")

SECTIONS = ("parse", "num", "str", "in", "range_for", "variant", "verdict", "pick", "stem", "fix")
PAGE_FNS = ("phbFwParse", "phbFwNum", "phbFwStr", "phbFwSpans", "phbFwIn", "phbFwPick", "phbFwVariants",
            "phbFwAssetIs", "phbFwRangeFor", "phbFwVariant", "phbFwVerdict", "phbPickAsset", "phbStem")
SKIP = "__skip"

fails = []
count = [0]


def ok(cond, what, detail=""):
    count[0] += 1
    if not cond:
        fails.append(what)
        line = "  FAIL: %s%s" % (what, (" - " + str(detail)[:700]) if detail != "" else "")
        enc = getattr(sys.stdout, "encoding", None) or "utf-8"
        print(line.encode(enc, "replace").decode(enc, "replace"))


def read(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def load_cases():
    with io.open(CASES_PATH, encoding="utf-8") as f:
        return json.load(f)


def release_of(C, spec):
    repo, tag = spec
    return next(r for r in C["releases"][repo] if r.get("tag") == tag)


def wants(C):
    """{section: [want, ...]} - the fixpoint section wants True for every name."""
    out = dict((s, [c["want"] for c in C[s]]) for s in SECTIONS if s != "fix")
    out["fix"] = [True] * len(C["stem"])
    return out


def red(C, got, sections=SECTIONS, skip_pc_only=False):
    """[(section, index, what the case says, got, want)] for every case a lane answered differently."""
    W, out = wants(C), []
    for s in sections:
        for i, (g, w) in enumerate(zip(got.get(s) or [], W[s])):
            if g == SKIP:
                continue
            if g != w:
                case = C["stem"][i] if s == "fix" else C[s][i]
                out.append((s, i, case, g, w))
        if len(got.get(s) or []) != len(W[s]) and s in got:
            out.append((s, -1, "the lane answered %d of %d cases" % (len(got[s]), len(W[s])), None, None))
    return out


def say_red(rows, limit=6):
    return "; ".join("%s[%d] %s: got %r, want %r" % (s, i, json.dumps(c)[:140] if not isinstance(c, str) else c, g, w)
                     for s, i, c, g, w in rows[:limit]) + (" ... and %d more" % (len(rows) - limit) if len(rows) > limit else "")


# =================================================================================================
# THE PC
# =================================================================================================
def py_answers(M, C):
    """Every case of the table through one payloads module - the real one, or a perturbed copy of it."""
    C = copy.deepcopy(C)
    items, kv = C["items"], C["kv"]
    saved = M.known_versions
    M.known_versions = lambda root=None: kv
    out = {}
    try:
        def guard(fn):
            try:
                return fn()
            except Exception as e:                                       # noqa: BLE001
                return "raised %s: %s" % (type(e).__name__, e)
        out["parse"] = [guard(lambda c=c: M.fw_parse(c["in"])) for c in C["parse"]]
        out["num"] = [guard(lambda c=c: M.fw_num(c["in"])) for c in C["num"]]
        out["str"] = [guard(lambda c=c: M.fw_str(c["in"])) for c in C["str"]]
        out["in"] = [guard(lambda c=c: M.fw_in(c["rng"], c["fw"])) for c in C["in"]]
        out["range_for"] = [guard(lambda c=c: M.fw_range_for(items[c["item"]], c.get("platform"), c.get("version"),
                                                              c.get("sha"), c.get("asset"), kv, stated=c.get("stated")))
                            for c in C["range_for"]]

        def variant(c):
            it = items[c["item"]]
            v = M.fw_variant(it, c["fw"], c["platform"]) if "platform" in c else M.fw_variant(it, c["fw"])
            if v is None or v == "unknown":
                return v
            return next((i for i, x in enumerate(it.get("variants") or []) if x is v), "a variant not of the item")
        out["variant"] = [guard(lambda c=c: variant(c)) for c in C["variant"]]
        out["verdict"] = [guard(lambda c=c: M.fw_verdict(items[c["item"]], c["fw"], c.get("platform"), c.get("version"),
                                                          c.get("sha"), c.get("asset"), kv)) for c in C["verdict"]]

        def pick(c):
            it, var = items[c["item"]], c.get("variant")
            if isinstance(var, int) and not isinstance(var, bool):
                var = it["variants"][var]
            a = M.pick_asset(release_of(C, c["release"]), it, fw=c.get("fw"), variant=var)
            return a.get("name") if a else None
        out["pick"] = [guard(lambda c=c: pick(c)) for c in C["pick"]]
        out["stem"] = [guard(lambda c=c: M.proc_stem(c["in"])) for c in C["stem"]]
        out["fix"] = [guard(lambda c=c: M.proc_stem(M.proc_stem(c["in"]) + ".elf") == M.proc_stem(c["in"])) for c in C["stem"]]
    finally:
        M.known_versions = saved
    return out


# =================================================================================================
# WHAT A RELEASE'S NOTES SAY OF FIRMWARE, AND WHAT IS WRITTEN DOWN OF IT (4.0.3, the PC alone)
# =================================================================================================
def notes_answers(M, C):
    """payloads._notes_of(text, html)["fw_said"] - what fw_from_notes reads out of each "notes" case of the table."""
    out = []
    for c in C.get("notes") or []:
        try:
            out.append(M._notes_of(c.get("text"), c.get("html"))["fw_said"])
        except Exception as e:                                           # noqa: BLE001
            out.append("raised %s: %s" % (type(e).__name__, e))
    return out


def notes_red(C, got):
    return [(i, c.get("text"), g, c.get("want")) for i, (c, g) in enumerate(zip(C.get("notes") or [], got)) if g != c.get("want")]


def kv_record_checks(M):
    """[(ok, what, detail)] - remember_version adds to a record and never replaces it whole (U4 B9), writes down the range a
    release states of bytes whose record names none (and nothing it cannot read), and fw_known_live is every range the table
    of proven versions gives - in a table of a temporary root, never this repository's."""
    out = []
    d = tempfile.mkdtemp(prefix="pms-fwrule-kv-")
    A, B, X, F = "a" * 64, "b" * 64, "e" * 64, "f" * 64
    try:
        os.makedirs(os.path.join(d, "assets", "payloads"))
        path = os.path.join(d, "assets", "payloads", "known-versions.json")
        with io.open(path, "w", encoding="utf-8") as f:
            json.dump({"versions": {A: {"version": "1.0", "from": "x/a", "asset": "a.elf", "fw_range": "-13.60", "note": "by hand"},
                                    X: {"version": "2.0", "from": "x/x", "asset": "x.elf"}}}, f)

        def table():
            with io.open(path, encoding="utf-8") as f:
                return json.load(f)["versions"]
        r1 = M.remember_version({"sha256": A}, "1.1", "x/a", "a.elf", root=d)
        rec = table().get(A) or {}
        out.append((r1 is True and rec.get("version") == "1.1" and rec.get("fw_range") == "-13.60" and rec.get("note") == "by hand",
                    "kv: remember_version proving another version of known bytes keeps the record's own range and the rest of it (B9)",
                    rec))
        r2 = M.remember_version({"sha256": B}, "2.0", "x/b", "b.elf", root=d, fw_range="1.00-14.42")
        out.append((r2 is True and (table().get(B) or {}).get("fw_range") == "1.00-14.42",
                    "kv: ...writes down the range a release states of bytes it never knew", table().get(B)))
        r3 = M.remember_version({"sha256": X}, "2.0", "x/x", "x.elf", root=d, fw_range="-14.42")
        out.append((r3 is True and (table().get(X) or {}).get("fw_range") == "-14.42",
                    "kv: ...and of bytes known by the same version whose record names none", table().get(X)))
        M.remember_version({"sha256": A}, "1.2", "x/a", "a.elf", root=d, fw_range="1.00-14.42")
        out.append(((table().get(A) or {}).get("fw_range") == "-13.60" and (table().get(A) or {}).get("version") == "1.2",
                    "kv: ...but never over a range that is there", table().get(A)))
        M.remember_version({"sha256": F}, "3.0", "x/f", "f.elf", root=d, fw_range="14.42-13.60")
        out.append(("fw_range" not in (table().get(F) or {}) and (table().get(F) or {}).get("version") == "3.0",
                    "kv: ...nor one that cannot be read (the version is)", table().get(F)))
        live = M.fw_known_live(M.known_versions(root=d))
        out.append((live == {A: {"fw_range": "-13.60"}, B: {"fw_range": "1.00-14.42"}, X: {"fw_range": "-14.42"}},
                    "kv: fw_known_live is every proven build's range - what the panel's answer hands the page", live))
    except Exception as e:                                               # noqa: BLE001
        out.append((False, "kv: the record checks run", repr(e)))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return out


_LOADED = [0]


def load_module(path, text, name):
    """A module made from `text` (a perturbed copy of `path`), imported under `name` from a temporary file."""
    _LOADED[0] += 1
    d = tempfile.mkdtemp(prefix="pms-fwrule-mod-")
    p = os.path.join(d, "%s_%d.py" % (name, _LOADED[0]))
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    spec = importlib.util.spec_from_file_location("%s_%d" % (name, _LOADED[0]), p)
    m = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(m)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return m


# =================================================================================================
# THE PAGE
# =================================================================================================
class Page(object):
    """The page's main script, its functions findable by name (strings, comments and regex literals blanked to
    find the braces - check_web's own reader)."""

    def __init__(self, html):
        self.html = html
        blocks = check_web.script_blocks(html)
        self.js = max(blocks, key=lambda b: len(b[1]))[1]
        self.code, _t = check_web.code_only(self.js)

    def fn(self, name):
        m = re.search(r"(?:^|[^\w$.])function\s+%s\s*\(" % re.escape(name), self.code)
        if not m:
            return ""
        at = self.code.index("function", m.start())
        d = 0
        for j in range(self.code.index("{", m.end()), len(self.code)):
            c = self.code[j]
            if c == "{":
                d += 1
            elif c == "}":
                d -= 1
                if d == 0:
                    return self.js[at:j + 1]
        return ""


def page_source(html):
    """{name: the function's text} for every function the table asks of the page."""
    pg = Page(html)
    return dict((n, pg.fn(n)) for n in PAGE_FNS)


PAGE_RUNNER = r"""
var C=@@CASES@@;
var OUT={}, SKIP="__skip";
function g(f){ try{ return f(); }catch(e){ return "raised "+String(e&&e.message||e); } }
function idx(it,v){ if(v===null || v==="unknown") return v; var i=(it.variants||[]).indexOf(v); return i<0?"a variant not of the item":i; }
function rel(spec){ var l=C.releases[spec[0]], i; for(i=0;i<l.length;i++) if(l[i].tag===spec[1]) return l[i]; return null; }
OUT.parse=C.parse.map(function(c){ return g(function(){ return phbFwParse(c["in"]); }); });
OUT.num=C.num.map(function(c){ return g(function(){ return phbFwNum(c["in"]); }); });
OUT.str=C.str.map(function(c){ return g(function(){ return phbFwStr(c["in"]); }); });
OUT["in"]=C["in"].map(function(c){ return g(function(){ return phbFwIn(c.rng,c.fw); }); });
OUT.range_for=C.range_for.map(function(c){ return g(function(){
  return phbFwRangeFor(C.items[c.item],c.platform,c.version,c.sha,c.asset,C.kv,c.stated); }); });
OUT.variant=C.variant.map(function(c){ return g(function(){
  var it=C.items[c.item]; return idx(it,phbFwVariant(it,c.fw,c.platform)); }); });
OUT.verdict=C.verdict.map(function(c){ return g(function(){
  return phbFwVerdict(C.items[c.item],c.fw,c.platform,c.version,c.sha,c.asset,C.kv); }); });
OUT.pick=C.pick.map(function(c){ if(c.pc_only) return SKIP; return g(function(){
  var it=C.items[c.item], v=c.variant;
  if(typeof v==="number") v=it.variants[v];
  var a=phbPickAsset(rel(c.release),it,c.fw,v); return a?a.name:null; }); });
OUT.stem=C.stem.map(function(c){ return g(function(){ return phbStem(c["in"]); }); });
OUT.fix=C.stem.map(function(c){ return g(function(){ var s=phbStem(c["in"]); return phbStem(s+".elf")===s; }); });
console.log(JSON.stringify(OUT));
"""


def run_node(js):
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=120)
    except (OSError, subprocess.SubprocessError) as e:
        return None, "node did not run: %s" % e
    finally:
        try:
            os.unlink(f.name)
        except OSError:
            pass
    lines = [ln for ln in (r.stdout or "").splitlines() if ln.strip()]
    if r.returncode != 0 or not lines:
        return None, ((r.stderr or "") + (r.stdout or ""))[-900:]
    try:
        return json.loads(lines[-1]), ""
    except ValueError:
        return None, lines[-1][:400]


def page_answers(fns, C):
    js = "\n".join(fns[n] for n in PAGE_FNS) + "\n" + PAGE_RUNNER.replace("@@CASES@@", json.dumps(C))
    return run_node(js)


# =================================================================================================
# THE CONSOLES
# =================================================================================================
def lift_c(src, name):
    """`static void <name>(const char *name, char *out, size_t outsz) {...}` out of a console's source, by its braces."""
    head = "static void %s(const char *name, char *out, size_t outsz) {" % name
    i = src.find(head)
    if i < 0:
        return ""
    d = 0
    for j in range(i, len(src)):
        if src[j] == "{":
            d += 1
        elif src[j] == "}":
            d -= 1
            if d == 0:
                return src[i:j + 1]
    return ""


def c_str(s):
    return json.dumps(s)        # ASCII only in this table: JSON's escapes are C's


def c_program(header, pm_stem, p4_stem, C):
    """One C program that asks the header and both stem rules every case they can be asked, and prints
    "<section>\t<index>\t<answer>" per case."""
    rows = []
    for i, c in enumerate(C["parse"]):
        x = c["in"]
        if x is None:
            rows.append('  printf("parse\\t%d\\t%%d\\n", pms_fw_parse(NULL));' % i)
        elif isinstance(x, str):
            rows.append('  printf("parse\\t%d\\t%%d\\n", pms_fw_parse(%s));' % (i, c_str(x)))
        elif isinstance(x, int) and not isinstance(x, bool) and 0 <= x <= 0xFFFFFFFF:
            rows.append('  printf("parse\\t%d\\t%%d\\n", pms_fw_from_bcd(%du));' % (i, x))
    for i, c in enumerate(C["str"]):
        x = c["in"]
        if isinstance(x, int) and not isinstance(x, bool) and 0 <= x <= 65535:
            rows.append('  { char b[16]; printf("str\\t%d\\t%%s\\n", pms_fw_str(%d, b, sizeof(b))); }' % (i, x))
    for i, c in enumerate(C["in"]):
        r = c["rng"]
        if r is not None and not isinstance(r, str):
            continue
        n = P.fw_num(c["fw"])
        rows.append('  printf("in\\t%d\\t%%d\\n", pms_fw_in(%s, %d));' % (i, "NULL" if r is None else c_str(r),
                                                                         -1 if n is None else n))
    for i, c in enumerate(C["stem"]):
        for tag, fn in (("5", "pm_stem"), ("4", "p4_stem")):
            if tag == "5" and c.get("no_ps5"):
                continue
            rows.append('  { char o[256], o2[256], again[300]; %s(%s, o, sizeof(o)); printf("stem%s\\t%d\\t%%s\\n", o);'
                        ' snprintf(again, sizeof(again), "%%s.elf", o); %s(again, o2, sizeof(o2));'
                        ' printf("fix%s\\t%d\\t%%d\\n", strcmp(o, o2) == 0); }' % (fn, c_str(c["in"]), tag, i, fn, tag, i))
    return ("#include <stdio.h>\n#include <string.h>\n\n" + header + "\n\n" + pm_stem + "\n\n" + p4_stem +
            "\n\nint main(void) {\n" + "\n".join(rows) + "\n  return 0;\n}\n")


def c_answers(out, C):
    """{section: [answer per case, SKIP where the C was not asked]} out of the program's lines, for each console's
    half: the header's sections, then stem/fix by the PS5's rule (stem5) and by the PS4's (stem4)."""
    got = {"parse": [SKIP] * len(C["parse"]), "str": [SKIP] * len(C["str"]), "in": [SKIP] * len(C["in"])}
    for k in ("stem5", "stem4", "fix5", "fix4"):
        got[k] = [SKIP] * len(C["stem"])
    for line in (out or "").splitlines():
        parts = line.split("\t")
        if len(parts) != 3 or parts[0] not in got:
            continue
        sec, i, v = parts[0], int(parts[1]), parts[2]
        if sec in ("parse", "in"):
            v = int(v)
            v = (None if v == -1 else v) if sec == "parse" else {1: True, 0: False, -1: None}.get(v, v)
        elif sec.startswith("fix"):
            v = v == "1"
        got[sec][i] = v
    return got


def c_red(C, got):
    """The cases a console answered differently, as red() reports them."""
    out = red(C, {"parse": got["parse"], "str": got["str"], "in": got["in"]}, ("parse", "str", "in"))
    for tag in ("5", "4"):
        out += [(s + ("(PS5)" if tag == "5" else "(PS4)"), i, c, g, w) for s, i, c, g, w in
                red(C, {"stem": got["stem" + tag], "fix": got["fix" + tag]}, ("stem", "fix"))]
    return out


def wsl_path(p):
    p = os.path.abspath(p).replace("\\", "/")
    return "/mnt/%s%s" % (p[0].lower(), p[2:])


def run_c_many(programs):
    """Compile and run each program (C source text): [(output, "") or (None, why)], in order. WSL's gcc first - one
    call for all of them - else this PC's gcc; (None, "skip") for each when neither is there."""
    work = tempfile.mkdtemp(prefix="pms-fwrule-c-")
    try:
        names = []
        for k, src in enumerate(programs):
            p = os.path.join(work, "p%d.c" % k)
            with io.open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(src)
            names.append(p)
        flags = "-std=c99 -Wall -Wextra -Werror -O1"
        if shutil.which("wsl"):
            script = ["set +e"]
            for k, p in enumerate(names):
                script.append('echo "@@BEGIN %d"; exe=/tmp/pms-fwrule-$$-%d; if gcc %s -o "$exe" "%s" 2>&1; then "$exe";'
                              ' echo "@@RC $?"; else echo "@@CC"; fi; rm -f "$exe"' % (k, k, flags, wsl_path(p)))
            try:
                r = subprocess.run(["wsl", "-e", "bash", "-lc", "\n".join(script)], capture_output=True, timeout=600)
                text = r.stdout.decode("utf-8", "replace")
            except (OSError, subprocess.SubprocessError) as e:
                text = ""
                print("  (WSL did not answer: %s - this PC's gcc is asked instead)" % e)
            if "@@BEGIN 0" in text:
                outs = []
                for k in range(len(names)):
                    m = re.search(r"@@BEGIN %d\n(.*?)(?=@@BEGIN %d\n|\Z)" % (k, k + 1), text, re.S)
                    body = m.group(1) if m else ""
                    if "@@CC" in body or "@@RC 0" not in body:
                        outs.append((None, "does not compile or run cleanly: " + body[-1500:]))
                    else:
                        outs.append((body.split("@@RC")[0], ""))
                return outs
        gcc = shutil.which("gcc")
        if not gcc:
            return [(None, "skip")] * len(names)
        outs = []
        for k, p in enumerate(names):
            exe = os.path.join(work, "p%d.exe" % k)
            r = subprocess.run([gcc] + flags.split() + ["-o", exe, p], capture_output=True, text=True)
            if r.returncode != 0:
                outs.append((None, "does not compile cleanly: " + (r.stderr or r.stdout)[:1500]))
                continue
            r = subprocess.run([exe], capture_output=True, text=True, timeout=60)
            outs.append(((r.stdout or ""), "") if r.returncode == 0 else (None, "exit %d" % r.returncode))
        return outs
    finally:
        shutil.rmtree(work, ignore_errors=True)


TU_HEADER = '#include "pms_fw.h"\nint pms_fw_tu_probe(void);\nint pms_fw_tu_probe(void) {\n' \
            '    char b[8];\n    return pms_fw_in("1.00-13.60,14.00-14.42", pms_fw_parse("14.42")) +\n' \
            '           pms_fw_from_bcd(0x14420001u) + (pms_fw_str(1442, b, sizeof(b))[0] == \'1\');\n}\n'


def console_compile():
    """shared/pms_fw.h through the PS5 and the PS4 toolchains, into /tmp only."""
    if not shutil.which("wsl"):
        print("  consoles: SKIP - no WSL here, the console toolchains were not tried")
        return
    work = tempfile.mkdtemp(prefix="pms-fwrule-tc-")
    try:
        with io.open(os.path.join(work, "use.c"), "w", encoding="utf-8", newline="\n") as f:
            f.write(TU_HEADER)
        script = r'''
export LD_LIBRARY_PATH="$HOME/clang18/usr/lib/llvm-18/lib:$HOME/clang18/usr/lib/x86_64-linux-gnu"
export PATH="$HOME/bin:$PATH"
for pair in "PS5:$HOME/sdk/ps5-payload-sdk/bin/prospero-clang" "PS4:$HOME/sdk/ps4-payload-sdk/bin/orbis-clang"; do
  name="${pair%%:*}"; cc="${pair#*:}"
  if [ ! -x "$cc" ]; then echo "$name: MISSING"; continue; fi
  o="/tmp/pms-fwrule-$name-$$.o"
  if "$cc" -std=c99 -Wall -Wextra -Werror -I"SHARED" -c "WORK/use.c" -o "$o" > "/tmp/pms-fwrule-$$.log" 2>&1; then
    echo "$name: OK"
  else
    echo "$name: FAIL"; sed -n 1,30p "/tmp/pms-fwrule-$$.log"
  fi
  rm -f "$o" "/tmp/pms-fwrule-$$.log"
done
'''.replace("SHARED", wsl_path(os.path.dirname(FW_H))).replace("WORK", wsl_path(work))
        r = subprocess.run(["wsl", "-e", "bash", "-lc", script], capture_output=True, timeout=300)
        out = r.stdout.decode("utf-8", "replace").strip()
        for line in out.splitlines():
            if line.endswith(": OK"):
                print("  consoles: the %s toolchain compiles shared/pms_fw.h (-Wall -Wextra -Werror)" % line[:3])
            elif line.endswith(": MISSING"):
                print("  consoles: SKIP %s - its SDK is not in WSL" % line[:3])
        bad = [ln for ln in out.splitlines() if ": FAIL" in ln]
        ok(not bad and bool(out), "shared/pms_fw.h compiles with both console toolchains, warnings as errors",
           out[-1500:] or r.stderr.decode("utf-8", "replace")[:300])
    finally:
        shutil.rmtree(work, ignore_errors=True)


# =================================================================================================
# THE NAME RULE MOVES NO NAME THAT ENDS IN NO FIRMWARE FAMILY
# =================================================================================================
_FAMILY_RE = re.compile(r"[-_. ]?1[0-9]\.?xx\Z")


def old_stem(name):
    """The stem rule of 4.0.1, as it was: what every name without a firmware family must still give."""
    n = (name or "").strip().lower()
    if n.endswith((".elf", ".bin")):
        n = n[:-4]
    for _round in range(4):
        m = re.sub(r"[-_](ps4|ps5)$", "", n)
        m = re.sub(r"[-_]v?\d+(\.\d+)*[a-z0-9]*$", "", m)
        if m == n:
            break
        n = m
    return n


def stage_a_stem(name):
    """The stem rule before the pre-release tag (4.0.1's and the firmware family on the end): what every name with no
    pre-release tag after its version must still give."""
    n = (name or "").strip().lower()
    if n.endswith((".elf", ".bin")):
        n = n[:-4]
    for _round in range(4):
        m = re.sub(r"[-_](ps4|ps5)$", "", n)
        m = re.sub(r"[-_]v?\d+(\.\d+)*[a-z0-9]*$", "", m)
        f = re.sub(r"[-_. ]?1[0-9]\.?xx\Z", "", m)
        if f:
            m = f
        if m == n:
            break
        n = m
    return n


# A version and a pre-release tag right after it, at the end of a stem: "_v0.9.1-pre-8736bec", "-1.0-pre".
_PRE_RE = re.compile(r"[-_]v?\d+(\.\d+)*[a-z0-9]*-pre(-[0-9a-f]{7,40})?\Z")


def real_names():
    """Every payload file name the shipped tables know: known-versions' assets, curated assets and file_as names,
    and every asset of tools/fixtures/releases.json."""
    names = set()
    for rec in (P.known_versions() or {}).values():
        if isinstance(rec, dict) and rec.get("asset"):
            names.add(os.path.basename(str(rec["asset"])))
    cur = json.load(io.open(CURATED, encoding="utf-8"))
    for table in ("payloads", "homebrews"):
        for c in (cur.get(table) or {}).values():
            if not isinstance(c, dict):
                continue
            if c.get("asset"):
                names.add(str(c["asset"]) + str(c.get("ext") or ".elf"))
            if c.get("file_as"):
                names.add(str(c["file_as"]))
            for v in c.get("variants") or []:
                if isinstance(v, dict) and v.get("file_as"):
                    names.add(str(v["file_as"]))
    rels = json.load(io.open(RELEASES_PATH, encoding="utf-8"))
    for k, v in rels.items():
        for r in ([v] if isinstance(v, dict) and "assets" in v else []) + \
                 [x for lst in (v.values() if k == "_lists" else []) for x in lst]:
            for a in r.get("assets") or []:
                names.add(str(a.get("name") or ""))
    return sorted(n for n in names if n.lower().endswith((".elf", ".bin")))


def every_name():
    """real_names() and every other payload name a shipped table or a fixture holds: any string that ends in .elf or
    .bin, and any `asset` with its `ext` (.elf when none), in curated.json, known-versions.json, the catalogue and every
    file of tools/fixtures - by its last path part."""
    names = set(real_names())

    def walk(x):
        if isinstance(x, dict):
            a = x.get("asset")
            if isinstance(a, str) and a and not a.lower().endswith((".elf", ".bin")) and "/" not in a:
                names.add(a + (x.get("ext") if isinstance(x.get("ext"), str) and x.get("ext") else ".elf"))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, str) and x.lower().endswith((".elf", ".bin")):
            names.add(re.split(r"[\\/]", x)[-1])
    fix = os.path.join(HERE, "fixtures")
    for p in [CURATED, os.path.join(ROOT, "assets", "payloads", "known-versions.json"), CATALOG] + \
            [os.path.join(fix, f) for f in sorted(os.listdir(fix)) if f.endswith(".json")]:
        try:
            with io.open(p, encoding="utf-8") as f:
                walk(json.load(f))
        except (OSError, ValueError):
            continue
    return sorted(n for n in names if n.lower().endswith((".elf", ".bin")) and n[:-4].strip())


def name_checks(M):
    """[(ok, what, detail)]: what the name rule of `M` (the real payloads module or a perturbed copy) moves."""
    out, rn, names = [], real_names(), every_name()
    moved = [(n, old_stem(n), M.proc_stem(n)) for n in rn
             if not _FAMILY_RE.search(re.sub(r"\.(elf|bin)$", "", n.lower())) and not _PRE_RE.search(stage_a_stem(n))
             and old_stem(n) != M.proc_stem(n)]
    out.append((not moved and len(rn) >= 150, "the name rule moves no shipped name that ends in no firmware family and "
                "no pre-release tag (%d names)" % len(rn), moved[:6]))
    moved = [(n, old_stem(n), M.proc_stem(n)) for n in names if old_stem(n) != M.proc_stem(n)
             and not _FAMILY_RE.search(old_stem(n)) and not _PRE_RE.search(stage_a_stem(n))]
    out.append((not moved and len(names) > len(rn), "...nor any payload name a shipped table or a fixture holds, whose "
                "4.0.1 stem ends in neither (%d names)" % len(names), moved[:6]))
    # THE PRE-RELEASE TAG (4.0.2): against the rule before it, exactly the names whose stem ends in "<version>-pre" (and
    # 7 to 40 hex characters) move - each to the stem of what is left without the version - and PLK's is one of them
    tagged = set(n for n in names if _PRE_RE.search(stage_a_stem(n)))
    went = set(n for n in names if stage_a_stem(n) != M.proc_stem(n))
    wrong = [(n, M.proc_stem(n)) for n in sorted(tagged)
             if M.proc_stem(n) != M.proc_stem(_PRE_RE.sub("", stage_a_stem(n)) + ".elf")]
    out.append((went == tagged and not wrong and "webkit-autoloader-installer_v0.9.1-pre-8736bec.elf" in went,
                "the pre-release tag moves exactly the %d of %d names whose stem ends in a version and the tag, PLK's "
                "webkit-autoloader-installer_v0.9.1-pre-8736bec among them, each to the stem without its version"
                % (len(tagged), len(names)), (sorted(went ^ tagged)[:6], wrong[:4])))
    return out


# =================================================================================================
# THE GENERATOR: the new fields refused when they cannot be read, carried when they can
# =================================================================================================
def gen_checks(G, C, cur, kv):
    """[(ok, what, detail)] over gen_payload_catalog `G` (the real one or a perturbed copy)."""
    out = []

    def refuse(edit, what, word):
        c2 = copy.deepcopy(cur)
        edit(c2["payloads"])
        try:
            bad = G.refusals(c2)
        except Exception as e:                                           # noqa: BLE001
            bad = ["raised %s: %s" % (type(e).__name__, e)]
        out.append((any(word in b for b in bad), "gen refuses %s" % what, bad[:3]))

    try:
        base = G.refusals(cur)
    except Exception as e:                                               # noqa: BLE001
        base = ["raised %s: %s" % (type(e).__name__, e)]
    out.append((base == [], "gen: the real curated table says nothing it refuses", base[:4]))
    ng = "kstuff-ng"
    refuse(lambda p: p[ng]["variants"][1].__setitem__("default", True), "two default variants", "default")
    refuse(lambda p: p[ng]["variants"][0].pop("default"), "variants with no default", "default")
    refuse(lambda p: p[ng]["variants"][1].__setitem__("fw_range", "14.42-14.00"), "a variant range that cannot be read",
           "fw_range")
    refuse(lambda p: p[ng]["variants"][1].__setitem__("asset_name", "kstuff-15xx.elf"),
           "an asset_name no fixture release has a file for", "kstuff-15xx.elf")
    refuse(lambda p: p[ng]["variants"][1].__setitem__("fw_range", "13.00-14.42"), "two variants for one firmware",
           "overlap")
    refuse(lambda p: (p[ng]["variants"][0].pop("default"), p[ng]["variants"][1].__setitem__("default", True)),
           "a default that is not the file 4.0.1 picked", "4.0.1")
    refuse(lambda p: p[ng].__setitem__("variants", [p[ng]["variants"][0]]), "one variant alone", "variants")
    refuse(lambda p: p[ng]["variants"][1].__setitem__("file_as", "sub/kstuff-14xx.elf"),
           "a variant file_as that is a path, not one file's name", "one file's name")
    refuse(lambda p: p[ng]["variants"][1].__setitem__("asset_name", "/kstuff-(14xx\\.elf/"),
           "a variant asset_name that is no regex the rule can read", "no regex")
    refuse(lambda p: p[ng]["variants"][1].__setitem__("default", 1),
           "a variant default that is neither true nor left out", "a variant's default is")
    refuse(lambda p: p["onionhen"].__setitem__("fw_range", {"PS5": "13.60-4.03"}), "an entry range that cannot be read",
           "- a firmware range")
    refuse(lambda p: p["onionhen"].__setitem__("fw_range", {"PS3": "4.03-13.60"}), "a range keyed by no console",
           "- a firmware range")
    # (4.0.3: OnionHEN and the WebKit installer name the PS5 now - curated platform - so the two entries that still serve
    # both consoles, ftpsrv and nanoDNS, carry these cases)
    refuse(lambda p: p["ftpsrv"].__setitem__("fw_range", "1.00-13.60"), "a bare range on an entry for both consoles",
           "serves both consoles")
    refuse(lambda p: p["nanodns"]["fw_since"].__setitem__("0.4a", "1.00-14.42"),
           "a bare fw_since range on an entry for both consoles", "serves both consoles")
    refuse(lambda p: p["shadowmountplus"]["fw_since"].__setitem__("1.7beta13b", {"PS5": "14.42-14.00"}),
           "a fw_since range that cannot be read", "- a firmware range")
    refuse(lambda p: p["ftpsrv"]["fw_since"].__setitem__("latest", {"PS5": "1.00-14.42"}),
           "a fw_since version with no number in it", "has no number")
    refuse(lambda p: p["ftpsrv"]["fw_since"].__setitem__("v1.16.2-ng", {"PS5": "1.00-14.42"}),
           "two fw_since versions that are one", "are one version")
    refuse(lambda p: p["onionhen"].__setitem__("fw_layer", False), "fw_layer that is not true", "fw_layer is")
    refuse(lambda p: p["ftpsrv"].__setitem__("fw_since", "1.00-14.42"), "a fw_since that is no {version: range}",
           "fw_since is")
    refuse(lambda p: p[ng]["variants"][1].pop("asset_name"), "a variant with no asset_name", "has no asset_name")
    refuse(lambda p: p[ng].__setitem__("repo", "nobody/no-such-project"),
           "variants whose project has no release in tools/fixtures", "no release of")
    # a run number is a version: PS Patch System's tags are nothing else, and its fw_since key is one
    c2 = copy.deepcopy(cur)
    c2["payloads"]["ps-patch-system"]["fw_since"] = {"37549880588": "3.00-13.60", "38108724867": "3.00-13.60"}
    try:
        b2 = G.refusals(c2)
    except Exception as e:                                               # noqa: BLE001
        b2 = ["raised %s: %s" % (type(e).__name__, e)]
    out.append((b2 == [], "gen takes a fw_since version that is nothing but a number (a build run number)", b2[:3]))
    # the table of proven builds: a range there that cannot be read never ships
    kv2 = dict(kv)
    kv2["ee" * 32] = {"version": "1", "from": "x/y", "asset": "y.elf", "fw_range": "14.00-13.00"}
    try:
        kbad = G.known_refusals(kv2)
        kgood = G.known_refusals(kv)
        table = G.fw_known_table(kv)
    except Exception as e:                                               # noqa: BLE001
        kbad, kgood, table = ["raised %s" % e], ["raised %s" % e], {}
    out.append((any("ee" * 8 in b for b in kbad) and kgood == [],
                "gen refuses a known-versions.json range that cannot be read, and only that", (kbad[:2], kgood[:2])))
    want_t = dict((h, {"fw_range": r["fw_range"]}) for h, r in kv.items()
                  if isinstance(r, dict) and r.get("fw_range") is not None)
    out.append((table == want_t and bool(want_t), "gen's fw_known table is every proven build's range, by its sha256",
                (len(table), len(want_t))))
    # every new field reaches a row (lost_fields)
    row = {"kind": "payload", "platform": "PS5", "id": "onionhen", "curated_key": "onionhen"}
    lost = G.lost_fields({"items": [row]}, cur)
    out.append((any("fw_range" in x and "fw_layer" in x for x in lost),
                "gen's field check names a row that lacks fw_range and fw_layer", lost))
    # the build machine's second copy of one program never ships (the WebKit installer's v0.8.4 beside its pre-release)
    rows = [{"id": "webkit-autoloader-installer", "file": "webkit-autoloader-installer_v0.9.1-pre-8736bec.elf"},
            {"id": "webkit-autoloader-installer", "file": "webkit-autoloader-installer_v0.8.4.elf", "superseded": True,
             "have": False}, {"id": "ftpsrv"}]
    try:
        kept = G.shipped_items(rows)
    except Exception as e:                                               # noqa: BLE001
        kept = "raised %s" % e
    out.append((kept == [rows[0], rows[2]], "gen ships no superseded copy - one row per program", kept))
    return out


# =================================================================================================
# THE DATA THAT SHIPS, READ BY THE REAL RULE
# =================================================================================================
def item_of(cur, key):
    c = copy.deepcopy(cur["payloads"][key])
    c.setdefault("kind", "payload")
    c.setdefault("id", key)
    return c


def shipped_checks(M, C, cur, kv, fns):
    """The shipped catalogue data through the PC's rule `M` and the page's functions `fns`: [(ok, what, detail)]."""
    out = []
    ng = item_of(cur, "kstuff-ng")
    ng["platform"] = "PS5"
    r106 = release_of(C, ["EchoStretch/kstuff-ng", "v1.06"])
    picks = [(None, "kstuff.elf"), ("13.60", "kstuff.elf"), ("9.00", "kstuff.elf"), ("14.42", "kstuff-14xx.elf"),
             ("14.00", "kstuff-14xx.elf"), ("15.00", None), ("", "kstuff.elf")]
    got = [((M.pick_asset(r106, ng, fw=f) or {}).get("name")) for f, _w in picks]
    out.append((got == [w for _f, w in picks], "the shipped Kstuff-NG entry: v1.06's file per firmware on the PC "
                "(none, 13.60, 9.00, 14.42, 14.00, 15.00, unknown)", got))
    js = ("\n".join(fns[n] for n in PAGE_FNS) + "\nvar R=%s, IT=%s, F=%s;\nconsole.log(JSON.stringify(F.map(function(f){"
          "var a=phbPickAsset(R,IT,f); return a?a.name:null; })));\n" % (json.dumps(r106), json.dumps(ng),
                                                                         json.dumps([f for f, _w in picks])))
    pg, why = run_node(js)
    out.append((pg == [w for _f, w in picks], "...and the same files on the page", pg if pg is not None else why))
    # 13.60 AND BELOW IS 4.0.1: every payload entry that ships, out of every release the fixtures hold of its project,
    # picks on every firmware of 13.60 and below the very file 4.0.1 picked (pick_asset with no firmware) - PC and page
    import gen_payload_catalog as G
    low = ["1.00", "4.03", "9.00", "12.70", "13.60", 325058560]          # the last: 0x13600000, the console's own word
    lows, base_of = [], []
    for key in sorted(cur["payloads"]):
        c = cur["payloads"][key]
        if not isinstance(c, dict) or not c.get("repo"):
            continue
        plats = [c["platform"]] if c.get("platform") in ("PS4", "PS5") else ["PS5", "PS4"]
        for r in G.fixture_releases(c.get("repo")):
            for plat in plats:
                it = item_of(cur, key)
                it["platform"] = plat
                base = (M.pick_asset(r, it) or {}).get("name")
                base_of.append(base)
                lows.append((key, plat, r, it, base))
    pc_low = [(k, pl, r.get("tag"), f, (M.pick_asset(r, it, fw=f) or {}).get("name"), b)
              for k, pl, r, it, b in lows for f in low]
    bad_low = [x for x in pc_low if x[4] != x[5]]
    out.append((len(pc_low) >= 500 and any(b for b in base_of) and not bad_low,
                "13.60 and below is 4.0.1: every shipped payload entry picks 4.0.1's file out of every release the "
                "fixtures hold of its project, on every firmware of 13.60 and below (%d picks, the PC)" % len(pc_low),
                bad_low[:4]))
    js = ("\n".join(fns[n] for n in PAGE_FNS) + "\nvar L=%s, F=%s;\nconsole.log(JSON.stringify(L.map(function(x){"
          "return F.map(function(f){ var a=phbPickAsset(x[0],x[1],f); return a?a.name:null; }); })));\n"
          % (json.dumps([[r, it] for _k, _p, r, it, _b in lows]), json.dumps(low)))
    pg, why = run_node(js)
    bad_pg = [(lows[i][0], lows[i][1], lows[i][2].get("tag"), low[j], got, lows[i][4])
              for i, row in enumerate(pg or []) for j, got in enumerate(row) if got != lows[i][4]]
    out.append((pg is not None and len(pg) == len(lows) and not bad_pg,
                "...and the same files on the page (%d picks)" % (len(lows) * len(low)),
                bad_pg[:4] if pg is not None else why))
    vs = ng.get("variants") or []
    out.append((len(vs) == 2 and [v.get("default") for v in vs] == [True, None] and ng.get("fw_layer") is True
                and [v.get("asset_name") for v in vs] == ["kstuff.elf", "kstuff-14xx.elf"]
                and [M.fw_in(v.get("fw_range"), "13.60") for v in vs] == [True, False]
                and [M.fw_in(v.get("fw_range"), "14.42") for v in vs] == [False, True],
                "Kstuff-NG ships two variants - kstuff.elf (the default, 13.60 and below) and kstuff-14xx.elf "
                "(14.00 to 14.42) - and fw_layer", vs))
    real = M.known_versions()

    def verdict(key, fw, **kw):
        it = item_of(cur, key)
        return M.fw_verdict(it, fw, kw.pop("platform", it.get("platform") or "PS5"), kv=real, **kw)
    table = [
        (verdict("kstuff-ng", "14.42", sha="6dc551d67cbdf35fcaa5bf7f6f23c69e41b0304ebad8f32c5c5a19f1563663e3"), "other",
         "Kstuff-NG v1.06 kstuff.elf on 14.42"),
        (verdict("kstuff-ng", "14.42", sha="4774ca67f714d2ea2e26b7cd24f59ea949ecf51ecd3545908e84b903046df002"), "fits",
         "Kstuff-NG v1.06 kstuff-14xx.elf on 14.42"),
        (verdict("kstuff-ng", "13.60", sha="4774ca67f714d2ea2e26b7cd24f59ea949ecf51ecd3545908e84b903046df002"), "other",
         "...and on 13.60"),
        (verdict("kstuff-ng", "14.42", sha="e026e08c000faba8a9efc22e37380f689f4978133ed2bfaff7f2f7d863bb0d00"), "other",
         "the carried Kstuff-NG v1.04 on 14.42"),
        (verdict("kstuff-ng", "13.60", sha="e026e08c000faba8a9efc22e37380f689f4978133ed2bfaff7f2f7d863bb0d00"), "fits",
         "...and on 13.60"),
        (verdict("pldmgr", "14.42", sha="43817f3d8bc7ab7fde0d38b042b16bd5593999ffca00cbcceef0d9efde087e43"), "other",
         "Payload Manager 0.6.6 as its project publishes it, on 14.42"),
        (verdict("pldmgr", "14.42", sha="f1ae270dd4dfafba1a8f186f8437d0c0821fa4eaf9a91ddd25846a9da498102d"), "other",
         "Payload Manager 0.6.5, on 14.42"),
        (verdict("pldmgr", "14.23", sha="43817f3d8bc7ab7fde0d38b042b16bd5593999ffca00cbcceef0d9efde087e43"), "fits",
         "Payload Manager 0.6.6 on 14.23"),
        (verdict("pldmgr", "14.42", sha="d763c9d43f9c2a1ad0c26a74804761ee30a7200873a5d4099a798e32993dd19c"), "fits",
         "the El Nino rebuild of Payload Manager 0.6.6 on 14.42"),
        (verdict("pldmgr", "14.42"), "unknown", "a Payload Manager nothing names, on 14.42"),
        (verdict("onionhen", "14.42"), "other", "OnionHEN on 14.42"), (verdict("onionhen", "13.60"), "fits", "OnionHEN on 13.60"),
        (verdict("onionhen", "9.00", platform="PS4"), "unknown", "OnionHEN on a PS4: its range names the PS5"),
        (verdict("webkit-autoloader-installer", "14.42", version="0.8.4"), "other", "PLK's WebKit installer 0.8.4 on 14.42"),
        (verdict("webkit-autoloader-installer", "14.42", version="0.9.1"), "other",
         "...its 0.9.1 pre-release on 14.42 (nothing since 0.8.4 says otherwise)"),
        (verdict("webkit-autoloader-installer", "13.60", version="0.8.4"), "fits", "...0.8.4 on 13.60"),
        (verdict("webkit-autoloader-installer", "5.00", version="0.8.0"), "unknown",
         "...0.8.0 on 5.00, which its own notes leave out - never fits"),
        (verdict("webkit-autoloader-installer", "14.42"), "unknown", "...a copy no version names"),
        (verdict("webkit-autoloader-installer", "9.00", platform="PS4", version="0.8.4"), "unknown",
         "...on a PS4: nothing said"),
        (verdict("ps-patch-system", "14.42", version="38108724867"), "other", "PS Patch System of 2026-10-11 on 14.42"),
        (verdict("ps-patch-system", "13.60", version="37549880588"), "fits", "PS Patch System of 2026-10-07 on 13.60"),
        (verdict("ps-patch-system", "13.60", version="34252662366"), "unknown",
         "an older PS Patch System on 13.60, which its release did not have yet - never fits"),
        (verdict("elnino-autoloader", "13.60"), "other", "the El Nino installer on 13.60"),
        (verdict("elnino-autoloader", "14.42"), "fits", "the El Nino installer on 14.42"),
        (verdict("elkerninostuff", "13.60"), "other", "ElKerninoStuff on 13.60"),
        (verdict("elkerninostuff", "14.42"), "fits", "ElKerninoStuff on 14.42"),
        (verdict("ftpsrv", "14.42", platform="PS5", version="1.16.2-ng"), "fits", "ftpsrv 1.16.2-ng on a 14.42 PS5"),
        (verdict("ftpsrv", "14.42", platform="PS5", version="1.16.1-ng"), "other", "ftpsrv 1.16.1-ng on a 14.42 PS5"),
        (verdict("ftpsrv", "11.00", platform="PS4", version="1.16.2-ng"), "unknown", "ftpsrv on a PS4: nothing said"),
        (verdict("ftpsrv", "14.42", platform="PS5", sha="f19ae469b25453a7a4af4529527521d31f143100f18a2c6839666e7121c8bd32"),
         "other", "the carried ftpsrv 1.16-ng-stable on 14.42"),
        (verdict("shadowmountplus", "14.42", platform="PS5", version="1.7beta14a"), "fits",
         "ShadowMountPlus 1.7beta14a on 14.42 (the tag 1.17beta13b ranks above it)"),
        (verdict("shadowmountplus", "14.42", platform="PS5", sha="8755172ec9bef1bff5453ea75606e0caf7c41b5963f94f5a1087e7e8c6d9b1bd"),
         "other", "the carried ShadowMountPlus 1.7beta12 on 14.42"),
        (verdict("nanodns", "14.42", platform="PS5", sha="fcfb7d47c3b295560ea1603dc015f7c4950353ef0faca16428bd425680ef1fc5"),
         "other", "the carried nanoDNS 0.4 on 14.42"),
        (verdict("nanodns", "14.04", platform="PS4", version="0.4a"), "fits", "nanoDNS 0.4a on a 14.04 PS4"),
        (verdict("ps5debug-ng", "14.42", version="1.3.4"), "fits", "ps5debug-NG 1.3.4 on 14.42"),
        (verdict("ps5-bazzite-deck", "8.20"), "other", "Bazzite on 8.20"),
        (verdict("hyperhen", "13.60"), "fits", "HyperHEN on 13.60"),
    ]
    for got1, want1, what in table:
        out.append((got1 == want1, "shipped: %s is %s" % (what, want1), got1))

    # 4.0.4: the entries 4.0.4 adds or moves, by their makers' own words - and unknown wherever a maker says none
    # REWRITTEN 4.0.4: each case is the question as data now, so the page's twin is asked it too - with the kv
    # the page has, the shipped catalogue's fw_known - as the table's own cases are (PAGE_RUNNER). The PC alone answered them.
    # (Garlic SaveMgr's case went with its entry: it is held out of 4.0.4.)
    def entry_of(table, key):
        it = copy.deepcopy(cur[table][key])
        it.setdefault("kind", "payload" if table == "payloads" else "homebrew")
        it.setdefault("id", key)
        return it
    t404 = [
        ("payloads", "omnipad-ce", "14.42", {"version": "1.7.7"}, "fits", "OmniPad CE 1.7.7 on 14.42"),
        ("payloads", "omnipad-ce", "14.42", {"version": "1.7.6"}, "other", "OmniPad CE 1.7.6 on 14.42 (7.00 to 13.60 before 1.7.7)"),
        ("payloads", "omnipad-ce", "13.60", {"version": "1.7.6"}, "fits", "...and on 13.60"),
        ("payloads", "omnipad-ce", "15.00", {"version": "1.7.8"}, "unknown", "a later OmniPad CE than the release read, on 15.00"),
        ("payloads", "haul", "14.42", {"version": "2.4.3"}, "unknown", "Haul 2.4.3 on 14.42 (its maker names no range)"),
        ("payloads", "web-file-manager", "14.42", {"version": "1.18"}, "unknown",
         "Web File Manager 1.18 on 14.42 (its maker names no range)"),
        ("payloads", "ps5-linux-loader", "9.00", {"version": "v2026.12.03-all8-13-pro"}, "fits",
         "the PS5 Linux loader of 2026-12-03 on 9.00"),
        ("payloads", "ps5-linux-loader", "9.00", {"sha": "0557cd9bef5492891ea5b17229e59164cb60456b1e12aeecad498185e0fe7674"},
         "fits", "...by its bytes alone"),
        ("payloads", "ps5-linux-loader", "9.00", {"sha": "03a8f761e1ef8a4702be0818b55b9dc37361e3c4d515bc52fd59e19c2b130d49"},
         "other", "its build of 2026-11-03 from its old home on 9.00, by its bytes"),
        ("payloads", "ps5-linux-loader", "14.42", {"version": "v2026.12.03-all8-13-pro"}, "other", "...and the newest on 14.42"),
        ("homebrews", "PPSA99251", "14.42", {"version": "v1.1.8"}, "fits", "OGBox 1.1.8 on 14.42"),
        ("homebrews", "PPSA99251", "14.42", {"version": "v1.1.7"}, "unknown", "OGBox 1.1.7 on 14.42 - only 1.1.8 says 14.xx"),
        ("homebrews", "PPSA99303", "14.42", {"version": "v1.0"}, "fits", "PS5SX3 1.0 on 14.42"),
        ("homebrews", "PPSA99303", "14.42", {}, "unknown",
         "a PS5SX3 whose version nobody recorded (TB24.1 from its own installer) on 14.42"),
        ("homebrews", "PPSA99249", "14.42", {"version": "v1.0.30"}, "fits", "Crux2 1.0.30 on 14.42"),
        ("homebrews", "PPSA99249", "14.42", {"version": "v1.0.29"}, "unknown", "Crux2 1.0.29 on 14.42"),
        ("homebrews", "PPSA98510", "14.42", {"version": "1.6.7"}, "unknown",
         "SwanStationPS5 1.6.7 on 14.42 (its maker names no range)"),
        # 4.0.4 (read 2026-12-29): nexHEN's changelog gives 1.50 14.00 to 14.42 and its README the PS5 no
        # range (so the top alone, from 1.50 on - and the system layer keeps it past the release read); its PS4 build 4.74 to
        # 14.04 by its README; PS5Upload by its README and notes, release by release; RecompStore -14.42 from 4.0.1
        ("payloads", "nexhen", "14.42", {"version": "1.50"}, "fits", "nexHEN 1.50 on 14.42"),
        ("payloads", "nexhen", "14.42", {"version": "1.10"}, "unknown", "nexHEN 1.10 on 14.42 - only 1.50 says 14.xx"),
        # (its README names no top - 'Any with a kernel exploit' - so this is fw_layer's rule, held on purpose: a later
        # build keeps 1.50's top until its own release is read, and the entry is read again with every nexHEN release)
        ("payloads", "nexhen", "15.00", {"version": "2.00"}, "other",
         "a later nexHEN on 15.00 - the system layer keeps 1.50's range until that release is read (re-read with each)"),
        ("payloads", "nexhen-ps4", "13.52", {"version": "1.50"}, "fits", "nexHEN's PS4 build on a 13.52 PS4"),
        ("payloads", "nexhen-ps4", "4.55", {"version": "1.50"}, "other", "...and not on a 4.55 PS4"),
        ("payloads", "ps5upload", "14.42", {"version": "14.0.18"}, "fits", "PS5Upload 14.0.18 on 14.42"),
        ("payloads", "ps5upload", "14.42", {"version": "13.1.48"}, "other", "PS5Upload 13.1.48 on 14.42 (14.22 until 13.1.56)"),
        # 14.23 from 13.1.56 by its notes ('The helper now knows 14.23'), and the README's 13.60 keyed on its oldest
        # release, 5.35.0 - so a copy whose version nobody recorded, which an offer is, says nothing and is shown on 14.xx
        ("payloads", "ps5upload", "14.23", {"version": "13.1.57"}, "fits", "PS5Upload 13.1.57 on 14.23 (14.23 from 13.1.56)"),
        ("payloads", "ps5upload", "14.23", {"version": "13.1.55"}, "other", "PS5Upload 13.1.55 on 14.23 (14.22 until 13.1.56)"),
        ("payloads", "ps5upload", "14.10", {"version": "7.1.20"}, "fits", "PS5Upload 7.1.20 on 14.10"),
        ("payloads", "ps5upload", "14.10", {"version": "7.1.19"}, "other", "PS5Upload 7.1.19 on 14.10 (13.60 before 7.1.20)"),
        ("payloads", "ps5upload", "14.10", {"version": "5.35.0"}, "other", "PS5Upload 5.35.0, its oldest release, on 14.10"),
        ("payloads", "ps5upload", "14.42", {}, "unknown",
         "a PS5Upload whose version nobody recorded (an offer) on 14.42 - never held to its oldest range"),
        ("payloads", "ps5upload", "15.00", {"version": "14.0.19"}, "unknown",
         "a later PS5Upload than the release read, on 15.00"),
        ("homebrews", "PPSA92000", "14.42", {"version": "v4.0.1"}, "fits", "RecompStore 4.0.1 on 14.42"),
        ("homebrews", "PPSA92000", "14.42", {"version": "v4.0.0"}, "unknown", "RecompStore 4.0.0 on 14.42 - only 4.0.1 says 14.xx"),
        ("homebrews", "PPSA99021", "14.42", {"version": "01.000.004"}, "unknown",
         "Mariachii 01.000.004 on 14.42 (its makers name no range)"),
        ("homebrews", "PPSA98515", "14.42", {"version": "v1.000.004"}, "unknown",
         "EglantinePS5 1.000.004 on 14.42 (no range stated)"),
        ("homebrews", "PPSA99000", "14.42", {"version": "v1.000.124"}, "unknown",
         "ProsperoStore 1.000.124 on 14.42 (no range stated)"),
    ]
    feed = []
    for table, key, fw, kw, want1, what in t404:
        it = entry_of(table, key)
        plat = it.get("platform") or "PS5"
        got1 = M.fw_verdict(it, fw, plat, kv=real, **kw)
        out.append((got1 == want1, "shipped: %s is %s" % (what, want1), got1))
        feed.append({"it": it, "fw": fw, "plat": plat, "version": kw.get("version", ""), "sha": kw.get("sha", "")})
    try:
        fwk = json.load(io.open(CATALOG, encoding="utf-8")).get("fw_known") or {}
    except (OSError, ValueError):
        fwk = {}
    js = ("\n".join(fns[n] for n in PAGE_FNS) + "\nvar F=%s, KV=%s;\nconsole.log(JSON.stringify(F.map(function(c){"
          "return phbFwVerdict(c.it,c.fw,c.plat,c.version,c.sha,'',KV); })));\n" % (json.dumps(feed), json.dumps(fwk)))
    pg, why = run_node(js)
    out.append((pg is not None and len(pg) == len(t404) and len(fwk) >= 20,
                "the page's twin is asked the 4.0.4 entries' firmware cases (%d), with the shipped catalogue's fw_known"
                % len(t404), why if pg is None else (len(pg), len(fwk))))
    for (table, key, fw, kw, want1, what), got1 in zip(t404, pg or []):
        out.append((got1 == want1, "shipped (page): %s is %s" % (what, want1), got1))
    layer = sorted(k for k, c in cur["payloads"].items() if isinstance(c, dict) and c.get("fw_layer"))
    # (4.0.4: and nexHEN, a homebrew enabler, on both consoles)
    out.append((layer == sorted(["kstuff", "kstuff-ng", "elkerninostuff", "onionhen", "hyperhen", "byepervisor-reborn",
                                 "webkit-autoloader-installer", "y2jb-autoloader", "elnino-autoloader",
                                 "ps5-linux-loader", "ps5-bazzite-deck", "pswloader", "nexhen", "nexhen-ps4"])
                and not any(cur["payloads"][k].get("fw_layer") for k in ("ps-patch-system", "noupdate", "ps5debug-ng",
                                                                         "pldmgr")),
                "fw_layer is on exactly the kstuff family (kstuff-lite too), the homebrew enablers (the HENs and "
                "Byepervisor), the autoloaders and the loaders of another system - never on PS Patch System, NoUpdate, "
                "a debugger or Payload Manager", layer))
    # the El Nino installer is itself, PLK's installer is PLK's, ElKerninoStuff is no Kstuff-NG
    pays = cur["payloads"]
    blobs = [
        ("El Nino installer 1.0.4", ["[WKALI] WebKit Autoloader Installer v%s by PLK (built %s) starting on port %d...",
                                     "Installing ElNino eymenhuda's Fork App...", "ElNino eymenhuda's Fork App Ready!",
                                     '            "titleName": "ElNino eymenhuda\'s Fork v1.0.4"', "/app/1.0.4/elfldr.elf"],
         ("elnino-autoloader", "1.0.4", "overrides")),
        ("PLK's WebKit installer 0.8.4", ["Updating WebKit Autoloader App...", "/app/0.8.4/payloads/poops.js"],
         ("webkit-autoloader-installer", "0.8.4", "one")),
        # 4.0.2: its pre-release carries the tag in its path - part of its version, which rule V ranks below 0.9.1
        ("PLK's WebKit installer 0.9.1-pre-8736bec", ["Updating WebKit Autoloader App...", "0.9.1-pre-8736bec",
                                                     "/app/0.9.1-pre-8736bec/index.html"],
         ("webkit-autoloader-installer", "0.9.1-pre-8736bec", "one")),
        ("ElKerninoStuff 0.1.3", ["Welcome To ElKerninoStuff 0.1.3", "Historical kstuff-ng creators & maintainers: "
                                  "EchoStretch, Drakmor, Pharaoh2k, ArkSama, Fuuko", "kstuff-ng: "],
         ("elkerninostuff", "0.1.3", "one")),
        ("Kstuff-NG 1.06", ["Welcome To Kstuff NG 1.06", "kstuff"], ("kstuff-ng", "1.06", "one")),
    ]
    work = tempfile.mkdtemp(prefix="pms-fwrule-blob-")
    try:
        for label, strings, want in blobs:
            p = os.path.join(work, "x.elf")
            with io.open(p, "wb") as f:
                f.write(b"\x7fELF\x02\x01\x01" + b"\0" * 9 + b"\x03\0\x3e\0" + b"\0" * 44 +
                        b"\0".join(s.encode("utf-8") for s in strings) + b"\0" * 64)
            pid, ver, _how = M.identify_elf(p, pays, "PS5")
            hits = [k for k, c in pays.items() if isinstance(c, dict) and c.get("marker") and not c.get("ours")
                    and M.curated_serves(c, "PS5") and c["marker"].encode("utf-8") in open(p, "rb").read()]
            how = M.marker_winner(hits, pays)[1]
            out.append(((pid, ver, how) == want, "%s is named %s %s (by %s)" % (label, want[0], want[1], want[2]),
                        (pid, ver, how)))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return out


def d2_checks(M, cur, kv):
    """TWO BUILDS OF ONE VERSION STAY TWO (4.0.2): [(ok, what, detail)] through `M`'s mark_superseded."""
    out = []
    ng = cur["payloads"]["kstuff-ng"]
    s13 = "6dc551d67cbdf35fcaa5bf7f6f23c69e41b0304ebad8f32c5c5a19f1563663e3"
    s14 = "4774ca67f714d2ea2e26b7cd24f59ea949ecf51ecd3545908e84b903046df002"

    def row(name, sha, ver, folder="Kstuff-NG", item=ng):
        r = dict((k, copy.deepcopy(v)) for k, v in item.items() if k in M.CURATED_FIELDS)
        r.update(id="kstuff-ng", kind="payload", platform="PS5", identified_by="content", curated_key="kstuff-ng",
                 curated=True, path="Payloads/PS5/%s/%s" % (folder, name), file=name, sha256=sha, size=1000,
                 version=ver, version_from="file", have=True, shape="elf")
        return r
    saved = M.known_versions
    M.known_versions = lambda root=None: kv
    try:
        def live(rows):
            M.mark_superseded(rows)
            return sorted((r["file"], r["id"], bool(r.get("superseded"))) for r in rows)
        two = [row("kstuff.elf", s13, "1.06"), row("kstuff-14xx.elf", s14, "1.06")]
        bs = M._builds(two)
        out.append((bs.get(id(two[0])) == "kstuff" and bs.get(id(two[1])) == "kstuff-14xx",
                    "D2: _builds calls kstuff.elf and kstuff-14xx.elf two builds - each variant's file_as", sorted(bs.values())))
        f = live([row("kstuff.elf", "9eaf97eb17fe570ae8d30d553ff4b980252304ee06826070a5c565245e20bdcf", "1.05"),
                  row("kstuff-14xx.elf", s14, "1.06")])
        out.append(([x[2] for x in f] == [False, False],
                    "D2: kstuff-14xx.elf v1.06 is no newer kstuff.elf - the v1.05 kstuff.elf beside it stays the 13.60 "
                    "consoles' build", f))
        a = live([row("kstuff.elf", s13, "1.06"), row("kstuff-14xx.elf", s14, "1.06")])
        out.append(([x[2] for x in a] == [False, False] and ("kstuff.elf", "kstuff-ng", False) in a,
                    "D2: kstuff.elf and kstuff-14xx.elf of v1.06 in one folder are two builds - neither hides the other, "
                    "and kstuff.elf keeps the item's id", a))
        b = live([row("kstuff.elf", s13, "1.06"), row("kstuff.elf", s14, "1.06", folder="Other")])
        out.append(([x[2] for x in b] == [False, False],
                    "D2: the 14xx bytes under the name kstuff.elf (4.0.1's Updates folder named them so) are still the "
                    "other build, by the name their project published them under", b))
        c = live([row("kstuff.elf", "a1" * 32, "1.06"), row("kstuff.elf", "a2" * 32, "1.06", folder="Other")])
        out.append(([x[2] for x in c] == [False, False],
                    "D2: two copies of one version with other bytes nothing names are both kept - no sha256 order picks "
                    "one build over the other", c))
        d = live([row("kstuff.elf", "a1" * 32, "1.05"), row("kstuff.elf", s13, "1.06", folder="Other")])
        out.append((sorted(x[2] for x in d) == [False, True],
                    "control: an older version of the same build is still superseded by the newer", d))
        plain = dict((k, v) for k, v in ng.items() if k != "variants")
        e = live([row("kstuff.elf", "a1" * 32, "1.06", item=plain), row("kstuff.elf", "a2" * 32, "1.06", folder="Other",
                                                                        item=plain)])
        out.append((sorted(x[2] for x in e) == [False, True],
                    "control: an entry without variants folds two copies of one version as 4.0.1 did", e))
        # A PRE-RELEASE'S HASH IS NO BUILD (4.0.2): PLK's v0.9.1-pre-8736bec is the WebKit installer, its v0.8.4 beside it
        wk, wdir, wid = cur["payloads"]["webkit-autoloader-installer"], "webkit autoloader installer", "webkit-autoloader-installer"
        w84, w91 = "webkit-autoloader-installer_v0.8.4.elf", "webkit-autoloader-installer_v0.9.1-pre-8736bec.elf"

        def wrow(name, sha, ver):
            r = row(name, sha, ver, wdir, wk)
            r.update(id=wid, curated_key=wid)
            return r
        w = live([wrow(w84, "b1" * 32, "0.8.4"), wrow(w91, "b2" * 32, "0.9.1")])
        out.append((w == [(w84, wid, True), (w91, wid, False)],
                    "pre: PLK's v0.9.1-pre-8736bec and its v0.8.4 are one program - the pre-release the item, one id", w))
        h = live([wrow(w84, "b1" * 32, "0.8.4"), wrow("webkit-autoloader-installer_v0.9.1-8736bec.elf", "b2" * 32, "0.9.1")])
        out.append(([x[2] for x in h] == [False, False] and len(set(x[1] for x in h)) == 2,
                    "control: a hex tail with no -pre before it is still a build of its own, as 4.0.1 had it", h))
        # the folder scan's tag is proc_stem's to the character (tools/fixtures/fw_cases.json): 6 hex characters or 41
        # are no tag - a build of its own, as 4.0.1 had it - and the tag in capitals is the tag
        for tail, one, why in (("pre-abcdef", False, "6 hex characters"),
                               ("pre-abcdef0123456789abcdef0123456789abcdef012", False, "41 hex characters"),
                               ("PRE-8736BEC", True, "the tag in capitals")):
            nm = "webkit-autoloader-installer_v0.9.1-%s.elf" % tail
            t = live([wrow(w84, "b1" * 32, "0.8.4"), wrow(nm, "b2" * 32, "0.9.1")])
            good = (t == [(w84, wid, True), (nm, wid, False)]) if one else \
                ([x[2] for x in t] == [False, False] and len(set(x[1] for x in t)) == 2)
            say = "is the tag - one program with its v0.8.4" if one else "are no tag - a build of its own, as 4.0.1 had it"
            out.append((good, "pre: the folder scan's tag is proc_stem's: %s %s" % (why, say), t))
        # 4.0.1'S COPY SUFFIXES STAY 4.0.1'S: _builds rewrites only a name the tag ends, so _build_stem still takes ONE
        # copy suffix off - "pldmgr (1).elf" is pldmgr.elf's newer copy, "pldmgr (1) (2).elf" a build of its own (neither
        # hides the other) - and a browser's copy of the pre-release is the pre-release
        pm = cur["payloads"]["pldmgr"]

        def prow(name, sha, ver):
            r = row(name, sha, ver, "pldmgr", pm)
            r.update(id="pldmgr", curated_key="pldmgr")
            return r
        c2 = live([prow("pldmgr.elf", "c1" * 32, "0.6.5"), prow("pldmgr (1) (2).elf", "c2" * 32, "0.6.6")])
        out.append(([x[2] for x in c2] == [False, False] and len(set(x[1] for x in c2)) == 2,
                    "control: 'pldmgr (1) (2).elf' is still a build of its own beside pldmgr.elf, as in 4.0.1 - neither "
                    "hides the other", c2))
        c1 = live([prow("pldmgr.elf", "c1" * 32, "0.6.5"), prow("pldmgr (1).elf", "c2" * 32, "0.6.6")])
        out.append((sorted(x[2] for x in c1) == [False, True] and len(set(x[1] for x in c1)) == 1,
                    "control: 'pldmgr (1).elf' is pldmgr.elf's newer copy, as in 4.0.1", c1))
        wc = "webkit-autoloader-installer_v0.9.1-pre-8736bec (1).elf"
        w1 = live([wrow(w84, "b1" * 32, "0.8.4"), wrow(wc, "b2" * 32, "0.9.1")])
        out.append((w1 == [(w84, wid, True), (wc, wid, False)],
                    "pre: a browser's copy of the pre-release, '%s', is the same program with its v0.8.4" % wc, w1))
        tree = tempfile.mkdtemp(prefix="pms-fwrule-scan-")
        elf = b"\x7fELF\x02\x01\x01" + b"\0" * 9 + b"\x03\0\x3e\0" + b"\0" * 44
        try:
            for folder, name, body in ((wdir, w84, b"Updating WebKit Autoloader App...\0/app/0.8.4/payloads/poops.js\0" +
                                        b"A" * 64),
                                       (wdir, w91, b"Updating WebKit Autoloader App...\0/app/0.9.1/payloads/poops.js\0" +
                                        b"B" * 64),
                                       ("pldmgr", "pldmgr.elf", b"Payload Manager v0.6.5\0" + b"C" * 64),
                                       ("pldmgr", "pldmgr (1) (2).elf", b"Payload Manager v0.6.6\0" + b"D" * 64)):
                p = os.path.join(tree, "Payloads", "PS5", folder, name)
                if not os.path.isdir(os.path.dirname(p)):
                    os.makedirs(os.path.dirname(p))
                with io.open(p, "wb") as f:
                    f.write(elf + body)
            try:
                got = sorted((r.get("id"), r.get("file"), bool(r.get("superseded"))) for r in M.build(tree, cur)["items"]
                             if r.get("kind") == "payload" and not r.get("offer"))
            except Exception as ex:                                      # noqa: BLE001
                got = "raised %s: %s" % (type(ex).__name__, ex)
        finally:
            shutil.rmtree(tree, ignore_errors=True)
        gw = [x for x in got if str(x[0]).startswith("webkit")] if isinstance(got, list) else got
        gp = [x for x in got if str(x[0]).startswith("pldmgr")] if isinstance(got, list) else []
        out.append((gw == [("webkit-autoloader-installer", w84, True), ("webkit-autoloader-installer", w91, False)],
                    "pre: the folder scan makes them one program, the pre-release the item (4.0.1, and the rule before "
                    "the tag, gave it an id of its own)", gw))
        out.append((len(gp) == 2 and not any(x[2] for x in gp) and len(set(x[0] for x in gp)) == 2
                    and ("pldmgr", "pldmgr.elf", False) in gp,
                    "control: the folder scan keeps pldmgr.elf and 'pldmgr (1) (2).elf' two tiles, neither hidden, as in "
                    "4.0.1", got))
    finally:
        M.known_versions = saved
    return out


# =================================================================================================
# THE PERTURBATIONS - each one a copy of the code with the behaviour taken out
# =================================================================================================
# The variant step and the fw_since step of fw_range_for, as written - a perturbation below swaps them.
PY_VARIANT_STEP = ("    if vs and a:\n"
                   "        v = _fw_variant_of(vs, a)\n"
                   "        if v is not None:\n"
                   "            return said(_fw_pick(v.get(\"fw_range\"), plat))\n")
PY_SINCE_STEP = ("    since = it.get(\"fw_since\")\n"
                 "    if ver and isinstance(since, dict):\n"
                 "        best = None\n"
                 "        for k in since:\n"
                 "            if _fw_at_or_below(k, ver) and (best is None or version_cmp(k, best) == 1):\n"
                 "                best = k\n"
                 "        if best is not None:\n"
                 "            return said(_fw_pick(since[best], plat))\n")
PAGE_VARIANT_STEP = ("  if(vs.length && a){\n"
                     "    for(i=0;i<vs.length;i++) if(phbFwAssetIs(vs[i].asset_name,a)) return said(phbFwPick(vs[i].fw_range,plat));\n"
                     "  }\n")
PAGE_SINCE_STEP = ("  if(v && since && typeof since===\"object\" && !(since instanceof Array)){\n"
                   "    for(k in since){\n"
                   "      if(!Object.prototype.hasOwnProperty.call(since,k)) continue;\n"
                   "      if(below(k,v) && (best===null || vcmp(k,best)===1)) best=k;\n"
                   "    }\n"
                   "    if(best!==null) return said(phbFwPick(since[best],plat));\n"
                   "  }\n")

PY_EDITS = [
    ("fw_parse drops the BCD minor byte", "        return major * 100 + minor if major >= 1 else None",
     "        return major * 100 if major >= 1 else None", "parse"),
    ("fw_parse no longer reads the console's word as text", "    if m:\n        return fw_parse(int(m.group(1), 16))",
     "    if False:\n        return fw_parse(int(m.group(1), 16))", "parse"),
    ("fw_in takes an absent range for every firmware", "    if spans is None or n is None:\n        return None",
     "    if n is None:\n        return None\n    if spans is None:\n        return True", "in"),
    ("an open low end is no end", "            lo = _fw_end(a) if a else 0", "            lo = _fw_end(a) if a else None",
     "in"),
    ("fw_range_for never asks known-versions", "    if s:\n        table = ", "    if False:\n        table = ", "range_for"),
    ("fw_since takes the smallest version at or below", "and (best is None or version_cmp(k, best) == 1)",
     "and (best is None or version_cmp(k, best) == -1)", "range_for"),
    ("fw_since calls 0.4 and 0.4a one version", "    return c == -1 or (c == 0 and re.sub(", "    return c == -1 or (c == 0 or re.sub(",
     "range_for"),
    # (4.0.3: what a release states, and the cap, stand between the two steps now - fw_since is put before the variant)
    ("fw_range_for asks fw_since before the variant the file's name gives", PY_VARIANT_STEP,
     PY_SINCE_STEP + PY_VARIANT_STEP, "range_for"),
    ("fw_range_for gives an entry with variants its default's range when no fact names a build",
     "        return said(own)\n    return None\n\n\ndef fw_variant(",
     "        return said(own)\n    d = next((x for x in vs if x.get(\"default\") is True), None)\n"
     "    return said(_fw_pick(d.get(\"fw_range\"), plat)) if d else None\n\n\ndef fw_variant(", "range_for"),
    ("fw_variant reads a PS4 entry's ranges as the PS5's when no console is named",
     "def fw_variant(item, fw, platform=None):", "def fw_variant(item, fw, platform=\"PS5\"):", "variant"),
    ("fw_variant takes the first that fits, default or not",
     "    return next((v for v in fits if v.get(\"default\") is True), fits[0])", "    return fits[0]", "variant"),
    ("fw_verdict calls unknown fits", "    return \"fits\" if ok is True else (\"other\" if ok is False else \"unknown\")",
     "    return \"fits\" if ok is not False else \"other\"", "verdict"),
    ("pick_asset ignores the firmware", "    elif vs and fw_num(fw) is not None:", "    elif False:", "pick"),
    ("pick_asset takes a drop of the other build", "    if drop is not None and not item.get(\"_extra\") and var is None:",
     "    if drop is not None and not item.get(\"_extra\"):", "pick"),
    ("proc_stem keeps a firmware family", "        if f:\n            m = f", "        if False:\n            m = f",
     "stem"),
    ("proc_stem keeps a pre-release tag", r'[a-z0-9]*(-pre(-[0-9a-f]{7,40})?)?$", "", m)', r'[a-z0-9]*$", "", m)', "stem"),
    ("proc_stem takes a hex tail of any length after -pre", r'(-pre(-[0-9a-f]{7,40})?)?$", "", m)',
     r'(-pre(-[0-9a-f]+)?)?$", "", m)', "stem"),
    ("proc_stem takes any letters after -pre, hex or not", r'(-pre(-[0-9a-f]{7,40})?)?$", "", m)',
     r'(-pre(-[0-9a-z]{7,40})?)?$", "", m)', "stem"),
    ("proc_stem takes a -pre with no version before it", r'r"[-_]v?\d+(\.\d+)*[a-z0-9]*(-pre(-[0-9a-f]{7,40})?)?$", "", m)',
     r'r"([-_]v?\d+(\.\d+)*[a-z0-9]*|-pre(-[0-9a-f]{7,40})?)$", "", m)', "stem"),
    ("proc_stem takes 6 hex characters after -pre", r'(-pre(-[0-9a-f]{7,40})?)?$", "", m)',
     r'(-pre(-[0-9a-f]{6,40})?)?$", "", m)', "stem"),
]
# (4.0.3) the cap and what a release states - range_for, on the PC and the page
PY_EDITS += [
    ("fw_upto is never read: an entry's range is every release's", "    if not layer and fw_upto_passed(it, ver):\n        return None\n",
     "", "range_for"),
    ("fw_upto caps the system layer too", "    if not layer and fw_upto_passed(it, ver):", "    if fw_upto_passed(it, ver):",
     "range_for"),
    ("fw_upto caps a known-versions record too", "    if s:\n        table = ",
     "    if fw_upto_passed(it, ver):\n        return None\n    if s:\n        table = ", "range_for"),
    ("a version that cannot be compared is past fw_upto", "    return version_cmp(ver, up.strip(_FW_WS)) == 1",
     "    return version_cmp(ver, up.strip(_FW_WS)) in (1, None)", "range_for"),
    ("what a release states is never read", "    if stated and not layer and not vs:", "    if False:", "range_for"),
    ("what a release states is read for the system layer", "    if stated and not layer and not vs:",
     "    if stated and not vs:", "range_for"),
    ("what a release states is read for a build per firmware", "    if stated and not layer and not vs:",
     "    if stated and not layer:", "range_for"),
    ("a release's range string is every console's", "        r = (stated if plat == \"PS5\" else None) if isinstance(stated, str) else (",
     "        r = stated if isinstance(stated, str) else (", "range_for"),
    # (4.0.3) what a release states is ADDED TO the entry's range, never in its place
    ("a release's words are taken in place of the entry's range (the earlier rule)",
     "        r = fw_said_adds(r, _fw_entry_range(it, plat, ver)) if r is not None else None\n",
     "        r = r if (r is not None and _fw_spans(r) is not None) else None\n", "range_for"),
    ("a statement above 13.60 alone is the range of a build its entry says nothing of",
     "        return said if any(lo <= FW_401 for lo, _hi in ss) else None\n", "        return said\n", "range_for"),
    ("the union fills the entry's gaps", "    both = _fw_merge(os_ + ss)\n",
     "    both = [(min(lo for lo, _h in os_ + ss), max(hi for _l, hi in os_ + ss))]\n", "range_for"),
    ("spans that touch stay two", "        if out and lo <= out[-1][1] + 1:", "        if out and lo <= out[-1][1]:", "range_for"),
]
NOTES_EDITS = [
    ("a sentence that doubts it still states a range", "            if _FWN_DOUBT.search(", "            if False and _FWN_DOUBT.search("),
    ("two different ranges give the first", '    return found[0] if len(spans) == 1 else ""', '    return found[0] if found else ""'),
    ("a PS4's range is taken for the PS5's", '                    if "ps4" in cons:\n                        continue\n', ""),
    ("the list phrasing takes the PS4's range too", '                    if con == "ps5":',
     '                    if con in ("ps5", "ps4"):'),
    ("the same firmwares said twice are two ranges", "max(lo, 100)", "lo"),
    # (4.0.3) a list read whole, a test report, a PS4's, and nothing named outside the range
    ("a list is cut to its first span again",
     "                        r = _fwn_join([r] + _fwn_more(low, m.end()))     # (...and the spans the list goes on with)\n",
     "                        r = r\n"),
    ("a console's list stops at a span that names no console", "                    if not e or not (e.group(1) or con):",
     "                    if not e or not e.group(1):"),
    ("a test report beside \"up to\" is read as a limit",
     '                    if kind == "upto" and tested:\n                        continue                         # ("Tested on firmware up to 13.60": where it was tried)\n',
     ""),
    ("a test report beside a console's list is read as a limit", "                if tested:\n                    continue\n", ""),
    ("a range said of a PS4 after it is the PS5's",
     '                    if _FWN_PS4_AFTER.match(low, m.end()):\n                        continue                         # ("Firmware up to 12.02 (PS4)": the PS4\'s)\n',
     ""),
    ("a firmware named outside the range is let through",
     '    if found and any(not any(fw_in(r, n) for r in found) for n in named):\n        return ""\n', ""),
    ("a PS4's firmwares stand against the PS5's range", "                if n is not None and not any(a <= t.start() < b for a, b in ps4):",
     "                if n is not None:"),
]
KV_EDITS = [
    ("remember_version replaces a record whole again (B9)", "        rec = dict(old)", "        rec = {}"),
    ("remember_version writes no range down", '        if rng is not None and rec.get("fw_range") is None:\n            rec["fw_range"] = rng\n', ""),
    ("remember_version writes a range over one that is there", '        if rng is not None and rec.get("fw_range") is None:',
     "        if rng is not None:"),
    ("remember_version leaves a known version with no range as it is",
     '        if old.get("version") == tag and (rng is None or old.get("fw_range") is not None):', '        if old.get("version") == tag:'),
    ("remember_version writes a range it cannot read", " and fw_range and fw_range_ok(fw_range)) else None", " and fw_range) else None"),
]
D2_EDITS = [
    ("_builds folds a variant into the entry's file_as", "        if var is not None:\n            name = str(var.get(\"file_as\") or name)",
     "        if False:\n            name = str(var.get(\"file_as\") or name)", "is no newer kstuff.elf"),
    ("_best_copy ranks two builds of one version by sha256", " or _fw_variants(it)))", "))", "no sha256 order picks"),
    # (4.0.4, P2: _builds asks _build_key - the one build key own_copy asks too - so these six break that code now)
    ("_builds keeps a pre-release's hash", "    return _build_stem(cut + ext if cut != base else name)\n",
     "    return _build_stem(name)\n", "pre: the folder scan makes them one program"),
    ("_builds rewrites every name, the tag or not", "    return _build_stem(cut + ext if cut != base else name)\n",
     "    return _build_stem(cut + ext)\n", "control: 'pldmgr (1) (2).elf' is still a build of its own"),
    ("_builds looks for the tag behind a copy suffix", "    base, ext = os.path.splitext(plain_name(name))\n    cut = ",
     "    base, ext = os.path.splitext(name)\n    cut = ", "pre: a browser's copy of the pre-release"),
    ("_builds takes 6 hex characters after -pre", r'-pre)-[0-9a-f]{7,40}$", re.I)',
     r'-pre)-[0-9a-f]{6,40}$", re.I)', "tag is proc_stem's: 6 hex characters"),
    ("_builds takes 41 hex characters after -pre", r'-pre)-[0-9a-f]{7,40}$", re.I)',
     r'-pre)-[0-9a-f]{7,41}$", re.I)', "tag is proc_stem's: 41 hex characters"),
    ("_builds reads the tag in small letters only", r'-pre)-[0-9a-f]{7,40}$", re.I)', r'-pre)-[0-9a-f]{7,40}$")',
     "tag is proc_stem's: the tag in capitals"),
]
PAGE_EDITS = [
    # (4.0.3) the cap and what a release states, as the PC's
    ("phbFwRangeFor", "  if(!layer && v && typeof up===\"string\" && trim(up) && vcmp(v,trim(up))===1) return null;\n", "", "range_for"),
    ("phbFwRangeFor", "  if(!layer && v && typeof up===", "  if(v && typeof up===", "range_for"),
    ("phbFwRangeFor", "vcmp(v,trim(up))===1) return null;", "vcmp(v,trim(up))!==-1 && vcmp(v,trim(up))!==0) return null;", "range_for"),
    ("phbFwRangeFor", "  if(stated && !layer && !vs.length){", "  if(false){", "range_for"),
    ("phbFwRangeFor", "  if(stated && !layer && !vs.length){", "  if(stated && !vs.length){", "range_for"),
    ("phbFwRangeFor", "  if(stated && !layer && !vs.length){", "  if(stated && !layer){", "range_for"),
    ("phbFwRangeFor", '(plat==="PS5"?stated:null)', "stated", "range_for"),
    # (4.0.3) added to the entry's range, as the PC's
    ("phbFwRangeFor", '    st=(st!==null)?adds(st,phbFwRangeFor(entry(it),plat,v,"","",{})):null;', '    st=(st!==null && phbFwSpans(st))?st:null;',
     "range_for"),
    ("phbFwRangeFor", "    if(!es){ for(j=0;j<ss.length;j++) if(ss[j][0]<=1360) return st; return null; }", "    if(!es) return st;", "range_for"),
    ("phbFwRangeFor", "    both=merge(es.concat(ss));",
     "    both=[[Math.min(es[0][0],ss[0][0]),Math.max(es[es.length-1][1],ss[ss.length-1][1])]];", "range_for"),
    ("phbFwRangeFor", "if(l && a[j][0]<=l[1]+1)", "if(l && a[j][0]<=l[1])", "range_for"),
    ("phbFwParse", "return maj>=1?maj*100+mn:null;", "return maj>=1?maj*100:null;", "parse"),
    ("phbFwSpans", "lo=a?end(a):0;", "lo=a?end(a):null;", "in"),
    ("phbFwIn", "if(!sp || n===null) return null;", "if(n===null) return null; if(!sp) return true;", "in"),
    ("phbFwRangeFor", "  if(s){", "  if(false){", "range_for"),
    ("phbFwRangeFor", "(best===null || vcmp(k,best)===1)", "(best===null || vcmp(k,best)===-1)", "range_for"),
    ("phbFwRangeFor", "return c===-1 || (c===0 && parts(k)", "return c===-1 || (c===0 || parts(k)", "range_for"),
    ("phbFwRangeFor", PAGE_VARIANT_STEP, PAGE_SINCE_STEP + PAGE_VARIANT_STEP, "range_for"),
    ("phbFwRangeFor", "  if(own!==null) return said(own);\n  return null;\n}",
     "  if(own!==null) return said(own);\n"
     "  for(i=0;i<vs.length;i++) if(vs[i][\"default\"]===true) return said(phbFwPick(vs[i].fw_range,plat));\n"
     "  return null;\n}", "range_for"),
    ("phbFwVariant", "plat=String(platform||(it && it.platform)||\"PS5\")", "plat=String(platform||\"PS5\")", "variant"),
    ("phbFwVariant", "for(i=0;i<fits.length;i++) if(fits[i][\"default\"]===true) return fits[i];", "", "variant"),
    ("phbFwVerdict", "return ok===true?\"fits\":(ok===false?\"other\":\"unknown\");",
     "return ok===false?\"other\":\"fits\";", "verdict"),
    ("phbPickAsset", "}else if(vs.length && phbFwNum(fw)!==null){", "}else if(false){", "pick"),
    ("phbStem", "if(f) m=f;", "", "stem"),
    ("phbStem", "[a-z0-9]*(-pre(-[0-9a-f]{7,40})?)?$/", "[a-z0-9]*$/", "stem"),
    ("phbStem", "(-pre(-[0-9a-f]{7,40})?)?$/", "(-pre(-[0-9a-f]+)?)?$/", "stem"),
    ("phbStem", "(-pre(-[0-9a-f]{7,40})?)?$/", "(-pre(-[0-9a-z]{7,40})?)?$/", "stem"),
    ("phbStem", r"/[-_]v?\d+(\.\d+)*[a-z0-9]*(-pre(-[0-9a-f]{7,40})?)?$/",
     r"/([-_]v?\d+(\.\d+)*[a-z0-9]*|-pre(-[0-9a-f]{7,40})?)$/", "stem"),
    ("phbStem", "(-pre(-[0-9a-f]{7,40})?)?$/", "(-pre(-[0-9a-f]{6,40})?)?$/", "stem"),
]
C_EDITS = [
    ("pms_fw_from_bcd drops the minor byte", "header", "    minor = (int)((lo >> 4) * 10u + (lo & 15u));",
     "    minor = 0;"),
    ("pms_fw_parse no longer reads the console's word as text", "header",
     "if (n >= 3 && s[0] == '0' && (s[1] == 'x' || s[1] == 'X')) {", "if (0) {"),
    ("pms_fw_in takes NULL for every firmware", "header", "if (!range || fw < 100 || fw > 9999) return -1;",
     "if (!range) return 1;\n    if (fw < 100 || fw > 9999) return -1;"),
    ("pms_fw_in: an open low end is no end", "header", "lo = (ab == ae) ? 0 : pms_fw_end(range + ab, ae - ab);",
     "lo = (ab == ae) ? -1 : pms_fw_end(range + ab, ae - ab);"),
    ("pms_fw_in stops at the first span that takes the firmware", "header",
     "if (lo <= fw && fw <= hi) hit = 1;", "if (lo <= fw && fw <= hi) return 1;"),
    ("pm_stem keeps a firmware family", "pm_stem", "if (k > 0) { n = k; out[n] = 0; }", "if (0) { n = k; out[n] = 0; }"),
    ("p4_stem keeps a firmware family", "p4_stem", "if (k > 0) { n = k; out[n] = 0; }", "if (0) { n = k; out[n] = 0; }"),
    ("pm_stem keeps a pre-release tag", "pm_stem",
     "if (out[j] == '-' && out[j + 1] == 'p' && out[j + 2] == 'r' && out[j + 3] == 'e') {", "if (0) {"),
    ("pm_stem takes a hex tail of any length after -pre", "pm_stem", "e - h - 1 >= 7 && e - h - 1 <= 40", "e - h - 1 >= 1"),
    ("pm_stem takes any letters after -pre", "pm_stem", "(out[e] >= 'a' && out[e] <= 'f')", "(out[e] >= 'a' && out[e] <= 'z')"),
    ("p4_stem keeps a pre-release tag", "p4_stem",
     "if (j + 4 <= n && out[j] == '-' && out[j + 1] == 'p' && out[j + 2] == 'r' && out[j + 3] == 'e') {", "if (0) {"),
    ("p4_stem takes a hex tail of any length after -pre", "p4_stem", "e - h - 1 >= 7 && e - h - 1 <= 40", "e - h - 1 >= 1"),
    ("p4_stem takes any letters after -pre", "p4_stem", "(out[e] >= 'a' && out[e] <= 'f')", "(out[e] >= 'a' && out[e] <= 'z')"),
    ("pm_stem takes 6 hex characters after -pre", "pm_stem", "e - h - 1 >= 7 && e - h - 1 <= 40",
     "e - h - 1 >= 6 && e - h - 1 <= 40"),
    ("p4_stem takes 6 hex characters after -pre", "p4_stem", "e - h - 1 >= 7 && e - h - 1 <= 40",
     "e - h - 1 >= 6 && e - h - 1 <= 40"),
]
GEN_EDITS = [
    ("gen no longer counts the default variants", "    if defaults != 1:", "    if False:", "default variants"),
    ("gen no longer holds asset_name to the fixture releases",
     "            if not any(P._fw_asset_is(v.get(\"asset_name\"), n) for n in names):", "            if False:",
     "no fixture release has a file for"),
    ("gen lets two variants take one firmware", "                if overlap:", "                if False:",
     "two variants for one firmware"),
    ("gen lets a default that is not 4.0.1's pick through", "        if a and not any(v.get(\"default\") is True",
     "        if False and not any(v.get(\"default\") is True", "not the file 4.0.1 picked"),
    ("gen lets an unreadable entry range through", "    if c.get(\"fw_range\") is not None and not P.fw_range_ok(c[\"fw_range\"]):",
     "    if False:", "an entry range that cannot be read"),
    ("gen lets an unreadable fw_since range through", "                if not P.fw_range_ok(since[k]):", "                if False:",
     "a fw_since range that cannot be read"),
    ("gen lets two fw_since versions that are one through", "                    if P.version_cmp(k, k2) == 0:",
     "                    if False:", "two fw_since versions that are one"),
    ("gen lets fw_layer be anything", "    if c.get(\"fw_layer\") is not None and c.get(\"fw_layer\") is not True:",
     "    if False:", "fw_layer that is not true"),
    ("gen lets a variant's file_as be a path", "        if fa is not None and (not isinstance(fa, str)",
     "        if False and (not isinstance(fa, str)", "a variant file_as that is a path"),
    ("gen no longer reads a variant's regex", "                re.compile(an[1:-1])", "                re.compile(\"x\")",
     "a variant asset_name that is no regex"),
    ("gen lets a variant's default be anything",
     "        if v.get(\"default\") is not None and v.get(\"default\") is not True:", "        if False:",
     "a variant default that is neither true nor left out"),
    ("gen lets a fw_since version have no number", "                if not P.version_parts(k)[0]:", "                if False:",
     "a fw_since version with no number in it"),
    ("gen lets fw_since be no table", "            out.append(\"%s: fw_since is %r - {\\\"<version>\\\": <range>}\" % (who, since))",
     "            pass", "a fw_since that is no {version: range}"),
    ("gen lets one variant alone through", "len(vs) < 2", "len(vs) < 1", "one variant alone"),
    ("gen no longer reads a variant's range", "        if not P.fw_range_ok(v.get(\"fw_range\")):", "        if False:",
     "a variant range that cannot be read"),
    ("gen lets a variant name no file",
     "            out.append(\"%s: a variant has no asset_name - the exact name its project publishes the build under, "
     "or /regex/\"\n                       % who)", "            pass", "a variant with no asset_name"),
    ("gen holds variants to no release", "        out.append(\"%s: no release of %s in tools/fixtures to hold its variants to - "
     "add it to the `releases` of \"\n                   \"tools/fixtures/fw_cases.json\" % (who, c.get(\"repo\")))",
     "        pass", "variants whose project has no release in tools/fixtures"),
    ("gen lets an entry for both consoles give a bare range",
     "    if sum(1 for p in PLATFORMS if P.curated_serves(c, p)) > 1:", "    if False:", "on an entry for both consoles"),
    ("gen lets an unreadable known-versions range through", "        if isinstance(rec, dict) and rec.get(\"fw_range\") is not None and not P.fw_range_ok(rec[\"fw_range\"]):",
     "        if False:", "known-versions.json range"),
    ("gen writes no fw_known table", "    return dict((str(h).lower(), {\"fw_range\": r[\"fw_range\"]})",
     "    return {} if kv else dict((str(h).lower(), {\"fw_range\": r[\"fw_range\"]})", "fw_known table"),
    ("gen's field check forgets the 4.0.2 fields", "        lost = [f for f in FIELDS_400 + FIELDS_402",
     "        lost = [f for f in FIELDS_400", "field check names a row"),
    ("gen ships the superseded copies too",
     "    return [i for i in (items or []) if not (isinstance(i, dict) and i.get(\"superseded\"))]",
     "    return list(items or [])", "gen ships no superseded copy"),
]


def edited(text, old, new):
    return text.replace(old, new, 1) if text.count(old) == 1 else None


def main(argv=None):                                                     # noqa: C901
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="leave the perturbations out")
    ap.add_argument("--no-consoles", action="store_true", help="leave the two console toolchains out")
    ap.add_argument("-v", action="store_true", help="say what each perturbation turned red")
    a = ap.parse_args(argv)
    print("test_fw_rule")
    C = load_cases()
    cur = json.load(io.open(CURATED, encoding="utf-8"))
    kv_real = P.known_versions()
    html = read(WEB)
    ps5, ps4, header = read(PS5_C), read(PS4_C), read(FW_H) if os.path.exists(FW_H) else ""

    # ---- the table itself
    ok(all(len(C[s]) >= 10 for s in ("parse", "in", "range_for", "verdict", "pick", "stem")),
       "the case table has its sections", dict((s, len(C.get(s) or [])) for s in SECTIONS if s != "fix"))
    ok(any(c["in"] == 339869697 for c in C["parse"]) and any(c["in"] == "kstuff14.xx.elf" for c in C["stem"])
       and any(c["in"] == "shadowmountplus-14.xx.elf" for c in C["stem"])
       and any(c["in"] == "kstuff-14xx.elf" for c in C["stem"]),
       "the table asks 0x14420001 and the three firmware-family names a folder of 14.xx builds holds")
    its = C["items"]
    ok(any("platform" not in c and its[c["item"]].get("platform") == "PS4" and its[c["item"]].get("variants")
           for c in C["variant"])
       and any(its[c["item"]].get("variants") and its[c["item"]].get("fw_since") and c.get("asset") and c.get("version")
               for c in C["range_for"])
       and any(its[c["item"]].get("variants") and not (c.get("sha") or c.get("asset") or c.get("version"))
               and c["want"] is None for c in C["range_for"]),
       "the table asks a PS4 entry's variants with no console named, a copy both a variant and fw_since answer, and an "
       "entry with variants that no fact narrows to one build")
    stem_want = dict((c["in"], c["want"]) for c in C["stem"])
    ok(stem_want.get("webkit-autoloader-installer_v0.9.1-pre-8736bec.elf") == "webkit-autoloader-installer"
       == stem_want.get("webkit-autoloader-installer_v0.8.4.elf")
       and stem_want.get("x-1.0-prerelease.elf") == "x-1.0-prerelease" and stem_want.get("x-pre.elf") == "x-pre"
       and stem_want.get("x-1.0-abcdef1.elf") == "x-1.0-abcdef1"
       and stem_want.get("x-1.0-pre-abcdef.elf") == "x-1.0-pre-abcdef" and stem_want.get("x-1.0-pre-abcdef1.elf") == "x"
       and stem_want.get("x_v2.10.3-pre-abcdef0123456789abcdef0123456789abcdef01.elf") == "x"
       and stem_want.get("x-1.0-pre-abcdef0123456789abcdef0123456789abcdef012.elf")
       == "x-1.0-pre-abcdef0123456789abcdef0123456789abcdef012",
       "the table asks PLK's pre-release (one stem with its v0.8.4), three names the tag must not move: pre inside a "
       "word, a -pre with no version before it, a hex tail with no -pre - and both ends of the hash: 6 and 41 hex "
       "characters stay, 7 and 40 go")

    # ---- the PC
    got_py = py_answers(P, C)
    r = red(C, got_py)
    ok(not r, "the PC (companion/payloads.py) answers every case of the table", say_red(r))
    for s in SECTIONS:
        ok(not [x for x in r if x[0] == s], "the PC: %s" % s, "")

    # ---- the page
    fns = page_source(html)
    ok(all(fns[n] for n in PAGE_FNS), "the page has every function of the rule",
       [n for n in PAGE_FNS if not fns[n]])
    got_js, why = page_answers(fns, C) if all(fns[n] for n in PAGE_FNS) else (None, "missing functions")
    ok(got_js is not None, "the page's rule runs in node", why)
    if got_js is not None:
        r = red(C, got_js)
        ok(not r, "the page (web/index.html) answers every case of the table", say_red(r))
        diff = [(s, i) for s in SECTIONS for i, (x, y) in enumerate(zip(got_js.get(s) or [], got_py.get(s) or []))
                if x != SKIP and x != y]
        ok(not diff, "the page and the PC give the same answer to every case", diff[:8])

    # ---- the consoles
    pm, p4 = lift_c(ps5, "pm_stem"), lift_c(ps4, "p4_stem")
    ok(bool(header) and bool(pm) and bool(p4), "shared/pms_fw.h, pm_stem and p4_stem are there to be compiled",
       (bool(header), bool(pm), bool(p4)))
    c_skip = False
    if header and pm and p4:
        prog = c_program(header.replace('#include <stddef.h>', '#include <stddef.h>'), pm, p4, C)
        (out, why), = run_c_many([prog])
        if why == "skip":
            c_skip = True
            print("  SKIP: no C compiler here (WSL's gcc or this PC's) - the consoles' half was not run")
        else:
            ok(out is not None, "the consoles' rule compiles (-Wall -Wextra -Werror) and runs", why)
            if out is not None:
                got_c = c_answers(out, C)
                asked = sum(1 for k in got_c for v in got_c[k] if v != SKIP)
                ok(asked >= 120, "the consoles are asked the cases they can be asked (%d)" % asked)
                r = c_red(C, got_c)
                ok(not r, "both consoles (shared/pms_fw.h, pm_stem, p4_stem) answer every case they are asked",
                   say_red(r))
    if not a.no_consoles and header:
        console_compile()

    # ---- no other name moves
    for good, what, detail in name_checks(P):
        ok(good, what, detail)

    # ---- the generator and the shipped data
    import gen_payload_catalog as G
    rel_ok = [x for x in gen_checks(G, C, cur, kv_real)]
    for good, what, detail in rel_ok:
        ok(good, what, detail)
    try:
        doc = json.load(io.open(CATALOG, encoding="utf-8"))
    except (OSError, ValueError):
        doc = {}
    ok(doc.get("fw_known") == G.fw_known_table(kv_real),
       "the shipped catalogue's fw_known is known-versions.json's ranges (the page's kv)",
       (len(doc.get("fw_known") or {}), len(G.fw_known_table(kv_real))))
    lost = [x for x in G.lost_fields(doc, cur) if any(f in x for f in G.FIELDS_402)]
    ok(not lost and any(i.get("variants") for i in doc.get("items") or []),
       "every catalogue row of an entry with a firmware field carries it", lost[:4])
    wk = [(i.get("file"), i.get("version"), i.get("version_from"), i.get("have"))
          for i in doc.get("items") or [] if i.get("id") == "webkit-autoloader-installer" and i.get("platform") == "PS5"]
    ok(not [i for i in doc.get("items") or [] if i.get("superseded")]
       and not [i for i in doc.get("items") or [] if "-pre-" in str(i.get("id") or "")] and len(wk) == 1,
       "the shipped catalogue lists one row per program: no superseded copy, no pre-release with an id of its own, one "
       "WebKit installer", wk)
    for good, what, detail in shipped_checks(P, C, cur, kv_real, fns):
        ok(good, what, detail)
    for good, what, detail in d2_checks(P, cur, C["kv"]):
        ok(good, what, detail)

    # ---- (4.0.3) what a release's notes say, read on the PC alone, and what is written down of it
    nt = C.get("notes") or []
    ok(len(nt) >= 20 and sum(1 for c in nt if c.get("want")) >= 8 and sum(1 for c in nt if not c.get("want")) >= 12,
       "the table asks the notes reader both ways: the makers' phrases, and the ways a note says it does not fit",
       (len(nt), sum(1 for c in nt if c.get("want"))))
    r = notes_red(C, notes_answers(P, C))
    ok(not r, "the PC reads one PS5 range out of a release's notes exactly as every notes case says (fw_from_notes)", r[:6])
    rc = [c for c in C["range_for"] if "stated" in c or C["items"][c["item"]].get("fw_upto")]
    ok(len(rc) >= 15 and any(c.get("stated") and C["items"][c["item"]].get("fw_layer") for c in rc)
       and any(C["items"][c["item"]].get("fw_upto") and c["want"] is None for c in rc)
       and any(C["items"][c["item"]].get("fw_upto") and c.get("sha") for c in rc),
       "the table asks fw_upto below, at and above its release, of the system layer and against a known build - and what a "
       "release states, of the system layer and a build per firmware", len(rc))
    for good, what, detail in kv_record_checks(P):
        ok(good, what, detail)

    # ---- the perturbations: each one a copy of the code with one behaviour taken out, which has to turn the
    # check that owns that behaviour red - and nothing else may be broken by it (a copy that does not load,
    # run or compile proves nothing)
    if not a.quick:
        src_py = read(PAYLOADS_PY)
        for what, old, new, sec in PY_EDITS:
            t2 = edited(src_py, old, new)
            ok(t2 is not None, "perturbation %r still matches payloads.py" % what)
            if t2 is None:
                continue
            try:
                M = load_module(PAYLOADS_PY, t2, "payloads_fwp")
            except Exception as e:                                       # noqa: BLE001
                ok(False, "the perturbed copy of payloads.py loads (%s)" % what, e)
                continue
            rr = red(C, py_answers(M, C))
            if a.v:
                print("    PERTURBED (PC) %s -> %s" % (what, say_red(rr, 3)))
            ok(any(x[0] == sec for x in rr), "the table notices: %s (PC, %s)" % (what, sec),
               "still green" if not rr else "red elsewhere only: " + say_red(rr, 2))
            if sec == "stem":
                # (the proof over every shipped and fixture name can fail too)
                bad = [w for g2, w, _d in name_checks(M) if not g2]
                if a.v:
                    print("    PERTURBED (names) %s -> %s" % (what, "; ".join(bad)[:200]))
                ok(bool(bad), "the name proof notices: %s" % what, "still green")
        for what, old, new, expect in D2_EDITS:
            t2 = edited(src_py, old, new)
            ok(t2 is not None, "perturbation %r still matches payloads.py" % what)
            if t2 is None:
                continue
            M = load_module(PAYLOADS_PY, t2, "payloads_fwp")
            bad = [w for g2, w, _d in d2_checks(M, cur, C["kv"]) if not g2]
            if a.v:
                print("    PERTURBED (D2) %s -> %s" % (what, "; ".join(bad)[:300]))
            ok(any(expect in w for w in bad), "the D2 checks notice: %s" % what, bad or "still green")
        for fn, old, new, sec in PAGE_EDITS:
            n = (fns.get(fn) or "").count(old)
            ok(n == 1, "perturbation of %s still matches its text" % fn, "%r found %d times" % (old[:60], n))
            if n != 1:
                continue
            f2 = dict(fns)
            f2[fn] = fns[fn].replace(old, new, 1)
            g2, why2 = page_answers(f2, C)
            ok(g2 is not None, "the perturbed page still runs (%s: %s)" % (fn, old[:40]), why2)
            if g2 is None:
                continue
            rr = red(C, g2)
            if a.v:
                print("    PERTURBED (page) %s: %s -> %s" % (fn, old[:50], say_red(rr, 3)))
            ok(any(x[0] == sec for x in rr), "the table notices %s being broken (page, %s): %s" % (fn, sec, old[:50]),
               "still green" if not rr else "red elsewhere only: " + say_red(rr, 2))
        for what, old, new in NOTES_EDITS:
            t2 = edited(src_py, old, new)
            ok(t2 is not None, "perturbation %r still matches payloads.py" % what)
            if t2 is None:
                continue
            M = load_module(PAYLOADS_PY, t2, "payloads_fwp")
            rr = notes_red(C, notes_answers(M, C))
            if a.v:
                print("    PERTURBED (notes) %s -> %s" % (what, rr[:2]))
            ok(bool(rr), "the notes cases notice: %s" % what, "still green")
        for what, old, new in KV_EDITS:
            t2 = edited(src_py, old, new)
            ok(t2 is not None, "perturbation %r still matches payloads.py" % what)
            if t2 is None:
                continue
            M = load_module(PAYLOADS_PY, t2, "payloads_fwp")
            bad = [w for g2, w, _d in kv_record_checks(M) if not g2]
            if a.v:
                print("    PERTURBED (kv) %s -> %s" % (what, "; ".join(bad)[:300]))
            ok(bool(bad), "the record checks notice: %s" % what, "still green")
        if header and pm and p4 and not c_skip:
            progs, labels = [], []
            for what, where, old, new in C_EDITS:
                h2, pm2, p42 = header, pm, p4
                if where == "header":
                    h2 = edited(header, old, new)
                elif where == "pm_stem":
                    pm2 = edited(pm, old, new)
                else:
                    p42 = edited(p4, old, new)
                ok(None not in (h2, pm2, p42), "perturbation %r still matches its text" % what)
                if None in (h2, pm2, p42):
                    continue
                progs.append(c_program(h2, pm2, p42, C))
                labels.append(what)
            for what, (out2, why2) in zip(labels, run_c_many(progs)):
                ok(out2 is not None, "the perturbed console code still compiles and runs (%s)" % what, why2)
                if out2 is None:
                    continue
                rr = c_red(C, c_answers(out2, C))
                if a.v:
                    print("    PERTURBED (console) %s -> %s" % (what, say_red(rr, 3)))
                ok(bool(rr), "the table notices: %s (console)" % what, "still green")
        src_gen = read(GEN_PY)
        for what, old, new, expect in GEN_EDITS:
            t2 = edited(src_gen, old, new)
            ok(t2 is not None, "perturbation %r still matches gen_payload_catalog.py" % what)
            if t2 is None:
                continue
            G2 = load_module(GEN_PY, t2, "gen_fwp")
            # (the copy is loaded from a temporary file: its own paths are put back to this tree's)
            G2.HERE, G2.ROOT, G2.CURATED, G2.FIXTURE_RELEASES = G.HERE, G.ROOT, G.CURATED, G.FIXTURE_RELEASES
            G2._fixture_memo.clear()
            bad = [w for g2, w, _d in gen_checks(G2, C, cur, kv_real) if not g2]
            if a.v:
                print("    PERTURBED (gen) %s -> %s" % (what, "; ".join(bad)[:300]))
            ok(any(expect in w for w in bad), "the generator checks notice: %s" % what, bad or "still green")
            ok(not [w for w in bad if "the real curated table" in w],
               "...and the real table still passes that copy (%s)" % what, bad)
        # the data: El Nino's overrides out of a copy of the table -> it needs the length rule
        cur2 = copy.deepcopy(cur)
        cur2["payloads"]["elnino-autoloader"].pop("overrides", None)
        bad = [w for g2, w, _d in shipped_checks(P, C, cur2, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) elnino-autoloader without its overrides -> %s" % "; ".join(bad)[:300])
        ok(any("El Nino installer 1.0.4" in w for w in bad), "the shipped checks notice the El Nino entry without overrides")
        cur3 = copy.deepcopy(cur)
        cur3["payloads"]["kstuff-ng"]["variants"][1]["fw_range"] = "13.00-14.42"
        cur3["payloads"]["kstuff-ng"]["variants"].reverse()
        bad = [w for g2, w, _d in shipped_checks(P, C, cur3, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) Kstuff-NG's variants reversed and widened -> %s" % "; ".join(bad)[:300])
        ok(any("Kstuff-NG" in w for w in bad), "the shipped checks notice Kstuff-NG's variants changed")
        cur4 = copy.deepcopy(cur)
        cur4["payloads"]["onionhen"].pop("fw_range")
        bad = [w for g2, w, _d in shipped_checks(P, C, cur4, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) OnionHEN without its range -> %s" % "; ".join(bad)[:300])
        ok(any("OnionHEN" in w for w in bad), "the shipped checks notice OnionHEN without its range")
        cur5 = copy.deepcopy(cur)
        cur5["payloads"]["byepervisor-reborn"].pop("fw_layer")
        bad = [w for g2, w, _d in shipped_checks(P, C, cur5, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) Byepervisor without fw_layer -> %s" % "; ".join(bad)[:300])
        ok(any("fw_layer is on exactly" in w for w in bad), "the shipped checks notice Byepervisor without fw_layer")
        cur6 = copy.deepcopy(cur)
        cur6["payloads"]["webkit-autoloader-installer"].pop("fw_since")
        cur6["payloads"]["webkit-autoloader-installer"]["fw_range"] = {"PS5": "3.00-13.60"}
        bad = [w for g2, w, _d in shipped_checks(P, C, cur6, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) the WebKit installer's range for every build again -> %s" % "; ".join(bad)[:300])
        ok(any("never fits" in w for w in bad) and any("a copy no version names" in w for w in bad),
           "the shipped checks notice the WebKit installer's 3.00-13.60 said of every build again")
        cur8 = copy.deepcopy(cur)
        v8 = cur8["payloads"]["kstuff-ng"]["variants"]
        v8[0]["fw_range"], v8[1]["fw_range"] = v8[1]["fw_range"], v8[0]["fw_range"]
        bad = [w for g2, w, _d in shipped_checks(P, C, cur8, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) Kstuff-NG's two ranges swapped -> %s" % "; ".join(bad)[:300])
        ok(any("13.60 and below is 4.0.1" in w for w in bad) and any("and the same files on the page (" in w for w in bad),
           "the shipped checks notice a firmware of 13.60 and below picking another file than 4.0.1 did")
        cur9 = copy.deepcopy(cur)
        cur9["homebrews"]["PPSA99251"]["fw_range"] = cur9["homebrews"]["PPSA99251"]["fw_since"]["1.1.8"]
        bad = [w for g2, w, _d in shipped_checks(P, C, cur9, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) OGBox's range of 1.1.8 said of every build -> %s" % "; ".join(bad)[:300])
        ok(any("OGBox 1.1.7 on 14.42" in w for w in bad), "the shipped checks notice OGBox's 1.1.8 range said of 1.1.7 too")
        cur10 = copy.deepcopy(cur)
        cur10["payloads"]["omnipad-ce"].pop("fw_since")
        bad = [w for g2, w, _d in shipped_checks(P, C, cur10, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) OmniPad CE without 1.7.7's 14.42 -> %s" % "; ".join(bad)[:300])
        ok(any("OmniPad CE 1.7.7 on 14.42" in w for w in bad), "the shipped checks notice OmniPad CE without 1.7.7's range")
        # (4.0.4) a range read of one release said of every build, and one release's range taken away
        cur11 = copy.deepcopy(cur)
        cur11["payloads"]["nexhen"]["fw_range"] = cur11["payloads"]["nexhen"]["fw_since"]["1.50"]
        bad = [w for g2, w, _d in shipped_checks(P, C, cur11, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) nexHEN's range of 1.50 said of every build -> %s" % "; ".join(bad)[:300])
        ok(any("nexHEN 1.10 on 14.42" in w for w in bad), "the shipped checks notice nexHEN's 1.50 range said of 1.10 too")
        cur12 = copy.deepcopy(cur)
        cur12["payloads"]["ps5upload"]["fw_since"].pop("14.0.0")
        bad = [w for g2, w, _d in shipped_checks(P, C, cur12, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) PS5Upload without 14.0.0's 14.42 -> %s" % "; ".join(bad)[:300])
        ok(any("PS5Upload 14.0.18 on 14.42" in w for w in bad), "the shipped checks notice PS5Upload without 14.0.0's range")
        cur13 = copy.deepcopy(cur)
        cur13["homebrews"]["PPSA92000"]["fw_range"] = cur13["homebrews"]["PPSA92000"]["fw_since"]["4.0.1"]
        bad = [w for g2, w, _d in shipped_checks(P, C, cur13, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) RecompStore's range of 4.0.1 said of every build -> %s" % "; ".join(bad)[:300])
        ok(any("RecompStore 4.0.0 on 14.42" in w for w in bad), "the shipped checks notice RecompStore's 4.0.1 range said of 4.0.0")
        # PS5Upload without 13.1.56's 14.23, and its oldest range back as the entry's own (fw_range) - which an offer,
        # a copy whose version nobody recorded, was held to: the page hid it on 14.xx until an Updates list read its newest
        cur14 = copy.deepcopy(cur)
        cur14["payloads"]["ps5upload"]["fw_since"].pop("13.1.56")
        bad = [w for g2, w, _d in shipped_checks(P, C, cur14, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) PS5Upload without 13.1.56's 14.23 -> %s" % "; ".join(bad)[:300])
        ok(any("PS5Upload 13.1.57 on 14.23" in w for w in bad), "the shipped checks notice PS5Upload without 13.1.56's range")
        cur15 = copy.deepcopy(cur)
        cur15["payloads"]["ps5upload"]["fw_range"] = cur15["payloads"]["ps5upload"]["fw_since"].pop("5.35.0")
        bad = [w for g2, w, _d in shipped_checks(P, C, cur15, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) PS5Upload's oldest range the entry's own -> %s" % "; ".join(bad)[:300])
        ok(any("a PS5Upload whose version nobody recorded (an offer) on 14.42" in w for w in bad)
           and any("shipped (page): a PS5Upload whose version nobody recorded" in w for w in bad),
           "the shipped checks notice PS5Upload's oldest range said of a copy no version names, on the PC and on the page")
        # (4.0.4) the page's twin of the 4.0.4 entries' cases: a page that never reads fw_since is red there,
        # and the PC's half of the same cases stays green
        f11 = dict(fns)
        old11 = 'if(v && since && typeof since==="object" && !(since instanceof Array)){'
        ok(f11["phbFwRangeFor"].count(old11) == 1, "the page twin's perturbation still matches phbFwRangeFor")
        f11["phbFwRangeFor"] = f11["phbFwRangeFor"].replace(old11, "if(false){", 1)
        bad = [w for g2, w, _d in shipped_checks(P, C, cur, kv_real, f11) if not g2]
        if a.v:
            print("    PERTURBED (page, 4.0.4) phbFwRangeFor never reads fw_since -> %s" % "; ".join(bad)[:300])
        ok(any("shipped (page): OGBox 1.1.8 on 14.42 is fits" in w for w in bad)
           and not any(w.startswith("shipped: ") for w in bad),
           "the shipped checks notice the page's twin of the 4.0.4 cases going wrong, and only the page's", bad)
        cur7 = copy.deepcopy(cur)
        cur7["payloads"]["webkit-autoloader-installer"]["ver_re"] = "/app/([0-9][0-9.]*)/"
        bad = [w for g2, w, _d in shipped_checks(P, C, cur7, kv_real, fns) if not g2]
        if a.v:
            print("    PERTURBED (data) the WebKit installer's version pattern without the pre-release tag -> %s"
                  % "; ".join(bad)[:300])
        ok(any("0.9.1-pre-8736bec" in w for w in bad) and not any("0.8.4 is named" in w for w in bad),
           "the shipped checks notice the WebKit installer's version pattern without the pre-release tag")

    print("test_fw_rule: %s (%d checks)" % ("FAIL" if fails else "OK", count[0]))
    return 1 if fails else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    finally:
        shutil.rmtree(_CFG, ignore_errors=True)
