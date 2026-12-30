# -*- coding: utf-8 -*-
"""Copy the payload ELFs of the payloads folder into the two places the builds .incbin them from,
and write down which release each embedded copy is.

    python tools/sync_payload_bins.py            # copy what differs, rewrite payload_versions.h
    python tools/sync_payload_bins.py --check    # fail if anything differs, change nothing
    python tools/sync_payload_bins.py --src DIR  # read another payloads folder
    python tools/sync_payload_bins.py --pins DIR # also put a pinned build back from DIR (read only; 4.0.4)
    python tools/sync_payload_bins.py --learn    # NETWORK, GET only: name every release's ELFs

WHY A COPY AND NOT A PATH. Every .incbin in payload_bundle.h is resolved RELATIVE to
ps5-app/onconsole (that is why both build scripts cd there first), and a build must not depend on a
folder that exists on one PC only - the ELF has to be buildable on a machine that has never seen
the payloads folder. So the bytes live in the repo beside the other embedded blobs, and this tool is
the one place that says where they came from.

WHICH FOLDER (4.0.0, CONTRACT C7): the one resolver every tool asks, payloads.default_source_root()
(PMS_PAYLOAD_SRC; else <system drive>\\Mutant Shop once it holds Payloads or Homebrews; else the
3.99.5 "Mutant Payloads & HomeBrews" folder while it is there), unless --src names one. The folder
read is printed first. A folder that is not on this PC while the catalogue lists files that came
from it (have:true) is a failure that says what to do - nothing is copied or written - because a
--check that passes without the folder it checks against has checked nothing. Only a catalogue
that lists nothing from a folder lets a PC without one through (the headers come from the repo).

WHAT IT REFUSES TO COPY. Our own two artifacts are in that folder. An artifact that embeds a copy
of itself is the recursion ps4-app/build-all-wsl.sh exists to prevent, and it grows without bound.
And from 3.99.4, anything the bundle headers do not .incbin: a payload the folder holds but neither
console carries (PS4Mount-PS4 is offered, not embedded) would otherwise be copied into the repo as
2.3 MB nothing reads, and --check would stay red until it was.
And from 4.0.0, a payload the catalogue calls `local_only` (Leonida Menu: no upstream, the user's own
copy is the one sent): never copied, whatever it is called - its bytes are asked too, because a renamed
copy is still itself - and a bundle header that embeds one is an error, as is one that embeds a game
item.
TWO FILES OF ONE NAME ARE TOLD APART BY THEIR PATH (4.0.0). Kstuff-NG's and kstuff-lite's are both
kstuff.elf, each in a folder of its own; asked by name alone, both were the entry the last one read had, and
whichever came second was copied over the other. A `retired` project's copy is never embedded: check_bundle()
holds every copy to the entry its file is named after, by the marker in its bytes.

WHAT THIS APP CARRIES FOR ITS MAKERS (4.0.0; curated `bundled` "carried/<console>/<entry>.elf"). The Leonida Menu is
published nowhere, so the app brings it: in the exe and in that console's own build, which is the one game
item a bundle header may embed - and must, or the two would not be one app. UNLESS ITS ENTRY SAYS THE EXE ALONE CARRIES IT
(4.0.3, curated `bundled_in` {"<console>": "exe"}): Leonida Menu 0.7.1 is 35 MB, 17.9 MB packed, past what the PS5 build
has room for, so that console's header embeds no row of it - and may not - while what the payload reads beside itself
(PAYLOAD_BESIDE) stays required there all the same: a console makes those when a PC has sent it the menu. The
repository's copy is still the exe's, and still pinned (PINNED). Its copy in the folder lies
under Game Mods, wherever the catalogue says; one that is OLDER than the repository's is never copied over
it, because the app itself brings that folder up to date (its tile's Update) and a build must not take the
menu back. (Its documents, payloads/<folder>/, are replaced by hand: no tool knows a new set of them. Their sha256
goes into known-versions.json with the build's, and tools/test_carried.py fails without it.) What the payload reads
beside itself is one table in the catalogue and one in the bundle header, and they must say the same - the place an
earlier version read it from (`was`) as well.

PACKED. A row of the bundle header may embed <file>.z: the file as raw deflate, which the console unpacks and checks by
its sha256. This tool makes it, from the file beside it, whenever what is there does not unpack to exactly
those bytes; --check fails then. Every other line here is about the file, never about the .z.

THE VERSIONS OF WHAT IS EMBEDDED (3.99.4). Both ELFs write their bundled payloads out at boot, and
both keep a payload the user TOOK over the bundled one - which was right for a newer download and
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
  PAYLOAD_KNOWN     {stem, sha256, version, from}   every payload and helper ELF assets/payloads/
                    known-versions.json names (--learn fills it from the releases themselves), plus
                    each bundle row. A sha names one file, so a console holding bytes nobody wrote a
                    note for can still name them - the measured case is a PS4Mount v0.5.1 slot.
                    `from` (4.0.0) is the project that published those bytes, as owner/repo: the
                    record known-versions.json keeps for the sha, or - for a bundle row it does not
                    know - the repo of the catalogue row holding the same bytes; "" when nothing
                    says. Spelled exactly as curated.json spells the repo, so a console compares
                    it with PAYLOAD_PROJECTS byte for byte.
  PAYLOAD_POLICY    {stem, proc, jailbreak, helper, game_guard, on_update}   one row per payload
                    stem and helper stem of that console's catalogue, so the console applies the
                    restart rules (CONTRACT C3) to a restart= it is sent, whatever the caller says.
                    on_update is payloads.on_update_of()'s answer as ONE CHARACTER, written out word
                    by word in POLICY_LETTERS: 'r' restart, 's' stage, 'm' manual, and since 4.0.0
                    'o' run-once (an installer whose update is one run of the staged copy) and 'u'
                    self-update (Payload Manager). Never the word's first letter - run-once would be
                    'r', RESTART. shared/pms_keep.h's pms_policy_word reads them back. A word this
                    tool does not know is an error, and so is one payloads.on_update_of() reads as
                    another. A stem with no row is never restarted.
  PAYLOAD_PORTS     {stem, port, probe}   (PS5 only) the port of each payload that names no
                    process of its own: Payload Manager lists such a payload as "payload.elf"
                    (measured, CONTRACT 0.5.2), so its port is the only evidence the PS5 has that
                    it runs (0.5.3) - OmniPad's 8095. port_rows() says which rows qualify; the PS4
                    header has no such table (its live rule is its own). `probe` (4.0.0) is how the
                    port is asked: "" a bounded loopback connect, "http" one GET whose status line is
                    read - Kraken Mount's 8097, which a bare connect-and-close must never touch - and
                    "udp" a bind that fails while the port is taken - ps5debug-NG's 1010, whose TCP
                    ports this app never touches. The console reads the field behind #ifdef
                    PAYLOAD_PORTS_PROBE.
  PAYLOAD_PROJECTS  {stem, from, marker}   (4.0.0, both consoles) one row per catalogue entry
                    whose stem it shares with ANOTHER PROJECT on that console - a FAMILY stem.
                    kstuff-lite and Kstuff-NG are both kstuff.elf, run as kstuff.elf and land in
                    one Payload Manager slot, so the bytes are the only way to tell them apart. A
                    console names the project of a family stem's copy by its sha's PAYLOAD_KNOWN
                    `from` first, else by the ONE of the stem's markers found in the file
                    (CONTRACT D2), and never ranks a version of one project against another's.
                    A stem with no row is not a family and is handled exactly as before.
  PAYLOAD_RETIRED   {stem, from}   (4.0.0, both consoles) the members of a family another member took the
                    place of (curated.json's `retired`): their bytes are still named, and the successor
                    goes over them without a question - never they over it. A table of its own, so code and
                    tests that read PAYLOAD_PROJECTS alone are as they were; read behind its own #ifdef.

AND FIVE MORE IN 4.0.0, each read by one console behind its own #ifdef ..._COUNT, each made from
curated.json alone (nothing the build machine's folder holds can add or take a row):

  PAYLOAD_CONFLICTS      {stem, other}   (PS5) two payloads that never run together, from an entry's
                         top-level `conflicts` (Kraken Mount and ShadowMountPlus). One row per pair:
                         the console reads it both ways. A Run of one while the other runs is refused
                         there. A game item's `game.conflicts` is NOT in it: the page asks about those and a
                         second press sends the item anyway, which a refusal here would stop. The same
                         split as payloads.conflict_running() and the page's phbConflictOf().
  PAYLOAD_INSTALLERS     {stem}          (PS5) the payloads that install an app (`installs`): they may be
                         placed up to 160 MiB, every other payload up to 64.
  PAYLOAD_VERSION_FILES  {stem, path}    (PS5) the console file whose first line is the installed version
                         (`version_file`).
  PAYLOAD_PACK_PROTECT   "/path" or "NAME:/path"   (PS5) the folders no data pack may be or hold, which
                         the console hands to zp_pack_place: gen_payload_catalog.protected_folders(),
                         the same list the generator checks a `pack_dir` against.
  PAYLOAD_BINS           {from, asset, file_as}    (PS4) the catalogue's .bin payloads: the project, the
                         needle its releases name the file with, and the one name it lands under. A raw
                         .bin is run only when the console knows it (CONTRACT E5), and this table is how
                         its own download of one is told from any other; PAYLOAD_KNOWN names the .bin
                         builds --learn has read, by their sha.

TWO PROJECTS IN ONE SLOT MUST BE TELLABLE APART, or the table is refused (ValueError: --check fails
and nothing is written). Every member of a family needs a repo (its `from`) and a marker a C string
can carry - an empty marker is found in every file; no two members may be one project; no member's
marker may sit inside another member's, because then both are found in the other's bytes; and the
copy this build embeds of a family stem must carry exactly one member's marker, the same project
known-versions.json names for its sha. A family whose members cannot be told apart is a catalogue
question, never a guess.

ADDITIVE FOR THE CONSOLE CODE. Both servers read PAYLOAD_KNOWN's stem, sha256 and version by name,
so a fourth member compiles unchanged; PAYLOAD_PROJECTS is a new array with its own
PAYLOAD_PROJECTS_COUNT, and the two arrive together - code that reads PAYLOAD_KNOWN[i].from can
stand behind #ifdef PAYLOAD_PROJECTS_COUNT.

NOT FROM THE BUILD MACHINE'S FOLDER ALONE. The generated catalogue lists the bundled payloads
(ftpsrv, nanodns, kstuff, ShadowMountPlus, Payload Manager, OnionHEN, the WebKit installer) only when
the folder it was generated from holds them, because none of them is offered (`catalog` is not set).
Built from that alone, a PC missing kstuff would ship a PS5 that has no PAYLOAD_POLICY row for it -
and a stem with no row is never restarted - while every gate stayed green. So each table also reads a
row for every payload a bundle header embeds, and for our own program, out of curated.json; and a
bundle row's version is the one known-versions.json proves for its sha256 first, so a console names
those bytes the same way through PAYLOAD_VERSIONS and through PAYLOAD_KNOWN.

THE FIRMWARE OF EVERY ROW AND EVERY KNOWN BUILD (4.0.2). A PS5 on 14.xx runs none of the builds 4.0.1 carried (their
SDK start-up does not know its firmware), and Kstuff-NG v1.06 publishes one kstuff for 13.60 and below and another
for 14.00-14.42 that neither checks where it runs. So:

  pb_entry_t fw_lo, fw_hi   the bundle header names the firmware each row is for (major*100+minor, 0 = no end;
                    neither = every firmware). One payload may have a row for 13.60 and below and one for 14.xx under
                    one console name; a console writes, starts and offers only the row that takes its firmware.
  PAYLOAD_VERSIONS  carries the same two numbers, one row per BUNDLE ROW (two rows of one name are two rows), and
                    #define PAYLOAD_VERSIONS_FW says so.
  PAYLOAD_KNOWN_FW  {sha256, fw}   the range each known build is made for, as payloads.fw_range_for() reads it -
                    known-versions.json's fw_range for the sha, else the entry's variant for the asset it was
                    published as, its fw_since for the version, its fw_range. A sha with no range has no row: a console
                    refuses only what it KNOWS is for another firmware (server.c pl_fw_refuses - and on 13.60 and
                    below only a build made for nothing but firmware above 13.60, so every console there is 4.0.1's).

check_bands() refuses (ValueError) a band no console can read, two rows of one name whose bands meet or a row of such
a name without one, and - on the PS5 - a row that reaches past 13.60 for a build its makers did not make for every one
of those firmwares (a row with no band reaches every firmware, so every PS5 row but our own installer's has one). Its
part at and below 13.60 is not held to a lower end its makers name: there the table is 4.0.1's.

THE CARRIED BUILDS ARE PINNED (4.0.2, PINNED). Every third-party row of the PS5's bundle is the build this release
decided to carry - so a newer file in the payloads folder never replaces one (the folder is not asked for it, and --check
does not compare it). The rows for 13.60 and below were byte for byte 4.0.1's from 4.0.2 to 4.0.3; from 4.0.4 they are the
newest build of each project made for those firmwares (Kstuff-NG v1.05 - its makers tested v1.05 on 13.60 and below, and
say v1.06's file for that range is not - ShadowMountPlus 1.17beta13b, ftpsrv 1.16.2-ng, nanoDNS 0.4a, OnionHEN
v1.0.0-beta10, Payload Manager v0.6.7, the WebKit autoloader installer v0.9.1), each checked against its
release's published sha256 before it was pinned. --check fails when a repository copy is not its pin; a plain run puts
back a pinned copy from any file of the folder - or of a folder --pins names, which is only ever read - whose sha256 is
the pin, and when there is none says which release it is (known-versions.json records every pin) and where to get it.
The pins speak for the repository's own copies only (DEST as it ships): a run that writes into another folder copies the
folder as before.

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
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)        # gen_payload_catalog, when this file is loaded by another tool
CATALOG = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")
KNOWN = os.path.join(ROOT, "assets", "payloads", "known-versions.json")
CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")

sys.path.insert(0, os.path.join(ROOT, "companion"))
import payloads as P        # noqa: E402  (the stem rule and the restart policy live there, once)
import gen_payload_catalog as G     # noqa: E402  (which folders a data pack is kept away from)

OURS = ("PKG-MUTANT-SHOP.elf", "PKG-MUTANT-SHOP-PS4.elf")
# OUR OWN BUILD'S PARTS IN A BUNDLE. build-installer-wsl.sh rebuilds pms-installer.elf at the start
# of every PS5 build, after this header was written, so a sha recorded here would describe the
# previous build's installer. It gets no row; the boot keep rule always writes this build's copy.
OWN_PARTS = ("pms-installer.elf",)

DEST = {
    "PS5": os.path.join(ROOT, "ps5-app", "onconsole", "payloads"),
    "PS4": os.path.join(ROOT, "ps4-app", "onconsole", "payloads"),
}
# (4.0.2) the folders PINNED speaks for: DEST as it ships, whatever a caller points DEST at
REPO_DEST = dict(DEST)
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
# { "name", "filename", port, autostart, udp, sym, sym_end[, packed[, fw_lo, fw_hi]] }
_ROW_RE = re.compile(r"\{\s*\"([^\"]*)\"\s*,\s*\"([^\"]+)\"\s*,\s*-?\d+\s*,\s*-?\d+\s*,\s*-?\d+\s*,"
                     r"\s*(\w+)\s*,\s*(\w+)\s*(?:,\s*(\d+)\s*(?:,\s*(\d+)\s*,\s*(\d+)\s*)?)?\}")
# { "stem", "/a/path/on/the/console", sym, sym_end[, "/its earlier path"] } - or 0, 0 for a folder (PAYLOAD_BESIDE)
_BESIDE_RE = re.compile(r"\{\s*\"([^\"]+)\"\s*,\s*\"(/[^\"]*)\"\s*,\s*(\w+)\s*,\s*(\w+)\s*"
                        r"(?:,\s*\"(/[^\"]*)\"\s*)?\}")
PACKED = ".z"                   # what a packed row embeds: <file>.z, raw deflate (RFC 1951) of <file>
_SHA_RE = re.compile(r"^[0-9a-f]{64}$")

HEAD = "/* generated by tools/sync_payload_bins.py from the catalogue - do not edit */"
VERSIONS_DECL = ("static const struct { const char *file; const char *version; "
                 "const char *sha256; int fw_lo; int fw_hi; } PAYLOAD_VERSIONS[] = {")
# EVERY TABLE AFTER PAYLOAD_VERSIONS IS MARKED UNUSED ON PURPOSE. -Wall warns about a static const
# array that nothing reads, and a console build that does not read one yet (PAYLOAD_PROJECTS until
# the 4.0.0 identity code lands) or no longer reads it should not print a warning nobody acts on.
# The attribute changes nothing else.
KNOWN_DECL = ("static const struct { const char *stem; const char *sha256; const char *version; "
              "const char *from; } PAYLOAD_KNOWN[] __attribute__((unused)) = {")
PROJECTS_DECL = ("static const struct { const char *stem; const char *from; const char *marker; } "
                 "PAYLOAD_PROJECTS[] __attribute__((unused)) = {")
RETIRED_DECL = ("static const struct { const char *stem; const char *from; } PAYLOAD_RETIRED[] "
                "__attribute__((unused)) = {")
POLICY_DECL = ("static const struct { const char *stem; const char *proc; unsigned char jailbreak, "
               "helper, game_guard; char on_update; } PAYLOAD_POLICY[] __attribute__((unused)) = {")
PORTS_DECL = ("static const struct { const char *stem; int port; const char *probe; } PAYLOAD_PORTS[] "
              "__attribute__((unused)) = {")
CONFLICTS_DECL = ("static const struct { const char *stem; const char *other; } PAYLOAD_CONFLICTS[] "
                  "__attribute__((unused)) = {")
INSTALLERS_DECL = ("static const struct { const char *stem; } PAYLOAD_INSTALLERS[] "
                   "__attribute__((unused)) = {")
VFILES_DECL = ("static const struct { const char *stem; const char *path; } PAYLOAD_VERSION_FILES[] "
               "__attribute__((unused)) = {")
PROTECT_DECL = "static const char *const PAYLOAD_PACK_PROTECT[] __attribute__((unused)) = {"
BINS_DECL = ("static const struct { const char *from; const char *asset; const char *file_as; } "
             "PAYLOAD_BINS[] __attribute__((unused)) = {")
KNOWN_FW_DECL = ("static const struct { const char *sha256; const char *fw; } PAYLOAD_KNOWN_FW[] "
                 "__attribute__((unused)) = {")
# THE BUILDS THIS RELEASE CARRIES, BY THE sha256 OF EACH REPOSITORY COPY (4.0.2; see the top of this file). The rows for
# 13.60 and below (4.0.4) are the newest builds their makers published for those firmwares; the rows for 14.00-14.42 are
# the builds their makers published for those firmwares (Kstuff-NG v1.06 kstuff-14xx.elf, ShadowMountPlus 1.17beta13b,
# ftpsrv 1.16.2-ng, nanoDNS 0.4a) - each checked against its release's digest before it was carried. A new build goes in
# by changing its line here and its file. 13.60 and below, 4.0.4 (4.0.1's builds in brackets):
#   ShadowMountPlus 1.17beta13b (1.7beta12), ftpsrv 1.16.2-ng (1.16-ng-stable), nanoDNS 0.4a (0.4), Kstuff-NG v1.05 (v1.04:
#   the newest made AND tested for 13.60 and below - v1.06's kstuff.elf is not tested there, by its own notes), OnionHEN
#   v1.0.0-beta10 (v1.0.0-beta2), Payload Manager v0.6.7 (v0.6.5), the WebKit autoloader installer v0.9.1 (v0.8.4 - the
#   build every 13.60 console that ran 4.0.1 to 4.0.3 was given at boot); PS4Mount v0.8.0 as it was.
# (4.0.3) payloads/leonidaloader.elf is Leonida Menu v0.7.1 - the exe's copy alone now (curated `bundled_in`): the PS5
# build embeds no row of it, and its pin speaks for the file the exe takes from here.
PINNED = {
    "PS5": {
        "payloads/shadowmountplus.elf": "ae28a25402ffa3d11edf0de835aab052d2514ac7b1a4b0a50c38ddb853b5986e",
        "payloads/ftpsrv.elf": "284783dbf014235c44904ed83a2900398576191ce49dc2ccdc258d802a35a673",
        "payloads/nanodns.elf": "9accb9763d126fd012eb75d870791d6ed104036424d63cefd7bbc37713b1f464",
        "payloads/kstuff-ng.elf": "9eaf97eb17fe570ae8d30d553ff4b980252304ee06826070a5c565245e20bdcf",
        "payloads/onionhen.elf": "5da49a32c9b555e075834224e10ef788bf6b8fb0978ddb7dac501795b2b0f44b",
        "payloads/pldmgr.elf": "08a7d721f2f266f292cbb13d64d6b1e21f671b75e8d7c87b2cb098e9ccb844fb",
        "payloads/webkit-autoloader-installer.elf": "ef36d77f5bc83fca3a580326c6cef74820b96321578d7d344ec246f858271904",
        "payloads/ps4mount.elf": "2f7d548cdb5c2beba631299fa9f1e5c18cca65c648443f9f36ffab9940a6a5ac",
        "payloads/leonidaloader.elf": "c9742632003c7fa05a2c5fd17c2bd7265b35b3653144b91c15c639babd41abbc",
        "payloads/fw14/shadowmountplus.elf": "ae28a25402ffa3d11edf0de835aab052d2514ac7b1a4b0a50c38ddb853b5986e",
        "payloads/fw14/ftpsrv.elf": "284783dbf014235c44904ed83a2900398576191ce49dc2ccdc258d802a35a673",
        "payloads/fw14/nanodns.elf": "9accb9763d126fd012eb75d870791d6ed104036424d63cefd7bbc37713b1f464",
        "payloads/fw14/kstuff-ng.elf": "4774ca67f714d2ea2e26b7cd24f59ea949ecf51ecd3545908e84b903046df002",
    },
}
# The highest firmware 4.0.1 runs on: a row's part at or below it is that release's table, never held to a lower end.
FW_401_TOP = 1360
# EVERY on_update WORD AND ITS CHARACTER, WRITTEN OUT. The first letter was the rule while the words
# were restart, stage and manual; "run-once"[0] is 'r', and an installer's row would have said RESTART.
# shared/pms_keep.h's pms_policy_word is the reader (tools/test_payload_projects.py runs it over these).
POLICY_LETTERS = {"restart": "r", "stage": "s", "manual": "m", "run-once": "o", "self-update": "u"}
# HOW A port MAY BE ASKED: "" a connect, "udp" a bind (nothing is sent), "http" one GET. Any other
# word is an error: a console that does not know it would fall back to the bare connect.
PROBES = ("", "udp", "http")
# PORTS THAT NAME NO ONE PAYLOAD, never put in PAYLOAD_PORTS whatever a row says: 9020 and 9021 are
# loaders more than one homebrew enabler opens (OnionHEN's onion_elfldr and HyperHEN's own on 9020,
# elfldr on 9021 - CONTRACT A1), 9045 is OmniPad's frame injector, which must never be probed, and
# 9090 is GoldHEN's loader. The console refuses 9045 and 9090 again on its own side. 744, 755 and 3232
# are the debuggers' command, event and log ports: the first writes kernel memory for whoever connects.
NEVER_PORTS = (744, 755, 3232, 9020, 9021, 9045, 9090)


def _count(name):
    return "#define %s_COUNT ((int)(sizeof(%s)/sizeof(%s[0])))" % (name, name, name)


def sha(p):
    h = hashlib.sha256()
    with io.open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def _bundle_table(plat):
    """[(on-console file name, what the build embeds, relative to onconsole/, packed)] in table order, or None.

    Read from the header itself, comments stripped, so this cannot drift from what the build
    embeds: a row is (name, filename, port, autostart, udp, sym, sym_end[, packed]) and `sym` is the symbol
    an INCBIN line binds to its file.
    """
    try:
        with io.open(BUNDLE[plat], encoding="utf-8") as f:
            txt = _COMMENT_RE.sub(" ", f.read())
    except Exception:
        return None
    files = dict(_INCBIN_RE.findall(txt))
    return [(fname, files[sym], packed not in ("", "0"))
            for _name, fname, sym, _end, packed, _lo, _hi in _ROW_RE.findall(txt) if sym in files]


def bundle_bands(plat):
    """[(on-console file name, repo copy path relative to onconsole/, fw_lo, fw_hi)] for one console's bundle, in table
    order - None when the header cannot be read (4.0.2). A packed row's path is the FILE's; a row that names no
    firmware is (0, 0)."""
    try:
        with io.open(BUNDLE[plat], encoding="utf-8") as f:
            txt = _COMMENT_RE.sub(" ", f.read())
    except Exception:
        return None
    files = dict(_INCBIN_RE.findall(txt))
    out = []
    for _name, fname, sym, _end, packed, lo, hi in _ROW_RE.findall(txt):
        if sym not in files:
            continue
        rel = files[sym]
        if packed not in ("", "0") and rel.endswith(PACKED):
            rel = rel[:-len(PACKED)]
        out.append((fname, rel, int(lo or 0), int(hi or 0)))
    return out


def pinned(plat, rel):
    """The sha256 the repository's copy at `rel` (relative to onconsole/) is pinned to, "" when it is not (4.0.2). Only
    for the repository's own folders: a caller that points DEST elsewhere copies the folder as before."""
    if os.path.normcase(os.path.abspath(DEST.get(plat) or "")) != os.path.normcase(
            os.path.abspath(REPO_DEST.get(plat) or "")):
        return ""
    return (PINNED.get(plat) or {}).get(rel, "")


