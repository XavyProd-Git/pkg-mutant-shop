# -*- coding: utf-8 -*-
"""PS5 packages are read like PS4 ones: companion/pkg_meta.py, on SYNTHETIC packages.

Every package here is made by tools/fixtures/pkg_builder.py from the documented layouts - never a real
game's bytes - and written into a temporary folder that is removed at the end.

  header    read_header: every field of a CNT, a FIH and a LIH; a file, a read(offset, length)
            callable and plain bytes give the same answer; a table longer than one read block; an
            entry past the end of the file is skipped; malformed files, every cut of a header, a
            mutated header, a file whose read raises - None, never an exception
  parse     parse_pkg on a PS5 base, add-on, patch-flagged package, application, retail package and
            update (LIH): title id, content id, title (default language, then en-US, then the first),
            version (contentVersion, then masterVersion), kind, category, platform, install size,
            fake, required firmware, origin version, region, icon0; param.json with a BOM and NULs,
            not JSON at all, nested too deep, missing
  complete  pkg_completeness both ways for FIH and LIH, confident only from the structure; never
            "bad PKG magic" for a PS5 file
  ps4       every PS4 package (CNT at 0) gives BYTE FOR BYTE the dict 3.99.5 gave, in the same key
            order with the same types, plus exactly the new keys - 3.99.5's own module (git show
            8401f8a, or the copy kept at the end of this file when that history is not there) run
            over the same files, icons included; pkg_completeness unchanged for every non-PS5 file
  callers   every key server.py and payloads.py read is there on every result; payloads.read_pkg
            hands the new reading on; server.safe_pkg_filename names a PS5 package from it; the
            completeness answer survives /api/verify's JSON
  cost      a package is opened once; a PS5 package is read in four small reads (the head, the CNT,
            its entry table, param.json) and judged complete from three (the head, the CNT, the
            tail); a PS4 package costs what it cost in 3.99.5 (plus the head the sniff takes)
  builder   the builder's own promises: its facts are what the reader returns, ps4_package is
            tools/test_real_roots.py's inline package byte for byte, runs round-trip, a LIH is
            shaped like the measured one (its CNT body end is the patched package's, past its end)
  style     the reader, the builder and this file put one space each side of every assignment and
            comparison (pyflakes, which tools/lint_python.py runs, does not look at spacing)

    python tools/test_pkg_ps5.py             every part
    python tools/test_pkg_ps5.py --perturb   break the reader IN MEMORY, one way at a time (nothing
                                             on disk changes); each must turn its named checks red,
                                             and each asserts that its own replacement matched once
    python tools/test_pkg_ps5.py --perturb=<words>   only the perturbations whose name holds <words>
"""
# PERTURBED: read_header uses cnt_base = 0 for FIH -> header: FIH fields, parse: FIH base, complete: FIH whole
# PERTURBED: read_header reads the LIH's CNT offset at 0x58 -> header: LIH fields, parse: LIH update, complete: LIH whole
# PERTURBED: entry offsets taken as absolute -> parse: FIH base, header: FIH fields
# PERTURBED: an entry past the end of the file is kept -> header: an entry past the end is skipped
# PERTURBED: the table read stops after its first block -> header: a long table is read past its first block
# PERTURBED: read_header lets exceptions escape -> header: never raises
# PERTURBED: the FIH format word is not checked -> header: malformed files read as nothing
# PERTURBED: fake read as byte 5 == 0x80 -> parse: FIH base, parse: retail package
# PERTURBED: the add-on rule dropped -> parse: FIH add-on
# PERTURBED: the application exception of the patch rule dropped -> parse: application with patch bits
# PERTURBED: the patch-flag rule dropped -> parse: FIH with the patch flag
# PERTURBED: title ignores defaultLanguage -> parse: title from the default language
# PERTURBED: en-US not tried before the first language -> parse: title falls back to en-US
# PERTURBED: NUL bytes not stripped from param.json -> parse: param.json with a BOM and NULs
# PERTURBED: the field-by-field fallback dropped -> parse: param.json that is not JSON
# PERTURBED: masterVersion fallback dropped -> parse: masterVersion when contentVersion is missing
# PERTURBED: required firmware printed in decimal -> parse: required firmware, parse: FIH base
# PERTURBED: origin-param.json (0x2100) not read -> parse: origin version from origin-param.json
# PERTURBED: install_size not bounded by the file -> parse: install size 0 when the body runs past the end
# PERTURBED: param.json contentId not preferred -> parse: content id from param.json
# PERTURBED: titleId not upper-cased -> parse: lower-case titleId
# PERTURBED: FIH TRUNCATED branch dropped -> complete: FIH body cut short
# PERTURBED: FIH zip end record not required -> complete: FIH without a zip end record is inconclusive
# PERTURBED: FIH "CNT past the end" ignores layout_ok -> complete: FIH cut before its CNT, broken layout, stays inconclusive
# PERTURBED: FIH "CNT past the end" branch dropped -> complete: FIH cut before its CNT
# PERTURBED: LIH TRUNCATED branch dropped -> complete: LIH cut short
# PERTURBED: LIH complete without the CNT -> complete: LIH with an unreadable CNT is inconclusive
# PERTURBED: PS5 files sent down the PS4 completeness path -> complete: never bad magic for a PS5 file, complete: FIH whole
# PERTURBED: a PS4 VERSION fallback added to the CNT path -> ps4: byte for byte against 3.99.5
# PERTURBED: a CNT result loses origin_version -> ps4: exactly the new keys
# PERTURBED: a CNT with a PPSA id called PS4 -> ps4: a CNT with a PPSA title id is PS5
# PERTURBED: CNT content_type read at 0x70 -> ps4: content type and flags from the header
# PERTURBED: PS4 completeness tail rule loosened -> ps4: pkg_completeness unchanged
# PERTURBED: PS5 results lose category -> callers: every key the library and the panel read
# PERTURBED: a UTF-8 BOM not stripped from param.json -> parse: param.json with a BOM and NULs
# PERTURBED: the title id from the content id dropped -> parse: no param.json, parse: param.json that is not an object, parse: content id from param.json
# PERTURBED: titles not cleaned -> parse: title is cleaned
# PERTURBED: a JSON array taken as param.json -> parse: param.json that is not an object
# PERTURBED: a PS5 icon0 written without the PNG check -> parse: icon0 only when it is a PNG
# PERTURBED: PS5 results lose their title id -> callers: payloads.read_pkg hands the header reading on, callers: server names a PS5 package from its header
# PERTURBED: PS5 results carry a size that is not a number -> callers: results are JSON, callers: every key the library and the panel read
# PERTURBED: FIH complete without a content id -> complete: FIH without a content id is inconclusive
# PERTURBED: FIH complete without a body end -> complete: FIH without a body end is inconclusive
# PERTURBED: LIH complete when the file is longer than it says -> complete: LIH longer than it says is inconclusive
# PERTURBED: every file judged as a PS5 package -> complete: a file that is no package is still bad magic, ps4: pkg_completeness unchanged
# PERTURBED: a CNT's base read past 0 -> header: CNT fields
# PERTURBED: a read(offset, length) callable read short -> header: a file, a callable and bytes agree
# PERTURBED: the CNT icon0 written one byte short -> ps4: byte for byte against 3.99.5
# PERTURBED: an application read as an add-on -> parse: application
# PERTURBED: no first-language fallback for the title -> parse: title falls back to the first language
# PERTURBED: an unreadable PS5 header read as an empty package -> parse: an unreadable PS5 header is None
# PERTURBED: param.json nested too deep raises out of parse_pkg (every guard gone) -> parse: malformed files never raise
# PERTURBED: param.json nested too deep: param_json_from_bytes's guards gone -> parse: param.json that is not an object
# PERTURBED: the builder's PS5 files grow -> builder: files stay small
# PERTURBED: the builder's standard_set skips a file -> builder: standard_set writes every file
# PERTURBED: an icon0 write failure escapes _write_icon -> parse: an icon0 that cannot be written is no icon
# PERTURBED: param.json read without its 1 MiB cap -> parse: param.json is read up to 1 MiB
# PERTURBED: the builder's runs lose their last byte -> builder: runs round-trip
# PERTURBED: the builder's write does not age the file -> builder: write ages the file
# PERTURBED: the builder's content ids one character short -> builder: content ids are canonical
# PERTURBED: the builder's ps4_package without the APP_VER key -> builder: ps4_package is test_real_roots's package
# PERTURBED: a LIH judged by its CNT body end (the patched package's, past the end of the file) -> complete: a LIH whose CNT body end lies past the end of the file stays complete, complete: LIH whole
# PERTURBED: only 0x21 is an add-on -> parse: FIH add-on
# PERTURBED: the content id's title id taken before param.json's titleId -> parse: titleId before the content id's
# PERTURBED: install_size lower bound dropped (body_end <= size only) -> header: install size only for a body end between the CNT and the end of the file, parse: install size 0 when the body end lies before the CNT
# PERTURBED: the completeness body-end lower bound taken as 0 -> complete: FIH without a body end is inconclusive
# PERTURBED: origin-param.json taken before originContentVersion -> parse: originContentVersion before origin-param.json
# PERTURBED: the patch rule reads only 0x40000000 -> parse: FIH with the patch flag
# PERTURBED: the zip end record looked for only in the last 22 bytes -> complete: a zip end record with a long comment still closes the file
# PERTURBED: the zip end record window one byte too long -> complete: a zip end record further back than 65,557 bytes does not count
# PERTURBED: origin version read for every PS5 wrapper -> parse: origin version only for a LIH
# PERTURBED: a stated zero firmware read as absent -> parse: required firmware, parse: application
# PERTURBED: the last row of an id wins -> header: the first row of an id that fits the file wins
# PERTURBED: the field-by-field fallback skips originContentVersion and requiredSystemSoftwareVersion -> parse: the field-by-field fallback reads the origin version and the firmware
# PERTURBED: parse_pkg's guard lets a ValueError out -> parse: a path that cannot be opened is None, never an exception
# PERTURBED: parse_pkg's guard lets a param.sfo's number out -> parse: a PS4 package whose param.sfo holds a number where text belongs is None
# PERTURBED: parse_pkg opens a PS5 package a second time -> cost: one open per package
# PERTURBED: parse_pkg opens a PS4 package a second time -> cost: one open per package, cost: a PS4 package costs what it cost in 3.99.5
# PERTURBED: pkg_completeness walks a PS5 package's entry table -> cost: PS5 completeness reads the head, the CNT and the tail once
# PERTURBED: a PS5 package's head read twice -> cost: a PS5 package in four small reads, cost: PS5 completeness reads the head, the CNT and the tail once
# PERTURBED: a statement of 3.99.5's CNT reader changed -> ps4: the CNT reader is 3.99.5's statements
# PERTURBED: the builder's LIH body end inside the file -> builder: a LIH is shaped like the measured one
# PERTURBED: the builder's LIH FIH header 0x100 long -> builder: a LIH is shaped like the measured one
# PERTURBED: the entry table walked to its end -> cost: the entry table walk stops once the four entries are found
# PERTURBED: an assignment loses the space after its = -> style: one space each side of every assignment and comparison
# PERTURBED: a comparison in the builder loses its spaces -> style: one space each side of every assignment and comparison
# PERTURBED: [by hand] one character of REF_SOURCE changed in memory -> ps4: the kept 3.99.5 copy is 3.99.5's file
# PERTURBED: [by hand] an unrecorded entry added to PERTURBATIONS in memory -> self: every perturbation is recorded at the top of this file
import ast
import io
import json
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import tokenize
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COMPANION = os.path.join(ROOT, "companion")
WORK = tempfile.mkdtemp(prefix="pms-pkg-ps5-")
# server.py reads PMS_CONFIG once, at import: a temporary one, never the real config.
os.environ["PMS_CONFIG"] = os.path.join(WORK, "config.json")
sys.path.insert(0, os.path.join(HERE, "fixtures"))
sys.path.insert(0, COMPANION)
import pkg_builder as PB                                         # noqa: E402

REF_SHA = "8401f8a"
NEW_KEYS = ["platform", "wrapper", "format", "content_type", "content_flags", "install_size", "fake",
            "required_fw", "origin_version"]
DASH = chr(0x2014)


class Checks(object):
    def __init__(self):
        self.failed = {}
        self.n = 0
        self.names = set()

    def ok(self, name, cond, detail=""):
        self.n += 1
        self.names.add(name)
        if not cond:
            self.failed.setdefault(name, []).append(detail)


def load_module(name, text):
    mod = types.ModuleType(name)
    mod.__file__ = name + ".py"
    mod.__source_text__ = text
    exec(compile(text, name + ".py", "exec"), mod.__dict__)
    return mod


def source_of(mod):
    text = getattr(mod, "__source_text__", None)
    return text if text is not None else read_text(mod.__file__)


def read_text(path):
    with io.open(path, encoding="utf-8") as f:
        return f.read()


def reference_source():
    """3.99.5's pkg_meta.py: from git when this history is there (and then it must equal the copy kept
    at the end of this file), else that copy."""
    try:
        p = subprocess.run(["git", "-C", ROOT, "show", REF_SHA + ":companion/pkg_meta.py"],
                           capture_output=True, timeout=60)
        if p.returncode == 0 and p.stdout:
            return p.stdout.decode("utf-8"), "git"
    except (OSError, subprocess.SubprocessError):
        pass
    return REF_SOURCE, "kept copy"


