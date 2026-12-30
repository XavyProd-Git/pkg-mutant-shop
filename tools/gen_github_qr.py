# -*- coding: utf-8 -*-
"""web/assets/github-qr.svg - the QR code the release-notes panel shows on a television (4.0.4, CONTRACT B4).

    python tools/gen_github_qr.py            write it
    python tools/gen_github_qr.py --check    make it again in memory and compare: exit 1 when the file differs

WHY A QR CODE. A console's browser can show a link but nobody wants to type a GitHub address with a controller, and
what a console does with a link that opens a new window has never been measured. So on a TV the panel shows the
address in large type and this code beside it: point a phone at the screen and the project's Releases page opens there.

WHAT IT ENCODES: the Releases page, not the project's front page. That page is the one the panel is about - every
release's notes and the three files to download - so a scan lands where the reader was already looking. The front page
is one press away from it, and the panel prints that address in words as well.

MADE WITH segno (BSD), only to compute the QR matrix: the SVG is written here, by a few lines that never change, so the
file is the same bytes on every machine and with every segno version. The symbol is pinned too - version 4, error
correction M, mask 2, which is what segno picks for this address - so a different mask choice in a later segno cannot
make --check red for nothing. Needs `python -m pip install --user segno`; without it this says so and fails (a check
that skipped itself would pass for ever).
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "web", "assets", "github-qr.svg")
CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")

# The symbol, pinned (see the docstring). QUIET is the four-module margin the standard asks for around the code.
VERSION, ERROR, MASK, QUIET = 4, "m", 2, 4


def repo():
    """Our own project, as curated.json names it - the one place the slug is written for the app's own update lane."""
    with io.open(CURATED, encoding="utf-8") as f:
        doc = json.load(f)
    return str(((doc.get("payloads") or {}).get("pkg-mutant-shop") or {}).get("repo") or "")


def url():
    return "https://github.com/%s/releases" % repo()


def svg_of(matrix, content):
    """The SVG for a QR matrix (rows of 0/1): dark modules on a white field with its quiet zone, one path of runs."""
    n = len(matrix)
    size = n + 2 * QUIET
    runs = []
    for y, row in enumerate(matrix):
        x = 0
        while x < n:
            if row[x]:
                x0 = x
                while x < n and row[x]:
                    x += 1
                w = x - x0
                runs.append("M%d %dh%dv1h-%dz" % (x0 + QUIET, y + QUIET, w, w))
            else:
                x += 1
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
            'shape-rendering="crispEdges">\n'
            '<!-- %s - made by tools/gen_github_qr.py; do not edit -->\n'
            '<rect width="%d" height="%d" fill="#fff"/>\n'
            '<path fill="#000" d="%s"/>\n'
            '</svg>\n') % (size, size, size * 4, size * 4, content, size, size, "".join(runs))


def build():
    """(svg text, None) or (None, why)."""
    try:
        import segno
    except ImportError:
        return None, "segno is not installed - python -m pip install --user segno"
    slug = repo()
    if not slug or "/" not in slug:
        return None, "curated.json names no repo for pkg-mutant-shop"
    content = url()
    q = segno.make(content, error=ERROR, version=VERSION, mask=MASK, micro=False, boost_error=False)
    matrix = [[1 if v else 0 for v in row] for row in q.matrix]
    return svg_of(matrix, content), None


def main(argv):
    check = "--check" in argv
    text, why = build()
    if text is None:
        print("gen_github_qr: FAIL - %s" % why)
        return 1
    data = text.encode("utf-8")
    if check:
        try:
            with io.open(OUT, "rb") as f:
                have = f.read()
        except OSError:
            have = None
        if have != data:
            print("gen_github_qr: FAIL - web/assets/github-qr.svg is not the code for %s "
                  "(python tools/gen_github_qr.py writes it)" % url())
            return 1
        print("gen_github_qr: OK (%s, %d bytes)" % (url(), len(data)))
        return 0
    with io.open(OUT, "wb") as f:
        f.write(data)
    print("gen_github_qr: wrote web/assets/github-qr.svg (%s, %d bytes)" % (url(), len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
