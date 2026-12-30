# -*- coding: utf-8 -*-
"""Is each payload's newest release still the file the catalogue knows? (F3, CONTRACT E2)

    python tools/test_marker_drift.py              # every catalogue payload with a marker, and the
                                                   # release every other download would take
    python tools/test_marker_drift.py --only ps4mount,ps5-linux-loader
    python tools/test_marker_drift.py --list       # what would be checked, no network

NETWORK, GET ONLY, so it is NOT in ready_check --offline. Run it before every publish, beside
`sync_payload_bins.py --learn`. What it decides about a file it was handed (judge()) is held offline
by tools/test_payload_tools.py, group drift.

WHY. A payload is identified by a marker read INSIDE its bytes - the file name tells nothing, a
release can carry several ELFs - and the download lane refuses a file without it. When a project
changes its build, whoever updates that payload first meets the refusal ("not the file that was asked
for", the PS5 Linux loader, 3.99.4). This finds it before that: for each entry it reads the newest
release the app itself would pick (payloads.upstream_lanes + pick_asset, the walk-back included),
downloads that asset into a fresh temporary folder - never a payloads folder - and asks four things:

  marker    the entry's marker is in it, by the download lane's own reader
  identity  the file is identified as THIS entry, with every other payload's marker looked for too
            (4.0.0): a project built from another one carries its strings - PSWloader and PS5 Bazzite
            Deck carry the PS5 Linux loader's marker - and a marker found where it should not be
            turns one item into another, or into nothing. payloads.identify_elf() answers, and the
            file says which markers it holds. When only a marker's LENGTH tells two entries apart, that
            is a drift as well: the more specific one needs an `overrides` edge.
  version   when the entry reads its version out of the file (`ver_re`), it reads one (4.0.0): the
            WebKit installer moved the folder its version was read from in 0.8.0, its marker stayed,
            and every new copy had no version
  number    ...and that version has the release's own numbers, or an installed copy would be called
            older than the release it came from for ever

And of EVERY entry the app downloads, payload or app, with no file fetched:

  test build  the release it would take is a pre-release although the project has a full release with
            this entry's file: an Update would put an untested build over a working one, and a nightly's
            date even ranks above every version after it (OnionHEN's nightly-2026-12-02 over v0.9.0,
            Playden's betas). `stable_only` is what such an entry needs. A project that has only ever
            published pre-releases is taken as it is, and so is the very pre-release an entry's `fw_upto`
            names (4.0.3): the release its firmware facts were verified against was read on purpose - ftpsrv's
            1.16.2-ng is the only build for PS5 14.24 to 14.42 beside the full 1.16.1-ng. A newer one is asked
            about again.

Our own program is asked for its marker and its version only: its builds carry the whole catalogue,
so every marker is in them, and they are identified by their names.

A release the app cannot read (rate limit, no network) is reported as not checked and does not
fail the run; a drift does.
"""
import io
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# companion code is imported next: in test mode, before the import (its temporary config comes with it)
os.environ["PMS_TEST_MODE"] = "1"
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "companion"))
import payloads as P                                               # noqa: E402
import sync_payload_bins as S                                      # noqa: E402  (what each console carries)

CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")


def _curated(group):
    with io.open(CURATED, encoding="utf-8") as f:
        table = json.load(f).get(group)
    return dict((k, c) for k, c in (table or {}).items() if isinstance(c, dict) and not k.startswith("_"))


def curated_payloads():
    """The payloads table of curated.json."""
    return _curated("payloads")


def curated_apps():
    """The homebrews table of curated.json."""
    return _curated("homebrews")


def consoles_of(key, c, pays):
    """The consoles this payload is for: the ones its entry names, else - an entry that names none serves
    whichever console is given it - the ones whose build carries it or is offered it, else both."""
    named = c.get("platforms") if isinstance(c.get("platforms"), (list, tuple)) else [c.get("platform")]
    named = [str(x or "").upper() for x in named if x]
    if named:
        return named
    here = [p for p in ("PS5", "PS4")
            if key in [S._entry_key(r, pays) for r in S._curated_rows(p, {"payloads": pays})
                       if r.get("kind") == "payload"]]
    return here or ["PS5", "PS4"]


