# -*- coding: utf-8 -*-
"""Copy the owner's payload ELFs into the two places the builds .incbin them from, and write down
which release each embedded copy is.

    python tools/sync_payload_bins.py            # copy what differs, rewrite payload_versions.h
    python tools/sync_payload_bins.py --check    # fail if anything differs, change nothing
    python tools/sync_payload_bins.py --learn    # NETWORK, GET only: name every release's ELFs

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
version is the catalogue's for the very bytes embedded (matched by sha256), so a version is written
only when the catalogue can vouch for them; "" means "unknown", and the ELF keeps the behaviour it
had before. --check fails when the header on disk is not what this would write.

THREE TABLES SINCE 3.99.5 (CONTRACT F4), because a console names a file BY ITS BYTES and decides
restarts by itself, with no PC and no catalogue to ask:

  PAYLOAD_VERSIONS  {file, version, sha256}   one row per third-party bundle row: the release and
                    the sha256 of the bytes this build embeds (the boot keep rule compares a file's
                    sha with it). Our own installer has no row: the same build that embeds it
                    rebuilds it first, so its sha is not known when this header is written - the
                    console hashes its embedded copy itself.
  PAYLOAD_KNOWN     {stem, sha256, version}   every payload and helper ELF assets/payloads/
                    known-versions.json names (--learn fills it from the releases themselves), plus
                    each bundle row. A sha names one file, so a console holding bytes nobody wrote a
                    note for can still name them - the measured case is a PS4Mount v0.5.1 slot.
  PAYLOAD_POLICY    {stem, proc, jailbreak, helper, game_guard, on_update}   one row per payload
                    stem and helper stem of that console's catalogue, so the console applies the
                    restart rules (CONTRACT C3) to a restart= it is sent, whatever the caller says.
                    on_update is payloads.on_update_of()'s answer: 'r' restart, 's' stage, 'm'
                    manual. A stem with no row is never restarted.
  PAYLOAD_PORTS     {stem, port}   (PS5 only, a fourth table) the TCP port of each payload that
                    names no process of its own: Payload Manager lists such a payload as
                    "payload.elf" (measured, CONTRACT 0.5.2), so its port is the only evidence the
                    PS5 has that it runs (0.5.3) - OmniPad's 8095. port_rows() says which rows
                    qualify; the PS4 header has no such table (its live rule is its own).

NOT FROM THE BUILD MACHINE'S FOLDER ALONE. The generated catalogue lists the bundled payloads
(ftpsrv, nanodns, kstuff, ShadowMountPlus, Payload Manager, OnionHEN, the WebKit installer) only when
the folder it was generated from holds them, because none of them is offered (`catalog` is not set).
Built from that alone, a PC missing kstuff would ship a PS5 that has no PAYLOAD_POLICY row for it -
and a stem with no row is never restarted - while every gate stayed green. So each table also reads a
row for every payload a bundle header embeds, and for our own program, out of curated.json; and a
bundle row's version is the one known-versions.json proves for its sha256 first, so a console names
those bytes the same way through PAYLOAD_VERSIONS and through PAYLOAD_KNOWN.

C99 has no empty initialiser, so a table with nothing in it carries one row whose every string is
""; every lookup is by a non-empty key and skips it.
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
KNOWN = os.path.join(ROOT, "assets", "payloads", "known-versions.json")
CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")

sys.path.insert(0, os.path.join(ROOT, "companion"))
import payloads as P        # noqa: E402  (the stem rule and the restart policy live there, once)

OURS = ("PKG-MUTANT-SHOP.elf", "PKG-MUTANT-SHOP-PS4.elf")
# OUR OWN BUILD'S PARTS IN A BUNDLE. build-installer-wsl.sh rebuilds pms-installer.elf at the start
# of every PS5 build, after this header was written, so a sha recorded here would describe the
# previous build's installer. It gets no row; the boot keep rule always writes this build's copy.
OWN_PARTS = ("pms-installer.elf",)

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
_SHA_RE = re.compile(r"^[0-9a-f]{64}$")

HEAD = "/* generated by tools/sync_payload_bins.py from the catalogue - do not edit */"
VERSIONS_DECL = ("static const struct { const char *file; const char *version; "
                 "const char *sha256; } PAYLOAD_VERSIONS[] = {")
# THE TWO NEW TABLES ARE MARKED UNUSED ON PURPOSE. -Wall warns about a static const array that
# nothing reads, and a console build that does not read one yet (or no longer reads it) should not
# print a warning nobody acts on. The attribute changes nothing else.
KNOWN_DECL = ("static const struct { const char *stem; const char *sha256; const char *version; } "
              "PAYLOAD_KNOWN[] __attribute__((unused)) = {")
POLICY_DECL = ("static const struct { const char *stem; const char *proc; unsigned char jailbreak, "
               "helper, game_guard; char on_update; } PAYLOAD_POLICY[] __attribute__((unused)) = {")
PORTS_DECL = ("static const struct { const char *stem; int port; } PAYLOAD_PORTS[] "
              "__attribute__((unused)) = {")
# PORTS THAT NAME NO ONE PAYLOAD, never put in PAYLOAD_PORTS whatever a row says: 9020 and 9021 are
# loaders more than one homebrew enabler opens (OnionHEN's onion_elfldr and HyperHEN's own on 9020,
# elfldr on 9021 - CONTRACT A1), 9045 is OmniPad's frame injector, which must never be probed, and
# 9090 is GoldHEN's loader. The console refuses 9045 and 9090 again on its own side.
NEVER_PORTS = (9020, 9021, 9045, 9090)


def _count(name):
    return "#define %s_COUNT ((int)(sizeof(%s)/sizeof(%s[0])))" % (name, name, name)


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


def _curated():
    """curated.json, {} when it cannot be read."""
    try:
        with io.open(CURATED, encoding="utf-8") as f:
            doc = json.load(f)
        return doc if isinstance(doc, dict) else {}
    except Exception:
        return {}


def _known():
    """known-versions.json's table, {} when it cannot be read."""
    try:
        with io.open(KNOWN, encoding="utf-8") as f:
            v = json.load(f).get("versions")
        return v if isinstance(v, dict) else {}
    except Exception:
        return {}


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


