#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: a release's LINKED files are read the same way by the console, the page and the PC.

WHY THIS EXISTS. PS5-ECAM (formerly PS5CEMU-HAR) stopped attaching its zip at 4.0.0: the release
carries a SHA256SUMS.txt and the notes link the zip on the project's `releases` branch, with its
sha256 printed beside the link. Read only from the attachments, the owner's panel said "open its
page" where he expected an update. Three readers now take those links:

  * release_linked()  in ps5-app/onconsole/server.c (and, generated, the PS4's github_lane.h) -
                      LIFTED OUT BY TEXT and compiled here, then run against release JSON shaped
                      the way api.github.com sends it;
  * phbLinkedIn()     in web/index.html, for the page's own read of api.github.com - run in node;
  * linked_assets()   in companion/payloads.py.

All three must find the same files with the same checksums. The console and the page rewrite the
link to raw.githubusercontent.com (the host github.com/<repo>/raw/ redirects to, and one a
console's TLS can read); the PC keeps github.com, which it can follow, LFS included.

Uses the host gcc, or WSL's; skips (exit 0, and says so) when neither is there.

    python tools/test_release_linked.py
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
sys.path.insert(0, os.path.join(ROOT, "companion"))
SRC = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
UI = os.path.join(ROOT, "web", "index.html")

from ps4_sync_cheat_core import defn, region                   # noqa: E402

_fails = []
_checks = [0]


def ok(cond, what, why=""):
    _checks[0] += 1
    if not cond:
        _fails.append(what)
        print("  FAIL: %s%s" % (what, (" - " + why) if why else ""))


HEX = "5e" * 32
NOTES = ("## Download\r\n**[PS5-ECAM-v5.0.0.zip](https://github.com/premohq/PS5-ECAM/raw/releases/"
         "PS5-ECAM-v5.0.0.zip)** (81.5 MB)\r\nSHA-256: `" + HEX + "`\r\n"
         "See [the guide](https://github.com/PremoHQ/PS5-ECAM/blob/PS5-ECAM/docs/GUIDE.md#setup), "
         "[a fork](https://github.com/someone/PS5-ECAM/raw/releases/PS5-ECAM-v5.0.0.zip), and "
         "[space](https://raw.githubusercontent.com/premohq/PS5-ECAM/main/My%20File.txt).")
REPO = "premohq/PS5-ECAM"
# (label, release list as api.github.com sends it, expected [(name, url, digest)])
CASES = [
    ("the release's own linked zip, its guide and a %-encoded name",
     [{"tag_name": "v5.0.0", "draft": False, "body": NOTES,
       "assets": [{"name": "SHA256SUMS.txt", "size": 86, "url": "u",
                   "browser_download_url": "b"}]}],
     [("PS5-ECAM-v5.0.0.zip",
       "https://raw.githubusercontent.com/premohq/PS5-ECAM/releases/PS5-ECAM-v5.0.0.zip", HEX),
      ("GUIDE.md", "https://raw.githubusercontent.com/PremoHQ/PS5-ECAM/PS5-ECAM/docs/GUIDE.md", ""),
      ("My File.txt", "https://raw.githubusercontent.com/premohq/PS5-ECAM/main/My%20File.txt", "")]),
    ("a release with no notes", [{"tag_name": "v1", "draft": False, "body": None, "assets": []}], []),
    ("a link into somebody else's project only",
     [{"tag_name": "v1", "draft": False, "assets": [],
       "body": "[x](https://github.com/someone/PS5-ECAM/raw/main/x.zip)"}], []),
]


def c_harness():
    lines = io.open(SRC, encoding="utf-8", errors="replace").read().split("\n")
    asset_t = region(lines, "/* One file attached to a release", "#define UP_ASSETS")
    fn = defn(lines, "release_linked")
    if not asset_t or not fn:
        return None, "release_linked or up_asset_t was not found in server.c"
    cases = []
    for _lbl, rels, _want in CASES:
        # the first release is the chosen one; `end` is the end of its object, as release_choose
        # hands it over - so the test also proves nothing past that object is read
        doc = json.dumps(rels)
        first = json.dumps(rels[0])
        cases.append((doc, len("[") + len(first)))
    body = ["#define _GNU_SOURCE", "#include <stdio.h>", "#include <stdlib.h>",
            "#include <string.h>", "#ifdef _WIN32", "#define strncasecmp _strnicmp", "#endif",
            "#include <strings.h>", asset_t, fn,
            "int main(void){", "  up_asset_t a[4]; int n;"]
    for i, (doc, endoff) in enumerate(cases):
        lit = json.dumps(doc)
        body.append("  { const char *d = %s; n = release_linked(d, d + %d, \"%s\", a, 4);"
                    % (lit, endoff, REPO))
        body.append('    printf("%d", n); for (int i = 0; i < n; i++) '
                    'printf("\\t%s|%s|%s", a[i].name, a[i].url, a[i].digest); printf("\\n"); }')
    body.append("  return 0; }")
    return "\n".join(body), ""


def run_c(src):
    tmp = tempfile.mkdtemp(prefix="pms-linked-")
    try:
        cfile = os.path.join(tmp, "t.c")
        io.open(cfile, "w", encoding="utf-8", newline="\n").write(src)
        exe = os.path.join(tmp, "t.exe")
        gcc = shutil.which("gcc")
        if gcc:
            r = subprocess.run([gcc, "-std=c99", "-Wall", "-Werror", "-O1", "-o", exe, cfile],
                               capture_output=True, text=True)
            if r.returncode != 0:
                return None, "gcc: " + (r.stderr or r.stdout)[:800]
            r = subprocess.run([exe], capture_output=True, text=True, timeout=30)
            return r.stdout, ""
        if shutil.which("wsl"):
            wp = subprocess.run(["wsl", "-e", "wslpath", "-a", cfile], capture_output=True,
                                text=True).stdout.strip()
            r = subprocess.run(["wsl", "-e", "bash", "-lc",
                                "gcc -std=c99 -Wall -Werror -O1 -o /tmp/pms_linked '%s' && "
                                "/tmp/pms_linked" % wp], capture_output=True, text=True,
                               timeout=120)
            if r.returncode != 0:
                return None, "wsl gcc: " + (r.stderr or r.stdout)[:800]
            return r.stdout, ""
        return "", "skip"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def run_page():
    ui = io.open(UI, encoding="utf-8").read()
    at = ui.index("function phbLinkedIn(")
    d, j = 0, ui.index("{", at)
    for k in range(j, len(ui)):
        if ui[k] == "{":
            d += 1
        elif ui[k] == "}":
            d -= 1
            if d == 0:
                fn = ui[at:k + 1]
                break
    js = (fn + "\nvar C=" + json.dumps([str(c[1][0].get("body") or "") for c in CASES]) + ";\n"
          "console.log(JSON.stringify(C.map(function(b){ return phbLinkedIn(b, "
          + json.dumps(REPO) + ").map(function(a){ return [a.name, a.url, a.digest]; }); })));\n")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(f.name)
    if r.returncode != 0:
        return None, r.stderr[:400]
    return json.loads(r.stdout), ""


def main():
    print("test_release_linked")
    src, why = c_harness()
    ok(src is not None, "the console's reader can be lifted out of server.c", why)
    if src:
        out, why = run_c(src)
        if why == "skip":
            print("  (no gcc on this machine or in WSL - the console's half is not run)")
        else:
            ok(out is not None, "the console's reader compiles clean, warnings as errors", why)
            for (lbl, _r, want), line in zip(CASES, (out or "").splitlines()):
                parts = line.split("\t")
                got = [tuple(p.split("|")) for p in parts[1:]]
                ok(int(parts[0]) == len(want) and got == [tuple(w) for w in want],
                   "console: " + lbl, "got %r" % (got,))
    got, why = run_page()
    ok(got is not None, "the page's reader runs clean", why)
    for (lbl, _r, want), g in zip(CASES, got or []):
        ok([tuple(x) for x in g] == [tuple(w) for w in want], "page: " + lbl, "got %r" % (g,))
    import payloads as P                                        # noqa: E402
    for lbl, rels, want in CASES:
        pc = P.linked_assets(rels[0].get("body") or "", REPO)
        ok([(a["name"], a["digest"].replace("sha256:", "")) for a in pc]
           == [(w[0], w[2]) for w in want],
           "PC: " + lbl, "got %r" % ([(a["name"], a["digest"]) for a in pc],))
    # the console REPORTS them, on both consoles, and the page picks one only as a fallback
    s5 = io.open(SRC, encoding="utf-8").read()
    s4 = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"),
                 encoding="utf-8").read()
    for name, s in (("PS5", s5), ("PS4", s4)):
        ok('"],\\"linked\\":["' in s and "snap.l[i]" in s,
           "the %s reports a release's linked files" % name)
    # REWRITTEN 4.0.0: the reader asks with `ghrepo` now - the upstream key without its "stable:" prefix
    # (stable_only, CONTRACT E7.4/E7.5), so a linked file is still looked for under the project's own name.
    ok("r.nl = release_linked(rel, end, ghrepo, r.l, 4);" in s5,
       "...read by the worker that reads the release")
    # THE PAGE'S PICKER, RUN: an attachment wins, a linked file is the fallback, never the reverse.
    ui = io.open(UI, encoding="utf-8").read()
    at = ui.index("function phbPickAsset(")
    d, j, pk = 0, ui.index("{", at), ""
    for k in range(j, len(ui)):
        if ui[k] == "{":
            d += 1
        elif ui[k] == "}":
            d -= 1
            if d == 0:
                pk = ui[at:k + 1]
                break
    item = {"kind": "homebrew", "platform": "PS5", "ext": ".zip", "asset": "PS5-ECAM"}
    lk = [{"name": "PS5-ECAM-v5.0.0.zip", "url": "linked", "size": 0, "linked": True}]
    rels = [{"assets": [{"name": "SHA256SUMS.txt", "url": "sums"}], "linked": lk},
            {"assets": [{"name": "PS5-ECAM-v5.0.0.zip", "url": "attached"}], "linked": lk},
            {"assets": [{"name": "SHA256SUMS.txt", "url": "sums"}]}]
    js = (pk + "\nvar R=" + json.dumps(rels) + ", I=" + json.dumps(item) + ";\n"
          "console.log(JSON.stringify(R.map(function(r){ var a=phbPickAsset(r,I);"
          " return a?a.url:null; })));\n")
    f = tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    f.write(js)
    f.close()
    try:
        r = subprocess.run(["node", f.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(f.name)
    ok(r.returncode == 0, "the page's picker runs clean", r.stderr[:300])
    if r.returncode == 0:
        ok(json.loads(r.stdout) == ["linked", "attached", None],
           "the page takes a linked file only when nothing attached fits", r.stdout.strip())
    print("test_release_linked: %s (%d checks)" % ("FAIL" if _fails else "OK", _checks[0]))
    return 1 if _fails else 0


if __name__ == "__main__":
    sys.exit(main())
