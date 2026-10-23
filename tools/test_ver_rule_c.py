#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: the consoles compare release versions by the SAME rule as the page and the companion.

WHY THIS EXISTS. Three lanes answer "is there an update?" - the page (phbNewer/phbVerSame), the
companion (payloads.version_tuple/newer_than) and both consoles (ver_cmp in
ps5-app/onconsole/server.c, copied into the PS4's github_lane.h). They used to read every digit run
as one more number, so "v0.9.0-beta2" was 0.9.0.2 and outranked the final v0.9.0, and two
different digit-less tags ("alpha" and "beta") read as the same release. The 3.99.4 rule:

  * a trailing "-<7..40 hex>" build hash is dropped when it contains a hex letter;
  * a pre-release word (alpha beta rc pre preview dev test) counts only straight after a digit,
    optionally after - . _ ;
  * core numbers first (zero-padded), then a final beats its pre-release, then pre-release tails;
  * a side with no digits: the same when the strings match (case and a leading v aside), else
    "cannot tell" - which the C function returns as -2.

HOW. ver_cmp is LIFTED OUT OF BOTH FILES BY TEXT and compiled here, then run over the 39 live
(have, tag) pairs the contract names - expected answers taken from the reference implementation
(scratchpad vercmp.js, "PROPOSED" column) - plus the contract's extra pairs, each in both
directions. The callers that pick a newest version (direct_version_newer, tags_newest) and the
companion ranking (pc_ver_cmp, where a blank must still lose) are run too.

Uses the host gcc, or WSL's; skips (exit 0, and says so) when neither is there.

    python tools/test_ver_rule_c.py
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

from ps4_sync_cheat_core import defn                           # noqa: E402

# (a, b, ver_cmp(a, b)) - None is "cannot tell". The first 39 are the live (tag, have) pairs of
# 2026-10-22, asked the way the panel asks them: is the TAG newer than what the console HAS?
LIVE = [
    ["v04.17", "04.16", 1], ["v4.0", "v3.0", 1], ["v1.0.0", "v0.6.0", 1], ["v1.4.0", "v1.3.2", 1],
    ["1.7beta7", "1.7beta6-fix2", 1], ["1.7beta7", "1.7-beta5fix1", 1], ["v0.9.0", "v0.9.0-beta2", 1],
    ["1.08", "01.08", 0], ["1.14", "1.14", 0], ["v1.11", "v1.11", 0], ["0.4", "0.4", 0],
    ["v0.6.3", "v0.6.3", 0], ["v3.99.3", "3.99.3", 0], ["v1.005.000", "v1.005.000", 0],
    ["v1.005.000", "v1.003.000", 1], ["2.07", "02.08", -1], ["v0.6.1", "v0.6.1", 0],
    ["v0.6.1", "v0.5.1", 1], ["v5.0.1", "v5.0.0", 1], ["vk-285-177", "vk-285-171", 1],
    ["vk-285-177", "vk-285-177", 0], ["rarch-v1.22.2-15", "rarch-v1.22.2-15", 0],
    ["v4.0.0-beta-4", "v2.0.0-beta-2", 1], ["v4.0.0-beta-4", "v4.0.0-beta-4", 0],
    ["v0.39", "v0.39", 0], ["v0.39", "00.39", 0], ["Alpha-2.1", "Alpha-2.1", 0],
    ["v1.0.3-185cdf8", "v1.0.2-254c85f", 1], ["v1.0.3-185cdf8", "v1.0.3-185cdf8", 0],
    ["v1.4.0", "v0.9.8", 1], ["alpha", "alpha", 0], ["01.00", "01.00", 0], ["v01.41", "01.39", 1],
    ["v1.3.0", "01.002.064", 1], ["1.16-ng-stable", "1.16-ng-stable", 0],
    ["v1.0.0-fb17d16", "v1.0.0-dev-fb17d16", 1], ["v0.4.17-beta", "v0.4.16-beta", 1],
    ["v0.4.17", "v0.4.17-beta", 1], ["1.7-beta5fix1", "1.7beta5", 1],
]
# The contract's own extra pairs.
EXTRA = [
    ["1.7beta6-fix2", "1.7beta7", -1], ["1.7-beta5fix1", "1.7beta6", -1],
    ["v0.9.0-beta2", "v0.9.0", -1], ["alpha", "alpha", 0], ["alpha", "beta", None],
    ["02.08", "2.07", 1], ["Alpha-2.1", "Alpha-2.1", 0],
    ["v1.0.0-dev-fb17d16", "v1.0.0-fb17d16", -1],
]
# Edges this implementation has to get right on its own: a blank, case, a hash with no letter
# (kept as a number), and the marker words' boundaries. Every answer here was checked against the
# reference implementation. (Not a 30-digit number: the C compares digit strings exactly, while the
# page's parseInt rounds past 2^53 - a difference no real tag reaches.)
EDGES = [
    ["", "", None], ["", "1.0", None], ["V1.2", "v1.2", 0], ["ALPHA", "alpha", 0],
    ["vk-285-1710000", "vk-285-1709999", 1], ["1.0-RC1", "1.0-rc2", -1], ["1.0rc1", "1.0", -1],
    ["1.0-preview3", "1.0-pre2", 1], ["2.0", "1.0-test9", 1], ["v2", "v2.0.0", 0],
]

assert len(LIVE) == 39, "the contract names exactly 39 live pairs"


def c_value(v):
    return "-2" if v is None else str(v)


def lift(path):
    lines = io.open(path, encoding="utf-8", errors="replace").read().split("\n")
    want = ["ver_cmp", "direct_version_newer", "json_obj_end", "tag_number_part", "tags_newest"]
    if path.endswith("server.c"):
        want.append("pc_ver_cmp")
    got = []
    for fn in want:
        t = defn(lines, fn)
        if t is None:
            return None, "%s was not found" % fn
        got.append(t)
    return got, ""


def build_program(funcs, with_pc):
    rows = []
    for a, b, r in LIVE + EXTRA + EDGES:
        rows.append("  {%s, %s, %s}," % (json.dumps(a), json.dumps(b), c_value(r)))
    tags = json.dumps(json.dumps([{"name": n} for n in
                                  ["v1.0-beta2", "alpha", "v1.0", "stable-v02.07", "v01.19"]]))
    tags_nodigit = json.dumps(json.dumps([{"name": "alpha"}, {"name": "beta"}]))
    body = [
        "#define _GNU_SOURCE",
        "#include <stdio.h>", "#include <stdlib.h>", "#include <string.h>",
        "#ifdef _WIN32",
        "#define strncasecmp _strnicmp",
        "#define strcasecmp _stricmp",
        "#else",
        "#include <strings.h>",
        "#endif",
        # tags_newest reads one key out of each tag object; this is all of json_str_after_lim it
        # needs, and the real one lives with the cheat engine, not with the lane.
        "static const char *json_str_after_lim(const char *p, const char *end, const char *key,",
        "                                      char *out, size_t outsz) {",
        "    char pat[64]; snprintf(pat, sizeof(pat), \"\\\"%s\\\"\", key);",
        "    const char *k = strstr(p, pat); if (outsz) out[0] = 0;",
        "    if (!k || (end && k >= end)) return NULL;",
        "    k = strchr(k + strlen(pat), '\"'); if (!k) return NULL; k++;",
        "    size_t n = 0; while (k[n] && k[n] != '\"' && n + 1 < outsz) { out[n] = k[n]; n++; }",
        "    out[n] = 0; return k + n; }",
    ] + funcs + [
        "static const struct { const char *a, *b; int r; } T[] = {",
    ] + rows + [
        "  {0, 0, 0}",
        "};",
        "static int flip(int r) { return r == -2 ? -2 : -r; }",
        "int main(void) {",
        "  int bad = 0, n = 0;",
        "  for (int i = 0; T[i].a; i++) {",
        "    int r = ver_cmp(T[i].a, T[i].b), q = ver_cmp(T[i].b, T[i].a);",
        "    n += 2;",
        "    if (r != T[i].r) { bad++; printf(\"FAIL ver_cmp(%s, %s) = %d, want %d\\n\","
        " T[i].a, T[i].b, r, T[i].r); }",
        "    if (q != flip(T[i].r)) { bad++; printf(\"FAIL ver_cmp(%s, %s) = %d, want %d"
        " (reversed)\\n\", T[i].b, T[i].a, q, flip(T[i].r)); }",
        "  }",
        "  /* the callers that pick a newest */",
        "  n++; if (!direct_version_newer(\"2.1.6\", \"\")) { bad++; puts(\"FAIL anything beats"
        " nothing\"); }",
        "  n++; if (direct_version_newer(\"1.0-beta2\", \"1.0\")) { bad++; puts(\"FAIL a beta does"
        " not replace its final\"); }",
        "  n++; if (!direct_version_newer(\"1.0\", \"1.0-beta2\")) { bad++; puts(\"FAIL a final"
        " replaces its beta\"); }",
        "  n++; if (direct_version_newer(\"beta\", \"alpha\")) { bad++; puts(\"FAIL cannot-tell"
        " never replaces\"); }",
        "  { char best[120]; tags_newest(%s, best, sizeof(best)); n++;" % tags,
        "    if (strcmp(best, \"stable-v02.07\")) { bad++; printf(\"FAIL tags_newest = %s\\n\","
        " best); } }",
        "  { char best[120]; tags_newest(%s, best, sizeof(best)); n++;" % tags_nodigit,
        "    if (strcmp(best, \"alpha\")) { bad++; printf(\"FAIL digit-less tags keep GitHub's"
        " order: %s\\n\", best); } }",
    ]
    if with_pc:
        body += [
            "  /* the companions' own versions: a blank still loses, cannot-tell is a tie */",
            "  n++; if (pc_ver_cmp(\"\", \"3.99.4\") != -1 || pc_ver_cmp(\"3.99.4\", \"\") != 1)"
            " { bad++; puts(\"FAIL a blank companion version loses\"); }",
            "  n++; if (pc_ver_cmp(\"3.99.4\", \"3.99.3\") != 1 || pc_ver_cmp(\"\", \"\") != 0)"
            " { bad++; puts(\"FAIL companion ranking\"); }",
        ]
    body += [
        "  printf(\"%d check(s), %d failure(s)\\n\", n, bad);",
        "  return bad ? 1 : 0;",
        "}",
    ]
    return "\n".join(body) + "\n"


def run_c(src):
    tmp = tempfile.mkdtemp(prefix="pms-verrule-")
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
            return (r.stdout or "") + (r.stderr or ""), ""
        if shutil.which("wsl"):
            wp = subprocess.run(["wsl", "-e", "wslpath", "-a", cfile], capture_output=True,
                                text=True).stdout.strip()
            r = subprocess.run(["wsl", "-e", "bash", "-lc",
                                "gcc -std=c99 -Wall -Werror -O1 -o /tmp/pms_verrule '%s' && "
                                "/tmp/pms_verrule; rc=$?; rm -f /tmp/pms_verrule; exit $rc" % wp],
                               capture_output=True, text=True, timeout=180)
            out = (r.stdout or "") + (r.stderr or "")
            if "error" in out and "check(s)" not in out:
                return None, "wsl gcc: " + out[:1500]
            return out, ""
        return "", "skip"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    print("test_ver_rule_c")
    failed = 0
    for label, path in SOURCES:
        if not os.path.exists(path):
            print("  FAIL: %s is missing" % path)
            return 1
        funcs, why = lift(path)
        if funcs is None:
            print("  FAIL: %s - %s" % (label, why))
            return 1
        out, err = run_c(build_program(funcs, path.endswith("server.c")))
        if err == "skip":
            print("SKIP: no C compiler here (host gcc or WSL) - the rule was not run")
            return 0
        if out is None:
            print("  FAIL: %s does not compile on its own: %s" % (label, err))
            return 1
        last = out.strip().splitlines()[-1] if out.strip() else ""
        for line in out.strip().splitlines():
            if line.startswith("FAIL"):
                print("  %s: %s" % (label, line))
        if "0 failure(s)" not in last:
            failed += 1
        print("  %s: %s" % (label, last))
    if failed:
        print("test_ver_rule_c: FAIL")
        return 1
    print("test_ver_rule_c: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
