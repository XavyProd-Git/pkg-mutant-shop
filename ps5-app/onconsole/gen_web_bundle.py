#!/usr/bin/env python3
"""Generate web_bundle.h — embeds the web/ UI into the on-console ELF so that LOADING the ELF delivers the
whole shop UI to the PS5 (the ELF self-extracts these to WEB_ROOT on boot). Run by build-wsl.sh before the
compile. Usage: gen_web_bundle.py <web_dir> <out_header>

WHAT IS SHIPPED is an allow-list, not "everything in web/ minus .ico". The console serves exactly
four things: index.html, config.js, assets/* and the language packs in lang/. Anything else that
lands in web/ - an editor backup, a scratch copy of the page, a screenshot - used to be mapped into
console RAM and written to /data on every boot without anyone noticing.

THE LANGUAGE PACKS. Every language except English lives in web/lang/<code>.js and is loaded only
when it is chosen, so the page stops carrying fourteen dictionaries nobody reads. The rule admits
exactly that shape - one level, a code of 2 to 8 letters or hyphens ("ru", "zh-Hant") ending .js -
and nothing else in that folder. A pack that is not embedded is a language the console's own page
cannot offer, with no error anywhere, so the shape is checked rather than the folder trusted.

A GZIP COPY OF EVERY TEXT FILE OVER 1 KiB, as an EXTRA ROW named "<path>.gz". Neither console has a
deflate ENCODER, so the page went out at full size on every cold open from a console: 1.78 MB
measured, against 0.52 MB gzipped. Compressed here, once, the console only has to choose a file -
extract_web writes the .gz beside the original and the static server answers with it when the
browser accepts gzip. An extra row rather than a new field, so the table's struct is unchanged and
both ELFs keep compiling against it. The gzip header carries mtime=0: the same page must produce
the same bytes on every build, or a rebuilt ELF rewrites a file - and changes its ETag - that did
not change. config.js never gets one: it is the one file the console keeps from a deploy rather than
from the bundle, so a compressed copy of the SHIPPED one would be served in place of the real one.

Each embedded file also gets its sha256 in a comment. tools/ready_check.py used to compare only
the LENGTH of the embedded index.html against the one on disk, so a same-size edit shipped an ELF
whose console UI differed from web/index.html while the check stayed green.
"""
import gzip
import hashlib
import os
import re
import sys

web_dir = os.path.abspath(sys.argv[1] if len(sys.argv) > 1
                          else os.path.join(os.path.dirname(__file__), "..", "..", "web"))
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), "web_bundle.h")
SKIP_EXT = {".ico"}          # Windows exe icon — not served by the web UI
# A language pack: lang/<code>.js, one level deep, code made of letters and hyphens only.
LANG_PACK = re.compile(r"^lang/[A-Za-z-]{2,8}\.js$")
# What is worth compressing: text the browser downloads whole. Images are already compressed, and
# an .svg would take the image cache policy on one side and the text one on the other.
GZ_EXT = {".html", ".js", ".json", ".css"}
GZ_MIN_BYTES = 1024          # below this the header costs more than the saving
GZ_NEVER = {"config.js"}     # the console keeps the deployed copy - see above


def wanted(rel):
    """The allow-list: the page, its config shim, the assets folder and the language packs."""
    if rel in ("index.html", "config.js"):
        return True
    if LANG_PACK.match(rel):
        return True
    return rel.startswith("assets/") and "/" not in rel[len("assets/"):]


def gz_copy(rel, data):
    """The gzip bytes for one file, or None when it should not have a compressed copy."""
    if rel in GZ_NEVER or os.path.splitext(rel)[1].lower() not in GZ_EXT:
        return None
    if len(data) <= GZ_MIN_BYTES:
        return None
    packed = gzip.compress(data, compresslevel=9, mtime=0)
    # A copy that saves almost nothing is a second file to keep in step for no gain.
    if len(packed) >= len(data) * 0.9:
        return None
    return packed


files = []
for root, _dirs, names in os.walk(web_dir):
    for n in names:
        if os.path.splitext(n)[1].lower() in SKIP_EXT:
            continue
        ap = os.path.join(root, n)
        rel = os.path.relpath(ap, web_dir).replace("\\", "/")
        if not wanted(rel):
            print("web_bundle.h: skipping %s (not on the allow-list)" % rel)
            continue
        files.append((rel, ap))
files.sort()
if not any(rel == "index.html" for rel, _ in files):
    sys.exit("gen_web_bundle: no index.html under %s - refusing to write an empty bundle" % web_dir)

# Every row, in the order the console writes them. Each .gz comes DIRECTLY AFTER its original:
# extract_web writes in table order, and the console only serves a .gz that is at least as new as
# the file beside it - so the compressed copy must never be the one written first.
rows = []
on_disk = set(rel for rel, _ap in files)
for rel, ap in files:
    with open(ap, "rb") as f:
        data = f.read()
    rows.append((rel, data))
    packed = gz_copy(rel, data)
    # A real file already called "<rel>.gz" in assets/ wins: two rows with one path would be two
    # different files written to the same place, the second silently replacing the first.
    if packed is not None and rel + ".gz" not in on_disk:
        rows.append((rel + ".gz", packed))


def octal_literals(data, chunk=4096):
    """Emit binary as chunked C string literals using 3-digit octal escapes (unambiguous, compiles fast)."""
    if not data:
        return ['""']
    out_lines = []
    for i in range(0, len(data), chunk):
        seg = data[i:i + chunk]
        out_lines.append('"' + "".join("\\%03o" % b for b in seg) + '"')
    return out_lines


lines = ["/* AUTO-GENERATED by gen_web_bundle.py — embeds web/ into the on-console ELF. Do not edit. */",
         "#ifndef WEB_BUNDLE_H", "#define WEB_BUNDLE_H", ""]
table = []
for i, (rel, data) in enumerate(rows):
    name = "web_file_%d" % i
    digest = hashlib.sha256(data).hexdigest()
    table.append((rel, name, len(data), digest))
    lines.append("/* %s  %d bytes  sha256 %s */" % (rel, len(data), digest))
    lines.append("static const unsigned char %s[] =" % name)
    for lit in octal_literals(data):
        lines.append("  " + lit)
    lines.append(";")
lines.append("")
lines.append("typedef struct { const char *path; const unsigned char *data; unsigned int len; } web_file_t;")
lines.append("static const web_file_t WEB_FILES[] = {")
for rel, name, ln, _d in table:
    lines.append('  {"%s", %s, %d},' % (rel, name, ln))
lines.append("};")
lines.append("static const int WEB_FILES_COUNT = %d;" % len(table))
lines.append("#endif")

with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
gz_rows = [t for t in table if t[0].endswith(".gz")]
print("web_bundle.h: %d file(s) + %d gzip cop%s, %d bytes embedded -> %s"
      % (len(table) - len(gz_rows), len(gz_rows), "y" if len(gz_rows) == 1 else "ies",
         sum(t[2] for t in table), out))
