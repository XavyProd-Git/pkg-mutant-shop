#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Every perturbation below is applied to a COPY of the code (server.c, payload_bundle.h or tools/sync_payload_bins.py, in
# memory or in a temporary folder) by --perturb, and the check it names has to go red; nothing in the tree is changed.
# Watched red, 4.0.2:
# PERTURBED: (boot) payload_bootstrap keeps every row (here[i] = 1) -> "13.60 boot (E1): ...exactly 4.0.1's" and "14.42 boot: autostart starts the 14.xx builds only..." (pb_keep_row's own refusal still writes nothing)
# PERTURBED: (boot) pb_keep_row writes a row for another firmware when asked (its own refusal dropped) -> "14.42: the keep rule itself writes no row for another firmware..."
# PERTURBED: (boot) the launch loop asks no firmware (`|| !here[i]` dropped) -> "14.42 boot: autostart starts the 14.xx builds only..." and "13.60 boot: ...exactly 4.0.1's" (E1)
# PERTURBED: (boot) pb_keep_row keeps a build for another firmware (its file rule dropped) -> "14.42 boot: a 13.60 build our folder holds..."
# PERTURBED: (boot) pb_keep_row adopts a slot holding a build for another firmware (its slot rule dropped) -> "14.42 boot: a slot holding a newer build for 13.60 is never adopted"
# PERTURBED: (boot) pb_row_fits says every row fits -> "14.42 boot: ...never written (ps4mount)" and "13.60 boot: ...exactly 4.0.1's"
# PERTURBED: (Run) the load route starts a row for another firmware (its pb_row_fits skip dropped) -> "14.42 Run: a payload with a row for 13.60 alone is refused..."
# PERTURBED: (Run) the load route does not put this row's bytes over a build for another firmware (its re-keep dropped) -> "14.42 Run: a 13.60 kstuff left in our folder..."
# PERTURBED: (Run) pl_load_guarded starts a slot holding a build for another firmware (its slot test dropped) -> "14.42 Run: a slot holding a newer build for 13.60..."
# PERTURBED: (Run) pl_load_guarded reads the choke point's PB_ERR_OTHER_FW as "could not stage" -> "13.60 Run: a 14.xx build delivered into our folder is refused"
# PERTURBED: (Run) the downloaded copy for another firmware is not passed over -> "14.42 Run: a taken copy for 13.60 is passed over..."
# PERTURBED: (Run) pl_load_slot starts a slot copy for another firmware -> "14.42 Run: a copy only Payload Manager has, made for another firmware, is refused"
# PERTURBED: (place) the place route reads the choke point's PB_ERR_OTHER_FW as "could not stage" -> "13.60 place: a build for 14.xx only is refused whole..."
# PERTURBED: (apply) the apply route's refusal dropped -> "14.42 apply: a 13.60 build is refused before anything is recorded"
# PERTURBED: (stage) the choke point's refusal dropped -> "14.42 stage: every slot writer is refused a build for another firmware..."
# PERTURBED: (rule) pl_fw_refuses refuses every lower end on 13.60 and below too -> "pl_fw_refuses: ...a lower end its makers name is not held to it on 13.60 and below"
# PERTURBED: (rule) pl_band_fits takes an unknown firmware into a band -> "pl_band_fits: ..."
# PERTURBED: (panel) /api/payloads without `fw` -> "/api/payloads says this console's firmware, caps.fw, and the rows it carries for it"
# PERTURBED: (panel) `bundled` counts every row -> "/api/payloads says this console's firmware, caps.fw, and the rows it carries for it"
# PERTURBED: (tables) bundle_version_of reads the first row of a name, whatever its firmware -> "14.42 boot: each payload gets the build for 14.xx..."
# PERTURBED: (packed) a row packed for size (2) read as one published nowhere (only_copy = e->packed) -> "14.42 boot: a build packed for size is unpacked..."
# PERTURBED: (sync) check_bands lets two rows of one name meet -> "sync: two rows of one name for one firmware are refused"
# PERTURBED: (sync) check_bands lets a row reach past 13.60 for a build made for 13.60 -> "sync: a row that reaches 14.xx for a build made for 13.60 is refused"
# PERTURBED: (sync) check_bands lets a PS5 row name no firmware -> "sync: a PS5 row that names no firmware is refused"
# PERTURBED: (sync) main() copies a folder file over a pinned build -> "sync: a newer file in the folder replaces no pinned build"
# PERTURBED: (sync) sync_pinned never compares -> "sync: --check fails when a carried build is not its pin, and a plain run puts it back from the folder"
# PERTURBED: (sync) known_fw_rows writes nothing -> "sync: PAYLOAD_KNOWN_FW gives every known build its range"
# PERTURBED: (bundle) the 13.60 kstuff row made for 1.00-13.50 -> "sync: on 13.60 and below the PS5 reads the table 4.0.4 carries"
# 4.0.2 - each on a copy by --perturb, every one red:
# PERTURBED: (Run) pl_load_refused forgets other-firmware -> "14.42 Run: a copy it took of a payload this build does not carry, made for 6.00-13.60, is refused..." (it read slot-other-project)
# PERTURBED: (Run) the load route refuses by its rows before the user's copy is looked at (the early return back) -> "14.42 Run: a payload whose only row is for 13.60 starts the copy Payload Manager holds of it..."
# PERTURBED: (Run) pl_known_range gives a bundle row's own bytes no range -> "14.42 Run: ...but a slot holding that 13.60 row's own bytes ... is refused" and "14.42 stage: ...and those bytes never reach a slot either"
# PERTURBED: (Run) the final refusal dropped (it says "does not have that one") -> "14.42 Run: with no copy at all, the answer says what its row is made for..." and "14.42 Run: a payload with a row for 13.60 alone is refused..."
# PERTURBED: (Run) two rows missed read as one (none flag 0) -> "14.50 Run: a payload with two rows, neither for this firmware, says there is no build for it yet"
# PERTURBED: (panel) have[] lists every row -> "14.42: have[] lists each payload's file once, of the rows for this firmware..."
# PERTURBED: (panel) the live loop asks every row -> "14.42: live_asked names each payload once..."
# PERTURBED: (panel) the live loop asks only the rows for this firmware -> "14.42: live_asked names each payload once, PS4Mount among them..."
# PERTURBED: (running) pl_running_evidence asks only the rows for this firmware -> "running: PS4Mount's port is evidence on 14.42..."
# PERTURBED: (running) pl_running_evidence asks a payload's port once per row -> "running: ...on 13.60 a payload's port is asked as often as with 4.0.1's table"
# PERTURBED: (naming) pb_version_of_ex step 4 reads every row -> "pb_version_of: bytes only a 14.xx row carries ... are named by no row on 13.60"
# PERTURBED: (fetch) dl_worker reads PB_ERR_OTHER_FW as a stage that failed -> "14.42 fetch: a known build for 6.00-13.60 the console downloads itself stays in its own folder..."
# PERTURBED: (head) payload_bundle.h included below the PL_FW_AWARE block -> "the shipped build turns its firmware code on..."
# PERTURBED: (head) payload_versions.h included below the PL_FW_AWARE block -> "the shipped build turns its firmware code on..."
# 4.0.3 - on a copy by --perturb, red:
# PERTURBED: (bundle+sync) the Leonida Menu carried in the PS5 build again (its 4.0.2 row and incbin back, exe_only() answering False) -> "sync: no PS5 row names a Leonida Menu build on any firmware" and "sync: on 13.60 and below the PS5 reads the table 4.0.4 carries"
# 4.0.4 (D3, the builds carried for 13.60 and below re-pinned) - by hand, in place, the file restored byte for byte after:
# PERTURBED: known-versions.json gives Kstuff-NG v1.05's kstuff.elf (9eaf97eb..., carried since 4.0.4) the range 1.00-14.42 -> "sync: PAYLOAD_KNOWN_FW gives every known build its range (each Kstuff-NG build its own) and none to a build nobody said one of"
# (T404 replaces T401 on purpose; run with 4.0.3's T401 over the re-pinned table, "sync: on 13.60 and below the PS5 reads the table 4.0.4 carries" goes red - watched.)
"""Gate: each console decides by its own firmware (4.0.2) - the second side of every lane that puts a payload on it.

WHY THIS EXISTS. Kstuff-NG v1.06 publishes kstuff.elf for 13.60 and below and kstuff-14xx.elf for 14.00-14.42, and neither
checks where it runs; every build 4.0.1 carried stops before main() on 14.42. The PS5 ELF now carries a row for 14.xx
beside each row 4.0.1 carried (pb_entry_t fw_lo/fw_hi, payload_bundle.h), knows the range of every known build
(PAYLOAD_KNOWN_FW, payload_versions.h) and refuses by itself what is made for another firmware - an older PC, a phone or
a hand-made request included. And a console on 13.60 and below must do exactly what 4.0.1 did.

WHAT IT RUNS.
  sync     tools/sync_payload_bins.py: the bands (two rows of one name apart, every PS5 row named, a row past 13.60 only
           for a build made for it), the pins (a folder file replaces no carried build; --check holds each to its pin;
           a plain run puts one back), PAYLOAD_KNOWN_FW, and the 13.60 view of the PS5 table = 4.0.1's, row for row.
  rule     pl_band_fits, pl_fw_refuses (on 13.60 and below only a build made for nothing but 14.xx is refused),
           pb_row_range - lifted out of server.c.
  boot     payload_bootstrap and pb_keep_row on tools/test_pldmgr_c.py's payload-facts program: the SAME three boots run
           on 4.0.1's own server.c (git 7e492c3) with 4.0.1's bundle, and on this server.c with the 4.0.2 bundle (a row
           for 13.60 and below and one for 14.xx under each name) on firmware 13.60 - the files, their bytes and notes,
           the slots, what was started and the boot log must be the same, character for character. Then on 14.42: the
           14.xx builds under the same names, a 13.60-only row never written or started, a 13.60 build in our folder
           replaced, a slot holding one never adopted.
  run      the load route (lifted whole), place, apply, the slot choke point and the slot-only Run: a row or a known
           build for another firmware is refused with 409 other-firmware, the console's firmware and the range; with
           two rows of one name the one that fits starts; a payload with no row for this firmware starts the copy the
           user has (Payload Manager's, a downloaded one) and is refused only when there is none; a 13.60 row's own
           bytes are never started or staged on 14.xx; /api/payloads says fw and caps.fw, lists each payload once,
           and E4 runs a marked Run on 4.0.1's own server.c too - on 13.60 the answer is the same, byte for byte.
  fetch    dl_worker on 14.42: a known build for another firmware stays in our folder, its stage step skipped.
  head     server.c's own head through the preprocessor: the shipped build defines PL_FW_AWARE.

    python tools/test_fw_console_c.py              # everything (WSL's gcc; a few minutes)
    python tools/test_fw_console_c.py --perturb    # and each PERTURBED line above, on a copy - each must go red
"""
import hashlib
import importlib.util
import zlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SERVER_C = os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
BUNDLE_H = os.path.join(ROOT, "ps5-app", "onconsole", "payload_bundle.h")
SPB_PY = os.path.join(HERE, "sync_payload_bins.py")
SHARED = os.path.join(ROOT, "shared")
OLD_COMMIT = "7e492c3"                  # "The built artifacts of 4.0.1": the server.c every 13.60 boot is held to
if HERE not in sys.path:
    sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "companion"))
import test_pldmgr_c as T                                       # noqa: E402 - the lifter, its stubs and its program
from ps4_sync_cheat_core import defn                            # noqa: E402

FAILS = []
CHECKS = [0]


def ok(cond, what, detail=""):
    CHECKS[0] += 1
    if not cond:
        FAILS.append(what)
        print("FAIL: %s%s" % (what, ("\n      " + str(detail)[:600]) if detail else ""))


# --------------------------------------------------------------------------------------------- #
# sync: the generated tables                                                                     #
# --------------------------------------------------------------------------------------------- #
T404 = {"shadowmountplus.elf": ("1.17beta13b", "ae28a25402ffa3d11edf0de835aab052d2514ac7b1a4b0a50c38ddb853b5986e"),
        "ftpsrv.elf": ("1.16.2-ng", "284783dbf014235c44904ed83a2900398576191ce49dc2ccdc258d802a35a673"),
        "nanodns.elf": ("0.4a", "9accb9763d126fd012eb75d870791d6ed104036424d63cefd7bbc37713b1f464"),
        "kstuff.elf": ("v1.05", "9eaf97eb17fe570ae8d30d553ff4b980252304ee06826070a5c565245e20bdcf"),
        "onionhen.elf": ("v1.0.0-beta10", "5da49a32c9b555e075834224e10ef788bf6b8fb0978ddb7dac501795b2b0f44b"),
        "pldmgr.elf": ("v0.6.7", "08a7d721f2f266f292cbb13d64d6b1e21f671b75e8d7c87b2cb098e9ccb844fb"),
        "webkit-autoloader-installer.elf": ("v0.9.1",
                                            "ef36d77f5bc83fca3a580326c6cef74820b96321578d7d344ec246f858271904"),
        "ps4mount.elf": ("v0.8.0", "2f7d548cdb5c2beba631299fa9f1e5c18cca65c648443f9f36ffab9940a6a5ac")}