def pin_rows(plat):
    """[(rel, absolute path, pinned sha256)] of one console's pinned copies (4.0.2), [] while DEST is not its own."""
    base = os.path.dirname(DEST.get(plat) or "")
    return [(rel, os.path.join(base, rel.replace("/", os.sep)), h)
            for rel, h in sorted((PINNED.get(plat) or {}).items()) if pinned(plat, rel)]


def sync_pinned(check, src=None, extra=()):
    """The pinned copies that are not their pin: [(rel, why)]. Without `check`, one that is not is put back from a file of
    the payloads folder `src` - or (4.0.4) of a folder in `extra` (--pins: a download of a build the payloads folder does
    not hold, such as Kstuff-NG v1.05; only ever read) - whose sha256 is the pin, when there is one (4.0.2). The reason of
    one that stays says which release the pin is, as known-versions.json records it (pin_release)."""
    out, found = [], None
    folders = [f for f in [src] + list(extra or ()) if f and os.path.isdir(f)]
    for plat in ("PS5", "PS4"):
        for rel, path, want in pin_rows(plat):
            have = sha(path) if os.path.isfile(path) else ""
            if have == want:
                continue
            if not check and folders:
                if found is None:
                    found = {}
                    for top in folders:
                        for dp, _dn, fn in os.walk(top):
                            for f in fn:
                                if f.lower().endswith(".elf"):
                                    q = os.path.join(dp, f)
                                    try:
                                        found.setdefault(sha(q), q)
                                    except OSError:
                                        pass
                if want in found:
                    d = os.path.dirname(path)
                    if not os.path.isdir(d):
                        os.makedirs(d)
                    shutil.copy2(found[want], path)
                    print("   put back %s/%s <- %s (its pinned build)" % (plat, rel, found[want]))
                    continue
            said = pin_release(want)
            out.append(("%s/%s" % (plat, rel),
                        ("missing" if not have else "is %s, pinned %s" % (have[:12], want[:12]))
                        + ("; the pin is %s" % said if said else "")))
    return out


