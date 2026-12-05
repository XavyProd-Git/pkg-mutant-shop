# -*- coding: utf-8 -*-
"""Synthetic PS4 and PS5 package files for tests - the one shared builder.

Every byte is made here, from the layouts companion/pkg_meta.py documents (measured on real
packages); nothing commercial is copied, ever. The files are small - a PS5 package is about 140 KB -
so a test can write dozens of them into a temporary folder.

    sys.path.insert(0, os.path.join(<repo>, "tools", "fixtures"))
    import pkg_builder as PB

    data = PB.fih(title_id="PPSA30552", title="Test Game")
    data.facts     what a reader must return for it: title_id, content_id, title, kind, category,
                   version, app_ver, platform, wrapper, content_type, content_flags, install_size,
                   fake, required_fw, origin_version, region, size, has_icon
    data.layout    where things are: cnt_base, table_off, body_end, entries {id: (abs, size)}, ...
    PB.write(path, data, age_s=7200)      writes it (mtime aged by age_s seconds when given)

The facts describe what the builder was asked to write. A package given its own param.json bytes
(pjson=...) carries the facts of an EMPTY param.json; a test that puts readable bytes there states its
own expectations. Slicing a Built (truncated(), with_bytes()) gives plain bytes: the facts no longer hold.

BUILDERS - each returns a Built (bytes with .facts and .layout):
    cnt(...)     PS4 package: \\x7FCNT at 0, param.sfo (entry 0x1000), icon0 (0x1200) and a
                 pseudo-random pfs image at the end whose offset/size the header holds (0x410/0x418)
    fih(...)     PS5 package: \\x7FFIH wrapper (format 3, byte 5 = 0x00 fake / 0x80 retail, image at
                 0x10000, CNT offset at LE u64 0x58), the CNT at cnt_offset with param.json (0x2000),
                 icon0 (0x1200), the body end at CNT 0x428, then a stored zip that ends the file
    lih(...)     PS5 update, shaped like the measured one: \\x7FLIH wrapper (bytes 4/5 zero, format
                 1, file length at LE u64 0x18, the patched package's FIH header at 0x20/0x28 -
                 0x10000 bytes, CNT at 0x30, zip at 0x40), param.json with originContentVersion
                 and an origin-param.json (0x2100); its CNT body end (0x428) is the PATCHED
                 package's, past the end of the file
    ps4_package(title, tid, size=0x8000)
                 the PS4 package tools/test_real_roots.py builds inline, byte for byte (drop-in)

PIECES:   PNG_1X1, sfo(pairs), param_json(...), stored_zip(files, comment), content_id(tid, label, publisher),
          noise(n, seed), region_of(cid)
VARIANTS: truncated(data, keep), with_bytes(data, offset, raw), malformed() -> {name: bytes}
          malformed(): empty, three_bytes, fih_magic_only, lih_magic_only, fih_format_0,
          fih_cnt_at_0, fih_cnt_huge, fih_cnt_not_cnt, fih_entries_huge, fih_table_past_eof,
          fih_pjson_past_eof, fih_pjson_garbage (not JSON, its fields still readable one by one),
          fih_pjson_list, fih_pjson_deep, lih_format_2, cnt_tiny, cnt_count_huge, cnt_sfo_past_eof,
          cnt_bad_sfo, cnt_table_past_eof, random_4k, ps3_pkg, zip
SETS:     standard() -> {file name: Built}: ps5_base.pkg (FIH game PPSA30552), ps5_dlc.pkg (0x21),
          ps5_patch_flag.pkg (FIH with the patch flag), ps5_app.pkg (0x26, MOUU12023),
          ps5_retail.pkg (byte 5 = 0x80, PPSA04239), ps5_update.pkg (LIH, PPSA30552),
          ps4_base.pkg / ps4_update.pkg / ps4_dlc.pkg (CUSA00002: gd / gp / ac)
          standard_set(dirpath, age_s=None) -> {file name: path}: those, plus
          ps5_base_truncated.pkg (cut 0x100 bytes before its body end) and
          ps5_update_truncated.pkg (16 bytes short of the length its header states)
RUNS:     to_runs(data) / from_runs(size, runs) - the sparse [[offset, hex]] shape of
          tools/fixtures/filetype_cases.json

Content types: PS4 0x1A (game / update), 0x1B (add-on); PS5 0x20 game, 0x21 add-on, 0x26 app.
PS5 update flags: content_flags & 0x40100000.
"""
import hashlib
import io
import json
import os
import re
import struct
import time
import zipfile

