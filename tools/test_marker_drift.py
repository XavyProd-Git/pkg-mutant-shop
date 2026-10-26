# -*- coding: utf-8 -*-
"""Does each payload's newest release still carry the marker the catalogue knows it by? (F3)

    python tools/test_marker_drift.py              # every catalogue payload with a marker
    python tools/test_marker_drift.py --only ps4mount,ps5-linux-loader
    python tools/test_marker_drift.py --list       # what would be checked, no network

NETWORK, GET ONLY, so it is NOT in ready_check --offline. Run it before every publish, beside
`sync_payload_bins.py --learn`.

WHY. A payload is identified by a marker read INSIDE its bytes - the file name tells nothing, a
release can carry several ELFs - and the download lane refuses a file without it. When a project
changes its build, the owner meets that refusal first ("not the file that was asked for", the PS5
Linux loader, 3.99.4). This finds it before he does: for each entry it reads the newest release the
app itself would pick (payloads.upstream_lanes + pick_asset, the walk-back included), downloads
that asset into a fresh temporary folder - never the owner's folder - and looks for the marker
with the download lane's own reader.

A release the app cannot read (rate limit, no network) is reported as not checked and does not
fail the run; a marker that is missing from the asset the app would take does.
"""
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "companion"))
import payloads as P                                               # noqa: E402

CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")


def entries(only=None):
    """(id, platform, item) for every catalogue payload that names a marker and an upstream."""
    cur = json.load(io.open(CURATED, encoding="utf-8"))
    out = []
    rows = []
    # EVERY PAYLOAD ENTRY, not only the ones the Get drawer offers: the bundled ones (ftpsrv,
    # kstuff, ShadowMountPlus...) are updated through the same lane and refused the same way.
    for key, c in (cur.get("payloads") or {}).items():
        if not isinstance(c, dict) or key.startswith("_"):
            continue
        plats = c.get("platforms") if isinstance(c.get("platforms"), (list, tuple)) else [
            c.get("platform")]
        for plat in plats:
            it = P._offer_row("payload", key, c, str(plat or "").upper(), [])
            if it is not None:
                rows.append(it)
    for it in rows:
        if it.get("kind") != "payload" or not it.get("marker"):
            continue
        if not (it.get("repo") or P.source_key(it)) or it.get("source_only"):
            continue
        if only and it.get("id") not in only:
            continue
        out.append((it.get("id"), it.get("platform"), it))
    return out


def main():
    args = sys.argv[1:]
    only = None
    if "--only" in args:
        only = set(str(args[args.index("--only") + 1]).split(","))
    todo = entries(only)
    if "--list" in args:
        for ident, plat, it in todo:
            print("  %-28s %s  %-36s %s" % (ident, plat, it.get("repo") or P.source_key(it),
                                            it.get("marker")))
        print("test_marker_drift: %d entr%s would be checked" % (len(todo),
                                                                "y" if len(todo) == 1 else "ies"))
        return 0
    if not todo:
        print("test_marker_drift: FAIL - no catalogue payload has a marker to check")
        return 1
    tok = os.environ.get("GITHUB_TOKEN", "")
    drift, unchecked, good = [], [], []
    seen = set()
    for ident, plat, it in todo:
        rel, _tried = P.upstream_lanes(it, force=False, token=tok, max_age=3600)
        if rel.get("error"):
            unchecked.append("%s %s: %s" % (ident, plat, rel.get("error_code") or rel.get("error")))
            continue
        a = P.pick_asset(rel, it)
        if not a:
            drift.append("%s %s: release %s has no file this entry picks" % (ident, plat,
                                                                             rel.get("tag")))
            continue
        key = (a.get("url"), it.get("marker"))
        if key in seen:
            continue
        seen.add(key)
        wd = tempfile.mkdtemp(prefix="pms-drift-")
        try:
            part = os.path.join(wd, os.path.basename(str(a.get("name") or "asset")) + ".part")
            ok, got, info = P.fetch_file(a.get("url"), part, headers={"User-Agent": "PKG-MUTANT-SHOP"},
                                         expect_size=int(a.get("size") or 0),
                                         digest=str(a.get("digest") or ""), name=a.get("name") or "",
                                         stall=60)
            if not ok:
                unchecked.append("%s %s: %s could not be fetched (%s)" % (
                    ident, plat, a.get("name"), info.get("code") or "?"))
                continue
            if P._marker_in(part, it["marker"]):
                good.append("%s %s %s (%s)" % (ident, plat, rel.get("tag"), a.get("name")))
            else:
                drift.append("%s %s: %s %s does not carry the marker %r - update the catalogue "
                             "entry" % (ident, plat, rel.get("tag"), a.get("name"), it["marker"]))
        finally:
            shutil.rmtree(wd, ignore_errors=True)
    for g in good:
        print("  ok     " + g)
    for u in unchecked:
        print("  ?      " + u)
    for d in drift:
        print("  DRIFT  " + d)
    print("test_marker_drift: %s (%d checked, %d not reachable, %d drifted)"
          % ("FAIL" if drift else "OK", len(good) + len(drift), len(unchecked), len(drift)))
    return 1 if drift else 0


if __name__ == "__main__":
    sys.exit(main())
