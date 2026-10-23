# -*- coding: utf-8 -*-
"""Copy the owner's payload ELFs into the two places the builds .incbin them from, and write down
which release each embedded copy is.

    python tools/sync_payload_bins.py            # copy what differs, rewrite payload_versions.h
    python tools/sync_payload_bins.py --check    # fail if anything differs, change nothing

WHY A COPY AND NOT A PATH. Every .incbin in payload_bundle.h is resolved RELATIVE to
ps5-app/onconsole (that is why both build scripts cd there first), and a build must not depend on a
folder that exists only on the owner's PC - the ELF has to be buildable on a machine that has never
seen "C:/Mutant Payloads & HomeBrews". So the bytes live in the repo beside the other embedded
blobs, and this tool is the one place that says where they came from.

WHAT IT REFUSES TO COPY. Our own two artifacts are in that folder. An artifact that embeds a copy
of itself is the recursion ps4-app/build-all-wsl.sh exists to prevent, and it grows without bound.
And from 3.99.4, anything the bundle headers do not .incbin: a payload the owner keeps but neither
console carries (PS4Mount-PS4 is offered, not embedded) would otherwise be copied into the repo as
2.3 MB nothing reads, and --check would stay red until it was.

THE VERSIONS OF WHAT IS EMBEDDED (3.99.4). Both ELFs write their bundled payloads out at boot, and
both keep a payload the owner TOOK over the bundled one - which was right for a newer download and
wrong for an older one: the PS5 kept a v0.5.1 PS4Mount taken weeks ago over the v0.6.1 it carried,
because it had no idea which release its own copy was. payload_versions.h tells it, in both
ps5-app/onconsole and ps4-app/onconsole, keyed by the on-console file name of each bundle row. The
version is the catalogue's for the very bytes embedded (matched by sha256), so a row is written only
when the catalogue can vouch for them; a missing row means "unknown", and the ELF keeps the
behaviour it had before. --check fails when the header on disk is not what this would write.
"""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_SRC = os.path.join("C:" + os.sep, "Mutant Payloads & HomeBrews")
CATALOG = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")

OURS = ("PKG-MUTANT-SHOP.elf", "PKG-MUTANT-SHOP-PS4.elf")

DEST = {
    "PS5": os.path.join(ROOT, "ps5-app", "onconsole", "payloads"),
    "PS4": os.path.join(ROOT, "ps4-app", "onconsole", "payloads"),
}
# The bundle header each console's build embeds its payloads from, and where its versions go.
BUNDLE = {
    "PS5": os.path.join(ROOT, "ps5-app", "onconsole", "payload_bundle.h"),
    "PS4": os.path.join(ROOT, "ps4-app", "onconsole", "payload_bundle_ps4.h"),
}
VERSIONS_H = {
    "PS5": os.path.join(ROOT, "ps5-app", "onconsole", "payload_versions.h"),
    "PS4": os.path.join(ROOT, "ps4-app", "onconsole", "payload_versions.h"),
}

_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)
_INCBIN_RE = re.compile(r"\b\w*INCBIN\(\s*(\w+)\s*,\s*\"([^\"]+)\"\s*\)")
# { "name", "filename", port, autostart, udp, sym, sym_end }
_ROW_RE = re.compile(r"\{\s*\"([^\"]*)\"\s*,\s*\"([^\"]+)\"\s*,\s*-?\d+\s*,\s*-?\d+\s*,\s*-?\d+\s*,"
                     r"\s*(\w+)\s*,\s*(\w+)\s*\}")


def sha(p):
    h = hashlib.sha256()
    with io.open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def bundle_rows(plat):
    """[(on-console file name, repo copy path relative to onconsole/)] for one console's bundle,
    in table order - or None when the header cannot be read.

    Read from the header itself, comments stripped, so this cannot drift from what the build
    embeds: a row is (name, filename, port, autostart, udp, sym, sym_end) and `sym` is the symbol
    an INCBIN line binds to its file.
    """
    try:
        with io.open(BUNDLE[plat], encoding="utf-8") as f:
            txt = _COMMENT_RE.sub(" ", f.read())
    except Exception:
        return None
    files = dict(_INCBIN_RE.findall(txt))
    out = []
    for _name, fname, sym, _end in _ROW_RE.findall(txt):
        if sym in files:
            out.append((fname, files[sym]))
    return out


def embedded_names(plat):
    """The repo file names one console's build .incbins from payloads/ - None if unknown."""
    rows = bundle_rows(plat)
    if rows is None:
        return None
    return {os.path.basename(rel) for _f, rel in rows if rel.startswith("payloads/")}


def _catalog_items():
    try:
        with io.open(CATALOG, encoding="utf-8") as f:
            return json.load(f).get("items") or []
    except Exception:
        return []


def wanted(src):
    """(platform, name-in-repo, absolute source path) for every third-party payload a build embeds.

    THE NAME IN THE REPO IS STABLE AND THE OWNER'S IS NOT. Their copy is
    "webkit-autoloader-installer_v0.5.0.elf" today and "…_v0.5.1.elf" after the update button is
    pressed - and every `.incbin` in payload_bundle.h is a literal path, so a versioned filename
    there means the next upstream release breaks the build. Measured exactly that way: the update
    landed and `sync_payload_bins --check` went red because the file it names no longer exists.

    So the repo copy is named after the catalogue id - the identity that does not move, because it
    comes from a marker inside the binary rather than from the label on it. The console matches a
    request by stem, so the page can still ask for it by the owner's name.

    Returns (wanted, skipped): `skipped` lists "<platform>/<name>" for payloads in the folder that no
    bundle header embeds.
    """
    cat = {}
    for it in _catalog_items():
        if it.get("kind") == "payload" and it.get("file"):
            cat[(it["platform"], it["file"])] = it["id"]
    out, skipped = [], []
    for plat in ("PS4", "PS5"):
        base = os.path.join(src, "Payloads", plat)
        if not os.path.isdir(base):
            continue
        emb = embedded_names(plat)
        for dp, _dn, fn in os.walk(base):
            for f in sorted(fn):
                if not f.lower().endswith(".elf") or f in OURS:
                    continue
                ident = cat.get((plat, f)) or os.path.splitext(f)[0]
                if emb is not None and (ident + ".elf") not in emb:
                    skipped.append("%s/%s" % (plat, ident + ".elf"))
                    continue
                out.append((plat, ident + ".elf", os.path.join(dp, f)))
    return sorted(out), sorted(skipped)