def put(name, data):
    return PB.write(os.path.join(WORK, "pk", name), data)


# --------------------------------------------------------------------------------------------- #
# header                                                                                          #
# --------------------------------------------------------------------------------------------- #
def t_header(M, C):
    f = PB.fih(title_id="PPSA30552", title="Test Game")
    h = M.read_header(bytes(f), len(f))
    lay = f.layout
    want = {"wrapper": "fih", "cnt_base": lay["cnt_base"], "fake": True, "layout_ok": True,
            "lih_len": 0, "table_off": 0x1000, "content_id": f.facts["content_id"],
            "content_type": PB.CT_PS5_GAME, "content_flags": PB.PS5_FLAGS_BASE,
            "body_end": lay["body_end"], "install_size": lay["body_end"], "size": len(f)}
    C.ok("header: FIH fields", h is not None and all(h.get(k) == v for k, v in want.items()),
         repr(h and {k: h.get(k) for k in want}))
    ents = {k: v for k, v in lay["entries"].items() if k in (0x1000, 0x1200, 0x2000, 0x2100)}
    C.ok("header: FIH fields", h is not None and h.get("entries") == ents,
         repr(h and h.get("entries")) + " != " + repr(ents))
    C.ok("header: FIH fields", h is not None and h.get("entry_count") == 3)

    bad_layout = PB.fih(layout_ok=False)
    h2 = M.read_header(bytes(bad_layout), len(bad_layout))
    C.ok("header: FIH fields", h2 is not None and h2["layout_ok"] is False, "layout_ok is informational")
    retail = PB.fih(fake=False)
    h3 = M.read_header(bytes(retail), len(retail))
    C.ok("header: FIH fields", h3 is not None and h3["fake"] is False, "byte 5 = 0x80 is retail")

    u = PB.lih(title_id="PPSA30552")
    hu = M.read_header(bytes(u), len(u))
    wantu = {"wrapper": "lih", "cnt_base": u.layout["cnt_base"], "fake": None, "layout_ok": None,
             "lih_len": len(u), "install_size": 0, "content_type": PB.CT_PS5_GAME,
             "content_flags": PB.PS5_FLAGS_PATCH, "body_end": u.layout["body_end"]}
    C.ok("header: LIH fields", hu is not None and all(hu.get(k) == v for k, v in wantu.items()),
         repr(hu and {k: hu.get(k) for k in wantu}))
    C.ok("header: LIH fields", hu is not None and set(hu["entries"]) == {0x1200, 0x2000, 0x2100},
         repr(hu and hu["entries"]))

    c = PB.cnt(title="Test Racer", title_id="CUSA00002")
    hc = M.read_header(bytes(c), len(c))
    C.ok("header: CNT fields", hc is not None and hc["wrapper"] == "cnt" and hc["cnt_base"] == 0
         and hc["fake"] is None and hc["install_size"] == 0
         and hc["entries"] == c.layout["entries"] and hc["content_type"] == PB.CT_PS4_GAME,
         repr(hc))

    # the same answer from a file, a callable and the bytes
    p = put("hdr_fih.pkg", f)
    with open(p, "rb") as fh:
        hf = M.read_header(fh, len(f))
    hcall = M.read_header(lambda off, n: bytes(f[off:off + n]), len(f))
    C.ok("header: a file, a callable and bytes agree", h is not None and hf == h and hcall == h)

    # a table longer than one read block: the wanted rows sit after 3000 others
    extra = [(0x4000 + i, b"") for i in range(3000)]
    big = PB.fih(title_id="PPSA30553", title="Long Table", extra_entries=extra)
    hb = M.read_header(bytes(big), len(big))
    C.ok("header: a long table is read past its first block",
         hb is not None and 0x2000 in hb["entries"] and 0x1200 in hb["entries"]
         and hb["entry_count"] == 3003, repr(hb and hb["entries"]))
    mb = M.parse_pkg(put("long_table.pkg", big))
    C.ok("header: a long table is read past its first block", mb and mb["title"] == "Long Table",
         repr(mb and mb.get("title")))

    # install_size: the body end only when it lies after the CNT and inside the file (both bounds)
    lo = PB.fih(title_id="PPSA00092", body_end=0x1000)
    hl = M.read_header(bytes(lo), len(lo))
    f0 = PB.fih(title_id="PPSA00093")
    ex = PB.fih(title_id="PPSA00093", body_end=len(f0))
    he = M.read_header(bytes(ex), len(ex))
    C.ok("header: install size only for a body end between the CNT and the end of the file",
         hl is not None and hl["body_end"] == 0x1000 and hl["install_size"] == 0
         and he is not None and len(ex) == len(f0) and he["install_size"] == len(ex),
         repr((hl and hl["install_size"], he and he["install_size"], len(ex))))

    # two rows of one id: the first that fits the file wins; a first row past the end gives way
    pj2 = PB.param_json("PPSA00302", PB.content_id("PPSA00302"), {"en-US": "Second Row"}, "en-US",
                        "01.002.000", "01.00", PB.FW_12_40)
    two = PB.fih(title_id="PPSA00301", title="First Row", late_entries=[(0x2000, pj2)])
    h2r = M.read_header(bytes(two), len(two))
    m2r = M.parse_pkg(put("two_rows.pkg", two))
    C.ok("header: the first row of an id that fits the file wins",
         h2r is not None and h2r["entry_count"] == 4 and h2r["entries"].get(0x2000) == two.layout["entries"][0x2000]
         and m2r is not None and m2r["title"] == "First Row" and m2r["title_id"] == "PPSA00301",
         repr((h2r and h2r["entries"].get(0x2000), two.layout["entries"][0x2000], m2r and m2r["title"])))
    gone = PB.with_bytes(two, PB._table_row(two, 0x2000) + 0x10,
                         struct.pack(">I", len(two) + 0x1000 - two.layout["cnt_base"]))
    hg = M.read_header(gone, len(gone))
    mg = M.parse_pkg(put("two_rows_first_gone.pkg", gone))
    C.ok("header: the first row of an id that fits the file wins",
         hg is not None and 0x2000 in hg["entries"] and hg["entries"][0x2000] != two.layout["entries"][0x2000]
         and mg is not None and mg["title"] == "Second Row" and mg["title_id"] == "PPSA00302",
         "a first row past the end gives way to the next: " + repr((hg and hg["entries"].get(0x2000), mg and mg["title"])))

    # an entry past the end of the file is skipped
    mal = PB.malformed()
    pe = mal["fih_pjson_past_eof"]
    hp = M.read_header(pe, len(pe))
    C.ok("header: an entry past the end is skipped",
         hp is not None and 0x2000 not in hp["entries"] and 0x1200 in hp["entries"], repr(hp and hp["entries"]))

    # malformed files: nothing, never an exception
    nothing = ("empty", "three_bytes", "fih_magic_only", "lih_magic_only", "fih_format_0",
               "fih_cnt_at_0", "fih_cnt_huge", "fih_cnt_not_cnt", "fih_entries_huge", "lih_format_2",
               "cnt_tiny", "cnt_count_huge", "random_4k", "ps3_pkg", "zip")
    for name in nothing:
        try:
            r = M.read_header(mal[name], len(mal[name]))
            C.ok("header: malformed files read as nothing", r is None, name + " -> " + repr(r))
        except Exception as e:                                    # noqa: BLE001
            C.ok("header: never raises", False, "%s raised %r" % (name, e))
    tp = mal["fih_table_past_eof"]
    rt = M.read_header(tp, len(tp))
    C.ok("header: malformed files read as nothing", rt is not None and rt["entries"] == {},
         "a table past the end gives a header with no entries")

    # never raises: every cut of three headers, mutated headers, odd sizes, a read that raises
    samples = [bytes(f), bytes(u), bytes(c)]
    rng = random.Random(4004)
    raised = []

    def probe(data, size, tag):
        try:
            r = M.read_header(data, size)
            if r is not None and not isinstance(r, dict):
                raised.append("%s: %r" % (tag, type(r)))
        except Exception as e:                                    # noqa: BLE001
            raised.append("%s: %r" % (tag, e))

    for s in samples:
        base = struct.unpack("<Q", s[0x58:0x60])[0] if s[:4] == b"\x7fFIH" else (
            struct.unpack("<Q", s[0x30:0x38])[0] if s[:4] == b"\x7fLIH" else 0)
        cuts = list(range(0, 0x70)) + list(range(base, base + 0x440, 8)) + \
            list(range(base + 0x1000, base + 0x1000 + 0x80, 4)) + [len(s) - 1, len(s)]
        for k in cuts:
            probe(s[:k], k, "cut %d" % k)
            probe(s[:k], len(s), "cut %d, full size claimed" % k)
        for i in range(300):
            b = bytearray(s)
            for _ in range(rng.randint(1, 6)):
                pos = rng.choice([rng.randrange(0, 0x60), base + rng.randrange(0, 0x430),
                                  base + 0x1000 + rng.randrange(0, 0x80)])
                if pos < len(b):
                    b[pos] = rng.randrange(256)
            probe(bytes(b), len(b), "mutation %d" % i)
    for size in (None, "x", -1, 0, 1 << 70):
        probe(bytes(f), size, "size %r" % (size,))

    class Raising(object):
        def __init__(self, exc):
            self.exc = exc

        def seek(self, *a):
            return 0

        def read(self, *a):
            raise self.exc

    for exc in (OSError("gone"), ValueError("closed"), MemoryError(), RuntimeError("x")):
        probe(Raising(exc), 1 << 20, "read raises %r" % (exc,))
    probe(object(), 100, "not a file")
    probe(lambda off, n: None, 100, "a callable that answers None")
    C.ok("header: never raises", not raised, "; ".join(raised[:5]))


# --------------------------------------------------------------------------------------------- #
# parse                                                                                           #
# --------------------------------------------------------------------------------------------- #
def facts_match(m, facts, extract):
    if not m:
        return False, "no result"
    bad = []
    for k, v in facts.items():
        if k == "has_icon":
            if extract and bool(m.get("icon")) != v:
                bad.append("icon %r" % m.get("icon"))
            continue
        if m.get(k) != v or type(m.get(k)) is not type(v):
            bad.append("%s %r != %r" % (k, m.get(k), v))
    return not bad, "; ".join(bad)


def parse_built(M, name, data, extract=True):
    p = put(name, data)
    icon = os.path.join(WORK, "icons", name + ".png") if extract else None
    if icon and os.path.exists(icon):
        os.remove(icon)
    return M.parse_pkg(p, extract_icon_to=icon), icon


