#!/usr/bin/env python3
"""
Real PS4 and PS5 package reader.  No external deps.

read_header(f, size) -> dict or None: the package's wrapper and the CNT container inside it -
the one place that knows where a package keeps its facts:
    \\x7FCNT at 0   a PS4 package (and a PS5 homebrew built in PS4 format); entries are absolute.
    \\x7FFIH        a PS5 package. The real \\x7FCNT container sits at LE u64 @0x58 - deep in the
                   file, after the game's own image - and every entry offset in it is relative to
                   that CNT. Byte 5 is 0x00 on a fake package, 0x80 on a retail one.
    \\x7FLIH        a PS5 update (patch) package: the CNT sits at LE u64 @0x30, the file's own
                   length is LE u64 @0x18.

parse_pkg(path) -> dict with title_id, content_id, title, kind, app_ver, version, region, size
(and platform, wrapper, format, content_type, content_flags, install_size, fake, required_fw,
origin_version), or None if the file can't be read as a package. Optionally extracts icon0.png
(real box art) to a cache path.

A PS4 package's facts are its param.sfo (entry 0x1000, little-endian, plaintext in scene fpkgs);
a PS5 package's are its param.json (entry 0x2000, plain JSON). Both carry icon0.png at 0x1200.
Verified against retail fpkgs (e.g. DARK SOULS: REMASTERED CUSA08692) and real PS5 packages
(games, an application and an update). The PKG header is big-endian.
"""
import json
import os
import re
import struct

PKG_MAGIC = 0x7F434E54          # \x7FCNT  - PS4 fPKG
PKG_MAGIC_PS5 = 0x7F464948      # \x7FFIH  - PS5 package: a DIFFERENT
                                #            container, not a broken PS4 one
PKG_MAGIC_PS5_PATCH = 0x7F4C4948    # \x7FLIH - PS5 update (patch) package
SFO_MAGIC = b"\x00PSF"
ENTRY_PARAM_SFO = 0x1000
ENTRY_ICON0 = 0x1200
ENTRY_PARAM_JSON = 0x2000           # PS5: the facts param.sfo holds on a PS4
ENTRY_ORIGIN_PARAM_JSON = 0x2100    # PS5 update: the param.json of the version it patches
PNG_MAGIC = b"\x89PNG"

# Content types and flags (the CNT, big-endian u32 at 0x74 and 0x78).
PATCH_FLAGS = 0x40100000        # SUBSEQUENT_PATCH | FIRST_PATCH
APP_NOT_PATCH_FLAGS = 0x40400000    # an application (0x26) carrying these is not a patch
CT_PS5_GAME = 0x20
CT_PS5_ADDON = 0x21
CT_PS5_APP = 0x26
DLC_TYPES = (0x1B, 0x1C, 0x21)

FIH_FORMAT = 3                  # LE u16 at 6 of every measured \x7FFIH
LIH_FORMAT = 1                  # LE u16 at 6 of every measured \x7FLIH
CNT_HEADER_LEN = 0x430          # everything read_header reads of the CNT itself
MAX_ENTRIES = 100000            # today's bound on the entry count
HEADER_ENTRIES = (ENTRY_PARAM_SFO, ENTRY_ICON0, ENTRY_PARAM_JSON, ENTRY_ORIGIN_PARAM_JSON)
PARAM_JSON_CAP = 1 << 20
ICON_CAP = 4 << 20
ZIP_EOCD = b"PK\x05\x06"
ZIP_EOCD_SPAN = 65557           # 22-byte end record + the longest comment it may carry

REGION_BY_PREFIX = {"U": "US", "E": "EU", "J": "JP", "H": "ASIA", "K": "KR", "I": "INT"}

_TID_IN_CID = re.compile(r"-([A-Z]{4}\d{5})_")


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


