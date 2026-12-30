# -*- coding: utf-8 -*-
"""Turn the payloads & homebrews folder into one catalogue the app can serve.

    python tools/gen_payload_catalog.py                 # rebuild web/assets/payloads-catalog.json
    python tools/gen_payload_catalog.py --check         # fail if it is out of date, change nothing
    python tools/gen_payload_catalog.py --src "D:/..."  # a different source folder
    python tools/gen_payload_catalog.py --out x.json    # write (or --check against) another file

WHY A GENERATED FILE AND NOT A LIVE SCAN. The panel has to work on a console with every PC switched
off, so the list of what exists cannot be produced by walking a folder on somebody's PC. The walk
happens here, once, at build time; the result is a few kilobytes of JSON that both the exe and both
ELFs carry, and the live folder is then only needed to hand over the actual bytes.

WHAT IS READ OUT OF THE FILES, AND WHAT IS NOT. Everything a file can prove about itself is read
from the file: the platform from the folder it sits in, its size, its sha256, and for a package its
title, title id, content id and version straight out of its header (param.sfo, or param.json for a
PS5 package or app folder). What a file cannot prove - which port means it is running, whether
starting it unattended is safe, which GitHub project it came from - is NOT guessed here. That lives
in assets/payloads/curated.json, written by hand with a reason each, and anything missing from it
gets a neutral state rather than an invented one.

THE SHAPE OF THE SOURCE FOLDER IS THE PLATFORM RULE.

    Payloads/<PS4|PS5>/<group>/<file>.elf
    Homebrews/<PS4|PS5>/<group>/<file>.pkg
    Homebrews/<PS4|PS5>/<group>/<TITLEID>/sce_sys/param.json      (a folder-shaped app)
    Game Mods/<PS4|PS5>/<game folder>/[<item folder>/]<file>.elf  (4.0.0: per-game payloads)

so a PS4 tab shows PS4 things because they were put in the PS4 folder, not because a filename was
parsed for the letters "ps4".

WHICH FOLDER (4.0.0, CONTRACT C7). One resolver answers for every tool: payloads.default_source_root()
- PMS_PAYLOAD_SRC when it is set; else <system drive>\\Mutant Shop once it holds Payloads or
Homebrews (the merged folder); else the 3.99.5 folder "Mutant Payloads & HomeBrews" while it is still
there. --src overrides it. The folder read is printed first, every run. The catalogue is the same
byte for byte under either folder name: it carries relative paths and a constant source_name.

NO SILENT PASS. A folder that is not on this PC, or one that holds nothing to catalogue, is a
failure that says what to do - never an empty catalogue written, and never a --check that passes
because there was nothing to compare.

WHAT curated.json MAY NOT SAY (4.0.0, CONTRACT E7.14). refusals() reads the table before anything is
built, and nothing is written - and no --check passes - while it finds one of these:

  * a `local_only` entry (no upstream anywhere) that also names an upstream or a carried file: a
    `bundled`, a `repo` that is not null or a `source_index`;
  * a game item (a `game` block) with the title id of a game: a payload with any top-level `title_id`,
    or an app whose own id is one of its `game.title_ids` - that field means "this app IS that title"
    and would mark the mod installed whenever the game is;
  * a carried file (`bundled` or `bundled_with` "carried/<console>/...") that the repository does not hold
    under that console's onconsole/payloads, that does not carry its entry's marker, or whose entry also
    names a project: every build embeds it on the strength of that line;
  * a `data_files` entry with a `merge` other than "filled", and one whose carried file of that name is no
    JSON object of texts; a `was` that is no other /data file, or beside no `merge`; an `in` that is no plain
    folder name, `lines` that are no list of names; a `make_dirs` that is not a list of /data folders
    beside a `data_files`;
  * a `requires` that names no other payload entry of the same console: a press would start the item
    without what it needs, and say nothing. One that is retired, or that requires another itself, is
    refused too - what is started first is started by itself, and two that name each other never end;
  * a `stays` no reader knows, or "game" on an entry that is for no game by title id - the tile would
    never be green, and nothing would say why;
  * a `game.resident` that is not true, that stands on an app, or beside `stays` "game": it says that a payload
    goes on when its game is closed, and the other that it ends with it;
  * a `proc` Payload Manager can never show - over 19 characters with its .elf - or "payload", the name it
    gives every program that names itself nothing: this app is one, and a restart goes by that name;
  * a `pack_dir` folder a data pack may not replace. An update of a pack DELETES what the new pack no
    longer ships, so pack_dest_rule() holds its folder to the rule the consoles apply at run time
    (shared/pms_zplan.h, zp_pack_dest_rule) and answers with the same names: bad-key, not-data, dotdot,
    bad-path, shallow, not-key, protected. It may not be, or sit inside, a folder this app or Payload
    Manager owns on the console either (ours: /data/homebrew, /data/pkg-mutant-shop, /data/pldmgr - a
    check beside that rule, as on the PS5). And it may not be, hold or sit inside another pack's folder
    (nested): one pack's update would remove the other;
  * a `retired` entry that is more than a name for old bytes, or that names no successor: it has to name
    another payload entry of the same console and the same file stem that is not retired itself, carry the
    `repo`, `asset` and `marker` those bytes are told by, and be neither offered nor carried.
  * (4.0.2, fw_refusals) a firmware field the rule could not read: a `fw_range` that is no range - "a-b",
    "-b", "a-" or "a", comma-separated, or one for each console {"PS5": ..., "PS4": ...}, which an entry
    for both consoles (no platform) always writes, in every range it gives; a `fw_layer` that
    is not true; a `fw_since` that is no {version: range}, whose version has no number or is one version with
    another of its keys (then no order of reading them changes which one is the greatest); `variants`
    that are not two or more builds of a payload, each with a range and an asset_name (an exact name or a
    "/regex/" the rule can read), a file_as that is one file's name and a "default" that is true or left out,
    with exactly one "default", none of them for a firmware another one is for (overlap) - and
    held to the fixture releases of the entry's project (tools/fixtures/releases.json, and the `releases`
    of tools/fixtures/fw_cases.json): every asset_name names a file of one of them, and the default
    variant's is the file 4.0.1 picks (pick_asset with no firmware) out of each.
    known_refusals() holds known-versions.json the same way: a build's `fw_range` there is decisive for
    those bytes, so one that cannot be read never ships.
  * (4.0.3) a `fw_upto` that is no version with a number, or that stands beside no fw_range and no fw_since: it says
    which releases a range was read from, and there is no range for it to say that of;
  * (4.0.3, tip_refusals - CONTRACT 3.3) what a tooltip could not show. The tooltip says an entry's `blurb` and its `must`
    and nothing else of this table, so every entry that can be listed (every one that is not `retired`) has a blurb of 1 to
    110 characters with no line break; a `must`, when there is one, is 1 to 90; neither holds a console path (/data/, /user/,
    /mnt/), a web address (http), a :port or a raw 0x code (4.0.4: nor does a `confirm_note`, the question a press asks);
    and an entry whose `needs` is longer than 90 characters has a `must` - the tooltip never falls back to a long `needs`;
  * (4.0.3) a `bundled_in` that is not {"<console>": "exe"} for a console whose file this app carries: it says that file
    travels in the exe only, and tools/sync_payload_bins.py holds that console's bundle header to it.

EVERY 4.0.0 FIELD REACHES THE CATALOGUE. A field written in curated.json is on a row only when
companion/payloads.py copies it, once for a scanned file and once for an offer (apply_curated and
_offer_row). lost_fields() compares every row with its entry, and a field that was left behind is a
failure that names it - a console reads the rows and nothing else. The four 4.0.2 firmware fields
(FIELDS_402) are held to the same, and so are 4.0.3's `must` and `fw_upto` (FIELDS_403).

THE PAGE'S TABLE OF PROVEN RANGES (4.0.2). The catalogue carries `fw_known`, {sha256: {"fw_range": ...}}
for every build known-versions.json gives a range (fw_known_table): the page has no known-versions table,
and phbFwRangeFor asks this one for a copy's sha256 first, as payloads.fw_range_for asks known_versions().

WHAT STAYS OUT OF THE SHIPPED COPY. The catalogue carries the curated table, because a live rescan needs
its markers, ports and upstreams (payloads.live_catalog). It does not need what is written there for
whoever edits it: the _README and every note_* that no row carries - where a marker was read, why a needle
is spelled as it is. shipped_curated() leaves those out, about 70 KB that both console builds would embed
and nothing would read. `note`, and a note_* that payloads.CURATED_FIELDS names, ship. Nor does it list one
program twice: a superseded row - the build machine's second copy of one program - stays out (4.0.2,
shipped_items). Which build a console carries is payload_versions.h's word and known-versions.json's, not a row's.
"""
import argparse
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "companion"))