# REWRITTEN 4.0.3, ON PURPOSE: 4.0.1's table LESS THE LEONIDA MENU ("leonidaloader.elf", v0.6, c4024da2...). Its v0.7.1 does not
# fit the PS5 build, so the exe alone carries the menu (curated.json `bundled_in`) and the PS5 table names no Leonida build on
# any firmware.
# REWRITTEN 4.0.4, ON PURPOSE (CONTRACT D3): the rows for 13.60 and below carry the newest
# build each project published for those firmwares - ShadowMountPlus 1.17beta13b, ftpsrv 1.16.2-ng and nanoDNS 0.4a (the
# builds of the 14.xx rows), Kstuff-NG v1.05 (the newest its makers tested on 13.60 and below), OnionHEN v1.0.0-beta10,
# Payload Manager v0.6.7 and the WebKit autoloader installer v0.9.1 - in place of 4.0.1's builds; PS4Mount
# v0.8.0 is still the newest. Still one row per payload on 13.60 and below, in 4.0.1's order, under 4.0.1's names.


def load_spb(text, name):
    """tools/sync_payload_bins.py from `text`, as a module of its own."""
    spec = importlib.util.spec_from_loader(name, loader=None, origin=SPB_PY)
    m = importlib.util.module_from_spec(spec)
    m.__file__ = SPB_PY
    exec(compile(text, SPB_PY, "exec"), m.__dict__)
    return m


def vrows(hdr):
    out = []
    a = hdr.find("PAYLOAD_VERSIONS[] = {")
    for ln in hdr[a:hdr.find("\n};", a)].split("\n")[1:]:
        m = re.match(r'\s*\{ "([^"]+)", "([^"]*)", "([0-9a-f]{64})", (\d+), (\d+) \},$', ln)
        if m:
            out.append((m.group(1), m.group(2), m.group(3), int(m.group(4)), int(m.group(5))))
    return out


def sync_checks(spb_text, bundle_text=None):
    """The generated tables and the sync tool's own rules, on copies only."""
    work = tempfile.mkdtemp(prefix="pms-fwc-sync-")
    try:
        S = load_spb(spb_text, "_fwc_spb")
        if bundle_text is not None:
            # an edited bundle header, with the repository's copies beside it (they are read relative to it)
            b = os.path.join(work, "onconsole")
            shutil.copytree(os.path.join(os.path.dirname(BUNDLE_H), "payloads"), os.path.join(b, "payloads"))
            io.open(os.path.join(b, "payload_bundle.h"), "w", encoding="utf-8", newline="\n").write(bundle_text)
            S.BUNDLE = dict(S.BUNDLE, PS5=os.path.join(b, "payload_bundle.h"))
        # ON 13.60 AND BELOW THE PS5 READS 4.0.1's TABLE
        try:
            hdr = S.versions_header("PS5") or ""
            err = ""
        except ValueError as e:
            hdr, err = "", str(e)
        rows = vrows(hdr)
        bad = []
        for fw in (1360, 1000, 500, 100):
            on = [(f, (v, h)) for f, v, h, lo, hi in rows if (not lo or lo <= fw) and (not hi or fw <= hi)]
            if dict(on) != T404 or len(on) != len(T404):
                bad.append((fw, on))
        ok(hdr and not bad, "sync: on 13.60 and below the PS5 reads the table 4.0.4 carries - every build, its release and "
                            "its name, row for row - at 13.60, 10.00, 5.00 and 1.00",
           err or bad[:1])
        ok(hdr and not [r for r in rows if r[0] == "leonidaloader.elf"],
           "sync: no PS5 row names a Leonida Menu build on any firmware - the exe alone carries it (4.0.3)",
           [r for r in rows if "leonida" in r[0]])
        on14 = sorted((f, v, h[:8]) for f, v, h, lo, hi in rows if lo and lo <= 1442 <= hi)
        ok(on14 == [("ftpsrv.elf", "1.16.2-ng", "284783db"), ("kstuff.elf", "v1.06", "4774ca67"),
                    ("nanodns.elf", "0.4a", "9accb976"), ("shadowmountplus.elf", "1.17beta13b", "ae28a254")],
           "sync: on 14.42 the PS5 reads one row for each of the four 14.xx builds, none for 13.60", on14)
        kfw = dict(re.findall(r'\{ "([0-9a-f]{64})", "([^"]*)" \}', hdr[hdr.find("PAYLOAD_KNOWN_FW[]"):]))
        ok(kfw.get("4774ca67f714d2ea2e26b7cd24f59ea949ecf51ecd3545908e84b903046df002") == "14.00-14.42"
           and kfw.get("e026e08c000faba8a9efc22e37380f689f4978133ed2bfaff7f2f7d863bb0d00") == "1.00-13.60"
           and kfw.get("ae28a25402ffa3d11edf0de835aab052d2514ac7b1a4b0a50c38ddb853b5986e") == "1.00-14.42"
           and kfw.get("f1ae270dd4dfafba1a8f186f8437d0c0821fa4eaf9a91ddd25846a9da498102d") == "-14.23"
           # (REWRITTEN 4.0.3, U4 B2: Leonida Menu v0.6 and PS4Mount v0.8.0, the builds 4.0.2 carried for 13.60 and below
           # alone, have the range their bundle band always gave them on the console; VI-Patch v1.9.5 is nobody's word)
           and kfw.get("c4024da2a8e6e1958fb61c83de31e1427ddce7d9740f81f20db515cd6a8dccf0") == "-13.60"
           and kfw.get("2f7d548cdb5c2beba631299fa9f1e5c18cca65c648443f9f36ffab9940a6a5ac") == "-13.60"
           # (4.0.3: NoUpdate v1.0.0 keeps the 6.00-13.60 its entry gave it until 4.0.2 - its project is gone and
           # the entry names no repo, so its record says it; Kstuff-ng-p2k, one kstuff file for every firmware, its own)
           and kfw.get("ff2443663899210b5a8aebf1fcac6c953d266f2ae10f2b8521866dce7df9d3cd") == "6.00-13.60"
           and kfw.get("1f534836ca24a13cd904f239e2c197313e72277a782441e849c74e952f722b76") == "1.00-14.42"
           # (4.0.4: the builds this release carries for 13.60 and below - Kstuff-NG v1.05, OnionHEN v1.0.0-beta10, Payload
           # Manager v0.6.7, the WebKit autoloader installer v0.9.1 - each have their own range: Payload Manager v0.6.7's
           # is -14.42, its release "Rebuilt with latest SDK (FW 14.42 support)"; the bundle row is still 13.60's)
           and kfw.get("9eaf97eb17fe570ae8d30d553ff4b980252304ee06826070a5c565245e20bdcf") == "1.00-13.60"
           and kfw.get("5da49a32c9b555e075834224e10ef788bf6b8fb0978ddb7dac501795b2b0f44b") == "4.03-13.60"
           and kfw.get("08a7d721f2f266f292cbb13d64d6b1e21f671b75e8d7c87b2cb098e9ccb844fb") == "-14.42"
           and kfw.get("ef36d77f5bc83fca3a580326c6cef74820b96321578d7d344ec246f858271904") == "3.00-13.60"
           and "eb73a9fa21c6a35dd64bcc231e640bb06e7eb2a1233687849e7861ce20f83aa6" not in kfw,
           "sync: PAYLOAD_KNOWN_FW gives every known build its range (each Kstuff-NG build its own) and none to a build "
           "nobody said one of", dict((h[:8], r) for h, r in kfw.items()
                                      if h[:8] in ("4774ca67", "e026e08c", "ae28a254", "c4024da2", "2f7d548c", "ff244366",
                                                   "1f534836", "eb73a9fa", "9eaf97eb", "5da49a32", "08a7d721",
                                                   "ef36d77f")))

        # THE BANDS, on synthetic headers
        real = io.open(BUNDLE_H, encoding="utf-8").read()

        def refused(edit_from, edit_to, plat="PS5", unsaid=()):
            t = real.replace(edit_from, edit_to)
            if t == real:
                return "the edit did not apply"
            p = os.path.join(work, "bands.h")
            io.open(p, "w", encoding="utf-8", newline="\n").write(t)
            S2 = load_spb(spb_text, "_fwc_spb_b")
            S2.BUNDLE = dict(S2.BUNDLE, PS5=p)
            if unsaid:                       # (4.0.3: known-versions.json without the range recorded for these builds)
                kv0 = S2._known()
                kv1 = dict((h, dict((k, v) for k, v in r.items() if not (h in unsaid and k == "fw_range")))
                           for h, r in kv0.items())
                S2._known = lambda: kv1
            try:
                S2.check_bands(plat, S2.version_rows_fw(plat) or [], S2.known_rows(plat))
            except ValueError as e:
                return str(e)
            return ""
        # the copies live beside the header the module reads: link the real payloads folder into the work folder
        shutil.rmtree(os.path.join(work, "payloads"), ignore_errors=True)
        shutil.copytree(os.path.join(os.path.dirname(BUNDLE_H), "payloads"), os.path.join(work, "payloads"))
        r1 = refused('pb_kstuff14,      pb_kstuff14_end,      0, 1400, 1442 }',
                     'pb_kstuff14,      pb_kstuff14_end,      0, 1300, 1442 }')
        ok("both for some firmware" in r1, "sync: two rows of one name for one firmware are refused", r1)
        r2 = refused('pb_onionhen, pb_onionhen_end, 0, 100, 1360 }', 'pb_onionhen, pb_onionhen_end, 0, 100, 1442 }')
        ok("reaches firmware 13.61" in r2 and "4.03-13.60" in r2,
           "sync: a row that reaches 14.xx for a build made for 13.60 is refused", r2)
        # (REWRITTEN 4.0.3: PS4Mount v0.8.0, the build of this row, has the range 4.0.2 carried it in recorded now - U4 B2 -
        # so the case of a build nobody said a range of is that build with its record taken out; and with the record, the
        # same row is refused for reaching past the range its build is made for)
        _pm08 = "2f7d548cdb5c2beba631299fa9f1e5c18cca65c648443f9f36ffab9940a6a5ac"
        r3 = refused('pb_ps4mount, pb_ps4mount_end, 0, 100, 1360 }', 'pb_ps4mount, pb_ps4mount_end }', unsaid=(_pm08,))
        ok("nothing says which firmware" in r3, "sync: a PS5 row that names no firmware is refused (it reaches 14.xx)",
           r3)
        r3b = refused('pb_ps4mount, pb_ps4mount_end, 0, 100, 1360 }', 'pb_ps4mount, pb_ps4mount_end }')
        ok("reaches firmware 13.61" in r3b and "-13.60" in r3b,
           "sync: ...and one whose build is recorded for 13.60 and below is refused for reaching past it (4.0.3, U4 B2)", r3b)
        r4 = refused('pb_nanodns14,     pb_nanodns14_end,     0, 1400, 1442 }',
                     'pb_nanodns14,     pb_nanodns14_end }')
        ok("names no firmware" in r4, "sync: a second row of one name that names no firmware is refused", r4)
        r5 = refused('pb_ftpsrv14,      pb_ftpsrv14_end,      0, 1400, 1442 }',
                     'pb_ftpsrv14,      pb_ftpsrv14_end,      0, 1442, 1400 }')
        ok("ends before it begins" in r5, "sync: a band that ends before it begins is refused", r5)
        r0 = refused('pb_ftpsrv14,      pb_ftpsrv14_end,      0, 1400, 1442 }',
                     'pb_ftpsrv14,      pb_ftpsrv14_end,      0, 1400, 1442  }')
        ok(r0 == "", "sync: the real bundle's bands pass (control)", r0)

        # THE PINS: a newer file in the folder replaces no carried build; --check holds each to its pin
        dest = os.path.join(work, "pins", "payloads")        # named as the repository's: a pin's rel is under it
        os.makedirs(dest)
        for rel in S.PINNED["PS5"]:
            src = os.path.join(os.path.dirname(BUNDLE_H), rel.replace("/", os.sep))
            to = os.path.join(os.path.dirname(dest), rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(to), exist_ok=True)
            shutil.copyfile(src, to)
        tree = os.path.join(work, "tree")
        newer = os.path.join(tree, "Payloads", "PS5", "ftpsrv", "ftpsrv-ps5.elf")
        os.makedirs(os.path.dirname(newer))
        io.open(newer, "wb").write(b"\x7fELF" + b"220-Welcome to ftpsrv - a newer build" * 8)
        S3 = load_spb(spb_text, "_fwc_spb_p")
        S3.DEST = dict(S3.DEST, PS5=dest)
        S3.REPO_DEST = dict(S3.REPO_DEST, PS5=dest)
        S3.VERSIONS_H = {"PS5": os.path.join(work, "v5.h"), "PS4": os.path.join(work, "v4.h")}
        S3.sync_packed = lambda check: []                 # (the packed copy is the repository's: never written here)
        out = io.StringIO()
        saved = sys.stdout
        try:
            sys.stdout = out
            rc = S3.main(["--src", tree])
        finally:
            sys.stdout = saved
        got = hashlib.sha256(io.open(os.path.join(dest, "ftpsrv.elf"), "rb").read()).hexdigest()
        ok(got == S.PINNED["PS5"]["payloads/ftpsrv.elf"] and "ftpsrv" not in "".join(
            ln for ln in out.getvalue().splitlines() if "copied" in ln),
           "sync: a newer file in the folder replaces no pinned build", (rc, got[:12], out.getvalue()[-400:]))
        k14 = os.path.join(dest, "fw14", "kstuff-ng.elf")
        body = io.open(k14, "rb").read()
        io.open(k14, "wb").write(body + b"x")
        stale = S3.sync_pinned(True)
        keep = os.path.join(tree, "Payloads", "PS5", "Kstuff-NG", "kstuff-14xx.elf")
        os.makedirs(os.path.dirname(keep))
        io.open(keep, "wb").write(body)
        out2 = io.StringIO()
        try:
            sys.stdout = out2
            back = S3.sync_pinned(False, tree)
        finally:
            sys.stdout = saved
        ok([r for r, _w in stale] == ["PS5/payloads/fw14/kstuff-ng.elf"] and back == []
           and io.open(k14, "rb").read() == body and "put back" in out2.getvalue(),
           "sync: --check fails when a carried build is not its pin, and a plain run puts it back from the folder",
           (stale, back, out2.getvalue()[-300:]))
        S4 = load_spb(spb_text, "_fwc_spb_q")
        S4.DEST = dict(S4.DEST, PS5=dest)                 # REPO_DEST left as it ships: these are not its folders
        ok(S4.pin_rows("PS5") == [] and S4.pinned("PS5", "payloads/ftpsrv.elf") == "",
           "sync: the pins speak for the repository's own folders only - a run into another folder copies as before",
           S4.pin_rows("PS5")[:2])
    finally:
        shutil.rmtree(work, ignore_errors=True)