# --------------------------------------------------------------------------------------------- #
# THE HEADER                                                                                      #
# --------------------------------------------------------------------------------------------- #
class _Reader(object):
    """read_header's view of its source: a binary file (seek/read), a read(offset, length)
    callable - the shape the file-type classifier hands around - or the bytes themselves.

    head: the file's first bytes when the caller already read them; a read that lies inside them
    is answered from memory, so a package's start is read once."""

    def __init__(self, src, head=b""):
        self.src = src
        self.head = head or b""
        self.kind = ("bytes" if isinstance(src, (bytes, bytearray, memoryview))
                     else "file" if (hasattr(src, "read") and hasattr(src, "seek"))
                     else "call" if callable(src) else None)
        if self.kind is None:
            raise TypeError("read_header needs a binary file, a read(offset, length) callable or bytes")

    def at(self, off, n):
        if 0 <= off and off + n <= len(self.head):
            return bytes(self.head[off:off + n])
        if self.kind == "bytes":
            return bytes(self.src[off:off + n])
        if self.kind == "file":
            self.src.seek(off)
            b = self.src.read(n)
        else:
            b = self.src(off, n)
        return bytes(b or b"")


def _wrapper(head):
    """The wrapper's own facts from the first 0x60 bytes of a file, or None.

    Only the magic and the format word are checked here; whether the CNT it points to is really
    there is read_header's question. pkg_completeness asks this alone to tell a package that was
    cut short (its wrapper is fine, the CNT lies past the end) from one it cannot read at all."""
    if len(head) < 4:
        return None
    magic = struct.unpack(">I", head[:4])[0]
    if magic == PKG_MAGIC:
        return {"wrapper": "cnt", "cnt_base": 0, "fake": None, "layout_ok": None, "lih_len": 0}
    if len(head) < 8:
        return None
    fmt = struct.unpack("<H", head[6:8])[0]
    if magic == PKG_MAGIC_PS5:
        if fmt != FIH_FORMAT or len(head) < 0x60:
            return None
        base = struct.unpack("<Q", head[0x58:0x60])[0]
        pfs_off = struct.unpack("<Q", head[0x10:0x18])[0]
        pfs_size = struct.unpack("<Q", head[0x18:0x20])[0]
        # layout_ok: the CNT follows the game's image (true on every measured file). Informational
        # for a reader; pkg_completeness trusts a "cut short" verdict only when it holds.
        return {"wrapper": "fih", "cnt_base": base, "fake": head[5] == 0x00,
                "layout_ok": base == pfs_off + pfs_size, "lih_len": 0}
    if magic == PKG_MAGIC_PS5_PATCH:
        if fmt != LIH_FORMAT or len(head) < 0x38:
            return None
        return {"wrapper": "lih", "cnt_base": struct.unpack("<Q", head[0x30:0x38])[0],
                "fake": None, "layout_ok": None,
                "lih_len": struct.unpack("<Q", head[0x18:0x20])[0]}
    return None


def _header_entries(rd, base, table_off, count, size):
    """{id: (absolute offset, size)} for HEADER_ENTRIES. The table is read 2048 entries at a time
    and the walk stops once all four are found; the first entry of an id that fits the file wins,
    and an entry that would run past the end of the file is skipped."""
    out = {}
    pos = base + table_off
    left = count
    while left > 0 and len(out) < len(HEADER_ENTRIES):
        n = min(left, 2048)
        chunk = rd.at(pos, n * 32)
        got = len(chunk) // 32
        for i in range(got):
            eid, _fn, _f1, _f2, off, esz = struct.unpack_from(">IIIIII", chunk, i * 32)
            if eid in HEADER_ENTRIES and eid not in out:
                a = base + off
                if a + esz <= size:
                    out[eid] = (a, esz)
        if got < n:
            break
        pos += n * 32
        left -= n
    return out


def read_header(f, size):
    """The package header, or None. Pure: it only reads, and no exception escapes.

    f: a binary file object (seek/read), a callable read(offset, length) -> bytes, or the bytes.
    size: the file's length in bytes.

    Returns {wrapper "cnt"|"fih"|"lih", cnt_base, fake (fih: byte 5 == 0x00, else None),
    layout_ok (fih: CNT == image offset + image size, else None), lih_len (lih: the length its
    header states, else 0), entry_count, table_off, content_id, content_type, content_flags,
    body_end (CNT u64 @0x428, an absolute offset), install_size (body_end for a fih whose body fits
    the file, else 0), entries {id: (absolute offset, size)} for 0x1000 / 0x1200 / 0x2000 / 0x2100,
    size}.
    """
    return _safe_header(f, size, True)