CNT_MAGIC = b"\x7fCNT"
FIH_MAGIC = b"\x7fFIH"
LIH_MAGIC = b"\x7fLIH"
E_NAMES, E_SFO, E_ICON0, E_PJSON, E_ORIGIN_PJSON = 0x0200, 0x1000, 0x1200, 0x2000, 0x2100

CT_PS4_GAME, CT_PS4_ADDON = 0x1A, 0x1B
CT_PS5_GAME, CT_PS5_ADDON, CT_PS5_APP = 0x20, 0x21, 0x26
PS5_FLAGS_BASE = 0x0A020000            # measured on real PS5 base packages
PS5_FLAGS_PATCH = 0x4A420000           # measured on a real PS5 update (patch bit 0x40000000)
FW_12_40 = "0x1240000000000000"
FW_4_00 = "0x0400000000000000"

# A valid 1x1 PNG (8-bit RGBA), built once from its chunks.
def _png_1x1():
    import zlib

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0)
    idat = zlib.compress(b"\x00\x20\x40\x60\xff")
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


PNG_1X1 = _png_1x1()
REGION_BY_PREFIX = {"U": "US", "E": "EU", "J": "JP", "H": "ASIA", "K": "KR", "I": "INT"}


class Built(bytes):
    """Package bytes, plus .facts (what a reader must return) and .layout (where things are)."""

    def __new__(cls, data, facts=None, layout=None):
        b = bytes.__new__(cls, data)
        b.facts = dict(facts or {})
        b.layout = dict(layout or {})
        return b


# --------------------------------------------------------------------------------------------- #
# Pieces                                                                                          #
# --------------------------------------------------------------------------------------------- #
def noise(n, seed=b"pms"):
    """n deterministic pseudo-random bytes (high entropy, never all zero)."""
    out = bytearray()
    i = 0
    while len(out) < n:
        out += hashlib.sha256(seed + struct.pack("<I", i)).digest()
        i += 1
    return bytes(out[:n])


def _align(n, a):
    return (n + a - 1) // a * a


def content_id(tid, label="PMSFIXTURE", publisher="UP9999"):
    """A canonical 36-character content id: UP9999-PPSA30552_00-PMSFIXTURE000000."""
    return "%s-%s_00-%s" % (publisher, tid, (label + "0" * 16)[:16])


def region_of(cid):
    return REGION_BY_PREFIX.get((cid or "?")[0].upper(), "—") if cid else "—"


def sfo(pairs):
    """param.sfo bytes from [(KEY, value)]: a str is utf-8 (format 0x0204), an int is int32 (0x0404).
    For string-only pairs the bytes equal tools/test_real_roots.py's _sfo."""
    keys, data, index = b"", b"", b""
    for k, v in pairs:
        ko = len(keys)
        keys += k.encode("ascii") + b"\0"
        if isinstance(v, int):
            raw, fmt = struct.pack("<I", v & 0xFFFFFFFF), 0x0404
            mx = 4
        else:
            raw, fmt = v.encode("utf-8") + b"\0", 0x0204
            mx = (len(raw) + 3) & ~3
        index += struct.pack("<HHIII", ko, fmt, len(raw), mx, len(data))
        data += raw.ljust(mx, b"\0")
    keys = keys.ljust((len(keys) + 3) & ~3, b"\0")
    key_tbl = 0x14 + len(index)
    data_tbl = key_tbl + len(keys)
    return b"\0PSF" + struct.pack("<IIII", 0x101, key_tbl, data_tbl, len(pairs)) + index + keys + data


def param_json(title_id="PPSA30552", cid=None, titles=None, default_language="en-US",
               content_version="01.000.000", master_version="01.00", required_fw=FW_12_40,
               extra=None):
    """A PS5 param.json, laid out like the real ones (two-space indent, CRLF). None omits a key;
    titles is {language: titleName} (default {"en-US": "Test Game"})."""
    loc = {}
    if default_language is not None:
        loc["defaultLanguage"] = default_language
    for lang, name in (titles if titles is not None else {"en-US": "Test Game"}).items():
        loc[lang] = {"titleName": name}
    obj = {"applicationCategoryType": 0,
           "contentId": cid if cid is not None else content_id(title_id or "PPSA00000"),
           "contentVersion": content_version,
           "localizedParameters": loc,
           "masterVersion": master_version,
           "requiredSystemSoftwareVersion": required_fw,
           "titleId": title_id}
    obj.update(extra or {})
    obj = {k: v for k, v in obj.items() if v is not None}
    return json.dumps(obj, indent=2, ensure_ascii=False).replace("\n", "\r\n").encode("utf-8") + b"\r\n"