def entries(only=None, pays=None):
    """(id, platform, item) for every catalogue payload that names a marker and an upstream."""
    out = []
    rows = []
    pays = curated_payloads() if pays is None else pays
    # EVERY PAYLOAD ENTRY, not only the ones the Get drawer offers: the bundled ones (ftpsrv,
    # kstuff, ShadowMountPlus...) are updated through the same lane and refused the same way. Most of
    # those name no platform, and an entry was only made for the one it names until 4.0.0 - so the
    # WebKit installer, whose version stopped being readable, was never asked.
    # (Not one another project took the place of: the app downloads it no more.)
    for key, c in pays.items():
        for plat in ([] if c.get("retired") else consoles_of(key, c, pays)):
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


def downloads(only=None, pays=None, apps=None):
    """(id, platform, item) for every entry the app can download from a release: payloads and apps, on each
    console they are for - not our own program, and nothing source-only or without an upstream."""
    out = []
    pays = curated_payloads() if pays is None else pays
    apps = curated_apps() if apps is None else apps
    for kind, table in (("payload", pays), ("homebrew", apps)):
        for key, c in table.items():
            for plat in ([] if c.get("retired") else consoles_of(key, c, pays) if kind == "payload"
                         else c.get("platforms") or [c.get("platform")]):
                it = P._offer_row(kind, key, c, str(plat or "").upper(), [])
                if (it is None or it.get("ours") or c.get("ours") or it.get("source_only")
                        or not (it.get("repo") or P.source_key(it))):
                    continue
                if only and key not in only and it.get("id") not in only:
                    continue
                out.append((it.get("id"), it.get("platform"), it))
    return out


def _tag_word(s):
    """A release name as two spellings of one compare: trimmed, in lower case, without a leading "v"."""
    return str(s or "").strip().lower().lstrip("v")


def read_on_purpose(tag, it):
    """Is `tag` the release this entry's firmware facts were verified against - its `fw_upto` (4.0.3)? Such a
    pre-release was taken by choice: the catalogue names that very release."""
    up = _tag_word((it or {}).get("fw_upto"))
    return bool(up) and _tag_word(tag) == up


def test_build(rel, it):
    """Does the app take a test build of a project that has a full release with this entry's file? The
    sentence that says so, "" when not, None when the full release could not be read. The pre-release the
    entry's fw_upto names is no test build taken by accident (read_on_purpose)."""
    if not rel.get("prerelease") or not P.pick_asset(rel, it):
        return ""
    if read_on_purpose(rel.get("tag"), it):
        return ""
    try:
        full = P.stable_release(rel, it.get("repo") or "")
    except Exception:
        return None
    if full.get("error") or not P.pick_asset(full, it):
        return ""
    return ("is a test build (a pre-release), and the full release %s has this entry's file - the entry needs "
            "`stable_only`" % full.get("tag"))


def markers_in(path, plat, pays):
    """[entry ids] whose marker is in this file, of the entries that serve this console."""
    with io.open(path, "rb") as f:
        blob = f.read()
    return [k for k, c in sorted(pays.items())
            if c.get("marker") and P.curated_serves(c, plat)
            and str(c["marker"]).encode("utf-8", "replace") in blob]


def told_by_length(hits, pays):
    """The entries left when every `overrides` edge between them is used - more than one: only the
    length of their markers says which of them the file is."""
    beaten = set(o for h in hits for o in (pays[h].get("overrides") or []) if o in hits and o != h)
    return [h for h in hits if h not in beaten]


