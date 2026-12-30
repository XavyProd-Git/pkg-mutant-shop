# -*- coding: utf-8 -*-
"""web/assets/release-notes.json - the release notes the app shows in its own panel (4.0.4).

    python tools/gen_release_notes.py            write it
    python tools/gen_release_notes.py --check    make it again in memory and compare: exit 1 when the file differs

WHAT IT HOLDS: {"repo", "profile", "versions": [{"v", "date", "md"}, ...]}, newest first -

  * repo     our own project, as assets/payloads/curated.json names it for the app's own update lane (one slug, read,
             never typed a second time); profile is the account half of it
  * the CURRENT version's note always (VERSION in companion/server.py; docs/release-notes/v<VERSION>.md must exist) -
    and a current note that names what tools/message_report.py bans above its "## Download" heading is refused: the
    generator fails, naming the word and the note, and writes nothing (it cannot be left out, so it is reworded)
  * up to OLDER_MAX older notes, newest first, whose text names nothing tools/message_report.py bans - the page says
    those words to nobody, and the older notes name the PS4's jailbreak loader in their own text
  * each note cut at its "## Download" heading: what follows is the files of a GitHub release and how to build them,
    which is no use inside the app that is already running
  * each date from CHANGELOG.md's own heading for that version, as tools/release.py dates the zip's CHANGELOG.txt

WHY A FILE OF ITS OWN, BESIDE THE PAGE: every server that serves the page serves this beside it - the PC from web/, both
consoles from the bundle gen_web_bundle.py embeds - so the panel reads the notes of the very build it is part of, with
no network, no GitHub allowance and no PC. A console's page that adopted a PC still reads the console's own copy (the
page asks for it relative to itself): another PC can be another version.

SMALL ON PURPOSE: the PS5 ELF has a size ceiling, and this rides in both console ELFs (plus a gzip copy). MAX_BYTES
refuses a file that would grow past it; the panel links to GitHub for everything older.

Both console builds run this before they embed web/, so an ELF carries the notes of its own version; tools/ready_check.py
and tools/test_release_notes.py run --check, so a stale file in the tree is refused before a release.

WRITTEN ONLY WHEN IT CHANGES. Both console builds run this, and tools/release.py refuses an artifact older than any
file of its sources, web/ included: a file rewritten with the same bytes by the second build made the first ELF look
older than its sources, whichever was built first. The same bytes leave the file, and its time, as they are.
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "web", "assets", "release-notes.json")
NOTES_DIR = os.path.join(ROOT, "docs", "release-notes")
CHANGELOG = os.path.join(ROOT, "CHANGELOG.md")
SERVER = os.path.join(ROOT, "companion", "server.py")
CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")

OLDER_MAX = 4               # older notes besides the current one
MAX_BYTES = 64 * 1024       # the file, as written (its gzip copy in the consoles' bundle is about a third of it)
# THE HEADING ON A LINE OF ITS OWN, never the words anywhere: 3.99.0's notes open with "### Downloading, from a PC that
# starts with nothing", which contains them (tools/release.py found that the hard way).
DOWNLOAD_RE = re.compile(r"^## Download[ \t]*$", re.M)


def banned():
    """tools/message_report.py's BANNED patterns, compiled - the one list of names the app never says."""
    sys.path.insert(0, HERE)
    try:
        import message_report
        pats = tuple(message_report.BANNED)
    finally:
        sys.path.pop(0)
    return [re.compile(p, re.I) for p in pats]


def version():
    with io.open(SERVER, encoding="utf-8") as f:
        m = re.search(r'^VERSION\s*=\s*"([^"]+)"', f.read(), re.M)
    return m.group(1) if m else ""


def repo():
    with io.open(CURATED, encoding="utf-8") as f:
        doc = json.load(f)
    return str(((doc.get("payloads") or {}).get("pkg-mutant-shop") or {}).get("repo") or "")


def vkey(v):
    try:
        return tuple(int(x) for x in v.split("."))
    except ValueError:
        return None


def notes():
    """[(key, version, path)] for every docs/release-notes/v<version>.md, newest first."""
    out = []
    for fn in os.listdir(NOTES_DIR):
        if fn.startswith("v") and fn.endswith(".md"):
            k = vkey(fn[1:-3])
            if k is not None:
                out.append((k, fn[1:-3], os.path.join(NOTES_DIR, fn)))
    return sorted(out, reverse=True)