def stored_zip(files=None, comment=b""):
    """A stored (uncompressed) zip whose end record closes it - the SI tail of a PS5 package.
    comment (up to 65,535 bytes) follows the 22-byte end record, so the record sits that much
    further from the end of the file."""
    files = files if files is not None else {"naps_meta_0.dat": noise(96, b"naps"),
                                             "playgo-chunk.dat": noise(64, b"playgo")}
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_STORED) as z:
        for name, blob in files.items():
            zi = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            z.writestr(zi, blob)
        if comment:
            z.comment = comment
    return bio.getvalue()


def _title_fact(titles, default_language):
    t = titles or {}
    for lang in (default_language, "en-US"):
        if lang in t and " ".join(str(t[lang]).split()):
            return " ".join(str(t[lang]).split())
    for v in t.values():
        if " ".join(str(v).split()):
            return " ".join(str(v).split())
    return ""


def _fw_fact(v):
    """requiredSystemSoftwareVersion -> "12.40"; a stated zero is "0.00"; absent or unreadable "" """
    if v is None or isinstance(v, bool):
        return ""
    try:
        if isinstance(v, str):
            s = v.strip()
            n = int(s, 16) if s[:2].lower() == "0x" else int(s, 10)
        else:
            n = int(v)
    except ValueError:
        return ""
    return "" if n < 0 else "%x.%02x" % ((n >> 56) & 0xFF, (n >> 48) & 0xFF)


# --------------------------------------------------------------------------------------------- #
# The CNT container (both consoles)                                                               #
# --------------------------------------------------------------------------------------------- #
def _cnt_block(cid, ctype, cflags, entries, table_rel=0x1000, data_rel=None, pfs=(0, 0),
               count=None, data_order=None):
    """A CNT container as bytes, entry offsets RELATIVE to its own start.

    entries: [(id, bytes)] in table order - an id may repeat: every row gets its own bytes, and the
    returned map keeps the FIRST row of an id, the one a reader takes; data_order: the ids whose bytes
    are laid out first, in that order (the rest follow in table order). data_rel defaults to 0x2000,
    or the first 0x1000 boundary after a longer table. Returns (block, {id: (rel offset, size)})."""
    if data_rel is None:
        data_rel = max(0x2000, _align(table_rel + 32 * len(entries), 0x1000))
    data = bytearray()
    rows = [None] * len(entries)
    order = [i for e in (data_order or ()) for i, (eid, _b) in enumerate(entries) if eid == e]
    first = set(order)
    order += [i for i in range(len(entries)) if i not in first]
    for i in order:
        blob = entries[i][1]
        rows[i] = (data_rel + len(data), len(blob))
        data += blob
        data += b"\0" * (_align(len(data), 16) - len(data))
    table = bytearray()
    placed = {}
    for i, (eid, _blob) in enumerate(entries):
        off, size = rows[i]
        table += struct.pack(">IIIIII", eid, 0, 0, 0, off, size) + b"\0" * 8
        placed.setdefault(eid, rows[i])
    block = bytearray(data_rel + len(data))
    block[0:4] = CNT_MAGIC
    struct.pack_into(">I", block, 0x10, len(entries) if count is None else count)
    struct.pack_into(">I", block, 0x18, table_rel)
    c = cid.encode("ascii")[:36]
    block[0x40:0x40 + len(c)] = c
    struct.pack_into(">I", block, 0x74, ctype)
    struct.pack_into(">I", block, 0x78, cflags)
    struct.pack_into(">QQ", block, 0x410, pfs[0], pfs[1])
    block[table_rel:table_rel + len(table)] = table
    block[data_rel:data_rel + len(data)] = data
    return block, placed


