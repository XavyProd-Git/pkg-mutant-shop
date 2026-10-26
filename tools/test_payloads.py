# -*- coding: utf-8 -*-
"""The Payloads & Homebrews catalogue and its rules, on a PC, with no console needed.

Every check here was written because getting it wrong has a specific, nameable consequence - and
each one was perturbed and watched to fail before it was believed.
"""
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# NEVER THE OWNER'S CONFIG. server.py reads PMS_CONFIG once, when it is first imported, and the
# update-lane checks below hand its handler a cfg they built themselves - the shape that once
# replaced the owner's companion/config.json through device_identity(). main() proves it did not move.
_CFG_DIR = tempfile.mkdtemp(prefix="pms-payloads-cfg-")
os.environ["PMS_CONFIG"] = os.path.join(_CFG_DIR, "config.json")
REAL_CFG = os.path.join(ROOT, "companion", "config.json")
sys.path.insert(0, os.path.join(ROOT, "companion"))
import payloads as P                                             # noqa: E402

CAT = os.path.join(ROOT, "web", "assets", "payloads-catalog.json")
CURATED = os.path.join(ROOT, "assets", "payloads", "curated.json")

fails = []
n = 0


def _cfg_stamp(path):
    """(sha256, mtime) of a file, None when it is not there."""
    try:
        with io.open(path, "rb") as f:
            return (hashlib.sha256(f.read()).hexdigest(), os.stat(path).st_mtime_ns)
    except OSError:
        return None


_REAL_BEFORE = _cfg_stamp(REAL_CFG)


def ok(cond, what, detail=""):
    global n
    n += 1
    if not cond:
        fails.append("%s%s" % (what, (" - " + detail) if detail else ""))


def main():
    import io as _io2
    cat = json.load(io.open(CAT, encoding="utf-8"))
    items = cat["items"]
    ok(len(items) >= 10, "the catalogue has entries", "%d" % len(items))

    # ---- identity ------------------------------------------------------------------------------
    for it in items:
        ok(it.get("id"), "every item has an id", str(it)[:80])
        ok(it.get("platform") in ("PS4", "PS5"), "every item names a platform", it.get("id"))
        ok(it.get("kind") in ("payload", "homebrew"), "every item names a kind", it.get("id"))
        # "file" (3.99): something written to one fixed console path under an exact name, neither
        # run nor installed nor opened - see `place` in curated.json's _README.
        ok(it.get("shape") in ("elf", "pkg", "folder", "zip", "file"), "every item names a shape",
           it.get("id"))
        if it.get("shape") == "file":
            ok(bool(it.get("place")), "a placed file says where it is placed", it.get("id"))
        if it.get("shape") == "zip":
            ok(it.get("kind") == "homebrew", "only a homebrew is ever an archive", it.get("id"))

    # ---- THE PLATFORM COMES FROM THE FOLDER, NOT FROM A FILENAME -------------------------------
    # A PS5 package handed to a PS4 comes back refused once per press, with the PS4 blamed for it.
    ps4 = [i["id"] for i in items if i["platform"] == "PS4"]
    ps5 = [i["id"] for i in items if i["platform"] == "PS5"]
    # THE FOLDER IS THE RULE, AND THE OWNER MOVES THINGS. FPKGi was PS5-only until the owner split
    # their "PKGI PS4-PS5" folder into one per console, at which point it correctly became
    # available on both - so pinning THAT item as single-platform was pinning a decision that is
    # theirs to change. These two are single-platform by what they are: PS4-Xplorer is a PS4
    # package and the Internet Browser is a PS5 one.
    ok("LAPY20009" in ps4, "the PS4-only homebrew is on the PS4 side")
    ok("LAPY20009" not in ps5, "...and is not offered to the PS5")
    ok("MOUU12023" in ps5, "the PS5-only homebrew is on the PS5 side")
    ok("MOUU12023" not in ps4, "...and is not offered to the PS4")

    # ---- THE SAME TITLE ON BOTH CONSOLES IS TWO ITEMS, NOT A DUPLICATE -------------------------
    item = [i for i in items if i["id"] == "ITEM00001"]
    ok(len(item) == 2, "Itemzflow appears once per console", "%d" % len(item))
    ok({i["platform"] for i in item} == {"PS4", "PS5"}, "...one PS4, one PS5")

    # ---- OUR OWN ARTIFACTS ARE MARKED AND NEVER EMBEDDED ---------------------------------------
    ours = [i for i in items if i.get("ours")]
    ok(len(ours) == 2, "both copies of our own ELF are flagged `ours`", "%d" % len(ours))
    for i in ours:
        ok(i["kind"] == "payload", "...and they are payloads")

    # ---- A JAILBREAK-LAYER PAYLOAD NEVER AUTO-STARTS -------------------------------------------
    # payload_bundle.h states the rule: that is the owner's call, never a side effect of ours.
    for i in items:
        if i.get("layer") == "jailbreak":
            ok(not i.get("autostart"), "a jailbreak-layer payload does not auto-start", i["id"])
    jb = {i["id"] for i in items if i.get("layer") == "jailbreak"}
    ok({"kstuff", "onionhen", "webkit-autoloader-installer"} <= jb,
       "the three jailbreak-layer payloads are marked", ", ".join(sorted(jb)))

    # ---- A PORT OF 0 MEANS "NOTHING TO OBSERVE", NEVER "AUTO-START IT" --------------------------
    # The 9021-vs-10101 mix-up made the "is it up?" test permanently true for months.
    for i in items:
        if i.get("autostart"):
            ok(int(i.get("port") or 0) > 0,
               "anything that auto-starts has a port to test first", i["id"])

    # ---- THE FOLDER-SHAPED APP IS NOT A PACKAGE ------------------------------------------------
    ra = [i for i in items if i["id"] == "PPSA99169"]
    ok(len(ra) == 1 and ra[0]["shape"] == "folder",
       "RetroArch is carried as a folder, not a package")
    ok(ra and ra[0].get("title_id") == "PPSA99169", "...and keeps its real title id")

    # ---- THE UNREADABLE PACKAGE IS CARRIED, FLAGGED, AND STILL NAMED ---------------------------
    # The owner's call: list it and let the console decide. Its name comes from the param.json
    # inside its \x7fFIH container, not from the filename.
    br = [i for i in items if i["id"] == "MOUU12023"]
    ok(len(br) == 1, "the browser package is in the catalogue")
    if br:
        ok(br[0].get("unreadable") is True, "...flagged as a format we do not parse")
        ok(br[0].get("title") == "Internet Browser", "...but still correctly named",
           br[0].get("title"))

    # ---- SERVE KEYS ARE NOT LIBRARY KEYS -------------------------------------------------------
    # Registering one of these as a game would put five homebrews on the owner's shelf, and
    # normalise_pkg_names() would rename their files on disk.
    for i in items:
        if i["kind"] == "homebrew":
            k = P.serve_key(i)
            ok(k.startswith("PMS-HOMEBREW/"), "a homebrew serve key is namespaced", k)

    # ---- STEM MATCHING, THE THING THAT MADE TWO LIVE PAYLOADS LOOK STOPPED ----------------------
    # Payload Manager reports the name a payload was BUILT as, not the filename we ship.
    ok(P.proc_stem("ftpsrv-ps5.elf") == P.proc_stem("ftpsrv.elf"),
       "ftpsrv-ps5.elf matches the running ftpsrv.elf")
    ok(P.proc_stem("pldmgr_v0.5.2.elf") == P.proc_stem("pldmgr.elf"),
       "pldmgr_v0.5.2.elf matches the running pldmgr.elf")
    ok(P.proc_stem("nanodns-ps4.elf") == "nanodns", "the PS4 build matches too")
    ok(P.proc_stem("shadowmountplus.elf") == "shadowmountplus", "an exact name is left alone")
    ok(P.proc_stem("kstuff.elf") != P.proc_stem("ftpsrv.elf"),
       "two different payloads do not collide")

    # ---- A NEWER VERSION IS ONLY EVER A COMPARISON WE COULD ACTUALLY MAKE -----------------------
    ok(P.newer_than("1.7", "1.6") is True, "1.7 is newer than 1.6")
    ok(P.newer_than("1.6", "1.7") is False, "1.6 is not newer than 1.7")
    ok(P.newer_than("", "1.6") is False, "an unknown upstream is never 'newer'")
    ok(P.newer_than("v2.0", "") is False, "an unknown local version is never 'older'")

    # ---- ONE VERSION RULE (3.99.4) - the same answers as the page and both consoles -------------
    # Every (held, published) pair read off the two consoles and this PC during the 3.99.4 pass,
    # with the answer the rule must give for "published against held": 1 newer, 0 the same, -1
    # older, None cannot tell. The page's phbNewer/phbVerSame and the consoles' ver_cmp are held
    # to the same table. Four of these changed with the rule, all on purpose: OnionHEN's
    # v0.9.0-beta2 -> v0.9.0 is an update (the -beta2 was read as a fourth number and outranked the
    # final, hiding it), "alpha" is "alpha", a -dev build is older than its release, and a -beta is
    # older than its final.
    _VPAIRS = [
        ("04.16", "v04.17", 1), ("v3.0", "v4.0", 1), ("v0.6.0", "v1.0.0", 1),
        ("v1.3.2", "v1.4.0", 1), ("1.7beta6-fix2", "1.7beta7", 1),
        ("1.7-beta5fix1", "1.7beta7", 1), ("v0.9.0-beta2", "v0.9.0", 1),
        ("01.08", "1.08", 0), ("1.14", "1.14", 0), ("v1.11", "v1.11", 0), ("0.4", "0.4", 0),
        ("v0.6.3", "v0.6.3", 0), ("3.99.3", "v3.99.3", 0), ("v1.005.000", "v1.005.000", 0),
        ("v1.003.000", "v1.005.000", 1), ("02.08", "2.07", -1), ("v0.6.1", "v0.6.1", 0),
        ("v0.5.1", "v0.6.1", 1), ("v5.0.0", "v5.0.1", 1), ("vk-285-171", "vk-285-177", 1),
        ("vk-285-177", "vk-285-177", 0), ("rarch-v1.22.2-15", "rarch-v1.22.2-15", 0),
        ("v2.0.0-beta-2", "v4.0.0-beta-4", 1), ("v4.0.0-beta-4", "v4.0.0-beta-4", 0),
        ("v0.39", "v0.39", 0), ("00.39", "v0.39", 0), ("Alpha-2.1", "Alpha-2.1", 0),
        ("v1.0.2-254c85f", "v1.0.3-185cdf8", 1), ("v1.0.3-185cdf8", "v1.0.3-185cdf8", 0),
        ("v0.9.8", "v1.4.0", 1), ("alpha", "alpha", 0), ("01.00", "01.00", 0),
        ("01.39", "v01.41", 1), ("01.002.064", "v1.3.0", 1),
        ("1.16-ng-stable", "1.16-ng-stable", 0), ("v1.0.0-dev-fb17d16", "v1.0.0-fb17d16", 1),
        ("v0.4.16-beta", "v0.4.17-beta", 1), ("v0.4.17-beta", "v0.4.17", 1),
        ("1.7beta5", "1.7-beta5fix1", 1),
    ]
    ok(len(_VPAIRS) == 39, "all 39 live pairs are in the table", "%d" % len(_VPAIRS))
    for _held, _tag, _want in _VPAIRS:
        _got = P.version_cmp(_tag, _held)
        ok(_got == _want, "%s against %s is %r" % (_tag, _held, _want), "got %r" % (_got,))
        # ...and the sort key orders them the same way, wherever both have digits.
        _kt, _kh = P.version_tuple(_tag), P.version_tuple(_held)
        if _kt and _kh:
            ok(((_kt > _kh) - (_kt < _kh)) == _got,
               "the sort key agrees about %s and %s" % (_tag, _held), "%r %r" % (_kt, _kh))
    for _a, _b, _want, _why in (
            ("1.7beta6-fix2", "1.7beta7", -1, "a fix of beta 6 is older than beta 7"),
            ("1.7-beta5fix1", "1.7beta6", -1, "a fix of beta 5 is older than beta 6"),
            ("v0.9.0-beta2", "v0.9.0", -1, "a pre-release is older than its own final"),
            ("alpha", "alpha", 0, "two identical tags with no digits are the same release"),
            ("alpha", "beta", None, "two DIFFERENT tags with no digits cannot be told apart"),
            ("02.08", "2.07", 1, "numbers, not strings: 02.08 is newer than 2.07"),
            ("Alpha-2.1", "Alpha-2.1", 0, "a word at the START of a tag is not a pre-release"),
            ("v1.0.0-dev-fb17d16", "v1.0.0-fb17d16", -1,
             "a -dev build is older than the release, and the commit hash is not a version")):
        ok(P.version_cmp(_a, _b) == _want, _why, "%s vs %s: %r" % (_a, _b, P.version_cmp(_a, _b)))
    ok(P.same_version("v0.4.17-beta", "0.4.17-beta") and not P.same_version("alpha", "beta"),
       "same_version is the 0 of that rule and nothing looser")
    ok(P.newer_than("v0.9.0", "v0.9.0-beta2") and not P.newer_than("beta", "alpha"),
       "newer_than is the 1 of it - and never a guess")
    # THE TABLE BITES. Every digit run read as a version number - the rule this replaced - must
    # disagree with it on at least those four pairs, or the table is not testing the new rule.
    def _old_rule(a, b):
        ta = tuple(int(x) for x in re.findall(r"\d+", P._HASH_TAIL_RE.sub("", a)))
        tb = tuple(int(x) for x in re.findall(r"\d+", P._HASH_TAIL_RE.sub("", b)))
        return None if not ta or not tb else (ta > tb) - (ta < tb)
    _moved = [p for p in _VPAIRS if _old_rule(p[1], p[0]) != p[2]]
    ok(len(_moved) >= 4, "the old every-digit rule answers differently on the changed pairs",
       repr(_moved))
    ok(sorted(["v0.9.0", "v0.9.0-beta2", "v0.8.5", "v0.9.0-beta1", "v0.9.1-beta"],
              key=P.version_tuple)
       == ["v0.8.5", "v0.9.0-beta1", "v0.9.0-beta2", "v0.9.0", "v0.9.1-beta"],
       "the sort key puts pre-releases before their final and after the release before")
    ok(P.version_core("v0.6.0-beta2") == (0, 6, 0) and P.version_core("alpha") == (),
       "the core numbers alone, for a feature gate")
    # THE SAME ANSWER AS THE PAGE ON A TRAILING NEWLINE. Python's $ also matches before a final
    # "\n" and the page's does not, so the hash came off here and stayed on there: 0 against 1.
    ok(P.version_cmp("1.0-abcdef1\n", "1.0") == 1
       and P.version_tuple("1.0-abcdef1\n") > P.version_tuple("1.0")
       and P.version_cmp("1.0-abcdef1", "1.0") == 0,
       "a hash followed by a newline is not a hash tail - as in the page",
       "%r %r" % (P.version_cmp("1.0-abcdef1\n", "1.0"), P.version_tuple("1.0-abcdef1\n")))
    # THE FIRST TWO NUMBERS, as the page's phbMajorMinor reads them.
    ok(P.major_minor("01.003.079") == "1.3" and P.major_minor("v1.3.0") == "1.3"
       and P.major_minor("v1.3") == "1.3" and P.major_minor("01") == ""
       and P.major_minor("") == "" and P.major_minor("Alpha-2.1") == "2.1",
       "major.minor of a version is its first two numbers, leading zeros gone")
    ok(P.param_mm({"param_is_tag": "major.minor"}) and not P.param_mm({"param_is_tag": True})
       and not P.param_mm({}),
       "param_is_tag \"major.minor\" is its own mode; true is the other one")
    # A console's release note may carry the asset's digest on a second line (3.99.4).
    ok(P.note_tag("v1.0.3-185cdf8\n" + "ab" * 32) == "v1.0.3-185cdf8"
       and P.note_tag("v0.6.1") == "v0.6.1" and P.note_tag("alpha\r\n" + "cd" * 32) == "alpha",
       "a two-line release note reads as its tag")

    # ---- THE RESTART DECISIONS, THE COMPANION'S HALF (tools/fixtures/restart_cases.json) -------
    # One table, three implementations: payloads.restart_decision / explicit_restart_decision here,
    # shared/pms_keep.h in tools/test_boot_keep_c.py, the page's phbRestartWanted /
    # phbExplicitRestart in node (CONTRACT C3, G2.3). Every expectation in the table is written
    # by hand from the contract, so this is a check against the contract, not against itself.
    _rcp = os.path.join(HERE, "fixtures", "restart_cases.json")
    try:
        _RC = json.load(io.open(_rcp, encoding="utf-8"))
    except Exception as _e:
        _RC = {}
        ok(False, "the restart cases can be read", repr(_e))
    _rcs = _RC.get("cases") or []
    ok(len(_rcs) >= 40 and len({c["name"] for c in _rcs}) == len(_rcs),
       "the restart table has its cases, each with its own name", "%d" % len(_rcs))
    _whys_u = {c["update"]["why"] for c in _rcs}
    _whys_x = {c["explicit"]["why"] for c in _rcs if c["explicit"]["action"] == "refuse"}
    ok(_whys_u >= {"not-running", "never", "jailbreak-layer", "helper", "ps4-cannot-stop",
                   "manual", "stage-only", "game-running", "transfer-running", ""}
       and _whys_x >= {"not-running", "never", "jailbreak-layer", "helper", "ps4-cannot-stop",
                       "manual", "game-running", "transfer-running"}
       and {c["explicit"]["action"] for c in _rcs} == {"refuse", "restart", "restart-ours"},
       "...covering every rule of C3.1 (1-10) and C3.2 (X1-X10)",
       repr((sorted(_whys_u), sorted(_whys_x))))
    for _c in _rcs:
        _u = P.restart_decision(**_c["in"])
        _x = P.explicit_restart_decision(**_c["in"])
        ok(_u == _c["update"], "Update decision: %s" % _c["name"], repr(_u))
        ok(_x == _c["explicit"], "Restart press: %s" % _c["name"], repr(_x))
        ok(P.pending_why(_x, _c.get("autoload")) == _c["pending_why"],
           "pending.why: %s" % _c["name"], repr(P.pending_why(_x, _c.get("autoload"))))
    ok(P.next_for_why("game-running") == "after-game"
       and P.next_for_why("transfer-running") == "after-transfer"
       and P.next_for_why("next-boot") == "next-boot" and P.next_for_why("") == "",
       "a pending reason becomes the Queue's next by the D1 table")
    ok(len(_RC.get("policy_cases") or []) >= 10,
       "...and the console's own guard has its cases, for the C half")

    # ---- TWO CONSOLES, ONE NAME: PS4Mount and its PS4 port (3.99.4) -----------------------------
    # gasb07/ps4mount is a PS5 payload; Vld439/PS4Mount-PS4 is its PS4 port; both binaries say
    # "PS4Mount". Matched by that name, platform-blind, a PS4 copy of the port was identified as
    # the PS5 entry, its update lane read gasb07's releases, and the PS5 ELF was offered as its
    # update - which would have put a PS5 payload on a PS4.
    _cur = json.load(io.open(CURATED, encoding="utf-8"))
    _pl = _cur.get("payloads") or {}
    _p5, _p4 = _pl.get("ps4mount") or {}, _pl.get("ps4mount-ps4") or {}
    # 3.99.5: "<PS5 IP>", not "<PS5 IP>:8770". v0.7.0 prints its panel address as
    # http://%s:8770 and keeps "<PS5 IP>" on its own, so the old marker refused the release as not
    # this project (CONTRACT F1, read out of v0.5.1, v0.6.1 and v0.7.0; the PS4 port has none).
    ok(_p5.get("marker") == "<PS5 IP>" and _p5.get("platform") == "PS5"
       and _p5.get("repo") == "gasb07/ps4mount",
       "the PS5 entry is recognised by the placeholder only its build writes",
       repr(_p5.get("marker")))
    ok(_p4.get("marker") == "<PS4 IP>:8770" and _p4.get("platform") == "PS4"
       and _p4.get("repo") == "Vld439/PS4Mount-PS4" and _p4.get("asset") == "ps4mount-ps4"
       and _p4.get("ext") == ".elf" and _p4.get("port") == 8770
       and _p4.get("autostart") is False and _p4.get("catalog") is True
       and not _p4.get("layer") and _p4.get("title") == "PS4Mount PS4"
       and P.slug(_p4.get("title")) == "ps4mount-ps4",
       "the PS4 port is its own entry: own key, own project, own marker, its folder slug is its key",
       repr({k: _p4.get(k) for k in ("marker", "platform", "repo", "asset", "ext", "port")}))
    ok(re.search(_p4.get("ver_re") or "x", "PS4Mount 0.4.17-beta running")
       and re.search(_p4["ver_re"], "PS4Mount 0.4.17-beta running").group(1) == "0.4.17-beta",
       "...and its version keeps the -beta, which the version rule reads as a pre-release")
    ok(P.curated_serves(_p5, "PS5") and not P.curated_serves(_p5, "PS4")
       and P.curated_serves(_p4, "PS4") and not P.curated_serves(_p4, "PS5")
       and P.curated_serves(_pl.get("ftpsrv"), "PS4") and P.curated_serves(_pl.get("ftpsrv"), "PS5")
       and P.curated_serves(_p5, ""),
       "an entry with a platform describes that console only; one without describes both")
    import tempfile as _tmpP
    import shutil as _shP
    _wd = _tmpP.mkdtemp(prefix="pms-ps4mount-")
    try:
        def _elf(path, text):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with io.open(path, "wb") as _f:
                _f.write(b"\x7fELF\x02\x01\x01" + b"\x00" * 9 + text.encode() + b"\x00" * 64)
        _elf(os.path.join(_wd, "Payloads", "PS4", "PS4Mount", "ps4mount-ps4.elf"),
             "PS4Mount 0.4.17-beta running. Panel at http://<PS4 IP>:8770")
        # THE v0.7.0 SHAPE: the notice prints the address through %s and the placeholder stands
        # on its own - what the old "<PS5 IP>:8770" marker refused.
        _elf(os.path.join(_wd, "Payloads", "PS5", "PS4Mount", "ps4mount.elf"),
             "PS4Mount 0.7.0 running. Panel in the Media tab or http://%s:8770\x00<PS5 IP>")
        # A PS4 file carrying the PS5 BUILD'S marker - what only the platform rule can refuse.
        _elf(os.path.join(_wd, "Payloads", "PS4", "PS4Mount", "odd.elf"),
             "PS4Mount 0.6.1 running. Panel at http://<PS5 IP>:8770")
        _cat = P.build(_wd, _cur, known={})
        _rows = {(i["platform"], i.get("file")): i for i in _cat["items"] if i.get("file")}
        _r4 = _rows.get(("PS4", "ps4mount-ps4.elf")) or {}
        _r5 = _rows.get(("PS5", "ps4mount.elf")) or {}
        _rx = _rows.get(("PS4", "odd.elf")) or {}
        ok(_r4.get("id") == "ps4mount-ps4" and _r4.get("identified_by") == "content"
           and _r4.get("repo") == "Vld439/PS4Mount-PS4" and _r4.get("version") == "0.4.17-beta",
           "the PS4 port in a PS4 folder is the PS4 entry, read by content",
           repr({k: _r4.get(k) for k in ("id", "identified_by", "repo", "version")}))
        ok(_r5.get("id") == "ps4mount" and _r5.get("repo") == "gasb07/ps4mount"
           and _r5.get("version") == "0.7.0" and _r5.get("identified_by") == "content",
           "the PS5 original in a PS5 folder is still the PS5 entry, v0.7.0's shape included",
           repr({k: _r5.get(k) for k in ("id", "repo", "version")}))
        ok(_rx and _rx.get("repo") != "gasb07/ps4mount" and not _rx.get("curated")
           and _rx.get("identified_by") == "folder",
           "a PS4 folder called PS4Mount never takes the PS5 project, even holding its marker",
           repr({k: _rx.get(k) for k in ("id", "repo", "curated", "identified_by")}))
        ok(not [i for i in _cat["items"] if i.get("platform") == "PS4"
                and i.get("repo") == "gasb07/ps4mount"],
           "...and no PS4 row anywhere points at gasb07/ps4mount")
        ok(not [i for i in _cat["items"] if i.get("offer") and i.get("id") == "ps4mount-ps4"],
           "the port, once in the folder, is not offered again beside itself")
        # AND THE RULE IS WHAT DOES IT: platform-blind, the odd file is the PS5 entry.
        _blind = P.identify_elf(os.path.join(_wd, "Payloads", "PS4", "PS4Mount", "odd.elf"), _pl)
        _aware = P.identify_elf(os.path.join(_wd, "Payloads", "PS4", "PS4Mount", "odd.elf"),
                                _pl, "PS4")
        ok(_blind[0] == "ps4mount" and _aware[0] is None,
           "...which is the platform rule's doing: without it the PS4 file IS the PS5 entry",
           "%r / %r" % (_blind, _aware))
    finally:
        _shP.rmtree(_wd, ignore_errors=True)
    _off = [i for i in items if i.get("id") == "ps4mount-ps4" and i.get("platform") == "PS4"]
    ok(len(_off) == 1 and _off[0].get("offer") and _off[0].get("shape") == "elf"
       and _off[0].get("dest_dir") == "Payloads/PS4/PS4Mount PS4"
       and _off[0].get("marker") == "<PS4 IP>:8770",
       "the shipped catalogue offers the PS4 port to a PS4, landing in its own folder",
       repr([(i.get("offer"), i.get("dest_dir")) for i in _off]))
    # THE OFFER IS KNOWN BY ITS ASSET UNTIL IT HAS A FILE. A console that fetched it itself holds
    # it as <stem of the asset>.elf, and the panel has to see that.
    ok(P.item_stem({"asset": "ps4mount-ps4"}) == "ps4mount"
       and P.item_stem({"asset": "HyperHEN"}) == "hyperhen"
       and P.item_stem({"file": "ftpsrv-ps5.elf", "asset": "ftpsrv"}) == "ftpsrv"
       and P.item_stem({}) == "",
       "an offer's stem comes from its asset when it has no file")
    _srvP = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    _plist = _srvP.split("    def _payloads_list(", 1)[1].split("\n    def ", 1)[0]
    ok("payload_engine.item_stem(it) in _chave" in _plist
       and "payload_engine.item_stem(it) if it.get(\"kind\") == \"payload\"" in _plist,
       "...and the panel's here and live use it, on the PC lane")

    # ---- own_numbers: builds numbered apart from their project's tags ---------------------------
    # Set from the entry's note and its real releases (Itemzflow: PS5 package 1.14, PS4 01.08, the
    # GitHub project's only release 1.08 with nothing attached), never guessed - and it must reach
    # BOTH of the entry's catalogue rows, because the page and the PC read it there.
    _own = sorted(k for sec in ("payloads", "homebrews")
                  for k, v in (_cur.get(sec) or {}).items()
                  if isinstance(v, dict) and v.get("own_numbers"))
    # 3.99.5: XCloud4 too - APP_VER 01.03 in v1.0.2-beta, 01.04 in v1.1.0-beta (CONTRACT F5) - and
    # the RArch cores, measured at APP_VER 2.22 under rarch-v1.22.2-15 (G4 trace, 0.6).
    ok(_own == ["BGEN00071", "ITEM00001", "XCLD00003"],
       "own_numbers is set for the RArch cores, Itemzflow and XCloud4 only", repr(_own))
    _ownc = sorted((i.get("title_id"), i.get("platform")) for i in items
                   if i.get("own_numbers") is True)
    ok(_ownc == [("BGEN00071", "PS4"), ("ITEM00001", "PS4"), ("ITEM00001", "PS5"),
                 ("XCLD00003", "PS4")],
       "...and the catalogue carries it on the cores' row, both of Itemzflow's and XCloud4's",
       repr(_ownc))
    ok(any("own_numbers" in ln for ln in _cur.get("_README") or [])
       and any("OWN download page" in ln for ln in _cur.get("_README") or []),
       "...and the _README says what it means, including the download page that names the build")
    # 3.99.5 (G4 trace, 0.6): THE CONSOLE LANE NOW DOES WHAT THESE TWO NOTES TOLD THE OWNER TO DO BY
    # HAND (Vita3K's allowlist line, PS5SX2's helper), so neither sends him to do it any more - in
    # the catalogue and in what both ELFs carry.
    _cnotes = dict((k, str(((_cur.get("homebrews") or {}).get(k) or {}).get("note") or ""))
                   for k in ("vita3k", "ps5sx2"))
    _bnotes = dict((str(i.get("curated_key") or i.get("id")), str(i.get("note") or ""))
                   for i in items if str(i.get("title_id") or "") in ("PPSA99300", "PPSA99203"))
    ok(all("from the console alone" not in n and "yourself" not in n
           for n in list(_cnotes.values()) + list(_bnotes.values()))
       and "installing it adds the line it needs to /data/whitelist.txt" in _cnotes["vita3k"]
       and "installing it puts the helper in Payload Manager too" in _cnotes["ps5sx2"]
       and len(_bnotes) == 2,
       "Vita3K's and PS5SX2's notes no longer tell the owner to do by hand what the console "
       "lane now does", repr((_cnotes, _bnotes))[:400])

    # ---- param_is_tag: an installed app's own version that follows its tag ----------------------
    _hb = _cur.get("homebrews") or {}
    _pit = sorted(str(v.get("title_id") or k) for k, v in _hb.items() if v.get("param_is_tag"))
    # 3.99.5: Playden - contentVersion 00.007.000 is v0.7.0 (CONTRACT F5).
    ok(_pit == ["FAKE77031", "PPSA99131", "PPSA99247"],
       "param_is_tag is set where a release's param.json was read and lined up with its tag",
       repr(_pit))
    ok(any("param_is_tag" in ln for ln in _cur.get("_README") or []),
       "...and the _README says what it means")
    for _t in ("FAKE77031", "PPSA99131", "PPSA99247"):
        ok(any(i.get("title_id") == _t and i.get("param_is_tag") for i in items),
           "the catalogue carries param_is_tag for %s, so every lane can read it" % _t)
    # ...AS GIVEN. It has two values now, and a catalogue that turned "major.minor" into true would
    # put PSFlyCast's build counter back into the comparison.
    _pv = dict((str(v.get("title_id") or k), v.get("param_is_tag")) for k, v in _hb.items()
               if v.get("param_is_tag"))
    ok(_pv.get("PPSA99247") == "major.minor" and _pv.get("PPSA99131") is True
       and _pv.get("FAKE77031") is True,
       "PSFlyCast follows its tag in major.minor only; PSP5 and Playden in all three numbers",
       repr(_pv))
    for _t, _v in _pv.items():
        _cv = [i.get("param_is_tag") for i in items if i.get("title_id") == _t]
        ok(_cv and all(c == _v and type(c) is type(_v) for c in _cv),
           "the catalogue carries %s's param_is_tag exactly as curated.json gives it" % _t,
           "%r vs %r" % (_cv, _v))
    ok(any("major.minor" in ln for ln in _cur.get("_README") or [])
       and any("ON THE PC LANE TOO" in ln for ln in _cur.get("_README") or []),
       "the _README says what each value means, and that the PC lane reads it too")

    # ---- WHAT ONE CONSOLE RUNS (payload_engine.console_have) ------------------------------------
    _fold = {"kind": "payload", "platform": "PS5", "file": "ps4mount.elf", "have": True,
             "version": "0.6.1", "size": 1492560}
    _ch = P.console_have(_fold, "PS5", {"have": {"ps4mount": 1490512},
                                        "have_v": {"ps4mount": "v0.5.1"}}, None)
    ok(_ch["have"] == "v0.5.1" and _ch["from"] == "taken" and _ch["held"],
       "a payload the console took names the release it took, not the folder's", repr(_ch))
    _ch = P.console_have(_fold, "PS5", {"have": {"ps4mount": 1492560}, "have_v": {}}, None)
    ok(_ch["have"] == "0.6.1" and _ch["from"] == "folder" and _ch["same_as_folder"],
       "a console copy of the folder's length is the folder's copy", repr(_ch))
    _ch = P.console_have(_fold, "PS5", {"have": {"ps4mount": 1490512}, "have_v": {}}, None)
    ok(_ch["have"] == "" and _ch["from"] == "" and _ch["size"] == 1490512 and _ch["held"],
       "a console copy of ANOTHER length has no version - only its own length to prove it by",
       repr(_ch))
    _ch = P.console_have(_fold, "PS5", {"have": {}, "have_v": {}}, None)
    ok(_ch["have"] == "0.6.1" and _ch["from"] == "folder" and not _ch["held"],
       "a console holding none is described by the copy this PC would send", repr(_ch))
    _ch = P.console_have({"kind": "payload", "platform": "PS4", "asset": "ps4mount-ps4",
                          "have": False, "offer": True}, "PS4",
                         {"have": {"ps4mount": 2340160}, "have_v": {"ps4mount": "v0.4.16-beta"}},
                         None)
    ok(_ch["have"] == "v0.4.16-beta" and _ch["held"],
       "an OFFER the console fetched itself is found by its asset's stem", repr(_ch))
    _ch = P.console_have({"kind": "payload", "ours": True, "file": "PKG-MUTANT-SHOP.elf",
                          "have": True, "version": "3.99.2"}, "PS5", {"version": "3.99.3"}, None)
    ok(_ch["have"] == "3.99.3" and _ch["from"] == "installed",
       "our own row is the build the console is running", repr(_ch))
    _res = {"kind": "homebrew", "platform": "PS4", "shape": "pkg", "title_id": "DCST00001",
            "have": False, "offer": True}
    _ch = P.console_have(_res, "PS4", {"taken": {}},
                         [{"title_id": "DCST00001", "app_ver": "01.39", "install_status": 0}])
    ok(_ch["have"] == "01.39" and _ch["from"] == "installed" and not _ch["param"],
       "an installed package's own version is what that console runs", repr(_ch))
    _ch = P.console_have(_res, "PS4", {"taken": {"DCST00001": "v01.41"}},
                         [{"title_id": "DCST00001", "app_ver": "01.39", "install_status": 0}])
    ok(_ch["have"] == "v01.41" and _ch["from"] == "taken",
       "...and the console's own note of the release beats it", repr(_ch))
    _ch = P.console_have(_res, "PS4", {"taken": {"DCST00001": "v01.41"}}, [])
    ok(_ch["have"] == "" and not _ch["held"],
       "...but not for a title that is no longer installed", repr(_ch))
    _ch = P.console_have({"kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
                          "title_id": "PPSA99170", "have": False}, "PS5", {},
                         [{"title_id": "PPSA99170", "app_ver": "01.000.000", "install_status": 0}])
    ok(_ch["have"] == "01.000.000" and _ch["param"],
       "a PS5 app folder's own number is marked as such", repr(_ch))
    _ch = P.console_have({"kind": "homebrew", "platform": "PS4", "shape": "pkg",
                          "title_id": "BGEN00070", "have": True, "version": "rarch-v1.22.2-15",
                          "app_version": "1.22.2"}, "PS4", {},
                         [{"title_id": "BGEN00070", "app_ver": "1.22.2", "install_status": 0}])
    ok(_ch["from"] == "installed" and _ch["same_as_folder"],
       "an installed package whose own version is the folder copy's IS the folder copy",
       repr(_ch))
    # A FILE PLACED AT A NAMED PATH IS NOT THE PAYLOAD DIRECTORY'S COPY. Y2JB's archive goes to
    # /data/y2jb_update.zip; the PS5 also held a stray /data/pkg-mutant-shop/payloads/
    # y2jb_update.zip.elf with an old note, whose stem is the same string - and read as the
    # console's copy it offered v1.0.3 for ever, because taking it never touches that note.
    _y2 = {"kind": "payload", "platform": "PS5", "shape": "file", "file": "y2jb_update.zip",
           "place": "/data/y2jb_update.zip", "ext": ".zip", "asset": "y2jb_update", "have": True,
           "version": "v1.0.3-185cdf8", "version_from": "release", "size": 1405397}
    _y2s = P.item_stem(_y2)
    ok(_y2s and P.proc_stem("y2jb_update.zip.elf") == _y2s,
       "(the stray copy's stem really is the placed file's - the collision this guards)",
       "%r / %r" % (_y2s, P.proc_stem("y2jb_update.zip.elf")))
    _ch = P.console_have(_y2, "PS5", {"have": {_y2s: 1286632},
                                      "have_v": {_y2s: "v1.0.2-254c85f"}}, None)
    ok(_ch["have"] == "v1.0.3-185cdf8" and _ch["from"] == "folder" and not _ch["held"],
       "a placed file never takes its version from a stray copy in the payload directory",
       repr(_ch))
    _ch = P.console_have(dict(_y2, have=False, version=""), "PS5",
                         {"have": {_y2s: 1286632}, "have_v": {_y2s: "v1.0.2-254c85f"}}, None)
    ok(_ch["have"] == "" and not _ch["held"],
       "...nor its \"held\": a PC without the file has nothing for that console to compare",
       repr(_ch))
    # THE NEWER OF TWO: a note and an installed number for one title.
    _ch = P.console_have(_res, "PS4", {"taken": {"DCST00001": "v01.41"}},
                         [{"title_id": "DCST00001", "app_ver": "01.42", "install_status": 0}])
    ok(_ch["have"] == "01.42" and _ch["from"] == "installed",
       "an installed package NEWER than the note is what the console runs (installed elsewhere)",
       repr(_ch))
    _ch = P.console_have({"kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
                          "title_id": "PPSA99170", "have": False}, "PS5",
                         {"taken": {"PPSA99170": "v0.3-alpha"}},
                         [{"title_id": "PPSA99170", "app_ver": "01.000.000", "install_status": 0}])
    ok(_ch["have"] == "v0.3-alpha" and _ch["from"] == "taken",
       "...but an app folder's own number is never ranked against the note", repr(_ch))
    _fly = {"kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
            "title_id": "PPSA99247", "have": False, "param_is_tag": "major.minor"}
    _ch = P.console_have(_fly, "PS5", {"taken": {"PPSA99247": "v1.2.0"}},
                         [{"title_id": "PPSA99247", "app_ver": "01.003.079", "install_status": 0}])
    ok(_ch["have"] == "1.3" and _ch["from"] == "installed" and _ch["mm"],
       "PSFlyCast updated itself past its note: 01.003.079 is what it runs, read as 1.3",
       repr(_ch))
    _ch = P.console_have(_fly, "PS5", {"taken": {"PPSA99247": "v1.3.1"}},
                         [{"title_id": "PPSA99247", "app_ver": "01.003.085", "install_status": 0}])
    ok(_ch["have"] == "v1.3.1" and _ch["from"] == "taken" and not _ch["mm"],
       "...and a note with the same two numbers decides (\"major.minor\" compares only those)",
       repr(_ch))
    _ch = P.console_have(dict(_fly, param_is_tag=True), "PS5", {"taken": {"PPSA99247": "v1.3.1"}},
                         [{"title_id": "PPSA99247", "app_ver": "01.003.085", "install_status": 0}])
    ok(_ch["have"] == "01.003.085" and _ch["from"] == "installed",
       "(read whole, as param_is_tag true does, the build counter would outrank the note)",
       repr(_ch))
    # THE FOLDER'S COPY UNDER "major.minor": a console holding none is described by this PC's
    # copy, and only the first two numbers of its param.json version follow the tag.
    _ch = P.console_have(dict(_fly, have=True, version="01.003.079", version_from="param"), "PS5",
                         {"taken": {}}, [])
    ok(_ch["have"] == "1.3" and _ch["from"] == "folder" and _ch["mm"] is True
       and _ch["held"] is False and _ch["param"] is True,
       "a console holding no PSFlyCast is described by the folder's 01.003.079, read as 1.3",
       repr(_ch))
    # A BUILD NUMBERED APART FROM ITS TAGS (curated own_numbers). Itemzflow PS5's package says 1.14
    # while its GitHub project tags 1.08, so its number is never ranked against a note: the note
    # answers, and the installed number travels in `inst` for the bytes to decide first.
    _itz = {"kind": "homebrew", "platform": "PS5", "shape": "pkg", "ext": ".pkg",
            "title_id": "ITEM00001", "have": False, "own_numbers": True}
    _itza = [{"title_id": "ITEM00001", "app_ver": "1.14", "install_status": 0}]
    _ch = P.console_have(_itz, "PS5", {"taken": {"ITEM00001": "1.08"}}, _itza)
    ok(_ch["have"] == "1.08" and _ch["from"] == "taken" and _ch["inst"] == "1.14"
       and _ch["note"] == "1.08" and not _ch["own"],
       "an own-numbered build's installed number never outranks the console's note", repr(_ch))
    _ch = P.console_have(_itz, "PS5", {"taken": {}}, _itza)
    ok(_ch["have"] == "1.14" and _ch["from"] == "installed" and _ch["own"] and _ch["note"] == "",
       "...and with no note it is the build's own number, marked so", repr(_ch))
    _ch = P.console_have(dict(_itz, own_numbers=False), "PS5", {"taken": {"ITEM00001": "1.08"}},
                         _itza)
    ok(_ch["have"] == "1.14" and _ch["from"] == "installed" and not _ch["own"]
       and _ch["note"] == "1.08",
       "an item WITHOUT own_numbers keeps the newer of two, and says which note it beat",
       repr(_ch))
    _ch = P.console_have(_itz, "PS5", {"taken": {"ITEM00001": "1.08"}}, _itza, own=False)
    ok(_ch["have"] == "1.14" and not _ch["own"],
       "the caller's `own` (False for a release read off the build's own page) decides", repr(_ch))
    _itf = dict(_itz, have=True, version="1.14", app_version="1.14", size=5, sha256="73" * 32)
    _ch = P.console_have(_itf, "PS5", {"taken": {"ITEM00001": "1.08"}}, _itza)
    ok(_ch["from"] == "taken" and _ch["same_as_folder"],
       "...a note row still says when the console holds this PC's copy, so the bytes can decide",
       repr(_ch))
    _ch = P.console_have(dict(_itf, own_numbers=False), "PS5", {"taken": {"ITEM00001": "1.14"}},
                         _itza)
    ok(_ch["from"] == "taken" and not _ch["same_as_folder"],
       "(an item without own_numbers is decided by its note as before)", repr(_ch))
    _ch = P.console_have(_itf, "PS5", {"taken": {}}, [])
    ok(_ch["have"] == "1.14" and _ch["from"] == "folder" and _ch["own"],
       "a console holding none is answered by this PC's copy - its own number, unranked", repr(_ch))
    _ch = P.console_have(dict(_itf, version_from="release", version="1.09"), "PS5", {"taken": {}},
                         [])
    ok(_ch["have"] == "1.09" and not _ch["own"],
       "...but a release this app recorded for the folder's copy is a tag", repr(_ch))
    ok(P.own_numbers({"own_numbers": True}, {"lane": "github"})
       and P.own_numbers({"own_numbers": True}, {})
       and not P.own_numbers({"own_numbers": True}, {"lane": "direct"})
       and not P.own_numbers({}, {"lane": "github"}),
       "own_numbers: only for a flagged item, never for a release read off its own download page")
    _ch = P.console_have(dict(_fly, param_is_tag=True), "PS5", {"taken": {"PPSA99247": "v1.2.0"}},
                         [{"title_id": "PPSA99247", "app_ver": "01.004.000", "install_status": 0}])
    ok(_ch["from"] == "installed" and _ch["have"] == "01.004.000" and not _ch["own"],
       "a param_is_tag number ahead of its note is what the console runs - ahead, not a note's",
       repr(_ch))
    # A PAYLOAD'S BYTES BEAT ITS NOTE. The PC's Send replaces the file and leaves the note beside it.
    _p4 = {"kind": "payload", "platform": "PS4", "file": "ps4mount-ps4.elf", "have": True,
           "version": "v0.4.16-beta", "size": 2330112}
    _ch = P.console_have(_p4, "PS4", {"have": {"ps4mount": 2330112},
                                      "have_v": {"ps4mount": "v0.4.17-beta"}}, None)
    ok(_ch["have"] == "v0.4.16-beta" and _ch["from"] == "folder" and _ch["same_as_folder"]
       and _ch["note"] == "v0.4.17-beta" and _ch["bytes"],
       "a console holding this PC's copy (its length) runs it, whatever its newer note says",
       repr(_ch))
    _ch = P.console_have(dict(_p4, version=""), "PS4", {"have": {"ps4mount": 2330112},
                                                        "have_v": {"ps4mount": "v0.4.17-beta"}},
                         None)
    ok(_ch["have"] == "v0.4.17-beta" and _ch["from"] == "taken",
       "...but a folder copy that names no version leaves the note to answer", repr(_ch))
    ok(_ch["bytes"] and _ch["same_as_folder"],
       "...still marked as this PC's bytes, so the caller proves them against the release",
       repr(_ch))
    _ch = P.console_have(_p4, "PS4", {"have": {"ps4mount": 2330000},
                                      "have_v": {"ps4mount": "v0.4.17-beta"}}, None)
    ok(not _ch["bytes"] and not _ch["same_as_folder"] and _ch["from"] == "taken",
       "a copy of another length is not this PC's bytes", repr(_ch))
    _ch = P.console_have({"kind": "payload", "platform": "PS5", "file": "nanodns.elf",
                          "have": True, "version": "", "size": 132352}, "PS5",
                         {"have": {}, "have_v": {}}, None)
    ok(_ch["from"] == "folder" and _ch["have"] == "",
       "a versionless folder copy still answers as the folder's, so its checksum can prove it",
       repr(_ch))
    _a62 = {"size": 62849024, "digest": ""}
    ok(P.proves_release(_a62, {"size": 62849024})
       and not P.proves_release(_a62, {"size": 62849024}, checksum_only=True),
       "a size proves a release - but never where only a checksum may overrule a note")
    ok(P.proves_release({"size": 1, "digest": "sha256:" + "ab" * 32},
                        {"size": 2, "sha256": "ab" * 32}, checksum_only=True)
       and not P.proves_release({"size": 1, "digest": "sha256:" + "ab" * 32},
                                {"size": 1, "sha256": "cd" * 32}, checksum_only=True),
       "...while the checksum still does, both ways")
    # A PS5 APP FOLDER IN EVERY SHAPE IT COMES IN: shape "folder", an offer's "zip", or only its
    # ".zip" - each keeps its own number out of the newer-of-two and out of the comparison.
    for _sh in ({"shape": "folder"}, {"shape": "zip"}, {"ext": ".zip"}, {"ext": ".ZIP"}):
        _mi = dict({"kind": "homebrew", "platform": "PS5", "title_id": "PPSA99170",
                    "have": False}, **_sh)
        ok(P.ps5_app_folder(_mi, "PS5") and not P.ps5_app_folder(_mi, "PS4"),
           "%r is a PS5 app folder (and only on a PS5)" % _sh)
        _ch = P.console_have(_mi, "PS5", {"taken": {"PPSA99170": "v0.3-alpha"}},
                             [{"title_id": "PPSA99170", "app_ver": "01.000.000",
                               "install_status": 0}])
        ok(_ch["have"] == "v0.3-alpha" and _ch["from"] == "taken" and _ch["note"] == "v0.3-alpha",
           "...whose own 01.000.000 is never ranked against the note: %r" % _sh, repr(_ch))
        _ch = P.console_have(_mi, "PS5", {"taken": {}},
                             [{"title_id": "PPSA99170", "app_ver": "01.000.000",
                               "install_status": 0}])
        ok(_ch["have"] == "01.000.000" and _ch["param"] is True,
           "...and is marked as the app's own number: %r" % _sh, repr(_ch))
    ok(not P.ps5_app_folder({"shape": "pkg", "ext": ".pkg"}, "PS5"),
       "a package is not an app folder")

    # ---- THE UPDATES LANE, PER CONSOLE (GET /api/payloads/updates?console=<id>) ------------------
    # Run through the companion's own handler with a fake fleet, a fixed catalogue and fixed
    # upstream answers - no network, no console. The cases are the live ones from the 3.99.4 pass.
    import server as _SU
    import types as _ty

    class _UB(object):
        def __init__(self, cid, plat, ip, apps):
            self.c, self.ip, self.name, self._plat, self._apps = {"id": cid}, ip, cid, plat, apps

        def is_ps4(self):
            return self._plat == "PS4"

        def console_apps(self, force=False):
            return self._apps

    _UCAT = [
        {"id": "resonance", "kind": "homebrew", "platform": "PS4", "shape": "pkg", "ext": ".pkg",
         "title": "Resonance", "title_id": "DCST00001", "repo": "iHaiDeeZ/Resonance",
         "asset": "Resonance", "have": False, "offer": True, "version": "", "size": 0},
        {"id": "ps4sx2", "kind": "homebrew", "platform": "PS4", "shape": "pkg", "ext": ".pkg",
         "title": "PS4SX2", "title_id": "PCSX20007", "repo": "Phoenixx1202/PS4SX2",
         "asset": "PCSX20007", "have": False, "offer": True, "version": "", "size": 0},
        {"id": "dolphinps4", "kind": "homebrew", "platform": "PS4", "shape": "pkg", "ext": ".pkg",
         "title": "DolphinPS4", "repo": "iHaiDeeZ/DolphinPS4", "asset": "DolphinPS4",
         "have": False, "offer": True, "version": "", "size": 0},
        {"id": "ftpsrv", "kind": "payload", "platform": "PS4", "shape": "elf",
         "file": "ftpsrv-ps4.elf", "title": "FTP server", "repo": "drakmor/ftpsrv",
         "asset": "ftpsrv", "have": True, "version": "1.16-ng-stable", "version_from": "release",
         "size": 166072, "sha256": "aa" * 32},
        {"id": "ps4mount-ps4", "kind": "payload", "platform": "PS4", "shape": "elf",
         "title": "PS4Mount PS4", "repo": "Vld439/PS4Mount-PS4", "asset": "ps4mount-ps4",
         "ext": ".elf", "have": False, "offer": True, "version": "", "size": 0},
        {"id": "psflycast", "kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
         "title": "PSFlyCast", "title_id": "PPSA99247", "repo": "Press5elect/PSFlycast",
         "asset": "PSFlyCast", "have": False, "offer": True, "param_is_tag": True},
        {"id": "mihawkos", "kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
         "title": "MihawkOS", "title_id": "PPSA99170", "repo": "mihawk-99/PS5_MihawkOS",
         "asset": "PPSA99170", "have": False, "offer": True},
        {"id": "vita3k", "kind": "homebrew", "platform": "PS5", "shape": "zip", "ext": ".zip",
         "title": "Vita3K", "title_id": "PPSA99300", "repo": "tsuramatsu1/Vita3K-PS5",
         "asset": "PPSA99300", "have": False, "offer": True},
        {"id": "onionhen", "kind": "payload", "platform": "PS5", "shape": "elf",
         "file": "OnionHEN.elf", "title": "OnionHEN", "repo": "aydencharles/onionHEN",
         "asset": "onionhen", "have": True, "version": "v0.9.0-beta2", "version_from": "release",
         "size": 4675888, "sha256": "dd" * 32},
        {"id": "ps4mount", "kind": "payload", "platform": "PS5", "shape": "elf",
         "file": "ps4mount.elf", "title": "PS4Mount", "repo": "gasb07/ps4mount",
         "asset": "ps4mount", "have": True, "version": "0.6.1", "version_from": "file",
         "size": 1492560, "sha256": "e8" * 32},
        {"id": "hyperhen", "kind": "payload", "platform": "PS5", "shape": "elf",
         "title": "HyperHEN", "repo": "Michele-M-Media/HYPERHEN", "asset": "HyperHEN",
         "ext": ".elf", "have": False, "offer": True, "version": "", "size": 0},
        {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "shape": "elf",
         "file": "PKG-MUTANT-SHOP.elf", "ours": True, "title": "PKG MUTANT SHOP",
         "repo": "XavyProd-Git/pkg-mutant-shop", "asset": "pkg-mutant-shop", "have": True,
         "version": "3.99.2", "version_from": "file", "size": 50101080, "sha256": "33" * 32},
    ]

    def _ua(tag, *assets):
        return {"tag": tag, "url": "u", "published": "2026-10-22",
                "assets": [{"name": n, "size": z, "digest": "sha256:" + d} for n, z, d in assets]}

    _UUP = {
        "resonance": _ua("v01.41", ("Resonance-v01.41.pkg", 55443456, "47" * 32),
                         ("Resonance-v01.41-update.tar", 100, "48" * 32)),
        "ps4sx2": _ua("01.00", ("IV0000-PCSX20007_00-PS4SX2EMU0000001.pkg", 53149696, "0f" * 32)),
        "dolphinps4": _ua("v04.17", ("DolphinPS4-v04.17.pkg", 1, "11" * 32)),
        "ftpsrv": _ua("1.16-ng-stable", ("ftpsrv-ps4.elf", 166072, "aa" * 32),
                      ("ftpsrv-ps5.elf", 230640, "bb" * 32)),
        "ps4mount-ps4": _ua("v0.4.17-beta", ("ps4mount-ps4.elf", 2340160, "61" * 32),
                            ("ps4mount-ps4.bin", 2340624, "0b" * 32)),
        "psflycast": _ua("v1.3.0", ("PSFlyCast-v1.3.0.zip", 21985830, "ef" * 32)),
        "mihawkos": _ua("v0.3-alpha", ("PPSA99170.zip", 9, "12" * 32)),
        "vita3k": _ua("alpha", ("PPSA99300.zip", 19523688, "be" * 32)),
        "onionhen": _ua("v0.9.0", ("OnionHEN.elf", 4676224, "1f" * 32)),
        "ps4mount": _ua("v0.6.1", ("ps4mount.elf", 1492560, "e8" * 32)),
        "hyperhen": _ua("v0.9.2", ("HyperHEN-v0.9.2.elf", 123456, "ab" * 32)),
        "pkg-mutant-shop": _ua("v3.99.4", ("PKG-MUTANT-SHOP.elf", 50, "34" * 32)),
    }
    _UCST = {
        # 2300000, NOT the v0.4.17 asset's 2340160: a console copy of the newest asset's length
        # IS that release whatever its note says (the PC's Send leaves the old note behind).
        "10.255.0.4": {"live": set(), "have": {"ftpsrv": 166072, "ps4mount": 2300000},
                       "have_v": {"ps4mount": "v0.4.16-beta"}, "kept": {}, "taken": {},
                       "version": "3.99.3"},
        "10.255.0.5": {"live": set(), "have": {"onionhen": 4675888, "ps4mount": 1490512,
                                               "hyperhen": 123456},
                       "have_v": {"ps4mount": "v0.5.1"}, "kept": {},
                       "taken": {"PPSA99300": "alpha"}, "version": "3.99.3"},
    }
    _ufleet = {
        "ps4": _UB("ps4", "PS4", "10.255.0.4",
                   [{"title_id": "DCST00001", "app_ver": "01.39", "install_status": 0},
                    {"title_id": "PCSX20007", "app_ver": "01.00", "install_status": 0}]),
        "ps5": _UB("ps5", "PS5", "10.255.0.5",
                   [{"title_id": "PPSA99247", "app_ver": "01.002.064", "install_status": 0},
                    {"title_id": "PPSA99170", "app_ver": "01.000.000", "install_status": 0},
                    {"title_id": "PPSA99300", "app_ver": "01.000.000", "install_status": 0}]),
    }
    _usrv = _ty.SimpleNamespace(
        cfg={}, fleet=_ty.SimpleNamespace(ids=lambda: list(_ufleet), bridge=_ufleet.get))
    _uh = _SU._DetachedHandler(_usrv)
    _usaved = (_SU.payload_engine.live_catalog, _SU.payload_engine.sweep_upstreams,
               _SU.payload_engine.console_state, _SU.payload_engine.remember_version)
    try:
        # (remember_version would write a proven version into the repo's known-versions.json.)
        _SU.payload_engine.remember_version = lambda *a, **k: True
        _SU.payload_engine.live_catalog = lambda cfg, web: ({"items": _UCAT}, "sig")
        _SU.payload_engine.sweep_upstreams = (
            lambda its, **kw: [dict(_UUP.get(i["id"]) or {"error": "x"}) for i in its])
        # (3.99.5: the PC asks with the page's ?stems= / ?ports= - see Handler._pl_cst.)
        _SU.payload_engine.console_state = lambda ip, timeout=6.0, **kw: _UCST.get(ip)

        def _ups(qs):
            _r = _uh._payloads_updates(qs)
            _doc = _r[0] if isinstance(_r, tuple) else _r
            return _doc, dict((r["id"], r) for r in (_doc.get("items") or []))

        _d4, _r4 = _ups({"console": ["ps4"]})
        ok(_d4.get("per_console") is True and _d4.get("console") == "ps4"
           and _d4.get("platform") == "PS4" and _d4.get("console_answered") is True,
           "?console=ps4 answers for the PS4, and says so", repr({k: _d4.get(k) for k in
                                                                  ("console", "per_console")}))
        ok(set(_r4) == {"resonance", "ps4sx2", "ftpsrv", "ps4mount-ps4"},
           "...every project the PS4 holds, including ones this PC's folder never had, and "
           "nothing it does not hold or that belongs to the other console", repr(sorted(_r4)))
        _rr = _r4.get("resonance") or {}
        ok(_rr.get("newer") is True and _rr.get("have") == "01.39"
           and _rr.get("have_from") == "installed",
           "Resonance installed at 01.39 is offered v01.41 - invisible on the PC lane before",
           repr({k: _rr.get(k) for k in ("have", "have_from", "newer", "why")}))
        _rs = _r4.get("ps4sx2") or {}
        ok(_rs.get("newer") is False and _rs.get("why") == "",
           "PS4SX2 at 01.00 against its only release, 01.00, is current - not 'open its page'",
           repr({k: _rs.get(k) for k in ("have", "newer", "why")}))
        _rf = _r4.get("ftpsrv") or {}
        ok(_rf.get("have_from") == "release" and _rf.get("have") == "1.16-ng-stable"
           and _rf.get("newer") is False,
           "a console copy of the folder's length is proved by the folder's checksum",
           repr({k: _rf.get(k) for k in ("have", "have_from", "newer")}))
        _rp = _r4.get("ps4mount-ps4") or {}
        ok(_rp.get("newer") is True and _rp.get("have") == "v0.4.16-beta"
           and _rp.get("have_from") == "taken" and _rp.get("asset") == "ps4mount-ps4.elf",
           "the PS4 port the console fetched itself is offered its next pre-release",
           repr({k: _rp.get(k) for k in ("have", "have_from", "newer", "asset")}))

        _d5, _r5 = _ups({"console": ["ps5"]})
        _rq = _r5.get("psflycast") or {}
        ok(_rq.get("newer") is True and _rq.get("have") == "01.002.064",
           "PSFlyCast installed at 01.002.064 is offered v1.3.0 (param_is_tag)",
           repr({k: _rq.get(k) for k in ("have", "have_from", "newer", "why")}))
        _rm = _r5.get("mihawkos") or {}
        ok(_rm.get("newer") is False and _rm.get("why") == "cannot-compare"
           and _rm.get("app_version") == "01.000.000",
           "an app folder's own number without param_is_tag is never compared with a tag",
           repr({k: _rm.get(k) for k in ("have", "newer", "why", "app_version")}))
        _rv = _r5.get("vita3k") or {}
        ok(_rv.get("newer") is False and _rv.get("why") == "" and _rv.get("have_from") == "taken",
           "Vita3K's taken 'alpha' against the release 'alpha' is current",
           repr({k: _rv.get(k) for k in ("have", "newer", "why")}))
        _ro = _r5.get("onionhen") or {}
        ok(_ro.get("newer") is True and _ro.get("have") == "v0.9.0-beta2",
           "OnionHEN v0.9.0-beta2 is offered the v0.9.0 final", repr(_ro)[:200])
        _rk = _r5.get("ps4mount") or {}
        ok(_rk.get("newer") is True and _rk.get("have") == "v0.5.1"
           and _rk.get("have_from") == "taken",
           "the PS5 running a taken v0.5.1 PS4Mount is offered v0.6.1, whatever the folder holds",
           repr({k: _rk.get(k) for k in ("have", "have_from", "newer")}))
        _rh = _r5.get("hyperhen") or {}
        ok(_rh.get("have_from") == "release" and _rh.get("have") == "v0.9.2"
           and _rh.get("newer") is False,
           "a console copy with no note is proved by ITS OWN length", repr(_rh)[:200])
        _rw = _r5.get("pkg-mutant-shop") or {}
        ok(_rw.get("newer") is True and _rw.get("have") == "3.99.3",
           "our own row compares the build the console runs", repr(_rw)[:200])

        _dn, _rn = _ups({})
        ok(set(_rn) == {"ftpsrv", "onionhen", "ps4mount", "pkg-mutant-shop"}
           and "per_console" not in _dn,
           "without ?console= the lane is what it was: this PC's folder", repr(sorted(_rn)))
        ok((_rn.get("ps4mount") or {}).get("have_from") == "release"
           and (_rn.get("ps4mount") or {}).get("newer") is False,
           "...where the folder's v0.6.1 is current, as it is for the folder")
        _dx, _rx2 = _ups({"console": ["xbox"]})
        ok(_dx.get("per_console") is False and _dx.get("console") == "" and set(_rx2) == set(_rn),
           "a console this PC does not know is answered as the folder, and says so",
           repr({k: _dx.get(k) for k in ("console", "per_console")}))
    finally:
        (_SU.payload_engine.live_catalog, _SU.payload_engine.sweep_upstreams,
         _SU.payload_engine.console_state, _SU.payload_engine.remember_version) = _usaved

    # ---- THE SHARED UPDATE-ROW CASES, THROUGH THE PC LANE (3.99.4) -------------------------------
    # tools/fixtures/update_rows_cases.json is ONE table of what the drawer must show for each case
    # read off the consoles and the real releases. tools/test_update_rows.py holds the page's own
    # lane to it; this holds the PC's. Each case becomes a catalogue item, a console that reports
    # exactly its facts, and an upstream answer; the companion's own _payloads_updates gives the
    # row, and the drawer's rule (the fixture's _README - phbUpsBuckets implements it) says where it
    # lands. The table is read here, not the page's test, so either side can change its harness.
    _ucp = os.path.join(HERE, "fixtures", "update_rows_cases.json")
    try:
        _UC = json.load(io.open(_ucp, encoding="utf-8"))
    except Exception as _e:
        _UC = {}
        ok(False, "the shared update-row cases can be read", repr(_e))
    _cases = _UC.get("cases") or []
    _ids = [c.get("id") for c in _cases]
    ok(len(_cases) >= 50 and len(set(_ids)) == len(_ids) and all(_ids),
       "the shared cases are there, each with its own id", "%d cases" % len(_cases))
    ok(all(c.get("lane") in ("pc", "console") and isinstance(c.get("item"), dict)
           and isinstance(c.get("release"), dict)
           and (c.get("expect") or {}).get("bucket") in ("rows", "unsure", "nowhere")
           and "have" in (c.get("expect") or {})
           and ((c.get("console") is None) == (c.get("lane") == "pc"))
           for c in _cases),
       "...every one with a lane, an item, a release and an expected bucket and have")
    ok(any(ln.startswith("THE DRAWER'S RULE") for ln in _UC.get("_README") or []),
       "...and the _README states the drawer's rule both lanes are bucketed by")

    # 3.99.5 (CONTRACT G2.6): the cases for consoles that report sha256s live under their own key,
    # so this 3.99.4 runner keeps reading `cases`. The table must hold what the contract lists;
    # the PC lane runs them once it reads api:2 answers (py-2) and the page once it does (page-2).
    _c95 = _UC.get("cases_3995") or []
    _i95 = [c.get("id") for c in _c95]
    ok(len(_c95) >= 12 and len(set(_i95)) == len(_i95) and not set(_i95) & set(_ids),
       "the 3.99.5 update-row cases are there, each with its own id", "%d" % len(_c95))
    ok(all(isinstance(c.get("item"), dict) and isinstance(c.get("release"), dict)
           and (c.get("expect") or {}).get("bucket") in ("rows", "unsure", "nowhere")
           and "have" in (c.get("expect") or {})
           and (c.get("answer") is None or isinstance(c["answer"], dict)) for c in _c95),
       "...each with an item, a raw console answer (or none), a release and an expected bucket")
    for _what, _pred in (
            ("a payload proven current by its sha",
             lambda c: c["item"].get("kind") == "payload" and c["expect"].get("have_from") == "bytes"
             and c["expect"]["bucket"] == "nowhere"),
            ("a same-length payload the sha says is not the release",
             lambda c: c["item"].get("same_size") and c["expect"]["bucket"] == "rows"
             and (c.get("answer") or {}).get("api") == 2),
            ("a same_size item a length must not prove (3.99.4 console)",
             lambda c: c["item"].get("same_size") and c.get("answer")
             and not c["answer"].get("api")),
            ("a package proven by its note's sha (ns)",
             lambda c: c["item"].get("shape") == "pkg" and c["expect"]["bucket"] == "nowhere"
             and any(t.get("ns") for t in ((c.get("answer") or {}).get("state") or {}).get("taken")
                     or [])),
            ("a moving tag re-published under the same name",
             lambda c: c["release"]["tag"] == c["expect"].get("have") and c["expect"]["bucket"] == "rows"),
            ("the folder-app bytes-differ row",
             lambda c: c["expect"].get("have_from") == "bytes-differ"),
            ("a folder row printed as this PC's",
             lambda c: (c.get("expect_page") or {}).get("prints") == "phb_on_pc"),
            ("a row whose pending sha is the release",
             lambda c: str((c.get("expect_page") or {}).get("prints") or "").startswith("q_next_")),
            ("RArch at an unchanged APP_VER, unproven: Send again, never current",
             lambda c: (c.get("expect_deliver") or {}).get("next") == "send-again"),
            ("RArch proven another build: reinstalled",
             lambda c: (c.get("expect_deliver") or {}).get("install_reinstall") == 1)):
        ok(any(_pred(c) for c in _c95), "the 3.99.5 cases cover %s" % _what)
    _cfp = os.path.join(HERE, "fixtures", "console_facts_cases.json")
    _r95 = __import__("subprocess").run([sys.executable, os.path.join(HERE, "test_console_facts.py"),
                                         "--fixture-only"], capture_output=True, text=True,
                                        timeout=120)
    ok(os.path.exists(_cfp) and _r95.returncode == 0,
       "the console-facts table is sound and covers CONTRACT G2.1 (test_console_facts "
       "--fixture-only)", (_r95.stdout or "")[-300:])

    def _has(pred):
        return any(pred(c) for c in _cases)

    _cn = lambda c: c.get("console") or {}                                        # noqa: E731
    for _what, _pred in (
            ("PSFlyCast (major.minor)",
             lambda c: c["item"].get("param_is_tag") == "major.minor"),
            ("PSP5 (true)", lambda c: c["item"].get("param_is_tag") is True),
            ("Resonance (a package)", lambda c: c["item"].get("title_id") == "DCST00001"),
            ("Itemzflow (own_numbers) with a note and a proof",
             lambda c: c["item"].get("own_numbers") and _cn(c).get("note")
             and c["expect"].get("have_from") == "release"),
            ("Itemzflow with a note and no proof",
             lambda c: c["item"].get("own_numbers") and _cn(c).get("note")
             and c["expect"].get("have_from") == "taken"),
            ("Itemzflow with no note and no proof",
             lambda c: c["item"].get("own_numbers") and c.get("console") is not None
             and not _cn(c).get("note") and c["expect"]["bucket"] == "unsure"),
            ("Itemzflow read off its own download page",
             lambda c: c["item"].get("own_numbers") and c["release"].get("lane") == "direct"),
            ("RetroArch 01.00 against v1.0.0-beta.1",
             lambda c: c["item"].get("title_id") == "PPSA99169"
             and c["release"]["tag"] == "v1.0.0-beta.1" and c["expect"]["have"] == "01.00"),
            ("RetroArch 01.00 against the v1.0.0 final, unsure",
             lambda c: c["item"].get("title_id") == "PPSA99169" and c["release"]["tag"] == "v1.0.0"
             and c["expect"]["have"] == "01.00" and c["expect"]["bucket"] == "unsure"),
            ("MihawkOS (shape zip)", lambda c: c["item"].get("shape") == "zip"
             and c["item"].get("title_id") == "PPSA99170"),
            ("PS4-Xplorer 02.08 against 2.07", lambda c: c["item"].get("title_id") == "LAPY20009"
             and c["release"]["tag"] == "2.07"),
            ("a payload replaced by Send under an old note",
             lambda c: c["item"].get("kind") == "payload" and _cn(c).get("note")
             and c["expect"].get("have_from") == "release"),
            ("the y2jb placed file", lambda c: bool(c["item"].get("place"))),
            ("a versionless folder copy", lambda c: c["item"].get("have") is True
             and not c["item"].get("version")),
            ("a copy ahead of the newest release", lambda c: c["expect"]["bucket"] == "nowhere"
             and c["expect"].get("app_version") == "" and "ahead" in c["id"]),
            # THE LANE THE APP USES WITHOUT A TOKEN: GitHub's own release page, no sizes at all.
            ("GitHub's release page (every asset's size 0, a digest)",
             lambda c: c["release"].get("lane") == "github" and c["release"].get("assets")
             and all(not a.get("size") for a in c["release"]["assets"])
             and any(a.get("digest") for a in c["release"]["assets"])),
            ("a versionless copy sent over a note, proven by the page's digest",
             lambda c: c["item"].get("kind") == "payload" and not c["item"].get("version")
             and _cn(c).get("note") and c["id"].endswith("-web")
             and c["expect"].get("have_from") == "release"),
            ("a payload at this PC's length with no checksum pair, under a note",
             lambda c: c["item"].get("kind") == "payload" and _cn(c).get("note")
             and (_cn(c).get("payload") or {}).get("size") == c["item"].get("size")
             and not any(a.get("digest") for a in c["release"]["assets"])
             and c["expect"].get("have_from") == "release"),
            # ...AND A VERSIONLESS ONE: its note answers ("taken"), so only `same_bytes` keeps it from
            # being held to the checksum alone - which, with no digest, offered it for ever.
            ("a versionless copy at this PC's length under a note, no checksum pair",
             lambda c: c["item"].get("kind") == "payload" and not c["item"].get("version")
             and _cn(c).get("note")
             and (_cn(c).get("payload") or {}).get("size") == c["item"].get("size")
             and not any(a.get("digest") for a in c["release"]["assets"])
             and c["expect"].get("have_from") == "release"),
            ("a payload at this PC's length whose checksum is not the release's",
             lambda c: c["item"].get("kind") == "payload" and c.get("console") is not None
             and (_cn(c).get("payload") or {}).get("size") == c["item"].get("size")
             and c["expect"]["bucket"] == "rows" and any(
                 a.get("size") == c["item"].get("size") for a in c["release"]["assets"]))):
        ok(_has(_pred), "the shared cases cover %s" % _what)
    ok(any(ln.find("WITHOUT A TOKEN") >= 0 and ln.find("SIZES") >= 0
           for ln in _UC.get("_README") or []),
       "...and the _README says a GitHub release read without a token carries no sizes")

    def _facts(c):
        _it, _c = c["item"], c.get("console")
        if _c is None:
            return None, None
        _tid = str(_it.get("title_id") or "").upper()
        _cst = {"live": set(), "have": {}, "have_v": {}, "taken": {}, "kept": {}, "version": ""}
        _pay = _c.get("payload")
        if _it.get("kind") == "payload":
            if _pay:
                _cst["have"][_pay["stem"]] = _pay["size"]
                if _c.get("note"):
                    _cst["have_v"][_pay["stem"]] = _c["note"]
        elif _c.get("note"):
            _cst["taken"][_tid] = _c["note"]
        _apps = None
        if _c.get("apps", True):
            _apps = []
            if _c.get("installed") is not None:
                _apps.append({"title_id": _tid, "app_ver": _c["installed"], "install_status": 0})
        return _cst, _apps

    def _drawer(u):
        """The drawer's rule from the fixture's _README - phbUpsBuckets' contract."""
        if u.get("newer"):
            return "rows"
        if u.get("error"):
            return "probs"
        if not u.get("why"):
            return "nowhere"
        _held = u.get("app_version") or u.get("have") or ""
        if u.get("why") == "cannot-compare" and u.get("app_version") and _held == u["app_version"]:
            return "unsure"
        if P.same_version(_held, u.get("tag")) or P.newer_than(_held, u.get("tag")):
            return "nowhere"
        return "unsure"

    def _rel(tag, name):
        return {"tag": tag, "url": "u", "published": "x", "assets": [{"name": name, "size": 1000}]}

    _pcrows = []
    _usaved = (_SU.payload_engine.live_catalog, _SU.payload_engine.sweep_upstreams,
               _SU.payload_engine.console_state, _SU.payload_engine.remember_version,
               _SU.payload_engine.running_exe, _SU.VERSION)
    # NO CONSOLE IS EVER TAUGHT FROM HERE (A9 posts to the console it read): the stand-in answers
    # carry shas this PC can name, and the address they came from is nobody's.
    _rec_saved = _SU.payload_engine.console_record
    _SU.payload_engine.console_record = lambda *a, **k: False
    try:
        _SU.payload_engine.remember_version = lambda *a, **k: True

        def _one(it, cst, apps, rel, q):
            _fl = {"c": _UB("c", it["platform"], "10.255.0.9", apps)}
            _sv = _ty.SimpleNamespace(cfg={}, fleet=_ty.SimpleNamespace(ids=lambda: list(_fl),
                                                                        bridge=_fl.get))
            _SU.payload_engine.live_catalog = lambda cfg, web: ({"items": [it]}, "sig")
            _SU.payload_engine.sweep_upstreams = lambda its, **kw: [dict(rel) for _i in its]
            _SU.payload_engine.console_state = lambda ip, timeout=6.0, **kw: cst
            _r = _SU._DetachedHandler(_sv)._payloads_updates(q)
            _doc = _r[0] if isinstance(_r, tuple) else _r
            return _doc, (_doc.get("items") or [None])[0]

        for _c in _cases:
            _cst, _apps = _facts(_c)
            _d, _row = _one(dict(_c["item"]), _cst, _apps,
                            dict(_c["release"], url="u", published="x"),
                            {"console": ["c"]} if _c["lane"] == "console" else {})
            _row = _row or {}
            _pcrows.append((_c, _row))
            _e = _c["expect"]
            _got = {"bucket": _drawer(_row), "have": _row.get("have"),
                    "have_from": _row.get("have_from"), "app_version": _row.get("app_version")}
            _bad = dict((k, (_e[k], _got[k])) for k in _e if _e[k] != _got.get(k))
            ok(not _bad and bool(_row) and (_c["lane"] == "pc" or _d.get("per_console") is True),
               "PC lane, shared case %s: %s -> %s" % (_c["id"], _c.get("what"), _e["bucket"]),
               "%r; row %r" % (_bad, {k: _row.get(k) for k in ("have", "tag", "why", "newer",
                                                               "app_version", "have_from")}))

        # 3.99.5 (CONTRACT G2.6, A7.L): THE LEGACY SECTION OF cases_3995, THROUGH THE SAME LANE NOW.
        # Each row is a 3.99.4 console's raw /api/payloads answer, parsed by the real console_state
        # (served in place of the network), so the drawer row this PC builds for an old console is
        # pinned before any api:2 parse exists - same_size included: ShadowMountPlus fix1 at fix2's
        # exact length must be offered fix2, which neither console_have's "bytes beat note" nor the
        # console-length proof may undo. The api:2 rows join once the PC lane reads api:2 (py-2).
        _real_cs = _usaved[2]

        def _parse(ans):
            _body = json.dumps(ans).encode("utf-8")

            class _Rsp(object):
                def read(self, *a):
                    return _body

                def __enter__(self):
                    return self

                def __exit__(self, *a):
                    return False
            _sv_open = P.urllib.request.urlopen
            P.urllib.request.urlopen = lambda *a, **k: _Rsp()
            try:
                return _real_cs("10.255.0.9")
            finally:
                P.urllib.request.urlopen = _sv_open

        _leg = [c for c in _c95 if c.get("answer") and not c["answer"].get("api")]
        ok(len(_leg) >= 5 and all(c.get("expect_con") for c in _leg)
           and {"same-size-legacy-length-no-proof", "legacy-ps4-goldhen-port"} <= {
               c["id"] for c in _leg},
           "the 3.99.5 table has its legacy section (A7.L), every row with the con it pins",
           repr(sorted(c["id"] for c in _leg)))
        # ...AND EVERY OTHER ROW OF THE TABLE NOW (py-2): the api:2 consoles, parsed by the same
        # console_state, and the console that never answered (its rows stay this PC's, "folder").
        _api2 = [c for c in _c95 if (c.get("answer") or {}).get("api") == 2]
        _never = [c for c in _c95 if c.get("answered") is False]
        ok(len(_api2) >= 10 and _never, "the 3.99.5 table runs its api:2 rows and a console that "
                                        "never answered through the PC lane",
           (len(_api2), len(_never)))
        for _c in _leg + _api2 + _never:
            _cst = _parse(_c["answer"]) if _c.get("answer") else None
            _it = dict(_c["item"])
            if (_c.get("pc") or {}).get("eboot_sha"):
                _it["eboot_sha"] = _c["pc"]["eboot_sha"]       # this PC's folder app's eboot.bin
            _d, _row = _one(_it, _cst, [dict(a) for a in _c.get("apps") or []],
                            dict(_c["release"], url="u", published="x"), {"console": ["c"]})
            _row = _row or {}
            _e = _c["expect"]
            _got = {"bucket": _drawer(_row), "have": _row.get("have"),
                    "have_from": _row.get("have_from"), "app_version": _row.get("app_version")}
            _bad = dict((k, (_e[k], _got[k])) for k in _e if _e[k] != _got.get(k))
            _ok_cst = (_cst is None) if _c.get("answered") is False else (_cst is not None)
            ok(_ok_cst and not _bad and bool(_row) and _d.get("per_console") is True,
               "PC lane, %s console, case %s -> %s" % (
                   "3.99.4" if _c in _leg else "silent" if _c in _never else "api:2",
                   _c["id"], _e["bucket"]),
               "%r; row %r" % (_bad, {k: _row.get(k) for k in ("have", "tag", "why", "newer",
                                                               "have_from")}))
            # A ROW WHOSE PENDING SHA IS THE RELEASE carries the pending block, so the drawer can
            # print what is left to do in place of an Update button (A8).
            _pp = str((_c.get("expect_page") or {}).get("prints") or "")
            if _pp.startswith("q_next_"):
                _dg = str(((_c["release"].get("assets") or [{}])[0]).get("digest") or "")
                _pd = _row.get("pending")
                # ...BY ITS DIGEST, OR - A RELEASE THAT STATES NONE (the -no-digest twin) - BY THE
                # NAME THE CONSOLE GIVES THE STAGED COPY, which is that release's tag.
                ok(isinstance(_pd, dict) and _row.get("pending_release") is True
                   and (("sha256:" + str(_pd.get("sha")) == _dg) if _dg else
                        P.same_version(str(_pd.get("v") or ""), _c["release"]["tag"])),
                   "PC lane, case %s: the row carries the pending copy that IS the release"
                   % _c["id"], repr((_row.get("pending_release"), _pd)))
        # ...and console_have itself: the length names a same_size project for nobody.
        _smp_l = {"kind": "payload", "platform": "PS5", "file": "shadowmountplus.elf",
                  "version": "1.7beta6-fix2", "size": 2517224, "have": True}
        _cst_l = {"have": {"shadowmountplus": 2517224}, "have_v": {"shadowmountplus": "1.7beta6-fix1"}}
        _ch_s = P.console_have(dict(_smp_l, same_size=True), "PS5", _cst_l, [])
        _ch_n = P.console_have(_smp_l, "PS5", _cst_l, [])
        ok((_ch_s.get("have"), _ch_s.get("from"), _ch_s.get("bytes")) == ("1.7beta6-fix1", "taken",
                                                                          False)
           and (_ch_n.get("have"), _ch_n.get("from"), _ch_n.get("bytes")) == ("1.7beta6-fix2",
                                                                              "folder", True),
           "console_have: this PC's length is this PC's bytes - unless the project is same_size, "
           "where the console's note answers", repr((_ch_s, _ch_n)))

        # A CONSOLE ROW'S app_version IS THAT CONSOLE'S. The folder holds an Itemzflow-like package
        # whose own number is 9.99; the console runs the release it took, v1.14.
        _iz = {"id": "itemz", "title": "Itemzflow", "kind": "homebrew", "platform": "PS4",
               "shape": "pkg", "ext": ".pkg", "title_id": "ITEM00001", "repo": "x/itemz",
               "have": True, "version": "9.99", "app_version": "9.99", "size": 7}
        _d, _row = _one(_iz, {"have": {}, "have_v": {}, "taken": {"ITEM00001": "v1.14"}},
                        [{"title_id": "ITEM00001", "app_ver": "1.14", "install_status": 0}],
                        _rel("v1.15", "Itemzflow-v1.15.pkg"), {"console": ["c"]})
        ok((_row or {}).get("have_from") == "taken" and (_row or {}).get("app_version") == "",
           "a console row never carries this PC's own number as the app's version",
           repr(_row)[:300])
        # ...nor does the folder's row: 9.99 is its `have`, ranked against v1.15 and found ahead.
        _d, _row = _one(_iz, None, None, _rel("v1.15", "Itemzflow-v1.15.pkg"), {})
        ok((_row or {}).get("app_version") == "" and (_row or {}).get("have") == "9.99"
           and (_row or {}).get("newer") is False and _drawer(_row or {}) == "nowhere",
           "...and the folder's row, whose 9.99 was ranked and is ahead, offers no downgrade",
           repr(_row)[:300])

        # OUR OWN ROW, PER CONSOLE, IS THAT CONSOLE'S. A console already on the newest ELF was drawn
        # "3.99.4 -> v3.99.4" with an Update button because THIS PC's exe was behind; the exe's own
        # update is the banner's business (update_ready). Without ?console= the row still answers
        # for the app doing the asking.
        _ours = {"id": "pkg-mutant-shop", "kind": "payload", "platform": "PS5", "shape": "elf",
                 "file": "PKG-MUTANT-SHOP.elf", "ours": True, "title": "PKG MUTANT SHOP",
                 "repo": "XavyProd-Git/pkg-mutant-shop", "asset": "pkg-mutant-shop", "have": True,
                 "version": "3.99.4", "version_from": "file", "size": 50, "sha256": "33" * 32}
        _SU.payload_engine.running_exe = lambda: r"C:\x\PKG-MUTANT-SHOP.exe"
        _SU.VERSION = "3.99.3"
        _orel = {"tag": "v3.99.4", "url": "u", "published": "x",
                 "assets": [{"name": "PKG-MUTANT-SHOP.elf", "size": 51, "digest": ""}]}
        _d, _row = _one(_ours, {"have": {}, "have_v": {}, "taken": {}, "version": "3.99.4"}, [],
                        _orel, {"console": ["c"]})
        _row = _row or {}
        ok(_row.get("newer") is False and _row.get("app_newer") is True
           and _row.get("app_have") == "3.99.3" and _row.get("have") == "3.99.4",
           "per console, our row is current for a console on the newest ELF - this PC's exe being "
           "behind stays in app_have/app_newer", repr({k: _row.get(k) for k in
                                                       ("have", "newer", "app_have", "app_newer")}))
        _d, _row = _one(_ours, {"have": {}, "have_v": {}, "taken": {}, "version": "3.99.3"}, [],
                        _orel, {"console": ["c"]})
        ok((_row or {}).get("newer") is True, "...and offered to a console that runs an older one",
           repr(_row)[:200])
        _d, _row = _one(_ours, None, None, _orel, {})
        ok((_row or {}).get("newer") is True and (_row or {}).get("app_newer") is True,
           "...while without ?console= the row is offered when this PC's exe is behind",
           repr(_row)[:200])

        # A CONSOLE WHOSE PLATFORM CANNOT BE TOLD gets the folder's answer, saying so - not
        # "for that console, nothing", which reads as "nothing to update".
        class _Blind(_UB):
            def is_ps4(self):
                raise IOError("no answer")

        _fl2 = {"c": _Blind("c", "PS5", "10.255.0.9", [])}
        _sv2 = _ty.SimpleNamespace(cfg={}, fleet=_ty.SimpleNamespace(ids=lambda: list(_fl2),
                                                                     bridge=_fl2.get))
        _SU.payload_engine.live_catalog = lambda cfg, web: ({"items": [_iz]}, "sig")
        _SU.payload_engine.sweep_upstreams = (
            lambda its, **kw: [_rel("v1.15", "Itemzflow-v1.15.pkg") for _i in its])
        _r = _SU._DetachedHandler(_sv2)._payloads_updates({"console": ["c"]})
        _doc = _r[0] if isinstance(_r, tuple) else _r
        ok(_doc.get("per_console") is False and _doc.get("console") == ""
           and len(_doc.get("items") or []) == 1,
           "a console whose platform cannot be told is answered as the folder, and says so",
           repr({k: _doc.get(k) for k in ("console", "per_console", "platform")}))
    finally:
        (_SU.payload_engine.live_catalog, _SU.payload_engine.sweep_upstreams,
         _SU.payload_engine.console_state, _SU.payload_engine.remember_version,
         _SU.payload_engine.running_exe, _SU.VERSION) = _usaved
        _SU.payload_engine.console_record = _rec_saved

    # THE PAGE'S OWN DRAWER, ON THE PC'S ROWS. The PC-served drawer is phbUpsBuckets over exactly
    # these rows, so the page's real function buckets each one too and must agree with the rule -
    # except the cases that wait for the page to test an app's own number BEFORE "the same release"
    # (page_side of 3.99.4: RetroArch's 01.00 is not v1.0.0). Those are listed, not hidden, each
    # with the bucket today's page gives it: the rule's bucket or that one, and nothing else.
    # 3.99.4: the page tests an app's own number first now, so nothing waits on it any more. Kept as
    # the place to list a case honestly if the page ever has to trail the PC lane again.
    _PAGE_PENDING = {}
    ok(set(_PAGE_PENDING) <= set(_ids), "every case waiting on the page is in the shared table",
       sorted(set(_PAGE_PENDING) - set(_ids)))
    _tsrc = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()

    def _pgfn(name):
        at = _tsrc.find("function %s(" % name)
        if at < 0:
            return ""
        d, j = 0, _tsrc.index("{", at)
        for k in range(j, len(_tsrc)):
            if _tsrc[k] == "{":
                d += 1
            elif _tsrc[k] == "}":
                d -= 1
                if d == 0:
                    return _tsrc[at:k + 1]
        return ""

    _tfn = [_pgfn(f) for f in ("phbUpsBuckets", "phbVerSame", "phbNewer")]
    ok(all(_tfn), "the page's drawer can be lifted out of it")
    import tempfile as _tmpT
    import subprocess as _subT
    _fT = _tmpT.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fT.write("\n".join(_tfn) + "\nvar X=" + json.dumps([r for _c, r in _pcrows]) + ";\n"
              "console.log(JSON.stringify(X.map(function(r){ var w=phbUpsBuckets([r],r.platform);\n"
              "  return w.rows.length?'rows':w.probs.length?'probs':w.unsure.length?'unsure':"
              "'nowhere'; })));\n")
    _fT.close()
    try:
        _rT = _subT.run(["node", _fT.name], capture_output=True, text=True, timeout=90)
    finally:
        os.unlink(_fT.name)
    ok(_rT.returncode == 0, "the page's drawer runs clean on the PC's rows", (_rT.stderr or "")[:300])
    if _rT.returncode == 0:
        _gT = json.loads(_rT.stdout)
        ok(len(_gT) == len(_pcrows), "...every PC row was bucketed by it")
        _waiting = []
        for (_c, _row), _b in zip(_pcrows, _gT):
            if _c["id"] in _PAGE_PENDING:
                ok(_b in (_drawer(_row), _PAGE_PENDING[_c["id"]]),
                   "the page's drawer puts the PC's row for %s where the rule does (%s) or where "
                   "it does today (%s)" % (_c["id"], _drawer(_row), _PAGE_PENDING[_c["id"]]),
                   "the page says %r" % _b)
                if _b != _drawer(_row):
                    _waiting.append(_c["id"])
                continue
            ok(_b == _drawer(_row),
               "the page's drawer puts the PC's row for %s where the rule does (%s)"
               % (_c["id"], _drawer(_row)), "the page says %r" % _b)
        if _waiting:
            print("  (page_side, not yet in web/index.html: phbUpsBuckets ranks an app's own number "
                  "as \"the same release\" for %s)" % ", ".join(sorted(_waiting)))

    # ---- THE EMBEDDED PAYLOADS' VERSIONS (tools/sync_payload_bins.py -> payload_versions.h) -----
    sys.path.insert(0, HERE)
    import sync_payload_bins as _SPB
    # THREE TABLES SINCE 3.99.5 (CONTRACT F4): the bundle's versions WITH their sha256, the
    # versions every proven sha256 names, and the restart policy the console applies by itself.
    def _hblock(txt, name):
        """The row lines of one table of a generated header."""
        at = (txt or "").find(" %s[]" % name)
        if at < 0:
            return []
        body = txt[txt.index("{", txt.index("=", at)) + 1:]
        return [ln.strip() for ln in body[:body.index("\n};")].split("\n") if ln.strip()]

    _HV, _HK, _HP = {}, {}, {}
    for _plat in ("PS5", "PS4"):
        _txt = _SPB.versions_header(_plat)
        ok(bool(_txt), "the %s versions header can be generated" % _plat)
        _lines = (_txt or "").split("\n")
        ok(_lines[0] == "/* generated by tools/sync_payload_bins.py from the catalogue - do not "
                        "edit */"
           and "static const struct { const char *file; const char *version; const char *sha256; "
               "} PAYLOAD_VERSIONS[] = {" in _lines
           and "static const struct { const char *stem; const char *sha256; const char *version; "
               "} PAYLOAD_KNOWN[] __attribute__((unused)) = {" in _lines
           and "static const struct { const char *stem; const char *proc; unsigned char "
               "jailbreak, helper, game_guard; char on_update; } PAYLOAD_POLICY[] "
               "__attribute__((unused)) = {" in _lines
           and all("#define %s_COUNT ((int)(sizeof(%s)/sizeof(%s[0])))" % (t, t, t) in _lines
                   for t in ("PAYLOAD_VERSIONS", "PAYLOAD_KNOWN", "PAYLOAD_POLICY")),
           "...in exactly the form both ELFs include (three tables, three counts)",
           repr(_lines[:3]))
        try:
            _disk = io.open(_SPB.VERSIONS_H[_plat], encoding="utf-8", newline="").read()
        except Exception:
            _disk = None
        ok(_disk == _txt, "the %s payload_versions.h on disk is what the catalogue says" % _plat)
        _bf = [f for f, _r in (_SPB.bundle_rows(_plat) or [])]
        _vf = [re.match(r'\{ "([^"]+)", "([^"]*)", "([0-9a-f]{64})" \},$', ln)
               for ln in _hblock(_txt, "PAYLOAD_VERSIONS")]
        ok(_vf and all(_vf), "...each PAYLOAD_VERSIONS row is {file, version, sha256}",
           repr(_hblock(_txt, "PAYLOAD_VERSIONS"))[:300])
        _HV[_plat] = dict((m.group(1), (m.group(2), m.group(3))) for m in _vf if m)
        ok(sorted(_HV[_plat]) == sorted(f for f in set(_bf) if f not in _SPB.OWN_PARTS),
           "...one for every bundle row the %s carries but our own installer" % _plat,
           repr(sorted(_HV[_plat])))
        _odir = os.path.dirname(_SPB.BUNDLE[_plat])
        for _f, _rel in (_SPB.bundle_rows(_plat) or []):
            if _f in _HV[_plat]:
                ok(_HV[_plat][_f][1] == _SPB.sha(os.path.join(_odir, _rel.replace("/", os.sep))),
                   "...with the sha256 of the very bytes the %s build embeds for %s" % (_plat, _f))
        _kf = [re.match(r'\{ "([^"]+)", "([0-9a-f]{64})", "([^"]+)" \},$', ln)
               for ln in _hblock(_txt, "PAYLOAD_KNOWN")]
        ok(_kf and all(_kf), "...each PAYLOAD_KNOWN row is {stem, sha256, version}")
        _HK[_plat] = dict((m.group(2), (m.group(1), m.group(3))) for m in _kf if m)
        ok(len(_HK[_plat]) == len(_kf), "...one row per sha256 in the %s table" % _plat)
        # ONE NAME PER SHA (CONTRACT A3: two copies with the same sha carry the same version). A
        # bundle row is named in PAYLOAD_KNOWN by exactly its PAYLOAD_VERSIONS string, and that
        # string is the release known-versions.json proves for those bytes whenever it proves one.
        _kvb = json.load(io.open(os.path.join(ROOT, "assets", "payloads", "known-versions.json"),
                                 encoding="utf-8")).get("versions") or {}
        for _f, (_v, _h) in _HV[_plat].items():
            if _v:
                ok(_HK[_plat].get(_h, ("", ""))[1] == _v,
                   "...and every named bundle row is in PAYLOAD_KNOWN under the same name (%s %s: "
                   "%r / %r)" % (_plat, _f, _v, _HK[_plat].get(_h, ("", ""))[1]))
            if (_kvb.get(_h) or {}).get("version"):
                ok(_v == _kvb[_h]["version"],
                   "...named as known-versions.json names its bytes (%s %s)" % (_plat, _f),
                   "%r / %r" % (_v, _kvb[_h]["version"]))
        _pf = [re.match(r'\{ "([^"]+)", "([^"]*)", ([01]), ([01]), ([01]), \'([rsm])\' \},$', ln)
               for ln in _hblock(_txt, "PAYLOAD_POLICY")]
        ok(_pf and all(_pf), "...each PAYLOAD_POLICY row is {stem, proc, jb, helper, guard, r|s|m}",
           repr(_hblock(_txt, "PAYLOAD_POLICY"))[:300])
        _HP[_plat] = dict((m.group(1), (m.group(2), int(m.group(3)), int(m.group(4)),
                                        int(m.group(5)), m.group(6))) for m in _pf if m)
    _v5 = dict((f, v) for f, (v, _h) in _HV.get("PS5", {}).items())
    ok(_v5.get("ps4mount.elf") and _v5.get("onionhen.elf") and "pms-installer.elf" not in _v5,
       "every third-party payload the PS5 carries has its version; our own installer has no row",
       repr(_v5))

    # PAYLOAD_KNOWN NAMES WHAT A CONSOLE HOLDS WITH NO NOTE. The measured cases: the PS5's
    # Payload Manager slot of PS4Mount is v0.5.1 (23ef9969) and its OnionHEN slot v0.0.12
    # (a5c8dafe) - both named only by the release digests --learn reads (CONTRACT F4, A9).
    _k5 = _HK.get("PS5", {})
    _k5p = dict((h[:8], v) for h, v in _k5.items())
    ok(_k5p.get("23ef9969") == ("ps4mount", "v0.5.1")
       and _k5p.get("a5c8dafe") == ("onionhen", "v0.0.12"),
       "the PS5 table names the measured PS4Mount v0.5.1 and OnionHEN v0.0.12 slots",
       repr([(h, v) for h, v in _k5p.items() if h in ("23ef9969", "a5c8dafe")]))
    _kvall = json.load(io.open(os.path.join(ROOT, "assets", "payloads", "known-versions.json"),
                               encoding="utf-8")).get("versions") or {}
    for _h, _rec in _kvall.items():
        if (str(_rec.get("asset") or "").lower().endswith(".elf")
                and "pkg-mutant-shop" not in str(_rec.get("from") or "").lower()):
            ok(_h in _HK.get("PS5", {}) or _h in _HK.get("PS4", {}),
               "every payload and helper version known-versions.json proves reaches a console "
               "table", "%s %s" % (_h[:12], _rec.get("asset")))
    ok(not [h for t in _HK.values() for h, (_s, _v) in t.items()
            if "pkg-mutant-shop" in str((_kvall.get(h) or {}).get("from") or "").lower()],
       "...and none of our own builds: ours is named by the version string inside it")
    ok(not [h for h, _x in _HK.get("PS4", {}).items()
            if str((_kvall.get(h) or {}).get("asset") or "").lower().endswith("-ps5.elf")]
       and not [h for h, _x in _HK.get("PS5", {}).items()
                if str((_kvall.get(h) or {}).get("asset") or "").lower().endswith("-ps4.elf")],
       "...and an asset that names one console goes to that console's table only")

    # PAYLOAD_POLICY IS THE CATALOGUE'S RESTART RULE, DERIVED HERE A SECOND WAY. The console has no
    # catalogue, so this table is all it knows about which stem is a HEN, a helper or OmniPad.
    for _plat in ("PS5", "PS4"):
        _want = {}
        for _i in items:
            if _i["kind"] != "payload" or _i["platform"] != _plat or _i.get("shape") == "file":
                continue
            _st = P.proc_stem(_i.get("file") or (str(_i.get("asset") or "") + ".elf"))
            _jb = 1 if _i.get("layer") == "jailbreak" else 0
            _ou = ("s" if _jb else (str(_i.get("on_update") or "")[:1] or
                                    ("s" if _i.get("ours") else "r")))
            _want[_st] = (str(_i.get("proc") or ""), _jb, 0, 1 if _i.get("game_guard") else 0, _ou)
        for _i in items:
            if _i["kind"] != "homebrew" or _i["platform"] != _plat:
                continue
            for _x in _i.get("extras") or []:
                if str(_x.get("ext") or "").lower() == ".elf" and not _x.get("place"):
                    _st = P.proc_stem(str(_x.get("stem") or _x.get("asset") or "") + ".elf")
                    _want[_st] = (str(_x.get("proc") or ""), 0, 1, 0, "s")
        ok(_HP.get(_plat) == _want,
           "the %s PAYLOAD_POLICY table is the catalogue's restart rule, row for row" % _plat,
           repr(sorted(set(_HP.get(_plat, {}).items()) ^ set(_want.items())))[:400])
    _p5 = _HP.get("PS5", {})
    ok(_p5.get("omnipad", ("",))[-1] == "m" and _p5.get("kstuff", ("",))[-1] == "s"
       and _p5.get("shadowmountplus") == ("", 0, 0, 1, "r")
       and _p5.get("xpsemu-helper") == ("", 0, 1, 0, "s")
       and _p5.get("ps4mount", ("",))[-1] == "m"
       and _p5.get("pldmgr", ("",))[-1] == "s" and _p5.get("pkg-mutant-shop", ("",))[-1] == "s",
       "...OmniPad and ps4mount manual, kstuff staged, ShadowMountPlus guarded, XPSemu's helper a helper",
       repr({k: _p5.get(k) for k in ("omnipad", "kstuff", "shadowmountplus", "xpsemu-helper")}))
    ok(set(_p5) | set(_HP.get("PS4", {})) >= set(P.GAME_GUARD)
       and all(v[3] == (1 if k in P.GAME_GUARD else 0)
               for t in _HP.values() for k, v in t.items()),
       "...and the game guard is set on exactly the game-guard set, on both consoles")

    # NOT FROM THE BUILD MACHINE'S FOLDER ALONE. The bundled payloads are not offered (`catalog`
    # unset), so the generated catalogue lists them only when the folder it was built from held
    # them: a PC missing kstuff would ship a PS5 with no PAYLOAD_POLICY row for it (never
    # restarted, "not-in-catalogue") and stop learning its releases, with every other gate green.
    # Built from a catalogue that holds NONE of the scanned payloads - only what is offered - every
    # table must come out exactly the same.
    _thin = [i for i in items if not (i["kind"] == "payload" and not i.get("offer"))]
    ok(len(_thin) < len(items) and any(i["kind"] == "payload" for i in _thin),
       "a catalogue without the folder's payloads can be made for this check")
    for _plat in ("PS5", "PS4"):
        ok(_SPB.policy_rows(_plat, _thin) == _SPB.policy_rows(_plat, items),
           "the %s PAYLOAD_POLICY does not depend on which payloads the build folder holds" % _plat,
           repr(sorted(set(_SPB.policy_rows(_plat, items)) - set(_SPB.policy_rows(_plat, _thin)))))
        ok(_SPB.version_rows(_plat, _thin) == _SPB.version_rows(_plat, items),
           "...nor its PAYLOAD_VERSIONS", repr(_SPB.version_rows(_plat, _thin))[:300])
        ok(_SPB.known_rows(_plat, _thin) == _SPB.known_rows(_plat, items),
           "...nor its PAYLOAD_KNOWN",
           repr(sorted(set(_SPB.known_rows(_plat, items)) ^ set(_SPB.known_rows(_plat, _thin))))[:300])
    ok(_SPB.learn_targets(_thin) == _SPB.learn_targets(items),
       "...and --learn asks the same repos for the same stems either way",
       repr(sorted(set(_SPB.learn_targets(items)) ^ set(_SPB.learn_targets(_thin)))))
    _p5t = dict((r[0], r) for r in _SPB.policy_rows("PS5", _thin))
    ok(all(s in _p5t for s in ("ftpsrv", "nanodns", "kstuff", "shadowmountplus", "pldmgr",
                               "onionhen", "webkit-autoloader-installer", "ps4mount",
                               "pkg-mutant-shop")),
       "...every payload the PS5 build embeds, and ours, has its row from curated.json alone",
       repr(sorted(_p5t)))

    # --learn READS RELEASES, NEVER RENAMES BYTES (offline: a release list it is handed).
    _kvl = {"aa" * 32: {"version": "v0.1", "from": "x/y", "asset": "a.elf"}}
    _rels = [{"tag_name": "v2", "assets": [
                 {"name": "foo-ps5.elf", "digest": "sha256:" + "bb" * 32},
                 {"name": "foo.elf.sha256", "digest": "sha256:" + "cc" * 32},
                 {"name": "Foo-v2.elf", "digest": "sha256:" + "aa" * 32},
                 {"name": "bar.elf", "digest": "sha256:" + "dd" * 32},
                 {"name": "MyHelper.elf", "digest": "sha256:" + "ee" * 32},
                 {"name": "foo.elf", "digest": ""}]},
             {"tag_name": "v3", "draft": True, "assets": [
                 {"name": "foo.elf", "digest": "sha256:" + "ff" * 32}]}]
    _add = _SPB.learn_from_releases("x/foo", _rels, {"stems": {"foo"}, "needles": {"myhelper"}},
                                    _kvl)
    ok(sorted(h[:2] for h, _r in _add) == ["bb", "ee"]
       and _kvl["aa" * 32]["version"] == "v0.1" and _kvl["bb" * 32]["version"] == "v2"
       and _kvl["bb" * 32] == {"version": "v2", "from": "x/foo", "asset": "foo-ps5.elf"},
       "--learn records a matching ELF by its digest, by stem or helper needle, and never "
       "replaces a sha, a checksum file, a draft or an asset with no digest",
       repr(_add))
    _tg = _SPB.learn_targets(items)
    ok(not [r for r in _tg if "pkg-mutant-shop" in r.lower()]
       and "itsPLK/ps5-y2jb-autoloader" not in _tg and "PS5Dev/Byepervisor-Reborn" not in _tg
       and "ps5sxhelper" in (_tg.get("Swordpdf/PS5SX2") or {}).get("needles", set())
       and "omnipad" in (_tg.get("diegobarbosaa/OmniPad-PS5") or {}).get("stems", set()),
       "...it asks every payload and helper repo but ours, a placed file and a source-only one",
       repr(sorted(_tg))[:300])
    _wdh = _tmpP.mkdtemp(prefix="pms-pv-")
    _hsaved = dict(_SPB.VERSIONS_H)
    try:
        for _plat in ("PS5", "PS4"):
            _SPB.VERSIONS_H[_plat] = os.path.join(_wdh, _plat + ".h")
            io.open(_SPB.VERSIONS_H[_plat], "w", encoding="utf-8", newline="\n").write(
                _SPB.versions_header(_plat))
        ok(_SPB.sync_headers(True) == [], "the drift check passes on a header that matches")
        io.open(_SPB.VERSIONS_H["PS4"], "w", encoding="utf-8", newline="\n").write(
            _SPB.versions_header("PS4").replace("1.16-ng-stable", "1.15"))
        ok(_SPB.sync_headers(True) == [os.path.relpath(_SPB.VERSIONS_H["PS4"], _SPB.ROOT)],
           "...and fails on one that does not", repr(_SPB.sync_headers(True)))
        # A payload the owner keeps that no bundle carries is not copied into the repo.
        _src = os.path.join(_wdh, "src")
        for _rel, _txt2 in ((("PS4", "ftpsrv", "ftpsrv-ps4.elf"), "220-Welcome to ftpsrv"),
                            (("PS4", "PS4Mount PS4", "ps4mount-ps4.elf"), "<PS4 IP>:8770")):
            _p = os.path.join(_src, "Payloads", *_rel)
            os.makedirs(os.path.dirname(_p), exist_ok=True)
            io.open(_p, "wb").write(b"\x7fELF" + _txt2.encode())
        _w, _sk = _SPB.wanted(_src)
        ok([(_a, _b) for _a, _b, _c in _w] == [("PS4", "ftpsrv.elf")]
           and _sk == ["PS4/ps4mount-ps4.elf"],
           "only what a bundle header embeds is copied; the rest is named and left alone",
           repr((_w, _sk)))
    finally:
        _SPB.VERSIONS_H.update(_hsaved)
        _shP.rmtree(_wdh, ignore_errors=True)

    # ---- IDENTITY COMES FROM THE FILE, NOT ITS NAME --------------------------------------------
    # The owner renames things and said so. A payload called anything at all must keep its port,
    # its upstream and its jailbreak warning, and a version we can read from inside beats one
    # guessed from a filename.
    byc = [i for i in items if i["kind"] == "payload" and i.get("identified_by") == "content"]
    ok(len(byc) >= 7, "payloads are identified by what is inside them", "%d of them" % len(byc))
    for i in items:
        # A HELPER IS NOT RECOGNISED BY CONTENT BECAUSE THERE IS NOTHING TO RECOGNISE IT BY. This
        # rule is about the payloads the project curates: each has a marker recorded for it, so a
        # renamed file keeps its port, its upstream and its jailbreak warning. A helper ELF shipped
        # beside an emulator has no marker, no curated entry and no upstream - identifying it by
        # anything other than the folder it was downloaded into would mean matching it against
        # some other project's marker, which is worse than saying "folder".
        # ...AND AN OFFER HAS NO FILE TO LOOK INSIDE YET, while a placed file is not a binary at
        # all - it is recognised by the name and type its entry describes. Both say so in their
        # own fields (`offer`, shape "file") rather than being left out of the catalogue.
        if (i["kind"] == "payload" and not i.get("ours") and not i.get("helper_for")
                and not i.get("offer") and i.get("shape") != "file"):
            ok(i.get("identified_by") == "content",
               "every third-party payload is recognised by content", i["id"])
        # ...AND A PROJECT THAT PUBLISHES NO BINARY HAS NOTHING TO CARRY A MARKER. A marker is a
        # string read out of the file, so it can only be written down once there is a file to read
        # it out of: an entry marked source_only is listed precisely because there is none. Those
        # are matched by their folder, which is the same fallback the scan uses for anything it
        # has never seen - and the entry says so in its own note_key.
        if (i["kind"] == "payload" and i.get("offer") and i.get("shape") == "elf"
                and not i.get("source_only")):
            ok(bool(i.get("marker")),
               "an offered payload carries the marker it will be recognised by once it is here",
               i["id"])
    # THE VALUE IS NOT THE INVARIANT - the update button exists to change it, and pinning "0.5.0"
    # here meant a successful update turned this test red. What must hold is that these three are
    # read OUT OF THE BINARY and look like versions.
    import re as _re
    for want in ("kstuff", "pldmgr", "webkit-autoloader-installer"):
        hit = [i for i in items if i["id"] == want]
        ok(bool(hit), "%s is in the catalogue" % want)
        if not hit:
            continue
        ok(hit[0].get("version_from") == "file",
           "%s's version comes from inside the file" % want, hit[0].get("version_from"))
        ok(bool(_re.match(r"^\d+\.\d+", str(hit[0].get("version") or ""))),
           "...and reads like a version", hit[0].get("version"))

    # ---- THREE IMPLEMENTATIONS OF "SAME PAYLOAD" MUST AGREE -------------------------------------
    # The PC (payloads.proc_stem), the page (phbStem) and both consoles (pm_stem / p4_stem) each
    # reduce a filename to a comparable stem, and they must produce the same answer or the panel
    # reports a live payload as stopped. Observed exactly that way: the bundled copies were renamed
    # to stable ids and three running payloads went grey because only two of the three knew.
    web = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    ok("function phbStem(" in web, "the page has a stem function")
    for src, fn in ((os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), "pm_stem"),
                    (os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"), "p4_stem")):
        txt = io.open(src, encoding="utf-8").read()
        ok(("static void %s(" % fn) in txt, "%s exists in %s" % (fn, os.path.basename(src)))
        ok(("%s(want, wstem" % fn) in txt,
           "...and the load route matches with it, not with strcmp on the filename")
    for name, want in (("ftpsrv-ps5.elf", "ftpsrv"), ("ftpsrv.elf", "ftpsrv"),
                       ("pldmgr_v0.5.2.elf", "pldmgr"), ("pldmgr.elf", "pldmgr"),
                       ("webkit-autoloader-installer_v0.5.1.elf", "webkit-autoloader-installer"),
                       ("webkit-autoloader-installer.elf", "webkit-autoloader-installer"),
                       # 3.99.5 (CONTRACT E8): the rule is a fixpoint. One pass left OmniPad's
                       # published OmniPad-PS5-1.0.4.elf as "omnipad-ps5" while its offer and the
                       # console lane's copy were "omnipad".
                       ("x-1.7beta7.elf", "x"), ("x_v0.6.1b.elf", "x"),
                       ("OmniPad-PS5-1.0.4.elf", "omnipad"), ("omnipad-ps5.elf", "omnipad"),
                       ("OmniPad-PS5.elf", "omnipad"), ("x-PS4-0.7.0.elf", "x")):
        ok(P.proc_stem(name) == want, "the PC reduces %s correctly" % name, P.proc_stem(name))
    _names = set()
    for _i in items:
        for _nm in (_i.get("file"), (str(_i["asset"]) + ".elf") if _i.get("asset") else ""):
            if _nm:
                _names.add(_nm)
        for _x in _i.get("extras") or []:
            if _x.get("asset"):
                _names.add(str(_x["asset"]) + ".elf")
    _notfix = [x for x in sorted(_names) if P.proc_stem(P.proc_stem(x) + ".elf") != P.proc_stem(x)]
    ok(len(_names) > 30 and not _notfix,
       "stem(stem(x) + '.elf') == stem(x) for every catalogue file and asset name", repr(_notfix))
    ok(len({P.item_stem({"asset": "OmniPad-PS5"}), P.proc_stem("OmniPad-PS5-1.0.4.elf"),
            P.proc_stem("omnipad-ps5.elf")}) == 1,
       "OmniPad's offer, its published file and the console lane's copy are one stem")

    # ---- ONE LIST, EVERY HOME (3.99.5, CONTRACT "Words") ---------------------------------------
    # The NEVER set (never staged at boot, never restarted), the game-guard set and GoldHEN's own
    # ports decide what a console may do to a running payload. Each is written out literally in
    # the companion, the page and the console header, and a list that differs in one home is a
    # restart one lane refuses and another performs. A home that has not got the list yet is named.
    _pms_keep = os.path.join(ROOT, "shared", "pms_keep.h")
    _keep_txt = io.open(_pms_keep, encoding="utf-8").read() if os.path.exists(_pms_keep) else ""
    _page_txt = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _c4_txt = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"),
                      encoding="utf-8").read()

    def _c_list(txt, name):
        m = re.search(r"\b%s\s*\[\s*\]\s*=\s*\{([^}]*)\}" % re.escape(name), txt)
        if not m:
            return None
        body = m.group(1)
        strs = re.findall(r'"([^"]*)"', body)
        return tuple(strs) if strs else tuple(int(x) for x in re.findall(r"\b\d+\b", body))

    def _js_list(txt, name):
        m = re.search(r"\bvar\s+%s\s*=\s*\[([^\]]*)\]" % re.escape(name), txt)
        if not m:
            return None
        body = m.group(1)
        strs = re.findall(r'"([^"]*)"', body)
        return tuple(strs) if strs else tuple(int(x) for x in re.findall(r"\b\d+\b", body))

    ok(P.NEVER_AUTO == ("pldmgr", "pms-installer", "pkg-mutant-shop", "kstuff", "onionhen",
                        "hyperhen", "webkit-autoloader-installer", "ps5-linux-loader",
                        "byepervisor", "byepervisor-reborn", "byepervisor_reborn", "etahen")
       and P.GAME_GUARD == ("shadowmountplus", "ps4mount", "nanodns")
       and P.P4_GOLDHEN_PORTS == (2121, 1337),
       "the companion carries the contract's three literal lists",
       repr((P.NEVER_AUTO, P.GAME_GUARD, P.P4_GOLDHEN_PORTS)))
    ok(bool(_keep_txt), "shared/pms_keep.h is there, and it is the console's home of the lists")
    _waiting = []
    for _plist, _homes in ((P.NEVER_AUTO, (("shared/pms_keep.h", _keep_txt, _c_list,
                                            "PMS_NEVER_AUTO", True),
                                           ("web/index.html", _page_txt, _js_list,
                                            "PHB_NEVER_AUTO", True))),
                           (P.GAME_GUARD, (("shared/pms_keep.h", _keep_txt, _c_list,
                                            "PMS_GAME_GUARD", True),
                                           ("web/index.html", _page_txt, _js_list,
                                            "PHB_GAME_GUARD", True))),
                           # server_ps4.c's list is ps4-c-2's (wave 2): named until it lands.
                           (P.P4_GOLDHEN_PORTS, (("web/index.html", _page_txt, _js_list,
                                                  "PHB_GOLDHEN_PORTS", True),
                                                 ("server_ps4.c", _c4_txt, _c_list,
                                                  "P4_GOLDHEN_PORTS", False)))):
        for _hname, _htxt, _hfn, _var, _required in _homes:
            _got = _hfn(_htxt, _var)
            ok(_got is not None or not _required, "%s declares %s" % (_hname, _var))
            if _got is None and not _required:
                _waiting.append("%s %s" % (_hname, _var))
                continue
            ok(_got == tuple(_plist), "%s's %s is the companion's list, item for item"
               % (_hname, _var), repr(_got))
    if _waiting:
        print("  (literal lists not in their home yet: %s)" % ", ".join(_waiting))

    # ---- THE CATALOGUE FIELDS OF 3.99.5 (CONTRACT F2) -------------------------------------------
    _cpl, _chb = _cur.get("payloads") or {}, _cur.get("homebrews") or {}
    _gg = sorted(k for k, v in list(_cpl.items()) + list(_chb.items())
                 if isinstance(v, dict) and v.get("game_guard"))
    ok(_gg == ["nanodns", "ps4mount", "ps4mount-ps4", "shadowmountplus"],
       "game_guard is set on exactly the four game-guard entries", repr(_gg))
    _ggs = {P.item_stem(i) for i in items if i.get("game_guard")}
    ok(_ggs == set(P.GAME_GUARD),
       "...whose stems are the game-guard set, the literal list in every home", repr(_ggs))
    ok(all(i.get("game_guard") for i in items
           if i["kind"] == "payload" and P.item_stem(i) in P.GAME_GUARD),
       "...and every catalogue row of those stems carries the flag")
    _ou = dict((k, v.get("on_update")) for k, v in _cpl.items() if v.get("on_update"))
    ok(_ou == {"ftpsrv": "restart", "nanodns": "restart", "shadowmountplus": "restart",
               "ps4mount": "manual", "ps4mount-ps4": "restart", "pldmgr": "stage",
               "pkg-mutant-shop": "stage", "omnipad-ps5": "manual"},
       "on_update is written where the contract writes it, and nowhere else", repr(_ou))
    ok(all(v in P.ON_UPDATE for v in _ou.values()), "...always restart, stage or manual")
    for _i in items:
        if _i["kind"] == "payload" and _i.get("layer") == "jailbreak":
            ok(P.on_update_of(_i) == "stage", "a jailbreak-layer payload is only ever staged",
               _i["id"])
    ok(P.on_update_of({"layer": "jailbreak", "on_update": "restart"}) == "stage"
       and P.on_update_of({"ours": True}) == "stage" and P.on_update_of({}) == "restart"
       and P.on_update_of({}, helper=True) == "stage"
       and P.on_update_of({"on_update": "manual"}) == "manual",
       "on_update's defaults: the jailbreak layer always stages, ours and helpers stage, the rest "
       "restart")
    ok(_cpl.get("pldmgr", {}).get("note_update", "").startswith("Payload Manager starts its own")
       and any(i.get("note_update") for i in items if i["id"] == "pldmgr"),
       "Payload Manager's tile says what its Update changes, and the row carries it")
    _ss = sorted(str(v.get("title_id") or k) for k, v in list(_cpl.items()) + list(_chb.items())
                 if isinstance(v, dict) and v.get("same_size"))
    ok(_ss == ["DCST00001", "MRCH00033", "VCFG00001", "XCLD00003", "pldmgr", "shadowmountplus"],
       "same_size is set on the six projects whose releases share one length", repr(_ss))
    _ar = dict((k, v.get("app_root")) for k, v in _chb.items() if v.get("app_root"))
    ok(_ar == {"FAKE77031": "/data/homebrew"},
       "app_root is used by Playden only, and only as /data/homebrew", repr(_ar))
    # Every new field reaches a scanned row and an offered row alike - the two whitelists.
    for _fld, _rid in (("on_update", "shadowmountplus"), ("game_guard", "ps4mount"),
                       ("same_size", "pldmgr"), ("on_update", "omnipad-ps5"),
                       ("app_root", "playden"), ("same_size", "vcfg"), ("game_guard", "ps4mount-ps4")):
        ok(any(i["id"] == _rid and _fld in i for i in items),
           "the catalogue row of %s carries %s" % (_rid, _fld))
    _x2 = [i for i in items if i.get("title_id") == "PPSA99203"]
    ok(_x2 and [x.get("asset") for x in _x2[0].get("extras") or []] == ["PS5SXHelper"],
       "PS5SX2's helper is picked by PS5SXHelper, never its installer or -no-data-mount build")
    ok(P.pick_asset({"assets": [{"name": n} for n in ("PS5SX2-vk-285-177.zip",
                                                      "PS5SX2Installer.elf",
                                                      "PS5SXHelper-no-data-mount.elf",
                                                      "PS5SXHelper.elf")]},
                    {"kind": "payload", "platform": "PS5", "asset": "PS5SXHelper",
                     "ext": ".elf"}).get("name") == "PS5SXHelper.elf",
       "...which on vk-285-177's real asset list is PS5SXHelper.elf")
    ok(not [i for i in items if i.get("title_id") == "PPSA50011" and i.get("extras")],
       "PS5X360 asks for no extra any more: AutoLog is no longer published")
    _xp = [x for i in items if i.get("title_id") == "PPSA97358" for x in i.get("extras") or []]
    ok(_xp == [{"asset": "helper", "ext": ".elf",
                "why": "has to be running for the emulator to start",
                "stem": "xpsemu-helper"}],
       "XPSemu's generic helper.elf lands as xpsemu-helper, with no proc: it names no process",
       repr(_xp))
    ok(P.helper_stems({"extras": _xp}) == [("xpsemu-helper", "")]
       and P.helper_stems({"extras": [{"asset": "PS5SXHelper", "ext": ".elf"},
                                      {"asset": "download0", "ext": ".dat", "place": "/x"}]})
       == [("ps5sxhelper", "")],
       "a helper's stem is its own `stem`, else its asset's; a placed or non-ELF extra has none")
    # A LENGTH NEVER PROVES A same_size PROJECT. ShadowMountPlus 1.7beta6-fix1 and -fix2 are both
    # 2,517,224 bytes; VCFG has six releases at 6,619,136.
    _smp = {"kind": "payload", "same_size": True, "size": 2517224, "sha256": ""}
    _ast = {"name": "shadowmountplus.elf", "size": 2517224, "digest": ""}
    ok(not P.proves_release(_ast, _smp)
       and P.proves_release(_ast, dict(_smp, same_size=False))
       and P.proves_release(dict(_ast, digest="sha256:" + "ab" * 32),
                            dict(_smp, sha256="ab" * 32))
       and not P.proves_release(dict(_ast, digest="sha256:" + "ab" * 32),
                                dict(_smp, sha256="cd" * 32)),
       "same_size: the length proves nothing, the sha256 still decides both ways")
    ok(not P.size_can_vouch({"same_size": True}) and not P.size_can_vouch({"ours": True})
       and P.size_can_vouch({}),
       "...and no send or seed shortcut takes a same_size length as the console's copy")
    # ...AND WHEN THE CONSOLE NAMES ITS COPY BY SHA (have_x, CONTRACT E5), THE SHA DECIDES - both
    # ways, for a same_size project too, whatever the two lengths say.
    _ccw = _tmpP.mkdtemp(prefix="pms-ccc-")
    try:
        _ccf = os.path.join(_ccw, "shadowmountplus.elf")
        io.open(_ccf, "wb").write(b"\x7fELF" + b"\x01" * 60)
        _ccs = P.sha256(_ccf)
        _ccsv = (P.local_path, P.console_state)
        P.local_path = lambda cfg, it: _ccf
        _ccst = [None]
        P.console_state = lambda ip, timeout=6.0: _ccst[0]
        try:
            _cci = {"kind": "payload", "platform": "PS5", "file": "shadowmountplus.elf",
                    "same_size": True}
            _ccb = _ty.SimpleNamespace(ip="10.255.0.9")
            _ccr = []
            for _hx in ({"sha": _ccs}, {"sha": "ab" * 32}, {"sha": ""}, None):
                _ccst[0] = {"have": {"shadowmountplus": 64},
                            "have_x": ({"shadowmountplus": _hx} if _hx is not None else {})}
                _ccr.append(P.console_copy_is_current(_ccb, {}, _cci))
            _ccst[0] = {"have": {"shadowmountplus": 64}, "have_x": {"shadowmountplus": {"sha": ""}}}
            _ccr.append(P.console_copy_is_current(_ccb, {}, dict(_cci, same_size=False)))
        finally:
            P.local_path, P.console_state = _ccsv
        ok(_ccr == [True, False, False, False, True],
           "the console's own sha says whether its copy is this PC's; with none reported a "
           "same_size length still proves nothing and another project's length still does",
           repr(_ccr))
    finally:
        _shP.rmtree(_ccw, ignore_errors=True)

    # ---- THE FIVE NEW ENTRIES (CONTRACT F5) -----------------------------------------------------
    _new = {"omnipad-ps5": ("payloads", "PS5"), "FAKE77031": ("homebrews", "PS5"),
            "XCLD00003": ("homebrews", "PS4"), "VCFG00001": ("homebrews", "PS4"),
            "VITA00003": ("homebrews", "PS4")}
    for _k, (_sec, _pl) in _new.items():
        _e = (_cur.get(_sec) or {}).get(_k) or {}
        ok(_e.get("catalog") is True and _e.get("platform") == _pl and _e.get("repo")
           and _e.get("asset") and _e.get("ext") and _e.get("homepage") and _e.get("fw"),
           "%s is a complete entry for the %s" % (_k, _pl), repr(sorted(_e))[:200])
        ok(any(i.get("curated") and (i.get("curated_key") == _k or i.get("title_id") == _k
                                     or i.get("id") == _k) and i["platform"] == _pl
               for i in items),
           "...and the catalogue offers it")
    _om = _cpl.get("omnipad-ps5") or {}
    ok(_om.get("marker") == "OmniPad PS5 v%s-b%d Active!" and _om.get("on_update") == "manual"
       and "fdd8bc43" in (_om.get("note_marker") or "")
       and "00677d6c" in (_om.get("note_marker") or "") and not _om.get("ver_re")
       and _om.get("port") == 8095 and not _om.get("autostart"),
       "OmniPad: its start notice as the marker, checked in BOTH releases (hotfix1 and the "
       "beta-test build), manual, its dashboard port, never auto-started, no ver_re")
    _lx = _cpl.get("ps5-linux-loader") or {}
    ok(_lx.get("marker") == "SCK>B1-patch_hv-done" and "13.42" in (_lx.get("fw") or "")
       and "419b393f" in (_lx.get("note_marker") or "")
       and "2ecaaac6" in (_lx.get("note_marker") or ""),
       "the PS5 Linux loader is recognised by a string both of its builds carry (CONTRACT F1)",
       repr(_lx.get("marker")))
    _pmm = _cpl.get("ps4mount") or {}
    ok(all(h in (_pmm.get("note_marker") or "") for h in ("23ef9969", "e8730c81", "9a99fdeb")),
       "...and PS4Mount's note names the three builds its new marker was read out of")

    # ---- REINSTALL IS NARROWER THAN FORCE (3.99.5, CONTRACT 0.4 item 1) -------------------------
    # A release can be another build at the same APP_VER (RArch 1.22.2 across rarch-v1.22.2-N,
    # FPKGi 01.00 in every release), so _install skipped it as "already installed". `force` installs
    # it but also drops the space check, the hand-over debounce and the live-BGFT-job guard - the
    # guards built after a duplicate install onto a live job took a console down. `reinstall` skips
    # the already-installed refusal and nothing else. Run through the real _install, no console.
    import types as _tyR
    _rwd = _tmpP.mkdtemp(prefix="pms-reinstall-")
    try:
        _rkey = P.SERVE_PREFIX + "PS4-BGEN00070.pkg"
        _rpath = os.path.join(_rwd, "rarch.pkg")
        io.open(_rpath, "wb").write(b"\x7fCNT" + b"\x00" * 60)

        class _RB(object):
            def __init__(self):
                self.c, self.ip, self.name = {"id": "p4"}, "10.255.0.4", "PS4"
                self.asked = 0

            def is_ps4(self):
                return True

            def already_installed(self, kind, tid, version="", content_id="", pkg_bytes=0):
                self.asked += 1
                return "RArch is already installed on PS4"

            def console_apps(self, force=False):
                return [{"title_id": "BGEN00070", "app_ver": "1.22.2"}]

            def installed_titles(self):
                return ["BGEN00070"]

        _rb, _radded = _RB(), []
        _rsrv = _tyR.SimpleNamespace(
            fleet=_tyR.SimpleNamespace(ids=lambda: ["p4"], bridge=lambda c: _rb if c == "p4" else None),
            library=_tyR.SimpleNamespace(file_registry={_rkey: _rpath}, file_sizes={_rkey: 64},
                                         games=[]),
            queue=_tyR.SimpleNamespace(add=lambda t: (_radded.append(t), "job-%d" % len(_radded))[1],
                                       allow_ppc=False),
            engine=_tyR.SimpleNamespace(sources=[], resolve=lambda f: (None, None, None)),
            cfg={"companion": {"port": 8799}})
        _rh = _SU._DetachedHandler(_rsrv)
        _rspace = []
        _rh._space_refusal = lambda body, targets: (_rspace.append(1), _rspace_answer[0])[1]
        _rspace_answer = [None]
        _rbody = {"install_key": _rkey, "title_id": "BGEN00070", "kind": "base", "name": "RArch",
                  "version": "1.22.2", "size": 64, "console": "p4"}
        _r0, _c0 = _rh._install(dict(_rbody))
        ok(_r0.get("skipped") and _r0.get("reason") == "already_installed" and not _radded,
           "without reinstall, the same APP_VER is skipped as already installed", repr(_r0))
        _r1, _c1 = _rh._install(dict(_rbody, reinstall=1))
        ok(_r1.get("ok") and _r1.get("ids") and len(_radded) == 1
           and _radded[0].get("force") is False and _rspace,
           "with reinstall it is queued - with force off, so the debounce and the live-BGFT "
           "guard stay on, and after the space check ran", repr((_r1, _radded[-1:])))
        _rspace_answer[0] = "No drive on PS4 has room for it."
        _r2, _c2 = _rh._install(dict(_rbody, reinstall=1))
        ok(_c2 == 409 and _r2.get("error") == "no_space" and len(_radded) == 1,
           "...and a reinstall the console has no room for is still refused by the space check",
           repr(_r2))
        _rspace_answer[0] = None
        _r3, _c3 = _rh._install(dict(_rbody, reinstall=1, kind="update", title_id="CUSA00001"))
        ok(_r3.get("error") == "base_not_installed" and len(_radded) == 1,
           "...and an add-on still needs its base game", repr(_r3))
        # _payloads_act install forwards it for a package, and only for a package.
        _rcap = []
        _rh._install = lambda a: (_rcap.append(dict(a)), ({"ok": True, "ids": ["j"]}, 200))[1]
        _rh._pl_platform_of = lambda b: "PS4"
        _rh._pl_after_install = lambda *a, **k: []
        _rh._pl_partners = lambda *a, **k: []
        _rit = {"id": "BGEN00070", "kind": "homebrew", "platform": "PS4", "shape": "pkg",
                "title": "RArch", "title_id": "BGEN00070", "app_version": "1.22.2", "size": 64}
        _rh._pl_find = lambda i, p: dict(_rit)
        _rsv = (_SU._bridge_for, _SU.payload_engine.local_path, _SU.payload_engine.register_local)
        try:
            _SU._bridge_for = lambda srv, handler=None, body=None, want=None: _rb
            _SU.payload_engine.local_path = lambda cfg, it: _rpath
            _SU.payload_engine.register_local = lambda reg, sizes, cfg, it: True
            _rsrv.library.file_registry[P.serve_key(_rit)] = _rpath
            _rh._payloads_act("install", {"id": "BGEN00070", "platform": "PS4", "console": "p4",
                                          "reinstall": 1})
            _rh._payloads_act("install", {"id": "BGEN00070", "platform": "PS4", "console": "p4"})
            _rit["shape"] = "folder"
            _rit["platform"] = "PS4"
            _rh._pl_find = lambda i, p: dict(_rit, platform="PS5")
            _rh._pl_platform_of = lambda b: "PS5"
            _rsrv.library.file_registry[P.serve_key(dict(_rit, platform="PS5"))] = _rwd
            _SU.payload_engine.send_extras_saved = _SU.payload_engine.send_extras
            _SU.payload_engine.send_extras = lambda *a, **k: (True, "", 0)
            try:
                _rh._payloads_act("install", {"id": "BGEN00070", "platform": "PS5", "console": "p4",
                                              "reinstall": 1})
            finally:
                _SU.payload_engine.send_extras = _SU.payload_engine.send_extras_saved
                del _SU.payload_engine.send_extras_saved
        finally:
            (_SU._bridge_for, _SU.payload_engine.local_path,
             _SU.payload_engine.register_local) = _rsv
        # 3.99.5 (CONTRACT 0.4, 0.6): an app folder's delivery sends reinstall in place of the
        # force it used to send - a delivery never sends force - so it is forwarded there too.
        ok([c.get("reinstall") for c in _rcap] == [1, 0, 1]
           and all(not c.get("force") for c in _rcap),
           "the install verb forwards reinstall for a package and an app folder, and never turns "
           "it into force",
           repr([(c.get("reinstall"), c.get("force"), c.get("kind")) for c in _rcap]))

        # ...AND ON THE KEPT-COPY PATH. With no file on this PC the console's own kept package is
        # installed through the queue - a second _install call, which must carry the same narrow
        # flag (and never force), or a delivery from the console's copy ends "Send again".
        _rcap2 = []
        _rh._install = lambda a: (_rcap2.append(dict(a)), ({"ok": True, "ids": ["k"]}, 200))[1]
        _rpk = {"id": "BGEN00070", "kind": "homebrew", "platform": "PS4", "shape": "pkg",
                "title": "RArch", "title_id": "BGEN00070", "app_version": "1.22.2", "size": 64}
        _rh._pl_find = lambda i, p: dict(_rpk)
        _rh._pl_platform_of = lambda b: "PS4"
        _kpath = "/data/pkg-mutant-shop/homebrews/IV0000-BGEN00070_00-RARCH00000000000.pkg"
        _rsv2 = (_SU._bridge_for, _SU.payload_engine.local_path, _SU.payload_engine.register_local,
                 _SU.payload_engine.console_state, _SU.payload_engine.kept_match)
        try:
            _SU._bridge_for = lambda srv, handler=None, body=None, want=None: _rb
            _SU.payload_engine.local_path = lambda cfg, it: None
            _SU.payload_engine.register_local = lambda reg, sizes, cfg, it: False
            _SU.payload_engine.console_state = lambda ip, timeout=6.0: {"kept": {64: _kpath}}
            _SU.payload_engine.kept_match = lambda kmap, it: _kpath
            _rsrv.library.file_registry.pop(P.serve_key(_rpk), None)
            _k1 = _rh._payloads_act("install", {"id": "BGEN00070", "platform": "PS4",
                                                "console": "p4", "reinstall": 1})
            _k2 = _rh._payloads_act("install", {"id": "BGEN00070", "platform": "PS4",
                                                "console": "p4"})
        finally:
            (_SU._bridge_for, _SU.payload_engine.local_path, _SU.payload_engine.register_local,
             _SU.payload_engine.console_state, _SU.payload_engine.kept_match) = _rsv2
        ok([c.get("reinstall") for c in _rcap2] == [1, 0]
           and all(not c.get("force") for c in _rcap2)
           and all(c.get("install_key") == "local:" + _kpath for c in _rcap2)
           and all((_k[0] if isinstance(_k, tuple) else _k).get("from") == "console"
                   for _k in (_k1, _k2)),
           "...and the console's own kept copy is installed with the same flag, never as force",
           repr([(c.get("install_key"), c.get("reinstall"), c.get("force")) for c in _rcap2]))

        # ---- app_root (3.99.5, CONTRACT F2): Playden goes to /data/homebrew, once ----------------
        # Its own files are looked for at /data/homebrew/FAKE77031, and the mount lane puts a
        # folder app wherever its drive maps (ext1 by default). So the install branch sends it to
        # the internal drive - after checking this PC maps that drive to /data/homebrew - and
        # refuses a second copy when the console's own homebrew root already holds the title.
        _rcap3 = []
        _rh._install = lambda a: (_rcap3.append(dict(a)), ({"ok": True, "ids": ["m"]}, 200))[1]
        _pd = {"id": "FAKE77031", "kind": "homebrew", "platform": "PS5", "shape": "folder",
               "title": "Playden", "title_id": "FAKE77031", "app_root": "/data/homebrew",
               "size": 64}
        _pdx = dict(_pd, id="PPSA99810", title="PSBox", title_id="PPSA99810")
        _pdx.pop("app_root")
        _cur_it = [_pd]
        _rh._pl_find = lambda i, p: dict(_cur_it[0])
        _rh._pl_platform_of = lambda b: "PS5"
        _fsl, _asked_ls = {"/mnt/ext1/homebrew": []}, []
        _rb.fs_list = lambda path, timeout=15: (_asked_ls.append(path), _fsl.get(path))[1]
        _rsv3 = (_SU._bridge_for, _SU.payload_engine.local_path, _SU.payload_engine.register_local,
                 _SU.payload_engine.console_state, _SU.payload_engine.send_extras)
        _cfg_saved = _rsrv.cfg
        _ar_out = []
        try:
            _SU._bridge_for = lambda srv, handler=None, body=None, want=None: _rb
            _SU.payload_engine.local_path = lambda cfg, it: _rwd
            _SU.payload_engine.register_local = lambda reg, sizes, cfg, it: True
            _SU.payload_engine.console_state = lambda ip, timeout=6.0: {
                "hb_root": "/mnt/ext1/homebrew"}
            _SU.payload_engine.send_extras = lambda *a, **k: (True, "", 0)
            for _x in (_pd, _pdx):
                _rsrv.library.file_registry[P.serve_key(_x)] = _rwd
            _body = {"id": "FAKE77031", "platform": "PS5", "console": "p4", "drive": "ext1"}
            _ar_out.append(_rh._payloads_act("install", dict(_body)))           # 1 placed
            _fsl["/mnt/ext1/homebrew"] = [{"name": "FAKE77031", "dir": True, "size": 0}]
            _ar_out.append(_rh._payloads_act("install", dict(_body)))           # 2 a second copy
            _fsl["/mnt/ext1/homebrew"] = []
            _rsrv.cfg = dict(_cfg_saved, shadowmount={"scan_path": "/data/homebrew",
                                                      "scan_paths_by_drive": {
                                                          "internal": "/mnt/ext1/homebrew"}})
            _ar_out.append(_rh._payloads_act("install", dict(_body)))           # 3 remapped
            _rsrv.cfg = _cfg_saved
            _cur_it[0] = _pdx
            _ar_out.append(_rh._payloads_act("install", dict(_body, id="PPSA99810")))  # 4 no root
        finally:
            (_SU._bridge_for, _SU.payload_engine.local_path, _SU.payload_engine.register_local,
             _SU.payload_engine.console_state, _SU.payload_engine.send_extras) = _rsv3
            _rsrv.cfg = _cfg_saved
            del _rb.fs_list
        _ar = [(_o[0] if isinstance(_o, tuple) else _o, _o[1] if isinstance(_o, tuple) else 200)
               for _o in _ar_out]
        ok([c.get("drive") for c in _rcap3] == ["internal", "ext1"]
           and [c.get("title_id") for c in _rcap3] == ["FAKE77031", "PPSA99810"],
           "an app_root app is sent to the internal drive whatever the press named; any other "
           "folder app keeps the drive it was given", repr([(c.get("title_id"), c.get("drive"))
                                                            for c in _rcap3]))
        ok(_ar[1][1] == 409 and _ar[1][0].get("message") == "Playden is already in "
           "/mnt/ext1/homebrew, so a second copy is not made." and "/mnt/ext1/homebrew" in _asked_ls,
           "...a title the console's own homebrew root already holds is refused, before anything "
           "is copied", repr(_ar[1]))
        ok(_ar[2][1] == 409 and _ar[2][0].get("message") == "Playden has to go in /data/homebrew, "
           "and this PC's ShadowMount setting sends the internal drive elsewhere, so it was not "
           "sent.", "...and so is one this PC's ShadowMount setting would put somewhere else",
           repr(_ar[2]))
    finally:
        _shP.rmtree(_rwd, ignore_errors=True)

    # ---- THE BUNDLES NAME THEIR FILES BY ID, NOT BY VERSION -------------------------------------
    # Every .incbin path is a literal, so a versioned filename there breaks the build the first
    # time the update button takes a new release. That is not hypothetical: it happened.
    for hdr in (os.path.join(ROOT, "ps5-app", "onconsole", "payload_bundle.h"),
                os.path.join(ROOT, "ps4-app", "onconsole", "payload_bundle_ps4.h")):
        txt = io.open(hdr, encoding="utf-8").read()
        for m in re.findall(r'\.incbin \\"" file', txt) or [""]:
            pass
        bad = re.findall(r'INCBIN\([^,]+,\s*"payloads/([^"]+)"', txt)
        for f in bad:
            ok(not re.search(r"[-_]v?\d+\.\d", f),
               "an embedded payload path carries no version", "%s in %s" % (f, os.path.basename(hdr)))

    # ---- EVERY PAYLOAD NAMES ITS VERSION, AND SAYS WHERE IT GOT IT ------------------------------
    # Some carry one in the binary; the rest are proven by being byte-for-byte the size of an asset
    # in an upstream release, and that proof is recorded so it ships to a console with no PC and no
    # internet. A blank where a version belongs is the thing this replaced.
    kv = json.load(io.open(os.path.join(ROOT, "assets", "payloads", "known-versions.json"),
                           encoding="utf-8")).get("versions") or {}
    for i in items:
        if i["kind"] != "payload" or i.get("ours"):
            continue
        if i.get("helper_for"):
            # A HELPER HAS NO UPSTREAM OF ITS OWN, so it has no version to name - see the block
            # below, which is the rule that does apply to it.
            continue
        if i.get("offer"):
            # NOTHING HAS BEEN DOWNLOADED, so there is no file whose version could be named. The
            # row says so itself - have:false, offer:true - and the version arrives with the file.
            ok(i.get("have") is False and not i.get("version"),
               "an offered payload claims no version it cannot have", i["id"])
            continue
        ok(bool(i.get("version")), "%s names a version" % i["id"], i.get("version"))
        ok(i.get("version_from") in ("file", "name", "release"),
           "...and says where it came from", "%s: %r" % (i["id"], i.get("version_from")))
        if i.get("version_from") == "release":
            ok(i.get("sha256") in kv,
               "a release-proven version is recorded by sha256", i["id"])
            ok(kv.get(i.get("sha256"), {}).get("version") == i.get("version"),
               "...and the record agrees with the catalogue", i["id"])
    # A recorded version belongs to ONE build of one file. Keyed by anything weaker and a different
    # build of the same project would inherit a version it never had.
    for sha in kv:
        ok(len(sha) == 64 and all(c in "0123456789abcdef" for c in sha),
           "known-versions is keyed by a full sha256", sha[:20])

    # ---- A JAILBROKEN PS4 WITH NO PAYLOAD RUNNING IS STILL THE CONSOLE -------------------------
    # The owner's report: on a new network the app never finds the PS4 and the address has to be
    # typed in. Three causes, all of them in the finder.
    #
    #   * discover_ps5 only accepted a host our own shop answered on, or one with Payload Manager
    #     on 8084. A PS4 that has just booted has neither - our payload does not survive a reboot -
    #     so it was invisible.
    #   * track_consoles returned before sweeping whenever every CONFIGURED console answered, so
    #     once the PS5 was adopted the PS4 was never looked for again.
    #   * the first fingerprint tried was GoldHEN's payload loader on 9090. Measured on the owner's
    #     console: it refused every connection for five probes in a row while FTP answered
    #     "220 GoldHEN FTP server v2.2" every time. A signal that is sometimes absent is not one.
    #
    # Driven against real sockets so no console needs to be awake.
    import socket as _sk
    import threading as _th
    import server as _S

    def _greeter(text, hold=0.4):
        """A socket that greets like an FTP server and then goes away. Returns its port."""
        srv = _sk.socket(_sk.AF_INET, _sk.SOCK_STREAM)
        srv.setsockopt(_sk.SOL_SOCKET, _sk.SO_REUSEADDR, 1)
        srv.bind(("127.0.0.1", 0))
        srv.listen(4)
        port = srv.getsockname()[1]

        def run():
            srv.settimeout(6)
            try:
                c, _ = srv.accept()
            except Exception:
                try:
                    srv.close()
                except Exception:
                    pass
                return
            try:
                if text:
                    c.sendall(text.encode("ascii"))
                import time as _t
                _t.sleep(hold)
            except Exception:
                pass
            finally:
                try:
                    c.close()
                except Exception:
                    pass
                try:
                    srv.close()
                except Exception:
                    pass

        t = _th.Thread(target=run)
        t.daemon = True
        t.start()
        return port

    # The companion's own source, read once: two of the assertions below are about what the code
    # DOES NOT do, and only the text can show that.
    _srvS = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    _srvD = _srvS
    # A port nothing is listening on, for the "no console here" answer.
    _dead = _sk.socket(_sk.AF_INET, _sk.SOCK_STREAM)
    _dead.bind(("127.0.0.1", 0))
    _deadport = _dead.getsockname()[1]
    _dead.close()

    _gh = _greeter("220 GoldHEN FTP server v2.2\r\n")
    ok(_S._identifies_as_ps4_jailbreak("127.0.0.1", timeout=2.0, ftp_ports=(_gh,)) is True,
       "a greeting that names GoldHEN identifies a jailbroken PS4")

    _other = _greeter("220 ProFTPD 1.3.5 Server ready\r\n")
    ok(_S._identifies_as_ps4_jailbreak("127.0.0.1", timeout=2.0, ftp_ports=(_other,)) is False,
       "...and somebody else's FTP server does not",
       "an open FTP port is not a console - that is why the NAME is required")

    ok(_S._identifies_as_ps4_jailbreak("127.0.0.1", timeout=1.0, ftp_ports=(_deadport,)) is False,
       "...and a host with nothing listening is not a console either")

    # THE FINGERPRINT MUST NOT TOUCH THE LOADER, which is the opposite of what it used to do. It
    # took a loader_port and asked it for /status as a second opinion; GoldHEN's BinLoader stops
    # listening when a connection brings it anything that is not an ELF, and it is the only lane
    # by which a new PS4 payload gets loaded. Read out of the source, because a signature with no
    # parameter still proves nothing about what the body does.
    _fsrc = _srvS.split("def _identifies_as_ps4_jailbreak(", 1)[1].split(chr(10) + "def ", 1)[0]
    ok("loader_port" not in _fsrc.split(chr(34) * 3, 2)[-1],
       "the jailbreak fingerprint never opens GoldHEN's loader",
       "it is the one lane that loads a new PS4 build, and a non-ELF connection kills it")
    # THE CODE, NOT THE COMMENTS. The body deliberately explains why that port is left alone -
    # "2121 answered five times out of five while 9090 refused five out of five" - and a comment
    # recording the measurement that chose the greeting is the opposite of a defect.
    _fcode = chr(10).join(ln.split("#", 1)[0]
                          for ln in _fsrc.split(chr(34) * 3, 2)[-1].splitlines())
    ok("9090" not in _fcode,
       "...and no line of its code names that port either",
       "the comments may, and should")

    # THE SWEEP MUST ASK. These are the two conditions that made the console invisible; both are
    # read out of the function rather than trusted to a comment.
    _dsrc = _srvD.split("def discover_ps5(", 1)[1].split(chr(10) + "def ", 1)[0]
    # THE PORTS TUPLE ITSELF, not the function's prose. Either way round, this has to read the
    # list rather than the comment above it, because the comment explains whichever answer is
    # current.
    #
    # AND THE ANSWER IS NOW THE OPPOSITE ONE. This asserted that the sweep PROBES 9090 - it was
    # there to find a PS4 that had just booted, since our payload does not survive a reboot. What
    # it actually did was open GoldHEN's BinLoader and close it again, 254 times, which stops that
    # loader listening; and the loader is the only way a new PS4 build gets loaded. The measured
    # alternative is better anyway: GoldHEN's FTP greeting answered five probes out of five on the
    # owner's console while 9090 refused five out of five, and 2121 and 1337 are both in the list
    # below. companion/payloads.py's own module header has said "never TCP-probe a PS4's :9090"
    # all along; two other files disagreed with it.
    _plist = _dsrc.split("ports = tuple(", 1)[1].split("))", 1)[0] if "ports = tuple(" in _dsrc else ""
    ok("9090" not in _plist, "the sweep does NOT probe GoldHEN's loader port",
       "ports = %s" % _plist.strip())
    ok("1337" in _plist and "2121" in _plist,
       "...and sweeps both FTP ports instead, which is how a payload-less PS4 is found",
       "the greeting names GoldHEN; the port alone proves nothing")
    ok("_identifies_as_ps4_jailbreak(" in _dsrc,
       "...and asks whether the host announces a PS4 jailbreak when our shop cannot be asked")
    ok('"loader"' in _dsrc,
       "...and reports which hosts were found that way, so a caller can tell a console that needs "
       "its payload from one that is ready")

    _tsrc = _srvD.split("def track_consoles(", 1)[1].split(chr(10) + "def ", 1)[0]
    # THE CONDITION, not merely the name. Reverting just the `if` left the two assignments above
    # it in place, so looking for the name anywhere in the function passed while the early return
    # was back.
    _guard = [ln for ln in _tsrc.splitlines() if ln.strip().startswith("if (not silent")
              or ln.strip().startswith("if not silent")]
    ok(bool(_guard), "the finder still has its cheap-half guard")
    ok(_guard and "_missing_plat" in _guard[0],
       "the finder keeps looking while a platform has no entry at all",
       "guard reads: %s" % (_guard[0].strip() if _guard else "<gone>"))
    ok("jb4" in _tsrc,
       "...and can follow or adopt a PS4 that has no payload running")
    ok("dict(seen).get(" in _tsrc,
       "...without assuming every match was a host our shop answered on",
       "dict(seen)[ip] raises for a PS4 matched by its jailbreak alone")

    # ---- `have` IS A FACT ABOUT THIS MACHINE, NOT THE ONE THAT BUILT THE APP --------------------
    # MEASURED on the owner's second PC: three PS4 homebrews reported have=true and from="peer" in
    # the same reply - "the file is in this folder" and "the file is on the other machine", about
    # one file. That PC held none of them; have=true came out of the baked catalogue, which is
    # generated by scanning the AUTHOR's folder and shipped inside all three artifacts.
    #
    # It is not cosmetic. The Download drawer keys "you already have this" on `have`, so it hid
    # all three, while `here` - computed honestly from the filesystem - made the tile say "Not on
    # this PC". When the other PC left the network there was nothing left but a refusal, on tiles
    # for programs the console already had installed. That is what the owner saw.
    #
    # Driven against a real folder holding exactly ONE of the catalogue's files, which is what
    # every PC looks like between its first download and its last.
    import shutil as _sh7
    import tempfile as _tf7
    _root7 = _tf7.mkdtemp(prefix="pms-gate-secondpc-")
    try:
        _cfg7 = {"payloads": {"root": _root7}}
        ok(P.source_root(_cfg7) == _root7, "a second PC's folder can be pointed somewhere else")
        # READ FRESH, AND PICKED DETERMINISTICALLY. `items` was loaded at the top of this run,
        # and ready_check regenerates the catalogue from the owner's live folder before getting
        # here - so a download finishing mid-run could leave the list this gate reasons about out
        # of step with the one on disk. This gate failed exactly once that way and passed six
        # times after; a check that depends on what the owner is doing is not a check.
        _items7 = json.load(io.open(CAT, encoding="utf-8"))["items"]
        _cand7 = sorted([_i7 for _i7 in _items7
                         if _i7.get("kind") == "homebrew" and _i7.get("shape") == "pkg"
                         and _i7.get("path")],
                        key=lambda _x: _x["path"])
        _held7 = _cand7[0] if _cand7 else None
        ok(_held7 is not None, "the catalogue has a package to stand in for the one file we hold")
        _hp7 = os.path.join(_root7, _held7["path"].replace("/", os.sep))
        os.makedirs(os.path.dirname(_hp7))
        io.open(_hp7, "wb").write(b"\0" * 2048)

        _m7 = P._merged({"items": [dict(_x) for _x in _items7]}, {"items": []}, _cfg7)["items"]
        _lies7, _rows7 = [], 0
        for _r7 in _m7:
            if _r7.get("kind") != "homebrew" or not _r7.get("path"):
                continue
            _rows7 += 1
            _real7 = os.path.exists(os.path.join(_root7, _r7["path"].replace("/", os.sep)))
            if bool(_r7.get("have")) != _real7:
                _lies7.append("%s says have=%s, the file is %s"
                              % (_r7.get("title"), bool(_r7.get("have")),
                                 "there" if _real7 else "NOT there"))
        ok(_rows7 >= 4, "enough shipped entries to be worth checking", "%d row(s)" % _rows7)
        ok(not _lies7,
           "no shipped entry claims this machine holds a file it does not",
           "; ".join(_lies7[:4]))
        # ...AND NOT BY ANSWERING FALSE TO EVERYTHING, which would pass a check that only looked
        # for the lie.
        _mine7 = [_x for _x in _m7 if _x.get("path") == _held7.get("path")]
        ok(bool(_mine7), "the one file this machine holds is still in the catalogue")
        ok(_mine7 and bool(_mine7[0].get("have")),
           "...and still reports have=true, so this is not 'always false'")
    finally:
        _sh7.rmtree(_root7, ignore_errors=True)

    # ---- READING THE CATALOGUE MUST NOT CHANGE IT -----------------------------------------------
    # catalog() memoises the parsed shipped JSON and hands THE SAME nested dicts to every caller.
    # _merged() used to write `have` into them, so the second merge saw a catalogue whose entries
    # all read have=False, stopped collapsing the live offers onto them, and returned 36 rows for
    # a 29-row catalogue - seven programs twice over, DolphinPS4 among them. That is the pair the
    # owner was looking at: an offer row in the drawer and a tile reading "Not on this PC".
    #
    # The gate written for `have` an hour earlier could not see any of it, because it hands
    # _merged a freshly copied list and calls it once. This calls it twice on ONE shared object,
    # which is what the server does: the second merge is what a finished download triggers.
    _shared9 = {"items": [dict(_x) for _x in _items7]}
    _before9 = [bool(_x.get("have")) for _x in _shared9["items"]]
    _live9 = {"items": []}
    _r9a = P._merged(_shared9, _live9, None)
    _r9b = P._merged(_shared9, _live9, None)
    ok(len(_r9a["items"]) == len(_r9b["items"]),
       "reading the catalogue twice returns the same number of rows",
       "%d then %d" % (len(_r9a["items"]), len(_r9b["items"])))
    ok([bool(_x.get("have")) for _x in _shared9["items"]] == _before9,
       "...and leaves the shipped catalogue's own `have` untouched",
       "a merge that writes into it makes every later read disagree with the first")
    # AND NO PROGRAM MAY APPEAR TWICE. Keyed the way the panel keys a tile.
    _seen9 = {}
    _dupes9 = []
    for _x in _r9b["items"]:
        _k9 = (str(_x.get("platform") or "").upper(), _x.get("id"))
        _seen9[_k9] = _seen9.get(_k9, 0) + 1
        if _seen9[_k9] == 2:
            _dupes9.append("%s/%s" % _k9)
    ok(not _dupes9, "...and no program is listed twice", ", ".join(_dupes9[:6]))

    # ---- A FILE THAT ARRIVES AFTER THE SCAN IS STILL ON THIS PC ---------------------------------
    # The owner downloaded DolphinPS4 from the console, it landed in the answering PC's folder, and
    # pressing Install answered "DolphinPS4 is not on this PC." srv.library.file_registry is built
    # inside Library.scan(), and a scan is a moment: every file this panel downloads arrives after
    # it and nothing in the download lane triggers another, so the install route was reading a
    # snapshot as if it were the filesystem.
    _root8 = _tf7.mkdtemp(prefix="pms-gate-afterscan-")
    try:
        _cfg8 = {"payloads": {"root": _root8}}
        _it8 = {"id": "DLPH00010", "platform": "PS4", "kind": "homebrew", "shape": "pkg",
                "title_id": "DLPH00010", "file": "DolphinPS4-v04.00.pkg", "size": 0,
                "path": "Homebrews/PS4/DolphinPS4/DolphinPS4-v04.00.pkg"}
        _reg8, _sz8 = {}, {}
        ok(P.register_local(_reg8, _sz8, _cfg8, _it8) == "",
           "a file that is genuinely not here registers nothing", "%r" % (_reg8,))
        ok(not _reg8, "...and leaves the registry alone")
        _p8 = os.path.join(_root8, _it8["path"].replace("/", os.sep))
        os.makedirs(os.path.dirname(_p8))
        io.open(_p8, "wb").write(b"x" * 321)
        _k8 = P.register_local(_reg8, _sz8, _cfg8, _it8)
        ok(bool(_k8), "a file that arrived after the scan registers itself", "%r" % _k8)
        ok(_reg8.get(_k8) == _p8, "...under the path it is really at", "%r" % _reg8.get(_k8))
        ok(_sz8.get(_k8) == 321, "...with its real size", "%r" % _sz8.get(_k8))
        ok(_k8 == P.serve_key(_it8), "...and under the key the install lane will look up")
    finally:
        _sh7.rmtree(_root8, ignore_errors=True)

    # AND THE REFUSAL MUST NOT BE REACHABLE WITHOUT ASKING FIRST. Found by shape, not by a list:
    # every place in the payload routes that says "is not on this PC" has to sit in a block that
    # consulted the filesystem. A fifth one gets caught the day it is written.
    _srvA = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    _actsrc = _srvA.split("def _payloads_act(", 1)[1].split(chr(10) + "    def ", 1)[0]
    # ORDER, NOT DISTANCE. A character window is the wrong measure - it was satisfied by an
    # unrelated local_path() elsewhere in this long method, and it then broke the moment a second
    # legitimate check (the console's own copy) was added between the guard and the refusal. What
    # the rule actually says is: before this route tells the reader a file is nowhere, it must
    # have asked both places it could be.
    _ins = _actsrc.split('if what == "install":', 1)
    ok(len(_ins) == 2, "the install branch is still where this rule applies")
    _insb = _ins[1]
    ok('"%s is not on this PC."' in _insb,
       "the refusal this is about is still in the install branch")
    _at = _insb.index('"%s is not on this PC."')
    _before = _insb[:_at]
    ok("register_local(" in _before,
       "the install branch asks the filesystem before saying a file is nowhere",
       "nothing registers a local file before that refusal")
    ok("kept_match(" in _before,
       "...and asks whether the console is holding it",
       "the panel proves a console copy exists for the tile and then refuses anyway")
    # 3.99.5 (CONTRACT A7.1): A LENGTH NAMES NO PACKAGE OF A same_size PROJECT. Every public
    # XCloud4 package is 12,713,984 bytes; another title's package of that length is not it.
    _kmx = {12713984: "/data/pkg-mutant-shop/homebrews/Other-title.pkg",
            6619136: "/data/pkg-mutant-shop/homebrews/VCFG00001-v2.33.pkg"}
    ok(P.kept_match(_kmx, {"size": 12713984, "title_id": "XCLD00003", "same_size": True}) == ""
       and P.kept_match(_kmx, {"size": 12713984, "title_id": "XCLD00003"}) == _kmx[12713984]
       and P.kept_match(_kmx, {"size": 6619136, "title_id": "VCFG00001", "same_size": True})
       == _kmx[6619136],
       "kept_match: a same_size project is found by its title id, never by its length alone")

    # ---- A HELPER ELF IS NOT CATALOGUED AT ALL, WHICH IS HOW 3.96.0 HAD IT ------------------
    # 688e679 catalogued every .elf found under Homebrews/ as kind:"payload", to give the two
    # helpers an emulator will not start without a Run button. It cost four tiles in the Payloads
    # grid named after other people's projects, and - because a helper has no repo - four rows in
    # the Download drawer that nothing could ever fetch, which is four of the five that badge
    # counted on a console with no PC. The owner's words: "Emulators, autologs and installers of
    # emulators shouldnt go there."
    #
    # NOTHING IS LOST, and that is the part worth asserting: send_extras still fetches each helper
    # from the curated `extras` list and sends it with its emulator, into the emulator's own folder.
    _helpers = [i for i in items if i.get("helper_for")]
    ok(not _helpers, "no helper ELF is catalogued as a payload of its own",
       "%d still are: %s" % (len(_helpers), ", ".join(h["id"] for h in _helpers)))
    _psrc = io.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    ok('if kind == "homebrew" and low.endswith(".elf"):' in _psrc
       and "A HELPER IS NOT CATALOGUED" in _psrc,
       "...and the branch that used to catalogue them says why it does not")
    ok("def send_extras" in _psrc,
       "...and the extras lane that actually delivers them is still there")

    # ---- A UDP SERVICE IS SEEN BY TAKING ITS PORT, NOT BY CONNECTING TO IT ----------------------
    # nanodns listens on UDP 53 and answers nothing sent to it from the LAN - measured against its
    # own spoofing domains on both consoles - so a TCP connect and a DNS query both report "nothing
    # there" while it is running. The owner started it from this panel and the tile stayed grey.
    nd = [i for i in items if i["id"] == "nanodns"]
    ok(len(nd) == 2, "nanodns is catalogued for both consoles", "%d" % len(nd))
    for i in nd:
        ok(int(i.get("port") or 0) == 53, "...on port 53", i.get("port"))
        ok(i.get("probe") == "udp", "...and is probed by binding, not by connecting", i.get("probe"))
        ok(not i.get("autostart"), "...and is still never auto-started")
    for src, table in ((os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), "PAYLOAD_BUNDLE"),
                       (os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"), "PS4_PAYLOAD")):
        txt = io.open(src, encoding="utf-8").read()
        ok("udp_port_taken" in txt, "%s tests a UDP port by binding it" % os.path.basename(src))
        # SO_REUSEADDR would make the bind succeed beside the running server, and the test would
        # answer "free" for ever - the same permanently-wrong shape as the 9021 port mix-up.
        i = txt.find("static int udp_port_taken")
        ok(i > 0 and "SO_REUSEADDR" not in txt[i:i + 1400],
           "...without SO_REUSEADDR, which would make it always say free",
           os.path.basename(src))
    for hdr, ent in ((os.path.join(ROOT, "ps5-app", "onconsole", "payload_bundle.h"), "nanodns.elf"),
                     (os.path.join(ROOT, "ps4-app", "onconsole", "payload_bundle_ps4.h"), "nanodns.elf")):
        txt = io.open(hdr, encoding="utf-8").read()
        line = [l for l in txt.splitlines() if '"nanodns"' in l and ent in l]
        ok(bool(line), "nanodns is in %s" % os.path.basename(hdr))
        if line:
            ok(" 53," in line[0], "...at port 53", line[0].strip()[:70])

    # ---- qparam() TAKES THE PATH, NOT THE REQUEST -----------------------------------------------
    # Handing it the whole request text still finds a "?" - in the request LINE - so it parses a
    # value with " HTTP/1.1" stuck on the end and silently matches nothing. The console then
    # answered "this build does not carry that one" about a payload it was holding. Every other
    # caller in both files passes rawpath; this makes sure they keep doing that.
    for src in (os.path.join(ROOT, "ps5-app", "onconsole", "server.c"),
                os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")):
        txt = io.open(src, encoding="utf-8").read()
        bad = re.findall(r"qparam\(\s*req\s*,", txt)
        ok(not bad, "no route reads a query parameter out of the raw request",
           "%s: %d call(s)" % (os.path.basename(src), len(bad)))

    # ---- A DEVICE WITHOUT THE FILES IS STILL PART OF THE FLEET ----------------------------------
    # The owner put the exe on a second PC and every tile read "not on this PC" with no status at
    # all - while the console next to it was carrying every payload and running half of them.
    # "This PC does not have it" and "nobody has it" are different answers.
    srv = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    ok("fleet_summary" in srv, "a companion advertises what it can hand over to peers")
    ok('"payloads": payloads_have' in srv, "...and it rides the federation reply")
    ok("peer_with(" in srv, "an action can find a peer that holds the file")
    ok("ask_peer(" in srv, "...and ask it to do the work")
    ok('it["from"]' in srv, "the list says WHERE each item would come from")
    for fn in ("fleet_summary", "peer_with", "ask_peer", "console_state"):
        ok(hasattr(P, fn), "payloads.%s exists" % fn)
    web = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    # The state line must not be gated on the file being local, or a payload running on the console
    # reads as "not on this PC" from every other machine.
    i = web.find("function phbPaintTile(")
    j = web.find("function phbUpFor(", i)
    seg = web[i:j if j > i else i + 4000]
    # THE FIRST MENTION OF EACH, not any mention: a version of this check that looked for the
    # ternary inside the payload branch still found it after a new `else if(!it.here)` was inserted
    # in FRONT of that branch - so it passed while the regression was present. Perturbed and
    # watched, which is how that was noticed.
    # (3.99: "not reachable" is `absent` - not here AND nothing this PC could fetch it from - and
    # it is worked out once, above the chain. The order the chain tests things in is unchanged.)
    ok("var absent=(!it.here && !phbCanFetchFor(it));" in seg,
       "the tile calls something unreachable only when nobody can get it",
       "a file this PC can fetch is one press away, not out of reach")
    chain = seg[seg.find("var state;"):]
    a = chain.find("it.live===true")
    b = chain.find("absent?")
    ok(a >= 0, "the tile decides a payload's running state")
    ok(b >= 0, "...and has a case for the bytes not being reachable")
    ok(a >= 0 and b >= 0 and a < b,
       "the running state is decided BEFORE the where-is-the-file case",
       "live at %d, not-here at %d" % (a, b))

    # ---- THE CATALOGUE IS SMALL ENOUGH TO SHIP EVERYWHERE --------------------------------------
    # It rides inside both ELFs through gen_web_bundle.py's assets/ allow-list.
    sz = os.path.getsize(CAT)
    ok(sz < 200 * 1024, "the catalogue is small enough to embed", "%d bytes" % sz)

    # ---- EVERY CURATED ENTRY IS REACHED --------------------------------------------------------
    # A curated key nothing matches is a port, an upstream and a warning that silently do nothing.
    # ASKED OF THE REAL RESOLVER, not of a copy of its rules. There are four ways a curated entry
    # is reached - its key as a title id, its key as an item id, its key as the slug of the folder
    # name, and the title id it declares - and this check used to know two of them. Three entries
    # then went unreachable-looking the moment their items started being identified by title id
    # instead of folder slug, while they were in fact matching perfectly.
    cur = json.load(io.open(CURATED, encoding="utf-8"))
    _scanned = P.scan(P.source_root({}), cur)
    P.apply_curated(_scanned, cur)
    _used = set((i["kind"], i.get("curated_key")) for i in _scanned if i.get("curated_key"))
    _offered = set((i["kind"], i.get("id")) for i in items if i.get("have") is False)
    for kind, table in (("payload", cur["payloads"]), ("homebrew", cur["homebrews"])):
        for key, ent in table.items():
            if (kind, key) in _used:
                continue
            # An entry for something NOT downloaded yet is reached by available_items() instead,
            # and that is the whole point of it - so it counts as reached, by the other lane.
            ident = P.slug((ent or {}).get("title") or key) or key
            ok((kind, ident) in _offered or (kind, key) in _offered,
               "curated entry is reached, by the scan or by the offer list",
               "%s/%s" % (kind, key))

    # ---- ONE FLEET: EVERY DEVICE, INCLUDING FOR OUR OWN ARTIFACTS ------------------------------
    # The owner put the exe on a second PC and read "Not on this PC" on our own shop tile, in both
    # console sections, while the console beside it was plainly running it. Three separate defects
    # met there, and each one is pinned on its own because fixing any two still leaves a wrong tile.
    eng = io.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    srv = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()

    # (1) THE EXE CARRIES THE PS4 ELF, so a PC with no source folder still holds those bytes.
    ok("def bundled_ours(" in eng, "our own artifacts have a second home: inside the exe")
    ok('"ps4-elf"' in eng and "_MEIPASS" in eng,
       "...resolved from the frozen bundle server.py already ships")
    _NXT = chr(10) + "def "
    _lp = eng.split("def local_path(", 1)[1].split(_NXT, 1)[0]
    ok("bundled_ours(item)" in _lp, "...and local_path falls back to it for an `ours` item")
    ok("frozen" in eng.split("def bundled_ours(", 1)[1].split(_NXT, 1)[0],
       "...only when frozen, so a dev checkout cannot claim a build it has not made")

    # (2) WHAT WE ADVERTISE INCLUDES OUR OWN. The PS5 ELF is 34 MB and deliberately not bundled, so
    # a second PC can only ever get it from the PC that built it - which means offering it.
    _fs = eng.split("def fleet_summary(", 1)[1].split(_NXT, 1)[0]
    ok('it.get("ours")' not in _fs.split("out.append", 1)[0],
       "our own artifacts are advertised to peers, not skipped")
    ok("not local_path(cfg, it)" in _fs, "...and what we cannot reach is still not advertised")

    # (2b) A PEER STANDS IN FOR OUR OWN APP WHATEVER BUILD IT HOLDS. A second PC's baked catalogue
    # records the size our ELF was when ITS exe was built, so requiring a byte-exact match made the
    # tile say "nobody has this" about a file on the same LAN. For a third-party payload the strict
    # match must stay: a peer holding a different ftpsrv is not a substitute for the one described.
    sys.path.insert(0, os.path.join(ROOT, "companion"))
    import payloads as _P
    _peer = [{"online": True, "name": "OTHER",
              "payloads": [{"id": "pkg-mutant-shop", "platform": "PS5", "size": 45350920},
                           {"id": "ftpsrv", "platform": "PS5", "size": 999}]}]
    ok(_P.peer_with(_peer, {"id": "pkg-mutant-shop", "platform": "PS5",
                            "size": 34139632, "ours": True}) is not None,
       "a peer offering a DIFFERENT build of our own app still counts")
    ok(_P.peer_with(_peer, {"id": "ftpsrv", "platform": "PS5", "size": 123}) is None,
       "...but a third-party payload still needs the byte-exact build")
    ok(_P.peer_with(_peer, {"id": "pkg-mutant-shop", "platform": "PS4",
                            "size": 0, "ours": True}) is None,
       "...and the platform is still part of the match")

    # (3) THE FEDERATION FLAG MUST NOT REPORT A CONFIG FIELD THAT GATES NOTHING. It said False on a
    # fully-paired machine, which is what sent the owner looking for a pairing fault that was not
    # there. Auto-discovery is unconditional; `enabled` now answers "are we federated?".
    _pr = srv.split('if path == "/api/federation/peers":', 1)[1][:1200]
    ok('"enabled": bool(_known)' in _pr,
       "/api/federation/peers reports whether peers were actually found")
    ok('"discovery": True' in _pr, "...and says discovery is always on")

    # ---- A MISSING FOLDER IS MADE, NOT REPORTED ------------------------------------------------
    # The owner's complaint: "our app is not creating the folders it needs in the users pc ... our
    # app needs to be intelligent about everything and if it doesnt find them it creates them."
    _d = tempfile.mkdtemp()
    try:
        _root = os.path.join(_d, "Mutant Payloads & HomeBrews")
        _r = _P.ensure_source_tree({"payloads": {"root": _root}})
        ok(_r.get("ok"), "the payloads tree is created when it is missing")
        # DERIVED, NOT HARD-CODED. scan() walks (Payloads|Homebrews) x PLATFORMS, so the folders
        # that get CREATED and the folders that get READ are checked against each other - a test
        # that re-listed the four names by hand would keep passing if scan() started looking
        # somewhere else.
        _want = set()
        for _top in ("Payloads", "Homebrews"):
            for _plat in _P.PLATFORMS:
                _want.add(os.path.join(_top, _plat))
        ok(set(_P.SOURCE_LAYOUT) == _want,
           "...and the layout it creates is the one scan() walks",
           "created %s" % sorted(_P.SOURCE_LAYOUT))
        for _sub in _want:
            ok(os.path.isdir(os.path.join(_root, _sub)), "...%s exists on disk" % _sub)

        # AN EMPTY FOLDER IS NOT AN EMPTY CATALOGUE. This is the regression creating the folder
        # introduced: a PC with no folder used to fall into the "not a directory" branch and serve
        # the BAKED catalogue, which is what puts the whole fleet's payloads in front of a second
        # PC that holds none of the files. Create the folder and that branch stops being taken.
        _cat, _sig = _P.live_catalog({"payloads": {"root": _root}}, os.path.join(ROOT, "web"))
        ok(len(_cat.get("items") or []) > 0,
           "a freshly created, EMPTY folder still shows the fleet's payloads",
           "%d items" % len(_cat.get("items") or []))
    finally:
        shutil.rmtree(_d, ignore_errors=True)

    # ---- THE PANEL HEADER IS IN THE OWNER'S ORDER ----------------------------------------------
    # Back, the console toggle, the title, the updates dropdown, the close.
    _ui = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _hd = _ui.split('<header class="sethead phbhead">', 1)[1].split("</header>", 1)[0]
    _order = []
    for _id, _name in (("backPHB", "back"), ("phbTabs", "tabs"), ("phb_title", "title"),
                       ("phbUpdrop", "updates"), ("closePHB", "close")):
        _order.append((_hd.find(_id), _name))
    ok(all(i >= 0 for i, _n in _order), "every header control is present",
       ", ".join("%s@%d" % (n, i) for i, n in _order))
    ok(_order == sorted(_order), "the header row reads back, tabs, title, updates, close",
       " -> ".join(n for _i, n in sorted(_order)))

    # ---- THE DRAWER LEAVES #phb WHEN IT OPENS, SO ITS CSS MUST NOT BE SCOPED TO IT --------------
    # placeMenu() re-parents to <body> (any transform on an ancestor breaks position:fixed, and
    # .sheet's overflow-y:auto clips an absolute child - measured at 310px of a nine-row drawer).
    # One open/close serves both drawers now, so the head id is an argument rather than a literal.
    ok('placeMenu(b,$("#"+headId),true)' in _ui,
       "a drawer is placed by placeMenu, not by CSS offsets",
       "...and with below=true, so a dropdown drops DOWN - its pill is in the panel header and "
       "the default preference is upward, which flew the list to the top of the screen")
    ok('phbDropOpen("phbUpdrop","phbUps","phbUpdHead"' in _ui and
       'phbDropOpen("phbGetdrop","phbGets","phbGetHead"' in _ui,
       "...and both drawers pass their own head to it")
    ok(".phbups{position:fixed" in _ui, "...and is position:fixed")
    ok("#phb .phbups" not in _ui,
       "...and no rule scopes it to #phb, which it is no longer inside when open")
    ok("phbUpdOpen(false)" in _ui.split("function _showPHB", 1)[1][:600],
       "closing the panel closes the drawer, which <body> would otherwise keep showing")

    # ---- TWO MESSAGES THE OWNER ASKED TO BE RID OF ---------------------------------------------
    ok("phb_upd_private" not in _ui,
       "the \"our releases are private for now\" message is gone, from the code and all 15 dictionaries")
    ok("phb_where" not in _ui,
       "the \"that folder is not on this PC\" message is gone - the folder is created instead")

    # ---- "INSTALLED" MEANS THE GAME'S DATA IS THERE ---------------------------------------------
    # The owner pressed Install on a homebrew the console did not have, was told "Done", and then
    # saw it listed as Installed. The title list was built from /user/appmeta, which is artwork: it
    # is written early, left behind by a failed install, and survives a database reset - the same
    # thing that once reported 53 titles installed on a console holding none of them.
    _ps5c = io.open(os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), encoding="utf-8").read()
    _ps4c = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"), encoding="utf-8").read()
    for _name, _src in (("PS5", _ps5c), ("PS4", _ps4c)):
        _fn = _src.split("static int app_ids_json(char *out, size_t outsz) {", 1)[1].split("\nstatic ", 1)[0]
        ok("APPMETA_ROOTS" not in _fn,
           "%s: the installed-title list is not read from appmeta" % _name)
        # THE CALL, NOT A MENTION OF IT. Testing for the bare function name passed with the guard
        # deleted, because the comment above the guard names the function too - a check that a
        # comment can satisfy is not a check.
        ok("title_has_data(de->d_name)" in _fn or "installed_app_pkg(de->d_name)" in _fn,
           "%s: ...it requires the title's own app.pkg" % _name)
    # A MOUNTED TITLE HAS NO app.pkg AND NEVER WILL - nothing was installed, the container is
    # mounted in place. ShadowMount leaves mount.lnk for exactly that, and this server already
    # looks for it elsewhere. RetroArch is a folder app and would otherwise read "not installed"
    # while sitting on the home screen.
    _thd = _ps5c.split("static int title_has_data(", 1)[1].split(_NXT, 1)[0]
    ok("mount.lnk" in _thd, "PS5: a MOUNTED title counts as present too")
    ok("APPMETA_ROOTS" not in _ps5c and "APPMETA_ROOTS" not in _ps4c,
       "neither console still defines the appmeta roots")

    # ---- A RUNNING PROGRAM KNOWS ITS OWN VERSION ------------------------------------------------
    # The catalogue baked into an ELF records what the owner's folder held when that ELF was built,
    # so it is one release behind by construction: a console running 3.87.0 said "Running - 3.86.0"
    # and was offered an update it already had.
    # BOUNDED ON THE END OF THE REPLY, NOT ON A BYTE COUNT. This read the first 1600 bytes
    # after the opening brace, which is a magic number about how long the comments inside that
    # snprintf happen to be - adding one broke a check about something else entirely. The reply
    # has a real end: `state` is its last field.
    # (3.99.5: the reply is built in a heap buffer and `state` may be spliced in as "%s", so the
    # end is the field's name, whatever follows it.)
    def _reply_block(src, name):
        b = src.split('on_console\\":true,\\"platform\\":\\"%s' % name, 1)[1]
        return b[:b.index('\\"state\\":')]
    for _name, _src in (("PS5", _ps5c), ("PS4", _ps4c)):
        _blk = _reply_block(_src, _name)
        ok('shop_version' in _blk, "%s: /api/payloads reports the build that is answering" % _name)
    _ps4blk = _reply_block(_ps4c, "PS4")
    ok('\\"bundled\\":%d' in _ps4blk, "the PS4 reply carries `bundled`, like the PS5's")

    _ui = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    ok("PHB.consoleVer" in _ui, "the page keeps the console's own version")
    ok("it.ours && on && PHB.consoleVer" in _ui,
       "...and our own tile shows it while the shop is running")

    # ---- NOT HAVING A FILE IS A REASON TO FETCH IT ----------------------------------------------
    # A second PC answered "that file is not on this PC, so there is nothing to replace" for every
    # update it offered - live_catalog falls back to the baked catalogue when the folder is empty,
    # so a companion with no folder lists everything and could take none of it.
    _eng = io.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    _da = _eng.split("def download_asset(", 1)[1].split("\ndef ", 1)[0]
    ok('return False, "That file is not on this PC' not in _da,
       "an update no longer refuses because the file is absent")
    # ...and it lands IN THE OWNER'S FOLDER, which is the whole of the next check. Asserting the
    # name of a local variable here said nothing about where the bytes go; this drives the real
    # function and then looks on disk.
    _d4 = tempfile.mkdtemp()
    _real_bundled = _P.bundled_ours
    try:
        _root4 = os.path.join(_d4, "folder")
        _P.ensure_source_tree({"payloads": {"root": _root4}})
        _cfg4 = {"payloads": {"root": _root4}}
        # THE EXE'S OWN COPY, somewhere else entirely - this is PyInstaller's temp extraction
        # directory in the real thing, and it is what local_path() answers with when the folder has
        # no copy of its own.
        _meipass = os.path.join(_d4, "_MEI12345", "ps4-elf")
        os.makedirs(_meipass)
        _bund = os.path.join(_meipass, "PKG-MUTANT-SHOP-PS4.elf")
        with io.open(_bund, "wb") as f:
            f.write(b"\x7fELF PKG MUTANT SHOP var APP_VERSION=\"3.90.0\" old")
        _P.bundled_ours = lambda it: (_bund if (it or {}).get("file") ==
                                      "PKG-MUTANT-SHOP-PS4.elf" else None)
        _newelf = os.path.join(_d4, "release-PKG-MUTANT-SHOP-PS4.elf")
        with io.open(_newelf, "wb") as f:
            # A REAL ELF BEGINS \x7fELF, and from 3.99.0 a download is checked for it: a host
            # that answers 200 with an error page used to be saved as the payload.
            f.write(b"\x7fELF PKG MUTANT SHOP var APP_VERSION=\"3.99.9\" new")
        _item4 = {"id": "pkg-mutant-shop", "platform": "PS4", "ours": True, "kind": "payload",
                  "file": "PKG-MUTANT-SHOP-PS4.elf", "marker": "PKG MUTANT SHOP",
                  "title": "PKG MUTANT SHOP",
                  "path": "Payloads/PS4/pkg mutant shop/PKG-MUTANT-SHOP-PS4.elf"}
        _asset4 = {"name": "PKG-MUTANT-SHOP-PS4.elf", "size": os.path.getsize(_newelf),
                   "url": "file:///" + _newelf.replace(os.sep, "/")}
        _ok4, _msg4, _ver4 = _P.download_asset(_cfg4, _item4, _asset4)
        _want = os.path.join(_root4, "Payloads", "PS4", "pkg mutant shop",
                             "PKG-MUTANT-SHOP-PS4.elf")
        ok(_ok4, "an update with no copy in the folder still downloads", _msg4)
        ok(os.path.exists(_want), "...and the bytes land in the OWNER'S FOLDER", _want)
        # THE BUG THIS REPLACES: the download went next to the bundled copy - inside the running
        # exe's temp directory - so it reported the new version, vanished with the process, and the
        # panel offered the same update for ever.
        ok(not os.path.exists(os.path.join(_meipass, "PKG-MUTANT-SHOP-PS4.elf.part")),
           "...and nothing was written beside the copy inside the app")
        ok(io.open(_bund, "rb").read().endswith(b"old"),
           "...the copy the app carries is left exactly as it was")
        ok(_ver4 == "3.99.9", "...and the version reported is the one now in the folder", _ver4)

        # AND THE FOLDER'S FINGERPRINT MOVED, which is what the panel polls. The owner's report was
        # "it says Done and then shows the update again"; measured, the fingerprint had not changed
        # at all, because nothing inside the scanned tree had.
        ok(_P.folder_sig(_root4) != _P.folder_sig(os.path.join(_d4, "nope")),
           "...so the folder the panel watches has really changed")
    finally:
        _P.bundled_ours = _real_bundled
        shutil.rmtree(_d4, ignore_errors=True)

    # ---- A SHIPPED ENTRY MUST NOT CLAIM IT READ A FILE ------------------------------------------
    # The catalogue is baked by scanning the author's folder at build time, so its `version` is a
    # release behind by construction and `version_from` says "file" about a file on another
    # computer. On a PC that did not hold our PS4 payload that read as "3.89.0 -> v3.90.0" while
    # the app itself was already 3.90.0 and carrying 3.90.0 inside it.
    _d5 = tempfile.mkdtemp()
    _real_bundled5 = _P.bundled_ours
    try:
        _b5 = os.path.join(_d5, "PKG-MUTANT-SHOP-PS4.elf")
        with io.open(_b5, "wb") as f:
            f.write(b"\x7fELF PKG MUTANT SHOP var APP_VERSION=\"3.90.0\"")
        _baked5 = {"items": [
            {"id": "pkg-mutant-shop", "platform": "PS4", "ours": True,
             "file": "PKG-MUTANT-SHOP-PS4.elf", "version": "3.89.0", "version_from": "file"},
            {"id": "ftpsrv", "platform": "PS5", "version": "1.16", "version_from": "file"}]}
        _P.bundled_ours = lambda it: (_b5 if (it or {}).get("file") ==
                                      "PKG-MUTANT-SHOP-PS4.elf" else None)
        _m5 = _P._merged(_baked5, {"items": []})
        _by = {(i["id"], i["platform"]): i for i in _m5["items"]}
        _mine = _by[("pkg-mutant-shop", "PS4")]
        ok(_mine["version"] == "3.90.0",
           "a shipped entry reports the version the app actually CARRIES", _mine["version"])
        ok(_mine["version_from"] == "bundled",
           "...and says the number came from the app, not from a file here",
           _mine["version_from"])
        ok(_by[("ftpsrv", "PS5")]["version_from"] == "shipped",
           "...and one with nothing to read says 'shipped' rather than 'file'",
           _by[("ftpsrv", "PS5")]["version_from"])
        # The live entry still wins outright - that is what _merged is for.
        _m6 = _P._merged(_baked5, {"items": [
            {"id": "pkg-mutant-shop", "platform": "PS4", "ours": True,
             "version": "4.0.0", "version_from": "file"}]})
        _mine6 = [i for i in _m6["items"] if i["id"] == "pkg-mutant-shop"][0]
        ok(_mine6["version"] == "4.0.0" and _mine6["version_from"] == "file",
           "...while a file that IS in the folder still describes itself")
        # ONE PROJECT, TWO PROGRAMS. RArch publishes its front end and its 116 cores as two
        # packages with two title ids in ONE release, and this merge recognised a program by its
        # title id OR its repo - so the second baked row simply replaced the first under the
        # shared repo key, and a live offer for either one matched whichever had won. The rule is
        # that two rows which BOTH know their id and name different ones are different programs;
        # a row that does not know its id still matches on the repo, which is what that key was
        # added for.
        # THE SHAPE THE OWNER WILL ACTUALLY MEET: an installed app whose baked catalogue was
        # built before the second program existed, and a live offer for that second program. The
        # tid key finds nothing, so the repo key answers - and it used to answer with the OTHER
        # program, which both swallowed the new row and marked the installed one as "not on this
        # PC". Deterministic in either key order, which is why it is written this way round.
        _bakedR = {"items": [
            {"id": "rarch", "platform": "PS4", "title_id": "BGEN00070", "kind": "homebrew",
             "repo": "gen04177/rarch-ps4", "have": True, "path": "Homebrews/PS4/a/a.pkg"}]}
        _mR = _P._merged({"items": [dict(_x) for _x in _bakedR["items"]]}, {"items": [
            {"id": "rarch-cores", "platform": "PS4", "title_id": "BGEN00071", "kind": "homebrew",
             "repo": "gen04177/rarch-ps4", "offer": True, "have": False, "path": ""}]})["items"]
        _tids = sorted(str(i.get("title_id") or "") for i in _mR)
        ok(_tids == ["BGEN00070", "BGEN00071"],
           "a second program from a project already in the catalogue keeps its own row",
           "got %s" % _tids)
        _byt = {str(i.get("title_id") or ""): i for i in _mR}
        ok(_byt.get("BGEN00070", {}).get("have") is not False,
           "...and the one that IS here is not marked absent by the other one's offer",
           repr(_byt.get("BGEN00070")))
        # ...AND THE COLLAPSE IT WAS WRITTEN FOR STILL HAPPENS. An offer that knows only the
        # project it came from must still meet the real entry that knows the id.
        _mN = _P._merged({"items": [
            {"id": "nanodns", "platform": "PS5", "title_id": "", "repo": "drakmor/nanoDNS",
             "have": True, "path": "Payloads/PS5/nanodns/nanodns.elf"}]},
            {"items": [{"id": "nanodns", "platform": "PS5", "repo": "drakmor/nanoDNS",
                        "offer": True, "have": False, "path": ""}]})["items"]
        ok(len(_mN) == 1 and _mN[0].get("path"),
           "...while one program described twice is still one row",
           "got %d row(s)" % len(_mN))
    finally:
        _P.bundled_ours = _real_bundled5
        shutil.rmtree(_d5, ignore_errors=True)
    ok("had_old" in _da, "...and does not try to back up a file that was never there")

    # ---- A 200 {} IS NOT AN EMPTY LIST ----------------------------------------------------------
    # Neither console implements /api/payloads/updates, and an unknown route answers 200 {}. The
    # page read that as "checked, nothing found" and said everything was up to date.
    ok("r.items !== undefined" in _ui,
       "the page tells 'could not check' apart from 'nothing to update'")
    ok("phbSelfCheck" in _ui and "api.github.com" in _ui,
       "...and a console with no companion asks GitHub from the page, which has TLS")
    ok("phb_upd_cantcheck" in _ui, "...and says so when even that fails")

    # ---- "DONE" WAS SAID BEFORE A BYTE MOVED ----------------------------------------------------
    _do = _ui.split("function phbDo(", 1)[1].split("\nfunction ", 1)[0]
    ok('act==="install"' in _do and "phb_queued" in _do,
       "an install reports that it was queued, not that it is done")

    # ---- A STALE CONSOLE ID MUST NOT PIN A DEAD ADDRESS FOR EVER ------------------------------
    # The owner's PS4 moved address AND regenerated its id, so the saved pair matched nothing: the
    # id-first lookup found no candidate and the platform fallback was skipped because an id was
    # merely PRESENT. The companion asked a dead address for days while the console answered on
    # another one - and every PS4 tile in this panel read as unreachable because of it.
    _trk = srv.split("def track_consoles(", 1)[1].split(_NXT, 1)[0]
    ok("want_id not in seen_ids" in _trk,
       "an id nothing on the network reports is treated as no id at all")
    ok("len(cands) == 1" in _trk,
       "...while a second console of the same platform is still refused")

    # ---- ASKING WHAT IT WOULD DO MUST NOT DO IT ------------------------------------------------
    # /api/install grew dry_run after a test suite installed real games on the owner's console.
    # /api/payloads/install builds its own body for that lane and was not copying the flag across,
    # so the trap was reintroduced one layer up - a "dry run" here performed a real install.
    _act = srv.split("def _payloads_act(", 1)[1].split(_NXT, 1)[0]
    ok('"dry_run": body.get("dry_run")' in _act,
       "a homebrew install forwards dry_run to the install lane")

    # ---- A FINISHED JOB IS NOT A RUNNING ONE ---------------------------------------------------
    # `active` outlives a job so its outcome can still be shown. The accept gate knew that; the
    # engine-state route did not, so after the payload installed its own icon at boot the PS4
    # reported "busy" for ever and read as a wedged install lane.
    ok("static int job_running(void)" in _ps4c, "the PS4 has one definition of 'an install is running'")
    _st = _ps4c.split('if (!strcmp(path, "/api/engine/state"))', 1)[1][:1800]
    ok("job_running()" in _st,
       "...and the engine state uses it instead of the bare active flag")
    # A STATE THAT IS NEVER REFRESHED IS A STATE THAT NEVER ENDS. job_refresh() is what turns a
    # finished transfer into "installed"; without it this route reported busy for ever even after
    # the busy test itself was correct.
    ok("job_refresh()" in _st, "...after asking the console what the job is actually doing")

    # ---- THE URL THE CONSOLE IS HANDED MUST BE CLEAN -------------------------------------------
    # BGFT cannot fetch a URL with spaces or brackets in it, and percent-escaping does not help -
    # the PS5's local lane proved that and solved it with a token url. The PC-served lane was still
    # handing over the file's path verbatim, so one space in a folder the owner named "PKGI PS4"
    # was the whole difference between the homebrew that installed and the ones that did not.
    # Measured in the PS4's own log: register failed rc=0x80991400 ... uri=.../PKGI PS4/FPKGi....pkg
    import re as _re
    _bad = _re.compile(r"[^A-Za-z0-9._/-]")
    for _it in items:
        if _it.get("kind") != "homebrew":
            continue
        _k = _P.serve_key(_it)
        ok(not _bad.search(_k),
           "the serve key for %s has nothing a console installer cannot fetch" % _it["title"][:22],
           _k)
        if _it.get("shape") == "pkg":
            ok(_k.endswith(".pkg"),
               "...and a package's key ends in .pkg (a url that does not is refused outright)", _k)
    # Distinct per item, or two homebrews would serve each other's bytes.
    _keys = [_P.serve_key(i) for i in items if i.get("kind") == "homebrew"]
    ok(len(_keys) == len(set(_keys)), "every homebrew serves under its own key",
       "%d keys, %d distinct" % (len(_keys), len(set(_keys))))

    # ---- A FOLDER APP IS INSTALLABLE, NOT A REFUSAL --------------------------------------------
    # RetroArch is an app FOLDER. It goes to the drive ShadowMountPlus watches and mounts itself,
    # which is exactly what a game stored unpacked already does - so it takes that same lane. The
    # registry skipped folder-shaped items, so pressing Install could only ever answer "that is a
    # folder, not a package".
    _reg = srv.split("catalogue not registered", 1)[0]
    _tail = _reg[-1400:]
    ok('_it.get("shape") != "pkg"' not in _tail,
       "folder-shaped homebrews are registered, so the mount lane can find them")
    _act2 = srv.split("def _payloads_act(", 1)[1].split(_NXT, 1)[0]
    ok('"PS5"' in _act2 and "folder app" in _act2,
       "...and a folder is refused only on the console that cannot mount one")
    ok('"backup" if it.get("shape") != "pkg" else "base"' in _act2,
       "...and goes down the backup lane rather than the package lane")

    # ---- AND THE PAGE MUST OFFER IT -------------------------------------------------------------
    # THE GATE ABOVE WAS GREEN WHILE NONE OF THEM COULD BE PRESSED. It asks the server, and the
    # server was right all along: the refusal was in the page, where phbPress() toasted and
    # returned for any homebrew whose shape was not "pkg" - all six PS5 folder apps, every
    # emulator in the panel. Gating one side of a two-sided decision is exactly how that survived
    # a release.
    #
    # So this one RUNS the page's decision instead of reading it. phbActs() is lifted out of
    # web/index.html and executed against items built to be each case, on both lanes.
    import json as _json4
    import subprocess as _sub4
    import tempfile as _tmp4

    def _jsfn(src, name):
        """The text of one function, bounded by its own braces rather than by a blank line."""
        i = src.index("function %s(" % name)
        d, started = 0, False
        for j in range(i, len(src)):
            if src[j] == "{":
                d += 1
                started = True
            elif src[j] == "}":
                d -= 1
                if started and d == 0:
                    return src[i:j + 1]
        return ""

    _uiA = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _acts_src = _jsfn(_uiA, "phbActs")
    _why_src = _jsfn(_uiA, "phbWhyNot")
    # THE REAL SOURCE GATE, not a stub. phbActs and phbWhyNot both ask phbHasUpstream now, because
    # "is there anywhere to fetch this from" stopped being the same question as "does it have a
    # GitHub project": FPKGi publishes on pkg-zone, per console. Stubbing it would be asserting
    # that this harness is right rather than that the page is.
    _up_src = _jsfn(_uiA, "phbHasUpstream")
    _skey_src = _jsfn(_uiA, "phbSourceKey")
    # phbWhyNot asks this too, now that a console can say it cannot reach an https host.
    _canf_src = _jsfn(_uiA, "phbConsoleCanFetch")
    # ...and phbActs asks whether the PC that is answering could go and get the thing.
    _canf_src += "\n" + _jsfn(_uiA, "phbCanFetchFor")
    ok(bool(_acts_src) and bool(_why_src),
       "the page decides what a tile offers in one named place")

    # (label, lane, item, must offer, must NOT offer)
    _CASES = (
        ("a PS5 folder app not installed", False,
         {"kind": "homebrew", "shape": "folder", "platform": "PS5", "here": True,
          "installed": False, "title_id": "PPSA50011"}, ["install"], ["get"]),
        ("a PS5 folder app already installed", False,
         {"kind": "homebrew", "shape": "folder", "platform": "PS5", "here": True,
          "installed": True}, ["install"], []),
        ("a PS5 folder app with no way to tell", False,
         {"kind": "homebrew", "shape": "folder", "platform": "PS5", "here": True,
          "installed": None}, ["install"], []),
        ("a PS5 package homebrew", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": True,
          "installed": False}, ["install"], []),
        ("a PS4 package homebrew", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS4", "here": True,
          "installed": False}, ["install"], []),
        ("a stopped payload", False,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": True,
          "live": False}, ["run", "send"], []),
        ("a running payload", False,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": True,
          "live": True}, ["run", "send"], []),
        ("a payload no PC holds", False,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": False,
          "live": None}, ["run"], ["send"]),
        # SOMETHING NOBODY HOLDS YET, THAT THIS PC CAN FETCH, IS INSTALLED BY THE SAME VERB.
        # This row used to expect NOTHING - "a tile offers nothing for something nobody holds,
        # and says so" - and that rule is what a friend on a fresh PC ran into: every homebrew
        # tile answered "Not on this PC" with the companion running, and the owner's words were
        # that it "should download what it needs directly from the repo source". The verb is
        # still Install, not a third one: the PC downloads it first and carries on.
        ("something nobody has, with an upstream", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "repo": "someone/thing", "installed": None}, ["install"], ["get", "send"]),
        ("something nobody has, carried by the app itself", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "bundled": "seed/PS5/X.pkg", "installed": None}, ["install"], ["get"]),
        ("something nobody has, whose project publishes no build", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "repo": "someone/thing", "source_only": True, "installed": None}, [],
         ["install", "get"]),
        ("a folder app nobody has, aimed at a PS4", False,
         {"kind": "homebrew", "shape": "zip", "platform": "PS4", "here": False,
          "repo": "someone/thing", "installed": None}, [], ["install"]),
        # A FILE THAT IS PLACED HAS ONE VERB, and only where a PC delivers it.
        ("a placed file this PC holds", False,
         {"kind": "payload", "shape": "file", "platform": "PS5", "here": True,
          "place": "/data/x.zip", "live": None}, ["send"], ["run", "get"]),
        ("a placed file nobody holds, with an upstream", False,
         {"kind": "payload", "shape": "file", "platform": "PS5", "here": False,
          "place": "/data/x.zip", "repo": "someone/thing", "live": None}, ["send"], ["run"]),
        ("a placed file, console answering alone", True,
         {"kind": "payload", "shape": "file", "platform": "PS5", "here": False,
          "place": "/data/x.zip", "repo": "someone/thing", "live": None}, [],
         ["send", "run", "install"]),
        ("something nobody has and no upstream", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "installed": None}, [], ["install", "get"]),
        ("a folder app aimed at a PS4", False,
         {"kind": "homebrew", "shape": "folder", "platform": "PS4", "here": True,
          "installed": False}, [], ["install"]),
        # THE CONSOLE ALONE HAS TWO VERBS AND NO MORE. /api/payloads/send and /api/payloads/get
        # live on the companion only, and a route on one server and not the other is a silent
        # dead button.
        ("a payload, console answering alone", True,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": True,
          "live": False}, ["run"], ["send", "get"]),
        ("a package the console can reach", True,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": True,
          "installed": False}, ["install"], ["get"]),
        ("a folder app, console answering alone", True,
         {"kind": "homebrew", "shape": "folder", "platform": "PS5", "here": True,
          "installed": False}, [], ["install"]),
        # `here` ON THAT LANE IS THE CONSOLE'S OWN LIST, and these two are not on it. A helper ELF
        # lives in the owner's folder and is never bundled into the ELF; our own entry is the
        # program serving the page rather than a file in the payload directory. The console answers
        # "This build does not carry that one" for both, so Run must not be offered for either.
        ("a payload the console does not carry", True,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": False,
          "live": False, "helper_for": "PPSA97358"}, [], ["run", "send", "get"]),
        ("our own entry on a console with no PC awake", True,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": False,
          "live": True, "ours": True}, [], ["run", "send", "get"]),
        # THE OWNER'S COMPLAINT, IN ONE ROW. The console has it installed; no machine the app can
        # see holds the package. There is nothing to press - and the one thing it must not say is
        # that the thing is absent.
        ("an installed homebrew whose bytes are on no machine", False,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS4", "here": False,
          "installed": True}, [], ["install", "get"]),
        # AND THE JAILBREAK LAYER NEVER ACTS ON ONE PRESS. On this lane it has exactly one verb,
        # so without the layer rule a single press started kstuff.
        ("a stopped jailbreak-layer payload, console answering alone", True,
         {"kind": "payload", "shape": "elf", "platform": "PS5", "here": True,
          "live": False, "layer": "jailbreak"}, ["run"], ["send", "get"]),
        # A PROJECT THAT PUBLISHES SOMEWHERE OTHER THAN GITHUB IS STILL FETCHABLE. FPKGi's builds
        # come from pkg-zone, per console, and every one of these gates used to read `it.repo` -
        # so an entry pointed there answered "a PC running this app has to fetch it" on a console
        # that could fetch it perfectly well. The pair below is the whole of that rule: a direct
        # source is enough on its own, and an entry with NEITHER still offers nothing.
        # here:False ON PURPOSE - a package the console ALREADY holds is offered Install by the
        # branch above this one, so a case with here:True would pass whatever the source gate
        # said. Not on the console is the only state in which the upstream decides.
        ("a package with a direct source and no GitHub project", True,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "installed": False,
          "source_index": "https://pkg-zone.com/details/PKGI13337",
          "source_match": "/download/ps5/PKGI13337/"}, ["install"], ["get", "send"]),
        ("a package with half a direct source is not fetchable", True,
         {"kind": "homebrew", "shape": "pkg", "platform": "PS5", "here": False,
          "installed": False,
          "source_index": "https://pkg-zone.com/details/PKGI13337"}, [], ["install"]),
    )

    # THE REAL phbPress RUNS. It only ever calls toast, phbPaintTile and phbDo, so those three are
    # stubbed and what it DID is recorded. Asserting the text of the condition inside it - which
    # is what this used to do - proves a line was typed, not that a press does anything.
    _press_src = _jsfn(_uiA, "phbPress")
    # THE REAL ONES, not stubs: phbActs now asks phbHelpers which helper ELFs belong to the item
    # it is deciding about, and names them with phbHelperName. Stubbing either would be asserting
    # that this harness is right rather than that the page is.
    _help_src = _jsfn(_uiA, "phbHelpers")
    _hname_src = _jsfn(_uiA, "phbHelperName")
    _js = ("var PHB={onConsole:false,choice:\"\",items:[],tls:\"ok\"};\n"
           "function t(k){return k;}\n"
           "var DID=\"\";\n"
           "function toast(m){DID=\"toast:\"+m;}\n"
           "function phbPaintTile(){DID=\"ask\";}\n"
           "function phbDo(i,b,a){DID=\"do:\"+a;}\n"
           + _skey_src + "\n" + _up_src + "\n" + _canf_src + "\n"
           + _help_src + "\n" + _hname_src + "\n"
           + _acts_src + "\n" + _why_src + "\n" + _press_src + "\n"
           + "var C=" + _json4.dumps([[c[0], c[1], c[2]] for c in _CASES]) + ";\n"
           + "var out=[];\n"
           "C.forEach(function(c){ PHB.onConsole=c[1]; PHB.choice=\"\";\n"
           "  var it=c[2]; it._k=\"k\";\n"
           "  var a=phbActs(it);\n"
           "  DID=\"\"; phbPress(it,{});\n"
           "  out.push({label:c[0], keys:a.map(function(x){return x.k;}),\n"
           "            words:a.map(function(x){return x.w;}),\n"
           "            did:DID,\n"
           "            why:a.length?'':phbWhyNot(it)}); });\n"
           "console.log(JSON.stringify(out));\n")
    _f4 = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _f4.write(_js)
    _f4.close()
    try:
        _r4 = _sub4.run(["node", _f4.name], capture_output=True, text=True, timeout=90)
    except Exception as _e4:
        _r4 = None
        ok(False, "the tile's own decision can be run", "node: %s" % _e4)
    if _r4 is not None:
        ok(_r4.returncode == 0, "the tile's own decision runs clean",
           (_r4.stderr or "")[:400])
        if _r4.returncode == 0:
            _got4 = _json4.loads(_r4.stdout)
            for _c, _g in zip(_CASES, _got4):
                _label, _lane, _item, _must, _mustnot = _c
                _keys = _g["keys"]
                ok(all(m in _keys for m in _must),
                   "%s offers %s" % (_label, " + ".join(_must) or "nothing"),
                   "offered %s" % (_keys or "nothing"))
                ok(not any(m in _keys for m in _mustnot),
                   "...and %s does not offer %s" % (_label, " or ".join(_mustnot) or "-"),
                   "offered %s" % (_keys or "nothing"))
                # A BUTTON WITH NO WORDS ON IT IS NOT AN OFFER.
                ok(all(bool(w) for w in _g["words"]),
                   "...and every button it offers is labelled")
                if not _must:
                    ok(bool(_g["why"]),
                       "...and %s says why there is nothing to press" % _label)
                    ok(_g["did"].startswith("toast:"),
                       "...and pressing %s says so rather than doing nothing" % _label,
                       "it did %r" % _g["did"])
                    # AND THE REASON MUST BE TRUE. "Not on this console" about the program the
                    # reader is looking at is the one sentence here that would be plainly false.
                    if _item.get("live") is True:
                        ok(_g["why"] == "phb_running",
                           "...and a running payload is never reported as absent",
                           "it said %r" % _g["why"])
                    if _item.get("installed") is True:
                        ok(_g["why"] == "phb_installed",
                           "...and an installed homebrew is never reported as absent",
                           "it said %r" % _g["why"])
                else:
                    # 3.96.0'S RULE, WHICH IS THE ONE THE PANEL HAS AGAIN. Written here in the
                    # same shape phbPress has it, so the two cannot drift:
                    #     on = payload ? live===true : installed!==false
                    #     ask when `on`, or when it touches the jailbreak layer
                    # Note what is NOT in it: the number of verbs. It had grown an
                    # `acts.length>1` arm, which meant every tile that picked up a second verb
                    # took two presses - and verbs kept being added, so that was most of them.
                    # A STOPPED payload therefore acts at once, on `run`, exactly as it did at
                    # ca96ce6: phbDo(it, b, "run"). An UNKNOWN state still asks, because reading
                    # null as "not installed" is how one press came to queue a reinstall onto a
                    # console nobody had asked about.
                    _on = (_item.get("live") is True) if _item["kind"] == "payload" \
                        else (_item.get("installed") is not False)
                    _want = ("ask" if (_on or _item.get("layer") == "jailbreak")
                             else ("do:" + _must[0]))
                    ok(_g["did"] == _want,
                       "...and pressing %s %s" % (_label,
                                                  "asks" if _want == "ask" else "does it"),
                       "wanted %r, it did %r" % (_want, _g["did"]))

    # ---- AND THE TILE IT BUILDS FROM THE CONSOLE'S OWN REPLY ------------------------------------
    # On the lane with no PC awake, every field a tile shows is derived from one reply. That
    # derivation was four lines inside a .map() inside a promise chain, and nothing could run it:
    # putting back its old answer - "the ELF carries every payload" - left every check in this
    # file green while the panel offered Run on five files the console cannot start, and said
    # "This build does not carry that one" to each of them.
    _map_src = (_jsfn(_uiA, "phbFromConsole") + "\n"
                + "\n".join(_jsfn(_uiA, _f) for _f in ("phbAppFolder", "phbMajorMinor", "phbNewer", "phbVerSame")))
    _stem_src = _jsfn(_uiA, "phbStem")
    ok(bool(_map_src), "the console-to-tile mapping is a function that can be driven")

    # A reply shaped the way both ELFs send one: `have` is the payload FILES it wrote to its own
    # directory, `kept` the packages it can reach keyed by byte count, `live` what is running.
    _REPLY = {
        "have": [{"n": "ftpsrv.elf", "s": 230640}, {"n": "kstuff.elf", "s": 1737080}],
        "kept": [{"n": "PS5_ITEM00001_v1.14.pkg", "s": 62849024,
                  "p": "/data/pkg-mutant-shop/homebrews/PS5_ITEM00001_v1.14.pkg"}],
        "live": ["kstuff.elf"],
        "apps": ["PPSA50011"],
    }
    _ITEMS = [
        # (label, catalogue entry, here, live, installed)
        ("a bundled payload the console holds",
         {"kind": "payload", "file": "ftpsrv-ps5.elf", "id": "ftpsrv"}, True, False, None),
        ("a bundled payload it is running",
         {"kind": "payload", "file": "kstuff.elf", "id": "kstuff"}, True, True, None),
        ("a helper out of the owner's folder",
         {"kind": "payload", "file": "helper.elf", "id": "xpsemu-helper",
          "helper_for": "PPSA97358"}, False, False, None),
        ("our own entry, which is the running program",
         {"kind": "payload", "file": "PKG-MUTANT-SHOP.elf", "id": "pkg-mutant-shop",
          "ours": True}, False, True, None),
        ("a package the console can reach",
         {"kind": "homebrew", "shape": "pkg", "size": 62849024, "id": "ITEM00001",
          "title_id": "ITEM00001"}, True, None, False),
        ("a package it cannot reach",
         {"kind": "homebrew", "shape": "pkg", "size": 85458944, "id": "PKGI13337",
          "title_id": "PKGI13337"}, False, None, False),
        ("a folder app, whose bytes are on the PC",
         {"kind": "homebrew", "shape": "folder", "size": 44782964, "id": "PPSA50011",
          "title_id": "PPSA50011"}, False, None, True),
        # THE VERSION-DRIFT CASE, which is the one the owner hit. The console holds this package
        # under a path carrying its title id; the size the catalogue recorded is the author's, for
        # an older release, so it is NOT in the kept list. A byte-count match alone could never
        # find it, and on this lane that is the only way a homebrew can be installed at all.
        ("a package the console holds in a different release",
         {"kind": "homebrew", "shape": "pkg", "size": 999999999, "id": "ITEM00001",
          "title_id": "ITEM00001"}, True, None, False),
    ]
    # phbFromConsole leans on phbKeptFor to find the console's copy by title id as well as by
    # byte count, so the harness needs that function too.
    _kept_src = _jsfn(_uiA, "phbKeptFor")
    ok(bool(_kept_src), "the console-copy matcher is a function of its own")
    _js2 = ("function t(k){return k;}\n" + _stem_src + "\n" + _kept_src + "\n" + _map_src + "\n"
            + "var R=" + _json4.dumps(_REPLY) + ";\n"
            + "var IT=" + _json4.dumps([[a, b] for a, b, _c, _d, _e in _ITEMS]) + ";\n"
            + "var live={},kept={},chave={};\n"
              "(R.live||[]).forEach(function(n){ live[phbStem(n)]=1; });\n"
              "(R.kept||[]).forEach(function(e){ if(e&&e.s) kept[e.s]=e.p||e.n; });\n"
              "(R.have||[]).forEach(function(e){ if(e&&e.n) chave[phbStem(e.n)]=1; });\n"
              "var apps=(R.apps||[]).map(function(a){return String(a).toUpperCase();});\n"
              "var out=IT.map(function(p){\n"
              "  var o=phbFromConsole(p[1],live,kept,chave,apps);\n"
              "  return {label:p[0], here:o.here, live:o.live, installed:o.installed,\n"
              "          kept_path:o.kept_path||''}; });\n"
              "console.log(JSON.stringify(out));\n")
    _f5 = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _f5.write(_js2)
    _f5.close()
    _r5 = _sub4.run(["node", _f5.name], capture_output=True, text=True, timeout=90)
    ok(_r5.returncode == 0, "the mapping runs clean", (_r5.stderr or "")[:400])
    if _r5.returncode == 0:
        for _c5, _g5 in zip(_ITEMS, _json4.loads(_r5.stdout)):
            _lbl, _ent, _where, _lv, _inst = _c5
            ok(_g5["here"] is _where,
               "%s: here is %s" % (_lbl, _where), "it said %r" % _g5["here"])
            ok(_g5["live"] is _lv,
               "...and live is %s" % _lv, "%s: it said %r" % (_lbl, _g5["live"]))
            ok(_g5["installed"] is _inst,
               "...and installed is %s" % _inst, "%s: it said %r" % (_lbl, _g5["installed"]))
        # A PACKAGE IS MATCHED BY BYTE COUNT, so the path the console gave has to come back with
        # it - that path is what the install call on this lane is built from.
        ok(_json4.loads(_r5.stdout)[4]["kept_path"].endswith("PS5_ITEM00001_v1.14.pkg"),
           "...and a reachable package carries the path the console gave for it")
    # AN EMPTY TITLE LIST IS "COULD NOT SAY", NOT "NOTHING IS INSTALLED".
    _js3 = _js2.replace('"apps": ["PPSA50011"]', '"apps": []')
    ok(_js3 != _js2, "the no-titles reply can be built")
    _f6 = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _f6.write(_js3)
    _f6.close()
    _r6 = _sub4.run(["node", _f6.name], capture_output=True, text=True, timeout=90)
    if _r6.returncode == 0:
        ok(all(_x["installed"] is None for _x in _json4.loads(_r6.stdout)),
           "a console that listed no titles at all is 'could not say', never 'not installed'")

    # ---- WITH NO PC ANSWERING, ART MUST NEVER BE ASKED OF A PC ---------------------------------
    # `thumb_url` and `icon_url` are a COMPANION's absolute addresses, written onto each title and
    # still served by the console long after that companion has gone. On the lane where no PC
    # answered they are requests that hang rather than fail: measured in the console's browser,
    # every cover pending for ever, nothing painted, nothing fell back to initials either.
    #
    # Run, not read: iconUrl() is a pure function of the game and the page's state.
    _icon_src = _jsfn(_uiA, "iconUrl")
    _full_src = _jsfn(_uiA, "iconUrlFull")
    ok(bool(_icon_src) and bool(_full_src), "the page decides a cover's URL in one place")

    _ART = [
        # (label, state, game, must contain, must NOT contain)
        ("on the console, no PC, a build with thumbnails",
         {"onConsole": True, "health": {"thumb_route": True}, "healthSeen": True, "API": "", "webp": None},
         {"title_id": "PPSA01289", "has_icon": True,
          "thumb_url": "http://10.0.0.76:8710/thumb/PPSA01289.webp",
          "icon_url": "http://10.0.0.76:8710/icon/PPSA01289.png"},
         "/thumb/PPSA01289.jpg", "10.0.0.76"),
        # THE TWO CASES THAT USED TO BE ONE. `health: {}` is what state.health holds before the
        # first reply arrives AND what an older build's reply looks like, and the grid is built
        # before that reply lands - so treating both as "no thumbnail route" sent every cover to
        # the full-size original. Measured on the owner's PS5: 22,993,635 bytes of originals
        # against 2,206,568 of card-sized covers for the same 68 titles, one cover 461,681 against
        # 38,432, and nothing ever re-rendered them. healthSeen is what tells them apart.
        ("on the console, health has not answered yet - guess the small cover",
         {"onConsole": True, "health": {}, "healthSeen": False, "API": "", "webp": None},
         {"title_id": "PPSA01289", "has_icon": True,
          "thumb_url": "http://10.0.0.76:8710/thumb/PPSA01289.webp"},
         "/thumb/PPSA01289.jpg", "10.0.0.76"),
        ("on the console, health HAS answered and names no thumbnail route - take it at its word",
         {"onConsole": True, "health": {}, "healthSeen": True, "API": "", "webp": None},
         {"title_id": "PPSA01289", "has_icon": True,
          "thumb_url": "http://10.0.0.76:8710/thumb/PPSA01289.webp"},
         "/icon/PPSA01289.png", "10.0.0.76"),
        ("a PC is answering, so its thumbnail is the right one",
         {"onConsole": False, "health": {}, "healthSeen": True, "API": "http://10.0.0.76:8710", "webp": None},
         {"title_id": "PPSA01289", "has_icon": True,
          "thumb_url": "http://10.0.0.76:8710/thumb/PPSA01289.webp"},
         "10.0.0.76:8710/thumb/PPSA01289.webp", ""),
    ]
    _js7 = ("var state={}, PROFILE={}, API=null;\n"
            + _icon_src + "\n"
            + "function safeArtUrl(u){ return !!u && /^https?:\\/\\//.test(String(u)); }\n"
            + "var C=" + _json4.dumps([[a, b, c] for a, b, c, _d, _e in _ART]) + ";\n"
            + "var out=C.map(function(c){\n"
              "  state.onConsole=c[1].onConsole; state.health=c[1].health;\n  state.healthSeen=!!c[1].healthSeen;\n"
              "  API=c[1].API; PROFILE.webp=c[1].webp;\n"
              "  return iconUrl(c[2]); });\n"
              "console.log(JSON.stringify(out));\n")
    _f7 = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _f7.write(_js7)
    _f7.close()
    _r7 = _sub4.run(["node", _f7.name], capture_output=True, text=True, timeout=90)
    ok(_r7.returncode == 0, "the cover-URL rule runs clean", (_r7.stderr or "")[:300])
    if _r7.returncode == 0:
        for _c7, _got7 in zip(_ART, _json4.loads(_r7.stdout)):
            _lbl, _st, _g, _must, _never = _c7
            ok(_must in str(_got7), "%s -> %s" % (_lbl, _must), "it asked for %r" % _got7)
            if _never:
                ok(_never not in str(_got7),
                   "...and never a PC that is not answering",
                   "%s asked %r" % (_lbl, _got7))

    # ...and the same for the full-size cover the game panel's banner loads.
    ok("state.onConsole" in _full_src,
       "the full-size cover is not asked of a PC on the console-only lane either",
       "iconUrlFull reads icon_url, which is a companion's address")

    # THE CONSOLES MUST ANSWER THE ROUTE THE PAGE NOW ASKS FOR, and answer it with the original
    # when they have no thumbnail - a 404 would run the cover's error path and leave initials.
    for _src7, _who7 in ((_ps5c, "PS5"), (_ps4c, "PS4")):
        ok('"/thumb/"' in _src7, "the %s serves /thumb/" % _who7)
    # AND THEY MAKE ONE FIRST. The fallback is still there and still matters - a shape
    # shared/pms_thumb.h will not decode, or a title with no art at all - but it is now the THIRD
    # answer, after the cache and after making one on the spot. It used to be the second, and with
    # no PC on the network the cache was always empty, so every card fell back to the full-size
    # 512 px PNG: 25 MB to paint the owner's PS5 library, 7 MB for the PS4's.
    ok("thumb_fill_one" in _ps5c and "thumb_make" in _ps5c,
       "the PS5 makes its own card-sized covers, from the games' own files")
    ok("thumb_fill_one" in _ps4c and "thumb_make" in _ps4c,
       "...and so does the PS4, which with no PC had no small cover at all")
    ok("send_thumb" in _ps5c and "send_icon(fd, tid, req)" in _ps5c,
       "...and the PS5 still falls back to the original rather than 404ing")
    ok("icon_path_for(tid, ip2" in _ps4c,
       "...and so does the PS4")
    ok("thumb_route" in _ps5c and "thumb_route" in _ps4c,
       "...and both say so in /api/health, so an older build is never asked")

    # THE PRESS AND THE ROW READ THE SAME MATRIX. Built separately they drift, which is how a
    # homebrew came to be offered "Send again" and nothing else on a lane where the word for what
    # the button did was "Install".
    _press4 = _jsfn(_uiA, "phbPress")
    ok("phbActs(" in _press4, "the press asks that one place what the item can do")
    _paint4 = _jsfn(_uiA, "phbPaintTile")
    ok("phbActs(" in _paint4, "...and so does the row of buttons it opens")
    ok('it.shape!=="pkg"' not in _press4 and "shape !== \"pkg\"" not in _press4,
       "the press carries no shape refusal of its own")

    # ---- THE REPLY BUFFER MUST FIT ITS PARTS ---------------------------------------------------
    # snprintf truncates in silence. out[2600] held a reply whose parts total about 6.7 KB, so the
    # PS5 answered exactly 2599 bytes of invalid JSON the moment one more field was added - the same
    # shape of failure a 900-byte buffer once caused by cutting a 117-entry title list off at 72.
    # COMMENTS ARE NOT CODE, and this check read one. The note above the buffer explains the bug by
    # naming the old size, so the pattern found "out[2600]" in prose and measured that - which is
    # why shrinking the real buffer back to 2600 left this green. Strip comments first.
    import re as _re2
    # THE WHOLE ROUTE, NOT THE FIRST 9000 BYTES OF IT. The window was a magic number, and the
    # route grew past it: "it was truncated" landed at offset 9024 and this check went red over
    # twenty-four characters, having found nothing wrong. The next route's own `if (!strcmp(path,`
    # is where this one ends, which is the boundary the check actually means - and it keeps the
    # reason the window existed at all, which is that a LATER route declares its own out[340] and
    # would be measured instead.
    # COMMENTS STRIPPED BEFORE THE CUT, not after: a comment 296 bytes into this route quotes
    # `if (!strcmp(path, "/api/payloads"))` while explaining an old bug, so cutting first ended the
    # slice inside the prose and found none of the code.
    _pl = _re2.sub(r"/\*.*?\*/", "", _ps5c, flags=_re2.S)
    _pl = _pl.split('if (!strcmp(path, "/api/payloads"))', 1)[1]
    _cut = _pl.find('if (!strcmp(path, "/api/')
    if _cut > 0:
        _pl = _pl[:_cut]
    # FIRST occurrence of each, not the last. `out` shares a line with esc2 so anchoring on "char "
    # missed it - and a dict comprehension over every match then picked up the NEXT route's own
    # out[340] instead, which made this check pass with the buffer shrunk back to 2600. A check that
    # survives its own perturbation is not a check.
    _sizes = {}
    for _m in _re2.finditer(r"\b(live|have|apps|have_p|esc2|out)\[(\d+)\]", _pl):
        _sizes.setdefault(_m.group(1), int(_m.group(2)))
    _need = sum(v for k, v in _sizes.items() if k != "out")
    ok(_sizes.get("out", 0) >= _need,
       "the /api/payloads reply buffer is at least as big as the parts it concatenates",
       "out=%d, parts=%d %s" % (_sizes.get("out", 0), _need, _sizes))
    ok("it was truncated" in _pl,
       "...and says so if it ever is, instead of sending half a document")

    # ---- ONE DOWNLOAD MUST NOT EMPTY THE SHELF -------------------------------------------------
    # A PC with no folder served the shipped catalogue, so all eighteen tiles appeared and could be
    # pressed. The folder then started being created automatically, so an empty scan became
    # possible - guarded by falling back to the shipped copy when the scan found NOTHING. Then the
    # owner took an update on that PC, one file landed in the new folder, the scan was no longer
    # empty, the guard no longer fired, and the whole panel became that single file: "Nothing here
    # for this console" on the other tab, and no payloads or homebrews anywhere.
    #
    # A folder holding SOME of the items is the ordinary case - it is what every PC looks like
    # between the first download and the last - so this builds exactly that and checks the panel
    # still describes the whole fleet.
    _d2 = tempfile.mkdtemp()
    try:
        _root2 = os.path.join(_d2, "Mutant Payloads & HomeBrews")
        _P.ensure_source_tree({"payloads": {"root": _root2}})
        _sub = os.path.join(_root2, "Payloads", "PS5", "pkg mutant shop")
        os.makedirs(_sub, exist_ok=True)
        _src = os.path.join(ROOT, "ps5-app", "onconsole", "PKG-MUTANT-SHOP.elf")
        if os.path.exists(_src):
            shutil.copy(_src, os.path.join(_sub, "PKG-MUTANT-SHOP.elf"))
        _c2, _s2 = _P.live_catalog({"payloads": {"root": _root2}}, os.path.join(ROOT, "web"))
        _i2 = _c2.get("items") or []
        # EXACTLY THE CATALOGUE, NOT "AT LEAST". `>=` passes for 36 rows as happily as for 29,
        # and that is not hypothetical: a merge that wrote into the memoised shipped catalogue
        # returned 36 rows for this 29-row catalogue, seven programs duplicated, and this
        # assertion was green throughout. A count is either right or it is not.
        ok(len(_i2) == len(items),
           "a folder holding ONE file shows the whole catalogue and nothing twice",
           "%d items with one file present, %d shipped" % (len(_i2), len(items)))
        _plats = {str(i.get("platform") or "").upper() for i in _i2}
        ok({"PS4", "PS5"} <= _plats,
           "...and both consoles still have something to show", "%s" % sorted(_plats))
        # The copy that IS there must be described by the file, not by the shipped record - that is
        # the whole reason for preferring the live entry.
        _ours5 = [i for i in _i2 if i.get("ours") and i.get("platform") == "PS5"]
        ok(bool(_ours5) and _ours5[0].get("version") == _P.ours_version(
            os.path.join(_sub, "PKG-MUTANT-SHOP.elf")),
           "...and the file that is present is described by the file")
    finally:
        shutil.rmtree(_d2, ignore_errors=True)

    # ---- THE APP CAN REPLACE ITS OWN EXE -------------------------------------------------------
    # The panel could update every payload and every homebrew and not the one file running it, so a
    # PC took an update, reported the new version, and stayed the old companion. This drives the
    # real swap: a file:// "release", the actual download, the size and MZ checks, both renames.
    _d3 = tempfile.mkdtemp()
    _real_running = _P.running_exe
    try:
        _exe = os.path.join(_d3, "PKG-MUTANT-SHOP.exe")
        with io.open(_exe, "wb") as f:
            f.write(b"MZ" + b"old build" * 64)
        _newbytes = b"MZ" + b"new build" * 64
        _src3 = os.path.join(_d3, "release.exe")
        with io.open(_src3, "wb") as f:
            f.write(_newbytes)

        # EACH CASE IS ITS OWN RELEASE. update_self() replaces the exe once per release tag - our
        # own entry appears once per console, so "Update all" calls it twice for one release and the
        # second call must not try to move the running image again. Reusing one tag here would make
        # the download-integrity cases below skip the download entirely and pass for the wrong
        # reason, which is how this file found that guard's edge in the first place.
        _tagn = [0]

        def _rel_for(path, size, tag=None):
            if tag is None:
                _tagn[0] += 1
                tag = "v9.9.%d" % _tagn[0]
            return {"tag": tag, "assets": [
                {"name": "PKG-MUTANT-SHOP.exe",
                 "url": "file:///" + path.replace(os.sep, "/"), "size": size}]}

        _P.running_exe = lambda: _exe
        _ok3, _msg3 = _P.update_self({}, _rel_for(_src3, len(_newbytes)))
        ok(_ok3, "the app replaces its own exe", _msg3)
        ok(io.open(_exe, "rb").read() == _newbytes,
           "...and the file under the app's own name IS the new build")
        # The build that was running has to survive under a name of its own: it is the file this
        # process is still executing from, so deleting it at swap time would pull the floor out.
        ok(os.path.exists(_exe + ".old"), "...and the running build is kept aside, not deleted")
        ok(not os.path.exists(_exe + ".new"), "...and no half-finished download is left behind")
        _P.sweep_old_exe()
        ok(not os.path.exists(_exe + ".old"), "...and the next start clears the old build away")

        # A TRUNCATED OR WRONG DOWNLOAD MUST NOT BECOME THE APP. Both of these used to be the way
        # an update lane destroys a working install, and the running build has to be untouched
        # afterwards - not restored, never moved.
        _short = os.path.join(_d3, "short.exe")
        with io.open(_short, "wb") as f:
            f.write(_newbytes[:20])
        _ok4, _msg4 = _P.update_self({}, _rel_for(_short, len(_newbytes)))
        ok(not _ok4 and io.open(_exe, "rb").read() == _newbytes,
           "a short download is refused and the app is left alone", _msg4)
        _html = os.path.join(_d3, "notanexe.bin")
        with io.open(_html, "wb") as f:
            f.write(b"<html>rate limited</html>")
        _ok5, _msg5 = _P.update_self({}, _rel_for(_html, os.path.getsize(_html)))
        ok(not _ok5 and io.open(_exe, "rb").read() == _newbytes,
           "something that is not a Windows program is refused", _msg5)
        ok(not os.path.exists(_exe + ".new"),
           "...and neither refusal leaves a stray file next to the app")

        # Running from source, there is no exe to replace and it must say so rather than guess.
        _P.running_exe = lambda: None
        _ok6, _ = _P.update_self({}, _rel_for(_src3, len(_newbytes)))
        ok(not _ok6, "running from source, there is nothing to replace")

        # TAKING BOTH OF OUR TILES IS ONE UPDATE, NOT TWO. Our own entry appears once per console,
        # so "Update all" calls this twice within a second. The second call used to find the running
        # image already renamed aside by the first and fail trying to move it again - so a PC that
        # had just updated itself perfectly told the owner "Could not set the running app aside
        # (PermissionError)". Measured on the owner's second PC, PS5 row then PS4 row.
        _P.running_exe = lambda: _exe
        _rel7 = _rel_for(_src3, len(_newbytes), tag="v9.9.100")
        _P._swapped_to.clear()
        _okA, _msgA = _P.update_self({}, _rel7)
        # AND THE SLOT THE FIRST SWAP USED IS NOT AVAILABLE TWICE. In the real thing <exe>.old is
        # the image this process is executing from, so it can be neither deleted nor replaced until
        # the process ends - which is what made the second call fail. A directory in its place is
        # the same refusal from the filesystem, and it is reproducible on any machine.
        _oldp = _exe + ".old"
        if os.path.exists(_oldp):
            os.remove(_oldp)
        os.makedirs(_oldp)
        _okB, _msgB = _P.update_self({}, _rel7)
        shutil.rmtree(_oldp, ignore_errors=True)
        ok(_okA and _okB, "taking the second of our two tiles is not a failure",
           "first=%r second=%r" % (_msgA, _msgB))
        ok("ermission" not in _msgB and "aside" not in _msgB,
           "...and it does not report a permission error for work already done", _msgB)
        ok(io.open(_exe, "rb").read() == _newbytes,
           "...and the app on disk is still the new build")
        # A DIFFERENT release must still be taken: the guard is per release, not for ever.
        _P._swapped_to.clear()
        _newer = os.path.join(_d3, "newer.exe")
        with io.open(_newer, "wb") as f:
            f.write(b"MZ" + b"newer build" * 64)
        _okC, _ = _P.update_self({}, {"tag": "v9.9.10", "assets": [
            {"name": "PKG-MUTANT-SHOP.exe",
             "url": "file:///" + _newer.replace(os.sep, "/"),
             "size": os.path.getsize(_newer)}]})
        ok(_okC and io.open(_exe, "rb").read().endswith(b"newer build"),
           "...while the next release is still installed")
    finally:
        _P.running_exe = _real_running
        shutil.rmtree(_d3, ignore_errors=True)

    # running_exe() IS THE GATE on all of the above, so it has to be honest about this process:
    # under the test runner nothing is frozen, and a stub that returned a path anyway would let the
    # swap loose on whatever sys.executable happens to be - the python interpreter.
    ok(_P.running_exe() is None, "running_exe() names no exe when the build is not frozen",
       "%r" % (_P.running_exe(),))

    # ---- SIZE CANNOT VOUCH FOR OUR OWN ARTIFACT ------------------------------------------------
    # Every "already on the console" shortcut in the engine compares lengths. A build of this app
    # differs from the last by a version string of the same width, so the length does not move -
    # three consecutive releases of the PS4 payload are all 9,522,528 bytes. The shortcut therefore
    # reported a freshly updated payload as already there, skipped the send, and the Run shortcut
    # started the console's OLD copy while the panel showed the new number.
    ok(_P.size_can_vouch({"ours": False}) is True,
       "a third-party payload may still be vouched for by its size")
    ok(_P.size_can_vouch({"ours": True}) is False,
       "our own artifact may not - its length does not change between builds")
    ok(_P.size_can_vouch({}) is True, "an item that says nothing is not ours")
    # ...and the three shortcuts really consult it, rather than each keeping its own rule.
    _eng2 = io.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    # FOUND, NOT LISTED. This used to name three functions and check each of them, which passed
    # for as long as those were the only three. A fourth size shortcut was then added -
    # install_ours(), placing our own ELF in the payload managers' folders - and it compared the
    # length alone, which is the exact mistake size_can_vouch() exists to prevent, on the exact
    # two files its docstring is about. The gate could not see it: a hardcoded list cannot catch
    # the case nobody thought to add to it.
    #
    # The shortcut has one shape - ask the console how big a file is, compare that to the local
    # length, skip the write if they match - so every line that does it must also ask whether a
    # length can be trusted. Asking console_file_size() for anything else is fine and common:
    # _pldmgr_sidecar uses `is not None` to find out whether a file exists at all, which is a
    # different question and needs no such guard.
    _shortcuts, _unguarded = [], []
    for _ln in _eng2.split("\n"):
        _t = _ln.strip()
        if _t.startswith("#") or "console_file_size(" not in _t or "==" not in _t:
            continue
        _shortcuts.append(_t[:84])
        if "size_can_vouch(" not in _t:
            _unguarded.append(_t[:84])
    ok(len(_shortcuts) >= 3,
       "the gate found the size shortcuts rather than being told them",
       "%d found" % len(_shortcuts))
    ok(not _unguarded,
       "every size shortcut asks whether a length can be trusted",
       "our own ELF keeps its length across releases, so these would skip a real update: "
       + " | ".join(_unguarded))

    # The evidence itself, so this cannot quietly stop being true: our own catalogue entries record
    # the PS4 and PS5 artifacts, and a build that changed one byte of version would otherwise look
    # like a different file.
    _ours = [i for i in items if i.get("ours")]
    ok(len(_ours) == 2, "the catalogue carries both of our artifacts", "%d" % len(_ours))

    # ---- THE PANEL HAS THREE ANSWERS FOR "INSTALLED", NOT TWO ----------------------------------
    # installed arrives true / false / null, and null means the reply is not about that console.
    # Printing "Not installed" for null asserts a fact about a console nobody asked.
    _ui2 = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    ok('(it.installed===false)?t("phb_notinstalled")' in _ui2,
       "the tile prints Not installed only when the console actually said so")
    ok('t("phb_unkinst")' in _ui2, "...and an unknown state has a word of its own")
    ok('(it.installed===true)?t("phb_installed")' in _ui2,
       "...and Installed only when the console actually said so")
    # A press on an unknown must ASK, not install over the top. CHECKED BY RUNNING IT, further
    # down ("AND THE PAGE MUST OFFER IT") - this used to look for the literal text of the
    # condition, which survives inverting it and dies on reformatting it. What is left here is the
    # part that is genuinely about the words on the tile.
    ok('t("phb_unknown")' in _ui2,
       "a payload nothing listens for has a sentence of its own")
    # The badge must be re-derived from the server, never assumed.
    ok("PHB.ups=PHB.ups.filter" not in _ui2,
       "taking an update no longer empties the update row on trust alone")
    _upone = _ui2.split("function phbUpOne(", 1)[1].split("\nfunction ", 1)[0]
    # phbCheck(FALSE), not true. It must re-ask - assuming the row is gone is how "I installed the
    # update and it shows the update again" went unexplained - but `true` is FORCE, and force on
    # this lane means "ask GitHub again about every tracked project": ten serial reads on the
    # console's single upstream worker, half a minute of "Working..." in the drawer the owner is
    # still looking at. It bought nothing. The only fact that changed is which version this
    # console now holds, and that comes from the note the download lane just wrote.
    # 3.99.5 (CONTRACT D4): the re-ask is phbAfter(), the one tail every PHB action shares -
    # load, then phbCheck(false). Either spelling is the same check; force is still never it.
    _after = _ui2.split("function phbAfter(", 1)[1].split("\nfunction ", 1)[0] \
        if "function phbAfter(" in _ui2 else ""
    ok("phbCheck(false)" in _upone
       or ("phbAfter(" in _upone and "phbCheck(false)" in _after),
       "...it re-asks what is still outstanding, without re-reading every project's release page")
    ok("phbCheck(true)" not in _upone and "phbCheck(true)" not in _after,
       "...and taking one update does not force a cold sweep of the other nine")

    # ---- EVERY P.X THE SERVER CALLS MUST EXIST --------------------------------------
    # A name that is only ever reached through a module attribute is invisible to the linter and to
    # every test that does not execute that exact line. Writing this gate caught a real one the
    # same hour: _payloads_get called P.invalidate_live_catalog(), which does not
    # exist and never did - it parsed, it linted clean, and it would have thrown the first time
    # anybody finished a download.
    import re as _re2
    _srv = _io2.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    _called = sorted(set(_re2.findall(r"payload_engine\.([A-Za-z_][A-Za-z0-9_]*)", _srv)))
    _absent = [x for x in _called if not hasattr(P, x)]
    ok(not _absent, "every P.* the server calls exists", ", ".join(_absent))
    ok(len(_called) > 15, "...and the check is actually looking at something", str(len(_called)))

    # ---- AN APP FOLDER IS NOT A FILE TO BE REPLACED ----------------------------------------------
    # For a folder-shaped app the item's recorded path IS the folder, so local_path() answers with a
    # directory. download_asset's backup step then tried to rename the whole app aside, which
    # Windows refuses outright - re-taking XPSemu answered "could not replace the old file" and
    # changed nothing at all. What is downloaded for one of those is an archive BESIDE the folder.
    _pl2 = _io2.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    _da = _pl2.split("def download_asset(", 1)[1].split("\ndef ", 1)[0]
    ok("had_old = bool(src) and os.path.isfile(src)" in _da,
       "download_asset only backs up an old FILE",
       "os.path.exists() is true for the app folder and renaming it fails")
    ok("os.replace(src, bak)" in _da, "...and the backup is still what it was")

    # ---- THE ARCHIVE IS FOUND BY THE NAME IT LANDED AS -------------------------------------------
    # The folder keeps the title id inside it (PPSA97358) and the new archive is identified by the
    # folder it landed in (xpsemu), so looking it up by the updated item's id found nothing: the
    # update reported success and left the archive closed with the old app still in place.
    _oa = _srv.split("def _open_archive(", 1)[1].split("\n    def ", 1)[0]
    ok("fname" in _oa.split("\n", 1)[0], "_open_archive takes the file name")
    ok('c.get("file")' in _oa, "...and matches on it")
    for _lane in ("_payloads_get", "_payloads_update"):
        _body = _srv.split("def %s(" % _lane, 1)[1].split("\n    def ", 1)[0]
        ok("_open_archive(" in _body, "%s opens an archive it fetched" % _lane)
        _args = _body.split("_open_archive(", 1)[1].split("\n\n", 1)[0]
        ok("fname=" in _args, "...and tells it the name it was downloaded as",
           "%s: %s" % (_lane, _args.strip()[:100]))

    # ---- TWO PCs, ONE OF THEM MISSING FILES THE OTHER HAS ----------------------------------------
    # The second PC runs the same exe, so it carries the same BAKED catalogue - built on the first
    # PC, where the emulators are present - while its own folder has none of them. Its live scan
    # therefore offers each one, keyed by the project's name, beside a baked entry for the same
    # program keyed by the title id inside the file. Different keys, so a merge on (id, platform)
    # kept both: the owner's PS5 showed 32 rows where the catalogue has 25, with seven programs
    # listed twice - once "Download", once "Download again".
    #
    # Built here rather than mocked: the baked half is the real catalogue, and the live half is
    # the real one with the emulators taken out, which is exactly what that PC's scan returns.
    _baked = json.load(io.open(CAT, encoding="utf-8"))
    _kept = [i for i in _baked["items"] if i.get("shape") != "folder"]
    _gone = [i for i in _baked["items"] if i.get("shape") == "folder"]
    ok(len(_gone) >= 3, "the catalogue has folder apps to take away", str(len(_gone)))
    _live = {"items": list(_kept) + P.available_items(cur, _kept)}
    _m = P._merged({"items": [dict(i) for i in _baked["items"]]}, _live)["items"]

    _by = {}
    for i in _m:
        _by.setdefault((i.get("platform"), str(i.get("title") or i["id"]).lower()), []).append(i)
    _dup = dict((k, v) for k, v in _by.items() if len(v) > 1)
    ok(not _dup, "a PC missing a file does not list that program twice",
       "; ".join("%s x%d" % (k[1], len(v)) for k, v in sorted(_dup.items())[:4]))

    # ...and the surviving row is the useful one: it still knows the title id, and it says this
    # PC does not hold the bytes so the drawer can offer the download.
    for _g in _gone:
        _row = [i for i in _m
                if str(i.get("title_id") or "") == str(_g.get("title_id") or "")
                and i.get("platform") == _g.get("platform")]
        ok(len(_row) == 1, "%s survives exactly once" % _g.get("title_id"), str(len(_row)))
        if _row:
            ok(_row[0].get("have") is False,
               "...and says this PC does not have it",
               "%s have=%r" % (_g.get("title_id"), _row[0].get("have")))
            ok(not _row[0].get("offer"),
               "...and is a real entry, so its tile still shows",
               "%s offer=%r" % (_g.get("title_id"), _row[0].get("offer")))

    # ---- THE ITEM'S NAME IS COLOURED, AND STAYS COLOURED -----------------------------------------
    # The owner asked for the name to be told apart from the description by colour, and for it to
    # keep that colour on an item they already have: "even if is download again dont gray out the
    # name". It was done, and then a rule written in an earlier pass at this same drawer -
    # `#phbGets .ur.dim .nm{color:var(--muted)}`, from when the row was one line - was left behind
    # further down the stylesheet, where it won on source order. Every downloaded item lost its
    # colour and one row out of eighteen was gold.
    #
    # Source order is the whole mechanism here, so the check reads it: the colour must be set, and
    # nothing after it may set the name's colour again.
    _pg = _io2.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _css = _pg.split("<style", 1)[1].split("</style>", 1)[0]
    _at = _css.find("#phbGets .ur .nm{")
    ok(_at > 0, "the Get drawer's name has its own rule")
    ok("color:var(--accent)" in _css[_at:_css.find("}", _at)],
       "...and that rule colours it")
    _after = _css[_css.find("}", _at):]
    _later = [ln.strip() for ln in _after.split("\n")
              if ".nm{" in ln and "color:" in ln and "#phbGets" in ln]
    ok(not _later,
       "...and nothing later re-colours it",
       "a rule after it wins on source order: " + "; ".join(_later)[:120])
    # WHITESPACE OFF BOTH SIDES OR NEITHER. This was written as "the stripped haystack
    # contains `#phbGets .ur.dim{opacity:1}` OR the raw one does" - and the needle in that
    # first half still had its own space in it, against a haystack with every space removed.
    # That half could never be true, so the whole check rested on the rule being formatted to
    # the byte: the tolerance it looked like it had, it did not have. Both halves measured.
    def _tight(x):
        return x.replace(" ", "").replace(chr(10), "").replace(chr(9), "")

    ok(_tight("#phbGets .ur.dim{opacity:1}") in _tight(_css),
       "...and a row for something already downloaded does not fade as a whole",
       "fading the row fades the name with it, which is the same defect by another route")

    # ---- OUR OWN ELF GOES WHERE THE CONSOLE'S PAYLOAD MANAGER LOOKS ------------------------------
    # The owner asked for our two ELFs to be placed in the folders their payload managers read, so
    # a console can start the app on its own with no PC awake: Payload Manager's
    # /data/pldmgr/payloads/<stem>/<file> on the PS5, GoldHEN's flat /data/payloads on the PS4.
    # ONLY ours - every other payload keeps going exactly where it went before.
    ok(P.GOLDHEN_PAYLOAD_DIR == "/data/payloads",
       "GoldHEN's folder is where GoldHEN reads", P.GOLDHEN_PAYLOAD_DIR)
    ok(P.PLDMGR_DIR == "/data/pldmgr/payloads",
       "Payload Manager's folder is where it resolves /loadpayload against", P.PLDMGR_DIR)

    _ours = [i for i in _scanned if i.get("ours")]
    ok(len(_ours) == 2, "both of our ELFs are in the catalogue", str(len(_ours)))
    _want = {
        "PKG-MUTANT-SHOP.elf": "/data/pldmgr/payloads/PKG-MUTANT-SHOP/PKG-MUTANT-SHOP.elf",
        "PKG-MUTANT-SHOP-PS4.elf": "/data/payloads/PKG-MUTANT-SHOP-PS4.elf",
    }
    for i in _ours:
        ok(P.manager_dest(i) == _want.get(i.get("file")),
           "%s lands where its payload manager looks" % i.get("file"),
           "%r, wanted %r" % (P.manager_dest(i), _want.get(i.get("file"))))
    for i in _scanned:
        if i.get("ours"):
            continue
        ok(P.manager_dest(i) == "",
           "%s is left exactly where it was" % i.get("file"),
           "this feature is for our own ELFs and nothing else")

    # ---- AND EVERY LANE THAT BRINGS A NEW COPY IN REACHES THEM -----------------------------------
    # Traced end to end: the two sends, the Run shortcut that returns early, the download, the
    # update, and the unattended PS4 hand-over. Missing one is the whole defect - it is how the
    # console ends up holding the build before last with nothing on screen to say so.
    _pl3 = _io2.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    # DRIVEN, NOT GREPPED. The first version of this asked whether the function body contained
    # "install_ours(" - and it passed with that call sitting inside `if False:`. A grep cannot
    # tell a reachable call from a dead one. So both send lanes are run here against a bridge
    # that records what it is asked to write, with the loader POST stubbed out, and what is
    # checked is the write.
    class _RecBridge(object):
        def __init__(self):
            self.wrote = []
            self.ip = "10.0.0.1"

        def fs_write(self, path, data, size=None, timeout=None):
            self.wrote.append((path, size))
            return True

        def fs_list(self, path, timeout=None):
            return []                       # nothing on this console yet

    _ourps4 = [i for i in _ours if i.get("platform") == "PS4"]
    _ourps5 = [i for i in _ours if i.get("platform") == "PS5"]
    ok(_ourps4 and _ourps5, "both of ours are available to drive")

    if _ourps4:
        _posted = []
        _real_open = P.urllib.request.urlopen

        class _Resp(object):
            def read(self):
                return b""

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def _fake_open(req, timeout=None):
            _posted.append(getattr(req, "full_url", str(req)))
            return _Resp()

        _rb = _RecBridge()
        P.urllib.request.urlopen = _fake_open
        try:
            _ok4, _msg4 = P.send_ps4("10.0.0.1", {}, _ourps4[0], bridge=_rb)
        finally:
            P.urllib.request.urlopen = _real_open
        ok(_ok4, "the PS4 send still succeeds", str(_msg4)[:80])
        ok(any(":9090" in u for u in _posted),
           "...still hands the bytes to GoldHEN's loader",
           "that POST is what RUNS the payload and must not be replaced by the file write")
        ok(any(p == "/data/payloads/PKG-MUTANT-SHOP-PS4.elf" for p, _z in _rb.wrote),
           "...and leaves a copy where GoldHEN's menu looks",
           "wrote: %r" % ([p for p, _z in _rb.wrote],))

    if _ourps5:
        _rb5 = _RecBridge()
        _rb5.pldmgr = None                  # no Payload Manager: the upload still has to happen
        _ok5, _msg5 = P.send_ps5(_rb5, {}, _ourps5[0])
        ok(any(p == "/data/pldmgr/payloads/PKG-MUTANT-SHOP/PKG-MUTANT-SHOP.elf"
               for p, _z in _rb5.wrote),
           "the PS5 send writes Payload Manager's own copy",
           "wrote: %r" % ([p for p, _z in _rb5.wrote],))
        ok(any(p.endswith("PKG-MUTANT-SHOP.elf.json") for p, _z in _rb5.wrote),
           "...and the sidecar beside it, so a console that never had it lists the folder")

    # A HELPER TAKES THE SAME LANE, AND MUST NOT TAKE OURS. Driven here rather than over the LAN
    # because send_ps5() starts what it uploads - there is no copy-without-running verb for a
    # payload - and rehearsing that would load an unknown payload onto an idle console.
    _helper5 = [i for i in _scanned
                if i.get("helper_for") and i.get("platform") == "PS5"]
    if _helper5:
        _hb5 = _RecBridge()
        _hb5.pldmgr = None
        _hok, _hmsg = P.send_ps5(_hb5, {}, _helper5[0])
        _hdest = P.ps5_payload_dest(_helper5[0])
        ok(any(p == _hdest for p, _z in _hb5.wrote),
           "a helper is uploaded where Payload Manager will run THAT copy",
           "wanted %s, wrote %r" % (_hdest, [p for p, _z in _hb5.wrote]))
        ok(not any("PKG-MUTANT-SHOP" in p for p, _z in _hb5.wrote),
           "...and nothing of ours is written for a payload that is not ours",
           "wrote: %r" % ([p for p, _z in _hb5.wrote],))
        ok(P.manager_dest(_helper5[0]) == "",
           "...which is decided by manager_dest, not by the caller remembering to ask")

    # ...and nothing of ours happens for a payload that is not ours.
    _other4 = [i for i in _scanned
               if i.get("platform") == "PS4" and i["kind"] == "payload" and not i.get("ours")]
    if _other4:
        _posted2 = []
        _real_open2 = P.urllib.request.urlopen

        class _R2(object):
            def read(self):
                return b""

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        def _fake2(req, timeout=None):
            _posted2.append(getattr(req, "full_url", str(req)))
            return _R2()

        _rb2 = _RecBridge()
        P.urllib.request.urlopen = _fake2
        try:
            P.send_ps4("10.0.0.1", {}, _other4[0], bridge=_rb2)
        finally:
            P.urllib.request.urlopen = _real_open2
        ok(not _rb2.wrote,
           "sending somebody else's payload writes no file at all",
           "that lane is unchanged for everything but ours; wrote %r" % (_rb2.wrote,))

    for _lane in ("_payloads_update", "_payloads_get"):
        _body = _srv.split("def %s(" % _lane, 1)[1].split("\n    def ", 1)[0]
        ok("_place_ours(" in _body, "%s places our ELF on the consoles" % _lane,
           "this is the owner's 'downloading it, updating it' case")
    _run = _srv.split('if what in ("send", "run")', 1)[-1].split("\n        if what ==", 1)[0]
    ok("_place_ours(" in _run or "install_ours(" in _run,
       "the PS4 Run shortcut places one too",
       "it returns early when the console's copy is current, so it reached no placement at all")
    _auto = _srv.split("def ps4_start_shop(", 1)[1].split("\ndef ", 1)[0]
    # (3.99.5, CONTRACT C6: the copy is left by _ps4_leave_our_copy, after the shop answers and
    # only when the console's own copy is not newer.)
    if "_ps4_leave_our_copy(" in _auto:
        _auto += _srv.split("def _ps4_leave_our_copy(", 1)[1].split("\ndef ", 1)[0]
    ok("install_ours(" in _auto,
       "the unattended PS4 hand-over leaves a copy behind",
       "a PS4 payload never survives a reboot, so this is how ours usually arrives at all")

    # ---- NONE OF IT MAY FAIL ITS CALLER ----------------------------------------------------------
    # A download works today with every console switched off and has to keep working that way.
    _po = _srv.split("def _place_ours(", 1)[1].split("\n    def ", 1)[0]
    ok("try:" in _po and "except Exception" in _po,
       "placing on a console cannot raise into the lane that called it")
    _io_ours = _pl3.split("def install_ours(", 1)[1].split("\ndef ", 1)[0]
    ok('return True, ""' in _io_ours,
       "...and 'not ours' and 'no console' are both success, not failure")

    # ---- A DRY RUN WRITES NOTHING, ANYWHERE ON THE WAY --------------------------------------------
    # /api/install has honoured dry_run since a test suite installed real games on the owner's
    # console. The extras copy runs BEFORE that route is reached, so for one build "ask what this
    # would do" answered by writing 56 files into /data/PCSX2 - measured. Every console-touching
    # step between the button and _install() has to consult the same flag.
    _pl = _io2.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    _se = _pl.split("def send_extras(", 1)[1].split("\ndef ", 1)[0]
    ok("dry_run" in _se.split("\n", 1)[0], "send_extras takes a dry run")
    _before = _se.split("if dry_run:", 1)[0] if "if dry_run:" in _se else _se
    ok("if dry_run:" in _se, "...and acts on it")
    ok("fs_write" not in _before and "fs_mkdir" not in _before,
       "...before it touches the console",
       "a write above the dry-run return happens whatever the caller asked")
    _act = _srv.split('if what == "install":', 1)[1].split("\n        if what ==", 1)[0]
    ok("send_extras(" in _act, "the install lane places the extras")
    # Up to the line that checks the result - splitting on the first ")" lands inside
    # "log=lambda m: print(m)" and reads an empty argument list, which is a check that passes
    # whatever is written there.
    _call = _act.split("send_extras(", 1)[1].split("if not _exok", 1)[0]
    ok("dry_run" in _call, "...and passes the dry run straight through",
       "the flag exists one layer down and is never consulted: " + _call.strip()[:90])

    # ---- THE CATALOGUE DESCRIBES WHAT IS NOT HERE, AND THE PANEL CAN OFFER IT --------------------
    # The panel's list used to BE the folder listing, so nothing could be offered that had not
    # already been downloaded - the one thing a "get this" feature needs.
    # THE MECHANISM, NOT THE INVENTORY. This asserted that at least one item had have:False - i.e.
    # that the owner's folder was missing something - which makes the suite a coin toss on what
    # they happen to have downloaded. It went red the day the folder became complete (25 of 25
    # have:True), which is the best possible state and not a fault. What must hold is that the
    # catalogue CAN say "not here" and that the drawer reads it: the field is present on every
    # item, the generator can emit False, and the Download drawer filters on it.
    ok(all("have" in i for i in items),
       "every catalogue item says whether this machine holds it",
       "%d of %d carry a `have` field" % (sum(1 for i in items if "have" in i), len(items)))
    # SET IN companion/payloads.py, not in the generator - the generator only serialises what
    # catalog() built. Three sites decide it: a default of True (:1290), an offer row that is
    # False by construction (:1358), and the live answer from whether this machine holds the file
    # (:1548). The last is the one that matters, and `have` is the BUILD machine's fact in a
    # shipped catalogue, which is why the console overrides it in phbFromConsole.
    _paysrc = io.open(os.path.join(ROOT, "companion", "payloads.py"), encoding="utf-8").read()
    ok('it["have"] = local_path(cfg, it) is not None' in _paysrc,
       "...and it is decided by whether this machine actually holds the file")
    ok('"have": False, "offer": True' in _paysrc,
       "...and an offered item is marked not-held by construction")
    _avail = [i for i in items if i.get("have") is False]
    if _avail:
        ok(True, "...and %d item(s) are currently offered rather than held" % len(_avail))
    else:
        ok(True, "...and the owner's folder currently holds every catalogue item (25 of 25)")
    for i in _avail:
        ok(i.get("offer") is True,
           "%s is marked as an invented row" % i.get("id"),
           "the grid hides stubs by this flag, so an unmarked one is drawn as a dead tile")
        ok(bool(i.get("dest_dir")),
           "%s says where it would be downloaded to" % i.get("id"),
           "without dest_dir the download has no destination and refuses")
        ok(bool(i.get("platform")),
           "%s says which console it is for" % i.get("id"))
        ok(bool(i.get("repo")) or bool(i.get("source_only")),
           "%s either has an upstream or says it has none" % i.get("id"))

    # An extension that pick_asset would reject makes an item permanently un-gettable, and the
    # panel reports that as "no file for this console" - true, and impossible to act on.
    for i in items:
        _ext = str(i.get("ext") or "").lower()
        if _ext:
            ok(_ext.startswith("."), "%s's ext is an extension" % i.get("id"), repr(_ext))

    # ---- ONE PROJECT, TWO PROGRAMS, IN THE OFFER LIST -------------------------------------------
    # The third place that read a shared upstream as proof of the same program, and the one that
    # cost the most: the owner downloaded RArch's front end (BGEN00070) and its cores (BGEN00071)
    # left the catalogue entirely, so the half he still needed could not be offered at all.
    _hereA = P.already_here({"title_id": "BGEN00071", "repo": "gen04177/rarch-ps4",
                             "title": "RArch cores"}, "rarch-cores",
                            [{"id": "BGEN00070", "title_id": "BGEN00070",
                              "repo": "gen04177/rarch-ps4"}])
    ok(_hereA is False,
       "a second program from a project already in the folder is still offered",
       "already_here said %r" % _hereA)
    # ...AND THE MATCH THAT RULE EXISTS FOR STILL WORKS. An entry that knows no title id has
    # nothing else to be recognised by, and the owner's folder names things his own way.
    _hereB = P.already_here({"repo": "drakmor/ftpsrv", "title": "FTP server"}, "ftpsrv",
                            [{"id": "ftpsrv", "title_id": "", "repo": "drakmor/ftpsrv"}])
    ok(_hereB is True,
       "...while one program described twice is still recognised by its upstream alone",
       "already_here said %r" % _hereB)
    _hereC = P.already_here({"title_id": "PPSA99169", "repo": "x/y", "title": "RetroArch"},
                            "retroarch-ps5",
                            [{"id": "PPSA99169", "title_id": "PPSA99169", "repo": ""}])
    ok(_hereC is True,
       "...and by its title id whatever the folder is called",
       "already_here said %r" % _hereC)

    # ---- A FILE THAT IS THE RELEASE IS NOT OUT OF DATE -------------------------------------------
    # RArch's package says 1.22.2 inside and comes out of a release tagged rarch-v1.22.2-15, so
    # read as numbers [1,22,2] against [1,22,2,15] the project looked permanently newer than the
    # very file it had just handed over. The bytes settle it, and this is the one place that rule
    # lives on the PC side.
    _A = {"name": "IV0000-BGEN00070_00-RARCH00000000000.pkg", "size": 21823488, "digest": ""}
    ok(P.proves_release(_A, {"size": 21823488, "version": "1.22.2"}) is True,
       "a file the exact size of the release's asset IS that release")
    ok(P.proves_release(_A, {"size": 21823489, "version": "1.22.2"}) is False,
       "...and one byte out is not")
    _B = {"name": "x.elf", "size": 0, "digest": "sha256:" + ("c" * 64)}
    ok(P.proves_release(_B, {"size": 999, "sha256": "C" * 64}) is True,
       "...the published sha256 proves it too, whatever the case and the sha256: prefix")
    ok(P.proves_release(_B, {"size": 999, "sha256": "d" * 64}) is False,
       "...and a different sha256 proves nothing")
    ok(P.proves_release(None, {"size": 1}) is False and P.proves_release(_A, None) is False,
       "...and nothing at all proves nothing")
    # THE CHECKSUM OUTRANKS THE LENGTH, BOTH WAYS. A fake PKG is padded to whole 64 KiB blocks, so
    # consecutive releases are often the same size to the byte: M33 1.02, 1.03 and 1.04 are all
    # 112,001,024 bytes. Decided by size, a held 1.02 was "proven" to be 1.04 - the update was
    # hidden and the wrong version written into known-versions.json.
    _M = {"name": "M33-v1.04.pkg", "size": 112001024, "digest": "sha256:" + ("1c" * 32)}
    ok(P.proves_release(_M, {"size": 112001024, "sha256": "88" * 32}) is False,
       "a file of the same LENGTH but a different checksum is not that release")
    ok(P.proves_release(_M, {"size": 112001024, "sha256": "1c" * 32}) is True,
       "...the same checksum is")
    ok(P.proves_release({"name": "a.zip", "size": 5000}, {"size": 5000, "shape": "folder"}) is False,
       "...and a folder app's total is never compared with an archive's length")

    # ---- A RELEASE WHOSE FILE IS LINKED, NOT ATTACHED --------------------------------------------
    # PS5-ECAM (formerly PS5CEMU-HAR) stopped attaching its zip at 4.0.0: the release carries a
    # SHA256SUMS.txt and the notes link the zip on a branch, with its sha256 beside the link. Read
    # only from the attachments that was "no file that could replace this one" and the drawer
    # offered the project's page instead of the update the owner expected.
    _NOTES = ("## Download\n**[PS5-ECAM-v5.0.0.zip](https://github.com/premohq/PS5-ECAM/raw/releases/"
              "PS5-ECAM-v5.0.0.zip)** (81.5 MB)\nSHA-256: `" + "5e" * 32 + "`\n"
              "See [the guide](https://github.com/premohq/PS5-ECAM/blob/PS5-ECAM/docs/GUIDE.md#x) and "
              "[a fork](https://github.com/someone/PS5-ECAM/raw/releases/PS5-ECAM-v5.0.0.zip).")
    _lk = P.linked_assets(_NOTES, "premohq/PS5-ECAM")
    _lz = [x for x in _lk if x["name"] == "PS5-ECAM-v5.0.0.zip"]
    ok(len(_lz) == 1, "a file the release notes link to in the same project is read as a file",
       repr(_lk)[:200])
    ok(bool(_lz) and _lz[0]["digest"] == "sha256:" + "5e" * 32,
       "...with the sha256 printed beside the link", repr(_lz)[:200])
    ok(bool(_lz) and "github.com/premohq/PS5-ECAM/raw/releases/" in _lz[0]["url"],
       "...at the link's own address")
    ok(not [x for x in _lk if "someone/" in x["url"]],
       "...and a link into somebody else's project is never this project's build")
    _gd = [x for x in _lk if x["name"] == "GUIDE.md"]
    ok(bool(_gd) and "/raw/" in _gd[0]["url"] and "#" not in _gd[0]["url"],
       "...and a /blob/ viewer link is read as its /raw/ file, without the anchor")
    _item = {"kind": "homebrew", "platform": "PS5", "ext": ".zip", "asset": "PS5-ECAM"}
    _relL = {"tag": "v5.0.0", "assets": [{"name": "SHA256SUMS.txt", "size": 86}], "linked": _lk}
    ok((P.pick_asset(_relL, _item) or {}).get("name") == "PS5-ECAM-v5.0.0.zip",
       "a release with nothing usable attached offers the linked file")
    _relA = {"tag": "v5.0.0", "linked": _lk,
             "assets": [{"name": "PS5-ECAM-v5.0.0.zip", "size": 81474275, "url": "attached"}]}
    ok((P.pick_asset(_relA, _item) or {}).get("url") == "attached",
       "...and an ATTACHED file always wins over a linked one")

    # ---- A TAGS-ONLY ANSWER IS NOT KEPT LIKE A RELEASE -------------------------------------------
    # Crema went from tags to two real releases in two days, and a tags-only answer was being kept
    # for six hours and across restarts - so the panel went on saying "no file attached" long after
    # there was one. It gets the hour "nothing published" gets.
    _k = "test/tags-ttl"
    try:
        with P._rel_lock:
            P._rel_cache[_k] = {"tag": "v1", "tags_only": True, "assets": [],
                                "at": __import__("time").time() - P.ANSWER_TTL_S - 5}
        ok(P._cache_fresh(_k) is None,
           "a tags-only answer older than an hour is asked again",
           "it was still served")
        with P._rel_lock:
            P._rel_cache[_k] = {"tag": "v1", "assets": [],
                                "at": __import__("time").time() - P.ANSWER_TTL_S - 5}
        ok(P._cache_fresh(_k) is not None,
           "...while a real release of the same age is still the answer")
    finally:
        with P._rel_lock:
            P._rel_cache.pop(_k, None)
    _c5 = io.open(os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), encoding="utf-8").read()
    ok("r.tags_only ? (UP_TTL_S - 3600)" in _c5,
       "...and a console keeps one for an hour, not the six a release gets")
    ok("if(r&&r.ok&&!r.tags_only) PHB.gh[repo]=r;" in _ui,
       "...and the page never keeps one for the rest of its life")

    # ---- THE GRID SHOWS WHAT IS HERE; THE DRAWER OFFERS WHAT IS NOT -----------------------------
    _ui3 = _io2.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _fill = _ui3.split("function phbFill(", 1)[1].split("\nfunction ", 1)[0]
    # ON `offer`, NOT `have`. A second PC whose folder is missing something the first one has
    # gets a REAL entry with have:false - its tile belongs in the grid, saying the bytes are on
    # the other machine - while only the invented stubs must be hidden.
    ok("i.offer===true" in _fill.replace(" ", ""),
       "the tile grid leaves out the invented offer rows",
       "otherwise every offer is also drawn as a dead tile saying 'Not on this PC'")
    # A stub is also recognised by having no path, because an older companion on the LAN does not
    # send `offer` at all - and the console takes its data from whichever PC answers. What must
    # NOT happen is hiding a row that HAS a path: that is a real item this PC merely lacks, and
    # its tile exists to say the bytes are on another machine.
    ok("i.have===false&&!i.path" in _fill.replace(" ", ""),
       "...and recognises a stub from an older companion by its missing path")
    ok("i.have===false)return" not in _fill.replace(" ", ""),
       "...without hiding a real item this PC merely lacks",
       "that is the tile whose whole job is to say the file is on another machine")
    ok("function phbGetsPaint(" in _ui3, "there is a Get drawer")
    ok("phbGetsPaint()" in _ui3.split("function phbPaint(", 1)[-1][:4000] or
       _ui3.count("phbGetsPaint()") >= 2,
       "...and it is repainted with the panel, not only when built")
    ok('id="phbGetdrop"' in _ui3 and 'id="phbUpdrop"' in _ui3,
       "Get and Updates are both there")
    ok(_ui3.find('id="phbGetdrop"') < _ui3.find('id="phbUpdrop"'),
       "...with Get before Updates, as asked")
    ok("function phbDropOpen(" in _ui3,
       "both drawers share one open/close rather than a copied one that can drift")
    # 3.99.5 (CONTRACT C5): every PHB request goes through apiAt(<base>, ...).
    ok(re.search(r'\bapi(?:At\(\s*\w+\s*,\s*|\()"/api/payloads/get"', _ui3) is not None,
       "the Download button calls the get route")
    ok('"/api/payloads/get"' in _srv, "...and the server answers it")
    _get = _srv.split("def _payloads_get(", 1)[1].split("\n    def ", 1)[0]
    ok("already" in _get and "force" in _get,
       "a second press on something already here asks before fetching it again")
    ok("extras" in _get, "...and the files an item does not work without come with it")

    # ---- ...AND THE FILTER ITSELF RUNS -----------------------------------------------------------
    # THE THREE CHECKS ABOVE READ THE LINE; THIS ONE EXECUTES IT. They are substring tests, and
    # every one of them stayed green through the whole of the defect the owner reported: Vita3K and
    # PSP5 were installed on his PS5 and neither had a tile, because the clause that hides the
    # invented offer rows never asked whether the console had the thing. Both literals were present
    # the entire time. So the predicate is lifted out of phbFill as text and driven, the way
    # phbActs and phbPress are a thousand lines above.
    def _cbody(src, after):
        """The body of the callback that opens right after `after`, by its own braces."""
        at = src.index(after) + len(after)
        d = 1
        for j in range(at, len(src)):
            if src[j] == "{":
                d += 1
            elif src[j] == "}":
                d -= 1
                if d == 0:
                    return src[at:j]
        return ""

    _predbody = _cbody(_fill, "PHB.items.filter(function(i){")
    ok(bool(_predbody.strip()), "the grid's filter is one callback that can be driven")
    # (label, the column being filled, the panel's console, the row, is it drawn)
    _FILL_CASES = (
        ("an invented offer row nobody holds", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "offer": True, "have": False, "path": ""},
         False),
        # THE OWNER'S TWO, EXACTLY AS BOTH LANES SEND THEM. `installed` is stamped on the row by
        # companion/server.py and by phbFromConsole, and it outranks every other fact here: the
        # file being in no folder does not make the program absent from the console the panel is
        # pointed at. This pair is the Vita3K/PSP5 report.
        ("...the same row, installed on the console", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "offer": True, "have": False, "path": "",
          "installed": True}, True),
        ("a stub from an older companion, which sends no offer flag", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "have": False, "path": ""}, False),
        ("...the same stub, installed on the console", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "have": False, "path": "",
          "installed": True}, True),
        # NOT A STUB: a real entry this PC is simply missing. Its tile is the one whose whole job
        # is to say the bytes are on the other machine, so hiding it is the opposite defect.
        ("a real item another PC holds", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "have": False,
          "path": "Homebrews/PS5/Thing/thing.pkg"}, True),
        ("a helper ELF, which belongs to its parent's tile", "payload", "PS5",
         {"kind": "payload", "platform": "PS5", "helper_for": "PPSA97358"}, False),
        ("the other console's row", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS4"}, False),
        ("the other column's row", "homebrew", "PS5",
         {"kind": "payload", "platform": "PS5"}, False),
        ("something that is simply here", "homebrew", "PS5",
         {"kind": "homebrew", "platform": "PS5", "have": True,
          "path": "Homebrews/PS5/Thing/thing.pkg"}, True),
        # THE RARCH CORES CASE. Downloaded onto the PS4 and verified, never installed, and an
        # offer on every PC that never downloaded them - so they had no tile and no way to be
        # installed from where they already were.
        ("an offered package the console holds, though no folder does", "homebrew", "PS4",
         {"kind": "homebrew", "platform": "PS4", "offer": True, "have": False, "path": "",
          "here": True}, True),
        # ...AND A PAYLOAD TOO, FROM 3.99.5 (CONTRACT A8): one the console fetched for itself gets
        # its tile and its Run, like the package above.
        ("...and so is an offered payload the console holds", "payload", "PS5",
         {"kind": "payload", "platform": "PS5", "offer": True, "have": False, "path": "",
          "here": True}, True),
    )
    _jsF = ("""var PHB={platform:"PS5"};
function pred(kind){ return function(i){""" + _predbody + """}; }
var C=""" + _json4.dumps([[c[0], c[1], c[2], c[3]] for c in _FILL_CASES]) + """;
var out=C.map(function(c){ PHB.platform=c[2];
  return pred(c[1])(c[3])!==false; });
console.log(JSON.stringify(out));
""")
    _fF = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fF.write(_jsF)
    _fF.close()
    try:
        _rF = _sub4.run(["node", _fF.name], capture_output=True, text=True, timeout=90)
    except Exception as _eF:
        _rF = None
        ok(False, "the grid's filter can be run", "node: %s" % _eF)
    if _rF is not None:
        ok(_rF.returncode == 0, "the grid's filter runs clean", (_rF.stderr or "")[:400])
        if _rF.returncode == 0:
            for _c, _g in zip(_FILL_CASES, _json4.loads(_rF.stdout)):
                ok(_g == _c[4],
                   "%s %s a tile" % (_c[0], "gets" if _c[4] else "gets no"),
                   "it %s one" % ("got" if _g else "did not get"))
    try:
        os.unlink(_fF.name)
    except Exception:
        pass

    # ---- ONE PROJECT, TWO PROGRAMS, IN THE DRAWER ---------------------------------------------
    # The page collapses rows that describe the same program, because the console takes its data
    # from whichever PC answers first and an older companion sends both an offer and a real entry
    # for one thing. It recognised a program by its title id OR its upstream - and the first
    # project here to publish TWO programs in one release (RArch: BGEN00070 the front end,
    # BGEN00071 its cores) was therefore folded into one row, with the other silently gone.
    # The loop is a named function now precisely so this can RUN it rather than read it.
    _dedupe_src = _jsfn(_ui3, "phbDedupePrograms")
    ok(bool(_dedupe_src), "the drawer's program matching is a function that can be driven")
    _DEDUPE_CASES = (
        ("two programs from one project, both with their own id",
         [{"id": "rarch-retroarch", "title_id": "BGEN00070", "repo": "gen04177/rarch-ps4"},
          {"id": "rarch-cores", "title_id": "BGEN00071", "repo": "gen04177/rarch-ps4"}],
         ["rarch-retroarch", "rarch-cores"]),
        ("one program described twice, the offer knowing only its project",
         [{"id": "nanodns", "repo": "drakmor/nanoDNS", "have": False},
          {"id": "nanodns", "title_id": "", "repo": "drakmor/nanoDNS",
           "path": "Payloads/PS5/nanodns/nanodns.elf"}],
         ["nanodns"]),
        ("one program described twice, both knowing the same id",
         [{"id": "crema", "title_id": "CREM00001", "repo": "iHaiDeeZ/Crema", "have": False},
          {"id": "CREM00001", "title_id": "CREM00001", "repo": "iHaiDeeZ/Crema",
           "path": "Homebrews/PS4/Crema/c.pkg"}],
         ["CREM00001"]),
        ("two unrelated programs",
         [{"id": "a", "title_id": "AAAA00001", "repo": "x/a"},
          {"id": "b", "title_id": "BBBB00002", "repo": "y/b"}],
         ["a", "b"]),
    )
    _jsD = (_dedupe_src + "\n"
            + "var C=" + _json4.dumps([[c[0], c[1]] for c in _DEDUPE_CASES]) + ";\n"
            + "var out=C.map(function(c){ return phbDedupePrograms(c[1])"
              ".map(function(r){return r.id;}); });\n"
            + "console.log(JSON.stringify(out));\n")
    _fD = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fD.write(_jsD)
    _fD.close()
    try:
        _rD = _sub4.run(["node", _fD.name], capture_output=True, text=True, timeout=90)
    except Exception as _eD:
        _rD = None
        ok(False, "the drawer's program matching can be run", "node: %s" % _eD)
    if _rD is not None:
        ok(_rD.returncode == 0, "the drawer's program matching runs clean",
           (_rD.stderr or "")[:400])
        if _rD.returncode == 0:
            for _c, _g in zip(_DEDUPE_CASES, _json4.loads(_rD.stdout)):
                ok(sorted(_g) == sorted(_c[2]),
                   "%s -> %d row(s)" % (_c[0], len(_c[2])),
                   "got %s, wanted %s" % (_g, list(_c[2])))
    try:
        os.unlink(_fD.name)
    except Exception:
        pass
    # ...and the drawer still calls it, rather than keeping a copy of the loop.
    ok("phbDedupePrograms(" in _ui3.split("function phbGetsPaint(", 1)[1][:6000],
       "...and the Get drawer uses that one function")

    # ---- THE PAYLOADS & HOMEBREWS BUTTON SITS UNDER THE QUEUE ------------------------------------
    # The owner: centred under the install queue, which is not centred on anything - it sits
    # between two equal spacers on row 1 and moves with the console picker, the status text and the
    # logo. phbShiftFor() is the pure half of the alignment, RUN here: rectangles in, shift out.
    _shift_src = _jsfn(_ui3, "phbShiftFor")
    ok(bool(_shift_src), "the button's alignment is one pure function that can be driven")
    def _rect(l, r, t=100, b=136):
        return {"left": l, "right": r, "top": t, "bottom": b, "width": r - l, "height": b - t}
    _SHIFT_CASES = (
        ("already under the queue", _rect(800, 1000, 30, 70), _rect(790, 1010), _rect(44, 1876),
         [], 0, 0),
        ("the queue 30px left of the button", _rect(770, 970, 30, 70), _rect(790, 1010),
         _rect(44, 1876), [], 0, -30),
        ("the shift already applied is taken back out first", _rect(770, 970, 30, 70),
         _rect(760, 980), _rect(44, 1876), [], -30, -30),
        ("the summary is in the way: stay at the designed place", _rect(1200, 1400, 30, 70),
         _rect(790, 1010), _rect(44, 1876), [_rect(1150, 1876, 109, 127)], 0, 0),
        ("a sibling on another line is not in the way", _rect(1200, 1400, 30, 70),
         _rect(790, 1010), _rect(44, 1876), [_rect(1150, 1876, 200, 220)], 0, 400),
        ("nothing laid out yet: write nothing", _rect(0, 0, 0, 0), _rect(790, 1010),
         _rect(44, 1876), [], 0, None),
    )
    _jsS = (_shift_src + "\n"
            + "var C=" + _json4.dumps([[c[1], c[2], c[3], c[4], c[5]] for c in _SHIFT_CASES]) + ";\n"
            + "console.log(JSON.stringify(C.map(function(c){"
              " return phbShiftFor(c[0],c[1],c[2],c[3],c[4]); })));\n")
    _fS = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fS.write(_jsS)
    _fS.close()
    try:
        _rS = _sub4.run(["node", _fS.name], capture_output=True, text=True, timeout=90)
    except Exception as _eS:
        _rS = None
        ok(False, "the alignment maths can be run", "node: %s" % _eS)
    if _rS is not None:
        ok(_rS.returncode == 0, "the alignment maths runs clean", (_rS.stderr or "")[:300])
        if _rS.returncode == 0:
            for _c, _g in zip(_SHIFT_CASES, _json4.loads(_rS.stdout)):
                ok(_g == _c[6], "%s -> %r" % (_c[0], _c[6]), "got %r" % (_g,))
    try:
        os.unlink(_fS.name)
    except Exception:
        pass
    ok("phbAlignSoon" in _ui3.split("function setConn(", 1)[1][:600],
       "...and it follows the status pill, which moves the queue")
    ok("setInterval(phbAlign" not in _ui3 and "setInterval(phbAlignSoon" not in _ui3,
       "...and it is never put on a timer")

    # ---- INSTALLED WITH: RArch AND ITS CORES ------------------------------------------------------
    # The owner: "the RetroArch cores are not being installed with RetroArch". Measured on his PS4:
    # the front end installed five times, the 511 MB cores package downloaded onto the console and
    # never installed, and no lane anywhere tied the two together. `with` does, and each lane that
    # acts on it is RUN here rather than grepped.
    _PI = [
        {"id": "BGEN00070", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00070",
         "with": ["BGEN00071", "bgen00071"]},
        {"id": "rarch-cores", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00071",
         "offer": True},
        {"id": "BGEN00071", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00071",
         "path": "Homebrews/PS4/RArch cores/x.pkg"},
        {"id": "other-console", "kind": "homebrew", "platform": "PS5", "title_id": "BGEN00071"},
        {"id": "a-payload", "kind": "payload", "platform": "PS4", "title_id": "BGEN00071"},
    ]
    _PCASES = (
        ("a real row beats an offer for the same title", _PI, 0, ["BGEN00071"]),
        ("...an offer is found by its title id when it is all there is",
         [_PI[0], _PI[1], _PI[3]], 0, ["rarch-cores"]),
        ("...never the other console's row, never a payload", [_PI[0], _PI[3], _PI[4]], 0, []),
        ("...and an entry with no `with` has no partners", _PI, 1, []),
        ("...and an entry is never its own partner",
         [{"id": "x", "kind": "homebrew", "platform": "PS4", "title_id": "BGEN00071",
           "with": ["BGEN00071"]}] + _PI[1:3], 0, []),
    )
    for _lbl, _items, _ix, _want in _PCASES:
        _got = [x.get("id") for x in P.partners(_items, _items[_ix])]
        ok(_got == _want, "partners: " + _lbl, "got %r" % (_got,))
    _shipped = {x.get("id"): x for x in (_json4.load(io.open(
        os.path.join(ROOT, "web", "assets", "payloads-catalog.json"), encoding="utf-8"))
        .get("items") or [])}
    ok((_shipped.get("BGEN00070") or {}).get("with") == ["BGEN00071"],
       "the shipped catalogue carries RArch's `with`, so a console with no PC knows it too",
       repr((_shipped.get("BGEN00070") or {}).get("with")))
    ok([x.get("id") for x in P.partners(list(_shipped.values()), _shipped.get("BGEN00070") or {})]
       in (["rarch-cores"], ["BGEN00071"]),
       "...and in it RArch's partner is its cores")
    _crd = _json4.load(io.open(os.path.join(ROOT, "assets", "payloads", "curated.json"),
                               encoding="utf-8"))
    ok(any(str(l).startswith("  with ") for l in _crd.get("_README") or []),
       "...and the catalogue's own README says what `with` means")

    # THE PAGE'S COPY OF THE SAME RULE, run against the same cases.
    _pof = _jsfn(_ui3, "phbPartnersOf")
    ok(bool(_pof), "the page has its own partners rule")
    _jsP = (_pof + "\n" + "var C=" + _json4.dumps([[c[1], c[2]] for c in _PCASES]) + ";\n"
            + "console.log(JSON.stringify(C.map(function(c){"
              " return phbPartnersOf(c[0], c[0][c[1]]).map(function(x){ return x.id; }); })));\n")
    _fP = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fP.write(_jsP)
    _fP.close()
    try:
        _rP = _sub4.run(["node", _fP.name], capture_output=True, text=True, timeout=90)
    except Exception as _eP:
        _rP = None
        ok(False, "the page's partners rule can be run", "node: %s" % _eP)
    if _rP is not None:
        ok(_rP.returncode == 0, "the page's partners rule runs clean", (_rP.stderr or "")[:300])
        if _rP.returncode == 0:
            for _c, _g in zip(_PCASES, _json4.loads(_rP.stdout)):
                ok(_g == _c[3], "page partners: " + _c[0], "got %r" % (_g,))
    try:
        os.unlink(_fP.name)
    except Exception:
        pass

    # THE COMPANION'S INSTALL LANE, driven: a fake console, the real method.
    class _PB(object):
        def __init__(self, apps, sizes=None):
            self.c = {"id": "ps4-test"}
            self._apps = apps
            self._sizes = sizes or {}
            self.writes = []

        def console_apps(self, force=False):
            if isinstance(self._apps, Exception):
                raise self._apps
            return self._apps

        def fs_list(self, parent, timeout=15):
            return [{"name": n.rsplit("/", 1)[1], "size": z, "dir": False}
                    for n, z in self._sizes.items() if n.rsplit("/", 1)[0] == parent]

        def fs_write(self, path, data, timeout=900, size=None):
            self.writes.append((path, data))
            return True

    _cat_items = [dict(_PI[0], **{"title": "RArch"}),
                  dict(_PI[1], **{"title": "RArch cores", "repo": "gen04177/rarch-ps4"})]
    _orig = (_S.payload_engine.live_catalog, _S.payload_engine.local_path)
    _h = _S.Handler.__new__(_S.Handler)
    _h.server = type("_Srv", (), {"cfg": {}})()
    _calls = []

    def _fake_act(what, body):
        _calls.append((what, dict(body)))
        return ({"ok": True, "ids": ["j1"]}, 200)

    _h._payloads_act = _fake_act
    try:
        _S.payload_engine.live_catalog = lambda cfg, web: ({"items": _cat_items}, "sig")
        _S.payload_engine.local_path = lambda cfg, it: None

        _said = _h._pl_partners(_PB([]), _cat_items[0], {"console": "ps4-test", "dry_run": 1,
                                                          "force": 1, "mode": "queued"})
        ok(len(_calls) == 1 and _calls[0][0] == "install"
           and _calls[0][1].get("id") == "rarch-cores",
           "installing RArch presses Install on its cores, by the cores' own row", repr(_calls))
        _sb = _calls[0][1] if _calls else {}
        ok(_sb.get("_partner") == 1 and _sb.get("async") == 1,
           "...marked as a partner (so it starts none of its own) and allowed to download first")
        ok(_sb.get("dry_run") == 1 and _sb.get("mode") == "queued",
           "...carrying dry_run and the queue mode across - this route builds its own body")
        ok("force" not in _sb,
           "...and NOT force: Send again on a 21 MB front end must not re-send 511 MB of cores")
        ok(_said and "RArch cores" in _said[0], "...and the answer says so", repr(_said))

        del _calls[:]
        _h._pl_partners(_PB([]), _cat_items[0], {"_partner": 1})
        ok(not _calls, "a partner being installed starts no partners of its own")

        del _calls[:]
        _h._pl_partners(_PB([{"title_id": "BGEN00071", "install_status": 0}]), _cat_items[0], {})
        ok(not _calls, "cores the console lists as installed are left alone")

        del _calls[:]
        _h._pl_partners(_PB(None), _cat_items[0], {})
        _h._pl_partners(_PB(RuntimeError("down")), _cat_items[0], {})
        ok(not _calls, "...and a console that cannot say what it has gets nothing it may hold")

        # A REFUSAL WHOSE ONLY WORDS ARE A CODE IS NOT PRINTED AS WORDS (3.99.5): "busy." was the
        # whole reason the answer gave; the PC's own sentence says it instead, and a real one stays.
        _h._payloads_act = lambda what, body: ({"ok": False, "error": "busy"}, 409)
        _said = _h._pl_partners(_PB([]), _cat_items[0], {})
        ok(_said == ["RArch cores could not be installed with it: the console did not take it."],
           "a partner refused with only a code says this PC's sentence, never the code", repr(_said))
        _h._payloads_act = lambda what, body: ({"ok": False, "error": "no_space",
                                                "message": "No drive on the PS4 has room for it"}, 409)
        _said = _h._pl_partners(_PB([]), _cat_items[0], {})
        ok(_said == ["RArch cores could not be installed with it: No drive on the PS4 has room for "
                     "it."], "...and one refused with a sentence says that sentence", repr(_said))
        _h._payloads_act = _fake_act

        # INSTALLED BUT PROVABLY DIFFERENT: a different length, and only that, sends them again.
        _tmpf = _tmp4.NamedTemporaryFile("wb", suffix=".pkg", delete=False)
        _tmpf.write(b"x" * 1000)
        _tmpf.close()
        _S.payload_engine.local_path = lambda cfg, it: _tmpf.name
        _inst = [{"title_id": "BGEN00071", "install_status": 0}]
        del _calls[:]
        _h._pl_partners(_PB(_inst, {"/user/app/BGEN00071/app.pkg": 1000}), _cat_items[0], {})
        ok(not _calls, "installed cores of the same length are not sent again")
        _h._pl_partners(_PB(_inst, {"/user/app/BGEN00071/app.pkg": 2000}), _cat_items[0], {})
        ok(len(_calls) == 1, "...and installed cores of a different length are", repr(_calls))
        os.unlink(_tmpf.name)
    finally:
        _S.payload_engine.live_catalog, _S.payload_engine.local_path = _orig

    # THE DOWNLOAD AND UPDATE LANES QUEUE THE PARTNER'S OWN DOWNLOAD.
    _orig2 = (_S.payload_engine.live_catalog, _S.payload_engine.local_path, _S.queue_fetch,
              _S.payload_engine.upstream_lanes)
    _q = []
    try:
        _S.payload_engine.live_catalog = lambda cfg, web: ({"items": _cat_items}, "sig")
        _S.payload_engine.local_path = lambda cfg, it: None
        _S.queue_fetch = lambda srv, it, mode="get", body=None, then=None: (
            _q.append((it.get("id"), mode)) or {"ok": True, "job_id": "f1"})
        _m = _h._pl_partner_fetches(_cat_items[0], "get", {"console": "ps4-test"})
        ok(_q == [("rarch-cores", "get")], "downloading RArch queues its cores as their own row",
           repr(_q))
        ok("RArch cores" in _m, "...and says so", _m)
        del _q[:]
        _cat_items[1]["have"] = True
        _S.payload_engine.local_path = lambda cfg, it: "C:/x.pkg"
        _h._pl_partner_fetches(_cat_items[0], "get", {})
        ok(not _q, "...but not when they are already in the folder")
        _S.payload_engine.upstream_lanes = lambda it, **kw: (
            {"tag": "rarch-v1.22.2-15", "assets": [
                {"name": "IV0000-BGEN00071_00-RARCHCOREINST000.pkg", "size": 535625728,
                 "digest": "sha256:" + "ab" * 32}]}, [])
        _cat_items[1].update({"sha256": "ab" * 32, "size": 535625728, "asset": "BGEN00071",
                              "ext": ".pkg", "shape": "pkg"})
        _h._pl_partner_fetches(_cat_items[0], "update", {})
        ok(not _q, "updating RArch leaves cores that ARE the newest release alone")
        _cat_items[1]["sha256"] = "cd" * 32
        _h._pl_partner_fetches(_cat_items[0], "update", {})
        ok(_q == [("rarch-cores", "update")], "...and updates cores that are not", repr(_q))
    finally:
        (_S.payload_engine.live_catalog, _S.payload_engine.local_path, _S.queue_fetch,
         _S.payload_engine.upstream_lanes) = _orig2
        for _k in ("have", "sha256", "size", "asset", "ext", "shape"):
            _cat_items[1].pop(_k, None)

    # WHERE THE LANES CALL IT, and the one install that used to jump the queue.
    _srvW = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    _actW = _srvW.split("def _payloads_act(", 1)[1].split(chr(10) + "    def ", 1)[0]
    ok(_actW.count("self._pl_partners(b, it, body)") >= 3,
       "both install arms - this PC's file and the console's own copy - install the partners")
    ok("b.install_local_on_console(" not in _actW,
       "...and the console's own copy goes through the queue, not around it",
       "a PS4 has one install slot; a direct call is refused while the front end installs")
    ok("_pl_partner_fetches(it, \"get\", body)" in _srvW
       and "_pl_partner_fetches(it, \"update\", body)" in _srvW,
       "the Download and Update lanes queue the partner's download")

    # THE RELEASE IS WRITTEN DOWN ON THE CONSOLE - at the end, never before.
    _nb = _PB([])
    ok(P.taken_note_path("BGEN00071") == "/data/pkg-mutant-shop/taken/.bgen00071.ver",
       "the console's release note for a title is where both ELFs read it")
    ok(P.taken_note_path("../etc") == "" and P.taken_note_path("") == "",
       "...and nothing that is not a title id names a path")
    ok(P.note_taken_on_console(_nb, {"title_id": "BGEN00071"}, "rarch-v1.22.2-15")
       and _nb.writes == [("/data/pkg-mutant-shop/taken/.bgen00071.ver", b"rarch-v1.22.2-15")],
       "...and the tag is written there, and nothing else", repr(_nb.writes))
    ok(not P.note_taken_on_console(_PB([]), {"title_id": "BGEN00071"}, "a" + chr(10) + "b"),
       "...and a tag that is not one line is refused")
    # (The whole method, not its first 1500 characters: 3.99.5 refreshes every window there first.)
    ok('"taken_tag": str(body.get("taken_tag") or "")[:120]' in _srvW
       and "note_taken_on_console(" in _srvW.split("def _finished_installing(", 1)[1]
       .split(chr(10) + "    def ", 1)[0],
       "...and it is written when the queue says the install has FINISHED")
    _p4W = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"),
                   encoding="utf-8").read()
    _hbW = _p4W.split("static int hb_list_json(", 1)[1][:1800]
    ok('\\"v\\":\\"%s\\"' in _hbW and "dl_taken_version(HB_ROOTS[r]" in _hbW,
       "the PS4's kept list carries each package's release, as the PS5's always has")
    ok("dl_take_note(TAKEN_DIR, g_job.tid, g_job.taken)" in _p4W
       and 'ilog("install: refused %s - %s", local, err)' in _p4W,
       "...and it records what it installed from its own copy, and logs what it refused")

    # THE CONSOLE'S OWN COPY ON THE PAGE: found by its path, and its release read from it.
    _fc = (_jsfn(_ui3, "phbFromConsole") + "\n"
           + "\n".join(_jsfn(_ui3, _f) for _f in ("phbAppFolder", "phbMajorMinor", "phbNewer", "phbVerSame")))
    _kf = _jsfn(_ui3, "phbKeptFor")
    _st = _jsfn(_ui3, "phbStem")
    _CP = "/data/pkg-mutant-shop/homebrews/IV0000-BGEN00071_00-RARCHCOREINST000.pkg"
    _jsK = ("function t(k){return k;}\n" + _st + "\n" + _kf + "\n" + _fc + "\n"
            + "var kept={}, cver={};\n"
            + "kept[535625728]=" + _json4.dumps(_CP) + ";\n"
            + "cver['p'+" + _json4.dumps(_CP) + "]='rarch-v1.22.2-15';\n"
            + "var o=phbFromConsole({kind:'homebrew',shape:'pkg',size:0,title_id:'BGEN00071',"
              "offer:true},{},kept,{},['BGEN00070'],cver);\n"
            + "console.log(JSON.stringify(o));\n")
    _fK = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fK.write(_jsK)
    _fK.close()
    try:
        _rK = _sub4.run(["node", _fK.name], capture_output=True, text=True, timeout=90)
    except Exception as _eK:
        _rK = None
        ok(False, "the console-copy reading can be run", "node: %s" % _eK)
    if _rK is not None:
        ok(_rK.returncode == 0, "the console-copy reading runs clean", (_rK.stderr or "")[:300])
        if _rK.returncode == 0:
            _oK = _json4.loads(_rK.stdout)
            ok(_oK.get("here") is True and _oK.get("kept_path") == _CP,
               "the cores the console holds are found by title id, with no size to go on")
            ok(_oK.get("kept_size") == 535625728 and _oK.get("kept_v") == "rarch-v1.22.2-15",
               "...with the copy's length and the release the console wrote down", repr(_oK))
            ok(_oK.get("console_version") == "rarch-v1.22.2-15",
               "...so the Updates drawer compares the console's release, not '?'")
    try:
        os.unlink(_fK.name)
    except Exception:
        pass
    _ld = _jsfn(_ui3, "phbLoad")
    ok('cver["p"+e.p]=e.v' in _ld, "...and the page builds that key from the console's reply")
    _cg = _jsfn(_ui3, "phbConsoleGet")
    ok("phbInstallLocal(it, it.kept_path, nested" in _cg
       and _cg.index("phbInstallLocal(it, it.kept_path") < _cg.index("/api/engine/fetch"),
       "the console installs its own copy of this very release BEFORE it would download it")
    _il = _jsfn(_ui3, "phbInstallLocal")
    ok("phbConsoleWith(" in _il and "if(!nested)" in _il,
       "...and a console-only install starts its partners, unless it IS one")
    _cw = _jsfn(_ui3, "phbConsoleWith")
    ok("phbInstallIdle(" in _cw and _cw.index("phbInstallIdle(") < _cw.index("phbConsoleGet("),
       "...one at a time, only once the console's single install slot is free")

    # ---------------------------------------------------------------- the console's own lane
    #
    # WITH NO PC, THE CONSOLE FETCHES. Three things said "a PC running this app has to fetch it"
    # because neither ELF had ever called its TLS library. Both now do, so the panel asks the
    # console - and the choosing stays in ONE place, which is what these checks hold.
    _uiL = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _ps5L = io.open(os.path.join(ROOT, "ps5-app", "onconsole", "server.c"), encoding="utf-8").read()

    for _fn in ("phbUpstream", "phbPickAsset", "phbJobWatch", "phbConsoleGet",
                "phbConsoleCheck", "phbVerSame"):
        ok(("function %s(" % _fn) in _uiL, "the page has %s" % _fn)

    ok('"/api/payloads/upstream"' in _ps5L,
       "the console answers what a project has released")
    ok("GH_BUF_BYTES" in _ps5L and "per_page=3" in _ps5L,
       "...from the list endpoint, not /releases/latest",
       "/releases/latest hides pre-releases, which is what started this")
    ok("upstream_worker" in _ps5L and "pthread_create" in _ps5L,
       "...on a worker thread, because that server answers inline on one accept loop")
    ok("https_download" in _ps5L and 'strncmp(url, "https://", 8)' in _ps5L,
       "the console's existing download lane took on TLS rather than growing a second one")
    ok("host_unreachable_here" in _ps5L,
       "the two hosts this console's TLS cannot reach are named, not discovered as a hex code")
    ok("sha256_file" in _ps5L and "does not match what the project published" in _ps5L,
       "a download is checked against the digest the release stated, before it is put in place")
    ok("signal(SIGPIPE, SIG_IGN)" in _ps5L,
       "a client that hangs up mid-transfer cannot kill the PS5 shop",
       "the PS4 has had this for some time; this build had nothing")

    # THE GATE THAT WOULD HAVE CAUGHT THE FIRST DRAFT. Both matchers, same inputs, same answers.
    _fx = os.path.join(ROOT, "tools", "fixtures", "releases.json")
    ok(os.path.exists(_fx), "the real release documents are checked in to compare against")
    if os.path.exists(_fx):
        _rels = _json4.loads(io.open(_fx, encoding="utf-8").read())
        _pick_src = _jsfn(_uiL, "phbPickAsset")
        ok(bool(_pick_src), "the page's asset choice is one named function")

        # Every catalogue item that names a project, against that project's real release.
        _work = []
        for _it in items:
            _repo = _it.get("repo")
            if not _repo or _repo not in _rels:
                continue
            _work.append({
                "id": _it.get("id"), "platform": _it.get("platform"),
                "kind": _it.get("kind"), "asset": _it.get("asset"), "ext": _it.get("ext"),
                "repo": _repo,
            })
        ok(len(_work) >= 15,
           "there are enough real items to compare (%d)" % len(_work))

        # ...as the page answers it, in node.
        _jsL = ("var REL=" + _json4.dumps(_rels) + ";\n"
                + "var IT=" + _json4.dumps(_work) + ";\n"
                + _pick_src + "\n"
                + "console.log(JSON.stringify(IT.map(function(it){\n"
                  "  var a=phbPickAsset(REL[it.repo],it);\n"
                  "  return a?a.name:null; })));\n")
        _fL = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
        _fL.write(_jsL)
        _fL.close()
        _rL = _sub4.run(["node", _fL.name], capture_output=True, text=True, timeout=120)
        ok(_rL.returncode == 0, "the page's asset choice runs clean",
           (_rL.stderr or "")[:300])

        if _rL.returncode == 0:
            _js_ans = _json4.loads(_rL.stdout)
            # ...and as the companion answers it, in process.
            _agree, _differ = 0, []
            for _w, _got in zip(_work, _js_ans):
                _rel = _rels[_w["repo"]]
                # github_latest() shapes assets as name/size/url/api_url; the fixture carries the
                # first three, which is all pick_asset reads.
                _pyA = P.pick_asset(_rel, _w)
                _want = (_pyA or {}).get("name")
                if _want == _got:
                    _agree += 1
                else:
                    _differ.append("%s/%s: page %r, companion %r"
                                   % (_w["platform"], _w["id"], _got, _want))
            ok(not _differ,
               "the page and the companion choose the same file for all %d items" % len(_work),
               "; ".join(_differ[:4]))

            # AND THE CHECK CAN FAIL. Drop the platform rule the way the first draft did and the
            # comparison above must go red - otherwise it is proving nothing.
            _broken = _pick_src.replace(
                "var named=cands.filter(function(a){", "var named=[].filter(function(a){", 1)
            ok(_broken != _pick_src, "the platform rule is where the check thinks it is")
            _jsB = ("var REL=" + _json4.dumps(_rels) + ";\n"
                    + "var IT=" + _json4.dumps(_work) + ";\n"
                    + _broken.replace("phbPickAsset", "phbPickBroken") + "\n"
                    + "console.log(JSON.stringify(IT.map(function(it){\n"
                      "  var a=phbPickBroken(REL[it.repo],it);\n"
                      "  return a?a.name:null; })));\n")
            _fB = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
            _fB.write(_jsB)
            _fB.close()
            _rB = _sub4.run(["node", _fB.name], capture_output=True, text=True, timeout=120)
            if _rB.returncode == 0:
                _bad = _json4.loads(_rB.stdout)
                _moved = [i for i in range(len(_work)) if _bad[i] != _js_ans[i]]
                ok(bool(_moved),
                   "...and without the platform rule it answers differently, so the check bites",
                   "removing it changed nothing, which means nothing is being tested")

    # WHAT FILE IS THIS? Three implementations - pm_stem on the PS5, p4_stem on the PS4 and
    # phbStem in the page - and they must agree, because every comparison in this panel is made
    # across them: the console reports the name it carries a payload under, the page holds the
    # name the owner sees, and the download lane decides what a new file replaces.
    #
    # They did not agree. Both consoles' walk back over a version suffix stopped on the 'v' and
    # broke, so the branch written to skip it was unreachable and nothing was ever stripped, while
    # the page's regex removed it. Measured on the PS5: after downloading
    # webkit-autoloader-installer_v0.6.1.elf, the _v0.5.0 copy was still sitting beside it.
    _STEMS = [
        "webkit-autoloader-installer_v0.6.1.elf",
        "webkit-autoloader-installer_v0.5.0.elf",
        "webkit-autoloader-installer.elf",
        "pldmgr_v0.5.2.elf",
        "pldmgr.elf",
        "ftpsrv-ps4.elf",
        "ftpsrv-ps5.elf",
        "ftpsrv.elf",
        "nanodns-ps4.elf",
        "nanodns.elf",
        "shadowmountplus.elf",
        "OnionHEN.elf",
        "PKG-MUTANT-SHOP.elf",
        "PKG-MUTANT-SHOP-PS4.elf",
        "pms-installer.elf",
        "kstuff.elf",
        "payload2.elf",
        "ftpsrv-1.16-ng-stable.elf",
    ]
    _stem_js = _jsfn(_uiL, "phbStem")
    ok(bool(_stem_js), "the page's stem rule is one named function")
    _jsS = (_stem_js + "\n"
            + "var N=" + _json4.dumps(_STEMS) + ";\n"
            + "console.log(JSON.stringify(N.map(phbStem)));\n")
    _fS = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fS.write(_jsS)
    _fS.close()
    _rS = _sub4.run(["node", _fS.name], capture_output=True, text=True, timeout=90)
    ok(_rS.returncode == 0, "the page's stem rule runs clean", (_rS.stderr or "")[:300])

    # ...and the two C ones, compiled from the files that ship them.
    def _cstem(src_text, fname, names):
        """Compile one console's stem function and run it over `names`."""
        i = src_text.index("static void %s(const char *name, char *out, size_t outsz) {" % fname)
        d, started = 0, False
        body = ""
        for j in range(i, len(src_text)):
            if src_text[j] == "{":
                d += 1
                started = True
            elif src_text[j] == "}":
                d -= 1
                if started and d == 0:
                    body = src_text[i:j + 1]
                    break
        if not body:
            return None
        prog = ('#include <stdio.h>\n#include <string.h>\n\n' + body + '\n'
                'int main(void){\n'
                '  const char *N[] = {' + ",".join('"%s"' % n for n in names) + '};\n'
                '  char o[256];\n'
                '  for (unsigned i=0;i<sizeof(N)/sizeof(N[0]);i++){ %s(N[i],o,sizeof(o));'
                ' printf("%%s\\n", o); }\n'
                '  return 0;\n}\n' % fname)
        cf = _tmp4.NamedTemporaryFile("w", suffix=".c", delete=False, encoding="utf-8")
        cf.write(prog)
        cf.close()
        exe = cf.name[:-2] + ".bin"
        cc = _sub4.run(["gcc", "-O1", "-o", exe, cf.name], capture_output=True, text=True,
                       timeout=120)
        if cc.returncode != 0:
            return ("COMPILE", cc.stderr[:300])
        rr = _sub4.run([exe], capture_output=True, text=True, timeout=60)
        if rr.returncode != 0:
            return ("RUN", rr.stderr[:300])
        return rr.stdout.strip().split("\n")

    _ps4src = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"),
                      encoding="utf-8").read()
    # gcc is not a build dependency of this project - the consoles are cross-compiled - so a
    # machine without one skips the two C halves rather than failing. node is already required.
    try:
        _have_cc = _sub4.run(["gcc", "--version"], capture_output=True,
                             text=True, timeout=30).returncode == 0
    except Exception:
        _have_cc = False
    _a5 = _cstem(_ps5L, "pm_stem", _STEMS) if _have_cc else None
    _a4 = _cstem(_ps4src, "p4_stem", _STEMS) if _have_cc else None
    if not _have_cc:
        ok(True, "the two consoles' stem rules (skipped - no gcc to run them with)")
    else:
        ok(isinstance(_a5, list), "the PS5's stem rule compiles and runs",
           str(_a5)[:300] if not isinstance(_a5, list) else "")
        ok(isinstance(_a4, list), "the PS4's stem rule compiles and runs",
           str(_a4)[:300] if not isinstance(_a4, list) else "")
    if _rS.returncode == 0 and isinstance(_a5, list) and isinstance(_a4, list):
        _ajs = _json4.loads(_rS.stdout)
        _bad = []
        for _k, _nm in enumerate(_STEMS):
            if not (_ajs[_k] == _a5[_k] == _a4[_k]):
                _bad.append("%s -> page %r, PS5 %r, PS4 %r" % (_nm, _ajs[_k], _a5[_k], _a4[_k]))
        ok(not _bad,
           "all three stem rules agree on %d real payload names" % len(_STEMS),
           "; ".join(_bad[:4]))
        # ...and the specific thing that was wrong: a version suffix really is removed.
        ok(_a5[0] == "webkit-autoloader-installer" and _a4[0] == "webkit-autoloader-installer",
           "a _v1.2.3 suffix is stripped on both consoles",
           "PS5 %r / PS4 %r" % (_a5[0], _a4[0]))
        ok(_a5[0] == _a5[1] == _a5[2],
           "two downloads and the bundled copy of one payload share a stem",
           "which is what makes 'replace the previous copy' possible")

    # A CONSOLE THAT CANNOT ANSWER MUST NOT READ AS "NO RELEASES" - and now it does not have to
    # answer at all, because the PAGE can read GitHub itself.
    #
    # Both consoles reply 200 {} to a route they do not have, and the PS4's own GitHub lane fails
    # before TLS is reached at all (send=0x804101e2, which is libnet's RESOLVER_ETIMEDOUT - the
    # name never resolves inside that process). Either way the old answer was null, every project
    # landed in none of the drawer's buckets, and the drawer printed "Everything matches the
    # newest release" about a check that never happened. That is "the ps4 updates are not showing
    # up at all": not "checked and found nothing" but "could not check and said nothing".
    #
    # The page runs in the console's own browser, which has TLS and a resolver that work, and
    # api.github.com sends permissive CORS for public reads - phbSelfCheck has relied on that for
    # this app's own release all along. Three cases, all run:
    #   1 a route that is not there      -> the page reads GitHub and gets the release
    #   2 the console answers an error   -> same, and the page's answer wins
    #   3 GitHub cannot be reached       -> a refusal CARRYING A REASON, never "no releases"
    _REL = ('{"tag_name":"v2.0","html_url":"p","published_at":"2026-10-09T00:00:00Z",'
            '"prerelease":false,"draft":false,'
            '"assets":[{"name":"a.elf","url":"u","size":9,"digest":"sha256:ab"}]}')
    _jsU = ("var CALLS=[],MODE='empty',FETCHES=0;\n"
            # 3.99.5 (CONTRACT C5): the page asks through apiAt(base, ...); here every base is the
            # one stub.
            "function apiAt(b,u,o,ms){ return api(u,o,ms); }\n"
            "function api(u){ CALLS.push(u);\n"
            "  if(MODE==='error') return Promise.resolve({ok:false,error:'could not reach GitHub'});\n"
            "  return Promise.resolve({}); }\n"
            "function fetch(u,o){ FETCHES++;\n"
            "  if(MODE==='nogh') return Promise.reject(new Error('offline'));\n"
            "  return Promise.resolve({ok:true,status:200,\n"
            "    json:function(){ return Promise.resolve([" + _REL + "]); }}); }\n"
            + _jsfn(_uiL, "phbLinkedIn") + "\n"
            + _jsfn(_uiL, "phbGhRelease") + "\n"
            + _jsfn(_uiL, "phbUpstream") + "\n"
            "var OUT={};\n"
            "function one(name,mode){ return new Promise(function(done){\n"
            "  MODE=mode; CALLS=[]; FETCHES=0; PHB.gh={};\n"
            "  phbUpstream('owner/'+name, false).then(function(r){\n"
            "    OUT[name]={ok:!!(r&&r.ok), tag:(r&&r.tag)||'', err:(r&&r.error)||'',\n"
            "                isNull:(r===null), api:CALLS.length, gh:FETCHES};\n"
            "    done(); }); }); }\n"
            "one('noroute','empty').then(function(){ return one('conerr','error'); })\n"
            " .then(function(){ return one('nogh','nogh'); })\n"
            " .then(function(){ console.log(JSON.stringify(OUT)); });\n")
    _fU = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fU.write("var PHB={gh:{}};\n" + _jsU)
    _fU.close()
    _rU = _sub4.run(["node", _fU.name], capture_output=True, text=True, timeout=90)
    ok(_rU.returncode == 0, "the upstream ask runs clean", (_rU.stderr or "")[:400])
    if _rU.returncode == 0:
        _dU = _json4.loads(_rU.stdout)
        ok(_dU["noroute"]["ok"] and _dU["noroute"]["tag"] == "v2.0",
           "a console with no such route: the PAGE reads the release instead",
           "got %r" % (_dU["noroute"],))
        ok(_dU["noroute"]["gh"] == 1 and _dU["noroute"]["api"] == 1,
           "...asking the console once and GitHub once, not fourteen times",
           "api=%d github=%d" % (_dU["noroute"]["api"], _dU["noroute"]["gh"]))
        ok(_dU["conerr"]["ok"] and _dU["conerr"]["tag"] == "v2.0",
           "a console that answers an error: the page's own read wins",
           "got %r" % (_dU["conerr"],))
        ok((not _dU["nogh"]["ok"]) and _dU["nogh"]["err"] and not _dU["nogh"]["isNull"],
           "neither reachable: a refusal that carries a reason, never 'no releases'",
           "got %r" % (_dU["nogh"],))
        # RATE LIMITING IS THE ONE ERROR NOT WORTH RE-ASKING. It is GitHub refusing this address,
        # and asking again from the same address is how one refusal becomes an hour of them.
        ok("rate-limited" in _jsfn(_uiL, "phbUpstream"),
           "...and a rate-limited console is not re-asked from the same address")
    # phbConsoleCheck is the guard that makes sure the list exists; phbConsoleSweep is the body
    # that does the asking, so the "nobody answered" refusal lives there.
    ok("cannot check for updates" in _jsfn(_uiL, "phbConsoleSweep"),
       "a sweep where nothing answered hands back to the fallback rather than reporting nothing")

    # THE PS4 HAS THE SAME LANE, FROM THE SAME SOURCE. A route on one console only is a silent
    # dead button on the other, which this project has a rule about.
    _ps4L = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"),
                    encoding="utf-8").read()
    _lane = os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h")
    ok(os.path.exists(_lane), "the PS4 carries the generated GitHub lane")
    ok('#include "github_lane.h"' in _ps4L, "...and includes it")
    for _r4 in ('"/api/payloads/upstream"', '"/api/engine/fetch"', '"/api/download/status"'):
        ok(_r4 in _ps4L, "the PS4 answers %s" % _r4.strip('"'))
        ok(_r4 in _ps5L, "the PS5 answers %s" % _r4.strip('"'))
    for _hook in ("pms_dl_progress", "pms_dl_cancelled", "pms_dl_expected"):
        ok(("static void %s(" % _hook) in _ps4L or ("static int %s(" % _hook) in _ps4L
           or ("static long long %s(" % _hook) in _ps4L,
           "the PS4 implements %s over its own download job" % _hook)
    ok("signal(SIGPIPE, SIG_IGN)" in _ps4L, "the PS4 still ignores SIGPIPE")
    _b4 = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "build-wsl.sh"),
                  encoding="utf-8").read()
    _b5 = io.open(os.path.join(ROOT, "ps5-app", "onconsole", "build-wsl.sh"),
                  encoding="utf-8").read()
    ok("-lSceSsl" in _b4 and "-lSceHttp" in _b4, "the PS4 links the TLS libraries")
    for _bs, _who in ((_b4, "PS4"), (_b5, "PS5")):
        ok("ps4_sync_github_lane.py" in _bs,
           "the %s build refuses a drifted copy of the lane" % _who,
           "a copy nobody checks is a copy that rots")

    # ---------------------------------------------------------------- the Updates drawer, no PC
    #
    # Reported by the owner: "the updates are not being fetched when the companion is off, only
    # works when the companion is up". It was call ORDER. openPHB fired phbLoad() and
    # phbCheck(false) in the same breath, and phbLoad is asynchronous - it asks /api/payloads,
    # fetches the catalogue, and only THEN sets PHB.items. With a companion that did not matter,
    # because /api/payloads/updates answers from the server's own catalogue; with none, the sweep
    # is built FROM PHB.items, so it found no projects, asked nobody, and reported nothing - which
    # on this drawer is indistinguishable from "everything is current".
    #
    # The test exercises the ORDER: the real functions, PHB.items empty, rows required back.
    _UPD_PAY = {
        "ok": True, "on_console": True, "platform": "PS5", "console": "c1",
        "shop_version": "3.97.0", "items": None,
        "hb_dir": "/data/pkg-mutant-shop/homebrews",
        "state": {"live": ["ftpsrv.elf"], "kept": [], "apps": ["PPSA50011", "BGEN00070"],
                  # 229,112 bytes: an OLDER ftpsrv than 1.16-ng-stable's 230,640. From 3.99.4
                  # the console lane proves a copy by ITS OWN length, so a console holding the
                  # release's exact length would rightly read as current - this one must not.
                  "have": [{"n": "ftpsrv.elf", "s": 229112, "v": ""},
                           {"n": "webkit-autoloader-installer.elf", "s": 2311424, "v": ""}]},
    }
    _UPD_CAT = {"items": [
        {"id": "ftpsrv", "platform": "PS5", "kind": "payload", "title": "FTP server",
         "repo": "drakmor/ftpsrv", "asset": "ftpsrv", "file": "ftpsrv.elf",
         "version": "1.15-ng-stable", "version_from": "release",
         # the folder's copy, which is the one this console holds (229,112 bytes, below)
         "size": 229112},
        {"id": "webkit-autoloader-installer", "platform": "PS5", "kind": "payload",
         "title": "WebKit autoloader installer", "repo": "itsPLK/ps5-webkit-autoloader",
         "asset": "installer", "file": "webkit-autoloader-installer.elf",
         "version": "0.5.2", "version_from": "release", "size": 2311424},
        # An INSTALLED FOLDER APP: the console holds no package file for it, which is the case
        # that used to be left out of the comparison altogether.
        {"id": "PPSA50011", "platform": "PS5", "kind": "homebrew", "title": "PS5X360",
         "repo": "BrinooTk/PS5X360", "asset": "PPSA50011", "ext": ".zip",
         "title_id": "PPSA50011", "version": "v0.5.7-fix.1", "version_from": "release"},
        # A PACKAGE WHOSE PROJECT TAGS ITS RELEASES WITH MORE THAN THE PACKAGE CAN CARRY. This is
        # RArch, which the owner met an hour after 3.99.2 went out: param.sfo says 1.22.2 and the
        # release is rarch-v1.22.2-15, so as numbers the release is for ever newer than the file
        # it came from. The bytes are the same bytes, and that is what settles it. (A PS4 package
        # in life; the console this harness drives is a PS5 and the rule knows nothing about
        # platforms.)
        {"id": "BGEN00070", "platform": "PS5", "kind": "homebrew", "title": "RArch",
         "repo": "gen04177/rarch-ps4", "asset": "BGEN00070", "ext": ".pkg",
         "title_id": "BGEN00070", "version": "1.22.2", "version_from": "",
         "size": 21823488, "sha256": "e" * 64, "app_version": "1.22.2"},
    ]}
    _UPD_UP = {
        "gen04177/rarch-ps4": {
            "ok": True, "tag": "rarch-v1.22.2-15", "page": "p", "published": "2026-09-19",
            "prerelease": False, "stable_tag": "", "error": "", "age": 1,
            "assets": [{"name": "IV0000-BGEN00070_00-RARCH00000000000.pkg", "url": "ur",
                        "size": 21823488, "digest": ""},
                       {"name": "IV0000-BGEN00071_00-RARCHCOREINST000.pkg", "url": "uc",
                        "size": 535625728, "digest": ""}],
        },
        "drakmor/ftpsrv": {
            "ok": True, "tag": "1.16-ng-stable", "page": "p", "published": "2026-09-20",
            "prerelease": False, "stable_tag": "", "error": "", "age": 1,
            "assets": [{"name": "ftpsrv-ps4.elf", "url": "u1", "size": 166072, "digest": "a" * 64},
                       {"name": "ftpsrv-ps5.elf", "url": "u2", "size": 230640,
                        "digest": "b" * 64}]},
        "itsPLK/ps5-webkit-autoloader": {
            "ok": True, "tag": "v0.6.1", "page": "p", "published": "2026-10-01",
            "prerelease": False, "stable_tag": "", "error": "", "age": 1,
            "assets": [{"name": "webkit-autoloader-installer_v0.6.1.elf", "url": "u3",
                        "size": 3556608, "digest": "c" * 64}]},
        "BrinooTk/PS5X360": {
            "ok": True, "tag": "v0.5.8-fix1", "page": "p", "published": "2026-10-02",
            "prerelease": False, "stable_tag": "", "error": "", "age": 1,
            "assets": [{"name": "PPSA50011.zip", "url": "u4", "size": 99, "digest": "d" * 64}]},
    }
    _UPD_FNS = ["phbStem", "phbKeptFor", "phbFromConsole", "phbSort", "phbLoad", "phbUpstream",
                "phbPickAsset", "phbNewer", "phbVerSame", "phbConsoleCheck", "phbConsoleSweep",
                "phbRowsFor",
                # Where an item's upstream is, which is no longer always a GitHub project.
                "phbSourceKey", "phbHasUpstream",
                # What phbFromConsole and phbRowsFor read since 3.99.4.
                "phbAppFolder", "phbMajorMinor"]
    # 3.99.4: the sweep asks each item through phbUpstreamFor (its own page first, then its
    # GitHub project), the same rule as the companion's upstream_lanes - lifted when the page has it.
    _uiS = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    if "function phbUpstreamFor(" in _uiS:
        _UPD_FNS.append("phbUpstreamFor")
    # 3.99.5 (CONTRACT A7.0, E2): phbLoad asks the console with ?stems=/?ports= and knows when the
    # PC cannot reach the console that served the page - lifted when the page has them.
    # ...and reads a console's notes and fields by the con block's own two text rules.
    for _f5 in ("phbRunStem", "phbLiveQuery", "phbLivePortsQuery", "phbCantReach", "phbPyStrip",
                "phbNoteTag"):
        if "function %s(" % _f5 in _uiS:
            _UPD_FNS.append(_f5)

    def _sweep_js(src, pay=None):
        return ("var CALLS=[];\n"
                # The console's library: RArch installed at its own number, 1.22.2 - the number the
                # folder's copy carries, so the folder's proof is about this console's copy too.
                "var state={games:[{title_id:'BGEN00070',installed_version:'1.22.2'}]};\n"
                "var PHB={open:true,items:[],ups:[],platform:\"\",console:\"\",sig:\"\","
                "onConsole:false,consoleVer:\"\",dl:null};\n"
                "var PAY=" + _json4.dumps(pay or _UPD_PAY) + ";\n"
                "var CAT=" + _json4.dumps(_UPD_CAT) + ";\n"
                "var UP=" + _json4.dumps(_UPD_UP) + ";\n"
                "function t(k){ return k; }\n"
                "function toast(){}\n"
                "function phbPaint(){}\n"
                "function phbUpsPaint(){}\n"
                "function esc(x){ return String(x); }\n"
                # 3.99.5 (CONTRACT C5, E2): every PHB request names its base; one stub serves all
                # of them, and the automatic check the poll schedules is not this sweep's business.
                "var PHB_GOLDHEN_PORTS=[2121,1337], API='', API_ORIGIN='';\n"
                "function apiAt(b,u,o,ms){ return api(u,o,ms); }\n"
                "function phbAutoCheck(){ return Promise.resolve(null); }\n"
                "function pollQueue(){}\n"
                "function api(u){\n"
                "  CALLS.push(u);\n"
                "  if(u.indexOf('/api/payloads/upstream')===0){\n"
                "    var m=/repo=([^&]+)/.exec(u);\n"
                "    return Promise.resolve(UP[m?decodeURIComponent(m[1]):'']||{});\n"
                "  }\n"
                "  if(u.indexOf('/api/payloads')===0) return Promise.resolve(PAY);\n"
                "  if(u.indexOf('assets/payloads-catalog.json')===0) return Promise.resolve(CAT);\n"
                "  return Promise.resolve({});\n"
                "}\n"
                + "\n".join(_jsfn(src, f) for f in _UPD_FNS) + "\n"
                "phbConsoleCheck(false).then(function(rows){\n"
                "  console.log(JSON.stringify({rows:rows.length,\n"
                "    updates:rows.filter(function(r){return r.newer;}).length,\n"
                "    titles:rows.filter(function(r){return r.newer;})\n"
                "            .map(function(r){return r.title+' -> '+r.asset;}),\n"
                "    haves:rows.map(function(r){return r.title+'='+r.have;}),\n"
                "    asked:CALLS.filter(function(c){return c.indexOf('upstream')>=0;}).length}));\n"
                "}).catch(function(e){ console.log(JSON.stringify({error:String(e)})); });\n")

    def _sweep_run(src, pay=None):
        _f = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
        _f.write(_sweep_js(src, pay))
        _f.close()
        _r = _sub4.run(["node", _f.name], capture_output=True, text=True, timeout=120)
        if _r.returncode != 0:
            return {"error": (_r.stderr or "")[:300]}
        try:
            return _json4.loads(_r.stdout)
        except Exception as _e:
            return {"error": "%s / %s" % (_e, (_r.stdout or "")[:200])}

    _uiL = io.open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8").read()
    _ps5L = io.open(os.path.join(ROOT, "ps5-app", "onconsole", "server.c"),
                    encoding="utf-8").read()
    _ps4A = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c"),
                    encoding="utf-8").read()

    _sw = _sweep_run(_uiL)
    ok(not _sw.get("error"), "the update sweep runs from a cold panel", str(_sw.get("error"))[:300])
    ok(_sw.get("rows") == 4, "...and builds a row for every project this console has",
       "it built %r rows" % _sw.get("rows"))
    ok(_sw.get("updates") == 3,
       "...finds the three real updates, including the installed folder app",
       "found %r: %r" % (_sw.get("updates"), _sw.get("titles")))
    ok(_sw.get("asked") == 4, "...and actually asked the console about each project",
       "it asked %r times" % _sw.get("asked"))
    # ...AND THE FOURTH IS NOT ONE OF THEM. RArch's package carries 1.22.2 and its release is
    # tagged rarch-v1.22.2-15, so as numbers the release wins for ever - but the file is the exact
    # size of that release's asset, so it IS that release and there is nothing to take.
    ok(not any("RArch" in x for x in (_sw.get("titles") or [])),
       "a file that is byte-for-byte the newest release is not offered as an update",
       "offered: %r" % (_sw.get("titles"),))
    ok("RArch=rarch-v1.22.2-15" in (_sw.get("haves") or []),
       "...and the row says which release it is, not what the file calls itself",
       "haves: %r" % (_sw.get("haves"),))
    ok(any("ftpsrv-ps5.elf" in x for x in (_sw.get("titles") or [])),
       "...and picked the PS5 file out of a release that ships both")

    # AND THE CHECK BITES. Remove the guard - the state the owner reported - and it must go back
    # to reporting nothing.
    _GUARD = ("""  if(!(PHB.items||[]).length)
    return Promise.resolve(phbLoad(true)).then(function(){ return phbConsoleSweep(force); });
  return phbConsoleSweep(force);""")
    ok(_GUARD in _uiL, "the guard is where this check thinks it is")
    if _GUARD in _uiL:
        _sw2 = _sweep_run(_uiL.replace(_GUARD, "  return phbConsoleSweep(force);", 1))
        ok(_sw2.get("rows") == 0 and _sw2.get("asked") == 0,
           "...and without it the sweep reports nothing, which is what was reported",
           "removing the guard changed nothing: %r" % (_sw2,))

    # THE VERSION THE CONSOLE TOOK beats the catalogue's, which is what stops a row offering the
    # same update for ever.
    _pay2 = _json4.loads(_json4.dumps(_UPD_PAY))
    _pay2["state"]["have"][0]["v"] = "1.16-ng-stable"      # ftpsrv, already taken...
    _pay2["state"]["have"][0]["s"] = 230640                # ...so the console holds 1.16's bytes
    _sw3 = _sweep_run(_uiL, _pay2)
    ok(not _sw3.get("error"), "the sweep runs with a version recorded on the console")
    ok("FTP server=1.16-ng-stable" in (_sw3.get("haves") or []),
       "a payload compares against the release the CONSOLE took, not the catalogue's",
       "%r" % (_sw3.get("haves"),))
    ok(_sw3.get("updates") == 2,
       "...so an update already taken stops being offered",
       "still offering %r" % (_sw3.get("titles"),))

    # The console writes that version down, and reports it.
    ok("dl_take_note" in _ps5L and "dl_taken_version" in _ps5L,
       "the console records which release it took, beside the file")
    # 3.99.4 reads query values with a reader that refuses one that does not fit (qparam_fit).
    ok(('qparam(rawpath, "tag", rtag' in _ps5L or 'qparam_fit(rawpath, "tag", rtag' in _ps5L)
       and ('qparam(rawpath, "tag", rtag' in _ps4A or 'qparam_fit(rawpath, "tag", rtag' in _ps4A),
       "both consoles accept the release tag on a download")
    ok('"v":"%s"' in _ps5L or '\\"v\\":\\"%s\\"' in _ps5L,
       "...and report it in the lists the panel reads")
    ok("&tag=" in _uiL, "the page sends the tag with the download")

    # RUN THE COPY THE OWNER DOWNLOADED - but only one this lane put there.
    ok("if (dtag[0]) {" in _ps5L,
       "Run prefers a downloaded payload only when this lane recorded its release",
       "'not bundled' does not mean 'newer' - the folder holds copies a PC left behind")

    # The rest of the drawer's confirmed defects.
    _ups = _jsfn(_uiL, "phbUpstream")
    # A PENDING REPLY IS NEVER COUNTED AS CHECKED - that is what filled the drawer with dimmed
    # "1.16-ng-stable -> ?" rows under a green "Everything matches the newest release". It no
    # longer answers null either: after the last try the PAGE reads GitHub itself, which is what
    # makes a PS4 - whose own GitHub lane cannot resolve a name at all - able to check.
    ok("if(tries>0)" in _ups and "phbGhRelease(repo,force)" in _ups,
       "a project still pending after the last try is read by the page itself",
       "a pending reply counted as checked, and it carries no version")
    ok("return null;" not in _ups,
       "...so 'nobody answered' is no longer the end of the question")
    for _src, _who in ((_ps5L, "PS5"), (_ps4A, "PS4")):
        ok("if (force && e) e->at = 0;" in _src,
           "a forced update check really refreshes on the %s" % _who,
           "the page's own poll carries no force, so the old answer wins")
    _jw = _jsfn(_uiL, "phbJobWatch")
    ok('j.state==="idle"' in _jw, "a cancelled download ends the wait rather than spinning")
    ok("missed>10" in _jw, "...and so does a job that never appears")
    # 3.99.5 (CONTRACT D4): PHB.dls maps each job to the base it runs on.
    ok(("PHB.dl=jobId" in _jw or "PHB.dls[" in _jw) and "phbDlDone" in _uiL,
       "a running download is visible to the drawer, so it can offer a Cancel")
    ok('id="phbUpStop"' in _uiL and '"/api/download/cancel"' in _uiL,
       "...and that Cancel exists and is wired",
       "phb_cancel was in all fifteen dictionaries and used nowhere")
    _upaint = _jsfn(_uiL, "phbUpsPaint")
    # THE TWO LISTS MUST AGREE, and the test is that they use the same words. The drawer draws a
    # row either as a button or as a link, and "Update all" walks a separately filtered list; while
    # one dropped archives and the other counted them, "Update all" under three visible rows did
    # nothing at all on a PC-less PS5 whose updates were all emulators.
    #
    # AND NEITHER DROPS AN ARCHIVE ANY MORE. Both used to, because neither ELF could open a .zip -
    # which is what turned an available emulator update into a link to somebody's GitHub page.
    # The console installs archives now, so an archive row is a button like every other row and
    # "Update all" takes it. Our own release on a PC is the one case still drawn as a link, and it
    # is the one case both lists still skip: the exe replaces itself down a different road.
    ok("u.archive && PHB.onConsole) return false" not in _upaint,
       "Update all no longer skips an archive on the console",
       "the console can install one now, so there is nothing to skip")
    ok("u.self && !PHB.onConsole) return false" in _upaint,
       "...and still skips our own release on a PC, which replaces itself another way")
    ok("_took++" in _upaint and "phb_upd_took" in _upaint,
       "...carries on past a refusal, and says how many it took",
       "it stopped at the first archive and said nothing")
    ok("!(u.archive && PHB.onConsole)" not in _upaint,
       "Take it anyway is offered for an archive on the console too",
       "it was withheld because every press refused; the press works now")
    # A LINK IS NOW LEFT FOR EXACTLY ONE CASE, and that is worth pinning: an archive row drawn as
    # an <a> to a release page is the owner's original complaint, in markup.
    ok("u.archive && PHB.onConsole && u.url" not in _upaint,
       "an archive update is not drawn as a link to the project's release page",
       "that redirect is the thing the on-console archive lane was built to end")
    ok("Promise.race" in _jsfn(_uiL, "phbSelfCheck"),
       "the page's own release check cannot hang for ever")
    _sweepfn = _jsfn(_uiL, "phbConsoleSweep")
    ok("cannot check for updates" in _sweepfn,
       "a sweep where nothing answered hands back to the fallback")
    ok("no project could be reached" in _uiL,
       "...and so does one where every project errored",
       "a console whose TLS does not work should still get the page's own read")
    ok("phbLoad(true)" in _jsfn(_uiL, "phbConsoleCheck"),
       "a sweep asked before the list exists loads it first",
       "that is the order openPHB used, and it reported nothing")
    ok("i*80" in _sweepfn and "repos.reduce(" not in _sweepfn,
       "every project is asked at once rather than in a chain",
       "the chain left a cold panel at 'working' for over half a minute")

    # And the tiles / Get more drawer.
    ok('want=ext || (it.kind==="homebrew" ? ".pkg" : ".elf")' in _uiL,
       "a package with no `ext` in the catalogue is still installed after downloading",
       "Itemzflow's two entries carry none, so the install step never ran")
    ok("PHB.hbDir ||" in _jsfn(_uiL, "phbConsoleDest"),
       "a downloaded package lands in the folder the console lists")
    ok("o.have = !!(o.here || o.installed===true);" in _jsfn(_uiL, "phbFromConsole"),
       "the build machine's `have` does not reach the console lane")
    ok("o.console_version" in _jsfn(_uiL, "phbFromConsole"),
       "...and the console's own version is carried onto the item")
    _acts = _jsfn(_uiL, "phbActs")
    # NO `get` ON A TILE, which is how 3.96.0 had it - phbActs did not exist there and the row was
    # nine hardcoded lines offering Run and Send again. Fetching belongs to the Download drawer:
    # that drawer is a list of things to get, which is a different question from what this tile can
    # do, and a third verb is what turned one press into a menu.
    ok('k:"get"' not in _acts,
       "a tile does not offer to fetch - that is the Download drawer's job",
       "the owner: \"we only had two buttons in each selection... Run and Send Again\"")
    ok('k:"seed"' not in _acts and "helper_for" not in _acts and "help:" not in _acts,
       "...and it offers no Keep on the console, and no row per helper either")
    # SIX PUSHES, AND THAT IS THE WHOLE MATRIX. Counting them is how this file notices a verb
    # arriving, and it has done its job twice now - the fifth was wrong and was removed, the sixth
    # is this one and is deliberate:
    #   console lane  Run (a payload the console holds)
    #                 Install (a package the console holds)
    #                 Install (anything else the console can FETCH for itself)   <-- the sixth
    #   PC lane       Run + Send again (a payload)
    #                 Send again (a homebrew)
    # The sixth exists because without it a folder app had NO verb at all on a console with no PC:
    # `here` comes from the console's kept list and that lists .pkg files only, so all six
    # emulators returned an empty matrix. Measured before the fix: 8 of 9 homebrew tiles on the
    # PS5 and 4 of 4 on the PS4 answered a press with the word "Installed" and did nothing.
    # EIGHT FROM 3.99.0, and the two new ones are each one of the same three words:
    #   PC lane       Send again (a file that is PLACED rather than run - its only verb)
    #                 Install (a homebrew nobody holds yet that this PC can fetch)   <-- see _CASES
    # Neither is a third verb on any tile: a tile still shows one or two.
    ok(_acts.count('out.push(') == 8,
       "...so phbActs pushes exactly eight verbs, and they are Run, Install and Send again",
       "%d push(es)" % _acts.count('out.push('))
    ok(sorted(set(re.findall(r'out\.push\(\{k:"([a-z]+)"', _acts))) == ["install", "run", "send"],
       "...three words and no more",
       ", ".join(sorted(set(re.findall(r'out\.push\(\{k:"([a-z]+)"', _acts)))))
    # AND THE SIXTH IS GATED ON BEING ABLE TO ACTUALLY LAND IT. A package goes to the console's own
    # installer and needs no root; a folder app or an archive is placed by us and needs one, and
    # phbConsoleRoot answers "" on a console that mounts no app folders (every PS4).
    # THIS WAS THE TEXT OF THE CONDITION, which proves a line was typed. The two cases added to
    # _CASES above RUN it instead - a direct source with no repo gets Install, half a direct
    # source gets nothing - and the place that needs holding is that all three gates ask the SAME
    # question, so one of them cannot be taught about a new kind of upstream and the others not.
    ok("phbHasUpstream(" in _acts and "phbHasUpstream(" in _jsfn(_uiL, "phbWhyNot")
       and "phbHasUpstream(" in _jsfn(_uiL, "phbConsoleSweep"),
       "...and every gate asks one place whether this item has an upstream at all",
       "phbActs, phbWhyNot and the update sweep")
    ok('phbConsoleRoot(it)' in _acts,
       "...and the console only offers what it can both fetch and place",
       "a root is required for anything we place ourselves")
    # The PC lane keeps the word twice and correctly - a send really does send. What matters is
    # the console branch, which reads the package off the console's own disk.
    _consbranch = _acts[_acts.index("if(PHB.onConsole){"):_acts.index("  if(it.kind===\"payload\"){")]
    ok('t("phb_reinstall")' not in _consbranch,
       "the console branch does not say Send again, because nothing is sent",
       "the console reads the package off its own disk and installs it there")
    ok('phb_ours_downloaded' in _uiL,
       "taking our own release says what is left to do rather than 'Downloaded'")

    # THE PAGE MUST NOT ASK A PC FOR SOMETHING THE CONSOLE CAN DO. The archive row used to carry
    # "a PC running this app unpacks it", which was true until the console carried its own ZIP
    # reader; leaving it there made the drawer contradict the tile - the row said a PC was needed
    # and the console had just unpacked one. It places the app folder at /data/homebrew/<TITLEID>
    # and MERGES into it, which is byte-for-byte what _run_mount does when a PC pushes the same
    # folder (companion/server.py, the `os.path.isdir(local)` branch).
    _gets = _jsfn(_uiL, "phbGetsPaint")
    ok('t("phb_archive_pc")' not in _gets,
       "no row tells the owner a PC is needed to unpack something the console unpacks itself")
    ok("phbHasUpstream(" in _gets and "i.source_only" in _gets and "i.ours" in _gets,
       "...and the drawer lists only what pressing it would actually download",
       "a helper with no upstream, or our own app, is not a thing to 'get more' of")
    ok(_gets.count('t("phb_needs_pc")') <= 1,
       "every other row offers a button",
       "the drawer still tells the owner to go and find a PC")
    _upone = _jsfn(_uiL, "phbUpOne")
    ok("phbConsoleGet" in _upone,
       "Update takes the file on the console instead of reporting that it cannot")


    # ---- WHERE A FOLDER APP GOES, AND IT IS NOT THE SYSTEM PARTITION -------------------------
    # MEASURED ON THE PS5 OVER FTP during the restore pass: /mnt/ext1/homebrew held PPSA99203 and
    # PPSA50011 from the PC lane, and /data/homebrew held PPSA99203, PPSA50011 and PPSA99008 from
    # the console's own lane - the SAME title ids in two folders the backup service both scans,
    # with different eboot sizes, because the console installed its updates beside the PC's copies
    # instead of replacing them. That is the owner's "now we have duplicated things inside the
    # folders like homebrew folders", and the cause was one invented default in the page.
    _root = _jsfn(_uiL, "phbConsoleRoot")
    ok('"/data/homebrew"' not in _root and "'/data/homebrew'" not in _root,
       "the page never sends a folder app to /data/homebrew",
       # NOT "the 31 GB system partition", which this said and which is simply wrong: measured,
       # the internal drive is 673.9 GB with 351.6 GB free and /data/homebrew alone holds
       # 147.6 GB. The reason is that it is a SECOND scanned root for the same thing, and two
       # scanned roots is how one app becomes two.
       "a second root the backup service also scans")
    ok("PHB.hbRoot" in _root,
       "...it uses the root the console itself reports")
    ok('PHB.hbRoot=r.hb_root' in _uiL.replace(" ", ""),
       "...which is read out of the /api/payloads reply")
    # The quotes are backslash-escaped in the C source, so the needle carries them too.
    ok('hb_root\\":\\"%s' in _ps5c and "HOMEBREW_DIR" in _ps5c,
       "...and the PS5 puts that root in the reply, from its own constant")
    # AND THE CONSOLE DOES NOT TAKE THE PAGE'S WORD FOR IT. An absolute path was the only test, so
    # a page cached from an older build could still spend 752 MB writing an emulator onto /data.
    ok('strcmp(aroot, HOMEBREW_DIR)' in _ps5c,
       "the console refuses an unpack root that is not its own app drive or a USB drive")

    # ---- AN ARROW BETWEEN TWO EQUAL NUMBERS IS NOT AN UPDATE ---------------------------------
    # Itemzflow holds 01.08 on the PS4 and publishes 1.08: identical. On the PS5 it holds 1.14
    # against an upstream 1.08: we are AHEAD. Both were drawn as "x -> y" rows with a link, in the
    # drawer whose only other output is a count of updates. Both read as an update; one of them
    # offered a downgrade.
    # RUN, NOT READ. This was two substring checks, and both passed while the code was broken on
    # purpose: putting `false &&` in front of phbNewer leaves its text exactly where it was. The
    # decision lives in phbUpsBuckets now - a plain function of its arguments - so the cases
    # measured on the two consoles can be put through the real one.
    _buckets = _jsfn(_uiL, "phbUpsBuckets")
    _same = _jsfn(_uiL, "phbVerSame")
    _newer = _jsfn(_uiL, "phbNewer")
    ok(bool(_buckets) and bool(_same) and bool(_newer),
       "the update drawer's bucket decision is one runnable function")
    # (label, tab, row, bucket) - every row was read off a live console during this pass.
    # "nowhere" means the drawer draws nothing for it: either it is not this tab's console, or
    # there is genuinely nothing to report about it.
    _UPS = [
        ("Itemzflow on the PS4: holds 01.08, publishes 1.08 - the same number", "PS4",
         {"id": "ITEM00001", "platform": "PS4", "have": "01.08", "tag": "1.08",
          "why": "no-files", "newer": False, "error": ""}, "nowhere"),
        ("Itemzflow on the PS5: holds 1.14 against an upstream 1.08 - we are ahead", "PS5",
         {"id": "ITEM00001", "platform": "PS5", "have": "1.14", "tag": "1.08",
          "why": "no-files", "newer": False, "error": ""}, "nowhere"),
        ("RetroArch on the PS5: 01.00 against v1.0.0-beta.1, and there is a file to take", "PS5",
         {"id": "PPSA99169", "platform": "PS5", "have": "01.00", "app_version": "01.00",
          "tag": "v1.0.0-beta.1", "why": "cannot-compare", "newer": False, "error": "",
          "asset": True}, "unsure"),
        ("DolphinPS4: 03.51 -> v04.02, and the lane is sure", "PS4",
         {"id": "DLPH00010", "platform": "PS4", "have": "03.51", "tag": "v04.02",
          "why": "", "newer": True, "error": ""}, "rows"),
        ("a check that failed is a problem, not an update", "PS4",
         {"id": "x", "platform": "PS4", "have": "1", "tag": "2", "newer": False,
          "error": "rate-limited"}, "probs"),
        # THE DRAWER IS PER TAB. A PS5 tab once listed five PS4 payloads and wrote "PS5" beside
        # fourteen rows on a panel whose header already said PS5.
        ("a PS4 update is not drawn on the PS5 tab, however sure the lane is", "PS5",
         {"id": "y", "platform": "PS4", "have": "1", "tag": "2", "newer": True,
          "error": ""}, "not this tab"),
    ]
    _jsU2 = (_same + "\n" + _newer + "\n" + _buckets + "\n"
             + "var C=" + _json4.dumps([[a, b, c] for a, b, c, _d in _UPS]) + ";\n"
             + "var out=C.map(function(c){\n"
               "  var w=phbUpsBuckets([c[2]], c[1]);\n"
               "  if(!w.mine.length)  return 'not this tab';\n"
               "  if(w.rows.length)   return 'rows';\n"
               "  if(w.probs.length)  return 'probs';\n"
               "  if(w.unsure.length) return 'unsure';\n"
               "  return 'nowhere'; });\n"
               "console.log(JSON.stringify(out));\n")
    _fU2 = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fU2.write(_jsU2)
    _fU2.close()
    _rU2 = _sub4.run(["node", _fU2.name], capture_output=True, text=True, timeout=90)
    ok(_rU2.returncode == 0, "...and it runs clean", (_rU2.stderr or "")[:300])
    if _rU2.returncode == 0:
        for (_lbl, _tab, _row, _want), _got in zip(_UPS, _json4.loads(_rU2.stdout)):
            ok(_got == _want, "%s -> %s" % (_lbl, _want), "it landed in %r" % _got)

    # AND THE WATCHER'S THREE BUDGETS ARE DECLARED, not left to become implicit globals. Dropping
    # `odd` from the declaration kept every mention of it in the body, so the old check passed -
    # and `odd` became a global shared by every watcher that ever runs.
    _watchD = _jsfn(_uiL, "phbJobWatch")
    for _c in ("missed", "gone", "odd"):
        ok(("var " + _c + "=0") in _watchD.replace(", ", ", var ").replace("var var ", "var ")
           or (_c + "=0") in _watchD.split("return new Promise")[0],
           "the job watcher declares its %s budget before using it" % _c,
           "an undeclared counter is shared by every watcher at once")

    # ---- A PATCH ON A STICK MUST BE INSTALLABLE ----------------------------------------------
    # The PS4 sorts a USB patch into `updates` and leaves `base` empty, which is correct - but it
    # never emitted update_only, so updOnly() was false for every PS4 row and the footer took the
    # st==="none" road, found no base[0] and toasted "No installable base". The button two blocks
    # below already read "Install update" and was already enabled, so the press refused a label
    # that promised otherwise.
    ok('\\"update_only\\":%s' in _ps4c,
       "the PS4 says when a USB package has no base game of its own")
    ok("g.updates[g.updates.length-1],\"update\",$(\"#installAll\")" in _uiL.replace(" ", "").replace(
           "g.updates[g.updates.length-1],\"update\",$(\"#installAll\")",
           "g.updates[g.updates.length-1],\"update\",$(\"#installAll\")")
       or 'g.updates&&g.updates.length) installItem(g,g.updates[g.updates.length-1],"update"' in _uiL,
       "...and a title with no base installs the update instead of refusing")

    # ---- RUN STARTS WHAT WAS DOWNLOADED, NOT WHAT WAS SHIPPED --------------------------------
    # The PS4's /api/payloads/load asked the bundle FIRST and returned, so the scan for a
    # self-downloaded copy could only be reached for a stem the bundle has no entry for at all.
    # p4_stem strips the version suffix, so an update shares its stem with the shipped build: the
    # owner took an update, pressed Run, and the compiled-in build started.
    _load4 = _ps4c.split('if (!strcmp(path, "/api/payloads/load"))', 1)[1][:8000]
    _dl_at = _load4.find("dl_taken_version")
    # ...AND THE LOOP THAT RUNS THE BUNDLED COPY, not the other mention of the
    # bundle in here: the new block skips names the bundle already covers, so it
    # names PS4_PAYLOAD_BUNDLE too, earlier, and the short needle found that one.
    _bundle_at = _load4.find("const p4pb_entry_t *e = &PS4_PAYLOAD_BUNDLE[i]")
    ok(0 < _dl_at < _bundle_at,
       "the PS4 looks for a downloaded copy BEFORE the bundled one",
       "downloaded check at %d, bundle loop at %d" % (_dl_at, _bundle_at))
    # ...AND ONLY ONE IT DOWNLOADED ITSELF. Preferring any non-bundled file was tried on the PS5
    # and reversed: a second copy a PC left behind can be OLDER (OnionHEN.elf there is 350 KB
    # smaller than the shipped onionhen.elf). The release note is the proof of provenance.
    ok("if (!dtag[0]) continue;" in _load4,
       "...and prefers it only when this lane's own release note is beside it")

    # ---- NO PRESS IS LEFT SAYING "WORKING" FOR EVER -------------------------------------------
    # phbJobWatch gave a job four hours and asked nothing of it in between. Three arms retried
    # without a budget: a reply that was not ok, a transport failure, and a state it does not
    # handle. The owner: "it even gets stuck always".
    _watch = _jsfn(_uiL, "phbJobWatch")
    ok("gone" in _watch and "odd" in _watch,
       "the job watcher budgets transport failures and unknown states, not only time")
    ok(_watch.count("done({ok:false") >= 4,
       "...so every way of not finishing ends the wait and gives the button back",
       "%d terminal arms" % _watch.count("done({ok:false"))
    # SEPARATE COUNTERS, which is not a style point. companion/server.py:4673 carries the warning
    # in its own words: one unlucky connect spent all three strikes in four seconds, on an install
    # that was running perfectly.
    ok(_watch.count("gone=0") >= 1 and "++missed" in _watch,
       "...and a transport failure does not spend the registration budget")

    # ---- A CHAIN THAT THROWS MUST STILL CLEAN UP ---------------------------------------------
    # Each of these disables a control and clears it in a LATER .then, which a throw skips. One
    # throw left PHB.getting true for the rest of the session, and this function refuses every
    # press while it is set - no way back but a reload.
    # FROM 3.99.0 THE CLEAN-UP IS NOT IN EITHER FUNCTION, WHICH IS THE POINT. Both run their work
    # inside phbHeld(), which ends the hold in the same tick the work ends - resolved, rejected,
    # or thrown before it returned a promise - and tools/test_fresh_pc.py RUNS that against a
    # refusal, a throw and a job that never reports. What is pinned here is only that neither
    # function has gone back to writing a busy label into a node and hoping to take it back.
    for _fn, _what in (("phbUpOne", "the Update button comes back if the console lane throws"),
                       ("phbGetOne", "the Download drawer is not left refusing every press")):
        _src = _jsfn(_uiL, _fn)
        ok("phbHeld(hk," in _src and ".catch(function(){" in _src, _what,
           "%s does not run its work inside phbHeld" % _fn)
        ok("btn.textContent" not in _src and "btn.disabled" not in _src,
           "%s writes no busy label into the node that was pressed" % _fn,
           "the node is rebuilt under a running download, and never rebuilt after a failure")
    _held = _jsfn(_uiL, "phbHeld")
    ok("try{ p=work(); }catch(e){ p=Promise.reject(e); }" in _held
       and "if(PHB.hold[key]===mine) delete PHB.hold[key]" in _held,
       "a held press is let go however the work ends, and only by the press that took it")
    ok("confirm(" not in _jsfn(_uiL, "phbGetOne"),
       "'download it again?' is asked on the row, not in a dialog",
       "window.confirm() has never been measured on either console's browser")

    # ---- THE CHECK BUTTON SAYS WHEN IT IS BUSY ------------------------------------------------
    # phbCheck returns at once while a sweep runs - rightly - but the button looked as pressable as
    # ever, and a cold console sweep takes tens of seconds. So the press was thrown away in silence.
    # Read from phbUpsPaint itself: the variable this used to borrow was the old filter block's,
    # and extracting phbUpsBuckets took it away - leaving the check reading something else and
    # reporting a failure about a line that was perfectly fine.
    _upsPaint = _jsfn(_uiL, "phbUpsPaint")
    ok("PHB.checking?' disabled'" in _upsPaint,
       "the Check button is disabled while a check is running")

    # ---- THE TILE GRID CAN REBUILD ITSELF ----------------------------------------------------
    # data-of lives on the element and its children do not have to: anything that empties the box
    # without clearing the attribute leaves a grid that can never rebuild, and the panel then works
    # in every respect except that it has no tiles. The drawer has guarded this for a while.
    _fill = _jsfn(_uiL, "phbFill")
    ok("!box.firstChild" in _fill,
       "an emptied tile grid repaints instead of staying blank for ever")

    # ---- NOTHING SAYS "could not reach GitHub" IN ENGLISH ON A TELEVISION ---------------------
    # The four GitHub markers are codes - phbUpsPaint compares error==="rate-limited" - so they
    # cannot be sentences at the source. They reached the reader through errText, which passes
    # anything already written as a sentence straight through. It is the message the owner quoted.
    ok('"could not reach GitHub":"msg_err_github_unreachable"' in _uiL,
       "the GitHub failure the owner quoted has a key, in all fifteen languages")
    ok('"no releases":"msg_err_no_releases"' in _uiL
       and '"not visible":"msg_err_not_visible"' in _uiL
       and '"rate-limited":"phb_ratelimited"' in _uiL,
       "...and so do the other three answers that lane gives")

    # ---- GOLDHEN'S LOADER IS NEVER PROBED, BY EITHER GATE ------------------------------------
    # :9090 stops listening when something connects and closes without POSTing an ELF, and it is
    # the only road a new PS4 build travels. ready_check dropped it; verify_console kept probing
    # it against the same possibly-PS4 address, so the hazard was still live in one of the two.
    _vc = io.open(os.path.join(ROOT, "tools", "verify_console.py"), encoding="utf-8").read()
    _rc = io.open(os.path.join(ROOT, "tools", "ready_check.py"), encoding="utf-8").read()
    # STRINGS ARE NOT CODE EITHER. Both files now name this port in the sentence that says
    # they do not probe it - "9090 is GoldHEN's loader and is never probed" - so stripping
    # comments alone left the digits behind and this read them as a probe. What must not
    # exist is the port inside a collection handed to port_open.
    import re as _re9
    for _src, _nm in ((_vc, "verify_console"), (_rc, "ready_check")):
        _code = "\n".join(l for l in _src.splitlines() if not l.lstrip().startswith("#"))
        _code = _re9.sub('"[^"\\n]*"', '""', _code)
        _code = _re9.sub("'[^'\\n]*'", "''", _code)
        ok("9090" not in _code, "%s never TCP-probes GoldHEN's loader on :9090" % _nm,
           "a bare connect kills it and only the owner can switch it back on")

    # ================= THE PAYLOAD-MANAGER COPY, ONE RULE FOR BOTH LANES ======================
    # With a companion awake, send_ps5() writes /data/pldmgr/payloads/<file minus .elf>/<file> -
    # the owner's own filename - and install_ours() writes the same path for ours. The console's
    # own download lane wrote only into /data/pkg-mutant-shop/payloads, where Payload Manager
    # never looks, so an ELF taken with no PC on never replaced the entry the owner taps.
    #
    # THE TRAP THIS GUARDS. /loadpayload resolves BY BASENAME against Payload Manager's registry,
    # so two names for one payload is two entries in the owner's list. The companion's rule and a
    # stem-based rule disagree for five of the eight PS5 payloads (ftpsrv-ps5 vs ftpsrv,
    # pldmgr_v0.5.2 vs pldmgr, OnionHEN vs onionhen, webkit-autoloader-installer_v0.6.1 vs the
    # bare name, PKG-MUTANT-SHOP vs pkg-mutant-shop). So this does not check that a line was
    # typed: it RUNS the page's own choice of name and compares the resulting path with
    # ps5_payload_dest()'s, for every payload in the catalogue.
    # (An offer has no file yet, so there is no catalogue filename to compare; a placed file is
    # never handed to a payload manager at all. Both are covered where they belong.)
    _pmjs = ("var CAT=" + _json4.dumps([i for i in items if i.get("kind") == "payload"
                                        and not i.get("offer") and i.get("shape") != "file"])
             + ";\n"
             "var out=[];\n"
             "CAT.forEach(function(it){\n"
             "  var isPayload=(it.kind===\"payload\");\n"
             "  var pmname=\"\";\n"
             "  if(isPayload){\n"
             "    var _pf=String(it.file||\"\");\n"
             "    if(_pf && _pf.indexOf(\"/\")<0 && _pf.indexOf(\"\\\\\")<0 && _pf.indexOf(\"..\")<0 &&\n"
             "       _pf.toLowerCase().slice(-4)===\".elf\") pmname=_pf;\n"
             "  }\n"
             "  out.push({id:it.id, platform:it.platform, pm:pmname});\n"
             "});\n"
             "console.log(JSON.stringify(out));\n")
    _fpm = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fpm.write(_pmjs)
    _fpm.close()
    try:
        _pr = _sub4.run(["node", _fpm.name], capture_output=True, text=True, timeout=60)
        _pmrows = _json4.loads(_pr.stdout) if _pr.returncode == 0 else None
    except Exception:
        _pmrows = None
    finally:
        try:
            os.unlink(_fpm.name)
        except Exception:
            pass
    ok(bool(_pmrows), "the page's Payload Manager name runs clean",
       (_pr.stderr or "")[:200] if _pmrows is None else "")
    if _pmrows:
        _bysrc = {(i.get("platform"), i.get("id")): i for i in items
                  if i.get("kind") == "payload"}
        for _r in _pmrows:
            _it = _bysrc.get((_r["platform"], _r["id"])) or {}
            ok(bool(_r["pm"]), "%s/%s tells the console a Payload Manager name"
               % (_r["platform"], _r["id"]), _r["pm"])
            if not _r["pm"]:
                continue
            # The two sides, asked the same question. P.ps5_payload_dest builds the
            # path the companion writes; the page sends only the filename and the console builds
            # the same shape from it, so comparing the filename IS comparing the path.
            _want = P.ps5_payload_dest(_it)
            ok(_want.endswith("/" + _r["pm"]) and ("/" + _r["pm"][:-4] + "/") in _want,
               "...and it is the same name the companion uses, so there is one entry not two",
               "%s vs %s" % (_r["pm"], _want))
    # AND BOTH CONSOLES TAKE IT. A parameter the page sends and the ELF ignores is a silent
    # no-op, which is exactly the shape of the bug being fixed.
    ok('"pm"' in _ps5c and "pm_file" in _ps5c, "the PS5 reads the pm parameter onto the job")
    ok('"pm"' in _ps4c and "pm_file" in _ps4c, "the PS4 reads it too")
    # THE WHOLE DECISION AGAIN. "the call is in the file" stayed green under `if (0 && ...)`,
    # which is the same trap the PS4 line above was caught by. The guard is the part that
    # would be disabled, so the guard is the part that has to be asserted.
    # ALL THREE LANES UNDER ONE NAME. Run is called with name=<the catalogue file> and used it
    # only to find a stem, so /data/pldmgr/payloads holds ftpsrv AND ftpsrv-ps5 for one payload -
    # measured on the owner console, with four spellings of the WebKit installer beside it.
    # (3.99.5: each call site names the slot file from the page's name and loads it through
    # pl_load_guarded - the B4 guard and the A5 record - so the name is taken in one line and used
    # by the load right after it. Both lines are pinned as they stand: a site that took the name and
    # then loaded something else would pass a count of the first line alone.)
    _lines = _ps5c.split(chr(10))
    _named = [i for i, ln in enumerate(_lines)
              if ln.strip() == 'snprintf(pmn, sizeof(pmn), "%s", wpm[0] ? wpm : "");']
    _used = [i for i in _named
             if any("pl_load_guarded(" in ln and ", pmn, full, sizeof(full), &staged, &why);" in ln
                    for ln in _lines[i + 1:i + 4])]
    ok(len(_named) == 3 and _used == _named,
       "Run stages under the name the page asked with, at all three of its call sites",
       "/loadpayload resolves by basename, so a second name is a second entry: %r"
       % [(i, i in _used) for i in _named])
    # THE WHOLE DECISION, guard included, AFTER the delivery: the stage of a .elf, checked against
    # the sha just named, only once the file is in place (never from the .part).
    _stage_stmt = ("            if (path_ext_is(pmn, \".elf\") &&" + chr(10) +
                   "                pb_stage_keep_ran(to, pmn, fsha[0] ? fsha : NULL, staged, "
                   "sizeof(staged)) == 0) {")
    _dl5 = _ps5c.find('ilog("fetch: delivered %s", to);')
    _st5 = _ps5c.find(_stage_stmt)
    ok(_dl5 >= 0 and _st5 > _dl5 and _st5 - _dl5 < 3000 and _ps5c.count(_stage_stmt) == 1,
       "...and the PS5 stages it after the file is in place, not from the .part",
       "a half-written image in that folder is an ELF Payload Manager would run")
    # THE WHOLE DECISION, guard included. "the call is in the file" survived `if (0 && ...)`
    # when this was perturbed - a disabled call keeps its text, which is a trap this project has
    # already been caught by once. Running the ELF is the only stronger test, and the hardware
    # check for it is that the file appears in /data/payloads after an update.
    _pub4 = ("    if (pmf[0]) {" + chr(10) +
             "        char pstem[128];" + chr(10) +
             "        p4_stem(pmf, pstem, sizeof(pstem));" + chr(10) +
             "        if (p4_publish_keep_ran(final, pmf, fsha[0] ? fsha : NULL, pstem, 0) != 0)")
    _dl4 = _ps4c.find('ilog("fetch: delivered %s", final);')
    _pb4 = _ps4c.find(_pub4)
    ok(_dl4 >= 0 and _pb4 > _dl4 and _pb4 - _dl4 < 1500 and _ps4c.count(_pub4) == 1,
       "...and the PS4 publishes it into GoldHEN's folder the same way",
       "guarded on the page having named one, and on nothing else")
    ok("pb_sidecar_if_absent" in _ps5c,
       "...and writes the metadata file when there is none, so the folder is listed",
       "never over one that exists - it is Payload Manager's own")
    # ONE COPY ROUTINE, so the Run lane and the download lane cannot drift apart.
    # rindex, not index: the FORWARD DECLARATION of this function comes first in the file and
    # slicing from it spans every byte in between, write loops included.
    _sfp = _ps5c[_ps5c.rindex("static int pb_stage_for_pldmgr(const char *name, char *out,"):]
    _sfp = _sfp[:_sfp.index("#define PM_LIST_MAX")]
    ok("return pb_stage_keep_ran(src, pmn, NULL, out, outsz);" in _sfp
       and "open(part" not in _sfp,
       "the Run lane and the download lane share one copy routine",
       "pb_stage_for_pldmgr delegates and carries no write loop of its own")

    # ================= THE DUPLICATE: COUNTED, REPORTED, AND CLEARABLE =========================
    # MEASURED on the owner's PS5: PPSA99008 as a .ffpfsc in /data/homebrew and as a folder app in
    # /mnt/ext1/homebrew, with the backup service logging "Duplicate PPSA99008 ignored" and this
    # app showing an ordinary card. attach_backups walked every root for every title and threw the
    # second hit away at the line that said "first root wins".
    ok("rows[i].copies++" in _ps5c and 'if (rows[i].has_backup) {' in _ps5c,
       "attach_backups counts the copies instead of stopping at the first",
       "it is already standing on the second one when it finds it")
    ok('\\"copies\\":%d' in _ps5c and '\\"other_path\\"' in _ps5c,
       "...and the library row says so when there is more than one")
    # The whole ternary, for the same reason as above: the fragment alone stayed green under
    # perturbation. The real check is on hardware - the duplicated title's card must report its
    # actual size rather than 64 KB.
    # 3.99.4 caches the walk per folder (tree_bytes_cached, keyed by the folder's mtime and inode);
    # what is measured is still the tree.
    ok("rows[i].backup_size = rows[i].backup_dir ? tree_bytes(rows[i].backup, 0)" in _ps5c
       or "rows[i].backup_size = rows[i].backup_dir ? tree_bytes_cached(rows[i].backup)" in _ps5c,
       "a folder app reports what is inside it, not the directory's own st_size",
       "all seven on the console reported 65536 bytes - ProsperoEden is 109.5 MB over 67 files")
    ok('snprintf(bfmt, sizeof(bfmt), "folder")' in _ps5c,
       "...and says it is a folder rather than calling itself an ffpfsc container")
    # THE CLEAR IS ITS OWN VERB, and it must not be the delete. Since 3.98.0 delete-backup removes
    # EVERY copy on purpose; on the measured case that is the owner's installed 109.5 MB emulator
    # first and the 26 MB container second, leaving them with nothing.
    ok("/api/game/dedupe" in _ps5c, "there is a verb that clears a duplicate")
    _exact = _ps5c[_ps5c.index('"/api/engine/fetch", "/api/tile/install"'):]
    _exact = _exact[:_exact.index("NULL")]
    ok('"/api/game/dedupe"' in _exact,
       "...and it is Sec-Fetch-gated like every other route that removes files",
       "a route left out of that table is reachable from any page on the network")
    _dd = _ps5c[_ps5c.index('if (!strcmp(path, "/api/game/dedupe"))'):]
    _dd = _dd[:_dd.index('if (!strcmp(path, "/api/game/delete-backup"))')]
    # The invariant as a property: the count is taken again INSIDE the removal loop, and the loop
    # stops at one rather than at zero. A count taken once at the top would pass a text check and
    # still remove the last copy if the first removal raced something else.
    _loop = _dd[_dd.index("for (int round = 0"):]
    ok("find_backups_for_tid(tid, now, 12)" in _loop and "if (nn < 2) break;" in _loop,
       "it re-counts before every removal and stops at one, never at zero")
    ok("remove_tree" in _dd and "unlink(" in _dd,
       "...and removes a folder app with the bounded delete that refuses to leave a watch folder")
    ok("that is not one of the copies this" in _dd,
       "a `keep` the caller invented is refused",
       "only one of the paths our own scan just produced")
    ok("running_game(" in _dd,
       "...and a running game is refused, as the delete already does")
    # The enumerator must not return early, which is the whole difference from find_backup_for_tid.
    _fb = _ps5c[_ps5c.index("static int find_backups_for_tid("):]
    _fb = _fb[:_fb.index("\nstatic int under_homebrew_root(")]
    ok("return 1;" not in _fb and "n++;" in _fb,
       "find_backups_for_tid enumerates rather than answering with the first hit")
    ok("S_ISLNK(cst.st_mode)) continue;" in _fb,
       "...with the same symlink rule as the lane it was split from",
       "a link inside a watch folder must be unlinked as a link, never followed")

    # ================= THE GAME PANEL ASKS FOR THE COVER, NOT THE ORIGINAL =====================
    # MEASURED over the owner's library on the console: the originals are 339,911 bytes on average
    # against 32,442 for the card-sized cover, 25.15 MB against 2.40 MB across the 74 titles that
    # have art, and about a megabyte of decoded RGBA each - to fill a box .art draws at 160x160.
    _od = _jsfn(_uiL, "openDrawer")
    ok("new Image()" not in _od,
       "the panel does not preload the full-size original behind the cover it already has",
       "a 320px source in a 160px box is already 2x")
    ok('im.setAttribute("data-full",full)' in _od,
       "...but it still records it, because artFail steps up to it when a cover genuinely 404s")
    ok("_bannerSame" in _od and "db.getAttribute(\"data-tid\")" in _od,
       "a repaint for the same title rebuilds nothing",
       "openDrawer(g,true) is called by the console picker, the mods tab, a language change "
       "and a library refresh")
    # THE BELT FROM 3.98.3 WAS REACHING THE PANEL. img.art is also the banner's foreground image,
    # so an unscoped sweep rewrote it six seconds after it opened and left .artbg - a class that
    # selector cannot match - on a different file from .art.
    ok("'#grid img.art[src*=\"/icon/\"]'" in _uiL,
       "the /icon -> /thumb belt is scoped to the grid it was written for")
    # AND NOTHING ASKS FOR ART THIS LANE CANNOT HAVE. 50 of 124 rows on the owner's console claim
    # has_icon with their picture at a PC address; on the console-alone lane that is three requests
    # per card that 404 and initials anyway.
    _hasart = _jsfn(_uiL, "hasArt")
    ok("g.console_icon===false" in _hasart and "state.onConsole" in _hasart,
       "a row the console has no icon for is not asked for three times",
       "about 150 pointless 404s a library browse, each one on the single accept loop")
    ok('\\"console_icon\\":%s' in _ps5c and "icon_exists(tid) ? " in _ps5c,
       "...and the console is the side that says so, from its own files")

    # ================= A PROJECT THAT PUBLISHES SOMEWHERE OTHER THAN GITHUB ====================
    # FPKGi's builds come from pkg-zone, per console. The cache key is the one string all three
    # sides use, and a disagreement about its spelling would mean the page asked about something
    # the console never checked - silently, because the console answers 200 {} to anything it does
    # not recognise.
    _skjs = (_jsfn(_uiL, "phbSourceKey") + "\n"
             "var IT=" + _json4.dumps([
                 {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337",
                  "source_match": "/download/ps5/PKGI13337/"},
                 {"platform": "PS4", "source_index": "https://pkg-zone.com/details/PKGI13337",
                  "source_match": "/download/ps4/PKGI13337/"},
                 {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337"},
                 {"platform": "PS5", "source_match": "/download/ps5/PKGI13337/"},
                 {"platform": "PS5", "source_index": "ftp://pkg-zone.com/x",
                  "source_match": "/download/ps5/PKGI13337/"},
                 {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337",
                  "source_match": "/download/../etc/"},
             ]) + ";\n"
             "console.log(JSON.stringify(IT.map(phbSourceKey)));\n")
    _fsk = _tmp4.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8")
    _fsk.write(_skjs)
    _fsk.close()
    try:
        _sr = _sub4.run(["node", _fsk.name], capture_output=True, text=True, timeout=60)
        _skeys = _json4.loads(_sr.stdout) if _sr.returncode == 0 else None
    except Exception:
        _skeys = None
    finally:
        try:
            os.unlink(_fsk.name)
        except Exception:
            pass
    ok(bool(_skeys), "phbSourceKey runs clean", (_sr.stderr or "")[:200] if not _skeys else "")
    if _skeys:
        _pykeys = [P.source_key(i) for i in [
            {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337",
             "source_match": "/download/ps5/PKGI13337/"},
            {"platform": "PS4", "source_index": "https://pkg-zone.com/details/PKGI13337",
             "source_match": "/download/ps4/PKGI13337/"},
            {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337"},
            {"platform": "PS5", "source_match": "/download/ps5/PKGI13337/"},
            {"platform": "PS5", "source_index": "ftp://pkg-zone.com/x",
             "source_match": "/download/ps5/PKGI13337/"},
            {"platform": "PS5", "source_index": "https://pkg-zone.com/details/PKGI13337",
             "source_match": "/download/../etc/"},
        ]]
        ok(_skeys == _pykeys,
           "the page and the companion spell the source key identically",
           "page %r / pc %r" % (_skeys, _pykeys))
        ok(_skeys[0] and _skeys[1] and _skeys[0] != _skeys[1],
           "...and the two consoles' builds are two different questions",
           "pkg-zone publishes them behind separate links")
        ok(_skeys[2] == "" and _skeys[3] == "",
           "half a source is no source", "the lane would skip GitHub and have nothing to address")
        ok(_skeys[4] == "" and _skeys[5] == "",
           "...and neither a non-http page nor a traversing pattern is one either")
    # THE CONSOLE SPLITS THE SAME STRING. A separator or prefix that drifted here would make every
    # direct check read as a GitHub project named "direct:https:".
    ok('strncmp(key, "direct:", 7)' in _ps5c and "strchr(key + 7, '|')" in _ps5c,
       "the console splits that key on the same prefix and separator")
    ok("direct_key_split(repo, didx" in _ps5c,
       "...and the upstream worker branches on it, so the page needs no second protocol",
       "same queue, same cache, same six hours, same pending reply")
    ok('if(direct) return {ok:false,error:t("phb_src_unread")};' in _uiL,
       "a direct source never falls through to the GitHub fallback",
       "api.github.com/repos/direct:https://... is not a question, and that host sends no CORS "
       "header a browser could use anyway")
    # ONE ENTRY, TWO CONSOLES, TWO LINKS. The worked example used to be FPKGi, which is no longer
    # in the catalogue (the owner had it removed in 3.99.1 - it is a store front for game lists we
    # do not ship, and its own links were usually down). Itemzflow is the same shape and is still
    # here: one curated entry keyed by a title id both consoles share, published on pkg-zone behind
    # a separate link per console, on separate version numbers.
    _fp = [i for i in items if i.get("id") == "ITEM00001"]
    ok(len(_fp) == 2, "a one-entry-two-consoles item is catalogued for both",
       "%d row(s)" % len(_fp))
    for _i in _fp:
        ok((_i.get("source_match") or "").lower() == "/download/%s/item00001/"
           % str(_i.get("platform")).lower(),
           "...and each row carries its own console's download link", _i.get("source_match"))
        ok(bool(_i.get("version")),
           "...and the version it holds", "%s %r" % (_i.get("platform"), _i.get("version")))
    # ...AND NOTHING THE OWNER ASKED TO BE REMOVED COMES BACK. The files are still in their folder
    # - removing an entry must not delete anything - so the scan would catalogue them again under
    # their title id if the ignore list did not exist.
    ok(not [i for i in items if str(i.get("title_id") or "").upper() == "PKGI13337"
            or "fpkgi" in str(i.get("title") or "").lower()],
       "an ignored title is in no catalogue row, however the folder is filled",
       ", ".join(sorted(str(i.get("id")) for i in items
                        if str(i.get("title_id") or "").upper() == "PKGI13337")))
    # AND THE RULE IS NARROW. "Prefer the filename" was this fix's first cut and it read
    # "PS4-Xplorer 2.0 (LAPY20009) - 2.08.pkg" as version 2.0, because the first number in that
    # name is part of the PRODUCT name. The filename wins only when it is strictly NEWER, which
    # is the one case where param.sfo is proven stale.
    ok(P._pkg_version("PS4-Xplorer 2.0 (LAPY20009) - 2.08.pkg",
                                   {"app_ver": "02.08"}) == ("02.08", ""),
       "a filename number LOWER than param.sfo's is an incidental match, not a version")
    ok(P._pkg_version("SomeApp_v1.10.0-release.pkg",
                                   {"app_ver": "01.00"}) == ("1.10.0", "name"),
       "...and a filename number higher than it proves param.sfo stale")
    ok(P._pkg_version("DolphinPS4-v04.04.pkg",
                                   {"app_ver": "04.04"}) == ("04.04", ""),
       "...and two that agree change nothing")
    ok(P._pkg_version("InternetBrowser-PS5M.pkg", {}) == ("", ""),
       "...and a package that states no version anywhere still states none")

    # ================= THE TLS LANE SAYS THE SAME THING ON BOTH CONSOLES ======================
    # MEASURED at 3.98.3, both consoles, same question: the PS5 answered GoldHEN/GoldHEN's release
    # in twelve seconds and the PS4 answered send=0x8095f006 - the unknown-CA code in the libSsl
    # verification family, which means the handshake happened and the chain was refused. The lane
    # has always INTENDED not to verify (its SSL callback's whole body is `return 0`, with the
    # release's own sha256 as the compensating control), and one way of saying so was not enough.
    _gl = io.open(os.path.join(ROOT, "ps4-app", "onconsole", "github_lane.h"),
                  encoding="utf-8").read()
    for _src, _nm in ((_ps5c, "PS5"), (_gl, "PS4")):
        ok(_src.count("tls_relax(httpctx, tmpl") == 2,
           "%s: both HTTPS primitives relax verification the same way" % _nm,
           "the check and the download, so one cannot work while the other fails")
        # INSIDE tls_relax, not merely somewhere in the file. The PS5 also carries
        # sceHttpsDisableOption(tmpl, 0x3F) in the eight-mode diagnostics probe behind
        # allow-diagnostics, so "it is in the file" was satisfied by a function nothing in the
        # product calls - the shipping lane could have lost the call entirely and this stayed
        # green. Perturbation found it.
        _tr = _src[_src.index("static void tls_relax("):]
        _tr = _tr[:_tr.index("\n}\n") + 2]
        ok("sceHttpsDisableOption(tmpl, 0x3F)" in _tr,
           "%s: ...the whole verification family, not just the first flag" % _nm,
           "server-verify 0x01 alone leaves four checks that fail identically")
        ok("sceHttpsLoadCert(httpctx, 0, NULL, NULL, NULL)" in _tr,
           "%s: ...and the console's own certificate store is loaded" % _nm)
        ok("pms_ssl_accept_cb" in _tr,
           "%s: ...and the callback that was already there stays" % _nm)
        ok(_src.count("pthread_mutex_lock(&g_tls_lock)") == 2
           and _src.count("pthread_mutex_unlock(&g_tls_lock)") == 2,
           "%s: one TLS stack in the process at a time" % _nm,
           "a second sceNet/sceSsl/sceHttp triple fails on every host - measured, net=3000 "
           "ssl=4 http=260")
        ok(_src.count("0x8095F000u") == 2,
           "%s: both failure paths name a refused certificate rather than printing a code" % _nm,
           "the download macro had neither sentence, so the one that says what to do existed "
           "only on the check side")
        ok(_src.count("could not look up the address") == 2,
           "%s: ...and both name the resolver failure that has a cure" % _nm)

    # ---- AND THE CONSOLE SAYS WHETHER IT CAN FETCH ANYTHING AT ALL ---------------------------
    # MEASURED on the owner's PS4 at 3.98.4, after the hardening above and with the net and SSL
    # sysmodules loaded and sceNetInit() returning 0: every https attempt answers 0x8095f006,
    # sceHttpsLoadCert included - a call that makes no connection whatsoever - and
    # sceHttpsDisableOption answers 0x8043506b, libHttp's own "not initialised". That console
    # cannot do TLS, and the useful thing is to SAY so: before this, pressing Update there read
    # "Working..." for the length of a handshake and then showed a transport code, once per
    # payload, every time.
    for _src, _nm in ((_ps5c, "PS5"), (_gl, "PS4")):
        ok("static volatile int g_tls_state;" in _src,
           "%s: the process remembers whether its TLS works" % _nm)
        # THE VERDICT COMES FROM A STATUS CODE, NOT FROM SUCCESS. A 404 or a rate limit proves the
        # transport worked; treating those as failure would send a PS5 owner looking for a PC.
        ok(_src.count("tls_verdict(1)") == 3 and _src.count("tls_verdict(0)") == 2,
           "%s: ...set the moment the far end answers, and only cleared when nothing did" % _nm,
           "three places can prove it works, two can prove it did not")
    # (Its literal may continue with the next field: 3.99.5 builds the reply in a heap buffer.)
    ok('\\"tls\\":\\"%s\\"' in _ps5c and '\\"tls\\":\\"%s\\"' in _ps4c,
       "both consoles report it in /api/payloads")
    for _src, _nm in ((_ps5c, "PS5"), (_ps4c, "PS4")):
        ok('g_tls_state > 0 ? "ok" : (g_tls_state < 0 ? "failed" : "unknown")' in _src,
           "%s: ...as three states, because two would be a lie" % _nm,
           "a freshly loaded payload has tried nothing, and that is not a failure")
    _canf = _jsfn(_uiL, "phbConsoleCanFetch")
    ok('PHB.tls==="failed"' in _canf and "PHB.onConsole" in _canf,
       "the page only believes it on the lane it is about, and only when the console has tried")
    ok("phbConsoleCanFetch()" in _jsfn(_uiL, "phbConsoleGet"),
       "...and a download refuses before the press rather than after the handshake")
    ok('PHB.tls=(typeof r.tls==="string")?r.tls:""' in _uiL,
       "...read from the reply, with an older console's silence meaning 'do not know'")
    # Since 3.99.4 English is in the page and every other language is web/lang/<code>.js.
    _ldir = os.path.join(ROOT, "web", "lang")
    _lf = [f for f in os.listdir(_ldir) if f.endswith(".js")] if os.path.isdir(_ldir) else []
    _have = sum(1 for f in _lf if "phb_no_tls:" in io.open(os.path.join(_ldir, f), encoding="utf-8").read())
    ok("phb_no_tls" in _uiL and _uiL.count("phb_no_tls:") == 1 and _have == len(_lf) and _lf,
       "...and the sentence exists in every language",
       "page %d, %d of %d language files" % (_uiL.count("phb_no_tls:"), _have, len(_lf)))

    ok(_cfg_stamp(REAL_CFG) == _REAL_BEFORE,
       "the owner's companion/config.json was not touched (same bytes, same mtime)")
    ok(not os.path.exists(os.environ["PMS_CONFIG"]),
       "...and nothing was saved at all: no cfg here was read from a file", os.environ["PMS_CONFIG"])
    shutil.rmtree(_CFG_DIR, ignore_errors=True)
    if fails:
        print("test_payloads: FAIL")
        for f in fails:
            print("   %s" % f)
        return 1
    print("test_payloads: OK (%d checks, %d catalogue entries)" % (n, len(items)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