def t_parse(M, C):
    # malformed first: never an exception (a later check that raised would hide this one)
    mal = PB.malformed()
    for name, data in sorted(mal.items()):
        try:
            r = M.parse_pkg(put("mal_" + name + ".pkg", data))
            C.ok("parse: malformed files never raise", r is None or isinstance(r, dict), name)
        except Exception as e:                                    # noqa: BLE001
            C.ok("parse: malformed files never raise", False, "%s raised %r" % (name, e))
    # a path the system cannot open - an embedded NUL, a folder, no path at all: None
    for bp in ("C:\\x\x00y.pkg", WORK, None):
        try:
            r = M.parse_pkg(bp)
            C.ok("parse: a path that cannot be opened is None, never an exception", r is None, repr(bp))
        except Exception as e:                                    # noqa: BLE001
            C.ok("parse: a path that cannot be opened is None, never an exception", False,
                 "%r raised %r" % (bp, e))
    # a param.sfo holding int32 where text belongs (3.99.5 raised out of parse_pkg on both)
    for name, data in (("sfo_int_category", PB.cnt(title_id="CUSA00041", category=None,
                                                    sfo_extra=[("CATEGORY", 5)])),
                       ("sfo_int_content_id", PB.cnt(title_id=None, sfo_bytes=PB.sfo(
                           [("CATEGORY", "gd"), ("CONTENT_ID", 7), ("TITLE", "Number Id")])))):
        try:
            r = M.parse_pkg(put(name + ".pkg", data))
            C.ok("parse: a PS4 package whose param.sfo holds a number where text belongs is None",
                 r is None, name + " -> " + repr(r))
        except Exception as e:                                    # noqa: BLE001
            C.ok("parse: a PS4 package whose param.sfo holds a number where text belongs is None", False,
                 "%s raised %r" % (name, e))
    std = PB.standard()
    for name, check in (("ps5_base.pkg", "parse: FIH base"), ("ps5_dlc.pkg", "parse: FIH add-on"),
                        ("ps5_patch_flag.pkg", "parse: FIH with the patch flag"),
                        ("ps5_app.pkg", "parse: application"),
                        ("ps5_retail.pkg", "parse: retail package"),
                        ("ps5_update.pkg", "parse: LIH update")):
        m, icon = parse_built(M, name, std[name])
        good, why = facts_match(m, std[name].facts, True)
        C.ok(check, good, name + ": " + why)
        if name == "ps5_base.pkg":
            C.ok(check, m is not None and m.get("sfo") == {} and m.get("kind") == "base"
                 and m.get("platform") == "PS5" and m.get("required_fw") == "12.40"
                 and m.get("install_size") == std[name].layout["body_end"] and m.get("fake") is True,
                 repr(m))
            got = open(icon, "rb").read() if (m and m.get("icon") and os.path.exists(icon)) else b""
            C.ok(check, got == PB.PNG_1X1, "icon0 is extracted byte for byte")
        if name == "ps5_dlc.pkg":
            C.ok(check, m is not None and m["kind"] == "dlc" and m["category"] == "ac", repr(m and m["kind"]))
        if name == "ps5_patch_flag.pkg":
            C.ok(check, m is not None and m["kind"] == "update" and m["category"] == "gp")
        if name == "ps5_retail.pkg":
            C.ok(check, m is not None and m["fake"] is False and m["required_fw"] == "4.00")
        if name == "ps5_update.pkg":
            C.ok(check, m is not None and m["kind"] == "update" and m["wrapper"] == "lih"
                 and m["origin_version"] == "01.100.000" and m["install_size"] == 0
                 and m["fake"] is None, repr(m))

    # the patch rule and the application exception (ShadowMountPlus 1.7's rules)
    app = PB.fih(title_id="MOUU00001", content_type=PB.CT_PS5_APP, content_flags=0x40500000,
                 cid="IV9999-MOUU00001_00-XXXXXXXXXXXXXXXX")
    m, _ = parse_built(M, "app_patchbits.pkg", app, False)
    C.ok("parse: application with patch bits", m is not None and m["kind"] == "base", repr(m and m["kind"]))
    game = PB.fih(title_id="PPSA00011", content_flags=0x40500000)
    m, _ = parse_built(M, "game_patchbits.pkg", game, False)
    C.ok("parse: FIH with the patch flag", m is not None and m["kind"] == "update", repr(m and m["kind"]))
    # either half of PATCH_FLAGS alone makes an update (0x00100000 is FIRST_PATCH)
    m, _ = parse_built(M, "game_firstpatch.pkg", PB.fih(title_id="PPSA00012", content_flags=0x00100000), False)
    C.ok("parse: FIH with the patch flag", m is not None and m["kind"] == "update" and m["category"] == "gp",
         "flags 0x00100000: " + repr(m and m["kind"]))
    # every add-on content type, not only the one the standard set uses
    for ct in (0x1B, 0x1C):
        m, _ = parse_built(M, "addon_%x.pkg" % ct, PB.fih(title_id="PPSA00013", content_type=ct,
                                                         content_flags=0x02000000), False)
        C.ok("parse: FIH add-on", m is not None and m["kind"] == "dlc" and m["category"] == "ac",
             "content type %#x: %r" % (ct, m and m["kind"]))
    # param.json's titleId comes before the id inside the content id (they differ here)
    m, _ = parse_built(M, "tid_two.pkg", PB.fih(title_id="PPSA00201", cid=PB.content_id("PPSA00202")), False)
    C.ok("parse: titleId before the content id's", m is not None and m["title_id"] == "PPSA00201"
         and m["content_id"] == PB.content_id("PPSA00202"), repr(m and (m["title_id"], m["content_id"])))

    # titles
    titles = {"de-DE": "Testspiel", "en-US": "Test Game", "ja-JP": "Tesuto"}
    m, _ = parse_built(M, "t_default.pkg", PB.fih(titles=titles, default_language="de-DE"), False)
    C.ok("parse: title from the default language", m and m["title"] == "Testspiel", repr(m and m["title"]))
    m, _ = parse_built(M, "t_enus.pkg", PB.fih(titles={"ja-JP": "Tesuto", "en-US": "Test Game"},
                                               default_language="fr-FR"), False)
    C.ok("parse: title falls back to en-US", m and m["title"] == "Test Game", repr(m and m["title"]))
    m, _ = parse_built(M, "t_first.pkg", PB.fih(titles={"ja-JP": "Tesuto", "ko-KR": "Teseuteu"},
                                                default_language=None), False)
    C.ok("parse: title falls back to the first language", m and m["title"] == "Tesuto", repr(m and m["title"]))
    m, _ = parse_built(M, "t_clean.pkg", PB.fih(titles={"en-US": "  Test   Game \x01 Two  "}), False)
    C.ok("parse: title is cleaned", m and m["title"] == "Test Game Two", repr(m and m["title"]))

    # param.json shapes
    # Two titles, the default one SECOND: only a real JSON reading names it (the field-by-field
    # fallback takes the first titleName it meets), so these cannot pass through the fallback.
    pj = PB.param_json("PPSA00021", PB.content_id("PPSA00021"), {"de-DE": "Erstes", "en-US": "Bom Game"},
                       "en-US", "01.020.000", "01.00", PB.FW_12_40)
    m, _ = parse_built(M, "pj_bom.pkg", PB.fih(title_id="PPSA00021", pjson=b"\xef\xbb\xbf" + pj + b"\0" * 64), False)
    C.ok("parse: param.json with a BOM and NULs", m and m["title"] == "Bom Game" and m["version"] == "01.020.000"
         and m["required_fw"] == "12.40", repr(m and (m["title"], m["version"])))
    m, _ = parse_built(M, "pj_nul_inside.pkg", PB.fih(title_id="PPSA00021", pjson=pj[:20] + b"\0\0" + pj[20:]), False)
    C.ok("parse: param.json with a BOM and NULs", m and m["title"] == "Bom Game", repr(m and m["title"]))
    m, _ = parse_built(M, "pj_garbage.pkg", mal["fih_pjson_garbage"], False)
    C.ok("parse: param.json that is not JSON", m and m["title_id"] == "PPSA09003"
         and m["version"] == "01.002.000" and m["title"] == "Garbage " + chr(0xE9) + "t" + chr(0xE9),
         repr(m and (m["title_id"], m["version"], m["title"])))
    for name, tid in (("fih_pjson_list", "PPSA09004"), ("fih_pjson_deep", "PPSA09005")):
        m, _ = parse_built(M, name + ".pkg", mal[name], False)
        C.ok("parse: param.json that is not an object", m is not None and m["title"] == ""
             and m["title_id"] == tid and m["version"] == "",
             name + " " + repr(m and (m["title_id"], m["title"])))
    m, _ = parse_built(M, "pj_missing.pkg", PB.fih(title_id="PPSA00031", pjson=False), False)
    C.ok("parse: no param.json", m is not None and m["title_id"] == "PPSA00031" and m["title"] == ""
         and m["version"] == "" and m["kind"] == "base", repr(m))
    m, _ = parse_built(M, "pj_master.pkg", PB.fih(title_id="PPSA00041", content_version=None,
                                                  master_version="01.03"), False)
    C.ok("parse: masterVersion when contentVersion is missing", m and m["version"] == "01.03"
         and m["app_ver"] == "01.03", repr(m and m["version"]))
    m, _ = parse_built(M, "pj_lower.pkg", PB.fih(title_id="ppsa00051"), False)
    C.ok("parse: lower-case titleId", m and m["title_id"] == "PPSA00051", repr(m and m["title_id"]))
    cid_cnt = "UP9999-PPSA00061_00-CNTCNTCNT0000000"
    cid_pj = "EP1111-PPSA00061_00-PJSONPJSON000000"
    m, _ = parse_built(M, "pj_cid.pkg", PB.fih(title_id="PPSA00061", cid=cid_cnt,
                                               pjson_extra={"contentId": cid_pj}), False)
    C.ok("parse: content id from param.json", m and m["content_id"] == cid_pj and m["region"] == "EU",
         repr(m and m["content_id"]))
    m, _ = parse_built(M, "pj_cid_cnt.pkg", PB.fih(title_id=None, cid=cid_cnt,
                                                   pjson_extra={"contentId": None}), False)
    C.ok("parse: content id from param.json", m and m["content_id"] == cid_cnt and m["title_id"] == "PPSA00061",
         "the CNT's content id and its title id when param.json has neither: " + repr(m and (m["content_id"], m["title_id"])))

    # required firmware: "%x.%02x" of the top two bytes; a stated zero is "0.00"; "" only when absent
    # or unreadable
    for fw, want in ((PB.FW_12_40, "12.40"), (PB.FW_4_00, "4.00"), ("0x0000000000000000", "0.00"),
                     (0, "0.00"), (None, ""), (0x1240000000000000, "12.40"), ("0x0950000000000000", "9.50"),
                     ("not a number", ""), ("-1", "")):
        m, _ = parse_built(M, "fw.pkg", PB.fih(title_id="PPSA00071", required_fw=fw), False)
        C.ok("parse: required firmware", m and m["required_fw"] == want, "%r -> %r" % (fw, m and m["required_fw"]))

    # origin version (a LIH only): param.json first, else origin-param.json
    opj = PB.param_json("PPSA00081", PB.content_id("PPSA00081"), {"en-US": "Origin"}, "en-US",
                        "01.050.000", "01.00", PB.FW_12_40)
    m, _ = parse_built(M, "origin_0x2100.pkg", PB.lih(title_id="PPSA00081", origin_version=None,
                                                      origin_pjson=opj), False)
    C.ok("parse: origin version from origin-param.json", m and m["origin_version"] == "01.050.000",
         repr(m and m["origin_version"]))
    m, _ = parse_built(M, "origin_both.pkg", PB.lih(title_id="PPSA00082", origin_version="01.100.000",
                                                    origin_pjson=opj), False)
    C.ok("parse: originContentVersion before origin-param.json", m and m["origin_version"] == "01.100.000",
         "param.json says 01.100.000, origin-param.json 01.050.000: " + repr(m and m["origin_version"]))
    m, _ = parse_built(M, "origin_fih.pkg", PB.fih(title_id="PPSA00081", content_flags=PB.PS5_FLAGS_PATCH,
                                                   origin_pjson=opj), False)
    C.ok("parse: origin version only for a LIH", m and m["origin_version"] == "" and m["kind"] == "update",
         "a FIH update with origin-param.json: " + repr(m and m["origin_version"]))
    m, _ = parse_built(M, "origin_fih_base.pkg", PB.fih(title_id="PPSA00083",
                                                        pjson_extra={"originContentVersion": "01.000.000"}), False)
    C.ok("parse: origin version only for a LIH", m and m["origin_version"] == "" and m["kind"] == "base",
         "a FIH base whose param.json names one: " + repr(m and m["origin_version"]))
    # a param.json that is not JSON still gives the origin version and the firmware, field by field
    garbage = (b'{"titleId": "PPSA00401", "contentVersion": "01.001.000", "originContentVersion": "01.000.000", '
               b'"requiredSystemSoftwareVersion": "0x0950000000000000", <<not json>>')
    m, _ = parse_built(M, "lih_garbage.pkg", PB.lih(title_id="PPSA00401", pjson=garbage, origin_pjson=None), False)
    C.ok("parse: the field-by-field fallback reads the origin version and the firmware",
         m is not None and m["origin_version"] == "01.000.000" and m["required_fw"] == "9.50"
         and m["version"] == "01.001.000" and m["title_id"] == "PPSA00401",
         repr(m and (m["origin_version"], m["required_fw"], m["version"])))

    # install size: the body end, only when it lies after the CNT and inside the file
    over = PB.fih(title_id="PPSA00091")
    over = PB.fih(title_id="PPSA00091", body_end=len(over) + 0x1000)
    m, _ = parse_built(M, "body_over.pkg", over, False)
    C.ok("parse: install size 0 when the body runs past the end", m and m["install_size"] == 0,
         repr(m and m["install_size"]))
    m, _ = parse_built(M, "body_before_cnt.pkg", PB.fih(title_id="PPSA00092", body_end=0x1000), False)
    C.ok("parse: install size 0 when the body end lies before the CNT", m and m["install_size"] == 0,
         repr(m and m["install_size"]))

    # icon0: only a PNG is written; none asked, none written
    m, icon = parse_built(M, "icon_junk.pkg", PB.fih(title_id="PPSA00101", icon=b"JUNK" * 16))
    C.ok("parse: icon0 only when it is a PNG", m and m["icon"] is None and not os.path.exists(icon))
    m, icon = parse_built(M, "icon_none.pkg", PB.fih(title_id="PPSA00102", icon=None))
    C.ok("parse: icon0 only when it is a PNG", m and m["icon"] is None and not os.path.exists(icon))
    m, _ = parse_built(M, "icon_unasked.pkg", PB.fih(title_id="PPSA00103"), False)
    C.ok("parse: icon0 only when it is a PNG", m and m["icon"] is None)
    # a cover that cannot be written (its folder would sit inside a FILE) is no cover, not a failure
    p = put("icon_blocked.pkg", PB.fih(title_id="PPSA00104", title="Blocked Icon"))
    try:
        m = M.parse_pkg(p, extract_icon_to=os.path.join(p, "sub", "icon.png"))
        C.ok("parse: an icon0 that cannot be written is no icon", m is not None and m["icon"] is None
             and m["title"] == "Blocked Icon", repr(m and m.get("icon")))
    except Exception as e:                                        # noqa: BLE001
        C.ok("parse: an icon0 that cannot be written is no icon", False, repr(e))

    # param.json is read up to 1 MiB: fields that sit beyond it are not read
    far = (b'{"pad": "' + b"x" * (1 << 20) + b'", "titleId": "PPSA00112", '
           b'"localizedParameters": {"en-US": {"titleName": "Far Away"}}}')
    m, _ = parse_built(M, "pj_far.pkg", PB.fih(title_id="PPSA00111", pjson=far), False)
    C.ok("parse: param.json is read up to 1 MiB", m is not None and m["title"] == ""
         and m["title_id"] == "PPSA00111", repr(m and (m["title"], m["title_id"])))

    for name in ("fih_magic_only", "fih_format_0", "fih_cnt_at_0", "fih_cnt_not_cnt", "lih_format_2"):
        C.ok("parse: an unreadable PS5 header is None", M.parse_pkg(put("mal_" + name + ".pkg", mal[name])) is None, name)
    C.ok("parse: malformed files never raise", M.parse_pkg(os.path.join(WORK, "no-such-file.pkg")) is None)