def cnt(title="Test Game", title_id="CUSA00001", cid=None, category="gd", app_ver="01.00",
        version="01.00", sfo_extra=(), icon=PNG_1X1, content_type=None, content_flags=0,
        pfs_size=0x10000, sfo_bytes=None):
    """A PS4 package (\\x7FCNT at 0). Pass None for a field to leave it out of param.sfo.

    pfs_size > 0 appends that many pseudo-random bytes and records them at 0x410/0x418, which is what
    pkg_completeness calls "complete"; 0 leaves both fields zero ("inconclusive")."""
    cid = cid if cid is not None else content_id(title_id or "CUSA00000", "PMSPS4" + (category or "gd").upper())
    pairs = [(k, v) for k, v in (("APP_VER", app_ver), ("CATEGORY", category), ("CONTENT_ID", cid),
                                 ("TITLE", title), ("TITLE_ID", title_id), ("VERSION", version))
             if v is not None] + list(sfo_extra)
    blob = sfo_bytes if sfo_bytes is not None else sfo(pairs)
    ctype = content_type if content_type is not None else (CT_PS4_ADDON if (category or "").startswith("ac")
                                                           else CT_PS4_GAME)
    entries = [(E_SFO, blob)] + ([(E_ICON0, icon)] if icon is not None else [])
    block, placed = _cnt_block(cid, ctype, content_flags, entries)
    pfs_off = _align(len(block), 0x1000) if pfs_size else 0
    if pfs_size:
        struct.pack_into(">QQ", block, 0x410, pfs_off, pfs_size)
        block += b"\0" * (pfs_off - len(block)) + noise(pfs_size, b"pfs4" + cid.encode())
    kind = "update" if (category or "").lower().startswith("gp") else (
        "dlc" if (category or "").lower().startswith("ac") else "base")
    tid_fact = title_id or (cid.split("-")[1].split("_")[0] if "-" in cid else None)
    facts = {"title_id": tid_fact, "content_id": cid, "title": " ".join((title or "").split()),
             "category": category or "", "kind": kind, "app_ver": app_ver or version or "",
             "version": version or "", "region": region_of(cid), "size": len(block),
             "platform": "PS5" if str(tid_fact or "").upper().startswith("PPSA") else "PS4",
             "wrapper": "cnt", "format": "pkg", "content_type": ctype, "content_flags": content_flags,
             "install_size": 0, "fake": None, "required_fw": "", "origin_version": "",
             "has_icon": icon is not None}
    layout = {"cnt_base": 0, "table_off": 0x1000, "pfs_offset": pfs_off, "pfs_size": pfs_size,
              "entries": placed}
    return Built(bytes(block), facts, layout)


def ps4_package(title, tid, size=0x8000):
    """The PS4 package tools/test_real_roots.py builds inline: one entry (param.sfo), byte for byte."""
    cid = ("UP9999-%s_00-PMSREALROOTS%s" % (tid, "0" * 16))[:36]
    blob = sfo([("APP_VER", "01.00"), ("CATEGORY", "gd"), ("CONTENT_ID", cid), ("TITLE", title),
                ("TITLE_ID", tid), ("VERSION", "01.00")])
    buf = bytearray(size)
    struct.pack_into(">I", buf, 0, 0x7F434E54)
    struct.pack_into(">I", buf, 0x10, 1)
    struct.pack_into(">I", buf, 0x18, 0x2000)
    buf[0x40:0x40 + len(cid)] = cid.encode("ascii")
    struct.pack_into(">IIIIII", buf, 0x2000, 0x1000, 0, 0, 0, 0x3000, len(blob))
    buf[0x3000:0x3000 + len(blob)] = blob
    facts = {"title_id": tid, "content_id": cid, "title": title, "category": "gd", "kind": "base",
             "app_ver": "01.00", "version": "01.00", "region": region_of(cid), "size": size,
             "platform": "PS5" if tid.upper().startswith("PPSA") else "PS4", "wrapper": "cnt",
             "format": "pkg", "content_type": 0, "content_flags": 0, "install_size": 0, "fake": None,
             "required_fw": "", "origin_version": "", "has_icon": False}
    return Built(bytes(buf), facts, {"cnt_base": 0, "table_off": 0x2000,
                                     "entries": {0x1000: (0x3000, len(blob))}})


# --------------------------------------------------------------------------------------------- #
# PS5                                                                                             #
# --------------------------------------------------------------------------------------------- #
# Table order is by id; the bytes lie param.json first and icon0 last, as in the real packages
# (param.json at CNT+0x3e40, icon0 at CNT+0x7cc010 on one of them).
PS5_DATA_ORDER = (E_NAMES, E_PJSON, E_ORIGIN_PJSON, E_ICON0)


def _ps5_entries(pj, icon, origin_pj, extra=(), late=()):
    names = b"\0param.json\0icon0.png\0" + (b"origin-param.json\0" if origin_pj is not None else b"")
    out = list(extra) + [(E_NAMES, names)]
    if icon is not None:
        out.append((E_ICON0, icon))
    if pj is not None:
        out.append((E_PJSON, pj))
    if origin_pj is not None:
        out.append((E_ORIGIN_PJSON, origin_pj))
    return out + list(late)