# --------------------------------------------------------------------------------------------- #
# C: the programs                                                                                #
# --------------------------------------------------------------------------------------------- #
ELF = b"\x7fELF"
ELF64 = T.ELF64
NEW_BLOBS = {
    "F_SMP14": ELF + b"smp-bundle-14xx" * 4,
    "F_FTP14": ELF + b"ftp-bundle-14xx" * 4,
    "F_KST14": ELF + b"kstuff-14xx Welcome To Kstuff NG 1.06",
    "F_KST99": ELF + b"kstuff 1.99 for 13.60 Welcome To Kstuff NG",
    "F_LOW": ELF64 + b"a build made for 6.00 to 13.60",
    "F_ONLY14": ELF64 + b"a build made for 14.xx only",
    "F_DNS14": ELF + b"dns-bundle-14xx, named by its row alone" * 2,
}

FW_TABLES = r'''
static const struct { const char *file; const char *version; const char *sha256; int fw_lo; int fw_hi; } PAYLOAD_VERSIONS[] = {
  { "shadowmountplus.elf", "1.0", SHA_B_SMP, 100, 1360 }, { "ftpsrv.elf", "2.0", SHA_B_FTP, 100, 1360 },
  { "kstuff.elf", "v1.11", SHA_B_KST, 100, 1360 }, { "ps4mount.elf", "v0.6.1", SHA_B_P4M, 100, 1360 },
  { "famx.elf", "1.0", SHA_FX_A10, 0, 0 }, { "carried.elf", "0.5", SHA_CAR, 0, 0 },
  { "shadowmountplus.elf", "1.1-14", SHA_F_SMP14, 1400, 1442 }, { "ftpsrv.elf", "2.0-14", SHA_F_FTP14, 1400, 1442 },
  { "kstuff.elf", "v1.06", SHA_F_KST14, 1400, 1442 },
  /* a 14.xx row whose bytes nothing else names (no PAYLOAD_KNOWN, no PAYLOAD_KNOWN_FW): step 4's own case */
  { "nanodns.elf", "0.4a-14", SHA_F_DNS14, 1400, 1442 },
};
#define PAYLOAD_VERSIONS_COUNT ((int)(sizeof(PAYLOAD_VERSIONS)/sizeof(PAYLOAD_VERSIONS[0])))
#define PAYLOAD_VERSIONS_FW 1
'''
FW_KNOWN_ROWS = r'''  { "carried", SHA_CAR_OLD, "0.4", "" },
  /* 4.0.2: the builds for 14.xx, one for 13.60 newer than any, and two of other payloads */
  { "kstuff", SHA_F_KST14, "v1.06", D2_NG }, { "kstuff", SHA_F_KST99, "v1.99", D2_NG },
  { "shadowmountplus", SHA_F_SMP14, "1.1-14", "x/shadowmountplus" }, { "ftpsrv", SHA_F_FTP14, "2.0-14", "" },
  { "lowfw", SHA_F_LOW, "1.0", "" }, { "only14", SHA_F_ONLY14, "1.0", "" },'''
FW_EXTRA = r'''
/* 4.0.2: the range each known build is made for (PAYLOAD_KNOWN_FW), and this console's firmware as a test sets it */
static const struct { const char *sha256; const char *fw; } PAYLOAD_KNOWN_FW[] = {
  { SHA_B_KST, "1.00-13.60" }, { SHA_F_KST14, "14.00-14.42" }, { SHA_F_KST99, "1.00-13.60" },
  { SHA_B_SMP, "-13.60" }, { SHA_F_SMP14, "1.00-14.42" }, { SHA_B_FTP, "-13.60" }, { SHA_F_FTP14, "1.00-14.42" },
  { SHA_F_LOW, "6.00-13.60" }, { SHA_F_ONLY14, "14.00-14.42" },
};
#define PAYLOAD_KNOWN_FW_COUNT ((int)(sizeof(PAYLOAD_KNOWN_FW)/sizeof(PAYLOAD_KNOWN_FW[0])))
#define PL_FW_AWARE 1
#include "pms_fw.h"
static int g_fw = 1360;
static int pl_fw(void) { return g_fw; }
@@PURE@@
'''