# --------------------------------------------------------------------------------------------- #
# complete                                                                                        #
# --------------------------------------------------------------------------------------------- #
def completeness(M, name, data):
    return M.pkg_completeness(put("c_" + name, data))


def t_complete(M, C):
    f = PB.fih(title_id="PPSA30552")
    r = completeness(M, "fih.pkg", f)
    C.ok("complete: FIH whole", r.get("complete") is True and r.get("confident") is True
         and r.get("reason") == "complete (PS5 package structure fits the file)", repr(r))
    be = f.layout["body_end"]
    r = completeness(M, "fih_cut.pkg", PB.truncated(f, be - 16))
    C.ok("complete: FIH body cut short", r.get("complete") is False and r.get("confident") is True
         and r.get("reason") == "TRUNCATED: the package body runs 16 bytes past the end of the file", repr(r))
    over = PB.fih(title_id="PPSA30552", body_end=len(f) + 5)
    r = completeness(M, "fih_over.pkg", over)
    C.ok("complete: FIH body cut short", r.get("complete") is False and r.get("confident") is True
         and "5 bytes past" in str(r.get("reason")), repr(r))
    cb = f.layout["cnt_base"]
    r = completeness(M, "fih_cnt_cut.pkg", PB.truncated(f, cb + 0x100))
    C.ok("complete: FIH cut before its CNT", r.get("complete") is False and r.get("confident") is True
         and str(r.get("reason")).startswith("TRUNCATED") and "%d bytes" % (0x430 - 0x100) in str(r.get("reason")),
         repr(r))
    r = completeness(M, "fih_cnt_cut0.pkg", PB.truncated(f, cb))
    C.ok("complete: FIH cut before its CNT", r.get("confident") is True and r.get("complete") is False, repr(r))
    bl = PB.fih(title_id="PPSA30552", layout_ok=False)
    r = completeness(M, "fih_cnt_cut_bad.pkg", PB.truncated(bl, cb + 0x100))
    C.ok("complete: FIH cut before its CNT, broken layout, stays inconclusive",
         r.get("confident") is False and r.get("complete") is False, repr(r))
    tail_off = len(f) - 22
    no_eocd = PB.with_bytes(f, tail_off, b"\0\0\0\0")
    r = completeness(M, "fih_noeocd.pkg", no_eocd)
    C.ok("complete: FIH without a zip end record is inconclusive",
         r.get("confident") is False and r.get("complete") is False, repr(r))
    r = completeness(M, "fih_nocid.pkg", PB.fih(title_id="PPSA30552", cid="NODASHCONTENTID000"))
    C.ok("complete: FIH without a content id is inconclusive", r.get("confident") is False, repr(r))
    r = completeness(M, "fih_nobody.pkg", PB.fih(title_id="PPSA30552", body_end=0))
    C.ok("complete: FIH without a body end is inconclusive", r.get("confident") is False, repr(r))
    r = completeness(M, "fih_body_before_cnt.pkg", PB.fih(title_id="PPSA30552", body_end=0x1000))
    C.ok("complete: FIH without a body end is inconclusive", r.get("confident") is False
         and r.get("complete") is False, "a body end before the CNT: " + repr(r))
    # the zip end record anywhere in the last 65,557 bytes (22 + the longest comment), and not further
    for n in (1000, 65535):
        r = completeness(M, "fih_comment_%d.pkg" % n, PB.fih(title_id="PPSA30552", zip_comment=b"c" * n))
        C.ok("complete: a zip end record with a long comment still closes the file",
             r.get("complete") is True and r.get("confident") is True, "comment %d: %r" % (n, r))
    far = bytes(PB.fih(title_id="PPSA30552", zip_comment=b"c" * 65535)) + b"\0"
    r = completeness(M, "fih_eocd_too_far.pkg", far)
    C.ok("complete: a zip end record further back than 65,557 bytes does not count",
         r.get("complete") is False and r.get("confident") is False, repr(r))

    u = PB.lih(title_id="PPSA30552")
    r = completeness(M, "lih.pkg", u)
    C.ok("complete: LIH whole", r.get("complete") is True and r.get("confident") is True, repr(r))
    # a real update's CNT body end is the PATCHED package's - past the end of this file
    ucb = u.layout["cnt_base"]
    ube = struct.unpack(">Q", u[ucb + 0x428:ucb + 0x430])[0]
    mu, _ = parse_built(M, "lih_target_end.pkg", u, False)
    C.ok("complete: a LIH whose CNT body end lies past the end of the file stays complete",
         ube > len(u) and r.get("complete") is True and r.get("confident") is True
         and r.get("install_size") == 0 and mu is not None and mu["install_size"] == 0,
         "body end %#x, size %#x: %r" % (ube, len(u), r))
    r = completeness(M, "lih_cut.pkg", PB.truncated(u, len(u) - 40))
    C.ok("complete: LIH cut short", r.get("complete") is False and r.get("confident") is True
         and r.get("reason") == "TRUNCATED: the package runs 40 bytes past the end of the file", repr(r))
    r = completeness(M, "lih_long.pkg", bytes(u) + b"\0" * 32)
    C.ok("complete: LIH longer than it says is inconclusive", r.get("confident") is False, repr(r))
    broken = PB.with_bytes(u, u.layout["cnt_base"], b"JUNK")
    r = completeness(M, "lih_nocnt.pkg", broken)
    C.ok("complete: LIH with an unreadable CNT is inconclusive",
         r.get("confident") is False and r.get("complete") is False, repr(r))

    mal = PB.malformed()
    for name in ("fih_magic_only", "lih_magic_only", "fih_format_0", "lih_format_2", "fih_cnt_at_0",
                 "fih_cnt_huge", "fih_cnt_not_cnt", "fih_entries_huge"):
        r = completeness(M, name + ".pkg", mal[name])
        C.ok("complete: never bad magic for a PS5 file", "magic" not in str(r.get("reason"))
             and r.get("confident") is False, name + " " + repr(r))
    for name, data in (("fih", f), ("lih", u), ("fih_cut", PB.truncated(f, be - 16))):
        r = completeness(M, name + "_m.pkg", data)
        C.ok("complete: never bad magic for a PS5 file", "magic" not in str(r.get("reason")), name)
    r = completeness(M, "mal_random.pkg", mal["random_4k"])
    C.ok("complete: a file that is no package is still bad magic",
         r.get("reason") == "bad PKG magic (not a .pkg)" and r.get("confident") is True, repr(r))


# --------------------------------------------------------------------------------------------- #
# ps4                                                                                             #
# --------------------------------------------------------------------------------------------- #
def ps4_inputs():
    """(name, bytes) for every PS4 shape the comparison runs on - readable and not."""
    out = [("std_" + k, v) for k, v in PB.standard().items() if k.startswith("ps4_")]
    out += [
        ("realroots", PB.ps4_package("Bad Name", "CUSA00001")),
        ("realroots_ppsa", PB.ps4_package("A PS5 App", "PPSA00001")),
        ("no_icon", PB.cnt(title_id="CUSA00010", icon=None)),
        ("gp", PB.cnt(title_id="CUSA00011", category="gp", app_ver="01.05", version="01.05")),
        ("ac", PB.cnt(title_id="CUSA00012", category="ac")),
        ("no_tid", PB.cnt(title_id=None)),
        ("title00", PB.cnt(title_id="CUSA00013", title=None, sfo_extra=[("TITLE_00", "Only Title 00")])),
        ("no_title", PB.cnt(title_id="CUSA00014", title=None)),
        ("no_app_ver", PB.cnt(title_id="CUSA00015", app_ver=None)),
        ("no_version", PB.cnt(title_id="CUSA00016", version=None)),
        ("no_versions", PB.cnt(title_id="CUSA00017", version=None, app_ver=None)),
        ("no_category", PB.cnt(title_id="CUSA00018", category=None)),
        ("ints", PB.cnt(title_id="CUSA00019", sfo_extra=[("SYSTEM_VER", 0x05050000), ("ATTRIBUTE", 1)])),
        ("ppsa_cnt", PB.cnt(title="PS5 Homebrew", title_id="PPSA00002")),
        ("item", PB.cnt(title="Store", title_id="ITEM00001")),
        ("unicode", PB.cnt(title_id="CUSA00020", title="Caf" + chr(0xE9) + " " + chr(0x2605) + " Ten")),
        ("ctrl", PB.cnt(title_id="CUSA00021", title="Tab\tand\x01ctrl")),
        ("no_pfs", PB.cnt(title_id="CUSA00022", pfs_size=0)),
        ("eu", PB.cnt(title_id="CUSA00023", cid="EP0001-CUSA00023_00-EUROPE0000000000")),
        ("odd_region", PB.cnt(title_id="CUSA00024", cid="ZZ0001-CUSA00024_00-ZZZZZZZZZZZZZZZZ")),
        ("flags", PB.cnt(title_id="CUSA00025", content_type=0x1C, content_flags=0x00A00000)),
    ]
    mal = PB.malformed()
    out += [("mal_" + k, mal[k]) for k in ("cnt_tiny", "cnt_count_huge", "cnt_sfo_past_eof", "cnt_bad_sfo",
                                           "cnt_table_past_eof")]
    full = PB.cnt(title_id="CUSA00030", title="Cut Short")
    lay = full.layout
    sfo_off, sfo_len = lay["entries"][0x1000]
    icon_off, icon_len = lay["entries"][0x1200]
    for k in (0x2F, 0x30, 0x7B, 0x420, 0x1000, 0x1010, sfo_off + 8, sfo_off + sfo_len - 4,
              icon_off + 10, lay["pfs_offset"] + 100, len(full) - 1):
        out.append(("cut_%x" % k, PB.truncated(full, k)))
    # the completeness tail rule: a pfs image that fits but ends in padding, or in too few byte values
    out.append(("zero_tail", PB.with_bytes(full, lay["pfs_offset"], b"\0" * lay["pfs_size"])))
    out.append(("flat_tail", PB.with_bytes(full, lay["pfs_offset"],
                                           bytes(i % 8 + 1 for i in range(lay["pfs_size"])))))
    # a tiny CNT whose param.sfo still reads (3.99.5 needed only 0x30 bytes of header)
    blob = PB.sfo([("CATEGORY", "gd"), ("TITLE", "Tiny"), ("TITLE_ID", "CUSA00031")])
    tiny = bytearray(0x40 + len(blob))
    tiny[0:4] = b"\x7fCNT"
    struct.pack_into(">II", tiny, 0x10, 1, 0)
    struct.pack_into(">I", tiny, 0x18, 0x30)
    tiny = bytes(tiny[:0x30]) + struct.pack(">IIIIII", 0x1000, 0, 0, 0, 0x50, len(blob)) + b"\0" * 8 + blob
    out.append(("tiny_readable", tiny))
    return out