# THE OUTPUT GOES INTO web/assets ON PURPOSE. gen_web_bundle.py's allow-list is index.html,
# config.js and assets/<name> with no further slash, so a file written there is embedded in
# BOTH console ELFs and carried by the exe (the spec already ships all of web/) with no new
# bundle header, no new generator call in either build script, and no new staleness gate.
# One output in one place: a second canonical copy is how a stale blob ships unnoticed.
OUT = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")
CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")

# OUR OWN ARTIFACTS, BY NAME. A copy of the shop is kept in that folder, which is useful and must
# never become an .incbin: an artifact carrying a copy of itself is the recursion
# ps4-app/build-all-wsl.sh exists to prevent. These are catalogued and marked, never embedded.
OURS = ("PKG-MUTANT-SHOP.elf", "PKG-MUTANT-SHOP-PS4.elf")

PLATFORMS = ("PS4", "PS5")

# What to do when the folder cannot be read - one sentence, said by every failure below.
WHAT_TO_DO = ("Put the folder back, or point PMS_PAYLOAD_SRC (or --src) at the folder that holds "
              "Payloads and Homebrews.")


# THE SCAN LIVES IN companion/payloads.py, which the app itself carries. This tool is the build-time
# caller of it; the running app is the other. Two implementations of one folder walk is how the
# catalogue and the live view would drift apart. The folder it reads comes from there too.
import payloads as P                # noqa: E402  (companion/ is put on sys.path above)


def source_folder(given=None):
    """(the payloads folder to read, why that one). `given` is --src; else the one resolver,
    payloads.default_source_root() (CONTRACT C7) - never a folder name of this tool's own."""
    if given:
        return os.path.normpath(given), "--src"
    why = ("PMS_PAYLOAD_SRC" if (os.environ.get("PMS_PAYLOAD_SRC") or "").strip()
           else "this PC's payloads folder")
    return P.default_source_root(), why


def held(items):
    """The rows a folder held (have:true) - what a catalogue says came from the folder it was made
    from, as opposed to the offers it only knows about."""
    return [i for i in (items or []) if isinstance(i, dict) and i.get("have")]


def read_catalogue(path):
    """A catalogue file as a dict, {} when it is not there or not one."""
    try:
        with io.open(path, encoding="utf-8") as f:
            doc = json.load(f)
        return doc if isinstance(doc, dict) else {}
    except (OSError, ValueError):
        return {}


def show(path):
    """A path as the repo names it when it is inside the repo, else as it is."""
    try:
        rel = os.path.relpath(path, ROOT)
    except ValueError:                  # another drive
        return path
    return path if rel.startswith("..") else rel


# --------------------------------------------------------------------------------------------- #
# what curated.json may not say (CONTRACT E7.14)                                                  #
# --------------------------------------------------------------------------------------------- #
# The fields 4.0.0 added to an entry (the _README of curated.json describes each), plus the two older
# ones that took a new value or a new member: every one has to be on every row of its entry.
FIELDS_400 = ("section", "game", "conflicts", "overrides", "local_only", "file_as", "stable_only",
              "pack_dir", "installs", "version_file", "rom_homes", "confirm_note", "source_api",
              "extras", "probe", "make_dirs", "stays", "requires")

