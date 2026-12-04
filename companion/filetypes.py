#!/usr/bin/env python3
"""What a file IS - one classifier for every file a PS4 or PS5 user handles.

    classify(name, size, read, siblings=()) -> verdict
        name      the file's name (a path is fine: only its last part is used)
        size      its length in bytes
        read      read(offset, length) -> bytes; fewer at the end of the file, b"" past it
        siblings  the names of the files beside it (the .cue of a .bin, the _sc of a split set ...)

    classify_folder(path) -> verdict      a folder dump, read through its marker files only

Magic bytes first, then structure, then the name. Bytes beat names: a file whose bytes say what it
is gets that answer whatever it is called, and a name decides only when the bytes say nothing.

THE SPEC is tools/fixtures/filetype_cases.json - every case names the implementations that must
give its answer: this module ("py"), the page's ft* functions in web/index.html ("js") and
shared/pms_ftype.h on the consoles ("c"). Change a rule = change the table first, then make every
lane pass it (tools/test_filetypes.py runs "py" and "js", tools/test_ftype_c.py runs "c").

The verdict (the same keys in every implementation):

    kind        one of KINDS
    platform    "ps4" | "ps5" | "both" | ""  - whose software uses the file ("" = neither / unknown)
    facts       only what was read: title_id, content_id, title, version, category, pkg_kind,
                content_type, content_flags, wrapper, fake, format, system, ...
    action      one of ACTIONS - what the lanes do with it; the classifier only decides
    dest        one of DESTS, or "rom_home:<system>" with <system> from ROM_SYSTEMS
    needs       what else it takes, each one of NEEDS: "base game <TID>[ <version>]", "mounter",
                "kstuff", "emulator[ <system>]", "cue sheet", "all tracks", "all parts"
    warns       sorted, from WARNS
    confidence  "bytes" (the magic said it) | "structure" (read deeper than the magic) | "name"
    why         a sentence key of the page's dictionary for keep_on_pc / flash_on_pc / refuse;
                "" for every action that is an existing lane

No stage reads more than 1 MiB, except a text sniff of a file of at most 1 MiB. Nothing in this
module writes, and no exception escapes classify() or classify_folder().

MOUNT IMAGES. MOUNT_EXTS is the one list of image extensions the mounters on the PS5 really mount
(ShadowMountPlus, Kraken Mount): .ffpfsc (a PFS superblock at 0), .ffpfs (PFS), .ffpkg (UFS2),
.exfat. Before any write into a watch folder a file with one of them is checked:
  1. always: a file under 64 KiB, or whose first 0x10560 bytes are all zero, is refused;
  2. its format's magic (IMAGE_MAGIC_OK) refuses a mismatch only for a format in MAGIC_PROVEN;
     for any other format a mismatch is the warning "image_magic_unverified" and the file goes on.
A mount-image name whose bytes are plainly something else (a package, a program, an archive, a
disc ...) is refused whatever MAGIC_PROVEN holds - those magics sit at offset 0 and cannot be a
valid image.

MAGIC_PROVEN holds .ffpfsc in 4.0.0, and only it. A format joins it only when (a) its check matched
a real image (a "measured" case in the spec: the offset, the bytes read and the size - never the
file's name), or (b) ShadowMountPlus's own detect_image_fs_type tests the same bytes. Each format:
    .ffpfsc  a PFS superblock: LE u64 @8 == 20130315; "PFSC" @0 is accepted too
             (a) PROVEN - measured 2026-12-02 on a real PS5: 43 of 43 .ffpfsc images in its watch
                 folders (1.2 GB to 131 GB) start with a PFS superblock - LE u64 @0 == 2, LE u64 @8
                 == 20130315 - and none with "PFSC" @0; three of them are "measured" cases in the
                 spec (their first 16 bytes and their size)
             (b) no - the name only
    .ffpfs   LE u64 @8 == 20130315     (a) no real image measured    (b) no - the name only
    .ffpkg   LE u32 @0x1055C == UFS2   (a) no real image measured    (b) no - the name only
    .exfat   "EXFAT   " @3             (a) no real image measured    (b) no - the name only
  The .ffpfsc rule reads the magic at 8 and NOT the version u64 at 0: every image measured holds 2
  there, but a PFS superblock of another version is still one (a PS4's PFS is version 1), and one
  wrong field would refuse every valid image. "PFSC" @0 stays accepted although no real .ffpfsc
  measured starts so - a refusal of it would rest on nothing measured.
  (b) ShadowMountPlus's detect_image_fs_type (src/sm_image.c, upstream commit 3f3ff04 of 2026-11-04)
      decides by the file name's extension alone - .ffpkg ufs, .exfat exfatfs, .ffpfs pfs, .ffpfsc
      pfsc - and reads no byte of the file, so it proves no offset; a wrong one would refuse every
      valid image of that format.
So a .ffpfsc whose head is no PFS superblock (and no "PFSC") is refused before a watch folder, and
every other format's mismatch stays the warning "image_magic_unverified". The three homes hold the
same set and the same .ffpfsc rule - MAGIC_PROVEN and IMAGE_MAGIC_OK in this module,
PMS_FT_MAGIC_PROVEN and pms_ft_pfsc_ok in shared/pms_ftype.h, FT.magicProven and ftPfscOk in
web/index.html - and tools/test_filetypes.py and tools/test_ftype_c.py hold them equal.

NEEDS. "base game <TID>[ <version>]" names only a well-formed title id - four capital letters, five
digits - and the version only when it holds no character up to U+0020 (a space, a tab, a line end,
a NUL): a broken id (a param.sfo TITLE_ID "CUSA90{01", a param.json titleId with a bad byte or a
NUL in it) names no base game at all, on every reader.

NUMBERS. A fact is a number every reader holds exactly: the page's numbers are doubles, so a PFS
image's pfs_version of 2^53 or more (no real PFS has one - they are 1 and 2) is left out everywhere.
"""
import os
import re
import struct

try:
    import pkg_meta
except Exception:           # noqa: BLE001 - the package stage then answers from the magic alone
    pkg_meta = None

# --------------------------------------------------------------------------------------------- #
# The closed sets                                                                                 #
# --------------------------------------------------------------------------------------------- #
KINDS = (
    "pkg_ps4", "pkg_ps5", "pkg_ps5_patch", "pkg_ps3", "pkg_split_part",
    "image_pfsc", "image_pfs", "image_ufs2", "image_exfat",
    "folder_app", "folder_dump_ps4", "folder_packed", "folder_backport",
    "elf_payload", "bin_payload", "elf_prx", "self_ps4", "self_ps5",
    "disc_iso", "retro_disc", "retro_track", "retro_set", "bios", "raw_disk",
    "archive_zip", "archive_7z", "archive_rar", "archive_volume", "archive_stream",
    "cheat_json", "cheat_xml", "patch_xml", "param_json", "pm_meta", "pkgi_db",
    "ini_plugins", "ini_smp", "ini_other", "txt_autoload", "txt_whitelist", "txt_other",
    "lua_script", "js_payload", "jar_loader", "savedata", "sidecar", "art", "firmware",
    "windows_exe", "unknown",
)
ACTIONS = (
    "install_pkg", "mount_image", "run_payload", "place_payload", "unpack_archive",
    "cheat_inbox", "rom_home", "flash_on_pc", "keep_on_pc", "refuse", "ask",
)
# The actions that are not a lane: each carries one sentence key as its `why`.
SAY_WHY = ("keep_on_pc", "flash_on_pc", "refuse")
PLATFORMS = ("ps4", "ps5", "both", "")
CONFIDENCE = ("bytes", "structure", "name")
DESTS = ("pldmgr_slot", "goldhen_payloads", "watch_folder", "")       # plus "rom_home:<system>"
# The <system> of a "rom_home:<system>" dest and of an "emulator <system>" need. "bios" is an
# emulator's BIOS folder, "disc" a disc whose system the bytes do not say.
ROM_SYSTEMS = ("ps1", "ps2", "psp", "ps3", "gc", "wii", "xbox", "dc", "switch", "3ds", "vita",
               "wiiu", "nds", "bios", "disc")
# Every `needs` string, as a pattern: <TID> a title id, <version> a version, <system> one of
# ROM_SYSTEMS; [ ...] is optional.
NEEDS = ("base game <TID>[ <version>]", "mounter", "kstuff", "emulator[ <system>]", "cue sheet",
         "all tracks", "all parts")
# There is no "split_pkg" warning: a part of a split PS5 set is its own kind, pkg_split_part.
WARNS = (
    "image_magic_unverified",   # a mount image whose format's magic is not there (format unproven)
    "ext_mismatch",             # the bytes are a known type the name's extension does not say
    "header_unreadable",        # a package magic whose header could not be read: facts from the name
    "param_unreadable",         # a package header without the param file its facts live in
    "truncated",                # the package says it runs past the end of the file
    "retail_pkg",               # a PS5 package signed as retail (byte 5 = 0x80)
    "fake_pkg_needs_kstuff_ng", # a fake PS5 package: firmware 12.00 and newer need Kstuff-NG
    "fat32_4gb",                # over 4 GiB - 1: no FAT32 drive can hold it
    "missing_tracks",           # a disc set whose tracks are not all beside it
)
# Every `why` this module gives - keys of the page's English dictionary.
WHY_KEYS = (
    "send_firmware_refused", "send_exe_refused", "send_archive_unpack", "send_flash_on_pc",
    "send_backport", "send_plugin_prx", "send_loader_script", "send_savedata", "send_self_part",
    "send_ini_kept", "send_image_bad_magic", "send_elf_not_payload", "send_elf_wrong_arch",
    "lib_split_pkg", "lib_lih_not_installable", "send_sidecar_kept",
)