def t_ps4(M, C, OLD):
    tmp_icons = os.path.join(WORK, "ps4icons")
    os.makedirs(tmp_icons, exist_ok=True)
    readable = 0
    for name, data in ps4_inputs():
        p = put("ps4_" + name + ".pkg", data)
        old = OLD.parse_pkg(p)
        new = M.parse_pkg(p)
        if old is None:
            C.ok("ps4: byte for byte against 3.99.5", new is None, name + " read now, not in 3.99.5")
        else:
            readable += 1
            same_keys = new is not None and list(new)[:len(old)] == list(old)
            C.ok("ps4: byte for byte against 3.99.5", same_keys, name + " key order")
            if new is None:
                continue
            C.ok("ps4: byte for byte against 3.99.5",
                 json.dumps(old) == json.dumps({k: new.get(k) for k in old}),
                 name + ": " + json.dumps({k: (old[k], new.get(k)) for k in old if old[k] != new.get(k)}))
            C.ok("ps4: byte for byte against 3.99.5",
                 all(type(old[k]) is type(new.get(k)) for k in old)
                 and all(type(v) is type(new["sfo"].get(k)) for k, v in old["sfo"].items()), name + " types")
            C.ok("ps4: exactly the new keys", sorted(set(new) - set(old)) == sorted(NEW_KEYS),
                 name + " " + repr(sorted(set(new) - set(old))))
            tid = str(old.get("title_id") or "").upper()
            C.ok("ps4: exactly the new keys", new.get("wrapper") == "cnt" and new.get("format") == "pkg"
                 and new.get("install_size") == 0 and new.get("fake") is None and new.get("required_fw") == ""
                 and new.get("origin_version") == "", name)
            C.ok("ps4: a CNT with a PPSA title id is PS5",
                 new.get("platform") == ("PS5" if tid.startswith("PPSA") else "PS4"), name + " " + repr(new.get("platform")))
            ct = struct.unpack(">I", data[0x74:0x78])[0] if len(data) >= 0x78 else 0
            cf = struct.unpack(">I", data[0x78:0x7C])[0] if len(data) >= 0x7C else 0
            C.ok("ps4: content type and flags from the header",
                 new.get("content_type") == ct and new.get("content_flags") == cf,
                 name + " %r/%r != %r/%r" % (new.get("content_type"), new.get("content_flags"), ct, cf))
            # with an icon asked for: the same dict and the same bytes on disk
            ip = os.path.join(tmp_icons, name + ".png")
            oi = OLD.parse_pkg(p, extract_icon_to=ip)
            ob = open(ip, "rb").read() if os.path.exists(ip) else None
            if os.path.exists(ip):
                os.remove(ip)
            ni = M.parse_pkg(p, extract_icon_to=ip)
            nb = open(ip, "rb").read() if os.path.exists(ip) else None
            C.ok("ps4: byte for byte against 3.99.5",
                 ni is not None and json.dumps(oi) == json.dumps({k: ni.get(k) for k in oi}) and ob == nb,
                 name + " with icon0")
        C.ok("ps4: pkg_completeness unchanged", OLD.pkg_completeness(p) == M.pkg_completeness(p),
             name + " %r != %r" % (OLD.pkg_completeness(p), M.pkg_completeness(p)))
    C.ok("ps4: byte for byte against 3.99.5", readable >= 25, "only %d readable PS4 inputs" % readable)
    # every other file that is not a PS5 package: the same completeness answer as 3.99.5
    mal = PB.malformed()
    for name in ("empty", "three_bytes", "random_4k", "ps3_pkg", "zip"):
        p = put("other_" + name + ".pkg", mal[name])
        C.ok("ps4: pkg_completeness unchanged", OLD.pkg_completeness(p) == M.pkg_completeness(p), name)
        C.ok("ps4: byte for byte against 3.99.5", OLD.parse_pkg(p) is None and M.parse_pkg(p) is None, name)
    C.ok("ps4: pkg_completeness unchanged",
         OLD.pkg_completeness(os.path.join(WORK, "nope.pkg")) == M.pkg_completeness(os.path.join(WORK, "nope.pkg")))
    # the helpers 3.99.5 exported keep their answers
    blob = PB.sfo([("TITLE", "X"), ("APP_VER", "01.00"), ("SYSTEM_VER", 0x05050000)])
    C.ok("ps4: byte for byte against 3.99.5", OLD.parse_sfo(blob) == M.parse_sfo(blob)
         and all(OLD.kind_from_category(c) == M.kind_from_category(c) for c in ("gd", "gp", "ac", "", None, "GP"))
         and all(OLD.region_from_content_id(c) == M.region_from_content_id(c) for c in ("UP", "EP", "", None, "Z"))
         and all(OLD.clean_text(s) == M.clean_text(s) for s in ("a  b", "\tx\x01y ", "")))
    # The CNT reader is 3.99.5's parse_pkg statement for statement: only the getsize and the open that
    # wrapped them moved out (parse_pkg opens the file once and hands it over).
    old_st = cnt_statements(source_of(OLD), "parse_pkg", True)
    new_st = cnt_statements(source_of(M), "_parse_cnt", False)
    C.ok("ps4: the CNT reader is 3.99.5's statements", old_st is not None and old_st == new_st,
         "statements differ" if old_st and new_st else "a reader was not found")


def cnt_statements(src, fname, inline_with):
    """The statements of fname's try block (and its handlers) as AST dumps. inline_with: take the body
    of its `with` in place of the `with`, and drop the getsize line (3.99.5's shape)."""
    try:
        fns = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == fname]
        tries = [s for s in fns[0].body if isinstance(s, ast.Try)] if fns else []
    except SyntaxError:
        return None
    if not tries:
        return None
    out = []
    for s in tries[0].body:
        if inline_with and isinstance(s, ast.With):
            out.extend(ast.dump(b) for b in s.body)
        elif inline_with and isinstance(s, ast.Assign) and "getsize" in ast.dump(s.value):
            continue
        else:
            out.append(ast.dump(s))
    return out + [ast.dump(h) for h in tries[0].handlers]


# --------------------------------------------------------------------------------------------- #
# cost                                                                                            #
# --------------------------------------------------------------------------------------------- #
class _CountingFile(object):
    def __init__(self, f, counter):
        self.f = f
        self.c = counter

    def read(self, *a):
        b = self.f.read(*a)
        self.c.reads += 1
        self.c.bytes += len(b)
        return b

    def seek(self, *a):
        return self.f.seek(*a)

    def tell(self):
        return self.f.tell()

    def close(self):
        return self.f.close()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.f.close()
        return False


class _Counter(object):
    """Stands in for the module's open(): counts the opens of a file for reading and every read."""

    def __init__(self):
        self.opens = self.reads = self.bytes = 0

    def __call__(self, path, mode="r", *a, **k):
        f = io.open(path, mode, *a, **k)
        if "r" not in mode or "+" in mode:
            return f                                    # an icon being written is not a package read
        self.opens += 1
        return _CountingFile(f, self)


def counted(mod, fn_name, *args):
    c = _Counter()
    mod.open = c
    try:
        getattr(mod, fn_name)(*args)
    finally:
        mod.__dict__.pop("open", None)
    return c


def t_cost(M, C, OLD):
    std = PB.standard()
    paths = {k: put("cost_" + k, std[k]) for k in ("ps5_base.pkg", "ps5_update.pkg", "ps5_dlc.pkg",
                                                   "ps4_base.pkg", "ps4_dlc.pkg")}
    for k, p in sorted(paths.items()):
        for fn in ("parse_pkg", "pkg_completeness"):
            c = counted(M, fn, p)
            C.ok("cost: one open per package", c.opens == 1, "%s %s opened it %d times" % (k, fn, c.opens))
    icon = os.path.join(WORK, "cost_icons", "i.png")
    for k in ("ps5_base.pkg", "ps5_update.pkg", "ps5_dlc.pkg"):
        c = counted(M, "parse_pkg", paths[k])
        C.ok("cost: a PS5 package in four small reads", c.reads == 4 and c.bytes < 16 * 1024,
             "%s: %d reads, %d bytes" % (k, c.reads, c.bytes))
        ci = counted(M, "parse_pkg", paths[k], icon)
        C.ok("cost: a PS5 package in four small reads", ci.reads == 5 and ci.opens == 1,
             "%s with icon0: %d reads" % (k, ci.reads))
    # the table walk stops once its four rows are found: 3000 rows after them are never read
    opj = PB.param_json("PPSA00501", PB.content_id("PPSA00501"), {"en-US": "Origin"}, "en-US",
                        "01.000.000", "01.00", PB.FW_12_40)
    early = PB.fih(title_id="PPSA00501", title="Early Stop", origin_pjson=opj,
                   late_entries=[(0x1000, PB.sfo([("TITLE", "x")]))] + [(0x4000 + i, b"") for i in range(3000)])
    pe = put("cost_early.pkg", early)
    c = counted(M, "parse_pkg", pe)
    m = M.parse_pkg(pe)
    C.ok("cost: the entry table walk stops once the four entries are found",
         c.reads == 4 and c.bytes < 0x80 + 0x430 + 2048 * 32 + 4096 and m is not None and m["title"] == "Early Stop",
         "%d reads, %d bytes" % (c.reads, c.bytes))
    for k, want in (("ps5_base.pkg", 3), ("ps5_dlc.pkg", 3), ("ps5_update.pkg", 2)):
        c = counted(M, "pkg_completeness", paths[k])
        C.ok("cost: PS5 completeness reads the head, the CNT and the tail once",
             c.reads == want and c.bytes <= 0x420 + 0x430 + 65557, "%s: %d reads, %d bytes" % (k, c.reads, c.bytes))
    # a PS4 package: 3.99.5's opens and reads, plus the 0x80 bytes the sniff takes (Python's read
    # buffer then holds them, so _find_entries' own 0x30 read at 0 costs no I/O)
    extra = [("realroots", put("cost_rr.pkg", PB.ps4_package("Cost Game", "CUSA00050"))),
             ("no_icon", put("cost_noicon.pkg", PB.cnt(title_id="CUSA00051", icon=None)))]
    for k, p in [(k, paths[k]) for k in ("ps4_base.pkg", "ps4_dlc.pkg")] + extra:
        for ic in (None, icon):
            o = counted(OLD, "parse_pkg", p, ic)
            n = counted(M, "parse_pkg", p, ic)
            C.ok("cost: a PS4 package costs what it cost in 3.99.5",
                 n.opens == o.opens == 1 and n.reads == o.reads + 1
                 and n.bytes == o.bytes + min(0x80, os.path.getsize(p)),
                 "%s icon %s: opens %d/%d reads %d/%d bytes %d/%d" % (k, bool(ic), o.opens, n.opens, o.reads,
                                                                     n.reads, o.bytes, n.bytes))
        o = counted(OLD, "pkg_completeness", p)
        n = counted(M, "pkg_completeness", p)
        C.ok("cost: a PS4 package costs what it cost in 3.99.5",
             (n.opens, n.reads, n.bytes) == (o.opens, o.reads, o.bytes),
             "%s completeness: %r != %r" % (k, (o.opens, o.reads, o.bytes), (n.opens, n.reads, n.bytes)))


# --------------------------------------------------------------------------------------------- #
# callers                                                                                         #
# --------------------------------------------------------------------------------------------- #
# What companion/server.py (Library.scan, safe_pkg_filename, the queue's integrity check, /api/verify)
# and companion/payloads.py (the homebrew scan) read from these results.
CALLER_KEYS = {"title_id": (str, type(None)), "title": (str,), "kind": (str,), "app_ver": (str,),
               "version": (str,), "region": (str,), "content_id": (str,), "icon": (str, type(None)),
               "category": (str,), "size": (int,), "sfo": (dict,)}


def t_callers(M, C, server=None, payloads=None):
    std = PB.standard()
    for name in ("ps5_base.pkg", "ps5_dlc.pkg", "ps5_update.pkg", "ps5_app.pkg", "ps4_base.pkg", "ps4_dlc.pkg"):
        m, _ = parse_built(M, "callers_" + name, std[name])
        C.ok("callers: every key the library and the panel read",
             m is not None and all(isinstance(m.get(k), t) for k, t in CALLER_KEYS.items()),
             name + " " + repr(m and {k: type(m.get(k)).__name__ for k in CALLER_KEYS}))
        C.ok("callers: every key the library and the panel read",
             m is not None and M.kind_from_category(m["category"]) == m["kind"], name + " category agrees with kind")
        try:
            json.dumps(m)
            C.ok("callers: results are JSON", True)
        except (TypeError, ValueError) as e:
            C.ok("callers: results are JSON", False, "%s %r" % (name, e))
        r = M.pkg_completeness(put("callers_c_" + name, std[name]))
        try:
            json.dumps(dict(r, key="x"))
            C.ok("callers: results are JSON", True)
        except (TypeError, ValueError) as e:
            C.ok("callers: results are JSON", False, "%s %r" % (name, e))
    if payloads is not None:
        p = put("callers_pl_base.pkg", std["ps5_base.pkg"])
        prev = sys.modules.get("pkg_meta")
        sys.modules["pkg_meta"] = M
        try:
            got = payloads.read_pkg(p)
        finally:
            if prev is not None:
                sys.modules["pkg_meta"] = prev
        C.ok("callers: payloads.read_pkg hands the header reading on",
             got is not None and got == M.parse_pkg(p) and got["title_id"] == "PPSA30552"
             and got["title"] == "Test Game", repr(got and got.get("title")))
    if server is not None:
        for name, fn, must in (("ps5_base.pkg", "Test Game (PPSA30552) [site].pkg", ("PPSA30552",)),
                               ("ps5_update.pkg", "upd [x].pkg", ("PPSA30552", "UPDATE")),
                               ("ps5_dlc.pkg", "dlc (y).pkg", ("PPSA30552", "DLC"))):
            m, _ = parse_built(M, "callers_srv_" + name, std[name], False)
            try:
                new = server.safe_pkg_filename(m, fn)
            except Exception as e:                                # noqa: BLE001
                new = "raised %r" % (e,)
            C.ok("callers: server names a PS5 package from its header",
                 bool(re.match(r"^[A-Za-z0-9._-]+\.pkg$", new)) and all(w in new for w in must),
                 "%s -> %s" % (fn, new))