# 4.0.2: the firmware a build is made for, the builds of one release for each firmware, the firmware its
# releases added by version, and "never sent while a console's firmware is not known" (payloads.fw_range_for).
FIELDS_402 = ("fw_range", "variants", "fw_since", "fw_layer")

# 4.0.3: the one thing to know before pressing it (the tooltip's second part), and the newest release a range was read
# against (payloads.fw_range_for: a build newer than that says nothing yet).
FIELDS_403 = ("must", "fw_upto")

# 4.0.3 (CONTRACT 3.3): WHAT A TOOLTIP MAY SAY. The page's tooltip shows an entry's blurb and its must and nothing else of
# this table, so both are held here: their length, and what never goes into a tip on a television.
BLURB_MAX = 110             # characters of a blurb: one plain sentence
MUST_MAX = 90               # characters of a must - and of a `needs` that may stand without one
TIP_BANNED = ((re.compile(r"/(?:data|user|mnt)/"), "a console path"),
              (re.compile(r"http", re.I), "a web address"),
              (re.compile(r":[0-9]{2,5}\b"), "a :port"),
              (re.compile(r"\b0[xX][0-9A-Fa-f]+"), "a raw 0x code"))

STAYS = ("boot", "game")    # what payloads.works() and the page's phbWorks know a start to last
PROC_MAX = 19               # characters of a process name Payload Manager shows (ki_comm), .elf included

PACK_SPEC_MAX = 400         # PL_PACK_SPEC_MAX of the PS5 server: the whole map as it is handed over, in bytes


def pack_dest_rule(key, dest, protect=()):
    """May a data pack whose zip holds the one top folder `key` replace the console folder `dest`?
    "" when it may, else the name of the first rule it breaks.

    payloads.pack_dest_rule() IS the rule - the one this PC's own delivery asks - and the consoles' is
    zp_pack_dest_rule() in shared/pms_zplan.h, where each name is explained. tools/test_payload_tools.py
    runs this and that one over the same table. `protect` is a list of "/path" or "NAME:/path"; a folder
    INSIDE one is allowed - SwitchLauncher's own place is inside ProsperoEden's data folder."""
    why = P.pack_dest_rule(key, dest, list(protect))
    return "" if why == "ok" else why


def _entries(curated):
    """[("payloads" or "homebrews", key, entry)] in the table's own order."""
    out = []
    for group in ("payloads", "homebrews"):
        table = (curated or {}).get(group)
        for key, c in (table.items() if isinstance(table, dict) else []):
            if isinstance(c, dict):
                out.append((group, key, c))
    return out


def protected_folders(curated):
    """The console folders no data pack may be or hold, as "/path" or "NAME:/path" - sorted.

    Every entry's `data_dirs` (the tree that travels beside an app), `app_root` (the one folder an app
    has to live in) and `rom_homes` (the folders its games and BIOS files go in): what a pack's update
    could otherwise wipe. Of every entry, whichever console it is for. tools/sync_payload_bins.py writes
    the same list into the PS5's payload_versions.h (PAYLOAD_PACK_PROTECT).

    Raises ValueError for a folder a console could not read out of that list: it is comma-separated
    there, and a name ends at its ':'."""
    out = set()
    for group, key, c in _entries(curated):
        found = [(n, p, "data_dirs") for n, p in (c.get("data_dirs") or {}).items()]
        if c.get("app_root"):
            found.append(("", c["app_root"], "app_root"))
        found += [("", p, "rom_homes") for p in (c.get("rom_homes") or {}).values()]
        for name, path, field in found:
            s = path.rstrip("/") if isinstance(path, str) else ""
            if (not s.startswith("/") or ".." in s or "," in s
                    or any(ord(ch) < 0x20 or ord(ch) > 0x7e for ch in name + s)
                    or name.startswith("/") or any(ch in name for ch in ":,")):
                raise ValueError("%s/%s: %s names %r: %r, which is no console folder a pack can be kept "
                                 "away from" % (group, key, field, name, path))
            out.add("%s:%s" % (name, s) if name else s)
    return sorted(out)


def retired_refusal(group, key, c, curated):
    """Why a `retired` entry may not say what it says, "" when it may: see the top of this file."""
    pays = (curated or {}).get("payloads") or {}
    by = c.get("retired")
    new = pays.get(by) if isinstance(by, str) else None
    stem = P.item_stem({"asset": c.get("asset")}) if c.get("asset") else ""
    if group != "payloads":
        return "only a payload shares a slot with the one that follows it"
    if not isinstance(new, dict) or by == key:
        return "%r is no other payload entry" % (by,)
    if new.get("retired"):
        return "its successor %r is retired itself" % by
    if not stem or stem != P.item_stem({"asset": new.get("asset") or ""}):
        return "its successor %r is another file (%r, not %r)" % (by, new.get("asset"), c.get("asset"))
    if not any(P.curated_serves(c, p) and P.curated_serves(new, p) for p in PLATFORMS):
        return "its successor %r is for another console" % by
    lost = [f for f in ("repo", "marker") if not c.get(f)]
    if lost:
        return "it names no %s, so nothing could tell its copies from its successor's" % " and no ".join(lost)
    more = [f for f in ("catalog", "bundled", "local_only", "ours") if c.get(f)]
    if more:
        return "it is identity only, and says %s" % " and ".join(more)
    return ""