def _ps5_facts(wrapper, title_id, cid, titles, default_language, content_version, master_version,
               required_fw, ctype, cflags, size, install_size, fake, origin_version, icon, kind):
    ver = content_version or master_version or ""
    return {"title_id": title_id, "content_id": cid, "title": _title_fact(titles, default_language),
            "category": {"update": "gp", "dlc": "ac", "base": "gd"}[kind], "kind": kind,
            "app_ver": ver, "version": ver, "region": region_of(cid), "size": size,
            "platform": "PS5", "wrapper": wrapper, "format": "pkg", "content_type": ctype,
            "content_flags": cflags, "install_size": install_size, "fake": fake,
            "required_fw": _fw_fact(required_fw), "origin_version": origin_version or "",
            "has_icon": icon is not None}


def _kind(wrapper, ctype, cflags):
    if wrapper == "lih":
        return "update"
    if (cflags & 0x40100000) and not (ctype == CT_PS5_APP and cflags & 0x40400000):
        return "update"
    if ctype in (0x1B, 0x1C, 0x21):
        return "dlc"
    return "base"


def fih(title_id="PPSA30552", title="Test Game", titles=None, default_language="en-US", cid=None,
        content_type=CT_PS5_GAME, content_flags=PS5_FLAGS_BASE, fake=True, fmt=3,
        content_version="01.000.000", master_version="01.00", required_fw=FW_12_40,
        icon=PNG_1X1, cnt_offset=0x20000, pjson=None, pjson_extra=None, origin_pjson=None,
        zip_files=None, layout_ok=True, body_end=None, entry_count=None, extra_entries=(),
        late_entries=(), zip_comment=b""):
    """A PS5 package (\\x7FFIH).

    titles {language: name} overrides title; pjson: None generates param.json from the arguments,
    bytes put exactly those bytes in entry 0x2000, False leaves the entry out; pjson_extra adds keys
    to the generated one; origin_pjson (bytes) adds entry 0x2100; layout_ok False makes the image
    size at 0x18 disagree with the CNT offset; body_end overrides CNT 0x428 (an absolute offset);
    entry_count overrides the CNT's entry count; icon None leaves icon0 out; extra_entries
    [(id, bytes)] go into the table BEFORE the package's own (ids other than 0x0200, 0x1000, 0x1200,
    0x2000, 0x2100 - a long table puts the wanted rows past the first block a reader takes);
    late_entries [(id, bytes)] go AFTER them and may repeat one of their ids (a second param.json
    row, say - the facts stay those of the first); zip_comment puts that comment after the closing
    zip's end record."""
    titles = titles if titles is not None else {default_language or "en-US": title}
    cid = cid if cid is not None else content_id(title_id or "PPSA00000",
                                                 {0x21: "PMSADDON", 0x26: "PMSAPP"}.get(content_type, "PMSGAME"))
    if pjson is False:
        pj = None
    elif pjson is not None:
        pj = pjson
    else:
        pj = param_json(title_id, cid, titles, default_language, content_version, master_version,
                        required_fw, pjson_extra)
    block, placed = _cnt_block(cid, content_type, content_flags,
                               _ps5_entries(pj, icon, origin_pjson, extra_entries, late_entries),
                               pfs=(0x10000, cnt_offset - 0x10000), count=entry_count,
                               data_order=PS5_DATA_ORDER)
    end = cnt_offset + _align(len(block), 0x10)
    struct.pack_into(">Q", block, 0x428, end if body_end is None else body_end)
    tail = stored_zip(zip_files, zip_comment)
    head = bytearray(0x10000)
    head[0:4] = FIH_MAGIC
    head[4] = 1
    head[5] = 0x00 if fake else 0x80
    struct.pack_into("<H", head, 6, fmt)
    struct.pack_into("<QQ", head, 0x10, 0x10000, (cnt_offset - 0x10000) + (0 if layout_ok else 0x1000))
    struct.pack_into("<Q", head, 0x58, cnt_offset)
    out = (bytes(head) + noise(cnt_offset - 0x10000, b"image" + cid.encode()) + bytes(block)
           + b"\0" * (end - cnt_offset - len(block)) + tail)
    install = (end if body_end is None else body_end)
    install = install if cnt_offset < install <= len(out) else 0
    kind = _kind("fih", content_type, content_flags)
    if pjson is None:
        facts = _ps5_facts("fih", title_id, cid, titles, default_language, content_version,
                           master_version, required_fw, content_type, content_flags, len(out),
                           install, bool(fake), "", icon, kind)
    else:
        # Given param.json bytes (or none at all): the facts are those of an EMPTY param.json - the
        # title id from the content id, no title, no version. A test that puts readable bytes there
        # states its own expectations.
        m = re.search(r"-([A-Z]{4}\d{5})_", cid)
        facts = _ps5_facts("fih", m.group(1) if m else None, cid, {}, None, "", "", None,
                           content_type, content_flags, len(out), install, bool(fake), "", icon, kind)
    layout = {"cnt_base": cnt_offset, "table_off": 0x1000, "body_end": end if body_end is None else body_end,
              "zip_offset": end, "zip_size": len(tail),
              "entries": {k: (cnt_offset + o, s) for k, (o, s) in placed.items()}}
    return Built(out, facts, layout)