# THE ACTION TABLE as data: for each kind, every (action, why) it may get. The first pair is what
# the kind gets when nothing else applies; the others are the exceptions named beside them. On top
# of these, ANY kind may be ("refuse", "send_image_bad_magic") when its bytes sit under a
# mount-image name (MOUNT_NAME_REFUSAL). tools/test_filetypes.py holds every verdict to this table;
# the page's and the consoles' twins mirror it (the spec's _vocabulary carries it too).
ACTION_TABLE = {
    "pkg_ps4": (("install_pkg", ""),),
    "pkg_ps5": (("install_pkg", ""),),                     # a PS4 target refuses it (planner)
    "pkg_ps5_patch": (("keep_on_pc", "lib_lih_not_installable"),   # until PS5_LIH_INSTALLABLE
                      ("install_pkg", "")),
    "pkg_ps3": (("rom_home", ""),),
    "pkg_split_part": (("keep_on_pc", "lib_split_pkg"),),
    "image_pfsc": (("mount_image", ""), ("ask", "")),      # ask: image bytes under another name
    "image_pfs": (("mount_image", ""), ("ask", "")),
    "image_ufs2": (("mount_image", ""), ("ask", "")),
    "image_exfat": (("mount_image", ""), ("ask", "")),
    "folder_app": (("mount_image", ""),),
    "folder_dump_ps4": (("mount_image", ""),),             # a PS4 target refuses it (planner)
    "folder_packed": (("mount_image", ""),),
    "folder_backport": (("keep_on_pc", "send_backport"),),
    "elf_payload": (("run_payload", ""),),
    "bin_payload": (("place_payload", ""),),               # run only when it is known
    "elf_prx": (("keep_on_pc", "send_plugin_prx"),          # named .elf/.bin/.so: not a payload
                ("keep_on_pc", "send_elf_not_payload")),
    "self_ps4": (("keep_on_pc", "send_self_part"), ("keep_on_pc", "send_plugin_prx")),
    "self_ps5": (("keep_on_pc", "send_self_part"),),
    "disc_iso": (("rom_home", ""),),
    "retro_disc": (("rom_home", ""),),
    "retro_track": (("rom_home", ""),),
    "retro_set": (("rom_home", ""),),
    "bios": (("rom_home", ""),),
    "raw_disk": (("flash_on_pc", "send_flash_on_pc"),),
    "archive_zip": (("unpack_archive", ""),                # a split zip: unpacked on a PC
                    ("keep_on_pc", "send_archive_unpack")),
    "archive_7z": (("keep_on_pc", "send_archive_unpack"),),
    "archive_rar": (("keep_on_pc", "send_archive_unpack"),),
    "archive_volume": (("keep_on_pc", "send_archive_unpack"),),
    "archive_stream": (("keep_on_pc", "send_archive_unpack"),),
    "cheat_json": (("cheat_inbox", ""),),
    "cheat_xml": (("cheat_inbox", ""),),
    "patch_xml": (("cheat_inbox", ""),),
    "param_json": (("keep_on_pc", "send_sidecar_kept"),),
    "pm_meta": (("keep_on_pc", "send_sidecar_kept"),),
    "pkgi_db": (("keep_on_pc", "send_sidecar_kept"),),
    "ini_plugins": (("keep_on_pc", "send_ini_kept"),),
    "ini_smp": (("keep_on_pc", "send_ini_kept"),),
    "ini_other": (("keep_on_pc", "send_ini_kept"),),
    "txt_autoload": (("keep_on_pc", "send_ini_kept"),),
    "txt_whitelist": (("keep_on_pc", "send_ini_kept"),),
    "txt_other": (("keep_on_pc", "send_sidecar_kept"),      # notes, a readme, a log
                  ("keep_on_pc", "send_ini_kept")),         # .cfg / .conf: settings
    "lua_script": (("keep_on_pc", "send_loader_script"),),
    "js_payload": (("keep_on_pc", "send_loader_script"),),
    "jar_loader": (("keep_on_pc", "send_loader_script"),),
    "savedata": (("keep_on_pc", "send_savedata"),),
    "sidecar": (("keep_on_pc", "send_sidecar_kept"),),
    "art": (("ask", ""),),
    "firmware": (("refuse", "send_firmware_refused"),),
    "windows_exe": (("keep_on_pc", "send_exe_refused"),),
    "unknown": (("ask", ""),                                # an ELF for another machine:
                ("refuse", "send_elf_wrong_arch")),
}
MOUNT_NAME_REFUSAL = ("refuse", "send_image_bad_magic")


def action_allowed(kind, action, why):
    """Is (action, why) one the action table gives this kind?"""
    return (action, why) == MOUNT_NAME_REFUSAL or (action, why) in ACTION_TABLE.get(kind, ())


MOUNT_EXTS = (".ffpfsc", ".ffpfs", ".ffpkg", ".exfat")
# The page reads [0x1000, 0x10560) - the probes - only for a mount-image candidate: a file over
# 0x1000 bytes with one of these extensions, or whose first 0x1000 bytes alone say "unknown".
PROBE_EXTS = MOUNT_EXTS + (".iso", ".img", ".bin")
# The formats whose magic is proven (the module's docstring gives each one's proof): .ffpfsc only,
# measured on a real PS5 - the same in all three homes.
MAGIC_PROVEN = frozenset([".ffpfsc"])
IMAGE_KIND_BY_EXT = {".ffpfsc": "image_pfsc", ".ffpfs": "image_pfs", ".ffpkg": "image_ufs2",
                     ".exfat": "image_exfat"}
EXT_BY_IMAGE_KIND = dict((v, k) for k, v in IMAGE_KIND_BY_EXT.items())

HEAD_LEN = 0x1000               # stage 1 reads this much from the start
PROBE_END = 0x10560             # ... and the page's one extra read covers [0x1000, 0x10560)
READ_CAP = 1 << 20              # no stage reads more than this
TEXT_MAX = 1 << 20              # a file this size or smaller may be read whole as text
IMAGE_MIN = 64 << 10            # a mount image smaller than this is no image
BIN_PAYLOAD_MAX = 8 << 20       # a raw PS4 .bin payload is smaller than this
FAT32_MAX = (4 << 30) - 1
EXACT_MAX = (1 << 53) - 1       # the largest number every reader holds exactly (the page's are doubles)

PFS_MAGIC = 20130315            # LE u64 at 8 of a PFS image (u64 at 0 = 1 PS4, 2 PS5) - and of a .ffpfsc
UFS2_MAGIC = 0x19540119         # LE u32 at 65536 + 1372 = 0x1055C
UFS2_MAGIC_AT = 0x1055C
EXFAT_SIG = b"EXFAT   "         # at 3

_CNT, _FIH, _LIH, _PS3 = b"\x7fCNT", b"\x7fFIH", b"\x7fLIH", b"\x7fPKG"
_SELF_PS4, _SELF_PS5 = b"\x4f\x15\x3d\x1d", b"\x54\x14\xf5\xee"
_BOM = chr(0xFEFF)                      # a UTF-8 byte order mark, decoded
_SYNC = b"\x00" + b"\xff" * 10 + b"\x00"
_ELF_PAYLOAD_TYPES = (2, 3)             # ET_EXEC, ET_DYN
_ELF_PRX_TYPES = (0xFE18, 0xFE10)       # SCE dynamic library / SCE executable
_EM_X86_64 = 0x3E

_TID = re.compile(r"(?<![A-Za-z0-9])([A-Z]{4}\d{5})(?!\d)")
_TID_IN_CID = re.compile(r"-([A-Z]{4}\d{5})_")
_TID_EXACT = re.compile(r"[A-Z]{4}[0-9]{5}")    # a whole title id, ASCII only (fullmatch)
_NEED_VER_BAD = re.compile(r"[\x00-\x20]")      # a version holding one of these is left out of NEEDS
_VER_TRIPLE = re.compile(r"[-_]v(\d{1,2})[-.](\d{2,3})[-.](\d{2,3})", re.I)
_SPLIT_PART = re.compile(r"^(.+)_(\d{1,2})\.pkg$", re.I)
_SPLIT_SC = re.compile(r"^(.+)_sc\.pkg$", re.I)
_RAR_PART = re.compile(r"^(.+)\.part(\d{1,4})\.rar$", re.I)
_RAR_OLD_VOL = re.compile(r"^(.+)\.([rs])(\d{2,3})$", re.I)
_NUM_VOL = re.compile(r"^(.+)\.(\d{3})$")
_ZIP_VOL = re.compile(r"^(.+)\.z(\d{2})$", re.I)
_BIOS = re.compile(r"^(scph[-_]?\d{4,5}.*|ps[12]-\d{4}[a-z]?-\d{8}.*|dc_(boot|flash)|sega_101|"
                   r"bios_cd_[uej]|mpr-\d+.*)\.bin$", re.I)

RETRO_EXT_SYSTEM = {
    "chd": "", "cso": "", "zso": "", "pbp": "psp", "rvz": "", "wia": "", "wbfs": "wii",
    "gcz": "", "ciso": "", "gcm": "gc", "tgc": "gc", "wad": "wii", "cdi": "dc",
    "nsp": "switch", "xci": "switch", "nsz": "switch", "xcz": "switch",
    "3ds": "3ds", "cci": "3ds", "cia": "3ds", "nds": "nds",
    "wua": "wiiu", "wud": "wiiu", "wux": "wiiu", "rpx": "wiiu",
    "vpk": "vita", "xiso": "xbox",
}
SET_EXTS = ("cue", "gdi", "m3u", "ccd")
SIDECAR_EXTS = ("sha256", "sha1", "sha512", "md5", "sfv", "nfo", "crc", "crc32")
SIDECAR_NAMES = ("sha256sums", "sha1sums", "sha512sums", "md5sums", "sha256sums.txt",
                 "md5sums.txt")
ART_EXTS = ("png", "jpg", "jpeg", "gif", "bmp", "webp", "dds")
TEXT_EXTS = ("txt", "lst", "cfg", "conf", "log", "md")
SETTINGS_TEXT_EXTS = ("cfg", "conf")
# Documents that are zip files inside: never an archive to unpack onto a console.
DOC_ZIP_EXTS = ("docx", "xlsx", "pptx", "docm", "xlsm", "pptm", "odt", "ods", "odp", "epub")
EXE_EXTS = ("exe", "dll", "msi")
STREAM_EXTS = {"gz": "gz", "tgz": "gz", "xz": "xz", "zst": "zst", "zstd": "zst", "lz4": "lz4",
               "bz2": "bz2", "tar": "tar"}


# --------------------------------------------------------------------------------------------- #
# Small helpers                                                                                   #
# --------------------------------------------------------------------------------------------- #
def _base(name):
    return re.split(r"[\\/]", str(name or ""))[-1]


