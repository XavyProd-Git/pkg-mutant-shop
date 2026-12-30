# -*- coding: utf-8 -*-
# PERTURBED: the PPSA-to-DLC block put back into filename_fallback -> fallback: a PPSA in a name is a base game, never DLC
# PERTURBED: the parts skip dropped (is_set_part always False) -> rename: parts of a set are never renamed (rules 2 and 3)
# PERTURBED: the install guard dropped (a title being installed is renamed anyway) -> rename: a title a PS5 is installing is not renamed (install guard)
# PERTURBED: aliases expire after 24 h -> rename: the old key still resolves 30 days later (aliases.json)
# PERTURBED: an unreadable console answer does not stop rules 3/3b -> rename: an unreadable console answer skips rules 3 and 3b this pass
# PERTURBED: the start guard dropped -> rename: a safe name without its id waits for the start guard
# PERTURBED: the served guard dropped -> rename: a file served in the last 15 minutes is not renamed, rename: ...nor after a restart (served.json)
# PERTURBED: the real-folder guard dropped -> rename: a file under a real folder is renamed only by the installed app
# PERTURBED: RENAME_ADD_TITLE ignored -> rename: with RENAME_ADD_TITLE off a bare id keeps its name
# PERTURBED: the hash entry is not moved -> rename: the hashes.json entry moves with the file
# PERTURBED: the header's unreadability ignored (an unreadable package named from its file name) -> rename: a package whose header cannot be read is never renamed
# PERTURBED: the entry platform guessed from a PPSA prefix again -> scan: a PS5 application package (no PPSA id) is PS5
# PERTURBED: a loose package labelled PS4 again -> scan: a package whose header cannot be read is loose with platform '' (never PS4)
# PERTURBED: an add-on's art taken for the cover before the game's -> scan: the cover is the game's own art even when an add-on sorts first
# PERTURBED: the LIH gate dropped -> library: a PS5 update is not offered while PS5_LIH_INSTALLABLE is False
# PERTURBED: split PS5 sets not recognised -> library: _0.._2 + _sc is ONE split item, parts in order, _sc last
# PERTURBED: a backport folder listed as a game -> library: a backport folder is not listed
# PERTURBED: folders judged by their name again (classify_folder ignored) -> library: a folder with sce_sys/param.json is PS5 whatever its name
# PERTURBED: misplaced files not reported -> library: game files in the main folder itself are reported, never cards
# PERTURBED: archives not grouped into sets -> library: a 168-volume RAR set is ONE archives entry and no card
# PERTURBED: pkg_base not set beside a backup -> library: a base .pkg beside a .ffpfsc backup is one entry, backup first, pkg_base
# PERTURBED: the scan ignores a PS5 header (filename fallback for every \x7FFIH) -> library: an installed PS5 package is ONE card with the installed game
# PERTURBED: _merge_peer_games defaults platform to PS4 again -> peers: a 3.99.5 peer's package it could not read stays its own card with platform ''
# PERTURBED: a Range read of the peer's file added to the merge -> peers: the merge reads nothing of a peer's files (zero /library/ requests)
# PERTURBED: a split set advertised with its key -> peers: a split PS5 set is advertised without a key - a 3.99.5 PC passes over it - and with its flag
# PERTURBED: another PC's split set given an address -> peers: ...and is one card there that says to merge the parts: no key, no address, not installable, peers: ...a 3.99.5 PC's split set is known by its files' names: one item, nothing of it installable
# PERTURBED: what another PC cannot install offered here -> peers: ...and is one card there that says to merge the parts: no key, no address, not installable, peers: a PS5 patch on another PC is not offered while PS5_LIH_INSTALLABLE is False, the game beside it is
# PERTURBED: a split set on a 3.99.5 PC not known by its files' names -> peers: ...a 3.99.5 PC's split set is known by its files' names: one item, nothing of it installable
# PERTURBED: a 3.99.5 PC's kinds believed -> peers: a PS5 game, its update and its add-on on a 3.99.5 PC are that here, on one card that has its game, peers: ...also when the title is on a console already
# PERTURBED: a 3.99.5 PC's update_only believed -> peers: a PS5 game, its update and its add-on on a 3.99.5 PC are that here, on one card that has its game
# PERTURBED: the name read for a PC that reads headers too -> peers: a PS4 add-on, an add-on whose own header says so and a backup keep the kind their PC gives them
# PERTURBED: _install hands another PC's split part over -> install: a split PS5 set on another PC is refused like one on this PC, whichever part is named
# PERTURBED: a split set left first on its card -> order: one PC's split set never hides another PC's whole package, whichever was asked first, order: a 3.99.5 PC's merged file sorts behind the parts - Install takes it, and the card is about it, order: ...also when the split set is this PC's own
# PERTURBED: a split update left last -> order: an update in one piece is taken before one that is split (Install takes the last update)
# PERTURBED: the card not about the file Install takes -> order: one PC's split set never hides another PC's whole package, whichever was asked first, order: ...nor when the two are on two PCs, whichever was asked first
# PERTURBED: another PC's files put into this PC's own library -> peers: another PC's files are never put into this PC's own library (it would advertise them as its own)
# PERTURBED: every package a name calls the game left one -> order: a 3.99.5 PC's add-on named by its content id is not the game, though it sorts before it, order: ...nor when the two are on two PCs, whichever was asked first, order: ...nor beside the game's backup: it stays the add-on it is there
# PERTURBED: a smaller package taken for the game too -> order: a 3.99.5 PC's add-on named by its content id is not the game, though it sorts before it
# PERTURBED: an add-on beside a backup taken for the game -> order: ...nor beside the game's backup: it stays the add-on it is there
# PERTURBED: what another PC's header says not believed -> order: ...nor when another PC read in its header that it is one
# PERTURBED: an installed game put back with an add-on -> order: ...and an installed game is not put back with an add-on, but with the game
# PERTURBED: a 3.99.5 PC's card named after its first file -> order: a 3.99.5 PC's add-on named by its content id is not the game, though it sorts before it
# PERTURBED: another PC's release in parts queued as its first part -> install: another PC's release in parts is queued whole, each part from its own address
# PERTURBED: another part looked for under the first one's key -> install: another PC's release in parts is queued whole, each part from its own address
# PERTURBED: another PC's incomplete release taken for a whole one -> install: ...and refused when one of its parts is missing there
# PERTURBED: /api/transfer defaults to PS4 again -> transfer: a package nobody can place is refused and nothing is copied
# PERTURBED: a copy from another PC named as that PC says -> transfer: whatever another PC calls a file, its copy is a plain name in the games folder
# PERTURBED: a file another PC gives no usable name takes the game's -> transfer: ...and one it gives no name at all does not take the game's, which is its word too
# PERTURBED: _install no longer refuses a split PS5 set -> install: a split PS5 set is refused (merge first)
# PERTURBED: _install no longer refuses a game folder for a PS4 -> install: a game folder is refused for a PS4
# PERTURBED: the memo dropped (every scan reads every package again) -> scan: the header is read once - a second scan reads no package again
# PERTURBED: a PS4 item's version read from VERSION instead of APP_VER -> scan: a PS4 package is listed exactly as 3.99.5 listed it, scan: a PS4 update's version is its APP_VER (01.04), never its VERSION (01.00)
# PERTURBED: the serve loop stops counting the bytes it sent -> serve: a request counts the bytes it sent beside the highest offset (A6.7)
# PERTURBED: the served log notes nothing -> serve: every request notes the file as served (the renamer's served guard), rename: a file served in the last 15 minutes is not renamed
# PERTURBED: an install no longer asks for a renamed file's present key -> install: a press with the name a file had before the renamer is taken for that file
# PERTURBED: a renamed file's old name is taken for it whatever the press is about -> install: ...but another PC's file of that name, with a title, size or content id of its own, is that PC's
# PERTURBED: registry_key no longer resolves an alias -> serve: a key the renamer retired is still served through its alias, rename: the old key still resolves 30 days later (aliases.json)
# PERTURBED: scan(rename=False) renames anyway -> rename: scan(rename=False) lists the folder and renames nothing (the doctor's scan)
# PERTURBED: the title fold dropped (non-ASCII becomes a dash) -> rename: a title is folded to ASCII and capped at 80
# PERTURBED: _rename_start_s honours PMS_RENAME_START_S outside test mode -> rename: outside test mode PMS_RENAME_START_S is ignored - the start guard stays 600 s
# PERTURBED: RENAME_START_S lowered from 600 to 60 -> rename: outside test mode PMS_RENAME_START_S is ignored - the start guard stays 600 s, rename: rule 3 waits until the process has been up 600 s (300 s: kept, 601 s: renamed)
# PERTURBED: a renamed file's own name always becomes its alias (another file's old key taken) -> rename: two packages with one name in two folders each keep their own old key
# PERTURBED: an old key's bytes counted under the new key only -> serve: ...and its bytes are counted under that old key (/api/served, the queue's own bucket)
# PERTURBED: a numbered part renamed while its set is still arriving (no _sc yet) -> rename: a split set still arriving (its _sc not there yet) keeps every part's name; a lone _0 is an ordinary name (the control)
# PERTURBED: the preview ignores a name that is already taken -> preview: a name already taken shows the name the renamer will really use - exactly its renames
# PERTURBED: an add-on's art cached once is never replaced by the game's -> scan: the game's own art replaces an add-on's once the game is here (a later scan), and stays
# PERTURBED: archive volumes not counted in library_signature -> library: an archive volume taken away changes the folder watcher's signature (a rescan follows)
# PERTURBED: game files in the main folder itself not counted in library_signature -> library: a game file put into the main folder itself, or taken out, changes the signature
"""Gate: the library reads a PS5 package like a PS4 one - one card per game, the right platform,
names with the game's name and id, and nothing renamed that must not be (4.0.0).

    python tools/test_library_scan.py              the checks (a few seconds)
    python tools/test_library_scan.py --perturb    every PERTURBED line above, each must go red

WHAT IS HELD (CONTRACT A3, A4, A5, A7, B8), on SYNTHETIC packages from tools/fixtures/pkg_builder.py
in temporary folders - never a real game, never the user's folders:

  scan      DIGGING_GAME.pkg and DIGGING-GAME-PPSA30552.pkg are both PPSA30552, PS5, base, titled
            from param.json; a PS5 game and its \\x7FLIH update are ONE entry with its cover; an
            add-on (0x21) is DLC; nothing labelled PS4 holds a PS5 package; nothing loose; a PS4
            package is listed exactly as 3.99.5 listed it (git show 8401f8a, run on the same files)
  fallback  only for an unreadable header: a PPSA in a name never means DLC; the platform comes
            from the first bytes, never "PS4" by default
  rename    rules 1-5 (plan_pkg_rename) and guards 6-12: served, installing, start time, real
            folders, aliases kept for ever, the hash entry moved, idempotent; the preview tool
            prints the same plan and opens nothing for writing
  library   an installed PS5 package is one card with the installed game (as a CUSA one is); a
            package beside a backup; the LIH gate; split PS5 sets; folders by their own files;
            misplaced files and archives reported, never cards
  peers     a 4.0.0 peer's header facts merge; a 3.99.5 peer's unreadable package stays its own card
            with platform ""; the merge reads no byte of a peer's file
  routes    /api/transfer and _install refuse what they cannot place, and copy nothing; a copy's name is
            a plain file name of this PC's, whatever the other PC calls it
"""
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time as _time
import types
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
WORK = tempfile.mkdtemp(prefix="pms-libscan-")
os.environ["PMS_TEST_MODE"] = "1"
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")
os.environ.pop("PMS_RENAME_START_S", None)
sys.path.insert(0, COMPANION)
sys.path.insert(0, os.path.join(HERE, "fixtures"))

SERVER_PATH = os.path.join(COMPANION, "server.py")
if "--server" in sys.argv:
    SERVER_PATH = sys.argv[sys.argv.index("--server") + 1]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S = _load("server", SERVER_PATH)
import pkg_builder as PB                                              # noqa: E402

REF_COMMIT = "8401f8a"
RESULTS = []
SAID = []
SKIPPED = []
PREVIEW_PATH = os.path.join(HERE, "rename_preview.py")
if "--preview" in sys.argv:
    PREVIEW_PATH = sys.argv[sys.argv.index("--preview") + 1]


