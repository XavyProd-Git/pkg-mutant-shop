# -*- coding: utf-8 -*-
"""Gate: a PACKAGED app keeps the versions it proves.

WHAT WAS WRONG. Some payloads write no version anywhere - ShadowMountPlus, ftpsrv, nanodns - so the
app names them by proving their bytes ARE a release's asset and recording that by sha256. A source
checkout records it in assets/payloads/known-versions.json. A packaged exe recorded it inside its
own temporary extraction (deleted on exit) and only ever read the table its build carried. So after
the app updated ShadowMountPlus to 1.7beta6-fix2, the update check answered `have: ""` - and a
blank cannot be compared, so 1.7beta7 was never offered.

This runs the real module as a packaged build sees itself (sys.frozen, sys._MEIPASS), in temporary
folders, and writes nothing into the repository. It also reads companion/server.py's main(),
because half of the fix is WHEN the app names the folder: before its first scan caches the
catalogue.

    python tools/test_known_versions.py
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
sys.path.insert(0, os.path.join(ROOT, "companion"))
os.environ.setdefault("PMS_TEST_MODE", "1")

fails = []
n = 0


def ok(cond, what, detail=""):
    global n
    n += 1
    if not cond:
        fails.append("%s%s" % (what, (" - " + str(detail)) if detail else ""))


def sha_of(b):
    return hashlib.sha256(b).hexdigest()


def elf(mark, size=6000):
    # (a header the app takes for a payload: 64-bit x86-64, no segments - payloads.elf_fault)
    body = b"\x7fELF\x02\x01\x01" + b"\x00" * 9 + b"\x03\x00\x3e\x00" + b"\x00" * 44 + mark.encode() + b"\x00"
    return body + bytes(bytearray((i * 11) & 0xFF for i in range(max(0, size - len(body)))))


def write_json(path, doc):
    with io.open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f)


def run(P, work, kv_real, raw_before):                                      # noqa: C901
    meipass = os.path.join(work, "meipass")
    appdir = os.path.join(work, "app")
    os.makedirs(os.path.join(meipass, "payload-versions"))
    os.makedirs(appdir)
    A = "a" * 64
    B = "b" * 64
    bundled_path = os.path.join(meipass, "payload-versions", "known-versions.json")
    write_json(bundled_path, {"versions": {A: {"version": "1.0", "from": "x/a", "asset": "a.elf"}}})
    learned = os.path.join(appdir, "known-versions.json")

    # ---- 1. nowhere to keep it: says so, writes nothing ----------------------------------------
    P.set_versions_dir(None)
    g = P._kv_gen[0]
    cwd_kv = os.path.join(os.getcwd(), "known-versions.json")
    cwd_had = os.path.exists(cwd_kv)
    ok(P.remember_version({"sha256": B}, "0.4", "drakmor/nanoDNS", "nanodns.elf") is False,
       "with no folder named, a packaged app reports that it kept nothing")
    ok(P._kv_gen[0] == g, "...learns nothing", (g, P._kv_gen[0]))
    ok(os.path.exists(cwd_kv) == cwd_had and io.open(kv_real, "rb").read() == raw_before,
       "...and writes neither beside itself nor into the repository")
    ok(P.known_versions() == {A: {"version": "1.0", "from": "x/a", "asset": "a.elf"}},
       "...and still reads the table its build carries", P.known_versions())

    # ---- 2. the folder beside the config --------------------------------------------------------
    g = P._kv_gen[0]
    P.set_versions_dir(appdir)
    ok(P._kv_gen[0] == g + 1, "naming the folder moves the catalogue's signature", (g, P._kv_gen[0]))
    P.set_versions_dir(appdir)
    ok(P._kv_gen[0] == g + 1, "...naming the same folder again does not")
    g0 = P._kv_gen[0]
    ok(P.remember_version({"sha256": B}, "0.4", "drakmor/nanoDNS", "nanodns.elf") is True,
       "a version proven by a packaged app is kept")
    doc = json.load(io.open(learned, encoding="utf-8")) if os.path.isfile(learned) else {}
    ok((doc.get("versions") or {}).get(B, {}).get("version") == "0.4",
       "...beside the config, in its own known-versions.json", doc)
    ok(isinstance(doc.get("_README"), list) and doc["_README"],
       "...which says what it is to anyone who opens it")
    kv = P.known_versions()
    ok(kv.get(B, {}).get("version") == "0.4",
       "the next look names that payload's version", kv.get(B))
    ok(kv.get(A, {}).get("version") == "1.0", "...and the build's own table is still there", kv.get(A))
    ok(P._kv_gen[0] == g0 + 1, "learning something new moves the catalogue's signature",
       (g0, P._kv_gen[0]))
    ok(P.remember_version({"sha256": B}, "0.4", "drakmor/nanoDNS", "nanodns.elf") is True
       and P._kv_gen[0] == g0 + 1, "...and learning it again does not")

    # ---- 3. the build's answer wins for a file both know ---------------------------------------
    ok(P.remember_version({"sha256": A}, "9.9", "x/a", "a.elf") is False,
       "a proof that disagrees with the build's own table is not taken")
    ok(A not in (json.load(io.open(learned, encoding="utf-8")).get("versions") or {}),
       "...and is not written down")
    ok(P.known_versions()[A]["version"] == "1.0", "...so the build's version stands")
    ok(P.remember_version({"sha256": A}, "1.0", "x/a", "a.elf") is True,
       "one that agrees is simply already known")
    write_json(learned, {"versions": {A: {"version": "6.6"}, B: {"version": "0.4"}}})
    ok(P.known_versions()[A]["version"] == "1.0",
       "even a hand-edited file beside the exe cannot rename a file the build names")

    # ---- 4. a damaged file is a lost cache, not a broken app ------------------------------------
    # Unparseable, and parseable-but-not-a-table: the second kind used to raise inside the update
    # check, which calls this with no guard of its own.
    for label, content in (("unparseable", "{ not json"), ("null", "null"), ("a list", "[]"),
                           ("a string", '"x"'), ("versions as a list", '{"versions": ["x"]}')):
        with io.open(learned, "w", encoding="utf-8") as f:
            f.write(content)
        try:
            kv = P.known_versions()
            read_ok = kv == {A: {"version": "1.0", "from": "x/a", "asset": "a.elf"}}
        except Exception as e:                               # noqa: BLE001
            read_ok, kv = False, repr(e)
        ok(read_ok, "a file beside the exe that is %s falls back to the build's table" % label, kv)
        try:
            wrote = P.remember_version({"sha256": B}, "0.4", "drakmor/nanoDNS", "nanodns.elf")
        except Exception as e:                               # noqa: BLE001
            wrote = repr(e)
        ok(wrote is True and P.known_versions().get(B, {}).get("version") == "0.4",
           "...and the next proof writes a good one over it (%s)" % label, wrote)

    # ---- 5. a build whose own table did not unpack still has this PC's --------------------------
    os.rename(bundled_path, bundled_path + ".gone")
    try:
        ok(P.known_versions().get(B, {}).get("version") == "0.4",
           "with the build's own table missing, the versions this PC proved are still read")
    finally:
        os.rename(bundled_path + ".gone", bundled_path)

    # ---- 6. the catalogue the panel reads, end to end, in the order the app starts --------------
    # A payload that names no version, in a payload folder, read through live_catalog() - the
    # function every panel, scan and update check calls. The app's first scan builds and CACHES
    # it, so a folder named afterwards must still be seen.
    root = os.path.join(work, "Mutant")
    data = elf("nanodns build nobody has seen")
    dest = os.path.join(root, "Payloads", "PS4", "nanodns")
    os.makedirs(dest)
    with io.open(os.path.join(dest, "nanodns-ps4.elf"), "wb") as f:
        f.write(data)
    cfg = {"payloads": {"root": root}}
    web = os.path.join(ROOT, "web")

    def row(cat):
        return [i for i in (cat.get("items") or [])
                if i.get("id") == "nanodns" and i.get("platform") == "PS4"]

    def vers(rows):
        return [(i.get("version"), i.get("version_from")) for i in rows]

    # a restart: this PC proved 0.5 for that file in an earlier run...
    write_json(learned, {"versions": {sha_of(data): {"version": "0.5", "from": "drakmor/nanoDNS",
                                                     "asset": "nanodns-ps4.elf"}}})
    P.set_versions_dir(None)
    P._live["sig"], P._live["cat"] = None, None
    cat0, sig0 = P.live_catalog(cfg, web)
    ok(len(row(cat0)) == 1 and not row(cat0)[0].get("version"),
       "a catalogue built before the folder is named does not know the saved version",
       vers(row(cat0)))
    P.set_versions_dir(appdir)
    cat1, sig1 = P.live_catalog(cfg, web)
    ok(sig1 != sig0, "naming the folder afterwards rebuilds the cached catalogue", (sig0, sig1))
    ok(vers(row(cat1)) == [("0.5", "release")],
       "...which then names the version saved in the earlier run", vers(row(cat1)))

    # ...and a version proven during this run appears at once, with the folder unchanged
    os.remove(learned)
    P.set_versions_dir(None)
    P.set_versions_dir(appdir)
    cat2, sig2 = P.live_catalog(cfg, web)
    ok(len(row(cat2)) == 1 and row(cat2)[0].get("have") is not False
       and not row(cat2)[0].get("version"),
       "a payload no one has proven has no version yet", vers(row(cat2)))
    ok(P.remember_version({"sha256": sha_of(data)}, "0.5", "drakmor/nanoDNS",
                          "nanodns-ps4.elf") is True, "...until its bytes are proven to be 0.5")
    cat3, sig3 = P.live_catalog(cfg, web)
    ok(sig3 != sig2, "the catalogue's signature moves, so the panel repaints", (sig2, sig3))
    ok(vers(row(cat3)) == [("0.5", "release")],
       "...and the catalogue names 0.5, from the release", vers(row(cat3)))
    ok(P.newer_than("0.6", (row(cat3)[0].get("version") if row(cat3) else "")),
       "so a newer release is comparable - and offered")


def check_wiring():
    """The other half of the fix lives in server.py: main() names the folder before it scans."""
    src = io.open(os.path.join(ROOT, "companion", "server.py"), encoding="utf-8").read()
    m = re.search(r"(?ms)^def main\(\):\n(.*?)(?=^def |\Z)", src)
    body = m.group(1) if m else ""
    calls = [x.start() for x in re.finditer(
        r"payload_engine\.set_versions_dir\(os\.path\.dirname\(os\.path\.abspath\(CONFIG_PATH\)\)\)",
        body)]
    scan = re.search(r"^\s*library\.scan\(\)", body, re.M)
    ok(len(calls) == 1, "main() names the folder beside the config exactly once", len(calls))
    ok(bool(calls) and bool(scan) and calls[0] < scan.start(),
       "...before the first scan builds and caches the catalogue",
       (calls[:1], scan.start() if scan else None))
    ok(len(re.findall(r"set_versions_dir\(", src)) == 1,
       "...and nowhere else, so there is one answer to where they live")


def main():
    import payloads as P
    kv_real = os.path.join(ROOT, "assets", "payloads", "known-versions.json")
    # KEPT, NOT ONLY HASHED. The bug this suite exists for is a packaged app writing to the
    # repository's path - and under a simulated frozen build that path IS this repository. A
    # regression would put invented checksums into the table the next build ships, so the file is
    # put back as well as the run being failed - in `finally`, so an interrupted run does it too.
    raw_before = io.open(kv_real, "rb").read()
    work = tempfile.mkdtemp(prefix="pms-kv-")
    had_frozen = hasattr(sys, "frozen")
    old_frozen = getattr(sys, "frozen", None)
    old_meipass = getattr(sys, "_MEIPASS", None)
    sys.frozen = True
    sys._MEIPASS = os.path.join(work, "meipass")
    try:
        run(P, work, kv_real, raw_before)
    except Exception:
        import traceback
        fails.append("the suite stopped part-way:\n      "
                     + traceback.format_exc().strip().replace("\n", "\n      "))
    finally:
        if had_frozen:
            sys.frozen = old_frozen
        else:
            del sys.frozen
        if old_meipass is None:
            if hasattr(sys, "_MEIPASS"):
                del sys._MEIPASS
        else:
            sys._MEIPASS = old_meipass
        clean = io.open(kv_real, "rb").read() == raw_before
        if not clean:
            with io.open(kv_real, "wb") as f:
                f.write(raw_before)
        shutil.rmtree(work, ignore_errors=True)
    ok(clean, "the suite wrote nothing into the repository's own version record")
    check_wiring()
    if fails:
        print("test_known_versions: FAIL (%d of %d)" % (len(fails), n))
        for f in fails:
            print("  - " + f)
        return 1
    print("test_known_versions: OK (%d checks)" % n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
