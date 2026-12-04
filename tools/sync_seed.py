# -*- coding: utf-8 -*-
"""Keep the seed store in step with the payloads & homebrews folder.

    python tools/sync_seed.py            # copy what differs, report what changed
    python tools/sync_seed.py --check    # fail if anything differs, copy nothing
    python tools/sync_seed.py --src=DIR  # read another payloads folder

WHICH FOLDER (4.0.0, CONTRACT C7): the one resolver every tool asks, payloads.default_source_root()
(PMS_PAYLOAD_SRC; else <system drive>\\Mutant Shop once it holds Payloads or Homebrews; else the
3.99.5 "Mutant Payloads & HomeBrews" folder while it is there), unless --src= names one; the
catalogue's paths are relative, so they are found the same way under either name. The folder read
is printed first. NO SILENT PASS: a folder that is not on this PC while the catalogue lists files
from it (have:true), or a carried file the catalogue says the folder holds and it does not, is a
failure that says what to do - nothing is copied or removed when the folder is missing.

WHAT A SEED IS. One catalogue entry has no download address anywhere - no project page, no release,
no mirror - so there is nothing for a PC to fetch it from. The catalogue marks such an entry
`bundled: seed/<PLAT>/<id>.pkg`, and the app looks for that file in a `seed` folder BESIDE THE EXE
(companion/payloads.py seed_roots). Found, the tile offers Install and the file is copied into the
user's own payloads folder first; not found, the tile says the file is not on this PC, which is the
truth.

WHERE IT LIVES, AND WHERE IT DOES NOT. assets/payloads/seed/ is the staging copy and it is
gitignored: these are somebody else's packages, and THIRD-PARTY-NOTICES.md says in so many words
that no homebrew package is redistributed by this project. tools/ship.py carries the folder to the
Desktop beside the exe, which is the build machine and its user's copy. It is not added to the
release zip and it is not uploaded - putting a package on GitHub is a decision about somebody
else's work, and it is a person's to make, not a build script's.

The name in the store is the catalogue id, for the reason tools/sync_payload_bins.py gives: a
file's own name changes when the file is replaced and the id does not.
"""
import hashlib
import io
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STORE = os.path.join(ROOT, "assets", "payloads", "seed")
CATALOG = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")

sys.path.insert(0, os.path.join(ROOT, "companion"))
import payloads as P        # noqa: E402  (the one resolver of the payloads folder lives there)

WHAT_TO_DO = ("Put the folder back, or point PMS_PAYLOAD_SRC (or --src=) at the folder that holds "
              "Payloads and Homebrews.")


def source_folder(given=None):
    """(the payloads folder to read, why that one). `given` is --src=; else the one resolver,
    payloads.default_source_root() (CONTRACT C7) - never a folder name of this tool's own."""
    if given:
        return os.path.normpath(given), "--src"
    why = ("PMS_PAYLOAD_SRC" if (os.environ.get("PMS_PAYLOAD_SRC") or "").strip()
           else "this PC's payloads folder")
    return P.default_source_root(), why


def catalog_items():
    try:
        with io.open(CATALOG, encoding="utf-8") as f:
            return json.load(f).get("items") or []
    except (OSError, ValueError, AttributeError):
        return []


def sha(p):
    h = hashlib.sha256()
    with io.open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def wanted():
    """[(store-relative path, payloads-folder-relative path, recorded sha256, title)]"""
    out = []
    for it in catalog_items():
        if not isinstance(it, dict):
            continue
        rel = str(it.get("bundled") or "").replace("\\", "/")
        if not rel.startswith("seed/") or ".." in rel.split("/"):
            continue
        out.append((rel[len("seed/"):], str(it.get("path") or ""), str(it.get("sha256") or ""),
                    str(it.get("title") or it.get("id") or "")))
    return sorted(set(out))