def pin_release(h):
    """Which release a pinned sha256 is, as known-versions.json records it ("EchoStretch/kstuff-ng v1.05, kstuff.elf"), ""
    when it records none (4.0.4): what to download when the payloads folder does not hold that build."""
    rec = _known().get(h) or {}
    if not isinstance(rec, dict) or not rec.get("version"):
        return ""
    return "%s %s%s" % (rec.get("from") or "", rec["version"], (", " + rec["asset"]) if rec.get("asset") else "")


def bundle_rows(plat):
    """[(on-console file name, repo copy path relative to onconsole/)] for one console's bundle,
    in table order - or None when the header cannot be read. A packed row's is the FILE, not its .z."""
    rows = _bundle_table(plat)
    return None if rows is None else [
        (fname, rel[:-len(PACKED)] if packed and rel.endswith(PACKED) else rel) for fname, rel, packed in rows]


def packed_rows(plat):
    """[(the file, its packed copy)] - absolute paths - of the rows this console's build embeds packed. Raises
    ValueError when a row says packed and embeds no .z, or the other way round: the console would write the
    packed bytes out as the payload, or try to unpack a payload."""
    base, out = os.path.dirname(BUNDLE[plat]), []
    for fname, rel, packed in (_bundle_table(plat) or []):
        if packed != rel.endswith(PACKED):
            raise ValueError("%s: the bundle row of %s embeds %s but says packed is %d"
                             % (plat, fname, rel, packed))
        if packed:
            p = os.path.join(base, rel.replace("/", os.sep))
            out.append((p[:-len(PACKED)], p))
    return out


def unpacks_to(packed, path):
    """Is the file at `packed` raw deflate of exactly the file at `path`?"""
    try:
        with io.open(path, "rb") as a, io.open(packed, "rb") as b:
            d = zlib.decompressobj(-15)
            return d.decompress(b.read()) == a.read() and d.eof and not d.unused_data
    except (OSError, zlib.error):
        return False


def sync_packed(check):
    """The packed copies that are not their files': written (or, with --check, only named). [relative path]."""
    stale = []
    for plat in sorted(BUNDLE):
        for path, packed in packed_rows(plat):
            if unpacks_to(packed, path):
                continue
            stale.append(os.path.relpath(packed, ROOT))
            if check or not os.path.isfile(path):
                continue
            with io.open(path, "rb") as f:
                c = zlib.compressobj(9, zlib.DEFLATED, -15, 9)
                body = c.compress(f.read()) + c.flush()
            with io.open(packed + ".part", "wb") as f:
                f.write(body)
            os.replace(packed + ".part", packed)
            print("   packed %s (%d bytes)" % (stale[-1], len(body)))
    return stale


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
    request by stem, so the page can still ask for it by the name it has in the folder.

    ASKED BY ITS PATH, NEVER BY ITS NAME: two projects' kstuff.elf lie in two folders of one console. A file
    the catalogue does not list is nobody's, and is copied only when it is called what a bundle row embeds -
    never when it is a retired project's, whose copy may be called just that (retired_bytes).

    Returns (wanted, skipped): `skipped` lists "<platform>/<name>" for payloads in the folder that no
    bundle header embeds, and for a local_only one, which is never copied whatever a header says.

    A CARRIED GAME ITEM LIES UNDER GAME MODS (4.0.0), which nothing else here reads: the one copy the catalogue names
    as the item is taken from there, when it is not older than the one the repository holds (keeps_repo).
    """
    cat = {}
    local, gone = local_only_entries(), retired_entries()
    for it in _catalog_items():
        if it.get("kind") == "payload" and it.get("path"):
            cat[(it["platform"], str(it["path"]).lower())] = it["id"]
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
                rel = os.path.relpath(os.path.join(dp, f), src).replace("\\", "/").lower()
                ident = cat.get((plat, rel)) or os.path.splitext(f)[0]
                mine = ident if ident in local else local_only_bytes(os.path.join(dp, f), plat, local)
                if not mine and (plat, rel) not in cat:
                    mine = local_only_bytes(os.path.join(dp, f), plat, gone)
                if mine:
                    skipped.append("%s/%s" % (plat, mine + ".elf"))
                    continue
                if emb is not None and (ident + ".elf") not in emb:
                    skipped.append("%s/%s" % (plat, ident + ".elf"))
                    continue
                out.append((plat, ident + ".elf", os.path.join(dp, f)))
    for it in _catalog_items():
        rel = str(it.get("path") or "")
        if not (P.is_carried(it) and it.get("have") and rel.startswith(P.GAME_MODS + "/")):
            continue
        plat, name = _plat_of(it), os.path.basename(str(it["bundled"]))
        p = os.path.join(src, *rel.split("/"))
        # (4.0.3: a carried file the exe alone takes - bundled_in - is the repository's copy all the same, embedded or not)
        names = set(embedded_names(plat) or ()) | set(carried_names(plat))
        if os.path.isfile(p) and name in names and not keeps_repo(plat, name, p):
            out.append((plat, name, p))
    return sorted(out), sorted(skipped)


def keeps_repo(plat, name, path):
    """Is the carried copy in the repository a LATER build than the folder's (by version, then by the day it was built -
    payloads.build_cmp)? Then the folder's is never copied over it."""
    pays = _curated().get("payloads")
    c = (pays if isinstance(pays, dict) else {}).get(os.path.splitext(name)[0]) or {}
    mine = P.build_facts(os.path.join(DEST[plat], name), str(c.get("ver_re") or ""))
    return bool(mine[0]) and P.build_cmp(mine, P.build_facts(path, str(c.get("ver_re") or ""))) == 1


