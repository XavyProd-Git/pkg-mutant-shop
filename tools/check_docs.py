# -*- coding: utf-8 -*-
"""Gate: the front page and the release notes say what the code says.

WHY THIS EXISTS. The README's badges were written by hand, so they drifted: the front page of a
public repository said **version 3.89.1** and **PS5 12.70** while the app was 3.92.1 and the
console it had just been fixed for was on 13.60. It is the first thing anyone sees, and it was
three releases and three firmwares out of date. The owner noticed before any gate did.

The release notes drifted the other way - into prose written at one person ("3.92.0 learned it and
kept it, but the console list did not pass it on") instead of a changelog anyone can skim - and
their Download table named the OWNER'S console firmware rather than the ceiling the build could
actually run on, which is the one thing a stranger downloading an ELF needs.

So: the badges are STAMPED by tools/stamp_version.py from companion/server.py, and this refuses a
release where any of it has come apart.

    python tools/check_docs.py
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
README = os.path.join(ROOT, "README.md")
SETUP = os.path.join(ROOT, "SETUP.md")
SERVER = os.path.join(ROOT, "companion", "server.py")
NOTES_DIR = os.path.join(ROOT, "docs", "release-notes")
CHANGELOG = os.path.join(ROOT, "CHANGELOG.md")

# THE PS5 CEILING EACH RELEASE SHIPPED, from the release named on, oldest first. A release note names
# the ceiling of ITS build ("PS5 — firmware up to 13.60"), and the build's ceiling is PS5_FW_SUPPORTED.
# Asking a note for "some number" let a 4.0.2 note copied from 4.0.1 say 13.60 under a build that runs
# on 14.42, with this gate green. Holding the CURRENT version's note to PS5_FW_SUPPORTED cannot work
# either: the number is raised before the version moves, and the note of the version that is still
# current - already published - rightly names the old ceiling. So this says which release ships each
# ceiling: every note from the first row on is held to the ceiling of its own release, the newest row
# is PS5_FW_SUPPORTED, and that row's release is this version or the next one (a raise not released
# yet). Raising PS5_FW_SUPPORTED means adding a row here, and this gate refuses until there is one.
# The oldest note in docs/release-notes, 3.87.0, was already on 13.40. tools/test_update_sdk.py breaks
# copies of the documents and of this file to hold all of it.
PS5_FW_FROM = (
    ("3.87.0", "13.40"),
    ("3.92.0", "13.60"),
    ("4.0.2", "14.42"),
)

# THE FIRST SETUP IS NOT ENOUGH ANY MORE (4.0.2). ps5-app/payload/build-wsl.sh fetches the latest SDK release
# once, and the latest release (v0.50) stops at 14.22: a machine set up as README.md and SETUP.md said built
# an ELF that does not start on 14.42, and nothing told it to run the updater. Both now say to run it once
# after the first setup and name the firmware that reaches - PS5_FW_SUPPORTED, so the sentence moves with it.
TOOLCHAIN_RE = re.compile(r"run\s+`bash ps5-app/update-sdk-wsl\.sh`\s+once\s+after\s+(?:that|the)\s+first\s+setup"
                          r"\s+to\s+reach\s+([0-9]+\.[0-9]+)")

# A note has to tell a reader what changed and what to download. Everything else is optional.
SECTION_RE = re.compile(r"^## (Added|Fixed|Changed|Removed|Known at the time|Checked on hardware|"
                        r"For anyone building this)\s*$", re.M)

fails = []
n = 0


def ok(cond, what, detail=""):
    global n
    n += 1
    if not cond:
        fails.append("%s%s" % (what, (" - " + detail) if detail else ""))


def read(p):
    return io.open(p, encoding="utf-8").read()


def _fw_key(s):
    a, _, b = s.partition(".")
    return (int(a), int(b))


def readme_fw_list_problems(rd, fw):
    """What is wrong with the README's full list of PS5 firmwares, against PS5_FW_SUPPORTED `fw`.

    THE LIST UNDER THE TABLE IS TYPED, NOT STAMPED. stamp_version moves the badge and the table cell
    to PS5_FW_SUPPORTED by itself, so raising the ceiling to 14.42 left both of those right while the
    list of every firmware still stopped at 13.60 and still said 67 - and every check here was green.
    So the list is held to them: it ends at PS5_FW_SUPPORTED, it is firmware numbers oldest first,
    each once, and both counts printed beside it ("(74)" and "74 firmwares are supported") are its
    length. tools/test_update_sdk.py runs this whole gate on copies with a broken list."""
    bad = []
    blk = re.search(r"Every PS5 firmware this build supports</b> \((\d+)\)</summary>\s*```[^\n]*\n(.*?)```",
                    rd, re.S)
    if not blk:
        return ["the README carries no full list of PS5 firmwares (the details block under the table)"]
    lst = blk.group(2).split()
    if not lst or lst[-1] != fw:
        bad.append("the README's full PS5 firmware list ends at %s, not at PS5_FW_SUPPORTED %s"
                   % (lst[-1] if lst else "nothing", fw))
    if not all(re.match(r"^[0-9]{1,2}\.[0-9]{2}$", x) for x in lst):
        bad.append("the README's full PS5 firmware list holds something that is not a firmware number")
    elif lst != sorted(set(lst), key=_fw_key):
        bad.append("the README's full PS5 firmware list is not oldest first, each once")
    if int(blk.group(1)) != len(lst):
        bad.append("the README's firmware list says (%s) and holds %d" % (blk.group(1), len(lst)))
    cnt = re.search(r"\| PlayStation 5 \|[^\n]*?([0-9]+) firmwares are supported", rd)
    if not cnt or int(cnt.group(1)) != len(lst):
        bad.append("the README's PS5 row says %s firmwares and the list holds %d"
                   % (cnt.group(1) if cnt else "no number of", len(lst)))
    return bad


def _ver(v):
    """'4.0.2' -> (4, 0, 2); None for anything that is not a version."""
    if not re.match(r"^[0-9]+(\.[0-9]+){1,3}$", v or ""):
        return None
    return tuple(int(x) for x in v.split("."))


def _next_releases(ver):
    """The releases that can follow `ver`: the next patch, the next minor, the next major."""
    a, b, c = (_ver(ver) + (0, 0))[:3]
    return {(a, b, c + 1), (a, b + 1, 0), (a + 1, 0, 0)}


def ceiling_of(release):
    """The PS5 ceiling PS5_FW_FROM gives `release`; None before its first row, or for no version."""
    k = _ver(release)
    got = None
    for frm, fwv in PS5_FW_FROM:
        if k is not None and _ver(frm) <= k:
            got = fwv
    return got


def ps5_fw_from_problems(fw, ver):
    """What is wrong with PS5_FW_FROM against PS5_FW_SUPPORTED `fw` and VERSION `ver`."""
    keys = [_ver(frm) for frm, _ in PS5_FW_FROM]
    if not keys or None in keys or keys != sorted(set(keys)):
        return ["PS5_FW_FROM in tools/check_docs.py is not a list of releases, oldest first, each once"]
    bad = []
    last_from, last_fw = PS5_FW_FROM[-1]
    if last_fw != fw:
        bad.append("the newest row of PS5_FW_FROM in tools/check_docs.py is %s (from %s) and PS5_FW_SUPPORTED "
                   "is %s - add a row naming the release that first ships %s" % (last_fw, last_from, fw, fw))
    k, v = keys[-1], _ver(ver)
    if v is None:
        bad.append("VERSION %r is not a version, so PS5_FW_FROM cannot be read against it" % ver)
    elif k > v and (k + (0, 0))[:3] not in _next_releases(ver):
        bad.append("PS5_FW_FROM's newest row has %s ship from %s - that is neither this version (%s) nor the "
                   "next one" % (last_fw, last_from, ver))
    return bad


# The documents whose pictures and links are held to the tree (see the end of main()).
DOCS_LINKED = ("README.md", "SETUP.md", "ARCHITECTURE.md", "CONTRIBUTING.md", "THIRD-PARTY-NOTICES.md",
               "docs/FEATURES.md")
_LINK_RE = re.compile(r'(?:src|href)="([^"]+)"|\]\(([^)\s]+)(?:\s+"[^"]*")?\)')


def doc_targets(text):
    """The relative targets a markdown document shows or links, outside code: no URL, no bare #anchor; the anchor of
    a target is dropped."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    out = []
    for m in _LINK_RE.finditer(text):
        t = (m.group(1) or m.group(2) or "").strip()
        if not t or t.startswith(("#", "http://", "https://", "mailto:", "data:")):
            continue
        t = t.split("#", 1)[0].split("?", 1)[0]
        if t:
            out.append(t)
    return out