def _ext(low):
    i = low.rfind(".")
    return low[i + 1:] if i > 0 else ""


def _stem(low):
    i = low.rfind(".")
    return low[:i] if i > 0 else low


def _u16le(b, o):
    return struct.unpack_from("<H", b, o)[0] if len(b) >= o + 2 else -1


def _u32le(b, o):
    return struct.unpack_from("<I", b, o)[0] if len(b) >= o + 4 else -1


def _u64le(b, o):
    return struct.unpack_from("<Q", b, o)[0] if len(b) >= o + 8 else -1


def _u64be(b, o):
    return struct.unpack_from(">Q", b, o)[0] if len(b) >= o + 8 else -1


def _tid_in(text):
    m = _TID.search(str(text or ""))
    return m.group(1) if m else ""


def _plat_of_tid(tid):
    tid = str(tid or "").upper()
    if tid.startswith("PPSA"):
        return "ps5"
    if tid.startswith("CUSA"):
        return "ps4"
    return ""


def _plat_from_name(name):
    """ps4 / ps5 from a title id or a tag in a name; "both" when it names both; else ""."""
    p = _plat_of_tid(_tid_in(name))
    if p:
        return p
    toks = set(t for t in re.split(r"[^a-z0-9]+", str(name or "").lower()) if t)
    four = bool(toks & {"ps4", "orbis"})
    five = bool(toks & {"ps5", "prospero"})
    if four and five:
        return "both"
    return "ps4" if four else "ps5" if five else ""


def _s(v):
    """A plain string field of a parsed JSON object, or ""."""
    if v is None or isinstance(v, (dict, list, bool)):
        return ""
    return str(v).strip()


class _Src(object):
    """read(offset, length) made safe: clamped to the file, capped, never raising; the first
    0x10560 bytes are read once and served from memory."""

    def __init__(self, read, size):
        self._read = read
        self.size = size
        self._pre = None

    def _raw(self, off, n):
        if off < 0 or n <= 0 or off >= self.size:
            return b""
        n = min(n, self.size - off, READ_CAP)
        try:
            b = self._read(off, n)
        except Exception:       # noqa: BLE001 - an unreadable range is simply not there
            return b""
        return bytes(b or b"")[:n]

    def prefix(self):
        if self._pre is None:
            self._pre = self._raw(0, PROBE_END)
        return self._pre

    def at(self, off, n):
        if off >= 0 and off + n <= PROBE_END:
            return self.prefix()[off:off + n]
        return self._raw(off, n)

    def head(self):
        return self.prefix()[:HEAD_LEN]


def _verdict(kind, platform, action, facts=None, dest="", needs=(), warns=(),
             confidence="bytes", why=""):
    return {
        "kind": kind,
        "platform": platform,
        "action": action,
        "dest": dest,
        "facts": dict(facts or {}),
        "needs": list(needs),
        "warns": sorted(set(warns)),
        "confidence": confidence,
        "why": why if action in SAY_WHY else "",
    }


# --------------------------------------------------------------------------------------------- #
# The public probes (the console twins in shared/pms_ftype.h mirror these)                        #
# --------------------------------------------------------------------------------------------- #
def elf_kind(head):
    """The ELF gate. "payload" (64-bit x86-64, ET_EXEC or ET_DYN), "prx" (SCE module e_type
    0xFE18 / 0xFE10 - a plugin, never a payload), "wrong_arch" (any other ELF), or "" when the
    bytes are not an ELF at all."""
    head = bytes(head or b"")
    if head[:4] != b"\x7fELF":
        return ""
    if len(head) < 0x14:
        return "wrong_arch"
    e_type = _u16le(head, 0x10)
    if e_type in _ELF_PRX_TYPES:
        return "prx"
    if head[4] == 2 and head[5] == 1 and _u16le(head, 0x12) == _EM_X86_64 and \
            e_type in _ELF_PAYLOAD_TYPES:
        return "payload"
    return "wrong_arch"


def _elf_facts(head):
    f = {"format": "elf"}
    if len(head) >= 0x14:
        f["elf_type"] = _u16le(head, 0x10)
        f["machine"] = _u16le(head, 0x12)
        f["elf_class"] = 64 if head[4] == 2 else 32 if head[4] == 1 else 0
    return f


CHEAT_WINDOW = 4096                     # is_cheat_json reads this many bytes of a file


def is_cheat_json(data):
    """A cheat file: within its first 4096 BYTES (a UTF-8 byte order mark and the white space
    before the "{" count toward them) it starts with "{" and has a "mods" key, or both a "name"
    and a "process" key. Anything else that is JSON (param.json, a Payload Manager meta.json, a
    PKGi GAMES.json ...) is not a cheat and is never filed as one. `data` is the file's bytes (a
    str is taken as its UTF-8 encoding)."""
    if isinstance(data, (bytes, bytearray)):
        b = bytes(data)
    else:
        b = str(data or "").encode("utf-8", "replace")
    b = b[:CHEAT_WINDOW]
    if b.startswith(b"\xef\xbb\xbf"):
        b = b[3:]
    b = b.lstrip(b" \t\r\n")
    if not b.startswith(b"{"):
        return False
    if re.search(rb'"mods"\s*:', b):
        return True
    return bool(re.search(rb'"name"\s*:', b) and re.search(rb'"process"\s*:', b))


def is_firmware(name, head):
    """Sony system software: a .PUP name, or the SCEUF magic. Never sent, never listed."""
    low = _base(name).lower()
    return low.endswith(".pup") or bytes(head or b"")[:5] == b"SCEUF"


def pfsc_head_ok(head):
    """.ffpfsc's magic, over the file's first bytes: a PFS superblock - LE u64 @8 == PFS_MAGIC, the
    version u64 @0 not looked at - or "PFSC" @0. Measured on a real PS5: every .ffpfsc there starts
    with a PFS superblock (the module's docstring). One rule, the same in shared/pms_ftype.h
    (pms_ft_pfsc_ok) and the page (ftPfscOk)."""
    h = bytes(head or b"")
    return h[:4] == b"PFSC" or _u64le(h, 8) == PFS_MAGIC


def IMAGE_MAGIC_OK(ext, read):  # noqa: N802 - the name every implementation shares
    """Does a mount image carry its format's magic? True / False; None when `ext` is not one of
    MOUNT_EXTS. `read` is read(offset, length) -> bytes."""
    ext = str(ext or "").lower()
    if not ext.startswith("."):
        ext = "." + ext

    def rd(o, n):
        try:
            return bytes(read(o, n) or b"")[:n]
        except Exception:       # noqa: BLE001
            return b""

    if ext == ".ffpfsc":
        return pfsc_head_ok(rd(0, 16))
    if ext == ".ffpfs":
        return _u64le(rd(8, 8), 0) == PFS_MAGIC
    if ext == ".ffpkg":
        return _u32le(rd(UFS2_MAGIC_AT, 4), 0) == UFS2_MAGIC
    if ext == ".exfat":
        return rd(3, 8) == EXFAT_SIG
    return None


def _image_magic(src):
    """The image kind the bytes carry, whatever the name says, or ""."""
    h = src.head()
    if h[:4] == b"PFSC":
        return "image_pfsc"
    if _u64le(h, 8) == PFS_MAGIC:
        return "image_pfs"
    if h[3:11] == EXFAT_SIG:
        return "image_exfat"
    if _u32le(src.at(UFS2_MAGIC_AT, 4), 0) == UFS2_MAGIC:
        return "image_ufs2"
    return ""


def image_check(name, size, read, magic_proven=None):
    """The check before a write into a watch folder, for a file whose extension is a mount image:
    {"verdict": "ok" | "warn" | "refuse", "format": "ffpfsc", "why": key or ""}. Only a file whose
    extension is in MOUNT_EXTS is ever checked; anything else answers "ok" (a folder app's files
    are never checked)."""
    ext = "." + _ext(_base(name).lower())
    if ext not in MOUNT_EXTS:
        return {"verdict": "ok", "format": "", "why": ""}
    v = classify(name, size, read, (), magic_proven=magic_proven)
    fmt = ext[1:]
    if v["action"] == "refuse":
        return {"verdict": "refuse", "format": fmt, "why": v["why"]}
    if "image_magic_unverified" in v["warns"]:
        return {"verdict": "warn", "format": fmt, "why": ""}
    return {"verdict": "ok", "format": fmt, "why": ""}


# --------------------------------------------------------------------------------------------- #
# classify                                                                                        #
# --------------------------------------------------------------------------------------------- #
class _Ctx(object):
    def __init__(self, name, size, read, siblings, magic_proven, lih_installable):
        self.name = _base(name)
        self.low = self.name.lower()
        self.ext = _ext(self.low)
        self.stem = _stem(self.low)
        try:
            self.size = max(0, int(size or 0))
        except (TypeError, ValueError):
            self.size = 0
        self.src = _Src(read, self.size)
        self.sib = [_base(s) for s in (siblings or ())]
        self.sib_low = [s.lower() for s in self.sib]
        self.proven = MAGIC_PROVEN if magic_proven is None else frozenset(
            (e if str(e).startswith(".") else "." + str(e)).lower() for e in magic_proven)
        self.lih_ok = bool(lih_installable)


def classify(name, size, read, siblings=(), magic_proven=None, lih_installable=False):
    """What the file is (see the module's docstring for the verdict). `magic_proven` replaces
    MAGIC_PROVEN for this call; `lih_installable` is the companion's PS5_LIH_INSTALLABLE switch
    (False: a PS5 update package is kept on the PC with lib_lih_not_installable)."""
    try:
        c = _Ctx(name, size, read, siblings, magic_proven, lih_installable)
        v = _classify(c)
        if c.size > FAT32_MAX:
            v["warns"] = sorted(set(v["warns"]) | {"fat32_4gb"})
        return v
    except Exception as e:      # noqa: BLE001 - a classifier never takes its caller down
        return _verdict("unknown", "", "ask", {"error": type(e).__name__}, confidence="name")


_DISC_KINDS = ("retro_track", "retro_disc", "disc_iso", "raw_disk")