WHAT_TO_DO = ("Put the folder back, or point PMS_PAYLOAD_SRC (or --src) at the folder that holds "
              "Payloads and Homebrews.")


def source_folder(given=None):
    """(the payloads folder to read, why that one). `given` is --src; else the one resolver,
    payloads.default_source_root() (CONTRACT C7) - never a folder name of this tool's own."""
    if given:
        return os.path.normpath(given), "--src"
    why = ("PMS_PAYLOAD_SRC" if (os.environ.get("PMS_PAYLOAD_SRC") or "").strip()
           else "this PC's payloads folder")
    return P.default_source_root(), why


def held_count(items=None):
    """How many rows the catalogue says came from the folder it was made from (have:true)."""
    items = _catalog_items() if items is None else items
    return sum(1 for i in items if isinstance(i, dict) and i.get("have"))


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


def _repo_names(cur=None):
    """{lower-case owner/repo: the spelling curated.json gives it}.

    GitHub matches owner and repo names in any case, a C strcmp does not. Every `from` this tool
    writes is spelled the catalogue's way, so PAYLOAD_KNOWN and PAYLOAD_PROJECTS can never differ
    only in case and leave a console calling one project's bytes "another project".
    """
    cur = _curated() if cur is None else cur
    out = {}
    for sec in ("payloads", "homebrews"):
        grp = cur.get(sec)
        for c in (grp.values() if isinstance(grp, dict) else []):
            if isinstance(c, dict) and c.get("repo"):
                r = str(c["repo"]).strip()
                out.setdefault(r.lower(), r)
    return out


def _from_name(repo, names):
    """One project's name as a table writes it: the catalogue's spelling, "" when unusable."""
    r = str(repo or "").strip()
    r = names.get(r.lower(), r)
    return r if _c_str(r) is not None else ""


def local_only_entries(cur=None):
    """{key: entry} of the payloads the catalogue calls local_only: no upstream, and never carried."""
    cur = _curated() if cur is None else cur
    pays = cur.get("payloads") if isinstance(cur.get("payloads"), dict) else {}
    return dict((k, c) for k, c in pays.items() if isinstance(c, dict) and c.get("local_only"))


def retired_entries(cur=None):
    """{key: entry} of the payloads whose project another one took the place of: named, never carried."""
    cur = _curated() if cur is None else cur
    pays = cur.get("payloads") if isinstance(cur.get("payloads"), dict) else {}
    return dict((k, c) for k, c in pays.items() if isinstance(c, dict) and c.get("retired"))


def local_only_bytes(path, plat, local):
    """The entry of `local` (local_only_entries, retired_entries) whose marker is inside this file, "" when
    none - so a copy somebody renamed after a payload this app carries is still never carried."""
    for key in sorted(local):
        c = local[key]
        if c.get("marker") and P.curated_serves(c, plat) and P._marker_in(path, str(c["marker"])):
            return key
    return ""


def carried_names(plat, cur=None):
    """{file name under payloads/: entry key} of what the catalogue says this app carries for this console - in the exe,
    and (built_in_names) in this console's own build unless its entry says the exe alone does."""
    cur = _curated() if cur is None else cur
    pays = cur.get("payloads") if isinstance(cur.get("payloads"), dict) else {}
    out = {}
    for key, c in pays.items():
        b = c.get("bundled") if isinstance(c, dict) else None
        rel = str((b.get(plat) if isinstance(b, dict) else b) or "")
        if rel.startswith("%s/%s/" % (P.CARRIED_DIR, plat)):
            out[rel.split("/", 2)[2]] = key
    return out


def exe_only(c, plat):
    """Does this entry say the exe alone carries its file for `plat` (4.0.3, curated `bundled_in` {"PS5": "exe"})?"""
    inside = (c or {}).get("bundled_in") if isinstance(c, dict) else None
    return isinstance(inside, dict) and inside.get(plat) == "exe"


def built_in_names(plat, cur=None):
    """...of those, what this console's own build embeds too: every carried file whose entry does not say exe only."""
    cur = _curated() if cur is None else cur
    pays = cur.get("payloads") if isinstance(cur.get("payloads"), dict) else {}
    return dict((n, k) for n, k in carried_names(plat, cur).items() if not exe_only(pays.get(k), plat))


def beside_rows(plat):
    """{(stem, the path on the console, the repo file its bytes are; "" for a folder)} of a bundle header's PAYLOAD_BESIDE,
    with the path an earlier version read it from where the row has one."""
    try:
        with io.open(BUNDLE[plat], encoding="utf-8") as f:
            txt = _COMMENT_RE.sub(" ", f.read())
    except OSError:
        return set()
    files = dict(_INCBIN_RE.findall(txt))
    return set((stem, dest, "" if (sym, end) == ("0", "0") else files.get(sym) if end == sym + "_end" else "(%s)" % sym)
               + ((was,) if was else ()) for stem, dest, sym, end, was in _BESIDE_RE.findall(txt))


def beside_wanted(plat, cur):
    """...and what the catalogue says of the payloads this console's build carries: each `data_files` file published beside
    one (`bundled_with`) at its `dest`, and each of its `make_dirs`."""
    out = set()
    for name, key in carried_names(plat, cur).items():
        c, stem = cur["payloads"][key], P.proc_stem(name)
        w = c.get("bundled_with")
        box = str((w.get(plat) if isinstance(w, dict) else w) or "")
        for f, ent in (c.get("data_files") or {}).items():
            if box and P.carried_path("%s/%s" % (box, f)):
                out.add((stem, ent["dest"], "payloads/%s/%s" % (box.split("/", 2)[2], f))
                        + ((ent["was"],) if ent.get("was") else ()))
        out.update((stem, d, "") for d in (c.get("make_dirs") or ()))
    return out


def check_bundle(plat, cur=None):
    """Raises ValueError when this console's bundle header embeds what is never embedded: a local_only
    payload (by its entry or by the marker in its bytes), a game item the catalogue does not say this app
    carries, a payload whose port may only be asked over HTTP - the bundle's own port check is a bare
    connect - or a retired project's. When it does NOT embed one the catalogue says it carries, or does not put
    beside it what the catalogue says: the PC goes by the catalogue and a console with no PC by the header, and a
    path wrong in one of them is a file the payload never finds. And when a copy is not what its file says: the
    repo copy is named after its entry, so the bytes carry that entry's own marker (kstuff-lite's copied into
    payloads/kstuff-ng.elf named one project by its sha and by its marker, and went into the build as
    Kstuff-NG). (4.0.3) And one whose entry says the exe alone carries it (bundled_in) must NOT be embedded: two
    halves that disagree would put a build in the console the catalogue does not know it carries, or leave one out."""
    cur = _curated() if cur is None else cur
    pays = cur.get("payloads") if isinstance(cur.get("payloads"), dict) else {}
    local, carried = local_only_entries(cur), built_in_names(plat, cur)
    onconsole = os.path.dirname(BUNDLE[plat])
    held = set(rel for _f, rel in (bundle_rows(plat) or []))
    for name in sorted(carried):
        if "payloads/" + name not in held:
            raise ValueError("%s: the catalogue says this app carries %r, and the bundle header embeds no "
                             "payloads/%s" % (plat, carried[name], name))
    for name, key in sorted(carried_names(plat, cur).items()):
        if name not in carried and "payloads/" + name in held:
            raise ValueError("%s: the bundle header embeds payloads/%s, and the catalogue says the exe alone carries %r "
                             "(bundled_in)" % (plat, name, key))
    there, want = beside_rows(plat), beside_wanted(plat, cur)
    if there != want:
        raise ValueError("%s: the bundle header's PAYLOAD_BESIDE is not the catalogue's data_files and make_dirs: %s"
                         % (plat, "; ".join(["it lacks %s" % (r,) for r in sorted(want - there, key=str)]
                                            + ["nothing asks for %s" % (r,) for r in sorted(there - want, key=str)])))
    for fname, rel in (bundle_rows(plat) or []):
        if fname in OWN_PARTS or not rel.startswith("payloads/"):
            continue
        key = os.path.splitext(os.path.basename(rel))[0]
        c = pays.get(key) if isinstance(pays.get(key), dict) else {}
        path = os.path.join(onconsole, rel.replace("/", os.sep))
        mine = key if key in local else (local_only_bytes(path, plat, local) if os.path.isfile(path) else "")
        if mine:
            raise ValueError("%s: the bundle header embeds %s, which is %r - local_only, so never carried "
                             "by this app" % (plat, rel, mine))
        if isinstance(c.get("game"), dict) and key + ".elf" not in carried:
            raise ValueError("%s: the bundle header embeds %s, a game item (%r) - none is embedded unless its "
                             "entry says this app carries it" % (plat, rel, key))
        if c.get("retired"):
            raise ValueError("%s: the bundle header embeds %s, and %r is retired - %r is the one that is "
                             "carried" % (plat, rel, key, c["retired"]))
        if str(c.get("probe") or "").strip().lower() == "http":
            raise ValueError("%s: the bundle header embeds %s, whose port may only be asked over HTTP - the "
                             "bundle's own check is a bare connect" % (plat, rel))
        if c.get("marker") and os.path.isfile(path) and not P._marker_in(path, str(c["marker"])):
            raise ValueError("%s: the embedded %s does not carry the marker of %r (%r), so it is another "
                             "program" % (plat, rel, key, c["marker"]))