def _safe_header(src, size, want_entries, head=b""):
    """read_header with the caller's choices: want_entries False skips the entry table (its
    "entries" is then None - completeness needs the CNT alone); head is the file's start when the
    caller already holds it."""
    try:
        return _read_header(_Reader(src, head), size, want_entries)
    except Exception:           # noqa: BLE001 - a header is either read or it is not
        return None


def _read_header(rd, size, want_entries):
    size = int(size)
    w = _wrapper(rd.at(0, 0x60))
    if not w:
        return None
    base = w["cnt_base"]
    if base < 0 or base + CNT_HEADER_LEN > size:
        return None
    cnt = rd.at(base, CNT_HEADER_LEN)
    if len(cnt) < CNT_HEADER_LEN or struct.unpack(">I", cnt[:4])[0] != PKG_MAGIC:
        return None
    count = struct.unpack(">I", cnt[0x10:0x14])[0]
    table_off = struct.unpack(">I", cnt[0x18:0x1C])[0]
    if count > MAX_ENTRIES:
        return None
    body_end = struct.unpack(">Q", cnt[0x428:0x430])[0]
    out = dict(w)
    out.update({
        "entry_count": count,
        "table_off": table_off,
        "content_id": cnt[0x40:0x40 + 36].split(b"\x00")[0].decode("ascii", "replace"),
        "content_type": struct.unpack(">I", cnt[0x74:0x78])[0],
        "content_flags": struct.unpack(">I", cnt[0x78:0x7C])[0],
        "body_end": body_end,
        "install_size": body_end if (w["wrapper"] == "fih" and base < body_end <= size) else 0,
        "entries": _header_entries(rd, base, table_off, count, size) if want_entries else None,
        "size": size,
    })
    return out


# --------------------------------------------------------------------------------------------- #
# param.json (PS5)                                                                                #
# --------------------------------------------------------------------------------------------- #
_PJ_FALLBACK_KEYS = ("titleId", "contentId", "contentVersion", "masterVersion", "titleName",
                     "originContentVersion", "requiredSystemSoftwareVersion")


def _pj_string(text, key):
    m = re.search(r'"%s"\s*:\s*"((?:[^"\\]|\\.)*)"' % re.escape(key), text)
    if not m:
        return None
    try:
        return json.loads('"%s"' % m.group(1))
    except ValueError:
        return m.group(1)


def param_json_from_bytes(raw):
    """param.json bytes -> dict. NUL bytes and a UTF-8 BOM are stripped; a file that is not valid
    JSON still gives the plain string fields it holds (titleId, contentId, contentVersion,
    masterVersion, titleName, ...), read one by one. Never raises; {} when nothing is there."""
    try:
        raw = bytes(raw or b"").replace(b"\x00", b"")
        if raw.startswith(b"\xef\xbb\xbf"):
            raw = raw[3:]
        try:
            obj = json.loads(raw.decode("utf-8"))
            if isinstance(obj, dict):
                return obj
        except (ValueError, RecursionError):
            pass
        text = raw.decode("utf-8", "replace")
        out = {}
        for k in _PJ_FALLBACK_KEYS:
            v = _pj_string(text, k)
            if v is not None:
                out[k] = v
        return out
    except Exception:           # noqa: BLE001
        return {}


def _pj_text(v):
    return clean_text(v) if isinstance(v, str) else ""


def title_from_param_json(pj):
    """localizedParameters[defaultLanguage].titleName, then en-US, then the first language that
    has one (a file read field by field only has a bare titleName)."""
    lp = pj.get("localizedParameters")
    if isinstance(lp, dict):
        order = []
        dl = lp.get("defaultLanguage")
        if isinstance(dl, str) and dl:
            order.append(dl)
        order.append("en-US")
        for lang in order:
            v = lp.get(lang)
            if isinstance(v, dict) and _pj_text(v.get("titleName")):
                return _pj_text(v.get("titleName"))
        for v in lp.values():
            if isinstance(v, dict) and _pj_text(v.get("titleName")):
                return _pj_text(v.get("titleName"))
    return _pj_text(pj.get("titleName"))