def _looks_text(head):
    """The first bytes of a file are text: no NUL, valid UTF-8 (a character cut at the end of the
    window is fine) and no control character but tab, line ends and form feeds. A program, an
    image or a disc never is."""
    b = bytes(head or b"")
    if not b or b"\x00" in b:
        return False
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError as e:
        if e.reason != "unexpected end of data":
            return False
        t = b[:e.start].decode("utf-8", "replace")
    for ch in t:
        o = ord(ch)
        if (o < 0x20 and ch not in "\t\n\r\x0b\x0c") or o == 0x7F:
            return False
    return True


def _classify(c):
    head = c.src.head()
    if is_firmware(c.name, head):
        return _firmware(c, head)
    v = _split_part(c)
    if v:
        return v
    if "." + c.ext in MOUNT_EXTS:
        return _mount_image(c)
    v = _by_bytes(c)
    member = _set_member(c)
    if member and (v is None or (member["kind"] == "retro_track" and v["kind"] in _DISC_KINDS)):
        # Decided by the names beside it - unless its bytes are plainly something else: a program
        # named like a disc track, or beside a save's sdimg_ file, is that program. A track whose
        # bytes are a disc sector or an ISO is still that set's track.
        return member
    if v:
        return v
    v = _bin_rules(c)
    if v:
        return v
    if c.ext in SIDECAR_EXTS or c.low in SIDECAR_NAMES:
        # A checksum list or release notes: text whose lines name other files, read as nothing else.
        return _by_name(c)
    v = _text(c)
    if v:
        return v
    return _by_name(c)


# ---- firmware, split sets ------------------------------------------------------------------- #
def _firmware(c, head):
    plat = "ps5" if c.low.startswith("ps5update") else "ps4" if c.low.startswith("ps4update") else ""
    conf = "bytes" if head[:5] == b"SCEUF" else "name"
    return _verdict("firmware", plat, "refuse", {"format": "pup"}, confidence=conf,
                    why="send_firmware_refused")


def _split_part(c):
    """<base>_<n>.pkg with a <base>_sc.pkg beside it (and that _sc itself): one PS5 set that must
    be merged before it can be installed. Without the _sc the files are no set."""
    m = _SPLIT_PART.match(c.name)
    if m:
        base = m.group(1).lower()
        if (base + "_sc.pkg") in c.sib_low:
            return _verdict("pkg_split_part", "ps5", "keep_on_pc",
                            {"format": "pkg", "group": m.group(1), "part": int(m.group(2))},
                            needs=["all parts"], confidence="name", why="lib_split_pkg")
    m = _SPLIT_SC.match(c.name)
    if m:
        base = m.group(1).lower()
        if any(_SPLIT_PART.match(s) and _SPLIT_PART.match(s).group(1).lower() == base
               for s in c.sib):
            return _verdict("pkg_split_part", "ps5", "keep_on_pc",
                            {"format": "pkg", "group": m.group(1), "part": "sc"},
                            needs=["all parts"], confidence="name", why="lib_split_pkg")
    return None


# ---- mount images --------------------------------------------------------------------------- #
def _image_platform(c, kind):
    p = _plat_from_name(c.name)
    if p in ("ps4", "ps5"):
        return p
    if kind == "image_pfs":
        ver = _u64le(c.src.head(), 0)
        if ver == 1:
            return "ps4"
    return "ps5"


def _image_verdict(c, kind, confidence, warns=()):
    facts = {"format": EXT_BY_IMAGE_KIND[kind][1:]}
    tid = _tid_in(c.name)
    if tid:
        facts["title_id"] = tid
    if kind == "image_pfs":
        # Only a number every reader holds exactly (the page's are doubles): absent from 2^53 on.
        pv = _u64le(c.src.head(), 0)
        if 0 <= pv <= EXACT_MAX:
            facts["pfs_version"] = pv
    w = list(warns)
    if "." + c.ext != EXT_BY_IMAGE_KIND[kind]:
        w.append("ext_mismatch")
    if "." + c.ext not in MOUNT_EXTS:
        # Image bytes under a name the mounters do not mount (an app's own data image such as a
        # download0.dat, an .img, an .ffpfsx): said truthfully, but never offered to a watch folder -
        # the user decides where it goes.
        return _verdict(kind, _image_platform(c, kind), "ask", facts, warns=w,
                        confidence=confidence)
    return _verdict(kind, _image_platform(c, kind), "mount_image", facts, dest="watch_folder",
                    needs=["mounter"], warns=w, confidence=confidence)


def _mount_image(c):
    ext = "." + c.ext
    fmt = c.ext
    pre = c.src.at(0, PROBE_END)
    if c.size < IMAGE_MIN or not pre.strip(b"\x00"):
        # The format-free check: no image is this small, and none starts with 0x10560 zero bytes.
        return _verdict("unknown", "", "refuse", {"format": fmt}, confidence="bytes",
                        why="send_image_bad_magic")
    if IMAGE_MAGIC_OK(ext, c.src.at):
        return _image_verdict(c, IMAGE_KIND_BY_EXT[ext], "bytes")
    other = _by_bytes(c)
    if other and other["kind"] in EXT_BY_IMAGE_KIND:
        # Another image format's magic: wrong for this name.
        if ext in c.proven:
            other.update(action="refuse", dest="", needs=[], why="send_image_bad_magic")
            other["facts"]["format"] = fmt
            return other
        # Unproven: a warning, and the file goes to the mounter as before.
        return _image_verdict(c, other["kind"], "bytes", warns=["image_magic_unverified"])
    if other:
        # Plainly something else (a package, a program for any machine, an archive, a disc): the
        # bytes carry its magic, so it is never an image.
        other.update(action="refuse", dest="", needs=[], why="send_image_bad_magic")
        other["facts"]["format"] = fmt
        other["warns"] = sorted(set(other["warns"]) | {"ext_mismatch"})
        return other
    if _looks_text(c.src.head()):
        # Text - an error page or a document saved under an image's name. No image starts so.
        return _verdict("unknown", "", "refuse", {"format": fmt}, warns=["ext_mismatch"],
                        confidence="bytes", why="send_image_bad_magic")
    if ext in c.proven:
        return _verdict("unknown", "", "refuse", {"format": fmt}, confidence="bytes",
                        why="send_image_bad_magic")
    return _image_verdict(c, IMAGE_KIND_BY_EXT[ext], "name", warns=["image_magic_unverified"])


# ---- members of a disc set or a save ------------------------------------------------------- #
def _set_member(c):
    """A track of a disc set (a .bin/.img/.sub/.raw beside the .cue/.ccd/.gdi it belongs to) or
    the key file of an exported PS4 save (<dir>.bin beside sdimg_<dir>): decided by its siblings.

    A track belongs to a sheet whose name it carries - the same name, or that name followed by
    something that is not a letter or a digit ("Game (Track 2).bin" beside "Game.cue", never
    "Gameplay.bin") - or, beside a .gdi, it is named trackNN (a .gdi names its tracks so)."""
    if c.low.startswith("sdimg_"):
        return _verdict("savedata", "ps4", "keep_on_pc", {"format": "savedata"},
                        confidence="name", why="send_savedata")
    if c.ext == "bin" and ("sdimg_" + c.stem) in c.sib_low:
        return _verdict("savedata", "ps4", "keep_on_pc", {"format": "savedata"},
                        confidence="name", why="send_savedata")
    if c.ext in ("bin", "img", "sub", "raw"):
        for orig, s in zip(c.sib, c.sib_low):
            se = _ext(s)
            if se not in ("cue", "ccd", "gdi"):
                continue
            ss = _stem(s)
            named = ss and (c.stem == ss or (c.stem.startswith(ss) and
                                             not c.stem[len(ss)].isalnum()))
            if named or (se == "gdi" and re.match(r"^track\d+$", c.stem)):
                return _verdict("retro_track", "both", "rom_home", {"format": c.ext, "set": orig},
                                dest="rom_home:disc", needs=["emulator"], confidence="name")
    return None


# ---- the bytes ------------------------------------------------------------------------------ #
def _by_bytes(c):
    h = c.src.head()
    m4 = h[:4]
    if m4 in (_CNT, _FIH, _LIH):
        return _package(c, m4)
    if m4 == _PS3:
        return _verdict("pkg_ps3", "ps4", "rom_home", {"format": "pkg", "system": "ps3"},
                        dest="rom_home:ps3", needs=["emulator ps3"], confidence="bytes")
    if m4 == b"\x7fELF":
        return _elf(c, h)
    if m4 in (_SELF_PS4, _SELF_PS5):
        return _self(c, m4)
    img = _image_magic(c.src)
    if img:
        return _image_verdict(c, img, "bytes")
    if c.src.at(0x8001, 5) in (b"CD001", b"BEA01"):
        return _iso(c)
    v = _retro_magic(c, h)
    if v:
        return v
    v = _archive_magic(c, h)
    if v:
        return v
    if h[:2] == b"MZ":
        pe = _u32le(h, 0x3C)
        if (0 < pe <= len(h) - 4 and h[pe:pe + 4] == b"PE\x00\x00") or c.ext in EXE_EXTS:
            return _verdict("windows_exe", "", "keep_on_pc", {"format": "exe"},
                            confidence="bytes", why="send_exe_refused")
    v = _art_magic(c, h)
    if v:
        return v
    if h[:12] == _SYNC:
        return _verdict("retro_track", "both", "rom_home", {"format": "raw2352"},
                        dest="rom_home:disc", needs=["emulator", "cue sheet"], confidence="bytes")
    v = _raw_disk(c, h)
    if v:
        return v
    if m4 == b"\x1bLua":
        return _verdict("lua_script", "both", "keep_on_pc", {"format": "luac"},
                        confidence="bytes", why="send_loader_script")
    return None