def lih(title_id="PPSA30552", title="Test Game", titles=None, default_language="en-US", cid=None,
        content_type=CT_PS5_GAME, content_flags=PS5_FLAGS_PATCH, fmt=1,
        content_version="01.000.001", master_version="01.00", origin_version="01.000.000",
        required_fw=FW_12_40, icon=PNG_1X1, cnt_offset=0x20000, pjson=None, origin_pjson=True,
        zip_files=None, lih_len=None, body_end=None):
    """A PS5 update package (\\x7FLIH), laid out like the measured one.

    The wrapper: bytes 4 and 5 zero, format 1 at 6, the file's length at LE u64 0x18, the embedded
    \\x7FFIH header of the package it patches at 0x20/0x28 (offset 0x10000, length 0x10000), the
    CNT at 0x30/0x38 (offset, then its length up to the zip), the closing zip at 0x40/0x48. The CNT
    describes the PATCHED package: its image fields (0x410/0x418) and its body end (0x428) are the
    target's, so that body end lies PAST the end of this file - a reader must not take it for this
    file's (install_size stays 0, completeness goes by the stated length).

    origin_version goes into param.json as originContentVersion (None leaves it out);
    origin_pjson True adds an origin-param.json (0x2100) whose contentVersion is origin_version,
    bytes put those bytes there, None/False leave the entry out; pjson (bytes) replaces the
    generated param.json; lih_len overrides the length the header states (the real file's length
    by default); body_end overrides CNT 0x428 (an absolute offset; a value inside the file is NOT
    what a real update carries)."""
    titles = titles if titles is not None else {default_language or "en-US": title}
    cid = cid if cid is not None else content_id(title_id or "PPSA00000", "PMSGAME")
    extra = {}
    if origin_version is not None:
        extra = {"originContentVersion": origin_version, "targetContentVersion": origin_version}
    pj = pjson if pjson is not None else param_json(title_id, cid, titles, default_language,
                                                    content_version, master_version, required_fw,
                                                    extra)
    if origin_pjson is True:
        opj = param_json(title_id, cid, titles, default_language, origin_version or "01.000.000",
                         master_version, required_fw)
    else:
        opj = origin_pjson or None
    block, placed = _cnt_block(cid, content_type, content_flags, _ps5_entries(pj, icon, opj),
                               data_order=PS5_DATA_ORDER)
    end = cnt_offset + _align(len(block), 0x10)
    tail = stored_zip(zip_files)
    total = end + len(tail)
    # The package this update patches: its image, then its CNT, then its body - larger than this file.
    target_image = _align(total, 0x10000) + 0x100000
    target_cnt = 0x10000 + target_image
    target_end = target_cnt + _align(len(block), 0x10000)
    struct.pack_into(">QQ", block, 0x410, 0x10000, target_image)
    struct.pack_into(">Q", block, 0x428, target_end if body_end is None else body_end)
    fih_len = 0x10000 if cnt_offset >= 0x20000 else max(0x100, cnt_offset - 0x10000)
    head = bytearray(0x10000)
    head[0:4] = LIH_MAGIC                                            # bytes 4 and 5 stay 0x00
    struct.pack_into("<H", head, 6, fmt)
    struct.pack_into("<II", head, 0x10, 0x10000, cnt_offset >> 16)
    struct.pack_into("<Q", head, 0x18, total if lih_len is None else lih_len)
    struct.pack_into("<QQ", head, 0x20, 0x10000, fih_len)            # the embedded FIH header
    struct.pack_into("<QQ", head, 0x30, cnt_offset, end - cnt_offset)
    struct.pack_into("<QQ", head, 0x40, end, len(tail))
    fih_block = bytearray(fih_len)
    fih_block[0:4] = FIH_MAGIC
    fih_block[4] = 1
    struct.pack_into("<H", fih_block, 6, 3)
    struct.pack_into("<QQ", fih_block, 0x10, 0x10000, target_image)
    struct.pack_into("<Q", fih_block, 0x58, target_cnt)
    fih_block[0x100:] = noise(fih_len - 0x100, b"target" + cid.encode())
    out = (bytes(head) + bytes(fih_block) + noise(cnt_offset - 0x10000 - fih_len, b"delta" + cid.encode())
           + bytes(block) + b"\0" * (end - cnt_offset - len(block)) + tail)
    if pjson is None:
        origin_fact = (origin_version if origin_version is not None
                       else (json.loads(opj.decode("utf-8")).get("contentVersion", "") if opj else ""))
        facts = _ps5_facts("lih", title_id, cid, titles, default_language, content_version,
                           master_version, required_fw, content_type, content_flags, len(out), 0,
                           None, origin_fact, icon, "update")
    else:
        # Given param.json bytes: the facts of an EMPTY param.json (see fih()).
        m = re.search(r"-([A-Z]{4}\d{5})_", cid)
        facts = _ps5_facts("lih", m.group(1) if m else None, cid, {}, None, "", "", None,
                           content_type, content_flags, len(out), 0, None, "", icon, "update")
    layout = {"cnt_base": cnt_offset, "table_off": 0x1000,
              "body_end": target_end if body_end is None else body_end,
              "lih_len": total if lih_len is None else lih_len, "zip_offset": end, "zip_size": len(tail),
              "fih_block": (0x10000, fih_len), "target_image": target_image, "target_cnt": target_cnt,
              "entries": {k: (cnt_offset + o, s) for k, (o, s) in placed.items()}}
    return Built(out, facts, layout)


