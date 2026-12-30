#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gate: the release notes and GitHub panel (4.0.4, CONTRACT B3-B8) - the file it reads, the code that draws it, and the
header it opens from.

    python tools/test_release_notes.py             the checks (with the headless Chrome audit when Chrome or Edge is here)
    python tools/test_release_notes.py --no-audit  ...without the audit
    python tools/test_release_notes.py --perturb   ...and the audit's own perturbations, each run again (about two minutes)

WHAT HOLDS
  G  tools/gen_release_notes.py: --check is green; the file is {repo, profile, versions:[{v, date, md}]}, the repo the one
     curated.json gives our own project, the profile its account (XavyProd-Git, the one public identity); the current
     VERSION's note first and always, at most four older ones, newest first, none naming what tools/message_report.py
     bans (the current one included); every note cut at its "## Download" heading (and not at "### Downloading"); dates
     from CHANGELOG.md; small. And the generator's rules themselves, on made-up trees: the current note first, and one
     that names a banned word above its Download heading fails the generator, naming the word and the note, with nothing
     written (a name its download table says is cut away with the table); an older one that does is left out, a note
     for a later version is never this build's, four older at most.
  Q  tools/gen_github_qr.py: --check is green; the SVG is the QR code of https://github.com/<repo>/releases - its path
     read back module by module is segno's matrix for that address.
  R  the page's Markdown (notesMd, run in node): everything escaped - "<name>" in 3.94.0's notes stays text - headings,
     paragraphs, "- " lists nested by indent, **bold**, `code` (nothing inside it read), https links (a new window), any
     other link and every link on a TV as its words; only the tags it makes; every note in docs/release-notes drawn.
  N  what GitHub has that is newer (notesNewer, notesGh): releases only, newer than this build by phbNewer, newest
     first; a build GitHub has not got yet sees nothing newer; one read per six hours per device, for this project; no
     read while GitHub refuses this address (PHB.ghLimited), and a 403 or 429 sets it; eight seconds at most, said
     nothing when it fails.
  P  the one slug: PMS_REPO is curated.json's, the page writes it once, phbSelfCheck reads it.
  W  the wiring a node run cannot see: #openNotes right before #openHub, placed on a phone and hidden in the app bar with
     a row in the ... menu; #rescanTop and #restQuick gone from the markup, the CSS and the script; the panel before
     Settings, a page of the stack (closeTopPanel, pushPanel, _focusBack); its CSS in its own <style id="notesCss"> just
     before </head> - no flex gap, no blur, no animation, a :focus beside every :hover; the notes read relative to the
     page, never through an API base.
  A  headless Chrome, the page served from 127.0.0.1 (a free port, never 8710) with every /api answered in the page:
     PS5 and PS4 at 1280x720 and 1920x1080 - the QR and the address in large type, the versions, the pane being read
     takes the focus and the D-pad (ArrowDown/ArrowUp) scrolls it, the left pane never scrolls, Escape and Circle
     (history.back) close it and the focus goes back to the header's button; a PC with a newer release on GitHub and
     one GitHub refuses; a page whose server has no notes file; a phone from the ... menu; Arabic; and each TV again with
     four newer releases on GitHub - the newest of them listed, and the left pane still fits.