# --------------------------------------------------------------------------------------------- #
# builder                                                                                         #
# --------------------------------------------------------------------------------------------- #
def t_builder(C, PBM):
    try:
        tree = ast.parse(read_text(os.path.join(HERE, "test_real_roots.py")))
        want = {"_sfo", "ps4_package"}
        defs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in want]
    except (OSError, SyntaxError):
        defs = []
    if len(defs) == 2:
        ns = {"struct": struct}
        exec(compile(ast.Module(body=defs, type_ignores=[]), "test_real_roots.py", "exec"), ns)
        for title, tid in (("Bad Name", "CUSA00001"), ("Safe Name", "CUSA00002"), ("A Longer Title", "PPSA12345")):
            C.ok("builder: ps4_package is test_real_roots's package",
                 bytes(PBM.ps4_package(title, tid)) == ns["ps4_package"](title, tid), tid)
    else:
        # test_real_roots.py builds with pkg_builder now: nothing inline to compare against.
        C.ok("builder: ps4_package is test_real_roots's package",
             "pkg_builder" in read_text(os.path.join(HERE, "test_real_roots.py")),
             "test_real_roots.py has neither its inline builder nor pkg_builder")
    for name, data in PBM.standard().items():
        C.ok("builder: runs round-trip", PBM.from_runs(len(data), PBM.to_runs(data)) == bytes(data), name)
    p = PBM.write(os.path.join(WORK, "aged", "a.pkg"), PBM.fih(), age_s=7200)
    import time as _t
    C.ok("builder: write ages the file", _t.time() - os.path.getmtime(p) > 7000)
    paths = PBM.standard_set(os.path.join(WORK, "set"))
    C.ok("builder: standard_set writes every file", len(paths) == len(PBM.standard()) + 2
         and all(os.path.isfile(v) for v in paths.values()), repr(sorted(paths)))
    big = PBM.fih()
    C.ok("builder: files stay small", len(big) < 200 * 1024 and len(PBM.lih()) < 200 * 1024, str(len(big)))
    C.ok("builder: content ids are canonical", len(PBM.content_id("PPSA30552")) == 36
         and re.match(r"^[A-Z]{2}\d{4}-[A-Z]{4}\d{5}_\d\d-[A-Z0-9]{16}$", PBM.content_id("PPSA30552")))
    # A LIH as the measured one is laid out: bytes 4/5 zero, format 1, its own length at 0x18, the
    # patched package's FIH header (0x10000 bytes) at 0x20/0x28, the CNT at 0x30 running up to the zip
    # at 0x40/0x48 that ends the file, and a CNT body end PAST the end of the file (the patched
    # package's), which is what the layout reports.
    u = PBM.lih()

    def q(off):
        return struct.unpack("<Q", u[off:off + 8])[0]
    cb = q(0x30)
    be = struct.unpack(">Q", u[cb + 0x428:cb + 0x430])[0] if cb + 0x430 <= len(u) else 0
    shape = {"byte4": u[4], "byte5": u[5], "format": struct.unpack("<H", u[6:8])[0], "len@0x18": q(0x18) == len(u),
             "fih@0x20/0x28": (q(0x20), q(0x28)), "fih magic": bytes(u[0x10000:0x10004]),
             "fih format": struct.unpack("<H", u[0x10006:0x10008])[0], "cnt+len == zip": cb + q(0x38) == q(0x40),
             "zip ends the file": q(0x40) + q(0x48) == len(u), "body end past the end": be > len(u),
             "layout body end": u.layout.get("body_end") == be}
    want = {"byte4": 0, "byte5": 0, "format": 1, "len@0x18": True, "fih@0x20/0x28": (0x10000, 0x10000),
            "fih magic": b"\x7fFIH", "fih format": 3, "cnt+len == zip": True, "zip ends the file": True,
            "body end past the end": True, "layout body end": True}
    C.ok("builder: a LIH is shaped like the measured one", shape == want,
         repr({k: v for k, v in shape.items() if want.get(k) != v}))


# --------------------------------------------------------------------------------------------- #
# style                                                                                           #
# --------------------------------------------------------------------------------------------- #
# An assignment at statement level and every comparison: one space each side, as everywhere else in
# these files (a keyword argument, a default inside brackets and a lambda's parameters go without).
STYLE_ASSIGN = ("=", "+=", "-=", "*=", "/=", "//=", "%=", "|=", "&=", "^=", ">>=", "<<=", "**=", "@=")
STYLE_COMPARE = ("==", "!=", "<", ">", "<=", ">=", "->")


def spacing_slips(text):
    """[(line number, line)] of every assignment or comparison without exactly one space each side.
    An operator that starts or ends a line is judged only on its other side."""
    lines = text.splitlines(True)
    out = []
    depth = 0
    lam = []                    # the bracket depths at which a lambda's parameters are open
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        if t.type == tokenize.NAME and t.string == "lambda":
            lam.append(depth)
        if t.type != tokenize.OP:
            continue
        s = t.string
        if s in ("(", "[", "{"):
            depth += 1
        elif s in (")", "]", "}"):
            depth -= 1
        elif s == ":" and lam and lam[-1] == depth:
            lam.pop()
        elif s in STYLE_COMPARE or (s in STYLE_ASSIGN and (s != "=" or (depth == 0 and not lam))):
            line = lines[t.start[0] - 1]
            before, after = line[:t.start[1]], line[t.end[1]:]
            ok_before = not before.strip() or (before.endswith(" ") and not before.endswith("  "))
            ok_after = not after.strip() or (after.startswith(" ") and not after.startswith("  "))
            if not (ok_before and ok_after):
                out.append((t.start[0], line.strip()))
    return out


def t_style(C, M, PBM):
    for name, text in (("companion/pkg_meta.py", source_of(M)), ("tools/fixtures/pkg_builder.py", source_of(PBM)),
                       ("tools/test_pkg_ps5.py", read_text(os.path.abspath(__file__)))):
        slips = spacing_slips(text)
        C.ok("style: one space each side of every assignment and comparison", not slips,
             "; ".join("%s:%d %s" % (name, n, line[:100]) for n, line in slips[:5]))


# --------------------------------------------------------------------------------------------- #
# runner and perturbations                                                                        #
# --------------------------------------------------------------------------------------------- #
def run_all(M, OLD, PBM=PB, server=None, payloads=None):
    C = Checks()
    for fn, args in ((t_header, (M, C)), (t_parse, (M, C)), (t_complete, (M, C)), (t_ps4, (M, C, OLD)),
                     (t_cost, (M, C, OLD)), (t_callers, (M, C, server, payloads)), (t_builder, (C, PBM)),
                     (t_style, (C, M, PBM))):
        try:
            fn(*args)
        except Exception as e:                                    # noqa: BLE001
            C.ok("%s ran to the end" % fn.__name__, False, repr(e))
    return C


