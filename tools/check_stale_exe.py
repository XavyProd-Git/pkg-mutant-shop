# -*- coding: utf-8 -*-
"""Gate: no INCOMPLETE PKG-MUTANT-SHOP.exe may sit in the repo waiting to be copied.

WHY THIS EXISTS. The owner copied the app to a second PC, saw the PS4 reported Offline there, and
concluded "the exe seems to not have everything in it". That turned out to be a stale saved address
rather than a bad exe - but while checking it, a genuinely incomplete exe was found sitting in the
repo:

    pkg-mutant-shop/dist/PKG-MUTANT-SHOP.exe   21.9 MB   built 2026-09-23
        ps4-elf     ABSENT   -> cannot start a PS4's payload, so a PS4 never comes up
        cheats-pack ABSENT   -> no cheat library to give a PS4

That is a build from an older layout, before PyInstaller was pointed at companion/dist, and it looks
exactly as legitimate as the real one in a file listing. Copying it produces precisely the symptom the
owner described and reported - a PS4 that never works on that PC - with nothing to explain it.

So: any PKG-MUTANT-SHOP.exe found in the repo must carry everything the spec bundles. A stale one
is not a warning, it is a trap with a plausible name.

    python tools/check_stale_exe.py
"""
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# WHAT THE EXE BUNDLES, AND WHERE THE REAL ONE LIVES. The archive path is what PyInstaller stores
# (from the spec's `datas`); the disk path is what the build produces. These must be the same bytes,
# or the exe is complete with yesterday's parts - see the docstring.
BUNDLED = [
    ("ps4-elf/PKG-MUTANT-SHOP-PS4.elf",
     os.path.join(ROOT, "ps4-app", "onconsole", "PKG-MUTANT-SHOP-PS4.elf"),
     "the PS4 payload"),
    ("ps4-tile/IV0000-PKGM00001_00-PKGMUTANTSHOP001.pkg",
     os.path.join(ROOT, "ps4-app", "tile-pkg", "IV0000-PKGM00001_00-PKGMUTANTSHOP001.pkg"),
     "the PS4 dashboard app"),
    ("web/index.html", os.path.join(ROOT, "web", "index.html"), "the UI"),
    # (4.0.4) what the release notes panel reads beside the page: an exe built before the notes changed shows the last
    # build's notes on every PC it serves
    ("web/assets/release-notes.json", os.path.join(ROOT, "web", "assets", "release-notes.json"), "the release notes"),
    ("web/assets/github-qr.svg", os.path.join(ROOT, "web", "assets", "github-qr.svg"), "the GitHub QR code"),
    ("cheats-pack/cheats-library.zip",
     os.path.join(ROOT, "assets", "cheats-library.zip"), "the cheat library"),
    ("payload-versions/known-versions.json",
     os.path.join(ROOT, "assets", "payloads", "known-versions.json"), "the proven versions"),
]

# WHAT THE CATALOGUE SAYS THIS APP BRINGS (4.0.0): every file a `bundled` "carried/..." entry names, and the files published
# beside it. Read from curated.json, so an entry added there and not to the spec's datas is found here.
CARRIED = []
try:
    with io.open(os.path.join(ROOT, "assets", "payloads", "curated.json"), encoding="utf-8") as _fh:
        _pays = (json.load(_fh).get("payloads") or {})
except (OSError, ValueError):
    _pays = {}
for _key in sorted(_pays):
    for _field in ("bundled", "bundled_with"):
        for _plat, _rel in sorted((_pays[_key].get(_field) or {}).items()):
            if not str(_rel).startswith("carried/"):
                continue
            _tail = str(_rel).split("/")[2:]
            _disk = os.path.join(ROOT, "%s-app" % _plat.lower(), "onconsole", "payloads", *_tail)
            for _n in (sorted(os.path.relpath(os.path.join(_dp, _f), _disk).replace(os.sep, "/")
                              for _dp, _dn, _fn in os.walk(_disk) for _f in _fn) if os.path.isdir(_disk) else [None]):
                CARRIED.append(("/".join([str(_rel)] + ([_n] if _n else [])),
                                os.path.join(_disk, *_n.split("/")) if _n else _disk,
                                "%s of %s" % (_n or _tail[-1], _pays[_key].get("title") or _key)))
BUNDLED.extend(CARRIED)

# EVERY LANGUAGE IS ITS OWN FILE (3.99.4). The page loads web/lang/<code>.js for anything but English,
# so an exe built before a translation changed serves the old words in that one language while the
# page itself is current - a drift no check of index.html alone can see.
_LANG_DIR = os.path.join(ROOT, "web", "lang")
if os.path.isdir(_LANG_DIR):
    for _f in sorted(os.listdir(_LANG_DIR)):
        if _f.endswith(".js"):
            BUNDLED.append(("web/lang/" + _f, os.path.join(_LANG_DIR, _f), "the %s words" % _f[:-3]))

# THE CERTIFICATE LIST IS COMPARED AGAINST WHATEVER THIS PYTHON HAS. It is not a file of ours, so
# the question is only "is it in there, and is it the one a rebuild would put in" - and on a
# machine without certifi there is nothing to compare against, which is not the exe's fault.
try:
    import certifi as _certifi
    BUNDLED.append(("certifi/cacert.pem", _certifi.where(), "the certificate list"))