def _has_history():
    """Is 3.99.5 (REF_COMMIT) in this copy's git history? A copy made from an archive of the
    repository has none; the one comparison with 3.99.5's own code is then skipped with a note."""
    try:
        r = subprocess.run(["git", "-C", ROOT, "cat-file", "-e", REF_COMMIT + "^{commit}"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


HISTORY = _has_history()
HISTORY_CHECKS = ("scan: a PS4 package is listed exactly as 3.99.5 listed it",)


def skip(name):
    SKIPPED.append(name)
    print("NOTE %s - skipped: this copy has no git history of 3.99.5 (%s) to compare with"
          % (name, REF_COMMIT))
S._real_print = lambda *a, **k: SAID.append(" ".join(str(x) for x in a))
S.payload_engine.live_catalog = lambda cfg, web: ({"items": []}, "")
S.ICON_DIR = os.path.join(WORK, "icons")
S.HASH_CACHE_PATH = os.path.join(WORK, "hashes.json")
S.ALIASES = S.AliasStore(os.path.join(WORK, "aliases.json"))
S.SERVED = S.ServedLog(os.path.join(WORK, "served.json"))


def ok(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    if not cond:
        print("FAIL %s\n      %s" % (name, str(detail)[:900]))


_N = [0]


def tmpdir(tag):
    _N[0] += 1
    d = os.path.join(WORK, "%02d-%s" % (_N[0], tag))
    os.makedirs(d)
    return d


AGE = 7200
DIG = dict(title_id="PPSA30552", title="A Game About Digging A Hole", content_version="01.100.000",
           cid="EP5049-PPSA30552_00-DIGGINGGAME00000")


def put(folder, name, data, age=AGE):
    return PB.write(os.path.join(folder, name), data, age)


def library(roots, **extra):
    cfg = {"library": dict({"local_paths": list(roots), "main_root": os.path.join(WORK, "no-main")},
                           **extra)}
    return S.Library(cfg)


def all_items(g):
    return (g.get("base") or []) + (g.get("updates") or []) + (g.get("dlc") or [])


def entry(games, tid):
    hits = [g for g in games if g.get("title_id") == tid]
    return hits[0] if len(hits) == 1 else None


class Env(object):
    """Set and restore environment / module attributes for one check."""

    def __init__(self, **env):
        self.env, self.saved, self.attrs = env, {}, []

    def attr(self, obj, name, value):
        self.attrs.append((obj, name, getattr(obj, name)))
        setattr(obj, name, value)
        return self

    def __enter__(self):
        for k, v in self.env.items():
            self.saved[k] = os.environ.get(k)
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        return self

    def __exit__(self, *a):
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        for obj, name, v in reversed(self.attrs):
            setattr(obj, name, v)


# ------------------------------------------------------------------------------------------------ #
# scan                                                                                             #
# ------------------------------------------------------------------------------------------------ #
def t_scan():
    root = tmpdir("scan")
    ps5, ps4 = os.path.join(root, "PS5"), os.path.join(root, "PS4")
    put(ps5, "DIGGING_GAME.pkg", PB.fih(**DIG))
    put(ps5, "DIGGING-GAME-PPSA30552.pkg", PB.fih(**DIG))
    put(ps5, "dig-update.pkg", PB.lih(title_id="PPSA30552", title=DIG["title"], cid=DIG["cid"],
                                      content_version="01.100.001", origin_version="01.100.000"))
    put(ps5, "costume.pkg", PB.fih(title_id="PPSA30552", title="Digging Costume", content_type=0x21,
                                   content_flags=0x02000000))
    put(ps5, "browser.pkg", PB.fih(title_id="MOUU12023", title="Test Browser", content_type=0x26,
                                   content_flags=0x06020000, cid="IV9999-MOUU12023_00-XXXXXXXXXXXXXXXX"))
    put(ps4, "racer.pkg", PB.cnt(title="Test Racer", title_id="CUSA00002"))
    lib = library([root])
    games = lib.scan()
    names = sorted(os.listdir(ps5))
    e = entry(games, "PPSA30552")
    base_files = sorted(i["file"] for i in (e or {}).get("base") or [])
    ok("scan: nothing was renamed (the start guard holds rule 3 back)",
       names == sorted(["DIGGING_GAME.pkg", "DIGGING-GAME-PPSA30552.pkg", "dig-update.pkg",
                        "costume.pkg", "browser.pkg"]), names)
    one = next((i for i in all_items(e or {}) if i["file"] == "DIGGING_GAME.pkg"), {})
    ok("scan: DIGGING_GAME.pkg is PPSA30552, PS5, base, its header's title",
       one.get("title_id") == "PPSA30552" and one.get("kind") == "base"
       and one.get("platform") == "PS5" and one.get("name") == DIG["title"], one)
    two = next((i for i in all_items(e or {}) if i["file"] == "DIGGING-GAME-PPSA30552.pkg"), {})
    ok("scan: DIGGING-GAME-PPSA30552.pkg is the same game, base - a PPSA in a name never means DLC",
       two.get("title_id") == "PPSA30552" and two.get("kind") == "base" and two.get("platform") == "PS5",
       two)
    ok("scan: a PS5 game and its update are ONE entry (update_only False, its cover)",
       e is not None and base_files == ["DIGGING-GAME-PPSA30552.pkg", "DIGGING_GAME.pkg"]
       and [i["file"] for i in e.get("updates") or []] == ["dig-update.pkg"]
       and e.get("update_only") is False and e.get("has_icon") is True and e.get("platform") == "PS5"
       and e.get("name") == DIG["title"],
       e and {k: e.get(k) for k in ("name", "platform", "update_only", "has_icon")})
    ok("scan: a PS5 add-on (0x21) is filed under dlc",
       e is not None and [i["file"] for i in e.get("dlc") or []] == ["costume.pkg"], e and e.get("dlc"))
    b = entry(games, "MOUU12023")
    ok("scan: a PS5 application package (no PPSA id) is PS5",
       b is not None and b.get("platform") == "PS5" and b["base"][0].get("platform") == "PS5",
       b and b.get("platform"))
    ok("scan: no entry labelled PS4 holds a PS5 package",
       not [g for g in games if g.get("platform") == "PS4"
            and any(i.get("wrapper") in ("fih", "lih") for i in all_items(g))],
       [(g.get("name"), g.get("platform")) for g in games])
    ok("scan: nothing is loose", all(g.get("title_id") for g in games),
       [g.get("name") for g in games if not g.get("title_id")])
    ok("scan: items carry the header's facts (platform, format, wrapper, install size, firmware, fake)",
       one.get("format") == "pkg" and one.get("wrapper") == "fih" and one.get("install_size") > 0
       and one.get("required_fw") == "12.40" and one.get("fake") is True
       and (e.get("updates") or [{}])[0].get("origin_version") == "01.100.000", one)
    ok("scan: the header is read once - a second scan reads no package again",
       _second_scan_reads(lib, root) == 0, "")


def _second_scan_reads(lib, root):
    seen = []
    real = S.pkg_meta.parse_pkg
    S.pkg_meta.parse_pkg = lambda *a, **k: (seen.append(a[0]), real(*a, **k))[1]
    try:
        lib.scan()
    finally:
        S.pkg_meta.parse_pkg = real
    return len(seen)


def git_blob(spec):
    """The bytes of `<commit>:<path>` from this repository's history. Read with `git cat-file --batch`
    (the object name goes in on stdin): reading a file out of git is not starting it."""
    r = subprocess.run(["git", "-C", ROOT, "cat-file", "--batch"], input=(spec + "\n").encode("utf-8"),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    head, _sep, rest = r.stdout.partition(b"\n")
    parts = head.split()
    if len(parts) != 3 or parts[1] != b"blob":
        raise RuntimeError("%s is not in this repository's history (%r)" % (spec, head[:80]))
    return rest[:int(parts[2])]


def t_ps4_as_3995():
    """The PS4 CNT lane is unchanged: 3.99.5's own Library over the same PS4 files."""
    root = tmpdir("ps4only")
    put(os.path.join(root, "PS4", "Racer"), "Test-Racer-CUSA00002.pkg", PB.cnt(title="Test Racer", title_id="CUSA00002"))
    # APP_VER and VERSION differ, as on a real PS4 update: the item's version is APP_VER (3.99.5).
    put(os.path.join(root, "PS4", "Racer"), "Test-Racer-CUSA00002-UPDATE-v01.04.pkg",
        PB.cnt(title="Test Racer", title_id="CUSA00002", category="gp", app_ver="01.04", version="01.00"))
    put(os.path.join(root, "PS4", "Racer"), "Test-Racer-Pack-CUSA00002-DLC.pkg",
        PB.cnt(title="Test Racer Pack", title_id="CUSA00002", category="ac"))
    put(os.path.join(root, "PS4"), "Other-Game-CUSA00003.pkg", PB.cnt(title="Other Game", title_id="CUSA00003"))
    new = library([root]).scan()
    upd = [i for g in new for i in g.get("updates") or [] if i.get("file") == "Test-Racer-CUSA00002-UPDATE-v01.04.pkg"]
    ok("scan: a PS4 update's version is its APP_VER (01.04), never its VERSION (01.00)",
       len(upd) == 1 and upd[0].get("version") == "01.04", upd)
    if not HISTORY:
        skip("scan: a PS4 package is listed exactly as 3.99.5 listed it")
        return
    try:
        raw = git_blob(REF_COMMIT + ":companion/server.py")
    except Exception as e:                                            # noqa: BLE001
        ok("scan: a PS4 package is listed exactly as 3.99.5 listed it", False, "no 3.99.5 reference: %r" % e)
        return
    d = tmpdir("ref3995")
    p = os.path.join(d, "server3995.py")
    with open(p, "wb") as f:
        f.write(raw)
    R = _load("server3995", p)
    R._real_print = lambda *a, **k: None
    R.ICON_DIR = os.path.join(d, "icons")
    old = R.Library({"library": {"local_paths": [root]}}).scan()
    extra_ok = {"platform", "format", "wrapper", "install_size", "required_fw", "fake", "origin_version"}
    diffs = []
    if len(new) != len(old):
        diffs.append(("count", len(new), len(old)))
    for a, b in zip(sorted(new, key=lambda g: g["title_id"]), sorted(old, key=lambda g: g["title_id"])):
        for k in set(a) | set(b):
            if k in ("base", "updates", "dlc"):
                for ia, ib in zip(a.get(k) or [], b.get(k) or []):
                    for kk in set(ia) | set(ib):
                        if kk in ib and ia.get(kk) != ib.get(kk):
                            diffs.append((a["title_id"], k, kk, ia.get(kk), ib.get(kk)))
                        if kk not in ib and kk not in extra_ok:
                            diffs.append((a["title_id"], k, "new key", kk))
                if len(a.get(k) or []) != len(b.get(k) or []):
                    diffs.append((a["title_id"], k, "len"))
            elif a.get(k) != b.get(k):
                diffs.append((a["title_id"], k, a.get(k), b.get(k)))
    ok("scan: a PS4 package is listed exactly as 3.99.5 listed it", not diffs and len(new) == 2, diffs[:6])


def t_cover():
    root = tmpdir("cover")
    dlc_art = b"\x89PNG\r\n\x1a\n" + b"DLC-PACK-ART" * 4
    put(root, "aaa_extra.pkg", PB.fih(title_id="PPSA11111", title="Cover Game Pack", content_type=0x21,
                                      content_flags=0x02000000, icon=dlc_art))
    put(root, "zzz_game.pkg", PB.fih(title_id="PPSA11111", title="Cover Game"))
    put(root, "only_addon.pkg", PB.fih(title_id="PPSA22222", title="Lonely Pack", content_type=0x21,
                                       content_flags=0x02000000, icon=dlc_art))
    library([root]).scan()

    def art(tid):
        try:
            return open(os.path.join(S.ICON_DIR, tid + ".png"), "rb").read()
        except OSError:
            return None
    ok("scan: the cover is the game's own art even when an add-on sorts first",
       art("PPSA11111") == PB.PNG_1X1, (art("PPSA11111") or b"")[:20])
    ok("scan: a title with no game package takes its add-on's art", art("PPSA22222") == dlc_art,
       (art("PPSA22222") or b"")[:20])
    late = tmpdir("cover-late")
    put(late, "late_pack.pkg", PB.fih(title_id="PPSA33333", title="Late Game Pack", content_type=0x21,
                                      content_flags=0x02000000, icon=dlc_art))
    lib = library([late])
    lib.scan()
    first = art("PPSA33333")
    put(late, "late_game.pkg", PB.fih(title_id="PPSA33333", title="Late Game"))
    lib.scan()
    then = art("PPSA33333")
    lib.scan()
    ok("scan: the game's own art replaces an add-on's once the game is here (a later scan), and stays",
       first == dlc_art and then == PB.PNG_1X1 and art("PPSA33333") == PB.PNG_1X1
       and not os.path.exists(os.path.join(S.ICON_DIR, "PPSA33333.addon")),
       ((first or b"")[:12], (then or b"")[:12]))


# ------------------------------------------------------------------------------------------------ #
# fallback                                                                                         #
# ------------------------------------------------------------------------------------------------ #
def t_fallback():
    fb = S.filename_fallback("DIGGING-GAME-PPSA30552.pkg")
    ok("fallback: a PPSA in a name is a base game, never DLC",
       fb["kind"] == "base" and fb["title_id"] == "PPSA30552", fb)
    root = tmpdir("fallback")
    fih_cut = put(root, "cut-PPSA30552.pkg", PB.fih(**DIG)[:0x18000])
    zero = put(root, "zero-CUSA00009.pkg", b"\x00" * 4096)
    cnt_cut = put(root, "cnt-CUSA00009.pkg", PB.cnt(title="X", title_id="CUSA00009")[:0x40])
    got = (S.filename_fallback("cut-PPSA30552.pkg", fih_cut)["platform"],
           S.filename_fallback("zero-CUSA00009.pkg", zero)["platform"],
           S.filename_fallback("cnt-CUSA00009.pkg", cnt_cut)["platform"],
           S.filename_fallback("zero-CUSA00009.pkg")["platform"])
    ok("fallback: the platform comes from the first bytes, never PS4 by default",
       got == ("PS5", "", "PS4", ""), got)
    v = S.filename_fallback("Some-Game-v01-002-000-PPSA15656.pkg")
    ok("fallback: a -vNN-NNN-NNN name is an update", v["kind"] == "update" and v["version"] == "01.002", v)
    junk = tmpdir("loose")
    put(junk, "mystery.pkg", b"\x00" * 4096)
    games = library([junk]).scan()
    ok("scan: a package whose header cannot be read is loose with platform '' (never PS4)",
       len(games) == 1 and games[0].get("title_id") is None and games[0].get("platform") == "",
       [(g.get("name"), g.get("platform")) for g in games])


# ------------------------------------------------------------------------------------------------ #
# rename                                                                                           #
# ------------------------------------------------------------------------------------------------ #
def ren(files, lib_kw=None, env_start="0", seen_before=None, before=None):
    """A temp library holding `files` {name: bytes}; runs the renamer once; returns (names, lib)."""
    root = tmpdir("ren")
    for n, data in files.items():
        put(root, n, data)
    lib = library([root], **(lib_kw or {}))
    if before:
        before(lib, root)
    with Env(PMS_RENAME_START_S=env_start):
        lib.normalise_pkg_names()
    return sorted(os.listdir(root)), lib, root


def t_rename_rules():
    names, _l, _r = ren({"Digging Game (fake) [site].pkg": PB.fih(**DIG)})
    ok("rename: an unsafe PS5 name gets Title-PPSA.....pkg from its header",
       names == ["A-Game-About-Digging-A-Hole-PPSA30552.pkg"], names)
    with Env().attr(S, "_PROCESS_STARTED_AT", _time.time()):
        names, _l, _r = ren({"DIGGING_GAME.pkg": PB.fih(**DIG)}, env_start=None)
    ok("rename: a safe name without its id waits for the start guard", names == ["DIGGING_GAME.pkg"], names)
    names, _l, _r = ren({"DIGGING_GAME.pkg": PB.fih(**DIG)})
    ok("rename: ...then gets -PPSA30552 appended, its own name kept",
       names == ["DIGGING_GAME-PPSA30552.pkg"], names)

    def aged(age):
        with Env().attr(S, "_PROCESS_STARTED_AT", _time.time() - age):
            got, _l2, _r2 = ren({"DIGGING_GAME.pkg": PB.fih(**DIG)}, env_start=None)
        return got
    young, grown = aged(300), aged(601)
    ok("rename: rule 3 waits until the process has been up 600 s (300 s: kept, 601 s: renamed)",
       young == ["DIGGING_GAME.pkg"] and grown == ["DIGGING_GAME-PPSA30552.pkg"], (young, grown))
    with Env(PMS_RENAME_START_S="0").attr(S.pcfolders, "test_mode", lambda: False):
        off = S.Library._rename_start_s()
    with Env(PMS_RENAME_START_S="0"):
        on = S.Library._rename_start_s()
    ok("rename: outside test mode PMS_RENAME_START_S is ignored - the start guard stays 600 s",
       off == 600.0 and on == 0.0, (off, on))
    names, _l, _r = ren({"EP5049-PPSA30552_00-DIGGINGGAME00000.pkg": PB.fih(**DIG)})
    names2, _l, _r = ren({"UP4321-00-0014691966945618-PPSA07064.pkg":
                          PB.fih(title_id="PPSA07064", title="Mickey Costume", content_type=0x21,
                                 content_flags=0x02000000, cid="UP4321-PPSA07064_00-0014691966945618")})
    names3, _l, _r = ren({"PPSA04239.pkg": PB.fih(title_id="PPSA04239", title="One Gun Guy")})
    ok("rename: a bare content id, a bare title id and the 3.99.5 shape get the game's name (rule 3b)",
       names == ["A-Game-About-Digging-A-Hole-PPSA30552.pkg"]
       and names2 == ["Mickey-Costume-PPSA07064-DLC-v01.000.000-0014691966945618.pkg"]
       and names3 == ["One-Gun-Guy-PPSA04239.pkg"], (names, names2, names3))
    with Env().attr(S, "RENAME_ADD_TITLE", False):
        names, _l, _r = ren({"EP5049-PPSA30552_00-DIGGINGGAME00000.pkg": PB.fih(**DIG)})
    ok("rename: with RENAME_ADD_TITLE off a bare id keeps its name",
       names == ["EP5049-PPSA30552_00-DIGGINGGAME00000.pkg"], names)
    names, _l, _r = ren({"One-Gun-Guy-PPSA04239.pkg": PB.fih(title_id="PPSA04239", title="One Gun Guy")})
    ok("rename: a name with its id is left alone", names == ["One-Gun-Guy-PPSA04239.pkg"], names)
    names, _l, _r = ren({"Broken Name (x).pkg": b"\x00" * 8192,
                         "Cut Name [x].pkg": PB.fih(**DIG)[:0x18000]})
    ok("rename: a package whose header cannot be read is never renamed",
       names == ["Broken Name (x).pkg", "Cut Name [x].pkg"], names)
    parts = {"Big Game Part 1.pkg": PB.fih(**DIG), "Big Game Part 2.pkg": b"\x01" * 4096,
             "BigSet_Part1.pkg": PB.fih(title_id="PPSA04239", title="One Gun Guy"),
             "BigSet_Part2.pkg": b"\x01" * 4096,
             "Split_0.pkg": PB.fih(title_id="PPSA15338", title="Split Game"),
             "Split_1.pkg": b"\x02" * 4096, "Split_sc.pkg": b"\x03" * 4096}
    names, _l, _r = ren(parts)
    ok("rename: parts of a set are never renamed (rules 2 and 3)", names == sorted(parts), names)
    arriving = {"Split Game_0.pkg": PB.fih(title_id="PPSA15338", title="Split Game"),
                "Split Game_1.pkg": b"\x02" * 4096,
                "Split-Two_0.pkg": PB.fih(title_id="PPSA15339", title="Split Two"),
                "Split-Two_1.pkg": b"\x02" * 4096,
                "Lone_0.pkg": PB.fih(title_id="PPSA15340", title="Lone Game")}
    names, _l, _r = ren(arriving)
    ok("rename: a split set still arriving (its _sc not there yet) keeps every part's name; a lone _0 "
       "is an ordinary name (the control)",
       names == sorted(["Split Game_0.pkg", "Split Game_1.pkg", "Split-Two_0.pkg", "Split-Two_1.pkg",
                        "Lone_0-PPSA15340.pkg"]), names)
    droot = tmpdir("norename")
    put(droot, "Digging Game (fake) [site].pkg", PB.fih(**DIG))
    with Env(PMS_RENAME_START_S="0"):
        dg = library([droot]).scan(rename=False)
    ok("rename: scan(rename=False) lists the folder and renames nothing (the doctor's scan)",
       os.listdir(droot) == ["Digging Game (fake) [site].pkg"] and len(dg) == 1
       and dg[0].get("title_id") == "PPSA30552", (os.listdir(droot), len(dg)))
    names, _l, _r = ren({"DIGGING_GAME.pkg": PB.fih(**DIG)})
    with Env(PMS_RENAME_START_S="0"):
        again = _l.normalise_pkg_names()
    ok("rename: a second pass renames nothing", again == [] and names == ["DIGGING_GAME-PPSA30552.pkg"],
       (again, names))


class _FakeFleet(object):
    def __init__(self, bridges):
        self.b = bridges

    def ids(self):
        return list(self.b)

    def bridge(self, cid):
        return self.b.get(cid)


def _ps5(rows):
    return types.SimpleNamespace(is_ps4=lambda: False, install_job_rows=lambda: rows)


def _ps4(job):
    return types.SimpleNamespace(is_ps4=lambda: True, engine_job=lambda: job)


def t_rename_guards():
    files = {"DIGGING_GAME.pkg": PB.fih(**DIG), "One_Gun.pkg": PB.fih(title_id="PPSA04239", title="One Gun Guy"),
             "racer.pkg": PB.cnt(title="Test Racer", title_id="CUSA00002")}

    def with_fleet(bridges):
        return lambda lib, root: setattr(lib, "fleet", _FakeFleet(bridges))
    names, _l, _r = ren(files, before=with_fleet({"ps5": _ps5({"PPSA30552": (1009, 5, 10, "x"),
                                                               "PPSA04239": (1036, 9, 9, "y")})}))
    ok("rename: a title a PS5 is installing is not renamed (install guard)",
       "DIGGING_GAME.pkg" in names and "One_Gun-PPSA04239.pkg" in names, names)
    names, _l, _r = ren(files, before=with_fleet({"ps5": _ps5(None)}))
    ok("rename: an unreadable console answer skips rules 3 and 3b this pass",
       names == sorted(files), names)
    names, _l, _r = ren(files, before=with_fleet({"ps4": _ps4({"active": True, "state": "downloading",
                                                               "title_id": "CUSA00002"})}))
    ok("rename: a title a PS4 job is installing is not renamed",
       "racer.pkg" in names and "DIGGING_GAME-PPSA30552.pkg" in names, names)
    # SERVED: in memory, and from served.json after a restart.
    names, _l, root = ren({"Served Name (x).pkg": PB.fih(**DIG)},
                          before=lambda lib, root: S.SERVED.note(os.path.join(root, "Served Name (x).pkg")))
    ok("rename: a file served in the last 15 minutes is not renamed", names == ["Served Name (x).pkg"], names)

    def from_file(age):
        def b(lib, root):
            p = os.path.join(WORK, "served-%d.json" % age)
            json.dump({os.path.normcase(os.path.abspath(os.path.join(root, "Served Name (x).pkg"))):
                       _time.time() - age}, open(p, "w", encoding="utf-8"))
            S.SERVED = S.ServedLog(p)                 # a fresh process reading what the last one wrote
        return b
    keep = S.SERVED
    try:
        names_recent, _l, _r = ren({"Served Name (x).pkg": PB.fih(**DIG)}, before=from_file(100))
        names_old, _l, _r = ren({"Served Name (x).pkg": PB.fih(**DIG)}, before=from_file(1000))
    finally:
        S.SERVED = keep
    ok("rename: ...nor after a restart (served.json)",
       names_recent == ["Served Name (x).pkg"] and names_old == ["A-Game-About-Digging-A-Hole-PPSA30552.pkg"],
       (names_recent, names_old))
    # A REAL FOLDER (through the seam): the config names it exactly, so guard_write would allow it in
    # test mode - only the "installed app only" rule (A5.9) keeps it.
    root_box = {}
    real_rr = S.pcfolders.real_root_of

    def seam(p):
        r = root_box.get("r")
        if r and os.path.normcase(os.path.abspath(str(p))).startswith(os.path.normcase(r)):
            return r
        return real_rr(p)

    def b_real(lib, root):
        root_box["r"] = root
    with Env().attr(S.pcfolders, "real_root_of", seam):
        names, _l, _r = ren({"Real Name (x).pkg": PB.fih(**DIG)}, before=b_real)
    ok("rename: a file under a real folder is renamed only by the installed app",
       names == ["Real Name (x).pkg"] and not S.pcfolders.real_writes_allowed(), names)


def t_alias_and_hash():
    root = tmpdir("alias")
    p = put(root, "DIGGING_GAME.pkg", PB.fih(**DIG))
    st = os.stat(p)
    hk = "%s|%d|%d" % (p, st.st_size, int(st.st_mtime))
    lib = library([root])
    lib.hashes = {hk: "c0ffee", "other|1|2": "beef"}
    json.dump(lib.hashes, open(S.HASH_CACHE_PATH, "w", encoding="utf-8"))
    lib.scan()                                     # the old key is in the registry first
    with Env(PMS_RENAME_START_S="0"):
        lib.scan()
    newp = os.path.join(root, "DIGGING_GAME-PPSA30552.pkg")
    nk = "%s|%d|%d" % (newp, st.st_size, int(st.st_mtime))
    disk = json.load(open(S.HASH_CACHE_PATH, encoding="utf-8"))
    ok("rename: the hashes.json entry moves with the file",
       lib.hashes.get(nk) == "c0ffee" and hk not in lib.hashes and disk.get(nk) == "c0ffee"
       and disk.get("other|1|2") == "beef", (sorted(lib.hashes), sorted(disk)))
    # 30 days later, in a new process (a fresh AliasStore reading aliases.json).
    later = _time.time() + 30 * 86400
    fake = types.SimpleNamespace(time=lambda: later)
    keep_t, keep_a = S.time, S.ALIASES
    try:
        S.time = type("T", (), {"time": staticmethod(lambda: later),
                                "__getattr__": lambda self, n: getattr(_time, n)})()
        S.ALIASES = S.AliasStore(keep_a.path())
        rk = S.registry_key(lib.file_registry, "DIGGING_GAME.pkg")
    finally:
        S.time, S.ALIASES = keep_t, keep_a
    ok("rename: the old key still resolves 30 days later (aliases.json)",
       rk == "DIGGING_GAME-PPSA30552.pkg" and fake.time() > 0, rk)


def t_alias_same_name():
    """Two packages with one name in two folders are "update.pkg" and "update.pkg.1": after both are
    renamed, each old key still names ITS file - never the other folder's."""
    root = tmpdir("samename")
    put(os.path.join(root, "PS4", "Alpha"), "update.pkg", PB.cnt(title="Alpha Game", title_id="CUSA11111"))
    put(os.path.join(root, "PS4", "Beta"), "update.pkg", PB.cnt(title="Beta Game", title_id="CUSA22222"))
    lib = library([root])
    lib.scan()                                     # the registry first (the start guard holds rule 3)
    keys = dict((k, v) for k, v in lib.file_registry.items()
                if os.path.normcase(v).startswith(os.path.normcase(root)))
    keep = S.ALIASES
    S.ALIASES = S.AliasStore(os.path.join(WORK, "aliases-samename.json"))
    try:
        with Env(PMS_RENAME_START_S="0"):
            lib.scan()
        got = {}
        for k, was in keys.items():
            p = S.alias_path(k)
            rk = S.registry_key(lib.file_registry, k)
            got[k] = (os.path.dirname(was), p and os.path.dirname(p),
                      rk and os.path.dirname(lib.file_registry.get(rk) or ""))
    finally:
        S.ALIASES = keep
    renamed = sorted(os.listdir(os.path.join(root, "PS4", "Alpha")) + os.listdir(os.path.join(root, "PS4", "Beta")))
    ok("rename: two packages with one name in two folders each keep their own old key",
       sorted(keys) == ["update.pkg", "update.pkg.1"]
       and renamed == ["update-CUSA11111.pkg", "update-CUSA22222.pkg"]
       and all(a == b == c for a, b, c in got.values()), (renamed, got))


def t_fold():
    a = S.safe_pkg_filename({"title": "Pokémon Ça Va ★ Édition", "title_id": "PPSA00001", "kind": "base"}, "x.pkg")
    long = S.safe_pkg_filename({"title": "Word " * 60, "title_id": "PPSA00002", "kind": "base"}, "y.pkg")
    ok("rename: a title is folded to ASCII and capped at 80",
       a == "Pokemon-Ca-Va-Edition-PPSA00001.pkg"
       and len(long[:-len("-PPSA00002.pkg")]) <= 80 and long.endswith("-PPSA00002.pkg"), (a, long))
    b = S.safe_pkg_filename({"title": "ゲーム", "title_id": "PPSA30552", "kind": "base",
                             "content_id": "EP5049-PPSA30552_00-DIGGINGGAME00000"}, "z.pkg")
    ok("rename: a title that folds to nothing uses the content id's label",
       b == "DIGGINGGAME00000-PPSA30552.pkg", b)
    c = S.safe_pkg_filename({}, "Rocket Knight UP0101-PPSA15338_00-0503752447745981.pkg")
    d = S.safe_pkg_filename({}, "One.Gun.Guy v01.000.000 (x).pkg")
    ok("rename: with no readable title a canonical content id is kept whole and dots stay",
       "UP0101-PPSA15338_00-0503752447745981" in c and c.count("PPSA15338") == 1
       and "One.Gun.Guy-v01.000.000" in d, (c, d))


def t_preview():
    root = tmpdir("preview")
    files = {"Digging Game (fake).pkg": PB.fih(**DIG), "DIGGING_GAME.pkg": PB.fih(**DIG),
             "EP5049-PPSA30552_00-DIGGINGGAME00000.pkg": PB.fih(**DIG),
             "Big Game Part 1.pkg": PB.fih(**DIG), "Big Game Part 2.pkg": b"\x01" * 64,
             "Broken (x).pkg": b"\x00" * 64, "Keep-PPSA30552.pkg": PB.fih(**DIG)}
    for n, data in files.items():
        put(root, n, data)
    want = []
    for n in sorted(files, key=lambda x: x.lower()):
        p = os.path.join(root, n)
        with open(p, "rb") as f:
            h = S.pkg_meta.read_header(f, os.path.getsize(p))
        new, why = S.plan_pkg_rename_why(None if h is None else (S.pkg_meta.parse_pkg(p) or {}), n, list(files))
        if new and new != n:
            want.append("%s -> %s  (%s)" % (n, new, why))
    spy = os.path.join(WORK, "spy.py")
    io.open(spy, "w", encoding="utf-8").write(
        "import os, runpy, sys\n"
        "ROOT = sys.argv[1]\n"
        "sys.path.append(sys.argv[3])\n"
        "writes = []\n"
        "def hook(ev, args):\n"
        "    if ev == 'open' and args and isinstance(args[0], str):\n"
        "        mode = args[1] if len(args) > 1 else None\n"
        "        fl = args[2] if len(args) > 2 else 0\n"
        "        w = (isinstance(mode, str) and any(c in mode for c in 'wax+')) or (isinstance(fl, int) and fl & (os.O_WRONLY | os.O_RDWR | os.O_CREAT))\n"
        "        if w and os.path.normcase(os.path.abspath(args[0])).startswith(os.path.normcase(ROOT)):\n"
        "            writes.append(args[0])\n"
        "    if ev in ('os.rename', 'os.remove', 'os.mkdir') and args and os.path.normcase(os.path.abspath(str(args[0]))).startswith(os.path.normcase(ROOT)):\n"
        "        writes.append((ev, args[0]))\n"
        "sys.addaudithook(hook)\n"
        "sys.argv = [sys.argv[2], ROOT]\n"
        "try:\n"
        "    runpy.run_path(sys.argv[0], run_name='__main__')\n"
        "except SystemExit:\n"
        "    pass\n"
        "print('WRITES %r' % (writes,))\n")
    env = dict(os.environ, PMS_TEST_MODE="1")
    r = subprocess.run([sys.executable, spy, root, PREVIEW_PATH, COMPANION],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, timeout=120)
    out = r.stdout.decode("utf-8", "replace").splitlines()
    got = [l for l in out if " -> " in l]
    ok("preview: tools/rename_preview.py prints the planner's own plan",
       [l.split("  (collision:")[0] for l in got] == want and len(want) == 3, (got, want, out[-4:]))
    # WHAT THE RENAMER THEN DOES, on a copy of the same folder: the preview's last word on every file
    # (the planned name, or the free name a collision gives it) is exactly what happens.
    copy = tmpdir("preview-copy")
    for n, data in files.items():
        put(copy, n, data)
    with Env(PMS_RENAME_START_S="0"):
        did = library([copy]).normalise_pkg_names()
    said = []
    for l in got:
        old, rest = l.split(" -> ", 1)
        final = rest.split("  (", 1)[0]
        if "(collision: would become " in rest:
            final = rest.split("(collision: would become ", 1)[1].rstrip(")")
        said.append((old, final))
    ok("preview: a name already taken shows the name the renamer will really use - exactly its renames",
       sorted(said) == sorted(did) and any("(collision: would become " in l for l in got)
       and any("1 collision(s)" in l for l in out), (said, did, out[-2:]))
    ok("preview: it opens nothing in the folder for writing",
       any(l.startswith("WRITES []") for l in out) and sorted(os.listdir(root)) == sorted(files),
       [l for l in out if l.startswith("WRITES")])
    kept = [l for l in out if "(kept:" in l]
    ok("preview: it names the files a guard keeps (a part of a set, an unreadable header)",
       any("Big Game Part 1.pkg" in l and "rule 5" in l for l in kept)
       and any("Broken (x).pkg" in l and "rule 1" in l for l in kept), kept)


# ------------------------------------------------------------------------------------------------ #
# library                                                                                          #
# ------------------------------------------------------------------------------------------------ #
def t_build_library():
    root = tmpdir("installed")
    put(root, "DIGGING_GAME.pkg", PB.fih(**DIG))
    put(root, "Test-Racer-CUSA00002.pkg", PB.cnt(title="Test Racer", title_id="CUSA00002"))
    lib = library([root])
    lib.scan()
    apps = [{"title_id": "PPSA30552", "name": DIG["title"], "platform": "PS5", "drive": "Extended Storage",
             "app_ver": "01.100.000", "size": 445448192, "content_id": DIG["cid"], "source": "installed"},
            {"title_id": "CUSA00002", "name": "Test Racer", "platform": "PS4", "drive": "Internal SSD",
             "app_ver": "01.00", "size": 1000, "source": "installed"}]
    br = types.SimpleNamespace(console_apps=lambda: apps, console_usb_packages=lambda: [])
    srv = types.SimpleNamespace(library=lib, fleet=types.SimpleNamespace(ids=lambda: ["ps5-0"],
                                                                        bridge=lambda cid: br))
    res = S.build_library(srv)
    p5 = [g for g in res["games"] if g.get("title_id") == "PPSA30552"]
    p4 = [g for g in res["games"] if g.get("title_id") == "CUSA00002"]
    ok("library: an installed PS5 package is ONE card with the installed game",
       len(p5) == 1 and p5[0].get("on_console") is True and p5[0].get("installed_on") == ["ps5-0"]
       and p5[0].get("platform") == "PS5" and len(res["games"]) == 2,
       [(g.get("name"), g.get("title_id"), g.get("platform"), g.get("on_console")) for g in res["games"]])
    ok("library: ...exactly as a CUSA package is (the control)",
       len(p4) == 1 and p4[0].get("on_console") is True and p4[0].get("installed_on") == ["ps5-0"], p4)
    ok("library: /api/library carries misplaced and archives",
       res.get("misplaced") == [] and res.get("archives") == [] and "misplaced_root" in res, sorted(res))


def t_pkg_base_and_lih():
    root = tmpdir("backup")
    put(root, "PPSA30552 - Digging.ffpfsc", b"PFSC" + b"\x00" * 1024)
    put(root, "DIGGING_GAME.pkg", PB.fih(**DIG))
    put(root, "dig-update.pkg", PB.lih(title_id="PPSA30552", title=DIG["title"], cid=DIG["cid"],
                                       content_version="01.100.001", origin_version="01.100.000"))
    lib = library([root])
    with Env().attr(S, "PS5_LIH_INSTALLABLE", False):
        e = entry(lib.scan(), "PPSA30552")
    ok("library: a base .pkg beside a .ffpfsc backup is one entry, backup first, pkg_base",
       e is not None and [i.get("kind") for i in e["base"]] == ["backup", "base"]
       and e.get("pkg_base") is True and e.get("lane") == "mount",
       e and ([i.get("file") for i in e["base"]], e.get("pkg_base")))
    upd = (e or {}).get("updates") or [{}]
    ok("library: a PS5 update is not offered while PS5_LIH_INSTALLABLE is False",
       upd[0].get("wrapper") == "lih" and upd[0].get("installable") is False, upd[0])
    with Env().attr(S, "PS5_LIH_INSTALLABLE", True):
        e2 = entry(lib.scan(), "PPSA30552")
    ok("library: ...and is offered with it True (H4 measured it, so that is what ships)",
       "installable" not in ((e2 or {}).get("updates") or [{}])[0] and S.PS5_LIH_INSTALLABLE is True,
       (e2 or {}).get("updates"))


def t_split():
    root = tmpdir("split")
    for n in ("Game-PPSA15338_0.pkg", "Game-PPSA15338_1.pkg", "Game-PPSA15338_2.pkg", "Game-PPSA15338_sc.pkg"):
        put(root, n, b"\x00" * 2048)
    solo = tmpdir("solo")
    for n in ("Solo-PPSA15339_0.pkg", "Solo-PPSA15339_1.pkg", "Solo-PPSA15339_2.pkg"):
        put(solo, n, b"\x00" * 2048)
    games = library([root, solo]).scan()
    e = entry(games, "PPSA15338")
    items = all_items(e or {})
    sp = items[0] if len(items) == 1 else {}
    ok("library: _0.._2 + _sc is ONE split item, parts in order, _sc last",
       sp.get("split_ps5") is True and sp.get("installable") is False
       and [p["file"] for p in sp.get("parts") or []] == ["Game-PPSA15338_0.pkg", "Game-PPSA15338_1.pkg",
                                                         "Game-PPSA15338_2.pkg", "Game-PPSA15338_sc.pkg"]
       and (sp.get("parts") or [{}])[-1].get("sc") is True, items)
    s2 = entry(games, "PPSA15339")
    ok("library: _0.._2 alone are three ordinary items",
       s2 is not None and len(all_items(s2)) == 3 and not any(i.get("split_ps5") for i in all_items(s2)),
       s2 and [i.get("file") for i in all_items(s2)])


def _write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    io.open(path, "w", encoding="utf-8").write(json.dumps(obj))


def t_folders():
    root = tmpdir("folders")
    app = os.path.join(root, "PS5", "Weird Name [PS4]")
    _write_json(os.path.join(app, "sce_sys", "param.json"),
                {"titleId": "PPSA77777", "contentId": "UP9999-PPSA77777_00-FOLDERGAME000000",
                 "contentVersion": "01.000.000",
                 "localizedParameters": {"defaultLanguage": "en-US", "en-US": {"titleName": "Folder Game"}}})
    open(os.path.join(app, "eboot.bin"), "wb").write(b"\x7fELF")
    dump = os.path.join(root, "PS4", "dump")
    os.makedirs(os.path.join(dump, "sce_sys"))
    open(os.path.join(dump, "sce_sys", "param.sfo"), "wb").write(
        PB.sfo([("APP_VER", "01.00"), ("CATEGORY", "gd"), ("TITLE", "Dump Game"), ("TITLE_ID", "CUSA05555")]))
    open(os.path.join(dump, "eboot.bin"), "wb").write(b"\x7fELF")
    bp = os.path.join(root, "PS5", "PPSA88888-backport")
    os.makedirs(os.path.join(bp, "fakelib"))
    os.makedirs(os.path.join(bp, "sce_module"))
    put(os.path.join(bp, "fakelib"), "inner.pkg", b"\x00" * 64)
    games = library([root]).scan()
    a = entry(games, "PPSA77777")
    ok("library: a folder with sce_sys/param.json is PS5 whatever its name",
       a is not None and a.get("platform") == "PS5" and a.get("name") == "Folder Game", a and a.get("platform"))
    d = entry(games, "CUSA05555")
    ok("library: a folder with sce_sys/param.sfo is a PS4 dump",
       d is not None and d.get("platform") == "PS4" and d.get("name") == "Dump Game", d)
    ok("library: a backport folder is not listed",
       not [g for g in games if "PPSA88888" in str(g.get("title_id")) or "inner" in str(g.get("name"))
            or "backport" in str(g.get("name"))],
       [(g.get("name"), g.get("title_id")) for g in games])


def t_misplaced_archives():
    main = tmpdir("main")
    lib_root = os.path.join(main, "Games")
    put(os.path.join(lib_root, "PS5"), "DIGGING_GAME.pkg", PB.fih(**DIG))
    put(main, "Lost.pkg", PB.fih(title_id="PPSA04239", title="One Gun Guy"))
    put(main, "Lost-PPSA15338.ffpfsc", b"PFSC" + b"\x00" * 64)
    lib = S.Library({"library": {"local_paths": [lib_root], "main_root": main}})
    games = lib.scan()
    ok("library: game files in the main folder itself are reported, never cards",
       lib.misplaced == ["Lost-PPSA15338.ffpfsc", "Lost.pkg"] and lib.misplaced_root == main
       and not [g for g in games if g.get("title_id") in ("PPSA04239", "PPSA15338")],
       (lib.misplaced, [g.get("title_id") for g in games]))
    lib2 = S.Library({"library": {"local_paths": [main], "main_root": main}})
    g2 = lib2.scan()
    ok("library: ...even when the main folder is itself a library root",
       not [g for g in g2 if g.get("title_id") in ("PPSA04239", "PPSA15338")] and len(lib2.misplaced) == 2,
       [g.get("title_id") for g in g2])
    root = tmpdir("archives")
    for i in range(1, 169):
        put(os.path.join(root, "PS4"), "Huge.part%03d.rar" % i, b"")
    put(os.path.join(root, "PS4"), "Other-CUSA01234.7z", b"7z\xbc\xaf\x27\x1c" + b"\x00" * 26)
    lib3 = library([root])
    g3 = lib3.scan()
    big = [a for a in lib3.archives if a.get("name", "").lower().startswith("huge")]
    oth = [a for a in lib3.archives if a.get("title_id") == "CUSA01234"]
    ok("library: a 168-volume RAR set is ONE archives entry and no card",
       len(big) == 1 and big[0].get("parts") == 168 and big[0].get("name") == "Huge.part001.rar"
       and len(oth) == 1 and not g3, (lib3.archives[:2], len(lib3.archives), len(g3)))


def t_signature():
    """The folder watcher's fingerprint sees what the library's two report lines show (B8, A3.11)."""
    main = tmpdir("sig")
    games = os.path.join(main, "Games")
    put(os.path.join(games, "PS5"), "DIGGING_GAME.pkg", PB.fih(**DIG))
    put(os.path.join(games, "PS4"), "Huge.part001.rar", b"r" * 64)
    put(os.path.join(games, "PS4"), "Huge.part002.rar", b"r" * 64)
    cfg = {"library": {"local_paths": [games], "main_root": main}}
    s0 = S.library_signature(cfg)
    os.remove(os.path.join(games, "PS4", "Huge.part002.rar"))
    s1 = S.library_signature(cfg)
    ok("library: an archive volume taken away changes the folder watcher's signature (a rescan follows)",
       s0 != s1, (len(s0), len(s1)))
    put(main, "Lost.pkg", PB.fih(title_id="PPSA04239", title="One Gun Guy"))
    s2 = S.library_signature(cfg)
    os.remove(os.path.join(main, "Lost.pkg"))
    s3 = S.library_signature(cfg)
    ok("library: a game file put into the main folder itself, or taken out, changes the signature",
       s1 != s2 and s3 == s1, (len(s1), len(s2), len(s3)))


# ------------------------------------------------------------------------------------------------ #
# peers                                                                                            #
# ------------------------------------------------------------------------------------------------ #
def t_peers():
    asked = []
    real_get, real_open = S.http_get_json, urllib.request.urlopen
    S.http_get_json = lambda url, timeout=3: (asked.append(url), None)[1]
    urllib.request.urlopen = lambda *a, **k: (asked.append(str(a[0] if a else "")), (_ for _ in ()).throw(OSError("no")))[1]
    try:
        installed = {"title_id": "PPSA38500", "name": "Grand Theft Auto VI", "platform": "PS5", "lane": "installed",
                     "on_console": True, "base": [], "updates": [], "dlc": [], "cheats": []}
        games, by_tid = [installed], {"PPSA38500": installed}
        new_peer = {"name": "Casita", "id": "p1", "games": [
            {"title_id": "PPSA38500", "name": "Grand Theft Auto VI", "platform": "PS5", "size": 9,
             "install_key": "Grand_Theft_Auto_VI.pkg",
             "items": [{"install_key": "Grand_Theft_Auto_VI.pkg", "kind": "base", "file": "Grand_Theft_Auto_VI.pkg",
                        "size": 9, "content_id": "EP1004-PPSA38500_00-GRANDTHEFTAUTO00",
                        "platform": "PS5", "wrapper": "fih"}]}]}
        S._merge_peer_games(new_peer, "http://10.255.0.79:8710/library/", games, by_tid)
        ok("peers: a 4.0.0 peer's package named without its id merges into the installed card",
           len(games) == 1 and [i["install_key"] for i in games[0]["base"]] == ["Grand_Theft_Auto_VI.pkg"]
           and games[0]["base"][0].get("wrapper") == "fih",
           [(g.get("name"), g.get("title_id"), [i.get("file") for i in g.get("base") or []]) for g in games])
        old_peer = {"name": "Old", "id": "p2", "games": [
            {"title_id": None, "name": "Hollow Knight Silksong", "platform": "PS4", "size": 7,
             "install_key": "Hollow_Knight_Silksong.pkg",
             "items": [{"install_key": "Hollow_Knight_Silksong.pkg", "kind": "base",
                        "file": "Hollow_Knight_Silksong.pkg", "size": 7}]}]}
        games2, by2 = [dict(installed, base=[])], {}
        by2["PPSA38500"] = games2[0]
        S._merge_peer_games(old_peer, "http://10.255.0.80:8710/library/", games2, by2)
        sep = [g for g in games2 if g.get("name") == "Hollow Knight Silksong"]
        ok("peers: a 3.99.5 peer's package it could not read stays its own card with platform ''",
           len(games2) == 2 and len(sep) == 1 and sep[0].get("platform") == "", [
               (g.get("name"), g.get("platform")) for g in games2])
    finally:
        S.http_get_json, urllib.request.urlopen = real_get, real_open
    ok("peers: the merge reads nothing of a peer's files (zero /library/ requests)",
       not [u for u in asked if "/library/" in u], asked)
    root = tmpdir("fed")
    put(root, "DIGGING_GAME.pkg", PB.fih(**DIG))
    lib = library([root])
    lib.scan()
    keep = S.payload_engine.fleet_summary
    S.payload_engine.fleet_summary = lambda cfg, web: []
    try:
        cfg = {"companion": {"port": 8710}, "federation": {"name": "t"}, "device": {"id": "d", "name": "t"}}
        doc = S.federation_self(types.SimpleNamespace(cfg=cfg, library=lib, peers=None,
                                                      fleet=types.SimpleNamespace(consoles=[])))
    finally:
        S.payload_engine.fleet_summary = keep
    g = next((x for x in doc.get("games") or [] if x.get("title_id") == "PPSA30552"), {})
    it = (g.get("items") or [{}])[0]
    ok("peers: federation_self advertises the header's facts (title id, platform, wrapper)",
       g.get("platform") == "PS5" and it.get("wrapper") == "fih" and it.get("platform") == "PS5"
       and it.get("kind") == "base" and it.get("content_id") == DIG["cid"], (g.get("platform"), it))


def advertised(*roots):
    """What this PC tells the others about a library of these folders (/api/federation's `games`)."""
    lib = library(list(roots))
    lib.scan()
    cfg = {"companion": {"port": 8710}, "federation": {"name": "t"}, "device": {"id": "d", "name": "t"}}
    with Env().attr(S.payload_engine, "fleet_summary", lambda cfg, web: []):
        doc = S.federation_self(types.SimpleNamespace(cfg=cfg, library=lib, peers=None,
                                                      fleet=types.SimpleNamespace(consoles=[])))
    return json.loads(json.dumps(doc["games"]))


def merged(games, name="Casita", into=None):
    """Those games as another PC's library merges them: the cards."""
    out = [dict(g) for g in (into or [])]
    S._merge_peer_games({"name": name, "id": name, "games": games}, "http://10.255.0.79:8710/library/", out,
                        dict((g["title_id"], g) for g in out if g.get("title_id")))
    return out


SPLIT_NAMES = ["Split-PPSA77777_0.pkg", "Split-PPSA77777_1.pkg", "Split-PPSA77777_sc.pkg"]


def t_peers_blocked():
    """What cannot be installed where the file is cannot be installed from another PC either (A3.7, A3.8, A7)."""
    root = tmpdir("fedsplit")
    for n in SPLIT_NAMES:
        put(root, n, b"\x00" * 2048)
    put(root, "dig-update.pkg", PB.lih(title_id="PPSA30552", title=DIG["title"], cid=DIG["cid"],
                                       content_version="01.100.001", origin_version="01.100.000"))
    put(root, "DIGGING_GAME.pkg", PB.fih(**DIG))
    with Env().attr(S, "PS5_LIH_INSTALLABLE", False):          # (a PC before H4, or one that has it off)
        ad = advertised(root)
    sp = next((g for g in ad if g["title_id"] == "PPSA77777"), {"items": [{}]})
    dig = next((g for g in ad if g["title_id"] == "PPSA30552"), {"items": []})
    ok("peers: a split PS5 set is advertised without a key - a 3.99.5 PC passes over it - and with its flag",
       sp["install_key"] == "" and [(i["install_key"], i["split_ps5"], i["installable"]) for i in sp["items"]]
       == [("", True, False)] and all(i["install_key"] and i["installable"] is (i["wrapper"] != "lih")
                                      for i in dig["items"]) and len(dig["items"]) == 2, (sp, dig))
    cards = merged(ad)
    b = entry(cards, "PPSA77777")["base"]
    ok("peers: ...and is one card there that says to merge the parts: no key, no address, not installable",
       len(b) == 1 and b[0].get("split_ps5") is True and b[0].get("installable") is False and b[0]["install_key"] == ""
       and b[0]["peer_url"] == "" and [p["install_key"] for p in b[0]["parts"]] == SPLIT_NAMES, b)
    old_dev = json.loads(json.dumps(ad))                   # (a build that sends the header but not the flag)
    for g in old_dev:
        for i in g["items"]:
            i.pop("installable", None)
    with Env().attr(S, "PS5_LIH_INSTALLABLE", False):
        d = entry(merged(ad), "PPSA30552")
        u2 = entry(merged(old_dev), "PPSA30552")["updates"]
    ok("peers: a PS5 patch on another PC is not offered while PS5_LIH_INSTALLABLE is False, the game beside it is",
       [i.get("installable") for i in d["updates"]] == [False] == [i.get("installable") for i in u2]
       and [i.get("installable") for i in d["base"]] == [None] and d["base"][0]["peer_url"].endswith("/DIGGING_GAME.pkg"),
       (d["updates"], u2, d["base"]))
    with Env().attr(S, "PS5_LIH_INSTALLABLE", True):
        ok("peers: ...and is offered with it True, whatever the other PC knew",
           "installable" not in entry(merged(ad), "PPSA30552")["updates"][0])
    # THE SAME SET ON A 3.99.5 PC: every part a package of its own there, filed as an add-on (the PPSA in its name).
    old = [{"title_id": "PPSA77777", "name": "Split", "platform": "PS5", "size": 6144, "update_only": True,
            "install_key": SPLIT_NAMES[0], "items": [{"install_key": n, "file": n, "kind": "dlc", "size": 2048}
                                                     for n in SPLIT_NAMES]}]
    g = entry(merged(old), "PPSA77777")
    ok("peers: ...a 3.99.5 PC's split set is known by its files' names: one item, nothing of it installable",
       len(all_items(g)) == 1 and g["base"][0].get("split_ps5") is True and g["base"][0]["peer_url"] == ""
       and g["base"][0]["size"] == 6144 and [p["install_key"] for p in g["base"][0]["parts"]] == SPLIT_NAMES, all_items(g))
    mine = {"title_id": "PPSA77777", "name": "Split", "platform": "PS5", "base": [
        {"install_key": SPLIT_NAMES[0], "file": SPLIT_NAMES[0], "kind": "base", "split_ps5": True}], "updates": [], "dlc": []}
    ok("peers: ...and the set this PC has too is listed once", len(merged(ad, into=[mine])[0]["base"]) == 1)


def t_peers_old_kinds():
    """A7: 3.99.5 filed every .pkg with a PPSA id in its name as an add-on - the game on that PC was an add-on without
    its game on this one. Its file's name says what it is; a PC that reads headers is believed."""
    def card(tid, items, **top):
        return merged([dict({"title_id": tid, "name": "Some Game", "platform": "PS5", "size": 5, "update_only": True,
                             "install_key": items[0][0], "items": [dict({"install_key": f, "file": f, "kind": k, "size": 5},
                                                                        **x) for f, k, x in items]}, **top)])[0]

    def kinds(g):
        return dict((b, [i["file"] for i in g[b]]) for b in ("base", "updates", "dlc"))
    g = card("PPSA04239", [("Some-Game-PPSA04239.pkg", "dlc", {}), ("Some-Game-PPSA04239-update-v01-002-000.pkg", "dlc", {}),
                           ("Some-Game-PPSA04239-dlc-SKINS.pkg", "dlc", {})])
    ok("peers: a PS5 game, its update and its add-on on a 3.99.5 PC are that here, on one card that has its game",
       kinds(g) == {"base": ["Some-Game-PPSA04239.pkg"], "updates": ["Some-Game-PPSA04239-update-v01-002-000.pkg"],
                    "dlc": ["Some-Game-PPSA04239-dlc-SKINS.pkg"]} and g["update_only"] is False
       and g["base"][0]["kind"] == "base", (kinds(g), g["update_only"]))
    inst = {"title_id": "PPSA04239", "name": "Some Game", "platform": "PS5", "lane": "installed", "update_only": True,
            "base": [], "updates": [], "dlc": []}
    g = merged([{"title_id": "PPSA04239", "name": "x", "install_key": "a", "items": [
        {"install_key": "Some-Game-PPSA04239.pkg", "file": "Some-Game-PPSA04239.pkg", "kind": "dlc", "size": 5}]}], into=[inst])[0]
    ok("peers: ...also when the title is on a console already", kinds(g)["base"] == ["Some-Game-PPSA04239.pkg"] and not g["dlc"]
       and g["update_only"] is False, kinds(g))
    g = card("CUSA01234", [("Skin-CUSA01234.pkg", "dlc", {})], platform="PS4")
    h = card("PPSA04239", [("Skin-PPSA04239.pkg", "dlc", {"wrapper": "fih", "platform": "PS5"})])
    b = card("PPSA04239", [("Some Game PPSA04239.ffpfsc", "backup", {"format": "ffpfsc"})], update_only=False, format="ffpfsc")
    ok("peers: a PS4 add-on, an add-on whose own header says so and a backup keep the kind their PC gives them",
       kinds(g)["dlc"] == ["Skin-CUSA01234.pkg"] and kinds(h)["dlc"] == ["Skin-PPSA04239.pkg"] and h["update_only"] is True
       and b["base"][0]["kind"] == "backup" and b["lane"] == "mount", (kinds(g), kinds(h), b))


def merged_all(pcs, into=None):
    """The cards after several PCs were merged, one after the other: [(its name, its games)]."""
    out = [dict(g) for g in (into or [])]
    by = dict((g["title_id"], g) for g in out if g.get("title_id"))
    for n, games in pcs:
        S._merge_peer_games({"name": n, "id": n, "games": json.loads(json.dumps(games))}, "http://%s:8710/library/" % n, out, by)
    return out


def page_takes(card):
    """What the panel's Install button takes of a card that is not installed, and the reason it says instead when it
    cannot: web/index.html's own primaryItem and installBlockKey, run in node."""
    src = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    fns = []
    for fn in ("primaryItem", "installBlockKey", "libWhyKey"):
        at = src.index("\nfunction %s(" % fn)
        end = src.index("\n", at + 1) if src[at + 1:src.index("\n", at + 1)].rstrip().endswith("}") else src.index("\n}", at) + 2
        fns.append(src[at:end])
    js = "var I18N={en:{}};%s\nvar g=%s,p=primaryItem(g,'none')||{};" % ("".join(fns), json.dumps(card))
    r = subprocess.run(["node", "-e", js + "console.log(JSON.stringify([(p.item||{}).file||'',p.kind||'',installBlockKey(g,p.item)]));"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
    return json.loads(r.stdout.decode("utf-8", "replace").strip().splitlines()[-1])


def old_pc(files, tid="PPSA77777", **top):
    """One title as a 3.99.5 PC advertises it: every package an add-on, the card named after the first file."""
    return [dict({"title_id": tid, "name": S.filename_fallback(files[0][0])["name"], "platform": "PS5", "size": files[0][1],
                  "update_only": True, "install_key": files[0][0], "items": [
                      {"install_key": f, "file": f, "kind": "update" if "update" in f else "dlc", "size": n} for f, n in files]}, **top)]


def t_peers_first_file():
    """INSTALL TAKES THE FIRST FILE OF A CARD, so the order the PCs - or the files of one - came in never decides whether
    the game can be installed: a split set is behind a whole package, and an add-on is never the game."""
    sp = dict(title_id="PPSA77777", title="Split Game", cid="EP0000-PPSA77777_00-SPLITGAME0000000")
    ra, rc = tmpdir("ordA"), tmpdir("ordC")
    for n in SPLIT_NAMES:
        put(ra, n, b"\x00" * 2048)
    whole = os.path.getsize(put(rc, "Split-Game-whole.pkg", PB.fih(**sp)))
    a, c = ("A", advertised(ra)), ("C", advertised(rc))
    got = [entry(merged_all(p), "PPSA77777") for p in ((a, c), (c, a))]
    ok("order: one PC's split set never hides another PC's whole package, whichever was asked first",
       all(page_takes(g) == ["Split-Game-whole.pkg", "base", ""] and [i.get("split_ps5") for i in g["base"]] == [None, True]
           and (g["name"], g["size"], g["source_pc"], g["update_only"]) == ("Split Game", whole, "C", False)
           and g["base"][0]["peer_url"] == "http://C:8710/library/Split-Game-whole.pkg" for g in got), got)
    g = merged_all([a])[0]
    ok("order: ...and a split set alone still says to merge its parts (control)",
       page_takes(g) == [SPLIT_NAMES[0], "base", "lib_split_pkg"], page_takes(g))
    g = merged_all([("Old", old_pc([(n, 2048) for n in SPLIT_NAMES] + [("Zplit-merged-PPSA77777.pkg", 6000)]))])[0]
    ok("order: a 3.99.5 PC's merged file sorts behind the parts - Install takes it, and the card is about it",
       page_takes(g) == ["Zplit-merged-PPSA77777.pkg", "base", ""] and (g["name"], g["size"]) == ("Zplit-merged", 6000), g)
    ups = [("Game-PPSA77777-update-v01-002-000.pkg", 9)] + [("Game-PPSA77777-update_%s.pkg" % x, 5) for x in ("0", "1", "sc")]
    g = merged_all([("Old", old_pc(ups))])[0]
    ok("order: an update in one piece is taken before one that is split (Install takes the last update)",
       page_takes(g) == [ups[0][0], "update", ""] and [i.get("split_ps5") for i in g["updates"]] == [True, None], g["updates"])
    # THIS PC'S OWN SPLIT SET, and the whole package on another. The library itself is not written to.
    lib = library([ra])
    lib.scan()
    before = json.dumps(lib.games, sort_keys=True)
    g = entry(merged_all([c], into=lib.games), "PPSA77777")
    ok("order: ...also when the split set is this PC's own", page_takes(g) == ["Split-Game-whole.pkg", "base", ""]
       and (g["name"], g["size"], g.get("remote")) == ("Split Game", whole, None), g)
    ok("peers: another PC's files are never put into this PC's own library (it would advertise them as its own)",
       json.dumps(lib.games, sort_keys=True) == before and len(g["base"]) == 2, lib.games)
    # WHICH OF A 3.99.5 PC'S PACKAGES IS THE GAME.
    skin, game = "EP0000-PPSA04239_00-SKINPACK00000001.pkg", "Some-Game-PPSA04239.pkg"

    def kinds(x):
        return [[(i["file"], i["kind"]) for i in x[b]] for b in ("base", "dlc")]
    want = [[(game, "base")], [(skin, "dlc")]]
    g = merged_all([("Old", old_pc([(skin, 65536), (game, 3 << 20)], "PPSA04239"))])[0]
    ok("order: a 3.99.5 PC's add-on named by its content id is not the game, though it sorts before it",
       kinds(g) == want and page_takes(g) == [game, "base", ""] and (g["name"], g["size"], g["update_only"])
       == ("Some-Game", 3 << 20, False), g)
    one, two = ("Old", old_pc([(skin, 65536)], "PPSA04239")), ("Old2", old_pc([(game, 3 << 20)], "PPSA04239"))
    got = [merged_all(p)[0] for p in ((one, two), (two, one))]
    ok("order: ...nor when the two are on two PCs, whichever was asked first",
       all(kinds(g) == want and (g["name"], g["size"], g["source_pc"]) == ("Some-Game", 3 << 20, "Old2") for g in got), got)
    bk = ("Some Game PPSA04239.ffpfsc", 1 << 20)              # (compressed, it can be smaller than an add-on)
    both = old_pc([bk, (skin, 2 << 20)], "PPSA04239", name="Some Game", update_only=False, format="ffpfsc")
    both[0]["items"][0].update(kind="backup", format="ffpfsc")
    both[0]["items"][1]["format"] = "ffpfsc"                  # (3.99.5 gives every file of the card the game's format)
    g = merged_all([("Old", both)])[0]
    ok("order: ...nor beside the game's backup: it stays the add-on it is there",
       kinds(g) == [[(bk[0], "backup")], [(skin, "dlc")]] and g["lane"] == "mount" and g["name"] == "Some Game", g)
    hdr = ("New", [{"title_id": "PPSA04239", "name": "Skin Pack", "platform": "PS5", "size": 65536, "update_only": True,
                    "install_key": skin, "items": [{"install_key": skin, "file": skin, "kind": "dlc", "size": 65536, "wrapper": "fih",
                                                    "platform": "PS5"}]}])
    got = [merged_all(p)[0] for p in ((one, hdr), (hdr, one))]
    ok("order: ...nor when another PC read in its header that it is one",
       all(kinds(g) == [[], [(skin, "dlc")]] and g["update_only"] is True and g["name"] == "Skin Pack" for g in got), got)
    inst = {"title_id": "PPSA04239", "name": "Some Game", "platform": "PS5", "lane": "installed", "on_console": True,
            "size": 3 << 20, "console_size": 3 << 20, "base": [], "updates": [], "dlc": []}
    got = [kinds(merged_all([p], into=[inst])[0]) for p in (one, two)]
    ok("order: ...and an installed game is not put back with an add-on, but with the game",
       got == [[[], [(skin, "dlc")]], [[(game, "base")], []]] and inst["base"] == [], got)


# ------------------------------------------------------------------------------------------------ #
# routes over HTTP: /api/transfer, /api/install                                                    #
# ------------------------------------------------------------------------------------------------ #
def t_routes():
    from http.server import ThreadingHTTPServer
    with io.open(os.environ["PMS_CONFIG"], "w", encoding="utf-8") as f:
        json.dump({"ps4_ip": "10.255.0.4", "device": {"id": "libscan-test", "name": "libscan-test"}}, f)
    cfg = S.load_config()
    ps4 = types.SimpleNamespace(is_ps4=lambda: True, name="PS4", ip="10.255.0.4",
                                already_installed=lambda *a, **k: None)
    fleet = types.SimpleNamespace(ids=lambda: ["ps4-0"], bridge=lambda cid: ps4,
                                  consoles=[{"id": "ps4-0", "ip": "10.255.0.4", "platform": "ps4"}])
    root = tmpdir("routes")
    for n in ("Game-PPSA15338_0.pkg", "Game-PPSA15338_1.pkg", "Game-PPSA15338_sc.pkg"):
        put(root, n, b"\x00" * 2048)
    fold = os.path.join(root, "PS4", "dump")
    os.makedirs(os.path.join(fold, "sce_sys"))
    open(os.path.join(fold, "sce_sys", "param.sfo"), "wb").write(
        PB.sfo([("CATEGORY", "gd"), ("TITLE", "Dump"), ("TITLE_ID", "CUSA05556")]))
    served_path = put(root, "Served-PPSA30552.pkg", PB.fih(**DIG))
    put(os.path.join(root, "PS4"), "Other-Game-CUSA00003.pkg", PB.cnt(title="Other Game", title_id="CUSA00003"))
    lib = S.Library(dict(cfg, library=dict(cfg.get("library") or {}, local_paths=[root])))
    lib.scan()
    added = []
    srv = ThreadingHTTPServer(("127.0.0.1", 0), S.Handler)
    srv.daemon_threads = True
    srv.cfg, srv.fleet, srv.library = cfg, fleet, lib
    srv.queue = types.SimpleNamespace(add=lambda task: (added.append(task), "job-%d" % len(added))[1],
                                      allow_ppc=False)
    srv.peers = types.SimpleNamespace(known=lambda: [], scan_async=lambda: None, scanning=False)
    srv.engine = types.SimpleNamespace(sources=[], resolve=lambda fn: (None, None, None))
    srv.transfers = {}
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % srv.server_address[1]
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def post(path, body):
        req = urllib.request.Request(base + path, data=json.dumps(body).encode("utf-8"), method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with opener.open(req, timeout=20) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode("utf-8"))
    fed = {"games": []}
    keep = S.build_federated_library
    S.build_federated_library = lambda s: fed
    try:
        fed["games"] = [{"title_id": None, "name": "Mystery", "platform": "", "source_pc": "Old",
                         "base": [{"install_key": "Mystery.pkg", "kind": "base", "file": "Mystery.pkg",
                                   "peer_url": "http://10.255.0.80:8710/library/Mystery.pkg", "size": 5}],
                         "updates": [], "dlc": []}]
        code, ans = post("/api/transfer", {"install_key": "Mystery.pkg"})
        ok("transfer: a package nobody can place is refused and nothing is copied",
           code == 409 and ans.get("error") == "platform_unknown" and "cannot tell which console" in
           str(ans.get("message")) and not added, (code, ans, added))
        fed["games"][0]["platform"] = "PS5"
        code, ans = post("/api/transfer", {"install_key": "Mystery.pkg"})
        ok("transfer: ...and one whose platform is known is queued under that console's folder (control)",
           code == 200 and len(added) == 1 and added[0]["dest"].rstrip("\\/").endswith("PS5"), (code, ans))
        # WHAT A COPY IS CALLED HERE is this PC's decision: the name is joined to the games folder and written.
        src = fed["games"][0]["base"][0]

        def named(file, key="Mystery.pkg", game="Mystery"):
            fed["games"][0]["name"] = game
            src.update(file=file, peer_url="http://10.255.0.80:8710/library/" + key)
            c, a = post("/api/transfer", {"install_key": "Mystery.pkg"})
            t = added.pop()
            # (the file name as the copy lane makes it, and where that is written)
            f = t.get("file") or (t.get("name") or "game") + ".pkg"
            here = os.path.normpath(os.path.join(t["dest"], f))
            return (f, c == 200 and a.get("ok") is True and os.path.dirname(here) == os.path.normpath(t["dest"])
                    and os.path.basename(here) == f and not set(f) & set('\\/:*?"<>|') and f[-1] not in ". ")
        got = [named(x) for x in ("..\\..\\evil.pkg", "/etc/x.pkg", "C:stream.pkg", "", "..")]
        ok("transfer: whatever another PC calls a file, its copy is a plain name in the games folder",
           got == [("evil.pkg", True), ("x.pkg", True), ("C_stream.pkg", True), ("Mystery.pkg", True), ("Mystery.pkg", True)],
           got)
        got = [named("..", key=k, game="..\\..\\evil") for k in ("..", "%2e%2e", "")]
        ok("transfer: ...and one it gives no name at all does not take the game's, which is its word too",
           got == [("game.pkg", True)] * 3, got)
        # ANOTHER PC'S SPLIT SET, asked for by any part's own key - a page that was open before this PC knew.
        fed["games"] = merged([{"title_id": "PPSA77777", "name": "Split", "platform": "PS5", "items": [
            {"install_key": "", "split_ps5": True, "installable": False, "file": SPLIT_NAMES[0], "kind": "base",
             "wrapper": "fih", "platform": "PS5", "parts": [{"install_key": n, "file": n} for n in SPLIT_NAMES]}]}])
        said = [post("/api/install", {"install_key": n, "console": "ps4-0", "kind": "base"}) for n in SPLIT_NAMES]
        ok("install: a split PS5 set on another PC is refused like one on this PC, whichever part is named",
           [(c, a.get("error"), a.get("message")) for c, a in said]
           == [(409, "split_pkg", "Split package: merge the parts before installing.")] * 3 and len(added) == 1, (said, added))
        # ANOTHER PC'S RELEASE IN PARTS (a set of packages, not a split one) is installed whole, like one on this PC.
        pn = ["Big-CUSA11111-part%d.pkg" % i for i in (1, 2)]
        fed["games"] = merged([{"title_id": "CUSA11111", "name": "Big", "platform": "PS4", "items": [
            {"install_key": pn[0], "file": pn[0], "kind": "base", "size": 30, "multi_part": True, "wrapper": "", "platform": "PS4",
             "parts": [{"install_key": n, "file": n, "size": 10 * (i + 1), "part": i + 1} for i, n in enumerate(pn)]}]}])
        code, ans = post("/api/install", {"install_key": pn[0], "console": "ps4-0", "kind": "base", "title_id": "CUSA11111",
                                          "name": "Big"})
        tasks = added[1:]
        del added[1:]
        ok("install: another PC's release in parts is queued whole, each part from its own address",
           ans.get("ok") is True and ans.get("parts") == 2 and [(t["url"], t["pkg_size"]) for t in tasks]
           == [("http://10.255.0.79:8710/library/" + n, 10 * (i + 1)) for i, n in enumerate(pn)], (code, ans, tasks))
        fed["games"][0]["base"][0]["parts"][1]["part"] = 3                  # (its part 2 is not on that PC)
        again = merged([{"title_id": "CUSA11111", "name": "Big", "platform": "PS4", "items": fed["games"][0]["base"]}])
        fed["games"] = again
        code, ans = post("/api/install", {"install_key": pn[0], "console": "ps4-0", "kind": "base", "title_id": "CUSA11111"})
        ok("install: ...and refused when one of its parts is missing there",
           code == 409 and ans.get("error") == "missing_part" and again[0]["base"][0].get("parts_gap") is True and len(added) == 1,
           (code, ans, added))
    finally:
        S.build_federated_library = keep
    split_key = next((i["install_key"] for g in lib.games for i in all_items(g) if i.get("split_ps5")), "")
    code, ans = post("/api/install", {"install_key": split_key, "console": "ps4-0", "kind": "base"})
    ok("install: a split PS5 set is refused (merge first)",
       split_key and code == 409 and ans.get("error") == "split_pkg", (split_key, code, ans))
    fkey = next((i["install_key"] for g in lib.games for i in all_items(g) if i.get("is_dir")), "")
    code, ans = post("/api/install", {"install_key": fkey, "console": "ps4-0", "kind": "backup",
                                      "dry_run": True})
    ok("install: a game folder is refused for a PS4",
       fkey and code == 400 and "game folder" in str(ans.get("message")), (fkey, code, ans))

    def get_range(key, rng):
        req = urllib.request.Request(base + "/library/" + key, headers={"Range": rng})
        try:
            with opener.open(req, timeout=20) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, b""
    keep_served = S.SERVED
    S.SERVED = S.ServedLog(os.path.join(WORK, "served-route.json"))
    try:
        code, body = get_range("Served-PPSA30552.pkg", "bytes=10-109")
        until = _time.time() + 5                     # (the server counts them after this end has read them)
        while not (srv.transfers.get("Served-PPSA30552.pkg") or {}).get("sent") and _time.time() < until:
            _time.sleep(0.01)
        b = srv.transfers.get("Served-PPSA30552.pkg|127.0.0.1") or {}
        ok("serve: a request counts the bytes it sent beside the highest offset (A6.7)",
           code == 206 and len(body) == 100 and b.get("max") == 110 and b.get("sent") == 100
           and (srv.transfers.get("Served-PPSA30552.pkg") or {}).get("sent") == 100, (code, b))
        ok("serve: every request notes the file as served (the renamer's served guard)",
           S.SERVED.served_within(served_path, 900), sorted(S.SERVED.at))
    finally:
        S.SERVED = keep_served
    S.ALIASES.add(["Gone-Name.pkg"], os.path.join(root, "Gone-Name.pkg"), served_path)
    code, body = get_range("Gone-Name.pkg", "bytes=0-15")
    ok("serve: a key the renamer retired is still served through its alias",
       code == 206 and body == open(served_path, "rb").read(16), code)
    try:
        with opener.open(base + "/api/served/Gone-Name.pkg?console=127.0.0.1", timeout=20) as r:
            asked = json.loads(r.read().decode("utf-8"))
    except Exception as e:                                            # noqa: BLE001
        asked = {"error": repr(e)}
    q = S.Queue.__new__(S.Queue)
    q.transfers = srv.transfers
    q.fleet = types.SimpleNamespace(bridge=lambda c: types.SimpleNamespace(ip="127.0.0.1", is_ps4=lambda: False))
    mine = q._progress({"id": "j", "key": "Gone-Name.pkg", "local_progress": True, "console": "c1"}) or {}
    ok("serve: ...and its bytes are counted under that old key (/api/served, the queue's own bucket)",
       asked.get("max") == 16 and asked.get("sent") == 16 and mine.get("max") == 16 and mine.get("sent") == 16,
       (asked, mine, sorted(srv.transfers)))
    reg = lib.file_registry
    ps4k = next((i["install_key"] for g in lib.games for i in (g.get("base") or [])
                 if g.get("platform") == "PS4" and str(i.get("install_key")).lower().endswith(".pkg")
                 and not i.get("parts") and not i.get("multi_part")), "")
    S.ALIASES.add(["Before-It-Was-Renamed.pkg"], os.path.join(root, "Before-It-Was-Renamed.pkg"), reg.get(ps4k) or "")
    n0 = len(added)
    code, ans = post("/api/install", {"install_key": "Before-It-Was-Renamed.pkg", "console": "ps4-0", "kind": "base",
                                      "name": "x"})
    got = added[n0:]
    del added[n0:]
    ok("install: a press with the name a file had before the renamer is taken for that file (a page open since then)",
       bool(ps4k) and ans.get("ok") is True and [t.get("key") for t in got] == [ps4k], (ps4k, code, ans, got))
    # ...AND ONLY FOR THAT FILE: another PC holds a different game under the name this one's had once.
    S.ALIASES.add(["update.pkg"], os.path.join(root, "update.pkg"), reg.get(ps4k) or "")
    g4 = next((g for g in lib.games for i in (g.get("base") or []) if i.get("install_key") == ps4k), {})
    i4 = next((i for i in (g4.get("base") or []) if i.get("install_key") == ps4k), {})
    there = "http://10.255.0.80:8710/library/update.pkg"
    fed = {"games": [{"title_id": "CUSA77777", "name": "Beta", "platform": "PS4", "source_pc": "PC B", "updates": [],
                      "dlc": [], "base": [{"install_key": "update.pkg", "peer_url": there, "size": 4321,
                                           "content_id": "UP0001-CUSA77777_00-BETABETABETABETA"}]}]}
    keep_fed, S.build_federated_library = S.build_federated_library, lambda srv_: fed
    try:
        seen = []
        for says in ({"title_id": "CUSA77777"}, {"title_id": g4.get("title_id"), "size": 4321},
                     {"content_id": "UP0001-CUSA77777_00-BETABETABETABETA"},
                     {"title_id": g4.get("title_id"), "content_id": i4.get("content_id"), "size": i4.get("size")}):
            n0 = len(added)
            code, ans = post("/api/install", dict({"install_key": "update.pkg", "console": "ps4-0", "kind": "base",
                                                   "name": "x"}, **says))
            got = added[n0:]
            del added[n0:]
            seen.append([there if there in (t.get("url"), t.get("peer_url")) else t.get("key") for t in got])
    finally:
        S.build_federated_library = keep_fed
    ok("install: ...but another PC's file of that name, with a title, size or content id of its own, is that PC's",
       seen == [[there], [there], [there], [ps4k]], (seen, g4.get("title_id"), i4))
    code, ans = post("/api/install", {"install_key": "Never-Was.pkg", "console": "ps4-0", "kind": "base", "name": "x"})
    ok("install: ...and one nobody ever had is refused with a sentence",
       code == 400 and ans.get("error") == "unknown install_key" and "rescan" in str(ans.get("message")), (code, ans))
    code, _b = get_range("Never-Was.pkg", "bytes=0-15")
    ok("serve: ...while a key nobody ever had is still a 404 (control)", code == 404, code)
    srv.shutdown()
    src = io.open(SERVER_PATH, encoding="utf-8").read()
    blk = src.split("if url and peer_item is not None and is_backup_item(peer_item, g):\n", 1)[-1][:1400]
    ok("install: the peer backup destination never files under PS4 by default (with its control)",
       "\"lane\": \"peer-mount\"" in blk and "plat = str(peer_item.get(\"platform\") or g.get(\"platform\") or \"\").upper()"
       in blk and "or \"PS4\")" not in blk, blk[:300])


# ------------------------------------------------------------------------------------------------ #
# perturbations                                                                                    #
# ------------------------------------------------------------------------------------------------ #
PERTURBATIONS = [
    ("the PPSA-to-DLC block put back into filename_fallback",
     [("    vm = re.search(r\"[-_]v(\\d{1,2})[-.](\\d{2,3})[-.](\\d{2,3})\", stem, re.IGNORECASE)\n    if vm:\n"
       "        kind, ver = \"update\", \"%02d.%s\" % (int(vm.group(1)), vm.group(2))\n",
       "    vm = re.search(r\"[-_]v(\\d{1,2})[-.](\\d{2,3})[-.](\\d{2,3})\", stem, re.IGNORECASE)\n    if vm:\n"
       "        kind, ver = \"update\", \"%02d.%s\" % (int(vm.group(1)), vm.group(2))\n"
       "    elif tid and tid.startswith(\"PPSA\") and kind == \"base\":\n        kind = \"dlc\"\n")],
     ["fallback: a PPSA in a name is a base game, never DLC"]),
    ("the parts skip dropped (is_set_part always False)",
     [("    if num is not None or split_ps5_member(fn, siblings) is not None:\n        return True\n"
       "    return split_numbered_sibling(fn, siblings)\n", "    return False\n")],
     ["rename: parts of a set are never renamed (rules 2 and 3)"]),
    ("the install guard dropped (a title being installed is renamed anyway)",
     [("                        if str((meta or {}).get(\"title_id\") or \"\").upper() in installs[1]:\n",
       "                        if False:\n")],
     ["rename: a title a PS5 is installing is not renamed (install guard)"]),
    ("aliases expire after 24 h",
     [("            ent = self._load_locked().get(key)\n            return ent.get(\"path\") if ent else None\n",
       "            ent = self._load_locked().get(key)\n"
       "            return ent.get(\"path\") if ent and time.time() - ent.get(\"at\", 0) < 86400 else None\n")],
     ["rename: the old key still resolves 30 days later (aliases.json)"]),
    ("an unreadable console answer does not stop rules 3/3b",
     [("                        if not installs[0]:\n                            continue\n", "")],
     ["rename: an unreadable console answer skips rules 3 and 3b this pass"]),
    ("the start guard dropped",
     [("        late_ok = (now - _PROCESS_STARTED_AT) >= self._rename_start_s()\n", "        late_ok = True\n")],
     ["rename: a safe name without its id waits for the start guard"]),
    ("the served guard dropped",
     [("                    if SERVED.served_within(ap, RENAME_SERVED_S, now):\n", "                    if False:\n")],
     ["rename: a file served in the last 15 minutes is not renamed", "rename: ...nor after a restart (served.json)"]),
    ("the real-folder guard dropped",
     [("                    if _rr and not pcfolders.real_writes_allowed():\n", "                    if False:\n")],
     ["rename: a file under a real folder is renamed only by the installed app"]),
    ("RENAME_ADD_TITLE ignored",
     [("        if not RENAME_ADD_TITLE:\n            return None, \"rule 3b: switched off\"\n", "")],
     ["rename: with RENAME_ADD_TITLE off a bare id keeps its name"]),
    ("the hash entry is not moved",
     [("        mapping = {old: new}\n        try:\n            h = self.hashes\n",
       "        mapping = {}\n        try:\n            h = self.hashes\n")],
     ["rename: the hashes.json entry moves with the file"]),
    ("the header's unreadability ignored (an unreadable package named from its file name)",
     [("                    meta = None if hdr is None else (facts.get(\"meta\") or {})\n",
       "                    meta = facts.get(\"meta\") or {}\n")],
     ["rename: a package whose header cannot be read is never renamed"]),
    ("the entry platform guessed from a PPSA prefix again",
     [("                \"platform\": base.get(\"platform\") or \"\",\n",
       "                \"platform\": \"PS5\" if str(tid).startswith(\"PPSA\") else \"PS4\",\n")],
     ["scan: a PS5 application package (no PPSA id) is PS5"]),
    ("a loose package labelled PS4 again",
     [("\"name\": it[\"name\"], \"region\": \"—\",\n                          \"platform\": it.get(\"platform\") or \"\",\n",
       "\"name\": it[\"name\"], \"region\": \"—\",\n                          \"platform\": \"PS4\",\n")],
     ["scan: a package whose header cannot be read is loose with platform '' (never PS4)"]),
    ("an add-on's art taken for the cover before the game's",
     [("                        if meta[\"kind\"] == \"base\":\n"
       "                            if not os.path.exists(icon_path) or os.path.exists(addon_art_mark(icon_path)):\n",
       "                        if True:\n"
       "                            if not os.path.exists(icon_path) or os.path.exists(addon_art_mark(icon_path)):\n")],
     ["scan: the cover is the game's own art even when an add-on sorts first"]),
    ("the LIH gate dropped",
     [("                        if item[\"wrapper\"] == \"lih\" and not PS5_LIH_INSTALLABLE:\n",
       "                        if False:\n")],
     ["library: a PS5 update is not offered while PS5_LIH_INSTALLABLE is False"]),
    ("split PS5 sets not recognised",
     [("                    sm = split_ps5_member(fn, files)\n", "                    sm = None\n")],
     ["library: _0.._2 + _sc is ONE split item, parts in order, _sc last"]),
    ("a backport folder listed as a game",
     [("                    if fkind == \"folder_backport\":\n                        claimed.append(d)\n                        continue\n", "")],
     ["library: a backport folder is not listed"]),
    ("folders judged by their name again (classify_folder ignored)",
     [("                    fv = filetypes.classify_folder(full)\n", "                    fv = {}\n")],
     ["library: a folder with sce_sys/param.json is PS5 whatever its name"]),
    ("misplaced files not reported",
     [("        misplaced, mroot = self._misplaced()\n", "        misplaced, mroot = [], \"\"\n")],
     ["library: game files in the main folder itself are reported, never cards"]),
    ("archives not grouped into sets",
     [("                            ak = (root, os.path.normcase(dirpath), ag[0])\n",
       "                            ak = (root, os.path.normcase(dirpath), fn.lower())\n")],
     ["library: a 168-volume RAR set is ONE archives entry and no card"]),
    ("pkg_base not set beside a backup",
     [("                    ex[\"pkg_base\"] = True\n", "                    pass\n")],
     ["library: a base .pkg beside a .ffpfsc backup is one entry, backup first, pkg_base"]),
    ("the scan ignores a PS5 header (filename fallback for every \\x7FFIH)",
     [("                    if meta and meta.get(\"title_id\"):\n                        n_parsed += 1\n",
       "                    if meta and meta.get(\"title_id\") and meta.get(\"wrapper\") == \"cnt\":\n                        n_parsed += 1\n")],
     ["library: an installed PS5 package is ONE card with the installed game"]),
    ("_merge_peer_games defaults platform to PS4 again",
     [("        else:\n            pplat = \"\"\n", "        else:\n            pplat = \"PS4\"\n")],
     ["peers: a 3.99.5 peer's package it could not read stays its own card with platform ''"]),
    ("a Range read of the peer's file added to the merge",
     [("        header_peer = any(\"wrapper\" in i for i in pitems)\n",
       "        header_peer = any(\"wrapper\" in i for i in pitems)\n"
       "        http_get_json(base_url + str(pg.get(\"install_key\") or \"\"))\n")],
     ["peers: the merge reads nothing of a peer's files (zero /library/ requests)"]),
    ("a split set advertised with its key",
     [("                items.append({\"install_key\": \"\" if split else it[\"install_key\"],\n",
       "                items.append({\"install_key\": it[\"install_key\"],\n")],
     ["peers: a split PS5 set is advertised without a key - a 3.99.5 PC passes over it - and with its flag"]),
    ("another PC's split set given an address",
     [("                out.update(install_key=\"\", peer_url=\"\", split_ps5=True, parts=parts)\n",
       "                out.update(split_ps5=True, parts=parts)\n")],
     ["peers: ...and is one card there that says to merge the parts: no key, no address, not installable",
      "peers: ...a 3.99.5 PC's split set is known by its files' names: one item, nothing of it installable"]),
    ("what another PC cannot install offered here",
     [("                out[\"installable\"] = False\n            return out\n",
       "                pass\n            return out\n")],
     ["peers: ...and is one card there that says to merge the parts: no key, no address, not installable",
      "peers: a PS5 patch on another PC is not offered while PS5_LIH_INSTALLABLE is False, the game beside it is"]),
    ("a split set on a 3.99.5 PC not known by its files' names",
     [("            return bool(it.get(\"split_ps5\")) or split_ps5_member(it.get(\"file\"), _parts) is not None\n",
       "            return bool(it.get(\"split_ps5\"))\n")],
     ["peers: ...a 3.99.5 PC's split set is known by its files' names: one item, nothing of it installable"]),
    ("a 3.99.5 PC's kinds believed",
     [("                return filename_fallback(part[0] + \".pkg\" if part else str(it[\"file\"]))[\"kind\"]\n            return k\n",
       "                return k\n            return k\n")],
     ["peers: a PS5 game, its update and its add-on on a 3.99.5 PC are that here, on one card that has its game",
      "peers: ...also when the title is on a console already"]),
    ("a 3.99.5 PC's update_only believed",
     [("              \"update_only\": (not buckets[\"base\"]) or (header_peer and bool(pg.get(\"update_only\"))),\n",
       "              \"update_only\": (not buckets[\"base\"]) or bool(pg.get(\"update_only\")),\n")],
     ["peers: a PS5 game, its update and its add-on on a 3.99.5 PC are that here, on one card that has its game"]),
    ("the name read for a PC that reads headers too",
     [("            if (not header_peer and str(tid or \"\").upper().startswith(\"PPSA\") and k in",
       "            if (str(tid or \"\").upper().startswith(\"PPSA\") and k in")],
     ["peers: a PS4 add-on, an add-on whose own header says so and a backup keep the kind their PC gives them"]),
    ("_install hands another PC's split part over",
     [("                    if it.get(\"split_ps5\") and any(key == p.get(\"install_key\")\n",
       "                    if False and any(key == p.get(\"install_key\")\n")],
     ["install: a split PS5 set on another PC is refused like one on this PC, whichever part is named"]),
    ("a split set left first on its card",
     [("    games.sort(key=lambda i: i.get(\"installable\") is False)\n",
       "")],
     ["order: one PC's split set never hides another PC's whole package, whichever was asked first",
      "order: a 3.99.5 PC's merged file sorts behind the parts - Install takes it, and the card is about it",
      "order: ...also when the split set is this PC's own"]),
    ("a split update left last",
     [("    updates.sort(key=lambda i: not i.get(\"split_ps5\"))\n",
       "")],
     ["order: an update in one piece is taken before one that is split (Install takes the last update)"]),
    ("the card not about the file Install takes",
     [("            if was is not None and now is not was:\n",
       "            if False:\n")],
     ["order: one PC's split set never hides another PC's whole package, whichever was asked first",
      "order: ...nor when the two are on two PCs, whichever was asked first"]),
    ("another PC's files put into this PC's own library",
     [("                g[bucket] = list(g[bucket]) if isinstance(g.get(bucket), list) else []\n",
       "                g[bucket] = g[bucket] if isinstance(g.get(bucket), list) else []\n")],
     ["peers: another PC's files are never put into this PC's own library (it would advertise them as its own)"]),
    ("every package a name calls the game left one",
     [("kind_there=i.get(\"kind\")) for i in pitems]\n",
       "kind_there=None) for i in pitems]\n")],
     ["order: a 3.99.5 PC's add-on named by its content id is not the game, though it sorts before it",
      "order: ...nor when the two are on two PCs, whichever was asked first",
      "order: ...nor beside the game's backup: it stays the add-on it is there"]),
    ("a smaller package taken for the game too",
     [("key in known or size < top or size * 10",
       "key in known or size * 10")],
     ["order: a 3.99.5 PC's add-on named by its content id is not the game, though it sorts before it"]),
    ("an add-on beside a backup taken for the game",
     [("        if there and (backup or key in known",
       "        if there and (key in known")],
     ["order: ...nor beside the game's backup: it stays the add-on it is there"]),
    ("what another PC's header says not believed",
     [("        if there and (backup or key in known or size",
       "        if there and (backup or size")],
     ["order: ...nor when another PC read in its header that it is one"]),
    ("an installed game put back with an add-on",
     [(" or size * 10 < num(g.get(\"console_size\"))):\n",
       "):\n")],
     ["order: ...and an installed game is not put back with an add-on, but with the game"]),
    ("a 3.99.5 PC's card named after its first file",
     [("            return (filename_fallback(str(it.get(\"file\") or \"\"))[\"name\"]\n                    if it.get(\"kind_there\")",
       "            return (filename_fallback(str(it.get(\"file\") or \"\"))[\"name\"]\n                    if False and it.get(\"kind_there\")")],
     ["order: a 3.99.5 PC's add-on named by its content id is not the game, though it sorts before it"]),
    ("another PC's release in parts queued as its first part",
     [("            for cand in (srv.library.games if url or key in srv.library.file_registry\n",
       "            for cand in (srv.library.games if True\n")],
     ["install: another PC's release in parts is queued whole, each part from its own address"]),
    ("another part looked for under the first one's key",
     [("                    if it.get(\"peer_url\") and (_pt or it.get(\"install_key\") == key):\n",
       "                    if it.get(\"peer_url\") and it.get(\"install_key\") == key:\n")],
     ["install: another PC's release in parts is queued whole, each part from its own address"]),
    ("another PC's incomplete release taken for a whole one",
     [("                out[\"parts_gap\"] = nums != list(range(nums[0], nums[0] + len(nums))) if nums else False\n",
       "                pass\n")],
     ["install: ...and refused when one of its parts is missing there"]),
    ("/api/transfer defaults to PS4 again",
     [("            plat = str(item.get(\"platform\") or src_game.get(\"platform\") or \"\").upper()\n",
       "            plat = str(item.get(\"platform\") or src_game.get(\"platform\") or \"PS4\").upper()\n")],
     ["transfer: a package nobody can place is refused and nothing is copied"]),
    ("a copy from another PC named as that PC says",
     [("                                 \"file\": peer_file_name(item, item[\"peer_url\"]),\n",
       "                                 \"file\": item.get(\"file\"),\n")],
     ["transfer: whatever another PC calls a file, its copy is a plain name in the games folder"]),
    ("a file another PC gives no usable name takes the game's",
     [("            or \"game.pkg\")\n", "            or \"\")\n")],
     ["transfer: ...and one it gives no name at all does not take the game's, which is its word too"]),
    ("_install no longer refuses a split PS5 set",
     [("            if parts_item and parts_item.get(\"split_ps5\"):\n", "            if False:\n")],
     ["install: a split PS5 set is refused (merge first)"]),
    ("_install no longer refuses a game folder for a PS4",
     [("        if _fp and os.path.isdir(_fp):\n", "        if False:\n")],
     ["install: a game folder is refused for a PS4"]),
    ("the memo dropped (every scan reads every package again)",
     [("        if hit is not None:\n            return hit\n        hdr = None\n", "        hdr = None\n")],
     ["scan: the header is read once - a second scan reads no package again"]),
    ("a PS4 item's version read from VERSION instead of APP_VER",
     [("\"kind\": meta[\"kind\"], \"version\": meta[\"app_ver\"] or meta[\"version\"],",
       "\"kind\": meta[\"kind\"], \"version\": meta[\"version\"],")],
     ["scan: a PS4 package is listed exactly as 3.99.5 listed it",
      "scan: a PS4 update's version is its APP_VER (01.04), never its VERSION (01.00)"]),
    ("the serve loop stops counting the bytes it sent",
     [("                    agg[\"sent\"] = agg.get(\"sent\", 0) + len(buf)\n", "")],
     ["serve: a request counts the bytes it sent beside the highest offset (A6.7)"]),
    ("the served log notes nothing",
     [("            self.at[self._k(path)] = now\n", "            pass\n")],
     ["serve: every request notes the file as served (the renamer's served guard)",
      "rename: a file served in the last 15 minutes is not renamed"]),
    ("an install no longer asks for a renamed file's present key",
     [("            _rk0 = registry_key(_reg0, str(key))\n", "            _rk0 = None\n")],
     ["install: a press with the name a file had before the renamer is taken for that file (a page open since then)"]),
    ("a renamed file's old name is taken for it whatever the press is about",
     [("            if _rk0 and pressed_file_is(srv.library, _rk0, body):\n", "            if _rk0:\n")],
     ["install: ...but another PC's file of that name, with a title, size or content id of its own, is that PC's"]),
    ("registry_key no longer resolves an alias",
     [("    p = alias_path(raw)\n    if p:\n", "    p = None\n    if p:\n")],
     ["serve: a key the renamer retired is still served through its alias",
      "rename: the old key still resolves 30 days later (aliases.json)"]),
    ("scan(rename=False) renames anyway",
     [("        if rename:\n            try:\n                self.normalise_pkg_names(seen=seen)\n",
       "        if True:\n            try:\n                self.normalise_pkg_names(seen=seen)\n")],
     ["rename: scan(rename=False) lists the folder and renames nothing (the doctor's scan)"]),
    ("the title fold dropped (non-ASCII becomes a dash)",
     [("    s = \"\".join(_ASCII_FOLD.get(c, c) for c in str(title or \"\"))\n",
       "    s = str(title or \"\")\n")],
     ["rename: a title is folded to ASCII and capped at 80"]),
    ("_rename_start_s honours PMS_RENAME_START_S outside test mode",
     [("        if pcfolders.test_mode():\n            e = (os.environ.get(\"PMS_RENAME_START_S\")",
       "        if True:\n            e = (os.environ.get(\"PMS_RENAME_START_S\")")],
     ["rename: outside test mode PMS_RENAME_START_S is ignored - the start guard stays 600 s"]),
    ("RENAME_START_S lowered from 600 to 60",
     [("\nRENAME_START_S = 600\n", "\nRENAME_START_S = 60\n")],
     ["rename: outside test mode PMS_RENAME_START_S is ignored - the start guard stays 600 s",
      "rename: rule 3 waits until the process has been up 600 s (300 s: kept, 601 s: renamed)"]),
    ("a renamed file's own name always becomes its alias (another file's old key taken)",
     [("        if owner is None or owner == old or pcfolders.real_paths_equal(owner, old):\n            keys.add(bk)\n",
       "        keys.add(bk)\n")],
     ["rename: two packages with one name in two folders each keep their own old key"]),
    ("an old key's bytes counted under the new key only",
     [("        if rk not in (raw, quote(raw)):\n            also = [_buckets(quote(raw))]\n", "")],
     ["serve: ...and its bytes are counted under that old key (/api/served, the queue's own bucket)"]),
    ("a numbered part renamed while its set is still arriving (no _sc yet)",
     [("    return split_numbered_sibling(fn, siblings)\n", "    return False\n")],
     ["rename: a split set still arriving (its _sc not there yet) keeps every part's name; a lone _0 "
      "is an ordinary name (the control)"]),
    ("the preview ignores a name that is already taken",
     [("preview", "                target = S.rename_target(dirpath, new, exists=exists)\n",
       "                target = os.path.join(dirpath, new)\n")],
     ["preview: a name already taken shows the name the renamer will really use - exactly its renames"]),
    ("an add-on's art cached once is never replaced by the game's",
     [("                            if not os.path.exists(icon_path) or os.path.exists(addon_art_mark(icon_path)):\n",
       "                            if not os.path.exists(icon_path):\n")],
     ["scan: the game's own art replaces an add-on's once the game is here (a later scan), and stays"]),
    ("archive volumes not counted in library_signature",
     [("                    if archive_group(fn):\n                        arch_n += 1\n",
       "                    if False:\n                        arch_n += 1\n")],
     ["library: an archive volume taken away changes the folder watcher's signature (a rescan follows)"]),
    ("game files in the main folder itself not counted in library_signature",
     [("    mis, mroot = misplaced_game_files(cfg)\n    mis_b = 0\n", "    mis, mroot = [], \"\"\n    mis_b = 0\n")],
     ["library: a game file put into the main folder itself, or taken out, changes the signature"]),
]


PERTURB_FILES = {"server": os.path.join(COMPANION, "server.py"),
                 "preview": os.path.join(HERE, "rename_preview.py")}


def perturb():
    """Each entry's replacements are (old, new) in companion/server.py, or ("preview", old, new) in
    tools/rename_preview.py; the patched copy is run through this test with --server / --preview."""
    srcs = dict((k, io.open(p, encoding="utf-8").read()) for k, p in PERTURB_FILES.items())
    bad = []
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
    for label, reps, reds in PERTURBATIONS:
        if only and only not in label:
            continue
        texts = dict(srcs)
        touched = set()
        for rep in reps:
            which, old, new = rep if len(rep) == 3 else ("server",) + tuple(rep)
            n = texts[which].count(old)
            if n != 1:
                bad.append("%s: its replacement matched %d times" % (label, n))
                texts = None
                break
            texts[which] = texts[which].replace(old, new)
            touched.add(which)
        if texts is None:
            print("%-90s %s" % (label[:90], "UNMATCHED"))
            continue
        need = [n for n in reds if HISTORY or n not in HISTORY_CHECKS]
        if not need:
            print("%-90s %s" % (label[:90], "skipped (no git history of 3.99.5 to compare with)"))
            continue
        d = tempfile.mkdtemp(prefix="pms-libscan-p-")
        # Copies loaded in-process by this very test (--server) or run as the preview tool
        # (--preview) - never started as a companion.
        args = []
        if "server" in touched:
            p = os.path.join(d, "companion_under_test.py")
            io.open(p, "w", encoding="utf-8").write(texts["server"])
            args += ["--server", p]
        if "preview" in touched:
            p = os.path.join(d, "rename_preview_under_test.py")
            io.open(p, "w", encoding="utf-8").write(texts["preview"])
            args += ["--preview", p]
        r = subprocess.run([sys.executable, os.path.abspath(__file__)] + args + ["--json"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
        out = r.stdout.decode("utf-8", "replace")
        line = [l for l in out.splitlines() if l.startswith("RESULTS ")]
        res = json.JSONDecoder().raw_decode(line[-1][8:])[0] if line else {}   # (a thread's print can follow it on the line)
        still = [n for n in need if res.get(n) is not False]
        print("%-90s %s" % (label[:90], "red" if not still else "STILL GREEN: %s" % still))
        if still:
            bad.append(label)
        shutil.rmtree(d, ignore_errors=True)
    recorded = [l[len("# PERTURBED: "):].split(" -> ")[0].strip()
                for l in io.open(os.path.abspath(__file__), encoding="utf-8").read().splitlines()
                if l.startswith("# PERTURBED: ")]
    listed = [p[0] for p in PERTURBATIONS]
    if recorded != listed:
        bad.append("the # PERTURBED: header lines are not the PERTURBATIONS list")
    print("perturbations: %d, still green or unmatched: %d" % (len(PERTURBATIONS), len(bad)))
    for b in bad:
        print("  " + b)
    return 1 if bad else 0


def main():
    if "--perturb" in sys.argv:
        return perturb()
    for fn in (t_scan, t_ps4_as_3995, t_cover, t_fallback, t_rename_rules, t_rename_guards,
               t_alias_and_hash, t_alias_same_name, t_fold, t_preview, t_build_library, t_pkg_base_and_lih,
               t_split, t_folders, t_misplaced_archives, t_signature, t_peers, t_peers_blocked, t_peers_old_kinds, t_peers_first_file,
               t_routes):
        try:
            fn()
        except Exception:                                             # noqa: BLE001
            import traceback
            ok("(no group crashes: %s)" % fn.__name__, False, traceback.format_exc()[-1500:])
    failed = [n for n, good, _d in RESULTS if not good]
    names = [n for n, _g, _d in RESULTS]
    if len(set(names)) != len(names):
        failed.append("(check names are unique)")
        print("FAIL check names are not unique: %s" % sorted(set(n for n in names if names.count(n) > 1)))
    if "--json" in sys.argv:
        print("RESULTS " + json.dumps(dict((n, good) for n, good, _d in RESULTS)))
    shutil.rmtree(WORK, ignore_errors=True)
    note = (", %d comparison(s) with 3.99.5 skipped - no git history" % len(SKIPPED)) if SKIPPED else ""
    if failed:
        print("test_library_scan: %d of %d checks FAILED%s" % (len(failed), len(RESULTS), note))
        return 1
    print("test_library_scan: OK (%d checks%s)" % (len(RESULTS), note))
    return 0


if __name__ == "__main__":
    sys.exit(main())