def requires_refusal(group, key, c, curated):
    """Why what an entry needs running (payloads.requires_of) cannot be started first, "" when it can."""
    pays = (curated or {}).get("payloads") or {}
    game = c.get("game") if isinstance(c.get("game"), dict) else {}
    for v in (c.get("requires"), game.get("requires")):
        if v is None:
            continue
        if group != "payloads" or not isinstance(v, list) or not v or not all(isinstance(k, str) for k in v):
            return "requires is %r - it is a list of payload entries, on a payload" % (v,)
        for k in v:
            need = pays.get(k)
            if not isinstance(need, dict) or k == key or need.get("retired"):
                return "it requires %r, which is no other payload entry that can be started" % k
            if not any(P.curated_serves(c, p) and P.curated_serves(need, p) for p in PLATFORMS):
                return "it requires %r, which is for another console" % k
            if P.requires_of(need):
                return "it requires %r, which requires another one itself" % k
    return ""


def carried_refusals(who, c):
    """What is wrong with the files an entry says this app brings, one sentence each ([] = nothing)."""
    out, boxes = [], []
    for field in ("bundled", "bundled_with"):
        v = c.get(field)
        for plat, rel in (v.items() if isinstance(v, dict) else [("", v)] if v else []):
            if not str(rel).startswith(P.CARRIED_DIR + "/"):
                if field == "bundled_with":
                    out.append("%s: bundled_with is %r - a folder inside this app is \"carried/<console>/...\""
                               % (who, rel))
                continue
            if c.get("repo") or c.get("source_index"):
                out.append("%s is carried by this app (%s) but names where it is published: never embed what "
                           "can be fetched" % (who, rel))
            p = P.carried_path(rel) if str(rel).startswith("%s/%s/" % (P.CARRIED_DIR, plat)) else None
            if not p or os.path.isdir(p) != (field == "bundled_with"):
                out.append("%s: %s names %r, which the repository does not hold for %s"
                           % (who, field, rel, plat or "any console"))
            elif field == "bundled_with":
                boxes.append(p)
            elif c.get("marker") and not P._marker_in(p, str(c["marker"])):
                out.append("%s: the file this app carries as it (%s) does not have its marker" % (who, rel))
    # (4.0.3) IN THE EXE ONLY: for a console whose file this app carries, and nothing else - sync_payload_bins holds that
    # console's bundle header to it (no row of it there, and its PAYLOAD_BESIDE rows all the same).
    inside = c.get("bundled_in")
    if inside is not None:
        mine = c.get("bundled") if isinstance(c.get("bundled"), dict) else {}
        if not isinstance(inside, dict) or not inside or any(
                v != "exe" or not str(mine.get(plat) or "").startswith("%s/%s/" % (P.CARRIED_DIR, plat))
                for plat, v in inside.items()):
            out.append("%s: bundled_in is %r - {\"<console>\": \"exe\"}, for a console whose file this app carries "
                       "(bundled \"carried/<console>/...\")" % (who, inside))
    files = c.get("data_files") if isinstance(c.get("data_files"), dict) else {}
    for name, ent in files.items():
        ent = ent or {}
        was, sub, lines = ent.get("was"), ent.get("in"), ent.get("lines")
        if was is not None and not (ent.get("merge") and P._data_dest_ok(was) and was != ent.get("dest")):
            out.append("%s: data_files %s: was is %r - the place an earlier version read a merged file from, another "
                       "file under /data" % (who, name, was))
        if sub is not None and not (isinstance(sub, str) and sub and sub not in (".", "..") and not re.search(r'[\\/:]', sub)):
            out.append("%s: data_files %s: in is %r - one folder's name beside the file" % (who, name, sub))
        if lines is not None and not (isinstance(lines, list) and lines and all(isinstance(x, str) and x for x in lines)):
            out.append("%s: data_files %s: lines is no list of names" % (who, name))
        if "merge" not in ent:
            continue
        if ent["merge"] != "filled":
            out.append("%s: data_files %s: merge is %r - the only way a file is merged is \"filled\""
                       % (who, name, ent["merge"]))
        for box in boxes:
            try:
                with io.open(os.path.join(box, name), "rb") as f:
                    doc = P._json_object(f.read())
            except OSError:
                doc = None
            if not doc or not all(isinstance(v, str) for v in doc.values()):
                out.append("%s: the %s this app carries is no JSON object of texts" % (who, name))
    dirs = c.get("make_dirs")
    if dirs is not None and not (files and isinstance(dirs, list) and dirs
                                 and all(isinstance(d, str) and P._data_dest_ok(d) for d in dirs)):
        out.append("%s: make_dirs is not a list of /data folders beside a data_files" % who)
    return out


FIXTURE_RELEASES = (os.path.join(HERE, "fixtures", "releases.json"), os.path.join(HERE, "fixtures", "fw_cases.json"))
_fixture_memo = {}


def fixture_releases(repo):
    """Every release document the fixtures hold for `repo`: tools/fixtures/releases.json's newest one (its top-level
    entry) and its `_lists`, and tools/fixtures/fw_cases.json's `releases` - what an entry's variants are held to."""
    if not _fixture_memo:
        for path in FIXTURE_RELEASES:
            try:
                with io.open(path, encoding="utf-8") as f:
                    _fixture_memo[path] = json.load(f)
            except (OSError, ValueError):
                _fixture_memo[path] = {}
    key, out = str(repo or "").strip(), []
    if not key:
        return out
    rel_doc, fw_doc = _fixture_memo.get(FIXTURE_RELEASES[0]) or {}, _fixture_memo.get(FIXTURE_RELEASES[1]) or {}
    if isinstance(rel_doc.get(key), dict):
        out.append(rel_doc[key])
    for doc in ((rel_doc.get("_lists") or {}).get(key), (fw_doc.get("releases") or {}).get(key)):
        out.extend(r for r in (doc if isinstance(doc, list) else []) if isinstance(r, dict))
    return out