def stored():
    """Every file in the store, as store-relative forward-slash paths."""
    out = []
    for dp, _dn, fn in os.walk(STORE):
        for f in fn:
            out.append(os.path.relpath(os.path.join(dp, f), STORE).replace("\\", "/"))
    return sorted(out)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    check = "--check" in argv
    given = ""
    for a in argv:
        if a.startswith("--src="):
            given = a.split("=", 1)[1]
    src_root, why = source_folder(given)
    print("sync_seed: reading %s (%s)" % (src_root, why))
    items = catalog_items()
    held = set(str(i.get("path") or "") for i in items if isinstance(i, dict) and i.get("have"))
    held.discard("")
    if not os.path.isdir(src_root) and held:
        # NO SILENT PASS (CONTRACT C7): the catalogue lists files that came from a folder this PC
        # does not have, so nothing here can be compared - and nothing is copied or removed.
        print("sync_seed: FAIL - the payloads folder is not on this PC: %s" % src_root)
        print("  %s lists %d file(s) from it (have:true) - the folder it was generated from is not "
              "on this PC; nothing was copied or removed" % (os.path.relpath(CATALOG, ROOT), len(held)))
        print("  " + WHAT_TO_DO)
        return 1
    want = wanted()
    bad = changed = fixable = 0             # fixable: what a run without --check puts right
    for rel, path, digest, title in want:
        dst = os.path.join(STORE, rel.replace("/", os.sep))
        src = os.path.join(src_root, path.replace("/", os.sep)) if path else ""
        if not (src and os.path.isfile(src)):
            if path in held:
                # THE CATALOGUE SAYS THE FOLDER HOLDS IT, AND IT DOES NOT: the catalogue is stale or
                # the file was moved, and either way the store cannot be checked against it.
                print("[MISSING] %-28s the catalogue says %s holds %s, and it is not there - put it "
                      "back, or run tools/gen_payload_catalog.py" % (rel, src_root, path))
                bad += 1
                continue
            # NOT AN ERROR ON A MACHINE THAT NEVER HAD THE FILE: the catalogue does not claim it, the
            # build must work there, and an app with no seed simply does not offer the item. It is
            # one where the store holds a copy the catalogue no longer describes.
            if os.path.isfile(dst) and digest and sha(dst) != digest:
                print("[STALE  ] %-28s the stored copy is not the file the catalogue records"
                      % rel)
                bad += 1
            else:
                print("[absent ] %-28s %s is not in %s - nothing to carry" % (rel, title, src_root))
            continue
        s = sha(src)
        if digest and s != digest:
            print("[DRIFT  ] %-28s the folder's file is not the one the catalogue records - "
                  "run tools/gen_payload_catalog.py first" % rel)
            bad += 1
            continue
        if os.path.isfile(dst) and sha(dst) == s:
            print("[ok     ] %-28s %10d bytes  %s" % (rel, os.path.getsize(dst), s[:12]))
            continue
        if check:
            print("[DIFFERS] %-28s the store does not hold the folder's copy" % rel)
            bad += 1
            fixable += 1
            continue
        folder = os.path.dirname(dst)
        if not os.path.isdir(folder):
            os.makedirs(folder)
        shutil.copy2(src, dst + ".part")
        os.replace(dst + ".part", dst)
        changed += 1
        print("[copied ] %-28s %10d bytes  %s" % (rel, os.path.getsize(dst), s[:12]))
    # A FILE NOBODY ASKS FOR ANY MORE IS NOT CARRIED FOR EVER. An entry that gained a real download
    # address stops being `bundled`, and its 37 MB would otherwise ride along in every copy.
    keep = set(rel for rel, _p, _d, _t in want)
    for rel in stored():
        if rel in keep or rel.endswith(".part"):
            continue
        if check:
            print("[EXTRA  ] %-28s is in the store and no catalogue entry names it" % rel)
            bad += 1
            fixable += 1
        else:
            os.remove(os.path.join(STORE, rel.replace("/", os.sep)))
            changed += 1
            print("[removed] %-28s no catalogue entry names it any more" % rel)
    if bad:
        # WHAT TO DO DEPENDS ON WHAT IS WRONG: a run without --check copies and removes, and that is
        # all it can do - a file that is gone or changed in the folder needs the folder or the
        # catalogue put right first.
        print("\nsync_seed: FAIL - %d file(s) out of step. %s" % (
            bad, "Run it without --check." if fixable == bad else
            "Put the folder's files back, or run tools/gen_payload_catalog.py first."))
        return 1
    print("sync_seed: OK (%d carried file(s)%s)" % (len(want), ", %d changed" % changed
                                                   if changed else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
