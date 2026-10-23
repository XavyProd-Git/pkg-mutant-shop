#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: a console keeps the files a release could actually be updated from, and says when it
could not keep them all.

WHY THIS EXISTS. Both consoles hold UP_ASSETS (12) files per release - the PS4 keeps forty of those
records in its tightest memory - and used to fill them in the order api.github.com lists them. A
busy release lost its build to its own checksums and toolchain tarballs: PSFlycast v1.3.0 has
twelve assets with the zip tenth, and v1.1.0 had eighteen with the zip sixteenth, which the console
reported as "nothing to take" while the update sat on the project's page.

release_assets() in ps5-app/onconsole/server.c (and, generated, the PS4's github_lane.h) now keeps
only names ending .elf .pkg .zip .dat .bin - every extension a catalogue entry picks - and never a
source archive, and sets `truncated` when there were more such files than slots. This lifts it OUT
OF BOTH FILES BY TEXT, compiles it, and runs it on release JSON shaped the way api.github.com sends
it (an asset's own "url" before its uploader's, digest as "sha256:...", the browser url last).

Uses the host gcc, or WSL's; skips (exit 0, and says so) when neither is there.

    python tools/test_release_assets_c.py
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
SOURCES = (
    ("PS5 server.c", os.path.join(ROOT, "ps5-app", "onconsole", "server.c")),
    ("PS4 github_lane.h", os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h")),
)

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
                                "gcc -std=c99 -Wall -Werror -O1 -o /tmp/pms_assets '%s' && "
                                "/tmp/pms_assets; rc=$?; rm -f /tmp/pms_assets; exit $rc" % wp],
                               capture_output=True, text=True, timeout=180)
            if r.returncode != 0:
                return None, "wsl gcc: " + ((r.stderr or "") + (r.stdout or ""))[:1500]
            return r.stdout, ""
        return "", "skip"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    print("test_release_assets_c")
    fails, checks = 0, 0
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
    if fails:
        print("test_release_assets_c: FAIL (%d of %d)" % (fails, checks))
        return 1
    print("test_release_assets_c: OK (%d checks)" % checks)
    return 0


if __name__ == "__main__":
    sys.exit(main())