DRIVER = r'''
static int listen_any(int *port) {
    int ls = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
    struct sockaddr_in a; memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001);
    bind(ls, (struct sockaddr *)&a, sizeof(a)); listen(ls, 16);
    socklen_t al = sizeof(a); getsockname(ls, (struct sockaddr *)&a, &al);
    *port = ntohs(a.sin_port);
    return ls;
}
static int cmp_s(const void *a, const void *b) { return strcmp(*(char *const *)a, *(char *const *)b); }
/* a check that says what it saw when it fails */
static void okd(int c, const char *what, const char *detail) {
    ok(c, what);
    if (!c) printf("      saw: %.1500s\n", detail ? detail : "(nothing)");
}
/* WHAT A BOOT LEFT, CANONICAL: every payload file of our folder with its sha and its note, every slot copy, what was
   started, and the boot log - compared character for character between 4.0.1's server.c and this one */
static void list_elfs(const char *dir, const char *label) {
    DIR *d = opendir(dir);
    char *nm[64]; int n = 0;
    struct dirent *de;
    while (d && (de = readdir(d)) != NULL && n < 64)
        if (strlen(de->d_name) > 4 && !strcmp(de->d_name + strlen(de->d_name) - 4, ".elf")) nm[n++] = strdup(de->d_name);
    if (d) closedir(d);
    qsort(nm, n, sizeof(nm[0]), cmp_s);
    for (int i = 0; i < n; i++) {
        char p[900], sha[72] = {0};
        snprintf(p, sizeof(p), "%s/%s", dir, nm[i]);
        sha256_file(p, sha, sizeof(sha));
        printf(" %s%s=%.12s", label, nm[i], sha);
        if (!strcmp(label, "")) {
            pms_note no;
            if (dl_taken_note(PB_DIR, nm[i], &no)) printf("[%s/%.12s/%s]", no.tag, no.sha, no.by);
        }
        free(nm[i]);
    }
}
static void dump_state(const char *tag) {
    printf("STATE %s:", tag);
    list_elfs(PB_DIR, "");
    char p[900];
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local", ROOTDIR);
    DIR *d = opendir(p);
    char *sl[32]; int n = 0;
    struct dirent *de;
    while (d && (de = readdir(d)) != NULL && n < 32) if (de->d_name[0] != '.') sl[n++] = strdup(de->d_name);
    if (d) closedir(d);
    qsort(sl, n, sizeof(sl[0]), cmp_s);
    for (int i = 0; i < n; i++) {
        char q[900], lab[200];
        snprintf(q, sizeof(q), "%s/%s", p, sl[i]);
        snprintf(lab, sizeof(lab), "slot:%s/", sl[i]);
        list_elfs(q, lab);
        free(sl[i]);
    }
    char *pn[96]; int k = 0;
    for (int i = 0; i < g_nproc && k < 96; i++) pn[k++] = g_proc[i].name;
    qsort(pn, k, sizeof(pn[0]), cmp_s);
    printf(" loads=%d started:", g_loads);
    for (int i = 0; i < k; i++) printf("%s%s", i ? "," : "", pn[i]);
    printf(" log=%s\n", g_pb_log);
}
static void setup(void) {
    char p[900];
    mkdirs(PB_DIR); mkdirs(TAKEN_DIR);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local", ROOTDIR); mkdirs(p);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/.layout", ROOTDIR); put(p, "2\n");
}
static int ROWS;
static void rows(void) {
    const char *hx[8] = { HEX_B_SMP, HEX_B_FTP, HEX_B_INST, HEX_B_KST, HEX_B_P4M, 0, 0, 0 };
    static const char *NM[8] = { "shadowmount", "ftpsrv", "pms-installer", "kstuff", "ps4mount", "shadowmount", "ftpsrv", "kstuff" };
    static const char *FN[8] = { "shadowmountplus.elf", "ftpsrv.elf", "pms-installer.elf", "kstuff.elf", "ps4mount.elf",
                                 "shadowmountplus.elf", "ftpsrv.elf", "kstuff.elf" };
    static const int PORT[8] = { 10101, 2121, 0, 0, 8770, 10101, 2121, 0 }, AUTO[8] = { 1, 1, 0, 0, 0, 1, 1, 0 };
    ROWS = 5;
#ifdef PL_FW_AWARE
    hx[5] = HEX_F_SMP14; hx[6] = HEX_F_FTP14; hx[7] = HEX_F_KST14;
    ROWS = 8;
    static const int LO[8] = { 100, 100, 0, 100, 100, 1400, 1400, 1400 }, HI[8] = { 1360, 1360, 0, 1360, 1360, 1442, 1442, 1442 };
#endif
    for (int i = 0; i < ROWS; i++) {
        size_t n = unhex(hx[i], g_blob[i]);
        PAYLOAD_BUNDLE[i].name = NM[i]; PAYLOAD_BUNDLE[i].filename = FN[i];
        PAYLOAD_BUNDLE[i].port = PORT[i]; PAYLOAD_BUNDLE[i].autostart = AUTO[i]; PAYLOAD_BUNDLE[i].udp = 0;
        PAYLOAD_BUNDLE[i].data = g_blob[i]; PAYLOAD_BUNDLE[i].end = g_blob[i] + n;
#ifdef PL_FW_AWARE
        PAYLOAD_BUNDLE[i].fw_lo = LO[i]; PAYLOAD_BUNDLE[i].fw_hi = HI[i];
#endif
    }
#ifdef PL_FW_AWARE
    g_nb = ROWS;
#endif
}
#ifdef PL_FW_AWARE
/* (4.0.2) the ShadowMountPlus row for 14.xx as the real bundle carries it: packed for size (2) */
static void pack_smp14(void) {
    size_t n = unhex(HEX_F_SMP14Z, g_blob[5]);
    PAYLOAD_BUNDLE[5].data = g_blob[5]; PAYLOAD_BUNDLE[5].end = g_blob[5] + n; PAYLOAD_BUNDLE[5].packed = 2;
}
#endif
static int file_holds(const char *name, const char *hex) {
    char p[900]; snprintf(p, sizeof(p), "%s/%s", PB_DIR, name);
    return file_is(p, hex);
}
static int count_in(const char *hay, const char *needle) {
    int n = 0; const char *p = hay;
    while (p && (p = strstr(p, needle)) != NULL) { n++; p += strlen(needle); }
    return n;
}
int main(int argc, char **argv) {
    signal(SIGPIPE, SIG_IGN);
    const char *sc = argc > 1 ? argv[1] : "";
    char p[900];
    rows();
    setup();
    static int lpm;
    lpm = listen_any(&g_pm_port);
    { pthread_t t; pthread_create(&t, NULL, pm_thread, &lpm); pthread_detach(t); }
    proc_clear(); pm_flush(); g_autostart_off = 0; g_pb_log[0] = 0; g_loads = 0;
#ifdef PL_FW_AWARE
    g_fw = 1360;
#endif
    /* ---- the three boots both builds run (on 13.60) ---- */
    if (!strcmp(sc, "E1")) {                               /* nothing on the console yet */
        payload_bootstrap(NULL);
        dump_state("E1");
    } else if (!strcmp(sc, "E2")) {                        /* a delivered ftpsrv, a newer slot of ShadowMountPlus, ftpsrv up */
        snprintf(p, sizeof(p), "%s/ftpsrv.elf", PB_DIR); put_hex(p, HEX_NEW_FTP);
        pl_note_write(PB_DIR, "ftpsrv.elf", "2.1", SHA_NEW_FTP, "pc", NULL, NULL);
        slot("shadowmountplus", "shadowmountplus.elf", HEX_NEW_SMP);
        snprintf(p, sizeof(p), "%s/kstuff.elf", PB_DIR); put_hex(p, HEX_KS_OLDLITE);
        g_ports_open[0] = 2121;
        payload_bootstrap(NULL);
        g_ports_open[0] = 0;
        dump_state("E2");
    } else if (!strcmp(sc, "E3")) {                        /* autostart off, an older ShadowMountPlus in our folder */
        snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); put_hex(p, HEX_OLD_SMP);
        g_autostart_off = 1;
        payload_bootstrap(NULL);
        dump_state("E3");
    } else if (!strcmp(sc, "E4")) {                        /* a marked Run of PS4Mount over a slot copy nobody can name */
        payload_bootstrap(NULL);
        slot("ps4mount", "ps4mount.elf", HEX_X_UNK);
        g_post_req = REQ_MARKED;
        const char *r = route(get_payloads_load, "/api/payloads/load?name=ps4mount.elf");
        g_post_req = NULL;
        printf("STATE E4-run: [%s] %s\n", g_status, r);
        dump_state("E4");
    }
#ifdef PL_FW_AWARE
    /* ---- the rule, lifted ---- */
    else if (!strcmp(sc, "P")) {
        struct { int lo, hi, fw, want; } B[] = {
            { 0, 0, 1442, 1 }, { 0, 0, -1, 1 }, { 100, 1360, 1360, 1 }, { 100, 1360, 100, 1 }, { 100, 1360, 1361, 0 },
            { 1400, 1442, 1442, 1 }, { 1400, 1442, 1399, 0 }, { 1400, 1442, -1, 0 }, { 1400, 1442, 0, 0 },
            { 0, 1360, 50, 0 }, { 1400, 0, 9999, 1 }, { 100, 1360, 10000, 0 } };
        int good = 1;
        for (size_t i = 0; i < sizeof(B) / sizeof(B[0]); i++)
            if (pl_band_fits(B[i].lo, B[i].hi, B[i].fw) != B[i].want) { good = 0; printf("  band %d-%d fw %d\n", B[i].lo, B[i].hi, B[i].fw); }
        ok(good, "pl_band_fits: a row that names no firmware takes every one; a band takes only a known firmware inside it");
        struct { const char *r; int fw, want; } R[] = {
            { "1.00-13.60", 1442, 1 }, { "14.00-14.42", 1360, 1 }, { "14.00-14.42", 500, 1 }, { "14.00-14.42", 1442, 0 },
            { "-14.23", 1442, 1 }, { "-14.23", 1360, 0 }, { "6.00-13.60", 500, 0 }, { "3.00-7.61,10.00-13.60", 900, 0 },
            { "3.00-7.61,10.00-13.60", 1442, 1 }, { "4.03-13.60", 300, 0 }, { "", 1442, 0 }, { NULL, 1442, 0 },
            { "junk", 1442, 0 }, { "1.00-13.60", -1, 0 }, { "14.00-", 1360, 1 }, { "13.61-14.42", 1360, 1 } };
        good = 1;
        for (size_t i = 0; i < sizeof(R) / sizeof(R[0]); i++)
            if (pl_fw_refuses(R[i].r, R[i].fw) != R[i].want) { good = 0; printf("  refuses(%s, %d) != %d\n", R[i].r ? R[i].r : "NULL", R[i].fw, R[i].want); }
        ok(good, "pl_fw_refuses: a known range that does not take the firmware is refused - but a lower end its makers name "
                 "is not held to it on 13.60 and below, where only a build made for nothing but 14.xx is refused");
        pb_entry_t e; memset(&e, 0, sizeof(e));
        char r1[32], r2[32], r3[32], r4[32];
        e.fw_lo = 100; e.fw_hi = 1360; pb_row_range(&e, r1, sizeof(r1));
        e.fw_lo = 1400; e.fw_hi = 1442; pb_row_range(&e, r2, sizeof(r2));
        e.fw_lo = 0; e.fw_hi = 1360; pb_row_range(&e, r3, sizeof(r3));
        e.fw_lo = 0; e.fw_hi = 0; pb_row_range(&e, r4, sizeof(r4));
        ok(!strcmp(r1, "1.00-13.60") && !strcmp(r2, "14.00-14.42") && !strcmp(r3, "-13.60") && !r4[0],
           "pb_row_range: a row's firmware said as a range, \"\" for every firmware");
    }
    /* ---- 14.42 boots ---- */
    else if (!strcmp(sc, "F1")) {
        g_fw = 1442;
        payload_bootstrap(NULL);
        dump_state("F1");
        ok(file_holds("shadowmountplus.elf", HEX_F_SMP14) && file_holds("ftpsrv.elf", HEX_F_FTP14) &&
           file_holds("kstuff.elf", HEX_F_KST14) && file_holds("pms-installer.elf", HEX_B_INST) && !file_holds("ps4mount.elf", HEX_B_P4M) &&
           !(snprintf(p, sizeof(p), "%s/ps4mount.elf", PB_DIR) > 0 && exists(p)),
           "14.42 boot: each payload gets the build for 14.xx under its own name, and a row for 13.60 alone is never written (ps4mount)");
        {
            pms_note n1, n2, n3;
            int named = dl_taken_note(PB_DIR, "kstuff.elf", &n1) && !strcmp(n1.tag, "v1.06") &&
                        dl_taken_note(PB_DIR, "shadowmountplus.elf", &n2) && !strcmp(n2.tag, "1.1-14") &&
                        dl_taken_note(PB_DIR, "ftpsrv.elf", &n3) && !strcmp(n3.tag, "2.0-14");
            ok(named, "14.42 boot: each payload gets the build for 14.xx named by its own row's release (bundle_version_of "
                      "and bundle_sha_of read the row for this firmware)");
        }
        ok(g_loads == 2 && count_in(g_pb_log, "shadowmount=") == 1 && count_in(g_pb_log, "ftpsrv=") == 1 &&
           !strstr(g_pb_log, "ps4mount") && !strstr(g_pb_log, "other-firmware") &&
           file_holds("shadowmountplus.elf", HEX_F_SMP14) && file_holds("ftpsrv.elf", HEX_F_FTP14),
           "14.42 boot: autostart starts the 14.xx builds only, each once - the boot log names no row for another firmware");
        {
            char kps[72], kw[24], kt[PMS_NOTE_TAG_MAX + 1];
            int kr = pb_keep_row(&PAYLOAD_BUNDLE[4], 1, kps, kw, sizeof(kw), kt, sizeof(kt));
            snprintf(p, sizeof(p), "%s/ps4mount.elf", PB_DIR);
            ok(kr == 0 && !strcmp(kw, "other-firmware") && !kps[0] && !exists(p),
               "14.42: the keep rule itself writes no row for another firmware, whoever asks it (ps4mount's 13.60 row)");
        }
    } else if (!strcmp(sc, "F2")) {
        g_fw = 1442;
        snprintf(p, sizeof(p), "%s/kstuff.elf", PB_DIR); put_hex(p, HEX_B_KST);
        pl_note_write(PB_DIR, "kstuff.elf", "v1.11", SHA_B_KST, "pc", NULL, NULL);
        snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); put_hex(p, HEX_B_SMP);
        pl_note_write(PB_DIR, "shadowmountplus.elf", "1.0", SHA_B_SMP, "pc", NULL, NULL);
        payload_bootstrap(NULL);
        dump_state("F2");
        ok(file_holds("kstuff.elf", HEX_F_KST14) && file_holds("shadowmountplus.elf", HEX_F_SMP14),
           "14.42 boot: a 13.60 build our folder holds - even one a press delivered - gets the 14.xx build in its place");
    } else if (!strcmp(sc, "F3")) {
        g_fw = 1442;
        slot("kstuff", "kstuff.elf", HEX_F_KST99);
        payload_bootstrap(NULL);
        dump_state("F3");
        slot_path("kstuff", "kstuff.elf", p, sizeof(p));
        ok(file_holds("kstuff.elf", HEX_F_KST14) && file_is(p, HEX_F_KST99),
           "14.42 boot: a slot holding a newer build for 13.60 is never adopted - our folder gets the 14.xx build, the slot is left as it is");
    } else if (!strcmp(sc, "F5")) {                       /* 14.42: the row packed for size, over a copy nobody can name */
        g_fw = 1442;
        pack_smp14();
        snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); put_hex(p, HEX_X_UNK);
        payload_bootstrap(NULL);
        dump_state("F5");
        ok(file_holds("shadowmountplus.elf", HEX_F_SMP14),
           "14.42 boot: a build packed for size is unpacked into our folder and goes over a copy nobody can name - it is "
           "published, not a payload only the user has");
    } else if (!strcmp(sc, "F4")) {                       /* 13.60: a 14.xx kstuff delivered into our folder */
        snprintf(p, sizeof(p), "%s/kstuff.elf", PB_DIR); put_hex(p, HEX_F_KST14);
        pl_note_write(PB_DIR, "kstuff.elf", "v1.06", SHA_F_KST14, "pc", NULL, NULL);
        payload_bootstrap(NULL);
        dump_state("F4");
        ok(file_holds("kstuff.elf", HEX_B_KST),
           "13.60 boot: a 14.xx kstuff our folder holds is no file there - the 13.60 build goes in its place");
    }
    /* ---- Run, place, apply, stage ---- */
    else if (!strcmp(sc, "L1")) {
        g_fw = 1442;
        payload_bootstrap(NULL);
        int l0 = g_loads;
        const char *r = route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
        ok(g_loads == l0 + 1 && file_is(g_lastload, HEX_F_KST14) && has(r, "\"ok\":true"),
           "14.42 Run: kstuff starts the 14.xx build");
        l0 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=ps4mount.elf");
        ok(g_loads == l0 && has(g_status, "409") && has(r, "\"error\":\"other-firmware\"") && has(r, "\"fw\":\"14.42\"") &&
           has(r, "\"range\":\"1.00-13.60\"") && has(r, "\"why\":\"phb_fw_other\"") &&
           has(r, "It is made for firmware 1.00-13.60 - this PS5 is on 14.42"),
           "14.42 Run: a payload with a row for 13.60 alone is refused - 409 other-firmware, the firmware, the range, the page's sentence");
        char *d = pl_payloads_reply("/api/payloads");
        ok(has(d, "\"fw\":\"14.42\"") && has(d, "\"fw\":1}") && has(d, "\"bundled\":4,"),
           "/api/payloads says this console's firmware, caps.fw, and the rows it carries for it");
        free(d);
    } else if (!strcmp(sc, "L1b")) {                      /* the same answer on 13.60 */
        payload_bootstrap(NULL);
        char *d = pl_payloads_reply("/api/payloads");
        int l0 = g_loads;
        const char *r = route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
        ok(has(d, "\"fw\":\"13.60\"") && has(d, "\"bundled\":5,") && g_loads == l0 + 1 && file_is(g_lastload, HEX_B_KST) &&
           has(r, "\"ok\":true"),
           "13.60: /api/payloads says 13.60 and the five rows 4.0.1 had, and Run starts the 13.60 kstuff");
        free(d);
    } else if (!strcmp(sc, "L2")) {                       /* 14.42, a 13.60 kstuff left in our folder, no boot */
        g_fw = 1442;
        snprintf(p, sizeof(p), "%s/kstuff.elf", PB_DIR); put_hex(p, HEX_B_KST);
        int l0 = g_loads;
        route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
        ok(g_loads == l0 + 1 && file_is(g_lastload, HEX_F_KST14) && file_holds("kstuff.elf", HEX_F_KST14),
           "14.42 Run: a 13.60 kstuff left in our folder is replaced by the 14.xx build first, and that one starts");
    } else if (!strcmp(sc, "L3")) {                       /* 14.42, the slot holds a newer 13.60 build */
        g_fw = 1442;
        payload_bootstrap(NULL);
        slot("kstuff", "kstuff.elf", HEX_F_KST99);
        int l0 = g_loads;
        route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
        ok(g_loads == l0 + 1 && file_is(g_lastload, HEX_F_KST14),
           "14.42 Run: a slot holding a newer build for 13.60 is never started - the 14.xx build goes in and starts");
    } else if (!strcmp(sc, "L4")) {                       /* 13.60, a 14.xx build delivered into our folder under its name */
        payload_bootstrap(NULL);
        snprintf(p, sizeof(p), "%s/kstuff.elf", PB_DIR); put_hex(p, HEX_F_KST14);
        int l0 = g_loads;
        char ran[700]; int staged = 0; const char *why = "";
        int rc = pl_load_guarded(p, "kstuff.elf", ran, sizeof(ran), &staged, &why);
        ok(rc == PL_LOAD_REFUSED && !strcmp(why, "other-firmware") && !strcmp(ran, "14.00-14.42") && g_loads == l0 && !staged,
           "13.60 Run: a 14.xx build delivered into our folder is refused - nothing staged, nothing started");
    } else if (!strcmp(sc, "L5")) {                       /* 14.42, a taken copy for 13.60 beside the bundle's */
        g_fw = 1442;
        payload_bootstrap(NULL);
        snprintf(p, sizeof(p), "%s/kstuff-v1.99.elf", PB_DIR); put_hex(p, HEX_F_KST99);
        pl_note_write(PB_DIR, "kstuff-v1.99.elf", "v1.99", SHA_F_KST99, "console", NULL, NULL);
        int l0 = g_loads;
        const char *r = route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
        ok(g_loads == l0 + 1 && file_is(g_lastload, HEX_F_KST14) && has(r, "\"ok\":true"),
           "14.42 Run: a taken copy for 13.60 is passed over - the row for 14.xx starts");
    } else if (!strcmp(sc, "L6")) {                       /* 14.42, a copy only Payload Manager has, made for 13.60 */
        g_fw = 1442;
        slot("lowfw", "lowfw.elf", HEX_F_LOW);
        g_post_req = REQ_MARKED;
        int l0 = g_loads;
        const char *r = route(get_payloads_load, "/api/payloads/load?name=lowfw.elf");
        g_post_req = NULL;
        ok(g_loads == l0 && has(g_status, "409") && has(r, "\"error\":\"other-firmware\"") && has(r, "\"range\":\"6.00-13.60\""),
           "14.42 Run: a copy only Payload Manager has, made for another firmware, is refused");
    } else if (!strcmp(sc, "L7")) {                       /* 13.60 place of a build for 14.xx only */
        snprintf(p, sizeof(p), "%s/data/up-only14.elf", ROOTDIR); put_hex(p, HEX_F_ONLY14);
        char q[1200]; snprintf(q, sizeof(q), "/api/payloads/place?src=%s&name=only14.elf&run=1", p);
        g_post_req = REQ_MARKED;
        int l0 = g_loads;
        const char *r = route(pl_route_place, q);
        g_post_req = NULL;
        char m[900], s2[900]; snprintf(m, sizeof(m), "%s/only14.elf", PB_DIR);
        slot_path("only14", "only14.elf", s2, sizeof(s2));
        ok(has(g_status, "409") && has(r, "\"error\":\"other-firmware\"") && has(r, "\"range\":\"14.00-14.42\"") &&
           has(r, "\"fw\":\"13.60\"") && !exists(m) && !exists(s2) && g_loads == l0,
           "13.60 place: a build for 14.xx only is refused whole - nothing in our folder, no slot, nothing started");
        /* ...and on 5.00 a build whose makers name 6.00 and up is placed as 4.0.1 placed it */
        g_fw = 500;
        snprintf(p, sizeof(p), "%s/data/up-low.elf", ROOTDIR); put_hex(p, HEX_F_LOW);
        snprintf(q, sizeof(q), "/api/payloads/place?src=%s&name=lowfw.elf", p);
        g_post_req = REQ_MARKED;
        r = route(pl_route_place, q);
        g_post_req = NULL;
        ok(has(r, "\"ok\":true"), "5.00 place: a build whose makers name 6.00 and up is placed as 4.0.1 placed it (13.60 and below are 4.0.1's)");
    } else if (!strcmp(sc, "L8")) {                       /* 14.42 apply of a 13.60 build */
        g_fw = 1442;
        snprintf(p, sizeof(p), "%s/kstuff.elf", PB_DIR); put_hex(p, HEX_B_KST);
        g_post_req = REQ_MARKED;
        const char *r = route(pl_route_apply, "/api/payloads/apply?name=kstuff.elf&by=pc&tag=v1.11&stage=1");
        g_post_req = NULL;
        pms_note no; int noted = dl_taken_note(PB_DIR, "kstuff.elf", &no);
        char s2[900]; slot_path("kstuff", "kstuff.elf", s2, sizeof(s2));
        ok(has(g_status, "409") && has(r, "\"error\":\"other-firmware\"") && has(r, "\"range\":\"1.00-13.60\"") &&
           !(noted && pms_sha_eq(no.sha, SHA_B_KST)) && !exists(s2),
           "14.42 apply: a 13.60 build is refused before anything is recorded - no note, no slot");
    } else if (!strcmp(sc, "L9")) {                       /* 14.42: every slot writer goes through the choke point */
        g_fw = 1442;
        snprintf(p, sizeof(p), "%s/data/k13.elf", ROOTDIR); put_hex(p, HEX_B_KST);
        slot("kstuff", "kstuff.elf", HEX_F_KST14);
        char out[700], other[160] = {0}, s2[900];
        int rc = pb_stage_keep_ran(p, "kstuff.elf", NULL, out, sizeof(out), other, sizeof(other));
        slot_path("kstuff", "kstuff.elf", s2, sizeof(s2));
        ok(rc == PB_ERR_OTHER_FW && !strcmp(other, "1.00-13.60") && file_is(s2, HEX_F_KST14),
           "14.42 stage: every slot writer is refused a build for another firmware - the slot keeps the 14.xx build");
    }
    /* ---- a Run on 14.xx reaches the copy the user has; once per payload; step 4; the console's own fetch ---- */
    else if (!strcmp(sc, "L10")) {                      /* 14.42, a payload this build does not carry, made for 6.00-13.60 */
        g_fw = 1442;
        snprintf(p, sizeof(p), "%s/lowfw.elf", PB_DIR); put_hex(p, HEX_F_LOW);
        pl_note_write(PB_DIR, "lowfw.elf", "1.0", SHA_F_LOW, "console", NULL, NULL);
        char s2[900]; slot_path("lowfw", "lowfw.elf", s2, sizeof(s2));
        g_post_req = REQ_MARKED;
        int l0 = g_loads;
        const char *r = route(get_payloads_load, "/api/payloads/load?name=lowfw.elf");
        g_post_req = NULL;
        ok(g_loads == l0 && has(g_status, "409") && has(r, "\"error\":\"other-firmware\"") && has(r, "\"range\":\"6.00-13.60\"") &&
           has(r, "\"why\":\"phb_fw_other\"") && has(r, "It is made for firmware 6.00-13.60 - this PS5 is on 14.42") && !exists(s2),
           "14.42 Run: a copy it took of a payload this build does not carry, made for 6.00-13.60, is refused in the page's "
           "words (pl_load_refused) - nothing staged, nothing started");
        snprintf(p, sizeof(p), "%s/.lowfw.elf.ver", PB_DIR); unlink(p);
        snprintf(p, sizeof(p), "%s/.lowfw.ver", PB_DIR); unlink(p);
        g_post_req = REQ_MARKED;
        l0 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=lowfw.elf");
        g_post_req = NULL;
        ok(g_loads == l0 && has(g_status, "409") && has(r, "\"error\":\"other-firmware\"") && has(r, "\"range\":\"6.00-13.60\"") &&
           !exists(s2), "14.42 Run: ...and the same copy with no note, the same");
    } else if (!strcmp(sc, "L11")) {                    /* 14.42, PS4Mount (a row for 13.60 alone) and Payload Manager's copy */
        g_fw = 1442;
        payload_bootstrap(NULL);
        /* first a slot holding that 13.60 row's own bytes - a build no project gives a range, carried for 1.00-13.60 */
        slot("ps4mount", "ps4mount.elf", HEX_B_P4M);
        g_post_req = REQ_MARKED;
        int l0 = g_loads;
        const char *r = route(get_payloads_load, "/api/payloads/load?name=ps4mount.elf");
        g_post_req = NULL;
        okd(g_loads == l0 && has(g_status, "409") && has(r, "\"error\":\"other-firmware\"") && has(r, "\"range\":\"1.00-13.60\""),
           "14.42 Run: ...but a slot holding that 13.60 row's own bytes - a build no project gives a range, carried for "
           "1.00-13.60 - is refused, never started (pl_known_range: the row's firmware)", r);
        snprintf(p, sizeof(p), "%s/data/p4m13.elf", ROOTDIR); put_hex(p, HEX_B_P4M);
        slot("ps4mount", "ps4mount.elf", HEX_X_UNK);
        char out[700], other[160] = {0}, s2[900];
        int rc = pb_stage_keep_ran(p, "ps4mount.elf", NULL, out, sizeof(out), other, sizeof(other));
        slot_path("ps4mount", "ps4mount.elf", s2, sizeof(s2));
        ok(rc == PB_ERR_OTHER_FW && !strcmp(other, "1.00-13.60") && file_is(s2, HEX_X_UNK),
           "14.42 stage: ...and those bytes never reach a slot either - the slot keeps what it held");
        { char d2[900]; snprintf(d2, sizeof(d2), "%s/data/pldmgr/payloads/local/ps4mount", ROOTDIR); rmtree(d2); }
        g_post_req = REQ_MARKED;
        l0 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=ps4mount.elf");
        g_post_req = NULL;
        okd(g_loads == l0 && has(g_status, "409") && has(r, "\"error\":\"other-firmware\"") && has(r, "\"why\":\"phb_fw_other\"") &&
           has(r, "\"range\":\"1.00-13.60\"") && !has(r, "does not have that one"),
           "14.42 Run: with no copy at all, the answer says what its row is made for - not \"does not have that one\"", r);
        /* ...and Payload Manager's own copy of it, one no range is known of: what a Run starts */
        slot("ps4mount", "ps4mount.elf", HEX_X_UNK);
        g_post_req = REQ_MARKED;
        l0 = g_loads;
        r = route(get_payloads_load, "/api/payloads/load?name=ps4mount.elf");
        g_post_req = NULL;
        okd(g_loads == l0 + 1 && file_is(g_lastload, HEX_X_UNK) && has(r, "\"ok\":true") && has(r, "\"why\":\"slot-only\""),
           "14.42 Run: a payload whose only row is for 13.60 starts the copy Payload Manager holds of it, one no range is "
           "known of - only the row is refused, never the user's own copy", r);
    } else if (!strcmp(sc, "L12")) {                    /* running, then the panel's lists after a 13.60 boot and a 14.42 one */
        /* asked before anything is started: no process, no start of ours - the ports alone */
        g_fw = 1442;
        g_ports_open[0] = 8770;                          /* PS4Mount's own panel answers: a build of it runs */
        int run_p4m = pl_running_evidence("ps4mount", "ps4mount", NULL);
        g_ports_open[0] = 0;
        g_fw = 1360;
        g_nprobed = 0;
        (void)pl_running_evidence("ftpsrv", "ftpsrv", NULL);
        int full = 0, four = 0;
        for (int i = 0; i < g_nprobed; i++) full += g_probed[i] == 2121;
        g_nb = 5;                                         /* the table 4.0.1 had: no 14.xx row */
        g_nprobed = 0;
        (void)pl_running_evidence("ftpsrv", "ftpsrv", NULL);
        for (int i = 0; i < g_nprobed; i++) four += g_probed[i] == 2121;
        g_nb = ROWS;
        printf("  running: ps4mount=%d, 2121 asked %d time(s) (with 4.0.1's table %d)\n", run_p4m, full, four);
        ok(run_p4m == 1 && four > 0 && full == four,
           "running: PS4Mount's port is evidence on 14.42 (a payload with no row for it runs all the same), and on 13.60 "
           "a payload's port is asked as often as with 4.0.1's table - once per payload (pb_row_first)");
        payload_bootstrap(NULL);
        g_fw = 1442;
        payload_bootstrap(NULL);
        g_ports_open[0] = 8770;
        char *d = pl_payloads_reply("/api/payloads");
        g_ports_open[0] = 0;
        const char *la = d ? strstr(d, "\"live_asked\":[") : NULL, *lae = la ? strchr(la, ']') : NULL;
        const char *lv = d ? strstr(d, "\"live\":[") : NULL, *lve = lv ? strchr(lv, ']') : NULL;
        char asked[1200] = {0}, live[1200] = {0};
        if (la && lae) snprintf(asked, sizeof(asked), "%.*s", (int)(lae - la), la);
        if (lv && lve) snprintf(live, sizeof(live), "%.*s", (int)(lve - lv), lv);
        okd(count_in(d, "{\"n\":\"shadowmountplus.elf\"") == 1 && count_in(d, "{\"n\":\"kstuff.elf\"") == 1 &&
           count_in(d, "{\"n\":\"ftpsrv.elf\"") == 1 && count_in(d, "{\"n\":\"ps4mount.elf\"") == 0 &&
           file_holds("ps4mount.elf", HEX_B_P4M),
           "14.42: have[] lists each payload's file once, of the rows for this firmware - never the 13.60 build a boot on "
           "13.60 left in our folder (ps4mount.elf)", d ? d : "(no reply)");
        okd(count_in(asked, "\"shadowmountplus\"") == 1 && count_in(asked, "\"kstuff\"") == 1 && count_in(asked, "\"ftpsrv\"") == 1 &&
           count_in(asked, "\"ps4mount\"") == 1 && count_in(live, "\"ps4mount.elf\"") == 1,
           "14.42: live_asked names each payload once, PS4Mount among them - its port says it runs, whichever build runs", asked);
        free(d);
    } else if (!strcmp(sc, "L13")) {                    /* step 4 of naming a copy: the rows for this firmware */
        char v[64]; const char *vf = "";
        pb_version_of("nanodns", SHA_F_DNS14, v, sizeof(v), &vf);
        int unnamed = !v[0];
        g_fw = 1442;
        pb_version_of("nanodns", SHA_F_DNS14, v, sizeof(v), &vf);
        ok(unnamed && !strcmp(v, "0.4a-14") && !strcmp(vf, "bundle"),
           "pb_version_of: bytes only a 14.xx row carries, that nothing else names, are named by no row on 13.60 - as "
           "4.0.1 named them - and by that row on 14.42 (step 4 reads the rows for this firmware)");
    } else if (!strcmp(sc, "L14")) {                    /* 14.42: the console's own download of a build for 6.00-13.60 */
        g_fw = 1442;
        char rel[900], sp[900], msg[160] = {0};
        snprintf(rel, sizeof(rel), "%s/data/rel-lowfw.elf", ROOTDIR); put_hex(rel, HEX_F_LOW);
        slot_path("lowfw", "lowfw.elf", sp, sizeof(sp));
        pthread_mutex_lock(&g_job_mtx);
        memset(&g_job, 0, sizeof(g_job));
        g_job.id = 40; g_job.state = JOB_DOWNLOAD; g_job.fetch_only = 1; g_job.apply = 1;
        snprintf(g_job.url, sizeof(g_job.url), "file:%s", rel);
        snprintf(g_job.path, sizeof(g_job.path), "%s/lowfw.elf.part", PB_DIR);
        snprintf(g_job.final, sizeof(g_job.final), "%s/lowfw.elf", PB_DIR);
        snprintf(g_job.tag, sizeof(g_job.tag), "1.0");
        snprintf(g_job.pm_file, sizeof(g_job.pm_file), "lowfw.elf");
        snprintf(g_job.purpose, sizeof(g_job.purpose), "file");
        snprintf(g_job.item, sizeof(g_job.item), "lowfw");
        snprintf(g_job.name, sizeof(g_job.name), "lowfw.elf");
        pthread_mutex_unlock(&g_job_mtx);
        dl_worker(NULL);
        pthread_mutex_lock(&g_job_mtx);
        for (int i = 0; i < g_job.nsteps; i++)
            if (!strcmp(g_job.steps[i].k, "stage")) snprintf(msg, sizeof(msg), "%s", g_job.steps[i].msg);
        pthread_mutex_unlock(&g_job_mtx);
        okd(g_job.state == JOB_DONE && !strcmp(g_job.outcome, "downloaded") && !strcmp(g_job.why, "other-firmware") &&
           job_step_is("stage", "skipped") && !strcmp(msg, "It is made for firmware 6.00-13.60 - this PS5 is on 14.42") &&
           !exists(sp) && file_holds("lowfw.elf", HEX_F_LOW),
           "14.42 fetch: a known build for 6.00-13.60 the console downloads itself stays in its own folder, never in a slot "
           "Payload Manager autoloads - the job ends downloaded, why other-firmware, its stage step skipped in the page's words",
           msg);
    } else if (!strcmp(sc, "L15")) {                    /* 14.50: a firmware no row of kstuff is for, nothing to start */
        g_fw = 1450;
        int l0 = g_loads;
        const char *r = route(get_payloads_load, "/api/payloads/load?name=kstuff.elf");
        okd(g_loads == l0 && has(g_status, "409") && has(r, "\"error\":\"other-firmware\"") && has(r, "\"why\":\"phb_fw_none\"") &&
           has(r, "There is no build for firmware 14.50 yet"),
           "14.50 Run: a payload with two rows, neither for this firmware, says there is no build for it yet (phb_fw_none)", r);
    }
#endif
    else {
        printf("no such scenario: %s\n", sc);
        return 2;
    }
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


def blob_lines():
    out = []
    for k, v in NEW_BLOBS.items():
        out.append('static const char *HEX_%s = "%s";' % (k, v.hex()))
        out.append('#define SHA_%s "%s"' % (k, hashlib.sha256(v).hexdigest()))
    c = zlib.compressobj(9, zlib.DEFLATED, -15, 9)
    out.append('static const char *HEX_F_SMP14Z = "%s";' % (c.compress(NEW_BLOBS["F_SMP14"]) + c.flush()).hex())
    return "\n".join(out) + "\n"


def fw_prelude(server_text):
    """tools/test_pldmgr_c.py's prelude2, in 4.0.2's shapes: pb_entry_t with its firmware, room for eight rows, the
    versions table with a firmware per row, PAYLOAD_KNOWN_FW, and the console's firmware as a test sets it - with
    pl_band_fits and pl_fw_refuses lifted out of `server_text`. (None, why) when a part is not where it is read."""
    p = T.prelude2()
    lines = server_text.split("\n")
    pure = []
    for fn in ("pl_band_fits", "pl_fw_refuses"):
        t = defn(lines, fn)
        if t is None:
            return None, "%s was not found in server.c" % fn
        pure.append(t)
    edits = (
        ("typedef struct { const char *name; const char *filename; int port; int autostart; int udp;\n"
         "                 const unsigned char *data; const unsigned char *end; int packed; } pb_entry_t;",
         "typedef struct { const char *name; const char *filename; int port; int autostart; int udp;\n"
         "                 const unsigned char *data; const unsigned char *end; int packed; int fw_lo; int fw_hi; } pb_entry_t;\n"
         "#define PB_ENTRY_FW 1"),
        ("static unsigned char g_blob[5][128];\nstatic pb_entry_t PAYLOAD_BUNDLE[5];\n#define PAYLOAD_BUNDLE_COUNT 5",
         "static unsigned char g_blob[10][128];\nstatic pb_entry_t PAYLOAD_BUNDLE[10];\nstatic int g_nb = 5;\n"
         "#define PAYLOAD_BUNDLE_COUNT g_nb"),
        ('  { "carried", SHA_CAR_OLD, "0.4", "" },', FW_KNOWN_ROWS),
    )
    for a, b in edits:
        if p.count(a) != 1:
            return None, "the payload-facts prelude changed - %r is not where this test reads it" % a[:60]
        p = p.replace(a, b)
    m = re.search(r"static const struct \{ const char \*file; const char \*version; const char \*sha256; \} "
                  r"PAYLOAD_VERSIONS\[\] = \{.*?\n\};\n#define PAYLOAD_VERSIONS_COUNT [^\n]*\n", p, re.S)
    if not m:
        return None, "the payload-facts prelude's PAYLOAD_VERSIONS is not where this test reads it"
    p = p[:m.start()] + FW_TABLES + p[m.end():]
    return blob_lines() + p + FW_EXTRA.replace("@@PURE@@", "\n\n".join(pure)), ""


def program(server_text, fw):
    """(C source, "") of the boot and Run program over `server_text` - with the 4.0.2 prelude when `fw`, with
    tools/test_pldmgr_c.py's own (4.0.1's shapes) when not - or (None, why)."""
    lines = server_text.split("\n")
    body2, why = T.program2(server_text, lines)
    if body2 is None:
        return None, why
    load2, why = T.load_route(server_text)
    if load2 is None:
        return None, why
    if fw:
        pre, why = fw_prelude(server_text)
        if pre is None:
            return None, why
    else:
        pre = blob_lines() + T.prelude2()
    helpers = T.DRIVER2.split(T.HELPERS_END7)[0]
    return T.PRELUDE + pre + "\n" + body2 + "\n" + load2 + "\n" + helpers + DRIVER, ""


def run_scenarios(prog, scenarios, tag):
    """Compile `prog` once and run each scenario in a root of its own: {scenario: (rc, output)}."""
    if not shutil.which("wsl"):
        return None
    work = tempfile.mkdtemp(prefix="pms-fwc-%s-" % tag)
    try:
        root = os.path.join(work, "root")
        os.makedirs(root)
        for h in ("pms_keep.h", "pms_note.h", "pms_fw.h", "pms_ftype.h"):
            if os.path.isfile(os.path.join(SHARED, h)):
                shutil.copyfile(os.path.join(SHARED, h), os.path.join(work, h))
        io.open(os.path.join(work, "p.c"), "w", encoding="utf-8", newline="\n").write(prog)
        wr, wc = T.wsl_path(root), T.wsl_path(os.path.join(work, "p.c"))
        exe = "/tmp/pms-fwc-%s-%d" % (tag, os.getpid())
        lines = ['cc -O1 -w -pthread -I "%s" -I "%s" -DROOTDIR=\'"%s"\' -o %s "%s" || { echo "@@CC"; exit 3; }'
                 % (T.wsl_path(work), T.wsl_path(SHARED), wr, exe, wc)]
        for s in scenarios:
            lines.append('rm -rf "%s/data"; mkdir -p "%s/data"; echo "@@BEGIN %s"; timeout 120 %s %s; echo "@@RC $?"'
                         % (wr, wr, s, exe, s))
        lines.append("rm -f %s" % exe)
        r = subprocess.run(["wsl", "-e", "bash", "-lc", "\n".join(lines)], capture_output=True, text=True, timeout=1800)
        out = (r.stdout or "") + (r.stderr or "")
        if "@@CC" in out:
            return {"@@CC": (3, out[-4000:])}
        res = {}
        for part in out.split("@@BEGIN ")[1:]:
            name, _, rest = part.partition("\n")
            m = re.search(r"@@RC (\d+)", rest)
            res[name.strip()] = (int(m.group(1)) if m else -1, rest[:m.start()] if m else rest)
        return res
    finally:
        shutil.rmtree(work, ignore_errors=True)


EQ = ("E1", "E2", "E3", "E4")
FW_ONLY = ("P", "F1", "F2", "F3", "F4", "F5", "L1", "L1b", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "L9",
           "L10", "L11", "L12", "L13", "L14", "L15")


# --------------------------------------------------------------------------------------------- #
# the shipped build turns the firmware code on                                                   #
# --------------------------------------------------------------------------------------------- #
AWARE_IF = "#if defined(PB_ENTRY_FW) && defined(PAYLOAD_VERSIONS_FW) && defined(PAYLOAD_KNOWN_FW_COUNT)"
AWARE_KEEP = ('"payload_bundle.h"', '"../../shared/pms_keep.h"', '"payload_versions.h"', '"../../shared/pms_fw.h"')


def aware_check(server_text):
    """EVERY FIRMWARE DECISION STANDS BEHIND PL_FW_AWARE, and this suite's own program defines it itself - so here
    server.c's head, every line up to the end of its PL_FW_AWARE block, goes through the C preprocessor with the real
    payload_bundle.h and payload_versions.h (the system and SDK includes left out, the four headers that block reads
    kept where server.c has them). An include moved below the block would ship an ELF that says no firmware, refuses
    nothing and writes every row, with every other check here green."""
    what = ("the shipped build turns its firmware code on: server.c's own head, through the preprocessor with the "
            "real headers, defines PL_FW_AWARE")
    a = server_text.find(AWARE_IF)
    b = server_text.find("#endif", a) if a >= 0 else -1
    if a < 0 or b < 0:
        ok(False, what, "the PL_FW_AWARE block was not found in server.c")
        return
    head = []
    for ln in server_text[:b + len("#endif")].split("\n"):
        s = ln.strip()
        if s.startswith("#include") and not any(h in s for h in AWARE_KEEP):
            continue
        head.append(ln)
    src = "\n".join(head) + "\n#ifdef PL_FW_AWARE\nint pms_fw_aware_on = PL_FW_AWARE;\n#endif\n"
    if not shutil.which("wsl"):
        print("  aware: SKIP - no WSL here")
        return
    work = tempfile.mkdtemp(prefix="pms-fwc-aware-")
    try:
        f = os.path.join(work, "head.c")
        io.open(f, "w", encoding="utf-8", newline="\n").write(src)
        onc = os.path.join(ROOT, "ps5-app", "onconsole")
        r = subprocess.run(["wsl", "-e", "bash", "-lc", 'cc -E -P -I "%s" "%s"' % (T.wsl_path(onc), T.wsl_path(f))],
                           capture_output=True, text=True, timeout=300)
        out = (r.stdout or "") + (r.stderr or "")
        ok(r.returncode == 0 and "int pms_fw_aware_on = 1;" in out, what, out[-800:])
    finally:
        shutil.rmtree(work, ignore_errors=True)


_OLD = {}


def c_checks(server_text, old_text, only=None):
    """The C half: the 13.60 boots against 4.0.1's own server.c, then everything on firmware. `only`: the scenarios to
    run (a perturbation's); 4.0.1's program runs once per process."""
    scen = tuple(x for x in EQ + FW_ONLY if only is None or x in only)
    prog, why = program(server_text, True)
    if prog is None:
        ok(False, "the 4.0.2 program could not be built from server.c", why)
        return
    new = run_scenarios(prog, scen, "new")
    if new is None:
        print("  C: SKIP - no WSL here, the console programs were not run")
        return
    if "@@CC" in new:
        ok(False, "the 4.0.2 program compiles", new["@@CC"][1])
        return
    old_label = "4.0.1's own server.c (git %s)" % OLD_COMMIT
    if old_text is None:
        old_text, old_label = server_text, "this server.c with 4.0.1's bundle (no git here)"
    if "res" not in _OLD:
        oprog, why = program(old_text, False)
        old = run_scenarios(oprog, EQ, "old") if oprog else None
        if not old or "@@CC" in old:
            ok(False, "the 4.0.1 program compiles", why or (old or {}).get("@@CC"))
            old = {}
        _OLD["res"] = old
    old = _OLD["res"]
    for s in (x for x in EQ if x in scen):
        a = [ln for ln in (new.get(s, (0, ""))[1]).splitlines() if ln.startswith("STATE ")]
        b = [ln for ln in (old.get(s, (0, ""))[1]).splitlines() if ln.startswith("STATE ")]
        ok(a and a == b, "13.60 boot (%s): the files, their bytes and notes, the slots, what was started and the boot "
                         "log are exactly 4.0.1's - %s" % (s, old_label), "\n      new: %s\n      old: %s" % (a, b))
    for s in (x for x in FW_ONLY if x in scen):
        rc, out = new.get(s, (-1, "not run"))
        bad = [ln for ln in out.splitlines() if ln.startswith("FAIL")]
        for ln in bad:
            ok(False, ln[6:].strip())
        if rc != 0 and not bad:
            ok(False, "scenario %s ended with %d" % (s, rc), out[-1500:])
        else:
            CHECKS[0] += 1
    print("  C: %d scenario(s) on the 4.0.2 program, %d boot(s) compared with %s"
          % (len(scen), len([x for x in EQ if x in scen]), old_label))


def old_server():
    try:
        r = subprocess.run(["git", "-C", ROOT, "show", "%s:ps5-app/onconsole/server.c" % OLD_COMMIT],
                           capture_output=True, timeout=120)
        return r.stdout.decode("utf-8", "replace") if r.returncode == 0 and r.stdout else None
    except Exception:
        return None


# --------------------------------------------------------------------------------------------- #
# --perturb                                                                                      #
# --------------------------------------------------------------------------------------------- #
C_EDITS = [
    ("payload_bootstrap keeps every row", "        here[i] = pb_row_fits(e);", "        here[i] = 1;",
     ["13.60 boot (E1)", "14.42 boot: autostart starts the 14.xx builds only"]),
    ("pb_keep_row writes a row for another firmware when asked",
     "    if (!pb_row_fits(e)) {\n        snprintf(word, wsz, \"other-firmware\");", "    if (0) {\n        snprintf(word, wsz, \"other-firmware\");",
     ["14.42: the keep rule itself writes no row for another firmware"]),
    ("the launch loop asks no firmware", "        if (port <= 0 || !here[i]) continue;", "        if (port <= 0) continue;",
     ["14.42 boot: autostart starts the 14.xx builds only", "13.60 boot (E1)"]),
    ("pb_keep_row keeps a build for another firmware",
     "    if (file_sha[0] && pl_sha_other_fw(file_sha, NULL, 0)) {", "    if (0) {",
     ["14.42 boot: a 13.60 build our folder holds"]),
    ("pb_keep_row adopts a slot holding a build for another firmware",
     "    if (slot_sha[0] && pl_sha_other_fw(slot_sha, NULL, 0)) {", "    if (0) {",
     ["14.42 boot: a slot holding a newer build for 13.60 is never adopted"]),
    ("pb_row_fits says every row fits", "    return e && pl_band_fits(e->fw_lo, e->fw_hi, pl_fw());", "    return 1;",
     ["14.42 boot: each payload gets the build for 14.xx", "13.60 boot (E1)"]),
    ("the load route starts a row for another firmware",
     "            if (!pb_row_fits(e)) {\n                if (!fw_misses++)", "            if (0) {\n                if (!fw_misses++)",
     ["14.42 Run: a payload with a row for 13.60 alone is refused"]),
    ("the load route does not put this row's bytes over a build for another firmware",
     "                    (void)pb_keep_row(e, 0, kps, kw, sizeof(kw), kt, sizeof(kt));", "                    (void)kps;",
     ["14.42 Run: a 13.60 kstuff left in our folder"]),
    ("pl_load_guarded starts a slot holding a build for another firmware",
     "!pms_sha_eq(s1, s2) && !pl_sha_other_fw(s2, NULL, 0)) {", "!pms_sha_eq(s1, s2)) {",
     ["14.42 Run: a slot holding a newer build for 13.60 is never started"]),
    ("pl_load_guarded reads PB_ERR_OTHER_FW as could not stage",
     "        } else if (rc == PB_ERR_OTHER_FW) {           /* (4.0.2) our copy is made for another firmware */",
     "        } else if (0) {", ["13.60 Run: a 14.xx build delivered into our folder is refused"]),
    ("the downloaded copy for another firmware is not passed over",
     "if (fp_sha_now(dsrc, dsha) && pl_sha_other_fw(dsha, NULL, 0)) continue;", "(void)dsha;",
     ["14.42 Run: a taken copy for 13.60 is passed over"]),
    ("pl_load_slot starts a slot copy for another firmware",
     "        if (sha[0] && pl_sha_other_fw(sha, rng, sizeof(rng))) {\n            pl_send_fw_refusal(fd, stem, rng, 0);\n            return 1;",
     "        if (0) {\n            pl_send_fw_refusal(fd, stem, rng, 0);\n            return 1;",
     ["14.42 Run: a copy only Payload Manager has, made for another firmware, is refused"]),
    ("the place route reads PB_ERR_OTHER_FW as could not stage",
     "    if (src_rc == PB_ERR_OTHER_FW) {\n        /* A BUILD MADE FOR ANOTHER FIRMWARE IS NOT PLACED",
     "    if (0) {\n        /* A BUILD MADE FOR ANOTHER FIRMWARE IS NOT PLACED",
     ["13.60 place: a build for 14.xx only is refused whole"]),
    ("the apply route's refusal dropped",
     "            if (pl_sha_other_fw(fsha, rng, sizeof(rng))) {\n                pthread_mutex_unlock(&g_stage_lock);",
     "            if (0) {\n                pthread_mutex_unlock(&g_stage_lock);",
     ["14.42 apply: a 13.60 build is refused before anything is recorded"]),
    ("the choke point's refusal dropped",
     "        if (fsha[0] && pl_sha_other_fw(fsha, rng, sizeof(rng))) {", "        if (0) {",
     ["14.42 stage: every slot writer is refused a build for another firmware"]),
    ("pl_fw_refuses refuses every lower end", "    if (fw > 1360) return 1;", "    return 1;",
     ["pl_fw_refuses:"]),
    ("pl_band_fits takes an unknown firmware into a band", "    if (fw < 100 || fw > 9999) return 0;\n    return (!lo",
     "    if (0) return 0;\n    return (!lo", ["pl_band_fits:"]),
    ("/api/payloads without fw", '            pl_kv_str(&o, "fw", fwv);', "            (void)fwv;",
     ["/api/payloads says this console's firmware"]),
    ("bundled counts every row", "nbundled += pb_row_fits(&PAYLOAD_BUNDLE[i]) ? 1 : 0;", "nbundled += 1;",
     ["/api/payloads says this console's firmware"]),
    ("a row packed for size read as one published nowhere", "    in.only_copy = e->packed == 1;",
     "    in.only_copy = e->packed;", ["14.42 boot: a build packed for size is unpacked"]),
    ("bundle_version_of reads the first row of a name",
     "        if (pl_band_fits(PAYLOAD_VERSIONS[i].fw_lo, PAYLOAD_VERSIONS[i].fw_hi, pl_fw()))\n#endif",
     "        if (1)\n#endif", ["14.42 boot: each payload gets the build for 14.xx"]),
    ("pl_load_refused forgets other-firmware",
     '    if (why && !strcmp(why, "other-firmware")) {      /* (4.0.2) `other`: the range the copy is made for */',
     '    if (0) {      /* (4.0.2) `other`: the range the copy is made for */',
     ["14.42 Run: a copy it took of a payload this build does not carry"]),
    ("the load route refuses by its rows before the user's copy is looked at (the early return back)",
     "        /* NOT BUNDLED - BUT THE CONSOLE MAY HAVE DOWNLOADED IT. Before this, a payload fetched",
     "        if (fw_misses) { pl_send_fw_refusal(fd, wstem, fw_miss, fw_misses > 1); return; }\n"
     "        /* NOT BUNDLED - BUT THE CONSOLE MAY HAVE DOWNLOADED IT. Before this, a payload fetched",
     ["14.42 Run: a payload whose only row is for 13.60"]),
    ("pl_known_range gives a bundle row's own bytes no range",
     "        if ((PAYLOAD_VERSIONS[i].fw_lo || PAYLOAD_VERSIONS[i].fw_hi) && pms_sha_eq(PAYLOAD_VERSIONS[i].sha256, sha)) {",
     "        if (0) {", ["14.42 Run: ...but a slot holding that 13.60 row's own bytes",
                         "14.42 stage: ...and those bytes never reach a slot either"]),
    ("the load route says it does not have a payload whose rows are all for another firmware",
     "        if (fw_misses) {\n            /* (4.0.2) no copy at all", "        if (0) {\n            /* (4.0.2) no copy at all",
     ["14.42 Run: with no copy at all", "14.42 Run: a payload with a row for 13.60 alone is refused"]),
    ("two rows missed read as one",
     "pl_send_fw_refusal(fd, wstem, fw_miss, fw_misses > 1);", "pl_send_fw_refusal(fd, wstem, fw_miss, 0);",
     ["14.50 Run: a payload with two rows"]),
    ("have[] lists every row",
     "        if (!pb_row_fits(&PAYLOAD_BUNDLE[i])) continue;\n        snprintf(fp, sizeof(fp), \"%s/%s\", PB_DIR, PAYLOAD_BUNDLE[i].filename);",
     "        snprintf(fp, sizeof(fp), \"%s/%s\", PB_DIR, PAYLOAD_BUNDLE[i].filename);",
     ["14.42: have[] lists each payload's file once"]),
    ("the live loop asks every row", "        if (!pb_row_first(i)) continue;\n        pm_stem(e->filename, st, sizeof(st));",
     "        pm_stem(e->filename, st, sizeof(st));", ["14.42: live_asked names each payload once"]),
    ("the live loop asks only the rows for this firmware",
     "        if (!pb_row_first(i)) continue;\n        pm_stem(e->filename, st, sizeof(st));",
     "        if (!pb_row_fits(e)) continue;\n        pm_stem(e->filename, st, sizeof(st));",
     ["14.42: live_asked names each payload once"]),
    ("running evidence asks only the rows for this firmware", "        if (e->port <= 0 || !pb_row_first(i)) continue;",
     "        if (e->port <= 0 || !pb_row_fits(e)) continue;", ["running: PS4Mount's port is evidence on 14.42"]),
    ("running evidence asks a payload's port once per row", "        if (e->port <= 0 || !pb_row_first(i)) continue;",
     "        if (e->port <= 0) continue;", ["running: PS4Mount's port is evidence on 14.42"]),
    ("pb_version_of_ex step 4 reads every row",
     "        if (!pl_band_fits(PAYLOAD_VERSIONS[i].fw_lo, PAYLOAD_VERSIONS[i].fw_hi, pl_fw())) continue;\n#endif\n"
     "        pm_stem(PAYLOAD_VERSIONS[i].file, bs, sizeof(bs));\n        if (strcmp(bs, stem)) continue;",
     "#endif\n        pm_stem(PAYLOAD_VERSIONS[i].file, bs, sizeof(bs));\n        if (strcmp(bs, stem)) continue;",
     ["pb_version_of: bytes only a 14.xx row carries"]),
    ("dl_worker reads PB_ERR_OTHER_FW as a stage that failed", "            } else if (src_rc == PB_ERR_OTHER_FW) {",
     "            } else if (0) {", ["14.42 fetch: a known build for 6.00-13.60"]),
]
# THE SHIPPED BUILD'S SWITCH (aware_check): each a function of server.c's text
AWARE_EDITS = [
    ("payload_bundle.h included below the PL_FW_AWARE block",
     lambda t: t.replace('#include "payload_bundle.h"\n', "", 1).replace(
         '#include "tile_bundle.h"', '#include "payload_bundle.h"\n#include "tile_bundle.h"', 1),
     ["the shipped build turns its firmware code on"]),
    ("payload_versions.h included below the PL_FW_AWARE block",
     lambda t: t.replace('#include "payload_versions.h"\n', "", 1).replace(
         '#include "tile_bundle.h"', '#include "payload_versions.h"\n#include "tile_bundle.h"', 1),
     ["the shipped build turns its firmware code on"]),
]
# the scenarios each C perturbation's checks are in (None: all)
SCEN_OF = {
    "payload_bootstrap keeps every row": ("E1", "F1"),
    "pb_keep_row writes a row for another firmware when asked": ("F1",),
    "the launch loop asks no firmware": ("E1", "F1"),
    "pb_keep_row keeps a build for another firmware": ("F2",),
    "pb_keep_row adopts a slot holding a build for another firmware": ("F3",),
    "pb_row_fits says every row fits": ("E1", "F1"),
    "the load route starts a row for another firmware": ("L1",),
    "the load route does not put this row's bytes over a build for another firmware": ("L2",),
    "pl_load_guarded starts a slot holding a build for another firmware": ("L3",),
    "pl_load_guarded reads PB_ERR_OTHER_FW as could not stage": ("L4",),
    "the downloaded copy for another firmware is not passed over": ("L5",),
    "pl_load_slot starts a slot copy for another firmware": ("L6",),
    "the place route reads PB_ERR_OTHER_FW as could not stage": ("L7",),
    "the apply route's refusal dropped": ("L8",),
    "the choke point's refusal dropped": ("L9",),
    "pl_fw_refuses refuses every lower end": ("P",),
    "pl_band_fits takes an unknown firmware into a band": ("P",),
    "/api/payloads without fw": ("L1",),
    "bundled counts every row": ("L1",),
    "a row packed for size read as one published nowhere": ("F5",),
    "bundle_version_of reads the first row of a name": ("F1",),
    "pl_load_refused forgets other-firmware": ("L10",),
    "the load route refuses by its rows before the user's copy is looked at (the early return back)": ("L11",),
    "pl_known_range gives a bundle row's own bytes no range": ("L11",),
    "the load route says it does not have a payload whose rows are all for another firmware": ("L1", "L11"),
    "two rows missed read as one": ("L15",),
    "have[] lists every row": ("L12",),
    "the live loop asks every row": ("L12",),
    "the live loop asks only the rows for this firmware": ("L12",),
    "running evidence asks only the rows for this firmware": ("L12",),
    "running evidence asks a payload's port once per row": ("L12",),
    "pb_version_of_ex step 4 reads every row": ("L13",),
    "dl_worker reads PB_ERR_OTHER_FW as a stage that failed": ("L14",),
}
SPB_EDITS = [
    ("check_bands lets two rows of one name meet", "                if a0 <= b1 and b0 <= a1:", "                if False:",
     ["sync: two rows of one name for one firmware are refused"]),
    ("check_bands lets a row reach past 13.60 for a build made for 13.60",
     "        if miss:\n            raise", "        if False:\n            raise",
     ["sync: a row that reaches 14.xx for a build made for 13.60 is refused"]),
    ("check_bands lets a PS5 row name no firmware",
     "        if not rng:\n            raise", "        if False:\n            raise",
     ["sync: a PS5 row that names no firmware is refused"]),
    ("main() copies a folder file over a pinned build",
     '            if pinned(plat, "payloads/" + name):\n                continue',
     '            if False:\n                continue', ["sync: a newer file in the folder replaces no pinned build"]),
    ("sync_pinned never compares", "            if have == want:\n                continue",
     "            if True:\n                continue",
     ["sync: --check fails when a carried build is not its pin"]),
    ("known_fw_rows writes nothing", "        if r:\n            out.append((h, r))", "        if False:\n            out.append((h, r))",
     ["sync: PAYLOAD_KNOWN_FW gives every known build its range"]),
]
BUNDLE_EDITS = [
    ("the 13.60 kstuff row made for 1.00-13.50",
     '"kstuff.elf",              0, 0, 0, pb_kstuff,   pb_kstuff_end,   0, 100, 1360 }',
     '"kstuff.elf",              0, 0, 0, pb_kstuff,   pb_kstuff_end,   0, 100, 1350 }',
     ["sync: on 13.60 and below the PS5 reads the table 4.0.4 carries"]),
]
# (4.0.3) A PS5 BUILD THAT CARRIES THE LEONIDA MENU AGAIN: its 4.0.2 row and incbin back in a copy of the bundle
# header AND the sync tool's exe-only rule answering "no entry says so" - with the header alone the tool refuses the copy
# (check_bundle: the catalogue says the exe alone carries it) and no table is made, which proves nothing about the check.
BUNDLE_SPB_EDITS = [
    ("the Leonida Menu carried in the PS5 build again",
     [('PB_INCBIN(pb_leonida_lang, "payloads/leonida/language.json")',
       'PB_INCBIN(pb_leonida,      "payloads/leonidaloader.elf")\nPB_INCBIN(pb_leonida_lang, "payloads/leonida/language.json")'),
      ("  /* (4.0.0 to 4.0.2 had the Leonida Menu's row here; from 4.0.3 the exe carries the menu - see its PAYLOAD_BESIDE "
       "rows.) */\n",
       '  { "leonidaloader", "leonidaloader.elf",     0, 0, 0, pb_leonida,  pb_leonida_end, 0, 100, 1360 },\n'),
      ("#define PAYLOAD_BUNDLE_COUNT 13\n", "#define PAYLOAD_BUNDLE_COUNT 14\n")],
     [('    return isinstance(inside, dict) and inside.get(plat) == "exe"\n', "    return False\n")],
     ["sync: no PS5 row names a Leonida Menu build on any firmware",
      "sync: on 13.60 and below the PS5 reads the table 4.0.4 carries"]),
]


def reds(names, before):
    """Did every check whose name starts with one of `names` go red (in FAILS after `before`)?"""
    now = FAILS[before:]
    return [n for n in names if not any(f.startswith(n) for f in now)]


def perturb(server_text, old_text, spb_text):
    missing = []
    for what, a, b, names in C_EDITS:
        if server_text.count(a) != 1:
            missing.append("%s: the line to break is not in server.c once (%d)" % (what, server_text.count(a)))
            continue
        before = len(FAILS)
        print("  perturb (C): %s" % what)
        c_checks(server_text.replace(a, b), old_text, SCEN_OF.get(what))
        stay = reds(names, before)
        del FAILS[before:]
        if stay:
            missing.append("%s: stayed green - %s" % (what, stay))
    for what, fn, names in AWARE_EDITS:
        moved = fn(server_text)
        if moved == server_text:
            missing.append("%s: the include to move is not in server.c" % what)
            continue
        before = len(FAILS)
        print("  perturb (head): %s" % what)
        aware_check(moved)
        stay = reds(names, before)
        del FAILS[before:]
        if stay:
            missing.append("%s: stayed green - %s" % (what, stay))
    for what, a, b, names in SPB_EDITS:
        if spb_text.count(a) != 1:
            missing.append("%s: the line to break is not in sync_payload_bins.py once (%d)" % (what, spb_text.count(a)))
            continue
        before = len(FAILS)
        print("  perturb (sync): %s" % what)
        sync_checks(spb_text.replace(a, b))
        stay = reds(names, before)
        del FAILS[before:]
        if stay:
            missing.append("%s: stayed green - %s" % (what, stay))
    real = io.open(BUNDLE_H, encoding="utf-8").read()
    for what, a, b, names in BUNDLE_EDITS:
        if real.count(a) != 1:
            missing.append("%s: the line to break is not in payload_bundle.h once" % what)
            continue
        before = len(FAILS)
        print("  perturb (bundle): %s" % what)
        sync_checks(spb_text, real.replace(a, b))
        stay = reds(names, before)
        del FAILS[before:]
        if stay:
            missing.append("%s: stayed green - %s" % (what, stay))
    for what, bpairs, spairs, names in BUNDLE_SPB_EDITS:
        miss = [a for a, _b in bpairs if real.count(a) != 1] + [a for a, _b in spairs if spb_text.count(a) != 1]
        if miss:
            missing.append("%s: a line to break is not in payload_bundle.h or sync_payload_bins.py once: %r"
                           % (what, miss[0][:60]))
            continue
        bt, st = real, spb_text
        for a, b in bpairs:
            bt = bt.replace(a, b)
        for a, b in spairs:
            st = st.replace(a, b)
        before = len(FAILS)
        print("  perturb (bundle+sync): %s" % what)
        sync_checks(st, bt)
        stay = reds(names, before)
        del FAILS[before:]
        if stay:
            missing.append("%s: stayed green - %s" % (what, stay))
    return missing


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    server_text = io.open(SERVER_C, encoding="utf-8", errors="replace").read()
    spb_text = io.open(SPB_PY, encoding="utf-8").read()
    old_text = old_server()
    print("== sync: the generated tables, the bands and the pins")
    sync_checks(spb_text)
    print("== the shipped build turns the firmware code on (server.c's head, through the preprocessor)")
    aware_check(server_text)
    print("== C: the boot, Run, place, apply and stage on firmware")
    c_checks(server_text, old_text)
    if "--perturb" in argv:
        print("== perturbations (each must go red)")
        missing = perturb(server_text, old_text, spb_text)
        for m in missing:
            ok(False, "perturbation: " + m)
        print("  %d perturbation(s) run" % (len(C_EDITS) + len(AWARE_EDITS) + len(SPB_EDITS) + len(BUNDLE_EDITS)
                                             + len(BUNDLE_SPB_EDITS)))
    if FAILS:
        print("test_fw_console_c: FAIL (%d of %d)" % (len(FAILS), CHECKS[0]))
        return 1
    print("test_fw_console_c: OK (%d checks)" % CHECKS[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