def _our_repos(items):
    """The repos our own program is published from - its builds are named by their own string."""
    return {str(i.get("repo") or "").strip().lower() for i in items
            if i.get("ours") and i.get("repo")}


def _plat_of(it):
    return str((it or {}).get("platform") or "").upper()


def version_rows(plat, items=None, kv=None):
    """[(file, version, sha256)] for one console's bundle - None when its header cannot be read.

    ONE NAME PER SHA. The version known-versions.json proves for these exact bytes (the release
    they were published as, by its digest) answers first, so PAYLOAD_VERSIONS and PAYLOAD_KNOWN
    never call one file two things - kstuff was "1.11" in one table and "v1.11" in the other, and
    a console names a file by whichever step answers (CONTRACT A3: two copies with the same sha
    carry the same version). It is also what this build machine's folder cannot take away: the
    catalogue's own version below is only there when the folder held the file.
    """
    rows = bundle_rows(plat)
    if rows is None:
        return None
    items = _catalog_items() if items is None else items
    kv = _known() if kv is None else kv
    by_sha = {}
    for it in items:
        if it.get("kind") != "payload" or _plat_of(it) != plat:
            continue
        if not it.get("sha256") or not it.get("version"):
            continue
        by_sha.setdefault(str(it["sha256"]).lower(), set()).add(str(it["version"]))
    onconsole = os.path.dirname(BUNDLE[plat])
    out, seen = [], set()
    for fname, rel in rows:
        if fname in seen or fname in OWN_PARTS:
            continue
        p = os.path.join(onconsole, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            continue
        h = sha(p)
        v = str((kv.get(h) or {}).get("version") or "") if isinstance(kv.get(h), dict) else ""
        if _c_str(v) is None:
            v = ""
        if not v:
            vers = by_sha.get(h) or set()
            # ONE ANSWER OR NONE. Two catalogue rows naming the same bytes differently is a
            # question, and a console that writes the wrong one over a newer copy at boot is the
            # 3.99.4 bug.
            v = next(iter(vers)) if len(vers) == 1 else ""
        seen.add(fname)
        out.append((fname, v, h))
    return out


def _curated_rows(plat, cur=None):
    """Catalogue-shaped rows, read from curated.json, for what one console is sure to carry.

    Every third-party payload its bundle header embeds (a bundle row's repo copy is named after
    the curated entry, see wanted()), under the file name the console writes it as; our own
    program; and every entry the catalogue OFFERS (catalog:true), exactly as the generator offers
    it. None of these depends on the build machine's folder.
    """
    cur = _curated() if cur is None else cur
    pays = cur.get("payloads") if isinstance(cur.get("payloads"), dict) else {}
    out = []
    for fname, rel in (bundle_rows(plat) or []):
        if fname in OWN_PARTS or not rel.startswith("payloads/"):
            continue
        key = os.path.splitext(os.path.basename(rel))[0]
        c = pays.get(key)
        if not isinstance(c, dict) or not P.curated_serves(c, plat):
            continue
        r = dict((k, c.get(k)) for k in ("repo", "layer", "proc", "game_guard", "on_update",
                                         "same_size", "source_only") if c.get(k) is not None)
        r.update(kind="payload", platform=plat, id=key, file=fname, shape="elf")
        out.append(r)
    for key, c in sorted(pays.items()):
        if isinstance(c, dict) and c.get("ours") and P.curated_serves(c, plat):
            r = dict((k, c.get(k)) for k in ("repo", "on_update") if c.get(k) is not None)
            r.update(kind="payload", platform=plat, id=key, ours=True, shape="elf",
                     file=OURS[1] if plat == "PS4" else OURS[0])
            out.append(r)
    try:
        offers = P.available_items(cur, [])
    except Exception:
        offers = []
    out += [o for o in offers if _plat_of(o) == plat]
    return out


def _sources(plat, items=None, cur=None):
    """The rows one console's tables are built from: the shipped catalogue's, then curated.json's
    (_curated_rows). A stem that both describe must be described alike - policy_rows says so."""
    items = _catalog_items() if items is None else items
    return [i for i in items if _plat_of(i) == plat] + _curated_rows(plat, cur)


def known_rows(plat, items=None, kv=None):
    """[(stem, sha256, version)]: every payload and helper ELF known-versions.json names that this
    console could hold, plus each of its bundle rows. Sorted, one row per sha.

    WHICH CONSOLE A RECORD BELONGS TO is read from the catalogue - the platforms whose rows (or whose
    apps' helpers) come from the record's repo - and then from the asset's own name, which tags the
    console for a project that builds both (ftpsrv-ps4.elf). A record whose repo the catalogue no
    longer lists goes to both: a sha names one file, so a wrong console never matches it.
    """
    items = _catalog_items() if items is None else items
    kv = _known() if kv is None else kv
    cur = _curated()
    both = _sources("PS5", items, cur) + _sources("PS4", items, cur)
    ours = _our_repos(both)
    other = "ps4" if plat == "PS5" else "ps5"
    repo_plats, helper_stem = {}, {}
    for it in both:
        repo = str(it.get("repo") or "").strip().lower()
        if not repo:
            continue
        if it.get("kind") == "payload":
            repo_plats.setdefault(repo, set()).add(_plat_of(it))
        for x in (it.get("extras") or []):
            if not isinstance(x, dict) or str(x.get("ext") or "").lower() != ".elf":
                continue
            repo_plats.setdefault(repo, set()).add(_plat_of(it))
            if x.get("stem"):
                helper_stem[(repo, str(x.get("asset") or "").lower())] = \
                    P.proc_stem(str(x["stem"]) + ".elf")
    out, seen = [], set()
    for h in sorted(kv):
        rec = kv.get(h) or {}
        low_h = str(h).lower()
        asset = str(rec.get("asset") or "")
        low = asset.lower()
        repo = str(rec.get("from") or "").strip().lower()
        ver = str(rec.get("version") or "")
        if not (_SHA_RE.match(low_h) and low.endswith(".elf") and ver) or repo in ours:
            continue
        plats = repo_plats.get(repo)
        if plats and plat not in plats:
            continue
        if P._names_console(low, other) and not P._names_console(low, plat.lower()):
            continue
        stem = ""
        for (r, needle), st in helper_stem.items():
            if r == repo and needle and needle in low:
                stem = st
                break
        stem = stem or P.proc_stem(asset)
        if not stem or low_h in seen:
            continue
        seen.add(low_h)
        out.append((stem, low_h, ver))
    for fname, v, h in (version_rows(plat, items, kv) or []):
        if v and h not in seen:
            seen.add(h)
            out.append((P.proc_stem(fname), h, v))
    out.sort()
    return out


def policy_rows(plat, items=None):
    """[(stem, proc, jailbreak, helper, game_guard, on_update letter)] for one console.

    One row per payload stem (a placed file is not run, so it has none) and per helper stem of the
    console's catalogue, in stem order. Two rows that give one stem two different policies are an
    error in the catalogue, not something to pick between: ValueError.
    """
    src = _sources(plat, items)
    rows = {}

    def put(stem, row):
        if stem in rows and rows[stem] != row:
            raise ValueError("%s: two catalogue rows give the stem %r two restart policies "
                             "(%r and %r)" % (plat, stem, rows[stem], row))
        rows[stem] = row

    for it in src:
        if it.get("kind") != "payload" or _plat_of(it) != plat:
            continue
        if it.get("place") or it.get("shape") == "file":
            continue
        stem = P.item_stem(it)
        if not stem:
            continue
        put(stem, (stem, str(it.get("proc") or ""),
                   1 if str(it.get("layer") or "") == "jailbreak" else 0, 0,
                   1 if it.get("game_guard") else 0, P.on_update_of(it)[0]))
    for it in src:
        if it.get("kind") != "homebrew" or _plat_of(it) != plat:
            continue
        for stem, proc in P.helper_stems(it):
            put(stem, (stem, proc, 0, 1, 0, P.on_update_of({}, helper=True)[0]))
    return [rows[k] for k in sorted(rows)]


def port_rows(plat, items=None):
    """[(stem, port)] for the PS5's PAYLOAD_PORTS, in stem order; [] for any other console.

    A ROW ONLY WHERE A PORT CAN SPEAK FOR ONE PAYLOAD AND NOTHING ELSE CAN. The console's ?stems=
    check reads the process list, and a payload that sets no process name of its own is listed as
    "payload.elf" - this app's own name on the PS5 too - so OmniPad read "Not running" while it ran
    and Run loaded a second copy (the G4 trace, omnipad-running-never-seen). A payload row of that
    console's catalogue qualifies when it gives a TCP port and names no `proc`, and is not:
      * a bundled payload: the bundle carries its own port and the console already checks it;
      * ours, a placed file or a helper row;
      * probe:"udp" (a connect proves nothing about a UDP service);
      * the jailbreak layer: a homebrew enabler's port is a loader that another enabler may open,
        and HyperHEN names its own process anyway (0.5.2);
      * on a port in NEVER_PORTS, or on a port another payload row of this console names too.
    Two rows that give one stem two ports are an error in the catalogue: ValueError.
    """
    if plat != "PS5":
        return []
    src = _sources(plat, items)
    bundled = {P.proc_stem(f) for f, _rel in (bundle_rows(plat) or [])}
    owners, want = {}, {}
    for it in src:
        if it.get("kind") != "payload" or _plat_of(it) != plat:
            continue
        if it.get("place") or it.get("shape") == "file":
            continue
        stem = P.item_stem(it)
        try:
            port = int(it.get("port") or 0)
        except (TypeError, ValueError):
            port = 0
        if not stem or port <= 0:
            continue
        owners.setdefault(port, set()).add(stem)
        if (it.get("ours") or it.get("helper_for") or str(it.get("proc") or "").strip()
                or str(it.get("probe") or "").strip().lower() == "udp"
                or str(it.get("layer") or "") == "jailbreak"
                or stem in bundled or port in NEVER_PORTS or port > 65535):
            continue
        if stem in want and want[stem] != port:
            raise ValueError("%s: two catalogue rows give the stem %r two ports (%d and %d)"
                             % (plat, stem, want[stem], port))
        want[stem] = port
    return sorted((s, p) for s, p in want.items() if len(owners.get(p, ())) == 1)


def versions_header(plat):
    """The text of payload_versions.h for one console, or None when its bundle cannot be read.

    Raises ValueError when the catalogue contradicts itself (policy_rows)."""
    items = _catalog_items()
    vrows = version_rows(plat, items)
    if vrows is None:
        return None
    lines = [HEAD,
             "/* PAYLOAD_VERSIONS: the release and sha256 of each third-party payload this build "
             "embeds, by its on-console file name. */",
             VERSIONS_DECL]
    body = []
    for f, v, h in vrows:
        cf, cv = _c_str(f), _c_str(v)
        if not cf or cv is None:
            continue
        body.append('  { "%s", "%s", "%s" },' % (cf, cv, h))
    lines += body or ['  { "", "", "" },']
    lines += ["};", _count("PAYLOAD_VERSIONS"),
              "/* PAYLOAD_KNOWN: a version for a sha256 this app has proven (known-versions.json, "
              "the bundle). Match by sha only. */",
              KNOWN_DECL]
    body = []
    for st, h, v in known_rows(plat, items):
        cs, cv = _c_str(st), _c_str(v)
        if not cs or not cv:
            continue
        body.append('  { "%s", "%s", "%s" },' % (cs, h, cv))
    lines += body or ['  { "", "", "" },']
    lines += ["};", _count("PAYLOAD_KNOWN"),
              "/* PAYLOAD_POLICY: what a restart= may do to each stem (CONTRACT C3); on_update "
              "'r' restart, 's' stage, 'm' manual. No row: never restarted. */",
              POLICY_DECL]
    body = []
    for st, proc, jb, hp, gg, ou in policy_rows(plat, items):
        cs, cp = _c_str(st), _c_str(proc)
        if not cs or cp is None:
            continue
        body.append("  { \"%s\", \"%s\", %d, %d, %d, '%s' }," % (cs, cp, jb, hp, gg, ou))
    lines += body or ["  { \"\", \"\", 0, 0, 0, 's' },"]
    lines += ["};", _count("PAYLOAD_POLICY")]
    if plat == "PS5":
        lines += ["/* PAYLOAD_PORTS: the TCP port a payload that names no process of its own answers "
                  "on - its only evidence of running (CONTRACT 0.5.3). PS5 only. */",
                  PORTS_DECL]
        body = []
        for st, port in port_rows(plat, items):
            cs = _c_str(st)
            if not cs:
                continue
            body.append('  { "%s", %d },' % (cs, port))
        lines += body or ['  { "", 0 },']
        lines += ["};", _count("PAYLOAD_PORTS")]
    return "\n".join(lines) + "\n"


def sync_headers(check):
    """Write (or with `check`, compare) both payload_versions.h. Returns the list of stale ones."""
    stale = []
    for plat in ("PS5", "PS4"):
        try:
            text = versions_header(plat)
        except ValueError as e:
            stale.append("%s: %s" % (plat, e))
            continue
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


# --------------------------------------------------------------------------------------------- #
# --learn: name every release's ELFs by the digest GitHub publishes for them                     #
# --------------------------------------------------------------------------------------------- #
def learn_targets(items=None):
    """{repo: {"stems": set, "needles": set}} - what to look for in each repo's releases.

    A payload row's assets are matched by STEM (the console's own rule, so a release that renames
    pldmgr_v0.6.3.elf to pldmgr_v0.6.4.elf is still Payload Manager); a helper extra's by the
    extra's own needle, because a helper's name is somebody else's choice (PS5SXHelper.elf). Our
    own program is never learned: its builds are named by the version string inside them.
    """
    items = _catalog_items() if items is None else items
    cur = _curated()
    src = _sources("PS5", items, cur) + _sources("PS4", items, cur)
    ours = _our_repos(src)
    out = {}
    for it in src:
        repo = str(it.get("repo") or "").strip()
        if not repo or repo.lower() in ours or it.get("source_only"):
            continue
        if it.get("kind") == "payload" and not (it.get("place") or it.get("shape") == "file"):
            st = P.item_stem(it)
            if st:
                out.setdefault(repo, {"stems": set(), "needles": set()})["stems"].add(st)
        for x in (it.get("extras") or []):
            if (isinstance(x, dict) and str(x.get("ext") or "").lower() == ".elf"
                    and x.get("asset") and not x.get("place")):
                out.setdefault(repo, {"stems": set(), "needles": set()})["needles"].add(
                    str(x["asset"]).lower())
    return out


def learn_from_releases(repo, rels, want, kv):
    """Add what one repo's release list proves to `kv`; returns [(sha, record)] added.

    NEVER REPLACES A SHA: a version already recorded was proven by somebody, and a re-tagged
    release must not rename bytes a console was told about."""
    added = []
    for rel in rels if isinstance(rels, list) else []:
        if not isinstance(rel, dict) or rel.get("draft"):
            continue
        tag = str(rel.get("tag_name") or "").strip()
        if not tag or _c_str(tag) is None:
            continue
        for a in rel.get("assets") or []:
            name = str((a or {}).get("name") or "")
            low = name.lower()
            if not low.endswith(".elf"):
                continue
            if not (P.proc_stem(name) in want["stems"]
                    or any(n in low for n in want["needles"])):
                continue
            dig = str((a or {}).get("digest") or "").strip().lower()
            if dig.startswith("sha256:"):
                dig = dig[7:]
            if not _SHA_RE.match(dig) or dig in kv:
                continue
            rec = {"version": tag, "from": repo, "asset": name}
            kv[dig] = rec
            added.append((dig, rec))
    return added


def _write_known(kv):
    try:
        with io.open(KNOWN, encoding="utf-8") as f:
            doc = json.load(f)
    except Exception:
        doc = {}
    if not isinstance(doc, dict):
        doc = {}
    doc["versions"] = kv
    tmp = KNOWN + ".part"
    with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, KNOWN)