Every check here has a perturbation, each with the check it turned red (the # PERTURBED lines); those of the node and
generator parts run on every pass, the audit's with --perturb.
"""
# PERTURBED: gen_release_notes without the banned filter -> "G: an older note that names a banned word is left out"
# PERTURBED: gen_release_notes without the four-note cap (OLDER_MAX 99) -> "G: ...at most four older ones"
# PERTURBED: gen_release_notes cut() without the Download cut -> "G: ...each note cut at its ## Download heading" (and the real file's --check)
#   REWRITTEN in 4.0.4: the made-up current note names GoldHEN in its download table, so that edit now
#   fails the build on it -> "G: the generator builds a made-up tree"
# PERTURBED: gen_release_notes cut() at any "## Download" text -> "G: ...not at ### Downloading"
# PERTURBED: gen_release_notes counts the current note as an older one (filtered like them) -> "G: ...at most four older
#   ones, newest first" (since 4.0.4 a current note that names a banned word is refused, not kept)
# PERTURBED: (4.0.4) gen_release_notes lets the current note through whatever it names (08dfaf0) -> "G: a
#   current note that names a banned word above its Download heading fails the generator - naming the word and the note -
#   and nothing is written"
# PERTURBED: gen_release_notes takes a note for a later version -> "G: a note for a version after the current one is not this build's"
# PERTURBED: gen_github_qr with mask 3 -> "Q: --check refuses a file that is not the code it makes"
# PERTURBED: notesBold without esc() -> "R: <name> in a note stays text"
# PERTURBED: notesInline without the code spans -> "R: `code` is code, and nothing inside it is read"
# PERTURBED: notesSpan links any scheme -> "R: a link that is not https:// is its words"
# PERTURBED: notesSpan links on a TV -> "R: a TV gets a link's words, never a link"
# PERTURBED: notesMd without nesting (every item one level) -> "R: a list nested by indent"
# PERTURBED: notesMd without continuation lines -> "R: an item's next lines are the item's"
# PERTURBED: notesCut at any "## Download" text -> "R: GitHub's body is cut the way ours are"
# PERTURBED: notesNewer without the version rule (every release) -> "N: a build GitHub has not got sees nothing newer"
# PERTURBED: notesNewer keeps pre-releases -> "N: releases only, newer than this build, newest first"
# PERTURBED: notesNewer without its sort -> "N: releases only, newer than this build, newest first"
# PERTURBED: notesGh without the ghLimited test -> "N: no read while GitHub refuses this address"
# PERTURBED: notesGh does not set ghLimited on 403/429 -> "N: a 403 or a 429 sets PHB.ghLimited"
# PERTURBED: notesGhCached never fresh -> "N: one read per six hours"
# PERTURBED: notesGhCached ignores the project -> "N: a list kept for another project is not this one's"
# PERTURBED: notesGh without its clock -> "N: eight seconds at most, then nothing is said"
# PERTURBED: (4.0.4) notesItems lists every newer release on a TV (08dfaf0) -> "N: on a TV only the newest of
#   GitHub's newer releases is listed - its left pane never scrolls - and a PC lists them all"
# PERTURBED: (4.0.4) notesItems keeps the newest only on a PC too -> the same check
# PERTURBED: phbSelfCheck with the slug typed again -> "P: the page writes the slug once"
# PERTURBED: PMS_REPO another account -> "P: PMS_REPO is curated.json's pkg-mutant-shop.repo"
# PERTURBED: #openNotes after #openHub -> "W: the GitHub button is right before the Hub's"
# PERTURBED: #openNotes{order:5} gone -> "W: ...placed by the phone layout"
# PERTURBED: #openNotes out of the app bar's hidden list -> "W: ...hidden in the phone's app bar"
# PERTURBED: the ... menu's notes row gone -> "W: ...and a row in the ... menu"
# PERTURBED: a #rescanTop button back in the header -> "W: the header's Rescan and Stop-all buttons are gone everywhere"
# PERTURBED: the closeTopPanel branch gone -> "W: a page of the stack"
# PERTURBED: notesLoad through api() -> "W: the notes are read relative to the page, never through an API base"
# PERTURBED: a flex gap in the notes CSS -> "W: its CSS: no gap, no blur, no animation, a :focus beside every :hover"
# PERTURBED: a :hover with no :focus in the notes CSS -> "W: its CSS: no gap, no blur, no animation, a :focus beside every :hover"
# PERTURBED: (audit) the D-pad handler not bound -> "A: ps5 1920x1080: the D-pad scrolls the notes a good part of a screen down, and back up"
# PERTURBED: (audit) _showNotes without _focusBack -> "A: ps5 1920x1080: Escape closes it and the focus is back on the header's button"
# PERTURBED: (audit) the TV's QR and address gone (links everywhere) -> "A: ps5 1280x720: a TV gets the address in large type and the QR, no links"
# PERTURBED: (audit) the QR 420px on a low screen -> "A: ps5 1280x720: the left pane fits - it never scrolls"
# PERTURBED: (audit) notesFocusFirst does nothing -> "A: ps4 1920x1080: the pane being read has the focus"
# PERTURBED: (audit) notesPaint keeps the choice it made before the notes file came -> "A: pc: ...and this build's own notes chosen, though GitHub answered before the notes file"
# PERTURBED: (audit, 4.0.4) every newer release listed on a TV again (08dfaf0) -> "A: ps5 1280x720 4 newer: the
#   left pane fits - it never scrolls" (54px over), "A: ps4 1920x1080 4 newer: the left pane fits - it never scrolls" (113px over)
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.environ.setdefault("PMS_TEST_MODE", "1")
import test_phb_lanes as L  # noqa: E402  (Page: the page's functions and vars by name; run_js)

PAGE = os.path.join(ROOT, "web", "index.html")
NOTES = os.path.join(ROOT, "web", "assets", "release-notes.json")
QR = os.path.join(ROOT, "web", "assets", "github-qr.svg")
CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")
GEN = os.path.join(HERE, "gen_release_notes.py")
GENQR = os.path.join(HERE, "gen_github_qr.py")

FAILS = []
CHECKS = [0]


def ok(cond, what, why=""):
    CHECKS[0] += 1
    if not cond:
        FAILS.append(what)
        line = "  FAIL: %s%s" % (what, (" - " + str(why)[:900]) if why != "" else "")
        enc = getattr(sys.stdout, "encoding", None) or "utf-8"
        print(line.encode(enc, "replace").decode(enc, "replace"))
    return bool(cond)


def read(p):
    with io.open(p, encoding="utf-8") as f:
        return f.read()


def our_repo():
    return str(((json.loads(read(CURATED)).get("payloads") or {}).get("pkg-mutant-shop") or {}).get("repo") or "")


def run_py(args, cwd=None, env=None):
    e = dict(os.environ, PMS_TEST_MODE="1", PYTHONIOENCODING="utf-8")
    e.pop("PMS_LIVE", None)
    e.update(env or {})
    r = subprocess.run([sys.executable, "-B"] + args, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=cwd, env=e, timeout=300)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


# =====================================================================================================================
# G - the generator and the file it writes
# =====================================================================================================================
def load_gen(src_text, name="gen_rn_under_test"):
    """The generator from source text, as a module (a perturbed copy is loaded the same way)."""
    import types
    m = types.ModuleType(name)
    m.__file__ = GEN
    exec(compile(src_text, GEN, "exec"), m.__dict__)
    return m


def fake_tree(tmp, current_says=""):
    """A made-up project: VERSION 9.9.9, notes 10.0.0 (later), 9.9.9 (the current one: `current_says` in its text, and
    GoldHEN in its download table below the Download heading), 9.9.8, 9.9.7 (names etaHEN), 9.9.6 ... 9.9.1, a CHANGELOG
    with their dates, curated.json naming the repo."""
    os.makedirs(os.path.join(tmp, "docs", "release-notes"))
    os.makedirs(os.path.join(tmp, "companion"))
    os.makedirs(os.path.join(tmp, "assets", "payloads"))
    os.makedirs(os.path.join(tmp, "web", "assets"))
    io.open(os.path.join(tmp, "companion", "server.py"), "w", encoding="utf-8").write('VERSION = "9.9.9"\n')
    io.open(os.path.join(tmp, "assets", "payloads", "curated.json"), "w", encoding="utf-8").write(
        json.dumps({"payloads": {"pkg-mutant-shop": {"repo": "XavyProd-Git/pkg-mutant-shop"}}}))
    cl = ["# Changelog", ""]
    for v, extra in (("10.0.0", ""), ("9.9.9", current_says), ("9.9.8", ""), ("9.9.7", "Needs etaHEN."),
                     ("9.9.6", ""), ("9.9.5", ""), ("9.9.4", ""), ("9.9.3", ""), ("9.9.2", ""), ("9.9.1", "")):
        body = ("Summary of %s.\r\n\r\n### Downloading, from a PC that starts with nothing\r\n\r\n- **Lead.** %s %s\r\n\r\n"
                "## Download\r\n\r\n| `PKG-MUTANT-SHOP.exe` | Windows |%s\r\n"
                % (v, v, extra, " GoldHEN |" if v == "9.9.9" else ""))
        io.open(os.path.join(tmp, "docs", "release-notes", "v%s.md" % v), "w", encoding="utf-8", newline="").write(body)
        cl.append("## [%s] - 2026-%02d-0%d - \"x\"" % (v, 1 + int(v.split(".")[-1]) % 12, 1 + int(v.split(".")[-1]) % 9))
    io.open(os.path.join(tmp, "CHANGELOG.md"), "w", encoding="utf-8").write("\n".join(cl) + "\n")


def gen_on(mod, tmp):
    mod.NOTES_DIR = os.path.join(tmp, "docs", "release-notes")
    mod.CHANGELOG = os.path.join(tmp, "CHANGELOG.md")
    mod.SERVER = os.path.join(tmp, "companion", "server.py")
    mod.CURATED = os.path.join(tmp, "assets", "payloads", "curated.json")
    mod.OUT = os.path.join(tmp, "web", "assets", "release-notes.json")
    return mod.build()


def gen_main_on(mod, tmp):
    """The generator's own command line on a made-up tree: (its exit code, what it printed, whether it wrote the file)."""
    gen_on(mod, tmp)
    if os.path.isfile(mod.OUT):
        os.remove(mod.OUT)                    # (what an earlier run wrote is not this run's)
    out, old = io.StringIO(), sys.stdout
    sys.stdout = out
    try:
        code = mod.main([])
    finally:
        sys.stdout = old
    return code, out.getvalue(), os.path.isfile(mod.OUT)


def judge_gen_current(said):
    """(4.0.4) a current note that names a banned word above its Download heading - `said` is
    (build's answer, the command line's) on such a tree."""
    (doc, why), (code, printed, wrote) = said
    why = str(why or "")
    return [
        (doc is None and "GoldHEN" in why and "docs/release-notes/v9.9.9.md" in why
         and code != 0 and why in printed and not wrote,
         "G: a current note that names a banned word above its Download heading fails the generator - naming the "
         "word and the note - and nothing is written", (doc is None, why, code, printed[-200:], wrote)),
    ]


def judge_gen_rules(doc, why):
    if doc is None:
        return [(False, "G: the generator builds a made-up tree", why)]
    vs = [x["v"] for x in doc["versions"]]
    md = dict((x["v"], x["md"]) for x in doc["versions"])
    return [
        (vs[:1] == ["9.9.9"] and "GoldHEN" not in md.get("9.9.9", ""),
         "G: the current note is first - and a name its download table says is cut away with the table", vs),
        ("9.9.7" not in vs, "G: an older note that names a banned word is left out", vs),
        ("10.0.0" not in vs, "G: a note for a version after the current one is not this build's", vs),
        (vs == ["9.9.9", "9.9.8", "9.9.6", "9.9.5", "9.9.4"], "G: ...at most four older ones, newest first", vs),
        (all(not re.search(r"^## Download[ \t]*$", m, re.M) and "PKG-MUTANT-SHOP.exe" not in m for m in md.values()),
         "G: ...each note cut at its ## Download heading", md.get("9.9.8", "")[-80:]),
        (all("### Downloading, from a PC" in m for m in md.values()), "G: ...not at ### Downloading", md.get("9.9.8", "")[:120]),
        (all("\r" not in m for m in md.values()), "G: ...with one kind of line ending", ""),
        (doc.get("repo") == "XavyProd-Git/pkg-mutant-shop" and doc.get("profile") == "XavyProd-Git",
         "G: ...the repo curated.json names, and its account", (doc.get("repo"), doc.get("profile"))),
    ]


GEN_PERT = [
    ("            if names_banned(md, pats):\n                continue\n", "            if False:\n                continue\n"),
    ("OLDER_MAX = 4 ", "OLDER_MAX = 99 "),
    ("    if m:\n        md = md[:m.start()]\n", "    if False:\n        md = md[:m.start()]\n"),
    ('DOWNLOAD_RE = re.compile(r"^## Download[ \\t]*$", re.M)', 'DOWNLOAD_RE = re.compile(r"## Download", re.M)'),
    ("        if v != ver:\n            if names_banned(md, pats):", "        if True:\n            if names_banned(md, pats):"),
    ("        if k > cur[0][0]:\n            continue", "        if False:\n            continue"),
    # (4.0.4) the current note let through whatever it names, as 08dfaf0 did
    ("            if said:\n                return None, (", "            if False:\n                return None, ("),
]


def gen_judgements(src_text, tmp, tmp_bad):
    """Every generator rule, judged on the two made-up trees: one whose current note is clean, and one whose current
    note names GoldHEN above its Download heading."""
    doc, why = gen_on(load_gen(src_text), tmp)
    bad = (gen_on(load_gen(src_text), tmp_bad), gen_main_on(load_gen(src_text), tmp_bad))
    return judge_gen_rules(doc, why) + judge_gen_current(bad)


def check_generator():
    code, out = run_py([GEN, "--check"])
    ok(code == 0, "G: gen_release_notes --check: web/assets/release-notes.json is the notes of this tree", out.strip()[-300:])
    try:
        raw = io.open(NOTES, "rb").read()
        doc = json.loads(raw.decode("utf-8"))
    except (OSError, ValueError) as e:
        ok(False, "G: the notes file is there and is JSON", e)
        return
    src = read(os.path.join(ROOT, "companion", "server.py"))
    ver = re.search(r'^VERSION\s*=\s*"([^"]+)"', src, re.M).group(1)
    vs = [x.get("v") for x in doc.get("versions") or []]
    ok(set(doc) == {"repo", "profile", "versions"} and all(set(x) == {"v", "date", "md"} for x in doc["versions"]),
       "G: the file is {repo, profile, versions:[{v, date, md}]}", sorted(doc))
    ok(doc.get("repo") == our_repo() and doc.get("profile") == "XavyProd-Git" == our_repo().split("/")[0],
       "G: ...the repo curated.json gives our own project, the profile its account (XavyProd-Git)", (doc.get("repo"), doc.get("profile")))
    ok(vs[:1] == [ver], "G: the current VERSION's note first and always", (ver, vs))
    keys = [tuple(int(p) for p in v.split(".")) for v in vs]
    ok(1 <= len(vs) <= 5 and keys == sorted(keys, reverse=True) and len(set(vs)) == len(vs),
       "G: ...and at most four older ones, newest first", vs)
    sys.path.insert(0, HERE)
    import message_report
    pats = [re.compile(p, re.I) for p in message_report.BANNED]
    # (4.0.4: the current note too - the generator refuses one that does, and this is the file as it is)
    named = [(x["v"], p.pattern) for x in doc["versions"] for p in pats if p.search(x["md"])]
    ok(not named, "G: no note names what message_report bans - the current one included", named)
    ok(all(not re.search(r"^## Download[ \t]*$", x["md"], re.M) and "PKG-MUTANT-SHOP-PS4.elf" not in x["md"]
           for x in doc["versions"]), "G: every note is cut at its ## Download heading", "")
    cl = read(os.path.join(ROOT, "CHANGELOG.md"))
    want = dict(re.findall(r"^## \[([0-9.]+)\] - (\d{4}-\d{2}-\d{2})", cl, re.M))
    ok(all(x["date"] == want.get(x["v"], "") for x in doc["versions"]), "G: each date is CHANGELOG.md's for that version",
       [(x["v"], x["date"], want.get(x["v"])) for x in doc["versions"]])
    gz = __import__("gzip").compress(raw, 9, mtime=0)
    print("  release-notes.json: %d bytes, %d gzipped (%s)" % (len(raw), len(gz), ", ".join(vs)))
    ok(len(raw) <= 64 * 1024, "G: the file is small (64 KiB at most - it rides in both console ELFs)", len(raw))
    # the generator's own rules, on two made-up trees (the current note clean, and naming GoldHEN) - and each rule taken out
    gsrc = read(GEN)
    tmp = tempfile.mkdtemp(prefix="pms-rn-gen-")
    tmp_bad = tempfile.mkdtemp(prefix="pms-rn-gen-bad-")
    try:
        fake_tree(tmp)
        fake_tree(tmp_bad, current_says="Load it through GoldHEN.")
        for good, what, w in gen_judgements(gsrc, tmp, tmp_bad):
            ok(good, what, w)
        for old, new in GEN_PERT:
            if not ok(gsrc.count(old) == 1, "G: the generator perturbation still matches its text", old[:70]):
                continue
            try:
                red = [w for g, w, _y in gen_judgements(gsrc.replace(old, new), tmp, tmp_bad) if not g]
            except Exception as e:                            # noqa: BLE001 - a perturbation that crashes it is caught
                red = ["it crashes: %r" % e]
            if "-v" in sys.argv:
                print("    PERTURBED gen %s -> %s" % (old.strip()[:50], "; ".join(red)[:200] or "NOTHING"))
            ok(bool(red), "G: the made-up tree notices %r" % old.strip()[:60], "it still passed")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(tmp_bad, ignore_errors=True)


# =====================================================================================================================
# Q - the QR code
# =====================================================================================================================
def svg_matrix(svg):
    """The modules an SVG of gen_github_qr's shape draws, read back from its path: [[0/1]] without the quiet zone."""
    vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg)
    d = re.search(r'<path fill="#000" d="([^"]*)"', svg)
    if not vb or not d:
        return None
    size = int(vb.group(1))
    grid = [[0] * size for _ in range(size)]
    for x, y, w, w2 in re.findall(r"M(\d+) (\d+)h(\d+)v1h-(\d+)z", d.group(1)):
        x, y, w = int(x), int(y), int(w)
        if int(w2) != w:
            return None
        for i in range(w):
            grid[y][x + i] = 1
    q = 4
    return [row[q:size - q] for row in grid[q:size - q]]