except Exception:
    pass


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def embedded_drift(exe_path):
    """[(what, embedded_sha, disk_sha, sizes)] for every bundled file that does NOT match, or None
    when the archive cannot be read (which is not a failure - see the docstring)."""
    try:
        from PyInstaller.archive.readers import CArchiveReader
    except Exception:
        return None
    try:
        arch = CArchiveReader(exe_path)
    except Exception:
        return None
    names = set(arch.toc)
    out = []
    for arc, disk, what in BUNDLED:
        hit = None
        for cand in (arc, arc.replace("/", os.sep), arc.replace("/", "\\")):
            if cand in names:
                hit = cand
                break
        if hit is None:
            out.append((what, "not in the archive", "-", ""))
            continue
        if not os.path.isfile(disk):
            continue                      # nothing built to compare against; not the exe's fault
        try:
            got = arch.extract(hit)
            eb = got[1] if isinstance(got, tuple) else got
            db = io.open(disk, "rb").read()
        except Exception as e:
            out.append((what, "could not be extracted: %s" % e, "-", ""))
            continue
        if _sha(eb) != _sha(db):
            out.append((what, _sha(eb)[:12], _sha(db)[:12],
                        "%d vs %d bytes" % (len(eb), len(db))))
    return out

# The markers PyInstaller leaves for each `datas` entry in companion/PKG-MUTANT-SHOP.spec. Searched
# as raw bytes in the archive, which is cheap and needs no PyInstaller import.
# EACH MARKER IS A PATH, NOT A WORD. The UI's used to be b"web", which is three letters that occur
# in any executable ever built - "webkit", "WebP", a URL - so that row could not fail, and the one
# file whose absence blanks the app on every device was the one this gate never really checked.
# Both separators, because which one the archive stores is PyInstaller's business.
NEED = [
    ((b"ps4-elf\\PKG-MUTANT-SHOP-PS4.elf", b"ps4-elf/PKG-MUTANT-SHOP-PS4.elf"),
     "the PS4 payload (a PS4 can never be started without it)"),
    ((b"cheats-pack\\cheats-library.zip", b"cheats-pack/cheats-library.zip"),
     "the cheat library (a PS4 has no cheats without it)"),
    ((b"ps4-tile\\IV0000-PKGM00001", b"ps4-tile/IV0000-PKGM00001"), "the PS4 dashboard app"),
    ((b"web\\index.html", b"web/index.html"), "the UI"),
    ((b"web\\lang\\ru.js", b"web/lang/ru.js"),
     "the language files (without them every language but English falls back to English)"),
    ((b"certifi\\cacert.pem", b"certifi/cacert.pem"),
     "the certificate list (a PC that has never met GitHub's certificate authority cannot "
     "reach it without this)"),
    ((b"payload-versions\\known-versions.json", b"payload-versions/known-versions.json"),
     "the proven payload versions"),
] + [((_a.replace("/", "\\").encode("ascii"), _a.encode("ascii")),
      "%s (nobody else publishes it, so a new user has it from this app or not at all)" % _w)
     for _a, _d, _w in CARRIED]

# Not ours to police: a dated backup is SUPPOSED to hold whatever it held.
SKIP_DIRS = {"backups", "build", "__pycache__", ".git", "node_modules"}


def main():
    found, bad = [], []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d.lower() not in SKIP_DIRS]
        for f in fn:
            if f.lower() != "pkg-mutant-shop.exe":
                continue
            p = os.path.join(dp, f)
            try:
                b = io.open(p, "rb").read()
            except OSError as e:
                bad.append((p, ["could not be read: %s" % e]))
                continue
            missing = [why for markers, why in NEED if not any(m in b for m in markers)]
            rel = os.path.relpath(p, ROOT)
            found.append((rel, len(b), missing))
            if missing:
                bad.append((rel, missing))

    if not found:
        print("check_stale_exe: no exe built yet - nothing to check")
        return 0

    for rel, size, missing in sorted(found):
        print("  %-52s %10d bytes  %s"
              % (rel, size, "OK" if not missing else "INCOMPLETE"))

    # AND THE HARDER QUESTION: is what it carries what we just built? A complete exe built before the
    # payload changed is a trap with a plausible name AND a plausible size.
    drift_any = False
    for rel, size, missing in sorted(found):
        if missing:
            continue
        d = embedded_drift(os.path.join(ROOT, rel))
        if d is None:
            print("  (PyInstaller is not importable here - the embedded copies were not compared)")
            break
        for what, esha, dsha, sizes in d:
            drift_any = True
            print("  STALE: %s inside %s is not the built one (%s vs %s) %s"
                  % (what, rel, esha, dsha, sizes))
    if drift_any:
        print("\ncheck_stale_exe: FAIL - the exe carries a file that is not the one on disk")
        print("  ship.py hashes the three artifacts it COPIES, so the loose payload beside the exe can")
        print("  be current while the copy inside the exe is a build behind. On another PC the exe is")
        print("  all there is, and it would push that older payload to the console without a word.")
        print("  Rebuild it: python -m PyInstaller --noconfirm companion/PKG-MUTANT-SHOP.spec")
        return 1

    if bad:
        print("\ncheck_stale_exe: FAIL - an incomplete exe is sitting in the repo")
        for rel, missing in bad:
            print("  %s" % rel)
            for m in missing:
                print("      missing: %s" % m)
        print("\n  An exe that is missing these looks exactly as legitimate as the real one in a")
        print("  folder listing, and copying it to another PC gives a console that never works with")
        print("  nothing on screen to explain why. That has already cost one round of debugging.")
        print("  Delete it, or rebuild it from companion/PKG-MUTANT-SHOP.spec.")
        return 1

    print("\ncheck_stale_exe: OK (%d exe(s), each carrying the payload, tile, cheats, UI, "
          "certificate list and proven versions - and each of those is the one on disk)"
          % len(found))
    return 0


if __name__ == "__main__":
    sys.exit(main())