# (what is broken, file, old text, new text, the checks that must go red). old/new may be tuples of
# the same length: every replacement is made, and each must match exactly once.
PERTURBATIONS = [
    ("read_header uses cnt_base = 0 for FIH", "meta",
     'base = struct.unpack("<Q", head[0x58:0x60])[0]', "base = 0",
     ["header: FIH fields", "parse: FIH base", "complete: FIH whole"]),
    ("read_header reads the LIH's CNT offset at 0x58", "meta",
     '"cnt_base": struct.unpack("<Q", head[0x30:0x38])[0],', '"cnt_base": struct.unpack("<Q", head[0x58:0x60])[0],',
     ["header: LIH fields", "parse: LIH update", "complete: LIH whole"]),
    ("entry offsets taken as absolute", "meta",
     "                a = base + off\n", "                a = off\n",
     ["parse: FIH base", "header: FIH fields"]),
    ("an entry past the end of the file is kept", "meta",
     "                if a + esz <= size:\n                    out[eid] = (a, esz)",
     "                if True:\n                    out[eid] = (a, esz)",
     ["header: an entry past the end is skipped"]),
    ("the table read stops after its first block", "meta",
     "        if got < n:\n            break", "        if True:\n            break",
     ["header: a long table is read past its first block"]),
    ("read_header lets exceptions escape", "meta",
     "        return _read_header(_Reader(src, head), size, want_entries)\n    except Exception:",
     "        return _read_header(_Reader(src, head), size, want_entries)\n    except ZeroDivisionError:",
     ["header: never raises"]),
    ("the FIH format word is not checked", "meta",
     "        if fmt != FIH_FORMAT or len(head) < 0x60:", "        if len(head) < 0x60:",
     ["header: malformed files read as nothing"]),
    ("fake read as byte 5 == 0x80", "meta",
     '"fake": head[5] == 0x00,', '"fake": head[5] == 0x80,',
     ["parse: FIH base", "parse: retail package"]),
    ("the add-on rule dropped", "meta",
     "    if content_type in DLC_TYPES:\n        return \"dlc\"", "    if False:\n        return \"dlc\"",
     ["parse: FIH add-on"]),
    ("the application exception of the patch rule dropped", "meta",
     "    if (content_flags & PATCH_FLAGS) and not (content_type == CT_PS5_APP\n"
     "                                              and content_flags & APP_NOT_PATCH_FLAGS):",
     "    if (content_flags & PATCH_FLAGS):",
     ["parse: application with patch bits"]),
    ("the patch-flag rule dropped", "meta",
     "    if (content_flags & PATCH_FLAGS) and not", "    if False and not",
     ["parse: FIH with the patch flag"]),
    ("title ignores defaultLanguage", "meta",
     "        if isinstance(dl, str) and dl:\n            order.append(dl)",
     "        if False:\n            order.append(dl)",
     ["parse: title from the default language"]),
    ("en-US not tried before the first language", "meta",
     '        order.append("en-US")\n', "",
     ["parse: title falls back to en-US"]),
    ("NUL bytes not stripped from param.json", "meta",
     '        raw = bytes(raw or b"").replace(b"\\x00", b"")', '        raw = bytes(raw or b"")',
     ["parse: param.json with a BOM and NULs"]),
    ("the field-by-field fallback dropped", "meta",
     "        for k in _PJ_FALLBACK_KEYS:", "        for k in ():",
     ["parse: param.json that is not JSON"]),
    ("masterVersion fallback dropped", "meta",
     'ver = _pj_str(pj, "contentVersion") or _pj_str(pj, "masterVersion")', 'ver = _pj_str(pj, "contentVersion")',
     ["parse: masterVersion when contentVersion is missing"]),
    ("required firmware printed in decimal", "meta",
     'return "%x.%02x" % ((n >> 56) & 0xFF, (n >> 48) & 0xFF)', 'return "%d.%02d" % ((n >> 56) & 0xFF, (n >> 48) & 0xFF)',
     ["parse: required firmware", "parse: FIH base"]),
    ("origin-param.json (0x2100) not read", "meta",
     "            if not origin and ENTRY_ORIGIN_PARAM_JSON in ents:", "            if False:",
     ["parse: origin version from origin-param.json"]),
    ("install_size not bounded by the file", "meta",
     '"install_size": body_end if (w["wrapper"] == "fih" and base < body_end <= size) else 0,',
     '"install_size": body_end if w["wrapper"] == "fih" else 0,',
     ["parse: install size 0 when the body runs past the end"]),
    ("param.json contentId not preferred", "meta",
     'cid = _pj_str(pj, "contentId") or hdr["content_id"]', 'cid = hdr["content_id"]',
     ["parse: content id from param.json"]),
    ("titleId not upper-cased", "meta",
     'tid = _pj_str(pj, "titleId").upper()', 'tid = _pj_str(pj, "titleId")',
     ["parse: lower-case titleId"]),
    ("FIH TRUNCATED branch dropped", "meta",
     "    if body_end > size:\n        info.update(", "    if False:\n        info.update(",
     ["complete: FIH body cut short"]),
    ("FIH zip end record not required", "meta",
     "    if ZIP_EOCD not in tail:", "    if False:",
     ["complete: FIH without a zip end record is inconclusive"]),
    ("FIH \"CNT past the end\" ignores layout_ok", "meta",
     'if w["layout_ok"] and base > 0 and base + CNT_HEADER_LEN > size:', "if base > 0 and base + CNT_HEADER_LEN > size:",
     ["complete: FIH cut before its CNT, broken layout, stays inconclusive"]),
    ("FIH \"CNT past the end\" branch dropped", "meta",
     'if w["layout_ok"] and base > 0 and base + CNT_HEADER_LEN > size:', "if False:",
     ["complete: FIH cut before its CNT"]),
    ("LIH TRUNCATED branch dropped", "meta",
     '        if w["lih_len"] > size:', "        if False:",
     ["complete: LIH cut short"]),
    ("LIH complete without the CNT", "meta",
     '        elif w["lih_len"] == size and hdr:', '        elif w["lih_len"] == size:',
     ["complete: LIH with an unreadable CNT is inconclusive"]),
    ("PS5 files sent down the PS4 completeness path", "meta",
     "                return _ps5_completeness(f, size, head)\n", "                pass\n",
     ["complete: never bad magic for a PS5 file", "complete: FIH whole"]),
    ("a PS4 VERSION fallback added to the CNT path", "meta",
     '            "version": sfo.get("VERSION") or "",', '            "version": sfo.get("VERSION") or sfo.get("APP_VER") or "",',
     ["ps4: byte for byte against 3.99.5"]),
    ("a CNT result loses origin_version", "meta",
     '    meta["origin_version"] = ""\n    return meta', "    return meta",
     ["ps4: exactly the new keys"]),
    ("a CNT with a PPSA id called PS4", "meta",
     'meta["platform"] = "PS5" if tid.startswith("PPSA") else "PS4"', 'meta["platform"] = "PS4"',
     ["ps4: a CNT with a PPSA title id is PS5"]),
    ("CNT content_type read at 0x70", "meta",
     'meta["content_type"] = struct.unpack(">I", head[0x74:0x78])[0]', 'meta["content_type"] = struct.unpack(">I", head[0x70:0x74])[0]',
     ["ps4: content type and flags from the header"]),
    ("PS4 completeness tail rule loosened", "meta",
     "        if tail and (distinct < 16 or zeros > len(tail) * 0.9):", "        if tail and distinct < 2:",
     ["ps4: pkg_completeness unchanged"]),
    ("PS5 results lose category", "meta",
     '            "category": CATEGORY_BY_KIND[kind],\n', "",
     ["callers: every key the library and the panel read"]),
    ("a UTF-8 BOM not stripped from param.json", "meta",
     '        if raw.startswith(b"\\xef\\xbb\\xbf"):\n            raw = raw[3:]\n', "",
     ["parse: param.json with a BOM and NULs"]),
    ("the title id from the content id dropped", "meta",
     "            m = _TID_IN_CID.search(cid)\n", "            m = None\n",
     ["parse: no param.json", "parse: param.json that is not an object", "parse: content id from param.json"]),
    ("titles not cleaned", "meta",
     '    return clean_text(v) if isinstance(v, str) else ""', '    return v if isinstance(v, str) else ""',
     ["parse: title is cleaned"]),
    ("a JSON array taken as param.json", "meta",
     "            if isinstance(obj, dict):\n                return obj", "            if obj is not None:\n                return obj",
     ["parse: param.json that is not an object"]),
    ("a PS5 icon0 written without the PNG check", "meta",
     "    if blob[:4] == PNG_MAGIC:\n        try:", "    if True:\n        try:",
     ["parse: icon0 only when it is a PNG"]),
    ("PS5 results lose their title id", "meta",
     '            "title_id": tid,\n', '            "title_id": None,\n',
     ["callers: payloads.read_pkg hands the header reading on", "callers: server names a PS5 package from its header"]),
    ("PS5 results carry a size that is not a number", "meta",
     '            "size": size,\n            "icon": icon,\n            "sfo": {},',
     '            "size": {size},\n            "icon": icon,\n            "sfo": {},',
     ["callers: results are JSON", "callers: every key the library and the panel read"]),
    ("FIH complete without a content id", "meta",
     '    if "-" not in hdr["content_id"]:', "    if False:",
     ["complete: FIH without a content id is inconclusive"]),
    ("FIH complete without a body end", "meta",
     '    if not (w["cnt_base"] < body_end <= size):', "    if False:",
     ["complete: FIH without a body end is inconclusive"]),
    ("LIH complete when the file is longer than it says", "meta",
     '        elif w["lih_len"] == size and hdr:', '        elif w["lih_len"] <= size and hdr:',
     ["complete: LIH longer than it says is inconclusive"]),
    ("every file judged as a PS5 package", "meta",
     "            if magic in (PKG_MAGIC_PS5, PKG_MAGIC_PS5_PATCH):\n                # A PS5 package is a real",
     "            if True:\n                # A PS5 package is a real",
     ["complete: a file that is no package is still bad magic", "ps4: pkg_completeness unchanged"]),
    ("a CNT's base read past 0", "meta",
     '"wrapper": "cnt", "cnt_base": 0, "fake": None,', '"wrapper": "cnt", "cnt_base": 0x10, "fake": None,',
     ["header: CNT fields"]),
    ("a read(offset, length) callable read short", "meta",
     "            b = self.src(off, n)", "            b = self.src(off, n // 2 if n > 1 else n)",
     ["header: a file, a callable and bytes agree"]),
    ("the CNT icon0 written one byte short", "meta",
     "            blob = f.read(min(isz, 4 << 20))\n", "            blob = f.read(min(isz, 4 << 20))[:-1]\n",
     ["ps4: byte for byte against 3.99.5"]),
    ("an application read as an add-on", "meta",
     "DLC_TYPES = (0x1B, 0x1C, 0x21)", "DLC_TYPES = (0x1B, 0x1C, 0x21, 0x26)",
     ["parse: application"]),
    ("no first-language fallback for the title", "meta",
     "        for v in lp.values():", "        for v in ():",
     ["parse: title falls back to the first language"]),
    ("an unreadable PS5 header read as an empty package", "meta",
     '        if not hdr or hdr["wrapper"] not in ("fih", "lih"):\n            return None',
     '        if not hdr or hdr["wrapper"] not in ("fih", "lih"):\n            return {"title_id": None, "title": ""}',
     ["parse: an unreadable PS5 header is None"]),
    ("param.json nested too deep raises out of parse_pkg (every guard gone)", "meta",
     ("        except (ValueError, RecursionError):",
      "    except Exception:           # noqa: BLE001\n        return {}",
      "    except Exception:           # noqa: BLE001 - nothing a PS5 file holds may take a scan down",
      "    except Exception:           # noqa: BLE001 - a path or a param.sfo that cannot be read is no package"),
     ("        except ValueError:", "    except OSError:\n        return {}", "    except OSError:", "    except OSError:"),
     ["parse: malformed files never raise"]),
    ("param.json nested too deep: param_json_from_bytes's guards gone", "meta",
     ("        except (ValueError, RecursionError):", "    except Exception:           # noqa: BLE001\n        return {}"),
     ("        except ValueError:", "    except OSError:\n        return {}"),
     ["parse: param.json that is not an object"]),
    ("the builder's PS5 files grow", "builder",
     "icon=PNG_1X1, cnt_offset=0x20000, pjson=None, pjson_extra=None, origin_pjson=None,",
     "icon=PNG_1X1, cnt_offset=0x40000, pjson=None, pjson_extra=None, origin_pjson=None,",
     ["builder: files stay small"]),
    ("the builder's standard_set skips a file", "builder",
     "    for name, data in std.items():\n        out[name] = write(",
     "    for name, data in list(std.items())[1:]:\n        out[name] = write(",
     ["builder: standard_set writes every file"]),
    ("an icon0 write failure escapes _write_icon", "meta",
     "            return extract_icon_to\n        except OSError:\n            return None",
     "            return extract_icon_to\n        except ValueError:\n            return None",
     ["parse: an icon0 that cannot be written is no icon"]),
    ("param.json read without its 1 MiB cap", "meta",
     "PARAM_JSON_CAP = 1 << 20", "PARAM_JSON_CAP = 1 << 22",
     ["parse: param.json is read up to 1 MiB"]),
    ("the builder's runs lose their last byte", "builder",
     "        runs.append([start, bytes(data[start:last + 1]).hex()])", "        runs.append([start, bytes(data[start:last]).hex()])",
     ["builder: runs round-trip"]),
    ("the builder's write does not age the file", "builder",
     "    if age_s:\n", "    if False:\n",
     ["builder: write ages the file"]),
    ("the builder's content ids one character short", "builder",
     '(label + "0" * 16)[:16]', '(label + "0" * 16)[:15]',
     ["builder: content ids are canonical"]),
    ("the builder's ps4_package without the APP_VER key", "builder",
     '    blob = sfo([("APP_VER", "01.00"), ("CATEGORY", "gd"), ("CONTENT_ID", cid), ("TITLE", title),',
     '    blob = sfo([("CATEGORY", "gd"), ("CONTENT_ID", cid), ("TITLE", title),',
     ["builder: ps4_package is test_real_roots's package"]),
    ("a LIH judged by its CNT body end (the patched package's, past the end of the file)", "meta",
     '    if w["wrapper"] == "lih":\n        if w["lih_len"] > size:',
     '    if w["wrapper"] == "lih":\n        if w["lih_len"] > size or (hdr and hdr["body_end"] > size):',
     ["complete: a LIH whose CNT body end lies past the end of the file stays complete", "complete: LIH whole"]),
    ("only 0x21 is an add-on", "meta",
     "DLC_TYPES = (0x1B, 0x1C, 0x21)", "DLC_TYPES = (0x21,)",
     ["parse: FIH add-on"]),
    ("the content id's title id taken before param.json's titleId", "meta",
     '        tid = _pj_str(pj, "titleId").upper()\n        if not tid:\n',
     '        tid = (_TID_IN_CID.search(cid) or [None, ""])[1] or _pj_str(pj, "titleId").upper()\n        if not tid:\n',
     ["parse: titleId before the content id's"]),
    ("install_size lower bound dropped (body_end <= size only)", "meta",
     '(w["wrapper"] == "fih" and base < body_end <= size)', '(w["wrapper"] == "fih" and body_end <= size)',
     ["header: install size only for a body end between the CNT and the end of the file",
      "parse: install size 0 when the body end lies before the CNT"]),
    ("the completeness body-end lower bound taken as 0", "meta",
     '    if not (w["cnt_base"] < body_end <= size):', "    if not (0 < body_end <= size):",
     ["complete: FIH without a body end is inconclusive"]),
    ("origin-param.json taken before originContentVersion", "meta",
     '            origin = _pj_str(pj, "originContentVersion")\n            if not origin and ENTRY_ORIGIN_PARAM_JSON in ents:',
     '            origin = ""\n            if ENTRY_ORIGIN_PARAM_JSON in ents:',
     ["parse: originContentVersion before origin-param.json"]),
    ("the patch rule reads only 0x40000000", "meta",
     "PATCH_FLAGS = 0x40100000", "PATCH_FLAGS = 0x40000000",
     ["parse: FIH with the patch flag"]),
    ("the zip end record looked for only in the last 22 bytes", "meta",
     "    if ZIP_EOCD not in tail:", "    if ZIP_EOCD not in tail[-22:]:",
     ["complete: a zip end record with a long comment still closes the file"]),
    ("the zip end record window one byte too long", "meta",
     "ZIP_EOCD_SPAN = 65557", "ZIP_EOCD_SPAN = 65558",
     ["complete: a zip end record further back than 65,557 bytes does not count"]),
    ("origin version read for every PS5 wrapper", "meta",
     '        if hdr["wrapper"] == "lih":\n            origin = _pj_str(pj, "originContentVersion")',
     '        if True:\n            origin = _pj_str(pj, "originContentVersion")',
     ["parse: origin version only for a LIH"]),
    ("a stated zero firmware read as absent", "meta",
     '        if n < 0:\n            return ""', '        if n <= 0:\n            return ""',
     ["parse: required firmware", "parse: application"]),
    ("the last row of an id wins", "meta",
     "            if eid in HEADER_ENTRIES and eid not in out:", "            if eid in HEADER_ENTRIES:",
     ["header: the first row of an id that fits the file wins"]),
    ("the field-by-field fallback skips originContentVersion and requiredSystemSoftwareVersion", "meta",
     '_PJ_FALLBACK_KEYS = ("titleId", "contentId", "contentVersion", "masterVersion", "titleName",\n'
     '                     "originContentVersion", "requiredSystemSoftwareVersion")',
     '_PJ_FALLBACK_KEYS = ("titleId", "contentId", "contentVersion", "masterVersion", "titleName")',
     ["parse: the field-by-field fallback reads the origin version and the firmware"]),
    ("parse_pkg's guard lets a ValueError out", "meta",
     "    except Exception:           # noqa: BLE001 - a path or a param.sfo that cannot be read is no package",
     "    except (AttributeError, TypeError):",
     ["parse: a path that cannot be opened is None, never an exception"]),
    ("parse_pkg's guard lets a param.sfo's number out", "meta",
     "    except Exception:           # noqa: BLE001 - a path or a param.sfo that cannot be read is no package",
     "    except (OSError, ValueError):",
     ["parse: a PS4 package whose param.sfo holds a number where text belongs is None"]),
    ("parse_pkg opens a PS5 package a second time", "meta",
     "                return _parse_ps5(f, size, head, extract_icon_to)",
     '                return _parse_ps5(open(path, "rb"), size, head, extract_icon_to)',
     ["cost: one open per package"]),
    ("parse_pkg opens a PS4 package a second time", "meta",
     "            meta = _parse_cnt(f, size, extract_icon_to)",
     '            meta = _parse_cnt(open(path, "rb"), size, extract_icon_to)',
     ["cost: one open per package", "cost: a PS4 package costs what it cost in 3.99.5"]),
    ("pkg_completeness walks a PS5 package's entry table", "meta",
     "    hdr = _safe_header(f, size, False, head)", "    hdr = _safe_header(f, size, True, head)",
     ["cost: PS5 completeness reads the head, the CNT and the tail once"]),
    ("a PS5 package's head read twice", "meta",
     "        if 0 <= off and off + n <= len(self.head):", "        if False:",
     ["cost: a PS5 package in four small reads", "cost: PS5 completeness reads the head, the CNT and the tail once"]),
    ("a statement of 3.99.5's CNT reader changed", "meta",
     "        sfo = parse_sfo(f.read(min(esize, 1 << 20)))", "        sfo = parse_sfo(f.read(min(esize, 2 << 20)))",
     ["ps4: the CNT reader is 3.99.5's statements"]),
    ("the builder's LIH body end inside the file", "builder",
     '    struct.pack_into(">Q", block, 0x428, target_end if body_end is None else body_end)',
     '    struct.pack_into(">Q", block, 0x428, end if body_end is None else body_end)',
     ["builder: a LIH is shaped like the measured one"]),
    ("the builder's LIH FIH header 0x100 long", "builder",
     "    fih_len = 0x10000 if cnt_offset >= 0x20000 else", "    fih_len = 0x100 if cnt_offset >= 0x20000 else",
     ["builder: a LIH is shaped like the measured one"]),
    ("the entry table walked to its end", "meta",
     "    while left > 0 and len(out) < len(HEADER_ENTRIES):", "    while left > 0:",
     ["cost: the entry table walk stops once the four entries are found"]),
    ("an assignment loses the space after its =", "meta",
     '    info = {"size": size, "wrapper": w["wrapper"], "cnt_base": w["cnt_base"]}',
     '    info ={"size": size, "wrapper": w["wrapper"], "cnt_base": w["cnt_base"]}',
     ["style: one space each side of every assignment and comparison"]),
    ("a comparison in the builder loses its spaces", "builder",
     '    if wrapper == "lih":', '    if wrapper=="lih":',
     ["style: one space each side of every assignment and comparison"]),
]