# --------------------------------------------------------------------------------------------- #
# Variants                                                                                        #
# --------------------------------------------------------------------------------------------- #
def truncated(data, keep):
    """The first `keep` bytes (a copy that stopped part-way). Plain bytes: the facts no longer hold."""
    return bytes(data[:keep])


def with_bytes(data, offset, raw):
    """data with `raw` written over it at `offset` (a broken header field)."""
    b = bytearray(data)
    b[offset:offset + len(raw)] = raw
    return bytes(b)


def malformed():
    """{name: bytes} of files no reader may crash on. Which of them still read is the reader's
    business (a param.json that is not JSON still gives its fields, for instance)."""
    base = fih(title_id="PPSA09001", title="Malformed")
    cb = base.layout["cnt_base"]
    ps4 = cnt(title="Malformed", title_id="CUSA09001")
    out = {
        "empty": b"",
        "three_bytes": b"\x7fFI",
        "fih_magic_only": FIH_MAGIC + b"\0" * 0x5C,
        "lih_magic_only": LIH_MAGIC + b"\0\0\x01\0" + b"\0" * 0x58,
        "fih_format_0": with_bytes(base, 6, b"\0\0"),
        "fih_cnt_at_0": with_bytes(base, 0x58, struct.pack("<Q", 0)),
        "fih_cnt_huge": with_bytes(base, 0x58, b"\xff" * 8),
        "fih_cnt_not_cnt": with_bytes(base, cb, b"JUNK"),
        "fih_entries_huge": with_bytes(base, cb + 0x10, b"\xff\xff\xff\xff"),
        "fih_table_past_eof": with_bytes(base, cb + 0x18, b"\x7f\xff\xff\x00"),
        "fih_pjson_past_eof": fih(title_id="PPSA09002", title="Malformed", pjson=b"{}"),
        "fih_pjson_garbage": fih(title_id="PPSA09003", title="Garbage",
                                 pjson=b'{"titleId": "PPSA09003", "contentVersion": "01.002.000", '
                                       b'"titleName": "Garbage \\u00e9t\\u00e9", <<not json>>'),
        "fih_pjson_list": fih(title_id="PPSA09004", pjson=b"[1, 2, 3]"),
        "fih_pjson_deep": fih(title_id="PPSA09005", pjson=b"[" * 100000 + b"]" * 100000),
        "lih_format_2": with_bytes(lih(title_id="PPSA09006"), 6, b"\x02\x00"),
        "cnt_tiny": CNT_MAGIC + b"\0" * 0x2C,
        "cnt_count_huge": with_bytes(ps4, 0x10, b"\xff\xff\xff\xff"),
        "cnt_sfo_past_eof": with_bytes(ps4, 0x1000 + 0x10, struct.pack(">I", len(ps4) + 0x100)),
        "cnt_bad_sfo": cnt(title_id="CUSA09002", sfo_bytes=b"NOTPSF" + b"\0" * 64),
        "cnt_table_past_eof": with_bytes(ps4, 0x18, b"\x7f\xff\xff\x00"),
        "random_4k": noise(4096, b"random"),
        "ps3_pkg": b"\x7fPKG" + noise(0x7FC, b"ps3"),
        "zip": stored_zip(),
    }
    # param.json's row in the entry table points past the end of the file (offsets are relative to
    # the CNT, so the stored value is the absolute target minus the CNT's own offset).
    pe = out["fih_pjson_past_eof"]
    out["fih_pjson_past_eof"] = with_bytes(pe, _table_row(pe, E_PJSON) + 0x10,
                                           struct.pack(">I", len(pe) + 0x1000 - pe.layout["cnt_base"]))
    return out