def judge(path, key, plat, tag, pays):
    """What is wrong with the newest release's file of one entry, a sentence each; [] when nothing is."""
    c = pays[key]
    if not P._marker_in(path, c["marker"]):
        return ["does not carry the marker %r - update the catalogue entry" % c["marker"]]
    out = []
    rx = c.get("ver_re")
    ver = ""
    if c.get("ours"):
        if rx:
            with io.open(path, "rb") as f:
                m = re.search(rx.encode("utf-8", "replace"), f.read())
            ver = m.group(1).decode("ascii", "replace") if m else ""
    else:
        hits = markers_in(path, plat, pays)
        got, ver, _how = P.identify_elf(path, pays, plat)
        if got != key:
            out.append("is identified as %s - it carries the marker of %s; the more specific entry needs "
                       "`overrides`, or a marker of its own" % (got or "nothing", " and ".join(hits)))
            return out
        left = told_by_length(hits, pays)
        if len(left) > 1:
            out.append("is told from %s by nothing but the length of its marker - give the more specific "
                       "entry an `overrides` edge" % " and ".join(h for h in left if h != key))
    if rx and not ver:
        out.append("has no version its ver_re reads (%s) - update the catalogue entry" % rx)
    elif rx:
        a, b = P.version_core(ver), P.version_core(tag)
        if a and b and P._strip_zeros(a) != P._strip_zeros(b):
            out.append("says version %s inside, and its release is %s - an installed copy would never be "
                       "called current" % (ver, tag))
    return out


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    only = None
    if "--only" in args:
        only = set(str(args[args.index("--only") + 1]).split(","))
    pays = curated_payloads()
    todo = entries(only, pays)
    if "--list" in args:
        for ident, plat, it in todo:
            print("  %-28s %s  %-36s %-40s %s" % (ident, plat, it.get("repo") or P.source_key(it),
                                                  it.get("marker"), pays[ident].get("ver_re") or "-"))
        seen = set((i, p) for i, p, _it in todo)
        for ident, plat, it in downloads(only, pays):
            if (ident, plat) not in seen:
                print("  %-28s %s  %-36s (its release only)" % (ident, plat, it.get("repo") or P.source_key(it)))
        print("test_marker_drift: %d entr%s would be checked" % (len(todo),
                                                                "y" if len(todo) == 1 else "ies"))
        return 0
    takes = downloads(only, pays)
    if not todo and not takes:
        print("test_marker_drift: FAIL - no catalogue payload has a marker to check")
        return 1
    tok = os.environ.get("GITHUB_TOKEN", "")
    drift, unchecked, good = [], [], []
    checked = 0
    seen = set()
    asked = {}
    for ident, plat, it in todo:
        rel, _tried = P.upstream_lanes(it, force=False, token=tok, max_age=3600)
        asked[(ident, plat)] = rel
        if rel.get("error"):
            unchecked.append("%s %s: %s" % (ident, plat, rel.get("error_code") or rel.get("error")))
            continue
        a = P.pick_asset(rel, it)
        if not a:
            checked += 1
            drift.append("%s %s: release %s has no file this entry picks" % (ident, plat,
                                                                             rel.get("tag")))
            continue
        # ONE FILE IS JUDGED ONCE PER ENTRY AND CONSOLE: the same bytes answer for both consoles of one
        # entry, but the entries a PS4 copy is told apart from are not the PS5's.
        key = (a.get("url"), ident, plat)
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
            checked += 1
            bad = judge(part, ident, plat, rel.get("tag") or "", pays)
            if not bad:
                good.append("%s %s %s (%s)" % (ident, plat, rel.get("tag"), a.get("name")))
            for b in bad:
                drift.append("%s %s: %s %s %s" % (ident, plat, rel.get("tag"), a.get("name"), b))
        finally:
            shutil.rmtree(wd, ignore_errors=True)
    for ident, plat, it in takes:
        rel = asked.get((ident, plat))
        first = rel is None
        if first:
            rel, _tried = P.upstream_lanes(it, force=False, token=tok, max_age=3600)
        why = rel.get("error_code") or rel.get("error")
        if why:
            if first:
                unchecked.append("%s %s: %s" % (ident, plat, why))
            continue
        bad = test_build(rel, it)
        if bad is None:
            unchecked.append("%s %s: %s is a pre-release, and the releases behind it could not be read"
                             % (ident, plat, rel.get("tag")))
        elif bad:
            drift.append("%s %s: %s %s" % (ident, plat, rel.get("tag"), bad))
    for g in good:
        print("  ok     " + g)
    for u in unchecked:
        print("  ?      " + u)
    for d in drift:
        print("  DRIFT  " + d)
    print("test_marker_drift: %s (%d checked, %d not reachable, %d drifted)"
          % ("FAIL" if drift else "OK", checked, len(unchecked), len(drift)))
    return 1 if drift else 0


if __name__ == "__main__":
    sys.exit(main())
