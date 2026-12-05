# -*- coding: utf-8 -*-
"""EVERY PAYLOAD THE CATALOGUE KNOWS IS RECOGNISED BY WHAT IS INSIDE IT - AND AS ITSELF (4.0.0, CONTRACT E2).

A payload's file name is the user's to change, so the catalogue names a file by its `marker`: a string that
project's builds carry. Projects are built out of each other, and then a file carries two of them - PSWloader
and PS5 Bazzite Deck hold the PS5 Linux loader's progress table, VI-Patch and NoUpdate print OnionHEN's name.
payloads.marker_winner() says which one it is: an entry another hit lists in its `overrides` is out, then
the longest marker, then nobody.

This file is the matrix: one blob per known build family, each holding THE STRINGS THAT BUILD REALLY CARRIES
(read out of the published files as data, 2026-12-02) - its own line with the marker in it, the line its
version is read from, and every other project's name found in it. The markers, overrides and version patterns
are the CATALOGUE'S (assets/payloads/curated.json), never a copy: a marker that is no longer in the project's
own string goes red here before a release is refused as "not that project" on a user's PC.

  * every blob is its own entry, with its version, and NONE needs the length rule - a pair that does is an
    `overrides` line somebody forgot;
  * a file that only mentions a project is not that project;
  * every catalogue payload with a marker has a blob here;
  * our own two ELFs, which embed the whole catalogue, are our own under any name, for every reader of markers -
    and a file that only names this app (its installer does) is not; the line each of the two writes when it
    starts says which console it is for;
  * the payloads this app ships - published files, both consoles' - say which console they are for by the start code
    their SDK links into them, whatever they are called: no other console's build is added, listed or sent as this one's;
  * with PMS_MARKER_BINARIES naming a folder of real downloads (and over the payloads folder of this PC when it
    has one) the same question is asked of the real files, read only; without them it says so.

    python tools/test_marker_matrix.py             # the matrix
    python tools/test_marker_matrix.py --perturb   # every line below, run and watched go red

# PERTURBED: pswloader without its overrides -> no known build needs the length rule
# PERTURBED: ps5-bazzite-deck without its overrides -> PS5 Bazzite Deck v3.4.3
# PERTURBED: onionhen's marker back to the bare word -> VI-Patch 1.9 / a file that only names OnionHEN is not OnionHEN
# PERTURBED: onionhen's marker OnionHEN_crash.log (missing from v0.0.12) -> OnionHEN v0.0.12
# PERTURBED: leonidaloader's marker misspelt -> Leonida Menu 0.4b
# PERTURBED: vi-patch's marker the project's bare name -> Leonida Menu 0.4b
# PERTURBED: ps5debug-ng's marker the project's bare name -> Leonida Menu 0.4b
# PERTURBED: webkit-autoloader-installer's version pattern of 0.6 (/relapse) -> WebKit autoloader installer 0.8.4
# PERTURBED: leonidaloader's version pattern stops at digits -> Leonida Menu 0.4b
# PERTURBED: marker_winner ignores overrides -> PS5 Bazzite Deck v3.4.3
# PERTURBED: two markers name nothing (3.99.5's rule) -> PSWloader v1.3.1
# PERTURBED: the shortest marker wins -> marker_winner: several left, the longest marker
# PERTURBED: an exact tie takes the first -> marker_winner: the longest two equal
# PERTURBED: an entry of the other console is a candidate -> an entry made for the other console is never a candidate
# PERTURBED: ps4mount's blob dropped from the matrix -> every catalogue payload with a marker has a blob
# PERTURBED: our own build is asked for its markers like any file -> our own PS5 ELF under another name is our own
# PERTURBED: our own markers are like any other's -> our own PS5 ELF is our own for a reader that has only its markers
# PERTURBED: a file that only names this app is our build -> a file that only names this app is not our build
# PERTURBED: the PS4 program's own line is not told from the PS5's -> each of our programs says in its own first line which console it is for
# PERTURBED: the PS5 SDK's start code is looked for by another line -> the PS5 payloads this app ships say whose they are
# PERTURBED: the PS4 SDK's start code is looked for by another line -> the PS4 payloads this app ships say whose they are
"""
import io
import json
import os
import re
import shutil
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.environ["PMS_TEST_MODE"] = "1"
_CFG = tempfile.mkdtemp(prefix="pms-markers-cfg-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG, "config.json")
sys.path.insert(0, os.path.join(ROOT, "companion"))
import payloads as P                                                                # noqa: E402

CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")
DL_ENV = "PMS_MARKER_BINARIES"
fails, n = [], 0


def ok(cond, what, detail=""):
    global n
    n += 1
    if not cond:
        fails.append("%s%s" % (what, (" - " + str(detail)) if detail != "" else ""))


# (what it is, console, the entry it must be, the version read out of it, the strings in it)
# "" for a version the build does not say of itself (then its file name or its sha256 names it).
CORPUS = [
    ("ftpsrv 1.16 (PS4)", "PS4", "ftpsrv", "",
     ["220-Welcome to ftpsrv.elf running on pid %d"]),
    ("ftpsrv 1.16 (PS5)", "PS5", "ftpsrv", "",
     ["220-Welcome to ftpsrv.elf running on pid %d"]),
    ("nanoDNS 0.4", "PS4", "nanodns", "", ["[nanodns] IPv6 listener disabled by config"]),
    ("kstuff-lite 1.11", "PS5", "kstuff", "1.11", ["Welcome To Kstuff Lite 1.11", "kstuff"]),
    ("Kstuff-NG 1.01", "PS5", "kstuff-ng", "1.01", ["Welcome To Kstuff NG 1.01", "kstuff"]),
    ("Kstuff-NG 1.02", "PS5", "kstuff-ng", "1.02", ["Welcome To Kstuff NG 1.02", "kstuff"]),
    ("Kstuff-NG 1.03", "PS5", "kstuff-ng", "1.03", ["Welcome To Kstuff NG 1.03", "kstuff"]),
    ("Kstuff-NG 1.04", "PS5", "kstuff-ng", "1.04", ["Welcome To Kstuff NG 1.04", "kstuff"]),
    ("ShadowMountPlus 1.7", "PS5", "shadowmountplus", "", ["ShadowMount+ v%s", "kstuff", "Kstuff"]),
    ("Payload Manager 0.6.5", "PS5", "pldmgr", "0.6.5",
     ["Payload Manager v%s", "    <title>Payload Manager v0.6.5 by PLK (bd94739, built at 2026-11-30 "
      "14:50:47 UTC)</title>", "kstuff", "Kstuff"]),
    ("OnionHEN v0.0.12", "PS5", "onionhen", "", ["Bootstrapping OnionHEN.elf...", "kstuff", "Kstuff"]),
    ("OnionHEN v0.9.0", "PS5", "onionhen", "",
     ["Bootstrapping OnionHEN.elf...", "/data/OnionHEN/OnionHEN_crash.log", "kstuff"]),
    ("WebKit autoloader installer 0.6.1", "PS5", "webkit-autoloader-installer", "0.6.1",
     ["Updating WebKit Autoloader App...", "/app/0.6.1/relapse.html"]),
    ("WebKit autoloader installer 0.8.4", "PS5", "webkit-autoloader-installer", "0.8.4",
     ["Updating WebKit Autoloader App...", "/app/0.8.4/payloads/poops.js"]),
    ("PS4Mount 0.7.1", "PS5", "ps4mount", "0.7.1",
     ["PS4Mount 0.7.1 running. Panel in the Media tab or http://%s:8770", "<PS5 IP>H"]),
    ("PS4Mount 0.8.0", "PS5", "ps4mount", "0.8.0", ["PS4Mount 0.8.0", "<PS5 IP>"]),
    ("PS4Mount PS4 0.7.4-fix", "PS4", "ps4mount-ps4", "0.7.4-fix",
     ["http://<PS4 IP>:8770", "PS4Mount 0.7.4-fix: primera vez. Elige los ajustes en el panel (%s)"]),
    ("HyperHEN 0.9.5", "PS5", "hyperhen", "",
     ["/workspace/HyperHEN-v095-Release-20261103/build-release/lib", "kstuff"]),
    ("OmniPad 1.0.4", "PS5", "omnipad-ps5", "", ["OmniPad PS5 v%s-b%d Active! Web UI: port %d", "kstuff"]),
    ("PS5 Linux loader 2026.11.03", "PS5", "ps5-linux-loader", "", ["SCK>B1-patch_hv-done"]),
    ("PS5 Bazzite Deck v3.4.3", "PS5", "ps5-bazzite-deck", "",
     ["/data/PS5/Linux/", "SCK>B1-patch_hv-done"]),
    ("PSWloader v1.3.1", "PS5", "pswloader", "",
     ["Welcome to PSWloader!", "SCK>B1-patch_hv-done", "kstuff"]),
    ("VI-Patch 1.7.5", "PS5", "vi-patch", "",
     ["# VI-Patch Payload 1.7.5: 1 = on, 0 = off. Edit over FTP; it is read again"]),
    ("VI-Patch 1.9", "PS5", "vi-patch", "",
     ["# VI-Patch Payload 1.9: 1 = on, 0 = off. Edit over FTP; it is read again", "OnionHEN"]),
    ("VI-Patch 1.9.1", "PS5", "vi-patch", "",
     ["# VI-Patch Payload 1.9.1: 1 = on, 0 = off. Edit over FTP; it is read again", "OnionHEN"]),
    ("LPZ Framegen 1.0", "PS5", "lpz-framegen", "", ["lpz framegen auto: residente"]),
    ("LPZ Framegen 1.2.1", "PS5", "lpz-framegen", "1.2.1",
     ["lpz framegen auto: residente", "LPZ Framegen v1.2.1%s"]),
    ("LPZ Framegen 1.3.1", "PS5", "lpz-framegen", "1.3.1",
     ["lpz framegen auto: residente", "LPZ Framegen v1.3.1%s", "VI-Patch"]),
    ("ps5-mvfg 0.5.1", "PS5", "ps5-mvfg", "0.5.1",
     ["ps5-fg-auto: resident. Launch the game whenever you like; frame generation comes on by itself.",
      "PS5-MVFG  ·  V0.5.1", "ShadowMount"]),
    ("ps5-mvfg 0.8", "PS5", "ps5-mvfg", "0.8",
     ["ps5-fg-auto: resident. Launch the game whenever you like; frame generation comes on by itself.",
      "PS5-MVFG  ·  V0.8", "VI-Patch", "ShadowMount"]),
    ("GTA VI FPS Unlocker v1.32", "PS5", "gtavi-unlockfps", "", ["GTAVI Unlock FPS: "]),
    ("Leonida Menu 0.3b1", "PS5", "leonidaloader", "0.3b1",
     ["LeonidaLoader 1.5, menu %s, built Nov 30 2026 02:13:43",
      "==== Leonida menu v0.3b1 boot %d-%d-%d (file log %d, size %d)", "ps5debug-NG", "VI-Patch", "kstuff"]),
    ("Leonida Menu 0.4b", "PS5", "leonidaloader", "0.4b",
     ["LeonidaLoader 1.5, menu %s, built", "==== Leonida menu v0.4b boot %d-%d-%d (file log %d, size %d)",
      "ps5debug-NG", "VI-Patch", "kstuff"]),
    ("Leonida Menu 0.5b", "PS5", "leonidaloader", "0.5b",
     ["LeonidaLoader 1.8, menu %s, built", "==== Leonida menu v0.5b boot %d-%d-%d (file log %d, size %d)",
      "ps5debug-NG", "VI-Patch", "kstuff"]),
    ("Leonida Menu 0.6", "PS5", "leonidaloader", "0.6",
     ["LeonidaLoader 1.9, menu %s, built", "==== Leonida menu v0.6 boot %d-%d-%d (file log %d, size %d)",
      "ps5debug-NG", "VI-Patch", "60 FPS mode off: another FPS patch is active (VI-Patch / HSgod?), left as it is.", "kstuff"]),
    ("PS Patch System", "PS5", "ps-patch-system", "", ["/data/user/patch_backup/bin/patch-bundle.elf"]),
    ("NoUpdate v1.0.0", "PS5", "noupdate", "",
     ["Welcome to NoUpdate", "/data/OnionHEN/payloads/NoUpdate.elf"]),
    ("BrowserPS5 1.0.0-rc17", "PS5", "browserps5", "1.0.0-rc17",
     ["[%s] 1.0.0-rc17: installing, about half a minute. Do not open it yet.", "ShadowMount"]),
    ("Kraken Mount 0.4.3", "PS5", "kraken-mount", "0.4.3", ["kraken-mount/0.4.3", "kstuff", "ShadowMount"]),
    ("Kraken Mount 0.2.1", "PS5", "kraken-mount", "0.2.1",
     ["kraken-mount/0.2.1", "kstuff", "ShadowMount", "Kstuff"]),
    ("ps5debug-NG 1.3.2", "PS5", "ps5debug-ng", "1.3.2",
     ["port_outer: ps5debug already running on port 744 - install aborted",
      "ps5debug-NG by OSR v1.3.2 [5d2c3bbc4bd42087] loaded!"]),
    ("ps5debug-NG 1.3.3", "PS5", "ps5debug-ng", "1.3.3",
     ["port_outer: ps5debug already running on port 744 - install aborted",
      "ps5debug-NG v1.3.3 [25aff494c4af57bc] loaded!"]),
    ("ps4debug-NG 1.3.2", "PS4", "ps4debug-ng", "1.3.2",
     ["ps4debug-NG is already running - injection skipped", "ps4debug-NG by OSR v1.3.2"]),
    ("ps4debug-NG 1.3.4", "PS4", "ps4debug-ng", "1.3.4",
     ["ps4debug-NG is already running - injection skipped", "ps4debug-NG by Pharaoh2k v1.3.4"]),
]
# A file that only MENTIONS a project is not that project.
NOT_ONE = [
    ("a file that only names OnionHEN is not OnionHEN", "PS5", ["OnionHEN", "/data/OnionHEN/"]),
    ("a file that only names VI-Patch and ps5debug-NG is neither", "PS5", ["VI-Patch", "ps5debug-NG"]),
    ("BrowserPS5's check tool is not its installer", "PS5", ["BrowserPS5", "PPSA97024"]),
    ("OneFamily's controller service is no payload entry", "PS4", ["onefamily", "kstuff"]),
    ("an unmarked file is nobody's", "PS4", ["hello"]),
]
# WHAT A REAL FILE IS, by its name - for the real downloads only. None: no catalogue payload.
REAL = [
    (r"^vi-patch\.elf$", "vi-patch"), (r"^lpz_framegen\.elf$", "lpz-framegen"),
    (r"^auto-(?:mvfg120|baseps5)\.elf$", "ps5-mvfg"), (r"^ps5debug-NG_", "ps5debug-ng"),
    (r"^ps4debug-ng_.*\.bin$", "ps4debug-ng"), (r"^patch-bundle-loader-prospero\.elf$", "ps-patch-system"),
    (r"^NoUpdate\.elf$", "noupdate"), (r"^BrowserPS5\.elf$", "browserps5"),
    (r"^BrowserPS5-(?:check|uninstall)\.elf$", None), (r"^PSWloader\.elf$", "pswloader"),
    (r"^GTAVI\.UnlockFPS", "gtavi-unlockfps"), (r"^bazzite-bootc-loader", "ps5-bazzite-deck"),
    (r"^ps5-linux-loader", "ps5-linux-loader"), (r"^OnionHEN\.elf$", "onionhen"),
    (r"^webkit-autoloader-installer", "webkit-autoloader-installer"), (r"^HyperHEN", "hyperhen"),
    (r"^pldmgr_v", "pldmgr"), (r"^shadowmountplus\.elf$", "shadowmountplus"),
    (r"^LeonidaLoader_", "leonidaloader"), (r"^ftpsrv-ps[45]\.elf$", "ftpsrv"),
    (r"^nanodns(?:-ps4)?\.elf$", "nanodns"), (r"^ps4mount-ps4\.(?:elf|bin)$", "ps4mount-ps4"),
    (r"^ps4mount\.elf$", "ps4mount"), (r"^OmniPad-PS5", "omnipad-ps5"), (r"^onefamily\.bin$", None),
]


def blob(strings):
    """A file that holds these strings the way a binary does: each ended by a NUL, among other bytes."""
    body = b"\x7fELF\x02\x01\x01" + b"\x00" * 9 + b"\x03\x00\x3e\x00" + b"\x00" * 44     # (64-bit x86-64)
    for s in strings:
        body += b"\x90\x90\x00" + s.encode("utf-8") + b"\x00" * 5
    return body + b"\xcc" * 64


def hits_in(data, table, plat):
    return [k for k, c in table.items() if c.get("marker") and P.curated_serves(c, plat)
            and c["marker"].encode("utf-8") in data]


def matrix(PM, cur, corpus=CORPUS):
    """Every check, on payloads module `PM` and the curated document `cur`."""
    table = dict((k, c) for k, c in (cur.get("payloads") or {}).items() if isinstance(c, dict))
    tmp = tempfile.mkdtemp(prefix="pms-markers-")
    try:
        need = []
        for what, plat, want, ver, strings in corpus:
            p = os.path.join(tmp, "x.elf")
            data = blob(strings)
            with io.open(p, "wb") as f:
                f.write(data)
            got = PM.identify_elf(p, table, plat)
            ok(got[0] == want and got[1] == ver and got[2] == ("file" if ver else ""),
               "%s is %s%s" % (what, want, (" " + ver) if ver else ""), repr(got))
            _w, how = PM.marker_winner(hits_in(data, table, plat), table)
            if how in ("length", "tie"):
                need.append("%s (%s)" % (what, how))
        ok(not need, "no known build needs the length rule: the more specific entry says so in its `overrides`",
           "; ".join(need))
        for what, plat, strings in NOT_ONE:
            p = os.path.join(tmp, "y.elf")
            with io.open(p, "wb") as f:
                f.write(blob(strings))
            got = PM.identify_elf(p, table, plat)
            ok(got == (None, "", ""), what, repr(got))

        # every catalogue payload that has a marker is in the matrix - a new entry brings its blob
        have = set(c[2] for c in corpus)
        miss = sorted(k for k, c in table.items() if c.get("marker") and not c.get("ours")
                      and not c.get("place") and k not in have)
        ok(not miss, "every catalogue payload with a marker has a blob in this matrix", ", ".join(miss))
        # ...and no marker is part of another entry's for the same console, which no file could tell apart
        ins = []
        for a, ca in table.items():
            for b, cb in table.items():
                if a == b or not ca.get("marker") or not cb.get("marker") or ca["marker"] not in cb["marker"]:
                    continue
                if any(PM.curated_serves(ca, q) and PM.curated_serves(cb, q) for q in ("PS4", "PS5")):
                    ins.append("%s in %s" % (a, b))
        ok(not ins, "no entry's marker is part of another's", "; ".join(ins))
        for k, c in sorted(table.items()):
            for o in c.get("overrides") or []:
                ok(o in table and o != k and table[o].get("marker") and c.get("marker"),
                   "%s overrides %s, an entry with a marker of its own" % (k, o))

        # THE RULE ITSELF, on entries made for it.
        t = {"a": {"marker": "AAA"}, "b": {"marker": "BBBBBB", "overrides": ["a"]}, "c": {"marker": "CCCC"},
             "d": {"marker": "DDDD"}, "e": {"marker": "EE", "overrides": ["f"]},
             "f": {"marker": "FF", "overrides": ["e"]}, "g": {"marker": "g", "overrides": ["b"]}}
        ok(PM.marker_winner([], t) == (None, "") and PM.marker_winner(["a"], t) == ("a", "one"),
           "marker_winner: no hit is nobody, one hit is it")
        ok(PM.marker_winner(["a", "b"], t) == ("b", "overrides")
           and PM.marker_winner(["a", "b", "g"], t) == ("g", "overrides"),
           "marker_winner: an entry another hit overrides is out - through a chain too",
           repr((PM.marker_winner(["a", "b"], t), PM.marker_winner(["a", "b", "g"], t))))
        ok(PM.marker_winner(["a", "c"], t) == ("c", "length"),
           "marker_winner: several left, the longest marker", repr(PM.marker_winner(["a", "c"], t)))
        ok(PM.marker_winner(["c", "d"], t) == (None, "tie") and PM.marker_winner(["a", "c", "d"], t) == (None, "tie"),
           "marker_winner: the longest two equal - nobody, and the folder decides",
           repr(PM.marker_winner(["c", "d"], t)))
        ok(PM.marker_winner(["e", "f"], t) == (None, "tie"),
           "marker_winner: two that each claim the other are nobody")
        # an `overrides` counts only when the overridden entry's own marker is there too, and an entry of
        # the other console is no candidate at all
        p = os.path.join(tmp, "z.elf")
        with io.open(p, "wb") as f:
            f.write(blob(["PLAT-A", "PLAT-BBBB"]))
        t2 = {"p4": {"marker": "PLAT-BBBB", "platform": "PS4"}, "p5": {"marker": "PLAT-A", "platform": "PS5"}}
        ok(PM.identify_elf(p, t2, "PS5")[0] == "p5" and PM.identify_elf(p, t2, "PS4")[0] == "p4",
           "an entry made for the other console is never a candidate", repr(PM.identify_elf(p, t2, "PS5")))

        # OUR OWN TWO ELFs embed this whole table, every marker in it. They are known by their names.
        everything = blob(sorted(c["marker"] for c in table.values() if c.get("marker")))
        for plat, fname in (("PS5", "PKG-MUTANT-SHOP.elf"), ("PS4", "PKG-MUTANT-SHOP-PS4.elf")):
            g = os.path.join(tmp, "tree", "Payloads", plat, "pkg mutant shop")
            os.makedirs(g)
            with io.open(os.path.join(g, fname), "wb") as f:
                f.write(everything + b'var APP_VERSION="4.0.0"')
            rows = PM.scan(os.path.join(tmp, "tree"), cur)
            mine = [r for r in rows if r["platform"] == plat]
            ok(len(mine) == 1 and mine[0]["ours"] is True and mine[0]["version"] == "4.0.0"
               and mine[0]["identified_by"] == "folder" and mine[0]["id"] == "pkg-mutant-shop",
               "our own %s ELF is known by its name, whatever markers it carries" % plat,
               repr([(r["id"], r["ours"], r["version"]) for r in mine]))
        # ...AND UNDER ANY OTHER NAME, BY THE LINE ONLY IT WRITES: a browser calls a second download "... (1).elf",
        # and the longest of the markers it carries made that copy another project, started and updated as it.
        for plat, fname, real in (("PS5", "PKG-MUTANT-SHOP (1).elf", "PKG-MUTANT-SHOP.elf"),
                                  ("PS4", "pkg-mutant-shop-ps4.elf", "PKG-MUTANT-SHOP-PS4.elf"),
                                  ("PS5", "something else.elf", "PKG-MUTANT-SHOP.elf")):
            tree = os.path.join(tmp, "tree-%s-%d" % (plat, len(fname)))
            g = os.path.join(tree, "Payloads", plat, "Downloads")
            os.makedirs(g)
            p = os.path.join(g, fname)
            with io.open(p, "wb") as f:
                f.write(everything + b'var APP_VERSION="4.0.0"')
            rows = PM.scan(tree, cur)
            got = PM.identify_elf(p, table, plat)
            ok(len(rows) == 1 and rows[0]["id"] == "pkg-mutant-shop" and rows[0]["ours"] is True
               and rows[0]["version"] == "4.0.0" and rows[0]["file"] == real
               and got == ("pkg-mutant-shop", "4.0.0", "file"),
               "our own %s ELF under another name is our own" % plat,
               repr((fname, got, [(r["id"], r["ours"], r["version"], r["file"]) for r in rows])))
            _w = PM.marker_winner(hits_in(everything, table, plat), table)
            ok(_w == ("pkg-mutant-shop", "ours"),
               "our own %s ELF is our own for a reader that has only its markers" % plat, repr(_w))
        p = os.path.join(tmp, "only-names.elf")
        with io.open(p, "wb") as f:
            f.write(blob(["PKG MUTANT SHOP", "installer"]))
        ok(PM.identify_elf(p, table, "PS5") == (None, "", "") and PM.marker_winner(["pkg-mutant-shop"], table) == (None, "")
           and PM.marker_winner(["vi-patch", "pkg-mutant-shop"], table) == ("vi-patch", "one"),
           "a file that only names this app is not our build",
           repr((PM.identify_elf(p, table, "PS5"), PM.marker_winner(["pkg-mutant-shop"], table))))
        # WHICH CONSOLE A BUILD OF OURS IS FOR is read off the line its program starts its log with: reworded in
        # either source, every build made from it would be told by its file name again.
        said = [PM.ours_console("", io.open(os.path.join(ROOT, *rel.split("/")), "rb").read()) for rel in OWN_SOURCES]
        ok(said == ["PS5", "PS4"], "each of our programs says in its own first line which console it is for",
           repr(said))
        # ...AND WHICH ONE ANY OTHER PROJECT'S PROGRAM IS FOR is read off the start code its SDK links into it. Asked of
        # published files as they are, under a name that says nothing and with nobody to ask for their sha256: a new
        # SDK that drops the line, or takes the other's, is seen when the first payload made with it comes in.
        for plat, rel in SHIPPED:
            d, bad, seen = os.path.join(ROOT, *rel.split("/")), [], 0
            for f in sorted(x for x in os.listdir(d) if x.endswith(".elf")):
                got = whose(PM, os.path.join(d, f), table, plat)
                seen += 1
                if got[0] != plat or got[1] or (got[2] != plat and f != "pms-installer.elf"):
                    bad.append((f, got))
            ok(seen > 1 and not bad, "the %s payloads this app ships say whose they are" % plat, repr((seen, bad)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def whose(PM, p, table, plat):
    """(the console its bytes say, what is said of it on `plat`, what is said of it on the other console)."""
    other = "PS4" if plat == "PS5" else "PS5"
    return (PM.elf_console(p),) + tuple(PM.built_for_other(p, "x.elf", q, table, named=bool(PM.identify_elf(p, table, q)[0]))
                                        for q in (plat, other))


SHIPPED = (("PS5", "ps5-app/onconsole/payloads"), ("PS4", "ps4-app/onconsole/payloads"))
OWN_SOURCES = ("ps5-app/onconsole/server.c", "ps4-app/onconsole/server_ps4.c")
OWN_BUILDS = (("PS5", "ps5-app/onconsole/PKG-MUTANT-SHOP.elf", "pkg-mutant-shop"),
              ("PS4", "ps4-app/onconsole/PKG-MUTANT-SHOP-PS4.elf", "pkg-mutant-shop"),
              ("PS5", "ps5-app/onconsole/payloads/pms-installer.elf", None))


def own_builds(cur):
    """...and of what this tree itself built. Returns how many were read."""
    table = dict((k, c) for k, c in (cur.get("payloads") or {}).items() if isinstance(c, dict))
    seen = 0
    for plat, rel, want in OWN_BUILDS:
        p = os.path.join(ROOT, *rel.split("/"))
        if not os.path.isfile(p):
            continue
        with io.open(p, "rb") as h:
            data = h.read()
        seen += 1
        got, win = P.identify_elf(p, table, plat)[0], P.marker_winner(hits_in(data, table, plat), table)[0]
        con = P.ours_console(p)
        ok(got == want and win == want and not P.elf_fault(p) and con == (plat if want else ""),
           "this tree's own %s is %s" % (os.path.basename(p), want or "no catalogue payload"), repr((got, win, con)))
    return seen


def real_files(cur):
    """The same question, asked of real downloads: read only, never run. Returns how many were read."""
    table = dict((k, c) for k, c in (cur.get("payloads") or {}).items() if isinstance(c, dict))
    roots = [r for r in ((os.environ.get(DL_ENV) or "").strip(),
                         os.path.join(P.default_source_root(), "Payloads")) if r and os.path.isdir(r)]
    seen = 0
    for root in roots:
        for dp, _dn, fn in os.walk(root):
            for f in sorted(fn):
                if not f.lower().endswith((".elf", ".bin")) or f in P.OURS:
                    continue
                rule = next(((w,) for rx, w in REAL if re.search(rx, f)), None)
                if rule is None:
                    continue
                p = os.path.join(dp, f)
                plat = "PS4" if (f.lower().endswith((".bin", "-ps4.elf"))
                                 or os.sep + "PS4" + os.sep in p) else "PS5"
                try:
                    with io.open(p, "rb") as h:
                        data = h.read()
                except OSError:
                    continue
                want = rule[0]
                if f.lower() == "kstuff.elf":
                    continue
                if not hits_in(data, table, plat) and re.search(r"v0\.0\.1-beta", p):
                    continue                                     # a build from before its marker existed
                seen += 1
                _w, how = P.marker_winner(hits_in(data, table, plat), table)
                got = P.identify_elf(p, table, plat)
                ok(got[0] == want and how not in ("length", "tie"),
                   "the real %s is %s" % (f, want or "no catalogue payload"), "%r %r" % (got, how))
                on = whose(P, p, table, plat)
                ok(on[0] == ("" if f.lower().endswith(".bin") else plat) and on[1:] == ("", plat if want else ""),
                   "the real %s is the %s's" % (f, plat), repr(on))
    return seen


# (what, edit of the curated document or None, (old, new) of companion/payloads.py or None, the check that goes red)
def _cur_edit(key, **kw):
    def f(cur):
        for k, v in kw.items():
            if v is None:
                cur["payloads"][key].pop(k, None)
            else:
                cur["payloads"][key][k] = v
    return f


PERTURBATIONS = [
    ("pswloader without its overrides", _cur_edit("pswloader", overrides=None), None,
     "no known build needs the length rule"),
    ("ps5-bazzite-deck without its overrides", _cur_edit("ps5-bazzite-deck", overrides=None), None,
     "PS5 Bazzite Deck v3.4.3"),
    ("onionhen's marker back to the bare word", _cur_edit("onionhen", marker="OnionHEN"), None,
     "a file that only names OnionHEN is not OnionHEN"),
    ("onionhen's marker OnionHEN_crash.log (missing from v0.0.12)",
     _cur_edit("onionhen", marker="OnionHEN_crash.log"), None, "OnionHEN v0.0.12"),
    ("leonidaloader's marker misspelt", _cur_edit("leonidaloader", marker="LeonidaLoaderX"), None,
     "Leonida Menu 0.4b"),
    ("vi-patch's marker the project's bare name", _cur_edit("vi-patch", marker="VI-Patch"), None,
     "Leonida Menu 0.4b"),
    ("ps5debug-ng's marker the project's bare name", _cur_edit("ps5debug-ng", marker="ps5debug-NG"), None,
     "Leonida Menu 0.4b"),
    ("webkit-autoloader-installer's version pattern of 0.6 (/relapse)",
     _cur_edit("webkit-autoloader-installer", ver_re="/app/([0-9][0-9.]*)/relapse"), None,
     "WebKit autoloader installer 0.8.4"),
    ("leonidaloader's version pattern stops at digits",
     _cur_edit("leonidaloader", ver_re="Leonida menu v([0-9][0-9.]*)"), None, "Leonida Menu 0.4b"),
    ("marker_winner ignores overrides", None,
     ("    left = [h for h in hits if not any(h in over(o) for o in hits if o != h)]\n",
      "    left = list(hits)\n"), "PS5 Bazzite Deck v3.4.3"),
    ("two markers name nothing (3.99.5's rule)", None,
     ("    pid, how = marker_winner(hits, curated_payloads)\n",
      "    pid, how = (hits[0], \"one\") if len(hits) == 1 else (None, \"\")\n"), "PSWloader v1.3.1"),
    ("the shortest marker wins", None,
     ("    best = max(size(h) for h in left)\n", "    best = min(size(h) for h in left)\n"),
     "marker_winner: several left, the longest marker"),
    ("an exact tie takes the first", None,
     ("    return (top[0], \"length\") if len(top) == 1 else (None, \"tie\")\n",
      "    return (top[0], \"length\")\n"), "marker_winner: the longest two equal"),
    ("an entry of the other console is a candidate", None,
     ("        if c.get(\"ours\") or not curated_serves(c, platform):\n            continue\n"
      "        mark = c.get(\"marker\")\n",
      "        mark = c.get(\"marker\")\n"), "an entry made for the other console is never a candidate"),
    ("ps4mount's blob dropped from the matrix", "corpus", None,
     "every catalogue payload with a marker has a blob"),
    ("our own build is asked for its markers like any file", None,
     ("    if m:\n        return OURS_ID, ", "    if False:\n        return OURS_ID, "),
     "our own PS5 ELF under another name is our own"),
    ("our own markers are like any other's", None,
     ("    if mine:\n        rest = ", "    if False:\n        rest = "),
     "our own PS5 ELF is our own for a reader that has only its markers"),
    ("a file that only names this app is our build", None,
     ("        hits = rest  ", "        hits = hits  "), "a file that only names this app is not our build"),
    ("the PS4 program's own line is not told from the PS5's", None,
     ("    con = (\"PS4\" if m.group(1) else \"PS5\") if m else \"\"\n", "    con = \"PS5\" if m else \"\"\n"),
     "each of our programs says in its own first line which console it is for"),
    ("the PS5 SDK's start code is looked for by another line", None,
     ("b\"\\x00sceKernelDlsym\\x00\"", "b\"\\x00sceKernelDlsymEx\\x00\""), "the PS5 payloads this app ships say whose they are"),
    ("the PS4 SDK's start code is looked for by another line", None,
     ("b\"unable to determine libkernel handle\"", "b\"unable to determine the libkernel handle\""),
     "the PS4 payloads this app ships say whose they are"),
]


def perturb(cur0):
    global fails, n
    path = os.path.join(ROOT, "companion", "payloads.py")
    src = io.open(path, encoding="utf-8").read()
    bad = []
    for label, edit, code, check in PERTURBATIONS:
        cur = json.loads(json.dumps(cur0))
        mod, corpus = P, CORPUS
        if edit == "corpus":
            corpus = [c for c in CORPUS if c[2] != "ps4mount"]
        elif edit is not None:
            edit(cur)
            if cur == cur0:
                bad.append("%s: the edit changed nothing" % label)
                continue
        if code is not None:
            if src.count(code[0]) != 1:
                bad.append("%s: the replacement matched %d times (1 expected)" % (label, src.count(code[0])))
                continue
            mod = types.ModuleType("payloads_markers")
            mod.__file__ = path
            exec(compile(src.replace(code[0], code[1]), path, "exec"), mod.__dict__)
        fails, n = [], 0
        _say = sys.stdout
        sys.stdout = io.StringIO()                           # (the tie's own log line)
        try:
            matrix(mod, cur, corpus)
        except Exception as e:                                # noqa: BLE001
            fails.append("raised %r" % e)
        finally:
            sys.stdout = _say
        red = [f for f in fails if check in f]
        print("  %-66s %s (%d red)" % (label, "RED" if red else "STILL GREEN", len(fails)))
        if not red:
            bad.append("%s: '%s' did not go red (%s)" % (label, check, "; ".join(fails[:3])))
    fails, n = [], 0
    matrix(P, cur0)
    if fails:
        bad.append("the real module and catalogue are not green: %s" % "; ".join(fails[:4]))
    said = [x[len("# PERTURBED: "):].split(" -> ")[0] for x in __doc__.splitlines() if x.startswith("# PERTURBED: ")]
    if said != [p_[0] for p_ in PERTURBATIONS]:
        bad.append("the '# PERTURBED:' lines of the header are not the perturbations run")
    print("test_marker_matrix --perturb: %s (%d perturbations)" % ("FAIL" if bad else "OK", len(PERTURBATIONS)))
    for b in bad:
        print("   %s" % b)
    return 1 if bad else 0


def main():
    cur = json.load(io.open(CURATED, encoding="utf-8"))
    if "--perturb" in sys.argv[1:]:
        return perturb(cur)
    matrix(P, cur)
    own = own_builds(cur)
    real = real_files(cur)
    if fails:
        print("test_marker_matrix: FAIL")
        for f in fails:
            print("   %s" % f)
        return 1
    print("test_marker_matrix: OK (%d checks, %d builds in the matrix, %d of this tree's own, %s)"
          % (n, len(CORPUS), own, ("%d real files read" % real) if real else
             "SKIPPED the real files: none on this PC, and %s names no folder" % DL_ENV))
    return 0


if __name__ == "__main__":
    try:
        rc = main()
    finally:
        shutil.rmtree(_CFG, ignore_errors=True)
    sys.exit(rc)