def firmware_from_param_json(v):
    """requiredSystemSoftwareVersion ("0x1240000000000000" or a number) -> "12.40" (the top byte,
    then the next, in hex); a stated zero is "0.00"; "" when it is absent or unreadable."""
    try:
        if isinstance(v, bool) or v is None:
            return ""
        if isinstance(v, int):
            n = v
        else:
            s = str(v).strip()
            n = int(s, 16) if s[:2].lower() == "0x" else int(s, 10)
        if n < 0:
            return ""
        return "%x.%02x" % ((n >> 56) & 0xFF, (n >> 48) & 0xFF)
    except (ValueError, TypeError):
        return ""


def _pj_str(pj, key):
    v = pj.get(key)
    if v is None or isinstance(v, (dict, list, bool)):
        return ""
    return str(v).strip()


def ps5_kind(wrapper, content_type, content_flags):
    """update / dlc / base from the header alone (ShadowMountPlus 1.7's rules)."""
    if wrapper == "lih":
        return "update"
    if (content_flags & PATCH_FLAGS) and not (content_type == CT_PS5_APP
                                              and content_flags & APP_NOT_PATCH_FLAGS):
        return "update"
    if content_type in DLC_TYPES:
        return "dlc"
    return "base"


CATEGORY_BY_KIND = {"update": "gp", "dlc": "ac", "base": "gd"}


def _read_entry(f, ent, cap):
    off, esz = ent
    f.seek(off)
    return f.read(min(esz, cap))


def _write_icon(f, ent, extract_icon_to):
    io_, isz = ent
    f.seek(io_)
    blob = f.read(min(isz, ICON_CAP))
    if blob[:4] == PNG_MAGIC:
        try:
            os.makedirs(os.path.dirname(extract_icon_to), exist_ok=True)
            with open(extract_icon_to, "wb") as ic:
                ic.write(blob)
            return extract_icon_to
        except OSError:
            return None
    return None


def _parse_ps5(f, size, head, extract_icon_to):
    """parse_pkg for a \\x7FFIH / \\x7FLIH package, on the file parse_pkg opened (head: the bytes it
    already read at 0): the same dict a PS4 package gives. Four small reads without an icon - the
    head, the CNT, its entry table and param.json."""
    try:
        hdr = _safe_header(f, size, True, head)
        if not hdr or hdr["wrapper"] not in ("fih", "lih"):
            return None
        ents = hdr["entries"]
        pj = {}
        if ENTRY_PARAM_JSON in ents:
            pj = param_json_from_bytes(_read_entry(f, ents[ENTRY_PARAM_JSON], PARAM_JSON_CAP))
        # origin_version: the version an update (\x7FLIH) applies to; "" on anything else, even a
        # \x7FFIH whose param.json happens to name one.
        origin = ""
        if hdr["wrapper"] == "lih":
            origin = _pj_str(pj, "originContentVersion")
            if not origin and ENTRY_ORIGIN_PARAM_JSON in ents:
                opj = param_json_from_bytes(_read_entry(f, ents[ENTRY_ORIGIN_PARAM_JSON],
                                                        PARAM_JSON_CAP))
                origin = _pj_str(opj, "contentVersion")
        icon = None
        if extract_icon_to and ENTRY_ICON0 in ents:
            icon = _write_icon(f, ents[ENTRY_ICON0], extract_icon_to)

        cid = _pj_str(pj, "contentId") or hdr["content_id"]
        tid = _pj_str(pj, "titleId").upper()
        if not tid:
            m = _TID_IN_CID.search(cid)
            tid = m.group(1) if m else None
        kind = ps5_kind(hdr["wrapper"], hdr["content_type"], hdr["content_flags"])
        ver = _pj_str(pj, "contentVersion") or _pj_str(pj, "masterVersion")
        return {
            "title_id": tid,
            "content_id": cid,
            "title": title_from_param_json(pj),
            "category": CATEGORY_BY_KIND[kind],
            "kind": kind,
            "app_ver": ver,
            "version": ver,
            "region": region_from_content_id(cid),
            "size": size,
            "icon": icon,
            "sfo": {},
            "platform": "PS5",
            "wrapper": hdr["wrapper"],
            "format": "pkg",
            "content_type": hdr["content_type"],
            "content_flags": hdr["content_flags"],
            "install_size": hdr["install_size"],
            "fake": hdr["fake"],
            "required_fw": firmware_from_param_json(pj.get("requiredSystemSoftwareVersion")),
            "origin_version": origin,
        }
    except Exception:           # noqa: BLE001 - nothing a PS5 file holds may take a scan down
        return None