def perturb(OLD, only=""):
    meta_text = read_text(os.path.join(COMPANION, "pkg_meta.py"))
    builder_text = read_text(os.path.join(HERE, "fixtures", "pkg_builder.py"))
    import payloads
    import server
    callers = {"server": server, "payloads": payloads}
    base = run_all(load_module("pkg_meta_clean", meta_text), OLD, **callers)
    if base.failed:
        print("the clean run is red - fix that first:", sorted(base.failed))
        return 1
    bad = 0
    chosen = [p for p in PERTURBATIONS if only.lower() in p[0].lower()]
    if not chosen:
        print("no perturbation matches %r" % only)
        return 1
    for what, target, old, new, must in chosen:
        text = meta_text if target == "meta" else builder_text
        pairs = list(zip(old, new)) if isinstance(old, tuple) else [(old, new)]
        counts = [text.count(o) for o, _n in pairs]
        if counts != [1] * len(pairs):
            print("PERTURBATION DID NOT MATCH (%r times): %s" % (counts, what))
            bad += 1
            continue
        for o, n in pairs:
            text = text.replace(o, n)
        try:
            if target == "meta":
                C = run_all(load_module("pkg_meta_perturbed", text), OLD, **callers)
            else:
                C = run_all(load_module("pkg_meta_clean", meta_text), OLD,
                            PBM=load_module("pkg_builder_perturbed", text), **callers)
        except Exception as e:                                    # noqa: BLE001
            print("PERTURBATION BROKE THE RUN: %s (%r)" % (what, e))
            bad += 1
            continue
        missing = [m for m in must if m not in C.failed]
        unknown = [m for m in must if m not in base.names]
        if missing or unknown:
            print("STILL GREEN: %s -> %s%s" % (what, ", ".join(missing),
                                               (" (no such check: %s)" % ", ".join(unknown)) if unknown else ""))
            bad += 1
        else:
            print("red as it must be: %s -> %s" % (what, ", ".join(must)))
    print("\nperturbations: %d, still green or unmatched: %d" % (len(chosen), bad))
    return 1 if bad else 0


def main():
    src, where = reference_source()
    OLD = load_module("pkg_meta_3995", src)
    try:
        for a in sys.argv[1:]:
            if a == "--perturb" or a.startswith("--perturb="):
                return perturb(OLD, a.partition("=")[2])
        import pkg_meta as M
        import payloads
        import server
        C = run_all(M, OLD, server=server, payloads=payloads)
        # The two "[by hand]" lines are perturbations of main() itself, made in memory from outside.
        recorded = [l[len("# PERTURBED: "):].split(" -> ")[0]
                    for l in read_text(os.path.abspath(__file__)).splitlines()
                    if l.startswith("# PERTURBED: ") and not l.startswith("# PERTURBED: [by hand]")]
        listed = [p[0] for p in PERTURBATIONS]
        C.ok("self: every perturbation is recorded at the top of this file", recorded == listed,
             "the # PERTURBED lines and PERTURBATIONS differ: %r" % sorted(set(recorded) ^ set(listed)))
        if where == "git":
            C.ok("ps4: the kept 3.99.5 copy is 3.99.5's file", src.replace("\r\n", "\n") == REF_SOURCE,
                 "the copy at the end of this file differs from git show %s" % REF_SHA)
        for name in sorted(C.failed):
            print("FAIL %s: %s" % (name, " | ".join(d for d in C.failed[name] if d)[:600]))
        print("reference: 3.99.5's pkg_meta from %s" % where)
        if C.failed:
            print("test_pkg_ps5: %d of %d checks failed (%d groups)" % (
                sum(len(v) for v in C.failed.values()), C.n, len(C.failed)))
            return 1
        print("test_pkg_ps5: OK (%d checks, %d groups)" % (C.n, len(C.names)))
        return 0
    finally:
        shutil.rmtree(WORK, ignore_errors=True)


# 3.99.5's companion/pkg_meta.py (git show 8401f8a:companion/pkg_meta.py), kept so this test still
# compares against it where that history is not there (a copy of the repository without it). When it is
# there, main() requires this copy to be exactly that file.
REF_SOURCE = r'''#!/usr/bin/env python3
"""
Real PS4 PKG / param.sfo reader.  No external deps.

parse_pkg(path) -> dict with title_id, content_id, title, kind, app_ver, version,
region, size  (or None if the file can't be read as a PKG).
Optionally extracts icon0.png (real box art) to a cache path.

Verified against retail fpkgs (e.g. DARK SOULS: REMASTERED CUSA08692).
PKG header is big-endian; param.sfo is little-endian. param.sfo (entry id 0x1000)
and icon0.png (entry id 0x1200) are stored plaintext in scene fpkgs.
"""
import os
import struct

PKG_MAGIC = 0x7F434E54          # \x7FCNT  - PS4 fPKG
PKG_MAGIC_PS5 = 0x7F464948      # \x7FFIH  - PS5 package: a DIFFERENT
                                #            container, not a broken PS4 one
SFO_MAGIC = b"\x00PSF"
ENTRY_PARAM_SFO = 0x1000
ENTRY_ICON0 = 0x1200
PNG_MAGIC = b"\x89PNG"

REGION_BY_PREFIX = {"U": "US", "E": "EU", "J": "JP", "H": "ASIA", "K": "KR", "I": "INT"}


def _find_entries(f, wanted):
    """Return {entry_id: (offset, size)} for the wanted entry ids."""
    f.seek(0)
    head = f.read(0x30)
    if len(head) < 0x30 or struct.unpack(">I", head[:4])[0] != PKG_MAGIC:
        return None
    entry_count = struct.unpack(">I", head[0x10:0x14])[0]
    table_off = struct.unpack(">I", head[0x18:0x1C])[0]
    if entry_count > 100000:
        return None
    f.seek(table_off)
    table = f.read(entry_count * 32)
    out = {}
    for i in range(entry_count):
        e = table[i * 32:(i + 1) * 32]
        if len(e) < 24:
            break
        eid, _fn, _f1, _f2, off, size = struct.unpack(">IIIIII", e[:24])
        if eid in wanted:
            out[eid] = (off, size)
    return out


def parse_sfo(blob):
    """param.sfo bytes -> {KEY: value}."""
    if blob[:4] != SFO_MAGIC:
        return {}
    key_tbl = struct.unpack("<I", blob[8:12])[0]
    data_tbl = struct.unpack("<I", blob[12:16])[0]
    n = struct.unpack("<I", blob[16:20])[0]
    result = {}
    for i in range(n):
        base = 0x14 + i * 16
        rec = blob[base:base + 16]
        if len(rec) < 16:
            break
        ko, fmt, ln, _mx, do = struct.unpack("<HHIII", rec)
        try:
            key_end = blob.index(b"\x00", key_tbl + ko)
            key = blob[key_tbl + ko:key_end].decode("utf-8", "replace")
        except ValueError:
            continue
        raw = blob[data_tbl + do:data_tbl + do + ln]
        if fmt == 0x0404:                       # int32
            val = struct.unpack("<I", raw[:4])[0] if len(raw) >= 4 else 0
        else:                                   # utf-8 string
            val = clean_text(raw.split(b"\x00")[0].decode("utf-8", "replace"))
        result[key] = val
    return result


def clean_text(s):
    # drop the U+FFFD replacement char and control chars, collapse whitespace
    s = "".join(ch for ch in s if (ch == "\n" or ord(ch) >= 0x20) and ord(ch) != 0xFFFD)
    return " ".join(s.split()).strip()


def kind_from_category(cat):
    cat = (cat or "").lower()
    if cat.startswith("gp"):
        return "update"
    if cat.startswith("ac"):
        return "dlc"
    return "base"


def region_from_content_id(cid):
    if cid and len(cid) >= 1:
        return REGION_BY_PREFIX.get(cid[0].upper(), "—")
    return "—"


def parse_pkg(path, extract_icon_to=None):
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            wanted = {ENTRY_PARAM_SFO}
            if extract_icon_to:
                wanted.add(ENTRY_ICON0)
            entries = _find_entries(f, wanted)
            if not entries or ENTRY_PARAM_SFO not in entries:
                return None
            off, esize = entries[ENTRY_PARAM_SFO]
            f.seek(off)
            sfo = parse_sfo(f.read(min(esize, 1 << 20)))
            if not sfo:
                return None

            icon = None
            if extract_icon_to and ENTRY_ICON0 in entries:
                io, isz = entries[ENTRY_ICON0]
                f.seek(io)
                blob = f.read(min(isz, 4 << 20))
                if blob[:4] == PNG_MAGIC:
                    try:
                        os.makedirs(os.path.dirname(extract_icon_to), exist_ok=True)
                        with open(extract_icon_to, "wb") as ic:
                            ic.write(blob)
                        icon = extract_icon_to
                    except OSError:
                        icon = None

        cat = sfo.get("CATEGORY", "")
        cid = sfo.get("CONTENT_ID", "")
        return {
            "title_id": sfo.get("TITLE_ID") or (cid.split("-")[1].split("_")[0] if "-" in cid else None),
            "content_id": cid,
            "title": sfo.get("TITLE") or sfo.get("TITLE_00") or "",
            "category": cat,
            "kind": kind_from_category(cat),
            "app_ver": sfo.get("APP_VER") or sfo.get("VERSION") or "",
            "version": sfo.get("VERSION") or "",
            "region": region_from_content_id(cid),
            "size": size,
            "icon": icon,
            "sfo": sfo,
        }
    except (OSError, struct.error, ValueError):
        return None


def pkg_completeness(path):
    """Structural completeness check WITHOUT decrypting: PKG magic, a content_id, and the encrypted pfs
    image (offset @0x410, size @0x418) ending exactly at EOF, plus a high-entropy tail (truncation / zero-pad
    guard). Returns {complete, confident, reason, ...}. Only a *confident* False (bad magic / truncated /
    missing content_id) should ever block an install; anything inconclusive returns confident=False so the
    caller proceeds. Offsets verified live against DARK SOULS: REMASTERED (CUSA08692). [B7]"""
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            head = f.read(0x420)
            if size > 65536:
                f.seek(size - 65536)
                tail = f.read(65536)
            else:
                f.seek(0)
                tail = f.read(size)
    except OSError as e:
        return {"complete": False, "confident": False, "reason": "read error: %s" % e, "size": 0}
    magic = struct.unpack(">I", head[:4])[0] if len(head) >= 4 else 0
    if magic == PKG_MAGIC_PS5:
        # A PS5 package is a real, valid package - it simply is not a PS4 fPKG, so none of the
        # offsets below mean anything in it and we must not pretend to judge it. Saying
        # confident=True here labelled every PS5 update and DLC "bad PKG magic (not a .pkg)":
        # harmless while integrity.on_local_corrupt is "warn", but with it set to "block" it would
        # have refused to install any PS5 add-on at all. Inconclusive is the honest answer.
        return {"complete": True, "confident": False,
                "reason": "PS5 package (7F 46 49 48) - structure not parsed", "size": size}
    if len(head) < 0x420 or magic != PKG_MAGIC:
        return {"complete": False, "confident": True, "reason": "bad PKG magic (not a .pkg)", "size": size}
    content_id = head[0x40:0x40 + 36].split(b"\x00")[0].decode("ascii", "replace")
    if not content_id or "-" not in content_id:
        return {"complete": False, "confident": True, "reason": "missing content_id",
                "size": size, "content_id": content_id}
    pfs_off = struct.unpack(">Q", head[0x410:0x418])[0]
    pfs_size = struct.unpack(">Q", head[0x418:0x420])[0]
    info = {"size": size, "content_id": content_id, "pfs_offset": pfs_off,
            "pfs_size": pfs_size, "pfs_end": pfs_off + pfs_size}
    if pfs_off and pfs_size:
        if pfs_off + pfs_size > size:
            info.update(complete=False, confident=True,
                        reason="TRUNCATED: pfs image runs %d bytes past end of file" % (pfs_off + pfs_size - size))
            return info
        distinct = len(set(tail)) if tail else 0
        zeros = tail.count(0) if tail else 0
        if tail and (distinct < 16 or zeros > len(tail) * 0.9):
            info.update(complete=False, confident=True,
                        reason="tail looks padded/truncated (%d distinct bytes, %d%% zero)"
                               % (distinct, int(100 * zeros / len(tail))))
            return info
        info.update(complete=True, confident=True, reason="complete (pfs image fits + tail high-entropy)")
        return info
    info.update(complete=True, confident=False, reason="no pfs image fields — completeness inconclusive")
    return info


if __name__ == "__main__":
    import sys
    import json
    for arg in sys.argv[1:]:
        m = parse_pkg(arg)
        if m:
            m.pop("sfo", None)
            print(json.dumps(m, indent=2, ensure_ascii=False))
        else:
            print("could not parse:", arg)
'''


if __name__ == "__main__":
    sys.exit(main())