def _package(c, m4):
    """A PS4 (\\x7FCNT) or PS5 (\\x7FFIH, \\x7FLIH) package: its facts from the header that
    pkg_meta.read_header reads - param.sfo for a CNT, param.json for a PS5 package."""
    wrapper = {_CNT: "cnt", _FIH: "fih", _LIH: "lih"}[m4]
    hdr = None
    if pkg_meta is not None:
        hdr = pkg_meta.read_header(c.src.at, c.size)
    warns = [] if c.ext == "pkg" else ["ext_mismatch"]
    if not hdr:
        return _package_by_name(c, wrapper, warns)
    w = hdr.get("wrapper") or wrapper
    ents = hdr.get("entries") or {}
    facts = {"format": "pkg", "wrapper": w, "content_type": hdr.get("content_type", 0),
             "content_flags": hdr.get("content_flags", 0)}
    if w == "cnt":
        sfo = {}
        e = ents.get(pkg_meta.ENTRY_PARAM_SFO)
        if e:
            sfo = _sfo(c.src.at(e[0], min(e[1], READ_CAP)))
        cid = _s(sfo.get("CONTENT_ID")) or _s(hdr.get("content_id"))
        m = _TID_IN_CID.search(cid)
        tid = (_s(sfo.get("TITLE_ID")) or (m.group(1) if m else "")).upper()
        if sfo:
            cat = _s(sfo.get("CATEGORY"))
            pkg_kind = pkg_meta.kind_from_category(cat)
        else:
            cat = ""
            pkg_kind = _kind_from_name(c.name)
            warns.append("param_unreadable")
        facts.update(title_id=tid, content_id=cid,
                     title=_s(sfo.get("TITLE") or sfo.get("TITLE_00")),
                     version=_s(sfo.get("APP_VER") or sfo.get("VERSION")),
                     category=cat, pkg_kind=pkg_kind, install_size=0,
                     required_fw="", origin_version="")
        pre = c.src.head()
        po, ps = _u64be(pre, 0x410), _u64be(pre, 0x418)
        if po > 0 and ps > 0 and po + ps > c.size:
            warns.append("truncated")
        kind, plat = "pkg_ps4", ("ps5" if tid.startswith("PPSA") else "ps4")
    else:
        pj = {}
        e = ents.get(pkg_meta.ENTRY_PARAM_JSON)
        if e:
            pj = pkg_meta.param_json_from_bytes(c.src.at(e[0], min(e[1], READ_CAP)))
        # The version an update applies to: only a \x7FLIH has one (param.json's
        # originContentVersion, else its origin-param.json's contentVersion). A \x7FFIH that names
        # one has none, and its origin-param.json is never read - as pkg_meta.parse_pkg says.
        origin = ""
        if w == "lih":
            origin = _s(pj.get("originContentVersion"))
            if not origin and pkg_meta.ENTRY_ORIGIN_PARAM_JSON in ents:
                o = ents[pkg_meta.ENTRY_ORIGIN_PARAM_JSON]
                origin = _s(pkg_meta.param_json_from_bytes(
                    c.src.at(o[0], min(o[1], READ_CAP))).get("contentVersion"))
        cid = _s(pj.get("contentId")) or _s(hdr.get("content_id"))
        m = _TID_IN_CID.search(cid)
        tid = (_s(pj.get("titleId")) or (m.group(1) if m else "")).upper()
        pkg_kind = pkg_meta.ps5_kind(w, facts["content_type"], facts["content_flags"])
        if not pj:
            warns.append("param_unreadable")
        facts.update(title_id=tid, content_id=cid, title=pkg_meta.title_from_param_json(pj),
                     version=_s(pj.get("contentVersion")) or _s(pj.get("masterVersion")),
                     category=pkg_meta.CATEGORY_BY_KIND[pkg_kind], pkg_kind=pkg_kind,
                     install_size=int(hdr.get("install_size") or 0),
                     required_fw=pkg_meta.firmware_from_param_json(
                         pj.get("requiredSystemSoftwareVersion")),
                     origin_version=origin)
        if w == "fih":
            facts["fake"] = hdr.get("fake")
            if hdr.get("fake") is True:
                warns.append("fake_pkg_needs_kstuff_ng")
            elif hdr.get("fake") is False:
                warns.append("retail_pkg")
            be = hdr.get("body_end") or 0
            if be > c.size:
                warns.append("truncated")
        elif (hdr.get("lih_len") or 0) > c.size:
            warns.append("truncated")
        kind, plat = ("pkg_ps5_patch" if w == "lih" else "pkg_ps5"), "ps5"
    needs = _pkg_needs(facts["pkg_kind"], facts["title_id"], facts["origin_version"])
    if kind == "pkg_ps5_patch" and not c.lih_ok:
        return _verdict(kind, plat, "keep_on_pc", facts, needs=needs, warns=warns,
                        confidence="structure", why="lib_lih_not_installable")
    return _verdict(kind, plat, "install_pkg", facts, needs=needs, warns=warns,
                    confidence="structure")


def _sfo(raw):
    """param.sfo bytes -> {KEY: value}; {} when they cannot be read (cut short or broken) - the
    caller then says param_unreadable, or reads the folder without its facts."""
    if pkg_meta is None:
        return {}
    try:
        d = pkg_meta.parse_sfo(bytes(raw or b""))
    except (struct.error, ValueError, IndexError, TypeError):
        return {}
    return d if isinstance(d, dict) else {}


def _kind_from_name(name):
    """A package's kind from its name alone (only when its header cannot be read): an explicit
    word or a version triple, else a base game. A PS5 title id in a name says nothing about kind."""
    low = str(name or "").lower()
    if re.search(r"(^|[^a-z])(update|patch)([^a-z]|$)", low) or _VER_TRIPLE.search(low):
        return "update"
    if re.search(r"(^|[^a-z])dlc([^a-z]|$)", low):
        return "dlc"
    return "base"


def _pkg_needs(pkg_kind, tid, origin=""):
    """What an update or an add-on needs: "base game <TID>[ <version>]" (NEEDS). Only a well-formed
    title id is named - a broken one (a param.sfo TITLE_ID "CUSA90{01", a param.json titleId with a
    bad byte or a NUL) names nothing - and the version only when it holds no character up to U+0020
    (no space, tab, line end, NUL or other control character), so the sentence keeps its pattern and
    stays one line on every reader (the page's ftPkgNeeds and pms_ft_pkg_needs say the same)."""
    tid, origin = str(tid or ""), str(origin or "")
    if pkg_kind not in ("update", "dlc") or not _TID_EXACT.fullmatch(tid):
        return []
    return ["base game %s%s" % (tid, (" " + origin) if origin and not _NEED_VER_BAD.search(origin) else "")]


def _cut_short(c):
    """A package whose header cannot be read, but whose own first bytes say it runs past the end
    of the file - the usual partial download. The same rule as pkg_meta.pkg_completeness: a FIH
    whose wrapper is intact and whose CNT lies past the end, a LIH longer than the file, a CNT
    whose pfs image runs past the end."""
    head = c.src.head()
    po, ps = _u64be(head, 0x410), _u64be(head, 0x418)
    if head[:4] == _CNT:
        return po > 0 and ps > 0 and po + ps > c.size
    w = None
    if pkg_meta is not None:
        try:
            w = pkg_meta._wrapper(head[:0x60])
        except Exception:       # noqa: BLE001 - a wrapper is either read or it is not
            w = None
    if not w:
        return False
    if w.get("wrapper") == "fih":
        base = w.get("cnt_base") or 0
        return bool(w.get("layout_ok")) and base > 0 and \
            base + pkg_meta.CNT_HEADER_LEN > c.size
    if w.get("wrapper") == "lih":
        return (w.get("lih_len") or 0) > c.size
    return False


def _package_by_name(c, wrapper, warns):
    tid = _tid_in(c.name)
    pkg_kind = "update" if wrapper == "lih" else _kind_from_name(c.name)
    facts = {"format": "pkg", "wrapper": wrapper, "pkg_kind": pkg_kind}
    if tid:
        facts["title_id"] = tid
    w = list(warns) + ["header_unreadable"]
    if _cut_short(c):
        w.append("truncated")
    needs = _pkg_needs(pkg_kind, tid)
    if wrapper == "cnt":
        kind, plat = "pkg_ps4", ("ps5" if tid.startswith("PPSA") else "ps4")
    else:
        kind, plat = ("pkg_ps5_patch" if wrapper == "lih" else "pkg_ps5"), "ps5"
    if kind == "pkg_ps5_patch" and not c.lih_ok:
        return _verdict(kind, plat, "keep_on_pc", facts, needs=needs, warns=w, confidence="name",
                        why="lib_lih_not_installable")
    return _verdict(kind, plat, "install_pkg", facts, needs=needs, warns=w, confidence="name")


def _elf(c, h):
    k = elf_kind(h)
    facts = _elf_facts(h)
    if k == "payload" and re.search(r"\.so(\.\d+)*$", c.low):
        # A shared library (an emulator's core, a plugin of an app): loaded by its app, never run.
        return _verdict("elf_prx", _plat_from_name(c.name), "keep_on_pc", facts,
                        confidence="bytes", why="send_elf_not_payload")
    if k == "payload":
        plat = _plat_from_name(c.name)
        dest = {"ps5": "pldmgr_slot", "ps4": "goldhen_payloads"}.get(plat, "")
        warns = ["ext_mismatch"] if c.ext in ("prx", "sprx") else []
        return _verdict("elf_payload", plat, "run_payload", facts, dest=dest, warns=warns,
                        confidence="bytes")
    if k == "prx":
        why = "send_plugin_prx" if c.ext in ("prx", "sprx") else "send_elf_not_payload"
        return _verdict("elf_prx", _plat_from_name(c.name), "keep_on_pc", facts,
                        confidence="bytes", why=why)
    return _verdict("unknown", "", "refuse", facts, confidence="bytes", why="send_elf_wrong_arch")


def _self(c, m4):
    if m4 == _SELF_PS4:
        # 4F 15 3D 1D is also the magic of the fake-signed SELFs PS5 homebrew is built as (its
        # eboot.bin), so it does not say which console: the name may; a .prx is a GoldHEN plugin.
        why = "send_plugin_prx" if c.ext in ("prx", "sprx") else "send_self_part"
        plat = _plat_from_name(c.name)
        plat = plat if plat in ("ps4", "ps5") else ("ps4" if c.ext == "prx" else "")
        return _verdict("self_ps4", plat, "keep_on_pc", {"format": "self"}, confidence="bytes",
                        why=why)
    return _verdict("self_ps5", "ps5", "keep_on_pc", {"format": "self"}, confidence="bytes",
                    why="send_self_part")