def fw_refusals(group, key, c):
    """What the firmware rule could not read in one entry, one sentence each ([] = nothing): see the top of this file."""
    who, out = "%s/%s" % (group, key), []
    say_range = '"1.00-13.60", "-13.60", "14.00-", "3.00-7.61,10.00-13.60" - or one for each console, {"PS5": ..., "PS4": ...}'
    if c.get("fw_range") is not None and not P.fw_range_ok(c["fw_range"]):
        out.append("%s: fw_range is %r - a firmware range: %s" % (who, c["fw_range"], say_range))
    if c.get("fw_layer") is not None and c.get("fw_layer") is not True:
        out.append("%s: fw_layer is %r - it is true, or left out" % (who, c["fw_layer"]))
    since = c.get("fw_since")
    if since is not None:
        if not isinstance(since, dict) or not since:
            out.append("%s: fw_since is %r - {\"<version>\": <range>}" % (who, since))
        else:
            keys = list(since)
            for k in keys:
                if not P.version_parts(k)[0]:
                    out.append("%s: fw_since version %r has no number in it" % (who, k))
                if not P.fw_range_ok(since[k]):
                    out.append("%s: fw_since %r is %r - a firmware range: %s" % (who, k, since[k], say_range))
            for i, k in enumerate(keys):
                for k2 in keys[i + 1:]:
                    if P.version_cmp(k, k2) == 0:
                        out.append("%s: fw_since versions %r and %r are one version by the version rule" % (who, k, k2))
    # (4.0.3) THE NEWEST RELEASE A RANGE WAS READ AGAINST: a version the rule can rank, and a range for it to be about.
    upto = c.get("fw_upto")
    if upto is not None:
        if not isinstance(upto, str) or not upto.strip() or not P.version_parts(upto)[0]:
            out.append("%s: fw_upto is %r - a version with a number in it: the newest release its range was read against"
                       % (who, upto))
        if c.get("fw_range") is None and c.get("fw_since") is None:
            out.append("%s: fw_upto stands beside no fw_range and no fw_since - it says which releases a range was read "
                       "from" % who)
    vs = c.get("variants")
    # AN ENTRY FOR BOTH CONSOLES (no platform, or both in `platforms`) NAMES THE CONSOLE OF EVERY RANGE: a bare one would be
    # read for the PS4 as well, and no PS5 range is a PS4's.
    if sum(1 for p in PLATFORMS if P.curated_serves(c, p)) > 1:
        bare = [f for f, x in (("fw_range", [c.get("fw_range")]),
                               ("fw_since", list(since.values()) if isinstance(since, dict) else []),
                               ("variants", [v.get("fw_range") for v in vs if isinstance(v, dict)]
                                if isinstance(vs, list) else []))
                if any(isinstance(r, str) for r in x)]
        if bare:
            out.append("%s: serves both consoles, so its %s names the console of each range - {\"PS5\": ...}"
                       % (who, " and ".join(bare)))
    if vs is None:
        return out
    if group != "payloads" or not isinstance(vs, list) or len(vs) < 2 or not all(isinstance(v, dict) for v in vs):
        out.append("%s: variants is %r - two or more builds of one release line, on a payload" % (who, vs))
        return out
    defaults = sum(1 for v in vs if v.get("default") is True)
    if defaults != 1:
        out.append("%s: %d of its variants say default - exactly one is: the build 4.0.1 picked" % (who, defaults))
    for v in vs:
        an, fa = v.get("asset_name"), v.get("file_as")
        if v.get("default") is not None and v.get("default") is not True:      # (1 == True: `in` would take it)
            out.append("%s: a variant's default is %r - it is true, or left out" % (who, v.get("default")))
        if not P.fw_range_ok(v.get("fw_range")):
            out.append("%s: the variant %r has fw_range %r - a firmware range: %s" % (who, an, v.get("fw_range"), say_range))
        if not isinstance(an, str) or not an:
            out.append("%s: a variant has no asset_name - the exact name its project publishes the build under, or /regex/"
                       % who)
        elif len(an) > 2 and an.startswith("/") and an.endswith("/"):
            try:
                re.compile(an[1:-1])
            except re.error as e:
                out.append("%s: the variant %r is no regex the rule can read (%s)" % (who, an, e))
        if fa is not None and (not isinstance(fa, str) or not fa or re.search(r"[\\/:]", fa)):
            out.append("%s: the variant %r has file_as %r - one file's name" % (who, an, fa))
    for plat in PLATFORMS:
        spans = [P._fw_spans(P._fw_pick(v.get("fw_range"), plat)) for v in vs]
        for i in range(len(vs)):
            for j in range(i + 1, len(vs)):
                overlap = spans[i] and spans[j] and any(lo <= hi2 and lo2 <= hi for lo, hi in spans[i]
                                                        for lo2, hi2 in spans[j])
                if overlap:
                    out.append("%s: the variants %r and %r are both made for some firmware of the %s (overlap)"
                               % (who, vs[i].get("asset_name"), vs[j].get("asset_name"), plat))
    rels = fixture_releases(c.get("repo"))
    if not rels:
        out.append("%s: no release of %s in tools/fixtures to hold its variants to - add it to the `releases` of "
                   "tools/fixtures/fw_cases.json" % (who, c.get("repo")))
        return out
    names = [str(a.get("name") or "") for r in rels for a in (r.get("assets") or []) + (r.get("linked") or [])
             if isinstance(a, dict)]
    for v in vs:
        if isinstance(v.get("asset_name"), str) and v.get("asset_name"):
            if not any(P._fw_asset_is(v.get("asset_name"), n) for n in names):
                out.append("%s: the variant %r names no file of a release of %s in tools/fixtures"
                           % (who, v.get("asset_name"), c.get("repo")))
    item = dict(c, kind="payload", platform=str(c.get("platform") or "PS5"))
    for r in rels:
        a = P.pick_asset(r, item)
        if a and not any(v.get("default") is True and P._fw_asset_is(v.get("asset_name"), a.get("name")) for v in vs):
            out.append("%s: its default variant is not %s, the file 4.0.1 picks out of %s %s" % (
                who, a.get("name"), c.get("repo"), r.get("tag") or ""))
    return out