def dates():
    """{version: "YYYY-MM-DD"} from CHANGELOG.md's "## [x.y.z] - YYYY-MM-DD" headings."""
    out = {}
    try:
        with io.open(CHANGELOG, encoding="utf-8") as f:
            for m in re.finditer(r"^## \[([0-9.]+)\] - (\d{4}-\d{2}-\d{2})", f.read(), re.M):
                out.setdefault(m.group(1), m.group(2))
    except OSError:
        pass
    return out


def cut(md):
    """A note as the panel shows it: line endings made one, everything from "## Download" on dropped, no trailing space."""
    md = md.replace("\r\n", "\n").replace("\r", "\n")
    m = DOWNLOAD_RE.search(md)
    if m:
        md = md[:m.start()]
    return "\n".join(ln.rstrip() for ln in md.split("\n")).strip("\n")


def names_banned(md, pats=None):
    """The first banned name `md` says, or "" for none."""
    for p in (pats if pats is not None else banned()):
        m = p.search(md)
        if m:
            return m.group(0)
    return ""


def build():
    """(document, None) or (None, why)."""
    ver = version()
    if not ver:
        return None, "companion/server.py declares no VERSION"
    slug = repo()
    if not re.match(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", slug):
        return None, "curated.json names no repo for pkg-mutant-shop (%r)" % slug
    pats = banned()
    when = dates()
    have = notes()
    cur = [x for x in have if x[1] == ver]
    if not cur:
        return None, "there is no docs/release-notes/v%s.md - the current version's note is always shown" % ver
    out, older = [], 0
    for k, v, path in have:              # newest first, so the current note is the first one taken
        if k > cur[0][0]:
            continue                      # a note for a version after this one is not this build's to show
        if v != ver and older >= OLDER_MAX:
            break
        with io.open(path, encoding="utf-8") as f:
            md = cut(f.read())
        if v == ver:
            # THE CURRENT NOTE IS NEVER LEFT OUT, SO IT IS NEVER LET THROUGH EITHER: the panel shows it first on every
            # device, a console's own included. A name it says above its "## Download" heading stops the file being
            # made at all, with the word and the note named - the note is reworded, the name is not shown. (What is
            # below that heading is cut away above, so a download table may name what it needs.)
            said = names_banned(md, pats)
            if said:
                return None, ("the current note, docs/release-notes/v%s.md, says \"%s\" above its ## Download heading - "
                              "the app's own panel shows that note on every device and never says that name; reword the "
                              "note" % (v, said))
        if v != ver:
            if names_banned(md, pats):
                continue
            older += 1
        out.append({"v": v, "date": when.get(v, ""), "md": md})
    doc = {"repo": slug, "profile": slug.split("/")[0], "versions": out}
    return doc, None


def dump(doc):
    """The file's bytes: one line of compact JSON (UTF-8, not escaped - smaller) and a newline. Always the same bytes for
    the same notes."""
    return (json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def main(argv):
    check = "--check" in argv
    doc, why = build()
    if doc is None:
        print("gen_release_notes: FAIL - %s" % why)
        return 1
    data = dump(doc)
    if len(data) > MAX_BYTES:
        print("gen_release_notes: FAIL - %d bytes is over the %d this file may take (both console ELFs carry it)"
              % (len(data), MAX_BYTES))
        return 1
    said = ", ".join(x["v"] for x in doc["versions"])
    if check:
        try:
            with io.open(OUT, "rb") as f:
                have = f.read()
        except OSError:
            have = None
        if have != data:
            print("gen_release_notes: FAIL - web/assets/release-notes.json is not the notes of %s "
                  "(python tools/gen_release_notes.py writes it)" % said)
            return 1
        print("gen_release_notes: OK (%s; %d bytes)" % (said, len(data)))
        return 0
    try:
        with io.open(OUT, "rb") as f:
            have = f.read()
    except OSError:
        have = None
    if have == data:
        print("gen_release_notes: current (%s; %d bytes) - left as it is" % (said, len(data)))
        return 0
    with io.open(OUT, "wb") as f:
        f.write(data)
    print("gen_release_notes: wrote web/assets/release-notes.json (%s; %d bytes)" % (said, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