def _table_row(data, eid):
    """Absolute offset of entry `eid`'s 32-byte row in a built package's table."""
    base = data.layout["cnt_base"]
    tbl = base + data.layout["table_off"]
    count = struct.unpack(">I", data[base + 0x10:base + 0x14])[0]
    for i in range(count):
        if struct.unpack(">I", data[tbl + i * 32:tbl + i * 32 + 4])[0] == eid:
            return tbl + i * 32
    raise KeyError(eid)


# --------------------------------------------------------------------------------------------- #
# Sets                                                                                            #
# --------------------------------------------------------------------------------------------- #
def standard():
    """{file name: Built} - one of each shape, named for what it is."""
    return {
        "ps5_base.pkg": fih(title_id="PPSA30552", title="Test Game",
                            content_version="01.100.000"),
        "ps5_dlc.pkg": fih(title_id="PPSA30552", title="Test Game Costume Pack",
                           content_type=CT_PS5_ADDON, content_flags=0x02000000),
        "ps5_patch_flag.pkg": fih(title_id="PPSA30552", title="Test Game",
                                  content_flags=PS5_FLAGS_PATCH, content_version="01.100.002"),
        "ps5_app.pkg": fih(title_id="MOUU12023", title="Test Browser", content_type=CT_PS5_APP,
                           content_flags=0x06020000, cid="IV9999-MOUU12023_00-XXXXXXXXXXXXXXXX",
                           required_fw="0x0000000000000000"),
        "ps5_retail.pkg": fih(title_id="PPSA04239", title="Test Retail Game", fake=False,
                              required_fw=FW_4_00),
        "ps5_update.pkg": lih(title_id="PPSA30552", title="Test Game",
                              content_version="01.100.001", origin_version="01.100.000"),
        "ps4_base.pkg": cnt(title="Test Racer", title_id="CUSA00002"),
        "ps4_update.pkg": cnt(title="Test Racer", title_id="CUSA00002", category="gp",
                              app_ver="01.04", version="01.04"),
        "ps4_dlc.pkg": cnt(title="Test Racer Pack", title_id="CUSA00002", category="ac"),
    }


def standard_set(dirpath, age_s=None):
    """Writes standard() into dirpath, plus a truncated copy of the PS5 base and update; returns
    {file name: path}."""
    out = {}
    std = standard()
    for name, data in std.items():
        out[name] = write(os.path.join(dirpath, name), data, age_s)
    b = std["ps5_base.pkg"]
    out["ps5_base_truncated.pkg"] = write(os.path.join(dirpath, "ps5_base_truncated.pkg"),
                                          truncated(b, b.layout["body_end"] - 0x100), age_s)
    u = std["ps5_update.pkg"]
    out["ps5_update_truncated.pkg"] = write(os.path.join(dirpath, "ps5_update_truncated.pkg"),
                                            truncated(u, len(u) - 0x10), age_s)
    return out


def write(path, data, age_s=None):
    """Writes data to path (folders made) and, with age_s, sets its mtime that many seconds back."""
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(bytes(data))
    if age_s:
        t = time.time() - age_s
        os.utime(path, (t, t))
    return path


# --------------------------------------------------------------------------------------------- #
# Runs                                                                                            #
# --------------------------------------------------------------------------------------------- #
def to_runs(data, gap=16):
    """[[offset, hex], ...] for the non-zero parts of data (spans closer than `gap` zero bytes are
    joined) - the sparse form tools/fixtures/filetype_cases.json stores."""
    runs = []
    i, n = 0, len(data)
    while i < n:
        if data[i] == 0:
            i += 1
            continue
        start = i
        last = i
        while i < n and i - last <= gap:
            if data[i] != 0:
                last = i
            i += 1
        runs.append([start, bytes(data[start:last + 1]).hex()])
        i = last + 1
    return runs


def from_runs(size, runs):
    """The bytes to_runs describes: `size` zero bytes with every run written in."""
    b = bytearray(size)
    for off, hx in runs:
        raw = bytes.fromhex(hx)
        b[off:off + len(raw)] = raw
    return bytes(b)