def tip_refusals(group, key, c):
    """What a tooltip could not show of one entry, one sentence each ([] = nothing): see the top of this file (4.0.3).

    THE TOOLTIP IS THE BLURB AND THE MUST. Leonida Menu's stacked eight parts - its note alone 1,439 characters - into a tip
    of 637 pixels that covered the very button it was about; the page now shows these two and no other text of this table,
    so here is where they are held to what a tip can be. A retired entry is never listed, so it is never shown.

    AND THE QUESTION A PRESS ASKS (4.0.4): an entry's `confirm_note` is what phbQuestion puts on the TV
    before a first start, in place of the must - so it holds no console path, web address, :port or raw code either
    (nexHEN's PS4 build named its folder by its path there, and no gate read it)."""
    if c.get("retired"):
        return []
    who, out = "%s/%s" % (group, key), []
    blurb, must, ask = c.get("blurb"), c.get("must"), c.get("confirm_note")

    def shown(v):
        return v if not isinstance(v, str) or len(v) <= 140 else v[:137] + "..."
    if (not isinstance(blurb, str) or not blurb.strip() or len(blurb) > BLURB_MAX
            or "\n" in blurb or "\r" in blurb):
        out.append("%s: blurb is %r - one plain sentence of 1 to %d characters with no line break: what the tooltip says it is"
                   % (who, shown(blurb), BLURB_MAX))
    if must is not None and (not isinstance(must, str) or not must.strip() or len(must) > MUST_MAX
                             or "\n" in must or "\r" in must):
        out.append("%s: must is %r - the one thing to know before pressing it, 1 to %d characters with no line break, or "
                   "left out" % (who, shown(must), MUST_MAX))
    for field, v in (("blurb", blurb), ("must", must), ("confirm_note", ask)):
        for rx, what in (TIP_BANNED if isinstance(v, str) else ()):
            hit = rx.search(v)
            if hit:
                out.append("%s: its %s holds %s (%r) - a tooltip says what a thing is and what it needs in words, never "
                           "where it lives" % (who, field, what, hit.group(0)))
    needs = c.get("needs")
    said = list(needs.values()) if isinstance(needs, dict) else [needs]
    if any(isinstance(s, str) and len(s) > MUST_MAX for s in said) and not (isinstance(must, str) and must.strip()):
        out.append("%s: its needs is longer than %d characters and it has no must - the tooltip never falls back to a long "
                   "needs" % (who, MUST_MAX))
    return out


def shipped_items(items):
    """The rows a catalogue ships: every row but a superseded copy (4.0.2).

    A SECOND COPY OF ONE PROGRAM IS THE BUILD MACHINE'S OWN. payloads.mark_superseded keeps it in the list, hidden from
    the grid and never served, sent or installed, so the tile of the PC that holds it can name it - the WebKit
    installer's v0.8.4 beside its v0.9.1-pre-8736bec, one program since the pre-release's name and build are read as its
    project's. Shipped, a second row of one id is one program listed twice, so the catalogue lists the folder's newest
    copy alone: here PLK's pre-release, 0.9.1-pre-8736bec, is the WebKit installer's one row for every console.
    THAT ROW SAYS NOTHING ABOUT WHAT A CONSOLE CARRIES. The build a console carries is named by payload_versions.h and
    known-versions.json, never by a catalogue row: when this was written every PS5 build carried the dropped row's very
    bytes, v0.8.4 (sha256 6224b1d4..., ps5-app/onconsole/payload_versions.h). The running app's own scan finds the older
    copy again on the PC that holds it."""
    return [i for i in (items or []) if not (isinstance(i, dict) and i.get("superseded"))]


def known_refusals(kv):
    """known-versions.json's ranges the rule could not read, one sentence each ([] = nothing)."""
    out = []
    for h, rec in sorted((kv or {}).items()):
        if isinstance(rec, dict) and rec.get("fw_range") is not None and not P.fw_range_ok(rec["fw_range"]):
            out.append("known-versions.json %s (%s %s): fw_range is %r - a firmware range, or one for each console"
                       % (h, rec.get("from") or "", rec.get("version") or "", rec["fw_range"]))
    return out


def fw_known_table(kv):
    """{sha256: {"fw_range": range}} for every build known-versions.json gives a range: the catalogue's `fw_known`."""
    return dict((str(h).lower(), {"fw_range": r["fw_range"]})
                for h, r in sorted((kv or {}).items()) if isinstance(r, dict) and r.get("fw_range") is not None)