def check_qr():
    code, out = run_py([GENQR, "--check"])
    ok(code == 0, "Q: gen_github_qr --check: web/assets/github-qr.svg is the code it makes", out.strip()[-300:])
    try:
        import segno
    except ImportError:
        ok(False, "Q: segno is installed (python -m pip install --user segno) - without it the code cannot be checked")
        return
    svg = read(QR)
    url = "https://github.com/%s/releases" % our_repo()
    ok(("<!-- %s - " % url) in svg, "Q: the SVG says the address it is the code of", url)
    m = svg_matrix(svg)
    want = [[1 if v else 0 for v in row] for row in segno.make(url, error="m", micro=False, boost_error=False).matrix]
    ok(m == want, "Q: its path, read back module by module, is the QR code of the Releases page (version 4, M)",
       "%s vs %s modules" % (len(m or []), len(want)))
    ok(len(svg.encode("utf-8")) < 8192 and 'shape-rendering="crispEdges"' in svg, "Q: small and crisp", len(svg))
    # --check against a generator that makes another code
    tmp = tempfile.mkdtemp(prefix="pms-rn-qr-")
    try:
        g = os.path.join(tmp, "tools")
        os.makedirs(g)
        src = read(GENQR)
        if ok(src.count("VERSION, ERROR, MASK, QUIET = 4, \"m\", 2, 4") == 1, "Q: the QR perturbation still matches its text"):
            io.open(os.path.join(g, "gen_github_qr.py"), "w", encoding="utf-8").write(
                src.replace("VERSION, ERROR, MASK, QUIET = 4, \"m\", 2, 4", "VERSION, ERROR, MASK, QUIET = 4, \"m\", 3, 4"))
            os.makedirs(os.path.join(tmp, "web", "assets"))
            os.makedirs(os.path.join(tmp, "assets", "payloads"))
            shutil.copy(QR, os.path.join(tmp, "web", "assets", "github-qr.svg"))
            shutil.copy(CURATED, os.path.join(tmp, "assets", "payloads", "curated.json"))
            c2, o2 = run_py([os.path.join(g, "gen_github_qr.py"), "--check"])
            ok(c2 != 0, "Q: --check refuses a file that is not the code it makes", o2.strip()[-200:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# =====================================================================================================================
# R, N, P - the page's own functions, run in node
# =====================================================================================================================
FNS = ["esc", "phbNewer", "notesRepo", "notesLinks", "notesCut", "notesBold", "notesSpan", "notesInline", "notesMd",
       "notesTagV", "notesNewer", "notesGhTrim", "notesGhCached", "notesGh", "notesValid", "notesItems"]
VARS = ["_ESC_TEST", "PMS_REPO", "NOTES", "NOTES_GH_KEY"]

PRELUDE = r"""
var OUT={};
var NOW=1000000, _IMM=setImmediate;
Date.now=function(){ return NOW; };
var TIMERS=[], TID=0;
setTimeout=function(f,ms){ var id=++TID; TIMERS.push({id:id,f:f,at:NOW+(ms||0)}); return id; };
clearTimeout=function(id){ TIMERS=TIMERS.filter(function(x){ return x.id!==id; }); };
function micro(){ return new Promise(function(r){ _IMM(r); }); }
async function settle(n){ for(var i=0;i<(n||40);i++) await micro(); }
async function advance(ms){
  var end=NOW+ms;
  for(var g=0;g<10000;g++){
    await settle(4);
    TIMERS.sort(function(a,b){ return (a.at-b.at)||(a.id-b.id); });
    var x=TIMERS[0];
    if(!x || x.at>end) break;
    TIMERS.shift(); if(x.at>NOW) NOW=x.at;
    try{ x.f(); }catch(e){ OUT.timerThrow=String(e&&e.stack||e); }
  }
  NOW=end; await settle();
}
var LS={}; var localStorage={getItem:function(k){ return (k in LS)?LS[k]:null; }, setItem:function(k,v){ LS[k]=String(v); },
  removeItem:function(k){ delete LS[k]; }};
var PHB={ghLimited:0};
var APP_VERSION="4.0.4";
var FETCHES=[], NET=function(){ return {__status:404}; };
function fetch(url,opts){
  url=String(url); FETCHES.push(url);
  var r; try{ r=NET(url,opts||{}); }catch(e){ return Promise.reject(e); }
  return Promise.resolve(r).then(function(o){
    if(o && o.__reject) throw new Error(o.__reject);
    var st=(o&&o.__status)||200, body=(o&&o.__body!==undefined)?o.__body:o;
    return {ok:st<400,status:st,json:function(){ return Promise.resolve(body); }};
  });
}
function never(){ return new Promise(function(){}); }
"""


def harness(page):
    parts = [page.var(v) for v in VARS] + [page.fn(f) for f in FNS]
    missing = [n for n, s in zip(VARS + FNS, parts) if not s]
    return PRELUDE + "\n".join(parts), missing


def run_case(page, body):
    js, missing = harness(page)
    if missing:
        return {"__error": "the page has no %s" % ", ".join(missing)}
    js += "\n(async function(){\n" + body + "\n})().then(function(){ console.log(JSON.stringify(OUT)); }," \
          "function(e){ console.log(JSON.stringify({__error:String(e&&e.stack||e)})); });\n"
    return L.run_js(js)


def notes_texts():
    """{file: text} of every release note in the tree, with the three that carry a literal <name>-like word."""
    d = os.path.join(ROOT, "docs", "release-notes")
    return dict((f, read(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".md"))


RENDER = r"""
var N=__NOTES__;
OUT.files={};
Object.keys(N).forEach(function(f){ OUT.files[f]=notesMd(notesCut(N[f]),false); });
OUT.tv394=notesMd(notesCut(N["v3.94.0.md"]),true);
OUT.cases={
  head:notesMd("## Added\n\n### The tile\n\nA paragraph\nthat goes on.\n",false),
  list:notesMd("- **Lead.** text\n  goes on\n  - nested **b**\n    more\n- next\n\nAfter.",false),
  code:notesMd("Run `bash x.sh **not bold** <b>` now",false),
  link:notesMd("See the [changelog](https://github.com/XavyProd-Git/pkg-mutant-shop/blob/master/CHANGELOG.md).",false),
  linktv:notesMd("See the [changelog](https://github.com/XavyProd-Git/pkg-mutant-shop/blob/master/CHANGELOG.md).",true),
  bad:notesMd("[x](javascript:void0) and [y](docs/FEATURES.md) and [z](javascript:alert(1)) <script>alert(1)</script> <img src=x onerror=alert(1)>",false),
  quote:notesMd('A "quoted" & <name> \'apostrophe\'',false),
  gh:notesCut("Summary.\r\n\r\n### Downloading, from a PC\r\n\r\n- a\r\n\r\n## Download\r\n\r\n| x |\r\n## For anyone building this\r\n- b"),
  star:notesMd("* star item\n+ plus item",false)
};
"""


def judge_render(o):
    c = o.get("cases") or {}
    files = o.get("files") or {}
    allowed = {"h3", "h4", "p", "ul", "li", "b", "code", "a", "span"}
    tags = {}
    for f, h in files.items():
        for t in re.findall(r"</?([a-zA-Z0-9]+)", h):
            tags.setdefault(t.lower(), set()).add(f)
    bad_tags = dict((t, sorted(fs)[:3]) for t, fs in tags.items() if t not in allowed)
    attrs = set()
    for h in files.values():
        attrs |= set(re.findall(r"<[a-z0-9]+((?:\s+[a-z-]+=\"[^\"]*\")*)\s*>", h))
    names = [f for f in ("v3.94.0.md", "v3.97.0.md", "v3.99.0.md") if f in files]
    return [
        (len(files) >= 30 and all(files.values()), "R: every note in docs/release-notes is drawn", len(files)),
        (not bad_tags, "R: only the tags it makes (h3 h4 p ul li b code a span)", bad_tags),
        (names and all("<name>" not in files[f] and "<address>" not in files[f] and "<version>" not in files[f]
                       for f in names) and any("&lt;name&gt;" in files[f] for f in names),
         "R: <name> in a note stays text", [files[f][:0] for f in names]),
        (c.get("head") == "<h3>Added</h3><h4>The tile</h4><p>A paragraph that goes on.</p>",
         "R: ## and ### headings, and a paragraph's lines joined", c.get("head")),
        (c.get("list") == "<ul><li><b>Lead.</b> text goes on<ul><li>nested <b>b</b> more</li></ul></li><li>next</li></ul><p>After.</p>",
         "R: a list nested by indent", c.get("list")),
        ("text goes on" in (c.get("list") or ""), "R: an item's next lines are the item's", c.get("list")),
        (c.get("code") == "<p>Run <code>bash x.sh **not bold** &lt;b&gt;</code> now</p>",
         "R: `code` is code, and nothing inside it is read", c.get("code")),
        (c.get("link") == '<p>See the <a href="https://github.com/XavyProd-Git/pkg-mutant-shop/blob/master/CHANGELOG.md" '
                          'target="_blank" rel="noopener">changelog</a>.</p>', "R: an https link opens a new window", c.get("link")),
        (c.get("linktv") == '<p>See the <span class="nlk">changelog</span>.</p>' and "<a" not in (o.get("tv394") or "<a"),
         "R: a TV gets a link's words, never a link", (c.get("linktv"), (o.get("tv394") or "")[:80])),
        ("<a" not in (c.get("bad") or "<a") and "href" not in (c.get("bad") or "href")
         and '<span class="nlk">x</span>' in (c.get("bad") or "") and '<span class="nlk">y</span>' in (c.get("bad") or "")
         and "[z](javascript:alert(1))" in (c.get("bad") or ""),
         "R: a link that is not https:// is its words", c.get("bad")),
        ("<script" not in (c.get("bad") or "<script") and "<img" not in (c.get("bad") or "<img")
         and "&lt;script&gt;" in (c.get("bad") or ""), "R: markup in a note is never markup", c.get("bad")),
        (c.get("quote") == "<p>A &quot;quoted&quot; &amp; &lt;name&gt; &#39;apostrophe&#39;</p>", "R: quotes and ampersands escaped",
         c.get("quote")),
        (c.get("gh") == "Summary.\n\n### Downloading, from a PC\n\n- a", "R: GitHub's body is cut the way ours are", c.get("gh")),
        (c.get("star") == "<ul><li>star item</li><li>plus item</li></ul>", "R: * and + items are list items too", c.get("star")),
    ]


R_PERT = [
    ("notesBold", 'return esc(raw).replace(', 'return String(raw).replace('),
    ("notesInline", 'out+=(i%2===1)?("<code>"+esc(parts[i].slice(1,-1))+"</code>"):notesSpan(parts[i],tv);', 'out+=notesSpan(parts[i],tv);'),
    ("notesSpan", '(!tv && /^https:\\/\\/[^\\s"\'<>]+$/.test(m[2]))', '(!tv)'),
    ("notesSpan", '(!tv && /^https:\\/\\/[^\\s"\'<>]+$/.test(m[2]))', '(/^https:\\/\\/[^\\s"\'<>]+$/.test(m[2]))'),
    ("notesMd", "    if(!st.length || b.d>st[st.length-1]){", "    if(!st.length){"),
    ("notesMd", "    if(cur){ cur.x+=\" \"+ln; continue; }\n", "    if(cur && cur.t===\"p\"){ cur.x+=\" \"+ln; continue; }\n"),
    ("notesCut", 'm=/^## Download[ \\t]*$/m.exec(s)', 'm=/## Download/.exec(s)'),
]

NEWER = r"""
OUT.unpub=notesNewer([{tag:"v4.0.1"},{tag:"v4.0.0"},{tag:"v3.99.5"}],"4.0.4").map(function(r){ return r.tag; });
OUT.newer=notesNewer([{tag:"v4.0.5"},{tag:"v4.0.4"},{tag:"v4.0.10"},{tag:"v4.0.7",prerelease:true},{tag:"v4.0.8",draft:true},
                      {tag:"v4.0.6"},{tag:"nightly"},{tag:""}],"4.0.4").map(function(r){ return r.tag; });
OUT.same=notesNewer([{tag:"v4.0.4"}],"4.0.4").length;
OUT.unknown=notesNewer([{tag:"v9.0.0"}],"").length;
OUT.tagv=[notesTagV("v4.0.5"),notesTagV("4.0.5"),notesTagV("version")];
/* the live read: a list of five, cut and kept for this project */
var GH=[{tag_name:"v4.0.6",published_at:"2027-01-02T10:00:00Z",html_url:"https://github.com/XavyProd-Git/pkg-mutant-shop/releases/tag/v4.0.6",
         body:"Newer.\r\n\r\n## Added\r\n\r\n- **x.** y\r\n\r\n## Download\r\n\r\n| a | b |",prerelease:false,draft:false},
        {tag_name:"v4.0.5",published_at:"2027-01-01T10:00:00Z",html_url:"javascript:alert(1)",body:"Five."}];
NET=function(u){ return /\/repos\/XavyProd-Git\/pkg-mutant-shop\/releases\?per_page=5$/.test(u)?GH:{__status:404}; };
var l1=await notesGh(); await settle();
OUT.live={n:(l1||[]).length, url:FETCHES.slice(), md:(l1&&l1[0])?l1[0].md:"", date:(l1&&l1[0])?l1[0].date:"",
          badurl:(l1&&l1[1])?l1[1].url:"x", kept:!!LS[NOTES_GH_KEY]};
FETCHES=[]; NOTES.gh=null; var l2=await notesGh(); OUT.cached={fetched:FETCHES.length, n:(l2||[]).length};
NOW+=6*3600*1000+1000; FETCHES=[]; await notesGh(); OUT.stale={fetched:FETCHES.length};
/* a list kept for another project is not ours */
LS[NOTES_GH_KEY]=JSON.stringify({at:NOW,repo:"someone/else",list:GH}); FETCHES=[]; await notesGh(); OUT.other={fetched:FETCHES.length};
/* GitHub refusing this address */
LS={}; FETCHES=[]; PHB.ghLimited=1; var l3=await notesGh(); OUT.limited={fetched:FETCHES.length, r:l3};
PHB.ghLimited=0; NET=function(){ return {__status:403}; }; FETCHES=[]; var l4=await notesGh();
OUT.r403={r:l4, lim:PHB.ghLimited, kept:!!LS[NOTES_GH_KEY]};
PHB.ghLimited=0; NET=function(){ return {__status:429}; }; var l5=await notesGh(); OUT.r429={r:l5, lim:PHB.ghLimited};
PHB.ghLimited=0; NET=function(){ return {__status:500}; }; var l6=await notesGh(); OUT.r500={r:l6, lim:PHB.ghLimited};
/* a GitHub that never answers: eight seconds, then nothing */
NET=function(){ return never(); }; var done=null; notesGh().then(function(x){ done={r:x}; });
await advance(7000); OUT.t7=done; await advance(1500); OUT.t8=done;
/* the notes file */
OUT.valid=[notesValid(null),notesValid({}),notesValid({versions:"x"}),notesValid({versions:[{v:1,md:""}]}),
           notesValid({versions:[{v:"4.0.4",md:"x"}]}),notesValid(__FILE__)];
OUT.repo0=notesRepo(); NOTES.data={repo:"bad slug"}; OUT.repo1=notesRepo(); NOTES.data={repo:"XavyProd-Git/pkg-mutant-shop"};
OUT.repo2=notesRepo(); OUT.links=notesLinks();
/* what can be chosen: GitHub's newer ones first, then the build's own */
NOTES.data=__FILE__; NOTES.gh=[{tag:"v4.0.5",date:"2027-01-01",md:"five"},{tag:"v4.0.1",md:"old"}];
OUT.items=notesItems().map(function(x){ return x.k+(x.gh?"*":""); });
/* (4.0.4) four newer ones: a TV lists the newest of them only - its left pane never scrolls - a PC all four */
NOTES.gh=[{tag:"v4.0.6",md:"six"},{tag:"v4.0.8",md:"eight"},{tag:"v4.0.5",md:"five"},{tag:"v4.0.7",md:"seven"}];
OUT.itemsTv=notesItems(true).map(function(x){ return x.k+(x.gh?"*":""); });
OUT.itemsPc=notesItems(false).map(function(x){ return x.k+(x.gh?"*":""); });
"""


def judge_newer(o):
    lv = o.get("live") or {}
    return [
        (o.get("unpub") == [], "N: a build GitHub has not got sees nothing newer", o.get("unpub")),
        (o.get("newer") == ["v4.0.10", "v4.0.6", "v4.0.5"], "N: releases only, newer than this build, newest first", o.get("newer")),
        (o.get("same") == 0 and o.get("unknown") == 0, "N: the same version, or no version known, is not newer", (o.get("same"), o.get("unknown"))),
        (o.get("tagv") == ["4.0.5", "4.0.5", "version"], "N: a tag's v is not part of the version", o.get("tagv")),
        (lv.get("n") == 2 and lv.get("url") == ["https://api.github.com/repos/XavyProd-Git/pkg-mutant-shop/releases?per_page=5"]
         and lv.get("md") == "Newer.\n\n## Added\n\n- **x.** y" and lv.get("date") == "2027-01-02" and lv.get("badurl") == ""
         and lv.get("kept"), "N: the live read: five releases of this project, each cut the way ours are, kept on this device", lv),
        ((o.get("cached") or {}).get("fetched") == 0 and (o.get("cached") or {}).get("n") == 2 and (o.get("stale") or {}).get("fetched") == 1,
         "N: one read per six hours", (o.get("cached"), o.get("stale"))),
        ((o.get("other") or {}).get("fetched") == 1, "N: a list kept for another project is not this one's", o.get("other")),
        ((o.get("limited") or {}).get("fetched") == 0 and (o.get("limited") or {}).get("r") is None,
         "N: no read while GitHub refuses this address", o.get("limited")),
        ((o.get("r403") or {}).get("lim") == 1 and (o.get("r403") or {}).get("r") is None and not (o.get("r403") or {}).get("kept")
         and (o.get("r429") or {}).get("lim") == 1, "N: a 403 or a 429 sets PHB.ghLimited", (o.get("r403"), o.get("r429"))),
        ((o.get("r500") or {}).get("lim") == 0 and (o.get("r500") or {}).get("r") is None,
         "N: any other failure says nothing and limits nothing", o.get("r500")),
        (o.get("t7") is None and o.get("t8") == {"r": None}, "N: eight seconds at most, then nothing is said", (o.get("t7"), o.get("t8"))),
        (o.get("valid") == [False, False, False, False, True, True], "N: the notes file is told from anything else", o.get("valid")),
        (o.get("repo0") == "XavyProd-Git/pkg-mutant-shop" and o.get("repo1") == "XavyProd-Git/pkg-mutant-shop"
         and (o.get("links") or {}).get("changelog") == "https://github.com/XavyProd-Git/pkg-mutant-shop/blob/master/CHANGELOG.md"
         and (o.get("links") or {}).get("releases") == "https://github.com/XavyProd-Git/pkg-mutant-shop/releases",
         "N: the links: the project, its Releases, its changelog", (o.get("repo1"), o.get("links"))),
        ((o.get("items") or [])[:2] == ["gh:4.0.5*", "v:4.0.4"], "N: GitHub's newer releases come before this build's own notes",
         o.get("items")),
        ((o.get("itemsTv") or [])[:2] == ["gh:4.0.8*", "v:4.0.4"] and len([x for x in o.get("itemsTv") or [] if x.endswith("*")]) == 1
         and [x for x in o.get("itemsPc") or [] if x.endswith("*")] == ["gh:4.0.8*", "gh:4.0.7*", "gh:4.0.6*", "gh:4.0.5*"]
         and (o.get("itemsTv") or [])[1:] == (o.get("itemsPc") or [])[4:],
         "N: on a TV only the newest of GitHub's newer releases is listed - its left pane never scrolls - and a PC lists them all",
         (o.get("itemsTv"), o.get("itemsPc"))),
    ]


N_PERT = [
    ("notesNewer", "    if(phbNewer(notesTagV(r.tag),String(cur==null?\"\":cur))) out.push(r);", "    out.push(r);"),
    ("notesNewer", "    if(!r || r.draft || r.prerelease || !notesTagV(r.tag)) continue;", "    if(!r || r.draft || !notesTagV(r.tag)) continue;"),
    ("notesNewer", "  out.sort(function(a,b){", "  0&&out.sort(function(a,b){"),
    ("notesGh", "  if(typeof PHB===\"object\" && PHB && PHB.ghLimited) return Promise.resolve(null);\n", ""),
    ("notesGh", "      if(res.status===403||res.status===429){ try{ PHB.ghLimited=1; }catch(e){} return null; }",
     "      if(res.status===403||res.status===429){ return null; }"),
    ("notesGhCached", "  return (age>=0 && age<NOTES_GH_MS)?j.list:null;", "  return null;"),
    ("notesGhCached", " || j.repo!==notesRepo()", ""),
    ("notesGh", "  NOTES.ghP=Promise.race([got,new Promise(function(_r,rej){ setTimeout(function(){ rej(new Error(\"timeout\")); },8000); })])",
     "  NOTES.ghP=got"),
    # (4.0.4) every newer release listed on a TV again, as 08dfaf0 did
    ("notesItems", "  if(tv && newer.length>1) newer=newer.slice(0,1);\n", ""),
    ("notesItems", "  if(tv && newer.length>1) newer=newer.slice(0,1);\n", "  if(newer.length>1) newer=newer.slice(0,1);\n"),
]


def pert_page(html, page, fn, old, new):
    """The page with ONE edit inside one function - which must match, or there is nothing to test."""
    src = page.fn(fn)
    if not ok(src.count(old) == 1, "the perturbation of %s still matches its text" % fn, old[:80]):
        return None
    return L.Page(html.replace(src, src.replace(old, new), 1))


def check_node(html):
    page = L.Page(html)
    notes = notes_texts()
    filedoc = read(NOTES)
    cases = [("the notes drawn", RENDER.replace("__NOTES__", json.dumps(notes)), judge_render, R_PERT),
             ("what GitHub has", NEWER.replace("__FILE__", filedoc.strip()), judge_newer, N_PERT)]
    for name, body, judge, perts in cases:
        out = run_case(page, body)
        if out.get("__error"):
            ok(False, "%s runs clean" % name, out["__error"])
            continue
        for good, what, why in judge(out):
            ok(good, what, why)
        for fn, old, new in perts:
            bad = pert_page(html, page, fn, old, new)
            if bad is None:
                continue
            o2 = run_case(bad, body)
            red = ["it crashes: " + o2["__error"][:80]] if o2.get("__error") else [w for g, w, _y in judge(o2) if not g]
            if "-v" in sys.argv:
                print("    PERTURBED %s %s -> %s" % (fn, old.strip()[:40], "; ".join(red)[:200] or "NOTHING"))
            ok(bool(red), "%s: the case notices when %s is broken (%s)" % (name, fn, old[:40].strip()), "it still passed")


# ---- P: the one slug ------------------------------------------------------------------------------------------------
def slug_checks(html):
    page = L.Page(html)
    repo = our_repo()
    pv = re.search(r'var PMS_REPO="([^"]*)";', html)
    sc = page.fn("phbSelfCheck")
    return [
        (bool(pv) and pv.group(1) == repo, "P: PMS_REPO is curated.json's pkg-mutant-shop.repo", (pv.group(1) if pv else None, repo)),
        (html.count(repo) == 1, "P: the page writes the slug once", html.count(repo)),
        ('"https://api.github.com/repos/"+PMS_REPO+"/releases/latest"' in sc, "P: phbSelfCheck asks GitHub with it", ""),
    ]


P_PERT = [
    ('  var _gh=fetch("https://api.github.com/repos/"+PMS_REPO+"/releases/latest",',
     '  var _gh=fetch("https://api.github.com/repos/XavyProd-Git/pkg-mutant-shop/releases/latest",'),
    ('var PMS_REPO="XavyProd-Git/pkg-mutant-shop";', 'var PMS_REPO="XavyProd/pkg-mutant-shop";'),
]


# =====================================================================================================================
# W - the wiring a node run cannot see
# =====================================================================================================================
def header_kids(html):
    m = re.search(r"\n<header>(.*?)\n</header>", html, re.S)
    if not m:
        return []
    body = re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S)
    void = {"img", "input", "br", "hr", "meta", "link", "source", "path", "circle", "rect"}
    kids, depth = [], 0
    for tok in re.finditer(r"<(/?)([a-zA-Z0-9]+)([^>]*?)(/?)>", body, re.S):
        closing, tag, attrs, selfclose = tok.group(1), tok.group(2).lower(), tok.group(3), tok.group(4)
        if closing:
            depth -= 1
            continue
        if depth == 0:
            ident = re.search(r'id="([^"]+)"', attrs)
            kids.append(("#" + ident.group(1)) if ident else tag)
        if not selfclose and tag not in void:
            depth += 1
    return kids


def phone_block(html):
    out, at = [], 0
    while True:
        i = html.find("@media (max-width:640px){", at)
        if i < 0:
            break
        depth, j = 0, i + len("@media (max-width:640px){") - 1
        while j < len(html):
            depth += {"{": 1, "}": -1}.get(html[j], 0)
            if depth == 0:
                break
            j += 1
        out.append(html[i:j + 1])
        at = j + 1
    return "\n".join(out)


def notes_css(html):
    m = re.search(r'<style id="notesCss">(.*?)</style>\s*</head>', html, re.S)
    return m.group(1) if m else ""


def wiring(html):
    page = L.Page(html)
    kids = header_kids(html)
    out = []
    head = re.search(r"\n<header>(.*?)\n</header>", html, re.S)
    hb = head.group(1) if head else ""
    i_n = kids.index("#openNotes") if "#openNotes" in kids else -1
    out.append((i_n >= 0 and kids[i_n + 1:i_n + 2] == ["#openHub"], "W: the GitHub button is right before the Hub's", kids))
    out.append(('data-i18n-tip="notes_tip"' in hb and 'data-i18n-aria="notes_tip"' in hb and "M8 0C3.58 0 0 3.58 0 8" in hb,
                "W: ...named in every language, with GitHub's mark", ""))
    out.append((re.search(r"#openNotes\{order:\d+\}", phone_block(html)) is not None, "W: ...placed by the phone layout", ""))
    hid = re.search(r"((?:html\.pmob body > header > [#.][\w-]+,?\s*)+)\{display:none\}", html)
    hides = re.findall(r"html\.pmob body > header > ([#.][\w-]+)\{display:none\}|html\.pmob body > header > ([#.][\w-]+)",
                       hid.group(1)) if hid else []
    out.append(("#openNotes" in [a or b for a, b in hides], "W: ...hidden in the phone's app bar", hides))
    mm = page.fn("mobMoreOpen")
    out.append(('row("github",t("notes_title"),function(){ notesOpen($("#mobMore")); });' in mm,
                "W: ...and a row in the ... menu", ""))
    gone = [w for w in ("rescanTop", "restQuick", "restQuickShow", "restQuickOn", "ui_btn_rescan") if w in html]
    out.append((not gone, "W: the header's Rescan and Stop-all buttons are gone everywhere", gone))
    out.append(('id="rescan"' in html and 'id="restOff"' in html and '$("#rescan").onclick=function(){ doRescan(this); };' in html
                and "if(_ro) _ro.onclick=function(){ stopAllHomebrew(_ro); };" in html,
                "W: ...and Settings keeps its Rescan and its Stop all homebrew", ""))
    a = html.find('<div class="modal" id="notes"')
    b = html.find('<div class="modal" id="settings"')
    between = html[html.find("</div>\n</div>", a) + len("</div>\n</div>"):b] if a >= 0 and b > a else "x"
    out.append((a >= 0 and b > a and not between.strip(), "W: the panel's markup right before Settings'", between.strip()[:60]))
    ctp = page.fn("closeTopPanel")
    op = page.fn("notesOpen")
    sh = page.fn("_showNotes")
    out.append(('else if(name==="notes"){ try{ _showNotes(false); }catch(e){} }' in ctp and 'pushPanel("notes")' in op
                and '_focusBack("notes")' in sh and "_openers.notes=" in op,
                "W: a page of the stack - Back, Circle and Escape close it, and the focus goes back", ""))
    ld = page.fn("notesLoad")
    out.append(('fetchJSONTimeout("assets/release-notes.json",8000)' in ld and "api(" not in ld and "apiAt(" not in ld,
                "W: the notes are read relative to the page, never through an API base", ""))
    gh = page.fn("notesGh")
    out.append(("/releases?per_page=5" in gh and "},8000);" in gh, "W: GitHub is asked for five releases, eight seconds at most", ""))
    css = notes_css(html)
    nocom = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    hovers = set(re.findall(r"([^{}\s,][^{},]*?):hover", nocom))
    focus = set(re.findall(r"([^{}\s,][^{},]*?):focus", nocom))
    no_focus = sorted(h.strip() for h in hovers if h.strip() not in set(f.strip() for f in focus))
    bad = [w for w in ("gap:", "backdrop-filter", "animation", "@keyframes") if w in nocom]
    trans = [m for m in re.findall(r"transition:([^;}]*)", nocom) if m.strip() != "none"]
    out.append((bool(css) and not bad and not trans and not no_focus and ".ps5 #notes .notestext:focus" in nocom,
                "W: its CSS: no gap, no blur, no animation, a :focus beside every :hover", (bad, trans, no_focus)))
    out.append((html.find('<style id="notesCss">') > html.rfind("</style>", 0, html.find('<style id="notesCss">')) >= 0
                and re.search(r'<style id="notesCss">.*?</style>\s*</head>', html, re.S) is not None,
                "W: ...in its own <style id=\"notesCss\">, just before </head>", ""))
    return out


W_PERT = [
    # (moves the GitHub button after the Hub's: the whole button, cut and put back after #openHub's closing tag)
    ("__MOVE_NOTES__", ""),
    ("  #openNotes{order:5} #openSettings{order:6}\n", "  #openSettings{order:6}\n"),
    ("html.pmob body > header > #openNotes,\n", ""),
    ('  row("github",t("notes_title"),function(){ notesOpen($("#mobMore")); });\n', ""),
    ('  <button class="iconbtn tip" id="openNotes"', '  <button class="iconbtn" id="rescanTop"></button>\n  <button class="iconbtn tip" id="openNotes"'),
    ('  else if(name==="notes"){ try{ _showNotes(false); }catch(e){} }\n', ""),
    ('  NOTES.dataP=fetchJSONTimeout("assets/release-notes.json",8000).then(', '  NOTES.dataP=api("/assets/release-notes.json",{},8000).then('),
    ("#notes .nup{display:flex;align-items:center;", "#notes .nup{display:flex;gap:8px;align-items:center;"),
    ("#notes .nver:focus{border-color:var(--accent)}\n", ""),
]


def move_notes(html):
    """The page with #openNotes put after #openHub (W_PERT's first entry)."""
    a = html.find('  <button class="iconbtn tip" id="openNotes"')
    b = html.find("  </button>\n", a) + len("  </button>\n")
    btn = html[a:b]
    rest = html[:a] + html[b:]
    h = rest.find('  <button class="iconbtn tip" id="openHub"')
    e = rest.find("  </button>\n", h) + len("  </button>\n")
    return rest[:e] + btn + rest[e:] if a >= 0 and h >= 0 else html


def check_static(html):
    for good, what, why in slug_checks(html) + wiring(html):
        ok(good, what, why)
    for old, new in P_PERT:
        if not ok(html.count(old) == 1, "the slug perturbation still matches its text", old[:70]):
            continue
        bad = html.replace(old, new, 1)
        red = [w for g, w, _y in slug_checks(bad) if not g]
        if "-v" in sys.argv:
            print("    PERTURBED slug %s -> %s" % (old.strip()[:50], "; ".join(red)[:200] or "NOTHING"))
        ok(bool(red), "P: the slug checks notice %r" % old[:50], "it still passed")
    for old, new in W_PERT:
        if old == "__MOVE_NOTES__":
            bad = move_notes(html)
            ok(bad != html, "the wiring perturbation still matches its text", "the GitHub button's move")
        else:
            if not ok(html.count(old) == 1, "the wiring perturbation still matches its text", old[:70]):
                continue
            bad = html.replace(old, new, 1)
        red = [w for g, w, _y in wiring(bad) if not g]
        if "-v" in sys.argv:
            print("    PERTURBED wiring %s -> %s" % (old.strip()[:50], "; ".join(red)[:200] or "NOTHING"))
        ok(bool(red), "W: the wiring checks notice %r" % old[:50], "it still passed")


# =====================================================================================================================
# A - headless Chrome
# =====================================================================================================================
AUDIT_JS = r"""
import { spawn } from "node:child_process";
import fs from "node:fs";
const [,, CFG] = process.argv;
const C = JSON.parse(fs.readFileSync(CFG, "utf8"));
const proc = spawn(C.chrome, ["--headless=new", "--remote-debugging-port=" + C.port, "--user-data-dir=" + C.prof,
  "--no-first-run", "--disable-gpu", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function getWs() {
  for (let i = 0; i < 150; i++) {
    try { const j = await (await fetch("http://127.0.0.1:" + C.port + "/json/list")).json();
          const p = j.find((t) => t.type === "page"); if (p) return p.webSocketDebuggerUrl; } catch (e) {}
    await sleep(200);
  }
  throw new Error("no chrome");
}
const out = [];
try {
  const ws = new WebSocket(await getWs());
  await new Promise((r) => (ws.onopen = r));
  let id = 0; const pend = new Map();
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } };
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const run = async (expr) => { const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) return { __throw: String(r.result.exceptionDetails.text || "") +
      " " + String((r.result.exceptionDetails.exception || {}).description || "") };
    const v = r.result && r.result.result && r.result.result.value; try { return JSON.parse(v); } catch (e) { return v === undefined ? null : v; } };
  const key = async (k, code) => {
    await send("Input.dispatchKeyEvent", { type: "keyDown", key: k, code: k, windowsVirtualKeyCode: code, nativeVirtualKeyCode: code });
    await send("Input.dispatchKeyEvent", { type: "keyUp", key: k, code: k, windowsVirtualKeyCode: code, nativeVirtualKeyCode: code });
  };
  const KEYS = { ArrowDown: 40, ArrowUp: 38, Escape: 27 };
  await send("Page.enable"); await send("Runtime.enable");
  await send("Emulation.setFocusEmulationEnabled", { enabled: true });
  for (const S of C.scenes) {
    const early = (await send("Page.addScriptToEvaluateOnNewDocument", { source: S.early })).result.identifier;
    await send("Emulation.setUserAgentOverride", { userAgent: S.ua });
    await send("Emulation.setDeviceMetricsOverride", { width: S.w, height: S.h, deviceScaleFactor: 1, mobile: !!S.mobile });
    await send("Page.navigate", { url: S.url });
    await sleep(S.wait || 1500);
    const res = {};
    for (const st of S.steps) {
      if (st.key) { await key(st.key, KEYS[st.key]); await sleep(st.after || 250); continue; }
      if (st.sleep) { await sleep(st.sleep); continue; }
      res[st.as] = await run(st.js);
    }
    out.push({ name: S.name, res });
    await send("Page.removeScriptToEvaluateOnNewDocument", { identifier: early });
  }
  ws.close();
} catch (e) { out.push({ name: "__error", res: String(e && e.stack || e) }); }
const gone = new Promise((r) => { if (proc.exitCode !== null || proc.signalCode !== null) r(); else { proc.once("exit", r); setTimeout(r, 8000); } });
proc.kill();
await gone;
fs.writeFileSync(C.out, JSON.stringify(out));
"""

UA = {"ps5": "Mozilla/5.0 (PlayStation 5 14.42) AppleWebKit/605.1.15 (KHTML, like Gecko)",
      "ps4": "Mozilla/5.0 (PlayStation 4 13.52) AppleWebKit/605.1.15 (KHTML, like Gecko)",
      "pc": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36",
      "phone": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148"}

# Before any page script: every /api answered here (a console's own page, or a PC's), GitHub answered as the scene says,
# the notes file left to the server (or refused), the language chosen, and every error kept.
EARLY = r"""(function(){
  var HEALTH=__HEALTH__, GH=__GH__, NONOTES=__NONOTES__, LANG=__LANG__, LATE=__LATE__;
  window.__errs=[]; window.__gh=0;
  window.addEventListener("error",function(e){ window.__errs.push(String(e.message||e)); });
  try{ localStorage.clear(); if(LANG) localStorage.setItem("pms_lang",LANG); }catch(e){}
  var real=window.fetch;
  window.fetch=function(u,o){
    u=String(u&&u.url||u);
    function J(x,st){ return Promise.resolve(new Response(JSON.stringify(x),{status:st||200,headers:{"Content-Type":"application/json"}})); }
    if(/api\.github\.com\//.test(u)){ window.__gh++; if(GH===null) return new Promise(function(){}); if(typeof GH==="number") return J({message:"no"},GH); return J(GH); }
    if(/\/api\/health/.test(u)) return J(HEALTH);
    if(/\/api\/companion/.test(u)) return J({urls:[],url:null,pcs:[]});
    if(/\/api\//.test(u)) return J({});
    if(NONOTES && /release-notes\.json/.test(u)) return Promise.resolve(new Response("not found",{status:404}));
    if(LATE && /release-notes\.json/.test(u)){ var a=arguments, me=this;
      return new Promise(function(r){ setTimeout(r,LATE); }).then(function(){ return real.apply(me,a); }); }
    return real.apply(this,arguments);
  };
})();"""

H_CONSOLE = {"ok": True, "on_console": True, "version": "4.0.4", "lan_ip": "10.0.0.102", "console_id": "12d736d95e0a7c31",
             "fw": "14.42"}
H_CONSOLE_PS4 = dict(H_CONSOLE, platform="ps4", lan_ip="10.0.0.91", console_id="d125ea52a73e6877", fw="")
H_PC = {"ok": True, "version": "4.0.4", "lan_ip": "10.0.0.76", "companion_port": 0}
GH_NEWER = [{"tag_name": "v4.0.6", "published_at": "2027-01-02T10:00:00Z", "prerelease": False, "draft": False,
             "html_url": "https://github.com/XavyProd-Git/pkg-mutant-shop/releases/tag/v4.0.6",
             "body": "Six.\r\n\r\n## Added\r\n\r\n- **Something.** New.\r\n\r\n## Download\r\n\r\n| x | y |"},
            {"tag_name": "v4.0.4", "published_at": "2026-12-28T10:00:00Z", "prerelease": False, "draft": False, "body": "Four."},
            {"tag_name": "v4.0.7", "published_at": "2027-01-03T10:00:00Z", "prerelease": True, "draft": False, "body": "Test."}]
# (4.0.4) four releases newer than this build - on a TV, three of them pushed its last versions below the screen
GH_FOUR = [{"tag_name": "v4.0.%d" % n, "published_at": "2027-01-0%dT10:00:00Z" % n, "prerelease": False, "draft": False,
            "html_url": "https://github.com/XavyProd-Git/pkg-mutant-shop/releases/tag/v4.0.%d" % n,
            "body": "Notes of 4.0.%d.\r\n\r\n## Added\r\n\r\n- **Something.** New.\r\n\r\n## Download\r\n\r\n| x | y |" % n}
           for n in (5, 6, 7, 8)]

OPEN = r"""(async function(){
  var b=document.getElementById("openNotes");
  if(__VIA_MENU__){ var mm=document.getElementById("mobMore"); mm.focus(); mm.click();
    await new Promise(function(x){ setTimeout(x,150); });
    var rows=[].slice.call(document.querySelectorAll("#mobMenu button")), r=null;
    rows.forEach(function(x){ if(x.textContent===t("notes_title")) r=x; }); if(r) r.click(); }
  else { b.focus(); b.click(); }
  for(var i=0;i<60 && NOTES.state!=="ok" && NOTES.state!=="missing";i++) await new Promise(function(x){ setTimeout(x,100); });
  await new Promise(function(x){ setTimeout(x,400); });
  return JSON.stringify(1);
})()"""

MEASURE = r"""(function(){
  function q(s){ return document.querySelector(s); }
  var m=q("#notes"), side=q("#notesSide"), tx=q("#notesText"), sh=q("#notes .notessheet"), qr=q("#notesId .nqr"), r;
  var nv=q("#notesList .nver"), cs=nv?getComputedStyle(nv):null, sr=sh.getBoundingClientRect();
  r={shown:m.classList.contains("show"), stack:state.panelStack.slice(), active:(document.activeElement||{}).id||"",
     state:NOTES.state, cls:document.documentElement.className, dir:document.documentElement.dir,
     vers:[].map.call(document.querySelectorAll("#notesList .nver"),function(x){ return x.getAttribute("data-k")+"|"+x.getAttribute("aria-pressed")+"|"+((x.querySelector(".nt")||{}).textContent||""); }),
     lists:[].map.call(document.querySelectorAll("#notesList .nlh"),function(x){ return x.textContent; }),
     sideOver:side.scrollHeight-side.clientHeight, bodyOver:q("#notes .notesbody").scrollHeight-q("#notes .notesbody").clientHeight,
     txH:tx.clientHeight, txRoom:tx.scrollHeight-tx.clientHeight, txTop:tx.scrollTop,
     qr:!!qr, qrW:qr?qr.naturalWidth:0, qrBox:qr?Math.round(qr.getBoundingClientRect().width):0,
     addr:(q("#notesId .nghaddr")||{}).textContent||"", who:(q("#notesId .nghtop span")||{}).textContent||"",
     links:[].map.call(document.querySelectorAll("#notesId a.nlink"),function(a){ return a.getAttribute("href"); }),
     head:(q("#notesText .nmdh b")||{}).textContent||"", tag:(q("#notesText .nmdh .nt")||{}).textContent||"",
     ltr:(q("#notesText .nmd")||{getAttribute:function(){ return ""; }}).getAttribute("dir"),
     en:(q("#notesText .nen")||{}).textContent||"", none:(q("#notesText .nnone")||{}).textContent||"",
     up:(q("#notesText .nup span")||{}).textContent||"", title:(q("#notesTitle")||{}).textContent||"",
     md:((q("#notesText .nmd")||{}).textContent||"").slice(0,4000),
     sheet:{l:Math.round(sr.left),t:Math.round(sr.top),r:Math.round(sr.right),b:Math.round(sr.bottom)}, vw:innerWidth, vh:innerHeight,
     trans:cs?cs.transitionDuration:"", gh:window.__gh, lim:PHB.ghLimited||0, kept:!!localStorage.getItem("pms.notes.gh.v1"),
     errs:window.__errs.slice()};
  return JSON.stringify(r);
})()"""

SCROLL = r"""(function(){ var tx=document.getElementById("notesText"); return JSON.stringify({top:tx.scrollTop, h:tx.clientHeight,
  active:(document.activeElement||{}).id||""}); })()"""
AFTER = r"""(function(){ return JSON.stringify({shown:document.getElementById("notes").classList.contains("show"),
  stack:state.panelStack.slice(), active:(document.activeElement||{}).id||"", open:NOTES.open}); })()"""
PICK_GH = r"""(async function(){ var b=document.querySelector('#notesList .nver[data-k="gh:4.0.6"]'); if(b){ b.focus(); b.click(); }
  await new Promise(function(x){ setTimeout(x,200); }); return JSON.stringify(!!b); })()"""
CIRCLE = r"""(async function(){ history.back(); await new Promise(function(x){ setTimeout(x,500); }); return JSON.stringify(1); })()"""


def scene(name, ua, w, h, url, health, gh=None, nonotes=False, lang=None, mobile=False, steps=None, via_menu=False, late=0):
    early = (EARLY.replace("__HEALTH__", json.dumps(health)).replace("__GH__", json.dumps(gh))
             .replace("__NONOTES__", "true" if nonotes else "false").replace("__LANG__", json.dumps(lang))
             .replace("__LATE__", str(int(late))))
    base = [{"as": "open", "js": OPEN.replace("__VIA_MENU__", "true" if via_menu else "false")}, {"as": "m", "js": MEASURE}]
    return {"name": name, "ua": UA[ua], "w": w, "h": h, "mobile": mobile, "url": url, "early": early, "wait": 1600,
            "steps": base + (steps or [])}


def dpad_steps():
    return [{"as": "s0", "js": SCROLL}, {"key": "ArrowDown"}, {"as": "s1", "js": SCROLL}, {"key": "ArrowDown"},
            {"as": "s2", "js": SCROLL}, {"key": "ArrowUp"}, {"key": "ArrowUp"}, {"as": "s3", "js": SCROLL},
            {"key": "Escape", "after": 500}, {"as": "esc", "js": AFTER},
            {"as": "open2", "js": OPEN.replace("__VIA_MENU__", "false")}, {"as": "circle", "js": CIRCLE}, {"as": "back", "js": AFTER}]


def scenes(port, page_name, only=None):
    url = "http://127.0.0.1:%d/%s" % (port, page_name)
    out = [scene("ps5 1920x1080", "ps5", 1920, 1080, url + "?s=1", H_CONSOLE, steps=dpad_steps()),
           scene("ps5 1280x720", "ps5", 1280, 720, url + "?s=2", H_CONSOLE, steps=dpad_steps()),
           scene("ps4 1920x1080", "ps4", 1920, 1080, url + "?s=3", H_CONSOLE_PS4, steps=dpad_steps()),
           scene("ps4 1280x720", "ps4", 1280, 720, url + "?s=4", H_CONSOLE_PS4, steps=dpad_steps()),
           # (GitHub answers before the notes file here, always: the page's own choice is made again when the file comes)
           scene("pc 1366x768 newer", "pc", 1366, 768, url + "?s=5", H_PC, gh=GH_NEWER, late=900,
                 steps=[{"as": "pick", "js": PICK_GH}, {"as": "m2", "js": MEASURE}, {"key": "Escape", "after": 500},
                        {"as": "esc", "js": AFTER}]),
           scene("pc 1366x768 refused", "pc", 1366, 768, url + "?s=6", H_PC, gh=403),
           scene("pc no notes file", "pc", 1280, 720, url + "?s=7", H_PC, gh=None, nonotes=True),
           scene("phone 390x844", "phone", 390, 844, url + "?s=8", H_PC, mobile=True, via_menu=True,
                 steps=[{"key": "Escape", "after": 500}, {"as": "esc", "js": AFTER}]),
           scene("ar ps5 1280x720", "ps5", 1280, 720, url + "?s=9", H_CONSOLE, lang="ar")]
    # (4.0.4) every TV with four newer releases on GitHub
    out += [scene("%s %dx%d 4 newer" % (ua, w, h), ua, w, h, url + "?s=1%d" % i, H_CONSOLE_PS4 if ua == "ps4" else H_CONSOLE,
                  gh=GH_FOUR)
            for i, (ua, w, h) in enumerate((("ps5", 1280, 720), ("ps5", 1920, 1080), ("ps4", 1280, 720), ("ps4", 1920, 1080)))]
    return [s for s in out if only is None or s["name"] in only]


def judge_audit(rows, html_en, only=None):
    by = dict((r["name"], r.get("res") or {}) for r in rows)
    if "__error" in by:
        return [(False, "A: the audit ran", by["__error"])]
    en = L.Page(html_en).en()
    out = []
    for nm in ("ps5 1920x1080", "ps5 1280x720", "ps4 1920x1080", "ps4 1280x720"):
        if only is not None and nm not in only:
            continue
        r = by.get(nm) or {}
        m = r.get("m") or {}
        s0, s1, s2, s3 = (r.get(k) or {} for k in ("s0", "s1", "s2", "s3"))
        step = max(48, round((s0.get("h") or 0) * 0.4))
        ps4 = nm.startswith("ps4")
        out += [
            (m.get("shown") is True and m.get("stack") == ["notes"] and m.get("state") == "ok" and not m.get("errs"),
             "A: %s: the panel opens from the header's button, the notes file read, no error" % nm,
             {k: m.get(k) for k in ("shown", "stack", "state", "errs")}),
            (m.get("active") == "notesText", "A: %s: the pane being read has the focus" % nm, m.get("active")),
            (m.get("qr") and m.get("qrW", 0) > 0 and m.get("qrBox", 0) >= 100 and m.get("addr") == "github.com/XavyProd-Git/pkg-mutant-shop"
             and not m.get("links") and m.get("who") == "XavyProd-Git on GitHub",
             "A: %s: a TV gets the address in large type and the QR, no links" % nm,
             {k: m.get(k) for k in ("qr", "qrW", "qrBox", "addr", "links", "who")}),
            ((m.get("vers") or [""])[0].startswith("v:4.0.4|true|" + en["notes_this"]) and len(m.get("vers") or []) == 5
             and m.get("head") == "4.0.4" and m.get("ltr") == "ltr" and "Mutant Hub" in (m.get("md") or ""),
             "A: %s: the versions, this one marked and chosen, its notes shown" % nm, (m.get("vers"), m.get("head"))),
            (m.get("sideOver", 9) <= 1, "A: %s: the left pane fits - it never scrolls" % nm, m.get("sideOver")),
            (m.get("txRoom", 0) > 100 and abs((s1.get("top") or 0) - step) <= 2 and abs((s2.get("top") or 0) - 2 * step) <= 2
             and (s3.get("top") or 0) == 0 and s1.get("active") == "notesText",
             "A: %s: the D-pad scrolls the notes a good part of a screen down, and back up" % nm,
             (m.get("txRoom"), step, s1.get("top"), s2.get("top"), s3.get("top"))),
            ((r.get("esc") or {}).get("shown") is False and (r.get("esc") or {}).get("active") == "openNotes"
             and (r.get("esc") or {}).get("stack") == [],
             "A: %s: Escape closes it and the focus is back on the header's button" % nm, r.get("esc")),
            ((r.get("back") or {}).get("shown") is False and (r.get("back") or {}).get("active") == "openNotes",
             "A: %s: Circle (Back) closes it too, the focus on the header's button" % nm, r.get("back")),
            (m.get("sheet", {}).get("l", -1) >= 0 and m.get("sheet", {}).get("r", 1e9) <= m.get("vw", 0)
             and m.get("sheet", {}).get("t", -1) >= 0 and m.get("sheet", {}).get("b", 1e9) <= m.get("vh", 0),
             "A: %s: the sheet is on the screen" % nm, m.get("sheet")),
        ]
        if ps4:
            out.append(("ps4" in (m.get("cls") or "") and m.get("trans") in ("0s", ""),
                        "A: %s: the PS4 profile, and nothing in the panel animates" % nm, (m.get("cls"), m.get("trans"))))
    if only is None or "pc 1366x768 newer" in only:
        r = by.get("pc 1366x768 newer") or {}
        m, m2 = r.get("m") or {}, r.get("m2") or {}
        out += [
            (m.get("links") == ["https://github.com/XavyProd-Git/pkg-mutant-shop",
                                "https://github.com/XavyProd-Git/pkg-mutant-shop/releases",
                                "https://github.com/XavyProd-Git/pkg-mutant-shop/blob/master/CHANGELOG.md"] and not m.get("qr"),
             "A: pc: the project, its Releases and its changelog as links, no QR", (m.get("links"), m.get("qr"))),
            (m.get("lists") == [en["notes_newer"]] and (m.get("vers") or [""])[0].startswith("gh:4.0.6|false")
             and len(m.get("vers") or []) == 6 and m.get("gh") == 1 and m.get("kept"),
             "A: pc: GitHub's newer release listed first - one read, kept on this device - the pre-release left out",
             (m.get("lists"), m.get("vers"), m.get("gh"))),
            ((m.get("vers") or ["", ""])[1].startswith("v:4.0.4|true") and m.get("head") == "4.0.4",
             "A: pc: ...and this build's own notes chosen, though GitHub answered before the notes file", (m.get("vers"), m.get("head"))),
            (m2.get("head") == "4.0.6" and m2.get("up") == en["notes_newer_line"].replace("{v}", "4.0.6")
             and "Download" not in (m2.get("md") or "") and "Something." in (m2.get("md") or ""),
             "A: pc: chosen, its notes (cut at Download) and the line that points at our tile's Update", (m2.get("head"), m2.get("up"))),
            ((r.get("esc") or {}).get("active") == "openNotes", "A: pc: Escape gives the focus back to the button", r.get("esc")),
        ]
    if only is None or "pc 1366x768 refused" in only:
        m = (by.get("pc 1366x768 refused") or {}).get("m") or {}
        out.append((m.get("lim") == 1 and m.get("lists") == [] and len(m.get("links") or []) == 3 and m.get("head") == "4.0.4"
                    and not m.get("errs"), "A: pc: a GitHub that refuses (403) says nothing, the links stay, and ghLimited is set",
                    {k: m.get(k) for k in ("lim", "lists", "links", "errs")}))
    if only is None or "pc no notes file" in only:
        m = (by.get("pc no notes file") or {}).get("m") or {}
        out.append((m.get("state") == "missing" and m.get("none") == en["notes_missing"] and len(m.get("links") or []) == 3
                    and m.get("vers") == [] and not m.get("errs"),
                    "A: a page whose server has no notes file shows the GitHub links and says the notes are there",
                    {k: m.get(k) for k in ("state", "none", "links", "vers", "errs")}))
    if only is None or "phone 390x844" in only:
        r = by.get("phone 390x844") or {}
        m = r.get("m") or {}
        out.append(("pmob" in (m.get("cls") or "") and m.get("shown") is True and m.get("sheet", {}).get("l") == 0
                    and m.get("sheet", {}).get("r") == 390 and len(m.get("links") or []) == 3
                    and (r.get("esc") or {}).get("active") == "mobMore",
                    "A: phone: from the ... menu, the whole screen, and the focus back on the ...",
                    {"cls": m.get("cls"), "sheet": m.get("sheet"), "esc": r.get("esc")}))
    if only is None or "ar ps5 1280x720" in only:
        m = (by.get("ar ps5 1280x720") or {}).get("m") or {}
        out.append((m.get("dir") == "rtl" and m.get("ltr") == "ltr" and m.get("en") and m.get("en") != en["notes_english"]
                    and m.get("title") and m.get("title") != en["notes_title"] and m.get("sideOver", 9) <= 1,
                    "A: Arabic: the page right to left, the notes left to right, one line saying they are in English",
                    {k: m.get(k) for k in ("dir", "ltr", "en", "title", "sideOver")}))
    # (4.0.4) a TV whose GitHub has four newer releases: the newest one listed, and the left pane fits
    for nm in ("ps5 1280x720 4 newer", "ps5 1920x1080 4 newer", "ps4 1280x720 4 newer", "ps4 1920x1080 4 newer"):
        if only is not None and nm not in only:
            continue
        m = (by.get(nm) or {}).get("m") or {}
        vers = m.get("vers") or []
        out.append((m.get("sideOver", 9) <= 1 and m.get("shown") is True and not m.get("errs"),
                    "A: %s: the left pane fits - it never scrolls" % nm, (m.get("sideOver"), len(vers), m.get("errs"))))
        out.append((m.get("lists") == [en["notes_newer"]] and vers[:1] and vers[0].startswith("gh:4.0.8|false")
                    and len([v for v in vers if v.startswith("gh:")]) == 1 and len(vers) == 6
                    and vers[1].startswith("v:4.0.4|true|" + en["notes_this"]) and m.get("head") == "4.0.4" and m.get("gh") == 1,
                    "A: %s: ...the newest of GitHub's newer releases listed, then this build's own, this one chosen" % nm,
                    (m.get("lists"), vers, m.get("head"), m.get("gh"))))
    return out


A_PERT = [
    ('$("#notesText").addEventListener("keydown",notesKey);\n', '', ["ps5 1920x1080"]),
    ('  if(was) _focusBack("notes");\n', '', ["ps5 1920x1080"]),
    ("    if(tv) h+='<div class=\"nghaddr\" dir=\"ltr\">'", "    if(false) h+='<div class=\"nghaddr\" dir=\"ltr\">'", ["ps5 1280x720"]),
    ("  #notes .nqr{width:104px;height:104px}", "  #notes .nqr{width:420px;height:420px}", ["ps5 1280x720"]),
    ("  if(x && x.offsetParent!==null) phbFocusOn(x);\n", "", ["ps4 1920x1080"]),
    ("  if(!has || !NOTES.picked){", "  if(!has){", ["pc 1366x768 newer"]),
    # (4.0.4) every newer release listed on a TV again, as 08dfaf0 did
    ("  if(tv && newer.length>1) newer=newer.slice(0,1);\n", "", ["ps5 1280x720 4 newer", "ps4 1920x1080 4 newer"]),
]


def chrome_path():
    return next((c for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                             r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                             "/usr/bin/google-chrome", "/usr/bin/chromium") if os.path.isfile(c)), None)


def free_port():
    while True:
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        p = s.getsockname()[1]
        s.close()
        if p != 8710:
            return p


class Static(object):
    """A folder over http at 127.0.0.1 on a free port - never 8710, which is this PC's own app."""

    def __init__(self, root):
        import functools
        import http.server

        class H(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass

        class S(http.server.ThreadingHTTPServer):
            daemon_threads = True

            def handle_error(self, request, client_address):
                pass
        self.srv = S(("127.0.0.1", 0), functools.partial(H, directory=root))
        self.port = self.srv.server_address[1]
        assert self.port != 8710
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


def rm_tree(path):
    for _ in range(40):
        shutil.rmtree(path, ignore_errors=True)
        if not os.path.exists(path):
            return True
        time.sleep(0.25)
    return not os.path.exists(path)


def audit_run(web, page_name, chrome, only=None):
    st = Static(web)
    tmp = tempfile.mkdtemp(prefix="pms-notes-audit-")
    try:
        cfg = {"chrome": chrome, "port": free_port(), "prof": os.path.join(tmp, "prof"), "out": os.path.join(tmp, "out.json"),
               "scenes": scenes(st.port, page_name, only)}
        cf, js = os.path.join(tmp, "cfg.json"), os.path.join(tmp, "audit.mjs")
        io.open(cf, "w", encoding="utf-8").write(json.dumps(cfg))
        io.open(js, "w", encoding="utf-8").write(AUDIT_JS)
        r = subprocess.run(["node", js, cf], capture_output=True, encoding="utf-8", errors="replace", timeout=900)
        if not os.path.isfile(cfg["out"]):
            return [{"name": "__error", "res": (r.stderr or r.stdout or "no output")[:800]}]
        return json.load(io.open(cfg["out"], encoding="utf-8"))
    finally:
        st.close()
        if not rm_tree(tmp):
            print("test_release_notes: could not remove %s" % tmp)


def check_audit(html, perturb=False):
    chrome = chrome_path()
    if not chrome:
        print("test_release_notes: no Chrome or Edge on this PC - the audit was not run")
        return
    t0 = time.time()
    tmp = tempfile.mkdtemp(prefix="pms-notes-stage-")
    web = os.path.join(tmp, "web")
    shutil.copytree(os.path.join(ROOT, "web"), web)
    try:
        rows = audit_run(web, "index.html", chrome)
        for good, what, why in judge_audit(rows, html):
            ok(good, what, why)
        if perturb:
            for i, (old, new, only) in enumerate(A_PERT):
                if not ok(html.count(old) == 1, "the audit perturbation still matches its text", old[:70]):
                    continue
                name = ".notes-audit-%d-%d.html" % (os.getpid(), i)
                io.open(os.path.join(web, name), "w", encoding="utf-8", newline="\n").write(html.replace(old, new, 1))
                rows2 = audit_run(web, name, chrome, only)
                red = [w for g, w, _y in judge_audit(rows2, html, only) if not g]
                print("    PERTURBED (audit) %s -> %s" % (old.strip()[:60], "; ".join(red)[:200] or "NOTHING"))
                ok(bool(red), "A: the audit notices %r" % old.strip()[:60], "it still passed")
        print("  audit: %d scene(s) in %.0f s" % (len(rows), time.time() - t0))
    finally:
        rm_tree(tmp)


def main(argv):
    if os.environ.get("PMS_LIVE"):
        raise SystemExit("test_release_notes asks no console - PMS_LIVE is not for it")
    html = read(PAGE)
    check_generator()
    check_qr()
    check_node(html)
    check_static(html)
    if "--no-audit" not in argv:
        check_audit(html, perturb="--perturb" in argv)
    print("test_release_notes: %s (%d checks%s)" % ("OK" if not FAILS else "FAIL", CHECKS[0],
                                                    (", %d failed" % len(FAILS)) if FAILS else ""))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