# ---- discs ---------------------------------------------------------------------------------- #
def _iso_dir(src, extent, length, bs):
    """{NAME: (extent, length, is_dir)} of one ISO 9660 directory (at most 64 KiB of it)."""
    data = src.at(extent * bs, min(length, 64 << 10))
    out = {}
    i = 0
    while i < len(data):
        ln = data[i]
        if ln == 0:
            i = (i // bs + 1) * bs
            continue
        rec = data[i:i + ln]
        if len(rec) < 34:
            break
        nl = rec[32]
        nm = rec[33:33 + nl]
        if nm not in (b"\x00", b"\x01"):
            name = nm.decode("ascii", "replace").split(";")[0].rstrip(".").upper()
            out[name] = (_u32le(rec, 2), _u32le(rec, 10), bool(rec[25] & 2))
        i += ln
    return out


def _mbr_ok(h):
    if h[0x1FE:0x200] != b"\x55\xaa":
        return False
    used = 0
    for i in range(4):
        e = h[0x1BE + i * 16:0x1BE + (i + 1) * 16]
        if len(e) < 16 or e[0] not in (0x00, 0x80):
            return False
        if e[4] != 0 and _u32le(e, 12) > 0:
            used += 1
    return used > 0


def _iso(c):
    """An ISO 9660 / UDF disc: a console game for an emulator (PS2 SYSTEM.CNF with BOOT2, PS1 with
    BOOT, PSP_GAME), or PC install media to be written to a USB drive on a PC (Windows sources,
    a bootable El Torito record or a hybrid partition table)."""
    src = c.src
    pvd = src.at(0x8000, 2048)
    facts = {"format": "iso9660" if pvd[1:6] == b"CD001" else "udf"}
    vol = pvd[40:72].decode("ascii", "replace").strip() if pvd[1:6] == b"CD001" else ""
    if vol:
        facts["volume"] = vol
    root = {}
    bs = _u16le(pvd, 128) if pvd[1:6] == b"CD001" else 0
    if bs in (512, 1024, 2048, 4096):
        rr = pvd[156:156 + 34]
        if len(rr) == 34:
            root = _iso_dir(src, _u32le(rr, 2), _u32le(rr, 10), bs)
    system = ""
    if "SYSTEM.CNF" in root:
        ext_, ln, isdir = root["SYSTEM.CNF"]
        cnf = src.at(ext_ * bs, min(ln, 4096)).upper()
        system = "ps2" if b"BOOT2" in cnf else "ps1" if b"BOOT" in cnf else ""
        m = re.search(rb"([A-Z]{4})[_-](\d{3})\.(\d{2})", cnf)
        if m:
            facts["disc_id"] = (m.group(1) + b"-" + m.group(2) + m.group(3)).decode("ascii")
    elif "PSP_GAME" in root or "UMD_DATA.BIN" in root:
        system = "psp"
    if system:
        facts["system"] = system
        return _verdict("disc_iso", "both", "rom_home", facts, dest="rom_home:" + system,
                        needs=["emulator " + system], confidence="structure")
    install = False
    if "SOURCES" in root and root["SOURCES"][2]:
        se, sl, _d = root["SOURCES"]
        sub = _iso_dir(src, se, sl, bs)
        install = any(n in sub for n in ("INSTALL.WIM", "INSTALL.ESD", "BOOT.WIM"))
        if install:
            facts["system"] = "windows"
    boot = src.at(0x8800, 32)
    if not install and (boot[0:1] == b"\x00" and boot[1:6] == b"CD001" and
                        boot[7:30] == b"EL TORITO SPECIFICATION"):
        install = True
        facts["boot"] = "el_torito"
    if not install and _mbr_ok(c.src.head()):
        install = True
        facts["boot"] = "hybrid"
    if install:
        return _verdict("raw_disk", "", "flash_on_pc", facts, confidence="structure",
                        why="send_flash_on_pc")
    return _verdict("disc_iso", "both", "rom_home", facts, dest="rom_home:disc",
                    needs=["emulator"], confidence="bytes")


def _retro(system, fmt, confidence="bytes"):
    facts = {"format": fmt}
    if system:
        facts["system"] = system
    return _verdict("retro_disc", "both", "rom_home", facts,
                    dest="rom_home:" + (system or "disc"),
                    needs=["emulator" + ((" " + system) if system else "")],
                    confidence=confidence)


def _retro_magic(c, h):
    if h[:8] == b"MComprHD":
        return _retro("", "chd")
    if h[:4] == b"CISO":
        return _retro("", "ciso" if c.ext == "ciso" else "cso")
    if h[:4] == b"ZISO":
        return _retro("", "zso")
    if h[:4] == b"\x00PBP":
        return _retro("psp", "pbp")
    if h[:4] == b"RVZ\x01":
        return _retro("", "rvz")
    if h[:4] == b"WIA\x01":
        return _retro("", "wia")
    if h[:4] == b"WBFS":
        return _retro("wii", "wbfs")
    if h[:4] == b"\x01\xc0\x0b\xb1":
        return _retro("", "gcz")
    if h[0x1C:0x20] == b"\xc2\x33\x9f\x3d":
        return _retro("gc", "gcm")
    if h[0x18:0x1C] == b"\x5d\x1c\x9e\xa3":
        return _retro("wii", "iso")
    if h[:4] == b"PFS0":
        return _retro("switch", "nsp")
    # Two magics at 0x100: a text file that happens to hold the word there is not a cartridge -
    # both headers start with binary signature bytes.
    binary = b"\x00" in h[:0x100]
    if binary and h[0x100:0x104] == b"HEAD":
        return _retro("switch", "xci")
    if binary and h[0x100:0x104] == b"NCSD":
        return _retro("3ds", "3ds")
    if c.src.at(0x10000, 20) == b"MICROSOFT*XBOX*MEDIA":
        return _retro("xbox", "xiso")
    return None


def _raw_disk(c, h):
    fmt = ""
    if c.src.at(0x200, 8) == b"EFI PART":
        fmt = "gpt"
    elif h[3:11] == b"NTFS    ":
        fmt = "ntfs"
    elif h[0x1FE:0x200] == b"\x55\xaa" and (h[0x52:0x5A] == b"FAT32   " or
                                            h[0x36:0x3E] in (b"FAT16   ", b"FAT12   ")):
        fmt = "fat32" if h[0x52:0x5A] == b"FAT32   " else "fat"
    elif _mbr_ok(h):
        fmt = "mbr"
    if not fmt:
        return None
    return _verdict("raw_disk", "", "flash_on_pc", {"format": fmt}, confidence="bytes",
                    why="send_flash_on_pc")


# ---- archives ------------------------------------------------------------------------------- #
def _volume_of(c):
    """(group, index) when the name is one volume of a multi-volume archive, else None.
    index 1 is the volume that opens the set."""
    m = _RAR_PART.match(c.name)
    if m:
        return m.group(1), int(m.group(2))
    m = _RAR_OLD_VOL.match(c.name)
    if m:
        return m.group(1), 2 + int(m.group(3)) + (100 if m.group(2).lower() == "s" else 0)
    m = _ZIP_VOL.match(c.name)
    if m:
        return m.group(1), 1 + int(m.group(2))
    m = _NUM_VOL.match(c.name)
    if m:
        return m.group(1), int(m.group(2))
    return None


def _parts_beside(c, group):
    g = group.lower()
    n = 1
    for s in c.sib_low:
        if s == c.low:
            continue
        if (s.startswith(g + ".part") and s.endswith(".rar")) or \
                re.match(re.escape(g) + r"\.([rs]\d{2,3}|z\d{2}|\d{3})$", s):
            n += 1
    return n


def _archive_verdict(c, kind, fmt, confidence):
    vol = _volume_of(c)
    facts = {"format": fmt}
    tid = _tid_in(c.name)
    if tid:
        facts["title_id"] = tid
    if vol and vol[1] > 1:
        facts.update(group=vol[0], volume=vol[1])
        return _verdict("archive_volume", "", "keep_on_pc", facts, needs=["all parts"],
                        confidence=confidence, why="send_archive_unpack")
    group = vol[0] if vol else (c.name[:-len(c.ext) - 1] if c.ext else c.name)
    parts = _parts_beside(c, group)
    if parts > 1:
        facts.update(group=group, parts=parts)
    if kind == "archive_zip" and parts == 1:
        return _verdict(kind, "both", "unpack_archive", facts, confidence=confidence)
    # A split zip, a 7z, a rar, a tar or a single-stream file: unpacked on a PC first.
    return _verdict(kind, "", "keep_on_pc", facts, needs=["all parts"] if parts > 1 else [],
                    confidence=confidence, why="send_archive_unpack")


def _archive_magic(c, h):
    if h[:4] in (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"):
        if c.ext in DOC_ZIP_EXTS:
            # A document (a spreadsheet, an e-book) is a zip inside, but nothing to unpack.
            return _verdict("unknown", "", "ask", {"format": c.ext}, confidence="name")
        if c.ext == "jar":
            return _verdict("jar_loader", "both", "keep_on_pc", {"format": "jar"},
                            confidence="bytes", why="send_loader_script")
        if c.ext == "vpk":
            return _retro("vita", "vpk")
        return _archive_verdict(c, "archive_zip", "zip", "bytes")
    if h[:6] == b"7z\xbc\xaf\x27\x1c":
        return _archive_verdict(c, "archive_7z", "7z", "bytes")
    if h[:7] == b"Rar!\x1a\x07\x00" or h[:8] == b"Rar!\x1a\x07\x01\x00":
        return _archive_verdict(c, "archive_rar", "rar5" if h[6] == 1 else "rar4", "bytes")
    fmt = ""
    if h[:2] == b"\x1f\x8b":
        fmt = "gz"
    elif h[:6] == b"\xfd7zXZ\x00":
        fmt = "xz"
    elif h[:4] == b"\x28\xb5\x2f\xfd":
        fmt = "zst"
    elif h[:4] == b"\x04\x22\x4d\x18":
        fmt = "lz4"
    elif h[:3] == b"BZh" and h[4:10] == b"1AY&SY":
        fmt = "bz2"
    elif h[257:262] == b"ustar":
        fmt = "tar"
    if fmt:
        return _archive_verdict(c, "archive_stream", fmt, "bytes")
    return None


def _art_magic(c, h):
    fmt = ""
    if h[:8] == b"\x89PNG\r\n\x1a\n":
        fmt = "png"
    elif h[:3] == b"\xff\xd8\xff":
        fmt = "jpeg"
    elif h[:6] in (b"GIF87a", b"GIF89a"):
        fmt = "gif"
    elif h[:4] == b"RIFF" and h[8:12] == b"WEBP":
        fmt = "webp"
    elif h[:4] == b"DDS ":
        fmt = "dds"
    elif h[:2] == b"BM" and c.ext == "bmp":
        fmt = "bmp"
    if not fmt:
        return None
    return _verdict("art", "", "ask", {"format": fmt}, confidence="bytes")


# ---- .bin ----------------------------------------------------------------------------------- #
def _bin_rules(c):
    """A .bin whose bytes carry no magic: text (an error page, a JSON or XML file - never a
    payload), an emulator BIOS by its name, a PC game's installer data beside its setup_*.exe, a
    small raw PS4 payload - or nothing this app can tell."""
    if c.ext != "bin":
        return None
    if _looks_text(c.src.head()):
        # Bytes beat names: what the text sniff makes of it, else a document of no known kind.
        return _text(c) or _verdict("unknown", "", "ask", {"format": "bin"}, confidence="name")
    if _BIOS.match(c.name):
        facts = {"format": "bios"}
        if c.low.startswith("scph"):
            m = re.match(r"scph[-_]?(\d{4,5})", c.low)
            facts["system"] = "ps1" if m and len(m.group(1)) == 4 else "ps2"
        return _verdict("bios", "both", "rom_home", facts, dest="rom_home:bios",
                        needs=["emulator"], confidence="name")
    if any(s.startswith("setup_") and s.endswith(".exe") and
           c.low.startswith(s[:-4].split("_", 1)[0]) for s in c.sib_low):
        return _verdict("windows_exe", "", "keep_on_pc", {"format": "installer_data"},
                        confidence="name", why="send_exe_refused")
    if 0 < c.size < BIN_PAYLOAD_MAX:
        return _verdict("bin_payload", "ps4", "place_payload", {"format": "bin"},
                        dest="goldhen_payloads", confidence="name")
    return None


# ---- text ----------------------------------------------------------------------------------- #
def _text_of(c):
    if b"\x00" in c.src.head()[:4096]:
        return None
    raw = c.src.at(0, c.size) if c.size <= TEXT_MAX else c.src.head()
    t = raw.decode("utf-8", "replace")
    if t.startswith(_BOM):
        t = t[1:]
    return t


def _lines(t):
    out = []
    for ln in t.splitlines():
        s = ln.strip()
        if s and not s.startswith("#") and not s.startswith(";"):
            out.append(s)
    return out


def _json_tid(t):
    m = re.search(r'"(?:id|titleId|title_id|TitleID)"\s*:\s*"([A-Z]{4}\d{5})', t[:4096])
    return m.group(1) if m else ""


def _text(c):
    if c.ext == "mc4" and c.size:
        # An encrypted trainer: base64 text with no structure to read. The cheat inbox opens it.
        tid = _tid_in(c.name)
        return _verdict("cheat_xml", _plat_of_tid(tid) or "both", "cheat_inbox",
                        {"format": c.ext, "title_id": tid} if tid else {"format": c.ext},
                        confidence="name")
    t = _text_of(c)
    if t is None:
        return None
    s = t.lstrip()
    # A JSON array opens with [ followed by a value; an INI file opens with [section].
    if s.startswith("{") or re.match(r"\[\s*([{\"\[\]\d-]|true|false|null|$)", s):
        return _json(c, s)
    if s.startswith("<"):
        return _xml(c, s)
    if c.ext in SET_EXTS:
        return _disc_set(c, t)
    v = _ini(c, t)
    if v:
        return v
    if c.ext in TEXT_EXTS or c.ext == "":
        return _txt(c, t)
    return None


def _json(c, s):
    tid = _json_tid(s) or _tid_in(c.name)
    if is_cheat_json(c.src.prefix()):        # the file's own bytes: is_cheat_json keeps 4096
        facts = {"format": "json"}
        if tid:
            facts["title_id"] = tid
        m = re.search(r'"version"\s*:\s*"([^"]{1,32})"', s[:4096])
        if m:
            facts["version"] = m.group(1)
        return _verdict("cheat_json", _plat_of_tid(tid) or "both", "cheat_inbox", facts,
                        confidence="structure")
    head = s[:65536]
    has = lambda k: re.search(r'"%s"\s*:' % k, head) is not None     # noqa: E731
    if has("titleId") and (has("contentId") or has("localizedParameters")):
        facts = {"format": "json"}
        if tid:
            facts["title_id"] = tid
        m = re.search(r'"contentId"\s*:\s*"([^"]{1,48})"', head)
        if m:
            facts["content_id"] = m.group(1)
        return _verdict("param_json", "ps5", "keep_on_pc", facts, confidence="structure",
                        why="send_sidecar_kept")
    if has("schema") and has("filename"):
        return _verdict("pm_meta", "ps5", "keep_on_pc", {"format": "json"},
                        confidence="structure", why="send_sidecar_kept")
    # A PKGi list - an array of entries, or {"DATA": {url: {..}}} - of package links (a URL ending
    # .pkg) with ids or names beside them. A list of links to anything else (licences, sources) is
    # not one, and neither is another JSON object that happens to hold package links.
    pkg_url = re.search(r'"https?://[^"\s]*\.pkg(\?[^"\s]*)?"', head, re.I) is not None
    shaped = (s.startswith("[") or has("DATA")) and pkg_url and \
        (has("title_id") or has("content_id") or has("title") or has("name"))
    if shaped or c.low == "games.json":
        return _verdict("pkgi_db", "both", "keep_on_pc", {"format": "json"},
                        confidence="structure" if shaped else "name", why="send_sidecar_kept")
    return None


def _xml(c, s):
    head = s[:4096]
    if re.search(r"<Trainer\b", head):
        m = re.search(r'Cusa="([A-Z]{4}\d{5})', head)
        tid = m.group(1) if m else _tid_in(c.name)
        facts = {"format": "xml"}
        if tid:
            facts["title_id"] = tid
        return _verdict("cheat_xml", _plat_of_tid(tid) or "both", "cheat_inbox", facts,
                        confidence="structure")
    if re.search(r"<Patch\b", head):
        m = re.search(r"<ID>\s*([A-Z]{4}\d{5})\s*</ID>", head)
        tid = m.group(1) if m else _tid_in(c.name)
        facts = {"format": "xml"}
        if tid:
            facts["title_id"] = tid
        return _verdict("patch_xml", _plat_of_tid(tid) or "both", "cheat_inbox", facts,
                        confidence="structure")
    return None


def _disc_set(c, t):
    tracks = []
    if c.ext == "cue":
        # [ \t], never \s: \s would cross line ends, and a sheet of blank lines would cost
        # quadratic time (a 64 KiB one took 26 s).
        tracks = re.findall(r'(?im)^[ \t]*FILE[ \t]+"([^"]+)"', t) or \
            re.findall(r"(?im)^[ \t]*FILE[ \t]+(\S+)", t)
    elif c.ext == "gdi":
        for ln in t.splitlines()[1:]:
            m = re.match(r'\s*\d+\s+\d+\s+\d+\s+\d+\s+("([^"]+)"|(\S+))', ln)
            if m:
                tracks.append(m.group(2) or m.group(3))
    elif c.ext == "m3u":
        tracks = [ln for ln in _lines(t)]
    elif c.ext == "ccd":
        if "[clonecd]" not in t.lower():
            return None
        tracks = [c.stem + ".img"]
    tracks = [_base(x) for x in tracks][:99]
    facts = {"format": c.ext, "tracks": tracks}
    if c.ext == "gdi":
        facts["system"] = "dc"
    warns = []
    if c.sib_low and any(x.lower() not in c.sib_low for x in tracks):
        warns.append("missing_tracks")
    system = facts.get("system", "")
    return _verdict("retro_set", "both", "rom_home", facts, dest="rom_home:" + (system or "disc"),
                    needs=["emulator" + ((" " + system) if system else ""), "all tracks"],
                    warns=warns, confidence="structure")


def _ini(c, t):
    lines = _lines(t)
    raw_lines = [ln.strip() for ln in t.splitlines() if ln.strip()]
    sections = [ln[1:-1].strip().lower() for ln in raw_lines if ln.startswith("[") and ln.endswith("]")]
    prx = any(ln.lstrip(";").strip().lower().endswith(".prx") for ln in raw_lines
              if not ln.startswith("#") and not ln.startswith("["))
    if prx and any(s == "default" or re.match(r"^[a-z]{4}\d{5}$", s) for s in sections):
        return _verdict("ini_plugins", "ps4", "keep_on_pc", {"format": "ini"},
                        confidence="structure", why="send_ini_kept")
    if c.low == "plugins.ini":
        return _verdict("ini_plugins", "ps4", "keep_on_pc", {"format": "ini"},
                        confidence="name", why="send_ini_kept")
    keys = {}
    cur = ""
    for ln in lines:
        if ln.startswith("[") and ln.endswith("]"):
            cur = ln[1:-1].strip().lower()
            continue
        if "=" in ln:
            k, v = ln.split("=", 1)
            keys[(cur, k.strip().lower())] = v.strip()
    if "config" in sections and ("config", "version") in keys:
        facts = {"format": "ini"}
        try:
            facts["config_version"] = int(keys[("config", "version")])
        except ValueError:
            pass
        return _verdict("ini_smp", "ps5", "keep_on_pc", facts, confidence="structure",
                        why="send_ini_kept")
    if ("", "app_install_all") in keys:
        return _verdict("ini_smp", "ps5", "keep_on_pc", {"format": "ini", "config_version": 1},
                        confidence="structure", why="send_ini_kept")
    if c.ext == "ini":
        return _verdict("ini_other", "", "keep_on_pc", {"format": "ini"},
                        confidence="structure" if (sections or keys) else "name",
                        why="send_ini_kept")
    return None


def _txt(c, t):
    lines = _lines(t)
    if lines and all(re.match(r"^[A-Z]{4}\d{5}$", ln) for ln in lines):
        return _verdict("txt_whitelist", "", "keep_on_pc", {"format": "txt"},
                        confidence="structure", why="send_ini_kept")
    # An autoloader list: one payload file name per line (no spaces - a checksum list's lines also
    # end in a file name), and "!<ms>" pauses between them.
    if lines and all(re.match(r"^!\d+$", ln) or re.match(r"^[\w.\-/]+\.(elf|bin|lua|js)$", ln, re.I)
                     for ln in lines) and any(not ln.startswith("!") for ln in lines):
        return _verdict("txt_autoload", "ps5", "keep_on_pc", {"format": "txt"},
                        confidence="structure", why="send_ini_kept")
    if c.low == "autoload.txt":
        return _verdict("txt_autoload", "ps5", "keep_on_pc", {"format": "txt"},
                        confidence="name", why="send_ini_kept")
    if c.low == "whitelist.txt":
        return _verdict("txt_whitelist", "", "keep_on_pc", {"format": "txt"},
                        confidence="name", why="send_ini_kept")
    if c.ext in TEXT_EXTS:
        return _txt_other(c)
    return None


def _txt_other(c):
    """Any other text file stays on the PC: a settings file (.cfg / .conf) is a console's own,
    never overwritten; notes, a readme or a log are nothing a console reads."""
    why = "send_ini_kept" if c.ext in SETTINGS_TEXT_EXTS else "send_sidecar_kept"
    return _verdict("txt_other", "", "keep_on_pc", {"format": c.ext}, confidence="name", why=why)


# ---- the name, when the bytes said nothing --------------------------------------------------- #
def _by_name(c):
    e = c.ext
    if e == "pkg":
        return _verdict("unknown", "", "ask", {"format": "pkg"}, warns=["header_unreadable"],
                        confidence="name")
    if e == "elf":
        return _verdict("unknown", "", "refuse", {"format": "elf"}, confidence="name",
                        why="send_elf_wrong_arch")
    if e in ("prx", "sprx"):
        return _verdict("elf_prx", _plat_from_name(c.name), "keep_on_pc", {"format": e},
                        confidence="name", why="send_plugin_prx")
    if e == "iso":
        return _verdict("disc_iso", "both", "rom_home", {"format": "iso"}, dest="rom_home:disc",
                        needs=["emulator"], confidence="name")
    if e == "img":
        return _verdict("raw_disk", "", "flash_on_pc", {"format": "img"}, confidence="name",
                        why="send_flash_on_pc")
    if e in RETRO_EXT_SYSTEM:
        return _retro(RETRO_EXT_SYSTEM[e], e, confidence="name")
    if e in SET_EXTS:
        return _verdict("retro_set", "both", "rom_home", {"format": e}, dest="rom_home:disc",
                        needs=["emulator", "all tracks"], confidence="name")
    # A .raw or .sub is a disc track only beside its sheet (_set_member): alone, the name says
    # nothing - raw sound, a subtitle file and a disc's subchannel data all use it.
    vol = _volume_of(c)
    if vol and vol[1] > 1:
        return _archive_verdict(c, "archive_volume", "volume", "name")
    if e == "rar":
        return _archive_verdict(c, "archive_rar", "rar", "name")
    if e == "7z":
        return _archive_verdict(c, "archive_7z", "7z", "name")
    if e == "zip":
        return _archive_verdict(c, "archive_zip", "zip", "name")
    if e == "shn":
        tid = _tid_in(c.name)
        return _verdict("cheat_xml", _plat_of_tid(tid) or "both", "cheat_inbox",
                        {"format": "shn", "title_id": tid} if tid else {"format": "shn"},
                        confidence="name")
    if e in STREAM_EXTS:
        return _archive_verdict(c, "archive_stream", STREAM_EXTS[e], "name")
    if e == "lua":
        return _verdict("lua_script", "both", "keep_on_pc", {"format": "lua"}, confidence="name",
                        why="send_loader_script")
    if e == "js":
        return _verdict("js_payload", "ps5", "keep_on_pc", {"format": "js"}, confidence="name",
                        why="send_loader_script")
    if e == "jar":
        return _verdict("jar_loader", "both", "keep_on_pc", {"format": "jar"}, confidence="name",
                        why="send_loader_script")
    if e in SIDECAR_EXTS or c.low in SIDECAR_NAMES:
        return _verdict("sidecar", "", "keep_on_pc", {"format": e or c.low}, confidence="name",
                        why="send_sidecar_kept")
    if e in EXE_EXTS:
        return _verdict("windows_exe", "", "keep_on_pc", {"format": e}, confidence="name",
                        why="send_exe_refused")
    if e in ART_EXTS:
        return _verdict("art", "", "ask", {"format": e}, confidence="name")
    if e == "ini":
        return _verdict("ini_other", "", "keep_on_pc", {"format": "ini"}, confidence="name",
                        why="send_ini_kept")
    if e in TEXT_EXTS:
        return _txt_other(c)
    return _verdict("unknown", "", "ask", {"format": e} if e else {}, confidence="name")


# --------------------------------------------------------------------------------------------- #
# Folders                                                                                         #
# --------------------------------------------------------------------------------------------- #
def _read_small(path, cap=READ_CAP):
    try:
        with open(path, "rb") as f:
            return f.read(cap)
    except OSError:
        return b""


def _listdir_low(path):
    try:
        return dict((n.lower(), n) for n in os.listdir(path))
    except OSError:
        return None


def classify_folder(path):
    """What a folder is, from its marker files alone (never a walk of the whole tree):

      sce_sys/param.json                     a PS5 app or game folder         folder_app
      ampr_zstd.index / ampr_assets.index    a packed PS5 folder (ZSTD / LZ4) folder_packed
      sce_sys/param.sfo                      a PS4 game dump                  folder_dump_ps4
                                             (category sd*: PS4 save data     savedata)
      <TITLEID>... holding fakelib/, no eboot.bin   a PS5 backport            folder_backport
    """
    try:
        return _classify_folder(path)
    except Exception as e:      # noqa: BLE001
        return _verdict("unknown", "", "ask", {"error": type(e).__name__}, confidence="name")


def _param_json_facts(path):
    raw = _read_small(path)
    pj = pkg_meta.param_json_from_bytes(raw) if pkg_meta is not None else {}
    facts = {}
    cid = _s(pj.get("contentId"))
    m = _TID_IN_CID.search(cid)
    tid = (_s(pj.get("titleId")) or (m.group(1) if m else "")).upper()
    if tid:
        facts["title_id"] = tid
    if cid:
        facts["content_id"] = cid
    if pkg_meta is not None:
        title = pkg_meta.title_from_param_json(pj)
        if title:
            facts["title"] = title
    ver = _s(pj.get("contentVersion")) or _s(pj.get("masterVersion"))
    if ver:
        facts["version"] = ver
    return facts


def _classify_folder(path):
    name = os.path.basename(os.path.normpath(str(path)))
    top = _listdir_low(path)
    if top is None:
        return _verdict("unknown", "", "ask", {}, confidence="name")
    sce = _listdir_low(os.path.join(path, top["sce_sys"])) if "sce_sys" in top else None
    sce = sce or {}
    packed = [k for k in ("ampr_zstd.index", "ampr_assets.index") if k in top]
    if packed:
        facts = {"format": "zstd" if packed[0] == "ampr_zstd.index" else "lz4"}
        if "param.json" in sce:
            facts.update(_param_json_facts(os.path.join(path, top["sce_sys"], sce["param.json"])))
        return _verdict("folder_packed", "ps5", "mount_image", facts, dest="watch_folder",
                        needs=["mounter"], confidence="structure")
    if "param.json" in sce:
        facts = {"format": "folder"}
        facts.update(_param_json_facts(os.path.join(path, top["sce_sys"], sce["param.json"])))
        return _verdict("folder_app", "ps5", "mount_image", facts, dest="watch_folder",
                        needs=["mounter"], confidence="structure")
    if "param.sfo" in sce:
        sfo = _sfo(_read_small(os.path.join(path, top["sce_sys"], sce["param.sfo"])))
        cat = _s(sfo.get("CATEGORY")).lower()
        facts = {"format": "folder"}
        tid = _s(sfo.get("TITLE_ID")).upper()
        if tid:
            facts["title_id"] = tid
        if _s(sfo.get("TITLE")):
            facts["title"] = _s(sfo.get("TITLE"))
        if _s(sfo.get("APP_VER") or sfo.get("VERSION")):
            facts["version"] = _s(sfo.get("APP_VER") or sfo.get("VERSION"))
        if cat:
            facts["category"] = cat
        if cat.startswith("sd"):
            return _verdict("savedata", "ps4", "keep_on_pc", facts, confidence="structure",
                            why="send_savedata")
        return _verdict("folder_dump_ps4", "ps4", "mount_image", facts, dest="watch_folder",
                        needs=["mounter", "kstuff"], confidence="structure")
    if re.match(r"^[A-Z]{4}\d{5}", name) and "fakelib" in top and "eboot.bin" not in top and \
            os.path.isdir(os.path.join(path, top["fakelib"])):
        return _verdict("folder_backport", "ps5", "keep_on_pc",
                        {"format": "folder", "title_id": name[:9]}, confidence="structure",
                        why="send_backport")
    return _verdict("unknown", "", "ask", {"format": "folder"}, confidence="name")


# --------------------------------------------------------------------------------------------- #
# A file on this PC                                                                               #
# --------------------------------------------------------------------------------------------- #
def classify_path(path, siblings=None, **kw):
    """classify() for a file on this PC (opened for reading only), classify_folder() for a folder.
    siblings=None reads the names beside it."""
    if os.path.isdir(path):
        return classify_folder(path)
    try:
        size = os.path.getsize(path)
    except OSError:
        return _verdict("unknown", "", "ask", {}, confidence="name")
    if siblings is None:
        try:
            siblings = [n for n in os.listdir(os.path.dirname(os.path.abspath(path)))
                        if n != os.path.basename(path)]
        except OSError:
            siblings = []
    try:
        with open(path, "rb") as f:
            def read(off, n):
                f.seek(off)
                return f.read(n)
            return classify(os.path.basename(path), size, read, siblings, **kw)
    except OSError:
        return _verdict("unknown", "", "ask", {}, confidence="name")