def version_rows(plat, items=None, kv=None):
    """[(file, version, sha256)] for one console's bundle - None when its header cannot be read.

    ONE NAME PER SHA. The version known-versions.json proves for these exact bytes (the release
    they were published as, by its digest) answers first, so PAYLOAD_VERSIONS and PAYLOAD_KNOWN
    never call one file two things - kstuff was "1.11" in one table and "v1.11" in the other, and
    a console names a file by whichever step answers (CONTRACT A3: two copies with the same sha
    carry the same version). It is also what this build machine's folder cannot take away: the
    catalogue's own version below is only there when the folder held the file.
    """
    full = version_rows_fw(plat, items, kv)
    return None if full is None else [(f, v, h) for f, v, h, _lo, _hi in full]


def version_rows_fw(plat, items=None, kv=None):
    """version_rows with each row's firmware: [(file, version, sha256, fw_lo, fw_hi)] - one per BUNDLE ROW (4.0.2: one
    name may have a row for 13.60 and below and one for 14.xx; one rel is still one row)."""
    rows = bundle_bands(plat)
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
    for fname, rel, lo, hi in rows:
        if (fname, rel) in seen or fname in OWN_PARTS:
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
        seen.add((fname, rel))
        out.append((fname, v, h, lo, hi))
    return out