# --------------------------------------------------------------------------------------------- #
# parse_pkg                                                                                       #
# --------------------------------------------------------------------------------------------- #
def _parse_cnt(f, size, extract_icon_to=None):
    """3.99.5's parse_pkg for a PS4 package (\\x7FCNT at 0), through its param.sfo: its statements
    unchanged, on the file parse_pkg opened (the getsize and the open that wrapped them moved to
    parse_pkg, so a package is opened once)."""
    try:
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


def parse_pkg(path, extract_icon_to=None):
    """A package's facts, or None when the file cannot be read as one.

    PS4 (\\x7FCNT at 0): exactly the dict 3.99.5 returned, plus the new keys. PS5 (\\x7FFIH,
    \\x7FLIH): the same keys from param.json, with category synthesised (gd / gp / ac) so every
    reader of a PS4 category keeps working, and sfo {}.

    New keys on every result: platform ("PS5" for fih/lih; for a CNT "PS5" when the title id starts
    PPSA, else "PS4"), wrapper ("cnt" / "fih" / "lih"), format "pkg", content_type, content_flags,
    install_size (the body end of a fih, else 0), fake (fih only, else None), required_fw ("12.40";
    "0.00" for a stated zero; "" when not stated) and origin_version (lih: the version the update
    applies to, else "").

    The file is opened once. Nothing escapes: a path that cannot be opened, or a param.sfo holding
    a number where text belongs (3.99.5 raised on that), is "not a package" - None.
    """
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            head = f.read(0x80)
            magic = struct.unpack(">I", head[:4])[0] if len(head) >= 4 else 0
            if magic in (PKG_MAGIC_PS5, PKG_MAGIC_PS5_PATCH):
                return _parse_ps5(f, size, head, extract_icon_to)
            meta = _parse_cnt(f, size, extract_icon_to)
    except Exception:           # noqa: BLE001 - a path or a param.sfo that cannot be read is no package
        return None
    if meta is None:
        return None
    tid = str(meta.get("title_id") or "").upper()
    meta["platform"] = "PS5" if tid.startswith("PPSA") else "PS4"
    meta["wrapper"] = "cnt"
    meta["format"] = "pkg"
    meta["content_type"] = struct.unpack(">I", head[0x74:0x78])[0] if len(head) >= 0x78 else 0
    meta["content_flags"] = struct.unpack(">I", head[0x78:0x7C])[0] if len(head) >= 0x7C else 0
    meta["install_size"] = 0
    meta["fake"] = None
    meta["required_fw"] = ""
    meta["origin_version"] = ""
    return meta