def refusals(curated):
    """What E7.14 refuses in curated.json, one sentence each ([] = nothing): see the top of this file."""
    out, packs = [], []
    try:
        protect = protected_folders(curated)
    except ValueError as e:
        protect = []
        out.append(str(e))
    for group, key, c in _entries(curated):
        who = "%s/%s" % (group, key)
        if c.get("local_only"):
            named = [f for f in ("bundled", "repo", "source_index") if c.get(f) is not None]
            if named:
                out.append("%s is local_only - it has no upstream and is never carried - but names %s: "
                           "take one of them out" % (who, " and ".join(named)))
        if c.get("retired") is not None:
            why = retired_refusal(group, key, c, curated)
            if why:
                out.append("%s is retired, but %s" % (who, why))
        out.extend(carried_refusals(who, c))
        out.extend(fw_refusals(group, key, c))
        out.extend(tip_refusals(group, key, c))
        why = requires_refusal(group, key, c, curated)
        if why:
            out.append("%s: %s" % (who, why))
        if isinstance(c.get("game"), dict) or c.get("section") == "games":
            game = c.get("game") if isinstance(c.get("game"), dict) else {}
            ids = [str(t).strip().upper() for t in (game.get("title_ids") or [])]
            own = str(c.get("title_id") or "").strip().upper()
            if group == "payloads" and own:
                out.append("%s is a game item with a top-level title_id (%s): that says the payload IS "
                           "that game - the game's ids go in game.title_ids" % (who, own))
            elif group == "homebrews" and ids and (own or key.upper()) in ids:
                out.append("%s is a game item whose own title id (%s) is one of its game.title_ids: that "
                           "says the app IS that game" % (who, own or key.upper()))
        stays = c.get("stays")
        if stays is not None and (stays not in STAYS or (stays == "game" and not (
                isinstance(c.get("game"), dict) and c["game"].get("title_ids")))):
            out.append("%s: stays is %r - it is \"boot\", or \"game\" on an item made for a game by its title "
                       "ids" % (who, stays))
        res = c["game"].get("resident") if isinstance(c.get("game"), dict) else None
        if res is not None and (res is not True or group != "payloads" or stays == "game"):
            out.append("%s: game.resident is %r - it is true, on a payload that goes on running when its game is closed, "
                       "and is left out on one that ends with it (stays: %r)" % (who, res, stays))
        for what, name in [("its", c.get("proc"))] + [("a helper's", x.get("proc")) for x in (c.get("extras") or [])
                                                      if isinstance(x, dict)]:
            if name is not None and (P.proc_stem(str(name)) in ("", "payload") or len("%s.elf" % name) > PROC_MAX):
                out.append("%s: %s proc is %r - the name a program gives itself, %d characters at most with its "
                           ".elf, and never payload, which is this app's own" % (who, what, name, PROC_MAX))
        if "pack_dir" in c and c["pack_dir"] is not None:
            m = c["pack_dir"]
            if not isinstance(m, dict) or not m:
                out.append("%s: pack_dir is not {\"<top folder in the zip>\": \"/data/...\"}" % who)
                continue
            for top, dest in m.items():
                why = pack_dest_rule(top, dest, protect)
                if not why and P.pack_dest_ours(dest):
                    why = "ours"            # inside a folder this app or Payload Manager owns
                if not why and "," in dest:
                    why = "bad-path"        # the map is handed over as "KEY:/path,KEY:/path"
                if why:
                    out.append("%s: a data pack may not replace %r with its folder %r (%s)"
                               % (who, dest, top, why))
                else:
                    packs.append((who, top, dest))
            spec = ",".join("%s:%s" % (k, v) for k, v in m.items())
            if len(spec.encode("utf-8", "replace")) >= PACK_SPEC_MAX:
                out.append("%s: its pack_dir is %d bytes as a console is handed it, over %d (bad-path)"
                           % (who, len(spec.encode("utf-8", "replace")), PACK_SPEC_MAX - 1))
    for i, (who, top, dest) in enumerate(packs):
        for who2, top2, dest2 in packs[i + 1:]:
            if dest == dest2 or dest.startswith(dest2 + "/") or dest2.startswith(dest + "/"):
                out.append("%s: its pack folder %r and that of %s, %r, are one inside the other - an update "
                           "of the outer pack would remove the inner one (nested)"
                           % (who, dest, who2, dest2))
    return out


def entry_key(it, curated):
    """The curated.json key a catalogue row was made from, "" when none.

    A scanned file says it (curated_key); an offer is found by the id an offer of that entry is given -
    the key itself for a payload with a marker, else the slug of its title."""
    table = (curated or {}).get("payloads" if it.get("kind") == "payload" else "homebrews") or {}
    if "curated_key" in it:
        key = str(it.get("curated_key") or "")
        return key if isinstance(table.get(key), dict) else ""
    for key, c in table.items():
        if not isinstance(c, dict) or not P.curated_serves(c, it.get("platform")):
            continue
        ident = key if (it.get("kind") == "payload" and c.get("marker")) else (
            P.slug(c.get("title") or key) or key)
        if ident == it.get("id"):
            return key
    return ""


def lost_fields(cat, curated):
    """["<kind>/<console>/<id>: <fields>"] for every row that lacks a 4.0.0 field its entry has, or
    carries another value than the one written."""
    out = []
    for it in cat.get("items") or []:
        key = entry_key(it, curated)
        c = ((curated or {}).get("payloads" if it.get("kind") == "payload" else "homebrews") or {}).get(key)
        lost = [f for f in FIELDS_400 + FIELDS_402 + FIELDS_403
                if isinstance(c, dict) and c.get(f) is not None and it.get(f) != c[f]]
        if lost:
            out.append("%s: %s" % (_item_key(it), ", ".join(lost)))
    return out


def shipped_curated(curated):
    """The curated table as the catalogue carries it: without the _README and without the maintainer's
    notes - every note_* of an entry that payloads.CURATED_FIELDS does not put on a row."""
    out = dict((k, v) for k, v in (curated or {}).items() if not k.startswith("_"))
    for group in ("payloads", "homebrews"):
        table = out.get(group)
        if isinstance(table, dict):
            out[group] = dict(
                (key, dict((f, v) for f, v in c.items()
                           if not f.startswith("note_") or f in P.CURATED_FIELDS)
                 if isinstance(c, dict) else c) for key, c in table.items())
    return out


def _item_key(it):
    return "%s/%s/%s" % (it.get("kind") or "", it.get("platform") or "", it.get("id") or "")


def keep_own_facts(cat, old):
    """OUR OWN BUILD CANNOT NAME ITSELF. The catalogue is inside the very files its two rows about this app are about, so
    with the new build in the folder - where an Update puts it - their sha256 and size were new after every build,
    and the next build changed them again. At one version both stay what the catalogue already says."""
    was = dict((_item_key(i), i) for i in (old or {}).get("items") or [] if isinstance(i, dict) and i.get("ours"))
    for i in cat.get("items") or []:
        o = was.get(_item_key(i)) if i.get("ours") and i.get("have") else None
        if o and o.get("have") and str(o.get("version") or "") == str(i.get("version") or ""):
            i.update(sha256=o.get("sha256") or "", size=o.get("size") or 0)