def _curated_rows(plat, cur=None):
    """Catalogue-shaped rows, read from curated.json, for what one console is sure to carry.

    Every third-party payload its bundle header embeds (a bundle row's repo copy is named after
    the curated entry, see wanted()), under the file name the console writes it as; our own
    program; every entry the catalogue OFFERS (catalog:true), exactly as the generator offers
    it; every `retired` project, which no row lists any more and every console still has to name; and
    every local_only payload, under its own key - nothing publishes it, so no asset name gives it a stem;
    and (4.0.2) every entry that only names a file one console may run (made for it by `platform`, and
    none of the above). None of these depends on the build machine's folder.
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
                                         "same_size", "source_only", "asset", "file_as") if c.get(k) is not None)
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
    for key, c in sorted(retired_entries(cur).items()):
        if P.curated_serves(c, plat):
            r = dict((k, c.get(k)) for k in ("repo", "layer", "proc", "game_guard", "on_update", "asset")
                     if c.get(k) is not None)
            r.update(kind="payload", platform=plat, id=key, shape="elf")
            out.append(r)
    for key, c in sorted(local_only_entries(cur).items()):
        if P.curated_serves(c, plat):
            r = dict((k, c.get(k)) for k in ("layer", "proc", "game_guard", "on_update", "port", "probe")
                     if c.get(k) is not None)
            r.update(kind="payload", platform=plat, id=key, file=key + ".elf", shape="elf", local_only=True)
            out.append(r)
    # 4.0.2 (the firmware rule; one block, kept to the entries it is for): AN ENTRY THAT ONLY NAMES A FILE a console
    # may already run - made for one console by name, and neither offered, carried, retired nor local_only
    # (ElKerninoStuff, a kstuff of a third project; the El Nino autoloader installer) - is that console's too. Its
    # family is the one payloads.family_of and the page's phbFamilyOf count out of curated.json, and its restart
    # policy the one every lane applies, so the console's PAYLOAD_PROJECTS and PAYLOAD_POLICY name it as well.
    seen = set(r.get("id") for r in out)
    for key, c in sorted(pays.items()):
        if (isinstance(c, dict) and key not in seen and c.get("repo") and c.get("marker")
                and (c.get("platform") or c.get("platforms")) and P.curated_serves(c, plat)
                and not any(c.get(f) for f in ("catalog", "retired", "local_only", "ours", "place", "bundled"))):
            r = dict((k, c.get(k)) for k in ("repo", "layer", "proc", "game_guard", "on_update", "same_size",
                                             "asset", "file_as") if c.get(k) is not None)
            r.update(kind="payload", platform=plat, id=key, shape="elf")
            out.append(r)
    return out


def _sources(plat, items=None, cur=None):
    """The rows one console's tables are built from: the shipped catalogue's, then curated.json's
    (_curated_rows). A stem that both describe must be described alike - policy_rows says so."""
    items = _catalog_items() if items is None else items
    return [i for i in items if _plat_of(i) == plat] + _curated_rows(plat, cur)


def _elf_file_as(it):
    """(needle, stem) of a payload row whose releases name its .elf differently each time - the needle its
    releases name the file with and the stem of the one name it lands under (`file_as`) - else None.

    The PS5 Linux loader: ps5-linux-loader-all10-13-20261103-pro.elf lands as ps5-linux-loader.elf, so its
    releases are learned, and a console's copy named, by the needle - the stem of the published name is
    another one in every release. (A .bin payload has its own table and lane, bin_rows.)"""
    it = it or {}
    fa, needle = str(it.get("file_as") or "").strip(), str(it.get("asset") or "").strip().lower()
    if (it.get("kind") != "payload" or it.get("place") or it.get("local_only") or not needle
            or not fa.lower().endswith(".elf")):
        return None
    return needle, P.proc_stem(fa)


def _record_stem(rec):
    """The stem of the one name a known-versions record says its bytes land under (`file_as`, 4.0.3), "" when it says none.
    Written by hand, as a record's fw_range is, and only on a build no catalogue entry publishes (known-versions' README)."""
    fa = str((rec or {}).get("file_as") or "").strip()
    return P.proc_stem(fa) if fa else ""


def known_rows(plat, items=None, kv=None):
    """[(stem, sha256, version, from)]: every payload and helper ELF known-versions.json names that
    this console could hold, plus each of its bundle rows. Sorted, one row per sha.

    WHICH CONSOLE A RECORD BELONGS TO is read from the catalogue - the platforms whose rows (or whose
    apps' helpers) come from the record's repo - and then from the asset's own name, which tags the
    console for a project that builds both (ftpsrv-ps4.elf). A record whose repo the catalogue no
    longer lists goes to both: a sha names one file, so a wrong console never matches it.

    `from` IS PROVEN THE SAME WAY AS THE VERSION (4.0.0, CONTRACT D2): the repo known-versions.json
    records for the sha; for a bundle row it does not know, the repo of the one catalogue row with
    those bytes - the row its version came from. Nothing else is guessed: "" when neither says.

    A .bin RECORD GOES TO THE PS4 (4.0.0, CONTRACT E5), and only when it is a catalogued .bin payload's
    (bin_rows: its project, and its needle in the asset's name) - under the stem of the name it lands
    as. This is what lets that console run a raw .bin it holds with no note beside it.

    AN .elf WHOSE ENTRY HAS A file_as IS ROWED UNDER THAT NAME'S STEM (_elf_file_as): the asset's own stem
    is the release's, and no console ever holds the file under it. A record whose project no entry lists may say its
    own (_record_stem, 4.0.3): Kstuff-ng-p2k is rowed as kstuff, the slot it runs from.
    """
    items = _catalog_items() if items is None else items
    kv = _known() if kv is None else kv
    cur = _curated()
    names = _repo_names(cur)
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
            fa = _elf_file_as(it)
            if fa:
                helper_stem[(repo, fa[0])] = fa[1]
        for x in (it.get("extras") or []):
            if not isinstance(x, dict) or str(x.get("ext") or "").lower() != ".elf":
                continue
            repo_plats.setdefault(repo, set()).add(_plat_of(it))
            if x.get("stem"):
                helper_stem[(repo, str(x.get("asset") or "").lower())] = \
                    P.proc_stem(str(x["stem"]) + ".elf")
    bins = bin_rows(plat, cur)
    own_stems = set(P.item_stem(it) for it in both if _plat_of(it) == plat and it.get("kind") == "payload"
                    and not it.get("repo"))
    out, seen = [], set()
    for h in sorted(kv):
        rec = kv.get(h) or {}
        low_h = str(h).lower()
        asset = str(rec.get("asset") or "")
        low = asset.lower()
        repo = str(rec.get("from") or "").strip().lower()
        ver = str(rec.get("version") or "")
        if low.endswith(".bin"):
            hit = [(a, fa) for f, a, fa in bins if f.lower() == repo and a.lower() in low]
            if _SHA_RE.match(low_h) and ver and hit and low_h not in seen:
                seen.add(low_h)
                out.append((bin_stem(*hit[0]), low_h, ver, _from_name(rec.get("from"), names)))
            continue
        if not (_SHA_RE.match(low_h) and low.endswith(".elf") and ver) or repo in ours:
            continue
        plats = repo_plats.get(repo)
        if plats and plat not in plats:
            continue
        # A BUILD NOBODY PUBLISHES HAS NO PROJECT to say whose console it is (Leonida Menu, written by hand): it is the
        # console's whose catalogue has a payload of that stem.
        if not repo and P.proc_stem(asset) not in own_stems:
            continue
        if P._names_console(low, other) and not P._names_console(low, plat.lower()):
            continue
        stem = ""
        for (r, needle), st in helper_stem.items():
            if r == repo and needle and needle in low:
                stem = st
                break
        # A BUILD NO CATALOGUE ENTRY PUBLISHES MAY SAY THE ONE NAME IT LANDS UNDER (4.0.3, the record's own `file_as`):
        # Kstuff-ng-p2k, a fork of Kstuff-NG, is a kstuff, run from Payload Manager's one kstuff slot. Rowed under its
        # asset's stem it was no kstuff to the PS5's once-per-boot guard (pl_once_by_bytes reads this stem first: a sha
        # recorded under any other stem is not loaded once), and a copy would have been started beside the kstuff that runs.
        stem = stem or _record_stem(rec) or P.proc_stem(asset)
        if not stem or low_h in seen:
            continue
        seen.add(low_h)
        out.append((stem, low_h, ver, _from_name(rec.get("from"), names)))
    repo_by_sha = {}
    for it in items:
        if it.get("kind") != "payload" or _plat_of(it) != plat:
            continue
        if it.get("sha256") and it.get("repo"):
            repo_by_sha.setdefault(str(it["sha256"]).lower(), set()).add(
                _from_name(it["repo"], names))
    for fname, v, h in (version_rows(plat, items, kv) or []):
        if v and h not in seen:
            seen.add(h)
            rec = kv.get(h) if isinstance(kv.get(h), dict) else {}
            frm = _from_name(rec.get("from"), names)
            if not frm:
                # ONE ANSWER OR NONE, as for the version: two rows with these bytes naming two
                # projects is a question, not a pick.
                repos = repo_by_sha.get(h) or set()
                frm = next(iter(repos)) if len(repos) == 1 else ""
            out.append((P.proc_stem(fname), h, v, frm))
    out.sort()
    return out


def _entry_key(row, pays):
    """The curated.json payload key a source row describes, or "" when it is no catalogue entry.

    A scanned file says which entry it is (curated_key, "" for a file nothing identified); a bundle
    row and an offer carry the key as their id - except an offer of a payload with no marker, which
    _offer_row ids by the slug of its title, so that one is found by its repo, when only one entry
    serving this console names that repo."""
    if "curated_key" in row:
        k = str(row.get("curated_key") or "")
        return k if k in pays else ""
    k = str(row.get("id") or "")
    if k in pays:
        return k
    repo = str(row.get("repo") or "").strip().lower()
    if not repo or not row.get("curated"):
        return ""
    hits = [key for key, c in pays.items()
            if isinstance(c, dict) and str(c.get("repo") or "").strip().lower() == repo
            and P.curated_serves(c, _plat_of(row))]
    return hits[0] if len(hits) == 1 else ""


def family_rows(plat, items=None, cur=None):
    """[(stem, from, marker)] for one console's PAYLOAD_PROJECTS, in (stem, from) order.

    A FAMILY is a stem two or more catalogue PROJECTS give a payload on this console (CONTRACT D2:
    kstuff-lite and Kstuff-NG are both kstuff), counted over the same rows PAYLOAD_POLICY is built
    from, a placed file excepted (it is written to its own path, never run from a slot). Entries of
    one repo sharing a stem are one project and make no family. Every member gets one row - its
    repo, spelled the catalogue's way, and its curated `marker`.

    Raises ValueError when the members cannot be told apart: a member with no repo, no marker or one
    a C literal cannot carry, two members of one project, or one member's marker inside another's
    (both would be found in the second one's bytes).
    """
    cur = _curated() if cur is None else cur
    pays = cur.get("payloads") if isinstance(cur.get("payloads"), dict) else {}
    names = _repo_names(cur)
    by_stem = {}
    for it in _sources(plat, items, cur):
        if it.get("kind") != "payload" or _plat_of(it) != plat:
            continue
        if it.get("place") or it.get("shape") == "file":
            continue
        stem = P.item_stem(it)
        key = _entry_key(it, pays)
        if stem and key:
            by_stem.setdefault(stem, set()).add(key)
    out = []
    for stem in sorted(by_stem):
        keys = sorted(by_stem[stem])
        projects = set(str(pays[k].get("repo") or "").strip().lower() or ("\0" + k) for k in keys)
        if len(projects) < 2:
            continue
        if _c_str(stem) is None:
            raise ValueError("%s: the family stem %r cannot be written as a C string" % (plat, stem))
        rows = []
        for k in keys:
            c = pays[k]
            frm = _from_name(c.get("repo"), names)
            mark = c.get("marker")
            if not frm:
                raise ValueError("%s: %r shares the stem %r with another project but names no repo, "
                                 "so a console cannot tell its copies apart" % (plat, k, stem))
            if not isinstance(mark, str) or not mark.strip() or _c_str(mark) is None:
                raise ValueError("%s: %r shares the stem %r with another project but has no marker "
                                 "a console can look for (%r)" % (plat, k, stem, mark))
            rows.append((stem, frm, mark, k))
        froms = [r[1].lower() for r in rows]
        if len(set(froms)) != len(froms):
            raise ValueError("%s: two entries of one project share the family stem %r (%s) - one "
                             "row per project" % (plat, stem, ", ".join(keys)))
        for a in rows:
            for b in rows:
                if a is not b and a[2] in b[2]:
                    raise ValueError("%s: the marker of %r (%r) is inside the marker of %r (%r), so "
                                     "both are found in %r's bytes" % (plat, a[3], a[2], b[3], b[2],
                                                                       b[3]))
        out += [(s, f, m) for s, f, m, _k in rows]
    out.sort()
    return out


def retired_rows(plat, prows, cur=None):
    """[(stem, from)] for one console's PAYLOAD_RETIRED, in family_rows' order: the members of a family that
    another member took the place of."""
    cur = _curated() if cur is None else cur
    names = _repo_names(cur)
    gone = set(_from_name(c.get("repo"), names) for c in retired_entries(cur).values()
               if P.curated_serves(c, plat))
    return [(st, frm) for st, frm, _m in prows if frm in gone]


def check_embedded_families(plat, prows, krows):
    """The copy this build embeds of a family stem must name ONE project, the same one by its marker
    and by its sha - or a console could not name its own bundled copy. Raises ValueError."""
    fam = {}
    for s, f, m in prows:
        fam.setdefault(s, []).append((f, m))
    if not fam:
        return
    known_from = dict((h, f) for _s, h, _v, f in krows)
    onconsole = os.path.dirname(BUNDLE[plat])
    for fname, rel in (bundle_rows(plat) or []):
        st = P.proc_stem(fname)
        if st not in fam or fname in OWN_PARTS:
            continue
        p = os.path.join(onconsole, rel.replace("/", os.sep))
        if not os.path.isfile(p):
            continue
        with io.open(p, "rb") as fh:
            blob = fh.read()
        hits = [f for f, m in fam[st] if m.encode("ascii") in blob]
        if len(hits) != 1:
            raise ValueError("%s: the embedded %s carries %d of the markers of the %r family (%s) - "
                             "exactly one names its project" % (plat, rel, len(hits), st,
                                                                ", ".join(hits) or "none"))
        kf = known_from.get(hashlib.sha256(blob).hexdigest(), "")
        if kf and kf != hits[0]:
            raise ValueError("%s: the embedded %s is %s by its sha but %s by its marker"
                             % (plat, rel, kf, hits[0]))


def policy_letter(it, helper=False, who=""):
    """The character PAYLOAD_POLICY gives a row's on_update (POLICY_LETTERS, never a first letter).

    Raises ValueError for a word this tool does not know, and for one payloads.on_update_of() reads as
    another: that function's answer is the policy, and a word it has not been taught comes out of it as
    its default - "restart"."""
    word = P.on_update_of(it, helper=helper)
    said = str((it or {}).get("on_update") or "").strip().lower()
    if said and said not in POLICY_LETTERS:
        raise ValueError("%s: on_update %r is no word this app knows (%s)"
                         % (who, said, ", ".join(sorted(POLICY_LETTERS))))
    if word not in POLICY_LETTERS:
        raise ValueError("%s: payloads.on_update_of() answers %r, which has no PAYLOAD_POLICY character"
                         % (who, word))
    if said and word != said and str((it or {}).get("layer") or "") != "jailbreak":
        raise ValueError("%s: on_update is %r, but payloads.on_update_of() reads it as %r" % (who, said, word))
    return POLICY_LETTERS[word]


def policy_rows(plat, items=None):
    """[(stem, proc, jailbreak, helper, game_guard, on_update character)] for one console.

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
                   1 if it.get("game_guard") else 0, policy_letter(it, who="%s/%s" % (plat, stem))))
    for it in src:
        if it.get("kind") != "homebrew" or _plat_of(it) != plat:
            continue
        for stem, proc in P.helper_stems(it):
            put(stem, (stem, proc, 0, 1, 0, policy_letter({}, True, "%s/%s" % (plat, stem))))
    return [rows[k] for k in sorted(rows)]


def port_rows(plat, items=None):
    """[(stem, port, probe)] for the PS5's PAYLOAD_PORTS, in stem order; [] for any other console.

    A ROW ONLY WHERE A PORT CAN SPEAK FOR ONE PAYLOAD AND NOTHING ELSE CAN. The console's ?stems=
    check reads the process list, and a payload that sets no process name of its own is listed as
    "payload.elf" - this app's own name on the PS5 too - so OmniPad read "Not running" while it ran
    and Run loaded a second copy (the G4 trace, omnipad-running-never-seen). A payload row of that
    console's catalogue qualifies when it gives a port and names no `proc`, and is not:
      * a bundled payload: the bundle carries its own port and the console already checks it;
      * ours, a placed file or a helper row;
      * of the jailbreak layer, unless it is probe:"udp": a homebrew enabler's TCP port is a loader that
        another enabler may open, so an answer there names neither. A UDP port is not connected to - the
        console looks whether it is taken - and it is all there is of ps5debug-NG, whose server lives
        inside SceShellCore;
      * on a port in NEVER_PORTS, or on a port another payload row of this console names too.
    Two rows that give one stem two ports, or one port two ways of asking, are an error in the
    catalogue, and so is a `probe` word nobody here knows: ValueError. A row whose probe is "http" says
    so, or it is not written at all - its port is never asked with a bare connect.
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
        probe = str(it.get("probe") or "").strip().lower()
        if probe not in PROBES:
            raise ValueError("%s: %r asks its port with the probe %r, which is none of %s"
                             % (plat, stem, probe, ", ".join(repr(x) for x in PROBES)))
        if not stem or port <= 0:
            continue
        owners.setdefault(port, set()).add(stem)
        if (it.get("ours") or it.get("helper_for") or str(it.get("proc") or "").strip()
                or (str(it.get("layer") or "") == "jailbreak" and probe != "udp")
                or stem in bundled or port in NEVER_PORTS or port > 65535):
            continue
        if stem in want and want[stem] != (port, probe):
            raise ValueError("%s: two catalogue rows give the stem %r two ports (%d %r and %d %r)"
                             % ((plat, stem) + want[stem] + (port, probe)))
        want[stem] = (port, probe)
    return sorted((s, p, pr) for s, (p, pr) in want.items() if len(owners.get(p, ())) == 1)


# --------------------------------------------------------------------------------------------- #
# the tables curated.json alone makes (4.0.0)                                                    #
# --------------------------------------------------------------------------------------------- #
def _payload_entries(plat, cur):
    """[(key, entry)] of the payloads one console can be given, in key order."""
    pays = cur.get("payloads") if isinstance(cur.get("payloads"), dict) else {}
    return [(k, c) for k, c in sorted(pays.items()) if isinstance(c, dict) and P.curated_serves(c, plat)]


def entry_stems(plat, cur=None):
    """{payload entry key: the stem this console knows it by}. A bundled one by the file name the console
    writes it as, any other by its asset's name (or the one name it lands under) - the stems
    PAYLOAD_POLICY is keyed by. A placed file has none: it is never run from a slot."""
    cur = _curated() if cur is None else cur
    pays = cur.get("payloads") if isinstance(cur.get("payloads"), dict) else {}
    out = {}
    for r in _curated_rows(plat, cur):
        if r.get("kind") != "payload" or r.get("place") or r.get("shape") == "file":
            continue
        key, stem = _entry_key(r, pays), P.item_stem(r)
        if key and stem:
            out.setdefault(key, stem)
    for key, c in _payload_entries(plat, cur):
        if key not in out and not c.get("place"):
            name = str(c.get("file_as") or "") or str(c.get("asset") or key) + ".elf"
            out[key] = P.proc_stem(os.path.splitext(name)[0] + ".elf")
    return out


def conflict_rows(plat, cur=None):
    """[(stem, other)] for the PS5's PAYLOAD_CONFLICTS, one row per pair, in stem order; [] elsewhere.

    From the top-level `conflicts` of an entry: two payloads that are never run together, refused on
    every lane. Never from `game.conflicts` - see the top of this file. An id that is no entry is an
    error; one this console is never given (the other console's payload, an app) makes no row."""
    if plat != "PS5":
        return []
    cur = _curated() if cur is None else cur
    stems = entry_stems(plat, cur)
    ids = set()
    for sec in ("payloads", "homebrews"):
        ids |= set(cur.get(sec) or {})
    pairs = {}
    for key, c in _payload_entries(plat, cur):
        named = c.get("conflicts")
        if named is None:
            continue
        if not isinstance(named, list) or not all(isinstance(o, str) for o in named):
            raise ValueError("%s: the conflicts of %r are not a list of entry ids: %r" % (plat, key, named))
        for o in named:
            if o not in ids:
                raise ValueError("%s: %r conflicts with %r, which is no entry of the catalogue"
                                 % (plat, key, o))
            if key not in stems or o not in stems:
                continue
            a, b = stems[key], stems[o]
            if a == b:
                raise ValueError("%s: %r conflicts with %r, but both are the stem %r - a console would "
                                 "refuse to start either" % (plat, key, o, a))
            pairs.setdefault(frozenset((a, b)), (a, b))
    return sorted(pairs.values())


def installer_rows(plat, cur=None):
    """[stem] for the PS5's PAYLOAD_INSTALLERS: the payloads whose entry names the app it `installs`."""
    if plat != "PS5":
        return []
    cur = _curated() if cur is None else cur
    stems = entry_stems(plat, cur)
    return sorted(set(stems[k] for k, c in _payload_entries(plat, cur) if c.get("installs") and k in stems))


def version_file_rows(plat, cur=None):
    """[(stem, path)] for the PS5's PAYLOAD_VERSION_FILES. A path the console would not open (not
    absolute, "..", no plain text) is an error here, not a row it passes over in silence."""
    if plat != "PS5":
        return []
    cur = _curated() if cur is None else cur
    stems = entry_stems(plat, cur)
    out = []
    for key, c in _payload_entries(plat, cur):
        path = c.get("version_file")
        if path is None or key not in stems:
            continue
        if not isinstance(path, str) or not path.startswith("/") or ".." in path or _c_str(path) is None:
            raise ValueError("%s: the version_file of %r is no console path: %r" % (plat, key, path))
        out.append((stems[key], path))
    return sorted(out)


def protect_rows(plat, cur=None):
    """["/path" or "NAME:/path"] for the PS5's PAYLOAD_PACK_PROTECT (gen_payload_catalog's own list)."""
    return G.protected_folders(_curated() if cur is None else cur) if plat == "PS5" else []


def bin_rows(plat, cur=None):
    """[(from, asset, file_as)] for the PS4's PAYLOAD_BINS, in the catalogue's key order; [] elsewhere.

    One row per payload entry whose file is a .bin: never a placed file or an app's extra (OneFamily's
    onefamily.bin is never started by this app), never a local_only one (no project publishes it).
    The console takes a name for a row when it holds the row's needle, so a needle found in another row's
    name or needle would hand one payload's file to the other: ValueError, as for a row without a project
    or a needle, or a file_as that is not one plain .bin name."""
    if plat != "PS4":
        return []
    cur = _curated() if cur is None else cur
    names = _repo_names(cur)
    out = []
    for key, c in _payload_entries(plat, cur):
        if str(c.get("ext") or "").lower() != ".bin" or c.get("place") or c.get("local_only"):
            continue
        frm, needle = _from_name(c.get("repo"), names), str(c.get("asset") or "").strip()
        fa = str(c.get("file_as") or "").strip()
        if not frm or not needle or _c_str(needle) is None:
            raise ValueError("%s: the .bin payload %r names no project or no asset a console can look for "
                             "(%r, %r)" % (plat, key, c.get("repo"), c.get("asset")))
        if fa and (not fa.lower().endswith(".bin") or fa.startswith(".") or _c_str(fa) is None
                   or any(ch in fa for ch in "/\\:")):
            raise ValueError("%s: the file_as of %r is not one plain .bin name: %r" % (plat, key, fa))
        out.append((frm, needle, fa))
    for i, a in enumerate(out):
        for j, b in enumerate(out):
            if i != j and (a[1].lower() in b[1].lower() or a[1].lower() in b[2].lower()):
                raise ValueError("%s: the asset needle %r of one .bin payload is in the name of another (%r), "
                                 "so a console would take one for the other" % (plat, a[1], b[2] or b[1]))
    return out


def bin_stem(needle, file_as):
    """The stem of a .bin payload: of the one name it lands under, else of its asset needle."""
    return P.proc_stem((os.path.splitext(file_as)[0] if file_as else needle) + ".elf")


def _band(lo, hi):
    """A band's two ends as numbers, an open end read as the end of every firmware."""
    return (lo or 0), (hi or 9999)


def _entry_for(plat, stem, frm, cur):
    """The curated payload entry a known build of `stem` published by `frm` is a build of - None when none says."""
    pays = cur.get("payloads") if isinstance(cur.get("payloads"), dict) else {}
    frm = str(frm or "").strip().lower()
    stems = entry_stems(plat, cur)
    keys = [k for k, c in _payload_entries(plat, cur) if not frm or str(c.get("repo") or "").strip().lower() == frm]
    hit = [k for k in keys if stems.get(k) == stem]
    if len(hit) == 1:
        return pays[hit[0]]
    if frm and len(keys) == 1:
        return pays[keys[0]]
    return None


def build_range(plat, stem, sha256, version, frm, cur, kv):
    """The firmware range one known build is made for on `plat` (payloads.fw_range_for), None when nothing says."""
    rec = kv.get(sha256) if isinstance(kv.get(sha256), dict) else {}
    ent = _entry_for(plat, stem, frm, cur)
    try:
        r = P.fw_range_for(ent or {}, plat, version=version, sha=sha256, asset=rec.get("asset"), kv=kv)
    except Exception:
        r = None
    return r if (r and P.fw_range_ok(r) and _c_str(r)) else None


def known_fw_rows(plat, krows, cur=None, kv=None):
    """[(sha256, range)] for PAYLOAD_KNOWN_FW (4.0.2): every PAYLOAD_KNOWN build whose range is known, in sha order."""
    cur = _curated() if cur is None else cur
    kv = _known() if kv is None else kv
    out = []
    for st, h, v, frm in krows:
        r = build_range(plat, st, h, v, frm, cur, kv)
        if r:
            out.append((h, r))
    return sorted(set(out))


def check_bands(plat, vrows, krows, cur=None, kv=None):
    """Raises ValueError for a bundle whose firmware bands a console could not follow (4.0.2; the top of this file)."""
    cur = _curated() if cur is None else cur
    kv = _known() if kv is None else kv
    rows = bundle_bands(plat) or []
    for fname, rel, lo, hi in rows:
        for x in (lo, hi):
            if x and not 100 <= x <= 9999:
                raise ValueError("%s: the row of %s (%s) names a firmware no console has: %d" % (plat, fname, rel, x))
        if lo and hi and lo > hi:
            raise ValueError("%s: the row of %s (%s) is for firmware %d to %d - it ends before it begins"
                             % (plat, fname, rel, lo, hi))
    by_name = {}
    for fname, rel, lo, hi in rows:
        by_name.setdefault(fname, []).append((rel, lo, hi))
    for fname, rs in sorted(by_name.items()):
        if len(rs) < 2:
            continue
        for rel, lo, hi in rs:
            if not lo and not hi:
                raise ValueError("%s: %s has %d rows and the one of %s names no firmware - it would be written beside "
                                 "the other on every console" % (plat, fname, len(rs), rel))
        for i, a in enumerate(rs):
            for b in rs[i + 1:]:
                (a0, a1), (b0, b1) = _band(a[1], a[2]), _band(b[1], b[2])
                if a0 <= b1 and b0 <= a1:
                    raise ValueError("%s: the rows of %s (%s and %s) are both for some firmware - a console would "
                                     "write one over the other" % (plat, fname, a[0], b[0]))
    if plat != "PS5":
        return
    vers = dict(((f, lo, hi), (v, h)) for f, v, h, lo, hi in vrows)
    known = dict((h, (st, v, frm)) for st, h, v, frm in krows)
    for fname, rel, lo, hi in rows:
        if fname in OWN_PARTS or not rel.startswith("payloads/"):
            continue
        top = hi or 9999
        if top <= FW_401_TOP:
            continue
        v, h = vers.get((fname, lo, hi), ("", ""))
        st, kver, frm = known.get(h, (P.proc_stem(fname), v, ""))
        rng = build_range(plat, st, h, v or kver, frm, cur, kv) if h else None
        if not rng:
            raise ValueError("%s: the row of %s (%s) is for firmware above 13.60, and nothing says which firmware its "
                             "build is made for - give it a band of 13.60 and below, or record the build's range"
                             % (plat, fname, rel))
        miss = [f for f in range(max(lo, FW_401_TOP + 1), top + 1) if P.fw_in(rng, f) is not True]
        if miss:
            raise ValueError("%s: the row of %s (%s) reaches firmware %s, and its build is made for %s"
                             % (plat, fname, rel, P.fw_str(miss[0]) or miss[0], rng))


def versions_header(plat):
    """The text of payload_versions.h for one console, or None when its bundle cannot be read.

    Raises ValueError when the catalogue contradicts itself (policy_rows, port_rows), when two projects
    that share a stem cannot be told apart (family_rows, check_embedded_families), when the bundle holds
    what is never embedded (check_bundle), or when an entry says what no table can carry."""
    items = _catalog_items()
    cur = _curated()
    vrows = version_rows_fw(plat, items)
    if vrows is None:
        return None
    krows = known_rows(plat, items)
    prows = family_rows(plat, items)
    check_embedded_families(plat, prows, krows)
    check_bundle(plat, cur)
    check_bands(plat, vrows, krows, cur)
    lines = [HEAD,
             "/* PAYLOAD_VERSIONS: the release and sha256 of each third-party payload this build "
             "embeds, by its on-console file name - and (4.0.2) the firmware its row is for, fw_lo to fw_hi "
             "(major*100+minor, 0 = no end, neither = every firmware): one row per bundle row. */",
             VERSIONS_DECL]
    body = []
    for f, v, h, lo, hi in vrows:
        cf, cv = _c_str(f), _c_str(v)
        if not cf or cv is None:
            continue
        body.append('  { "%s", "%s", "%s", %d, %d },' % (cf, cv, h, lo, hi))
    lines += body or ['  { "", "", "", 0, 0 },']
    lines += ["};", _count("PAYLOAD_VERSIONS"), "#define PAYLOAD_VERSIONS_FW 1",
              "/* PAYLOAD_KNOWN: a version for a sha256 this app has proven (known-versions.json, "
              "the bundle), and the project that published those bytes (owner/repo, \"\" when "
              "unknown). Match by sha only. */",
              KNOWN_DECL]
    body = []
    for st, h, v, frm in krows:
        cs, cv = _c_str(st), _c_str(v)
        if not cs or not cv:
            continue
        body.append('  { "%s", "%s", "%s", "%s" },' % (cs, h, cv, _c_str(frm) or ""))
    lines += body or ['  { "", "", "", "" },']
    lines += ["};", _count("PAYLOAD_KNOWN")]
    lines += _table("PAYLOAD_KNOWN_FW", KNOWN_FW_DECL, known_fw_rows(plat, krows, cur), 2,
                    "(4.0.2) the firmware range each known build is made for, as the PC and the page read it "
                    "(payloads.fw_range_for); a sha with no row is a build nobody has said that of.")
    lines += ["/* PAYLOAD_PROJECTS: the projects that share one stem on this console (a family "
              "stem), each with its owner/repo and the marker its bytes carry. A copy of a family "
              "stem is named by its sha's PAYLOAD_KNOWN from, else by the one marker found in it "
              "(CONTRACT D2). No row: not a family. */",
              PROJECTS_DECL]
    body = []
    for st, frm, mk in prows:
        body.append('  { "%s", "%s", "%s" },' % (_c_str(st), _c_str(frm), _c_str(mk)))
    lines += body or ['  { "", "", "" },']
    lines += ["};", _count("PAYLOAD_PROJECTS")]
    lines += _table("PAYLOAD_RETIRED", RETIRED_DECL, retired_rows(plat, prows, cur), 2,
                    "the projects of a family stem another one of it took the place of: their bytes are "
                    "still named, and the successor goes over them without a question.")
    lines += ["/* PAYLOAD_POLICY: what a restart= may do to each stem (CONTRACT C3); on_update "
              "'r' restart, 's' stage, 'm' manual, 'o' run-once, 'u' self-update. No row: never "
              "restarted. */",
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
        lines += ["/* PAYLOAD_PORTS: the port a payload that names no process of its own holds - its "
                  "only evidence of running (CONTRACT 0.5.3) - and how it is asked: \"\" a bounded TCP "
                  "connect, \"http\" one GET, never a bare connect, \"udp\" a bind that fails while it is "
                  "taken, with nothing sent. PS5 only. */",
                  PORTS_DECL]
        body = []
        for st, port, probe in port_rows(plat, items):
            cs = _c_str(st)
            if not cs:
                continue
            body.append('  { "%s", %d, "%s" },' % (cs, port, probe))
        lines += body or ['  { "", 0, "" },']
        lines += ["};", _count("PAYLOAD_PORTS"),
                  "#define PAYLOAD_PORTS_PROBE 1"]
        lines += _table("PAYLOAD_CONFLICTS", CONFLICTS_DECL, conflict_rows(plat, cur), 2,
                        "two payloads that never run together (the catalogue's conflicts): a Run of one "
                        "while the other runs is refused. One row per pair, read both ways. PS5 only.")
        lines += _table("PAYLOAD_INSTALLERS", INSTALLERS_DECL,
                        [(st,) for st in installer_rows(plat, cur)], 1,
                        "the payloads that install an app (the catalogue's installs): placed up to 160 "
                        "MiB. PS5 only.")
        lines += _table("PAYLOAD_VERSION_FILES", VFILES_DECL, version_file_rows(plat, cur), 2,
                        "the console file whose first line is the installed version of a payload's app "
                        "(the catalogue's version_file). PS5 only.")
        lines += ["/* PAYLOAD_PACK_PROTECT: the folders no data pack may be or hold - every entry's data "
                  "and app folders, as \"/path\" or \"NAME:/path\" (zp_pack_place's protect). PS5 "
                  "only. */",
                  PROTECT_DECL]
        lines += ['  "%s",' % _c_str(x) for x in protect_rows(plat, cur)] or ['  "",']
        lines += ["};", _count("PAYLOAD_PACK_PROTECT")]
    if plat == "PS4":
        lines += _table("PAYLOAD_BINS", BINS_DECL, bin_rows(plat, cur), 3,
                        "the catalogue's .bin payloads: the project (owner/repo), the needle its releases "
                        "name the file with, and the one name it lands under (\"\" as published). PS4 "
                        "only.")
    return "\n".join(lines) + "\n"


def _table(name, decl, rows, width, what):
    """One table of strings as header lines: its comment, its declaration, its rows (or the one row whose
    every string is "") and its count. Raises ValueError for a row a C literal cannot carry."""
    out = ["/* %s: %s */" % (name, what), decl]
    for r in rows:
        cells = [_c_str(x) for x in r]
        if len(cells) != width or not cells[0] or any(x is None for x in cells):
            raise ValueError("%s: a row no C table can carry: %r" % (name, r))
        out.append("  { %s }," % ", ".join('"%s"' % x for x in cells))
    if not rows:
        out.append("  { %s }," % ", ".join(['""'] * width))
    return out + ["};", _count(name)]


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
    A repo of a catalogued .bin payload has "bins" too (4.0.0, bin_rows): the needle its releases name
    that file with, because the rest of the name changes with every release. An .elf payload with a
    `file_as` is found by its needle for the same reason (_elf_file_as).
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
            fa = _elf_file_as(it)
            if fa:
                out.setdefault(repo, {"stems": set(), "needles": set()})["needles"].add(fa[0])
        for x in (it.get("extras") or []):
            if (isinstance(x, dict) and str(x.get("ext") or "").lower() == ".elf"
                    and x.get("asset") and not x.get("place")):
                out.setdefault(repo, {"stems": set(), "needles": set()})["needles"].add(
                    str(x["asset"]).lower())
    for frm, needle, _fa in bin_rows("PS4", cur):
        out.setdefault(frm, {"stems": set(), "needles": set()}).setdefault("bins", set()).add(needle.lower())
    return out


def learn_from_releases(repo, rels, want, kv):
    """Add what one repo's release list proves to `kv`; returns [(sha, record)] added. An .elf by its
    stem or a helper's needle, a .bin by a .bin payload's needle - nothing else a release attaches.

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
            if low.endswith(".bin"):
                if not any(n in low for n in want.get("bins") or ()):
                    continue
            elif not low.endswith(".elf"):
                continue
            elif not (P.proc_stem(name) in want["stems"]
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
    every matching payload's digest in known-versions.json. Returns (added, failed repos)."""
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


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=None,
                    help="the payloads folder to read (default: PMS_PAYLOAD_SRC, else this PC's "
                         "Mutant Shop folder, else its 3.99.5 Mutant Payloads & HomeBrews folder)")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--pins", action="append", default=[],
                    help="(4.0.4) another folder to put a pinned build back from - a download of a build the payloads "
                         "folder does not hold; only ever read, never written")
    ap.add_argument("--learn", action="store_true",
                    help="NETWORK: read each catalogue repo's releases and record their payloads' digests")
    ap.add_argument("--dry-run", action="store_true", help="with --learn: print, write nothing")
    a = ap.parse_args(argv)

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

    folder, why = source_folder(a.src)
    print("sync_payload_bins: reading %s (%s)" % (folder, why))
    stale, copied, items, skipped = [], [], [], []
    if not os.path.isdir(folder):
        n = held_count()
        if n:
            # NO SILENT PASS (CONTRACT C7). The catalogue says these files came from a folder, and
            # that folder is not on this PC: the repo's copies cannot be checked against anything,
            # so nothing is copied, written or called current.
            print("sync_payload_bins: FAIL - the payloads folder is not on this PC: %s" % folder)
            print("  %s lists %d file(s) from it (have:true) - the folder it was generated from is "
                  "not on this PC; nothing was copied or written" % (os.path.relpath(CATALOG, ROOT), n))
            print("  " + WHAT_TO_DO)
            return 1
        # A CATALOGUE THAT LISTS NOTHING FROM A FOLDER is the one case with no folder to compare
        # against: the repo carries the bytes, and the versions header is derived from the repo
        # alone, so it is still written and checked below.
        print("sync_payload_bins: no payloads folder on this PC (%s) and the catalogue lists nothing "
              "from one - no payloads to copy" % folder)
    else:
        items, skipped = wanted(folder)
        if not items:
            print("sync_payload_bins: FAIL - no payload ELFs under %s" % os.path.join(folder, "Payloads"))
            print("  " + WHAT_TO_DO)
            return 1
        for plat, name, src in items:
            if pinned(plat, "payloads/" + name):
                continue                    # (4.0.2) a carried build: its pin decides, never the folder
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
        local = local_only_entries()
        for s in skipped:
            own = os.path.splitext(s.split("/", 1)[1])[0] in local
            print("   not embedded, not copied: %s (%s)"
                  % (s, "local_only: nothing publishes it, so this app never carries it" if own
                     else "no row in its payload bundle header"))

    # (4.0.2) the carried builds are their pins - put back from the folder where it holds one, else said
    pinstale = sync_pinned(a.check, folder if os.path.isdir(folder) else None, a.pins)
    # After the copy, so the packed copies and the header describe the bytes the build will actually embed.
    try:
        pstale = sync_packed(a.check)
    except ValueError as e:
        print("sync_payload_bins: FAIL - %s" % e)
        return 1
    hstale = sync_headers(a.check)

    if a.check:
        if stale or hstale or pstale or pinstale:
            if stale:
                print("sync_payload_bins: FAIL - the repo's copies are not the folder's:")
                for s in stale:
                    print("   %s" % s)
            if pinstale:
                print("sync_payload_bins: FAIL - a build this release carries is not the one it pins:")
                for r, why in pinstale:
                    print("   %s (%s)" % (r, why))
            if pstale:
                print("sync_payload_bins: FAIL - a packed copy does not unpack to the file beside it:")
                for s in pstale:
                    print("   %s" % s)
            if hstale:
                print("sync_payload_bins: FAIL - the generated payload tables (versions, known "
                      "shas and their projects, families, restart policy, ports, conflicts, installers, "
                      "version files, pack folders, .bin payloads) are out of date:")
                for s in hstale:
                    print("   %s" % s)
            print("  refresh them: python tools/sync_payload_bins.py")
            return 1
        print("sync_payload_bins: current (%d payload(s), payload_versions.h in step)" % len(items))
        return 0

    if hstale or pinstale:
        for s in hstale:
            print("sync_payload_bins: FAIL - %s" % s)
        for r, why in pinstale:
            print("sync_payload_bins: FAIL - %s is not its pinned build (%s): put the file whose sha256 PINNED names "
                  "there - from its project's release - or change its pin" % (r, why))
        return 1
    for c in copied:
        print("   copied %s" % c)
    print("sync_payload_bins: %d payload(s), %d refreshed" % (len(items), len(copied)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