def learn(token="", timeout=20.0, dry_run=False, get=None):
    """Read each catalogue repo's release list (one GET of /releases?per_page=100 each) and record
    every matching ELF's digest in known-versions.json. Returns (added, failed repos)."""
    get = get or P._net_get
    kv = dict(_known())
    added, failed = [], []
    for repo, want in sorted(learn_targets().items()):
        hdrs = {"Accept": "application/vnd.github+json", "User-Agent": "PKG-MUTANT-SHOP"}
        if token:
            hdrs["Authorization"] = "Bearer " + token
        try:
            raw, _h = get("%s/repos/%s/releases?per_page=100" % (P._gh_api_base(), repo),
                          hdrs, timeout)
            rels = json.loads(raw.decode("utf-8", "replace"))
        except Exception as e:
            failed.append("%s (%s)" % (repo, getattr(e, "kind", "") or e.__class__.__name__))
            continue
        for dig, rec in learn_from_releases(repo, rels, want, kv):
            added.append((dig, rec))
            print("   learned %s %s = %s (%s)" % (rec["asset"], dig[:12], rec["version"], repo))
    if added and not dry_run:
        _write_known(kv)
    return added, failed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.environ.get("PMS_PAYLOAD_SRC", DEFAULT_SRC))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--learn", action="store_true",
                    help="NETWORK: read each catalogue repo's releases and record their ELF digests")
    ap.add_argument("--dry-run", action="store_true", help="with --learn: print, write nothing")
    a = ap.parse_args()

    if a.learn:
        tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
        added, failed = learn(tok, dry_run=a.dry_run)
        for f in failed:
            print("sync_payload_bins: could not read the releases of %s" % f)
        print("sync_payload_bins: learned %d version(s)%s" % (
            len(added), " (dry run, nothing written)" if a.dry_run else ""))
        if added and not a.dry_run:
            print("  now: python tools/gen_payload_catalog.py && python tools/sync_payload_bins.py")
        return 1 if failed else 0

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