def _tracked():
    """The files git tracks in ROOT, or None when ROOT is no git checkout (or git is not there)."""
    import subprocess
    try:
        r = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    top = subprocess.run(["git", "-C", ROOT, "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode != 0 or os.path.normcase(os.path.abspath(top.stdout.strip())) != os.path.normcase(ROOT):
        return None
    return set(x for x in r.stdout.decode("utf-8", "replace").split("\0") if x)


def main():
    src = read(SERVER)
    m = re.search(r'^VERSION\s*=\s*"([^"]+)"', src, re.M)
    ok(bool(m), "companion/server.py declares VERSION")
    ver = m.group(1) if m else ""
    m = re.search(r'^PS5_FW_SUPPORTED\s*=\s*"([^"]+)"', src, re.M)
    ok(bool(m), "companion/server.py declares PS5_FW_SUPPORTED - the firmware ceiling of the build")
    fw = m.group(1) if m else ""

    # ---- THE FRONT PAGE ------------------------------------------------------------------------
    rd = read(README)
    m = re.search(r"badge/version-([^-]+)-", rd)
    ok(bool(m) and m.group(1) == ver,
       "the README version badge matches the build", "%s vs %s" % (m.group(1) if m else "?", ver))
    m = re.search(r"badge/PS5-([0-9.]+)-", rd)
    ok(bool(m) and m.group(1) == fw,
       "the README PS5 firmware badge matches PS5_FW_SUPPORTED",
       "%s vs %s" % (m.group(1) if m else "?", fw))
    # EXACTLY ONE VERSION IN THAT CELL. stamp_version rewrites the first version-looking token it
    # finds there, so a cell reading "1.00 - 13.60" gets silently turned into "13.60 - 13.60" - which
    # is what happened the moment the cell was reworded to show a range. A second number in it is a
    # mangling waiting to happen, so it is refused rather than rewritten.
    cell = re.search(r"\| PlayStation 5 \|([^|]*)\|", rd)
    ok(bool(cell), "the README has a PS5 firmware row")
    if cell:
        nums = re.findall(r"[0-9]+\.[0-9]+", cell.group(1))
        ok(len(nums) == 1,
           "the PS5 firmware cell names exactly one version - stamp_version rewrites the first one "
           "it finds, so a range there gets mangled",
           "found %s" % (nums or "none"))
    m = re.search(r"\| PlayStation 5 \| (?:up to )?\*{0,2}([0-9.]+)\*{0,2} \|", rd)
    ok(bool(m) and m.group(1) == fw,
       "the README supported-firmware table matches too",
       "%s vs %s" % (m.group(1) if m else "?", fw))
    _fwl = readme_fw_list_problems(rd, fw)
    ok(not _fwl, "the README's full PS5 firmware list ends at PS5_FW_SUPPORTED and matches its counts",
       "; ".join(_fwl))
    # WHICH RELEASE SHIPS THIS CEILING - see PS5_FW_FROM above.
    _fwp = ps5_fw_from_problems(fw, ver)
    ok(not _fwp, "PS5_FW_FROM's newest row is PS5_FW_SUPPORTED, shipping in this version or the next",
       "; ".join(_fwp))
    # SETUP.md'S ARTIFACT TABLE IS TYPED TOO. Nothing stamps "firmware up to ..." in its PS5 ELF row, so
    # raising PS5_FW_SUPPORTED to 14.42 needed it changed by hand, and nothing would have said so had it
    # not been. Like the README, it describes the tree as it is.
    _su = read(SETUP) if os.path.isfile(SETUP) else ""
    _row = re.search(r"^\| `PKG-MUTANT-SHOP\.elf` \|([^|\n]*)\|", _su, re.M)
    _said = re.findall(r"firmware up to ([0-9]+\.[0-9]+)", _row.group(1)) if _row else []
    ok(bool(_said) and set(_said) == {fw},
       "SETUP.md's PS5 ELF row says firmware up to PS5_FW_SUPPORTED",
       "it says %s, PS5_FW_SUPPORTED is %s" % (", ".join(sorted(set(_said))) or "no 'firmware up to'", fw))
    # A FIRST SETUP RUNS THE UPDATER ONCE - see TOOLCHAIN_RE above.
    for _name, _txt in (("README.md", rd), ("SETUP.md", _su)):
        _reach = TOOLCHAIN_RE.findall(_txt)
        ok(bool(_reach) and set(_reach) == {fw},
           "%s says to run bash ps5-app/update-sdk-wsl.sh once after the first setup to reach PS5_FW_SUPPORTED" % _name,
           "it says %s, PS5_FW_SUPPORTED is %s" % (", ".join(sorted(set(_reach))) or "nothing of the kind", fw))
    # The badges are only trustworthy because something writes them.
    st = read(os.path.join(HERE, "stamp_version.py"))
    ok("README" in st and "badge/version-" in st,
       "tools/stamp_version.py stamps the README, rather than leaving it to be typed")
    # ...AND BECAUSE IT STILL FINDS THEM. Checking that the values agree is not enough: reword the
    # text around a stamp point and the values still agree while the stamper can no longer place it,
    # and stamp_version EXITS NON-ZERO - which aborts both console builds. That is exactly what a
    # reworded firmware cell did here, with every value correct and check_docs green.
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(HERE, "stamp_version.py")],
                       capture_output=True, text=True)
    ok(r.returncode == 0,
       "tools/stamp_version.py can still find every stamp point",
       (r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "")

    # ---- THE RELEASE NOTES ---------------------------------------------------------------------
    names = sorted(f for f in os.listdir(NOTES_DIR) if f.startswith("v") and f.endswith(".md"))
    ok(bool(names), "there are release notes at all")
    for f in names:
        body = read(os.path.join(NOTES_DIR, f))
        ok(bool(SECTION_RE.search(body)),
           "%s says what changed, under a heading" % f)
        # The heading itself, on its own line: "### Downloading, ..." contains the same text.
        ok(re.search(r"^## Download[ \t]*$", body, re.M) is not None,
           "%s tells you what to download" % f)
        ok("PKG-MUTANT-SHOP.exe" in body and "PKG-MUTANT-SHOP.elf" in body
           and "PKG-MUTANT-SHOP-PS4.elf" in body,
           "%s lists all three artifacts" % f)
        # A note must name the firmware the BUILD supports, not whichever console was on the desk -
        # and from PS5_FW_FROM's first row on, the very ceiling its release shipped.
        said = re.findall(r"PS5 — firmware up to ([0-9]+\.[0-9]+)", body)
        ok(bool(said), "%s says which PS5 firmware that build runs on" % f)
        want = ceiling_of(f[1:-3])
        if want and said:
            ok(set(said) == {want},
               "%s names the PS5 firmware its release shipped, firmware up to %s" % (f, want),
               "it says %s" % ", ".join(sorted(set(said))))
        # Prose creeps back in as walls of text; a changelog line is a line.
        for line in body.splitlines():
            if line.startswith("- ") and len(line) > 400:
                fails.append("%s has a bullet over 400 characters - that is prose, not a note" % f)
                break
    # The current version must have notes, or tools/release.py would refuse anyway - but say so
    # here, where it is cheap to fix.
    ok(os.path.exists(os.path.join(NOTES_DIR, "v%s.md" % ver)),
       "the current version has release notes", "v%s.md" % ver)
    ok(("## [%s]" % ver) in read(CHANGELOG),
       "the current version has a CHANGELOG entry", ver)

    # ---- THE ZIP CARRIES MORE THAN THE THREE FILES ----------------------------------------------
    # Somebody who downloads the archive has no repository to read, so it ships a features list and
    # a changelog beside the artifacts. The features list is maintained by hand - it is checked here
    # for being present and non-trivial, because an empty or missing one would be packed in silence.
    # The changelog is assembled from the release notes at pack time, so it cannot disagree with
    # them; what is checked is that release.py still does it.
    feat = os.path.join(ROOT, "docs", "FEATURES.md")
    ok(os.path.isfile(feat), "there is a features list to ship")
    if os.path.isfile(feat):
        _ft = io.open(feat, encoding="utf-8").read()
        ok(len(_ft.splitlines()) > 60,
           "...and it is a real one", "%d lines" % len(_ft.splitlines()))
        ok("## " in _ft, "...with sections")
    _rel = io.open(os.path.join(ROOT, "tools", "release.py"), encoding="utf-8").read()
    for name in ("FEATURES.txt", "CHANGELOG.txt"):
        ok('z.writestr("%s"' % name in _rel, "the zip includes %s" % name)
    ok("def zip_changelog(" in _rel and "NOTES_DIR" in _rel,
       "the shipped changelog is built from the release notes",
       "generating reader-facing text from CHANGELOG.md leaked an internal note once")
    ok("def md_to_text(" in _rel,
       "...and both are converted to plain text, since they ship as .txt")

    # ---- THE PICTURES AND LINKS THE DOCUMENTS SHOW ------------------------------------------------
    # This said OK while the README showed four pictures that were not in the tree: nothing here looked at a path.
    # The export is `git archive HEAD`, so a target counts when git tracks it - a picture copied in and not committed
    # is as missing as one never made. A copy of the documents with no git around it (tools/test_update_sdk.py runs
    # this on such copies) has nothing to compare with, and says so in its count.
    tracked = _tracked()
    if tracked is not None:
        shown = set()
        for rel in DOCS_LINKED:
            path = os.path.join(ROOT, *rel.split("/"))
            if not os.path.isfile(path):
                continue
            for target in doc_targets(read(path)):
                t = os.path.normpath(os.path.join(os.path.dirname(rel), target)).replace("\\", "/")
                shown.add(t)
                ok(t in tracked or any(x.startswith(t.rstrip("/") + "/") for x in tracked),
                   "%s shows or links %s, which git tracks" % (rel, target), "it is not in the tree")
        for img in sorted(x for x in tracked if x.startswith("docs/images/")):
            ok(img in shown, "%s is shown by a document" % img, "an old picture nobody shows")

    if fails:
        print("check_docs: FAIL")
        for f in sorted(set(fails)):
            print("   %s" % f)
        return 1
    first = PS5_FW_FROM[-1][0]
    pending = (", which ships from %s - v%s.md has to say so" % (first, first)
               if _ver(ver) and _ver(first) > _ver(ver) else "")
    print("check_docs: OK (%d checks, %d release note(s), version %s, PS5 up to %s%s)"
          % (n, len(names), ver, fw, pending))
    return 0


if __name__ == "__main__":
    sys.exit(main())