def _c_str(s):
    s = str(s or "")
    if any(ord(c) < 0x20 or ord(c) > 0x7e for c in s):
        return None                                # not something a C literal should carry
    return s.replace("\\", "\\\\").replace("\"", "\\\"")


def versions_header(plat):
    """The text of payload_versions.h for one console, or None when its bundle cannot be read.

    One row per bundle row whose embedded bytes the catalogue knows: the repo copy's sha256 is
    matched against that console's catalogued payloads, and the row is written only when exactly
    one version answers. Our own installer, which the catalogue does not list, has no row.
    """
    rows = bundle_rows(plat)
    if rows is None:
        return None
    by_sha = {}
    for it in _catalog_items():
        if it.get("kind") != "payload" or str(it.get("platform") or "").upper() != plat:
            continue
        if not it.get("sha256") or not it.get("version"):
            continue
        by_sha.setdefault(str(it["sha256"]).lower(), set()).add(str(it["version"]))
    onconsole = os.path.dirname(BUNDLE[plat])
    lines = []
    seen = set()
    for fname, rel in rows:
        if fname in seen:
            continue
        p = os.path.join(onconsole, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            continue
        vers = by_sha.get(sha(p)) or set()
        if len(vers) != 1:
            continue
        v, f = _c_str(next(iter(vers))), _c_str(fname)
        if not v or not f:
            continue
        seen.add(fname)
        lines.append('  { "%s", "%s" },' % (f, v))
    if not lines:
        # C99 has no empty initialiser. A row no file can be called keeps the table well-formed
        # and changes nothing: every lookup is by file name, and none is "".
        lines.append('  { "", "" },')
    return ("/* generated by tools/sync_payload_bins.py from the catalogue - do not edit */\n"
            "static const struct { const char *file; const char *version; } PAYLOAD_VERSIONS[] = {\n"
            + "\n".join(lines) + "\n"
            "};\n"
            "#define PAYLOAD_VERSIONS_COUNT ((int)(sizeof(PAYLOAD_VERSIONS)/sizeof(PAYLOAD_VERSIONS[0])))\n")


def sync_headers(check):
    """Write (or with `check`, compare) both payload_versions.h. Returns the list of stale ones."""
    stale = []
    for plat in ("PS5", "PS4"):
        text = versions_header(plat)
        if text is None:
            stale.append("%s: %s could not be read" % (plat, os.path.relpath(BUNDLE[plat], ROOT)))
            continue
        path = VERSIONS_H[plat]
        try:
            with io.open(path, encoding="utf-8", newline="") as f:
                have = f.read()
        except Exception:
            have = None
        if have == text:
            continue
        if check:
            stale.append(os.path.relpath(path, ROOT))
        else:
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print("   wrote %s" % os.path.relpath(path, ROOT))
    return stale


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.environ.get("PMS_PAYLOAD_SRC", DEFAULT_SRC))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    stale, copied, items, skipped = [], [], [], []
    if not os.path.isdir(a.src):
        # NOT A FAILURE ON A MACHINE THAT NEVER HAD THE FOLDER. The repo carries the bytes; this
        # tool only refreshes them. A build on another PC must still work - and the versions
        # header is derived from the repo alone, so it is still written and checked below.
        print("sync_payload_bins: source folder not here (%s) - no payloads to copy" % a.src)
    else:
        items, skipped = wanted(a.src)
        if not items:
            print("sync_payload_bins: no payload ELFs under %s" % a.src)
            return 1
        for plat, name, src in items:
            d = DEST[plat]
            if not os.path.isdir(d):
                os.makedirs(d)
            dst = os.path.join(d, name)
            same = os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src) \
                and sha(dst) == sha(src)
            if same:
                continue
            if a.check:
                stale.append("%s/%s" % (plat, name))
            else:
                shutil.copy2(src, dst)
                copied.append("%s/%s <- %s (%d bytes)"
                              % (plat, name, os.path.basename(src), os.path.getsize(dst)))
        for s in skipped:
            print("   not embedded, not copied: %s (no row in its payload bundle header)" % s)

    # After the copy, so the header describes the bytes the build will actually embed.
    hstale = sync_headers(a.check)

    if a.check:
        if stale or hstale:
            if stale:
                print("sync_payload_bins: FAIL - the repo's copies are not the owner's:")
                for s in stale:
                    print("   %s" % s)
            if hstale:
                print("sync_payload_bins: FAIL - the embedded payloads' versions are out of date:")
                for s in hstale:
                    print("   %s" % s)
            print("  refresh them: python tools/sync_payload_bins.py")
            return 1
        print("sync_payload_bins: current (%d payload(s), versions header in step)" % len(items))
        return 0

    if hstale:
        for s in hstale:
            print("sync_payload_bins: FAIL - %s" % s)
        return 1
    for c in copied:
        print("   copied %s" % c)
    print("sync_payload_bins: %d payload(s), %d refreshed" % (len(items), len(copied)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
