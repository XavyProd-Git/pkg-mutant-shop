#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PERTURBED: (E1 stable_only) release_choose's pre-release skip removed (`if (!is_draft && stable)` -> `if (0)`) -> "stable_only: Bazzite - the newest stable (v3.2.2), not the newest pre-release" and the other stable cases
# PERTURBED: the single-object stable rule removed (`if (stable) {` -> `if (0) {` in the '{' branch) -> "stable_only: one release object that is a pre-release is no answer"
# PERTURBED: release_choose picks by list order again under stable (the published_at compare dropped: `strcmp(key, best_key) > 0` -> `0`) -> "stable_only: the newest stable by published_at, not the first listed"
# PERTURBED: (E7.5) the pkg-zone lane never chosen (`pz = (pl == 15 && ...)` -> `pz = 0`) -> every "pkg-zone:" case
# PERTURBED: the size not handed back (`if (size && vsz > 0) *size = vsz;` -> nothing) -> "pkg-zone: ITEM00001 for the PS5 - latest.ps5 1.14, its size, its download address" and the other sized cases
# PERTURBED: the 256 KiB cap removed (`pz_max + 1 : bufsz` -> `bufsz : bufsz`) -> "pkg-zone: a catalogue past 256 KiB is not read"
# PERTURBED: a key taken without its colon (json_own's `*v != ':'` test dropped) -> "pkg-zone: the console's name as a VALUE beside the key is not the key"
# PERTURBED: the active release not preferred without a latest (`else if (act && !bact)` -> `else if (0)`) -> "pkg-zone: no latest for this console - its ACTIVE release, not the highest"
# PERTURBED: the "latest" alias accepted (`strcasecmp(ver, "latest")` -> `1`) -> "pkg-zone: a latest that is the alias \"latest\" is no version"
# PERTURBED: the release's own size taken from the first row of that version, never the active one (`(vsz < 0 || (act && !vact))` -> `(vsz < 0 || (act && vact < 0))`) -> "pkg-zone: two rows of one version - the ACTIVE row's size, whichever is listed first" (EDGE00005)
# PERTURBED: (E7.4) release_assets drops .elf from what it keeps (KEEP without ".elf") -> "ps-patch-system: all four builds, both consoles', reach the page - the console chooses none (E7.4)"
# PERTURBED: the pattern's console not checked (`good && (!strcmp(plat, "ps4") || !strcmp(plat, "ps5"))` -> `good && 1`) -> "pkg-zone: ...and so is a console that is neither"
# PERTURBED: json_obj_end blind to strings (`if (*q == '"') { instr = 1; continue; }` -> `if (0) ...`) -> "pkg-zone: a brace or a quote inside a string is text, not where the entry ends" (EDGE00006)
# PERTURBED: (shared spec) the entry chosen by its first six characters (`strcasecmp(t, id)` -> `strncasecmp(t, id, 6)`) -> "PS5 server.c: shared spec xplorer-no-ps5" (LAPY20011's PS5 build answered for LAPY20009) and the EDGE cases
# PERTURBED: (shared spec) PMS_RELEASE_ASSETS_PZ_SHARED naming no file -> "FAIL: ... is not there - the shared pkg-zone spec (CONTRACT E7.5) every lane answers"; a copy with item-ps5's size + 1 -> "PS5 server.c: shared spec item-ps5" and "PS4 github_lane.h: shared spec item-ps5"; a copy whose first case gains "stable_only" -> "has fields this gate does not read (stable_only)"; the real spec green (90 checks)
# PERTURBED: a catalogue key read at any depth again (json_own -> json_str_after_lim / strstr, in turn): a release's version -> "pkg-zone: a release's nested object carries a version before its own" (1.2 -> 9.60); latest.<console>'s version -> "pkg-zone: ...and so may latest's"; an entry's titleId -> "pkg-zone: an id another entry mentions in a nested list"; the depth test itself dropped (`depth != 1 ||` removed) -> all of them and "pkg-zone: a release's own \"latest\" flag, listed before the latest object, is not it"
# PERTURBED: the first entry of an id taken whatever it holds (the entry loop ended at `listed = 1`) -> "pkg-zone: two entries of one id - the one with a build for this console, not the first"
# PERTURBED: a size followed by an exponent or a point read as the digits before it (the `*se` tests dropped) -> "pkg-zone: a size written 1e9 is not 1 - not stated" and "...nor is 62849024.0 held to"; the fifteen-digit bound dropped -> "pkg-zone: ...nor a number no file has"
# PERTURBED: the 256 KiB cap at 64 KiB -> "pkg-zone: a catalogue of 200000 bytes is read" and "...and one of 262143, the last size that is"; at 296 KiB -> "pkg-zone: one of 262144 bytes is not"
# PERTURBED: what an entry refused for its alias said left behind for the next one of its id (`ver[0] = 0;` in front of its latest dropped) -> "pkg-zone: two entries of one id, the first one's latest an alias - the second's active build is the answer" on both consoles' files
# PERTURBED: UP_MAX back to 40 -> "PS5 server.c: a slot for every source the page asks this console about" (43 sources, 40 slots); the page asking for nothing (phbConsoleSweep's `repos.push(k)` dropped, through PMS_RELEASE_ASSETS_PAGE) -> "the page was asked what it asks a console, and it named 0 sources - 42 projects of the catalogue are missing from them"
# PERTURBED: the repo's github_lane.h with no 4.0.0 lane -> "PS4 github_lane.h: this file does not carry the 4.0.0 lane ... regenerate it with tools/ps4_sync_github_lane.py" (green with the regenerated copy)
"""Gate: a console keeps the files a release could actually be updated from, and says when it
could not keep them all.

WHY THIS EXISTS. Both consoles hold UP_ASSETS (12) files per release - and UP_MAX of those records in
their own memory - and used to fill them in the order api.github.com lists them. A
busy release lost its build to its own checksums and toolchain tarballs: PSFlycast v1.3.0 has
twelve assets with the zip tenth, and v1.1.0 had eighteen with the zip sixteenth, which the console
reported as "nothing to take" while the update sat on the project's page.

release_assets() in ps5-app/onconsole/server.c (and, generated, the PS4's github_lane.h) now keeps
only names ending .elf .pkg .zip .dat .bin - every extension a catalogue entry picks - and never a
source archive, and sets `truncated` when there were more such files than slots. This lifts it OUT
OF BOTH FILES BY TEXT, compiles it, and runs it on release JSON shaped the way api.github.com sends
it (an asset's own "url" before its uploader's, digest as "sha256:...", the browser url last).

4.0.0 (CONTRACT E1/E7.4/E7.5), on the same lane, lifted the same way from both files:
  * THE CONSOLE NEVER CHOOSES A FILE - the page does (phbPickAsset), the PC does (pick_asset). So
    "orbis = PS4, prospero = PS5" lives in those two pickers; what the console owes them is every
    build of a release, both consoles' included: ps-patch-system's four ELFs (patch-bundle-loader-
    prospero/-orbis, patch-bundle-prospero/-orbis) all reach the page, and its .sha256 files do not.
  * stable_only: release_choose(..., stable=1) takes the newest release that is NOT a pre-release, by
    published_at, a draft never - Bazzite's v3.2.2 over its newer pre-release v3.4.2 - and NULL when
    there is none (one object that is a pre-release included); stable=0 answers as it always did.
  * pkg-zone's JSON catalogue (`source_api: "pkg-zone"`): direct_latest with the index
    https://pkg-zone.com/api/v1/catalog reads tools/fixtures/pkgzone_catalog_c.json (trimmed from the
    real catalogue: ITEM00001 for both consoles, LAPY20009, plus made-up corner cases) - the entry by
    title id and console, latest.<console>.version (else the active release, else the highest), that
    release's size, the /download/<console>/<ID>/<version> address; a body of 256 KiB or more is refused and
    one a byte shorter is read, and a page that is not that catalogue is read as before (size 0). Every key
    is an object's OWN (json_own): a nested object's version, id or size never answers for the entry around
    it. The network is a stub.

AND A SLOT FOR EVERY SOURCE. The answers are kept in UP_MAX slots, and a slot taken by another project is
a question GitHub is asked again - and, for a pkg-zone download, the size it is held to gone. So the page is
asked what it asks: phbConsoleSweep and what it calls, out of web/index.html, run in node over the shipped
catalogue with every item on the console and every source failing (which is when an entry's second source is
asked as well), and the distinct questions per console have to fit that console's UP_MAX.

The PS4's github_lane.h is GENERATED from server.c (tools/ps4_sync_github_lane.py); until it is
regenerated it does not carry the 4.0.0 lane, and this gate says so (as ps4_sync_github_lane --check
does) instead of passing on what is not there.

Uses the host gcc, or WSL's; skips (exit 0, and says so) when neither is there.

    python tools/test_release_assets_c.py

PMS_RELEASE_ASSETS_SERVER_C and PMS_RELEASE_ASSETS_GITHUB_LANE point it at other copies (a perturbation
run, or a github_lane.h regenerated into a scratch folder); PMS_RELEASE_ASSETS_PZ_SHARED at another copy
of the shared spec, PMS_RELEASE_ASSETS_PAGE at another index.html.

THE SHARED SPEC. tools/fixtures/pkgzone_catalog.json (read, never written here) is the
pkg-zone table every lane answers - the PC, the page and both consoles. Its `_cases` run on BOTH files
above against ITS catalogue, exactly: the version, size and address of an answer, the sentence of a
refusal. A case with a field this gate does not read is refused, never skipped, and a missing spec is a
FAIL. pkgzone_catalog_c.json stays the C reader's own corner cases (a brace inside a string, the 256 KiB
cap, the page fallback) that are the console's alone.
"""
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
SOURCES = (
    ("PS5 server.c", os.environ.get("PMS_RELEASE_ASSETS_SERVER_C") or
     os.path.join(ROOT, "ps5-app", "onconsole", "server.c")),
    ("PS4 github_lane.h", os.environ.get("PMS_RELEASE_ASSETS_GITHUB_LANE") or
     os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h")),
)
PZ_FIXTURE = os.path.join(HERE, "fixtures", "pkgzone_catalog_c.json")
# The SHARED spec (read only here): its `_cases` are what every lane answers on its catalogue
PZ_SHARED = os.environ.get("PMS_RELEASE_ASSETS_PZ_SHARED") or os.path.join(HERE, "fixtures", "pkgzone_catalog.json")
PAGE = os.environ.get("PMS_RELEASE_ASSETS_PAGE") or os.path.join(ROOT, "web", "index.html")
CATALOG = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")
SHARED_KEYS = {"id", "pins", "title_id", "console", "pattern", "version", "size", "url", "error"}

from ps4_sync_cheat_core import defn, region                   # noqa: E402

HEX = "ab" * 32


def asset(i, name, size=1000):
    return {"url": "https://api.github.com/repos/o/r/releases/assets/%d" % i, "id": i,
            "node_id": "RA_%d" % i, "name": name, "label": "",
            "uploader": {"login": "someone", "id": 7, "url": "https://api.github.com/users/someone",
                         "type": "User"},
            "content_type": "application/octet-stream", "state": "uploaded", "size": size,
            "digest": "sha256:" + HEX, "download_count": 3,
            "browser_download_url": "https://github.com/o/r/releases/download/v1/%s" % name}


def release(tag, names, sizes=None):
    sizes = sizes or {}
    return {"url": "https://api.github.com/repos/o/r/releases/1", "tag_name": tag,
            "name": "Release " + tag, "draft": False, "prerelease": False,
            "assets": [asset(100 + i, n, sizes.get(n, 1000)) for i, n in enumerate(names)],
            "body": "notes for %s, see ffmpeg.tar.xz" % tag}


TOOLCHAIN = ["ffmpeg.tar.xz", "libretro-db.tar.xz", "libsmb2.tar.xz", "mbedtls.tar.xz",
             "PS5_Mesa.tar.xz", "PS5_PayloadSDK-a.tar.xz", "PS5_PayloadSDK-b.tar.xz",
             "PS5_Vulkan.tar.xz", "PSFlyCast-v1.3.0-source.tar.xz"]

# (label, release list, max, expected names in order, expected truncated)
CASES = [
    ("PSFlycast v1.3.0: twelve assets, the zip tenth",
     [release("v1.3.0", TOOLCHAIN + ["PSFlyCast-v1.3.0.zip", "SHA256SUMS", "SOURCES.txt"],
              {"PSFlyCast-v1.3.0.zip": 21985830})],
     12, ["PSFlyCast-v1.3.0.zip"], 0),
    ("PSFlycast v1.1.0: eighteen assets, the zip sixteenth",
     [release("v1.1.0", TOOLCHAIN + ["extra%d.tar.gz" % i for i in range(6)]
              + ["PSFlyCast-v1.1.0.zip", "SHA256SUMS", "SOURCES.txt"])],
     12, ["PSFlyCast-v1.1.0.zip"], 0),
    ("a payload and its checksum file",
     [release("v0.6.1", ["ps4mount.elf", "ps4mount.elf.sha256"])],
     12, ["ps4mount.elf"], 0),
    ("every installable extension, any case; signatures, notes and source archives never",
     [release("v2", ["notes.txt", "x.sig", "x.asc", "x.md5", "SHA256SUMS.txt", "Emu-v2-source.zip",
                     "SourceCode.zip", "emu_src.zip", "OpenSourceEmu.zip", "emu.ZIP", "download0.dat",
                     "payload.bin", "game.PKG", "tool.elf", "pkg.tar.gz"])],
     12, ["OpenSourceEmu.zip", "emu.ZIP", "download0.dat", "payload.bin", "game.PKG", "tool.elf"], 0),
    ("more installable files than slots: the first twelve, and it says so",
     [release("v3", ["p%02d.elf" % i for i in range(14)])],
     12, ["p%02d.elf" % i for i in range(12)], 1),
    ("exactly as many as there are slots: not truncated",
     [release("v4", ["q%02d.elf" % i for i in range(12)] + ["q.sha256"])],
     12, ["q%02d.elf" % i for i in range(12)], 0),
    ("bounded to THIS release: the next one's files are not read as its own",
     [release("v5", ["a.txt"]), release("v4", ["old.elf"])],
     12, [], 0),
    # 4.0.0 (E7.4): the console reports every build and chooses none - the PS5's (prospero) and the
    # PS4's (orbis) both reach the page, whose picker (and the PC's) knows the two names
    ("ps-patch-system: all four builds, both consoles', reach the page - the console chooses none (E7.4)",
     [release("38108724867", ["patch-bundle-loader-prospero.elf", "patch-bundle-loader-orbis.elf",
                              "patch-bundle-prospero.elf", "patch-bundle-orbis.elf",
                              "patch-bundle-loader-prospero.elf.sha256", "patch-bundle-loader-orbis.elf.sha256"],
              {"patch-bundle-loader-prospero.elf": 1794904, "patch-bundle-loader-orbis.elf": 2063384,
               "patch-bundle-prospero.elf": 8064888, "patch-bundle-orbis.elf": 9126000})],
     12, ["patch-bundle-loader-prospero.elf", "patch-bundle-loader-orbis.elf", "patch-bundle-prospero.elf",
          "patch-bundle-orbis.elf"], 0),
]


def c_harness(path):
    lines = io.open(path, encoding="utf-8", errors="replace").read().split("\n")
    asset_t = region(lines, "/* One file attached to a release", "#define UP_ASSETS")
    if not asset_t:
        return None, "up_asset_t / UP_ASSETS was not found"
    fns = []
    for fn in ("json_str_after_lim", "json_num_after", "release_assets"):
        t = defn(lines, fn)
        if t is None:
            # The PS4 file takes these two from cheat_core.h, so lift them from the PS5 source.
            t = defn(io.open(SOURCES[0][1], encoding="utf-8", errors="replace").read().split("\n"),
                     fn) if fn != "release_assets" else None
        if t is None:
            return None, "%s was not found" % fn
        fns.append(t)
    body = ["#define _GNU_SOURCE", "#include <stdio.h>", "#include <stdlib.h>",
            "#include <string.h>", "#ifdef _WIN32", "#define strncasecmp _strnicmp",
            "#define strcasecmp _stricmp", "#else", "#include <strings.h>", "#endif",
            asset_t] + fns + ["int main(void){", "  static up_asset_t a[UP_ASSETS + 4]; int n, tr;"]
    for _lbl, rels, mx, _want, _tr in CASES:
        doc = json.dumps(rels)
        endoff = len("[") + len(json.dumps(rels[0]))
        body.append("  { const char *d = %s; n = release_assets(d, d + %d, a, %d, &tr);"
                    % (json.dumps(doc), endoff, mx))
        body.append('    printf("%d %d", n, tr); for (int i = 0; i < n; i++) '
                    'printf("\\t%s|%s|%lld|%s", a[i].name, a[i].url, a[i].size, a[i].digest);'
                    ' printf("\\n"); }')
    body.append("  return 0; }")
    return "\n".join(body) + "\n", ""


# ============================== 4.0.0: stable_only and pkg-zone =============================
def gh_rel(tag, pre, published, draft=False, created=None, body="notes"):
    return {"url": "https://api.github.com/repos/o/r/releases/%s" % tag, "tag_name": tag, "draft": draft,
            "prerelease": pre, "created_at": created or published, "published_at": published,
            "assets": [asset(1, "x-%s.elf" % tag)], "body": body}


# (label, the document - a list or one object, stable, the tag it must choose or None)
BAZZITE = [gh_rel("v3.4.2", True, "2026-12-01T10:00:00Z"), gh_rel("v3.4.1", True, "2026-11-30T20:00:00Z"),
           gh_rel("v3.4", True, "2026-11-30T09:00:00Z"), gh_rel("v3.3.1", True, "2026-11-29T22:00:00Z"),
           gh_rel("v3.3", True, "2026-11-29T21:00:00Z"), gh_rel("v3.2.2", False, "2026-11-29T12:00:00Z"),
           gh_rel("v3.2.1", False, "2026-11-20T12:00:00Z")]
STABLE_CASES = [
    ("stable_only: Bazzite - the newest stable (v3.2.2), not the newest pre-release", BAZZITE, 1, "v3.2.2"),
    ("stable_only: ...and without stable_only the newest release as before (v3.4.2)", BAZZITE, 0, "v3.4.2"),
    ("stable_only: the newest stable by published_at, not the first listed",
     [gh_rel("a1", False, "2026-10-01T00:00:00Z"), gh_rel("b2", False, "2026-10-05T00:00:00Z"),
      gh_rel("c3", True, "2026-10-09T00:00:00Z")], 1, "b2"),
    ("stable_only: a draft is never the answer, stable or not",
     [gh_rel("d9", False, "2026-12-02T00:00:00Z", draft=True), gh_rel("p8", True, "2026-12-01T00:00:00Z"),
      gh_rel("s7", False, "2026-11-01T00:00:00Z")], 1, "s7"),
    ("stable_only: nothing but pre-releases - no answer (the page reads GitHub itself)",
     [gh_rel("b3", True, "2026-12-01T00:00:00Z"), gh_rel("b2", True, "2026-11-01T00:00:00Z")], 1, None),
    ("stable_only: ...which stable=0 answers with the newest, as before",
     [gh_rel("b3", True, "2026-12-01T00:00:00Z"), gh_rel("b2", True, "2026-11-01T00:00:00Z")], 0, "b3"),
    ("stable_only: one release object that is a pre-release is no answer",
     gh_rel("one-pre", True, "2026-12-01T00:00:00Z"), 1, None),
    ("stable_only: ...one that is stable is", gh_rel("one-ok", False, "2026-12-01T00:00:00Z"), 1, "one-ok"),
    ("stable_only: \"prerelease\": true quoted in a release's notes is not its flag",
     [gh_rel("n1", False, "2026-12-01T00:00:00Z", body='set "prerelease": true in your own config')], 1, "n1"),
]

PZ_INDEX = "https://pkg-zone.com/api/v1/catalog"
PZ_PAGE = ('<html><a href="/download/ps5/ITEM00001/1.13">1.13</a> <a href="/download/ps5/ITEM00001/latest">'
           'latest</a> <a href="/download/ps5/ITEM00001/1.14">1.14</a></html>')
NOVER = "that catalogue lists no version of this download for this console"
# (label, index, pattern, rc, tag, url, size, err)
PZ_CASES = [
    ("pkg-zone: ITEM00001 for the PS5 - latest.ps5 1.14, its size, its download address", PZ_INDEX,
     "/download/ps5/ITEM00001/", 200, "1.14", "https://pkg-zone.com/download/ps5/ITEM00001/1.14", 62849024, ""),
    ("pkg-zone: ITEM00001 for the PS4 - its own build, 1.08, and that build's size", PZ_INDEX,
     "/download/ps4/ITEM00001/", 200, "1.08", "https://pkg-zone.com/download/ps4/ITEM00001/1.08", 27131904, ""),
    ("pkg-zone: LAPY20009 for the PS4 - 2.10", PZ_INDEX, "/download/ps4/LAPY20009/", 200, "2.10",
     "https://pkg-zone.com/download/ps4/LAPY20009/2.10", 63832064, ""),
    ("pkg-zone: LAPY20009 has no PS5 build - no version, said", PZ_INDEX, "/download/ps5/LAPY20009/", -2, "", "", 0,
     NOVER),
    ("pkg-zone: an id the catalogue does not list - said", PZ_INDEX, "/download/ps5/NOPE00001/", -2, "", "", 0,
     "that catalogue does not list this download"),
    ("pkg-zone: no latest for this console - its ACTIVE release, not the highest", PZ_INDEX,
     "/download/ps5/EDGE00001/", 200, "2.1", "https://pkg-zone.com/download/ps5/EDGE00001/2.1", 2100, ""),
    ("pkg-zone: no latest and nothing active - the highest by number (1.10 over 1.9)", PZ_INDEX,
     "/download/ps5/EDGE00002/", 200, "1.10", "https://pkg-zone.com/download/ps5/EDGE00002/1.10", 1100, ""),
    ("pkg-zone: a latest that is the alias \"latest\" is no version", PZ_INDEX, "/download/ps5/EDGE00003/", -2, "",
     "", 0, NOVER),
    ("pkg-zone: \"ps5\" as a value before the ps5 key is not the key", PZ_INDEX, "/download/ps5/EDGE00004/", 200,
     "3.0", "https://pkg-zone.com/download/ps5/EDGE00004/3.0", 3333, ""),
    ("pkg-zone: two rows of one version - the ACTIVE row's size, whichever is listed first", PZ_INDEX,
     "/download/ps5/EDGE00005/", 200, "4.0", "https://pkg-zone.com/download/ps5/EDGE00005/4.0", 4040, ""),
    ("pkg-zone: a brace or a quote inside a string is text, not where the entry ends", PZ_INDEX,
     "/download/ps5/EDGE00006/", 200, "5.0", "https://pkg-zone.com/download/ps5/EDGE00006/5.0", 5050, ""),
    # THE SHAPE IS PKG-ZONE'S TO CHANGE: a key counts at its own object's depth, and nowhere else
    ("pkg-zone: a release's nested object carries a version before its own - its own is the one, and its own size",
     PZ_INDEX, "/download/ps5/EDGE00007/", 200, "1.1", "https://pkg-zone.com/download/ps5/EDGE00007/1.1", 1100, ""),
    ("pkg-zone: ...and so may latest's: latest.ps5.version, not latest.ps5.firmware.version", PZ_INDEX,
     "/download/ps5/EDGE00008/", 200, "1.3", "https://pkg-zone.com/download/ps5/EDGE00008/1.3", 1300, ""),
    ("pkg-zone: an id another entry mentions in a nested list is not that entry's", PZ_INDEX,
     "/download/ps5/EDGE00009/", 200, "1.4", "https://pkg-zone.com/download/ps5/EDGE00009/1.4", 1400, ""),
    ("pkg-zone: two entries of one id - the one with a build for this console, not the first", PZ_INDEX,
     "/download/ps5/EDGE00010/", 200, "1.5", "https://pkg-zone.com/download/ps5/EDGE00010/1.5", 1500, ""),
    ("pkg-zone: ...and the first for the other console", PZ_INDEX,
     "/download/ps4/EDGE00010/", 200, "5.0", "https://pkg-zone.com/download/ps4/EDGE00010/5.0", 5000, ""),
    ("pkg-zone: two entries of one id, the first one's latest an alias - the second's active build is the answer",
     PZ_INDEX, "/download/ps5/EDGE00016/", 200, "1.5", "https://pkg-zone.com/download/ps5/EDGE00016/1.5", 1500, ""),
    ("pkg-zone: a size written 1e9 is not 1 - not stated", PZ_INDEX, "/download/ps5/EDGE00011/", 200, "1.6",
     "https://pkg-zone.com/download/ps5/EDGE00011/1.6", 0, ""),
    ("pkg-zone: ...nor is 62849024.0 held to", PZ_INDEX, "/download/ps5/EDGE00012/", 200, "1.7",
     "https://pkg-zone.com/download/ps5/EDGE00012/1.7", 0, ""),
    ("pkg-zone: ...nor a number no file has", PZ_INDEX, "/download/ps5/EDGE00013/", 200, "1.8",
     "https://pkg-zone.com/download/ps5/EDGE00013/1.8", 0, ""),
    ("pkg-zone: a release's own \"latest\" flag, listed before the latest object, is not it", PZ_INDEX,
     "/download/ps5/EDGE00014/", 200, "1.9", "https://pkg-zone.com/download/ps5/EDGE00014/1.9", 1900, ""),
    ("pkg-zone: the console's name as a VALUE beside the key is not the key", PZ_INDEX,
     "/download/ps5/EDGE00015/", 200, "2.5", "https://pkg-zone.com/download/ps5/EDGE00015/2.5", 2500, ""),
    ("pkg-zone: a pattern that names no console and id is refused", PZ_INDEX, "/details/ITEM00001/", -2, "", "", 0,
     "that download is not one the catalogue can name"),
    ("pkg-zone: ...and so is a console that is neither", PZ_INDEX, "/download/xb1/ITEM00001/", -2, "", "", 0,
     "that download is not one the catalogue can name"),
    ("pkg-zone: a catalogue past 256 KiB is not read", "https://big.example.test/api/v1/catalog",
     "/download/ps5/ITEM00001/", -2, "", "", 0, "larger than this console reads"),
    # THE CAP ITSELF, to the byte: the catalogue at the very END of a body this long (nBYTES.example.test), so
    # a read that stops anywhere before its last byte finds nothing
    ("pkg-zone: a catalogue of 200000 bytes is read (the real one is 150 KB)",
     "https://n200000.example.test/api/v1/catalog", "/download/ps5/ITEM00001/", 200, "1.14",
     "https://n200000.example.test/download/ps5/ITEM00001/1.14", 62849024, ""),
    ("pkg-zone: ...and one of 262143, the last size that is",
     "https://n262143.example.test/api/v1/catalog", "/download/ps5/ITEM00001/", 200, "1.14",
     "https://n262143.example.test/download/ps5/ITEM00001/1.14", 62849024, ""),
    ("pkg-zone: one of 262144 bytes is not",
     "https://n262144.example.test/api/v1/catalog", "/download/ps5/ITEM00001/", -2, "", "", 0,
     "larger than this console reads"),
    ("pkg-zone: the cap is the catalogue's only - a page that big is read as before",
     "https://big.example.test/details/BIG00001", "/download/ps5/BIG00001/", 200, "7.0",
     "https://big.example.test/download/ps5/BIG00001/7.0", 0, ""),
    ("pkg-zone: a details PAGE is read as before - the newest link by number, no size",
     "https://pkg-zone.com/details/ITEM00001", "/download/ps5/ITEM00001/", 200, "1.14",
     "https://pkg-zone.com/download/ps5/ITEM00001/1.14", 0, ""),
]


def c_str(s):
    """A C string literal for any text (split so no line is enormous)."""
    out = []
    for i in range(0, len(s), 200):
        out.append(json.dumps(s[i:i + 200]))
    return "\n  ".join(out) if out else '""'


def load_shared():
    """The shared pkg-zone spec: (its text, its cases, why it cannot be read). A case with a field this gate
    does not know is refused, never skipped - a spec grown past this gate must say so."""
    if not os.path.isfile(PZ_SHARED):
        return None, None, "%s is not there - the shared pkg-zone spec (CONTRACT E7.5) every lane answers" % PZ_SHARED
    text = io.open(PZ_SHARED, encoding="utf-8").read()
    try:
        doc = json.loads(text)
    except ValueError as e:
        return None, None, "%s is not JSON: %s" % (PZ_SHARED, e)
    cases = doc.get("_cases") if isinstance(doc, dict) else None
    if not cases or not isinstance(cases, list):
        return None, None, "%s carries no _cases" % PZ_SHARED
    for c in cases:
        extra = set(c) - SHARED_KEYS if isinstance(c, dict) else {"?"}
        if extra or not c.get("pattern") or "size" not in c:
            return None, None, "%s: case %r has fields this gate does not read (%s)" % (
                PZ_SHARED, c.get("id") if isinstance(c, dict) else c, ", ".join(sorted(extra)) or "pattern/size")
    return text, cases, ""


def w3c_harness(path, ps5_lines, shared_text, shared_cases):
    """release_choose and direct_latest (and what they call) out of `path`, with a stub network."""
    lines = io.open(path, encoding="utf-8", errors="replace").read().split("\n")
    rc_t = defn(lines, "release_choose") or ""
    dl_t = defn(lines, "direct_latest") or ""
    if "int stable)" not in rc_t or "long long *size" not in dl_t:
        return None, ("this file does not carry the 4.0.0 lane (release_choose's `stable`, direct_latest's size) - "
                      "github_lane.h is generated from server.c: regenerate it with tools/ps4_sync_github_lane.py")
    fns = []
    for fn in ("json_str_after_lim", "json_obj_end", "https_fail_words", "json_whole", "https_get_json", "json_own",
               "ver_cmp", "direct_version_newer", "release_choose", "direct_latest"):
        t = defn(lines, fn) or defn(ps5_lines, fn) if fn == "json_str_after_lim" else defn(lines, fn)
        if t is None:
            return None, "%s was not found" % fn
        fns.append(t)
    catalog = io.open(PZ_FIXTURE, encoding="utf-8").read()
    head = r'''#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#define strncasecmp _strnicmp
#define strcasecmp _stricmp
#else
#include <strings.h>
#endif
/* no waits between tries here */
static unsigned test_sleep(unsigned s) { (void)s; return 0; }
#define sleep test_sleep
static void ilog(const char *fmt, ...) { (void)fmt; }
static const char *CATALOG =
  @@CATALOG@@;
static const char *PAGE = @@PAGE@@;
/* the shared spec's catalogue, served at the same address once its cases run */
static const char *SHARED =
  @@SHARED@@;
static const char *g_cat;
static char *g_big;
/* the network: what each address answers - the catalogue, a page, a body past 256 KiB, or (n<BYTES>) the
   catalogue after as many spaces as make the body that long */
static char g_pad[300 * 1024];
static int https_get_text(const char *url, char *out, size_t outsz, long long *got, char *err, size_t errsz) {
    const char *doc = NULL;
    if (err && errsz) err[0] = 0;
    if (!strcmp(url, "https://pkg-zone.com/api/v1/catalog")) doc = g_cat ? g_cat : CATALOG;
    else if (!strcmp(url, "https://pkg-zone.com/details/ITEM00001")) doc = PAGE;
    else if (!strncmp(url, "https://big.example.test/", 25)) doc = g_big;
    else if (!strncmp(url, "https://n", 9)) {
        size_t n = (size_t)strtoul(url + 9, NULL, 10), c = strlen(CATALOG);
        if (n < c || n >= sizeof(g_pad)) return 500;
        memset(g_pad, ' ', n - c);
        memcpy(g_pad + n - c, CATALOG, c + 1);
        doc = g_pad;
    }
    if (!doc) { if (got) *got = 0; return 404; }
    size_t n = strlen(doc), c = n < outsz ? n : outsz - 1;
    memcpy(out, doc, c);
    out[c] = 0;
    if (got) *got = (long long)n;
    return 200;
}
'''.replace("@@CATALOG@@", c_str(catalog)).replace("@@PAGE@@", c_str(PZ_PAGE)).replace(
        "@@SHARED@@", c_str(shared_text))
    main = ["int main(void) {",
            "  /* 300 KiB: past the catalogue's 256 KiB, inside the 320 KiB buffer a page is read into */",
            "  size_t bn = 300 * 1024; g_big = (char *)malloc(bn + 1);",
            "  memset(g_big, ' ', bn); g_big[bn] = 0;",
            '  memcpy(g_big + bn - 40, "<a href=\\"/download/ps5/BIG00001/7.0\\">", 37);',
            "  static char buf[320 * 1024];",
            "  const char *end; const char *r;"]
    for _lbl, doc, stable, _want in STABLE_CASES:
        main.append("  r = release_choose(%s, &end, %d);" % (c_str(json.dumps(doc)), stable))
        main.append('  { char t[120] = {0}; if (r) json_str_after_lim(r, end, "tag_name", t, sizeof(t));'
                    ' printf("S\\t%s\\n", r ? t : "NULL"); }')
    for _lbl, idx, pat, _rc, _tag, _url, _sz, _err in PZ_CASES:
        main.append('  { char tag[64] = {0}, url[320] = {0}, err[200] = {0}; long long sz = -1;')
        main.append('    int rc = direct_latest(%s, %s, tag, sizeof(tag), url, sizeof(url), &sz, buf, sizeof(buf), '
                    'err, sizeof(err));' % (json.dumps(idx), json.dumps(pat)))
        main.append('    printf("P\\t%d\\t%s\\t%s\\t%lld\\t%s\\n", rc, tag, url, sz, err); }')
    main.append("  g_cat = SHARED;")
    for c in shared_cases:
        main.append('  { char tag[64] = {0}, url[320] = {0}, err[200] = {0}; long long sz = -1;')
        main.append('    int rc = direct_latest(%s, %s, tag, sizeof(tag), url, sizeof(url), &sz, buf, sizeof(buf), '
                    'err, sizeof(err));' % (json.dumps(PZ_INDEX), json.dumps(c["pattern"])))
        main.append('    printf("Z\\t%d\\t%s\\t%s\\t%lld\\t%s\\n", rc, tag, url, sz, err); }')
    main.append("  return 0; }")
    return head + "\n\n".join(fns) + "\n" + "\n".join(main) + "\n", ""


def run_c(src):
    tmp = tempfile.mkdtemp(prefix="pms-assets-")
    try:
        cfile = os.path.join(tmp, "t.c")
        io.open(cfile, "w", encoding="utf-8", newline="\n").write(src)
        exe = os.path.join(tmp, "t.exe")
        gcc = shutil.which("gcc")
        if gcc:
            r = subprocess.run([gcc, "-std=c99", "-Wall", "-Werror", "-O1", "-o", exe, cfile],
                               capture_output=True, text=True)
            if r.returncode != 0:
                return None, "gcc: " + (r.stderr or r.stdout)[:1500]
            r = subprocess.run([exe], capture_output=True, text=True, timeout=60)
            return r.stdout, ""
        if shutil.which("wsl"):
            wp = subprocess.run(["wsl", "-e", "wslpath", "-a", cfile], capture_output=True,
                                text=True).stdout.strip()
            r = subprocess.run(["wsl", "-e", "bash", "-lc",
                                "gcc -std=c99 -Wall -Werror -O1 -o /tmp/pms_assets_%d '%s' && "
                                "/tmp/pms_assets_%d; rc=$?; rm -f /tmp/pms_assets_%d; exit $rc"
                                % (os.getpid(), wp, os.getpid(), os.getpid())],
                               capture_output=True, text=True, timeout=180)
            if r.returncode != 0:
                return None, "wsl gcc: " + ((r.stderr or "") + (r.stdout or ""))[:1500]
            return r.stdout, ""
        return "", "skip"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_w3c(label, out, shared_cases):
    """The stable and pkg-zone answers one source gave: (fails, checks)."""
    fails, checks = 0, 0
    rows = out.strip("\n").split("\n") if out else []
    srows = [r.split("\t") for r in rows if r.startswith("S\t")]
    prows = [r.split("\t") for r in rows if r.startswith("P\t")]
    zrows = [r.split("\t") for r in rows if r.startswith("Z\t")]
    if len(srows) != len(STABLE_CASES) or len(prows) != len(PZ_CASES) or len(zrows) != len(shared_cases):
        print("  FAIL %s: %d/%d stable, %d/%d pkg-zone and %d/%d shared-spec answers"
              % (label, len(srows), len(STABLE_CASES), len(prows), len(PZ_CASES), len(zrows), len(shared_cases)))
        return 1, 1
    # The shared spec, exactly: an answer is its version, size and address; a refusal is its sentence
    for c, row in zip(shared_cases, zrows):
        checks += 1
        row = (row + [""] * 6)[:6]
        g_rc, g_tag, g_url, g_sz, g_err = int(row[1]), row[2], row[3], int(row[4] or -9), row[5]
        want_err = c.get("error") or ""
        if want_err:
            good = g_rc < 0 and g_err == want_err and not g_tag and not g_url
        else:
            good = (g_rc == 200 and not g_err and g_tag == c.get("version") and g_url == c.get("url") and
                    g_sz == int(c.get("size") or 0))
        if not good:
            fails += 1
            print("  FAIL %s: shared spec %s (%s)\n       want version=%r url=%r size=%r error=%r\n       got  rc=%d "
                  "version=%r url=%r size=%d error=%r" % (label, c.get("id"), c.get("pins", ""), c.get("version"),
                                                         c.get("url"), c.get("size"), want_err, g_rc, g_tag, g_url,
                                                         g_sz, g_err))
    for (lbl, _doc, _st, want), row in zip(STABLE_CASES, srows):
        checks += 1
        got = row[1] if len(row) > 1 else "?"
        if got != (want if want is not None else "NULL"):
            fails += 1
            print("  FAIL %s: %s\n       want %s, got %s" % (label, lbl, want, got))
    for (lbl, _idx, _pat, rc, tag, url, sz, err), row in zip(PZ_CASES, prows):
        checks += 1
        row = (row + [""] * 6)[:6]
        g_rc, g_tag, g_url, g_sz, g_err = int(row[1]), row[2], row[3], int(row[4] or -9), row[5]
        good = (g_rc == rc and g_tag == tag and g_url == url and g_sz == sz and
                (err in g_err if err else not g_err))
        if not good:
            fails += 1
            print("  FAIL %s: %s\n       want rc=%d tag=%r url=%r size=%d err~%r\n       got  rc=%d tag=%r url=%r "
                  "size=%d err=%r" % (label, lbl, rc, tag, url, sz, err, g_rc, g_tag, g_url, g_sz, g_err))
    return fails, checks


def jsfn(src, name):
    """One function of the page, by its braces; "" when it is not there."""
    at = src.find("function %s(" % name)
    depth = 0
    for k in range(src.index("{", at), len(src)) if at >= 0 else ():
        if src[k] == "{":
            depth += 1
        elif src[k] == "}":
            depth -= 1
            if depth == 0:
                return src[at:k + 1]
    return ""


SWEEP_JS = r"""
/* the page's own sweep over a console that has everything, with no source answering */
var PHB = { items: [], platform: "", base: "", console: "c", checkGen: 1 }, ASKED = [];
function phbUpstream(key) { ASKED.push(key); return Promise.resolve({ ok: false, error: "no answer" }); }
function phbPickAsset() { return null; }
function phbRowsFor() { return []; }
function phbUpsPaint() {}
var setTimeout = function (f) { Promise.resolve().then(f); };       /* its 80 ms between questions */
var OUT = {};
function one(list) {
  if (!list.length) { console.log(JSON.stringify(OUT)); return; }
  PHB.platform = list[0]; PHB.items = ITEMS; ASKED = [];
  return phbConsoleSweep(false).then(function () { OUT[list[0]] = ASKED; return one(list.slice(1)); });
}
one(["PS5", "PS4"]).catch(function (e) { console.error(e && e.stack || e); process.exit(1); });
"""


def page_sources(items):
    """{platform: the keys the page asks a console that has every one of `items`}; (None, why) without an answer."""
    page = io.open(PAGE, encoding="utf-8").read()
    fns = [jsfn(page, n) for n in ("phbSourceKey", "phbHasUpstream", "phbUpstreamFor", "phbConsoleSweep")]
    if not all(fns):
        return None, "phbConsoleSweep, or a function it calls, is not in %s" % PAGE
    here = [dict(it, installed=True) for it in items]
    fd, name = tempfile.mkstemp(prefix="pms-sources-", suffix=".js")
    os.close(fd)
    try:
        io.open(name, "w", encoding="utf-8", newline="\n").write(
            "var ITEMS = %s;\n" % json.dumps(here) + "\n".join(fns) + SWEEP_JS)
        r = subprocess.run(["node", name], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    finally:
        os.unlink(name)
    if r.returncode != 0 or not r.stdout.strip():
        return None, "the page's sweep did not run: %s" % ((r.stderr or r.stdout)[-600:] or "it never finished")
    return json.loads(r.stdout), ""


def check_slots():
    """UP_MAX of each console's file against the sources the page asks that console about: (fails, checks)."""
    if not shutil.which("node"):
        print("  SKIP: no node here - the page's sources were not counted against UP_MAX")
        return 0, 0
    items = json.load(io.open(CATALOG, encoding="utf-8"))["items"]
    asked, why = page_sources(items)
    if asked is None:
        print("  FAIL: %s" % why)
        return 1, 1
    fails, checks = 0, 0
    for (label, path), plat in zip(SOURCES, ("PS5", "PS4")):
        keys = set(asked.get(plat) or [])
        # what the sweep named, held against the catalogue: every project of this console is in it, or the count
        # below says nothing - except an entry whose project another one took over (a source_only that names that entry:
        # ps5-mvfg, whose repository publishes FGNG), which phbConsoleSweep asks nothing, as the PC's lane does not
        repos = {it["repo"] for it in items if str(it.get("platform") or "").upper() == plat and it.get("repo") and
                 not it.get("local_only") and not (isinstance(it.get("source_only"), str) and it.get("source_only"))}
        lost = repos - {k[7:] if k.startswith("stable:") else k for k in keys}
        checks += 1
        if not repos or lost:
            fails += 1
            print("  FAIL %s: the page was asked what it asks a console, and it named %d sources - %d projects of the "
                  "catalogue are missing from them" % (label, len(keys), len(lost)))
            continue
        m = re.search(r"^#define UP_MAX\s+(\d+)\s*$", io.open(path, encoding="utf-8", errors="replace").read(), flags=re.M)
        slots = int(m.group(1)) if m else 0
        checks += 1
        if len(keys) > slots:
            fails += 1
            print("  FAIL %s: a slot for every source the page asks this console about - %d sources, %d slots (UP_MAX): "
                  "the answers push each other out, and GitHub is asked again at every look" % (label, len(keys), slots))
        else:
            print("  %s: %d sources on the page, %d slots" % (label, len(keys), slots))
    return fails, checks


def main():
    print("test_release_assets_c")
    fails, checks = 0, 0
    ps5_lines = io.open(SOURCES[0][1], encoding="utf-8", errors="replace").read().split("\n")
    shared_text, shared_cases, shared_why = load_shared()
    if shared_text is None:
        print("  FAIL: %s" % shared_why)
        return 1
    for label, path in SOURCES:
        src, why = c_harness(path)
        if src is None:
            print("  FAIL: %s - %s" % (label, why))
            return 1
        out, err = run_c(src)
        if err == "skip":
            print("SKIP: no C compiler here (host gcc or WSL) - release_assets was not run")
            return 0
        if out is None:
            print("  FAIL: %s does not compile on its own: %s" % (label, err))
            return 1
        rows = out.strip("\n").split("\n")
        for (lbl, rels, _mx, want, want_tr), row in zip(CASES, rows):
            checks += 1
            parts = row.split("\t")
            n, tr = (int(x) for x in parts[0].split())
            got = [p.split("|") for p in parts[1:]]
            names = [g[0] for g in got]
            ok = (names == want and tr == want_tr and n == len(want))
            # Every kept file carries its own API url, size and digest - not the uploader's url.
            src_assets = {a["name"]: a for a in rels[0]["assets"]}
            for g in got:
                a = src_assets.get(g[0])
                if not a or g[1] != a["url"] or int(g[2]) != a["size"] or g[3] != HEX:
                    ok = False
            if not ok:
                fails += 1
                print("  FAIL %s: %s\n       want %s truncated=%d\n       got  %s truncated=%d"
                      % (label, lbl, want, want_tr, names, tr))
        if len(rows) != len(CASES):
            fails += 1
            print("  FAIL %s: %d answers for %d cases" % (label, len(rows), len(CASES)))
        print("  %s: %d case(s)" % (label, len(CASES)))
        # 4.0.0: stable_only and pkg-zone, on the same lane
        src3, why3 = w3c_harness(path, ps5_lines, shared_text, shared_cases)
        checks += 1
        if src3 is None:
            fails += 1
            print("  FAIL %s: %s" % (label, why3))
            continue
        out3, err3 = run_c(src3)
        if out3 is None:
            fails += 1
            print("  FAIL %s: the stable / pkg-zone lane does not compile on its own: %s" % (label, err3))
            continue
        f3, c3 = check_w3c(label, out3, shared_cases)
        fails += f3
        checks += c3
        print("  %s: %d stable_only, %d pkg-zone and %d shared-spec case(s)"
              % (label, len(STABLE_CASES), len(PZ_CASES), len(shared_cases)))
    f4, c4 = check_slots()
    fails += f4
    checks += c4
    if fails:
        print("test_release_assets_c: FAIL (%d of %d)" % (fails, checks))
        return 1
    print("test_release_assets_c: OK (%d checks)" % checks)
    return 0


if __name__ == "__main__":
    sys.exit(main())