# --------------------------------------------------------------------------------------------- #
# Completeness                                                                                    #
# --------------------------------------------------------------------------------------------- #
def _ps5_completeness(f, size, head):
    """pkg_completeness for \\x7FFIH / \\x7FLIH, on the file pkg_completeness opened (head: the
    bytes it read at 0): judged only from the structure, both ways. Reads the CNT header (never
    its entry table) and, for a FIH that got that far, the file's last 65,557 bytes - once."""
    w = _wrapper(head[:0x60])
    if not w:
        return {"complete": False, "confident": False,
                "reason": "PS5 package header not readable", "size": size}
    hdr = _safe_header(f, size, False, head)
    info = {"size": size, "wrapper": w["wrapper"], "cnt_base": w["cnt_base"]}
    if hdr:
        info.update(content_id=hdr["content_id"], body_end=hdr["body_end"],
                    install_size=hdr["install_size"])
    if w["wrapper"] == "lih":
        if w["lih_len"] > size:
            info.update(complete=False, confident=True,
                        reason="TRUNCATED: the package runs %d bytes past the end of the file"
                               % (w["lih_len"] - size))
        elif w["lih_len"] == size and hdr:
            info.update(complete=True, confident=True,
                        reason="complete (PS5 update package structure fits the file)")
        elif not hdr:
            info.update(complete=False, confident=False, reason="PS5 package header not readable")
        else:
            info.update(complete=False, confident=False,
                        reason="the file is longer than the package says - completeness inconclusive")
        return info
    # fih
    if not hdr:
        base = w["cnt_base"]
        if w["layout_ok"] and base > 0 and base + CNT_HEADER_LEN > size:
            # The wrapper is intact and says where its CNT is - and the file ends before it: a copy
            # that stopped part-way. Only then; any other unreadable header stays inconclusive.
            info.update(complete=False, confident=True,
                        reason="TRUNCATED: the file ends %d bytes before the end of the package "
                               "header it points to" % (base + CNT_HEADER_LEN - size))
        else:
            info.update(complete=False, confident=False, reason="PS5 package header not readable")
        return info
    body_end = hdr["body_end"]
    if body_end > size:
        info.update(complete=False, confident=True,
                    reason="TRUNCATED: the package body runs %d bytes past the end of the file"
                           % (body_end - size))
        return info
    if "-" not in hdr["content_id"]:
        info.update(complete=False, confident=False,
                    reason="no content id in the package header - completeness inconclusive")
        return info
    if not (w["cnt_base"] < body_end <= size):
        info.update(complete=False, confident=False,
                    reason="no package body end in the header - completeness inconclusive")
        return info
    try:
        f.seek(max(0, size - ZIP_EOCD_SPAN))
        tail = f.read(ZIP_EOCD_SPAN)
    except OSError as e:
        return {"complete": False, "confident": False, "reason": "read error: %s" % e, "size": size}
    if ZIP_EOCD not in tail:
        info.update(complete=False, confident=False,
                    reason="no closing record at the end of the file - completeness inconclusive")
        return info
    info.update(complete=True, confident=True, reason="complete (PS5 package structure fits the file)")
    return info


def pkg_completeness(path):
    """Structural completeness check WITHOUT decrypting: PKG magic, a content_id, and the encrypted pfs
    image (offset @0x410, size @0x418) ending exactly at EOF, plus a high-entropy tail (truncation / zero-pad
    guard). Returns {complete, confident, reason, ...}. Only a *confident* False (bad magic / truncated /
    missing content_id) should ever block an install; anything inconclusive returns confident=False so the
    caller proceeds. Offsets verified live against DARK SOULS: REMASTERED (CUSA08692). [B7]

    A PS5 package (\\x7FFIH) or update (\\x7FLIH) is judged from its own structure, confident both ways:
    complete when the CNT is where the wrapper says, the content id is there, the body end fits and the
    file closes with a zip end record (fih) or is exactly the length its header states (lih); TRUNCATED
    when the body, the stated length or the CNT itself lies past the end of the file. A header it cannot
    read is inconclusive, never "bad magic"."""
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            head = f.read(0x420)
            magic = struct.unpack(">I", head[:4])[0] if len(head) >= 4 else 0
            if magic in (PKG_MAGIC_PS5, PKG_MAGIC_PS5_PATCH):
                # A PS5 package is a real, valid package - it simply is not a PS4 fPKG, so none of
                # the offsets below mean anything in it. Calling it "bad PKG magic" with
                # confident=True would refuse every PS5 package once integrity.on_local_corrupt is
                # "block". It is judged on this same open file, and its tail is read only there.
                return _ps5_completeness(f, size, head)
            if size > 65536:
                f.seek(size - 65536)
                tail = f.read(65536)
            else:
                f.seek(0)
                tail = f.read(size)
    except OSError as e:
        return {"complete": False, "confident": False, "reason": "read error: %s" % e, "size": 0}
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
    for arg in sys.argv[1:]:
        m = parse_pkg(arg)
        if m:
            m.pop("sfo", None)
            print(json.dumps(m, indent=2, ensure_ascii=False))
        else:
            print("could not parse:", arg)