def name_carried(cat, curated, src):
    """WHAT THIS APP CARRIES IS LISTED AS THE FILE IT CARRIES, where the folder's copy is an older one: every PC without a
    copy, and every console, reads this row and gets the carried one. Named as an Update leaves it in the folder."""
    cfg = {"payloads": {"root": src}}
    for i in cat.get("items") or []:
        rel = P.ours_release(cfg, i, {}) if i.get("have") and P.is_carried(i) else {}
        a = rel["assets"][0] if rel.get("carried") else {}
        if not a or a["here"] != P.seed_source(i):
            continue
        ver_re = str((curated["payloads"].get(i.get("curated_key")) or {}).get("ver_re") or "")
        i.update(file=a["name"], path=i["path"].rpartition("/")[0] + "/" + a["name"], size=a["size"],
                 sha256=a["digest"].replace("sha256:", ""), version_from="file",
                 version=P.build_facts(a["here"], ver_re)[0] or rel["tag"].lstrip("vV"))


def describe_diff(old, new, limit=12):
    """What a regeneration would change, one line per difference (at most `limit`): a top-level key,
    or an item and the fields of it that differ - so a --check that fails says WHAT is stale."""
    out = []
    for k in sorted(set(old) | set(new)):
        if k != "items" and old.get(k) != new.get(k):
            out.append("%s: %r -> %r" % (k, old.get(k), new.get(k)) if k == "source_name"
                       else "%s differs" % k)
    o = dict((_item_key(i), i) for i in (old.get("items") or []) if isinstance(i, dict))
    n = dict((_item_key(i), i) for i in (new.get("items") or []) if isinstance(i, dict))
    for key in sorted(set(o) | set(n)):
        if key not in n:
            out.append("%s: no longer in the folder or the curated table" % key)
        elif key not in o:
            out.append("%s: new" % key)
        elif o[key] != n[key]:
            fields = sorted(f for f in set(o[key]) | set(n[key]) if o[key].get(f) != n[key].get(f))
            out.append("%s: %s" % (key, ", ".join(fields)))
    if not out and old != new:
        out.append("the order of the items or the file's text")
    if len(out) > limit:
        out = out[:limit] + ["... and %d more" % (len(out) - limit)]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=None,
                    help="the payloads folder to read (default: PMS_PAYLOAD_SRC, else this PC's "
                         "Mutant Shop folder, else its 3.99.5 Mutant Payloads & HomeBrews folder)")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--out", default=OUT,
                    help="the catalogue file to write, or with --check to compare against "
                         "(default web/assets/payloads-catalog.json)")
    a = ap.parse_args(argv)

    src, why = source_folder(a.src)
    print("gen_payload_catalog: reading %s (%s)" % (src, why))
    if not os.path.isdir(src):
        print("gen_payload_catalog: FAIL - the payloads folder is not on this PC: %s" % src)
        n = len(held(read_catalogue(a.out).get("items")))
        if n:
            print("  %s lists %d file(s) from it (have:true) - the folder it was generated from "
                  "is not on this PC" % (show(a.out), n))
        print("  " + WHAT_TO_DO)
        return 1

    with io.open(CURATED, encoding="utf-8") as f:
        curated = json.load(f)
    bad = refusals(curated)
    if bad:
        print("gen_payload_catalog: FAIL - %s says what no catalogue may (nothing was written):"
              % show(CURATED))
        for line in bad:
            print("   %s" % line)
        return 1
    kbad = known_refusals(P.known_versions())
    if kbad:
        print("gen_payload_catalog: FAIL - a proven build's firmware range cannot be read (nothing was written):")
        for line in kbad:
            print("   %s" % line)
        return 1
    cat = P.build(src, curated)
    cat["items"] = shipped_items(cat.get("items"))
    keep_own_facts(cat, read_catalogue(a.out))
    name_carried(cat, curated, src)
    n = len(held(cat["items"]))
    if not n:
        # AN EMPTY CATALOGUE IS NEVER A RESULT. A folder made empty (a fresh Mutant Shop tree, a
        # wrong --src) would otherwise give one that lists nothing this PC holds and offers every
        # item as a download - and --check would only say "not what the folder says".
        print("gen_payload_catalog: FAIL - found no payload or homebrew in %s" % src)
        print("  a catalogue made from it would list nothing this PC holds. " + WHAT_TO_DO)
        return 1
    lost = lost_fields(cat, curated)
    if lost:
        print("gen_payload_catalog: FAIL - fields of %s do not reach the catalogue (nothing was written):"
              % show(CURATED))
        for line in lost:
            print("   %s" % line)
        print("  copy them in companion/payloads.py, in apply_curated() and in _offer_row()")
        return 1
    cat["curated"] = shipped_curated(curated)
    cat["fw_known"] = fw_known_table(P.known_versions())
    text = json.dumps(cat, indent=1, sort_keys=True, ensure_ascii=False) + "\n"

    if a.check:
        if not os.path.exists(a.out):
            print("gen_payload_catalog: FAIL - %s does not exist" % show(a.out))
            return 1
        with io.open(a.out, encoding="utf-8") as f:
            have = f.read()
        if have != text:
            print("gen_payload_catalog: FAIL - the catalogue is not what the folder says")
            try:
                old = json.loads(have)
            except ValueError:
                old = {}
            for line in describe_diff(old if isinstance(old, dict) else {}, cat):
                print("   %s" % line)
            print("  rebuild it: python tools/gen_payload_catalog.py")
            return 1
        print("gen_payload_catalog: current (%d items, %d from the folder)" % (len(cat["items"]), n))
        return 0

    d = os.path.dirname(os.path.abspath(a.out))
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("gen_payload_catalog: wrote %s" % show(a.out))
    for k in sorted(cat["counts"]):
        print("   %-16s %d" % (k, cat["counts"][k]))
    missing = [i["id"] for i in cat["items"] if not i.get("curated")]
    if missing:
        print("   no curated entry (neutral state, no upstream): %s" % ", ".join(sorted(set(missing))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
